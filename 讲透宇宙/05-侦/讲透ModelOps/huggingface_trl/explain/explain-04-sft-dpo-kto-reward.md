# explain-04 · SFT／DPO／KTO／奖励模型主线训练器（图谱层 6，8 文件）

## 1. 角色定位

四条最老资格训练线的本体，`trl/trainer/` 的前四对 config＋trainer：SFT（监督微调，1953＋334 行）、DPO（直接偏好优化，1826＋376 行）、KTO（无配对偏好，1810＋249 行）、Reward（奖励模型，823＋184 行）。它们是「离线数据进、权重出」的完整闭环，不涉及在线生成（那是层 7 GRPO／RLOO 的事）；对上游消费 `trl/data_utils.py` 的偏好拆对与模板渲染，对下游共享层 5 的 `_BaseTrainer`／`_BaseConfig` 基座。实验族里有四个 trainer 直接继承这层的类（`GKDTrainer(SFTTrainer)`、`GOLDTrainer(SFTTrainer)`、`GMPOTrainer(GRPOTrainer)`、`MiniLLMTrainer(GRPOTrainer)` 中后两个不在此层）。

## 2. 内部结构

**SFT**：`class SFTConfig(_BaseConfig)`（`trl/trainer/sft_config.py:23`）的类 docstring 明列四处与 `TrainingArguments` 不同的默认值（`trl/trainer/sft_config.py:132-135`）——`logging_steps` 10（原 500）、`gradient_checkpointing` True（原 False）、`bf16` 在未设 `fp16` 时 True、`learning_rate` 2e-5（原 5e-5）；loss 掩码三开关 `padding_free`／`completion_only_loss`／`assistant_only_loss`（`trl/trainer/sft_config.py:239`／`trl/trainer/sft_config.py:259`／`trl/trainer/sft_config.py:271`）。`class SFTTrainer(_BaseTrainer)`（`trl/trainer/sft_trainer.py:809`）的核心是**分块交叉熵**：打补丁的 forward 只跑到 `last_hidden_state`（跳过 lm_head 大 matmul）、丢掉 `labels == -100` 的位置、按 `chunk_size` 逐块算 CE，`_CHUNKED_LM_HEAD_CHUNK_SIZE = 256`（`trl/trainer/sft_trainer.py:88`），输出对象带 `num_correct_tokens`／`entropy_sum`／`num_valid_tokens`／`aux_loss` 四个扩展字段（`trl/trainer/sft_trainer.py:91-98`）；MoE 模型的负载均衡 aux loss 按与参考 forward 相同的系数并入（`trl/trainer/sft_trainer.py:243-245`）；无 labels 时原 forward 原样运行以保生成与 eval 的 logits 后处理（`trl/trainer/sft_trainer.py:247-248`）。数据侧 `_prepare_dataset`（`trl/trainer/sft_trainer.py:1464`）内嵌 tokenize／补 EOS／构 labels／截断四步。`dft_loss`（`trl/trainer/sft_trainer.py:792-795`）实现论文 arXiv 2508.05629 的 reward-rectification 损失。

**DPO**：`class DPOTrainer(_BaseTrainer)`（`trl/trainer/dpo_trainer.py:404`）支持**多损失混合**——`args.loss_type` 已经是 list，逐个配 `loss_weights`（缺省全 1.0，`trl/trainer/dpo_trainer.py:776-777`）；损失分支链正则现数 15 种（sigmoid／hinge／ipo／exo_pair／nca_pair／robust／bco_pair／sppo_hard／aot／aot_unpaired／apo_zero／apo_down／discopop／sft／sigmoid_norm，`trl/trainer/dpo_trainer.py:1466-1596`，未知值在 `trl/trainer/dpo_trainer.py:1597-1601` raise）。f-散度泛化有边界：f-DPO 参数化留下的 β·log Z(x) 项只在 chosen-rejected 差里消掉，所以 `f_divergence_type != "reverse_kl"` 时损失类型必须落在八元集 {sigmoid, sigmoid_norm, hinge, ipo, exo_pair, robust, discopop, sft} 内（`trl/trainer/dpo_trainer.py:781-789`）；WPO 加权不支持 aot／aot_unpaired（排序会错位逐对权重，`trl/trainer/dpo_trainer.py:792-796`）；exo_pair 强制 `label_smoothing > 0`（EXO 论文荐 1e-3，`trl/trainer/dpo_trainer.py:802-806`）。α-散度的 clamp 上限按 dtype 写死 `{fp16: 11.0, bf16: 80.0, fp32: 80.0}`——保证 `exp(.)` 转回原 dtype 仍可表示（`trl/trainer/dpo_trainer.py:1453-1458`）；|α−1|<1e-6 的极限情形回落 reverse_kl（`trl/trainer/dpo_trainer.py:1445-1447`）。

