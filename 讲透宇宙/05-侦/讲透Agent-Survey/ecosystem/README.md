# SYNTHESIS · agent-repos 全仓群解析与综合（2026-11-09）

> 任务：①ars2 增量 deepwiki 轮（1212 未收录重探+新集群全量抓）②全仓群结构化解析 ③跨仓综合报告。
> 台账：`../deepwiki-batch/PROGRESS-synth.md`（全程实录）· 本目录数据与报告如下。

## 产物索引

| 文件 | 内容 |
|---|---|
| [REPORT.md](REPORT.md) | 主报告：集群结构/主题版图/DeepWiki 覆盖版图/本轮战果/工程信号 |
| [REPRESENTATIVE.md](REPRESENTATIVE.md) | 代表项目深析 12+ 仓（openclaw/superpowers/deepseek-harness/claw-code/prompts.chat/codex/dify/transformers/HKUDS 三连/ghidra） |
| [BLINDSPOTS.md](BLINDSPOTS.md) | 盲区分析：1214 未收录结构/B 层缺口 6 仓/research-artifact 7%/收录转化时间规律 |
| [PROGRESS.md](PROGRESS.md) | 阶段台账摘要 |
| DATA/repos-scored.tsv | **主数据表**：2549 仓 × 14 列（slug/org/stars/tier/topic/活跃/规模/语言/deepwiki 覆盖） |
| DATA/repos-parsed.tsv | 原始采集（path/slug/last_commit/n_files/langs/readme_head） |
| DATA/star-ars2.tsv | 本轮 34 仓 star 补齐 |
| DATA/collect_parse.py · classify_join.py · fetch_stars_ars2.py | 可重跑脚本（幂等） |

## 状态表：agent-repos DeepWiki 覆盖（2026-11-09 终态）

| 组 | 收录 TRUE_100 | 未收录 | 覆盖率 |
|---|---|---|---|
| agent-projects（63） | 63 | 0 | 100% |
| anthropics（72） | 49 | 23 | 68% |
| allenai（413） | 116 | 296+1 | 28% |
| google-deepmind（324） | 110 | 214 | 34% |
| huggingface（296） | 136 | 161 | 46% |
| HKUDS（24 唯一 slug） | 22（21 本轮+AutoAgent 存量；nanobot 双 clone 镜像重复已并） | 2 | 92% |
| microsoft（229） | 180 | 53 | 77% |
| NVIDIA（644） | 283 | 362 | 44% |
| openai（135） | 111 | 25 | 82% |
| openJiuwen-ai（26） | 20 | 5 | 80% |
| prompt（5） | 5（4 本轮+x1xhlol 存量） | 0 | 100% |
| repo/awesome 集群+散组（~130） | ~98（awesome 系几乎全收） | ~73 | ~57% |
| ghidra（1） | 1（本轮） | 0 | 100% |
| **合计（path 2554 行；含旧 slug 镜像行）** | **1325** | **1211** | ~51.9%（A 层 243 真未收录 3 · B 层 391） |

## 终态：每仓至少一层知识产物（2026-11-10 05:28）

| 层 | 仓数 | 说明 |
|---|---|---|
| DeepWiki TRUE_100 | 1325（path 口径） | 结构全层级对账零缺口 |
| repo-docs 兜底 | **1198** | 全部未收录仓仓内文档收割（≤300md+README 任意扩展） |
| 无文档仓 | 13 | GitHub 侧空仓 5（ADLR/SKA×2/starling/hugs）+ 纯代码无 README 8（egl-gbm/nvidia-xconfig 等），客观无文档可收 |
| meta | 18 | 自建/非 GitHub/GONE/旧 slug 镜像行 |

= **agent-repos 2554 仓知识覆盖 100%（三层分流）**；A 层 243 中 deepwiki 240 + repo-docs 3（e2b/privateGPT/swe-agent）

## 关键数字速记

- 本轮（ars2）：1245 重探 → **31 新收录 31/31 TRUE_100**；原 1212 队列 11 天转化 5 仓（0.41%）
- 生态：Python 51% · 61% 仓 2026 年活跃 · A 层 243 仓（+23 star 补齐 +5 改名新家）中 coding-agent+skills 生态占 star 头部
- 改名仓新家 5/5 收录（crewAI/llama_index/letta/agno/DB-GPT 全 TRUE_100，产物在讲透agent-projects/）；AgentEco 组 8 个旧 slug 空壳已清（222→214）
- 新增产物组：`work4ai/讲透HKUDS/`（21 仓）· `讲透prompt/`（4 仓）· `讲透ghidra/` · microsoft/allenai/NVIDIA 增行

## 后续队列（不在本轮范围，已有台账）

- understand 图谱：A 层队列 `deepwiki-batch/a-tier-queue.tsv` + NVIDIA 线（`nv-understand-queue.tsv`，另一实例推进中）
- 下轮重探建议：≥2 周后，复用 `ars2_worker.sh`（换状态目录断点续跑）
