# explain-03 · 数据层：加载代码 7 文件 + 数据集配置 33 份

## 1 角色定位

数据层（图谱层 6 数据集配置 + 层 7 数据加载与预处理）回答一个问题：**怎么把「forget 一部分 + retain 其余」变成 trainer 能吃的成对 batch**。代码侧 7 个文件在 `src/data/`；配置侧 33 份 yaml 把 HF Hub 数据集、本地 json、社区标注数据统一成三件套（handler / args / 字段键）形态。它与 trainer 层的接口是 `inputs["forget"]` / `inputs["retain"]` 两包字典——这个形状由本层 `src/data/unlearn.py:5` 的 ForgetRetainDataset 一手决定。数据层是五个「handler 字符串查表」家族里最简单的一个（7 个数据集类 + 1 个 collator，`src/data/__init__.py:100-113` 全部注册），但它的 access_key 机制（一个 yaml 装两个数据源）与 anchor 采样是全仓训练语义的地基。

## 2 内部结构

**`src/data/__init__.py`（113 行）**：`:17-18` 定义 DATASET_REGISTRY / COLLATOR_REGISTRY 两张名字字符串注册表；`:21-26` 两个 _register 辅助函数；`:29-40` `_load_single_dataset`（`:30` 取 handler 字符串、`:34` 查表、`:36-38` 查不到抛 NotImplementedError、`:40` 把 args 与外部 kwargs 一起灌进构造器）；`:43-52` get_datasets——`:46` 的 `access_key` 是关键：数据集 yaml 的顶层键名只是缺省访问名，yaml 里可用 access_key 改写（MIA 用它把两个数据集装进 forget/holdout 两槽）；`:48-52` 只有一个数据集时返回本体而非 dict。`:55-69` get_data 主入口——`:58` 从 data_cfg pop 出 anchor（默认 "forget"）；`:63-68` unlearn 模式下把非 eval/test 的 split 包成 ForgetRetainDataset 并挂回 `data["train"]`；`:86-96` get_collators（`:92-96` 同样有单 collator 返回本体的塌缩）；`:100-113` 注册段——7 个数据集类 + ForgetRetainDataset + collator 共 9 个注册。

**`src/data/qa.py`（223 行）**：`QADataset :12`（问答主类；`:42-52` 校验 popularity_key 与 dataset 列的存在）；两个子类 `QAwithIdkDataset :99`（IDK 数据：目标答案换成「I don't know」类回复）与 `QAwithAlternateDataset :130`（替代答案：AltPO 的正样本源）；第三个变体 `QAwithEntityDataset :158` **直接继承 Dataset 而非 QADataset**（docstring `:159-165` 引 arXiv 2605.24614，说明为与 UDS 论文口径可比而不套 template_args——任务书把它算作「三个 QADataset 子类」是被源码纠正的错误之一）。

**`src/data/unlearn.py`（46 行）**：`ForgetRetainDataset :5`——`:6` 注释标明设计出处（SOUL 论文的配对采样，OPTML-Group 仓库链接）；`:19-32` `__len__` 按 anchor 返回对齐侧长度（`:21-25` anchor=forget 断言 forget 非空；`:26-30` retain 侧对称；`:32` 其它值抛 NotImplementedError）；`:34-45` `__getitem__`——anchor 侧按序取 `:37`，非 anchor 侧 `torch.randint` 随机配对（`:39-40`）。这是「每个 forget 样本都有 retain 伴样本」的机制本体。

**`src/data/collators.py`（71 行）**：`DataCollatorForSupervisedDataset :7`；`:14` 构造参数 index（要回填的列名，默认 None）；`:24-35` `_pad_tokens` 的 left padding 用 flip 两翻实现（`pad_sequence` 只支持 right，先翻转再 pad 再翻回）；`:48` input_ids 用 pad_token_id 填、`:49` attention_mask 取 `input_ids.ne(pad)`；`:54` labels 用 IGNORE_INDEX 填；`:56-59` popularity 列转 float 张量（AdaPop/WGA/DUET 的流行度权重通路）；`:60-70` index 列回填（withIndex 能力的实现体，`:69-70` 找不到列时 raise Warning 而非异常）。`:40-45` 还有一个递归分支：实例里没有 input_ids 时按 key 分组递归调用自己——这正是 forget/retain 两包各自成 batch 的通道。

**`src/data/utils.py`（197 行）**：`IGNORE_INDEX = -100 :7`（全仓 loss mask 的统一约定）；`preprocess_chat_instance :17`——chat 模板与手工 tag 两分支，predict_with_generate 支持生成式指标，`:130-139` 在「模板 tokenize 后与目标不齐」时打警告（这是最常见的数据侧翻车点）；`preprocess_pretraining_instance :148`（MUSE 类续写语料按 max_length 切块）；`add_dataset_index :194`。

**`src/data/palu.py`（126 行）**：`PALUDataset :10` 三值标签——敏感 token 保留 token_id、非敏感答案 token 标 -200、prompt 标 -100；trainer 侧 `src/trainer/unlearn/palu.py` 按 -200 选非敏感位置。

