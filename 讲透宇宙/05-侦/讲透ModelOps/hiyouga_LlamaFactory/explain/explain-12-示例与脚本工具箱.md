# explain-12 · 示例与脚本：权重手术刀、格式转换器与度量尺（图谱层 15：139 文件，本篇覆盖其中 26 个代码文件）

> 覆盖层内 26 个代码文件：`examples/` 五文件（三个 extras 壳脚本＋qwen3 LoRA 范例＋GS1 数据准备）＋`scripts/` 二十一个独立工具（权重手术四件、checkpoint 转换七件、统计度量五件、推理测试三件、评测与基准两件）；层全量 139 文件，其余 113 个是 YAML/JSON/README 配置范例，不逐文件讲。这一层回答：**训练主线之外，这个仓自带的「一次性工具箱」怎么覆盖微调生态的边角活**。

## 1. 角色定位

scripts/ 是围绕主线的卫星工具群，按用途分五组：**权重手术**（llama_pro 层扩展/pissa_init PiSSA 初始化/loftq_init LoFTQ 量化初始化/qwen_omni_merge 合并导出）、**checkpoint 格式转换**（hf2dcp/dcp2hf 双向、megatron_merge、convert_ckpt/ 四件把别家权重改名换 config）、**度量统计**（stat_utils/ 五件：FLOPs/LR/MFU/PPL/长度分布）、**推理测试**（vllm_infer、api_example/ 两件打 OpenAI 兼容服务）、**其他**（bench_qwen 基准、eval_bleu_rouge 指标）。examples/ 则是「配置项→代码里的消费者」的对照标本：一个 35 行的 LoRA 脚本能让你逐行核对 hparams 的每个字段。权重手术与转换类独立可跑（`python scripts/xxx.py --help`，只依赖 transformers/torch）；度量与推理类七件（stat_utils 全部五件＋vllm_infer＋bench_qwen）真 import `src/llamafactory/` 的 data/hparams/model/chat 模块（grep 实证），复用主线管线。

## 2. 内部结构

**examples/（132 行）**：`examples/train_lora/qwen3_lora_sft.sh`（35 行）是入门范本——`MODEL_PATH=Qwen/Qwen3-4B-Instruct-2507`（`examples/train_lora/qwen3_lora_sft.sh:5`）＋`llamafactory-cli train`（`:7`）直灌命令行参数：stage sft（`:10`）、finetuning_type lora（`:12`）＋lora_rank 8（`:13`）、dataset identity,alpaca_en_demo（`:15`）、template qwen3_nothink（`:16`）、cutoff_len 2048（`:17`）——每个 flag 都能在 `src/llamafactory/hparams/` 找到消费者（explain-02）。三个 extras 壳脚本各 5-6 行：`examples/extras/fsdp_qlora/train.sh` 用 accelerate 起 FSDP 配置（`:4-6`，注释 `:2` 明言「DO NOT use GPTQ/AWQ model in FSDP+QLoRA」）；`examples/extras/llama_pro/expand.sh`（`:3-6`，`--num_expand 8`）调 `scripts/llama_pro.py` 扩 Llama-3-8B 八层；`examples/extras/pissa/init.sh`（`:3-5`）调 `scripts/pissa_init.py`。`examples/train_full/prepare_gs1_decision.py`（80 行）服务 decision 阶段（explain-05/06）：`prepare`（`examples/train_full/prepare_gs1_decision.py:24`，默认 seed=41）把采样 TRAIN 记录与原生两阶段计划求交（docstring `:15`）。

