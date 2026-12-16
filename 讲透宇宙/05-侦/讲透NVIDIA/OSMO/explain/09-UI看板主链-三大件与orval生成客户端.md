# 09 UI 看板主链：event-viewer/log-viewer/data-table 三大件与 orval 生成客户端

## 角色定位

`src/ui/` 是 OSMO 的 Next.js 看板（App Router + React 19 + TanStack Query + zustand），让用户在浏览器里看 workflow、任务、K8s 事件、日志与资源池。它的"主链"由三层构成：**API 层全部代码生成**（orval 从 openapi.json 产出 12976 行的 `src/lib/api/generated.ts` 与 12797 行 MSW mock，`wc -l` 实证），**通用展示件三大件**（`src/components/` 下的 event-viewer/log-viewer/data-table），**feature 层组装**（`src/features/` 里 occupancy、pools、log-viewer 等页面把三大件拼成业务视图）。三大件都是"数据无关"的组件：data-table 不知道行是什么，event-viewer 不知道事件从哪来，log-viewer 不知道日志属于谁——业务语义全部由 feature 层经 props 与 adapter 注入。

## 内部结构

**API 生成链**：`orval.config.ts` 定义两个输出——主配置把 openapi.json 生成为 react-query 客户端（`orval.config.ts:27-29` 的 target/client/mode: single），并经 mutator 把所有请求劫持到自写的 `customFetch`（`orval.config.ts:31-33` 指向 `fetcher.ts`，实现于 `fetcher.ts:64`）；第二配置 `osmo-mocks` 用 MSW 生成类型安全 mock 数据（`orval.config.ts:49-59`），连 hostname 字段都按 `/.*hostname.*/` 正则定制成 `node-xxxxx.cluster.local` 形态（`orval.config.ts:65`）。`customFetch` 承担会话语义：生产环境 Envoy 校验 session cookie 并注入 Authorization 头，401 时页面重载触发 OAuth2 Proxy → IDP 重登（`fetcher.ts` 文件头注释）。adapter 目录（`src/lib/api/adapter/`）是手写的"生成代码 → 组件可用形状"翻译层：events/、log-adapter/、各 `*-shim.ts`（occupancy/pools/resources/workflows）。

**event-viewer**（K8s 事件流视图，8 文件 1756 行中占大头）：`event-viewer-container.tsx`（334 行）是编排者——`useEventStream` 拉事件（`event-viewer-container.tsx:97`），`groupEventsByTask` 按任务分组（`:23` 导入），`useTick` 每秒刷新活任务时长（`:100`）。它有双 scope 设计：`workflow` scope 带搜索栏与折叠控制、`task` scope 恒展开无控件（`:48-49` 的注释契约）。最精巧的是**双源时序校正**：K8s 事件比 Postgres 状态更新更快，组件接受 `taskStatuses`/`taskTimings` 两个 Map（key 为 `任务名:retryId`，`:62-72`），用 Postgres 的 `processing_start_time→end_time` 覆盖 K8s 事件推算的时长（`:102-113`），活任务则随时钟滴答。

**log-viewer**（日志查看器，四层目录 components/hooks/lib/store）：状态进 zustand store（`log-viewer-store.ts:78` 的 `create()(devtools(immer(...)))` 三明治，`:30-32` 导入），流式数据经 `use-incremental-flatten.ts` 增量摊平成可判别的 `VirtualItem` 联合类型——date 分隔条或日志条目（`:28`），`resetCount` 字段只在全量替换（过滤/重置）时递增、流式追加不动，专门用来失效虚拟化器的测量缓存。timeline 子目录有 10 个组件（axis/histogram/selection-overlay/window 等）做时间轴直方图与选区。

**data-table**（通用表格，15 文件）：核心 `data-table.tsx`（645 行）`memo` 包裹的 `DataTableInner`（`:118` 定义、`:645` 导出），支持 section 分组、列排序/重排/缩放/可见性（hooks 目录四件套）。虚拟化在 `use-virtualized-table.ts:131` 用 `@tanstack/react-virtual` 的 `useVirtualizer`；渲染层 `virtual-table-body.tsx` 用 `measureElement` 动态测行高，甚至处理了"虚拟化器在两次点击之间重挂载行导致双击丢失"的边角（`virtual-table-body.tsx:79` 与 `:197` 的 fallback 注释）。

