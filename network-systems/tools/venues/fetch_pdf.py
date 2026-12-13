#!/usr/bin/env python3
"""fetch_pdf.py — 按 selection.csv 下载开放 PDF（断点台账 + 完整性校验）。

  python fetch_pdf.py [--limit 20] [--venue nsdi]

来源优先级：oa_pdf_url（S2 openAccessPdf / USENIX 直链）→ arXiv export。
每篇：curl 重试 → %PDF magic + ≥15KB 校验 → ledger.jsonl 记账。
arXiv 3s 间隔（官方礼貌要求），其余 1.2s。
"""
import argparse
import csv
import json
import os
import pathlib
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).parent
# 语料库根：公开仓不含 data/，用环境变量 NET_DATA_ROOT 指向本地语料库（见 corpus/README.md）
DATA_ROOT = pathlib.Path(os.environ.get("NET_DATA_ROOT") or HERE.parents[1] / "data")
DATA = DATA_ROOT / "venues"
PDF_DIR = DATA / "pdf"
LEDGER = DATA / "ledger.jsonl"
UA = "network-kb-venue-corpus/0.1"
MIN_BYTES = 15000


def load_ledger():
    ok_keys, attempts, dead_urls = set(), {}, set()
    if LEDGER.exists():
        for line in LEDGER.read_text(encoding="utf-8").splitlines():
            try:
                rec = json.loads(line)
            except Exception:
                continue
            if rec.get("status") == "ok":
                ok_keys.add(rec["key"])
            else:
                attempts[rec["key"]] = attempts.get(rec["key"], 0) + 1
            if rec.get("status") == "deadlink" and rec.get("url"):
                dead_urls.add(rec["url"])
    return ok_keys, attempts, dead_urls


def append_ledger(rec):
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def slugify(t, n=60):
    s = re.sub(r"[^A-Za-z0-9]+", "-", (t or "").lower()).strip("-")
    return s[:n] or "untitled"


def is_pdf(path):
    try:
        with open(path, "rb") as f:
            head = f.read(5)
        return head == b"%PDF-" and path.stat().st_size >= MIN_BYTES
    except OSError:
        return False


def resolve_url(row):
    if row.get("oa_pdf_url"):
        return row["oa_pdf_url"].strip()
    if row.get("arxiv_id"):
        return "https://export.arxiv.org/pdf/" + row["arxiv_id"].strip()
    return None


def curl_to(url, tmp):
    r = subprocess.run(
        ["curl", "-sSL", "--retry", "5", "--retry-all-errors",
         "--max-time", "240", "-A", UA, "-o", str(tmp), url],
        capture_output=True, text=True)
    return r.returncode == 0 and tmp.exists() and is_pdf(tmp)


def download(row, seq):
    venue, year = row["venue"], row["year"]
    out_dir = PDF_DIR / venue / str(year)
    out_dir.mkdir(parents=True, exist_ok=True)
    fname = f"{seq:04d}-{slugify(row['title'])}.pdf"
    out = out_dir / fname
    tmp = out.with_suffix(".pdf.part")
    url = resolve_url(row)
    if not url:
        return "nosource", None
    if curl_to(url, tmp):
        tmp.replace(out)
        return "ok", out
    # 主源失败（常见：仓储落地页非直链）→ arXiv 兜底
    if "arxiv.org" not in url and row.get("arxiv_id"):
        alt = "https://export.arxiv.org/pdf/" + row["arxiv_id"].strip()
        if curl_to(alt, tmp):
            tmp.replace(out)
            return "ok", alt
    tmp.unlink(missing_ok=True)
    return "failed", url


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int)
    ap.add_argument("--venue")
    ap.add_argument("--workers", type=int, default=1,
                    help="并行 worker 数（默认 1；加大时对 arxiv 的礼貌"
                         "间隔按 worker 数近似摊薄，建议 ≤8）")
    ap.add_argument("--selection", default="selection.csv",
                    help="selection.csv 文件名（data/venues/ 下）；"
                         "全池模式用 selection_all.csv")
    args = ap.parse_args()
    rows = list(csv.DictReader(open(DATA / args.selection,
                                    encoding="utf-8")))
    if args.venue:
        rows = [r for r in rows if r["venue"] == args.venue]
    sel_mode = "all" if "all" in args.selection else "sel"
    ok_keys, attempts, dead_urls = load_ledger()
    stats = {"ok": 0, "skip": 0, "dup": 0, "failed": 0, "nosource": 0,
             "deadlink": 0, "deadskip": 0}
    lock = threading.Lock()
    done = [0]

    def work(row):
        key = f"{sel_mode}:{row['venue']}:{row['year']}:{row['rank']}"
        url = resolve_url(row)
        with lock:
            done[0] += 1
            i = done[0]
        if not url:
            with lock:
                stats["nosource"] += 1
            return
        out_dir = PDF_DIR / row["venue"] / str(row["year"])
        fname = f"{int(row['rank']):04d}-{slugify(row['title'])}.pdf"
        expected = out_dir / fname
        if key in ok_keys and expected.exists() and is_pdf(expected):
            with lock:
                stats["skip"] += 1
        elif sel_mode == "all" and list(out_dir.glob(
                f"*-{slugify(row['title'])}.pdf")):
            with lock:
                stats["dup"] += 1  # sel 轮已下过（rank 前缀不同）→ 跳过
        elif url in dead_urls:
            with lock:
                stats["deadskip"] += 1  # 已判死 URL → 不再磨
        else:
            time.sleep(3.0 if "arxiv.org" in (url or "") else 1.2)
            status, target = download(row, int(row["rank"]))
            if (status == "failed" and attempts.get(key, 0) >= 1):
                status = "deadlink"
            with lock:
                stats[status] = stats.get(status, 0) + 1
                append_ledger({"key": key, "url": url, "status": status,
                               "path": str(target) if target else "",
                               "ts": time.strftime("%Y-%m-%dT%H:%M:%S")})
        if i % 50 == 0:
            with lock:
                print(f"  {i}/{len(rows)} {stats}", flush=True)

    if args.workers <= 1:
        for r in rows:
            work(r)
    else:
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            list(ex.map(work, rows))
    print(f"== done [{sel_mode}]: {stats} ==")
    return 0


if __name__ == "__main__":
    sys.exit(main())
