# T04 · 工具层与 MCP／A2A 协议（agent 知识分册）

> **一句话定位**：agent 的手与脚——工具设计五类六原则（本机已实证）＋MCP／A2A 双协议全链知识（AAIF 六仓图谱 16,183 节点全绿）；`REPOS.tsv` 现筛 L4MCP协议 18 仓（A0／B2／C16）加 AAIF 组。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 我们已经知道什么

- **工具是 Agent 的 UI**：五类（感知／执行／协作／用户沟通／事件触发）×调用方向×作用对象的分类框架，六原则做工业设计规范——ACI 派说法「让工具对 Agent 友好，就像 HCI 让界面对人类友好」（`讲透宇宙/01-学/讲透Agent/Agent工具设计-五类六原则-深读卡.md L15-27`）。
- **事件触发是「自主 Agent」与「被动助手」的分水岭**：有无它＝Agent 有没有自己的时间轴；协作工具决定架构上限，是「证明单 Agent 不够」之后的出路（`Agent工具设计-五类六原则-深读卡.md L52`）。
- **描述质量是最大的单变量杠杆**：Anthropic Tool Use Examples 复杂参数准确率 72%→90%（1-5 个示例／工具）；SWE-bench Verified SOTA 靠「对工具描述的精确打磨」（措辞级非架构）；本仓 E 实测好描述 96.2% vs 模糊 46.4% vs 误导 5.7%（`Agent工具设计-五类六原则-深读卡.md L77-79`）。调试铁律：Agent 选错工具→先查描述再怪模型（同卡 L80）。
- **延迟披露有定量收益**：工具从 46 减到 19、准确率反 +44%（Codex 转述）；MCP 工具按需加载 150K→2K tokens（−98.7%）；Tool Search 使 Opus 4 49%→74% 且 token −85%（`AGENT-METHODOLOGY.md §2 D4 L122-127`；`Agent工具设计-五类六原则-深读卡.md L72、L95`）。
- **披露策略按三变量选**：工具数量×上下文预算×审计需求——skill 式懒加载（frontmatter 常驻约 100-200 tokens）、MCP 全量预载（反例：5 个 server 可达 50,000 tokens）、白名单动词薄客户端三备选各有适用面（`AGENT-METHODOLOGY.md §2 D4 L128-132`）。
- **保真性原则：转换可以，必须在账本上**——静默输入转换是反模式（工具吸收了本该模型学习的信号）；tool-call repair 每次升格都打 `[repair]` 账本日志是正确落地（`Agent工具设计-五类六原则-深读卡.md L83-86`）。
- **三代演进与自我修正**：API 封装→ACI（SWE-agent arXiv 2405.15793 四原则）→发现×调用×编排（Anthropic 三件套 2025-11-24）；2026-08 SWE-agent 官宣被 mini-swe-agent 接棒进 maintenance-only——极简接口反向吞噬重接口（`Agent工具设计-五类六原则-深读卡.md L89-97`）。
- **深读卡作者的批判（非原框架所有）——五类框架在生产 coding agent 语境有两个盲点**：①验证工具没有位置（防 Goodhart＋exit code 即证据），建议六分法感知／执行／验证／协作／沟通／触发；②「协作工具」掩盖了进程级 spawn 与协议级 MCP／A2A 的分层（`Agent工具设计-五类六原则-深读卡.md L99-104`）。
- **ACI 自身有失败模式四条**：over-specialization／hidden failures／abstraction overhead／constraint mismatch——ACI 必须对着真实轨迹迭代，不是设计一次（`Agent工具设计-五类六原则-深读卡.md L104`）。
- **AAIF 双支柱格局**：A2A（agent 间协议，Google 发起）与 MCP（agent×工具协议，Anthropic 发起）；MCP 的 stateless 转向（2026-07-28 GA）与六版本演进史见 讲透modelcontextprotocol/explain/01+03（`讲透宇宙/05-侦/讲透AAIF/README.md L31`）。
- **数据面双雄是同题两种架构答案**：agentgateway（Envoy 生态，Rust+Go 混合，7792 节点最大图谱）vs agent-router（K8s CRD 原生，Go 单仓，3083 节点）——agent 流量治理的对照样本（`讲透宇宙/05-侦/讲透AAIF/README.md L32、L12-13`）。
- **MCP 规范仓有死代码实证**：AUTO_TRANSITION_RULES／getStalenessRule 死导出（真实迁移硬编码 processor.ts L135+，config.ts L63 裸 .find 绕过）；「validate-examples CI 门禁」不成立（全部 workflow 零调用）（`讲透宇宙/05-侦/讲透AAIF/README.md L34`；细节逐字见 `讲透宇宙/02-透/讲透modelcontextprotocol/README.md L18-19`）。
- **生态收录信号**：mcp-tools（含 skills 生态）主题 373 仓 DeepWiki 覆盖 97%——收录偏好最强国，与 research-artifact 7% 是两个极端（`SYNTHESIS/REPORT.md L47、L68`）。

