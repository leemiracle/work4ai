#!/usr/bin/env python3
"""fetch_meta.py — Crossref 元数据采集（逐 venue-year 穷举 → JSONL）。

用法：
  python fetch_meta.py --probe "INFOCOM"          # 校准：聚合真实 container-title
  python fetch_meta.py --probe "MobiCom"
  python fetch_meta.py --harvest                   # 按 venues.json 全量采集
  python fetch_meta.py --harvest --venue infocom   # 单 venue
  python fetch_meta.py --harvest --year 2025       # 单年

断点续传：输出文件存在即跳过（写 .part 成功后原子改名）。
"""
import argparse
import collections
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[1]
# 语料库根：公开仓不含 data/，用环境变量 NET_DATA_ROOT 指向本地语料库（见 corpus/README.md）
DATA_ROOT = pathlib.Path(os.environ.get("NET_DATA_ROOT") or ROOT / "data")
META_DIR = DATA_ROOT / "venues" / "metadata"
CONF_PATH = HERE / "venues.json"

API = "https://api.crossref.org/works"
UA = {"User-Agent":
      "network-kb-venue-corpus/0.1 (mailto:workspace-corpus@example.com)"}
SELECT = ("DOI,title,author,container-title,issued,is-referenced-by-count,"
          "abstract,type,volume,issue,page")


