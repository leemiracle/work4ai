# 02 workflow 引擎与 Job 三层继承：16 作业类域模型

## 角色定位

OSMO 的调度内核不是常驻调度器轮询数据库，而是**"事件即作业"的消息驱动状态机**：API 收到提交、operator 看到容器状态变化、monitor 到达超时时刻，都构造一个 Job 对象、序列化成 JSON 扔进 Redis 队列（kombu 封装），由 worker 进程消费执行。域模型全部住在 `src/utils/job/`（Python，与 operator 侧共享），骨架是三层继承：根 `Job`（`src/utils/job/jobs_base.py:66`）→ `FrontendJob`（service worker 执行，`src/utils/job/jobs.py:95`）/ `BackendJob`（发往 backend worker，`jobs.py:164`）→ `WorkflowJob`（带工作流坐标的 frontend 中间层，`jobs.py:143`）→ 具体作业类。`jobs.py` 共定义 15 个作业相关类（另加 `JobExecutionContext` 与 `File` 辅助类），12 个注册进 `FRONTEND_JOBS` 消费表（2067-2080）；operator 侧重演同构三层（`src/utils/job/backend_jobs.py`），6 个类注册进 `BACKEND_JOBS`（1035）。

## 内部结构

**根 Job 是"可序列化的消息"**：pydantic BaseModel，字段仅四个——`super_type`（frontend/backend）、`job_type`、`job_id`、`job_uuid`（`jobs_base.py:72-75`）。`model_validator(mode='before')`（90）实现两件聪明事：`job_type` 缺省自动取类名（100-101），反序列化时校验一致性——worker 端 `jobs.FRONTEND_JOBS[job_type](**job_spec)`（`src/service/worker/worker.py:104`）无需手写序列化开关。`send_job_to_queue()`（176）先用 `SETNX dedupe:{job_id}` 幂等去重（TTL 5 天，36），重复跳过；`send_job()`（158）再经 kombu 按 `JOB_PRIORITY` 发优先级消息（160-167）。

**FrontendJob 契约**：抽象 `execute()` 返回 `JobResult`（`jobs.py:99-107`）；status 三态 SUCCESS / FAILED_RETRY / FAILED_NO_RETRY（`jobs_base.py:39-47`），直接决定 worker 端 `requeue()` 还是 `ack()`（`worker.py:164-167`）。钩子两枚：`prepare_execute()`（109）前置检查、`handle_failure()`（121）异常兜底。`send_delayed_job_to_queue()`（130）把序列化 job 写进 Redis Sorted Set `delayed_job_queue`（50，score=触发时刻），由 `src/service/delayed_job_monitor` 到点捞回——超时作业的时钟都靠它。

**WorkflowJob 中间层**（143）只加 `workflow_id`/`workflow_uuid`/`user` 三字段并重写 `log_labels()`（155）注进日志。**BackendJob**（164）加 `backend` 字段，`get_redis_options()` 返回按 backend 名隔离的队列（170-172）。

**具体作业类**（12 个 frontend 注册项）：`SubmitWorkflow`（175）最重——持整份 `WorkflowSpec`（184），execute 里 `Workflow.from_workflow_spec()`（221）构建 workflow/group/task 三级 DB 行并 `batch_insert_groups_and_tasks`（267）批量落库，job_id 固定后缀 `-submit`（195）；`UpdateGroup`（594）是任务状态机核心，携带 group/task/retry_id/status/exit_code（601-609），更新任务与工作流状态并按需调度清理（docstring 597-600）；`CreateGroup`/`CleanupGroup`（453/546）是**三继承混合体** `(BackendJob, WorkflowJob, BackendCreateGroupMixin)`——同时具备 frontend 坐标与 backend 队列路由，Mixin（`backend_job_defs.py:23,78`）共享字段，防 service 侧与 operator 侧 schema 漂移；`CleanupWorkflow`（1405）+ `cleanup_workflow_group` 助手（65，全部 group 清完才触发终态清理）；`CancelWorkflow`（1625）、双超时哨兵 `CheckRunTimeout`/`CheckQueueTimeout`（1712/1826，走 delayed queue）；`UploadApp`/`DeleteApp`（1947/2009）服务 App 提交线。operator 侧 `backend_jobs.py` 镜像出 `BackendJob(jobs_base.Job)`（70）→ `BackendWorkflowJob`（97）→ `BackendCreateGroup`（113）等，另有 `BackendSynchronizeQueues`（481）这类 operator 专属作业。

