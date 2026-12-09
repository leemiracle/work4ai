# explain-05 · v0 六阶段训练主线（图谱层 6：27 文件）

> 覆盖 27 个文件级节点：`src/llamafactory/train/` 根六文件（tuner/callbacks/trainer_utils/fp8_utils/test_utils/__init__）＋六阶段目录 pt/sft/rm/ppo/dpo/kto 各 3-4 文件。这一层回答：**run_exp 拿到强类型参数后，一个训练任务怎么跑完**。

## 1. 角色定位

训练层是 v0 的「主战场」。六个经典阶段（PT 续训/SFT 监督/RM 奖励模型/PPO 强化/DPO 偏好优化/KTO 偏好优化）各自是一个「workflow＋trainer」二元组：workflow 负责装配（加载数据/模型/collator、组装 Trainer），trainer 负责改写训练循环（损失函数/生成逻辑/指标）。根目录三件公共设施为六阶段共享：tuner.py 是总调度，callbacks.py 是七个训练钩子，trainer_utils.py 是优化器与损失函数工具箱。高级后端（hyper_parallel/mca/megatron_bridge/decision）不在本层——图谱把它们划进层 7（见 explain-06）。

## 2. 内部结构

**总调度**：`src/llamafactory/train/tuner.py`（376 行）——`run_exp`（`src/llamafactory/train/tuner.py:167`）先经三后端开关判定（`src/llamafactory/train/tuner.py:92`/`src/llamafactory/train/tuner.py:104`/`src/llamafactory/train/tuner.py:122` 分别走 hyper_parallel/Megatron Bridge/MCA 的专属训练分支），常规路径到 `_training_function`（`:69`）按 `finetuning_args.stage` 分派：pt（`:138-139`）→sft（`:140-141`）→**decision（`:142-145`，惰性 import）**→rm（`:146-147`）→ppo（`:148-149`）→dpo（`:150-151`）→kto（`:152-153`），未知阶段 ValueError（`:155`）。收尾：ray 已初始化则不销毁进程组（`:157-158`）、分布式 barrier（`:160` 附近）。`export_model`（`:180`）是权重合并导出入口；`:281-284` 处理 Ollama 输出、`:287` 起 Ray Worker 路径、`:312` `_ray_training_function`。

**六阶段 workflow**（装配线，结构同构）：

- `train/sft/workflow.py`（160 行）是模板：`run_sft`（`src/llamafactory/train/sft/workflow.py:41`）→ `load_tokenizer`（`:49`）→ `load_model`（`:53`，`do_train` 决定 is_trainable）→ 数据集/collator 装配 → `CustomSeq2SeqTrainer`（`:106`）→ train/save/plot_loss 收尾。
- `train/pt/workflow.py`（101 行）与 sft 几乎同构（无 generate 侧配置）；`train/rm/workflow.py` 装配奖励模型（`create_reward_model`）；`train/dpo/workflow.py` 与 `train/kto/workflow.py` 是偏好数据线（PairwiseDataCollatorWithPadding/KTODataCollatorWithPadding，见 explain-03）。
- `train/ppo/workflow.py`（79 行）最特殊：`run_ppo`（`src/llamafactory/train/ppo/workflow.py:34`）同时装配 policy/ref/reward 三模型，`ppo_trainer.ppo_train`（`:72`）驱动循环、`fix_valuehead_checkpoint`（`:75`）、`save_state`（`:77`）、`plot_loss(…, keys=["loss", "reward"])`（`:79`）。

**六阶段 trainer**（循环改写，差异所在）：

