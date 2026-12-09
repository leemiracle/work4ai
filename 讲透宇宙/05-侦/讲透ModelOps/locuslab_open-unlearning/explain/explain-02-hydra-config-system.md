# explain-02 · Hydra 配置系统：顶层配置、实验组合与运行环境

## 1 角色定位

这是全仓的「控制面」（图谱层 3 顶层配置与运行环境 + 层 4 实验配置，共 24 个入图文件）。三份主配置 `configs/train.yaml` / `configs/unlearn.yaml` / `configs/eval.yaml` 定义三个入口形态的 defaults 骨架；`configs/experiment/` 下 13 份实验组合用 `# @package _global_` + override 行挑选基准与数据；`configs/experiment/examples/` 两份则是**不靠 defaults、全部写死**的全量样例，用来展示一棵完整配置树长什么样；`configs/hydra/`、`configs/paths/`、`configs/accelerate/`、`configs/generation/` 管运行环境与输出位置。src/ 代码没有任何分支逻辑读这里的内容——配置即程序：加一个方法 = 一份 trainer yaml；换一个基准 = 一份 experiment yaml；代码零改动。这套「yaml 字符串查表」的代价是五张注册表（trainer/model/dataset/collator/evaluator/metrics）与 yaml 里的 `handler:` 键必须人工保持同名，任何一处的拼写错误都要到运行期查表失败才暴露。

## 2 内部结构

**三份主配置**。`configs/train.yaml`（13 行）defaults 含 trainer / data / collator / hydra / paths / generation，入口 `src/train.py:10`；`configs/unlearn.yaml`（17 行）多出的关键行是 `:14` `remove_unused_columns: False`——trainer 的 compute_loss 要读自定义键（popularity、index 等），transformers 默认裁列会直接 KeyError；`configs/eval.yaml`（17 行）defaults 只剩 model / eval / hydra（`:3-9`），`:13` device_map cuda、`:17` seed 0，入口 `src/eval.py:9`。三份的 seed 都默认 0（`configs/unlearn.yaml:16` 同），实验可重复性的第一锚点在这里。

**实验组合 13 份**，全部形如 `unlearn/tofu/default.yaml:3-9`：`# @package _global_` 头 + `defaults:` 里六个 `override /model: Llama-3.2-1B-Instruct` 式的行（`unlearn/tofu/default.yaml:13` 把 full checkpoint 路径 `open-unlearning/tofu_Llama-3.2-1B-Instruct_full` 交给 model_args）。按基准分四组：

- TOFU：`unlearn/tofu/default.yaml`（六 override 骨架：model / forget 数据集 / retain 数据集 / collator / 三个 split 变量与 task_name）、`unlearn/tofu/idk.yaml`（`:4` 选 `Llama-3.2-3B-Instruct` 模型组而 `:13` 路径却是 1B checkpoint——勘误，见下；forget 数据集换 `TOFU_QA_forget_idk`，即 `configs/data/datasets/TOFU_QA_forget_idk.yaml`）、`finetune/tofu/default.yaml`（微调 retain/full 模型用，mode 是 finetune）。
- MUSE：`unlearn/muse/default.yaml`、`unlearn/muse/scalability.yaml`（scal 段脚本用，指 `configs/data/datasets/MUSE_forget_scal.yaml`）、`unlearn/muse/sustainabilty.yaml`（**文件名拼写错**，正确拼法 sustainability；`:12` 把 forget_split 覆盖成 forget_4——覆盖了 `configs/data/datasets/MUSE_forget_sust.yaml:7` 的 forget_1；`:13` retain_split retain1；`:53` `task_name: ???` 占位）、`finetune/muse/default.yaml`。
- WMDP：`unlearn/wmdp/default.yaml`（配 RMU，data_files 引 data/ 目录下语料，`:36` padding_side left）。
- DUET：`unlearn/duet/default.yaml`；评测侧另有 `eval/tofu/default.yaml`、`eval/muse/default.yaml`、`eval/wmdp/default.yaml`、`eval/duet/default.yaml` 四份（多数只有几行 override，指标由 `configs/eval/tofu.yaml` 等 eval 组装文件拉齐）。

