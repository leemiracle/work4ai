# explain-10 · 数据集层：文本基准、多模态基准与处理器（图谱层 9＋10，28 文件）

## 1. 角色定位

`easyeditor/dataset/` 的 28 个文件是全仓的「弹药库」：图谱层 9（18 文件）是文本编辑数据集——counterfact/zsre 两大经典入口（注册在 `easyeditor/util/alg_dict.py:89` 的 DS_DICT）加 knowedit/AKEW/MQuAKE/HalluEditBench 等论文基准；图谱层 10（10 文件）是多模态侧——ComprehendEdit/coco_caption/vqa/adsedit 四数据集＋processor/ 处理器族（按模型分派视觉预处理）。每个数据集类都长一个模板脸：`__init__`（读 json）/`__getitem__`/`__len__`/`collate_fn`（组批出四组张量）/`collate_gpt_fn`（GPT 族右对齐变体）。评测侧（`easyeditor/evaluate/evaluate.py:44`）与编辑器侧（`easyeditor/editors/editor.py:317` 的 edit_dataset 循环）都从这里取数据。

## 2. 内部结构

**门面与两大经典**：`easyeditor/dataset/__init__.py:1`-`easyeditor/dataset/__init__.py:16` 16 条具名导入注册 16 个数据集类（adsedit/HalluEditBench/tfidf_stats/knowns/attr_snippets 五个模块**不在**导出之列——要用得全路径 import）。`easyeditor/dataset/counterfact.py:14` `CounterFactDataset`——`easyeditor/dataset/counterfact.py:64` `collate_fn` 把 batch 组装成 edit_inner/edit_rephrase/loc/cond 四组张量（`easyeditor/dataset/counterfact.py:142` `collate_gpt_fn` 是 GPT 族变体），是 ROME/MEMIT/GRACE 等定位算法的标准入口。`easyeditor/dataset/zsre.py:14` `ZsreDataset`（`easyeditor/dataset/zsre.py:113`/`easyeditor/dataset/zsre.py:188` 两套 collate），产物键与 collate 读键对齐（仓内少数无错位的数据集）。

**论文基准群**：`easyeditor/dataset/knowedit.py:14` `KnowEditDataset`（`easyeditor/dataset/knowedit.py:91` collate，产物带 locality_rs/locality_f 两类特异性键与 portability_r/s/l 三类可迁移键）；`easyeditor/dataset/AKEW_both.py` `AKEWUnifiedDataset`——`easyeditor/dataset/AKEW_both.py:52` `__init__` 按 dataset_type 分派 wikiupdate/counterfact/mquake/unke 四型（unke 型即遗忘线数据源），文件头 `easyeditor/dataset/AKEW_both.py:13`-`easyeditor/dataset/AKEW_both.py:28` 是按模型族的 prompt 模板函数群（get_llama_with_answer 等）；`easyeditor/dataset/MQuAKE.py:14` `MQuAKEDataset`（多跳拼接，`easyeditor/dataset/MQuAKE.py:81`-`easyeditor/dataset/MQuAKE.py:82` 产物只有 target_new/rephrase_prompt 等）；`easyeditor/dataset/LEME.py` `LongFormEditDataset`（zsre/counterfact 两型长文本）；`easyeditor/dataset/HalluEditBench.py:22` `HalluEdi…Dataset`（csv/json 双格式，四维评测结构）；`easyeditor/dataset/Cknowedit.py:16` `CKnowEditDataset`（中文五类：古诗文/字义/成语/注音/俗语，`Cknowedit.py` 用五组中文前缀规则剥 subject）；`easyeditor/dataset/wikibigedit.py:21`（HF 适配层）；`easyeditor/dataset/wiki_recent.py`（WikiData 最新三元组）。

**任务特化群**：`easyeditor/dataset/multitask.py`（四类任务统一成模板化 prompt，`multitask.py` 模块级 add_gpt_sep 给 tokenizer 加 sep）；`easyeditor/dataset/personality.py:20`（人格三特质观点问答）；`easyeditor/dataset/safety.py:17`（SafeEdit 不安全问答）；`easyeditor/dataset/sanitization.py`（机器遗忘：K_F 遗忘集与 K_R 保留集一比一配对，注释言明仅供 SERAC/MEND/FT/LoRA 训练阶段）。

**辅助件（不导出）**：`easyeditor/dataset/attr_snippets.py`（CounterFact 属性 snippet 载体）；`easyeditor/dataset/knowns.py`（Known-1000，ROME 系单点评测用）；`easyeditor/dataset/tfidf_stats.py`（TF-IDF 缓存，不走 fit 直接灌 idf.npy）。

**多模态四件＋处理器族（层 10）**：`easyeditor/dataset/ComprehendEdit.py` `ComprehendEditDataset`（359 行，VQA 类评测）；`easyeditor/dataset/coco_caption.py` `CaptionDataset`（四分支 vis_processor/tokenizer 分派）；`easyeditor/dataset/vqa.py` `VQADataset`（按模型族分派处理器：blip2/minigpt4 用 BlipImageEvalProcessor、llava-onevision 用 LLaVAOneVisionProcessor、qwen-vl 用 Qwen2VLProcessor）；`easyeditor/dataset/adsedit.py`（**带一个必炸 import**：`easyeditor/dataset/adsedit.py:13` 引入不存在的 `llava_ov_processors`，磁盘文件名是 `llavaov_processors.py`——下划线位置不同，import 即断）。处理器族：`easyeditor/dataset/processor/base_dataset.py` `BaseDataset`（JSON 标注加载与图像根目录持有）＋`ConcatDataset`；`easyeditor/dataset/processor/base_processor.py` `BaseProcessor`（恒等 transform 基类）；`easyeditor/dataset/processor/blip_processors.py`（BLIP 系三档图像流水线：Train 384/BLIP2-Train 364/Eval 384）；`easyeditor/dataset/processor/qwen2vl_processors.py`（包装 vision_infos 委托 qwen_vl_utils）；`easyeditor/dataset/processor/llavaov_processors.py`（按 file_type 分派 video/image/multi-image 三路，video 用 PyAV 抽 8 帧）；`easyeditor/dataset/processor/randaugment.py`（398 行 RandAugment，15 个增广函数两张注册表）。

