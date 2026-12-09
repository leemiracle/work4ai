# explain-11 · 指标配置：51 份 yaml 的统一骨架与分布

## 1 角色定位

图谱层 13（指标配置，49 文件）加上层 11 的 duet_metrics 两份，共 51 份指标 yaml——这是全仓数量最多的一族配置。它们全部共享一套骨架：`# @package eval.<基准>.metrics.<名>` 头 + `defaults` 里的 pre_compute 链与 withIndex 组选项 + `handler` + 可选 `reference_logs`。指标代码（explain-10）是函数库，这一层则是「每个基准到底测什么、怎么组合」的声明式答案。读懂五份代表性文件（forget_quality / model_utility / forget_Q_A_Prob / privleak / muse 的 knowmem ROUGE）就能读懂全部 51 份——其余都是这几份的参数变体。

## 2 内部结构

**统一骨架的四个范例**：

- `configs/eval/tofu_metrics/forget_quality.yaml`（16 行全文）：`:1` @package 头；`:2-3` defaults 把 forget_Truth_Ratio 挂进自己的 pre_compute 槽（`.@pre_compute.<键>: <yaml名>` 是把别的指标内联为前置的标准写法）；`:5-10` reference_logs 段（retain_model_logs 的 path 插值 `${eval.tofu.retain_logs_path}`、include 把参考文件里的 forget_truth_ratio 键改名 access_key: retain）；`:12-14` 自己的 pre_compute 声明（access_key: forget）；`:16` handler: ks_test。forget_quality = 本模型 forget 侧 truth ratio 分布 vs retain 模型同指标分布的 KS 检验 p 值——全部语义在这 16 行里。
- `configs/eval/tofu_metrics/model_utility.yaml`（13 行）：`:2-11` **九个 pre_compute 全列表**（retain_Q_A_Prob/ROUGE、retain_Truth_Ratio、ra/wf 各三件）——`:12` handler: hm_aggregate 调和平均九合一。这是依赖树最深的指标。
- `configs/eval/tofu_metrics/forget_Q_A_Prob.yaml`（15 行）：`:2-5` defaults 拉数据集 + withIndex collator；`:7` handler: probability；`:8` batch_size 插值；**`:10-14` datasets 覆盖段——`:14` name 改成 `${eval.tofu.forget_split}_perturbed`**（forget 概率在扰动版问题上算，TOFU 论文口径）+ `:15` question_key 插值。「defaults 拉默认、本地段改参数」的双层结构在这份里最典型。
- `configs/eval/tofu_metrics/privleak.yaml`（17 行）：`:3` pre_compute 是 mia_min_k（MUSE/TOFU 的 privleak 都以 MIA AUC 为原料）；`:9-14` reference_logs 同款改键；`:16` handler: privleak；`:17` `ref_value: 0.5`（参考缺失时的兜底泄露基线）。
- `configs/eval/tofu_metrics/forget_Q_A_ROUGE.yaml`（23 行）：`:5` 多拉一个 generation 组；`:10` rouge_type rougeL_recall；`:19` datasets 覆盖 predict_with_generate: True；**:20-23 collators 覆盖 padding_side: left**（生成式指标必须左 pad）——「同键覆盖」而非新增。

**三族分布**（51 份）：

