# 04 · tts_text_processing 副本：文本规范化与上游差异

## 角色定位

根级 `tts_text_processing/`（12 件）是 RAD-MMM 自带的文本前端副本：把原始文本变成模型可吃的符号 id 序列（清洗→G2P→符号表映射）。上游血统是 NVIDIA radtts/NeMo 系的 tts_text_processing（radtts 仓内 text_processing/ → 后并入 NeMo sandbox 生态），keithito tacotron 是更早的祖源。本仓副本的核心使命是**多语种化**：上游是英语单语前端，这里要吃英语/德语/法语/西语/印地语/葡语/泰卢固语七语料——差异全部围绕这一点展开。

## 内部结构

分四组。**符号表中枢 `symbols.py:188` `get_symbols`**：上游只有 `english_basic symbols.py:193`、`english_basic_lowercase :200`、`english_expanded :207`、`radtts :215` 四个 symbol_set；本仓副本新增三个——`radmmm :224`、`radmmm_phonemizer_exhaustive :276`、`radmmm_phonemizer_marker_segregated :342`，后两个以 Wiki IPA 表为底（README.md:115 致谢），带声调标记与 marker 分隔符，exhaustive 是"穷举 IPA 全集"，marker_segregated 是"用 marker 把音素与词界分隔开"的精简版——**实际训练用的是第三个**（`configs/RADMMM_opensource_data_config_phonemizerless.yaml:120` 锁定），n_text_tokens=426（模型侧 `configs/RADMMM_model_config.yaml` 消费）。**管线中枢 `text_processing.py:71` `TextProcessing`**：构造器接 symbol_set/cleaner_name/g2p_type（`:78` 默认 'phonemizer'）/phonemizer_cfg（`:79`）；`:88` 与 `:101-106` 两条 g2p 路径——phonemizer 路线为每种语言构造 `Grapheme2PhonemeDictionary`（`:106`，ipa-dict 词典文件），Espeak 后端映射表在 `text_processing.py:41` `_phonemizer_language_map`（en_US/de_DE/... → Espeak language tag）；dictionary 路线查 CMU。**清洗组 `cleaners.py:98` `Cleaner`**：11 个原子清洗函数按 cleaner_names 组装序列/词两级管线，`radtts_cleaners` 预设额外做货币/日期/字母数字规范化，花括号 ARPAbet 段直通。**英文特化组**（照搬 keithito，多语下仅英语路径吃到）：`abbreviations.py` 19 条缩写正则、`numerical.py`（inflect 引擎 12 函数）、`acronyms.py` 缩略词、`datestime.py` 时间、`letters_and_numbers.py` 字母数字混合。**数据件**：`cmudict-0.7b`（134111 行）+ `heteronyms`（413 行）随仓分发，`cmudict.py` 提供 valid_symbols（70 ARPAbet）与 CMUDict 类，`grapheme_dictionary.py` 同时解析 CMU 风格与 ipa-dict 风格两种行格式。

## 外部连接

上游 radtts 的 text_processing 与本副本接口同构（TextProcessing 类签名一致），radtts 模型代码可无缝换用——这正是 RAD-MMM 能直接复用 RAD-TTS 训练框架的原因之一。下游消费方：`data.py` 的 Data（训练 filelist 文本列）与 TextOnlyData（推理 transcript）、`tts_lightning_modules.py:53` TTSModel（经 `tts_main.py:50-62` link_arguments 注入 symbol_set/cleaner_names/phonemizer_cfg）。与 GPL phonemizer 的边界：README.md:112 明示 bootphon/phonemizer "without modifications, is separately used"——Espeak 封装包不随仓分发（MIT 仓不能嵌 GPL），仓内只留接口与词典替代路线。

## 数据流

训练侧（filelist 已 phonemized 时）：五列 filelist 的 IPA 文本列 → Cleaner（radtts_cleaners，IPA 段直通）→ symbol_set 映射 → id 序列。训练侧（phonemizerless 时）：原文本 → Cleaner → TextProcessing 按语言查 `assets/*_word_ipa_map.txt` 词典（`configs/RADMMM_opensource_data_config_phonemizerless.yaml:129-147` 提供 10 语言词典路径）转 IPA → 映射。推理侧：transcript JSON 的 script 字段 → 同管线。两条路线在 `text_processing.py:88` 与 `:101-106` 分叉。

## 设计决策

①**marker_segregated 而非 exhaustive**：穷举 IPA 符号表会让 embedding 稀疏、n_text_tokens 膨胀，marker 分隔方案用少量分隔符号标注音素边界/词界，让同一 IPA 子集覆盖多语——多语 TTS 的符号表经济学；②**词典路线与 Espeak 路线并存**：Espeak 质量更好但 GPL+需装系统包，ipa-dict 词典可自由分发（Google Drive 下载、放 assets/），换来可复现性——"phonemizerless" 配置名即此意，但它其实是"换 phonemizer"而非"无 phonemizer"（`configs/...yaml:128` g2p_type 仍写 'phonemizer'，命名有误导）；③**keithito 英文件全保留**：英语语料（LJSpeech）仍走完整英文规范化链，多语语料跳过英文特化组——清洗组按语言分流而非删除英文路径。

## 新人提示

读懂 `symbols.py:342` 的 marker_segregated 表是理解模型输入的第一步，对照 `configs/RADMMM_model_config.yaml` 的 n_text_tokens 数它。加新语种三件事：symbols 表确认覆盖（缺符号会静默映射到 placeholder——查 get_symbols 的 placeholder 机制）、ipa-dict 加词典、phonemizer_cfg 加条目。跑 phonemizerless 推理前确认 assets/ 词典已下载（README.md:44），否则 `text_processing.py:106` 构造词典时直接 FileNotFoundError。别改 cmudict-0.7b——它是数据不是代码。
