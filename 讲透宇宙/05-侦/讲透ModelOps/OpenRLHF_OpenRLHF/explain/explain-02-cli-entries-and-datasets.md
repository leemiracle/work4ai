# explain-02 · CLI 训练入口与数据集层（图谱层「CLI 训练入口」＋「数据集层」）

覆盖文件：`openrlhf/cli/__init__.py`（0 字节）、`train_sft.py`（336 行）、`train_rm.py`（348 行）、`train_dpo.py`（371 行）、`train_ppo_ray.py`（771 行，本篇只讲装配骨架，深读在 explain-07）；`openrlhf/datasets/__init__.py`（5 行）、`sft_dataset.py`（229 行）、`reward_dataset.py`（200 行）、`prompts_dataset.py`（109 行）、`utils.py`（99 行）。

## 1 角色定位

CLI 层是**用户命令与内部装配之间唯一的接缝**：四个 `python -m` 入口各自把「读参 → 建策略 → 建数据集 → 建模型 → 建训练器 → fit → save」装配成一条直线。`openrlhf/cli/__init__.py` 是 0 字节空文件——没有再导出，入口模块被直接执行（`deepspeed --module openrlhf.cli.train_sft`，README.md:357-358；`ray job submit … -- python3 -m openrlhf.cli.train_ppo_ray`，README.md:447-449）。

数据集层回答「喂什么」：三种训练范式各配一个 Dataset——`SFTDataset`（监督微调）、`RewardDataset`（RM 与 DPO 共用的偏好对）、`PromptDataset`（PPO 采样 prompt）；`blending_datasets` 是全部训练 CLI 共享的多源数据混合入口。

## 2 内部结构

**单线三入口完全同构**，以 `train_sft.py` 为模板：`train(args)`（`openrlhf/cli/train_sft.py:12`）第一行 `get_strategy(args)`（`:14`）拿 DeepspeedStrategy；数据段 `blending_datasets`（`:46`）混源后建 `SFTDataset`（`:55`，`pretrain_mode` `:60` 与 `multiturn` `:62` 两个口径开关）；装配段 `SFTTrainer(`（`:128`）；执行段 `trainer.fit`（`:144`）＋ `strategy.save_model`（`:147`）。argparse 全部堆在 `__main__` 块（`:150` 起），参数名带点（`--data.max_len`），`__main__` 尾部用 `hierarchize` 折叠成嵌套命名空间（`:303-306`，实现在 `openrlhf/utils/config.py:12`）。

**train_rm.py 的差异**：模型不是 `Actor` 而是 `get_llm_for_sequence_regression(`（`openrlhf/cli/train_rm.py:20`）工厂，`init_value_head=True`（`:32`）挂价值头、`value_head_prefix=args.ds.value_head_prefix`（`:33`）命名它；收尾**把 `value_head_prefix` 写进模型 config 再存盘**（`:152-155`：`unwrap_model.config.value_head_prefix = args.ds.value_head_prefix`）——推理侧加载时自描述。

**train_dpo.py 的差异**：双模型——主模型之外再建 `ref_model = Actor(`（`openrlhf/cli/train_dpo.py:42`），配 eval 配置 `get_ds_eval_config(offload=…)`（`:48`），`ref_model._offload = True`（`:51-52`）允许常驻卸载；一次 `strategy.prepare((model, cfg), ref_model)`（`:138`）同时备好两套 engine。偏好对参数：`--model.ipo_enable`（`:240`，IPO arXiv:2310.12036）、`--model.label_smoothing`（`:243-244`，注释即 cDPO arXiv:2305.18290）。

**train_ppo_ray.py 的装配骨架**（771 行，`train` `:19` 起）：`ray.init`（`:21-24`，尊重用户环境变量）→ `placement_group(bundles, strategy="PACK")`（`:49`）→ `create_vllm_engines(`（`:66`，带 `agent_func_path=args.train.agent_func_path` `:79` 与 `remote_rm_url=args.reward.remote_url` `:80`）→ 四组 `RayActorGroup`：Policy（`:84-87`）/ Reference（`:94-97`）/ Critic（`:120-123`）/ Reward（`:133-136`）→ 按 `args.train.async_enable` 二选一导入 `PPOTrainerAsync as PPOTrainer` 或同步 `PPOTrainer`（`:145-148`）→ `PPOTrainer.remote(`（`:151`）拉起单控制器。