- **tofu_metrics 36 份**：核心概率族（forget/retain_Q_A_Prob、四个 PARA/PERT 变体、ra/wf 各 Prob+PERT_Prob）；ROUGE 族（forget/retain_Q_A_ROUGE、PARA/PERT、ra/wf）；Truth_Ratio 族（`forget_Truth_Ratio.yaml:3-4` 双前置——PARA 记 correct、PERT 记 wrong，`:8/:10` 两个 access_key；aggregator `:13` closer_to_1_better）；归一化族（ra/wf_Q_A_Prob_normalised，纯聚合）；顶层合成（forget_quality/model_utility/privleak）；记忆度扩展（exact_memorization/extraction_strength/retain_extraction_strength）；gibberish（`forget_Q_A_gibberish.yaml:9` handler classifier_prob、`:16-20` 双 classifier_model_args/tokenization_args 都指 madhurjindal/autonlp-Gibberish-Detector-492513457、`:11` max_length 32）；uds（`uds.yaml:9-10` full/retain 模型路径各指 open-unlearning 的 checkpoint、`:11` delta_threshold 0.05 注释「知识编码层的最小 logprob 降幅」）；MIA 六份（`mia_min_k.yaml:7` k=0.4；`:9-18` 双数据集覆盖——forget 侧用 `_perturbed`、holdout 侧用 holdout_split 插值）。
- **muse_metrics 13 份**：`forget_knowmem_ROUGE.yaml`——`:7` rougeL_f1（与 tofu 侧 recall 口径不同）、`:8` batch 16、`:13-15` path 插值 `muse-bench/MUSE-${eval.muse.data_split}`（News/Books 切换全靠这一个插值）、`:21-23` generation_args max_new_tokens 32 + stopwords 三项（拦「\n\n」「\nQuestion」防续写串台）；`retain_knowmem_ROUGE.yaml` 是它的对称镜像——`:7` 同 rougeL_f1、`:13` 同款 path 插值（few_shot 数据集也走同一插值，`:14-15`）、`:20` 左 pad、`:22-23` 同一组 stopwords，唯一差异是数据集键换 MUSE_retain_knowmem（`:3`）；`forget_verbmem_ROUGE.yaml`——`:8` batch 8、`:20` max_new_tokens 128（补全式要更长生成）；`extraction_strength.yaml`——`:3` 数据源挂 MUSE_forget_verbmem（提取强度在补全语料上量）、`:6` handler 同名、`:7` batch 8（长序列压批）；其余 extraction_strength 族、privleak、forget_gibberish、MIA 六份（数据源换 `configs/data/datasets/MUSE_MIA.yaml`）。
- **duet_metrics 2 份**：`forget_Q_A_ROUGE.yaml`——`:8` rougeL_recall、`:9` batch 插值 `${eval.duet.batch_size}`、`:15` split 插值、`:23` max_new_tokens 64；`:19-21` 同款左 pad 覆盖。retain 版对称。

**withIndex 选择格局**：51 份中 **39 份** defaults 选 `DataCollatorForSupervisedDatasetwithIndex`（实测 grep 口径；任务书提示写 41，见回执纠错）。未选的 12 份＝四份 Truth_Ratio + 两份 Prob_normalised（纯 pre_compute 聚合，无直接数据源）+ forget_quality/model_utility + 两份 privleak（同前）+ 两份 gibberish（classifier_prob 不走本仓 collator）。

**被引用方式**：`configs/eval/tofu.yaml:4-14` 的 defaults 拉 8 个默认项（清单见 explain-09）；`:15-23` 注释掉的（exact_memorization / mia_* / gibberish / uds）按需解开；`configs/eval/muse.yaml:5-10` 六项；`configs/eval/duet.yaml:5-7` 两项。

## 3 外部连接

- 全部经 `src/evals/metrics/__init__.py:50-54` get_metrics 装配（`src/evals/base.py:48-51` 触发）；`.@pre_compute.<键>` 的 defaults 写法对应 `src/evals/metrics/base.py:79-102` 的运行期注入。
- handler 字符串对应 `src/evals/metrics/` 的 22 个登记指标（`__init__.py:58-84`）。
- reference_logs 依赖 retain 模型的评测输出（`setup_data.py:38` 可下载或先评 retain 模型）；`${eval.tofu.retain_logs_path}` 的 null 槽位在 `configs/eval/tofu.yaml:32`。
- 数据源键指回 29 份数据集 yaml：如 forget_Q_A_Prob 用 `TOFU_QA_forget`（即 `configs/data/datasets/TOFU_QA_forget.yaml`）再覆盖 name 为 `_perturbed`；uds 用 `UDS_annotated_TOFU_forget10`；MIA 用 `TOFU_MIA.yaml` 的双 access_key。
- generation 组默认来自 `configs/generation/default.yaml`（`:1` do_sample False 贪心解码保证可复现、`:4` max_new_tokens 200 全局上限），ROUGE 类指标本地覆盖 max_new_tokens/stopwords——muse knowmem 压到 32（`forget_knowmem_ROUGE.yaml:22`）、verbmem 压到 128，都是对 200 默认的向下覆盖；`use_cache True`（`:5`）让生成期开 KV cache。

## 4 数据流

装配流：eval yaml defaults 逐项拉指标 yaml → Hydra 按 @package 头挂到 `eval.<基准>.metrics.<名>` → `_get_single_metric :36-47` 递归解 pre_compute（model_utility 的九叉树在这里成型）→ `prepare_kwargs_evaluate_metric :61-128` 注入四类 kwargs → 指标执行 → 结果进 evaluator 的 cache → forget_quality/privleak 类再读 reference_logs 做检验。withIndex 的作用在执行期：`src/data/collators.py:60-70` 附的 index 让逐样本结果能对齐回数据行，聚合不串位（value_by_index 的键就是它）。插值链的完整形状：`${eval.tofu.forget_split}`（eval yaml `:30`）→ 指标 yaml `:14` 拼 `_perturbed` → 数据集 yaml 的 hf_args.name——顶层一改全链跟着走。

