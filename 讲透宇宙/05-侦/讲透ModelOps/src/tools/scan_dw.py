#!/usr/bin/env python3
# scan_dw.py — model-ops 阶段 A · W2-B DeepWiki/图谱索引
# 输出: _raw/dw-index.tsv (slug/unit_dir/index_path/source, slug 小写为比较键)
#       _raw/dw-name-hits.tsv (seed/hints 名字的近似命中, 非权威)
#       _raw/graphs.tsv (graph_path/bytes/mtime) + _raw/dw-noslug.txt (抽不出/被护栏丢弃, 带原因)
# 来源优先: 讲透总索引-deepwiki检索表.md 主表 (source=table) > INDEX.md 头部解析 (source=index)
# 护栏 (2026-11-27 主会话钉版): slug 格式非法或 owner ∈ 停用词(ci/actions/workflows/blob/
#   tree/releases/issues/tags/commit) → 丢弃并记 dw-noslug; 表列坏值(CI/CD、?) 先单元内链接
#   解析 (table|from_unit_link), 解不出用别名 (alias_unverified), 再解不出丢弃。
import os, re, subprocess, sys, time
from collections import OrderedDict

M = "/usr-data/data2/aiplus/model-ops"
RAW = f"{M}/_raw"
W4A = "~/ai/work4ai"
UNI = f"{W4A}/讲透宇宙"
TABLE = f"{W4A}/讲透总索引-deepwiki检索表.md"
NICE = ["ionice", "-c3", "nice", "-n", "19"]

SLUG = r"[A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+"
RE_TBL = re.compile(r"^\|[^|]+\|\s*\[[^\]]*\]\(([^)]+)\)\s*\|\s*([^|]*?)\s*\|")
RE_HDR = re.compile(r"^#\s*DeepWiki\s+索引\s*[—–-]\s*(" + SLUG + r")\s*$")
RE_SRC = re.compile(r"deepwiki\.com/(" + SLUG + r")")
RE_GH = re.compile(r"github\.com/(" + SLUG + r")")
# 表 slug 列坏值（CI/CD、?）的兜底别名 —— 仅线索，未核实（source=alias_unverified）
ALIASES = {
    "transformers": "huggingface/transformers",
    "triton": "triton-lang/triton",
    "tvm": "apache/tvm",
    "transformerlens": "TransformerLensOrg/TransformerLens",
    "ktransformers": "kvcache-ai/ktransformers",
    "llamafile": "Mozilla-Org/llamafile",
    "localdeepresearch": "langfuse-ai/local-deep-research",
}
STOP_OWNERS = {"ci", "actions", "workflows", "blob", "tree",
               "releases", "issues", "tags", "commit"}


def slug_ok(s):
    if not s or not re.fullmatch(r"[A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+", s):
        return False
    return s.split("/")[0].lower() not in STOP_OWNERS


def resolve_from_unit(unit_dir, index_path):
    """坏表行 → 单元内权威 slug：INDEX 头部（deepwiki.com 来源行 / github 链接），次单元 README github 链接"""
    if os.path.isfile(index_path):
        s = extract_slug(index_path)
        if slug_ok(s):
            return s
        try:
            head = open(index_path, errors="replace").read(4000)
        except OSError:
            head = ""
        for m in RE_GH.finditer(head):
            if slug_ok(m.group(1)):
                return m.group(1)
    rp = os.path.join(unit_dir, "README.md")
    if os.path.isfile(rp):
        try:
            head = open(rp, errors="replace").read(4000)
        except OSError:
            head = ""
        for m in RE_GH.finditer(head):
            if slug_ok(m.group(1)):
                return m.group(1)
    return ""