def get_json(url, retries=6):
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504):
                wait = 5 * (i + 1)
                print(f"  HTTP {e.code}, wait {wait}s", file=sys.stderr)
                time.sleep(wait)
                continue
            raise
        except Exception as e:  # 网络瞬断（RFC 语料教训：必须内部重试）
            wait = 2 ** i
            print(f"  {e}, retry in {wait}s", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError(f"GET failed after {retries} retries: {url}")


def paged(params, max_items=100000):
    """Crossref cursor 分页迭代器（每页 1000，1.1s 间隔）。"""
    params = dict(params)
    params["rows"] = 1000
    params["select"] = SELECT
    params["cursor"] = "*"
    n = 0
    while True:
        url = API + "?" + urllib.parse.urlencode(params)
        msg = get_json(url)["message"]
        items = msg.get("items") or []
        for it in items:
            yield it
            n += 1
        nxt = msg.get("next-cursor")
        if not nxt or not items or n >= max_items:
            return
        params["cursor"] = nxt
        time.sleep(1.1)


def probe(query, y0=2024, y1=2026):
    """聚合查询窗口内出现过的 container-title 及计数，供校准 venues.json。"""
    params = {
        "query.container-title": query,
        "filter": (f"from-pub-date:{y0}-01-01,until-pub-date:{y1}-12-31,"
                   "type:proceedings-article"),
    }
    ctr = collections.Counter()
    issns = {}
    for it in paged(params, max_items=3000):
        c = (it.get("container-title") or ["?"])[0]
        ctr[c] += 1
        issns.setdefault(c, it.get("ISSN") or [])
    print(f"== container-title counts for query {query!r} "
          f"({y0}-{y1}, proceedings-article) ==")
    for c, n in ctr.most_common(25):
        print(f"{n:5d}  {c}  ISSN={issns.get(c) or []}")


def norm(it, vk):
    title = (it.get("title") or [""])[0].strip()
    authors = [
        f"{a.get('family', '')}, {a.get('given', '')}".strip(", ")
        for a in it.get("author") or []
    ]
    dp = (it.get("issued") or {}).get("date-parts") or [[None]]
    return {
        "venue": vk,
        "year": dp[0][0],
        "title": title,
        "authors": authors,
        "doi": it.get("DOI"),
        "citations": it.get("is-referenced-by-count", 0),
        "abstract": it.get("abstract"),
        "container": (it.get("container-title") or [""])[0],
        "volume": it.get("volume"),
        "pages": it.get("page"),
        "arxiv_id": None,
        "oa_pdf_url": None,
        "source": "crossref",
    }


def page_span(pages):
    """"123-145" → 22；解析不了返回 None（不据此过滤）。"""
    if not pages or "-" not in pages and "–" not in pages:
        return None
    import re as _re
    m = _re.findall(r"\d+", pages)
    if len(m) >= 2:
        return int(m[-1]) - int(m[0])
    return None


def harvest(vk, conf, year, drop_prefixes):
    out = META_DIR / f"{vk}-{year}.jsonl"
    if out.exists():
        print(f"skip (exists): {out.name}")
        return None
    by_year = conf.get("containers_by_year") or {}
    conts = by_year.get(str(year)) or conf.get("containers") or []
    if isinstance(conts, str):
        conts = [conts]
    filt = [f"from-pub-date:{year}-01-01",
            f"until-pub-date:{year}-12-31",
            f"type:{conf['type']}"]
    if conf.get("issn"):
        filt.append("issn:" + conf["issn"])
    query_sets = [{"filter": ",".join(filt + [f"container-title:{c}"])}
                  for c in conts]
    if not query_sets:  # 仅 ISSN 的期刊
        query_sets = [{"filter": ",".join(filt)}]
    min_pages = conf.get("min_pages")
    seen, kept, total = set(), [], 0
    for params in query_sets:
        for it in paged(params):
            total += 1
            rec = norm(it, vk)
            if not rec["title"] or not rec["doi"]:
                continue
            tl = rec["title"].lower()
            if any(tl.startswith(p) for p in drop_prefixes):
                continue
            if conf.get("min_pages"):
                span = page_span(rec.get("pages"))
                if span is not None and span < conf["min_pages"]:
                    continue
            if rec["doi"] in seen:
                continue
            seen.add(rec["doi"])
            kept.append(rec)
    META_DIR.mkdir(parents=True, exist_ok=True)
    part = out.with_suffix(".jsonl.part")
    with open(part, "w", encoding="utf-8") as f:
        for rec in kept:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    os.replace(part, out)
    print(f"{vk}-{year}: kept {len(kept)} / scanned {total} -> {out.name}")
    return len(kept)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", metavar="QUERY")
    ap.add_argument("--probe-type", default="proceedings-article")
    ap.add_argument("--harvest", action="store_true")
    ap.add_argument("--venue")
    ap.add_argument("--year", type=int)
    args = ap.parse_args()

    if args.probe:
        if args.probe_type == "journal-article":
            # 期刊校准：不筛 type，直接 ISSN/container 聚合
            params = {"query.container-title": args.probe,
                      "filter": "from-pub-date:2024-01-01,"
                                "until-pub-date:2026-12-31"}
        else:
            params = None  # probe() 自带 proceedings 过滤
        if params is None:
            probe(args.probe)
        else:
            ctr = collections.Counter()
            issns = {}
            for it in paged(params, max_items=3000):
                c = (it.get("container-title") or ["?"])[0]
                ctr[c] += 1
                issns.setdefault(c, it.get("ISSN") or [])
            for c, n in ctr.most_common(25):
                print(f"{n:5d}  {c}  ISSN={issns.get(c) or []}")
        return 0

    if args.harvest:
        conf = json.loads(CONF_PATH.read_text(encoding="utf-8"))
        drop_prefixes = [p.lower() for p in conf.get("drop_title_prefixes", [])]
        years = [args.year] if args.year else conf["years"]
        keys = [args.venue] if args.venue else list(conf["venues"])
        grand = 0
        for vk in keys:
            vconf = conf["venues"][vk]
            if vconf.get("source") == "usenix":
                print(f"{vk}: source=usenix, 由 fetch_nsdi.py 负责")
                continue
            for y in years:
                n = harvest(vk, vconf, y, drop_prefixes)
                if n:
                    grand += n
        print(f"== harvest done, total kept {grand} ==")
        return 0

    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main())
