# SPDX-License-Identifier: MIT
"""Drive deployment reconciliation (stage115, unpackaged).

Pure set/hash math over four snapshots: local pack zips, the live Drive
folder listing, the chat-delivery ledger, and the Drive deployment ledger.
Landing is verified only from the destination listing (exact filename +
size + md5 where exposed); an upload call returning, or a ledger row, is
never landing. Drive presence is not chat confirmation: guard v3 keeps
the next pack BLOCKED until Cloud confirms the highest pack in chat,
even when that pack is verified in Drive. The planner never proposes
delete/share/replace: a name already in Drive with mismatched size/md5
is a stop-and-report conflict, not an overwrite candidate, because a
bare repeated name overwrites the previous pack in hosted storage.
"""
from __future__ import annotations
import hashlib
from .core import PROTOCOL, RATE, BIND, FLAGS, gaia_receipt


def reconcile(local_packs, drive_files, chat_entries=(), drive_entries=()):
    """Classify every local pack against the Drive listing + ledgers.

    local_packs: [{pack, file, bytes, md5, sha256}]
    drive_files: [{name, size, md5Checksum, id, webViewLink}]
    chat_entries / drive_entries: ledger rows keyed by pack.
    """
    by_name = {}
    for f in drive_files:
        by_name.setdefault(f.get("name"), []).append(f)
    chat = {int(e["pack"]): e for e in chat_entries
            if e.get("channel") == "chat" and e.get("confirmed_by")}
    deployed = {int(e["pack"]): e for e in drive_entries if "pack" in e}
    rows, conflicts, duplicates = [], [], []
    for p in sorted(local_packs, key=lambda x: int(x["pack"])):
        n, name = int(p["pack"]), p["file"]
        hits = by_name.get(name, [])
        if len(hits) > 1:
            duplicates.append(name)
        hit = hits[0] if hits else None
        if hit is None:
            state = "missing_in_drive"
        elif int(hit.get("size") or -1) != int(p["bytes"]):
            state = "size_mismatch"
        elif p.get("md5") and hit.get("md5Checksum") \
                and hit["md5Checksum"] != p["md5"]:
            state = "md5_mismatch"
        else:
            state = "verified_in_drive"
        if state in ("size_mismatch", "md5_mismatch"):
            conflicts.append({"pack": n, "file": name, "state": state,
                              "local_bytes": int(p["bytes"]),
                              "drive_size": hit.get("size"),
                              "local_md5": p.get("md5"),
                              "drive_md5": hit.get("md5Checksum")})
        ledger = deployed.get(n)
        rows.append({
            "pack": n, "file": name, "bytes": int(p["bytes"]),
            "sha256": p.get("sha256"), "state": state,
            "drive_id": hit.get("id") if hit else None,
            "webViewLink": hit.get("webViewLink") if hit else None,
            "chat_confirmed": n in chat,
            "drive_ledger_row": bool(ledger),
            # ledger claiming deployment the listing cannot verify
            "ledger_unverified": bool(ledger) and state != "verified_in_drive",
        })
    highest = rows[-1] if rows else None
    missing = [r for r in rows if r["state"] == "missing_in_drive"]
    # Upload only when the highest pack itself is missing, and only with
    # no conflicts or duplicates anywhere: a conflicted name must never
    # be overwritten, and older packs predating the Drive folder are
    # reported, not re-uploaded en masse behind the chain head.
    upload_next = None
    if highest and highest["state"] == "missing_in_drive" \
            and not conflicts and not duplicates:
        upload_next = {"pack": highest["pack"], "file": highest["file"],
                       "bytes": highest["bytes"],
                       "sha256": highest["sha256"]}
    guard_ok = bool(highest and highest["chat_confirmed"])
    return {
        "rows": rows, "conflicts": conflicts, "duplicates": duplicates,
        "verified_in_drive": sum(r["state"] == "verified_in_drive"
                                 for r in rows),
        "missing_in_drive": [r["pack"] for r in missing],
        "ledger_unverified": [r["pack"] for r in rows
                              if r["ledger_unverified"]],
        "highest_pack": highest["pack"] if highest else None,
        "highest_state": highest["state"] if highest else None,
        "highest_chat_confirmed": guard_ok,
        "next_pack_blocked": not guard_ok,
        "upload_next": upload_next,
        "never": ["public_share", "delete", "replace", "fake_upload"],
    }


def inference(local_packs=(), drive_files=(), chat_entries=(),
              drive_entries=(), prev="0" * 16):
    r = reconcile(list(local_packs), list(drive_files),
                  list(chat_entries), list(drive_entries))
    note = (f"drive_deploy115 highest {r['highest_pack']} "
            f"{r['highest_state']} chat_confirmed "
            f"{r['highest_chat_confirmed']} verified "
            f"{r['verified_in_drive']} missing {r['missing_in_drive']} "
            f"conflicts {len(r['conflicts'])} guard v3")
    rec = gaia_receipt(note, prev,
                       hashlib.sha256(note.encode()).hexdigest()[:32])
    return {"protocol": PROTOCOL, "rate": RATE, "bind": BIND,
            "flags": dict(FLAGS), "reconcile": r, "receipt": rec,
            "close": rec["close"], "watts_measured": False}
