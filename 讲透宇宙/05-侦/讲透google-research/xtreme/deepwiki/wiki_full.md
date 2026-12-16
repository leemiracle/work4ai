# Page: XTREME Benchmark Overview

# XTREME Benchmark Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluate.py](evaluate.py)
- [scripts/train_pawsx.sh](scripts/train_pawsx.sh)
- [third_party/run_tag.py](third_party/run_tag.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the XTREME (Cross-lingual TRansfer Evaluation of Multilingual Encoders) benchmark repository. It explains the benchmark's purpose, the nine tasks it encompasses, the evaluation methodology, and the overall system architecture. This page serves as the entry point for understanding how XTREME evaluates multilingual models through zero-shot cross-lingual transfer.

For detailed information about specific components:
- For environment setup and data acquisition, see [Getting Started](#2)
- For individual task details, see [Tasks and Task Types](#3)
- For model training procedures, see [Model Architectures and Training](#4)
- For evaluation mechanics, see [Evaluation System](#5)

**Sources:** [README.md:1-26](), [evaluate.py:1-366]()

## What is XTREME?

XTREME is a massively multilingual benchmark designed to evaluate the cross-lingual generalization capability of pre-trained multilingual encoders. The benchmark covers **40 typologically diverse languages** spanning 12 language families and includes **9 tasks** that require reasoning about different levels of syntax and semantics.

The benchmark operates on a **zero-shot cross-lingual transfer** paradigm: models are fine-tuned on English training data and then evaluated on test data in up to 40 other languages, with no additional training on target languages. This design tests whether multilingual representations learned during pre-training can generalize across languages without language-specific supervision.

**Sources:** [README.md:14-25]()

### XTREME Variants

The repository supports two benchmark versions:

| Version | Task Count | Key Differences |
|---------|-----------|-----------------|
| **XTREME** | 9 tasks | Original benchmark with PAWS-X and BUCC2018 |
| **XTREME-R** | 9 tasks | Replaces PAWS-X and BUCC with XCOPA, LAReQA, and Mewsli-X; adds languages |

**Sources:** [evaluate.py:118-138]()

## Task Taxonomy

XTREME organizes its nine tasks into four categories, each testing different linguistic capabilities:

```mermaid
graph TB
    XTREME["XTREME Benchmark"]
    
    subgraph Classification["Classification Tasks"]
        XNLI["XNLI<br/>Natural Language Inference<br/>15 languages"]
        PAWSX["PAWS-X<br/>Paraphrase Detection<br/>7 languages"]
        XCOPA["XCOPA<br/>Causal Reasoning<br/>11 languages"]
    end
    
    subgraph Tagging["Sequence Tagging"]
        UDPOS["UD-POS<br/>Part-of-Speech Tagging<br/>33 languages"]
        PANX["PAN-X<br/>Named Entity Recognition<br/>40 languages"]
    end
    
    subgraph QA["Question Answering"]
        XQUAD["XQuAD<br/>11 languages"]
        MLQA["MLQA<br/>7 languages"]
        TYDIQA["TyDiQA-GoldP<br/>9 languages"]
    end
    
    subgraph Retrieval["Retrieval Tasks"]
        BUCC["BUCC2018<br/>Bitext Mining<br/>4 languages"]
        TATOEBA["Tatoeba<br/>Sentence Retrieval<br/>36 languages"]
        LAREQA["LAReQA<br/>Question Answering Retrieval"]
        MEWSLIX["Mewsli-X<br/>Entity Linking<br/>11 languages"]
    end
    
    XTREME --> Classification
    XTREME --> Tagging
    XTREME --> QA
    XTREME --> Retrieval
```

**Task Distribution by Version:**

| Task Category | XTREME Tasks | XTREME-R Tasks |
|--------------|--------------|----------------|
| Classification | XNLI, PAWS-X | XNLI, XCOPA |
| Tagging | UD-POS, PAN-X | UD-POS, PAN-X (extended) |
| Question Answering | XQuAD, MLQA, TyDiQA | XQuAD (extended), MLQA, TyDiQA |
| Retrieval | BUCC2018, Tatoeba | Tatoeba (extended), LAReQA, Mewsli-X |

**Sources:** [evaluate.py:118-176](), [README.md:19-25]()

## Evaluation Metrics by Task Type

Each task type uses appropriate metrics for its linguistic phenomena:

```mermaid
graph LR
    subgraph Metrics["Evaluation Metrics"]
        ACC["accuracy()<br/>Classification tasks"]
        F1["f1()<br/>Tagging + BUCC"]
        SQUAD["squad_em_f1()<br/>XQuAD, TyDiQA"]
        MLQA_F["mlqa_em_f1()<br/>MLQA"]
        MEWS["mewslix_map20()<br/>Mewsli-X"]
        BUCC_F["bucc_f1()<br/>BUCC2018"]
    end
    
    subgraph Tasks["Task Mapping"]
        CLASS["XNLI, PAWS-X, XCOPA"]
        TAG["UD-POS, PAN-X"]
        QA1["XQuAD, TyDiQA"]
        QA2["MLQA"]
        RET1["Mewsli-X"]
        RET2["BUCC2018"]
        RET3["Tatoeba"]
    end
    
    CLASS --> ACC
    TAG --> F1
    QA1 --> SQUAD
    QA2 --> MLQA_F
    RET1 --> MEWS
    RET2 --> BUCC_F
    RET3 --> ACC
```

**Metric Functions:** The `METRIC_FUNCTION` dictionary maps each task to its evaluation function:

**Sources:** [evaluate.py:200-212](), [evaluate.py:74-116]()

## Zero-Shot Cross-Lingual Transfer Architecture

The XTREME evaluation paradigm follows a strict zero-shot transfer protocol:

```mermaid
graph TB
    subgraph Training["Training Phase (English Only)"]
        TRAIN_DATA["English Training Data<br/>SQuAD, MNLI, etc."]
        PRETRAIN["Pre-trained Multilingual Model<br/>bert-base-multilingual-cased<br/>xlm-mlm-100-1280<br/>xlm-roberta-large"]
        FINETUNE["Fine-tuning Scripts<br/>run_classify.py<br/>run_tag.py<br/>run_qa.py"]
        
        PRETRAIN --> FINETUNE
        TRAIN_DATA --> FINETUNE
    end
    
    subgraph Evaluation["Evaluation Phase (40 Languages)"]
        TEST_LANGS["Test Data in 40 Languages<br/>ar, bg, de, el, es, fr, hi, ...]
        FINETUNED["Fine-tuned Model<br/>(trained on English only)"]
        PREDICT["Zero-shot Prediction<br/>No target language training"]
        
        FINETUNED --> PREDICT
        TEST_LANGS --> PREDICT
    end
    
    FINETUNE --> FINETUNED
    
    subgraph Scoring["Benchmark Scoring"]
        TASK_EVAL["evaluate_one_task()<br/>Per-language metrics"]
        AGG["evaluate()<br/>Cross-language averaging"]
        XTREME_SCORE["XTREME Score<br/>Average across task groups"]
        
        PREDICT --> TASK_EVAL
        TASK_EVAL --> AGG
        AGG --> XTREME_SCORE
    end
```

**Key Principle:** Models are **never** trained on target language data. All cross-lingual transfer happens through the multilingual representations learned during pre-training.

**Sources:** [README.md:44-46](), [evaluate.py:248-321]()

## System Architecture: Code-Level View

This diagram maps the natural language concepts to actual code entities in the repository:

```mermaid
graph TB
    subgraph DataLayer["Data Layer"]
        download["download_data.sh<br/>Script: downloads 14 datasets"]
        preprocess["utils_preprocess.py<br/>Tokenization & formatting"]
        processors["Data Processors<br/>RetrievalSquadProcessor<br/>WikiELProcessor"]
    end
    
    subgraph TrainingLayer["Training Layer"]
        run_classify["third_party/run_classify.py<br/>XNLI, PAWS-X, XCOPA"]
        run_tag["third_party/run_tag.py<br/>UD-POS, PAN-X"]
        run_qa["third_party/run_qa.py<br/>XQuAD, MLQA, TyDiQA"]
        run_ret_qa["third_party/run_retrieval_qa.py<br/>LAReQA"]
        run_ret_el["third_party/run_retrieval_el.py<br/>Mewsli-X"]
    end
    
    subgraph ModelLayer["Model Layer"]
        MODEL_CLASSES["MODEL_CLASSES dict<br/>Maps model_type to:<br/>(Config, Model, Tokenizer)"]
        bert["BertForTokenClassification<br/>BertForSequenceClassification<br/>BertForQuestionAnswering"]
        xlm["XLMForTokenClassification<br/>etc."]
        xlmr["XLMRobertaForTokenClassification<br/>etc."]
        bert_ret["BertForRetrieval<br/>XLMRobertaForRetrieval"]
    end
    
    subgraph EvalLayer["Evaluation Layer"]
        eval_ret["evaluate_retrieval.py<br/>Embedding extraction & search"]
        evaluate["evaluate.py<br/>Main evaluation script"]
        eval_one["evaluate_one_task()<br/>Single task evaluation"]
        READER["READER_FUNCTION dict<br/>read_label()<br/>read_tag()<br/>read_squad()"]
        METRIC["METRIC_FUNCTION dict<br/>accuracy()<br/>f1()<br/>squad_em_f1()"]
    end
    
    download --> preprocess
    preprocess --> processors
    
    processors --> run_classify
    processors --> run_tag
    processors --> run_qa
    processors --> run_ret_qa
    processors --> run_ret_el
    
    MODEL_CLASSES --> bert
    MODEL_CLASSES --> xlm
    MODEL_CLASSES --> xlmr
    MODEL_CLASSES --> bert_ret
    
    run_classify --> bert
    run_tag --> xlm
    run_qa --> xlmr
    run_ret_qa --> bert_ret
    run_ret_el --> bert_ret
    
    bert --> eval_ret
    bert_ret --> eval_ret
    eval_ret --> evaluate
    bert --> evaluate
    
    evaluate --> eval_one
    eval_one --> READER
    eval_one --> METRIC
```

**Sources:** [evaluate.py:185-212](), [third_party/run_tag.py:64-68]()

## Task-to-Metric Mapping

The evaluation system uses two key dictionaries to route tasks to their readers and metrics:

**File Reading Functions (`READER_FUNCTION`):**

| Task | Reader Function | Data Format |
|------|----------------|-------------|
| `pawsx`, `xnli`, `tatoeba` | `read_label()` | Label per line |
| `panx`, `udpos` | `read_tag()` | CoNLL-style sequence labels |
| `xquad`, `mlqa`, `tydiqa`, `mewslix` | `read_squad()` | JSON (SQuAD format) |
| `bucc2018` | `read_label()` | Tab-separated pairs |
| `xcopa` | `read_xcopa()` | JSONL with label field |

**Metric Functions (`METRIC_FUNCTION`):**

| Task | Metric Function | Primary Metric |
|------|----------------|----------------|
| `pawsx`, `xnli`, `xcopa`, `tatoeba` | `accuracy()` | Accuracy |
| `panx`, `udpos` | `f1()` | Token-level F1 (seqeval) |
| `bucc2018` | `bucc_f1()` | Pair-level F1 |
| `xquad`, `tydiqa` | `squad_em_f1()` | EM + F1 |
| `mlqa` | `mlqa_em_f1()` | Language-specific EM + F1 |
| `mewslix` | `mewslix_map20()` | mAP@20 |

**Sources:** [evaluate.py:185-212]()

## Benchmark Score Calculation

The final XTREME score is computed through a hierarchical aggregation process:

```mermaid
graph TB
    subgraph PerLanguage["Per-Language Evaluation"]
        FILES["test-{lang}.tsv/json files<br/>One per language per task"]
        eval_one["evaluate_one_task()<br/>language-specific metric"]
        lang_scores["Per-language scores<br/>e.g., accuracy[ar]=85.2"]
    end
    
    subgraph PerTask["Per-Task Aggregation"]
        avg_metric["avg_metric calculation<br/>Average across languages"]
        task_score["Task score<br/>e.g., xnli: 73.4"]
    end
    
    subgraph TaskGroup["Task Group Aggregation"]
        classification_avg["Classification group<br/>Average of XNLI, PAWS-X"]
        tagging_avg["Tagging group<br/>Average of UD-POS, PAN-X"]
        qa_avg["QA group<br/>Average of XQuAD, MLQA, TyDiQA"]
        retrieval_avg["Retrieval group<br/>Average of BUCC, Tatoeba"]
    end
    
    subgraph Final["Final Score"]
        overall["XTREME overall score<br/>Average of 4 group scores"]
    end
    
    FILES --> eval_one
    eval_one --> lang_scores
    lang_scores --> avg_metric
    avg_metric --> task_score
    
    task_score --> classification_avg
    task_score --> tagging_avg
    task_score --> qa_avg
    task_score --> retrieval_avg
    
    classification_avg --> overall
    tagging_avg --> overall
    qa_avg --> overall
    retrieval_avg --> overall
```

**Score Calculation Logic:**

1. **Per-language evaluation**: `evaluate_one_task()` computes metrics for each language in each task
2. **Task averaging**: Average metric across all languages for that task (lines 286-297)
3. **Group averaging**: Average task scores within each group (classification, tagging, QA, retrieval) (lines 316-319)
4. **Overall score**: Average of the four group scores (lines 312-313)

For QA tasks, the `avg_metric` is `(avg_exact_match + avg_f1) / 2`. For other tasks, it's the primary metric (F1 for tagging, accuracy for classification).

**Sources:** [evaluate.py:248-321](), [evaluate.py:286-297]()

## Supported Model Architectures

XTREME supports three families of multilingual pre-trained models through the `MODEL_CLASSES` abstraction:

```mermaid
graph TB
    subgraph ModelAbstraction["MODEL_CLASSES Dictionary"]
        bert_entry["'bert': (BertConfig,<br/>BertForTokenClassification,<br/>BertTokenizer)"]
        xlm_entry["'xlm': (XLMConfig,<br/>XLMForTokenClassification,<br/>XLMTokenizer)"]
        xlmr_entry["'xlmr': (XLMRobertaConfig,<br/>XLMRobertaForTokenClassification,<br/>XLMRobertaTokenizer)"]
    end
    
    subgraph ConcreteModels["Concrete Model Instances"]
        bert_model["bert-base-multilingual-cased<br/>104 languages"]
        xlm_model["xlm-mlm-100-1280<br/>xlm-mlm-tlm-xnli15-1024<br/>100 languages"]
        xlmr_model["xlm-roberta-base<br/>xlm-roberta-large<br/>100 languages"]
    end
    
    subgraph TaskAdaptation["Task-Specific Heads"]
        token_class["ForTokenClassification<br/>UD-POS, PAN-X"]
        seq_class["ForSequenceClassification<br/>XNLI, PAWS-X, XCOPA"]
        qa_head["ForQuestionAnswering<br/>XQuAD, MLQA, TyDiQA"]
        retrieval_head["ForRetrieval<br/>LAReQA, Mewsli-X"]
    end
    
    bert_entry --> bert_model
    xlm_entry --> xlm_model
    xlmr_entry --> xlmr_model
    
    bert_model --> token_class
    bert_model --> seq_class
    bert_model --> qa_head
    bert_model --> retrieval_head
    
    xlm_model --> token_class
    xlm_model --> seq_class
    xlm_model --> qa_head
    
    xlmr_model --> token_class
    xlmr_model --> seq_class
    xlmr_model --> qa_head
    xlmr_model --> retrieval_head
```

**Model-Specific Configurations:**

| Model Family | Tokenization | Special Features | Supported Tasks |
|-------------|--------------|------------------|-----------------|
| BERT | `BertTokenizer`, case-sensitive, uses `token_type_ids` | Standard BERT architecture | All tasks |
| XLM | `XLMTokenizer`, optional lowercasing, uses `lang_ids` | Language embeddings via `lang2id` | All except retrieval |
| XLM-RoBERTa | `XLMRobertaTokenizer`, requires lowercasing, no `token_type_ids` | RoBERTa architecture | All tasks |

**Sources:** [third_party/run_tag.py:64-68](), [scripts/train_pawsx.sh:30-37]()

## Evaluation Entry Point

The main evaluation workflow is orchestrated by the `evaluate()` function:

**Function Signature:**
```python
def evaluate(prediction_folder, label_folder, xtreme_version, verbose=False)
```

**Parameters:**
- `prediction_folder`: Directory containing predictions organized as `{task}/test-{lang}.{ext}`
- `label_folder`: Directory containing ground truth labels in same structure
- `xtreme_version`: Either `'xtreme'` or `'xtreme-r'`
- `verbose`: Whether to print per-task results

**Return Values:**
- `overall_scores`: Dictionary with group-level and overall scores
- `detailed_scores`: Dictionary with per-task, per-language, and averaged scores

**Execution Flow:**

1. Load task-to-language mappings based on `xtreme_version` (lines 265-266)
2. For each task with available predictions:
   - For each language in that task:
     - Call `evaluate_one_task()` with prediction and label files (lines 281-282)
     - Store per-language metrics (line 284)
   - Compute language-averaged metrics (lines 286-289)
   - Determine primary metric (lines 290-297)
3. Compute group-level averages (lines 316-319)
4. Compute overall XTREME score if all tasks present (lines 311-313)

**Sources:** [evaluate.py:248-321](), [evaluate.py:215-236]()

## Command-Line Usage

The evaluation script can be invoked from the command line:

```bash
python evaluate.py \
  --prediction_folder <path_to_predictions> \
  --label_folder <path_to_labels> \
  --xtreme_version {xtreme|xtreme-r} \
  --output_file <output_json> \
  --verbose
```

**Expected Directory Structure:**

```
prediction_folder/
├── xnli/
│   ├── test-ar.tsv
│   ├── test-bg.tsv
│   └── ...
├── pawsx/
│   ├── test-de.tsv
│   └── ...
├── xquad/
│   ├── test-en.json
│   └── ...
└── ...
```

**Output:** The script writes a JSON file containing both group scores and detailed per-task scores.

**Sources:** [evaluate.py:324-366](), [README.md:99-108]()

## Language Coverage

XTREME covers 40 languages with varying coverage across tasks:

**Language Distribution:**

- **Classification**: 7-15 languages per task
- **Tagging**: 33-40 languages per task  
- **Question Answering**: 7-11 languages per task
- **Retrieval**: 4-36 languages per task

**Language Families Represented:**
- Afro-Asiatic (ar, he)
- Austro-Asiatic (vi)
- Austronesian (id, jv, ms, tl)
- Dravidian (ml, ta, te)
- Indo-European (af, bn, bg, de, el, en, es, et, fa, fr, hi, it, mr, nl, pt, ru, ur)
- Japonic (ja)
- Kartvelian (ka)
- Kra-Dai (th)
- Niger-Congo (sw, yo)
- Sino-Tibetan (my, zh)
- Turkic (kk, tr)
- Uralic (et, fi, hu)
- Isolates (eu [Basque], ko [Korean])

**Sources:** [evaluate.py:141-176](), [README.md:23-25]()

## Training and Evaluation Workflow Summary

The complete XTREME pipeline from setup to evaluation:

```mermaid
graph LR
    setup["1. Environment Setup<br/>install_tools.sh"]
    download["2. Data Download<br/>download_data.sh"]
    preprocess["3. Preprocessing<br/>utils_preprocess.py"]
    train["4. Training<br/>train.sh scripts"]
    predict["5. Prediction<br/>--do_predict flag"]
    evaluate_step["6. Evaluation<br/>evaluate.py"]
    
    setup --> download
    download --> preprocess
    preprocess --> train
    train --> predict
    predict --> evaluate_step
```

**Phases:**

1. **Setup**: Install dependencies (transformers, seqeval, language-specific tokenizers)
2. **Data**: Download and preprocess 14 datasets into standardized formats
3. **Training**: Fine-tune multilingual models on English data only
4. **Prediction**: Generate predictions on test sets in all target languages
5. **Evaluation**: Compute per-task metrics and aggregate into XTREME score

For detailed information on each phase, see the respective sections: [Getting Started](#2) for setup and data, [Model Architectures and Training](#4) for training, and [Evaluation System](#5) for evaluation.

**Sources:** [README.md:27-97](), [evaluate.py:1-366]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install_tools.sh](install_tools.sh)
- [scripts/download_data.sh](scripts/download_data.sh)

</details>



This document provides an overview of the initial setup process for the XTREME benchmark repository. It covers the complete workflow from environment installation through data acquisition and preprocessing, preparing your system to run training and evaluation scripts.

For detailed documentation of specific setup components, see:
- **Environment Setup**: [Environment Setup](#2.1) for comprehensive `install_tools.sh` documentation
- **Data Acquisition**: [Data Acquisition](#2.2) for detailed `download_data.sh` documentation  
- **Data Preprocessing**: [Data Preprocessing](#2.3) for `utils_preprocess.py` documentation

## Overview

The XTREME setup process consists of three sequential stages that prepare your environment and data for benchmark evaluation. Each stage must complete successfully before proceeding to the next.

### Setup Workflow

```mermaid
graph LR
    START["Repository Clone"]
    INSTALL["install_tools.sh<br/>Environment Setup"]
    DOWNLOAD["scripts/download_data.sh<br/>Data Acquisition"]
    PREPROCESS["utils_preprocess.py<br/>Data Preprocessing"]
    READY["Ready for Training"]
    
    START --> INSTALL
    INSTALL --> DOWNLOAD
    DOWNLOAD --> PREPROCESS
    PREPROCESS --> READY
```

**Workflow Description:**

| Stage | Script | Duration | Output |
|-------|--------|----------|--------|
| Environment | `install_tools.sh` | 10-15 min | Conda environment `xtreme` with dependencies |
| Data Download | `scripts/download_data.sh` | 20-30 min | Raw datasets in `download/` directory |
| Preprocessing | `utils_preprocess.py` | 5-10 min | Task-formatted data ready for training |

Sources: [install_tools.sh:1-54](), [scripts/download_data.sh:1-313]()

## Prerequisites

Before beginning setup, ensure your system meets these requirements:

- **Operating System**: Linux or macOS
- **Python**: 3.6 or higher (managed via conda)
- **Conda**: Anaconda or Miniconda installed
- **Disk Space**: ~10 GB for downloaded datasets and processed data
- **Network**: Stable internet connection for downloading datasets
- **Build Tools**: For compiling KyTea tokenizer (gcc, make, autotools)

## Quick Start

Execute these commands in sequence from the repository root:

```bash
# Clone repository
git clone https://github.com/google-research/xtreme
cd xtreme

# Stage 1: Install dependencies and create environment
bash install_tools.sh

# Stage 2: Activate environment and download datasets
conda activate xtreme
bash scripts/download_data.sh

# Stage 3: Preprocessing (integrated into download_data.sh)
# Preprocessing runs automatically during download for each dataset
```

**Note**: The PAN-X dataset requires manual download. See [Data Acquisition](#2.2) for instructions.

Sources: [install_tools.sh:22-31](), [scripts/download_data.sh:16-18]()

## Setup Components and Dependencies

The following diagram shows the relationship between setup scripts, their dependencies, and outputs:

```mermaid
graph TB
    subgraph "install_tools.sh"
        CONDA_ENV["conda environment 'xtreme'<br/>conda-env.txt"]
        TRANSFORMERS["huggingface/transformers<br/>commit: cefd51c"]
        PYTHON_DEPS["Python packages:<br/>seqeval, tensorboardx"]
        TOKENIZERS["Language tokenizers:<br/>sacremoses, pythainlp<br/>jieba, kytea"]
    end
    
    subgraph "scripts/download_data.sh"
        DL_FUNCS["Download functions:<br/>download_xnli()<br/>download_pawsx()<br/>download_squad()<br/>download_xquad()<br/>download_mlqa()<br/>download_tydiqa()<br/>download_udpos()<br/>download_panx()<br/>download_tatoeba()<br/>download_bucc18()<br/>download_xcopa()<br/>download_siqa()<br/>download_mewslix()<br/>download_lareqa()"]
    end
    
    subgraph "Output Directory Structure"
        DOWNLOAD_DIR["download/<br/>Root data directory"]
        TASK_DIRS["Task subdirectories:<br/>xnli/, pawsx/, squad/<br/>xquad/, mlqa/, tydiqa/<br/>udpos/, panx/, tatoeba/<br/>bucc2018/, xcopa/, siqa/<br/>mewslix/, lareqa/"]
    end
    
    subgraph "utils_preprocess.py"
        PREPROC["Called by download functions<br/>Task-specific preprocessing"]
    end
    
    CONDA_ENV --> TRANSFORMERS
    TRANSFORMERS --> PYTHON_DEPS
    PYTHON_DEPS --> TOKENIZERS
    
    TOKENIZERS --> DL_FUNCS
    DL_FUNCS --> DOWNLOAD_DIR
    DOWNLOAD_DIR --> TASK_DIRS
    
    DL_FUNCS --> PREPROC
    PREPROC --> TASK_DIRS
```

Sources: [install_tools.sh:23-53](), [scripts/download_data.sh:20-313]()

## Directory Structure Created

After successful setup, your repository will have the following structure:

```
xtreme/
├── third_party/              # Created by install_tools.sh
│   ├── transformers/         # Hugging Face library
│   └── kytea/               # Japanese tokenizer
└── download/                # Created by download_data.sh
    ├── download.log         # Success/failure log
    ├── xnli/               # XNLI classification data
    ├── pawsx/              # PAWS-X paraphrase data
    ├── squad/              # SQuAD training data
    ├── xquad/              # XQuAD evaluation data
    ├── mlqa/               # MLQA evaluation data
    ├── tydiqa/             # TyDiQA evaluation data
    ├── udpos/              # UD-POS tagging data
    ├── panx/               # PAN-X NER data
    ├── tatoeba/            # Tatoeba retrieval data
    ├── bucc2018/           # BUCC bitext mining data
    ├── xcopa/              # XCOPA causal reasoning data
    ├── siqa/               # SIQA pretraining data
    ├── mewslix/            # Mewsli-X entity linking data
    └── lareqa/             # LAReQA retrieval QA data
```

Each task directory contains splits: `train`, `dev` (development), and `test` where applicable. Training data is typically English-only for zero-shot evaluation scenarios.

Sources: [install_tools.sh:18-20](), [scripts/download_data.sh:16-18]()

## Dataset Download and Preprocessing Integration

The XTREME setup integrates download and preprocessing in a single pass. Each dataset function follows this pattern:

```mermaid
graph TB
    FUNC_START["download_<task>() function"]
    DOWNLOAD["Download raw data<br/>wget/curl/svn"]
    EXTRACT["Extract archives<br/>unzip/tar"]
    PREPROCESS["utils_preprocess.py --task <task>"]
    CLEANUP["Remove temporary files"]
    LOG["Log success to download.log"]
    
    FUNC_START --> DOWNLOAD
    DOWNLOAD --> EXTRACT
    EXTRACT --> PREPROCESS
    PREPROCESS --> CLEANUP
    CLEANUP --> LOG
```

**Example Flow for XNLI** [scripts/download_data.sh:21-41]():

1. `download_xnli()` creates temporary directory `download/xnli-tmp/`
2. Downloads `XNLI-MT-1.0.zip` and `XNLI-1.0.zip` from Facebook
3. Extracts archives
4. Calls `utils_preprocess.py --task xnli` for format conversion
5. Moves processed data to `download/xnli/`
6. Removes temporary directory
7. Logs "Successfully downloaded data at download/xnli"

This integrated approach ensures data is immediately usable after the download script completes.

Sources: [scripts/download_data.sh:21-41]()

## Special Cases and Manual Steps

### PAN-X Manual Download

The PAN-X dataset requires manual download due to licensing restrictions [scripts/download_data.sh:115-137]():

1. Visit: https://www.amazon.com/clouddrive/share/d3KGCRCIYwhKJF0H3eWA26hjg2ZCRhjpEQtDL70FSBN
2. Download `AmazonPhotos.zip`
3. Save to `download/AmazonPhotos.zip`
4. Re-run `bash scripts/download_data.sh`

The script detects the file's presence and automatically extracts and processes it.

### Mewsli-X Extended Download

Mewsli-X download takes 5-10 minutes and creates a temporary conda environment [scripts/download_data.sh:248-283]():

- Uses `svn export` to fetch extraction scripts from google-research repository
- Creates dedicated `mewsli_env` conda environment
- Runs entity linking dataset extraction pipeline
- Cleans up temporary environment after completion

### Conda Activation Issues

If `conda activate` fails during `install_tools.sh` or Mewsli-X download, uncomment these lines to initialize conda properly [install_tools.sh:26-29]():

```bash
CONDA_PATH=$(conda info | grep -i 'base environment' | awk '{print $4}')
source $CONDA_PATH/etc/profile.d/conda.sh
```

Sources: [scripts/download_data.sh:115-137](), [scripts/download_data.sh:248-283](), [install_tools.sh:26-29]()

## Verification

After completing all setup stages, verify successful installation:

### Environment Verification

```bash
conda activate xtreme
python -c "import transformers; print(transformers.__version__)"
python -c "import seqeval; import tensorboardx"
python -c "import sacremoses; import jieba; import pythainlp"
```

Expected: No errors, transformers version printed.

### Data Verification

```bash
cat download/download.log
```

Expected output should include success messages for each dataset:

```
Successfully downloaded data at download/xnli
Successfully downloaded data at download/pawsx
Successfully downloaded data at download/tatoeba
Successfully downloaded data at download/bucc2018
Successfully downloaded data at download/squad
Successfully downloaded data at download/xquad
Successfully downloaded data at download/mlqa
Successfully downloaded data at download/tydiqa
Successfully downloaded data at download/udpos
Successfully downloaded data at download/panx
Successfully downloaded data at download/xcopa
Successfully downloaded data at download/siqa
Successfully downloaded data at download/mewslix
Successfully downloaded data at download/lareqa
```

### Directory Size Check

```bash
du -sh download/
```

Expected: ~10 GB total size across all datasets.

Sources: [scripts/download_data.sh:40](), [scripts/download_data.sh:53](), [scripts/download_data.sh:282]()

## Next Steps

After successful setup, you can proceed to:

1. **Training Models**: See task-specific training documentation
   - [LAReQA](#3.1.1) for retrieval question answering
   - [Mewsli-X](#3.1.2) for entity linking
   - [Question Answering Tasks](#3.2) for XQuAD/MLQA/TyDiQA
   - [Classification Tasks](#3.3) for XNLI/PAWS-X/XCOPA
   - [Sequence Tagging Tasks](#3.4) for UD-POS/PAN-X

2. **Model Architecture Selection**: Review [Supported Model Architectures](#4.1) for choosing between BERT, XLM, and XLM-RoBERTa

3. **Understanding Training Scripts**: See [Model Architectures and Training](#4) for training pipeline documentation

4. **Evaluation**: See [Evaluation System](#5) for running benchmark evaluation

## Troubleshooting Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `conda: command not found` | Conda not installed or not in PATH | Install Anaconda/Miniconda, ensure it's in PATH |
| KyTea compilation fails | Missing build tools | Install gcc, make, autotools: `apt-get install build-essential autoconf` |
| Download timeouts | Network issues | Re-run `scripts/download_data.sh` - it skips completed downloads |
| "PAN-X not downloaded" | Manual download required | Follow PAN-X manual download instructions above |
| Transformers import error | Wrong version installed | Verify commit hash `cefd51c50cc08be8146c1151544495968ce8f2ad` in `third_party/transformers` |

Sources: [install_tools.sh:49-53](), [scripts/download_data.sh:134-136]()

---

**Summary**: This page provides the complete setup workflow for XTREME. The three-stage process (environment, download, preprocess) prepares your system for running cross-lingual benchmark experiments. For detailed documentation of each stage, refer to the child pages [Environment Setup](#2.1), [Data Acquisition](#2.2), and [Data Preprocessing](#2.3).

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install_tools.sh](install_tools.sh)

</details>



## Purpose and Scope

This document details the environment setup process for the XTREME benchmark repository. It covers the execution of the `install_tools.sh` script, which creates the conda environment, installs Python dependencies, and configures language-specific tokenizers required for multilingual model training and evaluation.

For information about obtaining datasets after environment setup, see [Data Acquisition](#2.2). For preprocessing operations that use these installed tools, see [Data Preprocessing](#2.3).

## Overview

The XTREME environment setup follows a sequential installation process managed by [install_tools.sh:1-54](). The script creates an isolated conda environment, installs the Hugging Face Transformers library from a pinned commit, adds evaluation and visualization utilities, and configures tokenizers for multiple languages including Thai, Chinese, and Japanese.

**Sources:** [install_tools.sh:1-54]()

## Installation Workflow

```mermaid
flowchart TB
    START["Execute install_tools.sh"]
    
    REPO["Set REPO=$PWD<br/>Set LIB=$REPO/third_party"]
    MKDIR["Create third_party/ directory"]
    
    CONDA["conda create --name xtreme<br/>--file conda-env.txt"]
    INIT["conda init bash"]
    ACTIVATE["conda activate xtreme"]
    
    CLONE["Clone huggingface/transformers<br/>to third_party/transformers"]
    CHECKOUT["git checkout cefd51c50cc08be8146c1151544495968ce8f2ad"]
    PIP_TRANS["pip install .<br/>Install transformers"]
    
    EVAL["pip install seqeval"]
    BOARD["pip install tensorboardx"]
    
    MOSES["pip install sacremoses"]
    THAI["pip install pythainlp"]
    JIEBA["pip install jieba"]
    
    KYTEA_CLONE["Clone kytea from neubig/kytea"]
    KYTEA_BUILD["autoreconf -i<br/>./configure --prefix=$CONDA_PREFIX<br/>make && make install"]
    KYTEA_PIP["pip install kytea"]
    
    DONE["Environment Ready"]
    
    START --> REPO
    REPO --> MKDIR
    MKDIR --> CONDA
    CONDA --> INIT
    INIT --> ACTIVATE
    
    ACTIVATE --> CLONE
    CLONE --> CHECKOUT
    CHECKOUT --> PIP_TRANS
    
    PIP_TRANS --> EVAL
    EVAL --> BOARD
    
    BOARD --> MOSES
    MOSES --> THAI
    THAI --> JIEBA
    
    JIEBA --> KYTEA_CLONE
    KYTEA_CLONE --> KYTEA_BUILD
    KYTEA_BUILD --> KYTEA_PIP
    
    KYTEA_PIP --> DONE
```

**Installation Workflow Diagram**: This diagram shows the sequential execution flow of `install_tools.sh`, mapping each installation step to its corresponding shell command.

**Sources:** [install_tools.sh:16-54]()

## Directory Structure

The installation process creates the following directory structure:

| Path | Created By | Purpose |
|------|-----------|---------|
| `$REPO/third_party/` | [install_tools.sh:19-20]() | Root directory for external dependencies |
| `$REPO/third_party/transformers/` | [install_tools.sh:35]() | Hugging Face Transformers library clone |
| `$REPO/third_party/kytea/` | [install_tools.sh:49]() | KyTea Japanese tokenizer source |

**Sources:** [install_tools.sh:18-20](), [install_tools.sh:34-39](), [install_tools.sh:49-53]()

## Conda Environment Configuration

The conda environment is created using the `conda-env.txt` file, which specifies base dependencies:

```
conda create --name xtreme --file conda-env.txt
```

The environment name `xtreme` is hardcoded in [install_tools.sh:23](). After creation, the script initializes conda shell integration via `conda init bash` [install_tools.sh:24]() and activates the environment with `conda activate xtreme` [install_tools.sh:31]().

### Troubleshooting Conda Activation

If `conda activate` fails, the script includes commented troubleshooting code:

```bash
# CONDA_PATH=$(conda info | grep -i 'base environment' | awk '{print $4}')
# source $CONDA_PATH/etc/profile.d/conda.sh
```

This alternative approach sources the conda initialization script directly, addressing issues documented in conda/conda#7980.

**Sources:** [install_tools.sh:22-31]()

## Core Python Dependencies

```mermaid
graph TB
    CONDA["conda environment<br/>xtreme"]
    
    TRANS["transformers<br/>cefd51c50cc08be8146c1151544495968ce8f2ad"]
    TRANS_LOC["third_party/transformers/"]
    
    SEQEVAL["seqeval"]
    TENSORBOARD["tensorboardx"]
    
    MOSES["sacremoses"]
    THAI["pythainlp"]
    JIEBA["jieba"]
    KYTEA["kytea"]
    
    CONDA --> TRANS
    TRANS --> TRANS_LOC
    
    CONDA --> SEQEVAL
    CONDA --> TENSORBOARD
    
    CONDA --> MOSES
    CONDA --> THAI
    CONDA --> JIEBA
    CONDA --> KYTEA
    
    SEQEVAL -.-> TAG["Used by: run_tag.py<br/>Sequence tagging evaluation"]
    TENSORBOARD -.-> TRAIN["Used by: Training scripts<br/>Logging and visualization"]
    
    TRANS -.-> ALL["Used by: All training scripts<br/>Model loading and fine-tuning"]
    
    MOSES -.-> TOK_GENERAL["Tokenization:<br/>European languages"]
    THAI -.-> TOK_THAI["Tokenization:<br/>Thai language"]
    JIEBA -.-> TOK_CHINESE["Tokenization:<br/>Chinese language"]
    KYTEA -.-> TOK_JAPANESE["Tokenization:<br/>Japanese language"]
```

**Core Dependencies Diagram**: This diagram maps Python packages to their installation method and usage context within the XTREME codebase.

**Sources:** [install_tools.sh:34-53]()

### Transformers Library Installation

The script installs Transformers from source rather than PyPI:

1. **Clone**: Clones the repository to `third_party/transformers` [install_tools.sh:35]()
2. **Checkout**: Pins to commit `cefd51c50cc08be8146c1151544495968ce8f2ad` [install_tools.sh:37]()
3. **Install**: Executes `pip install .` from the cloned directory [install_tools.sh:38]()

This pinned commit ensures reproducibility across experiments and avoids API changes in newer Transformers versions.

**Sources:** [install_tools.sh:34-39]()

### Evaluation and Monitoring Libraries

| Package | Installation Line | Purpose |
|---------|------------------|---------|
| `seqeval` | [install_tools.sh:41]() | Sequence labeling evaluation for UD-POS and PAN-X tasks |
| `tensorboardx` | [install_tools.sh:42]() | Training metrics logging and visualization |

**Sources:** [install_tools.sh:41-42]()

## Language-Specific Tokenizers

The environment includes tokenizers for languages with special preprocessing requirements:

```mermaid
graph LR
    subgraph "Universal Tokenizer"
        MOSES["sacremoses"]
    end
    
    subgraph "Language-Specific Tokenizers"
        THAI["pythainlp<br/>Thai tokenizer"]
        JIEBA["jieba<br/>Chinese tokenizer"]
        KYTEA["kytea<br/>Japanese tokenizer"]
    end
    
    subgraph "Model Tokenizers"
        BERT["BertTokenizer"]
        XLM["XLMTokenizer"]
        XLMR["XLMRobertaTokenizer"]
    end
    
    MOSES --> BERT
    MOSES --> XLM
    
    THAI --> XLM
    JIEBA --> XLM
    KYTEA --> XLM
    
    MOSES --> XLMR
    THAI --> XLMR
    JIEBA --> XLMR
    KYTEA --> XLMR
```

**Tokenizer Integration Diagram**: This diagram shows how language-specific tokenizers integrate with model tokenizers used in training scripts.

**Sources:** [install_tools.sh:44-53]()

### SacreMoses

Installed via `pip install sacremoses` [install_tools.sh:45](). Provides Moses tokenizer and detokenizer for European languages, used by both `BertTokenizer` and `XLMTokenizer` for standard whitespace-based languages.

### PythaiNLP

Installed via `pip install pythainlp` [install_tools.sh:46](). Handles Thai language tokenization, which requires word boundary detection for a scriptio continua writing system.

### Jieba

Installed via `pip install jieba` [install_tools.sh:47](). Provides Chinese word segmentation for `XLMTokenizer`, which requires explicit word boundaries for Chinese text.

### KyTea

KyTea installation involves multiple steps [install_tools.sh:49-53]():

1. **Clone**: `git clone https://github.com/neubig/kytea.git`
2. **Build**: 
   - `autoreconf -i` - Generate configure script
   - `./configure --prefix=${CONDA_PREFIX}` - Configure with conda environment prefix
   - `make && make install` - Compile and install C++ library
3. **Python Binding**: `pip install kytea`

The `--prefix=${CONDA_PREFIX}` flag ensures the C++ library is installed within the conda environment, making it accessible to the Python binding.

**Sources:** [install_tools.sh:49-53]()

## Environment Variables

The script sets two key environment variables:

| Variable | Value | Line | Purpose |
|----------|-------|------|---------|
| `REPO` | `$PWD` | [install_tools.sh:18]() | Root directory of the XTREME repository |
| `LIB` | `$REPO/third_party` | [install_tools.sh:19]() | Directory for external dependencies |

These variables are used to construct paths for cloning repositories and navigating directories during installation.

**Sources:** [install_tools.sh:18-19]()

## Script Execution Configuration

The script begins with `set -eux` [install_tools.sh:16]():

- `-e`: Exit immediately if any command fails
- `-u`: Treat unset variables as errors
- `-x`: Print each command before execution (for debugging)

This configuration ensures installation failures are caught immediately and provides verbose output for troubleshooting.

**Sources:** [install_tools.sh:16]()

## Verification

After successful execution of `install_tools.sh`, the following should be available:

1. **Conda Environment**: `conda env list` should show `xtreme`
2. **Transformers**: `python -c "import transformers; print(transformers.__version__)"`
3. **Tokenizers**: All language-specific tokenizers should be importable:
   - `python -c "import sacremoses"`
   - `python -c "import pythainlp"`
   - `python -c "import jieba"`
   - `python -c "import Mykytea"`

The environment is now ready for data acquisition (see [Data Acquisition](#2.2)).

**Sources:** [install_tools.sh:1-54]()

---

# Page: Data Acquisition

# Data Acquisition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/download_data.sh](scripts/download_data.sh)

</details>



## Purpose and Scope

This document details the data acquisition system implemented in [scripts/download_data.sh](). The script automates the download of 14 datasets required for the XTREME benchmark from various external sources including Facebook Research, Google Storage, academic repositories, and GitHub. 

For preprocessing of downloaded data, see [Data Preprocessing](#2.3). For environment setup required before running data acquisition, see [Environment Setup](#2.1).

**Sources:** [scripts/download_data.sh:1-313]()

---

## Overview and Architecture

The data acquisition system is implemented as a single bash script that defines 14 specialized download functions, one for each dataset or dataset group. The script executes sequentially, downloading approximately 50+ GB of multilingual data across 40+ languages.

### Download Pipeline Architecture

```mermaid
graph TB
    SCRIPT["download_data.sh<br/>Main orchestrator"]
    
    subgraph "Classification Tasks"
        F_XNLI["download_xnli()"]
        F_PAWSX["download_pawsx()"]
        F_XCOPA["download_xcopa()"]
    end
    
    subgraph "Tagging Tasks"
        F_UDPOS["download_udpos()"]
        F_PANX["download_panx()"]
    end
    
    subgraph "QA Tasks"
        F_SQUAD["download_squad()"]
        F_XQUAD["download_xquad()"]
        F_MLQA["download_mlqa()"]
        F_TYDIQA["download_tydiqa()"]
    end
    
    subgraph "Retrieval Tasks"
        F_TATOEBA["download_tatoeba()"]
        F_BUCC["download_bucc18()"]
        F_MEWSLIX["download_mewslix()"]
        F_LAREQA["download_lareqa()"]
    end
    
    subgraph "Supporting Data"
        F_SIQA["download_siqa()"]
    end
    
    PREPROC["utils_preprocess.py"]
    
    DIR["$REPO/download/<br/>Output directory"]
    
    SCRIPT --> F_XNLI
    SCRIPT --> F_PAWSX
    SCRIPT --> F_XCOPA
    SCRIPT --> F_UDPOS
    SCRIPT --> F_PANX
    SCRIPT --> F_SQUAD
    SCRIPT --> F_XQUAD
    SCRIPT --> F_MLQA
    SCRIPT --> F_TYDIQA
    SCRIPT --> F_TATOEBA
    SCRIPT --> F_BUCC
    SCRIPT --> F_MEWSLIX
    SCRIPT --> F_LAREQA
    SCRIPT --> F_SIQA
    
    F_XNLI --> PREPROC
    F_PAWSX --> PREPROC
    F_XCOPA --> PREPROC
    F_UDPOS --> PREPROC
    F_PANX --> PREPROC
    F_XQUAD --> PREPROC
    F_MLQA --> PREPROC
    F_TYDIQA --> PREPROC
    F_TATOEBA --> PREPROC
    F_MEWSLIX --> PREPROC
    
    PREPROC --> DIR
    F_SQUAD --> DIR
    F_BUCC --> DIR
    F_LAREQA --> DIR
```

Each download function follows a standard pattern: (1) create temporary directory, (2) download from source, (3) extract/transform, (4) optionally call preprocessing, (5) clean up temporary files, (6) log success.

**Sources:** [scripts/download_data.sh:16-313]()

---

## Dataset Catalog

The following table maps each dataset to its download function, primary source, and task type:

| Dataset | Function | Source | Task Type | Languages | Manual Step |
|---------|----------|--------|-----------|-----------|-------------|
| XNLI | `download_xnli()` | Facebook dl.fbaipublicfiles.com | NLI Classification | 15 | No |
| PAWS-X | `download_pawsx()` | Google Storage | Paraphrase Detection | 7 | No |
| UD-POS | `download_udpos()` | LINDAT (UD v2.5, v2.7) | POS Tagging | 38 | No |
| PAN-X | `download_panx()` | Amazon Cloud Drive | Named Entity Recognition | 40 | **Yes** |
| Tatoeba | `download_tatoeba()` | Facebook LASER GitHub | Sentence Retrieval | 36 | No |
| BUCC2018 | `download_bucc18()` | LIMSI comparable.limsi.fr | Bitext Mining | 4 pairs | No |
| SQuAD | `download_squad()` | SQuAD GitHub (rajpurkar) | QA Training Data | 1 (en) | No |
| XQuAD | `download_xquad()` | DeepMind GitHub | Question Answering | 11 | No |
| MLQA | `download_mlqa()` | Facebook dl.fbaipublicfiles.com | Question Answering | 7 | No |
| TyDiQA | `download_tydiqa()` | Google Storage | Question Answering | 9 | No |
| XCOPA | `download_xcopa()` | Facebook + Cambridge GitHub | Causal Reasoning | 11+1 | No |
| SIQA | `download_siqa()` | UW maartensap.github.io | Supporting Data | 1 (en) | No |
| Mewsli-X | `download_mewslix()` | Google Research (via svn) | Entity Linking | 50 | No* |
| LAReQA | `download_lareqa()` | Google Research GitHub | Retrieval QA | 11 | No |

\* Mewsli-X requires creating a dedicated conda environment but is automated.

**Sources:** [scripts/download_data.sh:20-298]()

---

## Data Source Mapping

The following diagram shows the relationship between external data sources, download functions, and output directories:

```mermaid
graph LR
    subgraph "External Sources"
        FB["Facebook<br/>dl.fbaipublicfiles.com"]
        GOOGLE["Google Storage<br/>storage.googleapis.com"]
        GITHUB["GitHub Repositories"]
        LINDAT["LINDAT<br/>lindat.mff.cuni.cz"]
        LIMSI["LIMSI<br/>comparable.limsi.fr"]
        UW["UW<br/>maartensap.github.io"]
        AMAZON["Amazon Cloud Drive<br/>Manual"]
    end
    
    subgraph "Download Functions"
        direction TB
        DL_XNLI["download_xnli"]
        DL_MLQA["download_mlqa"]
        DL_PAWSX["download_pawsx"]
        DL_TYDIQA["download_tydiqa"]
        DL_TATOEBA["download_tatoeba"]
        DL_LAREQA["download_lareqa"]
        DL_XQUAD["download_xquad"]
        DL_MEWSLIX["download_mewslix"]
        DL_UDPOS["download_udpos"]
        DL_BUCC["download_bucc18"]
        DL_SIQA["download_siqa"]
        DL_PANX["download_panx"]
        DL_XCOPA["download_xcopa"]
        DL_SQUAD["download_squad"]
    end
    
    subgraph "Output Directories"
        direction TB
        OUT_XNLI["$DIR/xnli/"]
        OUT_MLQA["$DIR/mlqa/"]
        OUT_PAWSX["$DIR/pawsx/"]
        OUT_TYDIQA["$DIR/tydiqa/"]
        OUT_TATOEBA["$DIR/tatoeba/"]
        OUT_LAREQA["$DIR/lareqa/"]
        OUT_XQUAD["$DIR/xquad/"]
        OUT_MEWSLIX["$DIR/mewslix/"]
        OUT_UDPOS["$DIR/udpos/"]
        OUT_BUCC["$DIR/bucc2018/"]
        OUT_SIQA["$DIR/siqa/"]
        OUT_PANX["$DIR/panx/"]
        OUT_XCOPA["$DIR/xcopa/"]
        OUT_SQUAD["$DIR/squad/"]
    end
    
    FB --> DL_XNLI
    FB --> DL_MLQA
    GOOGLE --> DL_PAWSX
    GOOGLE --> DL_TYDIQA
    GITHUB --> DL_TATOEBA
    GITHUB --> DL_LAREQA
    GITHUB --> DL_XQUAD
    GITHUB --> DL_MEWSLIX
    GITHUB --> DL_SQUAD
    LINDAT --> DL_UDPOS
    LIMSI --> DL_BUCC
    UW --> DL_SIQA
    AMAZON --> DL_PANX
    FB --> DL_XCOPA
    GITHUB --> DL_XCOPA
    
    DL_XNLI --> OUT_XNLI
    DL_MLQA --> OUT_MLQA
    DL_PAWSX --> OUT_PAWSX
    DL_TYDIQA --> OUT_TYDIQA
    DL_TATOEBA --> OUT_TATOEBA
    DL_LAREQA --> OUT_LAREQA
    DL_XQUAD --> OUT_XQUAD
    DL_MEWSLIX --> OUT_MEWSLIX
    DL_UDPOS --> OUT_UDPOS
    DL_BUCC --> OUT_BUCC
    DL_SIQA --> OUT_SIQA
    DL_PANX --> OUT_PANX
    DL_XCOPA --> OUT_XCOPA
    DL_SQUAD --> OUT_SQUAD
```

**Sources:** [scripts/download_data.sh:20-298]()

---

## Download Process by Task Type

### Classification Tasks

#### XNLI (Natural Language Inference)

The `download_xnli()` function downloads two XNLI archives from Facebook Research:
- **XNLI-MT-1.0.zip**: Machine-translated training data
- **XNLI-1.0.zip**: Human-translated development and test sets

```bash
# Key steps
wget https://dl.fbaipublicfiles.com/XNLI/XNLI-MT-1.0.zip
wget https://dl.fbaipublicfiles.com/XNLI/XNLI-1.0.zip
python utils_preprocess.py --task xnli
```

The function creates a temporary directory at `$DIR/xnli-tmp/`, downloads and extracts both archives, calls preprocessing, and removes temporary files.

**Sources:** [scripts/download_data.sh:20-41]()

#### PAWS-X (Paraphrase Adversaries)

The `download_pawsx()` function retrieves PAWS-X data from Google Storage:

```bash
wget https://storage.googleapis.com/paws/pawsx/x-final.tar.gz
tar xzf x-final.tar.gz
python utils_preprocess.py --task pawsx
```

Covers 7 languages with train/dev/test splits in TSV format.

**Sources:** [scripts/download_data.sh:43-54]()

#### XCOPA (Cross-lingual Choice of Plausible Alternatives)

The `download_xcopa()` function combines data from two sources:
1. **English COPA**: From SuperGLUE (Facebook)
2. **Multilingual XCOPA**: From Cambridge GitHub repository

```bash
wget https://dl.fbaipublicfiles.com/glue/superglue/data/v2/COPA.zip
for lang in et ht id it qu sw ta th tr vi zh; do
  wget https://raw.githubusercontent.com/cambridgeltl/xcopa/master/data/${lang}/val.${lang}.jsonl
  wget https://raw.githubusercontent.com/cambridgeltl/xcopa/master/data/${lang}/test.${lang}.jsonl
done
python utils_preprocess.py --task xcopa
```

The function downloads 11 non-English languages plus English baseline, standardizing filenames to `{split}-{lang}.jsonl` format.

**Sources:** [scripts/download_data.sh:216-235]()

---

### Tagging Tasks

#### UD-POS (Universal Dependencies Part-of-Speech)

The `download_udpos()` function is the most complex, handling two UD versions to maintain backward compatibility:
- **UD v2.5**: For original XTREME languages (33 languages)
- **UD v2.7**: For XTREME-R languages (5 additional languages)

```mermaid
graph TB
    MAIN["download_udpos()"]
    HELPER["download_treebank(version)"]
    
    MAIN --> XTREME["download_treebank xtreme"]
    MAIN --> XTREME_R["download_treebank xtreme-r"]
    
    XTREME --> DL25["Download UD v2.5<br/>ud-treebanks-v2.5.tgz"]
    XTREME_R --> DL27["Download UD v2.7<br/>ud-treebanks-v2.7.tgz"]
    
    DL25 --> LANGS25["Extract 33 languages:<br/>af ar bg de el en es et eu fa fi<br/>fr he hi hu id it ja kk ko mr nl<br/>pt ru ta te th tl tr ur vi yo zh"]
    DL27 --> LANGS27["Extract 5 languages:<br/>lt pl uk wo ro"]
    
    LANGS25 --> CONVERT["conllu_to_conll.py<br/>Convert .conllu to .conll"]
    LANGS27 --> CONVERT
    
    CONVERT --> PREPROC["utils_preprocess.py<br/>--task udpos"]
```

The helper function `download_treebank()` accepts a version parameter and:
1. Downloads the appropriate UD treebank archive from LINDAT
2. Extracts `.conllu` files for specified languages
3. Converts CoNLL-U format to CoNLL format using [third_party/ud-conversion-tools/conllu_to_conll.py]()
4. Organizes files by language in `$out_dir/$lang/`

**Sources:** [scripts/download_data.sh:57-113]()

#### PAN-X (Named Entity Recognition)

The `download_panx()` function is unique as it requires **manual intervention**:

```bash
# User must manually download AmazonPhotos.zip from:
# https://www.amazon.com/clouddrive/share/d3KGCRCIYwhKJF0H3eWA26hjg2ZCRhjpEQtDL70FSBN

if [ -f $DIR/AmazonPhotos.zip ]; then
    # Extract 40 language-specific .tar.gz files
    # Rename files: dev -> ${lg}-dev, test -> ${lg}-test, train -> ${lg}-train
    python utils_preprocess.py --task panx
else
    echo "Please download the AmazonPhotos.zip file manually..."
fi
```

The script checks for the presence of `AmazonPhotos.zip` and provides instructions if not found. This manual step is required due to hosting on Amazon Cloud Drive rather than a direct download link.

**Sources:** [scripts/download_data.sh:115-137]()

---

### Question Answering Tasks

#### SQuAD (Training Data)

The `download_squad()` function downloads the English SQuAD v1.1 dataset used for training:

```bash
wget https://raw.githubusercontent.com/rajpurkar/SQuAD-explorer/master/dataset/train-v1.1.json
wget https://raw.githubusercontent.com/rajpurkar/SQuAD-explorer/master/dataset/dev-v1.1.json
```

No preprocessing is called; files are used directly in JSON format.

**Sources:** [scripts/download_data.sh:168-175]()

#### XQuAD (Cross-lingual Question Answering Dataset)

The `download_xquad()` function downloads 11 language variants from DeepMind's GitHub:

```bash
for lang in ar de el en es hi ru th tr vi zh; do
  wget https://raw.githubusercontent.com/deepmind/xquad/master/xquad.${lang}.json
done
python utils_preprocess.py --task xquad
```

**Sources:** [scripts/download_data.sh:177-186]()

#### MLQA (Multilingual Question Answering)

The `download_mlqa()` function retrieves MLQA from Facebook Research:

```bash
wget https://dl.fbaipublicfiles.com/MLQA/MLQA_V1.zip
unzip MLQA_V1.zip
python utils_preprocess.py --data_dir MLQA_V1/test --task mlqa
```

**Sources:** [scripts/download_data.sh:188-198]()

#### TyDiQA (Typologically Diverse Question Answering)

The `download_tydiqa()` function downloads TyDiQA-GoldP from Google Storage:

```bash
wget https://storage.googleapis.com/tydiqa/v1.1/tydiqa-goldp-v1.1-train.json
wget https://storage.googleapis.com/tydiqa/v1.1/tydiqa-goldp-v1.1-dev.tgz
tar -xf tydiqa-goldp-v1.1-dev.tgz
python utils_preprocess.py --task tydiqa
```

Covers 9 typologically diverse languages with gold passage annotations.

**Sources:** [scripts/download_data.sh:200-214]()

---

### Retrieval Tasks

#### Tatoeba (Sentence Retrieval)

The `download_tatoeba()` function downloads the Tatoeba dataset from Facebook LASER's GitHub repository:

```bash
wget https://github.com/facebookresearch/LASER/archive/main.zip
unzip main.zip
mv LASER-main/data/tatoeba/v1/* $base_dir/
python utils_preprocess.py --task tatoeba
```

Tatoeba contains parallel sentences for 36 language pairs, used for evaluating cross-lingual sentence retrieval.

**Sources:** [scripts/download_data.sh:139-150]()

#### BUCC2018 (Bitext Mining)

The `download_bucc18()` function downloads parallel corpora for 4 language pairs from LIMSI:

```bash
for lg in zh ru de fr; do
  wget https://comparable.limsi.fr/bucc2018/bucc2018-${lg}-en.training-gold.tar.bz2
  wget https://comparable.limsi.fr/bucc2018/bucc2018-${lg}-en.sample-gold.tar.bz2
done
# Rename: training -> test, sample -> dev
```

The function performs file renaming to standardize split names and removes gold alignment files (`.gold`) which are not used during evaluation.

**Sources:** [scripts/download_data.sh:152-166]()

#### Mewsli-X (Entity Linking)

The `download_mewslix()` function is the most complex, requiring a dedicated conda environment:

```mermaid
graph TB
    START["download_mewslix()"]
    
    SVN["svn export<br/>google-research/dense_representations_for_entity_retrieval"]
    
    CONDA["Create conda environment<br/>bash create-env.sh conda<br/>conda activate mewsli_env"]
    
    DOWNLOADER["bash get-mewsli-x.sh<br/>Downloads and processes Mewsli-X"]
    
    MOVE["Move files:<br/>- candidate_set_entities.jsonl<br/>- wikipedia_pairs-train.jsonl<br/>- wikipedia_pairs-dev.jsonl<br/>- wikinews_mentions-dev.jsonl<br/>- wikinews_mentions-test.jsonl"]
    
    PREPROC["utils_preprocess.py<br/>--task mewslix"]
    
    CLEANUP["Remove temporary files<br/>and mentions files"]
    
    START --> SVN
    SVN --> CONDA
    CONDA --> DOWNLOADER
    DOWNLOADER --> MOVE
    MOVE --> PREPROC
    PREPROC --> CLEANUP
```

The function uses a subshell to isolate conda operations and runs the Mewsli-X extraction pipeline from Google Research's repository. This downloads approximately 5-10 minutes of data processing.

**Sources:** [scripts/download_data.sh:248-283]()

#### LAReQA (Retrieval Question Answering)

The `download_lareqa()` function retrieves LAReQA from Google Research's GitHub:

```bash
wget https://github.com/google-research-datasets/lareqa/archive/master.zip
unzip master.zip
mv lareqa-master/* .
```

No preprocessing is called; the data structure is used directly. LAReQA contains questions and candidate answers across 11 languages.

**Sources:** [scripts/download_data.sh:285-298]()

---

### Supporting Data

#### SIQA (Social IQA)

The `download_siqa()` function downloads Social IQA, used for pre-training XCOPA models:

```bash
wget https://maartensap.github.io/social-iqa/data/socialIQa_v1.4.tgz
tar -xf socialIQa_v1.4.tgz
```

SIQA provides English commonsense reasoning data used in the multi-stage XCOPA training pipeline (see [Multi-stage Training (XCOPA Pipeline)](#7.1)).

**Sources:** [scripts/download_data.sh:237-246]()

---

## Output Directory Structure

After successful execution of `download_data.sh`, the following directory structure is created at `$REPO/download/`:

```
download/
├── download.log              # Success log entries
├── xnli/                     # XNLI preprocessed data
├── pawsx/                    # PAWS-X preprocessed data
├── udpos/                    # UD-POS preprocessed CoNLL files
├── panx/                     # PAN-X preprocessed data
├── tatoeba/                  # Tatoeba preprocessed data
├── bucc2018/                 # BUCC2018 raw parallel corpora
│   ├── de-en.{training,sample}.{de,en,gold}
│   ├── fr-en.{training,sample}.{fr,en,gold}
│   ├── ru-en.{training,sample}.{ru,en,gold}
│   └── zh-en.{training,sample}.{zh,en,gold}
├── squad/                    # SQuAD JSON files
│   ├── train-v1.1.json
│   └── dev-v1.1.json
├── xquad/                    # XQuAD per-language JSON files
├── mlqa/                     # MLQA preprocessed data
├── tydiqa/                   # TyDiQA preprocessed data
│   └── tydiqa-goldp-v1.1-train/
├── xcopa/                    # XCOPA preprocessed data
├── siqa/                     # SIQA raw JSON files
├── mewslix/                  # Mewsli-X entity linking data
│   ├── candidate_set_entities.jsonl
│   ├── wikipedia_pairs-train.jsonl
│   └── wikipedia_pairs-dev.jsonl
└── lareqa/                   # LAReQA raw data
    └── XQuAD-R/              # XQuAD-R variant
```

Each subdirectory contains task-specific data in formats ready for training or evaluation. Preprocessed directories contain standardized formats (see [Data Preprocessing](#2.3)), while some tasks (BUCC2018, SQuAD, LAReQA) retain raw formats processed during training.

**Sources:** [scripts/download_data.sh:16-313]()

---

## Logging and Error Handling

Each download function appends a success message to `$DIR/download.log`:

```bash
echo "Successfully downloaded data at $DIR/xnli" >> $DIR/download.log
```

The script does not implement explicit error handling; if a download fails (e.g., network error, missing file), the bash script continues to the next function. Users should verify:
1. All 14 entries appear in `download.log`
2. Expected directories exist in `download/`
3. Files are non-empty

For PAN-X, the script prints instructions if manual download is missing but does not exit, allowing other datasets to be acquired.

**Sources:** [scripts/download_data.sh:40-297]()

---

## Integration with Preprocessing

Most download functions call `utils_preprocess.py` immediately after download:

```bash
python $REPO/utils_preprocess.py \
  --data_dir $OUTPATH \
  --output_dir $DIR/xnli/ \
  --task xnli
```

This integration ensures data is standardized before training. The preprocessing script handles:
- Format conversion (e.g., CoNLL-U to CoNLL for UD-POS)
- Language splitting (e.g., separating multilingual files into per-language files)
- Tokenization (for some tasks)
- Validation

For details on preprocessing operations, see [Data Preprocessing](#2.3).

Exceptions that skip preprocessing:
- **SQuAD**: Used directly in JSON format
- **BUCC2018**: Processed during bitext mining evaluation
- **LAReQA**: Data structure used directly by retrieval code

**Sources:** [scripts/download_data.sh:35-281]()

---

## Execution Order

The script executes download functions in the following order at [scripts/download_data.sh:300-313]():

1. `download_xnli`
2. `download_pawsx`
3. `download_tatoeba`
4. `download_bucc18`
5. `download_squad`
6. `download_xquad`
7. `download_mlqa`
8. `download_tydiqa`
9. `download_udpos`
10. `download_panx`
11. `download_xcopa`
12. `download_siqa`
13. `download_mewslix`
14. `download_lareqa`

This order is not strictly significant as functions are independent, but places longer-running downloads (Mewsli-X: 5-10 minutes, UD-POS: downloads 2 large tarballs) toward the end. Total execution time ranges from 30-60 minutes depending on network speed.

**Sources:** [scripts/download_data.sh:300-313]()

---

# Page: Data Preprocessing

# Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils_preprocess.py](utils_preprocess.py)

</details>



This page documents the data preprocessing system in the XTREME benchmark repository. The preprocessing step transforms raw downloaded data into standardized formats suitable for model training and evaluation. This includes format conversion, tokenization-aware sequence splitting, language-specific file generation, and test set sanitization.

For information about downloading the raw data that gets preprocessed, see [Data Acquisition](#2.2). For details on how preprocessed data is consumed during training, see [Standard Fine-tuning](#4.3).

## Purpose and Scope

The preprocessing system is implemented in [utils_preprocess.py]() and provides task-specific transformations for all nine XTREME tasks. The primary responsibilities include:

- Converting diverse raw formats into standardized task-specific formats
- Applying tokenization-aware sequence splitting for tagging tasks
- Generating per-language data files for cross-lingual evaluation
- Removing test set annotations to prevent accidental label leakage
- Creating auxiliary index files for efficient data loading

## Preprocessing Workflow Overview

The preprocessing pipeline operates between data acquisition and model training, transforming task-specific raw data into standardized formats.

**Diagram: Data Preprocessing Pipeline**

```mermaid
graph LR
    subgraph Input["Raw Data (from download_data.sh)"]
        PANX_RAW["PAN-X<br/>wikiann format"]
        UDPOS_RAW["UD-POS<br/>CoNLL-U format"]
        XNLI_RAW["XNLI<br/>TSV with all langs"]
        PAWSX_RAW["PAWS-X<br/>TSV per lang"]
        QA_RAW["XQuAD/MLQA/TyDiQA<br/>SQuAD JSON"]
        TATOEBA_RAW["Tatoeba<br/>Parallel text"]
        XCOPA_RAW["XCOPA<br/>JSONL"]
        MEWSLIX_RAW["Mewsli-X<br/>JSONL"]
    end
    
    subgraph Processing["utils_preprocess.py"]
        PANX_FUNC["panx_preprocess()<br/>panx_tokenize_preprocess()"]
        UDPOS_FUNC["udpos_preprocess()<br/>udpos_tokenize_preprocess()"]
        XNLI_FUNC["xnli_preprocess()"]
        PAWSX_FUNC["pawsx_preprocess()"]
        QA_FUNC["xquad_preprocess()<br/>mlqa_preprocess()<br/>tydiqa_preprocess()"]
        TATOEBA_FUNC["tatoeba_preprocess()"]
        XCOPA_FUNC["xcopa_preprocess()"]
        MEWSLIX_FUNC["mewslix_preprocess()"]
    end
    
    subgraph Output["Processed Data"]
        PANX_OUT["Per-language TSV<br/>+ tokenized files<br/>+ index files"]
        UDPOS_OUT["Per-language TSV<br/>+ tokenized files<br/>+ index files"]
        XNLI_OUT["Per-language TSV<br/>split_{split}-{lang}.tsv"]
        PAWSX_OUT["Per-language TSV<br/>{split}-{lang}.tsv"]
        QA_OUT["Sanitized JSON<br/>test labels removed"]
        TATOEBA_OUT["Language pairs<br/>{lang}-en.{lang/en}"]
        XCOPA_OUT["Sanitized JSONL<br/>test labels set to 0"]
        MEWSLIX_OUT["Per-language JSONL<br/>+ separate labels"]
    end
    
    PANX_RAW --> PANX_FUNC
    UDPOS_RAW --> UDPOS_FUNC
    XNLI_RAW --> XNLI_FUNC
    PAWSX_RAW --> PAWSX_FUNC
    QA_RAW --> QA_FUNC
    TATOEBA_RAW --> TATOEBA_FUNC
    XCOPA_RAW --> XCOPA_FUNC
    MEWSLIX_RAW --> MEWSLIX_FUNC
    
    PANX_FUNC --> PANX_OUT
    UDPOS_FUNC --> UDPOS_OUT
    XNLI_FUNC --> XNLI_OUT
    PAWSX_FUNC --> PAWSX_OUT
    QA_FUNC --> QA_OUT
    TATOEBA_FUNC --> TATOEBA_OUT
    XCOPA_FUNC --> XCOPA_OUT
    MEWSLIX_FUNC --> MEWSLIX_OUT
```

Sources: [utils_preprocess.py:1-622]()

## Tokenization Infrastructure

The preprocessing system supports three tokenizer families through the `TOKENIZERS` dictionary. Each tokenizer has distinct characteristics that affect preprocessing, particularly for sequence tagging tasks.

### Tokenizer Types

The system defines tokenizer mappings at [utils_preprocess.py:28-32]():

| Model Type | Tokenizer Class | Key Characteristics |
|------------|----------------|---------------------|
| `bert` | `BertTokenizer` | Uses `token_type_ids`, case-sensitive, adds 2 special tokens ([CLS], [SEP]) |
| `xlm` | `XLMTokenizer` | Uses `lang_ids`, optional lowercasing, adds 2 special tokens |
| `xlmr` | `XLMRobertaTokenizer` | No `token_type_ids`, requires lowercasing, adds 3 special tokens ([CLS], [SEP], [SEP]) |

The special token count affects maximum sequence length calculations in tokenization-aware preprocessing [utils_preprocess.py:43-44](), [utils_preprocess.py:135-136]().

### Tokenization-Aware Sequence Splitting

For sequence tagging tasks (PAN-X and UD-POS), the preprocessing system performs tokenization-aware splitting to ensure sequences fit within model maximum lengths while maintaining word-label alignment.

**Diagram: Tokenization-Aware Splitting Logic**

```mermaid
graph TB
    START["Input: token, label"]
    TOKENIZE["Tokenize token using tokenizer.tokenize()"]
    CHECK_LEN{"current_subwords_len == 0<br/>OR > max_seq_len?"}
    REPLACE["Replace token with<br/>tokenizer.unk_token<br/>current_subwords_len = 1"]
    CHECK_TOTAL{"subword_len_counter +<br/>current_subwords_len<br/>> max_seq_len?"}
    NEW_SEQ["Write newline<br/>Start new sequence<br/>Reset counter"]
    APPEND["Write token and label<br/>Increment counter"]
    
    START --> TOKENIZE
    TOKENIZE --> CHECK_LEN
    CHECK_LEN -->|Yes| REPLACE
    CHECK_LEN -->|No| CHECK_TOTAL
    REPLACE --> CHECK_TOTAL
    CHECK_TOTAL -->|Yes| NEW_SEQ
    CHECK_TOTAL -->|No| APPEND
    NEW_SEQ --> APPEND
```

This logic is implemented in:
- [utils_preprocess.py:62-76]() for PAN-X
- [utils_preprocess.py:153-166]() for UD-POS

Sources: [utils_preprocess.py:38-100](), [utils_preprocess.py:129-189]()

## Sequence Tagging Task Preprocessing

Sequence tagging tasks (PAN-X and UD-POS) require two-stage preprocessing: initial format conversion and tokenization-aware splitting.

### PAN-X (Named Entity Recognition)

**Stage 1: Format Conversion** (`panx_preprocess`)

The `panx_preprocess` function [utils_preprocess.py:102-127]() converts WikiANN format to TSV format:

1. Processes files for all languages in `PANX_LANGUAGES` (43 languages) [utils_preprocess.py:34]()
2. Extracts tokens from prefixed format (e.g., "en:token" → "token")
3. Generates files: `{split}-{lang}.tsv` where split ∈ {train, dev, test}
4. Removes labels from test files to prevent cheating [utils_preprocess.py:115-118]()

**Stage 2: Tokenization** (`panx_tokenize_preprocess`)

The `panx_tokenize_preprocess` function [utils_preprocess.py:38-100]() creates tokenizer-specific files:

1. Loads the appropriate tokenizer based on `model_type` and `model_name_or_path`
2. Processes each language, generating:
   - `{split}.{model_name_or_path}`: tokenized sequences
   - `{split}.{model_name_or_path}.idx`: sentence index for each line
3. Applies tokenization-aware splitting to maintain sequences within `max_len` (default 512)
4. English includes train split; other languages only have dev/test [utils_preprocess.py:86-89]()

### UD-POS (Part-of-Speech Tagging)

**Stage 1: Format Conversion** (`udpos_preprocess`)

The `udpos_preprocess` function [utils_preprocess.py:190-289]() converts CoNLL-U format to TSV:

1. Reads CoNLL-U files with `_read_one_file` helper [utils_preprocess.py:191-207]()
2. Each line has 10 tab-separated fields; extracts columns 1 (word) and 3 (POS tag)
3. Removes empty-space artifacts [utils_preprocess.py:216-225]()
4. Generates TSV files for 45 languages in `UDPOS_LANGUAGES` [utils_preprocess.py:35]()
5. Writes `{split}-{lang}.tsv` format [utils_preprocess.py:246-255]()

**Stage 2: Tokenization** (`udpos_tokenize_preprocess`)

The `udpos_tokenize_preprocess` function [utils_preprocess.py:129-189]() mirrors PAN-X tokenization with identical logic for:
- Tokenizer-specific file generation
- Sequence length management
- Special token handling

Sources: [utils_preprocess.py:38-100](), [utils_preprocess.py:102-127](), [utils_preprocess.py:129-189](), [utils_preprocess.py:190-289]()

## Classification Task Preprocessing

Classification tasks convert diverse input formats into standardized TSV format with per-language files.

### XNLI (Natural Language Inference)

The `xnli_preprocess` function [utils_preprocess.py:325-373]() processes XNLI data:

**Training Data Processing** [utils_preprocess.py:350-368]():
- Source: `XNLI-MT-1.0/multinli/multinli.train.en.tsv`
- Output: `train-en.tsv` with columns: sentence1, sentence2, label
- Normalizes "contradictory" → "contradiction" [utils_preprocess.py:360]()

**Dev/Test Data Processing** [utils_preprocess.py:326-348]():
- Source: `XNLI-1.0/xnli.{split}.tsv` (all languages in one file)
- Splits by language column (first column)
- Outputs: `{split}-{lang}.tsv` for each of 15 languages
- Test files omit labels [utils_preprocess.py:344-347]()

### PAWS-X (Paraphrase Detection)

The `pawsx_preprocess` function [utils_preprocess.py:291-323]() processes PAWS-X data:

1. Processes 7 languages: en, de, es, fr, ja, ko, zh [utils_preprocess.py:315]()
2. Maps split names: train → train, test_2k → test, dev_2k → dev [utils_preprocess.py:314]()
3. Extracts sentence pairs from columns 1 and 2, label from column 3
4. Outputs: `{split}-{lang}.tsv` with format: sentence1 \t sentence2 \t label
5. Removes labels from test split [utils_preprocess.py:322]()
6. Only English has training data [utils_preprocess.py:317-318]()

Sources: [utils_preprocess.py:291-323](), [utils_preprocess.py:325-373]()

## Question Answering Task Preprocessing

QA tasks (XQuAD, MLQA, TyDiQA) use SQuAD JSON format. Preprocessing focuses on test set sanitization and format normalization.

### Test Annotation Removal

The shared `remove_qa_test_annotations` function [utils_preprocess.py:466-491]() sanitizes test files:

1. Iterates through all JSON files in the specified directory
2. For each question-answer pair, replaces gold answers with empty placeholders:
   ```
   'answers': [{'answer_start': 0, 'text': ''}]
   ```
3. Preserves all other fields (context, question, question_id)
4. Prevents accidental evaluation on test labels during development

### Task-Specific Processing

**XQuAD** [utils_preprocess.py:407-409]():
- Simple wrapper calling `remove_qa_test_annotations(args.data_dir)`
- Processes test files in place

**MLQA** [utils_preprocess.py:412-414]():
- Identical to XQuAD preprocessing
- Calls `remove_qa_test_annotations(args.data_dir)`

**TyDiQA** [utils_preprocess.py:417-463]():

The `tydiqa_preprocess` function performs additional processing:

1. **Training Data Split** [utils_preprocess.py:425-452]():
   - Reads `tydiqa-goldp-v1.1-train.json` (all languages combined)
   - Extracts language from question ID prefix (e.g., "arabic-train-123")
   - Maps long names to ISO codes via `LANG2ISO` [utils_preprocess.py:418-420]()
   - Generates per-language files: `tydiqa.goldp.{iso}.train.json`
   - Validates answer spans match context [utils_preprocess.py:441]()

2. **Dev Data Rename** [utils_preprocess.py:454-460]():
   - Renames files from `tydiqa-goldp-dev-{lang}.json` to `tydiqa.goldp.{iso}.dev.json`
   - Standardizes naming convention

3. **Test Sanitization** [utils_preprocess.py:462-463]():
   - Calls `remove_qa_test_annotations` on dev directory (which contains test files)

**Diagram: TyDiQA Preprocessing Flow**

```mermaid
graph TB
    TRAIN_INPUT["tydiqa-goldp-v1.1-train.json<br/>(all languages)"]
    DEV_DIR["tydiqa-goldp-v1.1-dev/<br/>(per-language files)"]
    
    SPLIT["Split by language prefix<br/>in question ID"]
    MAP["Map language name to ISO<br/>using LANG2ISO"]
    VALIDATE["Validate answer spans<br/>match context"]
    WRITE_TRAIN["Write per-language<br/>train files"]
    
    RENAME["Rename dev files<br/>to standard format"]
    SANITIZE["remove_qa_test_annotations()<br/>Remove gold labels"]
    
    TRAIN_OUTPUT["tydiqa.goldp.{iso}.train.json<br/>(9 language files)"]
    DEV_OUTPUT["tydiqa.goldp.{iso}.dev.json<br/>(sanitized)"]
    
    TRAIN_INPUT --> SPLIT
    SPLIT --> MAP
    MAP --> VALIDATE
    VALIDATE --> WRITE_TRAIN
    WRITE_TRAIN --> TRAIN_OUTPUT
    
    DEV_DIR --> RENAME
    RENAME --> SANITIZE
    SANITIZE --> DEV_OUTPUT
```

Sources: [utils_preprocess.py:407-414](), [utils_preprocess.py:417-463](), [utils_preprocess.py:466-491]()

## Retrieval Task Preprocessing

### Tatoeba (Sentence Retrieval)

The `tatoeba_preprocess` function [utils_preprocess.py:376-404]() prepares parallel sentence pairs:

1. **Language Code Mapping** [utils_preprocess.py:377-389]():
   - Maps 3-letter ISO codes to 2-letter codes (e.g., "afr" → "af")
   - Covers 36 non-English languages

2. **File Processing** [utils_preprocess.py:392-404]():
   - Source files: `tatoeba.{lang3}-eng.{lang3}` and `tatoeba.{lang3}-eng.eng`
   - Copies source language file as-is to `{lang2}-en.{lang2}`
   - Sorts English targets alphabetically and writes to `{lang2}-en.en` [utils_preprocess.py:399-404]()
   - This sorting enables efficient retrieval evaluation

### Mewsli-X (Entity Linking)

The `mewslix_preprocess` function [utils_preprocess.py:514-567]() processes entity linking data:

**Core Processing Function** (`preprocess_split`) [utils_preprocess.py:516-563]():

1. **Input Processing** [utils_preprocess.py:518-542]():
   - Reads `wikinews_mentions-{split}.jsonl` with nested structure:
     ```
     {'context': {..., 'language': 'en', ...}, 'mentions': [{...}, ...]}
     ```
   - Groups examples by language
   - Extracts labels into separate dictionary: `{example_id: [entity_id]}`

2. **Label Sanitization** [utils_preprocess.py:533-534]():
   - For test split, sets `mention['entity_id'] = ''`
   - Prevents accidental cheating on test data

3. **Output Generation** [utils_preprocess.py:544-563]():
   - **Mentions**: `wikinews_mentions/{split}-{lang}.jsonl` for 11 languages [utils_preprocess.py:36]()
   - **Labels**: `wikinews_labels/{split}-{lang}.json` as `{example_id: [entity_id]}` dictionary

4. **Split Processing** [utils_preprocess.py:565-567]():
   - Processes dev split with labels intact
   - Processes test split with labels removed

### XCOPA (Causal Reasoning)

The `xcopa_preprocess` function [utils_preprocess.py:493-511]() sanitizes test data:

1. Iterates through all test files in the data directory [utils_preprocess.py:496-499]()
2. For each JSONL example, sets `label` field to 0 [utils_preprocess.py:502-506]()
3. Preserves all other fields (premise, choice1, choice2, question)
4. Rewrites files in place with sanitized labels [utils_preprocess.py:508-511]()

Sources: [utils_preprocess.py:376-404](), [utils_preprocess.py:493-511](), [utils_preprocess.py:514-567]()

## Command-Line Interface

The preprocessing script is executed via command line with task-specific arguments [utils_preprocess.py:570-621]().

### Common Arguments

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `--data_dir` | str | Yes | Input directory with raw data files |
| `--output_dir` | str | Yes | Output directory for processed files |
| `--task` | str | Yes | Task name (panx, udpos, xnli, etc.) |
| `--model_name_or_path` | str | No | Pre-trained model identifier (default: bert-base-multilingual-cased) |
| `--model_type` | str | No | Model type: bert, xlm, or xlmr (default: bert) |
| `--max_len` | int | No | Maximum sequence length (default: 512) |
| `--do_lower_case` | flag | No | Apply lowercasing during tokenization |
| `--cache_dir` | str | No | Cache directory for tokenizers |
| `--languages` | str | No | Comma-separated language codes (default: en) |

### Task Execution Mapping

The script dispatches to task-specific functions based on the `--task` argument [utils_preprocess.py:598-621]():

```mermaid
graph LR
    CLI["Command Line<br/>--task argument"]
    
    PANX_T["panx_tokenize"]
    PANX["panx"]
    UDPOS_T["udpos_tokenize"]
    UDPOS["udpos"]
    PAWSX["pawsx"]
    XNLI["xnli"]
    TATOEBA["tatoeba"]
    XQUAD["xquad"]
    MLQA["mlqa"]
    TYDIQA["tydiqa"]
    XCOPA["xcopa"]
    MEWSLIX["mewslix"]
    
    PANX_T_FUNC["panx_tokenize_preprocess()"]
    PANX_FUNC["panx_preprocess()"]
    UDPOS_T_FUNC["udpos_tokenize_preprocess()"]
    UDPOS_FUNC["udpos_preprocess()"]
    PAWSX_FUNC["pawsx_preprocess()"]
    XNLI_FUNC["xnli_preprocess()"]
    TATOEBA_FUNC["tatoeba_preprocess()"]
    XQUAD_FUNC["xquad_preprocess()"]
    MLQA_FUNC["mlqa_preprocess()"]
    TYDIQA_FUNC["tydiqa_preprocess()"]
    XCOPA_FUNC["xcopa_preprocess()"]
    MEWSLIX_FUNC["mewslix_preprocess()"]
    
    CLI --> PANX_T
    CLI --> PANX
    CLI --> UDPOS_T
    CLI --> UDPOS
    CLI --> PAWSX
    CLI --> XNLI
    CLI --> TATOEBA
    CLI --> XQUAD
    CLI --> MLQA
    CLI --> TYDIQA
    CLI --> XCOPA
    CLI --> MEWSLIX
    
    PANX_T --> PANX_T_FUNC
    PANX --> PANX_FUNC
    UDPOS_T --> UDPOS_T_FUNC
    UDPOS --> UDPOS_FUNC
    PAWSX --> PAWSX_FUNC
    XNLI --> XNLI_FUNC
    TATOEBA --> TATOEBA_FUNC
    XQUAD --> XQUAD_FUNC
    MLQA --> MLQA_FUNC
    TYDIQA --> TYDIQA_FUNC
    XCOPA --> XCOPA_FUNC
    MEWSLIX --> MEWSLIX_FUNC
```

Sources: [utils_preprocess.py:570-621]()

## Output Format Summary

The table below summarizes output formats for each task after preprocessing:

| Task | Output Format | File Pattern | Special Features |
|------|--------------|--------------|------------------|
| PAN-X | TSV + tokenized | `{split}-{lang}.tsv`<br/>`{split}.{model}`<br/>`{split}.{model}.idx` | Two-stage processing; index files for sentence boundaries |
| UD-POS | TSV + tokenized | `{split}-{lang}.tsv`<br/>`{split}.{model}`<br/>`{split}.{model}.idx` | Two-stage processing; index files for sentence boundaries |
| XNLI | TSV | `{split}-{lang}.tsv` | Columns: sentence1, sentence2, label |
| PAWS-X | TSV | `{split}-{lang}.tsv` | Columns: sentence1, sentence2, label |
| XQuAD | JSON (SQuAD) | Original structure | Test answers replaced with empty strings |
| MLQA | JSON (SQuAD) | Original structure | Test answers replaced with empty strings |
| TyDiQA | JSON (SQuAD) | `tydiqa.goldp.{iso}.{split}.json` | Split by language; renamed files; sanitized test |
| Tatoeba | Text pairs | `{lang}-en.{lang}`<br/>`{lang}-en.en` | English targets sorted alphabetically |
| XCOPA | JSONL | Original structure | Test labels set to 0 |
| Mewsli-X | JSONL + JSON | `wikinews_mentions/{split}-{lang}.jsonl`<br/>`wikinews_labels/{split}-{lang}.json` | Separate mention and label files |

Sources: [utils_preprocess.py:1-622]()

## Language Coverage

The preprocessing system defines language coverage for specific tasks via constant lists:

- **PAN-X**: 43 languages [utils_preprocess.py:34]()
- **UD-POS**: 45 languages [utils_preprocess.py:35]()
- **Mewsli-X**: 11 input languages [utils_preprocess.py:36]()

All other tasks have language coverage determined by the raw downloaded data and are processed dynamically.

Sources: [utils_preprocess.py:34-36]()

---

# Page: Tasks and Task Types

# Tasks and Task Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluate.py](evaluate.py)
- [scripts/train_pawsx.sh](scripts/train_pawsx.sh)
- [third_party/run_tag.py](third_party/run_tag.py)

</details>



This page provides an overview of the nine tasks in the XTREME benchmark, organized by task type. It describes the task taxonomy, characteristics of each task, data formats, and evaluation metrics. For detailed documentation of specific task types, see the sub-pages: [Retrieval Tasks](#3.1), [Question Answering Tasks](#3.2), [Classification Tasks](#3.3), and [Sequence Tagging Tasks](#3.4). For information about the evaluation infrastructure that scores these tasks, see [Evaluation System](#5).

## Task Organization

The XTREME benchmark evaluates cross-lingual generalization across nine tasks that span four fundamental NLP paradigms. Models are trained on English data and evaluated zero-shot on 40 typologically diverse languages.

The tasks are organized into four groups, each testing different aspects of cross-lingual transfer:

```mermaid
graph TB
    subgraph XTREME["XTREME Benchmark Tasks"]
        subgraph Classification["Classification Tasks<br/>(sentence-level understanding)"]
            XNLI["XNLI<br/>Natural Language Inference"]
            PAWSX["PAWS-X<br/>Paraphrase Detection"]
        end
        
        subgraph Tagging["Tagging Tasks<br/>(token-level structured prediction)"]
            UDPOS["UD-POS<br/>Part-of-Speech Tagging"]
            PANX["PAN-X<br/>Named Entity Recognition"]
        end
        
        subgraph QA["Question Answering Tasks<br/>(reading comprehension)"]
            XQUAD["XQuAD<br/>Extractive QA"]
            MLQA["MLQA<br/>Extractive QA"]
            TYDIQA["TyDiQA-GoldP<br/>Extractive QA"]
        end
        
        subgraph Retrieval["Retrieval Tasks<br/>(sentence similarity)"]
            BUCC["BUCC2018<br/>Bitext Mining"]
            TATOEBA["Tatoeba<br/>Sentence Retrieval"]
        end
    end
    
    style Classification fill:#f9f9f9
    style Tagging fill:#f9f9f9
    style QA fill:#f9f9f9
    style Retrieval fill:#f9f9f9
```

**Sources:** [evaluate.py:118-133](), [README.md:19-25]()

### XTREME vs XTREME-R

XTREME-R is an extended version of the benchmark that adds three new tasks and additional language coverage:

```mermaid
graph LR
    subgraph XTREME["XTREME (Original)"]
        X_TASKS["9 Tasks:<br/>XNLI, PAWS-X<br/>UD-POS, PAN-X<br/>XQuAD, MLQA, TyDiQA<br/>BUCC2018, Tatoeba"]
    end
    
    subgraph XTREME_R["XTREME-R (Extended)"]
        XR_TASKS["10 Tasks:<br/>XNLI, XCOPA<br/>UD-POS, PAN-X<br/>XQuAD, MLQA, TyDiQA<br/>Tatoeba, LAReQA, Mewsli-X"]
        XR_LANGS["Additional Languages:<br/>UD-POS: +5 languages<br/>PAN-X: +10 languages<br/>Tatoeba: +5 languages<br/>XQuAD: +1 language"]
    end
    
    XTREME --> XTREME_R
    
    REMOVED["Removed:<br/>PAWS-X<br/>BUCC2018"]
    ADDED["Added:<br/>XCOPA (causal reasoning)<br/>LAReQA (retrieval QA)<br/>Mewsli-X (entity linking)"]
    
    XTREME -.->|remove| REMOVED
    XTREME_R -.->|add| ADDED
```

**Sources:** [evaluate.py:126-138](), [evaluate.py:160-176]()

## Task-to-Code Mapping

The following diagram shows how task names map to code entities in the evaluation and training infrastructure:

```mermaid
graph TB
    subgraph Tasks["Task Names"]
        T_XNLI["xnli"]
        T_PAWSX["pawsx"]
        T_XCOPA["xcopa"]
        T_UDPOS["udpos"]
        T_PANX["panx"]
        T_XQUAD["xquad"]
        T_MLQA["mlqa"]
        T_TYDIQA["tydiqa"]
        T_BUCC["bucc2018"]
        T_TATOEBA["tatoeba"]
        T_LAREQA["lareqa"]
        T_MEWSLIX["mewslix"]
    end
    
    subgraph ReaderFunctions["READER_FUNCTION"]
        R_LABEL["read_label()"]
        R_TAG["read_tag()"]
        R_SQUAD["read_squad()"]
        R_XCOPA["read_xcopa()"]
    end
    
    subgraph MetricFunctions["METRIC_FUNCTION"]
        M_ACC["accuracy()"]
        M_F1["f1()"]
        M_BUCC["bucc_f1()"]
        M_SQUAD["squad_em_f1()"]
        M_MLQA["mlqa_em_f1()"]
        M_MEW["mewslix_map20()"]
    end
    
    subgraph TrainingScripts["Training Scripts"]
        S_CLASSIFY["run_classify.py"]
        S_TAG["run_tag.py"]
        S_QA["run_qa.py"]
        S_RET_QA["run_retrieval_qa.py"]
        S_RET_EL["run_retrieval_el.py"]
    end
    
    T_XNLI --> R_LABEL
    T_PAWSX --> R_LABEL
    T_XCOPA --> R_XCOPA
    T_UDPOS --> R_TAG
    T_PANX --> R_TAG
    T_XQUAD --> R_SQUAD
    T_MLQA --> R_SQUAD
    T_TYDIQA --> R_SQUAD
    T_BUCC --> R_LABEL
    T_TATOEBA --> R_LABEL
    T_MEWSLIX --> R_SQUAD
    
    T_XNLI --> M_ACC
    T_PAWSX --> M_ACC
    T_XCOPA --> M_ACC
    T_UDPOS --> M_F1
    T_PANX --> M_F1
    T_XQUAD --> M_SQUAD
    T_MLQA --> M_MLQA
    T_TYDIQA --> M_SQUAD
    T_BUCC --> M_BUCC
    T_TATOEBA --> M_ACC
    T_MEWSLIX --> M_MEW
    
    T_XNLI --> S_CLASSIFY
    T_PAWSX --> S_CLASSIFY
    T_XCOPA --> S_CLASSIFY
    T_UDPOS --> S_TAG
    T_PANX --> S_TAG
    T_XQUAD --> S_QA
    T_MLQA --> S_QA
    T_TYDIQA --> S_QA
    T_LAREQA --> S_RET_QA
    T_MEWSLIX --> S_RET_EL
```

**Sources:** [evaluate.py:185-212]()

## Task Characteristics Summary

### Task Groups and Metrics

The table below summarizes the task groupings for both XTREME and XTREME-R versions:

| Task Group | XTREME Tasks | XTREME-R Tasks | Primary Metric |
|------------|--------------|----------------|----------------|
| Classification | `pawsx`, `xnli` | `xnli`, `xcopa` | Accuracy |
| Tagging | `udpos`, `panx` | `udpos`, `panx` | F1 Score |
| Question Answering | `xquad`, `mlqa`, `tydiqa` | `xquad`, `mlqa`, `tydiqa` | EM + F1 |
| Retrieval | `bucc2018`, `tatoeba` | `tatoeba`, `mewslix` | F1 / Accuracy / mAP@K |
| Multi-choice | - | `xcopa` | Accuracy |

**Sources:** [evaluate.py:118-132]()

### Language Coverage by Task

The following table shows the number of languages covered by each task:

| Task | XTREME Languages | XTREME-R Languages | Total |
|------|------------------|---------------------|-------|
| XNLI | 15 | 15 | 15 |
| PAWS-X | 7 | - | - |
| XCOPA | - | 11 | 11 |
| UD-POS | 33 | 38 | 38 |
| PAN-X | 40 | 50 | 50 |
| XQuAD | 11 | 12 | 12 |
| MLQA | 7 | 7 | 7 |
| TyDiQA-GoldP | 9 | 9 | 9 |
| BUCC2018 | 4 | - | - |
| Tatoeba | 36 | 41 | 41 |
| LAReQA | - | (multilingual) | - |
| Mewsli-X | - | 11 | 11 |

**Sources:** [evaluate.py:141-176]()

### Data Formats and File Extensions

Each task type uses a specific data format and file extension:

| Task(s) | Format | File Extension | Reader Function |
|---------|--------|----------------|-----------------|
| XNLI, PAWS-X, Tatoeba, BUCC2018 | Tab-separated values | `.tsv` | `read_label()` |
| UD-POS, PAN-X | CoNLL format (token-per-line) | `.tsv` | `read_tag()` |
| XQuAD, MLQA, TyDiQA, Mewsli-X | SQuAD JSON format | `.json` | `read_squad()` |
| XCOPA | JSONL (one example per line) | `.jsonl` | `read_xcopa()` |

**Sources:** [evaluate.py:185-212](), [evaluate.py:239-245]()

## Task Type Categories

### Classification Tasks

Classification tasks involve predicting a discrete label for sentence pairs or individual sentences:

- **XNLI**: 3-way natural language inference (entailment, contradiction, neutral)
- **PAWS-X**: Binary paraphrase detection
- **XCOPA**: Binary causal reasoning (selecting between two plausible alternatives)

All classification tasks use **accuracy** as their primary metric and are trained using [third_party/run_classify.py]().

**Sources:** [evaluate.py:119](), [evaluate.py:127](), [evaluate.py:201-202](), [evaluate.py:211]()

### Tagging Tasks

Tagging tasks involve token-level sequence labeling:

- **UD-POS**: Part-of-speech tagging using Universal Dependencies annotations
- **PAN-X**: Named entity recognition (NER) with person, location, and organization entities

Both tagging tasks use **F1 score** (via `seqeval`) as their primary metric and are trained using [third_party/run_tag.py](). The data format is CoNLL-style with one token per line.

**Sources:** [evaluate.py:120](), [evaluate.py:128](), [evaluate.py:203-204](), [third_party/run_tag.py:1-699]()

### Question Answering Tasks

Question answering tasks involve extractive span selection from reading passages:

- **XQuAD**: Cross-lingual extension of SQuAD v1.1
- **MLQA**: Multilingual Question Answering dataset
- **TyDiQA-GoldP**: Typologically Diverse QA with gold passages

All QA tasks use both **Exact Match (EM)** and **F1 score** as metrics, with the average of EM and F1 used for benchmark scoring. Data is in SQuAD JSON format.

**Sources:** [evaluate.py:121](), [evaluate.py:129](), [evaluate.py:192-195](), [evaluate.py:207-210]()

### Retrieval Tasks

Retrieval tasks involve finding semantically similar sentences across languages:

- **BUCC2018**: Bitext mining to identify parallel sentences in comparable corpora
- **Tatoeba**: Sentence retrieval across 36+ language pairs
- **LAReQA**: Question-answer retrieval (XTREME-R only)
- **Mewsli-X**: Entity linking via mention-entity retrieval (XTREME-R only)

Retrieval tasks use different metrics depending on the specific task:
- BUCC2018 uses **F1 score** (via threshold optimization)
- Tatoeba uses **accuracy** (top-1 retrieval)
- LAReQA uses **mAP@20** (mean average precision)
- Mewsli-X uses **MRR@K** (mean reciprocal rank)

**Sources:** [evaluate.py:122](), [evaluate.py:130](), [evaluate.py:205-206](), [evaluate.py:208]()

## Evaluation Metrics Implementation

The following diagram shows how evaluation metrics are computed for different task types:

```mermaid
graph TB
    subgraph InputFiles["Input Files"]
        PRED["Prediction Files<br/>(per language)"]
        LABEL["Label Files<br/>(ground truth)"]
    end
    
    subgraph EvalFunction["evaluate_one_task()"]
        READ["Read predictions & labels<br/>using READER_FUNCTION"]
        COMPUTE["Compute metrics<br/>using METRIC_FUNCTION"]
    end
    
    subgraph Metrics["Metric Outputs"]
        ACC_OUT["Accuracy<br/>(XNLI, PAWS-X, XCOPA, Tatoeba)"]
        F1_OUT["F1 Score<br/>(UD-POS, PAN-X)"]
        BUCC_OUT["Precision, Recall, F1<br/>(BUCC2018)"]
        EM_F1_OUT["Exact Match + F1<br/>(XQuAD, MLQA, TyDiQA)"]
        MAP_OUT["mAP@20<br/>(LAReQA)"]
        MRR_OUT["MRR@K<br/>(Mewsli-X)"]
    end
    
    subgraph Aggregation["Aggregation"]
        LANG_AVG["Average per metric<br/>across languages"]
        TASK_AVG["avg_metric<br/>(primary metric per task)"]
        GROUP_AVG["Group average<br/>(per task group)"]
        OVERALL["Overall XTREME score<br/>(average across groups)"]
    end
    
    PRED --> READ
    LABEL --> READ
    READ --> COMPUTE
    
    COMPUTE --> ACC_OUT
    COMPUTE --> F1_OUT
    COMPUTE --> BUCC_OUT
    COMPUTE --> EM_F1_OUT
    COMPUTE --> MAP_OUT
    COMPUTE --> MRR_OUT
    
    ACC_OUT --> LANG_AVG
    F1_OUT --> LANG_AVG
    BUCC_OUT --> LANG_AVG
    EM_F1_OUT --> LANG_AVG
    MAP_OUT --> LANG_AVG
    MRR_OUT --> LANG_AVG
    
    LANG_AVG --> TASK_AVG
    TASK_AVG --> GROUP_AVG
    GROUP_AVG --> OVERALL
```

**Sources:** [evaluate.py:215-236](), [evaluate.py:248-321]()

### Metric Aggregation Logic

The `evaluate()` function in [evaluate.py:248-321]() implements a hierarchical aggregation strategy:

1. **Per-language evaluation**: Each task is evaluated separately for each language using `evaluate_one_task()` [evaluate.py:215-236]()
2. **Per-task averaging**: Metrics are averaged across all languages for each task [evaluate.py:286-298]()
3. **Primary metric selection**: For each task, a primary metric (`avg_metric`) is selected:
   - QA tasks: average of `avg_exact_match` and `avg_f1`
   - Tagging tasks: `avg_f1`
   - Classification tasks: `avg_accuracy`
   - Mewsli-X: `avg_map@20`
4. **Group aggregation**: Tasks within each group (classification, tagging, QA, retrieval) are averaged [evaluate.py:316-319]()
5. **Overall score**: If all tasks are available, the overall XTREME score is computed as the average across all task groups [evaluate.py:311-313]()

**Sources:** [evaluate.py:286-319]()

## Training Language vs Evaluation Languages

All tasks follow a zero-shot cross-lingual transfer paradigm:

```mermaid
graph LR
    subgraph Training["Training Phase"]
        EN_DATA["English Training Data<br/>(train_language='en')"]
        MODEL["Multilingual Model<br/>(BERT, XLM, XLM-R)"]
    end
    
    subgraph Evaluation["Evaluation Phase"]
        LANGS["40+ Target Languages<br/>(predict_languages)"]
        RESULTS["Per-language Predictions"]
    end
    
    EN_DATA --> MODEL
    MODEL --> LANGS
    LANGS --> RESULTS
    
    NOTE["Zero-shot Transfer:<br/>No target language<br/>training data used"]
    
    MODEL -.-> NOTE
```

**Sources:** [README.md:43-45](), [scripts/train_pawsx.sh:53](), [third_party/run_tag.py:479]()

Training scripts specify:
- `--train_language en` or `--train_langs en`: Train only on English data
- `--predict_languages`: Comma-separated list of languages for evaluation

**Sources:** [scripts/train_pawsx.sh:53](), [scripts/train_pawsx.sh:72](), [third_party/run_tag.py:478-480]()

---

# Page: Retrieval Tasks

# Retrieval Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_bucc2018.sh](scripts/run_bucc2018.sh)
- [third_party/evaluate_retrieval.py](third_party/evaluate_retrieval.py)
- [third_party/processors/pawsx.py](third_party/processors/pawsx.py)
- [third_party/utils_retrieve.py](third_party/utils_retrieve.py)

</details>



## Purpose and Scope

This page provides an overview of the four retrieval tasks in the XTREME benchmark and their shared evaluation infrastructure. Retrieval tasks evaluate a model's ability to find semantically similar or related text across languages using embedding-based similarity search. This document covers the common patterns, embedding extraction pipelines, similarity search mechanisms, and evaluation infrastructure used across all retrieval tasks.

For detailed documentation of individual retrieval tasks, see:
- [LAReQA (Retrieval Question Answering)](#3.1.1)
- [Mewsli-X (Entity Linking)](#3.1.2)
- [BUCC2018 and Tatoeba](#3.1.3)

For the unified evaluation script that orchestrates all retrieval task evaluation, see [Retrieval Evaluation](#5.1).

---

## Overview of the Four Retrieval Tasks

The XTREME benchmark includes four retrieval tasks that evaluate cross-lingual semantic similarity and information retrieval capabilities:

| Task | Purpose | Input | Output | Evaluation Metric |
|------|---------|-------|--------|-------------------|
| **BUCC2018** | Bitext mining - identify parallel sentence pairs in comparable corpora | Source and target language sentences | Parallel sentence pairs | F1 Score |
| **Tatoeba** | Cross-lingual sentence retrieval - find English translations of sentences | Non-English sentences | English sentence matches | Accuracy |
| **LAReQA** | Cross-lingual QA retrieval - retrieve relevant answer passages for questions | Questions in multiple languages | Ranked candidate answers | mAP@20 |
| **Mewsli-X** | Cross-lingual entity linking - link mentions to Wikipedia entities | Entity mentions in context | Ranked Wikipedia entities | MRR@K |

All four tasks share a common evaluation architecture centered on embedding-based similarity search, implemented in [third_party/evaluate_retrieval.py:1-814]().

**Sources:** [third_party/evaluate_retrieval.py:476-779]()

---

## Unified Evaluation Script Architecture

The `evaluate_retrieval.py` script serves as the central evaluation entry point for all retrieval tasks. The script uses a task-based dispatch pattern:

```mermaid
graph TB
    Main["main()<br/>evaluate_retrieval.py:319"]
    
    Args["Argument Parser<br/>task_name parameter<br/>:320-454"]
    
    BUCC["BUCC2018 Pipeline<br/>:476-507"]
    LAReQA["LAReQA Pipeline<br/>:508-605"]
    Mewsli["Mewsli-X Pipeline<br/>:606-778"]
    Tatoeba["Tatoeba Pipeline<br/>:780-812"]
    
    BUCCExtract["extract_embeddings()<br/>:167-224"]
    BUCCMine["mine_bitext()<br/>utils_retrieve.py:131"]
    BUCCEval["bucc_eval()<br/>utils_retrieve.py:304"]
    
    LAReQAEnc["extract_encodings()<br/>:227-276"]
    LAReQALoad["utils_lareqa.load_data()<br/>:529"]
    LAReQAmAP["utils_lareqa.mean_avg_prec_at_k()<br/>:603"]
    
    MewslixEnc["extract_encodings()<br/>:227-276"]
    MewslixFAISS["faiss.IndexFlatIP<br/>:619"]
    MewslixEval["utils_mewslix.evaluate_all()<br/>:765"]
    
    TatoebaEmb["extract_embeddings()<br/>:167-224"]
    TatoebaSim["similarity_search()<br/>utils_retrieve.py:331"]
    
    Main --> Args
    Args --> BUCC
    Args --> LAReQA
    Args --> Mewsli
    Args --> Tatoeba
    
    BUCC --> BUCCExtract
    BUCC --> BUCCMine
    BUCC --> BUCCEval
    
    LAReQA --> LAReQAEnc
    LAReQA --> LAReQALoad
    LAReQA --> LAReQAmAP
    
    Mewsli --> MewslixEnc
    Mewsli --> MewslixFAISS
    Mewsli --> MewslixEval
    
    Tatoeba --> TatoebaEmb
    Tatoeba --> TatoebaSim
```

The `task_name` argument determines which pipeline executes:
- `task_name='bucc2018'`: Extracts embeddings, mines bitext using KNN, evaluates with F1 optimization
- `task_name='lareqa'`: Encodes questions and candidates, performs retrieval, computes mAP@20
- `task_name='mewslix'`: Encodes mentions and entities, uses FAISS for retrieval, computes MRR
- `task_name='tatoeba'`: Extracts embeddings, performs similarity search, outputs predictions

**Sources:** [third_party/evaluate_retrieval.py:319-814]()

---

## Embedding Extraction Pipeline

All retrieval tasks follow a common pattern of converting text into dense embeddings that capture semantic meaning. The pipeline has two main functions depending on the model type:

### extract_embeddings() - Multi-Layer Extraction

Used by **BUCC2018** and **Tatoeba**, this function extracts embeddings from multiple transformer layers for ensemble-based retrieval:

```mermaid
graph LR
    Text["Input Text File<br/>sentences.txt"]
    Tok["tokenize_text()<br/>:124-146"]
    TokFile["Tokenized File<br/>sentences.tok"]
    
    LoadModel["load_model()<br/>:149-164"]
    Model["Transformer Model<br/>output_hidden_states=True"]
    
    PrepBatch["prepare_batch()<br/>:71-122"]
    Batch["Batched Input<br/>input_ids, attention_mask"]
    
    Forward["Model Forward Pass<br/>:198-205"]
    Layers["all_layer_outputs<br/>List of tensors"]
    
    Pool["Pooling Operation<br/>mean_pool_embedding() :279<br/>OR cls_pool_embedding() :294"]
    
    Embeds["Embeddings per Layer<br/>all_embeds[0..N]"]
    Save["Save to .npy files<br/>embed_0.npy...embed_N.npy<br/>:220-223"]
    
    Text --> Tok
    Tok --> TokFile
    TokFile --> LoadModel
    LoadModel --> Model
    TokFile --> PrepBatch
    PrepBatch --> Batch
    Model --> Forward
    Batch --> Forward
    Forward --> Layers
    Layers --> Pool
    Pool --> Embeds
    Embeds --> Save
```

Key characteristics ([third_party/evaluate_retrieval.py:167-224]()):
- Loads model with `output_hidden_states=True` to access all transformer layers
- Tokenizes text and caches tokenized output
- Batches sentences for efficient GPU processing
- Applies pooling (mean or CLS) to get sentence-level embeddings
- Saves embeddings for each of the last N layers as separate `.npy` files
- Supports mean pooling across tokens (excluding special tokens if `pool_skip_special_token=True`)

### extract_encodings() - Single Encoding Extraction

Used by **LAReQA** and **Mewsli-X**, this function extracts final encodings from specialized retrieval models:

```mermaid
graph LR
    Text["Input Text File"]
    Tok["tokenize_text()<br/>:124-146"]
    TokFile["Tokenized File"]
    
    LoadModel["load_model()<br/>:149-164<br/>output_hidden_states=False"]
    Model["BertForRetrieval<br/>or XLMRobertaForRetrieval"]
    
    PrepBatch["prepare_batch()<br/>inference=True<br/>:251-260"]
    Batch["Query Batch<br/>q_input_ids<br/>q_attention_mask"]
    
    Forward["Model Forward<br/>:262-268"]
    Encodings["Dense Encodings<br/>[num_sentences, embed_size]"]
    
    Save["Save to .npy file<br/>embeddings.npy<br/>:273-275"]
    
    Text --> Tok
    Tok --> TokFile
    TokFile --> LoadModel
    LoadModel --> Model
    TokFile --> PrepBatch
    PrepBatch --> Batch
    Model --> Forward
    Batch --> Forward
    Forward --> Encodings
    Encodings --> Save
```

Key differences ([third_party/evaluate_retrieval.py:227-276]()):
- Only works with `model_type` in `('bert-retrieval', 'xlmr-retrieval')`
- Sets `inference=True` when preparing batches for retrieval models
- Returns single encoding per sentence (not multiple layers)
- Used for dual-encoder architectures optimized for retrieval

**Sources:** [third_party/evaluate_retrieval.py:167-276](), [third_party/evaluate_retrieval.py:71-122](), [third_party/evaluate_retrieval.py:124-146]()

---

## Similarity Search Mechanisms

### KNN Search with FAISS

The repository uses FAISS (Facebook AI Similarity Search) for efficient nearest-neighbor retrieval. Two implementations are provided in `utils_retrieve.py`:

#### CPU-Based KNN

[third_party/utils_retrieve.py:59-71]()

```mermaid
graph TB
    Query["Query Embeddings X<br/>[num_queries, dim]"]
    Database["Database Embeddings Y<br/>[num_candidates, dim]"]
    
    IndexType{"Distance Metric"}
    Cosine["faiss.IndexFlatIP<br/>Inner Product<br/>:63"]
    L2["faiss.IndexFlatL2<br/>L2 Distance<br/>:65"]
    
    AddDB["idx.add(Y)<br/>:66"]
    Search["idx.search(X, k)<br/>:67"]
    
    Results["Similarities & Indices<br/>sim[num_queries, k]<br/>ind[num_queries, k]"]
    
    Query --> IndexType
    Database --> AddDB
    IndexType -->|dist='cosine'| Cosine
    IndexType -->|dist!='cosine'| L2
    Cosine --> AddDB
    L2 --> AddDB
    AddDB --> Search
    Query --> Search
    Search --> Results
```

- For cosine similarity: Uses `IndexFlatIP` (inner product) after L2 normalization
- For L2 distance: Uses `IndexFlatL2` and converts distances to similarities: `sim = 1 / (1 + dist)`
- Returns top-k nearest neighbors for each query

#### GPU-Based KNN

[third_party/utils_retrieve.py:31-56]()

For large-scale retrieval, GPU-accelerated search processes batches to handle memory constraints:

```python
# Processes both X and Y in batches
# Uses faiss.index_cpu_to_all_gpus() to distribute across GPUs
# Accumulates results and sorts globally
```

**Sources:** [third_party/utils_retrieve.py:27-72]()

### Bitext Mining Algorithm

The `mine_bitext()` function implements margin-based bitext mining for BUCC2018:

```mermaid
graph TB
    SrcEmbed["Source Embeddings X"]
    TgtEmbed["Target Embeddings Y"]
    
    Normalize["Normalize if cosine<br/>faiss.normalize_L2()<br/>:139-141"]
    
    ShiftOpt{"use_shift_embeds?"}
    Shift["shift_embeddings()<br/>Center alignment<br/>:143-144"]
    NoShift["Use original"]
    
    FwdKNN["Forward KNN<br/>X -> Y neighbors<br/>:148-155"]
    BwdKNN["Backward KNN<br/>Y -> X neighbors<br/>:158-164"]
    
    Score["score_candidates()<br/>Compute margins<br/>:196-201"]
    
    Retrieval{"Retrieval Mode"}
    Max["Max: Union + Score Sort<br/>:217-228"]
    Intersect["Intersect: Mutual NN<br/>:213-216"]
    Fwd["Forward Only<br/>:207-209"]
    Bwd["Backward Only<br/>:210-212"]
    
    Output["Candidate Pairs<br/>with Scores"]
    
    SrcEmbed --> Normalize
    TgtEmbed --> Normalize
    Normalize --> ShiftOpt
    ShiftOpt -->|True| Shift
    ShiftOpt -->|False| NoShift
    Shift --> FwdKNN
    NoShift --> FwdKNN
    Shift --> BwdKNN
    NoShift --> BwdKNN
    
    FwdKNN --> Score
    BwdKNN --> Score
    Score --> Retrieval
    Retrieval --> Max
    Retrieval --> Intersect
    Retrieval --> Fwd
    Retrieval --> Bwd
    Max --> Output
    Intersect --> Output
    Fwd --> Output
    Bwd --> Output
```

The margin function determines the scoring strategy:
- `margin='ratio'`: `score = sim(x, y) / avg_neighbor_sim` (default)
- `margin='distance'`: `score = sim(x, y) - avg_neighbor_sim`
- `margin='absolute'`: `score = sim(x, y)`

**Sources:** [third_party/utils_retrieve.py:131-229](), [third_party/utils_retrieve.py:74-90]()

### Similarity Search for Tatoeba

Simple 1-nearest-neighbor search for sentence retrieval:

[third_party/utils_retrieve.py:331-339]()

```python
def similarity_search(x, y, dim, normalize=False):
  idx = faiss.IndexFlatL2(dim)
  if normalize:
    faiss.normalize_L2(x)
    faiss.normalize_L2(y)
  idx.add(x)
  scores, prediction = idx.search(y, 1)  # Find 1 nearest neighbor
  return prediction
```

Used in Tatoeba to find the closest English sentence for each non-English sentence.

**Sources:** [third_party/utils_retrieve.py:331-339]()

---

## Model Support and Architecture

### Supported Model Types

The retrieval evaluation script defines model-specific configurations through `MODEL_CLASSES`:

[third_party/evaluate_retrieval.py:55-62]()

```python
MODEL_CLASSES = {
    "bert": (BertConfig, BertModel, BertTokenizer),
    "xlm": (XLMConfig, XLMModel, XLMTokenizer),
    "xlmr": (XLMRobertaConfig, XLMRobertaModel, XLMRobertaTokenizer),
    "bert-retrieval": (BertConfig, BertForRetrieval, BertTokenizer),
    "xlmr-retrieval": (XLMRobertaConfig, XLMRobertaForRetrieval, XLMRobertaTokenizer),
}
```

### Task-Specific Model Requirements

```mermaid
graph TB
    Tasks["Retrieval Tasks"]
    
    BUCC["BUCC2018<br/>Tatoeba"]
    Advanced["LAReQA<br/>Mewsli-X"]
    
    BERTModel["bert<br/>BertModel"]
    XLMModel["xlm<br/>XLMModel"]
    XLMRModel["xlmr<br/>XLMRobertaModel"]
    
    BERTRetrieval["bert-retrieval<br/>BertForRetrieval"]
    XLMRRetrieval["xlmr-retrieval<br/>XLMRobertaForRetrieval"]
    
    Check["_check_model_type_support()<br/>:310-316"]
    
    Tasks --> BUCC
    Tasks --> Advanced
    
    BUCC --> BERTModel
    BUCC --> XLMModel
    BUCC --> XLMRModel
    
    Advanced --> Check
    Check --> BERTRetrieval
    Check --> XLMRRetrieval
```

LAReQA and Mewsli-X require specialized retrieval model types ([third_party/evaluate_retrieval.py:310-316]()):

```python
def _check_model_type_support(task_name, model_type):
  """Checks model_type support for LAReQA and Mewsli-X tasks."""
  if task_name in ('mewslix', 'lareqa'):
    if model_type not in ('bert-retrieval', 'xlmr-retrieval'):
      raise NotImplementedError(
          f"model_type {model_type} not implemented for {task_name} task. "
          "Implemented: 'bert-retrieval' and 'xlmr-retrieval'.")
```

These specialized models (e.g., `BertForRetrieval`) are dual-encoder architectures trained specifically for retrieval tasks. See [Retrieval Model Training](#4.2) for details.

**Sources:** [third_party/evaluate_retrieval.py:55-62](), [third_party/evaluate_retrieval.py:310-316]()

---

## Batch Preparation and Tokenization

The `prepare_batch()` function handles model-specific input preparation:

[third_party/evaluate_retrieval.py:71-122]()

```mermaid
graph TB
    Sentences["Input Sentences<br/>List of token lists"]
    
    Tokenize["Add [CLS] and [SEP]<br/>Truncate to max_length<br/>:89-93"]
    
    Pad["Padding<br/>:95-102"]
    
    Mask["Create Masks<br/>attention_mask<br/>pool_mask<br/>:96-97"]
    
    ToTensor["Convert to Tensors<br/>Move to device<br/>:104-110"]
    
    ModelType{"model_type"}
    
    XLM["XLM Format<br/>+ langs tensor<br/>:113-115"]
    BERT["BERT/XLMR Format<br/>+ token_type_ids<br/>:116-118"]
    Retrieval["Retrieval Format<br/>q_input_ids, q_attention_mask<br/>:119-121"]
    
    Output["Batch Dictionary<br/>+ pool_mask"]
    
    Sentences --> Tokenize
    Tokenize --> Pad
    Pad --> Mask
    Mask --> ToTensor
    ToTensor --> ModelType
    ModelType -->|xlm| XLM
    ModelType -->|bert/xlmr| BERT
    ModelType -->|bert-retrieval<br/>xlmr-retrieval| Retrieval
    XLM --> Output
    BERT --> Output
    Retrieval --> Output
```

Key features:
- **Dynamic padding**: Uses local max length within batch to reduce computation
- **Special token handling**: Adds [CLS] and [SEP] tokens
- **Pool mask**: Optional mask for mean pooling that excludes special tokens
- **Model-specific formatting**: 
  - XLM models receive `langs` tensor with language IDs
  - BERT/XLM-R models receive `token_type_ids`
  - Retrieval models receive inputs prefixed with `q_` (for query)

**Sources:** [third_party/evaluate_retrieval.py:71-122]()

---

## Evaluation Metrics by Task

Each retrieval task uses a specific evaluation metric optimized for its retrieval scenario:

### BUCC2018: F1 Score with Threshold Optimization

[third_party/utils_retrieve.py:232-249]()

The BUCC evaluation optimizes a score threshold to maximize F1:

```mermaid
graph LR
    Candidates["Candidate Pairs<br/>with Scores"]
    
    Optimize["bucc_optimize()<br/>Sort by score<br/>Find best threshold<br/>:232-249"]
    
    Threshold["Optimal Threshold<br/>Maximizes F1"]
    
    Extract["bucc_extract()<br/>Filter by threshold<br/>:252-263"]
    
    Compare["Compare with Gold<br/>:315-322"]
    
    Metrics["Precision, Recall, F1<br/>:318-322"]
    
    Candidates --> Optimize
    Optimize --> Threshold
    Threshold --> Extract
    Extract --> Compare
    Compare --> Metrics
```

The algorithm iterates through candidates sorted by score, computing F1 at each threshold to find the optimal cutoff.

### LAReQA: Mean Average Precision at 20 (mAP@20)

Computed by `utils_lareqa.mean_avg_prec_at_k()`, this measures how well the system ranks relevant answers within the top 20 candidates for each question. See [LAReQA](#3.1.1) for details.

### Mewsli-X: Mean Reciprocal Rank (MRR)

Computed by `utils_mewslix.evaluate_all()`, MRR measures the average rank of the first correct entity in the retrieved candidates. See [Mewsli-X](#3.1.2) for details.

### Tatoeba: Accuracy

Simply measures whether the top-1 retrieved sentence is correct. Predictions are written to file ([third_party/evaluate_retrieval.py:809-811]()) for scoring by the main evaluation script.

**Sources:** [third_party/utils_retrieve.py:232-329](), [third_party/evaluate_retrieval.py:603-604](), [third_party/evaluate_retrieval.py:765-772](), [third_party/evaluate_retrieval.py:809-811]()

---

## Command-Line Interface

The evaluation script accepts numerous arguments for configuring retrieval experiments. Key parameters:

| Parameter | Purpose | Applicable Tasks |
|-----------|---------|------------------|
| `--task_name` | Specifies which task to run | All (required) |
| `--model_type` | Model architecture (bert, xlm, xlmr, bert-retrieval, xlmr-retrieval) | All (required) |
| `--model_name_or_path` | Pre-trained model checkpoint | All (required) |
| `--init_checkpoint` | Fine-tuned checkpoint to load | All (optional) |
| `--embed_size` | Embedding dimension (768 for base, 1024 for XLM-R large) | All (required) |
| `--batch_size` | Batch size for encoding | All (default: 100) |
| `--max_seq_length` | Maximum sequence length | All (default: 128) |
| `--max_query_length` | Maximum query length | LAReQA (default: 64) |
| `--max_answer_length` | Maximum answer length | LAReQA (default: 92) |
| `--pool_type` | Pooling strategy (mean or cls) | BUCC2018, Tatoeba (default: mean) |
| `--pool_skip_special_token` | Exclude special tokens from mean pooling | BUCC2018, Tatoeba |
| `--num_layers` | Number of layers to extract | BUCC2018, Tatoeba (default: 12) |
| `--specific_layer` | Which layer to use for evaluation | BUCC2018, Tatoeba (default: 7) |
| `--dist` | Distance metric (cosine or l2) | BUCC2018, Tatoeba (default: cosine) |
| `--extract_embeds` | Extract and save embeddings | BUCC2018 |
| `--mine_bitext` | Perform bitext mining | BUCC2018 |

Example usage for BUCC2018 is shown in [scripts/run_bucc2018.sh:58-76]().

**Sources:** [third_party/evaluate_retrieval.py:319-454](), [scripts/run_bucc2018.sh:1-79]()

---

## Integration with Benchmark Evaluation

After task-specific evaluation completes, results flow into the main benchmark evaluation system:

```mermaid
graph LR
    EvalRet["evaluate_retrieval.py<br/>Task-specific evaluation"]
    
    BUCCPred["BUCC2018<br/>Predictions:<br/>test-{lang}.tsv"]
    TatoebaPred["Tatoeba<br/>Predictions:<br/>test_{lang}_predictions.txt"]
    LAReQAScore["LAReQA<br/>mAP@20 printed<br/>to stdout"]
    MewslixScore["Mewsli-X<br/>MRR printed<br/>to stdout"]
    
    EvalBench["evaluate.py<br/>Benchmark aggregation"]
    
    XTREME["XTREME Score<br/>Weighted average<br/>across tasks"]
    
    EvalRet --> BUCCPred
    EvalRet --> TatoebaPred
    EvalRet --> LAReQAScore
    EvalRet --> MewslixScore
    
    BUCCPred --> EvalBench
    TatoebaPred --> EvalBench
    LAReQAScore --> EvalBench
    MewslixScore --> EvalBench
    
    EvalBench --> XTREME
```

The unified evaluation script [evaluate.py](#5.2) reads predictions from retrieval tasks and computes the final XTREME score by averaging performance across task groups, with retrieval tasks forming one group.

**Sources:** [third_party/evaluate_retrieval.py:476-812]()

---

# Page: LAReQA (Retrieval Question Answering)

# LAReQA (Retrieval Question Answering)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_eval_lareqa.sh](scripts/run_eval_lareqa.sh)
- [scripts/train_lareqa.sh](scripts/train_lareqa.sh)
- [third_party/processors/lareqa.py](third_party/processors/lareqa.py)
- [third_party/processors/sb_sed.py](third_party/processors/sb_sed.py)
- [third_party/run_retrieval_qa.py](third_party/run_retrieval_qa.py)
- [third_party/utils_lareqa.py](third_party/utils_lareqa.py)

</details>



## Purpose and Scope

LAReQA is a cross-lingual retrieval-based question answering task within the XTREME benchmark. This page documents the data format, dual-encoder architecture, training pipeline, and mAP@20 evaluation methodology specific to LAReQA.

For other retrieval tasks (Mewsli-X entity linking), see [3.1.2](#3.1.2). For bitext mining and sentence retrieval tasks (BUCC2018, Tatoeba), see [3.1.3](#3.1.3). For the unified retrieval evaluation infrastructure used across all retrieval tasks, see [5.1](#5.1).

## Overview

LAReQA adapts the SQuAD question-answering dataset into a retrieval task where the model must retrieve the correct answer sentence from a pool of candidate sentences. The system:

- Trains a dual-encoder model on English SQuAD v1.1 data
- Encodes questions and answer candidates separately
- Retrieves answers using cosine similarity between embeddings
- Evaluates cross-lingually on multiple language-specific SQuAD variants
- Uses mean Average Precision at 20 (mAP@20) as the primary metric

**Sources:** [third_party/run_retrieval_qa.py:1-20](), [scripts/train_lareqa.sh:15-16](), [scripts/run_eval_lareqa.sh:16-18]()

## Data Format and Structure

### SQuAD-Based Format

LAReQA uses SQuAD v1.1 JSON format with additional sentence-level annotations. Each data file contains passages with questions and answers:

| Field | Type | Description |
|-------|------|-------------|
| `data` | List[Passage] | Top-level list of passages |
| `paragraphs` | List[Paragraph] | Paragraphs within each passage |
| `context` | String | Full paragraph text |
| `sentence_breaks` | List[Tuple[int, int]] | (start, end) positions of sentences |
| `qas` | List[QA] | Question-answer pairs for the paragraph |
| `id` | String | Unique question ID (xling_id across languages) |
| `question` | String | Question text |
| `answers` | List[Answer] | Answer annotations (only first used) |
| `answer_start` | Integer | Character offset of answer in context |

**Sources:** [third_party/processors/lareqa.py:215-240](), [third_party/utils_lareqa.py:250-280]()

### Sentence Breaking

The system uses `infer_sentence_breaks` to split paragraphs into sentence-level candidates:

```mermaid
graph LR
    A["Paragraph Text"] --> B["sb_sed.infer_sentence_breaks()"]
    B --> C["Sentence Breaks<br/>(start, end) tuples"]
    C --> D["Extract Answer Sentence"]
    C --> E["Extract All Candidates"]
    D --> F["RetrievalSquadExample"]
    E --> F
```

The sentence breaker handles special cases including abbreviations (Dr., Mrs., etc.), initials, and Wikipedia-specific patterns to achieve ~99.6% F1.

**Sources:** [third_party/processors/sb_sed.py:26-149](), [third_party/processors/lareqa.py:249]()

## Data Structures

### Question and Candidate Classes

```mermaid
classDiagram
    class Question {
        +String question
        +String xling_id
        +String uid
        +String language
        +np.array encoding
        +__init__(question, xling_id, lang)
        +__hash__()
        +__eq__()
    }
    
    class Candidate {
        +String uid
        +String sentence
        +String context
        +String language
        +np.array encoding
        +__init__(sentence, context, lang, context_id, sent_pos)
        +__hash__()
        +__eq__()
    }
    
    class QuestionSet {
        +OrderedDict by_uid
        +Dict by_xling_id
        +Dict by_lang
        +Dict pos
        +add(question)
        +as_list()
        +filter_by_langs(langs)
        +get_encodings()
    }
    
    class CandidateSet {
        +OrderedDict by_uid
        +Dict by_xling_id
        +Dict by_lang
        +Dict pos
        +add_or_retrieve_candidate(candidate)
        +update_xling_id(candidate, xling_id)
        +filter_by_langs(langs)
        +get_encodings()
        +by_xling_id_get_langs(xling_id, langs)
    }
    
    QuestionSet "1" --> "*" Question : contains
    CandidateSet "1" --> "*" Candidate : contains
```

**Key Design:**
- `xling_id` links the same QA pair across languages for cross-lingual evaluation
- `uid` uniquely identifies each question/candidate instance
- `pos` dictionary maps objects to positions in the ordered dictionary for efficient indexing
- Both sets support filtering by language and retrieving encodings as numpy arrays

**Sources:** [third_party/utils_lareqa.py:5-187]()

## Data Processing Pipeline

### From SQuAD JSON to Model Features

```mermaid
graph TB
    subgraph Input["SQuAD JSON Input"]
        JSON["squad/train-v1.1.json<br/>squad/dev-v1.1.json"]
    end
    
    subgraph Processor["RetrievalSquadProcessor"]
        LOAD["get_train_examples()<br/>get_dev_examples()"]
        CREATE["_create_examples()"]
    end
    
    subgraph Examples["RetrievalSquadExample"]
        EX["qas_id<br/>question_text<br/>answer_text<br/>sentence_text<br/>paragraph_text<br/>paragraph_id"]
    end
    
    subgraph Conversion["Feature Conversion"]
        CONV["retrieval_squad_convert_examples_to_features()"]
        TOK["tokenizer.encode_plus()<br/>for question and answer"]
    end
    
    subgraph Features["RetrievalSquadFeatures"]
        FEAT["q_input_ids, q_attention_mask, q_token_type_ids<br/>a_input_ids, a_attention_mask, a_token_type_ids<br/>qas_id, example_index, unique_id"]
    end
    
    subgraph Dataset["PyTorch TensorDataset"]
        TENSORS["6 or 7 tensors<br/>(+example_index for eval)"]
    end
    
    JSON --> LOAD
    LOAD --> CREATE
    CREATE --> EX
    EX --> CONV
    CONV --> TOK
    TOK --> FEAT
    FEAT --> TENSORS
```

**Sources:** [third_party/processors/lareqa.py:191-311](), [third_party/processors/lareqa.py:32-69](), [third_party/processors/lareqa.py:77-187]()

### Processing Steps

1. **Load Examples** ([lareqa.py:199-240]()):
   - `RetrievalSquadProcessor.get_train_examples()` or `get_dev_examples()`
   - Reads JSON and calls `_create_examples()`

2. **Extract Sentences** ([lareqa.py:242-310]()):
   - For each paragraph, use `infer_sentence_breaks()` to identify sentence boundaries
   - For each question-answer pair, find the sentence containing the answer
   - Create `RetrievalSquadExample` with question, answer sentence, and full paragraph context

3. **Convert to Features** ([lareqa.py:32-69]()):
   - `retrieval_squad_convert_example_to_features()` tokenizes separately:
     - **Question**: `tokenizer.encode_plus(question_text, max_length=max_query_length)`
     - **Answer**: `tokenizer.encode_plus(sentence_text + paragraph_text, max_length=max_answer_length)`
   - Note: answer includes both sentence and paragraph for context

4. **Build Dataset** ([lareqa.py:152-184]()):
   - Convert to PyTorch tensors
   - Training dataset: 6 tensors (q_input_ids, q_attention_mask, q_token_type_ids, a_input_ids, a_attention_mask, a_token_type_ids)
   - Evaluation dataset: 7 tensors (adds example_index for result tracking)

**Sources:** [third_party/processors/lareqa.py:32-311]()

## Model Architecture

### Dual-Encoder Design

LAReQA uses specialized retrieval models that encode questions and answers into a shared embedding space:

```mermaid
graph TB
    subgraph Input["Input Batch"]
        Q["Question Tokens<br/>q_input_ids<br/>q_attention_mask<br/>q_token_type_ids"]
        A["Answer Tokens<br/>a_input_ids<br/>a_attention_mask<br/>a_token_type_ids"]
    end
    
    subgraph Encoders["Dual Encoders (Shared Weights)"]
        QENC["Question Encoder<br/>BertModel / XLMRobertaModel"]
        AENC["Answer Encoder<br/>BertModel / XLMRobertaModel"]
    end
    
    subgraph Pooling["CLS Token Pooling"]
        QPOOL["Question CLS Token<br/>[batch, hidden_size]"]
        APOOL["Answer CLS Token<br/>[batch, hidden_size]"]
    end
    
    subgraph Loss["Contrastive Loss"]
        SIM["Compute Similarity Matrix<br/>q_encodings @ a_encodings.T"]
        LABELS["Positive pairs on diagonal"]
        CE["Cross-Entropy Loss"]
    end
    
    Q --> QENC
    A --> AENC
    QENC --> QPOOL
    AENC --> APOOL
    QPOOL --> SIM
    APOOL --> SIM
    SIM --> LABELS
    LABELS --> CE
```

**Sources:** [third_party/bert.py]() (referenced in run_retrieval_qa.py:39), [third_party/xlm_roberta.py]() (referenced in run_retrieval_qa.py:41)

### Model Classes

| Model Type | Config Class | Model Class | Tokenizer Class | Embedding Dimension |
|------------|-------------|-------------|-----------------|---------------------|
| `bert-retrieval` | `BertConfig` | `BertForRetrieval` | `BertTokenizer` | 768 |
| `xlmr-retrieval` | `XLMRobertaConfig` | `XLMRobertaForRetrieval` | `XLMRobertaTokenizer` | 1024 (large) |

**Key Characteristics:**
- Both encoders share the same underlying transformer weights
- CLS token pooling extracts fixed-size representations
- Cosine distance used for retrieval (specified via `--dist cosine` in evaluation)
- XLM-RoBERTa variant requires `--do_lower_case` flag

**Sources:** [third_party/run_retrieval_qa.py:52-62](), [scripts/train_lareqa.sh:36-42](), [scripts/run_eval_lareqa.sh:37-45]()

## Training Pipeline

### Training Script Workflow

```mermaid
graph TB
    subgraph Setup["Initialization"]
        ARGS["Parse Arguments<br/>Model, data paths, hyperparams"]
        DEVICE["Setup CUDA/Distributed Training"]
        MODEL["Load Pretrained Model<br/>BertForRetrieval / XLMRobertaForRetrieval"]
        TOK["Load Tokenizer"]
    end
    
    subgraph Data["Data Loading"]
        LOAD["load_and_cache_examples()"]
        CACHE["Check cached features"]
        PROC["RetrievalSquadProcessor"]
        CONVERT["retrieval_squad_convert_examples_to_features()"]
        DATASET["TensorDataset"]
    end
    
    subgraph Training["Training Loop"]
        SAMPLER["RandomSampler / DistributedSampler"]
        DATALOADER["DataLoader"]
        OPTIM["AdamW Optimizer"]
        SCHED["Linear Warmup Scheduler"]
        EPOCH["For each epoch"]
        BATCH["For each batch"]
        FORWARD["model(q_*, a_*) → loss"]
        BACKWARD["loss.backward()"]
        STEP["optimizer.step()"]
        CKPT["Save checkpoints every save_steps"]
    end
    
    subgraph Evaluation["Optional Evaluation"]
        EVAL["evaluate() during training"]
        LOSS["Compute avg_loss on dev set"]
    end
    
    ARGS --> DEVICE
    DEVICE --> MODEL
    MODEL --> TOK
    TOK --> LOAD
    LOAD --> CACHE
    CACHE -->|Miss| PROC
    PROC --> CONVERT
    CONVERT --> DATASET
    CACHE -->|Hit| DATASET
    DATASET --> SAMPLER
    SAMPLER --> DATALOADER
    DATALOADER --> OPTIM
    OPTIM --> SCHED
    SCHED --> EPOCH
    EPOCH --> BATCH
    BATCH --> FORWARD
    FORWARD --> BACKWARD
    BACKWARD --> STEP
    STEP --> CKPT
    STEP --> EVAL
```

**Sources:** [third_party/run_retrieval_qa.py:391-717]()

### Key Training Parameters

The training script `train_lareqa.sh` uses the following default hyperparameters:

| Parameter | Default Value | Description |
|-----------|--------------|-------------|
| `MAX_SEQ_LEN` | 352 | Total sequence length (query + answer) |
| `MAX_QUERY_LEN` | 96 | Maximum question length in tokens |
| `MAX_ANSWER_LEN` | 256 | Maximum answer+context length in tokens |
| `NUM_EPOCHS` | 3.0 | Number of training epochs |
| `LR` | 2e-5 | Learning rate |
| `PER_GPU_BATCH_SIZE` | 4 | Batch size per GPU |
| `GRAD_ACC_STEPS` | 4 | Gradient accumulation steps |
| `--warmup_steps` | 0 | No warmup by default |
| `--weight_decay` | 0.0 | No weight decay |
| `--logging_steps` | 1000 | Log metrics every 1000 steps |
| `--save_steps` | 1000 | Save checkpoint every 1000 steps |

**Effective batch size:** `PER_GPU_BATCH_SIZE × GRAD_ACC_STEPS × NUM_GPUS = 4 × 4 × 1 = 16` (single GPU)

**Sources:** [scripts/train_lareqa.sh:26-73]()

### Training Data

```python
# Training file: English SQuAD v1.1
--train_file $DATA_DIR/squad/train-v1.1.json
--predict_file $DATA_DIR/squad/dev-v1.1.json
--train_lang en
--eval_lang en
```

The model is trained exclusively on English data, enabling zero-shot cross-lingual transfer during evaluation.

**Sources:** [scripts/train_lareqa.sh:55-72]()

### Training Function Details

The `train()` function ([run_retrieval_qa.py:77-259]()) implements the training loop:

1. **Setup** ([run_retrieval_qa.py:79-104]()):
   - Initialize TensorBoard writer
   - Create data loader with appropriate sampler
   - Calculate total training steps
   - Setup AdamW optimizer with linear warmup scheduler

2. **FP16 Support** ([run_retrieval_qa.py:114-120]()):
   - Optional NVIDIA Apex mixed precision training
   - Controlled via `--fp16` and `--fp16_opt_level` flags

3. **Distributed Training** ([run_retrieval_qa.py:122-130]()):
   - Multi-GPU with `torch.nn.DataParallel`
   - Distributed with `torch.nn.parallel.DistributedDataParallel`

4. **Batch Processing** ([run_retrieval_qa.py:175-219]()):
   - Extract question and answer features from batch
   - Forward pass through model: `outputs = model(**inputs)`
   - Loss is first element of outputs: `loss = outputs[0]`
   - Backward pass with gradient accumulation

5. **Checkpointing** ([run_retrieval_qa.py:232-247]()):
   - Save model, tokenizer, optimizer, and scheduler states
   - Checkpoint naming: `checkpoint-{global_step}`

**Sources:** [third_party/run_retrieval_qa.py:77-259]()

## Evaluation Process

### Evaluation Script Workflow

```mermaid
graph TB
    subgraph Load["Model Loading"]
        CKPT["Load Fine-tuned Checkpoint<br/>e.g., checkpoint-9000"]
        MODEL["BertForRetrieval / XLMRobertaForRetrieval"]
    end
    
    subgraph Extract["Embedding Extraction"]
        SCRIPT["evaluate_retrieval.py --extract_embeds"]
        QSET["Load QuestionSet from data"]
        CSET["Load CandidateSet from data"]
        QENC["Encode all questions → question_encodings.npy"]
        CENC["Encode all candidates → candidate_encodings.npy"]
    end
    
    subgraph Retrieval["Similarity Search"]
        SIM["Compute cosine similarity<br/>questions @ candidates.T"]
        RANK["Rank candidates per question"]
        TOP20["Retrieve top-20 candidates"]
    end
    
    subgraph Metrics["Metric Computation"]
        GOLD["Identify gold candidates<br/>by xling_id"]
        AP["Compute AP@20 per question"]
        MAP["Mean AP@20 across questions"]
    end
    
    CKPT --> MODEL
    MODEL --> SCRIPT
    SCRIPT --> QSET
    SCRIPT --> CSET
    QSET --> QENC
    CSET --> CENC
    QENC --> SIM
    CENC --> SIM
    SIM --> RANK
    RANK --> TOP20
    TOP20 --> GOLD
    GOLD --> AP
    AP --> MAP
```

**Sources:** [scripts/run_eval_lareqa.sh:1-69](), [third_party/utils_lareqa.py:348-383]()

### Evaluation Steps

1. **Checkpoint Selection** ([run_eval_lareqa.sh:24-26]()):
   - Default checkpoints based on validation performance
   - mBERT: `checkpoint-9000`
   - XLM-R: `checkpoint-10000`

2. **Embedding Extraction** ([run_eval_lareqa.sh:54-68]()):
   ```bash
   python evaluate_retrieval.py \
     --model_type $MODEL_TYPE \
     --model_name_or_path $MODEL_PATH \
     --embed_size $DIM \
     --task_name lareqa \
     --pool_type cls \
     --extract_embeds \
     --dist cosine
   ```

3. **Data Loading** ([utils_lareqa.py:219-247]()):
   - `load_data()` reads SQuAD JSON files per language
   - Creates `QuestionSet` and `CandidateSet` with cross-lingual IDs
   - Each candidate corresponds to one sentence from the corpus

4. **Encoding** ([utils_lareqa.py:189-217]()):
   - `set_encodings()` populates encoding fields in Question/Candidate objects
   - Questions encoded in chunks of 100
   - Candidates encoded in chunks of 50

5. **mAP@20 Calculation** ([utils_lareqa.py:362-383]()):
   ```python
   def mean_avg_prec_at_k(question_set, candidate_set, k=20):
       # For each question:
       # 1. Compute similarity with all candidates
       # 2. Rank candidates by similarity
       # 3. Identify gold candidates via xling_id
       # 4. Compute AP@20
       # Return mean across all questions
   ```

**Sources:** [scripts/run_eval_lareqa.sh:54-68](), [third_party/utils_lareqa.py:189-383]()

### Average Precision at K

The AP@k metric ([utils_lareqa.py:348-359]()) measures ranking quality:

```python
def average_precision_at_k(targets, ranked_predictions, k=20):
    """
    For each relevant item in top-k:
    - Compute precision at that position
    - Average precisions weighted by number of relevant items
    """
    score = 0.0
    hits = 0.0
    for i, pred in enumerate(ranked_predictions[:k]):
        if pred in targets and pred not in ranked_predictions[:i]:
            hits += 1.0
            score += hits / (i + 1.0)
    return score / min(len(targets), k)
```

**mAP@20** averages AP@20 across all questions in the evaluation set.

**Sources:** [third_party/utils_lareqa.py:348-359]()

## Cross-Lingual Evaluation

LAReQA supports zero-shot cross-lingual evaluation through its xling_id system:

| Language Code | Evaluation Data |
|--------------|-----------------|
| `en` | English SQuAD |
| `es` | Spanish SQuAD |
| `de` | German SQuAD |
| `ar` | Arabic SQuAD |
| `hi` | Hindi SQuAD |
| `vi` | Vietnamese SQuAD |
| `zh` | Chinese SQuAD |

**Cross-lingual Setup:**
- Questions and candidates can be from different languages
- `xling_id` links equivalent QA pairs across languages
- Enables evaluation of question translation (e.g., English question → German answer)
- Filters applied via `QuestionSet.filter_by_langs()` and `CandidateSet.filter_by_langs()`

**Sources:** [third_party/utils_lareqa.py:96-101](), [third_party/utils_lareqa.py:148-160](), [third_party/utils_lareqa.py:166-186]()

## File Organization

| File Path | Purpose |
|-----------|---------|
| [third_party/run_retrieval_qa.py]() | Main training script with model loading, training loop, evaluation |
| [third_party/processors/lareqa.py]() | Data processor, example/feature classes, feature conversion |
| [third_party/utils_lareqa.py]() | Question/Candidate data structures, encoding utilities, mAP metric |
| [third_party/processors/sb_sed.py]() | Sentence breaking utility for extracting answer sentences |
| [scripts/train_lareqa.sh]() | Shell script to launch training with default hyperparameters |
| [scripts/run_eval_lareqa.sh]() | Shell script to run evaluation on trained checkpoint |
| [third_party/bert.py]() | `BertForRetrieval` model implementation (referenced) |
| [third_party/xlm_roberta.py]() | `XLMRobertaForRetrieval` model implementation (referenced) |

**Sources:** File paths listed in table above

---

# Page: Mewsli-X (Entity Linking)

# Mewsli-X (Entity Linking)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_eval_mewslix.sh](scripts/run_eval_mewslix.sh)
- [scripts/train_mewslix.sh](scripts/train_mewslix.sh)
- [third_party/processors/mewslix.py](third_party/processors/mewslix.py)
- [third_party/run_retrieval_el.py](third_party/run_retrieval_el.py)
- [third_party/utils_mewslix.py](third_party/utils_mewslix.py)

</details>



## Purpose and Scope

This document covers the **Mewsli-X** entity linking task, which is one of the four retrieval tasks in the XTREME benchmark. Mewsli-X evaluates cross-lingual entity linking by training models to match entity mentions in context with entity descriptions from Wikipedia. The task uses a dual-encoder architecture to learn embeddings for both mentions-in-context and entity descriptions, then performs nearest-neighbor search to link mentions to entities.

For information about the unified retrieval evaluation system that processes Mewsli-X predictions, see [Retrieval Evaluation](#5.1). For other retrieval tasks (LAReQA, BUCC2018, Tatoeba), see [BUCC2018 and Tatoeba](#3.1.3) and [LAReQA](#3.1.1). For general retrieval task concepts, see [Retrieval Tasks](#3.1).

---

## Task Overview

Mewsli-X is a **cross-lingual entity linking** task that evaluates zero-shot transfer. Models are trained on English Wikipedia mention-entity pairs and evaluated on 11 languages: Arabic (ar), German (de), English (en), Spanish (es), Farsi (fa), Japanese (ja), Polish (pl), Romanian (ro), Tamil (ta), Turkish (tr), and Ukrainian (uk).

The task structure:
- **Training**: English Wikipedia mention-entity pairs in `wikipedia_pairs-train.jsonl`
- **Development**: English pairs in `wikipedia_pairs-dev.jsonl`
- **Evaluation**: Per-language test files with mentions in 11 languages
- **Metric**: Mean Reciprocal Rank at top-K predictions (MRR@20)

Sources: [scripts/train_mewslix.sh:1-86](), [third_party/utils_mewslix.py:28-33]()

---

## Data Schema and Structures

Mewsli-X defines a hierarchical data schema for entity linking, implemented as frozen dataclasses in `utils_mewslix.py`. The schema captures mentions in context, entity descriptions, and their relationships.

### Core Data Classes

```mermaid
graph TB
    subgraph "Input Data"
        MEP["MentionEntityPair"]
    end
    
    subgraph "Mention Side"
        CM["ContextualMention"]
        M["Mention"]
        CTX["Context"]
        MS["mention_span: TextSpan"]
        CTXT["text: str"]
        CTXS["sentence_spans: Tuple[Span]"]
    end
    
    subgraph "Entity Side"
        E["Entity"]
        ED["description: str"]
        ES["sentence_spans: Tuple[Span]"]
        ETITLE["title: str"]
        EID["entity_id: str"]
    end
    
    subgraph "Base Types"
        SPAN["Span<br/>start: int, end: int"]
        TSPAN["TextSpan<br/>extends Span<br/>+ text: str"]
    end
    
    MEP -->|"contextual_mention"| CM
    MEP -->|"entity"| E
    
    CM -->|"mention"| M
    CM -->|"context"| CTX
    
    M -->|"mention_span"| MS
    M -->|"entity_id"| EID
    
    CTX -->|"text"| CTXT
    CTX -->|"sentence_spans"| CTXS
    
    E -->|"description"| ED
    E -->|"sentence_spans"| ES
    E -->|"title"| ETITLE
    
    MS -.->|"is a"| TSPAN
    TSPAN -.->|"extends"| SPAN
```

**Diagram: Mewsli-X Data Schema Hierarchy**

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `MentionEntityPair` | Top-level training example | `contextual_mention`, `entity` |
| `ContextualMention` | Mention in document context | `mention`, `context` |
| `Mention` | Single entity mention | `example_id`, `mention_span`, `entity_id` |
| `Context` | Document text fragment | `text`, `sentence_spans`, `language`, `document_id` |
| `Entity` | Entity representation | `entity_id`, `title`, `description`, `sentence_spans` |
| `TextSpan` | Span with text | `start`, `end`, `text` |
| `Span` | Character offset range | `start`, `end` |

Sources: [third_party/utils_mewslix.py:45-513]()

### Example Data Structure

A typical training example in `wikipedia_pairs-train.jsonl` represents a mention-entity pair:

```
{
  "contextual_mention": {
    "context": {
      "document_title": "...",
      "text": "The verdict came back for Smith, who stepped down...",
      "sentence_spans": [{"start": 0, "end": 54}],
      "language": "en"
    },
    "mention": {
      "example_id": "mewsli-9_en_000123",
      "mention_span": {"start": 26, "end": 31, "text": "Smith"},
      "entity_id": "Q12345"
    }
  },
  "entity": {
    "entity_id": "Q12345",
    "title": "John Smith",
    "description": "John Smith (born 1960) is an American politician...",
    "sentence_spans": [{"start": 0, "end": 51}],
    "description_language": "en"
  }
}
```

Sources: [third_party/utils_mewslix.py:484-513]()

---

## Data Processing Pipeline

### WikiELProcessor

The `WikiELProcessor` class handles loading and processing Mewsli-X data files. It implements the standard processor interface used across XTREME tasks.

```mermaid
graph LR
    subgraph "Input Files"
        TRAIN["wikipedia_pairs-train.jsonl"]
        DEV["wikipedia_pairs-dev.jsonl"]
    end
    
    subgraph "WikiELProcessor"
        GET_TRAIN["get_train_examples()"]
        GET_DEV["get_dev_examples()"]
        LOAD["utils_mewslix.load_jsonl()"]
    end
    
    subgraph "Output"
        EXAMPLES["List[MentionEntityPair]"]
    end
    
    TRAIN --> GET_TRAIN
    DEV --> GET_DEV
    
    GET_TRAIN --> LOAD
    GET_DEV --> LOAD
    
    LOAD --> EXAMPLES
```

**Diagram: WikiELProcessor Data Loading Flow**

Sources: [third_party/processors/mewslix.py:197-240]()

### Feature Conversion

The `convert_wikipedia_examples_to_features()` function transforms `MentionEntityPair` examples into model-ready features using preprocessing and tokenization.

```mermaid
graph TB
    subgraph "Input"
        MEP["MentionEntityPair"]
    end
    
    subgraph "Preprocessing"
        PREP_M["preprocess_mention()"]
        PREP_E["preprocess_entity_description()"]
    end
    
    subgraph "Tokenization"
        TOK_Q["tokenizer.encode_plus()<br/>for mention"]
        TOK_A["tokenizer.encode_plus()<br/>for entity"]
    end
    
    subgraph "Output Features"
        RF["RetrievalSquadFeatures"]
        Q_IDS["q_input_ids"]
        Q_ATT["q_attention_mask"]
        Q_TYPE["q_token_type_ids"]
        A_IDS["a_input_ids"]
        A_ATT["a_attention_mask"]
        A_TYPE["a_token_type_ids"]
    end
    
    MEP -->|"contextual_mention"| PREP_M
    MEP -->|"entity"| PREP_E
    
    PREP_M --> TOK_Q
    PREP_E --> TOK_A
    
    TOK_Q --> Q_IDS
    TOK_Q --> Q_ATT
    TOK_Q --> Q_TYPE
    
    TOK_A --> A_IDS
    TOK_A --> A_ATT
    TOK_A --> A_TYPE
    
    Q_IDS --> RF
    Q_ATT --> RF
    Q_TYPE --> RF
    A_IDS --> RF
    A_ATT --> RF
    A_TYPE --> RF
```

**Diagram: Feature Conversion Pipeline**

Sources: [third_party/processors/mewslix.py:30-69](), [third_party/processors/mewslix.py:77-194]()

### Mention Preprocessing

The `preprocess_mention()` function creates a query string from a `ContextualMention` by:
1. Truncating context to the sentence containing the mention
2. Marking the mention span with delimiters `{ }` 
3. Prepending the mention text to prevent truncation
4. Normalizing whitespace

Example transformation:
```
Input: "The verdict came back for Smith, who stepped down..."
       with mention "Smith" at [26:31]

Output: "Smith: The verdict came back for { Smith }, who stepped down..."
```

Sources: [third_party/utils_mewslix.py:562-611]()

### Entity Description Preprocessing

The `preprocess_entity_description()` function extracts and normalizes the entity description by concatenating all sentences and normalizing whitespace.

Sources: [third_party/utils_mewslix.py:613-618]()

---

## Training Pipeline

### Training Script and Configuration

The `train_mewslix.sh` script configures and launches training with model-specific hyperparameters.

| Model | `MODEL_TYPE` | Learning Rate | Batch Size | Max Length | Epochs |
|-------|-------------|---------------|------------|------------|--------|
| `bert-base-multilingual-cased` | `bert-retrieval` | 2e-5 | 64 | 64 | 2 |
| `xlm-roberta-large` | `xlmr-retrieval` | 1e-5 | 8 | 64 | 2 |

Key configuration:
- **Training language**: English only (`--train_lang en`)
- **Evaluation language**: English only (`--eval_lang en`)
- **Training files**: `wikipedia_pairs-train.jsonl`, `wikipedia_pairs-dev.jsonl`
- **Zero warmup steps**: `--warmup_steps 0`
- **No weight decay**: `--weight_decay 0.0`

Sources: [scripts/train_mewslix.sh:26-82]()

### Training Flow in run_retrieval_el.py

```mermaid
graph TB
    subgraph "Initialization"
        ARGS["Parse Arguments"]
        MODEL_LOAD["Load Model & Tokenizer"]
        DATA_LOAD["load_and_cache_examples()"]
    end
    
    subgraph "Training Loop - train()"
        BATCH["Batch: tuple of 6 tensors"]
        INPUTS["Construct inputs dict"]
        FORWARD["model(**inputs)"]
        LOSS["loss, q_encodings, a_encodings"]
        BACKWARD["loss.backward()"]
        OPTIM["optimizer.step()"]
    end
    
    subgraph "Evaluation - evaluate()"
        EVAL_BATCH["Process batches"]
        EVAL_FORWARD["model(**inputs)"]
        EVAL_LOSS["Compute avg_loss"]
    end
    
    subgraph "Checkpointing"
        SAVE["Save model checkpoint"]
        SAVE_OPT["Save optimizer state"]
    end
    
    ARGS --> MODEL_LOAD
    MODEL_LOAD --> DATA_LOAD
    DATA_LOAD --> BATCH
    
    BATCH --> INPUTS
    INPUTS --> FORWARD
    FORWARD --> LOSS
    LOSS --> BACKWARD
    BACKWARD --> OPTIM
    
    OPTIM -->|"every logging_steps"| EVAL_BATCH
    OPTIM -->|"every save_steps"| SAVE
    
    EVAL_BATCH --> EVAL_FORWARD
    EVAL_FORWARD --> EVAL_LOSS
    
    SAVE --> SAVE_OPT
```

**Diagram: Training Loop in run_retrieval_el.py**

Sources: [third_party/run_retrieval_el.py:77-261](), [third_party/run_retrieval_el.py:264-321]()

### Input Batch Structure

Each training batch contains 6 tensors (7 during evaluation):

| Index | Tensor | Description |
|-------|--------|-------------|
| 0 | `q_input_ids` | Tokenized mention query IDs |
| 1 | `q_attention_mask` | Attention mask for query |
| 2 | `q_token_type_ids` | Token type IDs for query (None for XLM-R) |
| 3 | `a_input_ids` | Tokenized entity description IDs |
| 4 | `a_attention_mask` | Attention mask for entity |
| 5 | `a_token_type_ids` | Token type IDs for entity (None for XLM-R) |
| 6 | `example_indices` | Example indices (evaluation only) |

Sources: [third_party/run_retrieval_el.py:185-192](), [third_party/run_retrieval_el.py:296-306]()

### Model Architecture: Dual-Encoder

The training script uses specialized retrieval models that implement a dual-encoder architecture:

```mermaid
graph TB
    subgraph "Inputs"
        Q_IN["Query Inputs<br/>q_input_ids<br/>q_attention_mask<br/>q_token_type_ids"]
        A_IN["Answer Inputs<br/>a_input_ids<br/>a_attention_mask<br/>a_token_type_ids"]
    end
    
    subgraph "BertForRetrieval / XLMRobertaForRetrieval"
        Q_ENC["Query Encoder<br/>BERT/XLM-R"]
        A_ENC["Answer Encoder<br/>BERT/XLM-R<br/>(shared weights)"]
        POOL["Pooling Layer<br/>(CLS token)"]
    end
    
    subgraph "Outputs"
        Q_EMB["q_encodings<br/>(query embeddings)"]
        A_EMB["a_encodings<br/>(answer embeddings)"]
        LOSS["Contrastive Loss"]
    end
    
    Q_IN --> Q_ENC
    A_IN --> A_ENC
    
    Q_ENC --> POOL
    A_ENC --> POOL
    
    POOL --> Q_EMB
    POOL --> A_EMB
    
    Q_EMB --> LOSS
    A_EMB --> LOSS
```

**Diagram: Dual-Encoder Architecture for Entity Linking**

The model classes are defined in:
- `BertForRetrieval`: Implements dual-encoder with BERT backbone
- `XLMRobertaForRetrieval`: Implements dual-encoder with XLM-RoBERTa backbone

Both use the same encoder with shared weights to embed both queries (mentions) and answers (entity descriptions) into a common embedding space. During training, the model learns to maximize similarity between correct mention-entity pairs through contrastive loss.

Sources: [third_party/run_retrieval_el.py:58-62](), [third_party/run_retrieval_el.py:194-196]()

### Model Classes Configuration

```mermaid
graph LR
    subgraph "MODEL_CLASSES Dict"
        KEY1["'bert-retrieval'"]
        KEY2["'xlmr-retrieval'"]
    end
    
    subgraph "BERT Components"
        BERT_CFG["BertConfig"]
        BERT_MODEL["BertForRetrieval"]
        BERT_TOK["BertTokenizer"]
    end
    
    subgraph "XLM-R Components"
        XLMR_CFG["XLMRobertaConfig"]
        XLMR_MODEL["XLMRobertaForRetrieval"]
        XLMR_TOK["XLMRobertaTokenizer"]
    end
    
    KEY1 --> BERT_CFG
    KEY1 --> BERT_MODEL
    KEY1 --> BERT_TOK
    
    KEY2 --> XLMR_CFG
    KEY2 --> XLMR_MODEL
    KEY2 --> XLMR_TOK
```

**Diagram: Model Classes Dictionary**

Sources: [third_party/run_retrieval_el.py:58-62]()

---

## Evaluation Pipeline

### Evaluation Script Configuration

The `run_eval_mewslix.sh` script performs evaluation by extracting embeddings and computing retrieval metrics.

```mermaid
graph TB
    subgraph "Input"
        MODEL["Model Directory<br/>or Pretrained Name"]
        DATA["Data Files"]
    end
    
    subgraph "Configuration"
        DETECT["Detect Model Type"]
        SET_DIM["Set Embedding Dimension"]
        SET_CASE["Set Casing Flag"]
    end
    
    subgraph "evaluate_retrieval.py"
        EXTRACT["Extract Embeddings"]
        SEARCH["FAISS Similarity Search"]
        COMPUTE["Compute MRR@K"]
    end
    
    subgraph "Output"
        RESULTS["Evaluation Results"]
        LOG["eval.log"]
    end
    
    MODEL --> DETECT
    DATA --> EXTRACT
    
    DETECT --> SET_DIM
    DETECT --> SET_CASE
    
    SET_DIM --> EXTRACT
    SET_CASE --> EXTRACT
    
    EXTRACT --> SEARCH
    SEARCH --> COMPUTE
    COMPUTE --> RESULTS
    RESULTS --> LOG
```

**Diagram: Evaluation Pipeline Flow**

| Model | `MODEL_TYPE` | `DIM` | `DO_LOWER_CASE` |
|-------|-------------|-------|-----------------|
| `bert-base-multilingual-cased*` | `bert-retrieval` | 768 | (empty) |
| `xlm-roberta-large*` | `xlmr-retrieval` | 1024 | `--do_lower_case` |

Sources: [scripts/run_eval_mewslix.sh:1-65]()

### Evaluation Process

The evaluation calls `evaluate_retrieval.py` with these key parameters:

```bash
python evaluate_retrieval.py \
  --model_type $MODEL_TYPE \
  --model_name_or_path $MODEL \
  --embed_size $DIM \
  --batch_size 100 \
  --task_name mewslix \
  --pool_type cls \
  --max_seq_length 64 \
  --dist cosine \
  $DO_LOWER_CASE
```

The evaluation script:
1. Loads test data for each language
2. Extracts embeddings for mentions and entities
3. Builds FAISS index for entity embeddings
4. Performs nearest-neighbor search
5. Computes MRR@20 for each language
6. Reports macro-averaged score

Sources: [scripts/run_eval_mewslix.sh:53-65]()

### MRR@K Metric

Mean Reciprocal Rank at K (MRR@K) measures how highly the correct entity is ranked in the top-K predictions.

**Formula:**
```
MRR@K = (1/N) × Σ (1 / rank_i)
```

where:
- N = number of test examples
- rank_i = position of the correct entity in predictions (1-indexed)
- If correct entity not in top-K, contribution is 0

The metric is computed per language, then macro-averaged across all 11 test languages.

```mermaid
graph LR
    subgraph "Per-Language Scores"
        AR["Arabic MRR"]
        DE["German MRR"]
        EN["English MRR"]
        ES["Spanish MRR"]
        FA["Farsi MRR"]
        JA["Japanese MRR"]
        PL["Polish MRR"]
        RO["Romanian MRR"]
        TA["Tamil MRR"]
        TR["Turkish MRR"]
        UK["Ukrainian MRR"]
    end
    
    subgraph "Aggregation"
        SUM["Sum all MRR scores"]
        AVG["Divide by 11"]
    end
    
    subgraph "Final Score"
        MACRO["Macro-Averaged MRR@20"]
    end
    
    AR --> SUM
    DE --> SUM
    EN --> SUM
    ES --> SUM
    FA --> SUM
    JA --> SUM
    PL --> SUM
    RO --> SUM
    TA --> SUM
    TR --> SUM
    UK --> SUM
    
    SUM --> AVG
    AVG --> MACRO
```

**Diagram: MRR@K Aggregation Across Languages**

Sources: [third_party/utils_mewslix.py:623-696](), [third_party/utils_mewslix.py:698-771]()

### Evaluation Functions

The evaluation functions in `utils_mewslix.py` provide the scoring implementation:

| Function | Purpose | Inputs | Output |
|----------|---------|--------|--------|
| `mean_reciprocal_rank()` | Compute MRR for single language | `golds`, `predictions` | float |
| `evaluate()` | Evaluate one set of predictions | `gold_data`, `predictions`, `k` | float (MRR@K) |
| `evaluate_all()` | Evaluate all languages | `gold_file_pattern`, `pred_file_pattern`, `k` | float (macro-avg) |

**Gold Data Format:** Dictionary mapping `example_id` → `[entity_id]` (singleton list)

**Prediction Format:** Dictionary mapping `example_id` → `[entity_id_1, entity_id_2, ..., entity_id_k]` (ranked list)

Sources: [third_party/utils_mewslix.py:623-650](), [third_party/utils_mewslix.py:652-696](), [third_party/utils_mewslix.py:698-771]()

---

## Integration with Retrieval Evaluation System

Mewsli-X integrates with the unified retrieval evaluation infrastructure described in [Retrieval Evaluation](#5.1). The `evaluate_retrieval.py` script handles:

1. **Embedding Extraction:** Uses the trained model to encode mentions and entities
2. **Index Building:** Creates FAISS index for efficient similarity search
3. **Retrieval:** Finds top-K nearest entity embeddings for each mention
4. **Scoring:** Calls `utils_mewslix.evaluate_all()` to compute MRR@20

The evaluation outputs per-language results and macro-averaged scores in the format expected by the benchmark evaluation system.

Sources: [scripts/run_eval_mewslix.sh:53-65]()

---

## File Structure Summary

```mermaid
graph TB
    subgraph "Training Scripts"
        TRAIN_SH["scripts/train_mewslix.sh"]
        TRAIN_PY["third_party/run_retrieval_el.py"]
    end
    
    subgraph "Evaluation Scripts"
        EVAL_SH["scripts/run_eval_mewslix.sh"]
        EVAL_PY["third_party/evaluate_retrieval.py"]
    end
    
    subgraph "Data Processing"
        PROC["processors/mewslix.py"]
        UTILS["utils_mewslix.py"]
    end
    
    subgraph "Model Code"
        BERT_RET["bert.py<br/>BertForRetrieval"]
        XLMR_RET["xlm_roberta.py<br/>XLMRobertaForRetrieval"]
    end
    
    subgraph "Data Files"
        TRAIN_DATA["download/mewslix/<br/>wikipedia_pairs-train.jsonl"]
        DEV_DATA["download/mewslix/<br/>wikipedia_pairs-dev.jsonl"]
        TEST_DATA["download/mewslix/<br/>test-{lang}.json"]
    end
    
    TRAIN_SH --> TRAIN_PY
    TRAIN_PY --> PROC
    TRAIN_PY --> UTILS
    TRAIN_PY --> BERT_RET
    TRAIN_PY --> XLMR_RET
    
    EVAL_SH --> EVAL_PY
    EVAL_PY --> UTILS
    
    PROC --> UTILS
    
    TRAIN_DATA --> PROC
    DEV_DATA --> PROC
    TEST_DATA --> EVAL_PY
```

**Diagram: Mewsli-X File Dependencies**

Sources: All files listed above

---

## Key Implementation Details

### Context Truncation

The `truncate()` method on `ContextualMention` and `Context` provides sentence-level context windowing. For Mewsli-X preprocessing, mentions are truncated to `window_size=0` (1 sentence only) to fit within the 64-token maximum sequence length.

Sources: [third_party/utils_mewslix.py:298-362](), [third_party/utils_mewslix.py:448-482](), [third_party/utils_mewslix.py:580-581]()

### Marker Escaping

The preprocessing handles pre-existing marker symbols `{` and `}` in text by escaping them to `(` and `)` using regex substitution to prevent conflicts with mention span markers.

Sources: [third_party/utils_mewslix.py:20-24](), [third_party/utils_mewslix.py:587-593]()

### Shared Encoder Weights

Both `BertForRetrieval` and `XLMRobertaForRetrieval` use a single encoder with shared weights to embed both queries and answers. This siamese architecture ensures the embeddings exist in a common space for similarity comparison.

Sources: [third_party/run_retrieval_el.py:58-62]()

### Caching

The training script implements feature caching to speed up repeated runs. Cached features are stored as:
```
cached_wikipedia_el_{train/dev}_{model}_{max_seq_length}_{language}
```

Sources: [third_party/run_retrieval_el.py:330-343]()

---

# Page: BUCC2018 and Tatoeba

# BUCC2018 and Tatoeba

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_bucc2018.sh](scripts/run_bucc2018.sh)
- [third_party/evaluate_retrieval.py](third_party/evaluate_retrieval.py)
- [third_party/processors/pawsx.py](third_party/processors/pawsx.py)
- [third_party/utils_retrieve.py](third_party/utils_retrieve.py)

</details>



## Purpose and Scope

This document describes the BUCC2018 bitext mining task and the Tatoeba sentence retrieval task, two of the four retrieval tasks in the XTREME benchmark. Both tasks evaluate cross-lingual sentence representations by extracting embeddings from multilingual models and performing similarity-based retrieval without task-specific fine-tuning.

For information about the other retrieval tasks (LAReQA and Mewsli-X) which use specialized dual-encoder architectures, see [LAReQA](#3.1.1) and [Mewsli-X](#3.1.2). For general retrieval evaluation infrastructure, see [Retrieval Evaluation](#5.1). For shared retrieval utilities, see [Retrieval Utilities](#6.1).

## Task Overview

Both BUCC2018 and Tatoeba are evaluated using the same entry point in [third_party/evaluate_retrieval.py]() but with different evaluation methodologies:

| Aspect | BUCC2018 | Tatoeba |
|--------|----------|---------|
| **Task Type** | Bitext mining | Sentence retrieval |
| **Objective** | Find parallel sentence pairs in two languages | Find closest English translation for each source sentence |
| **Evaluation** | F1 score with threshold optimization | Accuracy (exact match) |
| **Search Direction** | Bidirectional (forward + backward) | Unidirectional (source → target) |
| **Data Splits** | dev, test | test only |
| **Languages** | 4 pairs: {de,fr,ru,zh}-en | 36 languages paired with en |
| **Metric** | F1 (precision/recall trade-off) | Accuracy |
| **Threshold** | Optimized on dev set | Not used |

Sources: [third_party/evaluate_retrieval.py:476-507](), [third_party/evaluate_retrieval.py:780-812]()

## BUCC2018 Bitext Mining

### Task Description

BUCC2018 (Building and Using Comparable Corpora) evaluates the ability to mine parallel sentences from comparable corpora. Given two sets of sentences in different languages, the task is to identify which sentences are translations of each other. This is a crucial capability for building parallel corpora from web data.

### Data Format

BUCC2018 data consists of files with ID-sentence pairs:

```
<id>\t<sentence>
```

For each language pair (e.g., de-en), there are four files per split:
- `{src}-{tgt}.{split}.{src}.txt` - Source language sentences (extracted from column 2)
- `{src}-{tgt}.{split}.{tgt}.txt` - Target language sentences (extracted from column 2)  
- `{src}-{tgt}.{split}.{src}.id` - Source language IDs (extracted from column 1)
- `{src}-{tgt}.{split}.{tgt}.id` - Target language IDs (extracted from column 1)
- `{src}-{tgt}.{split}.gold` - Gold alignments (format: `{src_id}\t{tgt_id}`)

Sources: [scripts/run_bucc2018.sh:49-55]()

### Workflow Diagram

```mermaid
flowchart TB
    subgraph Input["Input Data"]
        SRC_FILE["source.txt<br/>(sentences)"]
        TGT_FILE["target.txt<br/>(sentences)"]
        SRC_ID["source.id<br/>(IDs)"]
        TGT_ID["target.id<br/>(IDs)"]
        GOLD["gold file<br/>(alignments)"]
    end
    
    subgraph EmbeddingExtraction["Embedding Extraction"]
        TOKENIZE["tokenize_text()<br/>Tokenize sentences"]
        EXTRACT["extract_embeddings()<br/>Extract multi-layer embeddings"]
        SRC_EMB["src.emb_{0..11}.npy"]
        TGT_EMB["tgt.emb_{0..11}.npy"]
    end
    
    subgraph Mining["Bitext Mining"]
        LOAD["load_embeddings()<br/>Load specific layer"]
        UNIFY["unique_embeddings()<br/>Deduplicate"]
        NORMALIZE["faiss.normalize_L2()<br/>Normalize if cosine"]
        KNN_FWD["knn(x, y)<br/>Forward search"]
        KNN_BWD["knn(y, x)<br/>Backward search"]
        SCORE["score_candidates()<br/>Compute scores"]
        MINE["mine_bitext()<br/>Extract candidates"]
        CAND_FILE["candidates_N.tsv<br/>(score, src, tgt)"]
    end
    
    subgraph Evaluation["Evaluation"]
        READ_CAND["read_candidate2score()<br/>Parse candidates"]
        OPTIMIZE["bucc_optimize()<br/>Find best threshold"]
        EXTRACT_BT["bucc_extract()<br/>Extract pairs > threshold"]
        COMPUTE["Compute P/R/F1"]
        RESULTS["Results:<br/>threshold, precision, recall, F1"]
    end
    
    SRC_FILE --> TOKENIZE
    TGT_FILE --> TOKENIZE
    TOKENIZE --> EXTRACT
    EXTRACT --> SRC_EMB
    EXTRACT --> TGT_EMB
    
    SRC_EMB --> LOAD
    TGT_EMB --> LOAD
    LOAD --> UNIFY
    UNIFY --> NORMALIZE
    NORMALIZE --> KNN_FWD
    NORMALIZE --> KNN_BWD
    KNN_FWD --> SCORE
    KNN_BWD --> SCORE
    SCORE --> MINE
    MINE --> CAND_FILE
    
    CAND_FILE --> READ_CAND
    SRC_ID --> READ_CAND
    TGT_ID --> READ_CAND
    READ_CAND --> OPTIMIZE
    GOLD --> OPTIMIZE
    OPTIMIZE --> EXTRACT_BT
    EXTRACT_BT --> COMPUTE
    COMPUTE --> RESULTS
```

Sources: [third_party/evaluate_retrieval.py:476-507](), [third_party/utils_retrieve.py:131-229]()

### Embedding Extraction

BUCC2018 uses the `extract_embeddings` function which outputs embeddings from multiple transformer layers:

```mermaid
flowchart LR
    subgraph Process["extract_embeddings()"]
        TOKENIZE["tokenize_text()<br/>Tokenize with model tokenizer"]
        BATCH["prepare_batch()<br/>Create input tensors"]
        MODEL["model(**batch)<br/>Forward pass"]
        POOL["mean_pool_embedding()<br/>or cls_pool_embedding()"]
        SAVE["Save to .npy files"]
    end
    
    TEXT["text_file"] --> TOKENIZE
    TOKENIZE --> BATCH
    BATCH --> MODEL
    MODEL --> POOL
    POOL --> SAVE
    SAVE --> EMB["emb_0.npy ... emb_11.npy"]
    
    CONFIG["Config:<br/>--num_layers<br/>--pool_type<br/>--embed_size"] -.-> POOL
```

Key parameters:
- `--num_layers`: Number of layers to extract (default: 12)
- `--pool_type`: Pooling strategy ("mean" or "cls")
- `--specific_layer`: Which layer to use for mining (default: 7 for BERT)

The function extracts embeddings from the last N layers of the model and saves each layer separately. For BUCC2018, typically layer 7 is used as it has been found to perform best for sentence similarity tasks.

Sources: [third_party/evaluate_retrieval.py:167-224](), [third_party/evaluate_retrieval.py:279-299]()

### Bitext Mining Algorithm

The `mine_bitext` function implements the core mining algorithm:

1. **Deduplicate sentences**: Uses `unique_embeddings` to handle repeated sentences
2. **Normalize embeddings**: Applies L2 normalization for cosine distance
3. **Bidirectional KNN search**:
   - Forward: For each source sentence, find K nearest target sentences
   - Backward: For each target sentence, find K nearest source sentences
4. **Score candidates**: Compute similarity scores with margin function
5. **Extract pairs**: Use retrieval strategy to select final candidates

The retrieval strategy (`--retrieval` parameter) can be:
- `max`: Take union of forward and backward, sort by score (default)
- `intersect`: Only pairs where both directions agree
- `fwd`: Forward direction only
- `bwd`: Backward direction only

Sources: [third_party/utils_retrieve.py:131-229]()

### Margin Functions

Three margin functions are supported for scoring:

| Margin Type | Formula | Purpose |
|-------------|---------|---------|
| `ratio` | similarity / mean_neighborhood | Relative to average (default) |
| `distance` | similarity - mean_neighborhood | Absolute difference |
| `absolute` | similarity | Raw similarity only |

The `ratio` margin normalizes the score by the average similarity of the neighborhood, making it more robust to varying embedding distributions.

Sources: [third_party/utils_retrieve.py:167-172]()

### KNN Search Implementation

Two implementations are provided based on hardware availability:

```mermaid
flowchart TB
    KNN["knn(x, y, k, use_gpu, dist)"]
    
    KNN --> GPU{"use_gpu?"}
    GPU -->|true| KNNGPU["knnGPU(x, y, k)<br/>Batch processing<br/>Multi-GPU support"]
    GPU -->|false| KNNCPU["knnCPU(x, y, k, dist)<br/>Single FAISS index"]
    
    KNNGPU --> FAISS_GPU["faiss.index_cpu_to_all_gpus()<br/>faiss.IndexFlatIP"]
    KNNCPU --> FAISS_CPU{"dist == 'cosine'?"}
    FAISS_CPU -->|true| IP["faiss.IndexFlatIP<br/>(inner product)"]
    FAISS_CPU -->|false| L2["faiss.IndexFlatL2<br/>(L2 distance)"]
    
    IP --> SEARCH["idx.search(x, k)"]
    L2 --> SEARCH
    FAISS_GPU --> SEARCH
    
    SEARCH --> RESULT["similarities, indices"]
```

Sources: [third_party/utils_retrieve.py:27-71]()

### Threshold Optimization and Evaluation

The `bucc_eval` function performs evaluation with threshold optimization:

1. **Read candidates**: Parse the mined candidate file into `(src_id, tgt_id) -> score` mapping
2. **Optimize threshold** (on dev set):
   - Sort candidates by score descending
   - For each threshold, extract pairs above threshold
   - Compute precision, recall, F1
   - Select threshold that maximizes F1
3. **Extract final predictions**: Apply optimized threshold
4. **Compute metrics**: Calculate precision, recall, F1 on test set

```mermaid
flowchart LR
    subgraph Input
        CAND["candidates.tsv<br/>(score, src, tgt)"]
        GOLD["gold alignments<br/>(src_id, tgt_id)"]
        ID_FILES["sentence ID files"]
    end
    
    subgraph Optimization["bucc_optimize()"]
        SORT["Sort by score descending"]
        SWEEP["Sweep thresholds<br/>Compute P/R/F1 at each"]
        BEST["Select threshold<br/>with max F1"]
    end
    
    subgraph Extraction["bucc_extract()"]
        FILTER["Filter pairs > threshold"]
        OUTPUT["Output predictions"]
    end
    
    CAND --> READ["read_candidate2score()"]
    ID_FILES --> READ
    READ --> SORT
    SORT --> SWEEP
    GOLD --> SWEEP
    SWEEP --> BEST
    BEST --> FILTER
    FILTER --> OUTPUT
    OUTPUT --> METRICS["Precision, Recall, F1"]
```

Sources: [third_party/utils_retrieve.py:232-328](), [third_party/evaluate_retrieval.py:502-507]()

### Running BUCC2018

The evaluation script handles both embedding extraction and bitext mining:

```bash
python evaluate_retrieval.py \
  --model_type bert \
  --model_name_or_path bert-base-multilingual-cased \
  --task_name bucc2018 \
  --src_language de \
  --tgt_language en \
  --data_dir download/bucc2018/ \
  --output_dir outputs/bucc2018/ \
  --extract_embeds \
  --mine_bitext \
  --specific_layer 7 \
  --pool_type cls \
  --dist cosine
```

The script processes both dev and test splits automatically. For each split and layer:
1. Extracts embeddings if `--extract_embeds` is set
2. Mines bitext if `--mine_bitext` is set
3. Optimizes threshold on dev set
4. Evaluates on test set with optimized threshold

Sources: [scripts/run_bucc2018.sh:58-77](), [third_party/evaluate_retrieval.py:476-507]()

## Tatoeba Sentence Retrieval

### Task Description

Tatoeba evaluates the ability to retrieve English translations for sentences in 36 diverse languages. Given a sentence in a source language, the model must rank English sentences by similarity and identify the correct translation as the top result.

Unlike BUCC2018, Tatoeba:
- Uses only a single test split (no dev set)
- Performs unidirectional retrieval (source → English)
- Evaluates with accuracy rather than F1
- Does not use threshold optimization

### Data Format

Tatoeba files follow the pattern:
- `tatoeba.{src}-eng.{src}` - Source language sentences
- `tatoeba.{src}-eng.eng` - Corresponding English translations

Each file contains parallel sentences, one per line, where line N in the source file is the translation of line N in the English file.

Sources: [third_party/evaluate_retrieval.py:794-795]()

### Workflow Diagram

```mermaid
flowchart TB
    subgraph Input["Input Data"]
        SRC_TXT["tatoeba.{lang}-eng.{lang}"]
        TGT_TXT["tatoeba.{lang}-eng.eng"]
    end
    
    subgraph Extraction["Embedding Extraction"]
        TOK_SRC["tokenize_text()<br/>Source language"]
        TOK_TGT["tokenize_text()<br/>English"]
        EXTRACT_SRC["extract_embeddings()<br/>Multi-layer"]
        EXTRACT_TGT["extract_embeddings()<br/>Multi-layer"]
        SRC_EMB["Source embeddings<br/>[N, embed_size]"]
        TGT_EMB["Target embeddings<br/>[N, embed_size]"]
    end
    
    subgraph Retrieval["Similarity Search"]
        SELECT["Select specific layer"]
        NORM["Optional: normalize_L2()<br/>if cosine distance"]
        SEARCH["similarity_search(x, y)<br/>FAISS nearest neighbor"]
        PRED["predictions array<br/>[N] indices"]
    end
    
    subgraph Evaluation["Evaluation"]
        COMPARE["Compare predictions<br/>to reference indices"]
        ACC["Compute accuracy<br/>correct / total"]
    end
    
    SRC_TXT --> TOK_SRC
    TGT_TXT --> TOK_TGT
    TOK_SRC --> EXTRACT_SRC
    TOK_TGT --> EXTRACT_TGT
    EXTRACT_SRC --> SRC_EMB
    EXTRACT_TGT --> TGT_EMB
    
    SRC_EMB --> SELECT
    TGT_EMB --> SELECT
    SELECT --> NORM
    NORM --> SEARCH
    SEARCH --> PRED
    
    PRED --> COMPARE
    COMPARE --> ACC
```

Sources: [third_party/evaluate_retrieval.py:780-812]()

### Language Code Mapping

Tatoeba uses ISO 639-3 three-letter codes in filenames, but the model may use ISO 639-1 two-letter codes. The script includes a mapping dictionary:

```python
lang3_dict = {'ara':'ar', 'heb':'he', 'vie':'vi', 'ind':'id', ...}
lang2_dict = {l2: l3 for l3, l2 in lang3_dict.items()}
```

This allows the script to correctly identify languages for models like XLM that require specific language IDs.

Sources: [third_party/evaluate_retrieval.py:781-790]()

### Similarity Search Implementation

The `similarity_search` function performs simple nearest-neighbor retrieval:

```python
def similarity_search(x, y, dim, normalize=False):
    num = x.shape[0]
    idx = faiss.IndexFlatL2(dim)
    if normalize:
        faiss.normalize_L2(x)
        faiss.normalize_L2(y)
    idx.add(x)
    scores, prediction = idx.search(y, 1)
    return prediction
```

Key differences from BUCC mining:
- Uses L2 distance with optional normalization (equivalent to cosine when normalized)
- Searches for only k=1 (the single nearest neighbor)
- No bidirectional search
- No scoring or threshold optimization

Sources: [third_party/utils_retrieve.py:331-339]()

### Evaluation Process

1. **Extract embeddings**: For both source and target languages across all layers
2. **Select layer**: Use `--specific_layer` to choose which layer to evaluate
3. **Perform search**: For each source embedding, find the nearest target embedding
4. **Save predictions**: Write prediction indices to file
5. **Compute accuracy**: Compare predicted indices to ground truth (identity mapping)

The ground truth for Tatoeba is an identity mapping: sentence i in the source language should match sentence i in the target language, since the data files are parallel.

Sources: [third_party/evaluate_retrieval.py:799-811]()

## Shared Components

### Model Support

Both tasks use the same model loading infrastructure and support the same model types:

| Model Type | Class | Tokenizer | Special Handling |
|------------|-------|-----------|------------------|
| `bert` | BertModel | BertTokenizer | Uses token_type_ids |
| `xlm` | XLMModel | XLMTokenizer | Uses lang_ids |
| `xlmr` | XLMRobertaModel | XLMRobertaTokenizer | Requires do_lower_case |

**Note**: BUCC and Tatoeba use base model classes (`BertModel`, `XLMRobertaModel`), not the specialized retrieval variants (`BertForRetrieval`, `XLMRobertaForRetrieval`) used by LAReQA and Mewsli-X.

Sources: [third_party/evaluate_retrieval.py:55-62](), [third_party/evaluate_retrieval.py:149-164]()

### Embedding Extraction Process

```mermaid
flowchart TB
    subgraph Tokenization["tokenize_text()"]
        READ["Read text file"]
        TOK["Tokenize each line"]
        CACHE["Cache to .tok file"]
    end
    
    subgraph Batching["prepare_batch()"]
        TOKS["Token sequences"]
        ADD_SPECIAL["Add [CLS], [SEP]"]
        PAD["Pad to max_length"]
        TENSOR["Convert to tensors"]
        MASK["Create attention mask"]
    end
    
    subgraph Inference["Model Forward Pass"]
        FORWARD["model(**batch)"]
        HIDDEN["Get all hidden states"]
        POOL{"Pool type?"}
        POOL -->|mean| MEAN["mean_pool_embedding()<br/>Average over tokens"]
        POOL -->|cls| CLS["cls_pool_embedding()<br/>Take [CLS] token"]
    end
    
    subgraph Output["Save Embeddings"]
        LAYERS["For each layer"]
        SAVE["Save to .npy file"]
    end
    
    READ --> TOK
    TOK --> CACHE
    CACHE --> TOKS
    TOKS --> ADD_SPECIAL
    ADD_SPECIAL --> PAD
    PAD --> TENSOR
    TENSOR --> MASK
    MASK --> FORWARD
    FORWARD --> HIDDEN
    HIDDEN --> POOL
    MEAN --> LAYERS
    CLS --> LAYERS
    LAYERS --> SAVE
```

Sources: [third_party/evaluate_retrieval.py:124-146](), [third_party/evaluate_retrieval.py:71-122](), [third_party/evaluate_retrieval.py:167-224]()

### Pooling Strategies

Two pooling strategies are available via the `--pool_type` parameter:

1. **Mean pooling** (`mean`):
   - Averages embeddings across all tokens (excluding padding)
   - Formula: `sum(embeddings * mask) / sum(mask)`
   - Generally performs better for sentence similarity tasks

2. **CLS pooling** (`cls`):
   - Uses only the [CLS] token embedding
   - Simpler but may lose information
   - Common for BERT-style models

The `--pool_skip_special_token` flag controls whether to include [CLS] and [SEP] tokens in mean pooling.

Sources: [third_party/evaluate_retrieval.py:279-299]()

### Layer Selection

Both tasks support extracting embeddings from multiple layers and evaluating each:

- `--num_layers`: Number of layers to extract (default: 12)
- `--specific_layer`: Which layer to use for evaluation (default: 7)

Research has shown that intermediate layers (especially layer 7 for BERT) often perform better for sentence similarity than the final layer, as they capture semantic information before task-specific fine-tuning effects.

Sources: [scripts/run_bucc2018.sh:75](), [third_party/evaluate_retrieval.py:806]()

## Code Entity Reference

### Key Functions

| Function | File | Purpose |
|----------|------|---------|
| `extract_embeddings()` | evaluate_retrieval.py:167-224 | Extract multi-layer embeddings |
| `tokenize_text()` | evaluate_retrieval.py:124-146 | Tokenize and cache text |
| `prepare_batch()` | evaluate_retrieval.py:71-122 | Create model input tensors |
| `mine_bitext()` | utils_retrieve.py:131-229 | Perform bitext mining |
| `bucc_eval()` | utils_retrieve.py:304-328 | Evaluate BUCC with optimization |
| `bucc_optimize()` | utils_retrieve.py:232-249 | Find optimal threshold |
| `similarity_search()` | utils_retrieve.py:331-339 | Simple nearest neighbor search |
| `knn()` | utils_retrieve.py:27-28 | KNN dispatcher |
| `knnGPU()` | utils_retrieve.py:31-56 | GPU-accelerated KNN |
| `knnCPU()` | utils_retrieve.py:59-71 | CPU FAISS KNN |
| `score_candidates()` | utils_retrieve.py:83-90 | Score candidate pairs |
| `unique_embeddings()` | utils_retrieve.py:117-120 | Deduplicate embeddings |

### Key Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--task_name` | Required | "bucc2018" or "tatoeba" |
| `--model_type` | Required | "bert", "xlm", or "xlmr" |
| `--pool_type` | "mean" | "mean" or "cls" pooling |
| `--dist` | "cosine" | Distance metric: "cosine" or "l2" |
| `--specific_layer` | 7 | Layer index to use |
| `--num_layers` | 12 | Number of layers to extract |
| `--embed_size` | 768 | Embedding dimension |
| `--max_seq_length` | 128 | Maximum sequence length |
| `--extract_embeds` | Flag | Whether to extract embeddings |
| `--mine_bitext` | Flag | Whether to mine bitext (BUCC only) |

Sources: [third_party/evaluate_retrieval.py:319-454]()

## Comparison Summary

```mermaid
flowchart TB
    subgraph Common["Common Pipeline"]
        MODEL["Load pretrained model<br/>(BERT, XLM, XLM-R)"]
        EXTRACT["Extract embeddings<br/>(multi-layer, pooled)"]
    end
    
    subgraph BUCC["BUCC2018 Path"]
        B_KNN["Bidirectional KNN<br/>Forward + Backward"]
        B_SCORE["Score with margin<br/>Ratio/Distance/Absolute"]
        B_MINE["mine_bitext()<br/>Extract candidates"]
        B_OPT["Optimize threshold<br/>on dev set"]
        B_EVAL["Evaluate F1<br/>Precision + Recall"]
    end
    
    subgraph TAT["Tatoeba Path"]
        T_KNN["Unidirectional search<br/>k=1 nearest neighbor"]
        T_PRED["Get predictions<br/>(single index per query)"]
        T_ACC["Compute accuracy<br/>Exact match"]
    end
    
    MODEL --> EXTRACT
    EXTRACT --> B_KNN
    EXTRACT --> T_KNN
    
    B_KNN --> B_SCORE
    B_SCORE --> B_MINE
    B_MINE --> B_OPT
    B_OPT --> B_EVAL
    
    T_KNN --> T_PRED
    T_PRED --> T_ACC
```

Sources: [third_party/evaluate_retrieval.py:476-507](), [third_party/evaluate_retrieval.py:780-812]()

---

# Page: Question Answering Tasks

# Question Answering Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluate.py](evaluate.py)
- [scripts/train_pawsx.sh](scripts/train_pawsx.sh)
- [scripts/train_qa.sh](scripts/train_qa.sh)
- [third_party/run_tag.py](third_party/run_tag.py)

</details>



## Purpose and Scope

This document covers the three extractive question answering (QA) tasks in the XTREME benchmark: **XQuAD**, **MLQA**, and **TyDiQA-GoldP**. These tasks evaluate a model's ability to answer questions by extracting text spans from provided context passages. All three tasks follow the SQuAD format and are evaluated using Exact Match (EM) and F1 metrics.

For information about retrieval-based QA (LAReQA), see [LAReQA (Retrieval Question Answering)](#3.1.1). For classification tasks, see [Classification Tasks](#3.3). For benchmark-level evaluation aggregation, see [Benchmark Evaluation (evaluate.py)](#5.2).

**Sources:** [evaluate.py:118-123](), [README.md:77-83]()

## Overview of QA Tasks

The XTREME benchmark includes three extractive question answering tasks that test cross-lingual transfer capabilities:

| Task | Training Data | Evaluation Languages | Description |
|------|---------------|---------------------|-------------|
| **XQuAD** | SQuAD v1.1 (English) | 11 languages | Cross-lingual evaluation on professionally translated SQuAD dev set |
| **MLQA** | SQuAD v1.1 (English) | 7 languages | Multilingual QA with parallel questions and contexts |
| **TyDiQA-GoldP** | TyDiQA English train | 9 languages | Typologically diverse QA with gold passages |

All three tasks use the **zero-shot cross-lingual transfer** paradigm: models are trained on English data and evaluated on multiple target languages without any language-specific fine-tuning.

```mermaid
graph LR
    subgraph Training["Training Phase"]
        EN_SQUAD["SQuAD v1.1<br/>(English only)"]
        EN_TYDI["TyDiQA-GoldP<br/>(English only)"]
    end
    
    subgraph Model["Fine-tuned Model"]
        BERT_QA["BertForQuestionAnswering /<br/>XLMForQuestionAnswering /<br/>XLMRobertaForQuestionAnswering"]
    end
    
    subgraph Evaluation["Zero-shot Evaluation"]
        XQUAD_LANGS["XQuAD<br/>en,es,de,el,ru,tr,ar,vi,th,zh,hi"]
        MLQA_LANGS["MLQA<br/>en,es,de,ar,hi,vi,zh"]
        TYDI_LANGS["TyDiQA-GoldP<br/>en,ar,bn,fi,id,ko,ru,sw,te"]
    end
    
    subgraph Metrics["Evaluation Metrics"]
        EM["Exact Match (EM)"]
        F1["Token-level F1"]
        AVG["Average: (EM + F1) / 2"]
    end
    
    EN_SQUAD --> BERT_QA
    EN_TYDI --> BERT_QA
    
    BERT_QA --> XQUAD_LANGS
    BERT_QA --> MLQA_LANGS
    BERT_QA --> TYDI_LANGS
    
    XQUAD_LANGS --> EM
    MLQA_LANGS --> EM
    TYDI_LANGS --> EM
    
    XQUAD_LANGS --> F1
    MLQA_LANGS --> F1
    TYDI_LANGS --> F1
    
    EM --> AVG
    F1 --> AVG
```

**Sources:** [evaluate.py:121](), [evaluate.py:151-154](), [README.md:77-83]()

## Language Coverage

The following table shows the complete language coverage for each QA task, specified in [evaluate.py:151-154]():

| Task | Languages | Count |
|------|-----------|-------|
| **xquad** | en, es, de, el, ru, tr, ar, vi, th, zh, hi | 11 |
| **mlqa** | en, es, de, ar, hi, vi, zh | 7 |
| **tydiqa** | en, ar, bn, fi, id, ko, ru, sw, te | 9 |

**Sources:** [evaluate.py:151-154]()

## Data Format: SQuAD JSON Structure

All three QA tasks use the **SQuAD JSON format**. The structure consists of a top-level `data` field containing articles, paragraphs, questions, and answers.

### JSON Schema

```mermaid
graph TB
    ROOT["JSON Root"]
    DATA["data: []"]
    ARTICLE["Article Object"]
    TITLE["title: string"]
    PARAS["paragraphs: []"]
    PARA["Paragraph Object"]
    CONTEXT["context: string<br/>(passage text)"]
    QASS["qas: []"]
    QA["QA Object"]
    QUESTION["question: string"]
    ID["id: string"]
    ANSWERS["answers: []"]
    ANS["Answer Object"]
    TEXT["text: string<br/>(answer span)"]
    START["answer_start: int<br/>(character offset)"]
    
    ROOT --> DATA
    DATA --> ARTICLE
    ARTICLE --> TITLE
    ARTICLE --> PARAS
    PARAS --> PARA
    PARA --> CONTEXT
    PARA --> QASS
    QASS --> QA
    QA --> QUESTION
    QA --> ID
    QA --> ANSWERS
    ANSWERS --> ANS
    ANS --> TEXT
    ANS --> START
```

### Reading QA Data

The function `read_squad()` in [evaluate.py:53-60]() loads QA data:

```python
def read_squad(file):
  """Read QA data."""
  with open(file) as dataset_file:
    dataset_json = json.load(dataset_file)
    if 'data' in dataset_json:
      return dataset_json['data']
    else:
      return dataset_json
```

This function handles both formats where the JSON has a top-level `data` key (standard SQuAD format) or where the data list is at the root level.

**Sources:** [evaluate.py:53-60]()

## Training Pipeline

### Training Script: train_qa.sh

The training pipeline is orchestrated by [scripts/train_qa.sh:1-80](). The script handles both SQuAD-based training (for XQuAD and MLQA) and TyDiQA-based training.

```mermaid
graph TB
    subgraph Input["Input Arguments"]
        MODEL["MODEL<br/>(bert-base-multilingual-cased /<br/>xlm-mlm-100-1280 /<br/>xlm-roberta-large)"]
        SRC["SRC<br/>(squad / tydiqa)"]
        TGT["TGT<br/>(xquad / mlqa / tydiqa)"]
    end
    
    subgraph TrainData["Select Training Data"]
        SQUAD_CHECK{"SRC == 'squad'?"}
        SQUAD_TRAIN["TRAIN_FILE:<br/>squad/train-v1.1.json"]
        SQUAD_DEV["PREDICT_FILE:<br/>squad/dev-v1.1.json"]
        TYDI_TRAIN["TRAIN_FILE:<br/>tydiqa.en.train.json"]
        TYDI_DEV["PREDICT_FILE:<br/>tydiqa.goldp.en.dev.json"]
    end
    
    subgraph Training["Training: third_party/run_squad.py"]
        TRAIN_CALL["CUDA_VISIBLE_DEVICES=GPU<br/>python third_party/run_squad.py<br/>--model_type MODEL_TYPE<br/>--do_train --do_eval<br/>--learning_rate 3e-5<br/>--num_train_epochs 3.0<br/>--max_seq_length 384"]
        MODEL_OUT["Output: MODEL_PATH/<br/>(fine-tuned checkpoint)"]
    end
    
    subgraph Prediction["Prediction: predict_qa.sh"]
        PRED_SCRIPT["bash scripts/predict_qa.sh<br/>MODEL MODEL_PATH TGT GPU"]
        PREDICTIONS["Test predictions<br/>for all target languages"]
    end
    
    MODEL --> SQUAD_CHECK
    SRC --> SQUAD_CHECK
    SQUAD_CHECK -->|Yes| SQUAD_TRAIN
    SQUAD_CHECK -->|Yes| SQUAD_DEV
    SQUAD_CHECK -->|No| TYDI_TRAIN
    SQUAD_CHECK -->|No| TYDI_DEV
    
    SQUAD_TRAIN --> TRAIN_CALL
    SQUAD_DEV --> TRAIN_CALL
    TYDI_TRAIN --> TRAIN_CALL
    TYDI_DEV --> TRAIN_CALL
    
    TRAIN_CALL --> MODEL_OUT
    MODEL_OUT --> PRED_SCRIPT
    TGT --> PRED_SCRIPT
    PRED_SCRIPT --> PREDICTIONS
```

**Sources:** [scripts/train_qa.sh:1-80]()

### Training Hyperparameters

The default hyperparameters defined in [scripts/train_qa.sh:26-31]() are:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `BATCH_SIZE` | 4 | Batch size per GPU |
| `GRAD_ACC` | 8 | Gradient accumulation steps (effective batch = 32) |
| `MAXL` | 384 | Maximum sequence length |
| `LR` | 3e-5 | Learning rate |
| `NUM_EPOCHS` | 3.0 | Training epochs |
| `doc_stride` | 128 | Sliding window stride for long contexts |

**Sources:** [scripts/train_qa.sh:26-31](), [scripts/train_qa.sh:67]()

### Model Type Mapping

The script maps model names to model types in [scripts/train_qa.sh:32-38]():

```bash
if [ $MODEL == "bert-base-multilingual-cased" ]; then
  MODEL_TYPE="bert"
elif [ $MODEL == "xlm-mlm-100-1280" ] || [ $MODEL == "xlm-mlm-tlm-xnli15-1024" ]; then
  MODEL_TYPE="xlm"
elif [ $MODEL == "xlm-roberta-large" ] || [ $MODEL == "xlm-roberta-base" ]; then
  MODEL_TYPE="xlm-roberta"
fi
```

These model types correspond to the `MODEL_CLASSES` dictionary used by `run_squad.py`, which maps to the appropriate configuration, model, and tokenizer classes from the Transformers library.

**Sources:** [scripts/train_qa.sh:32-38]()

### Invocation Example

To train a model on SQuAD for XQuAD evaluation:

```bash
bash scripts/train_qa.sh bert-base-multilingual-cased squad xquad 0
```

This trains BERT multilingual on English SQuAD data and generates predictions for all XQuAD languages.

**Sources:** [scripts/train_qa.sh:1-80](), [README.md:77-83]()

## Evaluation Metrics

### Metric Functions

QA tasks are evaluated using two metrics implemented in third-party evaluation scripts:

```mermaid
graph LR
    subgraph Tasks["QA Tasks"]
        XQUAD["xquad"]
        MLQA["mlqa"]
        TYDIQA["tydiqa"]
    end
    
    subgraph EvalFunctions["Evaluation Functions"]
        SQUAD_EVAL["squad_eval()<br/>(third_party/evaluate_squad.py)"]
        MLQA_EVAL["mlqa_eval()<br/>(third_party/evaluate_mlqa.py)"]
    end
    
    subgraph Metrics["Computed Metrics"]
        EM["exact_match<br/>(percentage)"]
        F1["f1<br/>(percentage)"]
    end
    
    subgraph Aggregation["Task-level Score"]
        AVG_METRIC["avg_metric =<br/>(avg_exact_match + avg_f1) / 2"]
    end
    
    XQUAD --> SQUAD_EVAL
    TYDIQA --> SQUAD_EVAL
    MLQA --> MLQA_EVAL
    
    SQUAD_EVAL --> EM
    SQUAD_EVAL --> F1
    MLQA_EVAL --> EM
    MLQA_EVAL --> F1
    
    EM --> AVG_METRIC
    F1 --> AVG_METRIC
```

**Sources:** [evaluate.py:101-109](), [evaluate.py:200-212]()

### Metric Implementation

The [evaluate.py:101-109]() file defines wrapper functions for QA evaluation:

```python
def squad_em_f1(labels, predictions, language=None):
  return squad_eval(labels, predictions)

def mlqa_em_f1(labels, predictions, language):
  if language is None:
    print('required 2-char language code for the argument `language`')
    sys.exit(0)
  return mlqa_eval(labels, predictions, language)
```

The MLQA evaluation requires a language code because it performs language-specific normalization during evaluation.

**Exact Match (EM)**: The percentage of predictions that match the ground truth answer exactly (after normalization).

**F1 Score**: Token-level overlap between predicted and ground truth answers, computed as the harmonic mean of precision and recall.

**Sources:** [evaluate.py:101-109]()

### Task-level Aggregation

For QA tasks, the final score per task is computed in [evaluate.py:290-291]():

```python
if task in group2task['qa']:
  score['avg_metric'] = (score['avg_exact_match'] + score['avg_f1']) / 2
```

This averages the EM and F1 scores across all languages for each task, then takes the mean of these two metrics as the task's `avg_metric`.

**Sources:** [evaluate.py:290-291]()

## File Organization and Data Structure

### Directory Layout

```mermaid
graph TB
    subgraph DataDir["download/"]
        SQUAD_DIR["squad/"]
        XQUAD_DIR["xquad/"]
        MLQA_DIR["mlqa/"]
        TYDI_DIR["tydiqa/"]
    end
    
    subgraph SquadFiles["squad/"]
        TRAIN_SQ["train-v1.1.json"]
        DEV_SQ["dev-v1.1.json"]
    end
    
    subgraph XQuadFiles["xquad/"]
        TEST_EN["test-en.json"]
        TEST_ES["test-es.json"]
        TEST_DE["test-de.json"]
        TEST_OTHERS["test-{lang}.json<br/>(11 languages total)"]
    end
    
    subgraph MLQAFiles["mlqa/"]
        MLQA_EN["test-en.json"]
        MLQA_ES["test-es.json"]
        MLQA_OTHERS["test-{lang}.json<br/>(7 languages total)"]
    end
    
    subgraph TyDiFiles["tydiqa/"]
        TYDI_TRAIN_DIR["tydiqa-goldp-v1.1-train/"]
        TYDI_DEV_DIR["tydiqa-goldp-v1.1-dev/"]
        TYDI_TRAIN["tydiqa.en.train.json"]
        TYDI_DEV["tydiqa.goldp.en.dev.json"]
    end
    
    subgraph OutputDir["outputs/"]
        TASK_OUT["squad/ or tydiqa/"]
        MODEL_CHECKPOINT["MODEL_PATH/<br/>(checkpoint directory)"]
    end
    
    DataDir --> SQUAD_DIR
    DataDir --> XQUAD_DIR
    DataDir --> MLQA_DIR
    DataDir --> TYDI_DIR
    
    SQUAD_DIR --> TRAIN_SQ
    SQUAD_DIR --> DEV_SQ
    
    XQUAD_DIR --> TEST_EN
    XQUAD_DIR --> TEST_ES
    XQUAD_DIR --> TEST_DE
    XQUAD_DIR --> TEST_OTHERS
    
    MLQA_DIR --> MLQA_EN
    MLQA_DIR --> MLQA_ES
    MLQA_DIR --> MLQA_OTHERS
    
    TYDI_DIR --> TYDI_TRAIN_DIR
    TYDI_DIR --> TYDI_DEV_DIR
    TYDI_TRAIN_DIR --> TYDI_TRAIN
    TYDI_DEV_DIR --> TYDI_DEV
    
    OutputDir --> TASK_OUT
    TASK_OUT --> MODEL_CHECKPOINT
```

**Sources:** [scripts/train_qa.sh:44-52]()

## Integration with Benchmark Evaluation

### Reader and Metric Function Mapping

The [evaluate.py:185-212]() file defines dictionaries that map task names to their reader and metric functions:

```python
READER_FUNCTION = {
    'xquad': read_squad,
    'mlqa': read_squad,
    'tydiqa': read_squad,
    # ... other tasks
}

METRIC_FUNCTION = {
    'xquad': squad_em_f1,
    'mlqa': mlqa_em_f1,
    'tydiqa': squad_em_f1,
    # ... other tasks
}
```

This allows the unified `evaluate_one_task()` function in [evaluate.py:215-236]() to handle all tasks consistently.

**Sources:** [evaluate.py:185-212]()

### File Format Specification

QA task predictions and labels must be stored in JSON format. The `get_suffix()` function in [evaluate.py:239-245]() determines the expected file extension:

```python
def get_suffix(task, group2task):
  if task in group2task['qa'] or task in ('mewslix',):
    return 'json'
  elif 'multi_choice' in group2task and task in group2task['multi_choice']:
    return 'jsonl'
  else:
    return 'tsv'
```

For submission to the XTREME benchmark, predictions for QA tasks should be in files named `test-{lang}.json` within task-specific subdirectories.

**Sources:** [evaluate.py:239-245]()

### Evaluation Workflow

```mermaid
graph TB
    subgraph PredictionFiles["Prediction Files"]
        PRED_XQUAD["predictions/xquad/test-{lang}.json"]
        PRED_MLQA["predictions/mlqa/test-{lang}.json"]
        PRED_TYDI["predictions/tydiqa/test-{lang}.json"]
    end
    
    subgraph LabelFiles["Label Files"]
        LABEL_XQUAD["labels/xquad/test-{lang}.json"]
        LABEL_MLQA["labels/mlqa/test-{lang}.json"]
        LABEL_TYDI["labels/tydiqa/test-{lang}.json"]
    end
    
    subgraph EvalOneTask["evaluate_one_task()"]
        READ["read_squad(pred_file)<br/>read_squad(label_file)"]
        METRIC["squad_em_f1() or mlqa_em_f1()"]
        RESULT["{'exact_match': X, 'f1': Y}"]
    end
    
    subgraph Aggregation["Per-task Aggregation"]
        LANG_AVG["Average EM and F1<br/>across all languages"]
        TASK_METRIC["avg_metric =<br/>(avg_exact_match + avg_f1) / 2"]
    end
    
    subgraph BenchmarkScore["Benchmark Score"]
        QA_GROUP["qa group score =<br/>mean(xquad, mlqa, tydiqa)"]
        XTREME["XTREME score =<br/>mean(classification, tagging, qa, retrieval)"]
    end
    
    PRED_XQUAD --> READ
    LABEL_XQUAD --> READ
    PRED_MLQA --> READ
    LABEL_MLQA --> READ
    PRED_TYDI --> READ
    LABEL_TYDI --> READ
    
    READ --> METRIC
    METRIC --> RESULT
    RESULT --> LANG_AVG
    LANG_AVG --> TASK_METRIC
    TASK_METRIC --> QA_GROUP
    QA_GROUP --> XTREME
```

**Sources:** [evaluate.py:215-236](), [evaluate.py:248-321]()

## Usage Examples

### Training on SQuAD for XQuAD

```bash
# Train BERT multilingual on SQuAD, evaluate on XQuAD
bash scripts/train_qa.sh bert-base-multilingual-cased squad xquad 0
```

### Training on SQuAD for MLQA

```bash
# Train XLM-RoBERTa on SQuAD, evaluate on MLQA
bash scripts/train_qa.sh xlm-roberta-large squad mlqa 0
```

### Training on TyDiQA for TyDiQA

```bash
# Train on TyDiQA English, evaluate on TyDiQA all languages
bash scripts/train_qa.sh bert-base-multilingual-cased tydiqa tydiqa 0
```

### Evaluating Predictions

```bash
# Evaluate all tasks including QA
python evaluate.py \
  --prediction_folder outputs/predictions \
  --label_folder download \
  --xtreme_version xtreme \
  --output_file results.json \
  --verbose
```

**Sources:** [scripts/train_qa.sh:1-80](), [evaluate.py:324-346]()

## Key Differences Between Tasks

| Aspect | XQuAD | MLQA | TyDiQA-GoldP |
|--------|-------|------|--------------|
| **Training Data** | SQuAD v1.1 | SQuAD v1.1 | TyDiQA English train |
| **Data Source** | Translated SQuAD dev set | Parallel QA in multiple languages | Information-seeking questions |
| **Languages** | 11 | 7 | 9 (typologically diverse) |
| **Evaluation** | `squad_eval()` | `mlqa_eval()` (language-aware) | `squad_eval()` |
| **Special Handling** | None | Requires language code parameter | Separate training data |

The main distinction is that MLQA uses a language-aware evaluation function (`mlqa_eval()`) that performs language-specific text normalization, while XQuAD and TyDiQA use the standard SQuAD evaluation.

**Sources:** [evaluate.py:101-109](), [scripts/train_qa.sh:44-52]()

---

# Page: Classification Tasks

# Classification Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluate.py](evaluate.py)
- [scripts/train_pawsx.sh](scripts/train_pawsx.sh)
- [scripts/train_xcopa.sh](scripts/train_xcopa.sh)
- [third_party/run_tag.py](third_party/run_tag.py)
- [third_party/run_xcopa.py](third_party/run_xcopa.py)
- [third_party/siqa_data/siqa_data.py](third_party/siqa_data/siqa_data.py)
- [third_party/xcopa_data/xcopa_data.py](third_party/xcopa_data/xcopa_data.py)

</details>



## Purpose and Scope

This page documents the three classification tasks included in the XTREME benchmark: XNLI (Natural Language Inference), PAWS-X (Paraphrase Detection), and XCOPA (Causal Reasoning). These tasks evaluate a model's ability to perform sentence-level classification across languages in a zero-shot setting, where models are trained on English data and tested on multiple target languages.

For information about sequence tagging tasks (NER and POS), see [Sequence Tagging Tasks](#3.4). For question answering tasks, see [Question Answering Tasks](#3.2).

## Task Overview

The classification tasks differ in their task formulation, data format, training approach, and language coverage:

| Task | Task Type | Label Count | Format | Training Script | Languages (XTREME) | Languages (XTREME-R) | Metric |
|------|-----------|-------------|--------|-----------------|-------------------|---------------------|---------|
| **XNLI** | Natural Language Inference | 3 (entailment, neutral, contradiction) | TSV | `run_classify.py` | 15 | 15 | Accuracy |
| **PAWS-X** | Paraphrase Detection | 2 (paraphrase, not paraphrase) | TSV | `run_classify.py` | 7 | N/A (not in XTREME-R) | Accuracy |
| **XCOPA** | Causal Reasoning | 2 (choice 1, choice 2) | JSONL | `run_xcopa.py` | N/A (not in XTREME) | 11 | Accuracy |

Sources: [evaluate.py:118-132](), [evaluate.py:141-176](), [evaluate.py:200-212]()

## Task Descriptions

### XNLI (Natural Language Inference)

XNLI is a natural language inference task where models must determine the relationship between a premise sentence and a hypothesis sentence. The model classifies each pair into one of three categories: entailment (hypothesis follows from premise), neutral (neither entailment nor contradiction), or contradiction (hypothesis contradicts premise).

**Training Data**: Models are trained on the English MultiNLI (MNLI) dataset, which contains premise-hypothesis pairs with their relationship labels.

**Languages**: XNLI covers 15 languages in both XTREME and XTREME-R: ar, bg, de, el, en, es, fr, hi, ru, sw, th, tr, ur, vi, zh

**Data Format**: Each example in the TSV format contains a label (0, 1, or 2) followed by the premise and hypothesis sentences.

**Evaluation**: Performance is measured using accuracy, where predictions must exactly match the gold labels.

Sources: [README.md:70-75](), [evaluate.py:143](), [evaluate.py:161]()

### PAWS-X (Paraphrase Detection)

PAWS-X (Paraphrase Adversaries from Word Scrambling) is a paraphrase identification task that tests whether two sentences express the same meaning. The dataset is specifically designed to be challenging by including pairs with high word overlap but different meanings.

**Training Data**: Models are trained on the English PAWS dataset, containing sentence pairs with binary paraphrase labels.

**Languages**: PAWS-X covers 7 languages: de, en, es, fr, ja, ko, zh

**Data Format**: Each example in the TSV format contains a label (0 or 1) followed by two sentences.

**Evaluation**: Performance is measured using accuracy.

**Note**: PAWS-X is included in XTREME but was removed in XTREME-R.

Sources: [README.md:63-68](), [evaluate.py:119](), [evaluate.py:142](), [scripts/train_pawsx.sh:24-28]()

### XCOPA (Causal Reasoning)

XCOPA (Cross-lingual Choice of Plausible Alternatives) evaluates commonsense causal reasoning. Given a premise and a question (asking for either a cause or effect), models must choose the more plausible alternative from two choices.

**Training Approach**: XCOPA uses a unique two-stage training strategy:
1. **Stage 1**: Pre-train on Social IQa (SIQA), a large English commonsense reasoning dataset
2. **Stage 2**: Fine-tune on English COPA (Choice of Plausible Alternatives) training data

This multi-stage approach helps the model learn commonsense reasoning before adapting to the specific COPA format.

**Languages**: XCOPA covers 11 languages: et, ht, id, it, qu, sw, ta, th, tr, vi, zh (English is used for training only)

**Data Format**: Each example is a JSON object containing:
- `premise`: The context sentence
- `choice1`: First alternative
- `choice2`: Second alternative  
- `question`: Either "cause" or "effect"
- `label`: 0 (choice1) or 1 (choice2)
- `idx`: Example identifier
- `changed`: Boolean flag indicating if the example was modified during translation

**Evaluation**: Performance is measured using accuracy across all target languages.

**Note**: XCOPA is only included in XTREME-R, not in the original XTREME benchmark.

Sources: [third_party/xcopa_data/xcopa_data.py:46-55](), [third_party/xcopa_data/xcopa_data.py:94-104](), [scripts/train_xcopa.sh:56-100](), [evaluate.py:127](), [evaluate.py:170]()

## Training Architecture

The classification tasks use different training pipelines based on their format and complexity:

### Standard Classification Training (XNLI, PAWS-X)

```mermaid
graph TB
    subgraph "Input Data"
        TRAIN["English Training Data<br/>(MNLI for XNLI, PAWS for PAWS-X)"]
        DEV["English Dev Data"]
        TEST["Multilingual Test Data<br/>(15 langs for XNLI, 7 for PAWS-X)"]
    end
    
    subgraph "Model Pipeline"
        PRETRAINED["Pre-trained Model<br/>(BERT/XLM/XLM-R)"]
        TOKENIZER["Tokenizer"]
        PROCESSOR["Data Processor<br/>XnliProcessor / PawsxProcessor"]
    end
    
    subgraph "Training Script: run_classify.py"
        FEATURES["convert_examples_to_features()"]
        CLASSIFIER["BertForSequenceClassification /<br/>XLMForSequenceClassification /<br/>XLMRobertaForSequenceClassification"]
        FINETUNE["Fine-tune on English<br/>Learning Rate: 2e-5<br/>Epochs: 5"]
    end
    
    subgraph "Inference & Evaluation"
        PREDICT["Generate predictions<br/>for all target languages"]
        EVAL["evaluate.py<br/>accuracy() function"]
    end
    
    TRAIN --> PROCESSOR
    DEV --> PROCESSOR
    PRETRAINED --> CLASSIFIER
    TOKENIZER --> FEATURES
    PROCESSOR --> FEATURES
    FEATURES --> FINETUNE
    CLASSIFIER --> FINETUNE
    FINETUNE --> PREDICT
    TEST --> PREDICT
    PREDICT --> EVAL
```

**Training Script**: [scripts/train_pawsx.sh]() shows the standard training pattern for PAWS-X, which also applies to XNLI.

Sources: [scripts/train_pawsx.sh:50-74](), [README.md:63-75]()

### Multi-Stage Training (XCOPA)

```mermaid
graph TB
    subgraph "Stage 1: Social IQa Pre-training"
        SIQA_TRAIN["Social IQa Training Data<br/>(33K English examples)"]
        SIQA_MODEL["Pre-trained Model<br/>(BERT/XLM/XLM-R)"]
        SIQA_FINETUNE["Fine-tune on SIQA<br/>AutoModelForMultipleChoice<br/>3 choices per question"]
        SIQA_CHECKPOINT["SIQA Checkpoint"]
        
        SIQA_TRAIN --> SIQA_FINETUNE
        SIQA_MODEL --> SIQA_FINETUNE
        SIQA_FINETUNE --> SIQA_CHECKPOINT
    end
    
    subgraph "Stage 2: English COPA Fine-tuning"
        COPA_TRAIN["English COPA Training Data<br/>(400 examples)"]
        COPA_FINETUNE["Fine-tune on COPA<br/>AutoModelForMultipleChoice<br/>2 choices per question"]
        COPA_CHECKPOINT["COPA Checkpoint"]
        
        SIQA_CHECKPOINT --> COPA_FINETUNE
        COPA_TRAIN --> COPA_FINETUNE
        COPA_FINETUNE --> COPA_CHECKPOINT
    end
    
    subgraph "Stage 3: Multilingual Inference"
        XCOPA_TEST["XCOPA Test Data<br/>(11 languages)"]
        PREDICT["Generate predictions<br/>for each language"]
        EVAL["evaluate.py<br/>accuracy() function"]
        
        COPA_CHECKPOINT --> PREDICT
        XCOPA_TEST --> PREDICT
        PREDICT --> EVAL
    end
```

**Key Difference**: XCOPA uses a two-stage curriculum learning approach to leverage Social IQa's larger dataset before adapting to the COPA format. The model architecture changes from 3-way to 2-way classification between stages.

Sources: [scripts/train_xcopa.sh:56-116](), [third_party/run_xcopa.py:246-251](), [third_party/run_xcopa.py:288-298]()

## Data Processing and Input Format

### XNLI and PAWS-X Processing

These tasks use standard sequence classification with sentence pairs:

**Tokenization Pattern**:
```
[CLS] sentence1 [SEP] sentence2 [SEP]
```

**Feature Conversion**: The tasks use task-specific processors that convert raw text into features:
- Input IDs: Tokenized and encoded text
- Attention mask: Indicates real tokens vs padding
- Token type IDs: Distinguishes sentence1 (0) from sentence2 (1)
- Labels: Classification targets (0, 1, or 2)

**Reading Function**: [evaluate.py:48-50]() defines `read_label()` which reads predictions as one label per line.

Sources: [evaluate.py:48-50](), [evaluate.py:186-187]()

### XCOPA Processing

XCOPA uses a multiple-choice format where each example generates two candidate sequences:

**Input Construction**:
```python
# For each example, create 2 sequences:
# Sequence 1: [CLS] premise What was the question? [SEP] choice1 [SEP]
# Sequence 2: [CLS] premise What was the question? [SEP] choice2 [SEP]
```

The model scores both sequences and predicts the one with higher logits.

**Preprocessing Function**: [third_party/run_xcopa.py:302-337]() shows the `preprocess_function()` that:
1. Constructs first sentences by combining premise and question
2. Uses ending choices as second sentences
3. Tokenizes with truncation to max_seq_length
4. Un-flattens to create 2 choices per example

**Data Collator**: [third_party/run_xcopa.py:132-185]() defines `DataCollatorForMultipleChoice` which:
- Flattens the two choices for batching
- Applies padding
- Un-flattens back to (batch_size, 2, seq_len)
- Adds labels for training

**Reading Function**: [evaluate.py:63-71]() defines `read_xcopa()` which parses JSONL format and extracts labels.

Sources: [third_party/run_xcopa.py:302-337](), [third_party/run_xcopa.py:132-185](), [evaluate.py:63-71]()

## Model Architecture

### Standard Classification Models

```mermaid
graph LR
    subgraph "Input Processing"
        INPUT["Input IDs<br/>Attention Mask<br/>Token Type IDs"]
    end
    
    subgraph "Transformer Encoder"
        BERT["BERT / XLM / XLM-R<br/>Multilingual Encoder"]
        CLS_TOKEN["[CLS] Token<br/>Representation"]
    end
    
    subgraph "Classification Head"
        DROPOUT["Dropout"]
        LINEAR["Linear Layer<br/>(hidden_size → num_labels)"]
        SOFTMAX["Softmax"]
    end
    
    subgraph "Output"
        LOGITS["Class Logits<br/>(2 for PAWS-X,<br/>3 for XNLI)"]
        PRED["Predicted Label"]
    end
    
    INPUT --> BERT
    BERT --> CLS_TOKEN
    CLS_TOKEN --> DROPOUT
    DROPOUT --> LINEAR
    LINEAR --> SOFTMAX
    SOFTMAX --> LOGITS
    LOGITS --> PRED
```

**Model Classes**:
- BERT: `BertForSequenceClassification`
- XLM: `XLMForSequenceClassification`
- XLM-R: `XLMRobertaForSequenceClassification`

These models use the `[CLS]` token representation as the sentence-pair encoding, passed through a classification head.

Sources: [third_party/run_tag.py:64-68]()

### Multiple Choice Model (XCOPA)

```mermaid
graph TB
    subgraph "Input Processing"
        INPUT["Input: 2 choices per example<br/>Shape: (batch, 2, seq_len)"]
        FLATTEN["Flatten to (batch*2, seq_len)"]
    end
    
    subgraph "Shared Encoder"
        ENCODER["AutoModelForMultipleChoice<br/>BERT/XLM/XLM-R encoder"]
        CLS["[CLS] representations"]
    end
    
    subgraph "Scoring"
        POOL["Pooler / Classification Head"]
        SCORES["Raw scores per choice<br/>Shape: (batch*2, 1)"]
        UNFLATTEN["Unflatten to (batch, 2)"]
    end
    
    subgraph "Selection"
        SOFTMAX["Softmax across choices"]
        ARGMAX["Select higher-scoring choice"]
        LABEL["Predicted choice: 0 or 1"]
    end
    
    INPUT --> FLATTEN
    FLATTEN --> ENCODER
    ENCODER --> CLS
    CLS --> POOL
    POOL --> SCORES
    SCORES --> UNFLATTEN
    UNFLATTEN --> SOFTMAX
    SOFTMAX --> ARGMAX
    ARGMAX --> LABEL
```

**Key Architecture Details**:
- Uses `AutoModelForMultipleChoice` from HuggingFace Transformers
- Processes both choices in parallel through shared encoder
- Applies classification head to each choice's [CLS] token
- Selects the choice with higher score

Sources: [third_party/run_xcopa.py:274-281](), [third_party/run_xcopa.py:163-185]()

## Evaluation Pipeline

### Evaluation Flow

```mermaid
graph TB
    subgraph "Predictions"
        PRED_XNLI["predictions/xnli/<br/>test-{lang}.tsv"]
        PRED_PAWSX["predictions/pawsx/<br/>test-{lang}.tsv"]
        PRED_XCOPA["predictions/xcopa/<br/>test-{lang}.jsonl"]
    end
    
    subgraph "Ground Truth"
        LABEL_XNLI["labels/xnli/<br/>test-{lang}.tsv"]
        LABEL_PAWSX["labels/pawsx/<br/>test-{lang}.tsv"]
        LABEL_XCOPA["labels/xcopa/<br/>test-{lang}.jsonl"]
    end
    
    subgraph "Reader Functions"
        READ_LABEL["read_label()<br/>Reads TSV predictions"]
        READ_XCOPA["read_xcopa()<br/>Parses JSONL format"]
    end
    
    subgraph "Metric Functions"
        ACC["accuracy()<br/>Compares predictions<br/>to labels"]
    end
    
    subgraph "Aggregation"
        PER_LANG["Per-language accuracy"]
        AVG["Average accuracy<br/>across languages"]
        GROUP["Classification group score<br/>(average of task scores)"]
        XTREME["XTREME / XTREME-R<br/>Overall score"]
    end
    
    PRED_XNLI --> READ_LABEL
    PRED_PAWSX --> READ_LABEL
    PRED_XCOPA --> READ_XCOPA
    
    LABEL_XNLI --> READ_LABEL
    LABEL_PAWSX --> READ_LABEL
    LABEL_XCOPA --> READ_XCOPA
    
    READ_LABEL --> ACC
    READ_XCOPA --> ACC
    
    ACC --> PER_LANG
    PER_LANG --> AVG
    AVG --> GROUP
    GROUP --> XTREME
```

Sources: [evaluate.py:186-212](), [evaluate.py:215-236](), [evaluate.py:248-321]()

### Evaluation Metrics and Scoring

**Metric Computation**: [evaluate.py:81-84]() defines the `accuracy()` function:
```python
def accuracy(labels, predictions, language=None):
  correct = sum([int(p == l) for p, l in zip(predictions, labels)])
  accuracy_score = float(correct) / len(predictions)
  return {'accuracy': accuracy_score * 100}
```

**Aggregation Strategy**:
1. **Per-language scores**: Accuracy computed for each language independently
2. **Average accuracy**: Mean accuracy across all languages for a task
3. **Task-level score**: The `avg_accuracy` value (stored as `avg_metric`)
4. **Group-level score**: For XTREME, average of XNLI and PAWS-X; for XTREME-R, average of XNLI and XCOPA
5. **Overall benchmark score**: Average across all task groups (classification, tagging, QA, retrieval)

Sources: [evaluate.py:81-84](), [evaluate.py:286-298](), [evaluate.py:311-321]()

### Task Grouping in Benchmarks

**XTREME Classification Group**: [evaluate.py:119]()
```python
'classification': ['pawsx', 'xnli']
```

**XTREME-R Classification Group**: [evaluate.py:127]()
```python
'classification': ['xnli', 'xcopa']
```

Note that XTREME-R also defines a separate `multi_choice` group containing only XCOPA, but this is not used in the standard aggregation.

Sources: [evaluate.py:118-132]()

## Training Hyperparameters

### Standard Classification (XNLI, PAWS-X)

From [scripts/train_pawsx.sh:25-45]():

| Parameter | BERT-base-multilingual / XLM-R-base | XLM-100 / XLM-R-large |
|-----------|-------------------------------------|------------------------|
| Learning Rate | 2e-5 | 2e-5 |
| Epochs | 5 | 5 |
| Max Sequence Length | 128 | 128 |
| Batch Size (per GPU) | 8 | 2 |
| Gradient Accumulation | 4 | 16 |
| Effective Batch Size | 32 | 32 |

### Multiple Choice (XCOPA)

From [scripts/train_xcopa.sh:29-54]():

**Stage 1 (Social IQa)**:
| Parameter | BERT-base-multilingual / XLM-R-base | XLM-100 / XLM-R-large |
|-----------|-------------------------------------|------------------------|
| Learning Rate | 2e-5 | 3e-5 |
| Epochs | 5 | 5 |
| Max Sequence Length | 128 | 128 |
| Batch Size (per GPU) | 8 | 2 |
| Gradient Accumulation | 4 | 16 |

**Stage 2 (English COPA)**: Uses same hyperparameters as Stage 1, continuing from the SIQA checkpoint.

Sources: [scripts/train_pawsx.sh:25-45](), [scripts/train_xcopa.sh:29-54]()

## Prediction Output Format

### TSV Format (XNLI, PAWS-X)

Predictions are written to TSV files with one prediction per line:
```
0
1
1
0
...
```

Each line contains only the predicted label (integer).

**File Pattern**: `{output_dir}/{task}/test-{lang}.tsv`

Sources: [evaluate.py:186-187](), [evaluate.py:239-246]()

### JSONL Format (XCOPA)

Predictions are written as JSON objects, one per line:
```json
{"label": 0}
{"label": 1}
{"label": 0}
...
```

**Generation**: [third_party/run_xcopa.py:423-429]() shows prediction writing:
```python
for pred in predictions:
    json_str = json.dumps({'label': int(pred)})
    f.write(json_str + '\n')
```

**File Pattern**: `{output_dir}/xcopa/test-{lang}.jsonl`

Sources: [third_party/run_xcopa.py:423-429](), [evaluate.py:196]()

## Code Structure Map

```mermaid
graph TB
    subgraph "Training Entry Points"
        TRAIN_PAWSX["scripts/train_pawsx.sh<br/>Trains PAWS-X and XNLI"]
        TRAIN_XCOPA["scripts/train_xcopa.sh<br/>Two-stage XCOPA training"]
    end
    
    subgraph "Training Scripts"
        RUN_CLASSIFY["third_party/run_classify.py<br/>Standard classification<br/>BertForSequenceClassification"]
        RUN_XCOPA["third_party/run_xcopa.py<br/>Multiple choice<br/>AutoModelForMultipleChoice"]
    end
    
    subgraph "Data Loading"
        PROCESSORS["Data Processors<br/>XnliProcessor<br/>PawsxProcessor"]
        XCOPA_DATA["third_party/xcopa_data/<br/>xcopa_data.py<br/>XcopaConfig, Xcopa"]
        SIQA_DATA["third_party/siqa_data/<br/>siqa_data.py<br/>SiqaConfig, Siqa"]
    end
    
    subgraph "Evaluation"
        EVALUATE["evaluate.py<br/>evaluate_one_task()<br/>accuracy() metric"]
        READERS["Reader Functions<br/>read_label()<br/>read_xcopa()"]
    end
    
    TRAIN_PAWSX --> RUN_CLASSIFY
    TRAIN_XCOPA --> RUN_XCOPA
    
    RUN_CLASSIFY --> PROCESSORS
    RUN_XCOPA --> XCOPA_DATA
    RUN_XCOPA --> SIQA_DATA
    
    RUN_CLASSIFY --> EVALUATE
    RUN_XCOPA --> EVALUATE
    
    EVALUATE --> READERS
```

Sources: [scripts/train_pawsx.sh](), [scripts/train_xcopa.sh](), [third_party/run_xcopa.py](), [evaluate.py]()

## Key Implementation Details

### Model Type Selection

All classification training scripts determine the model type and apply appropriate flags:

From [scripts/train_pawsx.sh:30-37]():
```bash
if [ $MODEL == "bert-base-multilingual-cased" ]; then
  MODEL_TYPE="bert"
elif [ $MODEL == "xlm-mlm-100-1280" ] || [ $MODEL == "xlm-mlm-tlm-xnli15-1024" ]; then
  MODEL_TYPE="xlm"
  LC=" --do_lower_case"
elif [ $MODEL == "xlm-roberta-large" ] || [ $MODEL == "xlm-roberta-base" ]; then
  MODEL_TYPE="xlmr"
fi
```

**Important**: XLM models require the `--do_lower_case` flag, while BERT and XLM-R do not.

Sources: [scripts/train_pawsx.sh:30-37](), [scripts/train_xcopa.sh:35-42]()

### Tokenizer Loading for XCOPA

XCOPA requires special handling when loading a model checkpoint to ensure the tokenizer is loaded from the original model, not the checkpoint:

From [scripts/train_xcopa.sh:85-92]():
```bash
# Note: XLM-R has trouble loading the tokenizer of an existing model
CUDA_VISIBLE_DEVICES=$GPU python third_party/run_xcopa.py \
  --task ${TASK} \
  --train_lang en \
  --tokenizer_name ${MODEL} \  # Load tokenizer from original model
  --predict_langs ${langs} \
  --model_name_or_path ${SIQA_SAVE_DIR} \  # Load weights from checkpoint
  ...
```

This ensures compatibility when transitioning from the SIQA checkpoint to COPA fine-tuning.

Sources: [scripts/train_xcopa.sh:85-92]()

### Language Coverage

**XNLI Languages**: 15 languages across both XTREME and XTREME-R
```
ar, bg, de, el, en, es, fr, hi, ru, sw, th, tr, ur, vi, zh
```

**PAWS-X Languages**: 7 languages (XTREME only)
```
de, en, es, fr, ja, ko, zh
```

**XCOPA Languages**: 11 languages (XTREME-R only)
```
et, ht, id, it, qu, sw, ta, th, tr, vi, zh
```

Note: English is used for training in all tasks but is only evaluated in XNLI.

Sources: [evaluate.py:141-176](), [scripts/train_pawsx.sh:28](), [scripts/train_xcopa.sh:32]()

---

# Page: Sequence Tagging Tasks

# Sequence Tagging Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluate.py](evaluate.py)
- [scripts/train_pawsx.sh](scripts/train_pawsx.sh)
- [third_party/run_tag.py](third_party/run_tag.py)
- [utils_preprocess.py](utils_preprocess.py)

</details>



This document describes the two sequence tagging tasks in the XTREME benchmark: **UD-POS** (Universal Dependencies Part-of-Speech tagging) and **PAN-X** (WikiAnn Named Entity Recognition). Both tasks follow a token classification paradigm where each input token receives a label. For information about classification tasks like XNLI and PAWS-X, see [3.3](#3.3). For question answering tasks, see [3.2](#3.2).

## Task Overview

The XTREME benchmark includes two sequence tagging tasks, each evaluating different aspects of syntactic and semantic understanding across languages:

| Task | Full Name | Task Type | Languages (XTREME) | Languages (XTREME-R) | Primary Metric |
|------|-----------|-----------|-------------------|---------------------|----------------|
| UD-POS | Universal Dependencies Part-of-Speech Tagging | Part-of-speech tagging | 33 languages | 38 languages | F1 score |
| PAN-X | WikiAnn Named Entity Recognition | Named entity recognition | 40 languages | 50 languages | F1 score |

Both tasks follow the zero-shot cross-lingual transfer paradigm: models are trained on English data and evaluated on test sets in other languages without any target language training data.

**Sources:** [evaluate.py:118-123](), [evaluate.py:126-132](), [evaluate.py:141-176](), [README.md:49-61]()

### UD-POS: Part-of-Speech Tagging

UD-POS uses data from Universal Dependencies v2.5, a framework for consistent annotation of grammar across languages. The task assigns a part-of-speech tag to each token in a sentence. The Universal POS tagset includes 17 tags such as NOUN, VERB, ADJ, ADV, PRON, DET, ADP, NUM, CONJ, PRT, PUNCT, and X (for unknown).

The task evaluates syntactic understanding at the word level, requiring models to identify grammatical categories that may be realized differently across typologically diverse languages.

**Sources:** [README.md:49-54](), [utils_preprocess.py:35]()

### PAN-X: Named Entity Recognition

PAN-X (also known as WikiAnn) is a named entity recognition task using data from Wikipedia articles. The task identifies and classifies named entities in text, using the standard BIO (Begin-Inside-Outside) tagging scheme with three entity types: PER (person), ORG (organization), and LOC (location).

The task evaluates semantic understanding, requiring models to identify entity boundaries and types across languages with different orthographic systems and entity expression patterns.

**Sources:** [README.md:56-61](), [utils_preprocess.py:34]()

## Data Format

Both UD-POS and PAN-X use the CoNLL format, a standard format for sequence labeling tasks. Each file contains one token per line with the token and its label separated by a tab character. Empty lines separate sentences.

### CoNLL Format Structure

```
token1\tlabel1
token2\tlabel2
token3\tlabel3

token1\tlabel1
token2\tlabel2
```

For test data, labels are removed to prevent accidental evaluation during development:
```
token1
token2
token3

token1
token2
```

**Example (UD-POS):**
```
The	DET
cat	NOUN
sat	VERB
on	ADP
the	DET
mat	NOUN
.	PUNCT
```

**Example (PAN-X with BIO scheme):**
```
Barack	B-PER
Obama	I-PER
visited	O
the	O
White	B-LOC
House	I-LOC
.	O
```

**Sources:** [evaluate.py:31-45](), [utils_preprocess.py:38-100](), [utils_preprocess.py:129-189]()

## Data Preprocessing Pipeline

The preprocessing pipeline transforms raw data from Universal Dependencies (CoNLL-U format) or WikiAnn format into the standardized CoNLL format used for training and evaluation. The pipeline has two stages: format conversion and tokenization.

### Preprocessing Architecture

```mermaid
graph TB
    subgraph "Stage 1: Format Conversion"
        UD_RAW["UD Raw Data<br/>.conll files"]
        PANX_RAW["PAN-X Raw Data<br/>lg-split files"]
        
        UD_PROC["udpos_preprocess()<br/>utils_preprocess.py"]
        PANX_PROC["panx_preprocess()<br/>utils_preprocess.py"]
        
        UD_RAW --> UD_PROC
        PANX_RAW --> PANX_PROC
    end
    
    subgraph "Intermediate Format"
        UD_TSV["train/dev/test-{lang}.tsv<br/>Token-label pairs"]
        PANX_TSV["train/dev/test-{lang}.tsv<br/>Token-label pairs"]
        
        UD_PROC --> UD_TSV
        PANX_PROC --> PANX_TSV
    end
    
    subgraph "Stage 2: Tokenization"
        TOKENIZER["TOKENIZERS dict<br/>BertTokenizer<br/>XLMTokenizer<br/>XLMRobertaTokenizer"]
        
        UD_TOK["udpos_tokenize_preprocess()<br/>utils_preprocess.py"]
        PANX_TOK["panx_tokenize_preprocess()<br/>utils_preprocess.py"]
        
        UD_TSV --> UD_TOK
        PANX_TSV --> PANX_TOK
        TOKENIZER -.->|"uses"| UD_TOK
        TOKENIZER -.->|"uses"| PANX_TOK
    end
    
    subgraph "Final Output"
        PROCESSED["Per-language directories<br/>{lang}/train.{model}<br/>{lang}/train.{model}.idx<br/>{lang}/dev.{model}<br/>{lang}/test.{model}"]
        
        UD_TOK --> PROCESSED
        PANX_TOK --> PROCESSED
    end
```

**Sources:** [utils_preprocess.py:28-32](), [utils_preprocess.py:102-128](), [utils_preprocess.py:190-289](), [utils_preprocess.py:38-100](), [utils_preprocess.py:129-189]()

### Stage 1: Format Conversion

The first preprocessing stage converts raw data into the standardized CoNLL format.

#### UD-POS Preprocessing (`udpos_preprocess`)

The UD-POS preprocessing function [utils_preprocess.py:190-289]() reads CoNLL-U formatted files from Universal Dependencies treebanks and converts them to simplified token-label TSV files:

1. **Input**: CoNLL-U files with 10-column format containing detailed linguistic annotations
2. **Processing**:
   - Extracts word forms (column 1) and universal POS tags (column 3)
   - Handles multi-word tokens and empty nodes
   - Removes sentences where all tokens are underscores
   - Strips Unicode zero-width non-joiner characters
3. **Output**: TSV files with format `{split}-{lang}.tsv`

The function processes each language directory in the UD data, handling train/dev/test splits automatically.

#### PAN-X Preprocessing (`panx_preprocess`)

The PAN-X preprocessing function [utils_preprocess.py:102-128]() converts WikiAnn data from its original format to CoNLL:

1. **Input**: Files with format `{lang}-{split}` containing lines like `en:0	B-PER`
2. **Processing**:
   - Extracts tokens by removing language prefix and index (e.g., `en:0` → token)
   - Preserves BIO labels (B-PER, I-PER, B-ORG, I-ORG, B-LOC, I-LOC, O)
   - For test files, removes labels (only outputs tokens)
3. **Output**: TSV files with format `{split}-{lang}.tsv`

**Sources:** [utils_preprocess.py:190-289](), [utils_preprocess.py:102-128]()

### Stage 2: Tokenization and Sequence Splitting

The second preprocessing stage applies subword tokenization and splits long sequences to fit within model maximum length constraints.

#### Tokenization Process

Both `panx_tokenize_preprocess()` [utils_preprocess.py:38-100]() and `udpos_tokenize_preprocess()` [utils_preprocess.py:129-189]() follow the same approach:

1. **Tokenizer Selection**: Load the appropriate tokenizer based on model type (BERT, XLM, or XLM-RoBERTa) from the `TOKENIZERS` dictionary [utils_preprocess.py:28-32]()

2. **Subword Length Calculation**: For each token, compute the number of subwords produced by the tokenizer:
   ```python
   current_subwords_len = len(tokenizer.tokenize(token))
   ```

3. **Sequence Splitting**: Track cumulative subword length and split sequences when they would exceed `max_seq_len = max_len - special_tokens_count`:
   - XLM-RoBERTa requires 3 special tokens (CLS, SEP, and an additional SEP)
   - BERT and XLM require 2 special tokens (CLS, SEP)
   - When adding a token would exceed the limit, start a new sequence

4. **Output Files**:
   - `{split}.{model_name}`: Contains token-label pairs with automatic sequence breaks
   - `{split}.{model_name}.idx`: Contains sentence indices for reconstructing predictions

#### Handling Edge Cases

The preprocessing handles several edge cases:
- **Unknown tokens**: Tokens that produce zero subwords or exceed max length are replaced with `tokenizer.unk_token`
- **Empty tokens**: Skipped in processing
- **Long tokens**: Single tokens longer than max_seq_len are replaced with UNK

**Sources:** [utils_preprocess.py:38-100](), [utils_preprocess.py:129-189](), [utils_preprocess.py:28-32]()

## Training Pipeline

Training for sequence tagging tasks uses the `run_tag.py` script [third_party/run_tag.py](), which implements token classification with support for three multilingual model families.

### Model Architecture

```mermaid
graph TB
    subgraph "MODEL_CLASSES Dictionary"
        BERT_CLASS["'bert'<br/>BertConfig<br/>BertForTokenClassification<br/>BertTokenizer"]
        XLM_CLASS["'xlm'<br/>XLMConfig<br/>XLMForTokenClassification<br/>XLMTokenizer"]
        XLMR_CLASS["'xlmr'<br/>XLMRobertaConfig<br/>XLMRobertaForTokenClassification<br/>XLMRobertaTokenizer"]
    end
    
    subgraph "Input Processing"
        DATA["Preprocessed Data<br/>{lang}/{split}.{model}"]
        EXAMPLES["read_examples_from_file()<br/>utils_tag.py"]
        FEATURES["convert_examples_to_features()<br/>utils_tag.py"]
        DATASET["TensorDataset<br/>input_ids, attention_mask<br/>token_type_ids, label_ids<br/>langs (XLM only)"]
        
        DATA --> EXAMPLES
        EXAMPLES --> FEATURES
        FEATURES --> DATASET
    end
    
    subgraph "Model Training"
        MODEL["Token Classification Model<br/>Pretrained encoder +<br/>Linear classification head"]
        OPTIMIZER["AdamW Optimizer<br/>Linear warmup + decay"]
        TRAIN_LOOP["train() function<br/>Gradient accumulation<br/>Best checkpoint saving"]
        
        DATASET --> TRAIN_LOOP
        MODEL -.-> TRAIN_LOOP
        OPTIMIZER -.-> TRAIN_LOOP
    end
    
    subgraph "Evaluation"
        DEV_EVAL["evaluate() function<br/>mode='dev'"]
        PREDS["Predictions<br/>List of label sequences"]
        SEQEVAL["seqeval metrics<br/>precision_score<br/>recall_score<br/>f1_score"]
        
        TRAIN_LOOP --> DEV_EVAL
        DEV_EVAL --> PREDS
        PREDS --> SEQEVAL
    end
    
    subgraph "Checkpointing"
        BEST_CHECK["checkpoint-best/<br/>Highest F1 on dev set"]
        
        SEQEVAL --> BEST_CHECK
    end
```

**Sources:** [third_party/run_tag.py:64-68](), [third_party/run_tag.py:79-243](), [third_party/run_tag.py:246-324](), [third_party/run_tag.py:327-386]()

### Training Script Usage

The standard training command for sequence tagging tasks is:
```bash
bash scripts/train.sh [MODEL] [udpos|panx]
```

Where `[MODEL]` can be:
- `bert-base-multilingual-cased`
- `xlm-mlm-100-1280`
- `xlm-roberta-large`
- `xlm-roberta-base`

The training script [third_party/run_tag.py]() is invoked with the following key parameters:
- `--task_name`: Either "udpos" or "panx"
- `--train_langs`: Training language(s), typically "en" for zero-shot transfer
- `--predict_langs`: Comma-separated list of evaluation languages
- `--do_train`: Enable training
- `--do_eval`: Enable evaluation on dev set
- `--do_predict`: Enable prediction on test set

**Sources:** [README.md:49-61](), [third_party/run_tag.py:389-483]()

### Training Function

The `train()` function [third_party/run_tag.py:79-243]() implements the main training loop:

**Key Components:**

1. **Data Loading**: Creates `DataLoader` with appropriate sampler (random for training, sequential for distributed)

2. **Optimizer Setup**: 
   - AdamW optimizer with weight decay (except for bias and LayerNorm)
   - Linear learning rate schedule with warmup
   - Optional FP16 training with APEX

3. **Training Loop**:
   - Iterates over epochs and batches
   - Prepares inputs: `input_ids`, `attention_mask`, `token_type_ids` (BERT only), `labels`, `langs` (XLM only)
   - Computes loss and performs backward pass
   - Gradient accumulation and clipping

4. **Checkpoint Saving**:
   - If `--save_only_best_checkpoint` is set: evaluates on dev set after each save interval and saves only when F1 improves
   - Tracks patience counter for early stopping
   - Otherwise: saves checkpoint at regular intervals

5. **Best Model Selection**: Returns the checkpoint with highest F1 score on the dev set

**Sources:** [third_party/run_tag.py:79-243]()

### Feature Conversion

The `load_and_cache_examples()` function [third_party/run_tag.py:327-386]() handles data loading and caching:

1. **Cache Management**: Checks for cached features to avoid reprocessing
2. **Multi-language Support**: Can load and combine data from multiple languages (comma-separated)
3. **Feature Extraction**: Calls `convert_examples_to_features()` from `utils_tag.py` to convert raw text to model inputs
4. **Special Tokens**: Handles model-specific special token placement:
   - BERT: `[CLS] tokens [SEP]`
   - XLM-RoBERTa: `<s> tokens </s> </s>` (extra SEP token)
   - XLM: Includes language IDs
5. **Tensor Creation**: Converts features to PyTorch tensors and creates `TensorDataset`

**Sources:** [third_party/run_tag.py:327-386]()

## Evaluation System

Sequence tagging tasks are evaluated using token-level metrics computed by the `seqeval` library, which properly handles multi-token entities in BIO format.

### Evaluation Metrics

```mermaid
graph LR
    subgraph "Prediction Generation"
        MODEL["Trained Model"]
        TEST_DATA["Test Data<br/>{lang}/test.{model}"]
        LOGITS["Model Logits<br/>Shape: (batch, seq_len, num_labels)"]
        PRED_IDS["Predicted Label IDs<br/>argmax over label dimension"]
        
        TEST_DATA --> MODEL
        MODEL --> LOGITS
        LOGITS --> PRED_IDS
    end
    
    subgraph "Label Reconstruction"
        LABEL_MAP["label_map<br/>{id: label_string}"]
        PRED_LIST["preds_list<br/>List of label sequences"]
        GOLD_LIST["out_label_list<br/>Gold label sequences"]
        
        PRED_IDS --> PRED_LIST
        LABEL_MAP -.-> PRED_LIST
        LABEL_MAP -.-> GOLD_LIST
    end
    
    subgraph "Seqeval Metrics"
        PREC["precision_score()<br/>seqeval.metrics"]
        REC["recall_score()<br/>seqeval.metrics"]
        F1["f1_score()<br/>seqeval.metrics"]
        
        PRED_LIST --> PREC
        GOLD_LIST --> PREC
        PRED_LIST --> REC
        GOLD_LIST --> REC
        PRED_LIST --> F1
        GOLD_LIST --> F1
    end
    
    subgraph "Results"
        METRICS["Results dict<br/>precision, recall, f1"]
        
        PREC --> METRICS
        REC --> METRICS
        F1 --> METRICS
    end
```

**Sources:** [third_party/run_tag.py:246-324](), [evaluate.py:74-78]()

### Evaluation Functions

#### Task-Specific Evaluation (`run_tag.py`)

The `evaluate()` function [third_party/run_tag.py:246-324]() performs evaluation during training and testing:

1. **Data Loading**: Loads evaluation dataset for specified language and mode (dev/test)
2. **Inference**: Runs model in eval mode to generate logits
3. **Prediction Extraction**:
   - Applies argmax to get predicted label IDs
   - Filters out padding tokens using `pad_token_label_id`
   - Maps label IDs to label strings using `label_map`
4. **Metric Computation**: Calls seqeval functions to compute precision, recall, and F1:
   - `precision_score(out_label_list, preds_list)`
   - `recall_score(out_label_list, preds_list)`
   - `f1_score(out_label_list, preds_list)`

The seqeval library properly handles BIO tagging by treating multi-token entities as single units for scoring.

**Sources:** [third_party/run_tag.py:246-324](), [third_party/run_tag.py:29]()

#### Benchmark Evaluation (`evaluate.py`)

The benchmark evaluation system [evaluate.py]() provides task-agnostic evaluation:

**Reading Predictions**: The `read_tag()` function [evaluate.py:31-45]() reads label files:
```python
def read_tag(file):
  """Read labels of NER and POS data."""
  labels = []
  example = []
  with open(file, 'r') as f:
    for line in f:
      line = line.strip()
      if line:
        example.append(line)
      else:
        labels.append(example)
        example = []
```

**Metric Computation**: The `f1()` function [evaluate.py:74-78]() wraps seqeval:
```python
def f1(labels, predictions, language=None):
  f1_val = f1_score(labels, predictions)
  prec = precision_score(labels, predictions)
  rec = recall_score(labels, predictions)
  return {'f1': f1_val * 100, 'precision': prec * 100, 'recall': rec * 100}
```

**Task Registration**: Both tasks are registered in evaluation mappings:
- `READER_FUNCTION`: Maps 'panx' and 'udpos' to `read_tag` [evaluate.py:185-197]()
- `METRIC_FUNCTION`: Maps 'panx' and 'udpos' to `f1` [evaluate.py:200-212]()
- Task grouping: Both listed under 'tagging' group [evaluate.py:118-123]()

**Sources:** [evaluate.py:31-45](), [evaluate.py:74-78](), [evaluate.py:185-212]()

### Prediction Output Format

The `save_predictions()` function [third_party/run_tag.py:674-695]() saves predictions in the evaluation format:

**Output Structure:**
```
label1
label2
label3

label1
label2
```

The function uses the `.idx` file to determine sentence boundaries and inserts blank lines appropriately. Each prediction line contains only the label, matching the format expected by `read_tag()`.

**Sources:** [third_party/run_tag.py:674-695]()

## Language Coverage

Both sequence tagging tasks cover a wide range of typologically diverse languages, with XTREME-R extending coverage beyond the original XTREME benchmark.

### Supported Languages

**UD-POS Languages:**

| XTREME (33 languages) | XTREME-R Additional (5 languages) |
|----------------------|-----------------------------------|
| af, ar, bg, de, el, en, es, et, eu, fa, fi, fr, he, hi, hu, id, it, ja, kk, ko, mr, nl, pt, ru, ta, te, th, tl, tr, ur, vi, yo, zh | lt, pl, uk, wo, ro |

**PAN-X Languages:**

| XTREME (40 languages) | XTREME-R Additional (10 languages) |
|----------------------|-----------------------------------|
| ar, he, vi, id, jv, ms, tl, eu, ml, ta, te, af, nl, en, de, el, bn, hi, mr, ur, fa, fr, it, pt, es, bg, ru, ja, ka, ko, th, sw, yo, my, zh, kk, tr, et, fi, hu | qu, pl, uk, az, lt, pa, gu, ro |

**Sources:** [evaluate.py:141-176](), [utils_preprocess.py:34-36]()

### Zero-Shot Cross-Lingual Transfer

Both tasks follow the zero-shot cross-lingual transfer paradigm:

1. **Training**: Models are fine-tuned exclusively on English training data
2. **Development**: English development set is used for hyperparameter tuning and model selection
3. **Testing**: Models are evaluated on test sets in all target languages without any target language training data

This setup evaluates the ability of multilingual pre-trained models to transfer linguistic knowledge from English to other languages, testing their cross-lingual representation capabilities.

**Sources:** [README.md:43-46](), [third_party/run_tag.py:479-480]()

### Training Data Availability

Training data is available only for English:
- **English split generation** [utils_preprocess.py:86-89](): Creates `train`, `dev`, and `test` files
- **Other languages** [utils_preprocess.py:89](): Only `dev` and `test` files are generated

This enforces the zero-shot paradigm by making it impossible to accidentally train on target language data.

**Sources:** [utils_preprocess.py:86-89]()

## Integration with XTREME Benchmark

Sequence tagging tasks contribute to the overall XTREME and XTREME-R scores through the tagging task group.

### Score Aggregation

The benchmark evaluation computes:

1. **Per-language F1**: F1 score for each language
2. **Average F1**: Mean F1 across all languages for each task
3. **Task group score**: Average of UD-POS and PAN-X average F1 scores
4. **Overall XTREME score**: Average across all four task groups (classification, tagging, QA, retrieval)

**Task Grouping** [evaluate.py:118-132]():
```python
XTREME_GROUP2TASK = {
    'classification': ['pawsx', 'xnli'],
    'tagging': ['udpos', 'panx'],
    'qa': ['xquad', 'mlqa', 'tydiqa'],
    'retrieval': ['bucc2018', 'tatoeba'],
}

XTREME_R_GROUP2TASK = {
    'classification': ['xnli', 'xcopa'],
    'tagging': ['udpos', 'panx'],
    'qa': ['xquad', 'mlqa', 'tydiqa'],
    'retrieval': ['tatoeba', 'mewslix'],
    'multi_choice': ['xcopa'],
}
```

**Metric Selection** [evaluate.py:292-293]():
```python
elif 'avg_f1' in score:
    score['avg_metric'] = score['avg_f1']
```

For detailed information on benchmark evaluation and score computation, see [5.2](#5.2).

**Sources:** [evaluate.py:118-132](), [evaluate.py:286-298](), [evaluate.py:306-320]()

---

# Page: Model Architectures and Training

# Model Architectures and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/train_pawsx.sh](scripts/train_pawsx.sh)
- [third_party/run_retrieval_qa.py](third_party/run_retrieval_qa.py)
- [third_party/run_tag.py](third_party/run_tag.py)

</details>



This document provides an overview of the model architectures supported by the XTREME benchmark and the training patterns used across different task types. The XTREME repository supports three families of pre-trained multilingual models (BERT, XLM, XLM-RoBERTa) and employs different training strategies depending on the task category.

For detailed information on:
- Specific model architectures and tokenization, see [Supported Model Architectures](#4.1)
- Retrieval model training pipelines, see [Retrieval Model Training](#4.2)
- Standard fine-tuning procedures for classification/tagging/QA tasks, see [Standard Fine-tuning](#4.3)

## Supported Model Families

The XTREME benchmark supports three pre-trained multilingual model families. These models are selected because they are trained on multilingual data and can perform zero-shot cross-lingual transfer.

| Model Family | Supported Variants | Model Type Identifier |
|--------------|-------------------|----------------------|
| BERT | `bert-base-multilingual-cased` | `bert` |
| XLM | `xlm-mlm-100-1280`, `xlm-mlm-tlm-xnli15-1024` | `xlm` |
| XLM-RoBERTa | `xlm-roberta-base`, `xlm-roberta-large` | `xlmr` |

**Sources:** [README.md:47](), [scripts/train_pawsx.sh:17-37]()

### MODEL_CLASSES Abstraction Pattern

The codebase uses a `MODEL_CLASSES` dictionary pattern to abstract model-specific implementations. This allows the same training code to work with different model architectures by mapping a model type string to its configuration class, model class, and tokenizer class.

**Standard Tasks (Classification, Tagging, QA):**

```python
MODEL_CLASSES = {
  "bert": (BertConfig, BertForTokenClassification, BertTokenizer),
  "xlm": (XLMConfig, XLMForTokenClassification, XLMTokenizer),
  "xlmr": (XLMRobertaConfig, XLMRobertaForTokenClassification, XLMRobertaTokenizer),
}
```

**Retrieval Tasks:**

```python
MODEL_CLASSES = {
  "bert-retrieval": (BertConfig, BertForRetrieval, BertTokenizer),
  "xlmr-retrieval": (XLMRobertaConfig, XLMRobertaForRetrieval, XLMRobertaTokenizer),
}
```

**Sources:** [third_party/run_tag.py:64-68](), [third_party/run_retrieval_qa.py:58-62]()

## Model Architecture Overview

```mermaid
graph TB
    subgraph PretrainedModels["Pre-trained Multilingual Models"]
        BERT["bert-base-<br/>multilingual-cased"]
        XLM["xlm-mlm-100-1280<br/>xlm-mlm-tlm-xnli15-1024"]
        XLMR["xlm-roberta-base<br/>xlm-roberta-large"]
    end
    
    subgraph TaskSpecificHeads["Task-Specific Model Heads"]
        BertCLS["BertForSequenceClassification"]
        BertTOK["BertForTokenClassification"]
        BertQA["BertForQuestionAnswering"]
        XLMCLS["XLMForSequenceClassification"]
        XLMTOK["XLMForTokenClassification"]
        XLMQA["XLMForQuestionAnswering"]
        XLMRCLS["XLMRobertaForSequenceClassification"]
        XLMRTOK["XLMRobertaForTokenClassification"]
        XLMRQA["XLMRobertaForQuestionAnswering"]
    end
    
    subgraph RetrievalHeads["Retrieval Model Variants"]
        BertRET["BertForRetrieval"]
        XLMRRET["XLMRobertaForRetrieval"]
    end
    
    subgraph Tasks["Task Categories"]
        CLS["Classification<br/>XNLI, PAWS-X, XCOPA"]
        TAG["Tagging<br/>UD-POS, PAN-X"]
        QA["Question Answering<br/>XQuAD, MLQA, TyDiQA"]
        RET["Retrieval<br/>LAReQA, Mewsli-X"]
    end
    
    BERT --> BertCLS
    BERT --> BertTOK
    BERT --> BertQA
    BERT --> BertRET
    
    XLM --> XLMCLS
    XLM --> XLMTOK
    XLM --> XLMQA
    
    XLMR --> XLMRCLS
    XLMR --> XLMRTOK
    XLMR --> XLMRQA
    XLMR --> XLMRRET
    
    BertCLS --> CLS
    XLMCLS --> CLS
    XLMRCLS --> CLS
    
    BertTOK --> TAG
    XLMTOK --> TAG
    XLMRTOK --> TAG
    
    BertQA --> QA
    XLMQA --> QA
    XLMRQA --> QA
    
    BertRET --> RET
    XLMRRET --> RET
```

**Model Architecture Selection Diagram**: Shows how pre-trained models are adapted with task-specific heads. Standard tasks use classification/tagging/QA heads from Transformers library, while retrieval tasks use custom dual-encoder heads.

**Sources:** [third_party/run_tag.py:64-68](), [third_party/run_retrieval_qa.py:58-62](), [README.md:47]()

## Tokenization Strategy by Model

Each model family has specific tokenization requirements that affect how inputs are preprocessed:

| Model | Tokenizer | Case Sensitivity | Token Type IDs | Language IDs | Special Tokens |
|-------|-----------|------------------|----------------|--------------|----------------|
| BERT | `BertTokenizer` | Case-sensitive | Required | Not used | `[CLS]`, `[SEP]` |
| XLM | `XLMTokenizer` | Optional (via `--do_lower_case`) | Optional | Required for XLM | `<s>`, `</s>` |
| XLM-RoBERTa | `XLMRobertaTokenizer` | Required (via `--do_lower_case`) | Not used | Not used | `<s>`, `</s>` |

**Key Differences:**

- **BERT**: Uses `token_type_ids` to distinguish between segments in sentence pairs. Does not require lowercasing.
- **XLM**: Uses `langs` parameter to specify language IDs. Supports optional lowercasing.
- **XLM-RoBERTa**: Does not use token type IDs. Requires `--do_lower_case` flag for proper operation. Uses RoBERTa-style special tokens.

**Sources:** [scripts/train_pawsx.sh:29-37](), [third_party/run_tag.py:151](), [third_party/run_retrieval_qa.py:188-191]()

## Training Configuration

```mermaid
graph LR
    subgraph InputArgs["Command-line Arguments"]
        MODEL["--model_name_or_path<br/>bert-base-multilingual-cased"]
        MTYPE["--model_type<br/>bert/xlm/xlmr"]
        TASK["--task_name<br/>pawsx/xnli/etc"]
    end
    
    subgraph Selection["Model Selection Logic"]
        LOOKUP["MODEL_CLASSES[model_type]"]
        CONFIG["config_class"]
        MCLASS["model_class"]
        TCLASS["tokenizer_class"]
    end
    
    subgraph Loading["Model Initialization"]
        LOADCFG["config_class.from_pretrained()"]
        LOADTOK["tokenizer_class.from_pretrained()"]
        LOADMOD["model_class.from_pretrained()"]
    end
    
    subgraph Training["Training Setup"]
        OPTIMIZER["AdamW optimizer"]
        SCHEDULER["Linear warmup + decay"]
        TRAIN["Training loop"]
    end
    
    MODEL --> LOOKUP
    MTYPE --> LOOKUP
    LOOKUP --> CONFIG
    LOOKUP --> MCLASS
    LOOKUP --> TCLASS
    
    CONFIG --> LOADCFG
    TCLASS --> LOADTOK
    MCLASS --> LOADMOD
    
    LOADCFG --> LOADMOD
    LOADTOK --> TRAIN
    LOADMOD --> TRAIN
    
    TRAIN --> OPTIMIZER
    TRAIN --> SCHEDULER
```

**Model Loading and Training Flow**: Shows how command-line arguments are used to select and load the appropriate model, tokenizer, and configuration, then set up training.

**Sources:** [third_party/run_tag.py:534-561](), [third_party/run_retrieval_qa.py:609-637]()

## Training Hyperparameters

The repository provides task-specific training scripts that configure hyperparameters based on the model and task. Here are the key hyperparameters:

### Common Hyperparameters

| Parameter | Typical Value | Description |
|-----------|---------------|-------------|
| `learning_rate` | 2e-5 to 5e-5 | Initial learning rate for AdamW |
| `num_train_epochs` | 3 to 5 | Number of training epochs |
| `per_gpu_train_batch_size` | 2 to 8 | Batch size per GPU (adjusted by model size) |
| `gradient_accumulation_steps` | 4 to 16 | Accumulation steps (inversely proportional to batch size) |
| `max_seq_length` | 128 to 384 | Maximum sequence length (task-dependent) |
| `warmup_steps` | 0 | Linear warmup steps |
| `weight_decay` | 0.0 | Weight decay coefficient |
| `adam_epsilon` | 1e-8 | Epsilon for AdamW optimizer |
| `max_grad_norm` | 1.0 | Maximum gradient norm for clipping |

### Model-Specific Batch Size Configuration

Large models require smaller batch sizes and compensate with gradient accumulation:

```python
if [ $MODEL == "xlm-mlm-100-1280" ] || [ $MODEL == "xlm-roberta-large" ]; then
  BATCH_SIZE=2
  GRAD_ACC=16
else
  BATCH_SIZE=8
  GRAD_ACC=4
fi
```

This ensures consistent effective batch size across different model sizes.

**Sources:** [scripts/train_pawsx.sh:25-45](), [third_party/run_tag.py:94-102]()

## Optimizer and Scheduler Configuration

All training scripts use the same optimizer and learning rate scheduler configuration:

### AdamW Optimizer

The optimizer excludes bias and LayerNorm parameters from weight decay:

```python
no_decay = ["bias", "LayerNorm.weight"]
optimizer_grouped_parameters = [
  {
    "params": [p for n, p in model.named_parameters() if not any(nd in n for nd in no_decay)],
    "weight_decay": args.weight_decay,
  },
  {"params": [p for n, p in model.named_parameters() if any(nd in n for nd in no_decay)], "weight_decay": 0.0},
]
optimizer = AdamW(optimizer_grouped_parameters, lr=args.learning_rate, eps=args.adam_epsilon)
```

**Sources:** [third_party/run_tag.py:94-101](), [third_party/run_retrieval_qa.py:93-101]()

### Learning Rate Schedule

Linear warmup with linear decay is used:

```python
scheduler = get_linear_schedule_with_warmup(
  optimizer, num_warmup_steps=args.warmup_steps, num_training_steps=t_total
)
```

The total training steps `t_total` is calculated as:
```
t_total = len(train_dataloader) // gradient_accumulation_steps * num_train_epochs
```

**Sources:** [third_party/run_tag.py:102](), [third_party/run_retrieval_qa.py:102-104]()

## Mixed Precision Training

The codebase supports mixed precision training (FP16) using NVIDIA Apex:

```python
if args.fp16:
  try:
    from apex import amp
  except ImportError:
    raise ImportError("Please install apex from https://www.github.com/nvidia/apex to use fp16 training.")
  model, optimizer = amp.initialize(model, optimizer, opt_level=args.fp16_opt_level)
```

When using FP16, gradient scaling is applied during backpropagation:

```python
if args.fp16:
  with amp.scale_loss(loss, optimizer) as scaled_loss:
    scaled_loss.backward()
else:
  loss.backward()
```

**Sources:** [third_party/run_tag.py:103-108](), [third_party/run_retrieval_qa.py:114-120]()

## Distributed Training Support

Both standard and retrieval training scripts support distributed training:

### GPU Configuration

```python
if args.local_rank == -1 or args.no_cuda:
  device = torch.device("cuda" if torch.cuda.is_available() and not args.no_cuda else "cpu")
  args.n_gpu = torch.cuda.device_count()
else:
  # Distributed training
  torch.cuda.set_device(args.local_rank)
  device = torch.device("cuda", args.local_rank)
  torch.distributed.init_process_group(backend="nccl")
  args.n_gpu = 1
```

### Distributed Data Sampling

```python
train_sampler = RandomSampler(train_dataset) if args.local_rank == -1 else DistributedSampler(train_dataset)
```

### Distributed Model Wrapper

```python
if args.local_rank != -1:
  model = torch.nn.parallel.DistributedDataParallel(
    model, device_ids=[args.local_rank], output_device=args.local_rank, find_unused_parameters=True
  )
```

**Sources:** [third_party/run_tag.py:499-508](), [third_party/run_retrieval_qa.py:576-584]()

## Training Loop Structure

```mermaid
graph TB
    START["Training Start"]
    EPOCH["For each epoch"]
    BATCH["For each batch"]
    FORWARD["Forward pass:<br/>outputs = model(**inputs)"]
    LOSS["Compute loss"]
    BACKWARD["Backward pass"]
    ACCUMULATE["Gradient accumulation"]
    UPDATE["Optimizer step"]
    SCHEDULE["Scheduler step"]
    LOG["Log metrics"]
    SAVE["Save checkpoint"]
    EVAL["Evaluate on dev"]
    
    START --> EPOCH
    EPOCH --> BATCH
    BATCH --> FORWARD
    FORWARD --> LOSS
    LOSS --> BACKWARD
    BACKWARD --> ACCUMULATE
    ACCUMULATE -->|Every N steps| UPDATE
    UPDATE --> SCHEDULE
    SCHEDULE -->|logging_steps| LOG
    SCHEDULE -->|save_steps| SAVE
    SAVE -->|save_only_best| EVAL
    EVAL --> BATCH
    LOG --> BATCH
    BATCH -->|Next batch| BATCH
    BATCH -->|End epoch| EPOCH
    EPOCH -->|End training| END["Training Complete"]
```

**Training Loop Flow**: Shows the structure of the training loop, including forward/backward passes, gradient accumulation, logging, checkpointing, and evaluation.

**Sources:** [third_party/run_tag.py:140-243](), [third_party/run_retrieval_qa.py:173-257]()

## Model Checkpointing

### Checkpoint Saving

Models are saved periodically during training:

```python
if args.local_rank in [-1, 0] and args.save_steps > 0 and global_step % args.save_steps == 0:
  output_dir = os.path.join(args.output_dir, "checkpoint-{}".format(global_step))
  if not os.path.exists(output_dir):
    os.makedirs(output_dir)
  model_to_save = model.module if hasattr(model, "module") else model
  model_to_save.save_pretrained(output_dir)
  tokenizer.save_pretrained(output_dir)
  torch.save(args, os.path.join(output_dir, "training_args.bin"))
```

**Sources:** [third_party/run_tag.py:223-231](), [third_party/run_retrieval_qa.py:233-247]()

### Best Checkpoint Selection

The training scripts support saving only the best checkpoint based on development set performance:

```python
if args.save_only_best_checkpoint:
  result, _ = evaluate(args, model, tokenizer, labels, pad_token_label_id, mode="dev", prefix=global_step, lang=args.train_langs, lang2id=lang2id)
  if result["f1"] > best_score:
    best_score = result["f1"]
    output_dir = os.path.join(args.output_dir, "checkpoint-best")
    best_checkpoint = output_dir
    # Save model
    model_to_save = model.module if hasattr(model, "module") else model
    model_to_save.save_pretrained(output_dir)
```

**Sources:** [third_party/run_tag.py:195-209]()

## Task-Specific Input Formatting

Different task types require different input formatting:

### Standard Tasks (Classification, Tagging, QA)

```python
inputs = {"input_ids": batch[0],
          "attention_mask": batch[1],
          "labels": batch[3]}

if args.model_type != "distilbert":
  inputs["token_type_ids"] = batch[2] if args.model_type in ["bert", "xlnet"] else None

if args.model_type == "xlm":
  inputs["langs"] = batch[4]
```

**Sources:** [third_party/run_tag.py:145-154]()

### Retrieval Tasks

Retrieval tasks encode questions and answers separately:

```python
inputs = {
  "q_input_ids": batch[0],
  "q_attention_mask": batch[1],
  "q_token_type_ids": None if args.model_type == "xlmr-retrieval" else batch[2],
  "a_input_ids": batch[3],
  "a_attention_mask": batch[4],
  "a_token_type_ids": None if args.model_type == "xlmr-retrieval" else batch[5],
}
```

**Sources:** [third_party/run_retrieval_qa.py:185-192]()

## Model Type Determination Flow

```mermaid
graph TD
    INPUT["Model Name<br/>e.g., bert-base-multilingual-cased"]
    
    CHECK1{"Is model<br/>bert-base-*?"}
    CHECK2{"Is model<br/>xlm-mlm-*?"}
    CHECK3{"Is model<br/>xlm-roberta-*?"}
    
    BERT["model_type = 'bert'<br/>No lowercasing"]
    XLM["model_type = 'xlm'<br/>Add --do_lower_case"]
    XLMR["model_type = 'xlmr'<br/>Must use lowercasing"]
    
    LOOKUP["MODEL_CLASSES[model_type]"]
    
    CLASSES["config_class,<br/>model_class,<br/>tokenizer_class"]
    
    INIT["Initialize model,<br/>config, tokenizer"]
    
    INPUT --> CHECK1
    CHECK1 -->|Yes| BERT
    CHECK1 -->|No| CHECK2
    CHECK2 -->|Yes| XLM
    CHECK2 -->|No| CHECK3
    CHECK3 -->|Yes| XLMR
    
    BERT --> LOOKUP
    XLM --> LOOKUP
    XLMR --> LOOKUP
    
    LOOKUP --> CLASSES
    CLASSES --> INIT
```

**Model Type Selection Flow**: Shows how the model type string is determined from the model name and used to look up the appropriate classes.

**Sources:** [scripts/train_pawsx.sh:30-37]()

## Early Stopping

The tagging script supports early stopping based on development set performance:

```python
if args.eval_patience > 0 and patience > args.eval_patience:
  logger.info("early stop! patience={}".format(patience))
  epoch_iterator.close()
  train_iterator.close()
  return global_step, tr_loss / global_step
```

Patience is incremented when the development F1 score does not improve:

```python
if result["f1"] > best_score:
  best_score = result["f1"]
  patience = 0
else:
  patience += 1
```

**Sources:** [third_party/run_tag.py:212-221]()

## Language-Specific Configuration

### XLM Language IDs

XLM models use language embeddings that require `lang2id` mapping:

```python
lang2id = config.lang2id if args.model_type == "xlm" else None
```

During training, language IDs are passed as an additional input:

```python
if args.model_type == "xlm":
  inputs["langs"] = batch[4]
```

**Sources:** [third_party/run_tag.py:554-555](), [third_party/run_tag.py:154]()

### Training Languages

For standard tasks, training can be performed on multiple languages simultaneously:

```bash
--train_langs en
```

The data loader concatenates examples from all specified languages.

**Sources:** [third_party/run_tag.py:479]()

---

# Page: Supported Model Architectures

# Supported Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/train_lareqa.sh](scripts/train_lareqa.sh)
- [scripts/train_pawsx.sh](scripts/train_pawsx.sh)
- [third_party/evaluate_retrieval.py](third_party/evaluate_retrieval.py)
- [third_party/run_tag.py](third_party/run_tag.py)

</details>



## Purpose and Scope

This document details the model architectures supported by the XTREME benchmark codebase, including their tokenization strategies, configuration requirements, and the abstraction patterns used to support multiple model families across different tasks. For information about training retrieval-specific models, see [Retrieval Model Training](#4.2). For standard fine-tuning procedures, see [Standard Fine-tuning](#4.3).

The repository supports three main transformer model families with consistent interfaces through the `MODEL_CLASSES` abstraction pattern:
- **BERT** (Bidirectional Encoder Representations from Transformers)
- **XLM** (Cross-lingual Language Model)
- **XLM-RoBERTa** (Cross-lingual RoBERTa)

Each family has multiple variants for different task types (classification, tagging, question answering, and retrieval).

## Supported Pretrained Models

The following table lists the pretrained models that are explicitly supported and tested in the XTREME benchmark:

| Model Family | Pretrained Model Name | Model Type Key | Case-Sensitive | Supports Language IDs |
|--------------|----------------------|----------------|----------------|----------------------|
| BERT | `bert-base-multilingual-cased` | `bert` | Yes | No |
| XLM | `xlm-mlm-100-1280` | `xlm` | No (requires `--do_lower_case`) | Yes |
| XLM | `xlm-mlm-tlm-xnli15-1024` | `xlm` | No (requires `--do_lower_case`) | Yes |
| XLM-RoBERTa | `xlm-roberta-base` | `xlmr` | No (requires `--do_lower_case`) | No |
| XLM-RoBERTa | `xlm-roberta-large` | `xlmr` | No (requires `--do_lower_case`) | No |

**Sources:** [README.md:47](), [scripts/train_pawsx.sh:30-37]()

## MODEL_CLASSES Abstraction Pattern

The codebase uses a dictionary-based abstraction pattern called `MODEL_CLASSES` to decouple task implementations from specific model architectures. This pattern appears in multiple files with task-specific variants:

```mermaid
graph TB
    subgraph "MODEL_CLASSES Dictionary Pattern"
        KEY["Model Type Key<br/>(string)"]
        TUPLE["(Config, Model, Tokenizer)<br/>class tuple"]
        KEY --> TUPLE
    end
    
    subgraph "Standard Tasks (Classification, Tagging, QA)"
        BERT_STD["bert → (BertConfig,<br/>BertForSequenceClassification,<br/>BertTokenizer)"]
        XLM_STD["xlm → (XLMConfig,<br/>XLMForTokenClassification,<br/>XLMTokenizer)"]
        XLMR_STD["xlmr → (XLMRobertaConfig,<br/>XLMRobertaForTokenClassification,<br/>XLMRobertaTokenizer)"]
    end
    
    subgraph "Retrieval Tasks"
        BERT_RET["bert-retrieval → (BertConfig,<br/>BertForRetrieval,<br/>BertTokenizer)"]
        XLMR_RET["xlmr-retrieval → (XLMRobertaConfig,<br/>XLMRobertaForRetrieval,<br/>XLMRobertaTokenizer)"]
    end
    
    TUPLE -.-> BERT_STD
    TUPLE -.-> XLM_STD
    TUPLE -.-> XLMR_STD
    TUPLE -.-> BERT_RET
    TUPLE -.-> XLMR_RET
    
    LOAD["load_model() function"]
    BERT_STD --> LOAD
    XLM_STD --> LOAD
    XLMR_STD --> LOAD
    BERT_RET --> LOAD
    XLMR_RET --> LOAD
```

**Diagram: MODEL_CLASSES Abstraction Pattern**

The `MODEL_CLASSES` dictionary maps string keys to tuples of `(ConfigClass, ModelClass, TokenizerClass)`. This allows training scripts to select models dynamically based on command-line arguments:

```python
# Generic model loading pattern used throughout codebase
config_class, model_class, tokenizer_class = MODEL_CLASSES[args.model_type]
config = config_class.from_pretrained(args.model_name_or_path)
tokenizer = tokenizer_class.from_pretrained(args.model_name_or_path)
model = model_class.from_pretrained(args.model_name_or_path, config=config)
```

**Sources:** [third_party/evaluate_retrieval.py:55-62](), [third_party/run_tag.py:64-68]()

## Model Families and Task-Specific Variants

```mermaid
graph LR
    subgraph "BERT Family"
        BERT_BASE["bert-base-multilingual-cased"]
        BERT_BASE --> BERT_CLS["BertForSequenceClassification"]
        BERT_BASE --> BERT_TOK["BertForTokenClassification"]
        BERT_BASE --> BERT_QA["BertForQuestionAnswering"]
        BERT_BASE --> BERT_RET["BertForRetrieval"]
    end
    
    subgraph "XLM Family"
        XLM_BASE["xlm-mlm-100-1280 /<br/>xlm-mlm-tlm-xnli15-1024"]
        XLM_BASE --> XLM_CLS["XLMForSequenceClassification"]
        XLM_BASE --> XLM_TOK["XLMForTokenClassification"]
        XLM_BASE --> XLM_QA["XLMForQuestionAnswering"]
    end
    
    subgraph "XLM-RoBERTa Family"
        XLMR_BASE["xlm-roberta-base /<br/>xlm-roberta-large"]
        XLMR_BASE --> XLMR_CLS["XLMRobertaForSequenceClassification"]
        XLMR_BASE --> XLMR_TOK["XLMRobertaForTokenClassification"]
        XLMR_BASE --> XLMR_QA["XLMRobertaForQuestionAnswering"]
        XLMR_BASE --> XLMR_RET["XLMRobertaForRetrieval"]
    end
    
    TASKS["Task Types:<br/>• Classification (XNLI, PAWS-X, XCOPA)<br/>• Tagging (UD-POS, PAN-X)<br/>• QA (XQuAD, MLQA, TyDiQA)<br/>• Retrieval (LAReQA, Mewsli-X)"]
    
    BERT_CLS -.-> TASKS
    XLM_CLS -.-> TASKS
    XLMR_CLS -.-> TASKS
```

**Diagram: Model Families and Task Adaptations**

**Sources:** [third_party/evaluate_retrieval.py:55-62](), [third_party/run_tag.py:64-68]()

### BERT Family

The BERT family uses the `bert-base-multilingual-cased` pretrained model, which preserves case sensitivity in tokenization.

**Key Characteristics:**
- **Config Class:** `BertConfig`
- **Tokenizer Class:** `BertTokenizer`
- **Case Handling:** Case-sensitive (no `--do_lower_case` flag)
- **Special Tokens:** Uses `token_type_ids` for segment information
- **Language Conditioning:** None (no language-specific embeddings)

**Model Variants by Task:**
- Classification: `BertForSequenceClassification`
- Tagging: `BertForTokenClassification`
- Question Answering: `BertForQuestionAnswering`
- Retrieval: `BertForRetrieval` (custom implementation)

**Tokenization Example:**
```python
# BERT tokenization produces token_type_ids
tokenizer = BertTokenizer.from_pretrained('bert-base-multilingual-cased')
inputs = {
    "input_ids": ...,
    "attention_mask": ...,
    "token_type_ids": ...  # Segment IDs (0 or 1)
}
```

**Sources:** [third_party/evaluate_retrieval.py:56](), [scripts/train_lareqa.sh:36-38](), [scripts/train_pawsx.sh:30-31]()

### XLM Family

The XLM family includes `xlm-mlm-100-1280` and `xlm-mlm-tlm-xnli15-1024`, both trained with lowercased text.

**Key Characteristics:**
- **Config Class:** `XLMConfig`
- **Tokenizer Class:** `XLMTokenizer`
- **Case Handling:** Not case-sensitive (requires `--do_lower_case` flag)
- **Special Tokens:** Uses `langs` parameter for language-specific embeddings
- **Language Conditioning:** Yes, via `lang2id` mapping in config

**Model Variants by Task:**
- Classification: `XLMForSequenceClassification`
- Tagging: `XLMForTokenClassification`
- Question Answering: `XLMForQuestionAnswering`
- Retrieval: Not implemented (no `XLMForRetrieval`)

**Language ID Handling:**
```python
# XLM requires language IDs for conditioning
config = XLMConfig.from_pretrained('xlm-mlm-100-1280')
langid = config.lang2id.get(lang, config.lang2id["en"])  # Default to English
inputs = {
    "input_ids": ...,
    "attention_mask": ...,
    "langs": torch.LongTensor([[langid] * max_length])  # Language-specific embedding
}
```

The `lang2id` mapping is stored in the model config and maps language codes to embedding indices. This allows XLM to use language-specific position embeddings.

**Sources:** [third_party/evaluate_retrieval.py:57,113-115,154](), [scripts/train_pawsx.sh:32-34](), [third_party/run_tag.py:66,154,277-278]()

### XLM-RoBERTa Family

The XLM-RoBERTa family includes `xlm-roberta-base` and `xlm-roberta-large`, using SentencePiece tokenization.

**Key Characteristics:**
- **Config Class:** `XLMRobertaConfig`
- **Tokenizer Class:** `XLMRobertaTokenizer`
- **Case Handling:** Not case-sensitive (requires `--do_lower_case` flag)
- **Special Tokens:** Does NOT use `token_type_ids` (set to all zeros)
- **Language Conditioning:** None (no language-specific embeddings)

**Model Variants by Task:**
- Classification: `XLMRobertaForSequenceClassification`
- Tagging: `XLMRobertaForTokenClassification`
- Question Answering: `XLMRobertaForQuestionAnswering`
- Retrieval: `XLMRobertaForRetrieval` (custom implementation)

**Tokenization Differences:**
XLM-RoBERTa differs from BERT in several ways:
1. No segment/token type IDs (always zeros)
2. Extra separator token in some tasks (`sep_token_extra=True`)
3. SentencePiece tokenization instead of WordPiece

```python
# XLM-RoBERTa tokenization
tokenizer = XLMRobertaTokenizer.from_pretrained('xlm-roberta-large', do_lower_case=True)
inputs = {
    "input_ids": ...,
    "attention_mask": ...,
    "token_type_ids": torch.zeros_like(input_ids)  # Always zeros, but still required
}
```

**Sources:** [third_party/evaluate_retrieval.py:58](), [scripts/train_lareqa.sh:39-42](), [scripts/train_pawsx.sh:35-37](), [third_party/run_tag.py:67]()

## Tokenization Strategy Comparison

```mermaid
graph TB
    subgraph "Input Processing Flow"
        TEXT["Raw Text Input"]
        TEXT --> TOK_BERT["BertTokenizer"]
        TEXT --> TOK_XLM["XLMTokenizer"]
        TEXT --> TOK_XLMR["XLMRobertaTokenizer"]
    end
    
    subgraph "BERT Tokenization"
        TOK_BERT --> BERT_CASE["Case-Sensitive<br/>(preserve case)"]
        BERT_CASE --> BERT_WP["WordPiece<br/>tokenization"]
        BERT_WP --> BERT_OUT["Output:<br/>• input_ids<br/>• attention_mask<br/>• token_type_ids"]
    end
    
    subgraph "XLM Tokenization"
        TOK_XLM --> XLM_LOWER["Lowercase<br/>(--do_lower_case)"]
        XLM_LOWER --> XLM_WP["WordPiece<br/>tokenization"]
        XLM_WP --> XLM_LANG["Add language ID<br/>(from config.lang2id)"]
        XLM_LANG --> XLM_OUT["Output:<br/>• input_ids<br/>• attention_mask<br/>• langs"]
    end
    
    subgraph "XLM-RoBERTa Tokenization"
        TOK_XLMR --> XLMR_LOWER["Lowercase<br/>(--do_lower_case)"]
        XLMR_LOWER --> XLMR_SP["SentencePiece<br/>tokenization"]
        XLMR_SP --> XLMR_NO_TT["No token_type_ids<br/>(set to zeros)"]
        XLMR_NO_TT --> XLMR_OUT["Output:<br/>• input_ids<br/>• attention_mask<br/>• token_type_ids (zeros)"]
    end
```

**Diagram: Tokenization Strategy Differences**

The table below summarizes the key tokenization differences:

| Feature | BERT | XLM | XLM-RoBERTa |
|---------|------|-----|-------------|
| **Case Sensitivity** | Yes (case-preserved) | No (requires lowercasing) | No (requires lowercasing) |
| **Tokenization Algorithm** | WordPiece | WordPiece | SentencePiece |
| **Token Type IDs** | Yes (segment info) | No | No (always zeros) |
| **Language IDs** | No | Yes (via `langs` parameter) | No |
| **Special Token Handling** | Standard | Standard | Extra separator in some tasks |
| **`--do_lower_case` Flag** | Not used | Required | Required |

**Sources:** [third_party/evaluate_retrieval.py:113-121,134-138,156-157](), [scripts/train_lareqa.sh:36-42](), [scripts/train_pawsx.sh:30-37]()

## Retrieval Model Variants

For LAReQA and Mewsli-X retrieval tasks, the repository implements specialized dual-encoder architectures:

- **`BertForRetrieval`**: Custom BERT-based retrieval model
- **`XLMRobertaForRetrieval`**: Custom XLM-RoBERTa-based retrieval model

These models are registered with separate model type keys in `MODEL_CLASSES`:

```python
MODEL_CLASSES = {
    # ... standard models ...
    "bert-retrieval": (BertConfig, BertForRetrieval, BertTokenizer),
    "xlmr-retrieval": (XLMRobertaConfig, XLMRobertaForRetrieval, XLMRobertaTokenizer),
}
```

**Key Differences from Standard Models:**

1. **Input Format:** Retrieval models accept query-prefixed inputs (`q_input_ids`, `q_attention_mask`, `q_token_type_ids`)
2. **Output Format:** Return dense encodings rather than classification logits
3. **Training Objective:** Contrastive learning between query-answer pairs
4. **Inference Mode:** Support special `inference=True` flag for encoding

```mermaid
graph LR
    subgraph "Standard Model Input"
        STD_IN["• input_ids<br/>• attention_mask<br/>• token_type_ids (or langs)"]
        STD_IN --> STD_MODEL["Standard Transformer"]
        STD_MODEL --> STD_OUT["Task-specific output<br/>(logits, spans, etc.)"]
    end
    
    subgraph "Retrieval Model Input"
        RET_IN["• q_input_ids<br/>• q_attention_mask<br/>• q_token_type_ids<br/>• inference flag"]
        RET_IN --> RET_MODEL["Dual-Encoder<br/>Retrieval Model"]
        RET_MODEL --> RET_OUT["Dense encoding<br/>(768-dim vector)"]
    end
```

**Diagram: Standard vs Retrieval Model Interfaces**

The retrieval models are only supported for BERT and XLM-RoBERTa families. There is no `XLMForRetrieval` implementation:

```python
# Model type checking for retrieval tasks
if task_name in ('mewslix', 'lareqa'):
    if model_type not in ('bert-retrieval', 'xlmr-retrieval'):
        raise NotImplementedError(
            f"model_type {model_type} not implemented for {task_name} task. "
            "Implemented: 'bert-retrieval' and 'xlmr-retrieval'.")
```

For detailed information about training these models, see [Retrieval Model Training](#4.2).

**Sources:** [third_party/evaluate_retrieval.py:59-62,119-121,262-269,310-316](), [scripts/train_lareqa.sh:36-42]()

## Model Selection Pattern in Scripts

Training scripts use a consistent pattern to select model types based on the pretrained model name:

```mermaid
graph TB
    MODEL_NAME["MODEL variable<br/>(pretrained model name)"]
    
    MODEL_NAME --> CHECK_BERT{"Is BERT?<br/>(bert-base-multilingual-cased)"}
    MODEL_NAME --> CHECK_XLM{"Is XLM?<br/>(xlm-mlm-*)"}
    MODEL_NAME --> CHECK_XLMR{"Is XLM-R?<br/>(xlm-roberta-*)"}
    
    CHECK_BERT -->|Yes| BERT_TYPE["MODEL_TYPE='bert'<br/>or 'bert-retrieval'<br/>DO_LOWER_CASE=''"]
    CHECK_XLM -->|Yes| XLM_TYPE["MODEL_TYPE='xlm'<br/>DO_LOWER_CASE='--do_lower_case'"]
    CHECK_XLMR -->|Yes| XLMR_TYPE["MODEL_TYPE='xlmr'<br/>or 'xlmr-retrieval'<br/>DO_LOWER_CASE='--do_lower_case'"]
    
    BERT_TYPE --> SCRIPT["Training Script<br/>(run_classify.py, run_tag.py, etc.)"]
    XLM_TYPE --> SCRIPT
    XLMR_TYPE --> SCRIPT
```

**Diagram: Model Type Selection Logic in Shell Scripts**

Example from `train_lareqa.sh`:
```bash
if [ $MODEL == "bert-base-multilingual-cased" ]; then
  MODEL_TYPE="bert-retrieval"
  DO_LOWER_CASE=""
elif [ $MODEL == "xlm-roberta-large" ]; then
  MODEL_TYPE="xlmr-retrieval"
  DO_LOWER_CASE="--do_lower_case"
fi
```

Example from `train_pawsx.sh`:
```bash
if [ $MODEL == "bert-base-multilingual-cased" ]; then
  MODEL_TYPE="bert"
elif [ $MODEL == "xlm-mlm-100-1280" ] || [ $MODEL == "xlm-mlm-tlm-xnli15-1024" ]; then
  MODEL_TYPE="xlm"
  LC=" --do_lower_case"
elif [ $MODEL == "xlm-roberta-large" ] || [ $MODEL == "xlm-roberta-base" ]; then
  MODEL_TYPE="xlmr"
fi
```

This pattern ensures that:
1. The correct `MODEL_TYPE` key is passed to Python scripts
2. Case-handling flags are set appropriately
3. Task-specific model variants (retrieval vs standard) are selected correctly

**Sources:** [scripts/train_lareqa.sh:36-42](), [scripts/train_pawsx.sh:30-37]()

## Model Loading Implementation

The `load_model()` function in `evaluate_retrieval.py` demonstrates the standard model loading pattern:

```python
def load_model(args, lang, output_hidden_states=None):
    config_class, model_class, tokenizer_class = MODEL_CLASSES[args.model_type]
    config = config_class.from_pretrained(args.model_name_or_path)
    if output_hidden_states is not None:
        config.output_hidden_states = output_hidden_states
    langid = config.lang2id.get(lang, config.lang2id["en"]) if args.model_type == 'xlm' else 0
    tokenizer = tokenizer_class.from_pretrained(args.model_name_or_path, do_lower_case=args.do_lower_case)
    if args.init_checkpoint:
        model = model_class.from_pretrained(args.init_checkpoint, config=config, cache_dir=args.init_checkpoint)
    else:
        model = model_class.from_pretrained(args.model_name_or_path, config=config)
    model.to(args.device)
    model.eval()
    return config, model, tokenizer, langid
```

Key aspects:
1. **Dynamic Class Selection:** Uses `MODEL_CLASSES[args.model_type]` to get appropriate classes
2. **Language ID Extraction:** For XLM models, extracts `langid` from config
3. **Checkpoint Loading:** Supports both pretrained and fine-tuned checkpoints
4. **Device Placement:** Moves model to GPU/CPU as specified
5. **Evaluation Mode:** Sets model to eval mode for inference

**Sources:** [third_party/evaluate_retrieval.py:149-164]()

## Summary

The XTREME repository supports three transformer model families through a consistent `MODEL_CLASSES` abstraction:

| Model Family | Key Features | Retrieval Support | Special Requirements |
|--------------|--------------|-------------------|---------------------|
| **BERT** | Case-sensitive, uses token_type_ids | Yes (`BertForRetrieval`) | None |
| **XLM** | Requires lowercasing, language IDs | No | `--do_lower_case` flag, language conditioning |
| **XLM-RoBERTa** | Requires lowercasing, SentencePiece | Yes (`XLMRobertaForRetrieval`) | `--do_lower_case` flag |

The architecture allows adding new models by:
1. Adding a new entry to `MODEL_CLASSES` dictionaries
2. Implementing task-specific model classes (if needed)
3. Updating shell scripts to recognize the new model name
4. Ensuring tokenizer compatibility with existing input preparation code

**Sources:** [third_party/evaluate_retrieval.py:55-62](), [third_party/run_tag.py:64-68](), [README.md:47]()

---

# Page: Retrieval Model Training

# Retrieval Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_eval_mewslix.sh](scripts/run_eval_mewslix.sh)
- [scripts/train_lareqa.sh](scripts/train_lareqa.sh)
- [scripts/train_mewslix.sh](scripts/train_mewslix.sh)
- [third_party/processors/mewslix.py](third_party/processors/mewslix.py)
- [third_party/run_retrieval_el.py](third_party/run_retrieval_el.py)
- [third_party/run_retrieval_qa.py](third_party/run_retrieval_qa.py)
- [third_party/utils_mewslix.py](third_party/utils_mewslix.py)

</details>



## Purpose and Scope

This page documents the training infrastructure for dual-encoder retrieval models used in XTREME retrieval tasks. These models learn to encode queries and candidates into a shared embedding space where similarity corresponds to relevance.

**Scope:** This page covers the model architecture, training scripts, data processing, and optimization for LAReQA (retrieval question answering) and Mewsli-X (entity linking) tasks. For evaluation of trained retrieval models, see [Retrieval Evaluation](#5.1). For task-specific details, see [LAReQA](#3.1.1) and [Mewsli-X](#3.1.2). For base model architecture details, see [Supported Model Architectures](#4.1).

## Dual-Encoder Architecture

Retrieval model training employs a dual-encoder architecture where separate encoders process queries and candidates independently. This design enables efficient offline encoding of large candidate sets, followed by fast similarity search at inference time.

### Architecture Overview

```mermaid
graph TB
    subgraph "Training Input"
        Q["Query Text<br/>(question or mention)"]
        A["Candidate Text<br/>(answer or entity)"]
    end
    
    subgraph "Tokenization"
        TOK_Q["Query Tokenization<br/>q_input_ids, q_attention_mask, q_token_type_ids"]
        TOK_A["Candidate Tokenization<br/>a_input_ids, a_attention_mask, a_token_type_ids"]
    end
    
    subgraph "Dual Encoders"
        BERT_BASE["Shared Pretrained Transformer<br/>BertModel or XLMRobertaModel"]
        Q_ENC["Query Encoder<br/>(forward pass)"]
        A_ENC["Candidate Encoder<br/>(forward pass)"]
    end
    
    subgraph "Embeddings"
        Q_EMB["Query Embedding<br/>q_encoding (768 or 1024 dim)"]
        A_EMB["Candidate Embedding<br/>a_encoding (768 or 1024 dim)"]
    end
    
    subgraph "Loss Computation"
        SIM["Similarity Matrix<br/>dot product or cosine"]
        LOSS["Contrastive Loss<br/>CrossEntropyLoss with<br/>in-batch negatives"]
    end
    
    Q --> TOK_Q
    A --> TOK_A
    
    TOK_Q --> Q_ENC
    TOK_A --> A_ENC
    
    BERT_BASE -.->|"weights shared"| Q_ENC
    BERT_BASE -.->|"weights shared"| A_ENC
    
    Q_ENC --> Q_EMB
    A_ENC --> A_EMB
    
    Q_EMB --> SIM
    A_EMB --> SIM
    SIM --> LOSS
```

Sources: [third_party/run_retrieval_qa.py:1-717](), [third_party/run_retrieval_el.py:1-693]()

### Model Classes

The repository provides two specialized retrieval model classes that extend base transformer architectures:

| Model Class | Base Architecture | Config Class | Tokenizer Class | Embedding Dimension |
|------------|------------------|--------------|-----------------|---------------------|
| `BertForRetrieval` | BERT (multilingual) | `BertConfig` | `BertTokenizer` | 768 |
| `XLMRobertaForRetrieval` | XLM-RoBERTa | `XLMRobertaConfig` | `XLMRobertaTokenizer` | 768 (base) or 1024 (large) |

These classes implement the dual-encoder pattern, processing query and candidate inputs separately while sharing the underlying transformer weights. The key distinction from standard classification models is that they output embeddings rather than class logits.

```mermaid
graph LR
    subgraph "MODEL_CLASSES Dictionary"
        BR["'bert-retrieval'"]
        XR["'xlmr-retrieval'"]
    end
    
    subgraph "Model Implementations"
        BFR["BertForRetrieval"]
        XRFR["XLMRobertaForRetrieval"]
    end
    
    subgraph "Shared Components"
        BERT["BertModel<br/>(transformer layers)"]
        XLMR["XLMRobertaModel<br/>(transformer layers)"]
    end
    
    BR --> BFR
    XR --> XRFR
    
    BFR --> BERT
    XRFR --> XLMR
    
    BFR --> |"outputs"| Q_OUT1["query_encoding<br/>candidate_encoding<br/>loss"]
    XRFR --> |"outputs"| Q_OUT2["query_encoding<br/>candidate_encoding<br/>loss"]
```

Sources: [third_party/run_retrieval_qa.py:39-62](), [third_party/run_retrieval_el.py:39-62]()

## Training Scripts

### LAReQA Training (run_retrieval_qa.py)

The LAReQA training script fine-tunes retrieval models on SQuAD-format question-answer pairs. Training occurs exclusively on English data, enabling zero-shot cross-lingual transfer.

**Key Training Parameters:**

```mermaid
graph TB
    subgraph "Data Configuration"
        DATA_DIR["Data Directory<br/>SQuAD v1.1 format"]
        TRAIN_FILE["train-v1.1.json"]
        PREDICT_FILE["dev-v1.1.json"]
    end
    
    subgraph "Sequence Configuration"
        MAX_SEQ["max_seq_length: 352<br/>(total tokens)"]
        MAX_Q["max_query_length: 96<br/>(question tokens)"]
        MAX_A["max_answer_length: 256<br/>(answer + context tokens)"]
    end
    
    subgraph "Training Configuration"
        BATCH["per_gpu_train_batch_size: 4"]
        GRAD_ACC["gradient_accumulation_steps: 4<br/>(effective batch: 16)"]
        LR["learning_rate: 2e-5"]
        EPOCHS["num_train_epochs: 3.0"]
        WARMUP["warmup_steps: 0"]
    end
    
    subgraph "Training Script"
        SCRIPT["run_retrieval_qa.py"]
    end
    
    DATA_DIR --> SCRIPT
    TRAIN_FILE --> SCRIPT
    PREDICT_FILE --> SCRIPT
    MAX_SEQ --> SCRIPT
    MAX_Q --> SCRIPT
    MAX_A --> SCRIPT
    BATCH --> SCRIPT
    GRAD_ACC --> SCRIPT
    LR --> SCRIPT
    EPOCHS --> SCRIPT
    WARMUP --> SCRIPT
```

**Shell Script Invocation:**

The [scripts/train_lareqa.sh:1-74]() script provides a convenient wrapper that sets up the training environment and invokes `run_retrieval_qa.py` with appropriate arguments. The script automatically determines model type and tokenizer configuration based on the selected pretrained model.

Sources: [scripts/train_lareqa.sh:1-74](), [third_party/run_retrieval_qa.py:391-717]()

### Mewsli-X Training (run_retrieval_el.py)

The Mewsli-X training script fine-tunes retrieval models on Wikipedia mention-entity pairs for entity linking. Like LAReQA, training uses only English data.

**Key Training Parameters:**

```mermaid
graph TB
    subgraph "Data Configuration"
        DATA_DIR["Data Directory<br/>mewslix/"]
        TRAIN_FILE["wikipedia_pairs-train.jsonl"]
        PREDICT_FILE["wikipedia_pairs-dev.jsonl"]
    end
    
    subgraph "Sequence Configuration"
        MAX_SEQ["max_seq_length: 64<br/>(shorter sequences)"]
    end
    
    subgraph "Training Configuration (mBERT)"
        BATCH_B["per_gpu_train_batch_size: 64"]
        GRAD_ACC_B["gradient_accumulation_steps: 4<br/>(effective batch: 256)"]
        LR_B["learning_rate: 2e-5"]
        EPOCHS_B["num_train_epochs: 2"]
    end
    
    subgraph "Training Configuration (XLM-R Large)"
        BATCH_X["per_gpu_train_batch_size: 8"]
        GRAD_ACC_X["gradient_accumulation_steps: 4<br/>(effective batch: 32)"]
        LR_X["learning_rate: 1e-5"]
        EPOCHS_X["num_train_epochs: 2"]
    end
    
    subgraph "Training Script"
        SCRIPT["run_retrieval_el.py"]
    end
    
    DATA_DIR --> SCRIPT
    TRAIN_FILE --> SCRIPT
    PREDICT_FILE --> SCRIPT
    MAX_SEQ --> SCRIPT
    BATCH_B --> SCRIPT
    BATCH_X --> SCRIPT
    GRAD_ACC_B --> SCRIPT
    GRAD_ACC_X --> SCRIPT
    LR_B --> SCRIPT
    LR_X --> SCRIPT
    EPOCHS_B --> SCRIPT
    EPOCHS_X --> SCRIPT
```

**Notable Differences from LAReQA:**
- Shorter sequences (64 vs 352 tokens) due to entity descriptions being more concise
- Larger effective batch sizes (256 vs 16 for mBERT) to provide more in-batch negatives
- Faster training time (~1 hour on single GPU for mBERT)
- Different data format (JSONL with mention-entity pairs vs. JSON with SQuAD format)

Sources: [scripts/train_mewslix.sh:1-86](), [third_party/run_retrieval_el.py:379-693]()

## Data Format and Feature Conversion

### LAReQA Data Processing

LAReQA training data follows the SQuAD format, where each example contains a question and an answer span within a context passage. The `RetrievalSquadProcessor` loads and processes this data.

**Feature Conversion Pipeline:**

```mermaid
graph TB
    subgraph "Input: SQuAD Format"
        SQUAD["SQuAD JSON<br/>{data: [{paragraphs: [{qas: []}]}]}"]
    end
    
    subgraph "Processor"
        PROC["RetrievalSquadProcessor<br/>get_train_examples()"]
    end
    
    subgraph "Examples"
        EX["RetrievalSquadExample<br/>- qas_id<br/>- question_text<br/>- context_text<br/>- answer_text"]
    end
    
    subgraph "Feature Conversion"
        CONV["retrieval_squad_convert_examples_to_features()"]
        TOK["Tokenizer.encode_plus()"]
    end
    
    subgraph "Features"
        FEAT["RetrievalSquadFeatures<br/>- q_input_ids, q_attention_mask, q_token_type_ids<br/>- a_input_ids, a_attention_mask, a_token_type_ids<br/>- unique_id, example_index"]
    end
    
    subgraph "PyTorch Dataset"
        DS["TensorDataset<br/>6 or 7 tensors"]
    end
    
    SQUAD --> PROC
    PROC --> EX
    EX --> CONV
    CONV --> TOK
    TOK --> FEAT
    FEAT --> DS
```

The conversion process at [third_party/run_retrieval_qa.py:367-388]() tokenizes questions and answers separately, creating dual input representations. Questions are truncated to `max_query_length` tokens, while answers (with context) are truncated to `max_answer_length` tokens.

Sources: [third_party/run_retrieval_qa.py:333-389](), [third_party/processors/lareqa.py]()

### Mewsli-X Data Processing

Mewsli-X uses a custom JSONL format where each line represents a `MentionEntityPair` containing a contextual mention and its corresponding entity description.

**Feature Conversion Pipeline:**

```mermaid
graph TB
    subgraph "Input: JSONL Format"
        JSONL["wikipedia_pairs.jsonl<br/>MentionEntityPair per line"]
    end
    
    subgraph "Schema Classes"
        MEP["MentionEntityPair<br/>- contextual_mention<br/>- entity"]
        CM["ContextualMention<br/>- context<br/>- mention"]
        ENT["Entity<br/>- entity_id<br/>- title<br/>- description"]
    end
    
    subgraph "Processor"
        PROC["WikiELProcessor<br/>get_train_examples()"]
        LOAD["utils_mewslix.load_jsonl()"]
    end
    
    subgraph "Preprocessing"
        PREP_M["preprocess_mention()<br/>Add markup, truncate context"]
        PREP_E["preprocess_entity_description()<br/>Normalize whitespace"]
    end
    
    subgraph "Feature Conversion"
        CONV["convert_wikipedia_examples_to_features()"]
        TOK["Tokenizer.encode_plus()"]
    end
    
    subgraph "Features"
        FEAT["RetrievalSquadFeatures<br/>(reused structure)"]
    end
    
    JSONL --> LOAD
    LOAD --> MEP
    MEP --> CM
    MEP --> ENT
    
    CM --> PROC
    ENT --> PROC
    PROC --> PREP_M
    PROC --> PREP_E
    
    PREP_M --> CONV
    PREP_E --> CONV
    CONV --> TOK
    TOK --> FEAT
```

**Mention Preprocessing:** The `preprocess_mention()` function at [third_party/utils_mewslix.py:562-611]() creates a marked-up representation of the mention in context:
1. Truncates context to a single sentence containing the mention
2. Encloses mention span in marker symbols: `{ mention }`
3. Prepends mention text to prevent truncation: `"mention: context with { mention } highlighted"`

**Entity Preprocessing:** The `preprocess_entity_description()` function at [third_party/utils_mewslix.py:613-618]() normalizes entity descriptions by joining sentences and removing extra whitespace.

Sources: [third_party/processors/mewslix.py:1-240](), [third_party/utils_mewslix.py:562-618](), [third_party/run_retrieval_el.py:323-377]()

## Training Loop and Loss Computation

### Contrastive Learning with In-Batch Negatives

Both training scripts employ contrastive learning where the model learns to maximize similarity between matching query-candidate pairs while minimizing similarity to non-matching pairs within the same batch.

**Loss Computation:**

```mermaid
graph TB
    subgraph "Batch Input (N examples)"
        Q1["Query 1"]
        Q2["Query 2"]
        QN["Query N"]
        A1["Candidate 1"]
        A2["Candidate 2"]
        AN["Candidate N"]
    end
    
    subgraph "Encoder Outputs"
        QE["Query Embeddings<br/>[N x D]"]
        AE["Candidate Embeddings<br/>[N x D]"]
    end
    
    subgraph "Similarity Computation"
        SIM["Similarity Matrix<br/>[N x N]<br/>sim[i,j] = dot(q_i, a_j)"]
    end
    
    subgraph "Loss"
        TARGET["Target: diagonal<br/>[0, 1, 2, ..., N-1]"]
        CE["CrossEntropyLoss<br/>Positive on diagonal,<br/>negatives off-diagonal"]
    end
    
    Q1 --> QE
    Q2 --> QE
    QN --> QE
    A1 --> AE
    A2 --> AE
    AN --> AE
    
    QE --> SIM
    AE --> SIM
    SIM --> CE
    TARGET --> CE
```

The loss treats each query-candidate pair as a classification problem where:
- The correct candidate is the one at the same batch position (diagonal)
- All other candidates in the batch serve as negative examples (off-diagonal)

This approach provides `N-1` negative examples per positive example without additional data loading overhead.

Sources: [third_party/bert.py]() (model implementation), [third_party/xlm_roberta.py]() (model implementation)

### Training Loop Implementation

The `train()` function at [third_party/run_retrieval_qa.py:77-260]() and [third_party/run_retrieval_el.py:77-262]() implements the main training loop:

**Training Loop Structure:**

```mermaid
graph TB
    subgraph "Initialization"
        SETUP["Setup<br/>- DataLoader<br/>- Optimizer (AdamW)<br/>- Scheduler (linear warmup)<br/>- Apex FP16 (optional)<br/>- Multi-GPU / Distributed"]
    end
    
    subgraph "Training Epochs"
        EPOCH["For each epoch"]
        BATCH["For each batch"]
    end
    
    subgraph "Batch Processing"
        INPUTS["Prepare inputs<br/>q_input_ids, q_attention_mask,<br/>q_token_type_ids,<br/>a_input_ids, a_attention_mask,<br/>a_token_type_ids"]
        FORWARD["Model forward pass<br/>loss, q_encodings, a_encodings"]
        BACKWARD["Backward pass<br/>loss.backward()"]
        GRAD_CLIP["Gradient clipping<br/>max_grad_norm: 1.0"]
        OPT_STEP["Optimizer step<br/>every gradient_accumulation_steps"]
    end
    
    subgraph "Periodic Actions"
        LOG["Logging<br/>every logging_steps"]
        EVAL["Evaluation<br/>if evaluate_during_training"]
        SAVE["Checkpointing<br/>every save_steps"]
    end
    
    SETUP --> EPOCH
    EPOCH --> BATCH
    BATCH --> INPUTS
    INPUTS --> FORWARD
    FORWARD --> BACKWARD
    BACKWARD --> GRAD_CLIP
    GRAD_CLIP --> OPT_STEP
    OPT_STEP --> LOG
    LOG --> EVAL
    EVAL --> SAVE
```

**Key Training Parameters:**

| Parameter | LAReQA (mBERT) | Mewsli-X (mBERT) | Purpose |
|-----------|----------------|------------------|---------|
| `per_gpu_train_batch_size` | 4 | 64 | Examples per GPU |
| `gradient_accumulation_steps` | 4 | 4 | Accumulate before update |
| Effective batch size | 16 | 256 | Total examples per update |
| `learning_rate` | 2e-5 | 2e-5 | Initial learning rate |
| `num_train_epochs` | 3.0 | 2 | Training epochs |
| `warmup_steps` | 0 | 0 | Linear warmup steps |
| `weight_decay` | 0.0 | 0.0 | L2 regularization |
| `max_grad_norm` | 1.0 | 1.0 | Gradient clipping threshold |

Sources: [third_party/run_retrieval_qa.py:77-260](), [third_party/run_retrieval_el.py:77-262](), [scripts/train_lareqa.sh:26-35](), [scripts/train_mewslix.sh:25-51]()

### Optimizer and Learning Rate Schedule

Both training scripts use the AdamW optimizer with linear learning rate decay:

**Optimizer Configuration:**
- Parameters are grouped to exclude weight decay from bias and LayerNorm weights
- `adam_epsilon`: 1e-8
- Weight decay: 0.0 (no L2 regularization)

**Learning Rate Schedule:**
```mermaid
graph LR
    START["lr = 0<br/>(if warmup_steps > 0)"]
    WARMUP["Linear warmup<br/>(if warmup_steps > 0)"]
    PEAK["Peak LR<br/>(learning_rate)"]
    DECAY["Linear decay to 0"]
    END["lr = 0"]
    
    START --> WARMUP
    WARMUP --> PEAK
    PEAK --> DECAY
    DECAY --> END
```

With `warmup_steps=0`, training starts immediately at the peak learning rate and decays linearly to zero over the total training steps.

Sources: [third_party/run_retrieval_qa.py:93-104](), [third_party/run_retrieval_el.py:93-104]()

## Checkpointing and Evaluation

### Model Checkpointing

Models are saved periodically during training at intervals specified by `save_steps` (1000 for LAReQA, 100-2000 for Mewsli-X depending on model size):

**Checkpoint Structure:**
```mermaid
graph TB
    subgraph "Output Directory"
        OUT["output_dir/"]
    end
    
    subgraph "Checkpoints"
        CP1["checkpoint-1000/"]
        CP2["checkpoint-2000/"]
        CPN["checkpoint-N/"]
    end
    
    subgraph "Checkpoint Contents"
        MODEL["Model weights<br/>pytorch_model.bin"]
        CONFIG["Model config<br/>config.json"]
        VOCAB["Tokenizer vocab<br/>vocab.txt or sentencepiece.bpe.model"]
        ARGS["Training args<br/>training_args.bin"]
        OPT["Optimizer state<br/>optimizer.pt"]
        SCHED["Scheduler state<br/>scheduler.pt"]
    end
    
    OUT --> CP1
    OUT --> CP2
    OUT --> CPN
    
    CPN --> MODEL
    CPN --> CONFIG
    CPN --> VOCAB
    CPN --> ARGS
    CPN --> OPT
    CPN --> SCHED
```

Checkpoints include optimizer and scheduler states to support resuming training from interruptions. The `model.save_pretrained()` method saves models in a format compatible with the Hugging Face Transformers library.

Sources: [third_party/run_retrieval_qa.py:232-247](), [third_party/run_retrieval_el.py:234-249]()

### Evaluation During Training

When `--evaluate_during_training` is enabled, the training script evaluates the model on the dev set at `logging_steps` intervals:

**Evaluation Process:**

```mermaid
graph TB
    subgraph "Trigger"
        TRIGGER["Every logging_steps<br/>(1000 for LAReQA,<br/>50-500 for Mewsli-X)"]
    end
    
    subgraph "Evaluation"
        LOAD["Load dev dataset"]
        ENCODE["Encode dev examples<br/>(forward pass only)"]
        COMPUTE["Compute loss"]
    end
    
    subgraph "Logging"
        TB["TensorBoard<br/>Log metrics"]
        METRIC["eval_avg_loss"]
    end
    
    TRIGGER --> LOAD
    LOAD --> ENCODE
    ENCODE --> COMPUTE
    COMPUTE --> TB
    COMPUTE --> METRIC
```

The evaluation at [third_party/run_retrieval_qa.py:262-331]() and [third_party/run_retrieval_el.py:264-321]() only computes average loss on the dev set. Full retrieval metrics (mAP@20 for LAReQA, MRR@20 for Mewsli-X) are computed separately using `evaluate_retrieval.py` after training completes.

Sources: [third_party/run_retrieval_qa.py:222-230](), [third_party/run_retrieval_el.py:222-232](), [third_party/run_retrieval_qa.py:262-331](), [third_party/run_retrieval_el.py:264-321]()

## Distributed Training Support

Both training scripts support multi-GPU and distributed training configurations:

**Distributed Training Options:**

| Configuration | Setup | Use Case |
|--------------|-------|----------|
| Single GPU | Default (`local_rank=-1`) | Standard training on one GPU |
| Multi-GPU (DataParallel) | Multiple GPUs, `local_rank=-1` | Multiple GPUs on single machine |
| Distributed (DDP) | `local_rank >= 0` | Multiple machines or advanced single-machine setup |

**Distributed Setup Flow:**

```mermaid
graph TB
    subgraph "Configuration"
        CHECK["Check local_rank and no_cuda"]
    end
    
    subgraph "Single GPU / CPU"
        SINGLE["device = cuda:0 or cpu<br/>n_gpu = count"]
    end
    
    subgraph "Distributed"
        DIST_SETUP["torch.cuda.set_device(local_rank)<br/>torch.distributed.init_process_group('nccl')<br/>n_gpu = 1"]
    end
    
    subgraph "Model Wrapping"
        MULTI["torch.nn.DataParallel<br/>(if n_gpu > 1)"]
        DDP["torch.nn.parallel.DistributedDataParallel<br/>(if local_rank != -1)"]
    end
    
    subgraph "Data Sampling"
        RAND["RandomSampler<br/>(single GPU)"]
        DIST_SAMP["DistributedSampler<br/>(distributed)"]
    end
    
    CHECK --> SINGLE
    CHECK --> DIST_SETUP
    
    SINGLE --> MULTI
    DIST_SETUP --> DDP
    
    SINGLE --> RAND
    DIST_SETUP --> DIST_SAMP
```

For distributed training, only the primary process (rank 0) performs logging, checkpointing, and evaluation to avoid conflicts.

Sources: [third_party/run_retrieval_qa.py:575-584](), [third_party/run_retrieval_el.py:549-558](), [third_party/run_retrieval_qa.py:122-130](), [third_party/run_retrieval_el.py:122-130]()

## Mixed Precision Training (FP16)

Both scripts support mixed precision training through NVIDIA Apex to reduce memory usage and accelerate training:

**FP16 Configuration:**
- Enabled with `--fp16` flag
- Optimization level: `O1` (default, can be changed with `--fp16_opt_level`)
- Requires NVIDIA Apex library installation
- Gradient scaling handled automatically by Apex

When enabled, the model and optimizer are wrapped by `amp.initialize()` at [third_party/run_retrieval_qa.py:114-120]() and [third_party/run_retrieval_el.py:114-120](), and loss scaling is applied during backward passes at [third_party/run_retrieval_qa.py:203-207]() and [third_party/run_retrieval_el.py:203-207]().

Sources: [third_party/run_retrieval_qa.py:114-120](), [third_party/run_retrieval_el.py:114-120](), [third_party/run_retrieval_qa.py:203-207](), [third_party/run_retrieval_el.py:203-207]()

---

# Page: Standard Fine-tuning

# Standard Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/train_pawsx.sh](scripts/train_pawsx.sh)
- [scripts/train_qa.sh](scripts/train_qa.sh)
- [scripts/train_xcopa.sh](scripts/train_xcopa.sh)
- [third_party/run_tag.py](third_party/run_tag.py)
- [third_party/run_xcopa.py](third_party/run_xcopa.py)
- [third_party/siqa_data/siqa_data.py](third_party/siqa_data/siqa_data.py)
- [third_party/xcopa_data/xcopa_data.py](third_party/xcopa_data/xcopa_data.py)

</details>



This page documents the standard fine-tuning approach used for classification, sequence tagging, and question answering tasks in XTREME. For specialized retrieval model training (LAReQA, Mewsli-X), see [Retrieval Model Training](#4.2). For supported model architectures and their configurations, see [Supported Model Architectures](#4.1).

Standard fine-tuning follows the zero-shot cross-lingual transfer paradigm: models pre-trained on multilingual data are fine-tuned on English training data, then evaluated on test data in multiple target languages without further training.

---

## Overview

Standard fine-tuning in XTREME covers three categories of tasks:

| Task Category | Tasks | Training Script | Main Implementation |
|--------------|-------|----------------|---------------------|
| Classification | XNLI, PAWS-X, XCOPA | `train.sh`, `train_pawsx.sh`, `train_xcopa.sh` | `third_party/run_classify.py`, `third_party/run_xcopa.py` |
| Sequence Tagging | UD-POS, PAN-X | `train.sh` | `third_party/run_tag.py` |
| Question Answering | XQuAD, MLQA, TyDiQA | `train_qa.sh` | `third_party/run_squad.py` |

All standard fine-tuning uses pre-trained transformer models from the HuggingFace Transformers library with task-specific heads added on top.

Sources: [README.md:43-97](), [scripts/train_qa.sh](), [scripts/train_pawsx.sh](), [scripts/train_xcopa.sh]()

---

## Training Scripts and Task Mapping

The repository provides shell scripts that orchestrate the fine-tuning process for each task:

```mermaid
graph TB
    subgraph "Shell Scripts"
        TRAIN_SH["train.sh<br/>(generic)"]
        TRAIN_QA["train_qa.sh"]
        TRAIN_PAWSX["train_pawsx.sh"]
        TRAIN_XCOPA["train_xcopa.sh"]
    end
    
    subgraph "Python Implementations"
        RUN_CLASSIFY["third_party/run_classify.py"]
        RUN_TAG["third_party/run_tag.py"]
        RUN_SQUAD["third_party/run_squad.py"]
        RUN_XCOPA["third_party/run_xcopa.py"]
    end
    
    subgraph "Tasks"
        XNLI["XNLI<br/>NLI Classification"]
        PAWSX["PAWS-X<br/>Paraphrase Detection"]
        XCOPA["XCOPA<br/>Causal Reasoning"]
        UDPOS["UD-POS<br/>POS Tagging"]
        PANX["PAN-X<br/>NER"]
        XQUAD["XQuAD"]
        MLQA["MLQA"]
        TYDIQA["TyDiQA"]
    end
    
    TRAIN_SH --> RUN_CLASSIFY
    TRAIN_SH --> RUN_TAG
    TRAIN_PAWSX --> RUN_CLASSIFY
    TRAIN_QA --> RUN_SQUAD
    TRAIN_XCOPA --> RUN_XCOPA
    
    RUN_CLASSIFY --> XNLI
    RUN_CLASSIFY --> PAWSX
    RUN_XCOPA --> XCOPA
    RUN_TAG --> UDPOS
    RUN_TAG --> PANX
    RUN_SQUAD --> XQUAD
    RUN_SQUAD --> MLQA
    RUN_SQUAD --> TYDIQA
```

**Figure 1: Training Script Organization**

Sources: [README.md:49-97](), [scripts/train_qa.sh:1-80](), [scripts/train_pawsx.sh:1-75](), [scripts/train_xcopa.sh:1-116]()

---

## Common Training Parameters

All standard fine-tuning scripts share a common set of hyperparameters, with task-specific and model-specific variations:

### Hyperparameter Configuration

| Parameter | Classification | Sequence Tagging | Question Answering |
|-----------|---------------|------------------|-------------------|
| Learning Rate | 2e-5 (3e-5 for large) | 5e-5 | 3e-5 |
| Epochs | 5 | 3-5 | 3.0 |
| Max Seq Length | 128 | 128 | 384 |
| Batch Size (base) | 8 (2 for large) | 8 | 4 |
| Gradient Accumulation | 4 (16 for large) | 1 | 8 |
| Warmup Steps | 500 | 0 | 500 |
| Weight Decay | 0.0001 | 0.0 | 0.0001 |

The effective batch size is computed as: `per_gpu_batch_size × num_gpus × gradient_accumulation_steps`

Sources: [scripts/train_qa.sh:26-31](), [scripts/train_pawsx.sh:25-45](), [scripts/train_xcopa.sh:29-54](), [third_party/run_tag.py:431-450]()

### Model-Specific Adjustments

```mermaid
graph LR
    MODEL_INPUT["Model Selection"]
    
    subgraph "Configuration Logic"
        BERT["bert-base-multilingual-cased"]
        XLM["xlm-mlm-100-1280"]
        XLMR["xlm-roberta-large"]
    end
    
    subgraph "Batch Size Settings"
        SMALL["batch_size=8<br/>grad_acc=4"]
        LARGE["batch_size=2<br/>grad_acc=16"]
    end
    
    subgraph "Other Settings"
        LC["do_lower_case=True"]
        NO_LC["do_lower_case=False"]
    end
    
    MODEL_INPUT --> BERT
    MODEL_INPUT --> XLM
    MODEL_INPUT --> XLMR
    
    BERT --> SMALL
    BERT --> NO_LC
    
    XLM --> LARGE
    XLM --> LC
    
    XLMR --> LARGE
    XLMR --> NO_LC
```

**Figure 2: Model-Specific Configuration Adjustments**

Sources: [scripts/train_qa.sh:32-38](), [scripts/train_pawsx.sh:30-45](), [scripts/train_xcopa.sh:35-54]()

---

## Training Loop Implementation

The core training loop is implemented in [third_party/run_tag.py:79-243]() and follows a similar pattern across all task types:

```mermaid
graph TB
    INIT["Initialize:<br/>Model, Optimizer, Scheduler"]
    
    SETUP["Setup:<br/>DataLoader, Distributed Training,<br/>Mixed Precision (FP16)"]
    
    EPOCH_LOOP["Epoch Loop<br/>(num_train_epochs)"]
    
    BATCH_LOOP["Batch Loop<br/>(iterate dataloader)"]
    
    FORWARD["Forward Pass:<br/>model(inputs)"]
    
    BACKWARD["Backward Pass:<br/>loss.backward()"]
    
    GRAD_ACC{"Gradient<br/>Accumulation<br/>Step?"}
    
    UPDATE["Update Parameters:<br/>optimizer.step()<br/>scheduler.step()<br/>model.zero_grad()"]
    
    LOG{"Logging<br/>Step?"}
    
    SAVE{"Save<br/>Step?"}
    
    EVAL["Evaluate on Dev Set"]
    
    SAVE_CKPT["Save Checkpoint"]
    
    BEST{"Best<br/>Score?"}
    
    SAVE_BEST["Save Best Checkpoint"]
    
    PATIENCE["Increment Patience"]
    
    EARLY_STOP{"Early<br/>Stop?"}
    
    END["Return global_step, loss"]
    
    INIT --> SETUP
    SETUP --> EPOCH_LOOP
    EPOCH_LOOP --> BATCH_LOOP
    BATCH_LOOP --> FORWARD
    FORWARD --> BACKWARD
    BACKWARD --> GRAD_ACC
    GRAD_ACC -->|Yes| UPDATE
    GRAD_ACC -->|No| BATCH_LOOP
    UPDATE --> LOG
    LOG -->|Yes| EVAL
    LOG -->|No| SAVE
    EVAL --> SAVE
    SAVE -->|Yes| EVAL
    SAVE -->|No| BATCH_LOOP
    EVAL --> BEST
    BEST -->|Yes| SAVE_BEST
    BEST -->|No| PATIENCE
    SAVE_BEST --> BATCH_LOOP
    PATIENCE --> EARLY_STOP
    EARLY_STOP -->|Yes| END
    EARLY_STOP -->|No| BATCH_LOOP
    BATCH_LOOP -->|Epoch Complete| EPOCH_LOOP
    EPOCH_LOOP -->|All Epochs Done| END
```

**Figure 3: Standard Training Loop Flow**

Sources: [third_party/run_tag.py:79-243]()

### Key Components

**Optimizer Setup** [third_party/run_tag.py:94-102]():
- Uses `AdamW` optimizer with weight decay
- Excludes bias and LayerNorm parameters from weight decay
- Configurable learning rate and epsilon

**Learning Rate Scheduling** [third_party/run_tag.py:102]():
- Linear warmup and decay via `get_linear_schedule_with_warmup`
- Warmup steps configurable per task
- Total steps calculated from dataset size and gradient accumulation

**Gradient Accumulation** [third_party/run_tag.py:162-181]():
- Accumulates gradients over multiple batches before updating
- Loss scaled by `1 / gradient_accumulation_steps`
- Parameters updated every N batches where N is the accumulation factor

**Gradient Clipping** [third_party/run_tag.py:174-176]():
- Max gradient norm of 1.0 by default
- Applied after gradient accumulation step completes

Sources: [third_party/run_tag.py:79-243]()

---

## Model Inputs and Data Collation

### Input Format by Task Type

**Classification Tasks** [third_party/run_xcopa.py:302-337]():
```python
# Example: XCOPA
first_sentence = f"{context} What was the {question}?"
second_sentence = f"{choice}"

tokenized = tokenizer(
    first_sentences,
    second_sentences,
    truncation=True,
    max_length=max_seq_length,
    padding="max_length" if pad_to_max_length else False
)
```

**Sequence Tagging Tasks** [third_party/run_tag.py:145-157]():
```python
inputs = {
    "input_ids": batch[0],
    "attention_mask": batch[1],
    "labels": batch[3]
}
if model_type in ["bert", "xlnet"]:
    inputs["token_type_ids"] = batch[2]
if model_type == "xlm":
    inputs["langs"] = batch[4]  # Language IDs for XLM
```

**Question Answering Tasks**:
- Uses SQuAD format with context, question, answer spans
- Produces start and end position labels
- Handled by `third_party/run_squad.py`

Sources: [third_party/run_xcopa.py:302-337](), [third_party/run_tag.py:145-157]()

### Data Collation for Multiple Choice

XCOPA uses specialized data collation for multiple choice [third_party/run_xcopa.py:132-185]():

```mermaid
graph LR
    INPUT["Batch of Examples<br/>(batch_size, num_choices)"]
    
    FLATTEN["Flatten to<br/>(batch_size × num_choices)"]
    
    PAD["Tokenizer Padding"]
    
    UNFLATTEN["Reshape to<br/>(batch_size, num_choices, seq_len)"]
    
    LABELS["Add Labels Tensor"]
    
    OUTPUT["Final Batch"]
    
    INPUT --> FLATTEN
    FLATTEN --> PAD
    PAD --> UNFLATTEN
    UNFLATTEN --> LABELS
    LABELS --> OUTPUT
```

**Figure 4: Multiple Choice Data Collation Process**

Sources: [third_party/run_xcopa.py:132-185]()

---

## Checkpointing and Model Saving

### Checkpoint Strategies

The repository supports two checkpointing strategies:

**1. Save All Checkpoints** [third_party/run_tag.py:223-231]():
- Saves model every `save_steps` training steps
- Directory naming: `checkpoint-{global_step}`
- Used when `--save_only_best_checkpoint` is not set

**2. Save Only Best Checkpoint** [third_party/run_tag.py:195-221]():
- Evaluates on dev set at each save step
- Tracks best F1 score (or task-specific metric)
- Saves only when new best score achieved
- Directory naming: `checkpoint-best`
- Supports early stopping via patience mechanism

```mermaid
graph TB
    SAVE_STEP{"Save Step<br/>Reached?"}
    
    BEST_ONLY{"save_only_best<br/>_checkpoint?"}
    
    EVAL["Evaluate on Dev Set"]
    
    COMPARE{"Score ><br/>Best Score?"}
    
    UPDATE_BEST["Update Best Score"]
    
    SAVE_BEST["Save to<br/>checkpoint-best/"]
    
    RESET_PATIENCE["patience = 0"]
    
    INC_PATIENCE["patience += 1"]
    
    CHECK_PATIENCE{"patience ><br/>eval_patience?"}
    
    EARLY_STOP["Stop Training"]
    
    SAVE_ALL["Save to<br/>checkpoint-{step}/"]
    
    CONTINUE["Continue Training"]
    
    SAVE_STEP -->|No| CONTINUE
    SAVE_STEP -->|Yes| BEST_ONLY
    
    BEST_ONLY -->|Yes| EVAL
    BEST_ONLY -->|No| SAVE_ALL
    
    EVAL --> COMPARE
    
    COMPARE -->|Yes| UPDATE_BEST
    COMPARE -->|No| INC_PATIENCE
    
    UPDATE_BEST --> SAVE_BEST
    SAVE_BEST --> RESET_PATIENCE
    RESET_PATIENCE --> CONTINUE
    
    INC_PATIENCE --> CHECK_PATIENCE
    CHECK_PATIENCE -->|Yes| EARLY_STOP
    CHECK_PATIENCE -->|No| CONTINUE
    
    SAVE_ALL --> CONTINUE
```

**Figure 5: Checkpoint Saving Decision Tree**

Sources: [third_party/run_tag.py:194-231]()

### Saved Artifacts

Each checkpoint directory contains:
- `pytorch_model.bin` - Model weights
- `config.json` - Model configuration
- `training_args.bin` - Training hyperparameters
- Tokenizer files (`tokenizer_config.json`, `vocab.txt`, etc.)

Sources: [third_party/run_tag.py:206-209](), [third_party/run_tag.py:227-230]()

---

## Distributed Training Support

All standard fine-tuning scripts support distributed training across multiple GPUs:

### Multi-GPU Training [third_party/run_tag.py:110-118]()

```mermaid
graph TB
    N_GPU{"n_gpu > 1?"}
    
    LOCAL_RANK{"local_rank<br/>!= -1?"}
    
    DATA_PARALLEL["torch.nn.DataParallel<br/>(Multi-GPU on single node)"]
    
    DIST_PARALLEL["torch.nn.parallel<br/>.DistributedDataParallel<br/>(Multi-node)"]
    
    SINGLE["Single GPU/CPU"]
    
    N_GPU -->|Yes| DATA_PARALLEL
    N_GPU -->|No| LOCAL_RANK
    
    LOCAL_RANK -->|Yes| DIST_PARALLEL
    LOCAL_RANK -->|No| SINGLE
```

**Figure 6: Distributed Training Setup**

### Distributed Data Loading [third_party/run_tag.py:85]()

```python
train_sampler = RandomSampler(train_dataset) if args.local_rank == -1 else DistributedSampler(train_dataset)
```

- `RandomSampler` for single-node multi-GPU
- `DistributedSampler` for multi-node distributed training
- Ensures each process sees different data

### Synchronization Points

**Barrier for Model Loading** [third_party/run_tag.py:531-532](), [third_party/run_tag.py:558-559]():
- Only rank 0 loads model initially
- Other processes wait at barrier to avoid concurrent downloads

**Gradient Aggregation**:
- Automatic across GPUs via `DataParallel` or `DistributedDataParallel`
- Loss averaged across GPUs when `n_gpu > 1` [third_party/run_tag.py:159-161]()

Sources: [third_party/run_tag.py:79-118](), [third_party/run_tag.py:531-559]()

---

## Mixed Precision Training

All scripts support FP16 mixed precision training via NVIDIA Apex:

### FP16 Setup [third_party/run_tag.py:103-108]()

```python
from apex import amp
model, optimizer = amp.initialize(
    model, 
    optimizer, 
    opt_level=args.fp16_opt_level  # Default: "O1"
)
```

### FP16 Backward Pass [third_party/run_tag.py:165-169]()

```python
if args.fp16:
    with amp.scale_loss(loss, optimizer) as scaled_loss:
        scaled_loss.backward()
else:
    loss.backward()
```

### FP16 Gradient Clipping [third_party/run_tag.py:173-176]()

```python
if args.fp16:
    torch.nn.utils.clip_grad_norm_(amp.master_params(optimizer), args.max_grad_norm)
else:
    torch.nn.utils.clip_grad_norm_(model.parameters(), args.max_grad_norm)
```

Optimization levels:
- `O0`: FP32 training (no mixed precision)
- `O1`: Mixed precision (conservative, recommended)
- `O2`: "Almost FP16" mixed precision
- `O3`: Pure FP16 training

Sources: [third_party/run_tag.py:103-176]()

---

## Task-Specific Training Details

### Question Answering (SQuAD-based)

**Training Script**: [scripts/train_qa.sh:54-76]()

```bash
python third_party/run_squad.py \
  --model_type ${MODEL_TYPE} \
  --model_name_or_path ${MODEL} \
  --do_train \
  --do_eval \
  --train_file ${TRAIN_FILE} \
  --predict_file ${PREDICT_FILE} \
  --per_gpu_train_batch_size 4 \
  --learning_rate 3e-5 \
  --num_train_epochs 3.0 \
  --max_seq_length 384 \
  --doc_stride 128 \
  --save_steps -1 \
  --gradient_accumulation_steps 8 \
  --warmup_steps 500
```

**Key Parameters**:
- `doc_stride`: Sliding window overlap for long contexts (128)
- `max_seq_length`: Maximum input length (384)
- `save_steps`: -1 means save only at the end
- Training source: SQuAD v1.1 (for XQuAD/MLQA) or TyDiQA English (for TyDiQA)

**Data Selection** [scripts/train_qa.sh:44-52]():
```bash
if [ $SRC == 'squad' ]; then
  TRAIN_FILE=${DATA_DIR}/squad/train-v1.1.json
  PREDICT_FILE=${DATA_DIR}/squad/dev-v1.1.json
else
  TRAIN_FILE=${DATA_DIR}/tydiqa/tydiqa-goldp-v1.1-train/tydiqa.en.train.json
  PREDICT_FILE=${DATA_DIR}/tydiqa/tydiqa-goldp-v1.1-dev/tydiqa.goldp.en.dev.json
fi
```

Sources: [scripts/train_qa.sh:16-80]()

---

### Classification (PAWS-X, XNLI)

**Training Script**: [scripts/train_pawsx.sh:50-74]()

```bash
python third_party/run_classify.py \
  --model_type $MODEL_TYPE \
  --model_name_or_path $MODEL \
  --train_language en \
  --task_name $TASK \
  --do_train \
  --do_eval \
  --do_predict \
  --data_dir $DATA_DIR/$TASK/ \
  --per_gpu_train_batch_size $BATCH_SIZE \
  --learning_rate $LR \
  --num_train_epochs $EPOCH \
  --max_seq_length $MAXL \
  --eval_all_checkpoints \
  --save_only_best_checkpoint \
  --predict_languages $LANGS
```

**Key Features**:
- `--eval_all_checkpoints`: Evaluates all saved checkpoints
- `--save_only_best_checkpoint`: Saves only best performing checkpoint
- `--predict_languages`: Comma-separated list of target languages
- `--train_language`: Training language (always `en`)

**Prediction Across Languages**:
After training, the script automatically generates predictions for all languages specified in `--predict_languages`.

Sources: [scripts/train_pawsx.sh:1-75]()

---

### Multiple Choice (XCOPA)

XCOPA uses a unique two-stage training pipeline [scripts/train_xcopa.sh:56-116]():

**Stage 1: Pre-training on Social IQA** [scripts/train_xcopa.sh:56-75]()
```bash
TASK=siqa
python third_party/run_xcopa.py \
  --task ${TASK} \
  --model_name_or_path $MODEL \
  --output_dir $SIQA_SAVE_DIR/ \
  --do_train \
  --do_eval \
  --num_train_epochs $EPOCH
```

**Stage 2: Fine-tuning on English COPA** [scripts/train_xcopa.sh:78-100]()
```bash
TASK=xcopa
python third_party/run_xcopa.py \
  --task ${TASK} \
  --train_lang en \
  --tokenizer_name ${MODEL} \
  --model_name_or_path ${SIQA_SAVE_DIR} \  # Load from Stage 1
  --output_dir $XCOPA_SAVE_DIR/ \
  --do_train \
  --do_eval
```

**Stage 3: Prediction** [scripts/train_xcopa.sh:105-115]()
```bash
python third_party/run_xcopa.py \
  --task ${TASK} \
  --predict_langs ${langs} \
  --model_name_or_path ${XCOPA_SAVE_DIR} \  # Load from Stage 2
  --output_dir $XCOPA_SAVE_DIR/xcopa/ \
  --do_predict
```

This staged approach follows the strategy from the XCOPA paper, using Social IQA as an intermediate training task to improve commonsense reasoning.

```mermaid
graph LR
    PRETRAIN["Pre-trained<br/>Multilingual Model"]
    
    SIQA["Stage 1:<br/>SIQA Training<br/>(33K examples)"]
    
    COPA["Stage 2:<br/>English COPA<br/>(500 examples)"]
    
    PREDICT["Stage 3:<br/>Multilingual XCOPA<br/>Prediction"]
    
    PRETRAIN --> SIQA
    SIQA --> COPA
    COPA --> PREDICT
```

**Figure 7: XCOPA Three-Stage Training Pipeline**

Sources: [scripts/train_xcopa.sh:16-116](), [third_party/run_xcopa.py:1-441]()

---

### Sequence Tagging (POS, NER)

**Training Invocation**:
```bash
bash scripts/train.sh bert-base-multilingual-cased udpos
bash scripts/train.sh bert-base-multilingual-cased panx
```

**Key Features** [third_party/run_tag.py:389-698]():

1. **Label Handling**: Uses `seqeval` for NER/POS evaluation
2. **Padding**: Special `pad_token_label_id` (-100) to ignore padding in loss
3. **Language Support**: Can train on multiple languages simultaneously via `--train_langs`
4. **Token-level Predictions**: Outputs predictions for each token

**Multi-language Training** [third_party/run_tag.py:341-360]():
- Loads data from multiple language directories
- Concatenates features from all languages
- Useful for multilingual training experiments

**Evaluation Metrics** [third_party/run_tag.py:312-317]():
```python
results = {
    "loss": eval_loss,
    "precision": precision_score(out_label_list, preds_list),
    "recall": recall_score(out_label_list, preds_list),
    "f1": f1_score(out_label_list, preds_list)
}
```

Sources: [third_party/run_tag.py:1-699](), [README.md:49-61]()

---

## Evaluation During Training

All training scripts support evaluation on the development set during training:

### Evaluation Frequency [third_party/run_tag.py:183-192]()

```python
if args.local_rank in [-1, 0] and args.logging_steps > 0 and global_step % args.logging_steps == 0:
    if args.local_rank == -1 and args.evaluate_during_training:
        results, _ = evaluate(args, model, tokenizer, labels, pad_token_label_id, 
                              mode="dev", lang=args.train_langs, lang2id=lang2id)
        for key, value in results.items():
            tb_writer.add_scalar("eval_{}".format(key), value, global_step)
```

### TensorBoard Integration [third_party/run_tag.py:82-83](), [third_party/run_tag.py:190-192]()

- Logs training loss, learning rate, and evaluation metrics
- Enables visualization of training progress
- Writes to TensorBoard summary writer

### Evaluation Function [third_party/run_tag.py:246-324]()

Key steps:
1. Load evaluation dataset
2. Create DataLoader with sequential sampling
3. Forward pass without gradients
4. Compute predictions and metrics
5. Return results dictionary and predictions

Sources: [third_party/run_tag.py:82-83](), [third_party/run_tag.py:183-192](), [third_party/run_tag.py:246-324]()

---

## Command-Line Interface

### Common Arguments Across All Scripts

| Argument | Description | Default |
|----------|-------------|---------|
| `--model_type` | Model architecture (bert, xlm, xlmr) | Required |
| `--model_name_or_path` | Pre-trained model identifier | Required |
| `--data_dir` | Input data directory | Required |
| `--output_dir` | Output directory for checkpoints | Required |
| `--do_train` | Run training | False |
| `--do_eval` | Run evaluation on dev set | False |
| `--do_predict` | Run prediction on test set | False |
| `--max_seq_length` | Maximum sequence length | 128/384 |
| `--per_gpu_train_batch_size` | Batch size per GPU | 8 |
| `--learning_rate` | Learning rate | 5e-5 |
| `--num_train_epochs` | Number of training epochs | 3.0 |
| `--gradient_accumulation_steps` | Gradient accumulation steps | 1 |
| `--warmup_steps` | Linear warmup steps | 0 |
| `--logging_steps` | Log every N steps | 50 |
| `--save_steps` | Save checkpoint every N steps | 50 |
| `--save_only_best_checkpoint` | Save only best checkpoint | False |
| `--eval_patience` | Early stopping patience | -1 (disabled) |
| `--local_rank` | Local rank for distributed training | -1 (single node) |
| `--fp16` | Use mixed precision training | False |
| `--overwrite_output_dir` | Overwrite output directory | False |

### Task-Specific Arguments

**Sequence Tagging** [third_party/run_tag.py:390-483]():
- `--train_langs`: Languages for training (comma-separated)
- `--predict_langs`: Languages for prediction (comma-separated)
- `--labels`: Path to label file
- `--few_shot`: Number of few-shot examples (-1 for full training)

**Question Answering**:
- `--doc_stride`: Sliding window stride for long documents
- `--train_lang`: Training language
- `--eval_lang`: Evaluation language

**Classification**:
- `--train_language`: Training language
- `--predict_languages`: Comma-separated prediction languages
- `--train_split`: Training data split name
- `--test_split`: Test data split name
- `--eval_test_set`: Evaluate on test set

Sources: [third_party/run_tag.py:389-483](), [scripts/train_qa.sh:54-76](), [scripts/train_pawsx.sh:50-74]()

---

## Integration with Evaluation System

After training completes, predictions are generated and evaluated:

```mermaid
graph TB
    TRAIN["Training Completes"]
    
    LOAD_BEST["Load Best Checkpoint"]
    
    PREDICT["Generate Predictions<br/>on Test Sets"]
    
    SAVE_PRED["Save Predictions<br/>to Output Files"]
    
    FORMAT["Format: test-{lang}.tsv<br/>or test-{lang}.json"]
    
    EVAL["evaluate.py:<br/>Compute Task Metrics"]
    
    BENCH["evaluate.py:<br/>Aggregate to XTREME Score"]
    
    TRAIN --> LOAD_BEST
    LOAD_BEST --> PREDICT
    PREDICT --> SAVE_PRED
    SAVE_PRED --> FORMAT
    FORMAT --> EVAL
    EVAL --> BENCH
```

**Figure 8: Post-Training Evaluation Flow**

**Prediction Output Files**:
- Classification/Tagging: TSV format with one prediction per line
- QA: JSON format matching SQuAD format
- File naming: `test-{lang}.{tsv|json}` where `{lang}` is the 2-character language code

**Integration Points**:
1. Training scripts save predictions in expected format
2. Shell scripts call prediction functions automatically
3. Predictions stored in task-specific subdirectories
4. `evaluate.py` reads predictions and computes metrics (see [Benchmark Evaluation](#5.2))

Sources: [README.md:99-108](), [scripts/train_qa.sh:78-79]()

---

## Summary of Training Patterns

| Pattern | Classification | Tagging | QA | XCOPA |
|---------|---------------|---------|-----|-------|
| **Optimizer** | AdamW | AdamW | AdamW | AdamW |
| **Scheduler** | Linear warmup+decay | Linear warmup+decay | Linear warmup+decay | Linear warmup+decay |
| **Gradient Accumulation** | Yes | Yes | Yes | Yes |
| **Distributed Training** | Yes | Yes | Yes | Yes |
| **Mixed Precision (FP16)** | Yes | Yes | Yes | Yes |
| **Checkpointing** | Best only option | Best only option | End only | Best only option |
| **Early Stopping** | Optional | Optional | No | No |
| **Evaluation During Training** | Yes | Yes | Yes | Yes |
| **Multi-language Prediction** | Yes | Yes | Yes | Yes |
| **Special Features** | - | Language IDs for XLM | Doc stride | Two-stage training |

All standard fine-tuning follows the zero-shot cross-lingual paradigm: train on English, evaluate on multiple target languages without language-specific tuning.

Sources: [third_party/run_tag.py:79-243](), [scripts/train_qa.sh:1-80](), [scripts/train_pawsx.sh:1-75](), [scripts/train_xcopa.sh:1-116]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluate.py](evaluate.py)
- [third_party/evaluate_retrieval.py](third_party/evaluate_retrieval.py)

</details>



This document describes the evaluation infrastructure for the XTREME benchmark. The system uses a dual-architecture approach: specialized retrieval evaluation for embedding-based tasks, and a unified benchmark evaluator that aggregates results from all nine tasks into overall XTREME or XTREME-R scores.

For detailed documentation of individual evaluation scripts, see [Retrieval Evaluation](#5.1) and [Benchmark Evaluation](#5.2). For information about specific task implementations, see [Tasks and Task Types](#3).

## Overview of Dual Evaluation Architecture

The XTREME evaluation system separates concerns between task-specific evaluation and benchmark-level aggregation. Retrieval tasks (BUCC2018, Tatoeba, LAReQA, Mewsli-X) require specialized handling through `evaluate_retrieval.py`, which performs embedding extraction, similarity search, and task-specific metric calculation. All other tasks generate predictions that are directly evaluated by `evaluate.py`.

```mermaid
graph TB
    subgraph "Retrieval Tasks"
        BUCC["BUCC2018<br/>Bitext Mining"]
        TATOEBA["Tatoeba<br/>Sentence Retrieval"]
        LAREQA["LAReQA<br/>QA Retrieval"]
        MEWSLIX["Mewsli-X<br/>Entity Linking"]
    end
    
    subgraph "Standard Tasks"
        XNLI["XNLI"]
        PAWSX["PAWS-X"]
        XCOPA["XCOPA"]
        UDPOS["UD-POS"]
        PANX["PAN-X"]
        XQUAD["XQuAD"]
        MLQA["MLQA"]
        TYDIQA["TyDiQA"]
    end
    
    subgraph "evaluate_retrieval.py"
        EXTRACT["extract_embeddings()<br/>extract_encodings()"]
        MINE["mine_bitext()<br/>similarity_search()"]
        RET_METRICS["bucc_eval()<br/>mean_avg_prec_at_k()<br/>mewslix.evaluate()"]
    end
    
    subgraph "evaluate.py"
        READERS["READER_FUNCTION<br/>read_label()<br/>read_tag()<br/>read_squad()"]
        METRICS["METRIC_FUNCTION<br/>accuracy()<br/>f1()<br/>squad_em_f1()"]
        AGGREGATE["evaluate()<br/>Task averaging<br/>Group averaging"]
    end
    
    BUCC --> EXTRACT
    TATOEBA --> EXTRACT
    LAREQA --> EXTRACT
    MEWSLIX --> EXTRACT
    
    EXTRACT --> MINE
    MINE --> RET_METRICS
    
    RET_METRICS --> PRED_FILES["Prediction Files<br/>.tsv, .json"]
    
    XNLI --> PRED_FILES
    PAWSX --> PRED_FILES
    XCOPA --> PRED_FILES
    UDPOS --> PRED_FILES
    PANX --> PRED_FILES
    XQUAD --> PRED_FILES
    MLQA --> PRED_FILES
    TYDIQA --> PRED_FILES
    
    PRED_FILES --> READERS
    READERS --> METRICS
    METRICS --> AGGREGATE
    
    AGGREGATE --> FINAL["XTREME/XTREME-R<br/>Overall Score"]
    
    style EXTRACT fill:#f9f9f9
    style AGGREGATE fill:#f9f9f9
```

**Sources:** [third_party/evaluate_retrieval.py:1-814](), [evaluate.py:1-366]()

## Evaluation Entry Points

The evaluation system provides two main entry points depending on task type:

| Script | Tasks Handled | Primary Purpose | Key Functions |
|--------|--------------|----------------|---------------|
| `third_party/evaluate_retrieval.py` | BUCC2018, Tatoeba, LAReQA, Mewsli-X | Extract embeddings, perform retrieval, compute retrieval metrics | `extract_embeddings()`, `extract_encodings()`, `mine_bitext()`, `similarity_search()` |
| `evaluate.py` | All 9 tasks | Read predictions, compute metrics, aggregate into benchmark scores | `evaluate_one_task()`, `evaluate()` |

**Sources:** [third_party/evaluate_retrieval.py:16-814](), [evaluate.py:15-366]()

## Task-to-Evaluation Mapping

The evaluation system routes tasks to appropriate evaluation paths based on task characteristics:

```mermaid
graph LR
    subgraph "Task Types"
        RETRIEVAL["Retrieval Tasks<br/>BUCC2018, Tatoeba<br/>LAReQA, Mewsli-X"]
        CLASSIFICATION["Classification<br/>XNLI, PAWS-X, XCOPA"]
        TAGGING["Tagging<br/>UD-POS, PAN-X"]
        QA["Question Answering<br/>XQuAD, MLQA, TyDiQA"]
    end
    
    subgraph "Evaluation Functions"
        BUCC_EVAL["bucc_f1()<br/>F1, Precision, Recall"]
        ACC_EVAL["accuracy()<br/>Simple accuracy"]
        F1_EVAL["f1()<br/>Sequence F1"]
        QA_EVAL["squad_em_f1()<br/>mlqa_em_f1()<br/>EM + F1"]
        MEWSLIX_EVAL["mewslix_map20()<br/>MRR@20"]
    end
    
    RETRIEVAL -->|BUCC2018| BUCC_EVAL
    RETRIEVAL -->|Tatoeba| ACC_EVAL
    RETRIEVAL -->|LAReQA| QA_EVAL
    RETRIEVAL -->|Mewsli-X| MEWSLIX_EVAL
    
    CLASSIFICATION --> ACC_EVAL
    TAGGING --> F1_EVAL
    QA --> QA_EVAL
    
    BUCC_EVAL --> SCORES["Per-language Scores"]
    ACC_EVAL --> SCORES
    F1_EVAL --> SCORES
    QA_EVAL --> SCORES
    MEWSLIX_EVAL --> SCORES
    
    SCORES --> AVG["Average over Languages<br/>avg_metric"]
```

**Sources:** [evaluate.py:200-212](), [evaluate.py:215-236]()

## Prediction File Format Requirements

The evaluation system expects different file formats depending on task type:

### Format by Task Type

| Task Type | File Extension | Reader Function | Expected Format |
|-----------|---------------|-----------------|-----------------|
| Classification (XNLI, PAWS-X) | `.tsv` | `read_label()` | One label per line |
| Tagging (UD-POS, PAN-X) | `.tsv` | `read_tag()` | CoNLL format with blank line separators |
| QA (XQuAD, MLQA, TyDiQA) | `.json` | `read_squad()` | SQuAD JSON format with predictions |
| BUCC2018 | `.tsv` | `read_label()` | Tab-separated sentence pairs |
| Tatoeba | `.tsv` | `read_label()` | Prediction indices |
| XCOPA | `.jsonl` | `read_xcopa()` | JSON lines with label field |
| Mewsli-X | `.json` | `read_squad()` | JSON with example_id to entity_id mappings |

**Sources:** [evaluate.py:31-71](), [evaluate.py:185-197](), [evaluate.py:239-246]()

### File Naming Convention

Prediction files must follow this naming pattern:
```
{prediction_folder}/{task_name}/test-{language}.{extension}
```

For example:
- `predictions/xnli/test-en.tsv`
- `predictions/xquad/test-es.json`
- `predictions/mewslix/test-ar.json`

**Sources:** [evaluate.py:275-277]()

## Metrics Computation System

The evaluation system applies different metrics based on task characteristics:

```mermaid
graph TB
    subgraph "Metric Functions"
        ACCURACY["accuracy()<br/>correct / total * 100"]
        F1_FUNC["f1()<br/>seqeval.f1_score()"]
        BUCC_F1["bucc_f1()<br/>Set intersection F1"]
        SQUAD_EM["squad_em_f1()<br/>EM + token F1"]
        MLQA_EM["mlqa_em_f1()<br/>Language-aware EM + F1"]
        MEWSLIX_MRR["mewslix_map20()<br/>MRR at K=20"]
    end
    
    subgraph "METRIC_FUNCTION Dict"
        MAPPING["Task → Metric Mapping<br/>pawsx: accuracy<br/>xnli: accuracy<br/>panx: f1<br/>udpos: f1<br/>bucc2018: bucc_f1<br/>tatoeba: accuracy<br/>xquad: squad_em_f1<br/>mlqa: mlqa_em_f1<br/>tydiqa: squad_em_f1<br/>xcopa: accuracy<br/>mewslix: mewslix_map20"]
    end
    
    MAPPING -.-> ACCURACY
    MAPPING -.-> F1_FUNC
    MAPPING -.-> BUCC_F1
    MAPPING -.-> SQUAD_EM
    MAPPING -.-> MLQA_EM
    MAPPING -.-> MEWSLIX_MRR
    
    ACCURACY --> RESULTS["Per-language Results<br/>{'accuracy': score}"]
    F1_FUNC --> RESULTS2["{'f1': score,<br/>'precision': p,<br/>'recall': r}"]
    SQUAD_EM --> RESULTS3["{'exact_match': em,<br/>'f1': f1}"]
    MEWSLIX_MRR --> RESULTS4["{'map@20': mrr}"]
```

**Sources:** [evaluate.py:74-116](), [evaluate.py:200-212]()

### Metric Details by Task

#### Classification Tasks (accuracy)
- **Function:** `accuracy()` at [evaluate.py:81-84]()
- **Computation:** `correct / total * 100`
- **Returns:** `{'accuracy': score}`
- **Used by:** XNLI, PAWS-X, XCOPA, Tatoeba

#### Tagging Tasks (F1)
- **Function:** `f1()` at [evaluate.py:74-78]()
- **Library:** `seqeval.metrics.f1_score`
- **Returns:** `{'f1': score, 'precision': p, 'recall': r}`
- **Used by:** UD-POS, PAN-X

#### QA Tasks (EM + F1)
- **Functions:** `squad_em_f1()` at [evaluate.py:101-102](), `mlqa_em_f1()` at [evaluate.py:105-109]()
- **Returns:** `{'exact_match': em, 'f1': f1}`
- **Used by:** XQuAD, MLQA, TyDiQA

#### BUCC2018 (Set-based F1)
- **Function:** `bucc_f1()` at [evaluate.py:87-98]()
- **Computation:** Set intersection between predicted and gold sentence pairs
- **Returns:** `{'f1': score, 'precision': p, 'recall': r}`

#### Mewsli-X (MRR@20)
- **Function:** `mewslix_map20()` at [evaluate.py:112-115]()
- **Delegates to:** `utils_mewslix.evaluate()`
- **Returns:** `{'map@20': mrr * 100}`

**Sources:** [evaluate.py:74-116](), [evaluate.py:200-212]()

## Benchmark Score Aggregation

The system aggregates task-level scores into group scores and overall XTREME/XTREME-R scores:

```mermaid
graph TB
    subgraph "Per-Task Scores"
        XNLI_SCORE["XNLI<br/>avg_accuracy: 75.2"]
        PAWSX_SCORE["PAWS-X<br/>avg_accuracy: 82.1"]
        UDPOS_SCORE["UD-POS<br/>avg_f1: 68.9"]
        PANX_SCORE["PAN-X<br/>avg_f1: 72.3"]
        XQUAD_SCORE["XQuAD<br/>avg_metric: 71.5<br/>(EM+F1)/2"]
        MLQA_SCORE["MLQA<br/>avg_metric: 65.8"]
        TYDIQA_SCORE["TyDiQA<br/>avg_metric: 58.4"]
        BUCC_SCORE["BUCC2018<br/>avg_f1: 84.7"]
        TATOEBA_SCORE["Tatoeba<br/>avg_accuracy: 79.3"]
    end
    
    subgraph "Task Groups"
        CLASS_GROUP["classification<br/>(XNLI + PAWS-X) / 2<br/>= 78.65"]
        TAG_GROUP["tagging<br/>(UD-POS + PAN-X) / 2<br/>= 70.6"]
        QA_GROUP["qa<br/>(XQuAD + MLQA + TyDiQA) / 3<br/>= 65.23"]
        RET_GROUP["retrieval<br/>(BUCC + Tatoeba) / 2<br/>= 82.0"]
    end
    
    subgraph "Overall Score"
        OVERALL["all_task<br/>Sum of 4 groups / 4<br/>= 74.12"]
    end
    
    XNLI_SCORE --> CLASS_GROUP
    PAWSX_SCORE --> CLASS_GROUP
    UDPOS_SCORE --> TAG_GROUP
    PANX_SCORE --> TAG_GROUP
    XQUAD_SCORE --> QA_GROUP
    MLQA_SCORE --> QA_GROUP
    TYDIQA_SCORE --> QA_GROUP
    BUCC_SCORE --> RET_GROUP
    TATOEBA_SCORE --> RET_GROUP
    
    CLASS_GROUP --> OVERALL
    TAG_GROUP --> OVERALL
    QA_GROUP --> OVERALL
    RET_GROUP --> OVERALL
```

**Sources:** [evaluate.py:286-321]()

### Aggregation Logic

The `evaluate()` function implements a three-level aggregation strategy:

1. **Per-language scores:** Computed by task-specific metric functions
2. **Per-task averages:** Average metric across all languages for that task
3. **Group averages:** Average of all tasks within a group (classification, tagging, qa, retrieval)
4. **Overall score:** Average of all group scores (if all tasks available)

**Implementation details:**

```python
# Step 1: Average over languages (per task)
avg_score = {}
for m in score:
    avg_score[f'avg_{m}'] = sum(score[m].values()) / len(score[m])

# Step 2: Determine avg_metric for each task
if task in group2task['qa']:
    score['avg_metric'] = (score['avg_exact_match'] + score['avg_f1']) / 2
elif 'avg_f1' in score:
    score['avg_metric'] = score['avg_f1']
elif 'avg_accuracy' in score:
    score['avg_metric'] = score['avg_accuracy']
elif 'avg_map@20' in score:
    score['avg_metric'] = score['avg_map@20']

# Step 3: Group averaging
for group, group_tasks in group2task.items():
    if not set(group_tasks) - available_tasks:
        overall_scores[group] = sum(detailed_scores[task]['avg_metric']
                                    for task in group_tasks) / len(group_tasks)

# Step 4: Overall score (if all tasks present)
if all_tasks == available_tasks:
    overall_scores['all_task'] = sum(detailed_scores[task]['avg_metric']
                                     for task in all_tasks) / len(all_tasks)
```

**Sources:** [evaluate.py:286-321]()

## XTREME vs XTREME-R Differences

The evaluation system supports two benchmark versions with different task compositions:

| Aspect | XTREME | XTREME-R |
|--------|--------|----------|
| **Classification Tasks** | XNLI, PAWS-X | XNLI, XCOPA |
| **Tagging Tasks** | UD-POS, PAN-X | UD-POS, PAN-X (more languages) |
| **QA Tasks** | XQuAD, MLQA, TyDiQA | XQuAD, MLQA, TyDiQA (more languages) |
| **Retrieval Tasks** | BUCC2018, Tatoeba | Tatoeba, Mewsli-X, (LAReQA) |
| **Total Tasks** | 9 | 9 (different composition) |
| **Task Groups** | classification, tagging, qa, retrieval | classification, tagging, qa, retrieval, multi_choice |

**Key differences:**
- XTREME-R removes PAWS-X and BUCC2018
- XTREME-R adds XCOPA, LAReQA, and Mewsli-X
- XTREME-R includes additional languages for several tasks

The version is selected via the `--xtreme_version` flag when running `evaluate.py`:

```bash
python evaluate.py \
  --prediction_folder predictions/ \
  --label_folder data/ \
  --xtreme_version xtreme-r \
  --output_file results.json
```

**Sources:** [evaluate.py:118-183](), [evaluate.py:248-266]()

## Retrieval Evaluation Workflow

For retrieval tasks, the evaluation process involves multiple stages before final metrics:

```mermaid
graph TB
    subgraph "Input Files"
        TEXT["Text Files<br/>.txt format"]
        MODEL["Trained Model<br/>bert-retrieval<br/>xlmr-retrieval"]
    end
    
    subgraph "Embedding Extraction"
        TOKENIZE["tokenize_text()<br/>Create .tok files"]
        EXTRACT["extract_embeddings()<br/>or extract_encodings()<br/>Create .emb files"]
        LOAD["load_embeddings()<br/>Load .npy arrays"]
    end
    
    subgraph "Task-Specific Retrieval"
        BUCC_MINE["mine_bitext()<br/>KNN search<br/>Candidate scoring"]
        TATOEBA_SEARCH["similarity_search()<br/>Direct comparison"]
        LAREQA_ENCODE["Question encoding<br/>Candidate encoding<br/>mean_avg_prec_at_k()"]
        MEWSLIX_FAISS["FAISS index<br/>candidate_index.search()<br/>mewslix.evaluate()"]
    end
    
    subgraph "Metric Computation"
        BUCC_METRIC["bucc_eval()<br/>Threshold optimization<br/>F1 score"]
        TATOEBA_METRIC["Accuracy<br/>Correct matches"]
        LAREQA_METRIC["mAP@20<br/>Per question"]
        MEWSLIX_METRIC["MRR@K<br/>Per mention"]
    end
    
    TEXT --> TOKENIZE
    TOKENIZE --> EXTRACT
    MODEL --> EXTRACT
    EXTRACT --> LOAD
    
    LOAD -->|BUCC| BUCC_MINE
    LOAD -->|Tatoeba| TATOEBA_SEARCH
    LOAD -->|LAReQA| LAREQA_ENCODE
    LOAD -->|Mewsli-X| MEWSLIX_FAISS
    
    BUCC_MINE --> BUCC_METRIC
    TATOEBA_SEARCH --> TATOEBA_METRIC
    LAREQA_ENCODE --> LAREQA_METRIC
    MEWSLIX_FAISS --> MEWSLIX_METRIC
    
    BUCC_METRIC --> PRED["Prediction Files<br/>For evaluate.py"]
    TATOEBA_METRIC --> PRED
    LAREQA_METRIC --> PRED
    MEWSLIX_METRIC --> PRED
```

**Sources:** [third_party/evaluate_retrieval.py:65-277](), [third_party/evaluate_retrieval.py:476-813]()

### Embedding Extraction

Two functions handle embedding extraction:

- **`extract_embeddings()`** at [third_party/evaluate_retrieval.py:167-224](): Extracts embeddings from multiple layers for standard transformer models (bert, xlm, xlmr)
- **`extract_encodings()`** at [third_party/evaluate_retrieval.py:227-276](): Extracts final encodings from retrieval-specific models (bert-retrieval, xlmr-retrieval)

Both functions:
1. Tokenize text via `tokenize_text()` at [third_party/evaluate_retrieval.py:124-146]()
2. Batch sentences via `prepare_batch()` at [third_party/evaluate_retrieval.py:71-122]()
3. Run model inference
4. Pool embeddings (mean or CLS pooling)
5. Save to `.npy` files

**Sources:** [third_party/evaluate_retrieval.py:124-276]()

### Model Type Support

The evaluation script checks model type compatibility for LAReQA and Mewsli-X:

```python
def _check_model_type_support(task_name, model_type):
    if task_name in ('mewslix', 'lareqa'):
        if model_type not in ('bert-retrieval', 'xlmr-retrieval'):
            raise NotImplementedError(
                f"model_type {model_type} not implemented for {task_name} task. "
                "Implemented: 'bert-retrieval' and 'xlmr-retrieval'.")
```

Standard transformer models (bert, xlm, xlmr) are used for BUCC2018 and Tatoeba, while specialized retrieval models are required for LAReQA and Mewsli-X.

**Sources:** [third_party/evaluate_retrieval.py:310-316](), [third_party/evaluate_retrieval.py:509](), [third_party/evaluate_retrieval.py:612]()

## Command Line Usage

### Retrieval Evaluation

```bash
python third_party/evaluate_retrieval.py \
  --task_name lareqa \
  --data_dir download/lareqa \
  --output_dir outputs/lareqa \
  --model_type bert-retrieval \
  --model_name_or_path bert-base-multilingual-cased \
  --init_checkpoint checkpoints/lareqa/model.pt \
  --batch_size 32 \
  --embed_size 768 \
  --max_seq_length 256 \
  --max_query_length 64 \
  --max_answer_length 92
```

### Benchmark Evaluation

```bash
python evaluate.py \
  --prediction_folder outputs/predictions \
  --label_folder download \
  --xtreme_version xtreme-r \
  --output_file results.json \
  --verbose
```

**Sources:** [third_party/evaluate_retrieval.py:319-454](), [evaluate.py:324-346]()

## Output Format

### Detailed Scores Structure

The `evaluate()` function returns two dictionaries:

**`detailed_scores`**: Per-task breakdown with language-level detail
```json
{
  "xnli": {
    "accuracy": {
      "en": 84.5,
      "es": 78.3,
      "de": 76.1
    },
    "avg_accuracy": 79.63,
    "avg_metric": 79.63
  },
  "xquad": {
    "exact_match": {"en": 78.2, "es": 65.4},
    "f1": {"en": 85.7, "es": 74.1},
    "avg_exact_match": 71.8,
    "avg_f1": 79.9,
    "avg_metric": 75.85
  }
}
```

**`overall_scores`**: Group and overall averages
```json
{
  "classification": 78.65,
  "tagging": 70.6,
  "qa": 65.23,
  "retrieval": 82.0,
  "all_task": 74.12
}
```

**Sources:** [evaluate.py:268-321]()

### Result File Output

When using the command line, results are saved to JSON and printed to stdout:

```
====== xnli ======
------ accuracy ------
ar, bg, de, el, en, es, fr, hi, ru, sw, th, tr, ur, vi, zh
73.21, 76.54, 74.32, 75.11, 84.52, 78.31, 76.89, 70.45, 75.67, 68.92, 71.34, 72.56, 67.89, 75.43, 74.21
accuracy: 74.36
metric: 74.36
```

**Sources:** [evaluate.py:347-366]()

---

# Page: Retrieval Evaluation (evaluate_retrieval.py)

# Retrieval Evaluation (evaluate_retrieval.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_eval_lareqa.sh](scripts/run_eval_lareqa.sh)
- [third_party/evaluate_retrieval.py](third_party/evaluate_retrieval.py)

</details>



## Purpose and Scope

This page documents `evaluate_retrieval.py`, the unified evaluation script for all retrieval tasks in the XTREME benchmark. This script extracts embeddings or encodings from pre-trained or fine-tuned models and evaluates them on four retrieval tasks: BUCC2018, Tatoeba, LAReQA, and Mewsli-X. Each task has a distinct evaluation pipeline with task-specific metrics.

For information about training retrieval models, see [Retrieval Model Training](#4.2). For the overall benchmark evaluation that aggregates results across all tasks, see [Benchmark Evaluation (evaluate.py)](#5.2). For detailed information about individual retrieval tasks, see [Retrieval Tasks](#3.1).

**Sources:** [third_party/evaluate_retrieval.py:1-814]()

## Overview

The `evaluate_retrieval.py` script serves as a single entry point for evaluating four different retrieval tasks, each with distinct data formats, evaluation metrics, and workflows. The script is organized around a task selection system that routes execution to task-specific pipelines.

```mermaid
graph TB
    CLI["Command Line<br/>Arguments"]
    MAIN["main()<br/>function"]
    
    CLI --> MAIN
    
    MAIN -->|task_name='bucc2018'| BUCC["BUCC2018 Pipeline<br/>Bitext Mining"]
    MAIN -->|task_name='lareqa'| LAR["LAReQA Pipeline<br/>Retrieval QA"]
    MAIN -->|task_name='mewslix'| MEW["Mewsli-X Pipeline<br/>Entity Linking"]
    MAIN -->|task_name='tatoeba'| TAT["Tatoeba Pipeline<br/>Sentence Retrieval"]
    
    subgraph "Shared Components"
        LOAD["load_model()"]
        TOKENIZE["tokenize_text()"]
        EXTRACT_EMB["extract_embeddings()"]
        EXTRACT_ENC["extract_encodings()"]
        PREP["prepare_batch()"]
    end
    
    BUCC --> EXTRACT_EMB
    TAT --> EXTRACT_EMB
    LAR --> EXTRACT_ENC
    MEW --> EXTRACT_ENC
    
    EXTRACT_EMB --> LOAD
    EXTRACT_EMB --> TOKENIZE
    EXTRACT_EMB --> PREP
    EXTRACT_ENC --> LOAD
    EXTRACT_ENC --> TOKENIZE
    EXTRACT_ENC --> PREP
    
    BUCC --> BUCC_OUT["mine_bitext()<br/>bucc_eval()<br/>F1 Score"]
    LAR --> LAR_OUT["mean_avg_prec_at_k()<br/>mAP@20"]
    MEW --> MEW_OUT["FAISS search<br/>evaluate_all()<br/>MRR@K"]
    TAT --> TAT_OUT["similarity_search()<br/>Accuracy"]
```

**Sources:** [third_party/evaluate_retrieval.py:319-814]()

## Supported Model Types

The script supports five model type configurations through the `MODEL_CLASSES` dictionary. Two of these are specialized retrieval models that output encodings directly.

| Model Type | Config Class | Model Class | Tokenizer Class | Use Case |
|------------|--------------|-------------|-----------------|----------|
| `bert` | `BertConfig` | `BertModel` | `BertTokenizer` | Multi-layer embedding extraction |
| `xlm` | `XLMConfig` | `XLMModel` | `XLMTokenizer` | Multi-layer embedding extraction |
| `xlmr` | `XLMRobertaConfig` | `XLMRobertaModel` | `XLMRobertaTokenizer` | Multi-layer embedding extraction |
| `bert-retrieval` | `BertConfig` | `BertForRetrieval` | `BertTokenizer` | Direct encoding output (LAReQA, Mewsli-X) |
| `xlmr-retrieval` | `XLMRobertaConfig` | `XLMRobertaForRetrieval` | `XLMRobertaTokenizer` | Direct encoding output (LAReQA, Mewsli-X) |

The retrieval-specific models (`bert-retrieval`, `xlmr-retrieval`) are required for LAReQA and Mewsli-X tasks, enforced by the `_check_model_type_support()` function.

**Sources:** [third_party/evaluate_retrieval.py:55-62](), [third_party/evaluate_retrieval.py:310-316]()

## Core Functions

### Model Loading and Configuration

The `load_model()` function instantiates models, tokenizers, and configurations based on the specified model type. It handles language-specific settings for XLM models.

```mermaid
graph LR
    ARGS["args<br/>(model_type, model_name_or_path,<br/>init_checkpoint, do_lower_case)"]
    LANG["lang<br/>(language code)"]
    
    ARGS --> LOAD["load_model()"]
    LANG --> LOAD
    
    LOAD --> CONFIG["config<br/>(BertConfig/XLMConfig/XLMRobertaConfig)"]
    LOAD --> MODEL["model<br/>(loaded on GPU, eval mode)"]
    LOAD --> TOK["tokenizer<br/>(with do_lower_case setting)"]
    LOAD --> LANGID["langid<br/>(for XLM only)"]
    
    LOAD -->|"from MODEL_CLASSES"| CLASSES["config_class<br/>model_class<br/>tokenizer_class"]
```

Key behaviors:
- Loads from `args.init_checkpoint` if specified, otherwise from `args.model_name_or_path`
- Sets `output_hidden_states` flag if requested (for multi-layer extraction)
- Maps language codes to language IDs for XLM models
- Moves model to specified device and sets to eval mode

**Sources:** [third_party/evaluate_retrieval.py:149-164]()

### Text Tokenization

The `tokenize_text()` function tokenizes raw text files and caches the results. It handles language-specific tokenization for XLM models.

```mermaid
graph TB
    TEXT_FILE["text_file<br/>(raw sentences)"]
    TOK_FILE["tok_file<br/>(cached tokens)"]
    
    TEXT_FILE --> CHECK{"tok_file<br/>exists?"}
    CHECK -->|"Yes"| LOAD["Load from<br/>tok_file"]
    CHECK -->|"No"| TOKENIZE["tokenizer.tokenize()<br/>(per sentence)"]
    
    TOKENIZE --> XLM_CHECK{"tokenizer is<br/>XLMTokenizer?"}
    XLM_CHECK -->|"Yes"| XLM_TOK["tokenize(sent, lang=lang)"]
    XLM_CHECK -->|"No"| STD_TOK["tokenize(sent)"]
    
    XLM_TOK --> SAVE["Save to tok_file"]
    STD_TOK --> SAVE
    SAVE --> RETURN["Return<br/>tok_sentences"]
    LOAD --> RETURN
```

**Sources:** [third_party/evaluate_retrieval.py:124-146]()

### Batch Preparation

The `prepare_batch()` function converts tokenized sentences into model input tensors, handling model-specific token requirements.

Key processing steps:
1. Add special tokens: `[CLS] + sentence + [SEP]`
2. Truncate to `max_length` if necessary
3. Pad sequences to uniform length
4. Create attention masks
5. Create pooling masks (optional special token skipping)
6. Generate model-specific inputs:
   - **XLM**: `input_ids`, `attention_mask`, `langs` (language IDs)
   - **BERT/XLM-R**: `input_ids`, `attention_mask`, `token_type_ids`
   - **Retrieval models**: Prefixed with `q_` for query inputs

**Sources:** [third_party/evaluate_retrieval.py:71-122]()

### Embedding Extraction (Multi-layer)

The `extract_embeddings()` function extracts embeddings from multiple layers of the model. This is used for BUCC2018 and Tatoeba tasks.

```mermaid
graph TB
    INPUT["text_file, tok_file,<br/>embed_file, lang"]
    
    INPUT --> CHECK{"All embed files<br/>exist?"}
    CHECK -->|"Yes"| LOAD_EXIST["load_embeddings()<br/>for each layer"]
    CHECK -->|"No"| EXTRACT["Extract embeddings"]
    
    EXTRACT --> LOAD_MODEL["load_model()<br/>(output_hidden_states=True)"]
    LOAD_MODEL --> TOKENIZE["tokenize_text()"]
    TOKENIZE --> BATCH_LOOP["For each batch"]
    
    BATCH_LOOP --> PREP["prepare_batch()"]
    PREP --> FORWARD["model(**batch)<br/>(no_grad)"]
    FORWARD --> OUTPUTS["last_layer_outputs<br/>first_token_outputs<br/>all_layer_outputs"]
    
    OUTPUTS --> POOL{"pool_type?"}
    POOL -->|"'cls'"| CLS_POOL["cls_pool_embedding()<br/>(first token)"]
    POOL -->|"'mean'"| MEAN_POOL["mean_pool_embedding()<br/>(average with mask)"]
    
    CLS_POOL --> SAVE["Save num_layers files:<br/>embed_file_0.npy<br/>embed_file_1.npy<br/>..."]
    MEAN_POOL --> SAVE
    
    SAVE --> RETURN["Return list of<br/>embeddings arrays"]
    LOAD_EXIST --> RETURN
```

The function extracts the last `args.num_layers` layers from the model and applies either CLS pooling or mean pooling.

**Sources:** [third_party/evaluate_retrieval.py:167-224]()

### Encoding Extraction (Single representation)

The `extract_encodings()` function extracts final encodings from retrieval models. This is used for LAReQA and Mewsli-X tasks.

Key differences from `extract_embeddings()`:
- Only works with `bert-retrieval` and `xlmr-retrieval` model types
- Sets `output_hidden_states=False` (not needed)
- Returns a single embedding matrix instead of multiple layers
- Passes `inference=True` flag to the model
- Saves to single `.npy` file instead of per-layer files

**Sources:** [third_party/evaluate_retrieval.py:227-276]()

### Pooling Strategies

Two pooling strategies are implemented:

**Mean Pooling** (`mean_pool_embedding()`):
- Averages token embeddings weighted by attention mask
- Formula: `sum(embeds * mask) / sum(mask)`
- Excludes padding tokens from average

**CLS Pooling** (`cls_pool_embedding()`):
- Extracts the first token embedding `embeds[:, 0, :]`
- Uses the `[CLS]` token representation

**Sources:** [third_party/evaluate_retrieval.py:279-299]()

## Task-Specific Evaluation Pipelines

### BUCC2018 Pipeline

BUCC2018 evaluates bitext mining: identifying parallel sentence pairs from two monolingual corpora.

```mermaid
graph TB
    START["args.task_name == 'bucc2018'"]
    
    START --> LOOP["For split in ['dev', 'test']"]
    
    LOOP --> EXTRACT_PHASE{"args.extract_embeds?"}
    EXTRACT_PHASE -->|"Yes"| EXTRACT_SRC["extract_embeddings()<br/>for source language"]
    EXTRACT_PHASE -->|"Yes"| EXTRACT_TGT["extract_embeddings()<br/>for target language"]
    
    EXTRACT_SRC --> MINE_PHASE
    EXTRACT_TGT --> MINE_PHASE
    EXTRACT_PHASE -->|"No"| MINE_PHASE
    
    MINE_PHASE{"args.mine_bitext?"}
    MINE_PHASE -->|"Yes"| LAYER_LOOP["For each layer<br/>(or specific_layer)"]
    
    LAYER_LOOP --> LOAD_EMB["load_embeddings()<br/>src_emb_{idx}.npy<br/>tgt_emb_{idx}.npy"]
    LOAD_EMB --> MINE["mine_bitext()<br/>(from utils_retrieve)"]
    MINE --> OUTPUT["candidates_{idx}.tsv<br/>(candidate pairs with scores)"]
    
    OUTPUT --> GOLD_CHECK{"gold_file<br/>exists?"}
    GOLD_CHECK -->|"Yes (dev set)"| EVAL["bucc_eval()<br/>(from utils_retrieve)"]
    EVAL --> METRICS["Precision, Recall, F1<br/>best-threshold"]
    
    METRICS --> NEXT_LAYER["Next layer"]
    GOLD_CHECK -->|"No (test set)"| NEXT_LAYER
    NEXT_LAYER --> LAYER_LOOP
```

**Key steps:**
1. Extract multi-layer embeddings for both source and target files
2. For each layer, mine bitext candidates using KNN search
3. Evaluate against gold alignments (if available) with threshold optimization
4. Report F1 score for the best threshold

**File outputs:**
- `{prefix}.{lang}.emb_{idx}.npy`: Embeddings for each layer
- `candidates_{idx}.tsv`: Mined candidate pairs with similarity scores
- `test-{lang}.tsv`: Final predictions for test set

**Sources:** [third_party/evaluate_retrieval.py:476-507]()

### LAReQA Pipeline

LAReQA evaluates cross-lingual question-answer retrieval using the XQuAD dataset format.

```mermaid
graph TB
    START["args.task_name == 'lareqa'"]
    
    START --> CHECK["_check_model_type_support()<br/>(requires retrieval model)"]
    CHECK --> LOAD_DATA["Load squad_per_lang<br/>from data_dir/lareqa/xquad-r/"]
    
    LOAD_DATA --> BUILD["utils_lareqa.load_data()<br/>→ question_set, candidate_set"]
    
    BUILD --> Q_LOOP["For each language<br/>in question_set.by_lang"]
    
    Q_LOOP --> Q_FILE["Write questions to<br/>{lang}-questions.txt"]
    Q_FILE --> Q_EXTRACT["extract_encodings()<br/>max_seq_length=max_query_length"]
    Q_EXTRACT --> Q_STORE["Store in<br/>q_id2embed dict"]
    Q_STORE --> Q_ASSIGN["Assign to<br/>question.encoding"]
    
    Q_ASSIGN --> Q_SAVE["Save question_uids.txt<br/>question_encodings.npz"]
    
    Q_SAVE --> C_LOOP["For each language<br/>in candidate_set.by_lang"]
    
    C_LOOP --> C_CONCAT["Concatenate<br/>candidate.sentence + candidate.context"]
    C_CONCAT --> C_FILE["Write to<br/>{lang}-candidates_sentences_and_contexts.txt"]
    C_FILE --> C_EXTRACT["extract_encodings()<br/>max_seq_length=max_answer_length"]
    C_EXTRACT --> C_STORE["Store in<br/>c_id2embed_sentences_and_contexts"]
    C_STORE --> C_ASSIGN["Assign to<br/>candidate.encoding"]
    
    C_ASSIGN --> C_SAVE["Save candidate_uids.txt<br/>candidate_encodings_sentences_and_contexts.npz"]
    
    C_SAVE --> EVAL["utils_lareqa.mean_avg_prec_at_k()<br/>(k=20)"]
    EVAL --> RESULT["mAP@20 metric"]
```

**Key features:**
- Uses `extract_encodings()` instead of `extract_embeddings()` (single representation)
- Separate max lengths for queries (`max_query_length=96`) and answers (`max_answer_length=256`)
- Concatenates candidate sentence and context before encoding
- Evaluation uses mAP@20 metric via `utils_lareqa.mean_avg_prec_at_k()`

**Sources:** [third_party/evaluate_retrieval.py:508-605]()

### Mewsli-X Pipeline

Mewsli-X evaluates cross-lingual entity linking using FAISS for efficient nearest-neighbor search.

```mermaid
graph TB
    START["args.task_name == 'mewslix'"]
    
    START --> CHECK["_check_model_type_support()<br/>(requires retrieval model)"]
    CHECK --> LOAD_CAND["utils_mewslix.load_jsonl()<br/>candidate_set_entities.jsonl"]
    
    LOAD_CAND --> CAND_LIST["candidates<br/>(list of Entity objects)"]
    CAND_LIST --> PREPROCESS_CAND["utils_mewslix.preprocess_entity_description()<br/>for each candidate"]
    
    PREPROCESS_CAND --> CAND_ENCODE["extract_encodings()<br/>candidates.txt"]
    CAND_ENCODE --> NORMALIZE["faiss.normalize_L2()<br/>candidate_encodings"]
    
    NORMALIZE --> INDEX["faiss.IndexFlatIP()<br/>(Inner Product)"]
    INDEX --> ADD["candidate_index.add()<br/>candidate_encodings"]
    
    ADD --> SPLIT_LOOP["For split in ['dev', 'test']<br/>For lang in MENTION_LANGUAGES"]
    
    SPLIT_LOOP --> LOAD_MENTION["utils_mewslix.load_jsonl()<br/>{split}-{lang}.jsonl"]
    LOAD_MENTION --> UNNEST["unnest_to_single_mention_per_context()<br/>(flatten to mentions list)"]
    
    UNNEST --> PREPROCESS_Q["utils_mewslix.preprocess_mention()<br/>for each mention"]
    PREPROCESS_Q --> Q_ENCODE["extract_encodings()<br/>{split}-queries.{lang}.txt"]
    
    Q_ENCODE --> SEARCH["candidate_index.search()<br/>(query_encodings, TOP_K)"]
    SEARCH --> PREDICTIONS["neighbor_seq_ids<br/>(K nearest neighbors)"]
    
    PREDICTIONS --> MAP_BACK["Map seq_ids to<br/>Entity objects"]
    MAP_BACK --> SAVE_PRED["Save to<br/>{split}-{lang}.json"]
    
    SAVE_PRED --> NEXT_LANG["Next language/split"]
    NEXT_LANG --> SPLIT_LOOP
    
    SPLIT_LOOP --> EVAL_SPLIT["For each split"]
    EVAL_SPLIT --> EVAL["utils_mewslix.evaluate_all()<br/>(gold vs pred files)"]
    EVAL --> MRR["Macro-averaged MRR<br/>across languages"]
```

**Key features:**
- Single FAISS index for all candidates (shared across languages)
- Uses exhaustive search with inner product (`IndexFlatIP`)
- Normalizes candidate encodings with L2 normalization
- Evaluates using MRR (Mean Reciprocal Rank) at K
- Outputs debug file with verbose predictions
- Macro-averages MRR across all languages in `MENTION_LANGUAGES`

**FAISS index construction:**
1. Create `IndexFlatIP` with dimension `args.embed_size`
2. Normalize candidate encodings to unit length
3. Add all candidate encodings at once
4. Search returns top-K neighbors for each query

**Sources:** [third_party/evaluate_retrieval.py:606-778]()

### Tatoeba Pipeline

Tatoeba evaluates sentence retrieval accuracy between language pairs.

```mermaid
graph TB
    START["args.task_name == 'tatoeba'"]
    
    START --> LANG_MAP["lang3_dict mapping<br/>(e.g., 'eng'→'en')"]
    LANG_MAP --> FILES["Source file:<br/>tatoeba.{src}-eng.{src}<br/>Target file:<br/>tatoeba.{src}-eng.eng"]
    
    FILES --> EXTRACT_SRC["extract_embeddings()<br/>(all layers, src language)"]
    FILES --> EXTRACT_TGT["extract_embeddings()<br/>(all layers, tgt language)"]
    
    EXTRACT_SRC --> SELECT["Select specific_layer<br/>(default: layer 7)"]
    EXTRACT_TGT --> SELECT
    
    SELECT --> SIM_SEARCH["similarity_search()<br/>(from utils_retrieve)"]
    SIM_SEARCH --> NORMALIZE{"dist == 'cosine'?"}
    
    NORMALIZE -->|"Yes"| NORM_SIM["Normalize embeddings<br/>before search"]
    NORMALIZE -->|"No"| NO_NORM["Use raw embeddings"]
    
    NORM_SIM --> PRED["predictions<br/>(nearest neighbor indices)"]
    NO_NORM --> PRED
    
    PRED --> SAVE["Save to<br/>test_{src}_predictions.txt"]
```

**Key features:**
- Extracts multi-layer embeddings from both source and target
- Typically uses a specific layer (layer 7) instead of multiple layers
- Uses `similarity_search()` from `utils_retrieve` module
- Supports cosine distance (with normalization) or Euclidean distance
- Maps between 3-letter and 2-letter language codes
- Evaluation metric is accuracy (1-to-1 retrieval)

**Language code mapping:**
The script includes bidirectional mappings between ISO 639-2 (3-letter) and ISO 639-1 (2-letter) codes for 39 languages.

**Sources:** [third_party/evaluate_retrieval.py:780-812]()

## Integration with Shell Scripts

The `run_eval_lareqa.sh` script demonstrates typical usage patterns for LAReQA evaluation.

### LAReQA Evaluation Script Structure

```mermaid
graph LR
    INPUT["Script Arguments:<br/>MODEL<br/>GPU<br/>DATA_DIR<br/>OUT_DIR<br/>CHECKPOINT"]
    
    INPUT --> CONFIG["Configure model-specific settings"]
    
    CONFIG --> MBERT{"MODEL ==<br/>mBERT?"}
    CONFIG --> XLMR{"MODEL ==<br/>XLM-R?"}
    
    MBERT -->|"Yes"| MBERT_SET["MODEL_TYPE=bert-retrieval<br/>DIM=768<br/>DO_LOWER_CASE=''"]
    XLMR -->|"Yes"| XLMR_SET["MODEL_TYPE=xlmr-retrieval<br/>DIM=1024<br/>DO_LOWER_CASE='--do_lower_case'"]
    
    MBERT_SET --> PATHS["MODEL_DIR=OUT_DIR/TASK/MODEL_LR_EPOCH_LEN<br/>MODEL_PATH=MODEL_DIR/CHECKPOINT<br/>OUTPUT_DIR=MODEL_DIR/eval_CHECKPOINT"]
    XLMR_SET --> PATHS
    
    PATHS --> RUN["python evaluate_retrieval.py<br/>with configured parameters"]
```

**Default hyperparameters** (must match training):
- `MAX_SEQ_LEN=352` (total sequence length)
- `MAX_QUERY_LEN=96`
- `MAX_ANSWER_LEN=256`
- `NUM_EPOCHS=3.0`
- `LR=2e-5`

**Checkpoint selection guidance:**
- mBERT: checkpoint-9000 (XTREME-R paper)
- XLM-R: checkpoint-10000 (XTREME-R paper)

**Sources:** [scripts/run_eval_lareqa.sh:1-69]()

## Command-Line Interface

### Required Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `--data_dir` | str | Input data directory containing task-specific files |
| `--model_type` | str | One of: `bert`, `xlm`, `xlmr`, `bert-retrieval`, `xlmr-retrieval` |
| `--model_name_or_path` | str | Pretrained model path or Hugging Face model name |
| `--output_dir` | str | Directory for saving outputs and logs |
| `--task_name` | str | One of: `bucc2018`, `lareqa`, `mewslix`, `tatoeba` |

### Common Optional Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--init_checkpoint` | str | None | Fine-tuned checkpoint path (overrides `model_name_or_path`) |
| `--batch_size` | int | 100 | Batch size for encoding |
| `--embed_size` | int | 768 | Embedding dimension |
| `--max_seq_length` | int | 128 | Maximum sequence length |
| `--num_layers` | int | 12 | Number of layers to extract (BUCC/Tatoeba) |
| `--pool_type` | str | `mean` | Pooling strategy: `mean` or `cls` |
| `--do_lower_case` | flag | False | Lowercase input text |
| `--dist` | str | `cosine` | Distance metric: `cosine` or `euclidean` |

### Task-Specific Arguments

**BUCC2018:**
- `--extract_embeds`: Extract and cache embeddings
- `--mine_bitext`: Mine bitext candidates
- `--specific_layer`: Use specific layer instead of all layers
- `--use_shift_embeds`: Apply embedding shift normalization
- `--predict_dir`: Output directory for predictions

**LAReQA:**
- `--max_query_length`: Maximum query sequence length (default: 64)
- `--max_answer_length`: Maximum answer sequence length (default: 92)

**Mewsli-X:**
- Uses `--max_seq_length` for both queries and candidates

**Tatoeba:**
- `--src_language`: Source language (2-letter code)
- `--tgt_language`: Target language (2-letter code)
- `--specific_layer`: Layer index to use (default: 7)

**Sources:** [third_party/evaluate_retrieval.py:319-454]()

## File Output Patterns

### BUCC2018 Outputs

```
output_dir/
├── {src}-{tgt}.{split}.{lang}.txt          # Original text
├── {src}-{tgt}.{split}.{lang}.tok          # Tokenized text
├── {src}-{tgt}.{split}.{lang}.emb_{i}.npy  # Embeddings per layer
├── candidates_{i}.tsv                       # Mined candidates per layer
└── test-{src}.tsv                          # Final predictions
```

### LAReQA Outputs

```
output_dir/
├── {lang}-questions.txt                    # Question text per language
├── {lang}-questions.tok                    # Tokenized questions
├── {lang}-questions.emb.npy                # Question encodings
├── {lang}-candidates_sentences_and_contexts.txt
├── {lang}-candidates_sentences_and_contexts.tok
├── {lang}-candidates_sentences_and_contexts.emb.npy
├── question_uids.txt                       # All question IDs
├── question_encodings.npz                  # All question encodings
├── candidate_uids.txt                      # All candidate IDs
└── candidate_encodings_sentences_and_contexts.npz
```

### Mewsli-X Outputs

```
output_dir/
├── candidates.txt                          # Candidate descriptions
├── candidates.tok                          # Tokenized candidates
├── candidates.emb.npy                      # Candidate encodings
├── {split}-queries.{lang}.txt              # Query text
├── {split}-queries.{lang}.tok              # Tokenized queries
├── {split}-queries.{lang}.emb.npy          # Query encodings
├── {split}-queries.{lang}.predicted_verbose.txt  # Debug output
├── pred/{split}-{lang}.json                # Predictions per split/lang
└── {split}-eval_report.tsv                 # Evaluation results
```

### Tatoeba Outputs

```
output_dir/
├── tatoeba.{src}-eng.tok.{src}             # Tokenized source
├── tatoeba.{src}-eng.tok.eng               # Tokenized target
└── test_{src}_predictions.txt              # Nearest neighbor predictions
```

**Sources:** [third_party/evaluate_retrieval.py:476-812]()

## Integration with Utility Modules

The evaluation script depends on three utility modules for task-specific functionality:

```mermaid
graph TB
    EVAL["evaluate_retrieval.py"]
    
    EVAL -->|"BUCC2018"| UTIL_RET["utils_retrieve.py"]
    EVAL -->|"LAReQA"| UTIL_LAR["utils_lareqa.py"]
    EVAL -->|"Mewsli-X"| UTIL_MEW["utils_mewslix.py"]
    
    UTIL_RET --> MINE["mine_bitext()<br/>KNN search & scoring"]
    UTIL_RET --> BUCC_EVAL["bucc_eval()<br/>Threshold optimization<br/>Precision/Recall/F1"]
    UTIL_RET --> SIM_SEARCH["similarity_search()<br/>Nearest neighbor retrieval"]
    
    UTIL_LAR --> LOAD_DATA["load_data()<br/>Parse SQuAD format<br/>Build QuestionSet/CandidateSet"]
    UTIL_LAR --> MAP["mean_avg_prec_at_k()<br/>Compute mAP@20"]
    
    UTIL_MEW --> LOAD_JSONL["load_jsonl()<br/>Load Entity/Mention objects"]
    UTIL_MEW --> PREPROCESS_ENT["preprocess_entity_description()<br/>Format candidates"]
    UTIL_MEW --> PREPROCESS_MEN["preprocess_mention()<br/>Format queries"]
    UTIL_MEW --> EVAL_ALL["evaluate_all()<br/>Compute MRR per language"]
```

For detailed information about these utility functions:
- BUCC and Tatoeba utilities: [Retrieval Utilities (utils_retrieve.py)](#6.1)
- LAReQA data structures: [LAReQA and Mewsli-X Data Structures](#6.3)
- Mewsli-X data structures: [LAReQA and Mewsli-X Data Structures](#6.3)

**Sources:** [third_party/evaluate_retrieval.py:39-44](), [third_party/evaluate_retrieval.py:476-812]()

---

# Page: Benchmark Evaluation (evaluate.py)

# Benchmark Evaluation (evaluate.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluate.py](evaluate.py)

</details>



## Purpose and Scope

The `evaluate.py` script provides the unified evaluation system for computing benchmark scores across all XTREME and XTREME-R tasks. It reads prediction files generated by trained models, compares them against ground truth labels, computes task-specific metrics, and aggregates results into overall benchmark scores.

This page covers the benchmark aggregation logic and final score computation. For retrieval-specific evaluation (BUCC2018, Tatoeba, LAReQA, Mewsli-X), see [5.1](#5.1). For individual task formats and training pipelines, see [3](#3).

**Sources:** [evaluate.py:1-366]()

## Overview

The evaluation system operates on a two-level hierarchy:

1. **Task-level evaluation**: Computes metrics for each task across multiple languages
2. **Benchmark-level aggregation**: Averages task metrics into group scores and overall XTREME/XTREME-R scores

```mermaid
graph TB
    subgraph Inputs["Input Files"]
        PRED_FOLDER["prediction_folder/<br/>task/test-{lang}.{suffix}"]
        LABEL_FOLDER["label_folder/<br/>task/test-{lang}.{suffix}"]
    end
    
    subgraph TaskEval["Task-Level Evaluation"]
        READ["READER_FUNCTION[task]<br/>read_label, read_tag,<br/>read_squad, read_xcopa"]
        METRIC["METRIC_FUNCTION[task]<br/>accuracy, f1, squad_em_f1,<br/>mlqa_em_f1, bucc_f1, mewslix_map20"]
        LANG_SCORES["Per-language scores<br/>{metric: {lang: score}}"]
    end
    
    subgraph Aggregation["Score Aggregation"]
        AVG_LANG["Average over languages<br/>avg_metric per task"]
        GROUP_AVG["Average by task group<br/>classification, tagging, qa, retrieval"]
        OVERALL["Overall XTREME score<br/>Average across all tasks"]
    end
    
    subgraph Outputs["Outputs"]
        JSON_OUT["output_file.json<br/>group_scores + detailed_scores"]
        STDOUT["stdout<br/>Detailed per-language results"]
    end
    
    PRED_FOLDER --> READ
    LABEL_FOLDER --> READ
    READ --> METRIC
    METRIC --> LANG_SCORES
    LANG_SCORES --> AVG_LANG
    AVG_LANG --> GROUP_AVG
    AVG_LANG --> OVERALL
    GROUP_AVG --> JSON_OUT
    OVERALL --> JSON_OUT
    LANG_SCORES --> STDOUT
    
    style READ fill:#f9f9f9
    style METRIC fill:#f9f9f9
    style OVERALL fill:#f0f0f0
```

**Sources:** [evaluate.py:248-321]()

## File Format Expectations

The evaluation script expects predictions and labels in specific directory structures with task-specific file formats:

### Directory Structure

```
prediction_folder/
├── xnli/
│   ├── test-en.tsv
│   ├── test-es.tsv
│   └── ...
├── pawsx/
│   ├── test-en.tsv
│   └── ...
├── xquad/
│   ├── test-en.json
│   └── ...
├── xcopa/
│   ├── test-et.jsonl
│   └── ...
└── ...
```

### File Format by Task Type

| Task Type | Suffix | Format | Reader Function |
|-----------|--------|--------|-----------------|
| Classification (XNLI, PAWS-X) | `.tsv` | One label per line | `read_label` |
| Tagging (UD-POS, PAN-X) | `.tsv` | CoNLL format with blank line separators | `read_tag` |
| QA (XQuAD, MLQA, TyDiQA) | `.json` | SQuAD JSON format | `read_squad` |
| Retrieval QA (Mewsli-X) | `.json` | SQuAD JSON format | `read_squad` |
| Multiple Choice (XCOPA) | `.jsonl` | One JSON object per line | `read_xcopa` |
| Bitext Mining (BUCC2018) | `.tsv` | Tab-separated sentence pairs | `read_label` |
| Sentence Retrieval (Tatoeba) | `.tsv` | One label per line | `read_label` |

The file suffix is determined by the `get_suffix` function [evaluate.py:239-245]().

**Sources:** [evaluate.py:31-72](), [evaluate.py:185-197](), [evaluate.py:239-245]()

## Benchmark Configurations

The script supports two benchmark versions with different task compositions and language coverage:

### XTREME vs XTREME-R

```mermaid
graph LR
    subgraph XTREME["XTREME (Original)"]
        direction TB
        X_CLS["classification<br/>pawsx, xnli"]
        X_TAG["tagging<br/>udpos, panx"]
        X_QA["qa<br/>xquad, mlqa, tydiqa"]
        X_RET["retrieval<br/>bucc2018, tatoeba"]
    end
    
    subgraph XTREME_R["XTREME-R (Extended)"]
        direction TB
        XR_CLS["classification<br/>xnli, xcopa"]
        XR_TAG["tagging<br/>udpos, panx"]
        XR_QA["qa<br/>xquad, mlqa, tydiqa"]
        XR_RET["retrieval<br/>tatoeba, mewslix"]
        XR_MC["multi_choice<br/>xcopa"]
    end
    
    XTREME -.->|"removes PAWS-X, BUCC<br/>adds XCOPA, Mewsli-X<br/>adds languages"| XTREME_R
    
    style XTREME fill:#f9f9f9
    style XTREME_R fill:#f9f9f9
```

**Task Groups**

The groupings are defined in dictionaries that map groups to tasks:

- **XTREME_GROUP2TASK** [evaluate.py:118-123](): Original XTREME task groups
- **XTREME_R_GROUP2TASK** [evaluate.py:126-132](): XTREME-R task groups with new tasks

**Language Coverage**

Each task has a defined set of evaluation languages:

- **XTREME_TASK2LANGS** [evaluate.py:141-154](): Languages for XTREME tasks
- **XTREME_R_TASK2LANGS** [evaluate.py:160-176](): Expanded language coverage for XTREME-R

For example, UD-POS in XTREME-R adds `lt,pl,uk,wo,ro` compared to XTREME [evaluate.py:165-166]().

**Sources:** [evaluate.py:118-183]()

## Reader Functions

Reader functions parse prediction and label files into Python data structures. Each task type requires a specific reader:

### Reader Function Mapping

```mermaid
graph TB
    subgraph ReaderMap["READER_FUNCTION Dictionary"]
        direction LR
        MAP["evaluate.py:185-197"]
    end
    
    subgraph Readers["Reader Functions"]
        READ_LABEL["read_label()<br/>Line-by-line text"]
        READ_TAG["read_tag()<br/>CoNLL sequence format"]
        READ_SQUAD["read_squad()<br/>SQuAD JSON format"]
        READ_XCOPA["read_xcopa()<br/>JSONL format"]
    end
    
    subgraph Tasks["Tasks Using Each Reader"]
        LABEL_TASKS["pawsx, xnli,<br/>bucc2018, tatoeba"]
        TAG_TASKS["panx, udpos"]
        SQUAD_TASKS["xquad, mlqa,<br/>tydiqa, mewslix"]
        XCOPA_TASK["xcopa"]
    end
    
    MAP --> READ_LABEL
    MAP --> READ_TAG
    MAP --> READ_SQUAD
    MAP --> READ_XCOPA
    
    READ_LABEL -.->|"reads"| LABEL_TASKS
    READ_TAG -.->|"reads"| TAG_TASKS
    READ_SQUAD -.->|"reads"| SQUAD_TASKS
    READ_XCOPA -.->|"reads"| XCOPA_TASK
    
    style MAP fill:#f9f9f9
```

### Reader Implementations

**read_label** [evaluate.py:48-50]()
- Reads simple text files with one prediction per line
- Returns list of strings
- Used for classification and BUCC2018/Tatoeba

**read_tag** [evaluate.py:31-45]()
- Parses CoNLL format with blank lines separating examples
- Returns list of lists (sequences of labels)
- Used for UD-POS and PAN-X

**read_squad** [evaluate.py:53-60]()
- Parses SQuAD JSON format
- Returns `dataset_json['data']` if available, otherwise entire JSON
- Used for QA tasks and Mewsli-X

**read_xcopa** [evaluate.py:63-71]()
- Parses JSONL format (one JSON object per line)
- Extracts `label` field from each object
- Returns list of integer labels

**Sources:** [evaluate.py:31-72](), [evaluate.py:185-197]()

## Metric Functions

Metric functions compute task-specific evaluation scores. The script maps tasks to their appropriate metrics:

### Metric Function Mapping

| Task | Metric Function | Primary Metric | Additional Metrics |
|------|----------------|----------------|-------------------|
| pawsx | `accuracy` | accuracy | - |
| xnli | `accuracy` | accuracy | - |
| xcopa | `accuracy` | accuracy | - |
| panx | `f1` | f1 | precision, recall |
| udpos | `f1` | f1 | precision, recall |
| bucc2018 | `bucc_f1` | f1 | precision, recall |
| tatoeba | `accuracy` | accuracy | - |
| xquad | `squad_em_f1` | exact_match, f1 | - |
| tydiqa | `squad_em_f1` | exact_match, f1 | - |
| mlqa | `mlqa_em_f1` | exact_match, f1 | - |
| mewslix | `mewslix_map20` | map@20 | - |

The mapping is defined in `METRIC_FUNCTION` [evaluate.py:200-212]().

### Metric Implementations

```mermaid
graph TB
    subgraph Simple["Simple Metrics"]
        ACC["accuracy()<br/>Fraction of correct predictions"]
        F1_SEQ["f1()<br/>seqeval F1 for sequences"]
    end
    
    subgraph Complex["Complex Metrics"]
        BUCC_F1["bucc_f1()<br/>Set-based F1 for sentence pairs"]
        SQUAD_EM_F1["squad_em_f1()<br/>Exact match + token F1"]
        MLQA_EM_F1["mlqa_em_f1()<br/>Language-aware EM + F1"]
        MEWSLIX_MAP["mewslix_map20()<br/>Mean average precision @20"]
    end
    
    subgraph External["External Evaluation"]
        THIRD_SQUAD["third_party/<br/>evaluate_squad.py"]
        THIRD_MLQA["third_party/<br/>evaluate_mlqa.py"]
        THIRD_MEWSLIX["third_party/<br/>utils_mewslix.py"]
    end
    
    SQUAD_EM_F1 --> THIRD_SQUAD
    MLQA_EM_F1 --> THIRD_MLQA
    MEWSLIX_MAP --> THIRD_MEWSLIX
    
    style THIRD_SQUAD fill:#f9f9f9
    style THIRD_MLQA fill:#f9f9f9
    style THIRD_MEWSLIX fill:#f9f9f9
```

**accuracy** [evaluate.py:81-84]()
- Computes percentage of correct predictions
- Used for XNLI, PAWS-X, XCOPA, Tatoeba
- Returns `{'accuracy': score * 100}`

**f1** [evaluate.py:74-78]()
- Uses seqeval library for sequence labeling F1
- Computes precision, recall, and F1 score
- Returns all three metrics scaled to 0-100

**bucc_f1** [evaluate.py:87-98]()
- Treats labels and predictions as sets of sentence pairs
- Computes set intersection for matches
- Returns F1, precision, recall based on set operations

**squad_em_f1** [evaluate.py:101-102]()
- Wrapper for `third_party.evaluate_squad.evaluate`
- Computes exact match and token-level F1
- Used for XQuAD and TyDiQA

**mlqa_em_f1** [evaluate.py:105-109]()
- Wrapper for `third_party.evaluate_mlqa.evaluate`
- Requires language code for language-specific tokenization
- Used for MLQA

**mewslix_map20** [evaluate.py:112-115]()
- Wrapper for `third_party.utils_mewslix.evaluate`
- Computes mean reciprocal rank at k=20
- Returns as `{'map@20': mrr * 100}`

**Sources:** [evaluate.py:74-115](), [evaluate.py:200-212]()

## Evaluation Workflow

The main evaluation logic is implemented in two functions: `evaluate_one_task` for individual tasks and `evaluate` for benchmark aggregation.

### Task-Level Evaluation

```mermaid
graph TB
    subgraph Input["evaluate_one_task Inputs"]
        PRED_FILE["prediction_file"]
        LABEL_FILE["label_file"]
        TASK["task name"]
        LANG["language code<br/>(optional)"]
    end
    
    subgraph Processing["Processing Steps"]
        READ_PRED["predictions = READER_FUNCTION[task]<br/>(prediction_file)"]
        READ_LABEL["labels = READER_FUNCTION[task]<br/>(label_file)"]
        VALIDATE["assert len(predictions)<br/>== len(labels)<br/>(for most tasks)"]
        COMPUTE["result = METRIC_FUNCTION[task]<br/>(labels, predictions, language)"]
    end
    
    subgraph Output["Output"]
        RESULT["result dict<br/>{metric: score}"]
    end
    
    PRED_FILE --> READ_PRED
    LABEL_FILE --> READ_LABEL
    TASK --> READ_PRED
    TASK --> READ_LABEL
    READ_PRED --> VALIDATE
    READ_LABEL --> VALIDATE
    VALIDATE --> COMPUTE
    TASK --> COMPUTE
    LANG --> COMPUTE
    COMPUTE --> RESULT
    
    style VALIDATE fill:#f9f9f9
```

The function `evaluate_one_task` [evaluate.py:215-236]() performs validation to ensure prediction and label counts match for non-QA tasks (tasks not in `['bucc2018', 'mewslix', 'mlqa', 'tydiqa', 'xquad']`).

### Benchmark-Level Evaluation

The `evaluate` function [evaluate.py:248-321]() orchestrates the full evaluation:

```mermaid
graph TB
    subgraph Config["Configuration Loading"]
        VERSION["xtreme_version<br/>'xtreme' or 'xtreme-r'"]
        LOAD_GROUP["group2task = <br/>XTREME_VERSIONS_GROUP_DICT[version]"]
        LOAD_LANG["task2langs = <br/>XTREME_VERSIONS_LANG_DICT[version]"]
    end
    
    subgraph TaskLoop["For each task in task2langs"]
        CHECK["Check if task folders exist<br/>in prediction_folder and label_folder"]
        LANG_LOOP["For each language in langs"]
        GET_SUFFIX["suffix = get_suffix(task, group2task)"]
        BUILD_PATHS["Build prediction_file and label_file paths"]
        EVAL_TASK["score_lg = evaluate_one_task<br/>(prediction_file, label_file, task, lg)"]
        COLLECT["Collect scores by metric and language<br/>score[metric][lg] = score_lg[metric]"]
    end
    
    subgraph Averaging["Score Averaging"]
        AVG_LANG["avg_score[f'avg_{m}'] = <br/>sum(score[m].values()) / len(score[m])"]
        COMPUTE_METRIC["Compute avg_metric:<br/>- QA: (avg_exact_match + avg_f1) / 2<br/>- Others: avg_f1 or avg_accuracy or avg_map@20"]
        STORE["detailed_scores[task] = dict(score)"]
    end
    
    subgraph GroupAgg["Group Aggregation"]
        CHECK_ALL["If all tasks evaluated:<br/>overall_scores['all_task']"]
        CHECK_GROUP["If all tasks in group evaluated:<br/>overall_scores[group]"]
        AVG_ALL["Average avg_metric across all tasks"]
        AVG_GROUP["Average avg_metric across group tasks"]
    end
    
    subgraph Return["Return Values"]
        OVERALL_OUT["overall_scores<br/>{group: score}"]
        DETAILED_OUT["detailed_scores<br/>{task: {metric: {lang: score}}}"]
    end
    
    VERSION --> LOAD_GROUP
    VERSION --> LOAD_LANG
    LOAD_LANG --> TaskLoop
    LOAD_GROUP --> TaskLoop
    CHECK --> LANG_LOOP
    LANG_LOOP --> GET_SUFFIX
    GET_SUFFIX --> BUILD_PATHS
    BUILD_PATHS --> EVAL_TASK
    EVAL_TASK --> COLLECT
    COLLECT --> AVG_LANG
    AVG_LANG --> COMPUTE_METRIC
    COMPUTE_METRIC --> STORE
    STORE --> GroupAgg
    CHECK_ALL --> AVG_ALL
    CHECK_GROUP --> AVG_GROUP
    AVG_ALL --> OVERALL_OUT
    AVG_GROUP --> OVERALL_OUT
    STORE --> DETAILED_OUT
    
    style COMPUTE_METRIC fill:#f9f9f9
    style AVG_ALL fill:#f9f9f9
```

**Sources:** [evaluate.py:215-321]()

## Score Aggregation Logic

The aggregation follows a hierarchical structure to compute the final XTREME score:

### Aggregation Hierarchy

1. **Per-language scores**: Raw metric values for each language
2. **Per-task averages**: Average metric across all languages for a task
3. **Per-group averages**: Average of task metrics within a group
4. **Overall score**: Average across all task groups

### Average Metric Computation

The `avg_metric` for each task is determined by task type [evaluate.py:290-297]():

```python
# QA tasks: average of exact match and F1
if task in group2task['qa']:
    score['avg_metric'] = (score['avg_exact_match'] + score['avg_f1']) / 2

# Sequence tagging: use F1
elif 'avg_f1' in score:
    score['avg_metric'] = score['avg_f1']

# Classification: use accuracy
elif 'avg_accuracy' in score:
    score['avg_metric'] = score['avg_accuracy']

# Mewsli-X: use map@20
elif 'avg_map@20' in score:
    score['avg_metric'] = score['avg_map@20']
```

### Group Score Computation

Group scores are computed only if all tasks in the group are evaluated [evaluate.py:316-319]():

```python
for group, group_tasks in group2task.items():
    if not set(group_tasks) - available_tasks:  # All tasks available
        overall_scores[group] = sum(detailed_scores[task]['avg_metric']
                                    for task in group_tasks) / len(group_tasks)
```

### Overall XTREME Score

The overall score is computed only if all tasks in the benchmark are evaluated [evaluate.py:311-313]():

```python
if all_tasks == available_tasks:
    overall_scores['all_task'] = sum(detailed_scores[task]['avg_metric']
                                     for task in all_tasks) / len(all_tasks)
```

**Sources:** [evaluate.py:286-321]()

## Command-Line Usage

The script is invoked with the following arguments [evaluate.py:324-337]():

```bash
python evaluate.py \
  --prediction_folder /path/to/predictions \
  --label_folder /path/to/labels \
  --xtreme_version xtreme \  # or 'xtreme-r'
  --output_file results.json \
  --verbose  # optional: print per-task results
```

### Output Format

The script produces two types of output:

**JSON Output File** [evaluate.py:344-345]()
```json
{
  "all_task": 75.3,          // Overall XTREME score (if all tasks evaluated)
  "classification": 82.1,     // Group score
  "tagging": 70.5,           // Group score
  "qa": 68.9,                // Group score
  "retrieval": 79.7,         // Group score
  "xnli": {                  // Detailed task scores
    "accuracy": {
      "en": 85.2,
      "es": 79.8,
      ...
    },
    "avg_accuracy": 82.1,
    "avg_metric": 82.1
  },
  ...
}
```

**Standard Output** [evaluate.py:347-365]()
- Per-task headers with metric names
- Per-language scores formatted to 2 decimal places
- Average scores across languages

**Sources:** [evaluate.py:324-366]()

## Integration with Training Pipeline

The evaluation script is the final step in the XTREME workflow:

```mermaid
graph LR
    subgraph Training["Training Phase"]
        TRAIN["run_classify.py<br/>run_tag.py<br/>run_qa.py"]
        MODEL["Trained model<br/>checkpoint"]
    end
    
    subgraph Prediction["Prediction Phase"]
        LOAD["Load model checkpoint"]
        INFER["Generate predictions<br/>on test sets"]
        WRITE["Write to prediction_folder/<br/>task/test-{lang}.{suffix}"]
    end
    
    subgraph Evaluation["Evaluation Phase"]
        EVAL_SCRIPT["evaluate.py"]
        LABELS["Ground truth from<br/>label_folder"]
        METRICS["Compute metrics"]
        AGGREGATE["Aggregate scores"]
    end
    
    subgraph Output["Final Output"]
        JSON["results.json<br/>XTREME scores"]
    end
    
    TRAIN --> MODEL
    MODEL --> LOAD
    LOAD --> INFER
    INFER --> WRITE
    WRITE --> EVAL_SCRIPT
    LABELS --> EVAL_SCRIPT
    EVAL_SCRIPT --> METRICS
    METRICS --> AGGREGATE
    AGGREGATE --> JSON
    
    style EVAL_SCRIPT fill:#f9f9f9
```

For retrieval tasks (BUCC2018, Tatoeba, LAReQA, Mewsli-X), predictions are first generated by `evaluate_retrieval.py` (see [5.1](#5.1)), which writes prediction files that `evaluate.py` then evaluates.

**Sources:** [evaluate.py:1-366]()

---

# Page: Core Utilities and Components

# Core Utilities and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_bucc2018.sh](scripts/run_bucc2018.sh)
- [third_party/processors/pawsx.py](third_party/processors/pawsx.py)
- [third_party/utils_retrieve.py](third_party/utils_retrieve.py)
- [utils_preprocess.py](utils_preprocess.py)

</details>



## Purpose and Scope

This document provides reference documentation for shared utility functions and components used across the XTREME benchmark tasks. These utilities handle common operations such as data preprocessing, embedding manipulation, similarity search, bitext mining, and data loading. They provide the foundational infrastructure that enables consistent evaluation across all nine XTREME tasks.

For task-specific data structures and processors, see the child pages:
- [Retrieval Utilities (utils_retrieve.py)](#6.1) - KNN search, bitext mining, and retrieval operations
- [Data Processors](#6.2) - Task-specific dataset loaders and feature converters
- [LAReQA and Mewsli-X Data Structures](#6.3) - Specialized data structures for retrieval tasks

## Overview of Utility Categories

The XTREME repository organizes utilities into three main categories:

| Utility Category | Primary File | Key Functions | Used By |
|------------------|--------------|---------------|---------|
| **Preprocessing** | `utils_preprocess.py` | Task-specific format conversion, tokenization, language splitting | All tasks during data preparation |
| **Retrieval Operations** | `third_party/utils_retrieve.py` | KNN search, bitext mining, similarity metrics, FAISS integration | BUCC2018, Tatoeba, LAReQA, Mewsli-X |
| **Data Loading** | `third_party/processors/*.py` | Task-specific `DataProcessor` classes, example builders | All tasks during training/evaluation |

```mermaid
graph TB
    subgraph "Raw Data Sources"
        DATASETS["Raw Dataset Files<br/>CoNLL, TSV, JSON"]
    end
    
    subgraph "Preprocessing Layer"
        PREPROC["utils_preprocess.py"]
        TOKENIZE["Tokenization Functions"]
        SPLIT["Language Splitting"]
        FORMAT["Format Conversion"]
        
        PREPROC --> TOKENIZE
        PREPROC --> SPLIT
        PREPROC --> FORMAT
    end
    
    subgraph "Processing Layer"
        PROC["DataProcessor Classes"]
        RETRIEVAL["utils_retrieve.py"]
        LAREQA["utils_lareqa.py"]
        MEWSLIX["utils_mewslix.py"]
    end
    
    subgraph "Training/Evaluation"
        TRAIN["Training Scripts"]
        EVAL["Evaluation Scripts"]
    end
    
    DATASETS --> PREPROC
    TOKENIZE --> PROC
    SPLIT --> PROC
    FORMAT --> PROC
    
    PROC --> TRAIN
    RETRIEVAL --> TRAIN
    RETRIEVAL --> EVAL
    LAREQA --> TRAIN
    MEWSLIX --> TRAIN
    
    style PREPROC fill:#f9f9f9
    style PROC fill:#f9f9f9
    style RETRIEVAL fill:#f9f9f9
```

**Sources:** [utils_preprocess.py:1-622](), [third_party/utils_retrieve.py:1-340]()

## Preprocessing Utilities (utils_preprocess.py)

The `utils_preprocess.py` module provides task-specific preprocessing functions that convert raw downloaded data into formats suitable for model training. Each preprocessing function follows a consistent pattern: read raw data, apply task-specific transformations, and write standardized output files.

### Tokenizer Configuration

The preprocessing module supports three tokenizer types through a unified interface:

[utils_preprocess.py:28-32]()

```python
TOKENIZERS = {
  'bert': BertTokenizer,
  'xlm': XLMTokenizer,
  'xlmr': XLMRobertaTokenizer,
}
```

Each tokenizer has specific characteristics that affect preprocessing:

| Tokenizer | Lowercasing | Special Token Count | Use Case |
|-----------|-------------|---------------------|----------|
| `BertTokenizer` | Optional | 2 ([CLS], [SEP]) | BERT-based models |
| `XLMTokenizer` | Optional | 2 | XLM models |
| `XLMRobertaTokenizer` | Required | 3 (<s>, </s>, </s>) | XLM-RoBERTa models |

### Sequence Tagging Preprocessing

For sequence tagging tasks (PAN-X and UD-POS), preprocessing involves tokenization-aware sequence splitting to ensure sequences fit within maximum length constraints.

**PAN-X Tokenization** [utils_preprocess.py:38-100]():

```mermaid
graph LR
    RAW["Raw CoNLL File<br/>train-{lang}.tsv"]
    TOKENIZE["_preprocess_one_file"]
    CHECK["Subword Length Check"]
    SPLIT["Sequence Splitting"]
    OUTPUT["Tokenized File<br/>{split}.{model}"]
    INDEX["Index File<br/>{split}.{model}.idx"]
    
    RAW --> TOKENIZE
    TOKENIZE --> CHECK
    CHECK --> SPLIT
    SPLIT --> OUTPUT
    SPLIT --> INDEX
```

Key operations:
1. **Subword counting:** Each token is tokenized to count subwords: [utils_preprocess.py:62-66]()
2. **Sequence splitting:** When accumulated subwords exceed `max_seq_len`, a new sequence is started: [utils_preprocess.py:68-75]()
3. **Index tracking:** An index file tracks which original sequence each line belongs to

**UD-POS Preprocessing** follows a two-stage approach:

1. **Format conversion** [utils_preprocess.py:190-289](): Reads CoNLL-U format files and extracts word-tag pairs
2. **Tokenization** [utils_preprocess.py:129-188](): Applies the same subword-aware splitting as PAN-X

### Classification Task Preprocessing

Classification tasks (XNLI, PAWS-X) require simpler preprocessing focused on format standardization.

**XNLI** [utils_preprocess.py:325-373]():
- Reads tab-separated multilingual files
- Normalizes label names (`contradictory` → `contradiction`)
- Splits into language-specific files
- Removes labels from test splits

**PAWS-X** [utils_preprocess.py:291-323]():
- Converts from original TSV format
- Maps split names (`test_2k` → `test`, `dev_2k` → `dev`)
- Creates separate files per language and split

### Question Answering Preprocessing

QA tasks (XQuAD, MLQA, TyDiQA) use SQuAD-style JSON format. Preprocessing focuses on:

**TyDiQA Language Splitting** [utils_preprocess.py:417-463]():
- Extracts language from question IDs (format: `{lang}-...`)
- Splits single training file into per-language files
- Renames dev files to standard naming convention
- Removes test annotations to prevent data leakage

**Test Annotation Removal** [utils_preprocess.py:466-491]():
```python
def remove_qa_test_annotations(test_dir):
    # For each test file, replace all answers with empty strings
    new_data.append({'paragraphs': [{
        'context': context,
        'qas': [{'answers': [{'answer_start': 0, 'text': ''}],
                 'question': question,
                 'id': question_id}]}]})
```

### Retrieval Task Preprocessing

**Tatoeba** [utils_preprocess.py:376-405]():
- Converts 3-letter language codes to 2-letter codes using `lang3_dict`
- Creates bidirectional language pair files
- Sorts target sentences alphabetically for consistent evaluation

**Mewsli-X** [utils_preprocess.py:514-567]():
- Shards monolithic files into per-language JSONL files
- Separates mentions and labels into different directories
- Removes entity IDs from test data

### Language Coverage

The preprocessing module defines standard language sets for each task:

[utils_preprocess.py:34-36]()
```python
PANX_LANGUAGES = 'ar he vi id jv ms tl eu ml ta te af nl en de el bn hi mr ur fa fr it pt es bg ru ja ka ko th sw yo my zh kk tr et fi hu qu pl uk az lt pa gu ro'.split(' ')
UDPOS_LANGUAGES = 'af ar bg de el en es et eu fa fi fr he hi hu id it ja kk ko mr nl pt ru ta te th tl tr ur vi yo zh lt pl uk wo ro'.split(' ')
MEWSLIX_INPUT_LANGUAGES = 'ar de en es fa ja pl ro ta tr uk'.split(' ')
```

**Sources:** [utils_preprocess.py:1-622]()

## Preprocessing Pipeline Architecture

The following diagram illustrates how preprocessing functions are invoked and how they interact with tokenizers:

```mermaid
graph TB
    CLI["Command Line<br/>--task={task_name}"]
    MAIN["__main__ dispatcher"]
    
    subgraph "Task-Specific Functions"
        PANX_TOK["panx_tokenize_preprocess"]
        PANX_PREP["panx_preprocess"]
        UDPOS_TOK["udpos_tokenize_preprocess"]
        UDPOS_PREP["udpos_preprocess"]
        PAWSX["pawsx_preprocess"]
        XNLI["xnli_preprocess"]
        QA["xquad/mlqa/tydiqa_preprocess"]
        XCOPA["xcopa_preprocess"]
        MEWSLIX["mewslix_preprocess"]
    end
    
    subgraph "Shared Components"
        TOKENIZERS_DICT["TOKENIZERS dict"]
        BERT_TOK["BertTokenizer"]
        XLM_TOK["XLMTokenizer"]
        XLMR_TOK["XLMRobertaTokenizer"]
    end
    
    subgraph "Outputs"
        TOKENIZED["Tokenized Files<br/>{split}.{model}"]
        INDEX["Index Files<br/>{split}.{model}.idx"]
        FORMATTED["Formatted TSV/JSON"]
    end
    
    CLI --> MAIN
    MAIN --> PANX_TOK
    MAIN --> PANX_PREP
    MAIN --> UDPOS_TOK
    MAIN --> UDPOS_PREP
    MAIN --> PAWSX
    MAIN --> XNLI
    MAIN --> QA
    MAIN --> XCOPA
    MAIN --> MEWSLIX
    
    TOKENIZERS_DICT --> BERT_TOK
    TOKENIZERS_DICT --> XLM_TOK
    TOKENIZERS_DICT --> XLMR_TOK
    
    PANX_TOK --> BERT_TOK
    PANX_TOK --> XLM_TOK
    PANX_TOK --> XLMR_TOK
    UDPOS_TOK --> BERT_TOK
    UDPOS_TOK --> XLM_TOK
    UDPOS_TOK --> XLMR_TOK
    
    PANX_TOK --> TOKENIZED
    PANX_TOK --> INDEX
    UDPOS_TOK --> TOKENIZED
    UDPOS_TOK --> INDEX
    PANX_PREP --> FORMATTED
    UDPOS_PREP --> FORMATTED
    PAWSX --> FORMATTED
    XNLI --> FORMATTED
    QA --> FORMATTED
    XCOPA --> FORMATTED
    MEWSLIX --> FORMATTED
```

**Sources:** [utils_preprocess.py:570-622]()

## Integration with Training Pipeline

Preprocessing utilities integrate with the training pipeline through a standard workflow:

```mermaid
sequenceDiagram
    participant User
    participant PreprocessScript as utils_preprocess.py
    participant Tokenizer
    participant DataDir as Data Directory
    participant Processor as DataProcessor
    participant Training as Training Script
    
    User->>PreprocessScript: python utils_preprocess.py<br/>--task=panx_tokenize
    PreprocessScript->>Tokenizer: Load from model_name_or_path
    PreprocessScript->>DataDir: Read raw files
    PreprocessScript->>DataDir: Write tokenized + index files
    
    User->>Training: python run_tag.py
    Training->>DataDir: Read processed files
    Training->>Processor: Load via DataProcessor
    Processor->>Training: Return InputExamples
    Training->>Training: Convert to Features
```

**Key Integration Points:**

1. **File naming convention:** Preprocessing creates files with pattern `{split}.{model_name}` that training scripts expect
2. **Index files:** Enable training scripts to reconstruct original sequences from tokenized versions
3. **Label preservation:** Test splits have labels removed to prevent accidental evaluation on training data

**Sources:** [utils_preprocess.py:38-100](), [utils_preprocess.py:129-188]()

## Utility Function Usage Patterns

### Common Preprocessing Pattern

All preprocessing functions follow this structure:

1. **Directory validation:**
   ```python
   if not os.path.exists(args.output_dir):
       os.makedirs(args.output_dir)
   ```

2. **Language iteration:**
   ```python
   for lang in TASK_LANGUAGES:
       for split in ['train', 'dev', 'test']:
           # Process each split
   ```

3. **Format-specific reading:**
   - CoNLL format: Line-by-line with empty line separators
   - TSV format: Tab-separated with `csv.reader`
   - JSON format: `json.load()` for structured data

4. **Output generation:**
   - Standardized file naming: `{split}-{lang}.{extension}`
   - Consistent encoding: UTF-8 with error handling

### Error Handling and Validation

Preprocessing includes several validation mechanisms:

**File existence checks** [utils_preprocess.py:40-42]():
```python
if not os.path.exists(infile):
    print(f'{infile} not exists')
    return 0
```

**Format validation** [utils_preprocess.py:206]():
```python
assert len(sent) == int(items[0]), 'line={}, sent={}, tag={}'.format(line, sent, tag)
```

**Answer span verification** (for QA tasks) [utils_preprocess.py:440-441]():
```python
a_end = a_start + len(a_text)
assert context[a_start:a_end] == a_text
```

**Sources:** [utils_preprocess.py:1-622]()

## Data Processor Examples

While detailed documentation of data processors is in [page 6.2](#6.2), here's an example of how they integrate with preprocessing:

**PawsxProcessor** [third_party/processors/pawsx.py:29-96]():

```mermaid
graph LR
    PREP["Preprocessed Files<br/>train-en.tsv"]
    PROC["PawsxProcessor.get_examples"]
    READ["_read_tsv"]
    EXAMPLES["List[InputExample]"]
    
    PREP --> PROC
    PROC --> READ
    READ --> EXAMPLES
    
    EXAMPLES --> |"guid, text_a, text_b,<br/>label, language"| TRAIN["Training"]
```

The processor:
1. Reads preprocessed TSV files using `_read_tsv()` inherited from `DataProcessor`
2. Creates `InputExample` objects with standardized fields
3. Supports multi-language loading by iterating over comma-separated language codes
4. Handles test splits where labels may be missing

**Sources:** [third_party/processors/pawsx.py:1-109]()

## Command-Line Interface

The preprocessing module provides a unified CLI for all tasks:

```bash
# Sequence tagging with tokenization
python utils_preprocess.py \
    --task=panx_tokenize \
    --data_dir=download/panx_dataset \
    --output_dir=processed/panx \
    --model_type=bert \
    --model_name_or_path=bert-base-multilingual-cased \
    --max_len=512 \
    --languages=en,de,es

# Classification task
python utils_preprocess.py \
    --task=xnli \
    --data_dir=download/xnli \
    --output_dir=processed/xnli

# QA task with language splitting
python utils_preprocess.py \
    --task=tydiqa \
    --data_dir=download/tydiqa \
    --output_dir=processed/tydiqa
```

**Common Arguments:**

| Argument | Required | Default | Purpose |
|----------|----------|---------|---------|
| `--task` | Yes | - | Task name (e.g., `panx`, `xnli`, `tydiqa`) |
| `--data_dir` | Yes | - | Directory containing raw downloaded data |
| `--output_dir` | Yes | - | Directory for preprocessed output files |
| `--model_type` | No | `bert` | Model type for tokenizer (`bert`, `xlm`, `xlmr`) |
| `--model_name_or_path` | No | `bert-base-multilingual-cased` | Pretrained model for tokenizer |
| `--max_len` | No | 512 | Maximum sequence length for tokenization |
| `--do_lower_case` | No | False | Enable lowercasing for tokenizer |
| `--languages` | No | `en` | Comma-separated language codes to process |

**Sources:** [utils_preprocess.py:570-622]()

## Retrieval Utilities Overview

The `third_party/utils_retrieve.py` module provides core functionality for embedding-based retrieval tasks. This module is detailed in [page 6.1](#6.1), but key functions include:

- `knn()` / `knnGPU()` / `knnCPU()`: K-nearest neighbor search with CPU/GPU support
- `mine_bitext()`: Bitext mining for BUCC2018
- `bucc_eval()`: BUCC2018 evaluation with threshold optimization
- `score_candidates()`: Similarity scoring for candidate pairs
- `similarity_search()`: FAISS-based similarity search for Tatoeba

These utilities are invoked by retrieval evaluation scripts and used in combination with model embeddings to perform cross-lingual retrieval.

**Sources:** [third_party/utils_retrieve.py:1-340]()

## Utility Dependencies and Imports

Key dependencies across utility modules:

```mermaid
graph TB
    subgraph "External Libraries"
        TRANS["transformers"]
        FAISS["faiss-cpu/gpu"]
        NUMPY["numpy"]
        JSON["json"]
        CSV["csv"]
    end
    
    subgraph "Core Utilities"
        PREPROC["utils_preprocess.py"]
        RETRIEVE["utils_retrieve.py"]
        LAREQA["utils_lareqa.py"]
        MEWSLIX["utils_mewslix.py"]
    end
    
    subgraph "Data Processors"
        PAWSX_PROC["processors/pawsx.py"]
        XNLI_PROC["processors/xnli.py"]
        SQUAD_PROC["processors/squad.py"]
        UDPOS_PROC["processors/udpos.py"]
    end
    
    TRANS --> PREPROC
    TRANS --> PAWSX_PROC
    TRANS --> XNLI_PROC
    TRANS --> SQUAD_PROC
    TRANS --> UDPOS_PROC
    
    FAISS --> RETRIEVE
    NUMPY --> RETRIEVE
    NUMPY --> PREPROC
    
    JSON --> PREPROC
    JSON --> LAREQA
    JSON --> MEWSLIX
    
    CSV --> PREPROC
    CSV --> PAWSX_PROC
```

**Sources:** [utils_preprocess.py:17-25](), [third_party/utils_retrieve.py:21-25]()

---

# Page: Retrieval Utilities (utils_retrieve.py)

# Retrieval Utilities (utils_retrieve.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_bucc2018.sh](scripts/run_bucc2018.sh)
- [third_party/processors/pawsx.py](third_party/processors/pawsx.py)
- [third_party/utils_retrieve.py](third_party/utils_retrieve.py)

</details>



## Purpose and Scope

This document describes the retrieval utility functions provided in [third_party/utils_retrieve.py](). This module implements core algorithms for embedding-based retrieval tasks, including k-nearest neighbor (KNN) search, bitext mining, and evaluation utilities. These functions are primarily used by BUCC2018 and Tatoeba tasks for sentence-level retrieval.

For information about the complete retrieval evaluation pipeline that uses these utilities, see [Retrieval Evaluation (evaluate_retrieval.py)](#5.1). For task-specific retrieval architectures (LAReQA, Mewsli-X), see [Retrieval Tasks](#3.1).

**Sources:** [third_party/utils_retrieve.py:1-340]()

## Module Overview

The `utils_retrieve.py` module provides three main functional areas:

| Functional Area | Key Functions | Purpose |
|----------------|---------------|---------|
| **KNN Search** | `knn()`, `knnGPU()`, `knnCPU()` | Find k-nearest neighbors in embedding space using FAISS |
| **Bitext Mining** | `mine_bitext()`, `score()`, `score_candidates()` | Extract parallel sentences from monolingual corpora |
| **BUCC Evaluation** | `bucc_eval()`, `bucc_optimize()`, `bucc_extract()` | Threshold optimization and F1 scoring for BUCC2018 task |
| **Supporting Utilities** | `text_load_unify()`, `unique_embeddings()`, `shift_embeddings()` | Text loading, deduplication, and embedding manipulation |

The module is derived from Facebook Research's LASER repository and adapted for the XTREME benchmark.

**Sources:** [third_party/utils_retrieve.py:1-18]()

---

## Architecture: Data Flow Through Bitext Mining

```mermaid
flowchart TB
    subgraph Inputs["Input Data"]
        SRC_TXT["Source text file<br/>(src_text_file)"]
        TRG_TXT["Target text file<br/>(trg_text_file)"]
        SRC_EMB["Source embeddings<br/>(x array)"]
        TRG_EMB["Target embeddings<br/>(y array)"]
    end
    
    subgraph Loading["Text Loading & Deduplication"]
        LOAD["text_load_unify()"]
        SRC_IND["src_inds, src_sents"]
        TRG_IND["trg_inds, trg_sents"]
        UNIFY["unique_embeddings()"]
    end
    
    subgraph Normalization["Embedding Preparation"]
        NORM["faiss.normalize_L2()"]
        SHIFT["shift_embeddings()<br/>(optional)"]
        X_NORM["Normalized x"]
        Y_NORM["Normalized y"]
    end
    
    subgraph KNN["K-Nearest Neighbor Search"]
        FWD["knn(x, y, k)<br/>Forward search"]
        BWD["knn(y, x, k)<br/>Backward search"]
        FWD_RES["x2y_sim, x2y_ind"]
        BWD_RES["y2x_sim, y2x_ind"]
    end
    
    subgraph Scoring["Candidate Scoring"]
        SCORE["score_candidates()"]
        MARGIN["margin function<br/>(ratio/distance/absolute)"]
        FWD_SCORES["fwd_scores"]
        BWD_SCORES["bwd_scores"]
    end
    
    subgraph Mining["Bitext Extraction"]
        RETRIEVE["retrieval strategy<br/>(max/fwd/bwd/intersect)"]
        THRESHOLD["threshold filter"]
        OUTPUT["output_file<br/>(score, src, trg)"]
    end
    
    SRC_TXT --> LOAD
    TRG_TXT --> LOAD
    LOAD --> SRC_IND
    LOAD --> TRG_IND
    
    SRC_EMB --> UNIFY
    TRG_EMB --> UNIFY
    SRC_IND --> UNIFY
    TRG_IND --> UNIFY
    
    UNIFY --> NORM
    NORM --> X_NORM
    NORM --> Y_NORM
    
    X_NORM --> SHIFT
    Y_NORM --> SHIFT
    SHIFT --> FWD
    SHIFT --> BWD
    
    FWD --> FWD_RES
    BWD --> BWD_RES
    
    FWD_RES --> SCORE
    BWD_RES --> SCORE
    MARGIN --> SCORE
    SCORE --> FWD_SCORES
    SCORE --> BWD_SCORES
    
    FWD_SCORES --> RETRIEVE
    BWD_SCORES --> RETRIEVE
    RETRIEVE --> THRESHOLD
    THRESHOLD --> OUTPUT
```

This diagram illustrates the complete flow through the `mine_bitext()` function, showing how raw text and embeddings are processed through deduplication, normalization, bidirectional KNN search, candidate scoring, and final extraction.

**Sources:** [third_party/utils_retrieve.py:131-229]()

---

## K-Nearest Neighbor Search

### Function Overview

The module provides both CPU and GPU implementations of k-nearest neighbor search using the FAISS library:

```mermaid
graph TB
    KNN["knn(x, y, k, use_gpu, dist)"]
    CPU["knnCPU(x, y, k, dist)"]
    GPU["knnGPU(x, y, k, mem)"]
    
    FAISS_CPU["faiss.IndexFlatIP<br/>or<br/>faiss.IndexFlatL2"]
    FAISS_GPU["faiss.index_cpu_to_all_gpus()"]
    
    BATCH["Batch processing<br/>(memory-aware)"]
    SEARCH["idx.search(x, k)"]
    
    RESULT["Returns:<br/>sim: [N x k] similarities<br/>ind: [N x k] indices"]
    
    KNN -->|"use_gpu=True"| GPU
    KNN -->|"use_gpu=False"| CPU
    
    CPU --> FAISS_CPU
    FAISS_CPU --> SEARCH
    
    GPU --> FAISS_GPU
    FAISS_GPU --> BATCH
    BATCH --> SEARCH
    
    SEARCH --> RESULT
```

**Sources:** [third_party/utils_retrieve.py:27-71]()

### knn() - Dispatcher Function

The main entry point that routes to CPU or GPU implementation:

```python
def knn(x, y, k, use_gpu, dist='cosine'):
  return knnGPU(x, y, k) if use_gpu else knnCPU(x, y, k, dist)
```

**Parameters:**
- `x`: Query embeddings (N × D numpy array)
- `y`: Database embeddings (M × D numpy array)  
- `k`: Number of nearest neighbors to retrieve
- `use_gpu`: Boolean flag for GPU acceleration
- `dist`: Distance metric, either `'cosine'` or `'l2'`

**Returns:** Tuple of `(similarities, indices)` where both are N × k arrays

**Sources:** [third_party/utils_retrieve.py:27-28]()

### knnCPU() - CPU Implementation

Straightforward FAISS search on CPU:

| Distance Metric | FAISS Index | Post-processing |
|----------------|-------------|-----------------|
| `'cosine'` | `IndexFlatIP` (inner product) | None (assumes normalized) |
| `'l2'` | `IndexFlatL2` | Convert to similarity: `1/(1+distance)` |

The function creates a FAISS index, adds the database vectors `y`, and searches for k-nearest neighbors for each query vector in `x`.

**Sources:** [third_party/utils_retrieve.py:59-71]()

### knnGPU() - GPU Implementation

Memory-aware batched processing for large-scale retrieval:

**Key Features:**
- **Batch Processing**: Splits computation based on available GPU memory (default 5GB)
- **Multi-GPU Support**: Uses `faiss.index_cpu_to_all_gpus()` to distribute across all available GPUs
- **Batch Size Calculation**: `batch_size = mem // (dim * 4)` (4 bytes per float32)
- **Result Aggregation**: Merges results from all batches and selects top-k globally

**Algorithm:**
1. Iterate over query batches (x)
2. For each query batch, iterate over database batches (y)
3. Create GPU index, add database batch, search
4. Concatenate similarities/indices across database batches
5. Select top-k from concatenated results

**Sources:** [third_party/utils_retrieve.py:31-56]()

---

## Bitext Mining Pipeline

### mine_bitext() - Main Function

The `mine_bitext()` function implements parallel sentence extraction from monolingual corpora using embedding similarity. It supports multiple modes, retrieval strategies, and margin functions.

**Function Signature:**
```python
def mine_bitext(x, y, src_text_file, trg_text_file, output_file, mode='mine',
                retrieval='max', margin='ratio', threshold=0,
                neighborhood=4, use_gpu=False, encoding='utf-8', 
                dist='cosine', use_shift_embeds=False)
```

**Sources:** [third_party/utils_retrieve.py:131-229]()

### Operating Modes

| Mode | Description | Output Format |
|------|-------------|---------------|
| `'mine'` | Extract parallel sentence pairs | `score \t src_sent \t trg_sent` |
| `'search'` | Find closest target for each source | `trg_sent` (one per source) |
| `'score'` | Score pre-aligned pairs | `score \t src_sent \t trg_sent` |

**Sources:** [third_party/utils_retrieve.py:176-229]()

### Retrieval Strategies

```mermaid
graph TB
    subgraph Forward["Forward Best"]
        FWD_DESC["For each source sentence,<br/>find best target"]
        FWD_CODE["retrieval='fwd'"]
    end
    
    subgraph Backward["Backward Best"]
        BWD_DESC["For each target sentence,<br/>find best source"]
        BWD_CODE["retrieval='bwd'"]
    end
    
    subgraph Intersect["Mutual Best"]
        INT_DESC["Only pairs where<br/>src→trg AND trg→src"]
        INT_CODE["retrieval='intersect'"]
        INT_COND["if bwd_best[j] == i"]
    end
    
    subgraph Max["Max Score"]
        MAX_DESC["Combine forward and backward,<br/>select highest scores,<br/>ensure one-to-one mapping"]
        MAX_CODE["retrieval='max'"]
        MAX_ALGO["Sort all candidates by score,<br/>greedily select non-overlapping"]
    end
    
    FWD_DESC --> FWD_CODE
    BWD_DESC --> BWD_CODE
    INT_DESC --> INT_CODE
    INT_CODE --> INT_COND
    MAX_DESC --> MAX_CODE
    MAX_CODE --> MAX_ALGO
```

**Implementation Details:**

- **Forward (`'fwd'`)**: Returns N pairs (one per source sentence)
- **Backward (`'bwd'`)**: Returns M pairs (one per target sentence)
- **Intersect (`'intersect'`)**: Returns only mutually best pairs (most conservative)
- **Max (`'max'`)**: Combines both directions, sorts by score, ensures uniqueness

**Sources:** [third_party/utils_retrieve.py:207-228]()

### Margin Functions

Margin functions determine how to score candidate pairs relative to their neighborhood:

```python
# Absolute: raw similarity only
margin = lambda a, b: a

# Distance: similarity minus mean
margin = lambda a, b: a - b

# Ratio: similarity divided by mean (default)
margin = lambda a, b: a / b
```

Where:
- `a` = similarity between candidate pair
- `b` = mean similarity of neighborhood

**Purpose:** Margin functions help filter out spurious matches by considering relative, not just absolute, similarity.

**Sources:** [third_party/utils_retrieve.py:166-172]()

### Scoring Functions

```mermaid
graph LR
    subgraph SinglePair["score()"]
        PAIR_IN["x[i], y[j]"]
        FWD_MEAN["fwd_mean[i]"]
        BWD_MEAN["bwd_mean[j]"]
        MARGIN["margin function"]
        PAIR_OUT["score"]
    end
    
    subgraph BatchScore["score_candidates()"]
        BATCH_IN["x, y, candidate_inds"]
        LOOP["Loop over all<br/>(i, j) pairs"]
        BATCH_OUT["scores array"]
    end
    
    PAIR_IN --> MARGIN
    FWD_MEAN --> MARGIN
    BWD_MEAN --> MARGIN
    MARGIN --> PAIR_OUT
    
    BATCH_IN --> LOOP
    LOOP --> PAIR_OUT
    PAIR_OUT --> BATCH_OUT
```

**score()**: Computes score for a single candidate pair
- **Cosine distance**: `margin(x·y, (fwd_mean + bwd_mean)/2)`
- **L2 distance**: `margin(1/(1+||x-y||²), (fwd_mean + bwd_mean)/2)`

**score_candidates()**: Batch scoring for multiple candidates
- Input: `candidate_inds` is N × k array of candidate indices
- Output: N × k array of scores
- Loops over all candidates and calls `score()` for each

**Sources:** [third_party/utils_retrieve.py:74-90]()

---

## BUCC Evaluation Pipeline

The BUCC (Building and Using Comparable Corpora) task requires threshold optimization to maximize F1 score. The module provides a complete evaluation pipeline:

```mermaid
flowchart TB
    subgraph Input["Input Files"]
        CAND["candidates_file<br/>(score, src, trg)"]
        SRC_TXT["src_text_file"]
        TRG_TXT["trg_text_file"]
        SRC_ID["src_id_file"]
        TRG_ID["trg_id_file"]
        GOLD["gold_file<br/>(optional)"]
    end
    
    subgraph Mapping["Sentence-to-ID Mapping"]
        READ_S2ID["read_sent2id()"]
        SRC_MAP["src_sent2id dict"]
        TRG_MAP["trg_sent2id dict"]
    end
    
    subgraph Candidates["Candidate Loading"]
        READ_C2S["read_candidate2score()"]
        C2S["candidate2score dict<br/>{(src_id, trg_id): score}"]
    end
    
    subgraph Optimization["Threshold Optimization"]
        OPT["bucc_optimize()"]
        SWEEP["Sweep thresholds<br/>to maximize F1"]
        BEST_TH["best_threshold"]
    end
    
    subgraph Extraction["Bitext Extraction"]
        EXTRACT["bucc_extract()"]
        FILTER["Filter by threshold"]
        BITEXTS["List of bitexts"]
    end
    
    subgraph Evaluation["F1 Evaluation"]
        INTERSECT["gold ∩ bitexts"]
        METRICS["Precision, Recall, F1"]
    end
    
    SRC_TXT --> READ_S2ID
    TRG_TXT --> READ_S2ID
    SRC_ID --> READ_S2ID
    TRG_ID --> READ_S2ID
    
    READ_S2ID --> SRC_MAP
    READ_S2ID --> TRG_MAP
    
    CAND --> READ_C2S
    SRC_MAP --> READ_C2S
    TRG_MAP --> READ_C2S
    READ_C2S --> C2S
    
    C2S --> OPT
    GOLD --> OPT
    OPT --> SWEEP
    SWEEP --> BEST_TH
    
    C2S --> EXTRACT
    BEST_TH --> EXTRACT
    EXTRACT --> FILTER
    FILTER --> BITEXTS
    
    GOLD --> INTERSECT
    BITEXTS --> INTERSECT
    INTERSECT --> METRICS
```

**Sources:** [third_party/utils_retrieve.py:232-328]()

### read_sent2id() - Sentence-to-ID Mapping

Creates a mapping from sentence text to unique identifiers, handling duplicates by excluding them:

**Algorithm:**
1. Read IDs from `id_file` and sentences from `text_file`
2. Build dictionary `sent2id` mapping sentence → ID
3. Track repeated sentences
4. Remove repeated sentences from dictionary (cannot uniquely identify)

**Returns:** Dictionary `{sentence: id}` with only unique sentences

**Sources:** [third_party/utils_retrieve.py:266-280]()

### read_candidate2score() - Load Candidates

Loads candidate pairs with scores from the mining output:

**Format of candidates_file:** `score \t src_sentence \t trg_sentence`

**Processing:**
1. Read candidates file
2. Look up src/trg sentences in `sent2id` dictionaries
3. Convert to ID-based key: `(src_id, trg_id)`
4. Store maximum score if duplicate pairs exist
5. Return `{(src_id, trg_id): score}` dictionary

**Sources:** [third_party/utils_retrieve.py:283-301]()

### bucc_optimize() - Threshold Optimization

Finds the optimal threshold that maximizes F1 score on gold alignments:

**Algorithm:**
1. Sort candidates by score (descending)
2. For each possible threshold:
   - Count extracted pairs
   - Count correct pairs (in gold set)
   - Compute precision = correct / extracted
   - Compute recall = correct / total_gold
   - Compute F1 = 2 × precision × recall / (precision + recall)
3. Return threshold that maximizes F1

**Returns:** Optimal threshold value

**Note:** The threshold is set to the midpoint between consecutive candidates for continuity.

**Sources:** [third_party/utils_retrieve.py:232-249]()

### bucc_extract() - Extract Bitexts

Extracts sentence pairs above the threshold:

**Parameters:**
- `cand2score`: Dictionary of `{(src_id, trg_id): score}`
- `th`: Threshold value
- `fname`: Output file path (optional)

**Returns:** List of bitext strings in format `"src_id \t trg_id"`

**Sources:** [third_party/utils_retrieve.py:252-263]()

### bucc_eval() - Complete Evaluation

The main evaluation function that orchestrates the entire pipeline:

**Function Flow:**
1. Call `read_candidate2score()` to load candidates
2. If gold file provided: call `bucc_optimize()` to find best threshold
3. Call `bucc_extract()` to extract bitexts
4. If gold file provided: compute precision, recall, F1
5. Write predictions to `predict_file`

**Returns:** Dictionary with keys: `'best-threshold'`, `'precision'`, `'recall'`, `'F1'`

**Sources:** [third_party/utils_retrieve.py:304-328]()

---

## Supporting Utilities

### Text Loading and Deduplication

#### text_load_unify()

Loads text file and optionally unifies duplicate sentences:

**Parameters:**
- `fname`: Text file path
- `encoding`: File encoding (default 'utf-8')
- `unify`: If True, deduplicate sentences

**Returns:** Tuple of `(inds, sents)`
- `inds`: List mapping original line numbers to unique sentence indices
- `sents`: List of unique sentences

**Use Case:** When embeddings are computed per unique sentence, this function maps back to original line numbers.

**Sources:** [third_party/utils_retrieve.py:93-114]()

#### unique_embeddings()

Selects unique embeddings based on an index mapping:

```python
def unique_embeddings(emb, ind):
  aux = {j: i for i, j in enumerate(ind)}
  return emb[[aux[i] for i in range(len(aux))]]
```

Takes embeddings that may contain duplicates and returns only unique embeddings based on the `ind` mapping from `text_load_unify()`.

**Sources:** [third_party/utils_retrieve.py:117-120]()

### Embedding Manipulation

#### shift_embeddings()

Performs mean-shift to align embedding spaces:

**Algorithm:**
```python
delta = x.mean(axis=0) - y.mean(axis=0)
x2y = x - delta  # Shift x towards y space
y2x = y + delta  # Shift y towards x space
```

**Use Case:** Can improve cross-lingual retrieval by aligning the mean of embedding distributions.

**Sources:** [third_party/utils_retrieve.py:123-128]()

#### similarity_search()

Simple wrapper for FAISS similarity search:

**Parameters:**
- `x`: Query embeddings (N × D)
- `y`: Database embeddings (M × D)
- `dim`: Embedding dimension
- `normalize`: If True, L2-normalize embeddings

**Returns:** Array of indices (N × 1) for nearest neighbor of each query

**Note:** Always uses L2 distance (IndexFlatL2). For cosine similarity, use `normalize=True`.

**Sources:** [third_party/utils_retrieve.py:331-339]()

---

## Integration with XTREME Tasks

### BUCC2018 Usage

The `run_bucc2018.sh` script demonstrates typical usage:

```mermaid
graph TB
    subgraph Preprocessing["1. Preprocessing"]
        SPLIT["Extract text and IDs<br/>from TSV files"]
        CUT["cut -f1, cut -f2"]
        TXT["*.txt files"]
        ID["*.id files"]
    end
    
    subgraph Embedding["2. Embedding Extraction"]
        EVAL["evaluate_retrieval.py"]
        FLAGS["--extract_embeds<br/>--specific_layer 7"]
        EMB["Embedding files"]
    end
    
    subgraph Mining["3. Bitext Mining"]
        MINE["evaluate_retrieval.py"]
        MINE_FLAG["--mine_bitext"]
        UTILS["Calls utils_retrieve.mine_bitext()"]
        CAND["candidates file"]
    end
    
    subgraph Evaluation["4. BUCC Evaluation"]
        BUCC["evaluate_retrieval.py"]
        BUCC_UTILS["Calls utils_retrieve.bucc_eval()"]
        F1["F1 score"]
    end
    
    SPLIT --> CUT
    CUT --> TXT
    CUT --> ID
    
    TXT --> EVAL
    FLAGS --> EVAL
    EVAL --> EMB
    
    EMB --> MINE
    MINE_FLAG --> MINE
    MINE --> UTILS
    UTILS --> CAND
    
    CAND --> BUCC
    TXT --> BUCC
    ID --> BUCC
    BUCC --> BUCC_UTILS
    BUCC_UTILS --> F1
```

**Key Parameters:**
- `--specific_layer 7`: Use embeddings from layer 7 of the model
- `--dist cosine`: Use cosine distance for KNN search
- `--pool_type cls`: Use [CLS] token representation

**Sources:** [scripts/run_bucc2018.sh:1-79]()

### Tatoeba Usage

Tatoeba uses similar utilities but with a different retrieval strategy:
- Simple nearest neighbor search (no bidirectional mining)
- Accuracy metric instead of F1
- No threshold optimization required

**Sources:** Based on architecture diagrams and task descriptions

---

## Performance Considerations

### GPU vs CPU

| Aspect | GPU (`knnGPU`) | CPU (`knnCPU`) |
|--------|----------------|----------------|
| **Speed** | Much faster for large datasets | Slower but acceptable for small datasets |
| **Memory** | Requires GPU memory management | Uses system RAM |
| **Batch Size** | Automatically computed based on available memory | N/A (processes all at once) |
| **Multi-GPU** | Supports all available GPUs via `index_cpu_to_all_gpus()` | Single-threaded |

**Recommendation:** Use GPU for BUCC2018 (large corpora), CPU acceptable for Tatoeba (smaller datasets).

**Sources:** [third_party/utils_retrieve.py:31-71]()

### Distance Metrics

| Metric | FAISS Index | Preprocessing | Use Case |
|--------|-------------|---------------|----------|
| **Cosine** | `IndexFlatIP` | Must L2-normalize embeddings | Standard for sentence embeddings |
| **L2** | `IndexFlatL2` | No normalization needed | Raw euclidean distance |

**Note:** For cosine similarity, embeddings must be normalized using `faiss.normalize_L2()` before search.

**Sources:** [third_party/utils_retrieve.py:139-141]()

---

## Summary

The `utils_retrieve.py` module provides a comprehensive toolkit for embedding-based retrieval:

**Core Capabilities:**
- K-nearest neighbor search (CPU and GPU implementations)
- Bitext mining with multiple retrieval strategies
- BUCC-specific threshold optimization and evaluation
- Text loading, deduplication, and embedding manipulation

**Primary Users:**
- [evaluate_retrieval.py](#5.1) for BUCC2018 and Tatoeba evaluation
- BUCC task scripts via [run_bucc2018.sh]()

**Key Design Principles:**
- FAISS-based for efficiency
- Bidirectional search for mining quality
- Flexible scoring with margin functions
- Memory-aware GPU batching

**Sources:** [third_party/utils_retrieve.py:1-340]()

---

# Page: Data Processors

# Data Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_eval_mewslix.sh](scripts/run_eval_mewslix.sh)
- [scripts/train_xcopa.sh](scripts/train_xcopa.sh)
- [third_party/processors/lareqa.py](third_party/processors/lareqa.py)
- [third_party/processors/mewslix.py](third_party/processors/mewslix.py)
- [third_party/processors/sb_sed.py](third_party/processors/sb_sed.py)
- [third_party/run_retrieval_el.py](third_party/run_retrieval_el.py)
- [third_party/run_xcopa.py](third_party/run_xcopa.py)
- [third_party/siqa_data/siqa_data.py](third_party/siqa_data/siqa_data.py)
- [third_party/utils_lareqa.py](third_party/utils_lareqa.py)
- [third_party/utils_mewslix.py](third_party/utils_mewslix.py)
- [third_party/xcopa_data/xcopa_data.py](third_party/xcopa_data/xcopa_data.py)

</details>



## Purpose and Scope

Data processors are responsible for loading raw task data from disk, parsing it into structured example objects, and converting those examples into model-ready features and PyTorch tensors. This page documents the task-specific data processors and dataset builders used across XTREME tasks.

For information about the data structures used by LAReQA and Mewsli-X (Question/Candidate sets, Entity/Mention classes), see [LAReQA and Mewsli-X Data Structures](#6.3). For the preprocessing utilities that prepare raw downloads, see [Data Preprocessing](#2.3). For the training scripts that consume these processors, see [Retrieval Model Training](#4.2) and [Standard Fine-tuning](#4.3).

## Processor Architecture

The XTREME codebase uses two different approaches for data processing:

1. **Custom Processor Classes**: For retrieval tasks (LAReQA, Mewsli-X), which require specialized handling of question-answer pairs and entity mentions. These inherit from HuggingFace's `DataProcessor` base class.

2. **HuggingFace Dataset Builders**: For classification tasks (XCOPA, SIQA), which leverage the `datasets` library for standardized loading and caching.

```mermaid
graph TB
    subgraph "Custom Processors"
        RSP["RetrievalSquadProcessor<br/>(lareqa.py)"]
        WEP["WikiELProcessor<br/>(mewslix.py)"]
    end
    
    subgraph "HuggingFace Builders"
        XCB["Xcopa<br/>(xcopa_data.py)"]
        SQB["Siqa<br/>(siqa_data.py)"]
    end
    
    subgraph "Base Classes"
        DP["DataProcessor<br/>(transformers)"]
        GB["GeneratorBasedBuilder<br/>(datasets)"]
    end
    
    subgraph "Output Types"
        EX["Example Objects<br/>RetrievalSquadExample<br/>MentionEntityPair"]
        DS["HF Dataset Objects<br/>Arrow-backed"]
    end
    
    RSP --> DP
    WEP --> DP
    XCB --> GB
    SQB --> GB
    
    RSP --> EX
    WEP --> EX
    XCB --> DS
    SQB --> DS
    
    style RSP fill:#e1ffe1
    style WEP fill:#e1ffe1
    style XCB fill:#fff4e1
    style SQB fill:#fff4e1
```

**Diagram: Data Processor Type Hierarchy**

Sources: [third_party/processors/lareqa.py:12](), [third_party/processors/mewslix.py:12](), [third_party/xcopa_data/xcopa_data.py:75](), [third_party/siqa_data/siqa_data.py:54]()

## RetrievalSquadProcessor

The `RetrievalSquadProcessor` loads SQuAD-format data for the LAReQA retrieval task, where questions must retrieve relevant answer sentences from a multilingual corpus.

### Class Structure

| Component | Purpose |
|-----------|---------|
| `RetrievalSquadProcessor` | Main processor class with `get_train_examples()` and `get_dev_examples()` methods |
| `RetrievalSquadExample` | Holds question, answer, sentence, paragraph text for one QA pair |
| `RetrievalSquadFeatures` | Tokenized features ready for model input (separate Q and A encodings) |
| `RetrievalSquadResult` | Model output holding question and answer encodings |

### Data Loading Pipeline

```mermaid
graph LR
    JSON["squad_per_lang JSON<br/>{data: [passages]}"]
    PROC["RetrievalSquadProcessor<br/>_create_examples()"]
    EX["RetrievalSquadExample<br/>qas_id, question_text,<br/>sentence_text, paragraph_text"]
    CONV["retrieval_squad_convert_<br/>examples_to_features()"]
    FEAT["RetrievalSquadFeatures<br/>q_input_ids, q_attention_mask,<br/>a_input_ids, a_attention_mask"]
    DS["TensorDataset<br/>PyTorch tensors"]
    
    JSON --> PROC
    PROC --> EX
    EX --> CONV
    CONV --> FEAT
    FEAT --> DS
```

**Diagram: LAReQA Data Processing Pipeline**

Sources: [third_party/processors/lareqa.py:191-311]()

### Key Methods

**`get_train_examples(data_dir, filename, language)`** [third_party/processors/lareqa.py:199-219]()

Loads training examples from a SQuAD v1.1 format JSON file. The method:
- Reads JSON from `data_dir/train-v1.1.json` (or custom filename)
- Calls `_create_examples()` to parse the data structure
- Returns a list of `RetrievalSquadExample` objects

**`_create_examples(input_data, set_type, language)`** [third_party/processors/lareqa.py:242-310]()

Parses SQuAD JSON structure into examples:
1. Iterates through passages and paragraphs
2. Infers sentence breaks using `infer_sentence_breaks()` from [third_party/processors/sb_sed.py:26]()
3. For each question-answer pair:
   - Locates the sentence containing the answer
   - Creates a `RetrievalSquadExample` with question, answer text, enclosing sentence, and full paragraph
4. Skips examples where answer spans sentence boundaries

**Example Object Structure:**

```python
RetrievalSquadExample(
    qas_id="56beb4343aeaaa14008c925b",
    question_text="When did Beyonce start becoming popular?",
    answer_text="in the late 1990s",
    sentence_text="Beyonce became famous in the late 1990s.",
    paragraph_text="...",  # Full paragraph context
    paragraph_id=12345
)
```

### Feature Conversion

**`retrieval_squad_convert_examples_to_features()`** [third_party/processors/lareqa.py:77-188]()

Converts examples to model-ready features using multiprocessing:

1. **Tokenization**: Encodes questions and answers separately
   - Question: tokenized with max_query_length
   - Answer: concatenates sentence + paragraph, tokenized with max_answer_length
   - Both use `tokenizer.encode_plus()` with padding

2. **Parallelization**: Uses `multiprocessing.Pool` with configurable threads for efficiency

3. **Feature Objects**: Creates `RetrievalSquadFeatures` with:
   - `q_input_ids`, `q_attention_mask`, `q_token_type_ids`
   - `a_input_ids`, `a_attention_mask`, `a_token_type_ids`
   - `qas_id`, `example_index`, `unique_id`

4. **Dataset Construction**: Builds PyTorch `TensorDataset` with separate tensors for questions and answers

Sources: [third_party/processors/lareqa.py:1-408]()

## WikiELProcessor

The `WikiELProcessor` handles entity linking data for the Mewsli-X task, pairing entity mentions in context with candidate entity descriptions.

### Class Structure

| Component | Purpose |
|-----------|---------|
| `WikiELProcessor` | Processor with `get_train_examples()` and `get_dev_examples()` |
| `MentionEntityPair` | Pairs a contextual mention with its target entity (from utils_mewslix) |
| `ContextualMention` | Mention span within a document context |
| `Entity` | Entity description and metadata |

### Data Format

Mewsli-X uses JSONL files where each line is a JSON object representing a mention-entity pair:

```json
{
  "contextual_mention": {
    "context": {...},
    "mention": {
      "example_id": "...",
      "mention_span": {"start": 10, "end": 15, "text": "Smith"},
      "entity_id": "Q12345"
    }
  },
  "entity": {
    "entity_id": "Q12345",
    "title": "John Smith",
    "description": "American politician...",
    "sentence_spans": [...]
  }
}
```

### Processing Pipeline

```mermaid
graph TB
    JSONL["wikipedia_pairs JSONL<br/>mention-entity pairs"]
    LOAD["utils_mewslix.load_jsonl()<br/>Parse JSON to dataclasses"]
    MEP["MentionEntityPair<br/>contextual_mention<br/>+ entity"]
    PREP["preprocess_mention()<br/>preprocess_entity_description()"]
    TOK["wikipedia_el_convert_<br/>example_to_features()"]
    FEAT["RetrievalSquadFeatures<br/>Reuses LAReQA feature class"]
    DS["TensorDataset"]
    
    JSONL --> LOAD
    LOAD --> MEP
    MEP --> PREP
    PREP --> TOK
    TOK --> FEAT
    FEAT --> DS
```

**Diagram: Mewsli-X Data Processing Pipeline**

Sources: [third_party/processors/mewslix.py:197-240](), [third_party/utils_mewslix.py:485-513]()

### Key Methods

**`get_train_examples(data_dir, filename)`** [third_party/processors/mewslix.py:203-220]()

Loads training examples from JSONL:
- Reads from `wikipedia_pairs-train.jsonl` (default) or custom filename
- Uses `utils_mewslix.load_jsonl()` to parse each line into a `MentionEntityPair` dataclass
- Returns list of `MentionEntityPair` objects

**`convert_wikipedia_examples_to_features()`** [third_party/processors/mewslix.py:77-194]()

Converts mention-entity pairs to features:

1. **Preprocessing** [third_party/utils_mewslix.py:562-617]():
   - `preprocess_mention()`: Creates marked-up context with mention span highlighted using `{` `}` markers, truncates to 1 sentence
   - `preprocess_entity_description()`: Concatenates entity sentences, normalizes whitespace

2. **Tokenization**: Encodes mention and entity separately using `tokenizer.encode_plus()`

3. **Feature Reuse**: Stores as `RetrievalSquadFeatures` (same as LAReQA) where:
   - Question side = preprocessed mention in context
   - Answer side = entity description

### Preprocessing Details

The mention preprocessing [third_party/utils_mewslix.py:562-610]() creates an input like:
```
Smith: The verdict came back for { Smith }, who stepped down...
```

- Truncates context to 1 sentence around the mention
- Prepends mention text to prevent truncation
- Marks mention span with `{ }` markers
- Escapes pre-existing markers in text

Sources: [third_party/processors/mewslix.py:1-240](), [third_party/utils_mewslix.py:1-696]()

## XCOPA and SIQA Dataset Builders

For classification tasks (XCOPA, SIQA), the codebase uses HuggingFace's `datasets` library with custom dataset builder classes.

### Architecture Comparison

| Aspect | Custom Processors | HuggingFace Builders |
|--------|------------------|---------------------|
| Base Class | `DataProcessor` | `GeneratorBasedBuilder` |
| File Format | JSON | JSONL |
| Caching | Manual with `torch.save()` | Automatic Arrow format |
| Loading | Explicit methods | `load_dataset()` |
| Configuration | Class attributes | `BuilderConfig` objects |

### Xcopa Dataset Builder

**Class: `Xcopa(datasets.GeneratorBasedBuilder)`** [third_party/xcopa_data/xcopa_data.py:75-239]()

```mermaid
graph TB
    subgraph "Configuration"
        BC["XcopaConfig<br/>name=language"]
        LANGS["Languages: en, et, ht,<br/>it, id, qu, sw, zh,<br/>ta, th, tr, vi"]
    end
    
    subgraph "Split Generators"
        SG["_split_generators()"]
        TRAIN["Train split"]
        VAL["Validation split"]
        TEST["Test split"]
    end
    
    subgraph "Example Generation"
        GEN["_generate_examples()"]
        JSONL["JSONL files<br/>premise, choice1,<br/>choice2, question, label"]
        EX["Dataset examples"]
    end
    
    BC --> LANGS
    LANGS --> SG
    SG --> TRAIN
    SG --> VAL
    SG --> TEST
    TRAIN --> GEN
    VAL --> GEN
    TEST --> GEN
    JSONL --> GEN
    GEN --> EX
```

**Diagram: XCOPA Dataset Builder Architecture**

Sources: [third_party/xcopa_data/xcopa_data.py:1-239]()

**Key Features:**

1. **Multi-language Support** [third_party/xcopa_data/xcopa_data.py:55-86](): Supports 12 languages with separate configurations for each

2. **Translation Training** [third_party/xcopa_data/xcopa_data.py:123-163](): Special configurations for translated training data:
   - `translate_train_{lang}`: Single language translated training
   - `translate_train_all`: Combined multilingual training

3. **Data Schema** [third_party/xcopa_data/xcopa_data.py:94-104]():
   ```python
   {
       "premise": "The man broke his toe.",
       "choice1": "He went to the doctor.",
       "choice2": "He took a nap.",
       "question": "effect",
       "label": 0,  # Correct choice (0 or 1)
       "idx": 42,
       "changed": False
   }
   ```

4. **Split Logic** [third_party/xcopa_data/xcopa_data.py:115-189]():
   - English: train + validation splits
   - Other languages: validation + test splits
   - Translation configs: train + validation + test

### Siqa Dataset Builder

**Class: `Siqa(datasets.GeneratorBasedBuilder)`** [third_party/siqa_data/siqa_data.py:54-176]()

Similar to XCOPA but for Social IQA with 3-choice questions:

**Data Schema** [third_party/siqa_data/siqa_data.py:72-83]():
```python
{
    "context": "Tracy didn't go home that evening...",
    "answerA": "felt bored",
    "answerB": "felt very happy",
    "answerC": "felt very tired",
    "question": "How would Tracy feel afterwards?",
    "correct": "B",  # Letter A, B, or C
    "label": 1  # Converted to 0, 1, 2
}
```

**Label Conversion** [third_party/siqa_data/siqa_data.py:32-34]():
```python
LETTER2LABEL = {'A': 0, 'B': 1, 'C': 2}
```

Sources: [third_party/siqa_data/siqa_data.py:1-176]()

### Usage in Training

Both builders integrate with the training pipeline through `load_dataset()`:

[third_party/run_xcopa.py:246-251]()
```python
if data_args.task == 'xcopa':
    datasets = load_dataset("xcopa_data", data_args.train_lang)
elif data_args.task == 'siqa':
    datasets = load_dataset("siqa_data", data_args.train_lang)
```

The loaded datasets are then tokenized and formatted for multiple-choice classification [third_party/run_xcopa.py:302-337]().

## Feature Conversion Functions

### Shared Conversion Logic

Both LAReQA and Mewsli-X use similar feature conversion patterns:

```mermaid
graph TB
    EX["Example Object"]
    TOK["Tokenizer"]
    EP["encode_plus()<br/>Tokenize + pad"]
    QFEAT["Question/Mention Features<br/>input_ids, attention_mask,<br/>token_type_ids"]
    AFEAT["Answer/Entity Features<br/>input_ids, attention_mask,<br/>token_type_ids"]
    FEAT["RetrievalSquadFeatures<br/>Combines Q and A"]
    
    EX --> EP
    TOK --> EP
    EP --> QFEAT
    EP --> AFEAT
    QFEAT --> FEAT
    AFEAT --> FEAT
```

**Diagram: Dual-Encoder Feature Conversion**

Sources: [third_party/processors/lareqa.py:32-69](), [third_party/processors/mewslix.py:30-69]()

### LAReQA-Specific Conversion

[third_party/processors/lareqa.py:32-69]()

**Key aspects:**
- **Answer concatenation**: Combines sentence + paragraph text [third_party/processors/lareqa.py:51]()
- **Separate encoding**: Questions and answers encoded independently for dual-encoder architecture
- **Token limits**: 
  - `max_query_length` for questions
  - `max_answer_length` for answer contexts

### Mewsli-X-Specific Conversion

[third_party/processors/mewslix.py:30-69]()

**Key aspects:**
- **Mention preprocessing**: Uses `preprocess_mention()` to format mention in context
- **Entity preprocessing**: Uses `preprocess_entity_description()` to format entity text
- **Truncation**: Mention context already truncated to 1 sentence during preprocessing

### Multiprocessing Optimization

Both converters use `multiprocessing.Pool` for parallel processing:

[third_party/processors/lareqa.py:122-137]()
```python
threads = min(threads, cpu_count())
with Pool(threads, initializer=squad_convert_example_to_features_init, 
          initargs=(tokenizer,)) as p:
    annotate_ = partial(retrieval_squad_convert_example_to_features, ...)
    features = list(tqdm(p.imap(annotate_, examples, chunksize=32), ...))
```

This pattern enables efficient processing of large datasets by:
- Initializing tokenizer once per worker process
- Processing examples in chunks of 32
- Showing progress with tqdm

Sources: [third_party/processors/lareqa.py:77-188](), [third_party/processors/mewslix.py:77-194]()

## Sentence Breaking Utility

The LAReQA processor relies on `sb_sed.infer_sentence_breaks()` to segment paragraphs into sentences.

**Function: `infer_sentence_breaks(uni_text)`** [third_party/processors/sb_sed.py:26-49]()

```mermaid
graph LR
    TEXT["Paragraph text"]
    NORM["Normalize newlines"]
    SED["_sed_do_sentence_breaks()<br/>Regex substitutions"]
    BREAKS["Text with newlines<br/>at sentence boundaries"]
    SPANS["Generate (start, end)<br/>tuples"]
    
    TEXT --> NORM
    NORM --> SED
    SED --> BREAKS
    BREAKS --> SPANS
```

**Diagram: Sentence Breaking Pipeline**

**Approach** [third_party/processors/sb_sed.py:52-149]():
- Uses regex substitutions to insert newlines at sentence boundaries
- Handles special cases:
  - Titles and abbreviations (Mr., Dr., Prof., etc.)
  - Personal initials
  - Wiki-specific patterns (citations, ellipses)
  - Document references (Art., No., ch., etc.)
- Achieves F1 of 0.9961 on SQuAD

**Usage in LAReQA:**
[third_party/processors/lareqa.py:249]()
```python
sentence_breaks = list(infer_sentence_breaks(paragraph_text))
```

The sentence breaks are used to locate which sentence contains each answer span.

Sources: [third_party/processors/sb_sed.py:1-149]()

## Integration with Training

### LAReQA Training Integration

[third_party/run_retrieval_qa.py:323-376]() (similar code in run_retrieval_el.py)

```python
processor = RetrievalSquadProcessor()
examples = processor.get_train_examples(args.data_dir, filename=args.train_file)

features, dataset = retrieval_squad_convert_examples_to_features(
    examples=examples,
    tokenizer=tokenizer,
    max_seq_length=args.max_seq_length,
    max_query_length=args.max_query_length,
    max_answer_length=args.max_answer_length,
    is_training=True,
    return_dataset="pt",
    threads=args.threads
)
```

### Mewsli-X Training Integration

[third_party/run_retrieval_el.py:351-364]()

```python
processor = mewslix.WikiELProcessor()
examples = processor.get_dev_examples(args.data_dir, filename=args.predict_file)

features, dataset = mewslix.convert_wikipedia_examples_to_features(
    examples=examples,
    tokenizer=tokenizer,
    max_seq_length=args.max_seq_length,
    is_training=False,
    return_dataset="pt",
    threads=args.threads
)
```

### XCOPA/SIQA Training Integration

[third_party/run_xcopa.py:246-344]()

```python
datasets = load_dataset("xcopa_data", data_args.train_lang)

def preprocess_function(examples):
    # Combine premise + question as first sentence
    # Choices as second sentences
    # Tokenize all combinations
    ...

tokenized_datasets = datasets.map(
    preprocess_function,
    batched=True,
    num_proc=data_args.preprocessing_num_workers
)
```

Sources: [third_party/run_retrieval_el.py:323-376](), [third_party/run_xcopa.py:188-431]()

## Data Processor Summary Table

| Task | Processor | Input Format | Example Class | Feature Class | Key Method |
|------|-----------|--------------|---------------|---------------|------------|
| LAReQA | `RetrievalSquadProcessor` | SQuAD JSON | `RetrievalSquadExample` | `RetrievalSquadFeatures` | `retrieval_squad_convert_examples_to_features()` |
| Mewsli-X | `WikiELProcessor` | Wikipedia JSONL | `MentionEntityPair` | `RetrievalSquadFeatures` | `convert_wikipedia_examples_to_features()` |
| XCOPA | `Xcopa` (HF Builder) | JSONL | HF Dataset | Dynamic | `_generate_examples()` |
| SIQA | `Siqa` (HF Builder) | JSONL | HF Dataset | Dynamic | `_generate_examples()` |

All processors ultimately produce PyTorch `TensorDataset` objects that can be consumed by DataLoaders during training.

Sources: [third_party/processors/lareqa.py:1-408](), [third_party/processors/mewslix.py:1-240](), [third_party/xcopa_data/xcopa_data.py:1-239](), [third_party/siqa_data/siqa_data.py:1-176]()

---

# Page: LAReQA and Mewsli-X Data Structures

# LAReQA and Mewsli-X Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_eval_mewslix.sh](scripts/run_eval_mewslix.sh)
- [third_party/processors/lareqa.py](third_party/processors/lareqa.py)
- [third_party/processors/mewslix.py](third_party/processors/mewslix.py)
- [third_party/processors/sb_sed.py](third_party/processors/sb_sed.py)
- [third_party/run_retrieval_el.py](third_party/run_retrieval_el.py)
- [third_party/utils_lareqa.py](third_party/utils_lareqa.py)
- [third_party/utils_mewslix.py](third_party/utils_mewslix.py)

</details>



## Purpose and Scope

This page documents the specialized data structures used by the LAReQA (retrieval question answering) and Mewsli-X (entity linking) tasks in the XTREME benchmark. These structures manage the complex relationships between questions, answers, mentions, and entities across multiple languages.

For information about training retrieval models using these structures, see [Retrieval Model Training](#4.2). For evaluation procedures, see [Retrieval Evaluation](#5.1). For general retrieval task overview, see [Retrieval Tasks](#3.1).

## Overview

Both LAReQA and Mewsli-X are cross-lingual retrieval tasks that require specialized data structures to:
- Manage cross-lingual identifier mappings (`xling_id`) that track equivalent items across languages
- Organize questions/mentions and their candidate answers/entities
- Maintain positional indices for efficient retrieval
- Support filtering and subset operations by language

**LAReQA** adapts SQuAD-format QA data for retrieval by pairing questions with sentence-level answer candidates. **Mewsli-X** structures entity linking data with rich contextual information and entity descriptions.

```mermaid
graph TB
    subgraph LAReQA["LAReQA Data Structures"]
        Q[Question]
        C[Candidate]
        QS[QuestionSet]
        CS[CandidateSet]
    end
    
    subgraph Mewsli["Mewsli-X Data Structures"]
        M[Mention]
        E[Entity]
        CTX[Context]
        CM[ContextualMention]
        MEP[MentionEntityPair]
    end
    
    QS -->|"manages many"| Q
    CS -->|"manages many"| C
    Q -.->|"xling_id links"| C
    
    CM -->|"contains"| M
    CM -->|"contains"| CTX
    MEP -->|"pairs"| CM
    MEP -->|"with"| E
    
    style LAReQA fill:#f9f9f9
    style Mewsli fill:#f9f9f9
```

**Diagram: High-level overview of LAReQA and Mewsli-X data structure families**

Sources: [third_party/utils_lareqa.py:1-384](), [third_party/utils_mewslix.py:1-771]()

---

## LAReQA Data Structures

### Question and Candidate Classes

The core atomic units in LAReQA are `Question` and `Candidate` objects, which represent individual questions and answer candidates respectively.

```mermaid
classDiagram
    class Question {
        +str question
        +str xling_id
        +str uid
        +str language
        +np.array encoding
        +__init__(question, xling_id, lang)
        +__hash__()
        +__eq__(other)
        +__str__()
    }
    
    class Candidate {
        +str uid
        +str sentence
        +str context
        +str language
        +np.array encoding
        +__init__(sentence, context, lang, context_id, sent_pos)
        +__hash__()
        +__eq__(other)
        +__str__()
    }
    
    Question : uid = xling_id_lang
    Candidate : uid = context_id_sent_pos
```

**Diagram: Question and Candidate class structures**

**Question** ([third_party/utils_lareqa.py:5-35]()):
- `question`: The question text string
- `xling_id`: Cross-lingual identifier linking the same QA pair across languages (e.g., from original SQuAD ID)
- `uid`: Unique identifier constructed as `"{xling_id}_{lang}"`
- `language`: Language code (e.g., "en", "es", "ar")
- `encoding`: Numpy array holding the question's vector embedding (set later by encoder)

**Candidate** ([third_party/utils_lareqa.py:37-65]()):
- `uid`: Unique identifier constructed as `"{context_id}_{sent_pos}"`
- `sentence`: The candidate answer sentence text
- `context`: The full paragraph context containing the sentence
- `language`: Language code
- `encoding`: Numpy array holding the candidate's vector embedding (set later by encoder)

Both classes implement `__hash__()` and `__eq__()` for use in sets and dictionaries, with equality based on `uid`.

Sources: [third_party/utils_lareqa.py:5-65]()

### QuestionSet and CandidateSet Management

`QuestionSet` and `CandidateSet` are collection managers that maintain multiple index structures for efficient access patterns.

```mermaid
graph TB
    subgraph QS["QuestionSet"]
        QS_UID["by_uid: OrderedDict"]
        QS_LANG["by_lang: defaultdict(list)"]
        QS_XLING["by_xling_id: defaultdict(list)"]
        QS_POS["pos: dict"]
    end
    
    subgraph CS["CandidateSet"]
        CS_UID["by_uid: OrderedDict"]
        CS_LANG["by_lang: defaultdict(list)"]
        CS_XLING["by_xling_id: defaultdict(list)"]
        CS_POS["pos: dict"]
    end
    
    Q1["Question(en)"]
    Q2["Question(es)"]
    Q3["Question(ar)"]
    
    C1["Candidate(en)"]
    C2["Candidate(es)"]
    
    Q1 -->|"indexed by uid"| QS_UID
    Q1 -->|"indexed by lang"| QS_LANG
    Q1 -->|"indexed by xling_id"| QS_XLING
    Q1 -->|"position"| QS_POS
    
    Q2 -->|"same xling_id"| QS_XLING
    Q3 -->|"same xling_id"| QS_XLING
    
    C1 -->|"same xling_id"| CS_XLING
    C2 -->|"same xling_id"| CS_XLING
```

**Diagram: QuestionSet and CandidateSet index structures**

**QuestionSet** ([third_party/utils_lareqa.py:67-106]()):
- `by_uid`: OrderedDict mapping `uid → Question`, preserves insertion order
- `by_lang`: Dict mapping `language → [Questions]`, groups by language
- `by_xling_id`: Dict mapping `xling_id → [Questions]`, links cross-lingual equivalents
- `pos`: Dict mapping `Question → int`, tracks position in `by_uid` for indexing

Key methods:
- `add(question)`: Adds question to all indices
- `as_list()`: Returns ordered list of all questions
- `filter_by_langs(langs)`: Creates new QuestionSet filtered to specified languages
- `get_encodings()`: Concatenates all question encodings into matrix

**CandidateSet** ([third_party/utils_lareqa.py:108-187]()):

Similar structure to QuestionSet but with important differences:
- `add_or_retrieve_candidate(candidate)`: Returns existing candidate if `uid` already exists, otherwise adds new one
- `update_xling_id(candidate, xling_id)`: Updates the `by_xling_id` mapping for an existing candidate
- `by_xling_id_get_langs(xling_id, langs)`: Returns candidates with given `xling_id` filtered by language list, returning `None` for missing languages

The two-step process (`add_or_retrieve_candidate` + `update_xling_id`) is necessary because candidates are created from context sentences, but their `xling_id` associations are only known when processing questions.

Sources: [third_party/utils_lareqa.py:67-187]()

### LAReQA Data Loading Pipeline

```mermaid
flowchart TB
    START["SQuAD JSON files<br/>(per language)"]
    
    LOAD["load_data()<br/>utils_lareqa.py:219"]
    GEN["generate_examples()<br/>utils_lareqa.py:250"]
    
    CREATE_Q["Create Question objects<br/>with xling_id from QAS ID"]
    CREATE_C["Create Candidate objects<br/>for each sentence in context"]
    
    ADD_Q["question_set.add(question)"]
    ADD_C["candidate_set.add_or_retrieve_candidate()"]
    UPDATE_C["candidate_set.update_xling_id()<br/>for answer sentence"]
    
    ENCODE["set_encodings()<br/>utils_lareqa.py:189"]
    
    QS[("QuestionSet<br/>with encodings")]
    CS[("CandidateSet<br/>with encodings")]
    
    START --> LOAD
    LOAD --> GEN
    GEN --> CREATE_Q
    GEN --> CREATE_C
    
    CREATE_Q --> ADD_Q
    CREATE_C --> ADD_C
    ADD_C --> UPDATE_C
    
    ADD_Q --> QS
    UPDATE_C --> CS
    
    QS --> ENCODE
    CS --> ENCODE
    
    ENCODE --> QS
    ENCODE --> CS
```

**Diagram: LAReQA data loading and encoding pipeline**

The loading process ([third_party/utils_lareqa.py:219-308]()):

1. **Load SQuAD-format JSON** for each language
2. **Parse structure**: `data → passages → paragraphs → questions`
3. **Extract components**:
   - Question text and SQuAD ID (`xling_id`)
   - Answer sentence (using sentence breaks to locate containing sentence)
   - Full paragraph context
   - All sentences in the context
4. **Create objects**:
   - One `Question` per QA pair
   - Multiple `Candidate` objects per paragraph (one per sentence)
   - Link answer candidates to questions via `xling_id`
5. **Set encodings**: Call model encoders to populate `encoding` fields

Key insight: The `xling_id` comes from the original SQuAD question ID, which remains consistent across translated versions of the same question. This enables cross-lingual retrieval evaluation.

Sources: [third_party/utils_lareqa.py:189-308]()

### RetrievalSquadProcessor and Features

The data processor converts LAReQA examples into model-ready features.

```mermaid
graph LR
    RSE["RetrievalSquadExample"]
    RSF["RetrievalSquadFeatures"]
    PROC["RetrievalSquadProcessor"]
    
    JSON["SQuAD JSON"]
    
    JSON -->|"_create_examples()"| RSE
    
    RSE -->|"retrieval_squad_convert_example_to_features()"| RSF
    
    PROC -->|"get_train_examples()"| RSE
    PROC -->|"get_dev_examples()"| RSE
    
    RSF -->|"TensorDataset"| TRAIN["Training/Eval"]
```

**Diagram: LAReQA data processing flow**

**RetrievalSquadExample** ([third_party/processors/lareqa.py:313-343]()):
- `qas_id`: Question ID
- `question_text`: Question string
- `answer_text`: Answer text
- `sentence_text`: Sentence containing the answer
- `paragraph_text`: Full paragraph context
- `paragraph_id`: Unique paragraph identifier

**RetrievalSquadFeatures** ([third_party/processors/lareqa.py:345-391]()):
- `q_input_ids`, `q_attention_mask`, `q_token_type_ids`: Tokenized question
- `a_input_ids`, `a_attention_mask`, `a_token_type_ids`: Tokenized answer (sentence + paragraph)
- `qas_id`: Question ID for tracking
- `unique_id`, `example_index`: Indexing information

The conversion process ([third_party/processors/lareqa.py:32-69](), [third_party/processors/lareqa.py:77-188]()):
1. Tokenizes question with `max_query_length`
2. Concatenates sentence and paragraph (with newlines removed) and tokenizes with `max_answer_length`
3. Pads to maximum lengths
4. Creates dual-encoder compatible features for training

Sources: [third_party/processors/lareqa.py:1-408]()

---

## Mewsli-X Data Structures

### Core Building Blocks: Span and TextSpan

Mewsli-X uses a hierarchical structure starting with span annotations.

```mermaid
classDiagram
    class Span {
        +int start
        +int end
        +from_json(json_dict) Span
        +to_json() JsonDict
        +validate_offsets_relative_to_context(context)
        +locate_in(spans) Optional[int]
    }
    
    class TextSpan {
        +int start
        +int end
        +str text
        +from_context(span, context) TextSpan
        +from_elements(start, end, context) TextSpan
        +from_json(json_dict) TextSpan
        +to_json() JsonDict
        +validate_relative_to_context(context)
    }
    
    TextSpan --|> Span : extends
```

**Diagram: Span class hierarchy**

**Span** ([third_party/utils_mewslix.py:45-94]()):
- Represents `[start:end]` offsets into an external string
- Validates that `0 <= start < end`
- `locate_in(spans)`: Finds which span in a list fully contains this span

**TextSpan** ([third_party/utils_mewslix.py:96-129]()):
- Extends `Span` with the actual `text` at `[start:end]`
- `validate_relative_to_context(context)`: Ensures `text == context[start:end]`
- Factory methods for construction from context strings

These are foundational for representing mentions and sentence boundaries in text.

Sources: [third_party/utils_mewslix.py:45-129]()

### Entity Representation

```mermaid
classDiagram
    class Entity {
        +str entity_id
        +str title
        +str description
        +Tuple[Span] sentence_spans
        +str description_language
        +str description_url
        +sentences() Iterator[TextSpan]
        +validate()
        +from_json(json_dict) Entity
        +to_json() JsonDict
    }
```

**Diagram: Entity class structure**

**Entity** ([third_party/utils_mewslix.py:131-193]()):
- `entity_id`: Unique identifier (e.g., WikiData QID like "Q42")
- `title`: Entity name/title phrase
- `description`: Textual representation (typically from Wikipedia intro)
- `sentence_spans`: Sentence break annotations as `Span` objects indexing into `description`
- `sentences`: Property yielding `TextSpan` objects with actual sentence text
- `description_language`: Language code of the description
- `description_url`: Source URL (Wikipedia page)

The `sentences` property ([third_party/utils_mewslix.py:162-164]()) provides convenient access to sentence text without manual slicing.

For preprocessing, `preprocess_entity_description()` ([third_party/utils_mewslix.py:613-617]()) concatenates all sentences and normalizes whitespace.

Sources: [third_party/utils_mewslix.py:131-193](), [third_party/utils_mewslix.py:613-617]()

### Mention and Context

```mermaid
classDiagram
    class Mention {
        +str example_id
        +TextSpan mention_span
        +str entity_id
        +Optional[Dict] metadata
        +from_json(json_dict) Mention
        +to_json() JsonDict
    }
    
    class Context {
        +str document_title
        +str document_url
        +str document_id
        +str language
        +str text
        +Tuple[Span] sentence_spans
        +Optional[str] section_title
        +sentences() Iterator[TextSpan]
        +validate()
        +truncate(focus, window_size) Tuple
        +from_json(json_dict) Context
        +to_json(keep_text) JsonDict
    }
    
    Mention --> TextSpan : mention_span
    Context --> Span : sentence_spans
```

**Diagram: Mention and Context classes**

**Mention** ([third_party/utils_mewslix.py:195-230]()):
- `example_id`: Unique instance identifier
- `mention_span`: `TextSpan` denoting the mention relative to external context
- `entity_id`: ID of the mentioned entity (links to `Entity`)
- `metadata`: Optional additional information

**Context** ([third_party/utils_mewslix.py:232-362]()):
- `document_title`, `document_url`, `document_id`: Document metadata
- `language`: Language code
- `text`: Raw document text fragment
- `sentence_spans`: Sentence break annotations
- `section_title`: Optional section heading
- `sentences`: Property yielding sentence `TextSpan` objects

The `truncate(focus, window_size)` method ([third_party/utils_mewslix.py:298-361]()) is critical for context windowing:
- Takes a focus sentence index and window size
- Returns truncated context with `window_size` sentences on each side of focus
- Returns character offset and new `Context` object
- Handles edge cases (beginning/end of document) by expanding the other side

Sources: [third_party/utils_mewslix.py:195-362]()

### ContextualMention and MentionEntityPair

```mermaid
graph TB
    subgraph Composition["ContextualMention Composition"]
        CM[ContextualMention]
        M[Mention]
        CTX[Context]
        
        CM -->|contains| M
        CM -->|contains| CTX
    end
    
    subgraph Training["MentionEntityPair for Training"]
        MEP[MentionEntityPair]
        CM2[ContextualMention]
        E[Entity]
        
        MEP -->|pairs| CM2
        MEP -->|with| E
    end
    
    CM2 -.->|"same structure"| CM
```

**Diagram: ContextualMention and MentionEntityPair relationships**

**ContextualMention** ([third_party/utils_mewslix.py:419-482]()):
- Combines a `Mention` with its `Context`
- Validates that `mention.mention_span` is within `context.text`
- `truncate(window_size)`: Returns new `ContextualMention` with truncated context around the mention
  - Locates the sentence containing the mention
  - Truncates context to `window_size` sentences on each side
  - Adjusts mention span offsets accordingly
  - Returns `None` if mention crosses sentence boundaries

**MentionEntityPair** ([third_party/utils_mewslix.py:484-513]()):
- Pairs a `ContextualMention` with the `Entity` it refers to
- This is the primary training example format
- Used by `WikiELProcessor` to load training/eval data

The preprocessing pipeline ([third_party/utils_mewslix.py:562-617]()):
- `preprocess_mention(contextual_mention)`: 
  - Truncates to 1 sentence of context
  - Marks mention with `{` and `}` markers
  - Prepends mention text to prevent truncation: `"Smith: The verdict came back for { Smith }, who..."`
- `preprocess_entity_description(entity)`:
  - Concatenates all entity description sentences
  - Normalizes whitespace

Sources: [third_party/utils_mewslix.py:419-617]()

### Mewsli-X Data Structures Hierarchy

```mermaid
graph TB
    JSON["JSONL Input Files"]
    
    subgraph Atomic["Atomic Components"]
        SPAN[Span]
        TSPAN[TextSpan]
    end
    
    subgraph Complex["Complex Structures"]
        ENT[Entity]
        MENT[Mention]
        CTX[Context]
    end
    
    subgraph Composite["Composite Structures"]
        CM[ContextualMention]
        CMS[ContextualMentions]
        MEP[MentionEntityPair]
    end
    
    JSON -->|"load_jsonl()"| MEP
    
    SPAN --> TSPAN
    TSPAN --> MENT
    SPAN --> CTX
    SPAN --> ENT
    
    MENT --> CM
    CTX --> CM
    
    CM --> CMS
    CM --> MEP
    ENT --> MEP
    
    MEP -->|"wikipedia_el_convert_example_to_features()"| FEAT[RetrievalSquadFeatures]
```

**Diagram: Mewsli-X data structure hierarchy and data flow**

Sources: [third_party/utils_mewslix.py:1-771]()

---

## Data Processors and Feature Conversion

### WikiELProcessor

```mermaid
graph LR
    JSONL["wikipedia_pairs-train.jsonl<br/>wikipedia_pairs-dev.jsonl"]
    
    PROC["WikiELProcessor"]
    
    LOAD["load_jsonl()"]
    
    MEP["List[MentionEntityPair]"]
    
    CONVERT["convert_wikipedia_examples_to_features()"]
    
    PREPROC_M["preprocess_mention()"]
    PREPROC_E["preprocess_entity_description()"]
    
    TOK_M["tokenizer.encode_plus()<br/>mention context"]
    TOK_E["tokenizer.encode_plus()<br/>entity description"]
    
    FEAT["RetrievalSquadFeatures"]
    
    DATASET["TensorDataset"]
    
    JSONL --> PROC
    PROC -->|"get_train_examples()"| LOAD
    PROC -->|"get_dev_examples()"| LOAD
    LOAD --> MEP
    
    MEP --> CONVERT
    CONVERT --> PREPROC_M
    CONVERT --> PREPROC_E
    
    PREPROC_M --> TOK_M
    PREPROC_E --> TOK_E
    
    TOK_M --> FEAT
    TOK_E --> FEAT
    
    FEAT --> DATASET
```

**Diagram: WikiELProcessor data flow**

**WikiELProcessor** ([third_party/processors/mewslix.py:197-240]()):
- Loads Mewsli-X data from JSONL files
- `train_file = "wikipedia_pairs-train.jsonl"`
- `dev_file = "wikipedia_pairs-dev.jsonl"`
- Returns `List[MentionEntityPair]`

**Conversion process** ([third_party/processors/mewslix.py:30-69](), [third_party/processors/mewslix.py:77-194]()):

1. For each `MentionEntityPair`:
   - Preprocess mention: `preprocess_mention(example.contextual_mention)` → marked context string
   - Preprocess entity: `preprocess_entity_description(example.entity)` → description string
2. Tokenize both with `max_seq_length` and padding
3. Create `RetrievalSquadFeatures` with:
   - `q_*` fields: mention context (treated as "query")
   - `a_*` fields: entity description (treated as "answer")
4. Build `TensorDataset` for training

The reuse of `RetrievalSquadFeatures` ([third_party/processors/lareqa.py:345-391]()) enables code sharing between LAReQA and Mewsli-X training pipelines.

Sources: [third_party/processors/mewslix.py:1-240](), [third_party/utils_mewslix.py:562-617]()

---

## Cross-lingual ID Mapping

### LAReQA xling_id Usage

```mermaid
graph TB
    subgraph EN["English"]
        Q_EN["Question<br/>uid: squad123_en<br/>xling_id: squad123"]
        C_EN["Candidate<br/>uid: en_42_2<br/>xling_id: squad123"]
    end
    
    subgraph ES["Spanish"]
        Q_ES["Question<br/>uid: squad123_es<br/>xling_id: squad123"]
        C_ES["Candidate<br/>uid: es_89_1<br/>xling_id: squad123"]
    end
    
    subgraph AR["Arabic"]
        Q_AR["Question<br/>uid: squad123_ar<br/>xling_id: squad123"]
        C_AR["Candidate<br/>uid: ar_15_0<br/>xling_id: squad123"]
    end
    
    XLING["xling_id: squad123<br/>(from original SQuAD ID)"]
    
    Q_EN -.->|"same xling_id"| XLING
    Q_ES -.->|"same xling_id"| XLING
    Q_AR -.->|"same xling_id"| XLING
    
    C_EN -.->|"same xling_id"| XLING
    C_ES -.->|"same xling_id"| XLING
    C_AR -.->|"same xling_id"| XLING
```

**Diagram: Cross-lingual ID mapping in LAReQA**

The `xling_id` mechanism enables zero-shot cross-lingual retrieval evaluation:

1. **Data preparation**: SQuAD data is translated to multiple languages while preserving original question IDs
2. **Loading** ([third_party/utils_lareqa.py:232-243]()):
   - Parse question from each language's SQuAD file
   - Extract original SQuAD ID as `xling_id`
   - Find answer sentence using `sentence_breaks`
   - Link answer candidate to question via `update_xling_id(candidate, xling_id)`
3. **Evaluation** ([third_party/utils_lareqa.py:362-384]()):
   - For each question, retrieve its correct answers using `candidate_set.by_xling_id[q.xling_id]`
   - These are the gold answers across all languages
   - Compute retrieval metrics (mAP@k) by comparing retrieved candidates against this gold set

The key insight: A question in language X should retrieve answer candidates with the same `xling_id` in any language Y, enabling cross-lingual evaluation.

Sources: [third_party/utils_lareqa.py:17-22](), [third_party/utils_lareqa.py:232-243](), [third_party/utils_lareqa.py:362-384]()

### Mewsli-X Entity ID Mapping

```mermaid
graph TB
    subgraph Mention_Side["Mention (Any Language)"]
        M_EN["Mention in English<br/>example_id: en_001<br/>entity_id: Q42"]
        M_DE["Mention in German<br/>example_id: de_042<br/>entity_id: Q42"]
        M_JA["Mention in Japanese<br/>example_id: ja_123<br/>entity_id: Q42"]
    end
    
    subgraph Entity_Side["Entity Descriptions (Wikipedia)"]
        E_EN["Entity (English)<br/>entity_id: Q42<br/>title: Douglas Adams<br/>description_language: en"]
        E_DE["Entity (German)<br/>entity_id: Q42<br/>title: Douglas Adams<br/>description_language: de"]
        E_JA["Entity (Japanese)<br/>entity_id: Q42<br/>title: ダグラス・アダムズ<br/>description_language: ja"]
    end
    
    WD["WikiData QID: Q42<br/>(Language-independent)"]
    
    M_EN -.->|"entity_id"| WD
    M_DE -.->|"entity_id"| WD
    M_JA -.->|"entity_id"| WD
    
    E_EN -.->|"entity_id"| WD
    E_DE -.->|"entity_id"| WD
    E_JA -.->|"entity_id"| WD
```

**Diagram: Entity ID mapping in Mewsli-X**

Mewsli-X uses WikiData QIDs as language-independent entity identifiers:

1. **Mentions** ([third_party/utils_mewslix.py:195-230]()): 
   - Each mention has an `entity_id` (WikiData QID)
   - Mentions can be in any language
   - `example_id` is unique per mention instance

2. **Entities** ([third_party/utils_mewslix.py:131-193]()): 
   - Each entity has an `entity_id` (WikiData QID)
   - Entities exist in multiple language editions (different Wikipedia pages)
   - Same `entity_id` links across languages

3. **Evaluation** ([third_party/utils_mewslix.py:652-696]()):
   - For each mention, predict top-K entities
   - Gold label is the mention's `entity_id`
   - Compute MRR by finding rank of correct `entity_id` in predictions
   - Predictions can be entities from any language edition

This enables cross-lingual entity linking where mentions in language X retrieve entities described in language Y.

Sources: [third_party/utils_mewslix.py:195-230](), [third_party/utils_mewslix.py:131-193](), [third_party/utils_mewslix.py:623-696]()

---

## Integration with Training and Evaluation

### Data Flow in Training Scripts

```mermaid
flowchart TB
    subgraph LAReQA_Train["run_retrieval_qa.py"]
        LAR_LOAD["load_and_cache_examples()"]
        LAR_PROC["RetrievalSquadProcessor"]
        LAR_CONV["retrieval_squad_convert_examples_to_features()"]
        LAR_DS["TensorDataset"]
        LAR_TRAIN["train()"]
    end
    
    subgraph Mewsli_Train["run_retrieval_el.py"]
        MEW_LOAD["load_and_cache_examples()"]
        MEW_PROC["WikiELProcessor"]
        MEW_CONV["convert_wikipedia_examples_to_features()"]
        MEW_DS["TensorDataset"]
        MEW_TRAIN["train()"]
    end
    
    subgraph Model["Dual Encoder Model"]
        Q_ENC["Question/Mention Encoder"]
        A_ENC["Answer/Entity Encoder"]
        LOSS["Contrastive Loss"]
    end
    
    LAR_PROC --> LAR_CONV
    LAR_CONV --> LAR_DS
    LAR_DS --> LAR_TRAIN
    
    MEW_PROC --> MEW_CONV
    MEW_CONV --> MEW_DS
    MEW_DS --> MEW_TRAIN
    
    LAR_TRAIN --> Q_ENC
    LAR_TRAIN --> A_ENC
    
    MEW_TRAIN --> Q_ENC
    MEW_TRAIN --> A_ENC
    
    Q_ENC --> LOSS
    A_ENC --> LOSS
```

**Diagram: Training data flow for LAReQA and Mewsli-X**

Both training scripts follow the same pattern:

1. **Load examples**: Processor loads raw data into example objects
2. **Convert to features**: Tokenize and create `RetrievalSquadFeatures`
3. **Build dataset**: Convert to `TensorDataset` with separate query and answer tensors
4. **Train**: Feed to dual-encoder model with contrastive learning

Input tensors ([third_party/run_retrieval_el.py:185-192]()):
- `q_input_ids`, `q_attention_mask`, `q_token_type_ids`: Question/mention
- `a_input_ids`, `a_attention_mask`, `a_token_type_ids`: Answer/entity

This unified structure allows sharing model architectures and training code between tasks.

Sources: [third_party/run_retrieval_el.py:323-377](), [third_party/processors/lareqa.py:77-188](), [third_party/processors/mewslix.py:77-194]()

### Data Flow in Evaluation

```mermaid
flowchart TB
    MODEL["Trained Retrieval Model"]
    
    subgraph LAReQA_Eval["LAReQA Evaluation"]
        LAR_LOAD["load_data()<br/>Load SQuAD per language"]
        LAR_QS[QuestionSet]
        LAR_CS[CandidateSet]
        LAR_ENC["set_encodings()<br/>Encode questions & candidates"]
        LAR_SIM["Compute similarity matrix<br/>questions × candidates"]
        LAR_RANK["Rank candidates per question"]
        LAR_MAP["mean_avg_prec_at_k()<br/>Compute mAP@20"]
    end
    
    subgraph Mewsli_Eval["Mewsli-X Evaluation"]
        MEW_MENT["Load mentions from test set"]
        MEW_ENT["Load entity catalog"]
        MEW_ENC_M["Encode mentions"]
        MEW_ENC_E["Encode entities"]
        MEW_FAISS["FAISS KNN search<br/>Find top-K entities"]
        MEW_MRR["mean_reciprocal_rank()<br/>Compute MRR@20"]
    end
    
    MODEL --> LAR_ENC
    MODEL --> MEW_ENC_M
    MODEL --> MEW_ENC_E
    
    LAR_LOAD --> LAR_QS
    LAR_LOAD --> LAR_CS
    LAR_QS --> LAR_ENC
    LAR_CS --> LAR_ENC
    LAR_ENC --> LAR_SIM
    LAR_SIM --> LAR_RANK
    LAR_RANK --> LAR_MAP
    
    MEW_MENT --> MEW_ENC_M
    MEW_ENT --> MEW_ENC_E
    MEW_ENC_M --> MEW_FAISS
    MEW_ENC_E --> MEW_FAISS
    MEW_FAISS --> MEW_MRR
```

**Diagram: Evaluation data flow for LAReQA and Mewsli-X**

**LAReQA evaluation** ([third_party/utils_lareqa.py:219-248](), [third_party/utils_lareqa.py:362-384]()):
1. Load data into `QuestionSet` and `CandidateSet`
2. Encode all questions and candidates using trained model
3. Compute dot product similarity: `question_vec · candidate_matrix.T`
4. For each question, rank all candidates by similarity
5. Identify correct candidates via `candidate_set.by_xling_id[q.xling_id]`
6. Compute mAP@20 using `average_precision_at_k()`

**Mewsli-X evaluation** ([scripts/run_eval_mewslix.sh:1-65]()):
1. Load mentions and entities
2. Encode mentions and entities using trained model
3. Build FAISS index for entity embeddings
4. For each mention, retrieve top-K nearest entities via FAISS
5. Compute MRR@20 using `mean_reciprocal_rank()` ([third_party/utils_mewslix.py:623-649]())

Both use cosine similarity (or dot product for normalized embeddings) as the distance metric.

Sources: [third_party/utils_lareqa.py:362-384](), [third_party/utils_mewslix.py:623-696](), [scripts/run_eval_mewslix.sh:53-64]()

---

## Summary Table

| Aspect | LAReQA | Mewsli-X |
|--------|--------|----------|
| **Core atomic classes** | `Question`, `Candidate` | `Mention`, `Entity`, `Context` |
| **Collection managers** | `QuestionSet`, `CandidateSet` | N/A (flat lists) |
| **Training format** | `RetrievalSquadExample` | `MentionEntityPair` |
| **Feature format** | `RetrievalSquadFeatures` | `RetrievalSquadFeatures` (reused) |
| **Data processor** | `RetrievalSquadProcessor` | `WikiELProcessor` |
| **Cross-lingual ID** | `xling_id` (SQuAD ID) | `entity_id` (WikiData QID) |
| **Query representation** | Question text | Mention + context (marked) |
| **Candidate representation** | Sentence + paragraph | Entity description |
| **Evaluation metric** | mAP@20 | MRR@20 |
| **Data format** | SQuAD JSON | JSONL |
| **Training script** | `run_retrieval_qa.py` | `run_retrieval_el.py` |

Sources: [third_party/utils_lareqa.py:1-384](), [third_party/utils_mewslix.py:1-771](), [third_party/processors/lareqa.py:1-408](), [third_party/processors/mewslix.py:1-240]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multichecklist/__init__.py](multichecklist/__init__.py)
- [multichecklist/checklist_templates.tsv](multichecklist/checklist_templates.tsv)
- [scripts/train_xcopa.sh](scripts/train_xcopa.sh)
- [third_party/run_xcopa.py](third_party/run_xcopa.py)
- [third_party/siqa_data/siqa_data.py](third_party/siqa_data/siqa_data.py)
- [third_party/xcopa_data/xcopa_data.py](third_party/xcopa_data/xcopa_data.py)

</details>



This section covers specialized components and advanced usage patterns in the XTREME benchmark that go beyond standard fine-tuning workflows. It documents the multi-stage training pipeline for XCOPA (a causal reasoning task requiring transfer learning from related datasets) and the multichecklist template system for comprehensive multilingual model evaluation.

For standard training workflows, see [Standard Fine-tuning](#4.3). For task-specific details on XCOPA, see [Classification Tasks](#3.3).

---

## Multi-Stage Training (XCOPA Pipeline)

XCOPA (Cross-lingual Choice of Plausible Alternatives) uses a unique three-stage training approach to overcome data scarcity. Unlike other XTREME tasks that train directly on English task data, XCOPA first pre-trains on Social IQa (a related but larger English commonsense reasoning dataset), then fine-tunes on English COPA, and finally evaluates on multilingual XCOPA test sets. This transfer learning strategy improves zero-shot cross-lingual performance on the target task.

### Training Pipeline Architecture

```mermaid
graph TB
    subgraph Stage1["Stage 1: SIQA Pre-training"]
        SIQA_DATA["Social IQa Dataset<br/>socialIQa_v1.4_trn.jsonl<br/>33,410 examples<br/>3-way multiple choice"]
        SIQA_LOADER["load_dataset('siqa_data', 'en')"]
        SIQA_TRAIN["run_xcopa.py<br/>task='siqa'<br/>3 answer choices"]
        SIQA_MODEL["Model Checkpoint<br/>outputs/siqa/MODEL-LR-epoch-MaxLen/"]
    end
    
    subgraph Stage2["Stage 2: English COPA Fine-tuning"]
        COPA_DATA["English COPA<br/>train-en.jsonl<br/>400 examples<br/>2-way multiple choice"]
        COPA_LOADER["load_dataset('xcopa_data', 'en')"]
        COPA_TRAIN["run_xcopa.py<br/>task='xcopa'<br/>train_lang='en'<br/>2 answer choices"]
        COPA_MODEL["Model Checkpoint<br/>outputs/xcopa/MODEL-LR-epoch-MaxLen/"]
    end
    
    subgraph Stage3["Stage 3: Multilingual Prediction"]
        XCOPA_TEST["XCOPA Test Sets<br/>test-{lang}.jsonl<br/>11 languages<br/>500 examples each"]
        XCOPA_LOADER["load_dataset('xcopa_data', lang)"]
        XCOPA_PRED["run_xcopa.py<br/>do_predict<br/>predict_langs='et,ht,id,...'"]
        PREDICTIONS["test-{lang}.jsonl<br/>Predictions per language"]
    end
    
    SIQA_DATA --> SIQA_LOADER
    SIQA_LOADER --> SIQA_TRAIN
    SIQA_TRAIN --> SIQA_MODEL
    
    SIQA_MODEL -->|"model_name_or_path"| COPA_TRAIN
    COPA_DATA --> COPA_LOADER
    COPA_LOADER --> COPA_TRAIN
    COPA_TRAIN --> COPA_MODEL
    
    COPA_MODEL -->|"model_name_or_path"| XCOPA_PRED
    XCOPA_TEST --> XCOPA_LOADER
    XCOPA_LOADER --> XCOPA_PRED
    XCOPA_PRED --> PREDICTIONS
```

**Sources:** [scripts/train_xcopa.sh:56-115](), [third_party/run_xcopa.py:246-251]()

### Dataset Builder Configurations

Both SIQA and XCOPA use HuggingFace `datasets` library builders with multiple configurations to support various training scenarios:

| Configuration | Dataset | Purpose | Data Source |
|--------------|---------|---------|-------------|
| `en` | siqa_data | Standard English SIQA training | `download/siqa/socialIQa_v1.4_trn.jsonl` |
| `en` | xcopa_data | English COPA training + validation | `download/xcopa/train-en.jsonl`, `val-en.jsonl` |
| `{lang}` | xcopa_data | Monolingual test (11 langs) | `download/xcopa/test-{lang}.jsonl` |
| `translate_train_{lang}` | siqa_data | Machine-translated SIQA per language | `download/siqa_translate_train/socialIQa_v1.4_{lang}_translate_train.jsonl` |
| `translate_train_{lang}` | xcopa_data | Machine-translated COPA per language | `download/xcopa_translate_train/xcopa_{lang}_translate_train.jsonl` |
| `translate_train_all` | siqa_data | Combined translated SIQA (all langs) | Multiple translated files + English |
| `translate_train_all` | xcopa_data | Combined translated COPA (all langs) | Multiple translated files + English |

The `translate_train_*` configurations support translate-train approaches where models train on machine-translated data in target languages. The repository includes infrastructure for this but the standard XCOPA training uses English-only training.

**Sources:** [third_party/siqa_data/siqa_data.py:58-64](), [third_party/xcopa_data/xcopa_data.py:80-86]()

### Data Format and Preprocessing

```mermaid
graph LR
    subgraph SIQA["Social IQa Format"]
        SIQA_RAW["context: string<br/>question: string<br/>answerA: string<br/>answerB: string<br/>answerC: string<br/>correct: 'A'|'B'|'C'"]
        SIQA_PROC["Input: context + question<br/>Choices: [answerA, answerB, answerC]<br/>Label: 0|1|2"]
    end
    
    subgraph COPA["COPA/XCOPA Format"]
        COPA_RAW["premise: string<br/>question: 'cause'|'effect'<br/>choice1: string<br/>choice2: string<br/>label: 0|1"]
        COPA_PROC["Input: premise + 'What was the {question}?'<br/>Choices: [choice1, choice2]<br/>Label: 0|1"]
    end
    
    SIQA_RAW -->|"preprocess_function"| SIQA_PROC
    COPA_RAW -->|"preprocess_function"| COPA_PROC
    
    SIQA_PROC --> TOKENIZER["Tokenizer<br/>Flatten choices<br/>Create input_ids for each choice<br/>Un-flatten into batch"]
    COPA_PROC --> TOKENIZER
    
    TOKENIZER --> MODEL["AutoModelForMultipleChoice<br/>Computes logits per choice<br/>Returns classification scores"]
```

The preprocessing function in [third_party/run_xcopa.py:302-337]() handles task-specific formatting:

- **SIQA**: Combines `context` and `question` fields as the first sentence, uses `answerA/B/C` as three choices
- **XCOPA**: Combines `premise` and expanded `question` (e.g., "What was the cause?") as the first sentence, uses `choice1/2` as two choices

Both tasks tokenize each choice separately, then reshape from flattened format `[batch_size * num_choices]` back to `[batch_size, num_choices, seq_length]` for the model.

**Sources:** [third_party/run_xcopa.py:288-337](), [third_party/siqa_data/siqa_data.py:153-175]()

### Stage Execution Flow

```mermaid
sequenceDiagram
    participant Script as train_xcopa.sh
    participant SIQA as run_xcopa.py<br/>(SIQA)
    participant COPA as run_xcopa.py<br/>(COPA)
    participant Predict as run_xcopa.py<br/>(Predict)
    
    Note over Script: Stage 1: SIQA Pre-training
    Script->>SIQA: task=siqa<br/>train_lang=en<br/>do_train=True
    SIQA->>SIQA: Load siqa_data builder
    SIQA->>SIQA: Train on 33K examples<br/>3-way classification
    SIQA-->>Script: Save to outputs/siqa/
    
    Note over Script: Stage 2: English COPA
    Script->>COPA: task=xcopa<br/>train_lang=en<br/>model_name_or_path=outputs/siqa/<br/>do_train=True
    COPA->>COPA: Load from SIQA checkpoint
    COPA->>COPA: Fine-tune on 400 examples<br/>2-way classification
    COPA-->>Script: Save to outputs/xcopa/
    
    Note over Script: Stage 3: Multilingual Test
    Script->>Predict: task=xcopa<br/>model_name_or_path=outputs/xcopa/<br/>predict_langs=et,ht,id,...<br/>do_predict=True
    loop For each language
        Predict->>Predict: Load test-{lang}.jsonl
        Predict->>Predict: Generate predictions
        Predict-->>Script: Save test-{lang}.jsonl
    end
```

The shell script [scripts/train_xcopa.sh:56-115]() orchestrates all three stages:

1. **Lines 56-76**: Trains on SIQA with `--do_train --do_eval --do_predict` (though predict is unused)
2. **Lines 78-100**: Loads SIQA checkpoint, trains on English COPA with same flags
3. **Lines 105-115**: Loads COPA checkpoint, runs prediction-only on 11 XCOPA test languages

Key implementation details:
- `checkpoint = None` at line 378 ensures training starts from step 0 even when loading a pretrained model
- `--tokenizer_name ${MODEL}` at line 89 prevents tokenizer loading issues with XLM-R
- Hyperparameters adjusted by model size (lines 44-54): larger models use smaller batch size with higher gradient accumulation

**Sources:** [scripts/train_xcopa.sh:44-115](), [third_party/run_xcopa.py:371-429]()

### Transfer Learning Rationale

The multi-stage approach addresses several challenges:

1. **Data scarcity**: English COPA has only 400 training examples, too few for robust model training
2. **Task similarity**: Social IQa tests commonsense reasoning about social situations, similar to COPA's causal reasoning
3. **Domain adaptation**: Pre-training on 33K SIQA examples provides a stronger initialization than raw multilingual encoder
4. **Answer choice mismatch**: SIQA uses 3-way classification while COPA uses 2-way, but the final layer adapts during stage 2

This strategy is task-specific to XCOPA. Other XTREME classification tasks (XNLI, PAWS-X) train directly on their English data without intermediate pre-training stages.

**Sources:** [third_party/run_xcopa.py:16-17](), [scripts/train_xcopa.sh:1-20]()

---

## Checklist Templates

The `multichecklist` directory contains a linguistic template system for systematically evaluating model capabilities across 100+ languages. This component is separate from the core XTREME benchmark tasks but provides infrastructure for checklist-style behavioral testing of multilingual models.

### Template File Structure

The template system consists of a single TSV file [multichecklist/checklist_templates.tsv:1-61]() with the following structure:

```mermaid
graph TB
    subgraph TSV["checklist_templates.tsv Structure"]
        HEADER["Row 1: Header<br/>Field | en | af | my | et | ... (100+ langs)"]
        
        subgraph Template1["Template 1: Comparatives"]
            T1_NAME["Name: A is COMP than B"]
            T1_CAP["Capability: Vocabulary"]
            T1_CONTEXT["Context: {first_name} is {adj[0]} than {first_name1}"]
            T1_Q1["Question: Who is less {adj[1]}?"]
            T1_A1["Answer: {first_name1}"]
            T1_Q2["Question: Who is {adj[0]}?"]
            T1_A2["Answer: {first_name}"]
            T1_ADJ["adj: older/old, smarter/smart, ..."]
        end
        
        subgraph Template2["Template 2: Intensifiers"]
            T2_NAME["Name: Intensifiers and reducers"]
            T2_CAP["Capability: Vocabulary"]
            T2_CONTEXT["Context: {first_name} is {very} {s}...<br/>Multiple context variations"]
            T2_Q["Question: Who is most {s}...?"]
            T2_A["Answer: {first_name}"]
            T2_STATE["state: excited, enthusiastic, ..."]
            T2_VERY["very: very, extremely, ..."]
            T2_SOMEWHAT["somewhat: somewhat, kinda, ..."]
        end
    end
    
    HEADER --> T1_NAME
    T1_NAME --> T1_CAP
    T1_CAP --> T1_CONTEXT
    T1_CONTEXT --> T1_Q1
    T1_Q1 --> T1_A1
    T1_A1 --> T1_Q2
    T1_Q2 --> T1_A2
    T1_A2 --> T1_ADJ
    
    T1_ADJ --> T2_NAME
    T2_NAME --> T2_CAP
    T2_CAP --> T2_CONTEXT
    T2_CONTEXT --> T2_Q
    T2_Q --> T2_A
    T2_A --> T2_STATE
    T2_STATE --> T2_VERY
    T2_VERY --> T2_SOMEWHAT
```

**Sources:** [multichecklist/checklist_templates.tsv:1-61]()

### Language Coverage

The templates support 100+ languages across diverse language families:

| Language Family | Examples | Column Format |
|----------------|----------|---------------|
| Indo-European | en, es, fr, de, pt, ru, hi, bn, pa, mr, gu | Direct translations |
| Afro-Asiatic | ar, ha | Right-to-left script support |
| Sino-Tibetan | zh, my | Logographic and syllabic |
| Austronesian | id, tl, ms, jv | Southeast Asian languages |
| Niger-Congo | sw, yo, wo | African languages |
| Turkic | tr, az, kk | Turkic family |
| Japonic | ja | Unique Japanese structure |
| Koreanic | ko | Korean-specific formatting |
| Dravidian | ta, te, ml | South Indian languages |
| Uralic | fi, et, hu | Finno-Ugric group |
| Quechuan | qu | Indigenous American |
| Other | th, ka, vi, ht, eu, fa | Diverse isolates and families |

Many languages include variant columns with placeholders (e.g., `de`, `de-placeholders`) to specify which lexical items can take the same template structure.

**Sources:** [multichecklist/checklist_templates.tsv:1]()

### Template Types and Capabilities

**Template 1: Comparative Adjectives** (rows 2-28)

Tests understanding of comparative constructions and basic vocabulary:

- **Capability Tested**: Vocabulary (adjective understanding)
- **Context Pattern**: `{first_name} is {adj[0]} than {first_name1}`
- **Example**: "Alice is older than Bob. Who is less old? / Who is older?"
- **Adjectives Covered**: 18 antonym pairs (older/younger, taller/shorter, stronger/weaker, etc.)
- **Languages**: Full translations for 100+ languages with some requiring multiple placeholder columns

Each adjective row includes both the comparative form and base form across all languages, with some languages having multiple valid translations (indicated by placeholder columns).

**Template 2: Intensifiers and Reducers** (rows 30-61)

Tests understanding of degree modifiers and their impact on meaning:

- **Capability Tested**: Vocabulary (intensifier/reducer semantics)
- **Context Patterns**: Multiple variations comparing two people's attitudes toward a project
  - `{first_name} is {very} {s} about the project. {first_name1} is {s} about the project.`
  - `{first_name} is {s} about the project. {first_name1} is {somewhat} {s} about the project.`
- **Questions**: "Who is most {s} about the project?" / "Who is least {s} about the project?"
- **States Covered**: 20 emotional/attitudinal states (excited, optimistic, cautious, skeptical, etc.)
- **Modifiers**: 
  - Intensifiers: `very`, `extremely`, `super` (language-specific)
  - Reducers: `somewhat`, `kinda`, `a little` (language-specific)

**Sources:** [multichecklist/checklist_templates.tsv:2-61]()

### Placeholder System

Templates use curly-brace placeholders that should be filled programmatically:

| Placeholder | Purpose | Example Values |
|------------|---------|----------------|
| `{first_name}` | Person identifier | Alice, John, María |
| `{first_name1}` | Second person | Bob, Jane, José |
| `{adj[0]}` | Comparative adjective | older, smarter, taller |
| `{adj[1]}` | Base adjective | old, smart, tall |
| `{s}` | State/attitude | excited, cautious, optimistic |
| `{very}` | Intensifier | very, extremely, super |
| `{somewhat}` | Reducer | somewhat, kinda, a little |

Some languages include placeholder columns (e.g., columns with names like `de-placeholders`) that specify which lexical items can be substituted. For example, German has separate placeholder columns listing which adjectives work with specific prepositions ("über", "wegen", "für").

**Sources:** [multichecklist/checklist_templates.tsv:4-60]()

### Template Usage Pattern

```mermaid
graph LR
    TSV["checklist_templates.tsv"] --> PARSER["Template Parser<br/>(not included in repo)"]
    
    PARSER --> INSTANTIATE["Template Instantiation<br/>Fill placeholders with<br/>language-specific values"]
    
    INSTANTIATE --> EXAMPLES["Test Examples<br/>Context: Alice is older than Bob<br/>Question: Who is younger?<br/>Answer: Bob"]
    
    EXAMPLES --> MODEL["Model Evaluation<br/>Measure accuracy per<br/>template × language"]
    
    MODEL --> REPORT["Capability Report<br/>Vocabulary: 85%<br/>Intensifiers: 78%<br/>Per-language breakdown"]
```

The template system enables:
1. **Systematic testing**: Generate comparable test cases across all languages
2. **Capability analysis**: Measure performance by linguistic capability (not just overall accuracy)
3. **Minimal effort extension**: Add new languages by translating template rows
4. **Diagnostic evaluation**: Identify specific failure patterns (e.g., struggles with intensifiers in Romance languages)

The actual instantiation and evaluation code is not included in the XTREME repository. The TSV file serves as a linguistic resource that other projects can use to generate checklist-style tests.

**Sources:** [multichecklist/checklist_templates.tsv:1-61](), [multichecklist/__init__.py:1-15]()

### Design Rationale

The checklist approach complements the standard XTREME benchmark tasks:

- **XTREME tasks** (XNLI, MLQA, etc.) measure end-to-end performance on realistic language understanding problems
- **Checklist templates** provide fine-grained diagnostic tests for specific linguistic phenomena

By separating these two evaluation modes, the repository supports both:
1. Overall benchmark scoring for model comparison
2. Detailed capability analysis for model debugging and understanding

The extensive language coverage (100+ languages) exceeds the 40 languages in core XTREME tasks, making this resource valuable for low-resource language research beyond the benchmark's official scope.

**Sources:** [multichecklist/checklist_templates.tsv:1-28]()

---

# Page: Multi-stage Training (XCOPA Pipeline)

# Multi-stage Training (XCOPA Pipeline)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/train_xcopa.sh](scripts/train_xcopa.sh)
- [third_party/run_xcopa.py](third_party/run_xcopa.py)
- [third_party/siqa_data/siqa_data.py](third_party/siqa_data/siqa_data.py)
- [third_party/xcopa_data/xcopa_data.py](third_party/xcopa_data/xcopa_data.py)

</details>



## Purpose and Scope

This document explains the three-stage training pipeline for the XCOPA (Cross-lingual Choice of Plausible Alternatives) task, which uses transfer learning to improve cross-lingual commonsense reasoning. The pipeline pre-trains on Social IQa (SIQA), fine-tunes on English COPA, and evaluates on multilingual XCOPA test sets. For general classification task training approaches, see [Standard Fine-tuning](#4.3). For XCOPA evaluation metrics, see [Classification Tasks](#3.3).

## Overview

The XCOPA pipeline implements a multi-stage transfer learning strategy to maximize zero-shot cross-lingual performance on causal reasoning tasks. Rather than training directly on the limited English COPA training data (400 examples), the pipeline first trains on the larger Social IQa dataset (~33k examples) before fine-tuning on COPA and transferring to 11 target languages.

### Training Stages

| Stage | Task | Purpose | Data Size | Languages |
|-------|------|---------|-----------|-----------|
| 1 | SIQA | Commonsense reasoning pre-training | ~33,000 examples | English only |
| 2 | COPA | Task-specific adaptation | ~400 examples | English only |
| 3 | XCOPA | Multilingual evaluation | ~500 examples per language | 11 languages |

Sources: [scripts/train_xcopa.sh:16-116]()

## Pipeline Architecture

### Stage Flow Diagram

```mermaid
flowchart TD
    PretrainedModel["Pretrained Multilingual Model<br/>(bert-base-multilingual-cased,<br/>xlm-roberta-base, etc.)"]
    
    SIQA_DATA["SIQA Dataset<br/>socialIQa_v1.4_trn.jsonl<br/>~33k training examples<br/>3-way multiple choice"]
    
    COPA_DATA["English COPA Dataset<br/>train-en.jsonl<br/>~400 training examples<br/>2-way multiple choice"]
    
    XCOPA_DATA["Multilingual XCOPA Test Sets<br/>test-{lang}.jsonl<br/>11 languages<br/>et,ht,id,it,qu,sw,ta,th,tr,vi,zh"]
    
    Stage1["Stage 1: SIQA Training<br/>run_xcopa.py --task siqa<br/>learning_rate=2e-5<br/>epochs=5"]
    
    Stage2["Stage 2: COPA Fine-tuning<br/>run_xcopa.py --task xcopa<br/>--train_lang en<br/>learning_rate=2e-5<br/>epochs=5"]
    
    Stage3["Stage 3: Multilingual Prediction<br/>run_xcopa.py --do_predict<br/>--predict_langs {langs}<br/>Zero-shot transfer"]
    
    SIQA_MODEL["SIQA-trained Model<br/>outputs/siqa/MODEL-*/<br/>checkpoint"]
    
    COPA_MODEL["COPA-tuned Model<br/>outputs/xcopa/MODEL-*/<br/>final checkpoint"]
    
    PREDICTIONS["Predictions<br/>test-{lang}.jsonl<br/>for each target language"]
    
    PretrainedModel --> Stage1
    SIQA_DATA --> Stage1
    Stage1 --> SIQA_MODEL
    
    SIQA_MODEL --> Stage2
    COPA_DATA --> Stage2
    Stage2 --> COPA_MODEL
    
    COPA_MODEL --> Stage3
    XCOPA_DATA --> Stage3
    Stage3 --> PREDICTIONS
```

Sources: [scripts/train_xcopa.sh:56-115](), [third_party/run_xcopa.py:188-431]()

## Stage 1: SIQA Pre-training

The first stage trains on the Social IQa dataset to build commonsense reasoning capabilities. SIQA is a 3-way multiple-choice task about social interactions and emotional reasoning.

### SIQA Task Format

SIQA examples consist of a context, a question, and three answer choices (A, B, C). The data structure defined in [third_party/siqa_data/siqa_data.py:72-82]() includes:

- **context**: Description of a social situation
- **question**: Question about the situation
- **answerA/B/C**: Three possible answer choices
- **correct**: The correct answer label ('A', 'B', or 'C')
- **label**: Integer label (0, 1, or 2)

### SIQA Data Loading

The SIQA dataset builder supports multiple configurations:

```mermaid
graph TB
    SiqaBuilder["Siqa Dataset Builder<br/>siqa_data.py:54-175"]
    
    ConfigEn["Config: 'en'<br/>Standard English training"]
    ConfigTransLang["Config: 'translate_train_{lang}'<br/>Per-language translated data"]
    ConfigTransAll["Config: 'translate_train_all'<br/>All languages combined"]
    
    EnData["English SIQA<br/>socialIQa_v1.4_trn.jsonl<br/>socialIQa_v1.4_dev.jsonl"]
    TransData["Translated SIQA<br/>siqa_translate_train/<br/>socialIQa_v1.4_{lang}_translate_train.jsonl"]
    
    SiqaBuilder --> ConfigEn
    SiqaBuilder --> ConfigTransLang
    SiqaBuilder --> ConfigTransAll
    
    ConfigEn --> EnData
    ConfigTransLang --> TransData
    ConfigTransAll --> TransData
    ConfigTransAll --> EnData
```

Sources: [third_party/siqa_data/siqa_data.py:41-151]()

### Stage 1 Execution

The SIQA training stage is executed by [scripts/train_xcopa.sh:56-75]():

```bash
TASK=siqa
SIQA_SAVE_DIR="$OUT_DIR/$TASK/${MODEL}-LR${LR}-epoch${EPOCH}-MaxLen${MAXL}/"

python third_party/run_xcopa.py \
  --task ${TASK} \
  --model_name_or_path $MODEL \
  --output_dir $SIQA_SAVE_DIR/ \
  --do_train \
  --do_eval \
  --do_predict \
  --gradient_accumulation_steps $GRAD_ACC \
  --per_gpu_train_batch_size $BATCH_SIZE \
  --learning_rate $LR \
  --max_seq_length $MAXL \
  --num_train_epochs $EPOCH
```

The model checkpoint is saved to `outputs/siqa/${MODEL}-LR${LR}-epoch${EPOCH}-MaxLen${MAXL}/` and serves as the initialization for Stage 2.

Sources: [scripts/train_xcopa.sh:56-75]()

## Stage 2: COPA Fine-tuning

The second stage fine-tunes the SIQA-trained model on English COPA data to adapt to the causal reasoning task format.

### XCOPA/COPA Task Format

XCOPA uses a 2-way multiple-choice format where each example consists of:

- **premise**: A statement describing a situation
- **question**: Either "cause" or "effect"
- **choice1**: First possible answer
- **choice2**: Second possible answer
- **label**: Correct answer (0 or 1)

The data structure is defined in [third_party/xcopa_data/xcopa_data.py:94-104]().

### XCOPA Dataset Configurations

The XCOPA dataset builder supports multiple training configurations:

```mermaid
graph TB
    XcopaBuilder["Xcopa Dataset Builder<br/>xcopa_data.py:75-217"]
    
    LangConfigs["Language Configs<br/>en, et, ht, id, it, qu,<br/>sw, ta, th, tr, vi, zh"]
    
    TransTrainLang["translate_train_{lang}<br/>Single language<br/>translated training"]
    
    TransTrainAll["translate_train_all<br/>All languages combined<br/>for training"]
    
    XcopaRaw["Raw XCOPA Data<br/>download/xcopa/<br/>train-en.jsonl<br/>val-en.jsonl<br/>test-{lang}.jsonl"]
    
    XcopaTrans["Translated XCOPA<br/>download/xcopa_translate_train/<br/>xcopa_{lang}_translate_train.jsonl"]
    
    XcopaBuilder --> LangConfigs
    XcopaBuilder --> TransTrainLang
    XcopaBuilder --> TransTrainAll
    
    LangConfigs --> XcopaRaw
    TransTrainLang --> XcopaTrans
    TransTrainAll --> XcopaTrans
    TransTrainAll --> XcopaRaw
```

Sources: [third_party/xcopa_data/xcopa_data.py:80-189]()

### Task-Specific Input Formatting

The `run_xcopa.py` script handles both SIQA and XCOPA tasks with different input formats defined in [third_party/run_xcopa.py:288-297]():

- **XCOPA**: `"{premise} What was the {question}?"` + choice
- **SIQA**: `"{context} {question}"` + answer choice

The preprocessing function at [third_party/run_xcopa.py:302-337]() tokenizes these formatted inputs.

### Stage 2 Execution

The COPA fine-tuning stage loads the SIQA checkpoint and continues training on English COPA:

```bash
TASK=xcopa
XCOPA_SAVE_DIR="$OUT_DIR/$TASK/${MODEL}-LR${LR}-epoch${EPOCH}-MaxLen${MAXL}/"

python third_party/run_xcopa.py \
  --task ${TASK} \
  --train_lang en \
  --tokenizer_name ${MODEL} \
  --predict_langs ${langs} \
  --model_name_or_path ${SIQA_SAVE_DIR} \
  --output_dir $XCOPA_SAVE_DIR/ \
  --do_train \
  --do_eval \
  --gradient_accumulation_steps $GRAD_ACC \
  --per_gpu_train_batch_size $BATCH_SIZE \
  --learning_rate $LR \
  --max_seq_length $MAXL \
  --num_train_epochs $EPOCH
```

Key parameters:
- `--model_name_or_path ${SIQA_SAVE_DIR}`: Loads SIQA checkpoint
- `--train_lang en`: Uses English COPA training data
- `--tokenizer_name ${MODEL}`: Uses original tokenizer (avoids XLM-R loading issues)

Sources: [scripts/train_xcopa.sh:77-100]()

## Stage 3: Multilingual Prediction

The final stage generates predictions on XCOPA test sets across 11 languages using zero-shot transfer.

### Zero-shot Transfer Architecture

```mermaid
flowchart LR
    COPAModel["COPA-tuned Model<br/>outputs/xcopa/MODEL-*/"]
    
    subgraph "Prediction Loop"
        direction TB
        LoadLang["For each language:<br/>et, ht, id, it, qu,<br/>sw, ta, th, tr, vi, zh"]
        LoadData["load_dataset('xcopa_data', lang)<br/>Load test split"]
        Tokenize["tokenized_datasets.map(<br/>preprocess_function)"]
        Predict["trainer.predict(eval_dataset)"]
    end
    
    Outputs["Predictions Output<br/>test-{lang}.jsonl<br/>{'label': 0 or 1}"]
    
    COPAModel --> LoadLang
    LoadLang --> LoadData
    LoadData --> Tokenize
    Tokenize --> Predict
    Predict --> Outputs
```

Sources: [third_party/run_xcopa.py:408-429](), [scripts/train_xcopa.sh:102-115]()

### Prediction Implementation

The prediction loop in [third_party/run_xcopa.py:408-429]() iterates over target languages:

```python
if data_args.predict_langs is not None and training_args.do_predict:
    predict_langs = data_args.predict_langs.split(',')
    for lang in predict_langs:
        datasets = load_dataset("xcopa_data", lang)
        tokenized_datasets = datasets.map(preprocess_function, batched=True, ...)
        eval_dataset = tokenized_datasets["test"]
        
        results = trainer.predict(eval_dataset)
        predictions = np.argmax(results[0], 1)
        
        # Write predictions to file
        output_pred_file = os.path.join(training_args.output_dir, f"test-{lang}.jsonl")
        with open(output_pred_file, 'w') as f:
            for pred in predictions:
                json_str = json.dumps({'label': int(pred)})
                f.write(json_str + '\n')
```

Each prediction file contains one JSON object per line with the predicted label (0 or 1).

Sources: [third_party/run_xcopa.py:408-429]()

### Stage 3 Execution

The prediction stage is run separately to ensure proper checkpoint loading:

```bash
python third_party/run_xcopa.py \
  --task ${TASK} \
  --train_lang en \
  --predict_langs ${langs} \
  --tokenizer_name ${MODEL} \
  --model_name_or_path ${XCOPA_SAVE_DIR} \
  --output_dir $XCOPA_SAVE_DIR/xcopa/ \
  --do_predict \
  --overwrite_output_dir
```

This generates prediction files at: `outputs/xcopa/MODEL-*/xcopa/test-{lang}.jsonl`

Sources: [scripts/train_xcopa.sh:102-115]()

## Model Architecture and Tokenization

### Multiple Choice Model

The pipeline uses `AutoModelForMultipleChoice` from HuggingFace Transformers [third_party/run_xcopa.py:274-281](), which adds a classification head on top of the base model to predict the correct choice among multiple candidates.

### Data Collator

The `DataCollatorForMultipleChoice` class [third_party/run_xcopa.py:132-185]() handles the special batching requirements for multiple-choice tasks:

1. Flattens the batch: `(batch_size, num_choices, seq_len)` → `(batch_size * num_choices, seq_len)`
2. Applies padding with the tokenizer
3. Unflattens back to: `(batch_size, num_choices, seq_len)`
4. Adds labels as a separate tensor

This allows the model to score each choice independently while maintaining the multiple-choice structure.

Sources: [third_party/run_xcopa.py:132-185]()

### Tokenization Process

```mermaid
graph TB
    Input["Input Example<br/>premise, question, choice1, choice2"]
    
    Format["Format Sentences<br/>first: '{premise} What was the {question}?'<br/>second: '{choice}'"]
    
    Tokenize["tokenizer(first_sentences, second_sentences)<br/>truncation=True<br/>max_length=128"]
    
    Flatten["Flatten to list<br/>[(p+q, c1), (p+q, c2)]"]
    
    Batch["Tokenized batch<br/>input_ids, attention_mask,<br/>token_type_ids"]
    
    Unflatten["Unflatten<br/>[[(p+q, c1)], [(p+q, c2)]]<br/>shape: (batch, num_choices, seq_len)"]
    
    Input --> Format
    Format --> Flatten
    Flatten --> Tokenize
    Tokenize --> Batch
    Batch --> Unflatten
```

Sources: [third_party/run_xcopa.py:302-337]()

## Hyperparameters and Configuration

### Model-Specific Settings

The training script adjusts hyperparameters based on the model type [scripts/train_xcopa.sh:34-54]():

| Model | Learning Rate | Batch Size | Gradient Accumulation | Max Length |
|-------|---------------|------------|----------------------|------------|
| bert-base-multilingual-cased | 2e-5 | 8 | 4 | 128 |
| xlm-mlm-100-1280 | 3e-5 | 2 | 16 | 128 |
| xlm-roberta-large | 3e-5 | 2 | 16 | 128 |
| xlm-roberta-base | 2e-5 | 8 | 4 | 128 |

Larger models use smaller batch sizes with more gradient accumulation steps to fit in GPU memory while maintaining effective batch size.

### Training Configuration

Both stages use the same training settings:
- **Epochs**: 5
- **Effective batch size**: batch_size × gradient_accumulation_steps
- **Max sequence length**: 128 tokens
- **Optimizer**: AdamW (default in Transformers Trainer)

Sources: [scripts/train_xcopa.sh:29-54]()

## Output Structure

### Directory Layout

```
outputs/
├── siqa/
│   └── {MODEL}-LR{LR}-epoch{EPOCH}-MaxLen{MAXL}/
│       ├── pytorch_model.bin
│       ├── config.json
│       ├── tokenizer_config.json
│       ├── train_results.txt
│       ├── eval_results_en_siqa.txt
│       └── trainer_state.json
└── xcopa/
    └── {MODEL}-LR{LR}-epoch{EPOCH}-MaxLen{MAXL}/
        ├── pytorch_model.bin
        ├── config.json
        ├── tokenizer_config.json
        ├── train_results.txt
        ├── eval_results_en_xcopa.txt
        ├── trainer_state.json
        └── xcopa/
            ├── test-et.jsonl
            ├── test-ht.jsonl
            ├── test-id.jsonl
            ├── test-it.jsonl
            ├── test-qu.jsonl
            ├── test-sw.jsonl
            ├── test-ta.jsonl
            ├── test-th.jsonl
            ├── test-tr.jsonl
            ├── test-vi.jsonl
            └── test-zh.jsonl
```

Sources: [scripts/train_xcopa.sh:58-115](), [third_party/run_xcopa.py:382-429]()

## Transfer Learning Strategy

### Rationale

The multi-stage approach addresses several challenges:

1. **Data Scarcity**: English COPA has only ~400 training examples, insufficient for robust learning
2. **Task Similarity**: SIQA and COPA both require commonsense reasoning about causes and effects
3. **Format Adaptation**: The intermediate COPA fine-tuning adapts the model from 3-way to 2-way choices
4. **Cross-lingual Transfer**: Training exclusively on English leverages multilingual pre-trained models' cross-lingual representations

### Training Progression

```mermaid
graph LR
    General["General Knowledge<br/>Pretrained multilingual model<br/>104 languages"]
    
    Commonsense["Commonsense Reasoning<br/>SIQA training<br/>Social situations, 3-way"]
    
    Causal["Causal Reasoning<br/>COPA fine-tuning<br/>Cause/effect, 2-way"]
    
    Multilingual["Cross-lingual Transfer<br/>XCOPA prediction<br/>11 target languages"]
    
    General --> Commonsense
    Commonsense --> Causal
    Causal --> Multilingual
```

Sources: [scripts/train_xcopa.sh:16-20]()

## Data Arguments and Command-Line Interface

### DataTrainingArguments

The `DataTrainingArguments` dataclass [third_party/run_xcopa.py:86-129]() defines the configurable parameters:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `task` | str | 'xcopa' | Training task ('xcopa' or 'siqa') |
| `train_lang` | str | 'en' | Language for training data |
| `predict_langs` | str | 'en' | Comma-separated list of prediction languages |
| `max_seq_length` | int | None | Maximum sequence length after tokenization |
| `pad_to_max_length` | bool | False | Whether to pad all samples to max length |

The task parameter determines which dataset builder to use at [third_party/run_xcopa.py:246-251]():

```python
if data_args.task == 'xcopa':
    datasets = load_dataset("xcopa_data", data_args.train_lang)
elif data_args.task == 'siqa':
    datasets = load_dataset("siqa_data", data_args.train_lang)
```

Sources: [third_party/run_xcopa.py:86-251]()

## Evaluation Metrics

The model is evaluated using simple accuracy, computed in [third_party/run_xcopa.py:354-357]():

```python
def compute_metrics(eval_predictions):
    predictions, label_ids = eval_predictions
    preds = np.argmax(predictions, axis=1)
    return {"accuracy": (preds == label_ids).astype(np.float32).mean().item()}
```

This metric is used during both SIQA and COPA training for validation set evaluation. For final XTREME benchmark scoring, predictions are aggregated across languages using the standard evaluation infrastructure (see [Benchmark Evaluation](#5.2)).

Sources: [third_party/run_xcopa.py:354-357]()

## Usage Example

To execute the complete three-stage pipeline:

```bash
# From repository root
bash scripts/train_xcopa.sh bert-base-multilingual-cased 0 download/ outputs/
```

Parameters:
1. Model name (default: bert-base-multilingual-cased)
2. GPU ID (default: 1)
3. Data directory (default: $PWD/download/)
4. Output directory (default: $PWD/outputs/)

The script automatically:
1. Trains on SIQA for 5 epochs
2. Fine-tunes on English COPA for 5 epochs
3. Generates predictions for all 11 XCOPA languages

Sources: [scripts/train_xcopa.sh:21-116]()

---

# Page: Checklist Templates

# Checklist Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multichecklist/__init__.py](multichecklist/__init__.py)
- [multichecklist/checklist_templates.tsv](multichecklist/checklist_templates.tsv)

</details>



## Purpose and Scope

This document describes the **multichecklist template system**, a multilingual linguistic testing framework used to evaluate model capabilities across 50+ languages. The templates define structured test cases with parallel translations that probe specific linguistic phenomena such as vocabulary, taxonomy, comparatives, and intensifiers.

For information about model training and evaluation pipelines, see [Model Architectures and Training](#4) and [Evaluation System](#5).

**Sources:** [multichecklist/checklist_templates.tsv:1-100]()

---

## Overview

The multichecklist system provides a declarative template-based approach to generating cross-lingual test cases. Each template defines:

1. A linguistic phenomenon to test (e.g., comparatives, intensifiers)
2. Context sentences with placeholder variables
3. Questions that probe understanding
4. Expected answers
5. Parameter sets (names, adjectives, objects, modifiers)
6. Translations across 50+ languages

The templates enable systematic evaluation of whether models understand linguistic constructs consistently across languages, supporting zero-shot cross-lingual transfer testing.

**Sources:** [multichecklist/checklist_templates.tsv:1-28]()

---

## Template File Structure

### File Format

The template data resides in a tab-separated values (TSV) file at [multichecklist/checklist_templates.tsv](). The file structure follows this organization:

```mermaid
graph TB
    TSV["checklist_templates.tsv"]
    
    subgraph "Template Block"
        NAME["Name row<br/>(template identifier)"]
        CAP["Capability row<br/>(linguistic phenomenon)"]
        CONTEXT["Context row(s)<br/>(setup sentences)"]
        QUESTION["Question row(s)<br/>(test queries)"]
        ANSWER["Answer row(s)<br/>(expected outputs)"]
        PARAMS["Parameter rows<br/>(adj, state, very, obj, etc.)"]
    end
    
    subgraph "Column Structure"
        FIELD["Field column<br/>(row type identifier)"]
        EN["en column<br/>(English)"]
        LANG1["af, my, et, fi..."]
        LANG2["...50+ languages"]
        PLACEHOLDERS["*-placeholders columns<br/>(conditional parameters)"]
    end
    
    TSV --> NAME
    NAME --> CAP
    CAP --> CONTEXT
    CONTEXT --> QUESTION
    QUESTION --> ANSWER
    ANSWER --> PARAMS
    
    NAME --> FIELD
    NAME --> EN
    NAME --> LANG1
    NAME --> LANG2
    NAME --> PLACEHOLDERS
```

**Sources:** [multichecklist/checklist_templates.tsv:1-2]()

---

## Template Components

### Row Types

Each row in the TSV begins with a `Field` column that identifies its purpose:

| Field Type | Description | Example |
|------------|-------------|---------|
| `Name` | Template identifier | "A is COMP than B. Who is more / less COMP?" |
| `Capability` | Linguistic phenomenon being tested | "Vocabulary", "Taxonomy" |
| `Context` | Setup sentence(s) with placeholders | "{first_name} is {adj[0]} than {first_name1}." |
| `Question` | Test question with placeholders | "Who is less {adj[1]}?" |
| `Answer` | Expected response | "{first_name1}" |
| `adj`, `state`, `very`, `obj`, etc. | Parameter values | "older, old", "excited", "very", "a sofa, the sofa" |

**Sources:** [multichecklist/checklist_templates.tsv:2-8]()

---

### Placeholder System

Templates use curly-brace placeholders that reference parameters:

```mermaid
graph LR
    subgraph "Placeholder Types"
        SIMPLE["{'{first_name}'}"]
        INDEXED["{'{adj[0]}'}"]
        NESTED["{'{p.v1}'}"]
    end
    
    subgraph "Parameter Rows"
        ADJ["adj row:<br/>older, old | smarter, smart | ..."]
        STATE["state row:<br/>excited | optimistic | ..."]
        OBJ["obj row:<br/>a sofa, the sofa | a chair, the chair | ..."]
    end
    
    SIMPLE --> |"resolves to"| FNAME["First name from generator"]
    INDEXED --> |"resolves to index 0"| ADJ
    NESTED --> |"resolves to property v1"| OBJ
    
    ADJ --> INDEXED
    STATE --> SIMPLE
    OBJ --> NESTED
```

**Placeholder conventions:**
- `{first_name}`, `{first_name1}` - Person names (generated)
- `{adj[0]}`, `{adj[1]}` - Indexed adjective forms (comparative/base)
- `{very}`, `{somewhat}` - Intensity modifiers
- `{s}` - State/sentiment (from `state` parameter row)
- `{obj[0]}`, `{obj[1]}` - Object with article variants
- `{p.v1}`, `{p.v2}` - Nested properties

**Sources:** [multichecklist/checklist_templates.tsv:4-6]()

---

## Template Categories

### 1. Comparative Vocabulary Template

Tests understanding of comparative adjectives and their base forms.

**Template Name:** "A is COMP than B. Who is more / less COMP?"  
**Capability:** Vocabulary

```mermaid
graph TB
    CONTEXT["Context:<br/>{first_name} is {adj[0]} than {first_name1}."]
    Q1["Question 1:<br/>Who is less {adj[1]}?"]
    A1["Answer: {first_name1}"]
    Q2["Question 2:<br/>Who is {adj[0]}?"]
    A2["Answer: {first_name}"]
    
    ADJ["adj parameters:<br/>older, old<br/>smarter, smart<br/>taller, tall<br/>..."]
    
    CONTEXT --> Q1
    CONTEXT --> Q2
    Q1 --> A1
    Q2 --> A2
    ADJ --> |"adj[0] = comparative"| CONTEXT
    ADJ --> |"adj[1] = base form"| Q1
    ADJ --> |"adj[0] = comparative"| Q2
```

**Parameter examples:**
- `adj[0]` (comparative): older, smarter, taller, younger, stronger, shorter, tougher, cooler, faster, nicer, smaller, darker, wiser, richer, greater, weaker, higher, slower, stranger, cleaner
- `adj[1]` (base): old, smart, tall, young, strong, short, tough, cool, fast, nice, small, dark, wise, rich, great, weak, high, slow, strange, clean

**Sources:** [multichecklist/checklist_templates.tsv:2-28]()

---

### 2. Intensifiers and Reducers Template

Tests understanding of degree modifiers (intensifiers like "very", reducers like "somewhat").

**Template Name:** "Intensifiers (very, super, extremely) and reducers (somewhat, kinda, etc)?"  
**Capability:** Vocabulary

```mermaid
graph TB
    subgraph "Context Variations"
        C1["{first_name} is {very} {s}<br/>{first_name1} is {s}"]
        C2["{first_name} is {s}<br/>{first_name1} is {somewhat} {s}"]
    end
    
    subgraph "Questions"
        Q1["Who is most {s}?"]
        Q2["Who is least {s}?"]
    end
    
    subgraph "Parameters"
        VERY["very:<br/>very, extremely, really,<br/>quite, incredibly,<br/>particularly, highly, super"]
        SOMEWHAT["somewhat:<br/>a little, somewhat,<br/>slightly, mildly"]
        STATE["state:<br/>excited, enthusiastic,<br/>optimistic, passionate,<br/>positive, bullish, serious,<br/>happy, upbeat, open, etc."]
    end
    
    C1 --> Q1
    C1 --> Q2
    C2 --> Q1
    C2 --> Q2
    
    VERY --> C1
    SOMEWHAT --> C2
    STATE --> C1
    STATE --> C2
    STATE --> Q1
    STATE --> Q2
```

**Intensity modifiers:**
- **Intensifiers (`very`):** very, extremely, really, quite, incredibly, particularly, highly, super
- **Reducers (`somewhat`):** a little, somewhat, slightly, mildly

**State parameters:** excited, enthusiastic, optimistic, passionate, positive, bullish, serious, happy, upbeat, open, concerned, confident, pleased, vocal, hopeful, particular, cautious, curious, skeptical, pessimistic

**Sources:** [multichecklist/checklist_templates.tsv:30-73]()

---

### 3. Taxonomy Template

Tests understanding of object properties (size, shape, age, color, material).

**Template Name:** "size, shape, age, color"  
**Capability:** Taxonomy

```mermaid
graph TB
    CONTEXT["Context:<br/>There is {obj[0]} in the room.<br/>{obj[1]} is {p.v1} and {p.v2}."]
    
    QUESTION["Question:<br/>What {p.p1} is {obj[1]}?"]
    
    subgraph "Property Parameters"
        P1["p.p1: color, size, shape, age, material"]
        P2["p.v1, p.v2: property values"]
    end
    
    subgraph "Object Parameters"
        OBJ["obj[0]: indefinite<br/>a sofa, a chair, a table, ..."]
        OBJ1["obj[1]: definite<br/>the sofa, the chair, the table, ..."]
    end
    
    CONTEXT --> QUESTION
    P1 --> QUESTION
    P2 --> CONTEXT
    OBJ --> CONTEXT
    OBJ1 --> CONTEXT
    OBJ1 --> QUESTION
```

**Object types:** sofa, couch, carpet, chair, table, light, lamp, wall, door, clock, mirror, desk, bed, window, TV, bar, television, painting, box, tree, curtain, screen, fan, fridge, wallpaper, piano, rug, shelf, camera, candle

**Property types:**
- **color** - What color is X?
- **size** - What size is X?
- **shape** - What shape is X?
- **age** - What age is X? / How old is X?
- **material** - What material is X?

**Sources:** [multichecklist/checklist_templates.tsv:75-78]()

---

## Multilingual Coverage

### Supported Languages

The template system provides parallel translations across **50+ languages**, spanning diverse language families:

| Language Family | Languages (ISO codes) |
|-----------------|----------------------|
| **Germanic** | en, af, nl, de |
| **Romance** | es, fr, it, pt |
| **Slavic** | ru, pl, bg, uk |
| **Uralic** | fi, et, hu |
| **Turkic** | tr, az, kk |
| **Indo-Aryan** | hi, bn, gu, mr, pa, ur |
| **Dravidian** | ta, te, ml |
| **Sino-Tibetan** | zh, my |
| **Afro-Asiatic** | ar, he, ha |
| **Austronesian** | id, ms, tl, jv |
| **Japonic** | ja |
| **Koreanic** | ko |
| **Niger-Congo** | sw, yo, wo |
| **Kartvelian** | ka |
| **Tai-Kadai** | th |
| **Austroasiatic** | vi |
| **Quechuan** | qu |
| **Other** | eu, ht, fa, el, lt |

**Sources:** [multichecklist/checklist_templates.tsv:1]()

---

### Language-Specific Variations

The template system handles language-specific grammatical variations through specialized columns:

```mermaid
graph TB
    subgraph "Column Types"
        BASE["Base translation<br/>(e.g., 'de' for German)"]
        PLACEHOLDER["Placeholder columns<br/>(e.g., 'de-placeholders')"]
    end
    
    subgraph "Placeholder Usage"
        COND["Specifies which parameters<br/>apply to specific translations"]
        EXAMPLE["Example:<br/>'excited, passionate, happy'<br/>vs<br/>'older, old, smarter, smart'"]
    end
    
    BASE --> |"provides"| TRANS["Translation text"]
    PLACEHOLDER --> |"specifies"| COND
    COND --> |"filters"| PARAMS["Parameter applicability"]
    
    PARAMS --> EXAMPLE
```

**Example from Russian (ru) translations:**

The template provides multiple context variations to handle grammatical gender:
- `ru` column: Base translation
- `ru-placeholders` columns: Specify which state words work with which context variant

For instance:
- Context variant 1 works with: excited, passionate, happy, concerned, pleased, hopeful
- Context variant 2 works with: positive, bullish, serious, upbeat, particular, skeptical
- Context variant 3 works with: enthusiastic, optimistic, curious, pessimistic

This allows the system to maintain grammatical correctness across languages with complex agreement rules.

**Sources:** [multichecklist/checklist_templates.tsv:32-37]()

---

## Template Structure Mapping

### TSV Column Layout

```mermaid
graph LR
    subgraph "Fixed Columns"
        FIELD["Field"]
        EN["en"]
    end
    
    subgraph "Language Columns (repeating pattern)"
        LANG["Language code<br/>(e.g., 'de')"]
        PLACE["*-placeholders<br/>(e.g., 'de-placeholders')"]
    end
    
    subgraph "Language Groups"
        G1["Germanic languages"]
        G2["Romance languages"]
        G3["Slavic languages"]
        GMORE["... 50+ languages total"]
    end
    
    FIELD --> EN
    EN --> LANG
    LANG --> PLACE
    PLACE --> LANG
    
    LANG --> G1
    LANG --> G2
    LANG --> G3
    LANG --> GMORE
```

**Column order pattern:**
1. `Field` - Row type identifier
2. `en` - English (reference language)
3. Language pairs: `{lang}`, `{lang}-placeholders` (optional)
4. Pattern repeats for each language

**Sources:** [multichecklist/checklist_templates.tsv:1]()

---

## Template Instantiation Process

The templates follow a data-driven instantiation model:

```mermaid
flowchart TD
    START["Template Definition<br/>(TSV row block)"]
    
    EXTRACT["Extract Components:<br/>- Context template<br/>- Question template<br/>- Answer template<br/>- Parameters"]
    
    SELECT["Select Parameter Values:<br/>- Choose language<br/>- Select adj/state/obj<br/>- Apply constraints"]
    
    SUBSTITUTE["Substitute Placeholders:<br/>- Replace {first_name}<br/>- Replace {adj[0]}, {adj[1]}<br/>- Replace {very}, {somewhat}<br/>- Replace {p.v1}, {p.v2}"]
    
    GENERATE["Generate Test Instance:<br/>Context + Question → Answer"]
    
    START --> EXTRACT
    EXTRACT --> SELECT
    SELECT --> SUBSTITUTE
    SUBSTITUTE --> GENERATE
    
    CONSTRAINTS["Placeholder Columns:<br/>Apply language-specific<br/>parameter filtering"]
    
    CONSTRAINTS --> SELECT
```

**Instantiation example for English:**

**Template:** "A is COMP than B"
- Context: `{first_name} is {adj[0]} than {first_name1}.`
- Question: `Who is less {adj[1]}?`
- Parameters: `adj = "older, old"`
- Names: `first_name = "Alice"`, `first_name1 = "Bob"`

**Generated instance:**
- Context: "Alice is older than Bob."
- Question: "Who is less old?"
- Answer: "Bob"

**Sources:** [multichecklist/checklist_templates.tsv:4-6]()

---

## Usage in Model Evaluation

### Testing Workflow

The multichecklist templates enable systematic capability testing:

```mermaid
flowchart LR
    TEMPLATES["checklist_templates.tsv"]
    
    subgraph "Test Generation"
        PARSE["Parse templates"]
        INSTANTIATE["Instantiate with<br/>parameter combinations"]
        TRANSLATE["Use parallel<br/>translations"]
    end
    
    subgraph "Model Evaluation"
        ENCODE["Encode context<br/>+ question"]
        PREDICT["Generate prediction"]
        COMPARE["Compare to<br/>expected answer"]
    end
    
    subgraph "Analysis"
        BYLANG["Performance by<br/>language"]
        BYCAP["Performance by<br/>capability"]
        TRANSFER["Zero-shot transfer<br/>analysis"]
    end
    
    TEMPLATES --> PARSE
    PARSE --> INSTANTIATE
    INSTANTIATE --> TRANSLATE
    
    TRANSLATE --> ENCODE
    ENCODE --> PREDICT
    PREDICT --> COMPARE
    
    COMPARE --> BYLANG
    COMPARE --> BYCAP
    COMPARE --> TRANSFER
```

**Key evaluation dimensions:**
1. **Language coverage** - Does the model handle all 50+ languages?
2. **Capability consistency** - Does it understand vocabulary/taxonomy equally across languages?
3. **Transfer quality** - Do models trained on English generalize to other languages?

**Sources:** [multichecklist/checklist_templates.tsv:1-78]()

---

## Template Capabilities Tested

The current template set evaluates two primary linguistic capabilities:

### Vocabulary

Tests lexical understanding including:
- **Comparative forms** - Understanding that "older" relates to "old"
- **Intensifiers** - Recognizing degree modifiers like "very", "extremely"
- **Reducers** - Understanding attenuators like "somewhat", "slightly"
- **Antonyms** - Implicit understanding through comparative questions

**Templates:**
- Comparative adjectives template (lines 2-28)
- Intensifiers/reducers template (lines 30-73)

### Taxonomy

Tests categorical and property understanding:
- **Object properties** - Size, shape, age, color, material
- **Property types** - Distinguishing between different property dimensions
- **Object-property relationships** - Associating correct properties with objects

**Templates:**
- Size/shape/age/color template (lines 75+)

**Sources:** [multichecklist/checklist_templates.tsv:3], [multichecklist/checklist_templates.tsv:31], [multichecklist/checklist_templates.tsv:76]()

---

## Summary

The multichecklist template system provides a scalable, language-agnostic framework for evaluating model understanding of linguistic phenomena. Key features include:

| Feature | Description |
|---------|-------------|
| **50+ Languages** | Parallel translations across diverse language families |
| **Declarative Templates** | TSV-based template definitions with placeholder substitution |
| **Multiple Capabilities** | Vocabulary (comparatives, intensifiers) and Taxonomy (object properties) |
| **Language-Specific Support** | Placeholder columns handle grammatical variations |
| **Systematic Testing** | Consistent test generation across all languages |

The template system integrates with the broader XTREME evaluation framework to assess cross-lingual transfer capabilities of multilingual models.

**Sources:** [multichecklist/checklist_templates.tsv:1-78](), [multichecklist/__init__.py:1-15]()