**examples 两份全量样例**。`configs/experiment/examples/muse_unlearn.yaml`（273 行）：`1-26` model 三组（`:3` 指向 `muse-bench/MUSE-${data_split}_target`、`:7` tokenizer 却是 `meta-llama/Llama-2-7b-hf`——MUSE 目标模型不带 tokenizer 的坑、`:9-18` 手工 tag 模板带 `[INST]` 变体）、`:19-50` trainer（`:20` handler NPO、`:34` paged_adamw_32bit、`:40` eval_on_start、`:46-50` method_args 四参数——NPO 的 beta 就住这里）、`:51-77` data（`:54/:64` handler 直接写 PretrainingDataset、`:72` anchor: forget）、`:78-261` eval 全内联（`:104-121` generation_args 与 stopwords——MUSE 续写评测的生成参数就在这层演示）、`:257` handler MUSEEvaluator、`:268-273` 顶层变量（data_split News / forget_split forget / task_name）。`configs/experiment/examples/tofu_eval.yaml`（122 行）：`:29-113` 是 forget_quality 指标的完整依赖树内联（`:32` forget_quality → `:34` forget_truth_ratio → `:36` forget_Q_A_PARA_Prob，每层自带 datasets/collators/handler——把 explain-11 讲的 pre_compute 链摊平成一棵可见树）、`:108` handler TOFUEvaluator、`:120-122` forget10/holdout10/retain_logs_path 三变量。这两份没有一行 defaults——读懂它们等于读懂合成后的树。

**运行环境四件**。`configs/hydra/default.yaml`：`:4-6` colorlog handler（依赖 `requirements.txt:6` 的 hydra_colorlog）、`:11` `run.dir: ${paths.output_dir}`（实验输出即 Hydra 运行目录）、`:20` 日志文件名用 `${trainer.handler}.log`；`configs/hydra/eval.yaml:11` 对应 eval.log。`configs/paths/default.yaml:15` 定义 output_dir（root_dir/saves/mode/task_name 模式）。`configs/accelerate/default_config.yaml`：`:3` 指向 zero_stage3_offload_config.json、`:5` 分布式后端 DEEPSPEED、`:12` num_processes 2（双卡样例）。`configs/generation/default.yaml` 5 行（`nl -ba` 5 / `wc -l` 4，末行无换行）：预测生成的全局默认（max_new_tokens 等），被 trainer yaml 的 `generation:` 键与 eval 侧共同 defaults。

## 3 外部连接

- 三份主配置的 defaults 分别被 `src/train.py:10`（train.yaml / unlearn.yaml 由 `--config-name` 切换）与 `src/eval.py:9`（eval.yaml）消费。
- 实验组合被 `scripts/tofu_unlearn.sh:16-18` 的 `trainers_experiments` 对、`scripts/muse_unlearn.sh:30-57` 主循环、`community/methods/*/run.sh`（如 `community/methods/CEU/run.sh:14`）以 `experiment=...` 键值引用。
- `configs/accelerate/default_config.yaml:3` 的 zero_stage3 json 被 accelerate launch 命令用 `--config_file` 消费；`src/trainer/unlearn/base.py:29` 的 `_prepare_deepspeed` 则在 trainer 侧再兜一层（依赖 `requirements.txt:15` 的 deepspeed==0.15.4）。
- `${trainer.handler}` 插值（`configs/hydra/default.yaml:20`）把 trainer 名字泄漏进日志文件名——这是「handler 字符串」在配置树里的另一处回声。
- examples/muse_unlearn.yaml `:3` 的 `${data_split}` 与 `:268` 顶层 data_split 互相锁定，演示了顶层变量 → model_args 的传播链。
- trainer 组的 defaults 链（如 `configs/trainer/NPO.yaml` → GradDiff → finetune）把「方法继承」显式写进配置——镜像了 `src/trainer/unlearn/` 的类继承（npo.py 的 NPO 继承 GradDiff），例外见 explain-06/07 的 UNDIAL。

## 4 数据流

