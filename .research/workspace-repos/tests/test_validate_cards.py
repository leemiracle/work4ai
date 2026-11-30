import importlib.util, json
from pathlib import Path
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "validate_cards.py"
spec = importlib.util.spec_from_file_location("vc", SCRIPT)
vc = importlib.util.module_from_spec(spec); spec.loader.exec_module(vc)


def _full(name="x"):
    card = {g: {} for g in vc.GROUPS}
    card["基本信息"] = {"name": name, "tier": "A", "kind": "dir", "status": "活跃",
                       "depth_tier": "full", "scale": "1K", "一句话本质": "y"}
    card["证据锚点"] = {"key_files": ["README.md"]}
    card["uncertain"] = []
    return card


@pytest.fixture
def env(tmp_path: Path):
    res = tmp_path / "results"; res.mkdir()
    (res / "x.json").write_text(json.dumps(_full(), ensure_ascii=False), encoding="utf-8")
    bad = _full("y"); del bad["核心资产"]; bad["uncertain"] = "not list"
    (res / "y.json").write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
    tomb = {"基本信息": {"name": "t", "tier": "C", "status": "已收编", "depth_tier": "tombstone",
                       "fate": "code-projects/T"}, "uncertain": []}
    (res / "t.json").write_text(json.dumps(tomb, ensure_ascii=False), encoding="utf-8")
    badt = {"基本信息": {"name": "t2", "tier": "C", "status": "冻结", "depth_tier": "tombstone",
                        "fate": "?"}, "核心资产": {}}
    (res / "t2.json").write_text(json.dumps(badt, ensure_ascii=False), encoding="utf-8")
    (res / "ap.json").write_text(json.dumps(_full("ap"), ensure_ascii=False), encoding="utf-8")
    (res / "orphan.json").write_text("{}", encoding="utf-8")
    outline = {"items": [
        {"name": "x", "depth_tier": "full"}, {"name": "y", "depth_tier": "full"},
        {"name": "missing", "depth_tier": "full"}, {"name": "t", "depth_tier": "tombstone"},
        {"name": "t2", "depth_tier": "tombstone"}, {"name": "ap", "depth_tier": "appendix"}]}
    return outline, res


def test_non_strict_catches_structure_and_rules(env):
    outline, res = env
    errs = vc.validate(outline, res, strict=False, v1_compat=False)
    joined = "\n".join(errs)
    assert "missing" not in joined
    assert "y: 顶层键" in joined and "y: uncertain 须为数组" in joined
    assert "t2: 墓碑卡不得含 ['核心资产']" in joined and "t2: 墓碑 status 非法" in joined
    assert "ap: appendix 条目不得有 JSON" in joined
    assert "孤儿 JSON：orphan.json" in joined
    assert not any(e.startswith(("x:", "t:")) for e in errs)


def test_strict_reports_missing(env):
    outline, res = env
    assert any("missing: 缺 results/missing.json" in e
               for e in vc.validate(outline, res, strict=True, v1_compat=False))


def test_only_scope(env):
    outline, res = env
    assert vc.validate(outline, res, strict=False, v1_compat=False, only={"x", "t"}) == []


def test_v1_compat_ignores_new_fields(env):
    outline, res = env
    card = json.loads((res / "x.json").read_text(encoding="utf-8"))
    for k in ("status", "depth_tier"):
        card["基本信息"].pop(k)
    (res / "x.json").write_text(json.dumps(card, ensure_ascii=False), encoding="utf-8")
    for f in ("y", "t", "t2", "ap", "orphan"):
        (res / f"{f}.json").unlink()
    assert vc.validate({"items": [{"name": "x"}]}, res, strict=True, v1_compat=True) == []


def test_non_dict_and_bad_encoding_are_reported_not_crashes(env):
    outline, res = env
    (res / "x.json").write_text("[]", encoding="utf-8")
    (res / "t.json").write_text("null", encoding="utf-8")
    (res / "y.json").write_bytes('{"基本信息": {}}'.encode("gbk"))
    errs = vc.validate(outline, res, strict=False, v1_compat=False)
    joined = "\n".join(errs)
    assert "x: 顶层须为 JSON 对象，实得 list" in joined
    assert "t: 顶层须为 JSON 对象，实得 NoneType" in joined
    assert "y: JSON 解析失败" in joined or "y: " in joined  # 任一报错行即可，不得抛异常


def test_only_unknown_name_errors(env):
    outline, res = env
    errs = vc.validate(outline, res, strict=False, v1_compat=False, only={"nope"})
    assert errs == ["--only 含 outline 未定义的条目：['nope']"]