**KTO**：`class KTOConfig(_BaseConfig)`（`trl/trainer/kto_config.py:22`）默认 `beta=0.1`、`desirable_weight=undesirable_weight=1.0`（`trl/trainer/kto_config.py:201-216`）。`class KTOTrainer(_BaseTrainer)`（`trl/trainer/kto_trainer.py:465`）不要求配对样本——KL 基线的取法是把同批 completions **循环移位一位**做 mismatched 配对（`trl/trainer/kto_trainer.py:398-401`），这直接推导出两条硬约束：`calculate_KL` 时 `train_sampling_strategy` 必须 `sequential`（KL 补全按固定顺序批的邻居预算，`trl/trainer/kto_trainer.py:816-822`）且 `per_device_train_batch_size > 1`（批内只有一条时 KL 项退化成隐含 reward，`trl/trainer/kto_trainer.py:823-826`）。损失主体是 KTO 论文 Eqn(7)：chosen `1 − sigmoid(β·(logratio − kl))`（`trl/trainer/kto_trainer.py:1575-1577`）、rejected `1 − sigmoid(β·(kl − logratio))`（`trl/trainer/kto_trainer.py:1593-1594`），kl 项 detach 后跨 rank gather 再 `clamp(min=0)`（`trl/trainer/kto_trainer.py:1566-1568`）；另有 `apo_zero_unpaired` 变体（`trl/trainer/kto_trainer.py:1578-1580`）。

**Reward**：`class RewardConfig(_BaseConfig)`（`trl/trainer/reward_config.py:23`）专属参数是 `center_rewards_coefficient`（`trl/trainer/reward_config.py:156`）。`class RewardTrainer(_BaseTrainer)`（`trl/trainer/reward_trainer.py:232`）要求 seqcls 头，损失就是 `-logsigmoid(chosen − rejected (− margin))`，批布局前半 chosen 后半 rejected（`torch.chunk` 两半，`trl/trainer/reward_trainer.py:764-771`）；`center_rewards_coefficient` 非空时追加 `(chosen+rejected)²` 惩罚（`trl/trainer/reward_trainer.py:773-774`）。它是全仓唯一设 `_template_file = "rm_model_card.md"` 的 trainer（`trl/trainer/reward_trainer.py:332`）。

## 3. 外部连接

- ref／KL 形态各不相同：DPO 与 KTO 走 `precompute_ref_log_probs` 或独立 ref 模型／PEFT `"ref"` adapter（KTO 的分支在 `trl/trainer/kto_trainer.py:1497-1545`），且都在 `sync_ref_model` 开启时挂 `SyncRefModelCallback` 做周期混参（`trl/trainer/kto_trainer.py:995` 一类挂接点）；SFT 与 Reward 不用 ref 模型。
- SFT 的分块 CE 与 `trl/trainer/utils.py` 的 `_fused_forward`／`maybe_gather_lm_head_ctx` 同族（ZeRO-3 下 gather lm_head 再投影），与 `trl/kernels/chunked_logprob.py` 的 Triton 版互补。
- KTO 的 `training_step` 包 `maybe_activation_offload_context`（`trl/trainer/kto_trainer.py:1774-1777`）——激活卸载入口在层 9（`trl/models/activation_offloading.py`）。
- 实验族 BEMA 通过替换 DPO 的参考模型回调介入（`trl/experimental/bema_for_ref_model/dpo_trainer.py` 二代继承 `DPOTrainer`）。
- 四对 config 都被 `trl/scripts/` 对应脚本经 `TrlParser` 装配（层 11），也是 CLI 七子命令中四个的后端。

