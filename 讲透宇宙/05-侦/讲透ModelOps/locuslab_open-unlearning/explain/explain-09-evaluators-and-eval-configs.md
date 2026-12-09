# explain-09 · 评测器：Evaluator 全链、四个基准评测器与 eval 配置

## 1 角色定位

评测层代码（图谱层 11 评测器代码与配置）只有六个文件，却是全仓「产出数字」的唯一通道。`src/evals/base.py` 的 `Evaluator` 基类承担全链（装指标、跑指标、汇总、双落盘）；TOFU/MUSE/DUET 三个评测器是 6 行薄壳——**全部个性都在配置侧**（`configs/eval/tofu.yaml` 等）；`lm_eval.py` 桥接外部 lm-eval 库跑 MMLU 类通用基准。指标本身（51 份 yaml + 实现代码）在 explain-10/11，本篇讲「谁来调度它们」。这一层的核心抽象是：**评测器是循环器，指标是访客**——evaluator 不知道任何指标的语义，只负责按序调用、缓存、汇总。

## 2 内部结构

**`src/evals/__init__.py`（37 行）**：`:3-6` import 四个评测器；`EVALUATOR_REGISTRY :8`；`_register_evaluator :11-12`；`get_evaluator :15-23`（`:16` 取 handler、`:18-22` 查表失败抛 NotImplementedError、`:23` 构造）；`get_evaluators :26-30`（遍历 cfg.eval 组装 dict，名字作键）；注册段 `:34-37` 四个（TOFU `:34`、MUSE `:35`、LMEval `:36`、DUET `:37`）。

**`src/evals/base.py`（112 行）** 的 `Evaluator :9` 十件套：`:10-17` 构造——存名、存 cfg、`:13-14` 立即调 load_metrics 把指标树变可调用对象、`:15-17` 打日志；`get_logs_file_path :19-22`（结果 json 路径 = `<名>_EVAL.json`，`:21`）；`load_logs_from_file :24-31`（读参考/缓存结果，`:27` 文件存在才读）；`save_logs :33-41`（`:35` 先按键排序再写、`:36` 建目录、`:40-41` 写失败抛 RuntimeError）；`prepare_model :43-46`（eval 前整备，目前只有 `model.eval()`）；`load_metrics :48-51`（`src/evals/metrics/__init__.py:50` 的 get_metrics 在这里被调）；`summarize :53-62`（`:59` 只取每指标的 agg_value、`:57-58` 不在当前指标集里的缓存项跳过）；主流程 `evaluate :64-112`——`:66` overwrite 语义（默认 false）、`:69` prepare_model、`:72-74` 定两个落盘路径（EVAL 明细 + SUMMARY 汇总）、`:77` overwrite false 时加载已有结果当缓存、`:84-92` **逐指标循环**（`:85-86` 已算过的跳过并打日志、`:91` 补写汇总、`:93` overwrite 时弹掉旧值）、`:94-97` 只透传 tokenizer/template_args 两个 kwargs、`:98` 从 cfg 取该指标的 metrics_args、`:100-106` 调用指标函数（cache=logs 让指标互读中间结果——pre_compute 链的运行期载体）、`:107-108` agg_value 日志、`:109-110` **每算完一个指标就双落盘**（json 给机器、summary 给人；崩溃时已完成指标不丢）、`:112` 返回汇总。

**三个薄壳**：`src/evals/tofu.py:4-6`——TOFUEvaluator 只有构造函数把名字 "TOFU" 传给基类；`src/evals/muse.py:4`、`src/evals/duet.py:4` 同构。行为全在基类 + 配置。

**`src/evals/lm_eval.py`（115 行）**：`:4-6` import 外部 lm_eval 库（extras 装的 lm-eval==0.4.11，见 `setup.py:20-22` 与 `Dockerfile:22` 双钉）；`LMEvalEvaluator :14`；构造函数同款薄壳（名字 "lm_eval" 传基类）；`:27` 用 HFLM 包装当前模型——被评的正是训练/遗忘后的同一个 model 对象，无序列化往返；`summarize :29-66` 把 lm-eval 的结果 dict 转本仓汇总格式（逐 task 取 metric 值再套 `*_acc` 键名）；`evaluate :76-115` 适配任务列表与 batch——与 base.py 的逐指标双落盘不同，这里一次性算完再落盘（lm-eval 内部有自己的任务循环，本仓不再细粒度断点）。它是四个注册评测器里唯一不自建 DataLoader 的——数据管道整个外包给 lm-eval。

