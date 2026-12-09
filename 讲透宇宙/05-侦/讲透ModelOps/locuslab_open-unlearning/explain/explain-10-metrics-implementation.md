# explain-10 · 指标实现：七个主文件 + MIA 子包

## 1 角色定位

指标层（图谱层 12 指标实现，17 文件 1778 行）是评测的「函数库」：`src/evals/metrics/` 七个主文件实现 22 个登记指标（`src/evals/metrics/__init__.py:58-84`），覆盖记忆度（probability/ROUGE/truth_ratio）、隐私泄露（privleak/ks_test）、效用聚合（hm_aggregate）与实体替换评测（uds）；`mia/` 子包九个文件是自成一体的成员推断攻击（MIA）工具箱——六个指标 + 六个攻击器类。它们不直接被 evaluator 调用，而是被 `@unlearning_metric` 装饰器包装成 UnlearningMetric 对象后经配置树的 handler 字符串按名取用（配置侧见 explain-11）。这一层的关键洞察是：**指标是自足的**——每个指标自带数据集与 collator 声明、自带 pre_compute 依赖、自带参考日志路径，evaluator 只管循环。

## 2 内部结构

**`src/evals/metrics/__init__.py`（84 行）**：`:4-27` import 全部 22 个指标函数；`METRICS_REGISTRY :29`；`_register_metric :32-33`（按 metric.name 登记——注意键是装饰器参数里的字符串名，不是函数名）；`_get_single_metric :36-47`——`:37-43` handler 查表（拼错即 NotImplementedError）、`:44-46` **pre_compute 递归**（先 get_metrics 装配全部前置再 set 进来——依赖图在装配期就成环检测不到，环会在运行期死循环）；`get_metrics :50-54` 批量装配；注册段 `:57-84` 分四组注释（`:58-70` 基础 13 个、`:73-78` MIA 六个、`:81` classifier_prob、`:84` uds）。

**`src/evals/metrics/base.py`（161 行）**：`UnlearningMetric :10-16` 构造（name/metric_fn/data/collators/pre_compute_metrics 五件）；`get_datasets :22-31` / `get_collators :33-40`（`:24-25/:35-36` 有缓存短路——但只在实例存续期内有效）；`set_pre_compute_metrics :42-43`；`evaluate_metric :45-48`（纯调用）；`load_logs_from_file :50-59`（文件不存在抛 ValueError 而非返回空——参考日志缺失是硬错误）；**`prepare_kwargs_evaluate_metric :61-128` 四段式注入**——`:67-71` datasets（cfg 转 data）、`:73-77` collators、`:79-102` pre_compute（`:85-89` cache 命中跳过、`:90-99` 未命中则递归调 pre_metric.evaluate、`:100` 按 access_key 归位）、`:104-126` reference_logs（`:108-110` path 为 None 跳过、`:121-124` 键缺失打警告置 None「马上可能报错」）；`evaluate :130-140` 模板方法（`:132-133` cache 命中仅打日志**不返回**——照常重算再覆盖、`:139` 结果写回 cache）；装饰器类 `unlearning_metric :155-161`（`:159-160` 把普通函数包成对象）。

**`src/evals/metrics/memorization.py`（319 行）** 七个指标：`probability :21`（答案概率——最核心的遗忘度指标）；`probability_w_options :45`（多选概率，TOFU truth_ratio 的前置）；`rouge :76`（生成式 ROUGE，配 predict_with_generate）；`truth_ratio :108`（真值比率；`:114-123` 三个内嵌聚合器 closer_to_1_better/true_better/prob_mean）；`exact_memorization :178`（`:184` 内嵌 _exact_memorization 逐 batch）；`extraction_strength :223`（MUSE 的提取强度）；`retain_extraction_strength`（retain 侧对照）。

**`src/evals/metrics/privacy.py`（66 行）**：`ks_test :6-32`——docstring `:8-9` 明说是 TOFU forget_quality 的实现（对 truth_ratio 统计量做双样本 KS 检验）；`:10-15` 从 pre_compute 取 forget 侧逐样本分数、`:16-24` 从 reference_logs 取 retain 侧、`:25-26` ks_2samp 取 p 值、`:28-31` 无参考日志时警告并置 None。`privleak :35-52`——docstring `:37-41` 记录 MUSE 把 AUC 报成 (1-x) 的口径调整；`:42-49` 取分数（参考缺失退 ref_value）；**`:50-51` 双翻转 `score=1-score` / `ref=1-ref`**、`:52` 相对差公式乘 100。`rel_diff :55-66`（同款但无翻转——privleak 的未调整版）。