**权重手术四件（443 行）**：`scripts/llama_pro.py`（129 行）——`block_expansion`（`scripts/llama_pro.py:40`）复制 transformer 层并重编号（`change_name` `:36` 做 old_index→new_index 的名字手术），主干从 `:128` 起；`scripts/pissa_init.py`（86 行）——`quantize_pissa`（`scripts/pissa_init.py:30`）对 LoRA A/B 做奇异值分解初始化（SVD 量化版，训练前一次性准备）；`scripts/loftq_init.py`（88 行）——`quantize_loftq`（`scripts/loftq_init.py:30`）同思路的 LoFTQ 版（base 量化＋适配器拟合残差）；`scripts/qwen_omni_merge.py`（140 行）——`merge_lora`（`scripts/qwen_omni_merge.py:36`）＋`save_full_model`（`:90`），专治 Qwen-Omni 这类多组件模型 LoRA 合并后各部分分别保存的麻烦。

**checkpoint 转换七件（617 行）**：`scripts/hf2dcp.py`（63 行）`convert`（`scripts/hf2dcp.py:32`）HF→torch DistributedCheckpoint；`scripts/dcp2hf.py`（76 行）反向（`convert` `scripts/dcp2hf.py:33`）；`scripts/megatron_merge.py`（130 行）——`convert_mca_to_hf`（`scripts/megatron_merge.py:31`，MCA 训练产物回 HF）＋`convert`（`:64`）＋`main`（`:125`）三入口，对应 explain-06 的两条 Megatron 线的收官步；`scripts/convert_ckpt/llamafy_qwen.py`（165 行）——`save_weight`（`scripts/convert_ckpt/llamafy_qwen.py:39`，权重改名）＋`save_config`（`:113`，造 Llama 化 config）：`intermediate_size` 减半（`:122` 的 `// 2`，因为 Qwen 的 MLP gate+up 合并存储、Llama 分开）＋GQA 头数换算（`:127` 的 `hidden_size // kv_channels`）——**两处是「Qwen→Llama 骨架等价性」的数值核心**；`scripts/convert_ckpt/llamafy_baichuan2.py`（112 行）同构（`save_weight` `:31`/`save_config` `:76`/总入口 `llamafy_baichuan2` `:91`）；`scripts/convert_ckpt/tiny_qwen3.py`（32 行）与 `scripts/convert_ckpt/tiny_llama4.py`（39 行）是**微型模型生成器**——前者 `Qwen3Config` 四层小模型（`scripts/convert_ckpt/tiny_qwen3.py:20-27`，hidden_size=1408/4 层/16 头），从 `Qwen/Qwen3-4B-Instruct-2507` 取 tokenizer（`:19`）、推到 `llamafactory/tiny-random-qwen3`（`:31`）；后者双 config（vision `scripts/convert_ckpt/tiny_llama4.py:19-26`＋text `:27-36`，含 `num_local_experts=2` `:35`）造 tiny Llama-4 MoE 多模态。

**stat_utils/（511 行）**：`cal_flops.py`（49 行）`calculate_flops`（`scripts/stat_utils/cal_flops.py:26`）；`cal_lr.py`（98 行）`calculate_lr`（`scripts/stat_utils/cal_lr.py:37`，按数据量/epoch/批大小反推学习率）；`cal_mfu.py`（161 行）三段——模型 FLOPs `compute_model_flops`（`scripts/stat_utils/cal_mfu.py:29`）＋设备峰值 `compute_device_flops`（`:86`，按 GPU 型号查硬编码峰值表，其余型号直接抛 `NotImplementedError`）＋比值 `calculate_mfu`（`:101`）；`cal_ppl.py`（134 行）——import 主线四模块（`scripts/stat_utils/cal_ppl.py:25-28`）：`PairwiseDataCollatorWithPadding(MultiModalDataCollatorForSeq2Seq)`（`scripts/stat_utils/cal_ppl.py:32`）直接继承数据层 collator（explain-03），`calculate_ppl`（`:55`）；`length_cdf.py`（69 行）`length_cdf`（`scripts/stat_utils/length_cdf.py:25`，切长分布 CDF——定 cutoff_len 的依据）。

