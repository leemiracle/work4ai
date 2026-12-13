#!/usr/bin/env python3
"""select.py — 合并元数据+富集 → 打分选取 → data/venues/selection.csv。

  python select.py [--target 1000]

每行字段：rank,venue,year,title,authors(首作者+人数),citations,score,
doi,arxiv_id,oa_pdf_url。排序 = 分数降序（与 priority.select_floored 一致）。
"""
import argparse
import csv
import json
import os
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from priority import select_floored, score  # noqa: E402

# 语料库根：公开仓不含 data/，用环境变量 NET_DATA_ROOT 指向本地语料库（见 corpus/README.md）
DATA_ROOT = pathlib.Path(os.environ.get("NET_DATA_ROOT") or HERE.parents[1] / "data")
DATA = DATA_ROOT / "venues"
META_DIR = DATA / "metadata"


def norm_title(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def strip_jats(a):
    """Crossref 摘要带 JATS XML 标签，粗剥。"""
    if not a:
        return None
    return (a.replace("<jats:p>", "").replace("</jats:p>", "")
             .replace("<jats:title>", "").replace("</jats:title>", "")
             .replace("<jats:sec>", "").replace("</jats:sec>", ""))


def load_all():
    conf = json.loads((HERE / "venues.json").read_text(encoding="utf-8"))
    papers = []
    for f in sorted(META_DIR.glob("*.jsonl")):
        _vk, _, y = f.stem.partition("-")
        if not y.isdigit():
            continue
        sidecar = {}
        sf = f.with_suffix(".s2.jsonl")
        if sf.exists():
            for line in sf.read_text(encoding="utf-8").splitlines():
                rec = json.loads(line)
                sidecar[rec["key"]] = rec
        for line in f.read_text(encoding="utf-8").splitlines():
            p = json.loads(line)
            key = ("doi:" + p["doi"]) if p.get("doi") \
                else "t:" + norm_title(p["title"])
            s2 = sidecar.get(key)
            if s2 and not s2.get("miss"):
                p["citations"] = max(s2.get("s2_citations") or 0,
                                     p.get("citations") or 0)
                p["arxiv_id"] = s2.get("arxiv_id") or p.get("arxiv_id")
                p["oa_pdf_url"] = (s2.get("oa_pdf_url")
                                   or p.get("oa_pdf_url"))
                if not p.get("abstract"):
                    p["abstract"] = s2.get("s2_abstract")
            p["abstract"] = strip_jats(p.get("abstract"))
            papers.append(p)
    return conf, papers


def clean_title(t):
    """USENIX meta 带 {LaTeX} 花括号，展示层剥掉（原始层不动）。"""
    return (t or "").replace("{", "").replace("}", "").strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", type=int)
    ap.add_argument("--out", default="selection.csv",
                    help="输出文件名（data/venues/ 下）；全池用 selection_all.csv")
    ap.add_argument("--no-quotas", action="store_true",
                    help="全池模式：解除每 venue 配额上限")
    args = ap.parse_args()
    conf, papers = load_all()
    target = args.target or conf["target"]
    kws = conf["keywords"]

    per_venue = {}
    for p in papers:
        per_venue.setdefault(p["venue"], []).append(p)
    print("== metadata pool ==")
    for v in sorted(per_venue):
        ys = sorted({p["year"] for p in per_venue[v] if p["year"]})
        print(f"  {v:11s} {len(per_venue[v]):5d}  years={ys}")

    quotas = ({v: 10 ** 9 for v in conf["venues"]}
              if args.no_quotas else conf["quotas"])
    picked = select_floored(papers, quotas, conf["floors"],
                            target=target, keywords=kws)
    counts = {}
    for p in picked:
        counts.setdefault(p["venue"], [0, 0])
        counts[p["venue"]][0] += 1
        if p.get("oa_pdf_url") or p.get("arxiv_id"):
            counts[p["venue"]][1] += 1
    print(f"== selected {len(picked)} (target {target}) ==")
    for v in sorted(counts):
        n, oa = counts[v]
        print(f"  {v:11s} {n:5d}  open-access≈{oa}")

    out = DATA / args.out
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["rank", "venue", "year", "title", "first_author",
                    "n_authors", "citations", "score", "doi", "arxiv_id",
                    "oa_pdf_url"])
        for i, p in enumerate(picked, 1):
            au = p.get("authors") or []
            w.writerow([i, p["venue"], p["year"], clean_title(p["title"]),
                        (au[0] if au else ""), len(au), p.get("citations"),
                        round(score(p, kws), 1), p.get("doi") or "",
                        p.get("arxiv_id") or "", p.get("oa_pdf_url") or ""])
    print(f"-> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
