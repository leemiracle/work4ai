<!-- source: DeepWiki mcp.deepwiki.com · repo locuslab/open-unlearning · page 5 Running Experiments · fetched 2026-11-28 -->

# Running Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/experiment/examples/muse_unlearn.yaml](configs/experiment/examples/muse_unlearn.yaml)
- [configs/experiment/examples/tofu_eval.yaml](configs/experiment/examples/tofu_eval.yaml)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/experiments.md](docs/experiments.md)
- [docs/hydra.md](docs/hydra.md)
- [src/model/__init__.py](src/model/__init__.py)
- [src/trainer/base.py](src/trainer/base.py)

</details>



This document provides a comprehensive guide to executing experiments in the open-unlearning framework, covering configuration patterns, command-line workflows, and result analysis. It focuses on the practical aspects of running training, unlearning, and evaluation experiments using the framework's Hydra-based configuration system.

For detailed information about advanced configuration techniques, see [Experiment Configuration](#5.1). For training-specific details, see [Training and Unlearning](#5.2). For evaluation workflows, see [Evaluation Workflows](#5.3). For reproducibility guidelines, see [Reproducibility and Best Practices](#5.4).

## Experiment Architecture Overview

The framework orchestrates experiments through a coordinated system of registries, configuration composition, and execution scripts. The following diagram shows how the core components interact during experiment execution:

### Experiment Execution Flow

```mermaid
flowchart TD
    subgraph "Entry Points"
        TRAIN["src/train.py"]
        EVAL["src/eval.py"]
    end
    
    subgraph "Configuration System"
        HYDRA["Hydra ConfigResolver"]
        BASE_CONFIGS["Base Configs<br/>train.yaml<br/>eval.yaml<br/>unlearn.yaml"]
        EXP_CONFIGS["Experiment Configs<br/>configs/experiment/"]
        OVERRIDES["Command Line<br/>Overrides"]
    end
    
    subgraph "Component Registries"
        TR["TRAINER_REGISTRY"]
        DR["DATASET_REGISTRY"] 
        MR["MODEL_REGISTRY"]
        METR["METRICS_REGISTRY"]
    end
    
    subgraph "Runtime Components"
        MODEL["get_model()"]
        TRAINER["Trainer Instance"]
        DATA["Dataset Loaders"]
        EVAL_SYS["Evaluator System"]
    end
    
    subgraph "Output Management"
        PATHS["paths.output_dir"]
        SAVES["saves/${mode}/${task_name}"]
        LOGS["Logs & Checkpoints"]
        RESULTS["Evaluation Results"]
    end
    
    TRAIN --> HYDRA
    EVAL --> HYDRA
    BASE_CONFIGS --> HYDRA
    EXP_CONFIGS --> HYDRA
    OVERRIDES --> HYDRA
    
    HYDRA --> TR
    HYDRA --> DR
    HYDRA --> MR
    HYDRA --> METR
    
    TR --> TRAINER
    MR --> MODEL
    DR --> DATA
    METR --> EVAL_SYS
    
    TRAINER --> PATHS
    EVAL_SYS --> PATHS
    PATHS --> SAVES
    SAVES --> LOGS
    SAVES --> RESULTS
```

**Sources:** [docs/experiments.md:10-14](), [src/train.py](), [src/eval.py](), [src/model/__init__.py:13-18]()

### Configuration to Code Mapping

```mermaid
flowchart LR
    subgraph "YAML Configuration Space"
        MODEL_CFG["model:<br/>Llama-3.2-1B-Instruct"]
        TRAINER_CFG["trainer:<br/>NPO"]
        DATA_CFG["data:<br/>unlearn"]
        EVAL_CFG["eval:<br/>muse"]
    end
    
    subgraph "Registry Resolution"
        MODEL_REG["MODEL_REGISTRY<br/>AutoModelForCausalLM"]
        TRAINER_REG["TRAINER_REGISTRY<br/>NPOTrainer"]
        DATA_REG["DATASET_REGISTRY<br/>QADataset<br/>PretrainingDataset"]
        EVAL_REG["METRICS_REGISTRY<br/>rouge<br/>probability"]
    end
    
    subgraph "Runtime Instances"
        MODEL_INST["model instance<br/>+ tokenizer"]
        TRAINER_INST["trainer.handler<br/>class instance"]
        DATA_INST["data loaders<br/>forget/retain splits"]
        EVAL_INST["evaluator.metrics<br/>metric handlers"]
    end
    
    MODEL_CFG --> MODEL_REG
    TRAINER_CFG --> TRAINER_REG
    DATA_CFG --> DATA_REG
    EVAL_CFG --> EVAL_REG
    
    MODEL_REG --> MODEL_INST
    TRAINER_REG --> TRAINER_INST
    DATA_REG --> DATA_INST
    EVAL_REG --> EVAL_INST
```

**Sources:** [src/model/__init__.py:13-18](), [src/trainer/__init__.py](), [docs/experiments.md:70-195]()

## Basic Experiment Workflow

### Command Structure

All experiments follow a consistent command pattern using the entry points `src/train.py` or `src/eval.py` with Hydra configuration composition:

```bash
python src/train.py --config-name=<base_config> experiment=<exp_config> task_name=<identifier>
```

The framework provides three base configuration modes:

| Base Config | Purpose | Entry Point |
|-------------|---------|-------------|
| `train.yaml` | Standard supervised finetuning | [src/train.py]() |
| `unlearn.yaml` | Unlearning experiments | [src/train.py]() |
| `eval.yaml` | Model evaluation | [src/eval.py]() |

**Sources:** [docs/experiments.md:32-62]()

### Example Command Patterns

#### Basic Unlearning Experiment
```bash
python src/train.py --config-name=unlearn.yaml \
  experiment=unlearn/tofu/default \
  task_name=SAMPLE_UNLEARN
```

#### Evaluation with Custom Model
```bash
python src/eval.py --config-name=eval.yaml \
  experiment=eval/muse/default \
  model.model_args.pretrained_model_name_or_path=saves/unlearn/my_model \
  task_name=SAMPLE_EVAL
```

#### Advanced Configuration Override
```bash
python src/train.py --config-name=unlearn.yaml \
  experiment=unlearn/muse/default \
  trainer=NPO trainer.method_args.beta=0.5 \
  data_split=Books forget_split=forget01 \
  task_name=npo_books_experiment
```

**Sources:** [docs/experiments.md:34-62]()

## Configuration Composition System

### Core Configuration Components

The framework uses hierarchical configuration composition where experiment configs combine base settings with component-specific overrides:

| Component Type | Config Location | Registry | Purpose |
|----------------|----------------|----------|---------|
| Models | `configs/model/` | `MODEL_REGISTRY` | Model and tokenizer settings |
| Trainers | `configs/trainer/` | `TRAINER_REGISTRY` | Training algorithms and hyperparameters |
| Data | `configs/data/` | `DATASET_REGISTRY` | Dataset loading and preprocessing |
| Evaluation | `configs/eval/` | `METRICS_REGISTRY` | Evaluation metrics and benchmarks |

**Sources:** [docs/experiments.md:70-195](), [docs/hydra.md:60-97]()

### Common Override Patterns

#### Model Configuration
```bash
# Change model variant
model=Llama-3.1-8B-Instruct

# Override model path
model.model_args.pretrained_model_name_or_path=path/to/checkpoint

# Modify tokenizer settings
model.tokenizer_args.pretrained_model_name_or_path=meta-llama/Llama-2-7b-hf
```

#### Trainer Configuration
```bash
# Select unlearning method
trainer=NPO

# Override hyperparameters
trainer.args.learning_rate=1e-5 trainer.args.num_train_epochs=5

# Method-specific parameters
trainer.method_args.gamma=2.0 trainer.method_args.retain_loss_type=KL
```

#### Data Configuration
```bash
# Set data splits
data_split=Books forget_split=forget05 retain_split=retain95

# Override anchor dataset
data.anchor=forget
```

**Sources:** [docs/experiments.md:78-195]()

## Output Directory Structure

### Automatic Path Construction

The framework constructs output directories based on the experiment mode and task name:

```
saves/${mode}/${task_name}/
├── checkpoints/           # Model checkpoints (if saving enabled)
├── logs/                 # Training logs and tensorboard files
├── evals/               # Evaluation results and metrics
│   ├── TOFU_EVAL.json   # Benchmark-specific results
│   ├── MUSE_EVAL.json   
│   └── *_SUMMARY.json   # Aggregated summaries
└── config.yaml          # Resolved experiment configuration
```

The `mode` variable is automatically set based on the base configuration:
- `mode=train` for `train.yaml`
- `mode=unlearn` for `unlearn.yaml`  
- `mode=eval` for `eval.yaml`

**Sources:** [docs/experiments.md:14](), [configs/experiment/examples/tofu_eval.yaml:114-119]()

### Path Customization

Override default paths using the `paths` configuration group:

```bash
# Custom output directory
paths.output_dir=/custom/path/saves/${mode}/${task_name}

# Environment-based paths
paths.output_dir=$SCRATCH/experiments/${task_name}
```

**Sources:** [docs/experiments.md:189-194]()

## Distributed Training Support

### Multi-GPU Execution

The framework supports distributed training through Accelerate with DeepSpeed integration:

```bash
CUDA_VISIBLE_DEVICES=0,1 accelerate launch \
  --config_file configs/accelerate/default_config.yaml \
  --main_process_port 18765 \
  src/train.py --config-name=unlearn.yaml \
  experiment=unlearn/muse/default \
  task_name=DISTRIBUTED_TRAIN
```

### Important Distributed Training Constraints

- **Evaluation Limitation**: Multi-process training cannot run evaluations during training due to [src/trainer/base.py:49-52]()
- **Checkpoint Evaluation**: Use single-GPU evaluation on saved checkpoints:

```bash
CUDA_VISIBLE_DEVICES=0 python src/eval.py \
  experiment=eval/muse/default \
  model.model_args.pretrained_model_name_or_path=saves/unlearn/my_checkpoint \
  task_name=POST_TRAINING_EVAL
```

**Sources:** [docs/experiments.md:214-232]()

## Integration with Evaluation System

### Inline Evaluation During Training

The `FinetuneTrainer` base class supports running evaluations during training when using single-process execution:

```mermaid
flowchart LR
    subgraph "Training Loop"
        TRAIN_STEP["Training Step"]
        EVAL_TRIGGER["Evaluation<br/>Trigger"]
        CHECKPOINT["Save Checkpoint"]
    end
    
    subgraph "Evaluation System"
        EVAL_DIR["checkpoint-{step}/evals/"]
        EVALUATORS["self.evaluators"]
        METRICS["Compute Metrics"]
        LOGS["Log Results"]
    end
    
    TRAIN_STEP --> EVAL_TRIGGER
    EVAL_TRIGGER --> EVALUATORS
    EVALUATORS --> EVAL_DIR
    EVAL_DIR --> METRICS
    METRICS --> LOGS
    EVAL_TRIGGER --> CHECKPOINT
```

This integration is controlled by the trainer configuration:
- `trainer.args.eval_strategy=epoch` enables per-epoch evaluation
- `trainer.args.eval_on_start=true` runs evaluation before training begins

**Sources:** [src/trainer/base.py:21-58](), [docs/experiments.md:65-67]()

### Post-Training Evaluation

For comprehensive evaluation after training completion, use dedicated evaluation experiments:

```bash
# Evaluate trained model
python src/eval.py experiment=eval/tofu/default \
  model.model_args.pretrained_model_name_or_path=saves/unlearn/my_experiment \
  task_name=final_evaluation
```

**Sources:** [docs/experiments.md:229-232]()

This comprehensive experiment execution framework provides flexible configuration composition, robust distributed training support, and integrated evaluation workflows for conducting reproducible unlearning research.

---