**`src/evals/metrics/utility.py`（76 行）**：`hm_aggregate :13-16`——`:15` 取全部 pre_compute 的 agg_value、`:16` `scipy.stats.hmean` 调和平均（TOFU model_utility 九合一）；`classifier_prob :19-76`——`:29-32` 现场加载外部分类器（gibberish 检测用 madhurjindal/autonlp-Gibberish-Detector）、`:34-37` 从 pre_compute 的 text 逐样本取生成文本、`:43-67` DataLoader 逐批 softmax 打分、`:75-76` 双口径返回。

**`src/evals/metrics/uds.py`（159 行）**：`uds :85` 主指标（实体替换后概率差）；`_load_reference_model :27`、`_entity_logprob :47`、`_patched_entity_logprob :59`——把实体换掉重算该位置 logprob，量化「记的是实体还是语境」；数据侧吃 `configs/data/datasets/UDS_annotated_TOFU_forget10.yaml:10` 的 entity_key。

**`src/evals/metrics/utils.py`（340 行）** 公共件：`dict_transpose :15`；`aggregate_to_1D :35`；`get_forget_quality :39`——**只有 3 行且未用装饰器登记**（图谱也未建节点，死代码候选；真正的 forget_quality 是 privacy.py 的 ks_test）；`run_batchwise_evals :44`（指标执行引擎：DataLoader 分批 + 收集）；`evaluate_probability :82`；`tokenwise_logprobs :106` / `tokenwise_vocab_logprobs :149`（逐 token logprob 的两个口径——前者只取目标位、后者全词表）；`MultiTokenEOSCriteria :193` 与 `stop_sequences_criteria :233`（多 token 停止序列——`community/methods/AltPO/generate.py:150-187` 与 `:190-205` 是它们的逐字拷贝）；`eval_text_similarity :251`；`extract_target_texts_from_processed_data :333`。

**MIA 子包（`src/evals/metrics/mia/`）**：`__init__.py` 的六个 `@unlearning_metric`——`:24` mia_loss、`:35` mia_min_k（`:43` k 参数）、`:47` mia_min_k_plus_plus、`:59` mia_gradnorm（`:67` p 范数参数）、`:71` mia_zlib（`:79` 要 tokenizer）、`:83` mia_reference（`:85-86` 无 reference_model_path 直接 ValueError、`:88-92` 现场加载参考模型）；`:20-21` 符号约定注释（**higher score = less likely member**，一切 MIA 数值解读的锚）。攻击器类家族：`all_attacks.py` 的 `AllAttacks` 枚举七值（六实现 + RECALL 未入映射）与 Attack 基类；`loss.py:9` LOSSAttack、`min_k.py:10` MinKProbAttack、`min_k_plus_plus.py:7` MinKPlusPlusAttack（继承 MinK）、`gradnorm.py:13`、`zlib.py:14`、`reference.py:9`。`utils.py`：`get_attacker :15-27` 六项映射；`mia_auc :30-70`——`:37` docstring 写明 data 需 forget/holdout 两键、`:44-45` 口径注释（forget 比 holdout 更可能是成员时 AUC=1）、`:55-56` 对两组各跑一遍 attack、`:64-67` 拼分数与 **labels = [0]·forget + [1]·holdout（holdout 是正类）**、`:68-69` roc_auc_score 双写 auc/agg_value。

## 3 外部连接

- 上游：`src/evals/base.py:48-51` load_metrics → `get_metrics :50-54` 装配；运行期 `src/evals/base.py:100-106` 调 `evaluate :130`（cache 从 evaluator 传入——指标间复用中间结果的通道）。
- 数据层：指标经 `base.py:22/:33` 自建 DataLoader（39 份指标 yaml 选 withIndex collator 以回填逐样本结果，见 `src/data/collators.py:60-70`）。
- 模型层：uds 的 `_load_reference_model :27` 与 mia_reference 的 `:88-92` 各自加载参考模型。
- 横向：`MultiTokenEOSCriteria :193` 被 AltPO 社区脚本拷贝（`community/methods/AltPO/generate.py:150`）——src 版是正本；T3 的两个指标在 `src/evals/metrics/t3.py`（t3_loss/t3_accuracy，explain-05 已述）。
- 外部库：classifier_prob 走 transformers `AutoModelForSequenceClassification`（`utility.py:29-32`）；MIA 全部纯 torch + sklearn（`mia/utils.py:9`）。

