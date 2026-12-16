# 讲透 huggingface-skills（HF Agent Skills 技能库）

> 源仓：github.com/huggingface/skills · 本地 `/usr-data/data2/repos/agent-repos/huggingface/skills` @80f9fa5（"Sync HF CLI skill from huggingface_hub@v2.0.0 (#261)"）
> 主题：Agent Skills 标准的官方技能库——25 技能 × 四客户端分发 × HF Jobs 训练/SageMaker 部署/Spaces 构建三线 + 生成物总装流水线

## 全链状态表

| 阶段 | 状态 | 产物 |
|---|---|---|
| understand 图谱 | ✅ 376n/439e/14 层/16 步 tour，validator 0 issues 0 warnings，fingerprints 200 文件基线@80f9fa53 | 仓内 `.understand-anything/knowledge-graph.json` |
| ONBOARDING | ✅ 8 节 5516 非空白字符，43 文件锚（15+ 达标） | `onboarding/ONBOARDING.md` |
| explain | ✅ 6 篇，六节结构，非空白 2063-2842 字符/篇，合计 ~14k | `explain/01-06` |

## explain 索引

1. `explain/01-marketplace-与多客户端分发.md` —— marketplace 内外双轨清单、四客户端入口、.mcp.json 单 server 设计
2. `explain/02-generate-agents-生成物总装器.md` —— 单一事实源→四处生成物、publish 版本编排、三层质量防线
3. `explain/03-sagemaker-production-defaults-部署脚本族.md` —— _common 共享层、实时/异步/缩零三部署器、teardown 逆序对称
4. `explain/04-huggingface-llm-trainer-训练主技能.md` —— TRL×HF Jobs 主技能、references 十篇深水区、Hub 保存纪律
5. `explain/05-train-sentence-transformers-嵌入训练百科.md` —— "router not manual" 范式、四族编码器×损失/评估器矩阵、承重脚手架警告
6. `explain/06-apps-榜单与quests-勘误线.md` —— 双榜单采集器、quests 活动线、两处 CI/文档失配勘误

## 源码级勘误（引用前必读）

1. **push-quests.yml 永不自动触发**：`on.push.paths: 'quests/**'`（L8）与实际 `apps/quests/` 不匹配；L31 上传命令亦用根相对 `quests`（本地不存在）。
2. **03_publish-hub-dataset.md 死链**：L11/L20/L37/L40 引用不存在的 `hf-datasets/scripts/dataset_manager.py`；L68-70 相对链 `../../hf-datasets/*` 全断（实际技能为 `skills/huggingface-datasets/`，无 scripts/）。
3. **hf-mcp 独立技能树**：`hf-mcp/skills/hf-mcp/SKILL.md` 不在 25 技能 marketplace 清单内，与主 `skills/` 目录平级独立。
4. **fast-agent-log.jsonl 游离日志**：fast_agent 库 2026-06-19 session WARNING 残留，非功能件。
5. **_common.py docstring 滞后**：只列 deploy.py/deploy_async.py，deploy_ic.py 同样 import（imports 边实证）。
6. **dataset_inspector.py 416 行**（批摘要记 417，wc 实测 416）；estimate_cost.py 149 行。

—— 2026-11-17 understand 全链收官（22 批已由前会话落盘，本会话 merge→phase4→layers/tour→finalize→onboarding→explain→归档）
