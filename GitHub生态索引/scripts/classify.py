"""赛道解析（R23 加权评分，R26 兜底）：overrides 绝对优先 → 关键词命中仓库名 +5 / 命中描述 +3（每赛道各只记一次）
→ 每个被某赛道拥有的 topic 为该赛道 +2，每赛道最多计 TOPIC_CAP 个不同 topic（防止靠标签广度刷分）
→ 取最高分，平分按 priority 先者 → 无任何得分时才看内容农场签名（farm_signatures → farm_track）→ default_track。纯函数，可测。"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gh_common import BASE, load_yaml  # noqa: E402

W_NAME, W_DESC, W_TOPIC = 5, 3, 2
TOPIC_CAP = 3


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
        self.topic_index: dict[str, list[str]] = {}      # topic(小写) → 拥有它的赛道（按 priority 排好；一个 tag 可被多个赛道拥有）
        for tid in self.priority:
            for tp in self.tracks.get(tid, {}).get("topics") or []:
                self.topic_index.setdefault(tp.lower(), []).append(tid)
        self.farm_sigs: list[re.Pattern] = [re.compile(p, re.I) for p in (cfg.get("farm_signatures") or [])]
        self.farm_track: str = cfg.get("farm_track") or self.default
        self.tracks_cfg: dict = cfg
        self.other_gate: float = float(cfg.get("other_gate", 0.10))     # other 占比门（build_index exit 1 阈值），tracks.yaml 顶层可调


def load_rules(path: Path | None = None) -> Rules:
    return Rules(load_yaml(path or BASE / "tracks.yaml"))


def resolve_track(rec: dict, rules: Rules) -> str:
    fn = (rec.get("full_name") or "").lower()
    if fn in rules.overrides:
        return rules.overrides[fn]
    name = fn.split("/", 1)[-1]                      # 仓库名（不含 owner）是最强信号
    desc = (rec.get("description") or "").lower()
    score: dict[str, int] = {}
    for tid in rules.priority:                       # 关键词：名 +5，描述 +3（每赛道各只记一次）
        pats = rules.kw.get(tid, [])
        if any(p.search(name) for p in pats):
            score[tid] = score.get(tid, 0) + W_NAME
        if desc and any(p.search(desc) for p in pats):
            score[tid] = score.get(tid, 0) + W_DESC
    owned: dict[str, set[str]] = {}                  # topic：每赛道计被拥有的不同 tag 数，最多 TOPIC_CAP 个，每个 +2
    for tp in rec.get("topics") or []:
        for tid in rules.topic_index.get(tp.lower(), []):
            owned.setdefault(tid, set()).add(tp.lower())
    for tid, tps in owned.items():
        score[tid] = score.get(tid, 0) + W_TOPIC * min(len(tps), TOPIC_CAP)
    if score:
        return max(score.items(), key=lambda kv: (kv[1], -rules.priority.index(kv[0])))[0]
    if any(sig.search(f"{name} {desc}") for sig in rules.farm_sigs):   # 兜底：仅在无任何 topic/关键词得分时
        return rules.farm_track
    return rules.default
