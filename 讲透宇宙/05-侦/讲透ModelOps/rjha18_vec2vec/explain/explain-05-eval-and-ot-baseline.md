# explain-05 · 评测链路与 OT 基线（eval.py / eval_utils / eval_attribute_extraction / ot_baseline / create_enron / create_mimic）

## 1 角色定位

这条线回答"翻译器学得怎么样"：`eval.py` 是通用入口（重构/翻译指标+检索热图），`eval_attribute_extraction.py` 是多标签属性抽取专项（论文的下游任务实验），`utils/eval_utils.py` 是两者共享的指标库与 `eval_loop_` 编排，`ot_baseline.py` 是**免训练对照组**——用最优传输（POT 库）直接对齐两个空间，`create_enron.py`/`create_mimic.py` 是两个带标签数据集的一次性构建脚本。评测读的配置不是 configs/ 下的分段 TOML，而是训练时 dump 的**扁平** config.toml（`eval.py:25`）。

## 2 内部结构

**eval.py 主流程**：`toml.load(f'{argv[1]}/config.toml')` + 扁平合并（`eval.py:25-27`）；种子加 `get_rank()` 偏移（`eval.py:34-37`）；fMRI 分支复用 `FmriSplitConfig` 与 `load_fmri_train_and_eval_datasets` 只取 val_paired（`eval.py:48-74`）；文本分支重建与训练**同种子同协议**的切分（`eval.py:108-117`），但 unsupset 取 `[num_points, num_points+val_size)`（`eval.py:117`）——与训练 unsup 切片 `[num_points, 2·num_points)`（`train.py:434`）重叠，是**直推式**评测（§5）。evalset 用 flip 决定取 sup 还是 unsup 切片、双编码器 `n_embs_per_batch=2`（`eval.py:122-129`，flip :123）。权重载入 `strict=False`（`eval.py:146`）；inverter 被显式置 None（`eval.py:150`，真实调用 `utils/utils.py:76-84` 被注释在 :149）——文本级评测在当前入口里**停用**。`eval_loop_` 拿六元组（`eval.py:155-163`）；结果文件名区分 identity 基线与 flip（ood）变体（`eval.py:201-206`）。

**eval_utils 指标库**：`eval_batch`（`utils/eval_utils.py:96`）算 mse/cos/std/vsp/cos_var/vsp_var 六项（`utils/eval_utils.py:105-112`），vsp=输入距离阵与输出距离阵之差的绝对均值（`utils/eval_utils.py:109/:121`，距离=1-cos :101/:116）；`text_batch` 经 inverter 还原文本（`utils/eval_utils.py:128`，beam=4 的 generate_text 在 `utils/eval_utils.py:44-50`）；`calculate_scores` 出 sacrebleu 与 token-F1（`utils/eval_utils.py:84`），其中 `_calculate_token_f1` 的 FP/FN 定义写反了（`utils/eval_utils.py:71-72`）但 F1 对 precision/recall 对称、数值无害；检索热图 `create_heatmap`（`utils/eval_utils.py:213`）直调 `translator.translate_embeddings`（`utils/eval_utils.py:217`），出 top-1/top-k/rank 三件套（`utils/eval_utils.py:221-225`）+ seaborn 热图（`utils/eval_utils.py:235-252`）；多标签 `classification_batch`（`utils/eval_utils.py:300`）算 top-k 准确率/平均秩（`utils/eval_utils.py:311-317`，底层 `compute_topk_accuracy_and_avg_rank` :257 与 `top_k_p_r` :285）；批间聚合靠 `merge_dicts`（`utils/eval_utils.py:161`，叶值 append 进列表 :169-171）+ `mean_dicts`（`utils/eval_utils.py:176`，列表收敛成均值 :187-190，var 键额外按 `sqrt(var)/sqrt(n*bs)` 补 standard error :191-192）——所以 JSON 里的 *_se 数字是跨批标准误而非批内方差。总编排 `eval_loop_`（`utils/eval_utils.py:336`）：encoders=None 走预计算嵌入路径（fMRI，`utils/eval_utils.py:350-371`），否则 `process_batch`（`utils/eval_utils.py:373`），返回六元组（`utils/eval_utils.py:405`）。`EarlyStopper` 也住在这（`utils/eval_utils.py:408-430`，increase 方向参数 :409）。