**三个 Dataset 的内部结构**：`SFTDataset`（`openrlhf/datasets/sft_dataset.py:33`）模块级 `preprocess_data`（`:9`）先产出 (prompt, response)；三口径 loss 掩码在 `get_loss_mask`（`:199`）——pretrain_mode 全 1（`:200-202`，仅末位 logit 置 0，注释明说「terminal logit has no next token」）、普通 SFT 只对 response 计、multiturn 用 `response_ranges`（`:85`）逐轮掩；打包（packing）场景下 `collate_fn`（`:216`）把多条短序列拼进一个 max_length 窗口（`--ds.packing_samples`，README.md:246 称 all training modes 可用），attention 与 loss 掩码同步按段切开。`RewardDataset`（`openrlhf/datasets/reward_dataset.py:48`）`process_data`（`:101`）产出 (prompt, chosen, rejected, margin) 四元组，margin 键存在时（`datasets/utils.py:6-7` 的 exist_and_not_none 判定）作为 PairWiseLoss 的偏移项；`collate_fn`（`:179`）里 **DPO 用 `padding_side="right"`、RM 用 `"left"`**（`:192-195` 的 `is_dpo` 分支）。`PromptDataset`（`openrlhf/datasets/prompts_dataset.py:48`）最轻：预处理循环里同时攒 prompts/labels/images 与 **datasources**（`:83-89`，`data.get("datasource", "default")` 支持按来源分组），`__getitem__` 四元组直出（`:95-96`）。`_str_to_content_list`（`:7`）把 `"<image>"` 标记文本转 VLM content list——VLM 训练（README.md:261）的数据入口就在这里。

**blending_datasets**（`openrlhf/datasets/utils.py:10`）：按概率混合多源——支持 .py 脚本、json/jsonl/csv/parquet/arrow 本地文件（`load_dataset(ext, data_files=…)` `:55`）、`save_to_disk` 目录（`load_from_disk` `:57-58`）、ModelScope `MsDataset`（`:67-68`，`--use_ms` 时）。两行小工具 `exist_and_not_none`（`:6-7`）供 `process_data` 判 margin 键。

## 3 外部连接

- **上游依赖**：所有 CLI 吃 `openrlhf/utils/utils.py:25` 的 `get_strategy`（deepspeed import 延迟到函数体内，保护 vLLM 进程）；tokenizer 统一走 `get_tokenizer`（`train_sft.py:34` 的调用点，SFT 侧传 `"right"` padding）。
- **下游消费**：`datasets/__init__.py:1-3` barrel 再导出三个 Dataset——train_sft/train_rm/train_dpo 从这里 import；`ppo_trainer.py` 的 `prepare_datasets` 也用 `PromptDataset` 喂采样。
- **RewardDataset 的双面角色**：RM 线（`train_rm.py`）与 DPO 线（`train_dpo.py`）共用同一个类，靠 `is_dpo` 标志切 padding 方向与 margin 语义——这是「一个数据集两种范式」的刻意复用。
- **train_ppo_ray 的出口**：向 Ray 侧输出四组 actor＋vLLM 引擎，训练器选择权交给 `:145-148` 的 if/else import；详细协作见 explain-07。
- **数据外部生态**：HF `datasets.load_dataset`（脚本/文件）、`load_from_disk`、ModelScope `MsDataset`（`datasets/utils.py:67-68`）三条加载路径覆盖了开源数据集的常见形态。

## 4 数据流

单线数据流（以 SFT 为例）：

1. **混合**：`blending_datasets(args.data.dataset, args.data.dataset_probs, strategy, seed, max_count=args.data.max_samples)`（`train_sft.py:46-53`）按概率抽样拼成一个 HF Dataset，再 `select(range(min(max_samples, len)))` 截断（`:54`）。
2. **预处理**：`SFTDataset.__init__` 用 `dataset.map(process_data, num_proc=8)` 并行 tokenize（`sft_dataset.py:87` 的 process_data；`:51` 注明默认 8 进程），产出 input_ids/attention_mask/loss_mask（multiturn 另存 response_ranges `:85`）。
3. **装载**：`strategy.setup_dataloader` 包 `DistributedSampler`（带 consumed_samples 断点语义，见 `openrlhf/utils/distributed_sampler.py:73`）。
4. **消费**：`SFTTrainer.fit` 循环里 `collate_fn`（`sft_dataset.py:216`）把 list 转 batch tensor，`zero_pad_sequences` 补齐。

