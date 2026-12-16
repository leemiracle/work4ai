# 03 入站准入与 ingress 队列：门控图、证据总线与不丢消息

## 角色定位

一条渠道消息要变成 agent 回合，先过三道关卡，全在 `src/channels/`：**message-access** 做"要不要理这条消息"的裁决，**message** 的 ingress 系列做"理了之后绝不丢"的持久化。前者是门控图（decision.ts:4 "Evaluates route, sender, command, and mention gates into one admission decision"），后者是 SQLite 队列（ingress-queue.ts:544 "Creates a durable channel/account-scoped ingress queue backed by the OpenClaw state database"）。中间的**审计证据总线**（admission-evidence.ts，745 行）把"谁被谁放进来"变成 DecisionReceiptV1 收据。

起点是分类：`classifyChannelInboundEvent`（src/channels/inbound-event/classification.ts:26）判 `user_request` 还是被动 `room_event`；原生命令、提及、控制命令、中止即使未被提及也算显式意图（:36-40）。

## 内部结构

**裁决门控图**（decision.ts，358 行）——`decideChannelIngress`（:283-358）按序评估五类门，每门产出 `AccessGraphGate` 进 graph：

1. **路由门先行**（:41-53）：注释 "Route gates run first because a matched route can block dispatch before sender, command, or mention policy needs to evaluate"（:42-44）；`routeSenderEmptyGate`（:55-80）把 deny-when-empty 且无条目的路由升级为显式阻断。
2. **前置激活门**（:299-317）：`order === "before-sender"` 时提及门先于发送者门——注释 "unmentioned room chatter can short-circuit without exposing sender allowlist diagnostics"（:297-298）。
3. **发送者门**（:319-325）：direct/group 两形态；DM 配对缺失产出 `pairing-required` 而非 drop（:327-331）。
4. **命令门**（:82-126）：owner/group 双授权表过 `applyMutableIdentifierPolicy` 再合并（:98-101），未授权控制命令则 `block-command`（:110-117）。
5. **事件门 + 激活门**（:139-181、:229-281）：eventGate 四种 authMode——command 模式继承命令门结果（:161-168）、origin-subject 校验回调主体（:169-176）；激活门管提及策略。

终态四值 admission：`drop`/`pairing-required`/`observe`/`dispatch`（:294/:331/:352-357）。

**状态装配**（message-access/runtime.ts）：`resolveChannelMessageIngress`（:553）是唯一入口——归一化三路 allowFrom（:561-570）、解析访问组成员事实（:576-590）、算 effective 列表（:591-613）、组装 state（:614-641）后 :643 调 `decideChannelIngress`，投影四路 access 视图（:645-657）并登记审计（:658 起）。

**ingress 队列**（message/ingress-queue.ts，1465 行）：注释 "Durable FIFO-ish ingress queue with claims, duplicate detection, and retention pruning"（:175），操作集 enqueue/claimNext/claim/complete/release/fail/resubmit/recoverStaleClaims/prune（:176-247）。enqueue 结果五态区分 accepted 与四类 duplicate（:144-172）；`queueNameForParts` 用 JSON 元组编码队列名防分隔符歧义（:538-541）；工厂 `createChannelIngressQueue`（:545）。claim 不变量（:332-335）：一次 UPDATE 写 token/owner/claimed_at 三列，complete/release/refresh 全按 claim_token 匹配；缺列 claimed 行直接拒绝。

**drain 与 monitor**：`createChannelIngressDrain`（ingress-drain.ts:109）头注释列职责 "claim recovery, per-lane serialization, adoption-time complete, retry / dead-letter disposition, pre-adoption stall watchdog, and optional supersede"（:4-5）。停滞看门狗默认 5 分钟（:46），超时死信标 handler-timeout（:389-396）；墓碑重试上限 8 次，"wedged ownership beats silent double-dispatch"（:48-49）。`createChannelIngressMonitor`（ingress-monitor.ts:186）再包一层 "admission, pump, retention, and shutdown lifecycle"（:1），含 admission claim 串行锁（:216-218）。

## 外部连接

