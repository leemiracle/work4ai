#!/usr/bin/env python3
"""cite_prior — 引文孤点先验查询（DEEP-ANALYSIS-20261119 建议3 落地）

用法: python3 cite_prior.py org/repo [org/repo2 ...] [--tsv PATH]
输出每仓一行: slug <TAB> 被引 <TAB> 先验
  孤点(被引=1 或不在库) → VERIFY_FIRST  （选型未获社区共识，必须最小验证后再投入）
  弱共识(2-4)           → SPOT_CHECK     （抽验关键声明）
  簇核(≥5)              → TRUST_CITED    （社区共识已解决选型，可直接采信+省验证成本）
依据: indexed-universe.tsv 74,093 项目引文分布（83.6% 孤点/≥10 仅 47）——
      被引超出 1 后区分度集中在簇核，结构信号 > 计数值。
"""
import argparse

DEF = "/usr-data/data2/aiplus/awesome-universe/indexed-universe.tsv"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slugs", nargs="+")
    ap.add_argument("--tsv", default=DEF)
    a = ap.parse_args()
    cite = {}
    for l in open(a.tsv):
        f = l.rstrip("\n").split("\t")
        if len(f) >= 2 and f[1].isdigit():
            cite[f[0].lower()] = int(f[1])
    for s in a.slugs:
        c = cite.get(s.lower(), 0)
        prior = ("VERIFY_FIRST" if c <= 1 else "SPOT_CHECK" if c <= 4 else "TRUST_CITED")
        print(f"{s}\t{c}\t{prior}")

if __name__ == "__main__":
    main()
