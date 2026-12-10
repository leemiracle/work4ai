# modelcontextprotocol/modelcontextprotocol（仓一页）

> ★ — · 深度 B · 图谱 633 节点／1800 边 · 知识层 47 页 · 克隆 full
> **一句话定位**：MCP（Model Context Protocol）**规范官方仓**——协议规范正文、TypeScript 权威 schema、SEP 提案树、官方博客与治理文件同仓演进（Anthropic 发起、AAIF 托管）；「一个协议、六代快照、一套生成链」——读任何文件先问属于哪一代、是源还是产物（onboarding/ONBOARDING.md L3）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **开放标准的单一事实源样本**：官方指南把 MCP 比作「AI 应用的 USB-C」，治理解 N×M 集成爆炸（docs/docs/2025-11-25/getting-started/intro.mdx:10）；代码走 Apache-2.0、文档走 CC-BY-4.0 双许可（onboarding/ONBOARDING.md L7）
- **六代版本快照全量保留的演进档案馆**：规范六版本（2024-11-05→2025-03-26→2025-06-18→2025-11-25→2026-07-28→draft）每版完整保留全量目录快照，旧版永不覆写——「改规范」是在新目录里长出新的一代（onboarding/ONBOARDING.md L11）
- **stateful→stateless 的最大范式转折现场**：2026-07-28 GA 版删 initialize 握手、删协议级会话、以 MRTR 取代服务器发起请求，无状态化=SEP-2575、MRTR=SEP-2322，每条 breaking change 都可溯源（onboarding/ONBOARDING.md L42）
- **扩展体系是核心协议之外的活生长点**：标识符 `{vendor-prefix}/{extension-name}`，三大官方扩展 Apps（对话内沙箱 iframe HTML）、Skills over MCP（skill:// URI 指向 SKILL.md）、Tasks（长时操作句柄，GA 版移出核心）；SEP 提案走 proposal→draft→in-review→accepted→final/dormant 六态（onboarding/ONBOARDING.md L46、L44）

## 2 · 关键机制
- **JSON-RPC 2.0 消息骨架**：Request/Response/Notification 三形态；GA 版把「结果」升级为多态——result MUST 携带 `resultType`，取值 `complete`/`input_required`；错误码 -32000~-32019 是 legacy 禁新增，保留段含 -32020 HeaderMismatch、-32022 UnsupportedProtocolVersion（onboarding/ONBOARDING.md L38）
- **三原语按「谁控制」分层**：Prompts 用户控制（斜杠命令）、Resources 应用控制（附加上下文）、Tools 模型控制（让 LLM 行动），配 Host/Client/Server 三角色——首版延续至今的通用词汇表（onboarding/ONBOARDING.md L40）
- **GA 无状态化三板斧**：能力协商改**逐请求** `_meta` 携带 protocolVersion（HTTP 走 MCP-Protocol-Version header）；MRTR 让服务器不再反向呼叫客户端而是对 tools/call 直接回 InputRequiredResult+不透明 requestState，客户端收集输入后**用新 id 重试原请求**；新增必选 `server/discover`（onboarding/ONBOARDING.md L42）
- **SEP 生命周期自动化**：tools/sep-automation GitHub App 的 rules.ts 是单一事实源——proposal 无 sponsor 90 天 ping、180 天休眠；processor.ts 编排自动迁移/失活分析/维护者问责（onboarding/ONBOARDING.md L56）
- **生成链铁律「schema.ts 是唯一真源」**：`generate` 分 json 编译与 mdx typedoc 两路；`check` 四层（tsc→json 重算比对→examples 夹具校验→typedoc 逐字节 cmp）；方言代际与规范代际同步——前三版保持 JSON Schema draft-07，2025-11-25 起用 2020-12，SEP-1613/2106 的决策直接落在编译器里（onboarding/ONBOARDING.md L73、L76、L78）
- **Registry 命名空间即信任模型**：只存元数据不存代码，mcpName 必须以 io.github.用户名/ 反向 DNS 前缀开头（onboarding/ONBOARDING.md L56）

## 3 · 已知问题与边界
- **schema.ts 不用 zod**：六版全部是纯 TypeScript interface/type（2026-07-28 版 128 interface+27 type，零 import 零运行时代码）——按「TS schema 惯例必 zod」猜是错的（onboarding/ONBOARDING.md L84）
- **schema/&lt;v&gt;/schema.mdx 同名异义**：它是 typedoc 页面**模板**，真正的 Schema Reference 产物在 docs/specification/&lt;v&gt;/schema.mdx——读错目录会以为内容缺失（onboarding/ONBOARDING.md L85）
- **死导出与假门禁**：AUTO_TRANSITION_RULES（rules.ts L123）与 getStalenessRule（L166）全仓零消费，真实迁移硬编码在 processor.ts L135+；validate-examples.ts 在全部 GitHub workflows 零调用，「CI 门禁」只活在 npm run check 本地荣誉制路径（README.md L23-24）
- **examples 只有两版本**：仅 2026-07-28 与 draft 有 examples 目录（129 文件字节级一致镜像），老四版本无目录走静默通过（README.md L25）
- **SEP 双树与 labeler 双文件**：seps/*.md（45 个源）vs docs/seps/*.mdx（44 个产物）数量本就不等，评审以源树为准；.github/labeler.yml 是配置、workflows/labeler.yml 是 workflow（onboarding/ONBOARDING.md L86-87）
- **两个 docs 树同名易混**：docs/specification/&lt;v&gt;/（规范语言）与 docs/docs/&lt;v&gt;/（开发者指南）版本号同名、部分文件名也同名——经验法则：讲 MUST/SHOULD 的是规范树（onboarding/ONBOARDING.md L93）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（14 层地图+六代时间轴+深水区预警） | onboarding/ONBOARDING.md |
| schema 契约真源与 draft 终态 | explain/01-schema-draft-contract.md |
| 规范总纲（JSON-RPC 骨架） | explain/02-spec-basic-index.md |
| 六代架构演进 | explain/03-architecture-evolution.md |
| 扩展体系与 Skills over MCP | explain/04-extensions-skills.md |
| SEP 机器人 processor | explain/05-sep-processor.md |
| schema 生成链 | explain/07-generate-schemas.md |
| 勘误精选与 wiki 十章 | README.md · deepwiki/INDEX.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列；★ 列空记「—」；知识层列记 47 页，深资产 README.md L15 记 46 页）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`onboarding/ONBOARDING.md`；`README.md`；图谱元信息 `/usr-data/data2/repos/aaif-projects/repos/modelcontextprotocol/.understand-anything/meta.json`（573 文件@80041ab0）。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。
