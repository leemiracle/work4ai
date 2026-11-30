import importlib.util
import re
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "render_prompt.py"
spec = importlib.util.spec_from_file_location("rp", SCRIPT)
rp = importlib.util.module_from_spec(spec); spec.loader.exec_module(rp)


def test_render_replaces_all_placeholders(tmp_path: Path):
    (tmp_path / "prompts").mkdir()
    (tmp_path / "outline.yaml").write_text(
        "items:\n  - {name: foo, tier: B, path: 'C:\\\\workspace\\\\foo', status: 冻结, scale: 1K/3 文件, fate: ''}\n",
        encoding="utf-8")
    (tmp_path / "prompts" / "full.md").write_text(
        "name={name} path={path} tier={tier} desc={layer_desc} scale={scale} status={status} "
        "out={out_path} fields={fields_path} w4a={work4ai_root} ex={example_path}", encoding="utf-8")
    out = rp.render("full", "foo", tmp_path)
    assert "name=foo" in out and "desc=B 自有知识库" in out
    assert "{" not in out and "}" not in out
    assert str(tmp_path / "results" / "foo.json") in out


def test_render_unknown_name_raises(tmp_path: Path):
    (tmp_path / "prompts").mkdir()
    (tmp_path / "outline.yaml").write_text("items: []\n", encoding="utf-8")
    (tmp_path / "prompts" / "full.md").write_text("x", encoding="utf-8")
    try:
        rp.render("full", "nope", tmp_path)
        assert False, "应抛 StopIteration"
    except StopIteration:
        pass


def test_real_templates_only_use_whitelisted_placeholders():
    allowed = {"{name}", "{path}", "{tier}", "{layer_desc}", "{scale}", "{status}", "{out_path}",
               "{fields_path}", "{work4ai_root}", "{example_path}", "{v1_json}", "{fate_hint}"}
    prompts = Path(rp.R) / "prompts"
    for kind in ("full", "diff", "tombstone"):
        found = set(re.findall(r"\{[^{}]*\}", (prompts / f"{kind}.md").read_text(encoding="utf-8")))
        assert found <= allowed, f"{kind}.md 含非白名单占位符：{sorted(found - allowed)}"
