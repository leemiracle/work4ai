<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/distilling-step-by-step · page 4 System Architecture · fetched 2026-11-24 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run.py](run.py)
- [train_utils.py](train_utils.py)

</details>



This document provides a technical overview of the Distilling Step-by-Step system architecture, explaining how the core components interact and the overall execution flow. This system implements a configurable machine learning pipeline that supports standard finetuning, standard distillation, and the novel step-by-step distillation methodology for training language models.

For detailed information about specific subsystems, see [Data Processing Pipeline](#4.1), [Multi-Task Model Components](#4.2), [Training Infrastructure](#4.3), [Evaluation Framework](#4.4), and [Main Execution Pipeline](#4.5).

## System Overview

The Distilling Step-by-Step system is built around a single entry point [`run.py`](run.py:203-229)() that orchestrates the entire training pipeline through command-line arguments. The system supports three distinct training modes controlled by the `model_type` and `label_type` parameters, with optional LLM augmentation for rationale generation.

### Core Execution Flow

```mermaid
flowchart TD
    CLI["Command Line Arguments"] --> RUN["run.py::run()"]
    RUN --> DATASET["Dataset Selection & Loading"]
    DATASET --> LLM_AUG["LLM Augmentation Decision"]
    LLM_AUG --> TOKENIZE["Tokenization Strategy"]
    TOKENIZE --> TRAINING["Training Orchestration"]
    TRAINING --> EVAL["Evaluation"]

    subgraph "Dataset Loaders"
        CQA["CQADatasetLoader"]
        SVAMP["SVAMPDatasetLoader"] 
        ESNLI["ESNLIDatasetLoader"]
        ANLI["ANLI1DatasetLoader"]
        ASDIV["ASDivDatasetLoader"]
    end

    subgraph "LLM Integration"
        PALM["load_llm_preds()"]
        GPT["load_gpt_preds()"]
        NONE["No LLM"]
    end

    subgraph "Training Modes"
        STANDARD["Seq2SeqTrainer"]
        TASKPREFIX["TaskPrefixTrainer"]
    end

    DATASET --> CQA
    DATASET --> SVAMP
    DATASET --> ESNLI
    DATASET --> ANLI
    DATASET --> ASDIV

    LLM_AUG --> PALM
    LLM_AUG --> GPT
    LLM_AUG --> NONE

    TRAINING --> STANDARD
    TRAINING --> TASKPREFIX
```

**Sources:** [run.py:26-201](), [data_utils.py](), [train_utils.py:32-109]()

## Core Component Architecture

The system is organized into five primary modules that handle distinct aspects of the training pipeline:

```mermaid
graph TB
    subgraph "Main Controller"
        RUN_PY["run.py"]
    end
    
    subgraph "Data Management"
        DATA_UTILS["data_utils.py"]
        DATASETS_ZIP["datasets.zip"]
    end
    
    subgraph "Training Infrastructure" 
        TRAIN_UTILS["train_utils.py"]
        MODEL_UTILS["model_utils.py"]
    end
    
    subgraph "Evaluation"
        METRICS["metrics.py"]
    end
    
    subgraph "External Dependencies"
        HF_TRANSFORMERS["transformers.T5ForConditionalGeneration"]
        HF_TOKENIZER["transformers.AutoTokenizer"]
        HF_TRAINER["transformers.Seq2SeqTrainer"]
    end

    RUN_PY --> DATA_UTILS
    RUN_PY --> TRAIN_UTILS
    RUN_PY --> METRICS
    
    DATA_UTILS --> DATASETS_ZIP
    TRAIN_UTILS --> MODEL_UTILS
    TRAIN_UTILS --> HF_TRANSFORMERS
    TRAIN_UTILS --> HF_TOKENIZER
    TRAIN_UTILS --> HF_TRAINER
    
    MODEL_UTILS --> HF_TRANSFORMERS
```

**Sources:** [run.py:21-23](), [train_utils.py:20-25]()

## Configuration-Driven Execution Paths

The system's behavior is entirely determined by command-line arguments that control three key decision points:

| Parameter | Values | Impact |
|-----------|--------|---------|
| `model_type` | `standard`, `task_prefix` | Determines trainer class and tokenization strategy |
| `label_type` | `gt`, `llm` | Selects ground truth or LLM-generated labels |
| `llm` | `palm`, `gpt`, `None` | Enables rationale augmentation |

### Training Mode Selection

```mermaid
graph TD
    ARGS["Command Arguments"] --> MODEL_TYPE{"model_type"}
    MODEL_TYPE -->|"standard"| STANDARD_MODE["Standard Training Mode"]
    MODEL_TYPE -->|"task_prefix"| TASK_PREFIX_MODE["Multi-task Training Mode"]
    
    STANDARD_MODE --> LABEL_TYPE_STD{"label_type"}
    LABEL_TYPE_STD -->|"gt"| FINETUNING["Standard Finetuning"]
    LABEL_TYPE_STD -->|"llm"| DISTILLATION["Standard Distillation"]
    
    TASK_PREFIX_MODE --> STEP_BY_STEP["Step-by-Step Distillation"]
    
    subgraph "Trainer Selection"
        FINETUNING --> SEQ2SEQ_1["Seq2SeqTrainer"]
        DISTILLATION --> SEQ2SEQ_2["Seq2SeqTrainer"] 
        STEP_BY_STEP --> TASK_PREFIX_TRAINER["TaskPrefixTrainer"]
    end
    
    subgraph "Data Collator Selection"
        SEQ2SEQ_1 --> STANDARD_COLLATOR_1["DataCollatorForSeq2Seq"]
        SEQ2SEQ_2 --> STANDARD_COLLATOR_2["DataCollatorForSeq2Seq"]
        TASK_PREFIX_TRAINER --> TASK_COLLATOR["TaskPrefixDataCollator"]
    end
```

**Sources:** [run.py:187-198](), [train_utils.py:78-106]()

## Data Flow Architecture

The system processes data through several transformation stages, with different paths depending on the presence of LLM augmentation:

### Data Processing Pipeline

```mermaid
flowchart LR
    subgraph "Data Sources"
        DATASETS_ZIP["datasets.zip"]
        LLM_PREDS["LLM Predictions Files"]
    end
    
    subgraph "Data Loading"
        LOADER["DatasetLoader.load_from_json()"]
        LLM_LOADER["DatasetLoader.load_llm_preds()"]
    end
    
    subgraph "Data Transformation"
        COLUMN_ADD["datasets.add_column()"]
        COLUMN_RENAME["datasets.rename_column()"]
        SUBSAMPLE["datasets.train_test_split()"]
    end
    
    subgraph "Tokenization"
        TOKENIZE_STANDARD["tokenize_function (standard)"]
        TOKENIZE_TASK["tokenize_function (task_prefix)"]
    end
    
    subgraph "Training Data"
        TOKENIZED_DATASETS["tokenized_datasets"]
    end

    DATASETS_ZIP --> LOADER
    LLM_PREDS --> LLM_LOADER
    
    LOADER --> COLUMN_ADD
    LLM_LOADER --> COLUMN_ADD
    COLUMN_ADD --> COLUMN_RENAME
    COLUMN_RENAME --> SUBSAMPLE
    
    SUBSAMPLE --> TOKENIZE_STANDARD
    SUBSAMPLE --> TOKENIZE_TASK
    
    TOKENIZE_STANDARD --> TOKENIZED_DATASETS
    TOKENIZE_TASK --> TOKENIZED_DATASETS
```

**Sources:** [run.py:51-185]()

## Training Architecture Variants

The system supports two distinct training architectures that are selected based on the `model_type` parameter:

### Standard vs Task-Prefix Architecture

```mermaid
graph TB
    subgraph "Standard Architecture (model_type='standard')"
        INPUT_STD["Input Text"] --> TOKENIZER_STD["AutoTokenizer"]
        TOKENIZER_STD --> T5_STD["T5ForConditionalGeneration"]
        T5_STD --> OUTPUT_STD["Label Prediction"]
        
        COLLATOR_STD["DataCollatorForSeq2Seq"] --> SEQ2SEQ["Seq2SeqTrainer"]
        SEQ2SEQ --> LOSS_STD["Standard Loss"]
    end
    
    subgraph "Task-Prefix Architecture (model_type='task_prefix')"
        INPUT_TASK["Input Text"] --> PREFIX_PRED["'predict: ' + input"]
        INPUT_TASK --> PREFIX_EXPL["'explain: ' + input"]
        
        PREFIX_PRED --> TOKENIZER_PRED["AutoTokenizer"]
        PREFIX_EXPL --> TOKENIZER_EXPL["AutoTokenizer"]
        
        TOKENIZER_PRED --> T5_TASK["T5ForConditionalGeneration"]
        TOKENIZER_EXPL --> T5_TASK
        
        T5_TASK --> PRED_HEAD["Prediction Head"]
        T5_TASK --> RAT_HEAD["Rationale Head"]
        
        COLLATOR_TASK["TaskPrefixDataCollator"] --> TASK_TRAINER["TaskPrefixTrainer"]
        TASK_TRAINER --> LOSS_MULTI["α × pred_loss + (1-α) × rationale_loss"]
    end
```

**Sources:** [run.py:138-171](), [train_utils.py:78-106](), [model_utils.py]()

The task-prefix architecture enables the core innovation of step-by-step distillation by simultaneously training the model to generate both predictions and rationales through different input prefixes, with loss weighting controlled by the `alpha` parameter [run.py:207]().

## Component Responsibilities

| Component | Primary Responsibility | Key Classes/Functions |
|-----------|----------------------|----------------------|
| `run.py` | Execution orchestration and configuration management | `run()`, argument parsing |
| `data_utils.py` | Dataset loading and LLM prediction integration | `CQADatasetLoader`, `load_llm_preds()` |
| `train_utils.py` | Training infrastructure and model initialization | `train_and_evaluate()`, `get_config_dir()` |
| `model_utils.py` | Multi-task training components | `TaskPrefixTrainer`, `TaskPrefixDataCollator` |
| `metrics.py` | Evaluation and accuracy computation | `compute_metrics_text()`, `compute_metrics_equation()` |

**Sources:** [run.py:26-201](), [train_utils.py:32-109](), [README.md:19-61]()

This architecture provides a flexible foundation for experimenting with different training methodologies while maintaining clean separation of concerns between data processing, model configuration, and training orchestration.

---

