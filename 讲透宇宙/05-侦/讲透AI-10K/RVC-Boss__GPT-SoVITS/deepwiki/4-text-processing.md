<!-- source: DeepWiki mcp.deepwiki.com · repo RVC-Boss/GPT-SoVITS · page 4 Text Processing · fetched 2026-11-19 -->

# Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [GPT_SoVITS/AR/models/t2s_model.py](GPT_SoVITS/AR/models/t2s_model.py)
- [GPT_SoVITS/AR/models/utils.py](GPT_SoVITS/AR/models/utils.py)
- [GPT_SoVITS/TTS_infer_pack/TTS.py](GPT_SoVITS/TTS_infer_pack/TTS.py)
- [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py](GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py)
- [GPT_SoVITS/configs/tts_infer.yaml](GPT_SoVITS/configs/tts_infer.yaml)
- [GPT_SoVITS/text/chinese.py](GPT_SoVITS/text/chinese.py)
- [GPT_SoVITS/text/chinese2.py](GPT_SoVITS/text/chinese2.py)
- [GPT_SoVITS/text/zh_normalization/num.py](GPT_SoVITS/text/zh_normalization/num.py)
- [GPT_SoVITS/text/zh_normalization/text_normlization.py](GPT_SoVITS/text/zh_normalization/text_normlization.py)
- [api_v2.py](api_v2.py)

</details>



## Overview

The Text Processing system converts raw text input into phoneme sequences, BERT features, and normalized text suitable for TTS generation. This system handles multi-language text with language-specific processing pipelines, text normalization, grapheme-to-phoneme (G2P) conversion, and linguistic feature extraction.

