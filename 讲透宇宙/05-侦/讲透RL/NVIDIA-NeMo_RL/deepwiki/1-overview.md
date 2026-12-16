<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/RL · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/contributor-skills/build-and-dependency/SKILL.md](.agents/contributor-skills/build-and-dependency/SKILL.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/Makefile](docs/Makefile)
- [docs/about/installation.md](docs/about/installation.md)
- [docs/about/model-support.md](docs/about/model-support.md)
- [docs/about/performance-summary.md](docs/about/performance-summary.md)
- [docs/assets/fp8_e2e_curve.png](docs/assets/fp8_e2e_curve.png)
- [docs/ci-cd.md](docs/ci-cd.md)
- [docs/debugging.md](docs/debugging.md)
- [docs/fp8.md](docs/fp8.md)
- [docs/index.md](docs/index.md)
- [examples/configs/grpo_math_70B_megatron_fp8.yaml](examples/configs/grpo_math_70B_megatron_fp8.yaml)
- [examples/configs/grpo_math_8B_megatron_fp8.yaml](examples/configs/grpo_math_8B_megatron_fp8.yaml)
- [nemo_rl/__init__.py](nemo_rl/__init__.py)
- [nemo_rl/package_info.py](nemo_rl/package_info.py)
- [tests/test_suites/nightly_gb200.txt](tests/test_suites/nightly_gb200.txt)

</details>



## Purpose and Scope

