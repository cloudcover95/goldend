# STE+JEPA formation 6 — const λ=0.75, 12 rounds

12 rounds × (JEPA300 + STE40) = 480 STE steps, fresh checkpoint+head
per arm, same seeds/eval, continuous cosine (schedule_steps=480),
persistent AdamW, ~838 tok/s STE, elapsed 704.5s. Seal
`c31bb1dec2e27aa0`. Data:
`results/ste_jepa_12/ste_jepa_12_summary.json`.

| arm | ppl | jepa_cos | sigreg |
|---|---|---|---|
| control λ0 | 42.50 | 0.6015 | 0.133030 |
| const0.75 | 42.66 | 0.5848 | 0.064167 |

Verdict const0.75 vs control: sigreg **−51.8%**, cos **−0.0167**,
ppl +0.16. **Strict rule (cos ≥ ctrl−0.01) fails at 12 rounds**;
tradeoff rule (cos ≥ ctrl−0.02) holds. Cos still +0.0645 over
persistence 0.5203. No JEPA ppl-gain claim (CE-neutral within noise).

Trajectory: const0.75 sigreg monotone falling every JEPA phase
0.116688 → 0.064159 (−45.0% first→last), **no floor hit at 12
rounds**. Control sigreg flat/rising 0.127044 → 0.132991. Cos gap
widens with depth: formation5 6-round const0.75 cos 0.5821 /
sigreg 0.085740 (strict held, −34.4%/−0.0095 vs its control) →
12-round cos 0.5848 / sigreg 0.064167. Const0.75 cos plateaus
~0.583–0.585 from round 7 while control climbs 0.5932 → 0.6015.

Caveat: 12-round arms use schedule_steps=480 vs 240 at 6 rounds, so
ppl 42.5 vs 48.0 is schedule+depth, not depth alone; within-formation
arm comparison is exact.

Operating pick update: λ=0.75 remains tradeoff pick at depth
(−51.8% sigreg); strict-rule pick at 12 rounds would need λ≈0.5
(formation5 const0.5: −19.2%/−0.0028 at 6 rounds, untested at 12).
Next: const0.5 at 12 rounds for strict, or accept tradeoff λ0.75.
