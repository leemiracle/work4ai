# explain-06 · 同步/异步 PPO 训练器与 ppo_utils（图谱层「同步/异步 PPO 训练器」＋「PPO 工具 ppo_utils」）

覆盖文件：`openrlhf/trainer/ppo_trainer.py`（599 行）、`ppo_trainer_async.py`（353 行）；`openrlhf/trainer/ppo_utils/__init__.py`（17 行）、`experience.py`（283 行）、`experience_maker.py`（421 行）、`samples_generator.py`（310 行）、`replay_buffer.py`（177 行）、`kl_controller.py`（29 行）、`length_penalty.py`（153 行）。

## 1 角色定位

PPO 训练层是 RLHF 主循环的**编排侧**：`BasePPOTrainer`（`openrlhf/trainer/ppo_trainer.py:148`，docstring `:149`「Training-side base class: model orchestration, logging/eval, PPO steps」）承担模型编排、日志与步进；同步实现 `PPOTrainer`（`:449-450`，@ray.remote）自述支持 **PPO / REINFORCE++ / GRPO / RLOO 及其变体**（docstring `:452`，「Single Controller with Multiple ActorGroups」）；异步线（`ppo_trainer_async.py`）把生成与训练拆成两个子 actor。ppo_utils 是这条线的完整工具箱：Experience 数据结构、经验制造器、样本生成器、回放缓冲、KL 控制器与长度惩罚。

## 2 内部结构

**ppo_trainer.py**：模块层共享函数 `prepare_datasets`（`:26`，blending_datasets→PromptDataset→dataloader）与 `compute_eval_metrics`（`:82`，pass@k 指标，docstring `:85`「Shared by both sync and async evaluation paths」）。BasePPOTrainer 的关键方法：`fit`（`:210`，基类抛 NotImplementedError）、`train_step`（`:213`，把 rollout 变经验再训）、`ppo_train`（`:266`，critic＋actor 一步，`:271-272` 决定是否跑 critic/actor——actor 可前 freezing_steps 轮冻结）；`_run_sleep`（`:274-276`，sleep 模式「reload→fit→offload」三段省显存）；`broadcast_to_vllm`（`:300`，docstring `:301-310` 是 sleep 模式的细粒度方案：**只唤醒权重不唤醒 KV cache** 再广播，降低同步期峰值显存）；`_detect_eval_metric_key`（`:321`，自动挑 `eval_*_pass1` 做 best 指标 `:330-334`）；`save_best_checkpoint`（`:337`）；`_compute_rollout_stats`（`:416`，动态批切分前的真值统计）；`init_checkpoint_states`（`:433`）。`PPOTrainer`（`:450`）实现 `get_max_steps`（`:500`）、`fit`（`:503`，先 restore best checkpoint state `:504-505`）、`evaluate`（`:582`）。

**ppo_trainer_async.py** 四个类：`VLLMLock`（`:19-20`，@ray.remote(num_cpus=0)，docstring `:21-25`「Ensures generation and weight broadcast do not overlap on the same vLLM engines」——asyncio.Lock 的 Ray 化，`acquire` `:30`/`release` `:33`）；`GenerateSamplesActor`（`:37-38`）的 `fit`（`:100-107`，episode 循环＋`rollout_slots.get(block=True)` 背压，`:108-110` 注释：slot token 携带 trainer 最新 global_step 供 eval 对时）；`TrainingActor(BasePPOTrainer)`（`:167-168`）的 `fit`（`:202-206`，`rollout_queue.get(block=True)` 消费）与 `broadcast_to_vllm`（`:255-259`，先拿锁、partial_rollout 时 `pause_generation`）；`PPOTrainerAsync`（`:268-269`）只做编排，`fit`（`:327-329`）远程初始化 checkpoint state 后拉起两个子 actor。

**Experience**（`experience.py:29`）：自研 `tensor_field()`（`:10-13`，往 dataclass metadata 塞 `tensor_role=step|episode`）给字段分双档——step 级 (B,T)/(B,A)（sequences/action_mask 等）与 episode 级 (B,)（rewards/scores/response_length/truncated/total_length，`:57-61`，scores 专供动态过滤）；类方法 `is_step_tensor_field`/`is_episode_tensor_field`（`:72/:77`）；`to_device`（`:82`）/`pin_memory`；批操作四件：`_merge_item`（`:103`，递归合并）→ `concat_experiences`（`:132`）/`split_experience_batch`（`:164`）/`make_experience_batch`（`:199`，packing 分支）；`remove_padding_in_sequences`（`:236`，flip+argmax 找右 pad）；`balance_experiences`（`:250`，长短片交织均衡 DP rank）。

