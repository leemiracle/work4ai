# explain-05 · DeepSpeed 策略与工具底座（图谱层「DeepSpeed 策略层」＋「通用与分布式工具」＋「数学/序列/多模态工具」）

覆盖文件：`openrlhf/utils/deepspeed/__init__.py`（5 行）、`deepspeed.py`（788 行）、`deepspeed_utils.py`（211 行）；`openrlhf/utils/__init__.py`（9 行）、`utils.py`（122 行）、`config.py`（26 行）、`logging_utils.py`（138 行）、`loss_utils.py`（105 行）、`distributed_sampler.py`（150 行）、`distributed_util.py`（26 行）；`math_utils.py`（425 行）、`seqlen_balancing.py`（247 行）、`vlm_utils.py`（170 行）。

## 1 角色定位

`DeepspeedStrategy`（`openrlhf/utils/deepspeed/deepspeed.py:37`，752 行）是**全仓训练侧与 DeepSpeed 的唯一桥**：分布式初始化、3D device mesh、train/eval 两类 engine、优化器分组、EMA、检查点轮换——所有训练器（单线与 Ray 进程侧）都经 `get_strategy`（`openrlhf/utils/utils.py:25`）拿到它。`deepspeed_utils.py` 是零仓内依赖的配置工厂（只 import deepspeed/torch/packaging）。其余三组工具：`utils.py` 的策略/tokenizer 工厂与 padding 小件；`loss_utils.py` 手工补 DeepSpeed 缺失的梯度累积全局归一；`distributed_sampler.py` 带断点语义的采样器移植版；`math_utils.py` 是数学奖励判分核（源自 OpenRLHF-Agent，`math_utils.py:3` 注明出处）；`seqlen_balancing.py`（`seqlen_balancing.py:1` 注明 copied from volcengine/verl）与 `vlm_utils.py` 服务动态批与多模态。`utils/deepspeed/__init__.py:1` 只再导出 DeepspeedStrategy；`utils/__init__.py:1-2` 再导出 extract_boxed_answer/grade_answer/get_strategy/get_tokenizer 四件（`__all__` `:4-9`）。

## 2 内部结构

**DeepspeedStrategy 主干**：`__init__`（`deepspeed.py:44`，`zero_stage=2` 默认 `:51`；param_dtype `:60`、optim `:65`、adam_offload `:66` 全 getattr 带默认——args 不带也不炸）。`setup_distributed`（`:82`）顺序：确定性开关（`:83-89`，full_determinism 连 flash-attn 的 deterministic_g 都打开）→ LOCAL_RANK 环境（`:92-97`）→ `deepspeed.init_distributed`（`:100`）→ 3D mesh（`:102-108`：`init_device_mesh("cuda", (dp, sp, tp), mesh_dim_names=("dp","sp","tp"))`，dp=world//ring_attn//tp）→ `setup_ring_attn`（`:118`）→ accumulated_gradient 推导（`:110-116`）。模型侧：`_get_model_parameters`（`:140`，注释 `:141-144` 说 actor/critic 可用不同优化器——actor=muon、critic=adam）；`backward`（`:177-181`，直接转给 DS engine）；`optimizer_step`（`:183`）；`setup_dataloader`（`:207`，replay_buffer 形态）；`prepare`（`:255`，`*args` 多态：`(model, cfg)` 训练对或裸模型）→ `_ds_init_train_model`（`:295`，注释 `:296-300` 抄录 DS v0.18.9 的优化器配置白名单——Muon 组带 muon_lr/adam_lr）；`get_ds_train_config`（`:431`）/`get_ds_eval_config`；`moving_average`（`:503`，EMA beta=0.992）；`load_model/save_model`（`:519/:533`）；通信原语 `all_reduce`（`:599`，mean/max/sum 三 op＋dict 递归）/`all_gather`（`:622`）；`save_ckpt/load_ckpt`（`:685/:766`）。

**检查点轮换**（`save_ckpt` 内）：默认 `max_num=3`（`:690`）；best 目录判定 `tag.startswith("best")`（`:699`），存新 best 时 rmtree 旧 best（`:706-710`）；regular 目录逐出规则（注释 `:712-713`：best 受保护且不计入 max_num）——`overflow_num = max(0, len(regular_subdirs) - max_num + 1)`（`:733`），候选排序「无 metric 优先删→metric 最差→最旧」（`:739-745`）；真正写盘 `model.save_checkpoint`（`:758`）之后才写 metric（`:760-762`，注释明说防 crash 留孤儿 metric 文件）。