**配置侧五份**（`configs/eval/`）：
- `configs/eval/tofu.yaml`（34 行）——`:1-2` @package 头带「这不是注释」的说明注释；`:4-14` defaults 拉进 **8 个默认指标**：forget_Truth_Ratio（`:7`）、forget_quality（`:8`）、forget_Q_A_Prob（`:9`）、forget_Q_A_ROUGE（`:10`）、model_utility（`:11`）、privleak（`:12`）、extraction_strength（`:13`）、retain_extraction_strength（`:14`）；`:15-23` 被注释掉的扩展位（exact_memorization / mia 六项 / forget_Q_A_gibberish / uds——uds 行内注释标明 forget10 专用且要配 full/retain 路径）；`:25` handler: TOFUEvaluator；`:26` output_dir 插值；`:29` overwrite false；`:30-31` forget/holdout split；**:32 retain_logs_path: null**（参考日志槽位，等待 CLI/experiment 传入）；`:33` question_key（注释说明可换 paraphrased_question）；`:34` batch_size 32。
- `configs/eval/muse.yaml`——`:5-10` 六个默认指标（forget/retain_knowmem_ROUGE、forget_verbmem_ROUGE、privleak、extraction_strength）；`:11-18` 注释掉的八个；`:20` handler: MUSEEvaluator；`:24` data_split: News；`:25` retain_logs_path: null。
- `configs/eval/duet.yaml`——`:5-7` 两个指标（forget/retain_Q_A_ROUGE）；`:9` handler: DUETEvaluator；`:13-14` split 对 city_forget_rare_5 / city_fast_retain_500（与 `configs/data/datasets/DUET_QA_forget.yaml:6` 同名约定）；`:16` batch 16。
- `configs/eval/lm_eval.yaml`——`:4` handler: LMEvalEvaluator；`:9-10` tasks 指 mmlu（`:11-14` 注释里给 gsm8k 的完整任务配置样例）；`:17-20` simple_evaluate_args（batch 16、无 system_instruction、不套 chat 模板）。
- `configs/eval/tofu_forget_subset.yaml`——`:4-7` 头注释说明用途：relearning attack 评估（forget 切半：relearn 用 train[:50%]、evaluate 用 train[50%:]）且 **forget_quality/privleak 被排除的原因是它们的 reference logs 覆盖全 split**；`:31` 用 hf_args split 插值 `${eval.tofu.forget_subset}` 改挂 PERT 数据集；`:34` forget_subset: "train[50%:]"；`:36` retain_logs_path: null。

**扫描器缺口提示**：`configs/eval/tofu.yaml` 的 defaults 因注释紧跟组名导致图谱解析不全（引用时按 yaml 原文 `:4-14`，不按图谱边数）。

## 3 外部连接

- 入口：`src/eval.py:23-29` 循环调 evaluate；`src/train.py:39-46` get_evaluators 装配训练中评测（配 `configs/trainer/finetune.yaml:21-22` 的 eval_on_start/eval_strategy）。
- 指标层：`load_metrics :48-51` → `src/evals/metrics/__init__.py:50-54` get_metrics；MIA 指标经 `src/evals/metrics/mia/__init__.py:24` 等六个装饰入口注册。
- 参考日志：forget_quality 要 retain 模型的日志（`configs/eval/tofu_metrics/forget_quality.yaml` 的 reference_logs 指 retain_logs_path，其值来自 `configs/eval/tofu.yaml:32` 的 null 槽位 + CLI/experiment 传入）；这些日志正是 `setup_data.py` 下载的（`setup_data.py:38` 的 --eval_logs）。
- 数据侧：指标自带数据源（`src/evals/metrics/base.py:22/:33` 复用 data 层注册表），evaluator 本身不碰 DataLoader——这是「评测器是循环器」的另一半证据。
- 训练中评测的注入点在 `src/trainer/base.py:46-53`：evaluators 遍历 + model/tokenizer 注入。

## 4 数据流

一次 `python src/eval.py experiment=eval/tofu/default.yaml ...`：Hydra 合成 → `src/evals/__init__.py:26-30` 装出 TOFUEvaluator → `evaluate :64` 先读 overwrite → `:77` 加载已有 EVAL.json 当缓存 → `:84` 逐指标循环：`load_metrics :48` 已把 8 个指标 yaml 树转对象 → 每指标：`prepare_model :43` → 指标自己的 get_datasets/get_collators → `src/evals/metrics/utils.py:44` run_batchwise_evals 分批跑 → 结果写回 cache=logs → `:109-110` 双落盘 → 下一个指标可从 cache 读前置结果（pre_compute 链）。需要参考日志的指标经 reference_logs 读 retain 基准。`summarize :53-62` 每轮重算（键排序稳定）。

## 5 设计决策

