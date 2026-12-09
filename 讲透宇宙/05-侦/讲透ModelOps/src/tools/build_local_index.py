#!/usr/bin/env python3
# build_local_index.py — model-ops 阶段 A · W2-A 本地 git 仓索引
# 输入: seed.tsv + hints.tsv + pipeline-bin/git/local-repos-inventory.tsv + 新鲜 find 扫描
# 输出: $M/local-index.tsv  (slug_hint/path/origin/head_ok/source)
# 缓存: $M/_raw/gitroots-<tag>.txt (<24h 复用) + $M/_raw/origin-cache.tsv (path→origin→head, 幂等)
# 约束: find/git 一律 ionice -c3 nice -n 19；不做全盘 find；只对候选路径跑 git。
import os, re, subprocess, sys, time, glob
from collections import OrderedDict

M = "/usr-data/data2/aiplus/model-ops"
INV = "~/ai/pipeline-bin/git/local-repos-inventory.tsv"
RAW = f"{M}/_raw"
NICE = ["ionice", "-c3", "nice", "-n", "19"]
CACHE_TTL = 24 * 3600


def read_names():
    """seed name/match_key + hints 仓名 → 小写集合（用于末段名候选判定）"""
    names, n_seed = set(), 0
    hint_names = set()
    with open(f"{M}/seed.tsv") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            cols = line.split("|")
            assert len(cols) == 5, f"seed 列数异常: {line!r}"
            name, match_key = cols[2].strip(), cols[3].strip()
            n_seed += 1
            names.add(name.lower())
            if match_key and match_key != "-":
                names.add(match_key.lower())
    with open(f"{M}/hints.tsv") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            cols = line.split("\t")
            if len(cols) < 2 or not cols[1].strip():
                continue
            for c in cols[1].split():
                if "/" in c and not c.startswith("hf:"):
                    hint_names.add(c.rsplit("/", 1)[1].lower())
    names |= hint_names
    return n_seed, names, hint_names


def scan_gitroots():
    """find 两根（maxdepth5，.git 可为文件；-print -prune 防止 descend 进 .git 内部）"""
    cands = sorted(glob.glob(f"{RAW}/gitroots-*.txt"))
    if cands and time.time() - os.path.getmtime(cands[-1]) < CACHE_TTL:
        paths = sorted(set(l.strip() for l in open(cands[-1]) if l.strip()))
        print(f"[cache] 复用 {cands[-1]}: {len(paths)} roots (mtime<24h)")
        return paths
    paths = []
    for root in ("/usr-data/data2/aiplus", "/usr-data/data2/repos"):
        cmd = NICE + ["find", root, "-maxdepth", "5", "-name", ".git", "-print", "-prune"]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=1200)
        n = len(r.stdout.splitlines())
        paths += [os.path.dirname(p) for p in r.stdout.splitlines() if p]
        print(f"[find] {root} maxdepth5: {n} hits")
    paths = sorted(set(paths))
    tag = time.strftime("%Y%m%d-%H%M")
    with open(f"{RAW}/gitroots-{tag}.txt", "w") as f:
        f.write("\n".join(paths) + "\n")
    print(f"[find] 合计去重 {len(paths)} roots → _raw/gitroots-{tag}.txt")
    return paths


def load_origin_cache():
    cache = {}
    p = f"{RAW}/origin-cache.tsv"
    if os.path.exists(p):
        for line in open(p):
            c = line.rstrip("\n").split("\t")
            if len(c) >= 3 and c[0]:
                cache[c[0]] = (c[1], c[2])
    return cache, p


def git_probe(path):
    o = h = ""
    try:
        r = subprocess.run(["git", "-C", path, "remote", "get-url", "origin"],
                           capture_output=True, text=True, timeout=30)
        if r.returncode == 0:
            o = r.stdout.strip()
        r = subprocess.run(["git", "-C", path, "rev-parse", "-q", "--short", "HEAD"],
                           capture_output=True, text=True, timeout=30)
        if r.returncode == 0 and r.stdout.strip():
            h = r.stdout.strip()
    except Exception:
        pass
    return o, h


def main():
    os.makedirs(RAW, exist_ok=True)
    n_seed, names, hint_names = read_names()
    print(f"[seed] {n_seed} 行; 候选名集合 {len(names)} (含 hints 仓名 {len(hint_names)})")

    rows = OrderedDict()  # path -> [slug_hint, origin, head_ok, set(source)]
    n_inv = 0
    with open(INV) as f:
        next(f)
        for line in f:
            c = line.rstrip("\n").split("\t")
            if len(c) < 2 or not c[1]:
                continue
            slug, path, ourl = c[0], c[1], c[2] if len(c) > 2 else ""
            others = [x for x in (c[3].split(";") if len(c) > 3 and c[3] else []) if x]
            for p in [path] + others:
                if p in rows:
                    continue
                rows[p] = [slug, ourl, "", {"inventory"}]
                n_inv += 1
    print(f"[inventory] {len(rows)} 路径 (primary+other_paths)")

    scan_paths = scan_gitroots()
    n_scan_new = 0
    for p in scan_paths:
        if p in rows:
            rows[p][3].add("scan")
        else:
            seg = p.rstrip("/").split("/")
            rows[p] = ["/".join(seg[-2:]), "", "", {"scan"}]
            n_scan_new += 1
    print(f"[scan] 新增 scan-only 路径 {n_scan_new}; 总行 {len(rows)}")

    # 候选 = 末段名（大小写不敏感）命中 seed name / match_key / hints 仓名
    cands = [p for p in rows if os.path.basename(p.rstrip("/")).lower() in names]
    print(f"[cand] 末段名命中候选路径 {len(cands)} → 逐个 git probe")
    cache, cache_p = load_origin_cache()
    probed, head_fail, dead = 0, [], []
    for p in cands:
        if not os.path.isdir(p):
            dead.append(p)
            continue
        if p in cache and (cache[p][0] or cache[p][1]):
            o, h = cache[p]
        else:
            o, h = git_probe(p)
            cache[p] = (o, h)
            probed += 1
        if o:
            rows[p][1] = o          # git 实测优先；失败保留 inventory origin_url
        rows[p][2] = h
        if not h:
            head_fail.append(p)
    with open(cache_p, "w") as f:
        for p, (o, h) in sorted(cache.items()):
            f.write(f"{p}\t{o}\t{h}\n")
    print(f"[probe] 实际新跑 git {probed} (缓存命中 {len(cands)-probed-len(dead)}); "
          f"head 失败 {len(head_fail)}; 路径不存在 {len(dead)}")

    out = f"{M}/local-index.tsv"
    with open(out + ".tmp", "w") as f:
        f.write("slug_hint\tpath\torigin\thead_ok\tsource\n")
        for p, (slug, o, h, src) in rows.items():
            f.write("\t".join([slug, p, o, h, "+".join(sorted(src))]) + "\n")
    os.replace(out + ".tmp", out)
    print(f"[out] {out}: {len(rows)} 行")

    if head_fail:
        print("--- head 失败候选 ---")
        for p in head_fail:
            print(f"  {p}")
    if dead:
        print("--- 路径不存在候选（inventory 过期）---")
        for p in dead:
            print(f"  {p}")
    n_src = {}
    for _, (_, _, _, src) in rows.items():
        k = "+".join(sorted(src))
        n_src[k] = n_src.get(k, 0) + 1
    print(f"[stat] source 分布: {n_src}")


if __name__ == "__main__":
    main()
