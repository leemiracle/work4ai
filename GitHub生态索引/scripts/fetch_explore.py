"""稀疏克隆 github/explore 只拉 topics/，解析每个 topics/<name>/index.md 的 frontmatter → data/explore_topics.json。

不耗 API。镜像优先（seeds.yaml mirrors，直连兜底）；全部失败 → 降级 contents API 只取目录名（封顶 1000，标 incomplete）。
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gh_common import BASE, DATA, api_get, load_yaml, log, now_iso, setup_stdout, write_json  # noqa: E402

FM = re.compile(r"^---\s*\n(.*?)\n---\s*\n?", re.S)


def parse_index_md(text: str) -> dict:
    m = FM.match(text)
    meta = (yaml.safe_load(m.group(1)) if m else None) or {}
    return {
        "name": meta.get("name"),
        "display_name": meta.get("display_name"),
        "description": meta.get("description"),
        "aliases": list(meta.get("aliases") or []),
        "released": str(meta.get("released") or ""),
    }


def collect(topics_dir: Path) -> list[dict]:
    out = []
    for d in sorted(p for p in topics_dir.iterdir() if p.is_dir()):
        f = d / "index.md"
        if f.exists():
            rec = parse_index_md(f.read_text(encoding="utf-8", errors="replace"))
            rec["dir"] = d.name
            out.append(rec)
    return out


def sparse_clone(mirrors: list[str], repo: str, dest: Path) -> str | None:
    """逐镜像尝试 `git clone --depth 1 --filter=blob:none --sparse` + `sparse-checkout set topics`。成功返回镜像 URL。"""
    for m in mirrors:
        url = f"{m.rstrip('/')}/{repo}"
        r = subprocess.run(["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse", url, str(dest)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
        if r.returncode != 0:
            log(f"克隆失败 {url}: {(r.stderr or '').strip()[:160]}")
            shutil.rmtree(dest, ignore_errors=True)
            continue
        r2 = subprocess.run(["git", "-C", str(dest), "sparse-checkout", "set", "topics"],
                            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
        if r2.returncode != 0:
            log(f"sparse-checkout 失败 {url}: {(r2.stderr or '').strip()[:160]}")
            shutil.rmtree(dest, ignore_errors=True)
            continue
        return m
    return None


def fallback_names(repo: str) -> list[str]:
    """降级：contents API 一次返回 ≤1000 个条目，只有目录名，无描述。"""
    items = api_get(f"/repos/{repo}/contents/topics")
    return [x["name"] for x in items if x.get("type") == "dir"]


def main() -> int:
    setup_stdout()
    cfg = load_yaml(BASE / "seeds.yaml")
    repo = cfg["explore_repo"]
    tmp = Path(tempfile.mkdtemp(prefix="gh-explore-"))
    dest = tmp / "explore"
    src = sparse_clone(cfg["mirrors"], repo, dest)
    if src:
        topics = collect(dest / "topics")
        incomplete, how = False, f"sparse-clone via {src}"
    else:
        log("稀疏克隆全部失败 → 降级 contents API（封顶 1000，仅目录名）")
        topics = [{"name": n, "display_name": None, "description": None, "aliases": [], "released": "", "dir": n}
                  for n in fallback_names(repo)]
        incomplete, how = True, "contents-api fallback"
    shutil.rmtree(tmp, ignore_errors=True)
    write_json({"snapshot": now_iso(), "repo": repo, "source": how, "incomplete": incomplete,
                "count": len(topics), "topics": topics}, DATA / "explore_topics.json")
    log(f"explore_topics.json 写入 {len(topics)} 条 (incomplete={incomplete}, {how})")
    if not topics:
        log("什么错: 策展 topic 为 0 条 为什么: 克隆与 API 均失败 怎么修: 检查网络/镜像后重跑")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
