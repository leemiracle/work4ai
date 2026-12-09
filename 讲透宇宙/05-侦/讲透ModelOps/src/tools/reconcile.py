#!/usr/bin/env python3
# reconcile.py — model-ops 阶段 A · W2-C resolved vs 本地仓对账（+可选建链）
# 用法: python3 tools/reconcile.py --resolved resolved.tsv --local local-index.tsv \
#         --dw _raw/dw-index.tsv [--graphs _raw/graphs.tsv] [--repos-root DIR] \
#         [--link | --dry-run] [--out-dir DIR]
# 默认只出报告不建链；--link 才建软链。输出: <out-dir>/link-report.tsv + <out-dir>/worklist-clone.tsv
# 判定规则（TASKBOOK-A §C + 主会话补规）:
#   VERIFIED   origin 归一 == slug；或 == note 里 renamed_from=<候选>（改名链，note 记 old_origin=）
#   RENAME_OK  仓名相同仅 owner 不同——仅 RECONCILE_RENAME_OK=1 时启用（trap origin 永不）；
#              默认只算失败候选（fails 记 name_only，是 trap 再加 name_trap），不建链
#              （主会话 2026-11-27 钉版：Kong/kong、Ascend/Megatron-LM 曾被误验真）
#   FALSE_HIT  origin 归一对不上（同名异物防线：绝不凭"名字像"判真，oxwhirl/smac 类只能 FALSE_HIT）
#   MISSING    无候选 / 候选全 FALSE_HIT / 路径已被更早 slug 占用（note path_taken_by=）
#   NOT_REPO   slug 为空（generic/commercial/hf-only 行）
#   一路径一归属：同一本地路径只归首个验真(VERIFIED/RENAME_OK)的 slug。
import argparse, os, re, subprocess, sys
from collections import OrderedDict

M = "/usr-data/data2/aiplus/model-ops"

# 同名异物陷阱（主会话 2026-11-27 钉版）：这些 origin 出现在候选路径上时
# 只能 FALSE_HIT —— 名称命中永远不构成验真依据，note 加 name_trap 便于主会话盯防。
KNOWN_NAME_TRAPS = {
    "oxwhirl/smac", "openpipe/art", "amruth-sn/kong", "jonathansalwan/triton",
    "druce/rl", "ivanbelenky/rl", "google-deepmind/neptune", "pytorch/rl",
}

SLUG_RE = re.compile(r"^[A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+$")


def norm(u):
    """origin 归一: 去 .git / 剥镜像壳 / 取 github.com owner/name（参考 verify_and_link.py）"""
    u = u.strip().rstrip("/")          # 先去空白与尾斜杠（pytorch/pytorch/ 类）
    u = re.sub(r"\.git$", "", u)
    u = u.rstrip("/")                  # .git 剥掉后可能再露出尾斜杠
    u = re.sub(r"^https?://[^/]+/(?:https?://)?", "", u)
    u = re.sub(r"://", "/", u)
    m = re.search(r"github\.com[:/]([^/]+/[^/?#]+)", u)
    if m:
        return m.group(1)
    u = u.split("?")[0].split("#")[0]
    return u


def git_origin(p):
    try:
        r = subprocess.run(["git", "-C", p, "remote", "get-url", "origin"],
                           capture_output=True, text=True, timeout=30)
        return r.stdout.strip() if r.returncode == 0 else ""
    except Exception:
        return ""


def git_head_ok(p):
    try:
        r = subprocess.run(["git", "-C", p, "rev-parse", "-q", "HEAD"],
                           capture_output=True, text=True, timeout=30)
        return r.returncode == 0
    except Exception:
        return False