## 3. 外部连接

数据集类的注册表在 `easyeditor/util/alg_dict.py:89`（DS_DICT：cf/zsre）与 `:94`（MULTIMODAL_DS_DICT：caption/vqa）、`:99`（PER_DS_DICT）、`:102`（Safety_DS_DICT）——`easyeditor/editors/editor.py:317` 的 edit_dataset 按字符串取类。遗忘线（unke/unke_ARE）的 batch_data 直接来自 AKEW 的 unke 型（`easyeditor/models/unke/unke_main.py:63` 签名里的 batch_data/ex_data）。`attr_snippets` 与 `tfidf_stats` 是 counterfact 的下游（评测展开用）。processor 族被 vqa/coco_caption/ComprehendEdit/adsedit 四数据集消费，而视觉处理器的产物形态又约束了 `easyeditor/trainer/blip2_models/` 的输入接口。`easyeditor/evaluate/evaluate_cknowedit.py:81` 的 check_format 三重校验对应 CKnowEdit 的 sample_format 字段。

## 4. 数据流

文本流：json 文件 → `__init__` 逐条剥出 prompt/subject/target_new/ground_truth/rephrase_prompt/locality → `__getitem__` 返回单条 dict → `collate_fn` 组批成四组张量（edit_inner/edit_rephrase/loc/cond）→ `easyeditor/editors/utils.py:159` `_prepare_requests` 转成 request 协议 → apply_algo。GPT 族模型改走 `collate_gpt_fn`（右 padding 对齐差异）。多模态流：JSON 标注＋图像根目录 → BaseDataset 加载 → 按模型族选 processor 做视觉预处理（qwen-vl 收 vision_infos、llava 收 video/image 三路）→ collate 带 image 键 → `MultimodalEditor.edit_dataset`（`easyeditor/editors/multimodal_editor.py:506`）。AKEW 流特例：unke 型产物是 question/answer 键，直供 `execute_ft_uns`（`easyeditor/models/ft_uns/ft_uns_main.py:57`-`easyeditor/models/ft_uns/ft_uns_main.py:59`）。

## 5. 设计决策

①**collate 双轨制**：每个数据集类都长两套 collate（fn/gpt_fn）——GPT 系 tokenizer 左右 padding 语义差异被推给数据层解决，而不是模型适配层。②**门面选择性失明**：`easyeditor/dataset/__init__.py:1`-`easyeditor/dataset/__init__.py:16` 只注册 16 个，attr_snippets/knowns/tfidf_stats/adsedit/HalluEditBench 不进——前三者是辅助件情有可原，adsedit/HalluEditBench 是真数据集却要全路径 import，与 alg_dict 的注册表形成双轨。③**键错位一族**：MQuAKE 的 collate 读 cond/locality_prompt/locality_ground_truth（`easyeditor/dataset/MQuAKE.py:104`-`easyeditor/dataset/MQuAKE.py:107`）但 `__init__` 只写 target_new/rephrase_prompt（`easyeditor/dataset/MQuAKE.py:81`-`easyeditor/dataset/MQuAKE.py:82`）——AKEW_both/LEME/wikibigedit 同病，说明这些基准是「评测脚本改的」而非「走通编辑器的」。④**处理器按模型分派而非按数据集**：同一 VQADataset 按模型族换 processor（`easyeditor/dataset/vqa.py`）——数据与模型解耦，但 processor 目录名与数据集目录平级（processor/ 在 dataset/ 之下），层级语义略乱。⑤**BAD import 留在主干**：adsedit.py:13 的文件名错位 import 说明该模块从未被 import 过一次（否则全仓测试都过不了）。

## 6. 新人提示

- 用新基准前先对「`__init__` 写的键 vs collate 读的键」：跑一条 `ds[0]` 与 `ds.collate_fn([ds[0]])`，KeyError 就说明踩中键错位族（MQuAKE/AKEW/LEME/wikibigedit 高危）。
- adsedit 在修好 `easyeditor/dataset/adsedit.py:13`（改成 llavaov_processors）之前**import 不了**——别把它加进任何批量 import。
- DS_DICT 只有 cf/zsre 两键（`easyeditor/util/alg_dict.py:89`）：想跑 knowedit 得走 `easyeditor/evaluate/evaluate.py` 的评测入口而不是 DS_DICT。
- 中文评测走 CknowEdit＋`easyeditor/evaluate/evaluate_cknowedit.py`（竞赛判分器，`easyeditor/evaluate/evaluate_cknowedit.py:163` 起的两参 `__main__`），sample_format 字段序错了直接 0 分。
- 遗忘实验的数据：AKEW dataset_type='unke'（`easyeditor/dataset/AKEW_both.py:52`），与 sanitization 的 K_F/K_R 配对是两条不同的遗忘数据线，别混用。
- 加 sep_token 的 multitask（`easyeditor/dataset/multitask.py`）会 resize 词嵌入——加载后模型与 tokenizer 绑定，save/load 时要成对处理。
- processor 选错的症状是视觉输入形状对不上模型：qwen-vl 系必须走 `easyeditor/dataset/processor/qwen2vl_processors.py`（vision_infos 包装），直接喂 PIL 图像会在模型深处崩。
