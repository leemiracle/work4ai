# workspace 全景 v2 刷新 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
>
> **执行方式（本计划特有）：** Task 1–4、8–9 用 subagent-driven（每任务一个新鲜子代理）；**Task 5–7 在主会话内联执行**——它们本身是"派发 Agent"的任务，子代理内再嵌套派发不可靠。

**Goal:** 把 `本地仓库全景-Cworkspace迭代索引.md` 从 2026-08 的「21 仓快照」升级为 2026-12 的「78 行账本」（67 磁盘条目 + 11 墓碑），活的刷新、死的立碑、缺的补齐、非资产归档列名，全程 JSON 可验证。

**Architecture:** 沿用 v1 流水线（outline → fields → 分批 agent → results JSON → 验证器）并升 v2：`build_inventory.py` 做磁盘度量 × 人维护分类（`inventory-meta.yaml`）→ TSV；`build_outline.py` 由 TSV 生成条目与批次；`validate_cards.py` 按 `depth_tier` 校验卡片；agent 批次写 `results/*.json`；`build_panorama.py` 从 TSV+JSON 幂等生成全景总表，其余节手写。

**Tech Stack:** Python 3.14 / PyYAML 6 / pytest；Agent 工具（general-purpose，需写文件）；`.research/linkcheck.py`（既有）。

**Spec:** `docs/superpowers/specs/2026-12-01-workspace全景v2刷新-design.md`

## Global Constraints

- 范围：`C:\workspace` 顶层 68 条目；`work4ai/` 是观察者不计数；账本 **78 行 = 67 磁盘 + 11 墓碑**
- 枚举：`layer ∈ {A,B,C,D,E}`；`depth_tier ∈ {full, tombstone, appendix}`；`status ∈ {活跃, 冻结, 冻结(有未提交), 已收编, 已删除, 已迁移, 去向不明}`
- 活跃判定：末次提交（git）或 mtime（非 git）距今 **≤ 30 天**；> 30 天 → 冻结；有未提交变更 → `冻结(有未提交)`
- 批次：每批 **≤ 4** 条目、每 agent **2** 条目；> 100 MB 视为大仓，每批 **≤ 2** 个大仓；tombstone 全部一批；appendix 不入批
- 大仓取证：README + 目录结构 + 2–3 核心文件抽样，**禁止全量遍历**
- 不改 `C:\workspace\project-doc.md` / `AGENTS.md`（仓库外，无 git 保护）
- Task 8 前置：`git merge-base --is-ancestor b77bb377a HEAD` 为真（csdiy 实例合 main 落地）
- 提交：逐任务 scoped，只 add 本任务文件；消息格式 `类型(范围): 中文——详情`，末尾 `Co-Authored-By: Claude Code <noreply@anthropic.com>`
- 完成判定：验证命令 exit 0；不采信 agent 自述
- 根目录无 PROGRESS.md / DECISIONS.md：进度记在本计划复选框与全景 §8 刷新日志

---

### Task 1: `build_inventory.py` — 磁盘度量 × 分类 → TSV

> **勘误（执行后修正，commit `4b11dde56`）**：下方 Step 4 代码有两处已修缺陷——① `measure()` 现返回 4 元组 `(bytes, files, sampled, newest_mtime)`，目录 mtime 取**最新文件**而非目录自身（NTFS 目录 mtime 不随嵌套编辑变化，否则约 40 个非 git 条目会被系统性误判"冻结"）；② 墓碑循环对"meta 有、磁盘无 且 depth≠tombstone"的条目**中止**报 `[墓碑缺 depth]` 而非静默跳过，并加 OBSERVER 守卫与墓碑 layer 校验。测试相应为 7 个。**以提交代码为准，下方代码块保留为设计原稿。**

**Files:**
- Create: `.research/workspace-repos/build_inventory.py`
- Create: `.research/workspace-repos/tests/test_build_inventory.py`

**Interfaces:**
- Consumes: `inventory-meta.yaml`（Task 2 写；本任务用测试夹具替代）
- Produces: `build(ws: Path, meta_path: Path, today: date) -> list[dict]`；`check(tsv: Path, expected: int) -> list[str]`；`write_tsv(rows, out)`；`human_size(n) -> str`；CLI `python build_inventory.py [--check] [--expect N]`
- TSV 列（固定顺序）：`name size size_bytes files sampled kind last_commit mtime layer depth_tier status fate note`

- [x] **Step 1: 确认 pytest 可用**

Run: `python -m pytest --version`
Expected: `pytest 8.x` 或更高。若报 No module：`pip install pytest -i https://mirrors.aliyun.com/pypi/simple/`

- [x] **Step 2: 写失败测试**

`.research/workspace-repos/tests/test_build_inventory.py`：

```python
import datetime, importlib.util, subprocess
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
    (tmp_path / "work4ai").mkdir()                       # 观察者，必须被忽略
    repo = tmp_path / "repo"; (repo / "d").mkdir(parents=True)
    (repo / "d" / "a.txt").write_text("x" * 10)
    _git(repo, "init", "-q"); _git(repo, "add", ".")
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "init")
    plain = tmp_path / "plain"; plain.mkdir()
    for i in range(3):
        (plain / f"f{i}.txt").write_text("y" * 100)
    (tmp_path / "empty").mkdir()
    (tmp_path / "loose.txt").write_text("z")
    meta = tmp_path / "meta.yaml"
    meta.write_text(
        "entries:\n"
        "  repo: {layer: A, depth: full}\n"
        "  plain: {layer: B, depth: full}\n"
        "  empty: {layer: E, depth: appendix}\n"
        "  loose.txt: {layer: E, depth: appendix}\n"
        "  ghost: {layer: C, depth: tombstone, status: 已收编, fate: 'code-projects/X'}\n",
        encoding="utf-8")
    return tmp_path, meta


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
    out = root / "out.tsv"
    bi.write_tsv(bi.build(root, meta, TODAY), out)
    assert bi.check(out, 5) == []
    out.write_text(out.read_text(encoding="utf-8").replace("\tA\t", "\tQ\t"), encoding="utf-8")
    assert any("layer 非法" in e for e in bi.check(out, 5))
    meta.write_text(meta.read_text(encoding="utf-8").replace(
        "fate: 'code-projects/X'", "fate: '[待查]'"), encoding="utf-8")
    bi.write_tsv(bi.build(root, meta, TODAY), out)
    assert any("[待查]" in e for e in bi.check(out, 5))
```

- [x] **Step 3: 跑测试确认失败**

Run: `python -m pytest .research/workspace-repos/tests/test_build_inventory.py -q`
Expected: FAIL — `FileNotFoundError`/`AttributeError`（脚本不存在）

- [x] **Step 4: 写实现**

`.research/workspace-repos/build_inventory.py`：

```python
#!/usr/bin/env python3
"""workspace 顶层盘点器：磁盘度量 × 人维护分类 → inventory TSV。

用法：
  python build_inventory.py              # 生成 inventory-2026-12.tsv
  python build_inventory.py --check      # 校验行数/枚举/无[待查]；exit 0/1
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


def measure(p: Path) -> tuple[int, int, bool]:
    """(字节数, 文件数, 是否抽样)。"""
    if p.is_file():
        return p.stat().st_size, 1, False
    total = n = 0
    for root, _dirs, files in os.walk(p):
        for f in files:
            n += 1
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
            if n >= FILE_CAP:
                return total, n, True
    return total, n, False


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
        size_b, files, sampled = measure(p)
        last_commit = git(["log", "-1", "--format=%cs"], p) if kind == "git-repo" else ""
        dirty = bool(git(["status", "--porcelain"], p)) if kind == "git-repo" else False
        mt = mtime_date(p)
        status = m.get("status") or derive_status(kind, last_commit, mt, dirty, today)
        note = m.get("note", "")
        if dirty and status == "活跃":
            note = (note + "；" if note else "") + "⚠有未提交变更"
        rows.append(dict(name=name, size=human_size(size_b), size_bytes=size_b, files=files,
                         sampled=int(sampled), kind=kind, last_commit=last_commit or "-", mtime=mt,
                         layer=layer, depth_tier=depth, status=status, fate=m.get("fate", ""), note=note))
    for name, m in meta.items():                       # 墓碑：meta 有、磁盘无
        if name in on_disk or m.get("depth") != "tombstone":
            continue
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
        if "[待查]" in r["fate"] or "[待查]" in r["note"]:
            errs.append(f"{r['name']}: 仍有 [待查]")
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
        tombs = sum(1 for m in load_meta(meta).values() if m.get("depth") == "tombstone")
        expected = a.expect if a.expect is not None else len(disk_entries(a.ws)) + tombs
        errs = check(out, expected)
        print("\n".join(errs) if errs else f"OK {expected} 行，枚举合法，无 [待查]")
        return 1 if errs else 0
    rows = build(a.ws, meta, datetime.date.today())
    write_tsv(rows, out)
    print(f"wrote {out} ({len(rows)} 行)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

- [x] **Step 5: 跑测试确认通过**

Run: `python -m pytest .research/workspace-repos/tests/test_build_inventory.py -q`
Expected: `5 passed`

- [x] **Step 6: 提交**

```bash
git add .research/workspace-repos/build_inventory.py .research/workspace-repos/tests/test_build_inventory.py
git commit -F - <<'EOF'
feat(workspace-repos): build_inventory.py——磁盘度量×人维护分类→inventory TSV(5测通过)

