# 07 · SDK 双代与生成代码：packages/sdk 的 v1/v2 并存史

## 一、角色定位

`packages/sdk` 是 opencode 对外暴露的 TypeScript 客户端契约层——它把 `packages/opencode` 里 Effect HttpApi 服务器定义的 113 个 HTTP 路由，编译成一份可发布到 npm 的 `@opencode-ai/sdk` 包（当前版本 1.15.12，见 `packages/sdk/js/package.json:4`）。仓库里三个包直接消费它：`packages/app`、`packages/opencode` 自身（自举场景）、`packages/ui`（均为 `workspace:*` 引用）。值得注意的是这个包的目录形态：真正的包体藏在 `packages/sdk/js/` 这个嵌套子目录里（`packages/sdk/` 根下只有 `openapi.json` 与 `js/`），也就是任务书所说的"嵌套 js/ 子目录形态"—— outsiders 看到 `packages/sdk` 时，包名实际由 `js/package.json` 决定。

这个包最特殊的资产是**同一份 OpenAPI 规格生成的两代代码**：`js/src/gen/`（v1，旧生成器风格）与 `js/src/v2/gen/`（v2，当前活跃代）。两代并存的原因是迁移渐进：v1 入口 `"."` 与 v2 入口 `"./v2"` 同时挂在 exports map 上（`packages/sdk/js/package.json:9-16` 共 7 个子路径），消费方按需选择。仓库内部新代码已全面转 v2——`src/acp/session.ts:4`、`src/acp/agent.ts:50`、`src/cli/cmd/run.ts:23`、`src/cli/cmd/acp.ts:9` 等全部 import 自 `@opencode-ai/sdk/v2`；v1 入口主要服务外部存量用户与 `src/plugin/index.ts:11` 这类老接线。

## 二、内部结构

**规格源头不是手写 YAML，而是运行时内省。** `packages/sdk/js/script/build.ts:14` 执行 `bun dev generate > openapi.json`（cwd 指向 `packages/opencode`），对应 `packages/opencode/src/cli/cmd/generate.ts:10` 的 `Server.openapi()`——直接从 Effect Server 的路由定义导出 OpenAPI 3.1.0 文档（`openapi.json:2`）。当前快照：**113 个路径、290 个 schema**（python json 解析实测），方法覆盖 get/post/put/delete/patch 五种。generate.ts:15-27 还会为每个 operation 注入 `x-codeSamples`——一段教用户 `client.operationId({...})` 的示例代码，直接长在规格文档里。

**两代生成代码的规模差异**（wc -l 实测）：

| 维度 | v1 (`src/gen/`) | v2 (`src/v2/gen/`) |
|---|---|---|
| sdk.gen.ts 行数 | 1197 | 5158 |
| types.gen.ts 行数 | 3907 | 8229 |
| class 声明总数 | 24 | 44 |
| 其中 export class | 1 | 42 |
| `export type` 数量 | 431 | 942 |

v1 的组织方式：`_HeyApiClient` 私有基类（`gen/sdk.gen.ts:223`）+ 21 个私有服务类（Global:245、Project:267、Pty:267 起……）+ 唯一导出的 `OpencodeClient`（`gen/sdk.gen.ts:1157`），服务以**公有字段急初始化**挂载（`gen/sdk.gen.ts:1184-1203` 一口气 `global = new Global(...)` 等 19 行）。

v2 则是**按 tag 一类、全部导出、懒加载 getter**：`HeyApiClient` 基类在 `v2/gen/sdk.gen.ts:307`，`HeyApiRegistry<T>` 注册表在 315 行，42 个服务类从 333 行的 `Auth` 排到 4638 行的 `Tui`，最终 `OpencodeClient`（5016 行）用 `get config(): Config2` 形式惰性实例化每个服务，并带静态 `__registry`（5017 行）支持多实例按 key 索引。

**hey-api 生成器的"真实源码命名"**是本篇最有趣的指纹：OpenAPI tag 有重名（如顶层 `config` 与分组 `config`、三个不同 scope 的 `session`），生成器不去语义化消歧，直接加数字后缀——于是 v2 源码里出现了 `Config2`（`v2/gen/sdk.gen.ts:633`）、`Auth2`（1959）、`Session2`（3043）、`Session3`（4250）、`Provider2`（4495），甚至还有一个字面量类名 `V2`（4552）。读生成代码时把这些名字当"重名 tag 的第 N 次出现"即可，不要试图从中读出业务含义。

## 三、外部连接