- **上游**：渠道适配器收原始事件 → 分类（classification.ts:26）→ `resolveChannelMessageIngress`；drain 消费的队列由 monitor queueFactory 构造（ingress-monitor.ts:200-202，支持延迟建队列）。
- **下游**：dispatch 出的 claim 交给 chat.send 主链（第 04 篇）；drain 的 `dispatchClaimedEvent` 把生命周期绑进 reply options（ingress-drain.ts:43-45）。
- **审计面**：`recordChannelAdmissionDecision`（admission-evidence.ts:679）的 `DecisionReceiptV1` 直连 packages/gateway-protocol schema（import 自 :1）；decision sink 由网关注入（:118）。
- **跨进程**：drain 用 `ingress-claim-owner.ts` 活实例注册表判断 claim 是否属其他活进程（ingress-drain.ts:14-20 import），`INGRESS_CLAIM_LEASE_MS` 定义租约。

## 数据流

**裁决流**：原始事件 → 分类 user_request/room_event → runtime 装配 state → 五门顺序评估 → 单一 admission → 四路 access 投影 → `recordChannelIngressResolution` 落审计锚点（`participantOutcomeAffecting` 只在命中具体条目而非通配符时 true，runtime.ts:683-690）。

**队列流（claim-drain 全链）**：`enqueue` 幂等入队（onConflict doNothing，:589-590）→ `claimNext`（:740）先回收 stale claim（:742-744）、处理候选竞态（:784-785）→ 扫 pending 跳过 blocked lane → 损坏行墓碑化（:838-856，上限 100 次 :525）→ 原子 UPDATE 写 claim_token（randomUUID）+ owner + claimed_at 且条件 `status = "pending"`（:851-870），affectedRows 为 0 即被抢。`tombstoneCorruptRow`（:421-460）分两类：corrupt_payload 抹掉 payload_json（:431-434）；corrupt_claim 保留 payload 可重投（:435-443）。

**证据流**：mint 只在 collectionEnabled 时铸造（:129-134）；参与者引用 JSON 元组封装且 ≤4096 字符（:161-177）；`consumeChannelAdmissionEvidence`（:633）聚合判定——全员同 participant 且 decision 全 enforced 才 "enforced"，否则降级 attribution-only/unknown（:654-677）。

## 设计决策

1. **单图单裁决**：五个门不是五次 if，而是产出带 reasonCode/match 的 gate 数组（`decisiveDecision` :26-39 记录 decisiveGateId）——审计可回放"哪个门拒的"。
2. **提及门前置是隐私决策**：before-sender 顺序让未提及群聊最短路跳过，不暴露 allowlist 诊断（decision.ts:297-298）。
3. **claim 三列原子性**：token/owner/claimed_at 一次 UPDATE + 条件更新 + affectedRows 判定（:851-870），无竞态窗口；缺列拒绝而非造哨兵（:332-335）防"永远无法释放的 claim"。
4. **墓碑而非静默丢弃**：损坏载荷写成 failed 行带 reason（:421-460），可检视可 resubmit——"不丢消息"对坏消息也成立。
5. **收据自报缺口**：`recordChannelAdmissionDecision` 按 coverageState 填 missingEvidence（:690-697），非 enforced 附 remediation "Treat this receipt as diagnostic provenance"（:739-744）——收据诚实声明效力边界。
6. **lane 序列化可协商**：`deferredLaneOccupancy`（ingress-drain.ts:96-99）让 dispatch 转交所有权后 claim 可 hold 或 release lane——吞吐与顺序的显式权衡。

## 新人提示

- 读裁决问题先看返回的 `graph.gates` 数组：每门都有 id/phase/effect/reasonCode，比打断点快。
- `pairing-required` 与 `drop` 是不同通道（decision.ts:327-331）：前者触发设备配对，后者纯拒绝。
- ingress-queue.ts 别顺序读：先看 :176-247 类型面（操作集语义全在注释），再按需跳 claimNext/complete/tombstone。
- 双实例排障查 `ingress-claim-owner`：claim 归属按 ownerId+活实例表判活，不是超时一律回收。
- 证据总线默认关（mint 仅 collectionEnabled 时铸造）——测试里没 evidence 先查开关。
- 队列名/participant 全用 JSON 元组编码（:538-541、admission-evidence.ts:165-169）因 id 含分隔符；拼字符串做 key 是反模式。
