# 10 operator 与队列执行：backend_worker、JobContext 与 18 作业类的运行时侧

## 角色定位

`src/operator/` 是 OSMO 后端侧的运行时执行器：service 层（FastAPI core）把用户意图翻译成 Job 消息投进队列，operator 里的两个常驻进程把它们变成真实的 Kubernetes 操作。`backend_listener.py`（1600+ 行）监听 K8s 集群事件（Pod 生命周期、节点状态）并把状态回推 service；`backend_worker.py`（310 行）订阅 WebSocket 作业流并执行。本篇聚焦 worker 侧，并与第 02 篇（作业类域模型）衔接——那里讲的是 18 个作业类**是什么**（钉版口径：jobs.py 12 个前端作业 + backend_jobs.py 6 个后端作业），这里讲它们**如何被拉起、执行、监控与恢复**。

先钉运行时的两端。前端侧：`FRONTEND_JOBS` 注册表收 12 个类（`jobs.py:2067-2081`：SubmitWorkflow/CreateGroup/UpdateGroup/CleanupWorkflow/CleanupGroup/RescheduleTask/CancelWorkflow/CheckRunTimeout/CheckQueueTimeout/UploadWorkflowFiles/UploadApp/DeleteApp），在 service worker 里跑，上下文是 pydantic 模型 `JobExecutionContext`（带 postgres/redis 连接配置，`jobs.py:57-60`）。后端侧：`BACKEND_JOBS` 注册表收 6 个类（`backend_jobs.py:1035-1042`：BackendCreateGroup/BackendCleanupGroup/BackendRescheduleTask/LabelNode/BackendSynchronizeQueues/BackendSynchronizeBackendTest），在 backend_worker 里跑，上下文是抽象基类 `BackendJobExecutionContext`（`backend_jobs.py:46` 起，暴露 kube client/namespace/test-runner 配置）。同名作业（如 CreateGroup）前后端各一份，service 侧先做 DB/状态准备再投递后端份去碰 K8s。

## 内部结构

`backend_worker.py` 四个构件：

**JobContext**（`backend_worker.py:53`）继承 `BackendJobExecutionContext`，是 worker 进程的"一切上下文"：构造时拿 namespace、test-runner namespace 与 CronJob spec 模板、K8s ApiClient（`:56-63`），并持有一个 256 深的 `asyncio.Queue` 作命令回传队列（常量 `COMMAND_QUEUE_SIZE=256`，`:49`）。它同时是同步/异步双模消息出口：`send_message` 在队列满时以 50ms 间隔自旋重试（`QUEUE_RETRY_INTERVAL=0.05`，`:77-83`），`send_async_message` 则背压等待（`:85-86`）。

**BackendWorker**（`backend_worker.py:103`）是执行引擎。`run_job`（`:121`）按 `job_spec['job_type']` 从注册表取类、`**job_spec` 反序列化构造（`:123`）；pydantic 校验失败不重试直接回 `FAILED_NO_RETRY`（`:124-131`）——坏消息不该被反复投递。执行本体是 `asyncio.to_thread(job.execute, ...)`（`:143-144`）：同步的 K8s 长操作丢线程池，事件循环继续收消息。日志上下文用 `UserLogContext`+`JobLogContext` 双 logfilter 贯穿（`:137-138`），耗时进 OTel 直方图 `backend_job_execution_time`（带 job_type/namespace 标签，`:169-175`）。看门狗线程 `_monitor_progress` 每 10 秒写一次进度文件，判定"没卡死"的标准是：worker 空闲（等新作业）或当前作业与上次检查时不同（`:174-186`）——同一个作业跑很久不算卡，因为 K8s 操作本来就慢。

**WebsocketLogHandler**（`backend_worker.py:189`）：把 Python logging 记录包装成 `LOGGING` 类型消息塞进回传队列（`:196-204`），让 service 侧能看到 worker 的实时日志；队列满直接丢弃（`except QueueFull: pass`）——日志永远不能反压业务。

**主循环 main**（`backend_worker.py:239`）：dev 模式读 kubeconfig、否则 in-cluster 配置（`:241-244`）；连 `api/agent/worker/backend/{backend_name}` 的 WebSocket（https 升 wss，`:259-266`）；第一条消息是 `INIT`，带上从 `kube-system` namespace 读出的集群 UID（`:248` 读取、`:271` 回传）——service 用它确认 worker 属于哪个集群。然后 `asyncio.gather` 并发三个循环（`:276-279`）：`receive_messages` 收作业、`run_backend_job` 执行作业、`context.forward_messages` 回传消息。断线处理是清空待发队列 + 睡 5 秒 + 重新登录（`:287-289`）。