- `train/sft/trainer.py`（230 行）：`CustomSeq2SeqTrainer`（`src/llamafactory/train/sft/trainer.py:47`）继承 transformers `Seq2SeqTrainer`——自定义 compute_loss（packing/NEFTune）、prediction_step 的 generate 路径。
- `train/pt/trainer.py`（93 行）：`CustomTrainer`（`src/llamafactory/train/pt/trainer.py:33`）最薄，仅改 loss 聚合。
- `train/rm/trainer.py`（150 行）：`PairwiseTrainer`（`src/llamafactory/train/rm/trainer.py:43`）成对 compute_loss＋`compute_metrics` 接 accuracy（metric 是 `src/llamafactory/train/rm/metric.py:28` 的 `ComputeAccuracy` 类）。
- `train/ppo/trainer.py`（518 行，最长）：`CustomPPOTrainer`（`src/llamafactory/train/ppo/trainer.py:64`）双继承 `PPOTrainer, Trainer`——`ppo_train` 主循环（ rollout→打分→优势估计→policy 更新）全在这；工具 `train/ppo/ppo_utils.py`（80 行）提供 rollout 截断等。
- `train/dpo/trainer.py`（349 行）：`CustomDPOTrainer`（`src/llamafactory/train/dpo/trainer.py:44`）改写 DPO 损失族（IPO/SimPO 等变体经 `finetuning_args.pref_beta` 等参数切换）。
- `train/kto/trainer.py`（312 行）：`CustomKTOTrainer`（`src/llamafactory/train/kto/trainer.py:43`）KTO 的期望-边界损失与 chosen/rejected 不均衡采样。
- `train/sft/metric.py`（134 行）是 `compute_metrics` 的实现地（`src/llamafactory/train/sft/metric.py:62` 的 `ComputeAccuracy` 类与 `:88` 的 `ComputeSimilarity`，加 `:47` 的 `eval_logit_processor`；`src/llamafactory/train/sft/workflow.py:28` 导入后在 `predict_with_generate` 开启时供 `CustomSeq2SeqTrainer` 的评估循环使用）；`train/rm/metric.py`（51 行）同理以 `src/llamafactory/train/rm/metric.py:28` 的 `ComputeAccuracy` 给 `PairwiseTrainer` 供准确率（`src/llamafactory/train/rm/workflow.py:58`）；`test_utils.py` 为 tests/（未入图谱）提供装配便利函数。六个阶段目录的 `__init__.py` 都只做一件事：re-export 各自的 run_* 与 trainer 类，供 `tuner.py` 顶层 import——例如 `train/dpo/__init__.py` 导出 `run_dpo`。

**公共设施三件**：

- `train/callbacks.py`（642 行）七个 `TrainerCallback`：`FixValueHeadModelCallback`（`src/llamafactory/train/callbacks.py:108`，vhead 权重保存修复）、`SaveProcessorCallback`（`:122`，随 checkpoint 存 processor）、`PissaConvertCallback`（`:140`，PiSSA 适配器转换）、`LogCallback`（`:182`，LlamaBoard 进度与 loss 曲线数据源）、`TorchProfilerCallback`（`:351`）、`ReporterCallback`（`:443`）、`ModuleProfilerCallback`（`:501`，`RECORD_VRAM` 时逐模块显存画像）。
- `train/trainer_utils.py`（978 行）工具箱：模型侧 `create_ref_model`（`src/llamafactory/train/trainer_utils.py:116`）与 `create_reward_model`（`:151`，DPO/PPO 共用）；**六个自定义优化器工厂**——GaLore（`:200`）、Apollo（`:288`）、LoRA+（`:372`）、BAdam（`:412`）、AdamMini（`:473`）、Muon（`:498`），统一由 `create_custom_optimizer`（`:527`）按 `finetuning_args` 分派、`create_custom_scheduler`（`:551`）配调度器；损失函数库 `get_batch_logps`（`:592`）、DFT（`:639`/`:658`）、aSFT（`:686`/`:720`）、EAFT（`:768`/`:790`）、KL 散度（`:743`）——这是 SFT 变体损失的集中地；Ray 集群工具（placement group `:894` 起）；`nested_detach`（`:829`）与 `get_swanlab_callback`（`:848`）。
- `train/fp8_utils.py`（229 行）五函数：`create_fp8_kwargs`（`src/llamafactory/train/fp8_utils.py:29`）、`get_fp8_mixed_precision`（`:108`）、`configure_fp8_environment`（`:120`）、`verify_fp8_status`（`:155`，训练前校验 accelerator 的 fp8 状态并告警）、`patch_accelerator_for_fp8`（`:185`）——服务 `TrainingArguments` 的 Fp8Arguments（explain-02），需 MS-AMP 后端。

## 3. 外部连接

- **上游**：`launcher.py`/torchrun 重入（explain-02 第 3 节）最终都落在 `run_exp`；WebUI Runner 拉起的子进程也是它。
- **下游**：六 workflow 消费 explain-03 的 DatasetModule/collator 与 explain-04 的 load_model/init_adapter；PPO 消费 `model_utils/valuehead.py`；指标落盘后被 `extras/ploting.py` 的 `plot_loss` 画图。
- **横向**：`trainer_utils.create_custom_optimizer` 的六个工厂与 `hparams/finetuning_args.py` 的 GaloreArguments/ApolloArguments/BAdamArgument/SwanLabArguments mixin（explain-02）一一呼应——参数声明在 hparams、消费在这层。高级后端从 `src/llamafactory/train/tuner.py:92`/`:104`/`:122` 三开关分岔（explain-06 展开）。decision 阶段（`:142-145`）虽在 tuner 分派表里，其四个文件却在图谱层 7——「阶段」与「后端」在图上不同层，但调度点同在 tuner。
- Ray 线：`src/llamafactory/train/trainer_utils.py:894-949` 的 placement/sort 工具被 `src/llamafactory/train/tuner.py:287` 的 Worker 路径消费。

