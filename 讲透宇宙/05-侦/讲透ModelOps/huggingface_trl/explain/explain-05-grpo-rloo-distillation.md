# explain-05 · GRPO 主力训练器与 RLOO／在线蒸馏（图谱层 7，6 文件）

## 1. 角色定位

在线强化学习与蒸馏的本体：`GRPOTrainer`（3315 行，包内最大的 Python 源文件）＋`GRPOConfig`（79 字段）、`RLOOTrainer`（REINFORCE Leave-One-Out）、`DistillationTrainer`（在线 GKD 蒸馏）。与层 6 的本质区别是**训练数据由自己生成**——每个生成窗口重采样一批 completion、打分、算优势、更新，prompt 数据集只是种子。GRPO 也是两条扩展轴的宿主：工具调用（`tools` 参数与 `parse_response` 回环）与环境交互（工厂类型别名 `EnvironmentFactory`，指向 `_SupportsReset` Protocol）；实验族里 `MiniLLMTrainer`、`GMPOTrainer` 直接继承 `GRPOTrainer`，`ServerDistillationTrainer` 继承 `DistillationTrainer`，`iw_opd` 则是重构前 DistillationTrainer 的冻结快照。

## 2. 内部结构

**`GRPOConfig`（1158 行）**：类体 AST 现数 79 个字段；`__post_init__` 12 段校验＝10 个 raise＋2 个弃用迁移 warning（`trl/trainer/grpo_config.py:1043-1158`）。最硬的两条：`auto_find_batch_size` 直接拒绝——OOM 减半批尺寸会破坏「生成批必须含完整 prompt 组」的不变量（`trl/trainer/grpo_config.py:1076-1081`）；`generation_batch_size` 与 `steps_per_generation` 三态互斥（都缺省→steps＝梯度累积数；只给 batch→须被全局批整除后反推 steps；只给 steps→乘出 batch；都给→raise，`trl/trainer/grpo_config.py:1085-1103`）。`scale_rewards` 默认 `"group"`（`trl/trainer/grpo_config.py:785`）。

**`GRPOTrainer` 模块级协议**：`RewardFunc = str | PreTrainedModel | Callable[..., list[float | None]]`（`trl/trainer/grpo_trainer.py:124`）、`RolloutFunc` 必须返回含 `{prompt_ids, completion_ids, logprobs}` 三键的 dict（`trl/trainer/grpo_trainer.py:126-129`，缺键的校验在 `_generate` 的 `trl/trainer/grpo_trainer.py:2124-2128`）、`_SupportsReset` Protocol 只要求一个 `reset`（`trl/trainer/grpo_trainer.py:132-133`）、`EnvironmentFactory = Callable[[], _SupportsReset]`（`trl/trainer/grpo_trainer.py:136`）。

**`__init__`（883 行）的关键防线**：`lm_head` 挂 PEFT adapter 即 raise——logps 直接乘 `lm_head.weight`，adapter 永不被训（`trl/trainer/grpo_trainer.py:797-804`）；PEFT＋ZeRO-3＋梯度检查点强制 `use_reentrant=True`（`trl/trainer/grpo_trainer.py:475-489`）；环境自带 `get_reward` 会被包装成额外奖励函数、无任何奖励源即 raise（`trl/trainer/grpo_trainer.py:667-701`）；连续批生成要求 transformers>=5.8.0 且 `max_memory_percent` 默认压到 0.5（transformers 默认 0.9，`trl/trainer/grpo_trainer.py:756-768`）；`super().__init__` 传 `data_collator=identity` 与占位 `compute_loss_func` 绕开 Trainer 的梯度累积自动缩放（`trl/trainer/grpo_trainer.py:922-937`）。

