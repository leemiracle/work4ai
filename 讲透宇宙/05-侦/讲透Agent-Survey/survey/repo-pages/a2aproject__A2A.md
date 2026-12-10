# a2aproject/A2A（仓一页）

> ★ 26518 · 深度 B · 图谱 183 节点／352 边 · 知识层 37 页 · 克隆 symlink
> **一句话定位**：Agent2Agent 协议的**规范本体仓**——Google 发起、已捐 Linux Foundation/AAIF（与 MCP、goose、AGENTS.md 并列兄弟项目）；只定协议不做实现：`spec/a2a.proto` 是全部协议对象的唯一权威 normative 定义，六语言官方 SDK 全在外部仓（onboarding/ONBOARDING.md L9、L11）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **agent 互操作的标准本体**：AgentCard 能力发现/JSON-RPC 消息/任务生命周期/流式与推送；与 MCP 互补而非竞争——MCP 垂直深耕单 agent 工具接入，A2A 水平连接跨组织边界的 agent（onboarding/ONBOARDING.md L9）。
- **五项设计原则可移植**：简单（对象模型尽量少）/企业就绪/异步优先（长任务不必挂连接）/模态无关（Part oneof 撑起）/**不透明执行**——协作方只交换任务与制品，不暴露内部状态、记忆与推理过程（onboarding/ONBOARDING.md L7）。
- **中性治理范本**：九席 TSC（Google/Microsoft/Cisco/AWS/Salesforce/ServiceNow/SAP/IBM/Bloomberg 各一席，GOVERNANCE.md:3）；v1.0.0 于 2026-03-12 发布、当前 1.0.1（onboarding/ONBOARDING.md L13）。
- **10 条实证勘误钉版**：tenant 字段号错位 git 考古、mkdocs nav 32 叶条目非 26 页、教程安装口径自相矛盾等（README.md L33-L44）。

## 2 · 关键机制
- **proto 五条主线**（812 行=11 RPC/44 message/2 enum，逐一清点核实）：AgentCard（发现核心，:362）/Task 有状态行动单元（:167，九态 TaskState 进行/终/中断三分法）/Message+Part 多态（:260/:224，oneof 四载荷 text/raw/url/data）/流式 update 事件（append=true 追加同 ID 制品、last_chunk=true 标记末块）/transport 双通道（google.api.http 注解+`/{tenant}/` 多租户 additional_bindings）（onboarding/ONBOARDING.md L34-L40）。
- **一条消息的生命周期**：well-known/agent-card.json 发现（RFC 8615 路径+Cache-Control/ETag）→认证走 HTTP 头不进协议载荷→SendMessage（同步）或 SendStreamingMessage→有状态 agent 建 Task 进状态机（终态不可变不可重启）→SSE 事件流四载荷按序下发→push notification（客户端先注册 webhook，服务端在显著状态变更时 POST StreamResponse，弱客户端场景）（onboarding/ONBOARDING.md L46-L51）。
- **规范单源机制**：mkdocs macros 三宏（proto_to_table 等）直接解析 a2a.proto 渲染字段表进文档——改 proto 后文档表格自动跟上（.mkdocs/macros.py:61/:125/:147）（onboarding/ONBOARDING.md L73；README.md L44）。
- **跨仓联动**：main 上 specification/** 有 push 时 dispatch-a2a-update.yml 向 a2a-python 发事件驱动下游 SDK 同步 JSON 规范——改 proto 的影响从不止本仓（onboarding/ONBOARDING.md L80）。
- **三层 lint+门禁**：super-linter+api-linter（按 AIP 规则查 proto，禁用 50 余条给 REST 风格绑定让路）+lychee 链接检查；本地等价 lint.sh/format.sh，PR 前必跑可免九成打回（onboarding/ONBOARDING.md L76）。

## 3 · 已知问题与边界
- **实现类问题别来这找代码**：除文档站工程脚本外几乎没有可运行产品代码；SDK 使用问题去外部仓（onboarding/ONBOARDING.md L11、L64）。
- **两处构建产物勿当源码**：`docs/spec/` 在仓里不存在（build_docs.sh:46 本地产物，clone 后跳过构建直接 mkdocs build 可能失败）；json/a2a.json 不入库勿手改——「改 JSON Schema」的念头都应改成改 proto（specification/json/README.md:18）（onboarding/ONBOARDING.md L84-L85）。
- **tenant 字段号 4 错位化石**：#1486/#1494 同日双提交竞态所致；Next ID: 20 为忘改残留（现最大字段号 14）（README.md L35）。
- **提交规范是 CI 门禁**：改 a2a.proto 用 feat:/fix: 且禁 spec scope，只改 specification.md 必须 docs(spec):——错标题直接被拦（onboarding/ONBOARDING.md L88）。
- **extensions 与 custom bindings 正交但易混**：前者改行为不改传输（A2A-Extensions 头三步协商），后者换传输不改行为（onboarding/ONBOARDING.md L91）。
- **DeepWiki 页数两口径**：README 状态表「36 页 100%」，REPOS.tsv dw_pages=37，引言块采后者。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/02-透/讲透A2A/onboarding/ONBOARDING.md（8 节 84 锚+2 天计划） |
| proto 逐字段 | 同目录 explain/02-proto-schema.md（44 message 族谱/tenant 错位考古/三层 lint） |
| 规范叙事 | 同目录 explain/01-specification-deepread.md（v1.0 主线/16 组章节↔proto 双锚表/七步交互） |
| 教程与 SDK | 同目录 explain/03-tutorials-sdk-blog.md（8 步 Quickstart 递进/安装口径矛盾） |
| 治理与 CI | 同目录 explain/05-governance-ci.md（TSC/投票/11 workflow/PR 门禁七步） |
| 章节全貌 | 同目录 deepwiki/INDEX.md（7 章） |
| 协议正本 | 仓内 specification/a2a.proto+docs/specification.md（3639 行 14 章） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件：讲透宇宙/02-透/讲透A2A/{README.md、onboarding/ONBOARDING.md}（explain 篇名经 README 索引表转述）。共 2 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 `a2a.proto:362`）系原写手程序化对源码验证，本页照抄未重验。转述声明：未重跑任何基准。
