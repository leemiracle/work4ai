# GitHub 生态索引 · awesome 全集 × topic 骨架 × 对接讲透宇宙

> 导航入口。设计见 [`docs/superpowers/specs/2026-12-01-GitHub生态索引-design.md`](../docs/superpowers/specs/2026-12-01-GitHub生态索引-design.md)。

<!-- STATS:START -->
（数据快照与三重校验数字待首次抓取后由 `render_docs.py` 回填）
<!-- STATS:END -->

## 五层产物

| 层 | 文件 | 内容 |
|---|---|---|
| L0 数据 | [`data/repos.jsonl.gz`](data/) | 一仓一行：full_name/★/forks/desc/topics[]/language/archived/created/pushed/source_topics/seed_kind |
| L1 topic | [`02-topic全景与共现.md`](02-topic全景与共现.md) · `data/topics.json` · `data/topic_cooccur.csv` · `data/explore_topics.json` | topic 聚合 + 共现簇 + github/explore 策展骨架 |
| L2 赛道 | [`01-awesome赛道全景.md`](01-awesome赛道全景.md) | ~40 赛道 × Top15 列表 + 分布 |
| L3 对接 | [`03-对接矩阵.md`](03-对接矩阵.md) | 赛道 → 讲透宇宙/前沿专题 的 ✅🟡❌ 实测覆盖 + 缺口 + 反向表 |
| L4 角色 | [`04-角色学习路径.md`](04-角色学习路径.md) | 角色 → 赛道 → 列表 + 仓库篇目 + 能力检查点 |

## 刷新方法

```bash
python "GitHub生态索引/scripts/fetch_explore.py"    # 策展 topic 骨架（稀疏克隆，不耗 API）
python "GitHub生态索引/scripts/fetch_awesome.py"    # 种子抓取（未认证约 50 分钟；可随时中断续传）
python "GitHub生态索引/scripts/build_index.py"      # 聚合/归类/覆盖 → data/index_summary.json
python "GitHub生态索引/scripts/render_docs.py"      # 生成 01–04
python -m pytest "GitHub生态索引/scripts/test_index.py" -q
```