**生成调度**：`_prepare_inputs` 里 `generate_every = steps_per_generation × num_iterations`，只有 `_step % generate_every == 0` 或缓冲空才重新生成，本步从 `_buffered_inputs[_step % steps_per_generation]` 取（`trl/trainer/grpo_trainer.py:1462-1491`）。`_generate_and_score_completions`（616 行）负责打分全链：vLLM 重要性采样校正四模式（`truncate` 走 clamp、`mask` 走区间外 `masked_fill(0.0)`，`trl/trainer/grpo_trainer.py:2587-2614`）、ref logps 三路（独立 ref 模型／PEFT `"ref"` adapter／`beta==0` 跳过，`trl/trainer/grpo_trainer.py:2617-2646`）、不可评分行置 NaN 的 `unscorable_mask`（`trl/trainer/grpo_trainer.py:2667-2675`）。**`old_per_token_logps` 的真实判据**是「梯度累积步数不被生成窗口整除、或 vLLM 开了重要性采样校正才算」（`trl/trainer/grpo_trainer.py:2549-2564`）——`_compute_loss` 处的源码注释写了另一套条件（`trl/trainer/grpo_trainer.py:2971-2975`），两者不等价，以 `if` 行为准。

**`_compute_loss`（271 行）**：八种 `loss_type`（cispo／grpo／bnpo／dr_grpo／dapo／luspo／sapo／vespo，`trl/trainer/grpo_trainer.py:3020-3047`）；归一化分家（`trl/trainer/grpo_trainer.py:3063-3095`）——grpo／sapo 按序列均值÷梯度累积、bnpo 全局 token 均值、dr_grpo 除以 batch×max_completion_length、cispo／dapo／vespo 用 `num_items_in_batch/num_processes × grad_accum/steps_per_generation`、luspo 序列求和再均值。熵奖励块（`trl/trainer/grpo_trainer.py:3097-3156`）带自适应门控（`_last_world_entropy <= entropy_target` 才施加），系数在 `sync_gradients` 边界跨 rank reduce 后按方向 ±`entropy_coef_delta` 钳在 [min,max]，状态存 `entropy_ctrl_state.json` 可跨断点续训（`trl/trainer/grpo_trainer.py:3294-3315`）。

**RLOO**：`class RLOOTrainer(_BaseTrainer)`（`trl/trainer/rloo_trainer.py:110`，论文 2402.14740）。与 GRPO 的 KL 处理**有意分歧**：RLOO 用一阶 log 比率 `old − ref` 估逐 token KL（可为负），把 KL 当奖励惩罚——逐序列求和再从 rewards 里减（`trl/trainer/rloo_trainer.py:1594-1604`）；GRPO 用 Schulman 近似（恒非负）加在逐 token 损失上。leave-one-out 基线只在可评分兄弟上求均值：`(nansum(grouped) − self) / (scorable_count − 1)`，单可评分组的 0/0 与不可评分行都由 `nan_to_num` 归零（基线 `trl/trainer/rloo_trainer.py:1613-1623`，归零在 `trl/trainer/rloo_trainer.py:1629-1630`）。配置层拒绝 cp／sp 序列维并行、拒绝 `auto_find_batch_size`（同样护「生成批含完整 prompt 组」）、`num_generations < 2` 抛错（`trl/trainer/rloo_config.py:626-644`、`trl/trainer/rloo_config.py:687-691`）。

**Distillation**：`class DistillationTrainer(_BaseTrainer)`（`trl/trainer/distillation_trainer.py:294`）。分块投影 `_CHUNKED_LM_HEAD_CHUNK_SIZE = 256`（与 `trl/trainer/sft_trainer.py:88` 同名常量），教师 logits 在 `no_grad` 下投影——教师参数从未被 `prepare_model` 冻结，全靠不建 autograd 图（`trl/trainer/distillation_trainer.py:102-158`）。广义 JSD 的参数序注释值得背下来：`F.kl_div(input, target)` 算的是 `target·(log target − input)`，与论文所写 KL 的参数序**相反**（`trl/trainer/distillation_trainer.py:140-143`）。`compute_loss` 不用 transformers 按原始 labels 预算的 `num_items_in_batch`，改用生成补全的 token 计数并除以 `num_processes` 补偿 DDP 梯度平均（`trl/trainer/distillation_trainer.py:1804-1829`）。

## 3. 外部连接

