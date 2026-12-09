"""GitHub生态索引 · 共享层：路径常量 / 限速感知的 API GET / 数据读写 / 三要素错误消息。

仅标准库 + PyYAML。所有脚本以 `python scripts/X.py` 直接运行，通过 sys.path 导入本模块。
"""
from __future__ import annotations

import gzip
import http.client
import io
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
    """原子写：先写 `<path>.tmp` 再 os.replace——中断/崩溃不会留下半截 JSON（progress.json/manifest 被截断会让续传与门禁一起失效）。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, path)


def write_json_gz(obj: Any, path: Path) -> None:
    """JSON → gzip（mtime=0，字节级可复现：同一输入两次产出的 blob 一致，git diff 不被时间戳污染）。原子写同 write_json。

    注意 GzipFile 的 filename 在 fileobj=None 时会直接打开该路径——必须传 fileobj（tmp 句柄），filename 只作头部内嵌名。
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "wb") as fh:
        with gzip.GzipFile(filename=path.name, mode="wb", fileobj=fh, mtime=0) as gz:
            with io.TextIOWrapper(gz, encoding="utf-8") as f:
                f.write(json.dumps(obj, ensure_ascii=False, indent=1))
    os.replace(tmp, path)


def read_json_gz(path: Path) -> Any:
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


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

    指数退避 30 → 60 → 120 …s，最多退避 max_retry-1 次（末次尝试不再空睡）：默认 max_retry=3 时实际序列是 30, 60。
    每条异常消息按「什么错 / 为什么 / 怎么修」三要素组织；非限速 403 与其余 4xx 不重试、立即三要素报错。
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
                raw = r.read()
            try:
                return json.loads(raw.decode("utf-8"))
            except ValueError as e:  # JSONDecodeError / UnicodeDecodeError：2xx 但非 JSON
                raise RuntimeError(
                    f"什么错: 响应非 JSON 为什么: 服务端返回异常页/截断 url={url} ({e}) 怎么修: 重试"
                ) from e
        except urllib.error.HTTPError as e:
            # 错误体只能读一次：先取出 GitHub 的 message（非 JSON 则取原始片段），各分支复用
            try:
                body = e.read().decode("utf-8", errors="replace").strip()
            except Exception:
                body = ""
            try:
                parsed = json.loads(body)
            except ValueError:
                parsed = None
            gh_msg = parsed["message"] if isinstance(parsed, dict) and isinstance(parsed.get("message"), str) else body[:160]
            why = gh_msg or e.reason
            if e.code == 422:
                raise QueryInvalid(
                    f"什么错: 查询被拒绝(422) 为什么: 语法或范围非法 ({body[:160] or e.reason}) url={url} 怎么修: 检查切片生成逻辑"
                ) from None
            remaining = e.headers.get("X-RateLimit-Remaining")
            reset = e.headers.get("X-RateLimit-Reset")
            retry_after = e.headers.get("Retry-After")
            # 429 恒为限速；403 仅当 GitHub 明说 rate limit（含 secondary）或带 Retry-After 才按限速处理，
            # 其余 403（token 权限/SAML/资源禁访）立即报错，不再误判为配额耗尽
            rate_limited = e.code == 429 or "rate limit" in gh_msg.lower() or retry_after is not None
            if e.code in (403, 429) and rate_limited:
                wait: int | None = None
                if retry_after:
                    try:
                        wait = int(retry_after)
                    except ValueError:
                        log(f"Retry-After 头非整数: {retry_after!r} → 改用指数退避")
                if wait is None and remaining == "0" and reset:
                    try:
                        wait = max(int(reset) - int(time.time()), 1) + 1
                    except ValueError:
                        log(f"X-RateLimit-Reset 头非整数: {reset!r} → 改用指数退避")
                from_backoff = False
                if wait is None:
                    wait = backoff
                    from_backoff = True
                last = attempt == max_retry
                log(f"限速(HTTP {e.code}): remaining={remaining} reset={reset} (第{attempt}次)"
                    + ("" if last else f" → 等待 {wait}s 后重试"))
                if wait > 900:
                    raise RateLimited(
                        f"什么错: 限速耗尽 为什么: 需 {wait}s 才重置, 超过单次等待上限 怎么修: 稍后重跑(断点续传)或设置 GITHUB_TOKEN"
                    )
                if last:
                    break  # 末次不再空睡，出循环交由末尾统一报错
                if from_backoff:
                    backoff *= 2       # 只有真的要重试才翻倍：末次不再消费序列，30/60 对 max_retry=3 可达（120 需 max_retry=4）
                time.sleep(wait)
                continue
            if e.code == 403:
                raise RuntimeError(
                    f"什么错: 访问被拒(403) 为什么: {why} url={url} "
                    f"怎么修: 非配额问题——检查 GITHUB_TOKEN/GH_TOKEN 权限范围/SAML 授权或对目标的访问权"
                ) from e
            if 500 <= e.code < 600:
                log(f"服务端错误 {e.code} (第{attempt}次): {why}" + ("" if attempt == max_retry else ", 30s 后重试"))
                if attempt == max_retry:
                    break
                time.sleep(30)
                continue
            hint = {
                401: "检查 GITHUB_TOKEN/GH_TOKEN 是否过期或无权限，或 unset 后以未认证模式重跑",
                404: "目标不存在（仓库已删/改名或路径写错），核对 seeds.yaml/查询路径",
                451: "仓库因 DMCA 被封，跳过该目标",
            }.get(e.code, "查看 message 后重试或调整查询")
            raise RuntimeError(
                f"什么错: HTTP {e.code} 为什么: {why} url={url} 怎么修: {hint}"
            ) from e
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException) as e:
            log(f"网络错误: {e} (第{attempt}次)" + ("" if attempt == max_retry else ", 退避后重试"))
            if attempt == max_retry:
                break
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
    """写 repos.jsonl.gz 并返回行数。mtime=0：gzip 头不嵌当前时间，同一输入字节级可复现（重跑 build 不会产生纯时间戳 diff）。
    先写 .tmp 再 os.replace（原子）：中断不会留下半截文件。"""
    p = Path(path) if path else DATA / "repos.jsonl.gz"
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    n = 0
    with open(tmp, "wb") as fh:
        with gzip.GzipFile(filename=p.name, mode="wb", fileobj=fh, mtime=0) as gz:
            with io.TextIOWrapper(gz, encoding="utf-8") as f:
                for r in repos:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
                    n += 1
    os.replace(tmp, p)
    return n
