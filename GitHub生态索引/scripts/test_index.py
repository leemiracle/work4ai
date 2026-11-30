"""合成夹具单元测试。运行：python -m pytest "GitHub生态索引/scripts/test_index.py" -q（或直接 python 该文件）。"""
import datetime as dt
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gh_common  # noqa: E402
import fetch_explore  # noqa: E402


def test_seeds_yaml_shape():
    cfg = gh_common.load_yaml(gh_common.BASE / "seeds.yaml")
    assert len(cfg["list_seeds"]) == 8, "清单型种子必须 8 个（spec D1）"
    assert len(cfg["subject_seeds"]) == 5, "主题型种子必须 5 个（spec D5）"
    assert cfg["subject_top_k"] == 150
    assert cfg["mirrors"][-1] == "https://github.com", "直连兜底必须排在镜像列表最后"
    assert cfg["explore_repo"] == "github/explore"


def test_write_and_iter_repos_roundtrip(tmp_path):
    rows = [
        {"id": 1, "full_name": "a/b", "stars": 5, "topics": ["x"], "seed_kind": ["list"]},
        {"id": 2, "full_name": "c/d", "stars": 0, "topics": [], "seed_kind": ["subject"]},
    ]
    p = tmp_path / "repos.jsonl.gz"
    assert gh_common.write_repos(rows, p) == 2
    assert [r["id"] for r in gh_common.iter_repos(p)] == [1, 2]


def test_api_get_offline_403_classification(monkeypatch):
    """R6：api_get 离线行为——限速 403 睡后重试；非限速 403 立即三要素报错；末次尝试后不空睡。"""
    import io, json, urllib.error
    calls = {"n": 0, "sleeps": []}

    class Resp(io.BytesIO):
        def __enter__(self): return self
        def __exit__(self, *a): return False

    def mk(body: bytes, status: int, headers: dict):
        return urllib.error.HTTPError("https://api.github.com/x", status, "x", headers, io.BytesIO(body))

    monkeypatch.setattr(gh_common, "token", lambda: None)
    monkeypatch.setattr(gh_common.time, "sleep", lambda s: calls["sleeps"].append(s))

    def urlopen_rate_limited(req, timeout=None):
        calls["n"] += 1
        if calls["n"] == 1:
            raise mk(json.dumps({"message": "API rate limit exceeded"}).encode(), 403,
                     {"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": str(int(time.time()) + 1)})
        return Resp(json.dumps({"ok": 1}).encode())
    monkeypatch.setattr(gh_common.urllib.request, "urlopen", urlopen_rate_limited)
    assert gh_common.api_get("/x") == {"ok": 1} and calls["n"] == 2 and len(calls["sleeps"]) == 1

    def urlopen_forbidden(req, timeout=None):
        calls["n"] += 1
        raise mk(json.dumps({"message": "Resource not accessible by integration"}).encode(), 403, {})
    monkeypatch.setattr(gh_common.urllib.request, "urlopen", urlopen_forbidden)
    calls["n"] = 0
    with pytest.raises(RuntimeError, match="访问被拒"):
        gh_common.api_get("/x")
    assert calls["n"] == 1                                   # 立即报错，无重试

    def urlopen_500(req, timeout=None):
        calls["n"] += 1
        raise mk(b"", 500, {})
    monkeypatch.setattr(gh_common.urllib.request, "urlopen", urlopen_500)
    calls["n"] = 0; calls["sleeps"].clear()
    with pytest.raises(RuntimeError, match="请求失败 3 次"):
        gh_common.api_get("/x", max_retry=3)
    assert calls["n"] == 3 and len(calls["sleeps"]) == 2     # 末次尝试后不睡


SAMPLE_FM = """---
aliases: python3, python2, py
created_by: Guido van Rossum
display_name: Python
related: language, ruby
released: February 20, 1991
short_description: Python is a dynamically typed programming language.
topic: python
---
Here are 1,234 public repositories matching this topic...
"""


def test_parse_index_md_frontmatter():
    rec = fetch_explore.parse_index_md(SAMPLE_FM)
    assert rec == {"name": "python", "display_name": "Python",
                   "description": "Python is a dynamically typed programming language.",
                   "aliases": ["python3", "python2", "py"], "released": "February 20, 1991", "related": ["language", "ruby"]}
    legacy = "---\nname: py-legacy\ndescription: Old-style\naliases:\n  - a\n  - b\n---\nbody"
    rec2 = fetch_explore.parse_index_md(legacy)
    assert rec2["name"] == "py-legacy" and rec2["description"] == "Old-style" and rec2["aliases"] == ["a", "b"] and rec2["related"] == []


def test_collect_reads_every_topic_dir(tmp_path):
    d = tmp_path / "topics"
    for name in ("b-topic", "a-topic"):
        (d / name).mkdir(parents=True)
        (d / name / "index.md").write_text(SAMPLE_FM, encoding="utf-8")
    (d / "not-a-topic").write_text("skip", encoding="utf-8")       # 非目录条目必须跳过
    got = fetch_explore.collect(d)
    assert [g["dir"] for g in got] == ["a-topic", "b-topic"]        # 排序稳定
    assert all(g["name"] == "python" for g in got)
    # frontmatter 缺 topic/name → name 回落目录 slug（R7）
    d2 = tmp_path / "topics2"
    (d2 / "orphan").mkdir(parents=True)
    (d2 / "orphan" / "index.md").write_text("---\ndisplay_name: X\n---\nbody", encoding="utf-8")
    assert fetch_explore.collect(d2)[0]["name"] == "orphan"


def test_parse_index_md_edge_cases():
    assert fetch_explore.parse_index_md("") == {"name": None, "display_name": None, "description": None, "aliases": [], "released": "", "related": []}
    bad = "---\naliases: [unclosed\n---\nbody"
    assert fetch_explore.parse_index_md(bad)["name"] is None            # YAML 错误不抛，按空处理
    assert fetch_explore.parse_index_md("---\n- just\n- a list\n---\n")["name"] is None   # 非映射同样按空处理
    num = "---\ntopic: 2023\nreleased: 2014\nshort_description: d\n---\n"
    rec = fetch_explore.parse_index_md(num)
    assert rec["name"] == "2023" and isinstance(rec["name"], str) and rec["released"] == "2014"


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-q"]))
