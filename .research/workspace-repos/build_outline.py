#!/usr/bin/env python3
"""inventory TSV → outline.yaml v2（items + 分批）。

分批规则（spec §5/§6）：tombstone 全部一批；refresh（v1 已有卡）按 ≤4 一批且 >100MB 每批 ≤2（diff 组，与 full 同贪心规则——下轮刷新全部 full 都会变 refresh）；
其余 full 按 TSV 顺序（已按 layer, -size 排序）贪心装批：每批 ≤4，>100MB 条目每批 ≤2；appendix 不入批。
"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
import yaml

RESEARCH = Path(__file__).resolve().parent
LARGE_BYTES = 100 * 1024 * 1024
BATCH = 4
MAX_LARGE = 2
KIND = {"git-repo": "git-repo", "dir": "dir", "file": "file", "gone": "gone"}


def read_tsv(p: Path) -> list[dict]:
    lines = p.read_text(encoding="utf-8").splitlines()
    hdr = lines[0].split("\t")
    return [dict(zip(hdr, l.split("\t"))) for l in lines[1:] if l.strip()]


def chunk_plain(items: list[dict]) -> list[list[dict]]:
    return [items[i:i + BATCH] for i in range(0, len(items), BATCH)]


def chunk_greedy(items: list[dict]) -> list[list[dict]]:
    batches: list[list[dict]] = []
    for it in items:
        if not batches or len(batches[-1]) >= BATCH:
            batches.append([it])
            continue
        large = sum(1 for x in batches[-1] if int(x["size_bytes"]) > LARGE_BYTES)
        if int(it["size_bytes"]) > LARGE_BYTES and large >= MAX_LARGE:
            batches.append([it])
            continue
        batches[-1].append(it)
    return batches


def make_outline(rows: list[dict], v1_cards: set[str]) -> dict:
    items, tom, refresh, fresh = [], [], [], []
    for r in rows:
        item = {"name": r["name"], "tier": r["layer"], "layer": r["layer"], "kind": KIND[r["kind"]],
                "path": rf"C:\workspace\{r['name']}", "status": r["status"], "depth_tier": r["depth_tier"],
                "scale": f"{r['size']} / {r['files']} 文件 / 末次提交 {r['last_commit']}", "description": ""}
        if r["depth_tier"] == "tombstone":
            item["fate"] = r["fate"]; tom.append(item)
        elif r["depth_tier"] == "appendix":
            item["note"] = r["note"]
        elif r["name"] in v1_cards:
            item["refresh"] = True; refresh.append(r)
        else:
            fresh.append(r)
        items.append(item)
    batches = [{"id": "T1", "group": "tombstone", "items": [i["name"] for i in tom]}]
    batches += [{"id": f"D{k + 1}", "group": "diff", "items": [x["name"] for x in b]}
                for k, b in enumerate(chunk_greedy(refresh))]
    batches += [{"id": f"F{k + 1}", "group": "full", "items": [x["name"] for x in b]}
                for k, b in enumerate(chunk_greedy(fresh))]
    return {
        "version": 2, "supersedes": "v1 2026-08-15（git 806cb7382 历史）",
        "topic": f"C:\\workspace 本地仓库全景迭代 v2（{len(rows)} 行账本 = {len(rows) - len(tom)} 磁盘 + {len(tom)} 墓碑）",
        "created": "2026-12-01", "source": "inventory-2026-12.tsv",
        "purpose": "活的刷新、死的立碑、缺的补齐、非资产归档列名；产出 results/*.json → 本地仓库全景 v2",
        "items": items,
        "execution": {"batch_size": BATCH, "items_per_agent": 1, "agent_type": "general-purpose",
                      "agent_type_note": "v1 标 explore/每agent 2仓；v2 需写文件故用 general-purpose，且每 agent 恰一张卡、批内并行",
                      "output_dir": str(RESEARCH / "results"),
                      "large_threshold_mb": 100, "max_large_per_batch": MAX_LARGE, "batches": batches},
        "merge_strategy": {
            "A层": "完整卡 + 讲透系列桥接候选（只列不执行，执行属子项目②）",
            "B层": "完整卡 + 互链候选", "C层": "考古卡 + 素材索引",
            "D层": "结构卡（代码维度/核心资产 可 [不适用]）", "墓碑": "只记 fate",
            "汇总": "results 齐全 → build_panorama.py 生成本地仓库全景 v2"},
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tsv", type=Path, default=RESEARCH / "inventory-2026-12.tsv")
    ap.add_argument("--out", type=Path, default=RESEARCH / "outline.yaml")
    ap.add_argument("--v1-cards", type=Path, default=RESEARCH / "results")
    a = ap.parse_args()
    v1 = {p.stem for p in a.v1_cards.glob("*.json")}
    doc = make_outline(read_tsv(a.tsv), v1)
    a.out.write_text(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")
    bx = doc["execution"]["batches"]
    print(f"wrote {a.out}: items={len(doc['items'])} batches={len(bx)} "
          f"({', '.join(f'{b['id']}:{len(b['items'])}' for b in bx)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
