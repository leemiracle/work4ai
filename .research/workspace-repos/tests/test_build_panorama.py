import importlib.util, json, subprocess, sys
from pathlib import Path
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "build_panorama.py"
spec = importlib.util.spec_from_file_location("bp", SCRIPT)
bp = importlib.util.module_from_spec(spec); spec.loader.exec_module(bp)

HDR = "name\tsize\tsize_bytes\tfiles\tsampled\tkind\tlast_commit\tmtime\tlayer\tdepth_tier\tstatus\tfate\tnote\n"


def test_build_tables_and_splice_idempotent(tmp_path: Path):
    tsv = tmp_path / "inv.tsv"
    tsv.write_text(HDR
                   + "x\t1M\t1048576\t3\t0\tdir\t-\t2026-12-01\tA\tfull\t活跃\t\t\n"
                   + "t\t-\t0\t0\t0\tgone\t-\t-\tC\ttombstone\t已收编\tcode-projects/T\t\n"
                   + "ap\t0B\t0\t0\t0\tdir\t-\t2026-12-01\tE\tappendix\t冻结\t\t空\n", encoding="utf-8")
    res = tmp_path / "results"; res.mkdir()
    (res / "x.json").write_text(json.dumps(
        {"基本信息": {"一句话本质": "本质" * 100}, "与work4ai关系": {"建议动作": "桥接互链"}},
        ensure_ascii=False), encoding="utf-8")
    table, apx = bp.build_tables(bp.read_tsv(tsv), res)
    assert "| A | **x** |" in table and ("本质" * 59 + "本…") in table and "| 桥接互链 | 活跃 |" in table
    assert "| 墓碑 | **t** |  | → code-projects/T | 已收编 |" in table
    assert "| `ap` | dir | 0B / 0 文件 | 空 |" in apx
    p = tmp_path / "pan.md"
    p.write_text("# h\n<!-- table:start -->\nOLD\n<!-- table:end -->\n"
                 "<!-- appendix:start -->\nOLD\n<!-- appendix:end -->\n", encoding="utf-8")
    once = bp.splice(bp.splice(p.read_text(encoding="utf-8"), bp.T_START, bp.T_END, table),
                     bp.A_START, bp.A_END, apx)
    twice = bp.splice(bp.splice(once, bp.T_START, bp.T_END, table), bp.A_START, bp.A_END, apx)
    assert once == twice and "OLD" not in once


def test_splice_missing_marker_raises(tmp_path: Path):
    p = tmp_path / "pan.md"; p.write_text("no markers\n", encoding="utf-8")
    try:
        bp.splice(p.read_text(encoding="utf-8"), bp.T_START, bp.T_END, "x")
        assert False, "应抛 SystemExit"
    except SystemExit:
        pass


def test_corrupt_card_raises_loudly(tmp_path: Path):
    tsv = tmp_path / "inv.tsv"
    tsv.write_text(HDR + "x\t1M\t1048576\t3\t0\tdir\t-\t2026-12-01\tA\tfull\t活跃\t\t\n", encoding="utf-8")
    res = tmp_path / "results"; res.mkdir()
    (res / "x.json").write_text('{"基本信息": {', encoding="utf-8")          # 截断的 JSON：不得静默成 {}
    with pytest.raises(SystemExit, match=r"\[卡损坏\] x\.json: .*validate_cards\.py") as ei:
        bp.build_tables(bp.read_tsv(tsv), res)
    # CLI 语义：SystemExit(字符串) 由解释器打到 stderr 并以 1 退出——端到端验证一次
    pan = tmp_path / "pan.md"; pan.write_text("x\n", encoding="utf-8")
    r = subprocess.run([sys.executable, str(SCRIPT), "--tsv", str(tsv), "--ghosts", str(tmp_path / "g.tsv"),
                        "--results", str(res), "--panorama", str(pan)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 1 and "[卡损坏] x.json" in r.stderr and "validate_cards.py" in r.stderr
    assert pan.read_text(encoding="utf-8") == "x\n"                          # 坏卡未写入全景


def test_assets_marker_constants_defined():
    assert bp.S_START == "<!-- assets:start -->" and bp.S_END == "<!-- assets:end -->"
    assert (bp.S_START, bp.S_END) not in ((bp.T_START, bp.T_END), (bp.A_START, bp.A_END), (bp.G_START, bp.G_END))