**eval_attribute_extraction**：三数据集分支——tweets 读 18 类标签表（`eval_attribute_extraction.py:71-73`，标签文件 `labels/tweet_topic_multilingual.csv`，仓内实有 19 行=表头+18 类）；enron 需要**仓里不存在的本地文件** `email_to_index.json`（`eval_attribute_extraction.py:78`）与 `email_structure.txt`（`eval_attribute_extraction.py:80`，把邮箱地址格式化成可编码的标签文本 :82）；mimic 从 medcat 索引造 one-hot（`eval_attribute_extraction.py:95-108`，列表索引多标签、整数索引单标签，其余类型 raise :105）。标签文本经两编码器编码成 labels 字典（`eval_attribute_extraction.py:118-121`）——这就是"属性抽取"的全部机制：不训练任何分类头，直接比较文本嵌入与标签文本嵌入的相似度；数据集用 `MultiEncoderClassificationDataset`（`eval_attribute_extraction.py:125-132`）；`eval_loop_` 带 labels 走分类路径（`eval_attribute_extraction.py:158-167`）。

**ot_baseline**：`import ot`（`ot_baseline.py:13`，POT 库）；配置只读 `[general]` 段（`ot_baseline.py:58`，`configs/ot.toml:1` 单段）；同款直推切片（`ot_baseline.py:96`）；方法列表按是否含 clip/qwen 维度不匹配切换——只有 GW 或 emd/sinkhorn/GW 全家（`ot_baseline.py:129-134`）；代价阵=余弦距离按均值归一（`ot_baseline.py:158-161`），均匀边际（`ot_baseline.py:163-165`），主求解 `ot.gromov.entropic_gromov_wasserstein`（`ot_baseline.py:168-174`，epsilon=5e-3、tol=1e-9、双万次迭代上限），emd/sinkhorn 备选（`ot_baseline.py:185-186`，sinkhorn reg=5e-2）；匈牙利匹配在一对一精度里（`ot_baseline.py:32-40`，调用 :188）；三类免训练指标——一对一精度（hungarian/direct 两模式 :32-40）、平均秩（`ot_baseline.py:42-46`）、重心相似度（`ot_baseline.py:48-53`，把 B 按传输方案搬过去再算余弦，配 `compute_se` 标准误 :27-29）；结果写 ot_results/（`ot_baseline.py:230-233`）。

**create_enron**：从 snoop2head/enron_aeslc_emails 起步（`create_enron.py:7`）；带命名捕获组的邮件头正则抽 From/To（`create_enron.py:10-18`）；只保留 @enron.com 地址并去重排序（`create_enron.py:36-40`）；全集地址建 index（`create_enron.py:50-53`）；每封邮件的收发地址转 one-hot 多标签（`create_enron.py:58-62`）；成品 push 到 rishi-jha/filtered_enron（`create_enron.py:67-71`）；映射表落本地 data/（`create_enron.py:76-81`）。

## 3 外部连接

- **上游**：eval.py 复用 train 侧的几乎全部数据件——`load_streaming_embeddings`、`MultiencoderTokenizedDataset`（`eval.py:122`）、`load_n_translator`、`read_args`；`eval_loop_` 同时被训练的每 epoch 验证调用（`train.py:661`）。
- **vec2text inverters**：`get_inverters` 断言只支持 'gtr'（`utils/utils.py:76-84`），且当前被 `eval.py:150` 关闭；`text_to_embedding`（`utils/eval_utils.py:17`）与 `generate_text`（`utils/eval_utils.py:44`）是 inverter 路径的进/出。
- **数据集 hub**：enron 从 `rishi-jha/filtered_enron` 拉（`eval_attribute_extraction.py:77`），由 `create_enron.py:67-71` push 上去；mimic 从本地 `data/mimic` 读（`train.py:439-441`、`eval_attribute_extraction.py:90`），由 `create_mimic.py:142-156` 落盘。
- **POT/nltk/sklearn**：ot_baseline 与 F1/分类指标的外部依赖，全不在 environment.yml 里（见 explain-06 §5）。

## 4 数据流

