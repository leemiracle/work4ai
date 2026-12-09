#!/usr/bin/env python3
"""csdiy 全站 × 讲透家族 双向桥生成器。

数据流:
  cs-self-learning/docs/**/*.md ──manifest──▶ manifest/bridge.json      (生成, 勿手改)
  manifest/bridge-map.json       ──(人维护)──┐
                                            ├──forward──▶ bridge/*.md (25 板块 + README 枢纽)
                                            └──reverse──▶ 讲透家族 README「教材锚」追加一行 (幂等)

用法:
    python tools/build_bridge.py manifest   # 解析站点源 → manifest/bridge.json (递归, 含编程入门/Python/ 等嵌套页)
    python tools/build_bridge.py catalog    # 资源目录 → manifest/bridge-catalog.json (填映射时只能从这里选路径)
    python tools/build_bridge.py check      # 校验 bridge-map.json 所有路径存在 (exit 1 若有缺)
    python tools/build_bridge.py forward    # bridge.json + bridge-map.json → bridge/*.md
    python tools/build_bridge.py reverse    # bridge-map.json → 家族 README 教材锚行 (幂等)
    python tools/build_bridge.py all        # manifest + forward + reverse

约定:
  - 课程 id = 站点 docs 下去掉 .md 的相对路径, 如 "操作系统/MIT6.S081" / "编程入门/Python/CS61A" (排除 .en.md)
  - bridge-map.json: {"_meta": {"note": "...", "updated": "..."}, "<课程id>": {"jiangtou": [...], "courses": [...], "csdiy_layer": [...]}}
      jiangtou / courses 为仓库根相对; csdiy_layer 为本目录(csdiy/)相对
  - 输出 md 的相对链接全部由 relpath 从绝对路径算, 含空格/括号用 <...> 尖括号形式
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import re
import subprocess
import sys
from collections import OrderedDict
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
CSDIY = HERE.parent
SRC = CSDIY / "cs-self-learning"
DOCS = SRC / "docs"
MANIFEST = CSDIY / "manifest" / "bridge.json"
CATALOG = CSDIY / "manifest" / "bridge-catalog.json"
MAP = CSDIY / "manifest" / "bridge-map.json"
OUT = CSDIY / "bridge"
SITE = "https://csdiy.wiki/"
ROOT_PAGES = {"index": "前言", "使用指南": "如何使用这本书", "CS学习规划": "CS学习规划",
              "好书推荐": "好书推荐", "后记": "后记"}
SUMMARY_MAX = 60
REV_BEGIN = "<!-- csdiy-bridge -->"
REV_END = "<!-- /csdiy-bridge -->"
PANORAMA = CSDIY.parent / "自学站点全景.md"   # 平台级索引（平台 → 课程 → 落点 三段闭环的「平台」端）
PLT_BEGIN = "<!-- csdiy-platforms -->"
PLT_END = "<!-- /csdiy-platforms -->"
NAV_FALLBACK = ["必学工具", "数学基础", "数学进阶", "编程入门", "电子基础", "数据结构与算法",
                "软件工程", "计算机系统基础", "体系结构", "操作系统", "并行与分布式系统",
                "系统安全", "计算机网络", "数据库系统", "编译原理", "编程语言设计与分析",
                "计算机图形学", "Web开发", "数据科学", "人工智能", "机器学习",
                "机器学习系统", "深度学习", "深度生成模型", "机器学习进阶"]
DESC_KEYS = {"所属大学": "offered_by", "Offered by": "offered_by",
             "先修要求": "prerequisites", "Prerequisites": "prerequisites",
             "编程语言": "languages", "Programming Languages": "languages",
             "课程难度": "difficulty", "Difficulty": "difficulty",
             "预计学时": "class_hour", "Class Hour": "class_hour"}
# 中文页用「课程简介」+ 中文标签(全角冒号); 英文页用 Descriptions; 少数用 Course Introduction/Overview
DESC_HEADINGS = ("课程简介", "Descriptions", "Course Introduction", "Course Overview")
# 资源目录: 填映射时只能从这里选路径 (防止编造路径)
# 2026-12-01「讲透宇宙物理重组」后根级 讲透X/ 全部迁入 讲透宇宙/{01-学,02-透,03-查,04-研,05-侦}/;
# 讲透高性能计算 被用户令 gitignore (.gitignore:119, 不入公开仓), 不入目录; code-projects/ 尚未入 main, 不入目录
CATALOG_JIANGTOU = ["讲透宇宙/01-学/讲透计算机科学技术", "讲透宇宙/01-学/讲透数学", "讲透宇宙/01-学/讲透模型",
                    "讲透宇宙/01-学/讲透统计学", "讲透宇宙/01-学/讲透GPU与系统级", "讲透宇宙/02-透/讲透vLLM",
                    "讲透宇宙/01-学/讲透分布式AI系统", "讲透宇宙/01-学/讲透形式化验证",
                    "讲透宇宙/01-学/讲透信息科学与系统科学", "讲透宇宙/01-学/讲透工程与技术科学基础",
                    "讲透宇宙/01-学/讲透复杂系统", "讲透宇宙/01-学/讲透Agent"]
CATALOG_COURSES = ["top-cs-projects", "top-math-courses", "algorithms", "network-systems", "database-systems",
                   "Karpathy经典代码精读"]
CATALOG_CSDIY = ["notes", "labs", "source-reading", "paths", "cheatsheets", "projects"]


def _repo_root() -> Path:
    p = HERE
    while p != p.parent:
        if (p / ".git").exists():
            return p
        p = p.parent
    raise RuntimeError("找不到仓库根 (.git)")


REPO = _repo_root()


# ---------- 解析 ----------

def site_url(course_id: str) -> str:
    return SITE + quote(course_id, safe="/") + "/"


def _section(text: str, names) -> str:
    """取 '## name' 节正文 (到下一个 ## 为止); names 可为多个候选标题, 取首个命中; 无则空串。"""
    if isinstance(names, str):
        names = (names,)
    for name in names:
        m = re.search(rf"^##\s+{re.escape(name)}\s*$", text, re.M)
        if m:
            rest = text[m.end():]
            end = re.search(r"^##\s", rest, re.M)
            return rest[: end.start()] if end else rest
    return ""


def _prose_in(block: str, limit: int) -> str:
    paras = []
    for para in re.split(r"\n\s*\n", block):
        p = para.strip()
        if not p or p[0] in "-*#|!>`<":
            continue
        if re.match(r"^(Offered by|Prerequisites|Programming Languages|Difficulty|Class Hour|"
                    r"所属大学|先修要求|编程语言|课程难度|预计学时)\s*[:：]", p):
            continue
        p = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", p)
        paras.append(re.sub(r"\s+", " ", p).strip())
    for i, p in enumerate(paras):
        if len(p) < 10:
            continue
        # 中文页常以「这门课让我…：」引子开头, 真正评价在下一段 → 并入
        if p.endswith(("：", ":")) and i + 1 < len(paras) and len(paras[i + 1]) >= 10:
            p = p + paras[i + 1]
        return p if len(p) <= limit else p[: limit - 1] + "…"
    return ""


def first_prose(text: str, limit: int = SUMMARY_MAX) -> str:
    """评价首段: 课程简介/Descriptions 节内第一段散文; 没有则 H1 之后全篇找 (资源节除外)。"""
    found = _prose_in(_section(text, DESC_HEADINGS), limit)
    if found:
        return found
    body = re.sub(r"^#\s+.*$", "", text, count=1, flags=re.M)
    body = re.split(r"^##\s+(Course Resources|课程资源|资源汇总|Resources|Resource Summary)\b", body, flags=re.M)[0]
    return _prose_in(body, limit)


def parse_page(text: str, course_id: str) -> dict:
    """解析一页 csdiy 课程 markdown。缺字段留空, 不崩。"""
    c = {"id": course_id, "file": course_id + ".md", "title": "", "offered_by": "",
         "prerequisites": "", "languages": "", "difficulty": "", "class_hour": "",
         "summary": "", "url": site_url(course_id)}
    m = re.search(r"^#\s+(.+?)\s*$", text, re.M)
    if m:
        c["title"] = m.group(1).strip()
    for line in _section(text, DESC_HEADINGS).splitlines():
        mm = re.match(r"^\s*[-*]\s*([^:：]+?)\s*[:：]\s*(.*)$", line)
        if mm and mm.group(1).strip() in DESC_KEYS:
            c[DESC_KEYS[mm.group(1).strip()]] = mm.group(2).strip()
    c["summary"] = first_prose(text)
    return c


def _nav_dirs(obj, acc: list) -> None:
    if isinstance(obj, str):
        if obj.endswith(".md") and "/" in obj:
            d = obj.split("/", 1)[0]
            if d not in acc:
                acc.append(d)
    elif isinstance(obj, dict):
        for v in obj.values():
            _nav_dirs(v, acc)
    elif isinstance(obj, list):
        for v in obj:
            _nav_dirs(v, acc)


def nav_sections() -> list:
    """mkdocs.yml nav 推板块目录顺序 (nav 名≠目录名时以目录名为准); 失败回退 NAV_FALLBACK; docs 下未入 nav 的目录追加。"""
    acc: list = []
    try:
        import yaml
        cfg = yaml.safe_load((SRC / "mkdocs.yml").read_text(encoding="utf-8"))
        _nav_dirs(cfg.get("nav", []), acc)
        acc = [d for d in acc if (DOCS / d).is_dir()]
    except Exception as e:  # noqa: BLE001
        print(f"[warn] mkdocs.yml nav 解析失败 ({e}), 回退 NAV_FALLBACK")
    if DOCS.is_dir():
        for p in sorted(DOCS.iterdir()):
            if p.is_dir() and p.name != "images" and any(p.rglob("*.md")) and p.name not in acc:
                acc.append(p.name)
    return acc or list(NAV_FALLBACK)


# ---------- 路径与渲染 ----------

def _rel(from_dir: Path, target: Path) -> str:
    r = os.path.relpath(target, from_dir).replace(os.sep, "/")
    return f"<{r}>" if re.search(r"[\s()]", r) else r


def _display(rel: str) -> str:
    """仓库根相对路径 → 展示名: README 取父目录名, 其他取文件 stem; 九校 topic (<校>-cs-projects/<topic>/) 带学校前缀。"""
    p = Path(rel)
    name = p.parent.name if p.name.lower() == "readme.md" else p.stem
    grand = p.parent.parent.name if len(p.parts) >= 3 else ""
    if grand.endswith("-cs-projects") and grand != "top-cs-projects":
        return f"{grand[: -len('-cs-projects')]} {name}"
    return name


def _display_layer(rel: str) -> str:
    """csdiy/ 相对路径 → 展示名: 非 README 文件带类别前缀 (labs/xv6-…), README 取父目录名。"""
    p = Path(rel)
    return p.parent.name if p.name.lower() == "readme.md" else f"{p.parent.name}/{p.stem}"


def _cell(s: str) -> str:
    s = re.sub(r"\s+", " ", s or "").strip()
    return s.replace("|", "\\|") or "—"


def _link_text(s: str) -> str:
    return s.replace("|", "\\|").replace("[", "\\[").replace("]", "\\]")


def has_landing(cid: str, m: dict) -> bool:
    e = m.get(cid) or {}
    return any(e.get(k) for k in ("jiangtou", "courses", "csdiy_layer"))


def landing_cell(cid: str, m: dict, from_dir: Path) -> str:
    e = m.get(cid) or {}
    parts = []
    for rel in e.get("jiangtou", []) + e.get("courses", []):
        parts.append(f"[{_link_text(_display(rel))}]({_rel(from_dir, REPO / rel)})")
    layer = [f"[{_link_text(_display_layer(rel))}]({_rel(from_dir, CSDIY / rel)})" for rel in e.get("csdiy_layer", [])]
    if layer and not parts:
        # 只有智能化层解析、无讲透/课程库落点: 诚实区分, 不让读者误以为仓库有该课内容
        return "仅解析：" + " · ".join(layer)
    return " · ".join(parts + layer) or "⚠️ 待映射"


def platform_cell(cid: str, m: dict) -> str:
    """bridge-map.json 的 platforms:[{site,url}] → 「在哪学」列；平台只来自 自学站点全景.md，不在此发明。"""
    e = m.get(cid) or {}
    items = [f"[{_link_text(x['site'])}]({x['url']})" for x in e.get("platforms", []) if x.get("site") and x.get("url")]
    return " · ".join(items) or "—"


def analysis_only(cid: str, m: dict) -> bool:
    """有落点但只有 csdiy_layer (讲透/课程库皆空)。"""
    e = m.get(cid) or {}
    return bool(e.get("csdiy_layer")) and not any(e.get(k) for k in ("jiangtou", "courses"))


def render_section(sec: dict, m: dict) -> str:
    name, cs = sec["name"], sec["courses"]
    lines = [
        f"# csdiy · {name}（{len(cs)} 门）", "",
        "> 本板块索引由 [`tools/build_bridge.py`](../tools/build_bridge.py) 从 csdiy.wiki 站点源生成；"
        "「本仓落点」来自 [`manifest/bridge-map.json`](../manifest/bridge-map.json)（人维护）。"
        "⚠️ = 仓库暂无对应内容，如实标注不虚构。",
        f"> 返回 [bridge/README](README.md) · csdiy 原板块：[{name}]({SITE}{quote(name, safe='/')}/)", "",
        "「在哪学」列 = 可上课的平台（来自 [自学站点全景](../自学站点全景.md)，经 `bridge-map.json` 的 `platforms` 字段）；「本仓落点」= 讲透家族 / 课程库。",
        "",
        "| 课程 | 开课 | 前置 | 难度 | csdiy 定位 | 在哪学（平台） | 本仓落点 |",
        "|---|---|---|---|---|---|---|",
    ]
    for c in cs:
        title = _link_text(c["title"] or c["id"].rsplit("/", 1)[1])
        summary = f"「{c['summary']}」" if c["summary"] else ""
        lines.append(
            f"| [{title}]({c['url']}) | {_cell(c['offered_by'])} | {_cell(c['prerequisites'])} | "
            f"{c['difficulty'] or '—'} | {_cell(summary)} | {platform_cell(c['id'], m)} | {landing_cell(c['id'], m, OUT)} |")
    return "\n".join(lines) + "\n"


def render_hub(data: dict, m: dict) -> str:
    secs = data["sections"]
    total = sum(len(s["courses"]) for s in secs)
    mapped = sum(1 for s in secs for c in s["courses"] if has_landing(c["id"], m))
    only = sum(1 for s in secs for c in s["courses"] if analysis_only(c["id"], m))
    miss = data.get("missing", {})
    meta = m.get("_meta", {})
    with_plt = [c for s in secs for c in s["courses"] if (m.get(c["id"]) or {}).get("platforms")]

    def rel(p: str) -> str:
        return _rel(OUT, REPO / p)

    lines = [
        "# csdiy.wiki 全站 × 讲透家族 · 双向桥", "",
        "> 本目录是 csdiy.wiki（CS 自学指南，[PKUFlyingPig/cs-self-learning](https://github.com/PKUFlyingPig/cs-self-learning)）"
        "全站课程索引在本仓库的落点表。",
        "> **正向**：每个板块一张表，每门课给出 csdiy 的定位（引原页评价首段）、开课单位、前置、难度，"
        "以及本仓库的对应内容（讲透家族 / 九校库与单课库 / csdiy 智能化层）。",
        "> **反向**：被映射的讲透家族 README「教材锚」节各有一行指回这里。",
        "> ",
        "> 由 `tools/build_bridge.py` 生成，**请勿手改板块文件**；要改映射请编辑 `manifest/bridge-map.json` 后重跑 `forward`。", "",
        "## 版本说明", "",
        f"- 站点源：`cs-self-learning/`（gitignored，可重新获取），上游 commit `{data['upstream_commit'][:12]}`，"
        f"manifest 生成于 {data['generated_at']}",
        f"- 刷新说明：{meta.get('note', '（见 git log）')}",
        f"- 规模：{len(secs)} 板块 / {total} 门中文课（递归含 `编程入门/Python/` 等嵌套页；`.en.md` 英文镜像不入索引）"
        f"/ {len(data.get('root_pages', []))} 根页",
        f"- 缺字段页（如实留空）：无 Descriptions 元数据 {len(miss.get('descriptions', []))} 页，"
        f"无评价首段 {len(miss.get('summary', []))} 页",
        f"- 三段闭环：{len(with_plt)} 门课标注「在哪学（平台）」，平台全部取自 [{_display(str(PANORAMA.name))}]({_rel(OUT, PANORAMA)})，"
        "该页末尾的「csdiy 课程 → 平台 → 讲透家族落点」表由 `build_bridge.py platforms` 反向生成", "",
        "## 分工", "",
        "| 文件 | 管什么 |", "|---|---|",
        "| 本目录 `bridge/` | csdiy **全站**课程 → 本仓落点的索引（逐门） |",
        f"| [{_display('top-cs-projects/CS学习规划-课程地图.md')}]({rel('top-cs-projects/CS学习规划-课程地图.md')}) "
        f"| csdiy **一页**（CS学习规划）23 领域 × 本仓对照 + 6 真缺口处置 |",
        f"| [{_display('top-cs-projects/CS必学工具箱.md')}]({rel('top-cs-projects/CS必学工具箱.md')}) | 必学工具板块的本仓自产版 |",
        "| [INDEX](../INDEX.md) | csdiy 智能化层（程序员实战手册：速查 / lab / tiny 项目 / 源码精读）总入口 |",
        f"| [{_display(str(PANORAMA.name))}]({_rel(OUT, PANORAMA)}) | 160+ 自学站点 × 10 类（平台端：去哪个站、上哪门课、学完能干什么） |",
        "| [notes/](../notes/) | 6 篇 `csdiy-*-complete.md` 逐 session 课程解析（深读用，本索引只给入口） |",
        "", "## 五个根页", "", "| 页 | 处置 |", "|---|---|",
        "| 前言 / 如何使用这本书 / 后记 | 非课程，直接看 [csdiy.wiki](https://csdiy.wiki/) |",
        f"| CS学习规划 | → [课程地图]({rel('top-cs-projects/CS学习规划-课程地图.md')}) |",
        "| 好书推荐 | → [books书单索引](../books书单索引.md) |",
        "", f"## {len(secs)} 个板块", "",
        "| # | 板块 | 课数 | 已映射 | ⚠️ | 链接 |", "|---|---|---|---|---|---|",
    ]
    for i, s in enumerate(secs, 1):
        k = sum(1 for c in s["courses"] if has_landing(c["id"], m))
        n = len(s["courses"])
        lines.append(f"| {i} | {s['name']} | {n} | {k} | {n - k} | [{s['name']}]({_rel(OUT, OUT / (s['name'] + '.md'))}) |")
    warn_ids = [c["id"] for s in secs for c in s["courses"] if not has_landing(c["id"], m)]
    warn_list = "、".join(f"`{w}`" for w in warn_ids) or "无"
    only_secs = sorted({s["name"] for s in secs for c in s["courses"] if analysis_only(c["id"], m)})
    lines += [
        "", "## 覆盖判定", "",
        f"**{mapped} / {total} 门课有本仓落点，{total - mapped} 门 ⚠️ 待映射：{warn_list}。**",
        f"其中 {only} 门为「仅解析」——仓库只有 csdiy 智能化层的逐 session 解析，**没有**讲透家族或课程库内容"
        f"（{' / '.join(only_secs) or '无'}），读者不要误以为仓库有这些课的实现。",
        "课程地图 §四的 6 个真缺口在本索引的实际状态：**Web 开发** → 仅解析；**电路（EE16）** → Berkeley supplementary "
        "里的基尔霍夫微型实现 + 解析，无专门家族；**信号与系统工程版** → 只有数学侧（讲透调和分析），工程侧仍缺；"
        "**CTF 实践 / 密码学专门课 / CS246** 不是 csdiy 独立课程页（散见于安全 / 数学板块资源列表），本索引不单列。"
        "建仓与否归仓库治理，不为凑覆盖率虚构落点。",
    ]
    return "\n".join(lines) + "\n"


# ---------- 反向桥 ----------

def upsert_block(text: str, block: str) -> str:
    """幂等插入。已有标记块→替换; 否则插在「## 教材锚」节末(下一个 ## 前); 无该节→在「## 上下游」前新建; 都没有→追加末尾。"""
    pat = re.compile(re.escape(REV_BEGIN) + r".*?" + re.escape(REV_END), re.S)
    if pat.search(text):
        return pat.sub(lambda _: block, text, count=1)
    m = re.search(r"^##\s+教材锚\b.*$", text, re.M)
    if m:
        nxt = re.search(r"^##\s", text[m.end():], re.M)
        if nxt:
            pos = m.end() + nxt.start()
            return text[:pos].rstrip("\n") + "\n\n" + block + "\n\n" + text[pos:]
        return text.rstrip("\n") + "\n\n" + block + "\n"
    m = re.search(r"^##\s+上下游\b.*$", text, re.M)
    if m:
        return text[: m.start()] + "## 教材锚\n\n" + block + "\n\n" + text[m.start():]
    return text.rstrip("\n") + "\n\n" + block + "\n"


def _course_title(data: dict, cid: str) -> str:
    for s in data["sections"]:
        for c in s["courses"]:
            if c["id"] == cid:
                return c["title"] or cid.rsplit("/", 1)[1]
    return cid.rsplit("/", 1)[1]


# ---------- IO ----------

def _git_head(repo: Path) -> str:
    try:
        return subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def load_manifest() -> dict:
    return json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}


