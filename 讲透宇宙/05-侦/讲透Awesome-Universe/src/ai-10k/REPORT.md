# AI × star≥10k 统计报告（2026-11-19）

> 用户令「awesome-universe 和 AI 相关、star≥10k、先统计下」。两级宇宙 + ungh.cc 全量 star 补抓 + canonical 改名去重，当日闭环。

## 终版数字

| 层 | 范围 | AI 相关 | star≥10k |
|---|---|---|---|
| Layer 1 | 482 索引仓本体（star 原生全） | 81 | **34** |
| Layer 2 | 74,093 被索引宇宙 | 8,051（核心 4,036 ∪ 生态 6,149） | **1,008**（核心 432 + 生态 576） |

**star 段位分布（1,008 仓）**：≥100k 63 ｜ 50k-100k 145 ｜ 30k-50k 185 ｜ 10k-30k 614

**8,051 AI 宇宙全貌**：star 已知 7,562（ungh 新抓 7,069 + agent-repos 账本 493）｜ 1k-10k 2,174 ｜ <1k 4,254 ｜ 无数据 489（改名/删库/私有，miss 样本见 stars-au-miss.txt）

## 头部（canonical 去重后 Top 15）

| stars | 仓 | 层 |
|---|---|---|
| 538,861 | sindresorhus/awesome | eco（通用名录混入） |
| 467,468 | morluto/rea | eco |
| 394,733 | openclaw/openclaw | eco |
| 335,677 | vinta/awesome-python | eco（通用名录混入） |
| 327,356 | mattpocock/skills | eco |
| 319,870 | obra/superpowers | eco |
| 306,217 | affaan-m/ECC（原 everything-claude-code） | eco |
| 283,506 | deepseek-ai/deepseek-harness | core |
| 264,471 | NousResearch/hermes-agent | core |
| 234,201 | multica-ai/andrej-karpathy-skills | core |
| 227,786 | anomalyco/opencode（原 sst/opencode） | eco |
| 210,903 | n8n-io/n8n | eco |
| 202,995 | firecrawl/firecrawl（原 mendableai） | eco |
| 201,610 | tensorflow/tensorflow | core |
| 197,053 | anthropics/skills | core |

## 方法与口径（钉版）

1. **核心 AI** = slug 词元匹配（`(^|[-_/.])(ai|llm|agent|diffusion|...)([-_/.]|$)`）+ 无歧义复合词（chatgpt/stable-diffusion/machine-learning/...）。**生态认可** = 被强 AI 索引（Layer1 严格判定 ∪ 37 个精选 AI 名录）引用。
2. **假阳性级联坑**：Layer1 裸 `ai` 子串匹配 desc 会误报（h4cker/MyIP/tailwindcss），且 Layer1 假阳性会污染 Layer2 的「被引」判定（redis 经 awesome-data-engineering 混入）→ 词元严格 + 白名单修复。
3. **改名去重两段法**：①(stars,pushedAt) 签名分组抓同快照对（14 组）→ ②全量 ungh canonical 字段归一（缓存时差对如 Auto-GPT/AutoGPT 差 264 star 漏网）→ 1,134 → **1,008**（合并 110 个旧名：ECC/pytorch-lightning 三代/ollama/jina→serve/kornia/Recommenders 等，全表见 renamed-dup.txt）。
4. **生态层含通用名录混入**（sindresorhus/awesome、vinta/awesome-python 被 AI 索引「see also」引用）：严格口径取核心 432，宽口径 1,008。2026 新一代 AI 工具普遍不带 ai/agent 词（claw/ponytail/rea/ECC），slug 词元法系统性低估——生态层正是为它们设的。
5. ungh.cc 免限额通道（另一会话 11-19 同款）；rea 467k/openclaw 395k 与 ars2 轮 core API 验真口径一致（2026 star 通胀实况）。

## 产物清单

- `A-10k-ONLY.tsv` — 1,008 仓终版（slug/stars/pushedAt/ai_signal/cited_by，canonical 去重）
- `ai-10k-FINAL.tsv` — 8,051 AI 宇宙全量（同构）
- `ai-universe.tsv` — 分类中间态（tier 列）· `stars-au.tsv` — 7,069 原始抓取 · `renamed-dup.txt` · `stars-au-miss.txt`（120 miss）
- `fetch_stars_ungh.py` — 可复跑（断点=已有 slug 跳过）

## DeepWiki 知识层（2026-11-19 17:08-17:4x ✅ 1008/1008 收官）

- **三层分流终态：DeepWiki TRUE_100 = 997（42,244 页 / 1015.8 MB）· repo-docs = 11 · 空仓 = 0**——每仓至少一层知识产物达成。
- 抓取：MCP 通道 dw_fetch_mcp.py 10 并发 12 分钟全量派发（738 一次过 exit0）；dw_reconcile_dir.py --write 终判 257 假阴性全 TRUE_100；2 仓手工终判（重音符号归一化盲区：Pokémon→pok-mon / MULTI·ON→multi-on 假 MISSING，页在盘上，兼破 agent 轮 agents-course 20/21 悬案）；matplotlib 上游 502 重试即愈。
- 产物根：`~/ai/work4ai/讲透宇宙/05-侦/讲透AI-10K/`（README 状态表+四坑钉版在彼处）。
- 台账：`deepwiki-batch/`（worklist 1008 / status / logs / reconcile-result.tsv / dw_worker+driver+repodocs_driver）。
- understand/onboard/explain 未做（1,008 仓体量，待裁决）。
