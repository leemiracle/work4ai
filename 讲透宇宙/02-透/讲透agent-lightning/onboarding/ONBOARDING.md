# Agent Lightning ONBOARDING（microsoft/agent-lightning）

> 图谱基线：495 节点 / 773 边 / 16 层 / 16 步 tour，commit `218f1f7c`，fingerprints 140 文件。
> 本文档全部行号锚以该 commit 源码核实。仓库本地路径 `/usr-data/data2/repos/agent-repos/repo/agent-lightning`。

## 1. 项目定位：一句话与坐标

Agent Lightning 是微软开源的 **RL 驱动 agent 训练框架**：把"任意第三方 agent 代码"当作环境，把 agent 的全部 LLM 调用强制过一道可插拔网关，从而在不改 agent 内部实现的前提下采集轨迹与 logprob，喂给 verl 上的 GRPO/PPO 类算法做 RL 训练。论文为 Agent Lightning (arXiv 2610.04670)。一句话心智模型：**环境自由写、流量必经网关、算法挂在 verl**。

与同类框架的差别：它不提供 agent 循环本体，而是提供"训练平面 + 服务平面 + 控制平面"三件套；agent 只需用 httpx 客户端上报事件（`agentlightning/client.py:20` `AgentLightningAsyncClient`），训练算法线完全落在 `agentlightning/verl/`。

## 2. 总体架构：三平面骨架

图谱 16 层按依赖自底向上可折叠成三个平面：

- **服务平面（L05/L06）**：FastAPI 网关 = rollout 编排 API + 内存 store + LLM 代理 + 事件通道。入口装配在 `agentlightning/server/app.py:53` `create_app`：lifespan 挂 `ProxyRouter` 与共享 `httpx.AsyncClient`（timeout 300s），路由按 `/api`（rollouts/events/models）与代理面（proxy/management_router）分组挂载。
- **控制平面（L07）**：controller 轮询调和——把 QUEUING 状态的 rollout 变成执行单元。双实现：`agentlightning/controller/local_reconciler.py:94` `LocalReconciler`（短命 Python 子进程池）与 `agentlightning/controller/k8s_reconciler.py:104` `K8sReconciler`（K8s Job，`build_job_spec` 在 `k8s_reconciler.py:43` 从 job-template 渲染）。
- **训练平面（L08/L09）**：`agentlightning/verl/trainer.py:96` `AgentLightningRayPPOTrainer` 继承 verl `RayPPOTrainer`，经 `agl_rollout_manager.py` 的 Agl(Sync/Async)RolloutManager 驱动 rollout，`rollout_adapter.py`/`per_rollout_loss.py`/`rollout_level_advantage.py` 完成轨迹→样本对齐与逐 rollout 算法。

环境（L10-L13）在 `examples/` 七族：calc_x（教学）、gsm8k、multimodal_qa、science_world、llm-in-sandbox、search_r1、swe_smith——每族都是"agent 代码 + train 脚本 + 可选检索/沙箱服务"的自包含样例。

## 3. 核心数据模型：Event 与 Rollout 状态机

`agentlightning/schemas.py` 是全系统通用语言（L02 层）：

- **Event**（`schemas.py:13`）：事件流按插入顺序存储，**位置即身份，无独立事件 ID**；仅两种事件类型有结构约束——`model_request`（`ModelRequestData`，`schemas.py:36`，由网关在每次代理调用自动生成）与 `reward`（`RewardData`，`schemas.py:56`，标量 value 必填）；其余类型全是不透明透传。
- **Rollout**（`schemas.py:175`）：工作单元 = input + is_train + config + metadata + status。状态机 `RolloutState`（`schemas.py:77`）QUEUING→RUNNING→SUCCEEDED/FAILED，合法转移表 `VALID_TRANSITIONS`（`schemas.py:87`）由 Store 强制，终态不可出。
- **幂等创建**：`RolloutCreate.rollout_id`（`schemas.py:143` 注释）允许调用方自带 id 重试不重复。
- 尝试（attempt）用 `DEFAULT_ATTEMPT_ID = "0"`（`schemas.py:102`）；事件按 (rollout_id, attempt_id) 二级分组。

## 4. 服务平面：store 无锁模型与 LLM 代理

