# 05 深讲 verl/trainer.py 与 entrypoint.py：PPO 主循环接管层

## 一、角色定位

`agentlightning/verl/trainer.py` 的 `AgentLightningRayPPOTrainer` 继承 verl RayPPOTrainer（`trainer.py:96`），只把生成 rollout 这一环换成 Agent Lightning HTTP 通道，PPO 其余环节全复用父类。`agentlightning/verl/entrypoint.py` 的 `run_ppo`（`entrypoint.py:33`）是全部示例脚本的公共入口：起 Ray、组装 worker、实例化本 trainer 并 fit。

## 二、内部结构

模块工具：`_grpo_group_metrics`（`trainer.py:61`）数 GRPO 组并统计零方差组数；`_same_reward_uid_indices`（`trainer.py:78`）返回同 uid 且组内奖励一致的样本下标。

构造期硬校验异步约束：is_async 时 async_train_batch_size 必须大于 train_batch_size，否则 ValueError（`trainer.py:103-109`）。`_make_rollout_manager`（`trainer.py:135`）打包 local/k8s 配置与 hooks；`_rollout_replicas` 用 hasattr 探测 llm_server_manager，兼容 verl 0.8.0 前后布局（`trainer.py:150-153`）。`_pause_and_drain_gateway`（`trainer.py:167`）pause 后轮询 /proxy/state 至 inflight 清零；异步取数按 async_train_batch_size 减 carry-over 唯一 data_id 数补新样本（`trainer.py:265-272`），底层用缓冲 batch 切拼出任意 size。

`_rollout`（`trainer.py:361`）是核心桥：resume 副本与网关后按模式分派——异步走 AglAsyncRolloutManager 凑满 train_batch_size 个完成组、余组存回 carry-over（`trainer.py:376-385`）；同步等全部完成。结果交 RolloutAdapter 组 batch。收尾分叉：异步 pause+drain 网关、同步 abort 残余 vLLM 请求（`trainer.py:435-442`）。

`_train_step`：REMAX 显式 NotImplementedError（`trainer.py:480-481`）；uid 优先复用 data_id_list、否则每行新 uuid4，决定 GRPO 分组（`trainer.py:485-488`）；对齐 mini_batch 整数倍时优先丢零梯度样本——同奖励组先丢、不足随机补（`trainer.py:512-531`），丢空则整步跳过。优势开关 enable_rollout_level_advantage 走 rollout 级实现否则 verl 原生（`trainer.py:605-609`）；loss_mode 为 per_rollout_mean 时先按 rollout 归一化 advantages（`trainer.py:616-626`）；actor 更新后 update_weights(global_steps) 推新权重（`trainer.py:639`）。

`fit`（`trainer.py:645`）：load checkpoint 后、首轮 rollout 前先 update_weights 一次（`trainer.py:659-661`）；step 返回 None 只推进步号不训练。entrypoint 侧：run_ppo 断言数据集非空，把 per_rollout_loss.register_in_worker 设为 worker_process_setup_hook，使每个 Ray 进程注册自定义损失（`entrypoint.py:56-60`）；`_AglTaskRunner`（`entrypoint.py:75`）委托 verl TaskRunner 建 worker，processor 为 None 时 AutoProcessor 兜底——verl hf_processor 只认固定 VL 家族（`entrypoint.py:124-148`）；末尾构造 trainer、init_workers、fit（`entrypoint.py:157-171`）。

## 三、外部连接

trainer 被 entrypoint 导入实例化；run_ppo 被八个 examples 脚本消费（train_gsm8k_agent 等，图谱边可见）；`agentlightning/verl/config.yaml` 配置 trainer，默认 loss_mode=per_rollout_mean、enable_rollout_level_advantage=true。下游依赖同包四件：agl_rollout_manager、rollout_adapter、per_rollout_loss、rollout_level_advantage；上游是 client 与 hooks；verl 侧 import 集中在 verl.trainer.ppo.ray_trainer 与 metric 工具。

## 四、数据流

一步训练全程：fit 调 `_train_step` → 取数 → `_get_gen_batch` → `_rollout`：register_model 注册 vLLM 副本地址 → manager 建 rollouts 并轮询终态 → RolloutAdapter.get_train_data_batch 产出含 uid/rollout_id_list 的 DataProto → 回 `_train_step`：丢 is_drop 行与零方差行、sleep_replicas 释放 rollout 引擎 → old log prob/ref/critic → KL 与优势（rollout 级或原生）→ per-rollout 归一化 → update critic/actor → update_weights 以 global_steps 为版本推权重供下轮使用；推进共两处：fit 起点推 checkpoint、每步终点推增量。

## 五、设计决策

1. 继承而非 fork：只覆写 _rollout 与 fit，PPO 数学留给 verl；代价是四处 hasattr 兼容 verl 0.8.0 的 llm_server_manager 改名，版本漂移的维护税可见。
2. 异步约束前移构造期：carry-over 机制要求异步批严格更大，晚发现不如早炸（`trainer.py:103-109`）。
3. 丢样本面向梯度效率：对齐 mini_batch 倍数时先丢组内奖励零方差样本（`trainer.py:512-531`），它们在 GRPO 里不产生梯度，随机丢反而伤有效样本。
4. 收尾不对称：异步必须 pause+drain 网关（在途请求跨权重版本会拿到混合行为），同步直接 abort 残余请求（`trainer.py:435-442`）。
5. 可观测性取舍：零优势组数是常规指标（GRPO 塌缩早期信号）；per-rollout 的 wandb Table 被有意禁用，注释明说一 rollout 一行太大太慢（`trainer.py:220-222`）。
6. 损失注册进每个 Ray worker 进程（`entrypoint.py:56-60`）：registry 是进程级状态，漏注册在 actor 更新时报未知 loss_mode。

## 六、新人提示

- 默认已是 per_rollout_mean + rollout 级优势，要跑"最接近原生 verl"需显式关两个开关。
- 开异步先设 async_train_batch_size > train_batch_size，否则构造期报错。
- uid 语义：data_id_list 相同即同 GRPO 组；rollout_id_list 相同即同 rollout 拆出的多行。
- REMAX 不可用；bypass_mode 依赖 rollout_log_probs 全有限否则 RuntimeError；排错可搜 print，阶段转换都有打印。
- 延伸阅读：06 篇的 agl_rollout_manager 与 rollout_adapter 是 _rollout 的下半场；verl 的 ray_trainer.py 是被继承的底座。