**deepspeed_utils.py 六件**：`get_train_ds_config`（`deepspeed_utils.py:7`，ZeRO 配置：zpg=8 默认 `:13`、overlap_comm 时 contiguous_gradients `:40-42`、stage3 才开 reduce_scatter `:43-44`）；`get_eval_ds_config`（`:78`，默认 stage=0）；`get_optimizer_grouped_parameters`（`:121`，no_decay 名单 `:124`：bias/layer_norm.weight/layernorm.weight/norm.weight/ln_f.weight）；`_z3_params_to_fetch`（`:147`，按 ds_id/ds_status 过滤 ZeRO-3 分片）；`offload_deepspeed_states`（`:151`）与 `reload_deepspeed_states`（`:192`）——权重/状态在 GPU 与 CPU 间搬运（sleep 模式的底座）。

**utils.py 七件**：`convert_to_torch_dtype`（`utils.py:8`）；`get_strategy`（`:25-26`，**deepspeed import 延迟到函数体内**——`from openrlhf.utils.deepspeed import DeepspeedStrategy` 写在函数里，全部参数 getattr 带默认 `:28-32`）；`is_vlm_model`（`:40-41`，查 HF config 有没有 vision_config）；`get_tokenizer`（`:51`，VLM 时换 `AutoProcessor`（`:54-58`，注释注明下游靠 `hasattr(tokenizer, "image_processor")` 判 VLM））；`zero_pad_sequences`（`:93`）；`remove_pad_token`（`:109`）。

**config.py**：`hierarchize`（`config.py:12`）把点分 dest 折叠成嵌套 dict 再 `build`（`:21-24`）成 SimpleNamespace——module docstring `:1-7` 就是完整规格说明。**logging_utils.py**：adapted from skypilot（`:2` 注明 URL）；`NewLineFormatter`（`:14`，多行日志每行补前缀）；`_setup_logger`（`:32`）/`init_logger`（`:53`）；`WandbLogger`（`:62`，`log_train` `:86` 里把 generated_samples pop 出来单独处理、`log_eval` `:101`）；`TensorboardLogger`（`:112`）。**loss_utils.py**：`get_loss_batch_info`（`:15`）产 dp 级统计；`_optimizer_step_loss_norm`（`:54`，docstring `:55-60`：把一步内所有微批的 response token 数/非空序列数跨 DP 求和再 `/gas`——**预补偿 DeepSpeed 每 backward 乘 1/gas 的行为**）；`iter_grad_accum_global_norm`（`:80`，docstring `:81-86`：整窗统一归一，思想对标 slime/Megatron per-token normalizer，DeepSpeed 无等价物故手工实现）。**distributed_sampler.py**：移植自 pytorch（`:15` 注明 commit URL），`consumed_samples=0` 参数（`:73`）＋`set_epoch(epoch, consumed_samples=0)` 扩展（`:138`）。**distributed_util.py** 两件：`torch_dist_barrier_and_cuda_sync`（`:1`，barrier＋cuda.synchronize 二合一）；`stateless_init_process_group`（`:13`，docstring `:14-20`：用 vLLM 的 StatelessProcessGroup＋PyNcclCommunicator 建训练进程与 vLLM worker 间的数据面 NCCL，不经全局 torch.distributed）。

