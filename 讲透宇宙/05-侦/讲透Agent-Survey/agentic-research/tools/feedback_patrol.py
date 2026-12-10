#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""feedback_patrol.py — FEEDBACK 自进化回流账本巡检（报告制，归组规则 v2）

扫描 FEEDBACK.md 七列表（日期|线/仓|教训一句话|证据|类型|建议落点|状态）。

v2 归组（2026-11-28，L3B2）：**教训身份只认账本内显式引用**——
  - `修正上一行` / `否定上一行` → 挂上一数据行的键（同键传递：目标行自己也是
    引用行则跟到根）；
  - `再证 行 N` / `扩展 行 N` / `修正 行 N` / `否定 行 N` / `再证 第 N 行` /
    `再证 L N`（N＝账本文件行号，不存在 → 格式异常清单）→ 挂该行教训的键；
  - 其余（含 `新增`、`新增（扩展 P6 #8）`、`修正 P6 #29`、`否定 P6 #3`）→
    自身成键 `L<行号>`。
落点线索（`P\d+ #N`、`D\d+`、反模式/审计/派发/模板）**不是身份**：只用于
合入工单的落点映射与「同落点聚类」展示节（供人工发现疑似重复，不是候选）。

v3 补丁（2026-11-28，L3B3）：候选升格新增两类整键排除——
  - 组内存在解析到本键的否定行（`否定 行 N`/`否定上一行`）→ 不成候选，
    单列「否定拦下」（教训尚未升格：不成候选、无需退役，需人工判）；
  - 组内存在纯「已升格」行 → 不成候选（该教训已升格，无需再升）。
否定指向已升格教训仍只报候选退役，不重复进否定拦下。

v4 补丁（2026-11-28，L3B4）：否定终态——教训行＝组内类型列不含「否定」的行；
否定行状态纯 `已退役` ＝已撤回，其余（待证/已升格/mixed）＝未撤回。按优先序整组落判：
未撤回否定＋教训行有已升格 → 候选退役；教训行均已退役 → 否定已裁定（留档）；
否定行已升格而教训未升格 → 否定已升格（工单＝教训行状态改已退役）；否定行全已撤回 →
否定已退役（不拦：判候选升格时当没有否定行）；其余 → 否定拦下（需人工判）。

v5 补丁（2026-11-28，L3B5）：否定线程——全量行（--since 过滤之前）先打六种角色
（L 教训／D 直指否定／C 链上否定／S 跟随／X 外部条款否定／Z 悬空否定），线程里的行
不算教训实证、不计「该教训已升格」；新增「否定链待裁」小节（链上否定行的影响不以
「无」开头：教训工单暂不出，只出链上的「否定行改已退役」工单或整组暂缓）；悬空否定
行（目标行不存在）只列外部条款否定、不进判定。

产出：统计 → 候选升格 → 候选退役 → 否定已裁定 → 否定已升格 → 否定链待裁 →
否定已退役 → 否定拦下 → 外部条款否定 → mixed 需人工拆分 → 同落点聚类 → 合入工单 →
升格记录去向 → 巡检时间与参数。

巡检报告制：脚本绝不改 FEEDBACK.md / AGENT-METHODOLOGY.md / 任何 skill。
默认 dry-run 打印 stdout；--apply 只原子写报告文件（tmp + os.replace）。