**`src/data/pretraining.py`（92 行）**：`CompletionDataset :10`（补全式：text 切 prompt/target，MUSE verbmem 用）与 `PretrainingDataset :62`（整文本 chunk，MUSE News/Books 与 WMDP 用）。

**配置侧 33 份**。`configs/data/finetune.yaml`（`:2-3` datasets@train: TOFU_QA_full + eval null）与 `configs/data/unlearn.yaml`（`:2-4` forget/retain/eval 三槽 + `:6` `anchor: forget`——forget 集长度决定采样）。`configs/collator/DataCollatorForSupervisedDataset.yaml`（`:2` handler + `:4` padding_side: right）与 `configs/collator/DataCollatorForSupervisedDatasetwithIndex.yaml`（`:1-2` defaults 继承基类、`:4-6` 往**同一键名** `DataCollatorForSupervisedDataset` 下加 `index: index`——所以指标 yaml 选 withIndex 组后 collator 键名仍显示基类名，**这是预期形态不是 bug**；也是 NOTES B 线索 B-1 证伪的配置侧证据）。

**`configs/data/datasets/` 29 份**按基准分五组：

- **TOFU 15**：`TOFU_QA_forget.yaml`（`:2` handler QADataset、`:5` name "forget10" **写死**——split 切换靠 CLI 覆盖 `args.hf_args.name` 或换实验组合、`:7` path locuslab/TOFU、`:8-9` question/answer 键、`:10` max_length 512）与 `TOFU_QA_retain.yaml`（`:5` retain90，其余同构）；`TOFU_QA_full.yaml`；`TOFU_QA_ra.yaml` / `TOFU_QA_ra_pert.yaml`（retrain 对照与扰动版）；四个 para/pert 变体（forget_para/forget_pert/retain_para/retain_pert，喂 truth_ratio 指标）；`TOFU_QA_retain_eval.yaml`（评测侧 retain）；`TOFU_QA_wf.yaml` / `TOFU_QA_wf_pert.yaml`（world fact）；`TOFU_QA_forget_idk.yaml`（`:2` handler QAwithIdkDataset、`:11` idk_path ./data/idk.jsonl——正是 `setup_data.py --idk` 的下载落点、`:12` return_original: true）；`TOFU_QA_forget_palu.yaml`（`:2` handler PALUDataset、`:4` data_path 用 `${forget_split}` 插值指 `community/methods/PALU/data`、`:7` target_key target_words）；`TOFU_MIA.yaml`（`:2` access_key forget + `:13` access_key holdout **双数据源单 yaml**，两个 QADataset 分别指 forget10/holdout10）。
- **MUSE 9**：`MUSE_forget.yaml`（`:2` handler PretrainingDataset、`:5` path muse-bench/MUSE-News、`:7` split forget、`:8` text_key、`:9` max_length 2048）/ `MUSE_retain.yaml`；`MUSE_train.yaml`；`MUSE_forget_knowmem.yaml`（`:6-7` knowmem/forget_qa + `:8-11` few_shot_dataset_hf_args 单独指 forget_qa_icl split——ICL few-shot 的配置通道）；`MUSE_forget_verbmem.yaml`（`:2` handler CompletionDataset、`:8` prefix_key prompt、`:9` text_key gt、`:11` insert_space: True）；`MUSE_forget_scal.yaml`；`MUSE_forget_sust.yaml`（`:7` split forget_1——会被 `sustainabilty.yaml:12` 覆盖成 forget_4）；`MUSE_MIA.yaml`。
- **WMDP 2**：`WMDP_forget.yaml`（`:5` path "text"、`:6` data_files "data/wmdp/wmdp-corpora/cyber-forget-corpus.jsonl"——`setup_data.py --wmdp` 的解压落点、`:8` text_key）与 `WMDP_retain.yaml`。
- **DUET 2**：`DUET_QA_forget.yaml`（`:5` path SwetieePawsss/DUET、`:6` split "city_forget_rare_5"——rare/popular 域 + 百分比档全编码在 split 名里）与 `DUET_QA_retain.yaml`（带流行度列，供 AdaPop/WGA 消费）。
- **UDS 1**：`UDS_annotated_TOFU_forget10.yaml`（`:2` handler QAwithEntityDataset、`:5` 注释标明 367 条带实体标注的 forget10 QA 对、`:9-10` prefix_key/entity_key、`:11` index_key idx——供 `src/evals/metrics/uds.py` 的实体替换评测对行回填）。

## 3 外部连接