**RemoteExperienceMaker**（`experience_maker.py:19`，`__init__` `:20-42` 持 actor/critic/reward/initial 四个 RayActorGroup）：`make_experience_batch`（`:80`）三段流水——`split_rollout_samples`（`:44`，标 index 后切）→ 逐微批 `make_experience`（`:113`）→ 合并；`_dispatch_forward`（`:100`，`async_run_method_batch` 异步派发＋可选 sync＋empty_cache）；`_flatten_results`（`:108-110`，`[::duplicate_factor]` 去重 ring_attn/tp 副本）；`compute_advantages_and_returns`（`:238`，docstring `:242`：奖励惩罚与组统计至少 FP32）；优势估计分派（`:268-275`）：`rloo`（baseline=leave-one-out 均值 `:268-270`）、`reinforce_baseline`/`dr_grpo`（减组均值 `:271-272`）、`group_norm`（组标准化 `:273-274`）、`flash_reinforce`（全 rollout 批均值 baseline `:275-276`）；`get_advantages_and_returns`（`:343`，GAE）与 `get_cumulative_returns`（`:390`，无 critic 的折扣回报）。

**SamplesGenerator**（`samples_generator.py:40`，docstring `:41`「Stateless sample generator」）：`generate_samples`（`:89`，docstring `:90-93`：vllm_generate_batch_size > rollout_batch_size 时一次 vLLM 调用产多步样本，多余存 `_sample_buffer`）；`_dispatch_prompts_to_vllm`（`:195`）用 **engine_heap 最小堆按 pending_counts 做负载均衡**（`:213-214`）；`generate_eval_samples`（`:61`）；`_generate_vllm`（`:140`）；`_process_response_into_experience`（`:243`）。模块级 `_collect_prompt_batch`（`:16`）抽 prompt 并报告 dataloader 耗尽。

**NaiveReplayBuffer**（`replay_buffer.py:17`）：`append`（`:50`）/`clear`（`:61`）/`sample`（`:65`）/`collate_fn`（`:85`）；核心 `setup_dynamic_batch`（`:91`）跨 DP 三次 all_reduce（MIN `:105` 对齐最小 items 数 / MAX `:130` / SUM `:161`）后借 seqlen 均衡分桶，产出四张预算表（`:174-177`：dynamic_sample_loss_scale / dynamic_batch_num_tokens / dynamic_global_batch_size / dynamic_optimizer_step）。

**kl_controller.py 两类**：`AdaptiveKLController`（`:4`，docstring 引 arXiv:1909.08593；`update` `:15-19`：proportional_error=clip(current/target−1, ±0.2)，value 按步数/视界比例乘性调整）；`FixedKLController`（`:22`，`update` `:28-29` 是 pass）。**length_penalty.py**：module docstring `:1-7` 两类——DAPO Overlong（response 超阈值惩罚，`apply_overlong_penalty` `:16`）与 ProRL Stop Properly（finish_reason=="length" 的截断惩罚，`apply_stop_properly_penalty` `:61`）；总入口 `apply_length_penalties`（`:109`，docstring `:113-117`：两类可同时开）。

## 3 外部连接

- **上游**：`cli/train_ppo_ray.py:145-148` 按.async）二选一导入同步/异步训练器，`:151` `PPOTrainer.remote(...)` 实例化；四组 RayActorGroup 从入口传入。
- **训练执行侧**：`ppo_train`（`:266`）调 `actor_model_group.async_run_method("fit")`——真正训模型的是 `ppo_actor.py` 的 ActorPPOTrainer（explain-07）；critic 同理。
- **权重同步出口**：`broadcast_to_vllm`（`:300`/async `:255`）→ `ppo_actor.py:409` 的进程侧实现 → vLLM 引擎。
- **ppo_utils 的消费面**：`ppo_utils/__init__.py:1-5` 再导出 Experience 族与 KL 控制器；`ppo_actor.py`/`ppo_critic.py` import NaiveReplayBuffer；`experience_maker` 依赖 `models/utils.py` 的 compute_approx_kl/compute_reward（奖励整形）与 `vlm_utils`（多模态经验）。
- **异步三件的协作对象**：GenerateSamplesActor 持 SamplesGenerator；TrainingActor 持训练组；PPOTrainerAsync 建 Queue 与 rollout_slots 信号量串联两者，VLLMLock 被 TrainingActor 的 broadcast（`:257`）与生成侧共同遵守。
- **长度惩罚/KL 的接线**：`compute_advantages_and_returns`（`:238`）内调 apply_length_penalties 与 kl_controller.update——两者都作用在奖励整形阶段。

## 4 数据流

同步一步的完整数据流：

