# open-unlearning 新人上手指南（ONBOARDING）

> 基于仓库 HEAD a69a1d6 的静态源码阅读（图谱 558 节点 / 1232 边 / 15 层 / 16 步 tour）。所有行号锚为 `nl -ba` 口径，已逐条回源码核实。

## 1. 这是什么项目

open-unlearning 是 locuslab（Casrus lab）维护的 LLM 机器遗忘（machine unlearning）研究框架。`README.md:22` 自述为 TOFU / MUSE / WMDP 基准上「高效、精简（efficient and lean）」的遗忘方法实现集合，`README.md:87` 列出 18 个方法（表中写作 CE-U / K-FORGE 的两个，代码里分别是 `CEU` 与 `KFORGE`），`README.md:88` 十余个指标，`README.md:89` 五个以上数据集，`README.md:90` 七个以上模型家族；`README.md:86` 的 Benchmarks 表有四行，除 TOFU / MUSE / WMDP 外还有 DUET。`README.md:24` 明确邀请社区按 `community/` 目录的模板贡献方法复现，`README.md:258` 承认项目结构 inspired from LLaMA-Factory——这解释了它「Hydra 配置树 + trainer 注册表」的整体气质。

版本与许可：`setup.py:8` 包名 open-unlearning，`setup.py:9` version 0.1.0，`setup.py:12` 一句话描述，`setup.py:16` MIT 许可，`setup.py:28` 要求 Python ≥ 3.11。成熟度线索：`tests/` 下有 7 个回归测试（`prediction_step_regression.py`、`test_baldro.py`、`test_baldro_sweeps.py`、`test_kforge.py`、`test_palu.py`、`test_repselect.py`、`test_t3.py`），`.github/` 有 CI workflow——这两处都被图谱有意裁掉（未入图），但文件名已说明 BalDRO / KFORGE / PALU / RepSelect / T3 这五个较新方法有回归护栏。

一句话定位：**用同一套 Hydra 配置 + Trainer 注册表，把「遗忘一个 LLM」从论文想法变成一条可复现的命令行**。

## 2. 五分钟架构

主线是 `src/train.py`，全 69 行：`@hydra.main`（`src/train.py:10`）挂 `configs/train.yaml`；`src/train.py:16` seed_everything；`src/train.py:17` 从配置读 mode；随后按固定顺序组装——`get_model`（`src/train.py:21`）→ `get_data`（`src/train.py:25-27`）→ `get_collators`（`src/train.py:31`）→ `get_evaluators`（`src/train.py:39-46`）→ `load_trainer`（`src/train.py:48-57`）→ `do_train`（`src/train.py:59-62`）→ `do_eval`（`src/train.py:64-65`）。`src/eval.py` 是同一套组装去掉 trainer：`src/eval.py:9` 指定 `config_name="eval.yaml"`，`src/eval.py:15` 读 `cfg.seed`，`src/eval.py:23-29` 对 eval 配置组里每个 evaluator 循环调 `evaluate`。

各组装步骤背后是**五张名字字符串注册表**（整个项目没有 Hydra 的 `_target_` 实例化，yaml 里全是 `handler: <类名>`）：

| 注册表 | 定义 | 登记处 | 查找处 |
|---|---|---|---|
| TRAINER_REGISTRY | `src/trainer/__init__.py:37` | `src/trainer/__init__.py:41` | `src/trainer/__init__.py:78`，共 24 次注册（`src/trainer/__init__.py:100-125`） |
| MODEL_REGISTRY | `src/model/__init__.py:14` | `src/model/__init__.py:107-109` | `src/model/__init__.py:49-50` |
| DATASET_REGISTRY / COLLATOR_REGISTRY | `src/data/__init__.py:17-18` | `src/data/__init__.py:100-113` | `src/data/__init__.py:34` / `src/data/__init__.py:77` |
| EVALUATOR_REGISTRY | `src/evals/__init__.py:8` | `src/evals/__init__.py:34-37` | `src/evals/__init__.py:18` |
| METRICS_REGISTRY | `src/evals/metrics/__init__.py:29` | `src/evals/metrics/__init__.py:58-84` | `src/evals/metrics/__init__.py:39` |

README 的两条核心命令与配置组一一对应：训练（`README.md:154-155`）是 `python src/train.py experiment=unlearn/tofu/default.yaml trainer=NPO model=Llama-3.2-1B-Instruct forget_split=forget10 retain_split=retain90 model.model_args.pretrained_model_name_or_path=open-unlearning/tofu_Llama-3.2-1B-Instruct_full task_name=...`——experiment 选实验组、trainer 选方法、model 选模型组、三个 split 顶层变量；评测（`README.md:167-172`）换成 `python src/eval.py experiment=eval/tofu/default.yaml ...`，evaluator/metric 全由 `configs/eval/tofu.yaml` 的 defaults 拉进来。

