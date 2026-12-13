#!/usr/bin/env python3
"""enrich_s2.py — Semantic Scholar 富集（引用数 / arXiv id / 开放PDF指针 / 摘要）。

  python enrich_s2.py [--venue infocom] [--limit 50]

有 DOI → POST /graph/v1/paper/batch（500/批，响应与 ids 对齐，查不到为 null）
无 DOI（nsdi）→ GET /graph/v1/paper/search/match?query=<title>
  接受条件：返回标题规范化后与查询完全一致（防张冠李戴）。

sidecar：metadata/<venue>-<year>.s2.jsonl，键 = "doi:<DOI>" 或 "t:<规范title>"。
断点续传：已有键跳过；429 退避 60s（匿名池限速狠）。
"""
import argparse
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).parent
# 语料库根：公开仓不含 data/，用环境变量 NET_DATA_ROOT 指向本地语料库（见 corpus/README.md）
DATA_ROOT = pathlib.Path(os.environ.get("NET_DATA_ROOT") or HERE.parents[1] / "data")
META_DIR = DATA_ROOT / "venues" / "metadata"

BATCH = "https://api.semanticscholar.org/graph/v1/paper/batch"
MATCH = "https://api.semanticscholar.org/graph/v1/paper/search/match"
FIELDS = "title,citationCount,externalIds,openAccessPdf,abstract"
UA = {"User-Agent": "network-kb-venue-corpus/0.1",
      "Content-Type": "application/json"}


def norm_title(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def http(method, url, body=None, retries=8):
    """S2 请求：429 退避 60s，404 视为 miss（返回 None）。"""
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA, method=method,
                                         data=body)
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = 60
                print(f"  S2 429, wait {wait}s (attempt {i + 1})",
                      file=sys.stderr)
                time.sleep(wait)
                continue
            if e.code == 404:
                return None
            raise
        except Exception as e:
            wait = 5 * (i + 1)
            print(f"  {e}, retry in {wait}s", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError(f"{method} {url} failed")


def slim(p):
    """从 S2 paper 对象提取我们关心的字段。"""
    if not p:
        return None
    ext = p.get("externalIds") or {}
    oa = p.get("openAccessPdf") or {}
    return {
        "s2_title": p.get("title"),
        "s2_citations": p.get("citationCount"),
        "arxiv_id": ext.get("ArXiv"),
        "oa_pdf_url": (oa or {}).get("url"),
        "s2_abstract": p.get("abstract"),
    }


def load_papers(venue=None):
    out = []
    for f in sorted(META_DIR.glob("*.jsonl")):
        vk, _, year = f.stem.partition("-")
        if not year.isdigit():
            continue
        if venue and vk != venue:
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            out.append((f, json.loads(line)))
    return out


def flush_sidecars(sidecars):
    for f, recs in sidecars.items():
        sf = f.with_suffix(".s2.jsonl")
        part = sf.with_suffix(".s2.jsonl.part")
        with open(part, "w", encoding="utf-8") as fh:
            for rec in recs.values():
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        part.replace(sf)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--venue")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--skip-match", action="store_true",
                    help="跳过标题匹配段（S2 匿名池限速时的止损开关）")
    args = ap.parse_args()

    papers = load_papers(args.venue)
    sidecars = {}
    for (f, _p) in papers:
        sidecars.setdefault(f, {})

    for f in sidecars:
        sf = f.with_suffix(".s2.jsonl")
        if sf.exists():
            for line in sf.read_text(encoding="utf-8").splitlines():
                try:
                    rec = json.loads(line)
                    sidecars[f][rec["key"]] = rec
                except Exception:
                    pass

    todo = [(f, p) for (f, p) in papers
            if ("doi:" + (p.get("doi") or "")
                if p.get("doi") else "t:" + norm_title(p["title"]))
            not in sidecars[f]]
    if args.limit:
        todo = todo[:args.limit]
    print(f"papers total={len(papers)} todo={len(todo)}")

    with_doi = [(f, p) for (f, p) in todo if p.get("doi")]
    no_doi = [(f, p) for (f, p) in todo if not p.get("doi")]

    # --- DOI 批量 ---
    B = 500
    for i in range(0, len(with_doi), B):
        chunk = with_doi[i:i + B]
        ids = ["DOI:" + p["doi"] for (_f, p) in chunk]
        resp = http("POST", BATCH + "?fields=" + FIELDS,
                    body=json.dumps({"ids": ids}).encode())
        if isinstance(resp, list):
            data = resp
        else:
            data = (resp or {}).get("data") or [None] * len(ids)
        for (f, p), s2p in zip(chunk, data):
            rec = {"key": "doi:" + p["doi"], **(slim(s2p) or {"miss": True})}
            sidecars[f][rec["key"]] = rec
        print(f"  batch {i // B + 1}/{(len(with_doi) + B - 1) // B}: "
              f"{sum(1 for s2p in data if s2p)}/{len(chunk)} hit", flush=True)
        flush_sidecars(sidecars)
        time.sleep(2.0)

    # --- 标题匹配（nsdi）---
    if args.skip_match:
        no_doi = []
    for j, (f, p) in enumerate(no_doi, 1):
        q = urllib.parse.urlencode({"query": p["title"], "fields": FIELDS})
        resp = http("GET", MATCH + "?" + q)
        if isinstance(resp, list):
            s2p = resp[0] if resp else None
        elif isinstance(resp, dict):
            d = resp.get("data")
            s2p = d[0] if isinstance(d, list) and d else d
        else:
            s2p = None
        ok = bool(s2p and norm_title(s2p.get("title") or "")
                  == norm_title(p["title"]))
        rec = {"key": "t:" + norm_title(p["title"]),
               **(slim(s2p) if ok else {"miss": True})}
        sidecars[f][rec["key"]] = rec
        if j % 25 == 0:
            print(f"  match {j}/{len(no_doi)}", flush=True)
            flush_sidecars(sidecars)
        time.sleep(1.1)

    flush_sidecars(sidecars)
    print("== enrich done ==")
    return 0


if __name__ == "__main__":
    sys.exit(main())
