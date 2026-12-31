"""Decision records pinned byte for byte.

These records were produced before the approval overlay (issue #79) existed. A decision made
without an overlay must stay exactly as it was: same keys, same key order, same values, same
``decision_id``. Only the engine version is masked, so a version bump does not break the pin.
"""

from __future__ import annotations

import hashlib
import json

from carveout.engine import check

from .conftest import make_pack, provision, rule

T1 = provision("t:1", "Synthetic provision one.")
T2 = provision("t:2", "Synthetic provision two.")

CASES = [
    {"a": True, "b": False, "c": False},
    {"a": True, "b": True, "c": True},
    {"a": True},
]

DECISION_IDS = [
    "4a0478d1690d986eb398f5abab5415f2feae08006d8dab8fc53c3a143d80cb36",
    "e3db969a51bb084f2178e9a940ef0250bcbab630b12d821780f032e94efe1acc",
    "db84c760cde8cdac02f97fc7e000d777ccaf5a80a30017724fb43ff05406ed8e",
    "fc8a051511b675490795a2724bfcb3d67e2dd07e6e0afbcde26dbe085a4eea59",
    "45f8506958ec30da48921eda5d989573c1f5ed73eb4a78bd9660c004f4c0c296",
    "a5e0665208b38df679a6719218aeb58694b614d650416895646912e11e4c99fc",
]
OUTPUT_SHA256 = "8e5c4752c61bace664562bac44acbec82fab3116a8932c21e97997abfd4d53e0"


def _pack():
    return make_pack(
        [
            rule("r1"),
            rule(
                "r2",
                applies="c",
                violated="a",
                cites=["t:2"],
                status="approved",
                review={"by": "x", "at": "2026-01-01"},
                cited_sha256={"t:2": T2.sha256},
            ),
        ],
        provisions=[T1, T2],
    )


def _records() -> list[dict]:
    p = _pack()
    return [
        check(p, facts, require_approved=ra, decided_at="2026-01-01T00:00:00Z").to_record()
        for facts in CASES
        for ra in (True, False)
    ]


def test_decision_ids_are_unchanged_without_an_overlay():
    assert [r["decision_id"] for r in _records()] == DECISION_IDS


def test_record_bytes_are_unchanged_without_an_overlay():
    out = []
    for rec in _records():
        assert "approvals" not in rec
        rec = {**rec, "engine_version": "<engine>"}
        out.append(json.dumps(rec, indent=2, ensure_ascii=False))
    got = hashlib.sha256("\n".join(out).encode("utf-8")).hexdigest()
    assert got == OUTPUT_SHA256
