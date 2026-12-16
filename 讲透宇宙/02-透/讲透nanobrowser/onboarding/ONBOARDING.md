# nanobrowser Onboarding（Chrome AI 浏览器 agent 扩展 · 图谱导览）

> 基准：nanobrowser v0.1.13（commit 322384f，238 文件；图谱 436 节点/673 边/14 层/15 步 tour，validator 0 issues）。图谱在仓内 `/usr-data/data2/repos/agent-repos/agent-projects/nanobrowser/.understand-anything/knowledge-graph.json`。全部行号锚均源码核实。

## 1. 项目定位：一句话与边界

nanobrowser 是一个开源的 Chrome 扩展（MV3），把"AI 操作浏览器"做进侧边栏：用户在 side-panel 用自然语言下任务，扩展内的多 agent 系统读取页面 DOM 树、规划、点击、填表、翻页，直至任务完成。它自称是 OpenAI Operator / Perplexity Comet 的开源平替——**模型自带**（用户在设置页配自己的 LLM API key，支持 OpenAI/Anthropic/Azure/DeepSeek/Gemini/Ollama 等 provider），扩展只提供编排与浏览器执行层。动作协议直接继承 Python 生态的 browser-use 项目（v0.1.41，见 §4），因此可以把它理解为"browser-use 的 TypeScript/Chrome 扩展转世"。

技术形态：pnpm+turbo monorepo，React+Tailwind 前端，TypeScript 全覆盖，无后端服务、无自有 API——所有 LLM 调用从扩展 background service worker 直连用户配置的 provider 端点。

## 2. 仓库布局：五个 workspace 包 + 两类页面 + 扩展主体

```
package.json / turbo.json / pnpm-workspace.yaml     # monorepo 骨架（turbo 定义 build/dev 流水）
chrome-extension/          # 扩展主体：manifest 生成器 + background + public 资源
packages/storage           # chrome.storage 持久化（6 类设置店+聊天历史）
packages/i18n              # 国际化（源语言 en/pt_BR/zh_TW，构建期生成 _locales）
packages/schema-utils      # JSON Schema 工具（browser-use 动作 schema 在此）
packages/shared|ui|dev-utils|zipper|hmr  # 共享前端基建 + 热更新引擎
pages/side-panel           # 主聊天界面（React）
pages/options              # 设置页；pages/content  # 内容脚本入口
```

图谱 L01-L03 层对应这套布局。注意 manifest 不是手写 JSON 而是 `chrome-extension/manifest.js:52` 的生成器：`withSidePanel`（manifest.js:16，Firefox 不支持 sidePanel 时整体裁掉）与 `withOperaSidebar`（manifest.js:33，Opera 走 sidebar_action）两个 HoC 按 `__FIREFOX__/__OPERA__` 构建开关叠加，最终 manifest 请求 `host_permissions: ['<all_urls>']`（manifest.js:63）+ 7 项 permissions（storage/scripting/tabs/activeTab/debugger/unlimitedStorage/webNavigation，manifest.js:64）——`debugger` 权限是它能用 CDP 驱动页面的根。

## 3. 运行时架构：三个执行边界

- **background service worker**（`chrome-extension/src/background/index.ts`，361 行）：常驻中枢。`chrome.sidePanel.setPanelBehavior`（index.ts:30）实现"点图标即开侧栏"；tab 加载完成即向其注入 buildDomTree 脚本（index.ts:32-37）；`chrome.debugger.onDetach` 监听用户手动取消调试器并取消任务（index.ts:40-48）；`onConnect`（index.ts:77）只信任 `side-panel-connection` 端口且校验 senderUrl 必须等于扩展自己的 side-panel URL（index.ts:83 "Blocked unauthorized"），鉴权后分发 `new_task/follow_up_task/cancel` 等消息。
- **side-panel UI**（`pages/side-panel/src/SidePanel.tsx`）：React 前端。`chrome.runtime.connect`（SidePanel.tsx:306）建立长连接端口，维持心跳（SidePanel.tsx:336 处理 heartbeat_ack），ChatInput 提交任务、MessageList 按 actor 渲染事件流。
- **content script**（`chrome-extension/public/buildDomTree.js`，1505 行）：不经过任何构建加工直接发布的页面内脚本，定义 `window.buildDomTree`（buildDomTree.js:1），递归遍历 DOM（buildDomTree.js:1238）产出带 index、可交互性标注、层级缩进的元素树，是 Navigator 的"眼睛"。

任务生命周期：side-panel 发 `new_task` → background 建 `Executor` 并订阅事件 → Executor 循环调 Planner/Navigator → 事件流回推 UI 渲染。

