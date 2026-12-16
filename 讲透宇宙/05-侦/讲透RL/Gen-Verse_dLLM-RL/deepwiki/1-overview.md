<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/dLLM-RL · page 1 Overview · fetched 2026-12-07 -->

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

