# agentgateway/agentgateway（仓一页）

> ★ — · 深度 B · 图谱 — 节点／— 边 · 知识层 110 页 · 克隆 full
> **一句话定位**：K8s 原生 AI agent 流量网关（Linux Foundation 项目）——构建在 MCP 与 A2A 协议之上的开源代理，自称 "The first complete connectivity solution for Agentic AI"，为 agent-to-LLM／agent-to-tool／agent-to-agent 三类流量提供 drop-in 的安全、可观测与治理；Go 控制面（Gateway API/xDS）+Rust 自研数据面双面架构（onboarding/ONBOARDING.md L7、L15-16）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **两边缺口的接合部**：传统 API 网关（Envoy/APISIX）不懂 MCP 会话语义与 LLM 协议差异，LangChain 类框架网关又不管 K8s 生态、mTLS、凭据轮换——用基础设施圈成熟的 Gateway API/xDS/策略引擎语言治理 AI 圈的新协议流量（onboarding/ONBOARDING.md L9）
- **「消费 xDS 但不用 Envoy」的自研数据面**：Rust 实现兼容 Envoy 生态的 ext_authz/ext_proc 协议，但流量路径完全自控——应用层协议翻译需要完全掌控请求体与流式帧（onboarding/ONBOARDING.md L16、L18）
- **LLM 互译以 Anthropic Messages 为枢纽格式**：客户端用任意一家协议说话、后端可以是任意另一家，互译矩阵 SSE 逐帧翻译含 thinking 预算钳制——全仓正确性要求最高的代码（onboarding/ONBOARDING.md L64、L78）
- **质量体系把事实标准外化为数据**：173 个 JSON 金样本驱动 insta 快照回归、examples/ 45 个可运行场景、CI 强制「make gen 后工作树必须干净」——机器可判定基准替代人肉 review（onboarding/ONBOARDING.md L36、L114、L118、L120）

## 2 · 关键机制
- **CRD 四类型是公共语言**：AgentgatewayBackend（agbe）以 `ExactlyOneOf=ai;static;dynamicForwardProxy;mcp;aws;a2a` 六选一——全系统路由分派的根；AI 线 provider 枚举 9 家；agmodel 支持加权/故障转移/条件三种虚拟路由；agpol 巨型策略面 3682 行（onboarding/ONBOARDING.md L51-54）
- **数据面是配置驱动状态机**：store/binds.rs（4787 行）双索引本地快照，xDS 资源 upsert 变 BindEvent 流更新内存拓扑，请求路径无任何到控制面的同步调用（onboarding/ONBOARDING.md L70）
- **三层策略链+31 个 HTTP 过滤器**：前端（监听器级）→网关→后端；授权引擎核心三态 `Policy::Allow/Deny/Require(CEL 表达式)`；JWT 验签钉死 iss claim 必须匹配（onboarding/ONBOARDING.md L75、L62、L76）
- **CEL 栈是公共血管**：cel-fork 解释器被路由匹配、授权、guardrail、限流分桶、日志属性五处复用；ContextBuilder 配置期静态提取变量引用、请求期按需注入——「用户只为用到的数据付费」（onboarding/ONBOARDING.md L64）
- **MCP 网关招牌**：把 N 个分散 MCP server 聚合成一个端点——工具列表合并、资源名前缀改写、按用户类型动态路由；`fanout_open_streams` 把 */list 类方法扇出多上游合并（单上游失败跳过降级）、SessionManager 空闲收割防会话泄漏（onboarding/ONBOARDING.md L64、L78）
- **xDS 下发与热更新**：syncer 把 krt 集合翻译为 xDS 地址集合、delta gRPC 双向流推送；数据面 Delta 客户端 ACK/NACK 处理、指数退避 10ms 起步 15s 封顶；StateManager 监听变更「resource changed, reloading」——配置原子替换、连接不断（onboarding/ONBOARDING.md L60、L86）
- **standalone 与 K8s 双形态共享同一数据面**：standalone 的平面 YAML 本质是控制面翻译产物的手写版，两形态在 state_manager 层汇合成同一 Config（onboarding/ONBOARDING.md L20、L66）

## 3 · 已知问题与边界
- **二进制入口不在 agentgateway crate**：`[[bin]] name="agentgateway"` 在 crates/agentgateway-app/Cargo.toml:8-9，UI 静态资源经 include_dir 打进二进制——改启动逻辑要看 app crate（onboarding/ONBOARDING.md L124）
- **kgateway fork 遗产死路径**：控制面 fork 自 kgateway，残留 TLSSecretName="kgateway-xds-cert"、mcpProtocolLegacy="kgateway.dev/mcp" 等死引用——遇 kgateway 字样先判兼容遗留（onboarding/ONBOARDING.md L125）
- **`@/gateway-config` 是生成物**：从 Rust 侧 LocalConfig schema 生成 ui/src/gateway-config.d.ts，25 个文件 import 它——直接改 d.ts 会被下次生成覆盖（onboarding/ONBOARDING.md L126）
- **provider 家数两个口径**：UI 枚举实数 24 家（ui/src/config.ts:48-73）vs CRD ExactlyOneOf 枚举 9 家——已回源码核（12-10）：前者是 UI 可选的提供方名、后者是 LLMProvider 必须恰好设一个的配置类型，不是同一份清单（onboarding/ONBOARDING.md L128）
- **上游拼写笔误 outlierdetction**：测试文件名本身少个 e，grep 时两种拼写都要试（onboarding/ONBOARDING.md L127）
- **MCP SDK 双版本并存**：rmcp 3.1.0 主版本+legacy-rmcp 0.10.0（官方 SDK 删 SSE 传输而保留）——已回源码核（12-10）：旧版挂在 [dev-dependencies] 下（见 crates/agentgateway/Cargo.toml:230）且只被测试模块 mcp_tests.rs 引用，生产 sse.rs:9 导入的是 3.1.0——README 对、ONBOARDING「生产用旧版」不成立（onboarding/ONBOARDING.md L133；README.md L47）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（16 层+请求生命周期+勘误 10 条） | onboarding/ONBOARDING.md |
| 控制面 reconcile 与装配 | explain/01-gw-controller-reconciler.md |
| xDS 下发链 | explain/03-xds-pipeline.md |
| HTTP 过滤器矩阵（24 步固定链） | explain/05-http-filter-matrix.md |
| MCP 网关与 A2A 双形态 | explain/06-mcp-gateway.md |
| LLM 翻译引擎（N×2 互译矩阵） | explain/07-llm-translation-engine.md |
| CEL 表达式栈（fork 考古） | explain/08-cel-policy-stack.md |
| 勘误 12 条+wiki 十六章 | README.md · deepwiki/INDEX.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列；★ 列与图谱节点/边列空记「—」——深资产 README.md L16 记图谱 7792 节点/19479 边/16 层@f51a7fbc；知识层列记 110 页，深资产 README.md L15 记 109 页）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`onboarding/ONBOARDING.md`；`README.md`；图谱元信息 `/usr-data/data2/repos/aaif-projects/repos/agentgateway/.understand-anything/meta.json`（1482 文件@f51a7fbc）。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。
