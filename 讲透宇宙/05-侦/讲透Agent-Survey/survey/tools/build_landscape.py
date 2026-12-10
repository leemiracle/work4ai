#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_landscape.py —— agent-survey 机算件生成器（TASKBOOK-build.md）。

纯标准库；python3.8 兼容（不用 3.9+ 语法）。data2 挂载 noexec，一律
`python3 /usr-data/data2/aiplus/agent-survey/tools/build_landscape.py` 调用。

产物（写到 /usr-data/data2/aiplus/agent-survey/ 根下）：
  REPOS.tsv  UNITS.tsv  W4AI-UNITS.tsv  STATS.md  LAYERS.md
`--selftest` 跑 §7 自检（内部连建两遍验幂等，五件产物会被重写为同一数据）。
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time

# ---------------------------------------------------------------- 配置区

SURVEY_ROOT = "/usr-data/data2/aiplus/agent-survey"
OUT_DIR = SURVEY_ROOT

P_S1 = "/usr-data/data2/repos/agent-repos/SYNTHESIS/DATA/repos-scored.tsv"
P_S2 = "/usr-data/data2/repos/agent-repos/deepwiki-batch/a-tier-queue.tsv"
P_S3 = "/usr-data/data2/aiplus/agent/_ua-scope-20261207.tsv"
P_S4 = "/usr-data/data2/aiplus/agent/INVENTORY.tsv"
P_S5 = "/usr-data/data2/aiplus/harness/INVENTORY.tsv"
P_S5B = "/usr-data/data2/aiplus/harness/_source/harness-list-20261113.tsv"
P_K1 = "/usr-data/data2/aiplus/agentic-books/_kb/INDEX.tsv"
P_K2 = SURVEY_ROOT + "/seed/card-covers.tsv"
P_K3 = SURVEY_ROOT + "/seed/units-seed.tsv"
P_K4 = SURVEY_ROOT + "/seed/groups.txt"
P_K7 = SURVEY_ROOT + "/seed/core-extra.tsv"
P_K5 = "/data/usershare/ai/work4ai/讲透总索引-deepwiki检索表.md"
P_K6 = "/data/usershare/ai/work4ai/讲透宇宙/05-侦/讲透Understand队列/CAPABILITY-INDEX.md"

W4AI_ROOT = "/data/usershare/ai/work4ai/"
AGENT_ROOT = "/usr-data/data2/aiplus/agent/"
HARNESS_REPOS = "/usr-data/data2/aiplus/harness/repos/"
ARS_ROOT = "/usr-data/data2/repos/agent-repos/"
BOOKS_ROOT = "/usr-data/data2/aiplus/agentic-books/"

PATH_PREFIXES = {
    "w4ai:": W4AI_ROOT,
    "aiplus:": "/usr-data/data2/aiplus/",
    "repos:": "/usr-data/data2/repos/",
    "skills:": "/home/lwz/.claude/skills/",
}

CORE_TOPICS = {"agent-framework", "coding-agent", "research-agent", "browser-computer-use",
               "rag-memory", "mcp-tools", "prompt-skills", "apps-chat"}
ADJ_TOPICS = {"awesome-learn", "eval-safety", "training-data", "infra-platform"}

AGENT_GROUP_PREFIXES = [
    "讲透宇宙/05-侦/讲透Agent/",
    "讲透宇宙/05-侦/讲透Harness/",
    "讲透宇宙/05-侦/讲透AAIF/",
    "讲透宇宙/05-侦/讲透browser-use/",
    "讲透宇宙/05-侦/讲透HKUDS/",
    "讲透宇宙/05-侦/讲透openJiuwen-ai/",
    "讲透宇宙/05-侦/讲透OpenDCAI/",
    "讲透宇宙/05-侦/讲透Understand队列/",
    "讲透宇宙/05-侦/讲透memory-fleet/",
    "讲透宇宙/05-侦/讲透Resources-agent-mcp/",
    "讲透宇宙/01-学/讲透Agent/讲透AgentEco/",
    "讲透宇宙/01-学/讲透Agent/讲透AwesomeAgents/",
    "讲透宇宙/01-学/讲透Agent/讲透awesome-agent-skills/",
    "讲透宇宙/01-学/讲透Agent/讲透agent-projects/",
    "讲透宇宙/01-学/讲透Agent/讲透agent/",
    "讲透宇宙/01-学/讲透Agent/讲透agents-from-scratch/",
    "讲透宇宙/01-学/讲透Agent/讲透ai-agent-handbook/",
    "讲透宇宙/01-学/讲透Agent/讲透awesome-agents/",
    "讲透宇宙/01-学/讲透Agent/讲透awesome-deepseek-agent/",
    "讲透宇宙/01-学/讲透Agent/讲透awesome-opencode/",
    "讲透宇宙/01-学/讲透Agent/讲透dify/",
    "讲透宇宙/01-学/讲透Agent/讲透agentgateway/",
    "讲透宇宙/01-学/讲透Agent/讲透agent-router/",
    "讲透宇宙/01-学/讲透Agent/讲透agents.md/",
]
UQ_PREFIX = "讲透宇宙/05-侦/讲透Understand队列/"

# 兜底候选根（排在 S1 之后）：被卡片覆盖但五张表都没有路径的仓（qda/ZJU-REAL/
# minimind/Liquid4All/mapping-networks 等）。仍是单路径 exists 判断，不 walk。
EXTRA_ROOTS = [
    "/usr-data/data2/repos/agent-repos/",           # + <org>/<name>
    "/usr-data/data2/repos/agent-repos/ZJU-REAL/",  # + <name>
    "/usr-data/data2/repos/deepseek-ai/",           # + <name>
    "/usr-data/data2/repos/ai-trending/",           # + <name>
    "/usr-data/data2/repos/browser-use/",           # + <name>（按仓名存放的集群）
    "/usr-data/data2/repos/aaif-projects/repos/",   # + <name>（按仓名存放的集群）
    "/usr-data/data1/",                             # + <name>（data1 散克隆，如 WeKnora）
]

# R7 属主校验：EXTRA_ROOTS[0] 带 owner（agent-repos/<org>/<name>）不受影响；其余 6 根按
# <name> 拼候选，仓名撞车会张冠李戴（实证：ai-trending/skills 真身 mattpocock/skills，
# 曾被 13 个 */skills 仓认作图谱来源）。命中后用 git remote 校验属主；remote 取不到或
# 解析不出时按「根→固定 owner」兜底；多 org 根（ai-trending/aaif-projects/data1）无兜底，
# 一律不认。r.paths 里优先级 >=7 的候选 = EXTRA_ROOTS[1:] 按仓名拼出的那些。
NAME_ROOT_PRIO_BASE = 7
NAME_ROOT_FIXED_OWNER = {
    "/usr-data/data2/repos/agent-repos/ZJU-REAL/": "ZJU-REAL",
    "/usr-data/data2/repos/deepseek-ai/": "deepseek-ai",
    "/usr-data/data2/repos/browser-use/": "browser-use",
    # ai-trending/、aaif-projects/repos/、data1/ 多 org，无固定 owner 兜底
}

_REMOTE_OWNER_CACHE = {}   # 克隆目录 → remote 属主（"" = 取不到/解析不出）
_GATE_CACHE = {}           # (候选路径, 属主小写) → 是否放行（每轮 build 重置，remote 结果保留）
OWNER_CHECK_STATS = {}     # 根 → [受检, remote放行, 兜底放行, 拒绝]


def reset_owner_stats():
    global OWNER_CHECK_STATS, _GATE_CACHE
    OWNER_CHECK_STATS = {}
    _GATE_CACHE = {}


def _remote_owner(clone_dir):
    if clone_dir in _REMOTE_OWNER_CACHE:
        return _REMOTE_OWNER_CACHE[clone_dir]
    owner = ""
    try:
        proc = subprocess.run(["git", "-C", clone_dir, "remote", "get-url", "origin"],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10)
        url = proc.stdout.decode("utf-8", errors="replace").strip()
        # 直连 / SSH / 镜像包裹（gh-proxy.com/https://github.com/o/r）都取 github.com 片段
        hits = re.findall(r"github\.com[/:]([^/\s]+?)/([^/\s]+?)(?:\.git)?\s*$", url, re.I)
        if hits:
            owner = hits[-1][0]
    except Exception:  # noqa: BLE001 git 缺失/超时/非仓目录
        owner = ""
    _REMOTE_OWNER_CACHE[clone_dir] = owner
    return owner


def name_root_ok(prio, cand, slug_owner):
    """EXTRA_ROOTS[1:] 按仓名拼出的候选（prio>=7）命中后做属主校验；其余候选直通。"""
    if prio < NAME_ROOT_PRIO_BASE or not cand.startswith(tuple(EXTRA_ROOTS[1:])):
        return True
    root = EXTRA_ROOTS[prio - NAME_ROOT_PRIO_BASE + 1]
    key = (root, cand, slug_owner.lower())
    if key in _GATE_CACHE:
        return _GATE_CACHE[key]
    st = OWNER_CHECK_STATS.setdefault(root, [0, 0, 0, 0])
    st[0] += 1
    owner = _remote_owner(cand)
    if owner:
        ok = owner.lower() == slug_owner.lower()
    else:
        fixed = NAME_ROOT_FIXED_OWNER.get(root)
        ok = fixed is not None and fixed.lower() == slug_owner.lower()
    if ok:
        st[1 if owner else 2] += 1
    else:
        st[3] += 1
    _GATE_CACHE[key] = ok
    return ok

# org 组未解析单元 → 组目录名映射 org（只有 repo-docs、目录名无 org 前缀的组）
GROUP_ORG = {
    "讲透宇宙/05-侦/讲透HKUDS": "HKUDS",
    "讲透宇宙/05-侦/讲透OpenDCAI": "OpenDCAI",
}

SKIP_DIR_NAMES = {".git", "node_modules", "__pycache__", ".understand-anything", "raw", "readmes"}
SCAN_MAX_DEPTH = 8

REPOS_HEADER = ["slug", "aliases", "tier", "stars", "stars_src", "layer12", "topic18", "hlayer7",
                "scope", "sources", "local_path", "clone_kind", "dw", "dw_pages", "w4ai_unit",
                "extras", "graph", "kg_nodes", "kg_edges", "kg_path", "depth", "deep_units",
                "license", "lang", "pushed"]
UNITS_HEADER = ["id", "kind", "title", "path", "bytes", "files", "topics", "covers", "source"]
W4_HEADER = ["unit_path", "group", "slug", "slug_src", "dw_pages", "repodocs_md", "repodocs_approx",
             "has_onboarding", "has_explain", "has_capability", "has_readme"]

EXPECTED_HEADERS = {
    "S1": ["path", "slug", "org", "name", "stars", "tier", "topic", "last_commit", "n_files",
           "lang1", "lang2", "dw", "graph", "host"],
    "S2": ["slug", "stars", "path", "graph", "files"],
    "S3": ["layer", "slug", "star", "lang", "py", "ts", "rsgo", "other_code", "md", "total",
           "graph", "partial", "shallow", "git", "path"],
    "S4": ["layer", "slug", "star", "lang", "license", "pushed", "flag", "status", "note"],
    "S5": ["layer", "slug", "star", "status", "note"],
    "S5b": ["layer", "org/name", "star", "lang", "license", "last_commit", "flag"],
    "K1": ["id", "type", "title", "path"],
}

SOURCE_ORDER = ["agent201", "harness80", "atier", "ars", "kbcard", "w4ai", "cap", "seedx"]

T0 = time.time()


def stage(name, count):
    print("[stage] %-22s %6.1fs  %s 条" % (name, time.time() - T0, count), flush=True)


def die(msg, code):
    sys.stderr.write(msg + "\n")
    sys.exit(code)


# ---------------------------------------------------------------- 输入读取

def read_tsv(path, code):
    """读制表符 TSV；首行列名与 EXPECTED_HEADERS[code] 对照，缺列打印差异退出码 2。"""
    if not os.path.isfile(path):
        die("[input] 缺输入 %s（%s）" % (code, path), 2)
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    header = lines[0].split("\t")
    missing = [c for c in EXPECTED_HEADERS[code] if c not in header]
    if missing:
        die("[input] %s 首行列名缺 %s；实际首行: %s" % (code, missing, header), 2)
    rows = []
    for ln in lines[1:]:
        if not ln:
            continue
        cells = ln.split("\t")
        while len(cells) < len(header):
            cells.append("")
        rows.append(dict(zip(header, cells)))
    return rows


def read_seed_pipe(path):
    """K2/K3：竖线分隔、# 注释。"""
    out = []
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for ln in f:
            ln = ln.rstrip("\n")
            if not ln.strip() or ln.lstrip().startswith("#"):
                continue
            out.append([c.strip() for c in ln.split("|")])
    return out


_K5_LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def load_k5():
    """K5 主表 → (relpath→slug, basename→slug)。链接路径剥 /deepwiki/INDEX.md 得单元相对路径。"""
    by_rel, by_base = {}, {}
    if not os.path.isfile(P_K5):
        return by_rel, by_base
    in_main = False
    with open(P_K5, "r", encoding="utf-8", errors="replace") as f:
        for ln in f:
            s = ln.strip()
            if s.startswith("## "):
                in_main = "主表" in s
                continue
            if not in_main or not s.startswith("|"):
                continue
            cells = [c.strip() for c in s.strip("|").split("|")]
            if len(cells) < 3 or not cells[0] or cells[0] == "领域" or set(cells[0]) <= set("-: "):
                continue
            link = None
            for c in cells:
                m = _K5_LINK.search(c)
                if m:
                    link = m.group(2).strip()
                    break
            if not link:
                continue
            slug = ""
            for c in cells:
                parts = c.split("/")
                if len(parts) == 2 and all(parts) and "http" not in c and not c.startswith("["):
                    slug = c
                    break
            if not slug:
                continue
            p = link
            if p.endswith("/INDEX.md"):
                p = p[:-len("/INDEX.md")]
            if p.endswith("/deepwiki"):
                p = p[:-len("/deepwiki")]
            p = p.strip("/")
            by_rel[p] = slug
            if p.split("/")[-1] not in by_base:
                by_base[p.split("/")[-1]] = slug
    return by_rel, by_base