用法：python3 feedback_patrol.py [--feedback PATH] [--out PATH] [--apply] [--since YYYY-MM-DD]
仅用 Python3 标准库。
"""
import argparse
import os
import re
import sys
import tempfile
from collections import OrderedDict
from datetime import date, datetime

DEFAULT_FEEDBACK = "/usr-data/data2/aiplus/agentic-books/FEEDBACK.md"
DEFAULT_OUT = "/usr-data/data2/aiplus/agentic-books/FEEDBACK-PROMOTE.md"

STATUS_KINDS = ("已升格", "已退役", "待证")  # 判定顺序无关，distinct 计数才分 mixed
N_COLS = 7
# 落点线索（不是教训身份）：`P6 #29`（含 修正/扩展/否定 等前缀动词）与裸 `#N`。
# 交替正则：P 分支先消耗掉 "P6 #29" 整段，裸 #N 不会在段内重复命中。
REF_RE = re.compile(r"(P\d+)\s*#\s*(\d+)|#\s*(\d+)")
D_DIM_RE = re.compile(r"D(\d+)")
LANDING_HINT_KEYWORDS = ("反模式", "审计", "派发", "模板")
# v2 教训身份：类型列显式引用（先判「上一行」形，再判「行 N」形；都无 → 自身成键）。
REF_PREV_TYPES = ("修正上一行", "否定上一行")
REF_LINE_RE = re.compile(
    r"(?:再证|扩展|修正|否定)\s*行\s*(\d+)"  # 再证/扩展/修正/否定 行 N
    r"|再证\s*第\s*(\d+)\s*行"                # 再证 第 N 行
    r"|再证\s*L\s*(\d+)"                      # 再证 L N
)


# ---------------------------------------------------------------- 解析
def split_cells(line):
    """|a|b|c| → ['a','b','c']（剥首尾空段，strip 各格）。"""
    parts = line.strip().strip("|").split("|")
    return [p.strip() for p in parts]


def is_separator(line):
    cells = split_cells(line)
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c) and all(c for c in cells)


def parse_type_ref(type_cell):
    r"""类型列 → (mode, payload)（v2 教训身份判定）。
    ("prev", None)  修正上一行/否定上一行 → 挂上一数据行；
    ("line", N)     再证/扩展/修正/否定 行 N、再证 第 N 行、再证 L N → 挂行 N；
    ("self", None)  其余（新增 / 修正 P6 #N / 否定 P6 #N / 否定 <文字> …）→ 自身成键。
    注意 `P\d+ #N` 在这里不构成引用（落点线索不是身份）。"""
    for t in REF_PREV_TYPES:
        if t in type_cell:
            return ("prev", None)
    m = REF_LINE_RE.search(type_cell)
    if m:
        n = next(g for g in m.groups() if g)
        return ("line", int(n))
    return ("self", None)


def parse_feedback(path):
    """返回 (rows, anomalies)。rows=解析成功的数据行 dict；anomalies=(行号,原因,原文)。
    教训键解析基于全量行（--since 过滤发生在 main，不影响跟根）。"""
    with open(path, encoding="utf-8") as f:
        lines = f.readlines()
    header_idx = None
    for i, ln in enumerate(lines):
        if "| 日期 |" in ln and "| 状态 |" in ln:
            header_idx = i
            break
    if header_idx is None:
        sys.exit("ERROR: 未定位表头行（需同时含 '| 日期 |' 与 '| 状态 |'）：%s" % path)
    rows, anomalies = [], []
    prev_row = None  # 「修正上一行/否定上一行」指向上一数据行
    for i in range(header_idx + 1, len(lines)):
        ln = lines[i]
        if not ln.lstrip().startswith("|"):
            continue  # 非表行
        if is_separator(ln):
            continue
        cells = split_cells(ln)
        lineno = i + 1  # 文件行号（1 起）
        if len(cells) != N_COLS:
            anomalies.append((lineno, "列数=%d≠%d" % (len(cells), N_COLS), ln.rstrip()))
            continue
        try:
            d = date.fromisoformat(cells[0])
        except ValueError:
            anomalies.append((lineno, "日期不合法：%r" % cells[0], ln.rstrip()))
            continue
        row = {
            "line": lineno,
            "date": d,
            "repo": cells[1],
            "lesson": cells[2],
            "evidence": cells[3],
            "type": cells[4],
            "landing": cells[5],
            "status_cell": cells[6],
        }
        row["kind"], row["sub"] = classify_status(cells[6])
        row["ref"] = parse_type_ref(row["type"])
        row["prev_line"] = prev_row["line"] if prev_row is not None else None
        rows.append(row)
        prev_row = row
    resolve_lesson_keys(rows, anomalies)
    return rows, anomalies


def resolve_lesson_keys(rows, anomalies):
    """按显式引用把每行挂到教训根键 `L<行号>`（同键传递跟到根）。
    引用行号不存在 / 首条数据行即「上一行」引用 / 引用链成环 → 记格式异常并兜底自身成键。"""
    by_line = OrderedDict((r["line"], r) for r in rows)

    def root_key(r, chain):
        if r.get("key") is not None:
            return r["key"]
        if r["line"] in chain:
            anomalies.append((r["line"], "引用环：%s" % "→".join(str(x) for x in chain + [r["line"]]), r["type"]))
            key = "L%d" % r["line"]
        else:
            mode, payload = r["ref"]
            target = None
            if mode == "prev":
                target = by_line.get(r["prev_line"]) if r["prev_line"] is not None else None
                if target is None:
                    anomalies.append((r["line"], "「上一行」引用无目标（首条数据行）", r["type"]))
            elif mode == "line":
                target = by_line.get(payload)
                if target is None:
                    anomalies.append((r["line"], "引用行号 %d 不存在" % payload, r["type"]))
            if target is None or target["line"] == r["line"]:
                key = "L%d" % r["line"]
            else:
                key = root_key(target, chain + [r["line"]])
        r["key"] = key
        return key

    for r in rows:
        root_key(r, [])


def classify_status(cell):
    """状态分类：纯 已升格/已退役/待证；命中≥2 种→mixed（子状态分别列出）；0 种→unknown。"""
    kinds = set(k for k in STATUS_KINDS if k in cell)
    if len(kinds) >= 2:
        subs = []
        for part in re.split(r"[；;]", cell):
            part = part.strip()
            pk = [k for k in STATUS_KINDS if k in part]
            if pk:
                subs.append((part, "+".join(pk)))
        if not subs:  # 兜底：无分号分隔的混合写法
            subs = [(cell, "+".join(sorted(kinds)))]
        return "mixed", subs
    if len(kinds) == 1:
        return next(iter(kinds)), []
    return "unknown", []


# ---------------------------------------------------------------- 候选
def build_groups(rows):
    """教训键 → 行列表（v2：每行恰一键——显式引用跟根，否则自身成键）。"""
    groups = OrderedDict()
    for r in rows:
        groups.setdefault(r["key"], []).append(r)
    return groups


# ---------------------------------------------------------------- v5 否定线程
def tag_roles(rows):
    r"""全量行打标（--since 过滤之前）：引用目标、否定线程、六种角色、涉及教训。

    - 引用目标＝类型列引用的那一行（prev→上一数据行；line→该行；self→无；
      引用的行不存在（含首条数据行写「上一行」）→ 无）。
    - 否定线程＝一组行号：起点是全部否定行（①否定了账本内某行 ②无行引用＝外部条款
      ③写了行引用但目标不存在），再反复把「引用目标已在线程里」的行收进来。
    - 角色（每行一种）：L 教训行（不在线程里）；D 直指否定行（否定行，引用目标存在
      且不在线程里）；C 链上否定行（引用目标在线程里）；S 跟随行（在线程里但不是
      否定行）；X 外部条款否定行（类型列没有行引用）；Z 悬空否定行（写了行引用但
      目标不存在）。
    - 涉及教训：D 行都涉及；C/S 行当其引用目标是 D 行、或是涉及教训的 C/S 行时涉及
      （递归；成环按不涉及算）。"""
    by_line = {r["line"]: r for r in rows}
    for r in rows:
        mode, payload = r["ref"]
        if mode == "prev":
            r["ref_target"] = by_line.get(r["prev_line"]) if r["prev_line"] is not None else None
        elif mode == "line":
            r["ref_target"] = by_line.get(payload)
        else:
            r["ref_target"] = None
        r["is_neg"] = "否定" in r["type"]
    thread = set(r["line"] for r in rows if r["is_neg"])
    changed = True
    while changed:
        changed = False
        for r in rows:
            if r["line"] in thread:
                continue
            t = r["ref_target"]
            if t is not None and t["line"] in thread:
                thread.add(r["line"])
                changed = True
    for r in rows:
        if not r["is_neg"]:
            r["role"] = "S" if r["line"] in thread else "L"
            continue
        t = r["ref_target"]
        if r["ref"][0] == "self":
            r["role"] = "X"
        elif t is None:
            r["role"] = "Z"
        elif t["line"] in thread:
            r["role"] = "C"
        else:
            r["role"] = "D"

    def involve(r, visiting):
        if r["role"] == "D":
            return True
        if r["role"] in ("C", "S"):
            t = r["ref_target"]
            if t is None:
                return False
            if t["role"] == "D":
                return True
            if t["role"] in ("C", "S") and t["line"] not in visiting:
                return involve(t, visiting | {t["line"]})
        return False

    for r in rows:
        r["involve"] = involve(r, {r["line"]})


def quiet_row(r):
    r"""安静：状态是已退役的行；已升格的 C 行且它否定的那行已退役。"""
    if r["kind"] == "已退役":
        return True
    if r["role"] == "C" and r["kind"] == "已升格":
        t = r["ref_target"]
        if t is not None and t["kind"] == "已退役":
            return True
    return False


def promotion_candidates(groups, analysis):
    """v5：实证＝教训行（角色 L）里状态纯「待证」的行；C/S/X/Z 一律不算实证、
    也不算「该教训已升格」。成候选：没有未撤回的 D 行、否定线程无待裁行、
    教训行里没有已升格行、纯待证 ≥2 行、独立实证（(日期,线/仓) 去重）≥2。
    mixed 行不计入（先经人工拆分，拆出的独立行下轮巡检自然计入）。不成候选的判语同时印待证数与独立实证数。"""
    out = []
    for key in groups:
        a = analysis[key]
        if a["active_d"] or a["pending"]:
            continue
        if any(r["kind"] == "已升格" for r in a["lessons"]):
            continue
        pending = [r for r in a["lessons"] if r["kind"] == "待证"]
        indep = {(r["date"], r["repo"]) for r in pending}
        if len(pending) >= 2 and len(indep) >= 2:
            out.append((key, pending))
    return sorted(out, key=lambda t: int(t[0][1:]))


def negation_target(type_cell):
    """「否定」之后的首个落点线索（P#N / 裸 #N）→ (mode, desc)；无 → ("unparsed", 原因)。"""
    after = type_cell.split("否定", 1)[1]
    m = REF_RE.search(after)
    if m:
        if m.group(1):
            return ("clause", "%s #%s" % (m.group(1), m.group(2)))
        return ("clause", "#%s" % m.group(3))
    return ("unparsed", "否定后无条款号/行号目标，需人工判")