- 三家都消费层 4 的 `DistributedBackend`（`trl/trainer/grpo_trainer.py:1117`、`trl/trainer/rloo_trainer.py:755`、`trl/trainer/distillation_trainer.py:719`）与层 8 的 vLLM 后端。
- `parse_response` 回环接层 3 的 `trl/chat_template_utils.py`；`_get_tool_suffix_ids` 在 GRPO 与 Distillation 两家逐行相同（51 行零差异，diff 实证）；`training_step` 在 GRPO／RLOO／Distillation 三家逐行相同——代码复制宪法的直接物证。
- GRPO 的 `_tokenize_prompts` 比 RLOO 版多 34 行，全在 VLM content blocks 归一与 per-environment tools 分支（`trl/trainer/grpo_trainer.py:1650-1652` 还绕开了 Llama 对 `tools=[]` 也渲染工具锅炉的上游 bug）。
- 下游实验族：`MiniLLMTrainer`／`GMPOTrainer` 继承 GRPO 只覆写损失侧；`ServerDistillationTrainer` 继承 Distillation 但把基类删掉的三件套以模块级副本隔离（issue #6449）。

## 4. 数据流

prompt 数据集 → `_tokenize_prompts`（模板＋工具注入）→ 到生成窗口时 `_generate`（vLLM／transformers 连续批／常规 generate 三后端之一，`RolloutFunc` 可整体替换）→ completions → 奖励函数群（str 走 Hub 远程 reward model、PreTrainedModel 本地打分、callable 自定义；环境自带 `get_reward` 再并一路）→ advantage 归一（group std／batch／none）→ `_compute_loss`（重要性比率×八种损失分支＋KL（GRPO）或奖励惩罚（RLOO））→ 梯度累积窗口结束才触发下一次生成。蒸馏线则是：学生生成 → 教师 logits（no_grad 分块投影）→ 广义 JSD／前向／逆向 KL → 学生更新。

## 5. 设计决策

- **生成批完整性高于自动救火**：`auto_find_batch_size` 在 GRPO 与 RLOO 都被显式拒绝——宁可让用户手动 OOM 调参，也不允许半组 prompt 参与优势计算（组基线会错）。
- **注释与代码判据打架时以 `if` 为准**：`old_per_token_logps` 一处是仓内「注释不能尽信」的最强样本，转述必须回到判据行。
- **KL 的两种用法是论文级分歧而非实现漂移**：RLOO 注释明说与 GRPO 的差异是有意的（`trl/trainer/rloo_trainer.py:1597-1599`），引用时别当不一致 bug 报。
- **熵控制做成自适应闭环**：门控＋方向性步进＋checkpoint 持久化，把「防熵塌缩」从超参变成控制器——GRPO 独有的机制密度。
- **教师不冻结靠 no_grad**：省一份 `requires_grad` 状态管理的代价是「任何人在别处对教师做需要梯度的操作就会炸」——契约靠约定而非类型。
- **GRPO 与 RLOO 的相似代码不走继承**：`training_step` 三份逐字相同副本是「Consistency over correctness」宪法的直接执行（`AGENTS.md:33`），改一处必须 grep＋diff 传播三家。

## 6. 新人提示

- 配 GRPO 先算清三个量的关系：`generation_batch_size = per_device_train_batch_size × steps_per_generation`（多卡再乘 num_processes），配错会在 `__post_init__` 就被拦。
- vLLM importance sampling correction 开启后 `old_per_token_logps` 一定会算（判据在 `trl/trainer/grpo_trainer.py:2549`）；关掉且整除时为 None，损失里会用 on-the-fly logps——两条路径数值不完全等价，做消融要固定其中一条。
- 多目标奖励（`reward_weights`／`multi_objective_aggregation`）时 `sum_then_normalize` 恒减组均值，`scale_rewards="none"` 时才跳过 std 除法——组合行为在 `trl/trainer/grpo_trainer.py:2672-2717`。
- 蒸馏报 NaN 先查教师覆盖：教师没给信号的位置若不排除，尾桶会造出「两侧 100% 尾质量」的伪零散度（该守卫在 async 版 `trl/experimental/async_distillation/async_distillation_trainer.py:1238-1435` 的 `has_teacher_signal`）。
- `num_items_in_batch` 的口径各家不同：Distillation 用补全 token 计数（`trl/trainer/distillation_trainer.py:1804-1829`），GRPO cispo／dapo／vespo 用 `num_items_in_batch/num_processes × grad_accum/steps_per_generation`——跨 trainer 拷 loss 代码时这行最容易带错。
- 断点续训后熵系数是否延续，查 checkpoint 目录的 `entropy_ctrl_state.json` 是否被 `_load_optimizer_and_scheduler` 读回。
