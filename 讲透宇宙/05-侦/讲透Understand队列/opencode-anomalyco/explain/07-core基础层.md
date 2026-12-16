# 07 · core 基础层：flock 双实现、flag/global 骨架与 database 迁移树

> 承接组 1（01-06 讲了 fork 增量总览、LayerNode DAG、schema 事件内核、llm 协议层、protocol v2、SDK 双代）。本篇下钻 `packages/core` 的地基件：跨进程互斥、路径解析、开关旗标、SQLite 迁移引擎。它们没有业务语义，却是所有上层服务的依赖终点。

## 一、角色定位

`packages/core` 是整个 monorepo 的"标准库"：上游 sst 时代就存在，fork（anomalyco，commit 1ec6bdc8）在它上面做了 Effect 化手术。地基件分四块：

- **互斥**：`src/util/flock.ts`（358 行，Promise 版）与 `src/util/effect-flock.ts`（284 行，Effect 版）——同一套 mkdir 锁协议的两代实现；
- **环境**：`src/global.ts`（87 行，xdg 路径）+ `src/flag/flag.ts`（78 行，环境变量旗标）+ `src/effect/memo-map.ts`（3 行，Layer 缓存）；
- **存储**：`src/database/` 迁移树（38 个 TS 迁移）+ bun/node 双 SQLite 后端；
- **条件分发**：`packages/core/package.json` L25-41 的 `#sqlite`/`#pty`/`#fff` 三个 imports 枢纽（详见 12 篇）。

与上游对照（@031f82a）：`util/flock.ts` 逐字节相同；`util/effect-flock.ts` 有迁移痕迹——`AppFileSystem.Service` 换成 `FSUtil.Service`（effect-flock.ts:7、effect-flock.ts:101），`defaultLayer` 组合换成 `makeGlobalNode`（effect-flock.ts:283）。`database/` 整个目录、`fs-util.ts`、`flag/` 目录化都是 fork 新增；上游的 flag 还是一颗裸文件 `flag.ts`。

## 二、内部结构

### 2.1 flock：mkdir 当锁的完整协议

POSIX `mkdir` 的原子性（存在即 EEXIST）是唯一原语，其余全是用户态协议。Promise 版六大机制：

1. **原子获取**：`mkdir(lockDir, {mode: 0o700})`，EEXIST 即竞争失败（flock.ts:154-158）；
2. **陈旧级联判定**：heartbeat mtime → meta.json mtime → 目录 mtime 三级回落，任一超 `staleMs` 判死锁（flock.ts:127-146）；
3. **breaker 竞选**：陈旧锁的清理权要靠 `lockDir + ".breaker"` 的第二次 mkdir 竞选，拿到 breaker 者复查陈旧后 nuke 重建（flock.ts:164-203）；
4. **wx 独占写**：heartbeat 与 meta.json 用 `flag: "wx"` 写入，已存在即"锁被妥协"并自毁（flock.ts:213-221）；
5. **token 校验释放**：release 前读 meta.json 比对 token，不一致拒绝删除——防止删掉别人重新获取的锁（flock.ts:259-262）；
6. **指数退避重试**：1.7 倍增长 + 30% 抖动，默认 staleMs 60s / timeout 5min / base 100ms / max 2s（flock.ts:25-30、flock.ts:296-306、flock.ts:103-107）。

Effect 版把同一协议拆成八个具名构件：tagged 错误taxonomy（effect-flock.ts:17-37）、烤死的时序常量（effect-flock.ts:43-47，注释明言"no caller ever overrides"）、Schema 校验 meta（effect-flock.ts:59-69）、`atomicMkdir`（effect-flock.ts:117-125）、`exclusiveWrite`（effect-flock.ts:128-136）、`cleanStaleBreaker`（effect-flock.ts:138-142）、`isStale` 级联（effect-flock.ts:150-163）、`retrySchedule`（effect-flock.ts:49-53，exponential 1.7 + jittered + 5min 上限）。Promise 版 `setInterval`+`utimes` 续心跳（flock.ts:225-233）；Effect 版换 forkScoped 心跳 fiber，`Effect.acquireRelease` 保证 acquire 不可中断、release 必达（effect-flock.ts:259-266）。

### 2.2 global 与 flag：模块加载即生效的环境层

`global.ts` 顶层就干活：xdg 四路径 + tmp（global.ts:10-15），`Flock.setGlobal({state})` 注入锁根目录（global.ts:33），**七连 top-level await mkdir** 建出全部目录骨架（global.ts:35-43）。Service 暴露 9 条路径（global.ts:47-57），`make()` 允许 `Flag.OPENCODE_CONFIG_DIR` 覆盖 config（global.ts:64）。

`flag/flag.ts` 的关键是**求值时机**二分：多数旗标模块加载即定死（flag.ts:15-50），`OPENCODE_CONFIG_DIR`/`OPENCODE_PERMISSION` 等六个用 getter 延迟——注释点名"tests, the CLI, and external tooling set these env vars at runtime"（flag.ts:52-53）。win32 特例：`OPENCODE_DISABLE_FFF` 未设置时默认关（flag.ts:34），copy-on-select 同理（flag.ts:44）；`enabledByExperimental` 未设具体变量时回落总开关（flag.ts:11-13）。

`effect/memo-map.ts` 仅 3 行 `Layer.makeMemoMapUnsafe()`（memo-map.ts:3），与上游一致——全仓 ManagedRuntime 共享 Layer 缓存的锚点（08 篇会用到）。

### 2.3 database：38 迁移 + 三分支引擎