def chain_influence(c, grp):
    r"""链上否定行 c（否定的行 t）的影响，返回 (影响文案, t)。"""
    t = c["ref_target"]
    if c["kind"] == "已退役":
        return ("无（链上否定行已退役）", t)
    if not c["involve"]:
        if t is not None and t["role"] == "X":
            return ("无（否定的是外部条款否定行，不涉及教训；需人工判）", t)
        if t is not None and t["role"] == "Z":
            return ("无（被否定的行目标不存在，不涉及教训；需人工判）", t)
        return ("无（不涉及教训行；需人工判）", t)
    if c["kind"] == "已升格":
        if t is not None and t["kind"] == "已退役":
            return ("无（被否定的行已退役）", t)
        d_cands = [x for x in grp
                   if x["role"] == "C" and x["ref_target"] is c
                   and x["kind"] not in ("已退役", "已升格")]
        if d_cands:
            d = min(d_cands, key=lambda x: x["line"])
            return ("无（行 %d 又被行 %d 待证否定，先裁行 %d）" % (c["line"], d["line"], d["line"]), t)
        return ("出工单（行 %d 状态改已退役）" % t["line"], t)
    if t is not None and t["kind"] == "已升格":
        return ("拦下执行（行 %d 的否决被质疑，先裁行 %d）" % (t["line"], c["line"]), t)
    if t is not None and t["kind"] == "已退役":
        return ("待裁（被否定的行 %d 已撤回，本行已无否定对象；拦下候选升格，人工定去留）" % t["line"], t)
    return ("无（被否定的行本身未裁）", t)