- **生成器**：`@hey-api/openapi-ts` 固定在 0.90.10（`packages/sdk/js/package.json:24`），通过 `createClient()` 编程式调用而非 CLI（`build.ts:16-38`），插件三件套 `@hey-api/typescript` + `@hey-api/sdk`（instance 名 `OpencodeClient`、`paramsStructure: "flat"`）+ `@hey-api/client-fetch`（默认 baseUrl `http://localhost:4096`，build.ts:36）。
- **构建后补丁**：`build.ts:43-49` 注释明说要修一个上游 codegen bug——`SseFn` 把端点的 `TError` 错填进 `ServerSentEventsResult` 的第二个泛型（AsyncGenerator 的 `TReturn` 槽），脚本在生成后直接改写 `src/v2/gen/client/types.gen.ts` 删掉该参数。这是"生成器有 bug 就在构建脚本里打运行时补丁"的务实做法，也意味着**升级 hey-api 版本前必须重验这个补丁**。
- **消费端差异**：v1 `client.ts` 的 `rewrite()` 只处理 `x-opencode-directory` 头重写（`client.ts:17-25`）；v2 增加了 `x-opencode-workspace` 双头重写（`v2/client.ts:23-26`），并在响应拦截器里对 `text/html` 内容抛错——"Request is not supported by this version of OpenCode Server"（`v2/client.ts:83-84`），这是对**客户端与服务器版本错配**的显式防御（老服务器路由不存在时回落到 HTML 页面）。
- **进程内回环**：`createOpencodeServer`（`server.ts:22-40`）用 cross-spawn 拉起 `opencode serve --hostname=127.0.0.1 --port=4096`，通过 `OPENCODE_CONFIG_CONTENT` 环境变量传配置（server.ts:38），并扫描 stdout 等 `opencode server listening on <url>` 行（server.ts:56-57）。`process.ts:3-4` 注释解释了为何复制 `stop()` 而不 import：SDK 不能反向依赖 `opencode` 包（会成环）。

## 四、数据流

SDK 请求的完整路径：用户调 `client.session.prompt(...)` → v2 服务类把参数交给 fetch client → `v2/client.ts:75-80` 请求拦截器把 `x-opencode-directory`/`x-opencode-workspace` 头改写进 URL query（仅 GET/HEAD，`v2/client.ts:18`）→ 真实 HTTP 到 4096 端口 → 错误路径走 `error-interceptor.ts:13-35` 的 `wrapClientError`：只在 `throwOnError: true` 时把 POJO 错误体包成带 `.cause`（body+status）的真 Error，保证 TUI/插件拿到可读的 `.message` 而非 `[object Object]`。事件流走 SSE（`gen/core/serverSentEvents.gen.ts`），v2 还有配套的 mock 数据工厂 `v2/data.ts`（32 行，`message.user()` 造带假 id 的 UserMessage）供测试使用。

## 五、设计决策与批判

1. **运行时内省生成规格 > 手写 OpenAPI**：规格永远与路由实现同源，不存在文档漂移；代价是生成动作依赖一个能启动的 Server（`generate.ts:1` import Server），跨包构建顺序被绑死。
2. **v1 冻结、只再生成 v2**：`build.ts` 全程只输出 `./src/v2/gen`（build.ts:19），v1 的 `src/gen` 事实上是**不再重新生成的存量资产**——改路由后 v1 类型会静默过期。读代码时若发现 v1 与 v2 类型不一致，以 v2 为准。
3. **数字后缀命名**是生成器的诚实，也是消费方的负担：`Session3` 这种名字在 IDE 里无法搜索出语义，重构 tag 名会让下游 `import { Session3 }` 破坏——这正是 monorepo 内部新代码只用 `OpencodeClient` 门面、不直接 import 服务类的现实原因。
4. prettier 收尾（`build.ts:61`）+ generate.ts:32-42 在源头就用 prettier 格式化 JSON，双保险保证**生成产物 byte-identical**，避免 CI 里出现纯格式 diff 噪声。

## 六、新人提示

- 想看"服务器到底暴露了什么"，直接读 `packages/sdk/openapi.json` 的 `paths` 键（113 个），比读路由源码快十倍。
- 判断某段代码用哪代 SDK：import 路径带 `/v2` 就是新代；v2 `OpencodeClient` 的服务都是 getter 惰性创建（`v2/gen/sdk.gen.ts:5024` 起），单测里 mock 单个服务不影响其他。
- 改了 `packages/opencode` 的路由后要重建 SDK：在 `packages/sdk/js` 下跑 `bun ./script/build.ts`，注意它会先跑 `bun dev generate`，所以 opencode 包必须可编译。
- `Config2`/`Session3` 不是版本号也不是业务概念，只是 hey-api 对重名 tag 的机械消歧——写代码时优先用 `client.config`、`client.session` 这类属性访问，绕开裸类名。
