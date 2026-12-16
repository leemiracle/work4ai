# 06 server-methods 方法面：表驱动目录与三路汇合注册表

## 角色定位

网关的全部能力以 JSON-RPC 风格方法暴露，`src/gateway/methods/` + `src/gateway/server-methods.ts` 构成这套方法面。头注释定义核心资产："Core gateway method descriptors keep handler names, auth scopes, startup availability, and write policy in one table"（src/gateway/methods/core-descriptors.ts:1）——**一张 361 行的方法策略表**（`CORE_GATEWAY_METHOD_SPECS`，:74 起，全文件 764 行）+ 一个**三路汇合注册表**（core + plugin + extra）+ 一个**懒加载分派面**（90 个 family 动态 import）。统一入口 `handleGatewayRequest`（src/gateway/server-methods.ts:581）"Authorizes and dispatches one gateway JSON-RPC-style request"（:580）。

## 内部结构

**策略表**（core-descriptors.ts）：每行五元组 `[name, family, scope, since, policy?]`（:29-35）。scope 取 operator.read/write/admin/approvals 等档位；policy 可携带 `controlPlaneWrite`（写节流）、`startup`（sidecar 就绪前不可用）、`advertise: false`（隐藏）。表内注释反复强调**追加原则**——"Store CRUD ... appends for stable indices"（:560）、"device scope upgrades are additive so every older advertised index stays stable"（:577）：方法目录是给客户端枚举的稳定索引，只增不改序。派生查询函数：`listCoreAdvertisedGatewayMethodNames`（:669）、`listCoreGatewayHandlerMethodNames`（按 family 分组，:686）、`isCoreNodeGatewayMethod`/`isDynamicOperatorGatewayMethod`（:717/:722）。

**注册表**（methods/registry.ts，144 行）：`createGatewayMethodRegistry`（:58）做三件事——normalizeDescriptor 归一（:27-55，插件方法名过命名空间 scope 策略，:32-33 注释 "plugins cannot weaken protected core-looking method names by declaring a permissive scope"）；**重名即 throw**（:67-69，:65-66 注释 "Duplicate method names would make authorization and handler dispatch disagree about the owner/scope"）；暴露 getHandler/getScope/isControlPlaneWrite 等策略查询（:74-84）。

**三路汇合**（server-methods.ts `createRequestGatewayMethodRegistry`，:336）：① core——`coreGatewayHandlers` 由 90 个 family 懒加载器组装（`CORE_GATEWAY_HANDLER_MODULES` :67 起，每条目 `() => import("./server-methods/xxx.js").then(...)`；经 `createLazyCoreHandlers` :327-331 惰性化），再过 `createCoreGatewayMethodDescriptors`（core-descriptors.ts:732）**强制对表**——有 handler 无表行直接 throw "gateway method handler is missing a descriptor"（:758-760）；② plugin——`createPluginGatewayMethodDescriptors`（registry.ts:129）兼容旧版 handler-only 形态（回落 ADMIN_SCOPE，:137-143）；③ extra——测试/本地 harness 覆盖，规则 "Tests and local harnesses can override classified core methods, but plugin-provided methods win"（:346-347 注释）。

**分派**（handleGatewayRequest :581-633）：注册表优先调用方附着快照，"When the attached snapshot does not own the method, rebuild from the process-root registry so late methods remain reachable (#94127)"（:585-588 注释）；`authorizeGatewayRequestPreDispatch`（:593）做角色/scope/profile 鉴权（authorizeGatewayMethod :250 起——node 角色 :268 放行、ADMIN_SCOPE :271 放行、否则按注册表 scope 或方法名授权 :278-284）；handler 缺失报 `unknown method`（:605-611）；最终包进 `runWithGatewayRequestEnvelope`（:626，含 stale-install 分类 :560-566）。

**巨型 handlers 分派表模式**：方法面之下还有一层"一个工厂装一个子系统"的巨型文件——`createAgentEventHandler`（server-chat.ts:440 起，文件 1809 行）、`createChannelManager`（server-channels.ts:286，1437 行）、`buildGatewayCronService`（server-cron.ts:352，1482 行）、`handleNodeEvent`（server-node-events.ts:593，1321 行）。后者是典型：单个 `switch (evt.event)`（:633）9 个 case 分派节点事件——`voice.transcript`（:634）、`agent.request`（:707）等，依赖全参数注入（:606-631）保持可测试。

