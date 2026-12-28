"""Container provisions after lexcore#118 (carveout#104).

A container (an article whose text is in its numbered children, such as FPO article 12) used to
carry sha256(""), so every container had the same pin and a pin on one could never detect a
change. lexcore now derives a container's hash from its children, marks the row
``"container": true`` and gives its markers ``span: null`` and ``text: ""``.
"""

import json
from functools import cache

from carveout.corpus import Corpus, read_jsonl
from carveout.dsl import load_pack
from carveout.lint import explain_rule, lint_pack
from lexcore.hashing import EMPTY_SHA256

from .conftest import PACKS, REPO

VENDOR_CORPUS = REPO / "vendor" / "lexcore" / "corpus"
DETECTOR_CONTEXT = REPO / "tests" / "ingest" / "fixtures" / "detector_context.jsonl"
FPO_12 = "legislation-uk:uksi/2005/1529/article/12"
FPO_12_MARKER = "mc8c4443a2c"


@cache
def _pack(name):
    return load_pack(PACKS / name)


def test_empty_string_hash_constant():
    import hashlib

    assert hashlib.sha256(b"").hexdigest() == EMPTY_SHA256


def test_no_vendored_provision_is_pinned_to_the_empty_string_hash():
    files = sorted(VENDOR_CORPUS.glob("*/*.jsonl"))
    assert files
    bad = [p.id for f in files for p in read_jsonl(f) if p.sha256 == EMPTY_SHA256]
    assert bad == []


def test_no_fixture_or_pack_pin_is_the_empty_string_hash():
    rows = [json.loads(line) for line in DETECTOR_CONTEXT.open(encoding="utf-8")]
    assert rows and [r["id"] for r in rows if r["sha256"] == EMPTY_SHA256] == []
    for d in sorted(PACKS.iterdir()):
        if not (d / "pack.yaml").is_file():
            continue
        pack = _pack(d.name)
        for r in pack.rules:
            assert EMPTY_SHA256 not in r.cited_sha256.values(), (d.name, r.id)
            for c in r.all_cites():
                assert pack.corpus_index.sha256_of(c) != EMPTY_SHA256, (d.name, r.id, c)


def test_fpo_article_12_is_a_container_with_a_derived_hash():
    pack = _pack("uk-financial-promotion")
    corpus = pack.corpus_index
    art = corpus.get(FPO_12)
    assert art is not None and art.container and art.text == ""
    assert art.sha256 != EMPTY_SHA256
    assert art.sha256 == corpus.computed_sha256(FPO_12)
    assert corpus.children(FPO_12)


def test_container_marker_with_null_span_loads_and_resolves():
    pack = _pack("uk-financial-promotion")
    art = pack.corpus_index.get(FPO_12)
    m = art.marker(FPO_12_MARKER)
    assert m is not None and m.span is None and m.text == ""
    assert f"{FPO_12}#{FPO_12_MARKER}" in art.marker_refs()
    # the rule that handles the marker still lints clean and explains without a span
    assert not [i for i in lint_pack(pack) if i.blocking]
    rule = next(r for r in pack.rules if FPO_12 in r.all_cites())
    explained = explain_rule(pack, rule.id)
    cites = explained["cites"] + [c for ex in explained["exceptions"] for c in ex["cites"]]
    info = next(c for c in cites if c["id"] == FPO_12)
    assert info["sha256"] == art.sha256
    assert info["markers"] == [
        {"ref": f"{FPO_12}#{FPO_12_MARKER}", "kind": "exemption", "text": ""}
    ]


def test_container_marker_with_null_span_round_trips(tmp_path):
    rows = [
        {
            "id": "t:art1",
            "source": "t",
            "doc": "T",
            "path": ["art1"],
            "kind": "rule",
            "text": "",
            "sha256": "0" * 64,
            "container": True,
            "exception_markers": [
                {"marker_id": "m1", "kind": "exemption", "span": None, "text": "", "refs": []}
            ],
        }
    ]
    f = tmp_path / "t" / "T.jsonl"
    f.parent.mkdir()
    f.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    (p,) = read_jsonl(f)
    assert p.container and p.marker("m1").span is None and p.computed_sha256() is None
    c = Corpus.load(["t/T"], [tmp_path])
    assert c.get("t:art1").marker("m1").text == ""
