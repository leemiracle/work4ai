import importlib.util, json
from pathlib import Path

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