**并发约定是全框架最反直觉的一处**：`agentlightning/server/store.py:3` 明言"in-memory, single-threaded, no locks, plain dict/list"——三个模块级 dict（`_rollouts`/`_events`/`_models`）在事件循环单线程上被路由直接改写。理解了这一点，所有路由不需要锁的实现才成立。

LLM 代理是训练闭环的咽喉（`agentlightning/server/proxy.py`）：

- **选服策略**：`ProxyRouter.select_server`（`proxy.py:52`）按 `rollout_id` 的 SHA256 哈希把每个 rollout **钉住**一个 endpoint——排序稳定 + 确定性哈希，动机是前缀缓存（prefix cache）复用。
- **参数改写**：`prepare_body`（`proxy.py:62`）train 模式强制 `return_token_ids: True` + 可配 `logprobs`（默认开，`proxy.py:46`），train/val 各自温度来自 `config/server.yaml`——这是训练侧能拿到 token 级 logprob 的根基。
- **重试与熔断**：上游最多 6 次尝试（`proxy.py:27`），可重试状态码 408/409/429/5xx（`proxy.py:28,194`），指数退避 0.5s 起 cap 8s 加 ±25% 抖动（`proxy.py:198`）。全局暂停阀 `ProxyPauseState`（`proxy.py:85`）让 `/pause` 直接对在途请求回 429+Retry-After（`forward_request`，`proxy.py:104-113`）——训练切权重时冻结采样流的开关。
- **自动落事件**：每次代理调用经 `_capture_event`（`proxy.py:208`）写入 model_request 事件，含 latency/http_status/retry_count/usage。

事件查询侧（`agentlightning/server/routes/events.py`）把 model_request 修剪成训练三元组：`_trim_model_request`（`events.py:100`）抽 prompt/response token ids 与 logprob，`_extract_choice_log_probs`（`events.py:62`）对畸形数据永不 raise 只回 None（训练桥接丢弃样本而非 500），`_dedupe_model_requests_by_prompt_token_ids` 按 prompt token 序列去重重复请求。

## 5. 控制平面：同构调和循环

两个 reconciler 共享"轮询 QUEUING→spawn→回收终态→回写 Store"的循环骨架，只是执行单元不同：

- Local：`_reconcile_once`（`local_reconciler.py:137`）+ `_spawn_for`（`local_reconciler.py:213`）。子进程入口 `_run_local_reconciler_worker`（`local_reconciler.py:35`）支持 `module:Class` 与 `module.Class` 两种 agent_class 写法，动态导入后调用 `.run()`（同步/异步皆可）。任务输入经 `_build_env_from_map`（`local_reconciler.py:63`）+ `_resolve_input_path`（`local_reconciler.py:77`）以 `input.x.y` JSONPath 风格注入环境变量。原生 Windows 直接 raise（`local_reconciler.py:112`，HEAD commit `218f1f7` 即此 fail-fast 修复）。
- K8s：`build_job_name`/`build_job_spec`（`k8s_reconciler.py:38/43`）从 job-template 渲染 Job；`K8sReconciler._reconcile_once`（`k8s_reconciler.py:161`）调和循环。

rollout 的运行配置二选一：`RolloutLocalConfig`（agent_class+env_map）或 `RolloutK8sConfig`（job_template）（`schemas.py:105-116`）。

## 6. 训练平面：verl 算法线

- **主循环**：`AgentLightningRayPPOTrainer.fit`（`trainer.py:645`）内 `update_weights`（`trainer.py:638/661`）推进权重版本；同步/异步由 `agentlightning.async_rollout.enabled` 决定，异步要求 `async_train_batch_size > train_batch_size`（构造期硬校验，`trainer.py:103-109`）。`run_ppo`（`entrypoint.py`）是 CLI 入口。
- **rollout 桥**：`AglRolloutManager.enqueue_and_wait_until_completed`（`agl_rollout_manager.py:517`，同步）与 `AglAsyncRolloutManager.enqueue_and_wait_until_group_completed`（`agl_rollout_manager.py:573`，组完成语义）。结果载体 `CompletedRollout`（`agl_rollout_manager.py:67`）携带 triplets/events/error_message；`Triplet`（`agl_rollout_manager.py:41`）是"prompt-response-reward 一轮"，多模态补丁对齐 image_urls（`agl_rollout_manager.py:49` 注释）。
- **两个算法创新点**：
  1. `per_rollout_mean` 损失（`per_rollout_loss.py:44` `@register_policy_loss`）：`normalize_advantages_by_rollout`（`per_rollout_loss.py:16`）把每行优势除以"该 rollout 总 token 数×批内 rollout 数"——让长短轨迹、多次 LLM 调用的 rollout 在损失里等权，而非被 token 数加权。双向 clip（clip_ratio_low/high）与 clip_ratio_c 下界截断（`per_rollout_loss.py:63-77`）。
  2. `compute_rollout_level_advantage`（`rollout_level_advantage.py:15`）：每个 rollout 只取代表行算一次优势（GRPO 按 uid 分组），再 `_broadcast_rollout_scalars`（`rollout_level_advantage.py:152`）广播回该 rollout 全部三元组行——同 rollout 内奖励必须一致否则 raise（`_validate_same_reward`，`rollout_level_advantage.py:120`）。
