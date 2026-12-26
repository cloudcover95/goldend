# Security Policy (`goldend-osai-omega/1`)

## Sovereign Fail-Closed Invariants
- **Loopback Only:** Every optional transport endpoint binds strictly to `127.0.0.1` (`::1` / `localhost`). Wildcard binds, container sockets, and cloud telemetry are structurally rejected.
- **No Auto-Pulls:** `model_pull = False`, `mint = False`, `socket = False`, `layer_one = False`, `ue5_launch = False`, `ml_kem = False`, `rate = 0.05`.
- **Tamper-Evident Receipts:** Every mutating protocol frame passes the 6-vote Flagstaff AND gate before sealing `close = sha256(prev || pack || note)[:16]`.
- **Header-Only Kinship:** Recursive skill-pin kinship (`T67+` `16C1R`) inspects headers only (*Never body. Never fetch.*).
