#!/usr/bin/env python3
"""workspace 顶层盘点器：磁盘度量 × 人维护分类 → inventory TSV。

用法：
  python build_inventory.py              # 生成 inventory-2026-12.tsv
  python build_inventory.py --check      # 校验行数/枚举/无[待查]/[待分类]；exit 0/1
  python build_inventory.py --init-meta  # 为磁盘上尚无分类的名字追加骨架行
"""
from __future__ import annotations
import argparse, datetime, os, subprocess, sys
from pathlib import Path
import yaml

DEFAULT_WS = Path(r"C:\workspace")
DEFAULT_RESEARCH = DEFAULT_WS / "work4ai" / ".research" / "workspace-repos"
OBSERVER = "work4ai"
FILE_CAP = 200_000          # 超过即停止计数并标 sampled=1
ACTIVE_DAYS = 30
LAYERS = set("ABCDE")
DEPTHS = {"full", "tombstone", "appendix"}
STATUSES = {"活跃", "冻结", "冻结(有未提交)", "已收编", "已删除", "已迁移", "去向不明"}
TOMB_STATUS = {"已收编", "已删除", "已迁移", "去向不明"}
COLUMNS = ["name", "size", "size_bytes", "files", "sampled", "kind", "last_commit",
           "mtime", "layer", "depth_tier", "status", "fate", "note"]


def human_size(n: float) -> str:
    for unit in ("B", "K", "M", "G", "T"):
        if n < 1024 or unit == "T":
            return f"{n:.0f}{unit}" if unit == "B" else f"{n:.1f}{unit}"
        n /= 1024
    return f"{n:.1f}T"