**推理/评测/基准（674 行）**：`scripts/vllm_infer.py`（280 行，本层最长）——`vllm_infer`（`scripts/vllm_infer.py:47`）离线批量推理（含视频参数判别 `_need_video_kwargs` `:39`）；`scripts/api_example/test_toolcall.py`（77 行）——`calculate_gpa`（`scripts/api_example/test_toolcall.py:25`）注册为工具、`main`（`:34`）向本地 API 服务发工具调用请求，是 `src/llamafactory/api/`（explain-07）的活体测试；`scripts/api_example/test_image.py`（65 行）`main`（`scripts/api_example/test_image.py:24`）多模态图传；`scripts/bench_qwen.py`（173 行）——`DummyDataset`（`scripts/bench_qwen.py:32`）＋自备 collator（`:79`）＋`bench_qwen`（`:119`）吞吐基准；`scripts/eval_bleu_rouge.py`（79 行）`compute_metrics`（`scripts/eval_bleu_rouge.py:35`）＋`main`（`:61`）读生成结果算 BLEU/ROUGE。

## 3. 外部连接

- **依赖呈两极**：21 个脚本里 14 个零 import 主线（权重手术四件、转换七件、api_example 两件、eval_bleu_rouge 一件——只依赖 transformers/torch），7 个重依赖主线：stat_utils 五件全量（如 `scripts/stat_utils/cal_lr.py:27-30` 四连 import）＋`scripts/vllm_infer.py:26-31`（6 连）＋`scripts/bench_qwen.py:25-29`（5 连），覆盖 data/hparams/model/chat/train 五个子包——度量与推理必须与训练同口径，一次性手术则追求解耦。
- **examples→主线**：`examples/train_lora/qwen3_lora_sft.sh:7` 的 `llamafactory-cli train` 落到 `src/llamafactory/launcher.py` 的 train 命令（explain-02）；`examples/extras/fsdp_qlora/train.sh:6` 直接跑 `src/train.py`（torchrun/accelerate 重入路径）。
- **脚本↔回调对**：`examples/extras/pissa/init.sh` 产出的初始化权重被训练时 `src/llamafactory/train/callbacks.py:140` 的 `PissaConvertCallback` 在存档时转换（explain-05）——init 脚本与 callback 是同一功能的「训练前/训练中」两半；llama_pro 只有「训练前」这一半：扩出来的层靠 `freeze_trainable_layers`（`src/llamafactory/hparams/finetuning_args.py:23`，正数＝最后 n 层可训）只训新层，没有收尾回调。
- **megatron_merge ↔ 高级后端**：`scripts/megatron_merge.py:31` 的 MCA 产物回转对应 explain-06 两条 Megatron 线的输出侧；hf2dcp/dcp2hf 服务 FSDP2 的 DCP 格式（v1 fsdp2 引擎的 checkpoint，explain-11）。
- **tiny 模型 ↔ 测试**：`scripts/convert_ckpt/tiny_qwen3.py:31` 推到 Hub 的 `llamafactory/tiny-random-qwen3` 是 tests/（未入图）与 CI 的常驻小模型——「本地造、Hub 存、测试用」的供给线。
- vllm_infer/api_example 是 `src/llamafactory/chat/vllm_engine.py` 与 `src/llamafactory/api/app.py`（explain-07）的对应客户端。

## 4. 数据流

一次「Qwen 原始权重→可训练 Llama 化模型」：`scripts/convert_ckpt/llamafy_qwen.py:144` 的 `llamafy_qwen` 入口 → `save_weight`（`:39`）把 `wte/q/kv` 等 Qwen 命名逐张量改成 `embed_tokens/q_proj/k_proj`（Llama 命名）→ `save_config`（`:113`）逐键翻译 config（`:118-130` 一屏字典赋值：`:122` 中间维减半、`:127` GQA 头数推导）→ 产出的模型可直接被 `examples/train_lora/qwen3_lora_sft.sh` 类脚本消费。PiSSA 路线则是：先 `scripts/pissa_init.py:30` 对目标层做 SVD 得初始化适配器 → 训练 → 存档时 `PissaConvertCallback`（`src/llamafactory/train/callbacks.py:140`）自动换算回标准形式——脚本负责「进」，回调负责「出」。度量侧：`scripts/stat_utils/length_cdf.py:25` 先量数据切长分布定 cutoff_len → 训练完 `scripts/stat_utils/cal_mfu.py:101` 用日志里的吞吐除以 `scripts/stat_utils/cal_flops.py:26` 的模型 FLOPs 与 `scripts/stat_utils/cal_mfu.py:86` 的设备峰值——「配置→训练→复盘」的度量闭环全在这五个 stat_utils 里。