_K6_NUM = re.compile(r"(\d+)\s*n\s*/\s*(\d+)\s*e", re.IGNORECASE)


def load_k6():
    """K6 首表（仓位完成状态）：[(简称, nodes, edges)]。"""
    rows = []
    if not os.path.isfile(P_K6):
        return rows
    in_tbl = False
    with open(P_K6, "r", encoding="utf-8", errors="replace") as f:
        for ln in f:
            s = ln.strip()
            if s.startswith("## "):
                if in_tbl:
                    break
                in_tbl = "仓位完成状态" in s
                continue
            if not in_tbl or not s.startswith("|"):
                continue
            cells = [c.strip() for c in s.strip("|").split("|")]
            if len(cells) < 3 or not cells[0].isdigit():
                continue
            m = _K6_NUM.search(cells[2])
            if m:
                rows.append((cells[1], int(m.group(1)), int(m.group(2))))
    return rows


def load_inputs():
    d = {}
    d["S1"] = read_tsv(P_S1, "S1")
    d["S2"] = read_tsv(P_S2, "S2")
    d["S3"] = read_tsv(P_S3, "S3")
    d["S4"] = read_tsv(P_S4, "S4")
    d["S5"] = read_tsv(P_S5, "S5")
    d["S5b"] = read_tsv(P_S5B, "S5b")
    d["K1"] = read_tsv(P_K1, "K1")
    k2_covers, k2_alias = [], []
    for cells in read_seed_pipe(P_K2):
        if cells and cells[0].startswith("alias="):
            old = cells[0][len("alias="):]
            if len(cells) >= 2 and old and cells[1]:
                k2_alias.append((old, cells[1]))
        elif len(cells) >= 2:
            k2_covers.append((cells[0], cells[1]))
    d["K2_covers"] = k2_covers
    d["K2_alias"] = k2_alias
    k3 = []
    for cells in read_seed_pipe(P_K3):
        while len(cells) < 6:
            cells.append("")
        k3.append(cells)
    d["K3"] = k3
    roots = []
    with open(P_K4, "r", encoding="utf-8", errors="replace") as f:
        for ln in f:
            ln = ln.strip()
            if ln and not ln.startswith("#"):
                roots.append(ln)
    d["K4"] = roots
    d["K5"] = load_k5()
    d["K6"] = load_k6()
    k7 = []
    for cells in read_seed_pipe(P_K7):  # slug | topic18 | layer12 | local_path | 备注
        while len(cells) < 5:
            cells.append("")
        k7.append({"slug": cells[0], "topic": cells[1], "layer": cells[2],
                   "path": cells[3], "note": cells[4]})
    d["K7"] = k7
    stage("load inputs",
          sum(len(d[k]) for k in ("S1", "S2", "S3", "S4", "S5", "S5b", "K1", "K7")))
    return d


# ---------------------------------------------------------------- work4ai 扫描（§4）

_SLUG_INDEX = re.compile(r"—\s*([A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+)")
_SLUG_GH = re.compile(r"github\.com/([A-Za-z0-9_.\-]+)/([A-Za-z0-9_.\-]+)")
_SLUG_AT = re.compile(r"([A-Za-z0-9][A-Za-z0-9_.\-]*/[A-Za-z0-9_.\-]+)\s+@[0-9a-fA-F]{6,40}")
_SLUG_QUOTE = re.compile(
    r"(?m)^\s*>?\s*([A-Za-z0-9][A-Za-z0-9_.\-]*/[A-Za-z0-9_.\-]+)\s+(?:·|（|\()", re.UNICODE)


def _resolve_unit_slug(unit_abs, rel_path, k5):
    """slug 解析顺序：index → K5 → README(github.com 优先，其次「slug @commit」) → dirname → unresolved。

    「slug @commit」是本机讲透队列 README 的固定头格式（> affaan-m/ECC @8ad4151…），
    任务书未列、现实需要，作为 readme 通道的兜底（slug_src 仍记 readme）。
    """
    idx = os.path.join(unit_abs, "deepwiki", "INDEX.md")
    if os.path.isfile(idx):
        try:
            with open(idx, "r", encoding="utf-8", errors="replace") as f:
                for _ in range(5):
                    line = f.readline()
                    if not line:
                        break
                    if line.strip():
                        m = _SLUG_INDEX.search(line)
                        if m:
                            return m.group(1), "index"
                        break
        except OSError:
            pass
    by_rel, by_base = k5
    rp = rel_path.strip("/")
    if rp in by_rel:
        return by_rel[rp], "k5"
    base = rp.split("/")[-1]
    if base in by_base:
        return by_base[base], "k5"
    rdm = os.path.join(unit_abs, "README.md")
    if os.path.isfile(rdm):
        try:
            with open(rdm, "r", encoding="utf-8", errors="replace") as f:
                text80 = "".join(f.readline() for _ in range(80))
        except OSError:
            text80 = ""
        m = _SLUG_GH.search(text80)
        if m and m.group(2).rstrip(".") not in ("orgs", "topics", "features"):
            return m.group(1) + "/" + m.group(2), "readme"
        m = _SLUG_AT.search(text80)
        if m:
            return m.group(1), "readme"
        m = _SLUG_QUOTE.search(text80)
        if m:
            return m.group(1), "readme"
    # org 组目录（HKUDS/OpenDCAI 等）：目录名无 org 前缀，组名映射优先于 `_`-拆分
    # 规则（Awesome_MLLMs_Reasoning 的 `_`-拆分会拆出假 org「Awesome」）；
    # browser-use 组下 docs/media/plugins 类目录不在表内，保持 unresolved。
    parent = rp.rsplit("/", 1)[0] if "/" in rp else ""
    if parent in GROUP_ORG:
        return GROUP_ORG[parent] + "/" + base, "dirname"
    if "_" in base and not base.startswith("_") and not base.endswith("_"):
        if "__" in base:
            org, name = base.split("__", 1)
        else:
            org, name = base.split("_", 1)
        if org and name and not org.startswith("."):
            return org + "/" + name, "dirname"
    return "", "unresolved"


def _unit_flags(unit_abs):
    names = set()
    try:
        with os.scandir(unit_abs) as it:
            names = {e.name for e in it}
    except OSError:
        names = set()
    has_cap = "CAPABILITY.md" in names
    has_rd = "README.md" in names
    has_ob = ("onboarding" in names and os.path.isdir(os.path.join(unit_abs, "onboarding"))) \
        or "ONBOARDING.md" in names
    has_ex = "explain" in names and os.path.isdir(os.path.join(unit_abs, "explain"))
    return has_ob, has_ex, has_cap, has_rd


def scan_w4ai(roots, k5):
    """单线程递归 scandir，根以下最大深度 8；跳过 SKIP_DIR_NAMES 与软链；
    单元＝直接含 deepwiki/ 或 repo-docs/ 或 CAPABILITY.md 的目录。"""
    units = []

    def visit(dir_abs, rel, depth):
        try:
            entries = sorted(os.scandir(dir_abs), key=lambda e: e.name)
        except OSError:
            return
        subdirs = []
        is_unit = False
        has_dw = has_rp = False
        for e in entries:
            n = e.name
            if n in SKIP_DIR_NAMES:
                continue
            try:
                if e.is_symlink():
                    continue
                if e.is_dir():
                    if n == "deepwiki":
                        has_dw = True
                        is_unit = True
                    elif n == "repo-docs":
                        has_rp = True
                        is_unit = True
                    else:
                        subdirs.append((n, e.path))
                elif e.is_file() and n == "CAPABILITY.md":
                    is_unit = True
            except OSError:
                continue
        if is_unit:
            dw_pages = 0
            if has_dw:
                try:
                    with os.scandir(os.path.join(dir_abs, "deepwiki")) as it:
                        dw_pages = sum(1 for e in it if e.name.endswith(".md") and e.name not in
                                       ("INDEX.md", "_coverage-check.md") and e.is_file())
                except OSError:
                    dw_pages = 0
            rp_md, rp_approx = 0, 0
            if has_rp:
                fl = os.path.join(dir_abs, "repo-docs", "_filelist.txt")
                if os.path.isfile(fl):
                    try:
                        with open(fl, "r", encoding="utf-8", errors="replace") as f:
                            rp_md = sum(1 for ln in f if ln.strip())
                    except OSError:
                        rp_md = 0
                else:
                    rp_approx = 1
                    try:
                        with os.scandir(os.path.join(dir_abs, "repo-docs")) as it:
                            rp_md = sum(1 for e in it if e.name.endswith(".md") and e.is_file())
                    except OSError:
                        rp_md = 0
            has_ob, has_ex, has_cap, has_rd = _unit_flags(dir_abs)
            slug, src = _resolve_unit_slug(dir_abs, rel, k5)
            _rp = rel.strip("/")
            units.append({
                "rel": _rp,
                "group": derive_group(_rp),
                "slug": slug,
                "slug_src": src,
                "dw_pages": dw_pages,
                "repodocs_md": rp_md,
                "repodocs_approx": rp_approx,
                "has_onboarding": 1 if has_ob else 0,
                "has_explain": 1 if has_ex else 0,
                "has_capability": 1 if has_cap else 0,
                "has_readme": 1 if has_rd else 0,
                "dir_base": os.path.basename(dir_abs),
                # 单仓成组的目录本身就是单元（如 …/讲透Agent/讲透agentgateway），
                # 路径无尾斜杠——须「等于去尾斜杠的前缀，或以带尾斜杠前缀开头」。
                "under_prefix": any(_rp == p.rstrip("/") or _rp.startswith(p)
                                    for p in AGENT_GROUP_PREFIXES),
            })
        if depth >= SCAN_MAX_DEPTH:
            return
        for n, p in subdirs:
            visit(p, rel + "/" + n if rel else n, depth + 1)

    for r in roots:
        if os.path.isdir(r):
            visit(r, r.strip("/").split("/")[-1], 0)
    units.sort(key=lambda u: u["rel"])
    stage("scan w4ai units", len(units))
    return units


def derive_group(rel_path):
    """组＝单元路径上最后一个「讲透」前缀目录（含单元自身）；没有则取第一段。

    任务书写「路径前两段（如 讲透宇宙/05-侦/讲透Agent；顶层组取第一段）」，例子实为三段；
    按「最深 讲透* 目录」取既吻合例子，也照顾 01-学/讲透Agent/讲透AgentEco 这类嵌套组。
    """
    segs = rel_path.split("/")
    last = -1
    for i, s in enumerate(segs):
        if s.startswith("讲透"):
            last = i
    if last >= 0:
        return "/".join(segs[:last + 1])
    return segs[0]


# ---------------------------------------------------------------- 别名与注册表

def build_alias_map(k2_alias):
    m = {old.lower(): new.lower() for old, new in k2_alias}
    for _ in range(5):  # 链式改名传递闭包
        changed = False
        for k, v in list(m.items()):
            if v in m and m[v] != v:
                m[k] = m[v]
                changed = True
        if not changed:
            break
    return m


class Repo(object):
    def __init__(self, key):
        self.key = key
        self.display = ""
        self.disp_rank = 99
        self.aliases = []
        self.stars = ""
        self.stars_src = ""
        self.layer12 = ""
        self.topic18 = ""
        self.hlayer7 = ""
        self.sources = []
        self.paths = []          # (优先级, 候选绝对路径)
        self.graph_cand = []     # (优先级, graph 值)
        self.s3 = None
        self.s4 = None
        self.s5 = None
        self.s5b = None
        self.s2 = None
        self.s1 = None
        self.covers = []
        self.units = []
        self.seedx = False
        # 派生字段
        self.tier = ""
        self.local_path = ""
        self.clone_kind = "none"
        self.disk_kind = "none"
        self.graph = ""
        self.dw = ""
        self.dw_pages = 0
        self.scope = ""
        self.extras = ""
        self.kg_nodes = ""
        self.kg_edges = ""
        self.kg_path = ""
        self.depth = "D"
        self.license = ""
        self.lang = ""
        self.pushed = ""


