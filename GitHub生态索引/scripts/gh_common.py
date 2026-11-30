"""GitHub生态索引 · 共享层：路径常量 / 限速感知的 API GET / 数据读写 / 三要素错误消息。

仅标准库 + PyYAML。所有脚本以 `python scripts/X.py` 直接运行，通过 sys.path 导入本模块。
"""
from __future__ import annotations

import gzip
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Iterable, Iterator

import yaml

BASE = Path(__file__).resolve().parent.parent      # GitHub生态索引/
DATA = BASE / "data"
SHARDS = DATA / "raw" / "shards"
API = "https://api.github.com"
CALLS: dict[str, int] = {"n": 0}                   # 本进程发出的 API 调用数（写进 manifest）


class QueryInvalid(Exception):
    """422：查询语法/范围非法——快速失败，不重试。"""


class RateLimited(Exception):
    """限速耗尽且需等待超过上限——提示续传或设 token。"""


def setup_stdout() -> None:
    """Windows 重定向到文件时默认 GBK，会把 ✅/🟡/中文写坏；统一 UTF-8。"""
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}


def read_json(path: Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(obj: Any, path: Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")


def token() -> str | None:
    return os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")


def mode() -> str:
    return "token" if token() else "unauthenticated"


def headers() -> dict[str, str]:
    h = {"Accept": "application/vnd.github+json", "User-Agent": "work4ai-eco-index"}
    t = token()
    if t:
        h["Authorization"] = f"Bearer {t}"
    return h


def interval() -> float:
    """未认证搜索 10 次/分钟 → 6.5s；有 token 30 次/分钟 → 2s。"""
    return 2.0 if token() else 6.5


def api_get(path_or_url: str, params: dict | None = None, max_retry: int = 3) -> dict:
    """GET JSON。一级限速睡到 Reset；429 尊重 Retry-After；二级限速指数退避；422 快速失败；超时/5xx 重试。

    每条异常消息按「什么错 / 为什么 / 怎么修」三要素组织。
    """
    url = path_or_url if path_or_url.startswith("http") else API + path_or_url
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    backoff = 30
    for attempt in range(1, max_retry + 1):
        req = urllib.request.Request(url, headers=headers())
        try:
            CALLS["n"] += 1
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 422:
                raise QueryInvalid(
                    f"什么错: 查询被拒绝(422) 为什么: 语法或范围非法 url={url} 怎么修: 检查切片生成逻辑"
                ) from None
            if e.code in (403, 429):
                remaining = e.headers.get("X-RateLimit-Remaining")
                reset = e.headers.get("X-RateLimit-Reset")
                retry_after = e.headers.get("Retry-After")
                if retry_after:
                    wait = int(retry_after)
                elif remaining == "0" and reset:
                    wait = max(int(reset) - int(time.time()), 1) + 1
                else:
                    wait = backoff
                    backoff *= 2
                log(f"限速(HTTP {e.code}): remaining={remaining} reset={reset} → 等待 {wait}s 后重试 (第{attempt}次)")
                if wait > 900:
                    raise RateLimited(
                        f"什么错: 限速耗尽 为什么: 需 {wait}s 才重置, 超过单次等待上限 怎么修: 稍后重跑(断点续传)或设置 GITHUB_TOKEN"
                    )
                time.sleep(wait)
                continue
            if 500 <= e.code < 600:
                log(f"服务端错误 {e.code} (第{attempt}次), 30s 后重试")
                time.sleep(30)
                continue
            raise
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            log(f"网络错误: {e} (第{attempt}次), 退避后重试")
            time.sleep(10 * attempt)
    raise RuntimeError(
        f"什么错: 请求失败 {max_retry} 次 为什么: 网络/限速持续异常 url={url} 怎么修: 稍后续传或设置 GITHUB_TOKEN"
    )


def search_repositories(q: str, page: int = 1, per_page: int = 100) -> dict:
    return api_get("/search/repositories", {"q": q, "sort": "stars", "order": "desc", "page": page, "per_page": per_page})


def iter_repos(path: Path | None = None) -> Iterator[dict]:
    """逐行读 repos.jsonl.gz（原始层只服务机器，人类可读内容全在 MD）。"""
    p = Path(path) if path else DATA / "repos.jsonl.gz"
    with gzip.open(p, "rt", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def write_repos(repos: Iterable[dict], path: Path | None = None) -> int:
    p = Path(path) if path else DATA / "repos.jsonl.gz"
    p.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with gzip.open(p, "wt", encoding="utf-8") as f:
        for r in repos:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1
    return n