**math_utils.py**（数学判分）：`mathd_normalize_answer`（`:121`）；`_parse_latex`（`:142`，\tfrac/\dfrac→\frac 归一）；`_normalize`（`:205`）；`should_allow_eval`（`:266`，未知字母>2 或含坏子串就拒绝 eval——注入防线）；`are_equal_under_sympy`（`:285`，timeout=120）：构造 `(gt)-(given)` 差式（`:288`）、`signal.alarm` 硬超时（`:299`，`_SympyTimeout` `:17` 捕获 `:302-303`、finally 里关闹钟恢复 handler `:305-307`）、simplify 后==0 判等（`:309-310`）；boxed 抽取三连：`last_boxed_only_string`（`:332`，rfind \boxed 兜底 \fbox）→`remove_boxed`（`:355`）→`extract_boxed_answer`（`:365`）；双路判分入口 `grade_answer`（`:411`）先 mathd 字符串比对（`grade_answer_mathd` `:405`）再 sympy（`grade_answer_sympy` `:372`）。**seqlen_balancing.py**：`karmarkar_karp`（`:24`，最大差值法 LDM，Wikipedia 链接 `:25`，内嵌 Set 类做差值堆）；`greedy_partition`（`:133`）；`get_seqlen_balanced_partitions`（`:153`，docstring `:154-155`：均衡 DP rank 与微批的 seqlen 之和）；`log_seqlen_unbalance`（`:187`）；`get_reverse_idx`（`:225`）；`get_minimum_num_micro_batch_size`（`:234`，first-fit 例子写在注释 `:236`）。**vlm_utils.py**：`_is_base64_image`（`:18`，data:image 前缀或长且全 base64 字符的启发式）；`load_images`（`:30`，docstring `:31-35`：路径/URL/base64/raw bytes/PIL 五来源，坏条目 warn 跳过不炸训练）；`process_prompt_with_images`（`:68`，AutoProcessor tokenization）；`dedup_media_tokens`（`:120`，连续 image pad token 折叠成一个占位——docstring `:122-124`：vLLM 自己会展开，喂展开过的会双重展开）；`accumulate_mm_inputs`（`:133`，跨 step 增量合并多模态张量，键不对称时保留）；`merge_mm_train_inputs`（`:154`）。

## 3 外部连接

- **get_strategy 的消费面**＝全部 5 个 CLI 入口（train_sft/rm/dpo/ppo_ray/serve_rm）——它是策略装配唯一入口，deepseed 延迟 import 保护 vLLM 进程（与 `openrlhf/trainer/__init__.py:1` 的约束同源）。
- **DeepspeedStrategy 的消费面**：三个单线训练器（accumulated_gradient/set_epoch/save_model）、Ray 进程侧（`ppo_actor.py`/`ppo_critic.py` 的 engine 初始化与 ckpt）、`ppo_trainer.py`（all_reduce/all_gather 汇指标）。
- **deepspeed_utils 的消费面**：`DeepspeedStrategy._get_model_parameters` 调 `get_optimizer_grouped_parameters`；`ppo_actor.py` 的 offload/reload_states 调 `offload/reload_deepspeed_states`（`_run_sleep` 链，`openrlhf/trainer/ppo_trainer.py:274-276`）。
- **loss_utils 的消费面**：`sft_trainer.py` 的 fit 窗口归一；`ppo_actor.py`/`ppo_critic.py` 训练步的 batch_num_tokens（动态批线）。
- **distributed_util 的消费面**：`vllm_worker_wrap.py:7`（权重广播的组）与 `ppo_actor.py` 的 `_init_vllm_sync_group`（`openrlhf/trainer/ray/ppo_actor.py:108`）。
- **math_utils 的消费面**：`examples/python/math_reward_func.py:10`（import extract_boxed_answer/grade_answer）——数学奖励示例的判分核；`utils/__init__.py:1` 再导出。
- **seqlen_balancing 的消费面**：`replay_buffer.py` 的 `setup_dynamic_batch`（分桶）与 `ppo_actor.py`（微批均衡）。
- **vlm_utils 的消费面**：`agent.py` 的 VLM 路径（`openrlhf/utils/agent.py:50-55`）与 `ppo_trainer.py` 采样线的 mm_inputs 累积。

## 4 数据流

**训练初始化流**：CLI → `get_strategy(args)`（`utils.py:25`）→ DeepspeedStrategy.__init__ 存参数 → 训练器调 `setup_distributed`（mesh 建立）→ `prepare((model, cfg))` → `_get_model_parameters`（优化器分组）→ `_ds_init_train_model`（engine 化）。

**一步优化流（SFT）**：micro-batch → `iter_grad_accum_global_norm`（`loss_utils.py:80`）按 gas 窗口给每个微批配同一组全局归一器（batch_num_tokens/global_batch_size，`/gas` 预补偿）→ loss → `strategy.backward`（`:177`）→ gas 次后 `optimizer_step`（`:183`）。

**检查点流**：`save_ckpt`（`:685`）→ barrier（`:757`）→ `model.save_checkpoint`（`:758`）→ rank0 写 metric（`:761-762`）→ 下一轮存盘时轮换逻辑按 metric.json 逐出（`:733-755`）。

