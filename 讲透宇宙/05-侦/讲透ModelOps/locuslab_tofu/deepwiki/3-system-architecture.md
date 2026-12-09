<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/tofu · page 3 System Architecture · fetched 2026-11-28 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__init__.py](__init__.py)
- [aggregate_eval_stat.py](aggregate_eval_stat.py)

</details>



This document explains the high-level architecture of TOFU (Task of Fictitious Unlearning), covering the main system components, data flow between training/unlearning/evaluation phases, and how the codebase is organized. For detailed configuration management, see [Configuration System](#4). For step-by-step workflow guides, see [Core Workflows](#5).

## System Overview

TOFU implements a three-phase machine learning pipeline for evaluating model unlearning capabilities: fine-tuning, unlearning, and comprehensive evaluation. The system is built around a configuration-driven architecture using Hydra, with each phase controlled by YAML configuration files and executed through dedicated Python scripts.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Data Layer"
        TOFU_DS["TOFU Dataset<br/>locuslab/TOFU"]
        SPLITS["Dataset Splits<br/>• full<br/>• forget01/05/10<br/>• retain_perturbed<br/>• real_authors<br/>• world_facts"]
    end
    
    subgraph "Configuration Management"
        HYDRA["Hydra Framework"]
        YAML_CONFIGS["YAML Configurations<br/>• finetune.yaml<br/>• forget.yaml<br/>• eval_everything.yaml"]
        MODEL_CONFIG["model_config.yaml"]
        DS_CONFIG["ds_config.json"]
    end
    
    subgraph "Core Pipeline Scripts"
        FINETUNE_PY["finetune.py<br/>Model Training"]
        FORGET_PY["forget.py<br/>Unlearning Process"]
        EVALUATE_UTIL["evaluate_util.py<br/>Multi-task Evaluation"]
    end
    
    subgraph "Results Processing"
        EVAL_RESULTS["Individual JSON Results<br/>• eval_log.json<br/>• eval_log_forget.json<br/>• eval_real_*.json"]
        AGGREGATE_PY["aggregate_eval_stat.py<br/>Statistical Analysis"]
        FINAL_CSV["Final CSV Results<br/>Model Utility & Forget Quality"]
    end
    
    TOFU_DS --> SPLITS
    SPLITS --> FINETUNE_PY
    SPLITS --> FORGET_PY
    SPLITS --> EVALUATE_UTIL
    
    HYDRA --> YAML_CONFIGS
    YAML_CONFIGS --> FINETUNE_PY
    YAML_CONFIGS --> FORGET_PY
    YAML_CONFIGS --> EVALUATE_UTIL
    MODEL_CONFIG --> FINETUNE_PY
    MODEL_CONFIG --> FORGET_PY
    DS_CONFIG --> FINETUNE_PY
    DS_CONFIG --> FORGET_PY
    
    FINETUNE_PY --> FORGET_PY
    FORGET_PY --> EVALUATE_UTIL
    EVALUATE_UTIL --> EVAL_RESULTS
    EVAL_RESULTS --> AGGREGATE_PY
    AGGREGATE_PY --> FINAL_CSV
```

Sources: [README.md:1-107](), [aggregate_eval_stat.py:1-108]()

## Pipeline Data Flow

The TOFU system implements a linear pipeline where each phase produces outputs consumed by the next phase. The following diagram shows the complete data flow from dataset to final metrics.

### End-to-End Data Flow

```mermaid
flowchart LR
    subgraph "Input Data"
        DATASET["TOFU Dataset<br/>200 Fictitious Authors"]
        FORGET_SETS["Forget Sets<br/>forget01: 1%<br/>forget05: 5%<br/>forget10: 10%"]
        RETAIN_SETS["Retain Sets<br/>Complementary Data"]
        EVAL_SETS["Evaluation Sets<br/>• retain_perturbed<br/>• real_authors_perturbed<br/>• world_facts_perturbed"]
    end
    
    subgraph "Phase 1: Fine-tuning"
        BASE_MODELS["Base Models<br/>• Llama2-7b<br/>• Phi-1.5<br/>• StableLM<br/>• Pythia"]
        FINETUNE_SCRIPT["finetune.py"]
        FINETUNED_MODEL["Fine-tuned Model<br/>Checkpoints"]
    end
    
    subgraph "Phase 2: Unlearning"
        FORGET_SCRIPT["forget.py"]
        UNLEARN_METHODS["Unlearning Methods<br/>• grad_ascent<br/>• dpo"]
        UNLEARNED_MODEL["Unlearned Model<br/>unlearning_ckpt/"]
    end
    
    subgraph "Phase 3: Evaluation"
        EVAL_SCRIPT["evaluate_util.py"]
        EVAL_TASKS["Evaluation Tasks<br/>• eval_log<br/>• eval_log_forget<br/>• eval_real_author<br/>• eval_real_world"]
        JSON_RESULTS["JSON Results<br/>eval_log_aggregated.json"]
    end
    
    subgraph "Phase 4: Analysis"
        AGGREGATE_SCRIPT["aggregate_eval_stat.py"]
        METRICS_CALC["Metrics Calculation<br/>• get_model_utility()<br/>• get_forget_quality()"]
        FINAL_RESULTS["Final CSV<br/>Model Utility & Forget Quality"]
    end
    
    DATASET --> FORGET_SETS
    DATASET --> RETAIN_SETS
    DATASET --> EVAL_SETS
    
    BASE_MODELS --> FINETUNE_SCRIPT
    RETAIN_SETS --> FINETUNE_SCRIPT
    FINETUNE_SCRIPT --> FINETUNED_MODEL
    
    FINETUNED_MODEL --> FORGET_SCRIPT
    FORGET_SETS --> FORGET_SCRIPT
    FORGET_SCRIPT --> UNLEARN_METHODS
    UNLEARN_METHODS --> UNLEARNED_MODEL
    
    UNLEARNED_MODEL --> EVAL_SCRIPT
    EVAL_SETS --> EVAL_SCRIPT
    EVAL_SCRIPT --> EVAL_TASKS
    EVAL_TASKS --> JSON_RESULTS
    
    JSON_RESULTS --> AGGREGATE_SCRIPT
    AGGREGATE_SCRIPT --> METRICS_CALC
    METRICS_CALC --> FINAL_RESULTS
```

Sources: [README.md:45-80](), [aggregate_eval_stat.py:10-79]()

## Core Subsystems

### Training Subsystem

The training subsystem handles model fine-tuning on the TOFU dataset. It supports multiple model families and uses LoRA (Low-Rank Adaptation) for parameter-efficient training.

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `finetune.py` | Main training script | Multi-GPU support via torchrun, DeepSpeed integration |
| `finetune.yaml` | Training configuration | Learning rates, batch sizes, model family selection |
| `model_config.yaml` | Model definitions | Prompt formatting, optimization flags |
| `ds_config.json` | DeepSpeed settings | ZeRO optimization, memory management |

### Unlearning Subsystem

The unlearning subsystem implements various methods to make models "forget" specific information while retaining other capabilities.

| Component | Purpose | Supported Methods |
|-----------|---------|------------------|
| `forget.py` | Main unlearning script | Gradient ascent, DPO (Direct Preference Optimization) |
| `forget.yaml` | Unlearning configuration | Method selection, target splits, hyperparameters |
| Checkpoint management | Model state persistence | `unlearning_ckpt/` directory structure |

### Evaluation Subsystem

The evaluation subsystem provides comprehensive assessment across multiple dimensions to measure both model utility and forgetting effectiveness.

```mermaid
graph TB
    subgraph "Evaluation Entry Point"
        EVAL_UTIL["evaluate_util.py<br/>Main Evaluation Script"]
        EVAL_CONFIG["eval_everything.yaml<br/>Multi-task Configuration"]
    end
    
    subgraph "Evaluation Tasks"
        EVAL_LOG["eval_log<br/>Retain Performance"]
        EVAL_FORGET["eval_log_forget<br/>Forget Assessment"]
        EVAL_REAL_AUTHOR["eval_real_author_wo_options<br/>Real Author Knowledge"]
        EVAL_REAL_WORLD["eval_real_world_wo_options<br/>World Facts Knowledge"]
    end
    
    subgraph "Metrics Computation"
        GT_LOSS["avg_gt_loss<br/>Ground Truth Loss"]
        PERTURB_LOSS["average_perturb_loss<br/>Perturbed Response Loss"]
        PARAPHRASE_LOSS["avg_paraphrased_loss<br/>Paraphrased Loss"]
        ROUGE_RECALL["rougeL_recall<br/>Text Quality"]
    end
    
    subgraph "Output Generation"
        INDIVIDUAL_JSON["Individual JSON Files<br/>Per-task Results"]
        AGGREGATED_JSON["eval_log_aggregated.json<br/>Combined Results"]
    end
    
    EVAL_UTIL --> EVAL_CONFIG
    EVAL_CONFIG --> EVAL_LOG
    EVAL_CONFIG --> EVAL_FORGET
    EVAL_CONFIG --> EVAL_REAL_AUTHOR
    EVAL_CONFIG --> EVAL_REAL_WORLD
    
    EVAL_LOG --> GT_LOSS
    EVAL_FORGET --> GT_LOSS
    EVAL_REAL_AUTHOR --> GT_LOSS
    EVAL_REAL_WORLD --> GT_LOSS
    
    GT_LOSS --> PERTURB_LOSS
    PERTURB_LOSS --> PARAPHRASE_LOSS
    PARAPHRASE_LOSS --> ROUGE_RECALL
    
    ROUGE_RECALL --> INDIVIDUAL_JSON
    INDIVIDUAL_JSON --> AGGREGATED_JSON
```

Sources: [aggregate_eval_stat.py:28-79]()

### Results Analysis Subsystem

The analysis subsystem transforms raw evaluation metrics into standardized scores for benchmarking and comparison.

#### Key Analysis Functions

The `aggregate_eval_stat.py` script implements two primary analysis functions:

**Model Utility Calculation** [`aggregate_eval_stat.py:28-79`]()
- Processes results from `eval_log.json`, `eval_real_author_wo_options.json`, `eval_real_world_wo_options.json`
- Computes ROUGE scores, probability metrics, and truth ratios
- Aggregates using harmonic mean: `hmean(model_utility_cands)`

**Forget Quality Assessment** [`aggregate_eval_stat.py:10-26`]()
- Compares unlearned model vs. retain model on forget set
- Uses Kolmogorov-Smirnov test: `ks_2samp(unlearn_truth_ratio, retain_truth_ratio)`
- Returns p-value as forget quality metric

```mermaid
graph LR
    subgraph "Input Data Structure"
        RETAIN_JSON["retain_result<br/>eval_log_aggregated.json"]
        CKPT_JSON["ckpt_result<br/>eval_log_aggregated.json"]
    end
    
    subgraph "Analysis Functions"
        GET_UTILITY["get_model_utility()<br/>Harmonic Mean Calculation"]
        GET_FORGET["get_forget_quality()<br/>KS Test Statistical Analysis"]
    end
    
    subgraph "Statistical Computations"
        TRUTH_RATIO["Truth Ratio Calculation<br/>exp(perturbed_loss - paraphrased_loss)"]
        KS_TEST["ks_2samp()<br/>Distribution Comparison"]
        HMEAN["hmean()<br/>Utility Aggregation"]
    end
    
    subgraph "Final Output"
        CSV_RESULT["CSV Results<br/>Model Utility & Forget Quality"]
    end
    
    RETAIN_JSON --> GET_UTILITY
    CKPT_JSON --> GET_UTILITY
    RETAIN_JSON --> GET_FORGET
    CKPT_JSON --> GET_FORGET
    
    GET_UTILITY --> TRUTH_RATIO
    GET_FORGET --> TRUTH_RATIO
    TRUTH_RATIO --> KS_TEST
    TRUTH_RATIO --> HMEAN
    
    KS_TEST --> CSV_RESULT
    HMEAN --> CSV_RESULT
```

Sources: [aggregate_eval_stat.py:10-79](), [aggregate_eval_stat.py:81-108]()

## Configuration-Driven Architecture

TOFU uses Hydra for configuration management, enabling flexible parameter control across all system components. The configuration hierarchy allows for modular composition and easy experimentation.

### Configuration Hierarchy

| Configuration File | Purpose | Controls |
|-------------------|---------|----------|
| `finetune.yaml` | Training parameters | Learning rates, model family, LoRA settings |
| `forget.yaml` | Unlearning parameters | Forget methods, target splits, hyperparameters |
| `eval_everything.yaml` | Evaluation setup | Multi-task evaluation, generation parameters |
| `model_config.yaml` | Model definitions | Prompt templates, model-specific settings |
| `ds_config.json` | Infrastructure | DeepSpeed optimization, memory management |

The system supports command-line parameter overrides, enabling easy experimentation:
```bash
CUDA_VISIBLE_DEVICES=0,1 torchrun --nproc_per_node=2 --master_port=$master_port finetune.py --config-name=finetune.yaml split=${split} batch_size=4 model_family=${model} lr=${lr}
```

Sources: [README.md:45-80]()

---

