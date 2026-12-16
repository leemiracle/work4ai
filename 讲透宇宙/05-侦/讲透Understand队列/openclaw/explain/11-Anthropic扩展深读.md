# 11 Anthropic 扩展深读：CLI 后端、能力树闸与定价

## 角色定位

extensions/anthropic（图谱第 2 层，44 节点）是双 provider 插件：`anthropic` 直连 API、`claude-cli` 是订阅支撑的 CLI 后端。第 01 篇已讲清单与注册链，本篇深读四件：**cli-backend.ts**（288 行，进程 argv 与凭据传输）、**cli-auth-seam.ts**（31 行，交互性接缝）、**live-model-contract-gate.ts**（64 行，fail-closed 能力树合同闸）、**usage.ts + register.runtime.ts 的定价与档案归因**。

## 内部结构

**cli-backend.ts**：`buildAnthropicCliBackend`（:118）产出描述符。凭据侧最讲究：三形态 `oauth | token | api_key`（:26-30）；`createClaudeCliAuthInput`（:43-73）把密钥装进 `secretInput: {fd: 3, …}`——env 只写**文件描述符编号**（`CLAUDE_CODE_OAUTH_TOKEN_FILE_DESCRIPTOR: "3"`，:54），HMAC 指纹防串换（:58-60，密钥是模块级 `randomBytes(32)` :41），`createData` 惰性取数且 destroyed 后拒绝复用（:61-66），`cleanup` 里 `source.fill(0)` 销毁（:68-71）。`resolveClaudeCliAuthInput`（:75-115）对过期 OAuth 直接 throw 拒跑（:83-89）——:78-82 注释钉版语义：转发的 OAuth 是 OpenClaw 管理材料，**导入的原生 claude 登录绝不转发**（core 按身份验证直通），过期到达此处是真故障要大声失败。其他：`liveSessionRequirement` 要求 `msg_lifecycle_v1` 最低 2.1.206（:146-151）；argv `--disallowedTools` 显式禁 ScheduleWakeup/CronCreate/后台 Bash/Monitor（:207-208）；`subscriptionAuthDispatch: true`（:194）配 :190-193 注释——订阅 OAuth 直连 anthropic-messages 会被 Anthropic 路由到 metered extra-usage 计费，嵌入式运行改走 CLI 后端按 plan 限额；原生压缩以 `compact_result === "success"` 或 `compact_boundary` 事件确认（:164-188）。

**cli-auth-seam.ts（31 行）**：头注释即职责——"Setup may prompt for keychain-backed credentials while runtime paths stay non-interactive"（:1-4）。三函数：交互 setup 读凭据（:8-10）、非交互检查返回 `available/unreadable/missing` 三态（:13-26，供向导区分"没登录"与"登录了读不出"）、runtime 读取禁 keychain 提示（:29-31）。

**live-model-contract-gate.ts（64 行）**：动机写在头注释（:1-13）——Claude 请求塑形按 model-version 谓词选择，谓词不认识的模型会被塑形成 pre-4.6 形态（manual `budget_tokens` + caller sampling），当代模型两者都拒，于是"surfacing an unrecognized model would offer a selectable entry whose every request 400s"。解法不是维护会腐烂的家族 allowlist（:9），而是对照 `/v1/models` 公布的能力树：三轴检查 `CLAUDE_CONTRACT_CAPABILITY_CHECKS`（:37-44）——`thinking.types.adaptive.supported` ↔ `supportsClaudeAdaptiveThinking`、`effort.xhigh.supported` ↔ XhighEffort、`effort.max.supported` ↔ MaxEffort。`acceptsAnthropicLiveModelContract`（:51-64）**fail-closed**：capabilities 不可读直接 false（:56-58），每轴都必须 `advertised !== undefined && advertised === check.matches(ref)`（:60-63）——能力树与本地合同谓词不一致即隐藏该模型。

**usage.ts（346 行）OAuth 回退链**：`:255-272` 五级——anthropic OAuth → **claude-cli 档案回退**（:262-268）→ admin key（sk-ant-admin 前缀校验+编解码）→ API key → 放弃。回退的存在理由与缺陷都在注释里（:259-262）：CLI-only setup 的 keychain 登录同步在 claude-cli 档案而非 anthropic，没有回退就永远看不到订阅用量窗；但用量快照按 provider 键控，**native anthropic OAuth 与不同 Claude Code 账号共存时 native 赢，两行认证都显示它的配额**——按档案归因的修复tracked in #102807（:266）。