## 外部连接

北向 service：唯一通道是那条 WebSocket（zlib 压缩二进制，`receive_messages` 里 `zlib.decompress`，`:212`；消息上限 16MB，`:50`）。心跳消息只触发进度上报不进作业队列（`:222-224`）。南向 Kubernetes：经 JobContext 的 ApiClient 做 Pod/Node/CronJob 操作——这正是 6 个后端作业的主战场（LabelNode 给节点打标签、BackendSynchronizeQueues 对账集群队列状态、BackendRescheduleTask 重绑任务）。东向 Redis：前端侧的延迟作业走 `send_delayed_job_to_queue`，把序列化 Job 连同到期时间戳 `zadd` 进 Redis 有序集合 `delayed_job_queue`（`jobs.py:50`、`:131-140`），由 service 侧 DelayedJobMonitor 到期搬回正式队列——CheckQueueTimeout/CheckRunTimeout 这两个前端作业正是消费这个机制的超时执法者。西向 backend_listener：姊妹进程，同样以 WebSocket 连 service（`backend_listener.py:1612`），方向相反——把 K8s watch 事件推回去，两进程合起来构成 operator 的"下行执行 + 上行观测"。

## 数据流

一次 RescheduleTask 的生命周期：用户取消/调度器决策 → service 构造 RescheduleTask 前端作业（可能先入延迟队列）→ service worker 执行它，其中通过 WebSocket 把 `BackendRescheduleTask` 作业下发给某集群的 backend_worker → `receive_messages` 解压入 `job_queue` → `run_backend_job` 取出 → `run_job` 从 `BACKEND_JOBS` 实例化 → `asyncio.to_thread` 里对 K8s 做 Pod 终止/重建 → 期间日志经 `WebsocketLogHandler` 流向 service，进度线程持续写心跳文件（K8s liveness 探针的判活依据）→ 结果包成 `JOB_STATUS` 消息回传 → service 更新 workflow 状态并可能触发 backend_listener 那边传来的 Pod 事件做闭环。失败路径分两支：作业抛异常 → `FAILED_NO_RETRY` + 完整 traceback 回传（`:149-159`）；执行成功但 `JobStatus != SUCCESS` → 消息前缀 "Backend execution failed"（`:145-146`）。

## 设计决策

**注册表+pydantic 反序列化代替手写分发**：作业类型名即字典键（`BACKEND_JOBS[job_spec['job_type']]`），新增作业=写类+注册一行；pydantic 校验失败即拒收，毒消息不进重试。**同步执行+线程池而非全异步**：K8s client 的同步调用链成熟稳定，`asyncio.to_thread` 一行换并发，避免把整个 K8s 交互层重写成 async——务实的技术债管理。**消息队列满时的两种策略并存**：业务消息（JOB_STATUS）宁可阻塞也要送达（自旋重试），日志消息宁可丢弃也不反压（QueueFull: pass）——同一进程内两套背压哲学按消息价值分级。**集群身份自证**：INIT 消息带 kube-system UID 而非配置声明，service 拿不可伪造的集群事实做路由，防止配错 backend 名导致作业发错集群。**心跳=活跃度而非存活度**：进度线程判"空闲或换作业"就写心跳，长作业不误杀，真卡死（同一作业且 10 秒×N 无变化）才让探针超时。

## 新人提示

读这条链从 `backend_worker.py` 的 main() 自底向上最快，三个 gather 循环就是并发骨架。查"作业没执行"先分三段：WebSocket 连没连上（看 reconnect 日志）、`job_queue` 有没有积压（队列 256 深，满说明执行循环卡了）、作业类型是否注册（18 类之外的 job_type 会 KeyError）。调试本地起 worker 用 dev 模式（`config.method == 'dev'` 走本地 kubeconfig）。写新后端作业照抄 LabelNode 的形状：继承 `BackendJob`（或带 workflow 的 `BackendWorkflowJob`）、实现 execute、`job_type` 类属性对齐注册键、在 `BACKEND_JOBS` 登记——别忘了前端侧若需要配套状态准备还得在 jobs.py 加对应前端作业。测试看 `src/operator/tests/`，helpers.py 有共享构造器。最后记住 18 这个数的来历是注册表条目（12+6）而非类的继承树节点数——文档里引用时务必带上口径，避免与类谱系计数混淆。