## 外部连接

- **上游**：ws-connection 认证后 `attachGatewayWsMessageHandler` 分发到本面（经两行垫片懒加载，见第 01 篇）。
- **插件生态**：`getActivePluginHttpRouteRegistry`（:342）取活插件注册表——插件方法与核心方法同一套 scope/profile 语义。
- **消费方**：`server-core-runtime.ts` 启动装配；UI/TUI 与配对节点客户端按 `listCoreAdvertisedGatewayMethodNames` 枚举能力。
- **横切**：SUSPEND_CONTROL_METHODS 三方法挂起期白名单（:290-294）；`authorizeAuthenticatedProfileForMethod`（:300 起）对 profile 依赖方法强制身份同步。

## 数据流

**注册流**：策略表常量 → 90 family 懒加载器组装 coreGatewayHandlers →（请求时）createRequestGatewayMethodRegistry 三路合并 → 重名检查 throw → 只读注册表视图。

**请求流**：WS 帧 → handleGatewayRequest → 选注册表（附着快照优先）→ 预分派鉴权（角色 → admin 旁路 → scope 授权）→ profile 鉴权 → getHandler（懒加载首次触发真实 import）→ handler 收到 `{req, params, client, respond, context, signal}` 信封（:614-625）→ respond 回帧。

**表驱动的元数据流**：方法行的 policy 字段决定运行时行为——`startup: true` 行进 `STARTUP_UNAVAILABLE_GATEWAY_METHODS`（core-descriptors.ts:664）在 sidecar 未就绪时返回可重试 unavailable；`controlPlaneWrite` 行被 isControlPlaneWrite 查询（registry.ts:82）供写节流；profile 依赖分类 `isCoreGatewayMethodProfileDependent`（:64-70，显式集合 + 16 前缀）决定 requiresAuthenticatedProfile（registry.ts:48，core 默认 independent、插件默认 required）。

## 设计决策

1. **策略与实现分离**：handler 在 server-methods/ 各 family 文件，策略集中一张表——加方法两处同步，`createCoreGatewayMethodDescriptors` 的 throw（:758-760）把"忘写表"从运行时漏洞变成启动错误。
2. **追加式目录稳定性**：客户端按索引枚举方法，表只增不改序（:560/:577 两处 append 注释）——兼容性约束直接写进表格式。
3. **重名 fail-fast**：注册表构造期 throw（registry.ts:67-69）而非后者覆盖——鉴权与分发对 owner/scope 的分歧在暴露视图前被拦截。
4. **插件 scope 归一**：插件方法名过命名空间策略（registry.ts:37-38），防宽松 scope 冒充受保护核心名——安全边界在注册层而非调用层。
5. **懒加载保启动**：90 个 family 全部 `() => import(...)`（server-methods.ts:67 起）——启动只加载策略表，handler 首次调用才进模块图；配合 --version 快速路径（第 01 篇）是启动性能双保险。
6. **巨型工厂不拆但注入化**：server-chat/channels/cron/node-events 四巨头保持单工厂，但依赖全参数注入（server-node-events.ts:606-631）——测试可全量 mock。

## 新人提示

- 加新方法三步：core-descriptors.ts 表尾追加一行（带 since）→ family 文件加 handler → 新 family 还要在 CORE_GATEWAY_HANDLER_MODULES 注册 loader。漏第一步启动时 throw。
- 查"某方法要什么权限"直接 grep 策略表而非读 handler——scope 就在表行第三列。
- 排查 "unknown method" 先分辨核心/插件：核心查表，插件查 `getActivePluginHttpRouteRegistry`；附着快照不拥有该方法时回落进程根注册表重建（:585-592）。
- 巨型文件读法：先 grep `case "` 或方法名定位再进分支——server-node-events.ts 的 switch 只有 9 个 case 但每个数百行。
- 测试覆盖核心方法用 extraHandlers 即可，但插件方法覆盖不了——插件优先级更高（:346-351）。
- 任务书里 "core-descriptors.ts 365 行" 是旧口径：现为 764 行、表内 361 方法行——以 commit f6126752 源码为准。