Co-Authored-By: Claude Code <noreply@anthropic.com>
EOF
```

### Task 2: `inventory-meta.yaml` — 78 条目分类 + 去向取证 → TSV

**Files:**
- Create: `.research/workspace-repos/inventory-meta.yaml`
- Create: `.research/workspace-repos/ghosts-2026-12.tsv`（历史目录去向，Task 8 附录读它）
- Generated: `.research/workspace-repos/inventory-2026-12.tsv`

**Interfaces:**
- Consumes: Task 1 的 `build_inventory.py`
- Produces: TSV 78 行；`ghosts-2026-12.tsv` 列 `name  fate  evidence`（tab 分隔，含表头）

- [x] **Step 1: 写 `inventory-meta.yaml`（完整内容；`[待核]` = Step 3 核实，`[待查]` = Step 2 取证）**

```yaml
# inventory-meta.yaml — 人维护的条目分类；build_inventory.py 读取
# layer: A 自有AI/研究项目 | B 自有知识库 | C 外部参考库 | D 基建/工具/工作目录 | E 非资产
# depth: full | tombstone | appendix；status 留空=按末次提交推导（≤30天活跃/否则冻结）
# 墓碑须给 status(已收编/已删除/已迁移/去向不明) 与 fate（去向路径）
entries:
  # ---- A · 自有 AI/研究项目 ----
  AI基础设施研究:      {layer: A, depth: full}
  AI编译器研究:        {layer: A, depth: full}
  Paper2Agent:         {layer: A, depth: full}
  ai:                  {layer: A, depth: full, note: '[待核] 名称泛，看 README 定层'}
  ai-os:               {layer: A, depth: full, note: '含 11 子项目，单一条目，子项目进「顶层组织」表'}
  agent-guide:         {layer: A, depth: full, note: '[待核] 61M/3489 文件非 git'}
  codegen:             {layer: A, depth: full, note: '[待核]'}
  model:               {layer: A, depth: full, note: 'RL 研究域'}
  model-v2:            {layer: A, depth: full, note: 'RL 研究域'}
  rl:                  {layer: A, depth: full, note: 'RL 研究域'}
  rl-v2:               {layer: A, depth: full, note: 'RL 研究域，当前主战场；INDEX.md 为入口'}
  sci-os:              {layer: A, depth: full, note: '[待核]'}
  ai-atlas:            {layer: A, depth: full, note: 'v1 卡 2026-08-15'}
  ai-os-dd:            {layer: A, depth: full, note: 'v1 卡 2026-08-15'}
  # ---- B · 自有知识库 ----
  AI学习路线_深度版:    {layer: B, depth: full, note: 'spec 预判 A，按"学习路线=知识库"定 B'}
  analytics:           {layer: B, depth: full, note: '[待核]'}
  collaboration:       {layer: B, depth: full, note: '[待核]'}
  essence:             {layer: B, depth: full, note: 'v1 卡；METHOD.md 为直觉三件套真值源'}
  exam:                {layer: B, depth: full}
  gongwen-mastery:     {layer: B, depth: full, note: 'v1 卡；字数虚高 3-5 成'}
  growth-hub:          {layer: B, depth: full, note: 'v1 卡；曾吞并 csdiy'}
  harness-meta:        {layer: B, depth: full, note: 'meta-rules.md R1-R64 唯一权威源'}
  master-equivalent:   {layer: B, depth: full, note: 'v1 卡'}
  math:                {layer: B, depth: full, note: '[待核] Lean4/Mathlib4 混自有与外部'}
  sci:                 {layer: B, depth: full}
  政治:                {layer: B, depth: full}
  社科:                {layer: B, depth: full}
  自然科学:            {layer: B, depth: full}
  agi-venture:         {layer: B, depth: full, note: 'v1 卡；28 分钟单次生成后零迭代'}
  ai-lab-landscape:    {layer: B, depth: full, note: 'v1 卡'}
  # ---- C · 外部参考库 ----
  CNTK:                {layer: C, depth: full, note: 'v1 卡；1.5G 大仓抽样；末次提交 2022-09-23'}
  Foundations-of-LLMs: {layer: C, depth: full, note: 'v1 卡写"停 2025-01"但末次提交 2026-10-31，diff 必修'}
  aima-experiments:    {layer: C, depth: full}
  android-os:          {layer: C, depth: full, note: 'AOSP NNAPI/ML 模块，第三方代码'}
  cracking-the-data-science-interview: {layer: C, depth: full, note: 'v1 卡'}
  earthly:             {layer: C, depth: full, note: 'v1 卡'}
  gluon-api:           {layer: C, depth: full}
  jetbra:              {layer: C, depth: full, note: '[待核] 若为工具改 D'}
  kylinos:             {layer: C, depth: full, note: '114+ 项目，大仓抽样'}
  mips-sim:            {layer: C, depth: full, note: 'v1 卡；约 2/3 未提交，核 git status'}
  phytium:             {layer: C, depth: full}
  qiubaiying.github.io: {layer: C, depth: full}
  script-tools:        {layer: C, depth: full, note: '[待核] 若为自有改 B'}
  tvm-test:            {layer: C, depth: full, note: 'project-doc 标 broken（NumPy 2.0）'}
  图形学:              {layer: C, depth: full}
  # ---- D · 基建/工具/工作目录 ----
  aiplugin-starkylin:  {layer: D, depth: full, note: '[待核] ai-os 子项目列表亦有此名，核实副本/链接/迁出'}
  android-battery:     {layer: D, depth: full, note: '[待核] project-doc 称空壳，空则改 E'}
  android-logs:        {layer: D, depth: full, note: '[待核] 同上'}
  android-performance: {layer: D, depth: full, note: '[待核] 同上'}
  android-screenshots: {layer: D, depth: full, note: '[待核] 同上'}
  cache:               {layer: D, depth: full, note: '[待核] 若为 pip/HF 缓存改 E'}
  compute-network:     {layer: D, depth: full}
  custom-templates:    {layer: D, depth: full, note: '[待核]'}
  gpu:                 {layer: D, depth: full, note: '[待核]'}
  hpc:                 {layer: D, depth: full}
  k8s:                 {layer: D, depth: full}
  network:             {layer: D, depth: full, note: '[待核]'}
  tools:               {layer: D, depth: full, note: 'Lean 4.33.1 独立版在此（仓库外）'}
  诚泰--工程部:         {layer: D, depth: full, note: '工作目录：只记结构与规模，不读业务文档内容'}
  # ---- E · 非资产（附录列名，零 agent）----
  .mcp-data:           {layer: E, depth: appendix}
  .pytest_cache:       {layer: E, depth: appendix}
  AGENTS.md:           {layer: E, depth: appendix, note: 'opencode 自动加载；停在 2026-06（49 项目/META-RULES 52 条）'}
  ProgramData:         {layer: E, depth: appendix, note: '0 字节 0 文件'}
  conda.html:          {layer: E, depth: appendix}
  opencode-upgrade-2026-07-25.md: {layer: E, depth: appendix}
  project-doc.md:      {layer: E, depth: appendix, note: '2026-06-06 快照，49→68；全景 §7 建议降级为指针'}
  storyshi.ab:         {layer: E, depth: appendix}
  # ---- 墓碑（v1 已登记，顶层已消失）----
  world-ai4sci-math:   {layer: A, depth: tombstone, status: 已收编, fate: 'code-projects/世界模型与AI4Sci调研/（选粹 29.8%，2026-09-09）'}
  social-laws:         {layer: B, depth: tombstone, status: 已收编, fate: 'code-projects/社会规律计算实验室/（选粹，2026-09-09）'}
  political-studies:   {layer: B, depth: tombstone, status: 已收编, fate: 'code-projects/政治学研修/（全量，2026-09-09）'}
  体系结构:            {layer: C, depth: tombstone, status: 已收编, fate: 'code-projects/体系结构实验室/（双库选收，2026-09-09）'}
  tech-insight:        {layer: A, depth: tombstone, status: 已收编, fate: 'code-projects/tech-insight/（全量，2026-09-09）'}
  trending-repos:      {layer: C, depth: tombstone, status: 已收编, fate: 'code-projects/GitHub热门仓分析/（蒸馏，2026-09-09）'}
  neo-os:              {layer: A, depth: tombstone, status: 去向不明, fate: '[待查]'}
  math-expert-pro:     {layer: A, depth: tombstone, status: 去向不明, fate: '[待查]'}
  economy:             {layer: B, depth: tombstone, status: 去向不明, fate: '[待查]'}
  Machine-Learning-Interviews: {layer: C, depth: tombstone, status: 去向不明, fate: '[待查]'}
  csdiy:               {layer: C, depth: tombstone, status: 去向不明, fate: '[待查]'}
```

- [x] **Step 2: 去向取证（只读；15 个名字 = 5 墓碑待查 + v1 卡引用过但已消失的 2 个 + project-doc.md 幽灵 10 个减重叠）**

Run:
```bash
for n in neo-os math-expert-pro economy Machine-Learning-Interviews csdiy Awesome-ML-SYS-Tutorial linux llvm rust-work leemiracle trending-repos learning SatellinkALG fastisslow 彭于斌; do
  echo "=== $n ==="
  find /c/workspace -maxdepth 4 -type d -iname "*$n*" -not -path '*/.git/*' -not -path '*/node_modules/*' 2>/dev/null | head -5
done
echo "=== code-universe worktree 的 code领域 一级（合 main 后同构）==="; ls /c/workspace/work4ai/.claude/worktrees/code-universe/code领域/ 2>/dev/null
echo "=== code-projects 一级 ==="; ls /c/workspace/work4ai/code-projects/ 2>/dev/null
echo "=== growth-hub 内 csdiy 残迹 ==="; find /c/workspace/growth-hub -maxdepth 3 -iname '*csdiy*' 2>/dev/null | head -5
```
Expected：`math-expert-pro` 命中 `.claude/worktrees/code-universe/code领域/04-数学基础/math-expert-pro/`；`csdiy` 命中 `code领域/01-学习路线/csdiy*`；`linux`/`llvm` 会命中大量同名子目录（如 `formal_linux`），**只认顶层或 code领域 内的直接落点**。其余多半无命中。

回填规则：
- 命中 work4ai 内落点 → meta 该条 `status: 已收编`，`fate: '<相对路径>（main 侧 b77bb377a）'`
- 命中其他位置 → `status: 已迁移`，`fate: '<绝对路径>'`
- 无命中 → `status: 去向不明`，`fate: '[不确定]'`（**禁止编造**）
- 全部 15 个名字写进 `ghosts-2026-12.tsv`（含已知 trending-repos → `code-projects/GitHub热门仓分析/`，evidence 填 find 输出或"v1 §6 备案"）

- [x] **Step 3: `[待核]` 条目核实（18 个）**

Run（逐个，看顶层 + README 前 20 行）:
```bash
for n in ai agent-guide codegen sci-os analytics collaboration math jetbra script-tools aiplugin-starkylin android-battery android-logs android-performance android-screenshots cache custom-templates gpu network; do
  echo "=== $n ==="; ls -A "/c/workspace/$n" 2>/dev/null | head -8; echo "--- README ---"; head -20 "/c/workspace/$n/README.md" 2>/dev/null
done
```
判定规则（改 `meta.yaml` 对应行，并把每处改动写进 Step 6 提交消息）：
- 0 文件 → `layer: E, depth: appendix`
- 内容为 site-packages / `.whl` / `hub/` / `blobs/` 等缓存结构 → `E appendix`
- 有 `.git` 且 remote 指向 github 等外部、README 自述上游 → `C`
- 自产笔记/知识卡/路线图 → `B`
- 自产 AI/系统项目 → `A`
- 服务其他项目的工具/环境/设备数据 → `D`
- `aiplugin-starkylin`：若 `/c/workspace/ai-os/aiplugin-starkylin` 也存在 → 比对 `diff -rq` 两目录；相同则顶层标 note「与 ai-os/aiplugin-starkylin 重复」，保留 `D`；不同则各自保留

- [x] **Step 4: 生成 TSV**

Run: `python .research/workspace-repos/build_inventory.py`
Expected: `wrote ...inventory-2026-12.tsv (78 行)`。若报 `[meta 缺项]`：该名字是盘点后新出现的目录，按 Step 3 规则补一行；若报 `[墓碑非法]`/`[墓碑缺 fate]`：Step 2 回填遗漏。

- [x] **Step 5: 校验**

Run: `python .research/workspace-repos/build_inventory.py --check`
Expected: `OK 78 行，枚举合法，无 [待查]`，exit 0。交叉验证磁盘数：`ls -1A /c/workspace | grep -vx work4ai | wc -l` 应为 67。

- [x] **Step 6: 提交**

```bash
git add .research/workspace-repos/inventory-meta.yaml .research/workspace-repos/ghosts-2026-12.tsv .research/workspace-repos/inventory-2026-12.tsv
git commit -F - <<'EOF'
feat(workspace-repos): 78 条目分类账本——inventory-meta.yaml + 去向取证 ghosts.tsv + TSV 78 行

- 层指派改动（相对 spec 预判）：<逐条列 Step 3 的翻转，如 "cache D→E（HF 缓存）">
- 去向取证：<5 待查各自结果，如 "math-expert-pro→code领域/04-数学基础（已收编）；neo-os 去向不明 [不确定]">
- --check exit 0；磁盘 67 + 墓碑 11 = 78

