# 讲透 agent-lightning（microsoft/agent-lightning）

RL 驱动 agent 训练框架：环境自由写、LLM 流量必经网关、算法挂 verl。三平面架构（服务/控制/训练）+ 七族示例环境。

## 全链状态

| 阶段 | 状态 | 产物 |
|---|---|---|
| 批分析（16/16 批） | 完成 | 495 节点 / 773 边 |
| merge + 悬空边修复 | 完成 | 1 条前缀错位边回补（file:→document: skills SKILL.md） |
| layers.json | 完成 | 16 层，495 节点全覆盖零重叠 |
| tour.json | 完成 | 16 步，110 引用全有效 |
| finalize + validator | 完成 | 0 issues / 0 warnings，fingerprints 140 文件 @218f1f7c |
| ONBOARDING | 完成 | 8 节，约 4200 字，行号锚 40+ |
| explain | 完成 | 6 篇（01-schemas / 02-server-app / 03-llm-proxy / 04-controller / 05-verl-trainer / 06-rollout-algos） |

## 图谱位置

- 仓库内图谱：`/usr-data/data2/repos/agent-repos/repo/agent-lightning/.understand-anything/knowledge-graph.json`（495n/773e/16 层/16 步 tour）
- 基线 commit：`218f1f7c`（fix(controller): fail fast for local runner on native Windows #583）

## 16 层速览

| 层 | 名称 | 节点数 |
|---|---|---|
| L01 | 项目根与工程配置 | 8 |
| L02 | 核心数据契约 schemas | 17 |
| L03 | 客户端 SDK | 3 |
| L04 | Agent 运行时钩子 | 4 |
| L05 | 服务端骨架与存储路由 | 24 |
| L06 | LLM 代理与事件通道 | 24 |
| L07 | 控制器与 rollout 调和 | 15 |
| L08 | verl 训练核心 | 20 |
| L09 | verl 数据与优势适配 | 24 |
| L10 | 教学环境族 calc_x 与 gsm8k | 35 |
| L11 | 多模态与具身环境族 | 48 |
| L12 | 检索增强环境族 search_r1 | 43 |
| L13 | 软件工程环境族 swe_smith | 58 |
| L14 | 测试线 | 120 |
| L15 | 文档站与用户指南 | 28 |
| L16 | CI/CD 与发布 | 24 |

## explain 索引

| 篇 | 文件 | 主题 |
|---|---|---|
| 01 | explain/01-schemas.md | Event/Rollout 状态机数据契约 |
| 02 | explain/02-server-app.md | FastAPI 装配与无锁 store、rollouts REST |
| 03 | explain/03-llm-proxy.md | LLM 代理哈希钉服/暂停阀/事件三元组抽取 |
| 04 | explain/04-controller.md | local/k8s 双调和循环 |
| 05 | explain/05-verl-trainer.md | AgentLightningRayPPOTrainer 主循环 |
| 06 | explain/06-rollout-algos.md | rollout 桥 + per-rollout 损失/优势算法 |

## 本轮钉版（流水线经验）

- merge 悬空边常见形态为前缀错位（`file:skills/...` → `document:skills/...`），回补时边 schema 统一 `{source,target,type,direction,weight}` 五键。
- 分层规则必须按节点 id 的**类型前缀全集**（file/class/function/config/document/pipeline/step/service）写匹配，首轮 9 节点漏网全是前缀类型遗漏。
- 该仓无 environments/ 目录——环境在 examples/ 七族（calc_x 是模板），任务书"环境/算法/评测三线"对应 examples/ + verl/ + 各族 eval 模块。

2026-11-17 生成。
