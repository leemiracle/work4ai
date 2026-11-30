#!/usr/bin/env python3
"""用例卡结构验证器。读 outline.yaml → 按 depth_tier 校验 results/<name>.json。

  full      ：顶层恰 8 键（7 组 + uncertain）；基本信息 含 name/tier/kind/status/depth_tier/scale/一句话本质；
              uncertain 为数组；证据锚点.key_files 非空数组
  tombstone ：顶层只允许 基本信息(+uncertain)；基本信息 含 name/tier/status/depth_tier/fate，status ∈ 墓碑枚举
  appendix  ：不得存在 JSON
用法：
  python validate_cards.py              # 非严格：只校验已存在的 JSON + tombstone/appendix 规则 + 孤儿
  python validate_cards.py --strict     # 严格：另要求每个 full 与 tombstone 条目都有 JSON
  python validate_cards.py --v1-compat  # 回归：v1 语义（全部视为 full，不要求 status/depth_tier）
  python validate_cards.py --only a,b,c # 批内门：只校验指定条目，跳过孤儿检查
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
import yaml

RESEARCH = Path(__file__).resolve().parent
GROUPS = ["基本信息", "目录结构与知识形态", "核心资产", "代码维度", "活跃度与质量", "与work4ai关系", "证据锚点"]
BASIC_V1 = ["name", "tier", "kind", "scale", "一句话本质"]
BASIC_V2 = BASIC_V1 + ["status", "depth_tier"]
TOMB_BASIC = ["name", "tier", "status", "depth_tier", "fate"]
TOMB_STATUS = {"已收编", "已删除", "已迁移", "去向不明"}
STATUSES = {"活跃", "冻结", "冻结(有未提交)", "已收编", "已删除", "已迁移", "去向不明"}
LAYERS = {"A", "B", "C", "D", "E"}


def check_full(card: dict, name: str, v2: bool, it: dict) -> list[str]:
    """v2 口径下另做两项：status 枚举；卡 tier/status 与 outline 条目 layer/status 交叉校验（v1 口径跳过）。
    动机：下轮 build_inventory.py 翻转 status 时旧卡仍持旧值，否则 §1（取 TSV）与卡在 --strict 绿灯下互相矛盾。"""
    errs = []
    keys = list(card.keys())
    if keys != GROUPS + ["uncertain"]:
        errs.append(f"{name}: 顶层键应恰为 {GROUPS + ['uncertain']}，实得 {keys}")
    basic = card.get("基本信息", {}) if isinstance(card.get("基本信息"), dict) else {}
    errs += [f"{name}: 基本信息 缺 {k}" for k in (BASIC_V2 if v2 else BASIC_V1) if k not in basic]
    if v2:
        if basic.get("depth_tier") != "full":
            errs.append(f"{name}: depth_tier 应为 full")
        if basic.get("tier") not in LAYERS:
            errs.append(f"{name}: tier 非法 {basic.get('tier')!r}")
        if basic.get("status") not in STATUSES:
            errs.append(f"{name}: status 非法 {basic.get('status')!r}")
        if basic.get("tier") != it.get("layer") or basic.get("status") != it.get("status"):
            errs.append(f"{name}: 卡 tier/status ({basic.get('tier')},{basic.get('status')}) "
                        f"与 outline ({it.get('layer')},{it.get('status')}) 不一致")
    if not isinstance(card.get("uncertain"), list):
        errs.append(f"{name}: uncertain 须为数组")
    kf = card.get("证据锚点", {}).get("key_files") if isinstance(card.get("证据锚点"), dict) else None
    if not isinstance(kf, list) or not kf:
        errs.append(f"{name}: 证据锚点.key_files 须为非空数组")
    return errs


def check_tombstone(card: dict, name: str) -> list[str]:
    errs = []
    extra = set(card) - {"基本信息", "uncertain"}
    if extra:
        errs.append(f"{name}: 墓碑卡不得含 {sorted(extra)}")
    basic = card.get("基本信息", {}) if isinstance(card.get("基本信息"), dict) else {}
    errs += [f"{name}: 墓碑 基本信息 缺 {k}" for k in TOMB_BASIC if k not in basic]
    if basic.get("status") not in TOMB_STATUS:
        errs.append(f"{name}: 墓碑 status 非法 {basic.get('status')!r}")
    if basic.get("depth_tier") != "tombstone":
        errs.append(f"{name}: depth_tier 应为 tombstone")
    if "uncertain" in card and not isinstance(card["uncertain"], list):
        errs.append(f"{name}: uncertain 须为数组")
    return errs


def validate(outline: dict, results: Path, strict: bool, v1_compat: bool,
              only: set[str] | None = None) -> list[str]:
    errs: list[str] = []
    items = outline.get("items", [])
    names = [i["name"] for i in items]
    if len(names) != len(set(names)):
        errs.append("outline 存在重名条目")
    if only is not None:
        unknown = only - {i["name"] for i in items}
        if unknown:
            return [f"--only 含 outline 未定义的条目：{sorted(unknown)}"]
    for it in items:
        name = it["name"]
        if only is not None and name not in only:
            continue
        p = results / f"{name}.json"
        depth = "full" if v1_compat else it.get("depth_tier", "full")
        if depth == "appendix":
            if p.exists():
                errs.append(f"{name}: appendix 条目不得有 JSON（{p.name}）")
            continue
        if not p.exists():
            if strict:                                   # full 与 tombstone 均须有卡；appendix 已在上方 continue
                errs.append(f"{name}: 缺 results/{name}.json")
            continue
        try:
            card = json.loads(p.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            errs.append(f"{name}: JSON 解析失败 {e}")
            continue
        if not isinstance(card, dict):
            errs.append(f"{name}: 顶层须为 JSON 对象，实得 {type(card).__name__}")
            continue
        if depth == "tombstone":
            errs += check_tombstone(card, name)
        else:
            errs += check_full(card, name, v2=not v1_compat, it=it)
    if only is None:
        for p in results.glob("*.json"):
            if p.stem not in names:
                errs.append(f"孤儿 JSON：{p.name} 不在 outline")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--outline", type=Path, default=RESEARCH / "outline.yaml")
    ap.add_argument("--results", type=Path, default=RESEARCH / "results")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--v1-compat", action="store_true")
    ap.add_argument("--only", default="", help="逗号分隔，只校验这些条目（批内门）；跳过孤儿检查")
    a = ap.parse_args()
    outline = yaml.safe_load(a.outline.read_text(encoding="utf-8"))
    only = set(s.strip() for s in a.only.split(",") if s.strip()) or None
    errs = validate(outline, a.results, a.strict, a.v1_compat, only)
    if errs:
        print(f"FAIL {len(errs)} 项：")
        print("\n".join(f"  - {e}" for e in errs))
        return 1
    print(f"OK outline {len(outline.get('items', []))} 条目，results 校验通过"
          f"（strict={a.strict}, v1_compat={a.v1_compat}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
