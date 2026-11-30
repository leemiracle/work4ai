import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "build_outline.py"
spec = importlib.util.spec_from_file_location("bo", SCRIPT)
bo = importlib.util.module_from_spec(spec); spec.loader.exec_module(bo)


def _row(name, layer="A", depth="full", mb=1, kind="dir", fate="", note=""):
    return {"name": name, "kind": kind, "layer": layer, "status": "冻结", "depth_tier": depth,
            "fate": fate, "size": f"{mb}M", "size_bytes": str(mb * 1024 * 1024),
            "files": "1", "last_commit": "-", "note": note}


def test_chunk_greedy_respects_caps_and_order():
    items = [_row(n, mb=500) for n in "abc"] + [_row(n) for n in "defgh"]
    batches = bo.chunk_greedy(items)
    assert all(len(b) <= bo.BATCH for b in batches)
    assert all(sum(1 for i in b if int(i["size_bytes"]) > bo.LARGE_BYTES) <= bo.MAX_LARGE
               for b in batches)
    assert [i["name"] for b in batches for i in b] == [i["name"] for i in items]


def test_make_outline_groups_and_flags():
    rows = [_row("t1", "C", "tombstone", kind="gone", fate="x"),
            _row("r1", "B"), _row("n1", "A"), _row("ap", "E", "appendix", mb=0, note="空")]
    doc = bo.make_outline(rows, v1_cards={"r1"})
    groups = {g: [b["items"] for b in doc["execution"]["batches"] if b["group"] == g]
              for g in ("tombstone", "diff", "full")}
    assert groups == {"tombstone": [["t1"]], "diff": [["r1"]], "full": [["n1"]]}
    by = {i["name"]: i for i in doc["items"]}
    assert by["r1"].get("refresh") is True and "refresh" not in by["n1"]
    assert by["t1"]["fate"] == "x" and by["t1"]["kind"] == "gone"
    assert by["ap"]["note"] == "空" and "ap" not in [n for b in doc["execution"]["batches"] for n in b["items"]]
    assert doc["version"] == 2


def test_diff_batches_respect_large_cap():
    """D 批（refresh）与 F 批同受 ≤2 大仓/批约束：下轮刷新时全部 full 都会变 refresh，不能靠 chunk_plain 漏掉上限。"""
    rows = [_row(n, mb=500) for n in ("r1", "r2", "r3")] + [_row("r4")]
    doc = bo.make_outline(rows, v1_cards={"r1", "r2", "r3", "r4"})
    diff = [b["items"] for b in doc["execution"]["batches"] if b["group"] == "diff"]
    assert diff == [["r1", "r2"], ["r3", "r4"]]                     # chunk_plain 会给 [["r1","r2","r3","r4"]]（3 大仓同批）
    assert [i["id"] for i in doc["execution"]["batches"]] == ["T1", "D1", "D2"]
