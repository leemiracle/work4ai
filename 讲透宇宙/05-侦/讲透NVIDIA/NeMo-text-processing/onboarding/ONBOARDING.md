# NVIDIA/NeMo-text-processing 新人导览（ONBOARDING.md）

> 图谱基线：3264 节点 / 6767 边 / 15 层 / 15 步 tour @ ddadfb2a。全部行号锚经源码核实（2026-11-13）。

## 1. 这个仓库是什么，解决什么问题

NeMo-text-processing 是 NeMo 家族的**文本正则化独立包**：用 WFST（weighted finite-state transducer）把文字在"书面形式"与"口语朗读形式"之间双向转换。两个方向各对应一类生产消费端——**TN**（text normalization，text_normalization/，书面→口语）服务 TTS 前处理，**ITN**（inverse text normalization，inverse_text_normalization/，口语→书面）服务 ASR 后处理；package_info.py:33 的自述 "NeMo text processing for ASR and TTS" 与 :35 关键词清单钉死了这个定位。**甄别钉版：这不是 LLM 训练框架，与 NeMo 主仓（Megatron/LLM 线）无代码依赖，全仓唯一硬基石是 pynini==2.1.6.post1（requirements/requirements.txt）**——也因此 pip 安装仅支持 Linux x86_64（README.md:55：其他平台要从源码编译 OpenFst）。版本 1.1.x（package_info.py:16-17 MAJOR=1/MINOR=1），最近发布 r1.1.0 2024-08-20（CHANGELOG.md 首条）。

形态速览：Python 包 1456 个 .py（大半是各语言词典目录的 __init__.py 标记）+ 845 个 TSV 词典；核心引擎在 nemo_text_processing/ 两个方向目录，周边有 fst_alignment（对齐）、g2p（字素-音素数据）、hybrid（WFST+LM 重打分）与 tools/text_processing_deployment（C++ 部署导出）。

## 2. 总体架构：15 层串读

图谱 15 层呈"沙漏"结构：中间是 en 黄金参考，两侧按方向×语系对称展开。

- **L01 治理与构建基座**（23 文件）：setup.py、Jenkinsfile、requirements/、.pre-commit-config.yaml。
- **L02 TN 主引擎**（9 文件）：normalize.py 主入口 + 三个共用内核（token_parser/data_loader_utils/preprocessing_utils）+ 音频辅助线（normalize_with_audio/utils_audio_based）+ run_evaluate.py。
- **L03 ITN 主引擎**（4 文件）：inverse_normalize.py + run_evaluate.py——ITN 侧没有独立内核模块，全靠 en 语言目录支撑。
- **L04 英文 TN 黄金参考**（102 文件）：taggers 21 件（cardinal/date/measure/…）、verbalizers 18 件、data/ 词典、graph_utils.py 266 行——**全仓范式的定义处**。
- **L05/L06 TN tagger 装配群**（亚洲 96/欧洲及其他 161）：zh 最大（taggers 目录 14 项）、ja 次之；es 带阴阳性 morphParams、de money 组合词。
- **L07/L08 TN verbalizer 群**（80/120）：verbalize/verbalize_final 两段范式，亚洲群重标点与量词，欧洲群重形态变形。
- **L09/L10 TN TSV 词典群**（248/395）：裸词对表，语义全在 loader。
- **L11 ITN 英文与混合语**（84）：en 是 ITN 黄金参考；es_en/hi_en 是西英/印英 code-switch 变体（es_en/taggers/ 只有一个 tokenize_and_classify.py 单件装配）。
- **L12/L13 ITN tagger/verbalizer 群**（224/179）与 **L14 ITN 词典群**（333）。
- **L15 周边算法工具与部署**（25）：hybrid/wfst_lm_rescoring、fst_alignment/alignment.py、utils/logging.py、tools/text_processing_deployment/{pynini_export.py,Dockerfile,export_grammars.sh}。

