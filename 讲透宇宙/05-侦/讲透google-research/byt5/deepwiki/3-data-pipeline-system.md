<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/byt5 · page 3 Data Pipeline System · fetched 2026-11-24 -->

# Data Pipeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/sigmorphon.py](byt5/sigmorphon.py)
- [byt5/tasks.py](byt5/tasks.py)

</details>



## Purpose and Scope

This document provides comprehensive technical documentation of the ByT5 data pipeline architecture, which is the most critical component of the repository (importance: 11.91). The data pipeline defines and registers 100+ tasks and 26+ mixtures across multiple NLP benchmarks, enabling both pre-training and fine-tuning workflows.

The pipeline consists of task definitions in [byt5/tasks.py]() and [byt5/sigmorphon.py](), which register tasks into `seqio.TaskRegistry` and compose them into `seqio.MixtureRegistry` for training and evaluation.

For detailed information about individual task registries, see [Task Registry (tasks.py)](#3.1). For SIGMORPHON-specific tasks, see [SIGMORPHON Tasks](#3.2). For preprocessing details, see [Preprocessing and Data Flow](#3.4). For evaluation strategies, see [Cross-lingual Evaluation Strategies](#3.5).

## Architecture Overview

The data pipeline implements a two-tier registry pattern that separates individual task definitions from their composition into training/evaluation mixtures.

**Data Pipeline Architecture**

```mermaid
graph TB
    subgraph DataSources["Data Sources"]
        MC4["mC4<br/>100+ languages"]
        TFDS["TensorFlow Datasets<br/>XNLI, PAWS-X, TyDiQA<br/>SQuAD, XQuAD, MLQA<br/>WikiAnn, WMT, etc."]
        SigmorphonData["SIGMORPHON Data<br/>Text files"]
    end
    
    subgraph TaskDefinition["Task Definition Layer"]
        TaskPreproc["Task-specific Preprocessors<br/>process_mnli, process_xnli<br/>xquad, wikiann, etc."]
        DefaultPreproc["DEFAULT_PREPROCESSORS<br/>tokenize, cache, append_eos"]
        OutputFeats["DEFAULT_BYTE_OUTPUT_FEATURES<br/>ByteVocabulary"]
    end
    
    subgraph Registry["Registry System"]
        TaskReg["seqio.TaskRegistry<br/>Individual task storage"]
        MixReg["seqio.MixtureRegistry<br/>Task composition"]
    end
    
    subgraph Execution["Execution Layer"]
        Dataset["tf.data.Dataset<br/>Training batches"]
        Main["mesh_transformer_main<br/>Training orchestration"]
    end
    
    MC4 --> TaskPreproc
    TFDS --> TaskPreproc
    SigmorphonData --> TaskPreproc
    
    TaskPreproc --> DefaultPreproc
    DefaultPreproc --> OutputFeats
    OutputFeats --> TaskReg
    
    TaskReg --> MixReg
    MixReg --> Dataset
    Dataset --> Main
```

**Sources:** [byt5/tasks.py:1-665](), [byt5/sigmorphon.py:1-274]()

## Core Registry Components

The pipeline uses two primary registry systems from the SeqIO library:

### seqio.TaskRegistry

`TaskRegistry` stores individual task definitions. Tasks are registered via `seqio.TaskRegistry.add()` with the following components:

| Component | Description | Example |
|-----------|-------------|---------|
| Task Name | Unique identifier | `"byt5_xnli_train"`, `"byt5_mc4.en"` |
| Data Source | TFDS or file-based source | `seqio.TfdsDataSource(tfds_name="multi_nli:1.1.0")` |
| Preprocessors | List of preprocessing functions | `[preprocessors.process_mnli, *DEFAULT_PREPROCESSORS]` |
| Output Features | Vocabulary specification | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| Metric Functions | Evaluation metrics | `[metrics.accuracy]`, `[metrics.squad]` |
| Post-process Function | Output transformation | `t5.data.postprocessors.qa` |

**Sources:** [byt5/tasks.py:58-80](), [byt5/tasks.py:95-103]()

### seqio.MixtureRegistry

`MixtureRegistry` composes multiple tasks into training/evaluation mixtures. Mixtures are registered via `seqio.MixtureRegistry.add()`:

```python
seqio.MixtureRegistry.add(
    "byt5_xnli_zeroshot",
    ["byt5_xnli_train", "byt5_xnli_dev_test.all_langs"] + [...],
    default_rate=1.0
)
```

The `default_rate` parameter controls task weighting. The pipeline uses two rate strategies:
- `default_rate=1.0` - Equal weighting across all tasks [byt5/tasks.py:142]()
- `default_rate=DEFAULT_MIX_RATE` - Temperature-based proportional mixing [byt5/tasks.py:34-35]()

**Sources:** [byt5/tasks.py:83](), [byt5/tasks.py:142](), [byt5/tasks.py:222]()

## Task Registration Pattern

All tasks follow a standardized registration pattern implemented in [byt5/tasks.py]():

**Task Registration Flow**

```mermaid
flowchart TD
    Start["Task Registration Call<br/>seqio.TaskRegistry.add()"]
    
    Name["Task Name<br/>'byt5_xnli_train'"]
    Source["Data Source<br/>TfdsDataSource or TextLineDataSource"]
    Preproc["Preprocessors<br/>Task-specific + DEFAULT_PREPROCESSORS"]
    Features["Output Features<br/>DEFAULT_BYTE_OUTPUT_FEATURES"]
    Metrics["Metric Functions<br/>accuracy, bleu, squad, etc."]
    Postproc["Post-process Function<br/>Optional transformation"]
    
    Registry["seqio.TaskRegistry<br/>Internal storage"]
    
    Start --> Name
    Start --> Source
    Start --> Preproc
    Start --> Features
    Start --> Metrics
    Start --> Postproc
    
    Name --> Registry
    Source --> Registry
    Preproc --> Registry
    Features --> Registry
    Metrics --> Registry
    Postproc --> Registry
```

**Sources:** [byt5/tasks.py:95-103](), [byt5/tasks.py:246-256]()

### Pre-training Task Example

mC4 pre-training tasks demonstrate the basic registration pattern:

```python
seqio.TaskRegistry.add(
    "byt5_mc4.{}".format(lang.replace("-", "_")),
    source=seqio.TfdsDataSource(
        tfds_name="c4/multilingual:3.0.1",
        splits={"train": lang, "validation": f"{lang}-validation"}
    ),
    preprocessors=[
        functools.partial(t5.data.preprocessors.rekey, ...),
        seqio.preprocessors.tokenize,
        seqio.CacheDatasetPlaceholder(),
        functools.partial(t5.data.preprocessors.span_corruption, 
                         mean_noise_span_length=20),
        seqio.preprocessors.append_eos_after_trim,
    ],
    output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
    metric_fns=[]
)
```

**Sources:** [byt5/tasks.py:58-80]()

### Fine-tuning Task Example

XNLI tasks demonstrate the fine-tuning registration pattern with evaluation metrics:

```python
seqio.TaskRegistry.add(
    "byt5_xnli_train",
    source=seqio.TfdsDataSource(tfds_name="multi_nli:1.1.0", splits=["train"]),
    preprocessors=[
        preprocessors.process_mnli,
        *DEFAULT_PREPROCESSORS,
    ],
    output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
    metric_fns=[metrics.accuracy]
)
```

**Sources:** [byt5/tasks.py:95-103]()

## Preprocessing Pipeline

The preprocessing pipeline transforms raw text into byte-level sequences suitable for model training. All tasks apply `DEFAULT_PREPROCESSORS` after task-specific preprocessing.

### DEFAULT_PREPROCESSORS

Defined at [byt5/tasks.py:37-41]():

```python
DEFAULT_PREPROCESSORS = [
    seqio.preprocessors.tokenize,
    seqio.CacheDatasetPlaceholder(),
    seqio.preprocessors.append_eos_after_trim,
]
```

| Preprocessor | Purpose |
|--------------|---------|
| `seqio.preprocessors.tokenize` | Converts text to byte sequences using `ByteVocabulary` |
| `seqio.CacheDatasetPlaceholder()` | Marks cache point for dataset caching |
| `seqio.preprocessors.append_eos_after_trim` | Adds EOS token after sequence trimming |

**Sources:** [byt5/tasks.py:37-41]()

### Task-specific Preprocessors

Task-specific preprocessors format data before the default pipeline:

| Task Category | Preprocessor Function | File Location |
|---------------|----------------------|---------------|
| MNLI (XNLI training) | `preprocessors.process_mnli` | multilingual_t5 |
| XNLI | `preprocessors.process_xnli` | multilingual_t5 |
| PAWS-X | `t5.data.preprocessors.glue` | t5 |
| QA (SQuAD, XQuAD, TyDiQA) | `preprocessors.xquad` | multilingual_t5 |
| WikiAnn NER | `preprocessors.wikiann` | multilingual_t5 |
| WMT Translation | `t5.data.preprocessors.translate` | t5 |
| SIGMORPHON | `preprocessors.preprocess_tsv` | t5 |

**Sources:** [byt5/tasks.py:99](), [byt5/tasks.py:111](), [byt5/tasks.py:251](), [byt5/tasks.py:617](), [byt5/sigmorphon.py:44-49]()

### Preprocessing Data Flow

**Preprocessing Pipeline Flow**

```mermaid
flowchart LR
    Raw["Raw Text<br/>from TFDS or files"]
    TaskSpec["Task-specific<br/>Preprocessor<br/>Format inputs/targets"]
    Tokenize["seqio.preprocessors.tokenize<br/>Convert to bytes via ByteVocabulary"]
    Cache["CacheDatasetPlaceholder<br/>Mark cache point"]
    EOS["append_eos_after_trim<br/>Add EOS token"]
    Output["Training Batch<br/>byte sequences"]
    
    Raw --> TaskSpec
    TaskSpec --> Tokenize
    Tokenize --> Cache
    Cache --> EOS
    EOS --> Output
```

**Sources:** [byt5/tasks.py:37-41](), [byt5/tasks.py:98-101]()

## Output Features and ByteVocabulary

The core innovation of ByT5 is byte-level processing without traditional tokenization. This is implemented through `DEFAULT_BYTE_OUTPUT_FEATURES`.

### DEFAULT_BYTE_OUTPUT_FEATURES

Defined at [byt5/tasks.py:43-46]():

```python
DEFAULT_BYTE_OUTPUT_FEATURES = {
    "inputs": t5.data.Feature(vocabulary=t5.data.ByteVocabulary()),
    "targets": t5.data.Feature(vocabulary=t5.data.ByteVocabulary())
}
```

`t5.data.ByteVocabulary()` directly encodes UTF-8 bytes with:
- Vocabulary size: 259 tokens (256 bytes + 3 special tokens)
- No subword tokenization
- No learned vocabulary
- Direct byte-to-id mapping

**Sources:** [byt5/tasks.py:43-46]()

### Feature Map for Multi-Model Support

The codebase supports both ByT5 (byte-level) and mT5 (SentencePiece) models through `FEATURE_MAP`:

```python
FEATURE_MAP = {
    "byt5": DEFAULT_BYTE_OUTPUT_FEATURES,
    "mt5": DEFAULT_MT5_OUTPUT_FEATURES,
}
```

This enables dual registration for tasks like WikiLingua and SIGMORPHON, allowing comparison between byte-level and subword models.

**Sources:** [byt5/tasks.py:48-51](), [byt5/sigmorphon.py:31-34]()

## Task Categories

The pipeline registers tasks across multiple NLP benchmark categories:

### Pre-training Tasks (mC4)

**Task Pattern:** `byt5_mc4.{lang}`

- 100+ language-specific tasks registered via loop [byt5/tasks.py:57-80]()
- Source: `c4/multilingual:3.0.1` TFDS dataset
- Preprocessing: Span corruption with `mean_noise_span_length=20`
- Mixture: `byt5_mc4` combines all languages [byt5/tasks.py:83]()

**Sources:** [byt5/tasks.py:53-83]()

### Natural Language Inference (XNLI, PAWS-X)

**XNLI Tasks:**
- Training: `byt5_xnli_train` - MNLI English training data [byt5/tasks.py:95-103]()
- Dev/Test: `byt5_xnli_dev_test.{lang}` - 15 languages [byt5/tasks.py:104-115]()
- Translate-train: `byt5_xnli_translate_train.{lang}` - 14 non-English languages [byt5/tasks.py:118-128]()

**PAWS-X Tasks:**
- Training: `byt5_paws` - English training data [byt5/tasks.py:166-173]()
- Dev/Test: `byt5_pawsx_dev_test.{lang}` - Multiple languages [byt5/tasks.py:176-184]()
- Translate-train: `byt5_pawsx_translate_train.{lang}` [byt5/tasks.py:198-205]()

**Sources:** [byt5/tasks.py:86-240]()

### Question Answering (TyDiQA, SQuAD, XQuAD, MLQA)

**TyDiQA Tasks:**
- Training: `byt5_tydiqa_train_dev` - All languages combined [byt5/tasks.py:246-256]()
- Zero-shot training: `byt5_tydiqa_train.en` - English only [byt5/tasks.py:281-293]()
- Dev splits: `byt5_tydiqa_dev.{lang}` - 9 languages [byt5/tasks.py:258-270]()
- Translate-train: `byt5_tydiqa_translate_train.{lang}` [byt5/tasks.py:307-318]()

**XQuAD Tasks:**
- Training: `byt5_squad_train_dev` - English SQuAD [byt5/tasks.py:329-339]()
- Translate-train/dev: `byt5_xquad_translate_train_dev.{lang}` [byt5/tasks.py:342-357]()
- Test: `byt5_xquad_test.{lang}` [byt5/tasks.py:359-370]()

**MLQA Tasks:**
- Dev/Test: `byt5_mlqa_dev_test.{lang}` - 7 languages [byt5/tasks.py:408-420]()

**Sources:** [byt5/tasks.py:242-436]()

### Named Entity Recognition (WikiAnn)

**Task Pattern:** `byt5_ner_train.{lang}` and `byt5_ner_eval.{lang}`

- 40 languages registered [byt5/tasks.py:604-633]()
- Source: `wikiann/{lang}:1.0.0` TFDS dataset
- Preprocessor: `preprocessors.wikiann`
- Metric: `mt5_metrics.span_f1`

**Sources:** [byt5/tasks.py:602-646]()

### Translation (WMT)

**Task Pattern:** `byt5_wmt{prefix}_{lang_pair}_v003`

- Multiple WMT dataset versions and language pairs [byt5/tasks.py:569-600]()
- Preprocessor: `t5.data.preprocessors.translate`
- Metric: `metrics.bleu`

**Sources:** [byt5/tasks.py:569-600]()

### English Benchmarks (SuperGLUE, GLUE)

**SuperGLUE Tasks:**
- Pattern: `byt5_super_glue_{task}_v102` [byt5/tasks.py:470-544]()
- Special handling for WSC with separate train/eval tasks
- Mixture: `byt5_super_glue_v102_proportional` [byt5/tasks.py:542-544]()

**GLUE Tasks:**
- Pattern: `byt5_glue_{task}_v002` [byt5/tasks.py:547-567]()
- Mixture: `byt5_glue_v002_proportional` [byt5/tasks.py:562-567]()

**Sources:** [byt5/tasks.py:470-567]()

### SIGMORPHON Tasks

Defined in [byt5/sigmorphon.py]():

**Task 1: Grapheme-to-Phoneme Conversion**
- Pattern: `byt5_sigmorphon_2020_task1.{lang}`
- 15 languages [byt5/sigmorphon.py:94-119]()
- Metrics: Word Error Rate (WER) and Label Error Rate (LER)

**Task 0: Morphological Inflection**
- Pattern: `byt5_sigmorphon_2020_task0.{lang}`
- 90 languages (45 surprise + 45 development) [byt5/sigmorphon.py:170-274]()
- Metrics: Accuracy and edit distance

**Sources:** [byt5/sigmorphon.py:36-274]()

## Mixture Composition

Mixtures combine tasks for multi-task training and evaluation. The pipeline implements three primary mixture patterns:

### Pre-training Mixture

**mC4 Pre-training:**

```python
mc4 = ["byt5_mc4.{}".format(lang.replace("-", "_")) for lang in MC4_LANGS]
seqio.MixtureRegistry.add("byt5_mc4", mc4, default_rate=DEFAULT_MIX_RATE)
```

- All 100+ mC4 languages combined
- Temperature-based proportional mixing (`DEFAULT_MIX_RATE`)
- Temperature: `1.0 / 0.3 = 3.33` [byt5/tasks.py:33]()

**Sources:** [byt5/tasks.py:82-83](), [byt5/tasks.py:33-35]()

### Zero-shot Evaluation Mixtures

Zero-shot mixtures train on English data and evaluate on multilingual data:

**XNLI Zero-shot Example:**

```python
xnli_zeroshot = (
    ["byt5_xnli_train", "byt5_xnli_dev_test.all_langs"] +
    ["byt5_xnli_dev_test.{}".format(lang) for lang in XNLI_LANGS]
)
seqio.MixtureRegistry.add("byt5_xnli_zeroshot", xnli_zeroshot, default_rate=1.0)
```

**Pattern:**
1. English training task(s)
2. All-languages evaluation task
3. Per-language evaluation tasks

**Other Zero-shot Mixtures:**
- `byt5_pawsx_zeroshot` [byt5/tasks.py:222]()
- `byt5_tydiqa_zeroshot` [byt5/tasks.py:296-299]()
- `byt5_xquad_zeroshot` [byt5/tasks.py:388-391]()
- `byt5_mlqa_zeroshot` [byt5/tasks.py:424-425]()
- `byt5_ner_zeroshot` [byt5/tasks.py:636-639]()

**Sources:** [byt5/tasks.py:140-142](), [byt5/tasks.py:222](), [byt5/tasks.py:296-299]()

### Translate-train Mixtures

Translate-train mixtures combine English data with machine-translated training data:

**XNLI Translate-train Example:**

```python
xnli_translate_train = xnli_zeroshot + [
    "byt5_xnli_translate_train.{}".format(lang)
    for lang in XNLI_LANGS
    if lang != "en"
]
seqio.MixtureRegistry.add(
    "byt5_xnli_translate_train", xnli_translate_train, default_rate=1.0
)
```

**Pattern:**
1. All zero-shot tasks (English training + all evaluations)
2. Machine-translated training data for non-English languages

**Other Translate-train Mixtures:**
- `byt5_pawsx_translate_train` [byt5/tasks.py:224-230]()
- `byt5_tydiqa_translate_train` [byt5/tasks.py:320-326]()
- `byt5_xquad_translate_train` [byt5/tasks.py:398-403]()
- `byt5_mlqa_translate_train` [byt5/tasks.py:428-435]()

**Sources:** [byt5/tasks.py:143-149](), [byt5/tasks.py:224-230]()

### Multilingual Mixtures

Multilingual mixtures train and evaluate on all available languages:

**NER Multilingual Example:**

```python
seqio.MixtureRegistry.add(
    "byt5_ner_multilingual",
    ["byt5_ner_train.{}".format(lang) for lang in NER_LANGS] +
    ["byt5_ner_eval.{}".format(lang) for lang in NER_LANGS],
    default_rate=1.0
)
```

**Pattern:**
1. Training tasks for all languages
2. Evaluation tasks for all languages

**Sources:** [byt5/tasks.py:642-646]()

## Mixture Composition Diagram

**Mixture Composition Patterns**

```mermaid
graph TD
    subgraph ZeroShot["Zero-Shot Pattern"]
        ZS_Train["English Training Task<br/>byt5_xnli_train"]
        ZS_AllEval["All-Languages Eval<br/>byt5_xnli_dev_test.all_langs"]
        ZS_PerLang["Per-Language Eval<br/>byt5_xnli_dev_test.{lang}"]
        ZS_Mix["Zero-Shot Mixture<br/>byt5_xnli_zeroshot"]
        
        ZS_Train --> ZS_Mix
        ZS_AllEval --> ZS_Mix
        ZS_PerLang --> ZS_Mix
    end
    
    subgraph TransTrain["Translate-Train Pattern"]
        TT_ZS["All Zero-Shot Tasks"]
        TT_Trans["Translated Training<br/>byt5_xnli_translate_train.{lang}"]
        TT_Mix["Translate-Train Mixture<br/>byt5_xnli_translate_train"]
        
        TT_ZS --> TT_Mix
        TT_Trans --> TT_Mix
    end
    
    subgraph Multi["Multilingual Pattern"]
        M_AllTrain["All Language Training<br/>byt5_ner_train.{lang}"]
        M_AllEval["All Language Eval<br/>byt5_ner_eval.{lang}"]
        M_Mix["Multilingual Mixture<br/>byt5_ner_multilingual"]
        
        M_AllTrain --> M_Mix
        M_AllEval --> M_Mix
    end
```

**Sources:** [byt5/tasks.py:140-149](), [byt5/tasks.py:642-646]()

## Cross-lingual Evaluation Strategy Summary

The data pipeline implements three distinct strategies for cross-lingual evaluation:

| Strategy | Training Data | Evaluation Data | Use Case | Example Mixtures |
|----------|---------------|-----------------|----------|------------------|
| **Zero-shot** | English only | All target languages | Evaluate cross-lingual transfer without target language training | `byt5_xnli_zeroshot`<br/>`byt5_pawsx_zeroshot`<br/>`byt5_tydiqa_zeroshot`<br/>`byt5_ner_zeroshot` |
| **Translate-train** | English + machine-translated data | All target languages | Leverage machine translation for training data augmentation | `byt5_xnli_translate_train`<br/>`byt5_pawsx_translate_train`<br/>`byt5_tydiqa_translate_train` |
| **Multilingual** | All languages | All languages | Full multilingual training and evaluation | `byt5_ner_multilingual` |

**Sources:** [byt5/tasks.py:140-149](), [byt5/tasks.py:224-230](), [byt5/tasks.py:642-646]()

## Task and Mixture Count Summary

The data pipeline registers a comprehensive set of tasks and mixtures:

### Task Counts by Category

| Category | Task Pattern | Approximate Count | Registry Calls |
|----------|--------------|-------------------|----------------|
| mC4 Pre-training | `byt5_mc4.{lang}` | 100+ | [byt5/tasks.py:57-80]() |
| XNLI | `byt5_xnli_*` | 17 | [byt5/tasks.py:95-139]() |
| PAWS-X | `byt5_pawsx_*` | 9 | [byt5/tasks.py:166-215]() |
| TyDiQA | `byt5_tydiqa_*` | 11 | [byt5/tasks.py:246-274](), [byt5/tasks.py:281-326]() |
| SQuAD/XQuAD/MLQA | `byt5_{squad,xquad,mlqa}_*` | 20+ | [byt5/tasks.py:329-435]() |
| WikiAnn NER | `byt5_ner_*` | 80 | [byt5/tasks.py:611-633]() |
| WMT Translation | `byt5_wmt*` | 10+ | [byt5/tasks.py:569-600]() |
| SuperGLUE | `byt5_super_glue_*` | 11 | [byt5/tasks.py:470-544]() |
| GLUE | `byt5_glue_*` | 9 | [byt5/tasks.py:547-567]() |
| WikiLingua | `byt5_wikilingua.*` | 4 | [byt5/tasks.py:448-468]() |
| SIGMORPHON Task 1 | `byt5_sigmorphon_2020_task1.*` | 15 | [byt5/sigmorphon.py:102-119]() |
| SIGMORPHON Task 0 | `byt5_sigmorphon_2020_task0.*` | 90+ | [byt5/sigmorphon.py:242-273]() |

### Mixture Count

Approximately **26+ mixtures** registered across:
- Pre-training: 1 mixture (`byt5_mc4`)
- Zero-shot: 5 mixtures
- Translate-train: 4 mixtures
- Multilingual: 2 mixtures
- Benchmark collections: 4 mixtures (SuperGLUE, GLUE proportional, WikiLingua, SIGMORPHON)
- Task-specific: 10+ mixtures (TyDiQA, XQuAD, MLQA, etc.)

**Sources:** [byt5/tasks.py:1-665](), [byt5/sigmorphon.py:1-274]()

## Integration with Training

The data pipeline integrates with the training system through module imports:

**Training Integration Pattern:**

```mermaid
flowchart LR
    CLI["Command Line<br/>--module_import='byt5.tasks'<br/>--gin_param='MIXTURE_NAME=...'"]
    Main["mesh_transformer_main<br/>Main training script"]
    Import["Import byt5.tasks<br/>Import byt5.sigmorphon"]
    Registry["Task/Mixture Registries<br/>Populated with all tasks"]
    Lookup["Lookup by MIXTURE_NAME<br/>seqio.get_mixture_or_task()"]
    Dataset["tf.data.Dataset<br/>Training batches"]
    
    CLI --> Main
    Main --> Import
    Import --> Registry
    Registry --> Lookup
    Lookup --> Dataset
```

**Usage Example:**

```bash
python -m t5.models.mesh_transformer_main \
  --module_import="byt5.tasks" \
  --module_import="byt5.sigmorphon" \
  --gin_param="MIXTURE_NAME = 'byt5_xnli_zeroshot'"
```

The `--module_import` flag executes the task registration code, populating the registries. The `MIXTURE_NAME` gin parameter specifies which mixture to use for training/evaluation.

**Sources:** [byt5/tasks.py:1-665](), Diagram 3 from high-level architecture

## Data Source Types

The pipeline uses three primary data source types:

### seqio.TfdsDataSource

Used for TensorFlow Datasets (TFDS) integration:

```python
source=seqio.TfdsDataSource(
    tfds_name="xnli:1.1.0",
    splits=["validation", "test"]
)
```

**Used by:** Most tasks including XNLI, PAWS-X, TyDiQA, SQuAD, WikiAnn, WMT [byt5/tasks.py:107-108]()

### seqio.TextLineDataSource

Used for TSV/text file data:

```python
source=seqio.TextLineDataSource(
    split_to_filepattern={
        'train': f'{data_dir}/train/{lang}_train.tsv',
        'validation': f'{data_dir}/dev/{lang}_dev.tsv',
        'test': f'{data_dir}/test/{lang}_test.tsv'
    }
)
```

**Used by:** SIGMORPHON tasks [byt5/sigmorphon.py:106-110]()

### seqio.FunctionDataSource

Used for custom dataset generation:

```python
source=seqio.FunctionDataSource(
    dataset_fn=utils.xquad_all_langs_dataset_fn,
    splits=["test"]
)
```

**Used by:** All-languages aggregation tasks [byt5/tasks.py:375-376](), [byt5/tasks.py:209-211]()

**Sources:** [byt5/tasks.py:107-108](), [byt5/sigmorphon.py:106-110](), [byt5/tasks.py:375-376]()

---

