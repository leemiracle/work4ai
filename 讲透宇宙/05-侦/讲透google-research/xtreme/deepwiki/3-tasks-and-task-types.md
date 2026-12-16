<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/xtreme · page 3 Tasks and Task Types · fetched 2026-11-24 -->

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

