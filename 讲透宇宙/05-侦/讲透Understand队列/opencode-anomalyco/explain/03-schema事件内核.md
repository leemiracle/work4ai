# 03 · schema 包：领域事件内核与 28 域清单

> 主角：packages/schema/（71 个 ts 文件，find 现场计数；上游无此包）。行号锚均经 cat -n/grep -n 现场核实。

## 一、角色定位：跨包契约的独立王国

上游把领域类型长在 packages/opencode 内部；fork 把它们抽成独立包 @opencode-ai/schema——**事件的形状、ID 的生成规则、域的清单**都收敛在这里，core/server/protocol/SDK 全部 import 它。这个包没有运行时副作用（不连数据库不起服务），却握着整个 V2 世界的"词汇表权"：一个字段叫什么、一个事件是否可持久化（durable）、版本如何演进，都在此定夺。

包的入口 index.ts:1-27 转出 27 个具名域（Agent/Command/Connection/.../Workspace，逐行可数），:28 再 `export * from "./schema"` 兜底通用件（RelativePath/AbsolutePath 品牌类型、optional 装饰器等，schema.ts:6-10/:12-18）。一句话定位：**schema 是 V2 重构的"合同范本室"——先立契约，再分头施工。**

## 二、内部结构：事件四 API 与 ID 引擎

**event.ts（126 行）是心脏**，对外暴露四个正交 API：
1. **define**（:42-70）：定义单个事件。输入 `{ type, durable?, schema }`——durable 是关键分野（:47-50）：带 `{ version, aggregate }` 的事件可持久化（进 SQLite、有聚合 ID 与序号），不带的只是进程内通知。产出的 Schema.Struct（:54-61）统一形状：`{ id, metadata?, type, durable?, location?, data }`——Payload 类型见 :29-40，durable 载荷含 `aggregateID/seq/version` 三元组（:33-37）。
2. **inventory**（:72-74）：把若干 Definition 冻结成清单（Object.freeze），纯粹的清单构造器。
3. **latest**（:76-92）：对清单按 type 去重——同 type 多版本时**取 version 大者**（:84-85），同 type 同版本出现两个不同定义则 throw（:88）。这是事件版本演进的仲裁器：消费者永远拿到每 type 的最新形状。
4. **durable**（:98-108）：抽出清单中可持久化子集，键为 `${type}.${version}`（versionedType，:94-96），重复键 throw（:103）——持久化事件的新旧版本**同时保留**、按键寻址，与 latest 的"只留最新"形成对照。

**identifier.ts（30 行）是 ID 引擎**，ULID 风格：26 字符定长（:1）、62 进制字母表（:2）、模块级 `lastTimestamp/counter` 单调状态（:3-4）。create()（:14-29）每次调用 counter++，同毫秒重置（:15-18）；数值编码为 `timestamp * 0x1000n + counter`（:21）——时间戳占高位、计数器占低 12 bit；descending 变体**按位取反**（:22 `~current`）；再取高 48 bit 编成 12 字符 hex 前缀（:23-27），尾 14 字符随机（:28-29）。

**descending 的意义：字典序即时间序**。取反后"越新越小"——新建的 ID 在字符串比较里排在旧 ID 前面。SessionID 直接吃这个性质：session-id.ts:8 `"ses_" + descending()`，于是 SQLite `ORDER BY id` 升序天然等于"最新在前"，游标分页（protocol/groups/session.ts:100-104 的 SessionsQueryCursor）不用额外时间戳列。对照：evt_ 事件 ID 用 ascending（event.ts:11），因为事件表按写入序遍历。core/src/id/id.ts:3-14 另有一张十个前缀的表（job/evt/ses/msg/per/que/prt/pty/tool/wrk）复用同一引擎；:39-44 的 timestamp() 反解函数注释明言"Does not work with descending IDs"——取反 ID 不可逆，两个方向的选择是显式的。

## 三、外部连接：28 域清单与双端消费

**event-manifest.ts（84 行）是域清单枢纽**。Definitions（:63-82）聚合 **28 个域**的事件——SessionV1/SessionEvent/ModelsDev/Integration/Catalog/FileSystem/Reference/Permission/Plugin/ProjectDirectories/FileSystemWatcher/Pty/Question/SessionTodo/InstallationEvent/LspEvent/PermissionV1/TuiEvent/McpEvent/LegacyEvent/Project/SessionStatusEvent/QuestionV1/SessionCompactionEvent/VcsEvent/WorkspaceEvent/WorktreeEvent/ServerEvent（逐行数 28）。**勘误**：onboarding 旧口径"29 域"多数了一个——import 30 项里 Durable 与 Event 是工具件非域。清单分层装配：core（:37）= SessionV1 durable 子集+SessionEvent；foundation（:39-44）；feature（:46-55）= 八个功能域；ServerDefinitions（:57-61）= 服务面子集；Definitions（:63-82）= 全量。:83 `Latest = Event.latest(Definitions)` 产出权威注册表；:84 转出 Durable。durable-event-manifest.ts:12-15 的 Durable 只含 SessionV1+SessionEvent 两域——**会话事件是唯一持久化域**。

