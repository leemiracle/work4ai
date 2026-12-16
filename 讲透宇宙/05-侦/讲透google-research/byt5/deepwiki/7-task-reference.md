<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/byt5 · page 7 Task Reference · fetched 2026-11-24 -->

# Task Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/sigmorphon.py](byt5/sigmorphon.py)
- [byt5/tasks.py](byt5/tasks.py)

</details>



This page provides a comprehensive reference of all tasks and mixtures registered in the ByT5 codebase. Tasks are organized by category (pre-training, NLI, QA, summarization, NER, etc.) with their configurations, datasets, preprocessors, and evaluation metrics.

For detailed information about how tasks are defined and registered, see [Task Registry (tasks.py)](#3.1). For information about SIGMORPHON-specific tasks, see [SIGMORPHON Tasks](#3.2). For the three cross-lingual evaluation patterns (zero-shot, translate-train, multilingual), see [Cross-lingual Evaluation Strategies](#3.5).

## Task Registry Architecture

The task registry system uses two key components from SeqIO: `seqio.TaskRegistry` for individual tasks and `seqio.MixtureRegistry` for task compositions.

**Diagram: Task Registry System**

```mermaid
graph TB
    subgraph "Task Registration"
        TaskAdd["seqio.TaskRegistry.add()"]
        MixAdd["seqio.MixtureRegistry.add()"]
    end
    
    subgraph "Task Components"
        Source["source<br/>(TfdsDataSource or TextLineDataSource)"]
        Preproc["preprocessors<br/>(list of functions)"]
        OutputFeat["output_features<br/>(DEFAULT_BYTE_OUTPUT_FEATURES)"]
        Metrics["metric_fns<br/>(accuracy, squad, bleu, etc.)"]
    end
    
    subgraph "Registry Storage"
        TaskReg["TaskRegistry<br/>(100+ tasks)"]
        MixReg["MixtureRegistry<br/>(26+ mixtures)"]
    end
    
    Source --> TaskAdd
    Preproc --> TaskAdd
    OutputFeat --> TaskAdd
    Metrics --> TaskAdd
    
    TaskAdd --> TaskReg
    TaskReg --> MixAdd
    MixAdd --> MixReg
```

Sources: [byt5/tasks.py:24-46]()

## Task Naming Convention

All ByT5 tasks follow the naming pattern: `byt5_{category}_{subcategory}.{language_code}`

**Task Naming Examples:**

| Task Pattern | Example | Description |
|--------------|---------|-------------|
| `byt5_mc4.{lang}` | `byt5_mc4.en` | mC4 pre-training task for a specific language |
| `byt5_xnli_train` | `byt5_xnli_train` | XNLI training on English MNLI |
| `byt5_xnli_dev_test.{lang}` | `byt5_xnli_dev_test.ar` | XNLI evaluation for a specific language |
| `byt5_xnli_translate_train.{lang}` | `byt5_xnli_translate_train.ar` | XNLI translate-train data for a language |
| `byt5_tydiqa_train_dev` | `byt5_tydiqa_train_dev` | TyDiQA training and dev (all languages) |
| `byt5_tydiqa_dev.{lang}` | `byt5_tydiqa_dev.en` | TyDiQA evaluation for a specific language |

Sources: [byt5/tasks.py:55-665]()

## Default Configuration

All tasks share common configuration elements defined in [byt5/tasks.py:37-46]():

**DEFAULT_PREPROCESSORS:**
1. `seqio.preprocessors.tokenize` - Applies ByteVocabulary tokenization
2. `seqio.CacheDatasetPlaceholder()` - Placeholder for dataset caching
3. `seqio.preprocessors.append_eos_after_trim` - Adds end-of-sequence token

**DEFAULT_BYTE_OUTPUT_FEATURES:**
- `inputs`: Uses `t5.data.ByteVocabulary()`
- `targets`: Uses `t5.data.ByteVocabulary()`

Sources: [byt5/tasks.py:37-46]()

## Pre-training Tasks

### mC4 Tasks

The mC4 (multilingual C4) corpus provides pre-training data for 100+ languages. Each language is registered as an individual task, and all languages are combined into the `byt5_mc4` mixture.

**Diagram: mC4 Task Registration Flow**

```mermaid
graph LR
    subgraph "Source Data"
        MC4["c4/multilingual:3.0.1<br/>(TFDS dataset)"]
    end
    
    subgraph "Language-Specific Tasks"
        MC4En["byt5_mc4.en"]
        MC4Es["byt5_mc4.es"]
        MC4Zh["byt5_mc4.zh"]
        MC4Other["... (100+ languages)"]
    end
    
    subgraph "Mixture"
        MC4Mix["byt5_mc4<br/>(MixtureRegistry)"]
    end
    
    MC4 --> MC4En
    MC4 --> MC4Es
    MC4 --> MC4Zh
    MC4 --> MC4Other
    
    MC4En --> MC4Mix
    MC4Es --> MC4Mix
    MC4Zh --> MC4Mix
    MC4Other --> MC4Mix
```

**mC4 Task Configuration:**

| Component | Value |
|-----------|-------|
| **Source** | `seqio.TfdsDataSource(tfds_name="c4/multilingual:3.0.1")` |
| **Splits** | `train`: language code, `validation`: `{lang}-validation` |
| **Preprocessors** | 1. `t5.data.preprocessors.rekey` (maps text to targets)<br/>2. `tokenize`<br/>3. `CacheDatasetPlaceholder`<br/>4. `span_corruption` (mean_noise_span_length=20)<br/>5. `append_eos_after_trim` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Metrics** | None (pre-training) |
| **Languages** | 100+ languages from `tfds.text.c4.MC4_LANGUAGES` |

**Mixture:**
- `byt5_mc4`: All 100+ mC4 language tasks with `DEFAULT_MIX_RATE` (temperature=1.0/0.3)

Sources: [byt5/tasks.py:53-83]()

## Natural Language Inference (NLI) Tasks

### XNLI Tasks

XNLI (Cross-lingual Natural Language Inference) tasks evaluate cross-lingual understanding through textual entailment classification.

**XNLI Task Structure:**

| Task Name | Dataset | Purpose | Languages |
|-----------|---------|---------|-----------|
| `byt5_xnli_train` | MultiNLI train | Training on English MNLI | en |
| `byt5_xnli_dev_test.{lang}` | XNLI validation/test | Eval per language | 15 languages |
| `byt5_xnli_dev_test.all_langs` | XNLI validation/test | Eval all languages combined | 15 languages |
| `byt5_xnli_translate_train.{lang}` | XTREME XNLI train | Translate-train data | 14 languages (no en) |

**XNLI Languages:**
`ar, bg, de, el, en, es, fr, hi, ru, sw, th, tr, ur, vi, zh`

**XNLI Configuration:**

| Component | Value |
|-----------|-------|
| **Preprocessors** | `preprocessors.process_mnli` (for train)<br/>`preprocessors.process_xnli` (for dev/test)<br/>+ `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Metrics** | `metrics.accuracy` |

**XNLI Mixtures:**

1. **`byt5_xnli_zeroshot`**: Zero-shot evaluation (English training only)
   - Training: `byt5_xnli_train`
   - Evaluation: `byt5_xnli_dev_test.all_langs` + per-language tasks

2. **`byt5_xnli_translate_train`**: Translate-train evaluation (English + translated training)
   - Training: `byt5_xnli_train` + `byt5_xnli_translate_train.{lang}` (14 languages)
   - Evaluation: Same as zero-shot

Sources: [byt5/tasks.py:86-149]()

### PAWS-X Tasks

PAWS-X (Paraphrase Adversaries from Word Scrambling - Cross-lingual) evaluates paraphrase identification across languages.

**PAWS-X Task Structure:**

| Task Name | Dataset | Purpose | Languages |
|-----------|---------|---------|-----------|
| `byt5_paws` | paws_x_wiki/en | English training | en |
| `byt5_pawsx_dev_test.{lang}` | paws_x_wiki/{lang} | Eval per language | 7 languages |
| `byt5_pawsx_dev_test.all_langs` | Combined dataset | Eval all languages | 7 languages |
| `byt5_pawsx_translate_train.{lang}` | xtreme_pawsx/{lang} | XTREME translations | 6 languages (no en) |
| `byt5_pawsx_translate_train_original.{lang}` | paws_x_wiki/{lang} | Original translations | 7 languages |

**PAWS-X Languages:**
Defined in `utils.PAWSX_LANGS` (7 languages)

**PAWS-X Configuration:**

| Component | Value |
|-----------|-------|
| **Preprocessors** | `t5.data.preprocessors.glue` (benchmark_name="paws")<br/>+ `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Postprocessor** | `t5.data.postprocessors.string_label_to_class_id` |
| **Metrics** | `metrics.accuracy` |
| **Label Names** | `["different_meaning", "paraphrase"]` |

**PAWS-X Mixtures:**

1. **`byt5_pawsx_zeroshot`**: Zero-shot evaluation
2. **`byt5_pawsx_translate_train`**: Translate-train with XTREME translations
3. **`byt5_pawsx_translate_train_original`**: Translate-train with original translations

Sources: [byt5/tasks.py:151-240]()

## Question Answering (QA) Tasks

### TyDiQA GoldP Tasks

TyDiQA (Typologically Diverse Question Answering) provides extractive QA data in 9 typologically diverse languages.

**Diagram: TyDiQA Task Organization**

```mermaid
graph TB
    subgraph "TyDiQA Source"
        Source["tydi_qa/goldp:2.1.0"]
    end
    
    subgraph "Training Tasks"
        TrainAll["byt5_tydiqa_train_dev<br/>(all languages)"]
        TrainEn["byt5_tydiqa_train.en<br/>(English only)"]
        TransTrain["byt5_tydiqa_translate_train.{lang}<br/>(8 languages)"]
    end
    
    subgraph "Evaluation Tasks"
        DevLang["byt5_tydiqa_dev.{lang}<br/>(9 languages)"]
    end
    
    subgraph "Mixtures"
        Mix1["byt5_tydiqa<br/>(multilingual)"]
        Mix2["byt5_tydiqa_zeroshot<br/>(zero-shot)"]
        Mix3["byt5_tydiqa_translate_train<br/>(translate-train)"]
    end
    
    Source --> TrainAll
    Source --> TrainEn
    Source --> TransTrain
    Source --> DevLang
    
    TrainAll --> Mix1
    TrainEn --> Mix2
    TrainEn --> Mix3
    TransTrain --> Mix3
    DevLang --> Mix1
    DevLang --> Mix2
    DevLang --> Mix3
```

**TyDiQA Languages:**
`ar, bn, en, fi, id, ko, ru, sw, te`

**TyDiQA Configuration:**

| Component | Value |
|-----------|-------|
| **Preprocessors** | `preprocessors.xquad`<br/>+ `DEFAULT_PREPROCESSORS`<br/>+ `filter_tydiqa_by_language` (for English-only) |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Postprocessor** | `t5.data.postprocessors.qa` |
| **Metrics** | `metrics.squad` |

**TyDiQA Mixtures:**

1. **`byt5_tydiqa`**: Multilingual training and evaluation
2. **`byt5_tydiqa_zeroshot`**: English-only training, multilingual evaluation
3. **`byt5_tydiqa_translate_train`**: English + translate-train, multilingual evaluation

Sources: [byt5/tasks.py:242-327]()

### SQuAD Tasks

Stanford Question Answering Dataset (SQuAD) v1.1 provides English extractive QA data.

**SQuAD Configuration:**

| Task Name | Dataset | Splits |
|-----------|---------|--------|
| `byt5_squad_train_dev` | squad/v1.1:3.0.0 | train, validation |

| Component | Value |
|-----------|-------|
| **Preprocessors** | `preprocessors.xquad` + `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Postprocessor** | `t5.data.postprocessors.qa` |
| **Metrics** | `metrics.squad` |

Sources: [byt5/tasks.py:329-339]()

### XQuAD Tasks

XQuAD (Cross-lingual Question Answering Dataset) provides extractive QA evaluation data in 11 languages.

**XQuAD Task Structure:**

| Task Name | Dataset | Splits | Languages |
|-----------|---------|--------|-----------|
| `byt5_xquad_translate_train_dev.{lang}` | xquad/{lang}:3.0.0 | translate-train, translate-dev | `XQUAD_LANGS_TRAIN_DEV` |
| `byt5_xquad_test.{lang}` | xquad/{lang}:3.0.0 | test | `XQUAD_LANGS_TEST` |
| `byt5_xquad_test.all_langs` | Combined dataset | test | All XQuAD languages |

**XQuAD Languages:**
- Training/Dev: Defined in `utils.XQUAD_LANGS_TRAIN_DEV`
- Test: Defined in `utils.XQUAD_LANGS_TEST`

**XQuAD Configuration:**

| Component | Value |
|-----------|-------|
| **Preprocessors** | `preprocessors.xquad` + `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Postprocessor** | `t5.data.postprocessors.qa` |
| **Metrics** | `metrics.squad` |

**XQuAD Mixtures:**

1. **`byt5_xquad_zeroshot`**: SQuAD training, XQuAD evaluation
2. **`byt5_xquad_translate_train`**: SQuAD + XQuAD translate-train, XQuAD evaluation

Sources: [byt5/tasks.py:341-404]()

### MLQA Tasks

MLQA (Multilingual Question Answering) provides extractive QA evaluation in 7 languages.

**MLQA Languages:**
`ar, de, en, es, hi, vi, zh`

**MLQA Task Structure:**

| Task Name | Dataset | Splits |
|-----------|---------|--------|
| `byt5_mlqa_dev_test.{lang}` | mlqa/{lang}:1.0.0 | validation, test |

**MLQA Configuration:**

| Component | Value |
|-----------|-------|
| **Preprocessors** | `preprocessors.xquad` + `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Postprocessor** | `t5.data.postprocessors.qa` |
| **Metrics** | `mt5_metrics.mlqa` (language-specific) |

**MLQA Mixtures:**

1. **`byt5_mlqa_zeroshot`**: SQuAD training, MLQA evaluation
2. **`byt5_mlqa_translate_train`**: SQuAD + XQuAD translate-train, MLQA evaluation

Sources: [byt5/tasks.py:405-436]()

## Summarization Tasks

### WikiLingua Tasks

WikiLingua provides cross-lingual article summarization data in 4 languages.

**WikiLingua Languages:**
`es, ru, tr, vi`

**WikiLingua Configuration:**

| Task Name | Dataset | Languages |
|-----------|---------|-----------|
| `byt5_wikilingua.{lang}` | gem/wiki_lingua_{lang}_en:1.0.1 | 4 languages |
| `mt5_wikilingua.{lang}` | gem/wiki_lingua_{lang}_en:1.0.1 | 4 languages (with MT5 features) |

| Component | Value |
|-----------|-------|
| **Preprocessors** | `t5.data.preprocessors.rekey` (source→inputs, target→targets)<br/>+ `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` (byt5) or `DEFAULT_MT5_OUTPUT_FEATURES` (mt5) |
| **Metrics** | `metrics.rouge` |

**WikiLingua Mixtures:**
- `byt5_wikilingua`: All 4 ByT5 WikiLingua tasks
- `mt5_wikilingua`: All 4 MT5 WikiLingua tasks

**Note:** Data leakage issue documented in [byt5/tasks.py:441-445]() - multitask training not recommended until resolved.

Sources: [byt5/tasks.py:438-468]()

### GEM-XSum Task

GEM-XSum provides English news article summarization.

**GEM-XSum Configuration:**

| Task Name | Dataset | Splits |
|-----------|---------|--------|
| `byt5_gem_xsum` | gem/xsum:1.0.1 | Standard splits |

| Component | Value |
|-----------|-------|
| **Preprocessors** | `t5.data.preprocessors.summarize`<br/>+ `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Metrics** | `metrics.bleu`, `metrics.rouge` (rouge1, rouge2, rougeL, rougeLsum) |

Sources: [byt5/tasks.py:648-665]()

## English Benchmark Tasks

### SuperGLUE Tasks

SuperGLUE provides a collection of English language understanding tasks.

**SuperGLUE Task Naming:**
`byt5_super_glue_{task_name}_v102`

**SuperGLUE Tasks Registered:**

All tasks from `tfds.text.super_glue.SuperGlue.builder_configs` except WSC (which has a custom implementation).

**Special Tasks:**

| Task Name | Description | Special Handling |
|-----------|-------------|------------------|
| `byt5_super_glue_wsc_v102_simple_train` | WSC training | `wsc_simple` preprocessor with `correct_referent_only=True` |
| `byt5_super_glue_wsc_v102_simple_eval` | WSC evaluation | `wsc_simple` preprocessor with `correct_referent_only=False` |
| `byt5_dpr_v001_simple` | Definite Pronoun Resolution | Custom preprocessor |

**SuperGLUE Configuration:**

| Component | Value |
|-----------|-------|
| **Preprocessors** | Task-specific GLUE text preprocessor + `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Postprocessor** | Task-specific GLUE postprocessor |
| **Metrics** | Task-specific SuperGLUE metrics |

**SuperGLUE Mixture:**
- `byt5_super_glue_v102_proportional`: All SuperGLUE tasks with proportional mixing weights

Sources: [byt5/tasks.py:470-545]()

### GLUE Tasks

GLUE (General Language Understanding Evaluation) provides another set of English language understanding tasks.

**GLUE Task Naming:**
`byt5_glue_{task_name}_v002`

**GLUE Tasks Registered:**

All tasks from `tfds.text.glue.Glue.builder_configs`

**GLUE Configuration:**

| Component | Value |
|-----------|-------|
| **Preprocessors** | `t5.data.glue_utils.get_glue_text_preprocessor` + `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Postprocessor** | `t5.data.glue_utils.get_glue_postprocess_fn` |
| **Metrics** | `t5.data.glue_utils.get_glue_metric` |

**GLUE Mixture:**
- `byt5_glue_v002_proportional`: All GLUE tasks with proportional mixing weights

Sources: [byt5/tasks.py:547-568]()

## Translation Tasks

### WMT Tasks

WMT (Workshop on Machine Translation) provides translation benchmarks for multiple language pairs.

**WMT Task Naming:**
`byt5_wmt{prefix}_{target_lang}{source_lang}_v003`

Example: `byt5_wmt19_deen_v003` for German→English translation

**WMT Configuration:**

| Component | Value |
|-----------|-------|
| **Source** | Various WMT datasets from TFDS |
| **Preprocessors** | `t5.data.preprocessors.translate` (with language pair specification)<br/>+ `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Metrics** | `metrics.bleu` |

**Special Task:**
- `byt5_wmt_t2t_ende_v003`: WMT T2T German↔English translation

**WMT Language Pairs:**
All configurations from `t5.data.tasks.b_configs` covering multiple WMT years and language pairs.

Sources: [byt5/tasks.py:569-601]()

## Named Entity Recognition Tasks

### WikiAnn NER Tasks

WikiAnn provides multilingual Named Entity Recognition data for 40 languages.

**Diagram: WikiAnn NER Task Structure**

```mermaid
graph LR
    subgraph "Training Tasks"
        TrainLang["byt5_ner_train.{lang}<br/>(40 languages)"]
    end
    
    subgraph "Evaluation Tasks"
        EvalLang["byt5_ner_eval.{lang}<br/>(40 languages)"]
    end
    
    subgraph "Mixtures"
        ZeroShot["byt5_ner_zeroshot<br/>(English train only)"]
        Multi["byt5_ner_multilingual<br/>(all languages)"]
    end
    
    TrainLang --> ZeroShot
    TrainLang --> Multi
    EvalLang --> ZeroShot
    EvalLang --> Multi
```

**WikiAnn NER Languages (40 total):**
```
af, ar, bg, bn, de, el, en, es, et, eu, fa, fi, fr, he, hi, hu, id, it, ja, jv, 
ka, kk, ko, ml, mr, ms, my, nl, pt, ru, sw, ta, te, th, tl, tr, ur, vi, yo, zh
```

**WikiAnn NER Configuration:**

| Task Name | Dataset | Splits |
|-----------|---------|--------|
| `byt5_ner_train.{lang}` | wikiann/{lang}:1.0.0 | train |
| `byt5_ner_eval.{lang}` | wikiann/{lang}:1.0.0 | validation, test |

| Component | Value |
|-----------|-------|
| **Preprocessors** | `preprocessors.wikiann` + `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Metrics** | `mt5_metrics.span_f1` |

**WikiAnn NER Mixtures:**

1. **`byt5_ner_zeroshot`**: English training only, all 40 languages evaluation
2. **`byt5_ner_multilingual`**: All 40 languages training and evaluation

Sources: [byt5/tasks.py:602-647]()

## SIGMORPHON 2020 Tasks

SIGMORPHON 2020 shared tasks provide morphological and phonological processing benchmarks. These tasks require downloading data from the SIGMORPHON website and setting the `SIGMORPHON_DIR` path.

### Task 1: Grapheme-to-Phoneme Conversion

Multilingual grapheme-to-phoneme (G2P) conversion for 15 languages.

**Task 1 Languages:**
```
arm, bul, fre, geo, hin, hun, ice, kor, lit, gre, ady, dut, jpn, rum, vie
```

**Task 1 Configuration:**

| Task Name | Format |
|-----------|--------|
| `byt5_sigmorphon_2020_task1.{lang}` | ByT5 version |
| `mt5_sigmorphon_2020_task1.{lang}` | MT5 version |

| Component | Value |
|-----------|-------|
| **Source** | `seqio.TextLineDataSource` with TSV files |
| **File Pattern** | `{data_dir}/train/{lang}_train.tsv` (train)<br/>`{data_dir}/dev/{lang}_dev.tsv` (validation)<br/>`{data_dir}/test/{lang}_test.tsv` (test) |
| **Preprocessors** | `preprocessors.preprocess_tsv` (inputs_format=` {lang} {0}`, targets_format=`{1}`)<br/>+ `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` (byt5) or `DEFAULT_MT5_OUTPUT_FEATURES` (mt5) |
| **Metrics** | `metrics_task1_2020` (WER and LER) |

**Task 1 Preprocessing:**
- Input format: ` {language} {grapheme_sequence}`
- Target format: `{phoneme_sequence}`

**Task 1 Metrics:**
- **WER** (Word Error Rate): Percentage of incorrectly predicted words
- **LER** (Label Error Rate): Edit distance normalized by gold sequence length (× 100)

**Task 1 Mixture:**
- `byt5_sigmorphon_2020_task1`: All 15 language tasks
- `mt5_sigmorphon_2020_task1`: All 15 language tasks (MT5 version)

Sources: [byt5/sigmorphon.py:36-119]()

### Task 0: Morphological Inflection

Typologically diverse morphological inflection for 90 languages (45 development + 45 surprise languages).

**Task 0 Configuration:**

| Task Name | Format |
|-----------|--------|
| `byt5_sigmorphon_2020_task0.{lang}` | ByT5 version (90 languages) |
| `mt5_sigmorphon_2020_task0.{lang}` | MT5 version (90 languages) |
| `byt5_sigmorphon_2020_task0.all` | Combined test/validation |
| `mt5_sigmorphon_2020_task0.all` | Combined test/validation (MT5) |

| Component | Value |
|-----------|-------|
| **Source** | `seqio.TextLineDataSource` with TSV files |
| **File Pattern** | Development: `DEVELOPMENT-LANGUAGES/{family}/{lang}.{split}`<br/>Surprise: `SURPRISE-LANGUAGES/{family}/{lang}.{split}` |
| **Preprocessors** | `preprocessors.preprocess_tsv` (inputs_format=`{lang} {0} form={2}`, targets_format=`{1}`)<br/>+ `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` (byt5) or `DEFAULT_MT5_OUTPUT_FEATURES` (mt5) |
| **Metrics** | `metrics_task0_2020` (accuracy and Levenshtein distance) |

**Task 0 Preprocessing:**
- Input format: `{language} {lemma} form={morphological_features}`
- Target format: `{inflected_form}`

**Task 0 Metrics:**
- **Accuracy**: Percentage of exact matches (× 100)
- **Distance**: Average Levenshtein distance between prediction and gold

**Task 0 Language Families:**

**Development Languages (45):**
- Germanic: `swe, ang, frr, nob, dan, gmh, isl, nld, eng, deu`
- Oto-Manguean: `azg, ctp, otm, ote, cpa, cly, czn, pei, zpv, xty`
- Uralic: `vep, vot, fin, mdf, mhr, krl, izh, sme, est, liv, myv`
- Niger-Congo: `lin, nya, gaa, zul, kon, lug, sot, swa, aka`
- Austronesian: `mlg, mao, ceb, tgl, hil`

**Surprise Languages (45):**
- Afro-Asiatic: `mlt, syc, orm`
- Germanic: `gsw, nno, gml`
- Nilo-Saharan: `dje`
- Romance: `frm, fur, cat, ast, xno, vec, lld, glg`
- Indo-Aryan: `urd, hin, ben, san`
- Uralic: `kpv, olo, lud, udm, vro`
- Sino-Tibetan: `bod`
- Algic: `cre`
- Turkic: `kir, bak, uzb, tuk, kaz, kjh, crh, aze, uig`
- Iranian: `pus, fas, tgk`
- Dravidian: `kan, tel`
- Uto-Aztecan: `ood`
- Siouan: `dak`
- Tungusic: `evn`
- Australian: `mwf`

**Task 0 Mixture:**
- `byt5_sigmorphon_2020_task0`: All 90 language tasks
- `mt5_sigmorphon_2020_task0`: All 90 language tasks (MT5 version)

Sources: [byt5/sigmorphon.py:121-274]()

## Mixture Summary

**Diagram: Complete Mixture Registry**

```mermaid
graph TB
    subgraph "Pre-training"
        MC4Mix["byt5_mc4<br/>(100+ languages)"]
    end
    
    subgraph "NLI Mixtures"
        XNLIZero["byt5_xnli_zeroshot"]
        XNLITrans["byt5_xnli_translate_train"]
        PAWSZero["byt5_pawsx_zeroshot"]
        PAWSTrans["byt5_pawsx_translate_train"]
        PAWSTransOrig["byt5_pawsx_translate_train_original"]
    end
    
    subgraph "QA Mixtures"
        TyDi["byt5_tydiqa"]
        TyDiZero["byt5_tydiqa_zeroshot"]
        TyDiTrans["byt5_tydiqa_translate_train"]
        XQuADZero["byt5_xquad_zeroshot"]
        XQuADTrans["byt5_xquad_translate_train"]
        MLQAZero["byt5_mlqa_zeroshot"]
        MLQATrans["byt5_mlqa_translate_train"]
    end
    
    subgraph "Other Mixtures"
        Wiki["byt5_wikilingua"]
        SGLUE["byt5_super_glue_v102_proportional"]
        GLUE["byt5_glue_v002_proportional"]
        NERZero["byt5_ner_zeroshot"]
        NERMulti["byt5_ner_multilingual"]
        SigTask0["byt5_sigmorphon_2020_task0"]
        SigTask1["byt5_sigmorphon_2020_task1"]
    end
```

**Total Registered Mixtures: 26+**

| Mixture Name | Tasks | Default Rate |
|--------------|-------|--------------|
| `byt5_mc4` | 100+ mC4 language tasks | `DEFAULT_MIX_RATE` |
| `byt5_xnli_zeroshot` | XNLI training + evaluation | 1.0 |
| `byt5_xnli_translate_train` | XNLI + translate-train | 1.0 |
| `byt5_pawsx_zeroshot` | PAWS + PAWS-X evaluation | 1.0 |
| `byt5_pawsx_translate_train` | PAWS + translate-train | 1.0 |
| `byt5_pawsx_translate_train_original` | PAWS + original translations | 1.0 |
| `byt5_tydiqa` | TyDiQA multilingual | 1.0 |
| `byt5_tydiqa_zeroshot` | TyDiQA zero-shot | 1.0 |
| `byt5_tydiqa_translate_train` | TyDiQA translate-train | 1.0 |
| `byt5_xquad_zeroshot` | XQuAD zero-shot | 1.0 |
| `byt5_xquad_translate_train` | XQuAD translate-train | 1.0 |
| `byt5_mlqa_zeroshot` | MLQA zero-shot | 1.0 |
| `byt5_mlqa_translate_train` | MLQA translate-train | 1.0 |
| `byt5_wikilingua` / `mt5_wikilingua` | WikiLingua (4 langs) | 1.0 |
| `byt5_super_glue_v102_proportional` | SuperGLUE tasks | Proportional |
| `byt5_glue_v002_proportional` | GLUE tasks | Proportional |
| `byt5_ner_zeroshot` | NER zero-shot | 1.0 |
| `byt5_ner_multilingual` | NER multilingual | 1.0 |
| `byt5_sigmorphon_2020_task0` | SIGMORPHON Task 0 (90 langs) | 1.0 |
| `byt5_sigmorphon_2020_task1` | SIGMORPHON Task 1 (15 langs) | 1.0 |

Sources: [byt5/tasks.py:83-665](), [byt5/sigmorphon.py:116-273]()

## Task Count Summary

**Total Tasks Registered: 100+**

| Category | Individual Tasks | Mixtures |
|----------|------------------|----------|
| **Pre-training** | 100+ (mC4 languages) | 1 |
| **XNLI** | 32 (train + dev/test) | 2 |
| **PAWS-X** | 23 (train + eval + translate) | 3 |
| **TyDiQA** | 19 (train + eval + translate) | 3 |
| **SQuAD** | 1 | - |
| **XQuAD** | 13+ (translate-train + test) | 2 |
| **MLQA** | 7 (eval only) | 2 |
| **WikiLingua** | 8 (4 byt5 + 4 mt5) | 2 |
| **SuperGLUE** | 10+ | 1 |
| **GLUE** | 9+ | 1 |
| **WMT** | 20+ (various language pairs) | - |
| **WikiAnn NER** | 80 (40 train + 40 eval) | 2 |
| **GEM-XSum** | 1 | - |
| **SIGMORPHON Task 0** | 182 (90 byt5 + 90 mt5 + 2 combined) | 2 |
| **SIGMORPHON Task 1** | 30 (15 byt5 + 15 mt5) | 2 |

Sources: [byt5/tasks.py:1-665](), [byt5/sigmorphon.py:1-274]()

---