## 3. 目录地图

图谱 15 层（`layers.json` 与 `onboard-input.json` 一致）按文件数为：①项目总览与构建打包(6) ②入口与基准脚本(5) ③顶层配置与运行环境(9) ④实验配置(15) ⑤模型配置与模型层(17) ⑥数据集配置(31) ⑦数据加载与预处理(9) ⑧Trainer 注册与基类(4) ⑨遗忘方法实现(17) ⑩Trainer 配置组(23) ⑪评测器代码与配置(13) ⑫指标实现(17) ⑬指标配置(49) ⑭community 方法复现(43) ⑮community 基准与排行榜(5)，合计 263 个文件级节点。归并成六组看：

- **项目与入口**（层①②）：`README.md`、`setup.py:8`、`Dockerfile:1`、`Makefile:3`、`setup_data.py`、requirements.txt；入口 `src/train.py:10` 与 `src/eval.py:9`；批跑脚本 `scripts/tofu_finetune.sh:7`、`scripts/tofu_unlearn.sh:12`、`scripts/muse_unlearn.sh:11`。
- **配置**（层③④）：`configs/train.yaml` / `unlearn.yaml` / `eval.yaml` 三份主配置；`configs/experiment/` 15 份实验组合（unlearn/finetune/eval × tofu/muse/wmdp/duet + examples 两份全量样例）；`configs/hydra/default.yaml:11`、`configs/paths/default.yaml:15`、`configs/accelerate/default_config.yaml:5`。
- **数据**（层⑥⑦）：`src/data/__init__.py:55` get_data、`src/data/qa.py:12` QADataset 家族、`src/data/utils.py:17` 预处理；`configs/data/datasets/` 29 份数据集 yaml（TOFU 15 / MUSE 9 / DUET 2 / WMDP 2 / UDS 1）。
- **训练方法**（层⑤⑧⑨⑩）：`src/trainer/__init__.py:61` load_trainer、`src/trainer/base.py:18` FinetuneTrainer、`src/trainer/unlearn/base.py:27` UnlearnTrainer；17 个方法实现文件 + `configs/trainer/` 23 份 yaml（含 BalDRO 六份子配置）；模型层 `src/model/__init__.py:42` get_model 与 15 份模型 yaml。
- **评测与指标**（层⑪⑫⑬）：`src/evals/base.py:9` Evaluator 全链、`src/evals/lm_eval.py:14` 外部 lm-eval 桥；`src/evals/metrics/memorization.py:20` 等七文件 + MIA 子包；`configs/eval/` 51 份指标 yaml（tofu_metrics 36 / muse_metrics 13 / duet_metrics 2）。
- **脚本与 community**（层⑭⑮）：`community/` 48 个入图文件——`community/leaderboard.md:7` 排行榜、`community/benchmarks/DUET/run.sh:31` 基准复现、13 个方法目录（AltPO / BalDRO / PALU 等的 README + run.sh）。

## 4. 核心子系统深读

**① 注册表机制。** yaml 里 `handler: <类名>` 只是字符串；`load_trainer` 在 `src/trainer/__init__.py:72` 取 `method_args`、`src/trainer/__init__.py:74` 取 `handler`、`src/trainer/__init__.py:78` 查 TRAINER_REGISTRY、`src/trainer/__init__.py:91` 把 method_args 注入构造函数。模型层是唯一例外：模型 yaml **没有** handler 键，模型类由 `model_handler` 决定且默认 `AutoModelForCausalLM`（`src/model/__init__.py:49`）——全仓没有一处 yaml 设置它，所以 `MODEL_REGISTRY` 里注册的 `T3CausalLM`（仅经 `src/trainer/unlearn/t3.py:8` 直接导入到达）与 `ProbedLlamaForCausalLM`（`src/model/probe.py:12-71`，全仓零消费者）没有任何配置能选到。