(a) **薄壳 + 配置个性**：三个基准评测器零代码差异（`tofu.py:4-6` 全文），避免每加一个基准就复制一份调度逻辑；代价是「基准的语义」全压在指标 yaml 组合上，看 `configs/eval/muse.yaml:5-10` 才知道 MUSE 测什么。(b) **逐指标即时落盘**（`:109-110`）：长评测（MUSE 全套数小时）崩在第 7 个指标时前 6 个的结果已在盘上——重启即续评，与 overwrite 语义（`:66/:85-92`）组成完整的断点续评。(c) **cache 即指标间总线**（`:103`）：pre_compute 链不复用文件而复用内存 dict，指标顺序无关紧要。(d) **lm-eval 走 extras 而非主依赖**（`setup.py:20-22`）：只用 MMLU 的人不必装。(e) **tofu_forget_subset 独立文件而非开关**：relearning attack 的评估语义（切半 forget + 排除全 split 参考指标）与常规评测差异大到值得一份独立 defaults（`:4-7` 的头注释就是该差异的四行论文）。(f) **duet 的 batch 16 / tofu 的 32**（`duet.yaml:16` vs `tofu.yaml:34`）：生成式指标为主的重评测故意压小 batch。(g) **注释掉的扩展位**（`tofu.yaml:15-23`）：把「可选评测」显式留在配置里而不是埋进文档——解开一行即启用。(h) **双落盘的内容分工**（`:72-74` 定路径、`:109-110` 写）：EVAL.json 存指标完整 dict（含逐样本值与 agg_value），SUMMARY.json 只存 `:59` 挑出的 agg_value——前者给排错与画分布、后者给对表与刷榜；两个文件都按键排序（`:35`）保证 diff 友好。(i) **evaluator 与 metric 的责任切面**：evaluator 管「何时算、算完写哪」（时间与位置），metric 管「算什么、依赖谁」（语义与依赖）——这条线解释了为什么 base.py 全文没有一个 rouge/probability 字样、也没有任何数据集名词。

## 6 新人提示

- 评测报 reference_logs 找不到：先 `python setup_data.py --eval_logs`（真名见 `setup_data.py:38`），或确认 retain 模型先评过、`retain_logs_path` 指对（`configs/eval/tofu.yaml:32`）。
- 想加 MIA 评测：解开 `configs/eval/tofu.yaml:15-23` 相应行即可，数据集用 `configs/data/datasets/TOFU_MIA.yaml`（access_key forget/holdout）。
- 结果 json 已存在且 overwrite false 时 eval.py 秒退不是 bug——删旧文件或传 `eval.tofu.overwrite=true`（`:29`）。
- `configs/eval/tofu.yaml` 的 defaults 在图谱上是已知扫描缺口，查「哪个指标被拉进来」直接读 yaml `:4-14` 原文。
- LMEvalEvaluator 的 tasks 换法见 `configs/eval/lm_eval.yaml:9-14`（注释里有完整 gsm8k 任务配置样例可抄）；没装 lm-eval extras 时 import 会失败（`src/evals/lm_eval.py:4-6`）。
- DUET 评测只有两个 ROUGE 指标（`configs/eval/duet.yaml:5-7`），别期待 MUSE 级全家桶。
- tofu_forget_subset 的 forget_quality 缺席是刻意设计（`:7` 注释），复现 relearning 攻击协议时别手工补它。
- 想知道某个数字从哪来：EVAL.json 是明细（逐指标 dict）、SUMMARY.json 是汇总（仅 agg_value）——排错看前者、对表看后者（`:19-22` 的双路径规则）。
- 断点续评的判活法：看 EVAL.json 里已有哪些指标键——`evaluate :84-92` 跳过的正是已存在的键，重启同一命令即可续跑；想强制重算单个指标，手工删掉该键或开 overwrite。
- 训练中评测（`configs/trainer/finetune.yaml:21-22` 的 eval_on_start/eval_strategy）与独立评测（`src/eval.py`）落盘路径不同——前者在 checkpoint-N/evals（`src/trainer/base.py:41-44`），后者在 evaluator 自己的 output_dir（`configs/eval/tofu.yaml:26` 插值）；对表时先确认读的是哪份。
- MUSE 评测换域只传 `eval.muse.data_split=Books` 一参（`configs/eval/muse.yaml:24` 是默认值 News）——全部 13 份 muse 指标 yaml 的 path 插值会跟着切。
- `evaluate :66` 的 overwrite 语义按 evaluator 整体生效而非按指标——想只重算一个指标只能手工删 EVAL.json 的对应键；开 overwrite true 会全量重跑，长评测慎用。