- **轨迹对齐**：`RolloutAdapter` 把三元组 token 序列左右填充对齐成 verl 批（`get_left_padded_ids_and_attention_mask`，`rollout_adapter.py`）；轨迹错配上传 wandb 留证（`_upload_trace_merge_mismatches_to_wandb`）。

## 7. 环境族与扩展方式

七族环境（`examples/`）都遵循同一三件套模板——读懂 calc_x 等于读懂全部：

- **agent**：`examples/calc_x/calc_agent.py:18` `class Agent`，一个自由的 async `run()` 循环，中间随意调 LLM（走网关）。
- **评测**：`examples/calc_x/eval_utils.py:72` `evaluate` / `:36` `float_eval` 做奖励判定（返回 0/1 标量）。
- **train 脚本**：`examples/calc_x/train_calc_agent.py` 的 `verl_default_config`（`:13`）+ `build_config`（`:103`）+ `train`（`:152`）+ `main`（`:196`）四函数模式，各族同构。

进阶族：search_r1（工具调用循环 `search_r1_agent.py` + 自带 DenseRetriever 检索服务 `retrieval_server.py` + EM/SubEM 奖励 `qa_em.py`）；swe_smith（git 沙箱软件工程环境，`smith_agent.py:715` `run_agent_loop`，带反作弊护栏 `_forbidden_action`（`:253` 阻止 agent 读 git 元数据作弊）、`relocate_git`（`:512`）、长度惩罚奖励 `length_penalized_reward`（`:656`），以及 FSDP/Megatron 双训练入口）。

新增自己的环境 = 写 agent + 奖励函数 + train 脚本三件套，不需要动框架本体。

## 8. 新人上路

1. **先跑通教学样例**：`docs/01-quick-start.md` → `examples/calc_x/run_local.sh`（本地模式，无需 K8s）。
2. **读代码顺序建议**（图谱 tour 16 步已编排）：schemas → client/hooks → server/app → routes/rollouts+store → proxy → events → controller → verl 线 → calc_x → 进阶族。
3. **测试**：`tests/` 四区（controller/server/verl/examples）。`tests/examples/test_swe_smith_agent.py` 23 个用例是理解沙箱护栏行为的最好材料。
4. **CI**：`.github/workflows/tests.yml` 五步（lint/typecheck/test/package/docs）；发布走 `pypi-release.yml`/`pypi-nightly.yml`；`skills.yml` 校验 `skills/agent-lightning/SKILL.md` 技能卡（Claude 技能发布线）。
5. **三个必知约定**：store 单线程无锁（改动服务端先想事件循环）；事件位置即身份（别给 Event 加 ID）；`logprobs` 由网关在 train 模式强制注入（别在 agent 侧自己开）。
6. **文档站**：`mkdocs.yml` + `docs/`，三大配置专题（trainer `20-`/gateway `25-`/controller `30-`）与异步训练专题（`35-`）是配置排查首选。

---

### 附：一页速查

| 平面 | 入口 | 关键文件 |
|---|---|---|
| 服务 | `python -m agentlightning.server` | `server/app.py` `store.py` `proxy.py` `routes/*` |
| 控制 | `python -m agentlightning.controller` | `controller/local_reconciler.py` `k8s_reconciler.py` |
| 训练 | `run_ppo` | `verl/trainer.py` `agl_rollout_manager.py` `per_rollout_loss.py` `rollout_level_advantage.py` |
| 环境 | `examples/<name>/train_*.py` | 七族，calc_x 是模板 |

（全文约 4200 汉字，含行号锚 40+ 处，均经源码核实。）