def build_registry(d, units, alias_map):
    repos = {}

    def resolve(slug):
        s = slug.strip().lower()
        return alias_map.get(s, s)

    def get(slug_raw, disp_source_rank):
        key = resolve(slug_raw)
        r = repos.get(key)
        if r is None:
            r = Repo(key)
            repos[key] = r
        if slug_raw and slug_raw.lower() in alias_map and slug_raw not in r.aliases:
            r.aliases.append(slug_raw)
        if slug_raw and (disp_source_rank < r.disp_rank or not r.display):
            r.disp_rank = min(r.disp_rank, disp_source_rank)
            r.display = slug_raw
        return r

    # 展示名优先级 S3(0) → S5(1) → S2(2) → S1(3) → K2(4) → 扫描单元(5)
    for row in d["S3"]:
        r = get(row["slug"], 0)
        r.s3 = row
        if "agent201" not in r.sources:
            r.sources.append("agent201")
        if not r.layer12:
            r.layer12 = row["layer"]
        if not r.stars and row["star"]:
            r.stars, r.stars_src = row["star"], "S3"
        p = row["path"]
        if p and not p.startswith("/"):
            r.paths.append((0, os.path.join(AGENT_ROOT, p)))
        r.graph_cand.append((1, row["graph"]))
    for row in d["S4"]:
        r = get(row["slug"], 0)
        r.s4 = row
        if "agent201" not in r.sources:
            r.sources.append("agent201")
        if not r.layer12:
            r.layer12 = row["layer"]
        if not r.stars and row["star"]:
            r.stars, r.stars_src = row["star"], "S4"
        note = row["note"]
        if note.startswith("/"):
            r.paths.append((1, note))
    for row in d["S5"]:
        r = get(row["slug"], 1)
        r.s5 = row
        if "harness80" not in r.sources:
            r.sources.append("harness80")
        if not r.hlayer7:
            r.hlayer7 = row["layer"]
        if not r.stars and row["star"]:
            r.stars, r.stars_src = row["star"], "S5"
        note = row["note"]
        if note.startswith("/"):
            r.paths.append((2, note))
        org_name = row["slug"].strip()
        if "/" in org_name:
            r.paths.append((3, os.path.join(HARNESS_REPOS, org_name)))
    for row in d["S5b"]:
        r = get(row["org/name"], 1)
        r.s5b = row
        if "harness80" not in r.sources:
            r.sources.append("harness80")
        if not r.stars and row["star"]:
            r.stars, r.stars_src = row["star"], "S5b"
    for row in d["S2"]:
        r = get(row["slug"], 2)
        r.s2 = row
        if "atier" not in r.sources:
            r.sources.append("atier")
        if not r.stars and row["stars"]:
            r.stars, r.stars_src = row["stars"], "S2"
        r.paths.append((4, row["path"]))
        r.graph_cand.append((0, row["graph"]))
    for row in d["S1"]:
        r = get(row["slug"], 3)
        r.s1 = row
        if "ars" not in r.sources:
            r.sources.append("ars")
        if not r.stars and row["stars"]:
            r.stars, r.stars_src = row["stars"], "S1"
        if not r.topic18:
            r.topic18 = row["topic"]
        p = row["path"]
        if p and not p.startswith("/"):
            r.paths.append((5, os.path.join(ARS_ROOT, p)))
        r.graph_cand.append((2, row["graph"]))
    for uid, slug in d["K2_covers"]:
        r = get(slug, 4)
        if "kbcard" not in r.sources:
            r.sources.append("kbcard")
        if uid not in r.covers:
            r.covers.append(uid)
    for u in units:
        if not u["slug"]:
            continue
        r = get(u["slug"], 5)
        r.units.append(u)
        if u["under_prefix"] and "w4ai" not in r.sources:
            r.sources.append("w4ai")
        if u["has_capability"] and "cap" not in r.sources:
            r.sources.append("cap")
    for row in d["K7"]:
        r = get(row["slug"], 6)
        r.seedx = True
        if "seedx" not in r.sources:
            r.sources.append("seedx")
        if row["topic"]:
            r.topic18 = row["topic"]  # R6：种子 topic18 覆盖旧值（layer12 仍只在空时回填）
        if not r.layer12 and row["layer"]:
            r.layer12 = row["layer"]
        if row["path"]:
            r.paths.append((-1, row["path"]))  # 种子给的克隆，优先于一切源表
    for r in repos.values():
        r.sources = [c for c in SOURCE_ORDER if c in r.sources]
        # 兜底候选根（排在 S1=5 之后）：卡片覆盖但五张表都没有路径的仓
        name = r.display.split("/", 1)[1] if "/" in r.display else r.display
        r.paths.append((6, EXTRA_ROOTS[0] + r.display))
        for _i, _root in enumerate(EXTRA_ROOTS[1:], start=7):
            r.paths.append((_i, _root + name))
        r.paths.sort(key=lambda t: t[0])
        r.graph_cand.sort(key=lambda t: t[0])
    stage("registry repos", len(repos))
    return repos


# ---------------------------------------------------------------- 派生字段

def stars_int(s):
    s = (s or "").strip()
    return int(s) if s.isdigit() else None


def _len_maybe(v):
    if isinstance(v, list):
        return str(len(v))
    if isinstance(v, dict):
        if isinstance(v.get("count"), int):
            return str(v["count"])
        return str(len(v))
    return ""


def compute_fields(repos, kg_by_key):
    for r in repos.values():
        si = stars_int(r.stars)
        if si is None:
            r.tier = ""
        else:
            r.tier = "A" if si >= 10000 else ("B" if si >= 1000 else "C")
        # local_path / clone_kind（路径优先级已在注册时排好；仓名候选过属主校验）
        slug_owner = r.display.split("/", 1)[0] if "/" in r.display else ""
        r.local_path = ""
        r.clone_kind = "none"
        r.disk_kind = "none"
        for _prio, cand in r.paths:
            if os.path.exists(cand) and name_root_ok(_prio, cand, slug_owner):
                r.local_path = cand
                base = os.path.realpath(cand) if os.path.islink(cand) else cand
                if os.path.islink(cand):
                    r.clone_kind = "symlink"
                gd = os.path.join(base, ".git")
                if not os.path.exists(gd):
                    r.disk_kind = "nogit"
                elif os.path.exists(os.path.join(gd, "shallow")):
                    r.disk_kind = "shallow"
                else:
                    r.disk_kind = "full"
                if r.clone_kind != "symlink":
                    r.clone_kind = r.disk_kind
                break
        # graph 列：S2 → S3 → S1 第一个非空
        for _, g in r.graph_cand:
            if g:
                r.graph = g
                break
        # 盘上图谱兜底：对全部候选路径逐个判断（不只取第一个存在的；软链走
        # realpath）。任一候选存在 knowledge-graph.json 且现有状态不算已完成
        # → graph=kg。来源列（TODO/NO/空）与盘上事实冲突时以盘上为准。
        # K6 同为图谱证据（firecrawl 图谱文件不在本机——clone 与单元目录均无
        # .understand-anything/，但 CAPABILITY-INDEX 记录 3135n/7400e/16L）。
        any_kg = False
        kg_path = ""
        for _prio, cand in r.paths:
            if not os.path.exists(cand) or not name_root_ok(_prio, cand, slug_owner):
                continue
            base = os.path.realpath(cand) if os.path.islink(cand) else cand
            if os.path.exists(os.path.join(base, ".understand-anything", "knowledge-graph.json")):
                any_kg = True
                kg_path = base
                break
        if any_kg:
            r.kg_path = kg_path
        if (any_kg or r.key in kg_by_key) and r.graph not in ("DONE", "YES", "graph"):
            r.graph = "kg"
        # dw
        if r.s1 is not None and r.s1["dw"]:
            r.dw = r.s1["dw"]
        elif any(u["dw_pages"] > 0 for u in r.units):
            r.dw = "TRUE_100"
        r.dw_pages = max([u["dw_pages"] for u in r.units], default=0)
        # scope
        core = (r.s3 is not None or r.s5 is not None or bool(r.covers)
                or (r.s1 is not None and r.s1["topic"] in CORE_TOPICS)
                or r.seedx
                or any(u["under_prefix"] for u in r.units))
        adj = (r.s1 is not None and r.s1["topic"] in ADJ_TOPICS) or r.s2 is not None
        r.scope = "core" if core else ("adjacent" if adj else "")
        # extras
        ex = []
        if any(u["has_onboarding"] for u in r.units):
            ex.append("onboard")
        if any(u["has_explain"] for u in r.units):
            ex.append("explain")
        if any(u["has_capability"] for u in r.units):
            ex.append("capability")
        if any(u["has_readme"] for u in r.units):
            ex.append("readme")
        if any(u["repodocs_md"] > 0 for u in r.units):
            ex.append("repodocs")
        r.extras = "+".join(ex)
        # kg 数字：K6 优先，否则本地 knowledge-graph.json（≤6MB）
        if r.key in kg_by_key:
            r.kg_nodes, r.kg_edges = kg_by_key[r.key]
        elif r.local_path:
            base = os.path.realpath(r.local_path) if r.clone_kind == "symlink" else r.local_path
            kg = os.path.join(base, ".understand-anything", "knowledge-graph.json")
            try:
                if os.path.isfile(kg) and os.stat(kg).st_size <= 6 * 1024 * 1024:
                    with open(kg, "r", encoding="utf-8", errors="replace") as f:
                        g = json.load(f)
                    r.kg_nodes = _len_maybe(g.get("nodes"))
                    r.kg_edges = _len_maybe(g.get("edges"))
            except (OSError, ValueError, AttributeError):
                pass
        # depth（取最高；等级 A > B > C > D；any_kg 为盘上图谱兜底信号）
        lvl = "D"
        if r.dw == "TRUE_100" or any(u["dw_pages"] > 0 or u["repodocs_md"] > 0 for u in r.units):
            lvl = "C"
        if (r.s2 is not None and r.s2["graph"] in ("DONE", "DOING")) \
                or (r.s3 is not None and r.s3["graph"] == "YES") \
                or (r.s1 is not None and r.s1["graph"] in ("graph", "partial")) \
                or any_kg or (r.key in kg_by_key):
            lvl = "B"
        if r.covers or any(u["has_capability"] for u in r.units):
            lvl = "A"
        r.depth = lvl
        # license / lang / pushed：S4 → S5b
        r.license = r.s4["license"] if r.s4 else ""
        r.lang = r.s4["lang"] if r.s4 else ""
        r.pushed = r.s4["pushed"] if r.s4 else ""
        if not r.license and r.s5b:
            r.license = r.s5b.get("license", "")
        if not r.lang and r.s5b:
            r.lang = r.s5b.get("lang", "")
        if not r.pushed and r.s5b:
            r.pushed = r.s5b.get("last_commit", "")
    stage("compute fields", len(repos))


def assign_kg_from_k6(k6, units):
    """K6 简称 → 扫描单元目录名（剥括号注记；opencode (anomalyco fork) 靠注记词对
    opencode-anomalyco）→ 单元已解析 slug → (nodes, edges)。对不上就跳过。"""
    by_base = {}
    for u in units:
        by_base.setdefault(u["dir_base"].lower(), []).append(u)
    out = {}
    for cell, nodes, edges in k6:
        m = re.match(r"\s*([^（(]+)", cell)
        base = (m.group(1).strip().lower() if m else cell.strip().lower())
        ann = cell[m.end():] if m else ""
        ann_words = set(re.findall(r"[A-Za-z0-9][A-Za-z0-9\-_.]{2,}", ann.lower()))
        cands = list(by_base.get(base, []))
        if not cands:
            ext = [u for b, us in by_base.items()
                   if b.startswith(base + "-") or b.startswith(base + "_") for u in us]
            scored = []
            for u in ext:
                hit = sum(1 for w in ann_words if w in u["dir_base"].lower())
                if hit > 0:
                    scored.append((-hit, u["rel"], u))
            if scored:
                scored.sort(key=lambda t: (t[0], t[1]))
                cands = [scored[0][2]]
        if not cands:
            continue
        if len(cands) > 1:
            pref = [u for u in cands if u["rel"].startswith(UQ_PREFIX)]
            if len(pref) == 1:
                cands = pref
            elif len(cands) > 1:
                continue
        u = cands[0]
        if u["slug"]:
            key = u["slug"].lower()
            if key not in out:
                out[key] = (str(nodes), str(edges))
    return out


# ---------------------------------------------------------------- 排序与 TSV

def repo_sort_key(r):
    si = stars_int(r.stars)
    return (0 if r.scope == "core" else 1, r.depth,
            0 if si is not None else 1, -(si if si is not None else 0),
            r.display.lower())


def final_rows(repos):
    rows = [r for r in repos.values() if r.scope in ("core", "adjacent")]
    rows.sort(key=repo_sort_key)
    return rows


def repos_tsv(rows):
    out = ["\t".join(REPOS_HEADER)]
    for r in rows:
        out.append("\t".join([
            r.display, "+".join(r.aliases), r.tier, r.stars, r.stars_src, r.layer12, r.topic18,
            r.hlayer7, r.scope, "+".join(r.sources), r.local_path, r.clone_kind, r.dw,
            str(r.dw_pages) if r.dw_pages else "",
            " ; ".join(u["rel"] for u in sorted(r.units, key=lambda u: u["rel"])),
            r.extras, r.graph, r.kg_nodes, r.kg_edges, r.kg_path, r.depth, "+".join(r.covers),
            r.license, r.lang, r.pushed,
        ]))
    return ("\n".join(out) + "\n").encode("utf-8")


def resolve_prefixed(path):
    if ":" in path and path.split(":", 1)[0] + ":" in PATH_PREFIXES:
        pre = path.split(":", 1)[0] + ":"
        return PATH_PREFIXES[pre] + path[len(pre):]
    return path


def stat_path(abs_p, missing_list):
    try:
        st = os.stat(abs_p)
    except OSError:
        missing_list.append(abs_p)
        return "", ""
    if os.path.isdir(abs_p):
        tot_b, tot_f = 0, 0
        for root, dirs, files in os.walk(abs_p, followlinks=False):
            dirs.sort()
            for fn in sorted(files):
                fp = os.path.join(root, fn)
                try:
                    tot_b += os.stat(fp).st_size
                    tot_f += 1
                except OSError:
                    pass
        return str(tot_b), str(tot_f)
    return str(st.st_size), "1"