**② Trainer 类体系。** `FinetuneTrainer`（`src/trainer/base.py:18`，`evaluate` 在 `:26-60`，自定义 evaluator 结果落 checkpoint-N/evals 见 `:41-44`）← `UnlearnTrainer`（`src/trainer/unlearn/base.py:27`；`_prepare_deepspeed :29`、`prediction_step :67`，后者 `:145` 显式调 `super().compute_loss` 并注释「overridden compute_loss 不适用于 eval_dataset」）← `GradDiff`（`src/trainer/unlearn/grad_diff.py:6`，gamma/alpha/retain_loss_type 三参数，`_prepare_ref_model :16`、`compute_retain_loss :25`）← 十一个子类：DPO（`dpo.py:5`，win=alternate lose=forget 见 `:15-24`）、NPO（`npo.py:5`）、SimNPO（`simnpo.py:7`）、RMU（`rmu.py:9`）、UNDIAL（`undial.py:5`）、SatImp（`satimp.py:5`）、WGA（`wga.py:5`）、PDU（`pdu.py:7`）、AdaPop（`adapop.py:12`）、PALU（`palu.py:9`）。直连 `UnlearnTrainer` 的五个：GradAscent（`grad_ascent.py:4`）、CEU（`ceu.py:84`）、KFORGE（`kforge.py:25`）、T3（`t3.py:14`）、RepSelect（`repselect.py:66`）。BalDRO 走 mixin：`src/trainer/unlearn/BalDRO.py:14` `_BalDRODV` 与 `:139` `_BalDROGroup` 两个 mixin 派生六个子类（DrNPO `:99`、DrSimNPO `:110`、DrSatImp `:121`、GroupNPO `:206`、GroupSimNPO `:210`、GroupSatImp `:227`）。

**③ 损失工具。** `src/trainer/utils.py` 八个函数：`compute_kl_divergence :17`、`compute_batch_nll :34`、`compute_dpo_loss :47`、`compute_undial_loss :70`、`compute_wga_loss :102`、`popularity_to_beta :118`、`compute_wga_loss_per_example_beta :126`、`compute_satimp_loss :144`——各方法的 compute_loss 基本是对这组函数的加权组合。

**④ 评测器与指标。** `Evaluator`（`src/evals/base.py:9`）：`load_metrics :48` 装配指标、`summarize :53` 汇总、`evaluate :64` 主流程（overwrite 语义、跳过已算指标），`:109-110` 把汇总结果写两份（json + csv）。TOFU/MUSE/DUET 三个评测器是 6 行薄壳（`src/evals/tofu.py:4` 等），`LMEvalEvaluator`（`src/evals/lm_eval.py:14`）经 `:4-6` 导入外部 lm_eval 库桥接 MMLU 等通用基准。指标侧由 `@unlearning_metric` 装饰器（`src/evals/metrics/base.py:155-161`）登记进 METRICS_REGISTRY。

**⑤ 数据集家族。** `QADataset`（`src/data/qa.py:12`，popularity_key 校验 `:42-52`）与两个子类 `QAwithIdkDataset :99`、`QAwithAlternateDataset :130`；第三个变体 `QAwithEntityDataset :158` **直接继承 Dataset 而非 QADataset**（docstring `:159-165` 说明为与 UDS 论文保持可比而不套 template）。`ForgetRetainDataset`（`src/data/unlearn.py:5`）把 forget/retain 拼成单数据集（SOUL 出处注释 `:6`，anchor 随机采样）；`IGNORE_INDEX = -100`（`src/data/utils.py:7`）；PALU 专用三值标签（token_id / -200 / -100）在 `src/data/palu.py:10`。

**⑥ T3 自定义模型。** `src/model/t3.py`：`DataSplitClassifier :27`、`T3CausalLMConfig :130`、`T3CausalLM :175`（779 行大文件，`from_pretrained_base_obj :376`、`forward :690`）——冻结基座 + 只训分类头的「temper-then-tilt」路线。

## 5. 新人第一周路线

按 tour 16 步排 5 天（步骤名见 `tour.json`）：

