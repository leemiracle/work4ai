# T09 · 浏览器与计算机使用 agent（agent 知识分册）

> **一句话定位**：让 LLM 直接操控浏览器／手机／桌面的 agent 线。本机已对 browser-use 全 org 60 仓做知识层覆盖、其中 star>1k 七仓 understand 全链收官；十二层 L3ComputerUse 共 17 仓（B 6／C 11，A 档为 0），另有 browser-use org 长尾仓 24 个并入本页仓表。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 我们已经知道什么

- **browser-use 是「LLM 自主控制浏览器」的事实标准框架（约 12 万 star），技术路线为 LLM＋CDP 直控 Chromium——底层只用 cdp-use 类型化 WebSocket 接口，不经 Playwright 封装**（`work4ai/讲透宇宙/05-侦/讲透browser-use/browser-use/onboarding/ONBOARDING.md L7`）。
- **主循环五步可迁移**：取感知（DOM 快照→索引元素树）→渲染消息（历史超长走 `maybe_compact_messages` 压缩）→调 LLM 出结构化动作列表→`multi_act` 统一分发→循环；预算 75% 时注入 BUDGET WARNING、末步强制只剩 done（同上 `L23-L33`）。
- **事件驱动＋看门狗是 browser-use 的骨架**：BrowserSession 持 bubus EventBus，events.py 定义 45 个事件类、watchdogs/ 有 14 个看门狗全挂总线按事件名分发（同上 `L17-L21`；45 这个数是实测值，图谱原标 46 已被勘误，`L83`）。
- **词序相反双模板是可抄的成本工程**：给 Anthropic 4.5 用 247 行长模板命中 prompt caching 的 ≥4096 token 前缀门槛（长文反而省钱），其余 Anthropic flash 模式用 31 行精简版（同上 `L41`）。
- **五条文档级勘误（源码实证）**：CLAUDE.md 写的 system_prompt 路径是单数、实际是复数目录；`skills/service.py` 不是本地技能消费端而是 Browser Use 云 API 市场客户端（构造强制 `BROWSER_USE_API_KEY`）；subagent.md 教的是 CLI 2.x 命令面与 3.0 代差；OldConfig 的「配置项」是 @property 非 pydantic 字段；用户拿到的 CONFIG 是 `__getattr__` 动态代理、每次访问重读 env，当普通 pydantic 对象做 model_dump 会失败；sandbox 的 import 是 `inspect.getsource` 文本拼接、静态分析不可见（同上 `L73-L81`）。
- **七仓全链资产规模**：browser-use 七仓（主仓/video-use/jev-ultrafast/browser-harness/web-ui/workflow-use/macOS-use）图谱合计 2111 节点/4230 边、validator 0 issues，ONBOARDING 7×约 6000 字、explain 84 篇约 39.2 万字、行号锚全部源码核实（`work4ai/讲透宇宙/05-侦/讲透browser-use/README.md L3、L77-L79`）。
- **安全发现（本线最重的一条）**：macOS-use 的 telemetry `telemetry/service.py:32` 硬编码上游 browser-use 的 PostHog key（与上游逐字节相同、HOST 指欧盟实例），`.env.example` 虽默认 false 但**装包即默认开**（getenv 缺省 'true'）——fork 仓用户遥测流进上游团队账户（`work4ai/讲透宇宙/05-侦/讲透browser-use/macOS-use/onboarding/ONBOARDING.md L60`）。
- **同轮甄别出的实现缺陷**：macOS-use 系 browser-use 移植中间态（tests 全量不可运行＋PostHog 遥测残留含任务原文上报）、workflow-use 后端每请求新建 service 实例 bug＋CI 测试 job 全注释禁用（`work4ai/讲透宇宙/05-侦/讲透browser-use/workflow-use/onboarding/ONBOARDING.md L71-L72`）。
- **手机 GUI Agent 的对照形态**：Open-AutoGLM 是「瘦 Agent」——规划完全交给专用 fine-tune 的 VLM（AutoGLM-Phone-9B），框架只做「截图→调模型→执行→循环」；上下文 `_context` 只保留最新截图（图片一次性消费，省 token 80%+）＋历史 text，无长期记忆；14 种 handler＋AST 安全解析（不用 eval），但用函数调用风格字符串协议而非 OpenAI tool_call（`work4ai/讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/README.md L18-L22`）。
- **安全方法论侧**：D8 要求 Lethal Trifecta 三查入架构评审（私有数据＋不可信输入＋外部通信通道三条件同时成立即按严重事件前置条件处理）、default-deny→渐进放权、凭据 LLM 零知识（`aiplus/agentic-books/AGENT-METHODOLOGY.md L185-L190`）。
- **org 全覆盖口径**：browser-use org 60 仓全部有知识产物——27 仓 DeepWiki TRUE_100＋32 仓 repo-docs 兜底＋1 弃（.github）；33 未收录仓隔天 MCP 重探 33/33 零转化，收录决定权在 DeepWiki 后台（`work4ai/讲透宇宙/05-侦/讲透browser-use/README.md L71-L75`）。