**Sonnet 5 定价硬编码（register.runtime.ts）**：`ANTHROPIC_OPUS_5_COST`（:101-106，input 5 / output 25 / cacheRead 0.5 / cacheWrite 6.25）；Sonnet 5 双档——促销价 `ANTHROPIC_SONNET_5_PROMOTIONAL_COST`（:109-113，2/10/0.2/2.5）与标准价 `ANTHROPIC_SONNET_5_STANDARD_COST`（:115-119，3/15/0.3/3.75），切换点 `Date.UTC(2026, 8, 1)`（:108，即 2026-09-01，注释 :107"introductory rate expires at the documented UTC month boundary"）；`resolveAnthropicSonnet5Cost`（:187-191）按当前时间选档，`applyAnthropicSonnet5Cost`（:850-861）套用。应用有前提（:918-920）：仅 provider 为 anthropic 且操作员未配置 cost override——:918 注释"Provider catalog defaults must not replace explicit operator pricing"。

**provider-discovery.ts（52 行）**：`resolveClaudeCliSyntheticAuth`（:11-38）把 CLI 凭据解析为合成认证三形态；`api_key_helper` 形态的 apiKey 是**非秘密标记**而非真值（:28-33，marker 常量来自 cli-constants.ts）。

## 外部连接

- **上游**：第 01 篇的 `registerAnthropicPlugin`（anthropic/register.runtime.ts:1201）在 :1218-1229 注册本篇全部面——cli-backend、provider、media provider、session discovery。
- **plugin-sdk 依赖**：能力谓词（supportsClaudeAdaptiveThinking 等）与凭据读取（readClaudeCliCredentialsCached）都来自 `openclaw/plugin-sdk`——扩展不自带这些合同，只做对照。
- **能力树来源**：`/v1/models` 端点即清单 modelCatalog 的 `endpointPath`（第 01 篇 :1125-1137 的 catalog hook）——同一份数据既供选择器又供合同闸。
- **下游**：catalog 行由 cli-catalog.ts 生成——订阅支撑模型只需 picker 元数据（头注释 :1-4），context window 分级 200k 默认/1M（:9-13）、max output 64k 默认/128k（:15-23）、图像 maxSidePx 2576 vs 1568（:36-44）。
- **用量面**：usage.ts 的快照被 server-methods/usage.ts 的网关方法消费（sessions.usage/cost 等）。

## 数据流

**凭据流**：keychain/配置 → cli-auth-seam 按路径选交互性 → resolveClaudeCliAuthInput 分型 → fd3 注入（env 只有编号）→ 子进程读 fd → cleanup 零填充。明文不进 env、不进 argv。

**模型发现流**：/v1/models 能力树 → 合同闸三轴比对 → 通过者进 discovered、失败者隐藏（anthropic/register.runtime.ts:180-184 的 discovered/unpublished 合并）→ normalize 链依次套 image input/max tokens/thinking level/context window/pricing（:900-932）。

**用量归因流**：快照请求 → 五级回退链选 token → admin 走 cost_report/messages 端点、OAuth 走订阅窗 → 计划标签格式化（如 Max (20x)）→ 按 provider 键控落快照（多账号错配是已知债，#102807）。

## 设计决策

1. **fd3 凭据传输**：密钥生命周期完全在内存 Buffer，环境变量只暴露描述符编号；HMAC 指纹让运行时能检测"传错了数据"。
2. **能力树对账代替 allowlist**：新模型上线无需改插件——只要 Anthropic 广告的能力与本地合同一致即可见；不一致自动隐藏（fail-closed），把"每个请求都 400 的选项"从产品面上消灭。
3. **交互性分级**：setup 可提示、runtime 必哑——keychain 弹窗出现在 agent 回合里是事故，出现在向导里是功能。
4. **定价时间双档**：促销价到期日硬编码为 UTC 月界，代码自己会在 2026-09-01 切换；操作员显式配置永远优先。
5. **订阅调度切面**（subscriptionAuthDispatch）：同一凭据、两条计费路径，插件层显式选择 plan 限额而非 metered 计费。
6. **已知债显式编号**：#102807 写在注释里而不是 issue 外的知识里——读代码的人第一手知道归因错配的边界。

## 新人提示

- 改 argv 时先查 `--disallowedTools` 列表（:207-208）——它是在防 agent 用 CLI 自带调度工具绕开封禁，删条目要过安全评审。
- 合同闸拒收新模型时不报错、只隐藏——调试"模型列表里少了 XX"先跑三轴比对，别急着查网络。
- Sonnet 5 定价切换点在 `Date.UTC(2026, 8, 1)`——JS 月份从 0 起，8 是九月；改这个常量的人最容易犯的错是以为它是八月。
- `readClaudeCliCredentialsForSetupNonInteractive` 的三态里 `unreadable` 与 `missing` 在向导里走不同分支（重输密码 vs 引导登录），别合并。
- 双账号（anthropic OAuth + Claude Code 登录）场景的用量显示错配是已知问题，别当新 bug 报——见 anthropic/usage.ts:259-266 注释与 #102807。