def analyze_groups(groups):
    r"""v5 组内判定（组＝过滤后的行；角色/目标/涉及来自全量打标）。

    - 「未撤回的 D 行」＝状态不是纯已退役的 D 行；否定线程有待裁行＝涉及教训的
      非教训行非空且其中有不安静的行；涉及教训的行集为空 → 不进任何否定小节。
    - 整组落桶（涉及教训的行集非空时按优先序）：
      1. 有任一 C 行的影响不以「无」开头 → chain（否定链待裁）；
      2. 有未撤回 D 行且教训行里有已升格行 → retire（候选退役）；
      3. 教训行非空且全部已退役 → settled（否定已裁定）；
      4. 有 D 行已升格且教训行非空 → neg_promoted（否定已升格）；
      5. 有 D 行、全部已撤回、涉及教训的行全部安静 → withdrawn（否定已退役）；
      6. 其余 → blocked（否定拦下）。
    - 暂缓执行：有 C 行未退役、未升格、涉及教训、且它否定的行已升格 → 整组不出工单。
    返回 OrderedDict：键 → 判定所需全部行集与桶。"""
    out = OrderedDict()
    for key, grp in groups.items():
        lessons = [r for r in grp if r["role"] == "L"]
        d_rows = [r for r in grp if r["role"] == "D"]
        c_rows = [r for r in grp if r["role"] == "C"]
        s_rows = [r for r in grp if r["role"] == "S"]
        involved = [r for r in grp if r["role"] != "L" and r["involve"]]
        pending = bool(involved) and any(not quiet_row(r) for r in involved)
        influences = [(c, chain_influence(c, grp)) for c in c_rows]
        active_d = [r for r in d_rows if r["kind"] != "已退役"]
        promoted_d = [r for r in d_rows if r["kind"] == "已升格"]
        bucket = None
        if involved:
            if any(not inf.startswith("无") for _c, (inf, _t) in influences):
                bucket = "chain"
            elif active_d and any(r["kind"] == "已升格" for r in lessons):
                bucket = "retire"
            elif lessons and all(r["kind"] == "已退役" for r in lessons):
                bucket = "settled"
            elif promoted_d and lessons:
                bucket = "neg_promoted"
            elif d_rows and not active_d and all(quiet_row(r) for r in involved):
                bucket = "withdrawn"
            else:
                bucket = "blocked"
        suspend = any(
            c["kind"] not in ("已退役", "已升格") and c["involve"]
            and c["ref_target"] is not None and c["ref_target"]["kind"] == "已升格"
            for c in c_rows)
        out[key] = {
            "lessons": lessons, "d": d_rows, "c": c_rows, "s": s_rows,
            "x": [r for r in grp if r["role"] == "X"], "z": [r for r in grp if r["role"] == "Z"],
            "active_d": active_d, "promoted_d": promoted_d,
            "withdrawn_d": [r for r in d_rows if r["kind"] == "已退役"],
            "involved": involved, "pending": pending,
            "influences": influences, "bucket": bucket, "suspend": suspend,
        }
    return out


def map_landing(texts):
    """合入工单落点映射（按任务书规则顺序，先中先得）。"""
    joined = " ".join(texts)
    ds = sorted({"D%s" % d for d in D_DIM_RE.findall(joined)}, key=lambda s: int(s[1:]))
    if ds:
        return "AGENT-METHODOLOGY.md §2 %s 小节 ＋ skills/agent-methodology/references/design-space.md" % "、".join(ds)
    if "反模式" in joined:
        return "AGENT-METHODOLOGY.md §4 ＋ antipatterns.md"
    if "审计" in joined or "派发" in joined or "模板" in joined:
        return "skills/agent-project-audit"
    return "AGENT-METHODOLOGY.md §1／§5 待人工归位"


# ---------------------------------------------------------------- 同落点聚类
def hint_sort_key(h):
    """聚类排序：D 维（数值序）→ P#N → 关键词（定义序）→ 裸 #N。"""
    if h.startswith("D") and h[1:].isdigit():
        return (0, int(h[1:]), h)
    if re.fullmatch(r"P\d+ #\d+", h):
        return (1, int(h.split()[0][1:]), h)
    if h in LANDING_HINT_KEYWORDS:
        return (2, LANDING_HINT_KEYWORDS.index(h), h)
    return (3, 0, h)


