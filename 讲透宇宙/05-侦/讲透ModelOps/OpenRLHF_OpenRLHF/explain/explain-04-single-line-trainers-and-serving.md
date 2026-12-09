# explain-04 · 单线训练器与服务外围（图谱层「单线训练器 SFT/RM/DPO」＋「服务与小工具」）

覆盖文件：`openrlhf/trainer/__init__.py`（1 行注释）、`sft_trainer.py`（293 行）、`rm_trainer.py`（366 行）、`dpo_trainer.py`（383 行）；服务与小工具：`openrlhf/cli/serve_rm.py`（137 行）、`openrlhf/cli/lora_combiner.py`（52 行）。

## 1 角色定位

三个单线训练器是「单进程 DeepSpeed 训练」的执行层：`SFTTrainer`（`openrlhf/trainer/sft_trainer.py:13`）做监督微调、`RewardModelTrainer`（`openrlhf/trainer/rm_trainer.py:12`）训奖励模型、`DPOTrainer`（`openrlhf/trainer/dpo_trainer.py:12`）做偏好学习——三者都被对应 CLI 装配（explain-02）后调 `fit`。`trainer/__init__.py` 只有**一行注释**（`:1`「No implicit imports of deepspeed here to avoid vllm environment gets comtaminated」，原文拼写 comtaminated 即此）——这是全仓 import 卫生约束的源头。服务外围两件：`serve_rm.py` 把 RM 暴露成 HTTP 端点（PPO remote reward 线的服务侧）；`lora_combiner.py` 把 LoRA adapter 合并回基座存成完整模型。

## 2 内部结构

**SFTTrainer.fit**（`sft_trainer.py:104`）：从 strategy 拿 `accumulated_gradient`（`:105`），未提供时按 dataloader 长度推断 `num_update_steps_per_epoch`（`:106-108`），非法值直接 ValueError（`:109-110`）。断点恢复的核心在 `divmod(consumed_samples, samples_per_epoch)`（`:124`）——一步把「已消费样本数」拆成 (start_epoch, epoch 内偏移)；每个 epoch 开头 `set_epoch(epoch, consumed_samples=…)`（`:134-138`：只有恢复的那个 epoch 传 epoch 内偏移，其后 epoch 归零）。窗口归一的注释（`:157-158`）点明设计：归一化窗口与 DeepSpeed 固定大小的更新窗对齐、跨 epoch 连续，**最后一个不完整窗口不更新模型**（保持旧行为）。`sft_loss_mask`（`:154`）从 batch 第 3 位取掩码去掉末位 logit；`evaluate`（`:254`）no_grad 算 eval loss。

**RewardModelTrainer.fit**（`rm_trainer.py:105`）：同款推断＋校验（`:106-110`）。它特有的部分在 `concatenated_forward`（`:321`，docstring `:322-325`：chosen/rejected 拼成一批只做一次前向，「it's faster for FSDP」）与内嵌 `pad_to_length`（`:345`，闭包小工具）；`evaluate`（`:247`）额外统计 reward mean/std 并回写模型 config——供推理期归一化（`--reward.normalize_enable` 链）。

**DPOTrainer**（`dpo_trainer.py:12`）：构造参数 `beta=0.01`（`:43`），`DPOLoss(self.beta, self.args.model.label_smoothing, self.args.model.ipo_enable)`（`:64`）一行把 IPO/cDPO 开关折进损失；两个可选正则也是构造期定死：Mixtral aux_loss（`:66-67`，`aux_loss_coef > 1e-8` 才启用）与 NLL 正则（`:69-70`），packing 开关（`:72-73`）与 wandb/tensorboard 双后端（`:75-78`）。`fit`（`:106`）循环里**两次** `concatenated_forward`（`:157-158` 主模型、`:160-163` ref_model 且 `torch.no_grad()`）拿 chosen/rejected 双侧 logps；总损失是三项加权和（`:176-180`：preference_loss＋aux_loss·coef＋nll_loss·coef）；训练中顺手统计 chosen 准确率（`:184`）。`concatenated_forward` 本体在 `:306`（docstring `:307-309` 同样注明拼批一次前向），`_get_batch_logps`（`:361`）从 per_token_logps 按 prompt 长度切出 response 段；`evaluate`（`:254`）。