## 4. 多 agent 编排：Executor + Planner/Navigator（第三个角色已被删除）

核心在 `chrome-extension/src/background/agent/`（图谱 L05-L07 层）：

- **BaseAgent**（agents/base.ts:35）：泛型抽象基类，持有 LangChain `BaseChatModel` + Zod 输出 schema；`withStructuredOutput` 开关（base.ts:61）按模型能力决定走结构化输出还是手动 JSON 提取——Llama 系不支持 structured output，走手动提取并打日志（base.ts:114）。
- **PlannerAgent**（agents/planner.ts:48）：产出 JSON 计划（plannerOutputSchema）。
- **NavigatorAgent**（agents/navigator.ts:75）：产出动作序列。
- **Executor**（executor.ts:38）：编排者。`execute()`（executor.ts:128）跑 `for step < maxSteps` 主循环：每步先按 `planningInterval`（executor.ts:157）或 Navigator 报告完成时重跑 `runPlanner()`（executor.ts:235）刷新计划，再执行 Navigator 动作；`checkTaskCompletion`（executor.ts:112）以 planner 的 `result.done === true` 判定收工。`addFollowUpTask`（executor.ts:101）支持追问续跑，`cancel()`（executor.ts:337）做 abort+清理双保险。
- **提示词**：BasePrompt（prompts/base.ts:10）+ PlannerPrompt（prompts/planner.ts:7）/NavigatorPrompt（prompts/navigator.ts:10）装配器 + templates 三模板。Navigator 系统提示词（prompts/templates/navigator.ts）规定了 `[index]<type>text</type>` 的交互元素输入格式与 `current_state/memory/next_goal/action` 的 JSON 输出契约——这套格式与 browser-use 的 prompt 同源。