- **第 1 天（t01-t02）**：通读 `README.md`（`:20` Overview、`:80` Available Components、`:114` Quickstart、`:145` Running Experiments、`:195` How to Contribute、`:223` Citing、`:256` Acknowledgements）与 `community/leaderboard.md:15` 起的三张榜（TOFU Llama-2-7b / TOFU Llama-3.2-1B / MUSE）；动手：装环境（`README.md:118-123`）。
- **第 2 天（t03-t04）**：`src/train.py:10-69` 与 `src/eval.py:9-29` 逐行；Hydra 顶层：`configs/train.yaml`、`configs/unlearn.yaml:14`（remove_unused_columns False——trainer 需要自定义键）、`configs/eval.yaml:13`；动手：`python setup_data.py --eval_logs ...`（`README.md:126`；注意命令行里 `--eval` 是 `--eval_logs` 的 argparse 前缀缩写，真名在 `setup_data.py:38`；**不带任何开关运行 `setup_data.py` 是空跑**——`setup_data.py:55-60` 的三个分支全靠 `--download_eval/--download_idk/--download_wmdp`，而 `README.md:62` 的表述容易误导）。
- **第 3 天（t05-t07）**：模型层 `src/model/__init__.py:42-66`；数据代码 `src/data/qa.py:12` 家族 + `src/data/utils.py:17` preprocess_chat_instance；数据集 yaml 三件套结构（`configs/data/datasets/TOFU_QA_forget.yaml` 的 handler/hf_args/字段键）与 `configs/data/unlearn.yaml` 的 `anchor: forget`。
- **第 4 天（t08-t11）**：`src/trainer/__init__.py:61-96` load_trainer + 注册段 `:100-125`；`src/trainer/unlearn/base.py:27`；`src/trainer/utils.py` 八函数；方法实现选读 GradDiff→NPO→SimNPO 主干，再看 RepSelect（`repselect.py:1-12` 单步更新 docstring）与 BalDRO mixin；动手：跑一条训练（`README.md:154-155`）。
- **第 5 天（t12-t16）**：`src/evals/base.py:9-112` 全链 + 一两份指标实现（`memorization.py:20` probability、`privacy.py:6` ks_test）；`configs/eval/tofu.yaml:7-14` 的 8 个默认指标怎么被 defaults 拉进来；批跑脚本 `scripts/tofu_unlearn.sh:35-76` 三重循环；`community/` 结构与 `community/methods/template/run.sh:10` 模板；动手：跑一条评测（`README.md:167-172`）再批跑（`README.md:187-188`）。

## 6. 构建与测试

依赖以 `setup.py:4-5` 为准——它直接读 requirements.txt 当 install_requires（`setup.py:18`）；extras 两个：`lm-eval`（`setup.py:20-22`，钉 lm-eval==0.4.11）与 `dev`（`setup.py:23-26`，pre-commit 4.0.1 / ruff 0.6.9）。requirements.txt 关键钉版：`:6` hydra_colorlog 1.2.0（`configs/hydra/default.yaml:4-6` 的 colorlog handler 靠它）、`:10` bitsandbytes 0.49.2、`:18` peft 0.18.1（`:17` 注释：供 RepSelect 的可选 LoRA elicitation）、`:20` flash-linear-attention 0.4.2（`:19` 注释：供 Qwen3.5 提速）。

容器路线：`Dockerfile:1` CUDA 12.8.0-devel 基底、`:11` Python 3.11、`:18` COPY requirements、`:22` 装 lm-eval==0.4.11、`:24-26` 装 flash-attn 预编译 wheel（绕过源码编译）。`Makefile:3` 的 check_dirs 把 setup.py 注释掉了，但 `Makefile:6-7` 又显式传 `setup.py setup_data.py`——两处自相矛盾，以能跑的 `:6-7` 为准；`Makefile:13-14` 的 `test:` 目标跑 `pytest tests/`，覆盖 7 个回归测试文件（BalDRO / KFORGE / PALU / RepSelect / T3 / prediction_step，未入图，只看文件名不臆断内容）。

## 7. 设计哲学与坑

**取舍**：(a) 名字字符串注册表而非 Hydra `_target_`——配置里只出现类名，`load_trainer` 统一读 method_args 注入（`src/trainer/__init__.py:72/:91`），可追溯且不用把构造参数散进 yaml；(b) trainer yaml 的 defaults 链刻意**镜像**类继承——NPO/SimNPO/DPO/RMU/SatImp/WGA/PDU 的 yaml 都 `defaults: - GradDiff`（如 `configs/trainer/NPO.yaml`），`configs/trainer/PALU.yaml:1` 用 `/trainer/GradDiff@_here_` 包裹，BalDRO 六份用 `/trainer/NPO@_here_` 等——但有例外：AdaPop 类继承 GradDiff（`adapop.py:12`）而 `configs/trainer/AdaPop.yaml` 直接 defaults 到 finetune；UNDIAL/CEU/GradAscent/KFORGE/T3/RepSelect 也都直连 finetune；(c) forget/retain 拼成单一 `ForgetRetainDataset`（`src/data/unlearn.py:5`）让 compute_loss 拿到 `inputs["forget"]` / `inputs["retain"]` 两包，配对采样由 anchor 控制；(d) MIA 用攻击器类家族而非函数表——`src/evals/metrics/mia/utils.py:15-27` get_attacker 六项映射，基类 Attack（`src/evals/metrics/mia/all_attacks.py:23`）的模板方法让 MinK++ 直接继承 MinK（`min_k_plus_plus.py:7`）；符号约定注释在 `src/evals/metrics/mia/__init__.py:20-21`（higher score = less likely member）；(e) T3 自带两个专属指标（`src/evals/metrics/t3.py:11` t3_accuracy、`:91` t3_loss）因为分类头输出不是普通 logprob；(f) `community/` 与 `src/` 边界清晰——社区方法不被 src 导入，AltPO 的 `community/methods/AltPO/generate.py:211` 是独立 Hydra 应用；(g) withIndex collator（`src/data/collators.py:60-65` 给每个样本附 index 张量）被 **39 份**指标 yaml 选中（任务书口径 41，实测 39，见回执），用于逐样本结果按索引回填。