def build_units_rows(d, missing_k3, missing_k1):
    rows = []
    for cells in d["K3"]:
        uid, kind, title, path = cells[0], cells[1], cells[2], cells[3]
        topics, covers = cells[4], cells[5]
        b, n = stat_path(resolve_prefixed(path), missing_k3)
        rows.append("\t".join([uid, kind, title, path, b, n, topics, covers, "seed"]))
    for row in d["K1"]:
        abs_p = os.path.join(BOOKS_ROOT, row["path"])
        b, n = stat_path(abs_p, missing_k1)
        rows.append("\t".join([row["id"], row["type"], row["title"],
                               "aiplus:agentic-books/" + row["path"], b, n, "", "",
                               "agentic-books"]))
    return rows


def w4ai_tsv(units):
    out = ["\t".join(W4_HEADER)]
    for u in units:
        out.append("\t".join([
            u["rel"], u["group"], u["slug"], u["slug_src"],
            str(u["dw_pages"]) if u["dw_pages"] else "",
            str(u["repodocs_md"]) if u["repodocs_md"] else "",
            "1" if u["repodocs_approx"] else "0",
            str(u["has_onboarding"]), str(u["has_explain"]),
            str(u["has_capability"]), str(u["has_readme"]),
        ]))
    return ("\n".join(out) + "\n").encode("utf-8")


# ---------------------------------------------------------------- STATS / LAYERS

def _lay_sort(x):
    m = re.match(r"L(\d+)", x)
    return int(m.group(1)) if m else 99


def stats_md(d, units, rows, missing_k3, missing_k1, unit_rows, gen_time):
    L = []
    L.append("# agent-survey 机算全景 · STATS")
    L.append("")
    L.append("- 生成时刻：%s" % gen_time)
    L.append("- 输入行数：S1=%d S2=%d S3=%d S4=%d S5=%d S5b=%d K1=%d K2封面=%d K2别名=%d "
             "K3=%d K4根=%d K5主表=%d K6行=%d K7=%d"
             % (len(d["S1"]), len(d["S2"]), len(d["S3"]), len(d["S4"]), len(d["S5"]), len(d["S5b"]),
                len(d["K1"]), len(d["K2_covers"]), len(d["K2_alias"]), len(d["K3"]), len(d["K4"]),
                len(d["K5"][0]), len(d["K6"]), len(d["K7"])))
    L.append("- 扫描单元总数：%d（slug 解析失败 %d）"
             % (len(units), sum(1 for u in units if u["slug_src"] == "unresolved")))
    L.append("- 知识单元数：%d（seed %d + agentic-books %d）"
             % (len(unit_rows), len(d["K3"]), len(d["K1"])))
    L.append("- 仓库行：%d（core %d / adjacent %d）"
             % (len(rows), sum(1 for r in rows if r.scope == "core"),
                sum(1 for r in rows if r.scope == "adjacent")))
    L.append("")

    L.append("## 仓库总表")
    L.append("")
    c = {}
    for r in rows:
        c.setdefault(r.scope, {}).setdefault(r.depth, 0)
        c[r.scope][r.depth] += 1
    L.append("| scope | A | B | C | D | 合计 |")
    L.append("|---|---|---|---|---|---|")
    for sc in ("core", "adjacent"):
        cc = c.get(sc, {})
        L.append("| %s | %d | %d | %d | %d | %d |"
                 % (sc, cc.get("A", 0), cc.get("B", 0), cc.get("C", 0), cc.get("D", 0),
                    sum(cc.values())))
    L.append("| 合计 | %d | %d | %d | %d | %d |"
             % (sum(v.get("A", 0) for v in c.values()), sum(v.get("B", 0) for v in c.values()),
                sum(v.get("C", 0) for v in c.values()), sum(v.get("D", 0) for v in c.values()),
                len(rows)))
    L.append("")
    L.append("- 深度合计：A=%d B=%d C=%d D=%d"
             % (sum(1 for r in rows if r.depth == "A"), sum(1 for r in rows if r.depth == "B"),
                sum(1 for r in rows if r.depth == "C"), sum(1 for r in rows if r.depth == "D")))
    L.append("")
    t = {}
    for r in rows:
        t.setdefault(r.tier or "-", {}).setdefault(r.depth, 0)
        t[r.tier or "-"][r.depth] += 1
    L.append("| tier | A | B | C | D | 合计 |")
    L.append("|---|---|---|---|---|---|")
    for tt in ("A", "B", "C", "-"):
        cc = t.get(tt, {})
        L.append("| %s | %d | %d | %d | %d | %d |"
                 % (tt if tt != "-" else "（无 stars）", cc.get("A", 0), cc.get("B", 0),
                    cc.get("C", 0), cc.get("D", 0), sum(cc.values())))
    L.append("")

    L.append("## 按层")
    L.append("")
    L.append("### 12 层（layer12）")
    L.append("")
    L.append("| 层 | 仓数 | A | B | C | D |")
    L.append("|---|---|---|---|---|---|")
    for lay in sorted({r.layer12 for r in rows if r.layer12}, key=_lay_sort):
        sub = [r for r in rows if r.layer12 == lay]
        L.append("| %s | %d | %d | %d | %d | %d |"
                 % (lay, len(sub), sum(1 for r in sub if r.depth == "A"),
                    sum(1 for r in sub if r.depth == "B"), sum(1 for r in sub if r.depth == "C"),
                    sum(1 for r in sub if r.depth == "D")))
    L.append("")
    L.append("### harness 7 层（hlayer7）")
    L.append("")
    L.append("| 层 | 仓数 | A | B | C | D |")
    L.append("|---|---|---|---|---|---|")
    for lay in sorted({r.hlayer7 for r in rows if r.hlayer7}, key=_lay_sort):
        sub = [r for r in rows if r.hlayer7 == lay]
        L.append("| %s | %d | %d | %d | %d | %d |"
                 % (lay, len(sub), sum(1 for r in sub if r.depth == "A"),
                    sum(1 for r in sub if r.depth == "B"), sum(1 for r in sub if r.depth == "C"),
                    sum(1 for r in sub if r.depth == "D")))
    L.append("")
    L.append("### 核心仓（不在 12 层与 harness 线）按 topic18")
    L.append("")
    rest = [r for r in rows if r.scope == "core" and not r.layer12 and not r.hlayer7]
    by_topic = {}
    for r in rest:
        by_topic.setdefault(r.topic18 or "（无 topic）", []).append(r)
    L.append("| topic18 | 仓数 |")
    L.append("|---|---|")
    for tp in sorted(by_topic, key=lambda x: (-len(by_topic[x]), x)):
        L.append("| %s | %d |" % (tp, len(by_topic[tp])))
    L.append("")

    def si(r):
        return stars_int(r.stars) or 0

    L.append("## 缺口清单")
    L.append("")
    g1_all = [r for r in rows if si(r) >= 10000 and r.depth == "D"]
    L.append("### ① stars≥10000 且 depth=D（%d，列前 50）" % len(g1_all))
    L.append("")
    for r in sorted(g1_all, key=lambda r: (-si(r), r.display.lower()))[:50]:
        L.append("- %s ★%s" % (r.display, r.stars))
    if not g1_all:
        L.append("- （无）")
    g2_all = [r for r in rows if si(r) >= 10000 and r.graph not in ("DONE", "YES", "graph", "kg")]
    L.append("")
    L.append("### ② stars≥10000 且图谱未成 graph∉{DONE,YES,graph,kg}（%d，列前 50）" % len(g2_all))
    L.append("")
    for r in sorted(g2_all, key=lambda r: (-si(r), r.display.lower()))[:50]:
        L.append("- %s ★%s graph=%s" % (r.display, r.stars, r.graph or "（空）"))
    if not g2_all:
        L.append("- （无）")
    g3 = [row for row in d["S2"] if row["graph"] == "DOING"]
    L.append("")
    L.append("### ③ S2 DOING 行（%d）" % len(g3))
    L.append("")
    for row in g3:
        L.append("- %s" % row["slug"])
    if not g3:
        L.append("- （无）")
    unit_slugs = {u["slug"].lower() for u in units if u["slug"]}
    g4 = [row for row in d["S1"]
          if row["dw"] == "TRUE_100" and row["slug"].strip().lower() not in unit_slugs]
    g4.sort(key=lambda row: (-(int(row["stars"]) if row["stars"].isdigit() else 0),
                             row["slug"].lower()))
    L.append("")
    L.append("### ④ S1 TRUE_100 但无同 slug 扫描单元（%d，列前 20 例）" % len(g4))
    L.append("")
    for row in g4[:20]:
        L.append("- %s" % row["slug"])
    g5 = [u for u in units if u["slug_src"] == "unresolved" and u["under_prefix"]]
    L.append("")
    L.append("### ⑤ slug_src=unresolved 且单元在 agent 组前缀下（%d，列前 30 例）" % len(g5))
    L.append("")
    for u in g5[:30]:
        L.append("- %s" % u["rel"])
    if not g5:
        L.append("- （无）")
    g6 = []
    for r in rows:
        if not r.s3:
            continue
        exp, git_col, disk = r.s3["shallow"], r.s3["git"], r.disk_kind
        bad = ((exp == "true" and disk != "shallow")
               or (exp == "false" and disk == "shallow")
               or (git_col == "git" and disk == "nogit")
               or (git_col == "nogit" and disk != "nogit"))
        if bad:
            g6.append((r.display, r.clone_kind, disk, exp, git_col))
    L.append("")
    L.append("### ⑥ clone_kind 与 S3 shallow/git 交叉不一致（%d，列前 20 例）" % len(g6))
    L.append("")
    for slug, ck, disk, exp, gc in g6[:20]:
        L.append("- %s：clone_kind=%s 盘上=%s S3.shallow=%s S3.git=%s" % (slug, ck, disk, exp, gc))
    if not g6:
        L.append("- （无）")
    L.append("")

    L.append("## 知识单元")
    L.append("")
    kinds = {}
    for cells in d["K3"]:
        kinds[cells[1]] = kinds.get(cells[1], 0) + 1
    for row in d["K1"]:
        kinds[row["type"]] = kinds.get(row["type"], 0) + 1
    L.append("| kind | 单元数 |")
    L.append("|---|---|")
    for k in sorted(kinds):
        L.append("| %s | %d |" % (k, kinds[k]))
    unit_cells = [r.split("\t") for r in unit_rows]
    tot_b = sum(int(r[4]) for r in unit_cells if len(r) > 4 and r[4])
    tot_f = sum(int(r[5]) for r in unit_cells if len(r) > 5 and r[5])
    L.append("")
    L.append("- 总字节：%s；总文件数：%s" % (format(tot_b, ","), format(tot_f, ",")))
    L.append("- K3 path 不存在：%d（应为 0）；K1 path 不存在：%d" % (len(missing_k3), len(missing_k1)))
    L.append("")
    return ("\n".join(L) + "\n").encode("utf-8")


def layers_md(rows):
    L = ["# agent-survey 机算分层仓表", ""]

    def read_hint(r):
        if r.covers:
            return "+".join(r.covers)
        if r.units:
            first = sorted(r.units, key=lambda u: u["rel"])[0]
            segs = first["rel"].split("/")
            return "/".join(segs[-2:]) if len(segs) >= 2 else first["rel"]
        return "—"

    def star_sort(r):
        return (0 if stars_int(r.stars) is not None else 1, -(stars_int(r.stars) or 0),
                r.display.lower())

    def emit(title, sub, limit):
        L.append("## %s（%d 仓）" % (title, len(sub)))
        L.append("")
        if not sub:
            L.append("（无）")
            L.append("")
            return
        L.append("| 仓 | ★ | 深度 | 知识层(页) | 图谱 | 去哪读 |")
        L.append("|---|---|---|---|---|---|")
        for r in sub[:limit]:
            pages = str(r.dw_pages) if r.dw_pages else ("TRUE_100" if r.dw == "TRUE_100" else "—")
            graph = ("%sn/%se" % (r.kg_nodes, r.kg_edges)) if (r.kg_nodes and r.kg_edges) \
                else (r.graph or "—")
            L.append("| %s | %s | %s | %s | %s | %s |"
                     % (r.display, r.stars or "—", r.depth, pages, graph, read_hint(r)))
        if len(sub) > limit:
            L.append("")
            L.append("另有 %d 仓见 REPOS.tsv" % (len(sub) - limit))
        L.append("")

    for lay in sorted({r.layer12 for r in rows if r.layer12}, key=_lay_sort):
        emit(lay, sorted([r for r in rows if r.layer12 == lay], key=star_sort), 40)
    for lay in sorted({r.hlayer7 for r in rows if r.hlayer7}, key=_lay_sort):
        emit(lay + "（harness）", sorted([r for r in rows if r.hlayer7 == lay], key=star_sort), 15)
    rest = [r for r in rows if r.scope == "core" and not r.layer12 and not r.hlayer7]
    by_topic = {}
    for r in rest:
        by_topic.setdefault(r.topic18 or "（无 topic）", []).append(r)
    L.append("## 核心仓（不在 12 层与 harness 线，按 topic18）")
    L.append("")
    for tp in sorted(by_topic, key=lambda x: (-len(by_topic[x]), x)):
        emit("topic：" + tp, sorted(by_topic[tp], key=star_sort), 25)
    return ("\n".join(L) + "\n").encode("utf-8")


# ---------------------------------------------------------------- 主流程