## 外部连接

向下：三大数据通道。事件流走 SSE 式 fetch 流——`use-event-stream.ts` 用 `fetch()` + `response.body.getReader()` 渐进读取（`:186`、`:215`），断流指数退避重连（最多 MAX_AUTO_RETRIES，`:87` 注释），重连期间已收事件保持可见，`restart` 可手动复位计数（`:64`）。常规 REST 走 react-query 生成 hooks；`useInvalidate: true`（`orval.config.ts:43`）让变更后自动失效缓存。日志流量走"零拷贝代理"直通后端。向上：三大件被 feature 层消费——occupancy/pools 的 `*-data-table.tsx`、workflow/task 详情页的 event-viewer、log-viewer 页面的 `log-viewer-with-data.tsx`。跨组件协作靠共享的 filter-bar（URL 同步 chips，`event-viewer-container.tsx:93` 的 `useUrlChips({paramName: "ef"})`）。

## 数据流

以日志页为例的全链最有代表性：Next.js 服务端组件 `log-viewer-with-data.tsx` **只预取元数据**——文件头注释给出架构裁决："日志可达 MB 级且运行中无限流式，服务端预取会超时或阻塞；元数据小而静态走 SSR，日志走客户端流式，兼得快 TTFB 与无超时"（`log-viewer-with-data.tsx:17-23`）。它用 `prefetchWorkflowByName` + `HydrationBoundary` 把元数据 dehydrate 进 HTML，浏览器水合后 log-viewer 组件再开流拉日志。事件页类似：URL chips → `filterTaskGroups` 层级过滤（任务级+事件级，`event-viewer-container.tsx:119-126`）→ 虚拟化表格渲染。注意两处性能纪律：搜索 chips 用 `useDeferredValue` 延迟（注释标为 "P0 performance requirement"，`event-viewer-container.tsx:115-116`），保证过滤输入不卡主线程；`startTransition` 包裹状态更新（`:19` 导入）。

## 设计决策

**全量代码生成而非手写客户端**：13k 行 generated.ts 手写不可维护，orval 保证 OpenAPI 契约变更即类型错误；mutator 单点让认证/重定向/错误处理集中在一处 `customFetch`。**mock 与客户端同源**：同一 openapi.json 生成 MSW mock（含字段级定制），前端测试与真实 API 形状永不漂移。**三大件数据无关**：所有业务字段经 props/config 注入，pools 表与 occupancy 表共用一套 data-table 却各有列定义——组件复用的是交互骨架（虚拟化/排序/列控制）而非业务。**双源时钟校正**（event-viewer）：K8s 事件与 Postgres 状态到达有竞态，组件不硬选一边而是显式接受覆盖 Map，这种"承认多数据源、在展示层调和"的思路贯穿 UI。**流式摊平的 resetCount 设计**：区分"全量替换"与"增量追加"两种失效模式，虚拟化器只需在前者重测量，长流不抖。

## 新人提示

改 API 先改后端 OpenAPI 定义再跑 orval，别手编 generated.ts（它没有 lint 豁免也没有人工维护承诺）；`pnpm validate:coverage`（testbot 与 CI 共用，见 07/12 篇）会给 UI 划覆盖率线。找页面入口去 `src/app/(dashboard)/`，找组件行为先看 feature 层怎么传 props 而不是改三大件本身——多数"表格缺一列"的需求落在 feature 的列配置文件。调事件问题记住三态：`phase`（idle/streaming/reconnecting，`use-event-stream.ts:37` 可见）+ `isStreaming` + `restart`；调日志性能先看 store 的 immer 补丁是否把大数组整体替换（会触发 resetCount 路径）。`orval.config.ts:67-69` 还留着一条已知 bug 注释：orval 对 allOf enum 引用会生成非法 spread 语法，mock 里 `scheduler_type` 直接硬编唯一合法值 `kai`——遇到类似生成坏码先查是不是同类问题。最后，UI 有独立的 CLAUDE.md 与 e2e（playwright），改动跑 `pnpm` 脚本族而非 bazel。