**双端消费**：core/src/event.ts:12 `import { Durable } from "@opencode-ai/schema/durable-event-manifest"`——:51 用 `Durable.get(event.type)` 校验未知类型即抛 InvalidDurableEventError（:42-43），:205 起 commitDurableEvent 走 SQLite 提交，PubSub+持久双通道（全文件 638 行）。HTTP 端 packages/opencode/src/server/routes/instance/httpapi/api.ts:35-46 用 `EventManifest.Latest.values()` 动态生成 SSE 的 EventSchema Union（每个 definition 一个 tagged struct），:49 把 definitions 注入 makeApi——**协议包的 event 组从 manifest 生成端点形状**，契约单一来源的活样本。

session-event.ts（521 行）本身值得一看：:54-387 约 25 个 Event.define（AgentSwitched/ModelSwitched/Moved/Prompted/...），:448 DurableDefinitions 子清单，:514-517 Durable Union。session-v1.ts 与 legacy-event.ts 各只有 1 行 `export * from "./v1/session"`——双轨 shim 的极致形态。

## 四、数据流：一条 durable 事件的旅程

```
域文件 define({type, durable:{version,aggregate}, schema})   event.ts:42
   │ （如 session-event.ts:87 Prompted）
   ▼
event-manifest 聚合 → Definitions(28 域) → Latest / Durable    :63/:83
   │                                                          durable-event-manifest.ts:12
   ▼
core/event.ts 总线
   ├─ publish: Durable.get(type) 校验 → commitDurableEvent     :51/:205
   │    （SQLite 落库，带 aggregateID/seq/version 载荷）
   └─ 订阅: 进程内 PubSub 即时分发
   ▼
httpapi SSE: EventSchema(Latest 生成) → /api/session/:id/events
   （api.ts:35-46 动态 Union；session.ts 组 events 端点）
```

要义：**durable 事件同时是状态变更记录与通知**——同一 define 声明，落库时按 `${type}.${version}` 寻址（可回放历史版本），广播时按 latest 形状（消费者只见最新）。

## 五、设计决策

1. **契约独立成包换编译隔离**。server/SDK/TUI 改动不触发 core 重编，71 文件的小包成为全仓最稳的依赖底座——代价是每次加事件要动 manifest 清单（容易漏：新增域必须进 event-manifest.ts:63-82 才被 SSE/校验看见）。
2. **durable 是显式标注而非全局开关**。每事件自带 `{version, aggregate}` 才可持久化，使"通知型"（TuiEvent 等）零持久化成本；Durable 清单只含会话域，持久化面积被刻意压小。
3. **latest vs durable 两种版本观并存**：内存订阅者要最新（latest 取大），持久层要全史（durable 键含版本、新旧共存）——一套 Definition 同时服务两种语义，避免了"通知 schema"与"存储 schema"两份定义漂移。
4. **ID 方向性按消费场景选择**：descending 服务"列表最新在前"（session 列表），ascending 服务"正序回放"（事件流/时间戳反解 id.ts:39-44）。把排序需求编码进 ID 本身，省掉二级索引。
5. **28 域的 ServerDefinitions 子集**（:57-61）预告了"服务面/全量面"分离——server 只需 foundation+feature，TUI/MCP 等域不进服务清单，减少 SSE 面积。

## 六、新人提示

- **读码顺序**：schema.ts（通用件）→ event.ts（四 API）→ identifier.ts（ID 引擎）→ event-manifest.ts（清单）→ core/event.ts（消费）。
- **加新事件的三步**：域文件里 Event.define（带 durable 决定是否持久化）→ 域的 Definitions 清单加项 → event-manifest.ts 聚合处展开。漏第三步事件"存在但不可见"。
- **报"Duplicate latest event definition"**（event.ts:88）：同 type 同版本定义了两份——通常是把 define 复制后忘改 type，或两域撞名。
- **排序 bug 先查 ID 方向**：列表顺序不对时确认该实体用的是 descending（session-id.ts:8）还是 ascending 生成；core/src/id/id.ts:20-22 的工厂两方向都有，别拿错。
- **别在 schema 包写逻辑**：这里只有形状与纯函数；行为去 core（事件总线）/protocol（端点）。看到 import 链里 schema → core 反向引用即是违规。
- 下一篇（04-llm）看 fork 如何把"自研"哲学从契约层推进到协议层——替代 Vercel AI SDK 的六协议栈。