## 4. 数据流

**SFT**：dataset（conversational／prompt-completion／纯文本）→ `_prepare_dataset` tokenize＋模板渲染＋（可选）补 EOS → `build_labels` 按掩码模式构 labels → collator（padding 或 padding-free 拼接）→ 分块 CE 前向 → loss／熵／正确率指标。**DPO**：偏好对 → `unpair_preference_dataset` 拆行（层 3）→ prompt 与 chosen/rejected 分别 tokenize → 策略与 ref 两路过 `selective_log_softmax`（层 5）→ 逐对 logratio → 15 种损失分支之一（或多损失加权和）。**KTO**：带 `label` 布尔列的未配对数据 → chosen/rejected 按 label 分组 index_select → 同批移位 completions 算 KL 基线 → Eqn(7)。**Reward**：偏好对两半批 → seqcls 头打分 → logsigmoid 差损 → min/mean/max reward 指标 gather。

## 5. 设计决策

- **SFT 把 lm_head matmul 从全批降到逐块**：跳过大 matmul、只对非忽略 token 投影，显存从 O(B·T·V) 降为 O(chunk·V)；MoE aux loss 的并入公式与模型参考 forward 严格一致——「正确性让位于一致性」的反例：这里选择逐字对齐参考实现。
- **DPO 的多损失 list＋f-散度白名单**：15 种损失可以被同时混合加权，但 f-散度泛化只在八种 chosen-rejected 对称损失上有定义——数学边界被写成显式校验而非文档说明。
- **KTO 用批内移位代替配对**：这是该论文的核心省资源设计（无需成对标注），代价是采样顺序变成正确性约束（sequential 强制）——一条从实现细节反推数学前提的例子。
- **RewardTrainer 的 use_reentrant 两处方向相反**：PEFT＋ZeRO-3＋梯度检查点组合**强制** `use_reentrant=True`（该组合下非 reentrant 不正确，`trl/trainer/reward_trainer.py:510-524`），而同文件 transformers<5.0.0 的默认分支把 `use_reentrant` 设成 `False`（`trl/trainer/reward_trainer.py:580-582`）——同文件两个分支方向相反，读的时候别默认它们一致；同理 `suppress_seqcls_warning` 按 transformers 版本二分（>=4.57.0 覆写类属性，4.56.2 覆写会触发 meta tensor 问题只能走日志过滤，`trl/trainer/reward_trainer.py:128-138`）。
- **KTO 的 VLM 报错重映射**：`compute_loss` 捕获 "Image features and image tokens do not match" 并把 `max_length` 截断问题翻译成可操作提示（`trl/trainer/kto_trainer.py:1765-1771`）——上游模糊报错→本地可读错误的少数正面样例。

## 6. 新人提示

- 调 SFT 显存先动三个开关：`packing`＋`padding_free`（FlashAttention 类内核要求）＞ `gradient_checkpointing`（默认已 True）＞ 降 `max_length`；分块 CE 已经替你省掉 logits 大头。
- DPO 报「only supported for the following loss types」时不是 bug：你选的损失不支持所选 f-散度，回 `reverse_kl` 或换八元集内的损失。
- KTO 训练前自查两条：`per_device_train_batch_size > 1`、需要 KL 时采样策略是 `sequential`；batch 内 chosen/rejected 比例失衡时调 `desirable_weight`／`undesirable_weight` 而不是过采样。
- RewardTrainer 加载 seqcls 头时的告警抑制逻辑跟 transformers 版本耦合（4.56.2／4.57.0 两个分支行为不同），升级 transformers 后看到新告警先查这里。
- 读 `_compute_loss` 时注意 KTO 的 kl 项是 detach 的（不回传梯度）——它只是基线，不是正则项。
- 这四个 trainer 的 compute_loss 都吃 `num_items_in_batch`（梯度累积的 token 数预算），自己包一层 loss 时记得透传，否则梯度累积下 loss 尺度会错。