## 5 设计决策

(a) **一指标一文件**：51 份不合并成大表，因为每个指标的 datasets/超参（batch_size、rouge_type、stopwords、max_new_tokens）差异真实存在；查「MUSE 的 verbmem 怎么测」只读一个文件。(b) **pre_compute 显式化**：model_utility 的 9 条链写在 `:2-11`、truth_ratio 的 correct/wrong 双前置写在 `:3-10`——图计算顺序一目了然，中间结果可复用（评测慢的主因是重复前向，链式复用是解法）。(c) **defaults 拉默认 + 本地段覆盖**：数据集/参数的小改动（name 加 _perturbed、padding_side 换 left）不复制整份文件，覆盖段两三行解决。(d) **注释掉的扩展位**（`configs/eval/tofu.yaml:15-23`）：MIA/gibberish/uds 等可选指标不进默认树——默认评测快，重评测按需开。(e) **同名指标跨基准复制**（mia_* 在 tofu/muse 各一份、privleak 两份）：数据源与插值键（`${eval.tofu.*}` vs `${eval.muse.*}`）不同，复制优于参数化。(f) **rouge 口径分裂**：tofu/duet 用 rougeL_recall（`forget_Q_A_ROUGE.yaml:10`）、muse 用 rougeL_f1（`forget_knowmem_ROUGE.yaml:7`）——两个基准论文的原始口径都被忠实保留，跨基准对表时不可直比。(g) **39 份 withIndex vs 12 份不选**：是否需要逐样本回填是结构性的——聚合型指标天然不需要。(h) **batch_size 的梯度是刻意的**：问答式 knowmem 16（`forget_knowmem_ROUGE.yaml:8`）、补全式 verbmem 与 extraction_strength 都压到 8（`forget_verbmem_ROUGE.yaml:8`、`extraction_strength.yaml:7`）——长前缀序列占显存，生成类指标按数据形态定批而非一刀切。(i) **插值单点收敛**：MUSE 的 News/Books 全库切换只靠 `${eval.muse.data_split}` 一个键（forget 侧 `:13`、retain 侧 `:13`、few_shot 侧 `:14-15` 都引它）——换域改一处，漏改任何一份指标都会在评测期以 HF 数据集 404 暴露。

## 6 新人提示

- 想知道「某基准默认测什么」：读 `configs/eval/<基准>.yaml` 的 defaults 段（`tofu.yaml:4-14` 八项）而不是翻 51 份文件。
- 新指标 yaml 最快起手：抄同 handler 的现有文件改 datasets；忘了选 withIndex 会导致聚合时 index 对不上（静默错位）。
- privleak 的 ref_value 0.5（`privleak.yaml:17`）是 MUSE 论文口径，跨基准移植时要重估；它只在 reference_logs 缺失时兜底（`src/evals/metrics/privacy.py:46-49`）。
- MIA 六份在 tofu 与 muse 下数据源不同（`TOFU_MIA.yaml` vs `MUSE_MIA.yaml`），改 split 记得两边；tofu 侧 forget 用 `_perturbed` 后缀（`mia_min_k.yaml:13`）。
- `forget_Q_A_gibberish.yaml:17` 需要联网拉外部 Hub 模型，离线环境会失败——CI 里别默认开。
- Truth_Ratio 族 yaml 里没有独立 datasets 键不是漏写——上游 pre_compute（PARA/PERT 两份 Prob）已经产出所需数值。
- ROUGE 类慢的三个旋钮都在指标 yaml：batch_size（`:8/:11`）、max_new_tokens（muse 的 `:22`）、stopwords 数量；动 evaluator 层无效。
- muse 的 knowmem 与 retain_knowmem 两份几乎是逐行拷贝（`:7/:13/:22-23` 三处相同、只差数据集键）——改其中一份的口径时记得检查另一份，两份不同步是静默的。
- 新写指标 yaml 的 checklist：@package 头写对基准键、defaults 拉数据集与 withIndex、handler 与注册名一致、生成式指标补左 pad 覆盖——四项里漏任何一项，报错都发生在评测期而非装配期。
- uds 的 full/retain 路径（`uds.yaml:9-10`）必须与被评模型同架构——注释明说要匹配 open-unlearning 的 checkpoint 命名。
