# 01 精讲 schemas.py —— 全系统数据契约

## 一、角色定位

schemas.py 是 Agent Lightning 全仓唯一的共享数据字典（183 行，零业务逻辑、零 I/O 依赖，只 import enum/typing/pydantic，见 `agentlightning/schemas.py:7-10`）。它在图谱中独占「核心数据契约 schemas」一层：服务端（store/路由/代理）、控制器、verl 训练桥三个互不 import 的子系统，全靠这 183 行对齐彼此的 JSON 形状。存在理由：这是进程边界极多的系统——agent 跑在子进程或 K8s Pod、server 是独立 HTTP 服务、训练器又是一个进程，跨进程只传 JSON，契约必须有一处单一事实源。

## 二、内部结构

文件分四组：

1. 事件契约。`Event`（`agentlightning/schemas.py:13-26`）是轨迹记录的原子单位，四元组 rollout_id/attempt_id/event_type/data 加一个由 store 写入时赋值的 timestamp（`agentlightning/schemas.py:25`）。最关键的设计写在 docstring（`agentlightning/schemas.py:16-19`）：**位置即身份**——事件按插入序存于每个 rollout 的列表里，不需要单独的 event ID。只有 model_request 和 reward 两种 event_type 有 well-known 结构，其余全是透明透传。
2. 两种 well-known 结构。`ModelRequestData`（`agentlightning/schemas.py:36-53`）：model/model_version（44 行注释「serving model 的训练步数」）/request/response 全量保留，外加 latency_ms/http_status/retry_count/usage/finish_reason 观测字段。`RewardData`（`agentlightning/schemas.py:56-66`）：value 是唯一必填标量（63 行），source（65 行）区分 "agent" 显式评估与 "fallback" 系统兜底。两者的 docstring 都声明「Not enforced by the Store」——store 收到的是 Event.data 裸 dict，这两个类只是文档+校验助手，不做运行时强制。
3. Rollout 状态机。`RolloutState` 是 StrEnum 四态（`agentlightning/schemas.py:77-83`）；`VALID_TRANSITIONS`（`agentlightning/schemas.py:87-93`）把迁移表写成 dict：QUEUING 只能去 RUNNING/FAILED，RUNNING 只能去 SUCCEEDED/FAILED，两个终态映射空集——终态不可出。`TERMINAL_STATES` 是 frozenset（`agentlightning/schemas.py:95-100`），被 rollouts 路由用于追加完成日志。`DEFAULT_ATTEMPT_ID = "0"`（`agentlightning/schemas.py:102`）是「单次尝试」时代的遗迹，events 查询在 rollout 没设 last_attempt_id 时回落到它。
4. Rollout 对象族。`RolloutCreate`（`agentlightning/schemas.py:135-143`）是入队输入，142-143 行注释点明 caller 自带 rollout_id 可让创建幂等、可安全重试。`Rollout`（`agentlightning/schemas.py:175-183`）是完整工作单元，内嵌 `RolloutLifecycleStatus`（146-155 行，带 version 乐观并发计数器 153 行）、`RolloutConfig`（118-123 行，timeout_seconds 默认 3600）及双运行配置 `RolloutLocalConfig`（105-109 行，agent_class + env_map）与 `RolloutK8sConfig`（112-115 行，job_template）。`RolloutMetadata`（126-132 行）开 `extra="allow"`（129 行）任由算法侧塞字段；`RolloutStatusPatch`（158-166 行）反向用 `extra="forbid"`（161 行）把 PATCH 面收窄到白名单四字段。`RolloutPatch`（169-172 行）只允许嵌套 status 一项。

## 三、外部连接

消费方横跨四层：server 侧 `store.py:11` import Event/Model/Rollout 做裸 dict 的值类型；`routes/rollouts.py:15-25` 取走 TERMINAL_STATES/VALID_TRANSITIONS/Rollout 全家做 REST 校验；`server/proxy.py:21` 只取 Model。控制器侧 `controller/k8s_reconciler.py:30` 与 `controller/local_reconciler.py:24` 取 RolloutPatch/RolloutStatusPatch 等，是状态机迁移的合法发起者。训练侧 `verl/agl_rollout_manager.py:22` 把事件转成 triplet；agent 侧 `hooks.py:9` 用 RolloutCreate 描述任务；测试线三文件复用同一契约。

## 四、数据流

一次典型闭环：verl 训练器构造 RolloutCreate（自带 rollout_id 保幂等）→ server `enqueue_rollouts` 实例化 Rollout，status 初始 QUEUING（`schemas.py:149` 默认值）→ reconciler 置 RUNNING → agent 每调一次 LLM，代理捕获后组装成 ModelRequestData 形状的 dict 塞进 Event.data → 环境打分写 RewardData 形状的 Event → reconciler 置 SUCCEEDED/FAILED（一次性终态迁移）→ verl 拉取事件，解出 token ids 与 value 喂训练。schemas 本身不流动，流动的是这些类的实例化 JSON。

## 五、设计决策

「位置即身份」是全文件最省的设计：省掉事件 ID 生成、去重、索引三件事，代价是事件不可单独寻址、不可原地更新。状态机用数据表 VALID_TRANSITIONS 而非散落 if，路由层一行 `new_state not in VALID_TRANSITIONS[...]` 就完成守卫，PATCH 的 409 语义免费获得。幂等 ID 放在 caller 侧（142 行）而非 server 生成，是对网络重试最便宜的防御。两处 open/forbid 对比值得学：入口元数据宽松（算法方自由），状态变更面严格白名单（防误改）。批判性看有两条：其一，`adjusted_params`（`schemas.py:46`）全仓无任何生产者，是为未来「参数调整」预留的死字段，消费方勿依赖；其二，Event.data 是无 schema dict，well-known 结构靠注释维系，若上游 LLM 服务改字段名（如 usage），schemas 层不报错，只能在 verl 消费端静默变 None。

## 六、新人提示

先读 13-26 行的 Event docstring，它是理解事件存储的钥匙。改状态机必须同步 VALID_TRANSITIONS 与 TERMINAL_STATES，终态写进完成日志后永远不可回滚——再迁移会 409。给 metadata 加字段不用动这里（extra=allow），给 status 加字段则要过 RolloutStatusPatch 的 forbid 关。延伸阅读：`agentlightning/server/routes/rollouts.py`（契约如何被校验）、`agentlightning/verl/agl_rollout_manager.py`（well-known 结构如何变成 triplet）、`agentlightning/controller/local_reconciler.py`（状态机迁移的发起现场）。
