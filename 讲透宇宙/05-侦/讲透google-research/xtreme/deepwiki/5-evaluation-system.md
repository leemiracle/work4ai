<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/xtreme · page 5 Evaluation System · fetched 2026-11-24 -->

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

