# GitHub 生态索引 · awesome 全集 × topic 骨架 × 对接讲透宇宙

> 导航入口。设计见 [`docs/superpowers/specs/2026-12-01-GitHub生态索引-design.md`](../docs/superpowers/specs/2026-12-01-GitHub生态索引-design.md)。

<!-- STATS:START -->
> **数据快照 2026-11-30**（unauthenticated · API 727 次）：39,075 仓去重入库——清单型 8 种子全量 + 主题型 5 种子 Top-150；53,139 个 topic（策展 975）；**三重校验** A 声称 50,712 = B 抓取 50,708（漂移 0.008%）· C 唯一 39,075（跨种子重叠为预期，见 02 §四）。对接 40 ✅ / 6 🟡 / 0 ❌（不含 other 兜底），缺口清单见 [03](03-对接矩阵.md)。
<!-- STATS:END -->

## 五层产物

| 层 | 文件 | 内容 |
|---|---|---|
| L0 数据 | [`data/repos.jsonl.gz`](data/) | 一仓一行：full_name/★/forks/desc/topics[]/language/archived/created/pushed/source_topics/seed_kind |
| L1 topic | [`02-topic全景与共现.md`](02-topic全景与共现.md) · `data/topics.json` · `data/topic_cooccur.csv` · `data/explore_topics.json` | topic 聚合 + 共现簇 + github/explore 策展骨架 |
| L2 赛道 | [`01-awesome赛道全景.md`](01-awesome赛道全景.md) | 47 赛道 × Top15 列表 + 分布 |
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

## agent 用法（后续会话直接调用，零网络）

所有查询只读 `data/`，默认输出 Markdown，`--json` 输出 JSON 给程序消费；在仓库根执行：

```bash
python "GitHub生态索引/scripts/query.py" stats                      # 三重校验数字与规模
python "GitHub生态索引/scripts/query.py" topic agent --top 10       # 某 topic 的头部仓 + 所属赛道 + 对接篇目
python "GitHub生态索引/scripts/query.py" track "AI Agent 与编排"     # 某赛道（id 或中文名）的 Top15 列表
python "GitHub生态索引/scripts/query.py" find "cuda kernel" --top 30 # 名称+描述正则搜索
python "GitHub生态索引/scripts/query.py" map 讲透Agent              # 反向：哪些赛道/列表对接某讲透宇宙
```

**数据 schema（`data/repos.jsonl.gz`，一仓一行）**：`id` · `full_name` · `stars` · `forks` · `description` · `topics[]` · `language` · `license` · `archived` · `created_at` · `pushed_at` · `html_url` · `source_topics[]`（命中的种子）· `seed_kind[]`（`list` 清单型 / `subject` 主题型）· `subject_ranks{}`（主题种子中的按星名次）。
**赛道规则** `tracks.yaml`、**对接真值源** `universe_map.yaml`、**种子** `seeds.yaml`——三者都是数据，改完重跑 `build_index.py` → `render_docs.py` 即可。
