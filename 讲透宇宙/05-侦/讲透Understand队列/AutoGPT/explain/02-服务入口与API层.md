# 02 · 服务入口与 API 层：一份代码，六种进程，三代路由

## 一、角色定位：入口层解决什么问题

AutoGPT 平台后端是典型的"**单代码库、多进程部署**"架构：同一份 `autogpt_platform/backend/backend/` 代码，按启动入口裁剪成不同进程角色。全量模式由 `app.py:69` 的 `main()` 拉起七个子服务——DatabaseManager → Scheduler → NotificationManager → WebsocketServer → AgentServer → ExecutionManager → CoPilotExecutor（`app.py:106-115`），其中**最后一个进程以前台阻塞模式运行**，它退出即全应用关闭（`run_processes` 的启动/逆序停止语义见 `app.py:31-66`）。而 compose 部署里每个服务是独立容器，于是有了五个单服务入口薄壳：`rest.py:28`（AgentServer）、`ws.py:29`（WebsocketServer）、`exec.py:28`（ExecutionManager）、`scheduler.py:29-31`（Scheduler）、`notification.py:28-30`（NotificationManager）——每个都是 `run_processes(某服务())` 一行式薄壳。看懂这六个文件（合计 291 行，wc -l 实测），部署拓扑（compose 19 服务）与代码角色的映射就通了。

**WIP 提示**：`app.py` 与五个薄壳当前带大量中文注释（`app.py` 72 行含 CJK），属本地未提交增补，上游 HEAD 为零——本篇行号锚以工作树为准引用结构，但注释内容不作官方依据。

## 二、内部结构：AgentServer 的"属性式继承"与三代路由

`api/rest_api.py`（模块级单文件 600+ 行）是 REST 侧的心脏，它的组织方式值得先看清——**FastAPI 应用不是被类继承的，而是模块级单例**：

- `rest_api.py:237` `app = fastapi.FastAPI(...)` 在模块加载时即完成全部路由装配；`rest_api.py:501` 的 `class AgentServer(AppProcess)` 继承的是**进程抽象**而非 FastAPI，`run()`（`rest_api.py:510`）在运行期把模块属性 `app` 包进 `CORSMiddleware`（`rest_api.py:521-527`）再交 uvicorn（`rest_api.py:537-548`）。这种"**属性式继承**"（组合而非继承）换来的红利是：路由装配只发生一次，进程类只管生命周期；`AgentServer` 还挂了一组 `test_execute_graph`/`test_get_graph`/`test_create_graph` 静态方法（`rest_api.py:550-585`），让集成测试直接调内部函数绕过 HTTP——服务进程兼职测试门面。

路由面现场数出**三代形态**（18 次 `include_router` 调用）：

1. **第一代 v1 巨石**：`rest_api.py:386` 把 `features/v1.py:175` 的 `v1_router = APIRouter()` 挂到 `/api` 前缀。v1.py 1698 行，`@v1_router` 端点实测 **54 个**，认证/图/执行/积分/调度/API Key 全在一个文件里按注释分节（`v1.py:178-180` 起的"认证与用户"分节）。
2. **第二代 v2 特性模块树**：新功能不再进巨石，而是各自成包自带 `routes.py`——store（`rest_api.py:400-402`）、builder（`:404-406`）、admin 五件（store_admin/credit_admin/execution_analytics/rate_limit_admin/platform_cost，`:408-436`）、executions review（`:438-442`）、library（`:444-446`）、otto（`:448-450`）、chat（`:458-462`）、mcp（`:470-474`），共 **11 个带 v2 标签的路由器**分别挂 `/api/store`、`/api/library` 等子前缀。`api/features/` 目录（现场 ls：admin/builder/chat/executions/integrations/library/mcp/oauth/otto/postmark/store/workspace + v1.py）就是这代的物理形态。
3. **第三代 external-api 子应用**：`rest_api.py:483` `app.mount("/external-api", external_api)` 挂载一个**独立 FastAPI 实例**（`api/external/fastapi_app.py:20-25`，title "AutoGPT External API"），自带 SecurityHeadersMiddleware（`fastapi_app.py:28`）与 `/v1` 前缀路由树（`fastapi_app.py:30`；子路由 `external/v1/routes.py:57`、`tools.py:34` 的 `/tools`、`integrations.py:59`）。面向 API Key / OAuth Token 认证的外部消费者，与主站用户态 JWT 认证彻底分流。

## 三、外部连接：ws_api 与事件总线的咬合