def load_map() -> dict:
    return json.loads(MAP.read_text(encoding="utf-8")) if MAP.exists() else {}


def _map_courses(m: dict) -> OrderedDict:
    return OrderedDict((k, v) for k, v in m.items() if not k.startswith("_") and isinstance(v, dict))


# ---------- 子命令 ----------

def cmd_manifest(_: argparse.Namespace) -> None:
    if not DOCS.is_dir():
        sys.exit(f"[错误] 站点源不存在: {DOCS}\n  → 先克隆 PKUFlyingPig/cs-self-learning 到该路径 (gitignored)")
    commit = _git_head(SRC)
    sections, miss_desc, miss_sum = [], [], []
    for d in nav_sections():
        cs = []
        for md in sorted((DOCS / d).rglob("*.md")):          # 递归: 含 编程入门/Python/ 等嵌套页
            if md.name.endswith(".en.md"):
                continue
            cid = md.relative_to(DOCS).with_suffix("").as_posix()
            c = parse_page(md.read_text(encoding="utf-8", errors="replace"), cid)
            if not c["difficulty"] and not c["offered_by"]:
                miss_desc.append(cid)
            if not c["summary"]:
                miss_sum.append(cid)
            cs.append(c)
        sections.append({"name": d, "courses": cs})
    roots = [parse_page((DOCS / f"{n}.md").read_text(encoding="utf-8", errors="replace"), n)
             for n in ROOT_PAGES if (DOCS / f"{n}.md").exists()]
    data = {"upstream_commit": commit, "generated_at": _dt.date.today().isoformat(), "site": SITE,
            "sections": sections, "root_pages": roots,
            "missing": {"descriptions": miss_desc, "summary": miss_sum}}
    MANIFEST.parent.mkdir(exist_ok=True)
    MANIFEST.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    n = sum(len(s["courses"]) for s in sections)
    print(f"manifest: {len(sections)} 板块 / {n} 门中文课 / {len(roots)} 根页 / 上游 {commit[:8]} / "
          f"缺元数据 {len(miss_desc)} 缺首段 {len(miss_sum)}")