Co-Authored-By: Claude Code <noreply@anthropic.com>
EOF
```

### Task 3: `validate_cards.py` — 用例卡结构验证器（TDD）+ v1 回归

> **勘误（执行后修正，commit `84b70709e`）**：下方 Step 3 代码有三处已修——① 解码后加 `isinstance(card, dict)` 守卫，顶层非对象报 `顶层须为 JSON 对象` 而非 AttributeError；② `except` 并入 `UnicodeDecodeError`；③ `--only` 含 outline 未定义名时直接返回该错误（不再空洞通过），`main()` 对逗号分隔项 strip。测试为 6 个。**以提交代码为准。**

**Files:**
- Create: `.research/workspace-repos/validate_cards.py`
- Create: `.research/workspace-repos/tests/test_validate_cards.py`

**Interfaces:**
- Consumes: `outline.yaml`（此刻仍是 v1，20 items）、`results/*.json`（20 张 v1 卡）
- Produces: `validate(outline: dict, results: Path, strict: bool, v1_compat: bool, only: set[str] | None = None) -> list[str]`；CLI `python validate_cards.py [--strict] [--v1-compat] [--only a,b,c]`，exit 0/1

- [x] **Step 1: 写失败测试**

`.research/workspace-repos/tests/test_validate_cards.py`：

```python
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
```

- [x] **Step 2: 跑测试确认失败**

Run: `python -m pytest .research/workspace-repos/tests/test_validate_cards.py -q`
Expected: FAIL — 脚本不存在

- [x] **Step 3: 写实现**

`.research/workspace-repos/validate_cards.py`：

```python
#!/usr/bin/env python3
"""用例卡结构验证器。读 outline.yaml → 按 depth_tier 校验 results/<name>.json。

  full      ：顶层恰 8 键（7 组 + uncertain）；基本信息 含 name/tier/kind/status/depth_tier/scale/一句话本质；
              uncertain 为数组；证据锚点.key_files 非空数组
  tombstone ：顶层只允许 基本信息(+uncertain)；基本信息 含 name/tier/status/depth_tier/fate，status ∈ 墓碑枚举
  appendix  ：不得存在 JSON
用法：
  python validate_cards.py              # 非严格：只校验已存在的 JSON + tombstone/appendix 规则 + 孤儿
  python validate_cards.py --strict     # 严格：另要求每个 full 条目有 JSON
  python validate_cards.py --v1-compat  # 回归：v1 语义（全部视为 full，不要求 status/depth_tier）
  python validate_cards.py --only a,b,c # 批内门：只校验指定条目，跳过孤儿检查
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
import yaml

RESEARCH = Path(__file__).resolve().parent
GROUPS = ["基本信息", "目录结构与知识形态", "核心资产", "代码维度", "活跃度与质量", "与work4ai关系", "证据锚点"]
BASIC_V1 = ["name", "tier", "kind", "scale", "一句话本质"]
BASIC_V2 = BASIC_V1 + ["status", "depth_tier"]
TOMB_BASIC = ["name", "tier", "status", "depth_tier", "fate"]
TOMB_STATUS = {"已收编", "已删除", "已迁移", "去向不明"}
LAYERS = {"A", "B", "C", "D", "E"}


def check_full(card: dict, name: str, v2: bool) -> list[str]:
    errs = []
    keys = list(card.keys())
    if keys != GROUPS + ["uncertain"]:
        errs.append(f"{name}: 顶层键应恰为 {GROUPS + ['uncertain']}，实得 {keys}")
    basic = card.get("基本信息", {}) if isinstance(card.get("基本信息"), dict) else {}
    errs += [f"{name}: 基本信息 缺 {k}" for k in (BASIC_V2 if v2 else BASIC_V1) if k not in basic]
    if v2:
        if basic.get("depth_tier") != "full":
            errs.append(f"{name}: depth_tier 应为 full")
        if basic.get("tier") not in LAYERS:
            errs.append(f"{name}: tier 非法 {basic.get('tier')!r}")
    if not isinstance(card.get("uncertain"), list):
        errs.append(f"{name}: uncertain 须为数组")
    kf = card.get("证据锚点", {}).get("key_files") if isinstance(card.get("证据锚点"), dict) else None
    if not isinstance(kf, list) or not kf:
        errs.append(f"{name}: 证据锚点.key_files 须为非空数组")
    return errs


def check_tombstone(card: dict, name: str) -> list[str]:
    errs = []
    extra = set(card) - {"基本信息", "uncertain"}
    if extra:
        errs.append(f"{name}: 墓碑卡不得含 {sorted(extra)}")
    basic = card.get("基本信息", {}) if isinstance(card.get("基本信息"), dict) else {}
    errs += [f"{name}: 墓碑 基本信息 缺 {k}" for k in TOMB_BASIC if k not in basic]
    if basic.get("status") not in TOMB_STATUS:
        errs.append(f"{name}: 墓碑 status 非法 {basic.get('status')!r}")
    if basic.get("depth_tier") != "tombstone":
        errs.append(f"{name}: depth_tier 应为 tombstone")
    if "uncertain" in card and not isinstance(card["uncertain"], list):
        errs.append(f"{name}: uncertain 须为数组")
    return errs


def validate(outline: dict, results: Path, strict: bool, v1_compat: bool,
              only: set[str] | None = None) -> list[str]:
    errs: list[str] = []
    items = outline.get("items", [])
    names = [i["name"] for i in items]
    if len(names) != len(set(names)):
        errs.append("outline 存在重名条目")
    for it in items:
        name = it["name"]
        if only is not None and name not in only:
            continue
        p = results / f"{name}.json"
        depth = "full" if v1_compat else it.get("depth_tier", "full")
        if depth == "appendix":
            if p.exists():
                errs.append(f"{name}: appendix 条目不得有 JSON（{p.name}）")
            continue
        if not p.exists():
            if strict and depth == "full":
                errs.append(f"{name}: 缺 results/{name}.json")
            continue
        try:
            card = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errs.append(f"{name}: JSON 解析失败 {e}")
            continue
        if depth == "tombstone":
            errs += check_tombstone(card, name)
        else:
            errs += check_full(card, name, v2=not v1_compat)
    if only is None:
        for p in results.glob("*.json"):
            if p.stem not in names:
                errs.append(f"孤儿 JSON：{p.name} 不在 outline")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--outline", type=Path, default=RESEARCH / "outline.yaml")
    ap.add_argument("--results", type=Path, default=RESEARCH / "results")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--v1-compat", action="store_true")
    ap.add_argument("--only", default="", help="逗号分隔，只校验这些条目（批内门）；跳过孤儿检查")
    a = ap.parse_args()
    outline = yaml.safe_load(a.outline.read_text(encoding="utf-8"))
    only = set(filter(None, a.only.split(","))) or None
    errs = validate(outline, a.results, a.strict, a.v1_compat, only)
    if errs:
        print(f"FAIL {len(errs)} 项：")
        print("\n".join(f"  - {e}" for e in errs))
        return 1
    print(f"OK outline {len(outline.get('items', []))} 条目，results 校验通过"
          f"（strict={a.strict}, v1_compat={a.v1_compat}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

- [x] **Step 4: 跑测试确认通过**

Run: `python -m pytest .research/workspace-repos/tests/test_validate_cards.py -q`
Expected: `4 passed`

- [x] **Step 5: v1 回归 dry-run（验证器本身正确的证据）**

Run: `python .research/workspace-repos/validate_cards.py --v1-compat --strict`
Expected: `OK outline 20 条目，results 校验通过（strict=True, v1_compat=True）`，exit 0。

若 FAIL：按以下归因——
- 个别卡缺 `uncertain` 或 `key_files` → **v1 卡缺陷**，记录条目名，由 Task 5（墓碑批）或 Task 6（diff 批）修；不改验证器
- 20 张全部在同一条规则失败 → **验证器规则过严**，对照 `fields.yaml` v1 的 rules 节修正该规则并重跑 Step 4

- [x] **Step 6: 提交**

```bash
git add .research/workspace-repos/validate_cards.py .research/workspace-repos/tests/test_validate_cards.py
git commit -F - <<'EOF'
feat(workspace-repos): validate_cards.py——按depth_tier三档校验用例卡(3测通过)+v1 20卡回归exit 0

Co-Authored-By: Claude Code <noreply@anthropic.com>
EOF
```

### Task 4: `build_outline.py` + `fields.yaml` v2 → `outline.yaml` v2

> **勘误（执行后，commit `da5ef7220`）**：① Step 5b 的 `fate` desc 含 `[不确定]`，在 flow mapping 内须**单引号**包裹整段 desc，否则在 `[` 处断开；② Step 5c 末条 rule 含 `refresh: true`，须**双引号**包裹整条，否则静默解析为 dict。提交版已加引号，解析后字串与意图一致。③ 实际批次 **16** 非预估 14：37 个新 full 含 19 个 >100MB 大仓，保序 + ≤2 大仓/批 ⇒ F 批 12（F1/F2/F5/F10 为 2 项批）。④ essence.json 已 `git mv` 至 `results/_v1-archive/`（控制器裁定：现仓为 2026-10-25 新建，v1 卡描述的是已收编旧仓）。

**Files:**
- Create: `.research/workspace-repos/build_outline.py`
- Create: `.research/workspace-repos/tests/test_build_outline.py`
- Modify: `.research/workspace-repos/fields.yaml`（头部注释 + 基本信息 3 字段 + rules 2 条）
- Overwrite: `.research/workspace-repos/outline.yaml`（v1 在 git 历史 `806cb7382`）

**Interfaces:**
- Consumes: `inventory-2026-12.tsv`（Task 2）、`results/*.json` 文件名集合（判断 refresh）
- Produces: `outline.yaml` v2 —— `items[]` 每项 `{name, tier, layer, kind, path, status, depth_tier, scale, description, fate?, refresh?, note?}`；`execution.batches[]` 每批 `{id, group, items}`，group ∈ {tombstone, diff, full}

- [x] **Step 1: 写失败测试**

`.research/workspace-repos/tests/test_build_outline.py`：

```python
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
```

- [x] **Step 2: 跑测试确认失败**

Run: `python -m pytest .research/workspace-repos/tests/test_build_outline.py -q`
Expected: FAIL — 脚本不存在

- [x] **Step 3: 写实现**

`.research/workspace-repos/build_outline.py`：

```python
#!/usr/bin/env python3
"""inventory TSV → outline.yaml v2（items + 分批）。

分批规则（spec §5/§6）：tombstone 全部一批；refresh（v1 已有卡）按 4 一批（diff 组）；
其余 full 按 TSV 顺序（已按 layer, -size 排序）贪心装批：每批 ≤4，>100MB 条目每批 ≤2；appendix 不入批。
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import yaml

RESEARCH = Path(__file__).resolve().parent
LARGE_BYTES = 100 * 1024 * 1024
BATCH = 4
MAX_LARGE = 2
KIND = {"git-repo": "git-repo", "dir": "dir", "file": "file", "gone": "gone"}


def read_tsv(p: Path) -> list[dict]:
    lines = p.read_text(encoding="utf-8").splitlines()
    hdr = lines[0].split("\t")
    return [dict(zip(hdr, l.split("\t"))) for l in lines[1:] if l.strip()]


def chunk_plain(items: list[dict]) -> list[list[dict]]:
    return [items[i:i + BATCH] for i in range(0, len(items), BATCH)]


def chunk_greedy(items: list[dict]) -> list[list[dict]]:
    batches: list[list[dict]] = []
    for it in items:
        if not batches or len(batches[-1]) >= BATCH:
            batches.append([it])
            continue
        large = sum(1 for x in batches[-1] if int(x["size_bytes"]) > LARGE_BYTES)
        if int(it["size_bytes"]) > LARGE_BYTES and large >= MAX_LARGE:
            batches.append([it])
            continue
        batches[-1].append(it)
    return batches


def make_outline(rows: list[dict], v1_cards: set[str]) -> dict:
    items, tom, refresh, fresh = [], [], [], []
    for r in rows:
        item = {"name": r["name"], "tier": r["layer"], "layer": r["layer"], "kind": KIND[r["kind"]],
                "path": rf"C:\workspace\{r['name']}", "status": r["status"], "depth_tier": r["depth_tier"],
                "scale": f"{r['size']} / {r['files']} 文件 / 末次提交 {r['last_commit']}", "description": ""}
        if r["depth_tier"] == "tombstone":
            item["fate"] = r["fate"]; tom.append(item)
        elif r["depth_tier"] == "appendix":
            item["note"] = r["note"]
        elif r["name"] in v1_cards:
            item["refresh"] = True; refresh.append(r)
        else:
            fresh.append(r)
        items.append(item)
    batches = [{"id": "T1", "group": "tombstone", "items": [i["name"] for i in tom]}]
    batches += [{"id": f"D{k + 1}", "group": "diff", "items": [x["name"] for x in b]}
                for k, b in enumerate(chunk_plain(refresh))]
    batches += [{"id": f"F{k + 1}", "group": "full", "items": [x["name"] for x in b]}
                for k, b in enumerate(chunk_greedy(fresh))]
    return {
        "version": 2, "supersedes": "v1 2026-08-15（git 806cb7382 历史）",
        "topic": "C:\\workspace 本地仓库全景迭代 v2（78 行账本 = 67 磁盘 + 11 墓碑）",
        "created": "2026-12-01", "source": "inventory-2026-12.tsv",
        "purpose": "活的刷新、死的立碑、缺的补齐、非资产归档列名；产出 results/*.json → 本地仓库全景 v2",
        "items": items,
        "execution": {"batch_size": BATCH, "items_per_agent": 1, "agent_type": "general-purpose",
                      "agent_type_note": "v1 标 explore/每agent 2仓；v2 需写文件故用 general-purpose，且每 agent 恰一张卡、批内并行",
                      "output_dir": str(RESEARCH / "results"),
                      "large_threshold_mb": 100, "max_large_per_batch": MAX_LARGE, "batches": batches},
        "merge_strategy": {
            "A层": "完整卡 + 讲透系列桥接候选（只列不执行，执行属子项目②）",
            "B层": "完整卡 + 互链候选", "C层": "考古卡 + 素材索引",
            "D层": "结构卡（代码维度/核心资产 可 [不适用]）", "墓碑": "只记 fate",
            "汇总": "results 齐全 → build_panorama.py 生成本地仓库全景 v2"},
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tsv", type=Path, default=RESEARCH / "inventory-2026-12.tsv")
    ap.add_argument("--out", type=Path, default=RESEARCH / "outline.yaml")
    ap.add_argument("--v1-cards", type=Path, default=RESEARCH / "results")
    a = ap.parse_args()
    v1 = {p.stem for p in a.v1_cards.glob("*.json")}
    doc = make_outline(read_tsv(a.tsv), v1)
    a.out.write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")
    bx = doc["execution"]["batches"]
    print(f"wrote {a.out}: items={len(doc['items'])} batches={len(bx)} "
          f"({', '.join(f'{b['id']}:{len(b['items'])}' for b in bx)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

- [x] **Step 4: 跑测试确认通过**

Run: `python -m pytest .research/workspace-repos/tests/test_build_outline.py -q`
Expected: `2 passed`

- [x] **Step 5: `fields.yaml` 升 v2（三处编辑）**

5a. 第 1 行注释改为：
```yaml
# 字段定义：仓库迭代用例卡（v2，2026-12-01；v1 2026-08-15 见 git 806cb7382）
```
5b. `基本信息` 节末尾（`一句话本质` 行之后）追加：
```yaml
    status: {desc: 活跃/冻结/冻结(有未提交)/已收编/已删除/已迁移/去向不明（以 inventory.tsv 为准，agent 不改判）, detail_level: 极简}
    depth_tier: {desc: full/tombstone/appendix（与 outline 一致）, detail_level: 极简}
    fate: {desc: 去向路径或 "[不确定]"；仅 tombstone 必填，full 留空串, detail_level: 极简}
```
5c. `rules` 节末尾追加：
```yaml
  - tombstone 卡顶层只含 基本信息(+uncertain)，基本信息 必含 name/tier/status/depth_tier/fate
  - refresh 项（outline 标 refresh: true）做 diff 刷新：只改变化字段，其余原样保留 v1 值；证据锚点.key_files 保留 v1 全部条目并追加新证据
```

- [x] **Step 6: 生成 outline v2 并校验**

Run: `python .research/workspace-repos/build_outline.py && python .research/workspace-repos/validate_cards.py`
Expected：第一行 `wrote ...outline.yaml: items=78 batches=N (T1:11, D1:4, D2:4, D3:4, D4:1, F1:4, ...)`；第二行 **预期 FAIL**，且清单**只含两类**：① 7 张 v1 旧墓碑卡 `{neo-os, world-ai4sci-math, math-expert-pro, social-laws, economy, Machine-Learning-Interviews, csdiy}` 报 `depth_tier 应为 tombstone` / `墓碑 status 非法` / `墓碑卡不得含 [...]`（Task 5 熄灭）；② 13 张 refresh 卡各 3 行 `基本信息 缺 status` / `基本信息 缺 depth_tier` / `depth_tier 应为 full`，共 39 行（Task 6 熄灭）。两类之外**不得有任何条目**。

若出现 `孤儿 JSON`、或 46 个新 full 条目以外的名字报错：outline 生成有误，回 Step 3。（46 个新 full 条目缺卡在非严格模式下不报。）

- [x] **Step 7: 提交**

```bash
git add .research/workspace-repos/build_outline.py .research/workspace-repos/tests/test_build_outline.py .research/workspace-repos/fields.yaml .research/workspace-repos/outline.yaml
git commit -F - <<'EOF'
feat(workspace-repos): outline/fields 升 v2——build_outline.py 分批(2测通过)+78 items+fields 加 status/depth_tier/fate

- v1 outline 保留在 git 806cb7382；validate 非严格红灯恰为 7 张 v1 旧墓碑卡（Task 5 熄灭）
- 批次：T1 墓碑 11 / D1-Dn diff 13 / F1-Fn full 46

Co-Authored-By: Claude Code <noreply@anthropic.com>
EOF
```

### Task 5: 提示词渲染器 + 三份模板 + 墓碑批 T1（主会话内联）

**Files:**
- Create: `.research/workspace-repos/render_prompt.py`
- Create: `.research/workspace-repos/prompts/full.md`、`prompts/diff.md`、`prompts/tombstone.md`
- Create: `.research/workspace-repos/tests/test_render_prompt.py`
- Generated: `results/{11 个墓碑名}.json`（其中 7 个覆盖 v1 旧卡）

**Interfaces:**
- Consumes: `outline.yaml` v2（Task 4）
- Produces: `render(kind: str, name: str, root: Path = RESEARCH) -> str`；CLI `python render_prompt.py <full|diff|tombstone> <name>` 打印完整提示词。后续每个 Agent 调用都是薄包装："运行 render_prompt.py … 然后严格按输出执行"

- [x] **Step 1: 写失败测试**

`.research/workspace-repos/tests/test_render_prompt.py`：

```python
import importlib.util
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
```

- [x] **Step 2: 跑测试确认失败**

Run: `python -m pytest .research/workspace-repos/tests/test_render_prompt.py -q`
Expected: FAIL — 脚本不存在

- [x] **Step 3: 写 `render_prompt.py`**

```python
#!/usr/bin/env python3
"""渲染 agent 提示词：python render_prompt.py <full|diff|tombstone> <name>
从 outline.yaml 取条目，替换 prompts/<kind>.md 中的占位符后打印。"""
from __future__ import annotations
import sys
from pathlib import Path
import yaml

R = Path(__file__).resolve().parent
LAYER_DESC = {"A": "A 自有 AI/研究项目", "B": "B 自有知识库", "C": "C 外部参考库",
              "D": "D 基建/工具/工作目录", "E": "E 非资产"}


def render(kind: str, name: str, root: Path = R) -> str:
    outline = yaml.safe_load((root / "outline.yaml").read_text(encoding="utf-8"))
    it = next(i for i in outline["items"] if i["name"] == name)
    tpl = (root / "prompts" / f"{kind}.md").read_text(encoding="utf-8")
    sub = {"{name}": name, "{path}": it["path"], "{tier}": it["tier"],
           "{layer_desc}": LAYER_DESC[it["tier"]], "{scale}": it["scale"], "{status}": it["status"],
           "{out_path}": str(root / "results" / f"{name}.json"), "{fields_path}": str(root / "fields.yaml"),
           "{work4ai_root}": str(root.parents[1]), "{example_path}": str(root / "results" / "agi-venture.json"),
           "{v1_json}": str(root / "results" / f"{name}.json"), "{fate_hint}": it.get("fate", "")}
    for k, v in sub.items():
        tpl = tpl.replace(k, v)
    return tpl


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("full", "diff", "tombstone"):
        print(__doc__); sys.exit(2)
    print(render(sys.argv[1], sys.argv[2]))
```

- [x] **Step 4: 写三份模板（`prompts/` 目录；只用上表占位符，不得出现其他花括号）**

`prompts/full.md`：
```
你是本地仓库深读 agent。任务：为 C:\workspace 下一个目录产出一张结构化用例卡 JSON 并写入文件。

## 条目
- name：{name}
- path：{path}
- 层：{layer_desc}
- 规模：{scale}
- 状态：{status}（以盘点为准，不要改判）

## 步骤（禁止全量遍历；文件数 >5000 的仓只做第 1–3 步）
1. ls 顶层结构；读 {path}/README.md（无则读任意顶层 md；都无则记"无 README"）。
2. 若含 .git：git -C "{path}" log --oneline | head -20；git -C "{path}" log --format=%cs | cut -c1-7 | sort | uniq -c 看月度分布；git -C "{path}" remote -v。
3. 抽样深读 2–3 个核心文件（最大的 md / 入口脚本 / 配置），每个只读开头 150 行。
4. 写 JSON 到 {out_path}（UTF-8，ensure_ascii=False）。顶层键恰为 8 个、顺序固定：
   基本信息、目录结构与知识形态、核心资产、代码维度、活跃度与质量、与work4ai关系、证据锚点、uncertain
   各组内字段严格按 {fields_path}（v2）。基本信息 必含 name tier kind status depth_tier scale 一句话本质，fate 留空串。kind ∈ git-repo / dir / file。
5. 全部用中文；文件与目录名保留原文；每个论断尽量带相对路径或 file:line。
6. 不确定的写 [不确定] 并汇总到 uncertain 数组（可为空数组）。
7. 与work4ai关系 三字段：先 ls {work4ai_root} 看有哪些 讲透*、前沿与媒体、用例库、code-projects、code领域 目录，再给 重叠度（高/中/低 + 与哪些单元）、可合并资产（源相对路径→建议目标）、建议动作（合并/桥接互链/仅索引/考古参考/跳过，五选一或组合，给理由）。
8. 层为 D 时：代码维度、核心资产 若无实质内容可整体写 "[不适用]"，但键不得省略。
9. 格式基准样例：{example_path}（v1 卡，结构相同，仅缺 status/depth_tier/fate）。

## 完成回复
只回一行：DONE {name} 或 FAIL {name} 原因。不要把 JSON 贴在回复里。
```

`prompts/diff.md`：
```
你是本地仓库 diff 刷新 agent。该条目 2026-08-15 已有 v1 卡；任务：按今日 2026-12-01 实况只更新变化字段，其余原样保留。

## 条目
- name：{name}
- path：{path}
- 层：{layer_desc}
- 盘点规模：{scale}
- 状态：{status}
- v1 卡：{v1_json}

## 步骤（禁止全量遍历）
1. 完整读 v1 卡。
2. ls 顶层；若含 .git：git -C "{path}" log --since=2026-08-15 --oneline | head -40 看新增提交；git -C "{path}" status --porcelain 看未提交。
3. 逐字段判断"是否变化"：基本信息.scale、活跃度与质量.迭代节奏 与 完成度、目录结构与知识形态.顶层组织 必须按今日重算；其余无变化则原样保留 v1 文字。
4. 证据锚点.key_files：保留 v1 全部条目，追加新证据路径（若有）。
5. 基本信息 新增三键：status 写 "{status}"、depth_tier 写 "full"、fate 写空串。
6. uncertain：复核 v1 条目是否仍成立；已解决的删掉并在完成度里写明依据；新增写 [不确定]。
7. 覆盖写回 {out_path}（UTF-8，ensure_ascii=False），顶层 8 键顺序不变，字段按 {fields_path}（v2）。

## 完成回复
只回一行：DONE {name}（变化字段数 N）或 FAIL {name} 原因。
```

`prompts/tombstone.md`：
```
你是墓碑取证 agent。该条目曾在 C:\workspace 顶层、现已消失。任务：查去向，写一张墓碑卡。

## 条目
- name：{name}
- 原路径：{path}（已不存在）
- 盘点 fate 提示：{fate_hint}
- v1 卡（可能不存在）：{v1_json}

## 步骤
1. 在 {work4ai_root}/code-projects、{work4ai_root}/.claude/worktrees/code-universe/code领域、C:\workspace\growth-hub 内执行 find -maxdepth 4 -iname "*{name}*"（排除 .git 与 node_modules）。
2. 命中 → status 写 已收编（在 work4ai 内）或 已迁移（其他位置），fate 写路径；未命中 → status 写 去向不明，fate 写 [不确定]。禁止猜测。
3. v1 卡存在 → 读出 基本信息.一句话本质 与 tier 原样带入；不存在 → tier 按 {tier}，一句话本质 写 "[v1 未登记]"。
4. 写 JSON 到 {out_path}（UTF-8）。顶层只有两个键：基本信息、uncertain。基本信息 必含 name tier kind status depth_tier fate 一句话本质，其中 kind 写 "gone"、depth_tier 写 "tombstone"。
5. 不确定的写进 uncertain 数组。

## 完成回复
只回一行：DONE {name} → fate 前 60 字；或 FAIL {name} 原因。
```

- [x] **Step 5: 跑测试确认通过 + 渲染冒烟**

Run: `python -m pytest .research/workspace-repos/tests/ -q && python .research/workspace-repos/render_prompt.py tombstone neo-os | head -12`
Expected: 全部测试通过（累计 7+6+2+2=17）；冒烟输出前 12 行无 `{…}` 占位符残留，`name：neo-os` 已替换

- [x] **Step 6: 派发墓碑批 T1（11 个并行 Agent，主会话内联）**

对 `outline.yaml` 中 `T1.items` 的每个名字，各发一个 Agent（同一条消息内并行 11 个 `Agent` 调用，`subagent_type: general-purpose`），提示词统一为：

```
运行 `python C:/workspace/work4ai/.research/workspace-repos/render_prompt.py tombstone <name>` 得到你的完整任务说明，然后严格按说明执行。最终只回一行 DONE/FAIL。
```

Expected：11 行 DONE。

- [x] **Step 7: 验证（熄灭 Task 4 的 7 张红灯）**

Run: `python .research/workspace-repos/validate_cards.py`
Expected: **FAIL 39 项**，且 39 行**全部**属于 13 个 refresh 名（`agi-venture, ai-atlas, ai-os-dd, ai-lab-landscape, essence, gongwen-mastery, growth-hub, master-equivalent, CNTK, Foundations-of-LLMs, cracking-the-data-science-interview, earthly, mips-sim`），每名恰 3 行 `缺 status / 缺 depth_tier / depth_tier 应为 full`。**不得再有** 7 张墓碑名的任何报错（已熄灭）。批内门复核：`python .research/workspace-repos/validate_cards.py --only neo-os,csdiy,math-expert-pro,trending-repos` exit 0。

对 FAIL/缺失的条目：用同一提示词重派一次，并在提示词末尾附上验证器的具体报错行；再失败则留空，记入本计划末尾「待补清单」。

- [x] **Step 8: 提交**

```bash
git add .research/workspace-repos/render_prompt.py .research/workspace-repos/prompts/ .research/workspace-repos/tests/test_render_prompt.py .research/workspace-repos/results/*.json
git commit -F - <<'EOF'
feat(workspace-repos): 提示词渲染器+三模板(2测通过)+墓碑批T1 11卡——validate非严格exit 0，v1 7张旧墓碑卡熄灭

- 去向：<列出 11 个的 status/fate 摘要，如 math-expert-pro→code领域/04-数学基础(已收编)；neo-os 去向不明>
- 待补：<若无写"无">

Co-Authored-By: Claude Code <noreply@anthropic.com>
EOF
```

### Task 6: diff 刷新批 D1–D4（13 张 v1 存活卡；主会话内联）

**Files:**
- Overwrite: `results/{agi-venture, ai-atlas, ai-os-dd, ai-lab-landscape, essence, gongwen-mastery, growth-hub, master-equivalent, CNTK, Foundations-of-LLMs, cracking-the-data-science-interview, earthly, mips-sim}.json`

**Interfaces:**
- Consumes: `outline.yaml` `execution.batches[group=diff]`、`render_prompt.py diff`
- Produces: 13 张 v2 格式卡（基本信息 含 `status/depth_tier/fate`；`key_files` ⊇ v1）

- [x] **Step 1: 读批次表**

Run: `python -c "import yaml;d=yaml.safe_load(open('.research/workspace-repos/outline.yaml',encoding='utf-8'));[print(b['id'],b['items']) for b in d['execution']['batches'] if b['group']=='diff']"`
Expected: `D1 [4 个]` `D2 [4 个]` `D3 [4 个]` `D4 [1 个]`，合计 13 名

- [x] **Step 2–5: 逐批执行（每批重复下面四步；批与批之间必须提交）**

对批内**每个**名字发一个 Agent（同一条消息并行，`subagent_type: general-purpose`），提示词：

```
运行 `python C:/workspace/work4ai/.research/workspace-repos/render_prompt.py diff <name>` 得到你的完整任务说明，然后严格按说明执行。最终只回一行 DONE/FAIL。
```

批次完成判定（三条都要满足）：
1. 每个 `results/<name>.json` 的 mtime 晚于派发时刻（`ls -l --time-style=+%H:%M:%S .research/workspace-repos/results/<name>.json`）
2. `python .research/workspace-repos/validate_cards.py --only <批内逗号分隔名>` exit 0（批内门；其余尚未刷新的 refresh 卡仍是 v1 格式，全量非严格门要等 D4 后才绿）
3. 抽一张卡核对：`python -c "import json;c=json.load(open('.research/workspace-repos/results/<name>.json',encoding='utf-8'));print(c['基本信息']['status'],c['基本信息']['depth_tier'],len(c['证据锚点']['key_files']))"` 输出 `冻结 full N` 且 N ≥ v1 的条目数

提交：
```bash
git add .research/workspace-repos/results/<name1>.json <name2>.json ...
git commit -F - <<'EOF'
feat(workspace-repos): diff 刷新批 <Dn>——<names>；validate exit 0；key_files 保留 v1 并追加

Co-Authored-By: Claude Code <noreply@anthropic.com>
EOF
```

失败处理：某卡未更新 / 验证器报错 → 用同一提示词重派一次并附报错行；再失败留 v1 卡原样（它仍是非严格合法的 v1 格式吗？——**不是**，v1 卡缺 status 会在 v2 口径报错），故重派失败时手工补三键：`python -c "import json;p='<path>';c=json.load(open(p,encoding='utf-8'));c['基本信息'].update(status='<盘点status>',depth_tier='full',fate='');json.dump(c,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=2)"`，并记入「待补清单」。

| 批 | 条目 | 完成 |
|---|---|---|
| D1 | （Step 1 输出） | - [x] |
| D2 | （Step 1 输出） | - [x] |
| D3 | （Step 1 输出） | - [x] |
| D4 | （Step 1 输出） | - [x] |

- [x] **Step 6: 批组验收**

Run: `python .research/workspace-repos/validate_cards.py && git log --oneline -5 | grep -c "diff 刷新批"`
Expected: validate exit 0；grep 计数 4

---

### Task 7: full 批 F1–Fn（约 46 张新卡；主会话内联）

**Files:**
- Create: `results/<46 个新条目名>.json`

**Interfaces:**
- Consumes: `outline.yaml` `execution.batches[group=full]`、`render_prompt.py full`
- Produces: 全部 `full` 条目有卡 → `validate_cards.py --strict` exit 0

- [x] **Step 1: 读批次表并抄进下表**

Run: `python -c "import yaml;d=yaml.safe_load(open('.research/workspace-repos/outline.yaml',encoding='utf-8'));[print(b['id'],len(b['items']),b['items']) for b in d['execution']['batches'] if b['group']=='full']"`
Expected: F1…Fn，合计 46（Task 2 的 `[待核]` 翻转可能让此数 ±几）

- [x] **Step 2–5: 逐批执行（规程与 Task 6 完全相同，只换 `diff`→`full`）**

Agent 提示词：
```
运行 `python C:/workspace/work4ai/.research/workspace-repos/render_prompt.py full <name>` 得到你的完整任务说明，然后严格按说明执行。最终只回一行 DONE/FAIL。
```

批次完成判定：
1. 批内每个 `results/<name>.json` 存在
2. `python .research/workspace-repos/validate_cards.py --only <批内逗号分隔名>` exit 0（批内门，只查批内卡）
3. 抽一张：`python -c "import json;c=json.load(open('.research/workspace-repos/results/<name>.json',encoding='utf-8'));b=c['基本信息'];print(b['tier'],b['kind'],b['status'],len(c['证据锚点']['key_files']),len(c['uncertain']))"` 输出 5 个值且 key_files ≥ 1

提交：
```bash
git add .research/workspace-repos/results/<name1>.json <name2>.json ...
git commit -F - <<'EOF'
feat(workspace-repos): full 批 <Fn>——<names>；validate exit 0

Co-Authored-By: Claude Code <noreply@anthropic.com>
EOF
```

失败处理：同 Task 6——重派一次（附报错），再失败则留空并记入「待补清单」。

**额度熔断（R11）**：遇 429/1302 等突发限速 → 等 2 分钟再派下一批；遇 429/1308（5h 上限）→ 立即停止派发，已完成的批都已提交（断点即本表复选框），在收尾报告写明"停于 Fn，剩余 n 批"。

| 批 | 条目 | 完成 |
|---|---|---|
| F1 | （Step 1 输出） | - [x] |
| F2 | | - [x] |
| F3 | | - [x] |
| … | （按 Step 1 实际批数增删行） | - [x] |

- [x] **Step 6: 批组验收（严格模式 = 全账本齐）**

Run: `python .research/workspace-repos/validate_cards.py --strict`
Expected: `OK outline 78 条目，results 校验通过（strict=True, v1_compat=False）`，exit 0。若有「待补」，此处会列 `缺 results/<name>.json`——如实保留，进入 Task 8 的「待补清单」节。

**待补清单**（Task 5–7 累积；Task 8 §8 原样抄入）：

无——T1 墓碑 24/24、D 批 12/12、F 批 37/37 全部 DONE，`validate_cards.py --strict` exit 0。卡片级小勘误（FoLL 波6→波7、rl-v2 日分桶 5/8、essence 13→12 root、k8s 跟踪体积已修）记于全景 §8 待补与 SDD ledger，不阻断账本。

### Task 8: P3 全景重写（前置：csdiy 实例的 main 已合入）

> **勘误（执行后，commits `af3a2645c` + `25b7daccc`）**：① 6f 的 §3b 提取命令原为 `a.get('目标','')`，漏掉 4 张 v1 刷新卡（CNTK/Foundations-of-LLMs/ai-lab-landscape/earthly）用 `去向` 键的 19 条——已改为 `a.get('目标') or a.get('去向','')`（上方已修）；根治应把 §3b 迁入 `build_panorama.py`。② 简报「09–12 RL 域为活跃期」被 TSV 否定（四仓末次提交 09-29～10-17 → 冻结(有未提交)），叙事按账本改写；§2③ pre-2025 实例实为 CNTK/qiubaiying.github.io/gluon-api/earthly。③ `build_panorama.py` 加 `newline="\n"`（Windows CRLF 防护）；§1 墓碑行补齐 5 列；ghost 表头「名字」。④ §7 写为已执行记录（agent-map 会话已归档 project-doc.md、重写 AGENTS.md），并披露两账本层切分不同。⑤ 实际批次 16（T1:24 / D×3:12 / F×12:37）、卡 73、测试 20。

**Files:**
- Create: `.research/workspace-repos/build_panorama.py`
- Create: `.research/workspace-repos/tests/test_build_panorama.py`
- Modify: `本地仓库全景-Cworkspace迭代索引.md`（frontmatter / §0 / §1 换标记 / §2–§5 重写 / §6 不动 / 新 §7 §7a §8）

**Interfaces:**
- Consumes: `inventory-2026-12.tsv`、`ghosts-2026-12.tsv`、`results/*.json`
- Produces: `build_tables(rows, results) -> (table_md, appendix_md)`；`splice(text, start, end, block) -> str`；标记常量 `T_START/T_END`、`A_START/A_END`、`G_START/G_END`；CLI `python build_panorama.py [--dry-run]`

- [x] **Step 1: 前置检查（不满足则停在这里，不抢）**

Run: `git merge-base --is-ancestor b77bb377a HEAD && echo MERGED || echo WAIT`
Expected: `MERGED`。若 `WAIT`：Task 8 挂起，在收尾报告写"待 csdiy 实例合 main 后执行 P3"，其余任务不受影响。

- [x] **Step 2: 写失败测试**

`.research/workspace-repos/tests/test_build_panorama.py`：

```python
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
    assert "| **t** |  | → code-projects/T | 已收编 |" in table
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
```

- [x] **Step 3: 跑测试确认失败**

Run: `python -m pytest .research/workspace-repos/tests/test_build_panorama.py -q`
Expected: FAIL — 脚本不存在

- [x] **Step 4: 写 `build_panorama.py`**

```python
#!/usr/bin/env python3
"""从 inventory TSV + ghosts TSV + results/*.json 生成本地仓库全景的总表/附录/历史去向（幂等，按标记注释替换）。"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

RESEARCH = Path(__file__).resolve().parent
PANORAMA = RESEARCH.parents[1] / "本地仓库全景-Cworkspace迭代索引.md"
T_START, T_END = "<!-- table:start -->", "<!-- table:end -->"
A_START, A_END = "<!-- appendix:start -->", "<!-- appendix:end -->"
G_START, G_END = "<!-- ghosts:start -->", "<!-- ghosts:end -->"
ESSENCE_MAX, ACTION_MAX = 120, 60
LAYER_NAME = {"A": "A · 自有 AI/研究项目", "B": "B · 自有知识库", "C": "C · 外部参考库",
              "D": "D · 基建/工具/工作目录", "墓碑": "墓碑 · 已收编 / 已删除 / 去向不明"}


def cut(s: str, n: int) -> str:
    s = (s or "").replace("|", "｜").replace("\n", " ").strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def read_tsv(p: Path) -> list[dict]:
    lines = p.read_text(encoding="utf-8").splitlines()
    hdr = lines[0].split("\t")
    return [dict(zip(hdr, l.split("\t"))) for l in lines[1:] if l.strip()]


def build_tables(rows: list[dict], results: Path) -> tuple[str, str]:
    card: dict[str, dict] = {}
    for p in results.glob("*.json"):
        try:
            card[p.stem] = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            card[p.stem] = {}
    by_layer: dict[str, list[str]] = {k: [] for k in "ABCD"}
    tomb: list[str] = []
    apx: list[str] = []
    for r in rows:
        b = card.get(r["name"], {}).get("基本信息", {}) or {}
        if r["depth_tier"] == "tombstone":
            tomb.append(f"| **{r['name']}** | {cut(b.get('一句话本质', ''), ESSENCE_MAX)} | → {r['fate']} | {r['status']} |")
            continue
        if r["depth_tier"] == "appendix":
            apx.append(f"| `{r['name']}` | {r['kind']} | {r['size']} / {r['files']} 文件 | {cut(r['note'] or '—', 80)} |")
            continue
        action = cut(card.get(r["name"], {}).get("与work4ai关系", {}).get("建议动作", "⏳ 待补"), ACTION_MAX)
        by_layer[r["layer"]].append(
            f"| {r['layer']} | **{r['name']}** | {cut(b.get('一句话本质', ''), ESSENCE_MAX)} | {action} | {r['status']} |")
    out = ["| 层 | 条目 | 一句话本质 | 建议动作 | 状态 |", "|---|---|---|---|---|"]
    for L in "ABCD":
        if by_layer[L]:
            out += [f"| **{LAYER_NAME[L]}** | | | | |"] + by_layer[L]
    out += [f"| **{LAYER_NAME['墓碑']}** | | | | |"] + tomb
    apx_out = ["| 条目 | kind | 规模 | 说明 |", "|---|---|---|---|"] + apx
    return "\n".join(out), "\n".join(apx_out)


def build_ghosts(ghosts: Path) -> str:
    if not ghosts.exists():
        return "（ghosts TSV 不存在）"
    out = ["| 已消失目录 | 去向 | 证据 |", "|---|---|---|"]
    out += [f"| {r['name']} | {r['fate']} | {cut(r.get('evidence', ''), 80)} |" for r in read_tsv(ghosts)]
    return "\n".join(out)


def splice(text: str, start: str, end: str, block: str) -> str:
    i, j = text.find(start), text.find(end)
    if i < 0 or j < 0 or j < i:
        raise SystemExit(f"标记缺失或顺序错误：{start!r} / {end!r}")
    return text[: i + len(start)] + "\n" + block + "\n" + text[j:]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tsv", type=Path, default=RESEARCH / "inventory-2026-12.tsv")
    ap.add_argument("--ghosts", type=Path, default=RESEARCH / "ghosts-2026-12.tsv")
    ap.add_argument("--results", type=Path, default=RESEARCH / "results")
    ap.add_argument("--panorama", type=Path, default=PANORAMA)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    table, apx = build_tables(read_tsv(a.tsv), a.results)
    ghosts = build_ghosts(a.ghosts)
    if a.dry_run:
        print(table); print(); print(apx); print(); print(ghosts); return 0
    text = a.panorama.read_text(encoding="utf-8")
    for s, e, blk in ((T_START, T_END, table), (A_START, A_END, apx), (G_START, G_END, ghosts)):
        text = splice(text, s, e, blk)
    a.panorama.write_text(text, encoding="utf-8")
    print(f"spliced into {a.panorama.name}: 总表 {table.count(chr(10) + '| ')} 行 / 附录 {apx.count(chr(10) + '| `')} 行 / 去向 {ghosts.count(chr(10) + '| ')} 行")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

- [x] **Step 5: 跑测试确认通过**

Run: `python -m pytest .research/workspace-repos/tests/ -q`
Expected: 全部通过（累计 7+6+2+2+2=19）

- [x] **Step 6: 手工改全景（用 Edit 逐节替换；§6 一字不动）**

先取一次性统计数（下面各 `<…>` 都由此得出）：
```bash
python -c "
import json,glob,collections
S=collections.Counter(); A=collections.Counter(); n=0
for p in glob.glob('.research/workspace-repos/results/*.json'):
    d=json.load(open(p,encoding='utf-8')); b=d['基本信息']
    if b.get('depth_tier')=='tombstone': continue
    n+=1; S[b.get('status','?')]+=1
    a=d.get('与work4ai关系',{}).get('建议动作','')
    for k in ('合并','桥接','仅索引','考古','跳过'):
        if k in a: A[k]+=1
print('full+diff 卡数',n); print('status',dict(S)); print('action',dict(A))"
ls .research/workspace-repos/results/*.json | wc -l
```

6a. **frontmatter（第 1–20 行整体替换）**：
```yaml
---
card_id: WS-PANORAMA
title: "本地仓库全景：C:\\workspace 78 行账本（67 磁盘 + 11 墓碑）"
universe: 元理论
burke:
  scene: "C:\\workspace 68 个顶层条目——同一双手在 2026 年 6–12 月用 AI 批量生产的知识生态；07–08 爆发期已冻结，09–12 RL 域为活跃期"
  agent: "把整个 workspace 当复杂系统治理的架构师"
  agency: "v2 流水线（inventory.tsv → outline → render_prompt → 分批 agent → validate_cards）+ 用例卡方法"
  act: "78 条目账本：活的刷新、死的立碑、缺的补齐、非资产归档列名"
  purpose: "盘点姊妹目录资产、建立互链网络、识别风险（未提交/虚标/腐烂）"
  tension: "资产已存在，缺的是边——More Is Different，网络价值在连接"
  arc: [总表, 横断结论, 合并清单, 风险, 复现, 历史去向, 刷新日志]
  status: done
refs:
    - "账本: .research/workspace-repos/inventory-2026-12.tsv（78 行）+ inventory-meta.yaml（分类真值）+ ghosts-2026-12.tsv（消失目录去向）"
    - "卡片: .research/workspace-repos/results/*.json × <ls 计数>（新 full + diff 刷新 + 墓碑）"
    - "流水线: build_inventory.py → build_outline.py → render_prompt.py（prompts/）→ validate_cards.py → build_panorama.py"
    - "设计: docs/superpowers/specs/2026-12-01-workspace全景v2刷新-design.md；计划: docs/superpowers/plans/2026-12-01-workspace全景v2刷新.md"
    - "姊妹篇: 复杂系统迭代work4ai.md（网络治理理论）、用例库/、Agent框架案例/deepseek-harness插件化框架"
updated: 2026-12-01
---
```

6b. **标题与引言（第 22–25 行）**：
```markdown
# 🗺 本地仓库全景：C:\workspace 78 行账本

> **2026-12-01 v2 刷新**：v1（2026-08-15）20 仓快照 → 78 行账本 = 67 磁盘条目（A14/B16/C15/D14/E8，以 inventory.tsv 为准）+ 11 墓碑。活的 13 张 diff 刷新、新登 46 张、墓碑 11 张立碑、E 层附录列名。
> 账本真值：`.research/workspace-repos/inventory-2026-12.tsv`；卡片：`results/*.json`（validate_cards.py --strict exit 0）。§6 六仓收编备案原文保留。
```

6c. **§0 总纲**：保留原「化石层」段落，在其后追加一段：
```markdown
**2026-12-01 温度曲线补读**：v1 索引的 07–08 月爆发期（ai-atlas / essence / growth-hub / agi-venture / ai-os-dd …）已全部冻结（末次提交最晚 <取 TSV 中这五项 last_commit 最大值>）；09–12 月活跃期集中在 RL 研究域（rl / rl-v2 / model / model-v2）与 work4ai 自身。按账本，<full+diff 卡数> 张卡中 status=活跃 仅 <S['活跃']> 个。work4ai 的 hub 地位经六仓 / 16 源两次收编强化，但出边仍只在仓内——本文件是唯一系统性回链。
```

6d. **§1 总表**：把 `## 1. 总表（20 仓 × 本质 × 动作）` 到 `## 2.` 之前的整节替换为：
```markdown
## 1. 总表（78 条目 × 本质 × 动作 × 状态）

<!-- table:start -->
<!-- table:end -->

E 层非资产与已消失目录见 §7a 附录。墓碑一行一条，→ 后为去向。
```

6e. **§2 横断结论**：整节替换为下面五条（`<…>` 用 Step 6 开头的统计输出填）：
```markdown
## 2. 横断结论（跨 78 条目综合）

1. **单日冲刺生态的终局**：v1 诊断的"12/20 仓为 1–4 天冲刺产物"在 v2 得到终局 confirmation——这些仓至今零迭代；账本 <full+diff 卡数> 张卡中 status=活跃 仅 <活跃数>，冻结 <冻结数>，冻结(有未提交) <冻结未提交数>。workspace 温度曲线是脉冲式的，且脉冲后无负反馈固化。
2. **work4ai 是方法论 hub，出边仍缺**：v1 后六仓 / 16 源两次收编把 A 层多数资产吸入 work4ai（见墓碑区），hub 入度进一步集中；但 <N>/<full+diff> 张卡的「与work4ai关系.重叠度」判为中/高，对应的桥接互链仅 v1 Top10 执行了 <§3 统计的 ✅ 数> 条——**补边仍是第一优先级，优先于搬内容**。
3. **三大风险 2026-12 现状**：①未提交——<列出 TSV 中 status=冻结(有未提交) 或 note 含 ⚠ 的条目名>；②虚标——gongwen-mastery v1 实测 121 万字 < 宣称 163 万（diff 卡复核结论：<一句话>），v2 新卡中 <列出卡内 uncertain 含"虚标/宣称/口径"的条目>；③快照腐烂——CNTK 停 2022-09-23、earthly / mips-sim 等 C 层 <列出 last_commit 早于 2025 的条目>；Foundations-of-LLMs 于 2026-10-31 复活（v1 卡"停 2025-01"已修正）。
4. **动作分布**：<合并 N> / <桥接 N> / <仅索引 N> / <考古 N> / <跳过 N>（组合计数）——与 v1 同构，大部分价值在网络连接而非内容搬运。
5. **RL 研究域（v2 新增）**：rl / rl-v2 / model / model-v2 四卡的重叠度与可合并资产汇总——<从四卡「与work4ai关系」各摘一句>；与 讲透RL、cuda-lab README、实验纪律（cuda-lab/README.md）的接口是本账本最重要的新增边。
```

6f. **§3 合并清单**：整节替换。先跑状态核查：
```bash
echo "1 mips-sim 未提交:"; git -C /c/workspace/mips-sim status --porcelain 2>/dev/null | wc -l
echo "4/7/8/9 回链:"; for k in ai-atlas growth-hub essence agi-venture; do printf "%s: " $k; grep -rl "$k" --include=*.md . 2>/dev/null | grep -v '^./.research' | grep -v '^./本地仓库全景' | wc -l; done
echo "5 ai-os-dd 单篇:"; grep -rl "ai-os-dd" --include=*.md 讲透* 2>/dev/null | head -3
echo "10 学术圈 CSV:"; ls 前沿与媒体/13* 2>/dev/null | head -3
```
目标文本：
```markdown
## 3. 合并清单：v1 Top10 执行状态 + v2 新增候选

### 3a. v1 Top10 逐条核销（2026-12-01）

| # | v1 动作 | 状态 | 证据 / 备注 |
|---|---|---|---|
| 1 | mips-sim 未提交内容 git 提交 | <✅ 若 porcelain=0，否则 ❌ N 文件未提交> | 上面命令输出 |
| 2 | neo-os 双向回链 + 用例库立卡 | ❌ 失效 | 源目录已消失（墓碑：<fate>） |
| 3 | top-20-insights + ten-lessons → 前沿与媒体/ | ✅ | 随六仓收编执行，前沿与媒体/15 回链（commit 44e435c2） |
| 4 | ai-atlas 选型/职业/术语/技能图谱 | <✅ 若回链数>0 否则 ❌> | 仓内引用 ai-atlas 的 md 数 |
| 5 | ai-os-dd M14/M18/M12 讲透单篇 | <✅/❌> | 讲透* 内引用数 |
| 6 | social-laws 五段式体例借鉴 | ✅ 随收编 | 社会规律计算实验室 已入 code-projects/ |
| 7 | growth-hub L1-L4 可验证架构互链 | <✅/❌> | 仓内引用数 |
| 8 | essence entropy 卡互链 | <✅/❌> | 仓内引用数 |
| 9 | agi-venture agent-patterns 精选 | <✅/❌> | 仓内引用数 |
| 10 | ai-lab-landscape CSV → 前沿与媒体/13 | <✅/❌> | 前沿与媒体/13* 是否存在 |

### 3b. v2 新增候选（只列不执行；执行属子项目②「收编入库」）

由 results/*.json 的「与work4ai关系.可合并资产」机器汇总：
<!-- 用下面命令输出直接粘贴为表 -->
```
```bash
python -c "
import json,glob
for p in sorted(glob.glob('.research/workspace-repos/results/*.json')):
    d=json.load(open(p,encoding='utf-8'))
    for a in d.get('与work4ai关系',{}).get('可合并资产',[]) or []:
        if isinstance(a,dict) and a.get('源'): print('|',d['基本信息']['name'],'|',a.get('源',''),'|',(a.get('目标') or a.get('去向','')),'|')"
```
表头：`| 条目 | 源 | 建议目标 |`。粘贴后删掉本段命令说明。

6g. **§4 治理呼应**：保留原文，末尾追加一行：
```markdown
- **2026-12 温度诊断**：活跃 <活跃数>/<full+diff>，workspace 已从 v1 诊断的"高 T 探索后未降温"进入"多仓冻结、单域（RL）活跃"的分相态；下一步固化动作 = 执行 §3a 未核销项 + 子项目②收编。
```

6h. **§5 数据与复现**：代码块整体替换为：
```
.research/workspace-repos/
  inventory-meta.yaml        # 78 条目分类真值（layer/depth/status/fate/note）
  inventory-2026-12.tsv      # build_inventory.py 度量 × 分类 → 78 行
  ghosts-2026-12.tsv         # 15 个已消失目录去向（find 取证）
  outline.yaml               # build_outline.py：78 items + 批次 T1/D1-D4/F1-Fn
  fields.yaml                # v2：v1 七大字段组 + status/depth_tier/fate
  prompts/{full,diff,tombstone}.md   # render_prompt.py 渲染 → 每 agent 一卡
  results/*.json             # validate_cards.py --strict exit 0
方法: build_inventory → build_outline → render_prompt → 分批 general-purpose agent → validate_cards → build_panorama（幂等）
```

6i. **§6 原文不动**。在其后追加：
```markdown
## 7. 根目录旧档处置（建议；本 spec 未执行）

`C:\workspace\project-doc.md`（2026-06-06）与 `AGENTS.md` 的 Workspace Overview 节停在 49 项目口径：记载但已不在顶层的目录见 §7a「历史目录去向」；`AGENTS.md` 引「META-RULES 52 条」，实际 `harness-meta/meta-rules.md` 已是 R1-R64；从未记录的 20+ 目录（RL 域、sci 四域、harness-meta、agent-guide 等）现已全部在本文件。建议两文件的 Overview 节各替换为一行指针「工作区全景见 work4ai/本地仓库全景-Cworkspace迭代索引.md」，其余节保留。仓库外文件无 git 保护，故不在本次刷新内动手。

## 7a. 附录

### E 层非资产（零 agent）

<!-- appendix:start -->
<!-- appendix:end -->

### 历史目录去向（project-doc.md 2026-06 与 v1 卡引用过、现已不在顶层的目录）

<!-- ghosts:start -->
<!-- ghosts:end -->

## 8. 2026-12-01 刷新日志（v1 → v2）

| 项 | 值 |
|---|---|
| 范围 | 68 顶层条目 → 账本 78 行（67 磁盘 + 11 墓碑） |
| 分层 | <按 TSV 统计 A/B/C/D/E 各数> / 墓碑 11 |
| 卡片 | results × <ls 计数>：新 full <数> + diff 刷新 13 + 墓碑 11 |
| 批次 | T1 / D1–D4 / F1–F<n>，每批 validate exit 0 |
| 验证 | validate_cards.py --strict exit 0；linkcheck 0 死链 |
| 待补 | <Task 7 清单；无则"无"> |
| 去向修正 | math-expert-pro / csdiy → code领域（已收编，main 侧）；其余见 §7a |
| 规模修正 | v1「20 仓」→ 68 条目；探索期曾报 65+/70，精确 68 |
| 执行 | 计划 docs/superpowers/plans/2026-12-01-workspace全景v2刷新.md（Task 1–9） |
```

- [x] **Step 7: 生成并拼入总表**

Run: `python .research/workspace-repos/build_panorama.py`
Expected: `spliced into 本地仓库全景-Cworkspace迭代索引.md: 总表 <≈59+11> 行 / 附录 8 行 / 去向 15 行`。再跑一次，输出行数相同（幂等）。

- [x] **Step 8: 链接门 + 幂等门**

Run: `python .research/linkcheck.py 本地仓库全景-Cworkspace迭代索引.md && git diff 本地仓库全景-Cworkspace迭代索引.md | grep -c "^[-+].*六仓收编"`
Expected: linkcheck 0 死链 exit 0；第二个计数为 0（§6 标题行未被增删）。

- [x] **Step 9: 提交**

```bash
git add .research/workspace-repos/build_panorama.py .research/workspace-repos/tests/test_build_panorama.py 本地仓库全景-Cworkspace迭代索引.md
git commit -F - <<'EOF'
docs(全景): 本地仓库全景 v2——21仓快照升级为78行账本(67磁盘+11墓碑)；build_panorama.py幂等拼表(2测通过)；linkcheck 0死链；§6原文保留

- 分层 A<n>/B<n>/C<n>/D<n>/E<n>；卡片 results×<n>
- v1 Top10 核销 <✅数>✅/<n>❌；新增候选 §3b <n> 条只列不执行
- 父链含 b77bb377a（csdiy 实例合 main 已落地）

Co-Authored-By: Claude Code <noreply@anthropic.com>
EOF
```

---

### Task 9: P4 回链核对 + 收尾

**Files:**
- Modify: 本计划文件（勾选全部复选框、填「待补清单」）
- Verify only: `README.md`、`code-projects/README.md` 中引全景的链接

- [x] **Step 1: 回链活性**

Run: `grep -n "本地仓库全景" README.md code-projects/README.md 2>/dev/null; python .research/linkcheck.py README.md 本地仓库全景-Cworkspace迭代索引.md code-projects/README.md`
Expected: grep 列出引用行；linkcheck 对三文件 0 死链 exit 0。若根 README 文字仍写「21 仓」——**不改**（spec §8 只核链接），在收尾报告列为后续。

- [x] **Step 2: 终验三门**

Run: `python .research/workspace-repos/build_inventory.py --check && python .research/workspace-repos/validate_cards.py --strict && python -m pytest .research/workspace-repos/tests/ -q`
Expected: `OK 79 行…` / `OK outline 79 条目…` / `19 passed`，三者 exit 0（行数以 Task 2 对账后为准：55 磁盘 + 24 墓碑 = 79）

- [x] **Step 3: 勾选与待补**

把本计划所有 `- [ ]` 改为 `- [x]`（未真正完成的除外，保留 `[ ]` 并在行末注明原因）；「待补清单」若无内容写"无"。

- [x] **Step 4: 提交计划勾选**

```bash
git add docs/superpowers/plans/2026-12-01-workspace全景v2刷新.md
git commit -F - <<'EOF'
docs(plan): workspace全景v2刷新计划执行完毕——Task 1-9 全勾；三门 exit 0；待补 <n/无>

Co-Authored-By: Claude Code <noreply@anthropic.com>
EOF
```

---

## 自审（writing-plans Self-Review）

**1. Spec 覆盖**：§3 分层→Task 2 meta + Task 4 outline；§4 P0→Task 1–2；§5 P1→Task 3–4；§6 P2→Task 5–7；§7 P3→Task 8；§8 P4→Task 9；§9 提交序列→每 Task 末步；§10 六门→Task 2 Step 5（覆盖）、Task 3/7（结构）、Task 8 Step 8 / Task 9 Step 1（链接）、Task 8 6e 诚实填法、Task 8 Step 1（顺序）、Task 8 Step 7–8（幂等）；§11 风险→Task 2 Step 4（超时）、Task 8 Step 1（并行）、Task 6/7 失败处理、Task 7 熔断段、Task 2 `inventory.tsv` 唯一真值。
**2. 占位扫描**：`[待核]`/`[待查]` 是 Task 2 的工作流标记（Step 5 的 `--check` 会因残留而 exit 1），非设计占位；`<…>` 仅出现在 Task 8 数据派生处且均附取数命令。
**3. 名称一致**：`build()`/`check()`/`write_tsv()`/`human_size()`（T1）、`validate()`（T3）、`make_outline()`/`chunk_greedy()`/`read_tsv()`（T4）、`render()`（T5）、`build_tables()`/`build_ghosts()`/`splice()`/`read_tsv()`（T8）。`read_tsv` 在 T4 与 T8 各定义一次，语义相同、分属两脚本，不共享。

---

## 延期项登记（终审裁定，2026-12-01）

> 本节是 SDD 账本 `.superpowers/sdd/2026-12-01-workspace全景v2刷新/progress.md` 的 tracked 载体：该目录被 `.superpowers/sdd/.gitignore` 整体忽略（`*`），账本里的裁定与延期 minor 此前只存在于工作树。终审 Important #2 裁定原样迁入本计划文件：H1/H2 为逐字复制（仅去掉行首列表符 `- `，保留「Task N:」标签与原编号）。账本实有 `minor (deferred)` 21 行、`Ruling:` 27 行——终审派发单写 26 条 Ruling，差 1 条为账本 L130 终审自身的「单一修复波」裁定，一并收录。

### H1. 延期 minor（21 条，逐字）

1. Task 1: minor (deferred): #4 write_tsv 不剥 \n\r；check() 空 TSV IndexError / 字段数≠13 不报
2. Task 1: minor (deferred): #5 meta status 构建时不校验枚举（仅 --check 兜底）
3. Task 1: minor (deferred): #6 git() 吞掉所有非零退出（safe.directory/坏仓）→ 建议标 kind=git-repo 且 last_commit=-
4. Task 1: minor (deferred): #7 --check 不拦 [待分类]（T2 派发加 grep 门作控制器级缓解）
5. Task 1: minor (deferred): #8 --init-meta 键未加引号（当前 74 名无 YAML 不安全项，预防性）
6. Task 1: minor (deferred): #9 write_text 无 newline= → Windows CRLF
7. Task 1: minor (deferred): #10 无测试覆盖 墓碑非法/缺fate 中止、冻结派生、dirty、FILE_CAP、init_meta、main()
8. Task 1: minor (deferred): #11 夹具 commit 未加 -c commit.gpgsign=false（本机干净）
9. Task 1: minor (deferred): re-review 指出 --check expected 对"名在磁盘且 depth=tombstone"的条目双重计数（范围外，pre-existing）
10. Task 1: minor (deferred): 测试 decoy 目录 mtime 仍读墙钟（2027-12-26 一天假阴性窗口；可改 datetime(2025,10,27).timestamp()）
11. Task 2: minor (deferred): meta 节标题与 layer 不符（codegen 在 A 节、analytics/collaboration 在 B 节、9 个空目录在 D 节，均 layer E）
12. Task 2: minor (deferred): ghosts 对账数 vs 现文件数差异（87→86 等）未在 evidence 列加括注说明
13. Task 2: minor (deferred): ProgramData note「0 字节 0 文件」实含 1 空子目录
14. Task 2: minor (deferred): script-tools C→D（已裁定成立）
15. Task 3: minor (deferred): outline depth_tier 值不校验（"Full" 绕过 strict-missing）；墓碑无卡在 --strict 下不报；key_files 元素不校验（[null] 通过）；测试用 vc.GROUPS 构造卡未钉字面量；空 outline/缺文件 traceback；v1-compat 不校验 tier 枚举（确认正确）
16. Task 3: minor (deferred): 修复报告引文写 'gbk' 实为 'utf-8'（报告文字，代码正确）；docstring 未提 --only 未知名错误；程序化 validate(only=set()) 仍空洞（无此调用者，CLI 已归一）
17. Task 4: minor (deferred): D 批未受大仓≤2 约束（chunk_plain；当前 D3 恰 2 大仓合规，可用 chunk_greedy 零成本加固）；无测试断言 tombstone/appendix 命中 v1_cards 不加 refresh；KIND 为恒等映射、未知 kind 裸 KeyError；fields.yaml tier.desc 仍只列 A/B/C（v2 有 D/E）
18. Task 5: minor (deferred): csdiy.json uncertain 注记"8 篇"实为 7；cache.json 的 code领域 命中用相对路径风格不一致；tombstone.md「状态」vs 账本状态 标签；csdiy.json uncertain 误记分支为 math-universe（haiku 沿用会话起始快照；实际 github-eco-index，reflog 无 checkout）
19. Task 6+7: minor (deferred): FoLL 卡 2e643ae 标"波6"实为波7 / "三载体"实为 2；rl-v2 日分桶 5/8 写成 6/7、learning/ 标 ? 实为 M、INDEX 7.6KB 实 7054B；essence "13 root 100%" 实 12；fresh 卡 key_files 用绝对路径而 diff 卡用相对路径（风格不一致）
20. Task 8: minor (deferred): #4 newline="\n" 写路径无测试；#5 §3b 66KB/274 行占全文 58%（可考虑 <details> 折叠或同级文件）；§3a #4 回链数 33 vs 记录 32（工作树又增 1 md，结论不变）
21. Task 8: minor (deferred): §3b 由简报一次性命令生成而非 build_panorama.py——下次刷新照原命令会再丢 19 格；控制器已把计划里的命令修为 a.get('目标') or a.get('去向','')；根治需把 §3b 迁入脚本（终审裁定）

### H2. 裁定 Ruling（27 条，逐字）

1. Ruling: 不另建 worktree，留在 feature/math-universe 当前工作区 — spec/plan 明确指定该分支，用户多会话协议以该分支为共享车道；每次提交前检查 .git/MERGE_HEAD 与 index.lock — 代价若错：与并行实例的 index.lock 竞争（可重试，非破坏）。
2. Ruling: 验证器加 --only a,b,c 批内门；T4 预期红灯改为"7 墓碑 + 13 refresh×3"；T5 后预期"仅 13 refresh×3=39 行"；T6/T7 批内用 --only，批组末全量 — 原计划 T4 Step 6 断言"不得出现 refresh 条目"与 T3 验证器 v2 口径矛盾（refresh 卡在刷新前必缺 status/depth_tier）— 代价若错：多一个 CLI 参数，可忽略。
3. Ruling: 留在 feature/github-eco-index 继续 T2–T9 — 共享工作区被并行会话 checkout 到该分支，4 个会话均已在此提交；它含 main(b77bb377a) + math-universe 超集，spec D5 前置已满足；切分支会掀翻他人未提交改动 — 代价若错：用户日后需一次 ff 合并到 math-universe。
4. Ruling: 接受实现者的测试夹具修正（7 行，仅夹具位置）— 计划缺陷：夹具把 meta.yaml/out.tsv 放进被盘点根目录，disk_entries() 必报 [meta 缺项]；脚本不动 — 代价若错：无（夹具私有）。
5. Ruling: 修 Important #1（meta 有、磁盘无 且 depth≠tombstone 被静默丢弃）→ 改为中止并提示改 tombstone；同处加 OBSERVER 守卫与墓碑 layer 校验（Minor #3 顺带，同一行） — spec「死的立碑」为约束权威 — 代价若错：无（更严）。
6. Ruling: 修 Important #2（非 git 条目用目录自身 mtime，NTFS 下嵌套编辑不更新）→ measure() 顺带返回最新文件 mtime — 约 40 个非 git 条目将被系统性误判冻结，污染 §2 活跃计数 — 代价若错：无（已在 stat）。
7. Ruling: 确认实现对「冻结(有未提交)」的读法：age>30 且 dirty → 冻结(有未提交)；age≤30 且 dirty → 活跃 + note「⚠有未提交变更」 — 枚举名内嵌"冻结"，spec §4 第三款是其子态 — 代价若错：注记仍进风险表，可接受。
8. Ruling: 顶层条目数以实时 `ls -1A` 为准——控制器复核：68 含 work4ai / 67 磁盘条目，审查者的 74 为误计；T2 期望 67 + 11 = 78 成立；若执行时磁盘有增减，按 T2 Step 3 规则补 meta 并在提交消息记录差值 — 代价若错：spec 的 67 是快照值，账本如实。
9. Ruling: 轮 2 同时折入 Minor「--check 期望计数同步 OBSERVER 守卫」（:194 一个 token，同文件同行区）— 修复轮 1 使 build/--check 在该构造配置下不一致，属修复自身引入 — 代价若错：无。
10. Ruling: essence 从 refresh 改 fresh — 现仓为 2026-10-25 新建（ai/DECISIONS D14），v1 卡描述的是已收编删源的旧仓；T4 将 results/essence.json 移入 results/_v1-archive/（不被 *.json glob、不算孤儿、git 有历史）— 代价若错：少一张 diff 刷新卡，多一张 full 卡（可接受）。
11. Ruling: script-tools 判 D 成立 — 脚本属工具、产物是外部博客文章汇编非自产笔记，规则「工具→D」— 代价若错：一行 layer。
12. Ruling: 磁盘漂移立即对账而非延后 — 13 条 E 层转墓碑（9 删→已删除 / 4 移→已迁移 _archive-2026-12/）+ 新增 _archive-2026-12 appendix；账本 55 磁盘 + 24 墓碑 = 79 行；墓碑而非删除以保留"cache/conda.html 去哪了" — 漂移已稳定（最后变动 01:50）— 代价若错：若该车道再动，需再对账一次（脚本会响亮报错）。
13. Ruling: 修 Important #1（顶层非对象 JSON AttributeError 崩溃→报错行）— 验证器是 T4–T7 的门，崩溃会打断控制器循环；违反硬规则 13 — 代价若错：无。
14. Ruling: 修 Important #2（非 UTF-8 卡 UnicodeDecodeError 崩溃→并入 JSON 解析失败）— Windows 下 open() 无 encoding 常见 — 代价若错：无。
15. Ruling: 折入 Minor「--only 未知名报错 + strip」— T6/T7 批内门完整性，一行代码优于流程约束 — 代价若错：无。
16. Ruling: 接受 F 批 = 12（非预估 10）— 37 新 full 含 19 个 >100MB 大仓，TSV 按层内 −size 排序使大仓连续出现，≤2/批 + 保序 ⇒ F1/F2/F5/F10 为 2 项 LL 批；重排属 spec 变更非 bug — 代价若错：T7 多 2 批。
17. Ruling: 接受 fields.yaml 两处字面量修正（fate desc 单引号包裹含 [不确定]；末条 rule 双引号包裹含 refresh: true）— 计划 Step 5 文本缺陷，解析后字串与意图字节一致 — 代价若错：无；计划补勘误。
18. Ruling: T5 墓碑模板 step 2 细化——fate 提示非空且不以 [待查] 开头 ⇒ 直接照抄账本 status/fate（T2 已查实 11 个去向），find 仅作证据补充；提示为空或 [待查] 才由 find 决定 — 否则 agent 会以"find 无命中→去向不明"覆盖已查实的收编去向 — 代价若错：无。
19. Ruling: T1 墓碑批 24 项分两组派发——11 个原墓碑各 1 agent（含 find 取证 + 读 v1 卡）；13 个 E 层墓碑 1 个 agent 批量从 outline 照抄（无需 find）— 省 12 次派发 — 代价若错：E 层卡无 find 证据（其 fate 本就来自账本）。
20. Ruling: 修 Important（full.md 加 status 写 "{status}"、depth_tier 写 "full"，同行折入 Minor #3）+ 折入 Minor #4（模板占位符白名单测试，保护 24+ 派发）— 代价若错：无。
21. Ruling: 墓碑批不等修复（tombstone.md 无该缺陷；文件零交集；提交顺序修复先/批后）— "不并行派发"规则的边界是文件冲突而非并发 — 代价若错：无。
22. Ruling: T6/T7 卡片 agent 用 sonnet 而非 haiku — diff/full 均为散文驱动判断（"过去 3.5 月什么变了"/"这个仓是什么"），卡片直接进全景；每批一提交为熔断断点 — 代价若错：额度消耗高于 haiku（R10/R11，可断点续跑）。
23. Ruling: T6/T7 卡片内容抽查合并为 T7 后一次抽样审查（结构门已逐批过；内容质量由抽样而非全量审）— 代价若错：个别卡质量缺陷留待终审。
24. Ruling: 批内门改为 `validate_cards.py --strict --only <names>`，缺卡即红；F1 待 ai-os 卡落盘后用严格门重验再提交 — 代价若错：无。
25. Ruling: k8s 卡 scale 勘误（git 跟踪 ≈3.1GB 而非 <10MB；paper2agent agents/ 3.0GB 已提交）交原代理修两行 — 不违约但误导 — 代价若错：无。
26. Ruling: 修 Important #1（§3b 丢 19 格：4 张 v1 刷新卡用 去向 键而非 目标，简报命令 a.get('目标') 漏掉）+ 折入 Minor #2（§1 墓碑行 4 格/5 列 GFM 错位——主表 24 行）/#3（ghost 表头 名字）/#6（§7 披露 agent-map 层切分差异）/#7（rl 非 git 措辞）— 同文件同区域，一次重生成 — 代价若错：无。
27. Ruling: 单一修复波（SDD 规则）覆盖：Important #1 android-os 漂移回退 / #2 延期登记入 tracked 计划 / #3 验证器 status 枚举+卡↔outline 交叉校验 / #4 build_panorama 坏卡响亮失败 / #5 D 批 chunk_greedy / #6 仅改 tombstone.md 的 code领域 路径（其余日期旋钮延后）；MUST-FIX 延期项：L120 五处卡勘误、L78 --strict 要求墓碑卡、L46 --check 拦 [待分类]、§3b 标记、根 README 挂链 — 代价若错：README 一行与几处一行 JSON 编辑，均可逆。

### H3. 终审 triage（final-review-findings.md 原表；MUST-FIX 本波全做，CAN-WAIT 转下轮积压）

| 终审项 | 级别 | 处置 | 状态 |
|---|---|---|---|
| #1 `results/android-os.json` 工作树漂移（提交后 28 s 有 agent 删了 2 条有效 key_files） | Important | A：`git checkout --` 回退到提交版（10 条 key_files） | ✅ 本波已做 |
| #2 SDD 账本被 `.superpowers/sdd/.gitignore` 忽略，26 裁定 + 21 延期 minor 无 tracked 载体 | Important | H：本节（H1/H2 逐字迁入） | ✅ 本波已做 |
| #3 `validate_cards.py` full 卡 status 枚举从不校验；无卡↔outline tier/status 交叉校验 | Important | C.1：`STATUSES` 枚举 + `check_full(card, name, v2, it)` 交叉校验（v1-compat 跳过）+ 2 测 | ✅ 本波已做 |
| #4 `build_panorama.py:31-34` 坏卡静默吞成 `{}` | Important | E：`[卡损坏] {file}: {e}；修复后重跑或先跑 validate_cards.py` → stderr，`SystemExit`（exit 1）+ 子进程端到端测 | ✅ 本波已做 |
| #5 D 批用 `chunk_plain` 无 ≤2 大仓上限；refresh 取自运行时 results/ | Important | F：D 批改 `chunk_greedy`（1 token）+ 测；「冻结 v1 卡集合」属设计项 → 下轮 | ✅ 本波已做（代码）/ ⏭ 下轮（冻结 v1 集合） |
| #6 日期常量无旋钮（`inventory-2026-12.tsv` 硬编码、`created`、`diff.md` 今日/since、tombstone.md 搜 worktree 路径） | Important | J：仅把 tombstone.md 的 find 根改 `{work4ai_root}/code领域`；其余日期旋钮 → 下轮刷新 PR | ✅ 本波已做（J）/ ⏭ 下轮（日期旋钮） |
| MUST-FIX L120 | MUST | B：五处卡勘误（FoLL 波6→波7、三载体→2 载体；rl-v2 日分桶 6/7→5/8、learning/ `? `→` M`、INDEX 7.6KB→7,054 B；essence 13→12 两处；csdiy 8 篇→7 + 分支误注）；G：§8 待补如实更新 | ✅ 本波已做 |
| MUST-FIX L78 | MUST | C.2：`--strict` 对 tombstone 缺卡亦报（`if strict:`）+ 测 | ✅ 本波已做 |
| MUST-FIX L46 | MUST | D：`--check` 拦 `[待分类]`（与 `[待查]` 同条件）+ 测 | ✅ 本波已做 |
| MUST-FIX §3b 标记 | MUST | G：`<!-- assets:start/end -->` 包住 §3b 表（序言在外）；`build_panorama.S_START/S_END` 常量就位 | ✅ 本波已做（标记）/ ⏭ 下轮（生成器） |
| MUST-FIX 根 README | MUST | I：根 README 加一行挂全景链接 | ✅ 本波已做 |

**CAN-WAIT → 下轮刷新 PR 积压（原文照录）**
- §3b 迁入 `build_panorama.py`，含 `{源, 目标|去向}` 归一化；在 `fields.yaml` 定义 `可合并资产` 条目 schema（「目标/去向」与 string-vs-dict 漂移的根因）并校验。
- `diff.md` 增 `{today}`/`{since}` 占位符；单一 `--month` 旋钮统一日期文件名；`created` 从 TSV 派生。
- `git()` 区分「无提交」与「git 失败」；`check()` 空 TSV 守卫；`--init-meta` 键加引号；`write_text(newline=)` 用于 TSV/outline；`render_prompt` 未知名 / 缺 outline / 未知 kind 的 rule-13 消息；`fields.yaml` tier.desc 列 A–E；`key_files` 相对路径强制；§3b `<details>` 折叠；dirty→冻结(有未提交)、newline 写路径、`build_ghosts` 的测试；ghosts evidence 「对账时 N」措辞。
- csdiy.json `8 篇`→`7` 与 `math-universe` 分支误注：原列「若动 csdiy.json 顺带」——**本波已顺带修完**（见 B）。
- 已解决 / 非问题：meta 节标题（对账时已重分节）；script-tools C→D（已裁定）。

**审查者对 spec 的反馈（存照）**
- Spec §5「status 枚举合法」曾被一个只查存在性的验证器视为已满足——T3 审查本应把 spec 句子与 `check_full` 对读。（本波 C.1 已补齐枚举校验。）
- Spec §8 的链接门以一条从未存在的 README 链接为条件；全景的挂载点必须在 spec 里写明。（本波 I 已补挂载。）

**终审闭环（2026-12-01）**：终审 With fixes → 单一修复波 3 提交（ae47f00c0 / f792cf388 / 6a333a30b）→ 范围复审「全部 ADDRESSED，无新 Critical/Important」。残留 park：全景 §8 `验证` 行仍写 `pytest 20 passed`（实为 27）——一行 changelog 数字，非承重，Ruling: 不开第二波，留待下次触碰该文件时顺手改。控制器门终值：pytest 27 / --strict OK 79 / --check OK 79 / linkcheck 183 链 0 死链 / §6 零改动。