**坑（全部源码核实）**：`configs/trainer/UNDIAL.yaml:4` 注释说类在 grad_diff.py，实际在 `undial.py:5`；`configs/experiment/unlearn/muse/sustainabilty.yaml` 文件名拼写错且 `:12` 把 forget_split 覆盖成 forget_4（`MUSE_forget_sust.yaml:7` 本是 forget_1）、`:13` retain1、`:53` task_name 占位 ???；`configs/experiment/unlearn/tofu/idk.yaml:4` 选 3B 模型组而 `:13` 路径是 1B checkpoint；`configs/trainer/PDU.yaml:6` retain_loss_eps 占位 ???；`configs/accelerate/zero_stage3_offload_config.json:5`/`:9` offload 的 device 写 "none"；`scripts/muse_unlearn.sh:50`/`:88`/`:128` 续行符后有空格（`\ ` 只转义空格不续行），另 `:70` 行尾 `\` 使 task_name 赋值退化为 accelerate 命令的环境变量前缀（本轮静态阅读新发现，任务书未记）；`scripts/tofu_unlearn.sh:16` 把 DPO 配到 idk 实验、`:17` 双空格靠 word splitting 吞掉；`community/methods/WGA/run.sh:27` 逗号数组、`:28` 等号后空格、`:61` 用未赋值的 `$beta2`；`community/methods/SatImp/run.sh:27-29` 同款逗号数组（README.md:7 声称 beta1=5.0 beta2=1.0，run.sh 的 betas 却写成 `(5.0 , 6.0)` 三元素数组，网格描述与脚本不一致——NOTES B 线索核实**成立**）；AltPO 的 `community/methods/AltPO/run.sh:68` 读仓里不存在的 data/ 目录（数据要先用 generate.py 生成）；`ProbedLlamaForCausalLM` 零消费者（`src/model/probe.py:12`）；`configs/generation/default.yaml` 末尾无换行（nl 5 行 / wc 4）。

## 8. 深入索引

- `explain/explain-01-overview-packaging-and-entry.md` —— 根六件套 + 双入口逐行。
- `explain/explain-02-hydra-config-system.md` —— 顶层/实验/运行环境配置全树与勘误。
- `explain/explain-03-data-layer-and-dataset-configs.md` —— 数据代码 7 文件 + 29 份数据集 yaml。
- `explain/explain-04-trainer-registry-and-base.md` —— 注册表、两个基类、损失工具。
- `explain/explain-05-model-layer-and-t3.md` —— 模型层 3 文件 + 15 份模型 yaml + T3 全家。
- `explain/explain-06-graddiff-family-basic-methods.md` —— GradDiff 家族五方法。
- `explain/explain-07-advanced-methods.md` —— 九个进阶方法（含单步更新的 RepSelect/KFORGE）。
- `explain/explain-08-palu-and-baldro.md` —— PALU 局部化遗忘 + BalDRO 双 mixin 六子类。
- `explain/explain-09-evaluators-and-eval-configs.md` —— Evaluator 全链 + eval 配置。
- `explain/explain-10-metrics-implementation.md` —— 指标实现 7 文件 + MIA 子包 9 文件。
- `explain/explain-11-metrics-configs.md` —— 51 份指标 yaml 的骨架与分布。
- `explain/explain-12-scripts-and-community.md` —— 三份批跑脚本 + community 48 文件。
- 图谱：`$REPO/.understand-anything/knowledge-graph.json`（558 节点）、`onboard-input.json`（精简导览）、`fingerprints.json`（263 文件基线，增量更新用）。
- DeepWiki 快照：`$OUT/deepwiki/`（36 页 + INDEX.md，B 阶段抓取，**可能滞后于源码，不作事实来源**）。
