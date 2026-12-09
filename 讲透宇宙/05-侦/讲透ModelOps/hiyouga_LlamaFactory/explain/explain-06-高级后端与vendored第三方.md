# explain-06 · v0 高级训练后端与 vendored 第三方（图谱层 7＋层 10：16＋11 文件）

> 覆盖 27 个文件级节点：`train/` 下四条非默认训练线（hyper_parallel/mca/megatron_bridge/decision）＋ `third_party/`（triton 八文件＋muon 两文件）。这一层回答：**默认 transformers 训练循环之外，本仓还养了哪些专门武器**。

## 1. 角色定位

高级后端是「用换引擎代替调参数」的四条并行路线：hyper_parallel 把序列并行的 CP（Context Parallel）引入 SFT/PT；MCA（mcore_adapter）与 Megatron Bridge 是 Megatron 系大规模训练的两种接法；decision 是 GS1 决策微调的专属线。third_party 则是**vendored 代码**——从 fla-org（Songlin Yang/Yu Zhang 的线性注意力库，版权头实证 `src/llamafactory/third_party/triton/chunk_delta_h.py:2`）搬来的 DeltaNet/Gated DeltaRule Triton 核与 Keller Jordan 的 Muon 优化器，避免外部依赖漂移。四条后端全部从 `tuner.py` 的三开关分岔，third_party 被模型侧前向与优化器侧消费。

## 2. 内部结构

**分岔总闸**（承自 explain-05）：`src/llamafactory/train/tuner.py:92` 起——`use_hyper_parallel`（仅 pt/sft，`:93-94` 缺包 ImportError）、`use_megatron_bridge`（`:104-120`，mb_args 缺失时 ValueError）、`use_mca`（`:122` 起，pt/sft/dpo 三阶段）。三开关互斥 elif，命中即整段替换 `_training_function` 的默认路径。

**hyper_parallel 五文件（1,252 行）**：

- `train/hyper_parallel/workflow.py`（288 行）：`_prepare_hp_args`（`src/llamafactory/train/hyper_parallel/workflow.py:44`）翻译训练参数；`run_pt`（`:95`）与 `run_sft`（`:173`）两条装配线。
- `train/hyper_parallel/trainer.py`（644 行，本层最长）：`HyperParallelTrainer`（`src/llamafactory/train/hyper_parallel/trainer.py:345`，继承 CustomSeq2SeqTrainer）是主体；CP（上下文并行）配套——`_shard_inputs_for_cp`（`:108`）按 cp_mesh 切输入、`_pad_inputs_for_model_cp`（`:138`）、`_build_cp_shift_labels`（`:167`，标签移位跨 CP 边界）、`_enable_cp_causal_lm_loss`（`:186`）、`_CPBatchRepeatedBatchSampler`（`:264`，CP 下 batch 重复采样）与 `_CPDataLoaderLengthProxy`（`:324`）；Muon 桥 `_create_hyper_muon_optimizer`（`:72`）。
- `train/hyper_parallel/loader.py`（162 行）：`load_hyper_parallel_model`（`src/llamafactory/train/hyper_parallel/loader.py:93`）＋Conv3D 兼容校验（`:71`）＋按 config 选模型类（`:60`）。
- `train/hyper_parallel/model_registry.py`（140 行）：`_get_qwen3_moe_parallel_plan`（`src/llamafactory/train/hyper_parallel/model_registry.py:25`）与 `_get_qwen3_vl_moe_parallel_plan`（`:58`）两份模型并行计划，`apply_model_parallel_plan`（`:134`）按 model_type 应用——**白名单目前只有 Qwen3 MoE 家族**。

**mca 三文件（449 行）**：`train/mca/workflow.py`（358 行）——`_check_model_support`（`src/llamafactory/train/mca/workflow.py:93`）、`_freeze_model_parameters`（`:112`）、`_build_meta_hf_model_for_collator`（`:142`，为 collator 造 meta 模型省显存）、`run_pt`/`run_sft`/`run_dpo`（`:163`/`:215`/`:281`）；`train/mca/trainer.py`（73 行）`CustomMcaTrainer(McaTrainer)`（`src/llamafactory/train/mca/trainer.py:26`）薄适配层。

**megatron_bridge 四文件（1,449 行）**：

