---
unit: card-p3-understand-framework-compare
title: P3 三框架机制对照（agentscope/camel/MetaGPT）
type: card
source: projects/p3-understand-framework-compare.md
level: 工程
topics: [多 agent 框架选型, agentscope, camel, MetaGPT, agent 循环, 编排拓扑, 模型适配, 可观测, 安全对比, RAG 对比, understand 图谱]
related: [audit-cross-compare, card-p5-cross-topic-synthesis, card-p6-local-harness-lessons]
---
# 三大多 agent 框架十一维机制对照卡（understand 产物层实证）
agentscope 1.0.17／camel 0.2.90a6／MetaGPT 1.0.0 在 D 维（循环/编排/记忆/工具/模型/持久化/可观测/扩展/安全/RAG/评测）上逐条对照，所有 `文件:行号` 锚来自本地源码实测。给「自研 harness vs 现成框架」选型的工程师当参照。

## 根本价值
解决「三大流行多 agent 框架各做了什么选择、代价是什么、哪些值得抄」。独特之处：按审计 D 维组织、全部结论带源码行锚、附 19 条勘误抽核（全中）与 13 条设计启示——是「应用框架层」对 D1-D14 方法论的实证补位。

## 关键结论
- 三仓均为库/框架形态（pip install 后 SDK 写应用），与 CLI 型 harness 不同层，两类不直接混比（L15）。
- 最根本的抽象分叉：agentscope=ReActAgent、camel=ChatAgent（6430 行 138 方法）、MetaGPT=Role——前两者是「对话智能体」、MetaGPT 是「工位」（L39）。
- 循环放哪三种答案：agentscope 循环全在 agent 内（max_iters 默认 10）（L43）；camel `step()`=一轮、外部工具调用即 break 返回调用方（L44）；MetaGPT 循环在 Team 层（n_round=3）＋超预算抛 NoMoneyException（L45）。循环内聚度排序 agentscope＞MetaGPT＞camel（L53）。
- 编排三范式：agentscope pipeline 是句法糖非执行引擎（L58）；camel 协议对象持拓扑、唯一把失败恢复当一等公民（L66）；MetaGPT 拓扑=cause_by 消息路由表、无主消息只 warning 静默丢（L60）。
- 模型层三条接缝：agentscope 方言隔离在 formatter 七族（L103）；camel 元类统一注入横切（33 个 OpenAI 兼容薄壳零代码获 think 抽取）（L104）；MetaGPT 反向注册＋`__missing__` 静默回退 OPENAI（L113）。MetaGPT repair 闭环改写 retry_state 注入下一轮＝唯一框架级输出修复器（L107）。
- 安全集体不及格：三仓都没有权限模型、安全默认交给应用（L141）；camel require_confirm 默认开但空回车当同意（L143）；MetaGPT CI 用 pull_request_target＋frpc 反向 SSH 隧道（L147）；camel BM25 朴素 split 切词、中文整句成单 token 归零（L160）。
- 持久化三仓全是半成品（agentscope state_dict 最好但 session 零消费者、camel 文件粒度、MetaGPT 恢复链丢账本）；langchain p.600 对照下「何时存、幂等重放」谁都没解（L122）。
- 可观测三种接线＝D13 三层次：MetaGPT 接控制流（max_budget 默认 10 美元超限停机）、camel 接计量、agentscope 接基础设施（OTel）（L127-129）。
- 三仓都没有 agent 行为级回归测试设施（断言「N 步内完成/某工具被调用」的 harness 级 eval）（L169）。
- 横向一行读法：agentscope=单智能体内核完备＋生产工程配套；camel=生态宽度之王、细节 bug 密度也最高；MetaGPT=SOP 结构化流水线＋预算纪律、安全与工程质量三仓最差（L189）。
- 勘误抽核 19 条全中——产物勘误记载与源码一致性好、锚可信度高（L249）。

## 去哪查
- L5-33 0 头部：三仓身份表／产物清单／版本时效／回答什么问题／短名全路径表
- L37-53 1.1 D3 Loop：agent 抽象与循环三种答案＋对照结论
- L54-66 1.2 D7 编排：拓扑三范式、MGXEnv 仲裁、失败恢复归属
- L67-83 1.3 D5 记忆：临时/长期分法、读写时机、压缩淘汰
- L84-98 1.4 D4 工具：schema 生成、MCP 深度、解释器梯度
- L99-113 1.5 D2 模型：多供应商三接缝、结构化输出三路线
- L114-122 1.6 D5b 持久化：三仓半成品实证
- L123-131 1.7 D13 可观测与成本：OTel/计量/熔断三姿势
- L132-138 1.8 D12 扩展：十档钩子 vs 继承 vs 注册表
- L139-151 1.9 D8 安全：无权限模型总判断＋secret/CI/injection 实证
- L152-162 1.10 D9 RAG：三段式/检索器家族/坑
- L163-171 1.11 D11 评测：双入口/数据闭环/零设施
- L173-189 2 横向对照表：11 行 D 维×三仓＋一行读法
- L191-207 3 对 Agent 设计的启示：13 条带源码锚
- L209-219 4.1 版本差：V1-V5（slug 改名/DeepWiki 口径/HEAD 时点）
- L221-249 4.2 勘误抽核：E1-E19 已复核表＋未复核清单
- L251-263 5 未覆盖项清单：11 条（NOTES-DIGEST 缺失/上游演进/图谱零查询等）
- L267-272 回执（工人）：1302 打断恢复说明＋零网络声明
- L277-288 验收记录（主会话）：验收通过＋就地更正 25 处明细

## 何时来查
- 问「agentscope/camel/MetaGPT 某机制怎么做」→ L37-171 对应 D 维节，或 L173-189 横向表速查
- 框架选型（要 OTel/预算熔断/失败恢复/检索降本）→ L173-189＋L191-207
- 问「框架勘误/哪些已知 bug」→ L221-249 E1-E19 表
- 找「值得自研 harness 抄的机制」→ L191-207 十三条

## 局限与勘误
- 版本时效：三仓 HEAD 停 2026 年 1-3 月，上游近况未核实（L23、L254）。
- 未覆盖 11 条（L251-263）：agentscope 无 NOTES-DIGEST（勘误密度低可能只是没被逐批甄别过）；explain 12 篇未逐篇复核；knowledge-graph.json 零查询、规模数字全取自 meta.json/README；D6/D10/D14 未单列。
- 验收记录（L277-288）：主会话回源码抽验约 110 个行号锚、E1-E19 全命中；就地更正 25 处（行号漂移 7 组、计数 6 类修正如「四变体→三客户端」「90+ 工具包→80 个」）；去锚正文 20,334 字符超任务书窗口 13%（证据密度所致，未删减）。
