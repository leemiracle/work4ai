# 讲透minimind（组索引）

[jingyaogong/minimind](https://github.com/jingyaogong/minimind) 三件套：从零预训练教学级 LLM（minimind）→ 多模态（minimind-v）→ RL 后训练（minimind-o）。2026-11-26 随 Agentic 方法论战役 P8 入线。

## 状态表

| 单元 | 仓 | 本地克隆（/usr-data/data2/repos/agent-repos/jingyaogong/） | DeepWiki | repo-docs | understand/onboard/explain |
|---|---|---|---|---|---|
| minimind | jingyaogong/minimind | ✅ @96de892（2026-11-26） | ✅ 53/53 TRUE_100 | — | ⏳ 未做 |
| minimind-v | jingyaogong/minimind-v | ✅ @041d528 | ✅ 20/20 TRUE_100 | — | ⏳ 未做 |
| minimind-o | jingyaogong/minimind-o | ✅ @b5d1bc1 | ✅ 19/19 TRUE_100 | — | ⏳ 未做 |

- DeepWiki 全部 2026-11-26 抓取，dw_reconcile_dir 全层级终判 TRUE_100（详见各 `deepwiki/_coverage-check.md`）。
- understand 图谱/onboarding/explain 未做；三仓合计 ~90 py 文件，属小仓规格，待排期。

## 提炼卡（源码级，锚到本地克隆）

| 卡 | 内容 | 路径 |
|---|---|---|
| P8 | MiniMind 三仓深析（D1-D14、贴文核实账本、与同类教学仓对照） | `/usr-data/data2/aiplus/agentic-books/projects/p8-minimind-deepdive.md` |
| P9 | 同类项目全景 38 单元（证据分级 A-E） | `/usr-data/data2/aiplus/agentic-books/projects/p9-minimind-panorama.md` |
| 原料 | 第三方贴文原文（待核实原料存档） | `/usr-data/data2/aiplus/agentic-books/projects/source-minimind-article-20261126.md` |

## 相关组

- 同类项目全景：`../讲透minimind-panorama/`（38 单元：karpathy 系/Megatron-LM/slime/trl/LLaMA-Factory/ollama/llama.cpp 等）