- `train/megatron_bridge/config_builder.py`（708 行）：配置翻译器——`build_pretrain_config`（`src/llamafactory/train/megatron_bridge/config_builder.py:567`）与 `build_sft_config`（`:626`）两个总装入口；细节件包括 lr scheduler 映射（`:42`）、warmup/decay 推算（`:52`/`:69`）、PEFT 配置（`:207`）、GPT/微调数据集配置（`:227`/`:254`）、checkpoint 续训判定（`:282-290`）、apex 融合安全检查（`:420-429`）、模型并行度应用（`:450`）。
- `train/megatron_bridge/dataset_export.py`（344 行）：把 HF 数据集导出成 Megatron 认的 jsonl——`export_dataset_for_megatron_bridge`（`src/llamafactory/train/megatron_bridge/dataset_export.py:285`）主入口，聊天模板注入 generation 块（`:50`/`:80`），角色映射 `_role_to_sharegpt`（`:205`）、stale memmap 索引清理（`:255`）。
- `train/megatron_bridge/workflow.py`（379 行）：`run_pt`（`src/llamafactory/train/megatron_bridge/workflow.py:287`）与 `run_sft`（`:330`）；安全件——`_check_backend_available`（`:96`）、HF checkpoint 双向转换 `_maybe_export_hf_checkpoint`（`:242`）、主进程同步执行 `_run_on_main_process`（`:65`）、两个 monkey-patch（dist checkpoint 预载 `:107`、dataset helper 编译 `:130`）。

**decision 四文件（427 行）**：`train/decision/workflow.py`（192 行）——`run_decision`（`src/llamafactory/train/decision/workflow.py:127`）总入口，前置 `validate_decision_args`（`:63`）与 `configure_decision_model`（`:94`，改造模型头为决策输出）；`train/decision/trainer.py`（110 行）`decision_loss`（`src/llamafactory/train/decision/trainer.py:22`，Brier 加权）＋`DecisionTrainer(CustomSeq2SeqTrainer)`（`:31`）；`train/decision/data.py`（107 行）`load_decision_dataset`（`src/llamafactory/train/decision/data.py:35`）＋`DecisionDataCollator`（`:95`）。

**third_party 十一文件（3,326 行）**：

- `third_party/triton/` 八文件：线性注意力（DeltaNet/gated delta rule）的 chunked Triton 实现——`chunk_delta_h.py`（594 行，核心状态递推）、`chunk_o.py`（617 行，输出块计算）、`chunk_scaled_dot_kkt.py`（359 行）、`wy_fast.py`（387 行，WY 表示快速变换）、`chunk_gated_delta_rule.py`（347 行）、`solve_tril.py`（272 行，下三角求解）、`cumsum.py`（147 行）、`utils.py`（359 行，`tensor_cache` `src/llamafactory/third_party/triton/utils.py:39`、chunk 索引/偏移准备 `:98-107`/`:251`、NPU 属性探测 `get_npu_properties` `:358`、shared mem 探测 `:267-301`——**这组核同时支持 NPU 后端**）。
- `third_party/muon/muon.py`（226 行）：`zeropower_via_newtonschulz5`（`src/llamafactory/third_party/muon/muon.py:48`，牛顿-舒尔茨迭代求零空间幂）＋`Muon(torch.optim.Optimizer)`（`:76`）——被 `src/llamafactory/train/trainer_utils.py:498` 的 `_create_muon_optimizer` 与 hyper_parallel 的 CP 版（`src/llamafactory/train/hyper_parallel/trainer.py:72`）两处消费。
- `third_party/__init__.py` 0 字节；`third_party/muon/__init__.py`（18 行）导出 Muon。

## 3. 外部连接

- **上游**：`src/llamafactory/train/tuner.py:92-130` 三开关（开关本体是 `hparams/finetuning_args.py` 的 use_hyper_parallel/use_mca/use_megatron_bridge 字段＋`src/llamafactory/hparams/parser.py:435-447` 的环境变量翻译）；launcher 层 `USE_MCA`/`USE_MEGATRON_BRIDGE` 强制 torchrun（explain-02 第 2 节）为这三条线铺路。
- **下游**：hyper_parallel 消费 `model/` 的加载（loader.py 例外：走自己的 `load_hyper_parallel_model`）；megatron_bridge 消费 explain-03 的对齐数据集（`_load_aligned_datasets` `src/llamafactory/train/megatron_bridge/workflow.py:154`）再导出 jsonl；decision 复用 `CustomSeq2SeqTrainer` 血统。
- **外部包边界**：hyper_parallel/mcore-adapter/megatron-bridge 三个包都是 pip 可选依赖（`src/llamafactory/train/tuner.py:93-94/105-109/123-124` 的报错文案即安装指引），本仓只做适配层。
- **third_party 消费者**：triton 八核被 `model/patcher.py` 的 `_check_fla_dependencies`（`src/llamafactory/model/patcher.py:64`，fla 相关补丁）与 qwen3.5 前向补丁线引用；`get_npu_properties`（`src/llamafactory/third_party/triton/utils.py:358`）说明 vendored 时专门加了 NPU 支持——与 `requirements/triton_ascend.txt`（explain-01）呼应。
- decision 的数据准备脚本在 `examples/train_full/prepare_gs1_decision.py`（图谱层 15）。

