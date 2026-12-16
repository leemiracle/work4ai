<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/distilling-step-by-step · page 5 Usage Guide · fetched 2026-11-24 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run.py](run.py)

</details>



This document provides comprehensive documentation for running experiments with the Distilling Step-by-Step system. It covers all command-line arguments, configuration options, and practical examples for executing different training modes.

For information about the underlying methodology and training approaches, see [Core Methodology](#3). For technical details about system components, see [System Architecture](#4). For specific training mode implementations, see [Standard Finetuning](#5.1), [Standard Distillation](#5.2), and [Step-by-Step Distillation](#5.3).

## Command-Line Interface Overview

The system is executed through the main script `run.py`, which accepts numerous configuration parameters to control training behavior, dataset selection, model architecture, and evaluation settings.

**Argument Flow Through System Components**

```mermaid
flowchart TD
    CLI["run.py CLI Arguments"] --> PARSE["argparse.ArgumentParser"]
    PARSE --> DATASET_SEL["Dataset Selection Logic"]
    PARSE --> LLM_CONFIG["LLM Integration Config"]
    PARSE --> MODEL_CONFIG["Model Type Configuration"]
    PARSE --> TRAIN_CONFIG["Training Parameters"]
    
    DATASET_SEL --> LOADER_CQA["CQADatasetLoader"]
    DATASET_SEL --> LOADER_SVAMP["SVAMPDatasetLoader"]
    DATASET_SEL --> LOADER_ESNLI["ESNLIDatasetLoader"]
    DATASET_SEL --> LOADER_ANLI["ANLI1DatasetLoader"]
    DATASET_SEL --> LOADER_ASDIV["ASDivDatasetLoader"]
    
    LLM_CONFIG --> LLM_PALM["PaLM Predictions"]
    LLM_CONFIG --> LLM_GPT["GPT Predictions"]
    LLM_CONFIG --> LLM_NONE["No LLM Augmentation"]
    
    MODEL_CONFIG --> STANDARD["Standard Model"]
    MODEL_CONFIG --> TASK_PREFIX["TaskPrefixTrainer"]
    
    TRAIN_CONFIG --> TOKENIZE["tokenize_function"]
    TRAIN_CONFIG --> EVALUATE["train_and_evaluate"]
```

Sources: [run.py:204-227](), [run.py:26-42]()

## Core Configuration Parameters

### Model Selection

| Parameter | Values | Description |
|-----------|--------|-------------|
| `--from_pretrained` | `google/t5-v1_1-small`, `google/t5-v1_1-base`, `google/t5-v1_1-large`, `google/t5-v1_1-xxl` | Base T5 model variant to use |
| `--model_type` | `standard`, `task_prefix` | Training architecture mode |

### Dataset Configuration

| Parameter | Values | Description |
|-----------|--------|-------------|
| `--dataset` | `esnli`, `anli1`, `cqa`, `svamp`, `asdiv` | Target dataset for training |
| `--subsample` | Float (0.0-1.0) | Fraction of training data to use |

### Label and LLM Settings

| Parameter | Values | Description |
|-----------|--------|-------------|
| `--label_type` | `gt`, `llm` | Use ground truth or LLM-generated labels |
| `--llm` | `palm`, `gpt`, `None` | LLM source for predictions and rationales |
| `--alpha` | Float (0.0-1.0) | Multi-task loss weighting factor |

### Training Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--batch_size` | 64 | Training batch size |
| `--max_steps` | 10000 | Maximum training steps |
| `--eval_steps` | 250 | Evaluation frequency |
| `--lr` | 5e-5 | Learning rate |
| `--grad_steps` | 1 | Gradient accumulation steps |
| `--max_input_length` | 1024 | Maximum input sequence length |

Sources: [run.py:204-227](), [README.md:19-37]()

## Training Mode Configuration

**Training Mode Decision Tree**

```mermaid
flowchart TD
    START["Training Configuration"] --> MODEL_TYPE{"--model_type"}
    
    MODEL_TYPE --> |"standard"| STANDARD_MODE["Standard Training Mode"]
    MODEL_TYPE --> |"task_prefix"| TASK_PREFIX_MODE["Multi-task Training Mode"]
    
    STANDARD_MODE --> LABEL_TYPE_STD{"--label_type"}
    LABEL_TYPE_STD --> |"gt"| FINETUNING["Standard Finetuning"]
    LABEL_TYPE_STD --> |"llm"| DISTILLATION["Standard Distillation"]
    
    TASK_PREFIX_MODE --> LABEL_TYPE_TASK{"--label_type"}
    LABEL_TYPE_TASK --> |"gt"| STEP_BY_STEP_GT["Step-by-Step with GT Labels"]
    LABEL_TYPE_TASK --> |"llm"| STEP_BY_STEP_LLM["Step-by-Step with LLM Labels"]
    
    FINETUNING --> TOKENIZE_STD["tokenize_function (standard)"]
    DISTILLATION --> TOKENIZE_STD
    STEP_BY_STEP_GT --> TOKENIZE_TASK["tokenize_function (task_prefix)"]
    STEP_BY_STEP_LLM --> TOKENIZE_TASK
    
    TOKENIZE_STD --> METRICS_STD["compute_metrics_text_aux / compute_metrics_equation_aux"]
    TOKENIZE_TASK --> METRICS_TASK["compute_metrics_text / compute_metrics_equation"]
```

Sources: [run.py:138-171](), [run.py:187-198]()

## LLM Integration Pipeline

The system supports augmenting training data with predictions and rationales from large language models.

**LLM Data Integration Flow**

```mermaid
flowchart LR
    ARGS["CLI Args"] --> LLM_CHECK{"--llm specified?"}
    
    LLM_CHECK --> |"No"| NO_LLM["No LLM Integration"]
    LLM_CHECK --> |"Yes"| LLM_TYPE{"LLM Type"}
    
    LLM_TYPE --> |"palm"| PALM_LOAD["load_llm_preds()"]
    LLM_TYPE --> |"gpt"| GPT_LOAD["load_gpt_preds()"]
    
    PALM_LOAD --> RATIONALES["train_llm_rationales"]
    PALM_LOAD --> LABELS["train_llm_labels"]
    GPT_LOAD --> RATIONALES
    GPT_LOAD --> LABELS
    
    RATIONALES --> ADD_COLS["datasets.add_column()"]
    LABELS --> ADD_COLS
    
    ADD_COLS --> LABEL_TYPE_CHECK{"--label_type"}
    LABEL_TYPE_CHECK --> |"llm"| REPLACE_LABELS["Replace GT labels with LLM labels"]
    LABEL_TYPE_CHECK --> |"gt"| KEEP_LABELS["Keep GT labels, use LLM rationales"]
    
    REPLACE_LABELS --> RENAME_RATIONALE["Rename llm_rationale to rationale"]
    KEEP_LABELS --> RENAME_RATIONALE
```

Sources: [run.py:53-126]()

## Dataset-Specific Tokenization

The system handles different input formats depending on the dataset type and training mode.

**Tokenization Strategy Selection**

```mermaid
flowchart TD
    DATASET_TYPE{"Dataset Type"} --> NLI_CHECK{"Contains 'nli'?"}
    
    NLI_CHECK --> |"Yes"| NLI_PROCESS["Join premise and hypothesis with EOS token"]
    NLI_CHECK --> |"No"| DIRECT_INPUT["Use input field directly"]
    
    NLI_PROCESS --> MODEL_TYPE_CHECK{"--model_type"}
    DIRECT_INPUT --> MODEL_TYPE_CHECK
    
    MODEL_TYPE_CHECK --> |"task_prefix"| DUAL_TOKENIZE["Dual tokenization"]
    MODEL_TYPE_CHECK --> |"standard"| SINGLE_TOKENIZE["Single tokenization"]
    
    DUAL_TOKENIZE --> PREDICT_PREFIX["'predict: ' + input"]
    DUAL_TOKENIZE --> EXPLAIN_PREFIX["'explain: ' + input"]
    
    SINGLE_TOKENIZE --> STANDARD_INPUT["input only"]
    
    PREDICT_PREFIX --> TASK_LABELS["labels + aux_labels"]
    EXPLAIN_PREFIX --> TASK_LABELS
    STANDARD_INPUT --> STD_LABELS["labels only"]
```

Sources: [run.py:131-171]()

## Evaluation Metrics Configuration

The system automatically selects appropriate evaluation metrics based on dataset characteristics.

| Dataset Type | Metric Function | Description |
|--------------|-----------------|-------------|
| Text-based (`esnli`, `anli1`, `cqa`) | `compute_metrics_text` / `compute_metrics_text_aux` | Text accuracy comparison |
| Math-based (`svamp`, `asdiv`) | `compute_metrics_equation` / `compute_metrics_equation_aux` | Equation solving accuracy |

**Metric Selection Logic**

```mermaid
flowchart TD
    DATASET["args.dataset"] --> MATH_CHECK{"Dataset in ['svamp', 'asdiv']?"}
    MODEL_TYPE["args.model_type"] --> TYPE_CHECK{"model_type == 'standard'?"}
    
    MATH_CHECK --> |"Yes"| EQUATION_METRICS["Equation-based metrics"]
    MATH_CHECK --> |"No"| TEXT_METRICS["Text-based metrics"]
    
    EQUATION_METRICS --> TYPE_CHECK
    TEXT_METRICS --> TYPE_CHECK
    
    TYPE_CHECK --> |"Yes"| AUX_METRICS["_aux metrics (single task)"]
    TYPE_CHECK --> |"No"| MULTI_METRICS["Multi-task metrics"]
    
    AUX_METRICS --> COMPUTE_TEXT_AUX["compute_metrics_text_aux"]
    AUX_METRICS --> COMPUTE_EQ_AUX["compute_metrics_equation_aux"]
    
    MULTI_METRICS --> COMPUTE_TEXT["compute_metrics_text"]
    MULTI_METRICS --> COMPUTE_EQ["compute_metrics_equation"]
```

Sources: [run.py:187-198]()

## Advanced Configuration Options

### Performance and Hardware

| Parameter | Description |
|-----------|-------------|
| `--parallelize` | Enable model parallelism for large models |
| `--bf16` | Use bfloat16 precision for training |
| `--local_rank` | For distributed training setup |

### Output and Logging

| Parameter | Description |
|-----------|-------------|
| `--no_log` | Disable logging output |
| `--output_rationale` | Generate and output rationales during evaluation |
| `--gen_max_len` | Maximum generation length for outputs |

### Optimization

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--optimizer_name` | `AdamW` | Optimizer type |
| `--run` | 0 | Random seed for reproducibility |

Sources: [run.py:204-227]()

## Multi-Task Loss Configuration

For step-by-step distillation (`--model_type task_prefix`), the system combines prediction and rationale generation losses using the alpha parameter.

**Loss Computation Formula:**
```
total_loss = α × prediction_loss + (1 - α) × rationale_loss
```

**Recommended Alpha Values:**
- `--alpha 0.5`: Balanced weighting (recommended default)
- `--alpha 0.7`: Emphasize prediction accuracy
- `--alpha 0.3`: Emphasize rationale quality

Sources: [README.md:25-26]()

---

