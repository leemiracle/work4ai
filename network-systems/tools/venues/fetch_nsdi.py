#!/usr/bin/env python3
"""fetch_nsdi.py — USENIX NSDI 目录抓取（USENIX 不 deposit Crossref，站点开放）。

python fetch_nsdi.py [--year 2024]

来源：https://www.usenix.org/conference/<slug>/technical-sessions 分页列表
→ 每篇 presentation 页的 citation_title / citation_author / citation_pdf_url。
断点续传：输出 jsonl 存在即跳过。
"""
import argparse
import html as htmllib
import json
import os
import pathlib
import re
import sys
import time
import urllib.request

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[1]
# 语料库根：公开仓不含 data/，用环境变量 NET_DATA_ROOT 指向本地语料库（见 corpus/README.md）
DATA_ROOT = pathlib.Path(os.environ.get("NET_DATA_ROOT") or ROOT / "data")
META_DIR = DATA_ROOT / "venues" / "metadata"
CONF = json.loads((HERE / "venues.json").read_text(encoding="utf-8"))

UA = {"User-Agent": "network-kb-venue-corpus/0.1 (courteous TOC scan)"}


def get(url, retries=5):
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except Exception:
            if i == retries - 1:
                raise
            time.sleep(3 * (i + 1))
    raise RuntimeError(url)


def meta_contents(html, name):
    pat = r'<meta\s+name="%s"\s+content="([^"]*)"' % re.escape(name)
    return [htmllib.unescape(m) for m in re.findall(pat, html)]


def list_presentation_urls(slug):
    urls = set()
    pages = [f"https://www.usenix.org/conference/{slug}/technical-sessions"]
    pages += [f"https://www.usenix.org/conference/{slug}"
              f"/technical-sessions?page={p}" for p in range(1, 40)]
    for url in pages:
        try:
            html = get(url)
        except Exception as e:
            print(f"  listing page failed: {url}: {e}", file=sys.stderr)
            continue
        found = set(re.findall(
            r'href="(/conference/%s/presentation/[^"#?]+)"'
            % re.escape(slug), html))
        new = found - urls
        urls |= new
        time.sleep(1.0)
        if not new and "?page=" in url:
            # 连续两页无新增即停（首页总是无 "?"，直接进下一页）
            break
    return sorted(urls)


def scrape_year(year):
    slug = CONF["venues"]["nsdi"]["usenix_slugs"][str(year)]
    out = META_DIR / f"nsdi-{year}.jsonl"
    if out.exists():
        print(f"skip (exists): {out.name}")
        return 0
    pres = list_presentation_urls(slug)
    print(f"nsdi-{year}: {len(pres)} presentation pages")
    kept = []
    for i, p in enumerate(pres, 1):
        url = "https://www.usenix.org" + p
        try:
            html = get(url)
        except Exception as e:
            print(f"  FAIL {url}: {e}", file=sys.stderr)
            continue
        titles = meta_contents(html, "citation_title")
        authors = meta_contents(html, "citation_author")
        pdfs = meta_contents(html, "citation_pdf_url")
        if not titles or not pdfs:
            print(f"  SKIP (no meta): {url}", file=sys.stderr)
            continue
        abstract = (meta_contents(html, "citation_abstract") or [None])[0]
        kept.append({
            "venue": "nsdi", "year": year,
            "title": titles[0], "authors": authors,
            "doi": None, "citations": 0,
            "abstract": abstract,
            "container": f"USENIX NSDI {year}",
            "arxiv_id": None,
            "oa_pdf_url": pdfs[0],
            "source": "usenix",
        })
        if i % 20 == 0:
            print(f"  {i}/{len(pres)}")
        time.sleep(1.0)
    META_DIR.mkdir(parents=True, exist_ok=True)
    part = out.with_suffix(".jsonl.part")
    with open(part, "w", encoding="utf-8") as f:
        for rec in kept:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    os.replace(part, out)
    print(f"nsdi-{year}: kept {len(kept)} -> {out.name}")
    return len(kept)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int)
    args = ap.parse_args()
    years = [args.year] if args.year else CONF["years"]
    total = 0
    for y in years:
        try:
            total += scrape_year(y) or 0
        except Exception as e:
            print(f"nsdi-{y}: FAILED: {e}", file=sys.stderr)
    print(f"== nsdi done, kept {total} ==")
    return 0


if __name__ == "__main__":
    sys.exit(main())