## 4. 数据流

以 Megatron Bridge SFT 为例：`USE_MEGATRON_BRIDGE=1` 启动 → launcher 强制 torchrun → `get_train_args` 走 `_parse_train_mbridge_args`（`src/llamafactory/hparams/parser.py:437-445`）产出 `MegatronBridgeArguments` → `run_sft`（`src/llamafactory/train/megatron_bridge/workflow.py:330`）→ `_load_aligned_datasets`（`:154`）拿 explain-03 的标准格式 → `export_dataset_for_megatron_bridge`（`src/llamafactory/train/megatron_bridge/dataset_export.py:285`）落 jsonl＋注入 generation 块的 chat template → `build_sft_config`（`src/llamafactory/train/megatron_bridge/config_builder.py:626`）把 training_args 逐项翻译成 Megatron 配置（lr scheduler 映射、warmup 推算、PEFT 配置）→ Megatron 训练循环 → `_maybe_export_hf_checkpoint`（`src/llamafactory/train/megatron_bridge/workflow.py:242`）把 Megatron 权重转回 HF 格式。hyper_parallel 线的关键流在 trainer 内部：每个 batch 经 `_shard_inputs_for_cp`（`src/llamafactory/train/hyper_parallel/trainer.py:108`）切给各 CP rank，loss 由 `_enable_cp_causal_lm_loss`（`:186`）保证跨片正确。

## 5. 设计决策

- **两种 Megatron 接法并存**（MCA 适配器 vs Megatron Bridge 直连）说明这是活跃实验区：MCA 走 mcore-adapter 包的 `McaTrainer`（薄适配 `src/llamafactory/train/mca/trainer.py:26`），Bridge 自己做配置翻译与数据导出（708 行 config_builder）——前者省事、后者可控，用户按 `USE_MCA`/`USE_MEGATRON_BRIDGE` 二选一。
- **模型白名单显式化**：`model_registry.py` 只登记 Qwen3 MoE 两族（`:25`/`:58`）、MCA/Bridge 各有 `_check_model_support`（`src/llamafactory/train/mca/workflow.py:93`、`src/llamafactory/train/megatron_bridge/workflow.py:51`）——高级后端不承诺全家桶，支持面以代码清单为准。
- **vendored 而非依赖**：triton 核与 Muon 直接进 `third_party/`（版权头保留原作者 `src/llamafactory/third_party/triton/chunk_delta_h.py:2`），换来的是可以魔改（NPU 支持、与 CP 的集成）而不动上游——代价是上游 bugfix 要手工同步。
- **decision 的低调存在**：代码可达（`src/llamafactory/train/tuner.py:142-145`）、常量不登记（explain-02 勘误）、惰性 import——半实验状态的最诚实表达。
- **CP 线的复杂度集中在 trainer**（644 行里近 300 行是 `_shard/_pad/_shift/_sampler` 四件套）：上下文并行要同时解决数据切分、标签移位、采样重复三个问题，缺一即错——这段是读懂序列并行的活教材。

## 6. 新人提示

- 跑高级后端前先 `llamafactory-cli env` 确认包在不在（`src/llamafactory/extras/env.py:25`）；报错文案（`src/llamafactory/train/tuner.py:94/106-109/124`）自带安装命令，直接抄。
- 模型不在支持列表的报错来自 `_check_model_support`（两条线各一处）——想扩支持面，MCA/Bridge 线改各自的检查函数，hyper_parallel 线要写新的 parallel plan（对照 `src/llamafactory/train/hyper_parallel/model_registry.py:25` 的 Qwen3 MoE 范例）。
- 读 Megatron Bridge 别从 config_builder 顺读（708 行会迷路）：从 `build_sft_config`（`src/llamafactory/train/megatron_bridge/config_builder.py:626`）倒着看它调了哪些 `_apply_*`/`_resolve_*`。
- triton 核调试先看 `third_party/triton/utils.py` 的设备探测（`:157-216`）——`get_available_device`/`map_triton_backend_to_torch_device` 决定核走 GPU 还是 NPU 路径，很多「跑不起来」是这里判错了设备。
- Muon 优化器有两个入口：普通训练走 `src/llamafactory/train/trainer_utils.py:498`，hyper_parallel CP 训练走 `src/llamafactory/train/hyper_parallel/trainer.py:72`——行为有差异（后者为 CP 做了分片适配），别混用。
