# Page: Home

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)
- [.gitignore](.gitignore)
- [PRM/eval/README.md](PRM/eval/README.md)
- [PRM/finetune.py](PRM/finetune.py)

</details>



## Purpose and Scope

This documentation covers the **PURE repository**, a comprehensive system for training and evaluating Process Reward Models (PRMs) for mathematical reasoning tasks. PURE is built on the VERL (Versatile Reinforcement Learning) framework and provides end-to-end workflows for:

- Training PRMs using supervised fine-tuning and reinforcement learning algorithms
- Evaluating PRMs on mathematical reasoning benchmarks
- Large-scale distributed training with multi-GPU support
- Continuous integration and testing of training pipelines

For specific training methodologies, see [Training System](#2). For evaluation procedures, see [Evaluation System](#3). For infrastructure setup, see [Infrastructure & Environment](#5). For development guidelines, see [Developer Guide](#6).

**Sources:** [PRM/eval/README.md:1-29](), [PRM/finetune.py:1-111](), [.github/workflows/e2e_gsm8k.yml:1-87]()

---

## What is PURE?

PURE is a Process Reward Model training framework that enables training neural networks to evaluate the correctness of intermediate reasoning steps in mathematical problem-solving. The system integrates multiple state-of-the-art ML frameworks and provides flexible configuration options for different training scenarios.

**Key capabilities:**

| Capability | Description |
|------------|-------------|
| **PRM Training** | Token-level classification models using `PRMTrainer` from TRL library |
| **Multiple Algorithms** | Support for PPO, GRPO, and ReMax reinforcement learning algorithms |
| **Reward Models** | Function-based and model-based reward evaluation |
| **Large-Scale Training** | Integration with Megatron-LM, DeepSpeed, and Ray for distributed training |
| **Comprehensive Evaluation** | ProcessBench, PRMBench, and Best-of-N evaluation methodologies |
| **Extensive Testing** | 15 GitHub Actions workflows validating all configurations |

**Sources:** [PRM/finetune.py:1-111](), [.github/workflows/e2e_gsm8k.yml:1-87]()

---

## System Architecture Overview

The following diagram shows the major systems in PURE and their relationships, mapped to concrete code entities:

```mermaid
graph TB
    subgraph "Training Core"
        FT["PRM/finetune.py<br/>PRMTrainer"]
        CONFIG["verl/trainer/config/*.yaml<br/>Training Configurations"]
    end
    
    subgraph "VERL Framework Integration"
        VERL["verl package<br/>RL Training Infrastructure"]
        VLLM["vLLM 0.6.3<br/>Fast Inference Engine"]
        RAY["Ray 2.10<br/>Distributed Computing"]
    end
    
    subgraph "Data Processing"
        GSM8K_PREP["examples/data_preprocess/gsm8k.py"]
        DATASETS["HuggingFace Datasets<br/>trl-lib/math_shepherd"]
    end
    
    subgraph "Evaluation Tools"
        PROCESSBENCH["PRM/eval/process_bench.py<br/>Multi-GPU Evaluation"]
        BON["PRM/eval/bon.py<br/>Best-of-N Selection"]
        PRMBENCH["PRM/eval/mr_eval/<br/>PRMBench Integration"]
    end
    
    subgraph "Testing Infrastructure"
        E2E_GSM8K[".github/workflows/e2e_gsm8k.yml<br/>9 Test Configurations"]
        E2E_SFT[".github/workflows/e2e_sft.yml"]
        E2E_LORA[".github/workflows/e2e_lora.yml"]
        UNIT_TESTS["Unit Tests<br/>dataset.yml, model.yml, ray_test.yml"]
    end
    
    CONFIG --> FT
    DATASETS --> GSM8K_PREP
    GSM8K_PREP --> FT
    FT --> VERL
    VERL --> VLLM
    VERL --> RAY
    
    FT --> PROCESSBENCH
    FT --> BON
    FT --> PRMBENCH
    
    E2E_GSM8K -.validates.-> FT
    E2E_SFT -.validates.-> FT
    E2E_LORA -.validates.-> FT
    UNIT_TESTS -.validates.-> VERL
```

**Diagram: PURE System Architecture with Code Entity Mapping**

This architecture shows how the core PRM training system (`PRMTrainer` in [PRM/finetune.py:92-97]()) integrates with the VERL framework for distributed training, leverages vLLM and Ray for efficient computation, and is validated by comprehensive test suites.

**Sources:** [PRM/finetune.py:1-111](), [PRM/eval/README.md:1-29](), [.github/workflows/e2e_gsm8k.yml:1-87]()

---

## Core Training Pipeline

The training pipeline transforms datasets through preprocessing into trained PRM checkpoints. The following diagram maps this flow to specific code entities:

```mermaid
graph LR
    subgraph "Input Data"
        DS["trl-lib/math_shepherd<br/>HuggingFace Dataset"]
        GSM8K["GSM8K Dataset"]
    end
    
    subgraph "Preprocessing"
        PREP["examples/data_preprocess/gsm8k.py<br/>Dataset Preparation"]
    end
    
    subgraph "Model Loading"
        LOADER["AutoModelForTokenClassification<br/>from_pretrained"]
        TOK["AutoTokenizer<br/>from_pretrained"]
    end
    
    subgraph "Training Execution"
        TRAINER["PRMTrainer<br/>(TRL Library)"]
        ARGS["PRMConfig<br/>max_length, max_completion_length"]
    end
    
    subgraph "Training Scripts"
        FUNC_RM["tests/e2e/run_qwen_gsm8k_function_rm.sh"]
        MODEL_RM["tests/e2e/run_qwen_gsm8k_model_rm.sh"]
        GRPO["tests/e2e/run_qwen_gsm8k_function_rm_grpo.sh"]
    end
    
    subgraph "Output"
        CKPT["~/ckpt/<br/>Model Checkpoints"]
        WANDB["W&B Project<br/>PRM_Math_Shepherd"]
    end
    
    DS --> PREP
    GSM8K --> PREP
    PREP --> TRAINER
    LOADER --> TRAINER
    TOK --> TRAINER
    ARGS --> TRAINER
    
    FUNC_RM -.executes.-> TRAINER
    MODEL_RM -.executes.-> TRAINER
    GRPO -.executes.-> TRAINER
    
    TRAINER --> CKPT
    TRAINER --> WANDB
```

**Diagram: Training Pipeline Code Entity Flow**

The pipeline begins with dataset loading ([PRM/finetune.py:46-47]()), processes through `gsm8k.py` preprocessing ([.github/workflows/e2e_gsm8k.yml:47-49]()), and executes via `PRMTrainer` ([PRM/finetune.py:92-97]()). Training is configured via `PRMConfig` ([PRM/finetune.py:24-28]()) and outputs checkpoints to `~/ckpt/` directory ([.github/workflows/e2e_gsm8k.yml:58]()).

**Sources:** [PRM/finetune.py:42-105](), [.github/workflows/e2e_gsm8k.yml:46-86]()

---

## Execution Environment

PURE runs on specialized hardware with containerized environments. The following table shows the execution stack:

| Layer | Component | Specification |
|-------|-----------|---------------|
| **Hardware** | Self-hosted runners | `l20-0`, `l20-1` with 8x L20 GPUs each |
| **Container** | Base image | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` |
| **Framework** | PyTorch | 2.4.0 with CUDA 12.4 |
| **Inference** | vLLM | 0.6.3 |
| **Distribution** | Ray | 2.10 |
| **Optimization** | Transformer Engine | 1.7 |
| **Resources** | Shared memory | 10GB per container |
| **Network** | Proxy support | HTTP/HTTPS with `NO_PROXY` for localhost |
| **Storage** | Checkpoints | `~/ckpt/` directory |
| **Tracking** | Experiment logs | Weights & Biases project `PRM_Math_Shepherd` |

**Sources:** [.github/workflows/e2e_gsm8k.yml:29-37](), [PRM/finetune.py:56]()

---

## Key Training Configurations

PURE supports multiple training configurations tested via end-to-end workflows. The following table maps configurations to their test scripts:

| Configuration | Test Script | Key Features |
|--------------|-------------|--------------|
| Function RM + rmpad | `run_qwen_gsm8k_function_rm.sh` | Standard PPO with function-based rewards |
| Function RM without rmpad | `run_qwen_gsm8k_function_rm_no_rmpad.sh` | No padding removal optimization |
| Function RM + GRPO | `run_qwen_gsm8k_function_rm_grpo.sh` | Generalized reward policy optimization |
| Function RM + ReMax | `run_qwen_gsm8k_function_rm_remax.sh` | ReMax RL algorithm |
| Model RM + rmpad | `run_qwen_gsm8k_model_rm.sh` | Model-based reward evaluation |
| Model RM without rmpad | `run_qwen_gsm8k_model_rm_no_rmpad.sh` | Model-based without optimization |
| Model RM + Ulysses | `run_qwen_gsm8k_model_rm_ulysses.sh` | Sequence parallelism (sp=2) |
| Model RM + Seq Balance | `run_qwen_gsm8k_model_rm_seq_balance.sh` | Dynamic batch size balancing |
| Model RM + Liger Kernel | `run_qwen_gsm8k_model_rm_liger_kernel.sh` | GPU kernel optimization |

All configurations are validated in the `e2e_gsm8k` workflow ([.github/workflows/e2e_gsm8k.yml:50-86]()).

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86]()

---

## Evaluation Methodologies

PURE provides three evaluation approaches for trained PRMs:

### ProcessBench Multi-GPU Evaluation

```bash
torchrun --nproc_per_node=4 process_bench.py \
  --model jinachris/PURE-PRM-7B \
  --batch_size 24 \
  --num_of_workers 4 \
  --separator "\n"
```

Script: [PRM/eval/process_bench.py]()  
Features: Multi-GPU support, batch inference, parallel worker processing  
Benchmarks: GSM8K, MATH, OlympiadBench, OmniMath

### PRMBench Integration

```bash
bash mr_eval/scripts/examples/direct_run.sh
```

Script: [PRM/eval/mr_eval/]()  
Integration: Official PRMBench repository implementation

### Best-of-N Selection

```bash
python bon.py
```

Script: [PRM/eval/bon.py]()  
Note: Single-GPU implementation (optimization opportunities available)

**Sources:** [PRM/eval/README.md:1-29]()

---

## Repository Structure

Key directories and their purposes:

```
PURE/
├── PRM/
│   ├── finetune.py              # Core PRMTrainer implementation
│   └── eval/                    # Evaluation scripts
│       ├── process_bench.py     # Multi-GPU ProcessBench eval
│       ├── bon.py               # Best-of-N evaluation
│       └── mr_eval/             # PRMBench integration
├── examples/
│   └── data_preprocess/
│       └── gsm8k.py             # Dataset preprocessing
├── tests/
│   └── e2e/                     # End-to-end test scripts
│       ├── run_qwen_gsm8k_*.sh  # Training test scripts
├── verl/
│   └── trainer/
│       └── config/              # Training configurations (YAML)
└── .github/
    └── workflows/               # 15 CI/CD workflow files
        ├── e2e_gsm8k.yml        # GSM8K E2E tests (9 configs)
        ├── e2e_sft.yml          # SFT tests
        ├── e2e_lora.yml         # LoRA tests
        └── ...                  # Other test workflows
```

**Sources:** [PRM/finetune.py:1](), [PRM/eval/README.md:1](), [.github/workflows/e2e_gsm8k.yml:1](), [.gitignore:1-117]()

---

## Training Arguments

The `PRMConfig` class extends HuggingFace training arguments with PRM-specific parameters:

| Argument | Default | Description |
|----------|---------|-------------|
| `model_name_or_path` | `"Qwen/Qwen2-0.5B"` | Base model for PRM training |
| `train_data_path` | `"trl-lib/math_shepherd"` | Training dataset path |
| `max_length` | `128000` | Maximum sequence length |
| `max_completion_length` | `8000` | Maximum completion length |
| `fix_llm` | `False` | Freeze LLM layers except last layer |
| `cache_dir` | `None` | Cache directory for models |

Configuration is handled via `transformers.HfArgumentParser` ([PRM/finetune.py:58-67]()) and passed to `PRMTrainer` ([PRM/finetune.py:92-97]()).

**Sources:** [PRM/finetune.py:11-28]()

---

## Continuous Integration

PURE employs a comprehensive CI/CD strategy with 15 GitHub Actions workflows. The primary E2E test suite (`e2e_gsm8k.yml`) validates 9 training configurations on self-hosted L20 runners:

**Workflow trigger conditions:**
- Push to `main` or `v0.2.x` branches ([.github/workflows/e2e_gsm8k.yml:6-9]())
- Pull requests to `main` or `v0.2.x` branches ([.github/workflows/e2e_gsm8k.yml:13-16]())
- Changes to Python files or training configurations ([.github/workflows/e2e_gsm8k.yml:17-20]())

**Test execution:**
1. Dataset preparation: `python3 examples/data_preprocess/gsm8k.py` ([.github/workflows/e2e_gsm8k.yml:47-49]())
2. Nine sequential training tests with Ray restart between each ([.github/workflows/e2e_gsm8k.yml:50-86]())
3. Checkpoint cleanup after checkpoint persistence tests ([.github/workflows/e2e_gsm8k.yml:58]())

For detailed testing documentation, see [CI/CD & Testing Infrastructure](#4).

**Sources:** [.github/workflows/e2e_gsm8k.yml:1-87]()

---

## Model Output and Artifacts

Training produces several artifact types, excluded from version control via `.gitignore`:

| Artifact Type | Pattern | Location |
|---------------|---------|----------|
| Model checkpoints | `**/*.pt`, `**/*.ckpt` | `~/ckpt/` directory |
| Checkpoint directories | `**/checkpoints` | Training output dirs |
| Experiment logs | `**/wandb` | Local WandB cache |
| Training outputs | `**/outputs` | Training run outputs |
| Downloaded models | `**/*.tar.gz` | Cache directories |
| Lock files | `*.lock` | Distributed training locks |

Artifacts are tracked in Weights & Biases under project `PRM_Math_Shepherd` ([PRM/finetune.py:56]()).

**Sources:** [.gitignore:1-117](), [PRM/finetune.py:56]()

---

## Quick Start Reference

For new users, the recommended path through the documentation:

1. **Setup Environment**: Start with [Infrastructure & Environment](#5) to configure hardware and containers
2. **Run First Training**: Follow [PRM Training](#2.1) for basic PRM training with `PRMTrainer`
3. **Explore Configurations**: Review [Training Configurations](#2.6) for optimization options
4. **Evaluate Models**: Use [ProcessBench Evaluation](#3.1) to assess trained models
5. **Run Tests**: Consult [Testing Strategy](#4.1) to validate your setup
6. **Contribute**: Reference [Developer Guide](#6) for contribution guidelines

**Sources:** [PRM/finetune.py:1-111](), [PRM/eval/README.md:1-29]()

---

## External Resources

| Resource | URL | Purpose |
|----------|-----|---------|
| **GitHub Repository** | https://github.com/CJReinforce/PURE | Source code |
| **Official PRM Model** | `jinachris/PURE-PRM-7B` | Pre-trained 7B parameter PRM |
| **Training Dataset** | `trl-lib/math_shepherd` | HuggingFace dataset for PRM training |
| **WandB Project** | `PRM_Math_Shepherd` | Experiment tracking dashboard |
| **Base Container** | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` | Docker image with ML stack |

**Sources:** [PRM/finetune.py:13-18](), [PRM/eval/README.md:9](), [.github/workflows/e2e_gsm8k.yml:36]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)
- [.github/workflows/e2e_sft.yml](.github/workflows/e2e_sft.yml)
- [PRM/ds_config_zero2.json](PRM/ds_config_zero2.json)
- [PRM/finetune.py](PRM/finetune.py)

</details>



## Purpose and Scope

The Training System encompasses the core infrastructure for training Process Reward Models (PRMs) and fine-tuning language models for mathematical reasoning. This system is built on the VERL (Versatile Reinforcement Learning) framework and supports multiple training methodologies including supervised fine-tuning, parameter-efficient fine-tuning, and reinforcement learning with various algorithms.

This document provides an architectural overview of the training system. For detailed information about specific training methodologies, see:
- **PRM Training** - [2.1](#2.1) for core PRM training using `PRMTrainer`
- **Supervised Fine-Tuning** - [2.2](#2.2) for SFT workflows and optimizations
- **LoRA & PEFT** - [2.3](#2.3) for parameter-efficient fine-tuning
- **Reinforcement Learning** - [2.4](#2.4) for RL algorithms (PPO, GRPO, ReMax)
- **Large-Scale Training** - [2.5](#2.5) for Megatron-LM integration
- **Training Configurations** - [2.6](#2.6) for comprehensive configuration options

For evaluation of trained models, see [Evaluation System](#3).

## Training System Architecture

The training system consists of three primary layers: the VERL framework integration, the training execution layer, and the optimization layer.

```mermaid
graph TB
    subgraph "Data Layer"
        GSM8K["gsm8k.py<br/>examples/data_preprocess/"]
        MATH500["math500 dataset"]
        SHEPHERD["trl-lib/math_shepherd"]
    end
    
    subgraph "VERL Framework Integration"
        VERL_TRAINER["VERL Trainer<br/>verl.trainer.*"]
        RAY_ENGINE["Ray Distributed<br/>ray.init()"]
        VLLM_ENGINE["vLLM Inference<br/>vllm 0.6.3"]
    end
    
    subgraph "Training Execution"
        PRM_TRAINER["PRMTrainer<br/>trl.PRMTrainer<br/>PRM/finetune.py"]
        SFT_SCRIPTS["SFT Scripts<br/>tests/sft/run_sft.sh<br/>examples/sft/gsm8k/"]
        RL_SCRIPTS["RL Scripts<br/>tests/e2e/run_qwen_gsm8k_*"]
        LORA_SCRIPTS["LoRA Scripts<br/>tests/e2e/run_*_lora.sh"]
        MEGATRON_SCRIPTS["Megatron Scripts<br/>tests/e2e/run_*_megatron.sh"]
    end
    
    subgraph "Optimization Layer"
        DEEPSPEED["DeepSpeed ZeRO-2<br/>ds_config_zero2.json"]
        FLASH_ATTN["Flash Attention<br/>v2.5.8 / latest"]
        LIGER["Liger Kernel<br/>GPU optimization"]
        ULYSSES["Sequence Parallel<br/>Ulysses sp=2"]
    end
    
    subgraph "Configuration"
        YAML_CONFIGS["YAML Configs<br/>verl/trainer/config/*.yaml"]
        CLI_ARGS["CLI Arguments<br/>ModelArguments<br/>DataArguments<br/>TrainingArguments"]
    end
    
    subgraph "Output"
        CHECKPOINTS["Checkpoints<br/>~/ckpt/<br/>~/ckpts/"]
        WANDB_LOGS["WandB Logs<br/>WANDB_PROJECT"]
    end
    
    GSM8K --> PRM_TRAINER
    SHEPHERD --> PRM_TRAINER
    MATH500 --> SFT_SCRIPTS
    
    PRM_TRAINER --> VERL_TRAINER
    SFT_SCRIPTS --> VERL_TRAINER
    RL_SCRIPTS --> VERL_TRAINER
    LORA_SCRIPTS --> VERL_TRAINER
    MEGATRON_SCRIPTS --> VERL_TRAINER
    
    VERL_TRAINER --> RAY_ENGINE
    VERL_TRAINER --> VLLM_ENGINE
    
    YAML_CONFIGS --> VERL_TRAINER
    CLI_ARGS --> PRM_TRAINER
    
    DEEPSPEED --> PRM_TRAINER
    DEEPSPEED --> SFT_SCRIPTS
    FLASH_ATTN --> VERL_TRAINER
    LIGER --> SFT_SCRIPTS
    LIGER --> RL_SCRIPTS
    ULYSSES --> SFT_SCRIPTS
    ULYSSES --> RL_SCRIPTS
    
    PRM_TRAINER --> CHECKPOINTS
    SFT_SCRIPTS --> CHECKPOINTS
    RL_SCRIPTS --> CHECKPOINTS
    
    PRM_TRAINER --> WANDB_LOGS
    VERL_TRAINER --> WANDB_LOGS
```

**Sources:** [PRM/finetune.py:1-111](), [.github/workflows/e2e_gsm8k.yml:1-87](), [.github/workflows/e2e_sft.yml:1-66](), [PRM/ds_config_zero2.json:1-52]()

## Core Training Infrastructure

### PRMTrainer

The `PRMTrainer` class from the TRL library serves as the foundation for PRM training. It is instantiated in [PRM/finetune.py:92-97]() with the following key components:

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| `model` | `AutoModelForTokenClassification` | [PRM/finetune.py:70-75]() |
| `processing_class` | `AutoTokenizer` | [PRM/finetune.py:81-86]() |
| `args` | `PRMConfig` (extends `TrainingArguments`) | [PRM/finetune.py:24-28]() |
| `train_dataset` | Loaded via `load_dataset()` | [PRM/finetune.py:46]() |
| `eval_dataset` | Loaded via `load_dataset()` | [PRM/finetune.py:47]() |

### Training Arguments

The training system uses a hierarchical argument structure defined through dataclasses:

```mermaid
graph LR
    subgraph "Argument Hierarchy"
        PARSER["HfArgumentParser<br/>transformers.HfArgumentParser"]
        
        MODEL_ARGS["ModelArguments<br/>@dataclass"]
        DATA_ARGS["DataArguments<br/>@dataclass"]
        TRAINING_ARGS["TrainingArguments<br/>extends PRMConfig"]
        
        MODEL_NAME["model_name_or_path<br/>default: Qwen/Qwen2-0.5B"]
        TRAIN_DATA["train_data_path<br/>default: trl-lib/math_shepherd"]
        MAX_LEN["max_length<br/>default: 128000"]
        FIX_LLM["fix_llm<br/>freeze base model"]
        
        PARSER --> MODEL_ARGS
        PARSER --> DATA_ARGS
        PARSER --> TRAINING_ARGS
        
        MODEL_ARGS --> MODEL_NAME
        DATA_ARGS --> TRAIN_DATA
        TRAINING_ARGS --> MAX_LEN
        TRAINING_ARGS --> FIX_LLM
    end
```

**Sources:** [PRM/finetune.py:11-28]()

### DeepSpeed Integration

The training system integrates DeepSpeed ZeRO-2 optimization for memory-efficient training. The configuration in `ds_config_zero2.json` provides:

| Feature | Configuration |
|---------|--------------|
| **Precision** | FP16/BF16 auto-detection |
| **Optimizer** | AdamW with auto learning rate |
| **Scheduler** | WarmupLR with auto parameters |
| **ZeRO Stage** | Stage 2 with gradient/optimizer partitioning |
| **Memory Optimization** | Overlapped communication, contiguous gradients |
| **Bucket Sizes** | 2e8 for allgather and reduce_scatter |

**Sources:** [PRM/ds_config_zero2.json:1-52]()

## Training Methodologies Overview

The training system supports multiple methodologies, each optimized for different use cases:

```mermaid
graph TD
    subgraph "Training Methodologies"
        START["Training Entry Point"]
        
        PRM["PRM Training<br/>PRM/finetune.py<br/>PRMTrainer"]
        SFT["Supervised Fine-Tuning<br/>tests/sft/run_sft.sh<br/>examples/sft/gsm8k/"]
        LORA["LoRA/PEFT<br/>Parameter-Efficient<br/>tests/e2e/*_lora.sh"]
        RL["Reinforcement Learning<br/>PPO/GRPO/ReMax<br/>tests/e2e/run_qwen_gsm8k_*"]
        MEGATRON["Megatron-LM<br/>Large-Scale Training<br/>tests/e2e/*_megatron.sh"]
        
        FUNC_RM["Function-based RM<br/>run_qwen_gsm8k_function_rm.sh"]
        MODEL_RM["Model-based RM<br/>run_qwen_gsm8k_model_rm.sh"]
        PPO_ALG["PPO Algorithm<br/>default"]
        GRPO_ALG["GRPO Algorithm<br/>_grpo.sh"]
        REMAX_ALG["ReMax Algorithm<br/>_remax.sh"]
        
        START --> PRM
        START --> SFT
        START --> LORA
        START --> RL
        START --> MEGATRON
        
        RL --> FUNC_RM
        RL --> MODEL_RM
        
        FUNC_RM --> PPO_ALG
        FUNC_RM --> GRPO_ALG
        FUNC_RM --> REMAX_ALG
        MODEL_RM --> PPO_ALG
    end
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86](), [.github/workflows/e2e_sft.yml:49-64]()

### Methodology Characteristics

| Methodology | Primary Use Case | Key Scripts | Configuration |
|-------------|------------------|-------------|---------------|
| **PRM Training** | Process reward model training from scratch | `PRM/finetune.py` | `PRMConfig`, DeepSpeed ZeRO-2 |
| **SFT** | Supervised fine-tuning on mathematical reasoning | `tests/sft/run_sft.sh` | Sequence parallelism, Liger kernel |
| **LoRA** | Memory-efficient fine-tuning | `tests/e2e/run_*_lora.sh` | PEFT library integration |
| **RL** | Policy optimization with reward models | `tests/e2e/run_qwen_gsm8k_*` | Function-based or model-based RM |
| **Megatron-LM** | Large-scale distributed training | `tests/e2e/*_megatron.sh` | Tensor/pipeline parallelism |

## Training Execution Flow

```mermaid
sequenceDiagram
    participant Data as "Data Preprocessing<br/>examples/data_preprocess/"
    participant Ray as "Ray Cluster<br/>ray stop/init"
    participant Script as "Training Script<br/>*.sh / finetune.py"
    participant Trainer as "Trainer<br/>PRMTrainer / VERL"
    participant Model as "Model<br/>AutoModelFor*"
    participant Optimizer as "Optimizer<br/>DeepSpeed / AdamW"
    participant Storage as "Storage<br/>~/ckpt/ ~/ckpts/"
    participant Logging as "Logging<br/>WandB"
    
    Data->>Data: "python3 examples/data_preprocess/gsm8k.py"
    Ray->>Ray: "ray stop --force"
    Script->>Ray: "Initialize Ray cluster"
    Script->>Trainer: "Instantiate trainer"
    Trainer->>Model: "Load model from HF Hub"
    Trainer->>Optimizer: "Initialize optimizer/scheduler"
    
    loop Training Loop
        Trainer->>Model: "Forward pass"
        Model->>Trainer: "Loss computation"
        Trainer->>Optimizer: "Backward pass"
        Optimizer->>Model: "Update parameters"
        Trainer->>Logging: "Log metrics to WandB"
    end
    
    Trainer->>Storage: "Save checkpoint"
    Trainer->>Storage: "Save trainer state"
    Script->>Ray: "ray stop --force"
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:46-86](), [PRM/finetune.py:55-107]()

## Training Configuration System

The training system uses multiple configuration mechanisms working in tandem:

```mermaid
graph TB
    subgraph "Configuration Sources"
        ENV["Environment Variables<br/>WANDB_PROJECT<br/>HF_HUB_ENABLE_HF_TRANSFER<br/>HTTP_PROXY/HTTPS_PROXY"]
        CLI["CLI Arguments<br/>--model_name_or_path<br/>--train_data_path<br/>--output_dir<br/>--max_length"]
        YAML["YAML Files<br/>verl/trainer/config/*.yaml"]
        JSON["DeepSpeed JSON<br/>ds_config_zero2.json"]
        SCRIPT["Shell Scripts<br/>tests/e2e/*.sh<br/>tests/sft/*.sh"]
    end
    
    subgraph "Configuration Processing"
        PARSER["HfArgumentParser<br/>parse_args_into_dataclasses()"]
        DEEPSPEED_INIT["DeepSpeed Initialize"]
        TRAINER_INIT["Trainer Initialization"]
    end
    
    subgraph "Runtime Configuration"
        MODEL_CONFIG["Model Config<br/>trust_remote_code<br/>use_cache<br/>requires_grad_"]
        TRAINING_CONFIG["Training Config<br/>gradient_accumulation<br/>train_batch_size<br/>learning_rate"]
        OPTIM_CONFIG["Optimization Config<br/>rmpad enabled/disabled<br/>sequence_parallel<br/>liger_kernel"]
    end
    
    ENV --> TRAINER_INIT
    CLI --> PARSER
    YAML --> TRAINER_INIT
    JSON --> DEEPSPEED_INIT
    SCRIPT --> CLI
    SCRIPT --> ENV
    
    PARSER --> TRAINER_INIT
    DEEPSPEED_INIT --> TRAINER_INIT
    
    TRAINER_INIT --> MODEL_CONFIG
    TRAINER_INIT --> TRAINING_CONFIG
    TRAINER_INIT --> OPTIM_CONFIG
```

**Sources:** [PRM/finetune.py:56-67](), [.github/workflows/e2e_gsm8k.yml:30-36](), [PRM/ds_config_zero2.json:1-52]()

### Configuration Workflow by Training Type

| Training Type | Primary Config File | Script Location | Key Parameters |
|--------------|---------------------|-----------------|----------------|
| **PRM** | CLI via `HfArgumentParser` | `PRM/finetune.py` | `model_name_or_path`, `train_data_path`, `max_length`, `fix_llm` |
| **SFT** | YAML + script args | `tests/sft/run_sft.sh` | `sequence_parallel`, `liger_kernel`, `rmpad` |
| **RL (Function RM)** | YAML + script args | `tests/e2e/run_qwen_gsm8k_function_rm*.sh` | RM type, algorithm (PPO/GRPO/ReMax), `rmpad` |
| **RL (Model RM)** | YAML + script args | `tests/e2e/run_qwen_gsm8k_model_rm*.sh` | RM type, `ulysses_sp`, `dynamic_batch`, `liger_kernel` |
| **Megatron** | YAML + Megatron config | `tests/e2e/*_megatron.sh` | Tensor/pipeline parallelism, model size |

## Optimization Techniques

The training system supports multiple optimization strategies that can be combined:

| Optimization | Purpose | Enabled Via | Compatible With |
|--------------|---------|-------------|-----------------|
| **rmpad** | Remove padding tokens for efficiency | Script flag | All RL training types |
| **Sequence Parallelism (Ulysses)** | Distribute long sequences across GPUs | `ulysses_sp=2` | Model-based RM, SFT |
| **Dynamic Batch Size** | Balance sequence lengths in batches | Script flag | Model-based RM |
| **Liger Kernel** | GPU kernel optimization | Script flag | SFT, RL training |
| **Flash Attention** | Memory-efficient attention | Auto-enabled | All training types |
| **DeepSpeed ZeRO-2** | Memory optimization via partitioning | `ds_config_zero2.json` | PRM training |
| **LoRA/PEFT** | Parameter-efficient fine-tuning | Separate scripts | Fine-tuning only |

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86](), [.github/workflows/e2e_sft.yml:53-64]()

## Checkpoint Management

### Checkpoint Storage Structure

Training produces checkpoints in standardized locations:

- **Default checkpoint directory**: `~/ckpt/`
- **SFT checkpoint directory**: `~/ckpts/`
- **Checkpoint content**: Model state dict, optimizer state, trainer state

### Checkpoint Operations

```mermaid
graph LR
    subgraph "Save Operations"
        TRAIN["Training Step"]
        SAVE_MODEL["safe_save_model_for_hf_trainer()<br/>PRM/finetune.py:31-39"]
        SAVE_STATE["trainer.save_state()"]
        DISK["~/ckpt/<br/>~/ckpts/"]
        
        TRAIN --> SAVE_MODEL
        TRAIN --> SAVE_STATE
        SAVE_MODEL --> DISK
        SAVE_STATE --> DISK
    end
    
    subgraph "Load Operations"
        PREV_CKPT["Previous Checkpoint<br/>~/ckpt/"]
        LOAD_SCRIPT["Training Script<br/>--resume_from_checkpoint"]
        NEXT_TRAIN["Next Training Run"]
        
        PREV_CKPT --> LOAD_SCRIPT
        LOAD_SCRIPT --> NEXT_TRAIN
    end
    
    subgraph "Cleanup"
        RM_CMD["rm -rf ~/ckpt/*<br/>rm -rf ~/ckpts/"]
    end
    
    DISK --> PREV_CKPT
    NEXT_TRAIN --> RM_CMD
```

The E2E test workflow demonstrates checkpoint continuity: [.github/workflows/e2e_gsm8k.yml:54-58]() saves a checkpoint in one step and loads it in the next step, then cleans up afterwards.

**Sources:** [PRM/finetune.py:31-39](), [PRM/finetune.py:99-105](), [.github/workflows/e2e_gsm8k.yml:54-58]()

## Training Execution Environment

### Container and GPU Configuration

Training executes in the `verlai/verl` Docker container with the following specifications:

| Component | Version/Configuration |
|-----------|----------------------|
| **Container Image** | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` |
| **PyTorch** | 2.4.0 with CUDA 12.4 |
| **vLLM** | 0.6.3 |
| **Ray** | 2.10 |
| **Transformer Engine** | 1.7 |
| **GPU Access** | `--gpus all` |
| **Shared Memory** | 10GB (`--shm-size=10g`) |
| **Hardware** | 8x L20 GPUs (self-hosted runners) |

**Sources:** [.github/workflows/e2e_gsm8k.yml:34-37](), [.github/workflows/e2e_sft.yml:34-37]()

### Environment Variables

Training scripts set critical environment variables:

```python
os.environ["WANDB_PROJECT"] = "PRM_Math_Shepherd"  # WandB logging
```

Additional environment variables from CI/CD:
- `HF_HUB_ENABLE_HF_TRANSFER=1` - Enables optimized HuggingFace transfers
- `HTTP_PROXY` / `HTTPS_PROXY` - Corporate proxy configuration
- `NO_PROXY="localhost,127.0.0.1"` - Proxy bypass for local services

**Sources:** [PRM/finetune.py:56](), [.github/workflows/e2e_gsm8k.yml:30-34]()

## Ray Cluster Management

Training scripts follow a consistent pattern for Ray cluster lifecycle:

```bash
ray stop --force  # Clean up any existing Ray processes
# ... execute training script ...
ray stop --force  # Clean up after training
```

This pattern ensures:
1. No stale Ray processes interfere with training
2. Clean resource allocation for each training run
3. Proper cleanup after training completion

**Sources:** [.github/workflows/e2e_gsm8k.yml:48-86]()

## Integration with Child Systems

The training system integrates with specialized subsystems documented in detail in child pages:

- **[PRM Training](#2.1)**: Uses `PRMTrainer` from TRL for process reward model training with Math Shepherd dataset
- **[Supervised Fine-Tuning](#2.2)**: Leverages VERL framework for SFT with sequence parallelism and loss matching validation
- **[LoRA & PEFT](#2.3)**: Employs parameter-efficient fine-tuning for memory-constrained scenarios
- **[Reinforcement Learning](#2.4)**: Implements PPO, GRPO, and ReMax algorithms with both function-based and model-based reward models
- **[Megatron-LM Integration](#2.5)**: Provides tensor and pipeline parallelism for training large-scale models (Deepseek, Qwen)
- **[Training Configurations](#2.6)**: Comprehensive configuration options including rmpad, Ulysses sequence parallelism, dynamic batching, and Liger kernel optimizations

For information about evaluating trained models, see the [Evaluation System](#3) documentation.

---

# Page: PRM Training

# PRM Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PRM/ds_config_zero2.json](PRM/ds_config_zero2.json)
- [PRM/finetune.py](PRM/finetune.py)

</details>



## Purpose and Scope

This document provides detailed documentation of the core Process Reward Model (PRM) training system. It covers the `PRMTrainer`-based training pipeline, command-line argument configuration, model initialization, data loading, and the training execution flow. This page focuses specifically on the PRM training implementation in [PRM/finetune.py]().

For information about:
- Supervised Fine-Tuning (SFT) workflows, see [Supervised Fine-Tuning](#2.2)
- LoRA/PEFT training, see [LoRA & PEFT](#2.3)
- Reinforcement Learning training, see [Reinforcement Learning](#2.4)
- Training configuration options (rmpad, sequence parallelism, etc.), see [Training Configurations](#2.6)
- End-to-end training tests, see [End-to-End Training Tests](#4.2)

## Overview

The PRM training system is built on top of the `PRMTrainer` class from the `trl` library. It trains Process Reward Models by fine-tuning language models for token classification tasks, where each token receives a reward score. The system uses `AutoModelForTokenClassification` from transformers and integrates with DeepSpeed ZeRO-2 for memory-efficient distributed training.

```mermaid
graph TD
    CLI["Command-Line Arguments"] --> Parser["HfArgumentParser"]
    Parser --> ModelArgs["ModelArguments"]
    Parser --> DataArgs["DataArguments"]
    Parser --> TrainArgs["TrainingArguments<br/>(PRMConfig)"]
    
    ModelArgs --> Loader["Model & Tokenizer Loading"]
    TrainArgs --> Loader
    
    Loader --> Model["AutoModelForTokenClassification"]
    Loader --> Tokenizer["AutoTokenizer"]
    
    DataArgs --> DataModule["make_supervised_data_module()"]
    DataModule --> TrainDS["train_dataset"]
    DataModule --> EvalDS["eval_dataset"]
    
    Model --> Trainer["PRMTrainer"]
    Tokenizer --> Trainer
    TrainDS --> Trainer
    EvalDS --> Trainer
    TrainArgs --> Trainer
    
    Trainer --> Train["trainer.train()"]
    Train --> Save["safe_save_model_for_hf_trainer()"]
    Train --> State["trainer.save_state()"]
    
    DeepSpeed["ds_config_zero2.json"] -.configures.-> Trainer
    WandB["Weights & Biases<br/>PRM_Math_Shepherd"] -.logs.-> Train
```

**Training Script Architecture**

Sources: [PRM/finetune.py:1-111]()

## Training Script Entry Point

The training process is initiated through the `train()` function, which orchestrates the entire training pipeline:

```mermaid
graph LR
    Start["train()"] --> EnvSetup["Set WANDB_PROJECT=<br/>PRM_Math_Shepherd"]
    EnvSetup --> ParseArgs["Parse Arguments<br/>HfArgumentParser"]
    ParseArgs --> LoadModel["Load Model<br/>AutoModelForTokenClassification"]
    LoadModel --> Freeze{"fix_llm?"}
    Freeze -->|Yes| FreezeOp["model.model.requires_grad_(False)"]
    Freeze -->|No| LoadTok["Load Tokenizer"]
    FreezeOp --> LoadTok
    LoadTok --> LoadData["Load Data Module"]
    LoadData --> CreateTrainer["Create PRMTrainer"]
    CreateTrainer --> TrainLoop["trainer.train()"]
    TrainLoop --> SaveState["trainer.save_state()"]
    SaveState --> SaveModel["safe_save_model_for_hf_trainer()"]
    SaveModel --> Cleanup["dist.destroy_process_group()"]
```

**Training Execution Flow**

Sources: [PRM/finetune.py:55-111]()

## Command-Line Arguments

The training script uses three dataclass groups for argument parsing via `HfArgumentParser`:

### ModelArguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `model_name_or_path` | `str` | `"Qwen/Qwen2-0.5B"` | Path or identifier for the base model to fine-tune |

Sources: [PRM/finetune.py:11-13]()

### DataArguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `train_data_path` | `str` | `"trl-lib/math_shepherd"` | Path or identifier for training dataset |
| `eval_data_path` | `str` | `None` | Path or identifier for evaluation dataset |
| `lazy_preprocess` | `bool` | `False` | Enable lazy preprocessing of data |

Sources: [PRM/finetune.py:16-20]()

### TrainingArguments (PRMConfig)

The `TrainingArguments` class extends `PRMConfig` from the `trl` library:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `cache_dir` | `str` | `None` | Directory for caching model/tokenizer files |
| `max_length` | `int` | `128000` | Maximum sequence length for input |
| `max_completion_length` | `int` | `8000` | Maximum length for model completions |
| `fix_llm` | `bool` | `False` | Freeze all LLM parameters except final classification layer |

Additional parameters inherited from `PRMConfig` include standard training arguments such as learning rate, batch size, number of epochs, optimizer settings, etc.

Sources: [PRM/finetune.py:23-28]()

## Model Configuration

### Model Initialization

The PRM training system uses `AutoModelForTokenClassification` to load the base model:

```mermaid
graph TD
    ModelPath["model_name_or_path"] --> AutoModel["AutoModelForTokenClassification.from_pretrained()"]
    CacheDir["cache_dir"] --> AutoModel
    TrustCode["trust_remote_code=True"] --> AutoModel
    NoCache["use_cache=False"] --> AutoModel
    
    AutoModel --> Model["model"]
    Model --> FreezeLLM{"fix_llm=True?"}
    FreezeLLM -->|Yes| Freeze["model.model.requires_grad_(False)<br/>Freeze all LLM layers<br/>except classification head"]
    FreezeLLM -->|No| Continue["Full model training"]
    
    Freeze --> ReadyModel["Model ready for training"]
    Continue --> ReadyModel
```

**Model Loading and Freezing Logic**

Key configuration parameters:
- `trust_remote_code=True`: Allows loading models with custom code
- `use_cache=False`: Disables KV caching to save memory during training
- `fix_llm=True` (optional): Freezes all parameters in `model.model` except the final token classification head

Sources: [PRM/finetune.py:70-79]()

### Tokenizer Initialization

The tokenizer is loaded with the following configuration:

```python
# From finetune.py:81-86
AutoTokenizer.from_pretrained(
    model_args.model_name_or_path,
    cache_dir=training_args.cache_dir,
    use_fast=False,
    trust_remote_code=True,
)
```

Note: `use_fast=False` ensures compatibility with custom tokenization logic.

Sources: [PRM/finetune.py:81-86]()

## Data Loading

### Dataset Module Creation

The `make_supervised_data_module()` function handles dataset loading:

```mermaid
graph TD
    DataPath["train_data_path"] --> LoadTrain["load_dataset(train_data_path,<br/>split='train')"]
    DataPath --> LoadEval["load_dataset(train_data_path,<br/>split='test')"]
    
    LoadTrain --> TrainDS["train_dataset"]
    LoadEval --> EvalDS["eval_dataset"]
    
    TrainDS --> Dict["Return dict:<br/>{train_dataset, eval_dataset}"]
    EvalDS --> Dict
    
    Dict --> Trainer["PRMTrainer(**data_module)"]
```

**Dataset Loading Flow**

The function returns a dictionary containing:
- `train_dataset`: Training split from the specified dataset
- `eval_dataset`: Test split from the specified dataset (used for evaluation)

Default dataset: `trl-lib/math_shepherd`

Sources: [PRM/finetune.py:42-52]()

## Training Process

### PRMTrainer Initialization

The core training component is the `PRMTrainer` from the `trl` library:

```mermaid
graph LR
    Model["model"] --> Trainer["PRMTrainer()"]
    Tokenizer["processing_class=tokenizer"] --> Trainer
    Args["args=training_args"] --> Trainer
    TrainDS["train_dataset"] --> Trainer
    EvalDS["eval_dataset"] --> Trainer
    
    Trainer --> Methods["Training Methods"]
    Methods --> TrainMethod["train()"]
    Methods --> SaveState["save_state()"]
```

**PRMTrainer Components**

Sources: [PRM/finetune.py:92-97]()

### Training Execution

The training loop is executed with the following sequence:

1. **Start Training**: `trainer.train()` initiates the training loop
2. **Save State**: `trainer.save_state()` saves optimizer and scheduler state
3. **Save Model**: `safe_save_model_for_hf_trainer()` saves the model weights
4. **Cleanup**: `dist.destroy_process_group()` cleans up distributed training resources

```mermaid
graph TD
    Train["trainer.train()"] --> Loop["Training Loop<br/>Epochs, Steps, Batches"]
    Loop --> Forward["Forward Pass<br/>Token Classification"]
    Forward --> Loss["Compute Loss"]
    Loss --> Backward["Backward Pass"]
    Backward --> OptStep["Optimizer Step"]
    OptStep --> Eval{"Evaluation?"}
    Eval -->|Yes| EvalStep["Run Evaluation"]
    EvalStep --> Log["Log Metrics<br/>to WandB"]
    Eval -->|No| Log
    Log --> Continue{"Continue?"}
    Continue -->|Yes| Loop
    Continue -->|No| Complete["Training Complete"]
```

**Training Loop Execution**

Sources: [PRM/finetune.py:99-107]()

## DeepSpeed Configuration

The training system uses DeepSpeed ZeRO-2 optimization for memory-efficient distributed training. The configuration is specified in `ds_config_zero2.json`:

### ZeRO Stage 2 Optimization

```mermaid
graph TD
    ZeRO["ZeRO Optimization<br/>Stage 2"] --> Partition["Optimizer State Partitioning"]
    ZeRO --> Allgather["allgather_partitions=true"]
    ZeRO --> ReduceScatter["reduce_scatter=true"]
    ZeRO --> Overlap["overlap_comm=true"]
    
    Partition --> Memory["Memory Savings"]
    Allgather --> Comm["Communication Optimization"]
    ReduceScatter --> Comm
    Overlap --> Comm
    
    Memory --> Benefits["Benefits:<br/>- Reduced memory per GPU<br/>- Enable larger models<br/>- Larger batch sizes"]
    Comm --> Benefits
```

**ZeRO-2 Optimization Strategy**

### Configuration Parameters

| Category | Parameter | Value | Description |
|----------|-----------|-------|-------------|
| **Precision** | `fp16.enabled` | `auto` | Automatic FP16 mixed precision |
| | `bf16.enabled` | `auto` | Automatic BF16 mixed precision |
| **Optimizer** | `type` | `AdamW` | AdamW optimizer |
| | `lr`, `betas`, `eps`, `weight_decay` | `auto` | Auto-configured from `TrainingArguments` |
| **Scheduler** | `type` | `WarmupLR` | Learning rate warmup scheduler |
| | `warmup_min_lr`, `warmup_max_lr`, `warmup_num_steps` | `auto` | Auto-configured warmup parameters |
| **ZeRO Stage 2** | `stage` | `2` | ZeRO optimizer state partitioning |
| | `offload_optimizer.device` | `none` | No CPU offloading |
| | `allgather_bucket_size` | `2e8` | 200MB bucket size |
| | `reduce_bucket_size` | `2e8` | 200MB bucket size |
| | `overlap_comm` | `true` | Overlap communication with computation |
| | `contiguous_gradients` | `true` | Use contiguous gradient tensors |
| **Batch Configuration** | `gradient_accumulation_steps` | `auto` | Auto-configured accumulation |
| | `train_batch_size` | `auto` | Auto-configured total batch size |
| | `train_micro_batch_size_per_gpu` | `auto` | Auto-configured per-GPU batch size |
| **Gradient Clipping** | `gradient_clipping` | `auto` | Auto-configured gradient clipping |

Sources: [PRM/ds_config_zero2.json:1-52]()

## Model Saving and Checkpointing

### Custom Model Saving Function

The `safe_save_model_for_hf_trainer()` function provides safe distributed model saving:

```mermaid
graph TD
    SaveFunc["safe_save_model_for_hf_trainer()"] --> GetState["Get model.state_dict()"]
    GetState --> CheckSave{"should_save AND<br/>local_rank == 0?"}
    CheckSave -->|Yes| Save["trainer._save(output_dir,<br/>state_dict=state_dict)"]
    CheckSave -->|No| Skip["Skip saving on this rank"]
    Save --> Complete["Model saved"]
    Skip --> Complete
```

**Safe Distributed Model Saving**

This function ensures that:
1. The model state dictionary is collected from the trainer
2. Only the rank 0 process saves the model to avoid conflicts
3. The model is saved to the specified `output_dir`

Sources: [PRM/finetune.py:31-39]()

### WandB Integration

The training script automatically configures Weights & Biases logging:

```python
# From finetune.py:56
os.environ["WANDB_PROJECT"] = "PRM_Math_Shepherd"
```

All training metrics, losses, and evaluation results are logged to the `PRM_Math_Shepherd` project in WandB.

Sources: [PRM/finetune.py:56]()

## Usage Example

To train a PRM model, execute the training script with appropriate arguments:

```bash
python PRM/finetune.py \
    --model_name_or_path Qwen/Qwen2-0.5B \
    --train_data_path trl-lib/math_shepherd \
    --output_dir ~/ckpt/prm-qwen-0.5b \
    --max_length 128000 \
    --max_completion_length 8000 \
    --learning_rate 1e-5 \
    --num_train_epochs 3 \
    --per_device_train_batch_size 4 \
    --gradient_accumulation_steps 8 \
    --deepspeed PRM/ds_config_zero2.json \
    --fix_llm True
```

Key argument groups:
- **Model**: `model_name_or_path`, `fix_llm`
- **Data**: `train_data_path`, `eval_data_path`
- **Training**: `learning_rate`, `num_train_epochs`, `per_device_train_batch_size`
- **Optimization**: `deepspeed`, `gradient_accumulation_steps`
- **Output**: `output_dir`

Sources: [PRM/finetune.py:1-111]()

## Integration with VERL Framework

The PRM training system integrates with the broader VERL framework for reinforcement learning training pipelines. While this page documents the standalone PRM training script, the PRM models trained here can be used as reward models in RL training workflows documented in [Reinforcement Learning](#2.4).

The training configurations and optimizations (DeepSpeed ZeRO-2, sequence length limits, freezing strategies) are consistent with those used across the entire training system architecture as described in [Training Configurations](#2.6).

Sources: [PRM/finetune.py:1-111](), [PRM/ds_config_zero2.json:1-52]()

---

# Page: Supervised Fine-Tuning (SFT)

# Supervised Fine-Tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)
- [.github/workflows/e2e_sft.yml](.github/workflows/e2e_sft.yml)

</details>



## Purpose and Scope

This document covers the Supervised Fine-Tuning (SFT) system in PURE, which provides foundational training for language models before reinforcement learning. SFT trains models on supervised datasets using standard cross-entropy loss, establishing a baseline model that can be further refined with RL methods.

For RL training algorithms that build on SFT models, see [Reinforcement Learning](#2.4). For parameter-efficient fine-tuning variants, see [LoRA & PEFT](#2.3). For large-scale training configurations, see [Megatron-LM](#2.5).

The SFT system supports multiple optimization strategies including sequence parallelism, loss matching validation, and kernel-level optimizations, all tested through comprehensive E2E workflows.

---

## SFT Training Architecture

The SFT system follows a standard supervised learning pipeline adapted for large language models with distributed training support.

### SFT Training Workflow

```mermaid
graph TD
    subgraph "Data Preparation"
        GSM8K["GSM8K Dataset"]
        PREPROCESS["examples/data_preprocess/gsm8k.py"]
    end
    
    subgraph "SFT Training Execution"
        RUN_SFT["tests/sft/run_sft.sh<br/>Standard SFT"]
        RUN_SP["examples/sft/gsm8k/run_qwen_05_sp2.sh<br/>Sequence Parallel SFT"]
        RUN_LIGER["tests/sft/run_sft_qwen05_sp2_liger.sh<br/>SFT with Liger Kernel"]
    end
    
    subgraph "Configuration Options"
        RMPAD["rmpad optimization"]
        SP["Sequence Parallelism<br/>Ulysses sp=2"]
        LIGER["Liger Kernel"]
    end
    
    subgraph "Validation"
        LOSS_MATCH["tests/sft/run_sft_sp_loss_match.sh<br/>Loss Matching Test"]
        METRICS["Training Metrics<br/>Cross-Entropy Loss"]
    end
    
    subgraph "Output"
        CKPT["~/ckpts/<br/>Model Checkpoints"]
        LOGS["Training Logs"]
    end
    
    GSM8K --> PREPROCESS
    PREPROCESS --> RUN_SFT
    PREPROCESS --> RUN_SP
    PREPROCESS --> RUN_LIGER
    
    RMPAD -.configures.-> RUN_SFT
    SP -.configures.-> RUN_SP
    SP -.configures.-> RUN_LIGER
    LIGER -.configures.-> RUN_LIGER
    
    RUN_SFT --> CKPT
    RUN_SP --> CKPT
    RUN_LIGER --> CKPT
    
    RUN_SFT --> METRICS
    RUN_SP --> LOSS_MATCH
    LOSS_MATCH --> METRICS
    
    CKPT --> LOGS
    METRICS --> LOGS
```

**Sources:** [.github/workflows/e2e_sft.yml:1-66]()

The SFT training workflow begins with dataset preparation using the GSM8K preprocessing script, followed by model training with various optimization strategies, and concludes with checkpoint storage and metrics validation.

---

## Configuration Options

The SFT system supports multiple configuration strategies that can be combined to optimize training performance and resource utilization.

### Configuration Matrix

| Configuration | Script | Purpose | Key Parameters |
|---------------|--------|---------|----------------|
| **Standard SFT with rmpad** | `tests/sft/run_sft.sh` | Baseline SFT with padding removal optimization | Function-based reward model, rmpad enabled |
| **Sequence Parallel (sp=2)** | `examples/sft/gsm8k/run_qwen_05_sp2.sh` | Ulysses sequence parallelism across 2 GPUs | Sequence parallel dimension: 2 |
| **Sequence Parallel + Liger** | `tests/sft/run_sft_qwen05_sp2_liger.sh` | Combined sequence parallelism and kernel optimization | sp=2, Liger kernel enabled |
| **Loss Matching Validation** | `tests/sft/run_sft_sp_loss_match.sh` | Validates consistency between SP and default | Comparative training run |

**Sources:** [.github/workflows/e2e_sft.yml:49-65]()

### rmpad Optimization

The `rmpad` optimization removes padding tokens from training batches to reduce computational overhead. This is enabled by default in most SFT configurations.

**Key characteristics:**
- Reduces memory footprint by eliminating padding computation
- Maintains numerical equivalence to padded training
- Integrated with function-based reward models

**Sources:** [.github/workflows/e2e_sft.yml:49-52]()

### Sequence Parallelism (Ulysses)

Sequence parallelism distributes sequence dimensions across multiple GPUs using the Ulysses algorithm, enabling efficient training on longer sequences.

```mermaid
graph LR
    subgraph "Without Sequence Parallelism"
        SEQ1["Full Sequence<br/>GPU 0"]
    end
    
    subgraph "With Sequence Parallelism sp=2"
        SEQ2A["Sequence Part 1<br/>GPU 0"]
        SEQ2B["Sequence Part 2<br/>GPU 1"]
    end
    
    INPUT["Input Sequence"] --> SEQ1
    INPUT --> SEQ2A
    INPUT --> SEQ2B
    
    SEQ2A -.sync.-> SEQ2B
```

**Configuration:**
- Parameter: `sp=2` (sequence parallel dimension)
- Script: `examples/sft/gsm8k/run_qwen_05_sp2.sh`
- Requires 8 GPUs in the test environment

**Sources:** [.github/workflows/e2e_sft.yml:53-56]()

### Liger Kernel Integration

The Liger kernel provides GPU-level optimizations for transformer operations, reducing memory usage and improving training speed.

**Configuration:**
- Combined with sequence parallelism in `tests/sft/run_sft_qwen05_sp2_liger.sh`
- Requires compatible CUDA and PyTorch versions
- Operates at kernel level for fused operations

**Sources:** [.github/workflows/e2e_sft.yml:61-65]()

---

## Testing and Validation

The SFT system includes comprehensive testing to ensure correctness and consistency across different configuration options.

### E2E Test Workflow

```mermaid
graph TB
    subgraph "Environment Setup"
        CHECKOUT["Checkout Repository<br/>actions/checkout@v4.2.2"]
        INSTALL["Install Dependencies<br/>pip install -e .[test,gpu]"]
        PREP["Prepare Dataset<br/>python3 examples/data_preprocess/gsm8k.py"]
    end
    
    subgraph "Test Execution"
        TEST1["Standard SFT Test<br/>tests/sft/run_sft.sh<br/>8 L20 GPUs"]
        TEST2["Sequence Parallel Test<br/>examples/sft/gsm8k/run_qwen_05_sp2.sh<br/>8 L20 GPUs"]
        TEST3["Loss Matching Test<br/>tests/sft/run_sft_sp_loss_match.sh"]
        TEST4["SP + Liger Test<br/>tests/sft/run_sft_qwen05_sp2_liger.sh<br/>8 L20 GPUs"]
    end
    
    subgraph "Validation"
        LOSS_CHECK["Loss Difference Check<br/>SP vs. Default"]
        CKPT_VERIFY["Checkpoint Verification"]
        CLEANUP["Cleanup<br/>rm -rf $HOME/ckpts/"]
    end
    
    CHECKOUT --> INSTALL
    INSTALL --> PREP
    PREP --> TEST1
    TEST1 --> TEST2
    TEST2 --> TEST3
    TEST3 --> LOSS_CHECK
    LOSS_CHECK --> TEST4
    TEST4 --> CKPT_VERIFY
    CKPT_VERIFY --> CLEANUP
```

**Sources:** [.github/workflows/e2e_sft.yml:38-66]()

### Loss Matching Validation

The loss matching test validates that sequence parallelism produces numerically equivalent results to the default implementation, ensuring correctness of the optimization.

**Test process:**
1. Train model with default configuration
2. Train model with sequence parallelism (sp=2)
3. Compare loss values between runs
4. Verify differences are within numerical tolerance

**Script:** [tests/sft/run_sft_sp_loss_match.sh:1-100]()

**Sources:** [.github/workflows/e2e_sft.yml:57-60]()

### Test Environment

The SFT E2E tests run on self-hosted runners with the following specifications:

| Component | Specification |
|-----------|--------------|
| **Runner** | `l20-1` (self-hosted) |
| **GPUs** | 8x L20 GPUs |
| **Container** | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` |
| **Shared Memory** | 10GB |
| **Ray Framework** | Required, stopped between tests |

**Sources:** [.github/workflows/e2e_sft.yml:28-37]()

---

## Integration with Training System

The SFT system serves as the foundation for the broader training pipeline, integrating with multiple components.

### Integration Points

```mermaid
graph TB
    subgraph "Upstream"
        DATA["Data Preprocessing<br/>examples/data_preprocess/"]
        MODELS["Base Models<br/>Qwen 0.5B"]
    end
    
    subgraph "SFT System"
        SFT_TRAIN["SFT Training<br/>tests/sft/run_sft.sh"]
        SFT_CONFIG["Configuration Options<br/>rmpad, sp, liger"]
    end
    
    subgraph "Downstream"
        RL["RL Training<br/>PPO/GRPO/ReMax"]
        EVAL["Evaluation<br/>ProcessBench/BoN"]
        CKPT_STORE["Checkpoint Storage<br/>~/ckpts/"]
    end
    
    DATA --> SFT_TRAIN
    MODELS --> SFT_TRAIN
    SFT_CONFIG -.configures.-> SFT_TRAIN
    
    SFT_TRAIN --> CKPT_STORE
    CKPT_STORE --> RL
    CKPT_STORE --> EVAL
```

**Sources:** [.github/workflows/e2e_sft.yml:1-66](), [.github/workflows/e2e_gsm8k.yml:1-87]()

### Checkpoint Management

SFT training produces checkpoints stored in `~/ckpts/` that can be:
- Loaded by RL training workflows
- Used for evaluation on benchmarks
- Fine-tuned with LoRA/PEFT methods
- Scaled up with Megatron-LM

**Checkpoint cleanup:** Tests automatically clean up checkpoints after completion to manage disk space: `rm -rf $HOME/ckpts/`

**Sources:** [.github/workflows/e2e_sft.yml:65]()

### Ray Framework Integration

All SFT training runs use Ray for distributed execution:
- Ray is stopped before each test: `ray stop --force`
- Ensures clean state between training runs
- Manages distributed GPU allocation

**Sources:** [.github/workflows/e2e_sft.yml:47-63]()

---

## Command-Line Execution

SFT training is typically executed through shell scripts that configure the training environment and launch distributed training jobs.

### Standard SFT Execution

```bash
# Prepare dataset
python3 examples/data_preprocess/gsm8k.py

# Run standard SFT with rmpad
bash tests/sft/run_sft.sh
```

### Sequence Parallel Execution

```bash
# Run with sequence parallelism (sp=2)
bash examples/sft/gsm8k/run_qwen_05_sp2.sh 8 $HOME/ckpts/
```

**Parameters:**
- `8`: Number of GPUs
- `$HOME/ckpts/`: Checkpoint output directory

### Loss Matching Validation

```bash
# Validate sequence parallel implementation
bash tests/sft/run_sft_sp_loss_match.sh
```

**Sources:** [.github/workflows/e2e_sft.yml:46-64]()

---

## Performance Optimization Strategies

The SFT system implements multiple optimization strategies that can be combined for different training scenarios.

### Optimization Strategy Selection

| Use Case | Recommended Configuration | Rationale |
|----------|--------------------------|-----------|
| **Standard Training** | rmpad only | Minimal overhead, good baseline performance |
| **Long Sequences** | Sequence parallelism (sp=2) | Distributes sequence computation across GPUs |
| **Memory-Constrained** | Liger kernel | Reduces memory footprint through kernel fusion |
| **Maximum Performance** | SP + Liger | Combines parallelism and kernel optimizations |

**Sources:** [.github/workflows/e2e_sft.yml:49-65]()

### Computational Requirements

Each configuration has different computational requirements:

- **Standard SFT:** 8 GPUs (L20), ~10GB shared memory
- **Sequence Parallel:** 8 GPUs (L20), requires sp dimension to divide sequence length
- **Liger Kernel:** Compatible CUDA toolkit, additional kernel compilation time

**Sources:** [.github/workflows/e2e_sft.yml:28-37]()

---

## Environment Configuration

SFT training requires specific environment variables and configurations for optimal performance.

### Environment Variables

```bash
HTTP_PROXY: ${{ secrets.PROXY_HTTP }}
HTTPS_PROXY: ${{ secrets.PROXY_HTTPS }}
NO_PROXY: "localhost,127.0.0.1"
HF_HUB_ENABLE_HF_TRANSFER: 1
```

**Purpose:**
- Proxy configuration for corporate network access
- `HF_HUB_ENABLE_HF_TRANSFER`: Enables optimized Hugging Face Hub downloads

**Sources:** [.github/workflows/e2e_sft.yml:30-34]()

### Container Configuration

The SFT system runs in a Docker container with:
- **Image:** `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3`
- **Options:** `--gpus all --shm-size=10g`
- **PyTorch:** 2.4.0
- **CUDA:** 12.4
- **vLLM:** 0.6.3
- **Ray:** 2.10
- **Transformer Engine:** 1.7

**Sources:** [.github/workflows/e2e_sft.yml:35-37]()

---

## Summary

The SFT system in PURE provides a flexible and optimized foundation for supervised fine-tuning of language models. Key capabilities include:

1. **Multiple optimization strategies:** rmpad, sequence parallelism, Liger kernel
2. **Comprehensive testing:** E2E workflows with loss matching validation
3. **Distributed execution:** Ray-based multi-GPU training on L20 hardware
4. **Integration:** Seamless connection to RL training and evaluation pipelines

The system prioritizes correctness (validated through loss matching tests) while providing multiple optimization paths for different training scenarios and resource constraints.

**Sources:** [.github/workflows/e2e_sft.yml:1-66](), [.github/workflows/e2e_gsm8k.yml:1-87]()

---

# Page: LoRA & PEFT

# LoRA & PEFT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)
- [.github/workflows/e2e_lora.yml](.github/workflows/e2e_lora.yml)

</details>



## Purpose and Scope

This document covers the parameter-efficient fine-tuning (PEFT) capabilities in the PURE repository, specifically focusing on Low-Rank Adaptation (LoRA) integration. LoRA enables efficient training of large language models by updating only a small number of parameters through low-rank decomposition, significantly reducing memory requirements and training time.

For general supervised fine-tuning workflows, see [Supervised Fine-Tuning (SFT)](#2.2). For reinforcement learning training, see [Reinforcement Learning](#2.4). For complete training configuration options, see [Training Configurations](#2.6).

## Overview

The PURE repository integrates LoRA/PEFT as one of three primary training methodologies, alongside standard supervised fine-tuning and reinforcement learning. The implementation leverages the Hugging Face `peft` library to provide parameter-efficient training capabilities while maintaining compatibility with the VERL framework's distributed training infrastructure.

### Key Features

- **Parameter Efficiency**: Train large models with significantly reduced memory footprint
- **PEFT Library Integration**: Built on Hugging Face's `peft` library for robust LoRA implementation
- **Distributed Training Support**: Compatible with Ray-based distributed execution on multiple GPUs
- **Checkpoint Management**: Standard checkpoint saving and loading functionality
- **Validation Testing**: Dedicated E2E test suite ensuring LoRA functionality

## Architecture & Integration

### LoRA Training Pipeline

The following diagram shows how LoRA/PEFT integrates into the PURE training pipeline:

```mermaid
graph TD
    Data["Data Preprocessing<br/>gsm8k.py"] --> Config["Training Configuration<br/>Command-line Args"]
    Config --> PEFT["PEFT Library<br/>Low-Rank Adapters"]
    
    PEFT --> SFT["SFT Training Script<br/>run_sft_qwen05_peft.sh"]
    
    SFT --> Ray["Ray Distributed<br/>8 GPUs"]
    Ray --> Training["Training Execution<br/>VERL Framework"]
    
    Training --> Checkpoints["Checkpoint Storage<br/>$HOME/ckpts/"]
    Training --> Logs["Training Logs<br/>& Metrics"]
    
    Validate["Validation<br/>E2E Tests"] -.validates.-> SFT
    Validate -.validates.-> PEFT
```

**Sources:** [.github/workflows/e2e_lora.yml:1-53]()

### Integration with VERL Framework

```mermaid
graph LR
    subgraph "VERL Framework"
        Trainer["VERL Trainer"]
        ModelWrapper["Model Wrapper"]
    end
    
    subgraph "PEFT Integration"
        PEFTConfig["LoRA Config<br/>rank, alpha, target_modules"]
        PEFTModel["PEFT Model<br/>get_peft_model()"]
    end
    
    subgraph "Training Infrastructure"
        RayCluster["Ray Cluster<br/>8x L20 GPUs"]
        Container["verlai/verl Container<br/>PyTorch 2.4.0"]
    end
    
    PEFTConfig --> PEFTModel
    PEFTModel --> ModelWrapper
    ModelWrapper --> Trainer
    
    Trainer --> RayCluster
    RayCluster --> Container
```

**Sources:** [.github/workflows/e2e_lora.yml:28-53]()

## Installation and Dependencies

### Required Packages

LoRA training requires the `peft` package in addition to the standard PURE dependencies:

| Package | Purpose | Installation |
|---------|---------|--------------|
| `peft` | LoRA/PEFT implementation | `pip3 install peft` |
| `hf_transfer` | Fast Hugging Face transfers | `pip3 install hf_transfer` |
| `verl[test]` | Core VERL framework with test utilities | `pip3 install -e .[test]` |

The installation sequence in the E2E test workflow follows this pattern:

1. Install `hf_transfer` for optimized model downloads
2. Install `peft` library for LoRA functionality
3. Install VERL with test dependencies

**Sources:** [.github/workflows/e2e_lora.yml:42-44]()

### Container Environment

LoRA training runs in the standard VERL container:

- **Image**: `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3`
- **GPU Access**: Full GPU allocation (`--gpus all`)
- **Shared Memory**: 10GB (`--shm-size=10g`)
- **PyTorch Version**: 2.4.0
- **CUDA Version**: 12.4

**Sources:** [.github/workflows/e2e_lora.yml:34-36]()

## Training Workflow

### End-to-End Training Process

```mermaid
graph TD
    Start["Start E2E LoRA Test"] --> Checkout["Checkout Repository<br/>actions/checkout@v4.2.2"]
    
    Checkout --> Install["Install Dependencies<br/>hf_transfer, peft, verl[test]"]
    
    Install --> StopRay1["ray stop --force"]
    StopRay1 --> PrepData["Prepare Dataset<br/>gsm8k.py"]
    
    PrepData --> StopRay2["ray stop --force"]
    StopRay2 --> Train["Execute LoRA Training<br/>run_sft_qwen05_peft.sh 8 $HOME/ckpts/"]
    
    Train --> Cleanup["Cleanup Checkpoints<br/>rm -rf $HOME/ckpts/*"]
    
    Cleanup --> End["End"]
```

**Sources:** [.github/workflows/e2e_lora.yml:38-53]()

### Training Script Execution

The primary training script `run_sft_qwen05_peft.sh` is invoked with two parameters:

1. **Number of GPUs**: `8` (utilizes all available L20 GPUs)
2. **Checkpoint Directory**: `$HOME/ckpts/` (home directory checkpoint storage)

```bash
bash tests/sft/run_sft_qwen05_peft.sh 8 $HOME/ckpts/
```

This script configures and executes supervised fine-tuning with LoRA adapters applied to the model.

**Sources:** [.github/workflows/e2e_lora.yml:52]()

## Data Preparation

### GSM8K Dataset Processing

Before training, the GSM8K dataset must be preprocessed using the dedicated preprocessing script:

```bash
ray stop --force
python3 examples/data_preprocess/gsm8k.py
```

The workflow ensures Ray is stopped before data preprocessing to avoid resource conflicts. The preprocessing script prepares the GSM8K mathematical reasoning dataset for training.

**Sources:** [.github/workflows/e2e_lora.yml:46-48]()

## Testing Infrastructure

### E2E LoRA Test Workflow

```mermaid
graph TB
    Trigger["Workflow Triggers"] --> Push["Push to main/v0.2.x"]
    Trigger --> PR["Pull Request to main/v0.2.x"]
    
    Push -.monitors.-> PyFiles["**/*.py"]
    Push -.monitors.-> Workflow[".github/workflows/e2e_lora.yml"]
    PR -.monitors.-> PyFiles
    PR -.monitors.-> Workflow
    PR -.monitors.-> Scripts["tests/e2e/*.sh"]
    
    PyFiles --> Execute["Execute on l20-1 Runner"]
    Workflow --> Execute
    Scripts --> Execute
    
    Execute --> Container["verlai/verl Container<br/>8x L20 GPUs<br/>10GB shared memory"]
    
    Container --> TestSteps["Test Steps:<br/>1. Install dependencies<br/>2. Prepare dataset<br/>3. Run LoRA training<br/>4. Cleanup"]
```

**Sources:** [.github/workflows/e2e_lora.yml:1-21]()

### Workflow Configuration

| Configuration | Value | Purpose |
|--------------|-------|---------|
| **Workflow Name** | `e2e_lora` | Identifies LoRA E2E test workflow |
| **Runner** | `[self-hosted, l20-1]` | L20-1 GPU pool with 8x L20 GPUs |
| **Triggers** | Push/PR to main, v0.2.x | Validates changes before merge |
| **Monitored Paths** | `**/*.py`, workflow file, test scripts | Triggers on relevant code changes |
| **Permissions** | `contents: read` | Minimal security permissions |

**Sources:** [.github/workflows/e2e_lora.yml:1-24]()

### Environment Variables

The E2E test workflow configures the following environment variables:

| Variable | Purpose |
|----------|---------|
| `HTTP_PROXY` | Corporate HTTP proxy configuration |
| `HTTPS_PROXY` | Corporate HTTPS proxy configuration |
| `NO_PROXY` | Localhost bypass for proxy |
| `HF_HUB_ENABLE_HF_TRANSFER` | Enable optimized Hugging Face transfers |

**Sources:** [.github/workflows/e2e_lora.yml:30-34]()

## Checkpoint Management

### Storage and Cleanup

The LoRA training workflow manages checkpoints in the following manner:

```mermaid
graph LR
    Training["LoRA Training<br/>run_sft_qwen05_peft.sh"] --> Save["Save Checkpoints<br/>$HOME/ckpts/"]
    
    Save --> Validate["Validation Pass"]
    Validate --> Cleanup["rm -rf $HOME/ckpts/*"]
    
    Cleanup --> Ready["Ready for Next Test"]
```

Checkpoint cleanup is performed after each test run to:
- Free disk space for subsequent tests
- Ensure clean state for next execution
- Prevent checkpoint accumulation on CI runners

**Sources:** [.github/workflows/e2e_lora.yml:50-53]()

## Relationship to Other Training Methods

### Training Methodology Comparison

The PURE repository supports three primary training approaches:

```mermaid
graph TD
    Training["Training System"] --> SFT["Supervised Fine-Tuning<br/>Full parameter updates<br/>See page 2.2"]
    Training --> LoRA["LoRA & PEFT<br/>Parameter-efficient<br/>Current page 2.3"]
    Training --> RL["Reinforcement Learning<br/>PPO/GRPO/ReMax<br/>See page 2.4"]
    
    SFT --> Standard["Standard SFT<br/>tests/sft/run_sft_*.sh"]
    LoRA --> PEFT["PEFT-enabled SFT<br/>tests/sft/run_sft_*_peft.sh"]
    RL --> Function["Function-based RM<br/>tests/e2e/run_*_function_rm.sh"]
    RL --> Model["Model-based RM<br/>tests/e2e/run_*_model_rm.sh"]
```

**Sources:** [.github/workflows/e2e_lora.yml:1-53](), [.github/workflows/e2e_gsm8k.yml:1-87]()

### Parameter Efficiency Benefits

| Aspect | Full Fine-Tuning | LoRA/PEFT |
|--------|------------------|-----------|
| **Parameters Updated** | All model parameters | Low-rank adapter matrices only |
| **Memory Requirement** | Full model gradient storage | Reduced gradient storage |
| **Training Speed** | Standard | Faster due to fewer parameters |
| **Storage** | Full model checkpoints | Base model + small adapters |
| **Flexibility** | Direct parameter updates | Multiple adapters for one base model |

## Key File Locations

### Training Scripts

| File Path | Purpose |
|-----------|---------|
| `tests/sft/run_sft_qwen05_peft.sh` | Primary LoRA training script for Qwen model |
| `examples/data_preprocess/gsm8k.py` | GSM8K dataset preprocessing |

### Workflow Definitions

| File Path | Purpose |
|-----------|---------|
| `.github/workflows/e2e_lora.yml` | LoRA E2E test workflow definition |

**Sources:** [.github/workflows/e2e_lora.yml:48-52]()

## Integration with Self-Hosted Infrastructure

### Hardware Requirements

LoRA training in the E2E test suite requires:

- **GPU Pool**: `l20-1` self-hosted runner
- **GPU Count**: 8x NVIDIA L20 GPUs
- **Shared Memory**: 10GB per container
- **Storage**: Home directory for checkpoints (`$HOME/ckpts/`)

For complete infrastructure details, see [Hardware & Self-Hosted Runners](#5.1) and [Container Environments](#5.2).

**Sources:** [.github/workflows/e2e_lora.yml:28-36]()

### Container Configuration

The LoRA workflow uses the standard VERL container with full GPU access:

```yaml
container:
  image: verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3
  options: --gpus all --shm-size=10g
```

This ensures:
- All 8 GPUs are accessible to the training process
- Sufficient shared memory for multi-GPU communication
- Consistent environment with other training workflows

**Sources:** [.github/workflows/e2e_lora.yml:34-36]()

---

# Page: Reinforcement Learning

# Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_digit_completion.yml](.github/workflows/e2e_digit_completion.yml)
- [.github/workflows/e2e_digit_completion_fire.yml](.github/workflows/e2e_digit_completion_fire.yml)
- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)

</details>



## Purpose and Scope

This document covers the reinforcement learning (RL) training system in the PURE repository, which implements multiple RL algorithms (PPO, GRPO, ReMax) for training Process Reward Models. The system supports two reward model architectures: function-based reward models and model-based reward models, each with distinct configuration options and optimization strategies.

For PRM training fundamentals and the `PRMTrainer` class, see [PRM Training](#2.1). For supervised fine-tuning approaches, see [Supervised Fine-Tuning](#2.2). For training configuration details (rmpad, sequence parallelism, dynamic batching), see [Training Configurations](#2.6).

## RL Algorithms

The PURE system implements three reinforcement learning algorithms for training Process Reward Models on mathematical reasoning tasks:

### Algorithm Overview

| Algorithm | Description | Test Script | Use Case |
|-----------|-------------|-------------|----------|
| **PPO** (Proximal Policy Optimization) | Standard policy gradient method with clipped objective | `run_qwen_gsm8k_function_rm.sh` | Default algorithm, stable training |
| **GRPO** (Generalized Reward Policy Optimization) | Generalized variant of PPO | `run_qwen_gsm8k_function_rm_grpo.sh` | Alternative policy optimization |
| **ReMax** | Reward maximization algorithm | `run_qwen_gsm8k_function_rm_remax.sh` | Focused reward optimization |

All three algorithms are validated in the GSM8K E2E test suite [.github/workflows/e2e_gsm8k.yml:50-86]().

```mermaid
graph TB
    subgraph RL_Training["RL Training Pipeline"]
        Policy["Policy Model<br/>(Actor)"]
        RM["Reward Model<br/>(Critic)"]
        Env["Environment<br/>(GSM8K/Digit Completion)"]
    end
    
    subgraph Algorithms["RL Algorithms"]
        PPO["PPO<br/>run_qwen_gsm8k_function_rm.sh"]
        GRPO["GRPO<br/>run_qwen_gsm8k_function_rm_grpo.sh"]
        ReMax["ReMax<br/>run_qwen_gsm8k_function_rm_remax.sh"]
    end
    
    subgraph RMTypes["Reward Model Types"]
        FuncRM["Function-based RM<br/>tests/e2e/run_qwen_gsm8k_function_rm*.sh"]
        ModelRM["Model-based RM<br/>tests/e2e/run_qwen_gsm8k_model_rm*.sh"]
    end
    
    Policy --> Env
    Env --> RM
    RM --> Policy
    
    PPO -.configures.-> RL_Training
    GRPO -.configures.-> RL_Training
    ReMax -.configures.-> RL_Training
    
    FuncRM -.implements.-> RM
    ModelRM -.implements.-> RM
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86]()

## Reward Model Types

The RL training system supports two distinct reward model architectures, each with different computational characteristics and configuration requirements.

### Function-Based Reward Models

Function-based reward models use a predefined function to compute rewards during training. This approach is computationally efficient as it does not require additional model inference for reward calculation.

**Test Scripts:**
- `tests/e2e/run_qwen_gsm8k_function_rm.sh` - PPO with rmpad enabled
- `tests/e2e/run_qwen_gsm8k_function_rm_no_rmpad.sh` - PPO without rmpad
- `tests/e2e/run_qwen_gsm8k_function_rm_grpo.sh` - GRPO variant
- `tests/e2e/run_qwen_gsm8k_function_rm_remax.sh` - ReMax variant

**E2E Test Coverage:**
```mermaid
graph LR
    FuncRM["Function-based RM"]
    
    FuncRM --> Test1["PPO + rmpad<br/>run_qwen_gsm8k_function_rm.sh"]
    FuncRM --> Test2["PPO + no rmpad<br/>run_qwen_gsm8k_function_rm_no_rmpad.sh"]
    FuncRM --> Test3["GRPO + rmpad<br/>run_qwen_gsm8k_function_rm_grpo.sh"]
    FuncRM --> Test4["ReMax + rmpad<br/>run_qwen_gsm8k_function_rm_remax.sh"]
    
    Test1 --> Checkpoint["Checkpoint Save/Load<br/>~/ckpt/*"]
    Test2 --> Checkpoint
```

Function-based RM tests include checkpoint persistence validation, where training saves checkpoints in the first test and loads them in the subsequent test [.github/workflows/e2e_gsm8k.yml:50-58]().

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-66](), [tests/e2e/]()

### Model-Based Reward Models

Model-based reward models use a separate neural network to compute rewards. This approach is more flexible but requires additional computational resources for reward model inference during training.

**Test Scripts:**
- `tests/e2e/run_qwen_gsm8k_model_rm.sh` - Model RM with rmpad
- `tests/e2e/run_qwen_gsm8k_model_rm_no_rmpad.sh` - Model RM without rmpad
- `tests/e2e/run_qwen_gsm8k_model_rm_ulysses.sh` - Model RM with Ulysses sequence parallelism (sp=2)
- `tests/e2e/run_qwen_gsm8k_model_rm_seq_balance.sh` - Model RM with dynamic batch sizing
- `tests/e2e/run_qwen_gsm8k_model_rm_liger_kernel.sh` - Model RM with Liger Kernel optimization

**Optimization Strategies:**

| Configuration | Script | Purpose | Test Line |
|---------------|--------|---------|-----------|
| Standard | `run_qwen_gsm8k_model_rm.sh` | Baseline model RM with rmpad | [.github/workflows/e2e_gsm8k.yml:67-70]() |
| No rmpad | `run_qwen_gsm8k_model_rm_no_rmpad.sh` | Model RM without padding removal | [.github/workflows/e2e_gsm8k.yml:71-74]() |
| Ulysses SP | `run_qwen_gsm8k_model_rm_ulysses.sh` | Sequence parallelism with sp=2 | [.github/workflows/e2e_gsm8k.yml:75-78]() |
| Dynamic Batch | `run_qwen_gsm8k_model_rm_seq_balance.sh` | Adaptive batch sizing | [.github/workflows/e2e_gsm8k.yml:79-82]() |
| Liger Kernel | `run_qwen_gsm8k_model_rm_liger_kernel.sh` | GPU kernel optimization | [.github/workflows/e2e_gsm8k.yml:83-86]() |

```mermaid
graph TD
    ModelRM["Model-based RM"]
    
    ModelRM --> Config1["Standard<br/>run_qwen_gsm8k_model_rm.sh"]
    ModelRM --> Config2["No rmpad<br/>run_qwen_gsm8k_model_rm_no_rmpad.sh"]
    ModelRM --> Config3["Ulysses sp=2<br/>run_qwen_gsm8k_model_rm_ulysses.sh"]
    ModelRM --> Config4["Dynamic Batch<br/>run_qwen_gsm8k_model_rm_seq_balance.sh"]
    ModelRM --> Config5["Liger Kernel<br/>run_qwen_gsm8k_model_rm_liger_kernel.sh"]
    
    Config3 --> Optimization["Advanced Optimizations"]
    Config4 --> Optimization
    Config5 --> Optimization
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:67-86](), [tests/e2e/]()

## Training Workflows

### GSM8K RL Training

The GSM8K dataset is used as the primary benchmark for RL training validation. The E2E test workflow systematically validates all RL algorithm and reward model combinations.

**Workflow Execution:**

```mermaid
graph TB
    Start["GSM8K E2E Workflow<br/>e2e_gsm8k.yml"]
    
    Start --> Prep["Data Preparation<br/>python3 examples/data_preprocess/gsm8k.py"]
    
    Prep --> FuncTests["Function-based RM Tests"]
    FuncTests --> Test1["PPO + rmpad + save ckpt<br/>run_qwen_gsm8k_function_rm.sh"]
    Test1 --> Test2["PPO + no rmpad + load ckpt<br/>run_qwen_gsm8k_function_rm_no_rmpad.sh"]
    Test2 --> Test3["GRPO + rmpad<br/>run_qwen_gsm8k_function_rm_grpo.sh"]
    Test3 --> Test4["ReMax + rmpad<br/>run_qwen_gsm8k_function_rm_remax.sh"]
    
    Test4 --> ModelTests["Model-based RM Tests"]
    ModelTests --> Test5["Model RM + rmpad<br/>run_qwen_gsm8k_model_rm.sh"]
    Test5 --> Test6["Model RM + no rmpad<br/>run_qwen_gsm8k_model_rm_no_rmpad.sh"]
    Test6 --> Test7["Model RM + Ulysses sp=2<br/>run_qwen_gsm8k_model_rm_ulysses.sh"]
    Test7 --> Test8["Model RM + dynamic batch<br/>run_qwen_gsm8k_model_rm_seq_balance.sh"]
    Test8 --> Test9["Model RM + Liger Kernel<br/>run_qwen_gsm8k_model_rm_liger_kernel.sh"]
    
    Test9 --> Complete["Test Complete"]
```

The workflow executes on self-hosted `l20-1` runners with 8 L20 GPUs [.github/workflows/e2e_gsm8k.yml:29](), using the `verlai/verl` container image [.github/workflows/e2e_gsm8k.yml:36]().

**Data Preparation:**
Before running RL training tests, the GSM8K dataset is preprocessed using `examples/data_preprocess/gsm8k.py` [.github/workflows/e2e_gsm8k.yml:46-49]().

**Sources:** [.github/workflows/e2e_gsm8k.yml:28-86]()

### Digit Completion RL Training

The digit completion task provides an alternative training environment for validating RL algorithms with a simpler task structure.

**Test Scripts:**
- `tests/e2e/run_ray_trainer.sh` - Standard digit completion
- `tests/e2e/run_ray_trainer_fire_sampling.sh` - Digit completion with fire sampling variant

```mermaid
graph LR
    DigitTask["Digit Completion Task"]
    
    DigitTask --> Standard["Standard Sampling<br/>run_ray_trainer.sh<br/>e2e_digit_completion.yml"]
    DigitTask --> Fire["Fire Sampling<br/>run_ray_trainer_fire_sampling.sh<br/>e2e_digit_completion_fire.yml"]
    
    Standard --> Runner["l20-0 Runner<br/>8x L20 GPUs"]
    Fire --> Runner
```

Both digit completion workflows run on the `l20-0` self-hosted runner [.github/workflows/e2e_digit_completion.yml:29](), [.github/workflows/e2e_digit_completion_fire.yml:26]() and use the same container image as GSM8K tests.

**Sources:** [.github/workflows/e2e_digit_completion.yml:28-50](), [.github/workflows/e2e_digit_completion_fire.yml:25-47]()

## Training Execution

### Container Environment

All RL training workflows execute in the `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` container with:
- Full GPU access (`--gpus all`)
- 10GB shared memory (`--shm-size=10g`)
- PyTorch 2.4.0 with CUDA 12.4
- vLLM 0.6.3 for inference
- Ray 2.10 for distributed execution
- Transformer Engine 1.7

**Sources:** [.github/workflows/e2e_gsm8k.yml:36-37](), [.github/workflows/e2e_digit_completion.yml:36-37]()

### Ray Initialization

Before each test, the Ray cluster is stopped and restarted to ensure clean state:

```bash
ray stop --force
bash tests/e2e/run_qwen_gsm8k_function_rm.sh
```

This pattern is repeated for all test cases [.github/workflows/e2e_gsm8k.yml:52](), [.github/workflows/e2e_gsm8k.yml:56](), etc.

**Sources:** [.github/workflows/e2e_gsm8k.yml:48-86]()

### Environment Variables

RL training workflows configure external service access:

| Variable | Purpose | Source |
|----------|---------|--------|
| `HTTP_PROXY` | Corporate HTTP proxy | [.github/workflows/e2e_gsm8k.yml:31]() |
| `HTTPS_PROXY` | Corporate HTTPS proxy | [.github/workflows/e2e_gsm8k.yml:32]() |
| `NO_PROXY` | Proxy bypass for localhost | [.github/workflows/e2e_gsm8k.yml:33]() |
| `HF_HUB_ENABLE_HF_TRANSFER` | Enable optimized Hugging Face transfers | [.github/workflows/e2e_gsm8k.yml:34]() |

**Sources:** [.github/workflows/e2e_gsm8k.yml:30-34]()

## Test Coverage Matrix

The RL training system is validated through comprehensive E2E testing covering all algorithm and configuration combinations:

```mermaid
graph TB
    subgraph Function_RM["Function-based RM Tests (4 configs)"]
        F1["PPO + rmpad"]
        F2["PPO + no rmpad"]
        F3["GRPO + rmpad"]
        F4["ReMax + rmpad"]
    end
    
    subgraph Model_RM["Model-based RM Tests (5 configs)"]
        M1["PPO + rmpad"]
        M2["PPO + no rmpad"]
        M3["PPO + Ulysses sp=2"]
        M4["PPO + dynamic batch"]
        M5["PPO + Liger Kernel"]
    end
    
    subgraph Digit_Completion["Digit Completion Tests (2 configs)"]
        D1["Standard sampling"]
        D2["Fire sampling"]
    end
    
    Coverage["Total: 11 RL configurations tested"]
    
    Function_RM --> Coverage
    Model_RM --> Coverage
    Digit_Completion --> Coverage
```

This comprehensive test matrix ensures robustness across the RL training configuration space, validating all three algorithms (PPO, GRPO, ReMax) with both reward model types and multiple optimization strategies.

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86](), [.github/workflows/e2e_digit_completion.yml](), [.github/workflows/e2e_digit_completion_fire.yml]()

## Configuration and Checkpointing

### Checkpoint Management

The RL training system includes checkpoint save/load functionality validated in the function-based RM tests:

1. **Save checkpoint**: First test with rmpad saves checkpoint to `~/ckpt/*` [.github/workflows/e2e_gsm8k.yml:50-53]()
2. **Load checkpoint**: Second test without rmpad loads from the saved checkpoint [.github/workflows/e2e_gsm8k.yml:54-58]()
3. **Cleanup**: Checkpoints are removed after testing `rm -rf ~/ckpt/*` [.github/workflows/e2e_gsm8k.yml:58]()

This validates that training can be interrupted and resumed, critical for long-running RL training jobs.

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-58]()

### Trigger Conditions

RL training workflows are triggered by:

**File Changes:**
- Python files (`**/*.py`)
- Configuration files (`verl/trainer/config/*.yaml`)
- E2E test scripts (`tests/e2e/*.sh`)
- Workflow files themselves

**Branches:**
- `main` branch
- `v0.2.x` release branch

**Sources:** [.github/workflows/e2e_gsm8k.yml:1-21]()

## Related Pages

- [PRM Training](#2.1) - Core PRMTrainer implementation
- [Training Configurations](#2.6) - Detailed configuration options (rmpad, sequence parallelism, etc.)
- [GSM8K E2E Tests](#4.2.1) - Complete testing documentation for GSM8K workflows
- [Infrastructure & Environment](#5) - Hardware and container setup details

---

# Page: Large-Scale Training with Megatron-LM

# Large-Scale Training with Megatron-LM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)
- [.github/workflows/e2e_gsm8k_megatron.yml](.github/workflows/e2e_gsm8k_megatron.yml)

</details>



## Purpose and Scope

This page documents the integration of NVIDIA's Megatron-LM framework for large-scale distributed training of Process Reward Models. The Megatron-LM integration enables efficient training of large language models using advanced parallelism strategies including tensor parallelism, pipeline parallelism, and distributed optimizer techniques.

This documentation covers:
- Megatron-LM container environment and dependencies
- Training workflow and execution pipeline
- Configuration for specific model architectures (Deepseek, Qwen)
- E2E test workflows validating Megatron-LM integration

For standard training workflows without Megatron-LM, see [Supervised Fine-Tuning (SFT)](#2.2). For reinforcement learning training, see [Reinforcement Learning](#2.4). For detailed E2E test documentation, see [Megatron E2E Tests](#4.2.4).

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:1-59]()

## Megatron-LM Integration Overview

The PURE repository integrates Megatron-LM version `core_r0.11.0` from NVIDIA's Megatron-LM framework. This integration is specifically designed for training large-scale models that require advanced distributed training capabilities beyond what standard PyTorch distributed training provides.

The integration is validated through dedicated E2E tests that verify training functionality on both Deepseek and Qwen model architectures using the GSM8K dataset.

### Key Components

| Component | Version/Configuration | Purpose |
|-----------|----------------------|---------|
| Megatron-LM Core | core_r0.11.0 | Base framework for large-scale training |
| PyTorch | 2.4.0 | Deep learning framework |
| CUDA | 12.4 | GPU acceleration |
| Transformer Engine | 2.0 | Optimized transformer operations |
| vLLM | 0.6.3 | Fast inference during evaluation |
| Ray | 2.10 | Distributed computing orchestration |

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:2](), [.github/workflows/e2e_gsm8k_megatron.yml:37]()

## Container Environment

### Megatron-LM Docker Image

The Megatron-LM integration runs in a specialized Docker container that includes all necessary dependencies:

```
whatcanyousee/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te2.0-megatron0.11.0-v0.0.5
```

This container differs from the standard training container by including:
- Megatron-LM core library (version 0.11.0) at `/opt/nvidia/Megatron-LM`
- Transformer Engine 2.0 (upgraded from 1.7 in standard container)
- Pre-configured PYTHONPATH for Megatron-LM integration

### Container Configuration

```mermaid
graph TB
    subgraph "Container Environment"
        IMG["Container Image<br/>whatcanyousee/verl:...megatron0.11.0-v0.0.5"]
        
        subgraph "Core Dependencies"
            TORCH["PyTorch 2.4.0<br/>CUDA 12.4"]
            MEGA["Megatron-LM 0.11.0<br/>/opt/nvidia/Megatron-LM"]
            TE["Transformer Engine 2.0"]
        end
        
        subgraph "Distributed Training"
            RAY["Ray 2.10"]
            VLLM["vLLM 0.6.3"]
        end
        
        subgraph "Runtime Configuration"
            GPUS["--gpus all<br/>8x L20 GPUs"]
            SHM["--shm-size=10g"]
            PYTHONPATH["PYTHONPATH<br/>/opt/nvidia/Megatron-LM"]
        end
    end
    
    IMG --> TORCH
    IMG --> MEGA
    IMG --> TE
    IMG --> RAY
    IMG --> VLLM
    
    MEGA --> PYTHONPATH
    GPUS --> IMG
    SHM --> IMG

```

**Container Runtime Options:**
- Full GPU access via `--gpus all`
- 10GB shared memory for inter-process communication
- Dedicated L20 GPU runner pool (`l20-0`)

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:37-38](), [.github/workflows/e2e_gsm8k_megatron.yml:30]()

## Training Workflow Architecture

### Workflow Execution Pipeline

The Megatron-LM training workflow follows a structured execution pipeline that prepares the environment, processes data, and executes training for multiple model configurations.

```mermaid
graph TD
    CHECKOUT["Checkout Repository<br/>actions/checkout@11bd71901bbe"]
    
    INSTALL["Install Dependencies<br/>pip3 install hf_transfer<br/>pip3 install -e .[test]"]
    
    PREPARE["Prepare Dataset<br/>examples/data_preprocess/gsm8k.py"]
    
    ENV["Set Environment<br/>PYTHONPATH=/opt/nvidia/Megatron-LM"]
    
    DEEPSEEK["Train Deepseek Model<br/>tests/e2e/run_deepseek_megatron.sh"]
    
    QWEN["Train Qwen Model<br/>tests/e2e/run_qwen_megatron.sh"]
    
    RAYSTOP1["ray stop --force"]
    RAYSTOP2["ray stop --force"]
    
    CHECKOUT --> INSTALL
    INSTALL --> PREPARE
    PREPARE --> RAYSTOP1
    RAYSTOP1 --> ENV
    ENV --> DEEPSEEK
    DEEPSEEK --> RAYSTOP2
    RAYSTOP2 --> ENV
    ENV --> QWEN
```

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:39-59]()

### Environment Configuration

The Megatron-LM workflow requires specific environment variables to be set before training:

| Environment Variable | Value | Purpose |
|---------------------|-------|---------|
| `HTTP_PROXY` | `${{ secrets.PROXY_HTTP }}` | Corporate proxy for HTTP requests |
| `HTTPS_PROXY` | `${{ secrets.PROXY_HTTPS }}` | Corporate proxy for HTTPS requests |
| `NO_PROXY` | `localhost,127.0.0.1` | Bypass proxy for local connections |
| `HF_HUB_ENABLE_HF_TRANSFER` | `1` | Enable optimized Hugging Face transfers |
| `PYTHONPATH` | `/opt/nvidia/Megatron-LM` | Add Megatron-LM to Python path |

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:31-35](), [.github/workflows/e2e_gsm8k_megatron.yml:53](), [.github/workflows/e2e_gsm8k_megatron.yml:58]()

## Model Configurations

### Supported Model Architectures

The Megatron-LM integration supports two primary model architectures, each validated through dedicated E2E tests:

#### 1. Deepseek Model Configuration

Training script: `tests/e2e/run_deepseek_megatron.sh`

This configuration trains a Deepseek model using Megatron-LM on the GSM8K dataset. The test validates:
- Megatron-LM integration with Deepseek architecture
- Distributed training across 8 L20 GPUs
- GSM8K dataset processing and training convergence

**Execution:**
```bash
export PYTHONPATH=$PYTHONPATH:/opt/nvidia/Megatron-LM
bash tests/e2e/run_deepseek_megatron.sh
```

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:50-54]()

#### 2. Qwen Model Configuration

Training script: `tests/e2e/run_qwen_megatron.sh`

This configuration trains a Qwen model using Megatron-LM on the GSM8K dataset. The test validates:
- Megatron-LM integration with Qwen architecture
- Distributed training across 8 L20 GPUs
- GSM8K dataset processing and training convergence

**Execution:**
```bash
export PYTHONPATH=$PYTHONPATH:/opt/nvidia/Megatron-LM
bash tests/e2e/run_qwen_megatron.sh
```

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:55-59]()

### Model Configuration Matrix

```mermaid
graph LR
    subgraph "Model Architectures"
        DEEPSEEK["Deepseek Model<br/>run_deepseek_megatron.sh"]
        QWEN["Qwen Model<br/>run_qwen_megatron.sh"]
    end
    
    subgraph "Training Framework"
        MEGATRON["Megatron-LM 0.11.0"]
    end
    
    subgraph "Dataset"
        GSM8K["GSM8K Dataset<br/>examples/data_preprocess/gsm8k.py"]
    end
    
    subgraph "Hardware"
        GPU["8x L20 GPUs<br/>l20-0 runner"]
    end
    
    DEEPSEEK --> MEGATRON
    QWEN --> MEGATRON
    MEGATRON --> GSM8K
    MEGATRON --> GPU
```

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:50-59]()

## E2E Test Execution

### Test Workflow Structure

The Megatron-LM E2E test workflow (`e2e_gsm8k_megatron`) is triggered on:
- Push to `main` or `v0.2.x` branches
- Pull requests to `main` or `v0.2.x` branches
- Changes to Python files (`**/*.py`)
- Changes to YAML configuration files (`verl/trainer/config/*.yaml`)
- Changes to test scripts (`tests/e2e/*.sh`)
- Changes to the workflow file itself

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:4-22]()

### Test Execution Steps

The complete test execution follows this sequence:

1. **Repository Checkout**
   - Uses `actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683` (v4.2.2)
   - Fetches full repository history (`fetch-depth: 0`)

2. **Dependency Installation**
   - Installs `hf_transfer` for optimized Hugging Face downloads
   - Installs PURE repository with test dependencies: `pip3 install -e .[test]`

3. **Dataset Preparation**
   - Executes `examples/data_preprocess/gsm8k.py` to prepare GSM8K dataset
   - Creates processed dataset files for training

4. **Ray Cluster Management**
   - Executes `ray stop --force` before each training run
   - Ensures clean Ray cluster state between tests

5. **Megatron Environment Setup**
   - Sets `PYTHONPATH=$PYTHONPATH:/opt/nvidia/Megatron-LM`
   - Required for Megatron-LM imports and functionality

6. **Model Training Execution**
   - Trains Deepseek model via `run_deepseek_megatron.sh`
   - Trains Qwen model via `run_qwen_megatron.sh`
   - Each training run validates complete training pipeline

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:39-59]()

### Ray Cluster Management

Ray cluster management is critical in the Megatron-LM workflow to prevent resource conflicts:

```mermaid
graph TD
    START["Test Start"]
    
    STOP1["ray stop --force<br/>Before Deepseek Training"]
    ENV1["Export PYTHONPATH<br/>/opt/nvidia/Megatron-LM"]
    DEEP["Execute run_deepseek_megatron.sh"]
    
    STOP2["ray stop --force<br/>Before Qwen Training"]
    ENV2["Export PYTHONPATH<br/>/opt/nvidia/Megatron-LM"]
    QWEN["Execute run_qwen_megatron.sh"]
    
    END["Test Complete"]
    
    START --> STOP1
    STOP1 --> ENV1
    ENV1 --> DEEP
    DEEP --> STOP2
    STOP2 --> ENV2
    ENV2 --> QWEN
    QWEN --> END
```

The `ray stop --force` command ensures:
- Clean shutdown of previous Ray clusters
- Release of GPU resources
- Prevent port conflicts
- Fresh initialization for each training run

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:52](), [.github/workflows/e2e_gsm8k_megatron.yml:57]()

## Comparison with Standard Training

### Workflow Differences

The Megatron-LM workflow differs from the standard training workflow in several key aspects:

| Aspect | Standard Training | Megatron-LM Training |
|--------|------------------|---------------------|
| **Workflow File** | `e2e_gsm8k.yml` | `e2e_gsm8k_megatron.yml` |
| **Runner** | `l20-1` | `l20-0` |
| **Container Image** | `verlai/verl:...te1.7-v0.0.3` | `whatcanyousee/verl:...megatron0.11.0-v0.0.5` |
| **Transformer Engine** | 1.7 | 2.0 |
| **Megatron-LM** | Not included | 0.11.0 |
| **PYTHONPATH Setup** | Not required | Requires `/opt/nvidia/Megatron-LM` |
| **Test Configurations** | 9 configurations (function RM, model RM, various optimizations) | 2 configurations (Deepseek, Qwen) |
| **Training Scripts** | Multiple scripts for different RM types and optimizations | Dedicated Megatron scripts |

**Sources:** [.github/workflows/e2e_gsm8k.yml:29](), [.github/workflows/e2e_gsm8k.yml:36](), [.github/workflows/e2e_gsm8k_megatron.yml:30](), [.github/workflows/e2e_gsm8k_megatron.yml:37]()

### Feature Comparison

```mermaid
graph TB
    subgraph "Standard Training (e2e_gsm8k.yml)"
        STD_RM["Reward Model Variants<br/>function_rm, model_rm"]
        STD_ALGO["RL Algorithms<br/>PPO, GRPO, ReMax"]
        STD_OPT["Optimizations<br/>rmpad, ulysses, seq_balance, liger_kernel"]
        STD_CKPT["Checkpoint Management<br/>Save and load testing"]
    end
    
    subgraph "Megatron Training (e2e_gsm8k_megatron.yml)"
        MEGA_ARCH["Model Architectures<br/>Deepseek, Qwen"]
        MEGA_LIB["Megatron-LM 0.11.0<br/>Tensor/Pipeline Parallelism"]
        MEGA_TE["Transformer Engine 2.0<br/>Advanced Optimizations"]
    end
    
    subgraph "Common Components"
        GSM8K_DATA["GSM8K Dataset<br/>examples/data_preprocess/gsm8k.py"]
        RAY_CLUSTER["Ray Distributed Computing"]
        GPU_POOL["8x L20 GPUs"]
    end
    
    STD_RM --> GSM8K_DATA
    STD_ALGO --> RAY_CLUSTER
    STD_OPT --> GPU_POOL
    STD_CKPT --> GSM8K_DATA
    
    MEGA_ARCH --> GSM8K_DATA
    MEGA_LIB --> RAY_CLUSTER
    MEGA_TE --> GPU_POOL
```

**Standard Training Focus:**
- Tests multiple reward model types and RL algorithms
- Validates various optimization strategies (rmpad, sequence parallelism, dynamic batching)
- Tests checkpoint save/load functionality
- Comprehensive coverage of training configurations

**Megatron-LM Training Focus:**
- Tests large-scale distributed training capabilities
- Validates Megatron-LM integration with specific architectures
- Focuses on models that benefit from advanced parallelism
- Ensures compatibility with Transformer Engine 2.0

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86](), [.github/workflows/e2e_gsm8k_megatron.yml:50-59]()

## Training Script Integration

### Script Location and Execution

The Megatron-LM training scripts are located in the `tests/e2e/` directory and follow a naming convention that clearly identifies them as Megatron-specific:

- `tests/e2e/run_deepseek_megatron.sh` - Deepseek model training script
- `tests/e2e/run_qwen_megatron.sh` - Qwen model training script

These scripts differ from standard training scripts (e.g., `run_qwen_gsm8k_function_rm.sh`) by incorporating Megatron-LM-specific configuration and execution logic.

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:54](), [.github/workflows/e2e_gsm8k_megatron.yml:59]()

### Required Environment Setup

Before executing any Megatron-LM training script, the following environment setup is required:

```bash
# Export Megatron-LM to PYTHONPATH
export PYTHONPATH=$PYTHONPATH:/opt/nvidia/Megatron-LM

# Ensure clean Ray cluster state
ray stop --force

# Execute training script
bash tests/e2e/run_deepseek_megatron.sh
```

This setup ensures:
1. Megatron-LM libraries are discoverable by Python
2. No conflicting Ray clusters are running
3. Training can initialize distributed resources correctly

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:52-54]()

## Hardware and Resource Requirements

### GPU Configuration

Megatron-LM training runs on the `l20-0` self-hosted runner with the following specifications:

| Resource | Configuration |
|----------|--------------|
| **GPU Type** | L20 |
| **GPU Count** | 8 |
| **Runner Pool** | l20-0 (dedicated for Megatron workloads) |
| **Shared Memory** | 10GB per container |
| **GPU Access** | Full access via `--gpus all` |

The separation of Megatron training onto the `l20-0` runner pool (versus `l20-1` for standard training) allows:
- Concurrent execution of standard and Megatron tests
- Isolation of resource-intensive Megatron workloads
- Independent failure domains for different test suites

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:30](), [.github/workflows/e2e_gsm8k_megatron.yml:38](), [.github/workflows/e2e_gsm8k.yml:29]()

### Resource Allocation Strategy

```mermaid
graph TB
    subgraph "Self-Hosted Infrastructure"
        subgraph "l20-0 Runner (Megatron)"
            L20_0_GPU["8x L20 GPUs"]
            MEGA_CONTAINER["Megatron Container<br/>megatron0.11.0-v0.0.5"]
            MEGA_TESTS["Megatron E2E Tests<br/>run_deepseek_megatron.sh<br/>run_qwen_megatron.sh"]
        end
        
        subgraph "l20-1 Runner (Standard)"
            L20_1_GPU["8x L20 GPUs"]
            STD_CONTAINER["Standard Container<br/>te1.7-v0.0.3"]
            STD_TESTS["Standard E2E Tests<br/>9 configurations"]
        end
    end
    
    L20_0_GPU --> MEGA_CONTAINER
    MEGA_CONTAINER --> MEGA_TESTS
    
    L20_1_GPU --> STD_CONTAINER
    STD_CONTAINER --> STD_TESTS
```

This allocation strategy enables:
- Parallel test execution across runner pools
- Resource isolation between Megatron and standard workloads
- Independent scaling of Megatron-specific infrastructure

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:30](), [.github/workflows/e2e_gsm8k.yml:29]()

---

# Page: Training Configurations

# Training Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)
- [.github/workflows/e2e_sft.yml](.github/workflows/e2e_sft.yml)
- [PRM/ds_config_zero2.json](PRM/ds_config_zero2.json)

</details>



This document provides a comprehensive guide to the training configuration options available in the PURE repository. These configurations enable optimization of training performance, memory efficiency, and computational resource utilization across different hardware setups and model scales.

**Scope:** This page covers infrastructure-level training configurations including memory optimization (rmpad), parallelism strategies (sequence parallelism), dynamic batching, kernel optimizations (Liger), and DeepSpeed integration. For algorithmic configurations like reward model types and RL algorithms, see [Reinforcement Learning](#2.4). For model architecture configurations, see [PRM Training](#2.1) and [Large-Scale Training with Megatron-LM](#2.5).

## Configuration Overview

The PURE training system supports multiple orthogonal configuration dimensions that can be combined to optimize training for specific scenarios. The system validates these configurations through comprehensive E2E tests that ensure compatibility across different combinations.

```mermaid
graph TB
    subgraph "Memory Optimization"
        RMPAD_ON["rmpad enabled"]
        RMPAD_OFF["rmpad disabled"]
    end
    
    subgraph "Parallelism Strategy"
        SP_NONE["Standard (no SP)"]
        SP_ULYSSES["Ulysses SP (sp=2)"]
    end
    
    subgraph "Batching Strategy"
        BATCH_FIXED["Fixed Batch Size"]
        BATCH_DYNAMIC["Dynamic Batch Size<br/>(seq_balance)"]
    end
    
    subgraph "Kernel Optimization"
        KERNEL_STANDARD["Standard Kernels"]
        KERNEL_LIGER["Liger Kernel"]
    end
    
    subgraph "Memory Management"
        DS_NONE["No DeepSpeed"]
        DS_ZERO2["DeepSpeed ZeRO-2"]
    end
    
    RMPAD_ON --> SP_ULYSSES
    RMPAD_ON --> BATCH_DYNAMIC
    RMPAD_ON --> KERNEL_LIGER
    
    SP_ULYSSES --> DS_ZERO2
    BATCH_DYNAMIC --> DS_ZERO2
    KERNEL_LIGER --> DS_ZERO2
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:1-87](), [.github/workflows/e2e_sft.yml:1-66]()

### Configuration Matrix

The following table shows the primary configuration options and their availability across different training modes:

| Configuration | PRM Training | SFT | RL (PPO/GRPO/ReMax) | Megatron |
|--------------|--------------|-----|---------------------|----------|
| **rmpad** | ✓ | ✓ | ✓ | ✓ |
| **Sequence Parallelism (Ulysses)** | ✓ | ✓ | ✓ | - |
| **Dynamic Batch Size** | ✓ | - | ✓ | - |
| **Liger Kernel** | ✓ | ✓ | ✓ | - |
| **DeepSpeed ZeRO-2** | ✓ | ✓ | ✓ | ✓ |

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86](), [.github/workflows/e2e_sft.yml:49-64]()

## rmpad Configuration

The `rmpad` optimization is a memory efficiency technique that reduces padding overhead in sequence processing. This configuration can significantly impact memory usage and training throughput.

### Enabling/Disabling rmpad

The `rmpad` flag is controlled through training scripts and affects how sequences are processed during training:

**With rmpad (default for most configurations):**
```bash
bash tests/e2e/run_qwen_gsm8k_function_rm.sh
```

**Without rmpad:**
```bash
bash tests/e2e/run_qwen_gsm8k_function_rm_no_rmpad.sh
```

### Configuration Behavior

```mermaid
graph LR
    INPUT["Input Sequences<br/>Variable Length"]
    
    subgraph "rmpad enabled"
        PACK1["Pack sequences efficiently"]
        REDUCE1["Minimize padding tokens"]
        COMPUTE1["Compute on packed data"]
    end
    
    subgraph "rmpad disabled"
        PAD2["Pad to max length"]
        COMPUTE2["Compute on padded data"]
        WASTE2["Wasted computation<br/>on padding"]
    end
    
    INPUT --> PACK1
    INPUT --> PAD2
    
    PACK1 --> REDUCE1
    REDUCE1 --> COMPUTE1
    
    PAD2 --> COMPUTE2
    COMPUTE2 --> WASTE2
```

### Test Coverage

The E2E test suite validates rmpad configurations across multiple scenarios:

| Test Configuration | rmpad Status | Script |
|-------------------|--------------|--------|
| Function RM (PPO) | Enabled | `run_qwen_gsm8k_function_rm.sh` |
| Function RM (PPO) | Disabled | `run_qwen_gsm8k_function_rm_no_rmpad.sh` |
| Function RM (GRPO) | Enabled | `run_qwen_gsm8k_function_rm_grpo.sh` |
| Function RM (ReMax) | Enabled | `run_qwen_gsm8k_function_rm_remax.sh` |
| Model RM | Enabled | `run_qwen_gsm8k_model_rm.sh` |
| Model RM | Disabled | `run_qwen_gsm8k_model_rm_no_rmpad.sh` |
| Model RM + Ulysses | Enabled | `run_qwen_gsm8k_model_rm_ulysses.sh` |
| Model RM + Dynamic Batch | Enabled | `run_qwen_gsm8k_model_rm_seq_balance.sh` |
| Model RM + Liger | Enabled | `run_qwen_gsm8k_model_rm_liger_kernel.sh` |

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86]()

## Sequence Parallelism (Ulysses)

Sequence parallelism using the Ulysses method enables splitting long sequences across multiple devices, allowing training on sequences that would not fit on a single GPU.

### Ulysses Configuration

The Ulysses sequence parallelism is configured with `sp=2` parameter, splitting sequences across 2 devices:

```bash
bash tests/e2e/run_qwen_gsm8k_model_rm_ulysses.sh
bash examples/sft/gsm8k/run_qwen_05_sp2.sh 8 $HOME/ckpts/
```

### Architecture

```mermaid
graph TB
    SEQ["Input Sequence<br/>Length L"]
    
    subgraph "Sequence Parallelism (sp=2)"
        SPLIT["Split sequence into chunks"]
        GPU1["GPU 1: Process L/2"]
        GPU2["GPU 2: Process L/2"]
        SYNC["Synchronize activations"]
        COMBINE["Combine results"]
    end
    
    SEQ --> SPLIT
    SPLIT --> GPU1
    SPLIT --> GPU2
    GPU1 --> SYNC
    GPU2 --> SYNC
    SYNC --> COMBINE
```

### Loss Matching Validation

The system includes specific tests to validate that sequence parallelism produces identical results to the standard implementation:

```bash
bash tests/sft/run_sft_sp_loss_match.sh
```

This test ensures numerical consistency between:
- Standard implementation (no sequence parallelism)
- Ulysses sequence parallelism (sp=2)

**Sources:** [.github/workflows/e2e_gsm8k.yml:75-78](), [.github/workflows/e2e_sft.yml:53-60]()

## Dynamic Batch Size

Dynamic batch size (also referred to as `seq_balance`) automatically adjusts batch sizes based on sequence lengths to maximize GPU utilization and maintain consistent memory usage.

### Configuration

Dynamic batching is enabled through specific training scripts:

```bash
bash tests/e2e/run_qwen_gsm8k_model_rm_seq_balance.sh
```

### Batching Strategy

```mermaid
graph LR
    SEQUENCES["Input Sequences<br/>Variable Lengths"]
    
    subgraph "Dynamic Batch Size Strategy"
        ANALYZE["Analyze sequence lengths"]
        COMPUTE["Compute optimal batch size"]
        ADJUST["Adjust batch dynamically"]
    end
    
    subgraph "Fixed Batch Size"
        FIXED["Fixed batch size N"]
        UNBALANCED["Potentially unbalanced GPU usage"]
    end
    
    SEQUENCES --> ANALYZE
    SEQUENCES --> FIXED
    
    ANALYZE --> COMPUTE
    COMPUTE --> ADJUST
    FIXED --> UNBALANCED
```

### Benefits

- **Memory Efficiency:** Prevents OOM errors by reducing batch size for longer sequences
- **GPU Utilization:** Increases batch size for shorter sequences to maintain throughput
- **Balanced Training:** Maintains more consistent step times across different sequence length distributions

**Sources:** [.github/workflows/e2e_gsm8k.yml:79-82]()

## Liger Kernel

Liger Kernel provides optimized CUDA kernels for specific operations in transformer models, reducing memory usage and improving computational efficiency.

### Enabling Liger Kernel

Liger Kernel can be enabled in both SFT and RL training:

**RL Training with Liger:**
```bash
bash tests/e2e/run_qwen_gsm8k_model_rm_liger_kernel.sh
```

**SFT Training with Liger + Sequence Parallelism:**
```bash
bash tests/sft/run_sft_qwen05_sp2_liger.sh 8 $HOME/ckpts/
```

### Optimized Operations

```mermaid
graph TB
    MODEL["Transformer Model"]
    
    subgraph "Liger Kernel Optimizations"
        ATTN["Flash Attention kernels"]
        LAYERNORM["Fused LayerNorm"]
        ACTIV["Fused Activations"]
        EMB["Embedding operations"]
    end
    
    subgraph "Standard Kernels"
        STD_ATTN["Standard attention"]
        STD_LN["Standard LayerNorm"]
        STD_ACT["Standard activations"]
    end
    
    MODEL --> ATTN
    MODEL --> LAYERNORM
    MODEL --> ACTIV
    MODEL --> EMB
```

### Compatibility

Liger Kernel is compatible with:
- Sequence parallelism (Ulysses)
- rmpad optimization
- Model-based reward models
- DeepSpeed ZeRO-2

**Sources:** [.github/workflows/e2e_gsm8k.yml:83-86](), [.github/workflows/e2e_sft.yml:61-64]()

## DeepSpeed ZeRO-2 Configuration

DeepSpeed ZeRO (Zero Redundancy Optimizer) Stage 2 provides memory optimization by partitioning optimizer states and gradients across GPUs.

### Configuration File

The DeepSpeed ZeRO-2 configuration is defined in `PRM/ds_config_zero2.json`:

```mermaid
graph TB
    CONFIG["ds_config_zero2.json"]
    
    subgraph "Precision Settings"
        FP16["fp16: auto-enabled"]
        BF16["bf16: auto-enabled"]
        LOSS_SCALE["Loss scaling: dynamic"]
    end
    
    subgraph "Optimizer Configuration"
        OPT_TYPE["Type: AdamW"]
        OPT_PARAMS["Parameters: auto-configured"]
    end
    
    subgraph "Scheduler"
        SCHED_TYPE["Type: WarmupLR"]
        SCHED_PARAMS["Warmup parameters: auto"]
    end
    
    subgraph "ZeRO-2 Optimization"
        STAGE["Stage: 2"]
        OFFLOAD["Offload optimizer: none"]
        ALLGATHER["Allgather optimizations"]
        REDUCE["Reduce scatter optimizations"]
        OVERLAP["Overlap communication"]
    end
    
    CONFIG --> FP16
    CONFIG --> BF16
    CONFIG --> OPT_TYPE
    CONFIG --> SCHED_TYPE
    CONFIG --> STAGE
```

### Key Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `zero_optimization.stage` | `2` | Enable ZeRO Stage 2 |
| `optimizer.type` | `AdamW` | Optimizer algorithm |
| `scheduler.type` | `WarmupLR` | Learning rate scheduler |
| `fp16.enabled` | `auto` | Auto-detect FP16 capability |
| `bf16.enabled` | `auto` | Auto-detect BF16 capability |
| `offload_optimizer.device` | `none` | No CPU offloading |
| `allgather_bucket_size` | `2e8` | Bucket size for allgather |
| `reduce_bucket_size` | `2e8` | Bucket size for reduce scatter |
| `contiguous_gradients` | `true` | Memory optimization |
| `overlap_comm` | `true` | Overlap communication with compute |

### Memory Partitioning Strategy

```mermaid
graph LR
    subgraph "GPU 1"
        G1_PARAM["Parameters: Full copy"]
        G1_OPT["Optimizer states: 1/N"]
        G1_GRAD["Gradients: 1/N"]
    end
    
    subgraph "GPU 2"
        G2_PARAM["Parameters: Full copy"]
        G2_OPT["Optimizer states: 1/N"]
        G2_GRAD["Gradients: 1/N"]
    end
    
    subgraph "GPU N"
        GN_PARAM["Parameters: Full copy"]
        GN_OPT["Optimizer states: 1/N"]
        GN_GRAD["Gradients: 1/N"]
    end
    
    SYNC["Gradient Synchronization"]
    
    G1_GRAD --> SYNC
    G2_GRAD --> SYNC
    GN_GRAD --> SYNC
```

**Sources:** [PRM/ds_config_zero2.json:1-52]()

## Configuration Combinations

The E2E test suite systematically validates various configuration combinations to ensure compatibility and correctness.

### Tested Combinations Matrix

```mermaid
graph TB
    BASE["Base Training"]
    
    subgraph "Function-based RM Configurations"
        FUNC_RMPAD["Function RM + rmpad"]
        FUNC_NO_RMPAD["Function RM + no rmpad"]
        FUNC_GRPO["Function RM + rmpad + GRPO"]
        FUNC_REMAX["Function RM + rmpad + ReMax"]
    end
    
    subgraph "Model-based RM Configurations"
        MODEL_RMPAD["Model RM + rmpad"]
        MODEL_NO_RMPAD["Model RM + no rmpad"]
        MODEL_ULYSSES["Model RM + rmpad + Ulysses sp=2"]
        MODEL_DYNAMIC["Model RM + rmpad + Dynamic batch"]
        MODEL_LIGER["Model RM + rmpad + Liger kernel"]
    end
    
    BASE --> FUNC_RMPAD
    BASE --> FUNC_NO_RMPAD
    BASE --> FUNC_GRPO
    BASE --> FUNC_REMAX
    
    BASE --> MODEL_RMPAD
    BASE --> MODEL_NO_RMPAD
    BASE --> MODEL_ULYSSES
    BASE --> MODEL_DYNAMIC
    BASE --> MODEL_LIGER
```

### E2E Test Execution Flow

The GSM8K E2E test workflow executes configurations in a specific order to validate dependencies and checkpoint loading:

1. **Function RM + rmpad (PPO)** - Save checkpoint
2. **Function RM + no rmpad (PPO)** - Load checkpoint from step 1
3. **Function RM + rmpad (GRPO)** - Independent test
4. **Function RM + rmpad (ReMax)** - Independent test
5. **Model RM + rmpad** - Independent test
6. **Model RM + no rmpad** - Independent test
7. **Model RM + Ulysses sp=2** - Independent test
8. **Model RM + Dynamic batch** - Independent test
9. **Model RM + Liger kernel** - Independent test

### Configuration Scripts

| Configuration | Script Path | Test Line |
|--------------|-------------|-----------|
| Function RM + rmpad | `tests/e2e/run_qwen_gsm8k_function_rm.sh` | [.github/workflows/e2e_gsm8k.yml:50-53]() |
| Function RM + no rmpad | `tests/e2e/run_qwen_gsm8k_function_rm_no_rmpad.sh` | [.github/workflows/e2e_gsm8k.yml:54-58]() |
| Function RM + GRPO | `tests/e2e/run_qwen_gsm8k_function_rm_grpo.sh` | [.github/workflows/e2e_gsm8k.yml:59-62]() |
| Function RM + ReMax | `tests/e2e/run_qwen_gsm8k_function_rm_remax.sh` | [.github/workflows/e2e_gsm8k.yml:63-66]() |
| Model RM + rmpad | `tests/e2e/run_qwen_gsm8k_model_rm.sh` | [.github/workflows/e2e_gsm8k.yml:67-70]() |
| Model RM + no rmpad | `tests/e2e/run_qwen_gsm8k_model_rm_no_rmpad.sh` | [.github/workflows/e2e_gsm8k.yml:71-74]() |
| Model RM + Ulysses | `tests/e2e/run_qwen_gsm8k_model_rm_ulysses.sh` | [.github/workflows/e2e_gsm8k.yml:75-78]() |
| Model RM + Dynamic | `tests/e2e/run_qwen_gsm8k_model_rm_seq_balance.sh` | [.github/workflows/e2e_gsm8k.yml:79-82]() |
| Model RM + Liger | `tests/e2e/run_qwen_gsm8k_model_rm_liger_kernel.sh` | [.github/workflows/e2e_gsm8k.yml:83-86]() |

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86]()

## Testing and Validation

The training configurations are validated through multiple test workflows that run on self-hosted L20 GPU runners.

### Test Infrastructure

```mermaid
graph TB
    subgraph "Test Environment"
        RUNNER["Self-hosted Runner: l20-1"]
        CONTAINER["Container: verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3"]
        GPUS["8x L20 GPUs"]
        SHM["Shared Memory: 10GB"]
    end
    
    subgraph "Environment Variables"
        PROXY["HTTP_PROXY / HTTPS_PROXY"]
        HF["HF_HUB_ENABLE_HF_TRANSFER=1"]
    end
    
    subgraph "Test Workflow"
        CHECKOUT["Checkout code"]
        INSTALL["Install dependencies"]
        PREPARE["Prepare GSM8K dataset"]
        RUN_TESTS["Run configuration tests"]
        CLEANUP["Cleanup checkpoints"]
    end
    
    RUNNER --> CONTAINER
    CONTAINER --> GPUS
    CONTAINER --> SHM
    
    CONTAINER --> PROXY
    CONTAINER --> HF
    
    CHECKOUT --> INSTALL
    INSTALL --> PREPARE
    PREPARE --> RUN_TESTS
    RUN_TESTS --> CLEANUP
```

### Test Execution Pattern

Each configuration test follows a consistent pattern:

1. **Stop Ray:** `ray stop --force` - Clean up any existing Ray processes
2. **Execute Script:** `bash tests/e2e/run_<configuration>.sh` - Run the specific configuration
3. **Optional Cleanup:** Remove checkpoints if needed (`rm -rf ~/ckpt/*`)

### Validation Criteria

The E2E tests validate:
- **Training Completion:** All configurations complete without errors
- **Checkpoint Loading:** Models can save and load checkpoints correctly
- **Memory Stability:** No OOM errors during training
- **Numerical Consistency:** Loss matching tests verify equivalent results
- **GPU Utilization:** Effective use of all 8 GPUs

**Sources:** [.github/workflows/e2e_gsm8k.yml:28-87](), [.github/workflows/e2e_sft.yml:27-66]()

## Configuration Selection Guidelines

### When to Use Each Configuration

| Configuration | Use Case | Benefits | Trade-offs |
|--------------|----------|----------|------------|
| **rmpad enabled** | Most training scenarios | Lower memory, faster training | Slight implementation complexity |
| **rmpad disabled** | Debugging, baseline comparison | Simpler processing | Higher memory usage |
| **Ulysses sp=2** | Long sequences, limited VRAM | Enables longer sequences | Communication overhead |
| **Dynamic batch** | Variable sequence lengths | Optimal GPU utilization | Slightly inconsistent timing |
| **Liger kernel** | Production training | Lower memory, faster ops | Additional dependency |
| **DeepSpeed ZeRO-2** | Large models, limited VRAM | Reduced memory per GPU | Communication overhead |

### Recommended Combinations

**Memory-Constrained Setup:**
```
rmpad + Liger kernel + DeepSpeed ZeRO-2
```

**Long Sequence Training:**
```
rmpad + Ulysses sp=2 + DeepSpeed ZeRO-2
```

**Maximum Throughput:**
```
rmpad + Dynamic batch + Liger kernel
```

**Debugging/Development:**
```
rmpad disabled (standard configuration)
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:1-87](), [.github/workflows/e2e_sft.yml:1-66](), [PRM/ds_config_zero2.json:1-52]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PRM/eval/README.md](PRM/eval/README.md)
- [PRM/eval/bon.py](PRM/eval/bon.py)
- [PRM/eval/process_bench.py](PRM/eval/process_bench.py)

</details>



## Purpose and Scope

The Evaluation System provides a comprehensive framework for assessing the performance of Process Reward Models (PRMs) on mathematical reasoning tasks. This system supports three distinct evaluation methodologies: ProcessBench evaluation with multi-GPU batch inference, Best-of-N (BoN) answer selection, and PRMBench integration.

For information about the training system that produces models to be evaluated, see [Training System](#2). For details on the infrastructure used to run evaluations, see [Infrastructure & Environment](#5).

**Sources:** [PRM/eval/README.md:1-29]()

## System Architecture

The evaluation system is organized around three independent evaluation scripts, each targeting different aspects of PRM performance. All evaluation methods use the `AutoModelForTokenClassification` API from Hugging Face Transformers to load PRMs and compute step-level rewards.

```mermaid
graph TB
    subgraph Models["Model Sources"]
        HF["jinachris/PURE-PRM-7B<br/>(Hugging Face)"]
        CUSTOM["Custom Checkpoints<br/>(~/ckpt/)"]
    end
    
    subgraph Scripts["Evaluation Scripts"]
        PB["process_bench.py<br/>Multi-GPU + Batch"]
        BON["bon.py<br/>Single-GPU"]
        MR["mr_eval/<br/>PRMBench"]
    end
    
    subgraph Datasets["Benchmark Datasets"]
        PB_DS["Qwen/ProcessBench<br/>(gsm8k, math, olympiadbench, omnimath)"]
        BON_DS["RLHFlow/Deepseek-GSM8K-Test<br/>RLHFlow/Deepseek-MATH500-Test"]
        MR_DS["PRMBench Dataset"]
    end
    
    subgraph Compute["Computation Strategy"]
        MULTI["Accelerator + DistributedSampler<br/>torchrun --nproc_per_node"]
        SINGLE["Single Process<br/>python script.py"]
    end
    
    subgraph Outputs["Evaluation Metrics"]
        F1["F1 Score<br/>(error_acc * correct_acc)"]
        ACC["Accuracy<br/>(correct / total)"]
        REWARD["Outcome Rewards<br/>(sum of step rewards)"]
    end
    
    HF --> PB
    HF --> BON
    HF --> MR
    CUSTOM --> PB
    CUSTOM --> BON
    
    PB --> PB_DS
    BON --> BON_DS
    MR --> MR_DS
    
    PB --> MULTI
    BON --> SINGLE
    
    PB --> F1
    BON --> ACC
    BON --> REWARD
    MR --> ACC
```

**Sources:** [PRM/eval/README.md:1-29](), [PRM/eval/process_bench.py:1-184](), [PRM/eval/bon.py:1-102]()

## Model Loading and Tokenization

All evaluation scripts use a consistent approach to load PRMs via the `AutoModelForTokenClassification` API. The models are loaded with `torch.bfloat16` precision and `trust_remote_code=True` to support custom model implementations.

| Component | ProcessBench | Best-of-N | Configuration |
|-----------|-------------|-----------|---------------|
| Model Class | `AutoModelForTokenClassification` | `AutoModelForTokenClassification` | Token classification head |
| Device Strategy | `accelerator.device` (multi-GPU) | `"auto"` (single-GPU) | Accelerate vs device_map |
| Precision | `torch.bfloat16` | `torch.bfloat16` | Memory efficiency |
| Trust Code | `True` | `True` | Custom model support |
| Eval Mode | `model.eval()` | `model.eval()` | No gradient computation |

```mermaid
graph LR
    subgraph Loading["Model Loading Pipeline"]
        PATH["model_path<br/>(jinachris/PURE-PRM-7B)"]
        TOK["AutoTokenizer.from_pretrained()"]
        MODEL["AutoModelForTokenClassification.from_pretrained()"]
    end
    
    subgraph Config["Configuration"]
        DTYPE["torch_dtype=torch.bfloat16"]
        TRUST["trust_remote_code=True"]
        DEVICE["device_map='auto' or accelerator.device"]
    end
    
    subgraph Processing["Token Processing"]
        SEP["Step Separator Token<br/>(default: newline)"]
        MASK["Token Masks<br/>(score_ids)"]
        IDS["Input IDs<br/>(question + steps + separators)"]
    end
    
    PATH --> TOK
    PATH --> MODEL
    DTYPE --> MODEL
    TRUST --> MODEL
    DEVICE --> MODEL
    
    TOK --> SEP
    MODEL --> MASK
    SEP --> IDS
    MASK --> IDS
```

**Sources:** [PRM/eval/process_bench.py:95-99](), [PRM/eval/bon.py:33-42]()

## ProcessBench Evaluation

ProcessBench evaluation uses the `process_bench.py` script with distributed inference via `torchrun` and the Accelerate library. This is the most efficient evaluation method, supporting multi-GPU parallelism and batch processing.

### Command-Line Interface

```bash
torchrun --nproc_per_node=4 process_bench.py \
  --model jinachris/PURE-PRM-7B \
  --batch_size 24 \
  --num_of_workers 4 \
  --separator "\n" \
  --temperature 0.1
```

**Arguments:**
- `-m, --model`: Model path (Hugging Face Hub or local checkpoint)
- `-b, --batch_size`: Batch size per GPU (default: 24)
- `-w, --num_of_workers`: DataLoader workers (default: 4)
- `-s, --separator`: Step separator token (default: `"\n"`)
- `-t, --temperature`: Temperature for outcome reward calculation (default: 0.1)

**Sources:** [PRM/eval/README.md:3-13](), [PRM/eval/process_bench.py:172-179]()

### Benchmark Datasets

ProcessBench evaluates across four mathematical reasoning benchmarks from the `Qwen/ProcessBench` dataset:

| Dataset | Error Samples | Correct Samples | Total | Domain |
|---------|--------------|-----------------|-------|--------|
| gsm8k | 207 | 193 | 400 | Grade school math |
| math | 594 | 406 | 1000 | High school competition |
| olympiadbench | 661 | 339 | 1000 | Math olympiad |
| omnimath | 759 | 241 | 1000 | Diverse mathematical topics |

**Sources:** [PRM/eval/process_bench.py:84-89]()

### Batch Processing Pipeline

The `collate_fn()` function assembles batches by concatenating question prompts with completion steps and separator tokens:

```mermaid
graph TB
    subgraph Input["Input Processing"]
        BATCH["Batch of Samples"]
        PROMPT["Problem Text<br/>(tokenized)"]
        STEPS["Completion Steps<br/>(list of strings)"]
    end
    
    subgraph Tokenization["Token Assembly"]
        CONCAT["Concatenate:<br/>prompt + step1 + sep + step2 + sep + ..."]
        PAD["Right Pad to Max Length<br/>(pad_token_id)"]
        SCORE["Track score_ids<br/>(positions of separators)"]
    end
    
    subgraph Output["Batch Output"]
        IDS["input_ids<br/>(batch_size, seq_len)"]
        LABELS["labels<br/>(batch_size,)"]
        SIDS["score_ids<br/>(list of lists)"]
    end
    
    BATCH --> PROMPT
    BATCH --> STEPS
    PROMPT --> CONCAT
    STEPS --> CONCAT
    CONCAT --> PAD
    CONCAT --> SCORE
    PAD --> IDS
    SCORE --> SIDS
    BATCH --> LABELS
```

**Sources:** [PRM/eval/process_bench.py:17-48]()

### Distributed Inference

ProcessBench uses Accelerate's distributed training utilities to parallelize inference:

1. **Accelerator Setup**: `accelerator = Accelerator()` initializes distributed environment [process_bench.py:94]()
2. **Model Preparation**: `model = accelerator.prepare(model)` wraps model for distributed inference [process_bench.py:98]()
3. **DistributedSampler**: Splits dataset across GPUs without duplication [process_bench.py:104-110]()
4. **Gathering Results**: `gather_objects()` collects results from all processes [process_bench.py:54-67]()

**Sources:** [PRM/eval/process_bench.py:94-119]()

### Reward Calculation and Metrics

For each sample, the script computes:

1. **Step Rewards**: Probability difference between positive and negative classes
   - `score = prob[:, 1] - prob[:, 0]` [process_bench.py:136]()
2. **Outcome Reward**: Temperature-weighted sum of step rewards
   - `pred_or = ((-score / temperature).softmax(dim=-1) * score).sum()` [process_bench.py:137]()
3. **Match Prediction**: Binary classification based on outcome reward sign [process_bench.py:138-141]()

**Metrics Reported:**
- **Error Accuracy**: Accuracy on samples with incorrect solutions (label != -1)
- **Correct Accuracy**: Accuracy on samples with correct solutions (label == -1)
- **F1 Score**: Harmonic mean of error and correct accuracies: `2 * acc1 * acc2 / (acc1 + acc2)`
- **Average F1**: Mean F1 across all four benchmarks

**Sources:** [PRM/eval/process_bench.py:133-165]()

## Best-of-N (BoN) Evaluation

The `bon.py` script implements Best-of-N answer selection, where the PRM scores multiple candidate solutions and selects the one with the highest outcome reward. This evaluation tests the PRM's ability to identify correct solutions from a pool of candidates.

### Datasets and Structure

BoN evaluation uses two datasets with multiple candidate answers per question:

- **GSM8K**: `RLHFlow/Deepseek-GSM8K-Test`
- **MATH500**: `RLHFlow/Deepseek-MATH500-Test`

Each dataset entry contains:
- `prompt`: The math problem text
- `answers`: List of candidate solutions
- `label`: Binary labels indicating correct (1) or incorrect (0) solutions

**Sources:** [PRM/eval/bon.py:7-12]()

### Step Reward Computation

The `make_step_rewards()` function converts raw logits to step-level process rewards:

```mermaid
graph LR
    subgraph Input["Input"]
        LOGITS["logits<br/>(seq_len, num_labels)"]
        MASK["token_masks<br/>(boolean array)"]
    end
    
    subgraph Processing["Reward Calculation"]
        FILTER["logits[token_mask]<br/>(num_steps, 2)"]
        SOFTMAX["softmax(dim=-1)<br/>(probabilities)"]
        DIFF["probs[:, 1] - probs[:, 0]<br/>(process_reward)"]
    end
    
    subgraph Weighting["Weighted Sum"]
        WEIGHT["softmax(-reward / 0.1)<br/>(attention weights)"]
        WEIGHTED["weight * process_reward<br/>(min approximation)"]
    end
    
    LOGITS --> FILTER
    MASK --> FILTER
    FILTER --> SOFTMAX
    SOFTMAX --> DIFF
    DIFF --> WEIGHT
    WEIGHT --> WEIGHTED
```

The weighted sum with negative temperature (`-process_reward / 0.1`) approximates the minimum step reward, which is particularly useful for answer selection.

**Sources:** [PRM/eval/bon.py:14-27]()

### Evaluation Loop

For each question:
1. Tokenize the question prompt
2. For each candidate answer:
   - Split into steps by double newlines (`"\n\n"`)
   - Build input sequence: `question + step1 + sep + step2 + sep + ...`
   - Track separator positions in `score_ids`
   - Compute logits and extract step rewards
   - Sum step rewards to get outcome reward
3. Select answer with highest outcome reward
4. Check if selected answer is correct (label == 1)

**Sources:** [PRM/eval/bon.py:56-101]()

### Performance Limitations

The current implementation has known limitations:

> **Note:** This script currently lacks multi-GPU/batch inference and may run slowly. We welcome contributions to accelerate it following the approach in `process_bench.py` – PRs are encouraged!

**Current Characteristics:**
- Single-GPU execution only
- Sequential processing of answers (no batching)
- TODO comment at line 94: `# TODO: batch input & output`

**Sources:** [PRM/eval/README.md:23-29](), [PRM/eval/bon.py:94]()

## PRMBench Integration

PRMBench evaluation is integrated through the `mr_eval/` directory, which implements the official PRMBench protocol. The implementation is available in the official PRMBench repository as a contributed commit.

### Execution

```bash
bash mr_eval/scripts/examples/direct_run.sh
```

### Implementation Details

The PURE repository's PRMBench integration is based on a specific commit in the official PRMBench repository:
- Repository: `https://github.com/ssmisya/PRMBench`
- Commit: `3e9a9d10b88c1599e24bec5869bfa5caba2bcf40`

**Sources:** [PRM/eval/README.md:15-21]()

## Common Evaluation Components

### Step Separator Configuration

All evaluation scripts use a configurable step separator token to identify positions where rewards should be computed. The default separator is a newline character (`"\n"`), but this can be customized:

**ProcessBench:**
```bash
--separator "\n"  # Must match training configuration
```

**Best-of-N:**
```python
step_separator = "\n"
step_separator_token = tokenizer(step_separator, add_special_tokens=False, return_tensors='pt')['input_ids']
```

> **Important:** The separator must match the one used during training with TRL.

**Sources:** [PRM/eval/process_bench.py:177](), [PRM/eval/bon.py:44-49]()

### Score Position Tracking

Both scripts maintain lists of token positions (`score_ids`) where separator tokens appear and rewards should be extracted:

```mermaid
graph LR
    subgraph Sequence["Token Sequence"]
        Q["Question Tokens"]
        S1["Step 1 Tokens"]
        SEP1["[SEP]"]
        S2["Step 2 Tokens"]
        SEP2["[SEP]"]
        S3["Step 3 Tokens"]
        SEP3["[SEP]"]
    end
    
    subgraph Indices["score_ids"]
        ID1["index of SEP1"]
        ID2["index of SEP2"]
        ID3["index of SEP3"]
    end
    
    SEP1 -.-> ID1
    SEP2 -.-> ID2
    SEP3 -.-> ID3
```

**Validation:**
- ProcessBench: No explicit validation in code
- Best-of-N: Asserts all score positions contain separator tokens [bon.py:87]()

**Sources:** [PRM/eval/process_bench.py:19-28](), [PRM/eval/bon.py:71-87]()

## Output and Results

### ProcessBench Output

For each benchmark dataset, ProcessBench reports:
- Error accuracy (percentage)
- Correct accuracy (percentage)
- F1 score
- Average F1 across all benchmarks

Example output format:
```
gsm8k error acc: 85.5, correct acc: 92.3, f1: 88.8
math error acc: 78.2, correct acc: 85.1, f1: 81.5
olympiadbench error acc: 74.3, correct acc: 80.9, f1: 77.5
omnimath error acc: 71.8, correct acc: 78.4, f1: 75.0
ProcessBench. Average F1: 80.7
```

Results are also saved to `outputs/{model_name}/` directory.

**Sources:** [PRM/eval/process_bench.py:148-165]()

### Best-of-N Output

For each dataset, reports:
```
Accuracy on GSM8K: 0.XXX
Accuracy on MATH500: 0.XXX
```

**Sources:** [PRM/eval/bon.py:101]()

## Implementation Details

### Environment Configuration

Both scripts set:
```python
os.environ["TOKENIZERS_PARALLELISM"] = "false"
```
to avoid tokenizer parallelism warnings in multi-process environments.

**Sources:** [PRM/eval/process_bench.py:182]()

### Random Seed

ProcessBench sets a fixed random seed for reproducibility:
```python
set_seed(42)
```

The `set_seed()` function sets seeds for Python's random module, NumPy, PyTorch CPU, and PyTorch CUDA.

**Sources:** [PRM/eval/process_bench.py:69-73](), [PRM/eval/process_bench.py:181]()

### Model Inference Context

Both scripts use:
- `torch.no_grad()`: Disables gradient computation
- `accelerator.autocast()` (ProcessBench): Automatic mixed precision for efficiency
- `model.eval()`: Sets model to evaluation mode

**Sources:** [PRM/eval/process_bench.py:129-131](), [PRM/eval/bon.py:89-92]()

---

# Page: ProcessBench Evaluation

# ProcessBench Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PRM/eval/README.md](PRM/eval/README.md)
- [PRM/eval/process_bench.py](PRM/eval/process_bench.py)

</details>



## Purpose and Scope

This document covers the ProcessBench evaluation system for Process Reward Models (PRMs). ProcessBench is a benchmark for evaluating PRMs on mathematical reasoning tasks by assessing their ability to distinguish correct reasoning steps from incorrect ones. The evaluation script supports multi-GPU acceleration and batch inference for efficient evaluation at scale.

For Best-of-N evaluation methodology, see [Best-of-N (BoN) Evaluation](#3.2). For PRMBench integration, see [PRMBench Integration](#3.3).

## Overview

ProcessBench evaluation assesses PRM performance across four mathematical reasoning benchmarks: GSM8K, MATH, OlympiadBench, and OmniMath. The evaluation system loads a trained PRM (such as `jinachris/PURE-PRM-7B`), processes step-by-step reasoning chains, and computes F1 scores based on the model's ability to correctly classify reasoning paths as correct or erroneous.

The implementation in [PRM/eval/process_bench.py]() leverages the Hugging Face Accelerate library for distributed execution and supports batched inference for performance optimization.

**Sources:** [PRM/eval/README.md:1-13](), [PRM/eval/process_bench.py:1-184]()

## Evaluation Architecture

The following diagram illustrates the end-to-end evaluation flow:

```mermaid
graph TD
    subgraph "Input Layer"
        HF["Hugging Face Hub<br/>Qwen/ProcessBench"]
        MODEL["PRM Model<br/>AutoModelForTokenClassification"]
        TOKENIZER["AutoTokenizer"]
    end
    
    subgraph "Data Loading"
        DATASET["load_dataset()<br/>gsm8k, math,<br/>olympiadbench, omnimath"]
        SAMPLER["DistributedSampler<br/>Multi-GPU data sharding"]
        DATALOADER["DataLoader<br/>batch_size, num_workers"]
    end
    
    subgraph "Processing Pipeline"
        COLLATE["collate_fn()<br/>Tokenize problem + steps<br/>Track score positions"]
        INFERENCE["model.forward()<br/>Token classification logits"]
        SCORING["Score Computation<br/>prob[:,1] - prob[:,0]<br/>Weighted by softmax"]
    end
    
    subgraph "Aggregation"
        GATHER["gather_objects()<br/>Collect from all GPUs"]
        METRICS["Metric Calculation<br/>Error acc, Correct acc, F1"]
    end
    
    subgraph "Output"
        RESULTS["Console output<br/>F1 scores per dataset<br/>Average F1 across benchmarks"]
    end
    
    HF --> DATASET
    HF --> MODEL
    HF --> TOKENIZER
    
    DATASET --> SAMPLER
    SAMPLER --> DATALOADER
    
    DATALOADER --> COLLATE
    MODEL --> INFERENCE
    TOKENIZER --> COLLATE
    
    COLLATE --> INFERENCE
    INFERENCE --> SCORING
    
    SCORING --> GATHER
    GATHER --> METRICS
    
    METRICS --> RESULTS
```

**Sources:** [PRM/eval/process_bench.py:75-170]()

## ProcessBench Datasets

The evaluation system processes four datasets from the `Qwen/ProcessBench` Hugging Face repository. Each dataset contains reasoning problems with step-by-step solutions labeled as correct (label = -1) or erroneous (label != -1).

| Dataset | Error Examples | Correct Examples | Total |
|---------|----------------|------------------|-------|
| GSM8K | 207 | 193 | 400 |
| MATH | 594 | 406 | 1000 |
| OlympiadBench | 661 | 339 | 1000 |
| OmniMath | 759 | 241 | 1000 |

The dataset configurations are defined in [PRM/eval/process_bench.py:84-89]():

```python
configs = {
    'gsm8k': [207, 193],           # error / correct num
    'math': [594, 406], 
    'olympiadbench': [661, 339], 
    'omnimath': [759, 241],
}
```

**Sources:** [PRM/eval/process_bench.py:84-89](), [PRM/eval/process_bench.py:101-102]()

## Data Processing Pipeline

The following diagram shows how individual examples are processed through tokenization to scoring:

```mermaid
graph LR
    subgraph "Input Example"
        PROBLEM["problem field<br/>Question text"]
        STEPS["steps field<br/>List of reasoning steps"]
        LABEL["label field<br/>-1: correct<br/>!= -1: error"]
    end
    
    subgraph "collate_fn"
        TOKENIZE["Tokenize problem<br/>tokenizer(problem)"]
        APPEND["Iteratively append<br/>step + separator"]
        TRACK["Track score_ids<br/>Position after each step"]
        PAD["Right pad to max_len<br/>Batch assembly"]
    end
    
    subgraph "Model Inference"
        FORWARD["model(input_ids)<br/>outputs.logits"]
        EXTRACT["Extract logits<br/>at score_ids positions"]
    end
    
    subgraph "Scoring"
        SOFTMAX["softmax(logits)<br/>prob[:,1] - prob[:,0]"]
        WEIGHTED["(-score/temp).softmax()<br/>* score.sum()"]
        COMPARE["Compare pred_or vs 0<br/>Match with label"]
    end
    
    PROBLEM --> TOKENIZE
    STEPS --> APPEND
    LABEL --> COMPARE
    
    TOKENIZE --> APPEND
    APPEND --> TRACK
    TRACK --> PAD
    
    PAD --> FORWARD
    FORWARD --> EXTRACT
    
    EXTRACT --> SOFTMAX
    SOFTMAX --> WEIGHTED
    WEIGHTED --> COMPARE
```

**Sources:** [PRM/eval/process_bench.py:17-48](), [PRM/eval/process_bench.py:129-142]()

### Input Format

Each dataset example contains three fields:
- `problem`: The mathematical problem statement as a string
- `steps`: A list of reasoning steps (strings)
- `label`: -1 for correct solutions, other values for erroneous solutions

### Tokenization and Collation

The `collate_fn` function [PRM/eval/process_bench.py:17-48]() performs the following operations:

1. **Tokenize problem**: Convert the problem statement to token IDs without special tokens
2. **Append steps iteratively**: For each step in the solution:
   - Tokenize the step text
   - Append step tokens followed by separator tokens (default: `\n`)
   - Record the position of the last token as a `score_id`
3. **Right padding**: Pad sequences to the maximum length in the batch using `tokenizer.pad_token_id`
4. **Output**: Dictionary with `input_ids` (tensor), `labels` (list), and `score_ids` (list of lists)

The separator parameter is critical and must match the separator used during training (see argument `-s` or `--separator` in [PRM/eval/process_bench.py:177]()).

**Sources:** [PRM/eval/process_bench.py:17-48]()

### Scoring Mechanism

The scoring logic [PRM/eval/process_bench.py:129-142]() follows these steps:

1. **Model Forward Pass**: Pass `input_ids` through `AutoModelForTokenClassification` to obtain token-level logits with shape `(batch_size, sequence_length, 2)`

2. **Extract Step Scores**: For each example, extract logits at positions specified by `score_ids` (the last token position after each step)

3. **Compute Probability Difference**:
   ```python
   prob = logits[i, score_id].softmax(dim=-1)  # (steps, 2)
   score = prob[:, 1] - prob[:, 0]              # (steps,)
   ```
   This computes the difference between the probability of class 1 (correct) and class 0 (incorrect) for each step.

4. **Aggregate with Temperature**:
   ```python
   pred_or = ((-score / temperature).softmax(dim=-1) * score).sum()
   ```
   The scores are weighted by a temperature-scaled softmax and summed to produce the outcome reward `pred_or`.

5. **Classification**:
   - If `label != -1` (error case): Predict error if `pred_or <= 0`
   - If `label == -1` (correct case): Predict correct if `pred_or > 0`

The temperature parameter (default: 0.1) controls the sharpness of the score weighting.

**Sources:** [PRM/eval/process_bench.py:129-142]()

### Metrics

For each dataset, the evaluation computes:

1. **Error Accuracy (acc1)**: Percentage of correctly identified erroneous solutions [PRM/eval/process_bench.py:149-157]()
2. **Correct Accuracy (acc2)**: Percentage of correctly identified correct solutions [PRM/eval/process_bench.py:149-157]()
3. **F1 Score**: Harmonic mean of error and correct accuracy:
   ```
   F1 = 2 * acc1 * acc2 / (acc1 + acc2)
   ```

The final ProcessBench score is the average F1 across all four datasets [PRM/eval/process_bench.py:164-165]().

**Sources:** [PRM/eval/process_bench.py:149-165]()

## Multi-GPU and Batch Inference

The evaluation script leverages Hugging Face Accelerate for efficient distributed execution:

```mermaid
graph TB
    subgraph "Distributed Setup"
        ACCEL["Accelerator()<br/>Detect GPU topology"]
        MODEL_PREP["accelerator.prepare(model)<br/>Wrap for DDP"]
    end
    
    subgraph "Data Distribution"
        SAMPLER["DistributedSampler<br/>Split dataset by rank"]
        WORKERS["DataLoader workers<br/>Parallel loading"]
    end
    
    subgraph "Parallel Processing"
        GPU0["GPU 0<br/>Process batch subset"]
        GPU1["GPU 1<br/>Process batch subset"]
        GPU2["GPU 2<br/>Process batch subset"]
        GPU3["GPU 3<br/>Process batch subset"]
    end
    
    subgraph "Result Aggregation"
        GATHER["gather_objects()<br/>all_gather_object()"]
        MAIN["Main process<br/>Compute metrics"]
    end
    
    ACCEL --> MODEL_PREP
    ACCEL --> SAMPLER
    SAMPLER --> WORKERS
    
    WORKERS --> GPU0
    WORKERS --> GPU1
    WORKERS --> GPU2
    WORKERS --> GPU3
    
    GPU0 --> GATHER
    GPU1 --> GATHER
    GPU2 --> GATHER
    GPU3 --> GATHER
    
    GATHER --> MAIN
```

### Implementation Details

**Accelerate Initialization**: The script creates an `Accelerator` instance [PRM/eval/process_bench.py:94]() which automatically detects the distributed environment set up by `torchrun`.

**Model Preparation**: The model is wrapped using `accelerator.prepare(model)` [PRM/eval/process_bench.py:98]() to enable distributed data parallel execution.

**Data Sharding**: When multiple GPUs are detected (`accelerator.distributed_type == "MULTI_GPU"`), a `DistributedSampler` is created [PRM/eval/process_bench.py:104-110]() to ensure each GPU processes a unique subset of the data without overlap.

**Parallel DataLoader Workers**: The `num_workers` parameter [PRM/eval/process_bench.py:115]() enables parallel data loading, with each worker independently tokenizing examples.

**Result Gathering**: The custom `gather_objects` function [PRM/eval/process_bench.py:54-67]() uses `torch.distributed.all_gather_object` to collect results from all processes. Only the main process computes final metrics.

**Sources:** [PRM/eval/process_bench.py:54-67](), [PRM/eval/process_bench.py:94-118]()

## Command-Line Interface

The evaluation is invoked using `torchrun` for multi-GPU execution:

```bash
torchrun --nproc_per_node=4 process_bench.py \
  --model jinachris/PURE-PRM-7B \
  --batch_size 24 \
  --num_of_workers 4 \
  --separator "\n"
```

### Arguments

| Argument | Short | Type | Default | Description |
|----------|-------|------|---------|-------------|
| `--model` | `-m` | str | Required | Model path or Hugging Face Hub identifier |
| `--batch_size` | `-b` | int | 24 | Batch size per GPU |
| `--num_of_workers` | `-w` | int | 4 | Number of DataLoader workers |
| `--separator` | `-s` | str | `"\n"` | Step separator (must match training separator) |
| `--temperature` | `-t` | float | 0.1 | Temperature for score aggregation |

The argument definitions are in [PRM/eval/process_bench.py:173-179]().

**Important**: The `--separator` argument must match the separator used during PRM training. The default is `"\n"`, which is consistent with the PURE-PRM training configuration.

### Environment Configuration

The script sets `TOKENIZERS_PARALLELISM=false` [PRM/eval/process_bench.py:182]() to avoid conflicts with DataLoader multiprocessing, and uses a fixed random seed of 42 [PRM/eval/process_bench.py:69-73]() for reproducibility.

**Sources:** [PRM/eval/README.md:5-13](), [PRM/eval/process_bench.py:173-183]()

## Output and Results

### Console Output

During evaluation, the script displays:
- Progress bar for each dataset (on main process only)
- Per-dataset results showing:
  - Error accuracy (percentage of correctly identified errors)
  - Correct accuracy (percentage of correctly identified correct solutions)
  - F1 score
- Final average F1 score across all datasets

Example output format [PRM/eval/process_bench.py:160]():
```
gsm8k error acc: 85.5, correct acc: 82.4, f1: 83.9
math error acc: 78.2, correct acc: 75.6, f1: 76.9
olympiadbench error acc: 73.8, correct acc: 70.2, f1: 72.0
omnimath error acc: 69.5, correct acc: 66.8, f1: 68.1
ProcessBench. Average F1: 75.2
```

### Saved Results

The script creates an output directory `outputs/{model_name}` [PRM/eval/process_bench.py:91-92](), where `model_name` is extracted from the model path. However, the current implementation does not save detailed results to files.

### Dataset Validation

The script performs sanity checks [PRM/eval/process_bench.py:152-155]() to verify that the number of processed examples matches the expected counts for each dataset, printing warnings if mismatches occur.

**Sources:** [PRM/eval/process_bench.py:91-92](), [PRM/eval/process_bench.py:148-165]()

## Implementation Notes

### Tensor Operations

The script uses PyTorch operations throughout:
- `torch.cat` for concatenating token sequences [PRM/eval/process_bench.py:27]()
- `torch.stack` for batching [PRM/eval/process_bench.py:42]()
- `.softmax()` for probability computation [PRM/eval/process_bench.py:135-137]()

### Memory Management

The evaluation uses:
- Mixed precision via `accelerator.autocast()` [PRM/eval/process_bench.py:129]()
- `torch.no_grad()` context to disable gradient computation [PRM/eval/process_bench.py:129]()
- Right padding strategy to minimize memory waste [PRM/eval/process_bench.py:32-42]()

### Cleanup

After evaluation completes, the script destroys the distributed process group [PRM/eval/process_bench.py:167-169]() to properly release resources.

**Sources:** [PRM/eval/process_bench.py:27-42](), [PRM/eval/process_bench.py:129](), [PRM/eval/process_bench.py:167-169]()

---

# Page: Best-of-N (BoN) Evaluation

# Best-of-N (BoN) Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PRM/eval/README.md](PRM/eval/README.md)
- [PRM/eval/bon.py](PRM/eval/bon.py)

</details>



## Purpose and Scope

This document describes the Best-of-N (BoN) evaluation methodology used to assess Process Reward Models (PRMs) by measuring their ability to select the correct answer from multiple candidate solutions. The evaluation calculates outcome rewards for each candidate and selects the answer with the highest aggregate reward.

For evaluation using step-by-step reasoning benchmarks, see [ProcessBench Evaluation](#3.1). For PRMBench integration, see [PRMBench Integration](#3.3).

**Sources:** [PRM/eval/README.md:23-29](), [PRM/eval/bon.py:1-102]()

## Overview

Best-of-N evaluation is a methodology that tests a PRM's capability to discriminate between correct and incorrect solutions by:
1. Computing step-level process rewards for each candidate answer
2. Aggregating step rewards into an outcome reward for each candidate
3. Selecting the answer with the highest outcome reward
4. Measuring accuracy by comparing the selected answer against ground truth labels

The current implementation in `bon.py` evaluates the PURE-PRM-7B model on GSM8K and MATH500 test sets from RLHFlow, each containing multiple candidate answers per question with correctness labels.

**Sources:** [PRM/eval/bon.py:1-102](), [PRM/eval/README.md:23-29]()

## Evaluation Workflow

```mermaid
graph TD
    A["Load Datasets<br/>GSM8K, MATH500"] --> B["Initialize Model<br/>PURE-PRM-7B"]
    B --> C["For Each Question"]
    C --> D["Load Prompt & Candidates"]
    D --> E["For Each Candidate Answer"]
    E --> F["Tokenize Question + Steps"]
    F --> G["Identify Step Separator Tokens"]
    G --> H["Model Inference<br/>model(input_ids)"]
    H --> I["Extract Step Logits"]
    I --> J["Calculate Step Rewards<br/>make_step_rewards()"]
    J --> K["Aggregate to Outcome Reward<br/>weighted sum"]
    K --> L{"More Candidates?"}
    L -->|Yes| E
    L -->|No| M["Select Best Answer<br/>argmax(outcome_scores)"]
    M --> N["Compare with Label"]
    N --> O{"Correct?"}
    O -->|Yes| P["Increment Correct Count"]
    O -->|No| Q["Continue"]
    P --> R{"More Questions?"}
    Q --> R
    R -->|Yes| C
    R -->|No| S["Calculate & Report Accuracy"]

    style H fill:#e1f5ff
    style J fill:#ffe1e1
    style M fill:#e1ffe1
```

**Diagram: Best-of-N Evaluation Process Flow**

**Sources:** [PRM/eval/bon.py:52-101]()

## Datasets

The evaluation uses two test datasets from RLHFlow, both containing multiple candidate answers per question with correctness labels:

| Dataset | Source | Field Name |
|---------|--------|------------|
| GSM8K | `RLHFlow/Deepseek-GSM8K-Test` | Grade school math problems |
| MATH500 | `RLHFlow/Deepseek-MATH500-Test` | Competition-level math problems |

### Dataset Structure

Each dataset item contains:
- `prompt`: The question text
- `answers`: List of candidate answer strings
- `label`: List of correctness labels (1 for correct, 0 for incorrect)

**Sources:** [PRM/eval/bon.py:7-12](), [PRM/eval/bon.py:57-59]()

## Model Configuration

The evaluation uses the following model configuration:

```mermaid
graph LR
    A["Model Loading"] --> B["AutoTokenizer"]
    A --> C["AutoModelForTokenClassification"]
    B --> D["trust_remote_code=True"]
    C --> E["device_map='auto'"]
    C --> F["torch_dtype=bfloat16"]
    C --> D
    C --> G["eval() mode"]
    
    H["Step Separator"] --> I["tokenizer('\\n')"]
    I --> J["step_separator_token"]
```

**Diagram: Model and Tokenizer Configuration**

### Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model_name` | `jinachris/PURE-PRM-7B` | Pre-trained PRM model |
| `device` | `auto` | Automatic device placement |
| `torch_dtype` | `torch.bfloat16` | Mixed precision for efficiency |
| `trust_remote_code` | `True` | Enable custom model code |
| `step_separator` | `"\n"` | Token marking reasoning steps |

**Sources:** [PRM/eval/bon.py:30-49]()

## Code Entity Mapping

```mermaid
graph TB
    subgraph "bon.py Main Script"
        DS["ds = load_dataset()"]
        MODEL["model = AutoModelForTokenClassification"]
        TOK["tokenizer = AutoTokenizer"]
        SEP["step_separator_token"]
    end
    
    subgraph "Core Functions"
        MSR["make_step_rewards()"]
        MSR_IN["Input: logits, token_masks"]
        MSR_OUT["Output: all_scores_res"]
    end
    
    subgraph "Evaluation Loop"
        Q_LOOP["for idx in range(len(ds_item))"]
        A_LOOP["for answer in answers"]
        SCORE_IDS["score_ids = []"]
        INFERENCE["logits = model(input_ids)"]
        OUTCOME["outcome_reward = sum(step_reward)"]
        BEST["best_idx = argmax(outcome_scores)"]
        ACC["correct / total"]
    end
    
    DS --> Q_LOOP
    MODEL --> INFERENCE
    TOK --> SEP
    SEP --> A_LOOP
    A_LOOP --> SCORE_IDS
    SCORE_IDS --> INFERENCE
    INFERENCE --> MSR
    MSR_IN --> MSR
    MSR --> MSR_OUT
    MSR_OUT --> OUTCOME
    OUTCOME --> BEST
    BEST --> ACC

    style MSR fill:#e1f5ff
    style INFERENCE fill:#ffe1e1
    style BEST fill:#e1ffe1
```

**Diagram: Code Entity Relationships in bon.py**

**Sources:** [PRM/eval/bon.py:1-102]()

## Step Reward Calculation

The `make_step_rewards()` function computes rewards for individual reasoning steps using a weighted approach:

### Algorithm

1. **Extract step logits**: Filter logits at step separator token positions using `token_mask`
2. **Calculate probabilities**: Apply softmax to get class probabilities `[negative, positive]`
3. **Compute process rewards**: Calculate `probs[:, 1] - probs[:, 0]` for each step
4. **Apply weighting**: Use temperature-scaled softmax to weight steps by inverse reward
5. **Weight steps**: Multiply rewards by weights to emphasize critical steps

### Implementation Details

```mermaid
graph TD
    A["logits[token_mask]<br/>(num_steps, 2)"] --> B["softmax(dim=-1)"]
    B --> C["probs[:, 1] - probs[:, 0]"]
    C --> D["process_reward<br/>(num_steps,)"]
    D --> E["weight = softmax(-reward / 0.1)"]
    E --> F["weighted_reward = weight * reward"]
    F --> G["return as list"]
    
    style C fill:#e1f5ff
    style E fill:#ffe1e1
```

**Diagram: Step Reward Calculation Pipeline**

The weighting mechanism (`softmax(-process_reward / 0.1)`) assigns higher weights to steps with lower (more negative) rewards, allowing the model to focus on potentially incorrect reasoning steps. The temperature parameter `0.1` controls the sharpness of this weighting.

**Sources:** [PRM/eval/bon.py:14-27]()

## Outcome Reward Aggregation

For each candidate answer, the evaluation:

1. **Tokenizes the question**: Converts prompt to `question_ids`
2. **Processes steps sequentially**: For each reasoning step:
   - Tokenizes the step text
   - Concatenates: `question_ids + step_ids + step_separator_token`
   - Records separator token position in `score_ids`
3. **Creates token mask**: Boolean mask indicating separator token positions
4. **Validates alignment**: Ensures masked tokens match separator tokens
5. **Computes outcome reward**: Sums all weighted step rewards

### Token Mask Construction

```mermaid
graph LR
    A["input_ids"] --> B["token_masks = zeros_like()"]
    C["score_ids = [positions]"] --> D["token_masks[score_ids] = True"]
    D --> E["Validation<br/>input_ids[mask] == separator"]
    E --> F["Pass to make_step_rewards()"]
```

**Diagram: Token Mask Construction for Step Identification**

**Sources:** [PRM/eval/bon.py:62-92]()

## Answer Selection and Scoring

The evaluation selects the best answer using a greedy approach:

### Selection Process

| Step | Operation | Implementation |
|------|-----------|----------------|
| 1 | Collect outcome scores | `outcome_scores.append(outcome_reward.item())` |
| 2 | Find best candidate | `best_idx = np.argmax(outcome_scores)` |
| 3 | Check correctness | `if labels[best_idx] == 1` |
| 4 | Update counters | Increment `correct` or continue |
| 5 | Calculate accuracy | `correct / total` |

### Accuracy Calculation

The evaluation reports accuracy per dataset:
- **GSM8K Accuracy**: Proportion of questions where the highest-scoring answer is correct
- **MATH500 Accuracy**: Same metric on the MATH500 test set

**Sources:** [PRM/eval/bon.py:97-101]()

## Usage

### Basic Execution

To run Best-of-N evaluation on both datasets:

```bash
python bon.py
```

This executes the full evaluation pipeline:
1. Loads GSM8K and MATH500 datasets
2. Initializes PURE-PRM-7B model
3. Processes all questions sequentially
4. Reports accuracy for each dataset

### Progress Tracking

The script provides nested progress bars:
- Outer loop: Questions in the current dataset (via `tqdm`)
- Inner loop: Candidate answers for the current question (via `tqdm`)

**Sources:** [PRM/eval/README.md:23-29](), [PRM/eval/bon.py:56-67]()

## Current Limitations and Future Improvements

### Known Limitations

| Limitation | Impact | Reference |
|------------|--------|-----------|
| Single-GPU execution | Slow evaluation speed | [PRM/eval/README.md:28]() |
| Sequential processing | No batch inference | [PRM/eval/bon.py:94]() |
| No parallelization | Cannot leverage multiple workers | Implementation constraint |
| Fixed batch size (1) | Inefficient GPU utilization | [PRM/eval/bon.py:67-95]() |

### Future Improvements

The README explicitly notes that the script "currently lacks multi-GPU/batch inference and may run slowly" and welcomes contributions to "accelerate it following the approach in `process_bench.py`."

Potential enhancements based on ProcessBench implementation (see [ProcessBench Evaluation](#3.1)):
- Multi-GPU support using `torchrun`
- Batch inference for multiple answers
- Distributed processing with multiple workers
- Configurable batch sizes and parallelism

**Sources:** [PRM/eval/README.md:28-29](), [PRM/eval/bon.py:94]()

## Configuration Summary

### Key Variables

```mermaid
graph TB
    subgraph "Global Configuration"
        MODEL["model_name = 'jinachris/PURE-PRM-7B'"]
        DEVICE["device = 'auto'"]
        DTYPE["torch_dtype = bfloat16"]
        SEP["step_separator = '\\n'"]
    end
    
    subgraph "Dataset Configuration"
        DS1["GSM8K: RLHFlow/Deepseek-GSM8K-Test"]
        DS2["MATH500: RLHFlow/Deepseek-MATH500-Test"]
    end
    
    subgraph "Reward Calculation"
        TEMP["temperature = 0.1"]
        WEIGHT["weighting = softmax(-reward / temp)"]
    end
    
    MODEL --> SEP
    DS1 --> MODEL
    DS2 --> MODEL
    TEMP --> WEIGHT
```

**Diagram: Configuration Variables in bon.py**

All configuration is currently hardcoded in the script and requires code modification to change.

**Sources:** [PRM/eval/bon.py:30-49]()

---

# Page: PRMBench Integration

# PRMBench Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PRM/eval/README.md](PRM/eval/README.md)
- [PRM/eval/process_bench.py](PRM/eval/process_bench.py)

</details>



## Purpose and Scope

This document describes the integration of PURE with PRMBench, an external benchmark for evaluating Process Reward Models. PRMBench provides an alternative evaluation methodology to ProcessBench and Best-of-N approaches.

For ProcessBench evaluation with multi-GPU and batch inference capabilities, see [ProcessBench Evaluation](#3.1). For outcome-based evaluation using Best-of-N methodology, see [Best-of-N Evaluation](#3.2).

**Sources:** [PRM/eval/README.md:15-21]()

---

## Integration Architecture

PRMBench evaluation in PURE is implemented through integration with the official PRMBench repository maintained at `github.com/ssmisya/PRMBench`. The integration uses the `mr_eval/` directory structure within the PURE repository to execute evaluation scripts.

### System Integration Diagram

```mermaid
graph TB
    subgraph PURE["PURE Repository"]
        MODEL["PURE-PRM-7B<br/>jinachris/PURE-PRM-7B"]
        MR_EVAL["mr_eval/<br/>Integration Directory"]
        SCRIPTS["mr_eval/scripts/examples/<br/>direct_run.sh"]
    end
    
    subgraph EXTERNAL["External Repository"]
        PRMBENCH_REPO["PRMBench Repository<br/>github.com/ssmisya/PRMBench"]
        PRMBENCH_IMPL["PRMBench Implementation<br/>Commit: 3e9a9d10"]
        PRMBENCH_DATA["PRMBench Dataset"]
    end
    
    MODEL --> MR_EVAL
    MR_EVAL --> SCRIPTS
    SCRIPTS --> PRMBENCH_IMPL
    PRMBENCH_IMPL --> PRMBENCH_DATA
    PRMBENCH_DATA --> PRMBENCH_IMPL
    PRMBENCH_IMPL --> RESULTS["Evaluation Results"]
```

**Sources:** [PRM/eval/README.md:15-21]()

---

## Execution Method

PRMBench evaluation is executed through a shell script located in the `mr_eval/scripts/examples/` directory. The evaluation script interfaces with the official PRMBench implementation.

### Basic Execution Command

```bash
bash mr_eval/scripts/examples/direct_run.sh
```

**Sources:** [PRM/eval/README.md:19-21]()

### Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant DirectRun as "direct_run.sh"
    participant PRMBench as "PRMBench<br/>Implementation"
    participant Model as "PURE-PRM-7B"
    participant Dataset as "PRMBench<br/>Dataset"
    
    User->>DirectRun: bash direct_run.sh
    DirectRun->>Model: Load model
    DirectRun->>Dataset: Load benchmark data
    DirectRun->>PRMBench: Initialize evaluator
    PRMBench->>Model: Request predictions
    Model-->>PRMBench: Return step scores
    PRMBench->>Dataset: Compare against labels
    PRMBench-->>DirectRun: Compute metrics
    DirectRun-->>User: Output results
```

**Sources:** [PRM/eval/README.md:15-21]()

---

## Implementation Reference

The PURE implementation of PRMBench evaluation is maintained as a contribution to the official PRMBench repository. The specific implementation can be found at:

**Repository:** `github.com/ssmisya/PRMBench`  
**Commit:** `3e9a9d10b88c1599e24bec5869bfa5caba2bcf40`

This approach ensures that the evaluation methodology remains consistent with the official PRMBench standards while allowing PURE models to be evaluated using the benchmark.

**Sources:** [PRM/eval/README.md:17]()

---

## Directory Structure

The PRMBench integration uses the following directory structure within the PURE repository:

| Directory/File | Purpose |
|----------------|---------|
| `mr_eval/` | Root directory for PRMBench integration |
| `mr_eval/scripts/` | Evaluation scripts |
| `mr_eval/scripts/examples/` | Example execution scripts |
| `mr_eval/scripts/examples/direct_run.sh` | Main execution script for PRMBench evaluation |

**Sources:** [PRM/eval/README.md:19-21]()

---

## Comparison with Other Evaluation Methods

PURE supports three distinct evaluation methodologies, each with different characteristics:

### Evaluation Methods Comparison

| Feature | ProcessBench | PRMBench | Best-of-N |
|---------|-------------|----------|-----------|
| **Multi-GPU Support** | ✓ Yes | Unknown | ✗ No |
| **Batch Inference** | ✓ Yes | Unknown | ✗ No |
| **Implementation Location** | In-repo (`process_bench.py`) | External integration (`mr_eval/`) | In-repo (`bon.py`) |
| **Execution Command** | `torchrun --nproc_per_node=4 process_bench.py` | `bash mr_eval/scripts/examples/direct_run.sh` | `python bon.py` |
| **Benchmarks** | GSM8K, MATH, OlympiadBench, OmniMath | PRMBench dataset | GSM8K, MATH500 |
| **Metrics** | Accuracy, F1 score | Accuracy (inferred) | Outcome rewards, Accuracy |

**Sources:** [PRM/eval/README.md:1-31]()

### Architecture Comparison Diagram

```mermaid
graph LR
    subgraph ProcessBench["ProcessBench (Section 3.1)"]
        PB_IMPL["process_bench.py<br/>Multi-GPU + Batch"]
        PB_DATA["ProcessBench Dataset<br/>4 benchmarks"]
    end
    
    subgraph PRMBench["PRMBench (Section 3.3)"]
        MR_IMPL["mr_eval/<br/>External Integration"]
        MR_DATA["PRMBench Dataset"]
    end
    
    subgraph BoN["Best-of-N (Section 3.2)"]
        BON_IMPL["bon.py<br/>Single-GPU"]
        BON_DATA["GSM8K, MATH500"]
    end
    
    MODEL["PURE-PRM-7B"]
    
    MODEL --> PB_IMPL
    MODEL --> MR_IMPL
    MODEL --> BON_IMPL
    
    PB_IMPL --> PB_DATA
    MR_IMPL --> MR_DATA
    BON_IMPL --> BON_DATA
```

**Sources:** [PRM/eval/README.md:1-31]()

---

## Key Characteristics

### External Integration Approach

Unlike ProcessBench and Best-of-N, which are implemented directly in the PURE repository, PRMBench integration relies on the official PRMBench repository implementation. This approach:

1. **Maintains Consistency:** Ensures evaluation results are directly comparable with other models evaluated using PRMBench
2. **Reduces Duplication:** Leverages the official implementation rather than reimplementing evaluation logic
3. **Simplifies Maintenance:** Updates to PRMBench methodology are automatically inherited from the upstream repository

### Execution Simplicity

The execution interface is simplified to a single shell script (`direct_run.sh`), abstracting away the complexity of the PRMBench evaluation pipeline. This design choice prioritizes ease of use over fine-grained control.

**Sources:** [PRM/eval/README.md:15-21]()

---

## Usage Guidelines

### Prerequisites

Before running PRMBench evaluation, ensure:

1. The `mr_eval/` directory is properly configured with PRMBench integration scripts
2. The PURE-PRM-7B model or a custom-trained model is available
3. Required dependencies for PRMBench are installed (refer to the official PRMBench repository)

### Running Evaluation

Execute PRMBench evaluation using:

```bash
bash mr_eval/scripts/examples/direct_run.sh
```

The script will:
1. Load the specified PRM model
2. Load the PRMBench dataset
3. Generate predictions for each example
4. Compute evaluation metrics
5. Output results to stdout or a designated output file

**Sources:** [PRM/eval/README.md:19-21]()

---

## Integration Points

### Model Loading

The PRMBench integration expects models in the same format as used throughout PURE:
- Hugging Face compatible model checkpoints
- Token classification head for step-level scoring
- Compatible with `transformers.AutoModelForTokenClassification`

### Output Format

While specific output format details are maintained in the official PRMBench repository, the evaluation produces metrics comparable to those from ProcessBench:
- Step-level accuracy metrics
- Overall benchmark performance scores

**Sources:** [PRM/eval/README.md:15-21](), [PRM/eval/process_bench.py:96-98]()

---

# Page: CI/CD & Testing Infrastructure

# CI/CD & Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dataset.yml](.github/workflows/dataset.yml)
- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)
- [.github/workflows/sanity.yml](.github/workflows/sanity.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)

</details>



## Purpose and Scope

This document describes the comprehensive CI/CD and testing infrastructure that validates the PURE repository. The system implements a progressive testing strategy through 15 GitHub Actions workflows, ranging from pre-commit formatting checks to full end-to-end training validation on GPU hardware. This page provides an overview of the testing architecture and workflow orchestration.

For detailed documentation of specific test categories, see:
- End-to-end training tests: [#4.2](#4.2)
- Component and unit tests: [#4.3](#4.3)
- Quality assurance and security: [#4.4](#4.4)

For infrastructure details including hardware and container environments, see [Infrastructure & Environment](#5).

---

## Testing Strategy Overview

The CI/CD infrastructure implements a hierarchical testing strategy with increasing scope and computational requirements:

```mermaid
graph TB
    subgraph "Stage 1: Pre-Commit Validation"
        A["yapf_format.yml<br/>Code formatting"]
        B["sanity.yml<br/>Sanity & utility tests"]
        C["secrets_scan.yml<br/>Secret detection"]
    end
    
    subgraph "Stage 2: Component Tests"
        D["dataset.yml<br/>Dataset preparation<br/>Ray distributed tests"]
        E["model.yml<br/>Model compatibility<br/>flash_attn versions"]
        F["vllm.yml<br/>vLLM inference tests"]
        G["sandbox.yml<br/>Experimental features"]
    end
    
    subgraph "Stage 3: E2E Training Validation"
        H["e2e_gsm8k.yml<br/>9 configuration tests<br/>8x L20 GPUs"]
        I["e2e_sft.yml<br/>SFT workflows<br/>8x L20 GPUs"]
        J["e2e_lora.yml<br/>LoRA/PEFT training"]
        K["e2e_digit_completion.yml<br/>Digit completion tasks"]
        L["e2e_gsm8k_megatron.yml<br/>Megatron-LM integration"]
    end
    
    subgraph "Stage 4: Security Monitoring"
        M["scorecard.yml<br/>OpenSSF supply chain<br/>Weekly + push triggers"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    G --> I
    G --> J
    G --> K
    G --> L
    
    M -.monitors.-> A
```

**Sources:** [.github/workflows/dataset.yml](), [.github/workflows/e2e_gsm8k.yml](), [.github/workflows/sanity.yml](), [.github/workflows/scorecard.yml]()

---

## Workflow Execution Model

All workflows follow a consistent execution model with trigger patterns, permission declarations, and job definitions:

| **Workflow Aspect** | **Configuration Pattern** | **Purpose** |
|---------------------|---------------------------|-------------|
| **Triggers** | `push` + `pull_request` on `main` and `v0.2.x` branches | Validate changes before and after merge |
| **Path Filters** | `**/*.py`, specific workflow files, config files | Avoid unnecessary runs |
| **Permissions** | `contents: read` (default), extended for security workflows | Principle of least privilege |
| **Runner Selection** | `ubuntu-latest`, `[self-hosted, gpu]`, `[self-hosted, l20-1]` | Match compute requirements to test scope |
| **Container Usage** | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` | Consistent ML stack for GPU tests |

**Sources:** [.github/workflows/dataset.yml:3-19](), [.github/workflows/e2e_gsm8k.yml:3-37](), [.github/workflows/sanity.yml:3-24]()

---

## Workflow Architecture

### Pre-Commit and Sanity Checks

The `sanity.yml` workflow provides the first line of defense:

```mermaid
graph LR
    A["sanity.yml"] --> B["Install repository<br/>pip install -e .[test]"]
    B --> C["pytest tests/sanity<br/>Sanity tests"]
    B --> D["pytest tests/utility<br/>Utility tests"]
    B --> E["check_license.py<br/>License validation"]
    B --> F["requirements.py<br/>Dependency checks"]
    
    C --> G["✓ Sanity passed"]
    D --> G
    E --> G
    F --> G
```

**Key components:**
- Runs on `ubuntu-latest` with Python 3.10 matrix
- Validates repository structure and license headers via [tests/sanity/check_license.py]()
- Checks dependency consistency via [tests/distro/requirements.py]()
- Executes quickly (~2-3 minutes) to provide fast feedback

**Sources:** [.github/workflows/sanity.yml:25-53]()

---

### Dataset and Ray Testing

The `dataset.yml` workflow validates data preparation and distributed computing:

```mermaid
graph TB
    A["dataset.yml"] --> B["Checkout & Install<br/>pip install -e .[test]"]
    B --> C["Clone verl-data<br/>~/verl-data repository"]
    C --> D["pytest tests/verl<br/>Dataset tests"]
    D --> E["pytest tests/ray/test_rvdz.py<br/>Ray + cupy validation"]
    
    E --> F["✓ Dataset tests passed<br/>Ray distributed tests passed"]
```

**Key components:**
- Runs on `[self-hosted, gpu]` runners with GPU access
- Clones external dataset repository: `eric-haibin-lin/verl-data` to `~/verl-data`
- Validates dataset preprocessing in [tests/verl]()
- Tests Ray distributed computing with cupy integration via [tests/ray/test_rvdz.py]()

**Sources:** [.github/workflows/dataset.yml:25-43]()

---

### GSM8K End-to-End Test Suite

The `e2e_gsm8k.yml` workflow is the most comprehensive test, validating 9 different training configurations:

```mermaid
graph TB
    subgraph "Setup Phase"
        A["e2e_gsm8k.yml<br/>Trigger on main/v0.2.x"]
        B["Runner: [self-hosted, l20-1]<br/>8x L20 GPUs"]
        C["Container: verlai/verl<br/>PyTorch 2.4.0, CUDA 12.4"]
        D["Install & Prepare<br/>python3 examples/data_preprocess/gsm8k.py"]
    end
    
    subgraph "Function-Based RM Tests"
        E["run_qwen_gsm8k_function_rm.sh<br/>PPO + rmpad + save ckpt"]
        F["run_qwen_gsm8k_function_rm_no_rmpad.sh<br/>PPO without rmpad + load ckpt"]
        G["run_qwen_gsm8k_function_rm_grpo.sh<br/>GRPO + rmpad"]
        H["run_qwen_gsm8k_function_rm_remax.sh<br/>ReMax + rmpad"]
    end
    
    subgraph "Model-Based RM Tests"
        I["run_qwen_gsm8k_model_rm.sh<br/>Model RM + rmpad"]
        J["run_qwen_gsm8k_model_rm_no_rmpad.sh<br/>Model RM without rmpad"]
        K["run_qwen_gsm8k_model_rm_ulysses.sh<br/>Model RM + Ulysses sp=2"]
        L["run_qwen_gsm8k_model_rm_seq_balance.sh<br/>Model RM + dynamic batch size"]
        M["run_qwen_gsm8k_model_rm_liger_kernel.sh<br/>Model RM + Liger Kernel"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
```

**Configuration matrix tested:**

| **Test** | **RM Type** | **RL Algorithm** | **rmpad** | **Special Feature** |
|----------|-------------|------------------|-----------|---------------------|
| 1 | Function-based | PPO | ✓ | Checkpoint save |
| 2 | Function-based | PPO | ✗ | Checkpoint load |
| 3 | Function-based | GRPO | ✓ | - |
| 4 | Function-based | ReMax | ✓ | - |
| 5 | Model-based | PPO | ✓ | - |
| 6 | Model-based | PPO | ✗ | - |
| 7 | Model-based | PPO | ✓ | Ulysses sp=2 |
| 8 | Model-based | PPO | ✓ | Dynamic batch size |
| 9 | Model-based | PPO | ✓ | Liger Kernel |

**Key features:**
- Each test runs with `ray stop --force` to ensure clean Ray state
- Tests execute sequentially to validate interdependencies (e.g., checkpoint save/load)
- Checkpoint cleanup via `rm -rf ~/ckpt/*` after validation
- Environment variables enable HF transfer: `HF_HUB_ENABLE_HF_TRANSFER=1`
- Corporate proxy support via `HTTP_PROXY` and `HTTPS_PROXY` secrets

**Sources:** [.github/workflows/e2e_gsm8k.yml:28-87]()

---

## Test Execution Flow

### Typical E2E Test Steps

All E2E workflows follow a similar execution pattern:

```mermaid
graph LR
    A["Checkout<br/>actions/checkout@v4.2.2"] --> B["Container Setup<br/>verlai/verl image<br/>--gpus all --shm-size=10g"]
    B --> C["Install Dependencies<br/>pip3 install -e .[test,gpu]<br/>pip3 install hf_transfer"]
    C --> D["Data Preparation<br/>python3 examples/data_preprocess/*.py"]
    D --> E["Ray Cleanup<br/>ray stop --force"]
    E --> F["Execute Training<br/>bash tests/e2e/*.sh"]
    F --> G["Checkpoint Management<br/>rm -rf ~/ckpt/*"]
    G --> H["Repeat for Next Config"]
```

**Container options:**
- `--gpus all`: Full GPU access for training
- `--shm-size=10g`: Shared memory for multi-process training (10GB allocation)

**Sources:** [.github/workflows/e2e_gsm8k.yml:35-58]()

---

## Security and Supply Chain Monitoring

The `scorecard.yml` workflow provides continuous security monitoring:

```mermaid
graph TB
    A["scorecard.yml<br/>OpenSSF Scorecard Action"] --> B["Trigger Conditions"]
    
    B --> C["Weekly Schedule<br/>cron: '27 7 * * 1'"]
    B --> D["Push to main"]
    B --> E["Branch Protection Rule Changes"]
    
    C --> F["Run Analysis<br/>ossf/scorecard-action@v2.3.1"]
    D --> F
    E --> F
    
    F --> G["Generate SARIF<br/>results.sarif"]
    G --> H["Upload to Code Scanning<br/>github/codeql-action/upload-sarif"]
    G --> I["Publish Results<br/>OpenSSF REST API<br/>Repository badge"]
```

**Key security features:**
- **Permissions:** Minimal by default (`read-all`), elevated only for security events (`security-events: write`)
- **Checks performed:** Branch protection, maintained status, dependency vulnerabilities
- **Results publication:** Uploaded to GitHub Security tab and OpenSSF public API
- **Badge support:** Enables Scorecard badge for repository

**Sources:** [.github/workflows/scorecard.yml:1-65]()

---

## Workflow Trigger Patterns

All workflows use consistent trigger patterns to optimize CI/CD resource usage:

```yaml
on:
  push:
    branches: [main, v0.2.x]
    paths: ["**/*.py", ".github/workflows/*.yml", "verl/trainer/config/*.yaml", "tests/e2e/*.sh"]
  pull_request:
    branches: [main, v0.2.x]
    paths: ["**/*.py", ".github/workflows/*.yml"]
```

**Path filter strategy:**
- Python source changes: `**/*.py`
- Workflow definitions: `.github/workflows/*.yml`
- Training configurations: `verl/trainer/config/*.yaml`
- Test scripts: `tests/e2e/*.sh`

This ensures workflows only run when relevant files change, reducing unnecessary compute usage.

**Sources:** [.github/workflows/e2e_gsm8k.yml:3-21](), [.github/workflows/dataset.yml:3-19]()

---

## Test Infrastructure Summary

The CI/CD system provides comprehensive validation through:

| **Test Category** | **Workflows** | **Runtime** | **Hardware** |
|-------------------|---------------|-------------|--------------|
| Pre-Commit | 3 (format, sanity, secrets) | 2-5 min | ubuntu-latest |
| Component Tests | 4 (dataset, model, vllm, sandbox) | 5-15 min | self-hosted GPU |
| E2E Training | 5 (gsm8k, sft, lora, digit, megatron) | 30-120 min | 8x L20 GPUs |
| Security | 1 (scorecard) | 3-5 min | ubuntu-latest |

**Total coverage:**
- 15 workflow files
- 9 GSM8K configurations (in single workflow)
- 3 RL algorithms validated (PPO, GRPO, ReMax)
- 2 reward model types (function-based, model-based)
- Multiple optimization strategies (rmpad, Ulysses, dynamic batching, Liger Kernel)

**Sources:** [.github/workflows/dataset.yml](), [.github/workflows/e2e_gsm8k.yml](), [.github/workflows/sanity.yml](), [.github/workflows/scorecard.yml]()

---

# Page: Testing Strategy & Architecture

# Testing Strategy & Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sanity.yml](.github/workflows/sanity.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/secrets_scan.yml](.github/workflows/secrets_scan.yml)
- [.github/workflows/yapf_format.yml](.github/workflows/yapf_format.yml)

</details>



## Purpose and Scope

This document describes the high-level testing strategy and architecture for the PURE repository. It provides an overview of the testing hierarchy, from pre-commit checks through unit tests to comprehensive end-to-end validation. The testing infrastructure consists of 15 GitHub Actions workflows organized into distinct layers that validate different aspects of the system.

For detailed information about specific test types:
- End-to-end training tests: see [4.2](#4.2)
- Component and unit tests: see [4.3](#4.3)
- Quality assurance and security: see [4.4](#4.4)
- Infrastructure setup: see [5](#5)

## Testing Philosophy

The PURE repository implements a **progressive testing strategy** where tests increase in scope and complexity at each level. This approach provides:

1. **Fast feedback loops** - Pre-commit checks run in seconds on basic infrastructure
2. **Component isolation** - Unit tests validate individual modules independently
3. **Integration validation** - Component tests verify framework integrations
4. **End-to-end confidence** - E2E tests validate complete training pipelines with real GPU workloads

Each test layer acts as a gate, preventing broken code from advancing to more expensive validation stages.

## Testing Hierarchy

The testing infrastructure is organized into four distinct layers, each with specific responsibilities and resource requirements.

### Testing Pyramid

```mermaid
graph TB
    subgraph "Layer 1: Pre-Commit Checks"
        YAPF["yapf_format.yml<br/>Code formatting validation<br/>~30 seconds, ubuntu-latest"]
        SANITY["sanity.yml<br/>Basic functionality tests<br/>~2 minutes, ubuntu-latest"]
        SECRETS["secrets_scan.yml<br/>Secret detection<br/>~1 minute, ubuntu-latest"]
    end
    
    subgraph "Layer 2: Unit & Integration Tests"
        DATASET["dataset.yml<br/>Dataset preparation tests<br/>~5 minutes, ubuntu-latest"]
        RAY_TEST["ray_test.yml<br/>Ray distributed tests<br/>~10 minutes, ubuntu-latest"]
        MODEL_TEST["model.yml<br/>Model compatibility tests<br/>~15 minutes, ubuntu-latest"]
        VLLM_TEST["vllm.yml<br/>vLLM inference tests<br/>~10 minutes, ubuntu-latest"]
        SANDBOX["sandbox.yml<br/>Experimental features<br/>~5 minutes, ubuntu-latest"]
    end
    
    subgraph "Layer 3: End-to-End Training Tests"
        SFT_E2E["e2e_sft.yml<br/>SFT pipeline validation<br/>~30 minutes, 8x L20 GPUs"]
        LORA_E2E["e2e_lora.yml<br/>LoRA/PEFT validation<br/>~25 minutes, 8x L20 GPUs"]
        GSM8K_E2E["e2e_gsm8k.yml<br/>9 training configurations<br/>~2 hours, 8x L20 GPUs"]
        MEGATRON_E2E["e2e_gsm8k_megatron.yml<br/>Megatron-LM validation<br/>~1 hour, 8x L20 GPUs"]
        DIGIT_E2E["e2e_digit_completion.yml<br/>Digit completion + fire<br/>~40 minutes, 8x L20 GPUs"]
    end
    
    subgraph "Layer 4: Security Monitoring"
        SCORECARD["scorecard.yml<br/>Supply chain security<br/>Weekly schedule<br/>OpenSSF Scorecard"]
    end
    
    YAPF --> DATASET
    SANITY --> DATASET
    SECRETS --> DATASET
    
    DATASET --> SFT_E2E
    RAY_TEST --> SFT_E2E
    MODEL_TEST --> SFT_E2E
    VLLM_TEST --> SFT_E2E
    SANDBOX --> SFT_E2E
    
    SFT_E2E --> SCORECARD
    LORA_E2E --> SCORECARD
    GSM8K_E2E --> SCORECARD
    MEGATRON_E2E --> SCORECARD
    DIGIT_E2E --> SCORECARD
```

**Sources:** [.github/workflows/yapf_format.yml:1-52](), [.github/workflows/sanity.yml:1-53](), [.github/workflows/secrets_scan.yml:1-18](), [.github/workflows/scorecard.yml:1-65]()

### Resource Allocation by Test Layer

| Layer | Workflow Count | Runtime | Infrastructure | Purpose |
|-------|---------------|---------|----------------|---------|
| Pre-Commit | 3 | < 5 min | ubuntu-latest | Code quality gates |
| Unit/Integration | 5 | 5-15 min | ubuntu-latest | Component validation |
| E2E Training | 5 | 25 min - 2 hrs | 8x L20 GPUs | Pipeline validation |
| Security | 1 | Weekly | ubuntu-latest | Supply chain monitoring |

## Pre-Commit Checks (Layer 1)

Pre-commit checks provide immediate feedback on code quality issues. These tests run on every push and pull request targeting `main` or `v0.2.x` branches.

### Workflow Configuration

```mermaid
graph LR
    subgraph "Trigger Conditions"
        PUSH["Push to main/v0.2.x<br/>*.py files modified"]
        PR["Pull Request<br/>*.py files modified"]
    end
    
    subgraph "Pre-Commit Workflows"
        YAPF["yapf_format.yml<br/>Python 3.12<br/>YAPF formatter"]
        SANITY["sanity.yml<br/>Python 3.10<br/>pytest -s -x"]
        SECRETS["secrets_scan.yml<br/>TruffleHog scanner"]
    end
    
    subgraph "Validation Steps"
        YAPF_CHECK["yapf -r -vv -d<br/>--style=./.style.yapf<br/>verl tests examples"]
        SANITY_TEST["pytest tests/sanity<br/>pytest tests/utility<br/>check_license.py<br/>requirements.py"]
        SECRET_SCAN["trufflehog<br/>--results=verified,unknown"]
    end
    
    PUSH --> YAPF
    PUSH --> SANITY
    PUSH --> SECRETS
    PR --> YAPF
    PR --> SANITY
    PR --> SECRETS
    
    YAPF --> YAPF_CHECK
    SANITY --> SANITY_TEST
    SECRETS --> SECRET_SCAN
```

**Sources:** [.github/workflows/yapf_format.yml:1-52](), [.github/workflows/sanity.yml:1-53](), [.github/workflows/secrets_scan.yml:1-18]()

### YAPF Code Formatting

The `yapf_format.yml` workflow enforces consistent Python code style across the repository.

**Configuration:**
- Python version: 3.12
- Style file: `./.style.yapf`
- Target directories: `verl`, `tests`, `examples`
- Command: `yapf -r -vv -d --style=./.style.yapf verl tests examples` [.github/workflows/yapf_format.yml:51]()

**Execution:**
1. Checkout code with pinned action version `actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683` [.github/workflows/yapf_format.yml:32]()
2. Setup Python 3.12 [.github/workflows/yapf_format.yml:40-43]()
3. Install YAPF and toml dependencies [.github/workflows/yapf_format.yml:44-48]()
4. Run diff mode validation [.github/workflows/yapf_format.yml:49-51]()

**Sources:** [.github/workflows/yapf_format.yml:1-52]()

### Sanity Tests

The `sanity.yml` workflow validates basic functionality and repository integrity.

**Test Categories:**
- **Sanity tests**: Core functionality validation via `pytest -s -x tests/sanity` [.github/workflows/sanity.yml:40-42]()
- **Utility tests**: Helper function validation via `pytest -s -x tests/utility` [.github/workflows/sanity.yml:43-45]()
- **License compliance**: Header validation via `check_license.py --directory .` [.github/workflows/sanity.yml:46-48]()
- **Dependency validation**: Requirements checking via `tests/distro/requirements.py` [.github/workflows/sanity.yml:49-52]()

**Configuration:**
- Python version: 3.10
- Installation: `pip install -e .[test]` [.github/workflows/sanity.yml:37-39]()
- Permissions: `contents: read` [.github/workflows/sanity.yml:22-23]()

**Sources:** [.github/workflows/sanity.yml:1-53]()

### Secret Scanning

The `secrets_scan.yml` workflow detects accidentally committed secrets using TruffleHog.

**Configuration:**
- Scanner: `trufflesecurity/trufflehog@7dc056a193116ba8d82154bf0549381c8fb8545c` [.github/workflows/secrets_scan.yml:16]()
- Scan depth: Full history via `fetch-depth: 0` [.github/workflows/secrets_scan.yml:14]()
- Detection modes: `verified,unknown` results [.github/workflows/secrets_scan.yml:18]()

**Sources:** [.github/workflows/secrets_scan.yml:1-18]()

## Unit & Integration Tests (Layer 2)

Layer 2 tests validate individual components and framework integrations. These tests run on standard GitHub-hosted runners and focus on isolated functionality without requiring expensive GPU resources.

### Component Test Organization

```mermaid
graph TB
    subgraph "Data Layer Tests"
        DATASET_WF["dataset.yml<br/>Dataset preparation<br/>Data loading<br/>Preprocessing validation"]
    end
    
    subgraph "Distributed Computing Tests"
        RAY_WF["ray_test.yml<br/>Ray cluster setup<br/>Distributed execution<br/>Actor management"]
    end
    
    subgraph "Model Layer Tests"
        MODEL_WF["model.yml<br/>Transformers compatibility<br/>Flash Attention versions<br/>Ulysses sequence parallel"]
    end
    
    subgraph "Inference Engine Tests"
        VLLM_WF["vllm.yml<br/>HF model loading<br/>SPMD functionality<br/>Batch inference"]
    end
    
    subgraph "Experimental Tests"
        SANDBOX_WF["sandbox.yml<br/>Feature experiments<br/>Prototype validation"]
    end
    
    DATASET_WF --> RAY_WF
    RAY_WF --> MODEL_WF
    MODEL_WF --> VLLM_WF
    VLLM_WF --> SANDBOX_WF
```

**Note:** Detailed documentation for each test category is available in [Component & Unit Tests](#4.3).

**Sources:** Based on repository structure and high-level architecture diagrams.

## End-to-End Training Tests (Layer 3)

E2E tests validate complete training pipelines on self-hosted runners with 8x L20 GPUs. These tests ensure that all components work together correctly in production-like configurations.

### E2E Test Matrix

```mermaid
graph TB
    subgraph "Training Methodologies"
        SFT_WF["e2e_sft.yml<br/>Supervised fine-tuning<br/>Sequence parallelism<br/>Loss matching"]
        LORA_WF["e2e_lora.yml<br/>LoRA/PEFT training<br/>Parameter efficiency"]
    end
    
    subgraph "RL Training Configurations"
        GSM8K_WF["e2e_gsm8k.yml<br/>9 configurations<br/>Function-based RM<br/>Model-based RM<br/>PPO/GRPO/ReMax"]
        MEGATRON_WF["e2e_gsm8k_megatron.yml<br/>Deepseek models<br/>Qwen models<br/>Megatron-LM"]
    end
    
    subgraph "Specialized Datasets"
        DIGIT_WF["e2e_digit_completion.yml<br/>Digit completion task<br/>Fire sampling variant"]
    end
    
    SFT_WF --> GSM8K_WF
    LORA_WF --> GSM8K_WF
    GSM8K_WF --> MEGATRON_WF
    MEGATRON_WF --> DIGIT_WF
```

### E2E Test Coverage Summary

| Workflow | Configurations | Runtime | Primary Focus |
|----------|----------------|---------|---------------|
| `e2e_sft.yml` | 1 | ~30 min | SFT training pipeline |
| `e2e_lora.yml` | 1 | ~25 min | PEFT validation |
| `e2e_gsm8k.yml` | 9 | ~2 hours | RL algorithm matrix |
| `e2e_gsm8k_megatron.yml` | 2 | ~1 hour | Large-scale models |
| `e2e_digit_completion.yml` | 2 | ~40 min | Specialized tasks |

**Total:** 15 distinct training configurations validated per test run.

**Note:** Detailed documentation for each E2E test type is available in [End-to-End Training Tests](#4.2).

**Sources:** Based on repository structure and high-level architecture diagrams.

## Security Monitoring (Layer 4)

The security layer provides continuous monitoring of supply chain security using the OpenSSF Scorecard.

### Scorecard Workflow

The `scorecard.yml` workflow runs on a weekly schedule and on pushes to the main branch.

**Configuration:**
- Schedule: Weekly on Mondays at 7:27 AM UTC (`cron: '27 7 * * 1'`) [.github/workflows/scorecard.yml:13]()
- Scanner: `ossf/scorecard-action@0864cf19026789058feabb7e87baa5f140aac736` [.github/workflows/scorecard.yml:40]()
- Output format: SARIF for GitHub Code Scanning [.github/workflows/scorecard.yml:42-43]()

**Security Checks:**
- Branch protection validation
- Dependency security scanning
- Code review practices
- CI/CD security posture

**Permissions:**
- `security-events: write` - Upload to Code Scanning dashboard [.github/workflows/scorecard.yml:26]()
- `id-token: write` - Publish results and badges [.github/workflows/scorecard.yml:28]()

**Results:**
- Published to OpenSSF REST API [.github/workflows/scorecard.yml:57]()
- Uploaded to GitHub Code Scanning [.github/workflows/scorecard.yml:61-64]()

**Sources:** [.github/workflows/scorecard.yml:1-65]()

## Test Execution Flow

The following diagram illustrates how tests progress through the hierarchy, with each layer acting as a quality gate.

```mermaid
graph TB
    START["Code Push/PR"]
    
    subgraph "Gate 1: Code Quality"
        FORMAT_CHECK["Format Check<br/>yapf_format.yml"]
        SANITY_CHECK["Sanity Tests<br/>sanity.yml"]
        SECRET_CHECK["Secret Scan<br/>secrets_scan.yml"]
    end
    
    subgraph "Gate 2: Component Validation"
        DATA_TEST["Dataset Tests<br/>dataset.yml"]
        RAY_TEST_FLOW["Ray Tests<br/>ray_test.yml"]
        MODEL_TEST_FLOW["Model Tests<br/>model.yml"]
        VLLM_TEST_FLOW["vLLM Tests<br/>vllm.yml"]
        SANDBOX_TEST["Sandbox Tests<br/>sandbox.yml"]
    end
    
    subgraph "Gate 3: Pipeline Validation"
        E2E_TESTS["E2E Training Tests<br/>5 workflows<br/>15 configurations"]
    end
    
    subgraph "Gate 4: Security Audit"
        SECURITY_SCAN["Weekly Scorecard<br/>scorecard.yml"]
    end
    
    PASS["All Tests Pass<br/>Code Ready"]
    FAIL["Test Failure<br/>Block Merge"]
    
    START --> FORMAT_CHECK
    START --> SANITY_CHECK
    START --> SECRET_CHECK
    
    FORMAT_CHECK --> DATA_TEST
    SANITY_CHECK --> DATA_TEST
    SECRET_CHECK --> DATA_TEST
    
    DATA_TEST --> RAY_TEST_FLOW
    RAY_TEST_FLOW --> MODEL_TEST_FLOW
    MODEL_TEST_FLOW --> VLLM_TEST_FLOW
    VLLM_TEST_FLOW --> SANDBOX_TEST
    
    SANDBOX_TEST --> E2E_TESTS
    
    E2E_TESTS --> PASS
    E2E_TESTS --> FAIL
    
    PASS -.monitored by.-> SECURITY_SCAN
    
    FORMAT_CHECK --> FAIL
    SANITY_CHECK --> FAIL
    SECRET_CHECK --> FAIL
    DATA_TEST --> FAIL
    RAY_TEST_FLOW --> FAIL
    MODEL_TEST_FLOW --> FAIL
    VLLM_TEST_FLOW --> FAIL
    SANDBOX_TEST --> FAIL
```

### Execution Characteristics

**Parallel Execution:**
- Layer 1 tests run concurrently
- Layer 2 tests run concurrently (after Layer 1 passes)
- Layer 3 tests run concurrently on separate GPU pools

**Failure Handling:**
- Fast fail: `-x` flag in pytest commands stops on first failure [.github/workflows/sanity.yml:42]()
- Layer blocking: Failures in any layer prevent progression to next layer
- Independent E2E tests: Different workflows can fail independently

**Resource Management:**
- Ubuntu runners: Shared pool for Layers 1-2
- L20 GPU pools: `l20-0` and `l20-1` runners for Layer 3 (see [5.1](#5.1))
- Container isolation: Each E2E test runs in isolated Docker environment

**Sources:** [.github/workflows/sanity.yml:1-53](), [.github/workflows/yapf_format.yml:1-52](), [.github/workflows/secrets_scan.yml:1-18](), [.github/workflows/scorecard.yml:1-65]()

## Test Trigger Configuration

All workflows follow a consistent trigger pattern targeting the `main` and `v0.2.x` branches.

### Common Trigger Pattern

```yaml
on:
  push:
    branches:
      - main
      - v0.2.x
    paths:
      - "**/*.py"
  pull_request:
    branches:
      - main
      - v0.2.x
    paths:
      - "**/*.py"
```

**Key characteristics:**
- Dual branch targeting: Active development (`main`) and stable release (`v0.2.x`)
- Path filtering: Only Python file changes trigger workflows [.github/workflows/sanity.yml:10-18]()
- Workflow self-monitoring: Changes to workflow files trigger re-execution [.github/workflows/sanity.yml:12]()

**Exception:** The `secrets_scan.yml` workflow runs on all file changes, not just Python files [.github/workflows/secrets_scan.yml:1-6]().

**Sources:** [.github/workflows/sanity.yml:3-19](), [.github/workflows/yapf_format.yml:3-19](), [.github/workflows/secrets_scan.yml:1-6]()

## Permissions Model

The repository implements a least-privilege permissions model for workflow security.

### Permission Hierarchy

| Workflow | Permissions | Justification |
|----------|-------------|---------------|
| `yapf_format.yml` | `contents: read` | Read-only code access [.github/workflows/yapf_format.yml:22-23]() |
| `sanity.yml` | `contents: read` | Read-only code access [.github/workflows/sanity.yml:22-23]() |
| `secrets_scan.yml` | Default | No explicit permissions needed |
| `scorecard.yml` | `security-events: write`<br/>`id-token: write` | SARIF upload and badge publishing [.github/workflows/scorecard.yml:24-28]() |

**Security principle:** All workflows declare explicit permissions, preventing unauthorized access to repository resources and external services.

**Sources:** [.github/workflows/yapf_format.yml:22-23](), [.github/workflows/sanity.yml:22-23](), [.github/workflows/scorecard.yml:17-31]()

## Testing Best Practices

The PURE testing infrastructure follows several key principles:

1. **Version Pinning**: All GitHub Actions use full commit SHA for security [.github/workflows/sanity.yml:32](), [.github/workflows/scorecard.yml:35]()
2. **Matrix Testing**: Python versions tested via strategy matrix [.github/workflows/sanity.yml:28-30]()
3. **Fail Fast**: Tests stop immediately on first failure using `-x` flag [.github/workflows/sanity.yml:42]()
4. **Isolated Environments**: Each test layer runs in clean environments
5. **Progressive Complexity**: Resource-intensive tests only run after basic validation passes

**Sources:** [.github/workflows/sanity.yml:1-53](), [.github/workflows/yapf_format.yml:1-52](), [.github/workflows/scorecard.yml:1-65]()

---

# Page: End-to-End Training Tests

# End-to-End Training Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_digit_completion.yml](.github/workflows/e2e_digit_completion.yml)
- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)
- [.github/workflows/e2e_lora.yml](.github/workflows/e2e_lora.yml)
- [.github/workflows/e2e_sft.yml](.github/workflows/e2e_sft.yml)

</details>



## Purpose and Scope

This document provides an overview of the End-to-End (E2E) training test workflows that validate complete training pipelines across multiple configurations and datasets. These tests ensure that the PURE system can successfully execute full training runs from data preprocessing through model checkpointing.

E2E tests validate the integration of all system components including data loading, model initialization, distributed training, reward model evaluation, and checkpoint management. They run on self-hosted GPU hardware and execute actual training workflows with reduced scale and iterations.

For detailed documentation of specific test suites, see:
- GSM8K E2E tests: [4.2.1](#4.2.1)
- SFT and LoRA E2E tests: [4.2.2](#4.2.2)
- Digit completion E2E tests: [4.2.3](#4.2.3)
- Megatron E2E tests: [4.2.4](#4.2.4)

For component-level testing, see [4.3](#4.3). For testing strategy and architecture, see [4.1](#4.1).

## E2E Test Workflows

The PURE repository contains four primary E2E test workflows that validate different aspects of the training system:

| Workflow File | Purpose | GPU Configuration | Primary Features Tested |
|--------------|---------|-------------------|------------------------|
| `e2e_gsm8k.yml` | Comprehensive GSM8K training validation | 8x L20 GPUs (l20-1) | Function-based RM, Model-based RM, PPO/GRPO/ReMax, rmpad variants, Ulysses SP, dynamic batching, Liger Kernel |
| `e2e_sft.yml` | Supervised fine-tuning validation | 8x L20 GPUs (l20-1) | SFT with rmpad, sequence parallelism, loss matching, Liger Kernel |
| `e2e_lora.yml` | Parameter-efficient fine-tuning validation | 8x L20 GPUs (l20-1) | LoRA/PEFT integration |
| `e2e_digit_completion.yml` | Digit completion task validation | 8x L20 GPUs (l20-0) | Ray trainer integration |

Sources: [.github/workflows/e2e_gsm8k.yml:1-87](), [.github/workflows/e2e_sft.yml:1-66](), [.github/workflows/e2e_lora.yml:1-53](), [.github/workflows/e2e_digit_completion.yml:1-50]()

## Test Infrastructure

### Hardware and Runners

All E2E tests execute on self-hosted runners with NVIDIA L20 GPUs:

- **l20-0**: Dedicated to digit completion tests
- **l20-1**: Dedicated to GSM8K, SFT, and LoRA tests

Each runner provides 8 L20 GPUs for distributed training validation.

### Container Environment

Tests run in the `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` Docker container with:

- **GPU Access**: Full GPU passthrough via `--gpus all`
- **Shared Memory**: 10GB allocated via `--shm-size=10g`
- **Stack**: PyTorch 2.4.0, CUDA 12.4, vLLM 0.6.3, Ray 2.10, Transformer Engine 1.7

### Network Configuration

All workflows configure proxy settings and enable optimized Hugging Face transfers:

```yaml
env:
  HTTP_PROXY: ${{ secrets.PROXY_HTTP }}
  HTTPS_PROXY: ${{ secrets.PROXY_HTTPS }}
  NO_PROXY: "localhost,127.0.0.1"
  HF_HUB_ENABLE_HF_TRANSFER: 1
```

Sources: [.github/workflows/e2e_gsm8k.yml:28-37](), [.github/workflows/e2e_sft.yml:28-36]()

## E2E Workflow Architecture

```mermaid
graph TB
    subgraph "Workflow Files (.github/workflows/)"
        GSM8K["e2e_gsm8k.yml<br/>9 test configurations"]
        SFT["e2e_sft.yml<br/>4 test steps"]
        LORA["e2e_lora.yml<br/>1 test step"]
        DIGIT["e2e_digit_completion.yml<br/>1 test step"]
    end
    
    subgraph "Self-Hosted Runners"
        L20_0["l20-0<br/>8x L20 GPUs"]
        L20_1["l20-1<br/>8x L20 GPUs"]
    end
    
    subgraph "Test Scripts (tests/e2e/ and tests/sft/)"
        FUNC_RM["run_qwen_gsm8k_function_rm.sh"]
        FUNC_RM_NO_PAD["run_qwen_gsm8k_function_rm_no_rmpad.sh"]
        FUNC_RM_GRPO["run_qwen_gsm8k_function_rm_grpo.sh"]
        FUNC_RM_REMAX["run_qwen_gsm8k_function_rm_remax.sh"]
        MODEL_RM["run_qwen_gsm8k_model_rm.sh"]
        MODEL_RM_NO_PAD["run_qwen_gsm8k_model_rm_no_rmpad.sh"]
        MODEL_RM_ULYSSES["run_qwen_gsm8k_model_rm_ulysses.sh"]
        MODEL_RM_SEQ_BAL["run_qwen_gsm8k_model_rm_seq_balance.sh"]
        MODEL_RM_LIGER["run_qwen_gsm8k_model_rm_liger_kernel.sh"]
        
        SFT_BASIC["run_sft.sh"]
        SFT_SP2["run_qwen_05_sp2.sh"]
        SFT_SP_LOSS["run_sft_sp_loss_match.sh"]
        SFT_SP2_LIGER["run_sft_qwen05_sp2_liger.sh"]
        
        LORA_SCRIPT["run_sft_qwen05_peft.sh"]
        
        RAY_TRAINER["run_ray_trainer.sh"]
    end
    
    subgraph "Data Preprocessing"
        GSM8K_PREP["examples/data_preprocess/gsm8k.py"]
    end
    
    GSM8K --> L20_1
    SFT --> L20_1
    LORA --> L20_1
    DIGIT --> L20_0
    
    L20_1 --> FUNC_RM
    L20_1 --> FUNC_RM_NO_PAD
    L20_1 --> FUNC_RM_GRPO
    L20_1 --> FUNC_RM_REMAX
    L20_1 --> MODEL_RM
    L20_1 --> MODEL_RM_NO_PAD
    L20_1 --> MODEL_RM_ULYSSES
    L20_1 --> MODEL_RM_SEQ_BAL
    L20_1 --> MODEL_RM_LIGER
    L20_1 --> SFT_BASIC
    L20_1 --> SFT_SP2
    L20_1 --> SFT_SP_LOSS
    L20_1 --> SFT_SP2_LIGER
    L20_1 --> LORA_SCRIPT
    
    L20_0 --> RAY_TRAINER
    
    GSM8K_PREP -.preprocesses.-> FUNC_RM
    GSM8K_PREP -.preprocesses.-> MODEL_RM
    GSM8K_PREP -.preprocesses.-> SFT_BASIC
    GSM8K_PREP -.preprocesses.-> LORA_SCRIPT
```

**Diagram: E2E Workflow to Test Script Mapping**

This diagram shows how GitHub Actions workflow files map to self-hosted runners and execute specific test scripts. The GSM8K workflow is the most comprehensive with 9 distinct test configurations.

Sources: [.github/workflows/e2e_gsm8k.yml:28-86](), [.github/workflows/e2e_sft.yml:28-65](), [.github/workflows/e2e_lora.yml:28-52](), [.github/workflows/e2e_digit_completion.yml:28-49]()

## Common Test Execution Pattern

All E2E workflows follow a consistent execution pattern:

### 1. Repository Setup

```yaml
- uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
  with:
    fetch-depth: 0
```

### 2. Dependency Installation

Each workflow installs the repository in editable mode with test dependencies:

```yaml
- name: Install the current repository
  run: |
    pip3 install hf_transfer
    pip3 install -e .[test,gpu]
```

The LoRA workflow additionally installs `peft` for PEFT integration.

### 3. Ray Cleanup

Before each test step, Ray is forcefully stopped to ensure a clean state:

```yaml
ray stop --force
```

This appears in [.github/workflows/e2e_gsm8k.yml:48,52,61,65,69,73,77,81,85]() before every test execution.

### 4. Test Execution

Each test runs a bash script from the `tests/e2e/` or `tests/sft/` directory:

```bash
bash tests/e2e/run_qwen_gsm8k_function_rm.sh
```

### 5. Checkpoint Cleanup

Some workflows clean up checkpoints after test completion to conserve disk space:

```bash
rm -rf ~/ckpt/*
```

Sources: [.github/workflows/e2e_gsm8k.yml:39-86](), [.github/workflows/e2e_sft.yml:38-65]()

## Configuration Coverage Matrix

The E2E test suite systematically validates combinations of training configurations:

| Configuration Dimension | Tested Values | Workflow |
|------------------------|---------------|----------|
| **Reward Model Type** | Function-based, Model-based | `e2e_gsm8k.yml` |
| **RL Algorithm** | PPO, GRPO, ReMax | `e2e_gsm8k.yml` |
| **rmpad Optimization** | Enabled, Disabled | `e2e_gsm8k.yml`, `e2e_sft.yml` |
| **Sequence Parallelism** | None, Ulysses SP=2 | `e2e_gsm8k.yml`, `e2e_sft.yml` |
| **Dynamic Batching** | Enabled (seq_balance) | `e2e_gsm8k.yml` |
| **Kernel Optimization** | Liger Kernel | `e2e_gsm8k.yml`, `e2e_sft.yml` |
| **Training Method** | Full fine-tuning, LoRA/PEFT | `e2e_lora.yml` |
| **Loss Matching** | SP vs. default | `e2e_sft.yml` |

Sources: [.github/workflows/e2e_gsm8k.yml:50-86](), [.github/workflows/e2e_sft.yml:49-64]()

## Test Execution Flow

```mermaid
graph TD
    START["Workflow Triggered<br/>(push/PR to main or v0.2.x)"]
    
    CHECKOUT["Checkout Repository<br/>actions/checkout@v4.2.2"]
    
    INSTALL["Install Dependencies<br/>pip3 install -e .[test,gpu]<br/>pip3 install hf_transfer"]
    
    PREPROCESS["Data Preprocessing<br/>python3 examples/data_preprocess/gsm8k.py"]
    
    subgraph "Test Loop (e.g., GSM8K)"
        RAY_STOP1["ray stop --force"]
        TEST1["Test Configuration 1<br/>bash tests/e2e/run_*.sh"]
        RAY_STOP2["ray stop --force"]
        TEST2["Test Configuration 2<br/>bash tests/e2e/run_*.sh"]
        RAY_STOPN["ray stop --force"]
        TESTN["Test Configuration N<br/>bash tests/e2e/run_*.sh"]
    end
    
    CLEANUP["Checkpoint Cleanup<br/>rm -rf ~/ckpt/*"]
    
    SUCCESS["All Tests Pass"]
    FAILURE["Test Failure<br/>Workflow Fails"]
    
    START --> CHECKOUT
    CHECKOUT --> INSTALL
    INSTALL --> PREPROCESS
    PREPROCESS --> RAY_STOP1
    RAY_STOP1 --> TEST1
    TEST1 --> |"success"| RAY_STOP2
    TEST1 --> |"failure"| FAILURE
    RAY_STOP2 --> TEST2
    TEST2 --> |"success"| RAY_STOPN
    TEST2 --> |"failure"| FAILURE
    RAY_STOPN --> TESTN
    TESTN --> |"success"| CLEANUP
    TESTN --> |"failure"| FAILURE
    CLEANUP --> SUCCESS
```

**Diagram: E2E Test Execution Flow**

This diagram shows the sequential execution pattern used by E2E workflows. Each test configuration requires a clean Ray environment, achieved by stopping Ray before each test script execution.

Sources: [.github/workflows/e2e_gsm8k.yml:46-86](), [.github/workflows/e2e_sft.yml:45-65]()

## Trigger Conditions

E2E workflows trigger on code changes to ensure training pipeline integrity:

### Push Triggers

All workflows trigger on pushes to:
- `main` branch
- `v0.2.x` branch

### Pull Request Triggers

Pull requests to the same branches trigger E2E tests.

### Path Filters

Workflows monitor specific paths to avoid unnecessary runs:

```yaml
paths:
  - "**/*.py"                              # Any Python file
  - "verl/trainer/config/*.yaml"           # Training configs
  - .github/workflows/e2e_*.yml            # Workflow itself
  - "tests/e2e/*.sh"                       # Test scripts
```

This filtering ensures E2E tests run only when code affecting training pipelines changes.

Sources: [.github/workflows/e2e_gsm8k.yml:3-21](), [.github/workflows/e2e_sft.yml:3-20]()

## Security Configuration

All E2E workflows declare read-only content permissions:

```yaml
permissions: 
  contents: read
```

This follows security best practices by limiting workflow permissions to the minimum required for test execution.

Sources: [.github/workflows/e2e_gsm8k.yml:24-25](), [.github/workflows/e2e_sft.yml:23-24]()

## GSM8K E2E Test Sequence

The `e2e_gsm8k.yml` workflow executes the most comprehensive test sequence with 9 distinct configurations:

| Step | Configuration | Test Script |
|------|--------------|-------------|
| 1 | Function RM + rmpad + PPO + save checkpoint | `run_qwen_gsm8k_function_rm.sh` |
| 2 | Function RM + no rmpad + PPO + load checkpoint | `run_qwen_gsm8k_function_rm_no_rmpad.sh` |
| 3 | Function RM + rmpad + GRPO | `run_qwen_gsm8k_function_rm_grpo.sh` |
| 4 | Function RM + rmpad + ReMax | `run_qwen_gsm8k_function_rm_remax.sh` |
| 5 | Model RM + rmpad | `run_qwen_gsm8k_model_rm.sh` |
| 6 | Model RM + no rmpad | `run_qwen_gsm8k_model_rm_no_rmpad.sh` |
| 7 | Model RM + rmpad + Ulysses SP=2 | `run_qwen_gsm8k_model_rm_ulysses.sh` |
| 8 | Model RM + rmpad + dynamic batch size | `run_qwen_gsm8k_model_rm_seq_balance.sh` |
| 9 | Model RM + rmpad + Liger Kernel | `run_qwen_gsm8k_model_rm_liger_kernel.sh` |

Note that Step 2 tests checkpoint loading by resuming from the checkpoint saved in Step 1, validating checkpoint compatibility across configurations.

Sources: [.github/workflows/e2e_gsm8k.yml:50-86]()

## SFT E2E Test Sequence

The `e2e_sft.yml` workflow validates supervised fine-tuning with 4 test steps:

| Step | Configuration | Test Script |
|------|--------------|-------------|
| 1 | Basic SFT with rmpad | `run_sft.sh` |
| 2 | SFT with sequence parallelism (SP=2) | `run_qwen_05_sp2.sh` |
| 3 | Loss matching validation (SP vs. default) | `run_sft_sp_loss_match.sh` |
| 4 | SFT with SP=2 and Liger Kernel | `run_sft_qwen05_sp2_liger.sh` |

Step 3 is particularly important as it validates that sequence parallelism produces equivalent training losses to the default implementation, ensuring correctness of the optimization.

Sources: [.github/workflows/e2e_sft.yml:49-65]()

## Test Output and Artifacts

### Checkpoint Storage

Tests save model checkpoints to `~/ckpt/` (or `$HOME/ckpts/` in some scripts). These checkpoints are cleaned up after test completion:

```bash
rm -rf ~/ckpt/*
rm -rf $HOME/ckpts/*
```

### Generated Data

Generated data is stored in `~/data/gen/` for validation purposes.

### Logs

Training logs and metrics are produced during test execution, though E2E tests focus on successful completion rather than performance metrics.

Sources: [.github/workflows/e2e_gsm8k.yml:58](), [.github/workflows/e2e_sft.yml:65](), [.github/workflows/e2e_lora.yml:53]()

## Data Preprocessing

GSM8K-based workflows (GSM8K, SFT, LoRA) preprocess the dataset before test execution:

```yaml
- name: Prepare gsm8k dataset
  run: |
    ray stop --force
    python3 examples/data_preprocess/gsm8k.py
```

This step:
- Ensures Ray is stopped before preprocessing
- Executes `examples/data_preprocess/gsm8k.py` to prepare GSM8K data
- Creates preprocessed data files used by subsequent training steps

The digit completion workflow does not require explicit preprocessing.

Sources: [.github/workflows/e2e_gsm8k.yml:46-49](), [.github/workflows/e2e_sft.yml:45-48](), [.github/workflows/e2e_lora.yml:45-48]()

---

# Page: GSM8K E2E Tests

# GSM8K E2E Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)

</details>



## Purpose and Scope

The GSM8K E2E test suite validates complete training pipelines for Process Reward Models (PRMs) using the GSM8K (Grade School Math 8K) dataset. This comprehensive test workflow executes 9 distinct training configurations to ensure robustness across multiple optimization strategies, reward model types, and RL algorithms.

This page documents the GSM8K-specific end-to-end tests. For other E2E test workflows, see:
- SFT & LoRA E2E tests: [4.2.2](#4.2.2)
- Digit Completion E2E tests: [4.2.3](#4.2.3)
- Megatron E2E tests: [4.2.4](#4.2.4)

For testing strategy and architecture overview, see [4.1](#4.1).

## Workflow Configuration

The GSM8K E2E test workflow is defined in [.github/workflows/e2e_gsm8k.yml:1-87]() and runs on the `l20-1` self-hosted runner pool with 8 L20 GPUs.

### Trigger Conditions

The workflow activates on:

| Event | Branches | Path Filters |
|-------|----------|--------------|
| Push | `main`, `v0.2.x` | `**/*.py`, workflow file |
| Pull Request | `main`, `v0.2.x` | `**/*.py`, `verl/trainer/config/*.yaml`, workflow file, `tests/e2e/*.sh` |

**Sources:** [.github/workflows/e2e_gsm8k.yml:3-21]()

### Execution Environment

```mermaid
graph TB
    subgraph "GitHub Actions Runner"
        Runner["l20-1 Self-Hosted Runner<br/>8x L20 GPUs"]
    end
    
    subgraph "Container Configuration"
        Container["verlai/verl:vemlp-th2.4.0-cu124-<br/>vllm0.6.3-ray2.10-te1.7-v0.0.3"]
        GPU["--gpus all"]
        SHM["--shm-size=10g"]
    end
    
    subgraph "Environment Variables"
        Proxy["HTTP_PROXY / HTTPS_PROXY"]
        NoProxy["NO_PROXY: localhost,127.0.0.1"]
        HFTransfer["HF_HUB_ENABLE_HF_TRANSFER: 1"]
    end
    
    Runner --> Container
    Container --> GPU
    Container --> SHM
    Container --> Proxy
    Container --> NoProxy
    Container --> HFTransfer
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:29-37]()

The container runs with full GPU access and 10GB shared memory allocation. Environment variables enable optimized Hugging Face transfers and configure proxy settings for external service access.

## Test Execution Flow

### Setup Phase

```mermaid
graph LR
    Checkout["actions/checkout<br/>fetch-depth: 0"]
    Install["pip3 install<br/>hf_transfer<br/>-e .[test,gpu]"]
    Dataset["python3 examples/<br/>data_preprocess/gsm8k.py"]
    RayStop["ray stop --force"]
    
    Checkout --> Install
    Install --> RayStop
    RayStop --> Dataset
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:39-49]()

The setup phase:
1. Checks out repository with full Git history
2. Installs dependencies including `hf_transfer` and the VERL package with test/GPU extras
3. Stops any existing Ray processes
4. Preprocesses the GSM8K dataset using `examples/data_preprocess/gsm8k.py`

### Test Configuration Matrix

The workflow executes 9 sequential test configurations, each validating different aspects of the training system:

| # | Configuration | RM Type | rmpad | Algorithm | Special Feature | Script |
|---|---------------|---------|-------|-----------|----------------|--------|
| 1 | Function RM + rmpad + checkpoint save | Function | ✓ | PPO | Saves checkpoint | `run_qwen_gsm8k_function_rm.sh` |
| 2 | Function RM without rmpad + checkpoint load | Function | ✗ | PPO | Loads from step 1 | `run_qwen_gsm8k_function_rm_no_rmpad.sh` |
| 3 | Function RM + rmpad + GRPO | Function | ✓ | GRPO | GRPO algorithm | `run_qwen_gsm8k_function_rm_grpo.sh` |
| 4 | Function RM + rmpad + ReMax | Function | ✓ | ReMax | ReMax algorithm | `run_qwen_gsm8k_function_rm_remax.sh` |
| 5 | Model RM + rmpad | Model | ✓ | PPO | Model-based RM | `run_qwen_gsm8k_model_rm.sh` |
| 6 | Model RM without rmpad | Model | ✗ | PPO | Model-based RM | `run_qwen_gsm8k_model_rm_no_rmpad.sh` |
| 7 | Model RM + rmpad + Ulysses SP | Model | ✓ | PPO | Sequence parallel (sp=2) | `run_qwen_gsm8k_model_rm_ulysses.sh` |
| 8 | Model RM + rmpad + Dynamic Batch | Model | ✓ | PPO | Sequence balancing | `run_qwen_gsm8k_model_rm_seq_balance.sh` |
| 9 | Model RM + rmpad + Liger Kernel | Model | ✓ | PPO | Liger Kernel optimization | `run_qwen_gsm8k_model_rm_liger_kernel.sh` |

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86]()

## Test Workflow Diagram

```mermaid
graph TD
    Setup["Setup Phase:<br/>Checkout + Install + Dataset Prep"]
    
    Test1["Test 1: Function RM + rmpad<br/>Script: run_qwen_gsm8k_function_rm.sh<br/>Action: Save checkpoint"]
    Test2["Test 2: Function RM no rmpad<br/>Script: run_qwen_gsm8k_function_rm_no_rmpad.sh<br/>Action: Load checkpoint, cleanup ~/ckpt"]
    Test3["Test 3: Function RM + GRPO<br/>Script: run_qwen_gsm8k_function_rm_grpo.sh"]
    Test4["Test 4: Function RM + ReMax<br/>Script: run_qwen_gsm8k_function_rm_remax.sh"]
    Test5["Test 5: Model RM + rmpad<br/>Script: run_qwen_gsm8k_model_rm.sh"]
    Test6["Test 6: Model RM no rmpad<br/>Script: run_qwen_gsm8k_model_rm_no_rmpad.sh"]
    Test7["Test 7: Model RM + Ulysses SP<br/>Script: run_qwen_gsm8k_model_rm_ulysses.sh"]
    Test8["Test 8: Model RM + Dynamic Batch<br/>Script: run_qwen_gsm8k_model_rm_seq_balance.sh"]
    Test9["Test 9: Model RM + Liger Kernel<br/>Script: run_qwen_gsm8k_model_rm_liger_kernel.sh"]
    
    RayStop["ray stop --force<br/>(before each test)"]
    
    Setup --> Test1
    Test1 --> RayStop
    RayStop --> Test2
    Test2 --> RayStop
    RayStop --> Test3
    Test3 --> RayStop
    RayStop --> Test4
    Test4 --> RayStop
    RayStop --> Test5
    Test5 --> RayStop
    RayStop --> Test6
    Test6 --> RayStop
    RayStop --> Test7
    Test7 --> RayStop
    RayStop --> Test8
    Test8 --> RayStop
    RayStop --> Test9
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:38-86]()

## Test Configuration Categories

### Reward Model Type Testing

The suite validates both reward model architectures:

**Function-based RM** (Tests 1-4):
- Lightweight reward computation using function-based implementations
- Tests with PPO, GRPO, and ReMax algorithms
- Validates both rmpad enabled/disabled configurations
- Includes checkpoint save/load verification

**Model-based RM** (Tests 5-9):
- Full neural network-based reward models
- Tests with PPO algorithm across multiple optimizations
- Validates rmpad configurations
- Tests advanced features: Ulysses sequence parallelism, dynamic batching, Liger Kernel

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86]()

### Optimization Strategy Testing

```mermaid
graph LR
    subgraph "rmpad Configurations"
        RmpadOn["rmpad enabled<br/>Tests: 1,3,4,5,7,8,9"]
        RmpadOff["rmpad disabled<br/>Tests: 2,6"]
    end
    
    subgraph "Advanced Optimizations"
        Ulysses["Ulysses SP=2<br/>Test 7"]
        DynBatch["Dynamic Batch Size<br/>Test 8"]
        Liger["Liger Kernel<br/>Test 9"]
    end
    
    subgraph "RL Algorithms"
        PPO["PPO<br/>Tests: 1,2,5,6,7,8,9"]
        GRPO["GRPO<br/>Test 3"]
        ReMax["ReMax<br/>Test 4"]
    end
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86]()

### Checkpoint Management Testing

Test 1 and Test 2 form a checkpoint validation pair:

1. **Test 1** (`run_qwen_gsm8k_function_rm.sh`): Trains model and saves checkpoint to `~/ckpt/`
2. **Test 2** (`run_qwen_gsm8k_function_rm_no_rmpad.sh`): Loads checkpoint from Test 1, validates restore functionality, then cleans up `~/ckpt/` directory

This validates:
- Checkpoint serialization integrity
- Checkpoint deserialization and model restore
- Configuration compatibility between saved and loaded states

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-58]()

## Test Script Locations

All test scripts are shell files located in the `tests/e2e/` directory:

| Script Name | Function |
|-------------|----------|
| `run_qwen_gsm8k_function_rm.sh` | Function RM with rmpad (PPO) + checkpoint save |
| `run_qwen_gsm8k_function_rm_no_rmpad.sh` | Function RM without rmpad + checkpoint load |
| `run_qwen_gsm8k_function_rm_grpo.sh` | Function RM with GRPO algorithm |
| `run_qwen_gsm8k_function_rm_remax.sh` | Function RM with ReMax algorithm |
| `run_qwen_gsm8k_model_rm.sh` | Model RM with rmpad |
| `run_qwen_gsm8k_model_rm_no_rmpad.sh` | Model RM without rmpad |
| `run_qwen_gsm8k_model_rm_ulysses.sh` | Model RM with Ulysses sequence parallelism |
| `run_qwen_gsm8k_model_rm_seq_balance.sh` | Model RM with dynamic batch size |
| `run_qwen_gsm8k_model_rm_liger_kernel.sh` | Model RM with Liger Kernel optimization |

These scripts are invoked via `bash tests/e2e/<script_name>` in the workflow.

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86]()

## Infrastructure Requirements

### Hardware Resources

- **Runner**: `l20-1` self-hosted runner
- **GPUs**: 8x NVIDIA L20 GPUs (full access via `--gpus all`)
- **Shared Memory**: 10GB (`--shm-size=10g`)
- **Storage**: `~/ckpt/` directory for checkpoint storage, `~/verl-data/` for dataset cache

**Sources:** [.github/workflows/e2e_gsm8k.yml:29-37]()

### Software Stack

The test execution environment includes:

- **PyTorch**: 2.4.0
- **CUDA**: 12.4
- **vLLM**: 0.6.3
- **Ray**: 2.10
- **Transformer Engine**: 1.7
- **Additional packages**: `hf_transfer` for optimized downloads

**Sources:** [.github/workflows/e2e_gsm8k.yml:36](), [.github/workflows/e2e_gsm8k.yml:44]()

## Validation Coverage

The GSM8K E2E test suite provides comprehensive validation across multiple dimensions:

```mermaid
graph TB
    subgraph "Coverage Dimensions"
        RM["Reward Model Types<br/>Function-based: 4 tests<br/>Model-based: 5 tests"]
        Algo["RL Algorithms<br/>PPO: 7 tests<br/>GRPO: 1 test<br/>ReMax: 1 test"]
        Opt["Optimizations<br/>rmpad on/off<br/>Ulysses SP<br/>Dynamic batch<br/>Liger Kernel"]
        State["State Management<br/>Checkpoint save/load<br/>Ray process cleanup"]
    end
    
    Coverage["GSM8K E2E Coverage"]
    
    Coverage --> RM
    Coverage --> Algo
    Coverage --> Opt
    Coverage --> State
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:1-87]()

This test suite ensures that:
1. Both function-based and model-based reward models work correctly
2. All three RL algorithms (PPO, GRPO, ReMax) integrate properly with the training system
3. Critical optimizations (rmpad, sequence parallelism, dynamic batching, kernel optimizations) function as expected
4. State management (checkpoints, Ray processes) operates reliably

For related infrastructure documentation, see [5.1](#5.1) for hardware details and [5.2](#5.2) for container configurations.

---

# Page: SFT & LoRA E2E Tests

# SFT & LoRA E2E Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_lora.yml](.github/workflows/e2e_lora.yml)
- [.github/workflows/e2e_sft.yml](.github/workflows/e2e_sft.yml)

</details>



## Purpose and Scope

This document covers the end-to-end (E2E) testing workflows for Supervised Fine-Tuning (SFT) and LoRA (Low-Rank Adaptation) training pipelines. These tests validate complete training workflows from dataset preparation through model checkpointing on production-grade hardware.

The SFT E2E tests (`e2e_sft.yml`) validate standard supervised fine-tuning with various optimization strategies including sequence parallelism and Liger kernel integration. The LoRA E2E tests (`e2e_lora.yml`) validate parameter-efficient fine-tuning using PEFT (Parameter-Efficient Fine-Tuning) techniques.

For comprehensive GSM8K-specific testing with multiple RL configurations, see [GSM8K E2E Tests](#4.2.1). For Megatron-LM large-scale training tests, see [Megatron E2E Tests](#4.2.4).

**Sources:** [.github/workflows/e2e_sft.yml:1-66](), [.github/workflows/e2e_lora.yml:1-53]()

## Workflow Architecture

Both workflows follow a similar structure but execute different training strategies. The following diagram shows how these workflows fit into the testing hierarchy:

```mermaid
graph TB
    subgraph "GitHub Actions Triggers"
        Push["Push Events<br/>(main, v0.2.x branches)"]
        PR["Pull Request Events<br/>(main, v0.2.x branches)"]
    end
    
    subgraph "Workflow Files"
        SFT_WF["e2e_sft.yml<br/>Supervised Fine-Tuning"]
        LORA_WF["e2e_lora.yml<br/>LoRA/PEFT Training"]
    end
    
    subgraph "Runner Infrastructure"
        L20_1["self-hosted runner: l20-1<br/>8x L20 GPUs"]
        Container["verlai/verl container<br/>PyTorch 2.4.0, CUDA 12.4<br/>vLLM 0.6.3, Ray 2.10"]
    end
    
    subgraph "Test Execution"
        DataPrep["Dataset Preparation<br/>examples/data_preprocess/gsm8k.py"]
        SFT_Tests["SFT Test Scripts<br/>tests/sft/run_sft*.sh"]
        LORA_Tests["LoRA Test Scripts<br/>tests/sft/run_sft_qwen05_peft.sh"]
    end
    
    Push --> SFT_WF
    Push --> LORA_WF
    PR --> SFT_WF
    PR --> LORA_WF
    
    SFT_WF --> L20_1
    LORA_WF --> L20_1
    
    L20_1 --> Container
    
    Container --> DataPrep
    DataPrep --> SFT_Tests
    DataPrep --> LORA_Tests
    
    SFT_Tests --> CKPT["Checkpoints<br/>$HOME/ckpts/"]
    LORA_Tests --> CKPT
```

**Sources:** [.github/workflows/e2e_sft.yml:3-28](), [.github/workflows/e2e_lora.yml:3-28]()

## SFT E2E Workflow (`e2e_sft.yml`)

The SFT E2E workflow validates supervised fine-tuning with multiple optimization strategies. It runs four distinct test configurations to ensure robustness across different training settings.

### Trigger Configuration

The workflow triggers on Python file changes and workflow file modifications:

| Trigger Type | Branches | Paths |
|-------------|----------|-------|
| Push | `main`, `v0.2.x` | `**/*.py`, `.github/workflows/e2e_sft.yml` |
| Pull Request | `main`, `v0.2.x` | `**/*.py`, `.github/workflows/e2e_sft.yml`, `tests/e2e/*.sh` |

**Sources:** [.github/workflows/e2e_sft.yml:3-20]()

### Container Environment

The workflow executes in a containerized environment with the following specifications:

```mermaid
graph LR
    subgraph "Container Configuration"
        Image["verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3"]
        Options["--gpus all<br/>--shm-size=10g"]
    end
    
    subgraph "Environment Variables"
        Proxy["HTTP_PROXY, HTTPS_PROXY<br/>(corporate proxy)"]
        NoProxy["NO_PROXY<br/>localhost,127.0.0.1"]
        HFTransfer["HF_HUB_ENABLE_HF_TRANSFER=1<br/>(optimized downloads)"]
    end
    
    subgraph "Installation Steps"
        HFLib["pip3 install hf_transfer"]
        Repo["pip3 install -e .[test,gpu]"]
    end
    
    Image --> Options
    Proxy --> Image
    NoProxy --> Image
    HFTransfer --> Image
    
    Image --> HFLib
    HFLib --> Repo
```

**Sources:** [.github/workflows/e2e_sft.yml:29-44]()

### Test Execution Sequence

The SFT workflow executes four test stages sequentially:

```mermaid
graph TD
    Start["Checkout Repository<br/>actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683"]
    
    Install["Install Dependencies<br/>hf_transfer + repository [test,gpu]"]
    
    DataPrep["Prepare GSM8K Dataset<br/>ray stop --force<br/>python3 examples/data_preprocess/gsm8k.py"]
    
    Test1["Test 1: SFT with rmpad<br/>ray stop --force<br/>bash tests/sft/run_sft.sh"]
    
    Test2["Test 2: Sequence Parallelism<br/>ray stop --force<br/>bash examples/sft/gsm8k/run_qwen_05_sp2.sh 8 $HOME/ckpts/"]
    
    Test3["Test 3: Loss Matching SP vs Default<br/>ray stop --force<br/>bash tests/sft/run_sft_sp_loss_match.sh"]
    
    Test4["Test 4: SP + Liger Kernel<br/>ray stop --force<br/>bash tests/sft/run_sft_qwen05_sp2_liger.sh 8 $HOME/ckpts/<br/>rm -rf $HOME/ckpts/"]
    
    Start --> Install
    Install --> DataPrep
    DataPrep --> Test1
    Test1 --> Test2
    Test2 --> Test3
    Test3 --> Test4
```

**Sources:** [.github/workflows/e2e_sft.yml:38-66]()

### Test Configuration Details

Each test stage validates specific training configurations:

| Test Stage | Script | Configuration | Purpose |
|-----------|--------|---------------|---------|
| Test 1 | `tests/sft/run_sft.sh` | Standard SFT with rmpad | Validate basic SFT training with padding optimization |
| Test 2 | `examples/sft/gsm8k/run_qwen_05_sp2.sh` | Sequence parallelism (sp=2) | Validate distributed training with sequence parallelism |
| Test 3 | `tests/sft/run_sft_sp_loss_match.sh` | Loss matching verification | Ensure sequence parallel implementation matches default loss values |
| Test 4 | `tests/sft/run_sft_qwen05_sp2_liger.sh` | SP + Liger kernel | Validate GPU-optimized training with sequence parallelism |

**Sources:** [.github/workflows/e2e_sft.yml:49-66]()

### Ray Cluster Management

Each test stage explicitly stops Ray before execution to ensure clean state:

```mermaid
graph LR
    PreTest["Before Each Test"]
    RayStop["ray stop --force"]
    TestExec["Execute Test Script"]
    
    PreTest --> RayStop
    RayStop --> TestExec
```

This pattern prevents resource conflicts and ensures each test runs in an isolated Ray cluster environment.

**Sources:** [.github/workflows/e2e_sft.yml:47-64]()

## LoRA E2E Workflow (`e2e_lora.yml`)

The LoRA E2E workflow validates parameter-efficient fine-tuning using PEFT techniques. It focuses on a single comprehensive test that validates LoRA training with the Qwen-0.5B model.

### Trigger Configuration

The LoRA workflow uses identical trigger patterns to SFT:

| Trigger Type | Branches | Paths |
|-------------|----------|-------|
| Push | `main`, `v0.2.x` | `**/*.py`, `.github/workflows/e2e_lora.yml` |
| Pull Request | `main`, `v0.2.x` | `**/*.py`, `.github/workflows/e2e_lora.yml`, `tests/e2e/*.sh` |

**Sources:** [.github/workflows/e2e_lora.yml:3-20]()

### Dependency Installation

The LoRA workflow requires additional PEFT library installation:

```mermaid
graph LR
    Base["Base Installation"]
    HF["pip3 install hf_transfer"]
    PEFT["pip3 install peft"]
    Repo["pip3 install -e .[test]"]
    
    Base --> HF
    Base --> PEFT
    HF --> Repo
    PEFT --> Repo
```

Note that the LoRA workflow installs `.[test]` without the `[gpu]` extra, but includes the `peft` package for parameter-efficient fine-tuning support.

**Sources:** [.github/workflows/e2e_lora.yml:41-44]()

### Test Execution

The LoRA workflow executes a single comprehensive test:

```mermaid
graph TD
    Start["Checkout Repository<br/>actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683"]
    
    Install["Install Dependencies<br/>hf_transfer, peft + repository [test]"]
    
    DataPrep["Prepare GSM8K Dataset<br/>ray stop --force<br/>python3 examples/data_preprocess/gsm8k.py"]
    
    LoRATest["LoRA Training Test<br/>ray stop --force<br/>bash tests/sft/run_sft_qwen05_peft.sh 8 $HOME/ckpts/<br/>rm -rf $HOME/ckpts/*"]
    
    Start --> Install
    Install --> DataPrep
    DataPrep --> LoRATest
```

**Sources:** [.github/workflows/e2e_lora.yml:38-53]()

### LoRA Test Script

The test executes `tests/sft/run_sft_qwen05_peft.sh` with the following parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| GPU Count | `8` | Number of L20 GPUs to use |
| Checkpoint Directory | `$HOME/ckpts/` | Output directory for model checkpoints |

After successful execution, the workflow cleans up checkpoints using `rm -rf $HOME/ckpts/*`.

**Sources:** [.github/workflows/e2e_lora.yml:49-53]()

## Common Infrastructure

Both workflows share common infrastructure components:

### Hardware Configuration

```mermaid
graph TB
    subgraph "Self-Hosted Runner"
        Runner["l20-1"]
        GPUs["8x NVIDIA L20 GPUs"]
    end
    
    subgraph "Container Resources"
        GPUAccess["--gpus all<br/>(full GPU access)"]
        SharedMem["--shm-size=10g<br/>(10GB shared memory)"]
    end
    
    Runner --> GPUs
    GPUs --> GPUAccess
    GPUs --> SharedMem
```

Both workflows run on the `l20-1` self-hosted runner with 8 L20 GPUs and 10GB shared memory allocation for efficient inter-process communication.

**Sources:** [.github/workflows/e2e_sft.yml:28-36](), [.github/workflows/e2e_lora.yml:28-36]()

### Network Configuration

Both workflows configure proxy settings for corporate network environments:

| Environment Variable | Purpose |
|---------------------|---------|
| `HTTP_PROXY` | Corporate HTTP proxy (from secrets) |
| `HTTPS_PROXY` | Corporate HTTPS proxy (from secrets) |
| `NO_PROXY` | Bypass proxy for localhost and 127.0.0.1 |
| `HF_HUB_ENABLE_HF_TRANSFER` | Enable optimized Hugging Face Hub downloads |

**Sources:** [.github/workflows/e2e_sft.yml:29-33](), [.github/workflows/e2e_lora.yml:29-33]()

### Dataset Preparation

Both workflows use identical dataset preparation steps:

```bash
ray stop --force
python3 examples/data_preprocess/gsm8k.py
```

This ensures Ray clusters are clean before data preprocessing and prepares the GSM8K dataset for training.

**Sources:** [.github/workflows/e2e_sft.yml:45-48](), [.github/workflows/e2e_lora.yml:45-48]()

## Comparison: SFT vs LoRA Workflows

The following table highlights the key differences between the two workflows:

| Aspect | SFT Workflow | LoRA Workflow |
|--------|-------------|---------------|
| **Workflow File** | `.github/workflows/e2e_sft.yml` | `.github/workflows/e2e_lora.yml` |
| **Job Name** | `e2e_sft` | `e2e_lora` |
| **Test Count** | 4 tests | 1 test |
| **Dependencies** | `hf_transfer`, `.[test,gpu]` | `hf_transfer`, `peft`, `.[test]` |
| **Test Scripts** | `run_sft.sh`, `run_qwen_05_sp2.sh`, `run_sft_sp_loss_match.sh`, `run_sft_qwen05_sp2_liger.sh` | `run_sft_qwen05_peft.sh` |
| **Configurations Tested** | Standard, Sequence Parallel, Loss Matching, SP+Liger | LoRA/PEFT only |
| **GPU Extras** | `[gpu]` extras installed | No `[gpu]` extras |
| **PEFT Library** | Not required | Required (`pip3 install peft`) |
| **Checkpoint Cleanup** | Only in final test | After test execution |

**Sources:** [.github/workflows/e2e_sft.yml:1-66](), [.github/workflows/e2e_lora.yml:1-53]()

## Test Script Organization

Both workflows rely on shell scripts in the `tests/sft/` directory:

```mermaid
graph TB
    subgraph "Test Script Directory Structure"
        TestDir["tests/sft/"]
        
        SFT1["run_sft.sh<br/>(Standard SFT with rmpad)"]
        SFT2["run_sft_sp_loss_match.sh<br/>(Loss matching validation)"]
        SFT3["run_sft_qwen05_sp2_liger.sh<br/>(SP + Liger kernel)"]
        LoRA1["run_sft_qwen05_peft.sh<br/>(LoRA/PEFT training)"]
    end
    
    subgraph "Example Scripts"
        ExampleDir["examples/sft/gsm8k/"]
        Example1["run_qwen_05_sp2.sh<br/>(Sequence parallelism)"]
    end
    
    TestDir --> SFT1
    TestDir --> SFT2
    TestDir --> SFT3
    TestDir --> LoRA1
    
    ExampleDir --> Example1
```

The test scripts are organized by functionality, with standard SFT tests in `tests/sft/` and reference implementations in `examples/sft/gsm8k/`.

**Sources:** [.github/workflows/e2e_sft.yml:52-64](), [.github/workflows/e2e_lora.yml:52]()

## Permissions and Security

Both workflows declare read-only content permissions:

```yaml
permissions: 
  contents: read
```

This follows the principle of least privilege, ensuring the workflows cannot modify repository contents during test execution.

**Sources:** [.github/workflows/e2e_sft.yml:22-24](), [.github/workflows/e2e_lora.yml:22-24]()

## Checkpoint Management

The workflows handle checkpoints differently:

### SFT Workflow Checkpoint Strategy

```mermaid
graph LR
    Test1["Test 1: run_sft.sh<br/>(no cleanup)"]
    Test2["Test 2: run_qwen_05_sp2.sh<br/>outputs to $HOME/ckpts/"]
    Test3["Test 3: run_sft_sp_loss_match.sh<br/>(no cleanup)"]
    Test4["Test 4: run_sft_qwen05_sp2_liger.sh<br/>outputs to $HOME/ckpts/<br/>rm -rf $HOME/ckpts/"]
    
    Test1 --> Test2
    Test2 --> Test3
    Test3 --> Test4
```

Only the final test (Test 4) performs checkpoint cleanup using `rm -rf $HOME/ckpts/`.

**Sources:** [.github/workflows/e2e_sft.yml:49-66]()

### LoRA Workflow Checkpoint Strategy

```mermaid
graph LR
    LoRATest["LoRA Test: run_sft_qwen05_peft.sh<br/>outputs to $HOME/ckpts/<br/>rm -rf $HOME/ckpts/*"]
```

The LoRA workflow cleans up checkpoints immediately after the single test execution.

**Sources:** [.github/workflows/e2e_lora.yml:49-53]()

## Integration with CI/CD Pipeline

These E2E workflows integrate into the broader testing hierarchy:

```mermaid
graph TB
    subgraph "Pre-Commit Checks"
        Format["Code Formatting"]
        Sanity["Sanity Tests"]
    end
    
    subgraph "Unit Tests"
        Dataset["Dataset Tests"]
        Ray["Ray Tests"]
        Model["Model Tests"]
    end
    
    subgraph "E2E Training Tests"
        SFT["e2e_sft.yml<br/>(4 configurations)"]
        LoRA["e2e_lora.yml<br/>(1 configuration)"]
        GSM8K["e2e_gsm8k.yml<br/>(9 configurations)"]
    end
    
    Format --> Sanity
    Sanity --> Dataset
    Dataset --> Ray
    Ray --> Model
    Model --> SFT
    Model --> LoRA
    Model --> GSM8K
```

The SFT and LoRA E2E tests execute after successful completion of pre-commit checks and unit tests, providing comprehensive validation before code merges to main branches.

**Sources:** [.github/workflows/e2e_sft.yml:3-20](), [.github/workflows/e2e_lora.yml:3-20]()

---

# Page: Digit Completion E2E Tests

# Digit Completion E2E Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_digit_completion.yml](.github/workflows/e2e_digit_completion.yml)
- [.github/workflows/e2e_digit_completion_fire.yml](.github/workflows/e2e_digit_completion_fire.yml)

</details>



## Purpose and Scope

This document describes the end-to-end (E2E) testing workflows for digit completion training tasks. These tests validate the training pipeline using a simpler digit completion task, which serves as a faster validation mechanism for the training infrastructure before running more computationally intensive mathematical reasoning tasks.

Two workflows are provided:
- **Standard digit completion** (`e2e_digit_completion.yml`): Executes the standard training pipeline
- **Fire sampling variant** (`e2e_digit_completion_fire.yml`): Tests training with fire sampling enabled

For other E2E training tests, see [GSM8K E2E Tests](#4.2.1), [SFT & LoRA E2E Tests](#4.2.2), and [Megatron E2E Tests](#4.2.4). For overall testing architecture, see [Testing Strategy & Architecture](#4.1).

## Workflow Overview

Both digit completion workflows validate the VERL training infrastructure using a simplified digit completion task. The workflows execute on self-hosted hardware and run complete training cycles to ensure the system can successfully train models end-to-end.

```mermaid
graph TD
    Trigger["Workflow Trigger<br/>(Push/PR to main)"]
    
    Trigger --> Setup["Environment Setup<br/>l20-0 runner<br/>8x L20 GPUs"]
    
    Setup --> Container["Container Launch<br/>verlai/verl image<br/>--gpus all --shm-size=10g"]
    
    Container --> Checkout["Checkout Code<br/>actions/checkout@v4.2.2"]
    
    Checkout --> Install["Install Dependencies<br/>pip3 install hf_transfer<br/>pip3 install -e .[test]"]
    
    Install --> RayStop["Ray Cleanup<br/>ray stop --force"]
    
    RayStop --> Execute["Execute Training Script"]
    
    Execute --> Standard["Standard Variant<br/>run_ray_trainer.sh"]
    Execute --> Fire["Fire Sampling Variant<br/>run_ray_trainer_fire_sampling.sh"]
    
    Standard --> Validate["Training Validation<br/>Complete training cycle"]
    Fire --> Validate
    
    Validate --> Success["Test Success"]
```

**Sources:** [.github/workflows/e2e_digit_completion.yml:1-50](), [.github/workflows/e2e_digit_completion_fire.yml:1-47]()

## Workflow Configuration

### Standard Digit Completion Workflow

The standard workflow is defined in `e2e_digit_completion.yml` and executes the base digit completion training.

| Configuration | Value |
|--------------|-------|
| Workflow Name | `e2e_digit_completion` |
| Job Name | `e2e_digit_completion` |
| Runner | `[self-hosted, l20-0]` |
| Container Image | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` |
| GPU Access | `--gpus all` |
| Shared Memory | `10g` |
| Training Script | `tests/e2e/run_ray_trainer.sh` |

**Sources:** [.github/workflows/e2e_digit_completion.yml:1-50]()

### Fire Sampling Variant Workflow

The fire sampling variant is defined in `e2e_digit_completion_fire.yml` and tests training with fire sampling enabled.

| Configuration | Value |
|--------------|-------|
| Workflow Name | `e2e_digit_completion_fire` |
| Job Name | `e2e_digit_completion` |
| Runner | `[self-hosted, l20-0]` |
| Container Image | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` |
| GPU Access | `--gpus all` |
| Shared Memory | `10g` |
| Training Script | `tests/e2e/run_ray_trainer_fire_sampling.sh` |

**Sources:** [.github/workflows/e2e_digit_completion_fire.yml:1-47]()

## Environment Setup

Both workflows configure identical execution environments with proxy support and optimized file transfers.

### Environment Variables

```mermaid
graph LR
    subgraph "Environment Variables"
        HTTP["HTTP_PROXY<br/>secrets.PROXY_HTTP"]
        HTTPS["HTTPS_PROXY<br/>secrets.PROXY_HTTPS"]
        NO_PROXY["NO_PROXY<br/>localhost,127.0.0.1"]
        HF["HF_HUB_ENABLE_HF_TRANSFER<br/>1"]
    end
    
    HTTP --> Proxy["Network Proxy<br/>Configuration"]
    HTTPS --> Proxy
    NO_PROXY --> Proxy
    HF --> Transfer["Optimized HF<br/>Model Transfer"]
```

**Environment Variable Descriptions:**

| Variable | Value | Purpose |
|----------|-------|---------|
| `HTTP_PROXY` | `secrets.PROXY_HTTP` | HTTP proxy for external connections |
| `HTTPS_PROXY` | `secrets.PROXY_HTTPS` | HTTPS proxy for external connections |
| `NO_PROXY` | `localhost,127.0.0.1` | Bypass proxy for local connections |
| `HF_HUB_ENABLE_HF_TRANSFER` | `1` | Enable fast Hugging Face model transfers |

**Sources:** [.github/workflows/e2e_digit_completion.yml:30-34](), [.github/workflows/e2e_digit_completion_fire.yml:26-31]()

### Container Configuration

The workflows execute in a pre-configured Docker container with comprehensive ML dependencies:

```mermaid
graph TB
    Container["verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3"]
    
    Container --> PyTorch["PyTorch 2.4.0<br/>CUDA 12.4"]
    Container --> vLLM["vLLM 0.6.3<br/>Fast Inference"]
    Container --> Ray["Ray 2.10<br/>Distributed Computing"]
    Container --> TE["Transformer Engine 1.7<br/>Optimization"]
    
    Container --> Options["Container Options"]
    Options --> GPU["--gpus all<br/>Full GPU Access"]
    Options --> SHM["--shm-size=10g<br/>Shared Memory"]
```

**Sources:** [.github/workflows/e2e_digit_completion.yml:36-37](), [.github/workflows/e2e_digit_completion_fire.yml:33-34]()

## Installation Steps

Both workflows follow an identical installation sequence to prepare the test environment:

```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant Container as Docker Container
    participant Pip as pip3
    participant Ray as Ray Cluster
    
    GH->>Container: actions/checkout@v4.2.2
    Note over Container: Fetch depth: 0
    
    Container->>Pip: pip3 install hf_transfer
    Note over Pip: Install optimized HF transfers
    
    Container->>Pip: pip3 install -e .[test]
    Note over Pip: Install repository in editable mode<br/>with test dependencies
    
    Container->>Ray: ray stop --force
    Note over Ray: Clean up any existing Ray processes
    
    Container->>GH: Ready for test execution
```

| Step | Command | Purpose |
|------|---------|---------|
| 1. Checkout | `actions/checkout@v4.2.2` | Clone repository with full history (`fetch-depth: 0`) |
| 2. HF Transfer | `pip3 install hf_transfer` | Install optimized Hugging Face transfer library |
| 3. Install Repo | `pip3 install -e .[test]` | Install VERL in editable mode with test dependencies |
| 4. Ray Cleanup | `ray stop --force` | Force stop any existing Ray processes |

**Sources:** [.github/workflows/e2e_digit_completion.yml:39-49](), [.github/workflows/e2e_digit_completion_fire.yml:36-46]()

## Test Script Execution

The workflows diverge in their test script execution, testing different training configurations:

### Standard Training Script

The standard workflow executes `tests/e2e/run_ray_trainer.sh`, which runs the base digit completion training:

```bash
bash tests/e2e/run_ray_trainer.sh
```

**Sources:** [.github/workflows/e2e_digit_completion.yml:46-49]()

### Fire Sampling Training Script

The fire sampling variant executes `tests/e2e/run_ray_trainer_fire_sampling.sh`, which enables fire sampling during training:

```bash
bash tests/e2e/run_ray_trainer_fire_sampling.sh
```

**Sources:** [.github/workflows/e2e_digit_completion_fire.yml:43-46]()

### Script Comparison

```mermaid
graph TB
    subgraph "Standard Workflow"
        Standard["e2e_digit_completion"]
        StandardScript["run_ray_trainer.sh"]
        StandardConfig["Base Training Configuration"]
    end
    
    subgraph "Fire Sampling Workflow"
        Fire["e2e_digit_completion_fire"]
        FireScript["run_ray_trainer_fire_sampling.sh"]
        FireConfig["Fire Sampling Enabled"]
    end
    
    Standard --> StandardScript
    StandardScript --> StandardConfig
    
    Fire --> FireScript
    FireScript --> FireConfig
    
    StandardConfig --> Train["Ray Trainer Execution<br/>8x L20 GPUs"]
    FireConfig --> Train
```

**Sources:** [.github/workflows/e2e_digit_completion.yml:46-49](), [.github/workflows/e2e_digit_completion_fire.yml:43-46]()

## Trigger Conditions

The workflows have different trigger configurations for push and pull request events:

### Standard Workflow Triggers

The standard workflow monitors both `main` and `v0.2.x` branches:

```mermaid
graph TD
    Push["Push Event"]
    PR["Pull Request Event"]
    
    Push --> MainBranch["main branch"]
    Push --> V02Branch["v0.2.x branch"]
    
    PR --> MainBranchPR["main branch"]
    PR --> V02BranchPR["v0.2.x branch"]
    
    MainBranch --> PathFilter
    V02Branch --> PathFilter
    MainBranchPR --> PathFilter
    V02BranchPR --> PathFilter
    
    PathFilter["Path Filters"]
    PathFilter --> PyFiles["**/*.py"]
    PathFilter --> WorkflowFile[".github/workflows/e2e_digit_completion.yml"]
    PathFilter --> ConfigFiles["verl/trainer/config/*.yaml<br/>(PR only)"]
    PathFilter --> TestScripts["tests/e2e/*.sh<br/>(PR only)"]
```

**Monitored Paths (Push):**
- `**/*.py` - All Python files
- `.github/workflows/e2e_digit_completion.yml` - Workflow file itself

**Additional Monitored Paths (Pull Request):**
- `verl/trainer/config/*.yaml` - Training configuration files
- `tests/e2e/*.sh` - E2E test scripts

**Sources:** [.github/workflows/e2e_digit_completion.yml:3-21]()

### Fire Sampling Workflow Triggers

The fire sampling workflow only monitors the `main` branch:

```mermaid
graph TD
    Push["Push Event"]
    PR["Pull Request Event"]
    
    Push --> MainBranch["main branch only"]
    PR --> MainBranchPR["main branch only"]
    
    MainBranch --> PathFilter
    MainBranchPR --> PathFilter
    
    PathFilter["Path Filters"]
    PathFilter --> PyFiles["**/*.py"]
    PathFilter --> WorkflowFile[".github/workflows/e2e_digit_completion_fire.yml"]
    PathFilter --> TestScripts["tests/e2e/*.sh<br/>(PR only)"]
```

**Monitored Paths (Push):**
- `**/*.py` - All Python files
- `.github/workflows/e2e_digit_completion_fire.yml` - Workflow file itself

**Additional Monitored Paths (Pull Request):**
- `tests/e2e/*.sh` - E2E test scripts

**Sources:** [.github/workflows/e2e_digit_completion_fire.yml:3-18]()

### Trigger Comparison Table

| Aspect | Standard Workflow | Fire Sampling Workflow |
|--------|------------------|------------------------|
| Push Branches | `main`, `v0.2.x` | `main` only |
| PR Branches | `main`, `v0.2.x` | `main` only |
| Python Files | ✓ Monitored | ✓ Monitored |
| Workflow File | ✓ Monitored | ✓ Monitored |
| Config YAML (PR) | ✓ Monitored | ✗ Not monitored |
| Test Scripts (PR) | ✓ Monitored | ✓ Monitored |

**Sources:** [.github/workflows/e2e_digit_completion.yml:3-21](), [.github/workflows/e2e_digit_completion_fire.yml:3-18]()

## Security Configuration

Both workflows implement minimal permission models following security best practices:

```yaml
permissions: 
  contents: read
```

The workflows only request `read` access to repository contents, preventing unauthorized modifications during test execution.

**Sources:** [.github/workflows/e2e_digit_completion.yml:23-25](), [.github/workflows/e2e_digit_completion_fire.yml:20-22]()

## Hardware Requirements

Both workflows execute on the `l20-0` self-hosted runner with the following specifications:

| Resource | Specification |
|----------|--------------|
| Runner Label | `self-hosted, l20-0` |
| GPU Count | 8 |
| GPU Type | L20 |
| Shared Memory | 10GB |
| GPU Access Mode | All GPUs available |

The 8 L20 GPUs provide sufficient compute resources for distributed training validation in the digit completion task, which serves as a lighter-weight alternative to GSM8K testing.

**Sources:** [.github/workflows/e2e_digit_completion.yml:29](), [.github/workflows/e2e_digit_completion_fire.yml:26]()

---

# Page: Megatron E2E Tests

# Megatron E2E Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_gsm8k_megatron.yml](.github/workflows/e2e_gsm8k_megatron.yml)

</details>



## Purpose and Scope

This document covers the end-to-end (E2E) testing workflow for large-scale model training using Megatron-LM integration. The Megatron E2E tests validate that the PURE training system correctly integrates with NVIDIA's Megatron-LM core_r0.11.0 for distributed training of large language models on the GSM8K mathematical reasoning dataset.

The tests specifically cover:
- Deepseek model training with Megatron-LM backend
- Qwen model training with Megatron-LM backend
- Integration of Megatron-LM's tensor and pipeline parallelism features
- Compatibility with the VERL framework on 8 L20 GPUs

For general E2E test architecture, see [4.2](#4.2). For standard GSM8K E2E tests without Megatron, see [4.2.1](#4.2.1). For large-scale training configuration details, see [2.5](#2.5).

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:1-59]()

---

## Workflow Overview

The `e2e_gsm8k_megatron` workflow is a specialized E2E test suite that validates the integration between PURE's training system and NVIDIA's Megatron-LM framework for large-scale model training.

```mermaid
graph TB
    subgraph Trigger["Workflow Triggers"]
        PUSH["Push to main/v0.2.x<br/>Python files changed"]
        PR["Pull Request to main/v0.2.x<br/>Python/YAML/shell changed"]
    end
    
    subgraph Runner["Self-Hosted Infrastructure"]
        L20["l20-0 Runner<br/>8x L20 GPUs"]
        CONTAINER["Container:<br/>verl:vemlp-th2.4.0-cu124-<br/>vllm0.6.3-ray2.10-<br/>te2.0-megatron0.11.0"]
    end
    
    subgraph Tests["Test Execution"]
        SETUP["Setup Steps"]
        DATASET["Dataset Preparation"]
        DEEPSEEK["Deepseek+Megatron Test"]
        QWEN["Qwen+Megatron Test"]
    end
    
    PUSH --> L20
    PR --> L20
    L20 --> CONTAINER
    CONTAINER --> SETUP
    SETUP --> DATASET
    DATASET --> DEEPSEEK
    DEEPSEEK --> QWEN
    
    SETUP -.includes.-> CHECKOUT["actions/checkout@v4.2.2"]
    SETUP -.includes.-> INSTALL["pip install -e .[test]"]
    DATASET -.runs.-> GSM8K_PREP["examples/data_preprocess/gsm8k.py"]
    DEEPSEEK -.runs.-> DS_SCRIPT["tests/e2e/run_deepseek_megatron.sh"]
    QWEN -.runs.-> QW_SCRIPT["tests/e2e/run_qwen_megatron.sh"]
```

**Workflow Characteristics:**
- **Name:** `e2e_gsm8k_megatron`
- **Megatron Version:** core_r0.11.0
- **Runner:** `self-hosted, l20-0`
- **GPU Configuration:** 8x NVIDIA L20 GPUs with 10GB shared memory
- **Test Duration:** Full E2E training validation

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:1-59]()

---

## Container Environment

The Megatron E2E tests run in a specialized Docker container that includes all dependencies for large-scale distributed training.

### Container Specification

```mermaid
graph LR
    subgraph Container["Container Image"]
        IMAGE["whatcanyousee/verl:vemlp-th2.4.0-<br/>cu124-vllm0.6.3-ray2.10-<br/>te2.0-megatron0.11.0-v0.0.5"]
    end
    
    subgraph Components["Key Components"]
        TORCH["PyTorch 2.4.0"]
        CUDA["CUDA 12.4"]
        VLLM["vLLM 0.6.3"]
        RAY["Ray 2.10"]
        TE["Transformer Engine 2.0"]
        MEGATRON["Megatron-LM 0.11.0"]
    end
    
    subgraph Environment["Environment Setup"]
        PROXY["HTTP/HTTPS Proxy"]
        HF["HF_HUB_ENABLE_HF_TRANSFER=1"]
        PYTHONPATH["/opt/nvidia/Megatron-LM"]
    end
    
    IMAGE --> TORCH
    IMAGE --> CUDA
    IMAGE --> VLLM
    IMAGE --> RAY
    IMAGE --> TE
    IMAGE --> MEGATRON
    
    Container --> Environment
```

### Key Environment Variables

| Variable | Value | Purpose |
|----------|-------|---------|
| `HTTP_PROXY` | `${{ secrets.PROXY_HTTP }}` | Corporate proxy for HTTP |
| `HTTPS_PROXY` | `${{ secrets.PROXY_HTTPS }}` | Corporate proxy for HTTPS |
| `NO_PROXY` | `localhost,127.0.0.1` | Proxy bypass for local services |
| `HF_HUB_ENABLE_HF_TRANSFER` | `1` | Enable optimized Hugging Face transfers |
| `PYTHONPATH` | `$PYTHONPATH:/opt/nvidia/Megatron-LM` | Add Megatron-LM to Python path |

### Container Options

The container is configured with:
- **GPU Access:** `--gpus all` - Full access to all 8 L20 GPUs
- **Shared Memory:** `--shm-size=10g` - 10GB shared memory for distributed training

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:31-38](), [.github/workflows/e2e_gsm8k_megatron.yml:53](), [.github/workflows/e2e_gsm8k_megatron.yml:58]()

---

## Test Execution Pipeline

The Megatron E2E test suite follows a structured execution pipeline with setup, data preparation, and model-specific test phases.

```mermaid
graph TD
    subgraph Setup["Setup Phase"]
        CHECKOUT["actions/checkout@11bd71901<br/>fetch-depth: 0"]
        PIP_HF["pip3 install hf_transfer"]
        PIP_VERL["pip3 install -e .[test]"]
    end
    
    subgraph DataPrep["Data Preparation"]
        GSM8K["python3 examples/data_preprocess/gsm8k.py"]
    end
    
    subgraph DeepseekTest["Deepseek Test"]
        DS_STOP["ray stop --force"]
        DS_PATH["export PYTHONPATH=<br/>$PYTHONPATH:/opt/nvidia/Megatron-LM"]
        DS_RUN["bash tests/e2e/run_deepseek_megatron.sh"]
    end
    
    subgraph QwenTest["Qwen Test"]
        QW_STOP["ray stop --force"]
        QW_PATH["export PYTHONPATH=<br/>$PYTHONPATH:/opt/nvidia/Megatron-LM"]
        QW_RUN["bash tests/e2e/run_qwen_megatron.sh"]
    end
    
    CHECKOUT --> PIP_HF
    PIP_HF --> PIP_VERL
    PIP_VERL --> GSM8K
    GSM8K --> DS_STOP
    DS_STOP --> DS_PATH
    DS_PATH --> DS_RUN
    DS_RUN --> QW_STOP
    QW_STOP --> QW_PATH
    QW_PATH --> QW_RUN
```

### Setup Steps

**Step 1: Repository Checkout**
- Uses `actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683` (v4.2.2)
- Fetches full git history with `fetch-depth: 0`

**Step 2: Dependency Installation**
- Installs `hf_transfer` for optimized Hugging Face downloads
- Installs PURE repository with test dependencies: `pip3 install -e .[test]`

**Step 3: Dataset Preparation**
- Runs `examples/data_preprocess/gsm8k.py` to prepare the GSM8K dataset
- Processes dataset for mathematical reasoning training

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:40-49]()

---

## Deepseek Model Tests

The first major test validates training the Deepseek model with Megatron-LM backend.

### Test Configuration

**Test Name:** "Running gsm8k e2e training tests on 8 L20 GPUs with Megatron (Deepseek)"

**Execution Steps:**
1. **Ray Cleanup:** `ray stop --force` - Ensures clean Ray cluster state
2. **Path Configuration:** Sets `PYTHONPATH` to include `/opt/nvidia/Megatron-LM`
3. **Test Execution:** Runs `tests/e2e/run_deepseek_megatron.sh`

### Integration Points

```mermaid
graph LR
    subgraph Script["run_deepseek_megatron.sh"]
        SHELL["Bash Script"]
    end
    
    subgraph MegatronIntegration["Megatron-LM Integration"]
        MEGATRON_PATH["/opt/nvidia/Megatron-LM"]
        TENSOR_PARALLEL["Tensor Parallelism"]
        PIPELINE_PARALLEL["Pipeline Parallelism"]
        DISTRIBUTED["Distributed Training"]
    end
    
    subgraph VERLFramework["VERL Framework"]
        TRAINER["PRMTrainer"]
        CONFIG["Training Configuration"]
        DATA["GSM8K Dataset"]
    end
    
    SHELL --> MEGATRON_PATH
    MEGATRON_PATH --> TENSOR_PARALLEL
    MEGATRON_PATH --> PIPELINE_PARALLEL
    MEGATRON_PATH --> DISTRIBUTED
    
    SHELL --> TRAINER
    TRAINER --> CONFIG
    TRAINER --> DATA
```

**Key Validation Points:**
- Deepseek model initialization with Megatron backend
- Distributed training across 8 L20 GPUs
- Tensor and pipeline parallelism configuration
- Integration with VERL's training loop
- GSM8K dataset processing and training

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:50-54]()

---

## Qwen Model Tests

The second test validates training the Qwen model with Megatron-LM backend.

### Test Configuration

**Test Name:** "Running gsm8k e2e training tests on 8 L20 GPUs with Megatron (Qwen)"

**Execution Steps:**
1. **Ray Cleanup:** `ray stop --force` - Ensures clean Ray cluster state between tests
2. **Path Configuration:** Sets `PYTHONPATH` to include `/opt/nvidia/Megatron-LM`
3. **Test Execution:** Runs `tests/e2e/run_qwen_megatron.sh`

### Model-Specific Testing

```mermaid
graph TD
    subgraph Models["Model Coverage"]
        DEEPSEEK["Deepseek Model<br/>run_deepseek_megatron.sh"]
        QWEN["Qwen Model<br/>run_qwen_megatron.sh"]
    end
    
    subgraph CommonInfra["Shared Infrastructure"]
        MEGATRON["Megatron-LM core_r0.11.0"]
        RAY_CLUSTER["Ray Cluster<br/>8 L20 GPUs"]
        GSM8K_DATA["GSM8K Dataset"]
    end
    
    subgraph Validation["Validation Criteria"]
        INIT["Model Initialization"]
        PARALLEL["Parallelism Strategy"]
        TRAINING["Training Convergence"]
        CHECKPOINT["Checkpoint Saving"]
    end
    
    DEEPSEEK --> MEGATRON
    QWEN --> MEGATRON
    MEGATRON --> RAY_CLUSTER
    RAY_CLUSTER --> GSM8K_DATA
    
    DEEPSEEK --> INIT
    QWEN --> INIT
    INIT --> PARALLEL
    PARALLEL --> TRAINING
    TRAINING --> CHECKPOINT
```

**Key Differences from Deepseek Test:**
- Uses Qwen-specific model architecture
- May have different tokenization requirements
- Validates Megatron compatibility across multiple model families
- Ensures VERL framework model-agnostic design

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:55-59]()

---

## Trigger Conditions

The workflow is triggered by specific file changes to ensure relevant testing without unnecessary runs.

### Trigger Configuration

```mermaid
graph TD
    subgraph Events["GitHub Events"]
        PUSH["Push Event"]
        PR["Pull Request Event"]
    end
    
    subgraph Branches["Target Branches"]
        MAIN["main"]
        V02X["v0.2.x"]
    end
    
    subgraph PathFilters["Path Filters"]
        PY["**/*.py<br/>All Python files"]
        WORKFLOW[".github/workflows/<br/>e2e_gsm8k_megatron.yml"]
        YAML["verl/trainer/config/*.yaml<br/>Only for PR"]
        SHELL["tests/e2e/*.sh<br/>Only for PR"]
    end
    
    PUSH --> MAIN
    PUSH --> V02X
    PR --> MAIN
    PR --> V02X
    
    PUSH --> PY
    PUSH --> WORKFLOW
    
    PR --> PY
    PR --> YAML
    PR --> WORKFLOW
    PR --> SHELL
```

### Push Event Triggers

**Branches:** `main`, `v0.2.x`

**Path Filters:**
- `**/*.py` - Any Python file changes
- `.github/workflows/e2e_gsm8k_megatron.yml` - Workflow file itself

### Pull Request Triggers

**Branches:** `main`, `v0.2.x`

**Path Filters:**
- `**/*.py` - Any Python file changes
- `verl/trainer/config/*.yaml` - Training configuration changes
- `.github/workflows/e2e_gsm8k_megatron.yml` - Workflow file itself
- `tests/e2e/*.sh` - E2E test script changes

### Permissions

The workflow operates with minimal permissions:
- **Contents:** `read` - Only read access to repository contents

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:4-27]()

---

## Test Matrix Summary

The Megatron E2E test suite provides comprehensive validation of large-scale training capabilities.

| Test Aspect | Configuration | Validation |
|-------------|---------------|------------|
| **Models** | Deepseek, Qwen | Multi-architecture support |
| **Backend** | Megatron-LM 0.11.0 | Large-scale training framework |
| **Hardware** | 8x L20 GPUs | Distributed training capability |
| **Dataset** | GSM8K | Mathematical reasoning |
| **Parallelism** | Tensor + Pipeline | Megatron-LM features |
| **Container** | Custom VERL+Megatron image | Complete environment |
| **Ray Version** | 2.10 | Distributed coordination |
| **PyTorch** | 2.4.0 with CUDA 12.4 | GPU acceleration |

### Related Test Workflows

- **Standard GSM8K Tests:** [4.2.1](#4.2.1) - 9 configurations without Megatron
- **SFT Tests:** [4.2.2](#4.2.2) - Supervised fine-tuning validation
- **Infrastructure:** [5.1](#5.1) - Hardware configuration details
- **Container Details:** [5.2](#5.2) - Docker environment specifications

**Sources:** [.github/workflows/e2e_gsm8k_megatron.yml:1-59]()

---

# Page: Component & Unit Tests

# Component & Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dataset.yml](.github/workflows/dataset.yml)
- [.github/workflows/model.yml](.github/workflows/model.yml)
- [.github/workflows/ray_test.yml](.github/workflows/ray_test.yml)
- [.github/workflows/sandbox.yml](.github/workflows/sandbox.yml)
- [.github/workflows/vllm.yml](.github/workflows/vllm.yml)

</details>



## Purpose and Scope

This document describes the unit and integration tests that validate individual components of the PURE repository. These tests focus on verifying isolated functionality of specific subsystems including datasets, distributed computing with Ray, model compatibility, inference engines, and experimental features.

For comprehensive end-to-end training validation across complete pipelines, see [End-to-End Training Tests](#4.2). For code quality and security checks, see [Quality Assurance & Security](#4.4).

## Overview

The component test suite consists of five primary workflows that validate critical subsystems independently before they are integrated into complete training pipelines. These tests run on self-hosted GPU infrastructure and target specific functionality areas:

| Workflow | Primary Target | Hardware | Key Validations |
|----------|---------------|----------|-----------------|
| `dataset.yml` | Data preparation & Ray basics | `gpu` runner | Dataset loading, preprocessing, basic Ray operations |
| `model.yml` | Model architecture & compatibility | `l20-1` (8x L20) | rmpad operations, flash_attn versions, Ulysses sequence parallelism |
| `ray_test.yml` | Distributed computing | `l20-0` (8x L20) | Ray multi-GPU coordination, worker management |
| `vllm.yml` | Inference engine | `l20-0` (8x L20) | vLLM HF loader, SPMD, generation quality |
| `sandbox.yml` | Experimental features | `l20-0` (8x L20) | Prototype features, vLLM 0.5.4 compatibility |

Sources: [.github/workflows/dataset.yml](), [.github/workflows/model.yml](), [.github/workflows/ray_test.yml](), [.github/workflows/vllm.yml](), [.github/workflows/sandbox.yml]()

## Test Architecture

The component testing architecture follows a layered validation strategy where foundational components (datasets, Ray) are tested first, followed by model-level components, and finally inference engines:

```mermaid
graph TD
    subgraph "Test Workflows"
        DATASET["dataset.yml"]
        MODEL["model.yml"]
        RAY["ray_test.yml"]
        VLLM["vllm.yml"]
        SANDBOX["sandbox.yml"]
    end
    
    subgraph "Test Targets"
        VERL_TESTS["tests/verl/*"]
        RAY_TESTS["tests/ray/*"]
        MODEL_TESTS["tests/model/*"]
        CKPT_TESTS["tests/checkpoint/*"]
        ROLLOUT_TESTS["tests/rollout/*"]
        GEN_TESTS["tests/generation/*"]
        SANDBOX_TESTS["tests/sandbox/*"]
    end
    
    subgraph "Code Components"
        VERL_DATA["verl-data repository<br/>Dataset artifacts"]
        TRANSFORMER["Model architectures<br/>rmpad, flash_attn"]
        ULYSSES["Ulysses SP<br/>Sequence parallelism"]
        FSDP["FSDP checkpointing"]
        VLLM_LOADER["vLLM HF loader"]
        VLLM_SPMD["vLLM SPMD"]
        QWEN_GEN["QWen generation"]
    end
    
    DATASET --> VERL_TESTS
    DATASET --> RAY_TESTS
    RAY --> RAY_TESTS
    MODEL --> MODEL_TESTS
    MODEL --> CKPT_TESTS
    VLLM --> ROLLOUT_TESTS
    VLLM --> GEN_TESTS
    SANDBOX --> SANDBOX_TESTS
    
    VERL_TESTS --> VERL_DATA
    RAY_TESTS -.validates.-> RAY_TESTS
    MODEL_TESTS --> TRANSFORMER
    MODEL_TESTS --> ULYSSES
    CKPT_TESTS --> FSDP
    ROLLOUT_TESTS --> VLLM_LOADER
    ROLLOUT_TESTS --> VLLM_SPMD
    GEN_TESTS --> QWEN_GEN
```

Sources: [.github/workflows/dataset.yml:36-42](), [.github/workflows/model.yml:44-73](), [.github/workflows/ray_test.yml:45-48](), [.github/workflows/vllm.yml:46-59](), [.github/workflows/sandbox.yml:45-48]()

## Hardware Allocation and Execution Environment

Component tests are distributed across three self-hosted runner pools based on their GPU requirements and isolation needs:

```mermaid
graph TB
    subgraph "Runner Pool: gpu"
        GPU_RUNNER["self-hosted, gpu<br/>Basic GPU capability"]
    end
    
    subgraph "Runner Pool: l20-0"
        L20_0["self-hosted, l20-0<br/>8x L20 GPUs<br/>10GB shared memory"]
    end
    
    subgraph "Runner Pool: l20-1"
        L20_1["self-hosted, l20-1<br/>8x L20 GPUs<br/>10GB shared memory"]
    end
    
    subgraph "Lightweight Tests"
        DATASET_W["dataset.yml<br/>pytest -s -x tests/verl<br/>pytest -s -x test_rvdz.py"]
    end
    
    subgraph "Multi-GPU Ray Tests"
        RAY_W["ray_test.yml<br/>8 GPU coordination<br/>pytest -s -x tests/ray"]
        VLLM_W["vllm.yml<br/>torchrun --nproc_per_node=8<br/>4 GPUs for SPMD"]
        SANDBOX_W["sandbox.yml<br/>8 GPU experimental<br/>vLLM 0.5.4"]
    end
    
    subgraph "Model Compatibility Tests"
        MODEL_W["model.yml<br/>torchrun --nproc_per_node=8<br/>Flash Attn 2.5.8 + latest<br/>Transformers 4.45-4.48 + latest"]
    end
    
    GPU_RUNNER --> DATASET_W
    L20_0 --> RAY_W
    L20_0 --> VLLM_W
    L20_0 --> SANDBOX_W
    L20_1 --> MODEL_W
```

All L20-based tests run in the `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` container with full GPU access and 10GB shared memory. Environment variables include proxy configuration and `HF_HUB_ENABLE_HF_TRANSFER=1` for optimized model downloads.

Sources: [.github/workflows/dataset.yml:27](), [.github/workflows/model.yml:27-35](), [.github/workflows/ray_test.yml:27-35](), [.github/workflows/vllm.yml:28-36](), [.github/workflows/sandbox.yml:27-35]()

## Test Workflow Details

### Dataset and Basic Ray Tests

The `dataset.yml` workflow validates dataset preparation and basic Ray functionality without requiring extensive GPU resources. It runs on the general `gpu` runner pool:

```mermaid
graph LR
    CHECKOUT["actions/checkout@v4.2.2"]
    INSTALL["pip install -e .[test]"]
    CLONE["Clone verl-data<br/>~/verl-data"]
    VERL_TEST["pytest -s -x tests/verl"]
    RAY_CUPY["pytest -s -x test_rvdz.py<br/>Ray with CuPy"]
    
    CHECKOUT --> INSTALL
    INSTALL --> CLONE
    CLONE --> VERL_TEST
    VERL_TEST --> RAY_CUPY
```

**Key Validations:**
- Dataset loading from `~/verl-data` repository ([.github/workflows/dataset.yml:37]())
- Data preprocessing functionality in `tests/verl` ([.github/workflows/dataset.yml:38]())
- Ray distributed computing basics with CuPy in `tests/ray/test_rvdz.py` ([.github/workflows/dataset.yml:42]())

Sources: [.github/workflows/dataset.yml:26-43]()

### Model Compatibility Tests

The `model.yml` workflow performs comprehensive validation of model architectures across multiple library versions. This is the most thorough compatibility test suite in the repository:

```mermaid
graph TD
    BASE["Setup: Install repository<br/>pip3 install -e .[test]"]
    
    FLASH_258["Test: flash_attn 2.5.8<br/>pytest -s tests/model/test_transformer.py"]
    FLASH_LATEST["Test: Latest flash_attn<br/>pip3 install --upgrade flash_attn<br/>pytest -s tests/model/test_transformer.py"]
    
    FSDP_TEST["Test: FSDP Checkpointing<br/>torchrun --nproc_per_node=8<br/>tests/checkpoint/test_fsdp_ckpt.py"]
    
    ULYSSES_LATEST["Test: Ulysses + latest transformers<br/>torchrun --nproc_per_node=8<br/>pytest tests/model/test_transformers_ulysses.py"]
    ULYSSES_448["Test: Ulysses + transformers 4.48.0"]
    ULYSSES_447["Test: Ulysses + transformers 4.47.0"]
    ULYSSES_446["Test: Ulysses + transformers 4.46.0"]
    ULYSSES_445["Test: Ulysses + transformers 4.45.0"]
    
    BASE --> FLASH_258
    FLASH_258 --> FLASH_LATEST
    FLASH_LATEST --> FSDP_TEST
    FSDP_TEST --> ULYSSES_LATEST
    ULYSSES_LATEST --> ULYSSES_448
    ULYSSES_448 --> ULYSSES_447
    ULYSSES_447 --> ULYSSES_446
    ULYSSES_446 --> ULYSSES_445
```

This workflow validates:
- **rmpad operations**: Core model functionality with both flash_attn 2.5.8 and latest versions ([.github/workflows/model.yml:44-50]())
- **FSDP checkpointing**: Distributed checkpoint save/load with 8 GPUs ([.github/workflows/model.yml:51-54]())
- **Ulysses sequence parallelism**: Compatibility across 5 transformers versions (latest, 4.48.0, 4.47.0, 4.46.0, 4.45.0) ([.github/workflows/model.yml:55-73]())

The extensive transformers version testing ensures backward compatibility as new versions are released.

Sources: [.github/workflows/model.yml:40-73]()

### Ray Distributed Computing Tests

The `ray_test.yml` workflow validates Ray's multi-GPU coordination capabilities on 8 L20 GPUs:

```mermaid
graph LR
    SETUP["Setup<br/>pip install hf_transfer<br/>pip install -e .[test]<br/>pip install --upgrade ray>=2.40.0"]
    
    RAY_TESTS["Execute Ray Tests<br/>cd tests/ray<br/>pytest -s -x --ignore=test_check_worker_alive.py<br/>--ignore=test_rvdz.py ."]
    
    SETUP --> RAY_TESTS
```

The workflow explicitly excludes `test_check_worker_alive.py` and `test_rvdz.py` (which runs in dataset tests) and focuses on 8-GPU coordination scenarios ([.github/workflows/ray_test.yml:48]()).

Sources: [.github/workflows/ray_test.yml:40-48]()

### vLLM Integration Tests

The `vllm.yml` workflow validates the vLLM inference engine in multiple configurations:

```mermaid
graph TD
    SETUP["Setup: vLLM 0.5.4<br/>pip3 install vllm==0.5.4"]
    
    HF_LOADER["Test: vLLM HF Loader<br/>torchrun --nproc_per_node=8<br/>pytest -s test_vllm_hf_loader.py"]
    
    UPGRADE["Upgrade: Latest vLLM<br/>pip3 install --upgrade vllm"]
    
    SPMD["Test: vLLM SPMD<br/>torchrun --nproc_per_node=4<br/>pytest -s test_vllm_spmd.py"]
    
    QWEN_GEN["Test: QWen 0.5B Generation<br/>bash ./run_gen_qwen05.sh 4<br/>Output: ~/data/gen/qwen_05_gen_test.parquet"]
    
    SETUP --> HF_LOADER
    HF_LOADER --> UPGRADE
    UPGRADE --> SPMD
    SPMD --> QWEN_GEN
```

**Test Phases:**
1. **HF Loader validation**: Tests vLLM 0.5.4 with Hugging Face model loading using 8 GPUs ([.github/workflows/vllm.yml:44-49]())
2. **SPMD validation**: Tests latest vLLM's SPMD (Single Program Multiple Data) functionality with 4 GPUs ([.github/workflows/vllm.yml:50-54]())
3. **Generation quality**: Validates QWen 0.5B model generation and output format ([.github/workflows/vllm.yml:55-59]())

The generated parquet file is cleaned up after validation to conserve storage.

Sources: [.github/workflows/vllm.yml:40-59]()

### Sandbox Tests

The `sandbox.yml` workflow provides an isolated environment for experimental features:

```mermaid
graph LR
    SETUP["Setup<br/>pip3 install -e .[test,prime]<br/>pip3 install vllm==0.5.4"]
    
    SANDBOX["Execute Sandbox Tests<br/>cd tests/sandbox<br/>pytest -s -x ."]
    
    SETUP --> SANDBOX
```

This workflow installs the `prime` extra dependencies and uses vLLM 0.5.4 specifically for compatibility testing of experimental features ([.github/workflows/sandbox.yml:40-48]()).

Sources: [.github/workflows/sandbox.yml:40-48]()

## Trigger Conditions and Code Coverage

All component test workflows share consistent trigger conditions to ensure comprehensive validation:

| Workflow | Triggers | Path Filters |
|----------|----------|--------------|
| `dataset.yml` | Push/PR to `main`, `v0.2.x` | `**/*.py`, workflow file |
| `model.yml` | Push/PR to `main`, `v0.2.x` | `**/*.py`, workflow file |
| `ray_test.yml` | Push/PR to `main`, `v0.2.x` | `**/*.py`, workflow file |
| `vllm.yml` | Push/PR to `main`, `v0.2.x` | `**/*.py`, workflow file, `verl/trainer/config/*.yaml` |
| `sandbox.yml` | Push/PR to `main`, `v0.2.x` | `**/*.py`, workflow file |

The `vllm.yml` workflow uniquely monitors configuration files in `verl/trainer/config/*.yaml` since inference configuration changes can impact vLLM behavior ([.github/workflows/vllm.yml:19]()).

Sources: [.github/workflows/dataset.yml:3-19](), [.github/workflows/model.yml:3-19](), [.github/workflows/ray_test.yml:3-19](), [.github/workflows/vllm.yml:3-20](), [.github/workflows/sandbox.yml:3-19]()

## Common Testing Patterns

### Pytest Execution

All workflows use pytest with consistent flags:
- `-s`: Disable output capture for real-time logging
- `-x`: Stop on first failure for fast feedback

Example: `pytest -s -x tests/verl` ([.github/workflows/dataset.yml:38]())

### Multi-GPU Execution with torchrun

Tests requiring GPU distribution use `torchrun` for process spawning:
```bash
torchrun --standalone --nnodes=1 --nproc_per_node=8 $(which pytest) -s test_file.py
```

The `--standalone` flag indicates single-node execution, and `--nproc_per_node` controls GPU parallelism ([.github/workflows/vllm.yml:49](), [.github/workflows/model.yml:54]()).

### Version Testing Strategy

The `model.yml` workflow demonstrates the repository's commitment to backward compatibility by testing against multiple library versions sequentially. This pattern catches regressions when upgrading dependencies ([.github/workflows/model.yml:55-73]()).

### Container Environment Consistency

Four of five workflows use the same base container image (`verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3`), ensuring consistent testing environments across different component tests. Only `dataset.yml` runs directly on the host to validate basic setup scenarios ([.github/workflows/dataset.yml:27]()).

Sources: [.github/workflows/model.yml:34](), [.github/workflows/ray_test.yml:34](), [.github/workflows/vllm.yml:35](), [.github/workflows/sandbox.yml:34]()

## Integration with CI/CD Pipeline

Component tests serve as validation gates between basic quality checks and comprehensive E2E tests:

```mermaid
graph TB
    PRE["Pre-Commit Checks<br/>yapf_format.yml<br/>sanity.yml<br/>secrets_scan.yml"]
    
    COMP["Component Tests"]
    
    E2E["E2E Training Tests<br/>e2e_sft.yml<br/>e2e_gsm8k.yml<br/>e2e_megatron.yml"]
    
    subgraph COMP_DETAIL["Component Test Suite"]
        DATASET_C["dataset.yml"]
        RAY_C["ray_test.yml"]
        MODEL_C["model.yml"]
        VLLM_C["vllm.yml"]
        SANDBOX_C["sandbox.yml"]
    end
    
    PRE --> DATASET_C
    DATASET_C --> RAY_C
    RAY_C --> MODEL_C
    MODEL_C --> VLLM_C
    VLLM_C --> SANDBOX_C
    SANDBOX_C --> E2E
```

Component tests validate that individual subsystems function correctly before they are composed into complete training pipelines. This layered approach reduces debugging time by isolating failures to specific components.

Sources: [.github/workflows/dataset.yml](), [.github/workflows/model.yml](), [.github/workflows/ray_test.yml](), [.github/workflows/vllm.yml](), [.github/workflows/sandbox.yml]()

---

For detailed documentation of each component test category, see:
- [Dataset & Ray Tests](#4.3.1)
- [Model Compatibility Tests](#4.3.2)
- [vLLM Integration Tests](#4.3.3)
- [Sandbox Tests](#4.3.4)

---

# Page: Dataset & Ray Tests

# Dataset & Ray Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dataset.yml](.github/workflows/dataset.yml)
- [.github/workflows/ray_test.yml](.github/workflows/ray_test.yml)

</details>



## Purpose and Scope

This document covers the component-level unit tests that validate dataset preparation and Ray distributed computing functionality. These tests run as part of the CI/CD pipeline to ensure data processing correctness and distributed execution reliability before proceeding to end-to-end training tests.

The dataset tests validate data loading, preprocessing, and formatting in the `tests/verl` directory. The Ray tests verify distributed computing primitives, GPU communication, and worker management in the `tests/ray` directory.

For information about end-to-end training tests that use these validated components, see [End-to-End Training Tests](#4.2). For other component tests including model compatibility and vLLM integration, see [Model Compatibility Tests](#4.3.2) and [vLLM Integration Tests](#4.3.3).

## Test Architecture Overview

The dataset and Ray tests operate at different levels of the testing hierarchy, validating foundational components before E2E tests run:

```mermaid
graph TB
    subgraph "Pre-Commit Validation"
        FORMAT["Code Format<br/>yapf_format.yml"]
        SANITY["Sanity Tests<br/>sanity.yml"]
    end
    
    subgraph "Component Unit Tests"
        DATASET_WF["Dataset Tests<br/>.github/workflows/dataset.yml"]
        RAY_WF["Ray Tests<br/>.github/workflows/ray_test.yml"]
    end
    
    subgraph "Test Targets"
        VERL_TESTS["tests/verl/<br/>Dataset loading & formatting"]
        RAY_RVDZ["tests/ray/test_rvdz.py<br/>CuPy-based validation"]
        RAY_MULTI["tests/ray/<br/>8-GPU distributed tests"]
    end
    
    subgraph "E2E Tests"
        E2E_GSM8K["GSM8K E2E Tests"]
        E2E_SFT["SFT E2E Tests"]
    end
    
    FORMAT --> SANITY
    SANITY --> DATASET_WF
    SANITY --> RAY_WF
    
    DATASET_WF --> VERL_TESTS
    DATASET_WF --> RAY_RVDZ
    RAY_WF --> RAY_MULTI
    
    VERL_TESTS --> E2E_GSM8K
    RAY_MULTI --> E2E_GSM8K
    RAY_MULTI --> E2E_SFT
```

**Dataset Tests Workflow Execution Flow**

Sources: [.github/workflows/dataset.yml:1-43]()

The dataset and Ray tests serve as gatekeepers for the CI/CD pipeline, ensuring basic functionality before expensive E2E tests execute.

## Dataset Tests

### Overview

Dataset tests validate the data loading and preprocessing pipeline used throughout the training system. These tests ensure that datasets are correctly formatted for PRM training, supervised fine-tuning, and reinforcement learning workflows.

```mermaid
graph LR
    subgraph "Workflow Trigger"
        PUSH["Push/PR to main or v0.2.x<br/>*.py files changed"]
    end
    
    subgraph "Test Execution"
        CLONE["Clone verl-data repo<br/>~/verl-data"]
        INSTALL["pip install -e .[test]"]
        PYTEST_VERL["pytest -s -x tests/verl"]
        PYTEST_RVDZ["pytest -s -x test_rvdz.py"]
    end
    
    subgraph "Test Environment"
        RUNNER["self-hosted GPU runner"]
        NATIVE["Native environment<br/>no container"]
    end
    
    PUSH --> CLONE
    CLONE --> INSTALL
    INSTALL --> PYTEST_VERL
    PYTEST_VERL --> PYTEST_RVDZ
    
    RUNNER -.runs on.-> INSTALL
    NATIVE -.environment.-> INSTALL
```

**Dataset Test Workflow Structure**

Sources: [.github/workflows/dataset.yml:25-43]()

### Workflow Configuration

The dataset test workflow is defined in `.github/workflows/dataset.yml` with the following characteristics:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| **Workflow Name** | `dataset` | Identifies the workflow in GitHub Actions |
| **Trigger Branches** | `main`, `v0.2.x` | Validates changes to release branches |
| **Trigger Paths** | `**/*.py`, `.github/workflows/dataset.yml` | Runs only when Python code or workflow changes |
| **Runner** | `[self-hosted, gpu]` | Requires GPU-enabled runner |
| **Container** | None | Runs in native environment |
| **Permissions** | `contents: read` | Read-only access for security |

Sources: [.github/workflows/dataset.yml:1-27]()

### Test Execution Steps

The workflow executes tests in two phases:

**Phase 1: Dataset Validation**

1. **Repository checkout** - Uses `actions/checkout@v4.2.2` with full history (`fetch-depth: 0`)
2. **Dependency installation** - Runs `pip install -e .[test] --user` to install the repository with test dependencies
3. **Data repository setup** - Clones `https://github.com/eric-haibin-lin/verl-data` to `~/verl-data` if not already present
4. **Dataset tests** - Executes `pytest -s -x tests/verl` to validate dataset loading and preprocessing

Sources: [.github/workflows/dataset.yml:29-38]()

**Phase 2: Ray RVDZ Test**

After dataset validation, the workflow runs a CuPy-based Ray test:

1. Changes to `tests/ray` directory
2. Executes `pytest -s -x test_rvdz.py` to validate Ray distributed computing with CuPy

This test is currently run on the GPU runner but includes a note that it should be moved to L20 runners when the Dockerfile is ready.

Sources: [.github/workflows/dataset.yml:39-42]()

### Pytest Flags

Both test phases use the following pytest flags:

- `-s` - Disables output capture, showing print statements and logs
- `-x` - Stops on first test failure (fail-fast mode)

These flags ensure quick feedback during development and make debugging easier when tests fail.

## Ray Tests

### Overview

Ray tests validate the distributed computing infrastructure that enables multi-GPU training. These tests verify GPU communication, worker management, and distributed primitives required for large-scale training workflows.

```mermaid
graph TB
    subgraph "Workflow Configuration"
        TRIGGER["Push/PR to main or v0.2.x<br/>*.py or ray_test.yml changed"]
        RUNNER["self-hosted l20-0<br/>8x L20 GPUs"]
        CONTAINER["verlai/verl container<br/>PyTorch 2.4.0, CUDA 12.4<br/>vLLM 0.6.3, Ray 2.10"]
    end
    
    subgraph "Environment Setup"
        PROXY["Proxy configuration<br/>HTTP_PROXY, HTTPS_PROXY"]
        HF_TRANSFER["HF_HUB_ENABLE_HF_TRANSFER=1"]
        INSTALL["Install dependencies<br/>hf_transfer, repo, ray>=2.40.0"]
    end
    
    subgraph "Test Execution"
        CD["cd tests/ray"]
        PYTEST["pytest -s -x<br/>--ignore=test_check_worker_alive.py<br/>--ignore=test_rvdz.py"]
    end
    
    subgraph "Tests Included"
        GPU8["8-GPU distributed tests"]
        WORKER["Worker management tests"]
        COMM["GPU communication tests"]
    end
    
    TRIGGER --> RUNNER
    RUNNER --> CONTAINER
    CONTAINER --> PROXY
    PROXY --> HF_TRANSFER
    HF_TRANSFER --> INSTALL
    INSTALL --> CD
    CD --> PYTEST
    PYTEST --> GPU8
    PYTEST --> WORKER
    PYTEST --> COMM
```

**Ray Test Workflow Architecture**

Sources: [.github/workflows/ray_test.yml:1-49]()

### Workflow Configuration

The Ray test workflow requires a more sophisticated environment than dataset tests:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| **Workflow Name** | `ray` | Identifies the workflow in GitHub Actions |
| **Trigger Branches** | `main`, `v0.2.x` | Validates changes to release branches |
| **Trigger Paths** | `**/*.py`, `.github/workflows/ray_test.yml` | Runs only when Python code or workflow changes |
| **Runner** | `[self-hosted, l20-0]` | Requires specific L20 GPU pool with 8 GPUs |
| **Container** | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` | Full ML stack with Ray 2.10 |
| **Container Options** | `--gpus all --shm-size=10g` | All GPUs accessible, 10GB shared memory |
| **Permissions** | `contents: read` | Read-only access for security |

Sources: [.github/workflows/ray_test.yml:1-35]()

### Environment Variables

The Ray tests require specific environment configuration for external service access:

```mermaid
graph LR
    subgraph "Network Configuration"
        HTTP["HTTP_PROXY"]
        HTTPS["HTTPS_PROXY"]
        NO["NO_PROXY<br/>localhost,127.0.0.1"]
    end
    
    subgraph "Hugging Face Optimization"
        HF_TRANSFER["HF_HUB_ENABLE_HF_TRANSFER=1<br/>Fast model downloads"]
    end
    
    HTTP --> HF_TRANSFER
    HTTPS --> HF_TRANSFER
    NO --> HF_TRANSFER
```

**Environment Variable Configuration**

Sources: [.github/workflows/ray_test.yml:28-32]()

The proxy configuration is stored as GitHub secrets (`PROXY_HTTP`, `PROXY_HTTPS`) and enables access to external services like Hugging Face Hub from behind corporate networks.

### Test Execution Steps

The Ray workflow follows this execution sequence:

1. **Repository checkout** - Uses `actions/checkout@v4.2.2` with full history
2. **Dependency installation**:
   - Installs `hf_transfer` for optimized Hugging Face downloads
   - Installs repository with test dependencies: `pip install -e .[test]`
   - Upgrades Ray: `pip install --upgrade "ray>=2.40.0"`
3. **Test execution**:
   - Changes to `tests/ray` directory
   - Runs `pytest -s -x --ignore=test_check_worker_alive.py --ignore=test_rvdz.py .`

Sources: [.github/workflows/ray_test.yml:36-48]()

### Test Exclusions

The Ray workflow explicitly excludes two test files:

| Excluded File | Reason |
|--------------|--------|
| `test_check_worker_alive.py` | Worker lifecycle test, run separately or under different conditions |
| `test_rvdz.py` | CuPy-based test already run in dataset workflow |

This separation allows the Ray workflow to focus on multi-GPU distributed tests that require the full 8-GPU L20 environment.

Sources: [.github/workflows/ray_test.yml:45-48]()

## Test Environment Comparison

The dataset and Ray tests use different execution environments suited to their validation requirements:

| Aspect | Dataset Tests | Ray Tests |
|--------|--------------|-----------|
| **Runner** | `[self-hosted, gpu]` | `[self-hosted, l20-0]` |
| **GPU Count** | Not specified (likely 1-2) | 8x L20 GPUs |
| **Container** | None (native) | `verlai/verl` with full ML stack |
| **Shared Memory** | Default | 10GB |
| **Proxy Config** | Not configured | HTTP/HTTPS proxy via secrets |
| **HF Transfer** | Not enabled | Enabled (`HF_HUB_ENABLE_HF_TRANSFER=1`) |
| **Ray Version** | Pre-installed | Upgraded to >=2.40.0 |
| **Test Scope** | Data loading, basic Ray | Multi-GPU distributed operations |
| **Test Directory** | `tests/verl` + single Ray test | `tests/ray` (excluding 2 files) |

Sources: [.github/workflows/dataset.yml:27-42](), [.github/workflows/ray_test.yml:27-48]()

The dataset tests run in a lightweight native environment for quick validation, while Ray tests require a containerized environment with multiple GPUs to properly test distributed computing primitives.

## CI/CD Pipeline Integration

The dataset and Ray tests integrate into the broader CI/CD pipeline as validation gates:

```mermaid
graph TB
    subgraph "Code Changes"
        COMMIT["Python code modified<br/>Push or PR"]
    end
    
    subgraph "Pre-Flight Checks"
        FORMAT["yapf_format.yml<br/>Code formatting"]
        SANITY["sanity.yml<br/>Basic sanity tests"]
    end
    
    subgraph "Component Tests"
        DATASET["dataset.yml<br/>tests/verl/<br/>test_rvdz.py"]
        RAY["ray_test.yml<br/>tests/ray/<br/>8-GPU validation"]
        MODEL["model.yml<br/>Model compatibility"]
        VLLM["vllm.yml<br/>Inference tests"]
    end
    
    subgraph "Integration Tests"
        SFT_E2E["e2e_sft.yml<br/>8 L20 GPUs"]
        GSM8K_E2E["e2e_gsm8k.yml<br/>9 configurations"]
        LORA_E2E["e2e_lora.yml<br/>PEFT validation"]
    end
    
    COMMIT --> FORMAT
    FORMAT --> SANITY
    SANITY --> DATASET
    SANITY --> RAY
    SANITY --> MODEL
    SANITY --> VLLM
    
    DATASET --> SFT_E2E
    RAY --> SFT_E2E
    RAY --> GSM8K_E2E
    MODEL --> GSM8K_E2E
    VLLM --> GSM8K_E2E
    
    DATASET --> LORA_E2E
    RAY --> LORA_E2E
```

**CI/CD Testing Flow with Dataset and Ray Tests**

Sources: [.github/workflows/dataset.yml:1-43](), [.github/workflows/ray_test.yml:1-49]()

The dataset and Ray tests must pass before expensive E2E tests execute, preventing wasted compute resources on runs that would fail due to basic component issues.

## Test Data Requirements

The dataset tests depend on an external data repository:

```mermaid
graph LR
    subgraph "Test Execution"
        CHECK["Check for ~/verl-data"]
        CLONE["git clone --depth 1<br/>eric-haibin-lin/verl-data"]
        USE["pytest -s -x tests/verl<br/>Uses data from ~/verl-data"]
    end
    
    CHECK -->|"not exists"| CLONE
    CHECK -->|"exists"| USE
    CLONE --> USE
```

**Dataset Repository Management**

Sources: [.github/workflows/dataset.yml:37-38]()

The workflow clones the `verl-data` repository with `--depth 1` (shallow clone) to minimize clone time. Once cloned, the data persists on the self-hosted runner for subsequent test runs, avoiding repeated clones.

## Key Testing Patterns

Both workflows follow consistent patterns that ensure reliable validation:

**Fail-Fast Execution**

Both workflows use `pytest -s -x` flags:
- Tests stop at first failure (`-x`)
- Output is not captured (`-s`), enabling real-time debugging
- Reduces wasted compute on cascading failures

Sources: [.github/workflows/dataset.yml:38,42](), [.github/workflows/ray_test.yml:48]()

**Branch Protection**

Both workflows trigger on the same branches:
- `main` - Primary development branch
- `v0.2.x` - Release maintenance branch

This ensures consistent validation across development and release workflows.

Sources: [.github/workflows/dataset.yml:7-9,14-16](), [.github/workflows/ray_test.yml:7-9,14-16]()

**Path-Based Triggering**

Both workflows trigger only when relevant files change:
- Any Python file (`**/*.py`)
- The workflow definition itself

This selective triggering reduces unnecessary test runs while ensuring comprehensive validation when code changes.

Sources: [.github/workflows/dataset.yml:10-19](), [.github/workflows/ray_test.yml:10-19]()

## Summary

The dataset and Ray tests provide foundational validation for the PURE training system:

- **Dataset tests** validate data loading and preprocessing in `tests/verl`, running in a lightweight native environment
- **Ray tests** validate distributed computing with 8 GPUs in `tests/ray`, running in a full containerized ML stack
- Both tests use fail-fast execution (`pytest -s -x`) for quick feedback
- Tests serve as gates before expensive E2E training tests execute
- The `test_rvdz.py` Ray test runs in the dataset workflow due to environment constraints, with a note to migrate it to L20 runners

These tests ensure that data pipelines and distributed computing infrastructure are functioning correctly before the system attempts multi-hour training runs.

Sources: [.github/workflows/dataset.yml:1-43](), [.github/workflows/ray_test.yml:1-49]()

---

# Page: Model Compatibility Tests

# Model Compatibility Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/model.yml](.github/workflows/model.yml)

</details>



## Purpose and Scope

This document describes the model compatibility testing workflow that validates the PURE system's compatibility with multiple versions of critical dependencies, particularly `transformers` and `flash_attn` libraries. The workflow ensures that the codebase remains functional across a range of library versions, including both specific pinned versions and the latest releases.

For information about other component tests, see [Dataset & Ray Tests](#4.3.1) and [vLLM Integration Tests](#4.3.3). For E2E training tests that validate complete pipelines, see [End-to-End Training Tests](#4.2).

**Sources:** [.github/workflows/model.yml:1-74]()

---

## Workflow Overview

The model compatibility tests are implemented in the `model_rmpad` workflow, which runs on self-hosted L20 GPU runners. The workflow is triggered on push or pull request to `main` or `v0.2.x` branches when Python files or the workflow file itself are modified.

```mermaid
graph TB
    Trigger["Workflow Trigger<br/>(model.yml)"]
    Setup["Environment Setup<br/>verlai/verl container<br/>8x L20 GPUs"]
    
    RmpadFA258["rmpad Tests<br/>flash_attn 2.5.8"]
    RmpadLatest["rmpad Tests<br/>latest flash_attn"]
    FSDP["FSDP Checkpoint Test<br/>8 GPUs distributed"]
    
    UlyssesLatest["Ulysses Tests<br/>latest transformers"]
    Ulysses448["Ulysses Tests<br/>transformers 4.48.0"]
    Ulysses447["Ulysses Tests<br/>transformers 4.47.0"]
    Ulysses446["Ulysses Tests<br/>transformers 4.46.0"]
    Ulysses445["Ulysses Tests<br/>transformers 4.45.0"]
    
    Trigger --> Setup
    Setup --> RmpadFA258
    RmpadFA258 --> RmpadLatest
    RmpadLatest --> FSDP
    FSDP --> UlyssesLatest
    UlyssesLatest --> Ulysses448
    Ulysses448 --> Ulysses447
    Ulysses447 --> Ulysses446
    Ulysses446 --> Ulysses445
```

**Workflow Structure: Sequential execution of compatibility tests across library versions**

**Sources:** [.github/workflows/model.yml:25-74]()

---

## Test Environment Configuration

The workflow runs in a containerized environment with specific resource allocations and network configurations:

| Configuration | Value |
|--------------|-------|
| Runner | `self-hosted, l20-1` |
| Container Image | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` |
| GPU Access | All GPUs available (`--gpus all`) |
| Shared Memory | 10GB (`--shm-size=10g`) |
| Network | HTTP/HTTPS proxy enabled with `NO_PROXY` for localhost |
| HF Transfer | Enabled (`HF_HUB_ENABLE_HF_TRANSFER: 1`) |

**Sources:** [.github/workflows/model.yml:27-35]()

---

## Test Stages

### Stage 1: Repository Installation and Base Setup

The workflow begins by checking out the repository and installing the current version with test dependencies, then upgrading to the latest `transformers` library:

```mermaid
graph LR
    Checkout["actions/checkout@v4.2.2<br/>fetch-depth: 0"]
    Install["pip install -e .[test]"]
    Upgrade["pip install --upgrade<br/>transformers"]
    
    Checkout --> Install
    Install --> Upgrade
```

**Installation Steps: Preparing the environment for compatibility testing**

**Sources:** [.github/workflows/model.yml:37-43]()

### Stage 2: RMPad Model Tests with Flash Attention

The workflow tests the `rmpad` (remove padding) model implementation across different versions of the `flash_attn` library:

```mermaid
graph TD
    BaseFA["Test with flash_attn 2.5.8<br/>pytest tests/model/test_transformer.py"]
    UpgradeFA["Upgrade to latest flash_attn<br/>pip install --upgrade flash_attn"]
    LatestFA["Test with latest flash_attn<br/>pytest tests/model/test_transformer.py"]
    
    BaseFA --> UpgradeFA
    UpgradeFA --> LatestFA
```

**Flash Attention Compatibility Matrix: Testing rmpad with pinned and latest versions**

| Test Phase | flash_attn Version | Test File |
|------------|-------------------|-----------|
| Phase 1 | 2.5.8 (base container version) | `tests/model/test_transformer.py` |
| Phase 2 | Latest (upgraded) | `tests/model/test_transformer.py` |

**Sources:** [.github/workflows/model.yml:44-50]()

### Stage 3: FSDP Checkpoint Tests

After validating flash attention compatibility, the workflow tests Fully Sharded Data Parallel (FSDP) checkpoint functionality using distributed execution across 8 GPUs:

```mermaid
graph LR
    HFTransfer["Install hf_transfer<br/>pip install hf_transfer"]
    TorchRun["torchrun --nproc_per_node=8<br/>tests/checkpoint/test_fsdp_ckpt.py"]
    
    HFTransfer --> TorchRun
```

**FSDP Checkpoint Test: Distributed execution with 8 processes**

**Sources:** [.github/workflows/model.yml:51-54]()

### Stage 4: Transformers Ulysses Sequence Parallelism Tests

The most comprehensive test stage validates Ulysses sequence parallelism implementation across five different versions of the `transformers` library:

```mermaid
graph TB
    Latest["transformers: latest<br/>torchrun -m pytest<br/>test_transformers_ulysses.py"]
    
    V448["transformers: 4.48.0<br/>torchrun -m pytest<br/>test_transformers_ulysses.py"]
    
    V447["transformers: 4.47.0<br/>torchrun -m pytest<br/>test_transformers_ulysses.py"]
    
    V446["transformers: 4.46.0<br/>torchrun -m pytest<br/>test_transformers_ulysses.py"]
    
    V445["transformers: 4.45.0<br/>torchrun -m pytest<br/>test_transformers_ulysses.py"]
    
    Latest --> V448
    V448 --> V447
    V447 --> V446
    V446 --> V445
```

**Ulysses Test Version Matrix: Sequential validation across transformers releases**

All Ulysses tests execute with distributed configuration:
- Command: `torchrun --nproc_per_node=8 -m pytest tests/model/test_transformers_ulysses.py`
- Processes: 8 (one per GPU)
- Test File: `tests/model/test_transformers_ulysses.py`

**Sources:** [.github/workflows/model.yml:55-73]()

---

## Version Compatibility Matrix

The following table summarizes all library versions tested in this workflow:

| Component | Versions Tested | Installation Method |
|-----------|----------------|---------------------|
| `flash_attn` | 2.5.8 (base), latest | `pip install --upgrade flash_attn --no-build-isolation` |
| `transformers` | latest, 4.48.0, 4.47.0, 4.46.0, 4.45.0 | `pip install transformers==<version>` |
| `hf_transfer` | latest | `pip install hf_transfer` (for FSDP tests) |

This matrix ensures backward compatibility with at least 5 recent versions of `transformers` and validates both pinned and latest versions of `flash_attn`.

**Sources:** [.github/workflows/model.yml:40-73]()

---

## Test Execution Details

### Test File Mapping

The workflow executes three distinct test files, each validating different aspects of model compatibility:

```mermaid
graph TB
    TestSuite["Model Compatibility Test Suite"]
    
    Transformer["tests/model/test_transformer.py<br/>rmpad model implementation<br/>flash_attn compatibility"]
    
    FSDP["tests/checkpoint/test_fsdp_ckpt.py<br/>FSDP checkpointing<br/>distributed 8-GPU execution"]
    
    Ulysses["tests/model/test_transformers_ulysses.py<br/>Ulysses sequence parallelism<br/>transformers compatibility"]
    
    TestSuite --> Transformer
    TestSuite --> FSDP
    TestSuite --> Ulysses
```

**Test File Organization: Three specialized test modules for different compatibility aspects**

### Distributed Execution Pattern

Both FSDP and Ulysses tests use PyTorch distributed execution:

| Test | Execution Command | Parallelism Level |
|------|------------------|-------------------|
| rmpad tests | `pytest -s tests/model/test_transformer.py` | Single-process (GPU selection handled by pytest) |
| FSDP checkpoint | `torchrun --nproc_per_node=8 tests/checkpoint/test_fsdp_ckpt.py` | 8 processes across 8 GPUs |
| Ulysses tests | `torchrun --nproc_per_node=8 -m pytest tests/model/test_transformers_ulysses.py` | 8 processes across 8 GPUs |

**Sources:** [.github/workflows/model.yml:44-73]()

---

## Trigger Conditions

The workflow is triggered under the following conditions:

```mermaid
graph LR
    PushMain["Push to main branch"]
    PushV02["Push to v0.2.x branch"]
    PRMain["Pull Request to main"]
    PRV02["Pull Request to v0.2.x"]
    
    PathPy["Modified Path:<br/>**/*.py"]
    PathWorkflow["Modified Path:<br/>model.yml"]
    
    PushMain --> PathPy
    PushMain --> PathWorkflow
    PushV02 --> PathPy
    PushV02 --> PathWorkflow
    PRMain --> PathPy
    PRMain --> PathWorkflow
    PRV02 --> PathPy
    PRV02 --> PathWorkflow
```

**Workflow Trigger Logic: Activates on Python file or workflow changes to protected branches**

The workflow only runs when Python files (`**/*.py`) or the workflow file itself (`.github/workflows/model.yml`) are modified, preventing unnecessary test runs for documentation or configuration-only changes.

**Sources:** [.github/workflows/model.yml:3-19]()

---

## Security Considerations

The workflow operates with read-only content permissions:

```yaml
permissions: 
  contents: read
```

This follows the principle of least privilege, ensuring the workflow cannot modify repository content even if compromised.

**Sources:** [.github/workflows/model.yml:21-23]()

---

## Integration with CI/CD Pipeline

The model compatibility tests fit into the broader CI/CD testing hierarchy as component-level tests:

```mermaid
graph TB
    PreCommit["Pre-Commit Checks<br/>sanity.yml, yapf_format.yml"]
    
    Component["Component Tests<br/>model.yml (THIS PAGE)<br/>dataset.yml<br/>ray_test.yml<br/>vllm.yml"]
    
    E2E["E2E Tests<br/>e2e_gsm8k.yml<br/>e2e_sft.yml<br/>e2e_lora.yml"]
    
    PreCommit --> Component
    Component --> E2E
```

**Testing Hierarchy Position: Component tests validate individual subsystems before E2E validation**

Model compatibility tests run after pre-commit checks but before comprehensive E2E training tests, ensuring that model implementations work correctly with various library versions before validating complete training pipelines.

**Sources:** [.github/workflows/model.yml:1-74]()

---

# Page: vLLM Integration Tests

# vLLM Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/vllm.yml](.github/workflows/vllm.yml)

</details>



## Purpose and Scope

This document covers the vLLM integration test suite, which validates the integration between the VERL framework and the vLLM inference engine. The tests verify HuggingFace model loading, SPMD (Single Program Multiple Data) functionality, and generation capabilities across multiple GPUs. These tests are executed as part of the CI/CD pipeline to ensure compatibility between VERL and both specific (v0.5.4) and latest versions of vLLM.

For E2E training workflows that use vLLM as part of the actor rollout phase, see [End-to-End Training Tests](#4.2). For model compatibility tests that check flash_attn and transformers versions, see [Model Compatibility Tests](#4.3.2).

## Workflow Architecture

The vLLM integration tests are defined in the `vllm` workflow, which runs on self-hosted L20 GPU infrastructure. The workflow executes three distinct test categories in sequence: HuggingFace loader validation, SPMD functionality testing, and generation testing.

```mermaid
graph TD
    Trigger["Workflow Trigger<br/>Push/PR to main or v0.2.x<br/>Python file changes"]
    Setup["Environment Setup<br/>verlai/verl container<br/>8 L20 GPUs<br/>10GB shared memory"]
    Install["Dependency Installation<br/>hf_transfer<br/>verl[test]<br/>vllm==0.5.4"]
    
    HF_Test["HF Loader Tests<br/>test_vllm_hf_loader.py<br/>8 GPUs"]
    Upgrade["vLLM Upgrade<br/>pip3 install --upgrade vllm"]
    SPMD_Test["SPMD Tests<br/>test_vllm_spmd.py<br/>4 GPUs"]
    Gen_Test["Generation Test<br/>run_gen_qwen05.sh<br/>QWen 0.5B on 4 GPUs"]
    
    Trigger --> Setup
    Setup --> Install
    Install --> HF_Test
    HF_Test --> Upgrade
    Upgrade --> SPMD_Test
    SPMD_Test --> Gen_Test
```

**Workflow Execution Sequence**

| Step | Description | GPUs | vLLM Version |
|------|-------------|------|--------------|
| 1 | HF Loader Tests | 8 | 0.5.4 |
| 2 | SPMD Tests | 4 | Latest |
| 3 | Generation Tests | 4 | Latest |

Sources: [.github/workflows/vllm.yml:1-60]()

## Test Components

### HuggingFace Loader Tests

The HuggingFace loader tests validate that vLLM can correctly load models using the HuggingFace model loader mechanism. These tests run on 8 L20 GPUs using `torchrun` with tensor parallelism.

```mermaid
graph LR
    subgraph "HF Loader Test Execution"
        TorchRun["torchrun<br/>--standalone<br/>--nnodes=1<br/>--nproc_per_node=8"]
        Pytest["pytest -s<br/>test_vllm_hf_loader.py"]
        TestFile["tests/rollout/<br/>test_vllm_hf_loader.py"]
    end
    
    subgraph "Test Environment"
        vLLM054["vLLM 0.5.4"]
        GPUs["8 L20 GPUs"]
        Container["verlai/verl container<br/>CUDA 12.4<br/>PyTorch 2.4.0"]
    end
    
    TorchRun --> Pytest
    Pytest --> TestFile
    vLLM054 -.version.-> TestFile
    GPUs -.hardware.-> TorchRun
    Container -.environment.-> TorchRun
```

The test execution command:
```bash
torchrun --standalone --nnodes=1 --nproc_per_node=8 $(which pytest) -s test_vllm_hf_loader.py
```

This test validates:
- Multi-GPU model loading from HuggingFace Hub
- Tensor parallelism across 8 GPUs
- Model initialization and weight distribution
- Inference compatibility with VERL's actor rollout system

Sources: [.github/workflows/vllm.yml:46-49]()

### SPMD Functionality Tests

SPMD (Single Program Multiple Data) tests validate vLLM's distributed inference capabilities with the latest vLLM version. These tests use 4 GPUs and verify that the same program can be executed across multiple data-parallel processes.

```mermaid
graph TD
    UpgradeStep["pip3 install --upgrade vllm<br/>Install Latest Version"]
    
    subgraph "SPMD Test Execution"
        TorchRun4["torchrun<br/>--standalone<br/>--nnodes=1<br/>--nproc_per_node=4"]
        PytestSPMD["pytest -s<br/>test_vllm_spmd.py"]
        SPMDFile["tests/rollout/<br/>test_vllm_spmd.py"]
    end
    
    subgraph "Test Validation"
        ParallelInf["Parallel Inference<br/>Across 4 GPUs"]
        DataSync["Data Synchronization<br/>Verification"]
        OutputConsist["Output Consistency<br/>Checks"]
    end
    
    UpgradeStep --> TorchRun4
    TorchRun4 --> PytestSPMD
    PytestSPMD --> SPMDFile
    SPMDFile --> ParallelInf
    SPMDFile --> DataSync
    SPMDFile --> OutputConsist
```

The SPMD test is executed after upgrading to the latest vLLM version to ensure compatibility with cutting-edge vLLM features:

```bash
pip3 install --upgrade vllm
torchrun --standalone --nnodes=1 --nproc_per_node=4 $(which pytest) -s test_vllm_spmd.py
```

This test validates:
- Distributed inference coordination across 4 GPUs
- SPMD execution model compatibility
- Communication and synchronization between processes
- Forward compatibility with latest vLLM releases

Sources: [.github/workflows/vllm.yml:50-54]()

### Generation Tests

The generation test validates end-to-end text generation using the QWen 0.5B model. This test produces actual generation output and saves it to a parquet file, which is then cleaned up after validation.

```mermaid
graph LR
    subgraph "Generation Test Flow"
        GenScript["run_gen_qwen05.sh<br/>Generation Script"]
        NumGPU["Argument: 4<br/>Number of GPUs"]
        Output["Output File<br/>~/data/gen/<br/>qwen_05_gen_test.parquet"]
    end
    
    subgraph "Test Execution"
        QWen["QWen 0.5B Model<br/>Text Generation"]
        Validate["Output Validation<br/>Parquet Format"]
        Cleanup["Cleanup<br/>rm output file"]
    end
    
    GenScript --> NumGPU
    GenScript --> QWen
    QWen --> Output
    Output --> Validate
    Validate --> Cleanup
```

The generation test command:
```bash
bash ./run_gen_qwen05.sh 4 $HOME/data/gen/qwen_05_gen_test.parquet
rm -rf $HOME/data/gen/qwen_05_gen_test.parquet
```

This test validates:
- Full generation pipeline with QWen 0.5B model
- Multi-GPU generation on 4 GPUs
- Parquet output format compatibility
- Generation quality and format correctness

**Generation Script Parameters**

| Parameter | Value | Description |
|-----------|-------|-------------|
| GPU Count | 4 | Number of GPUs for distributed generation |
| Output Path | `~/data/gen/qwen_05_gen_test.parquet` | Parquet file for generated text |

Sources: [.github/workflows/vllm.yml:55-59]()

## Execution Environment

The vLLM tests execute in a specialized container environment with comprehensive ML stack integration and GPU access.

```mermaid
graph TB
    subgraph "Hardware Layer"
        Runner["Self-Hosted Runner<br/>l20-0"]
        GPUs["8x L20 GPUs<br/>--gpus all"]
        SHM["Shared Memory<br/>10GB<br/>--shm-size=10g"]
    end
    
    subgraph "Container Environment"
        Image["verlai/verl:vemlp-th2.4.0-cu124-<br/>vllm0.6.3-ray2.10-te1.7-v0.0.3"]
        PyTorch["PyTorch 2.4.0"]
        CUDA["CUDA 12.4"]
        vLLMBase["vLLM 0.6.3<br/>Base Version"]
        Ray["Ray 2.10"]
        TE["Transformer Engine 1.7"]
    end
    
    subgraph "Network Configuration"
        Proxy["Corporate Proxy<br/>HTTP_PROXY<br/>HTTPS_PROXY"]
        NoProxy["NO_PROXY<br/>localhost,127.0.0.1"]
        HFTransfer["HF_HUB_ENABLE_HF_TRANSFER=1<br/>Fast Model Downloads"]
    end
    
    subgraph "Test Dependencies"
        HFT["hf_transfer<br/>pip3 install"]
        VERLTest["verl[test]<br/>pip3 install -e ."]
        vLLM054["vLLM 0.5.4<br/>pip3 install"]
        vLLMLatest["Latest vLLM<br/>pip3 install --upgrade"]
    end
    
    Runner --> GPUs
    Runner --> SHM
    Runner --> Image
    Image --> PyTorch
    Image --> CUDA
    Image --> vLLMBase
    Image --> Ray
    Image --> TE
    
    Proxy -.configures.-> Runner
    NoProxy -.configures.-> Runner
    HFTransfer -.enables.-> Runner
    
    HFT --> VERLTest
    VERLTest --> vLLM054
    vLLM054 --> vLLMLatest
```

**Environment Variables**

| Variable | Value | Purpose |
|----------|-------|---------|
| `HTTP_PROXY` | `${{ secrets.PROXY_HTTP }}` | Corporate HTTP proxy |
| `HTTPS_PROXY` | `${{ secrets.PROXY_HTTPS }}` | Corporate HTTPS proxy |
| `NO_PROXY` | `localhost,127.0.0.1` | Proxy exclusion list |
| `HF_HUB_ENABLE_HF_TRANSFER` | `1` | Enable fast HuggingFace downloads |

**Container Specifications**

| Component | Version/Value |
|-----------|---------------|
| Base Image | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` |
| GPU Access | All GPUs (`--gpus all`) |
| Shared Memory | 10GB (`--shm-size=10g`) |
| PyTorch | 2.4.0 |
| CUDA | 12.4 |
| vLLM (Base) | 0.6.3 |
| Ray | 2.10 |
| Transformer Engine | 1.7 |

Sources: [.github/workflows/vllm.yml:28-36]()

## Version Testing Strategy

The vLLM test workflow implements a dual-version testing strategy to ensure both stability and forward compatibility with vLLM development.

```mermaid
graph TD
    subgraph "Phase 1: Stable Version Testing"
        Install054["Install vLLM 0.5.4<br/>pip3 install vllm==0.5.4"]
        HFLoader["HF Loader Tests<br/>8 GPUs<br/>test_vllm_hf_loader.py"]
    end
    
    subgraph "Phase 2: Latest Version Testing"
        Upgrade["Upgrade to Latest<br/>pip3 install --upgrade vllm"]
        SPMDTest["SPMD Tests<br/>4 GPUs<br/>test_vllm_spmd.py"]
        GenTest["Generation Tests<br/>4 GPUs<br/>run_gen_qwen05.sh"]
    end
    
    subgraph "Testing Rationale"
        Stable["Stable Version<br/>Known compatibility<br/>Regression detection"]
        Latest["Latest Version<br/>Forward compatibility<br/>New feature validation"]
    end
    
    Install054 --> HFLoader
    HFLoader --> Upgrade
    Upgrade --> SPMDTest
    SPMDTest --> GenTest
    
    Install054 -.validates.-> Stable
    Upgrade -.validates.-> Latest
```

**Version Testing Matrix**

| Test Phase | vLLM Version | Tests Executed | GPU Count | Purpose |
|------------|--------------|----------------|-----------|---------|
| Phase 1 | 0.5.4 (Stable) | `test_vllm_hf_loader.py` | 8 | Validate stable HF loader functionality |
| Phase 2 | Latest (Rolling) | `test_vllm_spmd.py` | 4 | Validate SPMD with latest features |
| Phase 2 | Latest (Rolling) | `run_gen_qwen05.sh` | 4 | Validate generation with latest version |

**Testing Philosophy**

The dual-version approach provides:

1. **Regression Detection**: Testing against vLLM 0.5.4 ensures that known-good functionality remains stable
2. **Forward Compatibility**: Testing against the latest vLLM version catches breaking changes early
3. **Feature Validation**: Latest version testing validates new vLLM features that may benefit VERL
4. **Incremental Risk**: HF loader tests run on stable version first before upgrading, reducing risk of cascading failures

Sources: [.github/workflows/vllm.yml:41-54]()

## Trigger Conditions

The vLLM test workflow is triggered automatically under specific conditions to balance test coverage with resource utilization.

```mermaid
graph TD
    subgraph "Trigger Events"
        PushMain["Push to main"]
        PushV02["Push to v0.2.x"]
        PRMain["Pull Request to main"]
        PRV02["Pull Request to v0.2.x"]
    end
    
    subgraph "Path Filters"
        PythonFiles["**/*.py<br/>Any Python file change"]
        WorkflowFile["vllm.yml<br/>Workflow definition change"]
        ConfigYAML["verl/trainer/config/*.yaml<br/>Configuration changes<br/>(PR only)"]
    end
    
    subgraph "Execution Decision"
        Match["Path Match?"]
        RunTests["Execute vLLM Tests"]
        Skip["Skip Tests"]
    end
    
    PushMain --> Match
    PushV02 --> Match
    PRMain --> Match
    PRV02 --> Match
    
    PythonFiles -.filters.-> Match
    WorkflowFile -.filters.-> Match
    ConfigYAML -.filters PR only.-> Match
    
    Match -->|Yes| RunTests
    Match -->|No| Skip
```

**Trigger Configuration**

| Event Type | Branches | Path Filters |
|------------|----------|--------------|
| Push | `main`, `v0.2.x` | `**/*.py`, `.github/workflows/vllm.yml` |
| Pull Request | `main`, `v0.2.x` | `**/*.py`, `verl/trainer/config/*.yaml`, `.github/workflows/vllm.yml` |

The path-based filtering ensures that vLLM tests only run when relevant code changes occur, conserving GPU resources while maintaining comprehensive coverage for vLLM-related modifications.

Sources: [.github/workflows/vllm.yml:3-20]()

## Test File Locations

The vLLM integration tests are organized in the repository's test directory structure:

| Test Type | File Path | Description |
|-----------|-----------|-------------|
| HF Loader | `tests/rollout/test_vllm_hf_loader.py` | HuggingFace model loader validation |
| SPMD | `tests/rollout/test_vllm_spmd.py` | SPMD distributed inference tests |
| Generation Script | `tests/generation/run_gen_qwen05.sh` | QWen 0.5B generation test script |

All test files use `pytest` as the test framework with `torchrun` for distributed execution. The `-s` flag enables output capture during test execution for debugging purposes.

Sources: [.github/workflows/vllm.yml:48-58]()

---

# Page: Sandbox Tests

# Sandbox Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sandbox.yml](.github/workflows/sandbox.yml)

</details>



## Purpose and Scope

The Sandbox Tests provide an isolated testing environment for experimental features and development validation within the PURE repository. Unlike the structured E2E tests that validate specific training configurations (see [GSM8K E2E Tests](#4.2.1) and [SFT & LoRA E2E Tests](#4.2.2)), sandbox tests offer a flexible testing space for:

- Experimental features under development
- Rapid prototyping validation
- Integration tests that don't fit into other test categories
- Development-stage code validation before formal E2E integration

These tests run on the same infrastructure as other component tests (see [Component & Unit Tests](#4.3)) but with a more flexible test discovery mechanism that automatically executes all test files in the `tests/sandbox/` directory.

Sources: [.github/workflows/sandbox.yml:1-49]()

## Workflow Architecture

The sandbox testing system is implemented as a GitHub Actions workflow that executes on self-hosted hardware with GPU access.

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to main/v0.2.x<br/>(Python file changes)"]
        PR["Pull Request to main/v0.2.x<br/>(Python file changes)"]
    end
    
    subgraph "Workflow Execution"
        Runner["Self-Hosted Runner<br/>l20-0<br/>(8x L20 GPUs)"]
        Container["verlai/verl Container<br/>vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3"]
    end
    
    subgraph "Environment Setup"
        Proxy["HTTP/HTTPS Proxy<br/>NO_PROXY config"]
        HFTransfer["HF_HUB_ENABLE_HF_TRANSFER=1"]
        GPUAccess["--gpus all<br/>--shm-size=10g"]
    end
    
    subgraph "Installation Steps"
        Checkout["Checkout Repository<br/>actions/checkout@v4.2.2<br/>fetch-depth: 0"]
        InstallDeps["Install Dependencies<br/>hf_transfer<br/>.[test,prime]<br/>vllm==0.5.4"]
    end
    
    subgraph "Test Execution"
        PyTest["pytest -s -x .<br/>in tests/sandbox/"]
        TestDiscovery["Automatic Test Discovery<br/>(all test_*.py files)"]
    end
    
    Push --> Runner
    PR --> Runner
    Runner --> Container
    Container --> Proxy
    Container --> HFTransfer
    Container --> GPUAccess
    
    GPUAccess --> Checkout
    Checkout --> InstallDeps
    InstallDeps --> PyTest
    PyTest --> TestDiscovery
```

**Workflow Execution Flow**: The sandbox workflow triggers on Python file changes to main or v0.2.x branches, executes on the l20-0 self-hosted runner with 8 L20 GPUs, uses the verlai/verl container image, and runs pytest with automatic test discovery in the sandbox directory.

Sources: [.github/workflows/sandbox.yml:1-49]()

## Trigger Conditions

The sandbox workflow activates based on specific file changes and branch targets:

| Trigger Type | Branch | Path Filters |
|-------------|--------|--------------|
| `push` | `main`, `v0.2.x` | `**/*.py`, `.github/workflows/sandbox.yml` |
| `pull_request` | `main`, `v0.2.x` | `**/*.py`, `.github/workflows/sandbox.yml` |

**Key Characteristics:**
- **File Pattern**: Monitors all Python files throughout the repository (`**/*.py`)
- **Workflow Self-Monitoring**: Triggers when the workflow file itself changes
- **Branch Restriction**: Only main development branches, not feature branches
- **Permissions**: Read-only content access (`contents: read`)

This configuration ensures sandbox tests run frequently during active development while maintaining security boundaries.

Sources: [.github/workflows/sandbox.yml:3-23]()

## Execution Environment

The sandbox tests execute in a controlled environment with specific configurations for reproducibility and GPU access.

```mermaid
graph LR
    subgraph "Container Image"
        BaseImage["verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3"]
    end
    
    subgraph "Container Options"
        GPUs["--gpus all<br/>(8x L20 GPU access)"]
        SHM["--shm-size=10g<br/>(Shared memory)"]
    end
    
    subgraph "Environment Variables"
        HTTPProxy["HTTP_PROXY<br/>(from secrets.PROXY_HTTP)"]
        HTTPSProxy["HTTPS_PROXY<br/>(from secrets.PROXY_HTTPS)"]
        NoProxy["NO_PROXY<br/>localhost,127.0.0.1"]
        HFTransfer["HF_HUB_ENABLE_HF_TRANSFER<br/>1"]
    end
    
    subgraph "Runner Infrastructure"
        RunnerLabel["self-hosted, l20-0"]
        Hardware["8x NVIDIA L20 GPUs"]
    end
    
    RunnerLabel --> Hardware
    Hardware --> BaseImage
    BaseImage --> GPUs
    BaseImage --> SHM
    
    HTTPProxy --> BaseImage
    HTTPSProxy --> BaseImage
    NoProxy --> BaseImage
    HFTransfer --> BaseImage
```

**Environment Specifications Table:**

| Component | Configuration | Purpose |
|-----------|--------------|---------|
| **Runner** | `self-hosted, l20-0` | Dedicated GPU hardware pool |
| **GPUs** | 8x NVIDIA L20 | Full GPU access for testing |
| **Container Image** | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` | PyTorch 2.4.0, CUDA 12.4, vLLM 0.6.3, Ray 2.10, TE 1.7 |
| **Shared Memory** | 10GB | Enables multi-process GPU operations |
| **Proxy Config** | HTTP/HTTPS via secrets | Corporate network traversal |
| **HF Transfer** | Enabled (`HF_HUB_ENABLE_HF_TRANSFER=1`) | Optimized Hugging Face downloads |
| **Local Access** | `NO_PROXY: localhost,127.0.0.1` | Bypass proxy for local connections |

Sources: [.github/workflows/sandbox.yml:27-35]()

## Installation and Dependency Management

The sandbox environment requires specific dependencies beyond the base container image:

```mermaid
graph TD
    subgraph "Checkout Phase"
        CheckoutAction["actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683"]
        FetchDepth["fetch-depth: 0<br/>(complete git history)"]
    end
    
    subgraph "Installation Phase"
        HFTransferPkg["pip3 install hf_transfer"]
        PureRepo["pip3 install -e .[test,prime]"]
        VLLMOverride["pip3 install vllm==0.5.4"]
    end
    
    subgraph "Installed Components"
        TestDeps["Test Dependencies<br/>(pytest, etc.)"]
        PrimeDeps["Prime Dependencies<br/>(experimental features)"]
        HFTransferLib["hf_transfer library"]
        VLLMVersion["vLLM 0.5.4<br/>(downgrade from 0.6.3)"]
    end
    
    CheckoutAction --> FetchDepth
    FetchDepth --> HFTransferPkg
    HFTransferPkg --> HFTransferLib
    HFTransferPkg --> PureRepo
    
    PureRepo --> TestDeps
    PureRepo --> PrimeDeps
    PureRepo --> VLLMOverride
    VLLMOverride --> VLLMVersion
```

**Installation Steps:**

1. **Repository Checkout** [.github/workflows/sandbox.yml:37-39]()
   - Uses `actions/checkout@v4.2.2` with SHA pinning for security
   - Fetches complete git history (`fetch-depth: 0`) for version detection

2. **Dependency Installation** [.github/workflows/sandbox.yml:40-44]()
   - **`hf_transfer`**: Optimized Hugging Face Hub transfer library (matches `HF_HUB_ENABLE_HF_TRANSFER=1`)
   - **`-e .[test,prime]`**: Editable install with `test` and `prime` extras for experimental features
   - **`vllm==0.5.4`**: Specific vLLM version override (downgrades from container's 0.6.3)

**vLLM Version Note**: The explicit installation of `vllm==0.5.4` overrides the container's vLLM 0.6.3, suggesting compatibility requirements or specific feature testing needs for sandbox environments.

Sources: [.github/workflows/sandbox.yml:40-44]()

## Test Execution

The sandbox tests use pytest for automatic test discovery and execution:

```mermaid
graph LR
    subgraph "Test Directory"
        SandboxDir["tests/sandbox/"]
        TestFiles["test_*.py files<br/>(pytest discovery)"]
    end
    
    subgraph "PyTest Execution"
        PyTestCmd["pytest -s -x ."]
        FlagS["-s<br/>No capture output<br/>(show prints)"]
        FlagX["-x<br/>Stop on first failure"]
        Discovery[".<br/>(current directory)"]
    end
    
    subgraph "Execution Behavior"
        NoCapture["stdout/stderr visible<br/>in real-time"]
        FailFast["Immediate failure<br/>on first error"]
        AllTests["Run all discovered<br/>test_*.py files"]
    end
    
    SandboxDir --> TestFiles
    TestFiles --> PyTestCmd
    PyTestCmd --> FlagS
    PyTestCmd --> FlagX
    PyTestCmd --> Discovery
    
    FlagS --> NoCapture
    FlagX --> FailFast
    Discovery --> AllTests
```

**Test Execution Command:**

```bash
cd tests/sandbox
pytest -s -x .
```

**PyTest Flag Meanings:**

| Flag | Meaning | Purpose |
|------|---------|---------|
| `-s` | `--capture=no` | Disables output capturing; prints appear in real-time for debugging |
| `-x` | `--exitfirst` | Stops execution on first test failure for faster feedback |
| `.` | Current directory | Discovers all `test_*.py` files in `tests/sandbox/` |

**Test Discovery Pattern**: PyTest automatically discovers and executes all files matching the pattern `test_*.py` in the sandbox directory, enabling flexible addition of experimental tests without workflow modifications.

Sources: [.github/workflows/sandbox.yml:45-48]()

## Sandbox Tests vs. Other Test Types

The following table clarifies how sandbox tests differ from other testing workflows in the PURE repository:

| Test Type | Hardware | Purpose | Configuration | Workflow File |
|-----------|----------|---------|---------------|---------------|
| **Sandbox Tests** | 8x L20 GPUs (l20-0) | Experimental features, flexible testing | Automatic discovery in `tests/sandbox/` | `sandbox.yml` |
| **GSM8K E2E** | 8x L20 GPUs (l20-0/l20-1) | Validate 9 training configurations | Specific config files for each test | `e2e_gsm8k.yml` |
| **SFT E2E** | 8x L20 GPUs (l20-0) | Supervised fine-tuning pipeline | Fixed SFT configurations | `e2e_sft.yml` |
| **LoRA E2E** | 8x L20 GPUs (l20-0) | Parameter-efficient training | PEFT/LoRA specific configs | `e2e_lora.yml` |
| **vLLM Tests** | 8x L20 GPUs (l20-0) | Inference engine validation | HF loader, SPMD tests | `vllm.yml` |
| **Model Tests** | 8x L20 GPUs (l20-0) | Compatibility across versions | Multiple transformers/flash_attn versions | `model.yml` |

**Key Distinctions:**
- **Flexibility**: Sandbox tests use automatic test discovery, while E2E tests have explicit configurations
- **Scope**: Sandbox validates experimental code; E2E tests validate production training pipelines
- **vLLM Version**: Sandbox uses vLLM 0.5.4 (downgraded), while other tests use container's 0.6.3
- **Fail-Fast**: Sandbox stops on first failure (`-x`), optimizing for rapid development feedback

For comprehensive E2E validation, see [End-to-End Training Tests](#4.2). For component-specific testing, see [Component & Unit Tests](#4.3).

Sources: [.github/workflows/sandbox.yml:1-49]()

## Integration with CI/CD Pipeline

```mermaid
graph TB
    subgraph "Pre-Commit Checks"
        Format["Code Formatting<br/>yapf_format.yml"]
        Sanity["Sanity Tests<br/>sanity.yml"]
    end
    
    subgraph "Component Tests"
        Dataset["Dataset Tests<br/>dataset.yml"]
        Ray["Ray Tests<br/>ray_test.yml"]
        Model["Model Tests<br/>model.yml"]
        VLLM["vLLM Tests<br/>vllm.yml"]
        Sandbox["Sandbox Tests<br/>sandbox.yml"]
    end
    
    subgraph "E2E Tests"
        GSM8K["GSM8K E2E<br/>e2e_gsm8k.yml"]
        SFT["SFT E2E<br/>e2e_sft.yml"]
        LoRA["LoRA E2E<br/>e2e_lora.yml"]
    end
    
    Format --> Sanity
    Sanity --> Dataset
    Dataset --> Ray
    Ray --> Model
    Model --> VLLM
    VLLM --> Sandbox
    
    Sandbox -.experimental.-> GSM8K
    Sandbox -.experimental.-> SFT
    Sandbox -.experimental.-> LoRA
```

**Pipeline Position**: Sandbox tests execute after core component tests (Dataset, Ray, Model, vLLM) but conceptually represent a parallel experimental track. Features validated in sandbox may later integrate into formal E2E test suites.

**Development Workflow:**
1. Develop experimental feature
2. Add test to `tests/sandbox/test_feature.py`
3. Sandbox workflow automatically discovers and runs test on PR
4. Upon stabilization, migrate test to appropriate E2E workflow

This architecture enables rapid iteration on new features while maintaining comprehensive validation coverage.

Sources: [.github/workflows/sandbox.yml:1-49]()

---

# Page: Quality Assurance & Security

# Quality Assurance & Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sanity.yml](.github/workflows/sanity.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/secrets_scan.yml](.github/workflows/secrets_scan.yml)
- [.github/workflows/yapf_format.yml](.github/workflows/yapf_format.yml)

</details>



## Purpose and Scope

This document covers the quality assurance and security infrastructure of the PURE repository, including code formatting standards, sanity testing, secret scanning, and supply chain security monitoring. These workflows run as pre-commit checks and continuous monitoring to maintain code quality and security posture.

For information about E2E training validation, see [End-to-End Training Tests](#4.2). For unit and integration testing, see [Component & Unit Tests](#4.3).

---

## Code Quality Workflows

The repository implements automated code quality checks through GitHub Actions workflows that validate formatting standards and perform sanity testing on every push and pull request.

### YAPF Code Formatting

The `yapf_format.yml` workflow enforces consistent Python code formatting using YAPF (Yet Another Python Formatter) with a custom style configuration.

**Workflow Configuration:**
- **Trigger**: Push/PR to `main` or `v0.2.x` branches when `**/*.py` files change
- **Python Version**: 3.12
- **Style File**: `./.style.yapf`
- **Validated Paths**: `verl/`, `tests/`, `examples/`

**Execution Command:**
```bash
yapf -r -vv -d --style=./.style.yapf verl tests examples
```

The `-d` (diff) flag causes the workflow to fail if any files would be reformatted, ensuring all committed code adheres to the style guide.

**Sources:** [.github/workflows/yapf_format.yml:1-52]()

### Sanity Testing Suite

The `sanity.yml` workflow runs a comprehensive suite of sanity checks to validate repository integrity and code correctness.

**Test Categories:**

| Test Type | Execution Command | Purpose |
|-----------|------------------|---------|
| Sanity Tests | `pytest -s -x tests/sanity` | Core sanity validation |
| Utility Tests | `pytest -s -x tests/utility` | Utility function validation |
| License Check | `python3 tests/sanity/check_license.py --directory .` | License header validation |
| Dependency Test | `pytest -s -x tests/distro/requirements.py` | Dependency consistency check |

**Workflow Configuration:**
- **Trigger**: Push/PR to `main` or `v0.2.x` branches when `**/*.py` files change
- **Python Version**: 3.10
- **Installation**: `pip install -e .[test]` (editable install with test dependencies)

The workflow uses the `-x` flag to stop at first failure, enabling fast feedback during development.

**Sources:** [.github/workflows/sanity.yml:1-53]()

---

## Diagram: Quality Assurance Workflow Architecture

```mermaid
graph TB
    subgraph "Code_Changes"
        PUSH["Push to main/v0.2.x"]
        PR["Pull Request"]
    end
    
    subgraph "Formatting_Workflow"
        YAPF_WF["yapf_format.yml"]
        YAPF_SETUP["Setup Python 3.12<br/>Install yapf + toml"]
        YAPF_RUN["yapf -r -vv -d<br/>--style=./.style.yapf"]
        YAPF_PATHS["Validate:<br/>verl/ tests/ examples/"]
    end
    
    subgraph "Sanity_Workflow"
        SANITY_WF["sanity.yml"]
        SANITY_SETUP["Setup Python 3.10<br/>pip install -e .[test]"]
        SANITY_TESTS["pytest -s -x<br/>tests/sanity"]
        UTILITY_TESTS["pytest -s -x<br/>tests/utility"]
        LICENSE_CHECK["check_license.py<br/>--directory ."]
        DEPENDENCY_TEST["tests/distro/requirements.py"]
    end
    
    PUSH --> YAPF_WF
    PR --> YAPF_WF
    PUSH --> SANITY_WF
    PR --> SANITY_WF
    
    YAPF_WF --> YAPF_SETUP
    YAPF_SETUP --> YAPF_RUN
    YAPF_RUN --> YAPF_PATHS
    
    SANITY_WF --> SANITY_SETUP
    SANITY_SETUP --> SANITY_TESTS
    SANITY_TESTS --> UTILITY_TESTS
    UTILITY_TESTS --> LICENSE_CHECK
    LICENSE_CHECK --> DEPENDENCY_TEST
```

**Sources:** [.github/workflows/yapf_format.yml:1-52](), [.github/workflows/sanity.yml:1-53]()

---

## Security Scanning Infrastructure

The repository implements two complementary security scanning systems: secret detection and supply chain security monitoring.

### Secret Scanning with TruffleHog

The `secrets_scan.yml` workflow uses TruffleHog to detect accidentally committed secrets, API keys, and credentials.

**Configuration:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| Tool | TruffleHog v3.88.14 | Secret scanning engine |
| Trigger | Push to `main`, all PRs | Continuous monitoring |
| Fetch Depth | 0 | Full repository history scan |
| Results Filter | `verified,unknown` | Report confirmed and potential secrets |
| Action | `trufflesecurity/trufflehog@7dc056a` | Pinned commit hash |

**Execution:**
```yaml
uses: trufflesecurity/trufflehog@7dc056a193116ba8d82154bf0549381c8fb8545c
with:
  extra_args: --results=verified,unknown
```

The workflow scans the entire commit history (`fetch-depth: 0`) to detect secrets in both new and historical commits. Results are categorized as:
- **Verified**: Confirmed valid credentials
- **Unknown**: Patterns matching secret formats requiring manual review

**Sources:** [.github/workflows/secrets_scan.yml:1-18]()

### Supply Chain Security with OpenSSF Scorecard

The `scorecard.yml` workflow implements OpenSSF Scorecard to monitor supply chain security posture.

**Workflow Triggers:**

| Trigger Type | Schedule/Event | Purpose |
|--------------|---------------|---------|
| Branch Protection | `branch_protection_rule` | Validate protection settings |
| Maintained Check | `cron: '27 7 * * 1'` | Weekly maintenance status |
| Push Events | `branches: ["main"]` | Continuous monitoring |

**Security Checks:**

The OpenSSF Scorecard evaluates multiple security dimensions including:
- Branch protection configuration
- Dependency update automation
- Security policy presence
- Code review requirements
- Vulnerability disclosure process
- Binary artifact verification

**Results Management:**

```yaml
- name: "Run analysis"
  uses: ossf/scorecard-action@0864cf19026789058feabb7e87baa5f140aac736
  with:
    results_file: results.sarif
    results_format: sarif
    publish_results: true

- name: "Upload to code-scanning"
  uses: github/codeql-action/upload-sarif@9e8d0789d4a0fa9ceb6b1738f7e269594bdd67f0
  with:
    sarif_file: results.sarif
```

Results are:
1. Generated in SARIF format for structured analysis
2. Published to OpenSSF REST API for public repositories
3. Uploaded to GitHub Code Scanning dashboard for visibility

**Sources:** [.github/workflows/scorecard.yml:1-65]()

---

## Diagram: Security Scanning Pipeline

```mermaid
graph LR
    subgraph "Scanning_Triggers"
        PUSH_MAIN["Push to main"]
        PR_EVENT["Pull Request"]
        CRON["Weekly Cron<br/>27 7 * * 1"]
        BRANCH_RULE["Branch Protection<br/>Rule Changes"]
    end
    
    subgraph "Secret_Scanning"
        SECRET_WF["secrets_scan.yml"]
        CHECKOUT_FULL["Checkout<br/>fetch-depth: 0"]
        TRUFFLEHOG["trufflesecurity/trufflehog<br/>v3.88.14"]
        SECRET_RESULTS["Results Filter:<br/>verified,unknown"]
    end
    
    subgraph "Supply_Chain_Security"
        SCORECARD_WF["scorecard.yml"]
        SCORECARD_CHECKOUT["Checkout<br/>persist-credentials: false"]
        SCORECARD_ACTION["ossf/scorecard-action<br/>v2.3.1"]
        SARIF_GEN["Generate results.sarif"]
        PUBLISH_OSSF["Publish to<br/>OpenSSF REST API"]
        UPLOAD_CODEQL["Upload to<br/>Code Scanning Dashboard"]
    end
    
    PUSH_MAIN --> SECRET_WF
    PR_EVENT --> SECRET_WF
    SECRET_WF --> CHECKOUT_FULL
    CHECKOUT_FULL --> TRUFFLEHOG
    TRUFFLEHOG --> SECRET_RESULTS
    
    PUSH_MAIN --> SCORECARD_WF
    CRON --> SCORECARD_WF
    BRANCH_RULE --> SCORECARD_WF
    SCORECARD_WF --> SCORECARD_CHECKOUT
    SCORECARD_CHECKOUT --> SCORECARD_ACTION
    SCORECARD_ACTION --> SARIF_GEN
    SARIF_GEN --> PUBLISH_OSSF
    SARIF_GEN --> UPLOAD_CODEQL
```

**Sources:** [.github/workflows/secrets_scan.yml:1-18](), [.github/workflows/scorecard.yml:1-65]()

---

## Permissions and Security Model

All quality assurance and security workflows implement a least-privilege permissions model to minimize security risks.

### Permission Configurations

| Workflow | Default Permissions | Special Grants | Rationale |
|----------|-------------------|----------------|-----------|
| `yapf_format.yml` | `contents: read` | None | Read-only code access |
| `sanity.yml` | `contents: read` | None | Read-only code access |
| `secrets_scan.yml` | Implicit read | None | Standard GitHub Actions defaults |
| `scorecard.yml` | `read-all` | `security-events: write`<br/>`id-token: write` | Upload SARIF results<br/>Publish to OpenSSF |

**Key Security Principles:**

1. **Default Read-Only**: All workflows default to `contents: read` or `read-all`, preventing unauthorized modifications

2. **Minimal Write Access**: Only `scorecard.yml` requires write permissions, specifically for:
   - `security-events: write` - Upload results to Code Scanning dashboard
   - `id-token: write` - Authenticate with OpenSSF REST API

3. **No Credential Persistence**: Scorecard checkout uses `persist-credentials: false` to prevent credential leakage:
   ```yaml
   uses: actions/checkout@b4ffde65f46336ab88eb53be808477a3936bae11
   with:
     persist-credentials: false
   ```

4. **Pinned Action Versions**: All workflows use commit-hash pinned actions (e.g., `@11bd71901bbe5b1630ceea73d27597364c9af683`) rather than mutable tags, preventing supply chain attacks through action compromise

**Sources:** [.github/workflows/yapf_format.yml:21-23](), [.github/workflows/sanity.yml:22-23](), [.github/workflows/scorecard.yml:17-31]()

---

## Integration with CI/CD Pipeline

The quality assurance and security workflows integrate with the broader testing infrastructure as pre-commit validation gates.

### Execution Order in CI/CD Hierarchy

```mermaid
graph TD
    COMMIT["Code Commit/PR"]
    
    subgraph "Pre-Commit_Layer"
        FORMAT["yapf_format.yml<br/>Code Formatting"]
        SECRETS["secrets_scan.yml<br/>Secret Detection"]
        SANITY["sanity.yml<br/>Sanity Tests"]
    end
    
    subgraph "Component_Tests"
        DATASET["dataset.yml"]
        RAY["ray_test.yml"]
        MODEL["model.yml"]
        VLLM["vllm.yml"]
    end
    
    subgraph "E2E_Tests"
        SFT["e2e_sft.yml"]
        LORA["e2e_lora.yml"]
        GSM8K["e2e_gsm8k.yml"]
    end
    
    COMMIT --> FORMAT
    COMMIT --> SECRETS
    COMMIT --> SANITY
    
    FORMAT --> DATASET
    SECRETS --> DATASET
    SANITY --> DATASET
    
    DATASET --> RAY
    RAY --> MODEL
    MODEL --> VLLM
    
    VLLM --> SFT
    VLLM --> LORA
    VLLM --> GSM8K
```

**Validation Sequence:**

1. **Pre-Commit Layer** (parallel execution):
   - Code formatting validation (`yapf_format.yml`)
   - Secret scanning (`secrets_scan.yml`)
   - Sanity and utility tests (`sanity.yml`)

2. **Component Tests**: Execute only if pre-commit checks pass (see [Component & Unit Tests](#4.3))

3. **E2E Tests**: Execute only if component tests pass (see [End-to-End Training Tests](#4.2))

4. **Security Monitoring**: `scorecard.yml` runs independently on schedule and push events, providing continuous security posture assessment

This hierarchical approach ensures fast feedback for code quality issues while preventing expensive E2E tests from running on fundamentally broken code.

**Sources:** [.github/workflows/yapf_format.yml:1-52](), [.github/workflows/sanity.yml:1-53](), [.github/workflows/secrets_scan.yml:1-18](), [.github/workflows/scorecard.yml:1-65]()

---

## Test Execution Matrix

The following table summarizes the execution characteristics of each quality assurance and security workflow:

| Workflow | Python Version | Runner | Average Duration | Failure Impact | Retry Logic |
|----------|---------------|--------|------------------|----------------|-------------|
| `yapf_format.yml` | 3.12 | `ubuntu-latest` | < 1 min | Blocks merge | None |
| `sanity.yml` | 3.10 | `ubuntu-latest` | 2-3 min | Blocks merge | `-x` stops at first failure |
| `secrets_scan.yml` | N/A | `ubuntu-latest` | 1-2 min | Blocks merge | None |
| `scorecard.yml` | N/A | `ubuntu-latest` | 3-5 min | Advisory only | None |

**Key Observations:**

1. **Fast Feedback**: Pre-commit checks complete in under 5 minutes total, enabling rapid iteration

2. **Blocking vs. Advisory**: Format, sanity, and secret scanning block merges; Scorecard provides advisory guidance

3. **Python Version Strategy**: Formatting uses 3.12 (latest) while sanity uses 3.10 (stable), balancing modern syntax support with production compatibility

4. **Fail-Fast Behavior**: Sanity tests use `pytest -s -x` to stop at first failure, reducing CI resource consumption

**Sources:** [.github/workflows/yapf_format.yml:28-30](), [.github/workflows/sanity.yml:28-30](), [.github/workflows/sanity.yml:42](), [.github/workflows/sanity.yml:45]()

---

# Page: Infrastructure & Environment

# Infrastructure & Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)
- [.github/workflows/e2e_sft.yml](.github/workflows/e2e_sft.yml)
- [.github/workflows/model.yml](.github/workflows/model.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document describes the execution infrastructure and runtime environment for the PURE repository. It covers the hardware configuration (self-hosted GPU runners), containerized execution environments, environment variables, storage layout, and external service integrations required to train and evaluate Process Reward Models.

For documentation on how these infrastructure components are tested, see [Testing Strategy & Architecture](#4.1). For training system configuration that runs on this infrastructure, see [Training Configurations](#2.6). For container setup procedures, see [Container Environments](#5.2).

## Infrastructure Overview

The PURE repository operates on a self-hosted, containerized infrastructure designed for large-scale GPU-accelerated training and evaluation workloads. All CI/CD workflows and training jobs execute on dedicated GPU runners within Docker containers that provide a consistent, reproducible environment with pre-configured ML frameworks.

```mermaid
graph TB
    subgraph "Physical Infrastructure"
        L20_0["l20-0 Runner<br/>8x L20 GPUs"]
        L20_1["l20-1 Runner<br/>8x L20 GPUs"]
    end
    
    subgraph "Container Runtime"
        VERL_IMG["verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3<br/>--gpus all<br/>--shm-size=10g"]
    end
    
    subgraph "Environment Configuration"
        PROXY_ENV["HTTP_PROXY<br/>HTTPS_PROXY<br/>NO_PROXY"]
        HF_ENV["HF_HUB_ENABLE_HF_TRANSFER=1"]
    end
    
    subgraph "Storage Layout"
        CKPT["~/ckpt/<br/>$HOME/ckpts/"]
        DATA["~/verl-data/"]
        OUTPUT["~/data/gen/"]
        WANDB["wandb/"]
    end
    
    subgraph "External Services"
        HF_HUB["Hugging Face Hub<br/>Models & Datasets"]
        WANDB_SVC["Weights & Biases<br/>Experiment Tracking"]
    end
    
    L20_0 --> VERL_IMG
    L20_1 --> VERL_IMG
    
    VERL_IMG --> PROXY_ENV
    VERL_IMG --> HF_ENV
    
    VERL_IMG --> CKPT
    VERL_IMG --> DATA
    VERL_IMG --> OUTPUT
    VERL_IMG --> WANDB
    
    PROXY_ENV --> HF_HUB
    HF_ENV --> HF_HUB
    VERL_IMG --> WANDB_SVC
```

**Infrastructure Architecture**: Physical GPU runners host Docker containers with full GPU access and 10GB shared memory. Containers access external services through proxy configuration and store training artifacts in persistent directories.

**Sources:** [.github/workflows/e2e_gsm8k.yml:29-36](), [.github/workflows/e2e_sft.yml:28-36](), [.github/workflows/model.yml:27-35]()

## Self-Hosted Runner Configuration

### Runner Pool Architecture

The infrastructure consists of two self-hosted runner pools, each equipped with 8 L20 GPUs:

| Runner Label | GPU Count | GPU Type | Primary Use Cases |
|--------------|-----------|----------|-------------------|
| `l20-0` | 8 | NVIDIA L20 | Reserved for future workloads |
| `l20-1` | 8 | NVIDIA L20 | Active CI/CD workflows, E2E tests |

Currently, all workflows execute on the `l20-1` runner pool as specified in workflow definitions:

```yaml
runs-on: [self-hosted, l20-1]
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:29](), [.github/workflows/e2e_sft.yml:28](), [.github/workflows/model.yml:27]()

### GPU Access Configuration

All containers are launched with full GPU access and elevated shared memory:

```yaml
container:
  options: --gpus all --shm-size=10g
```

The `--gpus all` flag exposes all 8 GPUs to the container, while `--shm-size=10g` provides 10GB of shared memory required for multi-process GPU training with Ray and distributed frameworks.

**Sources:** [.github/workflows/e2e_gsm8k.yml:37](), [.github/workflows/e2e_sft.yml:36](), [.github/workflows/model.yml:35]()

## Container Environment Specifications

### Base Container Image

All workflows use the `verlai/verl` container image with a comprehensive ML stack:

```
verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3
```

This image tag encodes the following component versions:

| Component | Version | Purpose |
|-----------|---------|---------|
| PyTorch | 2.4.0 | Deep learning framework |
| CUDA | 12.4 | GPU acceleration |
| vLLM | 0.6.3 | Fast inference engine |
| Ray | 2.10 | Distributed computing |
| Transformer Engine (TE) | 1.7 | NVIDIA transformer optimizations |

**Sources:** [.github/workflows/e2e_gsm8k.yml:36](), [.github/workflows/e2e_sft.yml:35](), [.github/workflows/model.yml:34]()

### Container Software Stack

```mermaid
graph TD
    BASE["verlai/verl Container Image"]
    
    BASE --> TORCH["PyTorch 2.4.0<br/>CUDA 12.4"]
    BASE --> VLLM["vLLM 0.6.3<br/>Inference Engine"]
    BASE --> RAY["Ray 2.10<br/>Distributed Framework"]
    BASE --> TE["Transformer Engine 1.7<br/>NVIDIA Optimizations"]
    
    subgraph "Additional Runtime Dependencies"
        HF_TRANS["hf_transfer<br/>Fast HF Downloads"]
        FLASH_ATTN["flash_attn 2.5.8+<br/>Memory-Efficient Attention"]
        TRANSFORMERS["transformers<br/>Latest or Pinned Versions"]
        LIGER["Liger Kernel<br/>GPU Optimizations"]
    end
    
    BASE --> HF_TRANS
    BASE --> FLASH_ATTN
    BASE --> TRANSFORMERS
    BASE --> LIGER
    
    subgraph "Test Installation"
        PURE_REPO["pip install -e .[test,gpu]<br/>PURE Repository"]
    end
    
    BASE --> PURE_REPO
```

**Container Dependency Stack**: The base image provides core ML frameworks, with additional dependencies installed at runtime based on test requirements.

**Sources:** [.github/workflows/e2e_gsm8k.yml:42-45](), [.github/workflows/model.yml:40-49]()

### Runtime Dependency Installation

Workflows install additional dependencies after container initialization:

```bash
# Fast Hugging Face Hub transfers
pip3 install hf_transfer

# Install PURE repository with test dependencies
pip3 install -e .[test,gpu]

# Upgrade to latest transformers (optional)
pip3 install --upgrade transformers

# Upgrade flash_attn (optional)
pip3 install --upgrade flash_attn --no-build-isolation
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:43-45](), [.github/workflows/model.yml:40-49]()

## Environment Variables

### Network Proxy Configuration

All workflows configure HTTP/HTTPS proxy access through GitHub secrets:

```yaml
env:
  HTTP_PROXY: ${{ secrets.PROXY_HTTP }}
  HTTPS_PROXY: ${{ secrets.PROXY_HTTPS }}
  NO_PROXY: "localhost,127.0.0.1"
```

The `NO_PROXY` variable ensures local connections bypass the proxy, which is essential for Ray's distributed communication between worker processes on localhost.

**Sources:** [.github/workflows/e2e_gsm8k.yml:30-33](), [.github/workflows/e2e_sft.yml:29-33](), [.github/workflows/model.yml:28-32]()

### Hugging Face Hub Optimization

The `HF_HUB_ENABLE_HF_TRANSFER` environment variable enables accelerated downloads from Hugging Face Hub using the `hf_transfer` library:

```yaml
env:
  HF_HUB_ENABLE_HF_TRANSFER: 1
```

This significantly improves download speeds for large model weights and datasets. The corresponding `hf_transfer` package must be installed in the container.

**Sources:** [.github/workflows/e2e_gsm8k.yml:34](), [.github/workflows/e2e_sft.yml:33](), [.github/workflows/model.yml:32]()

### Environment Variable Summary Table

| Variable | Value/Source | Purpose |
|----------|--------------|---------|
| `HTTP_PROXY` | `${{ secrets.PROXY_HTTP }}` | HTTP proxy for external network access |
| `HTTPS_PROXY` | `${{ secrets.PROXY_HTTPS }}` | HTTPS proxy for external network access |
| `NO_PROXY` | `"localhost,127.0.0.1"` | Bypass proxy for local connections |
| `HF_HUB_ENABLE_HF_TRANSFER` | `1` | Enable fast HF Hub downloads |

## Storage and Filesystem Layout

### Checkpoint Storage

Training checkpoints are stored in one of two locations depending on the workflow:

- `~/ckpt/` - Primary checkpoint directory for E2E GSM8K tests
- `$HOME/ckpts/` - Alternative checkpoint directory for SFT tests

Workflows explicitly clean up checkpoints after test completion:

```bash
rm -rf ~/ckpt/*
rm -rf $HOME/ckpts/
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:51-86](), [.github/workflows/e2e_sft.yml:56-65]()

### Ignored Directories and Artifacts

The `.gitignore` configuration excludes various runtime artifacts and outputs from version control:

```mermaid
graph LR
    subgraph "Excluded Artifacts"
        MODELS["Model Files<br/>*.pt<br/>*.ckpt<br/>*.tar.gz"]
        DIRS["Directories<br/>checkpoints/<br/>outputs/<br/>wandb/<br/>playground/"]
        DATA["Data Files<br/>dataset/*<br/>tensorflow/my_graph/*"]
        BUILD["Build Artifacts<br/>_build/<br/>__pycache__/<br/>*.pyc"]
    end
    
    subgraph "Persistent Storage"
        CKPT_PERSIST["~/ckpt/<br/>$HOME/ckpts/"]
        DATA_PERSIST["~/verl-data/<br/>~/data/gen/"]
    end
    
    MODELS -.excluded.-> GIT[".gitignore"]
    DIRS -.excluded.-> GIT
    DATA -.excluded.-> GIT
    BUILD -.excluded.-> GIT
    
    CKPT_PERSIST -.runtime.-> MODELS
    DATA_PERSIST -.runtime.-> DATA
```

**Filesystem Exclusion Patterns**: The `.gitignore` prevents large model files, temporary outputs, and build artifacts from being committed while allowing persistent storage directories to maintain training state.

**Sources:** [.gitignore:1-117]()

### Storage Directory Categories

| Directory Pattern | Purpose | Lifecycle |
|-------------------|---------|-----------|
| `**/*.pt`, `**/*.ckpt` | Model checkpoint files | Cleaned between tests |
| `**/checkpoints`, `**/outputs` | Training outputs | Excluded from git |
| `**/wandb` | Weights & Biases logs | Excluded from git |
| `**/playground` | Experimental workspaces | Excluded from git |
| `dataset/*` | Preprocessed datasets | Excluded from git |
| `**/_build/`, `__pycache__/` | Build artifacts | Excluded from git |

**Sources:** [.gitignore:1-117]()

## Ray Distributed Framework Integration

### Ray Process Management

All workflows explicitly stop Ray processes before initiating new training runs to prevent resource conflicts:

```bash
ray stop --force
```

This command appears before every training step in E2E workflows to ensure clean initialization of distributed workers.

**Sources:** [.github/workflows/e2e_gsm8k.yml:48-86](), [.github/workflows/e2e_sft.yml:47-60]()

### Ray Execution Pattern

```mermaid
sequenceDiagram
    participant GH as "GitHub Workflow"
    participant RAY as "Ray Framework"
    participant GPU as "GPU Workers (8x)"
    participant TRAIN as "Training Process"
    
    GH->>RAY: ray stop --force
    RAY-->>GH: Cleanup complete
    
    GH->>TRAIN: bash tests/e2e/run_*.sh
    TRAIN->>RAY: Initialize Ray cluster
    RAY->>GPU: Spawn worker processes
    GPU->>TRAIN: Report worker ready
    TRAIN->>GPU: Execute training
    GPU-->>TRAIN: Training metrics
    TRAIN-->>GH: Training complete
    
    GH->>RAY: ray stop --force
    RAY->>GPU: Terminate workers
    RAY-->>GH: Cleanup complete
```

**Ray Lifecycle Management**: Each test explicitly stops Ray before and after execution to maintain clean process isolation between sequential test runs.

**Sources:** [.github/workflows/e2e_gsm8k.yml:48-86](), [.github/workflows/e2e_sft.yml:47-65]()

## External Service Integration

### Hugging Face Hub Access

The infrastructure connects to Hugging Face Hub for:
- Model weight downloads (e.g., Qwen, Deepseek models)
- Dataset downloads (e.g., GSM8K, MATH500)
- Checkpoint uploads (if configured)

Access is optimized through:
1. `HF_HUB_ENABLE_HF_TRANSFER=1` environment variable
2. `hf_transfer` package installation
3. Proxy configuration for network access

**Sources:** [.github/workflows/e2e_gsm8k.yml:30-34](), [.github/workflows/e2e_gsm8k.yml:43-44]()

### Weights & Biases Integration

The infrastructure supports Weights & Biases experiment tracking through:
- `wandb/` directories for local logs (excluded from git)
- Network access through configured proxies
- Project configuration in training scripts (e.g., `PRM_Math_Shepherd`)

**Sources:** [.gitignore:9]()

### External Service Access Flow

```mermaid
graph LR
    subgraph "Container Environment"
        WORKFLOW["Training Workflow"]
        HF_CLIENT["HF Hub Client<br/>hf_transfer enabled"]
        WANDB_CLIENT["WandB Client"]
    end
    
    subgraph "Network Layer"
        PROXY["Corporate Proxy<br/>HTTP_PROXY<br/>HTTPS_PROXY"]
    end
    
    subgraph "External Services"
        HF_HUB["Hugging Face Hub<br/>huggingface.co"]
        WANDB_SVC["Weights & Biases<br/>wandb.ai"]
    end
    
    WORKFLOW --> HF_CLIENT
    WORKFLOW --> WANDB_CLIENT
    
    HF_CLIENT --> PROXY
    WANDB_CLIENT --> PROXY
    
    PROXY --> HF_HUB
    PROXY --> WANDB_SVC
```

**External Service Architecture**: All external service access is routed through corporate proxies with optimized transfer protocols for Hugging Face Hub downloads.

**Sources:** [.github/workflows/e2e_gsm8k.yml:30-34](), [.github/workflows/e2e_sft.yml:29-33]()

## Multi-Version Compatibility Testing

### Transformers Version Matrix

The model compatibility workflow tests against multiple versions of the `transformers` library to ensure compatibility across version ranges:

```bash
# Latest version
pip3 install --upgrade transformers

# Specific version testing
pip3 install transformers==4.48.0
pip3 install transformers==4.47.0
pip3 install transformers==4.46.0
pip3 install transformers==4.45.0
```

This ensures the Ulysses sequence parallelism implementation and other model components work across the supported version range.

**Sources:** [.github/workflows/model.yml:40-73]()

### Flash Attention Version Matrix

Flash Attention compatibility is tested across versions:

```bash
# Base version (from container)
flash_attn 2.5.8

# Latest version
pip3 install --upgrade flash_attn --no-build-isolation
```

The `--no-build-isolation` flag is required for Flash Attention compilation to access system CUDA libraries.

**Sources:** [.github/workflows/model.yml:44-50]()

## Infrastructure Requirements Summary

### Minimum Hardware Requirements

- **GPU**: 8x NVIDIA L20 GPUs (or equivalent with similar memory and compute)
- **Shared Memory**: 10GB minimum for multi-GPU training
- **Storage**: Sufficient space for checkpoints (~10GB+ per experiment)

### Required Software Stack

- **Container Runtime**: Docker with GPU support (nvidia-docker2)
- **CUDA**: 12.4 (provided by container)
- **Python**: 3.x (provided by container)
- **Base Image**: `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3`

### Network Requirements

- **Proxy Access**: HTTP/HTTPS proxy configuration for external services
- **Hugging Face Hub**: Internet access for model/dataset downloads
- **Weights & Biases**: (Optional) Internet access for experiment tracking
- **Local Communication**: Unrestricted localhost access for Ray workers

### Environment Configuration Checklist

| Configuration | Required | Purpose |
|---------------|----------|---------|
| GPU access (`--gpus all`) | Yes | Training and inference |
| Shared memory (`--shm-size=10g`) | Yes | Multi-process communication |
| `HTTP_PROXY` | If behind proxy | External network access |
| `HTTPS_PROXY` | If behind proxy | External network access |
| `NO_PROXY` | If using proxy | Local Ray communication |
| `HF_HUB_ENABLE_HF_TRANSFER` | Recommended | Fast downloads |
| `hf_transfer` package | If transfer enabled | Download acceleration |

**Sources:** [.github/workflows/e2e_gsm8k.yml:28-45](), [.github/workflows/e2e_sft.yml:28-44](), [.github/workflows/model.yml:27-42]()

---

# Page: Hardware & Self-Hosted Runners

# Hardware & Self-Hosted Runners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)
- [.github/workflows/e2e_sft.yml](.github/workflows/e2e_sft.yml)
- [.github/workflows/model.yml](.github/workflows/model.yml)

</details>



## Purpose and Scope

This document describes the hardware infrastructure and self-hosted GitHub Actions runner configuration used for training, testing, and evaluating Process Reward Models in the PURE repository. It covers the physical GPU resources, runner pool organization, resource allocation strategies, and storage configuration.

For information about Docker container configurations running on this hardware, see [Container Environments](#5.2). For details on external service integrations, see [External Service Integrations](#5.3).

## Overview

The PURE repository relies on self-hosted GPU infrastructure to execute compute-intensive workloads including:
- End-to-end training tests across multiple configurations
- Multi-GPU distributed training with Ray
- Model compatibility validation
- Large-scale inference and evaluation

All CI/CD workflows execute on dedicated hardware resources rather than GitHub-hosted runners, ensuring consistent GPU availability and performance characteristics.

```mermaid
graph TB
    subgraph "Self-Hosted Infrastructure"
        L20_0["l20-0 Runner Pool<br/>8x NVIDIA L20 GPUs"]
        L20_1["l20-1 Runner Pool<br/>8x NVIDIA L20 GPUs"]
    end
    
    subgraph "GitHub Actions Workflows"
        E2E_GSM8K["e2e_gsm8k.yml<br/>GSM8K Training Tests"]
        E2E_SFT["e2e_sft.yml<br/>SFT Tests"]
        MODEL["model.yml<br/>Model Compatibility"]
        VLLM["vllm.yml<br/>Inference Tests"]
        RAY["ray_test.yml<br/>Distributed Tests"]
        LORA["e2e_lora.yml<br/>PEFT Tests"]
    end
    
    subgraph "Resource Allocation"
        GPU_ACCESS["--gpus all<br/>Full GPU Access"]
        SHM["--shm-size=10g<br/>Shared Memory"]
        STORAGE["Storage Mounts<br/>~/ckpt/ ~/verl-data/ ~/data/gen/"]
    end
    
    L20_1 --> E2E_GSM8K
    L20_1 --> E2E_SFT
    L20_1 --> MODEL
    L20_1 --> VLLM
    L20_1 --> RAY
    L20_0 --> LORA
    
    E2E_GSM8K --> GPU_ACCESS
    E2E_GSM8K --> SHM
    E2E_GSM8K --> STORAGE
    
    E2E_SFT --> GPU_ACCESS
    E2E_SFT --> SHM
    
    MODEL --> GPU_ACCESS
    MODEL --> SHM
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:29](), [.github/workflows/e2e_sft.yml:28](), [.github/workflows/model.yml:27]()

## Hardware Specifications

### GPU Configuration

The infrastructure consists of NVIDIA L20 GPUs organized into two runner pools. Each pool provides 8 GPUs for parallel computation.

| Component | Specification |
|-----------|--------------|
| GPU Model | NVIDIA L20 |
| GPUs per Runner | 8 |
| Runner Pools | 2 (l20-0, l20-1) |
| Total GPU Count | 16 |
| Primary Pool | l20-1 |
| Secondary Pool | l20-0 |

The L20 GPUs are used for:
- **Distributed Training**: Ray-based multi-GPU training with 8-way data parallelism
- **Sequence Parallelism**: Ulysses sequence parallelism with `sp=2` configuration
- **Model Compatibility Testing**: Validation across multiple `transformers` and `flash_attn` versions
- **Inference Workloads**: vLLM-based batch inference and generation

### Runner Pool Organization

The repository uses a two-pool configuration with explicit runner labels:

```mermaid
graph LR
    subgraph "Runner Labels"
        SELF_HOSTED["self-hosted"]
        L20_1["l20-1"]
        L20_0["l20-0"]
    end
    
    subgraph "Workflow Assignment"
        PRIMARY["Primary Workflows<br/>e2e_gsm8k.yml<br/>e2e_sft.yml<br/>model.yml<br/>vllm.yml<br/>ray_test.yml"]
        SECONDARY["Secondary Workflows<br/>e2e_lora.yml"]
    end
    
    SELF_HOSTED --> L20_1
    SELF_HOSTED --> L20_0
    L20_1 --> PRIMARY
    L20_0 --> SECONDARY
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:29](), [.github/workflows/e2e_sft.yml:28]()

## Runner Configuration

### GitHub Actions Runner Labels

Runners are identified using a two-label system in workflow configuration:

```yaml
runs-on: [self-hosted, l20-1]
```

The `runs-on` specification uses:
- `self-hosted`: Indicates use of self-hosted infrastructure (not GitHub-hosted)
- `l20-1` or `l20-0`: Specific runner pool identifier

This configuration appears in all E2E and component test workflows. For example:

| Workflow | Runner Label | Line Reference |
|----------|-------------|----------------|
| e2e_gsm8k.yml | [self-hosted, l20-1] | [.github/workflows/e2e_gsm8k.yml:29]() |
| e2e_sft.yml | [self-hosted, l20-1] | [.github/workflows/e2e_sft.yml:28]() |
| model.yml | [self-hosted, l20-1] | [.github/workflows/model.yml:27]() |

**Sources:** [.github/workflows/e2e_gsm8k.yml:28-29](), [.github/workflows/e2e_sft.yml:27-28](), [.github/workflows/model.yml:26-27]()

### Container Resource Allocation

Each workflow job executes within a Docker container with explicit GPU and memory allocations:

```yaml
container:
  image: verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3
  options: --gpus all --shm-size=10g
```

#### GPU Access Configuration

The `--gpus all` option provides:
- **Full GPU Visibility**: All 8 GPUs in the runner pool are accessible to the container
- **Device Mapping**: GPUs are enumerated as CUDA devices 0-7
- **Concurrent Access**: Multiple Ray actors can utilize different GPUs simultaneously
- **No Isolation**: The container has unrestricted GPU access matching bare-metal execution

This configuration is consistent across all workflows requiring GPU access:

[.github/workflows/e2e_gsm8k.yml:36-37]()
[.github/workflows/e2e_sft.yml:35-36]()
[.github/workflows/model.yml:34-35]()

#### Shared Memory Configuration

The `--shm-size=10g` parameter allocates 10 GB of shared memory (`/dev/shm`) for:
- **PyTorch DataLoader**: Multi-worker data loading with shared memory IPC
- **Ray Plasma Store**: Object store for inter-process data sharing
- **vLLM KV Cache**: Shared memory tensor storage for batch inference
- **NCCL Communication**: Temporary buffers for GPU-to-GPU communication

Without sufficient shared memory, multi-worker data loaders fail with "OSError: [Errno 28] No space left on device" during tensor serialization.

**Sources:** [.github/workflows/e2e_gsm8k.yml:35-37](), [.github/workflows/e2e_sft.yml:34-36]()

## Multi-GPU Test Execution Pattern

The workflows demonstrate a consistent pattern for 8-GPU test execution:

```mermaid
graph TD
    RAY_STOP["ray stop --force<br/>Clean Previous State"]
    TEST_EXEC["Test Execution<br/>bash tests/e2e/*.sh<br/>torchrun --nproc_per_node=8"]
    CLEANUP["Optional Cleanup<br/>rm -rf ~/ckpt/*"]
    
    RAY_STOP --> TEST_EXEC
    TEST_EXEC --> CLEANUP
    CLEANUP --> RAY_STOP
    
    subgraph "Example: GSM8K Tests"
        T1["function_rm"]
        T2["function_rm_no_rmpad"]
        T3["function_rm_grpo"]
        T4["function_rm_remax"]
        T5["model_rm"]
        T6["model_rm_no_rmpad"]
        T7["model_rm_ulysses"]
        T8["model_rm_seq_balance"]
        T9["model_rm_liger_kernel"]
    end
    
    RAY_STOP -.executes.-> T1
    T1 -.then.-> T2
    T2 -.then.-> T3
    T3 -.then.-> T4
    T4 -.then.-> T5
    T5 -.then.-> T6
    T6 -.then.-> T7
    T7 -.then.-> T8
    T8 -.then.-> T9
```

Each test step:
1. Executes `ray stop --force` to terminate previous Ray clusters [.github/workflows/e2e_gsm8k.yml:52]()
2. Runs test script utilizing all 8 GPUs
3. Optionally cleans checkpoint storage between tests [.github/workflows/e2e_gsm8k.yml:58]()

The `ray stop --force` command is critical because:
- Ray clusters persist between test steps within the same container
- Stale Ray processes can cause resource contention
- Each test requires a fresh Ray cluster initialization

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-86](), [.github/workflows/e2e_sft.yml:49-65]()

## Storage Architecture

### Storage Mount Points

The self-hosted runners provide persistent storage at specific mount points:

| Mount Point | Purpose | Usage Pattern |
|-------------|---------|---------------|
| `~/ckpt/` | Model Checkpoints | Written by training, read by evaluation |
| `~/verl-data/` | Preprocessed Datasets | Written by preprocessing, read by training |
| `~/data/gen/` | Generated Outputs | Written by inference, read by evaluation |
| `$HOME/ckpts/` | Alternative Checkpoint Path | Used by some SFT scripts |

### Checkpoint Persistence Example

The e2e_gsm8k workflow demonstrates checkpoint reuse across test steps:

```yaml
- name: Running gsm8k e2e training tests on 8 L20 GPUs with rmpad using function rm and save ckpt
  run: |
    ray stop --force
    bash tests/e2e/run_qwen_gsm8k_function_rm.sh

- name: Running gsm8k e2e without rmpad using function rm and load ckpt from previous step
  run: |
    ray stop --force
    bash tests/e2e/run_qwen_gsm8k_function_rm_no_rmpad.sh
    rm -rf ~/ckpt/*
```

The first test saves checkpoints to `~/ckpt/`, and the second test loads from the same location, validating checkpoint compatibility. After validation, the cleanup command `rm -rf ~/ckpt/*` frees storage space.

**Sources:** [.github/workflows/e2e_gsm8k.yml:50-58](), [.github/workflows/e2e_sft.yml:56-65]()

### Dataset Preparation

Dataset preprocessing outputs are cached on the runner filesystem:

```yaml
- name: Prepare gsm8k dataset
  run: |
    ray stop --force
    python3 examples/data_preprocess/gsm8k.py
```

The `gsm8k.py` script processes raw data and stores it persistently, avoiding redundant preprocessing across multiple test executions. This cached data is reused by subsequent training tests.

**Sources:** [.github/workflows/e2e_gsm8k.yml:46-49](), [.github/workflows/e2e_sft.yml:45-48]()

## Code Entity Mapping

The following diagram maps workflow configuration entities to their locations in the codebase:

```mermaid
graph TB
    subgraph "Workflow Files"
        E2E_GSM8K[".github/workflows/e2e_gsm8k.yml"]
        E2E_SFT[".github/workflows/e2e_sft.yml"]
        MODEL_YML[".github/workflows/model.yml"]
    end
    
    subgraph "Configuration Entities"
        RUNS_ON["runs-on: [self-hosted, l20-1]<br/>Line 29 (e2e_gsm8k)"]
        CONTAINER["container:<br/>  image: verlai/verl:...<br/>  options: --gpus all --shm-size=10g<br/>Lines 35-37 (e2e_gsm8k)"]
        ENV["env:<br/>  HTTP_PROXY<br/>  HTTPS_PROXY<br/>  NO_PROXY<br/>  HF_HUB_ENABLE_HF_TRANSFER<br/>Lines 30-34"]
    end
    
    subgraph "Test Execution Scripts"
        FUNCTION_RM["tests/e2e/run_qwen_gsm8k_function_rm.sh"]
        MODEL_RM["tests/e2e/run_qwen_gsm8k_model_rm.sh"]
        SFT["tests/sft/run_sft.sh"]
        TRANSFORMER["tests/model/test_transformer.py"]
    end
    
    subgraph "Dataset Preparation"
        PREPROCESS["examples/data_preprocess/gsm8k.py"]
    end
    
    E2E_GSM8K --> RUNS_ON
    E2E_GSM8K --> CONTAINER
    E2E_GSM8K --> ENV
    
    E2E_SFT --> RUNS_ON
    E2E_SFT --> CONTAINER
    
    MODEL_YML --> RUNS_ON
    MODEL_YML --> CONTAINER
    
    E2E_GSM8K -.executes.-> FUNCTION_RM
    E2E_GSM8K -.executes.-> MODEL_RM
    E2E_GSM8K -.prepares.-> PREPROCESS
    
    E2E_SFT -.executes.-> SFT
    E2E_SFT -.prepares.-> PREPROCESS
    
    MODEL_YML -.executes.-> TRANSFORMER
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:29-49](), [.github/workflows/e2e_sft.yml:28-48](), [.github/workflows/model.yml:27-54]()

## Hardware Utilization Patterns

### Distributed Training with 8 GPUs

Training scripts utilize all 8 GPUs through Ray's distributed execution:

| Training Type | GPU Distribution | Line Reference |
|--------------|------------------|----------------|
| Function-based RM | 8-way data parallelism | [.github/workflows/e2e_gsm8k.yml:53]() |
| Model-based RM | 8-way data parallelism | [.github/workflows/e2e_gsm8k.yml:70]() |
| SFT with Sequence Parallelism | sp=2 across 8 GPUs | [.github/workflows/e2e_sft.yml:56]() |
| Megatron Training | Tensor parallelism + data parallelism | Referenced in diagram 5 |

### Model Compatibility Testing

The model.yml workflow tests across multiple configurations on 8 L20 GPUs:

```yaml
- name: Running rmpad model tests on 8 L20 GPUs + flash_attn 2.5.8
  run: |
    pytest -s tests/model/test_transformer.py

- name: Running rmpad model tests on 8 L20 GPUs + latest flash_attn
  run: |
    pip3 install --upgrade flash_attn --no-build-isolation
    pytest -s tests/model/test_transformer.py

- name: Running transformers ulysses tests on 8 L20 GPUs + latest transformers
  run: |
    torchrun --nproc_per_node=8 -m pytest tests/model/test_transformers_ulysses.py
```

The `torchrun --nproc_per_node=8` command spawns 8 processes, one per GPU, for testing distributed model implementations.

**Sources:** [.github/workflows/model.yml:44-73](), [.github/workflows/e2e_sft.yml:53-56]()

## Hardware Requirements Summary

### Minimum Requirements for Development

To replicate the CI/CD environment locally, developers need:

- **GPU**: 8x NVIDIA GPUs with 40GB+ memory (L20, A100, or H100)
- **System Memory**: 256GB+ RAM for Ray object store and data loading
- **Shared Memory**: 10GB `/dev/shm` allocation
- **Storage**: 500GB+ for checkpoints, datasets, and logs
- **CUDA**: CUDA 12.4 or compatible
- **Docker**: Docker Engine with `--gpus` support (nvidia-container-toolkit)

### Single-GPU Development

For development on single-GPU systems:
- Modify `ray init` parameters to reduce parallelism
- Use LoRA training configurations for reduced memory footprint (see [LoRA & PEFT](#2.3))
- Run subset of tests rather than full E2E suite
- Note that multi-GPU specific features (sequence parallelism, FSDP) cannot be tested

**Sources:** [.github/workflows/e2e_gsm8k.yml:35-37](), [.github/workflows/model.yml:55-57]()

---

# Page: Container Environments

# Container Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)
- [.github/workflows/model.yml](.github/workflows/model.yml)
- [.github/workflows/vllm.yml](.github/workflows/vllm.yml)

</details>



## Purpose and Scope

This document describes the Docker container environments used throughout the PURE repository for training, evaluation, and testing workflows. It covers the primary `verlai/verl` container image, its software stack versions, runtime configurations, and the package installation procedures used in CI/CD workflows. For information about the physical hardware and self-hosted runners that execute these containers, see [Hardware & Self-Hosted Runners](#5.1). For details on external service integrations accessed from within containers, see [External Service Integrations](#5.3).

## Primary Container Image

All CI/CD workflows in the PURE repository use a standardized Docker image from the VERL project:

```
verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3
```

### Container Image Stack

```mermaid
graph TB
    BASE["verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3"]
    
    subgraph "Core Framework"
        PYTORCH["PyTorch 2.4.0"]
        CUDA["CUDA 12.4"]
    end
    
    subgraph "ML Infrastructure"
        VLLM["vLLM 0.6.3"]
        RAY["Ray 2.10"]
        TE["Transformer Engine 1.7"]
    end
    
    subgraph "Runtime Configuration"
        GPU["GPU Access<br/>--gpus all"]
        SHM["Shared Memory<br/>--shm-size=10g"]
    end
    
    BASE --> PYTORCH
    BASE --> CUDA
    BASE --> VLLM
    BASE --> RAY
    BASE --> TE
    
    PYTORCH --> GPU
    VLLM --> GPU
    RAY --> SHM
    
    style BASE fill:#e8e8e8
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:36](), [.github/workflows/model.yml:34](), [.github/workflows/vllm.yml:35]()

### Image Component Versions

| Component | Version | Purpose |
|-----------|---------|---------|
| PyTorch | 2.4.0 | Deep learning framework |
| CUDA | 12.4 | GPU acceleration |
| vLLM | 0.6.3 | Fast inference engine |
| Ray | 2.10 | Distributed computing |
| Transformer Engine | 1.7 | Optimized transformer operations |

**Sources:** [.github/workflows/e2e_gsm8k.yml:36](), [.github/workflows/model.yml:34](), [.github/workflows/vllm.yml:35]()

## Container Runtime Configuration

### Docker Options

All workflows configure containers with identical runtime options specified in the `options` field:

```yaml
options: --gpus all --shm-size=10g
```

**GPU Access:** The `--gpus all` flag grants the container access to all available GPUs on the host. This is essential for multi-GPU training and testing scenarios that utilize 8 L20 GPUs.

**Shared Memory:** The `--shm-size=10g` flag allocates 10GB of shared memory for inter-process communication. This is required by Ray for efficient data sharing between distributed processes and PyTorch's DataLoader when using multiple workers.

**Sources:** [.github/workflows/e2e_gsm8k.yml:37](), [.github/workflows/model.yml:35](), [.github/workflows/vllm.yml:36]()

### Environment Variables

```mermaid
graph LR
    subgraph "Proxy Configuration"
        HTTP["HTTP_PROXY"]
        HTTPS["HTTPS_PROXY"]
        NOPROXY["NO_PROXY<br/>localhost,127.0.0.1"]
    end
    
    subgraph "Hugging Face Optimization"
        HFTRANS["HF_HUB_ENABLE_HF_TRANSFER=1"]
    end
    
    HTTP --> CORP["Corporate Proxy<br/>Network Access"]
    HTTPS --> CORP
    NOPROXY --> LOCAL["Local Services<br/>Ray, Redis"]
    
    HFTRANS --> HFHUB["Hugging Face Hub<br/>Fast Downloads"]
    
    style CORP fill:#e8e8e8
    style LOCAL fill:#e8e8e8
    style HFHUB fill:#e8e8e8
```

Each workflow configures the following environment variables:

| Variable | Value | Purpose |
|----------|-------|---------|
| `HTTP_PROXY` | Secret | Route HTTP traffic through corporate proxy |
| `HTTPS_PROXY` | Secret | Route HTTPS traffic through corporate proxy |
| `NO_PROXY` | `localhost,127.0.0.1` | Bypass proxy for local services |
| `HF_HUB_ENABLE_HF_TRANSFER` | `1` | Enable optimized Hugging Face transfers |

**Sources:** [.github/workflows/e2e_gsm8k.yml:30-34](), [.github/workflows/model.yml:28-32](), [.github/workflows/vllm.yml:29-33]()

## Package Installation Process

### Standard Installation Flow

After container initialization, workflows install the PURE repository and additional dependencies:

```mermaid
graph TD
    START["Container Start"]
    CHECKOUT["actions/checkout@v4.2.2<br/>Fetch repository"]
    HF["pip3 install hf_transfer"]
    INSTALL["pip3 install -e .[test,gpu]"]
    READY["Environment Ready"]
    
    START --> CHECKOUT
    CHECKOUT --> HF
    HF --> INSTALL
    INSTALL --> READY
    
    style START fill:#e8e8e8
    style READY fill:#e8e8e8
```

**Checkout Step:** All workflows use `actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683` (v4.2.2) with `fetch-depth: 0` to ensure complete git history is available.

**HF Transfer:** The `hf_transfer` package is installed to enable optimized downloads from Hugging Face Hub, working in conjunction with the `HF_HUB_ENABLE_HF_TRANSFER` environment variable.

**Editable Installation:** The repository is installed in editable mode (`-e`) with test and GPU extras: `pip3 install -e .[test,gpu]`. This allows code changes to be immediately reflected without reinstallation.

**Sources:** [.github/workflows/e2e_gsm8k.yml:39-45](), [.github/workflows/vllm.yml:38-44]()

### Model Workflow Installation Variants

The model compatibility workflow (`.github/workflows/model.yml`) uses a different installation sequence to test package compatibility:

```mermaid
graph TD
    INSTALL1["pip3 install -e .[test]<br/>Base installation"]
    UPGRADE1["pip3 install --upgrade transformers<br/>Latest version"]
    TEST1["Test with flash_attn 2.5.8"]
    UPGRADE2["pip3 install --upgrade flash_attn --no-build-isolation<br/>Latest version"]
    TEST2["Test with latest flash_attn"]
    
    INSTALL1 --> UPGRADE1
    UPGRADE1 --> TEST1
    TEST1 --> UPGRADE2
    UPGRADE2 --> TEST2
```

This workflow intentionally tests with different versions of `transformers` and `flash_attn` to ensure compatibility. Note that the `[test]` extra is used instead of `[test,gpu]`.

**Sources:** [.github/workflows/model.yml:40-50]()

## Version Compatibility Testing

### Transformers Version Matrix

The model workflow tests compatibility across multiple `transformers` library versions:

```mermaid
graph TD
    LATEST["Latest transformers"]
    V448["transformers==4.48.0"]
    V447["transformers==4.47.0"]
    V446["transformers==4.46.0"]
    V445["transformers==4.45.0"]
    
    TEST["Ulysses Sequence Parallelism Tests<br/>test_transformers_ulysses.py"]
    
    LATEST --> TEST
    V448 --> TEST
    V447 --> TEST
    V446 --> TEST
    V445 --> TEST
```

Each version is tested with the Ulysses sequence parallelism functionality using:
```bash
torchrun --nproc_per_node=8 -m pytest tests/model/test_transformers_ulysses.py
```

This ensures the repository maintains compatibility with recent versions of the `transformers` library, which is critical for model loading and training functionality.

**Sources:** [.github/workflows/model.yml:55-73]()

### Flash Attention Versions

The model workflow tests two specific versions of `flash_attn`:

| Version | Installation Method | Test Phase |
|---------|-------------------|------------|
| 2.5.8 | Pre-installed in container | Initial rmpad tests |
| Latest | `pip3 install --upgrade flash_attn --no-build-isolation` | Compatibility validation |

The `--no-build-isolation` flag is used when upgrading to the latest version to ensure the build process can access the container's CUDA toolkit.

**Sources:** [.github/workflows/model.yml:44-50]()

### vLLM Version Testing

The vLLM workflow tests multiple versions of the inference engine:

```mermaid
graph LR
    V054["vLLM 0.5.4<br/>Older stable version"]
    LATEST["Latest vLLM<br/>--upgrade"]
    
    HFTEST["test_vllm_hf_loader.py<br/>8 GPUs"]
    SPMDTEST["test_vllm_spmd.py<br/>4 GPUs"]
    GENTEST["run_gen_qwen05.sh<br/>4 GPUs"]
    
    V054 --> HFTEST
    LATEST --> SPMDTEST
    LATEST --> GENTEST
```

**Version 0.5.4:** Tests Hugging Face loader functionality with 8 GPUs using `torchrun --standalone --nnodes=1 --nproc_per_node=8`.

**Latest Version:** Tests SPMD (Single Program Multiple Data) functionality and Qwen 0.5B generation with 4 GPUs.

**Sources:** [.github/workflows/vllm.yml:42-59]()

## Container Initialization Patterns

### Ray Cluster Management

All training and testing workflows include explicit Ray cluster management:

```bash
ray stop --force
```

This command appears before each test execution to ensure a clean Ray cluster state. Ray is used for distributed training and rollout generation, and stopping it between tests prevents state contamination and resource leaks.

**Sources:** [.github/workflows/e2e_gsm8k.yml:48-86]()

### Checkpoint Cleanup

The GSM8K E2E workflow includes checkpoint cleanup between certain test stages:

```bash
rm -rf ~/ckpt/*
```

This removes accumulated checkpoints after verifying checkpoint loading functionality, freeing disk space for subsequent tests. The cleanup occurs after the "load ckpt from previous step" test at [.github/workflows/e2e_gsm8k.yml:58]().

Similarly, the vLLM workflow cleans up generated test data:

```bash
rm -rf $HOME/data/gen/qwen_05_gen_test.parquet
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:58](), [.github/workflows/vllm.yml:59]()

## Storage Mounts

Container workflows access several host directories for persistent storage:

| Path | Purpose | Usage Pattern |
|------|---------|---------------|
| `~/ckpt/` | Model checkpoints | Written during training, cleaned between tests |
| `~/data/gen/` | Generated outputs | Used for inference tests, cleaned after verification |
| `~/verl-data/` | Preprocessed datasets | Persistent storage for GSM8K and other datasets |

These directories are implicitly mounted from the host filesystem and provide persistent storage across container lifecycles.

**Sources:** [.github/workflows/e2e_gsm8k.yml:58](), [.github/workflows/vllm.yml:58-59]()

## Multi-Container Execution Model

```mermaid
graph TB
    subgraph "Runner: l20-0"
        C1["Container Instance"]
    end
    
    subgraph "Runner: l20-1"
        C2["Container Instance"]
    end
    
    subgraph "Shared Configuration"
        IMG["verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3"]
        ENV["Environment Variables"]
        OPTS["Docker Options"]
    end
    
    IMG --> C1
    IMG --> C2
    ENV --> C1
    ENV --> C2
    OPTS --> C1
    OPTS --> C2
    
    subgraph "Workflow Distribution"
        VLLM_WF["vllm.yml<br/>l20-0"]
        GSM8K_WF["e2e_gsm8k.yml<br/>l20-1"]
        MODEL_WF["model.yml<br/>l20-1"]
    end
    
    VLLM_WF --> C1
    GSM8K_WF --> C2
    MODEL_WF --> C2
```

Different workflows run on different self-hosted runners:
- **l20-0:** vLLM tests
- **l20-1:** GSM8K E2E tests and model compatibility tests

Each workflow spawns a fresh container instance using identical image and configuration. Container instances are isolated and do not share state beyond the mounted host directories.

**Sources:** [.github/workflows/e2e_gsm8k.yml:29](), [.github/workflows/model.yml:27](), [.github/workflows/vllm.yml:28]()

## Container Security Configuration

All workflow files declare explicit permission restrictions:

```yaml
permissions: 
  contents: read
```

This limits the GitHub Actions token to read-only access for repository contents, following the principle of least privilege. Workflows do not require write access to the repository or other elevated permissions.

**Sources:** [.github/workflows/e2e_gsm8k.yml:24-25](), [.github/workflows/model.yml:22-23](), [.github/workflows/vllm.yml:22-23]()

---

# Page: External Service Integrations

# External Service Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_gsm8k.yml](.github/workflows/e2e_gsm8k.yml)
- [.github/workflows/vllm.yml](.github/workflows/vllm.yml)
- [PRM/finetune.py](PRM/finetune.py)

</details>



## Purpose and Scope

This document describes the integration of the PURE repository with external services required for training and evaluation. The system depends on three primary external services: Hugging Face Hub for model and dataset storage, Weights & Biases for experiment tracking, and HTTP/HTTPS proxy configurations for network access. This page covers configuration, authentication, and optimization strategies for each service.

For information about the container environments that host these integrations, see [Container Environments](#5.2). For hardware configuration details, see [Hardware & Self-Hosted Runners](#5.1).

---

## Hugging Face Hub Integration

The PURE repository uses Hugging Face Hub as the primary source for pretrained models, tokenizers, and datasets. All training and evaluation workflows depend on this integration.

### Model and Dataset Loading

The system loads models and datasets directly from Hugging Face Hub using the `transformers` and `datasets` libraries. The integration is implemented throughout the codebase:

| Component | API Used | Configuration Parameters |
|-----------|----------|-------------------------|
| Models | `transformers.AutoModelForTokenClassification.from_pretrained()` | `model_name_or_path`, `cache_dir`, `trust_remote_code` |
| Tokenizers | `transformers.AutoTokenizer.from_pretrained()` | `model_name_or_path`, `cache_dir`, `use_fast`, `trust_remote_code` |
| Datasets | `datasets.load_dataset()` | Dataset identifier, `split` parameter |

**PRM Training Model Loading**

In [PRM/finetune.py:70-75](), the system loads models with caching support:

```python
model = transformers.AutoModelForTokenClassification.from_pretrained(
    model_args.model_name_or_path,  # e.g., "Qwen/Qwen2-0.5B"
    cache_dir=training_args.cache_dir,
    trust_remote_code=True,
    use_cache=False,
)
```

The `trust_remote_code=True` parameter enables loading models that include custom modeling code, which is required for models like Qwen and Deepseek.

**Sources:** [PRM/finetune.py:70-86]()

### HF Transfer Optimization

The system enables `hf_transfer`, a Rust-based library that significantly accelerates downloads from Hugging Face Hub. This is critical for reducing model download times in CI/CD pipelines.

```mermaid
graph LR
    subgraph "CI/CD Environment"
        ENV["Environment Variable<br/>HF_HUB_ENABLE_HF_TRANSFER=1"]
        INSTALL["pip install hf_transfer"]
    end
    
    subgraph "HF Hub Downloads"
        MODEL_DL["Model Download<br/>transformers.from_pretrained()"]
        DATASET_DL["Dataset Download<br/>datasets.load_dataset()"]
    end
    
    subgraph "Hugging Face Hub"
        HF_MODELS["Model Repository<br/>e.g., Qwen/Qwen2-0.5B"]
        HF_DATASETS["Dataset Repository<br/>e.g., trl-lib/math_shepherd"]
    end
    
    ENV --> MODEL_DL
    ENV --> DATASET_DL
    INSTALL --> MODEL_DL
    INSTALL --> DATASET_DL
    
    MODEL_DL --> HF_MODELS
    DATASET_DL --> HF_DATASETS
```

**Configuration in Workflows**

The optimization is configured in all CI/CD workflows:

[.github/workflows/e2e_gsm8k.yml:34]() sets the environment variable:
```yaml
HF_HUB_ENABLE_HF_TRANSFER: 1
```

[.github/workflows/e2e_gsm8k.yml:44]() installs the transfer library:
```bash
pip3 install hf_transfer
```

This pattern is consistent across all workflow files including [.github/workflows/vllm.yml:33]() and [.github/workflows/vllm.yml:43]().

**Sources:** [.github/workflows/e2e_gsm8k.yml:34,44](), [.github/workflows/vllm.yml:33,43]()

### Cache Configuration

The system uses local caching to avoid repeated downloads. The cache directory is configurable through training arguments:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `cache_dir` | Directory for HF cache | `None` (uses HF default `~/.cache/huggingface`) |
| `trust_remote_code` | Allow custom model code | `True` |

The cache is used for both models [PRM/finetune.py:72]() and tokenizers [PRM/finetune.py:83]().

**Sources:** [PRM/finetune.py:25,72,83]()

---

## Weights & Biases Integration

Weights & Biases (WandB) is used for experiment tracking, metrics logging, and model performance monitoring. The integration is configured at the application level.

### Project Configuration

```mermaid
graph TB
    subgraph "Training Process"
        TRAIN_START["train() function<br/>PRM/finetune.py:55"]
        ENV_SET["os.environ['WANDB_PROJECT']<br/>=PRM_Math_Shepherd"]
        TRAINER["PRMTrainer<br/>trl.PRMTrainer"]
    end
    
    subgraph "WandB Service"
        PROJECT["WandB Project<br/>PRM_Math_Shepherd"]
        RUNS["Experiment Runs"]
        METRICS["Metrics & Logs"]
    end
    
    TRAIN_START --> ENV_SET
    ENV_SET --> TRAINER
    TRAINER --> PROJECT
    PROJECT --> RUNS
    PROJECT --> METRICS
```

**Environment Configuration**

The WandB project is configured in [PRM/finetune.py:56]():

```python
os.environ["WANDB_PROJECT"]="PRM_Math_Shepherd"
```

This setting ensures that all training runs are logged to the `PRM_Math_Shepherd` project in Weights & Biases. The `PRMTrainer` from the TRL library automatically integrates with WandB when this environment variable is set.

**Sources:** [PRM/finetune.py:56]()

### Automatic Metrics Logging

The `PRMTrainer` integration automatically logs:
- Training loss per step
- Evaluation metrics
- Learning rate schedules
- Model checkpoints
- System metrics (GPU utilization, memory)

No additional configuration is required beyond setting the `WANDB_PROJECT` environment variable. The trainer's built-in callbacks handle all metric transmission to WandB.

**Sources:** [PRM/finetune.py:92-97]()

---

## Network Proxy Configuration

The infrastructure operates behind corporate proxies, requiring explicit proxy configuration for all external service access.

### Environment Variables

All workflows configure proxy settings using GitHub Secrets:

| Environment Variable | Purpose | Source |
|---------------------|---------|--------|
| `HTTP_PROXY` | HTTP proxy endpoint | `secrets.PROXY_HTTP` |
| `HTTPS_PROXY` | HTTPS proxy endpoint | `secrets.PROXY_HTTPS` |
| `NO_PROXY` | Proxy bypass list | `"localhost,127.0.0.1"` |

**Workflow Configuration Pattern**

The proxy configuration is consistent across all workflow files:

[.github/workflows/e2e_gsm8k.yml:30-33]():
```yaml
env:
  HTTP_PROXY: ${{ secrets.PROXY_HTTP }}
  HTTPS_PROXY: ${{ secrets.PROXY_HTTPS }}
  NO_PROXY: "localhost,127.0.0.1"
```

[.github/workflows/vllm.yml:29-32]() follows the same pattern.

**Sources:** [.github/workflows/e2e_gsm8k.yml:30-33](), [.github/workflows/vllm.yml:29-32]()

### Proxy Bypass for Local Services

The `NO_PROXY` setting ensures that localhost and Ray cluster communication bypass the proxy:

- `localhost` - Local service access
- `127.0.0.1` - Loopback communication
- Ray worker nodes communicate directly without proxy overhead

This is critical for Ray distributed computing performance, as all inter-node communication must avoid proxy latency.

**Sources:** [.github/workflows/e2e_gsm8k.yml:33](), [.github/workflows/vllm.yml:32]()

---

## Integration Architecture

The following diagram shows how external services integrate with the training and evaluation pipeline:

```mermaid
graph TB
    subgraph "PURE Training System"
        TRAIN["PRMTrainer<br/>PRM/finetune.py:92"]
        DATASET_PREP["Dataset Preparation<br/>examples/data_preprocess/gsm8k.py"]
        MODEL_LOAD["Model Loading<br/>AutoModelForTokenClassification"]
    end
    
    subgraph "External Services"
        HF_HUB["Hugging Face Hub<br/>Models & Datasets"]
        WANDB["Weights & Biases<br/>PRM_Math_Shepherd Project"]
    end
    
    subgraph "Network Layer"
        HTTP_PROXY["HTTP_PROXY<br/>secrets.PROXY_HTTP"]
        HTTPS_PROXY["HTTPS_PROXY<br/>secrets.PROXY_HTTPS"]
        HF_TRANSFER["HF_HUB_ENABLE_HF_TRANSFER=1"]
    end
    
    HTTP_PROXY --> HF_HUB
    HTTPS_PROXY --> HF_HUB
    HTTPS_PROXY --> WANDB
    HF_TRANSFER --> HF_HUB
    
    MODEL_LOAD --> HF_HUB
    DATASET_PREP --> HF_HUB
    TRAIN --> WANDB
    
    HF_HUB --> MODEL_LOAD
    HF_HUB --> DATASET_PREP
```

**Sources:** [.github/workflows/e2e_gsm8k.yml:30-34](), [PRM/finetune.py:56,70-86]()

---

## Service Access Patterns

### Model Download Flow

The following table describes the complete flow for downloading models:

| Step | Action | Code Location |
|------|--------|---------------|
| 1. Set HF transfer env | `HF_HUB_ENABLE_HF_TRANSFER: 1` | [.github/workflows/e2e_gsm8k.yml:34]() |
| 2. Install hf_transfer | `pip3 install hf_transfer` | [.github/workflows/e2e_gsm8k.yml:44]() |
| 3. Configure proxy | `HTTP_PROXY`, `HTTPS_PROXY` env vars | [.github/workflows/e2e_gsm8k.yml:30-32]() |
| 4. Call from_pretrained | `AutoModelForTokenClassification.from_pretrained()` | [PRM/finetune.py:70-75]() |
| 5. Cache locally | `cache_dir` parameter | [PRM/finetune.py:72]() |

### Dataset Loading Flow

Dataset preparation occurs before training:

| Step | Action | Code Location |
|------|--------|---------------|
| 1. Configure proxy | `HTTP_PROXY`, `HTTPS_PROXY` env vars | [.github/workflows/e2e_gsm8k.yml:30-32]() |
| 2. Enable HF transfer | `HF_HUB_ENABLE_HF_TRANSFER: 1` | [.github/workflows/e2e_gsm8k.yml:34]() |
| 3. Run preprocessing | `python3 examples/data_preprocess/gsm8k.py` | [.github/workflows/e2e_gsm8k.yml:49]() |
| 4. Load in training | `load_dataset(data_args.train_data_path, split="train")` | [PRM/finetune.py:46]() |

**Sources:** [.github/workflows/e2e_gsm8k.yml:46-49](), [PRM/finetune.py:46-47]()

---

## Authentication and Secrets

### GitHub Secrets

The following secrets must be configured in the GitHub repository for CI/CD workflows:

| Secret Name | Purpose | Used In |
|-------------|---------|---------|
| `PROXY_HTTP` | HTTP proxy URL | All workflow files |
| `PROXY_HTTPS` | HTTPS proxy URL | All workflow files |

Hugging Face and WandB authentication is handled through:
- **Hugging Face**: Default token from `~/.huggingface/token` or `HF_TOKEN` environment variable
- **Weights & Biases**: Default API key from `~/.netrc` or `WANDB_API_KEY` environment variable

**Sources:** [.github/workflows/e2e_gsm8k.yml:31-32](), [.github/workflows/vllm.yml:30-31]()

---

## Container-Level Integration

The Docker container image includes all necessary dependencies for external service integration:

```
verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3
```

This image pre-installs:
- `transformers` library for Hugging Face Hub
- `datasets` library for dataset loading
- WandB integration through TRL
- Network utilities for proxy support

Additional packages installed at runtime:
- `hf_transfer` for optimized downloads [.github/workflows/e2e_gsm8k.yml:44]()

**Sources:** [.github/workflows/e2e_gsm8k.yml:36,44](), [.github/workflows/vllm.yml:35,43]()

---

## Configuration Best Practices

### Performance Optimization

1. **Always enable HF Transfer**: Set `HF_HUB_ENABLE_HF_TRANSFER=1` for faster downloads
2. **Configure cache directory**: Use persistent storage for `cache_dir` to avoid re-downloads
3. **Set appropriate NO_PROXY**: Include all local services to avoid proxy overhead

### Security Considerations

1. **Use GitHub Secrets**: Never hardcode proxy URLs or authentication tokens
2. **Trust remote code selectively**: Only set `trust_remote_code=True` for verified models
3. **Limit NO_PROXY scope**: Only bypass proxy for necessary local services

### Troubleshooting

| Issue | Likely Cause | Solution |
|-------|--------------|----------|
| Model download timeout | Missing proxy config | Verify `HTTP_PROXY` and `HTTPS_PROXY` |
| Slow HF downloads | HF Transfer not enabled | Check `HF_HUB_ENABLE_HF_TRANSFER` and `hf_transfer` installation |
| WandB not logging | Project not set | Verify `WANDB_PROJECT` environment variable |
| Ray connection issues | Proxy interfering | Add Ray ports to `NO_PROXY` |

**Sources:** [.github/workflows/e2e_gsm8k.yml:30-34,44](), [PRM/finetune.py:56]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/yapf_format.yml](.github/workflows/yapf_format.yml)
- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [.style.yapf](.style.yapf)

</details>



## Purpose and Scope

This page provides a comprehensive guide for developers contributing to the PURE repository. It covers the essential development workflow, code standards, and configuration management practices that maintain the quality and consistency of the codebase.

For specific implementation details:
- **Development environment setup** (IDEs, dependencies, virtual environments): See [Development Setup](#6.1)
- **Code formatting rules and automated checks**: See [Code Style & Formatting](#6.2)
- **Repository configuration files and patterns**: See [Configuration Management](#6.3)

For information about the testing infrastructure that validates your contributions: See [CI/CD & Testing Infrastructure](#4) and [Testing Strategy & Architecture](#4.1).

---

## Development Workflow Overview

Contributing to PURE follows a structured workflow that ensures code quality through automated checks and comprehensive testing. The repository enforces standards at multiple stages: pre-commit formatting checks, automated testing on pull requests, and security scanning.

### Development Lifecycle Diagram

```mermaid
graph TD
    Setup["Developer Setup"]
    Clone["Clone Repository"]
    Branch["Create Feature Branch"]
    Develop["Implement Changes"]
    Format["Run YAPF Formatting"]
    LocalTest["Run Local Tests"]
    Commit["Commit Changes"]
    Push["Push to GitHub"]
    
    subgraph "Automated CI/CD Checks"
        FormatCheck["yapf_format.yml<br/>Code Formatting Validation"]
        SanityCheck["sanity.yml<br/>Basic Validation"]
        SecretScan["secrets_scan.yml<br/>Secret Detection"]
        UnitTests["Unit Tests<br/>dataset.yml, ray_test.yml, model.yml"]
        E2ETests["E2E Tests<br/>e2e_gsm8k.yml, e2e_sft.yml, etc."]
        Scorecard["scorecard.yml<br/>Supply Chain Security"]
    end
    
    Review["Code Review"]
    Merge["Merge to Main"]
    
    Setup --> Clone
    Clone --> Branch
    Branch --> Develop
    Develop --> Format
    Format --> LocalTest
    LocalTest --> Commit
    Commit --> Push
    
    Push --> FormatCheck
    Push --> SecretScan
    FormatCheck --> SanityCheck
    SanityCheck --> UnitTests
    UnitTests --> E2ETests
    
    Scorecard -.monitors.-> Push
    
    E2ETests --> Review
    Review --> Merge
    
    Merge -.triggers.-> Scorecard
```

**Sources:** [.github/workflows/yapf_format.yml:1-52]()

---

## Repository Configuration Architecture

The PURE repository uses several configuration files to maintain code quality, manage build processes, and control version control behavior. Understanding these files is essential for effective development.

### Configuration Files Hierarchy

```mermaid
graph TB
    subgraph "Code Quality Configuration"
        StyleYapf[".style.yapf<br/>YAPF formatting rules<br/>Google-based, 120 char limit"]
        YapfWorkflow[".github/workflows/yapf_format.yml<br/>Automated formatting checks<br/>Python 3.12, triggers on .py changes"]
    end
    
    subgraph "Version Control Configuration"
        Gitignore[".gitignore<br/>Exclusion patterns<br/>117 lines of rules"]
    end
    
    subgraph "Documentation Build Configuration"
        ReadTheDocs[".readthedocs.yaml<br/>Sphinx build config<br/>Python 3.11, Rust 1.70"]
        DocsRequirements["docs/requirements-docs.txt<br/>Documentation dependencies"]
    end
    
    subgraph "Excluded Artifacts"
        Checkpoints["*.pt, *.ckpt, checkpoints/<br/>Model artifacts"]
        Outputs["outputs/, wandb/<br/>Training outputs"]
        BuildArtifacts["_build/, dist/, *.egg-info/<br/>Build artifacts"]
        VenvDirs["venv/, ENV/, .venv/<br/>Virtual environments"]
        Cache["__pycache__/, *.pyc<br/>Python cache"]
    end
    
    StyleYapf --> YapfWorkflow
    YapfWorkflow -.validates.-> Gitignore
    
    ReadTheDocs --> DocsRequirements
    
    Gitignore --> Checkpoints
    Gitignore --> Outputs
    Gitignore --> BuildArtifacts
    Gitignore --> VenvDirs
    Gitignore --> Cache
```

**Sources:** [.style.yapf:1-5](), [.github/workflows/yapf_format.yml:1-52](), [.gitignore:1-117](), [.readthedocs.yaml:1-20]()

---

## Code Quality Standards

### YAPF Configuration

The repository enforces consistent code formatting using YAPF (Yet Another Python Formatter) with a Google-based style. Key configuration parameters:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| **Base Style** | `google` | Foundation for formatting rules |
| **Column Limit** | `120` | Maximum line length |
| **Indent Width** | `4` | Spaces per indentation level |
| **Split Arguments** | `true` | Split when comma-terminated |

**Sources:** [.style.yapf:1-5]()

### Automated Formatting Workflow

The `yapf_format.yml` workflow runs automatically on:
- **Triggers:** Push and pull requests to `main` and `v0.2.x` branches
- **Scope:** Any `*.py` file changes or workflow file modifications
- **Python Version:** 3.12
- **Dependencies:** `yapf`, `toml==0.10.2`
- **Execution:** `yapf -r -vv -d --style=./.style.yapf verl tests examples`

The workflow validates formatting in three key directories:
1. `verl/` - Core framework code
2. `tests/` - Test suite implementations
3. `examples/` - Example scripts and data preprocessing

**Sources:** [.github/workflows/yapf_format.yml:1-52]()

---

## Version Control Patterns

### Excluded Artifacts Categories

The `.gitignore` file defines comprehensive exclusion patterns organized by category:

```mermaid
graph LR
    subgraph "Model Artifacts"
        PT["*.pt<br/>PyTorch models"]
        CKPT["*.ckpt<br/>Checkpoints"]
        CKPTDir["checkpoints/<br/>Checkpoint directories"]
        Lock["*.lock<br/>Lock files"]
    end
    
    subgraph "Training Outputs"
        OutputsDir["outputs/<br/>Training results"]
        WandB["wandb/<br/>Experiment tracking"]
        TarGz["*.tar.gz<br/>Compressed archives"]
        Logs["*.log<br/>Log files"]
    end
    
    subgraph "Python Build Artifacts"
        Pycache["__pycache__/<br/>Bytecode cache"]
        PyCompiled["*.py[cod]<br/>Compiled Python"]
        EggInfo["*.egg-info/<br/>Package metadata"]
        Dist["dist/, build/<br/>Distribution artifacts"]
    end
    
    subgraph "Development Environments"
        Venv["venv/, ENV/<br/>Virtual environments"]
        CondaEnv["verl_conda_env.yml<br/>Conda export"]
        Env[".env<br/>Environment variables"]
    end
    
    subgraph "IDE & OS Files"
        VSCode[".vscode/<br/>VS Code settings"]
        Idea[".idea/<br/>PyCharm settings"]
        DSStore[".DS_Store<br/>macOS metadata"]
        Vim["*.swp<br/>Vim swap files"]
    end
    
    subgraph "Documentation Build"
        DocsBuild["docs/_build/, **/_build/<br/>Sphinx output"]
    end
```

**Key Exclusions:**
- **Model artifacts:** `*.pt`, `*.ckpt`, `checkpoints/`, `*.tar.gz`
- **Training outputs:** `outputs/`, `wandb/`, `*.log`
- **Python artifacts:** `__pycache__/`, `*.pyc`, `dist/`, `*.egg-info/`
- **Environments:** `venv/`, `ENV/`, `verl_conda_env.yml`
- **IDE files:** `.vscode/`, `.idea/`, `.DS_Store`
- **Documentation:** `_build/`, `docs/_build/`

**Sources:** [.gitignore:1-117]()

---

## Documentation Build Configuration

### Read the Docs Integration

The repository uses Read the Docs for automated documentation building, configured via `.readthedocs.yaml`:

| Configuration | Value | Details |
|--------------|-------|---------|
| **Configuration Version** | `2` | Read the Docs config format |
| **OS** | `ubuntu-22.04` | Build environment |
| **Python Version** | `3.11` | Documentation build Python |
| **Rust Version** | `1.70` | Required for certain dependencies |
| **Sphinx Config** | `docs/conf.py` | Sphinx configuration location |
| **Requirements** | `docs/requirements-docs.txt` | Documentation dependencies |
| **Package Install** | `method: pip, path: .` | Install PURE package itself |

The build process:
1. Sets up Ubuntu 22.04 environment with Python 3.11 and Rust 1.70
2. Installs documentation dependencies from `docs/requirements-docs.txt`
3. Installs the PURE package using pip
4. Builds Sphinx documentation from `docs/conf.py`

**Sources:** [.readthedocs.yaml:1-20]()

---

## Development Tools Integration

### CI/CD Automation Flow

```mermaid
graph TB
    Developer["Developer"]
    
    subgraph "Local Development Tools"
        LocalYAPF["yapf<br/>Local formatting"]
        LocalTests["pytest<br/>Local test execution"]
        Git["git<br/>Version control"]
    end
    
    subgraph "GitHub Actions Workflows"
        direction TB
        FormatWF["yapf_format.yml<br/>Python 3.12<br/>yapf + toml==0.10.2"]
        SanityWF["sanity.yml<br/>Basic validation"]
        SecretWF["secrets_scan.yml<br/>gitleaks"]
        DatasetWF["dataset.yml<br/>Data preparation"]
        RayWF["ray_test.yml<br/>Distributed computing"]
        ModelWF["model.yml<br/>Model compatibility"]
        VLLMWF["vllm.yml<br/>Inference engine"]
        SandboxWF["sandbox.yml<br/>Experimental features"]
        E2EWorkflows["e2e_*.yml<br/>Complete pipelines<br/>8x L20 GPUs"]
        ScorecardWF["scorecard.yml<br/>OpenSSF security"]
    end
    
    subgraph "External Services"
        HFHub["Hugging Face Hub<br/>Models & datasets"]
        WandB["Weights & Biases<br/>Experiment tracking"]
    end
    
    Developer --> LocalYAPF
    Developer --> LocalTests
    Developer --> Git
    
    Git --> FormatWF
    FormatWF --> SanityWF
    SanityWF --> SecretWF
    SecretWF --> DatasetWF
    DatasetWF --> RayWF
    RayWF --> ModelWF
    ModelWF --> VLLMWF
    VLLMWF --> SandboxWF
    SandboxWF --> E2EWorkflows
    
    ScorecardWF -.monitors.-> Git
    
    E2EWorkflows --> HFHub
    E2EWorkflows --> WandB
```

**Sources:** [.github/workflows/yapf_format.yml:1-52]()

---

## Development Best Practices

### Pre-Commit Checklist

Before committing changes, developers should:

1. **Run YAPF formatting:**
   ```bash
   yapf -r -i --style=./.style.yapf verl tests examples
   ```

2. **Verify formatting compliance:**
   ```bash
   yapf -r -vv -d --style=./.style.yapf verl tests examples
   ```

3. **Run relevant unit tests locally:**
   ```bash
   pytest tests/unit/
   ```

4. **Check for ignored files:**
   - Ensure no model checkpoints (`*.pt`, `*.ckpt`) are staged
   - Verify virtual environments (`venv/`, `ENV/`) are excluded
   - Confirm build artifacts (`dist/`, `*.egg-info/`) are not tracked

### Configuration File Modification Guidelines

| File | When to Modify | Review Process |
|------|---------------|----------------|
| `.style.yapf` | Changing code formatting standards | Requires team consensus; affects all code |
| `.gitignore` | New artifact types to exclude | Standard PR review |
| `.readthedocs.yaml` | Documentation build requirements | Test documentation build locally first |
| `.github/workflows/yapf_format.yml` | YAPF version or workflow changes | Verify on PR branch before merge |

**Sources:** [.style.yapf:1-5](), [.gitignore:1-117](), [.readthedocs.yaml:1-20](), [.github/workflows/yapf_format.yml:1-52]()

---

## Common Development Scenarios

### Adding New Python Files

When adding new `.py` files to the repository:

1. **Automatic Coverage:** Files in `verl/`, `tests/`, or `examples/` are automatically formatted and validated by the YAPF workflow [.github/workflows/yapf_format.yml:51]()

2. **Formatting Requirements:** 
   - Follow Google-based style
   - Maintain 120-character line limit
   - Use 4-space indentation
   - Split arguments when comma-terminated

3. **Workflow Triggers:** Push or PR to `main` or `v0.2.x` branches will trigger formatting checks [.github/workflows/yapf_format.yml:6-19]()

### Managing Training Artifacts

Training produces various artifacts that should not be committed:

- **Model files:** `*.pt`, `*.ckpt`, `*.tar.gz` - Automatically excluded [.gitignore:1]()
- **Checkpoints:** `checkpoints/` directory - Automatically excluded [.gitignore:2]()
- **Training outputs:** `outputs/` directory - Automatically excluded [.gitignore:6]()
- **Experiment tracking:** `wandb/` directory - Automatically excluded [.gitignore:9]()

These patterns ensure that only source code and configuration are version-controlled, while large binary artifacts remain local or in external storage.

### Working with Documentation

Documentation changes trigger the Read the Docs build:

1. **Configuration:** Modify `docs/conf.py` for Sphinx settings
2. **Dependencies:** Add documentation packages to `docs/requirements-docs.txt`
3. **Build Environment:** Ubuntu 22.04 with Python 3.11 and Rust 1.70 [.readthedocs.yaml:6-10]()
4. **Testing:** Build documentation locally before pushing:
   ```bash
   cd docs && make html
   ```

**Sources:** [.gitignore:1-117](), [.readthedocs.yaml:1-20]()

---

## Integration with Testing Infrastructure

The developer workflow seamlessly integrates with the comprehensive testing infrastructure documented in [CI/CD & Testing Infrastructure](#4). After code is pushed:

1. **Pre-commit checks** run first: YAPF formatting [.github/workflows/yapf_format.yml:1-52](), sanity tests, secret scanning
2. **Unit tests** validate components: datasets, Ray, models, vLLM
3. **E2E tests** verify complete training pipelines across multiple configurations
4. **Security monitoring** tracks supply chain risks via OpenSSF Scorecard

This multi-tier validation ensures that contributions maintain the quality and reliability standards of the PURE repository.

**Sources:** [.github/workflows/yapf_format.yml:1-52]()

---

## Summary

The PURE repository maintains code quality through:

- **Automated formatting** via YAPF with Google-based style and 120-character lines
- **Comprehensive exclusion patterns** for artifacts, outputs, and environments
- **Integrated documentation** with Read the Docs using Python 3.11 and Rust 1.70
- **Progressive CI/CD validation** from formatting checks through E2E testing

For detailed setup instructions, code standards, and configuration management, refer to the subsections:
- [Development Setup](#6.1)
- [Code Style & Formatting](#6.2)
- [Configuration Management](#6.3)

**Sources:** [.style.yapf:1-5](), [.gitignore:1-117](), [.readthedocs.yaml:1-20](), [.github/workflows/yapf_format.yml:1-52]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sanity.yml](.github/workflows/sanity.yml)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document provides instructions for setting up a local development environment for the PURE repository. It covers environment configuration, dependency installation, and verification of the development setup. For information about production infrastructure and container environments, see [Infrastructure & Environment](#5). For code formatting standards and pre-commit hooks, see [Code Style & Formatting](#6.2).

## Prerequisites

The PURE repository requires the following prerequisites for development:

| Requirement | Version | Notes |
|------------|---------|-------|
| Python | 3.10 | Required for compatibility with CI pipeline |
| Git | Latest | For repository management |
| CUDA Toolkit | 12.4 (recommended) | Optional, required only for GPU-accelerated training |
| Storage | 50+ GB | For models, datasets, and checkpoints |

**Sources:** [.github/workflows/sanity.yml:30]()

## Repository Setup

### Cloning the Repository

```bash
git clone https://github.com/CJReinforce/PURE.git
cd PURE
```

### Understanding the Directory Structure

The repository follows a modular structure with the following key directories:

```mermaid
graph TB
    ROOT["PURE Repository Root"]
    
    ROOT --> VERL["verl/<br/>Core training framework"]
    ROOT --> TESTS["tests/<br/>Test suites"]
    ROOT --> EXAMPLES["examples/<br/>Training examples"]
    ROOT --> EVAL["eval/<br/>Evaluation scripts"]
    ROOT --> WORKFLOWS[".github/workflows/<br/>CI/CD pipelines"]
    
    TESTS --> E2E["e2e/<br/>End-to-end tests"]
    TESTS --> SANITY["sanity/<br/>Sanity checks"]
    TESTS --> UTILITY["utility/<br/>Utility tests"]
    TESTS --> DISTRO["distro/<br/>Dependency tests"]
    
    EXAMPLES --> DATA_PREP["data_preprocess/<br/>Dataset preparation"]
    EXAMPLES --> SFT["sft/<br/>Fine-tuning examples"]
    
    EVAL --> PROCESS["process_bench.py"]
    EVAL --> BON["bon.py"]
    EVAL --> MR["mr_eval/<br/>PRMBench integration"]
```

**Sources:** [.gitignore:1-117]()

## Environment Setup Options

### Environment Setup Workflow

The following diagram illustrates the three primary approaches for setting up a development environment:

```mermaid
graph LR
    START["Clone Repository"]
    
    START --> VENV["Option 1:<br/>Python venv"]
    START --> CONDA["Option 2:<br/>Conda Environment"]
    START --> DOCKER["Option 3:<br/>Docker Container"]
    
    VENV --> INSTALL["pip install -e ."]
    CONDA --> INSTALL
    DOCKER --> PREBUILT["Pre-configured<br/>verlai/verl image"]
    
    INSTALL --> TESTDEPS["pip install -e .[test]"]
    PREBUILT --> VERIFY["Verify Installation"]
    TESTDEPS --> VERIFY
    
    VERIFY --> SANITY["pytest tests/sanity"]
    VERIFY --> UTILITY["pytest tests/utility"]
```

**Sources:** [.github/workflows/sanity.yml:37-45]()

### Option 1: Python Virtual Environment

The simplest approach for local development uses Python's built-in `venv` module:

```bash
# Create virtual environment
python3.10 -m venv ENV

# Activate virtual environment
source ENV/bin/activate  # On Linux/macOS
# or
ENV\Scripts\activate  # On Windows

# Upgrade pip
pip install --upgrade pip
```

Virtual environment directories (`venv/`, `ENV/`) are automatically excluded from version control.

**Sources:** [.gitignore:95-96]()

### Option 2: Conda Environment

For more complex dependency management, use Conda:

```bash
# Create conda environment
conda create -n pure python=3.10

# Activate environment
conda activate pure

# Install PyTorch with CUDA support (if needed)
conda install pytorch torchvision torchaudio pytorch-cuda=12.4 -c pytorch -c nvidia
```

Note that `verl_conda_env.yml` files are excluded from version control to allow personalized environment configurations.

**Sources:** [.gitignore:10]()

### Option 3: Docker Development Container

For consistency with the CI/CD environment, use the pre-built Docker image:

```bash
# Pull the VERL development image
docker pull verlai/verl:latest

# Run interactive development container
docker run -it --gpus all \
  --shm-size=10g \
  -v $(pwd):/workspace/PURE \
  verlai/verl:latest bash
```

The Docker image includes:
- PyTorch 2.4.0
- CUDA 12.4
- vLLM 0.6.3
- Ray 2.10
- Transformer Engine 1.7

For detailed container specifications, see [Container Environments](#5.2).

**Sources:** High-level architecture documentation

## Installing Dependencies

### Dependency Installation Options

```mermaid
graph TB
    REPO["PURE Repository"]
    
    REPO --> BASE["Base Installation<br/>pip install -e ."]
    REPO --> DEV["Development Installation<br/>pip install -e .[test]"]
    REPO --> MANUAL["Manual Dependencies"]
    
    BASE --> BASE_PKGS["verl framework<br/>PyTorch<br/>transformers<br/>vLLM<br/>Ray"]
    
    DEV --> TEST_PKGS["pytest<br/>pytest-xdist<br/>Coverage tools"]
    DEV --> BASE_PKGS
    
    MANUAL --> TOMLI["tomli<br/>for dependency testing"]
    MANUAL --> OPTIONAL["Optional:<br/>Megatron-LM<br/>DeepSpeed<br/>flash-attn"]
```

**Sources:** [.github/workflows/sanity.yml:38-52]()

### Base Installation

Install the PURE package in editable mode:

```bash
pip install -e .
```

This command:
- Installs the `verl` package in development mode
- Creates symbolic links allowing live code editing
- Installs all core dependencies from `setup.py`

### Development Installation with Test Dependencies

For running tests and contributing to the codebase:

```bash
pip install -e .[test]
```

This installs additional dependencies required for:
- Running the test suite with `pytest`
- Code coverage analysis
- Test utilities and fixtures

**Sources:** [.github/workflows/sanity.yml:38-39]()

### Additional Development Tools

Install supplementary tools for specific workflows:

```bash
# For dependency verification
pip install tomli

# For distributed testing
pip install pytest-xdist

# For code formatting (see Code Style & Formatting)
pip install yapf
```

**Sources:** [.github/workflows/sanity.yml:51]()

## Verifying Installation

### Verification Workflow

The following diagram maps verification commands to their corresponding test components:

```mermaid
graph LR
    VERIFY["Verify Installation"]
    
    VERIFY --> SANITY_CMD["pytest -s -x tests/sanity"]
    VERIFY --> UTILITY_CMD["pytest -s -x tests/utility"]
    VERIFY --> LICENSE_CMD["python3 tests/sanity/check_license.py"]
    VERIFY --> DEPS_CMD["pytest -s -x tests/distro/requirements.py"]
    
    SANITY_CMD --> SANITY_TESTS["tests/sanity/<br/>Basic functionality checks"]
    UTILITY_CMD --> UTIL_TESTS["tests/utility/<br/>Utility function tests"]
    LICENSE_CMD --> LICENSE_CHECK["License header validation"]
    DEPS_CMD --> DEPS_CHECK["Dependency compatibility"]
    
    SANITY_TESTS --> PASS["Installation Verified"]
    UTIL_TESTS --> PASS
    LICENSE_CHECK --> PASS
    DEPS_CHECK --> PASS
```

**Sources:** [.github/workflows/sanity.yml:40-52]()

### Running Sanity Tests

Verify core functionality is working:

```bash
pytest -s -x tests/sanity
```

The `-s` flag enables output capture, and `-x` stops on the first failure. These tests validate:
- Basic package imports
- Configuration parsing
- Core component initialization

**Sources:** [.github/workflows/sanity.yml:40-42]()

### Running Utility Tests

Test utility functions and helpers:

```bash
pytest -s -x tests/utility
```

**Sources:** [.github/workflows/sanity.yml:43-45]()

### Running License Checks

Verify all source files have proper license headers:

```bash
python3 tests/sanity/check_license.py --directory .
```

**Sources:** [.github/workflows/sanity.yml:46-48]()

### Running Dependency Tests

Validate dependency compatibility:

```bash
pip install tomli
pytest -s -x tests/distro/requirements.py
```

**Sources:** [.github/workflows/sanity.yml:50-52]()

## Development Artifacts and Local Files

### Understanding .gitignore Patterns

The repository excludes several categories of development artifacts from version control:

| Category | Patterns | Purpose |
|----------|----------|---------|
| **Python Artifacts** | `__pycache__/`, `*.pyc`, `*.pyo` | Compiled bytecode |
| **Virtual Environments** | `venv/`, `ENV/`, `env/` | Local Python environments |
| **IDE Settings** | `.idea/`, `.vscode/`, `.spyderproject`, `.ropeproject` | IDE-specific configurations |
| **Training Outputs** | `**/checkpoints`, `**/outputs`, `**/wandb` | Training artifacts |
| **Model Files** | `**/*.pt`, `**/*.ckpt`, `**/*.tar.gz` | Large model files |
| **Dataset Cache** | `dataset/*` | Downloaded datasets |
| **Build Artifacts** | `build/`, `dist/`, `*.egg-info/` | Package build outputs |
| **Temporary Files** | `**/playground`, `*.swp`, `*.lock` | Temporary development files |

**Sources:** [.gitignore:1-117]()

### Local Development Directories

During development, you may create these directories locally (all excluded from git):

```bash
# Model checkpoints (see Training System documentation)
~/ckpt/

# Dataset storage (see Evaluation System documentation)
~/verl-data/

# Generated outputs
~/data/gen/

# Experiment tracking
wandb/

# Personal playground for experiments
playground/
```

**Sources:** [.gitignore:2, 6, 8, 9]()

## IDE Configuration

### Recommended IDE Settings

The repository structure supports multiple IDE configurations:

```mermaid
graph TB
    IDES["IDE Configurations"]
    
    IDES --> VSCODE[".vscode/<br/>VS Code settings"]
    IDES --> PYCHARM[".idea/<br/>PyCharm settings"]
    IDES --> VIM["Vim settings<br/>.swp files"]
    IDES --> SPYDER[".spyderproject/<br/>Spyder settings"]
    IDES --> ROPE[".ropeproject/<br/>Rope settings"]
    
    VSCODE --> EXCLUDED["Excluded from git"]
    PYCHARM --> EXCLUDED
    VIM --> EXCLUDED
    SPYDER --> EXCLUDED
    ROPE --> EXCLUDED
    
    EXCLUDED --> PERSONAL["Personal IDE<br/>configurations allowed"]
```

**Sources:** [.gitignore:18, 99, 102, 104-105, 114]()

### VS Code Setup

Create a local `.vscode/settings.json`:

```json
{
  "python.defaultInterpreterPath": "./ENV/bin/python",
  "python.testing.pytestEnabled": true,
  "python.testing.pytestArgs": ["tests"],
  "python.formatting.provider": "yapf",
  "editor.formatOnSave": true
}
```

### PyCharm Setup

1. Open the PURE directory as a project
2. Configure interpreter: File → Settings → Project → Python Interpreter
3. Select the created virtual environment or conda environment
4. Mark `verl/` as Sources Root

### Common IDE Exclusions

All IDE-specific directories are gitignored, allowing developers to use their preferred tools without affecting version control.

**Sources:** [.gitignore:104-105]()

## Common Development Workflows

### Running Tests Locally

```bash
# Run all tests
pytest tests/

# Run specific test category
pytest tests/sanity/
pytest tests/utility/

# Run with verbose output
pytest -v tests/

# Run with coverage
pytest --cov=verl tests/
```

### Working with Checkpoints

Checkpoint files (`.pt`, `.ckpt`) are excluded from git. Store them in:
- Local: `~/ckpt/` or project's `checkpoints/`
- Shared: Use external storage or model hubs

**Sources:** [.gitignore:1, 2, 5]()

### Managing Dependencies

When adding new dependencies:

1. Update `setup.py` or `pyproject.toml`
2. Run dependency tests: `pytest tests/distro/requirements.py`
3. Verify sanity tests still pass

**Sources:** [.github/workflows/sanity.yml:50-52]()

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Import errors | Missing dependencies | Run `pip install -e .[test]` |
| CUDA not found | CUDA toolkit not installed | Install CUDA 12.4 or use CPU-only PyTorch |
| Test failures | Environment mismatch | Verify Python 3.10 is used |
| Permission errors | Virtual environment not activated | Activate environment before installing |

### Verifying GPU Access

```bash
# Check PyTorch can see GPUs
python -c "import torch; print(torch.cuda.is_available())"
python -c "import torch; print(torch.cuda.device_count())"
```

## Next Steps

After setting up your development environment:

- Review [Code Style & Formatting](#6.2) for coding standards
- Understand [Configuration Management](#6.3) for managing config files
- Explore [Testing Strategy & Architecture](#4.1) to understand the test suite
- Review [Training System](#2) documentation to understand training workflows
- Check [Infrastructure & Environment](#5) for production deployment details

**Sources:** Table of contents structure

---

# Page: Code Style & Formatting

# Code Style & Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sanity.yml](.github/workflows/sanity.yml)
- [.github/workflows/yapf_format.yml](.github/workflows/yapf_format.yml)
- [.style.yapf](.style.yapf)

</details>



## Purpose and Scope

This document describes the code style standards and formatting practices enforced in the PURE repository. It covers the YAPF configuration, automated formatting workflows, and validation processes that ensure code consistency across the codebase. For information about general development setup, see [Development Setup](#6.1). For broader quality assurance and security checks beyond formatting, see [Quality Assurance & Security](#4.4).

The PURE repository maintains strict code formatting standards enforced through automated workflows that run on every push and pull request. The primary formatting tool is YAPF (Yet Another Python Formatter) with a custom Google-based style configuration.

---

## YAPF Configuration

The repository uses YAPF with a custom style configuration defined in `.style.yapf`. The configuration is based on Google's Python style guide with specific modifications for the project's needs.

### Style Configuration

| Configuration Parameter | Value | Description |
|------------------------|-------|-------------|
| `based_on_style` | `google` | Base style guide (Google Python Style) |
| `column_limit` | `120` | Maximum line length in characters |
| `indent_width` | `4` | Number of spaces for indentation |
| `split_arguments_when_comma_terminated` | `true` | Split function arguments when comma-terminated |

**Sources:** [.style.yapf:1-5]()

The 120-character column limit provides a balance between readability and accommodating complex machine learning code that often includes long variable names and nested structures. The 4-space indentation width follows Python's PEP 8 standard while the Google-based style ensures consistency with common industry practices.

---

## Automated Formatting Enforcement

### YAPF Formatting Workflow

The repository implements automated YAPF formatting checks through a GitHub Actions workflow that validates code formatting on every change.

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to main/v0.2.x"]
        PR["Pull Request to main/v0.2.x"]
    end
    
    subgraph "File Filters"
        PY_FILES["**/*.py files"]
        WORKFLOW_FILE["yapf_format.yml"]
    end
    
    subgraph "Workflow Execution"
        CHECKOUT["Checkout Code<br/>actions/checkout@v4.2.2"]
        SETUP["Setup Python 3.12<br/>actions/setup-python@v5.3.0"]
        INSTALL["Install Dependencies<br/>pip install yapf toml"]
        RUN["Run YAPF Check<br/>yapf -r -vv -d"]
    end
    
    subgraph "Validation Scope"
        VERL["verl/ directory"]
        TESTS["tests/ directory"]
        EXAMPLES["examples/ directory"]
    end
    
    PUSH --> PY_FILES
    PR --> PY_FILES
    PUSH --> WORKFLOW_FILE
    PR --> WORKFLOW_FILE
    
    PY_FILES --> CHECKOUT
    WORKFLOW_FILE --> CHECKOUT
    
    CHECKOUT --> SETUP
    SETUP --> INSTALL
    INSTALL --> RUN
    
    RUN --> VERL
    RUN --> TESTS
    RUN --> EXAMPLES
```

**YAPF Workflow Execution Flow**

**Sources:** [.github/workflows/yapf_format.yml:1-52]()

The workflow configuration ensures that:

1. **Python Version**: Uses Python 3.12 for consistency in formatting behavior across different environments [.github/workflows/yapf_format.yml:30]()
2. **Dependencies**: Installs `yapf` and `toml==0.10.2` for parsing the style configuration [.github/workflows/yapf_format.yml:46-48]()
3. **Execution Command**: Runs `yapf -r -vv -d --style=./.style.yapf verl tests examples` [.github/workflows/yapf_format.yml:51]()

### YAPF Command-Line Arguments

| Argument | Purpose |
|----------|---------|
| `-r` | Recursive: Process all subdirectories |
| `-vv` | Very verbose: Show detailed formatting information |
| `-d` | Diff mode: Show formatting differences without modifying files |
| `--style=./.style.yapf` | Use the custom style configuration file |

The `-d` (diff) flag is critical as it causes the workflow to fail if any formatting violations are detected, preventing improperly formatted code from being merged.

**Sources:** [.github/workflows/yapf_format.yml:51]()

---

## Sanity and License Checks

In addition to formatting, the repository enforces several sanity checks that complement the code style validation.

```mermaid
graph LR
    subgraph "Sanity Workflow Triggers"
        PUSH_S["Push to main/v0.2.x<br/>on .py files"]
        PR_S["Pull Request<br/>on .py files"]
    end
    
    subgraph "Test Execution"
        INSTALL_S["Install Repository<br/>pip install -e .[test]"]
        SANITY["Sanity Tests<br/>pytest tests/sanity"]
        UTILITY["Utility Tests<br/>pytest tests/utility"]
        LICENSE["License Check<br/>check_license.py"]
        DEPEND["Dependency Test<br/>requirements.py"]
    end
    
    subgraph "Validation Targets"
        SANITY_DIR["tests/sanity/"]
        UTILITY_DIR["tests/utility/"]
        ALL_FILES["All .py files"]
        DEPS["pyproject.toml"]
    end
    
    PUSH_S --> INSTALL_S
    PR_S --> INSTALL_S
    
    INSTALL_S --> SANITY
    INSTALL_S --> UTILITY
    INSTALL_S --> LICENSE
    INSTALL_S --> DEPEND
    
    SANITY --> SANITY_DIR
    UTILITY --> UTILITY_DIR
    LICENSE --> ALL_FILES
    DEPEND --> DEPS
```

**Sanity Workflow Validation Pipeline**

**Sources:** [.github/workflows/sanity.yml:1-53]()

### Sanity Workflow Steps

1. **Repository Installation**: Installs the repository with test dependencies using `pip install -e .[test]` [.github/workflows/sanity.yml:39]()
2. **Sanity Tests**: Executes pytest on `tests/sanity` directory [.github/workflows/sanity.yml:42]()
3. **Utility Tests**: Executes pytest on `tests/utility` directory [.github/workflows/sanity.yml:45]()
4. **License Validation**: Runs `check_license.py` to verify license headers in all Python files [.github/workflows/sanity.yml:48]()
5. **Dependency Testing**: Validates dependencies using `tests/distro/requirements.py` [.github/workflows/sanity.yml:52]()

The sanity workflow uses Python 3.10 [.github/workflows/sanity.yml:30](), ensuring compatibility with the minimum supported Python version.

**Sources:** [.github/workflows/sanity.yml:26-52]()

---

## Workflow Triggers and Permissions

Both formatting and sanity workflows share a common trigger pattern and security configuration.

### Trigger Configuration

| Trigger Type | Branches | Path Filters |
|--------------|----------|--------------|
| `push` | `main`, `v0.2.x` | `**/*.py`, workflow YAML file |
| `pull_request` | `main`, `v0.2.x` | `**/*.py`, workflow YAML file |

This configuration ensures that formatting checks only run when Python files or the workflow definitions themselves are modified, optimizing CI/CD resource usage.

**Sources:** [.github/workflows/yapf_format.yml:3-19](), [.github/workflows/sanity.yml:3-19]()

### Security Permissions

Both workflows declare minimal permissions following the principle of least privilege:

```yaml
permissions: 
  contents: read
```

This read-only access prevents the workflows from modifying repository contents, reducing security risks from compromised actions or supply chain attacks.

**Sources:** [.github/workflows/yapf_format.yml:21-23](), [.github/workflows/sanity.yml:21-23]()

---

## Running Formatting Locally

Developers can run the same formatting checks locally before committing code to avoid CI failures.

### Local YAPF Installation

```bash
# Install YAPF and dependencies
pip install yapf toml==0.10.2
```

### Checking Formatting (Dry Run)

To check formatting without modifying files (same as CI):

```bash
yapf -r -vv -d --style=./.style.yapf verl tests examples
```

This command will:
- Print formatting differences to stdout
- Exit with non-zero status if formatting violations exist
- Leave all files unchanged

### Applying Formatting

To automatically format all files:

```bash
yapf -r -i --style=./.style.yapf verl tests examples
```

The `-i` flag performs in-place formatting, modifying files to match the style configuration.

### Formatting Specific Files

To format individual files or directories:

```bash
# Format a single file
yapf -i --style=./.style.yapf path/to/file.py

# Format a specific directory
yapf -r -i --style=./.style.yapf verl/trainer/
```

**Sources:** [.github/workflows/yapf_format.yml:44-51]()

---

## Integration with Development Workflow

```mermaid
graph TB
    subgraph "Developer Actions"
        CODE["Write/Modify Python Code"]
        LOCAL["Run Local YAPF Check"]
        COMMIT["Commit Changes"]
        PUSH["Push to Remote"]
    end
    
    subgraph "Automated Validation"
        YAPF_WF["yapf_format.yml<br/>YAPF Formatting Check"]
        SANITY_WF["sanity.yml<br/>Sanity + License Checks"]
    end
    
    subgraph "Validation Results"
        PASS["✓ Checks Pass<br/>PR Approved for Merge"]
        FAIL["✗ Checks Fail<br/>Fix Formatting Issues"]
    end
    
    CODE --> LOCAL
    LOCAL --> COMMIT
    COMMIT --> PUSH
    
    PUSH --> YAPF_WF
    PUSH --> SANITY_WF
    
    YAPF_WF --> PASS
    YAPF_WF --> FAIL
    SANITY_WF --> PASS
    SANITY_WF --> FAIL
    
    FAIL --> CODE
```

**Developer Workflow with Formatting Validation**

The formatting checks are positioned as early gates in the CI/CD pipeline, failing fast before more expensive end-to-end tests run. This ensures that formatting issues are caught immediately and don't waste computational resources on tests that would be invalidated by code changes.

**Sources:** [.github/workflows/yapf_format.yml:1-52](), [.github/workflows/sanity.yml:1-53]()

---

## Scope of Formatting Enforcement

The YAPF formatting is enforced across three primary directories:

1. **`verl/`**: Core framework implementation including trainers, algorithms, and utilities
2. **`tests/`**: All test suites including unit tests, integration tests, and E2E tests
3. **`examples/`**: Example scripts and data preprocessing utilities

Files outside these directories (such as scripts in `.github/workflows/`, documentation, or configuration files) are not subject to YAPF formatting but may have their own style requirements.

**Sources:** [.github/workflows/yapf_format.yml:51]()

---

## Best Practices

### Pre-Commit Hooks

While not currently configured in the repository, developers can set up local pre-commit hooks to automatically format code before committing:

```bash
# Create .git/hooks/pre-commit
#!/bin/bash
yapf -r -i --style=./.style.yapf verl tests examples
git add -u
```

### IDE Integration

Most Python IDEs support YAPF integration:

- **PyCharm/IntelliJ**: Configure YAPF as the external tool with the `.style.yapf` configuration
- **VS Code**: Install the Python extension and configure `python.formatting.provider` to `yapf`
- **Vim/Neovim**: Use plugins like `vim-autoformat` with YAPF

### Formatting Philosophy

The repository follows these formatting principles:

1. **Consistency over personal preference**: All code must follow the same style
2. **Automation over manual review**: Formatting is checked automatically, not through human code review
3. **Fail fast**: Formatting violations block PRs early in the pipeline
4. **Local-first**: Developers should catch formatting issues before pushing

**Sources:** [.github/workflows/yapf_format.yml:1-52](), [.style.yapf:1-5]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)

</details>



## Purpose and Scope

This document covers the repository-level configuration files that control version control behavior and documentation generation in the PURE repository. It focuses on two primary configuration files: `.gitignore` for Git version control exclusion patterns, and `.readthedocs.yaml` for Read the Docs documentation build specifications.

For information about training configuration options (rmpad, sequence parallelism, etc.), see [Training Configurations](#2.6). For development environment setup including Conda and virtual environments, see [Development Setup](#6.1). For code formatting configuration, see [Code Style & Formatting](#6.2).

---

## Git Ignore Configuration

The [.gitignore:1-117]() file defines patterns for files and directories that should be excluded from version control. This prevents temporary files, build artifacts, and large model files from being committed to the repository.

### Ignore Pattern Categories

The `.gitignore` file organizes exclusion patterns into several functional categories:

```mermaid
graph TB
    subgraph "Training Artifacts"
        PT["**/*.pt<br/>PyTorch model files"]
        CKPT["**/*.ckpt<br/>Training checkpoints"]
        CHKDIR["**/checkpoints<br/>Checkpoint directories"]
        TGZS["**/*.tar.gz<br/>Compressed archives"]
    end
    
    subgraph "Output & Logs"
        OUTPUTS["**/outputs<br/>Training outputs"]
        WANDB["**/wandb<br/>W&B tracking data"]
        BUILD["**/_build/<br/>Build artifacts"]
        WGETLOG["**/wget-log<br/>Download logs"]
    end
    
    subgraph "Python Runtime"
        PYCACHE["__pycache__/<br/>Bytecode cache"]
        PYCO["*.py[cod]<br/>Compiled Python"]
        PYCLS["*$py.class<br/>Python classes"]
        EGGINFO["*.egg-info/<br/>Package metadata"]
    end
    
    subgraph "Development Tools"
        IDEA[".idea/<br/>IDE settings"]
        VSCODE[".vscode<br/>VSCode config"]
        IPYNB[".ipynb_checkpoints<br/>Jupyter checkpoints"]
        VIM["*.swp<br/>Vim swap files"]
    end
    
    subgraph "Environment Files"
        VENV["venv/<br/>Virtual environments"]
        ENV[".env<br/>Environment variables"]
        CONDAYML["verl_conda_env.yml<br/>Conda export"]
        PYVERSION[".python-version<br/>Python version"]
    end
    
    subgraph "Test & Coverage"
        HTMLCOV["htmlcov/<br/>Coverage reports"]
        COVERAGE[".coverage<br/>Coverage data"]
        PYTEST[".pytest_cache<br/>Pytest cache"]
        TOX[".tox/<br/>Tox environments"]
    end
    
    GIT[".gitignore"] --> PT
    GIT --> OUTPUTS
    GIT --> PYCACHE
    GIT --> IDEA
    GIT --> VENV
    GIT --> HTMLCOV
```

**Diagram: Git Ignore Pattern Categories**

### Critical Training Artifacts

The most important exclusions prevent large model files from being committed:

| Pattern | Purpose | Typical Size |
|---------|---------|--------------|
| `**/*.pt` | PyTorch model weights | 100MB - 30GB+ |
| `**/*.ckpt` | Training checkpoints | 1GB - 50GB+ |
| `**/checkpoints` | Checkpoint directories | Multi-GB |
| `**/wandb` | Weights & Biases tracking data | Variable |
| `**/outputs` | Training output files | Variable |

These patterns are crucial because model files can easily exceed several gigabytes, making them inappropriate for Git version control. Models should instead be stored on Hugging Face Hub or local storage as documented in [External Service Integrations](#5.3).

### Python Development Exclusions

Standard Python development artifacts are excluded to keep the repository clean:

- **Bytecode**: `__pycache__/`, `*.py[cod]`, `*$py.class` [.gitignore:13-15]()
- **Distribution**: `build/`, `dist/`, `*.egg-info/`, `*.egg` [.gitignore:25-38]()
- **Virtual Environments**: `venv/`, `ENV/`, `env/` [.gitignore:24,95-96]()
- **IDE Settings**: `.idea/`, `.vscode`, `.spyderproject`, `.ropeproject` [.gitignore:18,105,99,102]()

### Test and Coverage Artifacts

Testing infrastructure generates files that should not be committed:

```
htmlcov/
.tox/
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
.hypothesis/
```

These patterns [.gitignore:51-59]() ensure that test coverage reports and cached test data remain local to each developer's environment.

### Special Exclusions

Several project-specific patterns are defined:

- `dataset/*` [.gitignore:16]() - Prevents dataset files from being committed (datasets should be downloaded via scripts)
- `**/playground` [.gitignore:8]() - Excludes experimental/scratch directories
- `*.lock` [.gitignore:117]() - Excludes lock files (likely pip or poetry lock files)
- `verl_conda_env.yml` [.gitignore:10]() - Excludes Conda environment export files

**Sources:** [.gitignore:1-117]()

---

## Documentation Build Configuration

The [.readthedocs.yaml:1-20]() file configures how Read the Docs builds and hosts the project documentation. This file uses Read the Docs configuration file format version 2.

### Build Environment Specification

The build environment is precisely defined to ensure reproducible documentation builds:

```mermaid
graph LR
    subgraph "Build Platform"
        OS["ubuntu-22.04<br/>Operating System"]
    end
    
    subgraph "Language Runtimes"
        PYTHON["python: 3.11<br/>Python Runtime"]
        RUST["rust: 1.70<br/>Rust Toolchain"]
    end
    
    subgraph "Documentation Generator"
        SPHINX["Sphinx<br/>docs/conf.py"]
    end
    
    subgraph "Dependencies"
        DOCREQS["docs/requirements-docs.txt<br/>Documentation packages"]
        PKGINSTALL["pip install .<br/>Package installation"]
    end
    
    subgraph "Output"
        HTML["HTML Documentation<br/>Published Site"]
    end
    
    OS --> PYTHON
    OS --> RUST
    PYTHON --> SPHINX
    PYTHON --> DOCREQS
    PYTHON --> PKGINSTALL
    DOCREQS --> SPHINX
    PKGINSTALL --> SPHINX
    SPHINX --> HTML
```

**Diagram: Read the Docs Build Pipeline**

### Build Configuration Details

#### Operating System and Tools

The build uses Ubuntu 22.04 with specific language versions [.readthedocs.yaml:6-10]():

```yaml
build:
  os: ubuntu-22.04
  tools:
    python: "3.11"
    rust: "1.70"
```

- **Python 3.11**: Required for building documentation and running Sphinx
- **Rust 1.70**: Likely required for certain Python dependencies with native Rust extensions (potentially used by tokenizers or other performance-critical packages)

#### Sphinx Configuration

The documentation uses Sphinx as the documentation generator [.readthedocs.yaml:12-13]():

```yaml
sphinx:
  configuration: docs/conf.py
```

The Sphinx configuration file `docs/conf.py` controls documentation structure, themes, extensions, and build behavior. This file is not included in the provided sources but is referenced as the primary Sphinx configuration.

#### Python Dependencies

Two installation methods are specified [.readthedocs.yaml:15-19]():

1. **Documentation Requirements**: Installs packages specifically needed for documentation generation from `docs/requirements-docs.txt`
2. **Package Installation**: Installs the PURE package itself using pip in editable mode

```yaml
python:
  install:
    - requirements: docs/requirements-docs.txt
    - method: pip
      path: .
```

This two-stage installation ensures that:
- Documentation tools (Sphinx themes, extensions) are available
- The package code can be imported by autodoc for API documentation

### Configuration File Structure

The complete configuration structure can be visualized as:

```mermaid
graph TD
    ROOT[".readthedocs.yaml<br/>Root Configuration"]
    
    VERSION["version: 2<br/>Config Format"]
    BUILD["build:<br/>Build Settings"]
    SPHINX["sphinx:<br/>Doc Generator"]
    PYTHON["python:<br/>Dependencies"]
    
    BUILDOS["os: ubuntu-22.04"]
    BUILDTOOLS["tools:"]
    TOOLSPY["python: 3.11"]
    TOOLSRUST["rust: 1.70"]
    
    SPHINXCONF["configuration: docs/conf.py"]
    
    PYINSTALL["install:"]
    PYREQS["requirements: docs/requirements-docs.txt"]
    PYPIP["method: pip, path: ."]
    
    ROOT --> VERSION
    ROOT --> BUILD
    ROOT --> SPHINX
    ROOT --> PYTHON
    
    BUILD --> BUILDOS
    BUILD --> BUILDTOOLS
    BUILDTOOLS --> TOOLSPY
    BUILDTOOLS --> TOOLSRUST
    
    SPHINX --> SPHINXCONF
    
    PYTHON --> PYINSTALL
    PYINSTALL --> PYREQS
    PYINSTALL --> PYPIP
```

**Diagram: Read the Docs Configuration Structure**

**Sources:** [.readthedocs.yaml:1-20]()

---

## Configuration Files Overview

The following table summarizes all configuration files managed in the repository root:

| File | Purpose | Key Settings | Documentation |
|------|---------|-------------|---------------|
| `.gitignore` | Version control exclusions | 117 patterns across 6 categories | This page |
| `.readthedocs.yaml` | Documentation build | Ubuntu 22.04, Python 3.11, Rust 1.70, Sphinx | This page |
| `pyproject.toml` | Python package metadata | Not provided in sources | N/A |
| `setup.py` or `setup.cfg` | Package installation | Not provided in sources | N/A |

### Configuration Management Workflow

When modifying configuration files, follow this workflow:

```mermaid
graph TD
    START["Developer Modifies Config"]
    
    GITIGNORE{"Modifying<br/>.gitignore?"}
    READTHEDOCS{"Modifying<br/>.readthedocs.yaml?"}
    
    GITCHECK["Verify no large files<br/>accidentally committed"]
    GITTEST["git status<br/>Check untracked files"]
    
    RTDCHECK["Test documentation build<br/>locally if possible"]
    RTDPUSH["Push to branch"]
    RTDWAIT["Wait for RTD preview build"]
    
    COMMIT["Commit changes"]
    PR["Create Pull Request"]
    CI["CI validates<br/>sanity.yml, etc."]
    
    MERGE["Merge to main"]
    DEPLOY["Auto-deploy documentation"]
    
    START --> GITIGNORE
    START --> READTHEDOCS
    
    GITIGNORE --> GITCHECK
    GITCHECK --> GITTEST
    GITTEST --> COMMIT
    
    READTHEDOCS --> RTDCHECK
    RTDCHECK --> COMMIT
    
    COMMIT --> PR
    PR --> CI
    CI --> MERGE
    MERGE --> DEPLOY
```

**Diagram: Configuration Change Workflow**

### Best Practices

When managing configuration files:

1. **`.gitignore` Updates**:
   - Test locally with `git status` to verify no important files are excluded
   - Add patterns for new artifact types before they appear in commits
   - Group related patterns with comments for maintainability

2. **`.readthedocs.yaml` Updates**:
   - Test documentation builds locally when possible
   - Use specific version pins for reproducibility
   - Verify all dependencies are included in `docs/requirements-docs.txt`

3. **Version Control**:
   - Never add generated files or build artifacts to version control
   - Keep sensitive information (API keys, passwords) out of all tracked files
   - Use environment variables (`.env` files) for local configuration, which are excluded by [.gitignore:92]()

**Sources:** [.gitignore:1-117](), [.readthedocs.yaml:1-20]()

---

## Related Configuration

While this page covers repository-level configuration files, other configuration aspects are documented elsewhere:

- **Training Configuration**: Model architectures, hyperparameters, optimization strategies - see [Training Configurations](#2.6)
- **Development Environment**: Conda environments, virtual environments, IDE setup - see [Development Setup](#6.1)
- **Code Formatting**: YAPF configuration and automated formatting - see [Code Style & Formatting](#6.2)
- **CI/CD Configuration**: GitHub Actions workflow files - see [CI/CD & Testing Infrastructure](#4)
- **Container Configuration**: Docker images and environment variables - see [Container Environments](#5.2)

**Sources:** [.gitignore:1-117](), [.readthedocs.yaml:1-20]()