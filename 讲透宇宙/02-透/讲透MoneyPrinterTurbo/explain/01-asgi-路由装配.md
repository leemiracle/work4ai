# 01 · ASGI 入口与路由装配：一个文件里的后端、静态站与产物 CDN

## 角色定位

这组文件是 MoneyPrinterTurbo 的"装配车间"：`main.py` 负责点火（uvicorn 启动器），`app/asgi.py` 负责把 FastAPI 实例、CORS、异常处理、两个静态文件挂载点组装成最终 WSGI/ASGI 应用，`app/router.py` 是全部 API 路由的唯一汇聚点。它们本身不含任何业务逻辑——视频生成的真正流水线在 `app/services/task.py`——但决定了"哪些端点存在、哪些不存在、静态资源从哪读"这三个新手最容易踩坑的问题。特别注意 `app/controllers/ping.py` 是一个定义完整却从未挂载的健康检查路由，是理解本项目路由装配的关键勘误点。

## 内部结构

启动链条极简：`main.py:10-16` 的 `uvicorn.run(app="app.asgi:app", ...)` 以字符串方式引用应用，host/port 来自 `config.listen_host/listen_port`（`config.py:175-176` 默认 `0.0.0.0:8080`），`reload=config.reload_debug` 支持热重载调试。真正的装配发生在 `asgi.py:34-50` 的 `get_application()`：L41-46 创建 FastAPI 实例（`debug=False` 硬编码），L47 `include_router(root_api_router)` 挂上全部 API，L48-49 注册两个异常处理器；L53 `app = get_application()` 完成实例化。

路由汇聚在 `router.py:14-17`：`root_api_router` 只 include 了 `video.router` 和 `llm.router` 两个子路由（L16-17）。这两个子路由的前缀统一来自 `controllers/v1/base.py:4-11` 的 `new_router()`——`prefix="/api/v1"`、`tags=["V1"]`。而 `ping.py:6-13` 定义的 `GET /ping`（返回 "pong"）不在 router.py 的 include 清单里，也没有其他任何文件挂载它——**这是一个死路由**，curl `/ping` 只会命中根静态挂载返回 404/首页，部署验收时不要拿它探活，应改用 `/docs` 或 `/api/v1/*`。

装配顺序有讲究：CORS 中间件在 L58-64 添加，`/tasks` 静态挂载在 L67-69，根静态挂载在 L72 最后注册——因为 `/` 是全匹配挂载，必须让 API 路由和 `/tasks` 先注册，否则会吞掉一切请求。

## 外部连接

上游：uvicorn 服务器（`main.py:1`）→ asgi app。下游：`app/controllers/v1/video.py` 与 `llm.py` 的全部端点（任务创建/查询、脚本/关键词/社媒文案生成）；`app/utils/utils.py:89-95` 的 `task_dir()`（`storage/tasks/`）与 L116-122 的 `public_dir()`（`resource/public/`）为两个挂载点供目录。异常体系连向 `app/models/exception.py` 的自定义 `HttpException` 与 `app/utils/utils.py` 的 `get_response()` 统一响应包装（`asgi.py:18-22`）。认证依赖 `base.verify_token` 在 `controllers/v1/video.py:29-30` 被注释掉——**生产部署默认无鉴权**，只能靠网络层隔离。

## 数据流

一次请求的完整路径：客户端 → uvicorn（8080）→ CORS 中间件（预检/放行）→ 路由匹配。命中 `/api/v1/*` 走业务控制器；业务抛 `HttpException` 时由 `asgi.py:18-22` 转成统一 JSON 响应，Pydantic 校验失败由 L25-31 统一改写为 400 + "field required"（吞掉 FastAPI 默认的 422）。命中 `/tasks/{task_id}/final-1.mp3` 则直接由 StaticFiles 从磁盘读任务产物返回——视频合成结果不经过任何 API 层，前端直接拿这个 URL 播放/下载（`asgi.py:67-69`，`html=True` 使目录可浏览，`follow_symlink=True` 允许跟随符号链接）。其余路径落到根挂载 `resource/public/`（L72），承载打包后的 WebUI 静态页。启动/关闭时的日志钩子在 L75-82 的 `on_event`。

## 设计决策

**CORS 全开的取舍**（`asgi.py:56-64`）：`CORS_ALLOWED_ORIGINS` 环境变量未设时默认 `["*"]`（L57），且 `allow_credentials=True` 与 `allow_methods/headers=["*"]` 并存（L61-63）。这是本地工具型项目的典型选择——用户开箱即用，WebUI 与 API 可以分域名部署——但组合上等于"任何网页都能带凭据跨域调你的 API"，公网部署必须显式设置该环境变量。**任务产物直读面**：用 StaticFiles 而非专用下载端点，零代码成本获得流式传输与 Range 支持，代价是任何知道 task_id 的人都能拉取视频（无鉴权）且 `follow_symlink=True` 会跟随任务目录内的软链。**异常双通道**：自定义业务异常 + 校验异常分开注册（L48-49），让响应结构统一；**死路由 ping.py** 保留了健康检查的标准写法，后人接线时只差 router.py 一行 include——大概率是重构时遗漏而非故意。

## 新人提示

跑起来第一件事访问 `http://127.0.0.1:8080/docs`（`main.py:8` 启动日志就提示这个），Swagger 里看到的才是真实端点集；`/ping` 不通不代表服务死了。改动 `asgi.py` 后必须重启进程，`reload_debug` 默认关闭（`config.py:184`）。给 API 加鉴权时，恢复 `controllers/v1/video.py:29-30` 的 `Depends(base.verify_token)` 注释即可全路由生效（机制在 `v1/base.py:9-10`）。挂载顺序是隐性契约：新 mount 必须放在 L72 根挂载之前。生产环境清单：设 `CORS_ALLOWED_ORIGINS`、恢复鉴权、评估 `/tasks` 是否需要暴露目录浏览（`html=True`）。

## 本篇锚点清单

main.py:8, main.py:10-16, config.py:175-176, config.py:184, asgi.py:18-22, asgi.py:25-31, asgi.py:34-50, asgi.py:41-46, asgi.py:47, asgi.py:48-49, asgi.py:53, asgi.py:56-64, asgi.py:57, asgi.py:58-64, asgi.py:61-63, asgi.py:67-69, asgi.py:72, asgi.py:75-82, router.py:14-17, router.py:16-17, ping.py:6-13, controllers/v1/base.py:4-11, controllers/v1/base.py:9-10, controllers/v1/video.py:29-30, utils.py:89-95, utils.py:116-122
