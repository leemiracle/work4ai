#!/usr/bin/env python3
"""渲染 agent 提示词：python render_prompt.py <full|diff|tombstone> <name>
从 outline.yaml 取条目，替换 prompts/<kind>.md 中的占位符后打印。"""
from __future__ import annotations
import sys
from pathlib import Path
import yaml

R = Path(__file__).resolve().parent
LAYER_DESC = {"A": "A 自有 AI/研究项目", "B": "B 自有知识库", "C": "C 外部参考库",
              "D": "D 基建/工具/工作目录", "E": "E 非资产"}


def render(kind: str, name: str, root: Path = R) -> str:
    outline = yaml.safe_load((root / "outline.yaml").read_text(encoding="utf-8"))
    it = next(i for i in outline["items"] if i["name"] == name)
    tpl = (root / "prompts" / f"{kind}.md").read_text(encoding="utf-8")
    sub = {"{name}": name, "{path}": it["path"], "{tier}": it["tier"],
           "{layer_desc}": LAYER_DESC[it["tier"]], "{scale}": it["scale"], "{status}": it["status"],
           "{out_path}": str(root / "results" / f"{name}.json"), "{fields_path}": str(root / "fields.yaml"),
           "{work4ai_root}": str(root.parents[1]), "{example_path}": str(root / "results" / "agi-venture.json"),
           "{v1_json}": str(root / "results" / f"{name}.json"), "{fate_hint}": it.get("fate", "")}
    for k, v in sub.items():
        tpl = tpl.replace(k, v)
    return tpl


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("full", "diff", "tombstone"):
        print(__doc__); sys.exit(2)
    print(render(sys.argv[1], sys.argv[2]))