def parse_table():
    """检索表主表 → {index_path: (slug_l, unit_dir, source_marker)}；只认 deepwiki/INDEX.md 链接"""
    out, missing, dropped = OrderedDict(), [], []
    for line in open(TABLE):
        m = RE_TBL.match(line)
        if not m:
            continue
        rel, col3 = m.group(1), m.group(2).strip()
        if not rel.endswith("deepwiki/INDEX.md"):
            continue
        ip = os.path.join(W4A, rel)
        ud = os.path.dirname(os.path.dirname(ip))
        if ip in out:          # 同一 INDEX 多行 → 保留首个
            continue
        if not os.path.isfile(ip):   # ip 是 INDEX.md 文件不是目录
            missing.append(ip)
        if slug_ok(col3):
            out[ip] = (col3.lower(), ud, "table")
            continue
        s = resolve_from_unit(ud, ip) if os.path.isdir(ud) else ""
        if s:
            out[ip] = (s.lower(), ud, "table|from_unit_link")
            print(f"[table-fix] {os.path.basename(ud)}: 表值={col3!r} → {s} (from_unit_link)")
        else:
            key = os.path.basename(ud.rstrip("/"))
            key = key[2:] if key.startswith("讲透") else key
            a = ALIASES.get(key.lower(), "")
            if a:
                out[ip] = (a.lower(), ud, "alias_unverified")
                print(f"[table-fix] {os.path.basename(ud)}: 表值={col3!r} → {a} (alias_unverified)")
            else:
                dropped.append((ip, f"table_slug_bad:{col3!r}"))
    return out, missing, dropped


def scan_indexes():
    cmd = NICE + ["find", UNI, "-maxdepth", "7", "-path", "*deepwiki*", "-name", "INDEX.md", "-print"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1200)
    return sorted(r.stdout.splitlines())


def extract_slug(index_path):
    try:
        with open(index_path, errors="replace") as f:
            for i, line in enumerate(f):
                if i >= 8:
                    break
                m = RE_HDR.match(line.strip())
                if m and slug_ok(m.group(1)):
                    return m.group(1)
                m = RE_SRC.search(line)
                if m and slug_ok(m.group(1)):
                    return m.group(1)
    except OSError:
        pass
    return ""


def read_seed():
    """[(name, match_key, hint_repo_names)] — 近似命中用"""
    hints = {}
    with open(f"{M}/hints.tsv") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            c = line.split("\t")
            hints[c[0]] = [x for x in (c[1].split() if len(c) > 1 else [])
                           if "/" in x and not x.startswith("hf:")]
    rows = []
    with open(f"{M}/seed.tsv") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            cols = line.split("|")
            rows.append((cols[2].strip(), cols[3].strip(), hints.get(cols[2].strip(), [])))
    return rows


