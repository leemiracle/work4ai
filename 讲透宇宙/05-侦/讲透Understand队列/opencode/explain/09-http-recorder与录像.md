# 09 · http-recorder 与录像：cassette 机制的两代断代史

## 一、角色定位

`packages/http-recorder`（私有包 `@opencode-ai/http-recorder`，9 个源文件共 902 行）是仓库的**录制-回放测试基座**：把 Effect `HttpClient` 的真实 HTTP/WebSocket 流量录成版本库里的 JSON "磁带"（cassette），后续测试对着磁带逐帧重放。README 第一段给出动机（`packages/http-recorder/README.md:1-4`）：测试跑"真实请求形状"对"确定性、进版本库的磁带"——不做手写 mock，也不受上游漂移引出的 flake。它的存在解释了这个仓库 LLM 层测试的形态：`packages/llm` 的 11 个协议目录下躺着**整整 40 枚真实厂商磁带**（`packages/llm/test/fixtures/recordings/` 下 anthropic-messages 6、openai-compatible-chat 11、openai-responses 6、bedrock-converse 3、gemini 3、openai-chat 4、cloudflare 4、三个 *-cache 目录各 1，实测计数），加上 `packages/opencode/test/fixtures/recordings/session/` 的 3 枚（native-anthropic/native-openai-oauth/native-zen-tool-loop）与 http-recorder 自测的 2 枚，全仓共 45 个 cassette JSON。

## 二、内部结构

九个模块各司其职：`schema.ts` 定义磁带格式 `{ version: 1, metadata, interactions[] }`；`cassette.ts` 是文件系统服务（`Context.Service` 注册为 `@opencode-ai/http-recorder/Cassette`，39 行）；`matching.ts` 的 `defaultMatcher` 按 method+URL 匹配请求（36 行）；`redaction.ts` 负责脱敏；`recorder.ts` 管 auto 模式判定与回放游标；`effect.ts` 组装 `cassetteLayer`/`recordingLayer`；`websocket.ts` 把 WS 帧也纳入同一套录放。

三个防御性设计值得点名：

1. **密件拒绝写入**：`UnsafeCassetteError`（`cassette.ts:17-26`）——写磁带前先跑 `secretFindings` 扫描，命中即在写盘前失败并逐条列出路径与原因。扫描规则在 `redaction.ts`：头部黑名单含 `authorization`、`proxy-authorization`、`x-api-key`、`x-goog-api-key`、`api-key`、`api_key`（6-18 行），外加 `\bBearer\s+...{16,}` 正则（31 行）。
2. **CI 强制回放**：`recorder.ts:11-18` 的 `resolveAutoMode`——`isCI()`（6-9 行，排除 `"false"`/`"0"`）直接返回 `"replay"`，本地则"磁带存在→replay，缺失→record"。CI 里磁带缺失会响亮失败（`effect.ts:119` 的 transportError 文案明示 "Run locally to record it (CI=true forces replay)"），本地却安静补录——**同一缺陷在两端表现相反**，这是调试时的关键心智模型。
3. **磁带必须耗尽**：`recorder.ts:35-44` 的 finalizer——回放结束若 `used < interactions.length` 直接 `Effect.die("Unused recorded interactions")`，防止测试悄悄少发了请求还在旧磁带上通过。

## 三、外部连接与两代命名断代

磁带文件名由 `recorded-utils.ts:52-57` 的 `cassetteName` 决定：`options.cassette ?? \`${prefix}/${options.id ?? kebab(name)}\``。这里有**两代命名**：

- **旧代**：`prefix/kebab(测试标题)`——如 `anthropic-messages/streams-text`、`openai-chat/drives-a-tool-loop-end-to-end`。
- **新代**：`recorded-golden.ts:73-76` 给 golden 场景显式传 `id: \`${kebab(target.name)}-${input.id}\``，于是名字变成 `anthropic-messages/anthropic-opus-4-7-tool-loop`（目标名+场景 id）。

id 优先于标题（`cassetteName` 的 `??` 链），标题改名不影响新代磁带；但旧代磁带是按当年标题录的，标题或 id 方案一变，文件名就对不上。对当前源码做静态推导（解析 `packages/llm/test/provider/` 的所有 recorded 测试与 `describeRecordedGoldenScenarios` 目标表，按上述规则计算期望名，再与磁盘 40 枚求交）：**活跃（期望∩磁盘）10 枚、遗留（磁盘上无测试引用）30 枚、期望却缺失 9 枚**（含 `xai/xai-grok-4-3-tool-loop`、`bedrock-converse-cache/writes-then-reads-cachepoint-...` 等）。也就是说四分之三的 llm 磁带已是"考古层"——录制了历史真实流量，但没有任何现存测试会消费它们。

