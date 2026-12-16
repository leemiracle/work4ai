# NVIDIA/NeMo-text-processing 讲透总索引

> NeMo-text-processing：NVIDIA 开源 WFST 文本正则化库（pynini 实现，Google Kestrel 血统）——TN（书面→口语，TTS 前端）与 ITN（口语→书面，ASR 后处理）双向、20+ 语言，可导出 OpenFst FAR 走 C++ Sparrowhawk 生产后端。**非 LLM 训练框架**，唯一硬基石 pynini==2.1.6.post1。
> 本地仓：/usr-data/data2/repos/agent-repos/NVIDIA/NeMo-text-processing @ ddadfb2a（2026-11 快照，v1.1.x）。

## 全链状态

| 步 | 状态 | 产物 |
|---|---|---|
| deepwiki | ✅ 25 结构页真一百分（目录 29 文件含索引/终判） | deepwiki/（INDEX+_coverage-check） |
| understand 图谱 | ✅ 3264n/6767e/15 层/15 步 tour · validator 0 issues/0 warnings · analyzedFiles 2083 @ ddadfb2a（2026-11-13） | 仓内 .understand-anything/knowledge-graph.json |
| onboarding | ✅ 8 节 8470 字 65 锚 | onboarding/ONBOARDING.md |
| explain | ✅ 12 篇 50901 字符 611 锚（组 1：01-06 总体/多语言/装配/verbalizer/量词/数据管线；组 2：07-12 部署/音频/g2p/测试评估/词典工作流/包工程） | explain/ |
| 勘误清单 | ✅ 18 条（下节，双组 explain+onboarding 甄别合并去重） | 本文件 |

## 源码级实证勘误（DeepWiki/图谱快照不含；2026-11-13 两组 explain 甄别合并）

1. **zh punctuation "死引用"推翻**：图谱 tour 标注的 zh/taggers/punctuation.py:49 死引用实为**跨语言隐性依赖**——:24 从 en.utils 导入 get_abs_path，"data/whitelist/symbol.tsv" 锚定到 en/（文件真实存在）；真正的问题是中文标点表用英文符号白名单排雷，同文件混用两套 utils 锚定
2. **评测口径钉版**：仓内 evaluate 是 clean_generic 后句子级精确匹配（data_loader_utils.py:124-147），**不是 WER/CER**；editdistance 全仓唯一用途是音频线 CER（normalize_with_audio.py:21/:404）——外部报 WER 属外部 harness 口径，不可与仓内数字对表
3. **Sparrowhawk 是 anand-nv fork@nemo_tests 非 google 上游**（tools/text_processing_deployment/Dockerfile:38）；Dockerfile 全套时代锁定（Debian stretch 存档源/thrax 1.3.4/protobuf 2.5.0）
4. **Jenkins flag 前缀匹配侥幸**：Jenkinsfile:538/:550 用 `--output=` 调 pynini_export.py，argparse 实际定义 `--output_dir`（:86）——靠无歧义前缀缩写才没炸，改参数名会断 CI
5. **graph_utils 三形态**（修正图谱 tour 的"11/12 为再导出"）：es/sv/hu 仅部分符号 import（es:18-19、sv:19）、zh 完全独立复制（zh/graph_utils.py:27 注释自陈且拼错 "ghaph"）、ar/ja/ko/pt/rw/vi/hi 自带全套 100-260 行
6. **孤儿词典三群**（全仓 .py 零 loader）：zh/data/math/{score,symbol}.tsv、itn es/data/money 的 4× currency_*_ext、en/data/whitelist/ 的 asr.tsv/asr_with_pc.tsv/lj_speech.tsv——"预置表等未来"在本仓的结局几乎都是孤儿
7. **whitelist docstring 漂移**：en/taggers/whitelist.py:45 自称加载 "data/whitelist.tsv"，实际 :70 装 data/whitelist/tts.tsv
8. **词典格式债与 basename 碰撞**：fr eras.tsv :1 tab/:2 起空格分隔混用；digit.tsv 同名全仓 43 处（当前源码实测；图谱 tour 记 47 为分析期口径）——追溯词典必带完整路径
9. **g2p 数据双关闸**：47.98 万行/12MB 四典（it/fr/es×2）零代码零仓内消费者，且 .txt 不在 package_data（setup.py:245 只列 tsv/far/fst）+ MANIFEST.in 未含——**pip 包不分发**；顺带 MANIFEST include 的 NEWS 文件不存在（悬空引用）
10. **类名口径**：VerbalizeFst/VerbalizeFinalFst（非 VerbalizerFst），TN/ITN 两侧同名——按直觉搜类名会扑空
11. **形态变体走词典分表不走代码**：itn hi ordinals 阴阳性八分表（digit_fem/hundred_digit_fem/suffix_fem/morph_features）；he 性别双轨词典内联代码（itn he/utils.py:20-44 两张 dict）而非 TSV——同一问题的两种工程形态
12. **隐性跨语言复用**：es tokenize_and_classify.py:27 直接复用 en 的 PunctuationFst；es 另有运行时本地化开关 LOCALIZATION（es/__init__.py:15 默认 "eu" 可切 "am"）
13. **InverseNormalizer 继承反直觉**：直接继承 Normalizer（inverse_normalize.py:26）但 __init__ 整段重写不调 super（:43-158，TN 的 post_processor/lm/audio 三装配会互相污染）；ITN verbalizer 不吃缓存（:155，图小秒级重建）而 TN 侧传 cache_dir
14. **部署语言白名单**：ru/es_en/hi_en/mr 四语只允许 ITN 导出 Sparrowhawk，TN 直接 ValueError（pynini_export.py:143-144）
15. **sh_test.sh 硬编码 --MODE="export"**（:56）——交互模式必须走 export_grammars.sh 的 test/interactive 分叉（:102-105）
16. **extras 空转**：setup.py extras_require 仅 'test' 一档，[all]==[test]（:80-86；:89-93 注释残骸显示曾有更多分档）
17. **TN/ITN 线不对称**：音频辅助正则化只有 TN 侧且仅 en/de/es/sv 四语言金标（默认不入测试跑集，--run_audio_based 开关）；g2p 只有 4 个 locale——与 20+ 语言主矩阵形成三代覆盖差
18. **Kestrel 血统实证**：en/graph_utils.py:2 保留 "Copyright 2015 and onwards Google, Inc."——本仓是 Google Kestrel TN 系的 pynini 复刻，权重裁决表（1.09/1.1/1.11/1.12）与 serial 最高权重等设计皆承 Kestrel 传统

## 仓库速览（口径：onboarding+12 篇 explain）

- **形态**：Python 包 1456 .py（大半为词典目录 __init__ 标记）+ 845 TSV 词典 + g2p 12MB txt 四典；核心 = text_normalization/（21 语言）+ inverse_text_normalization/（19 语言）双方向目录，每语言复制 tokenize_and_classify→taggers→verbalizers 三级范式；周边 fst_alignment/g2p/hybrid + tools/text_processing_deployment（Sparrowhawk 导出）
- **核心链路**：Normalizer/InverseNormalizer 双入口（全仓唯二用户面 API）→ lang if/elif 惰性分派 → ClassifyFst 装配大图 → VerbalizeFst/VerbalizeFinalFst 还原 → FAR 缓存；评测走 run_evaluate 双子（精确匹配口径）
- **测试**：tests/ 256 py × 24 语言目录，金标外置 test_cases_*.txt 按方向双目录；CI=Jenkinsfile 77 stage（L0 语言矩阵建图+测试、L2 导出+Sparrowhawk 容器复验+alignment）
