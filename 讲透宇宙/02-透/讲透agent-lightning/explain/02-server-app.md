# 02 精讲 server 装配、内存存储与 rollouts/models 路由

## 一、角色定位

本篇覆盖四个文件：`app.py` 是 FastAPI 装配车间（93 行）——lifespan、路由挂载、鉴权、代理接线全在这一处；`store.py` 是服务端内存状态本体（仅 18 行）；`routes/rollouts.py` 实现 rollout 全生命周期 REST（220 行）；`routes/models.py` 是模型注册表（31 行）。它们在图谱中同属「服务端骨架与存储路由」层，是中心化轨迹总线的服务端根基：rollout 入队、状态迁移、事件归属、模型端点发现都经手这里。存在理由：RL 训练需要跨进程中立仲裁者——训练器、控制器、agent 子进程互不可见，只能靠这个 HTTP 服务共享状态。

## 二、内部结构

**app.py** 三个函数。`_server_config`（`agentlightning/server/app.py:23-31`）把 Hydra DictConfig 或普通 Mapping 归一成裸 dict。`_build_auth_dependency`（`agentlightning/server/app.py:34-50`）是鉴权工厂：key 为空直接放行（39 行），否则双通道——`Authorization: Bearer` 前缀比对（42 行）或 `x-api-key` 头比对（45 行），都失败抛 401（48 行）。`create_app`（`agentlightning/server/app.py:53-93`）是总装：读 key（56 行），未设则警告「不要用于生产」（59 行）；`default_proxy` 在 63 行取出。lifespan（66-73 行）注入三件 app.state：`ProxyPauseState`（68 行）、`ProxyRouter`（70 行）、共享 `httpx.AsyncClient`（71 行，timeout 300 秒）。75 行建 FastAPI；`/healthz` 注释「no auth」（78 行）；83-85 行把 rollouts/events/models 挂到 `/api` 前缀并统一挂鉴权；88 行挂代理路由、91 行挂 `/proxy` 管理路由，同一把 key。

**store.py** 是「反框架」的极致：四个模块级裸容器——`_rollouts`（`agentlightning/server/store.py:13`）、`_events`（14 行，rollout_id → attempt_id → list[Event] 双层 dict）、`_models`（15 行，model → endpoint → Model）、`_terminal_order`（18 行，完成顺序追加日志）。docstring（3-6 行）直言「单线程、无锁、裸 dict/list，路由处理器在事件循环线程上直接改」。

**rollouts.py** 六个端点。`POST /rollouts` 批量入队（`agentlightning/server/routes/rollouts.py:95-122`）：自带 rollout_id 且已存在则原样返回、事件不动（105-107 行）——幂等；否则 uuid4 生成 id（109 行），建 Rollout 并初始化空事件桶（120 行）。`GET /rollouts` 按状态过滤（125-133 行，state_in 多值 + limit 500）。`GET /rollouts/terminal`（143-171 行）是游标分页：`after` 是完成日志下标，轻量投影只回 id/state/data_id/is_train。`GET /rollouts/{id}` 回 RolloutDetail 带 attempts（174-179 行）。`PATCH /rollouts/{id}`（182-213 行）：迁移合法性查 VALID_TRANSITIONS（193 行），非法 409；version 无条件 +1（199 行）；进终态则向 `_terminal_order` 追加一次（210-212 行）。`DELETE`（216-220 行）幂等删除 rollout 与其事件（219-220 行两个 pop）。

**models.py** 两个端点：`POST /models` 按 (model, endpoint) 二元组 upsert（`agentlightning/server/routes/models.py:15-24`，22 行直插内层 dict）；`DELETE /models` 一键清空（27-31 行）。

## 三、外部连接

app.py 被 `__main__.py:12` 的 Hydra 入口 import，后者 `uvicorn.run(..., workers=1)`（`agentlightning/server/__main__.py:21`）——workers=1 是 store 无锁模型成立的前提。rollouts 路由的消费方是两个 reconciler：`controller/local_reconciler.py:139-142` 用 state_in=QUEUING+RUNNING 拉活单、`:288` 发 PATCH 迁移状态。`_models` 被 `server/proxy.py:23` import——代理选服务器直接读这份注册表。`_terminal_order` 由 verl 训练桥轮询消费。测试侧 `tests/server/conftest.py:15` import 全部四个全局做用例间重置——裸 dict 的可测性红利。models 注册调用来自 `verl/agl_rollout_manager.py:294`（训练器启动时把推理端点注册进来）。

## 四、数据流

训练步开始：verl 训练桥先 `POST /api/models` 注册 vLLM 端点，再 `POST /api/rollouts` 批量入队（带自选 id）→ 控制器轮询 `GET /api/rollouts?state_in=queuing` 领单，PATCH 到 running，起 agent 子进程 → agent 走代理路径打 LLM，事件逐条落进 `_events[rollout_id][attempt_id]` → 子进程退出后控制器 PATCH 到 succeeded/failed，`_terminal_order` 追加该 id → 训练桥 `GET /api/rollouts/terminal?after=游标` 增量拉新完成单，逐个拉事件收轨迹，`DELETE /api/rollouts/{id}` 清场。游标设计保证乱序完成也不漏单——追加只发生在终态迁移那一瞬。

## 五、设计决策

store 的无锁模型是最显眼的取舍：服务端全是可变全局态、零持久化、重启即失忆——对训练循环可接受（rollout 可重跑），换来 18 行写完存储层。安全边界全押在两处外部约定：uvicorn workers=1，以及路由处理器不把改容器拆到 await 两侧（否则读撕裂）。鉴权双通道（Bearer + x-api-key）同时讨好两类客户端：标准 SDK 与脚本。幂等入队放在 server 而非客户端，是「预分配 id + 安全重试」的服务端配合。terminal 游标用「完成日志下标」而非时间戳或状态扫描，避开全表扫描与乱序漏单两类经典 bug。批判性看有两条：其一，`store.py:6` 引用的 `docs/dev_guidelines.md § Concurrency Model` 在仓库里不存在（find 全仓无此文件）——注释指向未入库或已删的文档，读者会扑空；其二，`DELETE /api/models` 只能全清不能删单个端点，模型滚动更新时会误伤在线端点。

## 六、新人提示

改这些文件前先接受「单进程」假设：任何引入线程池、后台任务或多 worker 的改动都会无声破坏 store 一致性。测路由必须重置 store（学 conftest），否则用例间串味。patch_rollout 的 version 只是计数器、没有 CAS 语义——两个控制器并发 PATCH 同一 rollout 时后写覆盖先写、不报冲突，要真乐观锁需自行加版本比对。延伸阅读：`agentlightning/server/proxy.py`（_models 的消费现场）、`agentlightning/controller/local_reconciler.py`（rollouts REST 的完整调用方）、`agentlightning/verl/agl_rollout_manager.py`（terminal 游标轮询方）。
