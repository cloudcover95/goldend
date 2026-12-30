# SPDX-License-Identifier: MIT
"""sov_editor120 — SceneForge emulation sandbox core for the Sov
node dashboard, aligned to JuniorHome.

The ENTIRE filter is applied to the dashboard as an editor:
Sov Globe routegraph nodes seed a StoneField 12x8 field; an
editor session mutates cells (set value, inject event, clear);
apply_filter() runs the full pipeline — coverage mask ->
centred anomaly -> goldend junior_absmean (via sceneforge
filter_parity, exact vs JuniorDrive winsor) -> LOD trit
scaling -> scene gate — and returns a close-chained receipt
on the SANDBOX chain (own genesis, labelled sandbox).
Emulation only: no live module links, GEP channels, or flags
are touched. Stdlib only, JUNIOR_SVD=0.
"""
from __future__ import annotations
import hashlib, json
from .sceneforge import filter_parity, STONEFIELD_CELLS, GRID_W, GRID_H

LOD = {-1: (6, 4), 0: (12, 8), 1: (24, 16)}
GENESIS = "sov-editor-sandbox"

def seed_from_nodes(nodes):
    """nodes: [{id, lat, lon, trit}] -> StoneField cells.
    lat -60..60 -> rows, lon -180..180 -> cols; cell value =
    mean trit of nodes landing in it; empty cells stay None
    (coverage mask, never invented)."""
    sums, counts = {}, {}
    for n in nodes:
        cx = min(GRID_W - 1, max(0, int((n["lon"] + 180) / 360 * GRID_W)))
        cy = min(GRID_H - 1, max(0, int((n["lat"] + 60) / 120 * GRID_H)))
        i = cy * GRID_W + cx
        sums[i] = sums.get(i, 0.0) + n["trit"]; counts[i] = counts.get(i, 0) + 1
    cells = [None] * STONEFIELD_CELLS
    for i, c in counts.items():
        cells[i] = sums[i] / c
    return cells

class EditorSession:
    def __init__(self, nodes):
        self.cells = seed_from_nodes(nodes)
        self.edits = 0
        self.prev = GENESIS

    def set_cell(self, idx, value):
        if not 0 <= idx < STONEFIELD_CELLS:
            raise ValueError("cell out of range")
        self.cells[idx] = value; self.edits += 1

    def inject_event(self, x, y, value):
        cx = min(GRID_W - 1, max(0, int(x * GRID_W)))
        cy = min(GRID_H - 1, max(0, int(y * GRID_H)))
        self.set_cell(cy * GRID_W + cx, value)

    def clear_cell(self, idx):
        if not 0 <= idx < STONEFIELD_CELLS:
            raise ValueError("cell out of range")
        self.cells[idx] = None; self.edits += 1

    def apply_filter(self):
        covered = [c for c in self.cells if c is not None]
        coverage = len(covered) / STONEFIELD_CELLS
        filled = [c if c is not None else 0.0 for c in self.cells]
        parity = filter_parity(filled)
        active = parity["active"]
        lod_trit = 1 if active > 48 else (0 if active > 0 else -1)
        w, h = LOD[lod_trit]
        gate = coverage >= 0.5 and active > 0
        mesh = {"w": w, "h": h, "cells": w * h}
        mh = hashlib.sha256(json.dumps(
            {"t": parity["trits"], "lod": lod_trit},
            sort_keys=True).encode()).hexdigest()[:16]
        body = {"sandbox": True, "edits": self.edits,
                "coverage": round(coverage, 4), "active": active,
                "parity_exact": parity["parity_exact"],
                "lod_trit": lod_trit, "mesh": mesh, "mesh_hash": mh,
                "gate_accept": gate, "prev": self.prev}
        close = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
        self.prev = close
        return dict(body, close=close, close16=close[:16])

def sov_editor120_status(prev="7d3188c2d017928f"):
    return {"slice": "sov_editor120", "prev_pack_close": prev,
            "sandbox_only": True, "grid": [GRID_W, GRID_H],
            "flags": {"fetch": False, "socket": False, "train": False}}