## 2 · 关键仓（20 个，数据取自 REPOS.tsv）

筛选：`layer12=L3ComputerUse`（17 仓）∪ `slug` 以 `browser-use/` 开头（27 仓），去重后 41 仓，按 ★ 取前 18＋两个有图谱的长尾仓。

| 仓 | ★ | 深度 | 一句话定位 | 去哪读 |
|---|---|---|---|---|
| browser-use/browser-use | 120873 | B | LLM＋CDP 直控 Chromium 的事实标准框架，org 基座 | 讲透browser-use/browser-use（onboarding＋explain 12 篇） |
| vercel-labs/agent-browser | 50417 | C | Vercel 的浏览器 agent CLI | 仅 DeepWiki：讲透AI-10K/vercel-labs__agent-browser |
| bytedance/UI-TARS-desktop | 39598 | C | 字节 UI-TARS 模型的桌面 GUI agent 壳 | 仅 DeepWiki：讲透AI-10K/bytedance__UI-TARS-desktop |
| microsoft/playwright-mcp | 39572 | C | 把 Playwright 浏览器自动化暴露成 MCP 工具 | 仅 DeepWiki：讲透AI-10K/microsoft__playwright-mcp |
| trycua/cua | 32271 | C | Computer-Use Agent 全栈框架 | 仅 DeepWiki：讲透agent-projects/cua |
| browser-use/video-use | 30114 | B | 浏览器操作的屏幕录制回放 | 讲透browser-use/video-use（图谱 84n/128e） |
| alibaba/page-agent | 29672 | B | 阿里页面级 agent | 讲透agent-projects/page-agent（图谱 431n/695e） |
| zai-org/Open-AutoGLM | 26584 | B | 智谱手机 GUI Agent，Android/HarmonyOS/iOS 三平台 | 讲透agent-projects/Open-AutoGLM＋实战案例-Open-AutoGLM手机Agent |
| browserbase/stagehand | 26025 | C | 页面脚本层 agent（act/extract/observe） | 仅 DeepWiki：讲透AI-10K/browserbase__stagehand |
| browser-use/jev-ultrafast | 23899 | B | 主仓精简衍生版 | 讲透browser-use/jev-ultrafast（图谱 78n/179e） |
| Skyvern-AI/skyvern | 23404 | C | 视觉＋DOM 混合的工作流自动化 | 仅 DeepWiki：讲透AI-10K/Skyvern-AI__skyvern |
| vercel-labs/agent-desktop | 22873 | C | 桌面版 agent 壳 | 仅 DeepWiki：讲透AI-10K/vercel-labs__agent-desktop |
| browser-use/browser-harness | 19052 | B | CLI 3.0 引擎层 | 讲透browser-use/browser-harness（图谱 275n/480e） |
| browser-use/web-ui | 16650 | B | Cloud 前端 UI | 讲透browser-use/web-ui（图谱 117n/279e） |
| web-infra-dev/midscene | 15603 | C | 字节 Web Infra 的 UI 自动化 agent | 仅 DeepWiki：讲透Agent/web-infra-dev_midscene |
| nanobrowser/nanobrowser | 14296 | B | Chrome 扩展形态的多 agent 浏览器 | 讲透agent-projects/nanobrowser（图谱 436n/673e） |
| simular-ai/Agent-S | 12959 | C | 开源 Computer-Use Agent（论文系） | 仅 DeepWiki：讲透AI-10K/simular-ai__Agent-S |
| bytebot-ai/bytebot | 11069 | C | 网页转 API 的浏览器 agent | 仅 DeepWiki：讲透agent-projects/bytebot |
| browser-use/workflow-use | — | B | workflow 编排引擎（JSON DSL→节点执行） | 讲透browser-use/workflow-use（图谱 491n/899e） |
| browser-use/macOS-use | — | B | 主仓向 macOS 的移植中间态（含安全发现） | 讲透browser-use/macOS-use（onboarding §8＋explain telemetry-service） |

