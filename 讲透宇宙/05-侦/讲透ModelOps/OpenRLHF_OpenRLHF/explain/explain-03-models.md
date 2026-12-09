# explain-03 · 模型层（图谱层「模型层」）

覆盖文件：`openrlhf/models/__init__.py`（25 行 barrel）、`actor.py`（309 行）、`loss.py`（364 行）、`model.py`（319 行）、`utils.py`（219 行）、`ring_attn_utils.py`（182 行）。

## 1 角色定位

模型层是「HF 模型 ↔ RLHF 语义」的翻译层：`Actor`（`openrlhf/models/actor.py:54`）把任意 HF 因果 LM 或 VLM 封装成**策略模型**——接收 sequences/action_mask，吐 action_log_probs；`model.py` 的 `get_llm_for_sequence_regression`（`openrlhf/models/model.py:21`）是 RM/critic 工厂，用闭包把 `nn.Linear(hidden_size, 1)` 价值头动态挂到任意基座上；`loss.py` 提供从 SFT 到 PPO 到 DPO 的损失族；`models/utils.py` 是被训练侧广泛复用的数学件（Schulman k1/k2/k3 KL、logprob 快路径、masked 统计）；`ring_attn_utils.py` 支撑 packed 序列的环形注意力分布式训练。`__init__.py:1-12` barrel 再导出 Actor＋7 个损失类＋工厂函数（`__all__` `:14-25`）。

## 2 内部结构

**Actor 的构造旋钮**（`actor.py:76-84` 起的 `__init__`）：`attn_implementation="flash_attention_2"`（`:79`）、`load_in_4bit`（`:81`，QLoRA 时配 NF4 四件套 `:117-122`）、`lora_rank`（`:82`）、`use_liger_kernel`、`freeze_visual_encoder`。模型类选择三分支（`:136-143`）：liger 走 `AutoLigerKernelForCausalLM`（`:136-139`）、VLM 走 `AutoModelForImageTextToText`（`:141`）、否则 `AutoModelForCausalLM`（`:143`）。**liger 与 VLM 不兼容是硬检查**（`:130-134` 直接 ValueError）。VLM 冻结视觉编码器（`:171-174`：非 language_model/lm_head 参数全 `requires_grad=False`）；LoRA 分支（`:177-188`）先 `enable_input_require_grads()`（`:179`，注释指 peft issue #137）再 `LoraConfig`（`:180-187`）`get_peft_model`（`:188`）；MoE 分支（`:200-204`）检测 config 有 `output_router_logits` 就置 True 打开 balancing loss；最后 `set_z3_leaf_modules`（`:206`）。`forward`（`:221`）返回 action_log_probs（`return_output=True` 时附原始输出，`:300`）；梯度检查点开关在 `:302/:305`（默认 `use_reentrant=False`）。模块级 `_patch_zero3_weight_mapping`（`:16`）给 transformers ZeRO-3 权重转换打补丁（try/except 容错旧版 transformers，`:20-21` 直接 return）。

**RM/critic 工厂**（`model.py:21`）：关键字参数 `init_value_head=False`（`:34`）与 `value_head_prefix="score"`（`:35`）。**config 优先**（`:73-74`：`getattr(config, "value_head_prefix", value_head_prefix)`——RM 训练时写进 config 的那个值在这里被读回）；按 model_type 分派（`:79-82`）：`"reward"` → `_get_reward_model`（`:177`）否则 `_get_critic_model`（`:245`）。两个工厂同构：闭包类 `RewardModel(base_pretrained_model)`（`:178`）里 `setattr(self, self.base_model_prefix, base_llm_model(config))`（`:183`）装基座、`setattr(self, value_head_prefix, nn.Linear(config.hidden_size, 1, bias=False))`（`:186`）挂头——**用 setattr 按用户前缀命名**，所以 state_dict 的键名跟随 `value_head_prefix`；`forward`（`:204`）返回 sequence level 的分值。

**损失族**（`loss.py`）：`aggregate_loss`（`:11`）是全部损失的公共聚合口（token-level/序列级、dp_size、batch_num_tokens 归一参数）；`GPTLMLoss`（`:42`）预训练损失；`SFTLoss`（`:87`，`token_level_loss` `:92`）；`PolicyLoss`（`:116`，PPO clip，`forward` `:174` 吃 log_probs/old_log_probs/advantages）；`ValueLoss`（`:262`，`clip_eps` `:267`）；`PairWiseLoss`（`:301`，RM sigmoid 损失）；`LogExpLoss`（`:316`，docstring 链 arXiv:2204.05862）；`DPOLoss`（`:329`，`beta, label_smoothing, ipo` `:334`）——cDPO 就是 `:354-358` 的 label_smoothing 加权双 logsigmoid（注释明引 Eric Mitchell 的 cdpo.pdf Eq.3）。