def build_all(write=True):
    reset_owner_stats()
    d = load_inputs()
    units = scan_w4ai(d["K4"], d["K5"])
    alias_map = build_alias_map(d["K2_alias"])
    kg_by_key = assign_kg_from_k6(d["K6"], units)
    repos = build_registry(d, units, alias_map)
    compute_fields(repos, kg_by_key)
    rows = final_rows(repos)
    missing_k3, missing_k1 = [], []
    unit_rows = build_units_rows(d, missing_k3, missing_k1)
    gen_time = time.strftime("%Y-%m-%d %H:%M:%S")
    out = {
        "REPOS.tsv": repos_tsv(rows),
        "UNITS.tsv": ("\n".join(["\t".join(UNITS_HEADER)] + unit_rows) + "\n").encode("utf-8"),
        "W4AI-UNITS.tsv": w4ai_tsv(units),
        "STATS.md": stats_md(d, units, rows, missing_k3, missing_k1, unit_rows, gen_time),
        "LAYERS.md": layers_md(rows),
    }
    stage("render products", len(out))
    if write:
        for name, data in out.items():
            with open(os.path.join(OUT_DIR, name), "wb") as f:
                f.write(data)
        stage("write products", sum(v.count(b"\n") for v in out.values()))
    return d, units, repos, rows, out


def print_owner_stats():
    # R7 属主校验台账：根 → 受检/remote 放行/兜底放行/拒绝（未受检的根也列出）
    for _root in EXTRA_ROOTS[1:]:
        st = OWNER_CHECK_STATS.get(_root, [0, 0, 0, 0])
        print("[r7] 属主校验 %s 受检=%d 放行(remote)=%d 放行(兜底)=%d 拒绝=%d"
              % (_root, st[0], st[1], st[2], st[3]), flush=True)


def md5(b):
    return hashlib.md5(b).hexdigest()


def selftest():
    print("== selftest：连跑两遍验幂等 ==", flush=True)
    _, _, _, _, out1 = build_all(write=True)
    d2, _, _, rows2, out2 = build_all(write=True)
    results = []

    def check(name, ok, detail=""):
        results.append(ok)
        print("%s %s%s" % ("PASS" if ok else "FAIL", name, ("  " + detail) if detail else ""),
              flush=True)

    same4 = all(md5(out1[n]) == md5(out2[n])
                for n in ("REPOS.tsv", "UNITS.tsv", "W4AI-UNITS.tsv", "LAYERS.md"))
    check("1a 四件逐字节相同", same4)
    f1 = [ln for ln in out1["STATS.md"].decode("utf-8").split("\n") if "生成时刻" not in ln]
    f2 = [ln for ln in out2["STATS.md"].decode("utf-8").split("\n") if "生成时刻" not in ln]
    check("1b STATS 仅生成时刻一行不同", f1 == f2)
    disk_ok = True
    for n in ("REPOS.tsv", "UNITS.tsv", "W4AI-UNITS.tsv", "STATS.md", "LAYERS.md"):
        with open(os.path.join(OUT_DIR, n), "rb") as f:
            if md5(f.read()) != md5(out2[n]):
                disk_ok = False
    check("1c 盘上五件与第二遍一致", disk_ok)

    by_key = {r.key: r for r in rows2}
    alias_map = build_alias_map(d2["K2_alias"])
    for label, src, col in (("S3", d2["S3"], "slug"), ("S5", d2["S5"], "slug"),
                            ("S2", d2["S2"], "slug")):
        want = [alias_map.get(row[col].strip().lower(), row[col].strip().lower()) for row in src]
        miss = sorted({w for w in want if w not in by_key})
        check("2 %s %d slug 全在 REPOS" % (label, len(want)), not miss,
              ("缺：%s" % miss[:5]) if miss else "")
    want_k2 = sorted({alias_map.get(s.lower(), s.lower()) for _, s in d2["K2_covers"]})
    miss = [w for w in want_k2 if w not in by_key]
    check("2 K2 cover slug 全在 REPOS（%d）" % len(want_k2), not miss,
          ("缺：%s" % miss[:5]) if miss else "")
    keys = [r.key for r in rows2]
    check("2 REPOS 无重复 slug", len(keys) == len(set(keys)))
    check("2 depth 只取 A/B/C/D", all(r.depth in ("A", "B", "C", "D") for r in rows2))

    def getr(slug):
        return by_key.get(slug.lower())

    r = getr("a2aproject/A2A")
    ok = (r is not None and any("05-侦/讲透Agent/a2aproject_A2A" in u["rel"] for u in r.units)
          and r.dw == "TRUE_100" and r.layer12 == "L4MCP协议")
    check("3 a2aproject/A2A（单元+TRUE_100+L4MCP协议）", ok,
          "" if ok else "实际：%s" % ([";".join(u["rel"] for u in r.units), r.dw, r.layer12]
                                     if r else "不在 REPOS"))
    for s in ("openai/codex", "deepseek-ai/deepseek-harness", "humanfia/qda", "earendil-works/pi"):
        r = getr(s)
        ok = r is not None and r.depth == "A" and bool(r.covers)
        check("3 %s depth=A 且 deep_units 非空" % s, ok,
              "" if ok else "实际：depth=%s covers=%s" % (r.depth if r else "无行",
                                                          "+".join(r.covers) if r else "-"))
    r = getr("langchain-ai/langchain")
    ok = r is not None and r.layer12 == "L1框架" and r.stars == "149429"
    check("3 langchain-ai/langchain（L1框架/149429）", ok,
          "" if ok else "实际：%s" % ([r.layer12, r.stars] if r else "不在 REPOS"))
    r = getr("affaan-m/ECC")
    ok = (r is not None and r.depth == "A" and "capability" in r.extras.split("+")
          and r.hlayer7 != "")
    check("3 affaan-m/ECC（A+capability+hlayer7）", ok,
          "" if ok else "实际：%s" % ([r.depth, r.extras, r.hlayer7] if r else "不在 REPOS"))
    r = getr("FoundationAgents/MetaGPT")
    ok = r is not None and any(a == "geekan/MetaGPT" for a in r.aliases)
    check("3 FoundationAgents/MetaGPT aliases 含 geekan/MetaGPT", ok,
          "" if ok else "实际：%s" % (r.aliases if r else "不在 REPOS"))

    # 盘上图谱兜底（返修 1）：S2/S3 列说 TODO/NO 但盘上有 knowledge-graph.json → graph=kg
    r = getr("langchain-ai/langchain")
    ok = r is not None and r.graph == "kg"
    check("5 langchain-ai/langchain graph=kg", ok,
          "" if ok else "实际：graph=%s" % (r.graph if r else "不在 REPOS"))
    r = getr("firecrawl/firecrawl")
    ok = r is not None and r.graph == "kg"
    check("5 firecrawl/firecrawl graph=kg", ok,
          "" if ok else "实际：graph=%s" % (r.graph if r else "不在 REPOS"))
    # EXTRA_ROOTS 兜底（返修 2）：卡片覆盖仓 local_path 非空且 clone_kind≠none
    r = getr("humanfia/qda")
    ok = r is not None and r.local_path and r.clone_kind != "none"
    check("5 humanfia/qda local_path 非空且 clone_kind≠none", ok,
          "" if ok else "实际：local_path=%s clone_kind=%s" % (
              (r.local_path, r.clone_kind) if r else ("不在 REPOS", "-")))
    # 改名别名合入后缺口①应归零（返修前提）
    g1 = [r for r in rows2 if (stars_int(r.stars) or 0) >= 10000 and r.depth == "D"]
    check("5 缺口① stars≥10000 且 depth=D 计数=0", not g1,
          "剩余 %d 行：%s" % (len(g1), "; ".join(
              "%s★%s" % (r.display, r.stars) for r in sorted(
                  g1, key=lambda x: (-(stars_int(x.stars) or 0), x.display.lower()))[:10])))
    # GROUP_ORG 优先于 `_`-拆分：错 org 行应消失、正确行应存在
    check("5 无 Awesome/MLLMs_Reasoning 且有 OpenDCAI/Awesome_MLLMs_Reasoning",
          "awesome/mllms_reasoning" not in by_key and getr("OpenDCAI/Awesome_MLLMs_Reasoning") is not None,
          "by_key 现状：awesome/mllms_reasoning=%s，opendcai/awesome_mllms_reasoning=%s" % (
              by_key.get("awesome/mllms_reasoning"), by_key.get("opendcai/awesome_mllms_reasoning")))
    # browser-use 集群根兜底（返修 3-1）：workflow-use 盘上有图谱
    r = getr("browser-use/workflow-use")
    ok = r is not None and r.graph == "kg" and r.kg_path
    check("5 browser-use/workflow-use graph=kg 且 kg_path 非空", ok,
          "" if ok else "实际：graph=%s kg_path=%s" % (
              (r.graph, r.kg_path) if r else ("不在 REPOS", "-")))
    # data1 根兜底（返修 4）：WeKnora 图谱在 /usr-data/data1/WeKnora 那份克隆里
    # （约 25MB，超 6MB 解析上限，kg_nodes/kg_edges 留空是预期，不判数字）
    r = getr("Tencent/WeKnora")
    ok = (r is not None and r.graph == "DONE" and r.kg_path
          and r.kg_path.startswith("/usr-data/data1/WeKnora"))
    check("5 Tencent/WeKnora graph=DONE 且 kg_path 指向 data1 克隆", ok,
          "" if ok else "实际：graph=%s kg_path=%s" % (
              (r.graph, r.kg_path) if r else ("不在 REPOS", "-")))
    # 前缀等值匹配修复（返修 5-1）：单仓成组的 AAIF 全链仓应入表
    for s in ("agentgateway/agentgateway", "theagentrouter/agent-router"):
        r = getr(s)
        ok = (r is not None and r.scope == "core" and "w4ai" in r.sources)
        check("5 %s 在 REPOS 且 core 且 sources 含 w4ai" % s, ok,
              "" if ok else "实际：scope=%s sources=%s" % (
                  (r.scope, "+".join(r.sources)) if r else "不在 REPOS"))
    # K7 种子（返修 5-2）：每个 slug 都在且带 seedx 源
    miss7 = []
    for row in d2["K7"]:
        rr = getr(row["slug"])
        if rr is None or "seedx" not in (rr.sources or []):
            miss7.append(row["slug"])
    check("5 K7 %d 个 slug 全在 REPOS 且 sources 含 seedx" % len(d2["K7"]), not miss7,
          ("缺：%s" % miss7) if miss7 else "")
    r = getr("modelcontextprotocol/modelcontextprotocol")
    ok = r is not None and r.depth == "B" and r.kg_path
    check("5 modelcontextprotocol/modelcontextprotocol depth=B 且 kg_path 非空", ok,
          "" if ok else "实际：depth=%s kg_path=%s" % (
              (r.depth, r.kg_path) if r else ("不在 REPOS", "-")))
    r = getr("verl-project/uni-agent")
    ok = r is not None and r.topic18 == "agent-rl-training"
    check("5 verl-project/uni-agent topic18=agent-rl-training（种子覆盖非回填）", ok,
          "" if ok else "实际：topic18=%s" % (r.topic18 if r else "不在 REPOS"))
    # R7 属主校验：仓名撞车的 name 根候选不得再被认领
    r = getr("openai/skills")
    ok = r is not None and r.graph != "kg" and r.kg_path == ""
    check("5 openai/skills 不再误认 ai-trending/skills（graph≠kg 且 kg_path 空）", ok,
          "" if ok else "实际：graph=%s kg_path=%s" % (
              (r.graph, r.kg_path) if r else ("不在 REPOS", "-")))
    r = getr("mattpocock/skills")
    ok = (r is not None and r.kg_path
          and os.path.realpath(r.kg_path) == os.path.realpath("/usr-data/data2/repos/ai-trending/skills"))
    check("5 mattpocock/skills kg_path 指向 ai-trending/skills 克隆", ok,
          "" if ok else "实际：kg_path=%s" % (r.kg_path if r else "不在 REPOS"))
    r = getr("ZJU-REAL/EasySteer")
    ok = r is not None and "card-p4b-zju-gui-agent-rl" in r.covers
    check("5 ZJU-REAL/EasySteer 在表且 deep_units 含 p4b 卡", ok,
          "" if ok else "实际：depth=%s covers=%s" % (
              (r.depth, "+".join(r.covers)) if r else ("不在 REPOS", "-")))

    ut = {ln.split("\t")[0]: ln.split("\t")
          for ln in out2["UNITS.tsv"].decode("utf-8").split("\n")[1:] if ln}
    check("4 K3 %d 行全进 UNITS" % len(d2["K3"]),
          len(d2["K3"]) >= 95 and all(c[0] in ut for c in d2["K3"]),
          "K3 行数=%d" % len(d2["K3"]))
    miss_path = [c[3] for c in d2["K3"] if not os.path.exists(resolve_prefixed(c[3]))]
    check("4 K3 path 全存在", not miss_path, ("缺：%s" % miss_path[:3]) if miss_path else "")
    check("4 K1 41 行全进 UNITS", len(d2["K1"]) == 41 and all(row["id"] in ut for row in d2["K1"]),
          "K1 行数=%d" % len(d2["K1"]))

    n_fail = sum(1 for ok in results if not ok)
    print("== selftest 结束：%d PASS / %d FAIL ==" % (len(results) - n_fail, n_fail), flush=True)
    return 1 if n_fail else 0


# ===================== R6：--check-topics（主题分册机检） =====================
# 规格源：tools/TASKBOOK-check-topics.md；文件名清单源：tools/TASKBOOK-topics.md §3；
# 短名白名单源：tools/TASKBOOK-topics.md §4。只读 topics/T*.md、REPOS.tsv、UNITS.tsv、
# W4AI-UNITS.tsv 与被引用源件（只数行数），只写 topics/_INDEX.tsv。

