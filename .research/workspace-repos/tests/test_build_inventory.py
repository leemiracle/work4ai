import datetime, importlib.util, subprocess
import os, time
from pathlib import Path
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "build_inventory.py"
spec = importlib.util.spec_from_file_location("bi", SCRIPT)
bi = importlib.util.module_from_spec(spec); spec.loader.exec_module(bi)
TODAY = datetime.date(2026, 12, 1)


def _git(p: Path, *cmd):
    subprocess.run(["git", "-C", str(p), *cmd], check=True, capture_output=True)


@pytest.fixture
def ws(tmp_path: Path):
    root = tmp_path / "ws"                               # 被盘点的根；分类文件放在根外（生产中位于观察者 work4ai 内）
    (root / "work4ai").mkdir(parents=True)               # 观察者，必须被忽略
    repo = root / "repo"; (repo / "d").mkdir(parents=True)
    (repo / "d" / "a.txt").write_text("x" * 10)
    _git(repo, "init", "-q"); _git(repo, "add", ".")
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "init")
    plain = root / "plain"; plain.mkdir()
    for i in range(3):
        (plain / f"f{i}.txt").write_text("y" * 100)
    (root / "empty").mkdir()
    (root / "loose.txt").write_text("z")
    meta = tmp_path / "meta.yaml"
    meta.write_text(
        "entries:\n"
        "  repo: {layer: A, depth: full}\n"
        "  plain: {layer: B, depth: full}\n"
        "  empty: {layer: E, depth: appendix}\n"
        "  loose.txt: {layer: E, depth: appendix}\n"
        "  ghost: {layer: C, depth: tombstone, status: 已收编, fate: 'code-projects/X'}\n",
        encoding="utf-8")
    return root, meta


def test_human_size():
    assert bi.human_size(0) == "0B" and bi.human_size(1023) == "1023B"
    assert bi.human_size(1024) == "1.0K" and bi.human_size(1536 * 1024) == "1.5M"


def test_build_rows_and_kinds(ws):
    root, meta = ws
    rows = bi.build(root, meta, TODAY)
    by = {r["name"]: r for r in rows}
    assert set(by) == {"repo", "plain", "empty", "loose.txt", "ghost"}
    assert "work4ai" not in by
    assert by["repo"]["kind"] == "git-repo" and by["repo"]["status"] == "活跃"
    assert by["plain"]["files"] == 3 and by["plain"]["size_bytes"] == 300
    assert by["empty"]["files"] == 0 and by["empty"]["size"] == "0B"
    assert by["loose.txt"]["kind"] == "file"
    assert by["ghost"]["kind"] == "gone" and by["ghost"]["fate"] == "code-projects/X"
    assert by["ghost"]["status"] == "已收编" and by["ghost"]["depth_tier"] == "tombstone"


def test_meta_missing_aborts(ws):
    root, meta = ws
    meta.write_text("entries:\n  repo: {layer: A, depth: full}\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="meta 缺项"):
        bi.build(root, meta, TODAY)


def test_bad_layer_aborts(ws):
    root, meta = ws
    meta.write_text(meta.read_text(encoding="utf-8").replace("layer: A", "layer: Z"), encoding="utf-8")
    with pytest.raises(SystemExit, match="meta 非法"):
        bi.build(root, meta, TODAY)


def test_check_passes_then_catches_bad_enum_and_pending(ws):
    root, meta = ws
    out = meta.parent / "out.tsv"                        # 产物写在被盘点根外，避免二次 build 把它当磁盘条目
    bi.write_tsv(bi.build(root, meta, TODAY), out)
    assert bi.check(out, 5) == []
    out.write_text(out.read_text(encoding="utf-8").replace("\tA\t", "\tQ\t"), encoding="utf-8")
    assert any("layer 非法" in e for e in bi.check(out, 5))
    meta.write_text(meta.read_text(encoding="utf-8").replace(
        "fate: 'code-projects/X'", "fate: '[待查]'"), encoding="utf-8")
    bi.write_tsv(bi.build(root, meta, TODAY), out)
    assert any("[待查]" in e for e in bi.check(out, 5))


def test_check_rejects_pending_classification(ws):
    root, meta = ws
    out = meta.parent / "out.tsv"
    meta.write_text(meta.read_text(encoding="utf-8").replace(
        "plain: {layer: B, depth: full}", "plain: {layer: B, depth: full, note: '[待分类]'}"), encoding="utf-8")
    bi.write_tsv(bi.build(root, meta, TODAY), out)
    assert any("plain: 仍有 [待分类]" in e for e in bi.check(out, 5))


def test_meta_only_non_tombstone_aborts(ws):
    root, meta = ws
    meta.write_text(meta.read_text(encoding="utf-8")
                    + "  vanished: {layer: A, depth: full}\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="墓碑缺 depth"):
        bi.build(root, meta, TODAY)


def test_dir_status_uses_newest_file_mtime(ws):
    root, meta = ws
    d = root / "plain"
    old = time.time() - 86400 * 400
    pinned = datetime.datetime(2026, 11, 21).timestamp()      # TODAY − 10 天，固定值，不依赖墙钟
    os.utime(d, (old, old))                                    # 目录自身 mtime 推到 400 天前
    for f in d.glob("*.txt"):
        os.utime(f, (pinned, pinned))                          # 文件 mtime 钉到固定日
    by = {r["name"]: r for r in bi.build(root, meta, TODAY)}
    assert by["plain"]["mtime"] == "2026-11-21" and by["plain"]["status"] == "活跃"