## 5. 设计决策

- **工具独立成 scripts/ 而非塞进包内**：一次性操作（层扩展/格式转换）与可复用库（src/）分离——scripts 不进包、也不被包内代码 import，版本升级时坏掉也只影响自己。
- **「数值核心就两行」的转换哲学**：llamafy_qwen 的全部魔法浓缩在 `scripts/convert_ckpt/llamafy_qwen.py:122`（`// 2`）与 `:127`（`hidden_size // kv_channels`）两处算术——跨骨架转换的本质是少数几个 config 语义差，其余全是改名机械活。
- **tiny 模型生成器双份**（tiny_qwen3/tiny_llama4）：CI 需要秒级跑通的多模态/MoE 微型模型，上游 transformers 的 config 类一变就要重生成——独立脚本比仓里存权重灵活（权重推 Hub 缓存，脚本管再生成）。
- **同一功能训练前/训练后各一半**（pissa_init 脚本＋PissaConvertCallback；loftq_init 只有前一半——`src/llamafactory/` 里检索不到 loftq 字样，没有对应的收尾回调）：初始化是一次性重计算（要全权重 SVD），放训练循环外；转换是例行收尾，放回调——按「何时需要算」切分归属。
- **度量/推理脚本成建制 import 主线**：stat_utils 五件与 vllm_infer/bench_qwen 共 7 件直接用主线模块——PPL/长度分布必须与训练逐 token 同口径（padding/mask 语义一致），复刻一份必致口径漂移；真正解耦的是权重手术与转换类（14 件零依赖），「按是否要与训练同口径」切分依赖策略。
- **shell 范例用命令行长参数而非 YAML**：`examples/train_lora/qwen3_lora_sft.sh:8-35` 全部 `--flag value`——新手能逐个 flag 搜到 hparams 定义，YAML 则少一层可发现性；仓内 YAML 范例在 examples/ 其他子目录（未入图）补足。

## 6. 新人提示

- 第一次跑 LoRA：照抄 `examples/train_lora/qwen3_lora_sft.sh` 改 MODEL_PATH 与 dataset 即可——35 行里每个 flag 都能在 `src/llamafactory/hparams/` 的三个 dataclass（explain-02）里找到字段与默认值，对照读一遍等于复习全部常用超参。
- Qwen 模型经 llamafy 后精度异常：先查 `scripts/convert_ckpt/llamafy_qwen.py:122` 的减半是否与你的 checkpoint 版本匹配（老 Qwen 系 kv_channels 命名有差异），`:127` 的 GQA 推导错一个头数就是静默的精度崩塌。
- 定 cutoff_len 别拍脑袋：先跑 `scripts/stat_utils/length_cdf.py:25` 看 CDF（比如 95 分位），截太短切语义、太长费显存——这是 stat_utils 最常用的一个。
- MFU 数字对不上：`scripts/stat_utils/cal_mfu.py:86` 的设备峰值表是硬编码的 GPU 型号峰值，新型号要自己补——先核这张表再怀疑训练慢。
- FSDP2/DCP 权重拿去 vLLM 用：`scripts/dcp2hf.py:33` 先转回 HF safetensors，vLLM 不认 DCP 目录；Megatron 线产物同理走 `scripts/megatron_merge.py:64`。
- tiny 模型重新生成：transformers 升级后 `scripts/convert_ckpt/tiny_qwen3.py:20-27` 的 config 参数可能失效（构造器签名变化），跑挂了先看 transformers 版本再改参数——这两个脚本是「跟上 transformers 演进」的哨兵。