def git(cmd: list[str], p: Path) -> str:
    r = subprocess.run(["git", "-C", str(p), *cmd], capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    return r.stdout.strip() if r.returncode == 0 else ""


def measure(p: Path) -> tuple[int, int, bool, float]:
    """(字节数, 文件数, 是否抽样, 已遍历文件的最新 mtime；无文件为 0)。"""
    if p.is_file():
        st = p.stat()
        return st.st_size, 1, False, st.st_mtime
    total = n = 0
    newest = 0.0
    for root, _dirs, files in os.walk(p):
        for f in files:
            n += 1
            try:
                st = os.stat(os.path.join(root, f))
            except OSError:
                pass
            else:
                total += st.st_size
                newest = max(newest, st.st_mtime)
            if n >= FILE_CAP:
                return total, n, True, newest
    return total, n, False, newest


def mtime_date(p: Path) -> str:
    return datetime.date.fromtimestamp(p.stat().st_mtime).isoformat()


def derive_status(kind: str, last_commit: str, mtime: str, dirty: bool,
                  today: datetime.date) -> str:
    d = last_commit if (kind == "git-repo" and last_commit) else mtime
    try:
        age = (today - datetime.date.fromisoformat(d)).days
    except ValueError:
        return "冻结"
    if age <= ACTIVE_DAYS:
        return "活跃"
    return "冻结(有未提交)" if dirty else "冻结"


def load_meta(meta_path: Path) -> dict:
    if not meta_path.exists():
        return {}
    doc = yaml.safe_load(meta_path.read_text(encoding="utf-8")) or {}
    return doc.get("entries") or {}


def disk_entries(ws: Path) -> list[str]:
    return sorted(e.name for e in ws.iterdir() if e.name != OBSERVER)


def build(ws: Path, meta_path: Path, today: datetime.date) -> list[dict]:
    meta = load_meta(meta_path)
    on_disk = disk_entries(ws)
    rows: list[dict] = []
    for name in on_disk:
        p, m = ws / name, meta.get(name)
        if m is None:
            raise SystemExit(f"[meta 缺项] {name} 不在 {meta_path.name}；先补分类再盘点")
        layer, depth = m.get("layer"), m.get("depth")
        if layer not in LAYERS or depth not in DEPTHS:
            raise SystemExit(f"[meta 非法] {name}: layer={layer!r} depth={depth!r}")
        kind = "git-repo" if (p / ".git").exists() else ("file" if p.is_file() else "dir")
        size_b, files, sampled, newest = measure(p)
        last_commit = git(["log", "-1", "--format=%cs"], p) if kind == "git-repo" else ""
        dirty = bool(git(["status", "--porcelain"], p)) if kind == "git-repo" else False
        mt = mtime_date(p)                               # 单文件取自身；空目录回退目录自身
        if kind != "file" and newest > 0:                # 目录取已遍历文件的最新 mtime（NTFS 目录 mtime 不随嵌套文件编辑变化）
            mt = datetime.date.fromtimestamp(newest).isoformat()
        status = m.get("status") or derive_status(kind, last_commit, mt, dirty, today)
        note = m.get("note", "")
        if dirty and status == "活跃":
            note = (note + "；" if note else "") + "⚠有未提交变更"
        rows.append(dict(name=name, size=human_size(size_b), size_bytes=size_b, files=files,
                         sampled=int(sampled), kind=kind, last_commit=last_commit or "-", mtime=mt,
                         layer=layer, depth_tier=depth, status=status, fate=m.get("fate", ""), note=note))
    for name, m in meta.items():                       # 墓碑：meta 有、磁盘无
        if name == OBSERVER or name in on_disk:
            continue
        if m.get("depth") != "tombstone":
            raise SystemExit(f"[墓碑缺 depth] {name}: meta 有、磁盘无，须改 depth: tombstone 并给 status/fate（当前 depth={m.get('depth')!r}）")
        if m.get("layer") not in LAYERS:
            raise SystemExit(f"[meta 非法] {name}: layer={m.get('layer')!r}")
        if m.get("status") not in TOMB_STATUS:
            raise SystemExit(f"[墓碑非法] {name}: status={m.get('status')!r} 须为 {sorted(TOMB_STATUS)}")
        if not m.get("fate"):
            raise SystemExit(f"[墓碑缺 fate] {name}")
        rows.append(dict(name=name, size="-", size_bytes=0, files=0, sampled=0, kind="gone",
                         last_commit="-", mtime="-", layer=m["layer"], depth_tier="tombstone",
                         status=m["status"], fate=m["fate"], note=m.get("note", "")))
    rows.sort(key=lambda r: (r["layer"], -r["size_bytes"], r["name"]))
    return rows


def write_tsv(rows: list[dict], out: Path) -> None:
    lines = ["\t".join(COLUMNS)]
    lines += ["\t".join(str(r[c]).replace("\t", " ") for c in COLUMNS) for r in rows]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")


def check(out: Path, expected: int) -> list[str]:
    if not out.exists():
        return [f"TSV 不存在：{out}"]
    lines = out.read_text(encoding="utf-8").splitlines()
    hdr = lines[0].split("\t")
    errs = [] if hdr == COLUMNS else [f"表头不符：{hdr}"]
    data = [dict(zip(hdr, l.split("\t"))) for l in lines[1:] if l.strip()]
    if len(data) != expected:
        errs.append(f"行数 {len(data)} ≠ 期望 {expected}")
    for r in data:
        if r["layer"] not in LAYERS:
            errs.append(f"{r['name']}: layer 非法 {r['layer']!r}")
        if r["depth_tier"] not in DEPTHS:
            errs.append(f"{r['name']}: depth 非法 {r['depth_tier']!r}")
        if r["status"] not in STATUSES:
            errs.append(f"{r['name']}: status 非法 {r['status']!r}")
        bad = [t for t in ("[待查]", "[待分类]") if t in r["fate"] or t in r["note"]]
        if bad:
            errs.append(f"{r['name']}: 仍有 {'/'.join(bad)}")
        if r["depth_tier"] == "tombstone" and not r["fate"]:
            errs.append(f"{r['name']}: 墓碑缺 fate")
    return errs


def init_meta(ws: Path, meta_path: Path) -> list[str]:
    existing = load_meta(meta_path)
    lines = meta_path.read_text(encoding="utf-8").rstrip("\n").split("\n") if meta_path.exists() else []
    if not existing:
        lines += ["# inventory-meta.yaml — 人维护的条目分类；build_inventory.py 读取",
                  "# layer: A 自有AI/研究项目 | B 自有知识库 | C 外部参考库 | D 基建/工具/工作目录 | E 非资产",
                  "# depth: full | tombstone | appendix；status 留空=按末次提交推导（≤30天活跃/否则冻结）",
                  "# 墓碑须给 status(已收编/已删除/已迁移/去向不明) 与 fate（去向路径）", "entries:"]
    added = []
    for name in disk_entries(ws):
        if name in existing:
            continue
        lines.append(f"  {name}: {{layer: E, depth: appendix, status: null, fate: '', note: '[待分类]'}}")
        added.append(name)
    meta_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return added


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ws", type=Path, default=DEFAULT_WS)
    ap.add_argument("--research", type=Path, default=DEFAULT_RESEARCH)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--init-meta", action="store_true")
    ap.add_argument("--expect", type=int, default=None)
    a = ap.parse_args()
    meta, out = a.research / "inventory-meta.yaml", a.research / "inventory-2026-12.tsv"
    if a.init_meta:
        added = init_meta(a.ws, meta)
        print("\n".join(added) if added else "(无新条目)")
        return 0
    if a.check:
        tombs = sum(1 for n, m in load_meta(meta).items() if n != OBSERVER and m.get("depth") == "tombstone")
        expected = a.expect if a.expect is not None else len(disk_entries(a.ws)) + tombs
        errs = check(out, expected)
        print("\n".join(errs) if errs else f"OK {expected} 行，枚举合法，无 [待查]/[待分类]")
        return 1 if errs else 0
    rows = build(a.ws, meta, datetime.date.today())
    write_tsv(rows, out)
    print(f"wrote {out} ({len(rows)} 行)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
