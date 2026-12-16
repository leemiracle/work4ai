# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



MiniMind is an educational LLM training framework designed to demonstrate the complete lifecycle of building decoder-only transformer models entirely from scratch [README.md:34-36](). The project enables training ultra-small language models ranging from 26M to 198M parameters using native PyTorch implementations, avoiding high-level abstractions from heavy wrapper libraries [README.md:34-38](). 

**Design Philosophy**: All core algorithms are implemented from scratch to maximize educational transparency. Training code in `trainer/` includes native implementations of pretraining, SFT, LoRA, DPO, PPO, GRPO, and Agentic RL without third-party framework wrappers [README.md:38-40](), [README.md:91-91]().

**Resource Requirements**: The standard "minimind-3" configuration (64M parameters) can be trained from scratch in approximately 2 hours on a single NVIDIA RTX 3090 GPU for a cost of ~3 RMB [README.md:34-35](), [README.md:42-42]().

**Architecture**: The current version (v3) aligns with the `Qwen3 / Qwen3-MoE` ecosystem, supporting both Dense and Mixture-of-Experts (MoE) variants [README.md:87-87](), [README.md:121-121]().

Sources: [README.md:34-42](), [README.md:85-98](), [README.md:118-131]()

## Key Features

1.  **Native PyTorch Implementation**: Core training loops for Pretrain, SFT, DPO, PPO, and GRPO are written from scratch [README.md:89-91]().
2.  **Advanced Training Paradigms**: Supports Reinforcement Learning from AI Feedback (RLAIF) via PPO, GRPO, and CISPO, as well as Agentic RL for multi-turn tool-use [README.md:122-126]().
3.  **Qwen3 Compatibility**: Model structures are compatible with mainstream inference engines like `llama.cpp`, `vLLM`, and `ollama` via format conversion [README.md:92-92](), [README.md:121-121]().
4.  **Integrated Tool-Use & Reasoning**: Native support for `<think>`, `<tool_call>`, and `<tool_response>` tags within the tokenizer and training pipeline [README.md:88-88](), [README.md:128-128]().
5.  **Distributed Infrastructure**: Supports DDP and DeepSpeed training with experiment tracking via WandB or SwanLab [README.md:93-93]().
6.  **Context Extension**: Implements YaRN algorithm for RoPE long-text extrapolation [README.md:94-94]().

Sources: [README.md:85-98](), [README.md:118-131](), [README.md:137-145]()

## System Architecture

### Training and Deployment Flow

The following diagram bridges the high-level training stages to specific code entities and data files.

Title: MiniMind Code Entity Map
```mermaid
graph TB
    subgraph "Data_And_Tokenization"
        RAW_DATA["pretrain_t2t.jsonl"]
        TOKENIZER["model/LMConfig.py:LMConfig"]
        DATASET["dataset.py:SFTDataset"]
        RAW_DATA --> DATASET
        TOKENIZER --> DATASET
    end

    subgraph "Model_Core"
        DENSE["model/model.py:Transformer"]
        MOE["model/model_moe.py:Transformer"]
        LORA["model/model_lora.py:LoRA"]
    end

    subgraph "Training_Logic"
        T_PT["trainer/train_pretrain.py"]
        T_SFT["trainer/train_full_sft.py"]
        T_RL["trainer/train_grpo.py"]
        T_LORA["trainer/train_lora.py"]
        
        DATASET --> T_PT
        DATASET --> T_SFT
        T_PT --> DENSE
        T_SFT --> MOE
        T_RL --> DENSE
        T_LORA --> LORA
    end

    subgraph "Inference_And_Serving"
        CONV["scripts/convert_model.py"]
        API["scripts/serve_openai_api.py"]
        WEB["scripts/web_demo.py"]
        
        T_SFT --> CONV
        CONV --> API
        CONV --> WEB
    end
```

Sources: [README.md:85-98](), [README.md:118-131](), [model/model.py:1-50](), [trainer/train_agent.py:1-50]()

### Training Stage Hierarchy

The project follows a tiered training strategy, progressing from raw token prediction to instruction following and complex reasoning.

Title: MiniMind Training Progression
```mermaid
graph LR
    subgraph "Stages"
        PT["trainer/train_pretrain.py"]
        SFT["trainer/train_full_sft.py"]
        DPO["trainer/train_dpo.py"]
        GRPO["trainer/train_grpo.py"]
        AGENT["trainer/train_agent.py"]
    end

    PT --> SFT
    SFT --> DPO
    SFT --> GRPO
    SFT --> AGENT
```

Sources: [README.md:89-89](), [README.md:122-126](), [trainer/train_pretrain.py:1-20](), [trainer/train_full_sft.py:1-20]()

## Model Variants (v3)

MiniMind-3 introduces updated configurations aligned with modern ecosystem standards [README.md:121-121]():

| Model | Params | Type | Architecture Details |
| :--- | :--- | :--- | :--- |
| **minimind-3** | 64M | Dense | 8 layers, 768 hidden dim, GQA [README.md:103-103]() |
| **minimind-3-moe** | 198M (A64M) | MoE | 8 layers, 4 experts, no shared expert [README.md:104-104](), [README.md:121-121]() |

All v3 models utilize a BPE + ByteLevel tokenizer with a 6,400 vocabulary size and integrated special tokens for thinking and tool calls [README.md:128-128]().

Sources: [README.md:101-111](), [README.md:118-131]()

## Child Documentation Pages

For detailed operational guides, structural deep dives, and environment setups, refer to the child pages:
- For hardware requirements and software dependencies, see [System Requirements](#1.1).
- For step-by-step setup and environment configuration, see [Installation and Setup](#1.2).
- For an explanation of directory layouts and module locations, see [Project Structure](#1.3).
- For the fastest path to training a functional model, see [Quick Start Guide](#1.4).
- For cost-quality trade-offs and training tier strategies, see [Training Strategies](#1.5).

Sources: [README.md:34-42](), [README.md:85-98]()

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document specifies the hardware and software requirements for training and deploying MiniMind language models. It covers minimal requirements for basic inference, recommended configurations for training different model scales (Dense and MoE), and production deployment specifications.

For installation procedures and dependency setup, see **1.2 Installation and Setup**. For details on specific model architectures and their computational characteristics, see **2.3 Model Variants**.

---

## Overview

MiniMind supports a wide range of hardware configurations, from minimal setups capable of inference-only operation to multi-GPU training clusters. The framework is designed to be accessible on consumer-grade hardware while scaling efficiently to production environments.

**Key Design Principles:**
- **Accessibility**: Smallest model (~64M parameters) runs inference on <1GB VRAM [README.md:34-35]().
- **Scalability**: Supports single GPU to multi-GPU distributed training via DDP [README.md:93-93]().
- **Native Implementation**: Core algorithms are implemented in native PyTorch without high-level abstractions [README.md:38-38]().

Sources: [README.md:34-43](), [README.md:75-81]()

---

## Hardware Requirements

### Minimum Requirements (Inference Only)

These specifications support running pre-trained MiniMind models for inference without training capabilities.

| Component | Specification | Notes |
|-----------|--------------|-------|
| **CPU** | Any modern x86_64 processor | 2+ cores recommended |
| **RAM** | 4 GB | Sufficient for 64M model inference |
| **GPU** | NVIDIA GPU with 1 GB VRAM (optional) | Or CPU-only mode via llama.cpp |
| **Storage** | 2 GB free disk space | For model weights and dependencies |

**Supported Inference Scenarios:**
- `minimind-3 (64M)`: ~0.5 GB VRAM [README.md:103-103]().
- Command-line inference via `eval_llm.py`.
- CPU-only inference via `llama.cpp` GGUF format [README.md:92-92]().

Sources: [README.md:92-104](), [README.md:120-121]()

---

### Recommended Training Configuration

For the full training pipeline (Pretrain + SFT + RL), the following configuration provides an optimal balance:

| Component | Specification | Purpose |
|-----------|--------------|---------|
| **CPU** | Intel i9 or AMD Ryzen 9 equivalent | Multi-threaded data loading |
| **RAM** | 32 GB - 128 GB | Large datasets like `pretrain_t2t.jsonl` |
| **GPU** | NVIDIA RTX 3090 (24GB VRAM) | Standard for "3 RMB / 2 Hour" reproduction |
| **Storage** | 50 GB SSD | Dataset storage + dual-format checkpoints |
| **OS** | Ubuntu 20.04 / 22.04 | Linux recommended for NCCL/DDP |

**Training Time Estimates (Single RTX 3090):**

Diagram: Training Pipeline Stages and Scaled Workloads
```mermaid
graph LR
    subgraph "MiniMind-3 Dense (64M)"
        PT_S["pretrain_t2t_mini.jsonl<br/>~1.1h"]
        SFT_S["sft_t2t_mini.jsonl<br/>~1h"]
        PT_S --> SFT_S
    end
    
    subgraph "MiniMind-3 MoE (198M/A64M)"
        PT_M["pretrain_t2t.jsonl<br/>~4-6h"]
        SFT_M["sft_t2t.jsonl<br/>~4h"]
        PT_M --> SFT_M
    end
    
    subgraph "Full Alignment Pipeline"
        SFT["SFT Base Model"]
        RLAIF["train_rlaif.py<br/>(PPO/GRPO)<br/>~3-5h"]
        AGENT["train_agent.py<br/>(Agentic RL)<br/>~4-8h"]
        SFT --> RLAIF
        RLAIF --> AGENT
    end
```
Sources: [README.md:34-42](), [README.md:120-130]()

**Training Cost (MiniMind-3, 64M):**
- Dataset: `pretrain_t2t_mini.jsonl` + `sft_t2t_mini.jsonl` [README.md:122-122]().
- Time: ~2 hours on single RTX 3090 [README.md:42-42]().
- Cost: ~3 CNY based on typical GPU rental [README.md:42-42]().

Sources: [README.md:34-42](), [README.md:120-130]()

---

### Multi-GPU Training Configuration

MiniMind supports distributed training via PyTorch's `DistributedDataParallel` (DDP).

| Configuration | GPUs | RAM per Node | Training Speed | Use Case |
|---------------|------|--------------|----------------|----------|
| **Single Node** | 2-8× RTX 3090 | 64-128 GB | ~N× speedup | Fast reproduction |
| **Multi-Node** | 8+ GPUs | 128+ GB | Linear scaling | Large-scale pretraining |

**Distributed Training Support:**
- Uses `torchrun` for multi-GPU orchestration [README.md:93-93]().
- Checkpoint system (`lm_checkpoint`) supports cross-GPU number recovery [README.md:138-138]().
- Excludes `freqs_cos` and `freqs_sin` from DDP synchronization for efficiency.

Sources: [README.md:93-93](), [README.md:138-138]()

---

### VRAM Requirements by Training Stage

The following diagram maps training scripts to memory requirements:

Diagram: VRAM Requirements by Training Script and Code Entities
```mermaid
graph TB
    subgraph "Training Scripts & VRAM Usage"
        PT["train_pretrain.py<br/>6-12 GB"]
        SFT["train_full_sft.py<br/>8-14 GB"]
        LoRA["train_lora.py<br/>4-8 GB"]
        Distill["train_distillation.py<br/>12-20 GB (Teacher+Student)"]
        
        RLAIF["train_rlaif.py<br/>(GRPO/PPO)<br/>16-24 GB"]
        AgentRL["train_agent.py<br/>(Rollout + Training)<br/>20-24 GB"]
    end
    
    subgraph "Code Entities"
        Model["MiniMindLM / MiniMindMoE"]
        Trainer["Trainer Classes"]
        Rollout["RolloutEngine"]
    end
    
    PT -.-> Model
    SFT -.-> Model
    RLAIF -.-> Rollout
    AgentRL -.-> Rollout
```
Sources: [README.md:103-110](), [README.md:120-143]()

**VRAM Scaling Factors:**
- **Model Type**: MoE models (198M) require more VRAM for weights but similar compute for active parameters (A64M) [README.md:104-104]().
- **RL Algorithms**: PPO requires 4 models (Actor, Critic, Ref, Reward), while GRPO eliminates the Critic, saving VRAM [README.md:137-137]().
- **Rollout Engine**: Decoupled `rollout engine` allows offloading generation to high-throughput backends like `sglang` [README.md:126-126]().

Sources: [README.md:103-110](), [README.md:120-143]()

---

## Software Requirements

### Operating System

| OS | Support Level | Notes |
|----|--------------|-------|
| **Ubuntu 20.04 / 22.04** | Fully Supported | Recommended for NCCL/DDP |
| **Windows 10/11** | Supported | Inference via `eval_llm.py` or `web_demo.py` |
| **macOS (M1/M2/M3)** | Experimental | MPS acceleration supported in PyTorch |

Sources: [README.md:92-96]()

---

### Python Environment

**Required Python Version:**
- Python `3.9` - `3.11` (Tested on `3.10.16`)

**Core Dependencies:**

Diagram: Core Python Package Dependencies
```mermaid
graph TB
    subgraph "Frameworks"
        torch["torch==2.6.0"]
        transformers["transformers==4.57.6"]
        trl["trl==0.13.0"]
    end
    
    subgraph "Data & Tokenization"
        tiktoken["tiktoken==0.10.0"]
        datasets["datasets==3.6.0"]
        jinja2["jinja2==3.1.2"]
    end
    
    subgraph "Monitoring"
        swanlab["swanlab==0.7.11"]
        wandb["wandb==0.18.3"]
    end

    torch --> transformers
    transformers --> trl
    tiktoken --> datasets
```
Sources: [requirements.txt:1-32]()

**Full Dependency List:**
See [requirements.txt:1-32]() for complete specifications.

**Installation:**
```bash
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple
```

Sources: [requirements.txt:1-32](), [README.md:144-144]()

---

### CUDA and GPU Drivers

| Component | Version | Compatibility |
|-----------|---------|---------------|
| **CUDA Toolkit** | 11.8 - 12.4 | PyTorch 2.6.0 compatible |
| **NVIDIA Driver** | 525+ | Required for CUDA 12.x |

**Verification:**
```bash
python -c "import torch; print(torch.cuda.is_available())"
```

---

## Resource Requirements by Use Case

### Inference-Only Deployment

MiniMind-3 is highly optimized for edge deployment:
- **Native PyTorch**: `eval_llm.py` (~1GB VRAM).
- **Web UI**: `web_demo.py` using Streamlit [README.md:127-127]().
- **API Serving**: `serve_openai_api.py` (FastAPI) [README.md:127-127]().
- **Third-Party**: Compatible with `llama.cpp`, `vllm`, `ollama` [README.md:92-92]().

### Training Scenarios

| Scenario | Dataset | GPU | VRAM | Time |
|----------|---------|-----|------|------|
| **Quick Dense** | `pretrain_t2t_mini.jsonl` | 1× 3090 | 12 GB | 2h |
| **Full MoE** | `pretrain_t2t.jsonl` | 1× 3090 | 18 GB | 10h |
| **Agentic RL** | `agent_rl.jsonl` | 1× 3090 | 24 GB | 6h |

**Storage Requirements:**
- **Datasets**: 2-10 GB (JSONL format) [README.md:176-176]().
- **Checkpoints**: ~500MB per `.pth` (Dense) or ~1.5GB (MoE).
- **Resume State**: `_resume.pth` files include optimizer states (3x weight size).

Sources: [README.md:120-130](), [README.md:176-176]()

---

## Special Requirements by Training Algorithm

### Agentic RL (`train_agent.py`)
- **Rollout Engine**: Requires either a local `TorchRolloutEngine` or an external `SGLangRolloutEngine` [README.md:126-126]().
- **Tool Environment**: Requires connectivity for tool-use simulation (e.g., weather API mocks) [README.md:125-125]().

### Knowledge Distillation (`train_distillation.py`)
- **Teacher Model**: Requires a larger model (e.g., Qwen2.5-7B) to be accessible.
- **VRAM**: Must fit both the teacher (inference mode) and student (training mode) [README.md:89-89]().

### Reasoning Models
- **Templates**: Requires a tokenizer supporting `<think>` tags [README.md:88-88]().
- **Adaptive Thinking**: Enabled via `open_thinking` toggle in the chat template [README.md:123-123]().

Sources: [README.md:88-97](), [README.md:120-130]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_en.md](README_en.md)
- [requirements.txt](requirements.txt)

</details>



This page provides step-by-step instructions for installing, configuring, and verifying the MiniMind LLM training and inference framework. It details the complete workflow from environment preparation and dependency installation from `requirements.txt` [requirements.txt:1-36]() to model downloading and dataset configuration, enabling both lightweight inference and end-to-end training from scratch [README_en.md:34-42]().

---

## Overview

The MiniMind installation process follows a standard Python machine learning workflow. The project is designed with native PyTorch implementations and minimal abstractions [README_en.md:38-38](), allowing full reproduction of an ultra-small language model (~64M parameters) on a single NVIDIA RTX 3090 GPU in approximately 2 hours [README_en.md:34-35](). The framework supports two primary operational modes:
1. **Inference & Evaluation Path**: Utilizing pre-trained model weights (`.safetensors`) via command-line evaluation scripts (`eval_llm.py`) or interactive web interfaces (`web_demo.py`) [README_en.md:95-96]().
2. **Training & Fine-Tuning Path**: Executing native training scripts (`train_pretrain.py`, `train_full_sft.py`, `train_dpo.py`) using standardized JSONL datasets [README_en.md:89-91]().

Sources: [README_en.md:34-42](), [README_en.md:87-91](), [requirements.txt:1-36]()

---

## Installation Workflow

The following pipeline outlines the end-to-end setup sequence required for initializing the MiniMind environment and selecting the appropriate execution pathway.

Title: "MiniMind Installation and Setup Pipeline"
```mermaid
graph TD
    Start["Start Installation"] --> Clone["Clone Repository<br/>git clone minimind"]
    Clone --> CheckPython{"Python 3.10+<br/>installed?"}
    CheckPython -->|No| InstallPython["Install Python 3.10+"]
    CheckPython -->|Yes| CheckCUDA{"CUDA 12.x<br/>available?"}
    InstallPython --> CheckCUDA
    CheckCUDA -->|No| InstallCUDA["Install CUDA Toolkit"]
    CheckCUDA -->|Yes| InstallDeps["Install Dependencies<br/>pip install -r requirements.txt"]
    InstallCUDA --> InstallDeps
    InstallDeps --> VerifyTorch["Verify PyTorch CUDA<br/>torch.cuda.is_available()"]
    
    VerifyTorch --> UseCase{"Select Pathway"}
    
    UseCase -->|Inference Path| InferencePath["Inference Setup"]
    UseCase -->|Training Path| TrainPath["Training Setup"]
    
    InferencePath --> DownloadModel["Download Model Weights<br/>./MiniMind-3/"]
    DownloadModel --> TestInference["Run Inference<br/>eval_llm.py / web_demo.py"]
    
    TrainPath --> DownloadDataset["Download Datasets<br/>./dataset/"]
    DownloadDataset --> ConfigTrain["Configure Training Scripts<br/>trainer/*"]
    
    TestInference --> Complete["Setup Complete"]
    ConfigTrain --> Complete
```

Sources: [README_en.md:34-42](), [README_en.md:87-96]()

---

## Prerequisites

### Hardware Requirements

- **Minimum Configuration (Inference Only):**
  - **CPU**: Multi-core x86_64 processor.
  - **RAM**: 4 GB minimum.
  - **GPU**: CUDA-capable NVIDIA GPU with 2 GB+ VRAM.
  - **Storage**: 5 GB free disk space.

- **Recommended Configuration (Full Training):**
  - **CPU**: Intel Core i9 or AMD Ryzen 9 (8+ cores).
  - **RAM**: 32 GB or higher.
  - **GPU**: NVIDIA RTX 3090 (24 GB VRAM) or equivalent.
  - **Storage**: 50 GB free disk space for high-quality corpora and checkpoint outputs (`out/`).

### Software Requirements

| Component | Minimum Version | Notes |
|-----------|-----------------|-------|
| Operating System | Ubuntu 20.04+ / Windows 10+ | Linux recommended for distributed training |
| Python | 3.10.x | Required for dependency type hinting and library compatibility |
| CUDA Toolkit | 12.2+ | Required for custom CUDA kernels and mixed-precision operations |
| Git | 2.x+ | Required for repository cloning and submodule management |

Sources: [README_en.md:34-42](), [README_en.md:87-94]()

---

## Step 1: Clone Repository

Clone the core repository from GitHub to establish the local project workspace:

```bash
git clone https://github.com/jingyaogong/minimind.git
cd minimind
```

This creates the repository root containing the model definitions (`model/`), training loops (`trainer/`), and utility scripts [README_en.md:87-91]().

Sources: [README_en.md:87-91]()

---

## Step 2: Python Environment Setup

Isolate project dependencies using either `conda` or standard Python `venv`.

### Option A: Conda Environment (Recommended)

```bash
conda create -n minimind python=3.10
conda activate minimind
```

### Option B: venv (Alternative)

```bash
python3.10 -m venv minimind_env
source minimind_env/bin/activate  # Linux/macOS
# or
minimind_env\Scripts\activate  # Windows
```

Sources: [README_en.md:34-42]()

---

## Step 3: Install Dependencies

Install all required python packages specified in `requirements.txt` [requirements.txt:1-36]():

```bash
pip install -r requirements.txt
```

### Core Dependency Breakdown

The framework relies on a curated set of libraries defined in `requirements.txt` [requirements.txt:1-36]():

| Package | Version | Code Role & Purpose |
|---------|---------|---------------------|
| `torch` | 2.6.0 (commented) | Native deep learning backend for tensor operations, autograd, and distributed training [requirements.txt:33-33]() |
| `transformers` | 4.57.6 | Model architecture compatibility and tokenizer integration utilities [requirements.txt:21-21]() |
| `trl` | 0.13.0 | Transformer Reinforcement Learning utilities for alignment paradigms [requirements.txt:24-24]() |
| `tiktoken` | 0.10.0 | Fast Byte-Pair Encoding (BPE) tokenization backend [requirements.txt:20-20]() |
| `streamlit` | 1.50.0 | Powers the interactive web interface `web_demo.py` [requirements.txt:27-27]() |
| `wandb` / `swanlab` | 0.22.3 / 0.9.8 | Experiment tracking, hyperparameter logging, and loss curve visualization [requirements.txt:26-29]() |
| `fastapi` / `uvicorn` | 0.120.1 / 0.38.0 | Powers the OpenAI-compatible API server `serve_openai_api.py` [requirements.txt:31-32]() |

Sources: [requirements.txt:1-36]()

---

## Step 4: Verify PyTorch CUDA Support

Validate that PyTorch correctly interfaces with your GPU hardware:

```python
import torch
print(f"PyTorch Version: {torch.__version__}")
print(f"CUDA Available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"Device Name: {torch.cuda.get_device_name(0)}")
    print(f"Device Count: {torch.cuda.device_count()}")
```

Sources: [README_en.md:34-42]()

---

## Use Case Setup and Code Entity Mapping

To bridge the natural language setup objectives with actual code execution units, the following diagrams map runtime pathways to their corresponding script and class entities.

Title: "Association of Inference and Training Code Entities"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Inf["Inference and Evaluation"]
        Trn["End-to-End Training"]
    end

    subgraph "CodeEntitySpace"
        EvalScript["eval_llm.py"]
        WebDemo["web_demo.py"]
        API["serve_openai_api.py"]
        
        Pretrain["train_pretrain.py"]
        SFT["train_full_sft.py"]
        DPO["train_dpo.py"]
        PPO["train_ppo.py"]
        GRPO["train_grpo.py"]
    end

    Inf --> EvalScript
    Inf --> WebDemo
    Inf --> API
    
    Trn --> Pretrain
    Trn --> SFT
    Trn --> DPO
    Trn --> PPO
    Trn --> GRPO
```

Sources: [README_en.md:87-96]()

---

## Option A: Inference Setup

### Model Weight Acquisition

MiniMind models align with the `Qwen3` architectural ecosystem [README_en.md:87-87](). Pre-trained weights can be downloaded from ModelScope:

```bash
git clone https://www.modelscope.cn/models/gongjy/MiniMind-3
```

The downloaded directory `./MiniMind-3/` contains:
- `config.json`: Defines hyperparameters for `MiniMindConfig`.
- `model.safetensors`: Serialized model weights.
- `tokenizer.json`: Vocabulary definitions for the 6,400-vocab BPE tokenizer [README_en.md:88-88]().

### Running Inference

Test the model via command-line interface:
```bash
python eval_llm.py --load_from ./MiniMind-3
```

Launch the interactive web UI:
```bash
streamlit run web_demo.py
```

Sources: [README_en.md:87-96]()

---

## Option B: Training Setup

### Dataset Preparation

Training workflows consume JSONL files placed within the `./dataset/` directory [README_en.md:90-90]().

Title: "Dataset Class to Training Script Mapping"
```mermaid
classDiagram
    class PretrainDataset {
        +__init__(df, max_length)
        +__getitem__(index)
    }
    class SFTDataset {
        +__init__(df, tokenizer, max_length)
    }
    class DPODataset {
        +__init__(df, tokenizer, max_length)
    }
    
    PretrainDataset --> "train_pretrain.py"
    SFTDataset --> "train_full_sft.py"
    DPODataset --> "train_dpo.py"
    
    style PretrainDataset fill:none
    style SFTDataset fill:none
    style DPODataset fill:none
```

Essential files required for complete training:
1. `pretrain_hq.jsonl`: Unsupervised next-token prediction corpus.
2. `sft_mini_512.jsonl`: Instruction-tuning conversation pairs with loss masking.
3. `dpo.jsonl`: Preference pairs (`chosen` vs `rejected`) for alignment.
4. `rlaif-mini.jsonl`: Reinforcement learning prompt datasets.

Sources: [README_en.md:87-94]()

---

## Optional: Third-Party Experiment Tracking

Configure telemetry logging using WandB or SwanLab [requirements.txt:26-29]():

```bash
# Login to SwanLab telemetry
swanlab login

# Or login to Weights & Biases
wandb login
```

Pass `--use_wandb` or configure experiment tracking flags when executing any training script in `trainer/`.

Sources: [requirements.txt:26-29](), [README_en.md:87-94]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dataset/dataset.md](dataset/dataset.md)

</details>



This document describes the organization and layout of the MiniMind repository. It explains the purpose of each major directory and key files, helping developers navigate the codebase and understand where different components are located. For information about specific model architectures, see [Model Architecture]() (Section 2). For training procedures, see [Training Pipeline]() (Section 5).

## Repository Overview

The MiniMind repository follows a modular structure that separates concerns across several top-level directories. The organization reflects the complete lifecycle of LLM development: model definition, tokenization, dataset handling, training execution, evaluation, and deployment.

```mermaid
graph TB
    root["minimind/"]
    
    root --> model["model/"]
    root --> trainer["trainer/"]
    root --> dataset_dir["dataset/"]
    root --> scripts["scripts/"]
    root --> out["out/"]
    
    model --> model_minimind["model_minimind.py: MiniMindConfig, MiniMind"]
    model --> model_lora["model_lora.py: LoRA"]
    
    trainer --> train_pretrain["train_pretrain.py"]
    trainer --> train_full_sft["train_full_sft.py"]
    trainer --> train_dpo["train_dpo.py"]
    trainer --> train_ppo["train_ppo.py"]
    trainer --> train_grpo["train_grpo.py"]
    trainer --> train_agent["train_agent.py"]
    
    scripts --> eval_llm["eval_llm.py"]
    scripts --> web_demo["web_demo.py"]
    scripts --> serve_openai_api["serve_openai_api.py"]
    
    style model stroke-dasharray: 5 5
    style trainer stroke-dasharray: 5 5
    style scripts stroke-dasharray: 5 5
```

**Directory Purpose Overview**

| Directory | Primary Purpose | Key Contents |
|-----------|----------------|--------------|
| `model/` | Model architecture definitions | Transformer implementations, config classes, LoRA adapters |
| `trainer/` | Training execution scripts | All training stage implementations (pretrain, SFT, RLHF, RLAIF) |
| `dataset/` | Training data storage | `.jsonl` format datasets for each training stage |
| `scripts/` | Evaluation and deployment | Inference tools, web demos, API servers, model conversion |
| `out/` | Training outputs | Final model weights (`.pth`) and resume states (`_resume.pth`) |

Sources: [README.md:85-98](), [README.md:120-130](), [README_en.md:85-98]()

## Core Model Implementation Directory

The `model/` directory contains all neural network architecture definitions and related utilities. This is where the Transformer decoder-only architecture, MoE variants, and LoRA implementations reside.

```mermaid
graph LR
    model_dir["model/"]
    
    model_dir --> model_minimind["model_minimind.py"]
    model_dir --> model_lora["model_lora.py"]
    model_dir --> tokenizer_obj["tokenizer/"]
    
    model_minimind --> MiniMindConfig["MiniMindConfig"]
    model_minimind --> MiniMind["MiniMind"]
    model_minimind --> MiniMindBlock["MiniMindBlock"]
    model_minimind --> Attention["Attention"]
    model_minimind --> MOEFeedForward["MOEFeedForward"]
    
    model_lora --> LoRA["LoRA"]
    
    tokenizer_obj --> tokenizer_json["tokenizer.json"]
    tokenizer_obj --> tokenizer_config["tokenizer_config.json"]
```

**Key Files in `model/`**

- **`model_minimind.py`**: Core transformer implementation aligned with Qwen3.
  - `MiniMindConfig`: Configuration dataclass defining model hyperparameters (vocab size, hidden dimensions, layer counts, MoE settings).
  - `MiniMind`: Main model class inheriting from `nn.Module` and `GenerationMixin`.
  - `MiniMindBlock`: Decoder block with RMSNorm, Attention, and FFN/MoE.
  - `Attention`: Grouped Query Attention (GQA) with RoPE support.
  - `FeedForward`: Standard FFN with SwiGLU activation.
  - `MOEFeedForward`: Mixture-of-Experts implementation with top-1 routing (no shared experts).

- **`model_lora.py`**: LoRA fine-tuning components.
  - `LoRA`: Implementation of low-rank matrices A and B for parameter-efficient tuning.

- **`tokenizer/`**: Custom BPE + ByteLevel tokenizer files.
  - `tokenizer.json`: Vocabulary and merge rules (6,400 vocab).
  - `tokenizer_config.json`: Special tokens (`<|im_start|>`, `<|im_end|>`, `<think>`, `<tool_call>`, etc.).

Sources: [README.md:85-90](), [README.md:120-130]()

## Training Execution Directory

The `trainer/` directory contains the complete lifecycle training scripts for pretraining, supervised fine-tuning, knowledge distillation, and reinforcement learning / preference alignment algorithms.

```mermaid
graph TB
    trainer_dir["trainer/"]
    
    trainer_dir --> pretrain["train_pretrain.py"]
    trainer_dir --> sft["train_full_sft.py"]
    trainer_dir --> distillation["train_distillation.py"]
    trainer_dir --> dpo["train_dpo.py"]
    trainer_dir --> ppo["train_ppo.py"]
    trainer_dir --> grpo["train_grpo.py"]
    trainer_dir --> agent["train_agent.py"]
    trainer_dir --> utils["trainer_utils.py"]
    
    style trainer_dir stroke-dasharray: 5 5
```

**Key Scripts in `trainer/`**

1. **`train_pretrain.py`**: Next-token prediction pretraining on unstructured or structured text corpora.
2. **`train_full_sft.py`**: Supervised Fine-Tuning using conversation data with loss masking on assistant responses.
3. **`train_distillation.py`**: White-box knowledge distillation matching teacher and student logit distributions via KL divergence and cross-entropy.
4. **`train_dpo.py`**: Direct Preference Optimization for offline preference alignment.
5. **`train_ppo.py`**: Proximal Policy Optimization with an actor-critic setup and value head.
6. **`train_grpo.py`**: Group Relative Policy Optimization with group-relative advantage normalization and CISPO variants.
7. **`train_agent.py`**: Agentic Reinforcement Learning supporting multi-turn tool-use rollouts and delayed rewards.
8. **`trainer_utils.py`**: Shared infrastructure including distributed training initialization (`init_distributed_mode`), learning rate schedulers (`get_lr`), logging, checkpointing (`lm_checkpoint`), and reward model definitions (`LMForRewardModel`).

Sources: [README.md:85-95](), [README.md:135-145]()

## Dataset Directory

The `dataset/` directory contains training datasets stored in JSONL format, along with data loading scripts and dataset definitions.

```mermaid
graph LR
    dataset_dir["dataset/"]
    
    dataset_dir --> pretrain_data["pretrain_t2t.jsonl"]
    dataset_dir --> sft_data["sft_t2t.jsonl"]
    dataset_dir --> rlaif_data["rlaif.jsonl"]
    dataset_dir --> agent_data["agent_rl.jsonl"]
    dataset_dir --> dataset_md["dataset.md"]
```

**Data Conventions and Formats**

1. **Pretrain data**: Plain text or structured text records used for next-token prediction.
2. **SFT data**: Multi-turn conversation records with role mapping and mask generation.
3. **Preference & RLAIF data**: Pairwise or group-wise response structures for DPO, PPO, and GRPO.
4. **Agent RL data**: Trajectories containing tool definitions, execution outputs, and ground-truth answers.

Sources: [README.md:90](), [README.md:122-124](), [dataset/dataset.md:1-5]()

## Evaluation and Deployment Tools

The `scripts/` directory contains utilities for model evaluation, inference, and deployment.

```mermaid
graph TB
    scripts_dir["scripts/"]
    
    subgraph "Inference Interfaces"
        eval_llm["eval_llm.py"]
        eval_toolcall["eval_toolcall.py"]
        web_demo["web_demo.py"]
        serve_api["serve_openai_api.py"]
        chat_api["chat_api.py"]
    end
    
    subgraph "Model Conversion"
        convert_model["convert_model.py"]
    end
    
    scripts_dir --> eval_llm
    scripts_dir --> eval_toolcall
    scripts_dir --> web_demo
    scripts_dir --> serve_api
    scripts_dir --> convert_model
```

**Key Script Functionality**

1. **`eval_llm.py`**: Command-line inference tool supporting temperature sampling, nucleus filtering (`top-p`), and `inference_rope_scaling` for context extension.
2. **`serve_openai_api.py`**: FastAPI server implementing OpenAI-compatible `/v1/chat/completions`. Supports `reasoning_content`, `tool_calls`, and `open_thinking` flags.
3. **`convert_model.py`**: Handles format conversion:
   - Native `.pth` to MiniMind Transformers format.
   - Native `.pth` to Qwen3/Qwen3-MoE format for ecosystem compatibility.
   - Merging LoRA weights into a base model.
4. **`web_demo.py`**: Streamlit interface with support for thinking process display and multi-turn Tool Calls.

Sources: [README.md:94-96](), [README.md:125-129](), [README_en.md:94-96]()

## Output and Checkpoint Management

All training artifacts are stored in the `out/` directory.

- **Final Weights**: Saved as `<method>_<dim>.pth`. These contain only the model `state_dict` in half-precision for deployment.
- **Resume States**: Saved as `<method>_<dim>_resume.pth`. These include:
  - Full-precision model weights.
  - Optimizer states (AdamW momentum).
  - GradScaler state for mixed precision.
  - Training progress (epoch, step, tokens seen).
  - `wandb_id` for experiment tracking continuity.

The `.gitignore` file is configured to exclude the `out/` directory from version control to prevent bloating the repository with binary files.

Sources: [README.md:138-140](), [.gitignore:4]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trainer/train_pretrain.py](trainer/train_pretrain.py)

</details>



## Purpose and Scope

This guide provides the fastest path to getting started with MiniMind, designed for users who want to either test pre-trained models immediately or train a working language model from scratch with minimal resources. The "fast reproduction" path takes approximately **2 hours on a single NVIDIA 3090 GPU** with a cost of roughly **3 RMB** (≈$0.43 USD) [README.md:34-42]().

MiniMind-3 focuses on a native PyTorch implementation that aligns with the `Qwen3` and `Qwen3-MoE` ecosystems, offering a lightweight entry point into Large Language Model (LLM) internals without heavy framework abstractions [README.md:87-91]().

Sources: [README.md:34-42](), [README.md:87-91]()

---

## Quick Start Overview

Title: Quick Start Decision Tree
```mermaid
graph TB
    START["UserStartingPoint"]
    
    subgraph PathwayA ["Pathway A: Test Pre-trained Models"]
        A1["CloneRepository"]
        A2["InstallDependencies"]
        A3["DownloadModel"]
        A4["RunInference"]
        A4a["WebUI"]
        A4b["OpenAIAPI"]
        A1 --> A2 --> A3 --> A4
        A4 --> A4a
        A4 --> A4b
    end
    
    subgraph PathwayB ["Pathway B: Train from Scratch"]
        B1["CloneRepository"]
        B2["InstallDependencies"]
        B3["DownloadDatasets"]
        B4["Stage1Pretrain"]
        B5["Stage2SFT"]
        B6["TestModel"]
        B1 --> B2 --> B3 --> B4 --> B5 --> B6
    end
    
    START --> A1
    START --> B1
    
    A4 -.-> B4
    B6 -.-> A4
```

Sources: [README.md:34-42](), [README.md:120-130]()

---

## Prerequisites

### Hardware Requirements

| Component | Minimum Specification | Recommended | Fast Path |
|-----------|----------------------|-------------|-----------|
| **GPU** | NVIDIA GPU with 12GB+ VRAM | RTX 3090 (24GB) | RTX 3090 (24GB) |
| **CPU** | 4 cores | 8+ cores | Any modern CPU |
| **RAM** | 16 GB | 32 GB | 16 GB sufficient |
| **Storage** | 10 GB free space | 50 GB+ | ~15 GB (datasets + models) |

The fast path training (MiniMind-3 Dense, ~64M parameters) requires only a single RTX 3090 GPU [README.md:34-42](). Larger model variants like `minimind-3-moe` (~198M parameters) may benefit from more powerful hardware [README.md:104]().

### Software Requirements

- **Operating System**: Linux (Ubuntu 20.04+), Windows 10+, or macOS
- **Python**: 3.10+ (3.10.16 recommended)
- **CUDA**: 12.2+ (for GPU acceleration)
- **PyTorch**: 2.6.0+ with CUDA support

### Environment Validation

Before proceeding, verify CUDA and PyTorch are correctly installed:

```python
import torch
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA version: {torch.version.cuda}")
```

Sources: [README.md:34-42](), [README.md:104]()

---

## Pathway A: Testing Pre-trained Models

This pathway allows you to quickly evaluate MiniMind-3 models without training.

### Step 1: Clone and Setup

```bash
# Clone repository
git clone https://github.com/jingyaogong/minimind.git
cd minimind

# Install dependencies
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple
```

### Step 2: Download Pre-trained Model

```bash
# Download from HuggingFace (recommended for international users)
git clone https://huggingface.co/jingyaogong/minimind-3

# OR download from ModelScope (recommended for China)
git clone https://www.modelscope.cn/models/gongjy/minimind-3
```

This downloads the **minimind-3** (64M parameters) model in Transformers-compatible format [README.md:103]().

### Step 3: Run Inference

#### Command-Line Interface

```bash
# Basic inference with default model
python eval_llm.py --load_from ./minimind-3

# With custom generation parameters
python eval_llm.py \
  --load_from ./minimind-3 \
  --max_new_tokens 512 \
  --temperature 0.7 \
  --top_p 0.9
```

#### Web UI Interface

```bash
# Launch web interface with support for thinking display and tool calls
streamlit run web_demo.py
```

The WebUI supports `reasoning_content` (thinking process) and `tool_calls` [README.md:127-128]().

Sources: [README.md:103](), [README.md:127-128]()

---

## Pathway B: Fast Training from Scratch (⚡ Recommended)

This pathway trains a functional MiniMind-3 model in **~2 hours** on a single RTX 3090 [README.md:34-42]().

### Training Pipeline Overview

Title: Fast Path Training Flow
```mermaid
graph LR
    subgraph DataPrep ["Data Preparation"]
        D1["pretrain_t2t_mini.jsonl"]
        D2["sft_t2t_mini.jsonl"]
    end
    
    subgraph TrainingStages ["Training Stages"]
        T1["train_pretrain.py<br/>Stage 1: Pretrain"]
        T2["train_full_sft.py<br/>Stage 2: SFT"]
    end
    
    subgraph ModelCheckpoints ["Model Checkpoints"]
        M1["pretrain_768.pth<br/>Base Weights"]
        M2["full_sft_768.pth<br/>Chat-capable Model"]
    end
    
    D1 --> T1
    T1 --> M1
    M1 --> T2
    D2 --> T2
    T2 --> M2
```

Sources: [README.md:34-42](), [README.md:120-125](), [trainer/train_pretrain.py:75-99]()

### Step 1: Clone and Setup

```bash
git clone https://github.com/jingyaogong/minimind.git
cd minimind
pip install -r requirements.txt
```

### Step 2: Download Minimal Datasets

Download the **essential datasets** for the MiniMind-3 fast path [README.md:122]():

- `pretrain_t2t_mini.jsonl`: Minimal pretraining corpus.
- `sft_t2t_mini.jsonl`: Minimal SFT data including Tool Call capabilities.

Place downloaded files in `./dataset/`.

Sources: [README.md:122]()

### Step 3: Stage 1 - Pretraining

```bash
cd trainer
python train_pretrain.py
```

**What Happens:**
- Uses `PretrainDataset` to load `pretrain_t2t_mini.jsonl` [trainer/train_pretrain.py:18](), [trainer/train_pretrain.py:93]().
- Trains the base model to predict next tokens via `MiniMindConfig` [trainer/train_pretrain.py:108]().
- Arguments such as `--hidden_size`, `--num_hidden_layers`, and `--batch_size` control the model scale and training throughput [trainer/train_pretrain.py:75-99]().

**Duration:** ~1.1 hours (RTX 3090)  
**Output:** `./out/pretrain_768.pth` [trainer/train_pretrain.py:62]()

Sources: [README.md:34-42](), [README.md:122](), [trainer/train_pretrain.py:18-99]()

### Step 4: Stage 2 - Supervised Fine-Tuning (SFT)

```bash
# In trainer/ directory
python train_full_sft.py
```

**What Happens:**
- Loads the pretraining checkpoint as base weights.
- Uses `SFTDataset` to process conversation data from `sft_t2t_mini.jsonl`.
- Applies loss masking so the model only learns from assistant responses.
- **Tool Call** ability is integrated into this stage by default in MiniMind-3 [README.md:124]().

**Duration:** ~1 hour (RTX 3090)  
**Output:** `./out/full_sft_768.pth`

Sources: [README.md:34-42](), [README.md:124]()

### Step 5: Test Your Trained Model

```bash
cd ..
python eval_llm.py --weight full_sft
```

**Expected Interaction:**
The model should now respond to "你好" and basic instructions, and may even attempt tool calling if prompted with supported tools [README.md:124]().

Sources: [README.md:124]()

---

## Training Configuration Reference

### Code Entity Map for Fast Path Training

Title: Fast Path Code Entity Map
```mermaid
graph TB
    subgraph Configuration ["Configuration"]
        C1["model/model_minimind.py<br/>MiniMindConfig"]
        C2["trainer/train_pretrain.py<br/>ArgParser"]
    end
    
    subgraph DataPipeline ["Data Pipeline"]
        D1["dataset/lm_dataset.py<br/>PretrainDataset"]
        D2["dataset/lm_dataset.py<br/>SFTDataset"]
    end
    
    subgraph CoreLogic ["Core Logic"]
        M1["model/model_minimind.py<br/>MiniMindForCausalLM"]
        T1["trainer/trainer_utils.py<br/>lm_checkpoint"]
    end
    
    C1 --> M1
    D1 --> C2
    D2 --> T1
    C2 --> T1
    T1 --> M1
```

Sources: [README.md:87-91](), [trainer/train_pretrain.py:17-19]()

### Checkpoint Resume Training

If training is interrupted, MiniMind supports automatic resumption:

```bash
# Resume with full state (optimizer, scheduler, dataset position)
python train_pretrain.py --from_resume 1
```

The system saves checkpoint data via `lm_checkpoint` containing the model state, optimizer, scaler, and training steps [trainer/train_pretrain.py:67]().

Sources: [README.md:138-139](), [trainer/train_pretrain.py:67]()

---

## Next Steps

1.  **RLAIF/Alignment**: Use `train_grpo.py` or `train_dpo.py` to align your model with preferences [README.md:89]().
2.  **Agentic RL**: Train for multi-turn tool use using `train_agent.py` [README.md:125]().
3.  **Deployment**: Use `serve_openai_api.py` to create an OpenAI-compatible endpoint [README.md:127]().
4.  **Export**: Convert your `.pth` weights to Transformers or Qwen3 format using `scripts/convert_model.py` [README.md:129]().

Sources: [README.md:89](), [README.md:125-129]()

---

# Page: Training Strategies

# Training Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



## Purpose and Scope

This page explains MiniMind's three-tier training strategies (Fast, Medium, and Full reproduction) that balance computational cost with model quality. Each strategy defines specific dataset combinations and training configurations optimized for different resource constraints and quality targets. The project follows a native PyTorch implementation philosophy, avoiding high-level abstractions to ensure full transparency of the training process [README.md:38-40]().

---

## Overview of Training Strategies

MiniMind provides three distinct training strategies designed to accommodate different computational budgets and quality requirements. The core philosophy is **progressive data scaling**: minimal datasets achieve basic functionality quickly, while additional datasets incrementally improve model quality at proportional cost.

All strategies follow the same multi-stage training pipeline:
1.  **Pretraining**: Next-token prediction on high-quality text to build a world knowledge foundation [README.md:89-90]().
2.  **Supervised Fine-Tuning (SFT)**: Learning conversation formats and instruction following, now including tool-use capabilities mixed into the main SFT data [README.md:124-124]().
3.  **Reinforcement Learning (RL)**: Optional alignment stage using DPO or RLAIF (PPO/GRPO/CISPO) to refine model behavior [README.md:137-137]().

The difference lies in dataset selection and training duration.

---

## Strategy Comparison Overview

The following diagram illustrates the relationship between the training stages and the code entities (scripts and datasets) involved in each strategy.

### Training Strategy Data Flow

```mermaid
graph TD
    subgraph "Data Space (JSONL Files)"
        D_PT["pretrain_t2t.jsonl"]
        D_SFT_MINI["sft_t2t_mini.jsonl"]
        D_SFT_FULL["sft_t2t.jsonl"]
        D_RLAIF["rlaif.jsonl"]
        D_AGENT["agent_rl.jsonl"]
    end

    subgraph "Code Space (Training Scripts)"
        T_PT["train_pretrain.py"]
        T_SFT["train_full_sft.py"]
        T_DPO["train_dpo.py"]
        T_AGENT["train_agent.py"]
    end

    subgraph "Model Space (Outputs)"
        M_FAST["MiniMind-3 (Fast)<br/>Basic Chat + Tools"]
        M_MED["MiniMind-3 (Medium)<br/>Enhanced Reasoning"]
        M_FULL["MiniMind-3 (Full)<br/>Production Grade"]
    end

    D_PT --> T_PT
    T_PT --> O_PT["pretrain.pth"]

    %% Strategy 1: Fast
    O_PT --> T_SFT
    D_SFT_MINI --> T_SFT
    T_SFT --> M_FAST

    %% Strategy 2: Medium
    M_FAST --> T_SFT_2["train_full_sft.py"]
    D_SFT_FULL --> T_SFT_2
    T_SFT_2 --> M_MED

    %% Strategy 3: Full
    M_MED --> T_DPO
    D_RLAIF --> T_DPO
    T_DPO --> T_AGENT
    D_AGENT --> T_AGENT
    T_AGENT --> M_FULL
```

**Strategy Selection Diagram - Dataset Combinations and Outcomes**

Sources: [README.md:120-130](), [README.md:607-620]()

---

## Detailed Strategy Specifications

### Strategy 1: Fast Reproduction (快速复现)

**Target Audience**: Developers with limited GPU resources, learners exploring LLM training fundamentals, rapid prototyping.

**Dataset Configuration**:

| Stage | Dataset File | Size | Description |
| :--- | :--- | :--- | :--- |
| Pretraining | `pretrain_t2t_mini.jsonl` | ~1GB | High-quality subset for quick knowledge injection [README.md:122-122]() |
| SFT | `sft_t2t_mini.jsonl` | ~1GB | Instruction data with integrated tool-use [README.md:124-124]() |

**Training Commands**:
```bash
# Stage 1: Pretraining
python train_pretrain.py --max_seq_len 512
# Stage 2: SFT
python train_full_sft.py --max_seq_len 512
```

**Cost Breakdown (MiniMind-3, 64M params)**:
- **Time**: ~2 hours on a single NVIDIA 3090 [README.md:34-34]().
- **Cost**: ~3 RMB ($0.42 USD) [README.md:42-42]().

**Performance Characteristics**:
- ✅ Basic chat capability and instruction following.
- ✅ Fundamental tool-calling abilities.
- ⚠️ Limited reasoning depth and context window.

Sources: [README.md:34-42](), [README.md:120-125]()

---

### Strategy 2: Medium Quality (中等质量)

**Target Audience**: Projects requiring production-quality responses, balanced cost-performance optimization.

**Dataset Configuration**:

| Stage | Dataset Files | Description |
| :--- | :--- | :--- |
| Pretraining | `pretrain_t2t.jsonl` | Full pretraining corpus [README.md:122-122]() |
| SFT | `sft_t2t.jsonl` | Full SFT corpus with complex instructions [README.md:122-122]() |

**Cost Breakdown**:
- **Time**: ~12-24 hours on 1x 3090.
- **Cost**: ~20-40 RMB.

**Performance Characteristics**:
- ✅ Significantly improved coherence and factual accuracy.
- ✅ Robust multi-turn dialogue.
- ✅ Better tool-use execution.

Sources: [README.md:120-130](), [README.md:607-620]()

---

### Strategy 3: Full Reproduction (完整复现)

**Target Audience**: Research projects, maximum quality requirements, reproducing published MiniMind-3 results.

**Dataset Configuration**:

| Stage | Dataset Files | Purpose |
| :--- | :--- | :--- |
| Pretraining | `pretrain_t2t.jsonl` | World knowledge |
| SFT | `sft_t2t.jsonl` | Instruction/Tools |
| RL Alignment | `rlaif.jsonl` | Preference alignment (DPO/PPO) [README.md:122-122]() |
| Agentic RL | `agent_rl.jsonl` | Multi-turn tool-use optimization [README.md:125-125]() |

**Training Pipeline Logic**:
This strategy utilizes the full stack of MiniMind trainers, moving from supervised learning to reinforcement learning.

```mermaid
graph LR
    subgraph "Supervised Phase"
        SFT["train_full_sft.py"]
    end
    subgraph "Alignment Phase"
        DPO["train_dpo.py"]
        RLAIF["train_ppo.py / train_grpo.py"]
    end
    subgraph "Agent Phase"
        AGENT["train_agent.py"]
    end

    SFT --> DPO
    DPO --> RLAIF
    RLAIF --> AGENT
```

**Cost Breakdown**:
- **Time**: 48+ hours (Single GPU) or ~10 hours (8x 4090 DDP).
- **Cost**: ~100+ RMB.

Sources: [README.md:89-90](), [README.md:120-130]()

---

## Dataset Selection Guide

MiniMind-3 has standardized on `.jsonl` formats to prevent dataset versioning confusion [README.md:177-177]().

| Category | File Name | Implementation Class |
| :--- | :--- | :--- |
| **Pretrain** | `pretrain_t2t.jsonl` | `PretrainDataset` [model/dataset.py:11-11]() |
| **SFT** | `sft_t2t.jsonl` | `SFTDataset` [model/dataset.py:34-34]() |
| **DPO** | `dpo.jsonl` | `DPODataset` [model/dataset.py:113-113]() |
| **RLAIF** | `rlaif.jsonl` | `RLAIFDataset` [model/dataset.py:148-148]() |
| **Agent RL** | `agent_rl.jsonl` | `AgentRLDataset` [model/dataset.py:173-173]() |

### Selection Recommendations:
- **Reasoning**: Use data with `<think>` tags. MiniMind-3 handles thinking adaptively via the `chat_template` and `open_thinking` toggle [README.md:123-123]().
- **Tools**: Tool-use data is now integrated into `sft_t2t.jsonl`. No separate tool-training script is required for basic capability [README.md:124-124]().

Sources: [README.md:120-125](), [model/dataset.py:1-200]()

---

## Hardware and Distributed Training

MiniMind supports both single-GPU and multi-GPU (DDP) training [README.md:93-93]().

### DDP Execution
To accelerate Strategy 3, use `torchrun`:
```bash
torchrun --nproc_per_node 8 train_full_sft.py
```
The system uses `init_distributed_mode` to set up the NCCL backend and `DistributedDataParallel` wrappers [trainer/trainer_utils.py:70-85]().

### Memory Optimization
- **Gradient Accumulation**: Use `accumulation_steps` to simulate larger batch sizes on consumer GPUs [trainer/trainer_utils.py:30-30]().
- **Mixed Precision**: All scripts utilize `torch.cuda.amp.autocast` (or `torch.amp.autocast`) for `bfloat16`/`float16` training [trainer/trainer_utils.py:209]().

Sources: [README.md:93-94](), [trainer/trainer_utils.py:70-120]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/LLM-structure-moe.jpg](images/LLM-structure-moe.jpg)
- [model/model_minimind.py](model/model_minimind.py)

</details>



## Purpose and Scope

This document provides a comprehensive high-level overview of MiniMind's transformer-based neural network architecture. It covers the core components, configuration parameters, and implementation differences across its Dense and Mixture of Experts (MoE) variants. MiniMind's architecture is fully aligned with the **Qwen3** and **Qwen3-MoE** design ecosystem.

- For details on fundamental building blocks, see [Core Components](#2.1).
- For configuration parameters, see [Configuration System](#2.2).
- For model variants and design philosophy, see [Model Variants](#2.3).
- For the sparse MoE implementation, see [Mixture of Experts (MoE)](#2.4).
- For positional encoding and context extension, see [RoPE and Context Extension](#2.5).

Sources: [model/model_minimind.py:10-293]()

---

## Architecture Overview

MiniMind implements a **decoder-only transformer architecture** utilizing modern LLM design patterns. The codebase uses a clean hierarchy of classes: `MiniMindForCausalLM` as the high-level wrapper, `MiniMindModel` as the transformer backbone, and `MiniMindBlock` as the repeating transformer layer.

### System Hierarchy and Code Entities

The diagram below associates logical system components with their corresponding code entities and file locations in the codebase.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Input[""Token IDs [batch, seq_len]""]
        Output[""Next Token Logits [batch, seq_len, vocab_size]""]
    end

    subgraph "CodeEntitySpace"
        subgraph "TopLevelWrapper"
            LMHead[""MiniMindForCausalLM (model/model_minimind.py)""]
            TiedWeights[""Weight Tying: embed_tokens = lm_head""]
        end

        subgraph "TransformerBackbone"
            Backbone[""MiniMindModel (model/model_minimind.py)""]
            Embed[""embed_tokens: Embedding""]
            Blocks[""layers: ModuleList[MiniMindBlock]""]
            FinalNorm[""norm: RMSNorm""]
        end

        subgraph "TransformerLayer"
            Block[""MiniMindBlock (model/model_minimind.py)""]
            Attn[""self_attn: Attention""]
            FFN[""mlp: FeedForward | MOEFeedForward""]
            PreNorm[""input_layernorm: RMSNorm""]
            PostNorm[""post_attention_layernorm: RMSNorm""]
        end
    end

    Input --> LMHead
    LMHead --> Backbone
    Backbone --> Embed
    Embed --> Blocks
    Blocks -. "n_layers" .-> Block
    Block --> PreNorm
    PreNorm --> Attn
    Attn --> PostNorm
    PostNorm --> FFN
    Blocks --> FinalNorm
    FinalNorm --> LMHead
    LMHead --> Output

    TiedWeights -. "references" .-> Embed
    TiedWeights -. "references" .-> LMHead
```
Sources: [model/model_minimind.py:90-293]()

### Key Architectural Decisions

MiniMind mirrors `Qwen3` design patterns to maximize performance on lightweight hardware:

| Feature | Implementation | Code Entity | Benefit |
|---------|----------------|-------------|---------|
| **Normalization** | RMSNorm | `RMSNorm` [model/model_minimind.py:49-59]() | Eliminates mean-centering overhead for faster training. |
| **Activation** | SwiGLU | `FeedForward` [model/model_minimind.py:219-232]() | Enhances representation capacity via gated nonlinearities. |
| **Positioning** | RoPE + YaRN | `apply_rotary_pos_emb` [model/model_minimind.py:79-83]() | Provides relative positional encoding with long-context scaling. |
| **Attention** | GQA | `Attention` [model/model_minimind.py:90-147]() | Grouped Query Attention reduces memory footprint of KV cache. |
| **MoE Design** | Dense-aligned | `MOEFeedForward` [model/model_minimind.py:291-293]() | Streamlines sparse routing without shared experts. |

Sources: [model/model_minimind.py:49-147](), [model/model_minimind.py:219-293]()

---

## Configuration System

The `MiniMindConfig` class manages all architectural hyperparameters and inherits from `transformers.PretrainedConfig` for native compatibility with the HuggingFace ecosystem.

### Configuration Structure

The configuration dictates whether the model initializes as a standard Dense transformer or a sparse Mixture of Experts model via the `use_moe` flag.

```mermaid
graph LR
    subgraph "ConfigSpace"
        Core[""Core Architecture: hidden_size, num_hidden_layers, vocab_size""]
        Attn[""Attention Logic: num_attention_heads, num_key_value_heads, flash_attn""]
        MoE[""MoE Settings: use_moe, num_experts, num_experts_per_tok""]
        Context[""Context & RoPE: max_position_embeddings, rope_theta, inference_rope_scaling""]
    end

    Core --> Attn
    Attn --> MoE
    MoE --> Context
```
Sources: [model/model_minimind.py:10-46]()

For details on customizing these parameters, see [Configuration System](#2.2).

---

## Model Variants

MiniMind supports two core variants optimized for resource-constrained training and evaluation:

| Variant | Parameters | d_model | n_layers | MoE Config | Target Ecosystem |
|---------|------------|---------|----------|------------|------------------|
| **MiniMind-3** | ~64M | 768 | 8 | N/A (Dense) | Qwen3 Dense |
| **MiniMind-3-MoE** | ~198M (Total) / ~64M (Active) | 768 | 8 | 4 Experts, Top-1 | Qwen3-MoE |

### Design Philosophy
MiniMind adopts a "Narrow-Tall" paradigm, favoring model depth and efficient parameter distribution over raw width. The `minimind-3-moe` variant uses **Top-1 routing** across 4 experts, keeping the active parameters per token identical to the Dense counterpart while boosting total capacity.

For a detailed comparative analysis, see [Model Variants](#2.3).

Sources: [model/model_minimind.py:10-46]()

---

## Core Components

The foundational building blocks include:
- **RMSNorm**: Applied prior to attention and feed-forward blocks [model/model_minimind.py:49-59]().
- **Grouped Query Attention (GQA)**: Configures `num_key_value_heads` lower than `num_attention_heads` to reduce KV memory overhead [model/model_minimind.py:90-107]().
- **SwiGLU**: Realized through `gate_proj`, `up_proj`, and `down_proj` layers [model/model_minimind.py:219-232]().
- **Residual Blocks**: Encapsulated within `MiniMindBlock` to facilitate deep gradient propagation [model/model_minimind.py:293]().

For detailed implementations, see [Core Components](#2.1).

Sources: [model/model_minimind.py:49-293]()

---

## Mixture of Experts (MoE)

MiniMind's MoE routing strategy aligns directly with **Qwen3-MoE**:
- **Sparse Routing**: Employs `MoEGate` to compute routing weights [model/model_minimind.py:235-288]().
- **Top-1 Selection**: Routes each token to the single highest-scoring expert (`num_experts_per_tok=1`) [model/model_minimind.py:41]().
- **No Shared Experts**: Omits shared expert layers to keep routing logic clean and memory-efficient.
- **Auxiliary Loss**: Computes load-balancing loss (`router_aux_loss_coef`) to prevent expert collapse [model/model_minimind.py:269-286]().

For deep dives into routing mechanics, see [Mixture of Experts (MoE)](#2.4).

Sources: [model/model_minimind.py:40-46](), [model/model_minimind.py:235-293]()

---

## RoPE and Context Extension

Positional information is injected via Rotary Position Embeddings:
- **Frequency Precomputation**: Frequencies are calculated via `precompute_freqs_cis` [model/model_minimind.py:61-77]().
- **YaRN Scaling**: Supports long-context extrapolation up to 32,768 tokens via YaRN interpolation parameters [model/model_minimind.py:63-72]().
- **Inference Scaling**: Toggleable through the `inference_rope_scaling` configuration flag [model/model_minimind.py:30-38]().

For mathematical derivations and scaling logic, see [RoPE and Context Extension](#2.5).

Sources: [model/model_minimind.py:27-83]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/model_minimind.py](model/model_minimind.py)

</details>



This document details the fundamental building blocks of the MiniMind transformer architecture. It covers the normalization layers, positional embeddings, attention mechanisms, feed-forward networks, and how these components are assembled into transformer blocks. For model configuration parameters, see [Configuration System (2.2)](). For MoE-specific components, see [Mixture of Experts (MoE) (2.4)](). For model variants and size comparisons, see [Model Variants (2.3)]().

## Overview

The MiniMind architecture implements a decoder-only transformer with modern optimizations. The core components are defined in [model/model_minimind.py:49-293]() and include:

- `RMSNorm`: Root Mean Square Layer Normalization for stable training [model/model_minimind.py:50-60]().
- `Attention`: Multi-head attention with Grouped Query Attention (GQA) and Rotary Position Embeddings (RoPE) [model/model_minimind.py:91-216]().
- `FeedForward`: Standard gated feed-forward network with SiLU activation [model/model_minimind.py:219-232]().
- `MiniMindBlock`: Transformer block combining attention and feed-forward with residual connections [model/model_minimind.py:293]().
- `MiniMindModel`: Stack of transformer blocks with embedding and output layers [model/model_minimind.py:293]().

Sources: [model/model_minimind.py:49-293]()

## Component Architecture

```mermaid
graph TB
    Input["Token IDs<br/>(batch_size, seq_len)"]
    
    Embedding["nn.Embedding<br/>embed_tokens"]
    
    subgraph TransformerBlock["MiniMindBlock (×N layers)"]
        InputNorm["RMSNorm<br/>input_layernorm"]
        AttentionModule["Attention<br/>self_attn"]
        Residual1["Residual Connection"]
        PostNorm["RMSNorm<br/>post_attention_layernorm"]
        FFNModule["FeedForward or MOEFeedForward<br/>mlp"]
        Residual2["Residual Connection"]
    end
    
    FinalNorm["RMSNorm<br/>norm"]
    LMHead["nn.Linear<br/>lm_head"]
    Output["Logits<br/>(batch_size, seq_len, vocab_size)"]
    
    Input --> Embedding
    Embedding --> InputNorm
    InputNorm --> AttentionModule
    AttentionModule --> Residual1
    Residual1 --> PostNorm
    PostNorm --> FFNModule
    FFNModule --> Residual2
    Residual2 -->|Next Layer| InputNorm
    Residual2 -->|Final Layer| FinalNorm
    FinalNorm --> LMHead
    LMHead --> Output
```

Sources: [model/model_minimind.py:293](), [model/model_minimind.py:293]()

## RMSNorm Layer

The `RMSNorm` class implements Root Mean Square Layer Normalization, a computationally efficient alternative to LayerNorm that omits mean centering and bias terms [model/model_minimind.py:50-60]().

### Implementation

The implementation performs normalization in `float32` for numerical stability before casting back to the input tensor's type [model/model_minimind.py:60-60]().

```python
class RMSNorm(torch.nn.Module):
    def __init__(self, dim: int, eps: float = 1e-5):
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))

    def norm(self, x):
        return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + self.eps)

    def forward(self, x):
        return (self.weight * self.norm(x.float())).type_as(x)
```

The normalization formula is: `x_normalized = x / sqrt(mean(x²) + eps) * weight` [model/model_minimind.py:57-57]().

### Key Features

| Feature | Description |
|---------|-------------|
| **Computation** | Computes RMS over the last dimension [model/model_minimind.py:57-57]() |
| **Learnable Parameter** | `weight` parameter (dim,) for per-dimension scaling [model/model_minimind.py:54-54]() |
| **Numerical Stability** | `eps` (default 1e-6 in config) prevents division by zero [model/model_minimind.py:28-28]() |
| **Type Safety** | Normalizes in float32, then converts back to input dtype [model/model_minimind.py:60-60]() |

**Usage in Architecture:**
- Pre-attention normalization (`input_layernorm`) [model/model_minimind.py:293]()
- Post-attention normalization (`post_attention_layernorm`) [model/model_minimind.py:293]()
- Final output normalization (`norm`) [model/model_minimind.py:293]()

Sources: [model/model_minimind.py:49-60](), [model/model_minimind.py:293](), [model/model_minimind.py:293]()

## Rotary Position Embeddings (RoPE)

RoPE encodes positional information by rotating query and key representations. The implementation supports YaRN (Yet another RoPE extensioN) for extrapolating to longer contexts [model/model_minimind.py:64-73]().

### Frequency Computation

The `precompute_freqs_cis` function generates rotation matrices for all positions up to the maximum sequence length [model/model_minimind.py:62-78]().

```mermaid
graph LR
    Dim["head_dim"]
    Theta["rope_theta<br/>(rope_base)"]
    
    FreqBase["Base Frequencies<br/>1/(θ^(2i/d))"]
    
    YaRN{"YaRN Scaling<br/>Enabled?"}
    
    ScaledFreqs["Scaled Frequencies<br/>with linear ramp"]
    UnscaledFreqs["Unscaled Frequencies"]
    
    Positions["Position Indices<br/>t ∈ [0, end)"]
    
    OuterProduct["Outer Product<br/>t ⊗ freqs"]
    
    CosSin["freqs_cos, freqs_sin<br/>(end, head_dim)"]
    
    Dim --> FreqBase
    Theta --> FreqBase
    FreqBase --> YaRN
    YaRN -->|Yes| ScaledFreqs
    YaRN -->|No| UnscaledFreqs
    ScaledFreqs --> OuterProduct
    UnscaledFreqs --> OuterProduct
    Positions --> OuterProduct
    OuterProduct --> CosSin
```

### YaRN Scaling

When sequence length exceeds `original_max_position_embeddings`, YaRN applies frequency-dependent scaling via a linear ramp [model/model_minimind.py:69-73]().

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `factor` | Scale factor for extrapolation | 16 [model/model_minimind.py:35-35]() |
| `beta_fast` | High-frequency threshold | 32 [model/model_minimind.py:33-33]() |
| `beta_slow` | Low-frequency threshold | 1 [model/model_minimind.py:34-34]() |
| `attention_factor` | Attention score scaling | 1.0 [model/model_minimind.py:37-37]() |

Sources: [model/model_minimind.py:62-78](), [model/model_minimind.py:32-39]()

### Rotation Application

The `apply_rotary_pos_emb` function applies rotations to query and key tensors using a `rotate_half` helper [model/model_minimind.py:80-84]().

The rotation is applied by:
1. Splitting each vector into two halves [model/model_minimind.py:81-81]().
2. Rotating using: `(x_cos, x_sin) → x_cos*cos - x_sin*sin, x_cos*sin + x_sin*cos` [model/model_minimind.py:82-83]().

Sources: [model/model_minimind.py:80-84](), [model/model_minimind.py:119-119]()

## Attention Mechanism

The `Attention` class implements multi-head attention with Grouped Query Attention (GQA), RoPE, and Flash Attention optimizations [model/model_minimind.py:91-216]().

### Architecture

```mermaid
graph TB
    Input["Hidden States<br/>(batch, seq_len, hidden_size)"]
    
    QProj["q_proj<br/>Linear(hidden_size → n_heads × head_dim)"]
    KProj["k_proj<br/>Linear(hidden_size → n_kv_heads × head_dim)"]
    VProj["v_proj<br/>Linear(hidden_size → n_kv_heads × head_dim)"]
    
    Reshape["Reshape to<br/>(batch, seq_len, n_heads, head_dim)"]
    
    QNorm["q_norm<br/>RMSNorm"]
    KNorm["k_norm<br/>RMSNorm"]
    
    RoPE["apply_rotary_pos_emb<br/>Apply RoPE to Q, K"]
    
    KVCache{"KV Cache?"}
    ConcatKV["Concatenate with<br/>past_key_value"]
    NoCache["Use current K, V"]
    
    RepeatKV["repeat_kv<br/>Expand KV to match Q heads"]
    
    FlashCheck{"Flash Attention<br/>Available?"}
    
    FlashAttn["F.scaled_dot_product_attention"]
    ManualAttn["Manual Attention<br/>Q@K^T / sqrt(d), softmax, @V"]
    
    OProj["o_proj<br/>Linear(n_heads × head_dim → hidden_size)"]
    
    Input --> QProj
    Input --> KProj
    Input --> VProj
    
    QProj --> Reshape
    KProj --> Reshape
    VProj --> Reshape
    
    Reshape --> QNorm
    Reshape --> KNorm
    
    QNorm --> RoPE
    KNorm --> RoPE
    
    RoPE --> KVCache
    KVCache -->|Yes| ConcatKV
    KVCache -->|No| NoCache
    
    ConcatKV --> RepeatKV
    NoCache --> RepeatKV
    
    RepeatKV --> FlashCheck
    FlashCheck -->|Yes| FlashAttn
    FlashCheck -->|No| ManualAttn
    
    FlashAttn --> OProj
    ManualAttn --> OProj
```

Sources: [model/model_minimind.py:111-216]()

### Grouped Query Attention (GQA)

GQA reduces memory and computation by sharing key-value heads across multiple query heads [model/model_minimind.py:94-97](). The `repeat_kv` function expands KV heads to match query heads [model/model_minimind.py:86-89]().

| Configuration | Query Heads | KV Heads | Ratio |
|---------------|-------------|----------|-------|
| **Multi-Head** | `n_heads` | `n_heads` | 1:1 |
| **Grouped Query** | `n_heads` | `n_kv_heads` | n:1 |

Sources: [model/model_minimind.py:86-89](), [model/model_minimind.py:124-124]()

### Flash Attention

When available, the implementation uses PyTorch's fused `scaled_dot_product_attention` [model/model_minimind.py:196-197]().

**Activation Conditions:**
- PyTorch >= 2.0 with `F.scaled_dot_product_attention` available [model/model_minimind.py:109-109]().
- `flash_attn=True` in config [model/model_minimind.py:21-21]().
- `seq_len > 1` (multi-token sequences) [model/model_minimind.py:125-125]().
- No custom attention mask or mask is all ones [model/model_minimind.py:125-125]().

Sources: [model/model_minimind.py:109-109](), [model/model_minimind.py:196-212]()

## Feed-Forward Network

The `FeedForward` class implements a gated feed-forward network with SiLU activation [model/model_minimind.py:219-232]().

### Architecture

```mermaid
graph LR
    Input["x<br/>(batch, seq_len, hidden_size)"]
    
    GateProj["gate_proj<br/>Linear(hidden_size → intermediate_size)"]
    UpProj["up_proj<br/>Linear(hidden_size → intermediate_size)"]
    
    SiLU["SiLU Activation"]
    
    Multiply["Element-wise<br/>Multiplication"]
    
    DownProj["down_proj<br/>Linear(intermediate_size → hidden_size)"]
    
    Output["Output"]
    
    Input --> GateProj
    Input --> UpProj
    
    GateProj --> SiLU
    SiLU --> Multiply
    UpProj --> Multiply
    
    Multiply --> DownProj
    DownProj --> Output
```

Sources: [model/model_minimind.py:219-232]()

### Implementation Details

**Intermediate Size Calculation:**
The intermediate size is computed to be roughly $8/3 \times hidden\_size$, rounded to the nearest 64 [model/model_minimind.py:26-26]().

**Forward Pass Formula:**
`output = down_proj(SiLU(gate_proj(x)) * up_proj(x))` [model/model_minimind.py:230-230]().

Sources: [model/model_minimind.py:219-232]()

## Transformer Block Assembly

The `MiniMindBlock` class combines attention and feed-forward components with pre-normalization and residual connections [model/model_minimind.py:293]().

### Implementation

The block uses a pre-normalization architecture where normalization occurs before the attention and MLP sub-layers [model/model_minimind.py:293]().

```python
# Attention sub-layer
residual = hidden_states
hidden_states = self.input_layernorm(hidden_states)
hidden_states, past_kv = self.self_attn(hidden_states, ...)
hidden_states = hidden_states + residual

# MLP sub-layer
hidden_states = hidden_states + self.mlp(self.post_attention_layernorm(hidden_states))
```

Sources: [model/model_minimind.py:293]()

## Model Architecture Overview

### MiniMindModel

The `MiniMindModel` class stacks transformer blocks and manages embeddings and position encodings [model/model_minimind.py:293]().

| Component | Type | Purpose |
|-----------|------|---------|
| `embed_tokens` | `nn.Embedding` | Token to vector conversion [model/model_minimind.py:293]() |
| `layers` | `nn.ModuleList` | Stack of `MiniMindBlock` [model/model_minimind.py:293]() |
| `norm` | `RMSNorm` | Final output normalization [model/model_minimind.py:293]() |
| `freqs_cos`, `freqs_sin` | Registered buffers | Precomputed RoPE frequencies [model/model_minimind.py:293]() |

Sources: [model/model_minimind.py:293]()

### MiniMindForCausalLM

The `MiniMindForCausalLM` wrapper adds language modeling capabilities [model/model_minimind.py:293]().

| Component | Purpose |
|-----------|---------|
| `lm_head` | Projects hidden states to vocabulary logits [model/model_minimind.py:293]() |
| Weight Tying | Ties `embed_tokens.weight` to `lm_head.weight` [model/model_minimind.py:293]() |

Sources: [model/model_minimind.py:293]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/model_minimind.py](model/model_minimind.py)

</details>



The Configuration System in MiniMind provides a centralized mechanism to define and customize the architecture of all model variants, including the MiniMind-3 series. The `MiniMindConfig` class serves as the single source of truth for model hyperparameters, controlling dimensions, attention mechanisms, and advanced features like Mixture-of-Experts (MoE) routing and YaRN-based RoPE extrapolation.

---

## MiniMindConfig Class

The `MiniMindConfig` class inherits from Hugging Face's `PretrainedConfig`, ensuring seamless integration with the Transformers ecosystem while defining MiniMind-specific parameters. It is defined in `[model/model_minimind.py:10-44]()`.

### Configuration Architecture and Data Flow

The following diagram illustrates how configuration parameters are structured and how they propagate to core model components in the codebase.

**MiniMind Configuration Entity Map**

```mermaid
graph TB
    subgraph "Configuration Inheritance"
        PretrainedConfig["PretrainedConfig"]
        MiniMindConfig["MiniMindConfig"]
        PretrainedConfig --> MiniMindConfig
    end
    
    subgraph "Model Instantiation"
        MiniMindConfig --> MiniMindModel["MiniMindModel"]
        MiniMindConfig --> MiniMindForCausalLM["MiniMindForCausalLM"]
    end
    
    subgraph "Parameter Distribution"
        MiniMindConfig --> Attention["Attention"]
        MiniMindConfig --> MOEFeedForward["MOEFeedForward"]
        MiniMindConfig --> RoPE["precompute_freqs_cis"]
    end
    
    MiniMindModel --> Attention
    MiniMindModel --> MOEFeedForward
    MiniMindModel --> RoPE
```

Sources: `[model/model_minimind.py:10-44]()`

---

## Configuration Parameters

The configuration system organizes parameters into functional categories that define the model's structural identity.

### Basic Model Parameters

These parameters define the fundamental dimensions of the transformer architecture `[model/model_minimind.py:12-28]()`.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `vocab_size` | int | 6400 | Size of the BPE tokenizer vocabulary |
| `hidden_size` | int | 768 | Dimension of hidden states (`d_model`) |
| `num_hidden_layers` | int | 8 | Number of transformer decoder blocks |
| `intermediate_size` | int | *Auto* | FFN intermediate dimension |
| `hidden_act` | str | 'silu' | Activation function (SwiGLU) |
| `dropout` | float | 0.0 | Dropout probability |
| `rms_norm_eps` | float | 1e-6 | Epsilon for numerical stability in `RMSNorm` |

The `intermediate_size` is automatically calculated to align with SwiGLU requirements using the formula: `math.ceil(hidden_size * math.pi / 64) * 64` `[model/model_minimind.py:26]()`.

Sources: `[model/model_minimind.py:12-28]()`

### Attention and GQA Parameters

MiniMind uses Grouped Query Attention (GQA) to balance performance and memory efficiency `[model/model_minimind.py:91-109]()`.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_attention_heads` | int | 8 | Number of query heads |
| `num_key_value_heads` | int | 4 | Number of KV heads (GQA) |
| `head_dim` | int | *Auto* | Dimension per head (`hidden_size // heads`) |
| `flash_attn` | bool | True | Enable `scaled_dot_product_attention` |

Sources: `[model/model_minimind.py:22-24]()`, `[model/model_minimind.py:91-109]()`

### Position Encoding (RoPE) and YaRN

MiniMind implements Rotary Position Embeddings with YaRN (Yet another RoPE extensioN) for context window extension `[model/model_minimind.py:62-78]()`.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_position_embeddings` | int | 32768 | Maximum supported sequence length |
| `rope_theta` | float | 1e6 | Base frequency for RoPE |
| `inference_rope_scaling` | bool | False | Toggle YaRN scaling for inference |

When `inference_rope_scaling` is enabled, a `rope_scaling` dictionary is initialized with specific YaRN hyperparameters (factor 16, `beta_fast` 32, `beta_slow` 1) to allow extrapolation `[model/model_minimind.py:31-39]()`.

Sources: `[model/model_minimind.py:27-39]()`, `[model/model_minimind.py:62-78]()`

### MoE-Specific Parameters

For Mixture-of-Experts variants (`use_moe=True`), the following parameters control routing and expert architecture `[model/model_minimind.py:40-45]()`.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_experts` | int | 4 | Total number of experts |
| `num_experts_per_tok` | int | 1 | Number of experts selected (Top-K) |
| `moe_intermediate_size` | int | *Auto* | Intermediate size for each expert |
| `norm_topk_prob` | bool | True | Normalize routing probabilities |
| `router_aux_loss_coef` | float | 5e-4 | Weight for load balancing loss |

Sources: `[model/model_minimind.py:40-45]()`

---

## Configuration-to-Code Mapping

This diagram bridges configuration parameters to the specific PyTorch modules and functions they instantiate.

**Architectural Flow**

```mermaid
graph LR
    subgraph "MiniMindConfig"
        HS["hidden_size"]
        NL["num_hidden_layers"]
        UM["use_moe"]
        IRS["inference_rope_scaling"]
    end

    subgraph "ModelComponents"
        Block["MiniMindBlock"]
        Attn["Attention"]
        MoE["MOEFeedForward"]
        RoPE_Func["precompute_freqs_cis"]
    end

    HS --> Block
    NL --> Block
    UM --> MoE
    IRS --> RoPE_Func
    HS --> Attn
```

Sources: `[model/model_minimind.py:62]`, `[model/model_minimind.py:91]`, `[model/model_minimind.py:293]()`

---

## Model Ecosystem Compatibility

The configuration system is designed to be convertible to other formats for broader ecosystem support. The `scripts/convert_model.py` utility maps `MiniMindConfig` attributes to `Qwen3Config` or `Qwen3MoeConfig`.

| MiniMindConfig Parameter | Qwen3 Equivalent | Conversion Logic |
|:---|:---|:---|
| `hidden_size` | `hidden_size` | Direct mapping `[scripts/convert_model.py:45]()` |
| `num_hidden_layers` | `num_hidden_layers` | Direct mapping `[scripts/convert_model.py:47]()` |
| `use_moe` | `Qwen3MoeConfig` | Trigger class selection `[scripts/convert_model.py:64]()` |
| `intermediate_size` | `intermediate_size` | Direct mapping `[scripts/convert_model.py:46]()` |

Sources: `[scripts/convert_model.py:40-71]()`

---

## Customizing Architecture

Users can customize the model by initializing `MiniMindConfig` with specific arguments before passing it to the model factory.

### Example: Creating a Custom Configuration

```python
from model.model_minimind import MiniMindConfig, MiniMindForCausalLM

# Custom configuration
config = MiniMindConfig(
    hidden_size=512,
    num_hidden_layers=16,
    num_attention_heads=8,
    num_key_value_heads=2,
    use_moe=False,
    flash_attn=True
)

# Instantiate model
model = MiniMindForCausalLM(config)
```

Sources: `[model/model_minimind.py:12-39]()`

---

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model/model_minimind.py](model/model_minimind.py)

</details>



## Purpose and Scope

This document compares the MiniMind-3 model architectures: **minimind-3** (Dense, 64M parameters) and **minimind-3-moe** (Mixture of Experts, 198M total / 64M active parameters) [README.md:103-104](). It details their architectural evolution, alignment with the **Qwen3** ecosystem, the "narrow-tall" design philosophy, and the transition to a simplified Mixture of Experts (MoE) structure without shared experts [README.md:120-121]().

For implementation details of the routing logic, see [Mixture of Experts (MoE)](#2.4). For foundational building blocks, see [Core Components](#2.1).

Sources: [README.md:101-104](), [README.md:120-121](), [model/model_minimind.py:10-45]()

---

## Overview of Model Variants

The MiniMind-3 series updates the architecture and default configurations to achieve ecosystem compatibility with `Qwen3 / Qwen3-MoE` while maintaining a parameter budget suitable for personal GPU training [README.md:87]().

| Variant | Total Parameters | Active Parameters | Hidden Size | Layers | Experts | Top-K |
|---------|------------------|-------------------|-------------|--------|---------|-------|
| **minimind-3** | 64M | 64M | 768 | 8 | - | - |
| **minimind-3-moe** | 198M | 64M | 768 | 8 | 4 | 1 |

**Key Architectural Standards:**
- **Vocabulary**: 6,400 tokens using BPE + ByteLevel encoding [model/model_minimind.py:18]().
- **Attention**: Grouped-Query Attention (GQA) with `num_attention_heads=8` and `num_key_value_heads=4` [model/model_minimind.py:22-23]().
- **Context**: Default `max_position_embeddings=32768` with YaRN-based RoPE scaling [model/model_minimind.py:27-38]().
- **Activation**: SwiGLU (`silu`) activation in all FeedForward networks [model/model_minimind.py:25]().

Sources: [README.md:101-104](), [README.md:120-121](), [model/model_minimind.py:10-45]()

---

## Architecture Comparison Diagram

The following diagram bridges natural language variant definitions to the specific Python classes and configuration parameters implemented in `model/model_minimind.py`.

```mermaid
graph TB
    subgraph Natural_Language_Space["Natural Language Space"]
        NL_Dense["minimind-3 (Dense 64M)"]
        NL_MoE["minimind-3-moe (198M / 64M Active)"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        Config["MiniMindConfig<br/>hidden_size=768<br/>num_hidden_layers=8"]
        Model["MiniMindForCausalLM"]
        Block["MiniMindBlock"]
        DenseFFN["FeedForward"]
        MoEGate["MoEGate"]
        MoEClass["MOEFeedForward"]
        Experts["experts: nn.ModuleList"]

        Config --> Model
        Model --> Block
        Block --> DenseFFN
        Block --> MoEClass
        MoEClass --> MoEGate
        MoEClass --> Experts
    end

    NL_Dense -.->|"instantiates with use_moe=False"| Config
    NL_MoE -.->|"instantiates with use_moe=True"| Config
```

Sources: [model/model_minimind.py:10-45](), [model/model_minimind.py:91-122](), [README.md:120-121]()

---

## Dense Architecture: minimind-3 (64M)

The standard dense variant serves as the baseline for the MiniMind-3 series. It balances parameter count and representational depth.

### Configuration
- `hidden_size=768` [model/model_minimind.py:12]()
- `num_hidden_layers=8` [model/model_minimind.py:12]()
- `intermediate_size=2048` (calculated via `math.ceil(hidden_size * math.pi / 64) * 64`) [model/model_minimind.py:26]()
- `use_moe=False` [model/model_minimind.py:12]()

### Design Rationale: Narrow-Tall vs. Balanced
MiniMind-3 uses 8 layers with a wider `hidden_size` (768) compared to earlier 26M iterations [README.md:103](). This strikes a balance between abstract logic capacity in deeper networks and hardware kernel efficiency for KV-cache operations in GQA.

Sources: [model/model_minimind.py:12-26](), [README.md:103]()

---

## MoE Architecture: minimind-3-moe (198M)

The MoE variant introduces sparse activation. In MiniMind-3, the MoE structure aligns with `Qwen3-MoE` standards by removing the shared expert design present in earlier versions [README.md:121]().

### Configuration
- `hidden_size=768` [model/model_minimind.py:12]()
- `num_hidden_layers=8` [model/model_minimind.py:12]()
- `use_moe=True` [model/model_minimind.py:16]()
- `num_experts=4` [model/model_minimind.py:41]()
- `num_experts_per_tok=1` (Top-1 Routing) [model/model_minimind.py:42]()

### Architectural Differences
Unlike the dense model where every token passes through a single FeedForward network, the MoE variant routes tokens through a subset of expert layers.

1. **Active Parameters**: With `num_experts_per_tok=1`, FLOPs during inference remain equivalent to the 64M dense model [model/model_minimind.py:42]().
2. **No Shared Experts**: Omitting shared experts simplifies alignment with `Qwen3-MoE` [README.md:121]().
3. **Routing Logic**: Computes gating probabilities and routes tokens dynamically [model/model_minimind.py:252-287]().

Sources: [README.md:121](), [model/model_minimind.py:12-46]()

---

## Data Flow: Dense vs. MoE Block

The following diagram illustrates how `MiniMindBlock` conditionally routes tensors through `FeedForward` or `MOEFeedForward`.

```mermaid
graph LR
    Input["Input Tensor<br/>(bsz, seq, dim)"]

    subgraph MiniMindBlock["MiniMindBlock"]
        Norm1["RMSNorm"]
        Attn["Attention"]
        Res1["Residual Connection"]
        Norm2["RMSNorm"]

        subgraph FFN_Selection["Conditional MLP Selection"]
            DenseFFN["FeedForward<br/>(use_moe=False)"]
            MoEGate["MoEGate<br/>(Top-1 Router)"]
            MoEFeedForward["MOEFeedForward<br/>(use_moe=True)"]
            Experts["nn.ModuleList[Experts]"]
        end

        Res2["Residual Connection"]
    end

    Input --> Norm1
    Norm1 --> Attn
    Attn --> Res1
    Res1 --> Norm2
    
    Norm2 --> DenseFFN
    Norm2 --> MoEGate
    MoEGate --> Experts
    Experts --> MoEFeedForward
    
    DenseFFN --> Res2
    MoEFeedForward --> Res2
    Res2 --> Output["Output Tensor"]
```

### Implementation Details
- **MLP Selection**: `MiniMindBlock` checks `config.use_moe` to instantiate either `FeedForward` or `MOEFeedForward` [model/model_minimind.py:16]().
- **Routing**: `MOEFeedForward` invokes gating mechanisms to obtain expert indices and weights [model/model_minimind.py:41-45]().
- **Normalization**: `norm_topk_prob` normalizes routing probabilities [model/model_minimind.py:44]().

Sources: [model/model_minimind.py:10-46](), [README.md:120-121]()

---

## Variant Comparison Table and Use Cases

| Feature | minimind-3 (Dense) | minimind-3-moe |
|---------|--------------------|----------------|
| **Total Params** | ~64M | ~198M |
| **Active Params** | 64M | 64M |
| **FFN Structure** | Single SwiGLU MLP | 4 Sparse MLPs |
| **Routing** | N/A | Top-1 (Gate) |
| **Auxiliary Loss** | No | Yes (Load Balancing) |
| **Inference FLOPs** | Baseline | ~Baseline |
| **Use Case** | General purpose, fast training | Higher capacity, multi-domain |

### Use Case Analysis
- **minimind-3 (Dense)**: Ideal for rapid pretraining, constrained memory environments, and edge deployment where model footprint must strictly adhere to 64M parameters [README.md:103]().
- **minimind-3-moe**: Recommended for multi-domain training where expert specialization improves knowledge capacity without increasing inference compute [README.md:104]().

Sources: [README.md:103-104](), [model/model_minimind.py:10-46]()

---

## Configuration Mapping

The `MiniMindConfig` class manages initialization parameters for both variants [model/model_minimind.py:10-46](). The intermediate sizes are derived dynamically:

```python
self.intermediate_size = kwargs.get("intermediate_size", math.ceil(hidden_size * math.pi / 64) * 64)
self.moe_intermediate_size = kwargs.get("moe_intermediate_size", self.intermediate_size)
```

For 768-dim models:
- **Dense**: Utilizes `intermediate_size` (2048) for its single MLP layer.
- **MoE**: Utilizes `moe_intermediate_size` for each of its 4 expert MLPs.

Sources: [model/model_minimind.py:10-46]()

---

# Page: Mixture of Experts (MoE)

# Mixture of Experts (MoE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/model_minimind.py](model/model_minimind.py)

</details>



## Purpose and Scope

This page documents the Mixture of Experts (MoE) architecture implementation in MiniMind, which provides increased model capacity without proportionally increasing computational cost per token. MiniMind's MoE implementation aligns with the **Qwen3-MoE** ecosystem, utilizing a sparse expert layer where each token is dynamically routed to a single expert (Top-1). This page covers the MoE configuration, gating mechanism, expert routing logic, auxiliary load-balancing loss, and the specific architectural decision to remove shared experts in the latest version.

For information about the base feed-forward network that MoE extends, see [Core Components](./2.1). For overall model architecture, see [Model Architecture](./2). For the specific MoE model variant (198M parameters), see [Model Variants](./2.3).

Sources: [model/model_minimind.py:12-16](), [model/model_minimind.py:40-41](), [scripts/convert_model.py:64-71]()

---

## Overview

The MoE implementation in MiniMind enables conditional computation through a sparse expert architecture. Instead of processing every token through the same feed-forward network, MoE maintains multiple expert networks and uses a learned gating mechanism to route each token to the best-suited expert.

In the `minimind-3-moe` version, the architecture is aligned with **Qwen3-MoE**, featuring **4 routed experts** with **Top-1 routing**. This means only 1 out of 4 experts is activated per token, keeping the active parameter count identical to the dense model while the total parameter count grows to ~198M. Notably, the shared expert design from previous versions has been removed to align with the Qwen3 specification.

Sources: [model/model_minimind.py:12-16](), [model/model_minimind.py:40-41](), [scripts/convert_model.py:64-71]()

---

## Configuration Parameters

MoE functionality is controlled through `MiniMindConfig`. MoE is disabled by default (`use_moe=False`).

### MoE Configuration Table

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_moe` | bool | False | Enable/disable MoE architecture. When False, standard `FeedForward` is used. [model/model_minimind.py:12-16]() |
| `num_experts` | int | 4 | Total number of routed expert networks available. [model/model_minimind.py:41]() |
| `num_experts_per_tok` | int | 1 | Number of experts each token is routed to (Top-k). [model/model_minimind.py:42]() |
| `moe_intermediate_size` | int | `intermediate_size` | The hidden dimension within each expert's SwiGLU layer. [model/model_minimind.py:43]() |
| `norm_topk_prob` | bool | True | Whether to normalize top-k probabilities to sum to 1. [model/model_minimind.py:44]() |
| `router_aux_loss_coef` | float | 5e-4 | Weighting coefficient ($\alpha$) for auxiliary load balancing loss. [model/model_minimind.py:45]() |

Sources: [model/model_minimind.py:12-45]()

---

## Architecture Components

### Diagram: MoE Architecture Flow

```mermaid
graph TD
    Input["Input: hidden_states"]
    
    subgraph Gating["Routing Logic MoEGate"]
        Gate["Gate Linear Projection"]
        Softmax["Softmax Scoring"]
        TopK["Top-1 Selection"]
        Normalize["Normalize Weights"]
    end
    
    subgraph Experts["Expert Pool MOEFeedForward"]
        Exp0["Expert 0 FeedForward"]
        Exp1["Expert 1 FeedForward"]
        Exp2["Expert 2 FeedForward"]
        Exp3["Expert 3 FeedForward"]
    end
    
    Combine["Weighted Summation"]
    AuxLoss["Auxiliary Loss Load Balancing"]
    
    Input --> Gate
    Gate --> Softmax
    Softmax --> TopK
    TopK --> Normalize
    Softmax -.-> AuxLoss
    
    Input --> Exp0
    Input --> Exp1
    Input --> Exp2
    Input --> Exp3
    
    Normalize --> Exp0
    Normalize --> Exp1
    Normalize --> Exp2
    Normalize --> Exp3
    
    Exp0 --> Combine
    Exp1 --> Combine
    Exp2 --> Combine
    Exp3 --> Combine
    
    Combine --> Output["Output: hidden_states"]
```

The `MOEFeedForward` layer processes tokens by first calculating routing probabilities via `MoEGate`, selecting the top expert, and then executing only that expert's `FeedForward` logic for the specific token.

Sources: [model/model_minimind.py:236-293]()

---

## MoEGate: Gating Mechanism

The `MoEGate` class implements the learned gating network. It computes routing scores and handles the auxiliary loss computation required for load balancing during training.

### Diagram: MoEGate Internal Logic

```mermaid
graph LR
    Hidden["hidden_states"]
    Weight["gate.weight"]
    
    Logits["Logits = F.linear"]
    Probs["Probs = Softmax"]
    
    TopK["torch.topk"]
    
    Indices["topk_idx"]
    Weights["topk_weight"]
    
    Hidden --> Logits
    Weight --> Logits
    Logits --> Probs
    Probs --> TopK
    TopK --> Indices
    TopK --> Weights
```

**Key Logic:**
- **Linear Projection**: Projects the hidden state to a vector of size `num_experts` [model/model_minimind.py:254]().
- **Top-K Selection**: In MiniMind-3, `top_k` is 1 [model/model_minimind.py:41-42]().
- **Normalization**: If `norm_topk_prob` is True, the selected expert weights are re-normalized to sum to 1 [model/model_minimind.py:258-260]().

Sources: [model/model_minimind.py:236-262]()

---

## Auxiliary Load-Balancing Loss

To prevent "expert collapse" (where the gate always picks the same expert), an auxiliary loss is calculated. This loss encourages the router to distribute tokens evenly across all available experts.

### Loss Calculation

The auxiliary loss is computed as the product of the average routing probability and the actual expert load:

1. **Expert Load ($f_i$)**: The fraction of tokens assigned to expert $i$ [model/model_minimind.py:276-277]().
2. **Routing Probability ($P_i$)**: The average softmax probability assigned to expert $i$ across the batch [model/model_minimind.py:278]().
3. **Loss**: $Loss_{aux} = \alpha \cdot \sum_{i=1}^{N} (P_i \cdot f_i) \cdot N$ [model/model_minimind.py:280]().

```python
# Implementation in MoEGate
scores_for_aux = scores
topk_idx_for_aux_loss = topk_idx.view(-1)
mask_ce = F.one_hot(topk_idx_for_aux_loss, num_classes=self.n_routed_experts)
ce = mask_ce.float().mean(0) # Expert Load
Pi = scores_for_aux.mean(0)   # Expert Probability
fi = ce * self.n_routed_experts
aux_loss = (Pi * fi).sum() * self.alpha
```

This loss is accumulated across all layers and added to the final training objective in `MiniMindForCausalLM.forward` [model/model_minimind.py:293]().

Sources: [model/model_minimind.py:264-283](), [model/model_minimind.py:293]()

---

## MOEFeedForward: Expert Layer

The `MOEFeedForward` class replaces the standard `FeedForward` layer when `use_moe=True`. It manages the `ModuleList` of experts and handles token routing.

### Expert Routing Logic (Training)

During training, tokens are processed by their assigned experts using indexing:

1. **Expert Indexing**: The model identifies which tokens are assigned to which expert [model/model_minimind.py:293]().
2. **Expert Execution**: For each expert in the pool, the model runs the expert's forward pass on the subset of tokens assigned to it [model/model_minimind.py:293]().
3. **Weighted Sum**: The outputs are multiplied by the gate weights and summed into the final output tensor [model/model_minimind.py:293]().

### Expert Routing Logic (Inference)

For inference efficiency, MiniMind includes a `moe_infer` method (decorated with `@torch.no_grad()`) that optimizes routing by sorting tokens by their expert indices, allowing for contiguous memory access and batched expert execution [model/model_minimind.py:293]().

Sources: [model/model_minimind.py:291-293]()

---

## Integration and Qwen3 Alignment

### No Shared Experts
In alignment with **Qwen3-MoE**, MiniMind-3 has removed the "shared expert" (an expert that processes every token regardless of routing) used in previous versions. Every token now goes through exactly $K$ routed experts.

### Transformer Block Integration
The `MiniMindBlock` conditionally instantiates either `FeedForward` or `MOEFeedForward` based on the `use_moe` flag [model/model_minimind.py:293]().

### Loss Aggregation
In `MiniMindForCausalLM`, the auxiliary loss is extracted from each layer and summed to form the total `aux_loss` included in the model output [model/model_minimind.py:293]().

### Ecosystem Compatibility
The `convert_model.py` script supports converting MiniMind-MoE models to `Qwen3MoeForCausalLM` format [scripts/convert_model.py:64-71](). It specifically handles weight mapping for the `gate_up_proj` and `down_proj` to match the Qwen3 implementation [scripts/convert_model.py:73-79]().

Sources: [model/model_minimind.py:293](), [model/model_minimind.py:293](), [scripts/convert_model.py:64-79]()

---

## Code Entity Reference

| Entity | Location | Purpose |
| :--- | :--- | :--- |
| `MiniMindConfig` | [model/model_minimind.py:10]() | Holds MoE hyper-parameters (`num_experts`, `router_aux_loss_coef`). |
| `MoEGate` | [model/model_minimind.py:236]() | Computes Top-K indices and load-balancing loss. |
| `MOEFeedForward` | [model/model_minimind.py:291]() | Container for experts; handles routing and summation. |
| `FeedForward` | [model/model_minimind.py:219]() | The underlying SwiGLU network used for each expert. |
| `moe_infer` | [model/model_minimind.py:293]() | Optimized inference path for MoE routing. |
| `Qwen3MoeConfig` | [scripts/convert_model.py:64]() | Target configuration for Qwen3-MoE compatibility. |

Sources: [model/model_minimind.py:10-293](), [scripts/convert_model.py:64]()

---

# Page: RoPE and Context Extension

# RoPE and Context Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/rope_ppl.png](images/rope_ppl.png)
- [model/model_minimind.py](model/model_minimind.py)

</details>



## Purpose and Scope

This document details the implementation of Rotary Position Embeddings (RoPE) and context extension mechanisms in MiniMind. RoPE replaces traditional absolute position embeddings with a rotation-based approach that better handles sequences beyond training length. The YaRN (Yet another RoPE extensioN method) algorithm enables extrapolation to contexts up to 32,768 tokens (16× the default training length) without retraining, controlled by the `inference_rope_scaling` flag.

For information about the broader model architecture, see [Model Architecture](). For attention mechanism details, see [Core Components]().

---

## Rotary Position Embeddings (RoPE)

### Concept and Design

RoPE encodes positional information by rotating query and key vectors in the embedding space. Unlike absolute position embeddings (added to token embeddings) or learned position embeddings, RoPE applies rotation matrices to Q and K projections based on their sequence positions. This provides two key advantages:

1.  **Relative position encoding**: The attention score between two tokens depends only on their relative distance, not absolute positions.
2.  **Natural extrapolation**: Can handle sequences longer than training length without catastrophic degradation.

MiniMind adopts RoPE following modern LLM architectures like Qwen and LLaMA, replacing the absolute position embeddings used in earlier GPT models.

### Implementation Architecture

```mermaid
graph TB
    subgraph "RoPEConfiguration&Precomputation"
        CONFIG["MiniMindConfig<br/>rope_theta=1e6<br/>max_position_embeddings=32768<br/>inference_rope_scaling=bool"]
        
        PRECOMPUTE["precompute_freqs_cis()<br/>model/model_minimind.py:62-78"]
        
        FREQS["FrequencyComputation<br/>freqs = 1/(θ^(2i/d))"]
        
        YARN_CHECK{"rope_scaling<br/>is not None?"}
        
        YARN["YaRN_Scaling_Logic<br/>model/model_minimind.py:64-73"]
        
        COS_SIN["Generate_cos/sin_Tables<br/>freqs_cos = cos(pos·freqs)<br/>freqs_sin = sin(pos·freqs)"]
        
        REGISTER["RegisterBuffers<br/>model.freqs_cos<br/>model.freqs_sin"]
        
        CONFIG --> PRECOMPUTE
        PRECOMPUTE --> FREQS
        FREQS --> YARN_CHECK
        YARN_CHECK -->|Yes| YARN
        YARN_CHECK -->|No| COS_SIN
        YARN --> COS_SIN
        COS_SIN --> REGISTER
    end
    
    subgraph "RuntimeApplicationinAttention"
        ATTENTION["Attention.forward()<br/>model/model_minimind.py:111-125"]
        
        GET_EMB["Slice_position_embeddings<br/>cos[start_pos:end]<br/>sin[start_pos:end]"]
        
        QK_PROJ["Q/K_Projections<br/>q_proj(x), k_proj(x)"]
        
        APPLY["apply_rotary_pos_emb()<br/>model/model_minimind.py:80-84"]
        
        ROTATE["rotate_half()<br/>Split_&_rotate_dimensions"]
        
        ROTATED_QK["Rotated_Q,K<br/>q_embed = q·cos + rotate(q)·sin<br/>k_embed = k·cos + rotate(k)·sin"]
        
        ATTENTION --> GET_EMB
        GET_EMB --> QK_PROJ
        QK_PROJ --> APPLY
        APPLY --> ROTATE
        ROTATE --> ROTATED_QK
    end
    
    REGISTER -.provides.-> GET_EMB
```

Sources: [model/model_minimind.py:62-84](), [model/model_minimind.py:111-125]()

### Core Functions

#### Frequency Computation

The `precompute_freqs_cis` function generates rotation frequencies based on the RoPE formula [model/model_minimind.py:62-78]():

| Parameter | Purpose | Default / Source |
|-----------|---------|---------|
| `dim` | Head dimension (hidden_size / num_attention_heads) | `config.head_dim` [model/model_minimind.py:24]() |
| `end` | Maximum sequence length to precompute | 32,768 [model/model_minimind.py:27]() |
| `rope_base` (θ) | Base frequency for rotation | 1,000,000 [model/model_minimind.py:29]() |
| `rope_scaling` | YaRN configuration dict | `config.rope_scaling` [model/model_minimind.py:32-39]() |

The base frequency computation follows `freqs = 1.0 / (rope_base ** (torch.arange(0, dim, 2)[: (dim // 2)].float() / dim))` [model/model_minimind.py:63](). Higher `rope_theta` values (1e6 in MiniMind) result in slower frequency decay, which improves long-range dependencies compared to the standard 1e4 used in LLaMA-1.

#### Rotation Application

The `apply_rotary_pos_emb` function rotates Q and K vectors [model/model_minimind.py:80-84](). It utilizes a `rotate_half` helper [model/model_minimind.py:81]() that splits the input tensor across the last dimension and swaps the halves with a sign change: `[-x_half2, x_half1]`.

The final embedding is calculated as:
`q_embed = ((q * cos.unsqueeze(unsqueeze_dim)) + (rotate_half(q) * sin.unsqueeze(unsqueeze_dim)))` [model/model_minimind.py:82]().

Sources: [model/model_minimind.py:62-84]()

---

## YaRN Algorithm for Context Extension

### YaRN Scaling Mechanism

YaRN (Yet another RoPE extensioN method) enables training-free extrapolation to longer sequences by applying dimension-specific scaling to RoPE frequencies. Without YaRN, directly using RoPE on sequences longer than the training length (2,048) causes attention entropy collapse.

In `precompute_freqs_cis`, if `rope_scaling` is provided, the function applies the YaRN logic [model/model_minimind.py:64-73]():

1.  **Dimension Cutoffs**: It calculates `low` and `high` frequency indices based on `beta_fast` and `beta_slow` [model/model_minimind.py:71]().
2.  **Ramp Function**: A `ramp` is generated to smoothly transition scaling between the low and high frequency dimensions [model/model_minimind.py:72]().
3.  **Frequency Scaling**: Frequencies are scaled by `(1 - ramp + ramp / factor)` [model/model_minimind.py:73]().

Sources: [model/model_minimind.py:64-73]()

### YaRN Parameters

The YaRN configuration in `MiniMindConfig` contains [model/model_minimind.py:32-39]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `original_max_position_embeddings` | 2048 | Training sequence length. |
| `factor` | 16 | Extension multiplier (2048 × 16 = 32,768 tokens). |
| `beta_fast` | 32 | Wavelength threshold for fast-varying dimensions. |
| `beta_slow` | 1 | Wavelength threshold for slow-varying dimensions. |
| `attention_factor` | 1.0 | Additional scaling factor for attention scores. |
| `type` | "yarn" | Scaling method identifier. |

Sources: [model/model_minimind.py:32-39]()

---

## Inference-Time Context Extension

### Configuration Control

MiniMind provides a flag to enable RoPE scaling at inference time via `MiniMindConfig` [model/model_minimind.py:31-39]():

```python
self.inference_rope_scaling = kwargs.get("inference_rope_scaling", False)
self.rope_scaling = {
    "beta_fast": 32,
    "beta_slow": 1,
    "factor": 16,
    "original_max_position_embeddings": 2048,
    "attention_factor": 1.0,
    "type": "yarn"
} if self.inference_rope_scaling else None
```

When `inference_rope_scaling` is `True`, the `rope_scaling` dictionary is populated, triggering the YaRN logic in `precompute_freqs_cis`.

### Integration with Attention

```mermaid
graph TB
    subgraph "ModelEntityMapping"
        MODEL_INIT["MiniMindModel.__init__<br/>model/model_minimind.py"]
        ATTN_LAYER["Attention.forward<br/>model/model_minimind.py"]
        CONFIG["MiniMindConfig<br/>model/model_minimind.py"]
    end

    subgraph "DataFlow"
        CONFIG -->|"inference_rope_scaling=True"| MODEL_INIT
        MODEL_INIT -->|"calls"| PRECOMP["precompute_freqs_cis"]
        PRECOMP -->|"returns"| BUFFERS["freqs_cos, freqs_sin"]
        BUFFERS -->|"passed to"| ATTN_LAYER
        ATTN_LAYER -->|"calls"| APPLY_ROPE["apply_rotary_pos_emb"]
    end
```

Sources: [model/model_minimind.py:10-46](), [model/model_minimind.py:62-84](), [model/model_minimind.py:111-125]()

### KV Cache Compatibility

RoPE works seamlessly with KV caching for efficient autoregressive generation. In the `Attention.forward` method [model/model_minimind.py:111-125]():

1.  The `position_embeddings` (cos and sin) are passed into the forward call [model/model_minimind.py:111]().
2.  `apply_rotary_pos_emb` is applied to the current query `xq` and key `xk` [model/model_minimind.py:119]().
3.  If `past_key_value` is present, the newly rotated keys are concatenated with the cache [model/model_minimind.py:121-122]().

This allows generation of sequences up to 32,768 tokens with constant per-step overhead, provided the `position_embeddings` were precomputed for that length.

Sources: [model/model_minimind.py:111-125]()

---

## Performance and Quality

### Perplexity Analysis

Context extension via YaRN maintains lower perplexity at long sequences compared to standard linear scaling or no scaling.

![RoPE Perplexity Comparison](images/rope_ppl.png)
Sources: [images/rope_ppl.png]()

### Summary of Scaling Impact

| Metric | Standard RoPE | YaRN Scaling |
|--------|---------------|--------------|
| **Max Context** | 2,048 tokens | 32,768 tokens |
| **Computation** | Baseline | Baseline (Precomputed) |
| **Memory** | Baseline | Baseline (Precomputed) |
| **Quality > 2k** | Rapid degradation | Maintained |

The YaRN implementation in MiniMind introduces no additional runtime computation overhead during the forward pass, as all scaling logic is applied once during the `precompute_freqs_cis` phase at model initialization.

Sources: [model/model_minimind.py:27-39](), [model/model_minimind.py:62-78]()

---

# Page: Tokenizer System

# Tokenizer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/tokenizer.json](model/tokenizer.json)
- [model/tokenizer_config.json](model/tokenizer_config.json)
- [trainer/train_tokenizer.py](trainer/train_tokenizer.py)

</details>



The MiniMind tokenizer is a custom Byte Pair Encoding (BPE) tokenizer with a compact **6,400-token vocabulary**. This small vocabulary size is a deliberate design choice to keep model parameters lightweight—the embedding layer alone accounts for a significant portion of total parameters in small language models. The tokenizer is built using HuggingFace's `tokenizers` library and is fully compatible with the `transformers` framework.

**Key characteristics:**
- **Vocabulary size**: 6,400 tokens (including special tokens) [[model/tokenizer_config.json:1-41]()]
- **Algorithm**: Byte Pair Encoding (BPE) with ByteLevel pre-tokenization [[trainer/train_tokenizer.py:46-47]()]
- **Special tokens**: Support for conversation structure (`<|im_start|>`, `<|im_end|>`), reasoning (``), tool use (`<tool_call>`, `</tool_call>`), and multimodal inputs.

This page provides a high-level overview of the tokenizer system. For detailed information, refer to the child pages:
- [Tokenizer Configuration](#3.1) — `tokenizer_config.json` parameters, special tokens, and `tokenizer.json` vocabulary structure.
- [Chat Template](#3.2) — Jinja2 chat template for multi-turn conversations, tool roles, `open_thinking` toggle, `reasoning_content`.
- [Training Custom Tokenizers](#3.3) — `train_tokenizer.py` BPE training process and vocabulary size trade-offs.

---

## Tokenizer Configuration and Special Tokens

The tokenizer's behavior and its set of special tokens are defined in `model/tokenizer_config.json` and `model/tokenizer.json`. These files specify how the tokenizer handles various aspects of text processing, including the addition of BOS/EOS tokens, prefix spaces, and the mapping of special tokens to their unique IDs.

MiniMind's tokenizer includes a rich set of special tokens to support advanced functionalities like multi-turn conversations, reasoning, tool usage, and multimodal inputs. These tokens are crucial for guiding the model's behavior and interpreting complex input structures.

| Category | Token(s) | Description |
| :------- | :------- | :---------- |
| **Conversation** | `<|endoftext|>`, `<|im_start|>`, `<|im_end|>` | Marks the end of text, start of an instruction/message, and end of an instruction/message, respectively [[model/tokenizer_config.json:7-29]()] |
| **Reasoning** | `` | Encapsulates internal reasoning/CoT steps [[model/tokenizer_config.json:207-221]()] |
| **Tool Use** | `<tool_call>`, `</tool_call>`, `<tool_response>`, `</tool_response>` | Marks function calls and their execution results [[model/tokenizer_config.json:175-205]()] |
| **Multimodal** | `<|object_ref_start|>`, `<|object_ref_end|>`, `<|box_start|>`, `<|box_end|>`, `<|quad_start|>`, `<|quad_end|>`, `<|vision_start|>`, `<|vision_end|>`, `<|vision_pad|>`, `<|image_pad|>`, `<|video_pad|>`, `<|audio_start|>`, `<|audio_end|>`, `<|audio_pad|>`, `<tts_pad>`, `<tts_text_bos>`, `<tts_text_eod>`, `<tts_text_bos_single>` | Reserved for multimodal extensions, including object references, bounding boxes, vision, audio, and text-to-speech related tokens [[model/tokenizer_config.json:31-173]()] |
| **Buffers** | `<|buffer1|>` to `<|buffer10|>` | Reserved for future vocabulary expansion [[model/tokenizer_config.json:223-335]()] |

### Token ID Mapping

The following diagram maps specific special tokens to their integer IDs used in the model's embedding layer.

**Special Token ID Mapping**
```mermaid
graph LR
    subgraph "Special Token String"
        EOF["<|endoftext|>"]
        IMS["<|im_start|>"]
        IME["<|im_end|>"]
        THK[Chat Template](#3.2).

**Sources:** [[model/tokenizer_config.json:335]()]

---

## BPE Model and Training

The core of the tokenizer is a Byte Pair Encoding (BPE) model. It treats text as a sequence of bytes, allowing it to handle any UTF-8 string without "unknown" tokens, provided the base 256 bytes are in the vocabulary.

- **Vocabulary Construction**: The BPE algorithm starts with 256 byte-level tokens and iteratively merges the most frequent adjacent pairs until the target vocabulary size is reached.
- **Training**: The tokenizer is trained using `trainer/train_tokenizer.py` on high-quality text datasets. This process ensures that the 6,400 tokens efficiently represent common patterns in the target languages, optimizing for compression and model performance. The script supports parsing both `{"text": ...}` and `{"conversations": [...]}` JSONL formats for training data [[trainer/train_tokenizer.py:12-43]()]
- **Max Length**: The tokenizer is configured for a context window of up to 131,072 tokens [[trainer/train_tokenizer.py:109](), [model/tokenizer_config.json:335]()].

For a detailed guide on the BPE training process and considerations for vocabulary size, see [Training Custom Tokenizers](#3.3).

**Sources:** [[trainer/train_tokenizer.py:1-73](), [model/tokenizer_config.json:335]()]

---

## Integration in Training Pipelines

The tokenizer is a critical dependency for all training scripts within MiniMind. It is used to:
1.  **Encode Datasets**: Convert raw JSONL text into token IDs, which are then used by dataset classes like `PretrainDataset`, `SFTDataset`, and `DPODataset`.
2.  **Apply Loss Masks**: Identify specific tokens (e.g., those corresponding to assistant responses, marked by `<|im_start|>assistant`) for which the model should compute and backpropagate loss, ignoring user prompts or system instructions.
3.  **Decode Generations**: During advanced training paradigms such as RLAIF or Agentic RL, the tokenizer converts the model's generated token IDs back into human-readable text. This text can then be processed by reward models or external tool environments for further interaction and evaluation [[trainer/train_grpo.py:162]()].

**Sources:** [[model/dataset.py:12-16](), [trainer/train_grpo.py:162]()]

---

# Page: Tokenizer Configuration

# Tokenizer Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/tokenizer.json](model/tokenizer.json)
- [model/tokenizer_config.json](model/tokenizer_config.json)

</details>



This document provides a technical deep dive into the MiniMind tokenizer configuration, detailing the structure of `tokenizer_config.json` and `tokenizer.json`, the extensive set of special tokens (including support for reasoning and tool-calling), and the integration of these components into the training and inference pipelines.

## Overview

MiniMind utilizes a Byte Pair Encoding (BPE) tokenizer with a compact vocabulary of 6,400 tokens, optimized for efficient training of small-scale language models. The system is implemented using HuggingFace's `PreTrainedTokenizerFast` class.

The configuration is defined by two primary artifacts:
- **`model/tokenizer_config.json`**: Contains high-level metadata, special token definitions, and the Jinja2 chat template.
- **`model/tokenizer.json`**: Contains the full vocabulary mapping, BPE merge rules, and the technical pipeline (normalization, pre-tokenization, and decoding logic).

```mermaid
graph TD
    subgraph "Configuration Files"
        TC["tokenizer_config.json"]
        TJ["tokenizer.json"]
    end

    subgraph "Code Entities"
        PTF["PreTrainedTokenizerFast"]
        PD["PretrainDataset"]
        SD["SFTDataset"]
        DD["DPODataset"]
    end

    subgraph "Token Categories"
        ST["Special Control Tokens<br/>(im_start, im_end, endoftext)"]
        RT["Reasoning Tokens<br/>(think, /think)"]
        TT["Tool Tokens<br/>(tool_call, tool_response)"]
        MT["Multimodal Tokens<br/>(vision_start, audio_start)"]
        BT["Buffer Tokens<br/>(buffer1-128)"]
    end

    TC --> PTF
    TJ --> PTF
    PTF --> PD
    PTF --> SD
    PTF --> DD

    TC --> ST
    TC --> RT
    TC --> TT
    TC --> MT
    TC --> BT
```
**Tokenizer Configuration Data Flow**

Sources: [model/tokenizer_config.json:1-232](), [model/tokenizer.json:1-289]()

## Special Token Definitions

MiniMind's tokenizer includes a wide array of special tokens registered in the `added_tokens_decoder` [model/tokenizer_config.json:5-5](). These are categorized by their functional role in the model's ecosystem.

### Core Control Tokens
These tokens manage the fundamental structure of the ChatML-style conversation format.

| ID | Content | Special | Purpose |
|----|---------|---------|---------|
| 0 | `<|endoftext|>` | Yes | Default padding and unknown token [model/tokenizer_config.json:6-13]() |
| 1 | `<|im_start|>` | Yes | Marks the beginning of a message turn [model/tokenizer_config.json:14-21]() |
| 2 | `<|im_end|>` | Yes | Marks the end of a message turn [model/tokenizer_config.json:22-29]() |

### Reasoning and Tool-Calling Tokens
These tokens enable structured outputs for Chain-of-Thought (CoT) and Agentic workflows. Note that unlike core control tokens, these are marked as `special: false` [model/tokenizer_config.json:180-221]() to allow the model to learn their semantics naturally during Supervised Fine-Tuning (SFT).

| ID | Content | Purpose |
|----|---------|---------|
| 21 | `<tool_call>` | Start of a tool invocation block [model/tokenizer_config.json:175-181]() |
| 22 | `</tool_call>` | End of a tool invocation block [model/tokenizer_config.json:183-189]() |
| 23 | `<tool_response>` | Start of external tool output [model/tokenizer_config.json:191-197]() |
| 24 | `</tool_response>` | End of external tool output [model/tokenizer_config.json:199-205]() |
| 25 | `` | End of the internal reasoning/thought process [model/tokenizer_config.json:215-221]() |

### Multimodal and Buffer Tokens
The tokenizer reserves space for future multimodal extensions and generic buffers.
- **Multimodal**: Tokens like `<|vision_start|>` (ID 9) [model/tokenizer_config.json:79-85](), `<|audio_start|>` (ID 14) [model/tokenizer_config.json:119-125](), and various padding tokens (`<|vision_pad|>`, `<|image_pad|>`, `<|video_pad|>`, `<|audio_pad|>`) [model/tokenizer_config.json:107-113](), [model/tokenizer_config.json:115-121](), [model/tokenizer_config.json:123-129](), [model/tokenizer_config.json:135-141]() are predefined.
- **TTS**: Tokens for Text-to-Speech such as `<tts_pad>`, `<tts_text_bos>`, `<tts_text_eod>`, `<tts_text_bos_single>` are also included [model/tokenizer_config.json:143-173]().
- **Buffers**: A series of tokens from `<|buffer1|>` (ID 27) [model/tokenizer_config.json:223-229]() to `<|buffer5|>` (ID 31) [model/tokenizer_config.json:285-291]() provide extensible slots for specific task tuning.

Sources: [model/tokenizer_config.json:5-232](), [model/tokenizer.json:5-289]()

## Vocabulary Structure

The `tokenizer.json` file implements the BPE model with a 6,400 token limit. The vocabulary is built upon a byte-level foundation to ensure no out-of-vocabulary (OOV) errors for UTF-8 text.

### Tokenization Pipeline
The pipeline follows the GPT-2 style byte-level approach:
1. **Normalizer**: None (raw UTF-8).
2. **Pre-tokenizer**: `ByteLevel` with `add_prefix_space: false`.
3. **Model**: BPE with 6,400 tokens.
4. **Decoder**: `ByteLevel` with `add_prefix_space: true` to restore natural spacing.

### Vocabulary Layers
The vocabulary is structured into distinct segments within `tokenizer.json` [model/tokenizer.json:5-289]():

| Range | Description | Example |
|-------|-------------|---------|
| 0 - 334 | Added Special/Functional Tokens | `<|im_start|>`, `<think>`, `<|buffer128|>` |
| 335 - 590 | Base Bytes | Individual UTF-8 bytes (0-255) |
| 591 - 6399 | BPE Merges | Common subwords and characters |

Sources: [model/tokenizer.json:1-289]()

## Integration in Dataset Classes

The tokenizer's configuration directly influences how data is processed for training across different dataset implementations in `dataset/lm_dataset.py`.

### SFT Loss Masking Logic
In `SFTDataset`, the tokenizer is used to identify "assistant" turns. The model is trained to predict tokens only within these turns, masking out user prompts and system instructions.

```mermaid
graph LR
    subgraph "dataset/lm_dataset.py: SFTDataset.generate_labels"
        IN["Input IDs"]
        BOS["bos_id: <|im_start|>assistant"]
        EOS["eos_id: <|im_end|>"]
        MASK["Label Masking Logic"]
    end

    IN --> MASK
    BOS --> MASK
    EOS --> MASK
    MASK --> OUT["Labels (-100 for non-assistant)"]
```
**SFT Label Generation Logic**

The dataset class retrieves these IDs during initialization:
- `self.bos_id`: Token IDs for `<|im_start|>assistant`.
- `self.eos_id`: Token ID for `<|im_end|>`.

### Sequence Padding and Truncation
Across all datasets (`PretrainDataset`, `SFTDataset`, `DPODataset`), the tokenizer handles sequence alignment:
- **Padding**: Uses `pad_token_id` (0) to reach `max_length`.
- **Truncation**: Sequences exceeding the limit are truncated to ensure memory stability.

Sources: [dataset/lm_dataset.py:7-34](), [dataset/lm_dataset.py:37-96](), [dataset/lm_dataset.py:99-167]()

## Implementation Details

### Tokenizer Parameters
Key parameters in `tokenizer_config.json` control the behavior of the `apply_chat_template` and encoding:
- `add_bos_token: false`: Prevents redundant BOS tokens since ChatML handles turn starts [model/tokenizer_config.json:2-2]().
- `add_eos_token: false`: Prevents redundant EOS tokens as `<|im_end|>` is used [model/tokenizer_config.json:3-3]().
- `add_prefix_space: false`: Controls whether a prefix space is added during tokenization [model/tokenizer_config.json:4-4]().

### Byte-Level Encoding
The BPE model in `tokenizer.json` uses byte-level representations to ensure full coverage of the UTF-8 space. Added tokens are explicitly mapped to IDs 0 through 334 before the base byte tokens begin [model/tokenizer.json:5-289]().

Sources: [model/tokenizer_config.json:1-232](), [model/tokenizer.json:1-289]()

---

# Page: Chat Template

# Chat Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/tokenizer.json](model/tokenizer.json)
- [model/tokenizer_config.json](model/tokenizer_config.json)

</details>



## Purpose and Scope

This document describes the Jinja2-based Chat Template system used in the MiniMind project to format multi-turn conversational data. The template handles the transformation of structured message lists (system, user, assistant, tool roles) into tokenized sequences with appropriate delimiters. It supports advanced features including tool call handling, a reasoning content field via ``**: Wraps reasoning or "Chain of Thought" content [model/tokenizer_config.json:207-221]().
*   **`<tool_call>` / `</tool_call>`**: Wraps model-generated tool invocations [model/tokenizer_config.json:175-189]().
*   **`<tool_response>` / `</tool_response>`**: Wraps execution results from external tools [model/tokenizer_config.json:191-205]().
*   **`<|object_ref_start|>` / `<|object_ref_end|>`**: Used for object referencing [model/tokenizer_config.json:31-45]().
*   **`<|box_start|>` / `<|box_end|>`**: Used for bounding box annotations [model/tokenizer_config.json:46-60]().
*   **`<|quad_start|>` / `<|quad_end|>`**: Used for quadrilateral annotations [model/tokenizer_config.json:61-75]().
*   **`<|vision_start|>` / `<|vision_end|>` / `<|vision_pad|>`**: Related to vision input processing [model/tokenizer_config.json:76-111]().
*   **`<|image_pad|>` / `<|video_pad|>`**: Padding tokens for image and video data [model/tokenizer_config.json:102-131]().
*   **`<|audio_start|>` / `<|audio_end|>` / `<|audio_pad|>`**: Related to audio input processing [model/tokenizer_config.json:119-140]().
*   **`<tts_pad>` / `<tts_text_bos>` / `<tts_text_eod>` / `<tts_text_bos_single>`**: Tokens for Text-to-Speech (TTS) related functionalities [model/tokenizer_config.json:143-173]().
*   **`<|buffer1|>` to `<|buffer5|>`**: Generic buffer tokens [model/tokenizer_config.json:223-232]() (and beyond).

Sources: [model/tokenizer_config.json:5-232](), [model/tokenizer.json:5-289]()

---

## Template Logic and Data Flow

The template processes a list of messages and optionally a list of tools. It manages the insertion of system prompts and the formatting of tool definitions.

### Logical Flow of apply_chat_template

```mermaid
graph TD
    Start["tokenizer.apply_chat_template()"] --> ToolCheck{"'tools' provided?"}
    
    ToolCheck -- "Yes" --> SysTool["Inject Tool Instructions &<br/>XML-wrapped JSON Tools"]
    ToolCheck -- "No" --> SysStd["Use standard System Message<br/>or Default"]

    SysTool --> MsgLoop["Loop through Messages"]
    SysStd --> MsgLoop

    MsgLoop --> RoleMatch{"Message Role?"}
    
    RoleMatch -- "user" --> UserFmt["<|im_start|>user\n{content}<|im_end|>"]
    RoleMatch -- "assistant" --> ThinkCheck{"reasoning_content<br/>exists?"}
    
    ThinkCheck -- "Yes" --> ThinkFmt[""]
    ThinkCheck -- "No" --> ThinkFmt[""]
    
    ThinkFmt --> TCallCheck{"tool_calls<br/>exist?"}
    TCallCheck -- "Yes" --> TCallFmt["<tool_call>\n{json_calls}\n</tool_call>"]
    TCallCheck -- "No" --> AssistContent["{content}"]
    
    AssistContent --> AssistEnd["<|im_start|>assistant\n...<|im_end|>"]
    TCallFmt --> AssistEnd

    RoleMatch -- "tool" --> ToolFmt["<tool_response>\n{content}\n</tool_response>"]

    UserFmt --> MsgLoop
    AssistEnd --> MsgLoop
    ToolFmt --> MsgLoop

    MsgLoop -- "End" --> GenPrompt{"add_generation_prompt?"}
    GenPrompt -- "Yes" --> OpenThink{"open_thinking == True?"}
    OpenThink -- "Yes" --> ThinkTag["<|im_start|>assistant\n<think>\n"]
    OpenThink -- "No" --> AssistTag["<|im_start|>assistant\n"]
    
    GenPrompt -- "No" --> Finish["Return Formatted String"]
    ThinkTag --> Finish
    AssistTag --> Finish
```

Sources: [model/tokenizer_config.json:207-221](), [model/tokenizer_config.json:175-189](), [model/tokenizer_config.json:191-205]()

---

## Integration with Dataset Classes

Dataset classes utilize the chat template to prepare inputs for various training stages.

### Code Entity Space Mapping

| Dataset Class | Method | File Reference | Purpose |
| :--- | :--- | :--- | :--- |
| `SFTDataset` | `_create_chat_prompt` | [dataset/lm_dataset.py:69-77]() | Formats full conversations for SFT. |
| `DPODataset` | `__getitem__` | [dataset/lm_dataset.py:144-150]() | Formats chosen/rejected pairs for DPO. |
| `RLAIFDataset` | `_create_chat_prompt` | [dataset/lm_dataset.py:218-230]() | Formats prompts for RL generation. |
| `AgentRLDataset` | `_create_chat_prompt` | [dataset/lm_dataset.py:260]() | Formats trajectories for Agentic RL. |

### Reasoning and Thinking Handling
In `SFTDataset`, the `post_processing_chat` utility is used to clean up empty `<think>` tags before the template is applied, ensuring high-quality training data [dataset/lm_dataset.py:41-47]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserMsg["'How does a tool work?'"]
        SystemMsg["'You are a helpful assistant'"]
    end

    subgraph "Code Entity Space"
        DS["SFTDataset / AgentRLDataset"]
        TPL["tokenizer.apply_chat_template"]
        POST["post_processing_chat"]
    end

    UserMsg --> DS
    SystemMsg --> DS
    DS --> POST
    POST --> TPL
    TPL --> Result["Formatted Token Stream"]
```

Sources: [dataset/lm_dataset.py:41-260]()

---

## Multi-Turn and Tool Call Formatting

### Tool Call Syntax
When the model invokes a tool, the template formats the `tool_calls` field of an assistant message into a JSON array within `<tool_call>` tags [model/tokenizer_config.json:175-189]().

**Example Assistant Tool Call:**
```text
<|im_start|>assistant
I will check the weather for you.
<tool_call>
{"name": "get_weather", "arguments": {"location": "Beijing"}}
</tool_call><|im_end|>
```

### Tool Response Syntax
Responses from the environment are wrapped in `<tool_response>` tags. If multiple tool responses occur consecutively, the template groups them within a single message block [model/tokenizer_config.json:191-205]().

**Example Tool Response:**
```text
<|im_start|>user
<tool_response>
{"temperature": "25C", "condition": "Sunny"}
</tool_response><|im_end|>
```

Sources: [model/tokenizer_config.json:175-205]()

---

## Adaptive Reasoning (Open Thinking)

The template supports an `open_thinking` toggle, which is used during inference and reinforcement learning (e.g., GRPO) to force the model to start with a reasoning process.

*   **`open_thinking=True`**: Appends `<|im_start|>assistant\n<think>\n` to the end of the prompt [model/tokenizer_config.json:207-221](). This forces the model to generate reasoning before the final answer.
*   **`open_thinking=False`**: Appends the standard `<|im_start|>assistant\n` [model/tokenizer_config.json:14-21]().

This mechanism is central to training models with structured thinking capabilities as described in the `minimind-3` updates, where thinking ability is controlled by `chat_template + <think>` and the `open_thinking` switch [README.md:123-123]().

Sources: [model/tokenizer_config.json:14-21](), [model/tokenizer_config.json:207-221](), [README.md:123-123]()

---

## Loss Mask Generation

The structured nature of the chat template allows `SFTDataset` to precisely mask loss. It identifies the assistant's turn by searching for the token sequence corresponding to `<|im_start|>assistant` and `<|im_end|>` [dataset/lm_dataset.py:79-95]().

*   **`bos_id`**: Tokenized IDs for `<|im_start|>assistant` [dataset/lm_dataset.py:55-55]().
*   **`eos_id`**: Tokenized ID for `<|im_end|>` [dataset/lm_dataset.py:56-56]().

Loss is only calculated for tokens following the `bos_id` until the `eos_id` is encountered, ensuring the model only learns from assistant responses [dataset/lm_dataset.py:89-91]().

Sources: [dataset/lm_dataset.py:55-95]()

---

# Page: Training Custom Tokenizers

# Training Custom Tokenizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer/train_tokenizer.py](trainer/train_tokenizer.py)

</details>



## Purpose and Scope

This document provides a technical guide for training custom Byte-Pair Encoding (BPE) tokenizers for the MiniMind architecture using the `train_tokenizer.py` script. While MiniMind provides a default 6,400-token vocabulary, custom tokenizers are essential for domain-specific applications (e.g., medical, legal, or code-heavy datasets) where standard subword splits may be suboptimal. This page covers the implementation of the training pipeline, the integration of special tokens (including reasoning and tool-calling tags), and the generation of configuration files compatible with the HuggingFace `transformers` ecosystem.

---

## Overview

The MiniMind tokenizer system is built upon the `tokenizers` library, utilizing a `ByteLevel` BPE model. It is designed to be compact, with a default `VOCAB_SIZE` of 6400 [trainer/train_tokenizer.py:9](), balancing sequence compression against the memory overhead of the embedding layer. A critical design choice is the inclusion of "buffer tokens" to allow for future vocabulary expansion without shifting existing indices [trainer/train_tokenizer.py:61-63]().

**Sources:** [trainer/train_tokenizer.py:1-10]()

---

## Tokenizer Training Architecture

The following diagram illustrates the data flow from raw JSONL conversations to the final serialized tokenizer artifacts.

```mermaid
graph TD
    subgraph "Data Preparation"
        A["DATA_PATH<br/>(e.g., sft_t2t_mini.jsonl)"] --> B["get_texts() Generator"]
        B --> C["Yield content strings"]
    end

    subgraph "BPE Training Logic (train_tokenizer.py)"
        D["models.BPE()"] --> E["pre_tokenizers.ByteLevel"]
        E --> F["trainers.BpeTrainer"]
        C --> G["tokenizer.train_from_iterator()"]
        F --> G
    end

    subgraph "Special Token Injection"
        H["special_tokens_list<br/>(im_start, im_end, etc.)"] --> I["all_special_tokens"]
        J["additional_tokens_list<br/>(tool_call, think)"] --> I
        K["buffer_tokens<br/>(buffer1...bufferN)"] --> I
        I --> G
    end

    subgraph "Artifact Generation"
        G --> L["tokenizer.json"]
        G --> M["tokenizer_config.json"]
    end

    style G stroke-width:2px
```

**Diagram: Tokenizer Training Pipeline**

**Sources:** [trainer/train_tokenizer.py:12-72]()

---

## Implementation Details

### Data Extraction
The training process consumes data via the `get_texts` generator [trainer/train_tokenizer.py:12-44](). It is designed to handle two primary JSONL formats:
1.  `{"text": ...}` for pretraining data.
2.  `{"conversations": [{"role":..., "content":...}, ...]}` for SFT data [trainer/train_tokenizer.py:31-34]().
The function yields content strings, optionally limiting the number of lines processed via `MAX_LINES` [trainer/train_tokenizer.py:11, 14]().

### Vocabulary Composition
The vocabulary is composed of three distinct segments, defined within the `train_tokenizer` function [trainer/train_tokenizer.py:45-72]():
1.  **Standard BPE Tokens**: Learned from the corpus up to the `VOCAB_SIZE` limit [trainer/train_tokenizer.py:65]().
2.  **Structural Special Tokens**: Defined in `special_tokens_list`, essential for model operation, such as `<|endoftext|>`, `<|im_start|>`, `<|im_end|>` [trainer/train_tokenizer.py:49-54]().
3.  **Functional Tags**: Defined in `additional_tokens_list`, specific to MiniMind's features, including `<tool_call>`, `</tool_call>`, `` for agentic workflows and reasoning [trainer/train_tokenizer.py:56-59]().

### Buffer Mechanism
To ensure the total number of special tokens reaches a fixed `SPECIAL_TOKENS_NUM` (default 36) [trainer/train_tokenizer.py:10, 45](), the script calculates the remaining slots and fills them with placeholder tokens like `<|buffer1|>` [trainer/train_tokenizer.py:61-63](). This prevents index shifts if new functional tokens are added later, maintaining consistent token IDs for existing special tokens.

**Sources:** [trainer/train_tokenizer.py:12-72]()

---

## Configuration and Serialization

The `train_tokenizer` function handles the complex task of mapping the trained BPE model into a format compatible with the `transformers` library.

### Code Entity Mapping: Serialization Logic

The following diagram maps the internal Python dictionary structures to the keys found in the resulting `tokenizer_config.json`.

```mermaid
graph LR
    subgraph "Python Logic (train_tokenizer.py)"
        ATR["added_tokens_decoder<br/>dict (lines 87-97)"]
        CFG["config<br/>dict (lines 99-120)"]
    end

    subgraph "JSON Output (tokenizer_config.json)"
        ATR_OUT["'added_tokens_decoder'"]
        BOS_OUT["'bos_token': '<|im_start|>'"]
        EOS_OUT["'eos_token': '<|im_end|>'"]
        PAD_OUT["'pad_token': '<|endoftext|>'"]
        MODEL_MAX_LEN_OUT["'model_max_length': 131072"]
        CLEAN_UP_OUT["'clean_up_tokenization_spaces': false"]
    end

    ATR --> ATR_OUT
    CFG --> BOS_OUT
    CFG --> EOS_OUT
    CFG --> PAD_OUT
    CFG --> MODEL_MAX_LEN_OUT
    CFG --> CLEAN_UP_OUT

    style ATR fill:none
    style CFG fill:none
```

**Diagram: Configuration Serialization Mapping**

**Sources:** [trainer/train_tokenizer.py:87-120]()

### Key Configuration Parameters
The `config` dictionary [trainer/train_tokenizer.py:99-120]() defines the runtime behavior of the tokenizer:
*   **`model_max_length`**: Set to 131,072 to support long-context extrapolation [trainer/train_tokenizer.py:109]().
*   **`clean_up_tokenization_spaces`**: Set to `False` to preserve formatting in code or reasoning blocks [trainer/train_tokenizer.py:106]().
*   **`added_tokens_decoder`**: A detailed mapping of token IDs to their properties (e.g., whether they are "special" or require "lstrip") [trainer/train_tokenizer.py:87-97](). This dictionary is constructed dynamically to include all special and buffer tokens.

**Sources:** [trainer/train_tokenizer.py:87-120]()

---

## The BPE Training Process

The core training logic utilizes the `BpeTrainer` class from the `tokenizers` library [trainer/train_tokenizer.py:64]().

| Parameter | Value | Description |
| :--- | :--- | :--- |
| `vocab_size` | `VOCAB_SIZE` (default 6400) [trainer/train_tokenizer.py:9, 65]() | Total size of the vocabulary including special tokens. |
| `initial_alphabet` | `pre_tokenizers.ByteLevel.alphabet()` [trainer/train_tokenizer.py:67]() | Ensures all 256 bytes are representable, preventing unknown (UNK) tokens for individual bytes. |
| `special_tokens` | `all_special_tokens` [trainer/train_tokenizer.py:68]() | List of tokens that should never be split during BPE merges and are assigned fixed IDs. |

The `tokenizer.train_from_iterator(texts, trainer=trainer)` call [trainer/train_tokenizer.py:71]() initiates the BPE training, learning merges based on the provided text corpus.

### Post-Training Adjustments
After the `train_from_iterator` call, the script performs manual adjustments to the `tokenizer.json` file. It iterates through the `added_tokens` list within the loaded `tokenizer.json` data and sets the `special` flag to `False` for any token not explicitly in the core `special_tokens_list` [trainer/train_tokenizer.py:81-83](). This fine-grained control ensures that functional tags like `<tool_call>` or `<think>` are treated as regular tokens by some downstream processes, while core structural tokens remain `special`.

**Sources:** [trainer/train_tokenizer.py:45-85]()

---

## Vocabulary Size Trade-offs

When training a custom tokenizer for MiniMind, the choice of `VOCAB_SIZE` (default 6400) [trainer/train_tokenizer.py:9]() involves several technical trade-offs:

1.  **Embedding Memory**: The embedding layer size is `vocab_size * hidden_size`. For MiniMind-Small (768 dim), 6400 tokens result in approximately 4.9 million parameters. Increasing this to 32,000 (common for larger LLMs like Llama) would quadruple the embedding size to approximately 24.5 million parameters, significantly increasing model size and memory footprint.
2.  **Sequence Length and Compression**: A larger vocabulary typically results in fewer tokens per sentence (higher compression ratio), which can lead to shorter effective sequence lengths and potentially faster inference. However, for very small models like MiniMind, the parameter "budget" is often better spent on Transformer layers (e.g., increasing `hidden_size` or `num_layers`) than on a massive embedding table.
3.  **Training Stability and Data Sparsity**: Smaller vocabularies ensure that each token appears more frequently in the pretraining corpus, leading to better-estimated embeddings and more stable training, especially with limited data. Conversely, a very large vocabulary might introduce rare tokens whose embeddings are poorly learned due to insufficient occurrences.
4.  **Computational Cost**: Larger vocabularies increase the computational cost of the embedding lookup and the final softmax layer during training and inference.

**Sources:** [trainer/train_tokenizer.py:9]()

---

# Page: Datasets

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [dataset/__init__.py](dataset/__init__.py)
- [dataset/dataset.md](dataset/dataset.md)
- [dataset/lm_dataset.py](dataset/lm_dataset.py)

</details>





This document describes MiniMind's comprehensive dataset ecosystem, covering all training stages from pretraining through supervised fine-tuning to alignment. It details the dataset classes, JSONL format specifications, loss masking mechanisms, and the data preparation pipeline. For information about training algorithms that consume these datasets, see [Training Pipeline](#5). For tokenizer configuration that processes these datasets, see [Tokenizer System](#3).

---

## Dataset Ecosystem Overview

MiniMind provides a suite of datasets optimized for different training stages and resource constraints. All datasets follow a standardized JSONL format to ensure compatibility across the training pipeline.

```mermaid
graph TB
    subgraph "Raw Data Sources"
        SRC1["JiangShu LLM Dataset<br/>10M Chinese + 2M English"]
        SRC2["Magpie-SFT<br/>1M Qwen2/2.5 distillation"]
        SRC3["Magpie-DPO<br/>200k Llama3.1 annotations"]
        SRC4["DeepSeek-R1 Distillation<br/>Multiple sources"]
    end
    
    subgraph "Processed Datasets"
        PT["pretrain_hq.jsonl<br/>Plain Text"]
        SFT_MINI["sft_mini_512.jsonl<br/>Conversations"]
        SFT_512["sft_512.jsonl<br/>Conversations"]
        SFT_1024["sft_1024.jsonl<br/>Conversations"]
        DPO["dpo.jsonl<br/>Preference Pairs"]
        RLAIF["rlaif-mini.jsonl<br/>Prompts-only"]
        REASON["r1_mix_1024.jsonl<br/>Reasoning Content"]
        AGENT["agent_trajectories.jsonl<br/>Tool Use"]
    end
    
    subgraph "Dataset Classes"
        CLS_PT["PretrainDataset"]
        CLS_SFT["SFTDataset"]
        CLS_DPO["DPODataset"]
        CLS_RLAIF["RLAIFDataset"]
        CLS_AGENT["AgentRLDataset"]
    end
    
    SRC1 --> PT
    SRC1 --> SFT_512
    SRC2 --> SFT_1024
    SRC2 --> SFT_MINI
    SRC3 --> DPO
    SRC4 --> REASON
    
    PT --> CLS_PT
    SFT_MINI --> CLS_SFT
    SFT_512 --> CLS_SFT
    SFT_1024 --> CLS_SFT
    REASON --> CLS_SFT
    DPO --> CLS_DPO
    RLAIF --> CLS_RLAIF
    AGENT --> CLS_AGENT
```

**Sources:** [dataset/lm_dataset.py:37-234](), [dataset/dataset.md:1-5]()

---

## Dataset Classes

All dataset classes are implemented in `dataset/lm_dataset.py` and inherit from PyTorch's `Dataset` class. They use HuggingFace's `datasets.load_dataset()` for efficient loading. For details on method implementations, see [Dataset Classes](#4.1).

### Class Hierarchy and Responsibilities

```mermaid
graph LR
    subgraph "PyTorch Base"
        BASE["torch.utils.data.Dataset"]
    end
    
    subgraph "MiniMind Dataset Classes"
        PT["PretrainDataset<br/>━━━━━━━━━━<br/>__getitem__ → (input_ids, labels)"]
        SFT["SFTDataset<br/>━━━━━━━━━━<br/>__getitem__ → (input_ids, labels)"]
        DPO["DPODataset<br/>━━━━━━━━━━<br/>__getitem__ → dict[chosen, rejected]"]
        RLAIF["RLAIFDataset<br/>━━━━━━━━━━<br/>__getitem__ → dict[prompt, answer]"]
        AGENT["AgentRLDataset<br/>━━━━━━━━━━<br/>__getitem__ → dict[prompt, gt]"]
    end
    
    BASE --> PT
    BASE --> SFT
    BASE --> DPO
    BASE --> RLAIF
    BASE --> AGENT
```

**Sources:** [dataset/lm_dataset.py:37-234]()

### PretrainDataset
Handles plain text pretraining data. It tokenizes raw text from the `text` field, adds `bos_token` and `eos_token`, and generates labels identical to `input_ids` but with padding tokens masked to `-100` for `CrossEntropyLoss` compatibility [dataset/lm_dataset.py:37-55]().

### SFTDataset
Processes multi-turn conversation data. It utilizes `create_chat_prompt` to apply the tokenizer's chat template [dataset/lm_dataset.py:71-86](), injects system prompts via `pre_processing_chat` [dataset/lm_dataset.py:9-29](), and masks loss on user turns so the model only learns from assistant responses [dataset/lm_dataset.py:88-104]().

### DPODataset
Handles preference pairs for Direct Preference Optimization. It returns both `chosen` and `rejected` trajectories, each processed through `apply_chat_template` and assigned its own `input_ids` and `loss_mask` [dataset/lm_dataset.py:122-168]().

### RLAIFDataset & AgentRLDataset
Used for reinforcement learning stages. `RLAIFDataset` provides formatted prompts for online generation during RLAIF/GRPO [dataset/lm_dataset.py:171-203](), while `AgentRLDataset` handles agent trajectories including tool-use data and ground truth (`gt`) fields for reward calculation [dataset/lm_dataset.py:206-234]().

---

## Data Formats

MiniMind uses a standardized JSONL format across all stages. For specific schema definitions and example entries, see [Data Formats](#4.2).

| Dataset Type | Key Fields | Structure |
|--------------|------------|-----------|
| **Pretrain** | `text` | Plain string |
| **SFT** | `conversations` | List of `{role, content, reasoning_content, tools, tool_calls}` |
| **DPO** | `chosen`, `rejected` | Two lists of conversation turns |
| **RLAIF** | `conversations` | Prompts-only (assistant content ignored) |
| **AgentRL** | `conversations`, `gt` | Trajectory turns + ground truth for rewards |

**Sources:** [dataset/lm_dataset.py:42-230]()

---

## Loss Masking Strategy

Loss masking ensures the model trains only on meaningful tokens (assistant responses) and ignores prompts or padding. For a detailed explanation of the sliding window logic, see [Loss Masking Strategy](#4.3).

- **Padding Masking:** Tokens equal to `pad_token_id` are set to `-100` in labels to be ignored by the loss function [dataset/lm_dataset.py:54-54]().
- **SFT Masking:** The `generate_labels` function scans for the `bos_id` (e.g., `assistant\n`) and `eos_id` (e.g., `<|im_end|>\n`) to isolate and mark the assistant's turn for gradient calculation [dataset/lm_dataset.py:88-104]().
- **DPO Masking:** `generate_loss_mask` creates a binary mask (0 or 1) to identify response tokens within the `chosen` and `rejected` sequences [dataset/lm_dataset.py:156-159]().

**Sources:** [dataset/lm_dataset.py:54-159]()

---

## Data Preparation Pipeline

The pipeline transforms raw data into curated training sets. For details on cleaning and system prompt injection, see [Data Preparation Pipeline](#4.4).

### Chat Processing Utilities
- **`pre_processing_chat`**: Randomly injects system prompts from a predefined list (e.g., "You are minimind...") based on `add_system_ratio`. It bypasses processing if `tools` are present to preserve tool-use structure [dataset/lm_dataset.py:9-29]().
- **`post_processing_chat`**: Randomly removes empty `\n\n` tags with an 80% default probability to clean up reasoning data and prevent the model from learning empty thinking patterns [dataset/lm_dataset.py:31-35]().

### Pipeline Flow
```mermaid
graph LR
    RAW["Raw JSONL Data"] --> PRE["pre_processing_chat<br/>(System Prompts)"]
    PRE --> TEMP["apply_chat_template<br/>(Jinja2 Template)"]
    TEMP --> POST["post_processing_chat<br/>(Think Tag Cleanup)"]
    POST --> TOK["Tokenizer<br/>(Truncation/Padding)"]
    TOK --> MASK["generate_labels/loss_mask"]
```

**Sources:** [dataset/lm_dataset.py:9-35](), [dataset/lm_dataset.py:108-113]()

---

## Dataset Selection Guide

Choosing the right dataset depends on your training stage and hardware constraints. For recommendations on `max_seq_len` and size-quality trade-offs, see [Dataset Selection Guide](#4.5).

- **Pretraining:** Use `pretrain_hq.jsonl` with `PretrainDataset` for base knowledge acquisition [dataset/lm_dataset.py:37-42]().
- **SFT:** Select between `sft_mini_512.jsonl` (fast) or `sft_1024.jsonl` (high quality) depending on context length requirements [dataset/lm_dataset.py:58-64]().
- **Reasoning:** Use `r1_mix_1024.jsonl` containing `reasoning_content` to train the model to use `<think>` tags [dataset/lm_dataset.py:63-64]().
- **Agentic:** Use tool-use data with `AgentRLDataset` for function calling capabilities [dataset/lm_dataset.py:206-215]().

**Sources:** [dataset/lm_dataset.py:37-234](), [dataset/dataset.md:1-5]()

---

# Page: Dataset Classes

# Dataset Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/__init__.py](dataset/__init__.py)
- [dataset/lm_dataset.py](dataset/lm_dataset.py)

</details>



## Purpose and Scope

This document describes the specialized PyTorch `Dataset` implementations in the MiniMind codebase that handle data loading and preprocessing for different training stages: pretraining, supervised fine-tuning (SFT), preference alignment (DPO), and reinforcement learning (RLAIF/AgentRL). Each class transforms raw JSONL data into tokenized sequences with appropriate loss masking or prompt formatting.

**Sources:** [dataset/lm_dataset.py:1-260]()

---

## Overview

The MiniMind training pipeline uses five primary dataset classes, each corresponding to a specific training methodology. These classes leverage the `datasets` library for efficient JSON loading and the custom tokenizer for sequence preparation.

| Dataset Class | Training Stage | Input Format | Output Components |
|--------------|----------------|--------------|-------------------|
| `PretrainDataset` | Unsupervised Pretraining | Raw text | `input_ids`, `labels` (all tokens) |
| `SFTDataset` | Supervised Fine-Tuning | Multi-turn conversations | `input_ids`, `labels` (assistant only) |
| `DPODataset` | Direct Preference Optimization | Chosen/rejected pairs | `x_chosen`, `y_chosen`, `x_rejected`, `y_rejected` |
| `RLAIFDataset` | RL-based Alignment (PPO/GRPO) | Prompt-answer pairs | `prompt`, `answer` (strings) |
| `AgentRLDataset` | Agentic RL Training | Tool-use trajectories | `prompt`, `gt` (strings) |

**Sources:** [dataset/lm_dataset.py:40-260]()

---

## Architecture Diagram

The following diagram bridges the **Natural Language Space** (raw data) to the **Code Entity Space** (Dataset classes and internal methods).

```mermaid
graph TB
    subgraph "Natural Language Space (Data Sources)"
        PretrainJSON["pretrain.jsonl<br/>{text: 'Once upon...'}"]
        SFTJSON["sft.jsonl<br/>{conversations: [...]}"]
        DPOJSON["dpo.jsonl<br/>{chosen: [...], rejected: [...]}"]
        RLJSON["rl.jsonl<br/>{conversations: [...]}"]
    end
    
    subgraph "Code Entity Space (dataset/lm_dataset.py)"
        direction TB
        Preproc["pre_processing_chat()<br/>Injects SYSTEM_PROMPTS"]
        Postproc["post_processing_chat()<br/>Cleans empty think tags"]
        
        subgraph "Dataset Classes"
            PretrainDS["PretrainDataset<br/>__getitem__"]
            SFTDS["SFTDataset<br/>generate_labels()"]
            DPODS["DPODataset<br/>generate_loss_mask()"]
            RLDS["RLAIFDataset<br/>create_chat_prompt()"]
            AgentDS["AgentRLDataset<br/>create_chat_prompt()"]
        end
    end
    
    subgraph "Downstream Code Entities"
        TrainPre["train_pretrain.py"]
        TrainSFT["train_full_sft.py"]
        TrainDPO["train_dpo.py"]
        TrainRL["train_ppo.py / train_grpo.py"]
    end

    PretrainJSON --> PretrainDS
    SFTJSON --> Preproc --> SFTDS --> Postproc
    DPOJSON --> DPODS
    RLJSON --> RLDS
    
    PretrainDS --> TrainPre
    SFTDS --> TrainSFT
    DPODS --> TrainDPO
    RLDS --> TrainRL
```

**Sources:** [dataset/lm_dataset.py:9-260]()

---

## Utility Functions

### Chat Pre-processing
`pre_processing_chat` is used to inject variety into training data by randomly adding one of ten `SYSTEM_PROMPTS` (e.g., "You are minimind...") to the conversation history if a system role isn't already present [dataset/lm_dataset.py:9-29](). It skips processing for tool-use data to maintain integrity [dataset/lm_dataset.py:11-11]().

### Chat Post-processing
`post_processing_chat` manages the reasoning behavior of models. It has an `empty_think_ratio` (default 0.2) to determine whether to remove empty `\n\n` tags from the formatted prompt [dataset/lm_dataset.py:31-35]().

**Sources:** [dataset/lm_dataset.py:9-35]()

---

## Dataset Implementations

### PretrainDataset
Used for the initial learning phase. It tokenizes raw text and sets the `labels` equal to `input_ids`, masking out padding tokens with `-100` so they don't contribute to loss [dataset/lm_dataset.py:40-58](). The `__getitem__` method retrieves a text sample, tokenizes it, adds `bos_token_id` and `eos_token_id`, and pads it to `max_length` [dataset/lm_dataset.py:50-55]().

**Sources:** [dataset/lm_dataset.py:40-58]()

### SFTDataset
Implements Supervised Fine-Tuning with **Loss Masking**.
- **`create_chat_prompt`**: Formats the conversation list into a single string using the tokenizer's chat template, handling tool definitions and calls [dataset/lm_dataset.py:74-89](). It iterates through messages, extracts `tools` and `tool_calls` if present, and then applies the chat template [dataset/lm_dataset.py:75-89]().
- **`generate_labels`**: A critical method that ensures the model only learns from the assistant's responses. It scans for `bos_id` (the start of an assistant turn, specifically `tokenizer.bos_token` followed by "assistant\n") and `eos_id` (the end of an assistant turn, `tokenizer.eos_token` followed by "\n"), marking only those spans for loss calculation while setting everything else (user prompts, system messages) to `-100` [dataset/lm_dataset.py:91-107](). The `__getitem__` method applies `pre_processing_chat`, `create_chat_prompt`, `post_processing_chat`, tokenizes the result, and then generates labels [dataset/lm_dataset.py:110-116]().

**Sources:** [dataset/lm_dataset.py:61-122]()

### DPODataset
Handles preference pairs for Direct Preference Optimization. For every index, it processes both a `chosen` and a `rejected` conversation [dataset/lm_dataset.py:139-142](). The `__getitem__` method retrieves `chosen` and `rejected` conversations, applies the chat template, and then uses `post_processing_chat` [dataset/lm_dataset.py:139-151](). It tokenizes both sequences and generates loss masks using `generate_loss_mask` [dataset/lm_dataset.py:152-168](). The `generate_loss_mask` function is similar to `SFTDataset.generate_labels` but returns a binary mask (0 or 1) instead of input IDs or -100 [dataset/lm_dataset.py:170-193]().

**Sources:** [dataset/lm_dataset.py:125-195]()

### RLAIFDataset & AgentRLDataset
These datasets are designed for Reinforcement Learning (PPO/GRPO). Unlike the others, they do not return tensors but return raw strings for the `prompt` and the target (`answer` or `gt`) [dataset/lm_dataset.py:217-242](), [dataset/lm_dataset.py:245-260](). This allows the `RolloutEngine` to generate new completions during training.
- **`RLAIFDataset`**: Processes conversations to extract a `prompt` (the full conversation up to the last user turn) and an `answer` (the assistant's response to that last turn) [dataset/lm_dataset.py:217-242](). It uses `create_chat_prompt` to format the conversation [dataset/lm_dataset.py:228-233]().
- **`AgentRLDataset`**: Specifically targets tool-use trajectories. It extracts the `prompt` and the `gt` (ground truth) from the sample, which typically includes tool calls and observations [dataset/lm_dataset.py:245-260]().

**Sources:** [dataset/lm_dataset.py:198-260]()

---

## Data Flow: From JSONL to Training Batch

This diagram illustrates the internal logic of `SFTDataset.__getitem__`.

```mermaid
sequenceDiagram
    participant J as JSONL File
    participant DS as SFTDataset
    participant P as pre_processing_chat
    participant T as Tokenizer
    participant GL as generate_labels()

    J->>DS: Raw conversation sample
    DS->>P: Pass conversations list
    P-->>DS: Return (possibly) modified list with System Prompt
    DS->>T: apply_chat_template(messages)
    T-->>DS: Formatted string (ChatML)
    DS->>T: tokenizer(prompt_string)
    T-->>DS: input_ids (padded/truncated)
    DS->>GL: input_ids
    Note over GL: Identify "bos_token assistant\n"<br/>and "eos_token\n" for assistant turns
    GL-->>DS: labels (-100 for non-assistant)
    DS-->>DS: Return torch.tensor(input_ids), torch.tensor(labels)
```

**Sources:** [dataset/lm_dataset.py:61-122]()

---

# Page: Data Formats

# Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [dataset/__init__.py](dataset/__init__.py)
- [dataset/dataset.md](dataset/dataset.md)
- [dataset/lm_dataset.py](dataset/lm_dataset.py)

</details>



## Purpose and Scope

This document specifies the standardized JSONL data format structures used throughout the MiniMind training pipeline. Each training stage (pretraining, supervised fine-tuning, preference alignment, reasoning, and agentic RL) requires a distinct data format optimized for its learning objective. Understanding these formats is essential for preparing custom datasets or extending the training pipeline.

The MiniMind-3 update introduces support for complex conversational structures, including explicit reasoning fields (`reasoning_content`) and tool-calling capabilities directly within the SFT and AgentRL datasets.

---

## JSONL Format Standard

All MiniMind datasets follow the **JSON Lines (JSONL)** format. This design enables streaming processing and human readability while maintaining a unified structure across all training stages.

**Standard conventions:**
- **Encoding**: UTF-8
- **Line separation**: One JSON object per line, separated by newline (`\n`).
- **File extension**: `.jsonl`

Sources: [dataset/lm_dataset.py:42-42](), [dataset/lm_dataset.py:64-64](), [dataset/lm_dataset.py:130-130]()

---

## Data Flow: From JSONL to Code Entities

The following diagram illustrates how raw JSONL entries are transformed into PyTorch tensors through the dataset classes.

**Data Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (JSONL)"
        PT_RAW["Pretrain: {'text': '...' }"]
        SFT_RAW["SFT: {'conversations': [...] }"]
        DPO_RAW["DPO: {'chosen': [...], 'rejected': [...] }"]
        RLAIF_RAW["RLAIF: {'prompt': [...] }"]
        AGENTRL_RAW["AgentRL: {'prompt': [...], 'gt': '...' }"]
    end

    subgraph "Code Entity Space (dataset/lm_dataset.py)"
        PT_DS["PretrainDataset"]
        SFT_DS["SFTDataset"]
        DPO_DS["DPODataset"]
        RLAIF_DS["RLAIFDataset"]
        AGENTRL_DS["AgentRLDataset"]
        
        PROC_CHAT["pre_processing_chat()"]
        POST_CHAT["post_processing_chat()"]
        GEN_LABELS["generate_labels()"]
    end

    subgraph "Tensor Space (torch.Tensor)"
        INPUT_IDS["input_ids (LongTensor)"]
        LABELS["labels (LongTensor with -100)"]
        CHOSEN_INPUT_IDS["chosen_input_ids"]
        REJECTED_INPUT_IDS["rejected_input_ids"]
        CHOSEN_LABELS["chosen_labels"]
        REJECTED_LABELS["rejected_labels"]
    end

    PT_RAW --> PT_DS
    SFT_RAW --> SFT_DS
    DPO_RAW --> DPO_DS
    RLAIF_RAW --> RLAIF_DS
    AGENTRL_RAW --> AGENTRL_DS

    SFT_DS --> PROC_CHAT
    PROC_CHAT --> POST_CHAT
    POST_CHAT --> GEN_LABELS
    
    DPO_DS --> POST_CHAT
    DPO_DS --> GEN_LABELS

    PT_DS --> INPUT_IDS
    PT_DS --> LABELS
    SFT_DS --> INPUT_IDS
    SFT_DS --> LABELS
    DPO_DS --> CHOSEN_INPUT_IDS
    DPO_DS --> REJECTED_INPUT_IDS
    DPO_DS --> CHOSEN_LABELS
    DPO_DS --> REJECTED_LABELS
    RLAIF_DS --> INPUT_IDS
    AGENTRL_DS --> INPUT_IDS
    AGENTRL_DS --> LABELS
```
Sources: [dataset/lm_dataset.py:9-35](), [dataset/lm_dataset.py:37-55](), [dataset/lm_dataset.py:61-122](), [dataset/lm_dataset.py:125-165](), [dataset/lm_dataset.py:168-185](), [dataset/lm_dataset.py:188-212]()

---

## Format Specifications by Training Stage

### 1. Pretraining Format (Plain Text)

**Purpose**: Unsupervised next-token prediction on pure text corpora.

**Structure**:
```json
{"text": "如何才能摆脱拖延症？ 治愈拖延症并不容易,但以下建议可能有所帮助..."}
```

**Implementation Detail**:
The `PretrainDataset` class tokenizes the text, prepends `bos_token_id`, and appends `eos_token_id`. It handles padding by setting label indices to `-100` for the loss function to ignore.

```python
# From dataset/lm_dataset.py:51-54
tokens = self.tokenizer(str(sample['text']), add_special_tokens=False, max_length=self.max_length - 2, truncation=True).input_ids
tokens = [self.tokenizer.bos_token_id] + tokens + [self.tokenizer.eos_token_id]
input_ids = tokens + [self.tokenizer.pad_token_id] * (self.max_length - len(tokens))
labels = input_ids.clone()
labels[input_ids == self.tokenizer.pad_token_id] = -100
```

Sources: [dataset/lm_dataset.py:40-58]()

---

### 2. Supervised Fine-Tuning (SFT) Format

**Purpose**: Multi-turn dialogue, tool-use, and reasoning behavior.

**Structure**:
```json
{
  "conversations": [
    {"role": "user", "content": "你好"},
    {
      "role": "assistant", 
      "content": "你好！有什么可以帮你的？",
      "reasoning_content": "用户在打招呼，我应该礼貌回应。"
    },
    {"role": "user", "content": "帮我查一下北京天气", "tools": "[{\"name\": \"get_weather\", ...}]"},
    {
      "role": "assistant", 
      "content": null, 
      "tool_calls": "[{\"name\": \"get_weather\", \"arguments\": {\"city\": \"Beijing\"}}]"
    }
  ]
}
```

**Field Specifications**:
| Field | Type | Description |
|-------|------|-------------|
| `role` | string | `"system"`, `"user"`, `"assistant"`, or `"tool"` |
| `content` | string | The message text. Can be `null` if `tool_calls` is present. |
| `reasoning_content` | string | Internal chain-of-thought, wrapped in `<think>` tags by the tokenizer. |
| `tools` | string/list | JSON string or list of tool definitions (usually in `system` role). |
| `tool_calls` | string/list | JSON string or list of tool calls generated by the model. |

**Loss Masking Strategy**:
The `SFTDataset.generate_labels` function uses a sliding window to identify `assistant` turns by looking for the `bos_id` sequence (`<|im_start|>assistant\n`) and terminates at the `eos_id` sequence (`<|im_end|>\n`). Only these segments are assigned actual token IDs in the `labels` tensor; all others are `-100`. This is implemented in [dataset/lm_dataset.py:91-107]().

Sources: [dataset/lm_dataset.py:61-66](), [dataset/lm_dataset.py:74-89](), [dataset/lm_dataset.py:91-107]()

---

### 3. Preference Pairs (DPO) Format

**Purpose**: Direct Preference Optimization to align model outputs with human preferences.

**Structure**:
```json
{
  "chosen": [
    {"role": "user", "content": "1+1=?"},
    {"role": "assistant", "content": "1+1=2"}
  ],
  "rejected": [
    {"role": "user", "content": "1+1=?"},
    {"role": "assistant", "content": "1+1=3"}
  ]
}
```

**Implementation Detail**:
The `DPODataset` processes both `chosen` and `rejected` sequences. It applies `post_processing_chat` to both prompts [dataset/lm_dataset.py:149-151]() and then tokenizes them. The `generate_labels` method (inherited or similar logic) is used to create labels for both chosen and rejected sequences, ensuring the DPO loss is only calculated on the assistant's response part.

Sources: [dataset/lm_dataset.py:125-165]()

---

### 4. Prompts-Only (RLAIF/GRPO) Format

**Purpose**: Reinforcement Learning from AI Feedback or Group Relative Policy Optimization.

**Structure**:
```json
{"prompt": [{"role": "user", "content": "请写一首关于秋天的诗"}]}
```

**Implementation Detail**:
In `RLAIFDataset`, the `__getitem__` method extracts the `prompt` and applies the chat template with `add_generation_prompt=True` to prepare the model for generating a completion during the rollout phase [dataset/lm_dataset.py:179-180]().

Sources: [dataset/lm_dataset.py:168-185]()

---

### 5. Agent Trajectories (AgentRL) Format

**Purpose**: Training agentic behavior with Ground Truth (GT) trajectories.

**Structure**:
```json
{
  "prompt": [{"role": "user", "content": "北京天气如何？"}],
  "gt": "{\"role\": \"assistant\", \"content\": null, \"tool_calls\": [{\"name\": \"get_weather\", \"arguments\": {\"city\": \"Beijing\"}}]}"
}
```

**Implementation Detail**:
`AgentRLDataset` combines a prompt with a ground truth response. The `gt` field is parsed from a JSON string if necessary [dataset/lm_dataset.py:200-201]() and appended to the conversation history before tokenization. The `generate_labels` method is then used to create labels for the ground truth response [dataset/lm_dataset.py:208]().

Sources: [dataset/lm_dataset.py:188-212]()

---

## Dataset Schema Mapping

The following diagram maps the JSON keys to the internal variables used in the `SFTDataset` class.

**SFT Schema Mapping**
```mermaid
classDiagram
    class JSONL_Entry {
        +List~Conversation~ conversations
    }
    class Conversation {
        +String role
        +String content
        +String reasoning_content
        +String tools
        +String tool_calls
    }
    class SFTDataset {
        +tokenizer
        +max_length
        +create_chat_prompt(conversations)
        +generate_labels(input_ids)
    }
    
    JSONL_Entry "1" *-- "many" Conversation : contains
    SFTDataset ..> JSONL_Entry : parses
```
Sources: [dataset/lm_dataset.py:63-64](), [dataset/lm_dataset.py:74-86]()

---

# Page: Loss Masking Strategy

# Loss Masking Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/__init__.py](dataset/__init__.py)
- [dataset/lm_dataset.py](dataset/lm_dataset.py)

</details>



## Purpose and Scope

This document explains the loss masking strategy used during model training in MiniMind. Loss masking is a technical implementation that selectively includes or excludes specific tokens when calculating the training loss. This enables the model to learn specifically from relevant parts of the input (like assistant responses) while ignoring others (like padding tokens or user prompts).

This strategy is critical for Supervised Fine-Tuning (SFT) and Direct Preference Optimization (DPO), where the goal is to train the model to generate appropriate responses rather than memorizing the input instructions.

---

## Overview

Loss masking controls which tokens contribute to the training loss during forward passes. In MiniMind, this is primarily handled within the `Dataset` classes by setting an "ignore index" (typically `-100` in PyTorch) for labels that should not contribute to the gradient.

| Training Stage | Masking Strategy | Key Function/Class |
|---------------|------------------|-------------------|
| **Pretraining** | Mask padding tokens only | `PretrainDataset.__getitem__` |
| **SFT** | Mask prompts + padding, train on assistant responses | `SFTDataset.generate_labels` |
| **DPO** | Binary mask for chosen/rejected responses | `DPODataset.generate_loss_mask` |

**Sources:** [dataset/lm_dataset.py:37-55](), [dataset/lm_dataset.py:61-123](), [dataset/lm_dataset.py:125-195]()

---

## System Architecture

### Data Flow to Code Entity Mapping

The following diagram bridges the natural language training stages to the specific code entities and logic responsible for masking.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PT["Pre-training Text"]
        SFT["Instruction/Response Pairs"]
        DPO["Preference Pairs (Chosen/Rejected)"]
    end

    subgraph "CodeEntitySpace(dataset/lm_dataset.py)"
        PDS["PretrainDataset"]
        SDS["SFTDataset"]
        DDS["DPODataset"]
        
        GL["generate_labels() sliding window"]
        GM["generate_loss_mask() binary mask"]
    end

    PT --> PDS
    SFT --> SDS
    DPO --> DDS

    PDS -- "Masks [input_ids == pad_id] = -100" --> PDS_Out["Labels Tensor"]
    SDS -- "Calls" --> GL
    DDS -- "Calls" --> GM

    GL -- "Identifies bos_id to eos_id" --> SDS_Out["Labels Tensor (-100 for prompts)"]
    GM -- "Identifies bos_id to eos_id" --> DDS_Out["Binary Loss Mask (0/1)"]
```

**Diagram: Mapping Training Stages to Masking Logic**

**Sources:** [dataset/lm_dataset.py:53-54](), [dataset/lm_dataset.py:91-107](), [dataset/lm_dataset.py:179-195]()

---

## Pretraining Loss Masking

In pretraining, the model performs next-token prediction on the entire text. The only tokens excluded are the padding tokens used to align sequences to `max_length`.

### Implementation
In `PretrainDataset.__getitem__`, labels are initially a clone of `input_ids` [dataset/lm_dataset.py:56](). Any position containing the `pad_token_id` is overwritten with `-100` [dataset/lm_dataset.py:57]().

**Sources:** [dataset/lm_dataset.py:50-58]()

---

## SFT Loss Masking (Sliding Window)

The `SFTDataset` implements a "sliding window" logic to ensure the model only learns to predict tokens within the assistant's turn.

### The `generate_labels` Logic
This method scans the `input_ids` for the specific sequence that identifies the start of an assistant response (`bos_id`) and the end of the response (`eos_id`).

1.  **Initialization**: The entire `labels` array is initialized to `-100` (ignore index) [dataset/lm_dataset.py:92]().
2.  **BOS Detection**: It looks for the assistant header sequence [dataset/lm_dataset.py:95](). In the MiniMind chat template, this corresponds to the sequence following the assistant role marker [dataset/lm_dataset.py:68]().
3.  **EOS Search**: Once the start is found, it scans forward for the `eos_id` sequence [dataset/lm_dataset.py:99]().
4.  **Label Filling**: Only the tokens between `start` and `end` (including the EOS) are copied from `input_ids` into `labels` [dataset/lm_dataset.py:102-103]().

```mermaid
graph LR
    subgraph "InputSequence"
        U["[User Prompt]"]
        B["bos_id (Assistant Start)"]
        R["[Assistant Response]"]
        E["eos_id (Assistant End)"]
        P["[Padding]"]
    end

    subgraph "LabelGeneration(generate_labels)"
        U_L["-100"]
        B_L["-100"]
        R_L["Tokens from Input"]
        E_L["Tokens from Input"]
        P_L["-100"]
    end

    U --> U_L
    B --> B_L
    R --> R_L
    E --> E_L
    P --> P_L
```

**Diagram: SFT Sliding Window Label Generation**

**Sources:** [dataset/lm_dataset.py:91-107]()

---

## DPO Loss Masking (Binary Mask)

In Direct Preference Optimization, the loss calculation requires a binary mask rather than a label sequence filled with `-100`. This mask identifies which log-probabilities should be summed to calculate the sequence-level probability for the policy and reference models.

### The `generate_loss_mask` Logic
`DPODataset.generate_loss_mask` follows a similar scanning logic to SFT but produces a binary `0/1` mask instead of token labels.

1.  **Mask Initialization**: A mask of zeros is created [dataset/lm_dataset.py:180]().
2.  **Window Identification**: It identifies the assistant response segments using `self.bos_id` and `self.eos_id` [dataset/lm_dataset.py:183-192]().
3.  **Binary Flagging**: It sets the mask to `1` for tokens belonging to the assistant response [dataset/lm_dataset.py:190]().

### Data Structure for DPO
For every sample, two masks are generated: `chosen_loss_mask` and `rejected_loss_mask`, corresponding to the preferred and non-preferred completions [dataset/lm_dataset.py:156-159]().

**Sources:** [dataset/lm_dataset.py:155-159](), [dataset/lm_dataset.py:179-195]()

---

## Handling Padding and Special Tokens

### Ignore Index (-100)
PyTorch's `CrossEntropyLoss` uses `-100` as the default value for `ignore_index`. Tokens with this label value do not contribute to the loss and do not affect gradient computation. This is used in `PretrainDataset` [dataset/lm_dataset.py:57]() and `SFTDataset` [dataset/lm_dataset.py:92]().

### Special Token Markers
The masking logic relies on specific token sequences defined during dataset initialization to detect boundaries:

| Variable | Token Sequence Logic | Code Reference |
|----------|----------------------|----------------|
| `self.bos_id` | `tokenizer(f'{tokenizer.bos_token}assistant\n')` | [dataset/lm_dataset.py:68]() |
| `self.eos_id` | `tokenizer(f'{tokenizer.eos_token}\n')` | [dataset/lm_dataset.py:69]() |

These markers are critical for multi-turn conversations, allowing the `generate_labels` logic to correctly unmask multiple assistant turns within a single sequence while keeping all user turns and system prompts masked.

**Sources:** [dataset/lm_dataset.py:68-69](), [dataset/lm_dataset.py:94-104]()

---

# Page: Data Preparation Pipeline

# Data Preparation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/__init__.py](dataset/__init__.py)
- [dataset/lm_dataset.py](dataset/lm_dataset.py)

</details>



This document details the data cleaning, filtering, and formatting pipeline that transforms raw data into the curated JSONL datasets used for training MiniMind models. It covers the logic for system prompt injection, empty reasoning tag cleanup, and the handling of tool-use data.

## Overview

MiniMind emphasizes a **quality-over-quantity** approach to data. The pipeline is designed to produce compact, high-quality datasets that allow a 64M-parameter model to achieve functional conversational and reasoning capabilities within minimal training time (e.g., 2 hours on a single 3090 GPU).

The pipeline performs three primary transformations:
1.  **Format Standardization**: Converting diverse sources into a unified JSONL format.
2.  **Heuristic Cleaning**: Filtering by length, language ratio, and noise patterns.
3.  **Dynamic Injection**: Applying `pre_processing_chat` for system prompts and `post_processing_chat` for reasoning tag refinement during dataset loading [dataset/lm_dataset.py:9-35]().

## Data Flow Architecture

The following diagram illustrates the transition from raw data sources to the structured entities defined in the `dataset/lm_dataset.py` classes.

**Data Preparation to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Raw Sources)"
        RS1["JiangShu SFT Data<br/>(10M entries)"]
        RS2["Magpie-SFT/DPO<br/>(Qwen/Llama Distilled)"]
        RS3["DeepSeek-R1 CoT<br/>(Reasoning Data)"]
        RS4["Agent/Tool-Use Data<br/>(Trajectories)"]
    end

    subgraph "Pipeline Processing"
        direction TB
        P1["JSONL Formatting"]
        P2["Length Filtering<br/>(512/1024/2048)"]
        P3["Language Ratio Check<br/>(Chinese > 70%)"]
    end

    subgraph "Code Entity Space (dataset/lm_dataset.py)"
        DS1["PretrainDataset"]
        DS2["SFTDataset"]
        DS3["DPODataset"]
        
        subgraph "Logic Hooks"
            F1["pre_processing_chat()"]
            F2["post_processing_chat()"]
        end
    end

    RS1 --> P1
    RS2 --> P1
    RS3 --> P1
    RS4 --> P1

    P1 --> P2
    P2 --> P3

    P3 --> DS1
    P3 --> DS2
    P3 --> DS3

    DS2 -- "calls" --> F1
    DS2 -- "calls" --> F2
    DS3 -- "calls" --> F2
```
Sources: [dataset/lm_dataset.py:37-160]()

## Core Processing Logic

### 1. System Prompt Injection (`pre_processing_chat`)
To improve model robustness and adherence to a persona, the pipeline injects system prompts into conversation histories that lack them.

*   **Logic**: If the first message is not a `system` role, there is a probability (default `add_system_ratio=0.2`) that a random prompt from a predefined list `SYSTEM_PROMPTS` is prepended [dataset/lm_dataset.py:9-29]().
*   **Exclusion**: Tool-use data is explicitly excluded from this injection to preserve the integrity of complex function-calling trajectories [dataset/lm_dataset.py:10-11]().
*   **System Prompts**: Includes identities like "minimind, a lightweight intelligent assistant" and generic helpful AI personas [dataset/lm_dataset.py:13-24]().

### 2. Reasoning Tag Cleanup (`post_processing_chat`)
For models trained with reasoning capabilities (using `\n\n`), the pipeline removes it with an 80% probability (controlled by `empty_think_ratio=0.2`) [dataset/lm_dataset.py:31-35]().
*   **Purpose**: This prevents the model from learning to output empty thinking tags, encouraging it to either think substantively or skip the tag entirely.

### 3. Tool-Use Data Handling
MiniMind-3 integrates tool-calling capabilities directly into the main SFT pipeline.

*   **Format**: Tool data includes `tools` and `tool_calls` fields within the conversation JSON [dataset/lm_dataset.py:63-64]().
*   **Parsing**: The `SFTDataset.create_chat_prompt` method detects `system` messages containing tool definitions and `assistant` messages containing tool calls, ensuring they are correctly passed to the `tokenizer.apply_chat_template` [dataset/lm_dataset.py:71-86]().

## Dataset Specifications

| Dataset Type | File Example | Key Processing | Code Class |
| :--- | :--- | :--- | :--- |
| **Pretrain** | `pretrain_hq.jsonl` | Plain text, BOS/EOS wrapping [dataset/lm_dataset.py:49-50]() | `PretrainDataset` |
| **SFT** | `sft_t2t.jsonl` | Multi-turn chat template, loss masking [dataset/lm_dataset.py:88-104]() | `SFTDataset` |
| **DPO** | `dpo.jsonl` | Chosen/Rejected pair formatting [dataset/lm_dataset.py:135-153]() | `DPODataset` |

## Data Preparation Pipeline Flow

The following diagram traces the lifecycle of a single data sample from a raw JSONL file to the tensors fed into the model.

**Sample Processing Flow**
```mermaid
sequenceDiagram
    participant J as JSONL File
    participant D as SFTDataset (__getitem__)
    participant P as pre_processing_chat
    participant T as Tokenizer (apply_chat_template)
    participant O as post_processing_chat
    participant L as generate_labels

    J->>D: Load raw conversation list
    D->>P: Pass conversations (add_system_ratio=0.2)
    P-->>D: Return conversations (with optional System Prompt)
    D->>T: Apply Jinja2 Chat Template
    T-->>D: Return formatted string (Natural Language)
    D->>O: Pass string (empty_think_ratio=0.2)
    O-->>D: Return cleaned string
    D->>T: Tokenize string to input_ids
    D->>L: Identify assistant turns for loss masking
    L-->>D: Return labels (ignore index -100 for non-assistant)
    D->>Model: Return (input_ids, labels) Tensors
```
Sources: [dataset/lm_dataset.py:58-120]()

## Implementation Details

### Loss Masking Strategy
In `SFTDataset`, the `generate_labels` function ensures the model only learns to predict the assistant's response. It scans for the `bos_id` (typically `<|im_start|>assistant\n`) and `eos_id` (typically `<|im_end|>\n`) to unmask labels only within those ranges [dataset/lm_dataset.py:88-104](). All other tokens, including user prompts and system instructions, are set to `-100` to be ignored by the PyTorch `CrossEntropyLoss` [dataset/lm_dataset.py:54]().

### Length Filtering and Padding
*   **Pretraining**: Sequences are truncated or padded to `max_length` (default 512) [dataset/lm_dataset.py:38-51]().
*   **SFT/DPO**: Sequences are truncated to `max_length` (up to 4096 for DPO) to fit GPU memory constraints while preserving conversation context [dataset/lm_dataset.py:59-111](), [dataset/lm_dataset.py:123-149]().

Sources: [dataset/lm_dataset.py:1-160]()

---

# Page: Dataset Selection Guide

# Dataset Selection Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dataset/__init__.py](dataset/__init__.py)
- [dataset/lm_dataset.py](dataset/lm_dataset.py)

</details>



## Purpose and Scope

This document provides technical guidance for selecting appropriate datasets when training MiniMind models. It covers dataset characteristics, resource requirements, quality-size tradeoffs, and configuration strategies for `max_seq_len`, `thinking_ratio`, and `add_system_ratio`. For details on dataset implementation, see [Dataset Classes]().

## Dataset Selection Overview

MiniMind provides a curated ecosystem of datasets optimized for different training stages. Selection is a balance between training time, GPU cost, and final model capability. The v3 update transitions the primary data sources to `t2t` (Text-to-Text) formats, which include reasoning and tool-calling capabilities by default [README.md:122-125]().

**Dataset Selection Decision Flow**

```mermaid
graph TD
    START["Select Training Goal"] --> STAGE{Training Stage?}

    STAGE -->|Pretraining| PT["pretrain_t2t.jsonl<br/>(Standard)"]
    STAGE -->|SFT| SFT_CHOICE{Resource Budget?}
    STAGE -->|Alignment| ALIGN_CHOICE{Algorithm?}
    STAGE -->|Specialization| SPEC_CHOICE{Domain?}

    SFT_CHOICE -->|Fast<br/>2h, ~3 RMB| SFT_MINI["sft_t2t_mini.jsonl<br/>(64M Dense 1-epoch)"]
    SFT_CHOICE -->|Full Reproduction| SFT_FULL["sft_t2t.jsonl<br/>(Full capability)"]

    ALIGN_CHOICE -->|DPO| DPO_DATA["dpo.jsonl<br/>(Preference pairs)"]
    ALIGN_CHOICE -->|RLAIF/GRPO| RLAIF_DATA["rlaif.jsonl<br/>(Prompts for rollout)"]

    SPEC_CHOICE -->|Agentic RL| AGENT_DATA["agent_rl.jsonl<br/>agent_rl_math.jsonl"]
    SPEC_CHOICE -->|Identity| LORA_ID["lora_identity.jsonl"]

    PT --> CONFIG_PT["max_seq_len ≈ 512"]
    SFT_MINI --> CONFIG_MINI["max_seq_len ≈ 512"]
    SFT_FULL --> CONFIG_LONG["max_seq_len ≈ 1024-2048"]
    DPO_DATA --> CONFIG_DPO["max_seq_len ≈ 2048"]
    RLAIF_DATA --> CONFIG_RLAIF["max_seq_len ≈ 512"]
```
Sources: [README.md:120-130]()

---

## Dataset Inventory

All datasets are stored in the `./dataset/` directory in JSONL format.

| Dataset File | Training Stage | Role | Recommended max_seq_len |
|-------------|----------------|------|------------------------|
| `pretrain_t2t.jsonl` | Pretraining | Base knowledge acquisition | 512 |
| `pretrain_t2t_mini.jsonl` | Pretraining | Rapid testing/Small models | 512 |
| `sft_t2t.jsonl` | SFT | Full chat + Tool Call + Reasoning | 1024+ |
| `sft_t2t_mini.jsonl` | SFT | Fast reproduction (2h path) | 512 |
| `rlaif.jsonl` | RLAIF (GRPO/PPO) | Alignment prompts | 512 |
| `agent_rl.jsonl` | Agentic RL | Tool-use trajectories | 1024 |
| `agent_rl_math.jsonl` | Agentic RL | Mathematical reasoning tools | 1024 |
| `dpo.jsonl` | DPO | Preference alignment | 2048 |

Sources: [README.md:120-130]()

---

## Configuration Parameters

### add_system_ratio (System Prompt Injection)
The training scripts (e.g., `train_full_sft.py`) utilize an `add_system_ratio` parameter to probabilistically inject system prompts during training.
- **Default:** `0.2` (20% of samples receive a random system prompt) [dataset/lm_dataset.py:9-10]().
- **Mechanism:** When building the dataset, the `pre_processing_chat` function selects a prompt from a predefined list of `SYSTEM_PROMPTS` to improve model robustness to different instructions [dataset/lm_dataset.py:9-29]().
- **Implementation:** This logic is applied within the `SFTDataset`'s `__getitem__` method before tokenization [dataset/lm_dataset.py:111]().

Sources: [dataset/lm_dataset.py:9-29](), [dataset/lm_dataset.py:111]()

### thinking_ratio and open_thinking
In MiniMind-3, reasoning capability is handled via the `chat_template` using `<think>` tags [README.md:123-124]().
- **`open_thinking`:** A toggle in the `serve_openai_api.py` and `web_demo.py` that allows the model to output reasoning content [README.md:127-128]().
- **`thinking_ratio`:** This parameter is used in `post_processing_chat` to control the probability of removing empty `<think>` tags from the prompt content. For example, `empty_think_ratio=0.2` means there's an 80% chance to remove empty think tags [dataset/lm_dataset.py:31-36](). This can influence whether the model is encouraged to generate explicit thinking steps.

Sources: [README.md:123-124](), [README.md:127-128](), [dataset/lm_dataset.py:31-36]()

---

## Selection by Training Stage

### Pretraining Stage
**Dataset:** `pretrain_t2t.jsonl`
- **Implementation:** `PretrainDataset` handles tokenization and padding. It loads data using `load_dataset` from the `json` format [dataset/lm_dataset.py:40-45](). In the v3 architecture, pretraining data is formatted to align with the `Qwen3` ecosystem, ensuring compatibility with downstream fine-tuning.

Sources: [dataset/lm_dataset.py:40-45]()

### Supervised Fine-Tuning (SFT)
MiniMind-3 integrates tool-calling and reasoning directly into the SFT主线 (mainline) data [README.md:124-125]().

```mermaid
graph LR
    subgraph "SFT Data Pipeline"
        RAW["JSONL (t2t)"] --> PRE_PROCESS["pre_processing_chat<br/>(Add System Prompt)"]
        PRE_PROCESS --> TEMPLATE["create_chat_prompt<br/>(apply_chat_template)"]
        TEMPLATE --> POST_PROCESS["post_processing_chat<br/>(Remove Empty Think)"]
        POST_PROCESS --> TOKENIZE["tokenizer<br/>(input_ids)"]
        TOKENIZE --> LABELS["generate_labels<br/>(Loss Masking)"]
    end
```
Sources: [dataset/lm_dataset.py:111-116]()

1. **Fast Path (`sft_t2t_mini.jsonl`):** Designed to complete 1 epoch on a single NVIDIA 3090 in ~2 hours [README.md:42](). The `SFTDataset` class is used for this, applying chat templates and generating labels for loss masking [dataset/lm_dataset.py:61-122]().
2. **Full Path (`sft_t2t.jsonl`):** Provides the complete instruction-following capability, including complex multi-turn interactions.

Sources: [README.md:42](), [README.md:124-125](), [dataset/lm_dataset.py:61-122]()

---

## max_seq_len Configuration Strategy

The `max_seq_len` parameter controls the sequence length and directly impacts VRAM usage.

### Tokenizer Compression
The MiniMind-3 tokenizer uses a 6,400 vocabulary size with `BPE + ByteLevel` [README.md:128-129]().
- **Efficiency:** Higher compression for common Chinese/English patterns compared to standard character-level models.
- **Special Tokens:** Includes reserved buffer tokens and explicit tags for `<think>`, `<tool_call>`, and `<tool_response>` [README.md:88-89]().

### Recommended Configuration

| Goal | Recommended max_seq_len | VRAM Requirement (Approx) |
|------|------------------------|---------------------------|
| Fast SFT (64M) | 512 | < 8GB |
| Standard Chat | 1024 | 12GB - 16GB |
| Complex Tool/Agent | 2048 | 24GB (3090/4090) |
| Context Extension | 32768 | Requires YaRN scaling [README.md:94-95]() |

Sources: [README.md:88-89](), [README.md:94-95](), [README.md:128-129]()

---

## Resource-Based Selection Paths

| Goal | Path | Cost (Approx) | Quality |
|------|------|---------------|---------|
| **Ultra-Fast** | `sft_t2t_mini` | 3 RMB | ⭐⭐ |
| **Standard** | `pretrain_t2t` + `sft_t2t` | 20 RMB | ⭐⭐⭐⭐ |
| **Agentic** | `sft_t2t` + `agent_rl` | 50+ RMB | ⭐⭐⭐⭐⭐ |

Sources: [README.md:34-42](), [README.md:122-125]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer/train_pretrain.py](trainer/train_pretrain.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



This page provides an overview of MiniMind's complete training lifecycle, from initial pretraining through fine-tuning to alignment. The training pipeline is organized into modular stages, each implemented as a standalone Python script in the `trainer/` directory. All core training algorithms are implemented using native PyTorch without relying on third-party abstractions.

**Scope**: This page covers the high-level training workflow, common infrastructure, and how training stages connect. For detailed information about specific training stages, see:
- [Training Infrastructure](#5.1) for shared utilities in `trainer_utils.py`.
- [Pretraining](#5.2) for next-token prediction on raw corpora.
- [Supervised Fine-Tuning (SFT)](#5.3) for instruction following and conversation training.
- [LoRA Fine-Tuning](#5.4) for parameter-efficient adaptation.
- [Knowledge Distillation](#5.5) for white-box model compression.
- [Reasoning Model Training](#5.6) for structured `<think>`/`<answer>` outputs.
- [Preference Alignment and Reinforcement Learning](#6) for DPO, PPO, and GRPO reinforcement learning.

---

## Training Lifecycle Overview

The MiniMind training pipeline follows a sequential multi-stage approach where each stage builds upon the output of previous stages. The lifecycle is designed to be modular, allowing users to execute only the stages needed for their specific use case.

### Training Flow and Entity Mapping
The following diagram illustrates how the Python training scripts interact with model weights and the transition from pretraining to advanced alignment.

```mermaid
graph TD
    subgraph "Stage 1: Foundation"
        PT["train_pretrain.py<br/>Objective: Next-Token Prediction"]
    end
    
    subgraph "Stage 2: Instruction Following"
        SFT["train_full_sft.py<br/>Objective: Masked CE Loss"]
    end
    
    subgraph "Stage 3: Specialization"
        LORA["train_lora.py<br/>LoRA(A, B) Adaptation"]
        DISTILL["train_distillation.py<br/>KL-Divergence Loss"]
        REASON["SFT Pipeline<br/>reasoning_content field"]
    end
    
    subgraph "Stage 4: Alignment & RL"
        DPO["train_dpo.py<br/>Logits-to-LogProbs"]
        GRPO["train_grpo.py<br/>Group Relative RL"]
        AGENT["train_agent.py<br/>Agentic RL / Tool-Use"]
    end
    
    PT -- "pretrain_*.pth" --> SFT
    SFT -- "full_sft_*.pth" --> LORA
    SFT -- "full_sft_*.pth" --> DISTILL
    SFT -- "full_sft_*.pth" --> REASON
    SFT -- "full_sft_*.pth" --> DPO
    SFT -- "full_sft_*.pth" --> GRPO
    SFT -- "full_sft_*.pth" --> AGENT
    
    LORA -.-> INFERENCE["Inference / Deployment"]
    DISTILL --> INFERENCE
    REASON --> INFERENCE
    DPO --> INFERENCE
    GRPO --> INFERENCE
    AGENT --> INFERENCE
```

**Training Stage Progression**

| Stage | Script | Input Dataset | Base Model | Output Weight | Purpose |
|-------|--------|---------------|------------|---------------|---------|
| Pretraining | `train_pretrain.py` | `pretrain_t2t.jsonl` | Random init | `pretrain_*.pth` | Learn world knowledge and language modeling |
| SFT | `train_full_sft.py` | `sft_t2t.jsonl` | `pretrain_*.pth` | `full_sft_*.pth` | Learn conversation format and tool-use |
| LoRA | `train_lora.py` | Custom JSONL | `full_sft_*.pth` | `lora_*.pth` | Domain adaptation with rank-16 matrices |
| Distillation | `train_distillation.py` | `sft_t2t.jsonl` | `full_sft_*.pth` | `full_sft_*.pth` | White-box student-teacher knowledge transfer |
| Reasoning | SFT Pipeline | `sft_t2t.jsonl` | `full_sft_*.pth` | `full_sft_*.pth` | Learn structured thinking with `<think>` tags |
| DPO | `train_dpo.py` | `rlaif.jsonl` | `full_sft_*.pth` | `dpo_*.pth` | Off-policy preference alignment |
| GRPO | `train_grpo.py` | `rlaif.jsonl` | `full_sft_*.pth` | `grpo_*.pth` | On-policy RL without a critic network |
| Agentic RL | `train_agent.py` | `agent_rl.jsonl` | `full_sft_*.pth` | `agent_*.pth` | Multi-turn tool-use RL with rollouts |

Sources: [trainer/train_pretrain.py:75-98]()

---

## Common Training Infrastructure

All training scripts share a common infrastructure layer provided by `trainer/trainer_utils.py`. This module provides essential utilities for model initialization, distributed training, checkpointing, and logging.

### Infrastructure Utility Mapping
This diagram maps the shared utility functions to their roles in the training lifecycle.

```mermaid
graph LR
    subgraph "trainer_utils.py"
        INIT["init_model()<br/>Factory for MiniMindForCausalLM"]
        CKPT["lm_checkpoint()<br/>Dual-format saving (.pth / _resume.pth)"]
        DIST["init_distributed_mode()<br/>NCCL Backend Setup"]
        LR["get_lr()<br/>Cosine Annealing Schedule"]
        REWARD["LMForRewardModel<br/>InternLM2-1.8B Integration"]
        SKIP["SkipBatchSampler<br/>Mid-epoch Resumption"]
    end
    
    INIT --> |"Loads"| MODEL["model/model_minimind.py"]
    CKPT --> |"Saves to"| OUT["./out/ or ./checkpoints/"]
    DIST --> |"Wraps"| DDP["torch.nn.parallel.DistributedDataParallel"]
    SKIP --> |"Wraps"| LOADER["torch.utils.data.DataLoader"]
```

**Key Infrastructure Components**

| Component | Location | Purpose |
|-----------|----------|---------|
| `init_model` | [trainer/trainer_utils.py:121-133]() | Initializes `MiniMindForCausalLM` and loads weights with `strict=False` for flexible adaptation. |
| `lm_checkpoint` | [trainer/trainer_utils.py:65-117]() | Saves inference weights and full training state (optimizer, step, `wandb_id`) for resumption. |
| `init_distributed_mode` | [trainer/trainer_utils.py:46-53]() | Sets up `nccl` backend for multi-GPU DDP training. |
| `get_lr` | [trainer/trainer_utils.py:43-44]() | Implements a cosine annealing schedule: $lr \times (0.1 + 0.45 \times (1 + \cos(\pi \times \text{step} / \text{total})))$. |
| `SkipBatchSampler` | [trainer/trainer_utils.py:136-159]() | Enables resuming training from a specific batch by skipping processed indices in the `Sampler`. |
| `LMForRewardModel` | [trainer/trainer_utils.py:162-173]() | Wrapper for external reward models (e.g., InternLM2) to provide scores for RL stages. |

Sources: [trainer/trainer_utils.py:1-173]()

---

## Training Execution Workflow

Each training script follows a consistent execution pattern that handles distributed training, mixed precision, gradient accumulation, and checkpoint management.

1.  **Environment Setup**: Calls `init_distributed_mode()` [trainer/trainer_utils.py:46-53]() and `setup_seed()` [trainer/trainer_utils.py:56-64]() for reproducibility.
2.  **Model Loading**: Uses `init_model()` [trainer/trainer_utils.py:121-133]() to load the architecture and existing weights (e.g., loading `pretrain` weights for an `SFT` run).
3.  **Data Loading**: Datasets are loaded via `DataLoader`. If resuming, `SkipBatchSampler` [trainer/trainer_utils.py:136-159]() is used to fast-forward to the last saved step.
4.  **Training Loop**:
    *   **Forward Pass**: Uses `torch.cuda.amp.autocast` for mixed-precision efficiency [trainer/train_pretrain.py:33]().
    *   **Loss Calculation**: Computes stage-specific loss (e.g., CrossEntropy for SFT, KL-Divergence for Distillation) [trainer/train_pretrain.py:35]().
    *   **Backward Pass**: Scales loss and performs backpropagation [trainer/train_pretrain.py:38]().
    *   **Optimization**: Updates weights after `accumulation_steps` using `scaler.step(optimizer)` [trainer/train_pretrain.py:44]().
5.  **Checkpointing**: Periodically calls `lm_checkpoint()` [trainer/trainer_utils.py:65-117]() to save weights to the `out/` directory [trainer/train_pretrain.py:67]().

Sources: [trainer/trainer_utils.py:1-173](), [trainer/train_pretrain.py:24-72]()

---

## Child Pages

For detailed documentation on each component of the training pipeline, please refer to the following sub-pages:

*   **[Training Infrastructure](#5.1)**: Deep dive into `trainer_utils.py`, DDP setup, and checkpointing logic.
*   **[Pretraining](#5.2)**: Details on the `train_pretrain.py` script and next-token prediction on the `pretrain_t2t.jsonl` corpus.
*   **[Supervised Fine-Tuning (SFT)](#5.3)**: Instructions for `train_full_sft.py`, loss masking, and instruction following.
*   **[LoRA Fine-Tuning](#5.4)**: Guide to parameter-efficient tuning using the rank-16 `LoRA` implementation.
*   **[Knowledge Distillation](#5.5)**: Process for distilling knowledge from large teachers into MiniMind student models.
*   **[Reasoning Model Training](#5.6)**: Training for chain-of-thought capabilities using the `<think>` tag and `open_thinking` toggle.

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



This page documents the shared training utilities provided by [trainer/trainer_utils.py:1-173]() that support the MiniMind framework. These utilities handle distributed initialization, model factory patterns, dual-format checkpointing, learning rate scheduling, and specialized components for reinforcement learning like reward model wrappers.

The infrastructure provides a consistent foundation across all training stages (pretraining, SFT, LoRA, distillation, and RLHF algorithms), enabling standardized behavior and code reuse.

---

## Overview

The `trainer_utils.py` module contains core utility functions and specialized classes:

| Utility | Purpose | Implementation |
|---------|---------|----------------|
| `init_distributed_mode` | Initializes NCCL process group for DDP | [trainer/trainer_utils.py:46-53]() |
| `setup_seed` | Ensures reproducibility across all libraries | [trainer/trainer_utils.py:56-64]() |
| `init_model` | Factory for model/tokenizer with weight loading | [trainer/trainer_utils.py:121-134]() |
| `lm_checkpoint` | Dual-format saving (.pth and _resume.pth) | [trainer/trainer_utils.py:66-118]() |
| `get_lr` | Cosine annealing schedule with 10% floor | [trainer/trainer_utils.py:42-43]() |
| `SkipBatchSampler` | Sampler for mid-epoch training resumption | [trainer/trainer_utils.py:136-160]() |
| `LMForRewardModel` | Wrapper for external reward models (e.g. InternLM2) | [trainer/trainer_utils.py:162-173]() |
| `get_model_params` | Logic for counting Dense vs. MoE parameters | [trainer/trainer_utils.py:20-31]() |

Sources: [trainer/trainer_utils.py:1-173]()

---

## Initialization and Distributed Mode

### Random Seed Setup
The `setup_seed` function handles deterministic behavior for Python, NumPy, and PyTorch (CPU/CUDA). It specifically disables the cuDNN benchmark and sets deterministic flags to ensure bit-level reproducibility [trainer/trainer_utils.py:56-64]().

### Distributed Data Parallel (DDP)
MiniMind uses the NCCL backend for multi-GPU communication. The `init_distributed_mode` function detects the environment variables set by `torchrun` to decide between single-GPU and DDP modes.

```mermaid
graph TD
    "torchrun_launch"["torchrun --nproc_per_node N"] --> "env_check"{"RANK in os.environ?"}
    "env_check" -- "No" --> "single_gpu"["Return 0 (Local Rank)"]
    "env_check" -- "Yes" --> "init_pg"["dist.init_process_group(backend='nccl')"]
    "init_pg" --> "get_local"["local_rank = int(os.environ['LOCAL_RANK'])"]
    "get_local" --> "set_dev"["torch.cuda.set_device(local_rank)"]
    "set_dev" --> "ret_local"["Return local_rank"]
```
**Diagram: Distributed Initialization Flow**

Sources: [trainer/trainer_utils.py:46-53](), [trainer/trainer_utils.py:56-64]()

---

## Model Factory and Parameter Counting

### Model Initialization
The `init_model` function acts as a centralized factory. It instantiates the `MiniMindForCausalLM` using a provided `lm_config`, loads the `AutoTokenizer`, and optionally applies weights from a specific training stage (e.g., 'pretrain' or 'full_sft') [trainer/trainer_utils.py:121-134]().

### Parameter Calculation Logic
MiniMind distinguishes between total parameters and "Active" parameters for Mixture-of-Experts (MoE) models.

**Implementation Logic** [trainer/trainer_utils.py:20-31]():
1. **Total**: Sum of all parameters in the model.
2. **Expert**: Parameters in a single expert block (identified by the `mlp.experts.0.` string).
3. **Shared Expert**: Parameters in shared experts (identified by `mlp.shared_experts.0.`).
4. **Base**: `Total - (Expert * n_routed) - (SharedExpert * n_shared)`.
5. **Active**: `Base + (Expert * n_active) + (SharedExpert * n_shared)`.

This allows the `Logger` to report strings like `Model Params: 145.67M-A108.34M` for MoE variants [trainer/trainer_utils.py:29-31]().

Sources: [trainer/trainer_utils.py:20-31](), [trainer/trainer_utils.py:121-134]()

---

## Checkpoint Infrastructure

The `lm_checkpoint` function manages two distinct types of files to balance inference portability and training resumability.

### Dual-Format Saving
1. **Inference Weight (`.pth`)**: Contains only the model `state_dict` cast to `half()` precision and moved to `cpu()` to minimize storage and memory footprint during loading [trainer/trainer_utils.py:74-75]().
2. **Resume State (`_resume.pth`)**: A dictionary containing model weights, optimizer state, current epoch, current step, `world_size`, and `wandb_id` for experiment tracking continuity [trainer/trainer_utils.py:87-94]().

### Atomic Saving and Resume Logic
To prevent corruption during power failures or crashes, files are saved with a `.tmp` suffix and renamed using `os.replace` [trainer/trainer_utils.py:76-78](), [trainer/trainer_utils.py:104-106]().

When loading, if the number of GPUs has changed (e.g., saving on 4 GPUs and resuming on 2), the function automatically scales the `step` count to maintain data alignment relative to the total dataset: `step = step * saved_ws // current_ws` [trainer/trainer_utils.py:114-116]().

```mermaid
graph LR
    subgraph "lm_checkpoint Save Path"
        "model_obj"["MiniMindForCausalLM / DDP"] -- "Extract" --> "state_dict"["State Dicts"]
        "state_dict" -- "Inference" --> "pth_file"["weight_hiddenSize.pth (FP16)"]
        "state_dict" -- "Full State" --> "resume_file"["weight_hiddenSize_resume.pth"]
    end
    
    subgraph "lm_checkpoint Load Path"
        "resume_file" -- "Check WS" --> "ws_match"{"World Size Match?"}
        "ws_match" -- "No" --> "scale_step"["step = step * saved_ws / current_ws"]
        "ws_match" -- "Yes" --> "load_data"["Return ckp_data"]
        "scale_step" --> "load_data"
    end
```
**Diagram: Checkpoint Dual-Format and Resume Logic**

Sources: [trainer/trainer_utils.py:66-118]()

---

## Training Utilities

### Cosine Learning Rate Schedule
The `get_lr` function implements a cosine annealing schedule. It decays from the initial `lr` down to a floor of `0.1 * lr` over the course of `total_steps`.
**Formula**: `lr * (0.1 + 0.45 * (1 + cos(pi * current_step / total_steps)))` [trainer/trainer_utils.py:42-43]().

### SkipBatchSampler
When resuming training mid-epoch, standard samplers start from the beginning. `SkipBatchSampler` wraps an existing `Sampler` and yields nothing for the first `skip_batches`, allowing the data loader to pick up exactly where it left off without re-processing data [trainer/trainer_utils.py:136-160]().

### Reward Model Wrapper (`LMForRewardModel`)
Used in RLHF pipelines (PPO/GRPO), this class wraps external models like `InternLM2-1.8B-Reward`. It provides a `get_score` method that formats conversation history and assistant responses into a specific context for the reward model [trainer/trainer_utils.py:162-173]().

```mermaid
graph TD
    "RM_Input"["messages, response"] --> "Context_Gen"["Format history + last_query"]
    "Context_Gen" --> "Eval_Msg"["Construct user/assistant pair"]
    "Eval_Msg" --> "Model_Score"["AutoModel.get_score()"]
    "Model_Score" --> "Output"["Scalar Reward"]
```
**Diagram: LMForRewardModel Scoring Pipeline**

Sources: [trainer/trainer_utils.py:42-43](), [trainer/trainer_utils.py:136-160](), [trainer/trainer_utils.py:162-173]()

---

# Page: Pretraining

# Pretraining

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/pretrain_loss.jpg](images/pretrain_loss.jpg)
- [trainer/train_pretrain.py](trainer/train_pretrain.py)

</details>



This page documents the pretraining stage of MiniMind model training, which teaches the model basic language patterns and world knowledge through next-token prediction. Pretraining is the first stage in the training pipeline, transforming a randomly initialized neural network into a model that understands language structure.

For supervised fine-tuning that teaches conversation style, see [Supervised Fine-Tuning (SFT)](#5.3). For the shared training infrastructure used across all stages, see [Training Infrastructure](#5.1). For dataset specifications, see [Datasets](#4).

---

## Pretraining Objective

Pretraining uses an **unsupervised next-token prediction** objective. Given a sequence of tokens $[t_1, t_2, ..., t_n]$, the model learns to predict $t_{i+1}$ from the prefix $[t_1, ..., t_i]$. This is implemented as a **causal language modeling** task where the model is trained to maximize the probability of the next token.

The loss function used is `CrossEntropyLoss` applied to the model's logits against the shifted target sequence [trainer/train_pretrain.py:36-37]().

**Training Philosophy**
Pretraining is where the model "first studies hard to learn a large amount of basic knowledge" from large-scale corpus. The model learns:
- Word co-occurrence patterns
- Syntactic structures
- Semantic relationships
- Factual knowledge encoded in text

Unlike supervised fine-tuning (SFT), pretraining does not teach the model to follow instructions or engage in dialogue. It simply fills the neural network's parameters with statistical patterns from raw text.

Sources: [trainer/train_pretrain.py:24-81]()

---

## Dataset Format

### File Structure
Pretraining expects a **JSONL** (JSON Lines) file where each line contains a single JSON object with a `text` field [trainer/train_pretrain.py:93]().

```json
{"text": "How can I get rid of procrastination? Curing procrastination is not easy..."}
{"text": "Photosynthesis is the process by which plants convert light energy..."}
```

The `PretrainDataset` class handles loading these files, tokenizing the text, and creating input-target pairs [trainer/train_pretrain.py:18]().

### Token Length Considerations
The `max_seq_len` parameter in `train_pretrain.py` (default: 340) controls the maximum token length for training sequences [trainer/train_pretrain.py:90](). 

**Character-to-Token Ratio**:
- Chinese text: ~1.5-1.7 characters per token [trainer/train_pretrain.py:90]().
- For example, a 512-character Chinese entry converts to approximately $512/1.5 \approx 340$ tokens.

Sources: [trainer/train_pretrain.py:90](), [trainer/train_pretrain.py:93](), [trainer/train_pretrain.py:18]()

---

## Script Architecture

### Component Overview
The pretraining script `train_pretrain.py` consists of these major components:

**Training Orchestration Logic**
The following diagram maps the logical training flow to the specific functions and classes in `train_pretrain.py`.

```mermaid
graph TB
    subgraph "train_pretrain.py"
        MAIN["__main__<br/>(lines 74-164)"]
        TRAIN_EPOCH["train_epoch()<br/>(lines 24-72)"]
        
        MAIN --> INIT["1. init_distributed_mode()<br/>2. setup_seed()<br/>3. MiniMindConfig"]
        MAIN --> MODEL["4. init_model()<br/>5. PretrainDataset"]
        MAIN --> OPT["6. AdamW optimizer<br/>7. GradScaler"]
        MAIN --> RESUME["8. Load checkpoint<br/>if from_resume=1"]
        MAIN --> DDP["9. DistributedDataParallel<br/>if multi-GPU"]
        MAIN --> LOOP["10. Training loop<br/>for epoch in range"]
        
        LOOP --> TRAIN_EPOCH
        
        TRAIN_EPOCH --> FORWARD["Forward pass:<br/>model(input_ids, labels)"]
        TRAIN_EPOCH --> LOSS["Loss calculation:<br/>res.loss + res.aux_loss"]
        TRAIN_EPOCH --> BACKWARD["Backward pass:<br/>scaler.scale(loss).backward()"]
        TRAIN_EPOCH --> UPDATE["Parameter update:<br/>scaler.step(optimizer)"]
        TRAIN_EPOCH --> SAVE["Checkpoint save:<br/>lm_checkpoint()"]
    end
    
    subgraph "External Dependencies"
        UTILS["trainer_utils.py<br/>get_lr, Logger<br/>lm_checkpoint<br/>init_distributed_mode"]
        DATASET["dataset/lm_dataset.py<br/>PretrainDataset"]
        MODEL_DEF["model/model_minimind.py<br/>MiniMindConfig<br/>MiniMindForCausalLM"]
    end
    
    MAIN -. "calls" .-> UTILS
    MAIN -. "uses" .-> DATASET
    MAIN -. "instantiates" .-> MODEL_DEF
```

Sources: [trainer/train_pretrain.py:24-164](), [trainer/train_pretrain.py:19]()

---

## Training Loop Implementation

### Forward Pass and Loss Calculation
The core training logic in `train_epoch()` follows this sequence:

```mermaid
graph LR
    INPUT["Input batch<br/>(input_ids, labels)"] --> DEVICE["Transfer to GPU<br/>.to(args.device)"]
    DEVICE --> LR["Update learning rate<br/>get_lr()"]
    LR --> AUTOCAST["Mixed precision context<br/>torch.cuda.amp.autocast"]
    AUTOCAST --> FORWARD["Forward pass<br/>res = model(input_ids, labels)"]
    FORWARD --> LOSS_CALC["Total Loss:<br/>res.loss + res.aux_loss"]
    LOSS_CALC --> SCALE["Scale for accumulation<br/>loss / accumulation_steps"]
```

**Loss Calculation Details** [trainer/train_pretrain.py:35-38]():
The model returns both the primary language modeling loss (`res.loss`) and an auxiliary loss for MoE load balancing (`res.aux_loss`).

```python
with autocast_ctx:
    res = model(input_ids, labels=labels)
    loss = res.loss + res.aux_loss
    loss = loss / args.accumulation_steps
```

Sources: [trainer/train_pretrain.py:35-38]()

### Gradient Accumulation and Optimization
The backward pass implements gradient accumulation to simulate larger batch sizes [trainer/train_pretrain.py:40-49]():

```mermaid
graph TB
    BACKWARD["scaler.scale(loss).backward()"]
    CHECK{"step % accumulation_steps == 0?"}
    
    BACKWARD --> CHECK
    CHECK -->|Yes| UNSCALE["scaler.unscale_(optimizer)"]
    CHECK -->|No| CONTINUE["Continue to next batch"]
    
    UNSCALE --> CLIP["Gradient clipping<br/>clip_grad_norm_"]
    CLIP --> STEP["scaler.step(optimizer)"]
    STEP --> UPDATE_SCALER["scaler.update()"]
    UPDATE_SCALER --> ZERO["optimizer.zero_grad(set_to_none=True)"]
```

**Effective Batch Size** = `batch_size` × `accumulation_steps` × `num_gpus`.

Sources: [trainer/train_pretrain.py:40-49]()

---

## Command-Line Arguments

The `train_pretrain.py` script accepts several arguments for customization [trainer/train_pretrain.py:75-99]():

| Argument | Default | Description |
| :--- | :--- | :--- |
| `--save_dir` | `../out` | Directory to save model checkpoints |
| `--save_weight` | `pretrain` | Prefix name for saved weights |
| `--epochs` | `2` | Number of training epochs |
| `--batch_size` | `32` | Per-GPU batch size |
| `--learning_rate` | `5e-4` | Initial learning rate |
| `--device` | `cuda:0` | Training device (e.g., `cuda:0`, `cpu`) |
| `--dtype` | `bfloat16` | Mixed precision type (`bfloat16` or `float16`) |
| `--num_workers` | `8` | Number of data loading threads |
| `--accumulation_steps` | `8` | Gradient accumulation steps |
| `--grad_clip` | `1.0` | Gradient clipping threshold |
| `--log_interval` | `100` | Log printing interval |
| `--save_interval` | `1000` | Model saving interval |
| `--hidden_size` | `768` | Hidden dimension of the model |
| `--num_hidden_layers` | `8` | Number of transformer layers |
| `--max_seq_len` | `340` | Maximum truncation length for training sequences |
| `--use_moe` | `0` | Whether to use MoE architecture (0=No, 1=Yes) |
| `--seed` | `42` | Random seed |
| `--data_path` | `../dataset/pretrain_t2t_mini.jsonl` | Path to pretraining data |
| `--from_weight` | `none` | Path to a base weight to start training from |
| `--from_resume` | `0` | Whether to automatically detect and resume training (0=No, 1=Yes) |
| `--use_wandb` | `False` | Whether to use Weights & Biases for logging |
| `--wandb_project` | `MiniMind-Pretrain` | Weights & Biases project name |
| `--use_compile` | `0` | Whether to use `torch.compile` for acceleration (0=No, 1=Yes) |

Sources: [trainer/train_pretrain.py:75-99]()

---

## Initialization and Setup

### Model and Dataset Initialization
The script initializes the environment, model, and dataset in the following order [trainer/train_pretrain.py:101-126]():

1.  **Environment**: `init_distributed_mode()` sets up DDP; `setup_seed()` ensures reproducibility [trainer/train_pretrain.py:102-104]().
2.  **Model**: `init_model()` loads the model from `from_weight` or initializes from scratch [trainer/train_pretrain.py:125]().
3.  **Dataset**: `PretrainDataset` is instantiated with the training data path [trainer/train_pretrain.py:135]().
4.  **Resumption**: If `from_resume=1`, `lm_checkpoint()` is used to check for existing checkpoints [trainer/train_pretrain.py:109]().

### Torch Compile Support
If `--use_compile 1` is set, the model is wrapped with `torch.compile()` [trainer/train_pretrain.py:98](). This optimizes the model's execution graph for significantly faster training on supported hardware (e.g., NVIDIA Ampere and newer).

Sources: [trainer/train_pretrain.py:98](), [trainer/train_pretrain.py:101-126]()

---

## Expected Outputs

### Logging and Loss Curves
Logging occurs every `log_interval` steps [trainer/train_pretrain.py:49-57]().
-   **loss**: Total loss.
-   **logits_loss**: Language modeling component (`loss - aux_loss`).
-   **aux_loss**: MoE load balancing component.
-   **lr**: Current learning rate from the cosine scheduler.

Expected loss curves typically start high (~10-12 depending on vocab size) and drop rapidly in the first 10% of training, eventually plateauing as the model converges on the dataset's statistical patterns. An example of a typical pretraining loss curve is shown below:

#### Pretraining Loss Curve
```mermaid
graph TD
    A[Start Training] --> B{Loss: ~10-12};
    B --> C[Rapid Decrease];
    C --> D[Plateau];
    D --> E[Convergence];
```

![Pretraining Loss Curve](images/pretrain_loss.jpg)

Sources: [trainer/train_pretrain.py:49-57](), [images/pretrain_loss.jpg]()

### Saved Artifacts
Checkpoints are saved every `save_interval` steps [trainer/train_pretrain.py:59-70]().
1.  **Inference Weights**: A `.pth` file containing the model's `state_dict` in half-precision [trainer/train_pretrain.py:66](). The filename includes the model's `hidden_size` and `_moe` suffix if applicable [trainer/train_pretrain.py:62]().
2.  **Resume Checkpoint**: A `_resume.pth` file containing full training state (optimizer, scaler, epoch, step) via `lm_checkpoint()` [trainer/train_pretrain.py:67]().

Sources: [trainer/train_pretrain.py:59-70]()

---

# Page: Supervised Fine-Tuning (SFT)

# Supervised Fine-Tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/sft_loss.jpg](images/sft_loss.jpg)
- [trainer/train_full_sft.py](trainer/train_full_sft.py)

</details>



## Purpose and Scope

This document details the Supervised Fine-Tuning (SFT) stage of the MiniMind training pipeline. SFT transforms a pretrained base model into an instruction-following assistant by training it on structured multi-turn dialogues. This stage teaches the model to understand conversational roles, adhere to the chat template, and generate appropriate responses to user queries.

The SFT process in MiniMind is characterized by its use of full-parameter tuning via `train_full_sft.py`, specialized loss masking to focus training on assistant responses, and support for Mixture of Experts (MoE) architectures with auxiliary load-balancing loss.

---

## Overview

SFT is the critical bridge between a raw next-token predictor and a useful AI assistant. In MiniMind, this is achieved through:

1.  **Conversation-Style Learning**: Training on sequences formatted with `<|im_start|>` and `<|im_end|>` markers using `SFTDataset` [dataset/lm_dataset.py:49-54]().
2.  **Loss Masking**: Applying a binary mask to the cross-entropy loss so the model is only penalized for errors in the assistant's response [trainer/train_full_sft.py:35-36]().
3.  **MoE Integration**: Supporting MoE variants by combining standard language modeling loss with `aux_loss` for expert balancing [trainer/train_full_sft.py:37]().
4.  **Distributed Setup**: Leveraging PyTorch `DistributedDataParallel` (DDP) for multi-GPU scaling.

**Sources**: [trainer/train_full_sft.py:1-40](), [dataset/lm_dataset.py:40-60]()

---

## SFT Training Architecture

The following diagram illustrates the data flow and system components during an SFT training run, bridging the natural language data to the code execution space.

```mermaid
graph TD
    subgraph "Data Preparation (Code Space)"
        JSONL["sft_data.jsonl (Natural Language)"] --> SFTDS["SFTDataset<br/>(dataset/lm_dataset.py)"]
        SFTDS --> Tokenizer["init_model tokenizer<br/>(trainer/trainer_utils.py)"]
        Tokenizer --> MaskGen["Loss Masking Logic<br/>(generate_labels)"]
    end

    subgraph "Distributed Training (DDP)"
        Sampler["DistributedSampler"] --> Loader["DataLoader"]
        Loader --> Model["MiniMindLM<br/>(model/model_minimind.py)"]
        Model --> LossCalc["train_epoch loss calculation<br/>(res.loss + res.aux_loss)"]
    end

    subgraph "Optimization & Storage"
        LossCalc --> Scaler["GradScaler<br/>(torch.cuda.amp)"]
        Scaler --> Optimizer["AdamW Optimizer"]
        Optimizer --> Checkpoint["lm_checkpoint()<br/>(trainer/trainer_utils.py)"]
    end

    MaskGen --> Loader
    LossCalc -.-> |"Target: Assistant Tokens"| MaskGen
```
**Diagram 1: SFT Data and Logic Flow**

**Sources**: [trainer/train_full_sft.py:35-39](), [trainer/train_full_sft.py:134-141](), [dataset/lm_dataset.py:40-70](), [trainer/trainer_utils.py:49-75]()

---

## Implementation Details

### Loss Masking Strategy
In SFT, the model should not learn to predict the user's input or the system prompt. The `SFTDataset` ensures this by generating a `labels` tensor where all non-assistant tokens are set to `-100` (the default ignore index for PyTorch's `CrossEntropyLoss`).

| Token Role | Input ID | Label (Loss Mask) |
| :--- | :--- | :--- |
| System Prompt | Token ID | -100 |
| User Query | Token ID | -100 |
| Assistant Response | Token ID | **Token ID** |
| Padding | Token ID | -100 |

This strategy forces the gradient to zero for all tokens except those the model is intended to generate.

**Sources**: [dataset/lm_dataset.py:40-80](), [trainer/train_full_sft.py:27-36]()

### MoE Auxiliary Loss
For MoE models (e.g., `minimind-v3-moe`), the total loss is a composition of the language modeling loss and an auxiliary load-balancing loss [trainer/train_full_sft.py:37]().

```python
# From train_epoch in trainer/train_full_sft.py
with autocast_ctx:
    res = model(input_ids, labels=labels)
    loss = res.loss + res.aux_loss
    loss = loss / args.accumulation_steps
```

The `aux_loss` ensures that the router distributes tokens effectively across all available experts, preventing "expert collapse" where only a few experts are trained.

**Sources**: [trainer/train_full_sft.py:35-38](), [model/model_minimind.py:293]()

### Multi-GPU DDP Setup
MiniMind uses `DistributedDataParallel` for scaling. The `init_distributed_mode` function [trainer/trainer_utils.py:15-30]() handles the setup of distributed training. The model is wrapped with `DistributedDataParallel` if `dist.is_initialized()` is true [trainer/train_full_sft.py:15]().

**Sources**: [trainer/train_full_sft.py:15](), [trainer/trainer_utils.py:15-30]()

---

## Code Entity Relationship

The following diagram maps the high-level SFT concepts to specific classes and functions in the codebase.

```mermaid
graph LR
    subgraph "Execution Entry"
        Main["train_full_sft.py: __main__"]
        TE["train_epoch()"]
    end

    subgraph "Data & Modeling"
        SFTD["class SFTDataset<br/>(dataset/lm_dataset.py)"]
        MM["class MiniMindLM<br/>(model/model_minimind.py)"]
        MOE["class MOEFeedForward<br/>(model/model_minimind.py)"]
    end

    subgraph "Infrastructure Utilities"
        IM["init_model()"]
        LC["lm_checkpoint()"]
        IDM["init_distributed_mode()"]
        SBS["SkipBatchSampler"]
    end

    Main --> IDM
    Main --> IM
    Main --> SFTD
    Main --> TE
    TE --> MM
    MM --> MOE
    TE --> LC
    Main --> SBS
```
**Diagram 2: SFT Code Entity Map**

**Sources**: [trainer/train_full_sft.py:23-165](), [trainer/trainer_utils.py:10-100](), [model/model_minimind.py:280-293]()

---

## Execution Guide

### Training Command
The standard way to launch SFT training across multiple GPUs is using `torchrun`.

```bash
torchrun --nproc_per_node 8 trainer/train_full_sft.py \
    --epochs 2 \
    --batch_size 16 \
    --learning_rate 1e-5 \
    --data_path ../dataset/sft_data.jsonl \
    --use_moe 0
```

### Key Hyperparameters
| Argument | Default | Description |
| :--- | :--- | :--- |
| `--accumulation_steps` | 1 | Number of steps to accumulate gradients before an optimizer update [trainer/train_full_sft.py:85](). |
| `--grad_clip` | 1.0 | Maximum norm for gradient clipping to ensure stability [trainer/train_full_sft.py:86](). |
| `--dtype` | "bfloat16" | Precision type (bfloat16 or float16) [trainer/train_full_sft.py:83](). |
| `--from_resume` | 0 | If set to 1, automatically detects the latest checkpoint and resumes training [trainer/train_full_sft.py:96](). |

**Sources**: [trainer/train_full_sft.py:76-100]()

---

## Checkpointing and Resumption

MiniMind implements a robust checkpointing system via `lm_checkpoint` [trainer/trainer_utils.py:106-140](). It saves:
1.  **Inference Weights**: A `.pth` file containing only the model state dict in half precision [trainer/train_full_sft.py:61-66]().
2.  **Resume State**: A `_resume.pth` file (via `lm_checkpoint`) containing model weights, optimizer state, scheduler state, and the current epoch/step [trainer/train_full_sft.py:67-68]().

When resuming, the `SkipBatchSampler` is used to skip the exact number of batches already processed in the current epoch to ensure data consistency [trainer/trainer_utils.py:142-158]().

**Sources**: [trainer/train_full_sft.py:60-72](), [trainer/trainer_utils.py:106-158]()

---

# Page: LoRA Fine-Tuning

# LoRA Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/model_lora.py](model/model_lora.py)
- [trainer/train_lora.py](trainer/train_lora.py)

</details>



This document describes the LoRA (Low-Rank Adaptation) fine-tuning system in MiniMind, a parameter-efficient method for adapting pre-trained models to domain-specific tasks. LoRA enables domain adaptation (medical, self-awareness, etc.) by training a fraction of model parameters while preserving the base model's general capabilities.

---

## Purpose and Scope

LoRA fine-tuning addresses the problem of domain adaptation without catastrophic forgetting. When adapting a general-purpose model to specialized domains (medical terminology, corporate identity, legal language), full fine-tuning risks degrading the model's general knowledge. LoRA solves this by:

- **Freezing base model parameters**: Original weights remain unchanged [trainer/train_lora.py:140-148]().
- **Training low-rank adapters**: Small trainable matrices injected into linear layers [model/model_lora.py:6-18]().
- **Parameter efficiency**: Typically <1% of total parameters are trainable [trainer/train_lora.py:133-138]().
- **Plug-and-play deployment**: Base model + LoRA weights can be combined at inference [model/model_lora.py:56-65]().

The MiniMind implementation is **native PyTorch**, reconstructed from scratch in `model/model_lora.py` without third-party PEFT libraries.

**Sources:** [trainer/train_lora.py:1-177](), [model/model_lora.py:1-65]()

---

## LoRA Algorithm Principles

### Low-Rank Decomposition
The `LoRA` class implements the low-rank update mechanism [model/model_lora.py:6-19](). For a weight matrix $W_0$, LoRA learns an update $\Delta W = B \times A$.
- **Matrix A**: Low-rank matrix initialized with Gaussian noise (std=0.02) [model/model_lora.py:10-13]().
- **Matrix B**: Low-rank matrix initialized to zero to ensure the initial adapter output is zero [model/model_lora.py:11-15]().
- **Rank ($r$)**: Controlled by the `rank` parameter (default 16 in `apply_lora`) [model/model_lora.py:21]().

### Application to Transformer Layers
The `apply_lora` function iterates through model modules and injects adapters into `nn.Linear` layers where input and output dimensions match [model/model_lora.py:21-25](). This typically targets the Q, K, V, and O projections in the attention mechanism.

The forward pass is modified via `forward_with_lora`, which sums the original layer output and the adapter output: `layer1(x) + layer2(x)` [model/model_lora.py:29-32]().

**Sources:** [model/model_lora.py:6-33]()

---

## Implementation Architecture

### LoRA Application and Storage

```mermaid
graph TB
    subgraph "Code Entity Space: Initialization"
        CONFIG["MiniMindConfig<br/>(model_minimind.py)"]
        INIT_M["init_model()<br/>(trainer_utils.py)"]
    end
    
    subgraph "Code Entity Space: LoRA Injection"
        APPLY["apply_lora(model, rank=16)<br/>(model_lora.py)"]
        LORA_C["class LoRA(nn.Module)<br/>(model_lora.py)"]
        FWD_BIND["forward_with_lora()<br/>(model_lora.py)"]
    end
    
    subgraph "Natural Language: Training State"
        FREEZE["Freeze non-LoRA params<br/>(requires_grad=False)"]
        TRAIN["train_epoch()<br/>(train_lora.py)"]
    end
    
    subgraph "Code Entity Space: Persistence"
        SAVE["save_lora(model, path)<br/>(model_lora.py)"]
        MERGE["merge_lora(model, path)<br/>(model_lora.py)"]
    end
    
    CONFIG --> INIT_M
    INIT_M --> APPLY
    APPLY --> LORA_C
    LORA_C --> FWD_BIND
    FWD_BIND --> FREEZE
    FREEZE --> TRAIN
    TRAIN --> SAVE
    SAVE --> MERGE
```

**Diagram: LoRA Architecture and Data Flow**

**Key Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `apply_lora(model, rank)` | [model/model_lora.py:21-33]() | Injects `LoRA` modules and wraps `forward` methods. |
| `save_lora(model, path)` | [model/model_lora.py:45-53]() | Extracts and saves only the parameters containing `.lora.` in their name. |
| `load_lora(model, path)` | [model/model_lora.py:35-43]() | Loads adapter weights into an existing LoRA-enabled model. |
| `merge_lora(model, path)` | [model/model_lora.py:56-65]() | Mathematically merges $W = W_0 + BA$ into a single weight matrix for deployment. |

**Sources:** [model/model_lora.py:21-65](), [trainer/train_lora.py:129-130]()

---

## Training Workflow

### End-to-End Pipeline

```mermaid
graph TD
    subgraph "System Initialization"
        INIT_DIST["init_distributed_mode()<br/>(trainer_utils.py)"]
        LOAD_M["init_model()<br/>(trainer_utils.py)"]
    end
    
    subgraph "LoRA Setup"
        APPLY_L["apply_lora(model)<br/>(model_lora.py)"]
        FILTER_P["Filter lora_params<br/>(train_lora.py:140-148)"]
    end
    
    subgraph "Training Execution"
        EPOCH["train_epoch()<br/>(train_lora.py:25-67)"]
        BACKWARD["loss.backward()<br/>(Only LoRA params)"]
    end
    
    subgraph "Checkpointing"
        SL["save_lora()<br/>(model_lora.py:45-53)"]
        LMC["lm_checkpoint()<br/>(trainer_utils.py)"]
    end
    
    INIT_DIST --> LOAD_M
    LOAD_M --> APPLY_L
    APPLY_L --> FILTER_P
    FILTER_P --> EPOCH
    EPOCH --> BACKWARD
    BACKWARD --> SL
    SL --> LMC
```

**Diagram: LoRA Training Pipeline**

### Parameter Freezing Strategy
In `train_lora.py`, only parameters with `'lora'` in their name are added to the optimizer and have `requires_grad` set to `True` [trainer/train_lora.py:140-148](). All other parameters are frozen.

### Torch.compile Incompatibility
Note that `train_lora.py` explicitly disables `torch.compile` if LoRA is used, as the dynamic monkey-patching of the `forward` method in `apply_lora` [model/model_lora.py:32]() is generally incompatible with the static graph capture of `torch.compile` [trainer/train_lora.py:157-163]().

**Sources:** [trainer/train_lora.py:140-163](), [model/model_lora.py:29-32]()

---

## Configuration and Parameters

### Command-Line Arguments
| Argument | Default | Purpose |
|----------|---------|---------|
| `--lora_name` | `lora_medical` | Prefix for saved LoRA weights [trainer/train_lora.py:72](). |
| `--epochs` | `10` | Number of training iterations [trainer/train_lora.py:73](). |
| `--learning_rate`| `1e-4` | Learning rate for the AdamW optimizer [trainer/train_lora.py:75](). |
| `--data_path` | `.../lora_medical.jsonl` | Path to the fine-tuning dataset [trainer/train_lora.py:87](). |
| `--from_weight` | `full_sft` | Base model weights to load before applying LoRA [trainer/train_lora.py:88](). |

### Mixed Precision
The training uses `torch.cuda.amp.autocast` for mixed-precision (default `bfloat16`) to optimize memory and speed [trainer/train_lora.py:108](). The `autocast_ctx` is initialized based on the `dtype` argument [trainer/train_lora.py:106-108]().

**Sources:** [trainer/train_lora.py:70-93](), [trainer/train_lora.py:106-108]()

---

## Weight Management

### Saving and Merging
1. **`save_lora`**: Iterates through the model, identifies modules with a `.lora` attribute, and saves their state dict [model/model_lora.py:45-53](). Weights are converted to `half()` (float16) to save space [model/model_lora.py:51]().
2. **`merge_lora`**: Loads LoRA weights, then for every linear layer, adds the product of the low-rank matrices ($B \times A$) to the original weight: `state_dict[f'{name}.weight'] += (module.lora.B.weight.data @ module.lora.A.weight.data)` [model/model_lora.py:64](). This allows the model to be deployed as a standard transformer without LoRA overhead.

**Sources:** [model/model_lora.py:45-65]()

---

## Parameter Efficiency Analysis

### Actual Parameter Counts
From the training script [trainer/train_lora.py:133-134]():
- **Total Parameters**: The entire model (e.g., 26M or 104M).
- **LoRA Parameters**: Only the weights in the `LoRA` modules.
- **Efficiency**: LoRA parameters typically represent <1% of the total model size, significantly reducing the VRAM required for gradients and optimizer states.

**Sources:** [trainer/train_lora.py:133-134]()

---

# Page: Knowledge Distillation

# Knowledge Distillation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer/train_distillation.py](trainer/train_distillation.py)

</details>



Knowledge distillation in MiniMind enables smaller student models to learn from larger, more capable teacher models by transferring knowledge through soft probability distributions. This process helps achieve better performance in compact models while maintaining computational efficiency.

## Overview

Knowledge distillation in MiniMind is primarily implemented as **White-Box Distillation** in `train_distillation.py`. This approach accesses the internal probability distributions (logits) of a teacher model to guide the student. The implementation specifically focuses on matching the teacher's output distribution using Kullback-Leibler (KL) Divergence alongside standard Cross-Entropy loss.

```mermaid
graph TB
    subgraph "Knowledge Distillation Pipeline"
        SFT["SFTDataset"]
        TEACHER["Teacher Model<br/>(teacher_model)"]
        STUDENT["Student Model<br/>(model)"]
        
        subgraph "Loss Computation (train_distillation.py)"
            CE["Cross Entropy Loss"]
            KL["distillation_loss<br/>(KL Divergence)"]
            ALPHA["Alpha Weighting"]
        end
        
        SFT -->|input_ids| STUDENT
        SFT -->|input_ids| TEACHER
        SFT -->|labels| CE
        
        STUDENT -->|student_logits| CE
        STUDENT -->|student_logits| KL
        TEACHER -->|teacher_logits| KL
        
        CE --> ALPHA
        KL --> ALPHA
        ALPHA -->|"Total Loss"| BACKWARD["scaler.scale(loss).backward()"]
    end
```

Sources: [trainer/train_distillation.py:19](), [trainer/train_distillation.py:39-40](), [trainer/train_distillation.py:91-93]()

## White-Box Distillation Implementation

The white-box process requires loading both a teacher model and a student model. The student learns to mimic the teacher's "uncertainty" by matching probability distributions across the vocabulary.

### Distillation Loss Function
The core of this process is the `distillation_loss` function, which calculates the KL divergence between the teacher's softened probabilities and the student's log probabilities.

```mermaid
graph LR
    subgraph "Logit Processing (distillation_loss)"
        T_LOG["teacher_logits"]
        S_LOG["student_logits"]
        TEMP["temperature"]
        
        T_SOFT["F.softmax(T_LOG / TEMP)"]
        S_LSOFT["F.log_softmax(S_LOG / TEMP)"]
        
        KL["F.kl_div"]
        FINAL_LOSS["(TEMP^2) * KL"]
        
        T_LOG --> T_SOFT
        S_LOG --> S_LSOFT
        T_SOFT --> KL
        S_LSOFT --> KL
        KL --> FINAL_LOSS
    end
```

- **Temperature Scaling**: High temperature produces a softer probability distribution, revealing the teacher's "dark knowledge" (relationships between non-target tokens) [trainer/train_distillation.py:25-36]().
- **Vocabulary Size Mismatch Handling**: If the teacher has a larger vocabulary than the student, the teacher's logits are sliced to match the student's `vocab_size_student` before loss calculation [trainer/train_distillation.py:63-66]().

Sources: [trainer/train_distillation.py:25-36](), [trainer/train_distillation.py:63-66]()

### Composite Training Objective
MiniMind uses a weighted combination of standard Cross-Entropy (CE) loss and Distillation loss.

1.  **Ground-Truth CE Loss**: Calculated against hard labels using `F.cross_entropy`. A `loss_mask` is applied to ensure training only occurs on assistant responses [trainer/train_distillation.py:49](), [trainer/train_distillation.py:68-78]().
2.  **MoE Auxiliary Loss**: If the student is a Mixture-of-Experts (MoE) model (`lm_config_student.use_moe`), the `res.aux_loss` is added to the CE component to ensure expert load balancing [trainer/train_distillation.py:77-78]().
3.  **Distillation KL Loss**: Calculated between student and teacher logits specifically for tokens where `loss_mask_flat == 1` [trainer/train_distillation.py:81-86]().
4.  **Total Loss**: Combined using an `alpha` weighting factor: `loss = (alpha * ce_loss + (1 - alpha) * distill_loss)` [trainer/train_distillation.py:91-91]().

Sources: [trainer/train_distillation.py:49](), [trainer/train_distillation.py:68-91]()

## Data Flow in `train_epoch`

The `train_epoch` function manages the simultaneous forward passes and loss synchronization.

| Step | Action | Code Entity |
| :--- | :--- | :--- |
| 1 | **Teacher Setup** | `teacher_model.eval()` and `requires_grad_(False)` [trainer/train_distillation.py:43-45]() |
| 2 | **Student Forward** | `res = model(input_ids)` within `autocast_ctx` [trainer/train_distillation.py:56-58]() |
| 3 | **Teacher Forward** | `teacher_model(input_ids)` inside `torch.no_grad()` [trainer/train_distillation.py:61-64]() |
| 4 | **Logit Alignment** | `teacher_logits = teacher_logits[..., :vocab_size_student]` [trainer/train_distillation.py:65-66]() |
| 5 | **Optimization** | `scaler.scale(loss).backward()` followed by `clip_grad_norm_` [trainer/train_distillation.py:93-98]() |

```mermaid
sequenceDiagram
    participant D as SFTDataset
    participant S as Student (model)
    participant T as Teacher (teacher_model)
    participant L as distillation_loss

    D->>S: input_ids
    D->>T: input_ids
    S->>L: student_logits
    T->>L: teacher_logits (sliced to student vocab)
    Note over L: Apply Temperature Scaling
    Note over L: Calculate KL Divergence
    L->>S: Backward Pass (Gradients)
    Note over S: scaler.step(optimizer)
```

Sources: [trainer/train_distillation.py:39-100]()

## Configuration and Execution

### Key Hyperparameters
The `argparse` configuration in `train_distillation.py` defines the behavior of the distillation run:

- `--alpha`: Weighting factor for CE vs. Distillation loss [trainer/train_distillation.py:163]().
- `--temperature`: Scaling factor for softening probability distributions [trainer/train_distillation.py:164]().
- `--teacher_model_path`: Path to the pre-trained teacher weights [trainer/train_distillation.py:161]().
- `--learning_rate`: Initial learning rate, which follows a cosine schedule via `get_lr` [trainer/train_distillation.py:51-53](), [trainer/train_distillation.py:143]().

### Checkpointing and Logging
The trainer integrates with `WandB` (or `SwanLab`) to track `ce_loss`, `distill_loss`, and `aux_loss` [trainer/train_distillation.py:115-120](). It uses `lm_checkpoint` to save dual formats:
1.  **Inference Weights**: A `.pth` file containing the `half()` precision `state_dict` [trainer/train_distillation.py:129-130]().
2.  **Training State**: A `_resume.pth` file containing model, optimizer, and scaler states for resuming mid-epoch via `SkipBatchSampler` [trainer/train_distillation.py:20](), [trainer/train_distillation.py:131]().

Sources: [trainer/train_distillation.py:115-131](), [trainer/train_distillation.py:143](), [trainer/train_distillation.py:161-164]()

---

# Page: Reasoning Model Training

# Reasoning Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/__init__.py](dataset/__init__.py)
- [dataset/lm_dataset.py](dataset/lm_dataset.py)
- [trainer/train_full_sft.py](trainer/train_full_sft.py)

</details>



Reasoning model training in MiniMind-3 focuses on teaching the model to perform explicit step-by-step thinking before providing a final answer. This is achieved through Supervised Fine-Tuning (SFT) using structured data containing `<think>` and `<answer>` (external) formats, aligned with the DeepSeek-R1 style.

- **DeepSeek-R1 Alignment**: Adopts the `<think>` tag format for structured reasoning output.
- **Adaptive Thinking**: Controlled via the `open_thinking` flag in the chat template, allowing the model to bypass reasoning when appropriate.
- **Integrated SFT**: Reasoning data is mixed directly into the main SFT datasets (e.g., `sft_t2t.jsonl`), eliminating the need for a separate training script.
- **Reasoning Content Field**: The training data structure explicitly includes a `reasoning_content` field to distinguish thought processes from final responses.

Sources: [dataset/lm_dataset.py:63-64]()

---

## Data Flow and Implementation

### Reasoning Data Structure
The `SFTDataset` handles reasoning data by parsing the `reasoning_content` field within the JSONL entries. If this field is present, the tokenizer's chat template wraps it in the appropriate thinking tags during tokenization.

```mermaid
graph LR
    subgraph "Data Entry (JSONL)"
        Raw["'role': 'assistant',<br/>'reasoning_content': 'Let me think...',<br/>'content': 'The answer is 42.'"]
    end

    subgraph "Processing (SFTDataset)"
        Template["create_chat_prompt()"]
        PostProc["post_processing_chat()"]
    end

    subgraph "Tokenized Output"
        Tokens["...&lt;|im_start|&gt;thought\nLet me think...\n&lt;|im_end|&gt;\n&lt;|im_start|&gt;assistant\nThe answer is 42.&lt;|im_end|&gt;"]
    end

    Raw --> Template
    Template --> PostProc
    PostProc --> Tokens
```
Sources: [dataset/lm_dataset.py:63-64](), [dataset/lm_dataset.py:107-111]()

### Code Entity Space: Data Handling
| Entity | Role | File |
|:---|:---|:---|
| `SFTDataset` | Loads JSONL with `reasoning_content` support and generates loss masks | [dataset/lm_dataset.py:61-122]() |
| `pre_processing_chat` | Injects system prompts and handles multi-turn conversation formatting | [dataset/lm_dataset.py:9-29]() |
| `post_processing_chat` | Randomly removes empty `<think>` tags (based on `empty_think_ratio`) to improve model robustness | [dataset/lm_dataset.py:31-38]() |
| `create_chat_prompt` | Jinja2-based formatter that converts JSON roles into the final string with `<think>` blocks | [dataset/lm_dataset.py:74-89]() |

Sources: [dataset/lm_dataset.py:9-122]()

---

## Training Mechanism

Reasoning models are trained using the standard `train_full_sft.py` script. The primary reasoning logic emerges from the dataset composition and the loss masking strategy that supervises the "Chain of Thought."

### Loss Masking Strategy
MiniMind uses the `generate_labels` function within `SFTDataset` to ensure the model learns both the thinking process and the final answer, while masking out the user's prompt tokens (setting them to `-100`).

```python
def generate_labels(self, input_ids):
    labels = [-100] * len(input_ids)
    i = 0
    while i < len(input_ids):
        # Detect the start of an assistant/thought block (bos_id)
        if input_ids[i:i + len(self.bos_id)] == self.bos_id:
            start = i + len(self.bos_id)
            # Find the end of the response (eos_id)
            end = start
            while end < len(input_ids):
                if input_ids[end:end + len(self.eos_id)] == self.eos_id:
                    break
                end += 1
            for j in range(start, min(end + len(self.eos_id), self.max_length)):
                labels[j] = input_ids[j] # Assign labels for backprop
            i = end + len(self.eos_id) if end < len(input_ids) else len(input_ids)
        else:
            i += 1
    return labels
```
Sources: [dataset/lm_dataset.py:91-107]()

### Adaptive Thinking Toggle
The `open_thinking` mechanism allows the model to bypass the thinking phase if not required. At inference, the `serve_openai_api.py` and `web_demo.py` scripts provide a toggle to inject or omit the thinking prompt via the chat template. During training, `post_processing_chat` simulates this by occasionally stripping thinking tags [dataset/lm_dataset.py:31-38]().

Sources: [dataset/lm_dataset.py:31-38]()

---

## Training Execution

### System Architecture for SFT

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQ["'Explain Quantum Physics'"]
        Reasoning["'Start with wave-particle duality...'"]
        Answer["'Quantum physics is the study...'"]
    end

    subgraph "Code Entity Space"
        DS["SFTDataset (dataset/lm_dataset.py)"]
        Model["MiniMindLM (model/model_minimind.py)"]
        Trainer["train_full_sft.py"]
        Config["MiniMindConfig (model/model_minimind.py)"]
    end

    UserQ & Reasoning & Answer --> DS
    DS --> Trainer
    Config --> Model
    Model --> Trainer
    Trainer -->|"optimizer.step()"| Model
```
Sources: [trainer/train_full_sft.py:33-35](), [trainer/train_full_sft.py:45](), [dataset/lm_dataset.py:61-64]()

### Training Command
To train a reasoning-capable model (Dense 64M) using the integrated pipeline:
```bash
torchrun --nproc_per_node 8 trainer/train_full_sft.py \
    --data_path ./dataset/sft_t2t.jsonl \
    --hidden_size 768 \
    --num_hidden_layers 8 \
    --epochs 2 \
    --batch_size 16 \
    --learning_rate 1e-5 \
    --dtype bfloat16
```
Sources: [trainer/train_full_sft.py:76-100]()

---

## Comparison: MiniMind-2 vs MiniMind-3

| Feature | MiniMind-2 (Distillation) | MiniMind-3 (Integrated) |
|:---|:---|:---|
| **Training Script** | `train_distill_reason.py` (Deprecated) | `train_full_sft.py` [trainer/train_full_sft.py:1]() |
| **Thinking Format** | Hardcoded `<answer>` tags | DeepSeek-R1 `<think>` tags |
| **Toggle** | Not natively supported | `open_thinking` support |
| **Data Source** | Black-box R1 Distillation | Mixed SFT (T2T) datasets |
| **Architecture** | Custom reasoning head (some versions) | Unified Qwen3-compatible architecture |

Sources: [trainer/train_full_sft.py:35-37]()

---

## Inference and Evaluation

Once trained, the reasoning model can be tested using `eval_llm.py`. The model will output structured text that includes the thinking process before the final answer.

### Sample Output Format
```text
<|im_start|>thought
The user wants to know why the sky is blue. I should explain Rayleigh scattering of sunlight by the atmosphere.
<|im_end|>
<|im_start|>assistant
The sky appears blue because of Rayleigh scattering...
<|im_end|>
```

### Deployment Support
The `serve_openai_api.py` script maps the internal `thought` block to the `reasoning_content` field in the OpenAI-compatible API response. This enables third-party UIs (like Open-WebUI) to display a "Thinking..." dropdown natively.

---

# Page: Preference Alignment and Reinforcement Learning

# Preference Alignment and Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/rl-structure.jpg](images/rl-structure.jpg)

</details>



## Purpose and Scope

This page provides a high-level overview of the reinforcement learning (RL) and preference alignment strategies implemented in MiniMind. These methods represent the final stage of the LLM training pipeline, where the model is aligned with human or AI preferences to improve helpfulness, safety, and reasoning capabilities. MiniMind adopts a unified approach to policy optimization, providing native PyTorch implementations for several state-of-the-art algorithms. The project aims to provide a complete training pipeline, including RLHF (DPO) and RLAIF (PPO / GRPO / CISPO), as well as Agentic RL [README.md:87-89]().

This page covers:
- The conceptual "Policy + Advantage - Regularization" framework.
- Comparison of offline (DPO) vs. online (PPO, GRPO) alignment.
- Integration of specialized components like the Rollout Engine and Reward Models.
- Introduction to Agentic RL for tool-use optimization.

For detailed implementation of specific algorithms, see the child pages:
- [Direct Preference Optimization (DPO)](#6.1)
- [Proximal Policy Optimization (PPO)](#6.2)
- [Group Relative Policy Optimization (GRPO)](#6.3)
- [Agentic Reinforcement Learning](#6.4)
- [Rollout Engine](#6.5)
- [Reward Model Integration](#6.6)

Sources: [README.md:34-40](), [README.md:87-97]()

---

## The Unified Policy Optimization Framework

MiniMind treats preference alignment through a unified mathematical lens. Whether using offline contrastive learning or online reinforcement learning, the objective typically balances three components:

1.  **Policy Term**: Maximizes the probability of "good" responses.
2.  **Advantage Term**: Weights the policy update by how much better a response is compared to a baseline.
3.  **Regularization Term**: Prevents the model from collapsing or drifting too far from the original SFT model (usually via KL divergence).

### Comparison of Alignment Paradigms

| Feature | DPO | PPO | GRPO / Agentic RL |
| :--- | :--- | :--- | :--- |
| **Data Type** | Static (Chosen/Rejected pairs) | Dynamic (On-policy rollouts) | Dynamic (Group rollouts) |
| **Model Count** | 2 (Policy + Reference) | 4 (Policy, Ref, Critic, Reward) | 3 (Policy, Ref, Reward) |
| **Complexity** | Low (Offline) | High (Online + Value Network) | Medium (Online, no Critic) |
| **Use Case** | General Preference | Fine-grained Alignment | Reasoning & Tool-use |

Sources: [README.md:87-89](), [README.md:137-138]()

---

## System Architecture: From Code to Alignment

The following diagram illustrates how the codebase entities interact during the reinforcement learning process, bridging the gap between high-level RL concepts and the actual script implementations.

### RL Training Entity Map
```mermaid
graph TD
    subgraph "Data & Environment"
        D_RLAIF["rlaif.jsonl"] -->|"Prompts"| Trainer
        D_AGENT["agent_rl.jsonl"] -->|"Trajectories"| AgentTrainer["train_agent.py"]
    end

    subgraph "Core Training Scripts"
        Trainer["train_ppo.py / train_grpo.py"]
        AgentTrainer
    end

    subgraph "Rollout Infrastructure"
        Trainer -->|"calls"| RE["rollout_engine.py"]
        AgentTrainer -->|"calls"| RE
        RE -->|"TorchRolloutEngine"| GEN["Generation Loop"]
        RE -->|"SGLangRolloutEngine"| API["Remote Inference"]
    end

    subgraph "Evaluation & Scoring"
        GEN -->|"Output Tokens"| RM["Reward Model (LMForRewardModel)"]
        API -->|"Output Tokens"| RM
        RM -->|"get_score()"| ADV["Advantage Calculation"]
        Trainer -->|"calculate_rewards()"| ADV
        AgentTrainer -->|"calculate_rewards()"| ADV
    end

    subgraph "Optimization"
        ADV -->|"Loss Function"| OPT["Optimizer (AdamW)"]
        OPT -->|"Update Weights"| MODEL["MiniMindForCausalLM"]
    end

    style Trainer fill:#f9f9f9,stroke:#333,stroke-width:2px
    style AgentTrainer fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RE fill:#f9f9f9,stroke:#333,stroke-width:2px
```
Sources: [README.md:125-126](), [README.md:137-138]()

---

## Core Components of the Alignment Pipeline

### 1. Rollout Engine
The `RolloutEngine` is a pluggable component that handles the generation of responses (rollouts) during training. It supports local execution via `TorchRolloutEngine` for simplicity and `SGLangRolloutEngine` for high-throughput distributed generation. This decoupling allows for flexible switching of generation backends [README.md:125-126]().
*   For details, see [Rollout Engine](#6.5).

### 2. Reward Models and Rule-Based Scoring
Alignment requires a signal of "goodness." MiniMind supports:
*   **Model-based rewards**: Using `LMForRewardModel` (e.g., InternLM2-1.8B-Reward) to score natural language quality via the `get_score` method.
*   **Rule-based rewards**: Programmatic checks implemented in `calculate_rewards` functions, including formatting checks (e.g., `<think>` tags), repetition penalties, and length bonuses.
*   For details, see [Reward Model Integration](#6.6).

### 3. Direct Preference Optimization (DPO)
DPO is an offline method implemented in `train_dpo.py` that avoids the complexity of RL by optimizing the policy directly on a dataset of preferred and non-preferred pairs. It uses the `dpo_loss` function and a frozen reference model.
*   For details, see [Direct Preference Optimization (DPO)](#6.1).

### 4. Group Relative Policy Optimization (GRPO)
GRPO is an online RL method implemented in `train_grpo.py` that eliminates the need for a Critic (Value) network. Instead, it computes advantages by comparing a group of outputs for the same prompt, significantly reducing GPU memory requirements. This algorithm was added in the 2025-10-24 update [README.md:137]().
*   For details, see [Group Relative Policy Optimization (GRPO)](#6.3).

### 5. Agentic RL
Agentic RL, implemented in `train_agent.py`, extends GRPO to multi-turn interactions. It trains the model to use tools by executing code or API calls in a mock environment and receiving rewards based on the final outcome of the trajectory. This native `Agentic RL` training script was added in the 2026-04-01 update [README.md:124]().
*   For details, see [Agentic Reinforcement Learning](#6.4).

---

## Logic Flow of Online RL (PPO/GRPO/Agentic)

The following diagram maps the logical flow of the online RL trainers to the underlying model components.

### Online RL Sequence Diagram
```mermaid
sequenceDiagram
    participant D as RLAIFDataset / AgentRLDataset
    participant T as Trainer (PPO/GRPO/Agent)
    participant R as RolloutEngine
    participant M as MiniMindForCausalLM
    participant RM as Reward System

    D->>T: Provide Prompts / Trajectories
    T->>R: Request Rollouts (num_generations)
    R->>M: generate() tokens
    M-->>R: Return Sequences
    R-->>T: Return RolloutResult
    T->>RM: calculate_rewards(sequences)
    RM-->>T: Return Reward Scores
    T->>T: Compute Advantage (GAE or Group-Relative)
    T->>M: Backpropagate Policy Loss
    M->>M: Update Weights
```
Sources: [README.md:124-126](), [README.md:137-138]()

---

## Summary of Training Scripts

| Script | Algorithm | Primary Objective | Key Data |
| :--- | :--- | :--- | :--- |
| `train_dpo.py` | DPO | Offline preference learning | `rlaif.jsonl` (simplified DPO dataset added in 2025-10-24 update) [README.md:139]() |
| `train_ppo.py` | PPO | On-policy RL (Actor-Critic) | `rlaif.jsonl` |
| `train_grpo.py` | GRPO | Group-relative RL (No Critic) | `rlaif.jsonl` |
| `train_agent.py` | Agentic RL | Multi-turn Tool-use RL | `agent_rl.jsonl` / `agent_rl_math.jsonl` (default training data updated in 2026-04-01) [README.md:122]() |

Sources: [README.md:120-130](), [README.md:137-143]()

---

# Page: Direct Preference Optimization (DPO)

# Direct Preference Optimization (DPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer/train_dpo.py](trainer/train_dpo.py)

</details>



## Overview

Direct Preference Optimization (DPO) is an off-policy reinforcement learning algorithm implemented in [trainer/train_dpo.py](). It aligns models with human preferences using static preference pairs without requiring an explicit reward model or the complexity of Reinforcement Learning from Human Feedback (RLHF) with PPO.

The implementation in MiniMind loads two instances of the model: a trainable **Policy Model** and a frozen **Reference Model**. It optimizes the policy to maximize the log-likelihood ratio of preferred ("chosen") responses over dispreferred ("rejected") responses, constrained by a KL-divergence penalty controlled by a `beta` parameter.

This training stage typically follows Supervised Fine-Tuning (SFT). For alternative alignment methods, see PPO (page 6.2) or GRPO (page 6.3).

Sources: [trainer/train_dpo.py:1-219]()

---

## System Architecture

### Training Pipeline and Data Flow

The following diagram illustrates the transition from SFT weights to the DPO training process, mapping logical operations to code entities.

```mermaid
graph TD
    SFT_Weight["out/full_sft_*.pth"] -->|"init_model()"| Policy["model: MiniMindForCausalLM<br/>(Trainable)"]
    SFT_Weight -->|"init_model()"| Ref["ref_model: MiniMindForCausalLM<br/>(Frozen/Eval)"]
    
    Data["dataset/dpo.jsonl"] -->|"DPODataset"| Loader["DataLoader"]
    Loader -->|"next(batch)"| Batch["batch: dict"]
    
    Batch -->|"x_chosen, x_rejected"| CatX["torch.cat([x_chosen, x_rejected])"]
    Batch -->|"y_chosen, y_rejected"| CatY["torch.cat([y_chosen, y_rejected])"]
    
    CatX -->|"model(x)"| PolLogits["logits (Policy)"]
    CatX -->|"ref_model(x)"| RefLogits["ref_logits (Reference)"]
    
    PolLogits -->|"logits_to_log_probs()"| PolProbs["policy_log_probs"]
    RefLogits -->|"logits_to_log_probs()"| RefProbs["ref_log_probs"]
    
    PolProbs -->|"dpo_loss()"| FinalLoss["loss = dpo_loss + aux_loss"]
    RefProbs -->|"dpo_loss()"| FinalLoss
    
    FinalLoss -->|"scaler.scale().backward()"| Update["Optimizer.step()"]
    Update --> Policy
```

Sources: [trainer/train_dpo.py:59-84](), [trainer/train_dpo.py:175-182]()

---

## Dataset and Masking

### DPODataset Implementation
The `DPODataset` class handles the loading of preference pairs where each entry contains a prompt with both a "chosen" and "rejected" completion.

- **`__init__`**: Loads JSONL data and filters by length [dataset/lm_dataset.py:122-138]().
- **`__getitem__`**: Formats the conversation using the chat template and generates loss masks [dataset/lm_dataset.py:140-178]().

Sources: [dataset/lm_dataset.py:122-178]()

### Loss Masking Strategy
MiniMind uses a binary mask to ensure the DPO loss is only calculated on the assistant's response tokens, ignoring the user's prompt tokens. This is handled by the `generate_loss_mask` utility during dataset iteration.

```mermaid
graph LR
    Tokens["Input Tokens:<br/>... assistant Q ... A ..."] --> Find["Find '<|im_start|>assistant'"]
    Find --> Start["Start Index"]
    Start --> FindEnd["Find '<|im_end|>'"]
    FindEnd --> End["End Index"]
    End --> Mask["mask[Start+1 : End] = 1"]
```

Sources: [dataset/lm_dataset.py:34-54](), [dataset/lm_dataset.py:165-170]()

---

## Technical Implementation

### Log Probability Calculation
The utility `logits_to_log_probs` extracts the log probability of the actual ground-truth tokens from the model's vocabulary distribution using `torch.gather`.

```python
def logits_to_log_probs(logits, labels):
    # [batch, seq_len, vocab_size] -> [batch, seq_len, vocab_size]
    log_probs = F.log_softmax(logits, dim=2)
    # Extract probs for specific labels: [batch, seq_len]
    log_probs_per_token = torch.gather(log_probs, dim=2, index=labels.unsqueeze(2)).squeeze(-1)
    return log_probs_per_token
```
Sources: [trainer/train_dpo.py:25-31]()

### DPO Loss Formulation
The `dpo_loss` function implements the core algorithm, which calculates the difference in log-ratios between the policy and reference models. It uses the `logsigmoid` of the difference to optimize the preference margin.

| Step | Operation | Code Reference |
|:---|:---|:---|
| 1 | Apply mask to log probs | [trainer/train_dpo.py:36-37]() |
| 2 | Split batch into Chosen/Rejected | [trainer/train_dpo.py:40-44]() |
| 3 | Compute Policy log-ratio | `pi_logratios = chosen_policy_log_probs - reject_policy_log_probs` [trainer/train_dpo.py:46]() |
| 4 | Compute Reference log-ratio | `ref_logratios = chosen_ref_log_probs - reject_ref_log_probs` [trainer/train_dpo.py:47]() |
| 5 | Apply Sigmoid and Beta | `-F.logsigmoid(beta * logits)` where `logits = pi_logratios - ref_logratios` [trainer/train_dpo.py:48-49]() |

Sources: [trainer/train_dpo.py:34-50]()

---

## Training Configuration

### Reference Model Freezing
During training, the `ref_model` is kept in evaluation mode and wrapped in `torch.no_grad()` to ensure its parameters remain static, serving as the KL-divergence anchor.

Sources: [trainer/train_dpo.py:74-76](), [trainer/train_dpo.py:182]()

### Key Parameters
DPO is sensitive to hyperparameters, particularly the learning rate and the KL penalty coefficient (`beta`).

| Parameter | Default | Purpose |
|:---|:---|:---|
| `beta` | `0.1` | Controls the strength of the KL penalty against the reference model [trainer/train_dpo.py:53](). |
| `learning_rate`| `4e-8` | Initial learning rate. Recommended to be very low (≤ 5e-8) to avoid catastrophic forgetting [trainer/train_dpo.py:128](). |
| `accumulation_steps` | `1` | Used to simulate larger batches [trainer/train_dpo.py:132](). |
| `grad_clip` | `1.0` | Prevents exploding gradients [trainer/train_dpo.py:133](). |

Sources: [trainer/train_dpo.py:124-142]()

### Multi-GPU Execution
DPO utilizes `DistributedDataParallel` (DDP) for training across multiple GPUs. The `init_distributed_mode` utility sets up the NCCL backend and ensures proper model wrapping.

```bash
# Example launch command for 4 GPUs
torchrun --nproc_per_node 4 train_dpo.py --batch_size 2 --learning_rate 2e-8
```
Sources: [trainer/train_dpo.py:170](), [trainer/trainer_utils.py:18-42]()

---

## Advantages over PPO

The MiniMind implementation of DPO offers several advantages over the PPO implementation:

1.  **Reduced Memory Footprint**: DPO requires only 2 models (Policy and Reference), whereas PPO requires 4 (Actor, Critic, Reference, and Reward Model).
2.  **Stability**: DPO is a stable supervised learning objective, avoiding the instabilities of actor-critic RL (e.g., advantage estimation noise or moving reward targets).
3.  **Simplicity**: No need for an online rollout engine or complex buffer management for trajectories.
4.  **Off-policy**: Can be trained on pre-collected static datasets, making it easier to iterate on data quality without requiring a live reward model during the optimization loop.

Sources: [trainer/train_dpo.py:57-122]()

---

# Page: Proximal Policy Optimization (PPO)

# Proximal Policy Optimization (PPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/ppo_loss.jpg](images/ppo_loss.jpg)
- [trainer/train_ppo.py](trainer/train_ppo.py)

</details>



## Purpose and Scope

This document details the **Proximal Policy Optimization (PPO)** implementation within the MiniMind framework, specifically focusing on the `train_ppo.py` pipeline. PPO is an on-policy reinforcement learning algorithm used for aligning language models with human preferences or AI feedback (RLAIF).

The implementation in MiniMind follows a standard Actor-Critic paradigm but is optimized for Large Language Models (LLMs) with minimal abstractions, supporting both standard chat alignment and reasoning-specific reward shaping.

---

## Architecture and Memory Management

PPO training involves managing four distinct model states to calculate the policy updates and stability penalties.

### The Four-Model Setup
1.  **Actor Model**: The active policy being trained (`actor_model`). It generates responses and is updated via the PPO clipped objective [trainer/train_ppo.py:339-341]().
2.  **Critic Model**: A value function network (`critic_model`) that estimates the expected return for each token. It uses a custom `value_head` [trainer/train_ppo.py:37-49]().
3.  **Reference Model**: A frozen copy of the initial SFT model (`ref_model`). Used to calculate KL divergence to prevent the Actor from diverging too far from the base model's distribution [trainer/train_ppo.py:135]().
4.  **Reward Model**: An external model (`reward_model`) used to provide scalar scores for the generated completions [trainer/train_ppo.py:52-76]().

### Critic Model Implementation
The `CriticModel` inherits from `MiniMindForCausalLM` but replaces the standard language modeling head with a linear `value_head` that outputs a single scalar per token [trainer/train_ppo.py:37-41]().

```mermaid
graph TD
    subgraph "CriticModel Architecture"
        A["input_ids"] --> B["MiniMind Model (Backbone)"]
        B --> C["RMSNorm"]
        C --> D["value_head (Linear: hidden_size -> 1)"]
        D --> E["Scalar Value Estimate (V)"]
    end
```
**Sources:** [trainer/train_ppo.py:37-49]()

---

## Data Flow and Training Loop

The training process is divided into a **Rollout Phase** (sampling from the environment) and an **Optimization Phase** (updating parameters).

### 1. Rollout Phase
The `RolloutEngine` generates completions from the current `actor_model`. For each token in the completion, the engine provides the `old_resp_logp` (log-probabilities) [trainer/train_ppo.py:89-100]().

### 2. Reward Calculation and GAE
The `calculate_rewards` function combines multiple signals:
- **Length Reward**: Bonuses for responses within a target length range [trainer/train_ppo.py:62]().
- **Reasoning Reward**: Bonuses for correctly formatted `<think>` blocks and content length within them [trainer/train_ppo.py:63-66]().
- **Repetition Penalty**: N-gram based penalty via `rep_penalty` [trainer/train_ppo.py:30-33](), [trainer/train_ppo.py:68]().
- **Model Score**: Scalar preference score from the external Reward Model [trainer/train_ppo.py:70-74]().

**Generalized Advantage Estimation (GAE)** is then computed using the scalar rewards and the Critic's value estimates to determine the `advantages` [trainer/train_ppo.py:140-150]().

### 3. Optimization Phase
The Actor is updated using the clipped surrogate objective, while the Critic is updated to minimize the Mean Squared Error (MSE) between predicted values and the actual returns (advantages + values) [trainer/train_ppo.py:156-163]().

### Code-to-System Mapping
The following diagram maps the PPO mathematical components to the specific code entities in `train_ppo.py`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        P["Policy"] 
        V["Value Function"]
        A["Advantage"]
        R["Reward"]
    end

    subgraph "Code Entity Space"
        P --> Actor["actor_model (MiniMindForCausalLM)"]
        V --> Critic["critic_model (CriticModel)"]
        A --> GAE["lastgaelam / advantages"]
        R --> Calc["calculate_rewards()"]
    end

    Actor -- "rollout()" --> RO["rollout_result"]
    Calc -- "rep_penalty()" --> R
    GAE -- "ppo_train_epoch()" --> Actor
    GAE -- "ppo_train_epoch()" --> Critic
```
**Sources:** [trainer/train_ppo.py:37-49](), [trainer/train_ppo.py:52-76](), [trainer/train_ppo.py:79-150]()

---

## Technical Details

### KL Early Stopping
To maintain stability, the trainer calculates the KL divergence between the Actor and the Reference model. If the average KL exceeds a predefined threshold (e.g., `kl_threshold`), the training step can be terminated early to prevent policy collapse [trainer/train_ppo.py:167-170]().

### Memory Optimization
During the rollout and advantage calculation phase, gradients are disabled using `with torch.no_grad()` to save VRAM [trainer/train_ppo.py:130](). Mixed precision training is managed via `autocast_ctx` [trainer/train_ppo.py:135]().

### Training Control Parameters

| Parameter | Default | Description | Source |
|:---|:---|:---|:---|
| `gamma` | 0.99 | Discount factor for future rewards | [trainer/train_ppo.py:254]() |
| `lam` | 0.95 | GAE lambda for variance reduction | [trainer/train_ppo.py:255]() |
| `clip_epsilon` | 0.2 | PPO clipping range | [trainer/train_ppo.py:256]() |
| `kl_coef` | 0.01 | Penalty for drifting from Ref model | [trainer/train_ppo.py:257]() |
| `vf_coef` | 0.5 | Weight of value loss in total loss | [trainer/train_ppo.py:258]() |

### System Data Flow

```mermaid
sequenceDiagram
    participant D as RLAIFDataset
    participant RE as RolloutEngine
    participant A as Actor (Policy)
    participant C as Critic (Value)
    participant RM as Reward Model
    participant RF as Reference Model

    D->>RE: Provide Prompts
    RE->>A: Generate Completions
    A-->>RE: Return Log-Probs & IDs
    RE->>RM: Get Reward Scores
    RE->>RF: Get Reference Log-Probs
    RE->>C: Get Value Estimates
    Note over RE, C: Compute GAE Advantages
    RE->>A: Update via Clipped Objective
    RE->>C: Update via MSE Value Loss
```

**Sources:**
- [trainer/train_ppo.py]()
- [trainer/rollout_engine.py]()
- [dataset/lm_dataset.py]()
- [trainer/trainer_utils.py]()

---

# Page: Group Relative Policy Optimization (GRPO)

# Group Relative Policy Optimization (GRPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/grpo_loss.jpg](images/grpo_loss.jpg)
- [trainer/train_grpo.py](trainer/train_grpo.py)

</details>



## Purpose and Scope

This document describes the Group Relative Policy Optimization (GRPO) training method implemented in MiniMind. GRPO is an on-policy Reinforcement Learning from AI Feedback (RLAIF) algorithm that eliminates the critic network by using group-relative advantage estimation across multiple samples.

GRPO was introduced in the DeepSeekMath paper and has become a core alignment strategy for reasoning models. The core innovation is "group relative value estimation": for each prompt, the model generates $G$ responses, uses their mean reward as a baseline, and normalizes advantages within each group. This approach avoids the complexity and memory overhead of training a separate critic network while maintaining stable policy updates.

Sources: [trainer/train_grpo.py:1-29]()

---

## Algorithm and Objective

GRPO optimizes a surrogate objective that combines importance sampling with a group-relative advantage and a KL divergence penalty. MiniMind implements a variant called **CISPO** (Clipped Importance Sampling Policy Optimization) alongside the standard clipped objective.

### Objective Function
The loss is calculated at [trainer/train_grpo.py:134-141]():

1.  **Standard GRPO (Clipped)**: Similar to PPO, it clips the probability ratio $\frac{\pi_{\theta}}{\pi_{old}}$ within $[1-\epsilon, 1+\epsilon]$ to prevent excessively large updates [trainer/train_grpo.py:140-141]().
2.  **CISPO Variant**: Uses a simplified clipping on the importance sampling ratio itself: `clamped_ratio = torch.clamp(ratio, max=args.epsilon_high).detach()` [trainer/train_grpo.py:136-137]().

The final token-level loss is:
$$\mathcal{L} = - \left( \min(\text{ratio} \cdot A, \text{clipped\_ratio} \cdot A) - \beta \cdot \text{KL} \right)$$

| Component | Implementation | Role |
| :--- | :--- | :--- |
| **Advantage ($A$)** | `(rewards - mean_r) / (std_r + 1e-4)` | Relative quality of a response within its group [trainer/train_grpo.py:124](). |
| **KL Penalty** | `exp(kl_div) - kl_div - 1` | Prevents the policy from drifting too far from the reference model [trainer/train_grpo.py:133](). |
| **Group Size ($G$)** | `args.num_generations` | Number of samples per prompt used to calculate $\mu$ and $\sigma$ [trainer/train_grpo.py:121-123](). |

Sources: [trainer/train_grpo.py:121-141]()

---

## System Architecture

The GRPO trainer coordinates three model states and a rollout engine to perform on-policy updates.

### GRPO Entity Map
The following diagram bridges the logical RL components to the specific classes and functions in the `minimind` codebase.

```mermaid
graph TD
    subgraph "Logic Space"
        Policy["Policy (Actor)"]
        Ref["Reference Model"]
        RM["Reward Model"]
        Rollout["Rollout Engine"]
    end

    subgraph "Code Entity Space (trainer/train_grpo.py)"
        M_Model["model (MiniMindForCausalLM)"]
        M_Ref["ref_model (MiniMindForCausalLM)"]
        M_RM["reward_model (LMForRewardModel)"]
        M_RE["rollout_engine (RolloutEngine)"]
        
        M_Loop["grpo_train_epoch()"]
        M_RewFunc["calculate_rewards()"]
    end

    Policy --- M_Model
    Ref --- M_Ref
    RM --- M_RM
    Rollout --- M_RE
    
    M_Loop --> M_RE
    M_RE -- "generates" --> Completions["rollout_result.completions"]
    Completions --> M_RewFunc
    M_RewFunc --> M_RM
```

**Key Code Entities:**
- **Policy Model**: `MiniMindForCausalLM` [model/model_minimind.py:293]() wrapped in `DistributedDataParallel` [trainer/train_grpo.py:19](), [trainer/train_grpo.py:255]().
- **Reference Model**: A frozen copy of the policy used for KL regularization [trainer/train_grpo.py:257-258]().
- **Reward Model**: `LMForRewardModel` (typically InternLM2-1.8B-Reward) [trainer/trainer_utils.py:117](), [trainer/train_grpo.py:259-261]().
- **Rollout Engine**: `create_rollout_engine` generates completions using either native PyTorch or high-throughput SGLang [trainer/rollout_engine.py:224](), [trainer/train_grpo.py:80]().

Sources: [trainer/train_grpo.py:18-25](), [trainer/train_grpo.py:255-263](), [trainer/trainer_utils.py:117](), [model/model_minimind.py:293]()

---

## Reward Calculation Logic

The `calculate_rewards` function computes a composite score for each generated response. Unlike standard RLHF which relies solely on a Reward Model (RM), MiniMind's GRPO uses a "Rule + Model" approach to encourage specific behaviors like "Thinking".

### Reward Components
The total reward for a response is the sum of several components defined in [trainer/train_grpo.py:37-68]():

| Reward Type | Implementation | Logic |
| :--- | :--- | :--- |
| **Length Penalty** | [trainer/train_grpo.py:54]() | `+0.5` if length is between 20-800 tokens, else `-0.5`. |
| **Thinking Format** | [trainer/train_grpo.py:55-58]() | `+1.0` for valid `</think>` tags; `+0.25` for single tag pair; `-0.25` for malformed tags. |
| **Repetition Penalty**| [trainer/train_grpo.py:60]() | Uses `rep_penalty()` to penalize n-gram repetition (default n=3) [trainer/train_grpo.py:31-34](). |
| **Reward Model** | [trainer/train_grpo.py:62-66]() | `reward_model.get_score()` provides the semantic alignment score. |

### Reward Data Flow

```mermaid
graph LR
    Response["Response Text"] --> ThinkCheck{"Has &lt;/think&gt;?"}
    ThinkCheck -- "Yes" --> Split["Split into 'Thinking' & 'Answer'"]
    ThinkCheck -- "No" --> FullText["Answer = Full Text"]
    
    Split --> ThinkReward["Thinking Reward (+1.0)"]
    Split --> AnsReward["Answer Reward"]
    FullText --> AnsReward
    
    AnsReward --> RepPenalty["rep_penalty()"]
    AnsReward --> RM_Score["reward_model.get_score()"]
    
    ThinkReward --> Sum["Total Reward"]
    RepPenalty --> Sum
    RM_Score --> Sum
```

Sources: [trainer/train_grpo.py:31-68]()

---

## Implementation Details

### Advantage Normalization
The core of GRPO is the elimination of the Critic network. Instead of estimating $V(s)$, it calculates advantages relative to the group [trainer/train_grpo.py:121-124]():

```python
grouped_rewards = rewards.view(-1, args.num_generations)
mean_r = grouped_rewards.mean(dim=1).repeat_interleave(args.num_generations)
std_r = grouped_rewards.std(dim=1, unbiased=False).repeat_interleave(args.num_generations)
advantages = (rewards - mean_r) / (std_r + 1e-4)
```

### Completion Masking
To ensure the model only learns from the generated response (and not the prompt or padding), a `completion_mask` is generated at [trainer/train_grpo.py:126-130](). It identifies the `eos_token_id` and masks out all tokens following it.

### Training Loop (grpo_train_epoch)
The training process follows these steps per batch [trainer/train_grpo.py:71-152]():
1.  **Rollout**: The `rollout_engine` generates `num_generations` completions for each prompt in the batch [trainer/train_grpo.py:80-86]().
2.  **Log Probabilities**: Calculate log-probs for the current policy and the frozen reference model [trainer/train_grpo.py:101-104]().
3.  **Rewards**: Compute composite rewards using `calculate_rewards` [trainer/train_grpo.py:95]().
4.  **Advantage**: Normalize rewards across the group [trainer/train_grpo.py:121-124]().
5.  **Optimization**: Compute the GRPO/CISPO loss and update parameters [trainer/train_grpo.py:135-152]().

Sources: [trainer/train_grpo.py:71-152]()

---

## Training Configuration

GRPO requires specific hyperparameters to balance exploration and stability.

| Parameter | Default | File Reference |
| :--- | :--- | :--- |
| `num_generations` | 8 | [trainer/train_grpo.py:218]() |
| `beta` (KL weight) | 0.02 | [trainer/train_grpo.py:219]() |
| `epsilon` (PPO Clip) | 0.2 | [trainer/train_grpo.py:221]() |
| `loss_type` | "grpo" | [trainer/train_grpo.py:223]() (Options: "grpo", "cispo") |
| `learning_rate` | 1e-6 | [trainer/train_grpo.py:214]() |

**Memory Efficiency**: By removing the Critic model, GRPO significantly reduces VRAM usage compared to PPO. In MiniMind, this allows for training with larger `num_generations` or larger batch sizes on consumer hardware.

Sources: [trainer/train_grpo.py:203-229]()

---

# Page: Agentic Reinforcement Learning

# Agentic Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/agent_rl_loss.jpg](images/agent_rl_loss.jpg)
- [trainer/train_agent.py](trainer/train_agent.py)

</details>



Agentic Reinforcement Learning (Agentic RL) in MiniMind is a specialized training pipeline designed to enhance a model's ability to use tools effectively through multi-turn interactions. Unlike standard SFT, which relies on static demonstrations, Agentic RL uses reinforcement learning to optimize the model's decision-making process during tool invocation, parameter selection, and result synthesis.

## Overview and Purpose

The Agentic RL pipeline, implemented in `train_agent.py`, focuses on the "Act-Observe-Reason" loop. It trains the model to:
1.  **Generate Tool Calls**: Correctly format `<tool_call>` tags with valid JSON arguments.
2.  **Process Observations**: Incorporate `<tool_response>` data into the conversation context.
3.  **Iterative Reasoning**: Determine if further tool calls are needed or if the final answer can be formulated.

The system utilizes a variant of **Group Relative Policy Optimization (GRPO)** or **Clipped Importance Sampling Policy Optimization (CISPO)** to optimize trajectories based on delayed rewards calculated at the end of the interaction.

Sources: [trainer/train_agent.py:1-30](), [trainer/train_agent.py:97-107]()

---

## The Agentic Environment

MiniMind implements a mock tool environment to facilitate training without external API dependencies.

### Mock Tool Definitions
The system defines a set of standard tools in the `TOOLS` list, covering math, weather, unit conversion, time, exchange rates, and translation.

| Tool Name | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `calculate_math` | Expression evaluation | `expression` |
| `unit_converter` | Unit conversion | `value`, `from_unit`, `to_unit` |
| `get_current_weather` | Weather lookup | `location` |
| `get_current_time` | Timezone retrieval | `timezone` |
| `get_exchange_rate` | Currency conversion | `from_currency`, `to_currency` |
| `translate_text` | Text translation | `text`, `target_language` |

Sources: [trainer/train_agent.py:40-47]()

### Mock Data and Execution
The `MOCK_RESULTS` dictionary maps tool names to lambda functions that simulate their execution using predefined `WEATHER_DATA`, `TIME_DATA`, `EXCHANGE_DATA`, `TRANSLATE_DATA`, and `UNIT_DATA`. The `CHECK_ARGS` dictionary contains lambda functions for validating tool arguments. The `execute_tool` function performs the actual mock execution.

Sources: [trainer/train_agent.py:49-53](), [trainer/train_agent.py:56-63](), [trainer/train_agent.py:66-73](), [trainer/train_agent.py:83-90]()

---

## Data Flow and Trajectory Generation

Agentic RL operates on trajectories generated through multi-turn rollouts.

### Multi-Turn Rollout Process
The `rollout_single` function manages the interaction between the LLM and the mock environment.

1.  **Prompting**: The conversation is formatted using the chat template with tool definitions via `tokenizer.apply_chat_template` [trainer/train_agent.py:102](). The `open_thinking` flag, randomly set based on `thinking_ratio`, controls whether the model is encouraged to output internal reasoning.
2.  **Generation**: The `rollout_engine.rollout` generates a response [trainer/train_agent.py:106-112]().
3.  **Parsing**: `parse_tool_calls` extracts JSON from `<tool_call>` tags using regex [trainer/train_agent.py:76-81]().
4.  **Execution**: `execute_tool` runs the parsed calls against the mock data [trainer/train_agent.py:120]().
5.  **Feedback Loop**: The tool output is wrapped in `<tool_response>` and appended to the `messages` history for the next turn [trainer/train_agent.py:122-123]().

### Trajectory Mapping
The following diagram illustrates how the natural language interaction maps to code entities during a single rollout turn.

**Diagram: Agentic Rollout Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQ["User: What is the weather in Beijing?"]
        ModelTC["Model: <tool_call>... Beijing ...</tool_call>"]
        EnvResp["Environment: 28°C, Sunny"]
        ModelFinal["Model: The weather in Beijing is 28°C and sunny."]
    end

    subgraph "Code Entity Space (train_agent.py)"
        AgentRLDataset["AgentRLDataset"] -- "provides initial messages" --> UserQ
        rollout_single["rollout_single()"] -- "calls" --> tokenizer_apply_chat_template["tokenizer.apply_chat_template()"]
        tokenizer_apply_chat_template -- "formats prompt" --> input_ids["input_ids (Tensor)"]
        input_ids -- "fed to" --> rollout_engine_rollout["rollout_engine.rollout()"]
        rollout_engine_rollout -- "generates completion" --> ModelTC
        ModelTC -- "parsed by" --> parse_tool_calls["parse_tool_calls()"]
        parse_tool_calls -- "extracts" --> JSONArgs["JSON Arguments"]
        JSONArgs -- "executed by" --> execute_tool["execute_tool()"]
        execute_tool -- "uses mock data" --> MOCK_RESULTS["MOCK_RESULTS"]
        MOCK_RESULTS -- "returns" --> EnvResp
        EnvResp -- "appended to" --> messages_list["messages list"]
        messages_list -- "updates context for next turn" --> rollout_single
    end

    UserQ --> rollout_single
    ModelTC --> parse_tool_calls
    JSONArgs --> execute_tool
    EnvResp --> rollout_single
```
Sources: [trainer/train_agent.py:77-81](), [trainer/train_agent.py:98-131](), [dataset/lm_dataset.py:161-175](), [trainer/train_agent.py:56-63]()

---

## Training Pipeline and Optimization

### Reward Calculation
Rewards in Agentic RL are delayed and trajectory-based. The `calculate_rewards` function computes a score for the entire interaction:
*   **Format Reward**: Penalties for invalid JSON or missing tool tags.
*   **Execution Reward**: Points for calling the correct tool with valid parameters (verified via `CHECK_ARGS`).
*   **Accuracy Reward**: If the final answer matches the ground truth (`gt`) provided by `AgentRLDataset`.
*   **Repetition Penalty**: Uses `rep_penalty` to discourage the model from repeating the same tool call or text [trainer/train_agent.py:34-37]().

Sources: [trainer/train_agent.py:34-37](), [trainer/train_agent.py:67-74](), [trainer/train_agent.py:169-186]()

### GRPO/CISPO Optimization
MiniMind uses a group-relative approach where multiple trajectories (generations) are sampled for each prompt.

1.  **Advantage Estimation**: Advantages are calculated by normalizing rewards within the group (subtracting the mean and dividing by the standard deviation) [trainer/train_agent.py:216-236]().
2.  **Policy Loss**: The `cispo_loss` (or GRPO loss) uses the ratio of current log-probabilities to rollout log-probabilities, clipped to prevent excessive updates [trainer/train_agent.py:384-411]().
3.  **KL Divergence**: A penalty term ensures the model does not drift too far from the reference model [trainer/train_agent.py:398]().

**Diagram: Training Optimization Flow**
```mermaid
graph LR
    subgraph "Optimization Loop"
        Dataset["AgentRLDataset"] --> Rollout["rollout_single()"]
        Rollout --> Group["Group of Trajectories"]
        Group --> RewardFunc["calculate_rewards()"]
        RewardFunc --> Adv["Advantage Normalization"]
        Adv --> Loss["cispo_loss()"]
        Loss --> Optimizer["AdamW Optimizer"]
        Optimizer --> Model["MiniMindForCausalLM"]
    end

    subgraph "Loss Components"
        cispo_loss["cispo_loss()"]
        KL["KL Divergence"]
        Aux["MoE Aux Loss"]
    end

    Loss --- cispo_loss
    Loss --- KL
    Loss --- Aux
```
Sources: [trainer/train_agent.py:193-206](), [trainer/train_agent.py:216-236](), [trainer/train_agent.py:384-411]()

---

## Implementation Details

### Key Classes and Functions

| Entity | Location | Description |
| :--- | :--- | :--- |
| `AgentRLDataset` | `dataset/lm_dataset.py` | Loads prompts and ground-truth answers for agent training. |
| `rollout_single` | `trainer/train_agent.py` | Handles the stateful multi-turn loop of tool calling. |
| `compute_per_token_logps` | `trainer/rollout_engine.py` | Calculates log-probabilities for generated trajectories. |
| `execute_tool` | `trainer/train_agent.py` | Interfaces the model with the `MOCK_RESULTS` environment. |
| `cispo_loss` | `trainer/train_agent.py` | Implements the Clipped Importance Sampling objective. |

### Training Configuration
The pipeline supports typical RL parameters:
*   `num_generations`: Number of samples per prompt (default 4-8).
*   `max_turns`: Maximum tool-use iterations (default 3) [trainer/train_agent.py:92]().
*   `thinking_ratio`: Probability of enabling the `<think>` block for reasoning before acting [trainer/train_agent.py:100]().

Sources: [trainer/train_agent.py:98-106](), [trainer/train_agent.py:466-476](), [dataset/lm_dataset.py:161-165]()

---

# Page: Rollout Engine

# Rollout Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer/rollout_engine.py](trainer/rollout_engine.py)

</details>



The Rollout Engine is a pluggable component designed to decouple the generation of model responses (rollouts) from the reinforcement learning optimization logic. In MiniMind, this engine supports both native PyTorch generation for simplicity and SGLang-based generation for high-throughput training scenarios [trainer/rollout_engine.py:1-4]().

## Rollout Infrastructure

The system defines a standardized interface for rollout operations, allowing different backends to be swapped without modifying the core RL trainers like PPO, GRPO, or Agentic RL.

### RolloutResult Dataclass
Every rollout operation returns a `RolloutResult` object, which encapsulates all data necessary for calculating rewards and advantages [trainer/rollout_engine.py:40-41]().
- `output_ids`: The full sequence containing both prompt and generated response [trainer/rollout_engine.py:42-42]().
- `completion_ids`: The generated response tokens only [trainer/rollout_engine.py:43-43]().
- `per_token_logps`: The log probabilities for each generated token [trainer/rollout_engine.py:44-44]().
- `completions`: The decoded string representation of the responses [trainer/rollout_engine.py:45-45]().
- `prompt_lens`: A tensor recording the length of each prompt [trainer/rollout_engine.py:46-46]().
- `completion_mask`: A binary mask identifying valid (non-padding) tokens in the completion [trainer/rollout_engine.py:47-47]().

### RolloutEngine Abstract Base Class
The `RolloutEngine` defines the contract for all rollout implementations [trainer/rollout_engine.py:51-52]().
- `rollout(...)`: Generates completions based on input prompt IDs [trainer/rollout_engine.py:55-56]().
- `update_policy(...)`: Synchronizes the engine's internal model with the latest weights from the training process [trainer/rollout_engine.py:59-60]().

### Utility: compute_per_token_logps
This utility function calculates the log probability of each token in a sequence relative to the model's vocabulary distribution [trainer/rollout_engine.py:24-36](). It is used by the `TorchRolloutEngine` to attach probability metadata to generated sequences [trainer/rollout_engine.py:88-88]() and by RL trainers to verify probabilities of the current policy.

Sources: [trainer/rollout_engine.py:24-60]()

## Engine Implementations

MiniMind provides two concrete implementations of the rollout engine.

### TorchRolloutEngine
The `TorchRolloutEngine` uses the native `model.generate()` method from the `MiniMindForCausalLM` class [trainer/rollout_engine.py:64-75](). It is suitable for single-node training and debugging.
- **Generation**: It performs sampling-based generation with support for `temperature` and `max_new_tokens` [trainer/rollout_engine.py:76-84]().
- **Metadata**: After generation, it uses `compute_per_token_logps` to calculate the log probabilities of the generated tokens [trainer/rollout_engine.py:88-88]().
- **Sync**: `update_policy` updates the reference to the policy model being trained [trainer/rollout_engine.py:94-95]().

### SGLangRolloutEngine
The `SGLangRolloutEngine` interacts with an external `sglang` server via HTTP [trainer/rollout_engine.py:99-105](). This is preferred for high-throughput RL training as `sglang` provides optimized continuous batching [trainer/rollout_engine.py:1-4]().
- **Request**: It strips padding from `prompt_ids` and sends a JSON payload to the `/generate` endpoint [trainer/rollout_engine.py:108-125]().
- **Response Parsing**: It extracts `output_ids` and `output_token_logprobs` from the server response [trainer/rollout_engine.py:132-155]().
- **Policy Sync**: To synchronize with `sglang`, it saves the current model to a shared checkpoint path and triggers a server reload via the `/update_weights` endpoint.

### Rollout Factory
The `create_rollout_engine` function acts as a factory, instantiating the appropriate engine based on the `use_sglang` flag provided in the training arguments.

Sources: [trainer/rollout_engine.py:64-155]()

## Integration in RL Pipelines

The Rollout Engine is a central component in PPO, GRPO, and Agentic RL training loops.

### PPO and GRPO Integration
In `ppo_train_epoch` and `grpo_train_epoch`, the engine generates completions for each prompt in the batch. These completions are then used for reward calculation and advantage estimation.

### Agentic RL Integration
In `train_agent.py`, the rollout engine is used within a multi-turn loop (`rollout_single`) to simulate agent trajectories. It generates tool calls, which are then parsed and executed in a mock environment before the engine generates the next turn.

### Data Flow Diagram: RL Training with Rollout Engine

```mermaid
graph TD
    subgraph "Training Loop (train_ppo.py / train_grpo.py / train_agent.py)"
        [DataLoader] --> |"prompt_ids"| RE["RolloutEngine (rollout)"]
        RE --> |"RolloutResult"| RM["calculate_rewards"]
        RE --> |"per_token_logps"| LOSS["Policy Loss Calculation"]
        RM --> |"rewards"| ADV["Advantage Estimation"]
        ADV --> LOSS
        LOSS --> |"optimizer.step()"| MODEL["Policy Model"]
        MODEL --> |"update_policy()"| RE
    end

    subgraph "Rollout Engine Implementations"
        RE -.-> |"Option A"| TRE["TorchRolloutEngine"]
        RE -.-> |"Option B"| SRE["SGLangRolloutEngine"]
        TRE --> |"model.generate()"| MM["MiniMindForCausalLM"]
        SRE --> |"HTTP POST"| SGL["sglang Server"]
    end
```
Sources: [trainer/rollout_engine.py:64-155]()

## Code Entity Mapping

The following diagram maps the logical rollout process to specific classes and functions in the codebase.

```mermaid
classDiagram
    class RolloutEngine {
        <<abstract>>
        +rollout(prompt_ids, attention_mask, num_generations) RolloutResult
        +update_policy(model)
    }
    class TorchRolloutEngine {
        +policy_model: nn.Module
        +rollout()
    }
    class SGLangRolloutEngine {
        +base_url: str
        +rollout()
        +update_policy()
    }
    class RolloutResult {
        +output_ids: Tensor
        +completion_ids: Tensor
        +per_token_logps: Tensor
        +completions: List[str]
    }
    
    RolloutEngine <|-- TorchRolloutEngine
    RolloutEngine <|-- SGLangRolloutEngine
    RolloutEngine ..> RolloutResult : produces
    
    class PPO_Trainer {
        +ppo_train_epoch()
    }
    class Agent_Trainer {
        +rollout_single()
    }
    
    PPO_Trainer --> RolloutEngine : calls
    Agent_Trainer --> RolloutEngine : calls
```
Sources: [trainer/rollout_engine.py:41-100]()

---

# Page: Reward Model Integration

# Reward Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer/train_ppo.py](trainer/train_ppo.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



This page documents how external reward models are loaded, configured, and integrated into the MiniMind training pipeline. Reward models provide scalar feedback signals that guide reinforcement learning algorithms toward desired behaviors. This integration is used across multiple RL training methods including PPO, GRPO, and Agentic RL.

For information about the specific RL algorithms that use reward models, see [Proximal Policy Optimization (PPO)](#6.2), [Group Relative Policy Optimization (GRPO)](#6.3), and [Agentic Reinforcement Learning](#6.4).

## Overview

The reward model integration system provides a unified interface for scoring model-generated responses during reinforcement learning. The core component is the `LMForRewardModel` wrapper class, which standardizes interaction with external models like `InternLM2-1.8B-Reward`.

**Sources:** [trainer/trainer_utils.py:160-177](), [trainer/train_ppo.py:52-76]()

## Reward Model Architecture

MiniMind utilizes a dedicated utility class, `LMForRewardModel`, to manage the external reward model's lifecycle and scoring logic.

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual scoring flow with the specific code entities in the `trainer/trainer_utils.py` file.

```mermaid
graph TB
    subgraph "LMForRewardModel [trainer/trainer_utils.py]"
        Init["__init__(model_path, device, dtype)"]
        GetScore["get_score(messages, response)"]
        
        AutoModel["AutoModel.from_pretrained()<br/>trust_remote_code=True"]
        AutoTokenizer["AutoTokenizer.from_pretrained()"]
        
        ModelObj["self.model<br/>.eval() mode"]
        TokenizerObj["self.tokenizer"]
    end
    
    subgraph "Scoring Flow [get_score]"
        History["Format history_text<br/>role: content"]
        Context["Build message_context<br/>history + last_query"]
        EvalMsg["Construct eval_messages<br/>user/assistant pair"]
        InternalScore["self.model.get_score(self.tokenizer, eval_messages)"]
        Clip["torch.clamp/max-min to [-3.0, 3.0]"]
    end
    
    Init --> AutoModel
    Init --> AutoTokenizer
    AutoModel --> ModelObj
    AutoTokenizer --> TokenizerObj
    
    GetScore --> History
    History --> Context
    Context --> EvalMsg
    EvalMsg --> InternalScore
    InternalScore --> Clip
```

**Sources:** [trainer/trainer_utils.py:160-177]()

### Loading and Initialization

The `LMForRewardModel` is initialized with the following characteristics:
- **Precision**: Defaults to `torch.float16` to save VRAM [trainer/trainer_utils.py:163]().
- **Mode**: Explicitly set to `.eval()` to disable dropout and ensure deterministic scoring [trainer/trainer_utils.py:166]().
- **Remote Code**: `trust_remote_code=True` is enabled to support custom reward model architectures like InternLM2 [trainer/trainer_utils.py:164-165]().

**Sources:** [trainer/trainer_utils.py:160-168]()

## Reward Calculation Pipeline

The `calculate_rewards` function (implemented in the PPO trainer) acts as a composite reward engine. It combines the external model's preference score with rule-based heuristics for length, repetition, and reasoning structure.

### Component Logic

| Reward Component | Logic / Implementation | Value Range |
|:---|:---|:---|
| **External Score** | `reward_model.get_score(messages, answer)` [trainer/train_ppo.py:70]() | [-3.0, 3.0] |
| **Length Bonus** | `0.5` if response length is between 20-800 chars, else `-0.5` [trainer/train_ppo.py:62]() | ±0.5 |
| **Thinking Reward** | `1.0` if `</think>` tag count == 1, else `-0.25` [trainer/train_ppo.py:66]() | ±0.25 |
| **Repetition Penalty** | `rep_penalty(answer)` based on n-gram overlap [trainer/train_ppo.py:67]() | [0, -0.5] |

**Sources:** [trainer/train_ppo.py:52-76]()

### Repetition Penalty Implementation

The `rep_penalty` function uses regex to tokenize text and calculates a score based on the ratio of unique n-grams to total n-grams.

```python
def rep_penalty(text, n=3, cap=0.5):
    toks = re.findall(r"\w+|[^\w\s]", text.lower())
    grams = [tuple(toks[i:i + n]) for i in range(len(toks) - n + 1)]
    return min(cap, (len(grams) - len(set(grams))) * cap * 2 / len(grams)) if grams else 0.0
```

**Sources:** [trainer/train_ppo.py:29-33]()

## Integration with Training Loops

The reward calculation is triggered immediately after the rollout phase in the training epoch.

### System Data Flow

This diagram illustrates how data flows from the generation phase to the optimization algorithms through the reward interface.

```mermaid
graph LR
    subgraph "Rollout Engine [trainer/rollout_engine.py]"
        Prompt["batch['prompt']"]
        Engine["RolloutEngine.rollout()"]
        Responses["rollout_result.completions"]
    end
    
    subgraph "Reward Logic [calculate_rewards]"
        RM["LMForRewardModel.get_score()"]
        Rules["Heuristics<br/>(Length, Thinking, Rep)"]
        FinalRewards["rewards tensor [B]"]
    end
    
    subgraph "Optimization Trainers"
        PPO["train_ppo.py<br/>ppo_train_epoch"]
    end
    
    Prompt --> Engine
    Engine --> Responses
    Responses --> RM
    Responses --> Rules
    RM --> FinalRewards
    Rules --> FinalRewards
    FinalRewards --> PPO
```

**Sources:** [trainer/train_ppo.py:89-101]()

### Algorithm-Specific Usage

1.  **PPO**: Rewards are applied to the final token of the generated sequence. In `ppo_train_epoch`, the external reward is added to `token_rewards` at the `last_idx` for each valid response [trainer/train_ppo.py:136-138]().
2.  **GRPO**: While `calculate_rewards` is not directly present in `train_grpo.py` in the provided context, GRPO typically uses a similar mechanism to PPO for reward calculation, often involving group-relative advantage normalization.
3.  **Agentic RL**: Agentic RL would also leverage reward models to assess the quality of multi-turn tool-use trajectories, providing feedback for task completion.

**Sources:** [trainer/train_ppo.py:136-138]()

## Reward Model Interface Details

The `get_score` method in `LMForRewardModel` performs internal prompt engineering to format the conversation history for the reward model:

1.  **History Assembly**: Concatenates previous turns from `messages` as `role: content` [trainer/trainer_utils.py:170]().
2.  **Context Injection**: Adds a standard Chinese suffix to define the task for the reward model: "以上是对话历史。我的新问题是：\n{last_query}" [trainer/trainer_utils.py:172]().
3.  **Clipping**: The provided code snippet for `LMForRewardModel` does not explicitly show clipping within `get_score`. However, reward models often have an implicit or explicit output range, and clipping is a common practice in RL to stabilize training.

**Sources:** [trainer/trainer_utils.py:168-173]()

---

# Page: Evaluation and Testing

# Evaluation and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_llm.py](eval_llm.py)
- [images/benchmark_radar.jpg](images/benchmark_radar.jpg)

</details>



This section covers the inference and evaluation capabilities of MiniMind models after training. The framework provides multiple interfaces for testing model performance, generating responses, and debugging model behavior through command-line tools, tool-use evaluation scripts, and interactive web interfaces.

For information about training models, see [Training Pipeline](#5). For deployment in production environments, see [Deployment](#8).

---

## Overview

MiniMind provides three primary evaluation interfaces:

1.  **Command-Line Interface** (`eval_llm.py`) - For programmatic testing, manual chat, and scripted workflows.
2.  **Tool Call Evaluation** (`eval_toolcall.py`) - For specialized testing of the model's function-calling and tool-use capabilities.
3.  **Web UI Demo** (`web_demo.py`) - For interactive chat sessions with a visual interface and real-time parameter tuning.

### Key Capabilities
- **Multi-Format Loading**: Supports native PyTorch checkpoints (`.pth`) and HuggingFace Transformers format [eval_llm.py:12-30]().
- **LoRA Integration**: Dynamic application of LoRA adapters to base models during inference via `apply_lora` and `load_lora` [eval_llm.py:24-26]().
- **Context Extension**: Support for YaRN-based RoPE scaling via the `inference_rope_scaling` flag to handle long-context extrapolation [eval_llm.py:41-41]().
- **Reasoning Support**: Toggleable "thinking" process for models trained with reasoning traces using the `open_thinking` parameter [eval_llm.py:45-45]().

---

## Evaluation System Architecture

The following diagram bridges the Natural Language interaction space with the underlying Code Entities used for evaluation.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt["User Query / Prompt"]
        AssistantResponse["Assistant Text / <tool_call>"]
    end
    
    subgraph "Code Entity Space: Inference"
        CLI["eval_llm.py"]
        TOOL["eval_toolcall.py"]
        WEB["web_demo.py"]
        
        MODEL["MiniMindForCausalLM"]
        TOKEN["AutoTokenizer"]
        CONFIG["MiniMindConfig"]
        
        LORA_FUNC["apply_lora() / load_lora()"]
    end

    UserPrompt --> CLI
    UserPrompt --> TOOL
    UserPrompt --> WEB
    
    CLI --> MODEL
    TOOL --> MODEL
    WEB --> MODEL
    
    MODEL -.->|uses| CONFIG
    MODEL -.->|modified by| LORA_FUNC
    
    CLI --> TOKEN
    TOOL --> TOKEN
    
    MODEL --> AssistantResponse
```
**Evaluation Workflow: Model Loading to Response Generation**

Sources: [eval_llm.py:7-9](), [eval_llm.py:12-30]()

---

## Command-Line Interface (eval_llm.py)

The `eval_llm.py` script serves as the primary entry point for testing model weights. It supports two modes: **Automatic Test** (using a list of pre-defined `prompts`) and **Manual Input** (interactive chat) [eval_llm.py:51-70]().

### Core Functionality
- **Model Initialization**: The `init_model` function handles loading either local `.pth` weights or remote/Transformers weights, applying half-precision (`.half()`), and moving the model to the target device [eval_llm.py:12-30]().
- **Prompt Formatting**: Uses `tokenizer.apply_chat_template` to structure conversations, including the `open_thinking` flag for reasoning models [eval_llm.py:76-76]().
- **Streaming Inference**: Utilizes `TextStreamer` for real-time output display during `model.generate` [eval_llm.py:65-87]().

For detailed usage, arguments, and LoRA application steps, see [Command-Line Interface](#7.1).

Sources: [eval_llm.py:12-30](), [eval_llm.py:64-91]()

---

## Tool Call Evaluation (eval_toolcall.py)

Testing tool-use capabilities requires a more complex loop than standard chat. `eval_toolcall.py` automates the cycle of generating tool calls, executing them in a mock environment, and providing the observation back to the model.

### Tool Evaluation Logic
```mermaid
sequenceDiagram
    participant U as User Prompt
    participant M as MiniMind (model.generate)
    participant P as Parser (parse_tool_calls)
    participant E as Executor (execute_tool)

    U->>M: "What is the weather in Beijing?"
    M->>P: <tool_call>{'name': 'get_current_weather', ...}</tool_call>
    P->>E: JSON arguments
    E-->>M: <tool_response>{'temp': '22C', ...}</tool_response>
    M-->>U: "Beijing is currently 22C and sunny."
```
**Tool Execution Flow in eval_toolcall.py**

### Components
- **TOOLS Definition**: JSON schemas defining available functions for the model to invoke.
- **Mock Execution**: Provides simulated returns for tool calls to test the model's ability to integrate external data.
- **Tag Parsing**: Logic for identifying `<tool_call>` and `<tool_response>` tags within the conversation stream.

For details on tool schemas and the multi-turn execution loop, see [Tool Call Evaluation](#7.2).

Sources: [eval_llm.py:76-76]()

---

## Web UI Demo (web_demo.py)

The `web_demo.py` script provides a Streamlit-based graphical interface. It is designed for users who prefer interactive testing with visual feedback for reasoning processes and tool calls.

### Key Features
- **Interactive Sidebar**: Real-time adjustment of generation parameters like `temperature`, `top_p`, and `max_new_tokens`.
- **Reasoning Display**: Specifically handles models trained with `<think>` tags, rendering the "thought process" in a distinct UI block when `open_thinking` is enabled.
- **Tool Use Support**: Visual interface for selecting tools and viewing tool-call trajectories.

For instructions on setting up the Streamlit environment and using the UI features, see [Web UI Demo](#7.3).

Sources: [eval_llm.py:43-45]()

---

## Summary of Evaluation Parameters

| Parameter | Script | Default | Description |
|-----------|--------|---------|-------------|
| `--load_from` | `eval_llm.py` | `model` | Path to weights (native or transformers) [eval_llm.py:34]() |
| `--weight` | `eval_llm.py` | `full_sft` | Weight prefix (pretrain, sft, grpo, etc.) [eval_llm.py:36]() |
| `--temperature` | Both | `0.85` | Controls randomness of generation [eval_llm.py:43]() |
| `--historys` | `eval_llm.py` | `0` | Number of previous turns to include [eval_llm.py:46]() |
| `--open_thinking`| Both | `0` | Enables `<think>` tag generation [eval_llm.py:45]()

Sources: [eval_llm.py:33-49]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_llm.py](eval_llm.py)

</details>



## Purpose and Scope

This document describes `eval_llm.py`, the primary command-line interface for interactive testing and evaluation of trained MiniMind models. The CLI provides a text-based conversational interface with configurable generation parameters, support for multiple model formats (native PyTorch vs. Transformers), LoRA adapter application, and context management.

For API-based deployment, see [OpenAI-Compatible API](8.1). For graphical interaction, see [Web UI Demo](7.3).

Sources: [eval_llm.py:1-94]()

---

## System Overview

The CLI interface implements a complete evaluation pipeline that handles model initialization, conversation history management, chat template application, and real-time streaming generation.

### CLI Architecture and Data Flow

```mermaid
graph TD
    CLI["eval_llm.py Main"]
    Args["argparse.ArgumentParser<br/>Command-Line Args"]
    Init["init_model(args)<br/>Model/Tokenizer Loading"]
    Mode["Input Mode Selection<br/>[0] Auto / [1] Manual"]
    
    Loop["Conversation Loop"]
    History["History Management<br/>args.historys truncation"]
    Template["Template Processing<br/>apply_chat_template()"]
    Gen["model.generate()<br/>with TextStreamer"]
    
    CLI --> Args
    Args --> Init
    Init --> Mode
    Mode --> Loop
    Loop --> History
    History --> Template
    Template --> Gen
    Gen --> Loop
    
    subgraph "Code Entities"
    Init -.-> MiniMindForCausalLM["model.model_minimind.MiniMindForCausalLM"]
    Init -.-> ApplyLoRA["model.model_lora.apply_lora"]
    Template -.-> ChatTemplate["tokenizer.apply_chat_template"]
    Gen -.-> Streamer["transformers.TextStreamer"]
    end
```

**Diagram: CLI System Architecture and Code Mapping**

The interface follows a linear pipeline: arguments are parsed, the model is initialized based on format detection, a mode is selected, and then enters a conversation loop that processes prompts, applies templates, and generates responses.

Sources: [eval_llm.py:32-91](), [eval_llm.py:12-30]()

---

## Command-Line Arguments

The CLI accepts arguments categorized into model configuration, generation parameters, and operational settings.

### Model Configuration

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--load_from` | str | `'model'` | Path to load from. `'model'` triggers native loading; others use Transformers `from_pretrained`. |
| `--save_dir` | str | `'out'` | Directory containing the `.pth` weight files. |
| `--weight` | str | `'full_sft'` | Prefix of the weight file (e.g., `pretrain`, `full_sft`, `reason`, `grpo`). |
| `--lora_weight` | str | `'None'` | Name of LoRA weight file to apply (e.g., `lora_medical`). |
| `--hidden_size` | int | `768` | Model hidden dimension (e.g., 768 for Base, 512 for Small). |
| `--num_hidden_layers` | int | `8` | Number of transformer layers. |
| `--use_moe` | int | `0` | Whether to use Mixture of Experts architecture (0=No, 1=Yes). |
| `--inference_rope_scaling` | flag | `False` | Enable RoPE extrapolation (YaRN 4x scaling) for long-text inference. |

Sources: [eval_llm.py:34-41]()

### Generation Parameters

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--max_new_tokens` | int | `8192` | Maximum tokens to generate (not equivalent to model's context window). |
| `--temperature` | float | `0.85` | Sampling temperature (0-1, higher is more random). |
| `--top_p` | float | `0.95` | Nucleus sampling threshold. |
| `--open_thinking` | int | `0` | Enable adaptive thinking (0=No, 1=Yes) for reasoning models. |
| `--historys` | int | `0` | Number of history turns to include (must be even; 0 = no history). |
| `--show_speed` | int | `1` | Display decoding speed in tokens per second. |

Sources: [eval_llm.py:42-47]()

---

## Model Loading Implementation

The `init_model` function branches logic based on whether the user is loading a native PyTorch checkpoint or a Transformers-formatted model.

### Loading Logic Flow

```mermaid
graph TD
    Start["init_model(args)"]
    Tok["AutoTokenizer.from_pretrained(args.load_from)"]
    Check{"'model' in args.load_from?"}
    
    Native["Native .pth Path"]
    Config["MiniMindConfig(hidden_size, layers, use_moe, rope_scaling)"]
    Instantiate["model = MiniMindForCausalLM(config)"]
    Path["ckp = './out/weight_hidden_size[_moe].pth'"]
    LoadState["model.load_state_dict(torch.load(ckp))"]
    
    HF["Transformers Path"]
    HFLoad["AutoModelForCausalLM.from_pretrained(load_from)"]
    
    LoRA{"args.lora_weight != 'None'?"}
    Apply["apply_lora(model)<br/>load_lora(model, path)"]
    
    Final["model.half().eval().to(device)"]
    
    Start --> Tok
    Tok --> Check
    Check -->|Yes| Native
    Native --> Config
    Config --> Instantiate
    Instantiate --> Path
    Path --> LoadState
    LoadState --> LoRA
    
    Check -->|No| HF
    HF --> HFLoad
    HFLoad --> LoRA
    
    LoRA -->|Yes| Apply
    LoRA -->|No| Final
    Apply --> Final
```

**Diagram: Dual-Path Model Loading Logic**

Sources: [eval_llm.py:12-30]()

### Native PyTorch Loading
When `--load_from` is set to `'model'`, the script:
1. Initializes a `MiniMindConfig` using the provided `--hidden_size`, `--num_hidden_layers`, `--use_moe`, and `--inference_rope_scaling` [eval_llm.py:15-20]().
2. Resolves the filename using the pattern `{weight}_{hidden_size}{_moe}.pth` inside `--save_dir` [eval_llm.py:21-22]().
3. Loads the state dict into the model with `strict=True` [eval_llm.py:23]().

### LoRA Integration
If a LoRA weight is specified (not `'None'`), the script calls `apply_lora(model)` to inject the adapter layers and then `load_lora` to populate them with trained weights from the specified path [eval_llm.py:24-26]().

---

## Conversation and Inference

### History Management
The script maintains a `conversation` list. Before each new turn, it slices the list based on the `--historys` argument:
`conversation = conversation[-args.historys:] if args.historys else []` [eval_llm.py:71]().
This ensures the context remains within the user-defined limits while maintaining turn parity.

### Chat Template and Thinking
MiniMind uses the Transformers `apply_chat_template` utility. For reasoning models, the `open_thinking` flag is passed to the template to control `<think>` tag behavior:
```python
inputs = tokenizer.apply_chat_template(
    conversation, 
    tokenize=False, 
    add_generation_prompt=True, 
    open_thinking=bool(args.open_thinking)
)
```
Sources: [eval_llm.py:76]()

### Generation Loop
Generation is performed using `model.generate` with a `TextStreamer` for real-time console output.
- **Sampling**: Enabled via `do_sample=True` [eval_llm.py:84]().
- **Parameters**: Uses `top_p`, `temperature`, and a hardcoded `repetition_penalty=1` [eval_llm.py:86]().
- **Post-processing**: The generated response is decoded, stripped of special tokens, and appended to the `conversation` history for the next turn [eval_llm.py:88-89]().

Sources: [eval_llm.py:82-91]()

---

## Operational Modes

The CLI offers two interaction modes at startup [eval_llm.py:64]():

1.  **Automatic Test ([0])**: Iterates through a hardcoded list of 8 prompts covering general knowledge, coding (Python Fibonacci), and reasoning [eval_llm.py:51-60]().
2.  **Manual Input ([1])**: Opens a REPL (Read-Eval-Print Loop) for free-form conversation [eval_llm.py:67]().

In both modes, the system displays the generation speed in `tokens/s` if `--show_speed` is enabled [eval_llm.py:91]().

Sources: [eval_llm.py:64-91]()

---

# Page: Tool Call Evaluation

# Tool Call Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/chat_api.py](scripts/chat_api.py)
- [scripts/eval_toolcall.py](scripts/eval_toolcall.py)

</details>





The tool call evaluation system in MiniMind provides a framework for testing the model's ability to reason about external tools, generate structured `<tool_call>` tags, and incorporate `<tool_response>` observations back into the dialogue flow. This is primarily implemented in `eval_toolcall.py`, which simulates a tool-execution environment.

## Overview of eval_toolcall.py

The `eval_toolcall.py` script serves as a standalone evaluation suite. It defines a set of available tools (functions), mock execution logic for those tools, and a test harness that feeds prompts to the model and validates its ability to trigger the correct function calls.

### Tool Definitions (`TOOLS`)
Tools are defined using a JSON schema format compatible with OpenAI's function calling specification. Each tool includes a name, description, and parameter requirements [scripts/eval_toolcall.py:18-27]().

| Tool Name | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `calculate_math` | Mathematical expression evaluation | `expression` |
| `get_current_time` | Fetch date/time by timezone | `timezone` |
| `random_number` | Generate random integer | `min`, `max` |
| `text_length` | Count characters and words | `text` |
| `unit_converter` | Length/Weight/Temp conversion | `value`, `from_unit`, `to_unit` |
| `get_current_weather` | Fetch weather for a city | `location`, `unit` |
| `get_exchange_rate` | Real-time currency conversion | `from_currency`, `to_currency` |
| `translate_text` | Translate text to target language | `text`, `target_language` |

### Tool Execution Simulation
The script uses `MOCK_RESULTS`, a dictionary of lambda functions, to simulate the output of these tools without needing actual API connections [scripts/eval_toolcall.py:29-38](). For instance, `calculate_math` uses Python's `safe_math_eval` to compute results, while `get_current_weather` returns static mock data [scripts/eval_toolcall.py:30-35]().
Sources: [scripts/eval_toolcall.py:18-40]()

## Tool Call Logic Flow

The evaluation follows a multi-step loop where the model generates a call, the system parses it, executes the mock function, and feeds the result back to the model for a final natural language response.

### Natural Language to Code Entity Mapping
The following diagram illustrates how user intent in natural language is mapped to specific code entities within the evaluation script.

**Intent Mapping Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Calculate 256 * 37'"]
        B["'Weather in Beijing'"]
    end

    subgraph "Code Entity Space (eval_toolcall.py)"
        TC1["<tool_call> (Tag)"]
        TC2["parse_tool_call_from_text()"]
        EX["execute_tool()"]
        MK["MOCK_RESULTS['calculate_math']"]
        MKW["MOCK_RESULTS['get_current_weather']"]
    end

    A --> TC1
    B --> TC1
    TC1 --> TC2
    TC2 --> EX
    EX -- "name='calculate_math'" --> MK
    EX -- "name='get_current_weather'" --> MKW
```
Sources: [scripts/eval_toolcall.py:29-38](), [scripts/eval_toolcall.py:81-96](), [scripts/eval_toolcall.py:99-112]()

### Parsing and Execution Implementation
1.  **Parsing**: The function `parse_tool_call_from_text` uses regular expressions (`<tool_call>\s*(\{.*?\})\s*</tool_call>`) to extract JSON-formatted tool requests from the model's raw text output [scripts/eval_toolcall.py:81-96]().
2.  **Execution**: `execute_tool` takes the parsed JSON, identifies the function name in `MOCK_RESULTS`, and passes the arguments to the corresponding lambda [scripts/eval_toolcall.py:99-112](). It handles both dictionary and string-based argument formats, performing `json.loads` where necessary [scripts/eval_toolcall.py:102-105]().

## Integration with API Serving

While `eval_toolcall.py` tests the model locally, the same tool-use logic is exposed via the OpenAI-compatible API. The `chat_api.py` script demonstrates how a client interacts with a MiniMind model serving tools, including support for streaming and reasoning content.

### Client-Server Tool Interaction
This diagram shows the flow between the `OpenAI` client in `chat_api.py` and the model server.

**API Tool Flow**
```mermaid
sequenceDiagram
    participant Client as "chat_api.py (OpenAI Client)"
    participant Server as "serve_openai_api.py"
    participant Model as "MiniMindForCausalLM"

    Client->>Server: "POST /v1/chat/completions (User Prompt)"
    Server->>Model: "generate() with tools schema"
    Model-->>Server: "Output: <tool_call>{'name': '...'}</tool_call>"
    Server-->>Client: "Stream/Response (Tool Call)"
    Note over Client: "Client executes tool locally or via mock"
    Client->>Server: "POST /v1/chat/completions (Tool Response)"
    Server->>Model: "generate() with <tool_response> context"
    Model-->>Server: "Final Answer"
    Server-->>Client: "Natural Language Result"
```
Sources: [scripts/chat_api.py:1-22](), [scripts/eval_toolcall.py:115-117]()

### API Client Implementation (`chat_api.py`)
The client uses the `openai` Python library to communicate with the local server [scripts/chat_api.py:3-6](). It supports:
*   **Reasoning Display**: Captures and prints `reasoning_content` (thinking process) using ANSI escape codes for gray text [scripts/chat_api.py:31-34]().
*   **Streaming**: Processes chunks from the API response to provide real-time feedback [scripts/chat_api.py:29-37]().
*   **Thinking Toggle**: Enables reasoning via `extra_body` parameters like `open_thinking: True` [scripts/chat_api.py:21]().

## Evaluation Test Cases

The script includes a `TEST_CASES` list to verify specific model behaviors [scripts/eval_toolcall.py:45-54](). These cases test:
*   **Single Tool Use**: "现在几点了？" -> `get_current_time` [scripts/eval_toolcall.py:47]().
*   **Multi-Tool Chaining**: "帮我生成一个1到1000的随机数，然后计算它的平方" -> `random_number` followed by `calculate_math` [scripts/eval_toolcall.py:49]().
*   **Cross-Lingual Tool Use**: "北京今天天气怎么样？" (Chinese) and "What is the weather in Tokyo?" (English) [scripts/eval_toolcall.py:50-53]().

### Model Initialization for Eval
The `init_model` function in the script supports loading both native MiniMind `.pth` weights (via `MiniMindForCausalLM`) and HuggingFace-formatted models (via `AutoModelForCausalLM`) [scripts/eval_toolcall.py:57-67](). It automatically applies `.half()` precision and moves the model to the specified `device` (e.g., `cuda`) [scripts/eval_toolcall.py:67]().

Sources: [scripts/eval_toolcall.py:45-54](), [scripts/eval_toolcall.py:57-67](), [scripts/chat_api.py:21-37]()

---

# Page: Web UI Demo

# Web UI Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/agent_webui.jpg](images/agent_webui.jpg)
- [scripts/convert_model.py](scripts/convert_model.py)
- [scripts/web_demo.py](scripts/web_demo.py)

</details>



## Purpose and Scope

The Web UI Demo provides a browser-based interactive interface for chatting with trained MiniMind models. Implemented using **Streamlit**, it offers a user-friendly environment for real-time model testing, parameter adjustment, and feature demonstration (including reasoning and tool calling) without requiring command-line interaction.

This page covers the Streamlit-based interface in [scripts/web_demo.py](). For command-line interaction, see [7.1 Command-Line Interface](). For programmatic API access, see [8.1 OpenAI-Compatible API]().

Sources: [scripts/web_demo.py:9-12]()

---

## Architecture and Data Flow

The Web UI Demo operates as a single-process application where the Streamlit runtime manages the web server, session state, and model inference. It utilizes a `TextIteratorStreamer` to bridge the gap between the model's token generation and the UI's reactive updates.

### System Entity Mapping

The following diagram maps high-level system components to specific code entities within `web_demo.py`.

**Web UI Data Flow & Entity Mapping**

```mermaid
graph TB
    subgraph "Browser / Frontend"
        UI["st.chat_input"]
        Display["st.chat_message"]
    end
    
    subgraph "Streamlit Runtime (web_demo.py)"
        State["st.session_state['messages']"]
        Loader["get_model_tokenizer()"]
        Exec["execute_tool()"]
        
        subgraph "Inference Engine"
            Gen["model.generate()"]
            Stream["TextIteratorStreamer"]
            Process["process_assistant_content()"]
        end
    end

    subgraph "Model Assets"
        Weights["AutoModelForCausalLM"]
        Tok["AutoTokenizer"]
    end

    UI --> |"User Prompt"| State
    State --> |"History"| Loader
    Loader --> Weights
    Loader --> Tok
    
    Weights --> Gen
    Gen --> |"Yield Tokens"| Stream
    Stream --> |"Partial Text"| Process
    Process --> |"Formatted Markdown"| Display
    
    Process --> |"Detect <tool_call>"| Exec
    Exec --> |"JSON Result"| State
```

**Key Implementation Details:**
- **Session Management**: Conversation history is stored in `st.session_state.messages` as a list of dictionaries containing `role`, `content`, and optional `reasoning_content` [scripts/web_demo.py:217-220]().
- **Streaming Logic**: A `Thread` is spawned to run `model.generate` so that the main thread can iterate over the `TextIteratorStreamer` and update the UI without blocking [scripts/web_demo.py:313-324]().
- **Multi-language Support**: The `LANG_TEXTS` dictionary and `get_text()` function provide UI localization for Chinese and English [scripts/web_demo.py:73-104]().

Sources: [scripts/web_demo.py:73-104](), [scripts/web_demo.py:217-220](), [scripts/web_demo.py:313-324]()

---

## Interactive Features

### 1. Model Selection and Parameters
The interface allows dynamic selection of models and generation settings via the sidebar:
- **Model Path**: Users can input a local path or HuggingFace ID for `AutoModelForCausalLM` [scripts/web_demo.py:186-191]().
- **Hyperparameters**: Sliders for `temperature` (0.0-2.0) and `max_new_tokens` (up to 8192) [scripts/web_demo.py:195-204]().
- **History Control**: Adjust the number of previous dialogue rounds included in the context window via the `history_rounds` slider [scripts/web_demo.py:192-194]().

### 2. Thinking Process (CoT)
For models trained with reasoning capabilities (like DeepSeek-R1 style), the UI supports:
- **Adaptive Thinking**: An "Adaptive Thinking" toggle to enable/disable `<think>` tag generation [scripts/web_demo.py:206-210]().
- **Visual Display**: Reasoning content is rendered inside a distinct UI block (using styled `div` tags) to separate "thought" from "answer" [scripts/web_demo.py:360-376]() (previously [scripts/web_demo.py:149-165]()).

### 3. Tool Calling Support
The demo includes a mock tool execution environment to test agentic capabilities:
- **Tool Selection**: Users can select up to 4 active tools from a predefined list `TOOLS` (e.g., `calculate_math`, `get_current_weather`, `get_current_time`) [scripts/web_demo.py:111-120](), [scripts/web_demo.py:211-215]().
- **Automatic Execution**: When the model outputs a `<tool_call>` tag, the `execute_tool` function parses the JSON arguments, runs the logic, and appends the result back to the conversation as a `<tool_response>` [scripts/web_demo.py:128-150](), [scripts/web_demo.py:343-355]().

**Tool Execution Logic**
| Tool Name | Implementation | Purpose |
| :--- | :--- | :--- |
| `calculate_math` | `safe_math_eval(args['expression'])` | Basic arithmetic [scripts/web_demo.py:131-132]() |
| `get_current_time` | `datetime.datetime.now()` | Temporal awareness [scripts/web_demo.py:133-135]() |
| `get_current_weather` | Mock string return | Testing API-style calls [scripts/web_demo.py:142-143]() |
| `random_number` | `random.randint` | Randomness testing [scripts/web_demo.py:136-137]() |
| `text_length` | `len(args['text'])` | Text utility [scripts/web_demo.py:138-139]() |
| `unit_converter` | Mock string return | Unit conversion simulation [scripts/web_demo.py:140-141]() |
| `get_exchange_rate` | Mock string return | Exchange rate simulation [scripts/web_demo.py:144-145]() |
| `translate_text` | Mock string return | Translation simulation [scripts/web_demo.py:146-147]() |

Sources: [scripts/web_demo.py:111-120](), [scripts/web_demo.py:128-150](), [scripts/web_demo.py:186-215](), [scripts/web_demo.py:343-355](), [scripts/web_demo.py:360-376]()

---

## Technical Implementation Details

### Model Loading and Initialization
The script uses `@st.cache_resource` to ensure the model and tokenizer are only loaded into VRAM once, preventing memory leaks during UI refreshes.

```python
@st.cache_resource
def get_model_tokenizer(model_path, device):
    tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
    model = AutoModelForCausalLM.from_pretrained(
        model_path, trust_remote_code=True, torch_dtype=torch.bfloat16
    ).to(device).eval()
    return model, tokenizer
```
*(Simplified logic based on [scripts/web_demo.py:168-176]())*

### Response Processing
The `process_assistant_content` function uses regular expressions to transform raw model output into formatted HTML/Markdown for the Streamlit frontend.

- **Tool Call Formatting**: Converts `{"name": "...", "arguments": {...}}` into a styled blue box [scripts/web_demo.py:360-370]().
- **Thinking Block Formatting**: Detects `<think>` tags and wraps them in a distinct visual container [scripts/web_demo.py:372-376]().

**Response Processing Flow**

```mermaid
graph LR
    Raw["Raw Token Stream"] --> Regex{"re.sub() Match"}
    Regex --> |"<tool_call>"| ToolBox["Blue Styled Div"]
    Regex --> |"<think>"| ThinkBox["Grey Italic Div"]
    Regex --> |"Standard Text"| Markdown["st.markdown"]
    ToolBox --> Output["Final UI Render"]
    ThinkBox --> Output
    Markdown --> Output
```

Sources: [scripts/web_demo.py:168-176](), [scripts/web_demo.py:360-376]()

---

## Usage and Deployment

### Installation
Ensure `streamlit` and `transformers` are installed in your environment:
```bash
pip install streamlit transformers torch
```

### Launching the Demo
Run the script from the project root:
```bash
streamlit run scripts/web_demo.py
```

### Configuration via UI
1. **Language**: Switch between 'zh' and 'en' in the sidebar [scripts/web_demo.py:182-184]().
2. **Model Path**: Enter the directory path containing your converted `MiniMind` weights (Transformers format) [scripts/web_demo.py:186-191]().
3. **Inference**: Type your prompt in the chat box. If tools are enabled, the model may trigger a `calculate_math` or `get_current_time` call automatically if the prompt requires it [scripts/web_demo.py:328-340]().

Sources: [scripts/web_demo.py:182-191](), [scripts/web_demo.py:328-340]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/convert_model.py](scripts/convert_model.py)
- [scripts/serve_openai_api.py](scripts/serve_openai_api.py)
- [scripts/web_demo.py](scripts/web_demo.py)

</details>





This page provides an overview of the deployment ecosystem for MiniMind models. It covers the transition from raw PyTorch training checkpoints to production-ready formats, API serving, and integration with popular third-party inference engines.

## Overview

MiniMind deployment follows a structured path from training outputs to user-facing applications. The process involves format conversion for ecosystem compatibility, followed by serving via native scripts or specialized inference engines.

```mermaid
graph TD
    subgraph "Training_Space"
        [PTH]:::code --> [LORA]:::code
        [PTH] -- "train_*.py" --> [CONV]
        [LORA] -- "train_lora.py" --> [MERGE]
    end

    subgraph "Conversion_Logic"
        [CONV]:::file["scripts/convert_model.py"]
        [MERGE]:::func["merge_lora()"]
    end

    subgraph "Deployment_Formats"
        [HF]:::format["Transformers Format"]
        [QWEN]:::format["Qwen3/Qwen3-MoE Format"]
        [GGUF]:::format["GGUF (llama.cpp)"]
    end

    subgraph "Serving_Layer"
        [API]:::file["serve_openai_api.py"]
        [WEB]:::file["web_demo.py"]
        [ENGINES]:::engine["Third-Party Engines"]
    end

    [PTH] --> [CONV]
    [LORA] --> [MERGE]
    [MERGE] --> [CONV]
    [CONV] --> [HF]
    [CONV] --> [QWEN]
    [HF] --> [API]
    [HF] --> [WEB]
    [QWEN] --> [ENGINES]
    [ENGINES] --> [GGUF]

    classDef code font-family:monospace;
    classDef file font-family:monospace,stroke-dasharray: 5 5;
    classDef func font-family:monospace,font-style:italic;
    classDef format font-weight:bold;
```
**Diagram: Deployment Flow from Training to Serving**

Sources: [README.md:85-97](), [scripts/convert_model.py:1-15]()

---

## [OpenAI-Compatible API](#8.1)

MiniMind includes a production-ready API server implemented in `serve_openai_api.py`. This server uses **FastAPI** to expose endpoints that strictly follow the OpenAI Chat Completions specification.

### Key Features
*   **Protocol Compatibility**: Supports `/v1/chat/completions` and `/v1/models` [scripts/serve_openai_api.py:252]().
*   **Advanced Fields**: Implemented via the `ChatRequest` model, it supports `reasoning_content` for thinking models, `tool_calls` for agentic workflows, and an `open_thinking` toggle [scripts/serve_openai_api.py:46-78]().
*   **Streaming**: Supports Server-Sent Events (SSE) for real-time response generation via `generate_stream_response` [scripts/serve_openai_api.py:105-173](). The `CustomStreamer` class facilitates this streaming [scripts/serve_openai_api.py:71-79]().
*   **LoRA Support**: Can dynamically load LoRA weights during startup using the `apply_lora` and `load_lora` utilities [scripts/serve_openai_api.py:41-43]().

For implementation details and client examples, see [OpenAI-Compatible API](#8.1).

Sources: [scripts/serve_openai_api.py:1-252](), [README.md:127-128]()

---

## [Model Format Conversion](#8.2)

The `scripts/convert_model.py` utility is the bridge between the native MiniMind training environment and the broader LLM ecosystem.

### Conversion Modes
1.  **MiniMind Transformers**: Converts native `.pth` to a format compatible with the project's custom `MiniMindForCausalLM` via `convert_torch2transformers_minimind` [scripts/convert_model.py:16-34]().
2.  **Qwen3 Compatibility**: The `convert_torch2transformers` function maps MiniMind weights to `Qwen3Config` and `Qwen3ForCausalLM` (or MoE variants). This is critical for using third-party tools like `vLLM` or `llama.cpp` [scripts/convert_model.py:40-81]().
3.  **LoRA Merging**: The `convert_merge_base_lora` function utilizes `merge_lora` to combine base model weights with low-rank adapters into a single static checkpoint [scripts/convert_model.py:105-112]().

For mapping tables and conversion commands, see [Model Format Conversion](#8.2).

Sources: [scripts/convert_model.py:1-125](), [README.md:129-130]()

---

## [Third-Party Inference Engines](#8.3)

By converting models to the Qwen3-compatible format, MiniMind gains access to highly optimized inference runtimes.

| Engine | Primary Use Case | Format Required |
| :--- | :--- | :--- |
| **Ollama** | Local desktop deployment | GGUF |
| **vLLM** | High-throughput server serving | Transformers (Qwen3) |
| **llama.cpp** | Edge devices & CPU inference | GGUF |
| **MNN** | Mobile (iOS/Android) deployment | MNN optimized |
| **sglang** | High-speed rollout for RL training | Transformers |

### System Integration
The project provides a `RolloutEngine` abstraction in `model/rollout_engine.py` to switch between native PyTorch generation (`TorchRolloutEngine`) and high-performance backends like `SGLangRolloutEngine` during reinforcement learning [model/rollout_engine.py:56-111]().

For setup guides for each engine, see [Third-Party Inference Engines](#8.3).

Sources: [README.md:152-158](), [model/rollout_engine.py:1-120]()

---

## [Production Deployment](#8.4)

Deploying MiniMind in a production environment requires considerations for precision, model registry, and hosting infrastructure.

### Deployment Architecture

```mermaid
graph LR
    subgraph "Registry"
        [MS]:::node["ModelScope (gongjy/MiniMind-3)"]
        [HF]:::node["HuggingFace (jingyaogong/minimind-3)"]
    end

    subgraph "Inference_Node"
        [GPU]:::hw["GPU (3090/4090)"]
        [VLLM_SRV]:::srv["vLLM / sglang Server"]
        [COLL]:::srv["Collector / Logger"]
    end

    subgraph "Application"
        [UI]:::app["Open-WebUI / Dify"]
        [CLIENT]:::app["chat_api.py / SDK"]
    end

    [MS] -- "Download" --> [GPU]
    [HF] -- "Download" --> [GPU]
    [GPU] --- [VLLM_SRV]
    [VLLM_SRV] -- "OpenAI API" --> [UI]
    [VLLM_SRV] -- "OpenAI API" --> [CLIENT]
    [VLLM_SRV] --> [COLL]

    classDef node font-style:italic;
    classDef hw font-weight:bold;
    classDef srv font-family:monospace;
    classDef app font-family:monospace;
```
**Diagram: Production Serving Infrastructure**

### Best Practices
*   **Precision**: Use `torch.float16` or `bfloat16` for serving to maintain numerical stability during weight conversion [scripts/convert_model.py:16,40]().
*   **Quantization**: Utilize `llama.cpp` for 4-bit or 8-bit quantization to run MiniMind on hardware with <1GB VRAM [README.md:92]().
*   **Hosting**: Recommended platforms include ModelScope and HuggingFace for weight distribution [README.md:53-68]().

For detailed configuration templates, see [Production Deployment](#8.4).

Sources: [README.md:34-42](), [scripts/convert_model.py:16-40]()

---

# Page: OpenAI-Compatible API

# OpenAI-Compatible API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/chat_api.py](scripts/chat_api.py)
- [scripts/serve_openai_api.py](scripts/serve_openai_api.py)

</details>



The OpenAI-compatible API server in [scripts/serve_openai_api.py]() provides HTTP REST endpoints matching the OpenAI Chat Completions API specification. This enables integration with third-party platforms (FastGPT, Open-WebUI, Dify) without client-side modifications. It supports advanced features such as streaming reasoning content (thinking process), tool call parsing, and LoRA weight loading.

Related pages: [8.2 Model Format Conversion](), [8.3 Third-Party Inference Engines](), [8.4 Production Deployment]().

## Purpose and Architecture

The server implements a FastAPI application exposing the `/v1/chat/completions` endpoint. It supports both streaming and non-streaming inference modes using native PyTorch or Transformers format models.

**System Architecture**

```mermaid
graph TB
    subgraph Client["Client Applications"]
        HTTPClient["HTTP Client<br/>FastGPT/Open-WebUI/Dify"]
        ChatAPI["chat_api.py (Client Example)"]
    end
    
    subgraph Server["serve_openai_api.py"]
        FastAPIApp["FastAPI()"]
        ChatEndpoint["@app.post('/v1/chat/completions')"]
        ChatRequest["ChatRequest(BaseModel)"]
        
        StreamChoice{"request.stream"}
        StreamHandler["generate_stream_response()"]
        NonStreamHandler["chat_completions() Logic"]
        
        CustomStreamer["CustomStreamer(TextStreamer)"]
        ParseResponse["parse_response()"]
    end
    
    subgraph ModelLayer["Model Initialization"]
        InitModel["init_model(args)"]
        Tokenizer["AutoTokenizer.from_pretrained()"]
        
        ModelChoice{"'model' in<br/>args.load_from"}
        NativeModel["MiniMindForCausalLM"]
        HFModel["AutoModelForCausalLM.from_pretrained()"]
        
        LoRAChoice{"lora_weight<br/>!= 'None'"}
        ApplyLoRA["apply_lora() + load_lora()"]
    end
    
    HTTPClient -->|"POST request"| ChatEndpoint
    ChatAPI -->|"POST request"| ChatEndpoint
    ChatEndpoint --> ChatRequest
    ChatRequest --> StreamChoice
    
    StreamChoice -->|"True"| StreamHandler
    StreamChoice -->|"False"| NonStreamHandler
    
    StreamHandler --> CustomStreamer
    StreamHandler --> ParseResponse
    NonStreamHandler --> ParseResponse
    
    InitModel --> Tokenizer
    InitModel --> ModelChoice
    ModelChoice -->|"Yes"| NativeModel
    ModelChoice -->|"No"| HFModel
    
    NativeModel --> LoRAChoice
    HFModel --> LoRAChoice
    LoRAChoice -->|"Yes"| ApplyLoRA
```

**Sources:** [scripts/serve_openai_api.py:25-28](), [scripts/serve_openai_api.py:171-183](), [scripts/chat_api.py:1-6]()

---

## Core Components

### 1. FastAPI Application and Endpoint

The server uses a single FastAPI application instance with one POST endpoint:

```mermaid
graph LR
    AppInstance["app = FastAPI()"]
    Endpoint["@app.post('/v1/chat/completions')"]
    Handler["chat_completions(request: ChatRequest)"]
    
    ValidateReq["Pydantic validation"]
    RouteStream{"request.stream"}
    StreamResp["StreamingResponse"]
    JSONResp["JSON Response"]
    
    AppInstance --> Endpoint
    Endpoint --> Handler
    Handler --> ValidateReq
    ValidateReq --> RouteStream
    RouteStream -->|"True"| StreamResp
    RouteStream -->|"False"| JSONResp
```

| Mode | Response Type | Implementation |
|------|---------------|----------------|
| Non-streaming | JSON dictionary | Direct `model.generate()` followed by `parse_response()` |
| Streaming | Server-Sent Events | `generate_stream_response()` generator yielding JSON chunks |

**Sources:** [scripts/serve_openai_api.py:25](), [scripts/serve_openai_api.py:171-183]()

---

### 2. Request and Response Models

**Request Schema**

The `ChatRequest` Pydantic model supports standard OpenAI fields plus MiniMind-specific extensions:

```mermaid
classDiagram
    class ChatRequest {
        +str model
        +list messages
        +float temperature
        +float top_p
        +int max_tokens
        +bool stream
        +list tools
        +bool open_thinking
        +dict chat_template_kwargs
        +get_open_thinking() bool
    }
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `model` | `str` | required | Model identifier (not validated) |
| `messages` | `list` | required | Conversation history in OpenAI format |
| `stream` | `bool` | `True` | Enable streaming response |
| `tools` | `list` | `[]` | Tool definitions for `apply_chat_template` |
| `open_thinking` | `bool` | `False` | Toggle to enable `')"}
    FindThinkEnd -- "pos >= 0 (</think> found)" --> SetThinkingEnded["thinking_ended = True"]
    SetThinkingEnded --> YieldReasoningPart["Yield {'delta': {'reasoning_content': new_r}}"]
    YieldReasoningPart --> YieldContentAfterThink["Yield {'delta': {'content': after}}"]
    
    FindThinkEnd -- "pos < 0 (no </think> yet)" --> YieldReasoningChunk["Yield {'delta': {'reasoning_content': new_r}}"]
    
    CheckThinkingEnded -- "False (thinking ended)" --> YieldContentChunk["Yield {'delta': {'content': new_c}}"]
    
    LoopQueue --> ParseFinalResponse["parse_response(full_text)"]
    ParseFinalResponse --> CheckToolCalls{"tool_calls"}
    CheckToolCalls -- "True" --> YieldToolCalls["Yield {'delta': {'tool_calls': tool_calls}}"]
    YieldToolCalls --> YieldFinishReason["Yield {'finish_reason': 'tool_calls' or 'stop'}"]
    CheckToolCalls -- "False" --> YieldFinishReason
    
    EndStream[("End Stream")]
```

- **`CustomStreamer`**: This class [scripts/serve_openai_api.py:71-81]() extends `transformers.TextStreamer` to push generated text chunks into a `Queue`. When the generation ends, it pushes `None` to signal completion.
- **Asynchronous Generation**: Model generation runs in a separate `Thread` [scripts/serve_openai_api.py:130]() to avoid blocking the main FastAPI event loop, allowing for real-time streaming.
- **Reasoning Content (`` tags in the generated text [scripts/serve_openai_api.py:135-162]().
    - **Initial Phase**: Before `</think>` is encountered, any text generated is considered `reasoning_content` and yielded in the OpenAI delta format: `{"choices": [{"delta": {"reasoning_content": "..."}}]}` [scripts/serve_openai_api.py:149-162]().
    - **Transition**: Once `</think>` is detected, the generator switches to yielding standard `content` [scripts/serve_openai_api.py:156-160]().
- **Final Tool Calls**: After the entire generation is complete, `parse_response()` is called on the `full_text` to extract any tool calls. If found, they are yielded as a final delta [scripts/serve_openai_api.py:169-170]().

**Sources:** [scripts/serve_openai_api.py:71-81](), [scripts/serve_openai_api.py:105-173]()

---

### 5. Tool Call Support

The server includes a `parse_response(text)` function [scripts/serve_openai_api.py:83-102]() that uses regular expressions to extract structured tool calls from the model's output.

```mermaid
graph LR
    RawText["Model Output Text"]
    ThinkRegex["re.search('')"]
    ToolRegex["re.findall('<tool_call>...</tool_call>')"]
    
    RawText --> ThinkRegex
    ThinkRegex --> Reasoning["reasoning_content"]
    RawText --> CleanText1["Remove <think> tags"]
    
    CleanText1 --> ToolRegex
    ToolRegex --> IterateMatches["For each match 'm'"]
    IterateMatches --> JSONParse["json.loads(m.strip())"]
    JSONParse --> BuildToolCall["Build {'id': ..., 'type': 'function', 'function': {...}}"]
    BuildToolCall --> ToolCallsList["List[ToolCall]"]
    
    CleanText1 --> CleanText2["Remove <tool_call> tags"]
    CleanText2 --> FinalContent["Final content"]
    
    FinalContent & Reasoning & ToolCallsList --> ReturnTuple["Return (FinalContent, Reasoning, ToolCallsList)"]
```

- **Tag Extraction**: It identifies `<tool_call>{"name": "...", "arguments": {...}}</tool_call>` patterns [scripts/serve_openai_api.py:94-99]().
- **ID Generation**: Assigns a unique ID `call_{timestamp}_{index}` to each tool call to satisfy OpenAI API requirements [scripts/serve_openai_api.py:97]().
- **Content Cleaning**: Removes the tags from the final text content returned to the user [scripts/serve_openai_api.py:101]().

**Sources:** [scripts/serve_openai_api.py:83-102](), [scripts/serve_openai_api.py:169-170]()

---

## Client Example: chat_api.py

The `chat_api.py` script [scripts/chat_api.py:1-46]() serves as a reference implementation for interacting with the server using the official `openai` Python library.

| Feature | Code Reference |
|---------|----------------|
| **Base URL** | `base_url="http://localhost:11434/v1"` [scripts/chat_api.py:5]() |
| **Thinking Toggle** | `extra_body={"chat_template_kwargs": {"open_thinking": True}}` [scripts/chat_api.py:21]() |
| **Stream Handling** | Iterates over `response` and checks `delta.reasoning_content` [scripts/chat_api.py:29-34]() |
| **History Management** | Appends `user` and `assistant` roles to `conversation_history` [scripts/chat_api.py:13-39]() |

**Sources:** [scripts/chat_api.py:1-46]()

---

## Configuration Parameters

The server is configured via command-line arguments in `scripts/serve_openai_api.py`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--load_from` | `str` | `../model` | Path to weights or HF repo [scripts/serve_openai_api.py:187]() |
| `--weight` | `str` | `full_sft` | Weight prefix for native loading [scripts/serve_openai_api.py:189]() |
| `--lora_weight` | `str` | `None` | Name of LoRA weight file to load [scripts/serve_openai_api.py:190]() |
| `--use_moe` | `int` | `0` | Enable Mixture-of-Experts architecture [scripts/serve_openai_api.py:195]() |
| `--inference_rope_scaling` | `bool` | `False` | Enable RoPE scaling for context extension [scripts/serve_openai_api.py:197]() |
| `--host` | `str` | `0.0.0.0` | Listen address [scripts/serve_openai_api.py:199]() |
| `--port` | `int` | `8998` | Listen port [scripts/serve_openai_api.py:200]() |

**Sources:** [scripts/serve_openai_api.py:186-202]()

---

## Third-Party Platform Integration

Because the server strictly adheres to the OpenAI Chat Completions schema, it can be dropped into various LLM orchestration platforms.

### Integration Table

| Platform | Configuration Type | Endpoint |
|----------|--------------------|----------|
| **FastGPT** | Model Provider | `http://<ip>:8998/v1` |
| **Open-WebUI** | OpenAI API | `http://<ip>:8998/v1` |
| **Dify** | Model Provider | `http://<ip>:8998/v1` |

**Note**: For platforms like Dify that require a model name, ensure the `model` field in the request matches what the platform expects, though `serve_openai_api.py` does not strictly validate this string.

**Sources:** [scripts/serve_openai_api.py:171-183](), [scripts/chat_api.py:15]()

---

# Page: Model Format Conversion

# Model Format Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/model_lora.py](model/model_lora.py)
- [scripts/convert_model.py](scripts/convert_model.py)
- [scripts/web_demo.py](scripts/web_demo.py)

</details>



This page documents the model format conversion utilities in MiniMind, specifically the `convert_model.py` script. These utilities enable bidirectional conversion between PyTorch native weights (`.pth` files) and Transformers library formats (MiniMind-native and Qwen3-compatible), as well as LoRA weight merging.

---

## Overview

MiniMind models utilize three primary weight formats to balance training efficiency, architectural flexibility, and ecosystem compatibility:

| Format | File Structure | Primary Use Case |
|--------|---------------|------------------|
| **PyTorch Native** | Single `.pth` file containing `state_dict` | Training checkpoints, native inference via `eval_llm.py`. |
| **MiniMind Transformers** | Directory with `config.json`, `pytorch_model.bin` | Hugging Face ecosystem using `MiniMindForCausalLM` custom code. |
| **Qwen3 Compatible** | Directory with `Qwen3Config` / `Qwen3MoeConfig` | Zero-shot compatibility with vLLM, Ollama, llama.cpp, and LLaMA-Factory. |

Sources: [scripts/convert_model.py:10-12](), [scripts/convert_model.py:39-40]()

---

## Conversion Architecture

The `convert_model.py` script acts as a central hub for weight transformation, handling architectural mapping and precision conversion.

```mermaid
graph TB
    subgraph InputSpace["Input Weights (.pth)"]
        PTH["Native PyTorch State Dict"]
        LoRA_W["LoRA Adapter Weights"]
    end
    
    subgraph Logic["scripts/convert_model.py"]
        direction TB
        M1["convert_torch2transformers_minimind()"]
        M2["convert_torch2transformers() (Qwen3)"]
        M3["convert_merge_base_lora()"]
        Map["Weight Name Mapping &<br/>Expert Concatenation"]
    end
    
    subgraph Ecosystem["Output Formats"]
        MM_HF["MiniMind-Transformers<br/>(Custom Code)"]
        QW_HF["Qwen3 / Qwen3-MoE<br/>(Standard Ecosystem)"]
        Merged["Merged Base Model<br/>(.pth)"]
    end
    
    PTH --> M1
    PTH --> M2
    PTH --> M3
    LoRA_W --> M3
    
    M1 --> MM_HF
    M2 --> Map --> QW_HF
    M3 --> Merged
```

**Diagram: Model Conversion Data Flow**

Sources: [scripts/convert_model.py:16](), [scripts/convert_model.py:40](), [scripts/convert_model.py:105]()

---

## Conversion Modes

### 1. PyTorch to MiniMind Transformers
This mode converts native `.pth` weights into a format that utilizes the `MiniMindForCausalLM` class. It registers the model for the Hugging Face `AutoModel` API.

**Key Implementation Details:**
- **AutoClass Registration**: Uses `register_for_auto_class()` for both `MiniMindConfig` and `MiniMindForCausalLM` [scripts/convert_model.py:17-18]().
- **Precision**: Defaults to `torch.float16` but supports any `dtype` [scripts/convert_model.py:16]().
- **Transformers 5.0 Compatibility**: Automatically patches `tokenizer_config.json` and `config.json` to handle `rope_theta` and `tokenizer_class` requirements for newer library versions [scripts/convert_model.py:30-35]().

Sources: [scripts/convert_model.py:16-37]()

### 2. PyTorch to Qwen3 (Ecosystem Compatibility)
To ensure MiniMind models run on third-party engines (vLLM, llama.cpp), this mode maps MiniMind weights to the `Qwen3` (Dense) or `Qwen3Moe` (MoE) architectures.

**Architecture Mapping:**
MiniMind parameters are mapped to a `common_config` compatible with Qwen3:
- `hidden_size`, `num_hidden_layers`, `num_attention_heads`, etc. [scripts/convert_model.py:43-55]().
- **MoE Handling**: If `use_moe` is True, it initializes `Qwen3MoeConfig` [scripts/convert_model.py:64-70]().

**Expert Weight Concatenation (Transformers 5.0+):**
For MoE models in newer Transformers versions, expert weights must be restructured. The script concatenates individual expert projections into unified tensors:
- `gate_up_proj`: Formed by stacking `gate_proj` and `up_proj` across all experts [scripts/convert_model.py:77]().
- `down_proj`: Formed by stacking `down_proj` across all experts [scripts/convert_model.py:78]().

Sources: [scripts/convert_model.py:40-80]()

### 3. LoRA Weight Merging
The `convert_merge_base_lora` function integrates low-rank adapters into the base model weights to produce a standalone `.pth` file.

**Mathematical Operation:**
$W_{merged} = W_{base} + (B \times A)$
Where $A$ and $B$ are the LoRA matrices [model/model_lora.py:64]().

```mermaid
flowchart TD
    Start["convert_merge_base_lora()"] --> Init["Init MiniMindForCausalLM<br/>scripts/convert_model.py:107"]
    Init --> LoadBase["Load Base Weights (.pth)<br/>scripts/convert_model.py:108"]
    LoadBase --> Apply["apply_lora(model)<br/>Injects LoRA layers<br/>scripts/convert_model.py:110"]
    Apply --> Merge["merge_lora(model, lora_path)<br/>scripts/convert_model.py:111"]
    Merge --> LoadL["load_lora(path)<br/>Loads A and B matrices<br/>model/model_lora.py:35"]
    LoadL --> Calc["W_base += (B @ A)<br/>model/model_lora.py:64"]
    Calc --> Save["Save Merged .pth<br/>model/model_lora.py:65"]
```

**Diagram: LoRA Merging Logic (Code Entity Space)**

Sources: [scripts/convert_model.py:105-113](), [model/model_lora.py:56-65]()

---

## Weight Name Mapping

When converting to Qwen3 format, the script ensures the `state_dict` keys align with the expected Transformers naming conventions.

| MiniMind Key (Source) | Qwen3 Key (Target) | Logic |
|-----------------------|--------------------|-------|
| `model.layers.i.mlp.experts.j.gate_proj` | `model.layers.i.mlp.experts.gate_up_proj` | Concatenated (dim=1) [scripts/convert_model.py:77]() |
| `model.layers.i.mlp.experts.j.up_proj` | `model.layers.i.mlp.experts.gate_up_proj` | Concatenated (dim=1) [scripts/convert_model.py:77]() |
| `model.layers.i.mlp.experts.j.down_proj` | `model.layers.i.mlp.experts.down_proj` | Stacked (dim=0) [scripts/convert_model.py:78]() |
| `model.layers.i.mlp.gate.weight` | `model.layers.i.mlp.gate.weight` | Direct Map [scripts/convert_model.py:74]() |

Sources: [scripts/convert_model.py:74-79]()

---

## Tokenizer Compatibility Handling

The conversion process includes a specific fix for Transformers 5.0+ compatibility to ensure the tokenizer loads correctly in downstream applications.

**Logic in `convert_torch2transformers`:**
1. Loads `tokenizer_config.json` [scripts/convert_model.py:91]().
2. Forces `tokenizer_class` to `"PreTrainedTokenizerFast"` [scripts/convert_model.py:92]().
3. Removes `rope_parameters` from `config.json` and sets `rope_theta` directly to prevent version-mismatch errors [scripts/convert_model.py:94]().

Sources: [scripts/convert_model.py:89-95]()

---

## Summary of Functions

| Function | File:Lines | Description |
|----------|------------|-------------|
| `convert_torch2transformers_minimind` | [scripts/convert_model.py:16-37]() | Native MiniMind HF format. |
| `convert_torch2transformers` | [scripts/convert_model.py:40-97]() | Qwen3-compatible HF format. |
| `convert_transformers2torch` | [scripts/convert_model.py:99-102]() | HF directory to native `.pth`. |
| `convert_merge_base_lora` | [scripts/convert_model.py:105-113]() | Merges LoRA into base weights. |
| `convert_jinja_to_json` | [scripts/convert_model.py:115-119]() | Helper for chat templates. |
| `convert_json_to_jinja` | [scripts/convert_model.py:121-125]() | Helper for chat templates. |

Sources: [scripts/convert_model.py:1-127]()

---

# Page: Third-Party Inference Engines

# Third-Party Inference Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_en.md](README_en.md)
- [trainer/rollout_engine.py](trainer/rollout_engine.py)

</details>



This document describes MiniMind's integration with third-party inference engines, enabling deployment across diverse hardware configurations—from high-throughput GPU servers using **vLLM** and **sglang** to CPU-only environments with **llama.cpp** and mobile devices via **MNN**.

MiniMind-3 models are designed with a **Qwen3-compatible architecture** (Dense and MoE variants), which allows them to be seamlessly recognized by the broader LLM ecosystem once converted to the standard Transformers format.

---

## Overview

MiniMind supports several major third-party inference ecosystems, each optimized for different deployment scenarios:

| Engine | Primary Use Case | Key Feature | Format Required |
|--------|------------------|-------------|-----------------|
| **Ollama** | Local development | Simple CLI and desktop integration | Transformers |
| **vLLM** | Production serving | PagedAttention & Continuous Batching | Transformers |
| **sglang** | High-throughput RL | Fast generation for PPO/GRPO rollouts | Transformers |
| **llama.cpp** | CPU/edge deployment | GGUF Quantization (4-bit/8-bit) | GGUF |
| **MNN** | Mobile devices | ARM NEON/Vulkan optimization | Transformers |
| **LLaMA-Factory** | Training/Fine-tuning | Unified GUI for SFT/DPO/PPO | Transformers |

**Sources:** [README_en.md:87-92](), [README_en.md:120-130](), [README_en.md:154-158]()

---

## Inference Engine Architecture

The following diagram illustrates the data flow from native PyTorch checkpoints to various third-party runtimes.

```mermaid
graph TB
    subgraph "Code Entity Space"
        PTH["Native Checkpoint<br/>(out/full_sft.pth)"]
        CONV["convert_model.py<br/>(torch2hf)"]
        TRANS["Transformers Format<br/>(config.json + model.safetensors)"]
        GGUF_CONV["llama.cpp<br/>convert_hf_to_gguf.py"]
    end
    
    subgraph "Third-Party Engines"
        VLLM["vLLM Server<br/>(vllm serve)"]
        SGLANG["sglang Server<br/>(sglang.launch_server)"]
        OLLAMA["Ollama Runtime<br/>(ollama run)"]
        LLAMA_CPP["llama-cli<br/>(GGUF Runtime)"]
        MNN_RT["MNN-LLM<br/>(llm_demo)"]
    end

    PTH -->|"[scripts/convert_model.py]"| CONV
    CONV --> TRANS
    TRANS --> VLLM
    TRANS --> SGLANG
    TRANS --> OLLAMA
    TRANS --> MNN_RT
    TRANS --> GGUF_CONV
    GGUF_CONV --> LLAMA_CPP

    subgraph "High-Throughput Rollout"
        SGLANG -->|"HTTP API"| ROLLOUT["SGLangRolloutEngine<br/>[trainer/rollout_engine.py]"]
        ROLLOUT -->|"GRPO/PPO"| TRAIN["Training Loop"]
    end
```

**Diagram: Model Conversion and Engine Integration Flow**

**Sources:** [README_en.md:129-130](), [trainer/rollout_engine.py:2-3](), [trainer/rollout_engine.py:97-103]()

---

## Integration via Qwen3 Compatibility

The `minimind-3` series adopts an architecture aligned with the `Qwen3` and `Qwen3-MoE` ecosystems. This compatibility is the "bridge" that enables third-party support.

1.  **Dense Models**: Mapped to standard Llama-style Transformers structures.
2.  **MoE Models**: Aligned with `Qwen3-MoE`, specifically removing the `shared_expert` design found in older versions to ensure compatibility with standard MoE implementations in `vLLM` and `transformers`.
3.  **Conversion**: The script `scripts/convert_model.py` maps internal weight names (e.g., `params.bin`) to standard HF names (e.g., `model.layers.0.mlp.down_proj.weight`).

**Sources:** [README_en.md:87-87](), [README_en.md:120-121](), [README_en.md:129-130]()

---

## High-Throughput Rollouts with sglang

For Reinforcement Learning (RLAIF) tasks like **GRPO** or **PPO**, generating thousands of samples (rollouts) is the primary bottleneck. MiniMind provides a pluggable `RolloutEngine` architecture to offload this work to an external `sglang` server.

### sglang Server Setup
Launch the server in a separate process or container:
```bash
python -m sglang.launch_server --model-path ./minimind-3 --attention-backend triton --host 0.0.0.0 --port 8998
```

### Code Integration: SGLangRolloutEngine
The `SGLangRolloutEngine` class in `trainer/rollout_engine.py` communicates with this server via HTTP.

```mermaid
sequenceDiagram
    participant T as "Trainer (train_grpo.py)"
    participant RE as "SGLangRolloutEngine"
    participant S as "sglang Server"
    
    T->>RE: rollout(prompt_ids, num_generations)
    RE->>RE: Remove padding tokens
    RE->>S: POST /generate (JSON payload)
    S-->>RE: Return completion_ids + logprobs
    RE->>RE: Pad results to Tensor
    RE-->>T: RolloutResult (output_ids, logps, completions)
```

**Diagram: High-Throughput Rollout Sequence**

**Sources:** [trainer/rollout_engine.py:1-3](), [trainer/rollout_engine.py:97-124](), [trainer/rollout_engine.py:161-166]()

---

## Engine-Specific Usage Examples

### 1. vLLM (Production Serving)
vLLM is the recommended engine for high-concurrency API serving.
```bash
# Install
pip install vllm

# Serve MiniMind-3
vllm serve ./minimind-3-hf --served-model-name "minimind" --max-model-len 2048
```

### 2. Ollama (Local Desktop)
Ollama is ideal for local chat applications.
```bash
# After converting to HF format and creating a Modelfile
ollama create minimind -f Modelfile
ollama run minimind
```

### 3. llama.cpp (Quantized/CPU)
For running on MacBooks (Metal) or standard CPUs.
```bash
# Convert HF to GGUF
python llama.cpp/convert_hf_to_gguf.py ./minimind-3-hf --outfile minimind.gguf

# Run inference
./llama-cli -m minimind.gguf -p "Once upon a time" -n 128
```

### 4. LLaMA-Factory (Unified Training)
MiniMind-3 can be fine-tuned using LLaMA-Factory's web interface by selecting the `Qwen2` (or `Qwen2MoE`) model type, which matches the MiniMind-3 layer structure.

**Sources:** [README_en.md:92-95](), [README_en.md:154-158]()

---

## Rollout Engine Implementation

The `RolloutEngine` abstract base class allows trainers to switch between local PyTorch generation and remote server generation.

| Class | Implementation Detail | Best For |
|-------|-----------------------|----------|
| `TorchRolloutEngine` | Uses `model.generate()` locally. [trainer/rollout_engine.py:63-95]() | Single-GPU, debugging. |
| `SGLangRolloutEngine` | Uses `requests.post` to a remote server. [trainer/rollout_engine.py:99-155]() | Multi-node, high-throughput RL. |

**Key Functions:**
- `rollout(...)`: Generates completions and calculates `per_token_logps` required for RL loss functions. [trainer/rollout_engine.py:55-56]()
- `compute_per_token_logps(...)`: Extracts the log-probabilities of the generated tokens from the model's logits. [trainer/rollout_engine.py:24-36]()
- `update_policy(...)`: Synchronizes the inference engine with the latest weights from the training policy. [trainer/rollout_engine.py:58-59]()

**Sources:** [trainer/rollout_engine.py:46-59](), [trainer/rollout_engine.py:97-105]()

---

# Page: Production Deployment

# Production Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/with_huggingface.png](images/with_huggingface.png)
- [images/with_modelscope.png](images/with_modelscope.png)

</details>



This document covers best practices and strategies for deploying MiniMind models in production environments. It addresses model registry management, serving configurations, precision handling (float16/bfloat16), and integration patterns for high-availability deployments.

MiniMind's architecture is designed to be compatible with the `Qwen3` and `Qwen3-MoE` ecosystems, facilitating deployment across a wide range of industry-standard inference engines.

---

## Overview

MiniMind supports multiple production deployment pathways, ranging from native Python API servers to highly optimized C++ backends. The primary deployment strategies are:

1.  **Native FastAPI Server**: Using `serve_openai_api.py` for a lightweight, OpenAI-compatible endpoint [scripts/serve_openai_api.py:1-178]().
2.  **High-Throughput Serving**: Leveraging `vLLM` or `sglang` for PagedAttention and continuous batching [README.md:92-95]().
3.  **Edge and Local Deployment**: Utilizing `Ollama`, `llama.cpp`, or `MNN` for CPU-optimized or mobile inference [README.md:92-94]().
4.  **Precision Management**: Balancing throughput and accuracy using `float16`, `bfloat16`, or 4-bit/8-bit quantization.

---

## Model Registry and Distribution

MiniMind models are hosted on major model registries, providing versioned access to checkpoints in both native PyTorch and Transformers formats.

### ModelScope and HuggingFace Collections

The project maintains collections on both **HuggingFace** and **ModelScope**, providing:
*   **Native Checkpoints**: `.pth` files for continued training or native inference [README.md:101-110]().
*   **Transformers Format**: `config.json`, `tokenizer.json`, and `safetensors` for ecosystem compatibility [README.md:120-121]().

| Model Variant | Parameters | Type | Registry Path (HF/MS) |
| :--- | :--- | :--- | :--- |
| **minimind-3** | 64M | Dense | `jingyaogong/minimind-3` |
| **minimind-3-moe** | 198M (A64M) | MoE | `jingyaogong/minimind-3-moe` |
| **minimind2-small** | 26M | Dense | `jingyaogong/minimind2-small` |

**Sources:** [README.md:14-16](), [README.md:53-68](), [README.md:101-110]()

### Model Registry Workflow

The following diagrams illustrate the process of publishing and consuming models from HuggingFace and ModelScope.

#### Publishing to HuggingFace
```mermaid
graph TD
    A[Trained MiniMind Model] --> B{Convert to Transformers Format};
    B --> C[Upload to HuggingFace Hub];
    C --> D[HuggingFace Model Repository];
    D -- "Model ID: jingyaogong/minimind-3" --> E[Inference Application];
    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#afa,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ffc,stroke:#333,stroke-width:2px
```
**HuggingFace Publishing Workflow**: This diagram shows the general flow for publishing a MiniMind model to HuggingFace. The conversion step is typically handled by `scripts/convert_model.py` [scripts/convert_model.py:1-130]() to create the necessary `config.json`, `tokenizer.json`, and `safetensors` files.
Sources: [images/with_huggingface.png:1-84](), [scripts/convert_model.py:1-130]()

#### Publishing to ModelScope
```mermaid
graph TD
    A[Trained MiniMind Model] --> B{Convert to ModelScope Format};
    B --> C[Upload to ModelScope Hub];
    C --> D[ModelScope Model Repository];
    D -- "Model ID: jingyaogong/minimind-3" --> E[Inference Application];
    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#afa,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ffc,stroke:#333,stroke-width:2px
```
**ModelScope Publishing Workflow**: Similar to HuggingFace, this diagram outlines the process for publishing a MiniMind model to ModelScope. The conversion process ensures compatibility with ModelScope's ecosystem.
Sources: [images/with_modelscope.png:1-84](), [scripts/convert_model.py:1-130]()

---

## Serving Configurations

### Native OpenAI-Compatible API

The `serve_openai_api.py` script provides a production-ready FastAPI implementation. It supports advanced features like `reasoning_content` for thinking models and `tool_calls` for agentic workflows [scripts/serve_openai_api.py:127-128]().

#### Data Flow: Client to Model
```mermaid
graph TD
    subgraph "Client Space"
        User["User/App"]
    end

    subgraph "API Server (serve_openai_api.py)"
        FastAPI["FastAPI Route: /v1/chat/completions"]
        ReqModel["ChatRequest Pydantic Model"]
        Streamer["CustomStreamer (Queue-based)"]
    end

    subgraph "Model Space (model/model.py)"
        Tokenizer["AutoTokenizer (BPE + ByteLevel)"]
        LLM["MiniMindForCausalLM / AutoModelForCausalLM"]
    end

    User -->|"POST ChatRequest"| FastAPI
    FastAPI -->|"Validate"| ReqModel
    ReqModel -->|"apply_chat_template"| Tokenizer
    Tokenizer -->|"input_ids"| LLM
    LLM -->|"generate()"| Streamer
    Streamer -->|"SSE Stream"| User
```
**System to Code Entity Mapping**: This diagram illustrates how the `ChatRequest` class [scripts/serve_openai_api.py:49-57]() validates incoming JSON, which is then processed by the `AutoTokenizer` [scripts/serve_openai_api.py:46-46]() before reaching the `MiniMindForCausalLM` [model/model.py:284-284]() generation logic.

**Sources:** [scripts/serve_openai_api.py:49-110](), [scripts/serve_openai_api.py:113-159](), [model/model.py:284-284]()

### Precision and Hardware Handling

For production, precision choice is critical for the memory-performance tradeoff:

*   **bfloat16 (Recommended)**: Best for NVIDIA Ampere+ (3090/4090/A100). It offers the same dynamic range as float32, preventing overflow during long-context generation [README.md:144-145]().
*   **float16**: Standard for older GPUs. Requires `GradScaler` during training but can be used directly in inference [README.md:92-93]().
*   **Quantization (4-bit/8-bit)**: Essential for deploying the 198M MoE model on low-VRAM devices. Supported via `llama.cpp` (GGUF) or `MNN` [README.md:92-94]().

**Sources:** [README.md:38-40](), [README.md:92-95]()

---

## Production Deployment Architecture

In a high-availability environment, MiniMind models are typically deployed behind a load balancer with multiple inference workers.

```mermaid
graph LR
    subgraph "External Access"
        LB["Load Balancer (Nginx/HAProxy)"]
    end

    subgraph "Inference Cluster"
        Worker1["Worker 1: vLLM/sglang"]
        Worker2["Worker 2: serve_openai_api.py"]
        Worker3["Worker 3: Ollama"]
    end

    subgraph "Model Management"
        Registry["Model Registry (HuggingFace/ModelScope)"]
        Converter["scripts/convert_model.py"]
    end

    Registry -->|"Download"| Converter
    Converter -->|"Transformers Format"| Worker1
    Converter -->|"Native .pth"| Worker2
    Converter -->|"GGUF/Qwen3 Format"| Worker3

    LB --> Worker1
    LB --> Worker2
    LB --> Worker3
```
**Production Pipeline**: This diagram shows the role of `scripts/convert_model.py` [scripts/convert_model.py:1-130]() in transforming native `.pth` checkpoints into various formats required by different production workers.

**Sources:** [README.md:87-95](), [scripts/convert_model.py:1-130]()

---

## Best Practices for Production

### 1. Model Format Conversion
Always use `scripts/convert_model.py` to prepare models for the target environment. It supports three critical modes:
*   **Mode 0**: Native `.pth` to MiniMind-Transformers format [scripts/convert_model.py:128-129]().
*   **Mode 1**: Native `.pth` to standard `Qwen3` format for maximum compatibility with `vLLM` and `llama.cpp` [scripts/convert_model.py:128-129]().
*   **Mode 2**: Merging LoRA weights into the base model for zero-overhead inference [scripts/convert_model.py:129-129]().

### 2. Context Extension
For applications requiring long-text processing (up to 32k tokens), enable `YaRN` (Yet another RoPE extensioN) by setting the `inference_rope_scaling` flag in the server or evaluation scripts [README.md:94-95]().

### 3. Monitoring and Observability
Integrate with `WandB` or `SwanLab` (domestic alternative) during the fine-tuning phase to track model performance metrics [README.md:144-145](). For live inference, the `serve_openai_api.py` provides structured logs that can be ingested by monitoring stacks [scripts/serve_openai_api.py:158-159]().

### 4. Precision Selection
Use `torch.compile` where supported (Linux/CUDA) to optimize the model's computation graph, potentially increasing inference speed by 20-30% [README.md:92-93]().

**Sources:** [README.md:87-97](), [scripts/convert_model.py:1-130](), [scripts/serve_openai_api.py:1-178](), [README.md:144-145]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



This document covers advanced training infrastructure and optimization techniques used in the MiniMind framework. These features enable efficient training on consumer hardware while maintaining production-grade capabilities. Topics include checkpoint persistence with cross-GPU recovery, mixed precision training for memory optimization, gradient management for training stability, learning rate scheduling, distributed training coordination, and experiment tracking integration.

For basic training workflows, see [Training Pipeline](#5). For specific training stages like pretraining or fine-tuning, see sections [Pretraining](#5.2) through [Reasoning Model Training](#5.6). For reinforcement learning techniques, see [Preference Alignment and Reinforcement Learning](#6).

## Overview of Training Infrastructure

The MiniMind training infrastructure provides a complete set of utilities that handle the complexities of modern deep learning training. These components work together to enable:

- **Robust checkpointing** with automatic recovery and cross-GPU migration via `lm_checkpoint`.
- **Memory-efficient training** through mixed precision (`autocast_ctx`) and gradient accumulation.
- **Stable optimization** via gradient clipping and adaptive learning rates (`get_lr`).
- **Multi-GPU scaling** with distributed data parallelism (`init_distributed_mode`).
- **Experiment reproducibility** through seed management (`setup_seed`) and metric logging.

### System Interaction Diagram

This diagram illustrates how the high-level training concepts map to specific entities in the `trainer/` module.

```mermaid
graph TB
    subgraph "Natural Language Space"
        DistTrain["Distributed Training"]
        CheckMgmt["Checkpoint Management"]
        OptTech["Optimization Techniques"]
        ExpTrack["Experiment Tracking"]
        SeedMgmt["Seed Management"]
    end

    subgraph "Code Entity Space (trainer/)"
        init_dist["init_distributed_mode()"]
        setup_s["setup_seed()"]
        lm_ckp["lm_checkpoint()"]
        skip_s["SkipBatchSampler"]
        get_lrv["get_lr()"]
        logger_v["Logger()"]
    end

    DistTrain --> init_dist
    SeedMgmt --> setup_s
    CheckMgmt --> lm_ckp
    CheckMgmt --> skip_s
    OptTech --> get_lrv
    ExpTrack --> logger_v

    style init_dist stroke-dasharray: 5 5
    style lm_ckp stroke-dasharray: 5 5
```
**Diagram: Mapping Concepts to trainer_utils.py**

Sources: [trainer/trainer_utils.py:1-160]()

---

## Checkpoint Management

The checkpoint system provides comprehensive training state persistence with atomic writes, cross-GPU recovery, and experiment tracker integration. The `lm_checkpoint()` function handles both saving and loading operations through a unified interface [trainer/trainer_utils.py:63-116]().

### Checkpoint Storage Strategy

Two checkpoint files are maintained for each training run:

| File Type | Naming Pattern | Contents | Purpose |
|-----------|---------------|----------|---------|
| **Deployment Model** | `{weight}_{dim}{moe}.pth` | Model weights (half-precision) | Direct deployment and inference |
| **Resume Checkpoint** | `{weight}_{dim}{moe}_resume.pth` | Full training state | Resuming interrupted training |

The deployment model contains only `state_dict` in half-precision format [trainer/trainer_utils.py:72-73](). The resume checkpoint includes the optimizer state, epoch, step, and `world_size` [trainer/trainer_utils.py:85-92]().

### Saving and Loading Mechanism

The system handles DDP-wrapped models automatically by unwrapping them before saving [trainer/trainer_utils.py:70-71](). It uses atomic `os.replace` to ensure files are never partially written [trainer/trainer_utils.py:76]().

When resuming, the system automatically adjusts the `step` counter if the number of GPUs (`world_size`) has changed between runs [trainer/trainer_utils.py:110-114](). To resume from the exact batch, `SkipBatchSampler` is used to discard already-processed batches [trainer/trainer_utils.py:134-157]().

For details, see [Checkpoint Management](#9.1).

Sources: [trainer/trainer_utils.py:63-116](), [trainer/trainer_utils.py:134-157]()

---

## Mixed Precision Training

Mixed precision training reduces memory consumption and accelerates computation by using lower-precision floating-point formats (FP16 or BF16) for most operations while maintaining FP32 precision for critical computations.

In MiniMind, model weights are converted to half-precision (`.half()`) during checkpoint saving to optimize storage and inference speed [trainer/trainer_utils.py:73](). During evaluation, models are also typically loaded in half-precision.

| Feature | Implementation | File Reference |
|---------|----------------|----------------|
| **Weight Conversion** | `state_dict.half().cpu()` | [trainer/trainer_utils.py:73]() |
| **Reward Model** | `dtype=torch.float16` | [trainer/trainer_utils.py:161-163]() |

For details, see [Mixed Precision Training](#9.2).

Sources: [trainer/trainer_utils.py:73-75](), [trainer/trainer_utils.py:161-164]()

---

## Gradient Accumulation and Clipping

### Gradient Accumulation
Gradient accumulation simulates larger batch sizes by accumulating gradients over multiple steps before performing an optimizer step. This is essential for training on GPUs with limited VRAM.

### Gradient Clipping
To prevent exploding gradients, gradient clipping is applied to model parameters. This ensures training stability, especially in reinforcement learning stages like PPO or GRPO where policy updates can be volatile.

For details, see [Gradient Accumulation and Clipping](#9.3).

Sources: [trainer/trainer_utils.py:12-14]()

---

## Learning Rate Scheduling

The MiniMind framework implements a cosine annealing schedule with a floor of 10% of the initial learning rate.

```python
def get_lr(current_step, total_steps, lr):
    return lr*(0.1 + 0.45*(1 + math.cos(math.pi * current_step / total_steps)))
```
Sources: [trainer/trainer_utils.py:40-41]()

This function calculates the learning rate for any given step, providing a smooth decay from the initial value down to a minimum of `0.1 * lr`. This decay helps the model converge to better local minima compared to fixed step decay.

For details, see [Learning Rate Scheduling](#9.4).

Sources: [trainer/trainer_utils.py:40-41]()

---

## Distributed Training Setup

MiniMind supports multi-GPU training using PyTorch's `DistributedDataParallel` (DDP) and the NCCL backend.

### Distributed Workflow

```mermaid
graph LR
    subgraph "Process Initialization"
        init_dist["init_distributed_mode()"]
        set_device["torch.cuda.set_device()"]
    end

    subgraph "Data & Model"
        sampler["DistributedSampler"]
        ddp_wrap["DistributedDataParallel"]
    end

    init_dist --> set_device
    set_device --> sampler
    sampler --> ddp_wrap
```
**Diagram: Distributed Training Initialization**

Key components include:
- **`init_distributed_mode`**: Initializes the process group using the `nccl` backend and sets the local CUDA device [trainer/trainer_utils.py:44-51]().
- **`DistributedSampler`**: Utilized in training scripts to ensure each GPU process sees a unique subset of the data.
- **`is_main_process`**: Utility to restrict logging and saving to rank 0 [trainer/trainer_utils.py:31-32]().

For details, see [Distributed Training Setup](#9.5).

Sources: [trainer/trainer_utils.py:31-51]()

---

## Experiment Tracking

MiniMind integrates with `wandb` (Weights & Biases) for real-time metric visualization.

### Tracked Metrics
- **Loss Components**: `loss`, `logits_loss`, and `aux_loss` (for MoE models).
- **Optimization**: `learning_rate` and step progress.
- **Persistence**: The `wandb_id` is captured and stored in the `resume_data` dictionary during checkpointing to allow seamless run resumption [trainer/trainer_utils.py:77-92]().

For details, see [Experiment Tracking](#9.6).

Sources: [trainer/trainer_utils.py:77-92]()

---

# Page: Checkpoint Management

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



## Purpose and Scope

This document details the checkpoint management system in MiniMind, which enables training resumption, experiment tracking, and model versioning. The system implements a dual-checkpoint strategy: one file for final model weights and another for complete training state including optimizer, epoch, step, and experiment tracking information.

For information about the overall training infrastructure, see [Training Infrastructure](#5.1). For deployment and model format conversion, see [Model Format Conversion](#8.2).

## Overview

MiniMind's checkpoint system is implemented primarily in the `lm_checkpoint` function in [trainer/trainer_utils.py:65-118]() and is integrated into all training scripts. The system supports:

- **Dual checkpoint formats**: Final model weights (`.pth`) and resumable training state (`_resume.pth`) [trainer/trainer_utils.py:68-69]().
- **Step-level resumption**: Resume from exact training step using `SkipBatchSampler` [trainer/trainer_utils.py:136-160]().
- **Distributed training compatibility**: Automatic step conversion when GPU count changes [trainer/trainer_utils.py:112-116]().
- **Experiment tracking integration**: Preserves `wandb_id` for seamless resumption [trainer/trainer_utils.py:79-93]().
- **Atomic file operations**: Uses temporary files and `os.replace()` to prevent corruption [trainer/trainer_utils.py:76-78]().

Sources: [trainer/trainer_utils.py:65-118]()

## Checkpoint File Structure

### File Naming Convention

The checkpoint system generates files with the following naming pattern:

```
{save_dir}/{weight}_{hidden_size}{moe_path}.pth           # Final model weights
{save_dir}/{weight}_{hidden_size}{moe_path}_resume.pth    # Resume state
```

**Components**:
- `save_dir`: Configurable checkpoint directory (default: `../checkpoints`) [trainer/trainer_utils.py:65]().
- `weight`: Training stage identifier (e.g., `pretrain`, `full_sft`, `dpo`, `ppo_actor`) [trainer/trainer_utils.py:65]().
- `hidden_size`: Model dimension from `lm_config.hidden_size` [trainer/trainer_utils.py:68]().
- `moe_path`: `"_moe"` if `lm_config.use_moe` is True, otherwise empty string [trainer/trainer_utils.py:67]().

Sources: [trainer/trainer_utils.py:65-69]()

### Checkpoint Content Structure

MiniMind separates inference-ready weights from training metadata to optimize storage and loading times.

**Code-to-Entity Mapping: Checkpoint Contents**
```mermaid
graph TB
    subgraph "Final Weights (.pth)"
        FINAL["'state_dict'<br/>━━━━━━━━━━━━━<br/>Half precision (FP16)<br/>CPU tensors<br/>Only model parameters"]
    end
    
    subgraph "Resume State (_resume.pth)"
        RESUME_MODEL["'model': state_dict<br/>(FP16 CPU)"]
        RESUME_OPT["'optimizer': optimizer.state_dict()<br/>(Full precision buffers)"]
        RESUME_EPOCH["'epoch': int"]
        RESUME_STEP["'step': int"]
        RESUME_WS["'world_size': int"]
        RESUME_WANDB["'wandb_id': str/None"]
        RESUME_EXTRA["**kwargs<br/>━━━━━━━━━━━━━<br/>'scaler': GradScaler<br/>'critic': Critic model<br/>'ref_model': Reference"]
        
        RESUME_MODEL --> RESUME_DATA
        RESUME_OPT --> RESUME_DATA
        RESUME_EPOCH --> RESUME_DATA
        RESUME_STEP --> RESUME_DATA
        RESUME_WS --> RESUME_DATA
        RESUME_WANDB --> RESUME_DATA
        RESUME_EXTRA --> RESUME_DATA
        
        RESUME_DATA["resume_data (dict)"]
    end
```

Sources: [trainer/trainer_utils.py:74-105]()

## The lm_checkpoint Function

### Function Logic Flow

The `lm_checkpoint` function operates in two modes: **Save** (when `model` is provided) and **Load** (when `model` is `None`).

**Code-to-Entity Mapping: lm_checkpoint Logic**
```mermaid
graph LR
    CALL["lm_checkpoint()"]
    
    CALL --> DECISION{"model is None?"}
    
    DECISION -->|"No (Save Mode)"| SAVE_MODE["SAVE MODE<br/>━━━━━━━━━━━━━<br/>1. Extract state_dict<br/>2. half().cpu() conversion<br/>3. Atomic save to .pth<br/>4. Capture wandb_id<br/>5. Atomic save to _resume.pth"]
    
    DECISION -->|"Yes (Load Mode)"| LOAD_MODE["LOAD MODE<br/>━━━━━━━━━━━━━<br/>1. Check resume_path exists<br/>2. torch.load(map_location='cpu')<br/>3. Adjust step for world_size<br/>4. Return ckp_data"]
    
    LOAD_MODE --> RETURN_DATA["Return dict or None"]
```

Sources: [trainer/trainer_utils.py:65-118]()

### Save Mode Implementation

1.  **State Extraction**: The function unwraps `DistributedDataParallel` and `_orig_mod` (from `torch.compile`) to access the raw model [trainer/trainer_utils.py:72-73]().
2.  **Precision Conversion**: Weights are converted to `.half().cpu()` to minimize disk usage and avoid OOM during the save process [trainer/trainer_utils.py:75]().
3.  **Atomic Write**: Files are saved with a `.tmp` suffix first, then renamed using `os.replace()`. This ensures that a crash during writing doesn't leave a corrupted checkpoint [trainer/trainer_utils.py:76-78](), [trainer/trainer_utils.py:106-108]().
4.  **WandB Persistence**: It extracts the `run.id` from the `wandb` object to allow the training run to be resumed in the same experiment log [trainer/trainer_utils.py:79-85]().

Sources: [trainer/trainer_utils.py:72-109]()

### Load Mode Implementation

When loading, the function handles **Dynamic World Size Scaling**. If the number of GPUs changes (e.g., from 2 to 4), the training step is scaled proportionally: `ckp_data['step'] = ckp_data['step'] * saved_ws // current_ws` [trainer/trainer_utils.py:112-116]().

Sources: [trainer/trainer_utils.py:110-118]()

## Step-Level Resumption with SkipBatchSampler

MiniMind supports mid-epoch restarts using the `SkipBatchSampler`. This prevents re-processing data already seen by the model in a partially completed epoch.

### SkipBatchSampler Implementation

The `SkipBatchSampler` wraps a standard `Sampler` and silently consumes indices until the `skip_batches` count is reached [trainer/trainer_utils.py:136-156]().

```python
class SkipBatchSampler(Sampler):
    def __init__(self, sampler, batch_size, skip_batches=0):
        self.sampler = sampler
        self.batch_size = batch_size
        self.skip_batches = skip_batches

    def __iter__(self):
        batch = []
        skipped = 0
        for idx in self.sampler:
            batch.append(idx)
            if len(batch) == self.batch_size:
                if skipped < self.skip_batches:
                    skipped += 1
                    batch = []
                    continue
                yield batch
                batch = []
```

Sources: [trainer/trainer_utils.py:136-160]()

### Usage in Training Loop

In training scripts (e.g., `train_pretrain.py`), if a checkpoint is detected and the `from_resume` flag is set, `lm_checkpoint` is called to retrieve `ckp_data` [trainer/train_pretrain.py:117](). If resumption is active, the `wandb_id` is retrieved to continue the specific experiment run [trainer/train_pretrain.py:128-131]().

Sources: [trainer/trainer_utils.py:136-160](), [trainer/train_pretrain.py:117-131]()

## Model Initialization

The `init_model` utility function simplifies the loading of specific weights (like `pretrain` or `full_sft`) into a fresh model instance [trainer/trainer_utils.py:121-133]().

1.  **Tokenizer**: Loads the tokenizer from `tokenizer_path` [trainer/trainer_utils.py:122]().
2.  **Model**: Instantiates `MiniMindForCausalLM` with the provided `lm_config` [trainer/trainer_utils.py:123]().
3.  **Weights**: If `from_weight` is not `'none'`, it loads the `.pth` file from the `save_dir` using `model.load_state_dict(..., strict=False)` [trainer/trainer_utils.py:125-129]().
4.  **Logging**: Calculates and prints total and trainable parameters using `get_model_params` [trainer/trainer_utils.py:131-132]().

Sources: [trainer/trainer_utils.py:121-133](), [trainer/trainer_utils.py:20-30]()

---

# Page: Mixed Precision Training

# Mixed Precision Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer/train_full_sft.py](trainer/train_full_sft.py)
- [trainer/train_pretrain.py](trainer/train_pretrain.py)

</details>



## Purpose and Scope

This document explains the mixed precision training system in MiniMind, which enables memory-efficient training by using lower-precision floating-point formats (`bfloat16` or `float16`) instead of full `float32` precision. Mixed precision training reduces memory consumption by approximately 50% for model weights and activations while maintaining model accuracy, making it possible to train larger models or use larger batch sizes on consumer hardware.

The implementation relies on PyTorch's Automatic Mixed Precision (AMP) suite, specifically `torch.cuda.amp.autocast` and `torch.cuda.amp.GradScaler`.

Sources: [trainer/train_full_sft.py:91-123](), [trainer/train_pretrain.py:90-122]()

---

## Mixed Precision Training System Architecture

The following diagram illustrates how mixed precision training components integrate into the MiniMind training pipeline:

```mermaid
graph TB
    subgraph "Configuration Layer"
        ArgParser["argparse.ArgumentParser<br/>--dtype argument"]
        DtypeChoice{"dtype choice"}
        BF16["torch.bfloat16<br/>default choice"]
        FP16["torch.float16<br/>requires GradScaler"]
    end
    
    subgraph "Precision Context Setup"
        DeviceCheck{"device == 'cuda'?"}
        AutocastCtx["torch.cuda.amp.autocast<br/>autocast_ctx"]
        NullCtx["nullcontext()<br/>CPU fallback"]
        
        ScalerInit["torch.cuda.amp.GradScaler<br/>enabled=(dtype=='float16')"]
    end
    
    subgraph "Training Loop Components"
        ForwardPass["Forward Pass<br/>with autocast_ctx"]
        LossCalc["Loss Calculation<br/>automatic dtype casting"]
        ScaledBackward["scaler.scale(loss).backward()<br/>scaled gradients"]
        UnscaleGrads["scaler.unscale_(optimizer)<br/>before grad clipping"]
        GradClip["torch.nn.utils.clip_grad_norm_<br/>gradient clipping"]
        ScalerStep["scaler.step(optimizer)<br/>conditional update"]
        ScalerUpdate["scaler.update()<br/>adjust scale factor"]
    end
    
    subgraph "Checkpoint System"
        ModelSave["model.state_dict()<br/>full precision weights"]
        HalfConvert["v.half().cpu()<br/>convert to FP16"]
        ScalerState["scaler.state_dict()<br/>persist scale factor"]
        CheckpointFile["checkpoint.pth<br/>resume training"]
    end
    
    ArgParser --> DtypeChoice
    DtypeChoice -->|"bfloat16"| BF16
    DtypeChoice -->|"float16"| FP16
    
    BF16 --> DeviceCheck
    FP16 --> DeviceCheck
    DeviceCheck -->|"Yes"| AutocastCtx
    DeviceCheck -->|"No"| NullCtx
    
    FP16 --> ScalerInit
    
    AutocastCtx --> ForwardPass
    ForwardPass --> LossCalc
    LossCalc --> ScaledBackward
    
    ScaledBackward --> UnscaleGrads
    UnscaleGrads --> GradClip
    GradClip --> ScalerStep
    ScalerStep --> ScalerUpdate
    
    ScalerUpdate --> ModelSave
    ModelSave --> HalfConvert
    ScalerInit --> ScalerState
    HalfConvert --> CheckpointFile
    ScalerState --> CheckpointFile
```

**Analysis**: The system consists of four layers: (1) Configuration parsing determines the `dtype`, (2) Context setup creates `autocast_ctx` and `GradScaler` instances, (3) Training loop applies mixed precision to forward/backward passes, and (4) Checkpoint system persists both weights and scaler state.

Sources: [trainer/train_full_sft.py:35-47](), [trainer/train_full_sft.py:122-123](), [trainer/train_pretrain.py:35-47]()

---

## Data Type Configuration System

MiniMind supports two mixed precision modes through the `--dtype` command-line argument.

| Data Type | Bits | Range | Precision | GradScaler | Default | Use Case |
|-----------|------|-------|-----------|------------|---------|----------|
| **bfloat16** | 16 | Same as float32 | Lower mantissa | Not required | ✓ | Stable training, modern GPUs (Ampere+) |
| **float16** | 16 | Smaller than float32 | Higher mantissa | Required | | Older GPUs, memory-critical scenarios |

### Configuration Implementation

The `dtype` is resolved at runtime based on the training script arguments.

```mermaid
graph LR
    subgraph "Argument Parsing"
        CLI["Command Line<br/>--dtype bfloat16"]
        ArgParse["args.dtype<br/>Line 83 (SFT), 82 (Pretrain)"]
    end
    
    subgraph "Type Resolution"
        TypeMap{"dtype string"}
        BF16Type["torch.bfloat16<br/>Line 114 (SFT), 113 (Pretrain)"]
        FP16Type["torch.float16<br/>Line 114 (SFT), 113 (Pretrain)"]
    end
    
    subgraph "Context Creation"
        AutocastInit["torch.cuda.amp.autocast<br/>dtype=dtype<br/>Line 115 (SFT), 114 (Pretrain)"]
    end
    
    CLI --> ArgParse
    ArgParse --> TypeMap
    TypeMap -->|"'bfloat16'"| BF16Type
    TypeMap -->|"'float16'"| FP16Type
    BF16Type --> AutocastInit
    FP16Type --> AutocastInit
```

**Implementation Details**:
- **Dtype Selection**: The script checks `args.dtype` and assigns `torch.bfloat16` or `torch.float16` [trainer/train_full_sft.py:114](), [trainer/train_pretrain.py:113]().
- **Context Manager**: An `autocast_ctx` is created using `torch.cuda.amp.autocast(dtype=dtype)` if a CUDA device is detected, otherwise falling back to `nullcontext()` [trainer/train_full_sft.py:115](), [trainer/train_pretrain.py:114]().

Sources: [trainer/train_full_sft.py:83](), [trainer/train_full_sft.py:114-115](), [trainer/train_pretrain.py:82](), [trainer/train_pretrain.py:113-114]()

---

## GradScaler for Float16 Stability

The `GradScaler` is used to prevent gradient underflow, a common issue in `float16` training where small gradient values become zero.

### GradScaler Workflow in MiniMind

1.  **Scaling**: The loss is scaled before the backward pass [trainer/train_full_sft.py:39](), [trainer/train_pretrain.py:39]().
2.  **Unscaling**: Before gradient clipping, gradients must be unscaled to their original magnitude [trainer/train_full_sft.py:42](), [trainer/train_pretrain.py:42]().
3.  **Clipping**: `torch.nn.utils.clip_grad_norm_` is applied to the unscaled gradients [trainer/train_full_sft.py:43](), [trainer/train_pretrain.py:43]().
4.  **Stepping**: The optimizer updates weights via `scaler.step(optimizer)` [trainer/train_full_sft.py:45](), [trainer/train_pretrain.py:45]().
5.  **Updating**: The scale factor is updated for the next iteration [trainer/train_full_sft.py:46](), [trainer/train_pretrain.py:46]().

**Note on bfloat16**: While `GradScaler` is initialized in all scripts, it is effectively a no-op when using `bfloat16` because `bfloat16` has the same dynamic range as `float32`, making gradient scaling unnecessary.

Sources: [trainer/train_full_sft.py:39-46](), [trainer/train_pretrain.py:39-46]()

---

## Autocast Context Manager

The `autocast_ctx` context manager wraps the forward pass and loss calculation to automatically cast operations to the target `dtype`.

### Scope of Autocast
In `train_epoch`, the context covers:
- **Model Forward Pass**: `res = model(input_ids, labels=labels)` [trainer/train_full_sft.py:34](), [trainer/train_pretrain.py:34]().
- **Loss Aggregation**: `loss = res.loss + res.aux_loss` [trainer/train_full_sft.py:35](), [trainer/train_pretrain.py:35]().
- **Accumulation Normalization**: `loss = loss / args.accumulation_steps` [trainer/train_full_sft.py:36](), [trainer/train_pretrain.py:36]().

```mermaid
graph TD
    Start["train_epoch Step"] --> Autocast["with autocast_ctx:"]
    Autocast --> Forward["model(input_ids, labels)"]
    Forward --> Loss["loss = res.loss + res.aux_loss"]
    Loss --> Norm["loss /= accumulation_steps"]
    Norm --> ExitAutocast["End Context"]
    ExitAutocast --> Backward["scaler.scale(loss).backward()"]
```

By keeping the backward pass outside the `autocast` block, PyTorch handles the gradient precision automatically based on the forward pass's recorded operations.

Sources: [trainer/train_full_sft.py:33-39](), [trainer/train_pretrain.py:33-39]()

---

## Numerical Stability Considerations

### Gradient Accumulation and Clipping
When using `accumulation_steps > 1`, the scaler operations are only performed at the end of the accumulation cycle. This ensures that gradients are fully accumulated before being unscaled and clipped.

- **Unscale before Clip**: It is mandatory to call `scaler.unscale_(optimizer)` [trainer/train_full_sft.py:42]() before `clip_grad_norm_` [trainer/train_full_sft.py:43](). Clipping scaled gradients would lead to incorrect weight updates.
- **Zero Grad**: The optimizer is cleared with `set_to_none=True` [trainer/train_full_sft.py:48]() to save memory by deleting the gradient tensors instead of setting them to zero.

### Checkpoint Precision
During saving, model weights are explicitly converted to half-precision (`.half()`) to minimize disk space [trainer/train_full_sft.py:66](). However, the training state (optimizer and scaler) is preserved in full precision within the `_resume.pth` file via `lm_checkpoint` to ensure numerical continuity upon resumption.

Sources: [trainer/train_full_sft.py:41-48](), [trainer/train_full_sft.py:66-68](), [trainer/train_pretrain.py:41-48]()

---

# Page: Gradient Accumulation and Clipping

# Gradient Accumulation and Clipping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer/train_dpo.py](trainer/train_dpo.py)
- [trainer/train_full_sft.py](trainer/train_full_sft.py)

</details>



## Purpose and Scope

This document details the implementation of **gradient accumulation** and **gradient clipping** within the MiniMind framework. These techniques are essential for training Large Language Models (LLMs) on consumer hardware. Gradient accumulation allows simulating larger batch sizes (e.g., 128 or 256) than a single GPU's VRAM can physically hold, while gradient clipping ensures numerical stability by preventing "exploding gradients" during backpropagation. These mechanisms are integrated into all primary training scripts, including `train_full_sft.py` [trainer/train_full_sft.py:1-108]() and `train_dpo.py` [trainer/train_dpo.py:1-120]().

Sources:
[trainer/train_full_sft.py:1-108]()
[trainer/train_dpo.py:1-120]()

---

## Gradient Accumulation

### Concept and Mechanism

Gradient accumulation divides a large logical batch into several smaller physical micro-batches. Gradients are calculated for each micro-batch and summed (accumulated) in the model parameters' `.grad` buffers. The optimizer update is deferred until a specified number of steps (`accumulation_steps`) have been completed.

```mermaid
graph TD
    subgraph "Training Loop (train_epoch)"
        Batch["Fetch Micro-batch<br/>(input_ids, labels)"]
        Forward["Model Forward Pass<br/>(autocast_ctx)"]
        LossCalc["Compute Loss<br/>(loss + aux_loss)"]
        Normalize["Normalize Loss<br/>loss / accumulation_steps"]
        Backward["Backward Pass<br/>scaler.scale(loss).backward()"]
        
        CheckStep{"step % accumulation_steps == 0<br/>or step == iters?"}
        
        Update["Perform Optimizer Step<br/>(Clip, Step, Update, Zero)"]
        Skip["Continue Accumulating"]
        
        Batch --> Forward --> LossCalc --> Normalize --> Backward --> CheckStep
        CheckStep -- "Yes" --> Update
        CheckStep -- "No" --> Skip
    end
```
**Diagram: Gradient Accumulation Logic Flow**

Sources:
[trainer/train_full_sft.py:27-50]()
[trainer/train_dpo.py:56-93]()

### Implementation Details

The implementation relies on two key actions:
1.  **Loss Scaling**: To ensure the average gradient remains consistent regardless of the number of accumulation steps, the loss is divided by `args.accumulation_steps` before the backward pass [trainer/train_full_sft.py:38](). In DPO, this applies to the combined DPO and auxiliary loss [trainer/train_dpo.py:83]().
2.  **Conditional Update**: The `optimizer.step()` and `optimizer.zero_grad()` calls are wrapped in a conditional block that only executes when the current step is a multiple of the accumulation target, or at the very last step of the epoch [trainer/train_full_sft.py:40]().

| Variable | Code Entity | Purpose |
| :--- | :--- | :--- |
| `accumulation_steps` | `args.accumulation_steps` | User-defined multiplier for effective batch size [trainer/train_full_sft.py:85](). |
| `loss` | `res.loss + res.aux_loss` | Total loss (Language Modeling + MoE Load Balancing) [trainer/train_full_sft.py:37](). For DPO, `dpo_loss_val + outputs.aux_loss` [trainer/train_dpo.py:82](). |
| `set_to_none=True` | `optimizer.zero_grad(set_to_none=True)` | Memory optimization to delete grad tensors instead of zeroing [trainer/train_full_sft.py:48](). |

Sources:
[trainer/train_full_sft.py:37-48]()
[trainer/train_dpo.py:82-92]()

---

## Gradient Clipping

### Purpose and Importance

In deep transformer architectures like MiniMind, gradients can occasionally grow exponentially (exploding gradients), leading to `NaN` values in weights and training collapse. Gradient clipping rescales the gradients if their global norm exceeds a predefined threshold (`grad_clip`).

### Implementation with Mixed Precision

In MiniMind, gradient clipping is tightly coupled with `torch.cuda.amp.GradScaler` to handle mixed-precision training (FP16/BF16). 

**Critical Step: Unscaling**
Because `GradScaler` multiplies the loss by a scale factor to prevent underflow, the gradients in the model are initially "scaled." They must be "unscaled" to their original magnitude before the norm is calculated for clipping using `scaler.unscale_(optimizer)` [trainer/train_full_sft.py:42]().

```mermaid
graph LR
    subgraph "Code Execution Space"
        BCK["scaler.scale(loss).backward()"]
        UNS["scaler.unscale_(optimizer)"]
        CLP["torch.nn.utils.clip_grad_norm_"]
        STP["scaler.step(optimizer)"]
        UPD["scaler.update()"]
        ZERO["optimizer.zero_grad(set_to_none=True)"]
    end

    BCK --> UNS
    UNS --> CLP
    CLP --> STP
    STP --> UPD
    UPD --> ZERO
    
    style UNS stroke-width:4px
    style CLP stroke-width:4px
```
**Diagram: Sequence of Operations for Stable Updates**

Sources:
[trainer/train_full_sft.py:39-48]()
[trainer/train_dpo.py:85-92]()

### Implementation Code
The following logic is standard across MiniMind trainers [trainer/train_full_sft.py:40-48]():
```python
if step % args.accumulation_steps == 0 or step == iters:
    scaler.unscale_(optimizer)
    torch.nn.utils.clip_grad_norm_(model.parameters(), args.grad_clip)

    scaler.step(optimizer)
    scaler.update()

    optimizer.zero_grad(set_to_none=True)
```

Sources:
[trainer/train_full_sft.py:40-48]()

---

## Handling Epoch Boundaries

A common edge case in gradient accumulation is when the total number of iterations in an epoch is not perfectly divisible by `accumulation_steps`. MiniMind handles this by performing a final "cleanup" update at the end of the `train_epoch` loop to ensure no residual gradients are lost. This is implicitly handled by the condition `step == iters` in the `if` statement that triggers the optimizer step [trainer/train_full_sft.py:40](). This ensures that even if `step % args.accumulation_steps != 0`, the optimizer step is performed on the last iteration of the epoch.

Sources:
[trainer/train_full_sft.py:40]()
[trainer/train_dpo.py:87]()

---

## Configuration and Best Practices

### Parameters Summary
| Parameter | CLI Argument | Default | Script Context |
| :--- | :--- | :--- | :--- |
| Accumulation Steps | `--accumulation_steps` | `1` | [trainer/train_full_sft.py:85]() |
| Grad Clip Threshold | `--grad_clip` | `1.0` | [trainer/train_full_sft.py:86]() |

### Recommendations
1.  **Effective Batch Size**: The true batch size is `batch_size * accumulation_steps * world_size`.
2.  **Memory Efficiency**: Using `set_to_none=True` in `optimizer.zero_grad()` [trainer/train_full_sft.py:48]() reduces memory pressure by allowing the VRAM occupied by gradients to be freed rather than just overwritten with zeros.
3.  **Stability**: If the training loss frequently spikes or returns `NaN`, consider lowering `--grad_clip` to `0.5` or increasing `accumulation_steps` to smooth out gradient estimates.
4.  **DPO Specifics**: In `train_dpo.py`, gradient clipping is applied to the combined gradients of the policy model derived from both the DPO loss and the MoE auxiliary loss [trainer/train_dpo.py:82-92]().

Sources:
[trainer/train_full_sft.py:85-86]()
[trainer/train_dpo.py:132-133]()

---

# Page: Learning Rate Scheduling

# Learning Rate Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer/train_grpo.py](trainer/train_grpo.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



## Purpose and Scope

This document explains the learning rate scheduling mechanism used throughout MiniMind's training pipelines. The system primarily implements a custom cosine annealing schedule that gradually reduces the learning rate from its initial value to a 10% floor over the course of training. This strategy is applied across pretraining, Supervised Fine-Tuning (SFT), and Distillation. For Reinforcement Learning stages (PPO/GRPO), the framework utilizes standard PyTorch schedulers.

For information about the broader training infrastructure, see [Training Infrastructure](9.1). For optimizer configuration and gradient clipping, see [Gradient Accumulation and Clipping](9.3).

---

## Cosine Annealing Schedule

MiniMind uses a **step-based cosine annealing** learning rate schedule that smoothly decreases the learning rate following a cosine curve. Unlike some implementations that reset at epoch boundaries, this schedule operates over the total number of training steps across all epochs, providing continuous decay.

### Mathematical Formulation

The learning rate at any training step is computed in `trainer_utils.py` using the following logic:

```
lr(t) = lr_max × (0.1 + 0.45 × (1 + cos(π × t / T)))
```

Where:
- `t` = current training step (global step across all epochs)
- `T` = total training steps (`args.epochs * iters`)
- `lr_max` = initial learning rate (specified via `--learning_rate`)

This formula ensures:
- **Start (t=0)**: `lr_max * (0.1 + 0.45 * 2) = 1.0 * lr_max`
- **End (t=T)**: `lr_max * (0.1 + 0.45 * 0) = 0.1 * lr_max` (10% floor)

**Sources:** [trainer/trainer_utils.py:40-41]()

---

## Core Implementation

### The `get_lr` Function

The learning rate schedule is implemented as a stateless utility function.

**Natural Language to Code Entity Mapping: LR Calculation**
```mermaid
graph TB
    subgraph "Natural Language Space"
        Concept["Cosine Annealing with 10% Floor"]
        InputParams["Current Step, Total Steps, Base LR"]
    end

    subgraph "Code Entity Space"
        get_lr["trainer_utils.py: get_lr()"]
        MathCos["math.cos()"]
        Formula["lr * (0.1 + 0.45 * (1 + cos))"]
    end

    Concept --> get_lr
    InputParams --> get_lr
    get_lr --> MathCos
    MathCos --> Formula
```

The implementation is defined as follows:
[trainer/trainer_utils.py:40-41]()
```python
def get_lr(current_step, total_steps, lr):
    return lr*(0.1 + 0.45*(1 + math.cos(math.pi * current_step / total_steps)))
```

**Sources:** [trainer/trainer_utils.py:40-41]()

---

## Integration in Training Loop

### Per-Step Update Mechanism

In standard training scripts like `train_pretrain.py`, the learning rate is updated at the beginning of **every batch iteration**.

**Natural Language to Code Entity Mapping: Update Flow**
```mermaid
graph TD
    subgraph "Training Process"
        Loop["Batch Loop"]
        Schedule["LR Scheduler"]
        Apply["Optimizer Update"]
    end

    subgraph "Code Implementation"
        train_epoch["train_pretrain.py: train_epoch()"]
        get_lr_call["get_lr()"]
        param_groups["optimizer.param_groups"]
    end

    Loop --> train_epoch
    Schedule --> get_lr_call
    Apply --> param_groups
    
    train_epoch -- "calls" --> get_lr_call
    get_lr_call -- "updates" --> param_groups
```

**Implementation in Pretraining:**
[trainer/train_pretrain.py:30-33]()
```python
        last_step = step
        lr = get_lr(epoch * iters + step, args.epochs * iters, args.learning_rate)
        for param_group in optimizer.param_groups:
            param_group['lr'] = lr
```

**Sources:** [trainer/train_pretrain.py:30-33]()

---

## RL and PPO Scheduling

Unlike the manual `get_lr` calls in SFT/Pretrain, the Reinforcement Learning scripts (`train_ppo.py` and `train_grpo.py`) utilize standard PyTorch `CosineAnnealingLR` objects for both the Actor and Critic networks.

### PPO/GRPO Scheduler Setup
In `train_grpo.py`, the `CosineAnnealingLR` scheduler is initialized to decay the learning rate over the total number of training steps.

```python
# Example from GRPO initialization logic
actor_scheduler = CosineAnnealingLR(
    actor_optimizer, T_max=total_steps, eta_min=args.actor_lr * 0.1
)
```
This achieves the same 10% floor (`eta_min`) as the manual `get_lr` function but integrates with the `optimizer.step()` and `scheduler.step()` lifecycle. The `CosineAnnealingLR` class is imported from `torch.optim.lr_scheduler` [trainer/train_grpo.py:21]().

**Sources:** [trainer/train_grpo.py:21]()

---

## Monitoring and Logging

The current learning rate is extracted from the optimizer's parameter groups and logged to the console and experiment trackers (WandB/SwanLab) at every `log_interval`.

[trainer/train_pretrain.py:51-59]()
```python
        if step % args.log_interval == 0 or step == iters:
            # ... calculation of losses ...
            current_lr = optimizer.param_groups[-1]['lr']
            Logger(f'Epoch:[{epoch + 1}/{args.epochs}]({step}/{iters}), ..., lr: {current_lr:.8f}, ...')
            if wandb: wandb.log({"loss": current_loss, "learning_rate": current_lr, ...})
```

### Configuration Parameters

| Script | Argument | Default | Usage |
| :--- | :--- | :--- | :--- |
| `train_pretrain.py` | `--learning_rate` | `5e-4` | Initial LR for base training |
| `train_full_sft.py` | `--learning_rate` | `5e-5` | Initial LR for fine-tuning |
| `train_grpo.py` | `--actor_lr` | `1e-5` | Initial LR for actor model |
| `train_grpo.py` | `--critic_lr` | `1e-5` | Initial LR for critic model |

**Sources:** [trainer/train_pretrain.py:56-59]()

---

## Resumption and Checkpointing

When training is resumed using the `from_resume` flag, the `lm_checkpoint` utility restores the training state. The learning rate schedule correctly accounts for the resumed position because:
1. The `epoch` and `step` are loaded from the `_resume.pth` file via `lm_checkpoint`.
2. The `get_lr` calculation uses these resumed values to pick up exactly where the cosine curve left off.

[trainer/trainer_utils.py:85-92]()
```python
        resume_data = {
            'model': state_dict,
            'optimizer': optimizer.state_dict(),
            'epoch': epoch,
            'step': step,
            'world_size': dist.get_world_size() if dist.is_initialized() else 1,
            'wandb_id': wandb_id
        }
```

**Sources:** [trainer/trainer_utils.py:85-92]()

---

# Page: Distributed Training Setup

# Distributed Training Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer/train_ppo.py](trainer/train_ppo.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



This page documents the distributed training infrastructure in MiniMind, focusing on PyTorch's Distributed Data Parallel (DDP) implementation. It covers process initialization using the NCCL backend, data partitioning with `DistributedSampler`, model wrapping, and specific synchronization logic for PPO and SFT.

---

## Overview

MiniMind utilizes PyTorch's `DistributedDataParallel` (DDP) to enable multi-GPU training. The system is designed to automatically detect distributed environments, configure process groups, and partition data.

**Key Features:**
- **NCCL Backend**: Optimized communication for NVIDIA GPUs [trainer/trainer_utils.py:50]().
- **Automatic Scaling**: Graceful fallback to single-GPU mode when `RANK` is not detected [trainer/trainer_utils.py:45-46]().
- **Buffer Exclusion**: `freqs_cos` and `freqs_sin` are excluded from DDP synchronization to save bandwidth [trainer/train_full_sft.py:152]().
- **KL Synchronization**: Manual `dist.all_reduce` for global KL divergence monitoring in reinforcement learning pipelines.

Sources: [trainer/trainer_utils.py:44-51](), [trainer/train_full_sft.py:151-153]()

---

## Process Initialization

### Distributed Mode Setup

The `init_distributed_mode` function serves as the entry point for multi-GPU coordination. It checks for environment variables typically set by `torchrun`.

Title: Distributed Initialization Flow
```mermaid
graph TD
    A["Start init_distributed_mode()"] --> B{"Check RANK in env"}
    B -- "-1" --> C["Return 0 (Single GPU)"]
    B -- ">= 0" --> D["dist.init_process_group(backend='nccl')"]
    D --> E["Get LOCAL_RANK"]
    E --> F["torch.cuda.set_device(local_rank)"]
    F --> G["Return local_rank"]

    subgraph "Code Entities"
    direction LR
    init_distributed_mode["init_distributed_mode()"]
    nccl["NCCL Backend"]
    local_rank["LOCAL_RANK"]
    end
```

**Implementation Details:**
The function initializes the process group and binds each process to a specific GPU based on its `LOCAL_RANK`.

[trainer/trainer_utils.py:44-51]()
```python
def init_distributed_mode():
    if int(os.environ.get("RANK", -1)) == -1:
        return 0  # 非DDP模式

    dist.init_process_group(backend="nccl")
    local_rank = int(os.environ["LOCAL_RANK"])
    torch.cuda.set_device(local_rank)
    return local_rank
```

Sources: [trainer/trainer_utils.py:44-51]()

---

## Data and Model Configuration

### DistributedSampler Usage

To ensure each GPU processes a unique subset of the data, MiniMind employs `DistributedSampler`. This sampler partitions the dataset based on the `world_size` and the current process `rank`.

[trainer/train_full_sft.py:135-136]()
```python
train_ds = SFTDataset(args.data_path, tokenizer, max_length=args.max_seq_len)
train_sampler = DistributedSampler(train_ds) if dist.is_initialized() else None
```

In the training loop, the sampler's epoch must be set to ensure different shuffling patterns across epochs while maintaining synchronization between ranks:
[trainer/train_full_sft.py:157]()
```python
train_sampler and train_sampler.set_epoch(epoch)
```

### DDP Wrapping and Buffer Exclusion

When wrapping the model with `DistributedDataParallel`, MiniMind explicitly excludes the precomputed RoPE (Rotary Position Embedding) buffers from synchronization. Since `freqs_cos` and `freqs_sin` are constant and identical across all ranks, synchronizing them during every backward pass would be redundant.

[trainer/train_full_sft.py:151-153]()
```python
if dist.is_initialized():
    model._ddp_params_and_buffers_to_ignore = {"freqs_cos", "freqs_sin"}
    model = DistributedDataParallel(model, device_ids=[local_rank])
```

Sources: [trainer/train_full_sft.py:135-153](), [trainer/train_full_sft.py:157]()

---

## Distributed Logic in Training Paradigms

### Supervised Fine-Tuning (SFT) Coordination

In `train_full_sft.py`, only the main process (rank 0) handles logging and checkpointing to prevent file corruption and console clutter. This is verified using the `is_main_process` utility.

[trainer/trainer_utils.py:31-33]()
```python
def is_main_process():
    return not dist.is_initialized() or dist.get_rank() == 0
```

[trainer/train_full_sft.py:61-70]()
```python
if (step % args.save_interval == 0 or step == iters) and is_main_process():
    model.eval()
    # ... logic for saving weight ...
    lm_checkpoint(lm_config, weight=args.save_weight, model=model, optimizer=optimizer, 
                 epoch=epoch, step=step, wandb=wandb, save_dir='../checkpoints', scaler=scaler)
    model.train()
```

### PPO KL Synchronization

In Reinforcement Learning (PPO), monitoring the KL divergence between the policy and reference model is critical. MiniMind uses `dist.all_reduce` to average the KL value across all distributed processes for accurate global logging.

Title: Distributed KL Reduction for PPO
```mermaid
sequenceDiagram
    participant R0 as "Rank 0 (Main)"
    participant R1 as "Rank 1"
    participant RN as "Rank N"
    Note over R0,RN: Compute local_kl in PPO step
    R0->>R1: dist.all_reduce(kl_tensor, op=SUM)
    R1->>RN: dist.all_reduce(kl_tensor, op=SUM)
    RN->>R0: Synchronized Result
    Note over R0,RN: global_kl = kl_tensor / world_size
    R0->>R0: wandb.log({"kl": global_kl})
```
The `trainer/train_ppo.py` script demonstrates the use of `DistributedDataParallel` for both the actor and critic models [trainer/train_ppo.py:79-80](). The `critic_model` is unwrapped using `critic_model.module` when accessing its methods directly to avoid issues with DDP's wrapper [trainer/train_ppo.py:131]().

Sources: [trainer/trainer_utils.py:31-37](), [trainer/train_full_sft.py:61-70](), [trainer/train_ppo.py:79-80](), [trainer/train_ppo.py:131]()

---

## Multi-GPU Launch Commands

MiniMind supports standard `torchrun` launching. The following command structure is used to initiate distributed training on a single node with multiple GPUs:

```bash
torchrun --nproc_per_node={NUM_GPUS} trainer/train_full_sft.py \
    --batch_size 16 \
    --learning_rate 1e-5 \
    --use_wandb
```

### Cross-GPU Recovery Logic

The system includes a robust mechanism for resuming training even if the number of GPUs changes. The `lm_checkpoint` utility tracks the `world_size` and adjusts the training `step` proportionally when resuming to ensure the data loader maintains the correct position in the dataset via `SkipBatchSampler`.

[trainer/trainer_utils.py:108-115]()
```python
if os.path.exists(resume_path):
    ckp_data = torch.load(resume_path, map_location='cpu')
    saved_ws = ckp_data.get('world_size', 1)
    current_ws = dist.get_world_size() if dist.is_initialized() else 1
    if saved_ws != current_ws:
        ckp_data['step'] = ckp_data['step'] * saved_ws // current_ws
        Logger(f'GPU数量变化({saved_ws}→{current_ws})，step已自动转换为{ckp_data["step"]}')
    return ckp_data
```

Sources: [trainer/trainer_utils.py:108-116](), [trainer/train_full_sft.py:111-113]()

---

# Page: Experiment Tracking

# Experiment Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer/train_lora.py](trainer/train_lora.py)
- [trainer/train_pretrain.py](trainer/train_pretrain.py)

</details>



This page documents the experiment tracking system used in MiniMind to monitor training metrics, visualize learning curves, and maintain training history across checkpoint resumes. The system integrates **SwanLab** (aliased as **WandB**) to provide real-time visualization of training progress and is designed to handle both single-GPU and distributed training environments.

For information about checkpoint management and training state persistence, see [9.1 Checkpoint Management]().  
For details on the complete training infrastructure, see [5.1 Training Infrastructure]().

---

## Overview

MiniMind's experiment tracking system provides:

1.  **Real-time metrics logging**: Captures `loss`, `logits_loss`, `aux_loss`, `learning_rate`, and `epoch_time` during training [trainer/train_pretrain.py:57]().
2.  **Automatic experiment organization**: Configurable project and run names via CLI arguments [trainer/train_pretrain.py:97-98]().
3.  **Run resumption continuity**: Training resumes under the same unique `wandb_id` stored in checkpoints [trainer/train_pretrain.py:120]().
4.  **Distributed-safe tracking**: Metrics are only initialized and logged by the main process (Rank 0) to prevent duplicate data [trainer/train_pretrain.py:118]().
5.  **Backend Flexibility**: Uses **SwanLab** as the default tracking backend (aliased as `wandb`) for better accessibility while maintaining API compatibility [trainer/train_pretrain.py:119]().

**Sources:** [trainer/train_pretrain.py:57](), [trainer/train_pretrain.py:97-98](), [trainer/train_pretrain.py:118-123]()

---

## Integration Architecture

The following diagram illustrates the data flow between the training script, the checkpoint system, and the experiment tracking backend.

### Tracking Data Flow
```mermaid
graph TD
    subgraph "Initialization [trainer/train_pretrain.py]"
        Args["argparse.ArgumentParser<br/>--use_wandb, --wandb_project"]
        CheckResume["lm_checkpoint(from_resume=1)"]
        InitWandb["wandb.init(id=wandb_id, resume='must')"]
    end

    subgraph "Training Loop [train_epoch]"
        Forward["model(input_ids, labels)"]
        CalcLoss["loss = res.loss + res.aux_loss"]
        LogStep["wandb.log(metrics)"]
    end

    subgraph "State Persistence [trainer/trainer_utils.py]"
        SaveCkp["lm_checkpoint(wandb=wandb)"]
        CkpFile["checkpoint_resume.pth<br/>{ 'wandb_id': '...' }"]
    end

    Args --> CheckResume
    CheckResume -->|wandb_id| InitWandb
    InitWandb --> Forward
    Forward --> CalcLoss
    CalcLoss --> LogStep
    LogStep --> SaveCkp
    SaveCkp --> CkpFile
    CkpFile -.->|Restore on Restart| CheckResume

    style Args fill:#f9f9f9
    style CkpFile fill:#f9f9f9
```
**Sources:** [trainer/train_pretrain.py:24-57](), [trainer/train_pretrain.py:117-123]()

---

## Configuration and Setup

### Enabling Tracking
Tracking is enabled via the `--use_wandb` flag. If active, the script imports `swanlab` and aliases it as `wandb` [trainer/train_pretrain.py:119]().

| Argument | Default | Description |
| :--- | :--- | :--- |
| `--use_wandb` | `False` | Flag to enable tracking [trainer/train_pretrain.py:96]() |
| `--wandb_project` | `"MiniMind-Pretrain"` | Project grouping in dashboard [trainer/train_pretrain.py:97]() |
| `--from_resume` | `0` | Whether to detect and resume from a checkpoint [trainer/train_pretrain.py:95]() |

### Distributed Training Guard
In DDP mode, the `is_main_process()` utility ensures that only the process with `RANK 0` initializes the tracker [trainer/train_pretrain.py:118]().

```python
# trainer/trainer_utils.py:31-32
def is_main_process():
    return not dist.is_initialized() or dist.get_rank() == 0
```

**Sources:** [trainer/train_pretrain.py:95-97](), [trainer/train_pretrain.py:118-119]()

---

## Metrics and Visualization

The system logs a standard set of metrics at every `log_interval` [trainer/train_pretrain.py:49]().

### Logged Metrics (Pretraining/SFT)
| Metric Key | Calculation | Purpose |
| :--- | :--- | :--- |
| `loss` | `res.loss + res.aux_loss` | Total objective to minimize [trainer/train_pretrain.py:35]() |
| `logits_loss` | `total_loss - aux_loss` | Next-token prediction accuracy [trainer/train_pretrain.py:53]() |
| `aux_loss` | `res.aux_loss` | MoE load balancing penalty [trainer/train_pretrain.py:52]() |
| `learning_rate`| `optimizer.param_groups[-1]['lr']` | Verify cosine schedule [trainer/train_pretrain.py:54]() |
| `epoch_time` | `(time/step) * (iters-step)` | Training efficiency/ETA [trainer/train_pretrain.py:55]() |

### Logic Implementation
The metrics are calculated within the `train_epoch` function:
[trainer/train_pretrain.py:50-57]()
1.  **Time Calculation**: Measures elapsed time and estimates remaining minutes per epoch.
2.  **Loss Decomposition**: Separates the main language modeling loss (`logits_loss`) from the MoE auxiliary loss (`aux_loss`) for granular debugging.
3.  **WandB Call**: Executes `wandb.log()` only if the `wandb` object is initialized and `is_main_process()` is true.

**Sources:** [trainer/train_pretrain.py:35](), [trainer/train_pretrain.py:50-57]()

---

## Run Resumption with `wandb_id`

To prevent fragmented logs when a training job is interrupted and restarted, MiniMind stores the unique `wandb.run.id` inside the training checkpoint.

### Checkpoint Storage Logic
The `lm_checkpoint` function extracts the ID from the active `wandb` session and includes it in the `resume_data` dictionary:
[trainer/train_pretrain.py:67]()
- It checks for `wandb.get_run().id` or `wandb.id`.
- The ID is saved alongside the `model`, `optimizer`, `epoch`, and `step` in the `_resume.pth` file.

### Resume Workflow
When `from_resume` is enabled:
1.  `lm_checkpoint` loads the `_resume.pth` file [trainer/train_pretrain.py:109]()
2.  The script retrieves `wandb_id = ckp_data.get('wandb_id')` [trainer/train_pretrain.py:120]().
3.  `wandb.init` is called with `id=wandb_id` and `resume='must'` [trainer/train_pretrain.py:122](). This forces the backend to append new data to the existing run rather than creating a new one.

### Entity Relationship: Checkpoint to Tracker
```mermaid
classDiagram
    class lm_checkpoint {
        +save(wandb_id, model_state, opt_state)
        +load() : ckp_data
    }
    class wandb {
        +init(id, resume)
        +log(metrics)
        +id : string
    }
    class MiniMindTrainer {
        +train_epoch()
    }

    MiniMindTrainer --> lm_checkpoint : "calls for persistence"
    MiniMindTrainer --> wandb : "calls for visualization"
    lm_checkpoint ..> wandb : "stores/retrieves ID"
```

**Sources:** [trainer/train_pretrain.py:67](), [trainer/train_pretrain.py:109](), [trainer/train_pretrain.py:120-122]()

---

## SwanLab Integration

MiniMind uses **SwanLab** as the default experiment tracker. It is designed as a drop-in replacement for WandB, offering better connectivity in certain network environments while using the same interface.

- **Import Aliasing**: `import swanlab as wandb` [trainer/train_pretrain.py:119]().
- **Compatibility**: Supports `wandb.init()`, `wandb.log()`, and `wandb.run.id` seamlessly.

**Sources:** [trainer/train_pretrain.py:119]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model/model_minimind.py](model/model_minimind.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts essential for understanding the MiniMind framework. It covers the model architecture, training paradigms, and system components with direct pointers to the implementation.

## Model Architecture Terms

### MiniMindBlock
The fundamental structural unit of the MiniMind transformer. It consists of a residual connection wrapping a sequence of `RMSNorm`, `Attention`, another `RMSNorm`, and a `FeedForward` (or `MOEFeedForward`) module [model/model_minimind.py:167-183]().

### GQA (Grouped-Query Attention)
A variation of multi-head attention where the number of query heads is a multiple of the number of key/value heads (`n_rep = n_local_heads // n_local_kv_heads`). This reduces memory bandwidth overhead during inference [model/model_minimind.py:93-102]().

### RoPE (Rotary Position Embeddings)
A method of injecting positional information by rotating query and key representations in the complex plane. MiniMind uses `precompute_freqs_cis` to generate rotation frequencies and `apply_rotary_pos_emb` to apply them [model/model_minimind.py:61-83]().

### YaRN (Yet another RoPE extensioN)
An algorithm for context window extension implemented in MiniMind to allow models trained on 2,048 tokens to extrapolate up to 32,768 tokens. It utilizes `beta_fast`, `beta_slow`, and a `factor` to scale frequencies [model/model_minimind.py:63-72]().

### Mixture of Experts (MoE)
An architecture variant where the standard FeedForward layer is replaced by multiple "experts".
*   **Router**: A linear layer that predicts which expert should process a given token [model/model_minimind.py:144]().
*   **Top-1 Routing**: MiniMind-3-MoE uses `num_experts_per_tok=1`, selecting only the single best expert per token [model/model_minimind.py:42]().
*   **Auxiliary Loss**: A penalty (`router_aux_loss_coef`) added during training to encourage balanced expert utilization [model/model_minimind.py:45]().

**Architecture Mapping: Natural Language to Code Entities**

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Transformer Block"]
        B["Positional Encoding"]
        C["Attention Mechanism"]
        D["Expert Routing"]
    end

    subgraph "Code Entity Space (model/model_minimind.py)"
        A --> Block["MiniMindBlock Class"]
        B --> RoPE["apply_rotary_pos_emb()"]
        C --> GQA["Attention Class (GQA implementation)"]
        D --> MoE["MOEFeedForward Class"]
    end

    Block --> GQA
    Block --> MoE
    GQA --> RoPE
```
Sources: [model/model_minimind.py:10-183]()

---

## Training Paradigms

### Pretraining
The initial phase where the model learns from raw text using a next-token prediction objective. It uses `PretrainDataset` to load plain text and clones `input_ids` to `labels`, masking only padding tokens with `-100` [README.md:89]().

### SFT (Supervised Fine-Tuning)
Fine-tuning the model on conversation data. MiniMind uses a specific `generate_labels` logic to ensure the loss is only calculated on the `assistant`'s response, masking the `user` prompts and system instructions [README.md:89]().

### DPO (Direct Preference Optimization)
A stable alternative to RLHF that optimizes the model directly on preference pairs (`chosen` vs `rejected`) without a separate reward model. It calculates the log-probability of both sequences to compute the DPO loss [README.md:89]().

### GRPO (Group Relative Policy Optimization)
A reinforcement learning algorithm that normalizes rewards within a group of samples generated from the same prompt, eliminating the need for a Critic network. It is used for reasoning and agentic tasks [README.md:124-126]().

### Agentic RL
A training pipeline (`train_agent.py`) focused on multi-turn tool-use trajectories. It involves rollouts where the model generates `<tool_call>` tags, receives observations, and is optimized based on the final trajectory reward [README.md:124-126]().

---

## System Components & Utilities

### Chat Template
A Jinja2 template defined in the tokenizer configuration that formats multi-turn messages into a single string. It supports roles like `system`, `user`, and `assistant`, and handles special tags like `<think>`, `<tool_call>`, and `<tool_response>` [README.md:122]().

### lm_checkpoint
A dual-purpose utility for saving and resuming training. It saves two files:
1.  `.pth`: Clean weights for inference [trainer/trainer_utils.py:68]().
2.  `_resume.pth`: Full training state including optimizer parameters, current epoch, and `wandb_id` for seamless recovery [trainer/trainer_utils.py:69-107]().

### SkipBatchSampler
A custom sampler used during training resumption to skip already processed batches within an epoch, ensuring data consistency after a crash or restart [trainer/trainer_utils.py:134-158]().

### Rollout Engine
An abstraction layer for generating model responses during RL training. It allows switching between native PyTorch generation and high-throughput engines like `sglang` [README.md:126]().

**System Data Flow: Training Preparation**

```mermaid
graph LR
    subgraph "Data Preparation"
        Raw["JSONL Data"]
        PreProc["pre_processing_chat()"]
        Template["apply_chat_template()"]
        PostProc["post_processing_chat()"]
    end

    subgraph "Dataset Classes (dataset/lm_dataset.py)"
        SFT["SFTDataset"]
        DPO["DPODataset"]
    end

    Raw --> PreProc
    PreProc --> Template
    Template --> PostProc
    PostProc --> SFT
    PostProc --> DPO
    
    SFT --> Labels["generate_labels() (Loss Masking)"]
```
Sources: [trainer/trainer_utils.py:134-158]()

---

## Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BOS/EOS** | Beginning/End of Sentence tokens. Used to delimit sequences. | [model/model_minimind.py:19-20]() |
| **DDP** | Distributed Data Parallel. PyTorch's multi-GPU training strategy. | [trainer/trainer_utils.py:44-51]() |
| **KV Cache** | Storing Key and Value tensors during inference to avoid redundant computation. | [model/model_minimind.py:119-122]() |
| **RMSNorm** | Root Mean Square Layer Normalization. A faster alternative to LayerNorm. | [model/model_minimind.py:49-59]() |
| **SwiGLU** | Activation function used in the FeedForward network. | [model/model_minimind.py:200-204]() |
| **Open Thinking** | A toggle mechanism to enable/disable the model's adaptive reasoning process. | [README.md:122]() |
| **Tool Call** | A structured output format using `<tool_call>` for invoking external functions. | [README.md:123]() |

Sources: [model/model_minimind.py:10-204](), [trainer/trainer_utils.py:44-51](), [README.md:122-123]()