**NeMo RL** is an open-source post-training library for reinforcement learning with large language models (LLMs), vision-language models (VLMs), and other multimodal models. The library is part of the [NVIDIA NeMo Framework](https://github.com/NVIDIA-NeMo) and provides infrastructure for scaling RL methods from single-GPU experiments to massive multi-node, multi-GPU deployments, supporting models ranging from small research models to those exceeding 100B parameters. [pyproject.toml:15-15](), [README.md:68-70](), [docs/index.md:3-6]()

This page provides a high-level overview of NeMo RL's architecture, key components, and design philosophy. For detailed information on specific topics:
- Installation and environment setup: see [Installation and Environment Setup](#2.1)
- Quick start examples: see [Quick Start Examples](#2.2)
- Training backend details: see [Training Backends](#3.5)
- Algorithm implementations: see [Training Algorithms](#4)
- Distributed computing: see [Distributed Computing with Ray](#3.2)

**Sources:** [README.md:68-75](), [docs/index.md:1-6](), [pyproject.toml:15-15]()

---

## System Architecture

NeMo RL employs a **layered architecture** that separates concerns and enables flexible composition of algorithms, training backends, generation backends, and deployment platforms. The system is built on top of **Ray** for distributed execution and supports **PyTorch-native (DTensor)** and **Megatron Core** training backends. [README.md:70-73](), [pyproject.toml:31-31]()

### High-Level Architecture

The system is organized into five major layers that work together to enable scalable post-training:

```mermaid
graph TB
    subgraph "User_Interface_Layer"
        CLI["CLI Entry Points<br/>examples/run_grpo.py<br/>examples/run_sft.py<br/>examples/run_dpo.py"]
        YAML["YAML Configurations<br/>examples/configs/*.yaml"]
    end
    
    subgraph "Training_Algorithms_Layer"
        GRPO["nemo_rl.algorithms.grpo<br/>GRPO/GDPO/DAPO"]
        SFT["nemo_rl.algorithms.sft<br/>Supervised Fine-Tuning"]
        DPO["nemo_rl.algorithms.dpo<br/>Preference Learning"]
        RM["nemo_rl.algorithms.rm<br/>Reward Model"]
        DIST["nemo_rl.algorithms.distillation<br/>Knowledge Transfer"]
    end
    
    subgraph "Model_Generation_Layer"
        POLICY["Policy Interface<br/>nemo_rl.models.policy"]
        DTENSOR["DTensorPolicyWorker<br/>FSDP2 TP CP SP"]
        MEGATRON["MegatronPolicyWorker<br/>6D Parallelism"]
        VLLM["VllmGenerationWorker<br/>PagedAttention"]
        MCORE_GEN["Megatron Generation<br/>Native Inference"]
    end
    
    subgraph "Distributed_Infrastructure"
        RAY["Ray Cluster<br/>ray.init"]
        VCLUSTER["RayVirtualCluster<br/>Placement Groups"]
        WGROUP["RayWorkerGroup<br/>Actor Management"]
        VENV["PY_EXECUTABLES<br/>Environment Isolation"]
    end
    
    subgraph "Data_Environment_Layer"
        DATASETS["ResponseDataset<br/>PreferenceDataset<br/>StatefulDataLoader"]
        ENV["MathEnvironment<br/>CodeEnvironment<br/>NeMoGym"]
        PROCESSOR["Data Processors<br/>Task-specific"]
    end
    
    CLI --> YAML
    YAML --> GRPO
    YAML --> SFT
    YAML --> DPO
    YAML --> RM
    YAML --> DIST
    
    GRPO --> POLICY
    SFT --> POLICY
    DPO --> POLICY
    RM --> POLICY
    DIST --> POLICY
    
    POLICY --> DTENSOR
    POLICY --> MEGATRON
    GRPO --> VLLM
    GRPO --> SGLANG
    GRPO --> MCORE_GEN
    DIST --> VLLM
    
    DTENSOR --> WGROUP
    MEGATRON --> WGROUP
    VLLM --> WGROUP
    WGROUP --> VCLUSTER
    VCLUSTER --> RAY
    WGROUP --> VENV
    
    GRPO --> DATASETS
    GRPO --> ENV
    SFT --> DATASETS
    DPO --> DATASETS
    DATASETS --> PROCESSOR
```

### Five-Layer Architecture

| Layer | Purpose | Key Code Entities |
|-------|---------|-------------------|
| **User Interface** | Entry points and configuration | `examples/run_grpo.py`, `examples/configs/grpo_math_1B.yaml` |
| **Training Algorithms** | Post-training algorithms | `nemo_rl.algorithms.grpo`, `nemo_rl.algorithms.sft`, `nemo_rl.algorithms.dpo` |
| **Model & Generation** | Training and inference backends | `DTensorPolicyWorker`, `MegatronPolicyWorker`, `VllmGenerationWorker` |
| **Distributed Infrastructure** | Ray-based distributed execution | `RayVirtualCluster`, `RayWorkerGroup`, `PY_EXECUTABLES` registry |
| **Data & Environment** | Data loading and reward computation | `ResponseDataset`, `MathEnvironment`, `DatumSpec` |

**1. User Interface Layer** provides CLI scripts that accept YAML configurations. Training is typically launched using `uv run` for consistent environment management. [docs/about/installation.md:143-143]()

**2. Training Algorithms Layer** implements core algorithms including GRPO (Group Relative Policy Optimization), GDPO (Group reward-Decoupled Normalization Policy Optimization), SFT, DPO, RM, and Distillation. [README.md:24-33](), [README.md:47-51]()

**3. Model & Generation Layer** provides training backends (`DTensorPolicyWorker` and `MegatronPolicyWorker`) and multiple generation backends (vLLM, SGLang, Megatron native). [README.md:17-21](), [README.md:30-37]()

**4. Distributed Infrastructure Layer** uses Ray for distributed execution. `RayVirtualCluster` manages placement groups for resource allocation, and `RayWorkerGroup` coordinates actor execution across nodes. [nemo_rl/distributed/virtual_cluster.py:115-115](), [nemo_rl/distributed/worker_group_utils.py:116-116]()

**5. Data & Environment Layer** handles data loading via `ResponseDataset` and specialized task environments. `MathEnvironment` is a primary example for reasoning tasks. [nemo_rl/data/datasets/response_datasets/response_dataset.py:48-48](), [nemo_rl/environments/math_environment.py:121-121]()

**Sources:** [README.md:12-51](), [docs/index.md:1-6](), [nemo_rl/data/datasets/response_datasets/__init__.py:53-82](), [nemo_rl/distributed/virtual_cluster.py:115-115](), [nemo_rl/distributed/worker_group_utils.py:116-116](), [nemo_rl/environments/math_environment.py:121-121](), [docs/about/installation.md:143-143]()

---

## Key Components

### Training and Generation Backends

NeMo RL provides a **modular backend system** that allows mixing and matching training and generation backends based on model size, hardware, and performance requirements.

#### Backend Selection Matrix

```mermaid
graph LR
    subgraph "Algorithms"
        GRPO["GRPO<br/>requires generation"]
        SFT["SFT<br/>optional generation"]
        DPO["DPO<br/>no generation"]
        DIST["Distillation<br/>requires generation"]
    end
    
    subgraph "Policy_Training"
        DTENSOR["DTensorPolicyWorker<br/>PyTorch FSDP2 TP CP SP<br/>< 70B params"]
        MEGATRON["MegatronPolicyWorker<br/>6D Parallelism<br/>> 70B params"]
    end
    
    subgraph "Generation"
        VLLM["VllmGenerationWorker<br/>PagedAttention"]
        SGLANG["SGLangGenerationWorker<br/>RadixAttention"]
        MCORE["Megatron Generation<br/>Native inference"]
        TRTLLM["TRTLLMGenerationWorker<br/>TensorRT-LLM"]
    end
    
    GRPO --> DTENSOR
    GRPO --> MEGATRON
    GRPO --> VLLM
    GRPO --> SGLANG
    GRPO --> MCORE
    GRPO --> TRTLLM
    
    SFT --> DTENSOR
    SFT --> MEGATRON
    
    DPO --> DTENSOR
    DPO --> MEGATRON
    
    DIST --> DTENSOR
    DIST --> MEGATRON
    DIST --> VLLM
```

#### Training Backends

| Backend | Configuration | Selection Criteria | Features |
|---------|---------------|-------------------|----------|
| **DTensor** | `dtensor_cfg` | Models < 70B params | PyTorch-native, FSDP2, TP, CP, SP [docs/about/model-support.md:7-9]() |
| **Megatron** | `megatron_cfg` | Models > 70B params | 6D Parallelism, MoE support, Muon optimizer [docs/about/model-support.md:11-13]() |

The training backend is selected based on the configuration block. **DTensor** provides PyTorch-native FSDP2 with direct HuggingFace model loading. **Megatron** (integrated via Megatron-Core) provides massive scale and advanced optimizations like MoE. [docs/about/model-support.md:7-13]()

#### Generation Backends

| Backend | Configuration | Key Features |
|---------|---------------|--------------|
| **vLLM** | `backend: vllm` | PagedAttention, high throughput, FP8 support [docs/fp8.md:7-9]() |
| **SGLang** | `backend: sglang` | RadixAttention for fast prefix caching [README.md:17-17]() |
| **Megatron** | `backend: megatron` | Native inference, no weight conversion overhead [docs/about/backends.md:58-60]() |
| **TRT-LLM** | `backend: trt_llm` | TensorRT-LLM for optimized inference [tests/test_suites/nightly_gb200.txt:18-19]() |

**vLLM is the default choice** for high-throughput generation. NeMo RL also supports **Eagle3 Speculative Decoding** to accelerate rollout generation using draft models. [docs/index.md:110-115](), [README.md:17-17]()

**Sources:** [README.md:12-51](), [docs/index.md:54-59](), [docs/about/model-support.md:7-13](), [docs/fp8.md:7-9](), [docs/about/backends.md:58-60](), [tests/test_suites/nightly_gb200.txt:18-19]()

### Training Algorithms

NeMo RL implements several state-of-the-art post-training algorithms:

| Algorithm | Entry Point | Purpose |
|-----------|-------------|---------|
| **GRPO** | `examples/run_grpo.py` | Group Relative Policy Optimization for reasoning [docs/about/algorithms/grpo.md:1-7]() |
| **GDPO** | `examples/run_grpo.py` | Multi-reward RL training with decoupled normalization [README.md:24-26]() |
| **DAPO** | `examples/run_grpo.py` | Stable RL with Clip-Higher and Dynamic Sampling [README.md:47-48]() |
| **SFT** | `examples/run_sft.py` | Supervised Fine-Tuning [docs/about/algorithms/sft.md:1-5]() |
| **DPO** | `examples/run_dpo.py` | Direct Preference Optimization [README.md:33-33]() |
| **Distillation** | `examples/run_distillation.py` | On-policy knowledge distillation [README.md:50-51]() |

**Algorithm-specific loss functions** and utilities are located in `nemo_rl.algorithms`. The framework supports advanced features like **LoRA** across both DTensor and Megatron backends for SFT, GRPO, and DPO. [README.md:30-37](), [nemo_rl/algorithms/__init__.py:43-43]()

**Sources:** [README.md:12-51](), [docs/about/algorithms/grpo.md:1-7](), [docs/about/algorithms/sft.md:1-5](), [nemo_rl/algorithms/__init__.py:43-43]()

---

## Weight Management and Diagnostics

### Log Probability Consistency

A critical requirement for on-policy RL is consistency between the training and inference backends. NeMo RL provides tools to verify that the log probabilities produced by the inference framework (e.g., vLLM) match the training framework during the rollout process. [nemo_rl/algorithms/logits_sampling_utils.py:48-48]()

### Checkpoint and Weight Conversion

NeMo RL supports multiple checkpoint formats and provides converters for interoperability:
- **`convert_megatron_to_hf.py`**: Converts Megatron-Core checkpoints to HuggingFace format. [pyproject.toml:129-132]()
- **`convert_dcp_to_hf.py`**: Converts Distributed Checkpoint (DCP) format to HuggingFace. [pyproject.toml:129-132]()
- **`convert_lora_to_hf.py`**: Merges LoRA weights into base HuggingFace models. [pyproject.toml:129-132]()

**Sources:** [pyproject.toml:129-132](), [README.md:30-37](), [nemo_rl/algorithms/logits_sampling_utils.py:48-48]()

---

## Deployment and Environment

### Custom vLLM Integration

For researchers needing to modify the inference engine, NeMo RL supports building and using a custom vLLM version. The `tools/build-custom-vllm.sh` script automates this process within the container build. [docker/Dockerfile:143-143](), [docker/Dockerfile:162-165]()

### Containerization

NeMo RL provides official Docker containers via NGC (`nvcr.io/nvidia/nemo-rl`). These containers are built for both `x86_64` and `aarch64` architectures and include pre-configured environments for Ray workers. [README.md:42-43](), [docs/about/installation.md:9-9](), [nemo_rl/package_info.py:48-49]()

**Sources:** [docker/Dockerfile:143-143](), [docker/Dockerfile:162-165](), [README.md:42-43](), [docs/about/installation.md:9-9](), [nemo_rl/package_info.py:48-49]()

---