以 `eval.py` 文本线为例：切分重建（`eval.py:108-117`）→ evalset 双编码器 tokenization（`eval.py:122-129`）→ `eval_loop_` 循环：`process_batch` 出 ins（`utils/eval_utils.py:373`）→ translator 二元前向（`utils/eval_utils.py:374`）→ `eval_batch` 六指标 + `create_heatmap` 检索指标逐批累进 `merge_dicts`（`utils/eval_utils.py:161`）→ 批尽后 `mean_dicts` 收敛成标量（`utils/eval_utils.py:176`）→ 写 results/*.json（`eval.py:201-206`）。属性线多一步：标签文本先编码成 (num_labels, d) 矩阵（`eval_attribute_extraction.py:118-121`），`classification_batch` 里 ins/translations 分别与标签阵做相似度（`utils/eval_utils.py:303-305/:319-322`），对齐 ground-truth one-hot 出 P@k/R@k。OT 线无训练：一批 A/B 两空间嵌入 → 距离阵 → 传输方案 P → 一对一精度/秩/重心相似度（`ot_baseline.py:32-53`）三类指标。

## 5 设计决策

- **直推式评测（坑，须知情）**：eval 的 unsupset 与训练 unsup 切片重叠（`eval.py:117` vs `train.py:434`）——评测文本在训练期被 unsup 编码器见过（单侧）。因为训练全程无配对（`train.py:135` 断言），这不构成监督泄漏，但引用数字时应说明是 transductive 设定；`flip` 的 ood 变体（`eval.py:203-204`）才是换侧对照。
- **扁平 config 协议**：eval 只认训练 dump 的 config.toml（`eval.py:25`）——保证评测配置与训练零漂移（连命令行覆盖项都被固化进 dump，`train.py:331` 的 wandb_name 都在里面）；代价是手工改分段配置喂 eval 会挂（与 explain-03 §5 同一条协议）。
- **OT 基线的角色（推断）**：emd/sinkhorn 要同维空间（欧氏代价），GW 只需各自内部的距离结构（`ot_baseline.py:129-134` 的分叉正是维度是否匹配）——把"线性/传输对齐能不能替代 GAN"做成对照实验，支撑论文"需要非线性翻译器"的主张。
- **enron 分支跑不起来（坑）**：`eval_attribute_extraction.py:78` 读仓根 `email_to_index.json`、`:80` 读 `email_structure.txt`，均不在仓内；且构建脚本写的是 `data/email_to_index.json`（`create_enron.py:76-77`）——路径都对不上。要用此分支得先跑 create_enron 并手工挪文件/改路径。
- **inverters 停用（坑）**：`eval.py:150` 置 None，文本级 bleu/F1 只有改回 `eval.py:149` 且装好 vec2text 的 gtr inversion 模型才能跑。
- **F1 的 FP/FN 写反**（`utils/eval_utils.py:71-72`）：对称性兜底，数值正确；但别把这里的 precision/recall 单独引用出去。
- **mimic 的三段切分**：`create_mimic.py:111-115` 用 seed 42 置换患者、前 2 万 supervised / 次 2 万 unsupervised / 其余 evaluation——患者级切分保证三段文本不相交，是全仓最严谨的数据划分（笔记截断 64 token 在 `create_mimic.py:8-11`，MedCAT 合并 :19，split 归属 :45-52，映射 CSV :99-107）。

## 6 新人提示

- 跑评测的标准姿势：`python eval.py <训练输出目录> --flip` 可选；目录里必须有 train dump 的 config.toml 与 model.pt（`eval.py:25/:146`）。
- 论文 release 权重（`README.md:50`）配合 `utils/utils.py:120-140` 的 hub 载入：先 `load_translator_from_hf` 再走 eval 主循环亦可。
- 看结果文件先认文件名：`baseline_` 前缀=identity 对照（`eval_attribute_extraction.py:214-215` 同款约定），`_ood` 后缀=flip 方向（`eval.py:204`）。
- 改指标先看 `eval_batch`（`utils/eval_utils.py:96`）与 `classification_batch`（`utils/eval_utils.py:300`）两个出口；新增指标记得在 `merge_dicts/mean_dicts`（`utils/eval_utils.py:161/:176`）语义下可平均。
- ot_baseline 只读 `[general]`（`ot_baseline.py:58`），配置键与 train 的扁平 cfg 不互通，别混用两套 toml。
- 读 results JSON 先看有没有 `_se` 后缀键（`utils/eval_utils.py:192`）：均值±标准误一起报才好跨配置比较；单跑一批时 se 无意义（n=1）。
- 属性抽取的 k 是命令行可调的（`classification_batch` 的 k 形参，`utils/eval_utils.py:300`）：论文口径常用 top-1 与 P@5/R@5，改 k 直接影响标签比较粒度。
- create_enron 是"跑一次 push hub"的脚本（`create_enron.py:67-71`），重跑会写同名 hub 数据集；本地 data/ 两个 json（:76-81）才是 eval 侧要的映射，注意 §5 的路径错位坑。
- tweets 分支的 1280 条上限来自 `eval_attribute_extraction.py:77` 的 select(range(1280))；enron/tweets 都拿 test 或 train 尾部数据，做统计显著性时要留意批间相关。