TOPICS_DIR = os.path.join(SURVEY_ROOT, "topics")
TOPIC_INDEX = os.path.join(TOPICS_DIR, "_INDEX.tsv")

TOPIC_FILES = [
    ("T01", "T01-coding-agent-harness.md"),
    ("T02", "T02-frameworks-orchestration.md"),
    ("T03", "T03-context-engineering.md"),
    ("T04", "T04-tools-mcp-a2a.md"),
    ("T05", "T05-memory-state.md"),
    ("T06", "T06-multi-agent.md"),
    ("T07", "T07-planning-selfevolution.md"),
    ("T08", "T08-skills-prompting.md"),
    ("T09", "T09-browser-computer-use.md"),
    ("T10", "T10-rag-retrieval.md"),
    ("T11", "T11-deep-research-vertical.md"),
    ("T12", "T12-eval-observability-security.md"),
    ("T13", "T13-agent-rl-training.md"),
    ("T14", "T14-runtime-sandbox-workflow.md"),
    ("T15", "T15-local-practice-fleet.md"),
]

# §3 解析顺序：1 绝对路径 → 2..7 任务书根 → 7b 带前缀变体（aiplus/…、repos/…、work4ai/…）
# → 7c W4AI 单元最长前缀匹配 → 8 短名白名单（唯一命中＝解析到，多＝歧义，零＝未解析）。
ANCHOR_BASES = [
    BOOKS_ROOT,                 # 2 agentic-books（AGENT-METHODOLOGY.md、_kb/…、audits/…）
    SURVEY_ROOT + "/",          # 3 agent-survey（REPOS.tsv、LAYERS.md、STATS.md、UNITS.tsv）
    ARS_ROOT,                   # 4 agent-repos（SYNTHESIS/…）
    W4AI_ROOT,                  # 5 work4ai（讲透宇宙/…、透视GitHub-*.md）
    "/usr-data/data2/repos/",   # 6 repos（deepseek-ai/distilled/METHODOLOGY.md）
    "/usr-data/data2/aiplus/",  # 7 aiplus（agent/README.md、harness/PROGRESS.md、impersonator/…）
    "/usr-data/data2/",         # 7b 「aiplus/…」「repos/…」带前缀写法
    "/data/usershare/ai/",      # 7b 「work4ai/…」带前缀写法
]

_SHORT_W4AI = {
    "00-开场白.md": W4AI_ROOT + "讲透宇宙/01-学/讲透Agent/讲透Context/00-开场白.md",
    "Agent工具设计-五类六原则-深读卡.md":
        W4AI_ROOT + "讲透宇宙/01-学/讲透Agent/Agent工具设计-五类六原则-深读卡.md",
    "自进化2.0-整体叠加.md": W4AI_ROOT + "讲透宇宙/01-学/讲透Agent/自进化2.0-整体叠加.md",
    "持续进化全景综合-2026-08.md": W4AI_ROOT + "讲透宇宙/01-学/讲透Agent/持续进化全景综合-2026-08.md",
    "多Agent协作全景综合-2026-08.md": W4AI_ROOT + "讲透宇宙/01-学/讲透Agent/多Agent协作全景综合-2026-08.md",
}
SHORT_NAME_WHITELIST = {
    "CAPABILITY-INDEX.md": [P_K6],
    "REPORT.md": [ARS_ROOT + "SYNTHESIS/REPORT.md"],
    "REPRESENTATIVE.md": [ARS_ROOT + "SYNTHESIS/REPRESENTATIVE.md"],
    "BLINDSPOTS.md": [ARS_ROOT + "SYNTHESIS/BLINDSPOTS.md"],
    "METHODOLOGY.md": ["/usr-data/data2/repos/deepseek-ai/distilled/METHODOLOGY.md"],
    "AGENT-METHODOLOGY.md": [BOOKS_ROOT + "AGENT-METHODOLOGY.md"],
    "FEEDBACK.md": [BOOKS_ROOT + "FEEDBACK.md"],
    "FEEDBACK-PROMOTE.md": [BOOKS_ROOT + "FEEDBACK-PROMOTE.md"],
    "SKILL.md": ["/home/lwz/.claude/skills/harness-engineering/SKILL.md",
                 "/home/lwz/.claude/skills/agent-methodology/SKILL.md"],
    # README.md 多命中＝歧义（WARN 列候选数），照 §4 白名单展开
    "README.md": [
        W4AI_ROOT + "讲透宇宙/05-侦/讲透AAIF/README.md",
        W4AI_ROOT + "讲透宇宙/05-侦/讲透browser-use/README.md",
        W4AI_ROOT + "讲透宇宙/05-侦/讲透HKUDS/README.md",
        W4AI_ROOT + "讲透宇宙/05-侦/讲透ai-trending/README.md",
        W4AI_ROOT + "讲透宇宙/05-侦/讲透prompt/README.md",
        W4AI_ROOT + "讲透宇宙/02-透/讲透DeepSeek-Harness/README.md",
        W4AI_ROOT + "讲透宇宙/02-透/讲透goose/README.md",
        W4AI_ROOT + "讲透宇宙/02-透/讲透A2A/README.md",
        W4AI_ROOT + "讲透宇宙/02-透/讲透WeKnora/README.md",
        W4AI_ROOT + "讲透宇宙/02-透/讲透modelcontextprotocol/README.md",
        W4AI_ROOT + "讲透宇宙/01-学/讲透Agent/README.md",
        W4AI_ROOT + "讲透宇宙/01-学/讲透Agent/讲透Skills/README.md",
        W4AI_ROOT + "讲透宇宙/01-学/讲透Agent/讲透记忆/README.md",
        W4AI_ROOT + "讲透宇宙/01-学/讲透Agent/讲透RAG/README.md",
        W4AI_ROOT + "讲透宇宙/01-学/讲透Agent/讲透DeepResearch/README.md",
        W4AI_ROOT + "讲透宇宙/01-学/讲透Agent/AgentRL生态深读/README.md",
        W4AI_ROOT + "讲透宇宙/01-学/讲透Agent/讲透多Agent协作/README.md",
        W4AI_ROOT + "讲透宇宙/01-学/讲透Loop/README.md",
        W4AI_ROOT + "讲透宇宙/01-学/讲透Prompt/README.md",
        W4AI_ROOT + "讲透宇宙/01-学/讲透Agent/讲透Context/README.md",
        W4AI_ROOT + "讲透宇宙/01-学/讲透ClaudeCode-REA/README.md",
        W4AI_ROOT + "讲透minimind-panorama/README.md",
        W4AI_ROOT + "讲透Liquid4All/README.md",
        W4AI_ROOT + "讲透mapping-networks/README.md",
        W4AI_ROOT + "讲透mem-bench/README.md",
        W4AI_ROOT + "讲透SWE-agent/README.md",
        "/usr-data/data2/aiplus/agent/README.md",
        "/usr-data/data2/aiplus/impersonator/README.md",
    ],
}
for _k, _v in _SHORT_W4AI.items():
    SHORT_NAME_WHITELIST.setdefault(_k, [_v])

# 行号／节名标记。负向断言挡掉「L6RAG检索」「L2编码Agent」这类层代号（数字后紧跟字母/汉字）。
RE_LMARK = re.compile(r"L(\d+)(?:\s*[-–~]\s*L?(\d+))?(?![0-9A-Za-z一-鿿])")
RE_SECT = re.compile(r"§([^\s`、，,)）。]+)")
RE_BTSPAN = re.compile(r"`([^`]+)`")

# 7b2：§4 白名单里的「省前缀相对路径」（这些组目录本身不是 W4AI 单元、也无子单元，
# §3 第 5 步「相对 work4ai 根」对它们不成立——实际在 讲透宇宙/0N-区/ 下）
REL_PATH_WHITELIST = {
    "讲透AAIF/README.md": W4AI_ROOT + "讲透宇宙/05-侦/讲透AAIF/README.md",
    "讲透prompt/README.md": W4AI_ROOT + "讲透宇宙/05-侦/讲透prompt/README.md",
    "讲透记忆/README.md": W4AI_ROOT + "讲透宇宙/01-学/讲透Agent/讲透记忆/README.md",
    "讲透多Agent协作/README.md": W4AI_ROOT + "讲透宇宙/01-学/讲透Agent/讲透多Agent协作/README.md",
    "讲透Skills/README.md": W4AI_ROOT + "讲透宇宙/01-学/讲透Agent/讲透Skills/README.md",
    "讲透Context/README.md": W4AI_ROOT + "讲透宇宙/01-学/讲透Agent/讲透Context/README.md",
    "AgentRL生态深读/README.md": W4AI_ROOT + "讲透宇宙/01-学/讲透Agent/AgentRL生态深读/README.md",
    "讲透Loop/03-验证的阶梯.md": W4AI_ROOT + "讲透宇宙/01-学/讲透Loop/03-验证的阶梯.md",
}

_MANUAL_BOOK = "Agent知识总汇手册.md"


def _read_lines(path):
    with open(path, "rb") as f:
        return f.read().decode("utf-8", errors="replace").split("\n")


class TopicChecker(object):
    def __init__(self, bases=None, extra_roots=None):
        # bases：八步解析的根顺序（None＝默认 ANCHOR_BASES；--check-repo-pages 传 W4AI 根优先）
        # extra_roots：页面级根（repo-pages 清单的深资产／DeepWiki 目录，绝对路径），
        # 短名路径（onboarding/ONBOARDING.md、README.md）相对它们解析；逐页更换。
        self.bases = list(ANCHOR_BASES) if bases is None else list(bases)
        self.extra_roots = list(extra_roots) if extra_roots else []
        self.line_cache = {}
        self.resolve_cache = {}
        self.w4ai_units = []
        wu = os.path.join(OUT_DIR, "W4AI-UNITS.tsv")
        if os.path.exists(wu):
            with open(wu, "r", encoding="utf-8") as f:
                next(f, None)
                for ln in f:
                    ln = ln.rstrip("\n")
                    if ln:
                        self.w4ai_units.append(ln.split("\t")[0])
        # 单元目录 + 各单元的父目录（组目录本身常不是单元，但组 README 挂在它下面）
        roots = set(self.w4ai_units)
        for u in self.w4ai_units:
            if "/" in u:
                roots.add(u.rsplit("/", 1)[0])
        self.lookup_roots = sorted(roots)

    # ---- 路径解析（§3 八步）----
    def resolve(self, path):
        key = ("\x00".join(self.extra_roots), path)   # 键含页面级根，防短名跨页串味
        if key in self.resolve_cache:
            return self.resolve_cache[key]
        res = self._resolve(path)
        self.resolve_cache[key] = res
        return res

    def _resolve(self, path):
        p = path.strip().strip("（））。,，、；;：:")
        if p.startswith("~"):
            p = os.path.expanduser(p)
        if os.path.isabs(p):
            return ("OK", [p]) if os.path.exists(p) else ("UNRESOLVED", [])
        for r in self.extra_roots:                    # 7d：页面级根（短名相对深资产目录）
            cand = os.path.join(r, p)
            if os.path.exists(cand):
                return ("OK", [cand])
        for base in self.bases:
            if os.path.exists(base + p):
                return ("OK", [base + p])
        # 7b2：省前缀相对路径白名单（§4 列出但不在 work4ai 根下的组 README／深读卡）
        if p in REL_PATH_WHITELIST and os.path.exists(REL_PATH_WHITELIST[p]):
            return ("OK", [REL_PATH_WHITELIST[p]])
        # 7c：与 W4AI 单元目录（及其父目录）做最长前缀匹配（讲透AAIF/README.md 这类省前缀写法）
        segs = p.split("/")
        for k in range(len(segs), 0, -1):
            pref = "/".join(segs[:k])
            rest = "/".join(segs[k:])
            for u in self.lookup_roots:
                if u.endswith("/" + pref) or u == pref:
                    cand = os.path.join(W4AI_ROOT, u, rest)
                    if os.path.exists(cand):
                        return ("OK", [cand])
        # 8：短名白名单
        base = os.path.basename(p)
        if base in SHORT_NAME_WHITELIST:
            hits = [c for c in SHORT_NAME_WHITELIST[base] if os.path.exists(c)]
            if len(hits) == 1:
                return ("OK", [hits[0]])
            if len(hits) > 1:
                return ("AMBIG", hits)
        return ("UNRESOLVED", [])

    def nlines(self, fullpath):
        if fullpath not in self.line_cache:
            try:
                self.line_cache[fullpath] = len(_read_lines(fullpath))
            except OSError:
                self.line_cache[fullpath] = -1
        return self.line_cache[fullpath]


def _snippet(text, limit=80):
    text = text.replace("\t", " ").strip()
    return text if len(text) <= limit else text[:limit] + "…"


