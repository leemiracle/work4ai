<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/xtreme · page 1 XTREME Benchmark Overview · fetched 2026-11-24 -->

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

