# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""Standards-Compliant JSON-RPC 2.0 MCP Stdio Server for `goldend` (`socket=False`)."""
from __future__ import annotations

import io
import json
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from .agent_swarm_bus import BusStep, DurableTritBus, EqualSwarmRouter
from .forward_infer import run_forward_inference_pipeline
from .protocol import PROTOCOL_ID, RATE, ReceiptChain
from .trit_pack import text_to_field_vector, translate_i2s_rails, trit_delta_score_files, winsor_p95_absmean_pack

TOOLS: List[Dict[str, Any]] = [
    {
        "name": "goldend_pack_i2s",
        "description": "Pack continuous signals or text via Winsor-P95 -> junior_absmean -> 2-bit I2_S hex (gaia or ms rail).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "values": {"type": "array", "items": {"type": "number"}},
                "mode": {"type": "string", "enum": ["gaia", "ms"]},
            },
        },
    },
    {
        "name": "goldend_translate_rail",
        "description": "Losslessly translate 2-bit packed I2_S hex between 'gaia' (00=0,01=+1,10=-1) and 'ms' (-1,0,+1) rails.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "i2s_hex": {"type": "string"},
                "src": {"type": "string", "enum": ["gaia", "ms"]},
                "dst": {"type": "string", "enum": ["gaia", "ms"]},
            },
            "required": ["i2s_hex"],
        },
    },
    {
        "name": "goldend_seal_receipt",
        "description": "Validate Flagstaff 6-vote invariants and emit a prev->close SHA-256 receipt.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "domain": {"type": "string"},
                "action": {"type": "string"},
                "payload": {"type": "object"},
                "i2s_hex": {"type": "string"},
            },
            "required": ["action"],
        },
    },
    {
        "name": "goldend_delta_route",
        "description": "Zero-SVD ternary delta scorer & domain router across path->snippet mappings.",
        "inputSchema": {
            "type": "object",
            "properties": {"snippets": {"type": "object"}},
            "required": ["snippets"],
        },
    },
    {
        "name": "goldend_forward_infer",
        "description": "Execute local-first BPE + BitNet b1.58 STE + causal ternary forward inference (model_pull=False).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "max_new_tokens": {"type": "integer"},
            },
        },
    },
    {
        "name": "goldend_swarm_consensus",
        "description": "Run 5-peer equal-swarm ternary consensus & T67 16C1R header-only kinship verification.",
        "inputSchema": {
            "type": "object",
            "properties": {"task_prompt": {"type": "string"}},
        },
    },
]


class GoldendMCPServer:
    def __init__(self) -> None:
        self.chain = ReceiptChain(domain="goldend_mcp", runtime="os")
        self.router = EqualSwarmRouter()

    def dispatch_tool(self, name: str, args: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        a = dict(args or {})
        if name == "goldend_pack_i2s":
            mode = str(a.get("mode", "gaia"))
            vals = a.get("values")
            vec = [float(x) for x in vals] if isinstance(vals, list) and vals else text_to_field_vector(str(a.get("text", "goldend")), 32)
            return winsor_p95_absmean_pack(vec, mode=mode)
        if name == "goldend_translate_rail":
            hx = str(a["i2s_hex"])
            src = str(a.get("src", "gaia"))
            dst = str(a.get("dst", "ms"))
            return {"src": src, "dst": dst, "i2s_hex": translate_i2s_rails(hx, src=src, dst=dst)}
        if name == "goldend_seal_receipt":
            return self.chain.emit(
                action=str(a["action"]),
                payload=dict(a.get("payload") or {}),
                i2s_hex=str(a.get("i2s_hex", "24")),
            )
        if name == "goldend_delta_route":
            files = {str(k): str(v).encode("utf-8") for k, v in dict(a.get("snippets") or {}).items()}
            return trit_delta_score_files(files)
        if name == "goldend_forward_infer":
            return run_forward_inference_pipeline(
                prompt=str(a.get("prompt", "goldend forward trit")),
                max_new_tokens=int(a.get("max_new_tokens", 8)),
            )
        if name == "goldend_swarm_consensus":
            return self.router.run_consensus_round(str(a.get("task_prompt", "land sea handoff")))
        raise ValueError(f"Unknown goldend MCP tool: {name}")

    def handle_rpc(self, msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        method = msg.get("method", "")
        req_id = msg.get("id")
        if method.startswith("notifications/"):
            return None
        try:
            if method == "initialize":
                res: Dict[str, Any] = {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "goldend-mcp", "version": "0.1.0", "protocol": PROTOCOL_ID, "rate": RATE},
                }
            elif method == "ping":
                res = {"ok": True, "protocol": PROTOCOL_ID}
            elif method == "tools/list":
                res = {"tools": TOOLS}
            elif method == "tools/call":
                params = msg.get("params") or {}
                out = self.dispatch_tool(str(params.get("name", "")), params.get("arguments"))
                res = {"content": [{"type": "text", "text": json.dumps(out, sort_keys=True)}], "isError": False}
            else:
                return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}
            return {"jsonrpc": "2.0", "id": req_id, "result": res}
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": f"{type(exc).__name__}: {exc}"}], "isError": True},
            }


def selftest() -> Dict[str, Any]:
    srv = GoldendMCPServer()
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "goldend_pack_i2s", "arguments": {"text": "goldend mcp"}}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "goldend_swarm_consensus", "arguments": {"task_prompt": "verify mcp"}}},
    ]
    buf = io.StringIO()
    for r in requests:
        resp = srv.handle_rpc(r)
        if resp is not None:
            buf.write(json.dumps(resp) + "\n")
    lines = [json.loads(ln) for ln in buf.getvalue().splitlines() if ln.strip()]
    assert len(lines) == 4
    assert len(lines[1]["result"]["tools"]) == 6
    assert lines[2]["result"]["isError"] is False
    swarm_out = json.loads(lines[3]["result"]["content"][0]["text"])
    assert swarm_out["ok"] is True and len(swarm_out["close"]) == 16

    with tempfile.TemporaryDirectory() as td:
        bus = DurableTritBus(Path(td) / "mcp_bus.sqlite3")
        try:
            r1 = bus.execute_durable_pipeline("mcp-1", [BusStep("s1", lambda _c: {"ok": True})])
            r2 = bus.execute_durable_pipeline("mcp-1", [BusStep("s1", lambda _c: {"ok": True})])
            assert r1["ok"] and r2["replay_ham_pq_drift"] == 0 and len(r2["replayed_steps"]) == 1
        finally:
            bus.close()

    return {
        "protocol": PROTOCOL_ID,
        "selftest": "PASS",
        "tools_verified": len(TOOLS),
        "swarm_close": swarm_out["close"],
        "bus_close": r1["tip_close"],
    }


def main(argv: Optional[List[str]] = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if "--selftest" in args:
        print(json.dumps(selftest(), indent=2))
        return 0
    srv = GoldendMCPServer()
    for raw in sys.stdin:
        s = raw.strip()
        if not s:
            continue
        resp = srv.handle_rpc(json.loads(s))
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
