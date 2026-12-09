<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/open-unlearning · page 2 Getting Started · fetched 2026-11-28 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/experiments.md](docs/experiments.md)
- [docs/links.md](docs/links.md)
- [src/trainer/__init__.py](src/trainer/__init__.py)
- [src/trainer/utils.py](src/trainer/utils.py)

</details>



This document provides a practical introduction to using the OpenUnlearning framework for LLM unlearning experiments. It covers the essential concepts, workflows, and configuration patterns needed to run your first unlearning experiments.

For detailed installation instructions, see [Installation and Setup](#1.1). For comprehensive experiment configuration, see [Running Experiments](#5). For adding new components, see [Contributing](#7).

## Framework Overview

OpenUnlearning is a unified benchmarking system that orchestrates LLM unlearning experiments through a component-based architecture. The framework uses registry patterns to manage extensible components and Hydra for flexible configuration composition.

### System Architecture

The framework consists of four main registries that manage all extensible components:

```mermaid
graph TB
    subgraph "Core Registries"
        TR["TRAINER_REGISTRY<br/>src/trainer/__init__.py"]
        DR["DATASET_REGISTRY<br/>src/data/__init__.py"]
        MR["MODEL_REGISTRY<br/>src/model/__init__.py"]
        METR["METRICS_REGISTRY<br/>src/evals/metrics/__init__.py"]
    end
    
    subgraph "Configuration System"
        HC["Hydra Config Resolver<br/>configs/"]
        EXP["Experiment Configs<br/>configs/experiment/"]
        COMP["Component Configs<br/>configs/trainer/, configs/model/, etc."]
    end
    
    subgraph "Entry Points"
        TRAIN["src/train.py<br/>load_trainer()"]
        EVAL["src/eval.py<br/>load_evaluator()"]
    end
    
    subgraph "Unlearning Methods"
        GA["GradAscent"]
        NPO["NPO"]
        DPO["DPO"]
        RMU["RMU"]
        WGA["WGA"]
        UNDIAL["UNDIAL"]
    end
    
    subgraph "Benchmarks"
        TOFU["TOFUEvaluator"]
        MUSE["MUSEEvaluator"]
        LMEVAL["LMEvalEvaluator"]
    end
    
    TR --> TRAIN
    DR --> TRAIN
    MR --> TRAIN
    METR --> EVAL
    
    HC --> TRAIN
    HC --> EVAL
    EXP --> HC
    COMP --> HC
    
    GA --> TR
    NPO --> TR
    DPO --> TR
    RMU --> TR
    WGA --> TR
    UNDIAL --> TR
    
    TOFU --> METR
    MUSE --> METR
    LMEVAL --> METR
```

Sources: [src/trainer/__init__.py:24-28](), [README.md:77-88](), [docs/experiments.md:10-14]()

### Experiment Execution Flow

The framework follows a consistent pattern for executing experiments through configuration composition:

```mermaid
flowchart TD
    subgraph "Configuration Composition"
        CMD["Command Line<br/>python src/train.py"]
        BASE["Base Config<br/>configs/unlearn.yaml"]
        EXP["Experiment Config<br/>configs/experiment/unlearn/tofu/default.yaml"]
        OVER["Parameter Overrides<br/>trainer=NPO, forget_split=forget10"]
    end
    
    subgraph "Component Loading"
        HYDRA["hydra.compose()"]
        LT["load_trainer()<br/>src/trainer/__init__.py:48"]
        LM["load_model()<br/>src/model/__init__.py"]
        LD["load_dataset()<br/>src/data/__init__.py"]
    end
    
    subgraph "Execution"
        TRAIN_LOOP["trainer.train()"]
        EVAL_LOOP["trainer.evaluate()"]
        SAVE["Save to saves/unlearn/task_name/"]
    end
    
    CMD --> HYDRA
    BASE --> HYDRA
    EXP --> HYDRA
    OVER --> HYDRA
    
    HYDRA --> LT
    HYDRA --> LM
    HYDRA --> LD
    
    LT --> TRAIN_LOOP
    TRAIN_LOOP --> EVAL_LOOP
    EVAL_LOOP --> SAVE
```

Sources: [docs/experiments.md:32-62](), [src/train.py](), [src/trainer/__init__.py:48-83]()

## Basic Usage Patterns

### Running an Unlearning Experiment

The most common workflow involves training a model to "unlearn" specific information using one of the supported methods:

```bash
python src/train.py --config-name=unlearn.yaml \
  experiment=unlearn/tofu/default \
  forget_split=forget10 retain_split=retain90 \
  trainer=GradAscent \
  task_name=SAMPLE_UNLEARN
```

This command:
- Uses the base unlearning configuration from [configs/unlearn.yaml]()
- Loads experiment settings from [configs/experiment/unlearn/tofu/default.yaml]()
- Selects the `GradAscent` trainer from [TRAINER_REGISTRY](src/trainer/__init__.py:24)
- Sets data splits for forget/retain partitions
- Saves results to `saves/unlearn/SAMPLE_UNLEARN/`

### Running an Evaluation

After training, evaluate the unlearned model using benchmark-specific metrics:

```bash
python src/eval.py \
  experiment=eval/tofu/default \
  model.model_args.pretrained_model_name_or_path=saves/unlearn/SAMPLE_UNLEARN \
  retain_logs_path=saves/eval/tofu_retain90/TOFU_EVAL.json \
  task_name=SAMPLE_EVAL
```

This loads the trained model and evaluates it using the TOFU benchmark metrics, comparing against retain model performance.

Sources: [README.md:142-172](), [docs/experiments.md:32-44]()

## Configuration System Fundamentals

### Hydra Configuration Composition

The framework uses Hydra's composition features to build flexible experiment configurations. Each component type has its own configuration directory:

| Component Type | Config Directory | Registry |
|----------------|-----------------|----------|
| Trainers | `configs/trainer/` | `TRAINER_REGISTRY` |
| Models | `configs/model/` | `MODEL_REGISTRY` |
| Datasets | `configs/data/` | `DATASET_REGISTRY` |
| Evaluation | `configs/eval/` | `METRICS_REGISTRY` |

### Experiment Configuration Structure

Experiment configs in [configs/experiment/]() define complete experimental setups:

```yaml
# configs/experiment/unlearn/tofu/default.yaml
defaults:
  - /trainer: GradAscent
  - /model: Llama-3.2-1B-Instruct
  - /data: unlearn
  - /eval: tofu

forget_split: forget10
retain_split: retain90
task_name: tofu_unlearn_default
```

### Common Configuration Overrides

The most frequently overridden parameters are:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `trainer` | Select unlearning method | `trainer=NPO` |
| `model` | Choose model architecture | `model=Llama-3.2-3B-Instruct` |
| `forget_split/retain_split` | Data partitioning | `forget_split=forget05 retain_split=retain95` |
| `trainer.args.learning_rate` | Training hyperparameters | `trainer.args.learning_rate=5e-5` |
| `trainer.method_args` | Method-specific parameters | `trainer.method_args.beta=0.5` |

Sources: [docs/experiments.md:70-196](), [configs/experiment/]()

## Component Integration

### Trainer Registry System

The framework's extensibility comes from its registry system. New unlearning methods integrate by implementing a trainer class and registering it:

```python
# From src/trainer/__init__.py:87-101
_register_trainer(Trainer)
_register_trainer(FinetuneTrainer)
_register_trainer(GradAscent)
_register_trainer(NPO)
_register_trainer(DPO)
_register_trainer(RMU)
# ... other methods
```

Each trainer implements the unlearning algorithm's loss computation and training loop. For example, `NPO` uses [compute_dpo_loss](src/trainer/utils.py:48-68) while `WGA` uses [compute_wga_loss](src/trainer/utils.py:103-116).

### Dataset and Evaluation Pipeline

The framework supports multiple benchmark datasets through the dataset registry:

```python
# Dataset types supported
QADataset          # Question-answer format
UnlearnDataset     # Forget/retain splits  
MUSEDataset        # MUSE benchmark format
TOFUDataset        # TOFU benchmark format
```

Evaluation follows a similar pattern with benchmark-specific evaluators that aggregate multiple metrics:

```python
# Evaluator classes in src/evals/
TOFUEvaluator      # TOFU benchmark evaluation
MUSEEvaluator      # MUSE benchmark evaluation  
LMEvalEvaluator    # lm-evaluation-harness integration
```

Sources: [src/trainer/__init__.py:86-101](), [src/data/__init__.py](), [src/evals/__init__.py]()

## Next Steps

This overview covers the essential patterns for using OpenUnlearning. For specific workflows:

- **First-time users**: See [Quick Start Guide](#2.1) for a step-by-step walkthrough
- **Data preparation**: See [Data Setup and Preparation](#2.2) for dataset configuration
- **Advanced usage**: See [Basic Experiment Workflows](#2.3) for common experimental patterns
- **Method development**: See [Adding New Methods](#7.2) for implementing custom unlearning algorithms

Sources: [README.md:111-185](), [docs/experiments.md](), [docs/evaluation.md]()

---