**幽灵勘误（重要）**：AGENTS.md:85-87 声称存在三个 agent（Navigator/Planner/**Validator**），三重证据证伪：无 validator.ts、后端 `Actors` 枚举（event/types.ts:1）仅四值（SYSTEM/USER/PLANNER/NAVIGATOR）、background 启动时还要 `cleanupLegacyValidatorSettings()` 清理它的遗留配置（index.ts:276）。历史版本中的 Synthesizer 同样无迹——全仓 grep 零命中（连注释都没有）；旧三角色的"验收"职责如今是 **Planner 系统提示词里的一段**（templates/planner.ts:39-50 TASK COMPLETION VALIDATION，含"凭据场景标记完成并请用户自行登录"等规则），Navigator 完成信号由下一次 planner 周期运行验证（executor.ts:170-172 注释）——验收从角色降格成了提示词。残迹还在 UI：`pages/side-panel/src/types/message.ts` 的 ACTOR_PROFILES 共 **7 个档案**（user/system/planner/navigator/validator/manager/evaluator），validator 档尚靠 SidePanel.tsx:245 的 legacy 分支苟活，manager/evaluator 纯死档——读文档不如读枚举。

## 5. browser-use 血统：动作协议与浏览器驱动

- **动作 schema**：`packages/schema-utils/lib/json_schema.ts:1` 头部注释自证："json schema exported from **browser-use v0.1.41** with minor changes"——七条裁改（2 改：page_id→tab_id、给动作加 intent；5 删：extract_content/DragDrop/save_pdf/Position/NoParamsAction）。`agent/actions/schemas.ts` 是其 Zod 镜像，`actions/builder.ts` 把动作分派到 chrome API。注意：该 JSON Schema 快照**运行时零消费**（引用仅在 schema-utils 包内两个 example），真协议是 Zod 经 agents/navigator.ts:90 `convertZodToJsonSchema` 现场转换——快照是族谱，Zod 才是活人；两套动作清单已漂移（快照 scroll_down/up vs 活代码 scroll_to_percent 家族）。
- **浏览器驱动**：`browser/page.ts`（1622 行）不走裸 CDP，而是 import puppeteer-core 的浏览器版构建（page.ts:9-13），`attachPuppeteer()`（page.ts:97）经 `chrome.debugger` attach 后接管页面；截图走 JPEG 80% 质量（page.ts:464）。`browser/context.ts:18` 的 `_attachedPages` Map 维护 tabId↔Page 生命周期。
- **DOM 注入**：`browser/dom/service.ts` 用 `chrome.scripting.executeScript` 注入 buildDomTree 到主 frame（service.ts:138）与子 frame（service.ts:242），clickable 子服务计算可点击元素坐标，history 子服务记录标签页访问轨迹供上下文回放。

## 6. 数据与安全：storage 六店、guardrails 双向关卡、可关遥测

- **storage 包**：`BaseStorage`（packages/storage/lib/base/base.ts）抽象 chrome.storage 三域（StorageEnum：Local/Sync/Managed/Session，base.ts:64 默认 Local），subscribe 机制驱动 React。设置面六店：llmProviders（provider 配置：apiKey/baseUrl，llmProviders.ts:12-13）、agentModels（planner/navigator 模型分role 配置）、firewall、analytics、speechToText、generalSettings；外加 chat 历史（lib/chat/history.ts）、用户 profile、prompt 收藏。
- **guardrails**（background/services/guardrails/）：`SecurityGuardrails` 类（index.ts:17）+ 单例 `guardrails`（index.ts:176）。patterns.ts:12 `SECURITY_PATTERNS`（含信用卡号检测，patterns.ts:101）+ patterns.ts:110 `STRICT_PATTERNS` 两档，`getPatterns(strict)`（patterns.ts:136）按严格度取用；sanitizer 负责进出 LLM 内容的清洗。这是全仓唯一有测试的模块（`__tests__/guardrails.test.ts`）。prompt 注入防御是双层的：guardrails sanitize（messages/utils.ts:237）+ 提示词标签协议前后各三遍大写警告（messages/utils.ts:259-274）。
- **analytics**：PostHog 的 MV3 兼容构建（analytics.ts:2 `module.no-external`，规避 CSP），key 从构建期 `VITE_POSTHOG_API_KEY` 注入（analytics.ts:64），未配置即静默禁用；autocapture/capture_pageview 全关（analytics.ts:75-76），只上报任务级事件——隐私姿态克制。

## 7. 构建链与开发工作流

turbo 定义任务图；chrome-extension 用 vite（vite.config.mts）打成 `background.iife.js`/`content/index.iife.js`（manifest.js:66-76 引用产物名）。开发期的核心体验是 **packages/hmr**——扩展专用热更新引擎（initClient/initReloadServer/双插件监听 public 与 rebuild，图谱 L12 层），改代码不必重载扩展。i18n 链路：`packages/i18n/genenrate-i18n.mjs`（文件名拼写错误钉版：generate 多了个 n）扫描 `locales/` 目录生成 `type.ts` 的 MessageKey 交叉类型与 `getMessageFromLocale.ts`；build.mjs:24 构建期产出 `_locales/`。**源语言只有 3 种**（en/pt_BR/zh_TW）——manifest 的 `default_locale: 'en'`（manifest.js:55）配合 `__MSG_` 占位符消费它们。

## 8. 新人上手路径与坑清单

**上手路径（对应 tour 15 步）**：README → manifest.js → background/index.ts → executor.ts → agents/ 三件 → prompts/templates → json_schema.ts+buildDomTree.js → page.ts puppeteer 桥 → storage → side-panel。跑起来：`pnpm install && pnpm dev`（turbo 流水），Chrome 加载 `chrome-extension/dist`，设置页配 provider key。

**坑清单（源码实证）**：
1. AGENTS.md 的 Validator 与历史 README 的 Synthesizer 均已不存在——以 `event/types.ts:1` 的 Actors 枚举为准（§4）。
2. `task/manager.ts` 是 **0 字节空壳**，任务状态管理全在 Executor 内存态——别在里面找逻辑。
3. UI 的 ACTOR_PROFILES 有 7 个档案，后端 Actors 只有 4 值——manager/evaluator 纯死档，validator 靠 legacy 分支半死（§4）。
4. `genenrate-i18n.mjs` 文件名拼写错误是历史钉版，引用时注意；i18n 源语言 3 种而非传闻的 12 种（§7）。
5. `json_schema.ts` 是 JSON Schema 快照（运行时零消费）、`actions/schemas.ts` 才是活的 Zod 协议——改动动作协议以 Zod 侧为准，快照仅作族谱参照（json_schema.ts:9 留有 TODO 自证）。
6. background 对 side-panel 端口有 senderUrl 白名单鉴权（index.ts:77-84），本地调试注入页面会被拒——这是特性不是 bug。
7. buildDomTree.js 不走构建链，直接改 public/ 下的它即可生效于注入；但它同时被 HMR 的 watch-public-plugin 盯着（开发期免重载）。
8. 权限面很大（`<all_urls>`+debugger），代码审计/企业合规评审时优先看 guardrails 与 index.ts 的端口鉴权两处。

——图谱 14 层自底向上：L01 根配置 → L02 文档 → L03 扩展清单 → L04 background 入口 → L05 agent 核心 → L06 I/O 协议 → L07 提示词 → L08 browser/DOM → L09 周边服务 → L10 storage → L11 i18n/schema-utils → L12 前端基建 → L13 options/content → L14 side-panel。沿 tour 15 步走一遍即完成首次巡航。
