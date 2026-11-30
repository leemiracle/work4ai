"""赛道解析：overrides → topics 精确（按 priority 取先）→ 关键词正则（full_name + description）→ default_track。纯函数，可测。"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gh_common import BASE, load_yaml  # noqa: E402


class Rules:
    def __init__(self, cfg: dict):
        self.tracks: dict[str, dict] = {t["id"]: t for t in cfg["tracks"]}
        self.priority: list[str] = list(cfg["priority"])
        self.default: str = cfg["default_track"]
        self.overrides: dict[str, str] = {
            k.lower(): (v["track"] if isinstance(v, dict) else v) for k, v in (cfg.get("overrides") or {}).items()
        }
        self.kw: dict[str, list[re.Pattern]] = {
            tid: [re.compile(p, re.I) for p in (self.tracks.get(tid, {}).get("keywords") or [])] for tid in self.priority
        }
        self.topic_index: dict[str, list[str]] = {}      # topic(小写) → 命中赛道（已按 priority 排好）
        for tid in self.priority:
            for tp in self.tracks.get(tid, {}).get("topics") or []:
                self.topic_index.setdefault(tp.lower(), []).append(tid)


def load_rules(path: Path | None = None) -> Rules:
    return Rules(load_yaml(path or BASE / "tracks.yaml"))


def resolve_track(rec: dict, rules: Rules) -> str:
    fn = rec["full_name"].lower()
    if fn in rules.overrides:
        return rules.overrides[fn]
    hits: list[str] = []
    for tp in rec.get("topics") or []:
        for tid in rules.topic_index.get(tp.lower(), []):
            if tid not in hits:
                hits.append(tid)
    if hits:
        return min(hits, key=rules.priority.index)
    text = f"{rec['full_name']} {rec.get('description') or ''}"
    for tid in rules.priority:
        if any(r.search(text) for r in rules.kw.get(tid, [])):
            return tid
    return rules.default
