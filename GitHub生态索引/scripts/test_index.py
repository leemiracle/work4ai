"""合成夹具单元测试。运行：python -m pytest "GitHub生态索引/scripts/test_index.py" -q（或直接 python 该文件）。"""
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gh_common  # noqa: E402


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


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-q"]))