1. **取 prompt**：`_collect_prompt_batch`（`samples_generator.py:16`）从 dataloader 抽训练批大小的 prompt；
2. **生成**：`_dispatch_prompts_to_vllm`（`:195`）按堆均衡分发到各 vLLM 引擎 → `_process_response_into_experience`（`:243`）把响应包成单样本 Experience（Agent 线则由 AgentExecutor 走多轮循环，见 explain-08）；
3. **成批**：`split_rollout_samples`（`experience_maker.py:44`）按 micro_rollout_batch_size 切片；
4. **四路 forward**：`make_experience`（`:113`）经 `_dispatch_forward`（`:100`）并行拿 actor logprobs/critic values/RM rewards/initial model logprobs；
5. **奖励整形＋优势**：`compute_advantages_and_returns`（`:238`）——长度惩罚→KL 惩罚（compute_reward）→按 estimator 分派（`:268-275`）；
6. **回放**：`NaiveReplayBuffer.append`（`replay_buffer.py:50`）＋动态批预算（`:91`）；
7. **训练**：`ppo_train`（`ppo_trainer.py:266`）→ 进程侧 training_step（PolicyLoss/ValueLoss）；
8. **回写**：`broadcast_to_vllm`（`:300`）把新权重推回引擎——同步线串行执行这 8 步，下一轮从 1 开始。

异步线把 2-3（生成）与 4-8（训练）放进两个 actor 并行：生成侧受 `rollout_slots` 信号量背压（`ppo_trainer_async.py:108-110`），训练侧从 `rollout_queue` 消费（`:205-206`）；权重广播前必须 `vllm_lock.acquire`（`:257`）——对应 README.md:738 的「Highest throughput」档与 README.md:685-686 的稳定性 WARNING。

## 5 设计决策

- **算法变体＝优势估计器组合**：PPO/REINFORCE++/GRPO/RLOO 不做四个训练器，而是一个 PPOTrainer＋estimator 分派（`experience_maker.py:268-275`）＋critic 可选（`ppo_trainer.py:271`：无 critic 走 `get_cumulative_returns` `:390`）——「组合配置而非新类」是 FlashREINFORCE（README.md:58）也是这么进的仓。
- **同步/异步共享 BasePPOTrainer**：编排、日志、best checkpoint、eval 指标全部在基类（`:148-447`），两个实现只覆盖 fit 与广播细节——评测口径天然一致（`compute_eval_metrics` `:82` 双方共用）。
- **VLLMLock 用 num_cpus=0 的 Ray actor**（`ppo_trainer_async.py:19`）：跨进程互斥没法用线程锁，起一个零资源 actor 持 asyncio.Lock 是 Ray 惯用法；docstring 把不变量写死（`:21-25`「every sample in a batch is generated with consistent weights」）。
- **tensor_field 双档语义**（`experience.py:10-13`）：split/merge 操作要区分「能按 batch 维切的 step 张量」与「不能切的 episode 标量」——用 dataclass metadata 而非两套类，保持一个 Experience 走全程。
- **动态批三次 all_reduce 的 MIN 对齐**（`replay_buffer.py:105`）：各 DP rank 样本数不齐时按最少者对齐再分桶——预算表（`:174-177`）让 loss 归一（loss_utils）与优化器步进（dynamic_optimizer_step）用同一套真值。
- **堆做引擎负载均衡**（`samples_generator.py:213-214`）：多 vLLM 引擎时长短请求分布不均，按 pending_counts 最小堆分发＋预分配（`:216` 注释）——比 round-robin 抗尾延迟。
- **长度惩罚两类可叠加**（`length_penalty.py:117`）：DAPO Overlong 管超长、ProRL Stop 管「该停不停」，语义正交所以同时开。

## 6 新人提示

- 读同步主循环从 `PPOTrainer.fit`（`:503`）进，跟一次 `train_step`（`:213`）的全链路（上面 §4 的 8 步），异步线再对照三 actor 的 Queue/信号量接线（`ppo_trainer_async.py:100-110` vs `:202-206`）。
- 调算法就调 estimator：`--algo.advantage.estimator rloo|reinforce_baseline|dr_grpo|group_norm|flash_reinforce|gae`（分派在 `experience_maker.py:268-275` 与 `:325`）；critic-free（REINFORCE 系）不建 Critic 组即可。
- 理解「off-policy 程度」的三个旋钮：`--train.async_queue_size`（README.md:738，队列越大越 off-policy）、partial_rollout（README.md:739，权重混合）、sleep 档（`:300-310` 的细粒度唤醒）。
- Experience 加新字段必须用 `tensor_field("step"|"episode")`（`experience.py:10`）声明档位——用裸 `field()` 会让 split/merge 静默错切。
- 动态批数值对不上先查四张预算表（`replay_buffer.py:174-177`）与 loss_utils 的 `/gas` 补偿是否用同一 batch_num_tokens。
- 改 KL 行为看 `kl_controller.py`（29 行，5 分钟读完）——adaptive 的 ±0.2 clip 与 horizon 语义直接抄自 Ziegler 论文（`:6-7`）。
- best checkpoint 不跟踪任何指标时 `save_best_checkpoint` 是 no-op（`:340` docstring），别在 `--ckpt` 目录里找 best 子目录。