## 2 · 关键仓（18 个，数据取自 REPOS.tsv）

| 仓 | ★ | 深度 | 一句话定位 | 去哪读 |
|---|---|---|---|---|
| punkpeye/awesome-mcp-servers | 97669 | C | MCP server 清单母仓；仅知识层，未读 | 仅 DeepWiki：讲透Agent/punkpeye_awesome-mcp-servers |
| upstash/context7 | 64712 | C | 文档按需注入 MCP；仅知识层，未读 | 仅 DeepWiki：讲透Agent/upstash_context7 |
| aaif-goose/goose | 56513 | B | 协议消费者侧最大样本：Rust 核心＋TS 桌面＋TUI 全家桶，图谱 4437n/9220e（`讲透AAIF/README.md L11、L33`） | 讲透宇宙/02-透/讲透goose |
| ChromeDevTools/chrome-devtools-mcp | 55185 | C | 浏览器调试 MCP；仅知识层，未读 | 仅 DeepWiki：讲透Agent/ChromeDevTools_chrome-devtools-mcp |
| github/github-mcp-server | 34422 | C | GitHub 官方 MCP server；仅知识层，未读 | 仅 DeepWiki：讲透Agent/github_github-mcp-server |
| ComposioHQ/composio | 31054 | C | 工具集成平台（ACI 商业侧样本）；仅知识层，未读 | 仅 DeepWiki：讲透Agent/ComposioHQ_composio |
| PrefectHQ/fastmcp | 28406 | C | Python MCP server 框架；仅知识层，未读 | 仅 DeepWiki：讲透Agent/PrefectHQ_fastmcp |
| a2aproject/A2A | 26518 | B | agent2agent 协议（Google 发起），图谱 183n/352e＋6 篇 explain（`讲透AAIF/README.md L10`） | 讲透宇宙/02-透/讲透A2A |
| agentsmd/agents.md | 25469 | B | AGENTS.md 标准官网，小仓全链 55n/81e（`讲透AAIF/README.md L15`） | 讲透agents.md |
| modelcontextprotocol/python-sdk | 24841 | C | MCP 官方 Python SDK；仅知识层，未读 | 仅 DeepWiki：讲透Agent/modelcontextprotocol_python-sdk |
| czlonkowski/n8n-mcp | 23252 | C | n8n 工作流 MCP 桥；仅知识层，未读 | 仅 DeepWiki：讲透Agent/czlonkowski_n8n-mcp |
| transitive-bullshit/agentic | 18081 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/transitive-bullshit_agentic |
| microsoft/mcp-for-beginners | 17644 | C | 微软 MCP 教程；仅知识层，未读 | 仅 DeepWiki：讲透Agent/microsoft_mcp-for-beginners |
| a2ui-project/a2ui | 17245 | C | A2A UI 层；仅知识层，未读 | 仅 DeepWiki：讲透Agent/a2ui-project_a2ui |
| ag-ui-protocol/ag-ui | 17158 | C | agent×前端事件协议；仅知识层，未读 | 仅 DeepWiki：讲透Agent/ag-ui-protocol_ag-ui |
| apify/apify-mcp-server | 16021 | C | Apify 官方 MCP server；仅知识层，未读 | 仅 DeepWiki：讲透Agent/apify_apify-mcp-server |
| CoplayDev/unity-mcp | 15935 | C | Unity 编辑器 MCP；仅知识层，未读 | 仅 DeepWiki：讲透Agent/CoplayDev_unity-mcp |
| modelcontextprotocol/modelcontextprotocol | — | B | MCP 协议规范＋SDK（Anthropic 发起），图谱 633n/1800e（`讲透AAIF/README.md L14`） | 讲透宇宙/02-透/讲透modelcontextprotocol |

深度口径：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆或清单。

## 3 · 按需求去哪读