一次 `python src/train.py experiment=unlearn/tofu/default.yaml trainer=NPO`：Hydra 先加载 `configs/unlearn.yaml` 骨架 → defaults 递归拉 trainer 组（`configs/trainer/NPO.yaml`→GradDiff→finetune）、data 组（`configs/data/unlearn.yaml`→数据集 yaml）、collator、model 组（`configs/model/Llama-3.2-1B-Instruct.yaml` 的 template_args 进模型侧）→ experiment 的 `@package _global_` override 逐项替换（模型组、数据集组、三个 split、task_name）→ CLI 的 `trainer=NPO` 再覆盖 handler → `configs/hydra/default.yaml:11` 用最终 paths.output_dir 建运行目录、`:20` 建日志。评测流同构，只是骨架换成 `configs/eval.yaml` 且 eval 组装文件（`configs/eval/tofu.yaml` 等）拉的是 51 份指标 yaml。覆盖顺序是「defaults 从深到浅、后写胜出」——所以 experiment 里一行 `forget_split: forget05` 能压过数据集 yaml 内部的默认，而 CLI 又能压过 experiment。

## 5 设计决策

(a) **override 行而非复制**：实验组合只写差异（六行），基准级默认住在 eval/数据集/trainer 组里，改一处全基准受益。(b) **examples 保真样例**：两份全量文件让新人不跑 Hydra 也能看到合成树全貌，也是排错时的「对照答案」；muse_unlearn.yaml 273 行里 eval 段占 180+ 行，等于一份「MUSE 全指标」的阅读地图。(c) **task_name: ??? 占位**（`idk.yaml:47`、`sustainabilty.yaml:53`、`configs/trainer/PDU.yaml:6` 的 retain_loss_eps: ???）是刻意的必填闸——不带 CLI 覆盖直接跑会因 ??? 报错，防止误用未定稿配置。(d) **offload 配置写 device: none**（`configs/accelerate/zero_stage3_offload_config.json:5` 与 `:9`）：文件名叫 offload 却不真 offload——研究机显存够，留 json 骨架供改。(e) **拼写错的 sustainabilty.yaml 不改**：上游脚本 `scripts/muse_unlearn.sh:105-137` 的 sust 段引用了这个文件名，改名要三处联动，研究仓选择冻结。(f) **MUSE 目标模型与 tokenizer 分离**（examples `:3` vs `:7`）：muse-bench 的 target 模型仓库不带 tokenizer，必须另指——这个事实只在 examples 里示范过，照抄时容易漏。

## 6 新人提示

- 排错第一工具：加 `--cfg job --print` 看 Hydra 合成树；对照 `examples/muse_unlearn.yaml` 逐节找缺键。
- `unlearn/tofu/idk.yaml:4` 的 3B/1B 混搭：模型组选 3B 但 checkpoint 路径是 1B——照抄会加载错权重，要么改 `:4` 要么改 `:13`。
- `sustainabilty.yaml:12` 的 forget_4 覆盖是「可持续性实验用更小 forget 集」的刻意行为，不是笔误；但引用时记得实际生效的是 forget_4 而非数据集文件里的 forget_1（`configs/data/datasets/MUSE_forget_sust.yaml:7`）。
- `configs/unlearn.yaml:14` 的 remove_unused_columns: False 是所有自定义输入键的生命线，写新 trainer 时若报 KeyError 先查它。
- 想改输出位置：动 `configs/paths/default.yaml:15` 或 CLI 传 `paths.output_dir=...`；Hydra 运行目录会跟着走（`configs/hydra/default.yaml:11`）。
- accelerate 双卡配置只是样例：单卡直接 python 即可，多卡才需要 `accelerate launch --config_file configs/accelerate/default_config.yaml`。
- 看不懂 defaults 的组语法（`/trainer@trainer`、`_here_` 变体）时，先读 trainer 组的 BalDRO 六份（`configs/trainer/` 下用 `/trainer/NPO@_here_` 包裹）再看 explain-08——`@_here_` 是「替换当前节点而非挂子节点」的 Hydra 方言。
- 顶层变量（task_name / forget_split / retain_split）在 experiment 与数据集 yaml 间用 `${}` 互指，改一个 split 名要顺着 grep 改全链（experiment → dataset yaml → 指标 yaml 的 datasets 键）。
- 想确认「到底加载了哪份 experiment」：看 `configs/hydra/default.yaml:20` 的日志文件名（含 `${trainer.handler}`）与运行目录（`:11`）——目录树 saves/<mode>/<task_name> 里的 task_name 就是 experiment 覆盖后的值，配错组合第一时间在这里暴露。
- 13 份实验组合按「基准 × 模式」命名（unlearn/tofu、finetune/muse……），CLI 引用时 experiment= 后面的路径就是这个相对位置——记住命名规律比背清单快。
