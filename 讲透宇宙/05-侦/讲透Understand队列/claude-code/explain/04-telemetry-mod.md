# 04 · telemetry mod：把"插件分析"本身做成插件

## 一、角色定位

mods/telemetry/ 回答一个自指的问题：**插件生态的遥测，能不能也用插件机制来做？** mods/README.md:12 给它的职责定义——钩住 `$.telemetry` 的两个方法（log/mark），在 engine.create 的折叠处补上引擎没有的名词，让内建插件以第一方口径记遥测行、按批发送。它只有 369 行的 register.ts（wc -l 实测）加十几个子域，却是理解"mod 如何与引擎互相嵌入"的最佳样本：别的 mod 是引擎事件的消费者，telemetry 还要当名词的**提供者**——在引擎没有 `$.telemetry` 名词的场合，由它把同名方法补进引擎（register.ts:17-18 注释："On an engine with no `telemetry` of its own the step adds the noun"）。

它同时是这个生态的**门禁示范**：谁有资格往 Anthropic 的遥测管道里写行？答案写死在 gate 域——只有随二进制发布的 builtin 插件和引擎本体（core），第三方一律拒绝。

## 二、内部结构

### register.ts 的五段挂点

- **register.ts:27 `on('telemetry.*')`**——总闸先挂：`Gate.served(e, next)` 判 tier，`.catch(Gate.caught)` 兜异常。通配 `*` 让 gate 同时覆盖 telemetry.log 与 telemetry.mark 两个方法调用。
- **register.ts:31 `on('telemetry.log')` 与 :37 `on('telemetry.mark')`**——真正的行为钩子。log 有一个精细豁免：`e.to === 'collector'` 的条目"not this plugin's and goes on beneath"（register.ts:16-17）——发给 collector 的行不属于本插件管辖，直通下层；其余交给 `sender.telemetry.log/mark` 入队。
- **register.ts:41 `on('session.start')`**——只记一件事：`isInteractive = e.isInteractive`（:42），供 sender 判定会话形态。
- **register.ts:47 `on('session.end')`**——`await sender?.flush()`（:48）：会话结束把队列残余一次发出。
- **register.ts:53 `on('engine.create')`**——核心折叠：先 `await next(e)` 拿到下层引擎（:54），再 `sender = telemetryOf({...})`（:56）组装 Sender。组装实参是十几张惰性读取器：authorize/id/model 从 beneath.session 取，environment 读 12 个 env 位（:63-89：USER_TYPE/NODE_ENV/DISABLE_TELEMETRY/CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC/DO_NOT_TRACK/CLAUDE_CODE_CUSTOM_OAUTH_URL/CLAUDE_CODE_USE_GATEWAY/CLAUDE_CODE_PROVIDER_MANAGED_BY_HOST/USE_BEDROCK/USE_VERTEX/USE_FOUNDRY/USE_ANTHROPIC_AWS/USE_ANTHROPIC_GOOGLE_CLOUD/USE_MANTLE），facts 再读约 30 个 env 位（:92 起：入口、平台、CI、GitHub Actions 全家桶、SWE_BENCH 三件、WSL、CURSOR_TRACE_ID 等）。

### gate 域：tier 门禁四件套

- served-tiers/served-tiers.ts:5 `SERVED_TIERS = ['builtin', 'core']`——JSDoc（:2-4）："the plugins bundled in the binary, and the engine itself. A caller seated anywhere else is refused, on every build."
- served/served.ts:13-18——判定本体：`next.origin?.tier === undefined` 直接 throw（:14-16，无 origin 的调用是宿主错配）；tier 在表内 `next(e)` 放行，否则 REFUSED。
- refused/refused.ts:5-7——REFUSED 冻结常量，deny 文案原文 "$.telemetry serves the plugins built into Claude Code alone"；调用方 promise 以此 reject，宿主记进 debug log。
- caught/caught.ts:13-14——`.catch` 分支：门自身抛错（goes on 之前）视为拒绝；下层已给出的拒绝原样重放（`next.called ? next(e) : REFUSED`）。

### context 域：19 支探测线

context/index.ts:1-19 恰好 19 行 `export *`（现场计数）：client-type-of、context、context-of、entrypoint-of、environment-fields(-of)、identity、linux-distro-of、machine、probe(-of)、remote-hash-of、session-fields(-of)、shell-of、terminal-of、vcs-of、version-of、wsl-version-of。它们共同组装 context/context/context.ts:12-17 的 Context 四元组：identity（谁）、session（会话常量）、environment（env 块）、remoteHash（仓库远端哈希）——"Everything a row carries that holds for the whole session, gathered once before the first batch"（:6-7）：一次采集全会话复用，不逐行重探。

### entries 与 batching：条目词汇与发送节奏

entries/ 是全 mod 最密的域（ls 现场数 30 项）：batch-of/batch-stamp 管批次、checked-fields/checked-mark/checked-props/checked-value 管条目校验、choices-limit/choice-token/prop-limit 管字段预算、core-event-prefix/feature-prefix/event-prefix 管命名空间、ingest-url 管投递地址、is-refused-entry/refusal/refused-entry 管拒绝表达、wire-of 管线上格式。batching/ 四个常量（batch-rows/batch-window-ms/retry-delay-ms/is-retriable）定发送节奏：批满、到点、会话结束三条件触发（register.ts:18-19 "A batch goes out on a timer, when full, and when the session ends"）。

