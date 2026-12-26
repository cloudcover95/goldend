/* SPDX-License-Identifier: MIT
 * Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
 * Protocol: goldend-osai-omega/1
 *
 * C11 + ARM64 NEON & SWAR64 2-bit I2_S Ternary Packing, Rail Translation & Batch GEMV.
 */
#include <math.h>
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>

#if defined(__ARM_NEON) || defined(__ARM_NEON__)
#include <arm_neon.h>
#define GOLDEND_HAS_NEON 1
#else
#define GOLDEND_HAS_NEON 0
#endif

int goldend_has_neon(void) {
    return GOLDEND_HAS_NEON;
}

static int cmp_double_asc(const void *a, const void *b) {
    double da = *(const double *)a;
    double db = *(const double *)b;
    return (da > db) - (da < db);
}

/* Canonical Winsor-P95 -> junior_absmean -> Gaia I2_S (0->00, +1->01, -1->10)
 * Also writes 64-bit pos_plane / neg_plane bitmasks (n_trits <= 64*n_words).
 * Returns scale (gamma); writes active count to *out_active.
 */
double goldend_winsor_p95_pack(
    const double *vals,
    size_t n,
    uint8_t *out_i2s,
    uint64_t *out_pos_words,
    uint64_t *out_neg_words,
    size_t n_words,
    size_t *out_active
) {
    if (n == 0) {
        if (out_active) *out_active = 0;
        return 0.0;
    }
    double *ab = (double *)malloc(n * sizeof(double));
    if (!ab) return 0.0;
    for (size_t i = 0; i < n; ++i) {
        ab[i] = fabs(vals[i]);
    }
    qsort(ab, n, sizeof(double), cmp_double_asc);
    size_t p95_idx = (size_t)(0.95 * (double)(n - 1));
    double cap = ab[p95_idx] > 1e-12 ? ab[p95_idx] : 1.0;
    free(ab);

    double sum_abs = 0.0;
    for (size_t i = 0; i < n; ++i) {
        double v = vals[i];
        if (v > cap) v = cap;
        if (v < -cap) v = -cap;
        sum_abs += fabs(v);
    }
    double gamma = sum_abs / (double)n;
    for (size_t w = 0; w < n_words; ++w) {
        out_pos_words[w] = 0ULL;
        out_neg_words[w] = 0ULL;
    }
    size_t n_bytes = (n + 3) / 4;
    for (size_t b = 0; b < n_bytes; ++b) {
        out_i2s[b] = 0;
    }
    if (gamma < 1e-12) {
        if (out_active) *out_active = 0;
        return 0.0;
    }
    double thr = 0.5 * gamma;
    size_t active = 0;
    for (size_t i = 0; i < n; ++i) {
        double v = vals[i];
        if (v > cap) v = cap;
        if (v < -cap) v = -cap;
        uint8_t code = 0;
        if (v > thr) {
            code = 1;
            active++;
            if ((i >> 6) < n_words) out_pos_words[i >> 6] |= (1ULL << (i & 63));
        } else if (v < -thr) {
            code = 2;
            active++;
            if ((i >> 6) < n_words) out_neg_words[i >> 6] |= (1ULL << (i & 63));
        }
        out_i2s[i >> 2] |= (uint8_t)(code << (2 * (i & 3)));
    }
    if (out_active) *out_active = active;
    return gamma;
}

/* SWAR64 ternary dot product over bitplanes:
 * dot = popcount(ap & bp) + popcount(an & bn) - popcount(ap & bn) - popcount(an & bp)
 */
void goldend_bitplane_gemv_swar(
    const uint64_t *mat_pos,
    const uint64_t *mat_neg,
    const uint64_t *vec_pos,
    const uint64_t *vec_neg,
    size_t rows,
    size_t words_per_row,
    int32_t *out_scores
) {
    for (size_t r = 0; r < rows; ++r) {
        const uint64_t *rp = mat_pos + r * words_per_row;
        const uint64_t *rn = mat_neg + r * words_per_row;
        int32_t acc = 0;
        for (size_t w = 0; w < words_per_row; ++w) {
            uint64_t pp = (rp[w] & vec_pos[w]);
            uint64_t nn = (rn[w] & vec_neg[w]);
            uint64_t pn = (rp[w] & vec_neg[w]);
            uint64_t np = (rn[w] & vec_pos[w]);
            acc += __builtin_popcountll(pp) + __builtin_popcountll(nn)
                 - __builtin_popcountll(pn) - __builtin_popcountll(np);
        }
        out_scores[r] = acc;
    }
}

/* ARM64 NEON vcntq_u8 accelerated bitplane GEMV (exact parity with SWAR64). */
void goldend_bitplane_gemv_neon(
    const uint64_t *mat_pos,
    const uint64_t *mat_neg,
    const uint64_t *vec_pos,
    const uint64_t *vec_neg,
    size_t rows,
    size_t words_per_row,
    int32_t *out_scores
) {
#if GOLDEND_HAS_NEON
    const uint8_t *vp8 = (const uint8_t *)vec_pos;
    const uint8_t *vn8 = (const uint8_t *)vec_neg;
    size_t bytes_per_row = words_per_row * 8;
    for (size_t r = 0; r < rows; ++r) {
        const uint8_t *rp8 = (const uint8_t *)(mat_pos + r * words_per_row);
        const uint8_t *rn8 = (const uint8_t *)(mat_neg + r * words_per_row);
        int32_t acc = 0;
        size_t b = 0;
        for (; b + 16 <= bytes_per_row; b += 16) {
            uint8x16_t mp = vld1q_u8(rp8 + b);
            uint8x16_t mn = vld1q_u8(rn8 + b);
            uint8x16_t qp = vld1q_u8(vp8 + b);
            uint8x16_t qn = vld1q_u8(vn8 + b);
            uint8x16_t same = vaddq_u8(vcntq_u8(vandq_u8(mp, qp)), vcntq_u8(vandq_u8(mn, qn)));
            uint8x16_t opp  = vaddq_u8(vcntq_u8(vandq_u8(mp, qn)), vcntq_u8(vandq_u8(mn, qp)));
            acc += (int32_t)vaddlvq_u8(same) - (int32_t)vaddlvq_u8(opp);
        }
        for (size_t w = b / 8; w < words_per_row; ++w) {
            const uint64_t *rp = mat_pos + r * words_per_row;
            const uint64_t *rn = mat_neg + r * words_per_row;
            acc += __builtin_popcountll(rp[w] & vec_pos[w])
                 + __builtin_popcountll(rn[w] & vec_neg[w])
                 - __builtin_popcountll(rp[w] & vec_neg[w])
                 - __builtin_popcountll(rn[w] & vec_pos[w]);
        }
        out_scores[r] = acc;
    }
#else
    goldend_bitplane_gemv_swar(mat_pos, mat_neg, vec_pos, vec_neg, rows, words_per_row, out_scores);
#endif
}
