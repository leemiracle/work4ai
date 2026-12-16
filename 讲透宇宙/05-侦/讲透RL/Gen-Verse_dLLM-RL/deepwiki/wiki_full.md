# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)

</details>



## Purpose and Scope

This document provides an introduction to the dLLM-RL framework, a comprehensive system for training and optimizing diffusion language models using reinforcement learning techniques. The framework supports supervised fine-tuning (SFT), reinforcement learning (RL), and evaluation across multiple model architectures and task domains including mathematics, coding, and multimodal reasoning.

This overview covers the framework's core purpose, the TraDo model series achievements, supported architectures, and the primary training paradigms. For detailed setup instructions, see [Installation & Dependencies](#2.1). For specific training procedures, see [Training & Fine-tuning](#5). For evaluation procedures, see [Evaluation & Inference](#6).

## Framework Introduction

The dLLM-RL framework is a unified system for post-training diffusion large language models (dLLMs). Unlike autoregressive language models that generate tokens sequentially, diffusion language models iteratively refine masked token sequences through a denoising process. This framework provides the infrastructure to optimize these models using reinforcement learning, specifically through the **TraceRL** method.

**TraceRL** is a trajectory-aware reinforcement learning approach designed specifically for diffusion models. It optimizes the policy based on how sequences are generated through the iterative denoising process, accounting for the unique generation trajectory of diffusion models rather than treating them as autoregressive models.

The framework is located at `https://github.com/Gen-Verse/dLLM-RL` and consists of orchestration scripts ([rl.py](), [eval.py]()), training scripts ([train/sft_*.py](), [train/train_*_policy.py](), [train/train_*_value.py]()), and utility modules for generation, reward calculation, and data processing.

Sources: [README.md:1-50]()

## TraDo Model Series

The primary achievement of this framework is the **TraDo** (Trajectory-aware Diffusion Optimization) model series, which demonstrates state-of-the-art performance on mathematical and coding reasoning tasks. The series includes:

| Model | Description | Training Method |
|-------|-------------|----------------|
| **TraDo-4B-Instruct** | 4B parameter instruction-tuned model | TraceRL only |
| **TraDo-8B-Instruct** | 8B parameter instruction-tuned model | TraceRL only |
| **TraDo-8B-Thinking** | 8B parameter long-chain-of-thought model | TraceRL + long-CoT SFT |

These models challenge autoregressive models with competitive or superior performance on benchmarks including MATH, GSM8K, AIME, and coding tasks. The models are available on Hugging Face and can be loaded using the standard `transformers` library with the `block_diffusion_generate` function for inference.

Example usage pattern from [README.md:65-96]():

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from generate import block_diffusion_generate

model = AutoModelForCausalLM.from_pretrained(
    "Gen-Verse/TraDo-8B-Instruct", trust_remote_code=True
)
tokenizer = AutoTokenizer.from_pretrained("Gen-Verse/TraDo-8B-Instruct")

output_ids = block_diffusion_generate(
    model, prompt=tokens, mask_id=151669, gen_length=200,
    block_length=4, denoising_steps=4,
    remasking_strategy="low_confidence_dynamic"
)
```

Sources: [README.md:48-99]()

## Supported Model Architectures

The framework supports six diffusion language model architectures organized into three categories:

### Block Diffusion Models Architecture Diagram

```mermaid
graph TB
    subgraph BlockModels["Block Diffusion Models"]
        TraDo["TraDo<br/>configs/sft_trado.yaml<br/>configs/rl_trado.yaml<br/>train/sft_trado.py<br/>train/trado_rl_rollout.py"]
        SDAR["SDAR<br/>configs/sft_sdar.yaml<br/>configs/rl_sdar.yaml<br/>train/sft_sdar.py<br/>train/sdar_rl_rollout.py"]
    end
    
    subgraph AdaptedModels["Adapted Full-Attention Models"]
        Dream["Dream<br/>configs/sft_dream.yaml<br/>configs/rl_dream.yaml<br/>train/sft_dream.py<br/>train/dream_rl_rollout.py"]
        DiffuCoder["Diffu-Coder<br/>Same as Dream<br/>AR LLM converted to diffusion"]
    end
    
    subgraph PretrainedModels["Pretrained Full-Attention Models"]
        LLaDA["LLaDA<br/>configs/sft_llada.yaml<br/>configs/rl_llada.yaml<br/>train/sft_llada.py<br/>train/rl_llada.py"]
        MMaDA["MMaDA<br/>configs/sft_mmada.yaml<br/>configs/rl_mmada.yaml<br/>train/sft_mmada.py<br/>train/rl_mmada.py"]
    end
    
    subgraph MultimodalModels["Multimodal Models"]
        LLaDAV["LLaDA-V<br/>configs/sft_lladav.yaml<br/>configs/rl_lladav.yaml<br/>train/sft_lladav.py<br/>train/rl_v.py"]
        MMaDAV["MMaDA-V<br/>configs/sft_mmada_v.yaml<br/>configs/rl_mmada_v.yaml<br/>train/sft_mmada_v.py<br/>train/multinode_rl_v.py"]
    end
    
    BlockModels --> BlockAttention["Block Attention Mechanism<br/>Efficient training<br/>Semi-AR/Trace SFT"]
    AdaptedModels --> FullAttention["Full Attention<br/>AR to Diffusion conversion<br/>Semi-AR/Random-Mask/AR SFT"]
    PretrainedModels --> PretrainedFullAttention["Full Attention<br/>Pretrained as Diffusion<br/>Semi-AR/Random-Mask SFT"]
    MultimodalModels --> VisionLanguage["Vision + Language<br/>Multimodal reasoning<br/>train/rl_v.py orchestration"]
```

### Architecture Characteristics

**Block Diffusion Models (TraDo, SDAR)**: Use block attention for computational efficiency, supporting semi-autoregressive and trace-based SFT methods. Block size typically set to 4 tokens.

**Adapted Full-Attention Models (Dream, Diffu-Coder)**: Originally autoregressive models converted to diffusion models. Support semi-AR, random masking, and standard AR fine-tuning.

**Pretrained Full-Attention Models (LLaDA, MMaDA)**: Trained from scratch as diffusion models. Support semi-AR and random masking SFT.

**Multimodal Models (LLaDA-V, MMaDA-V)**: Extensions supporting vision and language inputs, with specialized orchestration scripts `rl_v.py` and `multinode_rl_v.py`.

Sources: [README.md:40-41](), [README.md:240-246]()

## Training Paradigms

The framework implements three core training paradigms, each supported by dedicated orchestration scripts and configuration files:

### Training Paradigm Architecture

```mermaid
graph LR
    subgraph SFTParadigm["Supervised Fine-Tuning"]
        SFTScripts["train/sft_trado.py<br/>train/sft_sdar.py<br/>train/sft_dream.py<br/>train/sft_llada.py<br/>train/sft_mmada.py"]
        SFTConfigs["configs/sft_*.yaml<br/>Semi-AR, Trace, Random-Mask methods"]
        SFTLaunch["accelerate launch<br/>--config_file accelerate_configs/"]
    end
    
    subgraph RLParadigm["Reinforcement Learning"]
        RLOrch["rl.py orchestration<br/>multinode_rl.py<br/>rl_v.py / multinode_rl_v.py"]
        RLPipeline["Pipeline Stages:<br/>*_rl_rollout.py - sample<br/>rl_execute.py - execute<br/>rl_reward.py - reward<br/>train_*_policy.py - train policy<br/>train_*_value.py - train value"]
        RLConfigs["configs/rl_*.yaml<br/>TraceRL, Coupled, Random-Mask methods"]
    end
    
    subgraph EvalParadigm["Evaluation"]
        EvalOrch["eval.py orchestration<br/>multinode_eval.py<br/>eval_v.py / multinode_eval_v.py"]
        EvalConfigs["configs/*_eval.yaml<br/>Static/Dynamic sampling strategies"]
        EvalDatasets["data/MATH500<br/>data/GSM8K<br/>data/LiveCodeBench"]
    end
    
    SFTConfigs --> SFTLaunch
    SFTLaunch --> SFTScripts
    
    RLConfigs --> RLOrch
    RLOrch --> RLPipeline
    
    EvalConfigs --> EvalOrch
    EvalDatasets --> EvalOrch
    
    SFTScripts -.outputs.-> BaseModel["Instruction-tuned Model<br/>optimized_name parameter"]
    BaseModel -.inputs.-> RLPipeline
    RLPipeline -.outputs.-> OptimizedModel["RL-optimized Model<br/>TraDo series"]
    OptimizedModel -.evaluated by.-> EvalOrch
```

### Supervised Fine-Tuning (SFT)

SFT trains base diffusion models on instruction-following datasets using `accelerate launch` with DeepSpeed configurations. Entry point example: [README.md:222-237]()

**Key components**:
- Training scripts: `train/sft_trado.py`, `train/sft_sdar.py`, etc.
- Configuration files: `configs/sft_*.yaml`
- Accelerate configs: `accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml`

**Supported methods**:
- Semi-autoregressive: Trains on sequentially revealed blocks
- Trace-based: Trains on specific generation trajectories
- Random masking: Randomly masks tokens during training

### Reinforcement Learning (RL)

RL optimizes policies using reward signals from task completion. Primary orchestrator: `rl.py` [README.md:180-192]()

**Key components**:
- Orchestration: `rl.py`, `multinode_rl.py`, `rl_v.py`, `multinode_rl_v.py`
- Rollout scripts: `train/trado_rl_rollout.py`, `train/dream_rl_rollout.py`, etc.
- Execution: `train/rl_execute.py` (code validation)
- Reward calculation: `train/rl_reward.py`, `train/math_utils_v.py`
- Policy training: `train/train_trado_policy.py`, `train/train_dream_policy.py`, etc.
- Value training: `train/train_trado_value.py` (optional)

**Pipeline stages**:
1. **Sample**: Generate responses using model-specific rollout scripts
2. **Execute**: Validate code outputs (conditional on `is_code_task`)
3. **Reward**: Calculate rewards using mathematical equivalence (`is_equal`) or execution results
4. **Train**: Update policy (and optionally value model) with PPO-style optimization

**RL methods**:
- **TraceRL**: Trajectory-aware optimization, optionally with diffusion value model
- **Coupled RL**: Uses complementary masking patterns as additional samples
- **Random Masking RL**: PPO-like objective on randomly masked sequences

### Evaluation

Evaluation measures model performance on benchmarks with configurable sampling strategies. Primary orchestrator: `eval.py` [README.md:135-158]()

**Key components**:
- Orchestration: `eval.py`, `multinode_eval.py`, `eval_v.py`
- Configuration: `configs/trado_eval.yaml`, `configs/dream_eval.yaml`, etc.
- Datasets: Downloaded via `data/download_data.py`

**Sampling strategies**:
- **Static sampling**: Unmasks fixed number of tokens per step
- **Dynamic sampling**: Unmasks tokens based on confidence threshold (faster)

**Supported tasks**:
- Mathematics: MATH500, GSM8K, AIME2024
- Coding: LiveCodeBench with execution validation
- Multimodal: Vision-language tasks

Sources: [README.md:135-262]()

## System Architecture Overview

The following diagram shows how the major system components interact:

### Component Interaction Diagram

```mermaid
graph TB
    subgraph DataLayer["Data Layer"]
        DownloadScript["data/download_data.py<br/>--dataset MATH500/MATH_train/GSM8K/LiveCodeBench"]
        Preprocess["data/preprocess_sft.ipynb"]
        DataDirs["data/MATH500/<br/>data/MATH_train/<br/>data/demon_openr1math/"]
    end
    
    subgraph ConfigLayer["Configuration Layer"]
        ConfigDoc["configs/readme.md<br/>Configuration documentation"]
        SFTConfigs["configs/sft_*.yaml"]
        RLConfigs["configs/rl_*.yaml"]
        EvalConfigs["configs/*_eval.yaml"]
        AccelConfigs["accelerate_configs/*.yaml<br/>1-16 node DeepSpeed ZeRO-2/3"]
    end
    
    subgraph TrainLayer["Training Layer"]
        SFTTrain["train/sft_*.py<br/>Semi-AR/Trace/Random-Mask"]
        RLOrchestrator["rl.py / multinode_rl.py<br/>Pipeline orchestration"]
        RolloutScripts["train/*_rl_rollout.py<br/>block_diffusion_generate"]
        ExecuteScript["train/rl_execute.py<br/>Code validation"]
        RewardScript["train/rl_reward.py<br/>train/math_utils_v.py"]
        PolicyTrain["train/train_*_policy.py"]
        ValueTrain["train/train_*_value.py"]
    end
    
    subgraph InferenceLayer["Inference Layer"]
        EvalOrchestrator["eval.py / multinode_eval.py"]
        GenerateFunc["generate.block_diffusion_generate<br/>mask_id, block_length, denoising_steps"]
        KVCache["KV-cache acceleration"]
        JetEngine["jetengine<br/>nano-vllm based batch inference"]
    end
    
    subgraph OutputLayer["Output Layer"]
        SFTModels["SFT Models<br/>optimized_name"]
        RLModels["RL Models<br/>TraDo-4B/8B-Instruct<br/>TraDo-8B-Thinking"]
        EvalResults["Evaluation Results<br/>MATH500/GSM8K/LiveCodeBench scores"]
        OptimizationData["optimization_data/rl_data.json"]
    end
    
    DownloadScript --> DataDirs
    Preprocess --> DataDirs
    
    ConfigDoc --> SFTConfigs
    ConfigDoc --> RLConfigs
    ConfigDoc --> EvalConfigs
    
    DataDirs --> SFTTrain
    SFTConfigs --> SFTTrain
    AccelConfigs --> SFTTrain
    SFTTrain --> SFTModels
    
    DataDirs --> RLOrchestrator
    RLConfigs --> RLOrchestrator
    SFTModels --> RLOrchestrator
    
    RLOrchestrator --> RolloutScripts
    RolloutScripts --> ExecuteScript
    ExecuteScript --> RewardScript
    RewardScript --> OptimizationData
    
    OptimizationData --> PolicyTrain
    OptimizationData --> ValueTrain
    AccelConfigs --> PolicyTrain
    PolicyTrain --> RLModels
    ValueTrain --> RLModels
    
    RLModels --> EvalOrchestrator
    SFTModels --> EvalOrchestrator
    EvalConfigs --> EvalOrchestrator
    DataDirs --> EvalOrchestrator
    
    EvalOrchestrator --> GenerateFunc
    GenerateFunc --> KVCache
    GenerateFunc --> JetEngine
    GenerateFunc --> EvalResults
```

Sources: [README.md:1-294]()

## Configuration-Driven Design

The framework uses a YAML-based configuration system that controls all aspects of training and evaluation. Configuration files are located in `configs/` and documented in `configs/readme.md`.

### Configuration Hierarchy

| Configuration Type | Purpose | Example Files |
|-------------------|---------|---------------|
| **Model Configs** | Model-specific parameters | `configs/sft_trado.yaml`, `configs/rl_dream.yaml` |
| **Training Configs** | Training hyperparameters | Learning rates, batch sizes, gradient accumulation |
| **Evaluation Configs** | Sampling strategies and datasets | `configs/trado_eval.yaml`, static vs dynamic sampling |
| **DeepSpeed Configs** | Distributed training settings | `accelerate_configs/4_node_8_gpus_deepspeed_zero3.yaml` |
| **Process Reward Configs** | Fine-grained RLHF settings | `configs/*_process_reward_rlhf_with_value.yaml` |

### Key Configuration Parameters

**Common across paradigms**:
- `model_base`: Selects architecture (trado/sdar/dream/llada/mmada)
- `pretrained_model_name_or_path`: Base model checkpoint
- `optimized_name`: Output directory for trained models
- `dataset_name`: Training or evaluation dataset

**RL-specific**:
- `rl_method`: TraceRL, coupled, or random_masking
- `with_value`: Whether to train value model
- `num_tasks_per_response`: Sampling density
- `reward_chunk_length`: For process rewards (default: 200)

**SFT-specific**:
- `sft_method`: semi_ar, trace, or random_masking
- `is_block_model`: Block vs full-attention architecture

**Evaluation-specific**:
- `remasking_strategy`: low_confidence_static or low_confidence_dynamic
- `confidence_threshold`: For dynamic remasking (0.9-0.95)
- `denoising_steps`: Refinement iterations per block

For detailed configuration information, see [Configuration System](#4).

Sources: [README.md:132-133](), [README.md:138-148]()

## Framework Capabilities Summary

The dLLM-RL framework provides:

**Multi-Architecture Support**: Six diffusion LM architectures across block attention, full attention, and multimodal categories

**Flexible Training**: Three paradigms (SFT, RL, Evaluation) with multiple methods per paradigm

**Scalable Execution**: Single-node to 16-node distributed training via DeepSpeed and Accelerate

**Task Diversity**: Mathematics, coding, and multimodal reasoning tasks

**Acceleration Techniques**: KV-cache, jetengine batch inference, improved generation implementations

**State-of-the-Art Results**: TraDo model series achieving competitive or superior performance on reasoning benchmarks

For getting started with the framework, proceed to [Getting Started](#2). For understanding core concepts, see [Architecture & Core Concepts](#3). For training models, see [Training & Fine-tuning](#5).

Sources: [README.md:38-45]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [configs/readme.md](configs/readme.md)

</details>



This page provides a practical walkthrough for setting up and running your first experiments with the dLLM-RL framework. It covers the essential steps from installation to executing evaluation, SFT, and RL tasks. For detailed installation instructions, see [Installation & Dependencies](#2.1). For comprehensive data management information, see [Data Management](#2.2).

## Overview of the Getting Started Process

The dLLM-RL framework follows a configuration-driven architecture where all experiments are controlled through YAML files located in the `configs/` directory. The typical workflow involves: (1) environment setup, (2) data acquisition, (3) configuration selection, and (4) task execution using model-specific Python scripts.

```mermaid
graph TB
    subgraph "Setup Phase"
        ENV["conda create dllm-rl<br/>Install dependencies<br/>requirements.txt or requirements_v.txt"]
        DATA["python download_data.py<br/>Acquire datasets<br/>MATH500, MATH_train, etc."]
    end
    
    subgraph "Configuration Phase"
        SELECT["Select config from configs/<br/>*_eval.yaml for evaluation<br/>sft_*.yaml for SFT<br/>rl_*.yaml for RL"]
        MODIFY["Modify required fields:<br/>model_name, dataset_name<br/>num_gpus, optimized_name"]
    end
    
    subgraph "Execution Phase"
        EVAL["eval.py or multinode_eval.py<br/>config=configs/CONFIG.yaml"]
        SFT["accelerate launch train/sft_*.py<br/>config=configs/CONFIG.yaml"]
        RL["rl.py or multinode_rl.py<br/>config=configs/CONFIG.yaml"]
    end
    
    ENV --> DATA
    DATA --> SELECT
    SELECT --> MODIFY
    MODIFY --> EVAL
    MODIFY --> SFT
    MODIFY --> RL
```

**Sources:** [README.md:107-148](), [configs/readme.md:1-120]()

## Installation Quick Reference

The framework requires Python 3.10, PyTorch 2.6.0, and Flash Attention. A basic installation involves:

```bash
conda create --name dllm-rl python=3.10
source activate dllm-rl
pip install torch==2.6.0
pip install --no-cache-dir \
  https://github.com/Dao-AILab/flash-attention/releases/download/v2.7.4.post1/\
flash_attn-2.7.4.post1+cu12torch2.6cxx11abiFALSE-cp310-cp310-linux_x86_64.whl
pip install -r requirements.txt
```

For multimodal models (LLaDA-V, MMaDA-V), use `requirements_v.txt` instead and set up a separate vLLM environment. See [Installation & Dependencies](#2.1) for complete details.

**Sources:** [README.md:110-119](), [configs/readme.md:134-155]()

## Data Acquisition

The `download_data.py` script in the `data/` directory handles dataset acquisition. Navigate to the data directory and download required datasets:

```bash
cd data
python download_data.py --dataset MATH500      # Evaluation dataset
python download_data.py --dataset MATH_train   # RL training dataset
python download_data.py --dataset GSM8K        # Additional evaluation
cd ..
```

Available datasets include:
- **Evaluation:** MATH500, GSM8K, LiveCodeBench
- **RL Training:** MATH_train, PrimeIntellect
- **SFT:** demon_openr1math (requires preprocessing via `preprocess_sft.ipynb`)

For multimodal tasks, place images in a unified directory (e.g., `data/images/`) and set the `image_root` parameter in your configuration. See [Data Management](#2.2) for detailed dataset structure requirements.

**Sources:** [README.md:122-133](), [configs/readme.md:169-182]()

## Configuration File Selection

All experiments are controlled by YAML configuration files in the `configs/` directory. The framework provides pre-configured templates organized by task type and model architecture.

### Configuration Selection Matrix

| Task Type | Model Family | Single-Node Config | Multi-Node Config |
|-----------|-------------|-------------------|-------------------|
| **Evaluation** | TraDo | `trado_eval.yaml` | `trado_multinode_eval.yaml` |
| | SDAR | `sdar_eval.yaml` | `sdar_multinode_eval.yaml` |
| | Dream/Diffu-Coder | `dream_eval.yaml` | `dream_multinode_eval.yaml` |
| | LLaDA/MMaDA | `llada_eval.yaml` | `llada_multinode_eval.yaml` |
| | LLaDA-V | `lladav_eval.yaml` | `lladav_eval.yaml` |
| | MMaDA-V | `mmada_v_eval.yaml` | `mmada_v_eval.yaml` |
| **SFT** | TraDo | `sft_trado.yaml` | (use accelerate multi-node) |
| | SDAR | `sft_sdar.yaml` | (use accelerate multi-node) |
| | Dream/Diffu-Coder | `sft_dream.yaml` | (use accelerate multi-node) |
| | LLaDA/MMaDA | `sft_llada.yaml` | (use accelerate multi-node) |
| **RL** | TraDo | `rl_trado.yaml` | `multinode_rl_trado.yaml` |
| | TraDo (w/ value) | `rl_trado_with_value.yaml` | `multinode_rl_trado_with_value.yaml` |
| | SDAR | `rl_sdar.yaml` | `multinode_rl_sdar.yaml` |
| | Dream/Diffu-Coder | `rl_dream.yaml` | `multinode_rl_dream.yaml` |
| | LLaDA/MMaDA | `rl_llada.yaml` | `multinode_rl_llada.yaml` |

**Sources:** [configs/readme.md:7-48](), [configs/readme.md:129-249]()

### Required Configuration Fields

Before running any experiment, you must modify at minimum:
- `model.model_name` - Path or identifier for the model
- `dataset.dataset_name` - Dataset to use (e.g., "MATH500", "MATH_train")
- `experiment.optimized_name` - Output directory for results/checkpoints
- DeepSpeed config path - Corresponding to your node count (1-16 nodes)

Detailed parameter descriptions are embedded in each configuration file. See [Configuration System](#4) for comprehensive documentation.

**Sources:** [configs/readme.md:51-53]()

## Running Your First Evaluation

Evaluation uses the `eval.py` script (single-node) or `multinode_eval.py` (multi-node) with model-specific configuration files.

```mermaid
graph LR
    subgraph "Evaluation Scripts"
        EVAL_PY["eval.py<br/>Single-node execution"]
        MULTI_EVAL["multinode_eval.py<br/>Multi-node execution"]
        EVAL_V["eval_v.py<br/>Multimodal single-node"]
        MULTI_EVAL_V["multinode_eval_v.py<br/>Multimodal multi-node"]
    end
    
    subgraph "Configuration Files"
        TRADO_EVAL["trado_eval.yaml<br/>TraDo models"]
        SDAR_EVAL["sdar_eval.yaml<br/>SDAR models"]
        DREAM_EVAL["dream_eval.yaml<br/>Dream/Diffu-Coder"]
        LLADA_EVAL["llada_eval.yaml<br/>LLaDA/MMaDA"]
        LLADAV_EVAL["lladav_eval.yaml<br/>LLaDA-V models"]
    end
    
    EVAL_PY --> TRADO_EVAL
    EVAL_PY --> SDAR_EVAL
    EVAL_PY --> DREAM_EVAL
    EVAL_PY --> LLADA_EVAL
    
    EVAL_V --> LLADAV_EVAL
    
    MULTI_EVAL --> TRADO_EVAL
    MULTI_EVAL --> SDAR_EVAL
```

**Single-node evaluation example:**
```bash
python eval.py config=configs/trado_eval.yaml
```

**Multi-node evaluation example:**
```bash
if [[ ${MLP_ROLE_INDEX:-0} -eq 0 ]]; then   
    python multinode_eval.py config=configs/dream_multinode_eval.yaml
else
    exec tail -f /dev/null
fi
```

The evaluation pipeline supports two sampling strategies:
- **Static Sampling:** Unmasks a fixed number of tokens at each denoising step
- **Dynamic Sampling:** Unmasks tokens based on a confidence threshold (faster)

Configure sampling via `remasking_strategy` parameter in the YAML file. See [Generation & Sampling Strategies](#6.2) for details.

**Sources:** [README.md:135-176](), [configs/readme.md:58-75]()

## Running Your First SFT

Supervised fine-tuning uses the `accelerate` launcher with model-specific training scripts and DeepSpeed configurations.

```mermaid
graph TB
    subgraph "SFT Training Scripts"
        SFT_TRADO["train/sft_trado.py<br/>TraDo models<br/>Semi-AR or Trace SFT"]
        SFT_SDAR["train/sft_sdar.py<br/>SDAR models<br/>Semi-AR SFT"]
        SFT_DREAM["train/sft_dream.py<br/>Dream/Diffu-Coder<br/>Semi-AR/Random-Mask/AR"]
        SFT_LLADA["train/sft_llada.py<br/>LLaDA models<br/>Semi-AR/Random-Mask"]
        SFT_MMADA["train/sft_mmada.py<br/>MMaDA models<br/>Semi-AR/Random-Mask"]
    end
    
    subgraph "DeepSpeed Configs"
        DS1["accelerate_configs/<br/>1_node_8_gpus_deepspeed_zero3.yaml"]
        DS4["accelerate_configs/<br/>4_node_8_gpus_deepspeed_zero3.yaml"]
    end
    
    subgraph "SFT Configs"
        CFG_TRADO["configs/sft_trado.yaml"]
        CFG_SDAR["configs/sft_sdar.yaml"]
        CFG_DREAM["configs/sft_dream.yaml"]
    end
    
    SFT_TRADO --> DS1
    SFT_TRADO --> DS4
    SFT_TRADO --> CFG_TRADO
    
    SFT_SDAR --> DS1
    SFT_SDAR --> CFG_SDAR
```

**Single-node SFT example:**
```bash
accelerate launch \
  --num_machines 1 \
  --machine_rank 0 \
  --main_process_ip 127.0.0.1 \
  --main_process_port 8888 \
  --config_file accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_trado.py \
  config=configs/sft_trado.yaml
```

**Multi-node SFT example:**
```bash
accelerate launch \
  --num_machines $MLP_WORKER_NUM \
  --machine_rank $MLP_ROLE_INDEX \
  --main_process_ip $MLP_WORKER_0_HOST \
  --main_process_port $MLP_WORKER_0_PORT \
  --config_file accelerate_configs/4_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_dream.py \
  config=configs/sft_dream.yaml
```

The framework supports different SFT methods depending on model architecture:
- **Block diffusion models** (TraDo, SDAR): Semi-AR or Trace fine-tuning
- **Adapted full-attention models** (Dream, Diffu-Coder): Semi-AR, Random-Mask, or AR training
- **Pretrained full-attention models** (LLaDA, MMaDA): Semi-AR or Random-Mask

See [Supervised Fine-tuning (SFT)](#5.1) for method-specific details.

**Sources:** [README.md:218-262](), [configs/readme.md:78-101]()

## Running Your First RL

Reinforcement learning uses the `rl.py` orchestrator (single-node) or `multinode_rl.py` (multi-node), which coordinates the five-stage RL pipeline: sample, execute, reward, and train.

```mermaid
graph TB
    subgraph "RL Orchestrators"
        RL_PY["rl.py<br/>Single-node orchestration<br/>Calls rollout/execute/reward/train"]
        MULTI_RL["multinode_rl.py<br/>Multi-node orchestration<br/>SSH coordination"]
        RL_V["rl_v.py<br/>Multimodal RL orchestration"]
    end
    
    subgraph "RL Pipeline Stages"
        ROLLOUT["*_rl_rollout.py<br/>trado_rl_rollout.py<br/>sdar_rl_rollout.py<br/>dream_rl_rollout.py"]
        EXECUTE["rl_execute.py<br/>Code execution validation"]
        REWARD["rl_reward.py<br/>Math/code reward calculation"]
        TRAIN_POL["train_*_policy.py<br/>train_trado_policy.py<br/>train_sdar_policy.py"]
        TRAIN_VAL["train_*_value.py<br/>(optional)<br/>Value model training"]
    end
    
    subgraph "RL Configurations"
        RL_TRADO["rl_trado.yaml<br/>TraceRL without value"]
        RL_TRADO_VAL["rl_trado_with_value.yaml<br/>TraceRL with value model"]
        RL_SDAR["rl_sdar.yaml<br/>RL for SDAR"]
        RL_DREAM["rl_dream.yaml<br/>RL for Dream"]
    end
    
    RL_PY --> ROLLOUT
    RL_PY --> EXECUTE
    RL_PY --> REWARD
    RL_PY --> TRAIN_POL
    RL_PY --> TRAIN_VAL
    
    RL_PY --> RL_TRADO
    RL_PY --> RL_TRADO_VAL
```

**Single-node RL example:**
```bash
python rl.py config=configs/rl_trado.yaml
```

**Multi-node RL example:**
```bash
if [[ ${MLP_ROLE_INDEX:-0} -eq 0 ]]; then   
    python multinode_rl.py config=configs/multinode_rl_trado.yaml
else
    exec tail -f /dev/null
fi
```

The framework supports three RL methods:
- **TraceRL:** Trajectory-aware RL optimizing based on generation trajectory (supports optional value model)
- **Coupled RL:** Adds complementary random masking patterns for each sample
- **Random Masking RL:** PPO-like objective with randomly masked training data

For process reward RLHF with fine-grained step-level signals, use configuration files ending in `_process_reward_rlhf_with_value.yaml`. See [Reinforcement Learning Training](#5.2) for pipeline details.

**Sources:** [README.md:178-216](), [configs/readme.md:34-48](), [configs/readme.md:103-120]()

## Single-Node vs Multi-Node Execution

The framework provides seamless scaling from single-node (8 GPUs) to multi-node (up to 16 nodes, 128 GPUs) execution.

| Aspect | Single-Node | Multi-Node |
|--------|------------|------------|
| **Evaluation** | `eval.py` with local execution | `multinode_eval.py` with SSH coordination |
| **SFT** | `accelerate launch` with `num_machines=1` | `accelerate launch` with `$MLP_WORKER_NUM` |
| **RL** | `rl.py` with subprocess execution | `multinode_rl.py` with distributed sampling |
| **Environment Variables** | Not required | `MLP_ROLE_INDEX`, `MLP_WORKER_X_HOST`, `MLP_WORKER_0_PORT` |
| **DeepSpeed Config** | `1_node_8_gpus_deepspeed_zero3.yaml` | `2/4/8/16_node_8_gpus_deepspeed_zero3.yaml` |
| **Entry Command** | Direct script execution | Conditional execution based on `MLP_ROLE_INDEX` |

**Multi-node execution pattern:**
```bash
if [[ ${MLP_ROLE_INDEX:-0} -eq 0 ]]; then   
    python multinode_<task>.py config=configs/<multinode_config>.yaml
else
    exec tail -f /dev/null  # Worker nodes wait
fi
```

The main node (`MLP_ROLE_INDEX=0`) controls orchestration while worker nodes execute distributed tasks. See [Multi-node Training](#5.3) and [Distributed Deployment](#8.2) for setup details.

**Sources:** [README.md:160-176](), [README.md:203-216](), [README.md:249-261]()

## Model-Specific Script Mapping

Each model architecture requires specific training and rollout scripts. The `model_base` parameter in configuration files determines script routing.

```mermaid
graph LR
    subgraph "Configuration model_base Values"
        TRADO_BASE["model_base: trado"]
        SDAR_BASE["model_base: sdar"]
        DREAM_BASE["model_base: dream"]
        LLADA_BASE["model_base: llada"]
        MMADA_BASE["model_base: mmada"]
    end
    
    subgraph "RL Rollout Scripts"
        TRADO_ROLL["trado_rl_rollout.py"]
        SDAR_ROLL["sdar_rl_rollout.py"]
        DREAM_ROLL["dream_rl_rollout.py"]
        LLADA_ROLL["mmada_v_rl_rollout.py"]
    end
    
    subgraph "Training Scripts"
        TRADO_TRAIN["train_trado_policy.py<br/>train_trado_value.py"]
        SDAR_TRAIN["train_sdar_policy.py<br/>train_sdar_value.py"]
        DREAM_TRAIN["rl_dream.py"]
        LLADA_TRAIN["rl_llada.py<br/>rl_mmada.py"]
    end
    
    TRADO_BASE --> TRADO_ROLL
    TRADO_BASE --> TRADO_TRAIN
    
    SDAR_BASE --> SDAR_ROLL
    SDAR_BASE --> SDAR_TRAIN
    
    DREAM_BASE --> DREAM_ROLL
    DREAM_BASE --> DREAM_TRAIN
    
    LLADA_BASE --> LLADA_ROLL
    LLADA_BASE --> LLADA_TRAIN
```

The orchestrator scripts (`rl.py`, `multinode_rl.py`) automatically route to the correct implementation based on the `model_base` configuration field. This abstraction allows uniform execution commands across different model types.

**Sources:** [configs/readme.md:7-48](), [configs/readme.md:78-101]()

## Next Steps

After completing your first evaluation, SFT, or RL run:

1. **Explore Model Architectures** - Learn about the six supported model families in [Model Architectures](#3.1)
2. **Understand Training Methods** - Deep dive into TraceRL, Coupled RL, and SFT strategies in [Training Methods](#3.2)
3. **Optimize Configuration** - Review all available parameters in [Configuration System](#4)
4. **Scale to Multi-Node** - Set up distributed training with [Multi-node Training](#5.3)
5. **Advanced Techniques** - Explore KV-cache, jetengine, and process rewards in [Advanced Topics](#8)

For troubleshooting and tips, refer to the configuration documentation at [configs/readme.md:300-313](). Common issues include:
- Resume training by setting `experiment.start_from_scratch = False` and `experiment.current_epoch`
- For models with large block size, reduce `max_active` (e.g., 16 for block_size=64)
- If inference stagnates, decrease `max_active`
- For unstable RL training, increase `gradient_accumulation_steps`, `num_task_per_step`, and `num_response_per_task`

**Sources:** [configs/readme.md:300-313]()

---

# Page: Installation & Dependencies

# Installation & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [configs/readme.md](configs/readme.md)

</details>



This document provides comprehensive instructions for installing the TraceRL framework and setting up the required dependencies. The installation process covers environment setup, dependency management, and verification steps necessary to run training, evaluation, and inference workflows with diffusion language models.

For information about data setup and preprocessing, see [Data Management](#2.2). For configuration of training and evaluation environments, see [Configuration Overview](#4.1).

## System Requirements

The TraceRL framework requires the following system specifications:

| Component | Requirement |
|-----------|-------------|
| Operating System | Linux (tested on Ubuntu 18.04+) |
| Python Version | 3.10 |
| CUDA Version | 12.x (for GPU acceleration) |
| GPU Memory | Minimum 24GB for inference, 80GB+ recommended for training |
| Storage | 50GB+ free space for models and datasets |

## Installation Process

The framework supports two installation modes: **standard installation** for text-only models (TraDo, SDAR, Dream, LLaDA, MMaDA) and **multimodal installation** for vision-language models (LLaDA-V, MMaDA-V). Each mode requires a separate conda environment due to conflicting dependency requirements.

### Standard Environment Setup

For training and evaluation of text-only diffusion language models:

```bash
conda create --name dllm-rl python=3.10
source activate dllm-rl
```

### Core Dependencies Installation

The framework requires specific versions of PyTorch and Flash Attention for optimal performance:

```bash
pip install torch==2.6.0
pip install --no-cache-dir \
  https://github.com/Dao-AILab/flash-attention/releases/download/v2.7.4.post1/\
flash_attn-2.7.4.post1+cu12torch2.6cxx11abiFALSE-cp310-cp310-linux_x86_64.whl
pip install -r requirements.txt
```

Sources: [README.md:110-119](), [configs/readme.md:136-141]()

### Multimodal Environment Setup

For multimodal models (LLaDA-V, MMaDA-V), two separate environments are required:

#### Main Multimodal Environment

Install the core dependencies with multimodal support:

```bash
conda create --name dllm-rl-v python=3.10
source activate dllm-rl-v
pip install torch==2.6.0
pip install --no-cache-dir \
  https://github.com/Dao-AILab/flash-attention/releases/download/v2.7.4.post1/\
flash_attn-2.7.4.post1+cu12torch2.6cxx11abiFALSE-cp310-cp310-linux_x86_64.whl
pip install -r requirements_v.txt
```

#### vLLM Environment

A separate vLLM environment is required for accelerated multimodal generation and evaluation. This environment must support at least Qwen3-VL-MoE, as experiments use Qwen3-VL-8B-Thinking:

```bash
conda create --name vllm-env python=3.8
conda activate vllm-env
# Install vLLM with CUDA 12.6 support
pip install https://github.com/vllm-project/vllm/releases/download/v0.12.0/\
vllm-0.12.0-cp38-abi3-manylinux_2_31_x86_64.whl \
--extra-index-url https://download.pytorch.org/whl/cu126
# Install additional dependencies
pip install termcolor qwen_vl_utils omegaconf
```

**Important**: vLLM has strict compatibility requirements for PyTorch and CUDA versions. Refer to the [official vLLM documentation](https://docs.vllm.ai/en/latest/) for installation instructions specific to your CUDA version.

Sources: [configs/readme.md:133-155]()

### Compatible vLLM Versions

For process reward and RLHF training with TraDo or SDAR models, ensure your environment supports both vLLM and jetengine simultaneously:

| Package | Tested Version | Purpose |
|---------|----------------|---------|
| `vllm` | 0.8.5.post1 | Accelerated inference engine |
| `torch` | 2.6.0 | Core PyTorch framework |
| `triton` | 3.2.0 | GPU kernel compilation |
| `flash-attn` | 2.7.4.post1 | CUDA-optimized attention |
| `flashinfer-python` | 0.3.1 | Flash attention implementation |

Sources: [configs/readme.md:310]()

## Dependencies Architecture

### Dependency Hierarchy by Usage

```mermaid
graph TB
    subgraph "Training Scripts"
        SFT["sft_*.py scripts"]
        RL["rl.py / multinode_rl.py"]
        TRAIN_POLICY["train_*_policy.py"]
        TRAIN_VALUE["train_*_value.py"]
    end
    
    subgraph "Evaluation Scripts"
        EVAL["eval.py / multinode_eval.py"]
        EVAL_V["eval_v.py / multinode_eval_v.py"]
    end
    
    subgraph "Core Libraries"
        TORCH["torch==2.6.0"]
        TRANSFORMERS["transformers==4.52.4"]
        ACCELERATE["accelerate"]
        DEEPSPEED["deepspeed"]
    end
    
    subgraph "Acceleration Libraries"
        FLASH_ATTN["flash_attn-2.7.4.post1"]
        FLASHINFER["flashinfer-python>=0.2.12"]
        XFORMERS["xformers"]
        TRITON["triton"]
        VLLM["vllm (separate env)"]
    end
    
    subgraph "Model & Data"
        DATASETS["datasets"]
        HF_HUB["huggingface-hub"]
        PEFT["peft"]
        SAFETENSORS["safetensors"]
    end
    
    subgraph "Configuration & Utils"
        OMEGACONF["omegaconf"]
        WANDB["wandb"]
        TENSORBOARD["tensorboard"]
        MATH_VERIFY["math_verify"]
    end
    
    SFT --> ACCELERATE
    SFT --> DEEPSPEED
    SFT --> TORCH
    
    RL --> TORCH
    RL --> TRANSFORMERS
    RL --> OMEGACONF
    
    TRAIN_POLICY --> ACCELERATE
    TRAIN_VALUE --> ACCELERATE
    
    EVAL --> TORCH
    EVAL --> FLASH_ATTN
    
    EVAL_V --> VLLM
    
    ACCELERATE --> DEEPSPEED
    TORCH --> FLASH_ATTN
    TORCH --> FLASHINFER
    TORCH --> XFORMERS
    
    TRANSFORMERS --> DATASETS
    TRANSFORMERS --> HF_HUB
    TRANSFORMERS --> PEFT
    
    FLASH_ATTN --> TRITON
```

**Dependency Hierarchy for Training and Evaluation Scripts**

Sources: [README.md:110-119](), [configs/readme.md:136-155]()

### Installation Flow

```mermaid
flowchart TD
    START{{"Installation Mode?"}}
    
    START -->|"Text-only models"| TEXT_ENV["conda create dllm-rl python=3.10"]
    START -->|"Multimodal models"| MULTI_ENV["conda create dllm-rl-v python=3.10"]
    
    TEXT_ENV --> TEXT_TORCH["pip install torch==2.6.0"]
    MULTI_ENV --> MULTI_TORCH["pip install torch==2.6.0"]
    
    TEXT_TORCH --> TEXT_FLASH["Install flash_attn-2.7.4.post1"]
    MULTI_TORCH --> MULTI_FLASH["Install flash_attn-2.7.4.post1"]
    
    TEXT_FLASH --> TEXT_REQ["pip install -r requirements.txt"]
    MULTI_FLASH --> MULTI_REQ["pip install -r requirements_v.txt"]
    
    TEXT_REQ --> TEXT_VERIFY["Verification"]
    MULTI_REQ --> VLLM_ENV["Setup vLLM environment"]
    
    VLLM_ENV --> VLLM_CREATE["conda create vllm-env python=3.8"]
    VLLM_CREATE --> VLLM_INSTALL["pip install vllm-0.12.0"]
    VLLM_INSTALL --> VLLM_DEPS["pip install termcolor qwen_vl_utils omegaconf"]
    
    VLLM_DEPS --> VQ_SETUP{{"Using MMaDA?"}}
    VQ_SETUP -->|"Yes"| DOWNLOAD_VQ["Download showlab/magvitv2"]
    VQ_SETUP -->|"No"| MULTI_VERIFY["Verification"]
    DOWNLOAD_VQ --> CONFIG_VQ["Set vq_model_path in YAML"]
    CONFIG_VQ --> MULTI_VERIFY
    
    TEXT_VERIFY --> READY["Ready for Training/Eval"]
    MULTI_VERIFY --> READY
```

**Complete Installation Flow for Standard and Multimodal Modes**

Sources: [README.md:110-119](), [configs/readme.md:136-166]()

## Dependency Categories

### Model Training & Inference

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 2.6.0 | Core PyTorch framework for model training |
| `transformers` | 4.52.4 | Hugging Face transformers library |
| `accelerate` | latest | Distributed training acceleration |
| `deepspeed` | latest | Multi-node training optimization |
| `peft` | latest | Parameter-efficient fine-tuning |

### Performance Acceleration

| Package | Version | Purpose |
|---------|---------|---------|
| `flashinfer-python` | >=0.2.12 | Flash attention implementation |
| `flash_attn` | 2.7.4.post1 | CUDA-optimized attention mechanisms |
| `xformers` | latest | Memory-efficient attention |
| `triton` | latest | GPU kernel compilation |
| `liger_kernel` | latest | Optimized CUDA kernels |

### Data & Configuration Management

| Package | Version | Purpose | Used By |
|---------|---------|---------|---------|
| `datasets` | latest | Dataset loading and processing | `download_data.py`, training scripts |
| `omegaconf` | latest | YAML configuration management | `rl.py`, `eval.py`, all orchestration scripts |
| `huggingface-hub` | latest | Model and dataset downloading | `download_data.py` |
| `safetensors` | latest | Secure tensor serialization | Model loading/saving |
| `qwen_vl_utils` | latest | Qwen VL utilities | Multimodal evaluation (`eval_v.py`) |

### Multimodal-Specific Dependencies

For multimodal models (LLaDA-V, MMaDA-V), additional dependencies are required:

| Package | Version | Purpose | Used By |
|---------|---------|---------|---------|
| `vllm` | 0.12.0+ | Accelerated multimodal inference | `eval_v.py`, `multinode_eval_v.py` |
| `qwen_vl_utils` | latest | Vision-language utilities | Multimodal data processing |
| `magvitv2` (model) | N/A | VQ-VAE for visual tokenization | MMaDA models only |

Sources: [configs/readme.md:136-166]()

## Installation Verification

### Basic Import Test

Create a verification script to ensure all critical components are properly installed:

```python
# Test core framework imports
import torch
import transformers
import accelerate
import deepspeed

# Test acceleration libraries
import flashinfer
import xformers
import triton

# Test configuration and data handling
import omegaconf
import datasets
from huggingface_hub import hf_hub_download

print("All core dependencies successfully imported")
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"GPU count: {torch.cuda.device_count()}")
```

### GPU Acceleration Verification

```python
# Verify CUDA and Flash Attention
import torch
from flash_attn import flash_attn_func

if torch.cuda.is_available():
    device = torch.device("cuda")
    # Test basic tensor operations
    x = torch.randn(2, 4, 512, device=device)
    print("GPU operations functional")
else:
    print("Warning: CUDA not available")
```

Sources: [README.md:62-96]()

## Model-Specific Setup Requirements

### MMaDA VQ-VAE Configuration

MMaDA models require the VQ-VAE component for visual tokenization:

1. Download the `showlab/magvitv2` model from Hugging Face
2. Update the YAML configuration file (e.g., `configs/sft_mmada_v.yaml`, `configs/rl_mmada_v.yaml`)
3. Set the `vq_model_path` parameter to the absolute path of the downloaded model

```yaml
# Example configuration snippet
model:
  model_base: mmada
  vq_model_path: /path/to/showlab/magvitv2
```

Sources: [configs/readme.md:159-166]()

### Image Data Configuration

For multimodal training and evaluation, configure the image root directory:

1. Store all images in a unified directory (e.g., `data/images/`)
2. Set `image_root` in YAML configuration files
3. The system automatically joins `image_root` with relative image paths in dataset JSON files

```yaml
# Example dataset configuration
dataset:
  image_root: ./data/images/
  eval_data: data/SEEDBench_IMG_32.json
```

Sources: [configs/readme.md:169-181]()

## Common Installation Issues

### Flash Attention Compatibility

The specific Flash Attention wheel is built for CUDA 12.x and PyTorch 2.6. For different CUDA versions:

1. Check available wheels at the [Flash Attention releases page](https://github.com/Dao-AILab/flash-attention/releases)
2. Select the appropriate wheel for your CUDA version (e.g., `cu118`, `cu121`)
3. Update the installation URL in the installation command

**Example for CUDA 11.8**:
```bash
pip install --no-cache-dir \
  https://github.com/Dao-AILab/flash-attention/releases/download/v2.7.4.post1/\
flash_attn-2.7.4.post1+cu118torch2.6cxx11abiFALSE-cp310-cp310-linux_x86_64.whl
```

### vLLM Installation Issues

vLLM has strict PyTorch and CUDA compatibility requirements:

| Issue | Solution |
|-------|----------|
| CUDA version mismatch | Install vLLM wheel matching your CUDA version from the releases page |
| PyTorch version conflict | Use Python 3.8 and install vLLM before other dependencies |
| Missing dependencies | Install `termcolor`, `qwen_vl_utils`, and `omegaconf` after vLLM |
| Compatibility with jetengine | Use tested versions: `vllm==0.8.5.post1`, `torch==2.6.0`, `triton==3.2.0` |

Sources: [configs/readme.md:143-155](), [configs/readme.md:310]()

### Memory Requirements

For systems with limited GPU memory:

| Configuration | Memory Requirement | Recommended Models | Notes |
|---------------|-------------------|-------------------|-------|
| Inference Only | 24GB+ | TraDo-4B series | Use `max_active` parameter to reduce memory |
| SFT Training | 40GB+ | All supported models | Use DeepSpeed ZeRO-3 offloading |
| RL Training | 80GB+ | Multi-GPU recommended | Adjust `gradient_accumulation_steps` |
| Multimodal Inference | 40GB+ | LLaDA-V, MMaDA-V | vLLM environment required |

**Memory Optimization Tips**:
- For large block size models, use smaller `max_active` values (e.g., 16 for block_size=64)
- Decrease `max_active` if inference stagnation occurs
- Use gradient checkpointing for training large models

Sources: [configs/readme.md:306-308]()

### Multi-Node Environment Variables

For distributed training, ensure these environment variables are properly set:

| Variable | Purpose | Set By | Example Value |
|----------|---------|--------|---------------|
| `MLP_WORKER_NUM` | Total number of worker nodes | Cluster scheduler | `4` |
| `MLP_ROLE_INDEX` | Current node index (0-based) | Cluster scheduler | `0` (master) or `1-3` (workers) |
| `MLP_WORKER_0_HOST` | Master node hostname/IP | Cluster scheduler | `192.168.1.100` |
| `MLP_WORKER_0_PORT` | Master node port | Cluster scheduler | `8888` |
| `MLP_WORKER_1_HOST` | Worker 1 hostname/IP | Cluster scheduler | `192.168.1.101` |

**Multi-Node Conditional Execution Pattern**:
```bash
# Only main node (index 0) runs orchestration
if [[ ${MLP_ROLE_INDEX:-0} -eq 0 ]]; then   
    python multinode_rl.py config=configs/multinode_rl_trado.yaml
else
    exec tail -f /dev/null
fi
```

Sources: [README.md:165-169](), [README.md:205-209](), [README.md:249-261]()

### RL Training Stability

If RL training is unstable (common issue), increase the following parameters:

| Parameter | Default Range | Recommended Increase | Location in Config |
|-----------|---------------|---------------------|-------------------|
| `gradient_accumulation_steps` | 8-128 | 2x-4x | `accelerate_configs/*.yaml` |
| `num_task_per_step` | 32-128 | 128-256 | `rollout` section |
| `num_response_per_task` | 8-64 | 64-128 | `rollout` section |

Note: Even Open-Reasoner-Zero's GRPO experiments with `gradient_update_step=1`, `num_task_per_step=128`, and `num_response_per_task=64` can be unstable without a value model.

Sources: [configs/readme.md:311-313]()

## Next Steps

After successful installation:

1. Download required datasets using [Data Management](#2.2) procedures
2. Configure training or evaluation settings via [Configuration System](#4)
3. Verify installation by running a simple evaluation task using [Model Evaluation](#6.1)

The installation provides access to all orchestration scripts including `rl.py`, `eval.py`, `multinode_rl.py`, and `multinode_eval.py` for different training and evaluation workflows.

Sources: [README.md:107-114](), [requirements.txt:1-33]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [data/readme.md](data/readme.md)

</details>



## Purpose and Scope

This page covers the data management system in the TraceRL framework, including dataset download, preprocessing, and format requirements for both training and evaluation. The system supports math reasoning tasks, coding problems, and general language tasks across different model architectures.

For information about specific data processing utilities and scripts, see [Data Processing Scripts](#7.2). For training configuration that uses these datasets, see [Training Configurations](#4.2).

## Data Pipeline Overview

The data management system follows a structured pipeline from download through preprocessing to consumption by training and evaluation scripts.

### Data Flow Architecture

```mermaid
flowchart TD
    A["HuggingFace Hub<br/>Gen-Verse/* repositories"] --> B["download_data.py<br/>--dataset parameter"]
    
    B --> C{Dataset Type}
    
    C -->|Evaluation Data| D["Raw JSON Files<br/>MATH500, GSM8K, AIME2024<br/>LiveCodeBench, MBPP, HumanEval"]
    C -->|RL Training Data| E["Raw JSON Files<br/>MATH_train, PrimeIntellect"]
    C -->|SFT Training Data| F["Raw JSON Files<br/>demon_openr1math"]
    
    D --> G["Direct Usage<br/>eval.py, multinode_eval.py"]
    E --> H["Direct Usage<br/>rl.py, multinode_rl.py"]
    F --> I["preprocess_sft.ipynb<br/>Prompt formatting"]
    
    I --> J["Processed SFT Files<br/>sft_openr1math_*.json"]
    J --> K["SFT Training<br/>train/*.py scripts"]
    
    G --> L["Model Evaluation<br/>Performance Metrics"]
    H --> M["RL Training<br/>Value Model Learning"]
    K --> N["Supervised Fine-tuning<br/>Base Model Training"]
```

Sources: [data/readme.md:1-70](), [data/download_data.py:1-28](), [data/preprocess_sft.ipynb:1-92]()

## Available Datasets

The framework supports three categories of datasets with specific use cases and formats.

### Dataset Categories

| Category | Datasets | Purpose | Format | Processing Required |
|----------|----------|---------|---------|-------------------|
| **Evaluation** | MATH500, GSM8K, AIME2024 | Math reasoning evaluation | Direct JSON | None |
| **Evaluation** | LiveCodeBench, LiveBench, MBPP, HumanEval | Code generation evaluation | Direct JSON | None |
| **RL Training** | MATH_train, PrimeIntellect | Reinforcement learning | Direct JSON | None |
| **SFT Training** | demon_openr1math | Supervised fine-tuning | Raw JSON | `preprocess_sft.ipynb` |

### Dataset Repository Structure

```mermaid
graph TD
    A["HuggingFace Hub"] --> B["Gen-Verse Organization"]
    
    B --> C["Gen-Verse/MATH500<br/>test/MATH500.json"]
    B --> D["Gen-Verse/GSM8K<br/>test/GSM8K.json"]
    B --> E["Gen-Verse/AIME2024<br/>test/AIME2024.json"]
    B --> F["Gen-Verse/LiveCodeBench<br/>test/LiveCodeBench.json"]
    B --> G["Gen-Verse/LiveBench<br/>test/LiveBench.json"]
    B --> H["Gen-Verse/MBPP<br/>test/MBPP.json"]
    B --> I["Gen-Verse/HumanEval<br/>test/HumanEval.json"]
    
    B --> J["Gen-Verse/MATH_train<br/>train/MATH_train.json"]
    B --> K["Gen-Verse/PrimeIntellect<br/>train/PrimeIntellect.json"]
    B --> L["Gen-Verse/demon_openr1math<br/>train/demon_openr1math.json"]
```

Sources: [data/readme.md:8-22](), [data/download_data.py:17-21]()

## Data Download Process

### Download Script Usage

The `download_data.py` script handles all dataset downloads from the HuggingFace Hub using the `hf_hub_download` function.

```bash
# Download evaluation datasets
python download_data.py --dataset MATH500
python download_data.py --dataset GSM8K
python download_data.py --dataset AIME2024
python download_data.py --dataset LiveCodeBench
python download_data.py --dataset LiveBench
python download_data.py --dataset MBPP
python download_data.py --dataset HumanEval

# Download RL training data
python download_data.py --dataset MATH_train
python download_data.py --dataset PrimeIntellect

# Download SFT training data
python download_data.py --dataset demon_openr1math
```

### Download Implementation

The script automatically determines the correct split (`test` for evaluation, `train` for training data) and downloads files to the current directory with the dataset name as the filename.

Sources: [data/readme.md:8-22](), [data/download_data.py:6-28]()

## Data Preprocessing

### SFT Data Preprocessing Requirements

RL training data can be used directly, but SFT data requires preprocessing to format prompts correctly for different model architectures.

### Model-Specific Prompt Templates

The preprocessing system supports different prompt formats for each model family:

```mermaid
graph TD
    A["demon_openr1math.json<br/>Raw SFT Data"] --> B["preprocess_sft.ipynb"]
    
    B --> C{Model Architecture}
    
    C -->|SDAR Models| D["system_prompts template<br/><|im_start|>user..."]
    C -->|Dream/DiffuCoder| E["system_prompts template<br/><|im_start|>system..."]
    C -->|LLaDA/MMaDA| F["system_prompts template<br/><|startoftext|>..."]
    
    D --> G["sft_openr1math_sdar.json<br/>eos_token: <|im_end|>"]
    E --> H["sft_openr1math_dream.json<br/>eos_token: <|im_end|>"]
    F --> I["sft_openr1math_llada.json<br/>eos_token: <|eot_id|>"]
    
    G --> J["SFT Training Pipeline"]
    H --> J
    I --> J
```

### Preprocessing Workflow

The notebook at [data/preprocess_sft.ipynb:44-54]() implements the template rendering:

1. Load raw data from `demon_openr1math.json`
2. Apply model-specific prompt templates using Jinja2
3. Append appropriate EOS tokens
4. Generate processed files for each model architecture

Sources: [data/readme.md:25-27](), [data/preprocess_sft.ipynb:24-68]()

## Custom Dataset Format Requirements

### Math and General Tasks

For math reasoning and general language tasks, datasets must include:

| Field | Description | Required |
|-------|-------------|----------|
| `question` | Task description or problem statement | ✓ |
| `ground_truth_answer` | Final correct answer for evaluation | ✓ |

### Coding Tasks

Coding datasets require additional fields for execution and testing:

| Field | Description | Required |
|-------|-------------|----------|
| `question` | Coding task description | ✓ |
| `test_time_limit` | Execution time limit (usually 1) | ✓ |
| `test_method` | Either `function` or `stdio` | ✓ |

#### Function Test Format

For `test_method: "function"`:

```json
{
  "test_list": ["assert my_sum(1, 2) == 3"],
  "Prefix": "def my_sum(a, b):\n"
}
```

#### STDIO Test Format

For `test_method: "stdio"`:

```json
{
  "test_input": ["1\n2\n", "3\n4\n"],
  "test_output": ["3\n", "7\n"]
}
```

### Dataset Integration Points

```mermaid
graph LR
    A["Custom JSON Dataset"] --> B{Validation}
    
    B -->|Math Tasks| C["question + ground_truth_answer"]
    B -->|Code Tasks| D["question + test_* fields"]
    
    C --> E["Math Evaluation Pipeline<br/>eval.py --task math"]
    D --> F["Code Evaluation Pipeline<br/>eval.py --task code"]
    
    E --> G["Performance Scoring<br/>Answer Matching"]
    F --> H["Code Execution<br/>execute/*.py"]
```

Sources: [data/readme.md:33-66]()

---

# Page: Architecture & Core Concepts

# Architecture & Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)

</details>



This document provides a comprehensive overview of the dLLM-RL framework's core architecture, fundamental concepts, and system components. It covers the supported model architectures, training methodologies, inference strategies, and how these components integrate to enable trajectory-aware reinforcement learning for diffusion language models.

For specific implementation details on training and evaluation workflows, see [Training & Fine-tuning](#5) and [Evaluation & Inference](#6). For detailed configuration options, see [Configuration System](#4).

## Framework Overview

The dLLM-RL framework is built around **TraceRL**, a trajectory-aware reinforcement learning method specifically designed for diffusion language models. The system supports multiple model architectures and training methodologies through a unified, configuration-driven approach.

```mermaid
graph TB
    subgraph "Core Framework Components"
        A["TraceRL Engine"] --> B["Model Abstractions"]
        A --> C["Training Orchestration"]
        A --> D["Inference Engine"]
        
        B --> E["TraDo/SDAR Models"]
        B --> F["Dream/DiffuCoder Models"] 
        B --> G["LLaDA/MMaDA Models"]
        
        C --> H["rl.py"]
        C --> I["multinode_rl.py"]
        C --> J["train/sft_*.py"]
        
        D --> K["block_diffusion_generate"]
        D --> L["Static/Dynamic Sampling"]
    end
    
    subgraph "Configuration & Data"
        M["configs/*.yaml"] --> A
        N["data/*.py"] --> A
        O["sample/*.py"] --> D
    end
    
    subgraph "Supporting Infrastructure"
        P["DeepSpeed Integration"] --> C
        Q["KV-Cache Optimization"] --> D
        R["JetEngine Acceleration"] --> D
        S["Trace Visualization"] --> D
    end
```

**Sources:** [README.md:1-261]()

## Model Architecture Support Matrix

The framework supports three distinct model architecture families, each with different capabilities and training method compatibility:

```mermaid
graph LR
    subgraph "Model Architectures"
        A["TraDo/SDAR<br/>Block Attention"]
        B["Dream/DiffuCoder<br/>Adapted Full-Attention"]
        C["LLaDA/MMaDA<br/>Pretrained Full-Attention"]
    end
    
    subgraph "Training Methods"
        D["TraceRL"]
        E["Random Masking RL"]
        F["Coupled RL"] 
        G["Semi-AR SFT"]
        H["Random Masking SFT"]
        I["AR Training"]
    end
    
    subgraph "Inference Strategies"
        J["Block Diffusion"]
        K["Static Sampling"]
        L["Dynamic Sampling"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> J
    A --> K
    A --> L
    
    B --> E
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    B --> L
    
    C --> E
    C --> G
    C --> H
    C --> J
    C --> K
    C --> L
```

### TraDo/SDAR Models (Block Attention)
- **Full method support**: All training methods and inference strategies
- **Key feature**: Block attention mechanism enables efficient TraceRL training
- **Configuration files**: `configs/sdar_eval.yaml`, `configs/rl_sdar.yaml`, `configs/sft_sdar.yaml`
- **Training script**: `train/sft_sdar.py`

### Dream/DiffuCoder Models (Adapted Full-Attention)
- **Limited RL support**: Requires shrinkage parameter `s` for TraceRL
- **SFT support**: Semi-AR, random masking, and standard AR training
- **Configuration files**: `configs/dream_eval.yaml`, `configs/sft_dream.yaml`
- **Training script**: `train/sft_dream.py`

### LLaDA/MMaDA Models (Pretrained Full-Attention)
- **SFT-focused**: Primarily supports supervised fine-tuning approaches
- **RL support**: Limited to random masking RL
- **Configuration files**: `configs/llada_eval.yaml`, `configs/sft_llada.yaml`

**Sources:** [README.md:38-40](), [README.md:204-208]()

## TraceRL: Core Training Methodology

TraceRL represents the framework's primary innovation - a trajectory-aware reinforcement learning method that optimizes policies based on how they generate token sequences in diffusion models.

```mermaid
graph TD
    subgraph "TraceRL Architecture"
        A["Trajectory Sampling"] --> B["State Representation"]
        B --> C["Action Space<br/>(Token Unmasking)"]
        C --> D["Reward Calculation"]
        D --> E["Policy Optimization"]
        E --> F["Value Model<br/>(Optional)"]
        F --> A
    end
    
    subgraph "Implementation Components"
        G["rl.py<br/>Single-node orchestration"] --> H["train/rl_trainer.py"]
        I["multinode_rl.py<br/>Multi-node orchestration"] --> H
        H --> J["reward/*.py<br/>Reward computation"]
        H --> K["sample/*.py<br/>Trajectory generation"]
        J --> L["execute/*.py<br/>Code execution"]
    end
    
    subgraph "Model-Specific Adaptations"
        M["Block Attention<br/>(TraDo/SDAR)"] --> N["Direct Training"]
        O["Full Attention<br/>(Dream/etc)"] --> P["Shrinkage Parameter s"]
        P --> Q["Aggregated Steps"]
    end
    
    A --> G
    A --> I
```

### Key TraceRL Features

1. **Trajectory-Aware Optimization**: Considers the full generation path, not just final outputs
2. **Diffusion Value Model**: Optional component that reduces variance and improves training stability
3. **Block Attention Efficiency**: Native support for block attention models enables efficient training
4. **Shrinkage Parameter**: Enables adaptation to full-attention models by aggregating neighboring steps

### TraceRL vs Alternative Methods

The framework also supports alternative RL approaches:

- **Random Masking RL**: PPO-like objective with randomly masked training data
- **Coupled RL**: Enhances random masking by adding complementary masking patterns
- **Standard SFT**: Semi-autoregressive and autoregressive supervised fine-tuning

**Sources:** [README.md:47-48](), [README.md:170-177]()

## Inference and Generation System

The inference system centers around the `block_diffusion_generate` function, which implements iterative token unmasking with multiple sampling strategies.

```mermaid
graph TB
    subgraph "Generation Pipeline"
        A["Input Prompt"] --> B["block_diffusion_generate"]
        B --> C["Masking Strategy"]
        C --> D["Denoising Steps"]
        D --> E["Confidence Evaluation"]
        E --> F["Token Selection"]
        F --> G["Iteration Control"]
        G --> H["Final Output"]
    end
    
    subgraph "Sampling Strategies"
        I["Static Sampling<br/>Fixed tokens per step"]
        J["Dynamic Sampling<br/>Confidence-based"]
        K["Remasking Strategies<br/>low_confidence_dynamic"]
    end
    
    subgraph "Acceleration Components"
        L["KV-Cache Optimization"] --> B
        M["JetEngine<br/>(nano-vllm based)"] --> B
        N["Multi-node Support"] --> B
    end
    
    subgraph "Visualization & Analysis"
        O["get_trace_viewer.py"] --> P["trace.viewer.html"]
        Q["Trace Generation"] --> O
    end
    
    C --> I
    C --> J
    C --> K
    
    B --> Q
```

### Generation Parameters

Key parameters controlled through configuration:

- `gen_length`: Maximum generation length
- `block_length`: Tokens unmasked per denoising step
- `denoising_steps`: Number of iterative refinement steps
- `temperature`, `top_k`, `top_p`: Sampling hyperparameters
- `remasking_strategy`: Controls which tokens get remasked
- `confidence_threshold`: Threshold for dynamic sampling decisions

### Acceleration Features

- **KV-Cache**: Optimized attention computation for iterative generation
- **JetEngine**: nano-vllm based acceleration for inference
- **Multi-node**: Distributed inference support via `multinode_eval.py`

**Sources:** [README.md:62-96](), [README.md:139-144]()

## Configuration Architecture

The framework uses a comprehensive YAML-based configuration system that controls all aspects of training and evaluation.

```mermaid
graph LR
    subgraph "Configuration Hierarchy"
        A["configs/readme.md<br/>Documentation"] --> B["Model-Specific Configs"]
        B --> C["sdar_eval.yaml<br/>sdar_rl.yaml<br/>sft_sdar.yaml"]
        B --> D["dream_eval.yaml<br/>sft_dream.yaml"]
        B --> E["llada_eval.yaml<br/>sft_llada.yaml"]
    end
    
    subgraph "System Configs"
        F["accelerate_configs/<br/>deepspeed_zero3.yaml"]
        G["Multi-node Environment<br/>Variables"]
    end
    
    subgraph "Orchestration Scripts"
        H["eval.py"] --> C
        H --> D
        H --> E
        I["rl.py"] --> C
        J["accelerate launch"] --> F
        K["multinode_*.py"] --> G
    end
    
    subgraph "Core Parameters"
        L["Model Settings"]
        M["Training Hyperparameters"] 
        N["Dataset Configuration"]
        O["Generation Parameters"]
        P["Hardware Settings"]
    end
    
    C --> L
    C --> M
    C --> N
    C --> O
    F --> P
```

### Configuration Categories

1. **Model Configuration**: Architecture-specific settings, checkpoint paths, tokenizer configuration
2. **Training Configuration**: Learning rates, batch sizes, gradient accumulation, training strategies
3. **Dataset Configuration**: Data paths, preprocessing options, task-specific settings
4. **Generation Configuration**: Sampling strategies, generation lengths, inference parameters
5. **System Configuration**: Multi-node setup, DeepSpeed settings, hardware optimization

**Sources:** [README.md:127-128](), [README.md:132-136]()

## Data Pipeline and Processing

The framework includes comprehensive data management capabilities supporting both training and evaluation datasets.

```mermaid
graph TB
    subgraph "Data Management"
        A["data/download_data.py"] --> B["Dataset Downloads"]
        B --> C["MATH500<br/>GSM8K<br/>AIME2024"]
        B --> D["LiveCodeBench<br/>HumanEval<br/>MBPP"] 
        B --> E["MATH_train<br/>PrimeIntellect"]
        
        F["data/preprocess_sft.ipynb"] --> G["SFT Preprocessing"]
        G --> H["Training Data"]
    end
    
    subgraph "Dataset Categories"
        I["Math Datasets"] --> C
        J["Code Datasets"] --> D
        K["Training Datasets"] --> E
    end
    
    subgraph "Processing Pipeline"
        L["Raw Data"] --> M["Format Conversion"]
        M --> N["Task-Specific Processing"]
        N --> O["Training Ready Data"]
    end
    
    H --> O
```

### Supported Datasets

**Mathematics:**
- MATH500: Evaluation benchmark
- GSM8K: Grade school math problems
- AIME2024: Advanced math competition problems
- MATH_train: Training data for mathematical reasoning

**Coding:**
- LiveCodeBench: Live coding evaluation
- HumanEval: Code generation benchmark  
- MBPP: Python programming problems

**Training:**
- PrimeIntellect: Large-scale training corpus
- Custom preprocessing for SFT and RL training

**Sources:** [README.md:119-125]()

## Multi-Node and Distributed Training

The framework provides comprehensive support for distributed training and evaluation across multiple nodes.

```mermaid
graph TB
    subgraph "Distributed Architecture"
        A["Control Node<br/>(MLP_ROLE_INDEX=0)"] --> B["Worker Nodes<br/>(MLP_ROLE_INDEX>0)"]
        
        C["multinode_rl.py"] --> A
        D["multinode_eval.py"] --> A
        
        E["DeepSpeed Zero3"] --> F["Memory Distribution"]
        F --> G["Gradient Synchronization"]
        G --> H["Model Parallelism"]
    end
    
    subgraph "Configuration Components"
        I["accelerate_configs/<br/>4_node_8_gpus_deepspeed_zero3.yaml"] --> E
        J["Environment Variables<br/>MLP_WORKER_NUM<br/>MLP_WORKER_0_HOST<br/>MLP_WORKER_0_PORT"] --> A
    end
    
    subgraph "Training Scripts"
        K["train/sft_*.py"] --> L["Distributed SFT"]
        M["RL Training Logic"] --> N["Distributed RL"]
        O["Evaluation Logic"] --> P["Distributed Evaluation"]
    end
    
    C --> M
    D --> O
    I --> K
```

### Distributed Features

- **Control Node Architecture**: First node coordinates others
- **DeepSpeed Integration**: Zero3 optimization for memory efficiency
- **Environment-Based Configuration**: Uses standard distributed environment variables
- **Unified Interface**: Same configuration files work for single-node and multi-node

**Sources:** [README.md:179-186](), [README.md:212-222]()

## Component Integration and Data Flow

This diagram shows how the major system components integrate and data flows through the framework:

```mermaid
flowchart TD
    subgraph "Input Layer"
        A["configs/*.yaml<br/>Configuration"] --> B["Data Pipeline"]
        C["data/download_data.py<br/>Dataset Management"] --> B
    end
    
    subgraph "Core Processing"
        B --> D["Training Orchestration<br/>rl.py, train/*.py"]
        B --> E["Evaluation Orchestration<br/>eval.py, multinode_eval.py"]
        
        D --> F["Model Training<br/>TraceRL/SFT/RL Methods"]
        F --> G["Model Checkpoints<br/>Saved Models"]
        
        E --> H["Inference Engine<br/>block_diffusion_generate"]
        G --> H
    end
    
    subgraph "Output Layer"
        H --> I["Generated Text<br/>Evaluation Results"]
        H --> J["Trace Visualization<br/>sample/trace_viewer.html"]
        F --> K["Training Metrics<br/>Loss/Reward Curves"]
    end
    
    subgraph "Acceleration & Optimization"
        L["KV-Cache<br/>JetEngine"] --> H
        M["DeepSpeed<br/>Multi-node"] --> D
        M --> E
    end
```

**Sources:** [README.md:1-261]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [models/lladav/__init__.py](models/lladav/__init__.py)
- [models/lladav/__pycache__/__init__.cpython-311.pyc](models/lladav/__pycache__/__init__.cpython-311.pyc)
- [models/lladav/__pycache__/configuration_llada.cpython-311.pyc](models/lladav/__pycache__/configuration_llada.cpython-311.pyc)
- [models/lladav/__pycache__/llava_llada.cpython-311.pyc](models/lladav/__pycache__/llava_llada.cpython-311.pyc)
- [models/lladav/__pycache__/modeling_llada.cpython-311.pyc](models/lladav/__pycache__/modeling_llada.cpython-311.pyc)
- [models/lladav/configuration_llada.py](models/lladav/configuration_llada.py)
- [models/lladav/llava_llada.py](models/lladav/llava_llada.py)
- [models/lladav/modeling_llada.py](models/lladav/modeling_llada.py)

</details>



This document describes the three families of diffusion language models supported by the dLLM-RL framework: TraDo/SDAR block attention models, Dream/DiffuCoder adapted models, and LLaDA/MMaDA pretrained models. Each architecture has distinct characteristics, capabilities, and configuration requirements.

For information about training methods and inference strategies that work with these architectures, see [Training Methods](#3.2) and [Generation & Inference](#3.3).

## Supported Model Families

The framework supports three distinct families of diffusion language models, each with different architectural properties and capabilities:

```mermaid
graph TB
    subgraph "dLLM-RL Framework Model Support"
        A["Block Attention Models"] --> B["model_base: sdar"]
        C["Adapted Full-Attention Models"] --> D["model_base: dream"]
        E["Pretrained Full-Attention Models"] --> F["model_base: llada"]
        
        B --> G["TraDo Models"]
        B --> H["SDAR Models"]
        
        D --> I["Dream Models"]
        D --> J["DiffuCoder Models"]
        
        F --> K["LLaDA Models"]
        F --> L["MMaDA Models"]
        
        G --> M["Block Diffusion Generation"]
        H --> M
        I --> N["Static/Dynamic Sampling"]
        J --> N
        K --> N
        L --> N
    end
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
    style E fill:#f9f9f9
```

**Sources:** [README.md:38](), [configs/sdar_eval.yaml:10](), [configs/dream_eval.yaml:10](), [configs/llada_eval.yaml:8]()

## Architecture Comparison

| Model Family | Architecture Type | Key Features | Configuration Base |
|--------------|------------------|-------------|-------------------|
| TraDo/SDAR | Block Attention | Native block diffusion, efficient training | `model_base: "sdar"` |
| Dream/DiffuCoder | Adapted Full-Attention | Modified from AR models, flexible sampling | `model_base: "dream"` |
| LLaDA/MMaDA | Pretrained Full-Attention | Leverages existing weights, semi-AR capable | `model_base: "llada"` |

**Sources:** [README.md:204-208](), [configs/sdar_eval.yaml:10](), [configs/dream_eval.yaml:10](), [configs/llada_eval.yaml:8]()

## TraDo/SDAR Models (Block Attention)

TraDo and SDAR models use block attention mechanisms specifically designed for diffusion generation. These models process sequences in blocks and support native block diffusion operations.

### Key Characteristics

- **Block-based processing**: Sequences are divided into fixed-size blocks for efficient attention computation
- **Native diffusion support**: Built from the ground up for diffusion-based generation
- **Tensor parallelism**: Supports distributed inference across multiple GPUs
- **Optimized KV-cache**: Specialized caching for block attention patterns

### Configuration Parameters

```mermaid
graph LR
    subgraph "SDAR Model Configuration"
        A["model_base: sdar"] --> B["Block Parameters"]
        B --> C["block_size: 4"]
        B --> D["denoising_steps_per_block: 4"]
        
        A --> E["Parallelism Settings"]
        E --> F["tensor_parallel_size: 1-8"]
        E --> G["max_active: 256"]
        
        A --> H["Generation Settings"]
        H --> I["max_token: 2000"]
        H --> J["remasking_strategy"]
        H --> K["dynamic_threshold: 0.9"]
    end
```

### Supported Training Methods

- **Semi-autoregressive fine-tuning**: Block-based SFT with efficient attention
- **Trace fine-tuning**: Training on specific generation trajectories
- **TraceRL**: Full reinforcement learning with trajectory optimization
- **Random masking RL**: PPO-like objective with random token masking
- **Coupled RL**: Complementary masking strategy for enhanced training

**Sources:** [configs/sdar_eval.yaml:22-42](), [README.md:204](), [README.md:170]()

## Dream/DiffuCoder Models (Adapted Full-Attention)

Dream and DiffuCoder models are adapted from autoregressive language models to support diffusion-based generation while maintaining full attention mechanisms.

### Key Characteristics

- **Adapted architecture**: Modified from existing autoregressive models
- **Full attention preservation**: Maintains standard attention patterns
- **Flexible sampling**: Supports both static and dynamic unmasking strategies
- **AR compatibility**: Can fall back to autoregressive generation

### Configuration Parameters

```mermaid
graph LR
    subgraph "Dream Model Configuration"
        A["model_base: dream"] --> B["Sampling Parameters"]
        B --> C["steps: 1024"]
        B --> D["block_size: 32"]
        B --> E["further_horizon: 128"]
        
        A --> F["Generation Control"]
        F --> G["alg_temp: 0"]
        F --> H["pad_target_penalty: 1.0"]
        F --> I["target: confidence"]
        
        A --> J["Cache Optimization"]
        J --> K["use_cache: True"]
        J --> L["further_horizon: 128"]
    end
```

### Sampling Strategies

- **Static sampling**: Fixed number of tokens unmasked per step
- **Dynamic sampling**: Confidence-threshold based unmasking
- **Target selection**: Multiple criteria for token selection (`confidence`, `margin_confidence`, `neg_entropy`)

### Supported Training Methods

- **Semi-autoregressive SFT**: Using sliced data for block-based training
- **Random masking SFT**: Standard SFT with random token masking
- **AR training**: Traditional autoregressive fine-tuning
- **Random masking RL**: RL training with random masking patterns

**Sources:** [configs/dream_eval.yaml:23-36](), [README.md:206]()

## LLaDA/MMaDA Models (Pretrained Full-Attention)

LLaDA and MMaDA models leverage pretrained full-attention language models and adapt them for diffusion generation through specialized training procedures.

### Key Characteristics

- **Pretrained foundation**: Built on existing language model checkpoints
- **Full attention**: Standard transformer attention without modifications
- **Semi-AR capability**: Supports semi-autoregressive generation patterns
- **KV-cache optimization**: Enhanced caching with configurable horizons

### Configuration Parameters

```mermaid
graph LR
    subgraph "LLaDA Model Configuration"
        A["model_base: llada"] --> B["Unmasking Control"]
        B --> C["steps: 1024"]
        B --> D["block_size: 32"]
        B --> E["dynamic_threshold: 0.95"]
        
        A --> F["Performance Optimization"]
        F --> G["further_horizon: 128"]
        F --> H["use_cache: True"]
        F --> I["batch_size: 2"]
        
        A --> J["Generation Strategy"]
        J --> K["remasking_strategy"]
        J --> L["target: confidence"]
        J --> M["output_unmasking_history: True"]
    end
```

### KV-Cache Optimization

The `further_horizon` parameter enables performance optimization by extending the KV-cache sequence beyond the current block, balancing speed and generation quality.

### Supported Training Methods

- **Semi-autoregressive SFT**: Block-based training on pretrained weights
- **Random masking SFT**: SFT with randomly masked token patterns
- **Random masking RL**: RL optimization with masking-based objectives

**Sources:** [configs/llada_eval.yaml:21-39](), [README.md:208]()

## Architecture-Specific Generation Patterns

```mermaid
flowchart TD
    A["Input Sequence"] --> B{"Model Architecture"}
    
    B -->|"model_base: sdar"| C["Block Diffusion Generation"]
    B -->|"model_base: dream"| D["Full-Attention Sampling"]
    B -->|"model_base: llada"| E["Pretrained Diffusion"]
    
    C --> F["block_size: 4<br/>denoising_steps_per_block: 4"]
    D --> G["steps: 1024<br/>block_size: 32"]
    E --> H["steps: 1024<br/>further_horizon: 128"]
    
    F --> I["JetEngine Acceleration<br/>Tensor Parallelism"]
    G --> J["KV-Cache Optimization<br/>Dynamic Sampling"]
    H --> K["Cache Horizon Extension<br/>Confidence Targeting"]
    
    I --> L["Generated Output"]
    J --> L
    K --> L
```

**Sources:** [configs/sdar_eval.yaml:35-36](), [configs/dream_eval.yaml:25-33](), [configs/llada_eval.yaml:21-28]()

## Multi-Node Configuration Differences

Each model family has specific multi-node configuration requirements that extend their single-node parameters:

| Configuration | SDAR Models | Dream Models | LLaDA Models |
|---------------|------------|--------------|--------------|
| System setup | Required for tensor parallelism | Standard distributed setup | Standard distributed setup |
| Environment vars | `HTTP_PROXY`, `HF_HOME`, `env_name` | Same as SDAR | Same as SDAR |
| Parallelism | `tensor_parallel_size: 1-8` | Batch-level parallelism | Batch-level parallelism |

**Sources:** [configs/sdar_multinode_eval.yaml:7-12](), [configs/dream_multinode_eval.yaml:8-13](), [configs/llada_multinode_eval.yaml:8-13]()

---

# Page: Training Methods

# Training Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [configs/multinode_rl_dream.yaml](configs/multinode_rl_dream.yaml)
- [configs/multinode_rl_llada.yaml](configs/multinode_rl_llada.yaml)
- [configs/rl_dream.yaml](configs/rl_dream.yaml)
- [configs/rl_llada.yaml](configs/rl_llada.yaml)
- [train/train_trado_policy.py](train/train_trado_policy.py)
- [train/train_trado_value.py](train/train_trado_value.py)

</details>



This page explains the reinforcement learning and supervised fine-tuning methodologies supported by the TraceRL framework for diffusion language models. The training methods covered include TraceRL (trajectory-aware RL), random masking RL, coupled RL, and various supervised fine-tuning approaches.

For information about model architectures that these training methods apply to, see [Model Architectures](#3.1). For configuration details of these training methods, see [Training Configurations](#4.2).

## Overview of Training Methods

The framework supports multiple training paradigms designed specifically for diffusion language models, each with distinct masking and optimization strategies:

```mermaid
graph TD
    A[input_ids_lm] --> B{training.method}
    
    B -->|"TraceRL"| C[one_round_vectorized]
    B -->|"random_masking"| D[random_mask_generation]
    B -->|"coupled"| E[coupled_mask_generation]
    
    C --> F[step_map_processing]
    F --> G[trajectory_aware_masking]
    
    D --> H[uniform_random_masking]
    E --> I[complementary_masking]
    
    G --> J[collect_training_data]
    H --> J
    I --> J
    
    J --> K[forward_process]
    K --> L[policy_loss_calculation]
    
    subgraph "Configuration Parameters"
        M[block_size]
        N[shrink]
        O[lower_p_upper_p]
        P[eps_beta]
    end
    
    M --> C
    M --> D
    M --> E
    N --> C
    O --> D
    O --> E
    P --> K
```

**Training Method Selection Diagram**
Sources: [train/rl_sdar.py:429-577](), [configs/rl_sdar.yaml:60]()

## TraceRL: Trajectory-Aware Reinforcement Learning

TraceRL is the core training methodology that optimizes policies based on how diffusion models generate sequences. It uses step maps to track the generation trajectory and applies masking strategies that respect the block attention structure.

### Step Map Processing

The TraceRL method processes training data through step maps that define the generation order of tokens:

```mermaid
graph TD
    A[step_map_list] --> B[collapse_k_unique]
    B --> C[shrink_parameter_grouping]
    
    C --> D[one_round_vectorized]
    D --> E{has_any_tokens}
    
    E -->|"True"| F[extended_input_ids_b]
    E -->|"False"| G[break_loop]
    
    F --> H[pmask_b_generation]
    F --> I[noise_mask_creation]
    
    H --> J[minimum_step_selection]
    I --> K[mask_id_replacement]
    
    J --> L[new_step_map_b]
    K --> M[extended_sequence]
    
    L --> D
    M --> N[training_data_collection]
    
    subgraph "Block Processing"
        O[NB_blocks]
        P[block_size]
        Q[step_blk_reshaping]
    end
    
    O --> D
    P --> D
    Q --> D
```

**TraceRL Step Map Processing Flow**
Sources: [train/rl_sdar.py:366-424](), [train/rl_sdar.py:219-231]()

### Block Attention Masking

TraceRL leverages block attention patterns to efficiently process diffusion sequences:

| Component | Function | Parameters |
|-----------|----------|------------|
| `make_basic_block_attention` | Creates block attention bias matrix | `start_pos`, `block_size`, `L0`, `L1` |
| `process_pad` | Handles padding tokens in attention | `input_ids`, `pad_id` |
| `one_round_vectorized` | Processes single generation round | `step_map_b`, `mask_id`, `block_size` |

Sources: [train/rl_sdar.py:291-336](), [train/rl_sdar.py:344-361]()

## Random Masking RL

Random masking RL applies a PPO-like objective with randomly masked training data. This method creates training samples by randomly selecting tokens to mask within each block:

```mermaid
graph TD
    A[input_ids] --> B[block_iteration]
    B --> C[random_mask_generation]
    
    C --> D{torch.rand <= uniform_threshold}
    D -->|"True"| E[pmask_b_j_true]
    D -->|"False"| F[pmask_b_j_false]
    
    E --> G[mask_id_replacement]
    F --> H[original_token_preservation]
    
    G --> I[noise_b_j_creation]
    H --> I
    
    I --> J[extended_input_ids_concatenation]
    J --> K[pmask_concatenation]
    
    subgraph "Configuration"
        L[lower_p]
        M[upper_p]
        N[block_size]
    end
    
    L --> C
    M --> C
    N --> B
```

**Random Masking RL Process**
Sources: [train/rl_sdar.py:441-468]()

### Implementation Details

The random masking method processes each block independently:

```python
# Key parameters from config
lower_p = config.training.lower_p  # 0.1
upper_p = config.training.upper_p  # 0.9
block_size = config.training.block_size  # 4
```

Sources: [train/rl_sdar.py:436-437](), [configs/rl_sdar.yaml:66-67]()

## Coupled RL

Coupled RL extends random masking by introducing complementary masking patterns. For each random masking configuration, it creates an additional training sample using the complement mask:

```mermaid
graph TD
    A[input_ids] --> B[block_processing]
    B --> C[pmask_b_j_generation]
    
    C --> D[original_masking]
    C --> E[complement_masking]
    
    D --> F[noise_b_j]
    E --> G[coupled_noise_b_j]
    
    F --> H[extended_input_ids_b]
    G --> I[coupled_input_ids_b]
    
    H --> J[pmask_b]
    I --> K[coupled_pmask_b]
    
    J --> L[training_data_lists]
    K --> L
    
    L --> M[list_concatenation]
    M --> N[doubled_training_data]
    
    subgraph "Mask Relationships"
        O["pmask_b_j"]
        P["~pmask_b_j"]
    end
    
    O --> D
    P --> E
```

**Coupled RL Complementary Masking**
Sources: [train/rl_sdar.py:469-512]()

### Coupled Training Data Generation

The coupled method effectively doubles the training data by using both the original and complement masks:

| List | Content | Source |
|------|---------|---------|
| `extended_input_ids_list` | Original masked sequences | `pmask_b_j` |
| `coupled_input_ids_list` | Complementary masked sequences | `~pmask_b_j` |
| `reward_list` | Duplicated rewards | Same reward for both variants |

Sources: [train/rl_sdar.py:510-512]()

## Supervised Fine-Tuning Methods

The framework supports multiple SFT approaches depending on the model architecture:

```mermaid
graph TD
    A[model_base] --> B{Model_Type}
    
    B -->|"sdar"| C[Block_Attention_Models]
    B -->|"dream"| D[Adapted_Full_Attention]
    B -->|"llada"| E[Pretrained_Full_Attention]
    
    C --> F[semi_autoregressive_sft]
    C --> G[trace_sft]
    
    D --> F
    D --> H[random_masking_sft]
    D --> I[ar_training]
    
    E --> F
    E --> H
    
    subgraph "SFT_Training_Scripts"
        J[sft_sdar.py]
        K[sft_dream.py]
        L[sft_llada.py]
    end
    
    C --> J
    D --> K
    E --> L
```

**SFT Method Support Matrix**
Sources: [README.md:204-209]()

## Training Configuration and Implementation

### Forward Process and Loss Calculation

The core training loop implements a PPO-style policy optimization with clipping:

```mermaid
graph TD
    A[forward_process] --> B[attention_mask_creation]
    B --> C[model_forward_pass]
    C --> D[logits_concatenation]
    
    D --> E[log_softmax]
    E --> F[logp_new_tok_gathering]
    
    F --> G[ratio_calculation]
    G --> H[clipping_operation]
    
    H --> I[surrogate_loss]
    I --> J[kl_penalty]
    
    J --> K[total_loss]
    
    subgraph "Loss_Components"
        L[policy_loss]
        M[kl_loss]
        N[eps_clipping]
        O[beta_penalty]
    end
    
    I --> L
    J --> M
    H --> N
    J --> O
```

**Training Forward Process and Loss Calculation**
Sources: [train/rl_sdar.py:711-761]()

### Key Training Parameters

| Parameter | Purpose | Default Value | Config Path |
|-----------|---------|---------------|-------------|
| `eps` | PPO clipping parameter | 0.20 | `training.eps` |
| `beta` | KL penalty coefficient | 0.01 | `training.beta` |
| `shrink` | Step map aggregation factor | 1 | `training.shrink` |
| `use_kl_estimator_k3` | Advanced KL estimation | True | `training.use_kl_estimator_k3` |

Sources: [configs/rl_sdar.yaml:68-78]()

### Multi-node Training Support

The framework supports distributed training through DeepSpeed integration:

```python
# Multi-node configuration
deepspeed_file: "4_node_8_gpus_deepspeed_zero3"
num_node: 4
gradient_accumulation_steps: 8  # Reduced for multi-node
```

Sources: [configs/multinode_rl_sdar.yaml:23-25](), [configs/multinode_rl_sdar.yaml:61]()

---

# Page: Generation & Inference

# Generation & Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [configs/multinode_rl_dream.yaml](configs/multinode_rl_dream.yaml)
- [configs/multinode_rl_llada.yaml](configs/multinode_rl_llada.yaml)
- [configs/rl_dream.yaml](configs/rl_dream.yaml)
- [configs/rl_llada.yaml](configs/rl_llada.yaml)

</details>



This section covers the core generation and inference mechanisms used by diffusion language models in the framework. It details the block diffusion generation algorithm, sampling strategies, remasking approaches, and inference optimizations. For training methodologies, see [Training Methods](#3.2). For evaluation workflows and benchmarking, see [Model Evaluation](#6.1).

## Block Diffusion Generation Algorithm

The framework implements a block-based diffusion generation algorithm that operates by iteratively denoising masked tokens within structured blocks. The core algorithm is implemented in the `block_diffusion_generate` function, which manages the generation process through distinct prefill and decode stages.

```mermaid
flowchart TD
    A["block_diffusion_generate()"] --> B["Initialize prompt and masks"]
    B --> C["Create block_diffusion_attention_mask"]
    C --> D["Prefill Stage"]
    D --> E["Decode Stage Loop"]
    
    E --> F["Extract current block"]
    F --> G["Denoising Loop"]
    G --> H["model() forward pass"]
    H --> I["sample_with_temperature_topk_topp()"]
    I --> J["Apply remasking_strategy"]
    J --> K{"More blocks?"}
    K -->|Yes| E
    K -->|No| L["Return generated tokens"]
    
    subgraph "Remasking Strategies"
        M["sequential"]
        N["low_confidence_static"]
        O["low_confidence_dynamic"]
    end
    
    J --> M
    J --> N
    J --> O
```

**Block Diffusion Generation Flow**

The generation process operates on fixed-size blocks where tokens are unmasked progressively through multiple denoising steps:

| Stage | Purpose | Key Operations |
|-------|---------|----------------|
| Initialization | Setup generation context | Create attention masks, position IDs, initialize token sequences |
| Prefill | Process input prompt | Forward pass through prompt tokens, populate KV cache |
| Decode | Generate new blocks | Iterative denoising within each block using attention masks |

Sources: [generate.py:59-195]()

## Sampling Strategies

The framework supports two primary sampling approaches that determine how tokens are selected during generation:

### Static Sampling
Static sampling unmasks a fixed number of tokens at each denoising step, determined by `get_num_transfer_tokens()`. This approach provides predictable generation timing but may not adapt to varying confidence levels across tokens.

### Dynamic Sampling  
Dynamic sampling adjusts the number of unmasked tokens based on confidence thresholds. When using `low_confidence_dynamic` remasking, tokens above the `confidence_threshold` are automatically unmasked, potentially accelerating generation for high-confidence predictions.

```mermaid
graph LR
    A["Logits from model()"] --> B["sample_with_temperature_topk_topp()"]
    B --> C["Apply temperature scaling"]
    C --> D["top_k_logits() filtering"]
    D --> E["top_p_logits() filtering"]
    E --> F["torch.multinomial() sampling"]
    F --> G["Return tokens and probabilities"]
    
    subgraph "Sampling Parameters"
        H["temperature"]
        I["top_k"]
        J["top_p"]
    end
    
    H --> C
    I --> D
    J --> E
```

**Token Sampling Pipeline**

Sources: [generate.py:31-48](), [generate.py:10-28]()

## Remasking Strategies

The framework implements three distinct remasking strategies that control which tokens are unmasked during each denoising step:

### Sequential Remasking
Unmasks tokens in sequential order starting from the first masked position. The `transfer_index` is set for consecutive positions beginning at `first_mask_index`.

### Low Confidence Static
Selects the lowest confidence masked tokens for unmasking, maintaining a fixed number determined by `num_transfer_tokens[step]`. Uses `torch.topk()` on confidence scores to identify candidates.

### Low Confidence Dynamic  
Adaptively unmasks tokens based on confidence thresholds. If sufficient tokens exceed `confidence_threshold`, all high-confidence tokens are unmasked. Otherwise, falls back to static low-confidence selection.

```mermaid
flowchart TD
    A["Remasking Strategy Selection"] --> B{"remasking_strategy"}
    
    B -->|sequential| C["Sequential Strategy"]
    B -->|low_confidence_static| D["Static Low Confidence"]  
    B -->|low_confidence_dynamic| E["Dynamic Low Confidence"]
    
    C --> F["Find first_mask_index"]
    F --> G["Set transfer_index for consecutive tokens"]
    
    D --> H["Calculate confidence scores"]
    H --> I["torch.topk() selection"]
    I --> J["Set transfer_index for lowest confidence"]
    
    E --> K["Calculate confidence scores"]
    K --> L{"Tokens > confidence_threshold?"}
    L -->|Sufficient| M["Unmask high confidence tokens"]
    L -->|Insufficient| N["Fall back to torch.topk()"]
    
    G --> O["Apply cur_x[transfer_index] = x0[transfer_index]"]
    J --> O
    M --> O
    N --> O
```

**Remasking Strategy Decision Tree**

Sources: [generate.py:153-188]()

## Inference Optimizations

The framework incorporates several optimization techniques to accelerate inference:

### KV-Cache Management
Uses `DynamicCache` from transformers to cache key-value pairs across generation steps. The cache is populated during prefill and updated selectively during decode to avoid redundant computations.

### Block Attention Masks
Constructs `block_diffusion_attention_mask` using `torch.tril()` to create lower triangular block patterns. This restricts attention to previously generated blocks while allowing full attention within the current block.

### Accelerated Engines
Supports integration with specialized inference engines:

| Engine | Purpose | Implementation |
|--------|---------|----------------|
| KV-cache optimization | Fast-dLLM integration | Improved cache management |
| JetEngine | nano-vllm based acceleration | High-throughput inference |
| DeepSpeed | Multi-node scaling | Distributed inference support |

```mermaid
graph TB
    A["Inference Request"] --> B["Model Architecture Detection"]
    
    B --> C{"Model Type"}
    C -->|Block Attention| D["TraDo/SDAR Models"]
    C -->|Full Attention Adapted| E["Dream/DiffuCoder Models"]  
    C -->|Full Attention Pretrained| F["LLaDA/MMaDA Models"]
    
    D --> G["Block diffusion with native attention"]
    E --> H["Semi-autoregressive adaptation"]
    F --> I["Random masking adaptation"]
    
    G --> J["Optimization Layer"]
    H --> J
    I --> J
    
    J --> K["DynamicCache KV management"]
    J --> L["JetEngine acceleration"]
    J --> M["Multi-node DeepSpeed"]
    
    K --> N["Generated Output"]
    L --> N
    M --> N
```

**Model Architecture and Optimization Pipeline**

Sources: [generate.py:78-109](), [README.md:39](), [README.md:169]()

## Position and Attention Management

The generation algorithm carefully manages position IDs and attention patterns to maintain coherent block-based generation:

### Position ID Handling
Creates sequential position IDs using `torch.arange(total_length)` that span the entire generation context. Position IDs are sliced appropriately for each block during the decode stage.

### Attention Mask Construction
The `block_diffusion_attention_mask` is constructed by:
1. Creating a lower triangular block mask with `torch.tril()`
2. Expanding to token-level using `repeat_interleave(block_length)`  
3. Adding batch dimension with `unsqueeze(0)`

This ensures that each block can attend to all previous blocks and all tokens within the current block, implementing the causal block attention pattern required for diffusion language models.

Sources: [generate.py:84-88](), [generate.py:117-123]()

---

# Page: Reward Calculation System

# Reward Calculation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/readme.md](data/readme.md)
- [reward/aggregate_data_v.py](reward/aggregate_data_v.py)
- [reward/math_utils_v.py](reward/math_utils_v.py)
- [reward/reward_v.py](reward/reward_v.py)
- [reward/rl_aggregate_data_v.py](reward/rl_aggregate_data_v.py)
- [reward/rl_reward_v.py](reward/rl_reward_v.py)
- [reward/rl_vprocess_divide_data.py](reward/rl_vprocess_divide_data.py)
- [reward/rl_vprocess_reward.py](reward/rl_vprocess_reward.py)

</details>



## Purpose and Scope

The Reward Calculation System computes reward signals for training diffusion language models via reinforcement learning. This system evaluates model outputs across three task types: mathematical reasoning, code generation, and multimodal understanding. It provides both **outcome rewards** (scalar rewards based on final correctness) and **process rewards** (fine-grained step-level signals for intermediate reasoning steps).

For information about how these rewards are integrated into the RL training loop, see [Reinforcement Learning Training](#5.2). For details on the RL pipeline orchestration, see [RL Pipeline Stages](#7.1).

## System Architecture

```mermaid
graph TB
    subgraph Rollout["Sample Generation Phase"]
        SAMPLE["Model Rollout<br/>*_rl_rollout.py"]
        OUTPUT["Generated Outputs<br/>outputs-rl-{model}-{dataset}.json"]
    end
    
    subgraph RewardCalc["Reward Calculation Phase"]
        ROUTE{Task Type}
        
        MATH["Math Reward<br/>rl_reward_v.py<br/>reward_v.py"]
        CODE["Code Reward<br/>rl_execute.py"]
        MULTIMODAL["Multimodal Reward<br/>rl_vprocess_divide_data.py"]
        
        MATHUTIL["math_utils_v.py<br/>is_equal()<br/>is_latex_equal()"]
        EXEC["Code Execution<br/>assert/stdio testing"]
        CLIP["CLIP Score<br/>clip_score()"]
    end
    
    subgraph ProcessReward["Process Reward (Optional)"]
        DIVIDE["rl_vprocess_divide_data.py<br/>Divide data into chunks"]
        VLMPR["vlm_process_reward.py<br/>Per-chunk evaluation"]
        PROCREW["rl_vprocess_reward.py<br/>Aggregate to step-level"]
    end
    
    subgraph Normalization["Reward Normalization"]
        ZNORM["z_score_normalize()<br/>Per-task normalization"]
        FILTER["Filter proportion<br/>0.05 < p < 0.95"]
    end
    
    subgraph Output["Training Data Output"]
        OPTDATA["optimization_data.json<br/>prompt, response, reward, step_map"]
    end
    
    SAMPLE --> OUTPUT
    OUTPUT --> ROUTE
    
    ROUTE -->|"data_type: math"| MATH
    ROUTE -->|"is_code_task: true"| CODE
    ROUTE -->|"data_type: mmu"| MULTIMODAL
    
    MATH --> MATHUTIL
    CODE --> EXEC
    MULTIMODAL --> CLIP
    
    MATHUTIL --> ZNORM
    EXEC --> ZNORM
    CLIP --> ZNORM
    
    ZNORM --> FILTER
    FILTER --> OPTDATA
    
    OUTPUT --> DIVIDE
    DIVIDE --> VLMPR
    VLMPR --> PROCREW
    PROCREW --> OPTDATA
    
    style ROUTE fill:#f9f9f9
    style ZNORM fill:#f9f9f9
    style OPTDATA fill:#f9f9f9
```

**Sources:** [reward/rl_reward_v.py](), [reward/math_utils_v.py](), [reward/rl_vprocess_reward.py](), [reward/rl_vprocess_divide_data.py](), [data/readme.md]()

## Reward Types

The system provides two categories of rewards:

| Reward Type | Granularity | Use Case | Configuration |
|-------------|-------------|----------|---------------|
| **Outcome Reward** | Single scalar per response | Standard RL training | `rl_*.yaml` configs |
| **Process Reward** | Vector of step-level rewards | Fine-grained RLHF | `*_process_reward_rlhf_with_value.yaml` |

### Outcome Rewards

Outcome rewards evaluate the final correctness of a generated response. Each response receives a single scalar reward value that is z-score normalized across all responses for a given task.

**Sources:** [reward/rl_reward_v.py:102-127]()

### Process Rewards

Process rewards provide fine-grained signals for intermediate reasoning steps. The response is divided into chunks of length `reward_chunk_length` (typically 200 tokens), and each chunk receives an independent reward signal. These chunk-level rewards are assigned to the final token position within each chunk based on the `step_map`.

**Sources:** [reward/rl_vprocess_reward.py:32-143]()

## Math Task Rewards

Mathematical reasoning tasks use symbolic equivalence checking to compare model predictions against ground truth answers.

### Equivalence Checking Pipeline

```mermaid
graph LR
    subgraph Input["Input Strings"]
        PRED["Predicted Answer<br/>extracted_output"]
        GT["Ground Truth<br/>ground_truth_answer"]
    end
    
    subgraph Extraction["Answer Extraction"]
        BOXED["last_boxed_only_string()<br/>Find \\boxed{...}"]
        REMOVE["remove_boxed()<br/>Extract content"]
        FALLBACK["get_answer_str()<br/>Return full string if no box"]
    end
    
    subgraph YesNo["Yes/No Detection"]
        YESNOCHECK["normalize_yes_no_token()<br/>Detect yes/no answers"]
        YESNOCOMP["Compare tokens<br/>yes == yes, no == no"]
    end
    
    subgraph SymbolicCheck["Symbolic Equivalence"]
        ISEQUIV["is_equiv()<br/>String normalization"]
        STRIP["_strip_string()<br/>Remove units, spaces, etc"]
        FLOAT["Float comparison"]
    end
    
    subgraph LatexCheck["LaTeX Evaluation"]
        REPEAT["repeatness()<br/>Check for repetition"]
        PARSE["parse_latex()<br/>Parse to SymPy"]
        EVAL["sym.evalf()<br/>Numerical evaluation"]
        NORM["normalize_final_answer()<br/>Normalize notation"]
    end
    
    subgraph Result["Final Decision"]
        EQUAL["is_equal()<br/>async wrapper"]
        CORRECT["correctness: true/false"]
    end
    
    PRED --> BOXED
    GT --> BOXED
    BOXED --> REMOVE
    REMOVE --> FALLBACK
    
    FALLBACK --> YESNOCHECK
    YESNOCHECK --> YESNOCOMP
    YESNOCOMP -->|"Both yes/no"| CORRECT
    
    YESNOCOMP -->|"Not yes/no"| ISEQUIV
    ISEQUIV --> STRIP
    STRIP --> FLOAT
    FLOAT -->|"Equal"| CORRECT
    
    FLOAT -->|"Not equal"| REPEAT
    REPEAT --> PARSE
    PARSE --> EVAL
    EVAL --> NORM
    NORM --> CORRECT
    
    CORRECT --> EQUAL
    
    style YESNOCOMP fill:#f9f9f9
    style CORRECT fill:#f9f9f9
```

**Sources:** [reward/math_utils_v.py:455-541]()

### Key Functions

#### `is_equal(str1, str2, executor, math_mode="legacy")`
Asynchronous function that determines mathematical equivalence between two strings.

**Location:** [reward/math_utils_v.py:500-504]()

**Modes:**
- `legacy`: Uses SymPy parsing with 1-second timeout
- `math_verify`: Uses math_verify library for verification

**Flow:**
1. Quick yes/no check via `normalize_yes_no_token()`
2. Fast equivalence check via `is_equiv()` with string normalization
3. Full LaTeX symbolic evaluation via `is_latex_equal()`

#### `is_latex_equal(str1, str2, executor, math_mode="legacy")`
Evaluates mathematical expressions using SymPy LaTeX parser.

**Location:** [reward/math_utils_v.py:248-282]()

**Features:**
- Repetition detection via `repeatness()` to avoid infinite loops
- Symbolic equality check: `sym1 == sym2`
- Numerical equality check: `val1 == val2`
- Fallback to normalized string comparison
- 1-second timeout per comparison

#### `normalize_final_answer(final_answer)`
Normalizes mathematical notation by removing units, standardizing LaTeX, and extracting boxed answers.

**Location:** [reward/math_utils_v.py:185-219]()

**Transformations:**
- Remove units: `"square"`, `"dollars"`, `"cm"`, etc.
- Normalize LaTeX: `\frac12` → `\frac{1}{2}`
- Extract from decorators: `\boxed{...}`, `\textbf{...}`
- Normalize numbers: `100,000` → `100000`

**Sources:** [reward/math_utils_v.py:125-219]()

### Yes/No Answer Handling

Special logic handles binary yes/no answers common in mathematical reasoning:

```mermaid
graph TB
    TEXT["Response Text"]
    
    EXTRACT["extract_yes_no_from_text()<br/>Search for yes/no patterns"]
    
    BOXED["Check \\boxed{} content"]
    ANCHOR["Check 'answer is' phrases<br/>ANCHOR_RE pattern"]
    FULLTEXT["Check full text"]
    
    NORMALIZE["normalize_yes_no_token()<br/>Strip punctuation & LaTeX"]
    
    ENUM["Check for enumerations<br/>'yes/no' or 'no/yes'"]
    CASEFOLD["Casefold to 'yes' or 'no'"]
    
    RESULT["Return 'yes' or 'no' or None"]
    
    TEXT --> EXTRACT
    EXTRACT --> BOXED
    BOXED --> NORMALIZE
    BOXED --> ANCHOR
    ANCHOR --> NORMALIZE
    ANCHOR --> FULLTEXT
    FULLTEXT --> NORMALIZE
    
    NORMALIZE --> ENUM
    ENUM -->|"Not enumeration"| CASEFOLD
    ENUM -->|"Is enumeration"| RESULT
    CASEFOLD --> RESULT
    
    style ENUM fill:#f9f9f9
    style RESULT fill:#f9f9f9
```

**Sources:** [reward/math_utils_v.py:14-77]()

### Correctness Computation

The main reward script [reward/rl_reward_v.py]() orchestrates correctness computation:

```python
# Parallel async evaluation with ThreadPoolExecutor
async def get_correctness_all():
    executor = ThreadPoolExecutor(max_workers=64)
    tasks = [math_utils_v.is_equal(
                extracted_output_list[p],
                data[index_list[p]]["ground_truth_answer"],
                executor
            ) for p in range(len(index_list))]
    return await asyncio.gather(*tasks)

correctness_all = asyncio.run(get_correctness_all())
```

**Sources:** [reward/rl_reward_v.py:83-96]()

## Code Task Rewards

Code generation tasks use execution-based validation. The execution logic is referenced in the dataset documentation but implemented in `rl_execute.py`.

### Test Methods

| Test Method | Validation Approach | Dataset Examples |
|-------------|-------------------|------------------|
| `function` | Assert-based testing | MBPP, HumanEval |
| `stdio` | Input/output comparison | LiveCodeBench |

### Dataset Format

Code tasks require specific fields in the dataset JSON:

**Common Fields:**
- `question`: Task description
- `test_time_limit`: Execution timeout (typically 1 second)
- `test_method`: `"function"` or `"stdio"`

**Function Method:**
- `test_list`: List of assert statements
- `Prefix`: Function signature/imports

Example:
```json
{
  "test_method": "function",
  "test_list": [
    "assert my_sum(1, 2) == 3",
    "assert my_sum(0, 0) == 0"
  ],
  "Prefix": "def my_sum(a, b):\n"
}
```

**Stdio Method:**
- `test_input`: List of input strings
- `test_output`: List of expected output strings

Example:
```json
{
  "test_method": "stdio",
  "test_input": ["1\n2\n", "3\n4\n"],
  "test_output": ["3\n", "7\n"]
}
```

**Sources:** [data/readme.md:53-79]()

### Execution Flow

While the execution script is not provided in the files, the dataset documentation indicates:

1. Code is extracted from model output
2. For `function` method: Execute assert statements
3. For `stdio` method: Run code with test inputs and compare outputs
4. Correctness determined by all tests passing
5. Timeout enforced via `test_time_limit`

## Multimodal Rewards

Multimodal tasks combine mathematical reasoning with image captioning, using different reward computation strategies for each.

### Dual Reward Strategy

```mermaid
graph TB
    DATA["Dataset Sample"]
    
    CAPTION{is_caption flag}
    
    MATHPATH["Math/VQA Path"]
    CAPPATH["Caption Path"]
    
    MATHREWARD["is_equal() check<br/>Symbolic equivalence"]
    CLIPREWARD["CLIP Score<br/>Image-text similarity"]
    
    NORMALIZE["z_score_normalize()<br/>Separate normalization"]
    
    MATHPATH --> MATHREWARD
    CAPPATH --> CLIPREWARD
    
    DATA --> CAPTION
    CAPTION -->|"False"| MATHPATH
    CAPTION -->|"True"| CAPPATH
    
    MATHREWARD --> NORMALIZE
    CLIPREWARD --> NORMALIZE
    
    style CAPTION fill:#f9f9f9
    style NORMALIZE fill:#f9f9f9
```

**Sources:** [reward/rl_vprocess_divide_data.py:108-148]()

### CLIP Score Calculation

For image captioning tasks, the system computes CLIP scores measuring image-text alignment:

**Implementation:** [reward/rl_vprocess_divide_data.py:40-78]()

**Key Components:**

1. **Image Loading:**
   ```python
   def load_image_uint8(path: str, image_root: str | None, resolution: int | None):
       # Join with image_root if relative path
       # Resize to resolution (e.g., 336)
       # Convert to uint8 tensor
   ```

2. **CLIP Tokenization:**
   ```python
   # Truncate to 77 tokens (CLIP max length)
   enc = clip_hf_tokenizer(
       text,
       add_special_tokens=True,
       truncation=True,
       max_length=77,
       return_attention_mask=False
   )
   ```

3. **Score Computation:**
   ```python
   score = clip_score_fn(img_tensor, text_trunc)
   # Uses clip-vit-large-patch14-336 by default
   ```

**Sources:** [reward/rl_vprocess_divide_data.py:47-78]()

### Reward Assignment

The script [rl_vprocess_divide_data.py]() processes both math and caption tasks:

```python
for i in range(len(data)):
    is_caption = bool(data[i].get("is_caption", False))
    
    if is_caption:
        metric_list = data[i]["clip_scores"]
    else:
        metric_list = data[i]["correctness"]
    
    rewards = z_score_normalize(metric_list)
```

**Sources:** [reward/rl_vprocess_divide_data.py:167-183]()

## Process Reward Calculation

Process rewards provide fine-grained credit assignment at the token level, enabling models to learn from intermediate reasoning steps.

### Architecture Overview

```mermaid
graph TB
    subgraph DataPrep["Data Preparation"]
        DIVIDE["rl_vprocess_divide_data.py<br/>Compute outcome rewards<br/>Divide into node chunks"]
        OUTPUTS["outputs-{node_index}-*.json<br/>Per-node rollout data"]
    end
    
    subgraph ProcessEval["Process-Level Evaluation"]
        VLM["vlm_process_reward.py<br/>Evaluate chunk continuations"]
        CHUNKS["Chunk-level rewards<br/>process_reward_list[j][k]"]
    end
    
    subgraph StepAssignment["Step-Level Assignment"]
        PROCREW["rl_vprocess_reward.py<br/>Map chunks to tokens"]
        STEPMAP["step_map indexing<br/>Assign to max step in chunk"]
    end
    
    subgraph Normalization["Cross-Response Normalization"]
        ZNORM["z_score_normalize()<br/>Normalize chunk k across all j"]
        FALLBACK["Fallback to outcome reward<br/>If all chunk samples equal"]
    end
    
    subgraph Output["Training Data"]
        TRAINDATA["optimization_data.json<br/>reward: List[float] (length L)"]
    end
    
    DIVIDE --> OUTPUTS
    OUTPUTS --> VLM
    VLM --> CHUNKS
    CHUNKS --> PROCREW
    
    PROCREW --> ZNORM
    ZNORM --> FALLBACK
    FALLBACK --> STEPMAP
    
    STEPMAP --> TRAINDATA
    
    style ZNORM fill:#f9f9f9
    style TRAINDATA fill:#f9f9f9
```

**Sources:** [reward/rl_vprocess_reward.py]()

### Configuration Parameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `reward_chunk_length` | Tokens per reward chunk | 200 |
| `k_sample` | Rollout samples per chunk | 3 |
| `process_reward_chunk_size` | Same as `reward_chunk_length` | 200 |

**Sources:** [reward/rl_vprocess_reward.py:32]()

### Chunk-to-Step Mapping

The process reward system maps chunk-level rewards to individual token positions using the `step_map`:

```python
# For each chunk k
chunk_start = k * reward_chunk_length
chunk_end = min((k + 1) * reward_chunk_length, L)

# Find the maximum denoising step in this chunk
window_vals = step_map_j[chunk_start:chunk_end]
max_step = max(window_vals)

# Assign reward to positions at max_step
for idx in range(chunk_start, chunk_end):
    if step_map_j[idx] == max_step:
        process_reward[j][idx] = reward_value
```

**Implementation:** [reward/rl_vprocess_reward.py:123-142]()

**Rationale:** Assigning the reward to the maximum denoising step within each chunk provides credit to the most recently generated tokens in that chunk, which have the strongest causal relationship with the chunk's quality.

**Sources:** [reward/rl_vprocess_reward.py:114-143]()

### Cross-Response Normalization

Process rewards are normalized across all responses for each chunk position to ensure comparable scales:

```python
# For each chunk position k
for k in range(max_nk):
    # Collect all responses that have chunk k
    vals = []
    for j in range(n_j):
        if k < len(raw_chunk_scores[j]):
            vals.append(raw_chunk_scores[j][k])
    
    # Z-score normalize across responses
    vals_norm = z_score_normalize(vals)
    
    # Update normalized scores
    for jj, v in zip(idx_map, vals_norm):
        norm_chunk_scores[jj][k] = v
```

**Sources:** [reward/rl_vprocess_reward.py:100-112]()

### Fallback Strategy

When all continuation samples for a chunk have identical rewards, the system falls back to the outcome reward:

```python
outcome_r = 2 * float(outcome_list[j]) - 1.0  # Convert to {-1, 1}

for k in range(len(pr_lists)):
    samples = pr_lists[k] if isinstance(pr_lists[k], list) else []
    
    # If all samples are identical and non-zero, use mean
    if samples and len(set(samples)) == 1 and mean(samples) != 0:
        raw_val = mean(samples)
    else:
        # Otherwise, use outcome reward
        raw_val = outcome_r
```

**Sources:** [reward/rl_vprocess_reward.py:83-94]()

## Reward Normalization

All reward types undergo z-score normalization to ensure consistent scale across tasks and responses.

### Z-Score Normalization

```python
def z_score_normalize(lst):
    if len(lst) <= 1:
        return lst[:]
    mean = sum(lst) / len(lst)
    std = (sum((x - mean) ** 2 for x in lst) / len(lst)) ** 0.5
    if std == 0:
        return [0 for _ in lst]
    return [(x - mean) / std for x in lst]
```

**Properties:**
- Mean = 0, Standard Deviation = 1
- Maintains relative ordering
- Handles edge cases (empty lists, zero variance)

**Sources:** [reward/rl_reward_v.py:102-107](), [reward/rl_vprocess_reward.py:18-26]()

### Task-Level Filtering

For RL training, tasks are filtered based on correctness proportion to ensure informative gradients:

```python
proportion = sum(correctness) / len(correctness)

# Skip tasks that are too easy or too hard
if proportion > 0.95 or proportion < 0.05:
    continue
```

**Rationale:** Tasks where all or nearly all responses are correct/incorrect provide minimal learning signal, as the normalized rewards will be near-zero.

**Sources:** [reward/rl_reward_v.py:129-132]()

### Length Penalty

Optionally enforce maximum response length constraints:

```python
if config.reward.strict_len_check:
    for j in range(len(lengths)):
        # Mark as incorrect if too long
        if lengths[j] >= config.rollout.max_gen_length - 5:
            metric_list[j] = False
```

**Sources:** [reward/rl_reward_v.py:119-124]()

## Multi-Node Aggregation

For distributed training, reward calculation is parallelized across nodes and aggregated centrally.

### Aggregation Pipeline

```mermaid
graph LR
    subgraph Nodes["Worker Nodes"]
        N0["Node 0<br/>outputs-0-*.json"]
        N1["Node 1<br/>outputs-1-*.json"]
        NK["Node K<br/>outputs-K-*.json"]
    end
    
    subgraph Aggregation["rl_aggregate_data_v.py"]
        COLLECT["Collect all node files"]
        MERGE["Concatenate data"]
        CLEANUP["Remove node-specific files"]
    end
    
    subgraph Output["Aggregated Output"]
        FINAL["outputs-*.json<br/>Combined results"]
    end
    
    N0 --> COLLECT
    N1 --> COLLECT
    NK --> COLLECT
    
    COLLECT --> MERGE
    MERGE --> CLEANUP
    CLEANUP --> FINAL
    
    style MERGE fill:#f9f9f9
    style FINAL fill:#f9f9f9
```

**Sources:** [reward/rl_aggregate_data_v.py]()

### Implementation

```python
num_slice = config.experiment.num_node
final_data = []

for i in range(num_slice):
    file_name_sub = f"../outputs-{i}-{outputs_name}.json"
    
    with open(file_name_sub, 'r') as f:
        data = json.load(f)
    
    # Remove temporary file
    os.remove(file_name_sub)
    
    # Accumulate
    final_data = final_data + data

# Write aggregated file
with open(final_file_name, "w") as f:
    json.dump(final_data, f, indent=2)
```

**Sources:** [reward/rl_aggregate_data_v.py:35-45]()

## Output Format

### Outcome Reward Output

The training data format for outcome rewards:

```json
{
  "prompt": "Solve the equation: 2x + 3 = 7",
  "response": "Let me solve this step by step...\n\n\\boxed{2}",
  "reward": 1.2,
  "step_map": [0, 0, 1, 1, 2, 2, 3, 3, ...]
}
```

**Fields:**
- `prompt`: Input question with chat template applied
- `response`: Full generated output including reasoning
- `reward`: Scalar z-score normalized reward
- `step_map`: Denoising step index for each token position
- `image_token_ids`: (Multimodal only) Vision token IDs
- `image_abs_path`: (Multimodal only) Absolute path to image

**Sources:** [reward/rl_reward_v.py:134-146]()

### Process Reward Output

The training data format for process rewards:

```json
{
  "prompt": "Solve the equation: 2x + 3 = 7",
  "response": "Let me solve this step by step...\n\n\\boxed{2}",
  "reward": [0.0, 0.0, 0.5, 0.5, 1.2, 1.2, 0.8, 0.8, ...],
  "step_map": [0, 0, 1, 1, 2, 2, 3, 3, ...]
}
```

**Fields:**
- `reward`: List of per-token rewards (length matches response)
- Other fields same as outcome reward format

**Sources:** [reward/rl_vprocess_reward.py:145-158]()

## Integration with RL Pipeline

The reward calculation system integrates into the RL training pipeline at the reward phase:

```mermaid
graph LR
    ROLLOUT["Rollout Phase<br/>*_rl_rollout.py"]
    
    EXECUTE["Execute Phase<br/>rl_execute.py<br/>(code tasks only)"]
    
    REWARD["Reward Phase<br/>rl_reward_v.py<br/>rl_vprocess_divide_data.py"]
    
    PROCREW["Process Reward<br/>vlm_process_reward.py<br/>rl_vprocess_reward.py<br/>(optional)"]
    
    TRAIN["Training Phase<br/>train_*_policy.py"]
    
    ROLLOUT --> EXECUTE
    EXECUTE --> REWARD
    REWARD --> PROCREW
    REWARD --> TRAIN
    PROCREW --> TRAIN
    
    style REWARD fill:#f9f9f9
```

**Sources:** High-level system diagrams (Diagram 2)

### Configuration Routing

Reward calculation is triggered by the RL orchestration scripts based on task type:

```python
# In rl.py or multinode_rl.py
if config.dataset.data_type == "math" or config.dataset.data_type == "mmu":
    # Math reward calculation
    subprocess.run(["python", "reward/rl_reward_v.py", f"config={config_path}"])
elif config.dataset.is_code_task:
    # Code execution + reward
    subprocess.run(["python", "reward/rl_execute.py", f"config={config_path}"])

# Optional process reward
if config.model.use_process_reward:
    subprocess.run(["python", "reward/rl_vprocess_reward.py", f"config={config_path}"])
```

**Sources:** High-level system diagrams (Diagram 2)

## Summary

The Reward Calculation System provides a comprehensive framework for evaluating diffusion language model outputs across multiple domains:

| Task Type | Evaluation Method | Key Files | Granularity |
|-----------|------------------|-----------|-------------|
| **Math** | Symbolic equivalence | `math_utils_v.py`, `rl_reward_v.py` | Outcome or Process |
| **Code** | Execution validation | `rl_execute.py` | Outcome |
| **Multimodal** | CLIP + Math equivalence | `rl_vprocess_divide_data.py` | Outcome or Process |

All rewards undergo z-score normalization and optional length filtering before being used in policy training. The system supports both single-node and distributed computation with automatic aggregation.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/readme.md](configs/readme.md)

</details>



The dLLM-RL framework uses a YAML-based configuration system to control all aspects of training, evaluation, and inference. Each configuration file governs a single project or job, specifying the model architecture, dataset, resource allocation, training hyperparameters, and execution mode (single-node or multi-node).

The configuration system is read by orchestration scripts (`rl.py`, `multinode_rl.py`, `eval.py`, `multinode_eval.py`) and SFT training scripts (`sft_*.py`) which load parameters and route execution to architecture-specific implementations. All configurations reside in the `configs/` directory with comprehensive documentation in [configs/readme.md:1-319]().

This page provides an overview of the configuration architecture. For detailed parameter specifications, see:
- [Configuration Overview](#4.1) - File structure and parameter categories
- [Training Configurations](#4.2) - SFT and RL parameters
- [Evaluation Configurations](#4.3) - Inference and benchmark settings
- [DeepSpeed & Distributed Configurations](#4.4) - Multi-node setup

## Configuration File Organization

The `configs/` directory contains YAML files organized by task type (evaluation, SFT, RL) and deployment mode (single-node vs multi-node). Configuration files are selected based on the target model architecture and training paradigm.

### Configuration Directory Structure

```mermaid
graph TB
    configs["configs/"]
    
    subgraph "Single-Node Configs"
        eval_single["Evaluation<br/>*_eval.yaml"]
        sft_single["SFT<br/>sft_*.yaml"]
        rl_single["RL<br/>rl_*.yaml"]
    end
    
    subgraph "Multi-Node Configs"
        eval_multi["Evaluation<br/>*_multinode_eval.yaml"]
        rl_multi["RL<br/>multinode_rl_*.yaml"]
    end
    
    subgraph "Model-Specific Configs"
        trado["TraDo/SDAR<br/>rl_trado.yaml<br/>sft_trado.yaml<br/>trado_eval.yaml"]
        dream["Dream/DiffuCoder<br/>rl_dream.yaml<br/>sft_dream.yaml<br/>dream_eval.yaml"]
        llada["LLaDA/MMaDA<br/>rl_llada.yaml<br/>sft_llada.yaml<br/>llada_eval.yaml"]
        multimodal["Multimodal<br/>rl_lladav.yaml<br/>sft_lladav.yaml<br/>lladav_eval.yaml<br/>mmada_v_eval.yaml"]
    end
    
    subgraph "Specialized Configs"
        value["With Value Model<br/>*_with_value.yaml"]
        process["Process Reward<br/>*_process_reward_rlhf_with_value.yaml"]
        code["Code Tasks<br/>*_code.yaml"]
    end
    
    configs --> eval_single
    configs --> sft_single
    configs --> rl_single
    configs --> eval_multi
    configs --> rl_multi
    
    eval_single --> trado
    eval_single --> dream
    eval_single --> llada
    eval_single --> multimodal
    
    sft_single --> trado
    sft_single --> dream
    sft_single --> llada
    sft_single --> multimodal
    
    rl_single --> trado
    rl_single --> dream
    rl_single --> llada
    rl_single --> multimodal
    
    rl_single --> value
    rl_single --> process
    rl_single --> code
```

**Configuration File Naming Convention:**
- Base configs: `{model}_{task}.yaml` (e.g., `rl_sdar.yaml`, `sft_dream.yaml`)
- Multi-node: `multinode_{task}_{model}.yaml` or `{model}_multinode_{task}.yaml`
- With value model: `{task}_{model}_with_value.yaml`
- Process reward: `{task}_{model}_process_reward_rlhf_with_value.yaml`

Sources: [configs/readme.md:1-55](), [configs/readme.md:129-293]()

## Configuration Execution Flow

Configuration files are loaded by orchestration scripts which parse the YAML, validate parameters, and route execution to model-specific implementations.

### Configuration to Script Mapping

```mermaid
graph LR
    subgraph "Configuration Files"
        eval_cfg["*_eval.yaml"]
        sft_cfg["sft_*.yaml"]
        rl_cfg["rl_*.yaml"]
        multinode_rl_cfg["multinode_rl_*.yaml"]
        multinode_eval_cfg["*_multinode_eval.yaml"]
    end
    
    subgraph "Orchestration Scripts"
        eval_py["eval.py"]
        multinode_eval_py["multinode_eval.py"]
        rl_py["rl.py"]
        multinode_rl_py["multinode_rl.py"]
    end
    
    subgraph "Training Scripts"
        sft_trado["train/sft_trado.py"]
        sft_sdar["train/sft_sdar.py"]
        sft_dream["train/sft_dream.py"]
        sft_llada["train/sft_llada.py"]
        sft_mmada["train/sft_mmada.py"]
    end
    
    subgraph "Pipeline Scripts"
        rollout["*_rl_rollout.py"]
        execute["rl_execute.py"]
        reward["rl_reward.py"]
        train_policy["train_*_policy.py"]
        train_value["train_*_value.py"]
    end
    
    eval_cfg -->|"config=configs/CONFIG"| eval_py
    multinode_eval_cfg -->|"config=configs/CONFIG"| multinode_eval_py
    
    sft_cfg -->|"accelerate launch<br/>config=configs/CONFIG"| sft_trado
    sft_cfg -->|"accelerate launch<br/>config=configs/CONFIG"| sft_sdar
    sft_cfg -->|"accelerate launch<br/>config=configs/CONFIG"| sft_dream
    sft_cfg -->|"accelerate launch<br/>config=configs/CONFIG"| sft_llada
    sft_cfg -->|"accelerate launch<br/>config=configs/CONFIG"| sft_mmada
    
    rl_cfg -->|"config=configs/CONFIG"| rl_py
    multinode_rl_cfg -->|"config=configs/CONFIG"| multinode_rl_py
    
    rl_py --> rollout
    rl_py --> execute
    rl_py --> reward
    rl_py --> train_policy
    rl_py --> train_value
    
    multinode_rl_py --> rollout
    multinode_rl_py --> execute
    multinode_rl_py --> reward
    multinode_rl_py --> train_policy
    multinode_rl_py --> train_value
```

**Command Line Usage:**
- Evaluation: `python eval.py config=configs/trado_eval.yaml`
- SFT: `accelerate launch --config_file accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml train/sft_trado.py config=configs/sft_trado.yaml`
- RL: `python rl.py config=configs/rl_trado.yaml`

Sources: [configs/readme.md:56-121]()

### Model Architecture to Configuration Mapping

The framework supports six model architectures across four main families. Each model requires architecture-specific configuration files for different training paradigms.

| Model Family | Architecture | Evaluation Config | SFT Config | RL Config | Multi-node RL | Script |
|-------------|-------------|------------------|------------|-----------|---------------|---------|
| **Block Diffusion** | TraDo | `trado_eval.yaml` | `sft_trado.yaml` | `rl_trado.yaml` | `multinode_rl_trado.yaml` | `sft_trado.py` |
| | SDAR | `sdar_eval.yaml` | `sft_sdar.yaml` | `rl_sdar.yaml` | `multinode_rl_sdar.yaml` | `sft_sdar.py` |
| **Adapted Full-Attention** | Dream | `dream_eval.yaml` | `sft_dream.yaml` | `rl_dream.yaml` | `multinode_rl_dream.yaml` | `sft_dream.py` |
| **Pretrained Full-Attention** | LLaDA/MMaDA | `llada_eval.yaml` | `sft_llada.yaml` | `rl_llada.yaml` | `multinode_rl_llada.yaml` | `sft_llada.py`/`sft_mmada.py` |
| **Multimodal** | LLaDA-V | `lladav_eval.yaml` | `sft_lladav.yaml` | `rl_lladav.yaml` | `multinode_rl_lladav.yaml` | `sft_lladav.py` |
| | MMaDA-V | `mmada_v_eval.yaml` | `sft_mmada_v.yaml` | `rl_mmada_v.yaml` | `multinode_rl_mmada_v.yaml` | `sft_mmada_v.py` |
| **Long-CoT** | TraDo-8B-Thinking | `trado_longcot_eval.yaml` | N/A | N/A | `trado_longcot_multinode_eval.yaml` | N/A |

**Value Model Variants:**
- `rl_trado_with_value.yaml`, `rl_sdar_with_value.yaml`: Actor-critic training with separate value model
- `multinode_rl_trado_with_value.yaml`, `multinode_rl_sdar_with_value.yaml`: Multi-node actor-critic

**Process Reward Variants:**
- `rl_trado_process_reward_rlhf_with_value.yaml`: Fine-grained RLHF with step-level rewards
- `multinode_rl_trado_process_reward_rlhf_with_value.yaml`: Multi-node process reward training

**Task-Specific Variants:**
- `rl_sdar_code.yaml`: Coding-specific RL training with execution validation

Sources: [configs/readme.md:10-46](), [configs/readme.md:129-293]()

## Configuration Categories

### Evaluation Configurations

Evaluation configurations specify the model checkpoint, target datasets, inference parameters, and sampling strategies for benchmark testing. These are consumed by `eval.py` (single-node) or `multinode_eval.py` (multi-node).

**Key Parameters:**
- `model.checkpoint_path`: Path to model checkpoint
- `dataset.eval_datasets`: List of benchmarks (e.g., MATH500, GSM8K, LiveCodeBench)
- `dataset.is_code_task`: Boolean flag for math vs code tasks
- `eval.sampling_strategy`: Static or dynamic remasking
- `eval.confidence_threshold`: Threshold for low-confidence remasking (0.9-0.95)

Sources: [configs/readme.md:10-22]()

### SFT Training Configurations

SFT configurations define supervised fine-tuning parameters including training method (semi-AR, trace, random-masking), learning rate schedules, and dataset specifications. These are passed to `accelerate launch` with the appropriate `train/sft_*.py` script.

**Key Parameters:**
- `training.method`: Semi-AR, trace, or random-masking
- `training.learning_rate`: Base learning rate (typical: 1e-5 to 5e-5)
- `training.num_epochs`: Training epochs
- `dataset.sft_dataset`: Path to SFT training data
- `model.block_size`: Block size for block diffusion models

**Required Script Selection by Model:**
- TraDo: `train/sft_trado.py` with `configs/sft_trado.yaml`
- SDAR: `train/sft_sdar.py` with `configs/sft_sdar.yaml`
- Dream: `train/sft_dream.py` with `configs/sft_dream.yaml`
- LLaDA: `train/sft_llada.py` with `configs/sft_llada.yaml`
- MMaDA: `train/sft_mmada.py` with `configs/sft_mmada.yaml`

Sources: [configs/readme.md:24-32](), [configs/readme.md:78-100]()

### RL Training Configurations

RL configurations control the reinforcement learning pipeline including rollout generation, reward calculation, and policy optimization. These are loaded by `rl.py` or `multinode_rl.py` which orchestrate the RL loop.

**Key Parameters:**
- `training.method`: TraceRL, coupled, or random masking
- `rollout.num_task_per_step`: Number of tasks sampled per RL step
- `rollout.num_response_per_task`: Number of responses per task
- `training.gradient_accumulation_steps`: Gradient accumulation steps
- `training.use_value_model`: Boolean for actor-critic training
- `dataset.rl_dataset`: Training dataset path
- `dataset.is_code_task`: Boolean for code vs math tasks

**RL Config Variants:**
- Base: `rl_trado.yaml`, `rl_sdar.yaml`, `rl_dream.yaml`, `rl_llada.yaml`
- With value model: `rl_trado_with_value.yaml`, `rl_sdar_with_value.yaml`
- Process reward: `rl_trado_process_reward_rlhf_with_value.yaml`
- Code tasks: `rl_sdar_code.yaml`
- Multi-node: `multinode_rl_*.yaml`

Sources: [configs/readme.md:34-48](), [configs/readme.md:103-121]()

## Multimodal Configuration Support

The framework provides specialized configurations for multimodal models (LLaDA-V, MMaDA-V) that integrate vision and language capabilities. These require additional environment setup and parameters.

### Multimodal-Specific Parameters

**Vision Model Configuration:**
- `model.vq_model_path`: Path to VQ-VAE model (required for MMaDA, e.g., `showlab/magvitv2`)
- `dataset.image_root`: Root directory for image files referenced in dataset JSON

**Environment Requirements:**
- Main environment: Install via `requirements_v.txt`
- vLLM environment: Separate environment for accelerated inference (requires Qwen3-VL-MoE support)

**Multimodal Dataset Structure:**
- SFT data: `data/sft_test_v.json`
- RL/Eval data: `data/SEEDBench_IMG_32.json`
- Images stored in unified directory (e.g., `data/images/`)

### Multimodal Configuration Files

| Model | Evaluation | SFT | RL | Multi-node RL | Scripts |
|-------|-----------|-----|----|--------------|---------| 
| LLaDA-V | `lladav_eval.yaml` | `sft_lladav.yaml` | `rl_lladav.yaml` | `multinode_rl_lladav.yaml` | `eval_v.py`, `rl_v.py`, `multinode_rl_v.py` |
| MMaDA-V | `mmada_v_eval.yaml` | `sft_mmada_v.yaml` | `rl_mmada_v.yaml` | `multinode_rl_mmada_v.yaml` | `eval_v.py`, `rl_v.py`, `multinode_rl_v.py` |

**Execution Commands:**
- Evaluation: `python eval_v.py config=configs/lladav_eval.yaml`
- RL Training: `python rl_v.py config=configs/rl_lladav.yaml`
- Multi-node RL: `python multinode_rl_v.py config=configs/multinode_rl_lladav.yaml` (on main node)
- SFT: `accelerate launch --config_file accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml train/sft_lladav.py config=configs/sft_lladav.yaml`

**Process Reward for Multimodal:**
For fine-grained RLHF with process rewards:
- `rl_lladav_process_reward_rlhf_with_value.yaml`
- `rl_mmada_v_process_reward_rlhf_with_value.yaml`

Sources: [configs/readme.md:129-293]()

## Configuration Selection Workflow

```mermaid
flowchart TD
    start["Select Configuration"] --> model_arch{"Model<br/>Architecture"}
    
    model_arch -->|"TraDo/SDAR"| trado_family["Block Diffusion<br/>Models"]
    model_arch -->|"Dream/DiffuCoder"| dream_family["Adapted Full-Attention<br/>Models"]
    model_arch -->|"LLaDA/MMaDA"| llada_family["Pretrained Full-Attention<br/>Models"]
    model_arch -->|"LLaDA-V/MMaDA-V"| multimodal_family["Multimodal<br/>Models"]
    
    trado_family --> task_type1{"Task Type"}
    dream_family --> task_type2{"Task Type"}
    llada_family --> task_type3{"Task Type"}
    multimodal_family --> task_type4{"Task Type"}
    
    task_type1 -->|"Evaluation"| eval_trado["trado_eval.yaml<br/>sdar_eval.yaml"]
    task_type1 -->|"SFT"| sft_trado["sft_trado.yaml<br/>sft_sdar.yaml"]
    task_type1 -->|"RL"| rl_choice1{"Training<br/>Variant"}
    
    task_type2 -->|"Evaluation"| eval_dream["dream_eval.yaml"]
    task_type2 -->|"SFT"| sft_dream["sft_dream.yaml"]
    task_type2 -->|"RL"| rl_dream["rl_dream.yaml"]
    
    task_type3 -->|"Evaluation"| eval_llada["llada_eval.yaml"]
    task_type3 -->|"SFT"| sft_llada["sft_llada.yaml<br/>sft_mmada.yaml"]
    task_type3 -->|"RL"| rl_llada["rl_llada.yaml<br/>rl_mmada.yaml"]
    
    task_type4 -->|"Evaluation"| eval_multi["lladav_eval.yaml<br/>mmada_v_eval.yaml"]
    task_type4 -->|"SFT"| sft_multi["sft_lladav.yaml<br/>sft_mmada_v.yaml"]
    task_type4 -->|"RL"| rl_choice2{"Training<br/>Variant"}
    
    rl_choice1 -->|"Base"| rl_base1["rl_trado.yaml<br/>rl_sdar.yaml"]
    rl_choice1 -->|"With Value"| rl_value1["rl_trado_with_value.yaml"]
    rl_choice1 -->|"Process Reward"| rl_process1["rl_trado_process_reward_rlhf_with_value.yaml"]
    rl_choice1 -->|"Code Task"| rl_code["rl_sdar_code.yaml"]
    
    rl_choice2 -->|"Base"| rl_base2["rl_lladav.yaml<br/>rl_mmada_v.yaml"]
    rl_choice2 -->|"With Value"| rl_value2["rl_lladav_with_value.yaml"]
    rl_choice2 -->|"Process Reward"| rl_process2["rl_lladav_process_reward_rlhf_with_value.yaml"]
    
    eval_trado --> deployment1{"Deployment"}
    eval_dream --> deployment2{"Deployment"}
    eval_llada --> deployment3{"Deployment"}
    eval_multi --> deployment4{"Deployment"}
    sft_trado --> sft_exec["accelerate launch"]
    sft_dream --> sft_exec
    sft_llada --> sft_exec
    sft_multi --> sft_exec
    rl_base1 --> deployment5{"Deployment"}
    rl_value1 --> deployment5
    rl_process1 --> deployment5
    rl_code --> deployment5
    rl_dream --> deployment6{"Deployment"}
    rl_llada --> deployment7{"Deployment"}
    rl_base2 --> deployment8{"Deployment"}
    rl_value2 --> deployment8
    rl_process2 --> deployment8
    
    deployment1 -->|"Single-Node"| exec_eval1["python eval.py"]
    deployment1 -->|"Multi-Node"| exec_eval1_multi["python multinode_eval.py"]
    deployment2 -->|"Single-Node"| exec_eval2["python eval.py"]
    deployment2 -->|"Multi-Node"| exec_eval2_multi["python multinode_eval.py"]
    deployment3 -->|"Single-Node"| exec_eval3["python eval.py"]
    deployment3 -->|"Multi-Node"| exec_eval3_multi["python multinode_eval.py"]
    deployment4 -->|"Single-Node"| exec_eval4["python eval_v.py"]
    deployment4 -->|"Multi-Node"| exec_eval4_multi["python multinode_eval_v.py"]
    
    deployment5 -->|"Single-Node"| exec_rl1["python rl.py"]
    deployment5 -->|"Multi-Node"| exec_rl1_multi["python multinode_rl.py"]
    deployment6 -->|"Single-Node"| exec_rl2["python rl.py"]
    deployment6 -->|"Multi-Node"| exec_rl2_multi["python multinode_rl.py"]
    deployment7 -->|"Single-Node"| exec_rl3["python rl.py"]
    deployment7 -->|"Multi-Node"| exec_rl3_multi["python multinode_rl.py"]
    deployment8 -->|"Single-Node"| exec_rl4["python rl_v.py"]
    deployment8 -->|"Multi-Node"| exec_rl4_multi["python multinode_rl_v.py"]
```

Sources: [configs/readme.md:7-121](), [configs/readme.md:186-249]()

## Required Configuration Parameters

All configuration files must specify these essential parameters:

### Core Required Fields
- **Model name**: Identifier for the specific model checkpoint or architecture
- **Dataset name**: Target dataset for training or evaluation
- **Data type**: Either "math" or "code" to specify the task domain
- **Number of nodes/GPUs**: Resource allocation specification
- **DeepSpeed configuration**: Corresponding to the node count for distributed training

### Project Configuration
Each configuration file must maintain consistency in the `experiment.project` field, which should match the configuration filename for proper organization and tracking.

Sources: [configs/readme.md:45-53]()

## Creating Custom Configurations

To create custom configuration files:

1. **Choose a base template**: Select an existing configuration file that matches your target model architecture and task type
2. **Set project name**: Ensure `experiment.project` matches your new configuration filename
3. **Modify required fields**: Update model name, dataset, and resource specifications
4. **Test incrementally**: Start with related example configurations to understand parameter interactions

The configuration system is designed for experimentation flexibility while maintaining consistency across the framework's various training and evaluation pipelines.

Sources: [configs/readme.md:51-55]()

---

# Page: Configuration Overview

# Configuration Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [configs/readme.md](configs/readme.md)

</details>



This page explains the structure and organization of the YAML-based configuration system that controls all aspects of training, evaluation, and inference in the TraceRL framework. It covers the relationship between configuration files, accelerate configs, and orchestration scripts.

For specific training configuration parameters, see [Training Configurations](#4.2). For evaluation-specific settings, see [Evaluation Configurations](#4.3).

## Configuration System Architecture

The framework uses a hierarchical configuration system where YAML files define experiment parameters and accelerate configs handle distributed execution settings.

### Configuration File Structure

```mermaid
graph TB
    subgraph "Main Configuration Directory"
        A["configs/readme.md"] --> B["Configuration Guide"]
        C["configs/*.yaml"] --> D["Experiment Configs"]
    end
    
    subgraph "Accelerate Configuration Directory"
        E["accelerate_configs/"] --> F["DeepSpeed Configs"]
        F --> G["1_node_8_gpus_deepspeed_zero3.yaml"]
        F --> H["2_node_8_gpus_deepspeed_zero3.yaml"] 
        F --> I["16_node_8_gpus_deepspeed_zero3.yaml"]
    end
    
    subgraph "Orchestration Scripts"
        J["rl.py"] --> K["Single-node RL"]
        L["multinode_rl.py"] --> M["Multi-node RL"]
        N["eval.py"] --> O["Single-node Evaluation"]
        P["multinode_eval.py"] --> Q["Multi-node Evaluation"]
    end
    
    D --> J
    D --> L
    D --> N  
    D --> P
    F --> L
    F --> P
    
    subgraph "Configuration Parameters"
        R["experiment.project"]
        S["model configuration"]
        T["dataset specification"]
        U["training parameters"]
        V["evaluation settings"]
    end
    
    D --> R
    D --> S
    D --> T
    D --> U
    D --> V
```

Sources: [configs/readme.md:1-55](), [accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml:1-23](), [accelerate_configs/2_node_8_gpus_deepspeed_zero3.yaml:1-23](), [accelerate_configs/16_node_8_gpus_deepspeed_zero3.yaml:1-23]()

## Configuration File Types and Organization

The configuration system is organized by model architecture and task type, with clear naming conventions that map to specific use cases.

### Configuration File Mapping

```mermaid
graph LR
    subgraph "Model Architectures"
        A["TraDo/SDAR Models"]
        B["Dream/DiffuCoder Models"] 
        C["LLaDA/MMaDA Models"]
        D["TraDo-8B-Thinking"]
    end
    
    subgraph "Evaluation Configs"
        E["sdar_eval.yaml"]
        F["sdar_multinode_eval.yaml"]
        G["dream_eval.yaml"]
        H["dream_multinode_eval.yaml"]
        I["llada_eval.yaml"]
        J["llada_multinode_eval.yaml"]
        K["trado_longcot_eval.yaml"]
        L["trado_longcot_multinode_eval.yaml"]
    end
    
    subgraph "Training Configs"
        M["sft_sdar.yaml"]
        N["sft_dream.yaml"]
        O["sft_llada.yaml"]
        P["rl_sdar.yaml"]
        Q["multinode_rl_sdar.yaml"]
        R["rl_sdar_with_value.yaml"]
        S["multinode_rl_sdar_with_value.yaml"]
        T["multinode_rl_dream.yaml"]
        U["multinode_rl_llada.yaml"]
        V["rl_sdar_code.yaml"]
    end
    
    A --> E
    A --> F
    A --> M
    A --> P
    A --> Q
    A --> R
    A --> S
    A --> V
    
    B --> G
    B --> H
    B --> N
    B --> T
    
    C --> I
    C --> J
    C --> O
    C --> U
    
    D --> K
    D --> L
```

Sources: [configs/readme.md:10-42]()

## Core Configuration Components

Each configuration file contains several key parameter categories that define the experiment setup and execution parameters.

| Parameter Category | Purpose | Required | Examples |
|-------------------|---------|----------|----------|
| `experiment.project` | Unique identifier for the experiment | Yes | Must match config filename |
| Model Configuration | Specifies model architecture and checkpoint | Yes | `model_name`, `model_path` |
| Dataset Specification | Defines training/evaluation data | Yes | `dataset_name`, `data_type` (math/code) |
| Hardware Configuration | GPU and node specifications | Yes | `num_gpus`, `num_nodes` |
| Training Parameters | Learning rates, batch sizes, epochs | Conditional | Only for training configs |
| Generation Settings | Sampling strategies, inference parameters | Conditional | Only for evaluation configs |
| DeepSpeed Integration | References to accelerate configs | Multi-node only | Links to `accelerate_configs/` |

Sources: [configs/readme.md:45-54]()

## Integration with Orchestration Scripts

The configuration system integrates with specific orchestration scripts based on the execution mode and task type.

### Script-Configuration Mapping

```mermaid
graph TB
    subgraph "Single-Node Execution"
        A["rl.py"] --> B["rl_sdar.yaml"]
        A --> C["rl_sdar_with_value.yaml"]
        A --> D["rl_sdar_code.yaml"]
        
        E["eval.py"] --> F["sdar_eval.yaml"]
        E --> G["dream_eval.yaml"] 
        E --> H["llada_eval.yaml"]
        E --> I["trado_longcot_eval.yaml"]
    end
    
    subgraph "Multi-Node Execution"
        J["multinode_rl.py"] --> K["multinode_rl_sdar.yaml"]
        J --> L["multinode_rl_sdar_with_value.yaml"]
        J --> M["multinode_rl_dream.yaml"]
        J --> N["multinode_rl_llada.yaml"]
        
        O["multinode_eval.py"] --> P["sdar_multinode_eval.yaml"]
        O --> Q["dream_multinode_eval.yaml"]
        O --> R["llada_multinode_eval.yaml"] 
        O --> S["trado_longcot_multinode_eval.yaml"]
    end
    
    subgraph "Accelerate Integration"
        T["1_node_8_gpus_deepspeed_zero3.yaml"]
        U["2_node_8_gpus_deepspeed_zero3.yaml"]
        V["16_node_8_gpus_deepspeed_zero3.yaml"]
    end
    
    K --> U
    L --> U
    M --> U
    N --> U
    P --> U
    Q --> U
    R --> U
    S --> U
    
    K --> V
    L --> V
    M --> V
    N --> V
    P --> V
    Q --> V
    R --> V
    S --> V
```

Sources: [configs/readme.md:20-42]()

## DeepSpeed Configuration Parameters

The accelerate configuration files provide standardized DeepSpeed Zero-3 settings for distributed training across different node configurations.

### Common DeepSpeed Parameters

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `distributed_type` | `DEEPSPEED` | Enables DeepSpeed acceleration |
| `zero_stage` | `3` | Uses Zero-3 optimizer state partitioning |
| `mixed_precision` | `bf16` | Enables BFloat16 mixed precision training |
| `gradient_clipping` | `1.0` | Prevents gradient explosion |
| `offload_optimizer_device` | `cpu` | Offloads optimizer states to CPU |
| `offload_param_device` | `cpu` | Offloads parameters to CPU |
| `zero3_init_flag` | `true` | Enables Zero-3 initialization |
| `zero3_save_16bit_model` | `true` | Saves models in 16-bit format |

The `num_machines` and `num_processes` parameters scale proportionally:
- 1 node: 8 processes
- 2 nodes: 16 processes  
- 16 nodes: 128 processes

Sources: [accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml:1-23](), [accelerate_configs/2_node_8_gpus_deepspeed_zero3.yaml:1-23](), [accelerate_configs/16_node_8_gpus_deepspeed_zero3.yaml:1-23]()

## Configuration Workflow

Users select configurations based on their specific model architecture and task requirements, following the recommendations in the configuration guide. The `experiment.project` field must match the configuration filename to ensure proper experiment tracking and logging.

For detailed parameter specifications for training workloads, see [Training Configurations](#4.2). For evaluation-specific parameter details, see [Evaluation Configurations](#4.3).

---

# Page: Training Configurations

# Training Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/multinode_rl_dream.yaml](configs/multinode_rl_dream.yaml)
- [configs/multinode_rl_llada.yaml](configs/multinode_rl_llada.yaml)
- [configs/multinode_rl_sdar.yaml](configs/multinode_rl_sdar.yaml)
- [configs/multinode_rl_trado.yaml](configs/multinode_rl_trado.yaml)
- [configs/multinode_rl_trado_with_value.yaml](configs/multinode_rl_trado_with_value.yaml)
- [configs/readme.md](configs/readme.md)
- [configs/rl_dream.yaml](configs/rl_dream.yaml)
- [configs/rl_llada.yaml](configs/rl_llada.yaml)
- [configs/rl_sdar.yaml](configs/rl_sdar.yaml)
- [configs/rl_trado.yaml](configs/rl_trado.yaml)
- [configs/rl_trado_with_value.yaml](configs/rl_trado_with_value.yaml)
- [configs/sft_trado.yaml](configs/sft_trado.yaml)
- [configs/trado_eval.yaml](configs/trado_eval.yaml)
- [configs/trado_multinode_eval.yaml](configs/trado_multinode_eval.yaml)

</details>



This page details the YAML configuration files used to configure supervised fine-tuning (SFT) and reinforcement learning (RL) training across different model architectures. These configurations control all aspects of the training process including model parameters, dataset selection, optimization settings, and execution environment.

For evaluation-specific configurations, see [Evaluation Configurations](#4.3). For general configuration system overview, see [Configuration Overview](#4.1).

## Configuration Structure Overview

Training configurations are organized into distinct YAML files based on training method, model architecture, and execution environment. All training configurations share a common structural pattern with method-specific sections.

```mermaid
graph TB
    subgraph "Training Configuration Categories"
        A["SFT Configurations"] --> A1["sft_sdar.yaml"]
        A --> A2["sft_dream.yaml"] 
        A --> A3["sft_llada.yaml"]
        
        B["RL Configurations"] --> B1["rl_sdar.yaml"]
        B --> B2["rl_sdar_with_value.yaml"]
        B --> B3["rl_sdar_code.yaml"]
        
        C["Multi-node Configurations"] --> C1["multinode_rl_sdar.yaml"]
        C --> C2["multinode_rl_sdar_with_value.yaml"]
    end
    
    subgraph "Common Configuration Sections"
        D["wandb"] --> E["experiment"]
        E --> F["model"]
        F --> G["dataset"]
        G --> H["training"]
        H --> I["optimizer"]
        I --> J["lr_scheduler"]
    end
    
    subgraph "RL-Specific Sections"
        K["rollout"] --> L["execute"]
        L --> M["evaluation"]
    end
    
    subgraph "Multi-node Specific"
        N["system"]
    end
    
    A1 --> D
    A2 --> D
    A3 --> D
    B1 --> D
    B1 --> K
    B2 --> D
    B2 --> K
    B3 --> D
    B3 --> K
    C1 --> D
    C1 --> K
    C1 --> N
    C2 --> D
    C2 --> K
    C2 --> N
```

Sources: [configs/sft_sdar.yaml:1-59](), [configs/rl_sdar.yaml:1-109](), [configs/multinode_rl_sdar.yaml:1-117]()

## Core Configuration Sections

### Experiment Configuration

The `experiment` section controls training execution parameters and checkpointing behavior.

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `project` | Project name matching configuration filename | `"rl_sdar"`, `"sft_dream"` |
| `function` | Training function type | `"train"` |
| `start_from_scratch` | Whether to start fresh or resume | `True`, `False` |
| `total_step` | Total training steps | `80` |
| `save_every` | Checkpoint frequency | `10` |
| `eval_every` | Evaluation frequency | `10` |
| `current_epoch` | Starting epoch for resumption | `1` |

```mermaid
graph LR
    A["experiment.start_from_scratch"] --> B{true}
    B -->|Yes| C["Initialize from pretrained_model"]
    B -->|No| D["Resume from optimized_name checkpoint"]
    
    E["experiment.total_step"] --> F["Training Loop"]
    G["experiment.save_every"] --> H["Checkpoint Creation"]
    I["experiment.eval_every"] --> J["Model Evaluation"]
    
    F --> K["experiment.current_epoch"]
    K --> L["Step Counter"]
```

Sources: [configs/rl_sdar.yaml:7-18](), [configs/sft_sdar.yaml:5-8]()

### Model Configuration

The `model` section specifies model paths and output naming conventions.

| Parameter | Description | RL Configs | SFT Configs |
|-----------|-------------|------------|-------------|
| `pretrained_model` | Absolute path to base model | Required | Required |
| `value_base_model` | Path to value model | Value models only | N/A |
| `optimized_name` | Output model name | Required | Required |
| `optimized_value_name` | Output value model name | Value models only | N/A |
| `model_base` | Model architecture type | `"sdar"` | N/A |

Sources: [configs/rl_sdar_with_value.yaml:20-25](), [configs/sft_dream.yaml:10-12]()

## SFT Training Configurations

Supervised fine-tuning configurations support three model architectures with different training methods.

### Training Methods

```mermaid
graph TB
    subgraph "SFT Training Methods"
        A["training.method"] --> B["semi-ar"]
        A --> C["random_masking"]
        A --> D["ar"]
    end
    
    subgraph "Model Architecture Support"
        E["sft_sdar.yaml"] --> B
        E --> F["trace"]
        
        G["sft_dream.yaml"] --> B
        G --> C
        G --> D
        
        H["sft_llada.yaml"] --> C
        H --> B
    end
    
    subgraph "Method-Specific Parameters"
        B --> I["block_size: 4-16"]
        B --> J["lower_p, upper_p"]
        
        C --> K["mask_times_per_sample"]
        C --> J
        
        F --> L["TraceRL-specific params"]
    end
```

Sources: [configs/sft_sdar.yaml:30](), [configs/sft_dream.yaml:27](), [configs/sft_llada.yaml:28]()

### SFT Training Parameters

| Parameter | SDAR | Dream | LLaDA | Description |
|-----------|------|-------|-------|-------------|
| `method` | `"semi-ar"`, `"trace"` | `"semi-ar"`, `"random_masking"`, `"ar"` | `"random_masking"`, `"semi-ar"` | Training strategy |
| `block_size` | `4` | `16` | `16` | Block size for semi-ar training |
| `mask_times_per_sample` | N/A | `35` | `1` | Masking iterations per sample |
| `max_gen_length` | `2000` | `1024` | `1024` | Maximum generation length |
| `gradient_accumulation_steps` | `16` | `2` | `2` | Gradient accumulation |
| `batch_size_lm` | `1` | `2` | `2` | Per-device batch size |

Sources: [configs/sft_sdar.yaml:21-37](), [configs/sft_dream.yaml:18-34](), [configs/sft_llada.yaml:19-35]()

## RL Training Configurations

Reinforcement learning configurations include additional sections for rollout generation, reward computation, and value model training.

### RL Training Methods

```mermaid
graph TB
    subgraph "RL Training Methods"
        A["training.method"] --> B["TraceRL"]
        A --> C["random_masking"]
        A --> D["coupled"]
    end
    
    subgraph "Value Model Configuration"
        E["With Value Model"] --> F["rl_sdar_with_value.yaml"]
        G["Without Value Model"] --> H["rl_sdar.yaml"]
        
        F --> I["value_base_model"]
        F --> J["optimized_value_name"]
        F --> K["train_value_every"]
        F --> L["policy_learning_rate"]
        F --> M["value_learning_rate"]
    end
    
    subgraph "RL-Specific Parameters"
        B --> N["eps: 0.20"]
        B --> O["beta: 0.01"]
        
        E --> P["gam: 1.0"]
        E --> Q["lam: 1.0"]
        
        R["use_kl_estimator_k3: True"] --> B
        R --> C
        R --> D
    end
```

Sources: [configs/rl_sdar.yaml:60](), [configs/rl_sdar_with_value.yaml:62-79]()

### Rollout Configuration

The `rollout` section controls how training data is generated during RL training.

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `tensor_parallel_size` | Tensor parallelism degree | `1`, `8` |
| `max_active` | Maximum concurrent generations | `256` |
| `num_task_per_step` | Tasks per training step | `64`, `128` |
| `num_response_per_task` | Responses per task | `16`, `32` |
| `block_size` | Generation block size | `4` |
| `denoising_steps_per_block` | Denoising iterations | `4` |
| `remasking_strategy` | Token remasking approach | `"low_confidence_dynamic"`, `"low_confidence_static"` |
| `dynamic_threshold` | Confidence threshold | `0.9` |

Sources: [configs/rl_sdar.yaml:33-46](), [configs/multinode_rl_sdar.yaml:41-55]()

### RL Optimizer Configuration

```mermaid
graph LR
    subgraph "Standard RL Optimizer"
        A["optimizer.params.learning_rate"] --> B["1e-6"]
    end
    
    subgraph "Value Model RL Optimizer"
        C["optimizer.params.policy_learning_rate"] --> D["1e-6"]
        E["optimizer.params.value_learning_rate"] --> F["5e-6"]
    end
    
    subgraph "Common Parameters"
        G["beta1: 0.9"] --> H["AdamW Settings"]
        I["beta2: 0.999"] --> H
        J["weight_decay: 0.0"] --> H
        K["epsilon: 1e-8"] --> H
    end
```

Sources: [configs/rl_sdar.yaml:73-81](), [configs/rl_sdar_with_value.yaml:75-84]()

## Multi-node Training Configurations

Multi-node configurations extend single-node configs with system environment settings and adjusted resource parameters.

### System Environment Configuration

The `system` section configures the distributed training environment.

| Parameter | Description | Example |
|-----------|-------------|---------|
| `HTTP_PROXY` | Network proxy settings | `"http://xxx.xx.xxx.xxx:xxxx"` |
| `HF_HOME` | HuggingFace cache directory | `"/abs/path/of/HF_HOME"` |
| `env_name` | Conda environment name | `"env_name"` |
| `envs_dir` | Conda environments directory | `"/abs/path/of/envs"` |
| `base_dir` | Working directory | `"/abs/path/of/DLLM-RL"` |

Sources: [configs/multinode_rl_sdar.yaml:7-12]()

### Multi-node Resource Scaling

```mermaid
graph TB
    subgraph "Resource Configuration Differences"
        A["Single Node"] --> A1["gradient_accumulation_steps: 32"]
        A --> A2["num_task_per_step: 64"]
        A --> A3["num_response_per_task: 16"]
        
        B["Multi Node"] --> B1["gradient_accumulation_steps: 4-8"]
        B --> B2["num_task_per_step: 128"]
        B --> B3["num_response_per_task: 32"]
    end
    
    subgraph "DeepSpeed Configuration"
        C["experiment.deepspeed_file"] --> D["1_node_8_gpus_deepspeed_zero3"]
        C --> E["4_node_8_gpus_deepspeed_zero3"]
        
        F["experiment.num_node"] --> G["1"]
        F --> H["4"]
    end
```

Sources: [configs/rl_sdar.yaml:52-37](), [configs/multinode_rl_sdar.yaml:61-45]()

## Dataset and Task Configuration

### Dataset Selection

Training configurations specify datasets through the `dataset` section.

| Parameter | SFT Values | RL Values | Description |
|-----------|------------|-----------|-------------|
| `train_dataset` | N/A | `"MATH_train"`, `"PrimeIntellect"` | Training dataset name |
| `optimization_data` | `"sft_openr1math_*"` | `"rl_data"` | Processed data identifier |
| `data_type` | N/A | `"math"`, `"code"` | Task domain |

### Task-Specific Configuration Examples

**Math Tasks (SDAR)**:
```yaml
dataset:
    train_dataset: "MATH_train"
    data_type: "math"
evaluation:
    eval_dataset: "MATH500"
```

**Code Tasks (SDAR)**:
```yaml
dataset:
    train_dataset: "PrimeIntellect"
    data_type: "code"
evaluation:
    eval_dataset: "LiveCodeBench"
```

Sources: [configs/rl_sdar.yaml:27-30](), [configs/rl_sdar_code.yaml:26-29]()

---

# Page: Evaluation Configurations

# Evaluation Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/multinode_rl_sdar.yaml](configs/multinode_rl_sdar.yaml)
- [configs/multinode_rl_trado.yaml](configs/multinode_rl_trado.yaml)
- [configs/multinode_rl_trado_with_value.yaml](configs/multinode_rl_trado_with_value.yaml)
- [configs/readme.md](configs/readme.md)
- [configs/rl_sdar.yaml](configs/rl_sdar.yaml)
- [configs/rl_trado.yaml](configs/rl_trado.yaml)
- [configs/rl_trado_with_value.yaml](configs/rl_trado_with_value.yaml)
- [configs/sft_trado.yaml](configs/sft_trado.yaml)
- [configs/trado_eval.yaml](configs/trado_eval.yaml)
- [configs/trado_multinode_eval.yaml](configs/trado_multinode_eval.yaml)

</details>



This page describes the YAML-based configuration system used to control model evaluation across different architectures and datasets in the TraceRL framework. Evaluation configurations define parameters for inference, generation strategies, dataset selection, and system resources needed for model assessment.

For training configurations, see [Training Configurations](#4.2). For general configuration structure and common parameters, see [Configuration Overview](#4.1).

## Configuration Structure

Evaluation configurations are organized into YAML files that specify model-specific parameters, dataset selection, and generation strategies. The framework provides separate configuration templates for each supported model architecture.

```mermaid
graph TD
    A["configs/"] --> B["sdar_eval.yaml"]
    A --> C["dream_eval.yaml"] 
    A --> D["llada_eval.yaml"]
    A --> E["*_multinode_eval.yaml"]
    
    B --> F["TraDo/SDAR Models"]
    C --> G["Dream/DiffuCoder Models"]
    D --> H["LLaDA/MMaDA Models"]
    E --> I["Distributed Evaluation"]
    
    F --> J["Block Diffusion Generation"]
    G --> K["Iterative Refinement"]
    H --> L["Dynamic Sampling"]
    
    J --> M["Performance Metrics"]
    K --> M
    L --> M
```

**Sources:** [configs/sdar_eval.yaml:1-37](), [configs/dream_eval.yaml:1-40](), [configs/llada_eval.yaml:1-34]()

## Core Configuration Sections

### Experiment Configuration

The `experiment` section defines project metadata and node allocation for evaluation runs.

| Parameter | Description | Example |
|-----------|-------------|---------|
| `project` | Project identifier, must match config filename | `"sdar_eval"` |
| `num_node` | Number of compute nodes to use | `1` or `8` |
| `node_index` | Current node index (always 0) | `0` |

### Model Configuration

The `model` section specifies the model path and architecture type.

| Parameter | Description | Values |
|-----------|-------------|---------|
| `model` | Absolute path to model directory | `"/abs/path/of/model"` |
| `model_base` | Model architecture identifier | `"sdar"`, `"dream"`, `"llada"` |

The `model_base` parameter determines which generation engine and parameters are used:
- `"sdar"` for TraDo and SDAR models with block attention
- `"dream"` for Dream and DiffuCoder models with adapted full-attention  
- `"llada"` for LLaDA and MMaDA models with pretrained full-attention

**Sources:** [configs/sdar_eval.yaml:9-10](), [configs/dream_eval.yaml:9-10](), [configs/llada_eval.yaml:7-8]()

### Dataset Configuration

The `dataset` section controls which benchmark datasets are used for evaluation.

```yaml
dataset:
    eval_dataset: "MATH500"  # Available datasets
    data_type: "math"        # "math" or "code"
```

#### Supported Datasets

| Dataset | Type | Description |
|---------|------|-------------|
| `MATH500` | math | Mathematical reasoning problems |
| `GSM8K` | math | Grade school math word problems |
| `AIME2024` | math | Advanced mathematics competition |
| `GPQA` | math | Graduate-level physics Q&A |
| `HumanEval` | code | Python programming tasks |
| `MBPP` | code | Mostly Basic Python Problems |
| `LiveCodeBench` | code | Live coding benchmark |
| `LiveBench` | mixed | Multi-domain benchmark |

**Sources:** [configs/llada_eval.yaml:11-13](), [configs/dream_eval.yaml:13-15](), [configs/sdar_eval.yaml:14-16]()

## Model-Specific Parameters

### SDAR/TraDo Model Configuration

SDAR and TraDo models use block-based diffusion generation with specialized parameters for tensor parallelism and block processing.

```yaml
rollout:
    tensor_parallel_size: 1      # GPU parallelism factor  
    max_active: 256              # Maximum active sequences
    temperature: 1.0             # Sampling temperature
    max_token: 2000             # Maximum generation length
    block_size: 4               # Tokens per generation block
    denoising_steps_per_block: 4 # Refinement steps per block
    remasking_strategy: "low_confidence_dynamic"
    dynamic_threshold: 0.9       # Confidence threshold
    start_with_think: False      # Enable reasoning mode
```

Key SDAR-specific parameters:
- `tensor_parallel_size`: Controls GPU memory distribution (1, 8)
- `max_active`: Batch size for concurrent sequence processing
- `block_size`: Number of tokens generated per diffusion block
- `denoising_steps_per_block`: Iterative refinement steps
- `start_with_think`: Enables chain-of-thought reasoning for specialized models

**Sources:** [configs/sdar_eval.yaml:21-34](), [configs/trado_longcot_eval.yaml:19-33]()

### Dream/DiffuCoder Model Configuration

Dream and DiffuCoder models use iterative refinement with confidence-based remasking and extended context handling.

```yaml
rollout:
    temperature: 0.1             # Lower temperature for stability
    alg_temp: 0                  # Algorithm-specific temperature
    pad_target_penalty: 1.0      # Penalty for pad token logits
    steps: 1024                  # Total unmasking steps
    max_gen_length: 1024         # Maximum sequence length
    batch_size: 2                # Generation batch size
    block_size: 32               # Larger blocks than SDAR
    further_horizon: 128         # KV-cache extension length
    remasking_strategy: "low_confidence_static"
    use_cache: True              # Enable KV-cache optimization
```

Dream-specific features:
- `alg_temp`: Algorithm-specific temperature control
- `pad_target_penalty`: Prevents early stopping from pad token interference
- `further_horizon`: Extends KV-cache for better performance/speed balance
- Larger `block_size` (32) compared to SDAR models (4)

**Sources:** [configs/dream_eval.yaml:20-36](), [configs/dream_multinode_eval.yaml:27-43]()

### LLaDA/MMaDA Model Configuration

LLaDA and MMaDA models use dynamic sampling strategies optimized for pretrained full-attention architectures.

```yaml
rollout:
    temperature: 0.1
    steps: 1024                  # Total unmasking steps
    max_gen_length: 1024         # Maximum generation length
    batch_size: 2                # Generation batch size
    remasking_strategy: "low_confidence_dynamic" 
    target: "confidence"         # Unmasking target metric
    dynamic_threshold: 0.95      # Higher confidence threshold
    block_size: 32               # Block processing size
    further_horizon: 128         # KV-cache extension
    output_unmasking_history: True  # Debug output
    use_cache: True              # KV-cache optimization
```

LLaDA-specific parameters:
- `target`: Metric for deciding token unmasking (`confidence`, `margin_confidence`, `neg_entropy`)
- Higher `dynamic_threshold` (0.95) for more conservative unmasking
- `output_unmasking_history`: Enables detailed generation trace output

**Sources:** [configs/llada_eval.yaml:18-31](), [configs/llada_multinode_eval.yaml:27-39]()

## Generation Strategies

### Remasking Strategies

The framework supports two primary remasking strategies for iterative refinement:

```mermaid
graph TD
    A["Remasking Strategy"] --> B["low_confidence_static"]
    A --> C["low_confidence_dynamic"]
    
    B --> D["Fixed threshold"]
    B --> E["Consistent masking pattern"]
    
    C --> F["Adaptive threshold"]
    C --> G["Dynamic masking adjustment"]
    
    D --> H["Stable generation"]
    F --> I["Responsive refinement"]
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
```

**Static Strategy** (`low_confidence_static`):
- Uses fixed confidence thresholds
- Consistent token selection across steps
- Preferred for Dream/DiffuCoder models

**Dynamic Strategy** (`low_confidence_dynamic`):
- Adapts threshold based on generation progress
- Uses `dynamic_threshold` parameter for adjustment
- Preferred for SDAR and LLaDA models

**Sources:** [configs/sdar_eval.yaml:31](), [configs/dream_eval.yaml:30](), [configs/llada_eval.yaml:24]()

### Sampling Parameters

Different model architectures use optimized sampling configurations:

| Model Type | Temperature | Top-p | Top-k | Strategy |
|------------|-------------|-------|-------|----------|
| SDAR/TraDo | 1.0 | 1.0 | 0 | High temperature, no truncation |
| Dream/DiffuCoder | 0.1 | 0.95 | 40 | Low temperature, nucleus sampling |
| LLaDA/MMaDA | 0.1 | - | - | Low temperature, confidence-based |

**Sources:** [configs/sdar_eval.yaml:25-30](), [configs/dream_eval.yaml:22-29](), [configs/llada_eval.yaml:20-26]()

## Multi-Node Configuration

Multi-node evaluation configurations extend single-node setups with distributed system parameters and environment management.

### System Configuration

Multi-node configurations include a `system` section for environment setup:

```yaml
system:
    HTTP_PROXY: "http://xxx.xx.xxx.xxx:xxxx"  # Network proxy
    HF_HOME: "/abs/path/of/HF_HOME"           # Hugging Face cache
    env_name: "env_name"                      # Conda environment  
    envs_dir: "/abs/path/of/envs"            # Environment directory
    base_dir: "/abs/path/of/DLLM-RL"         # Working directory
```

### Node Scaling

Multi-node configurations specify cluster size through `num_node`:

| Configuration | Nodes | Use Case |
|---------------|-------|----------|
| Single-node | 1 | Development, small models |
| Multi-node | 4-8 | Production evaluation, large models |

Performance adjustments for multi-node:
- Reduced `max_active` for memory optimization
- Adjusted `batch_size` for distributed processing
- Modified `max_token` limits for long-context models

**Sources:** [configs/sdar_multinode_eval.yaml:6-12](), [configs/dream_multinode_eval.yaml:7-13](), [configs/llada_multinode_eval.yaml:8-14]()

## Execution Parameters

### Code Evaluation

For coding tasks, the `execute` section controls code execution and verification:

```yaml
execute:
    num_chunk: 128  # Batch size for code execution
```

The `num_chunk` parameter controls how many code solutions are executed in parallel during evaluation, balancing throughput with resource usage.

### Performance Optimization

Key parameters for evaluation performance tuning:

| Parameter | SDAR | Dream | LLaDA | Purpose |
|-----------|------|-------|-------|---------|
| `batch_size` | - | 2 | 2 | Generation batch size |
| `max_active` | 256 | - | - | Concurrent sequences |
| `tensor_parallel_size` | 1-8 | - | - | GPU parallelism |
| `use_cache` | - | True | True | KV-cache optimization |
| `further_horizon` | - | 128 | 128 | Extended context length |

**Sources:** [configs/sdar_eval.yaml:22-23](), [configs/dream_eval.yaml:27-34](), [configs/llada_eval.yaml:23-28]()

## Configuration Selection Guide

Choose evaluation configurations based on model architecture and deployment requirements:

```mermaid
flowchart TD
    A["Model Architecture"] --> B["TraDo/SDAR"]
    A --> C["Dream/DiffuCoder"] 
    A --> D["LLaDA/MMaDA"]
    
    B --> E["Block Diffusion\nGeneration"]
    C --> F["Iterative\nRefinement"]
    D --> G["Dynamic\nSampling"]
    
    E --> H["sdar_eval.yaml"]
    F --> I["dream_eval.yaml"]
    G --> J["llada_eval.yaml"]
    
    K["Deployment"] --> L["Single Node"]
    K --> M["Multi Node"]
    
    L --> H
    L --> I  
    L --> J
    
    M --> N["*_multinode_eval.yaml"]
    
    style H fill:#f0f8ff
    style I fill:#f0f8ff
    style J fill:#f0f8ff
    style N fill:#fff0f5
```

**Model Architecture Selection:**
- Use `sdar_eval.yaml` for TraDo and SDAR models with block attention
- Use `dream_eval.yaml` for Dream and DiffuCoder adapted models
- Use `llada_eval.yaml` for LLaDA and MMaDA pretrained models

**Deployment Selection:**
- Single-node configurations for development and small-scale evaluation
- Multi-node configurations for production evaluation and large model assessment

**Sources:** [configs/sdar_eval.yaml:1-37](), [configs/dream_eval.yaml:1-40](), [configs/llada_eval.yaml:1-34](), [configs/sdar_multinode_eval.yaml:1-45]()

---

# Page: DeepSpeed & Distributed Configurations

# DeepSpeed & Distributed Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accelerate_configs/16_node_8_gpus_deepspeed_zero2.yaml](accelerate_configs/16_node_8_gpus_deepspeed_zero2.yaml)
- [accelerate_configs/1_node_8_gpus_deepspeed_zero2.yaml](accelerate_configs/1_node_8_gpus_deepspeed_zero2.yaml)
- [accelerate_configs/2_node_8_gpus_deepspeed_zero2.yaml](accelerate_configs/2_node_8_gpus_deepspeed_zero2.yaml)
- [accelerate_configs/4_node_8_gpus_deepspeed_zero2.yaml](accelerate_configs/4_node_8_gpus_deepspeed_zero2.yaml)
- [accelerate_configs/8_node_8_gpus_deepspeed_zero2.yaml](accelerate_configs/8_node_8_gpus_deepspeed_zero2.yaml)
- [configs/readme.md](configs/readme.md)

</details>



## Purpose and Scope

This document details the DeepSpeed configuration system used throughout the dLLM-RL framework for distributed training across 1-16 nodes. These configurations control memory optimization strategies (ZeRO-2 and ZeRO-3), CPU offloading, mixed precision training, and gradient accumulation scaling. The configurations are YAML files located in the `accelerate_configs/` directory and are consumed by the Hugging Face Accelerate library during training.

For information about how these configurations are used in multi-node orchestration, see [Multi-node Training](#5.3). For details on training parameter scaling strategies, see [Training Configurations](#4.2). For performance optimization techniques beyond DeepSpeed, see [Performance Optimization](#8.1).

**Sources:** [configs/readme.md:1-319]()

## Configuration Architecture

The framework provides pre-configured DeepSpeed YAML files for different cluster scales and memory optimization strategies. All configurations assume 8 GPUs per node and scale the number of processes accordingly.

```mermaid
graph TB
    subgraph "Configuration Directory"
        ACCEL_DIR["accelerate_configs/"]
    end
    
    subgraph "ZeRO-2 Configurations"
        Z2_1["1_node_8_gpus_deepspeed_zero2.yaml"]
        Z2_2["2_node_8_gpus_deepspeed_zero2.yaml"]
        Z2_4["4_node_8_gpus_deepspeed_zero2.yaml"]
        Z2_8["8_node_8_gpus_deepspeed_zero2.yaml"]
        Z2_16["16_node_8_gpus_deepspeed_zero2.yaml"]
    end
    
    subgraph "ZeRO-3 Configurations"
        Z3_1["1_node_8_gpus_deepspeed_zero3.yaml"]
        Z3_2["2_node_8_gpus_deepspeed_zero3.yaml"]
        Z3_4["4_node_8_gpus_deepspeed_zero3.yaml"]
        Z3_8["8_node_8_gpus_deepspeed_zero3.yaml"]
        Z3_16["16_node_8_gpus_deepspeed_zero3.yaml"]
    end
    
    subgraph "Training Scripts"
        SFT["sft_*.py"]
        POLICY["train_*_policy.py"]
        VALUE["train_*_value.py"]
    end
    
    subgraph "Accelerate Launch"
        ACCEL_CMD["accelerate launch --config_file"]
    end
    
    ACCEL_DIR --> Z2_1
    ACCEL_DIR --> Z2_2
    ACCEL_DIR --> Z2_4
    ACCEL_DIR --> Z2_8
    ACCEL_DIR --> Z2_16
    ACCEL_DIR --> Z3_1
    ACCEL_DIR --> Z3_2
    ACCEL_DIR --> Z3_4
    ACCEL_DIR --> Z3_8
    ACCEL_DIR --> Z3_16
    
    Z2_1 --> ACCEL_CMD
    Z2_2 --> ACCEL_CMD
    Z2_4 --> ACCEL_CMD
    Z2_8 --> ACCEL_CMD
    Z2_16 --> ACCEL_CMD
    Z3_1 --> ACCEL_CMD
    Z3_2 --> ACCEL_CMD
    Z3_4 --> ACCEL_CMD
    Z3_8 --> ACCEL_CMD
    Z3_16 --> ACCEL_CMD
    
    ACCEL_CMD --> SFT
    ACCEL_CMD --> POLICY
    ACCEL_CMD --> VALUE
```

**Configuration File Naming Convention:**
- Format: `{num_nodes}_node_8_gpus_deepspeed_zero{2|3}.yaml`
- Node counts: 1, 2, 4, 8, 16
- ZeRO stages: 2 (optimizer state partitioning) or 3 (optimizer + gradient + parameter partitioning)

**Sources:** [configs/readme.md:89-100](), [accelerate_configs/1_node_8_gpus_deepspeed_zero2.yaml:1-19](), [accelerate_configs/2_node_8_gpus_deepspeed_zero2.yaml:1-19]()

## Configuration Parameters

### Standard Configuration Structure

All DeepSpeed configuration files share the same parameter structure with variations in `num_machines` and `num_processes`.

```mermaid
graph LR
    subgraph "YAML Configuration Parameters"
        COMPUTE["compute_environment: LOCAL_MACHINE"]
        DIST_TYPE["distributed_type: DEEPSPEED"]
        
        subgraph "DeepSpeed Settings"
            LAUNCHER["deepspeed_multinode_launcher: standard"]
            GRAD_CLIP["gradient_clipping: 1.0"]
            OFFLOAD_OPT["offload_optimizer_device: cpu"]
            OFFLOAD_PARAM["offload_param_device: cpu"]
            ZERO_STAGE["zero_stage: 2 or 3"]
        end
        
        subgraph "Precision & Hardware"
            MIXED_PREC["mixed_precision: bf16"]
            DOWNCAST["downcast_bf16: no"]
            NUM_MACHINES["num_machines: 1-16"]
            NUM_PROC["num_processes: 8-128"]
        end
        
        subgraph "Rendezvous Settings"
            RDZV["rdzv_backend: static"]
            SAME_NET["same_network: true"]
        end
    end
    
    ZERO_STAGE -->|"controls"| OFFLOAD_OPT
    ZERO_STAGE -->|"controls"| OFFLOAD_PARAM
    NUM_MACHINES -->|"determines"| NUM_PROC
```

**Sources:** [accelerate_configs/1_node_8_gpus_deepspeed_zero2.yaml:1-19](), [accelerate_configs/4_node_8_gpus_deepspeed_zero2.yaml:1-19]()

### Configuration Parameter Reference

| Parameter | Value | Description |
|-----------|-------|-------------|
| `compute_environment` | `LOCAL_MACHINE` | Execution environment type |
| `distributed_type` | `DEEPSPEED` | Use DeepSpeed for distributed training |
| `deepspeed_multinode_launcher` | `standard` | Standard multi-node launcher |
| `gradient_clipping` | `1.0` | Maximum gradient norm for clipping |
| `offload_optimizer_device` | `cpu` | Offload optimizer states to CPU RAM |
| `offload_param_device` | `cpu` | Offload model parameters to CPU RAM |
| `zero_stage` | `2` or `3` | ZeRO optimization stage |
| `mixed_precision` | `bf16` | Use bfloat16 mixed precision |
| `downcast_bf16` | `no` | Disable automatic bf16 downcasting |
| `num_machines` | `1`, `2`, `4`, `8`, `16` | Number of nodes in cluster |
| `num_processes` | `8`, `16`, `32`, `64`, `128` | Total processes = nodes × 8 |
| `rdzv_backend` | `static` | Static rendezvous for process coordination |
| `same_network` | `true` | All nodes on same network |
| `use_cpu` | `false` | Use GPUs, not CPUs |

**Sources:** [accelerate_configs/1_node_8_gpus_deepspeed_zero2.yaml:1-19](), [accelerate_configs/8_node_8_gpus_deepspeed_zero2.yaml:1-19](), [accelerate_configs/16_node_8_gpus_deepspeed_zero2.yaml:1-19]()

## Scaling Configuration Matrix

The framework provides 10 pre-configured files covering 5 node counts with 2 ZeRO stages each.

```mermaid
graph TB
    subgraph "Scaling Matrix"
        subgraph "1 Node"
            N1Z2["zero2: 8 processes<br/>grad_accum: 128"]
            N1Z3["zero3: 8 processes<br/>grad_accum: 128"]
        end
        
        subgraph "2 Nodes"
            N2Z2["zero2: 16 processes<br/>grad_accum: 64"]
            N2Z3["zero3: 16 processes<br/>grad_accum: 64"]
        end
        
        subgraph "4 Nodes"
            N4Z2["zero2: 32 processes<br/>grad_accum: 32"]
            N4Z3["zero3: 32 processes<br/>grad_accum: 32"]
        end
        
        subgraph "8 Nodes"
            N8Z2["zero2: 64 processes<br/>grad_accum: 16"]
            N8Z3["zero3: 64 processes<br/>grad_accum: 16"]
        end
        
        subgraph "16 Nodes"
            N16Z2["zero2: 128 processes<br/>grad_accum: 8"]
            N16Z3["zero3: 128 processes<br/>grad_accum: 8"]
        end
    end
    
    N1Z2 -->|"2x nodes"| N2Z2
    N2Z2 -->|"2x nodes"| N4Z2
    N4Z2 -->|"2x nodes"| N8Z2
    N8Z2 -->|"2x nodes"| N16Z2
    
    N1Z3 -->|"2x nodes"| N2Z3
    N2Z3 -->|"2x nodes"| N4Z3
    N4Z3 -->|"2x nodes"| N8Z3
    N8Z3 -->|"2x nodes"| N16Z3
```

### Process Count Calculation

The total number of distributed processes is calculated as:
```
num_processes = num_machines × 8 GPUs per node
```

| Nodes | GPUs | Processes | Config File |
|-------|------|-----------|-------------|
| 1 | 8 | 8 | `1_node_8_gpus_deepspeed_zero{2\|3}.yaml` |
| 2 | 16 | 16 | `2_node_8_gpus_deepspeed_zero{2\|3}.yaml` |
| 4 | 32 | 32 | `4_node_8_gpus_deepspeed_zero{2\|3}.yaml` |
| 8 | 64 | 64 | `8_node_8_gpus_deepspeed_zero{2\|3}.yaml` |
| 16 | 128 | 128 | `16_node_8_gpus_deepspeed_zero{2\|3}.yaml` |

**Sources:** [accelerate_configs/1_node_8_gpus_deepspeed_zero2.yaml:13](), [accelerate_configs/2_node_8_gpus_deepspeed_zero2.yaml:13](), [accelerate_configs/4_node_8_gpus_deepspeed_zero2.yaml:13](), [accelerate_configs/8_node_8_gpus_deepspeed_zero2.yaml:13](), [accelerate_configs/16_node_8_gpus_deepspeed_zero2.yaml:13]()

## ZeRO Stage Comparison

The framework supports both ZeRO-2 and ZeRO-3 optimization stages, each with different memory-compute trade-offs.

| Feature | ZeRO-2 | ZeRO-3 |
|---------|--------|--------|
| **Optimizer State Partitioning** | ✓ | ✓ |
| **Gradient Partitioning** | ✗ | ✓ |
| **Parameter Partitioning** | ✗ | ✓ |
| **Memory Efficiency** | Moderate | High |
| **Communication Overhead** | Lower | Higher |
| **Recommended For** | Models ≤8B params | Models >8B params or limited VRAM |
| **Parameter File Name** | `*_zero2.yaml` | `*_zero3.yaml` |

**CPU Offloading:** Both ZeRO-2 and ZeRO-3 configurations enable CPU offloading for optimizer states and parameters to further reduce GPU memory usage.

**Sources:** [accelerate_configs/1_node_8_gpus_deepspeed_zero2.yaml:5-7]()

## Usage with Accelerate Launch

### Single-Node Training

For single-node training (SFT, policy training, value training):

```bash
accelerate launch \
  --num_machines 1 \
  --machine_rank 0 \
  --main_process_ip 127.0.0.1 \
  --main_process_port 8888 \
  --config_file accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_trado.py \
  config=configs/sft_trado.yaml
```

**Command-line Parameters:**
- `--num_machines`: Total number of nodes (must match config file)
- `--machine_rank`: Current node rank (0 for single-node)
- `--main_process_ip`: IP of rank 0 node (localhost for single-node)
- `--main_process_port`: Port for inter-process communication
- `--config_file`: Path to DeepSpeed configuration YAML

**Sources:** [configs/readme.md:90-100]()

### Multi-Node Training

For multi-node training, environment variables are used to configure node coordination:

```bash
accelerate launch \
  --num_machines $MLP_WORKER_NUM \
  --machine_rank $MLP_ROLE_INDEX \
  --main_process_ip $MLP_WORKER_0_HOST \
  --main_process_port $MLP_WORKER_0_PORT \
  --config_file accelerate_configs/4_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_lladav.py \
  config=configs/sft_lladav.yaml
```

**Environment Variables:**
- `MLP_WORKER_NUM`: Total number of nodes in cluster
- `MLP_ROLE_INDEX`: Current node's rank (0 for main node)
- `MLP_WORKER_0_HOST`: Hostname/IP of main node
- `MLP_WORKER_0_PORT`: Communication port

**Sources:** [configs/readme.md:277-286]()

## Configuration Selection Flow

```mermaid
graph TD
    START["Select DeepSpeed Config"]
    
    NODE_COUNT{"How many nodes?"}
    ZERO_STAGE{"Model size?"}
    
    SINGLE["Single Node<br/>1_node_8_gpus"]
    MULTI_2["2 Nodes<br/>2_node_8_gpus"]
    MULTI_4["4 Nodes<br/>4_node_8_gpus"]
    MULTI_8["8 Nodes<br/>8_node_8_gpus"]
    MULTI_16["16 Nodes<br/>16_node_8_gpus"]
    
    ZERO2["ZeRO-2<br/>_deepspeed_zero2.yaml"]
    ZERO3["ZeRO-3<br/>_deepspeed_zero3.yaml"]
    
    FINAL["Use with accelerate launch"]
    
    START --> NODE_COUNT
    
    NODE_COUNT -->|"1"| SINGLE
    NODE_COUNT -->|"2"| MULTI_2
    NODE_COUNT -->|"4"| MULTI_4
    NODE_COUNT -->|"8"| MULTI_8
    NODE_COUNT -->|"16"| MULTI_16
    
    SINGLE --> ZERO_STAGE
    MULTI_2 --> ZERO_STAGE
    MULTI_4 --> ZERO_STAGE
    MULTI_8 --> ZERO_STAGE
    MULTI_16 --> ZERO_STAGE
    
    ZERO_STAGE -->|"≤8B params"| ZERO2
    ZERO_STAGE -->|">8B params"| ZERO3
    
    ZERO2 --> FINAL
    ZERO3 --> FINAL
```

**Sources:** [configs/readme.md:89-100]()

## Gradient Accumulation Scaling Strategy

The framework follows an inverse scaling relationship between node count and gradient accumulation to maintain consistent effective batch sizes.

### Scaling Formula

When scaling from `N` nodes to `M` nodes:
```
gradient_accumulation_new = gradient_accumulation_old × (N / M)
```

### Recommended Gradient Accumulation Values

| Nodes | Processes | Typical `gradient_accumulation_steps` | Effective Batch Size (if micro_batch=2) |
|-------|-----------|---------------------------------------|----------------------------------------|
| 1 | 8 | 128 | 8 × 2 × 128 = 2,048 |
| 2 | 16 | 64 | 16 × 2 × 64 = 2,048 |
| 4 | 32 | 32 | 32 × 2 × 32 = 2,048 |
| 8 | 64 | 16 | 64 × 2 × 16 = 2,048 |
| 16 | 128 | 8 | 128 × 2 × 8 = 2,048 |

**Note:** The actual `gradient_accumulation_steps` value is specified in the training configuration YAML (see [Training Configurations](#4.2)), not in the DeepSpeed configuration file. The table above shows recommended values that maintain consistent effective batch sizes across scales.

**Sources:** [configs/readme.md:1-319]()

## Memory Optimization Features

### CPU Offloading

Both ZeRO-2 and ZeRO-3 configurations enable CPU offloading to reduce GPU memory footprint:

```yaml
offload_optimizer_device: cpu  # Offload optimizer states to CPU RAM
offload_param_device: cpu      # Offload model parameters to CPU RAM
```

**Trade-offs:**
- **Pros:** Enables training of larger models on limited GPU memory
- **Cons:** Increases data transfer overhead between CPU and GPU
- **Recommended:** Essential for models >7B parameters or when GPU VRAM is limited

**Sources:** [accelerate_configs/1_node_8_gpus_deepspeed_zero2.yaml:5-6]()

### Mixed Precision Training

All configurations use bfloat16 mixed precision:

```yaml
mixed_precision: bf16
downcast_bf16: 'no'
```

**Benefits:**
- Reduces memory usage by ~50% compared to fp32
- Maintains numerical stability better than fp16
- No loss scaling required (unlike fp16)
- Faster computation on modern GPUs (A100, H100)

**Sources:** [accelerate_configs/1_node_8_gpus_deepspeed_zero2.yaml:9-11]()

### Gradient Clipping

All configurations apply gradient clipping to prevent training instability:

```yaml
gradient_clipping: 1.0
```

This limits the L2 norm of gradients to 1.0, which is particularly important for RL training where reward signals can cause gradient spikes.

**Sources:** [accelerate_configs/1_node_8_gpus_deepspeed_zero2.yaml:4]()

## Best Practices

### Configuration Selection Guidelines

1. **Start with ZeRO-2** for initial experiments with models ≤8B parameters
2. **Switch to ZeRO-3** if encountering OOM errors or training models >8B parameters
3. **Match `num_machines` in config file** to actual cluster size
4. **Verify `num_processes`** equals `num_machines × 8`
5. **Use consistent naming** when adding custom configurations

### Performance Tuning

1. **Gradient Accumulation:** Follow the inverse scaling rule when changing node counts
2. **Communication:** Ensure `same_network: true` for optimal performance
3. **CPU Offloading:** Accept the performance trade-off for memory savings
4. **Mixed Precision:** Keep `bf16` enabled; only disable for debugging

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| OOM during training | Insufficient GPU memory | Switch from ZeRO-2 to ZeRO-3 |
| Slow convergence | Inconsistent effective batch size | Adjust `gradient_accumulation_steps` when scaling |
| Process hanging | Mismatched `num_machines` | Ensure config matches actual node count |
| Communication timeout | Network issues | Verify `same_network: true` and firewall settings |

**Sources:** [configs/readme.md:300-313]()

## Integration with Training Pipeline

The DeepSpeed configurations integrate with the broader training pipeline as follows:

```mermaid
graph LR
    subgraph "Training Configuration"
        TRAIN_YAML["configs/sft_*.yaml<br/>configs/rl_*.yaml"]
        TRAIN_PARAMS["gradient_accumulation_steps<br/>micro_batch_size<br/>learning_rate"]
    end
    
    subgraph "DeepSpeed Configuration"
        DS_YAML["accelerate_configs/*.yaml"]
        DS_PARAMS["num_machines<br/>num_processes<br/>zero_stage<br/>offload settings<br/>mixed_precision"]
    end
    
    subgraph "Accelerate Launch"
        ACCEL["accelerate launch"]
        CLI_ARGS["--num_machines<br/>--machine_rank<br/>--config_file"]
    end
    
    subgraph "Training Script"
        SCRIPT["train/sft_*.py<br/>train/train_*_policy.py<br/>train/train_*_value.py"]
    end
    
    TRAIN_YAML --> SCRIPT
    DS_YAML --> ACCEL
    CLI_ARGS --> ACCEL
    ACCEL --> SCRIPT
    
    TRAIN_PARAMS -.coordinates with.- DS_PARAMS
```

**Key Coordination Points:**
- Training config's `gradient_accumulation_steps` must account for DeepSpeed's `num_processes`
- Effective batch size = `micro_batch_size × num_processes × gradient_accumulation_steps`
- Learning rate may need adjustment when changing `num_machines`

**Sources:** [configs/readme.md:89-100](), [configs/readme.md:277-291]()

---

# Page: Training & Fine-tuning

# Training & Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [eval.py](eval.py)
- [multinode_eval.py](multinode_eval.py)
- [multinode_rl.py](multinode_rl.py)
- [rl.py](rl.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the training and fine-tuning infrastructure in the dLLM-RL framework. It covers the orchestration mechanisms, configuration-driven workflows, and model-specific routing that enable three training paradigms: Supervised Fine-Tuning (SFT), Reinforcement Learning (RL), and Reinforcement Learning with Human Feedback (RLHF) using process rewards.

For detailed information on:
- Specific SFT training procedures and methods, see [Supervised Fine-tuning (SFT)](#5.1)
- RL pipeline phases and reward calculation, see [Reinforcement Learning Training](#5.2)
- Multi-node distributed training setup, see [Multi-node Training](#5.3)
- Actor-critic training with value models, see [Policy & Value Model Training](#5.4)
- Fine-grained RLHF with step-level rewards, see [Process Reward RLHF](#5.5)

## Training Paradigms

The framework supports three primary training paradigms, each designed for specific optimization objectives:

| Paradigm | Methods | Use Case | Value Model Support |
|----------|---------|----------|---------------------|
| **Supervised Fine-Tuning** | Semi-AR, Trace, Random-Masking | Initial instruction tuning from pretrained models | No |
| **Reinforcement Learning** | TraceRL, Coupled RL, Random Masking RL | Outcome-based optimization for math/code tasks | Optional (TraceRL) |
| **Process Reward RLHF** | Fine-grained TraceRL with step-level rewards | Fine-grained supervision with credit assignment | Required |

**Sources:** [README.md:38-45](), [README.md:48-58](), [README.md:102]()

### Training Method Characteristics

**SFT Methods:**
- **Semi-Autoregressive**: Block-by-block training with partial masking, efficient for block attention models
- **Trace**: Training on specific generation trajectories (requires pre-computed traces)
- **Random-Masking**: Random token masking for full-attention models

**RL Methods:**
- **TraceRL**: Trajectory-aware optimization that trains the policy based on how sequences are generated, with optional diffusion-based value model for variance reduction
- **Coupled RL**: Augments each random masking setting with its complement for additional training samples
- **Random Masking RL**: PPO-like objective with randomly masked sampled data

**Sources:** [README.md:194-201](), [README.md:239-246]()

## Configuration-Driven Workflow

All training operations are driven by YAML configuration files located in the `configs/` directory. The configuration system controls:

- Model selection and routing (`model.model_base`)
- Training hyperparameters (`training.*`, `optimizer.*`, `scheduler.*`)
- Dataset and task specification (`dataset.*`)
- Execution parameters (`experiment.*`, `rollout.*`)
- Optional components (value models, process reward models)

The configuration is loaded and merged with CLI arguments using OmegaConf:

```python
# Pattern used in rl.py and multinode_rl.py
cli_conf = OmegaConf.from_cli()
yaml_conf = OmegaConf.load(cli_conf.config)
conf = OmegaConf.merge(yaml_conf, cli_conf)
```

**Sources:** [rl.py:6-11](), [multinode_rl.py:22-25]()

## Training Orchestration Architecture

### Single-Node Orchestration

**Diagram: Single-Node Training Orchestration (rl.py)**

```mermaid
graph TB
    subgraph "rl.py Main Loop"
        START["config = get_config()<br/>while i <= total_step"]
        CHECK_VALUE{"have_value_model?<br/>OmegaConf.select<br/>value_base_model"}
        CHECK_PROCESS{"is_process_reward?<br/>OmegaConf.select<br/>process_reward_model"}
        CHECK_CODE{"is_code_task?<br/>dataset.data_type == 'code'"}
    end
    
    subgraph "Training Phase Functions"
        SAMPLE["sample(i, 'train')<br/>Calls model-specific<br/>*_rl_rollout.py"]
        EXECUTE["execute(i, 'train')<br/>rl_execute.py<br/>Code validation"]
        REWARD["reward(i, 'train', is_code_task)<br/>rl_reward.py or<br/>rl_code_reward.py"]
        PROC_REWARD["process_reward(i)<br/>rl_process_divide_data.py<br/>llm_process_reward.py<br/>rl_process_reward.py"]
        TRAIN_VALUE["train(i, target='value')<br/>train_*_value.py"]
        TRAIN_POLICY["train(i, target='policy')<br/>train_*_policy.py"]
        TRAIN_NORMAL["train(i, target=None)<br/>rl_*.py"]
    end
    
    subgraph "Model Routing in Functions"
        MODEL_ROUTE{"model_base parameter"}
        DREAM_SCRIPTS["dream:<br/>dream_rl_rollout.py<br/>rl_dream.py"]
        LLADA_SCRIPTS["llada/mmada:<br/>llada_rl_rollout.py<br/>rl_llada.py/rl_mmada.py"]
        SDAR_SCRIPTS["sdar:<br/>sdar_rl_rollout.py<br/>train_sdar_policy/value.py"]
        TRADO_SCRIPTS["trado:<br/>trado_rl_rollout.py<br/>train_trado_policy/value.py"]
    end
    
    subgraph "Accelerate Launch"
        ACCEL["accelerate launch<br/>--num_machines 1<br/>--config_file deepspeed_file.yaml<br/>train/script.py"]
    end
    
    START --> SAMPLE
    SAMPLE --> CHECK_CODE
    CHECK_CODE -->|"Yes"| EXECUTE
    CHECK_CODE -->|"No"| CHECK_PROCESS
    EXECUTE --> CHECK_PROCESS
    CHECK_PROCESS -->|"Yes"| PROC_REWARD
    CHECK_PROCESS -->|"No"| REWARD
    PROC_REWARD --> CHECK_VALUE
    REWARD --> CHECK_VALUE
    CHECK_VALUE -->|"Yes"| TRAIN_VALUE
    CHECK_VALUE -->|"No"| TRAIN_NORMAL
    TRAIN_VALUE --> TRAIN_POLICY
    TRAIN_POLICY --> START
    TRAIN_NORMAL --> START
    
    SAMPLE --> MODEL_ROUTE
    TRAIN_VALUE --> MODEL_ROUTE
    TRAIN_POLICY --> MODEL_ROUTE
    TRAIN_NORMAL --> MODEL_ROUTE
    MODEL_ROUTE --> DREAM_SCRIPTS
    MODEL_ROUTE --> LLADA_SCRIPTS
    MODEL_ROUTE --> SDAR_SCRIPTS
    MODEL_ROUTE --> TRADO_SCRIPTS
    
    TRAIN_VALUE --> ACCEL
    TRAIN_POLICY --> ACCEL
    TRAIN_NORMAL --> ACCEL
```

**Sources:** [rl.py:51-148](), [rl.py:160-211]()

### Multi-Node Orchestration

**Diagram: Multi-Node Training Orchestration (multinode_rl.py)**

```mermaid
graph TB
    subgraph "Initialization"
        GET_HOSTS["worker_hosts = [<br/>MLP_WORKER_0_HOST,<br/>MLP_WORKER_1_HOST,<br/>...<br/>]"]
        INIT_BASH["make_init_bash(cfg)<br/>HTTP_PROXY, HF_HOME<br/>envs_dir setup"]
        INIT_HOSTS["init_hosts(worker_hosts)<br/>SSH to all nodes<br/>Environment setup"]
    end
    
    subgraph "Parallel Execution Functions"
        SAMPLE_FUNC["sample(worker_hosts, epoch)<br/>For each node:<br/>*_rl_rollout.py<br/>node_index={idx}"]
        EXECUTE_FUNC["execute(worker_hosts, epoch)<br/>For each node:<br/>rl_execute.py<br/>node_index={idx}"]
        AGGREGATE_FUNC["aggregate(epoch, cfg)<br/>Main node only:<br/>rl_aggregate_data.py"]
    end
    
    subgraph "Process Reward Multi-Node"
        PROC_DIV["Main node:<br/>rl_process_divide_data.py"]
        PROC_LLM["All nodes parallel:<br/>llm_process_reward.py<br/>node_index={idx}"]
        PROC_AGG["Main node:<br/>rl_aggregate_data.py"]
        PROC_FIN["Main node:<br/>rl_process_reward.py"]
    end
    
    subgraph "Distributed Training"
        TRAIN_FUNC["train(worker_hosts, epoch)<br/>For each node:<br/>accelerate launch<br/>--num_machines={num_nodes}<br/>--machine_rank={idx}<br/>--main_process_ip=MLP_WORKER_0_HOST"]
    end
    
    subgraph "SSH Execution Primitives"
        RUN_LOCAL["run_local_async()<br/>subprocess.Popen<br/>bash -lc"]
        RUN_REMOTE["run_remote_async(host)<br/>subprocess.Popen<br/>ssh root@{host} bash -lc"]
    end
    
    GET_HOSTS --> INIT_BASH
    INIT_BASH --> INIT_HOSTS
    INIT_HOSTS --> SAMPLE_FUNC
    SAMPLE_FUNC --> EXECUTE_FUNC
    EXECUTE_FUNC --> AGGREGATE_FUNC
    AGGREGATE_FUNC --> PROC_DIV
    
    PROC_DIV --> PROC_LLM
    PROC_LLM --> PROC_AGG
    PROC_AGG --> PROC_FIN
    PROC_FIN --> TRAIN_FUNC
    
    SAMPLE_FUNC --> RUN_LOCAL
    SAMPLE_FUNC --> RUN_REMOTE
    EXECUTE_FUNC --> RUN_LOCAL
    EXECUTE_FUNC --> RUN_REMOTE
    PROC_LLM --> RUN_LOCAL
    PROC_LLM --> RUN_REMOTE
    TRAIN_FUNC --> RUN_LOCAL
    TRAIN_FUNC --> RUN_REMOTE
```

**Sources:** [multinode_rl.py:7-19](), [multinode_rl.py:33-57](), [multinode_rl.py:84-217](), [multinode_rl.py:224-272]()

### Key Orchestration Differences

| Aspect | Single-Node (rl.py) | Multi-Node (multinode_rl.py) |
|--------|-------------------|------------------------------|
| Execution | `subprocess.run()` local | `ssh root@{host}` remote + async |
| Data Partitioning | Single process | `node_index` parameter per node |
| Aggregation | Not needed | `rl_aggregate_data.py` after parallel phases |
| Environment | Direct conda activate | `make_init_bash()` SSH setup |
| Main Process | Single control flow | Main node (MLP_ROLE_INDEX=0) coordinates |

**Sources:** [rl.py:60-71](), [multinode_rl.py:84-113]()

## Model-Specific Training Routes

The `model_base` configuration parameter routes training to model-specific implementation scripts. This routing occurs in multiple orchestration functions.

**Diagram: Model-Specific Script Routing**

```mermaid
graph LR
    subgraph "Configuration"
        MODEL_BASE["config.model.model_base"]
    end
    
    subgraph "Sampling Scripts (sample/)"
        DREAM_ROLL["dream_rl_rollout.py"]
        LLADA_ROLL["llada_rl_rollout.py<br/>(llada/mmada)"]
        SDAR_ROLL["sdar_rl_rollout.py"]
        TRADO_ROLL["trado_rl_rollout.py"]
    end
    
    subgraph "Training Scripts (train/)"
        DREAM_TRAIN["rl_dream.py"]
        LLADA_TRAIN["rl_llada.py<br/>rl_mmada.py"]
        SDAR_TRAIN["rl_sdar.py<br/>OR<br/>train_sdar_policy.py<br/>train_sdar_value.py"]
        TRADO_TRAIN["rl_trado.py<br/>OR<br/>train_trado_policy.py<br/>train_trado_value.py"]
    end
    
    MODEL_BASE -->|"dream"| DREAM_ROLL
    MODEL_BASE -->|"llada/mmada"| LLADA_ROLL
    MODEL_BASE -->|"sdar"| SDAR_ROLL
    MODEL_BASE -->|"trado"| TRADO_ROLL
    
    MODEL_BASE -->|"dream"| DREAM_TRAIN
    MODEL_BASE -->|"llada/mmada"| LLADA_TRAIN
    MODEL_BASE -->|"sdar"| SDAR_TRAIN
    MODEL_BASE -->|"trado"| TRADO_TRAIN
    
    subgraph "Value Model Training"
        VALUE_NOTE["target='value'<br/>Only for sdar/trado<br/>with value_base_model"]
    end
    
    subgraph "Policy Training"
        POLICY_NOTE["target='policy'<br/>Only for sdar/trado<br/>with value_base_model"]
    end
    
    VALUE_NOTE -.-> SDAR_TRAIN
    VALUE_NOTE -.-> TRADO_TRAIN
    POLICY_NOTE -.-> SDAR_TRAIN
    POLICY_NOTE -.-> TRADO_TRAIN
```

**Sources:** [rl.py:51-71](), [rl.py:114-148](), [multinode_rl.py:84-94](), [multinode_rl.py:167-217]()

### Training Script Selection Logic

The routing logic in both `rl.py` and `multinode_rl.py` follows this pattern:

```python
# Sampling phase routing (rl.py:52-59)
if model_base == "dream":
    script_name = "dream_rl_rollout.py"
elif model_base == "llada" or model_base == "mmada":
    script_name = "llada_rl_rollout.py"
elif model_base == "sdar":
    script_name = "sdar_rl_rollout.py"
elif model_base == "trado":
    script_name = "trado_rl_rollout.py"

# Training phase routing (rl.py:116-135)
if target is None:  # Unified training (no value model)
    if model_base == "dream": script_name = "rl_dream.py"
    elif model_base == "llada": script_name = "rl_llada.py"
    elif model_base == "mmada": script_name = "rl_mmada.py"
    elif model_base == "sdar": script_name = "rl_sdar.py"
    elif model_base == "trado": script_name = "rl_trado.py"
elif target == "policy":  # Separate policy training
    if model_base == "sdar": script_name = "train_sdar_policy.py"
    elif model_base == "trado": script_name = "train_trado_policy.py"
elif target == "value":  # Separate value training
    if model_base == "sdar": script_name = "train_sdar_value.py"
    elif model_base == "trado": script_name = "train_trado_value.py"
```

**Sources:** [rl.py:52-59](), [rl.py:116-135]()

## Training Pipeline Phases

The RL training pipeline consists of four sequential phases executed in each iteration.

**Diagram: Training Pipeline Execution Flow**

```mermaid
graph TB
    subgraph "Phase 1: Sample Generation"
        SAMPLE_INPUT["Input:<br/>- Current policy checkpoint<br/>- Training dataset<br/>- Rollout config"]
        SAMPLE_EXEC["Execute:<br/>*_rl_rollout.py<br/>block_diffusion_generate<br/>mask_id, gen_length"]
        SAMPLE_OUTPUT["Output:<br/>optimization_data/rl_data_train_*.json<br/>trajectories, masks, tokens"]
    end
    
    subgraph "Phase 2: Code Execution (if is_code_task)"
        EXECUTE_INPUT["Input:<br/>rl_data_train_*.json<br/>code samples"]
        EXECUTE_EXEC["Execute:<br/>rl_execute.py<br/>validate_code()"]
        EXECUTE_OUTPUT["Output:<br/>rl_data_train_*_executed.json<br/>execution results"]
    end
    
    subgraph "Phase 3: Reward Calculation"
        REWARD_ROUTE{"Reward Type?"}
        
        OUTCOME_REWARD["Outcome Rewards:<br/>rl_reward.py<br/>rl_code_reward.py<br/>is_equal() / execution"]
        
        PROCESS_REWARD["Process Rewards:<br/>rl_process_divide_data.py<br/>llm_process_reward.py<br/>rl_process_reward.py"]
        
        REWARD_OUTPUT["Output:<br/>optimization_data/rl_data.json<br/>with rewards field"]
    end
    
    subgraph "Phase 4: Model Training"
        TRAIN_ROUTE{"Value Model?"}
        
        TRAIN_VALUE_EXEC["Train Value Model:<br/>train_*_value.py<br/>accelerate launch<br/>DeepSpeed ZeRO"]
        
        TRAIN_POLICY_EXEC["Train Policy Model:<br/>train_*_policy.py<br/>accelerate launch<br/>DeepSpeed ZeRO"]
        
        TRAIN_UNIFIED["Unified Training:<br/>rl_*.py<br/>accelerate launch<br/>DeepSpeed ZeRO"]
        
        TRAIN_OUTPUT["Output:<br/>Updated checkpoints<br/>project/ckpt/optimized_name"]
    end
    
    SAMPLE_INPUT --> SAMPLE_EXEC
    SAMPLE_EXEC --> SAMPLE_OUTPUT
    SAMPLE_OUTPUT --> EXECUTE_INPUT
    
    EXECUTE_INPUT --> EXECUTE_EXEC
    EXECUTE_EXEC --> EXECUTE_OUTPUT
    EXECUTE_OUTPUT --> REWARD_ROUTE
    SAMPLE_OUTPUT -.->|"not code"| REWARD_ROUTE
    
    REWARD_ROUTE -->|"outcome"| OUTCOME_REWARD
    REWARD_ROUTE -->|"process"| PROCESS_REWARD
    OUTCOME_REWARD --> REWARD_OUTPUT
    PROCESS_REWARD --> REWARD_OUTPUT
    
    REWARD_OUTPUT --> TRAIN_ROUTE
    TRAIN_ROUTE -->|"Yes"| TRAIN_VALUE_EXEC
    TRAIN_ROUTE -->|"No"| TRAIN_UNIFIED
    TRAIN_VALUE_EXEC --> TRAIN_POLICY_EXEC
    TRAIN_POLICY_EXEC --> TRAIN_OUTPUT
    TRAIN_UNIFIED --> TRAIN_OUTPUT
```

**Sources:** [rl.py:165-179](), [multinode_rl.py:347-365]()

### Phase Details

**Phase 1: Sample Generation**
- Invokes model-specific `*_rl_rollout.py` scripts in the `sample/` directory
- Uses `block_diffusion_generate()` with configured parameters
- Stores trajectories as JSON files in `optimization_data/rl_data_train_*.json`
- Multi-node: Parallel execution with `node_index` parameter for data partitioning

**Phase 2: Code Execution (Conditional)**
- Only executes when `dataset.data_type == "code"`
- Calls `rl_execute.py` in the `reward/` directory
- Validates code samples and captures execution results
- Multi-node: Parallel execution, then aggregation with `rl_aggregate_data.py`

**Phase 3: Reward Calculation**
- **Outcome Rewards**: 
  - Math tasks: `rl_reward.py` with `is_equal()` symbolic checking
  - Code tasks: `rl_code_reward.py` with execution results
- **Process Rewards** (if `process_reward_model` configured):
  - `rl_process_divide_data.py`: Splits data into chunks
  - `llm_process_reward.py`: Generates step-level rewards (multi-node parallel)
  - `rl_process_reward.py`: Aggregates and processes rewards
- Outputs final `rl_data.json` with reward signals

**Phase 4: Model Training**
- **With Value Model** (`value_base_model` configured):
  - First: `train_*_value.py` updates value model
  - Second: `train_*_policy.py` updates policy with value baseline
  - Only supported for `sdar` and `trado` models
- **Without Value Model**:
  - Single training script `rl_*.py` updates policy directly
- All training uses `accelerate launch` with DeepSpeed configurations
- Saves checkpoints to `{project}/ckpt/{optimized_name}` directory

**Sources:** [rl.py:51-90](), [rl.py:92-111](), [rl.py:114-148](), [rl.py:165-179]()

## Evaluation During Training

The orchestration scripts automatically perform evaluation at regular intervals controlled by `experiment.eval_every`.

**Evaluation Configuration:**

```python
# Evaluation triggered every N steps (rl.py:180-209)
if i % config.experiment.eval_every == 0:
    # Generate samples with evaluation parameters
    sample(i, "evaluation", block_size=..., top_k=..., remasking_strategy=...)
    
    # Execute code if code task
    if is_code_task:
        execute(i, "evaluation")
    
    # Calculate rewards on evaluation set
    reward(i, "evaluation", is_code_task, block_size=..., top_k=..., remasking_strategy=...)
```

**Model-Specific Evaluation Parameters:**

| Model | Parameters Tested | Configuration Source |
|-------|-------------------|---------------------|
| `sdar` | Fixed `block_size`, multiple `top_k` + `remasking_strategy` pairs | `evaluation.remasking_strategy`, `evaluation.top_k` (lists) |
| `trado` | Same as `sdar` | Same as `sdar` |
| `dream` | Multiple `block_size` + `remasking_strategy` pairs | `evaluation.block_size`, `evaluation.remasking_strategy` (lists) |
| `llada`/`mmada` | Fixed `block_size`, multiple `remasking_strategy` | `evaluation.block_size`, `evaluation.remasking_strategy` (list) |

The evaluation results are appended to `{project}/results/results-eval-*.txt` for tracking progress.

**Sources:** [rl.py:180-209](), [multinode_rl.py:367-398]()

## Supervised Fine-Tuning Execution

While this page focuses on orchestration, SFT training follows a simpler pattern without the multi-phase pipeline:

```bash
# Single-node SFT
accelerate launch \
  --num_machines 1 \
  --machine_rank 0 \
  --main_process_ip 127.0.0.1 \
  --main_process_port 8888 \
  --config_file accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_trado.py \
  config=configs/sft_trado.yaml

# Multi-node SFT
accelerate launch \
  --num_machines $MLP_WORKER_NUM \
  --machine_rank $MLP_ROLE_INDEX \
  --main_process_ip $MLP_WORKER_0_HOST \
  --main_process_port $MLP_WORKER_0_PORT \
  --config_file accelerate_configs/4_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_dream.py \
  config=configs/sft_dream.yaml
```

SFT scripts are invoked directly with `accelerate launch` and do not require the multi-phase orchestration of RL training. See [Supervised Fine-tuning (SFT)](#5.1) for detailed information.

**Sources:** [README.md:220-262]()

## Key Configuration Parameters

Training behavior is controlled by these critical configuration sections:

| Section | Key Parameters | Purpose |
|---------|---------------|---------|
| `experiment` | `project`, `current_epoch`, `total_step`, `eval_every`, `start_from_scratch` | Training loop control |
| `model` | `model_base`, `optimized_name`, `value_base_model`, `process_reward_model` | Model selection and outputs |
| `dataset` | `train_dataset`, `eval_dataset`, `data_type` | Data sources and task type |
| `rollout` | `num_task`, `num_chunk`, `num_responses` | Sampling parameters |
| `training` | `learning_rate`, `epochs`, `batch_size`, `gradient_accumulation_steps` | Optimization settings |
| `evaluation` | `block_size`, `remasking_strategy`, `top_k`, `confidence_threshold` | Generation parameters |
| `system` | `base_dir`, `env_name`, `HTTP_PROXY`, `HF_HOME`, `envs_dir` | Multi-node environment |

**Sources:** Configuration parameters referenced throughout orchestration scripts

## Next Steps

For detailed information on specific training paradigms and advanced techniques:
- [Supervised Fine-tuning (SFT)](#5.1) - SFT methods and model-specific strategies
- [Reinforcement Learning Training](#5.2) - RL pipeline phases and reward systems
- [Multi-node Training](#5.3) - Distributed training setup and coordination
- [Policy & Value Model Training](#5.4) - Actor-critic architecture and GAE
- [Process Reward RLHF](#5.5) - Fine-grained reward calculation and training

For configuration details, see [Training Configurations](#4.2).

---

# Page: Supervised Fine-tuning (SFT)

# Supervised Fine-tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [configs/multinode_rl_trado.yaml](configs/multinode_rl_trado.yaml)
- [configs/multinode_rl_trado_with_value.yaml](configs/multinode_rl_trado_with_value.yaml)
- [configs/readme.md](configs/readme.md)
- [configs/rl_trado.yaml](configs/rl_trado.yaml)
- [configs/rl_trado_with_value.yaml](configs/rl_trado_with_value.yaml)
- [configs/sft_trado.yaml](configs/sft_trado.yaml)
- [configs/trado_eval.yaml](configs/trado_eval.yaml)
- [configs/trado_multinode_eval.yaml](configs/trado_multinode_eval.yaml)

</details>



This document covers the supervised fine-tuning capabilities of the TraceRL framework, including the different SFT strategies available for various diffusion language model architectures and the configuration system that controls training behavior. For reinforcement learning training approaches, see [Reinforcement Learning Training](#5.2). For multi-node distributed training setup, see [Multi-node Training](#5.3).

## Overview

The framework supports supervised fine-tuning across three distinct model architecture categories, each with tailored training strategies optimized for their specific attention mechanisms and structural characteristics. SFT training is orchestrated through the `accelerate` framework with DeepSpeed integration for distributed training.

```mermaid
graph TB
    subgraph "SFT Training Pipeline"
        A["accelerate launch"] --> B["train/sft_*.py"]
        C["configs/sft_*.yaml"] --> B
        B --> D["Model Architecture Detection"]
        
        D --> E["Block Attention Models<br/>(TraDo/SDAR)"]
        D --> F["Adapted Full-Attention Models<br/>(Dream/DiffuCoder)"]
        D --> G["Pretrained Full-Attention Models<br/>(LLaDA/MMaDA)"]
        
        E --> H["semi-ar, trace methods"]
        F --> I["semi-ar, random_masking, ar methods"]
        G --> J["semi-ar, random_masking methods"]
        
        H --> K["Output Checkpoints"]
        I --> K
        J --> K
    end
    
    subgraph "Configuration System"
        L["sft_sdar.yaml"]
        M["sft_dream.yaml"]
        N["sft_llada.yaml"]
    end
    
    L --> C
    M --> C
    N --> C
```

**Sources:** [README.md:188-209](), [configs/sft_sdar.yaml](), [configs/sft_dream.yaml](), [configs/sft_llada.yaml]()

## Model-Specific Training Strategies

### Block Attention Models (TraDo/SDAR)

Block attention models support specialized training methods that leverage their block-based architecture for efficient processing.

| Method | Description | Configuration |
|--------|-------------|---------------|
| `semi-ar` | Semi-autoregressive training using block-based slicing | `block_size: 4`, `shrink: 1` |
| `trace` | Trace-based fine-tuning using predefined generation traces | Requires specific trace configuration |

```mermaid
graph LR
    subgraph "SDAR/TraDo SFT Flow"
        A["train/sft_sdar.py"] --> B["method: semi-ar"]
        A --> C["method: trace"]
        
        B --> D["block_size=4<br/>lower_p=0.1<br/>upper_p=0.9"]
        C --> E["Predefined Trace<br/>Configuration"]
        
        D --> F["Block-based<br/>Processing"]
        E --> F
        
        F --> G["Checkpoint Output<br/>sft_sdar/ckpt/"]
    end
```

**Sources:** [README.md:204](), [configs/sft_sdar.yaml:30-34]()

### Adapted Full-Attention Models (Dream/DiffuCoder)

These models offer the most flexibility in training approaches, supporting both traditional autoregressive training and diffusion-specific methods.

| Method | Description | Configuration |
|--------|-------------|---------------|
| `semi-ar` | Semi-autoregressive using sliced data | `block_size: 16` |
| `random_masking` | Random token masking with configurable frequency | `mask_times_per_sample: 35` |
| `ar` | Standard autoregressive LLM training | Traditional SFT approach |

```mermaid
graph TB
    subgraph "Dream/DiffuCoder SFT Methods"
        A["train/sft_dream.py"] --> B["Method Selection"]
        
        B --> C["semi-ar"]
        B --> D["random_masking"]
        B --> E["ar"]
        
        C --> F["block_size: 16<br/>Sliced Data Processing"]
        D --> G["mask_times_per_sample: 35<br/>Random Token Masking"]
        E --> H["Standard LLM SFT<br/>Autoregressive Training"]
        
        F --> I["sft_dream/ckpt/"]
        G --> I
        H --> I
    end
```

**Sources:** [README.md:206](), [configs/sft_dream.yaml:27-31]()

### Pretrained Full-Attention Models (LLaDA/MMaDA)

Pretrained models support a subset of training methods, focusing on approaches compatible with their existing architectures.

| Method | Description | Configuration |
|--------|-------------|---------------|
| `semi-ar` | Semi-autoregressive training | `block_size: 16` |
| `random_masking` | Single random masking per sample | `mask_times_per_sample: 1` |

**Sources:** [README.md:208](), [configs/sft_llada.yaml:28-32]()

## Configuration Structure

SFT configurations follow a standardized YAML structure with model-specific parameter variations:

```mermaid
graph TB
    subgraph "SFT Configuration Components"
        A["wandb"] --> A1["entity<br/>resume"]
        B["experiment"] --> B1["project<br/>num_node"]
        C["model"] --> C1["pretrained_model<br/>optimized_name"]
        D["dataset"] --> D1["optimization_data"]
        E["training"] --> E1["Training Parameters"]
        F["optimizer"] --> F1["adamw<br/>learning_rate"]
        G["lr_scheduler"] --> G1["cosine<br/>warmup_steps"]
        
        E1 --> E2["gradient_accumulation_steps<br/>batch_size_lm<br/>mixed_precision"]
        E1 --> E3["method<br/>block_size<br/>mask_times_per_sample"]
        E1 --> E4["max_gen_length<br/>max_prompt_len"]
    end
```

### Key Training Parameters

| Parameter | Purpose | Model Variations |
|-----------|---------|------------------|
| `method` | Training strategy selection | `semi-ar`, `random_masking`, `ar`, `trace` |
| `block_size` | Block processing size | SDAR: 4, Dream/LLaDA: 16 |
| `mask_times_per_sample` | Masking frequency | Dream: 35, LLaDA: 1 |
| `gradient_accumulation_steps` | Batch size scaling | SDAR: 16, Dream/LLaDA: 2 |
| `max_gen_length` | Maximum sequence length | SDAR: 2000, Others: 1024 |

**Sources:** [configs/sft_sdar.yaml:21-37](), [configs/sft_dream.yaml:19-34](), [configs/sft_llada.yaml:19-35]()

## Training Execution

### Single-Node Training

SFT training is executed using the `accelerate` framework with DeepSpeed Zero3 configuration:

```bash
accelerate launch \
  --num_machines 1 \
  --machine_rank 0 \
  --main_process_ip 127.0.0.1 \
  --main_process_port 8888 \
  --config_file accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_sdar.py \
  config=configs/sft_sdar.yaml
```

```mermaid
graph LR
    subgraph "Single-Node SFT Execution"
        A["accelerate launch"] --> B["DeepSpeed Config<br/>1_node_8_gpus_deepspeed_zero3.yaml"]
        B --> C["Training Script<br/>train/sft_*.py"]
        C --> D["Model Config<br/>configs/sft_*.yaml"]
        
        D --> E["Gradient Accumulation<br/>Mixed Precision bf16"]
        E --> F["Checkpoint Saving<br/>project/ckpt/optimized_name/"]
    end
```

**Sources:** [README.md:191-200]()

### Multi-Node Training

For distributed training across multiple nodes, the framework uses environment variables for coordination:

```bash
accelerate launch \
  --num_machines $MLP_WORKER_NUM \
  --machine_rank $MLP_ROLE_INDEX \
  --main_process_ip $MLP_WORKER_0_HOST \
  --main_process_port $MLP_WORKER_0_PORT \
  --config_file accelerate_configs/4_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_dream.py \
  config=configs/sft_dream.yaml
```

### Training Script Mapping

| Model Type | Training Script | Config File |
|------------|----------------|-------------|
| TraDo/SDAR | `train/sft_sdar.py` | `configs/sft_sdar.yaml` |
| Dream/DiffuCoder | `train/sft_dream.py` | `configs/sft_dream.yaml` |
| LLaDA/MMaDA | `train/sft_llada.py` | `configs/sft_llada.yaml` |

**Sources:** [README.md:212-222]()

## Optimization Settings

All SFT configurations use consistent optimization settings with model-specific learning rate scaling:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `optimizer` | `adamw` | Adam optimizer with weight decay |
| `learning_rate` | `1e-5` | Base learning rate |
| `lr_scheduler` | `cosine` | Cosine annealing schedule |
| `mixed_precision` | `bf16` | BFloat16 for memory efficiency |
| `max_grad_norm` | `1` | Gradient clipping threshold |

The total effective batch size is calculated as:
`num_node × num_gpu_per_node × gradient_accumulation_steps × batch_size_lm`

**Sources:** [configs/sft_sdar.yaml:38-56](), [configs/sft_dream.yaml:38-55](), [configs/sft_llada.yaml:39-56]()

---

# Page: Reinforcement Learning Training

# Reinforcement Learning Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [configs/multinode_rl_dream.yaml](configs/multinode_rl_dream.yaml)
- [configs/multinode_rl_llada.yaml](configs/multinode_rl_llada.yaml)
- [configs/rl_dream.yaml](configs/rl_dream.yaml)
- [configs/rl_llada.yaml](configs/rl_llada.yaml)
- [eval.py](eval.py)
- [multinode_eval.py](multinode_eval.py)
- [multinode_rl.py](multinode_rl.py)
- [rl.py](rl.py)

</details>



This page describes the reinforcement learning training pipeline, which orchestrates sampling, reward calculation, and policy optimization for diffusion language models. The RL pipeline supports three training methods: TraceRL, random masking, and coupled RL. For policy and value model training details, see [Policy & Value Model Training](#5.4). For multi-node distributed execution, see [Multi-node Training](#5.3).

## RL Pipeline Overview

The RL training process follows a four-stage iterative cycle orchestrated by `rl.py` for single-node execution or `multinode_rl.py` for distributed execution. Each iteration generates training data through sampling, optionally executes code for validation, calculates rewards, and updates the policy model.

```mermaid
graph TB
    subgraph "RL Iteration Cycle"
        A["1. Sample Phase"] --> B["2. Execute Phase"]
        B --> C["3. Reward Phase"]
        C --> D["4. Train Phase"]
        D --> E["Checkpoint Model"]
        E --> F{Eval Epoch?}
        F -->|Yes| G["Evaluation Pipeline"]
        F -->|No| H{More Steps?}
        G --> H
        H -->|Yes| A
        H -->|No| I["Training Complete"]
    end
    
    J["config.experiment.current_epoch"] --> A
    K["config.experiment.total_step"] --> H
    L["config.experiment.eval_every"] --> F
    M["config.experiment.save_every"] --> E
```

**RL Training Iteration Cycle**

The orchestration layer manages the pipeline flow, loading configurations from YAML files and routing execution to model-specific scripts based on the `model.model_base` parameter.

Sources: [rl.py:162-210](), [multinode_rl.py:347-399]()

## Pipeline Stage 1: Sample Phase

The sample phase generates multiple responses per training task using the current policy model. Responses are produced via `block_diffusion_generate` with model-specific rollout scripts.

### Model-Specific Rollout Scripts

| Model Base | Rollout Script | Key Parameters |
|------------|---------------|----------------|
| `dream` | `dream_rl_rollout.py` | `steps: 1024-1600`, `top_p: 0.9`, `top_k: 50` |
| `llada` / `mmada` | `llada_rl_rollout.py` | `steps: 512`, `block_size: 32` |
| `sdar` | `sdar_rl_rollout.py` | `block_size: 4`, `max_gen_length: 512` |
| `trado` | `trado_rl_rollout.py` | `block_size: 4`, `max_gen_length: 512` |

```mermaid
graph LR
    A["rl.py sample()"] --> B{model_base}
    B -->|"dream"| C["dream_rl_rollout.py"]
    B -->|"llada/mmada"| D["llada_rl_rollout.py"]
    B -->|"sdar"| E["sdar_rl_rollout.py"]
    B -->|"trado"| F["trado_rl_rollout.py"]
    
    G["config.rollout.*"] --> C
    G --> D
    G --> E
    G --> F
    
    C --> H["project/optimization_data/"]
    D --> H
    E --> H
    F --> H
    
    H --> I["rl_data.json"]
    H --> J["step_map.pt"]
```

**Sample Phase Model Routing**

Rollout scripts load training tasks from `dataset.train_dataset`, generate `num_response_per_task` responses for `num_task_per_step` tasks, and save results to `project/optimization_data/rl_data.json` along with generation traces in `step_map.pt` files.

Sources: [rl.py:51-71](), [multinode_rl.py:84-113]()

### Rollout Configuration Parameters

| Parameter | Purpose | Typical Range |
|-----------|---------|---------------|
| `rollout.num_task_per_step` | Tasks sampled per training iteration | `32-64` (single-node), `56-112` (multi-node) |
| `rollout.num_response_per_task` | Responses generated per task | `8-16` |
| `rollout.temperature` | Sampling temperature | `0.8-1.0` |
| `rollout.remasking_strategy` | Token unmasking strategy | `"low_confidence_static"`, `"low_confidence_dynamic"` |
| `rollout.max_gen_length` | Maximum generation length | `512-1600` |
| `rollout.batch_size` | Inference batch size | `2-4` |

Sources: [configs/rl_trado.yaml:32-44](), [configs/rl_dream.yaml:31-47](), [configs/rl_llada.yaml:32-44]()

## Pipeline Stage 2: Execute Phase

For code tasks (`dataset.data_type: "code"`), the execute phase runs generated code solutions and captures execution results for reward calculation.

```mermaid
graph TB
    A["rl.py execute()"] --> B["reward/rl_execute.py"]
    B --> C["Load rl_data.json"]
    C --> D["Extract code blocks"]
    D --> E["Parallel execution"]
    E --> F{Execution Result}
    F -->|"Success"| G["pass: True"]
    F -->|"Failure"| H["pass: False"]
    F -->|"Timeout"| I["pass: False"]
    
    G --> J["Update rl_data.json"]
    H --> J
    I --> J
    
    K["config.execute.num_chunk"] --> E
```

**Execute Phase for Code Tasks**

The execute phase only runs when `is_code_task` is `True`. Execution results are stored back into the rollout data JSON file, appending `"pass"` fields to each response entry.

Sources: [rl.py:102-111](), [rl.py:150-153](), [multinode_rl.py:116-133]()

## Pipeline Stage 3: Reward Phase

The reward phase calculates outcome rewards for each generated response based on task type. For math tasks, rewards are based on answer equivalence; for code tasks, rewards are based on execution success.

### Reward Calculation by Task Type

```mermaid
graph TB
    A["rl.py reward()"] --> B{is_code_task}
    B -->|True| C["reward/rl_code_reward.py"]
    B -->|False| D["reward/rl_reward.py"]
    
    C --> E["Check execution.pass field"]
    E --> F["Binary reward: 0 or 1"]
    
    D --> G["Extract boxed answers"]
    G --> H["is_equal() comparison"]
    H --> I["Binary reward: 0 or 1"]
    
    F --> J["Add rewards to rl_data.json"]
    I --> J
    
    J --> K["Compute advantages"]
    K --> L["Save optimization_data.json"]
```

**Reward Calculation Pipeline**

Rewards are binary (0 or 1) indicating whether the response correctly solves the task. The reward calculation script also computes advantages using reward statistics across the batch.

Sources: [rl.py:73-89](), [multinode_rl.py:148-164]()

### Process Reward Pipeline (Optional)

When `model.process_reward_model` is configured, the system uses fine-grained process rewards instead of outcome rewards. This pipeline divides responses into chunks, obtains LLM-based step evaluations, and assigns rewards at intermediate steps.

```mermaid
graph LR
    A["rl.py process_reward()"] --> B["reward/rl_process_divide_data.py"]
    B --> C["sample/llm_process_reward.py"]
    C --> D["reward/rl_process_reward.py"]
    
    E["Chunk responses"] --> B
    F["LLM evaluation"] --> C
    G["Compute step rewards"] --> D
    
    D --> H["optimization_data.json"]
```

**Process Reward Pipeline Flow**

Process rewards enable finer-grained credit assignment by evaluating intermediate reasoning steps. See [Process Reward RLHF](#5.5) for details.

Sources: [rl.py:92-100](), [rl.py:155-158](), [rl.py:169-172](), [multinode_rl.py:224-271]()

## Pipeline Stage 4: Train Phase

The train phase loads optimization data and updates the policy model (and optionally value model) using PPO-style objectives. Training scripts are model-specific and execute via `accelerate launch` with DeepSpeed configurations.

### Model-Specific Training Scripts

```mermaid
graph TB
    A["rl.py train()"] --> B{have_value_model}
    B -->|True| C["train(target='value')"]
    B -->|True| D["train(target='policy')"]
    B -->|False| E["train(target=None)"]
    
    C --> F{model_base}
    D --> F
    E --> F
    
    F -->|"sdar"| G["train/train_sdar_policy.py"]
    F -->|"sdar"| H["train/train_sdar_value.py"]
    F -->|"trado"| I["train/train_trado_policy.py"]
    F -->|"trado"| J["train/train_trado_value.py"]
    F -->|"dream"| K["train/rl_dream.py"]
    F -->|"llada"| L["train/rl_llada.py"]
    F -->|"mmada"| M["train/rl_mmada.py"]
    
    N["accelerate launch"] --> G
    N --> H
    N --> I
    N --> J
    N --> K
    N --> L
    N --> M
```

**Train Phase Model Routing**

Training scripts load data from `project/optimization_data/optimization_data.json`, perform gradient updates, and save checkpoints to `project/ckpt/optimized_name` every `save_every` steps.

Sources: [rl.py:114-148](), [rl.py:174-178](), [multinode_rl.py:167-217](), [multinode_rl.py:361-365]()

### Accelerate Launch Parameters

```mermaid
graph LR
    A["accelerate launch"] --> B["--num_machines"]
    A --> C["--machine_rank"]
    A --> D["--main_process_ip"]
    A --> E["--main_process_port"]
    A --> F["--config_file"]
    
    B --> G["config.experiment.num_node"]
    C --> H["0 (single) or node idx"]
    D --> I["127.0.0.1 or MLP_WORKER_0_HOST"]
    E --> J["8888 or MLP_WORKER_0_PORT"]
    F --> K["accelerate_configs/deepspeed_file"]
    
    K --> L["1_node_8_gpus_deepspeed_zero3.yaml"]
    K --> M["4_node_8_gpus_deepspeed_zero3.yaml"]
```

**Accelerate Configuration Parameters**

Single-node training uses `127.0.0.1` as the process IP, while multi-node training uses environment variables to coordinate across machines.

Sources: [rl.py:137-148](), [multinode_rl.py:167-217]()

## RL Training Methods

The framework implements three RL training methods that differ in how they construct training data from generated responses. The method is selected via `training.method` configuration parameter.

### TraceRL Method

TraceRL uses generation trajectories (stored in `step_map.pt` files) to construct training samples that respect the actual generation process. For block-attention models, each block generation step becomes a training sample. For full-attention models, a `shrink` parameter aggregates neighboring steps to reduce training cost.

**Key Configuration Parameters:**
- `training.method: "TraceRL"`
- `training.shrink: 8` (for full-attention models)
- `training.post_num: 0-4` (additional random samples per trajectory)

**Data Flow:**
1. Load `step_map.pt` containing mask positions at each generation step
2. For block models: directly use block-wise masks
3. For full models: aggregate every `shrink` steps into one training sample
4. Optionally add `post_num` random masking samples per trajectory

Sources: [configs/rl_trado.yaml:57-74](), [configs/rl_dream.yaml:60-70](), [configs/rl_llada.yaml:57-67](), [README.md:194]()

### Random Masking Method

Random masking generates training data by applying random mask patterns to complete responses, without using generation traces.

**Key Configuration Parameters:**
- `training.method: "random_masking"`
- `training.mask_times_per_sample: 35` (number of random masks per response)
- `training.lower_p: 0.1`, `training.upper_p: 0.9` (masking ratio range)

**Data Flow:**
1. Load complete response from `rl_data.json`
2. For each response, generate `mask_times_per_sample` random masks
3. Mask ratio uniformly sampled from `[lower_p, upper_p]`
4. Create training sample for each mask pattern

Sources: [configs/rl_trado.yaml:57-74](), [configs/rl_dream.yaml:60-70](), [README.md:197]()

### Coupled Method

Coupled RL extends random masking by creating complementary mask pairs for each random pattern.

**Key Configuration Parameters:**
- `training.method: "coupled"`
- `training.mask_times_per_sample: 35`
- `training.lower_p: 0.1`, `training.upper_p: 0.9`

**Data Flow:**
1. Generate random mask pattern
2. Create first training sample with mask pattern
3. Create second training sample with inverted mask pattern (~mask)
4. This doubles the effective training samples per response

Sources: [configs/rl_trado.yaml:57-74](), [README.md:200]()

### Method Comparison

| Method | Uses Traces | Samples per Response | Best For |
|--------|-------------|---------------------|----------|
| TraceRL | Yes | Varies by trajectory | Block models, stable optimization |
| Random Masking | No | `mask_times_per_sample` | Baseline comparison |
| Coupled | No | `2 × mask_times_per_sample` | Data efficiency |

Sources: [README.md:192-200]()

## Orchestration Scripts

The RL pipeline is orchestrated by two main scripts that manage the iteration cycle and coordinate distributed execution.

### rl.py - Single-Node Orchestration

The `rl.py` script manages RL training on a single machine by sequentially calling pipeline stage functions.

```mermaid
sequenceDiagram
    participant Config as "get_config()"
    participant Main as "rl.py main"
    participant Sample as "sample()"
    participant Execute as "execute()"
    participant Reward as "reward()"
    participant Train as "train()"
    
    Config->>Main: Load config
    Main->>Main: Setup project directory
    loop for i in range(current_epoch, total_step+1)
        Main->>Sample: Generate responses
        alt is_code_task
            Main->>Execute: Run code validation
        end
        alt is_process_reward
            Main->>Main: process_reward()
        else
            Main->>Reward: Calculate rewards
        end
        alt have_value_model
            Main->>Train: train(target='value')
            Main->>Train: train(target='policy')
        else
            Main->>Train: train(target=None)
        end
        alt i % eval_every == 0
            Main->>Main: Evaluation pipeline
        end
    end
```

**Single-Node RL Orchestration Flow**

Each stage function uses `subprocess.run()` to execute Python scripts in the appropriate subdirectories (`sample/`, `reward/`, `train/`).

Sources: [rl.py:1-214]()

### multinode_rl.py - Multi-Node Orchestration

The `multinode_rl.py` script extends single-node orchestration with distributed execution capabilities using SSH to coordinate worker nodes.

```mermaid
graph TB
    A["multinode_rl.py"] --> B["init_hosts()"]
    B --> C["SSH to each worker"]
    C --> D["Initialize environment"]
    
    A --> E["Main Loop"]
    E --> F["sample()"]
    F --> G["run_local_async()"]
    F --> H["run_remote_async()"]
    
    G --> I["Node 0 execution"]
    H --> J["Worker node execution"]
    
    I --> K["Wait for all nodes"]
    J --> K
    
    K --> L["aggregate()"]
    L --> M["reward()"]
    M --> N["train()"]
    
    N --> O["Distributed DeepSpeed training"]
    O --> E
    
    P["MLP_WORKER_0_HOST"] --> B
    Q["MLP_WORKER_1-N_HOST"] --> B
```

**Multi-Node Orchestration Architecture**

Multi-node execution partitions data across nodes using `experiment.node_index` parameter. The main node (index 0) aggregates results after parallel sampling and execution phases.

Sources: [multinode_rl.py:1-400]()

### Key Orchestration Functions

| Function | Script | Purpose |
|----------|--------|---------|
| `get_config()` | `rl.py`, `multinode_rl.py` | Load YAML configuration using OmegaConf |
| `sample()` | `rl.py:51-71`, `multinode_rl.py:84-113` | Launch rollout scripts |
| `execute()` | `rl.py:102-111`, `multinode_rl.py:116-133` | Execute code validation |
| `reward()` | `rl.py:73-89`, `multinode_rl.py:148-164` | Calculate outcome rewards |
| `train()` | `rl.py:114-148`, `multinode_rl.py:167-217` | Launch training scripts |
| `aggregate()` | `multinode_rl.py:136-145` | Merge data from worker nodes |
| `run_remote_async()` | `multinode_rl.py:17-19` | Execute SSH commands asynchronously |

Sources: [rl.py:7-11](), [rl.py:26-148](), [multinode_rl.py:22-25](), [multinode_rl.py:66-217]()

## Training Configuration Parameters

### Core Training Parameters

| Parameter | Purpose | Default Range |
|-----------|---------|---------------|
| `training.method` | RL algorithm selection | `"TraceRL"`, `"random_masking"`, `"coupled"` |
| `training.eps` | PPO clip parameter | `0.20` |
| `training.beta` | KL penalty coefficient | `0.01` |
| `training.block_size` | Diffusion block size | `4` |
| `training.max_grad_norm` | Gradient clipping | `1.0` |
| `training.use_kl_estimator_k3` | Enhanced KL estimation | `True` |

### Rollout Configuration

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `rollout.num_task_per_step` | Tasks per training step | `64` |
| `rollout.num_response_per_task` | Responses per task | `16` |
| `rollout.remasking_strategy` | Confidence-based remasking | `"low_confidence_dynamic"` |
| `rollout.dynamic_threshold` | Confidence threshold | `0.9` |

Sources: [configs/rl_sdar.yaml:51-70](), [configs/rl_sdar_with_value.yaml:53-72]()

## Implementation Classes and Functions

### Key Training Components

```mermaid
classDiagram
    class TrainDataset {
        +extended_input_ids: Tensor
        +p_mask: Tensor
        +tok_idx_ext: Tensor
        +labels: Tensor
        +reward: List
        +logp_old_tok: Tensor
        +__getitem__(idx)
    }
    
    class SDARForCausalLM {
        +from_pretrained()
        +forward()
        +gradient_checkpointing_enable()
    }
    
    class UniversalPrompting {
        +max_prompt_len: int
        +max_gen_length: int
        +process()
    }
    
    TrainDataset --> SDARForCausalLM: "uses for forward pass"
    UniversalPrompting --> TrainDataset: "prepares data for"
```

**Core Training Classes**

### Function Call Flow

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Config as "get_config()"
    participant Data as "collect_training_data()"
    participant Compute as "compute_logp_old_tok_parallel()"
    participant Forward as "forward_process()"
    participant Save as "save_checkpoint()"
    
    Main->>Config: Load configuration
    Main->>Data: Process training data
    Data->>Data: one_round_vectorized()
    Main->>Compute: Calculate old log probs
    Main->>Forward: Training loop
    Forward->>Forward: PPO loss calculation
    Main->>Save: Checkpoint model
```

**Training Function Execution Flow**

Sources: [train/rl_sdar.py:53-76](), [train/rl_sdar.py:579-606](), [train/rl_sdar.py:629-667](), [train/rl_sdar.py:842-916]()

---

# Page: Multi-node Training

# Multi-node Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/readme.md](configs/readme.md)
- [eval.py](eval.py)
- [eval_v.py](eval_v.py)
- [multinode_eval.py](multinode_eval.py)
- [multinode_eval_v.py](multinode_eval_v.py)
- [multinode_rl.py](multinode_rl.py)
- [multinode_rl_v.py](multinode_rl_v.py)
- [rl.py](rl.py)
- [rl_v.py](rl_v.py)

</details>



This document describes the multi-node distributed training infrastructure in the dLLM-RL framework. It covers SSH-based coordination, node initialization, data partitioning across worker hosts, and the distributed execution patterns for sampling, reward calculation, and training phases.

For single-node training details, see [Reinforcement Learning Training](#5.2). For the underlying training algorithms (policy/value models), see [Policy & Value Model Training](#5.4). For process reward RLHF specifics, see [Process Reward RLHF](#5.5).

## Multi-node Architecture Overview

The framework supports scaling from 1 to 16 nodes (8 GPUs each) using a master-worker coordination pattern. The main node (identified by `MLP_ROLE_INDEX=0`) orchestrates all operations across worker nodes via SSH.

**Multi-node Coordination Architecture**

```mermaid
graph TB
    MainNode["Main Node<br/>MLP_ROLE_INDEX=0<br/>MLP_WORKER_0_HOST"]
    
    Worker1["Worker Node 1<br/>MLP_WORKER_1_HOST"]
    Worker2["Worker Node 2<br/>MLP_WORKER_2_HOST"]
    WorkerN["Worker Node N<br/>MLP_WORKER_N_HOST"]
    
    InitBash["make_init_bash()<br/>Environment Setup<br/>HTTP_PROXY, HF_HOME, envs_dir"]
    
    subgraph "SSH Coordination Functions"
        RunLocal["run_local()<br/>run_local_async()<br/>Local execution on main node"]
        RunRemote["run_remote()<br/>run_remote_async()<br/>SSH to worker nodes"]
    end
    
    subgraph "Distributed Operations"
        Sample["sample()<br/>Data partitioning by node_index<br/>Parallel generation"]
        Execute["execute()<br/>Parallel code validation<br/>Per-node chunks"]
        Aggregate["aggregate()<br/>Main node collects results<br/>rl_aggregate_data.py"]
        Reward["reward()<br/>Main node calculates rewards<br/>Unified processing"]
        Train["train()<br/>Accelerate multi-node launch<br/>DeepSpeed coordination"]
    end
    
    MainNode --> InitBash
    Worker1 --> InitBash
    Worker2 --> InitBash
    WorkerN --> InitBash
    
    InitBash --> RunLocal
    InitBash --> RunRemote
    
    MainNode --> RunLocal
    MainNode --> RunRemote
    
    RunRemote --> Worker1
    RunRemote --> Worker2
    RunRemote --> WorkerN
    
    RunLocal --> Sample
    RunRemote --> Sample
    RunLocal --> Execute
    RunRemote --> Execute
    RunLocal --> Aggregate
    RunLocal --> Reward
    RunLocal --> Train
    RunRemote --> Train
```

Sources: [multinode_rl.py:1-400](), [multinode_eval.py:1-198]()

### Environment Variables

The framework uses environment variables to identify and coordinate worker nodes:

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `MLP_ROLE_INDEX` | Identifies main node (0) vs workers | `0`, `1`, `2`, ... |
| `MLP_WORKER_NUM` | Total number of nodes | `4`, `8`, `16` |
| `MLP_WORKER_0_HOST` | Main node hostname/IP | `192.168.1.100` |
| `MLP_WORKER_0_PORT` | Main node port for accelerate | `8888`, `29500` |
| `MLP_WORKER_{i}_HOST` | Worker node i hostname/IP | `192.168.1.101` |

**Node Role Check Pattern**

```bash
if [[ ${MLP_ROLE_INDEX:-0} -eq 0 ]]; then   
    python multinode_rl.py config=configs/CONFIG.yaml
else
    exec tail -f /dev/null
fi
```

Sources: [configs/readme.md:69-75](), [multinode_rl.py:292]()

## Node Initialization

Before executing distributed operations, each worker node must be initialized with the correct environment settings. This is handled by the `make_init_bash()` function.

**Node Initialization Flow**

```mermaid
graph LR
    ConfigLoad["Load Configuration<br/>cfg.system"]
    
    subgraph "make_init_bash()"
        ExtractVars["Extract Variables<br/>HTTP_PROXY, HTTPS_PROXY<br/>HF_HOME, envs_dir"]
        BuildScript["Build Bash Script<br/>Export to .bashrc<br/>Configure conda"]
    end
    
    InitBash["INIT_BASH<br/>Shell script string"]
    
    subgraph "init_hosts()"
        IterateHosts["For each worker_host"]
        InitNode["init_node(host)<br/>run_remote(host, INIT_BASH)"]
    end
    
    Sleep["time.sleep(10)<br/>Allow initialization"]
    
    ConfigLoad --> ExtractVars
    ExtractVars --> BuildScript
    BuildScript --> InitBash
    InitBash --> IterateHosts
    IterateHosts --> InitNode
    InitNode --> Sleep
```

Sources: [multinode_rl.py:33-58](), [multinode_rl.py:69-74](), [multinode_rl.py:303-306]()

### Initialization Script Components

The `make_init_bash()` function constructs a shell script that:

1. **Sets HTTP/HTTPS proxies** (if configured):
   ```bash
   echo 'export HTTP_PROXY=http://proxy.example.com:8080' >> ~/.bashrc
   echo 'export HTTPS_PROXY=http://proxy.example.com:8080' >> ~/.bashrc
   ```

2. **Sets HuggingFace cache directory** (if configured):
   ```bash
   echo 'export HF_HOME=/path/to/hf_cache' >> ~/.bashrc
   ```

3. **Configures conda environment directories** (if configured):
   ```bash
   conda config --append envs_dirs /shared/conda/envs || true
   ```

4. **Sources .bashrc in bash_profile**:
   ```bash
   echo 'source ~/.bashrc' >> ~/.bash_profile
   ```

Sources: [multinode_rl.py:33-58](), [multinode_eval.py:36-60]()

### Initialization Timing

The framework includes deliberate delays to ensure proper initialization:

```python
# Initial delay before initialization
time.sleep(30)

# Initialize all worker nodes
init_hosts(worker_hosts)

# Allow time for environment setup
time.sleep(10)
```

Sources: [multinode_rl.py:300-306](), [multinode_eval.py:170-176]()

## Distributed Pipeline Execution

Each phase of the RL pipeline can execute across multiple nodes with appropriate data partitioning and coordination.

**Distributed RL Pipeline Stages**

```mermaid
graph TB
    subgraph "Phase 1: Sample"
        SampleMain["Main Node<br/>node_index=0<br/>run_local_async()"]
        SampleW1["Worker 1<br/>node_index=1<br/>run_remote_async()"]
        SampleW2["Worker 2<br/>node_index=2<br/>run_remote_async()"]
        
        SampleScript["Model-specific rollout script<br/>dream_rl_rollout.py<br/>trado_rl_rollout.py<br/>sdar_rl_rollout.py<br/>llada_rl_rollout.py"]
        
        SampleMain --> SampleScript
        SampleW1 --> SampleScript
        SampleW2 --> SampleScript
    end
    
    subgraph "Phase 2: Execute (Code Tasks Only)"
        ExecMain["Main Node<br/>node_index=0"]
        ExecW1["Worker 1<br/>node_index=1"]
        ExecW2["Worker 2<br/>node_index=2"]
        
        ExecScript["rl_execute.py<br/>Parallel code validation"]
        
        ExecMain --> ExecScript
        ExecW1 --> ExecScript
        ExecW2 --> ExecScript
    end
    
    subgraph "Phase 3: Aggregate"
        AggMain["Main Node Only<br/>run_local()"]
        AggScript["rl_aggregate_data.py<br/>Collect all node outputs<br/>Merge into unified dataset"]
        
        AggMain --> AggScript
    end
    
    subgraph "Phase 4: Reward"
        RwdMain["Main Node Only<br/>run_local()"]
        RwdScript["rl_reward.py<br/>or rl_code_reward.py<br/>Calculate rewards on merged data"]
        
        RwdMain --> RwdScript
    end
    
    subgraph "Phase 5: Train"
        TrainMain["Main Node<br/>machine_rank=0<br/>run_local_async()"]
        TrainW1["Worker 1<br/>machine_rank=1<br/>run_remote_async()"]
        TrainW2["Worker 2<br/>machine_rank=2<br/>run_remote_async()"]
        
        AccelLaunch["accelerate launch<br/>--num_machines N<br/>--machine_rank idx<br/>--main_process_ip MLP_WORKER_0_HOST<br/>--main_process_port MLP_WORKER_0_PORT"]
        
        TrainScript["train_*_policy.py<br/>or train_*_value.py<br/>DeepSpeed distributed training"]
        
        TrainMain --> AccelLaunch
        TrainW1 --> AccelLaunch
        TrainW2 --> AccelLaunch
        AccelLaunch --> TrainScript
    end
    
    SampleScript --> ExecScript
    ExecScript --> AggScript
    AggScript --> RwdScript
    RwdScript --> TrainScript
```

Sources: [multinode_rl.py:84-218](), [multinode_rl.py:347-399]()

### Sample Phase

The sample phase distributes generation workload across all nodes using the `node_index` parameter for data partitioning.

```python
def sample(worker_hosts, epoch, cfg, type, model_base, 
           block_size=None, top_k=None, remasking_strategy=None):
    project = cfg.experiment.project
    procs = []
    
    # Determine rollout script based on model
    if model_base == "dream":
        script_name = "dream_rl_rollout.py"
    elif model_base == "llada" or model_base == "mmada":
        script_name = "llada_rl_rollout.py"
    elif model_base == "sdar":
        script_name = "sdar_rl_rollout.py"
    elif model_base == "trado":
        script_name = "trado_rl_rollout.py"
    
    # Launch on all nodes in parallel
    for idx, host in enumerate(worker_hosts):
        body = (
            f"cd {BASE_DIR}/sample && "
            f"python {script_name} "
            f"config=../configs/{project}.yaml "
            f"experiment.current_epoch={epoch} "
            f"experiment.function={type} "
            f"evaluation.top_k={top_k} "
            f"evaluation.remasking_strategy={remasking_strategy} "
            f"evaluation.block_size={block_size} "
            f"experiment.node_index={idx}"  # Data partitioning key
        )
        full_cmd = env_prefix() + body
        if idx == 0:
            procs.append(run_local_async(full_cmd))
        else:
            procs.append(run_remote_async(host, full_cmd))
    
    # Wait for all nodes to complete
    for p in procs:
        p.wait()
```

Sources: [multinode_rl.py:84-114]()

### Execute Phase

For code tasks, the execute phase validates generated code in parallel across nodes.

```python
def execute(worker_hosts, epoch, cfg, type):
    project = cfg.experiment.project
    procs = []
    
    for idx, host in enumerate(worker_hosts):
        full_cmd = env_prefix() + (
            f"cd {BASE_DIR}/reward && "
            f"python rl_execute.py "
            f"config=../configs/{project}.yaml "
            f"experiment.function={type} "
            f"experiment.current_epoch={epoch} "
            f"experiment.node_index={idx}"  # Chunk processing
        )
        if idx == 0:
            procs.append(run_local_async(full_cmd))
        else:
            procs.append(run_remote_async(host, full_cmd))
    
    for p in procs:
        p.wait()
```

Sources: [multinode_rl.py:116-134]()

### Aggregate Phase

The aggregate phase runs only on the main node to collect and merge outputs from all workers.

```python
def aggregate(epoch, cfg, type):
    project = cfg.experiment.project
    full_cmd = env_prefix() + (
        f"cd {BASE_DIR}/reward && "
        f"python rl_aggregate_data.py "  # Collects from all nodes
        f"config=../configs/{project}.yaml "
        f"experiment.function={type} "
        f"experiment.current_epoch={epoch}"
    )
    run_local(full_cmd)  # Main node only
```

Sources: [multinode_rl.py:136-145]()

### Reward Phase

Reward calculation runs on the main node after aggregation.

```python
def reward(epoch, cfg, type, is_code_task, 
           block_size=None, top_k=None, remasking_strategy=None):
    project = cfg.experiment.project
    
    if is_code_task:
        script_name = "rl_code_reward.py"
    else:
        script_name = "rl_reward.py"
    
    full_cmd = env_prefix() + (
        f"cd {BASE_DIR}/reward && "
        f"python {script_name} "
        f"config=../configs/{project}.yaml "
        f"experiment.function={type} "
        f"evaluation.block_size={block_size} "
        f"evaluation.top_k={top_k} "
        f"evaluation.remasking_strategy={remasking_strategy} "
        f"experiment.current_epoch={epoch}"
    )
    run_local(full_cmd)  # Main node only
```

Sources: [multinode_rl.py:148-164]()

### Train Phase

Training uses Hugging Face Accelerate's multi-node launch mechanism with DeepSpeed coordination.

```python
def train(worker_hosts, epoch, cfg, model_base, target=None):
    project = cfg.experiment.project
    ds_file = cfg.experiment.deepspeed_file
    num_nodes = len(worker_hosts)
    master_ip = os.environ["MLP_WORKER_0_HOST"]
    master_port = os.environ["MLP_WORKER_0_PORT"]
    
    # Determine training script
    if target is None:
        # Direct RL without value model
        script_name = f"rl_{model_base}.py"
    elif target == "policy":
        script_name = f"train_{model_base}_policy.py"
    elif target == "value":
        script_name = f"train_{model_base}_value.py"
    
    procs = []
    for idx, host in enumerate(worker_hosts):
        body = (
            f"cd {BASE_DIR} && "
            "export DS_SKIP_CUDA_CHECK=1 && "
            "accelerate launch "
            f"--num_machines {num_nodes} "
            f"--machine_rank {idx} "
            f"--main_process_ip {master_ip} "
            f"--main_process_port {master_port} "
            f"--config_file accelerate_configs/{ds_file}.yaml "
            f"train/{script_name} "
            f"config=configs/{project}.yaml "
            f"experiment.current_epoch={epoch}"
        )
        full_cmd = env_prefix() + body
        if idx == 0:
            procs.append(run_local_async(full_cmd))
        else:
            procs.append(run_remote_async(host, full_cmd))
        print(f"[DISPATCH] train node {idx} → {host}")
    
    for p in procs:
        p.wait()
    print("All train nodes finished.")
```

Sources: [multinode_rl.py:167-218]()

## SSH Command Execution Patterns

The framework provides four execution patterns for coordinating operations across nodes.

**SSH Execution Functions**

```mermaid
graph TB
    subgraph "Local Execution"
        RunLocal["run_local(cmd, check=True)<br/>subprocess.run()<br/>Synchronous, waits for completion"]
        RunLocalAsync["run_local_async(cmd)<br/>subprocess.Popen()<br/>Asynchronous, returns immediately"]
    end
    
    subgraph "Remote Execution"
        RunRemote["run_remote(host, cmd, check=True)<br/>SSH subprocess.run()<br/>Synchronous via SSH"]
        RunRemoteAsync["run_remote_async(host, cmd)<br/>SSH subprocess.Popen()<br/>Asynchronous via SSH"]
    end
    
    BashShell["bash -lc<br/>Login shell<br/>Sources .bashrc"]
    SSHCmd["ssh root@host<br/>Remote connection<br/>Execute on worker"]
    
    RunLocal --> BashShell
    RunLocalAsync --> BashShell
    RunRemote --> SSHCmd
    RunRemoteAsync --> SSHCmd
    SSHCmd --> BashShell
```

Sources: [multinode_rl.py:7-19](), [multinode_eval.py:11-23]()

### Function Implementations

**Local Synchronous Execution**
```python
def run_local(cmd: str, check: bool = True) -> None:
    subprocess.run(f"bash -lc {shlex.quote(cmd)}", shell=True, check=check)
```

**Local Asynchronous Execution**
```python
def run_local_async(cmd: str) -> subprocess.Popen:
    return subprocess.Popen(f"bash -lc {shlex.quote(cmd)}", shell=True)
```

**Remote Synchronous Execution**
```python
def run_remote(host: str, cmd: str, check: bool = True) -> None:
    ssh_cmd = f'ssh root@{host} "bash -lc {shlex.quote(cmd)}"'
    subprocess.run(ssh_cmd, shell=True, check=check)
```

**Remote Asynchronous Execution**
```python
def run_remote_async(host: str, cmd: str) -> subprocess.Popen:
    ssh_cmd = f'ssh root@{host} "bash -lc {shlex.quote(cmd)}"'
    return subprocess.Popen(ssh_cmd, shell=True)
```

Sources: [multinode_rl.py:7-19]()

### Environment Prefix Pattern

All commands are prefixed with environment activation to ensure correct conda environment:

```python
def env_prefix() -> str:
    return (
        "source ~/.bashrc && "
        f"source activate {env_name} && "
    )
```

Usage:
```python
full_cmd = env_prefix() + body
run_local(full_cmd)
```

Sources: [multinode_rl.py:77-81]()

## Process Reward Multi-node Pipeline

For process reward RLHF, the pipeline includes additional distributed steps for fine-grained reward calculation.

**Process Reward Distributed Flow**

```mermaid
graph TB
    Divide["Step A: Preprocess<br/>rl_process_divide_data.py<br/>Main node only<br/>Split data for parallel processing"]
    
    subgraph "Step B: Parallel LLM Rewarding"
        LLMMain["Main Node<br/>llm_process_reward.py<br/>node_index=0"]
        LLMW1["Worker 1<br/>llm_process_reward.py<br/>node_index=1"]
        LLMW2["Worker 2<br/>llm_process_reward.py<br/>node_index=2"]
    end
    
    Agg["Step C: Aggregation<br/>aggregate(epoch, cfg, 'train')<br/>Main node collects all results"]
    
    Final["Step D: Final Processing<br/>rl_process_reward.py<br/>Main node computes final rewards"]
    
    Divide --> LLMMain
    Divide --> LLMW1
    Divide --> LLMW2
    
    LLMMain --> Agg
    LLMW1 --> Agg
    LLMW2 --> Agg
    
    Agg --> Final
```

Sources: [multinode_rl.py:224-272]()

### Process Reward Implementation

```python
def process_reward(worker_hosts, epoch, cfg):
    project = cfg.experiment.project

    # Step A: Main node preprocessing
    cmd_div = (
        env_prefix() +
        f"cd {BASE_DIR}/reward && "
        f"python rl_process_divide_data.py "
        f"config=../configs/{project}.yaml "
        f"experiment.current_epoch={epoch}"
    )
    run_local(cmd_div)
    print("[OK] rl_process_divide_data.py (node0) done.")

    # Step B: Parallel LLM rewarding across all nodes
    procs = []
    for idx, host in enumerate(worker_hosts):
        cmd_llm = (
            env_prefix() +
            f"cd {BASE_DIR}/sample && "
            f"python llm_process_reward.py "
            f"config=../configs/{project}.yaml "
            f"experiment.current_epoch={epoch} "
            f"experiment.node_index={idx}"
        )
        if idx == 0:
            procs.append(run_local_async(cmd_llm))
        else:
            procs.append(run_remote_async(host, cmd_llm))
        print(f"[DISPATCH] llm_process_reward node {idx} → {host}")
    for p in procs:
        p.wait()
    print("[OK] llm_process_reward.py (all nodes) done.")

    # Step C: Aggregation
    aggregate(epoch, cfg, "train")
    print("[OK] aggregation done.")

    # Step D: Final processing
    cmd_fin = (
        env_prefix() +
        f"cd {BASE_DIR}/reward && "
        f"python rl_process_reward.py "
        f"config=../configs/{project}.yaml "
        f"experiment.current_epoch={epoch}"
    )
    run_local(cmd_fin)
    print("[OK] rl_process_reward.py (node0) done.")
```

Sources: [multinode_rl.py:224-272]()

## Configuration Requirements

### System Configuration Parameters

The configuration file must include system settings for multi-node operation:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `system.base_dir` | Base directory on all nodes | `/home/user/dLLM-RL` |
| `system.env_name` | Conda environment name | `dllm` |
| `system.HTTP_PROXY` | HTTP proxy for downloads (optional) | `http://proxy:8080` |
| `system.HF_HOME` | HuggingFace cache directory (optional) | `/shared/hf_cache` |
| `system.envs_dir` | Conda environments directory (optional) | `/shared/conda/envs` |
| `experiment.num_node` | Number of nodes | `4`, `8`, `16` |
| `experiment.deepspeed_file` | DeepSpeed config name | `4_node_8_gpus_deepspeed_zero3` |

Sources: [multinode_rl.py:285-292](), [configs/readme.md:1-319]()

### Example Configuration Snippet

```yaml
system:
  base_dir: /home/user/dLLM-RL
  env_name: dllm
  HTTP_PROXY: http://proxy.example.com:8080
  HF_HOME: /shared/hf_cache
  envs_dir: /shared/conda/envs

experiment:
  num_node: 4
  deepspeed_file: 4_node_8_gpus_deepspeed_zero3
  project: my_experiment
  current_epoch: 1
  total_step: 100
```

Sources: [configs/readme.md:1-319]()

## Multi-node Evaluation

Evaluation can also be distributed across nodes for faster inference on large benchmarks.

### Multi-node Evaluation Flow

```python
# Configuration and initialization
cfg = get_config()
num_node = cfg.experiment.num_node
worker_hosts = [os.environ[f"MLP_WORKER_{i}_HOST"] for i in range(num_node)]

time.sleep(30)
init_hosts(worker_hosts)
time.sleep(10)

os.makedirs(f"{project}/results", exist_ok=True)

# Distributed sampling
sample(worker_hosts, cfg)

# Code execution (if needed)
if eval_type == "code":
    execute(worker_hosts, cfg)

# Aggregate results
aggregate(cfg)

# Calculate rewards/metrics
reward(cfg)
```

Sources: [multinode_eval.py:161-188]()

## Usage Examples

### Multi-node RL Training

**Configuration file**: `configs/multinode_rl_trado.yaml`

```bash
if [[ ${MLP_ROLE_INDEX:-0} -eq 0 ]]; then   
    python multinode_rl.py config=configs/multinode_rl_trado.yaml
else
    exec tail -f /dev/null
fi
```

Sources: [configs/readme.md:112-120]()

### Multi-node Evaluation

**Configuration file**: `configs/trado_multinode_eval.yaml`

```bash
if [[ ${MLP_ROLE_INDEX:-0} -eq 0 ]]; then   
    python multinode_eval.py config=configs/trado_multinode_eval.yaml
else
    exec tail -f /dev/null
fi
```

Sources: [configs/readme.md:69-75]()

### Multi-node SFT Training

**Configuration file**: `configs/sft_lladav.yaml`

```bash
accelerate launch \
  --num_machines $MLP_WORKER_NUM \
  --machine_rank $MLP_ROLE_INDEX \
  --main_process_ip $MLP_WORKER_0_HOST \
  --main_process_port $MLP_WORKER_0_PORT \
  --config_file accelerate_configs/4_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_lladav.py \
  config=configs/sft_lladav.yaml
```

Sources: [configs/readme.md:277-286]()

## Multimodal Multi-node Training

For multimodal models (LLaDA-V, MMaDA-V), the framework supports dual-environment execution where process rewards may use a separate vLLM environment.

### Multimodal-specific Configuration

```yaml
system:
  env_name: dllm           # Main training environment
  reward_env_name: vllm    # Separate environment for vLLM-based rewards
```

### Multimodal Process Reward Flow

```python
def process_reward(worker_hosts, epoch, cfg):
    # Step A: Preprocess in main environment
    cmd_div = (
        env_prefix(env_name) +  # Main environment
        f"cd {BASE_DIR}/reward && "
        f"python rl_vprocess_divide_data.py "
        f"config=../configs/{project}.yaml "
        f"experiment.current_epoch={epoch}"
    )
    run_local(cmd_div)

    # Step B: VLM rewarding in vLLM environment
    procs = []
    for idx, host in enumerate(worker_hosts):
        cmd_llm = (
            env_prefix(reward_env_name) +  # vLLM environment
            f"cd {BASE_DIR}/sample && "
            f"python vlm_process_reward.py "
            f"config=../configs/{project}.yaml "
            f"experiment.current_epoch={epoch} "
            f"experiment.node_index={idx}"
        )
        # ... launch across nodes
    
    # Step C: Aggregate results
    aggregate(epoch, cfg, "train")
    
    # Step D: Final processing in vLLM environment
    cmd_fin = (
        env_prefix(reward_env_name) +  # vLLM environment
        f"cd {BASE_DIR}/reward && "
        f"python rl_vprocess_reward.py "
        f"config=../configs/{project}.yaml "
        f"experiment.current_epoch={epoch}"
    )
    run_local(cmd_fin)
```

Sources: [multinode_rl_v.py:251-298]()

## Scaling Patterns

The framework maintains consistent effective batch sizes when scaling by adjusting gradient accumulation:

| Nodes | GPUs | Gradient Accumulation | Effective Batch Size |
|-------|------|----------------------|---------------------|
| 1 | 8 | 128 | 1024 |
| 2 | 16 | 64 | 1024 |
| 4 | 32 | 32 | 1024 |
| 8 | 64 | 16 | 1024 |
| 16 | 128 | 8 | 1024 |

The workload (tasks and responses per step) typically doubles when moving from 1 to 4 nodes, compensating for reduced gradient accumulation steps.

Sources: [configs/readme.md:300-313]()

---

# Page: Policy & Value Model Training

# Policy & Value Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/multinode_rl_dream.yaml](configs/multinode_rl_dream.yaml)
- [configs/multinode_rl_llada.yaml](configs/multinode_rl_llada.yaml)
- [configs/rl_dream.yaml](configs/rl_dream.yaml)
- [configs/rl_llada.yaml](configs/rl_llada.yaml)
- [train/train_trado_policy.py](train/train_trado_policy.py)
- [train/train_trado_value.py](train/train_trado_value.py)

</details>



This page documents the actor-critic training architecture used in the dLLM-RL framework, which trains separate policy and value models using PPO-style optimization with Generalized Advantage Estimation (GAE). This training phase follows the rollout and reward computation phases in the RL pipeline. For information about the overall RL pipeline orchestration, see [Reinforcement Learning Training](#5.2). For process reward-based training with fine-grained step-level signals, see [Process Reward RLHF](#5.5).

## Purpose and Scope

The policy and value model training system implements a two-model actor-critic architecture where:
- The **policy model** learns to generate improved responses based on advantage signals
- The **value model** learns to predict expected returns for stabilizing training

Both models are trained on data generated during the rollout phase, using rewards calculated by the reward system. The training employs clipped surrogate objectives to prevent large policy updates and uses separate learning rates for policy and value optimization.

## Actor-Critic Architecture

The framework implements a dual-model training strategy where policy and value models are trained independently but share the same preprocessed data structure. The value model is trained first to compute advantages, which are then used by the policy model.

```mermaid
graph TB
    subgraph "Data Preparation"
        JSON["rl_data.json<br/>(prompt, response, reward, step_map)"]
        PREP["collect_training_data()<br/>Fragment sequences by step"]
        TENSORS["*.pt tensors<br/>(extended_input_ids, p_mask, tok_idx_ext, labels)"]
    end
    
    subgraph "Value Model Training"
        VALUE_MODEL["Value Model<br/>SDARForCausalLM + value_head"]
        INFER_V["compute_old_value_parallel()<br/>Predict V(s) for all positions"]
        GAE["compute_returns_and_advantages_from_fragments()<br/>GAE with gamma, lambda"]
        VALUE_LOSS["Clipped Value Loss<br/>max(unclipped, clipped)"]
        VALUE_OPT["AdamW Optimizer<br/>value_learning_rate"]
    end
    
    subgraph "Policy Model Training"
        POLICY_MODEL["Policy Model<br/>SDARForCausalLM"]
        INFER_P["compute_logp_old_tok_parallel()<br/>Compute log π_old(a|s)"]
        POLICY_LOSS["PPO Clipped Surrogate Loss<br/>min(ratio*A, clip(ratio)*A)"]
        KL_LOSS["KL Penalty<br/>beta * KL(π_new || π_old)"]
        POLICY_OPT["AdamW Optimizer<br/>policy_learning_rate"]
    end
    
    subgraph "Configuration Parameters"
        LR["Dual Learning Rates<br/>policy_learning_rate: 1e-6<br/>value_learning_rate: 1e-6"]
        GAMMA_LAM["GAE Parameters<br/>gamma: discount factor<br/>lambda: GAE parameter"]
        EPS["Clipping<br/>eps: 0.20"]
        BETA["KL Coefficient<br/>beta: 0.01"]
    end
    
    JSON --> PREP
    PREP --> TENSORS
    
    TENSORS --> VALUE_MODEL
    VALUE_MODEL --> INFER_V
    INFER_V --> GAE
    GAE --> VALUE_LOSS
    VALUE_LOSS --> VALUE_OPT
    VALUE_OPT --> VALUE_MODEL
    
    TENSORS --> POLICY_MODEL
    GAE --> INFER_P
    POLICY_MODEL --> INFER_P
    INFER_P --> POLICY_LOSS
    POLICY_LOSS --> KL_LOSS
    KL_LOSS --> POLICY_OPT
    POLICY_OPT --> POLICY_MODEL
    
    LR --> VALUE_OPT
    LR --> POLICY_OPT
    GAMMA_LAM --> GAE
    EPS --> VALUE_LOSS
    EPS --> POLICY_LOSS
    BETA --> KL_LOSS
```

**Sources:** [train/train_trado_value.py:105-243](), [train/train_trado_policy.py:79-215](), [configs/multinode_rl_llada.yaml:82-99]()

## Training Data Structure

Both policy and value training operate on the same preprocessed tensor data generated by the value training script. The data is structured to support block-based TraceRL training with step-level masking.

### TrainDataset Classes

```mermaid
graph LR
    subgraph "Value TrainDataset"
        V_FIELDS["extended_input_ids: (N, L_ext)<br/>p_mask: (N, L) bool<br/>tok_idx_ext: (N, L)<br/>labels: (N, L)<br/>Return: (N, L)<br/>old_values: (N, L)<br/>adv: (N, L)"]
        V_META["seq_ids: (N,)<br/>step_map_all: (B, L1)<br/>resp_input_ids_all: (B, L1)<br/>per_seq_reward: (B,)<br/>per_token_reward_all: (B, L1)"]
    end
    
    subgraph "Policy TrainDataset"
        P_FIELDS["extended_input_ids: (N, L_ext)<br/>p_mask: (N, L) bool<br/>tok_idx_ext: (N, L)<br/>labels: (N, L)<br/>adv: (N, L)<br/>logp_old_tok: (N, L)"]
    end
    
    V_FIELDS --> V_META
    V_META --> P_FIELDS
```

**Key Data Structures:**

| Tensor | Shape | Description |
|--------|-------|-------------|
| `extended_input_ids` | (N, L0+2*L1) | Input tokens: [prompt, response, masked_response] |
| `p_mask` | (N, L0+L1) | Boolean mask indicating trainable positions in this fragment |
| `tok_idx_ext` | (N, L0+2*L1) | Position indices for attention computation |
| `labels` | (N, L0+L1) | Target tokens for loss computation |
| `Return` | (N, L0+L1) | Expected returns R_j for value training |
| `adv` | (N, L0+L1) | Advantage values A_j for policy training |
| `old_values` | (N, L0+L1) | V^old(s) predictions for clipping |
| `logp_old_tok` | (N, L0+L1) | log π_old(a|s) for PPO ratio |

Where:
- N = number of training fragments (rows)
- L0 = prompt length
- L1 = response length
- B = number of original sequences (before fragmentation)

**Sources:** [train/train_trado_value.py:54-99](), [train/train_trado_policy.py:53-76]()

## Data Fragmentation Process

The `collect_training_data()` function fragments complete sequences into multiple training samples based on step-level masking, enabling block-by-block training.

```mermaid
graph TB
    subgraph "Fragment Generation: one_round_vectorized()"
        INPUT_SEQ["Original Sequence<br/>input_ids: (L0+L1)<br/>step_map: (L1)"]
        BLOCK_MIN["Find min step_id<br/>per block"]
        SELECT["Select tokens where<br/>step_id == block_min"]
        MASK_TAIL["Mask tokens where<br/>step_id >= block_min"]
        EXTEND["Concatenate:<br/>[prompt | response | masked_tail]"]
        FRAGMENT["Fragment Row<br/>extended_input_ids: (L0+2*L1)<br/>p_mask: marks selected tokens"]
    end
    
    subgraph "Iterative Fragmentation"
        UPDATE["Mark selected as -1<br/>in step_map"]
        CHECK{"Any tokens<br/>remaining?"}
        NEXT["Next round"]
        DONE["All fragments<br/>collected"]
    end
    
    INPUT_SEQ --> BLOCK_MIN
    BLOCK_MIN --> SELECT
    SELECT --> MASK_TAIL
    MASK_TAIL --> EXTEND
    EXTEND --> FRAGMENT
    FRAGMENT --> UPDATE
    UPDATE --> CHECK
    CHECK -->|Yes| NEXT
    CHECK -->|No| DONE
    NEXT --> BLOCK_MIN
```

**Example Fragment Structure:**

For a sequence with `L0=50` (prompt) and `L1=100` (response) with `block_size=4`:
1. **Round 1:** Select tokens with step 0 in each block → creates fragment with these positions marked in `p_mask`
2. **Round 2:** Select tokens with step 1 in each block → creates another fragment
3. Continue until all tokens are covered across multiple fragments

The `extended_input_ids` concatenates:
- Positions [0:L0] - original prompt
- Positions [L0:L0+L1] - original response
- Positions [L0+L1:L0+2*L1] - masked response tail (future tokens masked)

**Sources:** [train/train_trado_value.py:411-482](), [train/train_trado_value.py:485-568]()

## Value Model Training

The value model is trained first to predict state values V(s), which are then used to compute advantages for policy training.

### Value Model Architecture

The value model is created by adding a value head to the base causal language model:

```mermaid
graph LR
    BASE["Base Model<br/>SDARForCausalLM"]
    VALUE_HEAD["Value Head<br/>Linear layer"]
    VALUE_MODEL["Value Model<br/>_get_value_model()"]
    
    BASE --> VALUE_HEAD
    VALUE_HEAD --> VALUE_MODEL
```

**Sources:** [train/train_trado_value.py:115-120]()

### Inference Phase: Computing Old Values

Before training, the value model performs inference to compute baseline predictions `V^old(s)` for all positions:

```mermaid
graph TB
    subgraph "compute_old_value_parallel()"
        BATCH["Batch from<br/>train_dataloader_lm"]
        FORWARD["value_model.forward()<br/>with block_attention"]
        EXTRACT["Extract values:<br/>cat([v[:L0], v[L0+L1:]])"]
        MASK_VALS["Apply p_mask:<br/>zero non-trainable"]
        GATHER["Gather across processes"]
        STORE["Store in<br/>dataset.old_values"]
    end
    
    BATCH --> FORWARD
    FORWARD --> EXTRACT
    EXTRACT --> MASK_VALS
    MASK_VALS --> GATHER
    GATHER --> STORE
```

The function iterates through all data in eval mode to populate `dataset.old_values` tensor:

**Sources:** [train/train_trado_value.py:635-686]()

### GAE Computation

After inference, the system computes returns R_j and advantages A_j using Generalized Advantage Estimation:

```mermaid
graph TB
    subgraph "compute_returns_and_advantages_from_fragments()"
        FRAGMENTS["Fragment rows<br/>grouped by seq_id"]
        AGGREGATE["Aggregate V^old<br/>from fragments"]
        TRAINABLE["Compute trainable_mask<br/>(not pad OR pad <= post_num)"]
        REWARD_ASSIGN["Assign rewards:<br/>RLVR: last step only<br/>Process: per-token"]
    end
    
    subgraph "Step-Level Aggregation"
        STEP_MEAN["Per-step averaging:<br/>r_t* = mean(r_j | step_j = t)<br/>V_t* = mean(V_j | step_j = t)"]
        BACKWARD["Backward recursion:<br/>R_t* = r_t* + gamma * R_{t+1}*"]
        DELTA["TD residuals:<br/>delta_t = r_t* - V_t* + gamma*V_{t+1}*"]
        GAE_STEP["GAE per step:<br/>A_t* = delta_t + gamma*lambda*A_{t+1}*"]
    end
    
    subgraph "Token-Level Expansion"
        TOKEN_R["Token returns:<br/>R_j = r_j + gamma * R_{t_j+1}*"]
        TOKEN_A["Token advantages:<br/>A_j = r_j - V_j + gamma*V_{t_j+1}* + gamma*lambda*A_{t_j+1}*"]
        WRITEBACK["Write R_j, A_j<br/>to fragment rows"]
    end
    
    FRAGMENTS --> AGGREGATE
    AGGREGATE --> TRAINABLE
    TRAINABLE --> REWARD_ASSIGN
    REWARD_ASSIGN --> STEP_MEAN
    STEP_MEAN --> BACKWARD
    BACKWARD --> DELTA
    DELTA --> GAE_STEP
    GAE_STEP --> TOKEN_R
    TOKEN_R --> TOKEN_A
    TOKEN_A --> WRITEBACK
```

**Key GAE Formulas:**

For each trace step t:
- **Return:** R_t* = r_t* + γ · R_{t+1}*
- **TD Error:** δ_t = r_t* - V_t* + γ · V_{t+1}*
- **Advantage (GAE):** A_t* = δ_t + γ·λ · A_{t+1}*

For each token j at step t_j:
- **Token Return:** R_j = r_j + γ · R_{t_j+1}*
- **Token Advantage:** A_j = r_j - V_j + γ · V_{t_j+1}* + γ·λ · A_{t_j+1}*

**Configuration Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `gamma` | configurable | Discount factor for future rewards |
| `lambda` | configurable | GAE parameter balancing bias-variance |
| `post_num` | 4 (LLaDA), 0 (others) | Number of padding tokens to train on |

**Sources:** [train/train_trado_value.py:716-901]()

### Value Loss Function

The value model is trained using a clipped value loss to prevent large updates:

```mermaid
graph LR
    subgraph "forward_process() - Value"
        FORWARD_V["value_model()<br/>predict values"]
        EXTRACT_V["Extract L0+L1 positions"]
        CLIP_V["Clipped values:<br/>v_clip = V_old + clip(V - V_old, -eps, eps)"]
        LOSS_UNCLIP["Unclipped loss:<br/>(V - R)²"]
        LOSS_CLIP["Clipped loss:<br/>(V_clip - R)²"]
        MAX_LOSS["Take maximum:<br/>0.5 * max(unclipped, clipped)"]
        REDUCE["Reduce:<br/>sum over positions / L1<br/>mean over batch"]
    end
    
    FORWARD_V --> EXTRACT_V
    EXTRACT_V --> CLIP_V
    CLIP_V --> LOSS_UNCLIP
    CLIP_V --> LOSS_CLIP
    LOSS_UNCLIP --> MAX_LOSS
    LOSS_CLIP --> MAX_LOSS
    MAX_LOSS --> REDUCE
```

**Loss Formula:**

```
loss_unclipped = (V - R)²
loss_clipped = (V_clip - R)²  where V_clip = V_old + clip(V - V_old, -ε, +ε)
loss = 0.5 * max(loss_unclipped, loss_clipped)
```

This clipping prevents the value function from changing too rapidly from the old predictions.

**Sources:** [train/train_trado_value.py:983-1007]()

### Value Training Loop

```mermaid
graph TB
    LOAD["Load dataset tensors<br/>from *.pt file"]
    CREATE["Create TrainDataset"]
    PREPARE["accelerator.prepare()"]
    INFER["compute_old_value_parallel()"]
    GAE_COMP["compute_returns_and_advantages()"]
    SAVE_PT["save_dataset_tensors()<br/>Save adv for policy training"]
    CHECK{"current_epoch %<br/>train_value_every?"}
    EPOCHS["Training epochs"]
    
    LOAD --> CREATE
    CREATE --> PREPARE
    PREPARE --> INFER
    INFER --> GAE_COMP
    GAE_COMP --> SAVE_PT
    SAVE_PT --> CHECK
    CHECK -->|Yes| EPOCHS
    CHECK -->|No| END["End (skip training)"]
    
    subgraph "Training Loop"
        BATCH["Get batch"]
        FWD_V["forward_process()"]
        BACKWARD["accelerator.backward()"]
        STEP["optimizer.step()"]
        SAVE_CKPT["Save checkpoint"]
    end
    
    EPOCHS --> BATCH
    BATCH --> FWD_V
    FWD_V --> BACKWARD
    BACKWARD --> STEP
    STEP --> SAVE_CKPT
```

**Training Configuration:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `batch_size_lm` | 2 | Per-device batch size |
| `gradient_accumulation_steps` | 32-128 | Accumulation steps |
| `num_train_epochs` | 1 | Epochs per RL iteration |
| `max_grad_norm` | 1.0 | Gradient clipping threshold |
| `eps` | 0.20 | Value clipping parameter |

**Sources:** [train/train_trado_value.py:1019-1084](), [configs/multinode_rl_llada.yaml:61-79]()

## Policy Model Training

After value training completes and advantages are computed, the policy model is trained using PPO-style optimization.

### Inference Phase: Computing Old Log Probabilities

Similar to value training, policy training begins with an inference phase to compute baseline log probabilities:

```mermaid
graph TB
    subgraph "compute_logp_old_tok_parallel()"
        BATCH_P["Batch from<br/>train_dataloader_lm"]
        FORWARD_P["model.forward()<br/>get logits"]
        EXTRACT_P["Extract logits:<br/>cat([logits[:L0], logits[L0+L1:]])"]
        LOGSOFTMAX["F.log_softmax(logits, dim=-1)"]
        GATHER_LP["Gather log probs<br/>at label positions"]
        STORE_LP["Store in<br/>dataset.logp_old_tok"]
    end
    
    BATCH_P --> FORWARD_P
    FORWARD_P --> EXTRACT_P
    EXTRACT_P --> LOGSOFTMAX
    LOGSOFTMAX --> GATHER_LP
    GATHER_LP --> STORE_LP
```

**Sources:** [train/train_trado_policy.py:393-431]()

### PPO Loss Computation

The policy loss uses the Proximal Policy Optimization (PPO) clipped surrogate objective:

```mermaid
graph TB
    subgraph "forward_process() - Policy"
        FORWARD_POL["model.forward()<br/>get logits"]
        NEW_LP["Compute log π_new(a|s)"]
        RATIO["Compute ratio:<br/>r = exp(log π_new - log π_old)"]
        CLIP_RATIO["Clipped ratio:<br/>clip(r, 1-eps, 1+eps)"]
        SURR1["Surrogate 1:<br/>r * A"]
        SURR2["Surrogate 2:<br/>clip(r) * A"]
        MIN_SURR["Take minimum:<br/>min(surr1, surr2)"]
        POL_LOSS["Policy loss:<br/>-mean(min_surr)"]
    end
    
    subgraph "KL Penalty"
        KL_COMP["KL divergence:<br/>log π_new - log π_old"]
        KL_EST{"use_kl_estimator_k3?"}
        K3["K3 estimator:<br/>exp(-kl) - 1 + kl"]
        DIRECT["Direct KL"]
        KL_LOSS["KL loss:<br/>beta * mean(kl)"]
    end
    
    FORWARD_POL --> NEW_LP
    NEW_LP --> RATIO
    RATIO --> CLIP_RATIO
    RATIO --> SURR1
    CLIP_RATIO --> SURR2
    SURR1 --> MIN_SURR
    SURR2 --> MIN_SURR
    MIN_SURR --> POL_LOSS
    
    NEW_LP --> KL_COMP
    KL_COMP --> KL_EST
    KL_EST -->|True| K3
    KL_EST -->|False| DIRECT
    K3 --> KL_LOSS
    DIRECT --> KL_LOSS
    
    POL_LOSS --> TOTAL["total_loss =<br/>policy_loss + kl_loss"]
    KL_LOSS --> TOTAL
```

**PPO Loss Formula:**

```
ratio = exp(log π_new(a|s) - log π_old(a|s))
clipped_ratio = clip(ratio, 1-ε, 1+ε)
L_CLIP = -E[min(ratio * A, clipped_ratio * A)]
```

**KL Penalty (Optional):**

When `beta > 0`, an additional KL divergence penalty is added:

```
KL_simple = log π_new(a|s) - log π_old(a|s)

If use_kl_estimator_k3:
    KL = exp(-KL_simple) - 1 + KL_simple
else:
    KL = KL_simple

L_KL = beta * E[KL]
Total_Loss = L_CLIP + L_KL
```

The K3 estimator provides a more stable approximation of KL divergence.

**Sources:** [train/train_trado_policy.py:475-520]()

### Policy Training Loop

```mermaid
graph TB
    LOAD_PT["Load dataset tensors<br/>from *.pt file"]
    CREATE_P["Create TrainDataset<br/>(includes adv from value training)"]
    PREPARE_P["accelerator.prepare()"]
    INFER_P["compute_logp_old_tok_parallel()"]
    EPOCHS_P["Training epochs"]
    
    LOAD_PT --> CREATE_P
    CREATE_P --> PREPARE_P
    PREPARE_P --> INFER_P
    INFER_P --> EPOCHS_P
    
    subgraph "Training Loop"
        BATCH_POL["Get batch"]
        FWD_POL["forward_process()<br/>(PPO + KL)"]
        BACKWARD_POL["accelerator.backward()"]
        STEP_POL["optimizer.step()"]
        SAVE_CKPT_POL["Save checkpoint"]
    end
    
    EPOCHS_P --> BATCH_POL
    BATCH_POL --> FWD_POL
    FWD_POL --> BACKWARD_POL
    BACKWARD_POL --> STEP_POL
    STEP_POL --> SAVE_CKPT_POL
```

**Sources:** [train/train_trado_policy.py:256-595]()

## Configuration Parameters

### Dual Learning Rates

The framework supports separate learning rates for policy and value models to allow independent tuning:

```mermaid
graph LR
    subgraph "Optimizer Configuration"
        OPT_CONFIG["optimizer.params"]
        POL_LR["policy_learning_rate<br/>Default: 1e-6"]
        VAL_LR["value_learning_rate<br/>Default: 1e-6"]
        POLICY_OPT["Policy AdamW<br/>lr = policy_learning_rate"]
        VALUE_OPT["Value AdamW<br/>lr = value_learning_rate"]
    end
    
    OPT_CONFIG --> POL_LR
    OPT_CONFIG --> VAL_LR
    POL_LR --> POLICY_OPT
    VAL_LR --> VALUE_OPT
```

**Example Configuration:**

```yaml
optimizer:
  name: adamw
  params:
    policy_learning_rate: 1e-6
    value_learning_rate: 1e-6
    beta1: 0.9
    beta2: 0.999
    weight_decay: 0.0
    epsilon: 1e-8
```

**Sources:** [train/train_trado_policy.py:205-215](), [train/train_trado_value.py:234-244]()

### Key Training Parameters

| Parameter | Location | Default | Description |
|-----------|----------|---------|-------------|
| `eps` | `training.eps` | 0.20 | Clipping parameter for PPO and value loss |
| `beta` | `training.beta` | 0.01 | KL penalty coefficient |
| `use_kl_estimator_k3` | `training.use_kl_estimator_k3` | True | Use K3 estimator for KL divergence |
| `gam` | `training.gam` | configurable | Discount factor γ for returns |
| `lam` | `training.lam` | configurable | GAE parameter λ |
| `shrink` | `training.shrink` | 8 | Step collapsing factor for coarser training |
| `post_num` | `training.post_num` | 0 or 4 | Number of padding tokens to train on |
| `block_size` | `training.block_size` | 4 or 32 | Block size for attention and masking |
| `train_value_every` | `experiment.train_value_every` | 1 | Train value model every N epochs |

**Sources:** [configs/multinode_rl_llada.yaml:61-99](), [configs/rl_dream.yaml:52-83]()

## Block Attention Mechanism

Both policy and value models use block-structured attention to handle the extended input sequence:

```mermaid
graph TB
    subgraph "make_basic_block_attention()"
        INIT["Initialize attention bias<br/>(1, 1, N, N) where N=L0+2*L1"]
        RESP_BLOCKS["For response blocks:<br/>Each block attends to:<br/>- Full prompt<br/>- Current block in response<br/>- Current block in masked tail"]
        PROMPT_BLOCKS["For prompt blocks:<br/>Causal attention within prompt"]
        PAD_PROC["process_pad():<br/>Mask padding positions"]
    end
    
    INIT --> RESP_BLOCKS
    INIT --> PROMPT_BLOCKS
    RESP_BLOCKS --> PAD_PROC
    PROMPT_BLOCKS --> PAD_PROC
```

The attention structure ensures:
1. Response tokens attend to prompt and their current block
2. Masked tail tokens (used for prediction) attend to their corresponding positions
3. Padding tokens in the prompt are masked out
4. Block-by-block processing enables efficient training

**Sources:** [train/train_trado_value.py:338-406](), [train/train_trado_policy.py:277-346]()

## Training Workflow Summary

```mermaid
graph TB
    START["RL Step N begins"]
    ROLLOUT["Rollout phase:<br/>Generate responses<br/>(handled by rl.py)"]
    REWARD["Reward phase:<br/>Calculate rewards<br/>(rl_reward.py)"]
    JSON_DATA["Save rl_data.json"]
    
    VALUE_SCRIPT["Launch train_*_value.py"]
    V_LOAD["Load rl_data.json"]
    V_PREP["Prepare training data<br/>collect_training_data()"]
    V_INFER["Inference: compute old values"]
    V_GAE["Compute GAE advantages"]
    V_SAVE["Save *.pt with advantages"]
    V_CHECK{"Train value?"}
    V_TRAIN["Train value model"]
    V_CKPT["Save value checkpoint"]
    
    POLICY_SCRIPT["Launch train_*_policy.py"]
    P_LOAD["Load *.pt file"]
    P_INFER["Inference: compute old log probs"]
    P_TRAIN["Train policy model"]
    P_CKPT["Save policy checkpoint"]
    
    EVAL["Evaluation (if eval_every)"]
    NEXT["Next RL step"]
    
    START --> ROLLOUT
    ROLLOUT --> REWARD
    REWARD --> JSON_DATA
    
    JSON_DATA --> VALUE_SCRIPT
    VALUE_SCRIPT --> V_LOAD
    V_LOAD --> V_PREP
    V_PREP --> V_INFER
    V_INFER --> V_GAE
    V_GAE --> V_SAVE
    V_SAVE --> V_CHECK
    V_CHECK -->|Yes| V_TRAIN
    V_CHECK -->|No| POLICY_SCRIPT
    V_TRAIN --> V_CKPT
    V_CKPT --> POLICY_SCRIPT
    
    POLICY_SCRIPT --> P_LOAD
    P_LOAD --> P_INFER
    P_INFER --> P_TRAIN
    P_TRAIN --> P_CKPT
    
    P_CKPT --> EVAL
    EVAL --> NEXT
```

The complete training workflow:

1. **Data Generation:** Rollout and reward phases produce `rl_data.json`
2. **Value Training:**
   - Load and fragment data
   - Compute baseline value predictions
   - Calculate GAE returns and advantages
   - Save processed tensors
   - Optionally train value model (controlled by `train_value_every`)
3. **Policy Training:**
   - Load processed tensors with advantages
   - Compute baseline policy log probabilities
   - Train with PPO clipped surrogate objective
4. **Checkpoint:** Save policy model for next iteration
5. **Evaluation:** Assess model performance (if at eval step)

**Sources:** [train/train_trado_value.py:105-1084](), [train/train_trado_policy.py:79-696]()

---

# Page: Process Reward RLHF

# Process Reward RLHF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/multinode_rl_sdar_process_reward_rlhf_with_value.yaml](configs/multinode_rl_sdar_process_reward_rlhf_with_value.yaml)
- [configs/multinode_rl_trado_process_reward_rlhf_with_value.yaml](configs/multinode_rl_trado_process_reward_rlhf_with_value.yaml)
- [configs/rl_sdar_process_reward_rlhf_with_value.yaml](configs/rl_sdar_process_reward_rlhf_with_value.yaml)
- [configs/rl_trado_process_reward_rlhf_with_value.yaml](configs/rl_trado_process_reward_rlhf_with_value.yaml)
- [reward/aggregate_data_v.py](reward/aggregate_data_v.py)
- [reward/math_utils_v.py](reward/math_utils_v.py)
- [reward/reward_v.py](reward/reward_v.py)
- [reward/rl_aggregate_data_v.py](reward/rl_aggregate_data_v.py)
- [reward/rl_reward_v.py](reward/rl_reward_v.py)
- [reward/rl_vprocess_divide_data.py](reward/rl_vprocess_divide_data.py)
- [reward/rl_vprocess_reward.py](reward/rl_vprocess_reward.py)

</details>



## Purpose and Scope

This document details the **Process Reward RLHF** training paradigm, which extends the standard reinforcement learning pipeline (see [5.2](#5.2)) by providing fine-grained, step-level reward signals instead of single outcome rewards. Process Reward RLHF divides model responses into chunks, obtains intermediate rewards for each chunk using a separate reward model, and assigns these rewards to specific generation steps based on the `step_map` trajectory.

This approach enables more precise credit assignment for reasoning tasks, allowing the model to learn which intermediate reasoning steps are valuable even when the final answer is incorrect, or which steps are problematic even when the final answer happens to be correct.

For standard outcome-based RL training, see [5.2](#5.2). For policy and value model training details, see [5.4](#5.4).

---

## Overview: Outcome vs Process Rewards

### Outcome Reward Model

In standard RLHF, each model response receives a **single scalar reward** based on the final result:
- **Math tasks**: Reward based on whether extracted answer matches ground truth (via `is_equal`)
- **Code tasks**: Reward based on execution results
- **Limitation**: Cannot distinguish valuable intermediate steps in incorrect solutions

### Process Reward Model

Process Reward RLHF provides a **vector of rewards**, one for each generation step:
- **Chunked evaluation**: Response divided into chunks of fixed token length
- **Intermediate rewards**: Separate reward model evaluates each chunk's reasoning quality
- **Step-level assignment**: Rewards mapped to specific positions in the generation trajectory
- **Benefit**: Fine-grained credit assignment for multi-step reasoning

**Process Reward Assignment Pipeline**

```mermaid
graph TB
    subgraph "Standard RL Pipeline"
        Response1["Model Response<br/>(Full Sequence)"]
        Outcome["Outcome Evaluation<br/>Correct/Incorrect"]
        ScalarReward["Scalar Reward<br/>r ∈ {-1, +1}"]
        Response1 --> Outcome
        Outcome --> ScalarReward
    end
    
    subgraph "Process Reward RLHF Pipeline"
        Response2["Model Response<br/>(Full Sequence)"]
        Chunking["Chunking<br/>reward_chunk_length=200"]
        Chunks["Chunks C₀, C₁, ..., Cₙ"]
        RewardModel["Process Reward Model<br/>K-sample rollouts (k=3)<br/>Per-chunk evaluation"]
        ChunkRewards["Raw Chunk Rewards<br/>r₀, r₁, ..., rₙ"]
        Normalization["Z-score Normalization<br/>Per-chunk across responses"]
        StepMapping["Step-level Assignment<br/>Max step in each chunk"]
        VectorReward["Reward Vector<br/>R = [r₀, r₀, ..., r₁, r₁, ...]"]
        
        Response2 --> Chunking
        Chunking --> Chunks
        Chunks --> RewardModel
        RewardModel --> ChunkRewards
        ChunkRewards --> Normalization
        Normalization --> StepMapping
        StepMapping --> VectorReward
    end
    
    ScalarReward -.comparison.-> VectorReward
```

Sources: [reward/rl_vprocess_reward.py:1-172](), [reward/rl_reward_v.py:1-188]()

---

## Configuration Parameters

Process Reward RLHF requires additional configuration parameters beyond standard RL training. Four configuration files are provided for single-node and multi-node setups with TraDo and SDAR models.

### Key Configuration Files

| Config File | Purpose | Nodes | Model |
|------------|---------|-------|-------|
| `rl_trado_process_reward_rlhf_with_value.yaml` | Single-node TraDo process reward training | 1 | TraDo |
| `rl_sdar_process_reward_rlhf_with_value.yaml` | Single-node SDAR process reward training | 1 | SDAR |
| `multinode_rl_trado_process_reward_rlhf_with_value.yaml` | Multi-node TraDo process reward training | 2-16 | TraDo |
| `multinode_rl_sdar_process_reward_rlhf_with_value.yaml` | Multi-node SDAR process reward training | 2-16 | SDAR |

### Process Reward Model Configuration

The `rollout.reward_model` section contains process reward-specific parameters:

```yaml
rollout:
    reward_model:
        reward_chunk_length: 200      # Tokens per reward chunk
        k_sample: 3                   # Rollouts per chunk for reward estimation
        max_model_len: 15000          # Max context for reward model
        max_generation_token: 10000   # Max generation for reward model
        temperature: 0.6              # Sampling temperature for reward model
```

**Parameter Details**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `process_reward_model` | str | required | Path to reward model (recommended: long-CoT models like Qwen3-8B/4B) |
| `reward_chunk_length` | int | 200 | Number of tokens per chunk for reward assignment |
| `k_sample` | int | 3 | Number of rollouts per chunk for reward consistency estimation |
| `max_model_len` | int | 15000 | Maximum context length for reward model |
| `max_generation_token` | int | 10000 | Maximum generation length for reward model |
| `temperature` | float | 0.6 | Sampling temperature for reward model generation |

The reward model evaluates each chunk by performing k-sample rollouts and aggregating their results to produce a robust reward signal.

Sources: [configs/rl_trado_process_reward_rlhf_with_value.yaml:48-53](), [configs/rl_sdar_process_reward_rlhf_with_value.yaml:48-53]()

---

## Process Reward Calculation Pipeline

Process rewards are computed in multiple stages, transforming model rollouts into step-level training signals.

### Pipeline Architecture

```mermaid
graph TB
    Rollout["Model Rollout<br/>num_task_per_step × num_response_per_task<br/>With step_map trajectories"]
    
    DivideData["rl_vprocess_divide_data.py<br/>Compute outcome rewards<br/>Filter by proportion<br/>Split data for multi-node"]
    
    subgraph "Per-Node Processing"
        RewardModelInference["vlm_process_reward.py<br/>(on each worker node)<br/>Load process_reward_model<br/>Chunk responses<br/>K-sample rollouts per chunk"]
        ProcessRewardList["process_reward_list<br/>List of k scores per chunk<br/>per response"]
    end
    
    Aggregate["rl_aggregate_data_v.py<br/>Merge results from all nodes<br/>Single unified output file"]
    
    ProcessReward["rl_vprocess_reward.py<br/>Main reward processing:<br/>1. Z-score normalize per chunk<br/>2. Map to step_map positions<br/>3. Assign to max step in chunk"]
    
    TrainingData["optimization_data JSON<br/>prompt, response, step_map<br/>reward vector (per step)"]
    
    PolicyTraining["train_*_policy.py<br/>Step-level reward weighting<br/>in PPO loss computation"]
    
    Rollout --> DivideData
    DivideData --> RewardModelInference
    RewardModelInference --> ProcessRewardList
    ProcessRewardList --> Aggregate
    Aggregate --> ProcessReward
    ProcessReward --> TrainingData
    TrainingData --> PolicyTraining
```

Sources: [reward/rl_vprocess_divide_data.py:1-267](), [reward/rl_vprocess_reward.py:1-172](), [reward/rl_aggregate_data_v.py:1-52]()

### Step-by-Step Process

#### 1. Initial Rollout Generation

The standard RL rollout phase generates responses with `step_map` trajectories tracking the generation order:

```
Example step_map: [0, 0, 0, 1, 1, 2, 2, 2, 3, 3, ...]
- Positions 0-2: Generated in step 0
- Positions 3-4: Generated in step 1
- Positions 5-7: Generated in step 2
- etc.
```

Sources: [reward/rl_vprocess_reward.py:73-76]()

#### 2. Outcome Reward Calculation

`rl_vprocess_divide_data.py` computes initial outcome rewards to filter training data:

- **Math tasks**: Uses `math_utils_v.is_equal()` for symbolic equivalence
- **Caption tasks**: Uses CLIP score for image-text alignment
- **Filtering**: Removes tasks where all responses are correct (>95%) or all incorrect (<5%)

This filtering ensures meaningful reward signal variance for learning.

Sources: [reward/rl_vprocess_divide_data.py:119-133](), [reward/rl_vprocess_divide_data.py:185-189]()

#### 3. Process Reward Model Inference

For each response, the process reward model evaluates intermediate reasoning:

**Chunking Strategy**
```
Response length: 1000 tokens
Chunk length: 200 tokens
→ Chunks: [0-199], [200-399], [400-599], [600-799], [800-999]
→ 5 chunks total
```

For each chunk, perform `k_sample` rollouts (default k=3) to assess reasoning quality.

Sources: [reward/rl_vprocess_reward.py:125-130](), [configs/rl_trado_process_reward_rlhf_with_value.yaml:49-50]()

#### 4. Reward Aggregation and Normalization

**Per-Chunk Normalization**

Process rewards are normalized using z-score normalization **per chunk position** across all responses for a task:

```python
# For chunk k across all j responses:
vals = [raw_chunk_scores[j][k] for j in range(n_j)]
vals_norm = z_score_normalize(vals)  # μ=0, σ=1
```

This ensures:
- Rewards are comparable across different chunk positions
- Each chunk contributes equally to learning signal
- Variance in reward distribution is preserved

Sources: [reward/rl_vprocess_reward.py:100-112]()

#### 5. Step-Level Reward Assignment

Normalized chunk rewards are mapped to specific token positions using the `step_map`:

**Assignment Algorithm**
```python
for k in range(n_chunks):
    reward_value = normalized_chunk_scores[k]
    chunk_start = k * reward_chunk_length
    chunk_end = min((k + 1) * reward_chunk_length, total_length)
    
    # Find maximum step value in this chunk
    max_step = max(step_map[chunk_start:chunk_end])
    
    # Assign reward to all positions with max_step
    for idx in range(chunk_start, chunk_end):
        if step_map[idx] == max_step:
            process_reward[idx] = reward_value
```

This assigns each chunk's reward to the **last-generated tokens** within that chunk, providing credit to the most recent reasoning steps.

Sources: [reward/rl_vprocess_reward.py:124-142]()

---

## Data Flow and File Formats

### Input: Rollout Data Structure

After rollout generation, data has the following structure:

```json
{
  "prompt": "Solve the equation...",
  "ground_truth_answer": "42",
  "full_output": ["response_0", "response_1", ..., "response_15"],
  "extracted_output": ["42", "41", ..., "42"],
  "step_map": [
    [0,0,0,1,1,2,2,2,...],
    [0,0,1,1,1,2,2,3,...],
    ...
  ],
  "response_length": [250, 310, ..., 280],
  "correctness": [],
  "process_reward_list": []
}
```

Sources: [reward/rl_vprocess_reward.py:54-81]()

### Intermediate: Process Reward List

After reward model inference, `process_reward_list` is populated:

```json
{
  "process_reward_list": [
    [[0.8, 0.9, 0.7], [0.6, 0.7, 0.8], ...],  // Response 0: k samples per chunk
    [[0.7, 0.8, 0.9], [0.5, 0.6, 0.7], ...],  // Response 1
    ...
  ]
}
```

Each inner list contains `k_sample` scores for a chunk.

Sources: [reward/rl_vprocess_reward.py:78-82]()

### Output: Training Data Format

Final training data contains step-level rewards:

```json
{
  "prompt": "Solve the equation...",
  "response": "Let's solve step by step...",
  "step_map": [0, 0, 0, 1, 1, 2, 2, 2, 3, 3, ...],
  "reward": [0.0, 0.0, 0.0, 1.2, 1.2, 0.0, 0.0, 0.0, -0.5, -0.5, ...]
}
```

The `reward` vector has the same length as `step_map`, with values aligned to token positions.

Sources: [reward/rl_vprocess_reward.py:145-158]()

---

## Implementation Details

### Consistency-Based Reward Aggregation

When multiple k-sample rollouts are available for a chunk, rewards can be aggregated using:

**Mean Aggregation** (Default)
```python
if samples and len(set(samples)) == 1 and mean(samples) != 0:
    raw_val = mean(samples)
else:
    raw_val = outcome_r  # Fall back to outcome reward
```

This averages the k samples when they are consistent, otherwise falls back to the outcome reward.

Sources: [reward/rl_vprocess_reward.py:86-94]()

### Fallback to Outcome Rewards

If process reward model inference fails or produces inconsistent results, the system falls back to outcome rewards:

```python
outcome_r = 2 * float(outcome_list[j]) - 1.0  # Maps {0,1} → {-1,+1}
```

This ensures training can proceed even with partial process reward coverage.

Sources: [reward/rl_vprocess_reward.py:83-94]()

### Multi-Node Distribution

For multi-node training, data is partitioned after initial reward calculation:

**Data Chunking**
```python
def get_data_chunk(data, num_nodes, node_idx):
    total = len(data)
    start = (total * node_idx) // num_nodes
    end = (total * (node_idx + 1)) // num_nodes
    return data[start:end]
```

Each node processes its chunk independently, then results are aggregated by `rl_aggregate_data_v.py`.

Sources: [reward/rl_vprocess_divide_data.py:217-221](), [reward/rl_aggregate_data_v.py:29-44]()

---

## Training Integration

### Value Model Training

Process rewards enable more effective value model training by providing step-level targets:

- **Standard RL**: Value model estimates expected return from current state
- **Process Reward RLHF**: Value model learns from step-level rewards, improving credit assignment accuracy

The value model is trained every `train_value_every` steps (default: 1).

Sources: [configs/rl_trado_process_reward_rlhf_with_value.yaml:13]()

### Policy Optimization

During policy training, step-level rewards are used to compute advantages:

```
Advantage(t) = reward[t] + γ * Value(t+1) - Value(t)
```

With process rewards, each token position receives its own reward signal, enabling fine-grained gradient updates.

### Gradient Accumulation Scaling

Process reward training typically uses smaller gradient accumulation than standard RL to accommodate the additional reward model inference overhead:

| Setup | Standard RL | Process Reward RLHF |
|-------|------------|---------------------|
| 1 node | 128 | 16 |
| 2 nodes | 64 | 8 |
| 4 nodes | 32 | 8 |

Sources: [configs/rl_trado_process_reward_rlhf_with_value.yaml:60](), [configs/multinode_rl_trado_process_reward_rlhf_with_value.yaml:68]()

---

## Code Entity Reference

### Core Scripts

| Script | Purpose | Key Functions |
|--------|---------|---------------|
| `rl_vprocess_divide_data.py` | Initial data processing and distribution | `get_data_chunk()`, outcome reward calculation |
| `rl_vprocess_reward.py` | Main process reward computation | `z_score_normalize()`, step-level assignment |
| `rl_aggregate_data_v.py` | Multi-node result aggregation | Data merging, cleanup |
| `math_utils_v.py` | Math equivalence checking | `is_equal()`, `is_latex_equal()` |

### Key Data Fields

- `step_map`: List tracking generation order for each token
- `process_reward_list`: K-sample scores per chunk per response  
- `process_reward`: Final normalized reward vector aligned to tokens
- `reward_chunk_length`: Chunk size for reward segmentation
- `k_sample`: Number of rollouts per chunk

Sources: [reward/rl_vprocess_reward.py:1-172](), [reward/rl_vprocess_divide_data.py:1-267](), [reward/rl_aggregate_data_v.py:1-52]()

---

# Page: Evaluation & Inference

# Evaluation & Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [eval.py](eval.py)
- [multinode_eval.py](multinode_eval.py)
- [multinode_rl.py](multinode_rl.py)
- [rl.py](rl.py)

</details>



This document covers the evaluation and inference capabilities of the TraceRL framework, including model evaluation on benchmarks, generation strategies, and performance measurement. The evaluation system supports both single-node and distributed multi-node execution across different model architectures and task types.

For detailed information about configuring specific evaluation parameters, see [Evaluation Configurations](#4.3). For training-related processes, see [Training & Fine-tuning](#5).

## Overview

The evaluation system in TraceRL follows a structured pipeline that generates model responses, optionally executes code solutions, and calculates performance metrics. The framework supports evaluation on both mathematical reasoning tasks (MATH500, GSM8K, AIME2024) and coding benchmarks (HumanEval, MBPP, LiveCodeBench).

```mermaid
graph TD
    A["eval.py / multinode_eval.py"] --> B["Configuration Loading"]
    B --> C["Sample Generation"]
    C --> D{"Task Type"}
    D -->|"math"| E["Direct Evaluation"]
    D -->|"code"| F["Code Execution"]
    F --> G["execute.py"]
    G --> E
    E --> H["Reward Calculation"]
    H --> I["Performance Metrics"]
    
    subgraph "Model Support"
        J["sdar_sample.py"]
        K["dream_sample.py"] 
        L["llada_sample.py"]
    end
    
    C --> J
    C --> K
    C --> L
```

**Evaluation Pipeline Flow**

Sources: [eval.py:1-84](), [multinode_eval.py:1-196]()

## Evaluation Pipeline

The evaluation process consists of four main stages orchestrated by the main evaluation scripts:

### 1. Sample Generation

Model-specific sampling scripts generate responses using the configured generation strategy:

| Model Architecture | Sample Script | Configuration Key |
|-------------------|---------------|-------------------|
| TraDo/SDAR | `sdar_sample.py` | `model_base: "sdar"` |
| Dream/DiffuCoder | `dream_sample.py` | `model_base: "dream"` |
| LLaDA/MMaDA | `llada_sample.py` | `model_base: "llada"` |

The sampling process uses block diffusion generation with configurable parameters like `block_size`, `denoising_steps_per_block`, and `remasking_strategy`.

Sources: [eval.py:23-48](), [multinode_eval.py:88-111]()

### 2. Code Execution (Code Tasks Only)

For coding benchmarks, generated code solutions are executed in sandboxed environments:

```mermaid
graph LR
    A["Generated Code"] --> B["execute.py"]
    B --> C["Sandboxed Execution"]
    C --> D["Execution Results"]
    D --> E["Test Case Validation"]
    
    subgraph "Multi-node"
        F["Node 0: execute.py"]
        G["Node 1: execute.py"] 
        H["Node N: execute.py"]
        I["aggregate_data.py"]
    end
    
    F --> I
    G --> I
    H --> I
```

**Code Execution Pipeline**

Sources: [eval.py:60-68](), [multinode_eval.py:114-129]()

### 3. Data Aggregation (Multi-node Only)

In distributed evaluation, individual node results are collected and merged:

```mermaid
graph TD
    A["Node 0 Results"] --> D["aggregate_data.py"]
    B["Node 1 Results"] --> D
    C["Node N Results"] --> D
    D --> E["Merged Dataset"]
    E --> F["reward.py"]
```

**Multi-node Data Aggregation**

Sources: [multinode_eval.py:131-138]()

### 4. Reward Calculation

The final stage computes performance metrics and accuracy scores:

- **Math tasks**: Exact match comparison with ground truth answers
- **Code tasks**: Test case pass rate and execution success metrics

Sources: [eval.py:50-58](), [multinode_eval.py:141-148]()

## Configuration System

Evaluation behavior is controlled through YAML configuration files with the following structure:

```yaml
experiment:
  project: "sdar_eval"
  num_node: 1

model: "/abs/path/of/model"
model_base: "sdar"

dataset:
  eval_dataset: "MATH500"
  data_type: "math"

rollout:
  temperature: 1.0
  max_token: 2000
  block_size: 4
  remasking_strategy: "low_confidence_dynamic"
```

Key configuration parameters:

| Parameter | Purpose | Example Values |
|-----------|---------|----------------|
| `eval_dataset` | Target benchmark | `"MATH500"`, `"HumanEval"`, `"GSM8K"` |
| `data_type` | Task category | `"math"`, `"code"` |
| `remasking_strategy` | Generation method | `"low_confidence_static"`, `"low_confidence_dynamic"` |
| `num_response_per_task` | Sampling count | `1`, `3`, `5` |

Sources: [configs/sdar_eval.yaml:1-37](), [configs/sdar_multinode_eval.yaml:1-45]()

## Orchestration Scripts

### Single-node Evaluation

The `eval.py` script provides simple orchestration for single-machine evaluation:

```mermaid
graph TD
    A["eval.py"] --> B["get_config()"]
    B --> C["sample(model_base)"]
    C --> D{"data_type == 'code'?"}
    D -->|"Yes"| E["execute()"]
    D -->|"No"| F["reward()"]
    E --> F
    
    subgraph "Script Selection"
        G["dream_sample.py"]
        H["llada_sample.py"] 
        I["sdar_sample.py"]
    end
    
    C --> G
    C --> H
    C --> I
```

**Single-node Evaluation Flow**

Sources: [eval.py:13-79]()

### Multi-node Evaluation

The `multinode_eval.py` script coordinates distributed evaluation across multiple machines:

```mermaid
graph TD
    A["multinode_eval.py"] --> B["init_hosts()"]
    B --> C["sample() - Distributed"]
    C --> D{"data_type == 'code'?"}
    D -->|"Yes"| E["execute() - Distributed"]
    D -->|"No"| F["aggregate()"]
    E --> F
    F --> G["reward() - Single Node"]
    
    subgraph "Environment Setup"
        H["make_init_bash()"]
        I["env_prefix()"]
        J["SSH Coordination"]
    end
    
    B --> H
    C --> I
    C --> J
```

**Multi-node Evaluation Coordination**

The multi-node system uses SSH-based coordination with environment variables `MLP_WORKER_{i}_HOST` to identify worker nodes.

Sources: [multinode_eval.py:70-185]()

## Generation Strategies

The framework supports multiple generation approaches optimized for different model architectures:

| Strategy | Description | Best For |
|----------|-------------|----------|
| `low_confidence_static` | Fixed token count per block | Consistent generation speed |
| `low_confidence_dynamic` | Adaptive based on confidence threshold | Quality-focused generation |
| Block diffusion | Iterative refinement with multiple denoising steps | Complex reasoning tasks |

Generation parameters like `temperature`, `top_p`, `top_k`, and `dynamic_threshold` control the sampling behavior during inference.

Sources: [configs/sdar_eval.yaml:31-32](), [configs/sdar_multinode_eval.yaml:39-40]()

## Performance Considerations

### Tensor Parallelism

For large models, tensor parallelism can be configured to distribute model weights across multiple GPUs:

```yaml
rollout:
  tensor_parallel_size: 8  # Distribute across 8 GPUs
  max_active: 64          # Reduce batch size if OOM
```

### Memory Management

The `max_active` parameter controls concurrent inference requests and should be tuned based on available GPU memory. For distributed setups, each node processes a subset of the evaluation dataset.

Sources: [configs/sdar_eval.yaml:22-23](), [configs/sdar_multinode_eval.yaml:30-31]()

For detailed information about specific evaluation configurations and sampling strategies, see [Model Evaluation](#6.1) and [Generation & Sampling Strategies](#6.2).

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [configs/readme.md](configs/readme.md)
- [eval.py](eval.py)
- [multinode_eval.py](multinode_eval.py)
- [multinode_rl.py](multinode_rl.py)
- [rl.py](rl.py)

</details>



This document explains how to evaluate trained models on various benchmarks using the framework's evaluation system. It covers configuration options, supported datasets, and model-specific parameters for evaluating TraDo/SDAR, Dream/DiffuCoder, and LLaDA/MMaDA models on math and coding tasks.

For detailed information about generation and sampling strategies, see [Generation & Sampling Strategies](#6.2). For configuration system fundamentals, see [Evaluation Configurations](#4.3). For model architecture details, see [Model Architectures](#3.1).

## Evaluation Configuration Overview

The evaluation system supports three model families through dedicated configuration files, each with single-node and multi-node variants:

```mermaid
graph TB
    subgraph "Evaluation Configurations"
        A["sdar_eval.yaml"] --> B["SDAR/TraDo Models"]
        C["dream_eval.yaml"] --> D["Dream/DiffuCoder Models"] 
        E["llada_eval.yaml"] --> F["LLaDA/MMaDA Models"]
        G["trado_longcot_eval.yaml"] --> H["Long CoT TraDo Models"]
    end
    
    subgraph "Multi-node Variants"
        I["sdar_multinode_eval.yaml"]
        J["dream_multinode_eval.yaml"]
        K["llada_multinode_eval.yaml"]
        L["trado_longcot_multinode_eval.yaml"]
    end
    
    A --> I
    C --> J
    E --> K
    G --> L
    
    subgraph "Supported Datasets"
        M["Math: MATH500, GSM8K, AIME2024, GPQA"]
        N["Code: MBPP, LiveCodeBench, HumanEval, LiveBench"]
    end
    
    B --> M
    D --> M
    D --> N
    F --> M
    H --> M
```

Sources: [configs/sdar_eval.yaml:1-37](), [configs/dream_eval.yaml:1-40](), [configs/llada_eval.yaml:1-34](), [configs/trado_longcot_eval.yaml:1-36]()

## Model Base Configuration

Each evaluation configuration specifies the model architecture through the `model_base` parameter:

| Model Base | Supported Models | Configuration Files |
|------------|------------------|-------------------|
| `sdar` | TraDo, SDAR | `sdar_eval.yaml`, `trado_longcot_eval.yaml` |
| `dream` | Dream, DiffuCoder | `dream_eval.yaml` |
| `llada` | LLaDA, MMaDA | `llada_eval.yaml` |

```mermaid
graph LR
    subgraph "Model Configuration"
        A["model_base: sdar"] --> B["TraDo/SDAR Architecture"]
        C["model_base: dream"] --> D["Dream/DiffuCoder Architecture"]
        E["model_base: llada"] --> F["LLaDA/MMaDA Architecture"]
    end
    
    subgraph "Generation Parameters"
        B --> G["tensor_parallel_size<br/>max_active<br/>denoising_steps_per_block"]
        D --> H["alg_temp<br/>pad_target_penalty<br/>further_horizon"]
        F --> I["steps<br/>further_horizon<br/>use_cache"]
    end
```

Sources: [configs/sdar_eval.yaml:10](), [configs/dream_eval.yaml:10](), [configs/llada_eval.yaml:8]()

## Dataset and Task Configuration

The evaluation system supports both math and coding benchmarks through the `dataset` configuration section:

| Parameter | Options | Description |
|-----------|---------|-------------|
| `eval_dataset` | `MATH500`, `GSM8K`, `AIME2024`, `GPQA`, `MBPP`, `LiveCodeBench`, `HumanEval`, `LiveBench` | Target evaluation dataset |
| `data_type` | `math`, `code` | Task type for proper evaluation metrics |

```mermaid
flowchart TD
    A["dataset.eval_dataset"] --> B{Task Type}
    
    B -->|"data_type: math"| C["Math Benchmarks"]
    B -->|"data_type: code"| D["Code Benchmarks"]
    
    C --> E["MATH500<br/>GSM8K<br/>AIME2024<br/>GPQA"]
    D --> F["MBPP<br/>LiveCodeBench<br/>HumanEval<br/>LiveBench"]
    
    F --> G["execute.num_chunk"]
    G --> H["Code Execution Batching"]
```

Sources: [configs/llada_eval.yaml:11-16](), [configs/dream_eval.yaml:13-18](), [configs/sdar_eval.yaml:14-19]()

## Core Rollout Parameters

All model configurations share common rollout parameters that control generation behavior:

| Parameter | SDAR | Dream | LLaDA | Description |
|-----------|------|-------|-------|-------------|
| `num_response_per_task` | 3 | 3 | 3 | Generations per evaluation task |
| `temperature` | 1.0 | 0.1 | 0.1 | Sampling temperature |
| `batch_size` | - | 2 | 2 | Generation batch size |
| `remasking_strategy` | `low_confidence_dynamic` | `low_confidence_static` | `low_confidence_dynamic` | Token remasking approach |
| `block_size` | 4 | 32 | 32 | Block size for generation |
| `output_unmasking_history` | True | False | True | Whether to save trace data |

```mermaid
graph TB
    subgraph "Rollout Configuration"
        A["num_response_per_task"] --> B["Generation Sampling"]
        C["temperature"] --> B
        D["remasking_strategy"] --> E["Token Selection"]
        F["dynamic_threshold"] --> E
        G["target"] --> E
        H["block_size"] --> I["Block Diffusion"]
        J["output_unmasking_history"] --> K["Trace Output"]
    end
    
    subgraph "Remasking Strategies"
        L["low_confidence_static"]
        M["low_confidence_dynamic"]
    end
    
    subgraph "Selection Targets"
        N["confidence"]
        O["margin_confidence"] 
        P["neg_entropy"]
    end
    
    E --> L
    E --> M
    E --> N
    E --> O
    E --> P
```

Sources: [configs/sdar_eval.yaml:21-35](), [configs/dream_eval.yaml:20-36](), [configs/llada_eval.yaml:18-31]()

## Model-Specific Parameters

### SDAR/TraDo Models

SDAR models use block attention and support specific optimization parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `tensor_parallel_size` | 1 | GPU parallelization factor |
| `max_active` | 256 | Maximum active sequences |
| `max_token` | 2000 | Maximum generation tokens |
| `denoising_steps_per_block` | 4 | Denoising iterations per block |
| `start_with_think` | False | Whether to use reasoning prefix |

```mermaid
graph LR
    subgraph "SDAR Generation Pipeline"
        A["max_active"] --> B["Sequence Batching"]
        C["tensor_parallel_size"] --> D["GPU Parallelization"]
        E["denoising_steps_per_block"] --> F["Block Refinement"]
        G["start_with_think"] --> H["Reasoning Prefix"]
    end
    
    subgraph "Long CoT Variant"
        I["max_token: 10000+"]
        J["start_with_think: True"]
        K["stop_token_list"]
    end
```

Sources: [configs/sdar_eval.yaml:22-34](), [configs/trado_longcot_eval.yaml:20-33]()

### Dream/DiffuCoder Models

Dream models use adapted full-attention with specific inference optimizations:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `alg_temp` | 0 | Algorithmic temperature |
| `pad_target_penalty` | 1.0 | Penalty for pad token logits |
| `steps` | 1024 | Total unmasking steps |
| `max_gen_length` | 1024 | Maximum generation length |
| `further_horizon` | 128 | KV-cache horizon extension |
| `use_cache` | True | Enable KV-cache optimization |

### LLaDA/MMaDA Models

LLaDA models support similar parameters to Dream models with slight variations:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `steps` | 1024 | Total unmasking steps |
| `max_gen_length` | 1024 | Maximum generation length |
| `further_horizon` | 128 | KV-cache horizon for performance |
| `use_cache` | True | KV-cache enabled by default |

Sources: [configs/dream_eval.yaml:23-36](), [configs/llada_eval.yaml:21-31]()

## Multi-node Evaluation Configuration

Multi-node evaluation configurations extend single-node configs with distributed execution support:

```mermaid
graph TB
    subgraph "Multi-node Configuration"
        A["experiment.num_node"] --> B["Node Count"]
        C["experiment.node_index"] --> D["Current Node ID"]
        E["system.env_name"] --> F["Environment Setup"]
        G["system.base_dir"] --> H["Working Directory"]
        I["system.HF_HOME"] --> J["Hugging Face Cache"]
        K["system.HTTP_PROXY"] --> L["Network Proxy"]
    end
    
    subgraph "Distributed Execution"
        B --> M["Multi-node Coordination"]
        F --> M
        H --> M
    end
```

| System Parameter | Description | Required |
|------------------|-------------|----------|
| `HTTP_PROXY` | Network proxy configuration | Optional |
| `HF_HOME` | Hugging Face cache directory | Optional |
| `env_name` | Conda environment name | Yes |
| `envs_dir` | Conda environments directory | Optional |
| `base_dir` | Working directory path | Yes |

Sources: [configs/sdar_multinode_eval.yaml:7-13](), [configs/dream_multinode_eval.yaml:8-13](), [configs/llada_multinode_eval.yaml:8-13]()

## Running Evaluations

Evaluations are executed through the orchestration scripts with the appropriate configuration:

**Single-node evaluation:**
```bash
python eval.py --config configs/sdar_eval.yaml
python eval.py --config configs/dream_eval.yaml  
python eval.py --config configs/llada_eval.yaml
```

**Multi-node evaluation:**
```bash
python multinode_eval.py --config configs/sdar_multinode_eval.yaml
python multinode_eval.py --config configs/dream_multinode_eval.yaml
python multinode_eval.py --config configs/llada_multinode_eval.yaml
```

The evaluation system automatically handles:
- Dataset loading and preprocessing
- Model initialization based on `model_base` 
- Generation with specified sampling parameters
- Code execution for coding benchmarks (via `execute.num_chunk`)
- Result collection and metric computation
- Optional trace history output for visualization

Sources: [configs/sdar_eval.yaml:1-2](), [configs/dream_eval.yaml:1-2](), [configs/llada_eval.yaml:1-2]()

---

# Page: Generation & Sampling Strategies

# Generation & Sampling Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)
- [configs/multinode_rl_dream.yaml](configs/multinode_rl_dream.yaml)
- [configs/multinode_rl_llada.yaml](configs/multinode_rl_llada.yaml)
- [configs/multinode_rl_trado.yaml](configs/multinode_rl_trado.yaml)
- [configs/multinode_rl_trado_with_value.yaml](configs/multinode_rl_trado_with_value.yaml)
- [configs/rl_dream.yaml](configs/rl_dream.yaml)
- [configs/rl_llada.yaml](configs/rl_llada.yaml)
- [configs/rl_trado.yaml](configs/rl_trado.yaml)
- [configs/rl_trado_with_value.yaml](configs/rl_trado_with_value.yaml)
- [configs/sft_trado.yaml](configs/sft_trado.yaml)
- [configs/trado_eval.yaml](configs/trado_eval.yaml)
- [configs/trado_multinode_eval.yaml](configs/trado_multinode_eval.yaml)

</details>



This document explains the generation algorithms and sampling strategies used for inference with diffusion language models in the TraceRL framework. It covers the block diffusion generation process, static versus dynamic sampling approaches, remasking strategies, and configuration parameters that control generation behavior.

For information about running model evaluations that use these strategies, see [Model Evaluation](#6.1). For details about the underlying model architectures that support these generation methods, see [Model Architectures](#3.1).

## Block Diffusion Generation Algorithm

The core generation algorithm is implemented in the `block_diffusion_generate()` function, which performs iterative denoising of masked tokens in blocks. This approach enables parallel generation within blocks while maintaining causal dependencies between blocks.

### Generation Flow

```mermaid
graph TD
    A["Input Prompt"] --> B["Initialize sequence with masks"]
    B --> C["Prefill Stage:<br/>Process known tokens"]
    C --> D["Block Processing Loop"]
    
    D --> E["Current Block:<br/>All tokens masked initially"]
    E --> F["Denoising Steps Loop"]
    
    F --> G["Forward Pass:<br/>model(cur_x, attention_mask, position_ids)"]
    G --> H["Sample Tokens:<br/>sample_with_temperature_topk_topp()"]
    H --> I["Apply Remasking Strategy"]
    
    I --> J{"All tokens<br/>unmasked?"}
    J -->|No| F
    J -->|Yes| K["Store KV Cache:<br/>store_kv=True"]
    
    K --> L{"More blocks<br/>to process?"}
    L -->|Yes| D
    L -->|No| M["Return Generated Sequence"]
    
    style G fill:#f9f9f9
    style H fill:#f9f9f9
    style I fill:#f9f9f9
```

The algorithm processes generation in two main phases:

**Prefill Stage**: Known tokens from the prompt are processed to populate the KV cache up to complete blocks.

**Decode Stage**: Each remaining block undergoes iterative denoising, where masked tokens are gradually replaced with generated content over multiple denoising steps.

Sources: [generate.py:59-195](), [README.md:80-96]()

### Block Structure and Attention

```mermaid
graph LR
    subgraph "Block Organization"
        A["Block 0<br/>(Prompt)"] --> B["Block 1"]
        B --> C["Block 2"] 
        C --> D["Block N"]
    end
    
    subgraph "Attention Pattern"
        E["Token can attend to:<br/>- All tokens in current block<br/>- All tokens in previous blocks<br/>- No tokens in future blocks"]
    end
    
    subgraph "Generation Process"
        F["Each block starts fully masked"] --> G["Iterative denoising<br/>over multiple steps"]
        G --> H["Tokens unmasked based<br/>on sampling strategy"]
    end
    
    A -.-> E
    B -.-> E
    C -.-> E
    D -.-> E
```

The block attention mechanism ensures causal dependencies while enabling parallel processing within blocks. The `block_diffusion_attention_mask` creates a lower triangular pattern at the block level.

Sources: [generate.py:84-89](), [generate.py:117-123]()

## Sampling Strategies: Static vs Dynamic

The framework supports two primary sampling approaches that determine how many tokens to unmask at each denoising step.

### Static Sampling

Static sampling unmasks a fixed number of tokens at each step, calculated by dividing the block length by the number of denoising steps.

```mermaid
graph TD
    A["Block Length: 8<br/>Denoising Steps: 4"] --> B["get_num_transfer_tokens()"]
    B --> C["Step 0: 2 tokens<br/>Step 1: 2 tokens<br/>Step 2: 2 tokens<br/>Step 3: 2 tokens"]
    C --> D["Predictable, uniform progress"]
    
    E["Block Length: 8<br/>Denoising Steps: 3"] --> F["get_num_transfer_tokens()"]
    F --> G["Step 0: 3 tokens<br/>Step 1: 3 tokens<br/>Step 2: 2 tokens"]
    G --> H["Handles remainder distribution"]
```

The `get_num_transfer_tokens()` function ensures even distribution of tokens across steps, with any remainder distributed to earlier steps.

Sources: [generate.py:51-56](), [README.md:141]()

### Dynamic Sampling

Dynamic sampling unmasks tokens based on confidence thresholds, potentially unmasking all high-confidence tokens in a single step for faster generation.

| Strategy | Behavior | Performance |
|----------|----------|-------------|
| Static | Fixed tokens per step | Predictable timing |
| Dynamic | Confidence-based unmasking | Faster for high-confidence generations |

Dynamic sampling is particularly effective when models generate high-confidence tokens early in the denoising process.

Sources: [README.md:143](), [generate.py:173-184]()

## Remasking Strategies

The framework implements three remasking strategies that determine which tokens to unmask at each denoising step.

### Sequential Strategy

```mermaid
graph LR
    A["[MASK] [MASK] [MASK] [MASK]"] --> B["Step 0"]
    B --> C["[TOKEN] [MASK] [MASK] [MASK]"]
    C --> D["Step 1"] 
    D --> E["[TOKEN] [TOKEN] [MASK] [MASK]"]
    E --> F["Step 2"]
    F --> G["[TOKEN] [TOKEN] [TOKEN] [MASK]"]
    G --> H["Step 3"]
    H --> I["[TOKEN] [TOKEN] [TOKEN] [TOKEN]"]
```

Sequential strategy unmasks tokens from left to right in a deterministic order, finding the first masked token and unmasking the required number of consecutive tokens.

Sources: [generate.py:153-163]()

### Low Confidence Static Strategy

This strategy selects the tokens with the lowest confidence scores (highest uncertainty) for unmasking, maintaining a fixed number of tokens per step.

```mermaid
graph TD
    A["Compute token probabilities<br/>for all masked positions"] --> B["Extract confidence scores<br/>for masked tokens only"]
    B --> C["torch.topk() to select<br/>lowest confidence tokens"]
    C --> D["Unmask selected tokens<br/>(fixed count per step)"]
    
    E["confidence = torch.where(mask_index, x0_p, -torch.inf)"]
    F["torch.topk(confidence, num_transfer_tokens)"]
    
    style E fill:#f9f9f9
    style F fill:#f9f9f9
```

The strategy uses `torch.where()` to mask out non-masked positions with `-torch.inf`, ensuring only masked tokens are considered for selection.

Sources: [generate.py:165-171]()

### Low Confidence Dynamic Strategy

The most sophisticated strategy that combines confidence thresholding with fallback to static selection.

```mermaid
flowchart TD
    A["Compute confidence scores<br/>for masked tokens"] --> B{"High confidence tokens ≥<br/>required count?"}
    
    B -->|Yes| C["Unmask all tokens above<br/>confidence_threshold"]
    B -->|No| D["Fall back to static:<br/>unmask lowest confidence tokens"]
    
    C --> E["Dynamic unmasking<br/>(variable count)"]
    D --> F["Static unmasking<br/>(fixed count)"]
    
    G["high_conf_mask = confidence > confidence_threshold<br/>if num_high_confidence ≥ num_transfer_tokens:<br/>    use high_conf_mask<br/>else:<br/>    use torch.topk()"]
    
    style G fill:#f9f9f9
```

This strategy enables faster generation when the model produces many high-confidence tokens, while ensuring progress when confidence is low.

Sources: [generate.py:173-184]()

## Generation Parameters

### Sampling Parameters

The `sample_with_temperature_topk_topp()` function controls token selection through several parameters:

| Parameter | Effect | Typical Values |
|-----------|--------|----------------|
| `temperature` | Controls randomness (lower = more deterministic) | 0.7-1.0 |
| `top_k` | Limits vocabulary to top-k tokens (0 = no limit) | 0, 40, 50 |
| `top_p` | Nucleus sampling threshold | 0.9-1.0 |

### Block Configuration

| Parameter | Purpose | Impact |
|-----------|---------|--------|
| `block_length` | Tokens per block | Affects parallelism vs memory |
| `denoising_steps` | Iterations per block | Quality vs speed tradeoff |
| `gen_length` | Total tokens to generate | Output length control |

### Confidence Parameters

For dynamic sampling strategies:

- `confidence_threshold`: Minimum probability for dynamic unmasking (typically 0.85-0.95)
- `remasking_strategy`: Choice of unmasking algorithm

Sources: [generate.py:31-48](), [generate.py:60-73](), [README.md:80-88]()

## Configuration Examples

### Basic Generation Configuration

```yaml
# Static sampling with sequential strategy
generation:
  block_length: 4
  denoising_steps: 4
  temperature: 1.0
  top_k: 0
  top_p: 1.0
  remasking_strategy: "sequential"
```

### Dynamic Sampling Configuration

```yaml
# Dynamic sampling with confidence-based strategy
generation:
  block_length: 4
  denoising_steps: 4
  temperature: 1.0
  remasking_strategy: "low_confidence_dynamic"
  confidence_threshold: 0.9
```

### Usage in Code

The generation function integrates all these strategies:

```python
output_ids = block_diffusion_generate(
    model=model,
    prompt=tokens,
    mask_id=151669,
    gen_length=200,
    block_length=4, 
    denoising_steps=4,
    temperature=1.0,
    top_k=0, 
    top_p=1.0,
    remasking_strategy="low_confidence_dynamic",
    confidence_threshold=0.9
)
```

Sources: [README.md:80-89](), [generate.py:60-72]()

## Performance Considerations

### Strategy Selection Guidelines

| Use Case | Recommended Strategy | Rationale |
|----------|---------------------|-----------|
| Maximum quality | `low_confidence_static` | Consistent denoising progress |
| Balanced quality/speed | `low_confidence_dynamic` | Adaptive to model confidence |
| Predictable timing | `sequential` | Deterministic unmasking order |
| Interactive applications | Dynamic sampling | Faster when model is confident |

### Memory and Computation

- **Block Length**: Larger blocks increase memory usage but improve parallelism
- **Denoising Steps**: More steps improve quality but increase latency
- **KV Cache**: Stored only after complete block processing to optimize memory

The framework uses `store_kv=True` only when a block is fully processed, and `store_kv=False` during intermediate denoising steps.

Sources: [generate.py:128-133](), [generate.py:137-142]()

---

# Page: Tools & Utilities

# Tools & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/readme.md](data/readme.md)
- [eval.py](eval.py)
- [multinode_eval.py](multinode_eval.py)
- [multinode_rl.py](multinode_rl.py)
- [rl.py](rl.py)

</details>



This document provides a reference for utility scripts and tools in the dLLM-RL framework. These utilities orchestrate training, evaluation, data processing, and distributed execution workflows. The framework provides both single-node and multi-node variants of orchestration scripts, along with data management tools for dataset acquisition and preprocessing.

For detailed information on orchestration script internals, see [Orchestration Scripts](#7.1). For data processing and dataset management, see [Data Processing Scripts](#7.2).

## Utility Script Landscape

The framework provides five primary categories of utility scripts that coordinate different aspects of the training and evaluation pipeline:

```mermaid
graph TB
    subgraph "Single-Node Orchestration"
        RL_PY["rl.py<br/>RL training orchestration<br/>subprocess.run execution"]
        EVAL_PY["eval.py<br/>Evaluation orchestration<br/>sample → execute → reward"]
    end
    
    subgraph "Multi-Node Orchestration"
        MN_RL["multinode_rl.py<br/>Distributed RL training<br/>SSH coordination"]
        MN_EVAL["multinode_eval.py<br/>Distributed evaluation<br/>run_remote_async"]
    end
    
    subgraph "Data Management"
        DOWNLOAD["download_data.py<br/>Dataset acquisition<br/>--dataset parameter"]
        PREPROCESS["preprocess_sft.ipynb<br/>SFT data transformation<br/>JSON formatting"]
    end
    
    subgraph "Execution Targets"
        SAMPLE_DIR["sample/<br/>*_sample.py<br/>*_rl_rollout.py"]
        REWARD_DIR["reward/<br/>reward.py, execute.py<br/>rl_reward.py, rl_execute.py"]
        TRAIN_DIR["train/<br/>rl_*.py<br/>train_*_policy.py<br/>train_*_value.py"]
    end
    
    subgraph "Configuration System"
        YAML["configs/*.yaml<br/>OmegaConf.load<br/>OmegaConf.merge"]
    end
    
    RL_PY --> YAML
    EVAL_PY --> YAML
    MN_RL --> YAML
    MN_EVAL --> YAML
    
    RL_PY --> SAMPLE_DIR
    RL_PY --> REWARD_DIR
    RL_PY --> TRAIN_DIR
    
    EVAL_PY --> SAMPLE_DIR
    EVAL_PY --> REWARD_DIR
    
    MN_RL --> SAMPLE_DIR
    MN_RL --> REWARD_DIR
    MN_RL --> TRAIN_DIR
    
    MN_EVAL --> SAMPLE_DIR
    MN_EVAL --> REWARD_DIR
    
    DOWNLOAD -.provides.-> PREPROCESS
```

**Utility Script Categories**

| Category | Single-Node | Multi-Node | Purpose |
|----------|-------------|------------|---------|
| RL Training | `rl.py` | `multinode_rl.py` | Orchestrate sample→execute→reward→train pipeline |
| Evaluation | `eval.py` | `multinode_eval.py` | Orchestrate sample→execute→reward for benchmarks |
| Data Acquisition | `download_data.py` | N/A | Download training/evaluation datasets |
| Data Preprocessing | `preprocess_sft.ipynb` | N/A | Transform SFT data to required JSON format |

Sources: [rl.py:1-214](), [multinode_rl.py:1-400](), [eval.py:1-92](), [multinode_eval.py:1-198](), [data/readme.md:1-84]()

## Configuration Loading Pattern

All orchestration scripts follow a consistent pattern for loading and merging configuration from YAML files and command-line arguments using OmegaConf:

```mermaid
graph LR
    CLI["CLI Arguments<br/>OmegaConf.from_cli"]
    YAML_FILE["YAML Config File<br/>OmegaConf.load"]
    MERGE["OmegaConf.merge<br/>yaml_conf, cli_conf"]
    CONFIG["Merged Config<br/>DictConfig object"]
    
    CLI --> MERGE
    YAML_FILE --> MERGE
    MERGE --> CONFIG
    
    subgraph "Config Access Patterns"
        DIRECT["config.model.model_base<br/>config.experiment.project"]
        SELECT["OmegaConf.select<br/>default=MISSING<br/>optional parameter detection"]
    end
    
    CONFIG --> DIRECT
    CONFIG --> SELECT
```

**Common Configuration Loading Function**

All scripts implement the same `get_config()` pattern:

```python
def get_config():
    cli_conf = OmegaConf.from_cli()              # Parse CLI args
    yaml_conf = OmegaConf.load(cli_conf.config)  # Load YAML file
    conf = OmegaConf.merge(yaml_conf, cli_conf)  # CLI overrides YAML
    return conf
```

This pattern appears in:
- [rl.py:7-11]() - Single-node RL orchestration
- [multinode_rl.py:22-25]() - Multi-node RL orchestration
- [eval.py:7-11]() - Single-node evaluation
- [multinode_eval.py:26-29]() - Multi-node evaluation

**Optional Parameter Detection**

Scripts check for optional configuration parameters using `OmegaConf.select()` with `MISSING` default:

```python
from omegaconf import MISSING

# Check if value model is configured
if OmegaConf.select(config, "model.value_base_model", default=MISSING) is not MISSING:
    have_value_model = True

# Check if process reward model is configured
if OmegaConf.select(config, "model.process_reward_model", default=MISSING) is not MISSING:
    is_process_reward = True
```

This pattern enables conditional execution paths based on optional configuration parameters.

Sources: [rl.py:7-11, 20-24, 155-158](), [multinode_rl.py:22-25, 294-298, 342-345](), [eval.py:7-11](), [multinode_eval.py:26-29]()

## Subprocess Execution Patterns

Orchestration scripts use `subprocess.run()` to execute pipeline components. The framework implements distinct patterns for single-node and multi-node execution:

```mermaid
graph TB
    subgraph "Single-Node Pattern"
        SINGLE_RUN["subprocess.run<br/>shell=True, check=True<br/>cwd parameter for directory"]
    end
    
    subgraph "Multi-Node Pattern"
        LOCAL_ASYNC["run_local_async<br/>subprocess.Popen<br/>bash -lc command"]
        REMOTE_ASYNC["run_remote_async<br/>ssh root@host<br/>subprocess.Popen"]
        WAIT["process.wait<br/>synchronize all nodes"]
        
        LOCAL_ASYNC --> WAIT
        REMOTE_ASYNC --> WAIT
    end
    
    subgraph "Command Structure"
        PYTHON_CMD["python script.py<br/>config=../configs/project.yaml<br/>experiment.param=value"]
        ACCEL_CMD["accelerate launch<br/>--num_machines, --machine_rank<br/>--main_process_ip, --main_process_port<br/>--config_file deepspeed.yaml"]
    end
    
    SINGLE_RUN --> PYTHON_CMD
    LOCAL_ASYNC --> PYTHON_CMD
    LOCAL_ASYNC --> ACCEL_CMD
    REMOTE_ASYNC --> PYTHON_CMD
    REMOTE_ASYNC --> ACCEL_CMD
```

**Single-Node Execution**

The [rl.py]() script uses `subprocess.run()` with working directory changes:

```python
subprocess.run(
    f'python {script_name} '
    f'config=../configs/{project_name}.yaml '
    f'experiment.current_epoch={i} ',
    shell=True,
    cwd='sample',  # Execute in sample/ directory
    check=True,     # Raise exception on failure
)
```

Examples:
- [rl.py:60-71]() - Sample phase execution
- [rl.py:78-89]() - Reward phase execution
- [rl.py:136-148]() - Training phase with accelerate launch

**Multi-Node Execution**

The [multinode_rl.py]() script implements async SSH coordination:

```python
def run_local_async(cmd: str) -> subprocess.Popen:
    return subprocess.Popen(f"bash -lc {shlex.quote(cmd)}", shell=True)

def run_remote_async(host: str, cmd: str) -> subprocess.Popen:
    ssh_cmd = f'ssh root@{host} "bash -lc {shlex.quote(cmd)}"'
    return subprocess.Popen(ssh_cmd, shell=True)

# Execute on all nodes in parallel
procs = []
for idx, host in enumerate(worker_hosts):
    if idx == 0:
        procs.append(run_local_async(command))
    else:
        procs.append(run_remote_async(host, command))
for p in procs:
    p.wait()  # Synchronize completion
```

This pattern enables parallel execution across multiple nodes with synchronization barriers.

Sources: [rl.py:60-71, 78-89, 136-148](), [multinode_rl.py:7-19, 84-113]()

## Model-Specific Script Routing

Orchestration scripts dynamically select execution targets based on the `model_base` configuration parameter:

```mermaid
graph TB
    MODEL_BASE["config.model.model_base<br/>dream | llada | mmada | sdar | trado"]
    
    subgraph "Sample/Rollout Scripts"
        DREAM_ROLL["dream_rl_rollout.py"]
        LLADA_ROLL["llada_rl_rollout.py"]
        SDAR_ROLL["sdar_rl_rollout.py"]
        TRADO_ROLL["trado_rl_rollout.py"]
    end
    
    subgraph "Training Scripts"
        DREAM_TRAIN["rl_dream.py"]
        LLADA_TRAIN["rl_llada.py<br/>rl_mmada.py"]
        SDAR_TRAIN["rl_sdar.py<br/>train_sdar_policy.py<br/>train_sdar_value.py"]
        TRADO_TRAIN["rl_trado.py<br/>train_trado_policy.py<br/>train_trado_value.py"]
    end
    
    subgraph "Evaluation Scripts"
        DREAM_EVAL["dream_sample.py"]
        LLADA_EVAL["llada_sample.py"]
        SDAR_EVAL["sdar_sample.py"]
        TRADO_EVAL["trado_sample.py"]
    end
    
    MODEL_BASE -->|"dream"| DREAM_ROLL
    MODEL_BASE -->|"llada/mmada"| LLADA_ROLL
    MODEL_BASE -->|"sdar"| SDAR_ROLL
    MODEL_BASE -->|"trado"| TRADO_ROLL
    
    MODEL_BASE -->|"dream"| DREAM_TRAIN
    MODEL_BASE -->|"llada/mmada"| LLADA_TRAIN
    MODEL_BASE -->|"sdar"| SDAR_TRAIN
    MODEL_BASE -->|"trado"| TRADO_TRAIN
    
    MODEL_BASE -->|"dream"| DREAM_EVAL
    MODEL_BASE -->|"llada"| LLADA_EVAL
    MODEL_BASE -->|"sdar"| SDAR_EVAL
    MODEL_BASE -->|"trado"| TRADO_EVAL
```

**Script Selection Logic**

The orchestration scripts implement conditional routing:

```python
model_base = config.model.model_base

# Sample phase routing
if model_base == "dream":
    script_name = "dream_rl_rollout.py"
elif model_base == "llada" or model_base == "mmada":
    script_name = "llada_rl_rollout.py"
elif model_base == "sdar":
    script_name = "sdar_rl_rollout.py"
elif model_base == "trado":
    script_name = "trado_rl_rollout.py"

# Training phase routing with target specification
if target == "policy":
    if model_base == "sdar":
        script_name = "train_sdar_policy.py"
    elif model_base == "trado":
        script_name = "train_trado_policy.py"
elif target == "value":
    if model_base == "sdar":
        script_name = "train_sdar_value.py"
    elif model_base == "trado":
        script_name = "train_trado_value.py"
```

This routing pattern appears in:
- [rl.py:51-71]() - Sample phase
- [rl.py:114-148]() - Training phase
- [eval.py:23-56]() - Evaluation
- [multinode_rl.py:84-113, 167-217]() - Multi-node variants

Sources: [rl.py:18, 51-71, 114-148](), [eval.py:23-56](), [multinode_rl.py:84-113, 167-217]()

## Pipeline Orchestration Flow

The RL training and evaluation orchestration follows a consistent multi-stage pipeline:

```mermaid
graph TB
    START["Start Orchestration<br/>load config<br/>detect optional features"]
    
    INIT_CHECK{"start_from_scratch?"}
    INIT["Initialize Project<br/>create results directory<br/>begin_with result files<br/>init_value_model if needed"]
    
    EPOCH_LOOP["Epoch Loop<br/>while i <= total_step"]
    
    SAMPLE["Sample Phase<br/>call sample function<br/>node_index parameter<br/>for multi-node"]
    
    CODE_CHECK{"is_code_task?"}
    EXECUTE["Execute Phase<br/>call execute function<br/>validate code outputs"]
    
    PROC_CHECK{"is_process_reward?"}
    PROC_REWARD["Process Reward Pipeline<br/>rl_process_divide_data.py<br/>llm_process_reward.py<br/>rl_process_reward.py"]
    REWARD["Reward Phase<br/>rl_reward.py or<br/>rl_code_reward.py"]
    
    AGG_CHECK{"Multi-node?"}
    AGGREGATE["Aggregate Phase<br/>rl_aggregate_data.py<br/>collect from all nodes"]
    
    VALUE_CHECK{"have_value_model?"}
    TRAIN_VALUE["Train Value Model<br/>train_*_value.py<br/>GAE computation"]
    TRAIN_POLICY["Train Policy<br/>train_*_policy.py or<br/>rl_*.py"]
    
    EVAL_CHECK{"i % eval_every == 0?"}
    EVAL_LOOP["Evaluation Loop<br/>multiple strategies<br/>remasking_strategy list"]
    
    NEXT_EPOCH["i += 1"]
    
    START --> INIT_CHECK
    INIT_CHECK -->|"yes"| INIT
    INIT_CHECK -->|"no"| EPOCH_LOOP
    INIT --> EPOCH_LOOP
    
    EPOCH_LOOP --> SAMPLE
    SAMPLE --> CODE_CHECK
    CODE_CHECK -->|"yes"| EXECUTE
    CODE_CHECK -->|"no"| AGG_CHECK
    EXECUTE --> AGG_CHECK
    
    AGG_CHECK -->|"yes"| AGGREGATE
    AGG_CHECK -->|"no"| PROC_CHECK
    AGGREGATE --> PROC_CHECK
    
    PROC_CHECK -->|"yes"| PROC_REWARD
    PROC_CHECK -->|"no"| REWARD
    PROC_REWARD --> VALUE_CHECK
    REWARD --> VALUE_CHECK
    
    VALUE_CHECK -->|"yes"| TRAIN_VALUE
    VALUE_CHECK -->|"no"| TRAIN_POLICY
    TRAIN_VALUE --> TRAIN_POLICY
    
    TRAIN_POLICY --> EVAL_CHECK
    EVAL_CHECK -->|"yes"| EVAL_LOOP
    EVAL_CHECK -->|"no"| NEXT_EPOCH
    EVAL_LOOP --> NEXT_EPOCH
    
    NEXT_EPOCH --> EPOCH_LOOP
```

**Key Pipeline Components**

| Phase | Function | Executed Scripts | Purpose |
|-------|----------|-----------------|---------|
| Sample | `sample(i, type)` | `*_rl_rollout.py` | Generate model responses |
| Execute | `execute(i, type)` | `rl_execute.py` | Validate code outputs |
| Aggregate | `aggregate(i, type)` | `rl_aggregate_data.py` | Collect multi-node results |
| Reward | `reward(i, type, is_code_task)` | `rl_reward.py`, `rl_code_reward.py` | Calculate outcome rewards |
| Process Reward | `process_reward(i)` | `rl_process_divide_data.py`, `llm_process_reward.py`, `rl_process_reward.py` | Fine-grained step rewards |
| Train | `train(i, target)` | `rl_*.py`, `train_*_policy.py`, `train_*_value.py` | Update model weights |

**Conditional Execution Logic**

The orchestration implements several conditional paths:

1. **Code Task Execution**: [rl.py:150-153, 166-167]()
   ```python
   if config.dataset.data_type == "code":
       is_code_task = True
       execute(i, "train")  # Run after sampling
   ```

2. **Process Reward Pipeline**: [rl.py:155-172]()
   ```python
   if OmegaConf.select(config, "model.process_reward_model", default=MISSING) is not MISSING:
       process_reward(i)  # Fine-grained rewards
   else:
       reward(i, "train", is_code_task)  # Outcome rewards
   ```

3. **Value Model Training**: [rl.py:174-178]()
   ```python
   if have_value_model:
       train(i, target="value")   # Train critic first
       train(i, target="policy")  # Then train actor
   else:
       train(i, target=None)  # Direct policy optimization
   ```

4. **Periodic Evaluation**: [rl.py:180-209]()
   ```python
   if i % config.experiment.eval_every == 0:
       # Run evaluation with multiple strategies
       for remasking_strategy in remasking_strategy_list:
           sample(i, "evaluation", ...)
           reward(i, "evaluation", ...)
   ```

Sources: [rl.py:41-49, 51-89, 92-111, 114-148, 150-210](), [multinode_rl.py:84-146, 167-272, 347-399]()

## Multi-Node Coordination Utilities

Multi-node orchestration scripts implement distributed coordination using SSH and environment-based node discovery:

```mermaid
graph TB
    subgraph "Node Discovery"
        ENV_VARS["Environment Variables<br/>MLP_WORKER_0_HOST<br/>MLP_WORKER_1_HOST<br/>...<br/>MLP_WORKER_N_HOST"]
        WORKER_HOSTS["worker_hosts list<br/>extracted from env<br/>indexed 0 to num_node-1"]
        ENV_VARS --> WORKER_HOSTS
    end
    
    subgraph "Initialization"
        INIT_BASH["make_init_bash<br/>HTTP_PROXY setup<br/>HF_HOME setup<br/>conda envs_dirs"]
        INIT_HOSTS["init_hosts<br/>run_remote for each host<br/>execute init script"]
        SLEEP["time.sleep<br/>30s initial<br/>10s after init"]
        INIT_BASH --> INIT_HOSTS
        INIT_HOSTS --> SLEEP
    end
    
    subgraph "Parallel Execution"
        ENV_PREFIX["env_prefix<br/>source ~/.bashrc<br/>source activate env_name"]
        
        MAIN_NODE["Main Node idx=0<br/>run_local_async<br/>MLP_ROLE_INDEX=0"]
        WORKER_NODES["Worker Nodes idx>0<br/>run_remote_async<br/>SSH to host"]
        
        PROCS["procs list<br/>collect Popen objects"]
        WAIT["for p in procs:<br/>p.wait()<br/>synchronization barrier"]
        
        ENV_PREFIX --> MAIN_NODE
        ENV_PREFIX --> WORKER_NODES
        MAIN_NODE --> PROCS
        WORKER_NODES --> PROCS
        PROCS --> WAIT
    end
    
    subgraph "Aggregation"
        AGGREGATE_FUNC["aggregate function<br/>run on main node only<br/>rl_aggregate_data.py"]
    end
    
    WORKER_HOSTS --> INIT_HOSTS
    WORKER_HOSTS --> MAIN_NODE
    WORKER_HOSTS --> WORKER_NODES
    WAIT --> AGGREGATE_FUNC
```

**Node Initialization Script Generation**

The [multinode_rl.py:33-57]() function generates bash initialization commands:

```python
def make_init_bash(cfg) -> str:
    sc = cfg.system 
    http_proxy  = sc.HTTP_PROXY
    https_proxy = sc.HTTP_PROXY
    hf_home     = sc.HF_HOME
    envs_dir    = sc.envs_dir

    lines = []
    lines.append("set -e")
    if http_proxy is not None:
        lines.append(f"echo 'export HTTP_PROXY={http_proxy}' >> ~/.bashrc")
    if https_proxy is not None:
        lines.append(f"echo 'export HTTPS_PROXY={https_proxy}' >> ~/.bashrc")
    if hf_home is not None:
        lines.append(f"echo 'export HF_HOME={hf_home}' >> ~/.bashrc")
    if envs_dir is not None:
        lines.append(f"conda config --append envs_dirs {envs_dir} || true")
    lines.append("echo 'source ~/.bashrc' >> ~/.bash_profile")
    
    return "\n".join(lines)
```

**Environment Prefix for Remote Execution**

All remote commands are prefixed with environment activation:

```python
def env_prefix() -> str:
    return (
        "source ~/.bashrc && "
        f"source activate {env_name} && "
    )
```

This ensures that each remote command executes in the correct conda environment with proper environment variables.

**Parallel Execution with Synchronization**

The standard pattern for parallel execution across nodes:

```python
procs = []
for idx, host in enumerate(worker_hosts):
    full_cmd = env_prefix() + command_body
    if idx == 0:
        procs.append(run_local_async(full_cmd))
    else:
        procs.append(run_remote_async(host, full_cmd))
for p in procs:
    p.wait()  # Block until all complete
```

This pattern appears in:
- [multinode_rl.py:84-113]() - Sample phase
- [multinode_rl.py:116-133]() - Execute phase
- [multinode_rl.py:167-217]() - Training phase
- [multinode_eval.py:88-113]() - Evaluation sampling

**Node-Specific Parameters**

Scripts pass `experiment.node_index={idx}` to enable data partitioning:

```python
body = (
    f"cd {BASE_DIR}/sample && "
    f"python {script_name} "
    f"config=../configs/{project}.yaml "
    f"experiment.node_index={idx}"  # Partition data by node
)
```

This allows each node to process a different subset of the data in parallel.

Sources: [multinode_rl.py:7-19, 33-57, 69-113, 116-133, 136-145, 167-217, 285-332](), [multinode_eval.py:11-29, 36-60, 74-113, 116-140]()

## Data Management Utilities

The framework provides utilities for dataset acquisition and preprocessing:

**Dataset Download**

The [download_data.py]() script supports multiple datasets:

```bash
# Evaluation datasets
python download_data.py --dataset MATH500
python download_data.py --dataset GSM8K
python download_data.py --dataset AIME2024
python download_data.py --dataset LiveCodeBench
python download_data.py --dataset LiveBench
python download_data.py --dataset MBPP
python download_data.py --dataset HumanEval

# RL training datasets
python download_data.py --dataset MATH_train
python download_data.py --dataset PrimeIntellect

# SFT datasets
python download_data.py --dataset demon_openr1math
```

**Dataset Categories**

| Dataset Type | Examples | Processing Required | Usage |
|--------------|----------|---------------------|-------|
| Evaluation | MATH500, GSM8K, LiveCodeBench | None | Direct usage in eval |
| RL Training | MATH_train, PrimeIntellect | None | Direct usage in RL |
| SFT Training | demon_openr1math | Yes - `preprocess_sft.ipynb` | Transform to required format |

**Required JSON Fields**

All datasets must contain specific fields based on task type:

**Math/General Tasks**:
- `question`: Task description
- `ground_truth_answer`: Final ground-truth answer

**Coding Tasks**:
- `question`: Coding task description
- `test_time_limit`: Execution time limit (typically 1)
- `test_method`: `"function"` or `"stdio"`

For `function` test method:
- `test_list`: List of assert statements
- `Prefix`: Function prefix (for MBPP/HumanEval)

For `stdio` test method:
- `test_input`: List of input strings
- `test_output`: List of expected output strings (same length as `test_input`)

**Multimodal Data**

Multimodal datasets require additional configuration:
- Store images in unified directory (e.g., `data/images/`)
- Set `image_root` in YAML config to image directory path
- System automatically joins `image_root` with image paths from JSON

Example datasets:
- `data/sft_test_v.json` - SFT data example
- `data/SEEDBench_IMG_32.json` - RL/Eval data example

Sources: [data/readme.md:1-84]()

## Result File Management

Orchestration scripts create and manage result files for tracking training and evaluation metrics:

```python
def begin_with(file_name):
    with open(file_name, "w") as f:
        f.write("")  # Create empty file

# Initialize result files at start
if start_from_scratch:
    os.makedirs(f"{project_name}/results", exist_ok=True)
    optimized_model = "../" + project_name + "/ckpt/" + config.model.optimized_name
    
    # Create result files
    begin_with(f"{project_name}/results/results-rl-" + 
               optimized_model.replace("/", ".") + "-" + 
               config.dataset.train_dataset + ".txt")
    
    begin_with(f"{project_name}/results/results-eval-" + 
               optimized_model.replace("/", ".") + "-" + 
               config.dataset.train_dataset + ".txt")
    
    # Create value model result file if applicable
    if have_value_model:
        optimized_value_model = "../" + project_name + "/ckpt/" + config.model.optimized_value_name
        begin_with(f"{project_name}/results/results-rl-" + 
                   optimized_value_model.replace("/", ".") + "-" + 
                   config.dataset.train_dataset + ".txt")
```

Result files follow the naming pattern:
- `results-rl-<model_path>-<dataset>.txt` - Training results
- `results-eval-<model_path>-<dataset>.txt` - Evaluation results

The `optimized_model.replace("/", ".")` converts path separators to dots for filesystem compatibility.

Sources: [rl.py:26-49](), [multinode_rl.py:27-331]()

---

# Page: Orchestration Scripts

# Orchestration Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval.py](eval.py)
- [eval_v.py](eval_v.py)
- [multinode_eval.py](multinode_eval.py)
- [multinode_eval_v.py](multinode_eval_v.py)
- [multinode_rl.py](multinode_rl.py)
- [multinode_rl_v.py](multinode_rl_v.py)
- [rl.py](rl.py)
- [rl_v.py](rl_v.py)

</details>



This page documents the main orchestration scripts that coordinate training and evaluation workflows across the TraceRL framework. These scripts serve as the primary entry points for running experiments and handle configuration loading, workflow sequencing, and multi-node coordination.

For configuration details, see [Configuration System](#4). For specific training procedures, see [Training & Fine-tuning](#5). For evaluation workflows, see [Evaluation & Inference](#6).

## Overview

The orchestration layer consists of four main scripts that coordinate the entire training and evaluation pipeline:

| Script | Purpose | Execution Mode |
|--------|---------|----------------|
| `rl.py` | Reinforcement learning training | Single-node |
| `multinode_rl.py` | Reinforcement learning training | Multi-node distributed |
| `eval.py` | Model evaluation | Single-node |
| `multinode_eval.py` | Model evaluation | Multi-node distributed |

All orchestration scripts follow a common pattern: load configuration via OmegaConf, coordinate subprocess execution across different modules (`sample/`, `reward/`, `train/`), and handle model-specific adaptations based on the `model_base` parameter.

**Sources:** [rl.py:1-183](), [multinode_rl.py:1-327](), [eval.py:1-84](), [multinode_eval.py:1-196]()

## Configuration Loading and Management

### Configuration Merging

All orchestration scripts use a standardized configuration loading pattern that merges YAML files with command-line overrides:

```python
def get_config():
    cli_conf = OmegaConf.from_cli()
    yaml_conf = OmegaConf.load(cli_conf.config)
    conf = OmegaConf.merge(yaml_conf, cli_conf)
    return conf
```

This allows runtime parameter overrides via command-line arguments while maintaining YAML-based configuration management.

### Script Selection Logic

The orchestration scripts automatically select appropriate subprocess scripts based on the `model_base` configuration parameter:

| Model Base | Sample Script | Training Script |
|------------|---------------|-----------------|
| `sdar` | `sdar_rl_rollout.py` | `rl_sdar.py` |
| `dream` | `dream_rl_rollout.py` | `rl_dream.py` |
| `llada` | `llada_rl_rollout.py` | `rl_llada.py` |
| `mmada` | `llada_rl_rollout.py` | `rl_mmada.py` |

**Sources:** [rl.py:7-11](), [rl.py:52-57](), [rl.py:103-116](), [multinode_rl.py:22-25]()

## Single-Node Orchestration

### Training Workflow (`rl.py`)

The single-node RL training follows this sequence:

```mermaid
flowchart TD
    A["get_config()"] --> B["Check start_from_scratch"]
    B --> C["Initialize result files"]
    C --> D{"have_value_model?"}
    D -->|Yes| E["init_value_model()"]
    D -->|No| F["Start training loop"]
    E --> F
    F --> G["sample(i, 'train')"]
    G --> H{"is_code_task?"}
    H -->|Yes| I["execute(i, 'train')"]
    H -->|No| J["reward(i, 'train', is_code_task)"]
    I --> J
    J --> K{"have_value_model?"}
    K -->|Yes| L["train(i, 'value')"]
    L --> M["train(i, 'policy')"]
    K -->|No| N["train(i, None)"]
    M --> O{"i % eval_every == 0?"}
    N --> O
    O -->|Yes| P["Evaluation sequence"]
    O -->|No| Q["i += 1"]
    P --> Q
    Q --> R{"i <= total_step?"}
    R -->|Yes| G
    R -->|No| S["End"]
```

The training loop continues until `current_epoch` exceeds `total_step`, with periodic evaluation based on the `eval_every` parameter.

### Evaluation Workflow (`eval.py`)

The evaluation workflow is simpler and runs once:

```mermaid
flowchart TD
    A["get_config()"] --> B["Create results directory"]
    B --> C["sample(model_base)"]
    C --> D{"eval_type == 'code'?"}
    D -->|Yes| E["execute()"]
    D -->|No| F["reward()"]
    E --> F
    F --> G["End"]
```

**Sources:** [rl.py:13-182](), [eval.py:13-83]()

## Multi-Node Orchestration

### Environment Coordination

Multi-node scripts handle distributed execution through SSH coordination and environment setup:

```python
def make_init_bash(cfg) -> str:
    sc = cfg.system 
    http_proxy  = sc.HTTP_PROXY
    https_proxy = sc.HTTP_PROXY
    hf_home     = sc.HF_HOME
    envs_dir    = sc.envs_dir
```

The `init_hosts()` function ensures all worker nodes have consistent environment configuration before beginning distributed operations.

### Distributed Execution Pattern

Multi-node operations follow this pattern for each step:

```mermaid
flowchart TD
    A["Master node (rank 0)"] --> B["Get worker_hosts from environment"]
    B --> C["init_hosts(worker_hosts)"]
    C --> D["For each operation"]
    D --> E["Dispatch to all nodes"]
    E --> F["run_local_async() for rank 0"]
    E --> G["run_remote_async() for other ranks"]
    F --> H["Wait for all processes"]
    G --> H
    H --> I["Continue to next step"]
```

The coordination uses environment variables `MLP_WORKER_{i}_HOST` and `MLP_WORKER_{i}_PORT` to identify worker nodes and establish communication.

### Aggregation Step

Multi-node operations include an additional `aggregate()` step after distributed sampling:

1. `sample()` - distributed across all nodes
2. `execute()` - distributed (if code task)
3. `aggregate()` - master node combines results
4. `reward()` - master node calculates final rewards

**Sources:** [multinode_rl.py:33-57](), [multinode_rl.py:69-75](), [multinode_rl.py:84-111](), [multinode_rl.py:134-143]()

## Subprocess Coordination

### Accelerate Integration

Training steps use Accelerate for distributed training coordination:

```python
subprocess.run(
    f'accelerate launch '
    f'--num_machines {num_nodes} '
    f'--machine_rank {idx} '
    f'--main_process_ip {master_ip} '
    f'--main_process_port {master_port} '
    f'--config_file accelerate_configs/{ds_file}.yaml '
    f'train/{script_name} '
    f'config=configs/{project}.yaml '
    f'experiment.current_epoch={epoch}',
    shell=True,
    check=True,
)
```

### Value Model Handling

SDAR models support optional value model training through the `have_value_model` flag:

```python
from omegaconf import MISSING
if OmegaConf.select(config, "model.value_base_model", default=MISSING) is not MISSING:
    have_value_model = True
else:
    have_value_model = False
```

When enabled, training alternates between value model and policy model updates using `train_sdar_value.py` and `train_sdar_policy.py` respectively.

**Sources:** [rl.py:20-24](), [rl.py:117-129](), [rl.py:146-150](), [multinode_rl.py:188-209]()

## Model-Specific Adaptations

### Evaluation Parameter Handling

Different model architectures require different evaluation parameter configurations:

| Model Base | Parameters | Configuration Style |
|------------|------------|-------------------|
| `sdar` | `block_size`, `top_k`, `remasking_strategy` | Lists with paired indices |
| `dream`/`llada`/`mmada` | `block_size`, `remasking_strategy`, optional `top_k` | Lists with paired indices |

The orchestration scripts handle these differences in the evaluation loops:

```python
if model_base == "sdar":
    remasking_strategy_list = config.evaluation.remasking_strategy
    top_k_list = config.evaluation.top_k
    block_size = config.evaluation.block_size
    for j in range(len(remasking_strategy_list)):
        remasking_strategy = remasking_strategy_list[j]
        top_k = top_k_list[j]
        # ... call sample/reward with these parameters
else:
    block_size_list = config.evaluation.block_size
    remasking_strategy_list = config.evaluation.remasking_strategy
    # ... handle non-SDAR models
```

### Code vs Math Task Detection

The orchestration scripts automatically detect task type and include execution steps for code evaluation:

```python
if config.dataset.data_type == "code":
    is_code_task = True
else:
    is_code_task = False

# Later in workflow:
if is_code_task:
    execute(i, "train")
```

**Sources:** [rl.py:131-177](), [rl.py:52-69](), [rl.py:71-87](), [multinode_rl.py:154-178]()

---

# Page: Data Processing Scripts

# Data Processing Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/readme.md](data/readme.md)
- [reward/aggregate_data_v.py](reward/aggregate_data_v.py)
- [reward/math_utils_v.py](reward/math_utils_v.py)
- [reward/reward_v.py](reward/reward_v.py)
- [reward/rl_aggregate_data_v.py](reward/rl_aggregate_data_v.py)
- [reward/rl_reward_v.py](reward/rl_reward_v.py)
- [reward/rl_vprocess_divide_data.py](reward/rl_vprocess_divide_data.py)
- [reward/rl_vprocess_reward.py](reward/rl_vprocess_reward.py)

</details>



This document covers the data processing utilities provided by the TraceRL framework, which handle dataset acquisition and preprocessing for training and evaluation. These scripts prepare data for various model architectures and training methodologies supported by the framework.

For information about dataset configuration during training and evaluation, see [Data Management](#2.2). For details about specific model architectures that consume this processed data, see [Model Architectures](#3.1).

## Overview

The data processing pipeline consists of two main components:

1. **Dataset Download**: Automated downloading of training and evaluation datasets from HuggingFace Hub
2. **SFT Preprocessing**: Format conversion and prompt templating for supervised fine-tuning across different model families

## Dataset Download Utility

The framework provides a centralized script for downloading datasets from the Gen-Verse organization on HuggingFace Hub.

### Supported Datasets

The `download_data.py` script supports the following datasets:

| Dataset Type | Datasets | Split | Purpose |
|--------------|----------|-------|---------|
| Training | `PrimeIntellect`, `MATH_train`, `demon_openr1math` | train | Supervised fine-tuning |
| Math Evaluation | `MATH500`, `GSM8K`, `AIME2024` | test | Mathematical reasoning benchmarks |
| Code Evaluation | `LiveBench`, `LiveCodeBench`, `MBPP`, `HumanEval` | test | Code generation benchmarks |

### Download Process

The download utility follows this workflow:

```mermaid
flowchart TD
    A["command line input"] --> B["argparse.ArgumentParser"]
    B --> C{"dataset type check"}
    C -->|"training datasets"| D["split = 'train'"]
    C -->|"evaluation datasets"| E["split = 'test'"]
    D --> F["hf_hub_download()"]
    E --> F
    F --> G["Gen-Verse/{dataset}"]
    G --> H["{split}/{dataset}.json"]
    H --> I["shutil.copy()"]
    I --> J["./{dataset}.json"]
```

**Dataset Download Flow**

The script determines the appropriate data split based on dataset type [data/download_data.py:17-20]() and downloads from the standardized repository structure `Gen-Verse/{dataset}` [data/download_data.py:23-27]().

Sources: [data/download_data.py:1-28]()

## SFT Data Preprocessing

The supervised fine-tuning preprocessing pipeline transforms raw training data into model-specific prompt formats using the Jupyter notebook interface.

### Preprocessing Pipeline

```mermaid
flowchart TD
    A["raw_data.json"] --> B["json.load()"]
    B --> C["Template(system_prompts)"]
    C --> D["get_prompt()"]
    D --> E{"model family"}
    E -->|"Dream/DiffuCoder"| F["<|im_start|> format"]
    E -->|"LLaDA/MMaDA"| G["<|startoftext|> format"]
    E -->|"SDAR"| H["<|im_start|> format"]
    F --> I["response + eos_token"]
    G --> I
    H --> I
    I --> J["processed_data.append()"]
    J --> K["json.dump()"]
    K --> L["sft_{model_family}.json"]
```

**SFT Preprocessing Workflow**

### Model-Specific Prompt Templates

The preprocessing notebook defines distinct prompt templates for each supported model family:

#### Dream/DiffuCoder Models
```
<|im_start|>system\nYou are a helpful assistant.<|im_end|>\n<|im_start|>user\nYou need to put your final answer in \\boxed{}. This is the problem:\n{{problem}}<|im_end|>\n<|im_start|>assistant\n
```
EOS Token: `<|im_end|>` [data/preprocess_sft.ipynb:28-30]()

#### LLaDA/MMaDA Models
```
<|startoftext|><|start_header_id|>user<|end_header_id|>You need to put your final answer in \\boxed{}. This is the problem:\n{{problem}}<|eot_id|><|startoftext|><|start_header_id|>assistant<|end_header_id|>\n
```
EOS Token: `<|eot_id|>` [data/preprocess_sft.ipynb:32-34]()

#### SDAR Models
```
<|im_start|>user\nYou need to put your final answer in \\boxed{}. This is the problem:\n{{problem}}<|im_end|>\n<|im_start|>assistant\n
```
EOS Token: `<|im_end|>` [data/preprocess_sft.ipynb:36-41]()

### Data Transformation Process

The preprocessing pipeline implements the following transformations:

1. **Template Rendering**: Uses `jinja2.Template` to inject problem text into model-specific prompts [data/preprocess_sft.ipynb:44-45]()
2. **Response Formatting**: Appends appropriate EOS tokens to responses [data/preprocess_sft.ipynb:48-53]()
3. **Structure Conversion**: Transforms data into `{"prompt": ..., "response": ...}` format required by training scripts [data/preprocess_sft.ipynb:48-53]()

### Output Generation

The notebook generates model-specific SFT datasets with standardized naming conventions:

- `sft_openr1math_dream.json` - Dream/DiffuCoder format
- `sft_openr1math_llada.json` - LLaDA/MMaDA format  
- `sft_openr1math_sdar.json` - SDAR format

The output selection is controlled by commenting/uncommenting the appropriate file path [data/preprocess_sft.ipynb:64-67]().

Sources: [data/preprocess_sft.ipynb:1-92]()

## Data Format Specifications

### Raw Dataset Format
Input datasets follow a standardized JSON structure:
```json
[
  {
    "prompt": "problem description",
    "response": "solution text"
  }
]
```

### Processed SFT Format
Processed datasets maintain the same structure but with model-specific prompt templating:
```json
[
  {
    "prompt": "model_specific_template + problem",
    "response": "solution + eos_token"
  }
]
```

## Usage Examples

### Downloading Training Data
```bash
python data/download_data.py --dataset MATH_train
```

### Downloading Evaluation Data
```bash
python data/download_data.py --dataset MATH500
```

### Preprocessing for Different Models
The preprocessing notebook requires manual execution with appropriate template selection based on target model family. Users must uncomment the desired system prompt configuration and output file path before execution.

Sources: [data/download_data.py:6-14](), [data/preprocess_sft.ipynb:28-41](), [data/preprocess_sft.ipynb:64-67]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)

</details>



This page covers advanced configuration patterns, complex training scenarios, and troubleshooting techniques for the TraceRL framework. It focuses on sophisticated use cases that go beyond basic training and evaluation workflows.

For performance optimization techniques including KV-cache and JetEngine acceleration, see [Performance Optimization](#8.1). For multi-node deployment and scaling considerations, see [Distributed Deployment](#8.2).

## Advanced Configuration Patterns

The TraceRL framework supports sophisticated configuration scenarios that combine multiple training strategies, complex parameter relationships, and environment-specific customizations.

### Parameter Inheritance and Composition

The configuration system supports parameter references using the `${section.parameter}` syntax, enabling complex parameter relationships:

```yaml
rollout:
  max_gen_length: 1600
  
training:
  max_gen_length: ${rollout.max_gen_length}  # Inherits from rollout section
  
optimizer:
  params:
    learning_rate: 1e-6
    
lr_scheduler:
  params:
    learning_rate: ${optimizer.params.learning_rate}  # Inherits optimizer LR
```

This pattern ensures consistency across related parameters and simplifies configuration management for complex experiments.

**Sources:** [configs/multinode_rl_dream.yaml:79-80](), [configs/multinode_rl_dream.yaml:100]()

### Multi-Strategy Evaluation Configurations

Advanced evaluation scenarios can specify multiple strategies simultaneously using array configurations:

```yaml
evaluation:
  remasking_strategy: ["low_confidence_static", "low_confidence_dynamic"]
  block_size: [32, 4]  # Must match length of remasking_strategy
```

The framework validates that `len(remasking_strategy) == len(block_size)` and executes each combination sequentially during evaluation.

**Sources:** [configs/multinode_rl_dream.yaml:117](), [configs/multinode_rl_dream.yaml:120](), [configs/multinode_rl_dream.yaml:125]()

### Environment-Specific System Configuration

Multi-node configurations require careful environment variable management:

```mermaid
graph TD
    A["system config"] --> B["HTTP_PROXY setting"]
    A --> C["HF_HOME path"]
    A --> D["env_name specification"]
    A --> E["envs_dir path"]
    A --> F["base_dir working directory"]
    
    B --> G["Proxy configuration for<br/>model downloads"]
    C --> H["Hugging Face cache<br/>location management"]
    D --> I["Conda/virtual environment<br/>activation"]
    E --> J["Environment directory<br/>path resolution"]
    F --> K["Working directory<br/>base path setup"]
```

System Configuration Flow

The `system` section handles environment-specific requirements that vary across deployment scenarios:

- `HTTP_PROXY`: Required for networks with proxy restrictions
- `HF_HOME`: Absolute path for Hugging Face model cache
- `env_name`: Conda environment name for activation
- `envs_dir`: Custom environments directory if non-default
- `base_dir`: Absolute working directory path for the framework

**Sources:** [configs/multinode_rl_dream.yaml:8-13]()

## Complex Training Scenarios

### Multi-Method Training Combinations

The framework supports three distinct RL training methods that can be combined or alternated:

```mermaid
graph LR
    A["TraceRL"] --> D["Trajectory-aware<br/>value estimation"]
    B["random_masking"] --> E["PPO-style<br/>masking strategy"]
    C["coupled"] --> F["Complementary<br/>masking approach"]
    
    D --> G["training.method parameter"]
    E --> G
    F --> G
    
    G --> H["mask_times_per_sample: 35"]
    G --> I["lower_p: 0.1 / upper_p: 0.9"]
    G --> J["shrink: 8 / post_num: 0"]
```

Training Method Configuration

Each method uses shared parameters but implements different masking and reward strategies:

- `mask_times_per_sample`: Number of masking iterations per training sample
- `lower_p`/`upper_p`: Probability bounds for random masking operations
- `shrink`: Token shrinkage factor for iterative refinement
- `post_num`: Post-processing token count

**Sources:** [configs/multinode_rl_dream.yaml:73-78]()

### Advanced Rollout Configuration

Rollout generation for RL training involves sophisticated parameter tuning:

```yaml
rollout:
  num_task_per_step: 56        # Tasks processed per training step
  num_response_per_task: 8     # Multiple responses for diversity
  temperature: 0.8             # Sampling temperature
  alg_temp: 0                  # Algorithm-specific temperature
  pad_target_penalty: 1.0      # Penalty for padding tokens
  remasking_strategy: "low_confidence_static"
  target: "confidence"         # Unmasking target: confidence, margin_confidence, neg_entropy
  further_horizon: 128         # Look-ahead tokens for planning
```

The `target` parameter controls which metric drives the unmasking decisions:
- `confidence`: Token prediction confidence scores
- `margin_confidence`: Confidence margin between top predictions
- `neg_entropy`: Negative entropy of prediction distribution

**Sources:** [configs/multinode_rl_dream.yaml:44-58]()

## DeepSpeed Zero3 Integration

The framework integrates with DeepSpeed Zero3 for memory-efficient distributed training:

```mermaid
graph TD
    A["deepspeed_config"] --> B["zero_stage: 3"]
    A --> C["offload_optimizer_device: cpu"]
    A --> D["offload_param_device: cpu"]
    A --> E["zero3_init_flag: true"]
    A --> F["zero3_save_16bit_model: true"]
    
    B --> G["Parameter partitioning<br/>across GPUs"]
    C --> H["Optimizer state<br/>CPU offloading"]
    D --> I["Parameter storage<br/>CPU offloading"]
    E --> J["Zero3 initialization<br/>memory optimization"]
    F --> K["16-bit model saving<br/>for storage efficiency"]
    
    G --> L["Memory reduction"]
    H --> L
    I --> L
    J --> L
    K --> L
```

DeepSpeed Zero3 Configuration Architecture

The Zero3 configuration supports multiple node scales with automatic parameter adjustment:

| Node Count | Processes | Configuration File |
|------------|-----------|-------------------|
| 1 | 8 | `1_node_8_gpus_deepspeed_zero3.yaml` |
| 2 | 16 | `2_node_8_gpus_deepspeed_zero3.yaml` |
| 16 | 128 | `16_node_8_gpus_deepspeed_zero3.yaml` |

**Sources:** [accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml:2-11](), [accelerate_configs/2_node_8_gpus_deepspeed_zero3.yaml:16-17](), [accelerate_configs/16_node_8_gpus_deepspeed_zero3.yaml:16-17]()

## Advanced Parameter Relationships

### Training and Evaluation Alignment

Complex configurations often require parameter alignment between training and evaluation phases:

```mermaid
graph TD
    A["rollout.max_gen_length: 1600"] --> B["training.max_gen_length"]
    A --> C["evaluation.max_gen_length"]
    
    D["rollout.batch_size: 2"] --> E["evaluation.batch_size"]
    
    F["rollout.remasking_strategy"] --> G["evaluation.remasking_strategy"]
    F --> H["Different strategies for<br/>exploration vs evaluation"]
    
    I["rollout.temperature: 0.8"] --> J["evaluation.temperature: 0.1"]
    I --> K["Higher exploration temperature<br/>vs lower evaluation temperature"]
```

Parameter Inheritance and Divergence Patterns

The framework allows both parameter inheritance and intentional divergence between training and evaluation configurations to optimize for different objectives.

**Sources:** [configs/multinode_rl_dream.yaml:79](), [configs/multinode_rl_dream.yaml:113](), [configs/multinode_rl_dream.yaml:46](), [configs/multinode_rl_dream.yaml:109]()

### Batch Size and Memory Management

Advanced configurations must balance computational efficiency with memory constraints:

```yaml
training:
  gradient_accumulation_steps: 32
  batch_size_lm: 2
  
rollout:
  batch_size: 2
  num_task_per_step: 56
  
# Effective batch size = gradient_accumulation_steps * batch_size_lm = 64
# Total rollout samples = num_task_per_step * num_response_per_task = 448
```

This configuration generates 448 rollout samples per step while maintaining a manageable memory footprint through gradient accumulation.

**Sources:** [configs/multinode_rl_dream.yaml:66-67](), [configs/multinode_rl_dream.yaml:44-45]()

## Troubleshooting Common Issues

### Configuration Validation Errors

The framework performs strict validation on configuration relationships:

1. **Array Length Mismatch**: `len(remasking_strategy) must == len(block_size)`
2. **Path Validation**: Absolute paths required for multi-node `system` configuration
3. **Parameter References**: Invalid `${section.parameter}` references cause startup failures

### Memory and Performance Issues

Common performance bottlenecks in advanced configurations:

- **Large `num_task_per_step`**: May exceed GPU memory with large models
- **High `gradient_accumulation_steps`**: Increases training step time significantly
- **Multiple `remasking_strategy`**: Multiplies evaluation time linearly

### Environment Configuration Problems

Multi-node deployments often encounter environment issues:

- **Proxy Configuration**: `HTTP_PROXY` must be accessible from all nodes
- **Path Consistency**: `HF_HOME` and `base_dir` must exist on all nodes with identical structure
- **Environment Activation**: `env_name` must be available in the specified `envs_dir`

**Sources:** [configs/multinode_rl_dream.yaml:8-13](), [configs/multinode_rl_dream.yaml:125]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [accelerate_configs/16_node_8_gpus_deepspeed_zero2.yaml](accelerate_configs/16_node_8_gpus_deepspeed_zero2.yaml)
- [accelerate_configs/1_node_8_gpus_deepspeed_zero2.yaml](accelerate_configs/1_node_8_gpus_deepspeed_zero2.yaml)
- [accelerate_configs/2_node_8_gpus_deepspeed_zero2.yaml](accelerate_configs/2_node_8_gpus_deepspeed_zero2.yaml)
- [accelerate_configs/4_node_8_gpus_deepspeed_zero2.yaml](accelerate_configs/4_node_8_gpus_deepspeed_zero2.yaml)
- [accelerate_configs/8_node_8_gpus_deepspeed_zero2.yaml](accelerate_configs/8_node_8_gpus_deepspeed_zero2.yaml)
- [assets/logo.png](assets/logo.png)
- [configs/multinode_rl_dream.yaml](configs/multinode_rl_dream.yaml)
- [configs/multinode_rl_llada.yaml](configs/multinode_rl_llada.yaml)
- [configs/rl_dream.yaml](configs/rl_dream.yaml)
- [configs/rl_llada.yaml](configs/rl_llada.yaml)

</details>



This document covers performance optimization techniques and acceleration methods implemented in the TraceRL framework for diffusion language models. It focuses on inference acceleration, training optimization, memory management, and distributed performance considerations.

For information about distributed deployment configurations, see [Distributed Deployment](#8.2). For details about generation and sampling strategies, see [Generation & Sampling Strategies](#6.2).

## Inference Acceleration

The framework implements several acceleration techniques to optimize inference performance for diffusion language models, particularly during the iterative generation process.

### KV-Cache Optimization

The framework incorporates improved KV-cache mechanisms from Fast-dLLM to accelerate the inference process during block diffusion generation. This optimization is particularly effective for the iterative nature of diffusion models where tokens are progressively unmasked over multiple denoising steps.

```mermaid
graph TB
    A["block_diffusion_generate"] --> B["KV_Cache_Manager"]
    B --> C["Fast_dLLM_Cache"]
    C --> D["Memory_Pool"]
    
    E["Static_Sampling"] --> B
    F["Dynamic_Sampling"] --> B
    
    G["Block_Attention_Models"] --> C
    H["Full_Attention_Models"] --> C
    
    B --> I["Cached_Attention_States"]
    B --> J["Memory_Reuse_Strategy"]
    
    K["denoising_steps"] --> A
    L["block_length"] --> A
    M["remasking_strategy"] --> F
```

**KV-Cache Performance Optimization Components**

The KV-cache optimization reduces computational overhead by reusing attention computations across denoising steps, which is critical for diffusion models that perform multiple forward passes during generation.

Sources: [README.md:39](), [README.md:168]()

### JetEngine Acceleration

JetEngine provides nano-vllm based acceleration for inference, offering optimized kernels and memory management specifically designed for diffusion language model inference patterns.

```mermaid
graph LR
    A["jetengine"] --> B["nano_vllm_backend"]
    B --> C["optimized_kernels"]
    B --> D["memory_manager"]
    
    E["model_inference"] --> A
    F["batch_processing"] --> A
    
    C --> G["attention_kernels"]
    C --> H["sampling_kernels"]
    
    D --> I["gpu_memory_pool"]
    D --> J["allocation_strategy"]
    
    K["TraDo_models"] --> E
    L["SDAR_models"] --> E
    M["Dream_models"] --> E
```

**JetEngine Integration Points**

JetEngine acceleration is particularly beneficial for:
- Batch inference processing
- Memory-efficient attention computation
- Optimized sampling operations during generation

Sources: [README.md:39](), [README.md:244]()

### Sampling Strategy Performance

The framework supports different sampling strategies with varying performance characteristics:

| Sampling Strategy | Performance Profile | Use Case |
|-------------------|-------------------|-----------|
| **Static Sampling** | Predictable compute cost | Consistent token generation |
| **Dynamic Sampling** | Variable, often faster | Confidence-based early stopping |
| **Low Confidence Dynamic** | Adaptive performance | Quality-focused generation |

```mermaid
graph TB
    A["sampling_strategy"] --> B["static_sampling"]
    A --> C["dynamic_sampling"]
    
    B --> D["fixed_tokens_per_step"]
    C --> E["confidence_threshold"]
    C --> F["adaptive_unmasking"]
    
    G["temperature"] --> H["sampling_params"]
    I["top_k"] --> H
    J["top_p"] --> H
    K["confidence_threshold"] --> H
    
    H --> B
    H --> C
    
    L["remasking_strategy"] --> C
    M["low_confidence_dynamic"] --> L
    N["high_confidence_static"] --> L
```

**Sampling Performance Configuration**

Dynamic sampling typically offers better performance by allowing early termination when confidence thresholds are met, while static sampling provides predictable computational costs.

Sources: [README.md:87](), [README.md:141-143]()

## Training Optimization

### Memory Management with DeepSpeed

The framework integrates DeepSpeed Zero3 for efficient memory management during training, enabling scaling to larger models and datasets.

```mermaid
graph TB
    A["deepspeed_zero3"] --> B["parameter_partitioning"]
    A --> C["gradient_partitioning"]
    A --> D["optimizer_state_partitioning"]
    
    E["accelerate_configs"] --> F["zero3_config"]
    F --> G["4_node_8_gpus_deepspeed_zero3.yaml"]
    F --> H["1_node_8_gpus_deepspeed_zero3.yaml"]
    
    I["memory_optimization"] --> J["offload_params"]
    I --> K["offload_optimizer"]
    I --> L["pin_memory"]
    
    M["TraceRL_training"] --> A
    N["SFT_training"] --> A
    O["value_model_training"] --> A
    
    A --> P["distributed_training"]
    P --> Q["gradient_synchronization"]
    P --> R["model_parallelism"]
```

**DeepSpeed Zero3 Memory Optimization**

Zero3 partitioning enables training larger models by distributing parameters, gradients, and optimizer states across multiple GPUs, significantly reducing per-GPU memory requirements.

Sources: [README.md:197](), [README.md:219]()

### Mixed Precision Training

The framework supports mixed precision training using `bf16` to reduce memory usage and improve training throughput while maintaining numerical stability.

```mermaid
graph LR
    A["bf16_training"] --> B["forward_pass"]
    A --> C["gradient_computation"]
    A --> D["parameter_updates"]
    
    E["torch_dtype"] --> F["autocast_context"]
    F --> B
    
    G["gradient_scaling"] --> H["loss_scaling"]
    H --> C
    
    I["memory_savings"] --> J["reduced_activation_memory"]
    I --> K["faster_computation"]
    
    L["numerical_stability"] --> M["loss_monitoring"]
    L --> N["gradient_clipping"]
    
    O["accelerate_launch"] --> A
    P["deepspeed_config"] --> A
```

**Mixed Precision Performance Benefits**

Mixed precision training with `bf16` provides approximately 2x memory savings and improved throughput while maintaining training stability for diffusion language models.

Sources: [README.md:69]()

### Accelerated Sampling in RL Training

RL training incorporates accelerated sampling techniques to improve training efficiency:

```mermaid
graph TB
    A["rl_training"] --> B["accelerated_sampling"]
    B --> C["kv_cache_reuse"]
    B --> D["batch_generation"]
    
    E["TraceRL"] --> F["trajectory_optimization"]
    F --> G["block_attention_efficiency"]
    F --> H["shrinkage_parameter_s"]
    
    I["value_model_training"] --> J["variance_reduction"]
    J --> K["larger_learning_rates"]
    J --> L["fewer_gradient_steps"]
    
    M["coupled_rl"] --> N["complement_sampling"]
    O["random_masking_rl"] --> P["ppo_objective"]
    
    Q["multi_node_rl"] --> R["distributed_sampling"]
    R --> S["synchronized_updates"]
```

**RL Training Performance Optimizations**

The accelerated sampling in RL training reduces the computational overhead of generating training data while maintaining sample quality for policy optimization.

Sources: [README.md:168](), [README.md:170]()

## Multi-node Performance Considerations

### Distributed Training Scaling

The framework supports multi-node execution for both training and evaluation with optimized communication patterns:

```mermaid
graph TB
    A["multinode_execution"] --> B["master_worker_pattern"]
    B --> C["MLP_ROLE_INDEX_0"]
    B --> D["worker_nodes"]
    
    E["environment_variables"] --> F["MLP_WORKER_NUM"]
    E --> G["MLP_WORKER_0_HOST"]
    E --> H["MLP_WORKER_0_PORT"]
    
    I["communication_optimization"] --> J["gradient_allreduce"]
    I --> K["parameter_broadcast"]
    I --> L["synchronized_sampling"]
    
    M["multinode_rl.py"] --> N["distributed_rl_training"]
    O["multinode_eval.py"] --> P["distributed_evaluation"]
    
    Q["accelerate_launch"] --> R["multi_machine_config"]
    R --> S["num_machines"]
    R --> T["machine_rank"]
    R --> U["main_process_ip"]
```

**Multi-node Architecture**

The multi-node setup uses a master-worker pattern where the first node (role index 0) coordinates training or evaluation while other nodes participate in distributed computation.

Sources: [README.md:148-157](), [README.md:179-186](), [README.md:212-222]()

### Network Communication Optimization

Performance considerations for multi-node deployment include:

| Component | Optimization Strategy | Performance Impact |
|-----------|----------------------|-------------------|
| **Gradient Synchronization** | AllReduce with compression | Reduced network bandwidth |
| **Parameter Broadcasting** | Hierarchical communication | Lower latency |
| **Model Checkpointing** | Asynchronous saves | Minimal training interruption |
| **Data Loading** | Distributed data parallel | Balanced I/O load |

```mermaid
graph LR
    A["network_optimization"] --> B["bandwidth_management"]
    A --> C["latency_reduction"]
    
    D["gradient_compression"] --> B
    E["hierarchical_allreduce"] --> C
    
    F["distributed_data_parallel"] --> G["data_loading_balance"]
    H["asynchronous_checkpointing"] --> I["training_continuity"]
    
    J["deepspeed_zero3"] --> K["communication_overlap"]
    K --> L["computation_communication_hiding"]
    
    M["accelerate_config"] --> N["communication_backend"]
    N --> O["nccl_optimization"]
```

**Network Communication Performance**

Optimized communication patterns ensure efficient scaling across multiple nodes while minimizing network overhead and maintaining training throughput.

Sources: [README.md:214-221]()

## Performance Monitoring and Configuration

### Memory Usage Monitoring

Key performance metrics to monitor during training and inference:

- GPU memory utilization
- KV-cache hit rates
- Gradient synchronization time
- Sampling throughput

### Configuration Tuning

Performance-critical configuration parameters include:

| Parameter | Impact | Typical Range |
|-----------|--------|---------------|
| `block_length` | Memory vs. quality trade-off | 2-8 tokens |
| `denoising_steps` | Quality vs. speed trade-off | 2-8 steps |
| `batch_size` | Throughput vs. memory | Model-dependent |
| `gradient_accumulation_steps` | Memory vs. convergence | 4-16 steps |

```mermaid
graph TB
    A["performance_config"] --> B["inference_params"]
    A --> C["training_params"]
    
    B --> D["block_length"]
    B --> E["denoising_steps"]
    B --> F["confidence_threshold"]
    
    C --> G["batch_size"]
    C --> H["gradient_accumulation_steps"]
    C --> I["learning_rate"]
    
    J["memory_constraints"] --> K["max_model_size"]
    J --> L["available_gpu_memory"]
    
    M["throughput_requirements"] --> N["target_tokens_per_second"]
    M --> O["evaluation_speed"]
    
    P["quality_requirements"] --> Q["generation_quality"]
    P --> R["convergence_criteria"]
```

**Performance Configuration Tuning**

Optimal performance requires balancing memory usage, throughput, and output quality based on specific use case requirements and hardware constraints.

Sources: [README.md:80-89](), [README.md:192-199]()

---

# Page: Distributed Deployment

# Distributed Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/readme.md](configs/readme.md)
- [eval.py](eval.py)
- [eval_v.py](eval_v.py)
- [multinode_eval.py](multinode_eval.py)
- [multinode_eval_v.py](multinode_eval_v.py)
- [multinode_rl.py](multinode_rl.py)
- [multinode_rl_v.py](multinode_rl_v.py)
- [rl.py](rl.py)
- [rl_v.py](rl_v.py)

</details>



This document covers the setup and configuration of multi-node distributed training and evaluation for the TraceRL framework. It details the system architecture, configuration requirements, and scaling considerations for deploying across multiple compute nodes.

For single-node training configuration, see [Training & Fine-tuning](#5). For performance optimization techniques that complement distributed deployment, see [Performance Optimization](#8.1).

## Architecture Overview

The distributed deployment system uses a master-worker pattern with SSH-based coordination to orchestrate training and evaluation across multiple nodes. The main orchestration scripts (`multinode_rl.py`, `multinode_eval.py`) run on the master node (MLP_ROLE_INDEX=0) and coordinate operations on worker nodes through SSH remote execution.

```mermaid
graph TB
    subgraph "Master Node (MLP_ROLE_INDEX=0)"
        A["multinode_rl.py<br/>Main Orchestration"] --> B["run_local_async()<br/>Local Execution"]
        A --> C["run_remote_async()<br/>SSH to Workers"]
    end
    
    subgraph "Worker Nodes (MLP_ROLE_INDEX>0)"
        D["tail -f /dev/null<br/>Wait for SSH Commands"] --> E["Receive SSH Command"]
        E --> F["Execute Task<br/>(sample/train/execute)"]
    end
    
    subgraph "Environment Discovery"
        G["MLP_WORKER_0_HOST"] --> A
        H["MLP_WORKER_1_HOST"] --> C
        I["MLP_WORKER_N_HOST"] --> C
        J["MLP_WORKER_0_PORT"] --> A
    end
    
    C --> E
    B --> K["Node 0 Tasks"]
    F --> L["Parallel Execution"]
    K --> L
    L --> M["Main Node Aggregates"]
```

**Execution Pattern for Multi-node Jobs:**

```bash
if [[ ${MLP_ROLE_INDEX:-0} -eq 0 ]]; then   
    python multinode_rl.py config=configs/multinode_rl_dream.yaml
else
    exec tail -f /dev/null
fi
```

Worker nodes remain idle (via `tail -f /dev/null`) while the master node dispatches work to them via SSH.

**Sources:** [multinode_rl.py:1-400](), [configs/readme.md:69-75](), [configs/readme.md:113-120]()

## Environment Variable Setup

### Required Environment Variables

Multi-node deployment relies on environment variables to discover and coordinate nodes. These variables must be set in the cluster environment before launching multi-node jobs:

| Environment Variable | Purpose | Example Value |
|---|---|---|
| `MLP_WORKER_0_HOST` | Master node hostname/IP | `"192.168.1.10"` |
| `MLP_WORKER_1_HOST` | Worker 1 hostname/IP | `"192.168.1.11"` |
| `MLP_WORKER_N_HOST` | Worker N hostname/IP | `"192.168.1.1N"` |
| `MLP_WORKER_0_PORT` | Master node port for coordination | `"29500"` |
| `MLP_ROLE_INDEX` | Current node's index (0=master) | `0` or `1` or `N` |
| `MLP_WORKER_NUM` | Total number of nodes | `4` |

**Worker Host Discovery Pattern:**

```python
# multinode_rl.py extracts worker hosts from environment
num_node = cfg.experiment.num_node
worker_hosts = [os.environ[f"MLP_WORKER_{i}_HOST"] for i in range(num_node)]
# Example: ["192.168.1.10", "192.168.1.11", "192.168.1.12", "192.168.1.13"]
```

**Master Node Identification:**

```python
master_ip = os.environ["MLP_WORKER_0_HOST"]
master_port = os.environ["MLP_WORKER_0_PORT"]
# Used by accelerate launch for distributed coordination
```

**Sources:** [multinode_rl.py:171-172](), [multinode_rl.py:292](), [configs/readme.md:279-286]()

### System Configuration Parameters

Configuration files specify system-level parameters that are propagated to all nodes:

```yaml
system:
  env_name: "dllm_rl_env"           # Conda environment name
  base_dir: "/path/to/dLLM-RL"      # Working directory path
  HF_HOME: "/path/to/hf_cache"      # HuggingFace cache directory
  HTTP_PROXY: "http://proxy:8080"   # Optional network proxy
  envs_dir: "/home/user/anaconda3/envs"  # Conda environments directory

experiment:
  num_node: 4                        # Number of nodes in cluster
```

**Sources:** [multinode_rl.py:287-292](), [multinode_rl.py:33-57]()

## SSH-Based Coordination

### Remote Execution Functions

The orchestration scripts use SSH to execute commands on remote worker nodes:

```python
# multinode_rl.py
def run_remote(host: str, cmd: str, check: bool = True) -> None:
    ssh_cmd = f'ssh root@{host} "bash -lc {shlex.quote(cmd)}"'
    subprocess.run(ssh_cmd, shell=True, check=check)

def run_remote_async(host: str, cmd: str) -> subprocess.Popen:
    ssh_cmd = f'ssh root@{host} "bash -lc {shlex.quote(cmd)}"'
    return subprocess.Popen(ssh_cmd, shell=True)
```

**Parallel Execution Pattern:**

```mermaid
graph LR
    A["Master Node"] --> B["run_local_async()<br/>Node 0 Task"]
    A --> C["run_remote_async()<br/>SSH to Node 1"]
    A --> D["run_remote_async()<br/>SSH to Node 2"]
    A --> E["run_remote_async()<br/>SSH to Node N"]
    
    B --> F["Wait for All<br/>Processes"]
    C --> F
    D --> F
    E --> F
    
    F --> G["Continue Pipeline"]
```

**Sources:** [multinode_rl.py:7-19](), [multinode_rl.py:109-113]()

### Node Initialization

The `make_init_bash()` function generates a bash script to initialize environment on all worker nodes:

```python
def make_init_bash(cfg) -> str:
    sc = cfg.system 
    http_proxy  = sc.HTTP_PROXY
    https_proxy = sc.HTTP_PROXY
    hf_home     = sc.HF_HOME
    envs_dir    = sc.envs_dir

    lines = []
    lines.append("set -e")
    if http_proxy is not None:
        lines.append(f"echo 'export HTTP_PROXY={http_proxy}' >> ~/.bashrc")
    if https_proxy is not None:
        lines.append(f"echo 'export HTTPS_PROXY={https_proxy}' >> ~/.bashrc")
    if hf_home is not None:
        lines.append(f"echo 'export HF_HOME={hf_home}' >> ~/.bashrc")
    
    if envs_dir is not None:
        lines.append(f"conda config --append envs_dirs {envs_dir} || true")
    
    lines.append("echo 'source ~/.bashrc' >> ~/.bash_profile")
    return "\n".join(lines)
```

**Initialization Sequence:**

```python
# Called at startup of multinode_rl.py
init_hosts(worker_hosts)  # SSH to each node and run INIT_BASH script

def init_hosts(worker_hosts):
    for h in worker_hosts:
        init_node(h)

def init_node(host: str):
    run_remote(host, INIT_BASH, check=False)
```

**Sources:** [multinode_rl.py:33-57](), [multinode_rl.py:69-74](), [multinode_rl.py:303]()

## Distributed Pipeline Operations

### Sample Phase

During the sample (rollout) phase, each node generates a portion of the training data in parallel:

```python
def sample(worker_hosts, epoch, cfg, type, model_base, block_size=None, top_k=None, remasking_strategy=None):
    project = cfg.experiment.project
    procs = []
    
    # Select appropriate rollout script based on model_base
    if model_base == "dream":
        script_name = "dream_rl_rollout.py"
    elif model_base == "llada" or model_base == "mmada":
        script_name = "llada_rl_rollout.py"
    elif model_base == "sdar":
        script_name = "sdar_rl_rollout.py"
    elif model_base == "trado":
        script_name = "trado_rl_rollout.py"
    
    for idx, host in enumerate(worker_hosts):
        body = (
            f"cd {BASE_DIR}/sample && "
            f"python {script_name} "
            f"config=../configs/{project}.yaml "
            f"experiment.current_epoch={epoch} "
            f"experiment.function={type} "
            f"experiment.node_index={idx}"  # Data partitioning by node
        )
        full_cmd = env_prefix() + body
        
        if idx == 0:
            procs.append(run_local_async(full_cmd))
        else:
            procs.append(run_remote_async(host, full_cmd))
    
    for p in procs:
        p.wait()  # Synchronization barrier
```

Each node processes a subset of data determined by `experiment.node_index` parameter.

**Sources:** [multinode_rl.py:84-113]()

### Execute Phase

For code tasks, parallel execution validation across nodes:

```python
def execute(worker_hosts, epoch, cfg, type):
    project = cfg.experiment.project
    procs = []
    for idx, host in enumerate(worker_hosts):
        full_cmd = env_prefix() + (
            f"cd {BASE_DIR}/reward && "
            f"python rl_execute.py "
            f"config=../configs/{project}.yaml "
            f"experiment.function={type} "
            f"experiment.current_epoch={epoch} "
            f"experiment.node_index={idx}"
        )
        if idx == 0:
            procs.append(run_local_async(full_cmd))
        else:
            procs.append(run_remote_async(host, full_cmd))
    for p in procs:
        p.wait()
```

**Sources:** [multinode_rl.py:116-133]()

### Aggregate Phase

After parallel operations, master node aggregates results from all workers:

```python
def aggregate(epoch, cfg, type):
    project = cfg.experiment.project
    full_cmd = env_prefix() + (
        f"cd {BASE_DIR}/reward && "
        f"python rl_aggregate_data.py "
        f"config=../configs/{project}.yaml "
        f"experiment.function={type} "
        f"experiment.current_epoch={epoch}"
    )
    run_local(full_cmd)  # Only runs on master node
```

The aggregation script collects data files from `{project}/rl_data/node_{idx}/` directories and merges them into a single training dataset.

**Sources:** [multinode_rl.py:136-145](), [multinode_rl.py:354]()

### Train Phase

Distributed training uses `accelerate launch` with explicit node coordination:

```python
def train(worker_hosts, epoch, cfg, model_base, target=None):
    project = cfg.experiment.project
    ds_file = cfg.experiment.deepspeed_file
    num_nodes = len(worker_hosts)
    master_ip = os.environ["MLP_WORKER_0_HOST"]
    master_port = os.environ["MLP_WORKER_0_PORT"]
    
    # Select training script based on model_base and target
    if target is None:
        if model_base == "dream":
            script_name = "rl_dream.py"
        elif model_base == "sdar":
            script_name = "rl_sdar.py"
        # ... other models
    elif target == "policy":
        script_name = "train_sdar_policy.py"
    elif target == "value":
        script_name = "train_sdar_value.py"
    
    procs = []
    for idx, host in enumerate(worker_hosts):
        body = (
            f"cd {BASE_DIR} && "
            "export DS_SKIP_CUDA_CHECK=1 && "
            "accelerate launch "
            f"--num_machines {num_nodes} "
            f"--machine_rank {idx} "
            f"--main_process_ip {master_ip} "
            f"--main_process_port {master_port} "
            f"--config_file accelerate_configs/{ds_file}.yaml "
            f"train/{script_name} "
            f"config=configs/{project}.yaml "
            f"experiment.current_epoch={epoch}"
        )
        full_cmd = env_prefix() + body
        
        if idx == 0:
            procs.append(run_local_async(full_cmd))
        else:
            procs.append(run_remote_async(host, full_cmd))
    
    for p in procs:
        p.wait()
```

**Key Parameters:**
- `--num_machines`: Total number of nodes
- `--machine_rank`: Node index (0 for master, 1-N for workers)
- `--main_process_ip`: Master node IP from `MLP_WORKER_0_HOST`
- `--main_process_port`: Coordination port from `MLP_WORKER_0_PORT`

**Sources:** [multinode_rl.py:167-217]()

## Multi-node Training Loop

### Complete RL Pipeline

The main training loop coordinates all distributed operations:

```python
# multinode_rl.py main loop
epoch = cfg.experiment.current_epoch
while epoch <= total_step:
    print(f"\n========== epoch {epoch} ==========")
    
    # 1. Sample phase: parallel rollout across nodes
    sample(worker_hosts, epoch, cfg, "train", model_base)
    
    # 2. Execute phase: parallel code execution (if code task)
    if is_code_task:
        execute(worker_hosts, epoch, cfg, "train")
    
    # 3. Aggregate: master node collects results
    aggregate(epoch, cfg, "train")
    
    # 4. Reward calculation (or process reward)
    if is_process_reward:
        process_reward(worker_hosts, epoch, cfg)
    else:
        reward(epoch, cfg, "train", is_code_task)
    
    # 5. Training: distributed policy/value updates
    if have_value_model:
        train(worker_hosts, epoch, cfg, model_base, target="value")
        train(worker_hosts, epoch, cfg, model_base, target="policy")
    else:
        train(worker_hosts, epoch, cfg, model_base, target=None)
    
    # 6. Evaluation (periodic)
    if epoch % cfg.experiment.eval_every == 0:
        # Parallel evaluation with aggregation
        sample(worker_hosts, epoch, cfg, "evaluation", model_base, ...)
        aggregate(epoch, cfg, "evaluation")
        reward(epoch, cfg, "evaluation", is_code_task, ...)
    
    epoch += 1
```

**Pipeline Diagram:**

```mermaid
graph TD
    A["Start Epoch"] --> B["Parallel Sample<br/>All Nodes"]
    B --> C{"Code Task?"}
    C -->|Yes| D["Parallel Execute<br/>All Nodes"]
    C -->|No| E["Skip Execute"]
    D --> F["Aggregate<br/>Master Node"]
    E --> F
    F --> G["Reward Calculation<br/>Master Node"]
    G --> H["Distributed Training<br/>All Nodes"]
    H --> I{"Eval Epoch?"}
    I -->|Yes| J["Parallel Eval<br/>All Nodes"]
    I -->|No| K["Next Epoch"]
    J --> L["Aggregate Eval<br/>Master Node"]
    L --> M["Eval Reward<br/>Master Node"]
    M --> K
```

**Sources:** [multinode_rl.py:347-399]()

### Multi-node Evaluation

The `multinode_eval.py` script provides a simplified pipeline for evaluation only:

```python
# multinode_eval.py
sample(worker_hosts, cfg)              # Parallel generation
if eval_type == "code":
    execute(worker_hosts, cfg)         # Parallel code execution
aggregate(cfg)                         # Collect results
reward(cfg)                            # Calculate metrics
```

**Sources:** [multinode_eval.py:180-187]()

## Scaling Strategies

### Node Scaling Patterns

The framework supports scaling from 2 to 16 nodes with corresponding adjustments:

| Configuration | Nodes | GPUs | Gradient Accumulation | Task Partitioning |
|---|---|---|---|---|
| `2_node_8_gpus` | 2 | 16 | 64 | Split data across 2 nodes |
| `4_node_8_gpus` | 4 | 32 | 32 | Split data across 4 nodes |
| `8_node_8_gpus` | 8 | 64 | 16 | Split data across 8 nodes |
| `16_node_8_gpus` | 16 | 128 | 8 | Split data across 16 nodes |

**Scaling Strategy:**
- Gradient accumulation steps inversely proportional to node count
- Total tasks distributed evenly across nodes via `experiment.node_index`
- Maintains consistent effective batch size: `batch_size × num_gpus × gradient_accumulation_steps`

**Data Partitioning:**

```python
# In rollout scripts (e.g., trado_rl_rollout.py)
node_index = cfg.experiment.node_index  # 0, 1, 2, ..., N-1
num_node = cfg.experiment.num_node      # Total number of nodes

# Each node processes a subset of tasks
for i, task in enumerate(all_tasks):
    if i % num_node == node_index:
        process_task(task)  # Only process tasks assigned to this node
```

**Sources:** [multinode_rl.py:292](), [multinode_rl.py:105]()

### Accelerate Configuration Scaling

Pre-configured Accelerate files for different scales:

```yaml
# accelerate_configs/4_node_8_gpus_deepspeed_zero3.yaml
compute_environment: LOCAL_MACHINE
distributed_type: DEEPSPEED
num_machines: 4
num_processes: 32  # 4 nodes × 8 GPUs
machine_rank: 0    # Set dynamically via --machine_rank flag
main_process_ip: null  # Set via --main_process_ip flag
main_process_port: null  # Set via --main_process_port flag

deepspeed_config:
  zero_stage: 3
  gradient_accumulation_steps: 32  # Adjusted for 4 nodes
  offload_optimizer_device: cpu
  offload_param_device: cpu
```

The `--num_machines`, `--machine_rank`, `--main_process_ip`, and `--main_process_port` flags are set dynamically by the orchestration script based on cluster topology.

**Sources:** [multinode_rl.py:198-203]()

### Process Reward Multi-node Pipeline

For fine-grained RLHF with process rewards, additional steps coordinate VLM reward calculation:

```python
def process_reward(worker_hosts, epoch, cfg):
    project = cfg.experiment.project
    
    # Step A: Master node divides data into chunks
    cmd_div = (
        env_prefix() +
        f"cd {BASE_DIR}/reward && "
        f"python rl_process_divide_data.py "
        f"config=../configs/{project}.yaml "
        f"experiment.current_epoch={epoch}"
    )
    run_local(cmd_div)
    
    # Step B: Parallel VLM reward calculation
    procs = []
    for idx, host in enumerate(worker_hosts):
        cmd_llm = (
            env_prefix() +
            f"cd {BASE_DIR}/sample && "
            f"python llm_process_reward.py "
            f"config=../configs/{project}.yaml "
            f"experiment.current_epoch={epoch} "
            f"experiment.node_index={idx}"
        )
        if idx == 0:
            procs.append(run_local_async(cmd_llm))
        else:
            procs.append(run_remote_async(host, cmd_llm))
    for p in procs:
        p.wait()
    
    # Step C: Master node aggregates results
    aggregate(epoch, cfg, "train")
    
    # Step D: Master node finalizes process rewards
    cmd_fin = (
        env_prefix() +
        f"cd {BASE_DIR}/reward && "
        f"python rl_process_reward.py "
        f"config=../configs/{project}.yaml "
        f"experiment.current_epoch={epoch}"
    )
    run_local(cmd_fin)
```

This pattern enables parallel computation of step-level rewards across multiple nodes.

**Sources:** [multinode_rl.py:224-271]()

## Checkpoint and Model Management

### Distributed Checkpointing

The framework handles model checkpointing across distributed nodes:

- `start_from_scratch: True` - Initialize new training run
- `start_from_scratch: False` - Resume from `current_epoch` checkpoint
- `optimized_name: "optimized"` - Output model identifier

Model checkpoints are saved with DeepSpeed's `zero3_save_16bit_model: true` for memory efficiency.

**Sources:** [configs/multinode_rl_dream.yaml:19](), [configs/multinode_rl_dream.yaml:23](), [configs/multinode_rl_dream.yaml:30](), [accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml:8]()

### Model Path Configuration

Distributed deployment requires absolute paths for model loading:

```yaml
model:
  pretrained_model: "/abs/path/of/model"  # Must be accessible from all nodes
  model_base: "dream"  # or "llada" for LLaDA models
```

**Sources:** [configs/multinode_rl_dream.yaml:29-31](), [configs/multinode_rl_llada.yaml:28-30]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)

</details>



This section provides reference material and supplementary information for the dLLM-RL framework. It includes quick-lookup tables, model specifications, script references, and common constants used throughout the codebase. 

For detailed training procedures, see [Training & Fine-tuning](#5). For comprehensive configuration documentation, see [Configuration System](#4). For architecture concepts, see [Architecture & Core Concepts](#3).

---

## Script Entry Points

The framework provides multiple entry point scripts for different operations. The following table lists all primary execution scripts:

| Script | Purpose | Multi-Node Variant | Model Support |
|--------|---------|-------------------|---------------|
| `eval.py` | Single-node evaluation orchestration | `multinode_eval.py` | TraDo, SDAR, Dream, LLaDA, MMaDA |
| `eval_v.py` | Multimodal evaluation orchestration | `multinode_eval_v.py` | LLaDA-V, MMaDA-V |
| `rl.py` | Single-node RL training orchestration | `multinode_rl.py` | TraDo, SDAR, Dream, LLaDA, MMaDA |
| `rl_v.py` | Multimodal RL training orchestration | `multinode_rl_v.py` | LLaDA-V, MMaDA-V |
| `train/sft_trado.py` | TraDo supervised fine-tuning | N/A (use accelerate) | TraDo |
| `train/sft_sdar.py` | SDAR supervised fine-tuning | N/A (use accelerate) | SDAR |
| `train/sft_dream.py` | Dream/Diffu-Coder supervised fine-tuning | N/A (use accelerate) | Dream, Diffu-Coder |
| `train/sft_llada.py` | LLaDA supervised fine-tuning | N/A (use accelerate) | LLaDA |
| `train/sft_mmada.py` | MMaDA supervised fine-tuning | N/A (use accelerate) | MMaDA |
| `train/sft_lladav.py` | LLaDA-V supervised fine-tuning | N/A (use accelerate) | LLaDA-V |
| `train/sft_mmada_v.py` | MMaDA-V supervised fine-tuning | N/A (use accelerate) | MMaDA-V |
| `data/download_data.py` | Dataset acquisition utility | N/A | All |

**Sources:** [README.md:135-261]()

---

## Model-to-Script Routing

The following diagram shows how the `model_base` configuration parameter routes execution to model-specific implementation scripts:

```mermaid
graph TB
    subgraph "Orchestration Layer"
        eval["eval.py / multinode_eval.py"]
        eval_v["eval_v.py / multinode_eval_v.py"]
        rl["rl.py / multinode_rl.py"]
        rl_v["rl_v.py / multinode_rl_v.py"]
    end
    
    subgraph "Configuration"
        config["config.experiment.model_base"]
    end
    
    subgraph "TraDo/SDAR Scripts"
        trado_eval["eval/trado_eval.py"]
        sdar_eval["eval/sdar_eval.py"]
        trado_rollout["train/trado_rl_rollout.py"]
        sdar_rollout["train/sdar_rl_rollout.py"]
        trado_policy["train/train_trado_policy.py"]
        sdar_policy["train/train_sdar_policy.py"]
        trado_value["train/train_trado_value.py"]
        sdar_value["train/train_sdar_value.py"]
    end
    
    subgraph "Dream Scripts"
        dream_eval["eval/dream_eval.py"]
        dream_rollout["train/dream_rl_rollout.py"]
        dream_policy["train/train_dream_policy.py"]
    end
    
    subgraph "LLaDA/MMaDA Scripts"
        llada_eval["eval/llada_eval.py"]
        mmada_eval["eval/mmada_eval.py"]
        llada_rollout["train/llada_rl_rollout.py"]
        mmada_rollout["train/mmada_rl_rollout.py"]
        llada_policy["train/train_llada_policy.py"]
        mmada_policy["train/train_mmada_policy.py"]
    end
    
    subgraph "Multimodal Scripts"
        lladav_rollout["train/lladav_rl_rollout.py"]
        mmadav_rollout["train/mmada_v_rl_rollout.py"]
        lladav_policy["train/train_lladav_policy.py"]
        mmadav_policy["train/train_mmada_v_policy.py"]
    end
    
    config -->|"'trado'"| trado_eval
    config -->|"'trado'"| trado_rollout
    config -->|"'trado'"| trado_policy
    config -->|"'trado'"| trado_value
    
    config -->|"'sdar'"| sdar_eval
    config -->|"'sdar'"| sdar_rollout
    config -->|"'sdar'"| sdar_policy
    config -->|"'sdar'"| sdar_value
    
    config -->|"'dream'"| dream_eval
    config -->|"'dream'"| dream_rollout
    config -->|"'dream'"| dream_policy
    
    config -->|"'llada'"| llada_eval
    config -->|"'llada'"| llada_rollout
    config -->|"'llada'"| llada_policy
    
    config -->|"'mmada'"| mmada_eval
    config -->|"'mmada'"| mmada_rollout
    config -->|"'mmada'"| mmada_policy
    
    config -->|"'lladav'"| lladav_rollout
    config -->|"'lladav'"| lladav_policy
    
    config -->|"'mmada_v'"| mmadav_rollout
    config -->|"'mmada_v'"| mmadav_policy
    
    eval --> config
    rl --> config
    eval_v --> config
    rl_v --> config
```

**Sources:** [README.md:135-261]()

---

## Core Generation Function Reference

The `block_diffusion_generate` function is the central generation primitive used across all model architectures. This function is invoked by all evaluation and rollout scripts.

### Function Signature

```python
block_diffusion_generate(
    model,
    prompt,
    mask_id,
    gen_length,
    block_length,
    denoising_steps,
    temperature,
    top_k,
    top_p,
    remasking_strategy,
    confidence_threshold
)
```

### Key Parameters

| Parameter | Type | Description | Common Values |
|-----------|------|-------------|---------------|
| `mask_id` | int | Token ID for mask token | `151669` (TraDo/SDAR), `151643` (others) |
| `gen_length` | int | Maximum tokens to generate | `200-2048` |
| `block_length` | int | Tokens per denoising block | `4` (TraDo/SDAR), `32` (LLaDA/MMaDA) |
| `denoising_steps` | int | Iterations per block | `4` (TraDo/SDAR), `512-1600` (others) |
| `temperature` | float | Sampling temperature | `0.1-1.0` |
| `top_k` | int | Top-k sampling (0=disabled) | `0`, `50` |
| `top_p` | float | Nucleus sampling | `0.9-1.0` |
| `remasking_strategy` | str | Token remasking method | `"low_confidence_static"`, `"low_confidence_dynamic"` |
| `confidence_threshold` | float | Threshold for dynamic remasking | `0.9`, `0.95` |

**Sources:** [README.md:83-92]()

---

## Special Token Identifiers

Different models use different special token IDs. The following table provides a reference:

| Token Type | TraDo/SDAR | Dream/Diffu-Coder | LLaDA/MMaDA | Purpose |
|------------|------------|-------------------|-------------|---------|
| Mask Token | `151669` | `151643` | `151643` | Represents masked positions |
| EOS Token | `151643` | `151643` | `151643` | End of sequence |
| PAD Token | `151643` | `151643` | `151643` | Padding |
| BOS Token | `151644` | `151644` | `151644` | Beginning of sequence |

These identifiers are referenced throughout the codebase in generation, training, and evaluation scripts.

**Sources:** [README.md:86]()

---

## Dataset Reference

### Evaluation Datasets

| Dataset | Download Command | Purpose | Size |
|---------|-----------------|---------|------|
| MATH500 | `python download_data.py --dataset MATH500` | Math evaluation | 500 problems |
| GSM8K | `python download_data.py --dataset GSM8K` | Grade school math | 1,319 problems |
| LiveCodeBench | `python download_data.py --dataset LiveCodeBench` | Coding evaluation | Varies |
| AIME2024 | `python download_data.py --dataset AIME2024` | Advanced math | 30 problems |

### Training Datasets

| Dataset | Download Command | Purpose | Format |
|---------|-----------------|---------|--------|
| MATH_train | `python download_data.py --dataset MATH_train` | RL training (math) | JSONL |
| PrimeIntellect | `python download_data.py --dataset PrimeIntellect` | RL training (code) | JSONL |
| demon_openr1math | `python download_data.py --dataset demon_openr1math` | SFT training | JSONL |

### Dataset Structure

All datasets follow a standard JSONL format with the following keys:

```json
{
  "problem": "string (input prompt)",
  "solution": "string (expected output)",
  "answer": "string (final answer)",
  "is_code_task": "boolean (for code tasks)"
}
```

**Sources:** [README.md:124-131]()

---

## Configuration File Organization

The following diagram maps configuration categories to their corresponding YAML files:

```mermaid
graph TB
    subgraph "Configuration Directory"
        configs["configs/"]
    end
    
    subgraph "Evaluation Configs"
        trado_eval["trado_eval.yaml"]
        sdar_eval["sdar_eval.yaml"]
        dream_eval["dream_eval.yaml"]
        llada_eval["llada_eval.yaml"]
        lladav_eval["lladav_eval.yaml"]
        mmada_v_eval["mmada_v_eval.yaml"]
        multinode_variants["*_multinode_eval.yaml"]
    end
    
    subgraph "RL Configs"
        rl_trado["rl_trado.yaml"]
        rl_sdar["rl_sdar.yaml"]
        rl_dream["rl_dream.yaml"]
        rl_llada["rl_llada.yaml"]
        rl_mmada["rl_mmada.yaml"]
        rl_lladav["rl_lladav.yaml"]
        rl_mmada_v["rl_mmada_v.yaml"]
        multinode_rl["multinode_rl_*.yaml"]
    end
    
    subgraph "SFT Configs"
        sft_trado["sft_trado.yaml"]
        sft_sdar["sft_sdar.yaml"]
        sft_dream["sft_dream.yaml"]
        sft_llada["sft_llada.yaml"]
        sft_mmada["sft_mmada.yaml"]
        sft_lladav["sft_lladav.yaml"]
        sft_mmada_v["sft_mmada_v.yaml"]
    end
    
    subgraph "Process Reward Configs"
        pr_configs["*_process_reward_rlhf_with_value.yaml"]
    end
    
    subgraph "DeepSpeed Configs"
        ds_configs["accelerate_configs/"]
        ds_1node["1_node_8_gpus_deepspeed_zero*.yaml"]
        ds_2node["2_node_8_gpus_deepspeed_zero*.yaml"]
        ds_4node["4_node_8_gpus_deepspeed_zero*.yaml"]
        ds_8node["8_node_8_gpus_deepspeed_zero*.yaml"]
        ds_16node["16_node_8_gpus_deepspeed_zero*.yaml"]
    end
    
    configs --> trado_eval
    configs --> sdar_eval
    configs --> dream_eval
    configs --> llada_eval
    configs --> lladav_eval
    configs --> mmada_v_eval
    configs --> multinode_variants
    
    configs --> rl_trado
    configs --> rl_sdar
    configs --> rl_dream
    configs --> rl_llada
    configs --> rl_mmada
    configs --> rl_lladav
    configs --> rl_mmada_v
    configs --> multinode_rl
    
    configs --> sft_trado
    configs --> sft_sdar
    configs --> sft_dream
    configs --> sft_llada
    configs --> sft_mmada
    configs --> sft_lladav
    configs --> sft_mmada_v
    
    configs --> pr_configs
    
    ds_configs --> ds_1node
    ds_configs --> ds_2node
    ds_configs --> ds_4node
    ds_configs --> ds_8node
    ds_configs --> ds_16node
```

**Sources:** [README.md:137-261]()

---

## Command Invocation Patterns

### Single-Node Evaluation

```bash
python eval.py config=configs/{model}_eval.yaml
python eval_v.py config=configs/{model}v_eval.yaml  # for multimodal
```

### Multi-Node Evaluation

```bash
# On main node (MLP_ROLE_INDEX=0):
python multinode_eval.py config=configs/{model}_multinode_eval.yaml

# Or as job entry command:
if [[ ${MLP_ROLE_INDEX:-0} -eq 0 ]]; then
    python multinode_eval.py config=configs/{model}_multinode_eval.yaml
else
    exec tail -f /dev/null
fi
```

### Single-Node RL Training

```bash
python rl.py config=configs/rl_{model}.yaml
python rl_v.py config=configs/rl_{model}v.yaml  # for multimodal
```

### Multi-Node RL Training

```bash
# As job entry command:
if [[ ${MLP_ROLE_INDEX:-0} -eq 0 ]]; then
    python multinode_rl.py config=configs/multinode_rl_{model}.yaml
else
    exec tail -f /dev/null
fi
```

### SFT Training (Single-Node)

```bash
accelerate launch \
  --num_machines 1 \
  --machine_rank 0 \
  --main_process_ip 127.0.0.1 \
  --main_process_port 8888 \
  --config_file accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_{model}.py \
  config=configs/sft_{model}.yaml
```

### SFT Training (Multi-Node)

```bash
accelerate launch \
  --num_machines $MLP_WORKER_NUM \
  --machine_rank $MLP_ROLE_INDEX \
  --main_process_ip $MLP_WORKER_0_HOST \
  --main_process_port $MLP_WORKER_0_PORT \
  --config_file accelerate_configs/4_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_{model}.py \
  config=configs/sft_{model}.yaml
```

**Sources:** [README.md:135-261]()

---

## Environment Variables Reference

The following environment variables control multi-node execution:

| Variable | Description | Example Value | Required For |
|----------|-------------|---------------|--------------|
| `MLP_ROLE_INDEX` | Node rank (0=main, 1+=workers) | `0`, `1`, `2`, ... | Multi-node |
| `MLP_WORKER_NUM` | Total number of nodes | `2`, `4`, `8`, `16` | Multi-node |
| `MLP_WORKER_0_HOST` | Main node hostname/IP | `node1.cluster.local` | Multi-node |
| `MLP_WORKER_0_PORT` | Main node port | `8888` | Multi-node |
| `MLP_WORKER_1_HOST` | Worker 1 hostname/IP | `node2.cluster.local` | Multi-node |
| `MLP_WORKER_N_HOST` | Worker N hostname/IP | `nodeN.cluster.local` | Multi-node |
| `HTTP_PROXY` | HTTP proxy for downloads | `http://proxy:8080` | Optional |
| `HF_HOME` | Hugging Face cache directory | `/path/to/cache` | Optional |

These variables are set up via the `make_init_bash` function in multi-node orchestration scripts.

**Sources:** [README.md:162-175](), [README.md:204-216](), [README.md:249-261]()

---

## Model Architecture Comparison

The following table summarizes key architectural differences between supported models:

| Model | Attention | Block Size | Mask ID | Training Methods | Value Model |
|-------|-----------|-----------|---------|------------------|-------------|
| TraDo | Block | 4 | 151669 | Semi-AR, Trace, TraceRL | ✓ |
| SDAR | Block | 4 | 151669 | Semi-AR, TraceRL | ✓ |
| Dream | Full (adapted) | 32 | 151643 | Semi-AR, Random-Mask, AR, Coupled RL | ✗ |
| Diffu-Coder | Full (adapted) | 32 | 151643 | Semi-AR, Random-Mask, AR, Coupled RL | ✗ |
| LLaDA | Full (pretrained) | 32 | 151643 | Semi-AR, Random-Mask, Random-Mask RL | ✗ |
| MMaDA | Full (pretrained) | 32 | 151643 | Semi-AR, Random-Mask, Random-Mask RL | ✗ |
| LLaDA-V | Full (pretrained) | 32 | 151643 | Semi-AR, Random-Mask, Random-Mask RL | ✗ |
| MMaDA-V | Full (pretrained) | 32 | 151643 | Semi-AR, Random-Mask, Random-Mask RL | ✗ |

**Sources:** [README.md:40-44](), [README.md:240-246]()

---

## RL Pipeline Component Scripts

The RL training pipeline consists of multiple specialized scripts executed in sequence:

### Rollout Scripts (Sample Phase)

| Script | Model | Purpose |
|--------|-------|---------|
| `train/trado_rl_rollout.py` | TraDo | Generate responses for RL training |
| `train/sdar_rl_rollout.py` | SDAR | Generate responses for RL training |
| `train/dream_rl_rollout.py` | Dream/Diffu-Coder | Generate responses for RL training |
| `train/llada_rl_rollout.py` | LLaDA | Generate responses for RL training |
| `train/mmada_rl_rollout.py` | MMaDA | Generate responses for RL training |
| `train/lladav_rl_rollout.py` | LLaDA-V | Generate multimodal responses |
| `train/mmada_v_rl_rollout.py` | MMaDA-V | Generate multimodal responses |

### Reward Scripts

| Script | Purpose |
|--------|---------|
| `train/rl_execute.py` | Execute code and validate outputs |
| `train/rl_reward.py` | Calculate outcome rewards (math/code) |
| `train/rl_vprocess_divide_data.py` | Divide data for process rewards |
| `train/vlm_process_reward.py` | VLM-based process reward model |
| `train/rl_vprocess_reward.py` | Calculate fine-grained process rewards |

### Training Scripts (Policy)

| Script | Model | Purpose |
|--------|-------|---------|
| `train/train_trado_policy.py` | TraDo | Update policy with TraceRL |
| `train/train_sdar_policy.py` | SDAR | Update policy with TraceRL |
| `train/train_dream_policy.py` | Dream | Update policy with Coupled RL |
| `train/train_llada_policy.py` | LLaDA | Update policy with Random-Mask RL |
| `train/train_mmada_policy.py` | MMaDA | Update policy with Random-Mask RL |
| `train/train_lladav_policy.py` | LLaDA-V | Update multimodal policy |
| `train/train_mmada_v_policy.py` | MMaDA-V | Update multimodal policy |

### Training Scripts (Value)

| Script | Model | Purpose |
|--------|-------|---------|
| `train/train_trado_value.py` | TraDo | Train diffusion value model |
| `train/train_sdar_value.py` | SDAR | Train diffusion value model |

**Sources:** [README.md:178-216]()

---

## Utility Modules

Key utility modules used across the framework:

| Module | Purpose | Key Functions/Classes |
|--------|---------|----------------------|
| `generate.py` | Core generation logic | `block_diffusion_generate` |
| `train/math_utils_v.py` | Math evaluation utilities | `is_equal`, `is_latex_equal` |
| `train/rl_aggregate_data_v.py` | Multi-node data aggregation | Merge and cleanup functions |
| `data/download_data.py` | Dataset acquisition | Download and structure datasets |
| `preprocess_sft.ipynb` | SFT data preprocessing | Transform raw data to training format |

**Sources:** [README.md:66-97](), [README.md:124-133]()

---

## Directory Structure

```
dLLM-RL/
├── configs/                    # YAML configuration files
│   ├── readme.md              # Configuration documentation
│   ├── *_eval.yaml            # Evaluation configs
│   ├── *_multinode_eval.yaml  # Multi-node eval configs
│   ├── rl_*.yaml              # RL training configs
│   ├── multinode_rl_*.yaml    # Multi-node RL configs
│   └── sft_*.yaml             # SFT configs
├── accelerate_configs/         # DeepSpeed configurations
│   ├── 1_node_8_gpus_*.yaml   # Single-node setups
│   ├── 2_node_8_gpus_*.yaml   # 2-node setups
│   ├── 4_node_8_gpus_*.yaml   # 4-node setups
│   ├── 8_node_8_gpus_*.yaml   # 8-node setups
│   └── 16_node_8_gpus_*.yaml  # 16-node setups
├── train/                      # Training and RL scripts
│   ├── sft_*.py               # SFT training scripts
│   ├── *_rl_rollout.py        # RL rollout scripts
│   ├── train_*_policy.py      # Policy training scripts
│   ├── train_*_value.py       # Value training scripts
│   ├── rl_execute.py          # Code execution
│   ├── rl_reward.py           # Reward calculation
│   └── math_utils_v.py        # Math utilities
├── eval/                       # Evaluation scripts
│   ├── trado_eval.py          # TraDo evaluation
│   ├── sdar_eval.py           # SDAR evaluation
│   ├── dream_eval.py          # Dream evaluation
│   ├── llada_eval.py          # LLaDA evaluation
│   └── mmada_eval.py          # MMaDA evaluation
├── data/                       # Data management
│   └── download_data.py       # Dataset acquisition
├── sample/                     # Trace visualization
│   ├── trace.viewer.html      # Trajectory viewer
│   └── get_trace_viewer.py    # Generate traces
├── eval.py                     # Single-node eval orchestration
├── multinode_eval.py           # Multi-node eval orchestration
├── eval_v.py                   # Multimodal eval orchestration
├── multinode_eval_v.py         # Multi-node multimodal eval
├── rl.py                       # Single-node RL orchestration
├── multinode_rl.py             # Multi-node RL orchestration
├── rl_v.py                     # Multimodal RL orchestration
├── multinode_rl_v.py           # Multi-node multimodal RL
├── generate.py                 # Core generation function
└── README.md                   # Main documentation
```

**Sources:** [README.md:1-294]()

---

## Common Hyperparameter Ranges

The following table provides typical hyperparameter ranges used across the framework:

| Parameter | Range | Default | Purpose |
|-----------|-------|---------|---------|
| Learning Rate (Policy) | 1e-6 to 5e-6 | 3e-6 | Policy gradient step size |
| Learning Rate (Value) | 1e-5 to 1e-4 | 5e-5 | Value function step size |
| Batch Size | 32 to 256 | 128 | Effective batch size (per device × accum) |
| Gradient Accumulation | 8 to 128 | 32 (1 node) | Steps before optimizer update |
| Num Epochs | 1 to 5 | 1 | Training epochs per RL iteration |
| GAE Lambda | 0.9 to 0.99 | 0.95 | Generalized advantage estimation |
| Clip Range | 0.1 to 0.3 | 0.2 | PPO clipping parameter |
| Value Loss Coeff | 0.5 to 1.5 | 1.0 | Value loss weight |
| KL Target | 0.1 to 0.5 | 0.3 | Target KL divergence |
| Denoising Steps | 4 to 1600 | Model-dependent | Diffusion iterations |
| Temperature | 0.1 to 1.0 | 1.0 | Sampling temperature |
| Confidence Threshold | 0.85 to 0.95 | 0.9 | Dynamic remasking cutoff |

These ranges are derived from configuration files and represent proven values across different model architectures and tasks.

**Sources:** [README.md:83-92]()

---

# Page: TraDo Model Series

# TraDo Model Series

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)

</details>



## Purpose and Scope

This document provides comprehensive technical documentation for the **TraDo** (Trajectory-aware Diffusion) model series, a family of diffusion language models optimized using the TraceRL reinforcement learning method. The TraDo series includes three production models that achieve state-of-the-art performance on mathematical and coding reasoning tasks.

This page covers model specifications, architecture details, training methodology, performance benchmarks, and usage instructions. For general information about the TraceRL training method, see [Reinforcement Learning Training](#5.2). For evaluation procedures, see [Model Evaluation](#6.1). For configuration details, see [Training Configurations](#4.2).

---

## Model Variants

The TraDo series consists of three model variants, each optimized for specific reasoning tasks:

| Model | Parameters | Training Method | Primary Use Case | Hugging Face ID |
|-------|------------|----------------|------------------|-----------------|
| **TraDo-4B-Instruct** | 4 billion | TraceRL only | Math & coding reasoning | `Gen-Verse/TraDo-4B-Instruct` |
| **TraDo-8B-Instruct** | 8 billion | TraceRL only | Math & coding reasoning | `Gen-Verse/TraDo-8B-Instruct` |
| **TraDo-8B-Thinking** | 8 billion | TraceRL + Long-CoT SFT | Extended reasoning with long chains-of-thought | `Gen-Verse/TraDo-8B-Thinking` |

All TraDo models are **block diffusion models** that utilize block attention for efficient training and inference. The 4B and 8B Instruct variants are trained exclusively with TraceRL, while the 8B Thinking variant combines TraceRL with supervised fine-tuning on long chain-of-thought data.

**Sources:** [README.md:58-103]()

---

## Architecture Overview

### Block Diffusion Architecture

```mermaid
graph TB
    subgraph "TraDo Architecture"
        BASE["Block Diffusion Model<br/>block_size: 4<br/>Block attention mechanism"]
        
        MASK["Masking System<br/>mask_id: 151669<br/>Block-level masking"]
        
        DENOISE["Denoising Process<br/>denoising_steps: 4<br/>further_horizon: 32-128"]
        
        ATTENTION["Block Attention<br/>Efficient computation<br/>Enables TraceRL training"]
    end
    
    subgraph "Generation Parameters"
        TEMP["Temperature<br/>1.0 (default)"]
        TOPK["top_k: 0 (disabled)"]
        TOPP["top_p: 1.0 (no filtering)"]
        REMASK["Remasking Strategy<br/>low_confidence_dynamic<br/>confidence_threshold: 0.9"]
    end
    
    subgraph "Training Configuration"
        BLOCK_LEN["block_length: 4<br/>Tokens per block"]
        GEN_LEN["gen_length: 200-512<br/>Maximum generation length"]
        STEPS["Training steps<br/>Per-block optimization"]
    end
    
    BASE --> MASK
    MASK --> DENOISE
    DENOISE --> ATTENTION
    
    TEMP --> BASE
    TOPK --> BASE
    TOPP --> BASE
    REMASK --> DENOISE
    
    BLOCK_LEN --> ATTENTION
    GEN_LEN --> DENOISE
    STEPS --> ATTENTION
```

TraDo models use a **block diffusion architecture** with `block_size=4`, meaning the model processes and generates text in blocks of 4 tokens. This design enables efficient training with the TraceRL method, as block attention allows for tractable trajectory-aware optimization. The architecture uses `mask_id=151669` for representing masked tokens during the diffusion process.

**Sources:** [README.md:64-99](), High-Level Diagram 1, High-Level Diagram 6

---

## Training Methodology

### Training Pipeline

```mermaid
graph LR
    subgraph "Stage 1: SFT"
        PRETRAIN["Pretrained Base Model"]
        SFT_CONFIG["configs/sft_trado.yaml<br/>Semi-AR or Trace method"]
        SFT_SCRIPT["train/sft_trado.py<br/>Supervised fine-tuning"]
        SFT_MODEL["Instruction-tuned Model"]
        
        PRETRAIN --> SFT_CONFIG
        SFT_CONFIG --> SFT_SCRIPT
        SFT_SCRIPT --> SFT_MODEL
    end
    
    subgraph "Stage 2: TraceRL"
        RL_CONFIG["configs/rl_trado.yaml<br/>TraceRL configuration"]
        ROLLOUT["train/trado_rl_rollout.py<br/>Sample trajectories"]
        REWARD["Reward calculation<br/>Math: is_equal<br/>Code: execution"]
        POLICY["train/train_trado_policy.py<br/>Policy optimization"]
        VALUE["train/train_trado_value.py<br/>Optional value model"]
        
        SFT_MODEL --> RL_CONFIG
        RL_CONFIG --> ROLLOUT
        ROLLOUT --> REWARD
        REWARD --> POLICY
        REWARD --> VALUE
        VALUE -.stabilizes.-> POLICY
    end
    
    subgraph "Stage 3: Long-CoT (8B-Thinking only)"
        LONGCOT_DATA["Long-CoT SFT Data<br/>demon_openr1math"]
        LONGCOT_SFT["Extended reasoning training"]
        
        POLICY --> LONGCOT_DATA
        LONGCOT_DATA --> LONGCOT_SFT
    end
    
    subgraph "Outputs"
        INSTRUCT["TraDo-4B/8B-Instruct<br/>Math & coding optimized"]
        THINKING["TraDo-8B-Thinking<br/>Long-CoT reasoning"]
        
        POLICY --> INSTRUCT
        LONGCOT_SFT --> THINKING
    end
```

### TraceRL Optimization

TraDo models are trained using **TraceRL**, a trajectory-aware reinforcement learning method that optimizes the policy based on how it generates sequences. The key aspects include:

1. **Block-level Trajectory Tracking**: The training process tracks the entire trajectory of block-level denoising steps, enabling credit assignment across the generation process.

2. **Optional Value Model**: TraDo training supports an optional diffusion-based value model that reduces variance and improves training stability, allowing for larger learning rates or fewer gradient accumulation steps.

3. **Efficient Training**: Block attention enables efficient trajectory-aware optimization that would be computationally prohibitive for full-attention models without aggregation.

4. **Reward Signals**: 
   - Math tasks use symbolic equivalence checking via `is_equal` and `is_latex_equal`
   - Code tasks use execution validation with test cases

**Sources:** [README.md:48-58](), [README.md:193-195](), High-Level Diagram 2, High-Level Diagram 4

---

## Code Entity Mapping

### Training Scripts

```mermaid
graph TB
    subgraph "Orchestration Layer"
        RL_PY["rl.py<br/>Single-node orchestration<br/>model_base: trado"]
        MULTI_RL["multinode_rl.py<br/>Multi-node orchestration<br/>SSH coordination"]
    end
    
    subgraph "Configuration Files"
        RL_CONFIG["configs/rl_trado.yaml<br/>Rollout parameters<br/>Training hyperparameters"]
        SFT_CONFIG["configs/sft_trado.yaml<br/>SFT method selection<br/>Data configuration"]
        EVAL_CONFIG["configs/trado_eval.yaml<br/>Sampling strategies<br/>Evaluation datasets"]
        LONGCOT_CONFIG["configs/trado_longcot_eval.yaml<br/>8B-Thinking specific"]
    end
    
    subgraph "Training Scripts"
        ROLLOUT["train/trado_rl_rollout.py<br/>block_diffusion_generate<br/>Trajectory sampling"]
        POLICY_TRAIN["train/train_trado_policy.py<br/>PPO-style optimization<br/>Block-level updates"]
        VALUE_TRAIN["train/train_trado_value.py<br/>Value function training<br/>Variance reduction"]
        SFT_TRAIN["train/sft_trado.py<br/>Semi-AR/Trace SFT<br/>Instruction tuning"]
    end
    
    subgraph "Evaluation Scripts"
        EVAL_PY["eval.py<br/>Single-node evaluation<br/>model_base: trado"]
        MULTI_EVAL["multinode_eval.py<br/>Multi-node evaluation<br/>Distributed inference"]
    end
    
    RL_PY --> RL_CONFIG
    MULTI_RL --> RL_CONFIG
    RL_CONFIG --> ROLLOUT
    RL_CONFIG --> POLICY_TRAIN
    RL_CONFIG --> VALUE_TRAIN
    
    SFT_CONFIG --> SFT_TRAIN
    
    EVAL_PY --> EVAL_CONFIG
    EVAL_PY --> LONGCOT_CONFIG
    MULTI_EVAL --> EVAL_CONFIG
    MULTI_EVAL --> LONGCOT_CONFIG
    
    EVAL_CONFIG --> ROLLOUT
    LONGCOT_CONFIG --> ROLLOUT
```

### Key Code Entities

| Entity | File Path | Purpose |
|--------|-----------|---------|
| `block_diffusion_generate` | generate.py | Core generation function for block diffusion models |
| `trado_rl_rollout.py` | train/trado_rl_rollout.py | Trajectory sampling for TraceRL training |
| `train_trado_policy.py` | train/train_trado_policy.py | Policy model training script |
| `train_trado_value.py` | train/train_trado_value.py | Value model training script |
| `sft_trado.py` | train/sft_trado.py | Supervised fine-tuning script |
| `rl_trado.yaml` | configs/rl_trado.yaml | TraceRL configuration parameters |
| `sft_trado.yaml` | configs/sft_trado.yaml | SFT configuration parameters |
| `trado_eval.yaml` | configs/trado_eval.yaml | Evaluation configuration for Instruct models |
| `trado_longcot_eval.yaml` | configs/trado_longcot_eval.yaml | Evaluation configuration for 8B-Thinking |

**Sources:** [README.md:136-175](), [README.md:180-216](), [README.md:218-261](), High-Level Diagram 2

---

## Usage and Inference

### Basic Inference Example

The following example demonstrates how to load and use a TraDo model for inference:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from generate import block_diffusion_generate

model_name = "Gen-Verse/TraDo-8B-Instruct"

model = AutoModelForCausalLM.from_pretrained(
    model_name, trust_remote_code=True, torch_dtype="float16", device_map="cuda"
)
tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)

prompt = "What's the solution of x^2 - 2x + 1 = 0\nPlease reason step by step, and put your final answer within \\boxed{}.\n"
messages = [{"role": "user", "content": prompt}]
text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)

tokens = tokenizer.batch_encode_plus([text], return_tensors='pt', padding=True, truncation=True, max_length=200)
tokens = {k: v.to(model.device) for k, v in tokens.items()}

output_ids = block_diffusion_generate(
    model,
    prompt=tokens,
    mask_id=151669,
    gen_length=200,
    block_length=4, denoising_steps=4,
    temperature=1.0, top_k=0, top_p=1.0,
    remasking_strategy="low_confidence_dynamic",
    confidence_threshold=0.9
)

output_text = tokenizer.decode(output_ids[0], skip_special_tokens=False)
cleaned_text = output_text.replace('<|MASK|>', '').replace('<|endoftext|>', '')
print(cleaned_text)
```

**Sources:** [README.md:64-99]()

### Evaluation via Scripts

To evaluate TraDo models on benchmarks:

```bash
# TraDo-4B/8B-Instruct evaluation
python eval.py config=configs/trado_eval.yaml

# TraDo-8B-Thinking evaluation  
python eval.py config=configs/trado_longcot_eval.yaml

# Multi-node evaluation
python multinode_eval.py config=configs/trado_eval.yaml
```

**Sources:** [README.md:136-175]()

---

## Generation Parameters

### TraDo-Specific Parameters

```mermaid
graph TB
    subgraph "Core Parameters"
        MASKID["mask_id: 151669<br/>Special token for masked positions"]
        BLOCKLEN["block_length: 4<br/>Tokens processed per block"]
        DENOISE["denoising_steps: 4<br/>Refinement iterations per block"]
    end
    
    subgraph "Generation Control"
        GENLEN["gen_length: 200-512<br/>Maximum output length"]
        HORIZON["further_horizon: 32-128<br/>Look-ahead window"]
    end
    
    subgraph "Sampling Strategy"
        TEMP["temperature: 1.0<br/>Sampling randomness"]
        TOPK["top_k: 0<br/>No top-k filtering"]
        TOPP["top_p: 1.0<br/>No nucleus filtering"]
    end
    
    subgraph "Remasking Strategy"
        STRATEGY["remasking_strategy:<br/>low_confidence_dynamic"]
        THRESHOLD["confidence_threshold: 0.9<br/>Dynamic unmasking cutoff"]
    end
    
    MASKID --> BLOCKLEN
    BLOCKLEN --> DENOISE
    DENOISE --> GENLEN
    GENLEN --> HORIZON
    
    TEMP --> STRATEGY
    TOPK --> STRATEGY
    TOPP --> STRATEGY
    STRATEGY --> THRESHOLD
```

### Parameter Details

| Parameter | TraDo Default | Description |
|-----------|---------------|-------------|
| `mask_id` | 151669 | Token ID representing masked positions |
| `gen_length` | 200-512 | Maximum tokens to generate |
| `block_length` | 4 | Tokens per denoising block |
| `denoising_steps` | 4 | Refinement iterations per block |
| `further_horizon` | 32-128 | Look-ahead window for block generation |
| `temperature` | 1.0 | Sampling temperature (1.0 = standard) |
| `top_k` | 0 | Top-k filtering (0 = disabled) |
| `top_p` | 1.0 | Nucleus sampling (1.0 = disabled) |
| `remasking_strategy` | `"low_confidence_dynamic"` | Strategy for iterative unmasking |
| `confidence_threshold` | 0.9 | Threshold for dynamic remasking |

The `remasking_strategy` parameter is particularly important for TraDo models:
- **`low_confidence_static`**: Unmasks a fixed number of tokens each iteration
- **`low_confidence_dynamic`**: Unmasks tokens based on confidence threshold, enabling faster generation

**Sources:** [README.md:83-96](), High-Level Diagram 6

---

## Training Configuration

### RL Training Setup

To train a TraDo model with TraceRL:

```bash
# Single-node RL training
python rl.py config=configs/rl_trado.yaml

# Multi-node RL training
if [[ ${MLP_ROLE_INDEX:-0} -eq 0 ]]; then   
    python multinode_rl.py config=configs/multinode_rl_trado.yaml
else
    exec tail -f /dev/null
fi
```

The `configs/rl_trado.yaml` configuration file controls:
- **Rollout parameters**: Number of samples, generation settings
- **Training parameters**: Learning rate, gradient accumulation, batch size
- **Model parameters**: Value model usage, policy architecture settings
- **Dataset parameters**: Training data paths, reward calculation methods

**Sources:** [README.md:180-216]()

### SFT Training Setup

To perform supervised fine-tuning:

```bash
# Single-node SFT
accelerate launch \
  --num_machines 1 \
  --machine_rank 0 \
  --main_process_ip 127.0.0.1 \
  --main_process_port 8888 \
  --config_file accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_trado.py \
  config=configs/sft_trado.yaml

# Multi-node SFT
accelerate launch \
  --num_machines $MLP_WORKER_NUM \
  --machine_rank $MLP_ROLE_INDEX \
  --main_process_ip $MLP_WORKER_0_HOST \
  --main_process_port $MLP_WORKER_0_PORT \
  --config_file accelerate_configs/4_node_8_gpus_deepspeed_zero3.yaml \
  train/sft_trado.py \
  config=configs/sft_trado.yaml
```

TraDo models support two primary SFT methods:
- **Semi-autoregressive fine-tuning**: Efficient instruction tuning approach
- **Trace fine-tuning**: Uses predefined trajectories for training

**Sources:** [README.md:218-261](), High-Level Diagram 1

---

## Performance Benchmarks

TraDo models achieve state-of-the-art performance among diffusion language models on mathematical and coding reasoning tasks. The models demonstrate competitive results with autoregressive models of similar size:

### Benchmark Performance

The TraDo series shows strong performance on:
- **Math reasoning**: MATH500, GSM8K, AIME2024 benchmarks
- **Code generation**: LiveCodeBench and related coding tasks
- **Instruction following**: General question-answering tasks

TraDo-8B-Thinking, with its long chain-of-thought training, provides enhanced performance on complex reasoning tasks requiring extended multi-step solutions.

**Note**: Specific benchmark numbers are displayed in the main results table in the README. The models challenge autoregressive models with comparable parameter counts through efficient block-based generation and TraceRL optimization.

**Sources:** [README.md:48-62](), High-Level Diagram 1

---

## Configuration Files Reference

### Primary Configuration Files

| Configuration File | Purpose | Usage Context |
|-------------------|---------|---------------|
| `configs/rl_trado.yaml` | TraceRL training parameters | RL policy/value training |
| `configs/sft_trado.yaml` | SFT training parameters | Supervised fine-tuning |
| `configs/trado_eval.yaml` | Evaluation settings for Instruct models | Benchmarking 4B/8B-Instruct |
| `configs/trado_longcot_eval.yaml` | Evaluation settings for Thinking model | Benchmarking 8B-Thinking |
| `configs/multinode_rl_trado.yaml` | Multi-node RL configuration | Distributed TraceRL training |

### DeepSpeed Configurations

TraDo training supports distributed training with DeepSpeed ZeRO optimization:

| Node Configuration | File | Gradient Accumulation |
|-------------------|------|---------------------|
| 1 node (8 GPUs) | `accelerate_configs/1_node_8_gpus_deepspeed_zero3.yaml` | 128 |
| 2 nodes (16 GPUs) | `accelerate_configs/2_node_8_gpus_deepspeed_zero3.yaml` | 64 |
| 4 nodes (32 GPUs) | `accelerate_configs/4_node_8_gpus_deepspeed_zero3.yaml` | 32 |
| 8 nodes (64 GPUs) | `accelerate_configs/8_node_8_gpus_deepspeed_zero3.yaml` | 16 |
| 16 nodes (128 GPUs) | `accelerate_configs/16_node_8_gpus_deepspeed_zero3.yaml` | 8 |

The gradient accumulation inversely scales with the number of nodes to maintain consistent effective batch size across different scales.

**Sources:** High-Level Diagram 3, High-Level Diagram 5

---

## Model Selection Guide

### Choosing the Right TraDo Model

```mermaid
graph TD
    START["Select TraDo Model"]
    
    SIZE_Q{"Parameter budget?"}
    TASK_Q{"Task requirements?"}
    COT_Q{"Need long reasoning?"}
    
    TRADO_4B["TraDo-4B-Instruct<br/>Efficient, fast inference"]
    TRADO_8B["TraDo-8B-Instruct<br/>Better performance"]
    TRADO_THINKING["TraDo-8B-Thinking<br/>Extended reasoning"]
    
    START --> SIZE_Q
    SIZE_Q -->|"4B params"| TRADO_4B
    SIZE_Q -->|"8B params"| TASK_Q
    
    TASK_Q -->|"Standard math/code"| TRADO_8B
    TASK_Q -->|"Complex reasoning"| COT_Q
    
    COT_Q -->|"Multi-step proofs"| TRADO_THINKING
    COT_Q -->|"Standard problems"| TRADO_8B
```

**Recommendations:**
- **TraDo-4B-Instruct**: Use when computational resources are limited or when fast inference is critical. Suitable for standard math and coding tasks.
- **TraDo-8B-Instruct**: Use for better performance on mathematical reasoning and code generation when resources permit.
- **TraDo-8B-Thinking**: Use for tasks requiring extended reasoning chains, complex mathematical proofs, or multi-step problem solving.

**Sources:** [README.md:58-103]()

---

## Data Requirements

### Training Data

TraDo models are trained on the following datasets:

| Stage | Dataset | Source Command |
|-------|---------|----------------|
| RL Training | MATH_train | `python download_data.py --dataset MATH_train` |
| RL Training | PrimeIntellect | Available in data directory |
| Long-CoT SFT | demon_openr1math | Requires preprocessing via `preprocess_sft.ipynb` |

### Evaluation Data

| Benchmark | Dataset | Source Command |
|-----------|---------|----------------|
| Math Reasoning | MATH500 | `python download_data.py --dataset MATH500` |
| Math Reasoning | GSM8K | `python download_data.py --dataset GSM8K` |
| Code Generation | LiveCodeBench | `python download_data.py --dataset LiveCodeBench` |

All data files should be placed in the `./data` directory after downloading. For custom datasets, follow the JSON structure requirements detailed in the data directory documentation.

**Sources:** [README.md:122-133](), High-Level Diagram 4

---

## Acceleration Techniques

TraDo models benefit from several acceleration techniques during inference:

### KV-Cache

The framework includes an improved KV-cache implementation that reuses key-value pairs across generation steps, significantly speeding up inference for block diffusion models.

### jetengine

For production deployment, TraDo models can utilize `jetengine`, a batch inference system based on nano-vllm that enables efficient serving of multiple requests simultaneously.

### Configuration

These acceleration features can be configured in evaluation YAML files and are automatically utilized during inference when available.

**Sources:** [README.md:42](), High-Level Diagram 4, High-Level Diagram 6

---

## Model Artifacts

### Outputs During Training

| Artifact | Location | Description |
|----------|----------|-------------|
| Policy checkpoints | `optimized_name` directory | Saved every 10 training steps |
| Value checkpoints | `optimized_name` directory | When value model is enabled |
| Optimization data | `optimization_data/rl_data.json` | Processed training samples with rewards |
| Training logs | Training output directory | Loss curves, reward statistics |

### Model Loading

All TraDo models can be loaded via Hugging Face transformers:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model = AutoModelForCausalLM.from_pretrained(
    "Gen-Verse/TraDo-8B-Instruct",  # or TraDo-4B-Instruct, TraDo-8B-Thinking
    trust_remote_code=True,
    torch_dtype="float16",
    device_map="cuda"
)

tokenizer = AutoTokenizer.from_pretrained(
    "Gen-Verse/TraDo-8B-Instruct",
    trust_remote_code=True
)
```

The `trust_remote_code=True` parameter is required as TraDo models use custom modeling code for block diffusion generation.

**Sources:** [README.md:66-78](), High-Level Diagram 4

---

# Page: Configuration Parameter Reference

# Configuration Parameter Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/multinode_rl_sdar.yaml](configs/multinode_rl_sdar.yaml)
- [configs/multinode_rl_trado.yaml](configs/multinode_rl_trado.yaml)
- [configs/multinode_rl_trado_with_value.yaml](configs/multinode_rl_trado_with_value.yaml)
- [configs/readme.md](configs/readme.md)
- [configs/rl_sdar.yaml](configs/rl_sdar.yaml)
- [configs/rl_trado.yaml](configs/rl_trado.yaml)
- [configs/rl_trado_with_value.yaml](configs/rl_trado_with_value.yaml)
- [configs/sft_trado.yaml](configs/sft_trado.yaml)
- [configs/trado_eval.yaml](configs/trado_eval.yaml)
- [configs/trado_multinode_eval.yaml](configs/trado_multinode_eval.yaml)

</details>



This document provides a comprehensive reference for all configuration parameters used in the dLLM-RL framework. Configuration files are written in YAML format and control all aspects of supervised fine-tuning (SFT), reinforcement learning (RL), and evaluation pipelines. Each parameter is documented with its purpose, valid values, default recommendations, and usage context.

For guidance on selecting the appropriate configuration file for your use case, see [Configuration Overview](#4.1). For training-specific configuration strategies, see [Training Configurations](#4.2) and [Evaluation Configurations](#4.3). For distributed training setup, see [DeepSpeed & Distributed Configurations](#4.4).

## Configuration File Organization

Configuration files are organized by training paradigm and model architecture. The configuration system uses a hierarchical structure with seven primary sections:

```mermaid
graph TB
    CONFIG["YAML Configuration File"]
    
    CONFIG --> WANDB["wandb:<br/>WandB logging settings"]
    CONFIG --> SYSTEM["system:<br/>Multi-node environment<br/>(multinode configs only)"]
    CONFIG --> EXPERIMENT["experiment:<br/>Project metadata and<br/>execution control"]
    CONFIG --> MODEL["model:<br/>Model paths and architecture"]
    CONFIG --> DATASET["dataset:<br/>Data sources and types"]
    CONFIG --> ROLLOUT["rollout:<br/>Generation parameters<br/>(RL/Eval)"]
    CONFIG --> EXECUTE["execute:<br/>Code execution settings<br/>(Code tasks)"]
    CONFIG --> TRAINING["training:<br/>Training hyperparameters<br/>(SFT/RL)"]
    CONFIG --> OPTIMIZER["optimizer:<br/>Optimizer configuration"]
    CONFIG --> LR_SCHEDULER["lr_scheduler:<br/>Learning rate schedule"]
    CONFIG --> EVALUATION["evaluation:<br/>Eval dataset and parameters<br/>(RL configs only)"]
    
    EXPERIMENT --> EXP_PARAMS["project, function,<br/>start_from_scratch,<br/>total_step, save_every,<br/>deepspeed_file, num_node"]
    MODEL --> MODEL_PARAMS["pretrained_model,<br/>optimized_name,<br/>model_base,<br/>value_base_model"]
    DATASET --> DATA_PARAMS["train_dataset, eval_dataset,<br/>optimization_data, data_type"]
    ROLLOUT --> ROLLOUT_PARAMS["tensor_parallel_size,<br/>max_active, num_task_per_step,<br/>temperature, block_size,<br/>remasking_strategy"]
    TRAINING --> TRAIN_PARAMS["method, gradient_accumulation_steps,<br/>mixed_precision, block_size,<br/>eps, beta, use_kl_estimator_k3"]
```

**Sources:** [configs/readme.md:1-319](), [configs/rl_sdar.yaml:1-109](), [configs/rl_trado.yaml:1-109](), [configs/sft_trado.yaml:1-59]()

## Experiment Parameters

The `experiment` section controls project-level settings, checkpoint management, and distributed execution configuration.

| Parameter | Type | Description | Valid Values | Default/Example |
|-----------|------|-------------|--------------|-----------------|
| `project` | string | Project name, must match the configuration filename | Any string | `"rl_sdar"`, `"sft_trado"` |
| `function` | string | Execution mode (used internally) | `"train"` | `"train"` |
| `start_from_scratch` | boolean | Whether to start training from scratch or resume from checkpoint | `True`, `False` | `True` |
| `total_step` | integer | Total number of RL training steps | Any positive integer | `80` |
| `save_every` | integer | Checkpoint saving frequency (in steps) | Any positive integer | `10` |
| `eval_every` | integer | Evaluation frequency during training (in steps) | Any positive integer | `10` |
| `train_value_every` | integer | Value model training frequency (only for `*_with_value.yaml`) | Any positive integer | `1` |
| `current_epoch` | integer | Starting epoch for training or resumption | Any positive integer | `1` |
| `deepspeed_file` | string | DeepSpeed configuration filename (without `.yaml` extension) | See [DeepSpeed Configurations](#4.4) | `"1_node_8_gpus_deepspeed_zero3"` |
| `num_node` | integer | Number of compute nodes | `1`, `2`, `4`, `8`, `16` | `1` |
| `node_index` | integer | Current node index (managed automatically in multi-node) | `0` to `num_node-1` | `0` |

**Notes:**
- Set `start_from_scratch=False` and update `current_epoch` to resume from checkpoint at [configs/readme.md:304]()
- The `project` parameter must match the configuration filename at [configs/rl_sdar.yaml:8]()
- Value model training frequency `train_value_every` only appears in configurations with value models at [configs/rl_trado_with_value.yaml:14]()

**Sources:** [configs/rl_sdar.yaml:7-17](), [configs/rl_trado.yaml:7-17](), [configs/multinode_rl_sdar.yaml:15-25](), [configs/rl_trado_with_value.yaml:7-18](), [configs/sft_trado.yaml:6-9]()

## Model Parameters

The `model` section specifies model paths, naming conventions, and architecture types.

| Parameter | Type | Description | Valid Values | Usage Context |
|-----------|------|-------------|--------------|---------------|
| `pretrained_model` | string | Absolute path to the pretrained model directory | Valid filesystem path | All configurations |
| `model_base` | string | Model architecture identifier for routing | `"trado"`, `"sdar"`, `"dream"`, `"llada"`, `"mmada"` | RL and Eval configurations |
| `optimized_name` | string | Output directory name for trained model checkpoints | Any valid directory name | SFT and RL configurations |
| `value_base_model` | string | Absolute path to the value model (actor-critic training) | Valid filesystem path | `*_with_value.yaml` configurations |
| `optimized_value_name` | string | Output directory name for trained value model | Any valid directory name | `*_with_value.yaml` configurations |
| `vq_model_path` | string | Absolute path to VQ-VAE model for MMaDA visual tokenization | Valid filesystem path | MMaDA multimodal configurations |

**Architecture Routing:**

```mermaid
graph LR
    MODEL_BASE{"`model_base`<br/>parameter"}
    
    MODEL_BASE -->|trado| TRADO_SCRIPTS["trado_rl_rollout.py<br/>train/train_trado_policy.py<br/>train/train_trado_value.py"]
    MODEL_BASE -->|sdar| SDAR_SCRIPTS["sdar_rl_rollout.py<br/>train/train_sdar_policy.py<br/>train/train_sdar_value.py"]
    MODEL_BASE -->|dream| DREAM_SCRIPTS["dream_rl_rollout.py<br/>rl_dream.py"]
    MODEL_BASE -->|llada| LLADA_SCRIPTS["mmada_v_rl_rollout.py<br/>rl_llada.py"]
    MODEL_BASE -->|mmada| MMADA_SCRIPTS["mmada_v_rl_rollout.py<br/>rl_mmada.py<br/>Requires vq_model_path"]
```

**Notes:**
- Model paths must be absolute paths at [configs/rl_sdar.yaml:20]()
- The `model_base` parameter determines which generation and training scripts are used
- For single evaluation configs, `model` is a string path rather than a dictionary at [configs/trado_eval.yaml:9]()
- MMaDA requires additional `vq_model_path` for visual tokenization at [configs/readme.md:161-165]()

**Sources:** [configs/rl_sdar.yaml:19-22](), [configs/rl_trado.yaml:19-22](), [configs/sft_trado.yaml:11-13](), [configs/rl_trado_with_value.yaml:20-25](), [configs/trado_eval.yaml:9-10]()

## Dataset Parameters

The `dataset` section specifies data sources for training and evaluation.

| Parameter | Type | Description | Valid Values | Usage Context |
|-----------|------|-------------|--------------|---------------|
| `train_dataset` | string | Training dataset identifier | `"MATH_train"`, `"PrimeIntellect"` | RL configurations |
| `eval_dataset` | string | Evaluation dataset identifier | `"MATH500"`, `"GSM8K"`, `"AIME2024"`, `"GPQA"`, `"LiveCodeBench"`, `"HumanEval"`, `"MBPP"`, `"LiveBench"` | Evaluation configurations |
| `optimization_data` | string | Output filename for training data (without extension) | Any valid filename | SFT: dataset name, RL: rollout output |
| `data_type` | string | Task category for dataset | `"math"`, `"code"` | All configurations |
| `image_root` | string | Base directory path for image files | Valid filesystem path | Multimodal configurations |

**Dataset Type Mapping:**

| Dataset | data_type | Task Domain |
|---------|-----------|-------------|
| MATH500, MATH_train, GSM8K, AIME2024, GPQA | `"math"` | Mathematical reasoning |
| LiveCodeBench, HumanEval, MBPP | `"code"` | Code generation |
| SEEDBench_IMG | `"math"` (with images) | Multimodal reasoning |

**Notes:**
- For SFT, `optimization_data` specifies the preprocessed dataset name at [configs/sft_trado.yaml:19]()
- For RL, `optimization_data` specifies the output name for generated rollout data at [configs/rl_sdar.yaml:29]()
- The `data_type` parameter determines reward calculation logic (mathematical equivalence vs code execution) at [configs/rl_sdar.yaml:30]()
- Multimodal configurations require `image_root` to locate image files at [configs/readme.md:177-180]()

**Sources:** [configs/rl_sdar.yaml:27-30](), [configs/trado_eval.yaml:14-16](), [configs/sft_trado.yaml:18-19](), [configs/readme.md:169-180]()

## Rollout Parameters

The `rollout` section controls generation behavior during RL sampling and evaluation. These parameters directly map to arguments for the `block_diffusion_generate` function.

| Parameter | Type | Description | Valid Values | Typical Range |
|-----------|------|-------------|--------------|---------------|
| `tensor_parallel_size` | integer | Number of GPUs for tensor parallelism | Powers of 2 ≤ 8 | `1` (default), `8` (if OOM) |
| `max_active` | integer | Maximum active tokens per generation step | Any positive integer | TraDo/SDAR: `256`, Dream: `128`, Models with large block_size: `16` |
| `num_task_per_step` | integer | Number of tasks to sample per RL step | Any positive integer | Single-node: `64`, Multi-node: `128` |
| `num_response_per_task` | integer | Number of responses to generate per task | Any positive integer | Single-node: `16`, Multi-node: `32`, Eval: `3` |
| `temperature` | float | Sampling temperature for token generation | `0.0` to `2.0` | `1.0` (exploration), `0.1` (greedy) |
| `max_token` | integer | Maximum generation length in tokens | Any positive integer | `2000` (TraDo/SDAR), `512-1600` (LLaDA/Dream) |
| `block_size` | integer | Block size for diffusion generation (must match model) | `4` (TraDo/SDAR), `32` (LLaDA/MMaDA) | Model-dependent |
| `denoising_steps_per_block` | integer | Iterative denoising steps per block | `1` to `8` | `4` (typical) |
| `top_p` | float | Nucleus sampling probability threshold | `0.0` to `1.0` | `1.0` (no filtering), `0.9` (typical) |
| `top_k` | integer or list | Top-k sampling limit | `0` (disabled) or positive integer | `0` (TraDo/SDAR), `50` (Dream), `[0, 1]` (multi-strategy eval) |
| `remasking_strategy` | string or list | Strategy for selecting tokens to remask | `"low_confidence_static"`, `"low_confidence_dynamic"` | `"low_confidence_dynamic"` |
| `dynamic_threshold` | float | Confidence threshold for dynamic remasking | `0.0` to `1.0` | `0.9` (typical), `0.95` (conservative) |
| `start_with_think` | boolean | Whether to prepend thinking tokens for reasoning models | `True`, `False` | `False` (instruction models), `True` (reasoning models) |
| `output_unmasking_history` | boolean | Whether to save intermediate generation states | `True`, `False` | `True` (evaluation only) |

**Parameter Scaling Patterns:**

```mermaid
graph TB
    subgraph "Single-Node RL"
        SN_TASKS["num_task_per_step: 64"]
        SN_RESP["num_response_per_task: 16"]
        SN_GRAD["gradient_accumulation: 32"]
        SN_ACTIVE["max_active: 256"]
    end
    
    subgraph "4-Node RL"
        MN_TASKS["num_task_per_step: 128<br/>(2x increase)"]
        MN_RESP["num_response_per_task: 32<br/>(2x increase)"]
        MN_GRAD["gradient_accumulation: 8<br/>(4x reduction)"]
        MN_ACTIVE["max_active: 256<br/>(unchanged)"]
    end
    
    subgraph "Evaluation"
        EVAL_TASKS["Tasks: Full dataset"]
        EVAL_RESP["num_response_per_task: 3<br/>(reduced for efficiency)"]
        EVAL_ACTIVE["max_active: 16<br/>(reduced for stability)"]
    end
    
    SN_TASKS -.scales to.-> MN_TASKS
    SN_RESP -.scales to.-> MN_RESP
    SN_GRAD -.scales to.-> MN_GRAD
    
    SN_TASKS -.for eval.-> EVAL_TASKS
    SN_RESP -.for eval.-> EVAL_RESP
    SN_ACTIVE -.for eval.-> EVAL_ACTIVE
```

**Remasking Strategy Comparison:**

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `low_confidence_static` | Remasks lowest confidence tokens using fixed threshold | Deterministic evaluation, reproducibility |
| `low_confidence_dynamic` | Remasks tokens below `dynamic_threshold` confidence | Training with exploration, adaptive generation |

**Notes:**
- Set `tensor_parallel_size=8` only if OOM after reducing `max_active` at [configs/rl_sdar.yaml:34]()
- For models with large `block_size` (e.g., 64), use smaller `max_active` like 16 at [configs/readme.md:306]()
- If generation stagnates, decrease `max_active` at [configs/readme.md:308]()
- Multi-strategy evaluation uses lists for `top_k` and `remasking_strategy` with matching lengths at [configs/rl_sdar.yaml:103-108]()
- The `start_with_think` parameter is crucial for reasoning models like TraDo-8B-Thinking at [configs/readme.md:16]()

**Sources:** [configs/rl_sdar.yaml:33-46](), [configs/multinode_rl_sdar.yaml:41-54](), [configs/trado_eval.yaml:21-34](), [configs/readme.md:306-308]()

## Execute Parameters

The `execute` section configures code execution validation for coding tasks.

| Parameter | Type | Description | Valid Values | Usage Context |
|-----------|------|-------------|--------------|---------------|
| `num_chunk` | integer | Batch size for parallel code execution | Any positive integer | `128` (typical) |

**Notes:**
- This parameter only applies when `dataset.data_type="code"` at [configs/rl_sdar.yaml:30]()
- Code execution uses the logic in [rl_execute.py]() for validation
- Higher `num_chunk` values increase parallelism but require more memory

**Sources:** [configs/rl_sdar.yaml:48-49](), [configs/trado_eval.yaml:18-19]()

## Training Parameters

The `training` section contains core hyperparameters for supervised fine-tuning and reinforcement learning training.

### General Training Parameters

| Parameter | Type | Description | Valid Values | Typical Settings |
|-----------|------|-------------|--------------|------------------|
| `gradient_checkpointing_enable` | boolean | Enable gradient checkpointing to reduce memory | `True`, `False` | `True` (large models/sequences) |
| `gradient_accumulation_steps` | integer | Number of steps to accumulate gradients before update | Any positive integer | Single-node: `32`, 4-node: `8`, 16-node: `4` |
| `batch_size_lm` | integer | Batch size per GPU (typically set to 1) | Any positive integer | `1` |
| `mixed_precision` | string | Mixed precision training mode | `"no"`, `"fp16"`, `"bf16"` | `"bf16"` |
| `enable_tf32` | boolean | Enable TF32 tensor cores on Ampere+ GPUs | `True`, `False` | `True` |
| `seed` | integer | Random seed for reproducibility | Any integer | `10086` |
| `num_train_epochs` | integer | Number of training epochs | Any positive integer | `1` |
| `max_grad_norm` | float | Gradient clipping threshold | Any positive float | `1.0` |

### Method-Specific Training Parameters

| Parameter | Type | Description | Valid Values | Usage Context |
|-----------|------|-------------|--------------|---------------|
| `method` | string | Training method identifier | **SFT:** `"semi-ar"`, `"trace"`, `"random-masking"`<br/>**RL:** `"TraceRL"`, `"coupled"`, `"random_masking"` | Determines training algorithm |
| `block_size` | integer | Block size for training (must match model architecture) | `4` (TraDo/SDAR), `32` (LLaDA/MMaDA) | All training configurations |
| `shrink` | integer | Shrinkage factor for block-based training | Any positive integer | `1` (typical) |
| `post_num` | integer | Number of padding tokens to train per sample | Any non-negative integer | `0` (typical) |
| `max_gen_length` | integer | Maximum generation length during training | Any positive integer | `2000` |
| `max_prompt_len` | integer | Maximum prompt length in tokens | Any positive integer | `784` |

### RL-Specific Parameters

| Parameter | Type | Description | Valid Values | Typical Settings |
|-----------|------|-------------|--------------|------------------|
| `lower_p` | float | Lower percentile for masking in semi-AR/TraceRL | `0.0` to `1.0` | `0.1` |
| `upper_p` | float | Upper percentile for masking in semi-AR/TraceRL | `0.0` to `1.0` | `0.9` |
| `eps` | float | PPO clipping parameter | `0.0` to `1.0` | `0.20` |
| `beta` | float | KL divergence penalty coefficient | `0.0` to `1.0` | `0.01` |
| `gam` | float | GAE discount factor (gamma) | `0.0` to `1.0` | `1.0` |
| `lam` | float | GAE lambda parameter | `0.0` to `1.0` | `1.0` |
| `use_kl_estimator_k3` | boolean | Use K=3 estimator for KL divergence | `True`, `False` | `True` |

**Training Method Selection:**

```mermaid
graph TB
    subgraph "SFT Methods"
        SFT_SEMI["semi-ar:<br/>Semi-autoregressive<br/>Masks random proportion<br/>of tokens per block"]
        SFT_TRACE["trace:<br/>Trace-based masking<br/>Masks based on<br/>generation trajectory"]
        SFT_RANDOM["random-masking:<br/>Uniform random masking<br/>across all positions"]
    end
    
    subgraph "RL Methods"
        RL_TRACE["TraceRL:<br/>Gradient on generation trace<br/>Uses lower_p, upper_p<br/>for masking selection"]
        RL_COUPLED["coupled:<br/>Coupled-GRPO<br/>Standard PPO-style<br/>policy gradient"]
        RL_RANDOM["random_masking:<br/>Random mask RL<br/>Uniform masking with<br/>reward optimization"]
    end
    
    SFT_SEMI -.similar to.-> RL_TRACE
    SFT_RANDOM -.similar to.-> RL_RANDOM
    RL_COUPLED -.requires.-> VALUE_MODEL["Value Model<br/>*_with_value.yaml configs"]
```

**Notes:**
- Gradient accumulation scales inversely with node count to maintain effective batch size at [configs/readme.md:312]()
- For unstable RL training, increase `gradient_accumulation_steps`, `num_task_per_step`, and `num_response_per_task` at [configs/readme.md:312]()
- The `method` parameter determines which training script and loss computation is used
- TraceRL uses percentile-based masking with `lower_p` and `upper_p` at [configs/rl_sdar.yaml:66-67]()
- Value model configurations include additional `gam` and `lam` parameters for GAE at [configs/rl_trado_with_value.yaml:70-71]()

**Sources:** [configs/rl_sdar.yaml:51-71](), [configs/sft_trado.yaml:21-37](), [configs/rl_trado_with_value.yaml:53-72](), [configs/multinode_rl_sdar.yaml:59-78]()

## Optimizer Parameters

The `optimizer` section configures the optimization algorithm and its hyperparameters.

| Parameter | Type | Description | Valid Values | Typical Settings |
|-----------|------|-------------|--------------|------------------|
| `name` | string | Optimizer type | `"adamw"` | `"adamw"` |
| `params.learning_rate` | float | Learning rate for policy model (single model) | Any positive float | SFT: `1e-5`, RL: `1e-6` |
| `params.policy_learning_rate` | float | Learning rate for policy model (with value model) | Any positive float | `1e-6` |
| `params.value_learning_rate` | float | Learning rate for value model | Any positive float | `5e-6` (typically higher) |
| `params.scale_lr` | boolean | Scale learning rate by total batch size | `True`, `False` | `False` |
| `params.beta1` | float | Adam beta1 (first moment decay) | `0.0` to `1.0` | `0.9` |
| `params.beta2` | float | Adam beta2 (second moment decay) | `0.0` to `1.0` | `0.999` |
| `params.weight_decay` | float | L2 regularization coefficient | Any non-negative float | `0.0` |
| `params.epsilon` | float | Adam epsilon for numerical stability | Any small positive float | `1e-8` |

**Dual Learning Rate Configuration:**

For configurations using value models (`*_with_value.yaml`), separate learning rates are specified:
- Policy model typically uses lower learning rate (`1e-6`)
- Value model uses higher learning rate (`5e-6`) for faster adaptation

**Notes:**
- SFT typically uses higher learning rate (`1e-5`) than RL (`1e-6`) at [configs/sft_trado.yaml:44]() and [configs/rl_sdar.yaml:76]()
- Value model learning rate is typically 5x the policy learning rate at [configs/rl_trado_with_value.yaml:79]()
- All optimizer parameters use standard AdamW defaults

**Sources:** [configs/rl_sdar.yaml:73-82](), [configs/sft_trado.yaml:41-49](), [configs/rl_trado_with_value.yaml:75-84]()

## Learning Rate Scheduler Parameters

The `lr_scheduler` section configures learning rate scheduling during training.

| Parameter | Type | Description | Valid Values | Typical Settings |
|-----------|------|-------------|--------------|------------------|
| `scheduler` | string | Scheduler type | `"cosine"`, `"linear"`, `"constant"` | `"cosine"` |
| `params.learning_rate` | float | Initial learning rate (references optimizer) | Same as optimizer | `${optimizer.params.learning_rate}` or `${optimizer.params.policy_learning_rate}` |
| `params.warmup_steps` | integer | Number of warmup steps | Any non-negative integer | `0` (no warmup) |
| `params.min_lr_scale` | float | Minimum learning rate as fraction of initial | `0.0` to `1.0` | `1.0` (constant), `0.1` (with decay) |

**Scheduler Configuration Patterns:**

| Use Case | scheduler | warmup_steps | min_lr_scale |
|----------|-----------|--------------|--------------|
| Standard RL Training | `"cosine"` | `0` | `1.0` |
| SFT Training | `"cosine"` | `0` | `1.0` |
| Long Training Run | `"cosine"` | `100-500` | `0.1` |

**Notes:**
- The `learning_rate` parameter typically uses YAML reference syntax to avoid duplication at [configs/rl_sdar.yaml:87]()
- Most configurations use no warmup (`warmup_steps=0`) and no learning rate decay (`min_lr_scale=1.0`)
- For value models, the scheduler uses `policy_learning_rate` at [configs/rl_trado_with_value.yaml:90]()

**Sources:** [configs/rl_sdar.yaml:84-90](), [configs/sft_trado.yaml:51-56](), [configs/rl_trado_with_value.yaml:87-99]()

## Evaluation Parameters

The `evaluation` section (present only in RL configuration files) defines evaluation behavior during training checkpoints.

| Parameter | Type | Description | Valid Values | Typical Settings |
|-----------|------|-------------|--------------|------------------|
| `eval_dataset` | string | Evaluation dataset identifier | `"MATH500"`, `"LiveCodeBench"`, `"GSM8K"`, etc. | Based on task type |
| `data_type` | string | Task category | `"math"`, `"code"` | Must match training data |
| `tensor_parallel_size` | integer | Tensor parallelism for evaluation | Powers of 2 ≤ 8 | `1` |
| `max_active` | integer | Maximum active tokens during evaluation | Any positive integer | `16` (conservative for stability) |
| `num_response_per_task` | integer | Number of responses per evaluation task | Any positive integer | `3` |
| `temperature` | float | Sampling temperature | `0.0` to `2.0` | `1.0` |
| `max_token` | integer | Maximum generation length | Any positive integer | `2000` |
| `block_size` | integer | Block size (must match model) | Model-dependent | `4` or `32` |
| `denoising_steps_per_block` | integer | Denoising steps per block | `1` to `8` | `4` |
| `top_p` | float | Nucleus sampling threshold | `0.0` to `1.0` | `1.0` |
| `top_k` | integer or list | Top-k sampling (can be list for multi-strategy eval) | `0` or positive integer | `[0, 1]` for multiple strategies |
| `remasking_strategy` | string or list | Remasking strategy (can be list for multi-strategy eval) | `"low_confidence_static"`, `"low_confidence_dynamic"` | `["low_confidence_dynamic", "low_confidence_static"]` |
| `dynamic_threshold` | float | Confidence threshold for dynamic remasking | `0.0` to `1.0` | `0.9` |
| `start_with_think` | boolean | Enable thinking mode for reasoning models | `True`, `False` | `False` (instruction), `True` (reasoning) |

**Multi-Strategy Evaluation:**

When `top_k` and `remasking_strategy` are lists, the evaluation performs a grid search across all combinations:

```python
# Example from configs/rl_sdar.yaml:103-108
top_k: [0, 1]
remasking_strategy: ["low_confidence_dynamic", "low_confidence_static"]

# Produces 4 evaluation configurations:
# 1. top_k=0, low_confidence_dynamic
# 2. top_k=0, low_confidence_static  
# 3. top_k=1, low_confidence_dynamic
# 4. top_k=1, low_confidence_static
```

**Notes:**
- Evaluation uses more conservative `max_active=16` compared to rollout `max_active=256` for stability at [configs/rl_sdar.yaml:96]()
- List parameters must have matching lengths: `len(top_k) == len(remasking_strategy)` at [configs/rl_sdar.yaml:108]()
- Evaluation parameters largely mirror rollout parameters but with different defaults

**Sources:** [configs/rl_sdar.yaml:92-108](), [configs/multinode_rl_sdar.yaml:100-116]()

## System Parameters

The `system` section (present only in multi-node configuration files) defines environment setup for distributed execution.

| Parameter | Type | Description | Valid Values | Usage |
|-----------|------|-------------|--------------|-------|
| `HTTP_PROXY` | string or null | HTTP proxy URL for network access | `"http://host:port"` or `null` | Set if proxy required, otherwise `null` |
| `HF_HOME` | string or null | Absolute path to Hugging Face cache directory | Valid filesystem path or `null` | Set if non-default location, otherwise `null` |
| `env_name` | string | Conda environment name | Any valid environment name | Required for multi-node |
| `envs_dir` | string or null | Absolute path to conda environments directory | Valid filesystem path or `null` | Set if non-default location, otherwise `null` |
| `base_dir` | string | Absolute path to dLLM-RL working directory | Valid filesystem path | Required for multi-node |

**Environment Variable Mapping:**

These system parameters are used to construct initialization bash scripts via [multinode_rl.py]() and [multinode_eval.py]():

```mermaid
graph LR
    SYSTEM_CONFIG["system:<br/>Configuration Section"]
    
    SYSTEM_CONFIG --> INIT_BASH["make_init_bash()<br/>Function"]
    
    INIT_BASH --> HTTP["export HTTP_PROXY"]
    INIT_BASH --> HF["export HF_HOME"]
    INIT_BASH --> CONDA["conda activate env_name"]
    INIT_BASH --> CD["cd base_dir"]
    
    HTTP --> SSH["SSH to Worker Nodes"]
    HF --> SSH
    CONDA --> SSH
    CD --> SSH
    
    SSH --> WORKERS["MLP_WORKER_1_HOST<br/>MLP_WORKER_2_HOST<br/>...<br/>MLP_WORKER_N_HOST"]
```

**Notes:**
- System parameters are only required in `multinode_*.yaml` configuration files at [configs/multinode_rl_sdar.yaml:7-12]()
- Set parameters to `null` if using default system settings at [configs/multinode_rl_sdar.yaml:8-11]()
- The `env_name` parameter must match an existing conda environment
- All worker nodes must have identical environment setup

**Sources:** [configs/multinode_rl_sdar.yaml:7-12](), [configs/multinode_rl_trado.yaml:7-12](), [configs/trado_multinode_eval.yaml:7-12]()

## WandB Parameters

The `wandb` section configures Weights & Biases experiment tracking integration.

| Parameter | Type | Description | Valid Values | Usage |
|-----------|------|-------------|--------------|-------|
| `entity` | string or null | W&B team/user entity name | Valid W&B entity or `null` | Set to your entity or `null` for default |
| `resume` | string | Run resumption behavior | `"auto"`, `"allow"`, `"must"`, `"never"` | `"auto"` (typical) |

**Notes:**
- Setting `entity: null` uses the default W&B entity associated with your account at [configs/rl_sdar.yaml:2]()
- The `resume: 'auto'` setting automatically resumes runs when `experiment.start_from_scratch=False`

**Sources:** [configs/rl_sdar.yaml:1-3](), [configs/sft_trado.yaml:1-3]()

## Configuration Selection Guide

This table maps training scenarios to appropriate configuration files:

```mermaid
graph TB
    SCENARIO{Training Scenario}
    
    SCENARIO -->|Evaluation| EVAL_TYPE{Model Type}
    SCENARIO -->|SFT| SFT_TYPE{Model Type}
    SCENARIO -->|RL| RL_TYPE{Model Type}
    
    EVAL_TYPE -->|TraDo Instruct| TRADO_EVAL["trado_eval.yaml<br/>trado_multinode_eval.yaml"]
    EVAL_TYPE -->|TraDo Thinking| TRADO_LONG["trado_longcot_eval.yaml<br/>trado_longcot_multinode_eval.yaml"]
    EVAL_TYPE -->|SDAR| SDAR_EVAL["sdar_eval.yaml<br/>sdar_multinode_eval.yaml"]
    EVAL_TYPE -->|Dream/Diffu-Coder| DREAM_EVAL["dream_eval.yaml<br/>dream_multinode_eval.yaml"]
    EVAL_TYPE -->|LLaDA/MMaDA| LLADA_EVAL["llada_eval.yaml<br/>llada_multinode_eval.yaml"]
    
    SFT_TYPE -->|TraDo| TRADO_SFT["sft_trado.yaml"]
    SFT_TYPE -->|SDAR| SDAR_SFT["sft_sdar.yaml"]
    SFT_TYPE -->|Dream/Diffu-Coder| DREAM_SFT["sft_dream.yaml"]
    SFT_TYPE -->|LLaDA| LLADA_SFT["sft_llada.yaml"]
    SFT_TYPE -->|MMaDA| MMADA_SFT["sft_mmada.yaml"]
    
    RL_TYPE -->|TraDo| TRADO_RL_VARIANT{Value Model?}
    RL_TYPE -->|SDAR| SDAR_RL_VARIANT{Value Model?}
    RL_TYPE -->|Dream/Diffu-Coder| DREAM_RL["rl_dream.yaml<br/>multinode_rl_dream.yaml"]
    RL_TYPE -->|LLaDA/MMaDA| LLADA_RL["rl_llada.yaml<br/>multinode_rl_llada.yaml"]
    
    TRADO_RL_VARIANT -->|No| TRADO_RL_BASIC["rl_trado.yaml<br/>multinode_rl_trado.yaml"]
    TRADO_RL_VARIANT -->|Yes| TRADO_RL_VALUE{Process Reward?}
    TRADO_RL_VALUE -->|No| TRADO_RL_VAL["rl_trado_with_value.yaml<br/>multinode_rl_trado_with_value.yaml"]
    TRADO_RL_VALUE -->|Yes| TRADO_RL_PROC["rl_trado_process_reward_rlhf_with_value.yaml<br/>multinode_rl_trado_process_reward_rlhf_with_value.yaml"]
    
    SDAR_RL_VARIANT -->|No| SDAR_RL_BASIC["rl_sdar.yaml<br/>multinode_rl_sdar.yaml<br/>rl_sdar_code.yaml"]
    SDAR_RL_VARIANT -->|Yes| SDAR_RL_VALUE{Process Reward?}
    SDAR_RL_VALUE -->|No| SDAR_RL_VAL["rl_sdar_with_value.yaml<br/>multinode_rl_sdar_with_value.yaml"]
    SDAR_RL_VALUE -->|Yes| SDAR_RL_PROC["rl_sdar_process_reward_rlhf_with_value.yaml<br/>multinode_rl_sdar_process_reward_rlhf_with_value.yaml"]
```

**Sources:** [configs/readme.md:10-48]()

## Parameter Dependencies and Constraints

### Critical Constraints

| Constraint | Description | Reference |
|------------|-------------|-----------|
| `experiment.project == filename` | Project name must match configuration filename | [configs/readme.md:317]() |
| `len(evaluation.top_k) == len(evaluation.remasking_strategy)` | Multi-strategy evaluation requires matching list lengths | [configs/rl_sdar.yaml:108]() |
| `training.block_size == model architecture` | Block size must match model's native block size | [configs/rl_sdar.yaml:61]() |
| `rollout.block_size == training.block_size` | Rollout and training block sizes must match | [configs/rl_sdar.yaml:40,61]() |
| `evaluation.data_type == dataset.data_type` | Evaluation and training data types must match | [configs/rl_sdar.yaml:30,94]() |

### Scaling Relationships

**Node Scaling Pattern:**

When scaling from 1 node to N nodes:
- `num_task_per_step`: multiply by 2 when going from 1 to 4 nodes
- `num_response_per_task`: multiply by 2 when going from 1 to 4 nodes  
- `gradient_accumulation_steps`: divide by 4 when going from 1 to 4 nodes
- Effective batch size remains constant

**Example Scaling:**

| Configuration | Nodes | num_task_per_step | num_response_per_task | gradient_accumulation | Total Samples | Effective Batch |
|---------------|-------|-------------------|----------------------|----------------------|---------------|----------------|
| Single-node | 1 | 64 | 16 | 32 | 1,024 | 32,768 |
| Multi-node | 4 | 128 | 32 | 8 | 4,096 | 32,768 |

**Sources:** [configs/rl_sdar.yaml:36-37,53](), [configs/multinode_rl_sdar.yaml:44-45,61]()

### Memory Optimization Hierarchy

When encountering OOM errors, apply optimizations in this order:

1. Reduce `rollout.max_active` (e.g., from 256 to 128, 64, 16)
2. Enable `training.gradient_checkpointing_enable = True`
3. Increase `rollout.tensor_parallel_size` to 8
4. Reduce `rollout.max_token` if generation length is not critical
5. Switch DeepSpeed configuration from ZeRO-2 to ZeRO-3

**Sources:** [configs/readme.md:306-308](), [configs/rl_sdar.yaml:34]()

### Process Reward RLHF Requirements

Configurations using process rewards (`*_process_reward_rlhf_with_value.yaml`) require:
- Compatible environment supporting both vLLM and jetengine
- Example: vLLM==0.8.5.post1, torch==2.6.0, python3.10, triton==3.2.0
- Additional parameters: `reward_chunk_length`, `k_sample` for fine-grained rewards

**Sources:** [configs/readme.md:310](), [configs/readme.md:245-248]()

## Configuration File Templates

### Minimal RL Configuration (TraDo)

```yaml
# Essential parameters only - see full configs for complete settings
experiment:
    project: "rl_trado"
    deepspeed_file: "1_node_8_gpus_deepspeed_zero3"
    num_node: 1

model:
    pretrained_model: "/path/to/model"
    optimized_name: "optimized"
    model_base: "trado"

dataset:
    train_dataset: "MATH_train"
    data_type: "math"

rollout:
    num_task_per_step: 64
    num_response_per_task: 16
    block_size: 4

training:
    method: "TraceRL"
    gradient_accumulation_steps: 32
    eps: 0.20
    beta: 0.01
```

### Minimal Multi-Node Configuration

```yaml
# Add these sections to any single-node config for multi-node
system:
    env_name: "your_conda_env"
    base_dir: "/path/to/dLLM-RL"
    # Set others to null if using defaults
    HTTP_PROXY: null
    HF_HOME: null
    envs_dir: null

experiment:
    deepspeed_file: "4_node_8_gpus_deepspeed_zero3"
    num_node: 4

rollout:
    num_task_per_step: 128  # 2x single-node
    num_response_per_task: 32  # 2x single-node

training:
    gradient_accumulation_steps: 8  # 1/4 single-node
```

**Sources:** [configs/rl_trado.yaml:1-109](), [configs/multinode_rl_trado.yaml:1-117]()