`api/ws_api.py`（459 行）是实时通道，结构与 REST 侧同构但更精简：模块级 `app = FastAPI(lifespan=lifespan)`（`ws_api.py:69`），`WebsocketServer(AppProcess)` 在 `ws_api.py:429`，`run()`（`:438`）同样包 CORS 后交 uvicorn——但注意协议参数对比：REST 侧显式 `ws="none"`（`rest_api.py:547`，"本服务仅 REST"），WS 侧 `ws="websockets-sansio"`（`ws_api.py:457`）。单例 `ConnectionManager` 惰性初始化（`ws_api.py:82-87`）。

数据入口是 `@app.websocket("/ws")` 的 `websocket_router`（`ws_api.py:318`）：JWT 认证 → 注册连接管理器 → 循环收消息按 `_MSG_HANDLERS` 分发表派发（`ws_api.py:307-312`，HEARTBEAT/SUBSCRIBE_GRAPH_EXEC/SUBSCRIBE_GRAPH_EXECS/UNSUBSCRIBE 四键五方法）。订阅由 `handle_subscribe`（`ws_api.py:174`）处理，单图订阅走 `subscribe_graph_exec`（`:218`），批量订阅走复数形态 `subscribe_graph_execs`（`:226`）——快照基线 `sub*` 家族就是这两个方法的响应样本。

出口侧是 `event_broadcaster`（`ws_api.py:90-91`，`@continuous_retry()` 保证异常自愈）：创建 `AsyncRedisExecutionEventBus` + `AsyncRedisNotificationEventBus` 双总线（`:98-99`），起两个 worker 各自 `listen("*")` 监听全部频道（`:103-117`，`asyncio.gather` 并行），执行事件广播给订阅客户端、通知事件按 user_id 定点推送——这就是执行引擎（篇 03）事件回推的消费端。

## 四、数据流：一次 HTTP 请求与一次 WS 推送

REST 侧：前端 → kong 网关 → rest_server 容器（`rest.py` 入口）→ `app` 的中间件链（CORS + 安全头 + Prometheus instrument）→ v1/v2/external 三代路由分发 → `features/*` 业务函数 → Prisma 数据层。健康检查端点 `/health`（`rest_api.py:486-498`）会真实探测数据库连接（`backend.data.db.is_connected()`），compose 健康探针依赖它。

WS 侧：executor 发布执行事件 → Redis 总线 → `event_broadcaster` worker → `ConnectionManager.send_execution_update` → 订阅该 execution 的所有 `/ws` 连接。心跳（`ws_api.py:290-303`）返回 pong 维持长连。两条流一问一推，构成前端的完整视图。

## 五、设计决策：为什么这样切

**巨石→模块→子应用三代并存**是渐进重构的活标本：v1.py 54 端点证明第一代的规模上限，v2 模块树用"包即特性"控制单文件复杂度（store 包自带 cache/embeddings/hybrid_search/media 全家 25 文件），external-api 干脆升级为独立 FastAPI 实例换认证模型——三代并存而非推翻，迁移成本被摊薄到每个新特性。**进程模型选 AppProcess 组合而非 FastAPI 继承**，让"服务怎么跑"（uvicorn 参数、CORS、事件循环）与"路由怎么装"（模块加载期完成）正交解耦，同一份路由可被单进程全量模式和微服务模式复用。**Prometheus 三处埋点**（REST 主应用、ws 应用 `ws_api.py:73-79`、external `fastapi_app.py:33-39`）各自 expose `/metrics`，与 compose 的监控位对齐。

## 六、新人提示

- 找端点先分清代：老功能 grep `features/v1.py`，新功能进 `features/<名>/routes.py`，对外集成看 `external/v1/`。
- `api/` 目录现场 76 个非测试 py 文件（图谱 L6 计 110 节点含测试），别把测试文件当业务面。
- ws_api 的方法分发表是**协议版本演进的现场**：单图订阅与批量订阅并存于同一 handler，读 `handle_subscribe` 注意两条分支（`:216/:224`）。
- rest.py 等五个薄壳与 app.py 全量模式**互斥使用**：本地开发跑 `python -m backend.app`，compose 里各容器跑各自薄壳，混用会重复占端口。
- `rest_api.py:486` 的 `/health` 无认证依赖（`dependencies=[]`），是唯一裸奔端点，做安全审计时从它开始往外扩。

---
*锚点基线：commit ef477ae4 + 161 本地未提交修改；行号锚全部 grep -n/cat -n 现场核实于 2026-11-21（工作树口径）。*