**RewardModelTrainer 的 fit 内层**（`rm_trainer.py:143-160`）：每批 squeeze/to device 后 `concatenated_forward`（`:152-154`）拿 (chosen_reward, reject_reward, aux_loss)；margin 是可选偏移（`:156-159`：`--model.margin_loss` 时才张量化喂损失，否则 None）。

**serve_rm.py**：`RewardModelProxy`（`openrlhf/cli/serve_rm.py:16`）包 `get_llm_for_sequence_regression`（`:18`），`value_head_prefix=args.ds.value_head_prefix`（`:26`）＋`device_map="auto"`（`:27`）＋eval 模式；参数默认端口 5000（`:84`）、host 0.0.0.0（`:85`）。**FastAPI app 建在 `__main__` 里**（`:126`，main 守卫 `:74`）：路由 `@app.post("/get_reward")`（`:128`）从请求取 `data.get("query")`（`:131`），模型打分（`:132`），返回 `{"rewards","scores","extra_logs":{"dummy_scores"}}` 三键（`:133`）；`uvicorn.run`（`:137`）。还有 ModelScope 分支（`:118-122` `--use_ms` 时 patch_hub）。

**lora_combiner.py**：52 行小工具。`apply_lora`（`openrlhf/cli/lora_combiner.py:10`）按 `is_rm` 选模型类（`:12`：RM 用 AutoModelForSequenceClassification）、`convert_to_torch_dtype`（`:13`）、`PeftModel.from_pretrained`（`:19-23`）、`merge_and_unload()`（`:26`）、`base.save_pretrained(output_path)`＋tokenizer 一起存（`:29-30`）。main 守卫 `:33`，五个参数（`:35-50`，`--ds.param_dtype` 默认 bf16）。

## 3 外部连接

- **上游**：三个训练器分别被 `cli/train_sft.py:128`、`cli/train_rm.py:135`、`cli/train_dpo.py:152` 装配；参数（pretrain_mode/loss_type/beta…）全部来自 CLI flag。
- **策略依赖**：三者重度依赖 `DeepspeedStrategy`——`accumulated_gradient`（sft `:105`）、`set_epoch` 走 `DistributedSampler`（sft `:135-138`）、`save_ckpt`/`save_model` 收尾。
- **损失依赖**：SFTLoss（sft_trainer import）、PairWiseLoss/LogExpLoss（rm，按 `--model.loss_type` 选）、DPOLoss（dpo `:64`）——全在 `openrlhf/models/loss.py`（explain-03）。
- **归一化依赖**：SFT 线的梯度累积窗口全局归一走 `openrlhf/utils/loss_utils.py` 的 `iter_grad_accum_global_norm`（对标 slime/Megatron per-token normalizer）。
- **serve_rm 的两端**：服务侧消费训练产物（RM checkpoint＋config 里的 value_head_prefix）；客户端是 PPO 线的 `SingleTurnAgentExecutor._fetch_rewards_via_http`（`openrlhf/utils/agent.py:327`）——HTTP 协议的 `/get_reward` 三键返回正好对上 reward_func 契约。
- **lora_combiner 的两端**：吃 SFT/RM/DPO 产出的 LoRA adapter（`--ds.lora.rank` 线，README.md:262），吐 HF 可直接加载的完整模型；README.md:718-719 给了用法（`python -m openrlhf.cli.lora_combiner --model_path … --lora_path … --is_rm --ds.param_dtype bf16`）。

## 4 数据流

SFT 线（一个 step）：dataloader 出 (input_ids, attn_mask, loss_mask) 三元组 → `sft_loss_mask`（`sft_trainer.py:154`）切掉末位 → SFTLoss → `iter_grad_accum_global_norm` 在优化器窗口边界做全局归一 → `strategy.optimizer_step`。断点恢复流：checkpoint 存 consumed_samples → fit 开头 `divmod`（`:124`）恢复 epoch/偏移 → sampler `set_epoch(epoch, consumed_samples=…)`（`:136-137`）从正确位置继续。

RM 线：dataloader 出 (chosen_ids, c_mask, reject_ids, r_mask) → `concatenated_forward`（`rm_trainer.py:321`）拼批一次前向 → 拆回 chosen/rejected 分数 → PairWiseLoss（sigmoid(chosen−rejected−margin)）→ fit 收尾 CLI 把 value_head_prefix 写进 config（`openrlhf/cli/train_rm.py:152-155`）。

