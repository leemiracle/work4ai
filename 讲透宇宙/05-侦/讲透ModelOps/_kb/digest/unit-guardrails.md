---
unit: unit-guardrails
title: Guardrails AI ONBOARDING（@06d0ff2c）
type: audit
source: ../guardrails-ai_guardrails/onboarding/ONBOARDING.md
level: 工程
topics: [LLM 护栏, Input/Output Guards, validator 校验器, ReAsk 重问, 结构化输出, Guardrails Hub, PyPI 包迁移, Runner 执行引擎, 遥测]
related: [card-04-safety-compliance, doc-00-overview, audit-license]
---
# guardrails-ai/guardrails：LLM 护栏＋结构化输出框架的图谱单元
Guardrails AI v0.11.0（commit 06d0ff2c）的 understand 图谱 ONBOARDING（八节）。要给 LLM 应用加输入/输出护栏、或从 LLM 抽结构化数据时用来上手与选型；Hub→PyPI 迁移过渡态与 30+ 条源码实证坑都在本单元。

## 根本价值
解决「LLM 输出如何可靠化」：validator 校验器组合成 Guard，失败按 OnFailAction 八值修正，ReAsk 重问迭代是核心闭环。独特之处：把 Hub 迁移过渡态（`guardrails.hub` 动态 shim＋全线 DeprecationWarning）钉进架构认知；§7 勘误 24 条＋新发现 10 条全带源码行锚。

## 关键结论
- 定位两件事：运行 Input/Output Guards 检测、量化并缓解特定类型风险；从 LLM 生成结构化数据（L7）；风险检测器称 validator，官方合集在 Guardrails Hub，多个 validator 组合成拦截输入输出的 Guard（L7）；包 `guardrails-ai` 0.11.0、Apache 2.0、Python `>=3.10,<3.14`（L9）。
- Hub 迁移：2026-07-06 公告校验器改为 PyPI 包 `guardrails-ai-<name>`、停托管远程推理、硬截止 2026-08-25（L11）；50/64 个校验器已上 PyPI，import 路径从 `guardrails.hub` 换到 `guardrails_ai` namespace（L11）；2026-11-29 截止日已过但兼容层都还在——`guardrails.hub` 是动态导入 shim、`guardrails hub` CLI 全线 DeprecationWarning（L11）。
- 主链：Guard 四工厂构造（`for_pydantic`/`for_rail`/`for_rail_string`/`for_string`）＋`Guard.use` 挂校验器（L17）；`Runner.__call__` 按 `num_reasks + 1` 轮迭代，每轮 `step` 五阶段 prepare→call→parse→validate→introspect（L19）；默认通道 `LiteLLMCallable`，结构化输出由 `JsonFormatter.wrap_callable` 注入 schema 约束（L20）。
- 校验与修正：`SequentialValidatorService.validate` DFS 遍历 schema，`perform_correction` 按 OnFailAction 八值分派（L21）；ReAsk 路径 `gather_reasks` 收集失败字段、`merge_reask_output` 下一轮合并修正（L21）；历史记在 `Call`，对外返回 `ValidationOutcome.from_guard_history`（L22）。
- 三条旁路：流式 `StreamRunner`/`AsyncStreamRunner`；全异步 `AsyncGuard`→`AsyncRunner`、`AsyncValidatorService` 用 `asyncio.gather` 并发（L37）；服务器模式 `guardrails start` 交给另一个包 `guardrails_api`、本仓只有客户端 `GuardrailsApiClient`（L37）。
- 架构归一（源件标「推断」）：RAIL（XML）与 Pydantic 两条构造路径最终都归到 JSON schema，下游只需面对一种形态（L100）。
- 实证坑：allOf 分支算了 `factored_schema` 却没用（源件注明「只陈述代码事实，不下 bug 结论」）（L121）；`validator_utils.py` 留着待修标记并自述「incredibly insecure!」——RAIL 参数用 `literal_eval` 解析（L136）；`cli/create.py` 生成的 config.py 仍用已弃用的 `from guardrails.hub import`（L135）。
- README 滞后三处：步骤标题仍叫「Hub CLI」、`guardrails create` 仍用 `hub://` URI、「served by Flask」（L124）；Hub 遥测端点硬编码 AWS API Gateway URL（L137）。

## 去哪查
- L1-3 文首：对象版本、图谱 859 节点/1687 边、`tests/` 等裁剪口径
- L5-12 §1 这是什么项目：定位＋Hub 迁移大背景（最优先读）
- L13-38 §2 五分钟架构：主链六步＋mermaid＋三条旁路
- L39-52 §3 目录地图：15 层归并五组、同名文件锚带目录前缀
- L53-72 §4 核心子系统深读：Validator 协议／Guard 门面／Runner 四兄弟／校验服务／Schema 双入口／ReAsk／LLM 提供方／Hub／遥测九块
- L73-84 §5 新人第一周路线：tour 16 步排 5 天＋上手命令
- L85-95 §6 构建与测试：依赖、11 个 extras、make 目标、覆盖率 80%
- L96-143 §7 设计哲学与坑：5 条推断取舍＋勘误 24 条＋新发现 10 条
- L144-148 §8 深入索引：12 篇 explain 篇目＋deepwiki 使用口径
- 篇目与图谱位置：`explain/` 12 篇六节精讲；图谱在本地克隆 `.understand-anything/knowledge-graph.json`

## 何时来查
- 问「给 LLM 应用加护栏／让输出结构化，Guardrails 怎么跑」→ 本 digest → L13-38 主链＋L73-84 一周路线
- 问「validator 怎么装、`from guardrails.hub import` 还能用吗」→ L11 迁移背景＋L69 Hub shim 与安装器
- 问「上生产前要查什么坑」→ L96-143，尤其 L132-142 新发现
- 问「护栏框架在安全合规族的位置」→ 本 digest → card-04-safety-compliance

## 局限与勘误
- 自述所有行号锚均已回源码核实（`nl -ba` 口径）（L3）；`tests/`、`.github/`、`docs/`、`server_ci/` 被裁掉未入图（L3）；`deepwiki/` 40 页是 B 阶段快照、可能滞后（尤其 Hub 迁移），不得作为事实来源（L148）。
- §7 设计取舍五条均标「推断」（L98-103）；allOf 一条只陈述代码事实、不下 bug 结论（L121）。
- 单元 README 验收：965 个「文件:行」锚全界内 0 坏、整行抽验约 30 处吻合；内联锚 3 条归属错位已修；layers/tour 文字回源 3 真错 2 不精已修（见单元 README）。
- 单元 README 覆盖缺口：ValidationResult 等基类来自外部包仓内无定义、不发 inherits 边；赋值型符号按规范不建节点；Hub 校验器是外部 pip 包、查「某个校验器怎么写」只能去 Hub 包看；`JsonFormatter.wrap_callable.fn` 同名闭包只建第一个节点（见单元 README）。