## 外部连接

- **消费端 worker**（`src/service/worker/worker.py:76`，kombu `ConsumerMixin`）：`get_consumers` 只订 `connectors.JOBS`（100）；`run_job` 重建 Job 后再次 `SETNX dedupe`（121-123）双端去重；`_check_job_retry_limit` 用 `INCR retry:{job_id}` 对比 `workflow_config.max_retry_per_job`（171-182）防无限重试；`_monitor_progress` 每 10 秒写进度文件喂 liveness probe（190-198）。
- **队列拓扑**（`src/utils/connectors/redis.py`）：`EXCHANGE` direct 持久化（35）；`JOBS` 10 条服务队列按 routing_key=类名绑定（36-51，CreateGroup/CleanupGroup 不在此列——经 MRO 里排在前的 BackendJob 路由进 backend 队列）；优先级 `PRIORITY_STEPS=[0,3,6,9]`（52），kombu 为每级建子队列、BRPOP 先取高优（注释 48-50）；`JOB_PRIORITY` 表（56-67）把 CancelWorkflow/UpdateGroup 定 0（最高），Submit/Cleanup/Reschedule 3，超时检查 6，上传类 9；backend 队列前缀按 backend 名分片（78-79）。
- **operator backend_worker**（`src/operator/backend_worker.py:103`）用 `backend_jobs.BACKEND_JOBS` 同构消费（123）。
- **域模型底座**：`workflow.py` 的 `WorkflowSpec`（247）/`Workflow`（874）；`task.py` 的 `TaskGroupStatus`（160）、`patch_cleaned_up`（2080）；`topology.py` 维护 group DAG。
- **metrics**：每单作业发 `osmo_worker_job_processing_time` 直方图（155），队列长度 gauge 扫优先级子队列求和（202-228）。

## 数据流

提交流：API POST → `SubmitWorkflow`（spec 全量内嵌）→ dedupe SETNX → priority=3 入队 → worker 反序列化 → 三级行批量落库（`jobs.py:267`）→ 前置 group 无依赖即触发 CreateGroup → operator 端 `BackendCreateGroup` 创建 K8s 资源 → 容器状态回传为 `UpdateGroup`（priority=0 插队）改状态机 → group 终态时 `cleanup_workflow_group`（84-92）查"全清"再触发 `CleanupWorkflow` 收尾。超时流：`CheckRunTimeout` 进 delayed Zset → monitor 到点弹回 → 判定后产生 CancelWorkflow 或 RescheduleTask。

## 设计决策

1. **Job 即消息即 schema**：pydantic 序列化 + 类名自识别（100），免去独立 registry 协议；代价是类名即 wire format，重命名要跨版本兼容。
2. **job_id 语义化幂等键**：`{workflow_uuid}-submit`（195）、`{workflow_uuid}-{group}-{task}-{retry}-update-{status}`（612-621）——同一事件重复提交天然去重，重试风暴不会放大。
3. **三继承混合体**（453）服务一个现实：CreateGroup 既要被 service 构造（要 workflow 坐标）、又要路由到 backend 队列（要 backend 字段），Mixin 防两份 schema 漂移。
4. **优先级进消息系统**：取消/状态更新（0）压过提交（3）压过上传（9），救火通道永远先通。
5. **双端去重 + 重试上限**：发送端 SETNX（`jobs_base.py:183`）与消费端 SETNX（`worker.py:122`）各挡一层；`retry:` 计数器（177）防 poison message 无限循环。

## 新人提示

- 读新作业类顺序：字段（携带什么事件）→ `_get_job_id`（幂等键）→ `execute`（副作用）→ 是否 override `handle_failure`。
- "作业没执行"三连查：`dedupe:{job_id}` 已存在？（121）`retry:{job_id}` 超限？（177）job_type 在 `FRONTEND_JOBS`？（2067）——不在表里 ValidationError 直接 ack 丢弃（105-108）。
- 优先级"越小越优先"（redis.py:48-50 注释）；新增队列须同改 `JOBS`、`JOB_PRIORITY`、`FRONTEND_JOBS` 三处。
- delayed 作业没有可见 timer——都压在 `delayed_job_queue` Zset（139），到点前 worker 感知不到。
- service 侧 `BackendJob`（`jobs.py:164`）与 operator 侧 `BackendJob`（`backend_jobs.py:70`）同名不同类：前者是"要发出去的消息"，后者是"backend worker 收到后的执行载体"。