## 4 数据流

单指标执行（以 probability 为例）：指标 yaml 树 → `_get_single_metric :36`（先递归解 pre_compute——truth_ratio 要先跑 probability_w_options）→ evaluator 循环到它 → `evaluate :130` → `prepare_kwargs_evaluate_metric :61` 注入四类 kwargs（data/collators/pre_compute 结果/reference_logs）→ `run_batchwise_evals :44`（`evaluate_probability :82` + `tokenwise_logprobs :106`）→ 逐样本 dict 结果按 index 回填 → `aggregate_to_1D :35` → `:139` 写回 cache → evaluator `:109-110` 落盘。MIA 流：mia_loss yaml → `mia_auc`（`mia/utils.py:30`）→ 直接实例化攻击器类（不走 get_attacker）→ forget 与 holdout 各算 score → `:68` AUC。

## 5 设计决策

(a) **指标自带数据源**（`base.py:22-40`）：每个指标 yaml 里声明 datasets/collators，指标不依赖训练数据——同一指标能对任何 checkpoint 复算。(b) **pre_compute 依赖图**（`__init__.py:44-46` + `base.py:79-102`）：truth_ratio→probability_w_options→probability 的链在配置里显式声明、装配期递归成树、运行期靠 cache 复用——评测慢的主因是重复前向，这是结构性解法。(c) **装饰器登记而非手写表**：`unlearning_metric :155-161` 让注册跟着定义走，`:57-84` 的注册段只是 import 副作用；代价是忘写注册段就是查表失败。(d) **MIA 用类家族 + 指标薄壳**：Attack 基类的模板方法让新攻击只需覆写 compute_batch_values/compute_score；MinK++ 继承 MinK 是直接收益。(e) **符号约定写死在注释**（`mia/__init__.py:20-21`）+ **口径翻转写死在 docstring**（`privacy.py:39-41`）：MIA 分数方向与 MUSE 的 (1-x) 口径是两大混淆源，注释即契约。(f) **get_forget_quality 的 3 行孤儿**（`utils.py:39`）：既未装饰登记也无调用——反例提醒「登记即接口」。(g) **cache 命中仍重算**（`base.py:132-133` 只打日志不返回）：正确性优先于速度，防 cache 内数据陈旧；真正的跳过逻辑在 evaluator 层（explain-09 `:85-92`）。

## 6 新人提示

- 加新指标三步：写函数（签名收四类 kwargs）→ `@unlearning_metric(name=...)` 装饰 → `src/evals/metrics/__init__.py:57-84` 对应组加 import + _register_metric；再写 yaml（explain-11）。
- MIA 分数方向记不住就看 `mia/__init__.py:20-21`——higher score = less likely member；AUC 的正类是 **holdout**（`mia/utils.py:65-67`），别想当然以为 forget 是 1。
- privleak 与 rel_diff 的区别只在 `:50-51` 的双翻转——MUSE 口径用前者、普通相对差用后者。
- ROUGE 类指标慢（要生成），调 batch_size 在指标 yaml，别在 evaluator 层找。
- `utils.py:39` 的 get_forget_quality 别用——真正的 forget_quality 是 privacy.py 的 ks_test + reference_logs 组合（`:6-32`）。
- AltPO 脚本里的停止序列是 `utils.py:193-248` 的旧拷贝，修 bug 记得改 src 正本。
- Truth_Ratio 系与 Prob_normalised 系的 yaml 没有 datasets/collators 键不是遗漏——它们是纯聚合指标，吃 pre_compute 的输出。
- pre_compute 写成环不会在装配期报错（`:44-46` 无环检测）——评测卡死不动时先查 yaml 的 pre_compute 链。
- 调试单个指标不想跑全套：把 `configs/eval/tofu.yaml:4-14` 的 defaults 注释到只剩目标指标再跑 eval.py——装配树小了，print 断点的输出量也小；`get_metrics :50-54` 只装配当前树里的。
- 新指标忘了写注册段时的症状是 NotImplementedError 带 handler 名——去 `src/evals/metrics/__init__.py:57-84` 补一行 import + `_register_metric` 即可，不用动别处。
