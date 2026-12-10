# theagentrouter/agent-router（仓一页）

> ★ — · 深度 B · 图谱 3083 节点／12740 边 · 知识层 44 页 · 克隆 full
> **一句话定位**：agent 路由器（Go，K8s 原生）——**原 Envoy AI Gateway**（捐入 AAIF 后更名迁仓，但 go.mod 路径/CLI aigw/namespace/API group 全不变）；主线是 **LLM 协议翻译网关+MCP 网关**：CRD+控制面+Envoy ext_proc 数据面（MCP Gateway/provider fallback/模型虚拟化）；「Agent Router controls, Envoy carries」——只写控制面与数据面扩展，流量永远由 Envoy 扛（README.md L8；onboarding/ONBOARDING.md L7、L11）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **泛型协议翻译矩阵是全仓心脏**：internal/translator 88 文件组成 model→model 矩阵（openai_/anthropic_ 入口 × awsbedrock/azureopenai/gcpvertexai 等后端）；给应用团队统一的 OpenAI 兼容 API，平台团队集中管凭证/路由/配额/failover/用量归因（onboarding/ONBOARDING.md L23、L11）。
- **三个进程入口三种形态**：cmd/controller（控制面）、cmd/extproc（Envoy 数据面）、cmd/aigw（单机 CLI——`aigw run` 一条命令起网关监听 localhost:1975/v1）（onboarding/ONBOARDING.md L15、L67）。
- **设计史料完整**：docs/proposals/ 13 篇编号设计提案（001 立项→006 MCP→009 配额路由），每篇「动机→schema→实现拆解」（onboarding/ONBOARDING.md L19）。
- **测试哲学=确定性重放**：testopenai 用 go-vcr YAML 盒带确定性重放真实厂商响应（免凭据）（单元→数据面 VCR→e2e）（onboarding/ONBOARDING.md L85）。
- **差异化能力**：provider fallback 与模型虚拟化（README.md L24）。

## 2 · 关键机制
- **Translator 四方法契约**：translator.go:48 定义 `Translator[ReqT, SpanT]`——RequestBody（含 onRetry 语义：故障转移重发行为可不同于首发）/ResponseHeaders/ResponseBody/ResponseError；SSE 切分三件套剥前缀、兼容 LF/CRLF、保留半包（onboarding/ONBOARDING.md L41）。
- **翻译器文件名=from_To**：openai_awsanthropic.go = OpenAI 入→AWS Bedrock Anthropic 出，构造器名可反读方向；anthropic_helper.go（1541 行）跨方向共享库，改它两个方向都被波及（onboarding/ONBOARDING.md L94）。
- **CRD→filterconfig 编译管道**：controller 把 v1beta1 五大 CRD 聚合编译成 filterconfig Config，**按 700KB×8 固定槽位分片写进 Secret**（固定槽位数避免分片数变化导致重新挂载）；extproc 侧 watcher 轮询挂载点重组校验——Secret 更新后无需重启即切换新配置（onboarding/ONBOARDING.md L21、L45）。
- **extensionserver xDS 三族钩子**：PostTranslateModify（1313 行）等钩子在 xDS 管线打补丁——插过滤器、解析集群名、迁 MCP 入回环 listener；「控制 Envoy 而不 fork Envoy」的关键机制（onboarding/ONBOARDING.md L47）。
- **MCP 会话代理**：mcpproxy 把 MCP 会话代理到多后端——CEL 授权 **fail-closed**、工具集变更 list_changed 通知（onboarding/ONBOARDING.md L49）。
- **后端认证与成本归因**：backendauth 按 BackendSecurityPolicy 装配（APIKey/SigV4/OIDC 交换），rotators 轮转凭据写回 Secret；LLMRequestCosts+llmcostcel CEL 求值 token 成本，按 provider/model/路由归因（onboarding/ONBOARDING.md L51）。

## 3 · 已知问题与边界
- **身份三重陷阱（最大勘误）**：①本仓是 **Go 不是 Rust**（637 个 .go 文件、零 Cargo.toml）；②已更名但 go.mod 仍是 github.com/envoyproxy/ai-gateway，import/namespace/API group 全是旧名；③GOALS.md 标题还是旧名——**仓里搜索一律用旧名 ai-gateway/aigw/aigateway.envoyproxy.io，搜 agent-router 会漏掉大半代码**（onboarding/ONBOARDING.md L91）。
- **A2A 只是 preview 非主线**：官方文档原话 "does not yet have a dedicated A2A route type"——现靠 Envoy 原生 a2a 过滤器（alpha）+EnvoyPatchPolicy 硬配；AAIF 集合里 A2A 生态位是 agentgateway（Rust）（onboarding/ONBOARDING.md L92）。
- **QuotaPolicy 版本不对等**：配额 CRD 只在 api/v1alpha1，v1beta1 没有对应物——别假设 v1beta1 ⊇ v1alpha1（onboarding/ONBOARDING.md L93）。
- **MCP 双纪元状态码语义相反**：era.go 按 MCP 2026-07-28 规格劈 legacy/modern；modern 纪元协议错误映射真实 HTTP 状态码，**legacy 纪元把同样错误装在 HTTP 200 的 body 里**——排障先判纪元再读状态码（onboarding/ONBOARDING.md L95）。
- **extproc 单流双 filter 隐蔽协议**：同一条 gRPC 双向流同时服务两级 filter，靠 stream attributes 判别+内部请求 ID 接续——别假设「一条流=一个请求」（onboarding/ONBOARDING.md L96）。
- **口径小坑**：docs/proposals/ 有两个 012- 目录，引用用目录全名（onboarding/ONBOARDING.md L97）；DeepWiki 页数 README 状态表 43 页 vs REPOS.tsv 44 页，引言块采后者。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/01-学/讲透Agent/讲透agent-router/onboarding/ONBOARDING.md（8 节：15 层地图+生命周期+3 天计划） |
| 数据面心脏 | 同目录 explain/01-extproc-server.md、02-translator-contract.md |
| 控制面与 xDS | 同 ONBOARDING ③节+explain/08-controller-gateway-assembly.md、11-extensionserver-xds.md |
| MCP 专线 | 同目录 explain/04-mcpproxy-era.md |
| 配额与成本 | 同目录 explain/05-quota-chain.md、06-token-cost-hitsaddend.md |
| 设计史料 | 仓内 docs/proposals/（13 篇，002/006/009 三篇是关键） |
| 最快上手语料 | 仓内 examples/basic/（15 个供应商样例 yaml） |
| 章节全貌 | 同目录 deepwiki/INDEX.md（13 章） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列；★ 列空照写「—」）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件：讲透宇宙/01-学/讲透Agent/讲透agent-router/{README.md、onboarding/ONBOARDING.md}（全读；explain 12 篇经 README 索引转述）。共 2 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 `translator.go:48`）系原写手逐一核实（ONBOARDING 自述），本页照抄未重验。转述声明：未重跑任何测试。