**Scope**: This page covers the general text processing architecture and normalization subsystems. For detailed language-specific implementations, see:
- Language detection and segmentation: [Language Detection and Segmentation](#4.1)
- Chinese text processing: [Chinese Text Processing](#4.2)
- Other language support: [Other Language Support](#4.3)

## Text Processing Pipeline

The text processing pipeline transforms raw text through multiple stages to produce model-ready features:

```mermaid
graph TB
    RawText["Raw Text Input"]
    TextPreprocessor["TextPreprocessor<br/>(TextPreprocessor.py)"]
    
    subgraph "Stage 1: Text Segmentation"
        ConsecutivePunct["replace_consecutive_punctuation()"]
        PreSeg["pre_seg_text()"]
        MethodSelect["text_split_method<br/>(cut0-cut5)"]
        Filter["filter_text()"]
        MergeShort["merge_short_text_in_array()"]
    end
    
    subgraph "Stage 2: Language Processing"
        LangDetect["LangSegmenter.getTexts()"]
        SegLoop["For each text segment"]
    end
    
    subgraph "Stage 3: Text Cleaning & G2P"
        CleanText["clean_text_inf()"]
        Normalize["Text Normalization<br/>(TextNormalizer)"]
        G2P["G2P Conversion<br/>(language-specific)"]
        Phonemes["Phoneme IDs<br/>word2ph mapping"]
    end
    
    subgraph "Stage 4: Feature Extraction"
        BERTCheck{Language<br/>== 'zh'?}
        BERTExtract["get_bert_feature()"]
        ZeroFeatures["Zero Tensor<br/>(1024, len(phones))"]
    end
    
    Output["Output:<br/>phones, bert_features, norm_text"]
    
    RawText --> TextPreprocessor
    TextPreprocessor --> ConsecutivePunct
    ConsecutivePunct --> PreSeg
    PreSeg --> MethodSelect
    MethodSelect --> Filter
    Filter --> MergeShort
    
    MergeShort --> LangDetect
    LangDetect --> SegLoop
    
    SegLoop --> CleanText
    CleanText --> Normalize
    Normalize --> G2P
    G2P --> Phonemes
    
    Phonemes --> BERTCheck
    BERTCheck -->|Yes| BERTExtract
    BERTCheck -->|No| ZeroFeatures
    BERTExtract --> Output
    ZeroFeatures --> Output
```

**Sources**: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:52-239]()

## Core Components

### TextPreprocessor Class

The `TextPreprocessor` class [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:52-58]() orchestrates the entire text processing workflow. It requires a BERT model, tokenizer, and device for initialization.

**Key Methods**:

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `preprocess()` | Main entry point for batch text processing | [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:59-75]() |
| `pre_seg_text()` | Text segmentation and validation | [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:77-115]() |
| `get_phones_and_bert()` | Language-aware processing pipeline | [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:122-189]() |
| `clean_text_inf()` | Text normalization and G2P conversion | [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:206-210]() |
| `get_bert_feature()` | BERT embedding extraction | [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:191-204]() |

### Code Entity Relationships

```mermaid
graph TB
    TP["TextPreprocessor"]
    BERT["AutoModelForMaskedLM<br/>AutoTokenizer"]
    LS["LangSegmenter"]
    
    subgraph "Chinese Processing"
        ChineseG2P["chinese.g2p()<br/>chinese2.g2p()"]
        ToneSandhi["ToneSandhi"]
        TextNorm["TextNormalizer"]
        G2PW["G2PWPinyin"]
        Jieba["jieba_fast.posseg"]
    end
    
    subgraph "Normalization"
        NumNorm["num.py<br/>replace_number()<br/>replace_frac()<br/>replace_percentage()"]
        ChronoNorm["chronology.py<br/>replace_date()<br/>replace_time()"]
        PhoneNorm["phonecode.py<br/>replace_mobile()<br/>replace_phone()"]
    end
    
    CleanText["clean_text()<br/>(text.cleaner)"]
    Sequence["cleaned_text_to_sequence()"]
    
    TP --> LS
    TP --> BERT
    TP --> CleanText
    
    CleanText --> ChineseG2P
    ChineseG2P --> ToneSandhi
    ChineseG2P --> TextNorm
    ChineseG2P --> G2PW
    ChineseG2P --> Jieba
    
    TextNorm --> NumNorm
    TextNorm --> ChronoNorm
    TextNorm --> PhoneNorm
    
    CleanText --> Sequence
```

**Sources**: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:1-239](), [GPT_SoVITS/text/chinese.py:1-195](), [GPT_SoVITS/text/chinese2.py:1-340]()

### Text Segmentation Strategy

The system provides multiple text splitting methods to handle different input formats:

| Method | Description | Implementation |
|--------|-------------|----------------|
| `cut0` | No splitting | Returns text as-is |
| `cut1` | Split on 4 punctuation marks | Splits on `。，？！` |
| `cut2` | Split on 2 punctuation marks | Splits on `。？` |
| `cut3` | Split on Chinese sentence-end marks | Splits on `。！？` |
| `cut4` | Split on English sentence-end marks | Splits on `.!?` |
| `cut5` | Custom split method | Based on `\n` splits |

Merged short segments are combined if below a threshold [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:34-49]() to ensure efficient processing.

**Sources**: [GPT_SoVITS/TTS_infer_pack/text_segmentation_method.py]()

## Text Normalization System

### TextNormalizer Architecture

The `TextNormalizer` class [GPT_SoVITS/text/zh_normalization/text_normlization.py:61-176]() provides comprehensive Chinese text normalization through a rule-based pipeline:

```mermaid
graph LR
    Input["Raw Chinese Text"]
    
    subgraph "Character Conversion"
        Trad2Simp["Traditional → Simplified<br/>tranditional_to_simplified()"]
        FullToHalf["Fullwidth → Halfwidth<br/>F2H_ASCII_LETTERS<br/>F2H_DIGITS<br/>F2H_SPACE"]
    end
    
    subgraph "NSW Verbalization"
        DateProc["Date Processing<br/>RE_DATE, RE_DATE2<br/>replace_date()"]
        TimeProc["Time Processing<br/>RE_TIME, RE_TIME_RANGE<br/>replace_time()"]
        NumProc["Number Processing<br/>RE_NUMBER, RE_FRAC<br/>RE_PERCENTAGE"]
        PhoneProc["Phone Number<br/>RE_MOBILE_PHONE<br/>RE_TELEPHONE"]
        MathProc["Math Operations<br/>RE_ASMD, RE_POWER<br/>replace_asmd()"]
        MeasureProc["Measurements<br/>RE_TEMPERATURE<br/>replace_measure()"]
    end
    
    PostReplace["Post-processing<br/>_post_replace()"]
    Output["Normalized Text"]
    
    Input --> Trad2Simp
    Trad2Simp --> FullToHalf
    FullToHalf --> DateProc
    DateProc --> TimeProc
    TimeProc --> NumProc
    NumProc --> PhoneProc
    PhoneProc --> MathProc
    MathProc --> MeasureProc
    MeasureProc --> PostReplace
    PostReplace --> Output
```

**Sources**: [GPT_SoVITS/text/zh_normalization/text_normlization.py:61-176]()

### Number Normalization

The number normalization module [GPT_SoVITS/text/zh_normalization/num.py]() converts various numeric expressions to Chinese characters:

**Supported Number Formats**:

| Format | Regular Expression | Handler Function | Example |
|--------|-------------------|------------------|---------|
| Fractions | `RE_FRAC` | `replace_frac()` | `3/4` → `四分之三` |
| Percentages | `RE_PERCENTAGE` | `replace_percentage()` | `50%` → `百分之五十` |
| Negative numbers | `RE_INTEGER` | `replace_negative_num()` | `-10` → `负十` |
| Decimals | `RE_DECIMAL_NUM` | `replace_number()` | `3.14` → `三点一四` |
| Ranges | `RE_RANGE` | `replace_range()` | `10-20` → `十到二十` |
| Math operations | `RE_ASMD` | `replace_asmd()` | `3+5` → `3加5` |
| Version numbers | `RE_VERSION_NUM` | `replace_vrsion_num()` | `1.2.3` → `一点二点三` |

**Cardinal Number Conversion**:

The `verbalize_cardinal()` function [GPT_SoVITS/text/zh_normalization/num.py:293-306]() converts numeric strings to Chinese using place-value units:

```python
DIGITS = {str(i): tran for i, tran in enumerate("零一二三四五六七八九")}
UNITS = OrderedDict({1: "十", 2: "百", 3: "千", 4: "万", 8: "亿"})
```

Example: `1234` → `一千二百三十四`

**Sources**: [GPT_SoVITS/text/zh_normalization/num.py:1-340]()

### Quantifier Handling

Positive integers followed by quantifiers [GPT_SoVITS/text/zh_normalization/num.py:175-191]() receive special treatment:

- Pattern: `(\d+)([多余几\+])?` + quantifier
- `二` is converted to `两` before measure words
- Example: `2个` → `两个`, `3多天` → `三多天`

**Sources**: [GPT_SoVITS/text/zh_normalization/num.py:34-191]()

## Chinese G2P Conversion

### Two Implementation Variants

The system provides two Chinese G2P implementations with different pinyin prediction strategies:

| File | Pinyin Method | Features | Use Case |
|------|---------------|----------|----------|
| `chinese.py` | `pypinyin` | Basic pinyin, fast | Default, simpler texts |
| `chinese2.py` | `G2PWPinyin` (optional) | Context-aware polyphone disambiguation | Better accuracy, configurable via `is_g2pw` flag |

**Sources**: [GPT_SoVITS/text/chinese.py:1-195](), [GPT_SoVITS/text/chinese2.py:1-340]()

### G2P Pipeline

```mermaid
graph TB
    Input["Chinese Text"]
    Normalize["text_normalize()<br/>TextNormalizer"]
    Split["Split on punctuation<br/>pattern = punctuation regex"]
    
    subgraph "G2PW Path (chinese2.py)"
        G2PWRoute["is_g2pw == True"]
        FullSentence["g2pw.lazy_pinyin()<br/>Full sentence inference"]
        PolyDisambig["correct_pronunciation()<br/>Polyphone disambiguation"]
    end
    
    subgraph "PyPinyin Path (chinese.py/chinese2.py)"
        PyPinyinRoute["is_g2pw == False"]
        WordSegment["jieba_fast.posseg.lcut()<br/>Word segmentation"]
        GetPinyin["lazy_pinyin()<br/>INITIALS + FINALS_TONE3"]
    end
    
    ToneSandhi["ToneSandhi.modified_tone()<br/>Tone sandhi rules"]
    Erhua["_merge_erhua()<br/>Erhua suffix handling"]
    
    MapSymbols["Map to opencpop-strict.txt<br/>pinyin_to_symbol_map"]
    
    Output["phones: list<br/>word2ph: list"]
    
    Input --> Normalize
    Normalize --> Split
    Split --> G2PWRoute
    Split --> PyPinyinRoute
    
    G2PWRoute --> FullSentence
    FullSentence --> PolyDisambig
    
    PyPinyinRoute --> WordSegment
    WordSegment --> GetPinyin
    
    PolyDisambig --> ToneSandhi
    GetPinyin --> ToneSandhi
    
    ToneSandhi --> Erhua
    Erhua --> MapSymbols
    MapSymbols --> Output
```

**Sources**: [GPT_SoVITS/text/chinese.py:76-168](), [GPT_SoVITS/text/chinese2.py:73-295]()

### Tone Sandhi Processing

The `ToneSandhi` class [GPT_SoVITS/text/tone_sandhi.py]() applies Chinese tone change rules:

- **Third tone sandhi**: Two consecutive third tones → first becomes second tone
- **"一" (one) tone changes**: Context-dependent tone variations
- **"不" (not) tone changes**: Tone varies based on following syllable
- **Pre-merge processing**: Combines certain word patterns before tone modification

**Sources**: [GPT_SoVITS/text/tone_sandhi.py]()

### Erhua (儿化音) Handling

The `_merge_erhua()` function [GPT_SoVITS/text/chinese2.py:142-177]() handles the "r-coloring" suffix common in Beijing Mandarin:

- Checks word against `must_erhua` and `not_erhua` sets [GPT_SoVITS/text/chinese2.py:93-139]()
- Merges "儿" suffix with preceding syllable
- Adjusts final to match preceding syllable's tone
- Example: `小院儿` → special merged pronunciation

**Sources**: [GPT_SoVITS/text/chinese2.py:93-177]()

### Pinyin Symbol Mapping

Pinyin syllables are mapped to phonetic symbols via `opencpop-strict.txt` [GPT_SoVITS/text/chinese.py:14-17]():

```
Format: pinyin\tinitial final
Example: ni\tn i
```

The G2P process:
1. Splits pinyin into initial and final
2. Applies syllable-specific transformations [GPT_SoVITS/text/chinese.py:121-160]()
3. Maps to symbols: `new_c, new_v = pinyin_to_symbol_map[pinyin].split(" ")`
4. Appends tone number to final: `new_v = new_v + tone`

**Sources**: [GPT_SoVITS/text/chinese.py:14-168]()

## Punctuation Handling

### Punctuation Replacement

The system normalizes punctuation marks to a standardized set [GPT_SoVITS/text/chinese.py:26-55]():

```python
rep_map = {
    "：": ",", "；": ",", "，": ",", "。": ".",
    "！": "!", "？": "?", "\n": ".",
    "·": ",", "、": ",", "...": "…",
    "$": ".", "/": ",", "—": "-",
    "~": "…", "～": "…"
}
```

After replacement:
- Filters non-Chinese characters and non-punctuation [GPT_SoVITS/text/chinese.py:53]()
- Collapses consecutive punctuation marks [GPT_SoVITS/text/chinese.py:69-73]()

**Sources**: [GPT_SoVITS/text/chinese.py:26-74]()

## Language-Specific Processing Flow

The `get_phones_and_bert()` method [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:122-189]() routes text through language-specific pipelines:

```mermaid
graph TB
    Input["text, language"]
    LangSwitch{Language Mode}
    
    AllZh["all_zh<br/>Force Chinese"]
    AllYue["all_yue<br/>Force Cantonese"]
    AllJa["all_ja<br/>Force Japanese"]
    AllKo["all_ko<br/>Force Korean"]
    EnOnly["en<br/>English only"]
    Auto["auto<br/>Auto-detect"]
    AutoYue["auto_yue<br/>Auto + Yue conversion"]
    Other["Other<br/>(zh/ja/ko)"]
    
    LangSeg["LangSegmenter.getTexts()"]
    
    ProcessLoop["For each segment:<br/>clean_text_inf()<br/>get_bert_inf()"]
    
    ConcatFeatures["Concatenate:<br/>phones, bert, norm_text"]
    
    Output["phones, bert_features, norm_text"]
    
    Input --> LangSwitch
    LangSwitch --> AllZh
    LangSwitch --> AllYue
    LangSwitch --> AllJa
    LangSwitch --> AllKo
    LangSwitch --> EnOnly
    LangSwitch --> Auto
    LangSwitch --> AutoYue
    LangSwitch --> Other
    
    AllZh --> LangSeg
    AllYue --> LangSeg
    AllJa --> LangSeg
    AllKo --> LangSeg
    EnOnly --> ProcessLoop
    Auto --> LangSeg
    AutoYue --> LangSeg
    Other --> LangSeg
    
    LangSeg --> ProcessLoop
    ProcessLoop --> ConcatFeatures
    ConcatFeatures --> Output
```

**Sources**: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:122-189]()