def landing_clusters(rows):
    """落点线索（类型列＋建议落点列的 P#N / D 维 / 关键词）→ {线索: {教训键: [行]}}。
    只保留 ≥2 个不同教训键的聚类——供人工发现疑似重复，不是候选。"""
    clusters = OrderedDict()
    for r in rows:
        text = r["type"] + "；" + r["landing"]
        hints = []
        for m in REF_RE.finditer(text):
            h = ("P%s #%s" % (m.group(1), m.group(2))) if m.group(1) else ("#%s" % m.group(3))
            if h not in hints:
                hints.append(h)
        for d in D_DIM_RE.findall(text):
            h = "D%s" % d
            if h not in hints:
                hints.append(h)
        for kw in LANDING_HINT_KEYWORDS:
            if kw in text and kw not in hints:
                hints.append(kw)
        for h in hints:
            clusters.setdefault(h, OrderedDict()).setdefault(r["key"], []).append(r)
    return OrderedDict((h, keys) for h, keys in sorted(clusters.items(), key=lambda kv: hint_sort_key(kv[0]))
                       if len(keys) >= 2)


# ---------------------------------------------------------------- 报告
def lesson50(r):
    """教训一句话超 50 字截到 50 字再加 …。"""
    return r["lesson"][:50] + ("…" if len(r["lesson"]) > 50 else "")


def neg_row_line(r):
    """否定行行：`- 否定行：行 n(状态) ｜ 日期 ｜ 线/仓 ｜ 类型：<类型列> ｜ 教训：<教训>`。"""
    return "- 否定行：行 %d(%s) ｜ %s ｜ %s ｜ 类型：%s ｜ 教训：%s" % (
        r["line"], r["kind"], r["date"].isoformat(), r["repo"], r["type"], lesson50(r))


def follower_text(s_rows):
    """跟随行列表：`行 n(状态，跟行 m)`、顿号连接。"""
    return "、".join("行 %d(%s，跟行 %d)" % (r["line"], r["kind"], r["ref_target"]["line"])
                     for r in s_rows)


def chain_row_text(c, inf):
    """链上行文：`链上否定行：行 c(状态) → 行 t(状态[，外部条款否定｜，否定行的跟随行]) ｜ … ｜ 影响：<影响>`。"""
    t = c["ref_target"]
    suffix = ""
    if t["role"] == "X":
        suffix = "，外部条款否定"
    elif t["role"] == "S":
        suffix = "，否定行的跟随行"
    return ("链上否定行：行 %d(%s) → 行 %d(%s%s) ｜ %s ｜ %s ｜ 类型：%s ｜ 教训：%s ｜ 影响：%s"
            % (c["line"], c["kind"], t["line"], t["kind"], suffix,
               c["date"].isoformat(), c["repo"], c["type"], lesson50(c), inf))


def group_reasoning(rows, groups, promos, analysis):
    """归组与判定推理：逐条列出显式引用行的挂键、组构成与成/不成候选的判定＋指针。"""
    promo_keys = {k for k, _ in promos}
    self_n = sum(1 for r in rows if r["ref"][0] == "self")
    L = ["- 其余 %d 行类型列无显式行引用 → 各自自身成键 `L<行号>`（`P\\d+ #N`/`D\\d+`/关键词仅落点线索，不参与归键）。" % self_n]
    for r in rows:
        mode, payload = r["ref"]
        if mode == "self":
            continue
        if mode == "prev":
            target_desc = "上一数据行（行 %s）" % (r["prev_line"] if r["prev_line"] is not None else "缺失")
        else:
            target_desc = "行 %d" % payload
        key = r["key"]
        grp = groups.get(key, [])
        comp = "、".join("行 %d(%s)" % (x["line"], x["kind"]) for x in grp)
        a = analysis[key]
        pend = [x for x in a["lessons"] if x["kind"] == "待证"]
        indep = {(x["date"], x["repo"]) for x in pend}
        if key in promo_keys:
            verdict = "→ **成候选**（纯待证 %d 行、独立实证 %d）" % (len(pend), len(indep))
        elif a["lessons"] and a["pending"]:
            if a["active_d"]:
                verdict = "→ 不成候选（组内有未撤回否定行 → 不成候选）"
            else:
                verdict = "→ 不成候选（否定线程有待裁行 → 不成候选）"
        elif any(x["kind"] == "已升格" for x in a["lessons"]):
            verdict = "→ 不成候选（该教训已升格，无需再升）"
        else:
            verdict = "→ 不成候选（纯待证=%d，独立实证 %d）" % (len(pend), len(indep))
        bucket = a["bucket"]
        if bucket == "chain":
            ptr = "；否定链待裁 → 见「否定链待裁」"
        elif bucket == "retire":
            ptr = "；教训行已升格 → 见候选退役"
        elif bucket == "settled":
            ptr = "；教训行均已退役 → 见否定已裁定"
        elif bucket == "neg_promoted":
            ptr = "；否定行已升格 → 见「否定已升格」"
        elif bucket == "withdrawn":
            ptr = "；否定行已撤回，不拦 → 见「否定已退役」"
        elif bucket == "blocked":
            ptr = "；否定待证未裁 → 见否定拦下" if a["active_d"] else "；否定线程有待裁行 → 见否定拦下"
        elif a["x"]:
            ptr = "；外部条款否定 → 见「外部条款否定」"
        elif a["z"]:
            ptr = "；悬空否定 → 见「外部条款否定」"
        else:
            ptr = ""
        L.append("- 行 %d 类型「%s」→ 挂键 %s（%s）；组 %s＝{%s}；%s%s"
                 % (r["line"], r["type"], key, target_desc, key, comp, verdict, ptr))
    return L