RM/DPO 线的偏好对流：`preprocess_data`（`reward_dataset.py:9`）拆 chosen/rejected/margin → `collate_fn`（`:179`）分别 pad 两支 → 训练器里 `concatenated_forward` 拼一批过模型（见 explain-04）。

PPO 线的 prompt 流：`PromptDataset` 产出 (datasource, prompt, label, image) → `SamplesGenerator._collect_prompt_batch`（`openrlhf/trainer/ppo_utils/samples_generator.py:16`）按训练批大小抽走 → vLLM 生成。

## 5 设计决策

- **argparse 放 `__main__` 块**（三个单线入口一致的 `:150`/`:161`/`:174` 守卫）：CLI 文件保持「上半 train(args) 纯函数、下半 argparse 数据表」的竖切——读参数表不用懂装配，读装配不用看参数。（推断）这也让 `hierarchize` 只在入口生效一次（`train_sft.py:306`），内部代码全部消费嵌套属性 `args.data.max_len`。
- **点分参数名＋hierarchize**：`--data.max_len` 这类带点 flag 让参数按子系统分组（data/model/train/ds/reward/vllm/rollout/algo…），`hierarchize`（`utils/config.py:12`）转成 `args.data.max_len` 嵌套访问——代价是 argparse 的 dest 是平的 `data.max_len` 字符串属性，必须经过折叠步骤。
- **RM 把 value_head_prefix 写进 config**（`train_rm.py:152-155`）：价值头属性名可由用户改（`--ds.value_head_prefix`），推理侧（`cli/serve_rm.py:26`）要按这个名字取头——写进 config 让 checkpoint 自描述，避免服务端再传一遍参数。
- **RewardDataset 的 is_dpo 分支**（`reward_dataset.py:192-195`）：DPO 要 chosen/rejected 同长度拼批做对比损失所以右对齐；RM 的 `get_llm_for_sequence_regression` 惯例是末位取分所以左对齐——同一个类两种 padding 语义是踩过坑之后的沉淀（不改范式只改 pad 方向，改动面最小）。
- **PromptDataset 的 datasource 列**（`prompts_dataset.py:83-89`）：默认 `"default"`，但留给上游按数据来源分组——用于按 datasource 统计奖励/优势（如分域看性能）。（推断）
- **train_ppo_ray 的二选一 import**（`:145-148`）：同步/异步训练器在**入口处**分流而不是运行时开关——两个类接口同名（fit/get_max_steps），但内部协作模型完全不同（串行 vs 生产者-消费者），编译期就定死比运行时切换更可 trace（AGENTS.md:5-8 的 agent 可追溯要求）。

## 6 新人提示

- 找某个 flag 的效果，路径是：`__main__` 块搜 flag 名（如 `train_sft.py:150` 起）→ 看它被塞进 `train(args)` 的哪个参数 → 在 train 里追 `args.xxx.yyy`。点分名前缀就是子系统名。
- 新增数据格式：先看 `blending_datasets`（`datasets/utils.py:10`）已支持的形态（脚本/文件/save_to_disk/ModelScope），多数情况转成 jsonl 就够了；要自定义字段映射再去对应 Dataset 的 `preprocess_data`（`sft_dataset.py:9`/`reward_dataset.py:9`）改 key。
- SFT 的三种口径别搞混：`pretrain_mode`（全序列计 loss，继续预训练）、普通（只对 response）、`multiturn`（逐轮 response_ranges）——由 `--model.pretrain_mode_enable` 与 `--data.multiturn` 控制（`train_sft.py:60/:62`）。
- DPO 的 ref_model 是独立 Actor（`train_dpo.py:42`），不是 shared head——显存翻倍，`--ref.offload`（`:51-52`）可以换速度。
- 改 RM 价值头名字时记得检查闭环：训练侧 `--ds.value_head_prefix`（`train_rm.py:33`）→ config 落盘（`:155`）→ 服务侧消费（`serve_rm.py:26`）三处一致，否则加载即 AttributeError。
- train_ppo_ray.py 771 行里 argparse 占了近 400 行（`:200` 之后几乎全是参数表），别被吓到——装配逻辑就 `:19-194` 这一段。
- `cli/__init__.py` 是空的：别试图 `from openrlhf.cli import train_sft`，直接模块路径执行或 `from openrlhf.cli.train_sft import train`。