## 4. 数据流

以 DPO 任务为例：`run_exp`（`src/llamafactory/train/tuner.py:167`）→ 参数校验 → `run_dpo` → workflow 装配（tokenizer/model（is_trainable=True，init_adapter 完成 LoRA 注入）＋`create_ref_model`（`src/llamafactory/train/trainer_utils.py:116`，LoRA 态免加载直接锚定 base）＋PairwiseDataCollatorWithPadding）→ `CustomDPOTrainer`（`src/llamafactory/train/dpo/trainer.py:44`）训练循环里逐 batch 取 chosen/rejected 两路 logits → 损失（含 pref_beta 温度）→ LogCallback（`src/llamafactory/train/callbacks.py:182`）把 loss 写进 trainer_state → checkpoint 保存时 SaveProcessorCallback（`:122`）补 processor、FixValueHeadModelCallback（`:108`）保证 vhead 不丢 → 收官 `create_modelcard_and_push`（`src/llamafactory/train/trainer_utils.py:87`）。PPO 则多一条内环：每个 step 先 rollout 生成（`src/llamafactory/train/ppo/trainer.py:64` 的生成路径）→ reward model 打分 → GAE 优势 → policy 梯度更新。

## 5. 设计决策

- **workflow/trainer 二分**：装配与循环分离，六阶段可对照阅读——看「用了哪些组件」读 workflow，看「损失与生成怎么改」读 trainer。新加阶段＝复制一个二元组目录＋tuner.py 一行分派。
- **trainer 继承 transformers/trl 基类而非重写**：`CustomDPOTrainer(DPOTrainer)`（`src/llamafactory/train/dpo/trainer.py:44`）、`CustomPPOTrainer(PPOTrainer, Trainer)`（`src/llamafactory/train/ppo/trainer.py:64`）——升级上游时本仓改动面最小；代价是必须追上游 API 变化（trl 版本区间由 `src/llamafactory/extras/misc.py:112` 的 check_dependencies 钉住）。
- **SFT 变体损失集中放 trainer_utils**（`src/llamafactory/train/trainer_utils.py:592-826` 的 `get_batch_logps` 与 DFT／aSFT／EAFT 族）而不是散在各 trainer——`CustomSeq2SeqTrainer.compute_loss` 按参数选型，六阶段都能复用。
- **fp8 独立成 utils 且训练前 verify**（`src/llamafactory/train/fp8_utils.py:155`）：MS-AMP 的 fp8 环境很多隐式失败，`verify_fp8_status` 把静默降级变成显式告警——防御式设计。
- **decision 阶段惰性 import**（`src/llamafactory/train/tuner.py:143`）：GS1 决策线依赖较重（`requirements/gs1.txt` 整套钉版），只有真选 decision 才加载——与常量表不登记 decision（explain-02 第 5 节勘误）互为表里：代码上可达、产品面（WebUI/常量表）不暴露。
- `plot_loss` 的 keys 参数按阶段定制（PPO 是 `["loss","reward"]`，`src/llamafactory/train/ppo/workflow.py:79`）——回调数据结构设计时就把多指标曲线考虑进去了。

## 6. 新人提示

- 读代码顺序建议：先 `src/llamafactory/train/tuner.py:138-153` 的分派表建立全景，再挑你最熟的阶段读 workflow（全部从 `load_tokenizer` 开始，结构一致），最后读该阶段 trainer 的 `compute_loss`——这是每个阶段的「灵魂函数」。六阶段代码量差距大（pt/trainer.py 93 行 vs ppo/trainer.py 518 行），从 pt 入门、以 ppo 毕业是省力路线。
- loss 曲线不显示/Board 没进度：查 `LogCallback`（`src/llamafactory/train/callbacks.py:182`）是否在 callbacks 列表里（`run_exp` 会按 `finetuning_args.report_to` 组装）。
- 想知道某优化器（如 GaLore）何时生效：`create_custom_optimizer`（`src/llamafactory/train/trainer_utils.py:527`）的分派条件就是答案，参数默认值回 `src/llamafactory/hparams/finetuning_args.py:263` 的 GaloreArguments 查签名行。
- PPO 调试先看三模型装配（`src/llamafactory/train/ppo/workflow.py:34`）：reward/ref 是否加载成功（日志里 create_ref_model 的输出）比看 trainer 循环更快定位多数失败。生成质量异常时先查 `ppo/ppo_utils.py`（80 行）里的 rollout 截断与长度处理，再怀疑 reward。
- 写新阶段别忘 `__init__.py` 导出 run_* 函数——tuner 的顶层 import（`src/llamafactory/train/tuner.py:1` 附近）依赖各阶段包的 re-export。