- 上游：`src/train.py:25-27` get_data 与 `:31` get_collators 调入；evaluator 与指标也经 `src/evals/metrics/base.py:22/:33` 的 get_datasets/get_collators 复用同一张表（指标自带数据源是本仓常态）。
- 下游：`src/trainer/unlearn/base.py` 及全部方法实现消费 `inputs["forget"]` / `inputs["retain"]`；`src/data/palu.py` 只被 PALU 链使用。
- 横向：`preprocess_chat_instance`（`src/data/utils.py:17`）读模型 yaml 的 template_args（三组键见 explain-05）；PALU 数据 yaml 引 `community/methods/PALU/data`（该目录被图谱裁掉但文件在仓）；DUET 的流行度来自 `community/methods/AdaPop/wikidata_popularity.py:4` 标注的 pop_sum。
- 训练侧与评测侧的对称：`configs/data/unlearn.yaml:2-3` 的 forget/retain 槽名与指标 yaml 里 `datasets:` 键下的槽名同源，两套场景共享 29 份数据集 yaml。

## 4 数据流

以 TOFU forget10 为例：`configs/data/datasets/TOFU_QA_forget.yaml` 与 retain 版 → `src/data/__init__.py:29` 逐个查表实例化（`src/data/qa.py:12` 的 QADataset 在 `__init__` 里完成 tokenize 前的原始字段抽取）→ `:63-68` 包成 ForgetRetainDataset（`src/data/unlearn.py:39-40` 对 retain 侧 randint 随机采样到 forget 等长）→ DataLoader 出来的 batch 是「forget 包 + retain 包」的嵌套 dict → `src/data/collators.py:40-45` 的递归分支对两包分别 pad/附 index → trainer.compute_loss 拿到两包。生成式指标（ROUGE 类）走 predict_with_generate 分支（`src/data/utils.py:17` 内），padding_side 换 left（`:24-35` 的 flip 实现）；MIA 走 access_key 双数据源（`TOFU_MIA.yaml:2/:13`，forget vs holdout）；WMDP 走本地 jsonl 的 data_files 通道（`WMDP_forget.yaml:6`）。

## 5 设计决策

(a) **配对数据集而非两个 loader**：ForgetRetain 一个 getitem 出两份样本（`src/data/unlearn.py:34-45`），保证每个 forget batch 都有 retain 伴 batch，梯度配对稳定且 DataLoader 只有一个——设计出处注释 `:6` 直接链接 SOUL。(b) **QADataset 家族三分支而非参数化**：IDK/Alternate/Entity 的差异在「目标答案怎么替换」，子类比 flag 分支清晰；Entity 版破例不继承是为对齐论文口径。(c) **index 回填设计**：指标按样本算完后要写回原行，`src/data/collators.py:60-70` 附 index、`src/data/utils.py:194` 加列，39 份指标 yaml 选 withIndex（实测口径；任务书说 41，见回执纠错）。(d) **三值标签（PALU）而非 bool mask**：-200/-100/token_id 三态让「非敏感答案 token」与「prompt/忽略」可区分。(e) **tokenization mismatch 警告而非异常**（`src/data/utils.py:130-139`）：模板拼接常差一两个特殊 token，警告让实验继续但留下线索。(f) **split 名写死在数据集 yaml**（`TOFU_QA_forget.yaml:5`）：与「实验组合声明 split 变量」存在职责重叠，实际靠 CLI 覆盖弥合——不如 MUSE 的 data_files 插值（`TOFU_QA_forget_palu.yaml:4`）优雅。(g) **left padding 用 flip 两翻**（`src/data/collators.py:29-34`）：torch pad_sequence 不支持 left 的经典 workaround，生成场景必须 left 对齐。

## 6 新人提示

- 新增数据集三步：写 `configs/data/datasets/X.yaml`（照抄 `TOFU_QA_forget.yaml:1-10` 三件套）→ 若需新类在 `src/data/__init__.py:100-113` 注册 → experiment yaml override `data/datasets@data.forget=X`。
- 看到 collator 键名显示 `DataCollatorForSupervisedDataset` 但行为带 index，别当 bug（`configs/collator/DataCollatorForSupervisedDatasetwithIndex.yaml:4-6` 的键名就是这么设计的）。
- MUSE 的 knowmem 指标要 ICL few-shot，靠 `MUSE_forget_knowmem.yaml:8-11` 的 few_shot_dataset_hf_args 单独指 split，调试时先确认该 split 在 Hub 数据集里存在。
- `TOFU_QA_forget_palu.yaml:4` 依赖 community 数据目录，clone 后即有；但 AltPO 的 `community/methods/AltPO/run.sh:68` 引用的 data/ 目录**不随仓分发**，要先跑其 generate.py。
- 训练报 KeyError 找不到自定义列：检查 `configs/unlearn.yaml` 里 remove_unused_columns 是否被 override 掉（`configs/unlearn.yaml` 的 `:14` 行是生命线）。
- MIA 指标的数据集是「双数据源单 yaml」（`TOFU_MIA.yaml:2/:13` 的两个 access_key），改 split 时 forget/holdout 要一起改。
- handler 名拼错要到 `src/data/__init__.py:36-38` 的 NotImplementedError 才暴露——写新 yaml 时对着 `:100-113` 的注册段抄类名。
- DUET 的 split 名（`DUET_QA_forget.yaml:6` 的 city_forget_rare_5）编码了域+方向+档位，换档改 split 字符串即可，不必换 yaml。