记忆主线：**入口（L02/L03）→ en 黄金三级范式（L04/L11）→ 语言三件套复制（tagger+verbalizer+词典 × TN/ITN 两方向）→ 周边工具 → C++ 导出部署（L15）**。

## 3. 核心子系统深潜

### 3.1 三级范式：tokenize_and_classify → tagger → verbalizer

全仓每个语言都复制同一骨架：①**ClassifyFst/TokenizeAndClassifyFst** 把整句装配进一张大 WFST（en TN 侧 nemo_text_processing/text_normalization/en/taggers/tokenize_and_classify.py:66 起 __init__，:85 支持从 FAR 缓存加载，:238 graph.optimize() 收口）；②**taggers/** 按语义类（semiotic class）各建子图——cardinal/date/money/telephone/electronic/whitelist…；③**verbalizers/** 把分类结果还原成朗读串（tn 侧 en/verbalizers/verbalize.py:31 class VerbalizeFst(GraphFst)，verbalize_final 做终段后处理）。图基类在 en/graph_utils.py：GraphFst（nemo_text_processing/text_normalization/en/graph_utils.py:271，add_tokens :306/delete_tokens :318 给 token 打/剥 `tokens { ... }` 包装）、FAR 导出入口 generator_main :174、convert_space :213。**口径提醒：类名是 VerbalizeFst/VerbalizeFinalFst（非 VerbalizerFst），TN/ITN 两侧同名**——搜类名时别想当然。

### 3.2 graph_utils 的三种姿态（图谱甄别修正）

en/graph_utils.py 是基类真源，但**其余语言并非简单再导出**，实测三种姿态：①**部分符号 import**——es 只取 NEMO_SIGMA/NEMO_SPACE（tn 侧 es/graph_utils.py:18，:19 引入 LOCALIZATION），sv 只取 delete_space/insert_space（tn 侧 sv/graph_utils.py:19），二者再叠加本地机制（es 的 LOCALIZATION 美洲/欧洲数字分隔符分叉 :30-36；sv 的北欧字母大小写表）；②**完全独立复制**——tn 侧 zh/graph_utils.py 自带 GraphFst :73/generator_main :58/convert_space :142，:27 注释自陈原因 "graph_utils is here since importing from en folders will cause import errors"（原文还把 graph 拼成 **ghaph**）；③**自带全套**——ar/ja/ko/pt/rw/vi/hi 各有 100-260 行独立实现。图谱 tour 所称"11/12 为再导出"与源码不符，已修正。

### 3.3 ITN 镜像与入口

ITN en 侧 ClassifyFst 定义在 itn/en/taggers/tokenize_and_classify.py:43（nemo_text_processing/inverse_text_normalization/ 下同），verbalizers/verbalize.py:29 VerbalizeFst + verbalize_final.py:24 VerbalizeFinalFst。入口 inverse_normalize.py 的 __init__（:44-52）参数面比 TN 丰富：input_case（lower_cased/cased）、lang、whitelist 外部替换表、cache_dir/overwrite_cache（FAR 缓存）、max_number_of_permutations_per_split=729（排列组合上限）；lang 分派是 :55 起的长 if/elif 链（en→es→pt→ru→de→fr→sv→vi→ar→es_en→zh→mr…），新增语言即改此链。

### 3.4 音频辅助规范化线（TN 独有）

normalize_with_audio.py + utils_audio_based.py 提供按音频时长自适应的规范化变体——ITN 侧无对应物。utils_audio_based.py（nemo_text_processing/text_normalization/utils_audio_based.py）的核心是对齐三件套：_get_alignment :26、adjust_boundaries :63、get_alignment :258，把 raw（原始书面）、norm（金标口语）、pred_text（**ASR 模型对该音频的转写**，normalize_with_audio.py:385 参数自述）三方对齐后调整边界；不带音频也能调试（normalize_with_audio.py:51-52 示例 `--text "RAW TEXT"`）。这条线是本仓与 ASR 产品链的真正接缝。

### 3.5 周边四件套

hybrid/wfst_lm_rescoring.py（WFST n-best + BERT MLM 重打分：--lang 目前仅 en :33、--n_tagged 100 :34、--model_name 默认 bert-base-uncased :38）；fst_alignment/alignment.py（FST 对齐工具：get_word_segments :106、create_symbol_table :128、get_string_alignment :140）；g2p/ **只有 data/ 与 __init__.py——数据型薄线，无算法代码**；utils/logging.py 全局 logger。

## 4. 关键数据流：一句文字的 TN 之旅

①入口 normalize.py 的 normalize()（nemo_text_processing/text_normalization/normalize.py:342）按 lang 分派（:120 起同款 if/elif 链）；递归上限提高到 3000（:47 sys.setrecursionlimit，注释明言处理长输入）。②文本先经 data_loader_utils 的 pre_process 清洗与 preprocessing_utils.additional_split 切分，TokenParser（token_parser.py:23，PRESERVE_ORDER_KEY :19，parse :44）解析 token 序列的 JSON 表示（`tokens { cardinal { integer: "2" } }` 风格）。③tagger 大图分类、verbalizer 还原（3.1 节），top_rewrite 从 pynini 取最优路径。④评测：run_evaluate.py 调 data_loader_utils.evaluate（:124-147）——**口径甄别：内置评测是 clean_generic 清洗后的句子级精确匹配准确率（acc/nums），不是编辑距离 WER**；requirements 里的 editdistance 供别处用。外部论文引用本仓常报 WER/CER，那是外部 harness 的口径，与仓内 evaluate 不可直接对表。⑤缓存：首次构建图很慢（分钟级），cache_dir 存 FAR 后秒级加载（tokenize_and_classify.py:85）。

## 5. 构建与运行

- **安装**：pip install nemo_text_processing（Linux x86_64）；setup.py:78 install_requires 读 requirements/requirements.txt（pynini==2.1.6.post1、editdistance、inflect、sacremoses>=0.0.43、joblib、pandas）。
- **最快上手**：`python nemo_text_processing/text_normalization/normalize.py --text="..."`（normalize.py:53-60 文件头用法示例）；批量走 --input_file/--output_file JSON manifest。
- **CI**：Jenkinsfile 分层跑——:52 "L0: Create EN TN/ITN Grammars" 先建图，:64-69 起 L0 测试组（utils/audio_based_utils/en TN grammars 等，CUDA_VISIBLE_DEVICES="" 纯 CPU）。
- **C++ 导出部署**：tools/text_processing_deployment/pynini_export.py 把 Python 侧 WFST 导出为 OpenFst FAR（export_grammars :63；--grammars 二选一 tn_grammars/itn_grammars :117；不支持的语言 :356 直接 KeyError）。Dockerfile（:19 FROM continuumio/miniconda3:25.3.1-1）在容器内 clone **anand-nv/sparrowhawk 的 nemo_tests 分支**（:38）——**非 google/sparrowhawk 上游**，是 NVIDIA fork——编译出 C++ 生产后端；export_grammars.sh 把两者串成"编译语法→装进 Sparrowhawk→返回容器内提示符"的最小闭环。

## 6. 测试体系

tests/nemo_text_processing/ 按 24 个语言/专题目录组织（ar…zh + audio_based_utils + es_en/hi_en 混合语），共 256 个 .py——绝大多数是 `test_<module>` 形式的**金标断言集**：每个 tagger/verbalizer 配几十到上百条 (input, expected) 对，是理解某语言某语义类行为的最快入口（也是金标数据的事实标准）。Jenkinsfile L0 阶段按目录分层执行（:64-69）；conftest.py 提供公共 fixture。改任何 tagger 后，先跑对应语言目录的 pytest 再谈集成。

## 7. 勘误与发现（源码级实证）

1. **zh punctuation "死引用"推翻（explain 02 篇修正本条早期版本）**：zh/taggers/punctuation.py:49 的 `get_abs_path("data/whitelist/symbol.tsv")` 曾被当作死引用（zh/data/whitelist/ 不存在），实为**跨语言隐性依赖**——:24 从 **en.utils** 导入 get_abs_path，相对路径锚定到 en/data/whitelist/symbol.tsv（真实存在）；真正的问题是中文标点表在用英文符号白名单排雷，且同文件混用 zh/en 两套 utils 锚定。
2. **孤儿词典三处**：zh/data/math/{score,symbol}.tsv 与 itn es/data/money/ 的 4 个 currency_*_ext 扩展表（11 件 money 表中 _ext 4 件）——全仓 .py **零 loader 引用**，纯死资产。
3. **fr eras.tsv 分隔符混用**：fr/data/dates/eras.tsv 第 1 行是 tab 分隔（"20s↹twenties"），第 2 行起变成单空格（"30s thirties"）——键值同列瑕疵，按 tab 解析会漏行。
4. **digit.tsv basename 大碰撞**：同名 digit.tsv 全仓 **43 处**（当前源码实测；图谱 tour 记 47 为分析期口径），TN/ITN × 各语言 data/numbers/ 下同名密集分布——追溯词典必须带完整路径，basename 唯一性假设不成立。
5. **hi ordinals 阴阳性系列**：itn hi/data/ordinals/ 下 digit/digit_fem、hundred_digit/hundred_digit_fem、suffix/suffix_fem 加 morph_features 共 8 件——形态变体不是代码分支而是词典分表。
6. **zh/graph_utils 独立复制带拼写错误**："ghaph_utils"（:27 注释）——独立复制的动机（跨目录 import 报错）与粗心并存。
7. **ko whitelist 双份同名**：tn 与 itn 两侧各有一份 ko/data/whitelist.tsv，内容口径不同，引用时看清方向前缀。
8. **评测口径**：仓内 evaluate 是精确匹配准确率非 WER（见第 4 节）；对外引用 WER 数字须注明 harness 来源。
9. **g2p 目录是数据薄线**：无算法代码，别按"功能模块"预期它。
10. **Sparrowhawk 是 NVIDIA fork**：Dockerfile:38 clone anand-nv/sparrowhawk@nemo_tests，非 google 上游——排查 C++ 侧行为要对 fork 仓库。

## 8. 新人上手路径

1. 装好后先跑一句：`python normalize.py --text="2 apples"` 与 `python inverse_normalize.py --text="two apples"`，对照输出建立 TN/ITN 方向直觉。
2. 读黄金三级范式四文件（均在 nemo_text_processing/text_normalization/ 下）：en/graph_utils.py（:271 GraphFst）→ en/taggers/tokenize_and_classify.py:66 → en/taggers/cardinal.py → en/verbalizers/verbalize.py:31——其余 30+ 语言是这套骨架的方言化复制。
3. 看 ITN 差异：inverse_normalize.py:44-52 参数面 → itn/en/taggers/tokenize_and_classify.py:43 ClassifyFst。
4. 用金标测试当文档：tests/nemo_text_processing/en/test_cardinal.py 之类的断言集比任何 wiki 都准。
5. 改词典/加词表：找到对应语言 data/ 子目录 + loader（string_file/get_abs_path 调用点），跑该语言测试目录；注意 7.4 的 basename 碰撞。
6. 部署线最后走：tools/text_processing_deployment/pynini_export.py 导出 FAR → Dockerfile 起 Sparrowhawk 容器验证。

先读清单：nemo_text_processing/text_normalization/normalize.py、en/graph_utils.py、en/taggers/tokenize_and_classify.py、en/verbalizers/verbalize.py、inverse_text_normalization/inverse_normalize.py、tools/text_processing_deployment/pynini_export.py。两个高频陷阱：所有语言的 graph_utils 都叫同名但内容三态（3.2 节），找"真身"先看 en；评测数字引用先对口径（精确匹配 vs WER）。