**models/utils.py 数学件**：`set_z3_leaf_modules`（`:10`，docstring `:11-14` 解释 ZeRO-3 预取假设固定遍历序、混合架构会破）；`compute_approx_kl`（`:69`，`kl_estimator="k1"` 默认 `:73`，k1/k2/k3 即 Schulman 近似族）；`compute_reward`（`:131`，KL 惩罚奖励合成＋reward_clip_range）；`_logsumexp_by_chunk`（`:162`，1024 一段防超长 OOM）；`log_probs_from_logits`（`:172`，注释链本仓 PR#718 的 flash-attn CE 快路径）；`masked_mean`（`:199`）、`masked_normalize`（`:205`，注释 `:206-207` 解释为何不用 masked_mean——keepdim 广播轴会错）、`compute_entropy`（`:216`）。

**ring_attn_utils.py**：模块级全局 `RING_ATTN_GROUP`（`:6`）＋ set/get（`:23/:28`）；`patch_transformers_for_ring_flash_attn`（`:9`，docstring `:10-12`：ring_flash_attn<=0.1.8 从 `transformers.modeling_flash_attention_utils` import `is_flash_attn_greater_or_equal_2_10`，但 transformers>=5.5.4 挪走了——补丁 re-export 该符号）；`reset_ring_attn_position_ids`（`:32`）重算 packed 序列位置；`update_ring_attn_params`（`:57`）把当前 forward 的 cu_seqlens 传给替换版 ring_flash_attn。RingAttention 与损失也有交点：`GPTLMLoss.forward`（`loss.py:57`）开头就判 `ring_attn_group is not None`（`:59`），按 rank 切 logits/labels 分片（`:60-64`）再算 CE——环形维的切分贯穿到损失层。全 IGNORE_INDEX 的防护（`:69-70` 注释：labels 全忽略时 nn.CrossEntropyLoss 会 NaN）也在这个分支里。

**ZeRO-3 补丁的实现**（`actor.py:33-51`）：`_patch_zero3_weight_mapping` 的替换函数把「exact match 键」从 renaming 流程里捞出来（`:39-42`）走原样拷贝，转换后再合并回去（`:44-45`），并用 `_openrlhf_patched` 标记（`:50`）防重复打补丁——这是对 transformers DeepSpeed 集成的最小侵入修。

## 3 外部连接

- **上游消费方**：单线三个 CLI（train_sft `Actor`、train_rm/`model.py` 工厂、train_dpo 主＋ref 双 Actor）；Ray 侧 `ReferenceModelActor`（`openrlhf/trainer/ray/launcher.py:108`）、`PolicyModelActor`、`CriticModelActor` 全部从这里拿模型。
- **loss 的消费分工**：`SFTLoss`→`sft_trainer.py`；`PairWiseLoss/LogExpLoss`→`rm_trainer.py`；`DPOLoss`→`dpo_trainer.py`（`openrlhf/cli/train_dpo.py:240/:243` 的 IPO/cDPO flag 对应 `DPOLoss` 的 ipo/label_smoothing 参数）；`PolicyLoss/ValueLoss`→`ppo_actor.py/ppo_critic.py` 进程侧。
- **models/utils.py 是跨层公共件**：`compute_approx_kl`/`compute_reward` 被 `experience_maker.py` 的奖励整形调用；`log_probs_from_logits` 是所有 logprob 前向的快路径；`masked_mean/masked_normalize` 遍布损失与统计。
- **ring_attn_utils 的两方**：上游 `DeepspeedStrategy.setup_ring_attn`（`openrlhf/utils/deepspeed/deepspeed.py:118`）建组后 set；下游 `actor.py`/`model.py` 的 forward 在 ring 模式下调用 `update_ring_attn_params` 切 cu_seqlens。依赖 flash_attn 的分布式原语（`ring_attn_utils.py:3-4` import index_first_axis/unpad_input/all_gather）。
- **上游 patch 的外部依赖**：`_patch_zero3_weight_mapping`（`actor.py:16`）依赖 transformers 的 `core_model_loading` 内部结构（`:19`），ImportError/AttributeError 时静默跳过——对新旧 transformers 双兼容。