def cmd_catalog(_: argparse.Namespace) -> None:
    """扫资源目录 → bridge-catalog.json。填映射只能从这里选路径。"""
    items = []

    def add(p: Path, kind: str, scope: str) -> None:
        if not p.is_file() or p.name.endswith(".en.md"):
            return
        try:
            head = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            head = ""
        t = re.search(r"^#\s+(.+?)\s*$", head, re.M)
        rp = p.relative_to(REPO).as_posix()
        items.append({"path": rp, "kind": kind, "scope": scope,
                      "name": p.relative_to(CSDIY).as_posix() if kind == "csdiy_layer" else _display(rp),
                      "title": t.group(1).strip() if t else "", "lines": head.count("\n")})

    def add_dir(p: Path, kind: str, scope: str) -> None:
        """目录级条目 (九校 topic 目录: 无 README, 内含可跑 .py; 课程地图链的就是目录本身)。"""
        if not p.is_dir():
            return
        mds, pys = sorted(p.glob("*.md")), sorted(p.glob("*.py"))
        if not mds and not pys:
            return
        head = mds[0].read_text(encoding="utf-8", errors="replace") if mds else ""
        t = re.search(r"^#\s+(.+?)\s*$", head, re.M)
        rp = p.relative_to(REPO).as_posix() + "/"
        items.append({"path": rp, "kind": kind, "scope": scope, "name": _display(rp),
                      "title": t.group(1).strip() if t else (pys[0].name if pys else ""),
                      "lines": head.count("\n")})

    for d in CATALOG_JIANGTOU:
        base = REPO / d
        if base.is_dir():
            # 宇宙自身 README (讲透GPU与系统级/ 等顶层即 README) + 子目录 README 两级
            for p in [base / "README.md"] + sorted(base.glob("*/README.md")) + sorted(base.glob("*/*/README.md")):
                add(p, "jiangtou", d)
    for d in CATALOG_COURSES:
        base = REPO / d
        if base.is_dir():
            for p in sorted(base.glob("*.md")) + sorted(base.glob("*/README.md")):
                add(p, "courses", d)
            # 九校库 topic 级目录: top-cs-projects/<校>-cs-projects/<topic>/
            for school in sorted(base.glob("*-cs-projects")):
                for topic in sorted(school.iterdir()):
                    add_dir(topic, "courses", d)
    for d in CATALOG_CSDIY:
        base = CSDIY / d
        if base.is_dir():
            for p in sorted(base.glob("*.md")) + sorted(base.glob("*/README.md")):
                add(p, "csdiy_layer", d)
    CATALOG.parent.mkdir(exist_ok=True)
    CATALOG.write_text(json.dumps(items, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    by: dict = {}
    for it in items:
        by[it["kind"]] = by.get(it["kind"], 0) + 1
    print(f"catalog: {len(items)} 条 {by}")


def cmd_check(_: argparse.Namespace) -> None:
    m = _map_courses(load_map())
    if not m:
        sys.exit("[错误] bridge-map.json 不存在或无课程条目")
    missing = []
    for cid, e in m.items():
        for rel in e.get("jiangtou", []) + e.get("courses", []):
            if not (REPO / rel).exists():
                missing.append(f"{cid} → {rel}")
        for rel in e.get("csdiy_layer", []):
            if not (CSDIY / rel).exists():
                missing.append(f"{cid} → csdiy:{rel}")
    for cid, e in m.items():
        for x in e.get("platforms", []) or []:
            if not (isinstance(x, dict) and x.get("site") and str(x.get("url", "")).startswith("http")):
                missing.append(f"{cid} → platforms 条目须为 {{site, url(http)}}: {x}")
    known = {c["id"] for s in load_manifest().get("sections", []) for c in s["courses"]}
    missing += [f"(课程 id 不在 manifest) {cid}" for cid in m if known and cid not in known]
    for x in missing:
        print("缺 " + x)
    print(f"check: {len(m)} 条映射 / 缺失 {len(missing)}")
    sys.exit(1 if missing else 0)


def cmd_forward(_: argparse.Namespace) -> None:
    data = load_manifest()
    if not data:
        sys.exit("[错误] 先跑 manifest")
    m = load_map()
    OUT.mkdir(exist_ok=True)
    (OUT / "README.md").write_text(render_hub(data, m), encoding="utf-8")
    for s in data["sections"]:
        (OUT / f"{s['name']}.md").write_text(render_section(s, m), encoding="utf-8")
    total = sum(len(s["courses"]) for s in data["sections"])
    mapped = sum(1 for s in data["sections"] for c in s["courses"] if has_landing(c["id"], m))
    print(f"forward: {len(data['sections'])} 板块文件 + README / 已映射 {mapped}/{total}")


def cmd_reverse(_: argparse.Namespace) -> None:
    data = load_manifest()
    m = _map_courses(load_map())
    if not data or not m:
        sys.exit("[错误] 先跑 manifest 并填 bridge-map.json")
    fam: OrderedDict[str, list] = OrderedDict()
    for cid, e in m.items():
        for rel in e.get("jiangtou", []):
            fam.setdefault(rel, []).append(cid)
    changed = skipped = 0
    for rel, cids in sorted(fam.items()):
        p = REPO / rel
        if not p.exists():
            print(f"[跳过] 家族 README 不存在: {rel}")
            skipped += 1
            continue
        titles = " · ".join(_course_title(data, c) for c in cids)
        secs = sorted({c.split("/", 1)[0] for c in cids})
        links = " · ".join(f"[bridge/{s}]({_rel(p.parent, OUT / (s + '.md'))})" for s in secs)
        seen, plts = set(), []
        for c in cids:
            for x in (m.get(c) or {}).get("platforms", []):
                if x.get("site") and x.get("url") and x["url"] not in seen:
                    seen.add(x["url"]); plts.append(f"[{x['site']}]({x['url']})")
        plt_line = f"\n- 在哪学：{' · '.join(plts)}" if plts else ""
        block = f"{REV_BEGIN}\n- csdiy 对应课程：{titles} → {links}{plt_line}\n{REV_END}"
        text = p.read_text(encoding="utf-8")
        new = upsert_block(text, block)
        if new != text:
            p.write_text(new, encoding="utf-8")
            changed += 1
    print(f"reverse: {len(fam)} 家族 / 改写 {changed} / 跳过 {skipped}")


def cmd_platforms(_: argparse.Namespace) -> None:
    """把「课程 → 在哪学（平台） → 讲透家族落点」表幂等写入 自学站点全景.md（标记块）。"""
    data = load_manifest()
    m = _map_courses(load_map())
    if not data or not m:
        sys.exit("[错误] 先跑 manifest 并填 bridge-map.json")
    rows = []
    for s in data["sections"]:
        for c in s["courses"]:
            e = m.get(c["id"]) or {}
            if not e.get("platforms"):
                continue
            plts = " · ".join(f"[{x['site']}]({x['url']})" for x in e["platforms"] if x.get("site") and x.get("url"))
            land = " · ".join(f"[{_link_text(_display(r))}]({_rel(PANORAMA.parent, REPO / r)})" for r in e.get("jiangtou", [])) or "⚠️ 无讲透家族"
            rows.append(f"| [{_link_text(c['title'] or c['id'])}]({_rel(PANORAMA.parent, OUT / (s['name'] + '.md'))}) | {s['name']} | {plts} | {land} |")
    n_land = sum(1 for r in rows if "⚠️" not in r)
    block = "\n".join([
        PLT_BEGIN,
        f"## csdiy 课程 → 平台 → 讲透家族落点（{len(rows)} 门，{n_land} 门有讲透家族）", "",
        "> 由 [`csdiy/tools/build_bridge.py platforms`](csdiy/tools/build_bridge.py) 从 `bridge-map.json` 生成，**请勿手改**；"
        "要加课/改平台：编辑 `manifest/bridge-map.json` 的 `platforms` 字段后重跑。课程名链接到 bridge 板块表（含开课/前置/难度/本仓落点）。",
        "", "| 课程（csdiy 板块表） | 板块 | 在哪学（平台） | 讲透家族落点 |", "|---|---|---|---|",
        *rows, PLT_END,
    ])
    if not PANORAMA.exists():
        sys.exit(f"[错误] {PANORAMA} 不存在")
    text = PANORAMA.read_text(encoding="utf-8")
    pat = re.compile(re.escape(PLT_BEGIN) + r".*?" + re.escape(PLT_END), re.S)
    if pat.search(text):
        new = pat.sub(lambda _: block, text, count=1)
    else:
        anchor = re.search(r"^## 验证脚注\b.*$", text, re.M)
        new = (text[:anchor.start()] + block + "\n\n" + text[anchor.start():]) if anchor else (text.rstrip("\n") + "\n\n" + block + "\n")
    changed = new != text
    if changed:
        PANORAMA.write_text(new, encoding="utf-8")
    print(f"platforms: {len(rows)} 门课带平台 / {n_land} 门有讲透落点 / 全景{'改写' if changed else '无变化'}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["manifest", "catalog", "check", "forward", "reverse", "platforms", "all"])
    a = ap.parse_args()
    if a.cmd in ("manifest", "all"):
        cmd_manifest(a)
    if a.cmd == "catalog":
        cmd_catalog(a)
    if a.cmd == "check":
        cmd_check(a)
    if a.cmd in ("forward", "all"):
        cmd_forward(a)
    if a.cmd in ("reverse", "all"):
        cmd_reverse(a)
    if a.cmd in ("platforms", "all"):
        cmd_platforms(a)


if __name__ == "__main__":
    main()