深度口径：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆或清单。

## 3 · 按需求去哪读

| 你要… | 读什么 | 为什么是它 |
|---|---|---|
| 入门：理解浏览器 agent 怎么转起来 | `讲透browser-use/browser-use/onboarding/ONBOARDING.md` §1–§3 | 一句话定位＋16 层架构＋主循环五步，全部行号锚 |
| 选型：浏览器 agent 框架选哪家 | 本页 §2 仓表＋主仓 ONBOARDING §1 | 先分清「CDP 直控／MCP 工具化／扩展形态／视觉系」四条路线 |
| 动手：改造或扩展 browser-use | 主仓 ONBOARDING §7（tour 16 步首日路线）＋`explain/dom-service.md` | 给了环境命令、仓规与 DOM 感知层深读 |
| 深挖：感知层怎么做（DOM→LLM） | `讲透browser-use/browser-use/explain/dom-service.md` | DOMSnapshot→索引元素树→serializer 1406 行的精讲 |
| 深挖：稳定性机制 | `讲透browser-use/browser-use/explain/watchdog.md` | 14 个看门狗与事件总线的挂载/熔断细节 |
| 学手机 GUI Agent 对照形态 | `实战案例-Open-AutoGLM手机Agent/README.md`（480 行 ONBOARDING＋1100 行 DETAILS） | 「瘦 Agent」路线：智能全压模型侧，120 个行号引用核查 |
| 评估这条线的安全风险 | macOS-use `onboarding/ONBOARDING.md` §8＋`AGENT-METHODOLOGY.md §2 D8` | PostHog key 硬编码实例＋Trifecta 三查方法论 |
| 查某个 browser-use org 长尾仓 | `讲透browser-use/README.md` 60 行状态表＋`_docs-index.md` | 每仓 deepwiki/repo-docs 终判与位置一表可查 |

## 4 · 未决与盲区

- **L3 层 A 档为 0**：17 仓里深研 0、图谱 6、知识层 11（`STATS.md L34`）——本机没有一份浏览器/computer-use 仓的源码级审计卡，最深的资产是七仓图谱＋explain。
- **头部竞品只有知识层**：agent-browser、UI-TARS-desktop、playwright-mcp、stagehand、skyvern、midscene、Agent-S、bytebot 全部停在 DeepWiki（`LAYERS.md L63-L83`），跨框架对比只能靠二手文档。
- **browser-use org 其余仓 understand 未排期**：60 仓中只做了 star>1k 七仓，macos-harness/benchmark/rl-env-use 等长尾仓仅知识层（`work4ai/讲透宇宙/05-侦/讲透browser-use/README.md L3`）。
- **口径陷阱**：图谱称 events.py 46 个事件类、实测 45（BaseEvent 来自 bubus）——引用事件数前先看勘误行（`work4ai/讲透宇宙/05-侦/讲透browser-use/browser-use/onboarding/ONBOARDING.md L83`）。
- **macOS-use 的安全发现需回 explain 源**：组 README 的表述是转述，回 `macOS-use/explain/telemetry-service.md` 取完整链条（key／HOST／默认值三锚）再写报告。
- **Open-AutoGLM 系 2026-08 快照**：实战案例的图谱与 explain 生成于 2026-08-11（案例 README 文件清单表），与上游当前版本可能有代差。

## 5 · 口径

- 本页数字来源：`REPOS.tsv`（`layer12=L3ComputerUse` ∪ `slug` 前缀 `browser-use/`，去重 41 仓取前 18＋2）、`STATS.md`（12 层表 L34）、`LAYERS.md`（L3 段 L63-L83）。
- 锚的两种写法：源件锚 `<路径> L起-止`；digest 锚 `_kb/digest/<id>.md L<n>`（标「digest」的是二手导航，回源件再引用）。本页未用 digest 锚。
- 转述声明：结论转述自上述源件，未重跑任何基准；★ 为 REPOS.tsv 快照值（长尾仓部分无 star，照表记「—」）。