def _scan_anchors(lines, ck, fl, wn, bare=False):
    """锚扫描（--check-topics 与 --check-repo-pages 共用）：反引号路径候选 +
    L 行号／§ 节名标记，标记挂同行更靠前的候选；反引号外无同行候选视为行文
    （层代号）。返回 (路径行锚数, digest 锚数)；问题经 fl/wn 回调上报。"""
    n_path_anchor = n_digest_anchor = 0
    last_path = ""
    warned_paths = set()
    for line in lines:
        cands = []
        for m in RE_BTSPAN.finditer(line):
            toks = m.group(1).split()
            if not toks:
                continue
            t0 = toks[0].strip("（））。,，、；;：:")
            if ("/" in t0 or t0.endswith((".md", ".tsv"))) and not RE_LMARK.match(t0):
                cands.append((m.start(1), t0))
        bt0_ranges = [(m.start(), m.end()) for m in RE_BTSPAN.finditer(line)]
        if bare:
            # 仓一页实际行文：`（onboarding/ONBOARDING.md L36）`——路径在圆括号里、
            # 不进反引号。只从全角圆括号内取 token（词法见 _rp_pathlike），括号外
            # 的统计斜杠（4646n/8293e/16）与章节计数（Overview/2）不会混进来。
            for mp in RE_PAREN.finditer(line):
                content = mp.group(0)[1:-1]
                off = mp.start() + 1
                # 、；; 也是分隔符：`（README.md L10；onboarding/ONBOARDING.md L88）`
                # 里分号后的路径是独立 token，否则行号错挂前一个文件。
                for m2 in re.finditer(r"[^\s、；;]+", content):
                    t0 = m2.group(0).strip(_RP_PUNCT)
                    if _rp_pathlike(t0):
                        cands.append((off + m2.start(), t0))
        markers = []
        bt_ranges = bt0_ranges
        for m in RE_LMARK.finditer(line):
            markers.append((m.start(), "L", (int(m.group(1)), int(m.group(2) or m.group(1)))))
        for m in RE_SECT.finditer(line):
            markers.append((m.start(), "S", m.group(1)))
        if not markers:
            continue
        for pos, kind, payload in markers:
            cand = None
            for cpos, cpath in cands:
                if cpos <= pos:
                    cand = cpath
            in_bt = any(a <= pos < b for a, b in bt_ranges)
            # 反引号外的标记只在同行有更靠前的路径候选时才算锚（「（L84-L89）」紧跟
            # `UNITS.tsv` 的写法）；否则视为行文（如「L0 素材层→L1 主文档」层代号），
            # 不回退 last_path——回退会把层代号错挂到上一篇源件上。
            if cand is None and not in_bt:
                continue
            path = cand if cand is not None else last_path
            if not path:
                continue
            if cand is not None:
                last_path = cand
            status, hit = ck.resolve(path)  # hit 恒为 list（OK 时恰 1 个全路径）
            if status != "OK":
                if path not in warned_paths:
                    warned_paths.add(path)
                    if status == "AMBIG":
                        wn("路径歧义", path, "白名单唯一命中（%d 候选：%s）"
                           % (len(hit), "、".join(os.path.basename(os.path.dirname(h)) for h in hit[:5])))
                    else:
                        wn("路径未解析", path, "八步解析命中一个真文件")
                continue
            full = hit[0]
            n_digest = "_kb/digest/" in full
            if n_digest:
                n_digest_anchor += 1
            else:
                n_path_anchor += 1
            if kind == "L":
                a, b = payload
                if os.path.basename(full) == _MANUAL_BOOK:
                    wn("手册当锚", "%s L%d" % (path, a), "手册只定位不当锚（挂到它指向的源件）")
                n = ck.nlines(full)
                if n < 0:
                    continue
                if a < 1 or b < a or b > n:
                    fl("行号超界", "%s L%d-%d" % (path, a, b), "1 ≤ a ≤ b ≤ 文件 %d 行" % n)
            else:
                sect = payload
                try:
                    hlines = [ln for ln in _read_lines(full) if ln.startswith("#")]
                except OSError:
                    continue
                if not any(sect in ln for ln in hlines):
                    wn("节名未命中", "%s §%s" % (path, sect), "该文件标题行含此节名")
    return n_path_anchor, n_digest_anchor



def check_topics():
    print("== check-topics：主题分册机检 ==", flush=True)
    # REPOS/UNITS 现值（本脚本的产物，读盘上件）
    repos_by_slug = {}
    with open(os.path.join(OUT_DIR, "REPOS.tsv"), "r", encoding="utf-8") as f:
        next(f, None)
        for ln in f:
            c = ln.rstrip("\n").split("\t")
            if len(c) >= 25:
                repos_by_slug[c[0]] = (c[3], c[20])  # stars, depth
    ci_map = {}
    for s in repos_by_slug:
        ci_map.setdefault(s.lower(), []).append(s)
    selfbuilt = []
    with open(os.path.join(OUT_DIR, "UNITS.tsv"), "r", encoding="utf-8") as f:
        next(f, None)
        for ln in f:
            c = ln.rstrip("\n").split("\t")
            if len(c) >= 3 and c[1] == "selfbuilt":
                selfbuilt.append((c[0], c[2]))

    ck = TopicChecker()
    index_rows = []
    n_missing = 0

    for tid, fname in TOPIC_FILES:
        fpath = os.path.join(TOPICS_DIR, fname)
        if not os.path.exists(fpath):
            print("MISSING: %s" % fname, flush=True)
            n_missing += 1
            continue
        raw = open(fpath, "rb").read()
        text = raw.decode("utf-8", errors="replace")
        lines = text.split("\n")
        nbytes = len(raw)
        fails, warns = [], []

        def fl(category, snippet, expect):
            fails.append("%s  %s  期望：%s" % (category, _snippet(snippet), expect))

        def wn(category, snippet, expect):
            warns.append("%s  %s  期望：%s" % (category, _snippet(snippet), expect))

        # -- 结构：五个二级标题按序各一次（T15 的「关键自建单元」是任务书特例）--
        h2s = [ln.rstrip() for ln in lines if ln.startswith("## ")]
        want = ["## 1 · 我们已经知道什么", "## 2 ·", "## 3 · 按需求去哪读",
                "## 4 · 未决与盲区", "## 5 · 口径"]
        ok2 = (tid == "T15" and len(h2s) >= 2
               and h2s[1].startswith("## 2 · 关键自建单元（"))
        if not (len(h2s) == 5 and h2s[0] == want[0] and (h2s[1].startswith("## 2 · 关键仓（") or ok2)
                and h2s[2] == want[2] and h2s[3] == want[3] and h2s[4] == want[4]):
            fl("结构", "；".join(h2s) or "（无二级标题）", "五个二级标题按序各一次（T15 允许「关键自建单元」）")

        # -- 篇幅 / 禁词 / 错字 --
        if not (6000 <= nbytes <= 12500):
            wn("篇幅", "%dB" % nbytes, "6000–12500B")
        for word in ("待补", "TODO", "FIXME"):
            n = text.count(word)
            if n:
                fl("禁词", "%s ×%d" % (word, n), "0 次")
        n_ju = text.count("桔")
        if n_ju:
            fl("错字", "「桔」×%d" % n_ju, "0 次")

        # -- 第 2 节仓表 --
        sec2_start, sec2_end = 0, len(lines)
        sec2_found = False
        for i, ln in enumerate(lines):
            if ln.startswith("## 2 ·"):
                sec2_start = i
                sec2_found = True
            elif sec2_found and ln.startswith("## "):
                sec2_end = i
                break
        trows = [ln for ln in lines[sec2_start:sec2_end]
                 if ln.startswith("|") and not re.match(r"^\|[\s\-|:—]+$", ln)]
        data_rows = trows[1:] if trows else []  # 首行是表头
        if tid != "T15":
            for tr in data_rows:
                cols = [c.strip() for c in tr.strip().strip("|").split("|")]
                if len(cols) < 5:
                    fl("仓表", tr, "5 列（仓｜★｜深度｜定位｜去哪读）")
                    continue
                slug = cols[0].strip("`").strip()
                tstars, tdepth = cols[1], cols[2]
                if slug in repos_by_slug:
                    rstars, rdepth = repos_by_slug[slug]
                else:
                    hits = ci_map.get(slug.lower(), [])
                    if hits:
                        wn("仓表", "%s（大小写不一致，命中 %s）" % (slug, hits[0]),
                           "REPOS.tsv 第 1 列精确 slug")
                        rstars, rdepth = repos_by_slug[hits[0]]
                    else:
                        fl("仓表", slug, "在 REPOS.tsv 第 1 列（精确匹配）")
                        continue
                if tstars in ("", "—"):
                    if rstars != "":
                        fl("仓表★", "%s ★=%s" % (slug, tstars or "—"), "REPOS stars=%r" % rstars)
                elif tstars != rstars:
                    fl("仓表★", "%s 表里 %s → REPOS %s" % (slug, tstars, rstars), "两处一致")
                if tdepth != rdepth:
                    fl("仓表深度", "%s 表里 %s → REPOS %s" % (slug, tdepth, rdepth), "两处一致")
            if not (8 <= len(data_rows) <= 20):
                wn("仓表行数", "%d 行" % len(data_rows), "8–20 行")
        else:
            for tr in data_rows:
                cols = [c.strip() for c in tr.strip().strip("|").split("|")]
                if not cols or not cols[0]:
                    continue
                sid = cols[0].strip("`").strip()
                if not any(sid == u[0] or sid in u[1] for u in selfbuilt):
                    wn("T15单元", sid, "对上 UNITS.tsv kind=selfbuilt 的 id 或标题")
            # T15 表固定 7 行（UNITS selfbuilt 现算），不套 8–20 仓表行数规则

        # -- 锚检查（共享扫描器 _scan_anchors）--
        n_path_anchor, n_digest_anchor = _scan_anchors(lines, ck, fl, wn)

        n_anchor = n_path_anchor + n_digest_anchor
        print("%s  %dB  %d 行  锚 %d（路径行锚 %d／digest 锚 %d）  表 %d 行  FAIL %d  WARN %d"
              % (tid, nbytes, len(lines), n_anchor, n_path_anchor, n_digest_anchor,
                 len(data_rows), len(fails), len(warns)), flush=True)
        for msg in fails:
            print("  FAIL %s  %s" % (tid, msg), flush=True)
        for msg in warns:
            print("  WARN %s  %s" % (tid, msg), flush=True)

        h1 = next((ln for ln in lines if ln.startswith("# ")), "")
        title = h1[2:].strip() if h1 else ""
        if "·" in title:
            title = title.split("·", 1)[1]
        title = title.replace("（agent 知识分册）", "").strip()
        index_rows.append([tid, fname, title, str(len(lines)), str(nbytes),
                           str(n_anchor), str(len(data_rows)), str(len(fails)), str(len(warns))])

    # -- 幂等写 topics/_INDEX.tsv --
    with open(TOPIC_INDEX, "w", encoding="utf-8") as f:
        f.write("id\tfile\ttitle\tlines\tbytes\tanchors\ttable_rows\tfail\twarn\n")
        for r in index_rows:
            f.write("\t".join(r) + "\n")

    n_fail = sum(int(r[7]) for r in index_rows)
    n_warn = sum(int(r[8]) for r in index_rows)
    verdict = "PASS" if n_fail == 0 else "FAIL"
    print("TOPICS CHECK result=%s FAIL=%d WARN=%d files=%d missing=%d"
          % (verdict, n_fail, n_warn, len(index_rows), n_missing), flush=True)
    return 0 if n_fail == 0 else 1


# ============== --check-repo-pages（仓一页机检；TASKBOOK-check-repo-pages.md） ==============

REPO_PAGES_DIR = os.path.join(SURVEY_ROOT, "repo-pages")
REPO_PAGES_INDEX = os.path.join(REPO_PAGES_DIR, "_INDEX.tsv")
REPO_PAGES_LIST = os.path.join(SURVEY_ROOT, "seed", "repo-pages-list.tsv")

RP_H2S = ["## 1 · 为什么值得看", "## 2 · 关键机制", "## 3 · 已知问题与边界",
          "## 4 · 去哪读", "## 5 · 口径"]

RE_INTRO_GRAPH = re.compile(r"^图谱\s+(\S+)\s+节点／(\S+)\s+边$")
RE_INTRO_PAGES = re.compile(r"^知识层\s+(\S+)\s+页$")


def _load_repo_pages_list():
    """清单：竖线分隔 `slug | 批 | 深资产目录 | DeepWiki 目录 | 备注`（两头空格，跳 # 注释）。
    返回 (slug, 批, [页面级根目录…]（第 3/4 列 `;` 拆分，已拼 W4AI_ROOT）)。"""
    items = []
    with open(REPO_PAGES_LIST, "r", encoding="utf-8") as f:
        for ln in f:
            ln = ln.strip()
            if not ln or ln.startswith("#"):
                continue
            parts = [p.strip() for p in ln.split("|")]
            if len(parts) < 2 or not parts[0] or not parts[1]:
                continue
            roots = []
            for col in parts[2:4]:
                for d in col.split(";"):
                    d = d.strip()
                    if d and not d.startswith("（"):
                        roots.append(os.path.join(W4AI_ROOT, d))
            items.append((parts[0], parts[1], roots))
    return items


def RE_BTSPAN_SPANS(ln):
    return [(m.start(), m.end()) for m in RE_BTSPAN.finditer(ln)]


RE_PAREN = re.compile(r"（[^（）]*）")
_RP_PUNCT = "（））。,，、；;：（）「」\"'`"


def _rp_pathlike(t0):
    """仓一页裸路径词法：含 / 或 .md/.tsv/.json 结尾；拒枚举分隔符、纯数字段、
    a9/b6 型短字母数字枚举、花括号清单块、行号标记本身。"""
    if not t0 or "{" in t0 or "}" in t0:
        return False
    if any(ch in t0 for ch in "，、；（）「」*+=<>"):
        return False
    if not ("/" in t0 or t0.endswith((".md", ".tsv", ".json"))):
        return False
    if RE_LMARK.match(t0):
        return False
    segs = t0.split("/")
    if any(s == "" or s.isdigit() for s in segs):
        return False
    if len(segs) >= 2 and all(re.match(r"^[A-Za-z]\d{1,3}$", s) for s in segs):
        return False
    # 纯 ASCII 词组枚举（vi/expect、claude/codex/gemini、tracker/versioning/…）
    if len(segs) >= 2 and all(re.match(r"^[A-Za-z_]+$", s) for s in segs):
        return False
    # 纯 CJK 短语（记忆/执行环境、回合循环/路由——§4 表首列的「你要…」词）
    if 2 <= len(segs) <= 3 and all(re.match(r"^[\u4e00-\u9fff]+$", s) for s in segs):
        return False
    return True