def build_report(rows, anomalies, args, src_total):
    stats = {k: 0 for k in list(STATUS_KINDS) + ["mixed", "unknown"]}
    for r in rows:
        stats[r["kind"]] += 1
    tot = len(rows) + len(anomalies)
    groups = build_groups(rows)
    analysis = analyze_groups(groups)
    promos = promotion_candidates(groups, analysis)
    bucket_keys = OrderedDict(
        (b, sorted((k for k, a in analysis.items() if a["bucket"] == b), key=lambda k: int(k[1:])))
        for b in ("retire", "settled", "neg_promoted", "chain", "withdrawn", "blocked"))
    ext_rows = [r for r in rows if r["role"] in ("X", "Z")]
    mixed_rows = [r for r in rows if r["kind"] == "mixed"]
    clusters = landing_clusters(rows)
    L = []
    L.append("# FEEDBACK 巡检报告（升格/退役候选）")
    L.append("")
    L.append("> 巡检报告制：本文件只列候选与工单，不合入任何账本/主文档/skill；是否真升格/退役由会话裁定后人工执行。")
    L.append("> 归组规则 v2：教训身份只认类型列显式引用（修正上一行/否定上一行/再证|扩展|修正|否定 行 N/再证 第 N 行/再证 L N）；落点线索只做聚类与工单映射。")
    L.append("")
    L.append("## 1. 统计")
    L.append("")
    L.append("TOT=%d ｜ 待证=%d ｜ 已升格=%d ｜ 已退役=%d ｜ mixed=%d ｜ unknown=%d ｜ 格式异常=%d"
             % (tot, stats["待证"], stats["已升格"], stats["已退役"], stats["mixed"], stats["unknown"], len(anomalies)))
    L.append("")
    L.append("（TOT = 解析成功 %d ＋ 格式异常 %d；--since 过滤：%s）"
             % (len(rows), len(anomalies), args.since or "无"))
    if anomalies:
        for lineno, reason, raw in anomalies:
            L.append("- 格式异常 行 %d：%s ｜ %s" % (lineno, reason, raw[:60]))
    L.append("")
    L.append("## 2. 候选升格（同教训键 ≥2 次独立实证；独立＝日期或线/仓不同；mixed 不计）")
    L.append("")
    if promos:
        for key, pending in promos:
            L.append("### 教训 %s — %d 条独立待证" % (key, len({(r["date"], r["repo"]) for r in pending})))
            for r in pending:
                L.append("- 行 %d ｜ %s ｜ %s ｜ 落点：%s" % (r["line"], r["date"].isoformat(), r["repo"], r["landing"]))
            L.append("")
        L.append("**归组与判定推理**：")
        L.extend(group_reasoning(rows, groups, promos, analysis))
        L.append("")
    else:
        L.append("（无）")
        L.append("")
        L.append("**归组与判定推理**：")
        L.extend(group_reasoning(rows, groups, promos, analysis))
        L.append("")
    def flat_group(key, kind):
        """§3 平铺小节（候选退役／否定已裁定／否定已升格／否定已退役／否定拦下）：每组以 `### 教训 <键>` 组头开头。"""
        a = analysis[key]
        L.append("### 教训 %s" % key)
        top = a["d"] if kind == "withdrawn" else a["active_d"]
        for r in top:
            L.append(neg_row_line(r))
        if kind == "retire":
            for r in [x for x in a["lessons"] if x["kind"] == "已升格"]:
                L.append("- 既有已升格行：行 %d ｜ %s ｜ %s" % (r["line"], r["date"].isoformat(), r["repo"]))
        if kind != "withdrawn" and a["withdrawn_d"]:
            L.append("  - 已撤回的否定行（不拦）：%s"
                     % "、".join("行 %d(%s)" % (r["line"], r["kind"]) for r in a["withdrawn_d"]))
        if a["s"]:
            L.append("  - 否定行的跟随行（随否定行走，不算教训实证）：%s" % follower_text(a["s"]))
        for c, (inf, _t) in a["influences"]:
            if inf.startswith("无"):
                L.append("  - " + chain_row_text(c, inf))
        rest = a["lessons"] if kind != "retire" else [x for x in a["lessons"] if x["kind"] != "已升格"]
        L.append("  - 组 %s 其余行：%s" % (key, "、".join("行 %d(%s)" % (x["line"], x["kind"]) for x in rest) or "（无）"))
        L.append("")

    def chain_group(key):
        """§3「否定链待裁」小节（b 式：教训行／否定行／跟随行／全部链上否定行顶格；每组以组头开头）。"""
        a = analysis[key]
        L.append("### 教训 %s" % key)
        L.append("- 本轮不出教训工单：先裁否定链")
        L.append("- 教训行：%s" % ("、".join("行 %d(%s)" % (x["line"], x["kind"]) for x in a["lessons"]) or "（无）"))
        for r in a["active_d"]:
            L.append(neg_row_line(r))
        if a["withdrawn_d"]:
            L.append("  - 已撤回的否定行（不拦）：%s"
                     % "、".join("行 %d(%s)" % (r["line"], r["kind"]) for r in a["withdrawn_d"]))
        if a["s"]:
            L.append("- 否定行的跟随行（随否定行走，不算教训实证）：%s" % follower_text(a["s"]))
        for c, (inf, _t) in a["influences"]:
            L.append("- " + chain_row_text(c, inf))
        L.append("")

    L.append("## 3. 候选退役（一次否定即降级；否定目标须为账本内教训键）")
    L.append("")
    if bucket_keys["retire"]:
        for key in bucket_keys["retire"]:
            flat_group(key, "retire")
    else:
        L.append("（无）")
        L.append("")
    L.append("### 否定已裁定（教训行均已退役：留档，无需再判）")
    L.append("")
    if bucket_keys["settled"]:
        for key in bucket_keys["settled"]:
            flat_group(key, "settled")
    else:
        L.append("（无）")
        L.append("")
    L.append("### 否定已升格（否决成立；教训未升格：工单＝教训行状态改已退役）")
    L.append("")
    if bucket_keys["neg_promoted"]:
        for key in bucket_keys["neg_promoted"]:
            flat_group(key, "neg_promoted")
    else:
        L.append("（无）")
        L.append("")
    L.append("### 否定链待裁（否定行指向否定行或它的跟随行：教训工单暂不出，先裁否定链）")
    L.append("")
    if bucket_keys["chain"]:
        for key in bucket_keys["chain"]:
            chain_group(key)
    else:
        L.append("（无）")
        L.append("")
    L.append("### 否定已退役（否定无效；教训按其余行重判，见第 2 节）")
    L.append("")
    if bucket_keys["withdrawn"]:
        for key in bucket_keys["withdrawn"]:
            flat_group(key, "withdrawn")
    else:
        L.append("（无）")
        L.append("")
    L.append("### 否定拦下（否定待证、教训未升格：需人工判）")
    L.append("")
    if bucket_keys["blocked"]:
        for key in bucket_keys["blocked"]:
            flat_group(key, "blocked")
    else:
        L.append("（无）")
        L.append("")
    L.append("### 外部条款否定（目标是卡条款 `P\\d+ #N`/`#N` 或无法解析，需人工判，不与账本教训混算）")
    L.append("")
    if ext_rows:
        for r in ext_rows:
            if r["role"] == "X":
                _tm, desc = negation_target(r["type"])
            elif r["ref"][0] == "line":
                desc = "行 %d 不存在" % r["ref"][1]
            else:
                desc = "上一行缺失"
            L.append("- 行 %d ｜ %s ｜ %s ｜ 类型：%s ｜ 目标：%s ｜ 键：%s"
                     % (r["line"], r["date"].isoformat(), r["repo"], r["type"], desc, r["key"]))
            followers = [x for x in rows if x["ref_target"] is r]
            if followers:
                L.append("  - 跟随本行的行：%s" % "、".join(
                    "行 %d(%s%s)" % (x["line"], x["kind"], "，否定本行" if x["is_neg"] else "")
                    for x in followers))
        L.append("")
    else:
        L.append("（无）")
        L.append("")
    L.append("## 4. mixed 需人工拆分（子状态分别列出）")
    L.append("")
    if mixed_rows:
        for r in mixed_rows:
            L.append("- 行 %d ｜ %s ｜ %s" % (r["line"], r["date"].isoformat(), r["repo"]))
            for part, kinds in r["sub"]:
                L.append("  - 子状态[%s]：%s" % (kinds, part))
            L.append("")
    else:
        L.append("（无）")
        L.append("")
    L.append("## 5. 同落点聚类（不同教训共用落点线索——供人工发现疑似重复，**不是候选**）")
    L.append("")
    if clusters:
        for hint, keys in clusters.items():
            flat = [r for grp_rows in keys.values() for r in grp_rows]
            key_list = "、".join(keys.keys())
            L.append("- **%s**（%d 行，%d 个不同教训键：%s）" % (hint, len(flat), len(keys), key_list))
            for key, grp_rows in keys.items():
                for r in grp_rows:
                    lesson = r["lesson"][:50] + ("…" if len(r["lesson"]) > 50 else "")
                    L.append("  - %s ｜ 行 %d ｜ %s ｜ %s" % (key, r["line"], r["date"].isoformat(), lesson))
            L.append("")
    else:
        L.append("（无 ≥2 个不同教训键共用落点线索的聚类）")
        L.append("")
    L.append("## 6. 合入工单（候选 → 落点映射）")
    L.append("")
    chain_orders = []
    for key in bucket_keys["chain"]:
        a = analysis[key]
        if a["suspend"]:
            continue                     # 待证否定行质疑已升格的否定行 → 整组不出工单
        for c, (inf, t) in a["influences"]:
            if inf.startswith("出工单"):
                chain_orders.append(
                    "- [改状态] 行 %d → 账本该行状态改已退役（行 %d 的否定已升格；行 %d 是否定线程里的行"
                    "（不是教训行）；教训行不动，改完后下一轮重判）" % (t["line"], c["line"], t["line"]))
    if promos or bucket_keys["retire"] or bucket_keys["neg_promoted"] or chain_orders:
        for key, pending in promos:
            L.append("- [升格] %s → %s（证据行 %s）"
                     % (key, map_landing([r["landing"] for r in pending]),
                        "+".join(str(r["line"]) for r in pending)))
        for key in bucket_keys["retire"]:
            a = analysis[key]
            prom = [x for x in a["lessons"] if x["kind"] == "已升格"]
            L.append("- [退役] %s → %s（否定行 %s；既有升格行 %s；执行＝状态改已退役＋主文档条款移除留档）"
                     % (key, map_landing([r["landing"] for r in a["active_d"] + prom]),
                        "+".join(str(r["line"]) for r in a["active_d"]),
                        "+".join(str(r["line"]) for r in prom)))
        for key in bucket_keys["neg_promoted"]:
            L.append("- [改状态] %s → 账本教训行状态改已退役（否定行 %s；否决成立；主文档无对应条款，无需改）"
                     % (key, "+".join(str(r["line"]) for r in analysis[key]["promoted_d"])))
        L.extend(chain_orders)
    else:
        L.append("（无候选，无工单）")
    L.append("")
    L.append("## 7. 升格记录去向（由会话执行）")
    L.append("")
    if promos or bucket_keys["retire"]:
        for key, _pending in promos:
            L.append("- [升格] %s → 账本状态列改已升格＋主文档 CHANGELOG 一行＋对应 reference 重拷" % key)
        for key in bucket_keys["retire"]:
            L.append("- [退役] %s → 账本状态列改已退役＋主文档条款移除留档" % key)
    else:
        L.append("（无）")
    L.append("")
    L.append("## 8. 巡检时间与参数")
    L.append("")
    L.append("- 巡检时间：%s" % datetime.now().isoformat(timespec="seconds"))
    L.append("- 账本：%s（表头后遇到数据行 %d，格式异常 %d）" % (args.feedback, src_total, len(anomalies)))
    L.append("- --since：%s" % (args.since or "无"))
    L.append("- 模式：%s" % ("--apply（原子写 %s：tmp + os.replace）" % args.out if args.apply else "dry-run（仅 stdout，零写入）"))
    L.append("- 归组规则：v2（教训身份＝类型列显式引用；落点线索仅同落点聚类/工单映射）")
    L.append("- 否定终态规则：v5（直指否定行：未撤回＋教训行有已升格→候选退役；教训行均已退役→否定已裁定；否定行已升格而教训未升格→否定已升格；否定行全已撤回且否定线程无待裁行→否定已退役、不拦；其余→否定拦下。链上否定行（否定行指向否定线程里的行）与否定行的跟随行不算教训实证、不计「该教训已升格」；链上否定行已升格且未被待证行质疑→只出「否定行改已退役」工单、教训工单暂不出；待证否定行质疑已升格的否定行→不出任何工单，先裁否定链；悬空否定行（目标行不存在）只列外部条款否定、不进判定）")
    L.append("- 巡检者：tools/feedback_patrol.py（报告制，不改账本/主文档/skill）")
    L.append("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description="FEEDBACK 自进化回流账本巡检（报告制）")
    ap.add_argument("--feedback", default=DEFAULT_FEEDBACK, help="账本路径（默认 FEEDBACK.md）")
    ap.add_argument("--out", default=DEFAULT_OUT, help="--apply 时报告输出路径")
    ap.add_argument("--apply", action="store_true", help="写报告文件（默认 dry-run 打印 stdout）")
    ap.add_argument("--since", default=None, help="只统计日期 ≥ YYYY-MM-DD 的行")
    args = ap.parse_args()

    rows, anomalies = parse_feedback(args.feedback)
    tag_roles(rows)                     # v5：全量行打标（--since 过滤之前）
    src_total = len(rows) + len(anomalies)
    if args.since:
        try:
            since = date.fromisoformat(args.since)
        except ValueError:
            sys.exit("ERROR: --since 日期不合法：%r" % args.since)
        rows = [r for r in rows if r["date"] >= since]

    report = build_report(rows, anomalies, args, src_total)
    if args.apply:
        out_dir = os.path.dirname(os.path.abspath(args.out)) or "."
        os.makedirs(out_dir, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix=".feedback_patrol-", dir=out_dir)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(report)
                f.flush()
                os.fsync(f.fileno())
            os.chmod(tmp, 0o644)  # mkstemp 默认 0600，放宽为常规报告可读
            os.replace(tmp, args.out)  # 原子写：同目录 tmp + rename
        except BaseException:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise
        print("[--apply] 报告已写：%s（%d 字节）" % (args.out, os.path.getsize(args.out)))
    else:
        print(report)


if __name__ == "__main__":
    main()