def main():
    os.makedirs(RAW, exist_ok=True)
    # --- 1) 权威检索表（含坏表值修复） ---
    table, tbl_missing, tbl_dropped = parse_table()
    print(f"[table] 检索表 deepwiki 行 {len(table)}; 链接指向不存在 {len(tbl_missing)}; "
          f"表值坏且解析失败丢弃 {len(tbl_dropped)}")

    # --- 2) 全量 INDEX 扫描 ---
    idxs = scan_indexes()
    print(f"[find] 讲透宇宙 deepwiki INDEX.md: {len(idxs)}")
    dw = OrderedDict()   # index_path -> (slug_l, unit_dir, source)
    noslug = []
    for ip in idxs:
        ud = os.path.dirname(os.path.dirname(ip))
        if ip in table:
            dw[ip] = (table[ip][0], ud, table[ip][2])
            continue
        s = extract_slug(ip)
        if s:
            dw[ip] = (s.lower(), ud, "index")
        else:
            noslug.append((ip, "no_slug_in_header"))
    for ip, (slug_l, ud, src) in table.items():   # 表内但不在扫描集（含 missing 链接）也保留
        if ip not in dw:
            dw[ip] = (slug_l, ud, src)
    noslug += tbl_dropped
    n_src = {}
    for v in dw.values():
        n_src[v[2]] = n_src.get(v[2], 0) + 1
    print(f"[dw] 总条目 {len(dw)}; source 分布 {n_src}; 抽不出/丢弃 {len(noslug)}")
    with open(f"{RAW}/dw-noslug.txt", "w") as f:
        for ip, why in noslug:
            f.write(f"{ip}\t{why}\n")
    with open(f"{RAW}/dw-index.tsv.tmp", "w") as f:
        f.write("slug\tunit_dir\tindex_path\tsource\n")
        for ip, (slug_l, ud, src) in sorted(dw.items(), key=lambda kv: (kv[1][0], kv[0])):
            f.write("\t".join([slug_l, ud, ip, src]) + "\n")
    os.replace(f"{RAW}/dw-index.tsv.tmp", f"{RAW}/dw-index.tsv")

    # --- 3) seed/hints 近似命中 ---
    by_unit, by_rname = {}, {}
    for ip, (slug_l, ud, src) in dw.items():
        ub = os.path.basename(ud.rstrip("/"))
        if ub.startswith("讲透"):
            by_unit.setdefault(ub[2:].lower(), []).append(slug_l)
        by_rname.setdefault(slug_l.split("/")[1], []).append(slug_l)
    seed = read_seed()
    n_hit = 0
    with open(f"{RAW}/dw-name-hits.tsv", "w") as f:
        f.write("name\tmatch_key\thint_repos\tdw_hits\n")
        for name, mk, hrs in seed:
            hits = []
            for key in [name.lower()] + ([mk.lower()] if mk and mk != "-" else []) \
                      + [h.rsplit("/", 1)[1].lower() for h in hrs]:
                hits += by_unit.get(key, []) or by_rname.get(key, [])
            hits = sorted(set(hits))
            if hits:
                n_hit += 1
                f.write("\t".join([name, mk, " ".join(hrs), " ".join(hits)]) + "\n")
    print(f"[name-hits] seed 314 行中 {n_hit} 行有近似 dw 命中")

    # --- 4) graphs.tsv: work4ai find + 本地候选仓 .understand-anything ---
    rows = OrderedDict()
    r = subprocess.run(NICE + ["find", W4A, "-maxdepth", "5", "-name", "knowledge-graph.json", "-print"],
                       capture_output=True, text=True, timeout=600)
    n_w4a = 0
    for p in sorted(r.stdout.splitlines()):
        if not p:
            continue
        try:
            st = os.stat(p)
        except OSError:
            continue
        rows[p] = (st.st_size, time.strftime("%F %T", time.localtime(st.st_mtime)))
        n_w4a += 1
    n_repo = 0
    li = f"{M}/local-index.tsv"
    if os.path.exists(li):
        with open(li) as f:
            next(f)
            for line in f:
                c = line.rstrip("\n").split("\t")
                # A.3 候选 = 被 probe 过的行（head_ok 非空）
                if len(c) < 5 or not c[3]:
                    continue
                gp = os.path.join(c[1], ".understand-anything", "knowledge-graph.json")
                if gp in rows or not os.path.isfile(gp):
                    continue
                st = os.stat(gp)
                rows[gp] = (st.st_size, time.strftime("%F %T", time.localtime(st.st_mtime)))
                n_repo += 1
    with open(f"{RAW}/graphs.tsv.tmp", "w") as f:
        f.write("graph_path\tbytes\tmtime\n")
        for p, (b, mt) in sorted(rows.items()):
            f.write(f"{p}\t{b}\t{mt}\n")
    os.replace(f"{RAW}/graphs.tsv.tmp", f"{RAW}/graphs.tsv")
    print(f"[graphs] work4ai find {n_w4a} + 候选仓 .understand-anything {n_repo} = {len(rows)}")
    if tbl_missing:
        print("--- 检索表链接失效 ---")
        for p in tbl_missing[:10]:
            print(f"  {p}")


if __name__ == "__main__":
    main()