**cassetteExists 判负即跳过**是断代的直接后果：`recorded-runner.ts:73-75`——非 RECORD 模式下 `!input.cassetteExists(cassette)` 就 `test.skip(name, () => {})`。`packages/opencode/test/session/llm-native-recorded.test.ts:222` 同款：该文件声明 4 个场景（117/140/163/186 行），磁盘只有 3 枚，`session/native-openai-tool-loop` 缺失——这条测试**永远 skip**，CI 绿灯下藏着未兑现的录制承诺。要用 `RECORD=true` 补录还得先备齐对应厂商的 API key 环境变量（`recorded-runner.ts:68-71`，`missingEnv` 检查 `requires` 列表）。

## 四、数据流（磁带内容级）

一枚磁带内部长什么样？以 `openai-compatible-chat/deepseek-streams-text.json` 为例（python 解析实测）：`metadata` 带 `recordedAt: "2026-04-28T21:18:49.498Z"` 与 tags（`prefix:openai-compatible-chat`/`protocol:`/`provider:deepseek`）；第一个 interaction 的 request 打向 `https://api.deepseek.com/v1/chat/completions`，body 里 `model: "deepseek-chat"`；而 response SSE 首块里 `"model":"deepseek-v4-flash"`、`"system_fingerprint":"fp_058df29938_prod0820_fp8_kvcache_20260402"`——这枚 4 月 28 日录的磁带**封存了 DeepSeek 生产后端的实锤指纹**：deepseek-chat 别名背后是 v4-flash 模型，跑在 FP8 + KV-cache 的 2026-04-02 生产构建上。磁带不只是测试夹具，还是**厂商生产配置的琥珀标本**：请求头只留 content-type（脱敏黑名单生效的证据），SSE 逐 chunk 原样保留。openai-responses 系列磁带同理捕获了 gpt-5.5 的 reasoning continuation 行为，*-cache 目录三枚则专门对齐"第二次相同请求回报 cached token 计数"（文件名 `reports-cached-tokens-on-identical-second-call`）。

## 五、设计决策与批判

1. **record-first 的放行哲学**：本地默认 auto 会真打厂商 API 并落盘，意味着贡献者一次 `bun test` 就可能消耗真实配额并写入含真实流量的文件——redaction 黑名单是唯一防线，而它只认已知头名与 Bearer 形态，非标头（如 `x-custom-token`）漏网时密钥会进 git。
2. **跳过而非失败**的本地策略（runner 73-75 行）让"磁带缺失"在开发机上隐身——`native-openai-tool-loop` 这类缺口只有翻 CI 日志的 skip 列表才可见。批判地说，一个 `bun test` 后打印"skipped N cassettes"的汇总行会救很多排查时间。
3. **两代命名并存无迁移脚本**：30 枚遗留磁带既不被消费也不被清理，仓库体积与认知负担双输；真正稳妥的做法是给 golden 场景加 `cassette:` 显式覆盖（机制已支持，`recorded-utils.ts:57`）把旧磁带重新钉到新测试上。
4. WebSocket 录放（`websocket.ts`）复用同一磁带容器，`makeWebSocketExecutor`（72 行）对帧序严格断言（65-69 行逐帧 assertEqual）——openai-responses 的 websocket 传输目标（`golden.recorded.test.ts` 中 transport: "websocket" 的 target）靠它落地。

## 六、新人提示

- 跑 llm 测试前先看 skip 输出：大量 skip 是常态（缺 key 或磁带断代），不是你环境坏了。
- 补录一枚磁带：定位到对应 `provider/*.recorded.test.ts`，`RECORD=true ANTHROPIC_API_KEY=... bun test <file>`；录完 diff 磁带确认无密钥再提交。
- 判断某枚磁带是否还有人用：拿文件名（去 .json）在 `packages/llm/test` 里全文搜；搜不到就按本篇的命名规则反推它属于哪代，再查 golden 目标表（`provider/golden.recorded.test.ts` 72 行起）。
- 写新测试时**永远显式传 `cassette:` 或稳定 `id:`**，别让磁带名绑在易改的中文/英文标题上——这是两代断代教训的直接规避。