## 4 数据流

以一次 actor forward 为例（PPO 经验制造期）：

1. `Experience` 里的 sequences/action_mask 进 `Actor.forward`（`actor.py:221`）；
2. 基座模型（可能 LoRA 包装 `:188`、可能 4bit `:117-122`）出 logits；
3. `log_probs_from_logits`（`models/utils.py:172`）按 gather 快路径取目标 token 的 logprob（长序列时 `_logsumexp_by_chunk` `:162` 分段）；
4. （评估路径）`compute_approx_kl`（`:69`）对新旧 logprob 算 k1/k2/k3 KL；`compute_reward`（`:131`）把 KL 惩罚折进环境奖励（kl_coef、clip range）。

RM 侧数据流：chosen/rejected 拼批进 `RewardModel.forward`（`model.py:204`）→ 基座出 hidden states → `nn.Linear(hidden_size, 1)` 头（`:186`）出每 token 分 → 序列级聚合（packing 时按 cu_seqlens 切）→ PairWiseLoss 算 chosen-rejected margin 损失。

## 5 设计决策

- **闭包工厂而非继承**（`model.py:177-186`）：RM/critic 头用 `setattr` 挂**在运行时生成的闭包类**上，而不是写死一个 RewardModel 类——任何 HF 基座（Llama/Qwen/Mixtral…）都能被「头化」而不用改模型代码；代价是类型不可静态枚举，`value_head_prefix` 必须写进 config（`openrlhf/cli/train_rm.py:152-155`）做运行时自描述。
- **config 优先于参数默认**（`model.py:73-74`）：加载已训好的 RM 时头名从 config 读——训练侧写、推理侧读，闭环在 config 文件里，不依赖两边命令行参数一致。
- **liger×VLM 硬 ValueError**（`actor.py:130-134`）而不是静默降级：错误信息直接说「Liger kernel only supports CausalLM, not ImageTextToText」——符合 AGENTS.md:5-8 的可追溯要求（fail loud 优于 silent fallback）。
- **`aggregate_loss` 统一聚合**（`loss.py:11`）：七个损失类全部走它做 token/序列级归一与 DP 缩放——梯度累积窗口的全局归一则在 `openrlhf/utils/loss_utils.py` 三件套里（对标 slime/Megatron per-token normalizer），两层配合避免每损失自己写除法。
- **masked_normalize 手写而非复用 masked_mean**（`models/utils.py:205-210`）：注释写明 keepdim 广播轴问题——这是「为什么不用现有 helper」的活样板（AGENTS.md:20-24 注释规则的模范执行）。
- **ring_attn 兼容补丁**（`ring_attn_utils.py:9-12`）：上游 ring_flash_attn 与 transformers 版本错位时 re-export 缺失符号——把版本地狱隔离在一个 patch 函数里，主路径零感知。

## 6 新人提示

- 找「模型怎么加载」从 `Actor.__init__`（`actor.py:76`）的参数表读起，每个旋钮都有 CLI flag 对应（`--ds.lora.rank`→`lora_rank` `:82`、`--ds.load_in_4bit`→`load_in_4bit` `:81`）。
- 排查「RM 加载后没有 score 头」类错误，看三件事：存盘侧 config 有没有 `value_head_prefix`（`train_rm.py:155`）、加载侧 `model.py:73-74` 的 getattr 链、以及 `serve_rm.py:26` 传的名字——三处不一致就 AttributeError。
- `log_probs_from_logits`（`models/utils.py:172`）的注释链（PR#718）值得读——flash-attn CE 快路径踩过数值/性能坑，改它前先看讨论。
- 改损失时先看 `aggregate_loss`（`loss.py:11`）签名：token_level_loss/dp_size/batch_num_tokens 三个归一旋钮决定你的损失在 DP 与动态批下是否还正确。
- MoE 模型训练要记得 `output_router_logits`（`actor.py:200-204`）是自动开的——aux_loss 在 trainer 侧按 `--actor.aux_loss_coef` 加权（README.md:263）。
- ring attention 相关改动先读 `ring_attn_utils.py:32-62` 两个 docstring（position_ids 重算与 cu_seqlens 语义），这里的 off-by-one 会直接毁掉 packed 训练。