`src/database/migration/` 下 38 个 TS 迁移文件（`ls | wc -l` 实测 38），从 2026-01-27 的 `familiar_lady_ursula` 到 2026-06-22 的 `simplify_session_input`（migration.gen.ts:3-44 逐个动态 import）。引擎 `migration.ts` 的 `apply()` 是三分支（migration.ts:18-41）：

1. 库里已有 `session` 表 → 老库，走 `applyOnly` 增量追平（migration.ts:24）；
2. 有表但没 `session` → 异库，直接 `Effect.die`（migration.ts:25）；
3. 空库 → 引导基线：一次事务里 `schema.up` 建全量 + 建 migration 表 + 把 38 个 id 全部插入（migration.ts:26-38）——新装机不回放历史。

`applyOnly` 还负责从 Drizzle 旧日志 `__drizzle_migrations` 播种新 journal，防止 TS 迁移重放老 SQL（migration.ts:51-67）；每个迁移独立事务 + 记录 id（migration.ts:69-79）；整引擎用 `Semaphore.makeUnsafe(1)` 串行化（migration.ts:11）。

**"可重写"**指的（script/migration.ts，packages/core/script/migration.ts）：drizzle-kit 对比 `schema.json` 快照只生成一条迁移，渲染成 TS 落进 migration/（script/migration.ts:40-52），同时重新生成全量 `schema.gen.ts` 与 `migration.gen.ts` 注册表（script/migration.ts:55-58）；`--check` 模式供 CI 卡"漏生成"（script/migration.ts:23-26、64-77）。迁移树因此永远与 schema 单一来源同步。

### 2.4 SQLite 双后端

`database.ts` 通过 `import { layer as sqliteLayer } from "#sqlite"` 拿实现（database.ts:4），自身只做 PRAGMA 调优：WAL、`synchronous=NORMAL`、`busy_timeout=5000`、64MB cache、`foreign_keys=ON`、`wal_checkpoint(PASSIVE)`（database.ts:27-32），随后 `DatabaseMigration.apply`（database.ts:33）。库文件按安装通道分片：非 latest/beta/prod 通道用 `opencode-<channel>.db`（database.ts:43-55）。双后端：`sqlite.bun.ts`（183 行，`bun:sqlite` L1，WAL L164）与 `sqlite.node.ts`（`node:sqlite` L1，`setReadBigInts` L59，`enableForeignKeyConstraints:true` L155，WAL L159）。彩蛋：`src/effect/dfdf` 无扩展名残渣，内容是 worktree 备注"File to save in: ~/.local/share/opencode/worktree/012780/..."——开发会话落盘事故（组 1 已钉版）。

## 三、外部连接

- `Global.node` 是零依赖的根 LayerNode（global.ts:79），`EffectFlock.node` 依赖 `Global.node + FSUtil.node`（effect-flock.ts:283），`Database.node` 零依赖（database.ts:57）——三者构成 app-node DAG 的最底层（02 篇的图）。
- flock 消费方：storage 写入、installation 升级、models.dev 拉取等所有"单进程内也要串行"的场景；`Flock.effect` 用 `Effect.acquireRelease` 包装 Promise 版（flock.ts:348-357），是新旧两个世界的桥。
- `Flag` 被 global/config/database 等几乎所有模块读取；`memoMap` 被 `makeRuntime` 共享（08 篇）。

## 四、数据流（以一次锁竞争为例）

两进程同时 `Flock.effect("models-fetch")`：各自 `Hash.fast(key)` 得同一路径 `<state>/locks/<hash>.lock`（flock.ts:321、effect-flock.ts:257）→ 先者 mkdir 成功并 wx 写 heartbeat/meta → 后者 EEXIST，isStale 三级 mtime 均 fresh → NotAcquired → retrySchedule 从 100ms 退避 → 若持有者崩溃，60s 后 heartbeat 过期，竞争者经 `.breaker` mkdir 选出唯一清理者，double-check 后 nuke 重建自持；持有期间心跳 fiber 每 20s `utimes` 续命（effect-flock.ts:47）。

## 五、设计决策与批判

1. **mkdir 锁 vs flock(2)**：放弃内核 advisory lock 换跨平台 + NFS 友好 + 可观测（meta.json 带 token/pid/hostname 可审计，flock.ts:206-211），代价是陈旧判定、breaker 竞选、token 校验全要自证正确。双实现并存即债务：Promise 版供旧代码（flock.ts:342-346），Effect 版供新运行时，改协议要双写。
2. **三分支 apply 的工程诚实**：宁可 die 也不在陌生库跑迁移（migration.ts:25）；空库走基线快进而非 38 步回放，装机时间与历史长度解耦。
3. **flag 求值时机二分**是踩坑后的补救形态——新旗标加错一侧会让测试注入失效。
4. **Effect 版错误面收窄**：NotAcquired 永不外泄（effect-flock.ts:35），超时折叠为 LockTimeoutError，release 校验失败走 `Effect.die`——"锁被妥协"本就是进程级异常。

## 六、新人提示

- 改锁协议先读 effect-flock.ts:43-53 的常量注释——时序是烤死的，"no caller ever overrides"不是玩笑。
- 加迁移只能走 `bun script/migration.ts`（packages/core 下），手写 migration/ 文件会被 `--check` 卡住；snapshot `packages/core/schema.json` 是唯一真源。
- 排查"为什么我的 DB 不在 opencode.db"先看通道：`OPENCODE_DB` 环境变量 > 通道名分片（database.ts:43-55）。
- `dfdf` 别删也别提交改动——它是事故现场，也是 fork 考古的一枚指纹。