**数学判分流**：模型输出 → `extract_boxed_answer`（`math_utils.py:365`）抽 \boxed{} → `grade_answer`（`:411`）先 mathd 快比对（字符串归一后 ==）→ 不等再 `are_equal_under_sympy`（`:285`，带 120s 闹钟的符号等价）→ 布尔进 reward_func 的 1.0/0.0。

**权重搬运流（sleep 模式）**：`_run_sleep`（`ppo_trainer.py:274`）→ reload_states（`deepspeed_utils.py:192` 搬回 GPU）→ fit → offload_states（`:151` 卸回 CPU）→ vLLM 侧 sleep/wake_up 对应配合。

## 5 设计决策

- **策略唯一桥**：全仓只有一个 DeepspeedStrategy，没有 Strategy 抽象基类多后端（类名旁的 `(ABC)` 只是占位）——「Ray+vLLM+DeepSpeed 三件套」的定位决定了不做 FSDP/Megatron 后端，砍掉抽象层换可读性（AGENTS.md:10 过度复杂即 bug）。
- **getattr 全带默认的宽容构造**（`utils.py:28-32`、`deepspeed.py:65-66`）：同一 CLI 要伺候单线（args 无 vllm 段）与 Ray 线（args 全段）两种形态——宽容 getattr 而不是强 schema，让共享代码不感知调用方。
- **优化器白名单注释**（`deepspeed.py:296-300`）：把 DS 源码 engine.py 行号抄进注释——「why 注释」的极致样本（AGENTS.md:20-24 注释规则的模范）。
- **metric 后写**（`:760-762`）：先 save 后写 metric 的顺序保证 crash 不留「有 metric 无权重」的假 best——检查点一致性优先于速度。
- **`/gas` 预补偿**（`loss_utils.py:60`）：DeepSpeed 会给每个 backward 的 loss 乘 1/gas，归一器提前除回来——这是与 DS 行为的对账式补偿，改 gas 相关逻辑必须重读这段 docstring。
- **sympy 判分的注入防线**（`math_utils.py:266-268`）：未知字母计数＋BAD_SUBSTRINGS 黑名单挡住恶意/病态表达式，`signal.alarm` 硬超时（`:299`）兜底 simplify 卡死——把不可信输入隔离在 eval 之外。
- **移植代码保留出处**：`seqlen_balancing.py:1`（verl commit URL）、`distributed_sampler.py:15`（pytorch commit URL）、`logging_utils.py:2`（skypilot URL）、`math_utils.py:3`（OpenRLHF-Agent URL）——AGENTS.md:23-24「keep upstream issue/PR links」的集体执行。
- **vlm 容错加载**（`vlm_utils.py:33-35`）：坏图 warn 跳过而非 crash——多模态数据的脏度现实决定（一张坏图毁一个 8 GPU 作业不值得）。

## 6 新人提示

- 改任何「梯度累积×batch_size」相关 bug，先把 `loss_utils.py:54-89` 两段 docstring 读完——全局归一与 DS 的 1/gas 交互是本仓最容易踩的数值坑。
- 查「为什么我的 checkpoint 被删了」：读 `save_ckpt` 的轮换注释（`deepspeed.py:712-713`）与排序键（`:739-745`）——无 metric 的先死，有 metric 的按最差最旧死，best 永不死但只保留一个。
- 分布式报错先看 `setup_distributed`（`:82`）里 LOCAL_RANK 的两条路径（args.local_rank 优先 `:92`、环境变量兜底 `:95`）——deepspeed launcher 与 ray launcher 注入方式不同。
- 断点续训对不上数时，查三处：`divmod`（`sft_trainer.py:124`）的 samples_per_epoch、sampler 的 `set_epoch`（`distributed_sampler.py:138`）、以及 consumed_samples 是否按「全局样本数」存（不是 micro-batch 数）。
- 写自定义奖励想复用数学判分：直接 `from openrlhf.utils import grade_answer`（`utils/__init__.py:1`）——但记住只认 `\boxed{}`（`math_utils.py:332-335`）。
- VLM 训练 OOM/形状错误时先看 `dedup_media_tokens`（`vlm_utils.py:120`）的 docstring——双重展开是最常见病因；图片加载失败被 warn 跳过是设计行为（`:33-35`），不是 bug。
- 微批不均衡导致某 rank 拖尾：`get_seqlen_balanced_partitions`（`seqlen_balancing.py:153`）在 replay buffer 侧自动做，别在数据集侧重复做。
