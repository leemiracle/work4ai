# 讲透 owl — camel-ai/owl 知识库

> 源仓：/usr-data/data2/repos/agent-repos/agent-projects/owl（camel-ai/owl，commit 8492847，2026-11-18 收割）
> 定位：OWL（Optimized Workforce Learning）——CAMEL-AI 生态多 agent 任务自动化框架，GAIA 基准开源第一（69.09）。camel 之上的薄应用层：引擎 610 行+文档工具+GAIA 评测+6 模型入口+15 社区场景。

## 全链状态

| 环节 | 状态 | 产物 |
|---|---|---|
| deepwiki | —（未收录/跳过） | 本图谱为唯一知识源 |
| understand 批分析 | ✅ 16/16 批 | 仓内 .understand-anything/intermediate（已 finalize 清理） |
| 图谱 | ✅ | 仓内 .understand-anything/knowledge-graph.json：**424 节点 / 717 边 / 12 层 / 14 步 tour**，validator 0 issues 0 warnings，fingerprints 127 文件 @8492847c |
| ONBOARDING | ✅ | onboarding/ONBOARDING.md（4997 字不计空格，8 节，60+ 行号锚全部源码核实） |
| explain | ✅ 6 篇 | explain/01-06（2770-3499 字/篇，六节结构，合计 20152 字不计空格；绝对锚独立验证 0 坏） |

## 图谱 12 层

L01 项目配置与文档基座（15n）· L02 owl 核心引擎 owl/utils（36n）· L03 Gradio Web 界面 webapp 家族（71n）· L04 模型后端示例入口 examples（25n）· L05 社区治理与轻量用例（15n）· L06 MCP 集成用例簇（42n）· L07 文档与数据分析用例（23n）· L08 面试准备助手（34n）· L09 美股分析 stock-analysis（28n）· L10 A 股分析 agent 矩阵（89n）· L11 A 股编排与数据契约（33n）· L12 容器化与 CI 交付（13n）

节点构成：file 72 / function 266 / class 31 / document 31 / config 19 / service 3 / pipeline 2。
边构成：contains 297 / exports 203 / imports 96 / documents 36 / depends_on 32 / configures 18 / related 16 / inherits 14 / deploys 4 / triggers 1。

## explain 索引

1. **01-enhanced-role-playing.md** — 双 agent 社会引擎心脏：OwlRolePlaying/OwlGAIARolePlaying/run_society；发现 astep 返回未修改消息与 step 语义偏差、arun_society token 记账 bug（:562-564）与中文哨兵"任务已完成"（:598）
2. **02-document-toolkit-and-gaia.md** — 供血+体检双子星：单工具收敛七种异构文档；GAIABenchmark 评测全链
3. **03-webapp.md** — 1328 行最大单文件：动态模块加载；**执行契约断裂**（webapp 要求 construct_society :378，六入口已全重构 construct_workforce——选任何模块都落 Module interface incompatible :385）
4. **04-examples-workforce.md** — Workforce 编排范式与六模型入口同构移植（实际模型 GPT_5_2 非 README 宣称的 GPT-4o mini）
5. **05-stock-analysis.md** — 美股双 agent+SEC 工具链；轮次硬限 wrapper；样本报告 4.5KB 远低于提示词 2000 词要求（5 轮硬限先生效）
6. **06-a-share-investment.md** — A 股多 agent 矩阵：**实接线 10 个 agent**（非 README 的 12）；investment_agent.py 双重孤儿（main.py 不导入+roles.py 角色表缺 investment_analyst）；"辩论室"实为单次 LLM 仲裁，多空报告互不可见

## 源码级勘误精选（全文写进对应篇章）

1. `ExcelRolePalying`（Palying 拼写）钉死在 excel_analyzer 双语两处公共类名 :44
2. `licenses/update_license.py:22` 函数名 `fine_license_start_line`（fine 应为 find）
3. webapp MODULE_DESCRIPTIONS（:244）列 15 模块而 examples 实际 6 入口；construct_society 契约断裂（见 explain 03）
4. examples/run.py:48 实际 `GPT_5_2`，README 仍称 GPT-4o mini
5. stock-analysis `sec_agent.py:14` 注释写 gpt-4o-mini 代码实为 `glm-4-flash`+智谱密钥；`sec_tools.py:79` User-Agent 仍是 `crewai.com`（crewAI 移植血统）
6. a_share README"12 agent"与 10 接线不符；investment_agent 双重孤儿；CLI 默认 qwen（main.py:287）与函数签名默认 gemini（main.py:48）不一致
7. 版本锁漂移：主仓 camel-ai 0.2.84 / stock-analysis 0.2.35 / a_share 0.2.36

## 使用指引

- 快速了解仓：读 onboarding/ONBOARDING.md（8 节 10 分钟）
- 逐文件精读：explain/ 六篇按 01→06 顺序（引擎→工具/评测→界面→示例→两大金融战役）
- 结构查询：图谱 JSON 在源仓 .understand-anything/knowledge-graph.json（layers/tour 可导航）