## BERT Feature Extraction

### Feature Extraction Process

For Chinese text only, the system extracts BERT embeddings [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:191-222]():

1. **Tokenization**: Text is tokenized using `AutoTokenizer`
2. **Model inference**: BERT model produces hidden states
3. **Layer selection**: Concatenates last 2 hidden layers [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:197]()
4. **Phone-level alignment**: Features are repeated according to `word2ph` mapping [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:199-203]()
5. **Output shape**: `(1024, num_phones)` tensor

**Non-Chinese languages**: Zero tensor of shape `(1024, len(phones))` [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:217-220]()

**Sources**: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:191-222]()

## Output Format

The text processing system produces three outputs for each text segment:

### Phones (Phoneme Sequence)

- **Type**: `List[int]`
- **Content**: Phoneme IDs mapped from symbol strings
- **Mapping**: Via `cleaned_text_to_sequence()` [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:209]()
- **Version-dependent**: Symbol sets vary by model version (v1, v2)

### Word2ph Mapping

- **Type**: `List[int]`
- **Content**: Number of phonemes per character/word
- **Purpose**: Aligns character-level features to phone-level
- **Example**: `"你好"` with word2ph `[2, 2]` means 2 phones each

### BERT Features

- **Type**: `torch.Tensor`
- **Shape**: `(1024, num_phones)`
- **Content**: 
  - Chinese: Contextualized embeddings from BERT
  - Other languages: Zero tensor
- **Device**: Moved to model device (CPU/CUDA)

### Normalized Text

- **Type**: `str`
- **Content**: Cleaned, normalized text after all transformations
- **Purpose**: Human-readable reference of processed text

**Complete Output Structure**:

```python
{
    "phones": [23, 45, 67, ...],           # List of phoneme IDs
    "bert_features": torch.Tensor(1024, N), # BERT embeddings
    "norm_text": "你好世界"                   # Normalized text
}
```

**Sources**: [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:59-75](), [GPT_SoVITS/TTS_infer_pack/TextPreprocessor.py:206-222]()

---