def read_tsv(path, n_min=2, n_pad=0):
    rows = []
    dropped = padded = 0
    with open(path) as f:
        header = f.readline().rstrip("\n").split("\t")
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            c = line.split("\t")
            if len(c) < n_min:
                dropped += 1
                continue
            if n_pad and len(c) < n_pad:   # 防御：短行右侧补空列，不静默丢行
                c = c + [""] * (n_pad - len(c))
                padded += 1
            rows.append(c)
    if dropped:
        print(f"[warn] {path}: 列数<{n_min} 丢弃 {dropped} 行", file=sys.stderr)
    if padded:
        print(f"[pad] {path}: {padded} 行不足 {n_pad} 列已右侧补空")
    return header, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--resolved", default=f"{M}/resolved.tsv")
    ap.add_argument("--local", default=f"{M}/local-index.tsv")
    ap.add_argument("--dw", default=f"{M}/_raw/dw-index.tsv")
    ap.add_argument("--graphs", default=f"{M}/_raw/graphs.tsv")
    ap.add_argument("--repos-root", default=f"{M}/repos")
    ap.add_argument("--out-dir", default=".")
    ap.add_argument("--link", action="store_true", help="建软链（默认 dry-run 不建）")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if args.dry_run:
        args.link = False
    os.makedirs(args.out_dir, exist_ok=True)
    mode = "LINK" if args.link else "DRY-RUN"
    rename_ok = os.environ.get("RECONCILE_RENAME_OK") == "1"   # 仓名同仅 owner 异 → RENAME_OK 的开关
    print(f"[mode] {mode}; repos-root={args.repos_root}; out-dir={args.out_dir}; "
          f"RENAME_OK={'on' if rename_ok else 'off(default)'}")

    # --- local-index 索引 ---
    _, lrows = read_tsv(args.local)
    by_hint, by_name = OrderedDict(), OrderedDict()
    li_origin = {}
    for c in lrows:
        hint, path = c[0].strip(), c[1].strip()
        origin = c[2].strip() if len(c) > 2 else ""
        if hint:
            by_hint.setdefault(hint.lower(), []).append(path)
        if path:
            by_name.setdefault(os.path.basename(path.rstrip("/")).lower(), []).append(path)
            li_origin[path] = origin

    # --- dw / graphs 索引 ---
    dw_by_slug = {}
    if os.path.exists(args.dw):
        _, drows = read_tsv(args.dw)
        for c in drows:
            dw_by_slug.setdefault(c[0].strip().lower(), []).append(c[1].strip())
    graph_paths = set()
    if os.path.exists(args.graphs):
        _, grows = read_tsv(args.graphs)
        graph_paths = {c[0].strip() for c in grows}

    # --- resolved 逐行 ---
    _, rrows = read_tsv(args.resolved, n_min=6, n_pad=16)
    used = OrderedDict()   # path -> slug（一路径一归属）
    report, worklist = [], []
    seen_slug = {}
    verified_slugs = set()   # 已验真 slug（VERIFIED/RENAME_OK 登记）——dup 行 MISSING 不再进 worklist
    nstat = {}
    for c in rrows:
        family, name, kind = c[0].strip(), c[2].strip(), c[3].strip()
        slug = c[5].strip()
        note = c[15].strip() if len(c) > 15 else ""
        dup_note = ""
        if slug:
            if slug.lower() in seen_slug:
                dup_note = f"dup_of={seen_slug[slug.lower()]}"
            else:
                seen_slug[slug.lower()] = name

        dw_col, graph_col = "none", "none"
        ren_from, old_n = [], ""
        if not slug:
            status, path, note_out = "NOT_REPO", "", f"slug_empty skip_{kind or 'kind?'}"
        else:
            ren_from = [x.lower() for x in
                        re.findall(r"renamed_from=([^\s;]+)", note.replace(",", " "))]
            hits = dw_by_slug.get(slug.lower())
            if hits:
                dw_col = "EXISTS:" + ";".join(hits[:3])
            # 候选: slug_hint/inventory slug 命中 → 末段名命中
            cands = list(by_hint.get(slug.lower(), []))
            rname = slug.split("/")[-1].lower()
            for p in by_name.get(rname, []):
                if p not in cands:
                    cands.append(p)
            status, path, note_out, vpath = "MISSING", "", "", ""
            fails = []
            for p in cands:
                if not os.path.exists(p):
                    fails.append(f"{p}:gone")
                    continue
                if p in used:
                    fails.append(f"{p}:path_taken_by={used[p]}")
                    continue
                if not git_head_ok(p):
                    fails.append(f"{p}:no_head")
                    continue
                o = li_origin.get(p) or git_origin(p)
                n = norm(o).lower() if o else ""
                if n == slug.lower() or n in ren_from:
                    status, vpath = "VERIFIED", p
                    note_out = f"old_origin={n}" if (n != slug.lower() and n in ren_from) \
                        else f"origin={n}"
                    if n != slug.lower():
                        old_n = n
                    used[p] = slug
                    break
                oname = n.split("/")[-1] if "/" in n else ""
                trap = " name_trap" if n in KNOWN_NAME_TRAPS else ""
                if oname and oname == rname:
                    # 仓名相同仅 owner 不同：默认只算失败候选（name_only）；
                    # 仅 RECONCILE_RENAME_OK=1 才保留 RENAME_OK，且 trap origin 永不 RENAME_OK。
                    if rename_ok and not trap:
                        status, vpath = "RENAME_OK", p
                        note_out = f"origin={n} 转移前旧 slug，不 pull"
                        old_n = n
                        used[p] = slug
                        break
                    fails.append(f"{p}:origin={n} name_only{trap}")
                else:
                    fails.append(f"{p}:origin={n or '无remote'}{trap}")
            if status == "MISSING":
                path = cands[0] if cands else ""
                note_out = "; ".join(fails) if fails else "no_local_candidate"
            else:
                path = vpath
                verified_slugs.add(slug.lower())
                gp = os.path.join(vpath, ".understand-anything", "knowledge-graph.json")
                if gp in graph_paths:
                    graph_col = gp
            if dup_note:
                note_out = (note_out + " " + dup_note).strip()

        # dw 旧名回查：改名仓的 DeepWiki 单元可能挂在旧 slug 名下（主会话 2026-11-27 补规）
        if dw_col == "none" and slug:
            for o in ren_from + ([old_n] if old_n else []):
                if not o or o == slug.lower():
                    continue
                h2 = dw_by_slug.get(o)
                if h2:
                    dw_col = f"EXISTS_OLD:{o}:{h2[0]}"
                    break

        # --- 建链 ---
        if args.link and status in ("VERIFIED", "RENAME_OK"):
            org, nm = slug.split("/")
            dst = os.path.join(args.repos_root, org, nm)
            if os.path.isdir(dst) and not os.path.islink(dst):
                status = "CONFLICT_REAL_DIR"
                note_out += f" dst={dst} 是真实目录，未动"
            else:
                os.makedirs(os.path.join(args.repos_root, org), exist_ok=True)
                try:
                    os.symlink(os.path.abspath(path), dst)
                except FileExistsError:
                    os.unlink(dst)
                    os.symlink(os.path.abspath(path), dst)
                if not git_head_ok(dst):
                    status = "LINK_FAIL"
                    note_out += f" link={dst} rev-parse 复核失败"

        nstat[status] = nstat.get(status, 0) + 1
        report.append([name, slug, status, path, dw_col, graph_col, note_out])
        if status == "MISSING" and slug and slug.lower() not in verified_slugs:
            prio = "core" if kind == "" else "low"
            worklist.append([slug, "depth1", name, family, prio])

    # worklist: slug 去重 + core 在前，组内按 resolved 行序
    seen, wl = set(), []
    for w in worklist:
        if w[0].lower() in seen:
            continue
        seen.add(w[0].lower())
        wl.append(w)
    wl.sort(key=lambda w: 0 if w[4] == "core" else 1)   # stable → 组内保行序

    rp = os.path.join(args.out_dir, "link-report.tsv")
    with open(rp + ".tmp", "w") as f:
        f.write("name\tslug\tstatus\tpath\tdw\tgraph\tnote\n")
        for r in report:
            f.write("\t".join(r) + "\n")
    os.replace(rp + ".tmp", rp)
    wp = os.path.join(args.out_dir, "worklist-clone.tsv")
    with open(wp + ".tmp", "w") as f:
        f.write("slug\tdepth\tname\tfamily\tpriority\n")
        for w in wl:
            f.write("\t".join(w) + "\n")
    os.replace(wp + ".tmp", wp)

    print(f"[stat] {dict(nstat)}  总行 {len(report)}")
    print(f"[worklist] {len(wl)} 行 (core={sum(1 for w in wl if w[4]=='core')}, "
          f"low={sum(1 for w in wl if w[4]=='low')})")
    print(f"[out] {rp}\n[out] {wp}")


if __name__ == "__main__":
    main()
