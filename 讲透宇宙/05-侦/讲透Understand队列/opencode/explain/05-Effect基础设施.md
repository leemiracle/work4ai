# 05 Effect 基础设施：core 服务群、Context.Service 模式与 layer 组合

## 角色定位

`packages/core` 是无 UI 依赖的地基包：文件系统门面、全局路径、环境旗标、跨进程文件锁、事件 schema（session-event/session-message）都住在这里。它和 `packages/opencode` 的关系是"内核库 vs 应用"——core 不 import opencode 任何东西，被所有上层（server/TUI/run/桌面端）共享。技术底座是 Effect-TS：全仓用 `Effect.gen` 生成器风格写副作用，服务经 `Context.Service` 标签注入，依赖经 `Layer` 组装。这层决定了整个代码库的"语法"——读懂一个服务的三件套（Service 类 + layer + defaultLayer）就读懂了全仓 90% 的模块。

## 内部结构

**Context.Service 模式**。标准形态三行：`export class Service extends Context.Service<Service, Interface>()("@opencode/FileSystem")` 声明标签（filesystem.ts:41）；`Layer.effect(Service, Effect.gen(...))` 构造（filesystem.ts:45-191）；`defaultLayer = layer.pipe(Layer.provide(依赖))` 补依赖（filesystem.ts:193）。现场清点：`Context.Service<` 在 packages/*/src 共 **98 处声明、分布 94 个文件**——几乎每个领域模块一个服务。消费方式两种：Effect 内 `yield* XxxService`（如 processor.ts:90-103 连取 14 个）；命令式代码用 core 封装的 `serviceUse`（service-use.ts:40-66）——一个 Proxy 把服务方法懒包装成返回 `Effect<R | Identifier>` 的函数，方法缓存避免重复闭包，这是"Effect 服务在非 Effect 代码里可用"的桥梁。

**AppLayer 大组装**。`packages/opencode/src/effect/app-runtime.ts:62-116` 用 `Layer.mergeAll` 合并 **52 个 defaultLayer**（Npm/AppFileSystem/Bus/Auth/.../DataMigration），再 `Layer.provideMerge(InstanceLayer.layer)` 与 `Observability.layer`——项目实例上下文与可观测性作为公共依赖注入。运行时只建一次：`ManagedRuntime.make(AppLayer, { memoMap })`（app-runtime.ts:119），对外暴露 runSync/runPromise/runFork 等（app-runtime.ts:123-142）。`memoMap` 来自 core/effect/memo-map.ts——整个文件就一行实质代码 `Layer.makeMemoMapUnsafe()`（memo-map.ts:2），但它是全局层缓存的关键：**同一个 memoMap 传给所有 runtime，层只构造一次**。core/effect/runtime.ts:6-21 的 `makeRuntime` 是库级版本：懒建 ManagedRuntime、同样吃共享 memoMap——插件作者用它给自己的服务起独立运行时而不重复实例化宿主服务。

**filesystem 服务**（core/filesystem.ts，247 行）。Interface 在标准 `FileSystem.FileSystem` 之上扩了 14 个安全/便利方法（filesystem.ts:24-39）：existsSafe/readFileStringSafe（错误吞为 false/undefined）、isDir/isFile、readJson/writeJson、writeWithDirs（写失败自动建父目录再重写，filesystem.ts:100-118）、findUp/up/globUp 三种向上搜索（逐级父目录循环，filesystem.ts:127-171）。模块级纯函数区处理路径怪癖：normalizePath/windowsPath 处理 Win32 的 /mnt//cygdrive 盘符形态（filesystem.ts:200-236）、overlaps/contains 做路径包含判定（filesystem.ts:238-246）。

**global 与 flag**。core/global.ts 是少数带模块级副作用的文件：定义 XDG 四目录（data/cache/config/state，global.ts:10-14）后立即 `Flock.setGlobal({ state })`（global.ts:32）并 `await Promise.all` 建七个目录（global.ts:34-42）——import 即初始化，保证后续任何锁/日志路径存在。flag/flag.ts（74 行）是环境变量目录：`truthy` 只认 "true"/"1"（flag.ts:4-7），`enabledByExperimental` 实现"未显式设置时跟随总开关"（flag.ts:11-13），尾部 7 个 getter 特意延迟到访问时求值（flag.ts:51-73，注释言明：测试/CLI/外部工具会在运行期改这些 env，模块加载期快照会读到旧值）。

**flock 双实现**。util/flock.ts（358 行）是跨进程文件锁的 Promise 版：锁文件放 state/locks 下（flock.ts:21-23），默认 staleMs 60s/timeout 5min/指数退避 100ms-2s（flock.ts:24-29），心跳续期 + token 校验防误删他人锁。util/effect-flock.ts（283 行）是 Effect 移植：`STALE_MS/TIMEOUT_MS` 四参数"烤死"不可覆盖（effect-flock.ts:39-44 注释 "baked in — no caller ever overrides these"），重试调度 `Schedule.exponential(100, 1.7) | spaced(2000)` 加 jitter（effect-flock.ts:46-50），错误类型 LockTimeoutError/LockCompromisedError 走 Schema.TaggedErrorClass（effect-flock.ts:16-22）。

## 外部连接

core 被 opencode 主包与 server/run/TUI 全线依赖；session-event.ts/session-message-updater.ts（第 1 篇已述）也是 core 资产，SDK 类型与内核共享同一 schema 源。AppRuntime 的消费方现场清点 7 个文件（server 启动、run 模式等），凡是"从命令式世界进 Effect 世界"的边界都经它。Global.Path 决定数据库位置（storage/db.ts 的 getChannelPath 用 Global.Path.data，db.ts:31-36）与 storage JSON 目录（storage.ts:230）。memoMap 的另一消费者是 core/effect/runtime.ts 的插件运行时工厂——两个入口共享层缓存，避免服务双实例。

## 数据流

启动序：import core → global.ts 副作用建目录并设 Flock 全局 → app-runtime.ts 模块加载时构造 AppLayer（mergeAll 52 层，此时都是"描述"未执行）→ 首次 `AppRuntime.runPromise(effect)` 触发 ManagedRuntime 构造 → memoMap 保证每层只 build 一次 → effect 内 yield* 逐服务取用。文件锁数据流：调用方拿 key → EffectFlock hash 成锁文件名 → 建文件写 token → 拿不到则按 jittered 指数退避重试至 5min 超时 → Scope 释放时删文件；锁被检测到妥协（内容不符）抛 LockCompromisedError。

## 设计决策

1. **Context.Service 而非 class 单例**：98 个服务统一注入式生命周期，测试可 Layer.provide 假实现，桌面/CLI/server 复用同一组合根。
2. **memoMap 全局共享是性能契约**：多入口（AppRuntime + 插件 runtime）下防止昂贵服务（数据库、provider 目录）被构造两次——一行代码换全仓单例语义。
3. **global 的 import 即初始化**：目录副作用放模块加载期看似粗暴，但消灭了"忘记 init 导致锁/日志写失败"整类 bug，代价是 core 不可在无写权限环境 import。
4. **flock 参数烤死**：Effect 版明确拒绝配置化，注释直说没有调用方真会覆盖——防止锁参数漂移造成互不兼容的锁域。
5. **flag getter 延迟求值**：环境变量在测试里常事后设置，快照式导出会锁死旧值；这是被实际踩过的坑（注释自证）。

## 新人提示

写新服务的模板照抄 filesystem.ts：namespace 包 Interface + Service + layer + defaultLayer，别发明第四种写法。在命令式代码里调 Effect 服务用 `serviceUse`，别手动 runPromise（会绕过 memoMap 的运行时共享）。判断"该不该进 core"的试金石：需不需要被 server 和客户端同时用？是则 core。flock 别用 Promise 版——新代码一律 EffectFlock。读 app-runtime.ts 的 52 层清单是理解全仓依赖图的捷径，每个层名就是一个子系统。core 里禁止 import opencode 包（会成环）；改 global.ts 要意识到它是少数有副作用的模块，动目录结构需同步 Flock state 路径。