DPO 线：同款拼批前向**两次**（主模型 `dpo_trainer.py:157`、ref `:161`）→ 四个 logps（chosen/rejected × policy/ref）→ logits = (policy_chosen − ref_chosen) − (policy_rejected − ref_rejected）→ DPOLoss 的 beta·logsigmoid（IPO 时平方损失、cDPO 时 label_smoothing 混合，`models/loss.py:354-358`）。

serve_rm 请求流：POST /get_reward（`serve_rm.py:128`）→ `data.get("query")`（`:131`）→ `RewardModelProxy.reward_model.get_reward`（`:132`）→ 三键 JSON（`:133`）→ uvicorn 回给 PPO 的 HTTP 奖励通道。

## 5 设计决策

- **`trainer/__init__.py` 一行注释而非 barrel**（`:1`）：训练器子包不做再导出——一旦 `from .sft_trainer import SFTTrainer` 出现在 `__init__`，`import openrlhf.trainer` 就会连锁拉起 deepspeed，而 vLLM 进程（`trainer/ray/` 下的 worker）与训练侧共存在同一 Ray 集群时会被污染。`trainer/ray/__init__.py:1` 复制同一句注释、且只再导出 vllm_engine 的两个纯 vLLM 函数（`:2`）——这条约束是**两个包入口对称钉死**的。
- **`divmod` 断点恢复独立于优化器窗口**（`sft_trainer.py:124`）：consumed_samples 按样本数计，不按 optimizer step 计——梯度累积窗口变化（改 batch_size 重跑）时恢复位置依然正确；归一窗口则刻意与 DeepSpeed 固定窗对齐（`:157-158` 注释），两者解耦。
- **chosen/rejected 拼批一次前向**（`rm_trainer.py:322-325`/`dpo_trainer.py:307-309`）：docstring 都写明动机「avoid doing two forward passes, it's faster for FSDP」（对 DeepSpeed ZeRO 同理）——批内并行代替串行两遍。
- **serve_rm 的 app 在 `__main__`**（`serve_rm.py:126`）：（推断）路由闭包要捕获解析后的 args 与 `RewardModelProxy`（`:125` 先建模型），模块级 `app` 拿不到这些；代价是 `uvicorn openrlhf.cli.serve_rm:app` 起不来，只能 `python -m`。
- **RM 的 config 回写**（`cli/train_rm.py:152-155`）：训练结束才写（fit 之后），评估统计也回写 config（rm_trainer evaluate）——推理侧（serve_rm/agent.py 的 HTTP 线）零参数自举。
- **lora_combiner 不走 deepspeed**（全文零 deepspeed import，`lora_combiner.py:1-7`）：纯 transformers+peft 离线工具，单卡 CPU 也能跑——服务工具与训练引擎解耦。

## 6 新人提示

- 三个训练器的 `fit` 结构高度同构（推断 num_update_steps → 校验 → divmod 恢复 → epoch 循环 → evaluate/save），读懂 SFT 一个即可平移；差异点就三处：RM 的 config 回写、DPO 的双模型两次前向、SFT 的窗口归一。
- 断点续训语义：存的是 consumed_samples（样本数），改 `--train.batch_size` 后恢复仍对（`sft_trainer.py:124`）；但**别在窗口中间存**——最后一个不完整窗口不更新模型（`:157-158`）。
- 调 DPO 温度就调 `--model.beta`（`dpo_trainer.py:43` 默认 0.01）；IPO/cDPO 是损失内开关（`:64`），不是独立训练器。
- 起 serve_rm 用 `python -m openrlhf.cli.serve_rm`（`:137` 的 uvicorn.run），别试 `uvicorn openrlhf.cli.serve_rm:app`——app 在 `__main__` 里，模块级不存在。
- `/get_reward` 的返回三键（`serve_rm.py:133`）里 `scores` 与 `rewards` 是同一个值、`extra_logs` 是 dummy——这是与 reward_func.py 契约对齐的最小实现，自定义远程 RM 只需保证 `rewards`（数值）与 `scores`（0-1，DAPO 动态过滤用，README.md:249）两键。
- LoRA 训完先 `lora_combiner` 合并再部署——`--is_rm` 决定用哪个 AutoModel 类加载（`lora_combiner.py:12`），RM 忘开会按 CausalLM 加载丢掉 score 头。
- 读到 `trainer/__init__.py` 那句拼写错误的 "comtaminated" 别顺手修——上游如此，改动会污染 diff（AGENTS.md:28-29 的最小 diff 规约）。
