#!/usr/bin/env python3
"""verify.py — 语料对账 + 产出 INDEX.md / missing.csv / MANIFEST.md。

  python verify.py

分类：downloaded（台账 ok + 文件在 + %PDF） / manual（无开放源，待机构访问）
     / failed（试过没成）。exit 0 条件：failed==0 且 downloaded+manual==选中数。
"""
import csv
import datetime
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
# 语料库根：公开仓不含 data/，用环境变量 NET_DATA_ROOT 指向本地语料库（见 corpus/README.md）
DATA_ROOT = pathlib.Path(os.environ.get("NET_DATA_ROOT") or HERE.parents[1] / "data")
DATA = DATA_ROOT / "venues"
PDF_DIR = DATA / "pdf"

KNOWN_GAPS = [
    "TON vol.33 (2025) 与 vol.34 (2026) 未入 Crossref（双 ISSN 无 type 过滤均 0），"
    "TON 池仅有 vol.32 (2024) 299 篇。",
    "MobiCom 2026 (32nd) 容器在 Crossref 无 deposit，该年缺失。",
    "2026 年各 venue 为 Crossref/USENIX 当前已 deposit 部分，非会议终版目录。",
]


def is_pdf(path):
    try:
        with open(path, "rb") as f:
            return f.read(5) == b"%PDF-"
    except OSError:
        return False


def expected_path(row):
    from fetch_pdf import slugify
    d = PDF_DIR / row["venue"] / str(row["year"])
    return d / f"{int(row['rank']):04d}-{slugify(row['title'])}.pdf"


def main():
    rows = list(csv.DictReader(open(DATA / "selection.csv", encoding="utf-8")))
    dead = set()
    ledger = DATA / "ledger.jsonl"
    if ledger.exists():
        for line in ledger.read_text(encoding="utf-8").splitlines():
            try:
                rec = json.loads(line)
            except Exception:
                continue
            if rec.get("status") == "deadlink":
                dead.add(rec["key"])
    meta_counts = {}
    for f in sorted((DATA / "metadata").glob("*.jsonl")):
        vk, _, y = f.stem.partition("-")
        if y.isdigit():
            meta_counts[(vk, int(y))] = sum(
                1 for _ in open(f, encoding="utf-8"))

    states = []
    for row in rows:
        p = expected_path(row)
        key = f"{row['venue']}:{row['year']}:{row['rank']}"
        if p.exists() and is_pdf(p):
            st = "downloaded"
        elif key in dead or not (row.get("oa_pdf_url")
                                 or row.get("arxiv_id")):
            st = "manual"
        else:
            st = "failed"
        states.append((row, st, p))

    n_dl = sum(1 for _r, s, _p in states if s == "downloaded")
    n_man = sum(1 for _r, s, _p in states if s == "manual")
    n_fail = sum(1 for _r, s, _p in states if s == "failed")

    # missing.csv：manual + failed，供机构访问手动下
    with open(DATA / "missing.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["venue", "year", "title", "first_author", "citations",
                    "doi", "doi_url", "source_url", "state"])
        for row, st, _p in states:
            if st in ("manual", "failed"):
                doi = row.get("doi") or ""
                w.writerow([row["venue"], row["year"], row["title"],
                            row["first_author"], row["citations"],
                            doi, f"https://doi.org/{doi}" if doi else "",
                            row.get("oa_pdf_url") or "",
                            st])

    # INDEX.md：每 venue-year top-20（按 selection 顺序即分数序）
    by_vy = {}
    for row, st, p in states:
        key = (row["venue"], int(row["year"]))
        by_vy.setdefault(key, []).append((row, st, p))
    lines = ["# 顶会顶刊精选语料 INDEX（2024–2026）", "",
             f"生成：{datetime.date.today()}；选取 {len(rows)} 篇 "
             f"(downloaded {n_dl} / manual {n_man} / failed {n_fail})", ""]
    for (vk, y) in sorted(by_vy):
        items = by_vy[(vk, y)]
        lines.append(f"## {vk.upper()} {y}（选中 {len(items)} 篇，"
                     f"库内 {meta_counts.get((vk, y), 0)} 篇）")
        lines.append("")
        lines.append("| # | 标题 | 引用 | 状态 |")
        lines.append("|---|------|------|------|")
        for row, st, p in items[:20]:
            mark = {"downloaded": "✅ 本地", "manual": "🔒 手动",
                    "failed": "⚠️ 失败"}[st]
            t = row["title"].replace("|", "\\|")[:90]
            lines.append(f"| {row['rank']} | {t} | {row['citations']} "
                         f"| {mark} |")
        lines.append("")
    index_path = DATA / "INDEX.md"
    index_path.write_text("\n".join(lines), encoding="utf-8")

    # MANIFEST.md
    lines = ["# MANIFEST — data/venues/", "",
             f"生成：{datetime.date.today()}", "",
             "## 方法", "- 元数据：Crossref 精确 container-title/ISSN 过滤逐年穷举"
             "（fetch_meta.py）；NSDI 为 USENIX 站点 TOC（fetch_nsdi.py）。",
             "- 富集：Semantic Scholar batch/match（引用数、arXiv id、开放 PDF 指针）。",
             f"- 选取：priority.py select_floored，target={len(rows)}，"
             "quotas/floors 见 tools/venues/venues.json。",
             "- 下载：curl + %PDF magic 校验，台账 ledger.jsonl 支持断点续传。", "",
             "## 对账", "| venue | year | 库内 | 选中 | downloaded | manual | failed |",
             "|---|---|---|---|---|---|---|"]
    agg = {}
    for (vk, y), n_meta in sorted(meta_counts.items()):
        sel = by_vy.get((vk, y), [])
        dl = sum(1 for _r, s, _p in sel if s == "downloaded")
        man = sum(1 for _r, s, _p in sel if s == "manual")
        fail = sum(1 for _r, s, _p in sel if s == "failed")
        lines.append(f"| {vk} | {y} | {n_meta} | {len(sel)} "
                     f"| {dl} | {man} | {fail} |")
        a = agg.setdefault(vk, [0] * 5)
        a[0] += n_meta
        a[1] += len(sel)
        a[2] += dl
        a[3] += man
        a[4] += fail
    lines += ["| **合计** | | " + " | ".join(str(sum(c)) for c in zip(
        *[agg[v] for v in sorted(agg)])) + " |", "",
        "## 已知缺口（如实记录，不硬凑）"]
    lines += [f"- {g}" for g in KNOWN_GAPS]
    (DATA / "MANIFEST.md").write_text("\n".join(lines), encoding="utf-8")

    print(f"selected={len(rows)} downloaded={n_dl} "
          f"manual={n_man} failed={n_fail}")
    if n_fail == 0 and n_dl + n_man == len(rows):
        print("ALL-CHECKS-PASSED")
        return 0
    print("CHECKS-FAILED: 存在 failed 项（重跑 fetch_pdf.py 重试）")
    return 1


if __name__ == "__main__":
    sys.exit(main())