| 你要… | 读什么 | 为什么是它 |
|---|---|---|
| 入门：给 agent 造工具的规范 | `Agent工具设计-五类六原则-深读卡.md L17-52` | 五类框架＋两个生产系统（agent_host 13 工具／opencode 全表）逐类归档 |
| 入门：MCP/A2A 是什么关系 | `讲透宇宙/05-侦/讲透AAIF/README.md L29-34` | 双支柱＋数据面双雄＋应用端三视角，组级导航 |
| 选型：披露策略怎么定 | `AGENT-METHODOLOGY.md §2 D4 L118-132` | 主表＋三备选适用条件，按工具数×预算×审计三变量 |
| 选型：专用工具还是 Skill | `Agent工具设计-五类六原则-深读卡.md L56-61` | 判据三问（参数复杂度／变更频率／模型能力），两路线同仓共存实证 |
| 动手：写好工具描述 | 同上卡 `L75-80` | 72%→90%／96.2% vs 46.4% 数字链＋「先查描述再怪模型」铁律 |
| 动手：搭 agent 流量网关 | `讲透agentgateway/` vs `讲透agent-router/`（各 12 篇 explain） | Envoy 扩展 vs K8s CRD 两种架构答案可直接对照 |
| 深挖：MCP 规范的演进与死代码 | `讲透宇宙/02-透/讲透modelcontextprotocol/explain/01+03` | stateless 转向（2026-07-28 GA）＋六版本演进＋死导出勘误 |
| 防 worship：ACI 失败模式 | `Agent工具设计-五类六原则-深读卡.md L104` | 四条失败模式＋「对着真实轨迹迭代」 |
| 看批判：五类框架盲点 | 同上卡 `L99-103` | 验证工具无位置→六分法建议；协议分层被掩盖 |

## 4 · 未决与盲区

- L4MCP协议 18 仓里 16 仓仅 C 知识层（`STATS.md L35`）：awesome-mcp-servers／context7／composio／fastmcp 等工具层明星仓无一手机制核对。
- agentgateway／agent-router 两仓在 `REPOS.tsv` 第 4 列 star 为空（表内记「—」）、深度 B；其图谱规模（7792n／3083n）以组 README 为锚（`讲透AAIF/README.md L12-13`）。
- 工具卡两处明示未核实项：IATs 的 arXiv 号仅见残缺引用（2610.16165 非完整 ID）按铁律不凭记忆补全；Simple Notes／Advanced JSON Cards 无独立一手出处不展开（`Agent工具设计-五类六原则-深读卡.md L124`）。
- Anthropic 数字链（72%→90%、−98.7%、−85%）为官方博客一手核实（2026-08-26），但属厂商自报，无第三方复现（同卡 L106-117）。
- MCP 死导出勘误是单仓单版本快照，规范仓仍在快速演进（`讲透AAIF/README.md L31`）。
- A2A 协议仓图谱仅 183 节（docs 小仓），机制层结论须配合 6 篇 explain 而非图谱规模下判断（`讲透AAIF/README.md L10`）。

## 5 · 口径

- 本页数字来源：`REPOS.tsv`（第 6 列 layer12=L4MCP协议 18 仓，＋AAIF 组 agentsmd/agents.md（L10技能资源）与 aaif-goose/goose（L2编码Agent）补入；按第 4 列 ★ 降序取前 17 行——0x4m4/hexstrike-ai 13556／mcp-use 10917 落榜；agentgateway 与 theagentrouter/agent-router star 列为空未入星序，其资产在 AAIF 组 README 有全链记录）、`STATS.md L35`、`LAYERS.md L87-106`。
- 锚的两种写法：源件锚 `<路径> L起-止`；digest 锚 `_kb/digest/<id>.md L<n>`（标「digest」的是二手导航，回源件再引用）。锚根路径：`AGENT-METHODOLOGY.md`、`_kb/digest/` 以 `/usr-data/data2/aiplus/agentic-books/` 为根；`SYNTHESIS/` 以 `/usr-data/data2/repos/agent-repos/` 为根；`STATS.md`／`LAYERS.md` 以 `/usr-data/data2/aiplus/agent-survey/` 为根；其余相对路径以 `/data/usershare/ai/work4ai/` 为根。
- 转述声明：结论转述自上述源件，未重跑任何基准；仓表 ★ 与深度照抄 `REPOS.tsv` 第 4/21 列（第 4 列为空的仓记「—」）。