### is-analytics-off：四路关闭开关

is-analytics-off/is-analytics-off.ts:18-43 判定"此处一行都不能发"：isPrivate（nodeEnv==='test'、DISABLE_TELEMETRY/CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC 被设置、DO_NOT_TRACK 为真，:19-23）、isThirdParty（宿主不管理且任一第三方 provider 位为真：Bedrock/Vertex/Foundry/AnthropicAws/AnthropicGoogleCloud/Mantle，:25-34）、isGateway（USE_GATEWAY 或 policy 钉了 gateway 登录，:36-39）、isCustomDeployment（自定义 OAuth URL，:41）。四者任一为真即全关——"then the plugin sends nothing either"（:7-8）。

## 三、外部连接

**对引擎名词**：engine.create 折叠依赖 beneath 的 session/env/settings 三名词（register.ts:57-92）；diff mod 在 session.start 适配层里把 mark/log 接到 `$.telemetry`（diff register.ts:675-676），两边在这个名词上会师——diff 的面板事件因此能以第一方口径落行。**对类型根**：`import type { EngineInterface, On } from 'claude-code'`（register.ts:1）落在 mods/types/claude-code.d.ts——13186 行（wc -l 实测）的 `declare module 'claude-code'` 是插件 API 的唯一权威声明，On/GateNext/Origin/Caught/Telemetry 全部出自这里；telemetry/types/ 自己的 index.d.ts 则按 mods/README.md:86-101 的"类型即唯一声明"约定供他 mod 按路径引用。**对测试**：mods/telemetry/tests 被 .understandignore 裁出图谱，但 `claude plugin test mods/telemetry`（mods/README.md:26）照跑。

## 四、数据流

一条遥测行的一生：

1. 某内建插件调 `$.telemetry.mark(entry)`；宿主把 origin.tier 盖在 next 上。
2. gate 判 tier（served.ts:18）：非 builtin/core 即 REFUSED——第三方插件在这里被拦下，异常路径由 caught.ts:13-14 兜底。
3. 通过后进 register.ts:37 的钩子：`sender.telemetry.mark(e)` 入队（sender 未建或 e.to==='collector' 时直通下层，:31-35）。
4. 条目过 entries 域校验（checked-* 系列）：malformed 的带原因拒绝（register.ts:16 "a malformed entry is denied with its reason"）。
5. 发送侧每次组批前重估 context（19 支线一次采全）与 isAnalyticsOff（四路开关）；开着才发。
6. 三触发（批满 batch-rows/到点 batch-window-ms/session.end flush，register.ts:47-51）把批交 wire-of 组装、投 ingest-url；可重试错误按 retry-delay-ms 退避。

## 五、设计决策

**为什么门禁放 mod 而不放引擎？** SERVED_TIERS 的判定与拒绝文案全在插件层完成，引擎只负责在 next 上盖章 origin——把策略做成可读可测的数据（served-tiers.ts:5 一行数组），引擎保持哑管道。这是"宿主提供机制、插件提供策略"的分工样本。

**为什么 engine.create 是折叠点？** sender 需要 beneath（下层引擎名词）才能组装（register.ts:54-56），而 On 事件的洋葱序让 `await next(e)` 恰好拿到"没有本插件时的引擎视图"；在这个位置把 telemetryOf 产出的名词补回去，上层（更晚注册的）调用者拿到的 `$.telemetry` 就已经是本插件的实现——名词替换与事件拦截共用一套洋葱协议，不用发明第二种嵌入机制。

**为什么环境读取全部惰性？** environment/facts 是十几张 `async () => beneath.env.get(...)` 读取器而非启动期快照（register.ts:63-92）：env 与 policy 在会话中可能变化，批发送时现读现判，isAnalyticsOff 才不会拿陈旧开关放行。

**为什么 REFUSED 是冻结常量而不是 Error？** refused.ts:5-7 的对象带 deny 字段——调用方的 promise 以它 reject，宿主把它记进 debug log。用值而非异常类型区分"被拒"与"门坏了"（caught.ts 分支），调用方无需 try/catch 也能区分两态。

## 六、新人提示

1. **读序**：served-tiers.ts:5 → served/served.ts:13-18 → register.ts:27-56（五段挂点）→ context/context.ts:12-17 → is-analytics-off.ts:18-43。gate 先行，否则 register 的通配挂点读不懂。
2. **`telemetry.*` 通配不是玄学**：它同时拦 log/mark 两方法的调用事件（register.ts:27），gate 在前、行为钩子在后，靠洋葱序保证先门禁后入队。
3. **排查"遥测没发出去"按五问走**：tier 在不在表内（gate）？条目是否 collector 的（豁免）？malformed 吗（entries）？四路开关开了吗（is-analytics-off）？批触发了吗（batching）？每一问都有独立文件可查。
4. **别在测试外设 DO_NOT_TRACK 之外的开关**：isPrivate 把 NODE_ENV==='test' 也算关——本地起服务若带 NODE_ENV=test，遥测静默全关。
5. **加 env 位先查 facts 重复**：register.ts:92 起的 facts 清单已覆盖 30 来个位（GITHUB_* 全家、SWE_BENCH_* 三件、WSL/CURSOR 等），加新位前 grep 一遍防语义重叠；口径引用（19 支线/13186 行/369 行/30 项）均需现场复核。
