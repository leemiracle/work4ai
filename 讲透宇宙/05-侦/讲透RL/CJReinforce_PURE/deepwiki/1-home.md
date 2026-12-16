<!-- source: DeepWiki mcp.deepwiki.com · repo CJReinforce/PURE · page 1 Home · fetched 2026-12-07 -->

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

