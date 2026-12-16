# 04 深讲 controller：调和器骨架与 Local/K8s 双执行面

## 一、角色定位

服务端只维护 Rollout 状态机与事件存储，不执行 rollout。controller 包是执行面：独立进程把 Store 的 QUEUING 记录变成真实执行单元——本地子进程（LocalReconciler）或 K8s Job（K8sReconciler）——再把 RUNNING 与终态回写，level-triggered 调和：每轮对账期望与实际状态，不依赖事件不丢。入口 `_run_controller` 按 runner_type 二选一（`agentlightning/controller/__main__.py:17`），Hydra 入口在 `__main__.py:46`，命令注册于 `pyproject.toml:50`，默认 k8s；kr8s 缺失时抛 RuntimeError 提示装 extra（`__main__.py:24-26`）。

## 二、内部结构

`agentlightning/controller/local_reconciler.py`：`_run_local_reconciler_worker`（`local_reconciler.py:35`）运行在子进程：agent_class 双写法，冒号 `pkg.mod:Class` 或点号 `pkg.mod.Class`（`local_reconciler.py:37-40`），importlib 取类校验后实例化，run() 同步/异步皆可。`_resolve_input_path`（`local_reconciler.py:77`）实现 input.x.y 注入：字面 input 返回整对象，input. 前缀按点分段下钻 dict 键或 list 下标（`local_reconciler.py:83-90`），非 str 值 JSON 序列化后入 env。

LocalReconciler 状态只有 _rid_to_proc（rollout_id → Proc）。run() 开头原生 Windows fail-fast（`local_reconciler.py:112-115`），因 start_new_session 与 killpg 是 POSIX 专属。`_reconcile_once`（`local_reconciler.py:137`）拉 QUEUING+RUNNING 两态 limit 50，每条三分支：QUEUING 且池未满则 spawn；无进程但 RUNNING 判孤儿 FAILED、有进程仍 QUEUING 补 RUNNING（`local_reconciler.py:160-166`）；进程退出按退出码 0 分流终态；超 timeout_seconds 则 killpg 整组再等 5 秒（`local_reconciler.py:171-182`）。`_spawn_for`（`local_reconciler.py:213`）是注入点：校验 agent_class，拼 AGL_KEY、AGL_OPENAI_BASE_URL（网关代理）、AGL_EVENT_URL 并叠加 env_map，子进程以 sys.executable -c 引导串启动、start_new_session=True（`local_reconciler.py:226-246`）。

`agentlightning/controller/k8s_reconciler.py`：`build_job_name`（`k8s_reconciler.py:38`）产出确定性名 agl-rollout-{rollout_id}；`build_job_spec`（`k8s_reconciler.py:43`）用 rollout 配置的完整 Jinja2 模板渲染 Job——yaml_escape 过滤器即 json.dumps，渲染变量只有 job_name 与 input，强校验恰好一个 YAML 文档且 kind==Job（`k8s_reconciler.py:51-61`），再强制覆盖名字/labels/backoffLimit 0/TTL/activeDeadline/restartPolicy Never（`k8s_reconciler.py:63-77`），并向所有容器注入三个 AGL_* 变量、已有则清空重写。run 并发跑两循环：周期 reconcile 按 managed-by 标签对账两态 rollouts 与 Job；Job watch 消费增改事件。QUEUING 但 Job 已 Complete 时两步 patch 先 RUNNING 再 SUCCEEDED（`k8s_reconciler.py:225-233`），因 Store 的 VALID_TRANSITIONS 禁止 QUEUING 直达终态（`agentlightning/schemas.py:85-93`）。`_create_job` 用 deque 滑动窗限速，失败按 422/invalid 判永久错标 FAILED、其余重试。

## 三、外部连接

两个 reconciler 只依赖 client.AgentLightningAsyncClient 与 schemas 的 Rollout/RolloutState/RolloutPatch；K8s 侧额外依赖 kr8s、jinja2、yaml。图谱边：controller.yaml 与 pyproject.toml 配置入口，两个 reconciler 各关联测试与 job-template.yaml。被 spawn 的 agent 经注入的 AGL_OPENAI_BASE_URL 与 AGL_EVENT_URL 回连服务端，controller 只递地址不碰数据。

## 四、数据流

local 一次 rollout：训练侧 AglRolloutManager POST /api/rollouts 建 QUEUING → controller 下一 tick `_reconcile_once` 拉到 → `_spawn_for` 建子进程并立即 patch RUNNING（`local_reconciler.py:257`）→ agent 经网关代理调 LLM、向 events 路由上报 → 进程退出后按退出码 patch 终态 → 训练侧轮询到终态、读三元组与奖励后删记录（`agentlightning/verl/agl_rollout_manager.py:533-534`）；超时则 killpg 强制 FAILED。k8s 同构，Job 由 ttlSecondsAfterFinished 自清理；controller 全程不删 rollout 记录，清理责任在消费端。

## 五、设计决策

1. 调和而非编排：只有对账没有派发，controller 重启零状态损失——下轮 RUNNING 记录因无进程被判孤儿 FAILED，诚实暴露而非假装在跑。
2. 先 spawn 后 patch 的自愈序：spawn 成功才 patch RUNNING，patch 失败由 QUEUING+存活分支下轮补写，不依赖单次写成功。
3. 模板信任但不变量强覆盖：任意 Job 模板都会被覆写名字/label/backoff/restartPolicy/env，网关地址不被模板值污染；yaml_escape=json.dumps 是字符串嵌 YAML 的惯用法。
4. 双循环冗余：watch 提低延迟，周期 reconcile 兜 watch 断连漏事件（watch 异常仅 log 后 5 秒重启，`k8s_reconciler.py:296-298`）。
5. 限速在客户端：deque 滑动窗做 max_jobs_per_minute，不动服务端。docstring 漂移一处：`k8s_reconciler.py:5-7` 写的方法名缺 _loop 后缀，以代码为准。

## 六、新人提示

- 启动 `agl-controller runner_type=local` 或默认 k8s；agent_url 是 Pod 网络回连宿主的开关。
- agent_class 两种写法等价；env_map 是把 rollout input 字段注入环境变量的唯一通道，路径写错报 "local.env_map path not found"。
- local 池上限/轮询默认 50/10s，k8s 限速 100 jobs/min、poll 5s。
- 别在原生 Windows 跑 local 模式；别指望 controller 清 Store——训练进程崩了记录会滞留。
- 延伸阅读：先 schemas.py 的 RolloutState 与 VALID_TRANSITIONS，再本包三文件与 docs 的 30-controller-configuration.md。