def _sec_range(lines, prefix):
    """返回 (起, 止, 找到)：从 `prefix` 标题行到下一个二级标题。"""
    start, end, found = 0, len(lines), False
    for i, ln in enumerate(lines):
        if ln.startswith(prefix):
            start, found = i, True
        elif found and ln.startswith("## "):
            end = i
            break
    return start, end, found


def _sec_items(lines, prefix):
    """该节里以 `- **` 开头的条数。"""
    a, b, _f = _sec_range(lines, prefix)
    return sum(1 for ln in lines[a:b] if ln.startswith("- **"))


def _rp_val(seg, prefix):
    return seg[len(prefix):].strip() if seg.startswith(prefix) else None


def check_repo_pages(expect_all=False):
    print("== check-repo-pages：仓一页机检 ==", flush=True)
    # REPOS 现值（本脚本产物，读盘上件）：全列留用，比对取 第4/21/18/19/14/12 列
    repos_rows = {}
    with open(os.path.join(OUT_DIR, "REPOS.tsv"), "r", encoding="utf-8") as f:
        next(f, None)
        for ln in f:
            c = ln.rstrip("\n").split("\t")
            if len(c) >= 25:
                repos_rows[c[0]] = c
    # §3 页面路径相对 /data/usershare/ai/work4ai/ 写 → W4AI 根优先，其余根兜底
    ck = TopicChecker(bases=[W4AI_ROOT] + list(ANCHOR_BASES))
    items = _load_repo_pages_list()
    index_rows = []
    n_missing = 0
    missing_fail = 0

    for slug, batch, page_roots in items:
        fname = slug.replace("/", "__") + ".md"
        fpath = os.path.join(REPO_PAGES_DIR, fname)
        if not os.path.exists(fpath):
            print("MISSING: %s（批 %s）" % (slug, batch), flush=True)
            n_missing += 1
            if expect_all:
                missing_fail += 1
            continue
        raw = open(fpath, "rb").read()
        text = raw.decode("utf-8", errors="replace")
        lines = text.split("\n")
        nbytes = len(raw)
        fails, warns = [], []

        def fl(category, snippet, expect):
            fails.append("%s  %s  期望：%s" % (category, _snippet(snippet), expect))

        def wn(category, snippet, expect):
            warns.append("%s  %s  期望：%s" % (category, _snippet(snippet), expect))

        # -- 结构：五个二级标题按序各一次 --
        h2s = [ln.rstrip() for ln in lines if ln.startswith("## ")]
        if h2s != RP_H2S:
            fl("结构", "；".join(h2s) or "（无二级标题）", "／".join(RP_H2S))

        # -- 标题：`# <slug 原样大小写>（仓一页）` --
        h1 = next((ln.rstrip() for ln in lines if ln.startswith("# ")), "")
        want_h1 = "# %s（仓一页）" % slug
        if h1 != want_h1:
            fl("标题", h1 or "（无一级标题）", want_h1)

        # -- 引言块（第 3 行）：五段事实与 REPOS.tsv 逐字比对（空写 —）--
        line3 = lines[2].rstrip() if len(lines) > 2 else ""
        row = repos_rows.get(slug)
        if row is None:
            wn("仓不在表", slug, "REPOS.tsv 第 1 列有此 slug（引言块比对跳过）")
        def _dash(v):
            return v if v else "—"
        if not line3.startswith("> ★"):
            fl("引言块", line3 or "（第 3 行缺失）",
               "> ★ x · 深度 d · 图谱 n 节点／e 边 · 知识层 p 页 · 克隆 k")
        elif row is not None:
            body = line3.split("★", 1)[1].strip()
            segs = [s.strip() for s in body.split(" · ")]
            d = _rp_val(segs[1], "深度 ") if len(segs) > 1 else None
            g = RE_INTRO_GRAPH.match(segs[2]) if len(segs) > 2 else None
            g3 = RE_INTRO_PAGES.match(segs[3]) if len(segs) > 3 else None
            p = g3.group(1) if g3 else None
            k = _rp_val(segs[4], "克隆") if len(segs) > 4 else None
            if len(segs) != 5 or d is None or g is None or p is None or k is None:
                fl("引言块格式", line3,
                   "以「 · 」分五段：★／深度 d／图谱 n 节点／e 边／知识层 p 页／克隆 k")
            else:
                if segs[0] != _dash(row[3]):
                    fl("引言块★", "%s → REPOS %s" % (segs[0], _dash(row[3])), "两处一致")
                if d != row[20]:
                    fl("引言块深度", "%s → REPOS %s" % (d, row[20]), "两处一致")
                if g.group(1) != _dash(row[17]) or g.group(2) != _dash(row[18]):
                    fl("引言块图谱", "%s 节点／%s 边 → REPOS %s／%s"
                       % (g.group(1), g.group(2), _dash(row[17]), _dash(row[18])), "两处一致")
                if p != _dash(row[13]):
                    fl("引言块知识层", "%s → REPOS %s" % (p, _dash(row[13])), "两处一致")
                if k != row[11]:
                    fl("引言块克隆", "%s → REPOS %s" % (k, row[11]), "两处一致")

        # -- 篇幅 / 禁词 / 错字 --
        if not (3000 <= nbytes <= 6800):
            wn("篇幅", "%dB" % nbytes, "3000–6800B")
        for word in ("待补", "TODO", "FIXME"):
            n = text.count(word)
            if n:
                fl("禁词", "%s ×%d" % (word, n), "0 次")
        if text.count("桔"):
            fl("错字", "「桔」×%d" % text.count("桔"), "0 次")

        # -- 条目数（第 1/2/3 节 `- **` 条；第 4 节表数据行）--
        for pref, lo, hi, lab in (("## 1 ·", 3, 6, "第1节条数"),
                                  ("## 2 ·", 4, 8, "第2节条数"),
                                  ("## 3 ·", 3, 6, "第3节条数")):
            cnt = _sec_items(lines, pref)
            if not (lo <= cnt <= hi):
                wn(lab, "%d 条" % cnt, "%d–%d 条" % (lo, hi))
        a4, b4, f4 = _sec_range(lines, "## 4 ·")
        trows = [ln for ln in lines[a4:b4]
                 if ln.startswith("| ") and not re.match(r"^\|[\s\-|:—]+$", ln)]
        n4 = max(len(trows) - 1, 0) if f4 else 0      # 首行是表头
        if not (4 <= n4 <= 8):
            wn("第4节行数", "%d 行" % n4, "4–8 行")

        # -- 路径行锚（共享扫描器；解析不到 WARN，行号超界 FAIL）--
        # 仓一页行文路径不进反引号 → bare=True；短名相对深资产目录 → 页面级根。
        ck.extra_roots = page_roots
        seen_unresolved = set()

        def wn_anchor(category, snippet, expect):
            if category in ("路径未解析", "路径歧义"):
                seen_unresolved.add(snippet.strip())
            wn(category, snippet, expect)

        n_path_anchor, n_digest_anchor = _scan_anchors(lines, ck, fl, wn_anchor, bare=True)
        n_anchor = n_path_anchor + n_digest_anchor

        # 无行号路径（`meta.json`、§4 表里的全路径）只查存在性：三个窄域——
        # §4 表格单元（支持「同目录 a.md、b.md」枚举续前缀）、反引号 span、
        # 内容恰为一个路径词的全角圆括号。
        bare_checked = []
        a4x, b4x, f4x = _sec_range(lines, "## 4 ·")
        if f4x:
            for ln in lines[a4x:b4x]:
                if not ln.startswith("|"):
                    continue
                cells = ln.strip().strip("|").split("|")
                for cell in cells[1:]:           # 首列是「你要…」，不取词
                    cell = re.sub(r"（[^（）]*）", "", cell).strip()
                    base_dir = ""
                    for tok in cell.split():
                        if tok == "同目录":
                            continue
                        for part in tok.split("、"):
                            part = part.strip(_RP_PUNCT)
                            cand_p = part
                            if base_dir and "/" not in part:
                                cand_p = base_dir + "/" + part
                            if _rp_pathlike(cand_p):
                                bare_checked.append(cand_p)
                                if "/" in cand_p:
                                    base_dir = cand_p.rsplit("/", 1)[0]
        for ln in lines:
            for m in RE_BTSPAN.finditer(ln):
                toks = m.group(1).split()
                if toks:
                    t0 = toks[0].strip(_RP_PUNCT)
                    if _rp_pathlike(t0):
                        bare_checked.append(t0)
            for mp in RE_PAREN.finditer(ln):
                content = mp.group(0)[1:-1].strip()
                if " " not in content:
                    t0 = content.strip(_RP_PUNCT)
                    if _rp_pathlike(t0):
                        bare_checked.append(t0)
        for t0 in sorted(set(bare_checked)):
            if t0 in seen_unresolved:
                continue
            if ck.resolve(t0)[0] != "OK":
                wn("路径未解析", t0, "八步解析命中一个真文件（无行号只查存在性）")

        # -- 源件清单：第 5 节列的路径至少 3 个解析到真文件 --
        # 实际行文：`前缀/{a.md、b.md、c.md}；path2（注）；path3`（花括号=同前缀多件）。
        a5, b5, _f5 = _sec_range(lines, "## 5 ·")
        cands = []
        for ln in lines[a5:b5]:
            for m in RE_BTSPAN.finditer(ln):
                toks = m.group(1).split()
                if toks and ("/" in toks[0] or toks[0].endswith((".md", ".tsv", ".json"))):
                    t = toks[0].strip("（））。,，、；;：:")
                    if t and t not in cands:
                        cands.append(t)
            if "源件清单" not in ln:
                continue
            body = ln.split("源件清单", 1)[1].lstrip("：:").strip()
            for seg in re.split(r"[；;]", body):
                seg = re.sub(r"（[^）]*）", "", seg).strip()
                seg = seg.rstrip("。").strip()
                if not seg:
                    continue
                mb = re.match(r"^(?P<pre>[^{}]*)\{(?P<items>[^{}]*)\}", seg)
                if mb:
                    pre = mb.group("pre").strip()
                    for it in mb.group("items").split("、"):
                        it = it.strip()
                        if it:
                            t = (pre + "/" + it) if (pre and not pre.endswith("/")) else (pre + it)
                            if t not in cands:
                                cands.append(t)
                    continue
                toks = seg.split()
                for t in toks:
                    t = t.strip("`").strip("（））。,，、；;：")
                    if "/" in t or t.endswith((".md", ".tsv", ".json")):
                        if t not in cands:
                            cands.append(t)
                        break
        ok_n = sum(1 for t in cands if ck.resolve(t)[0] == "OK")
        if ok_n < 3:
            wn("源件清单", "可解析 %d/%d 个" % (ok_n, len(cands)), "≥3 个路径解析到真文件")

        print("%s  %dB  %d 行  锚 %d  FAIL %d  WARN %d"
              % (slug, nbytes, len(lines), n_anchor, len(fails), len(warns)), flush=True)
        for msg in fails:
            print("  FAIL %s  %s" % (slug, msg), flush=True)
        for msg in warns:
            print("  WARN %s  %s" % (slug, msg), flush=True)
        index_rows.append([slug, batch, fname, str(len(lines)), str(nbytes),
                           str(n_anchor), str(len(fails)), str(len(warns))])

    # -- 幂等写 repo-pages/_INDEX.tsv（清单序）--
    if not os.path.isdir(REPO_PAGES_DIR):
        os.makedirs(REPO_PAGES_DIR, exist_ok=True)
    with open(REPO_PAGES_INDEX, "w", encoding="utf-8") as f:
        f.write("slug\tbatch\tfile\tlines\tbytes\tanchors\tfail\twarn\n")
        for r in index_rows:
            f.write("\t".join(r) + "\n")

    n_fail = sum(int(r[6]) for r in index_rows) + missing_fail
    n_warn = sum(int(r[7]) for r in index_rows)
    verdict = "PASS" if n_fail == 0 else "FAIL"
    print("REPO-PAGES CHECK result=%s FAIL=%d WARN=%d files=%d missing=%d"
          % (verdict, n_fail, n_warn, len(index_rows), n_missing), flush=True)
    return 0 if n_fail == 0 else 1


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--check-repo-pages":
        rc = 1
        try:
            rc = check_repo_pages(expect_all=("--expect-all" in sys.argv[2:]))
        except Exception as exc:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            die("check-repo-pages 异常：%r" % exc, 1)
        sys.exit(rc)
    if len(sys.argv) > 1 and sys.argv[1] == "--check-topics":
        rc = 1
        try:
            rc = check_topics()
        except Exception as exc:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            die("check-topics 异常：%r" % exc, 1)
        sys.exit(rc)
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        rc = 1
        try:
            rc = selftest()
        except Exception as exc:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            die("selftest 异常：%r" % exc, 1)
        sys.exit(rc)
    try:
        build_all(write=True)
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        die("异常：%r" % exc, 1)
    print_owner_stats()
    print("done：五件产物已写入 %s" % OUT_DIR)


if __name__ == "__main__":
    main()
