# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/test-template/action.yml](.github/actions/test-template/action.yml)
- [.github/workflows/cicd-main.yml](.github/workflows/cicd-main.yml)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docs/about/installation.md](docs/about/installation.md)
- [docs/assets/fp8_e2e_curve.png](docs/assets/fp8_e2e_curve.png)
- [docs/fp8.md](docs/fp8.md)
- [docs/index.md](docs/index.md)
- [examples/configs/grpo_math_70B_megatron_fp8.yaml](examples/configs/grpo_math_70B_megatron_fp8.yaml)
- [examples/configs/grpo_math_8B_megatron_fp8.yaml](examples/configs/grpo_math_8B_megatron_fp8.yaml)
- [examples/nemo_gym/prefetch_omni_envs.yaml](examples/nemo_gym/prefetch_omni_envs.yaml)
- [pyproject.toml](pyproject.toml)
- [pyrefly.toml](pyrefly.toml)
- [tests/functional/grpo_async_gym.sh](tests/functional/grpo_async_gym.sh)
- [tests/test_suites/nightly_gb200.txt](tests/test_suites/nightly_gb200.txt)
- [tests/unit/L0_Unit_Tests_Other.sh](tests/unit/L0_Unit_Tests_Other.sh)
- [uv.lock](uv.lock)

</details>



This page guides you through the process of installing NeMo RL and running your first training experiments. It provides a high-level overview of the installation workflow, key concepts for backend selection, and how to execute your first training runs.

## What This Page Covers

This guide provides:
- **Installation workflow** - High-level steps to set up NeMo RL (detailed instructions in [Installation and Environment Setup](#2.1)).
- **Backend selection** - How to choose between DTensor and Megatron for training, and vLLM/SGLang/Megatron for generation.
- **Quick start overview** - Summary of running first examples (detailed examples in [Quick Start Examples](#2.2)).
- **System flow** - Understanding how CLI scripts, configurations, and Ray interact.

For production cluster deployment (SLURM/Kubernetes), see page 9. For advanced configuration options, see page 6.

## Installation Overview

The installation process involves cloning the repository with submodules, setting up the `uv` package manager, creating virtual environments, and configuring required environment variables. NeMo RL relies on `uv` for its speed and ability to manage isolated environments across Ray clusters [pyproject.toml:26-31]().

### Installation Workflow

```mermaid
graph TB
    START["1. Clone Repository"]
    SUBMODULE["2. Initialize Submodules<br/>git submodule update --init --recursive"]
    UV_INSTALL["3. Install uv Package Manager<br/>curl -LsSf https://astral.sh/uv/install.sh"]
    VENV["4. Create Virtual Environment<br/>uv venv"]
    DEPS["5. Sync Dependencies<br/>uv sync"]
    ENV_VARS["6. Configure Environment<br/>HF_HOME, WANDB_API_KEY"]
    READY["7. Ready to Run<br/>uv run examples/run_grpo.py"]
    
    START --> SUBMODULE
    SUBMODULE --> UV_INSTALL
    UV_INSTALL --> VENV
    VENV --> DEPS
    DEPS --> ENV_VARS
    ENV_VARS --> READY
```

**Key Installation Steps:**

| Step | Command | Purpose |
|------|---------|---------|
| Clone with submodules | `git clone --recursive git@github.com:NVIDIA-NeMo/RL.git` | Includes `Megatron-Bridge`, `Automodel`, and `Gym` [docs/about/installation.md:50-51](). |
| Initialize submodules | `git submodule update --init --recursive` | Required if cloned without `--recursive` [docs/about/installation.md:54-55](). |
| Install uv | `curl -LsSf https://astral.sh/uv/install.sh \| sh` | Fast Python package manager [docs/about/installation.md:99-100](). |
| Create venv | `uv venv` | Isolated Python environment [docs/about/installation.md:108](). |
| Install dependencies | `uv sync` | Installs core dependencies from `pyproject.toml` [pyproject.toml:24-109](). |

For detailed installation instructions including system requirements, troubleshooting, and optional dependencies, see [Installation and Environment Setup](#2.1).

**Sources:** [pyproject.toml:24-109](), [docs/about/installation.md:50-51](), [docs/about/installation.md:54-55](), [docs/about/installation.md:99-100](), [docs/about/installation.md:108]()

## Quick Start Overview

Once installed, you can immediately run training examples using the `uv run` command. This command ensures the environment matches the lockfile before execution [uv.lock:1-11]().

### Basic Training Commands

```mermaid
graph LR
    UV["uv run"]
    SCRIPT["examples/run_grpo.py<br/>examples/run_sft.py<br/>examples/run_dpo.py"]
    CONFIG["--config path/to/config.yaml"]
    OVERRIDE["param.key=value"]
    
    UV --> SCRIPT
    SCRIPT --> CONFIG
    CONFIG --> OVERRIDE
```

**Example Commands:**

| Algorithm | Command | Description |
|-----------|---------|-------------|
| **GRPO** | `uv run examples/run_grpo.py` | Group Relative Policy Optimization [README.md:21-23](). |
| **SFT** | `uv run examples/run_sft.py` | Supervised fine-tuning [README.md:30-33](). |
| **DPO** | `uv run examples/run_dpo.py` | Direct Preference Optimization [README.md:30-33](). |

**Configuration Overrides:**

```bash
# Use a different model (example override syntax)
uv run examples/run_grpo.py policy.model_name="meta-llama/Llama-3.2-1B-Instruct"

# Scale to multiple GPUs locally (example override syntax)
uv run examples/run_sft.py cluster.gpus_per_node=1 logger.wandb.name="sft-dev"
```

For detailed examples with multiple GPUs, multi-node setups, and specific model families, see [Quick Start Examples](#2.2).

**Sources:** [README.md:21-23](), [README.md:30-33](), [uv.lock:1-11]()

## Backend Selection

A key decision when using NeMo RL is selecting the appropriate training and generation backends. This choice depends on model size, hardware availability, and performance requirements.

### Training Backend Selection

```mermaid
graph TB
    START{{"Model Size & Hardware"}}
    
    SMALL["Small Model<br/>&lt; 8B params<br/>Single Node"]
    MEDIUM["Medium Model<br/>8B-70B params<br/>Multi-Node"]
    LARGE["Large Model<br/>&gt; 70B params<br/>Many Nodes"]
    
    DTENSOR["✅ DTensor Backend<br/>DTensorPolicyWorker<br/>• PyTorch-native<br/>• FSDP2, TP, CP, SP<br/>• LoRA support"]
    
    MEGATRON["✅ Megatron Backend<br/>MegatronPolicyWorker<br/>• 6D parallelism<br/>• Sequence packing<br/>• FP8 training"]
    
    EITHER["✅ Either Backend<br/>• DTensor for research<br/>• Megatron for scale"]
    
    START --> SMALL
    START --> MEDIUM
    START --> LARGE
    
    SMALL --> DTENSOR
    MEDIUM --> EITHER
    LARGE --> MEGATRON
```

**Backend Configuration:**

| Backend | Config Key | When to Use |
|---------|-----------|-------------|
| **DTensor** | `policy.dtensor_cfg.enabled=True` | Models < 70B, research prototyping, LoRA support [README.md:30-33](). |
| **Megatron** | `policy.megatron_cfg.enabled=True` | Models > 70B, production scale, sequence packing, FP8 training [README.md:30-33](), [docs/fp8.md:62-68](). |

**Sources:** [README.md:30-33](), [docs/index.md:54-59](), [docs/fp8.md:62-68]()

### Generation Backend Selection

NeMo RL supports multiple generation backends to accelerate rollouts during training [README.md:17-18]().

```mermaid
graph TB
    START{{"Generation Needs"}}
    
    COLOCATED["Colocated Mode<br/>(Train & Gen on same GPUs)"]
    NONCOLOCATED["Non-Colocated Mode<br/>(Separate GPU pools)"]
    
    VLLM_COLOC["✅ vLLM<br/>VllmGenerationWorker<br/>• PagedAttention<br/>• Prefix caching<br/>• Best throughput"]
    
    VLLM_NONCOLOC["✅ vLLM<br/>• Same benefits<br/>• Weight streaming"]
    
    SGLANG["✅ SGLang<br/>SglangGenerationWorker<br/>• RadixAttention<br/>• HTTP weight updates"]
    
    MCORE["✅ Megatron Native<br/>MegatronPolicyWorker<br/>• No weight conversion"]
    
    START --> COLOCATED
    START --> NONCOLOCATED
    
    COLOCATED --> VLLM_COLOC
    COLOCATED --> MCORE
    
    NONCOLOCATED --> VLLM_NONCOLOC
    NONCOLOCATED --> SGLANG
    NONCOLOCATED --> MCORE
```

**Backend Configuration:**

| Backend | Config Key | Key Features |
|---------|-----------|--------------|
| **vLLM** | `policy.generation.backend="vllm"` | PagedAttention, high throughput, FP8 generation [docs/fp8.md:38-58](). |
| **SGLang** | `policy.generation.backend="sglang"` | RadixAttention, optimized for complex sampling [README.md:17](). |
| **Megatron** | `policy.generation.backend="megatron"` | Native MCore inference, no conversion overhead [README.md:30-33](). |

**Sources:** [README.md:17-18](), [README.md:30-33](), [docs/fp8.md:38-58]()

## Understanding the System Flow

When you run a training command, several key components interact to set up and execute the training job.

### CLI to Training Execution Flow

```mermaid
graph TB
    CLI["1. CLI Script<br/>examples/run_grpo.py"]
    YAML["2. Load YAML Config<br/>omegaconf.load"]
    MASTERCONFIG["3. MasterConfig Object<br/>TypedDict validation"]
    RAYINIT["4. init_ray()<br/>Connect/Start Cluster"]
    VCLUSTER["5. RayVirtualCluster<br/>Placement Groups"]
    REGISTRY["6. ACTOR_ENVIRONMENT_REGISTRY<br/>Lookup PY_EXECUTABLE"]
    ACTORS["7. Spawn Ray Actors<br/>RayWorkerGroup"]
    TRAIN["8. Training Loop<br/>Algorithm logic"]
    
    CLI --> YAML
    YAML --> MASTERCONFIG
    MASTERCONFIG --> RAYINIT
    RAYINIT --> VCLUSTER
    VCLUSTER --> REGISTRY
    REGISTRY --> ACTORS
    ACTORS --> TRAIN
```

**Key Code Entities:**

| Entity | Location | Purpose |
|--------|----------|---------|
| `init_ray()` | `nemo_rl/distributed/virtual_cluster.py` | Initializes or connects to a Ray cluster. |
| `RayVirtualCluster` | `nemo_rl/distributed/virtual_cluster.py` | Manages resource allocation via placement groups [nemo_rl/distributed/virtual_cluster.py:115](). |
| `RayWorkerGroup` | `nemo_rl/distributed/worker_group_utils.py` | Manages distributed Ray actor processes [nemo_rl/distributed/worker_group_utils.py:116](). |
| `ACTOR_ENVIRONMENT_REGISTRY` | `nemo_rl/distributed/ray_actor_environment_registry.py` | Maps worker classes to specific execution environments [nemo_rl/distributed/ray_actor_environment_registry.py:114](). |

**Sources:** [nemo_rl/distributed/virtual_cluster.py:115](), [nemo_rl/distributed/worker_group_utils.py:116](), [nemo_rl/distributed/ray_actor_environment_registry.py:114]()

### Virtual Environments and Actor Isolation

NeMo RL uses isolated virtual environments for different backends to avoid dependency conflicts. This is managed by setting specific environment variables for Ray [docker/Dockerfile:94-99]().

```mermaid
graph TB
    MAIN["Main Process<br/>uv run examples/run_grpo.py"]
    
    subgraph "Ray Virtual Environments"
        BASE_ENV["NEMO_RL_VENV_DIR<br/>/opt/ray_venvs"]
        GYM_ENV["NEMO_GYM_VENV_DIR<br/>/opt/gym_venvs"]
    end
    
    subgraph "Ray Actors"
        POLICY["MegatronPolicyWorker"]
        GEN_WORKER["VllmGenerationWorker"]
    end
    
    MAIN --> BASE_ENV
    
    POLICY --> BASE_ENV
    GEN_WORKER --> BASE_ENV
```

In containers, these environments are often pre-fetched to ensure fast startup and avoid runtime compilation contention [docker/Dockerfile:95-99](), [.github/actions/test-template/action.yml:135-138]().

**Sources:** [docker/Dockerfile:95-99](), [.github/actions/test-template/action.yml:135-138]()

## Next Steps

1. **Install NeMo RL** - Follow [Installation and Environment Setup](#2.1) for detailed instructions.
2. **Run Examples** - See [Quick Start Examples](#2.2) for hands-on training runs.
3. **Choose Your Algorithm** - Explore [Training Algorithms](#4) for GRPO, SFT, DPO, and more.
4. **Deploy at Scale** - Learn about [Cluster Deployment](#9) for production workloads.

---

# Page: Installation and Environment Setup

# Installation and Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actions/test-template/action.yml](.github/actions/test-template/action.yml)
- [.github/workflows/cicd-main.yml](.github/workflows/cicd-main.yml)
- [.python-version](.python-version)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.ngc_pytorch](docker/Dockerfile.ngc_pytorch)
- [docs/about/installation.md](docs/about/installation.md)
- [docs/assets/fp8_e2e_curve.png](docs/assets/fp8_e2e_curve.png)
- [docs/design-docs/dependency-management.md](docs/design-docs/dependency-management.md)
- [docs/fp8.md](docs/fp8.md)
- [docs/index.md](docs/index.md)
- [examples/configs/grpo_math_70B_megatron_fp8.yaml](examples/configs/grpo_math_70B_megatron_fp8.yaml)
- [examples/configs/grpo_math_8B_megatron_fp8.yaml](examples/configs/grpo_math_8B_megatron_fp8.yaml)
- [examples/nemo_gym/prefetch_omni_envs.yaml](examples/nemo_gym/prefetch_omni_envs.yaml)
- [nemo_rl/utils/prefetch_venvs.py](nemo_rl/utils/prefetch_venvs.py)
- [pyproject.toml](pyproject.toml)
- [pyrefly.toml](pyrefly.toml)
- [research/README.md](research/README.md)
- [research/template_project/.python-version](research/template_project/.python-version)
- [research/template_project/README.md](research/template_project/README.md)
- [research/template_project/pyproject.toml](research/template_project/pyproject.toml)
- [research/template_project/template_project/worker_extension.py](research/template_project/template_project/worker_extension.py)
- [research/template_project/tests/functional/single_update.sh](research/template_project/tests/functional/single_update.sh)
- [tests/functional/grpo_async_gym.sh](tests/functional/grpo_async_gym.sh)
- [tests/test_suites/nightly_gb200.txt](tests/test_suites/nightly_gb200.txt)
- [tests/unit/L0_Unit_Tests_Other.sh](tests/unit/L0_Unit_Tests_Other.sh)
- [tests/unit/utils/test_prefetch_venvs.py](tests/unit/utils/test_prefetch_venvs.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document provides comprehensive instructions for installing NeMo RL and setting up the development environment. It covers repository cloning, dependency management with `uv`, submodule initialization, and environment configuration for both bare metal and containerized deployments. NeMo RL uses a multi-environment architecture where different backends (vLLM, Megatron, DTensor) run in isolated virtual environments managed by Ray to prevent dependency conflicts [docs/design-docs/dependency-management.md:7-35]().

## Installation Overview

NeMo RL utilizes [uv](https://astral.sh/uv/) to manage heterogeneous Python environments across a Ray cluster, allowing each actor (worker) to use specific dependencies [docs/design-docs/dependency-management.md:25-30]().

```mermaid
graph TB
    subgraph "Prerequisites"
        OS["Operating System<br/>Linux"]
        PYTHON["Python 3.13.14<br/>(via pyproject.toml)"]
        UV["UV Package Manager<br/>v0.11.28"]
        CUDA["CUDA Drivers<br/>13.2+"]
    end
    
    subgraph "Repository Setup"
        CLONE["git clone --recursive"]
        SUBMODULES["Submodule Initialization<br/>3rdparty/ submodules"]
    end
    
    subgraph "Environment Creation"
        VENV["uv venv --seed<br/>Creates main environment"]
        SYNC["uv sync<br/>Installs dependencies"]
        EXTRAS["Optional Extras<br/>vllm, sglang, mcore, automodel"]
    end
    
    subgraph "Ray Worker Isolation"
        PREFETCH["prefetch_venvs.py<br/>Creates backend venvs"]
        REGISTRY["ACTOR_ENVIRONMENT_REGISTRY<br/>Maps actors to venvs"]
    end
    
    OS --> CLONE
    PYTHON --> VENV
    UV --> VENV
    CUDA --> SYNC
    
    CLONE --> SUBMODULES
    SUBMODULES --> VENV
    VENV --> SYNC
    
    SYNC --> PREFETCH
    PREFETCH --> REGISTRY
```
Sources: [pyproject.toml:16-57](), [docker/Dockerfile:109-113](), [docs/design-docs/dependency-management.md:41-43](), [nemo_rl/utils/prefetch_venvs.py:19-22]()

## System Requirements

### Operating System and Hardware

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **OS** | Linux (Ubuntu 24.04 recommended) | Primary development target [docker/Dockerfile:54]() |
| **Python** | 3.13.14 | Strict requirement via `pyproject.toml` [pyproject.toml:16]() |
| **CUDA** | 13.2+ | Default base image uses CUDA 13.2 [docker/Dockerfile:26]() |
| **GPU** | NVIDIA GPUs (H100, B200) | Supports `9.0` and `10.0` architectures [docker/Dockerfile:161-162]() |

Sources: [pyproject.toml:16](), [docker/Dockerfile:26](), [docker/Dockerfile:54](), [docker/Dockerfile:161-162]()

### System Dependencies

Low-level dependencies required for building kernels and extensions:

*   **Nsight Systems**: `nsight-systems-cli` for profiling [docker/Dockerfile:75-79]().
*   **CMake**: Version 4.0.3 for building `transformer-engine`, `mamba-ssm`, etc [docker/Dockerfile:96-106]().
*   **libnccl-net-ofi**: Required for AWS EFA multi-node communication [docker/Dockerfile:200-209]().

Sources: [docker/Dockerfile:75-79](), [docker/Dockerfile:96-106](), [docker/Dockerfile:200-209]()

## Repository Setup

### Cloning with Submodules

NeMo RL integrates several core libraries as git submodules within the `3rdparty/` directory [README.md:10]().

```bash
# Initial clone with submodules
git clone --recursive https://github.com/NVIDIA-NeMo/RL.git
cd RL

# If already cloned, initialize submodules
git submodule update --init --recursive
```

### Workspace Structure

The repository is configured as a `uv` workspace [uv.lock:65-70]().

| Path | Code Entity / Purpose |
|------|-----------------------|
| `3rdparty/Megatron-Bridge-workspace` | `megatron-bridge` package [3rdparty/Megatron-Bridge-workspace/setup.py:113-122]() |
| `3rdparty/Automodel-workspace/Automodel` | `nemo-automodel` package [.gitmodules:7-10]() |
| `3rdparty/Gym-workspace/Gym` | `nemo-gym` package [.gitmodules:11-15]() |
| `research/template_project` | `template-project` for new experiments [uv.lock:69]() |

Sources: [uv.lock:65-70](), [3rdparty/Megatron-Bridge-workspace/setup.py:113-122]()

## Dependency Management with UV

NeMo RL uses [uv](https://astral.sh/uv/) for all dependency management. It is recommended to use `uv run` to ensure execution within the locked environment [docs/design-docs/dependency-management.md:54-60]().

### Creating the Environment

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create the main virtual environment
uv venv --seed
```

### Dependency Installation Patterns

#### Core Installation
Installs base requirements including `torch==2.11.0`, `ray[default]>=2.55.1`, and `transformers>=5.5.0` [pyproject.toml:28-57]().

```bash
uv sync
```

#### Backend-Specific Extras
NeMo RL uses "extras" to manage heavy backend dependencies [pyproject.toml:111-167]().

| Extra | Purpose | Key Dependencies |
|-------|---------|------------------|
| `vllm` | High-throughput inference | `vllm`, `flashinfer`, `deep_gemm` [pyproject.toml:132-152]() |
| `mcore` | Large-scale training | `megatron-core`, `transformer-engine`, `muon` [pyproject.toml:153-167]() |
| `automodel` | DTensor-based training | `nemo-automodel`, `transformer-engine` [pyproject.toml:121-130]() |
| `fsdp` | PyTorch FSDP training | `flash-attn`, `mamba-ssm` [pyproject.toml:112-120]() |

```bash
# Example: Install for Megatron training with vLLM generation
uv sync --extra mcore --extra vllm
```
Sources: [pyproject.toml:28-167](), [docs/design-docs/dependency-management.md:47-58]()

## Ray Worker Virtual Environments

### The Isolation Problem
Different backends often have conflicting requirements. NeMo RL solves this by spawning Ray actors into isolated virtual environments managed via `PY_EXECUTABLES` [docs/design-docs/dependency-management.md:41-43]().

### Actor Environment Registry
The `ACTOR_ENVIRONMENT_REGISTRY` maps worker classes to specific `uv` environments [docs/design-docs/dependency-management.md:43]().

```mermaid
graph LR
    subgraph "Registry Mapping"
        VLLM_W["VllmGenerationWorker"] -- maps to --> VLLM_EXE["PY_EXECUTABLES.VLLM"]
        DT_W["DTensorPolicyWorker"] -- maps to --> AUTO_EXE["PY_EXECUTABLES.AUTOMODEL"]
        MC_W["MegatronPolicyWorker"] -- maps to --> MCORE_EXE["PY_EXECUTABLES.MCORE"]
    end

    subgraph "Filesystem (NEMO_RL_VENV_DIR)"
        VLLM_EXE --> V_DIR["/opt/ray_venvs/..."]
        AUTO_EXE --> A_DIR["/opt/ray_venvs/..."]
        MCORE_EXE --> M_DIR["/opt/ray_venvs/..."]
    end
```

### Prefetching Environments
To avoid high startup latency, the `prefetch_venvs.py` utility creates all required virtual environments upfront [nemo_rl/utils/prefetch_venvs.py:25-35]().

```bash
# Prefetch all venvs defined in the registry
uv run nemo_rl/utils/prefetch_venvs.py
```
Sources: [docs/design-docs/dependency-management.md:41-75](), [nemo_rl/utils/prefetch_venvs.py:25-85]()

## Docker and Containerization

The primary deployment method is the `docker/Dockerfile`, which uses a multi-stage build [docker/Dockerfile:1-123]().

### Build Stages
1.  **base**: Installs system tools and `uv` [docker/Dockerfile:53-94]().
2.  **hermetic**: Syncs dependencies and builds custom kernels (vLLM, FlashInfer) [docker/Dockerfile:126-170]().
3.  **release**: Final production image with source code and prefetched venvs [docker/Dockerfile:172-195]().

### Container Environment Variables
*   `NRL_CONTAINER=1`: Indicates container environment [docker/Dockerfile:55]().
*   `RAY_ENABLE_UV_RUN_RUNTIME_ENV=0`: Disables Ray's default `uv` handling in favor of NeMo RL's optimized logic [docker/Dockerfile:118]().
*   `NEMO_RL_VENV_DIR=/opt/ray_venvs`: Root directory for worker isolation [docker/Dockerfile:119]().

Sources: [docker/Dockerfile:53-195](), [docker/Dockerfile:55](), [docker/Dockerfile:118](), [docker/Dockerfile:119]()

## Development Workflow

### Research Template
For new research projects, use the `template-project` [uv.lock:69]().

```bash
cp -r research/template_project research/my_experiment
```

### Testing the Setup
Verify the installation by running unit or functional tests [.github/actions/test-template/action.yml:139-140]().

```bash
# Run unit tests (Catch-all shard)
bash tests/unit/L0_Unit_Tests_Other.sh

# Run a functional test (via template)
bash research/template_project/tests/functional/single_update.sh
```
Sources: [tests/unit/L0_Unit_Tests_Other.sh:30-40](), [.github/actions/test-template/action.yml:139-140]()

---

# Page: Quick Start Examples

# Quick Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/about/installation.md](docs/about/installation.md)
- [docs/assets/fp8_e2e_curve.png](docs/assets/fp8_e2e_curve.png)
- [docs/fp8.md](docs/fp8.md)
- [docs/guides/grpo.md](docs/guides/grpo.md)
- [docs/guides/sft.md](docs/guides/sft.md)
- [docs/index.md](docs/index.md)
- [examples/configs/grpo_math_70B_megatron_fp8.yaml](examples/configs/grpo_math_70B_megatron_fp8.yaml)
- [examples/configs/grpo_math_8B_megatron_fp8.yaml](examples/configs/grpo_math_8B_megatron_fp8.yaml)
- [examples/configs/grpo_multiple_datasets.yaml](examples/configs/grpo_multiple_datasets.yaml)
- [examples/configs/recipes/vlm/vlm_grpo-nemotron-omni-30ba3b-circle-click-2n8g-megatron-tp2ep8.v1.yaml](examples/configs/recipes/vlm/vlm_grpo-nemotron-omni-30ba3b-circle-click-2n8g-megatron-tp2ep8.v1.yaml)
- [examples/custom_dataloader/custom_dataloader.py](examples/custom_dataloader/custom_dataloader.py)
- [examples/nemo_gym/run_grpo_nemo_gym.py](examples/nemo_gym/run_grpo_nemo_gym.py)
- [examples/run_grpo.py](examples/run_grpo.py)
- [examples/run_grpo_sliding_puzzle.py](examples/run_grpo_sliding_puzzle.py)
- [examples/run_sft.py](examples/run_sft.py)
- [examples/run_vlm_grpo.py](examples/run_vlm_grpo.py)
- [nemo_rl/data/__init__.py](nemo_rl/data/__init__.py)
- [nemo_rl/data/dataloader.py](nemo_rl/data/dataloader.py)
- [nemo_rl/data/datasets/preference_datasets/__init__.py](nemo_rl/data/datasets/preference_datasets/__init__.py)
- [nemo_rl/data/datasets/preference_datasets/binary_preference_dataset.py](nemo_rl/data/datasets/preference_datasets/binary_preference_dataset.py)
- [nemo_rl/data/datasets/preference_datasets/helpsteer3.py](nemo_rl/data/datasets/preference_datasets/helpsteer3.py)
- [nemo_rl/data/datasets/preference_datasets/preference_dataset.py](nemo_rl/data/datasets/preference_datasets/preference_dataset.py)
- [nemo_rl/data/datasets/response_datasets/__init__.py](nemo_rl/data/datasets/response_datasets/__init__.py)
- [nemo_rl/data/datasets/response_datasets/gsm8k.py](nemo_rl/data/datasets/response_datasets/gsm8k.py)
- [nemo_rl/data/datasets/response_datasets/numinamath.py](nemo_rl/data/datasets/response_datasets/numinamath.py)
- [nemo_rl/data/datasets/response_datasets/openr1_math.py](nemo_rl/data/datasets/response_datasets/openr1_math.py)
- [nemo_rl/data/datasets/response_datasets/response_dataset.py](nemo_rl/data/datasets/response_datasets/response_dataset.py)
- [nemo_rl/data/datasets/utils.py](nemo_rl/data/datasets/utils.py)
- [nemo_rl/data/llm_message_utils.py](nemo_rl/data/llm_message_utils.py)
- [nemo_rl/data/multimodal_utils.py](nemo_rl/data/multimodal_utils.py)
- [nemo_rl/data/utils.py](nemo_rl/data/utils.py)
- [tests/test_suites/nightly_gb200.txt](tests/test_suites/nightly_gb200.txt)
- [tests/unit/data/datasets/test_numinamath_dataset.py](tests/unit/data/datasets/test_numinamath_dataset.py)
- [tests/unit/data/datasets/test_response_dataset.py](tests/unit/data/datasets/test_response_dataset.py)
- [tests/unit/data/datasets/test_response_dataset_registry.py](tests/unit/data/datasets/test_response_dataset_registry.py)
- [tests/unit/data/test_llm_message_utils.py](tests/unit/data/test_llm_message_utils.py)

</details>



This page provides basic examples for running training experiments with NeMo RL. After completing [Installation and Environment Setup](), use these examples to launch your first GRPO, SFT, DPO, RM, or Distillation runs.

For detailed guides on each algorithm, see [Training Algorithms](). For advanced deployment configurations, see [Cluster Deployment]().

## Prerequisites

Before running any examples, ensure you have:
- Completed the installation steps in [Installation and Environment Setup]()
- Set required environment variables: `HF_HOME`, `WANDB_API_KEY` (if using wandb), `HF_DATASETS_CACHE`
- Authenticated with HuggingFace: `huggingface-cli login` (required for gated models like Llama)

All commands should be run from the repository root using `uv run` to ensure proper environment management.

## Command Structure

All training scripts follow a consistent pattern:

```bash
uv run examples/run_<algorithm>.py [--config <yaml_file>] [overrides...]
```

### Command Execution Flow

```mermaid
flowchart TD
    User["uv run examples/run_grpo.py"]
    ParseArgs["parse_args()<br/>argparse.ArgumentParser"]
    LoadConfig["load_config()<br/>OmegaConf.load()"]
    ParseOverrides["parse_hydra_overrides()<br/>apply CLI overrides"]
    InitRay["init_ray()<br/>ray.init()"]
    SetupData["setup_data()<br/>load_response_dataset()"]
    SetupFn["grpo.setup()<br/>Policy, VllmGeneration,<br/>RayVirtualCluster"]
    TrainFn["grpo_train()<br/>or async_grpo_train()"]
    
    User --> ParseArgs
    ParseArgs --> LoadConfig
    LoadConfig --> ParseOverrides
    ParseOverrides --> InitRay
    InitRay --> SetupData
    SetupData --> SetupFn
    SetupFn --> TrainFn
```

**Diagram: GRPO command execution pipeline from CLI to training loop**

Sources: [examples/run_sft.py:41-51](), [examples/run_sft.py:161-210](), [docs/guides/grpo.md:5-13]()

## Single-Node Examples

### GRPO: DTensor Backend

Run GRPO training on a 1.5B parameter model using the DTensor backend (PyTorch FSDP2):

```bash
# Single GPU (default)
uv run examples/run_grpo.py

# 8 GPUs
uv run examples/run_grpo.py cluster.gpus_per_node=8
```

**Default configuration:** [examples/configs/grpo_math_1B.yaml:1-158]()

**Key configuration sections:**
| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `policy.model_name` | `Qwen/Qwen2.5-1.5B` | HuggingFace model identifier |
| `grpo.num_prompts_per_step` | `32` | Prompts processed per training step |
| `grpo.num_generations_per_prompt` | `16` | Rollouts generated per prompt |
| `policy.train_global_batch_size` | `512` | Total batch size across all GPUs |
| `policy.dtensor_cfg.enabled` | `true` | Use DTensor backend |
| `policy.dtensor_cfg._v2` | `true` | Use FSDP2/DTensor V2 |
| `loss_fn.reference_policy_kl_penalty` | `0.01` | KL penalty weight |

Sources: [examples/configs/grpo_math_1B.yaml:2-117]()

### GRPO: Megatron Backend

Run GRPO using the Megatron Core backend for advanced parallelism:

```bash
# Single GPU
uv run examples/run_grpo.py \
  --config examples/configs/grpo_math_1B_megatron.yaml

# 8 GPUs with tensor parallelism
uv run examples/run_grpo.py \
  --config examples/configs/grpo_math_1B_megatron.yaml \
  cluster.gpus_per_node=8 \
  policy.megatron_cfg.tensor_model_parallel_size=2
```

**Configuration:** [examples/configs/grpo_math_1B_megatron.yaml:1-206]()

**Key differences from DTensor:**
- Uses `policy.megatron_cfg.enabled=true` [examples/configs/grpo_math_1B_megatron.yaml:85]() instead of `policy.dtensor_cfg.enabled=true`.
- Supports 6D parallelism: `tensor_model_parallel_size`, `pipeline_model_parallel_size`, `context_parallel_size`, etc. [examples/configs/grpo_math_1B_megatron.yaml:100-106]().
- Requires `policy.optimizer=null` [examples/configs/grpo_math_1B_megatron.yaml:82]() — uses Megatron's optimizer configuration at `policy.megatron_cfg.optimizer`.
- Enables sequence packing by default for performance [examples/configs/grpo_math_1B_megatron.yaml:71]().

Sources: [examples/configs/grpo_math_1B_megatron.yaml:44-154]()

### Configuration Loading and Backend Selection

```mermaid
flowchart TB
    YAML["YAML Config File<br/>examples/configs/grpo_math_1B.yaml"]
    LoadFn["load_config()<br/>nemo_rl/utils/config.py"]
    OmegaConf["OmegaConf.to_container()"]
    ParseOverrides["parse_hydra_overrides()<br/>Apply CLI args"]
    MasterConfig["MasterConfig TypedDict<br/>policy, grpo, loss_fn, data, etc."]
    
    PolicyInit["Policy Worker Setup"]
    BackendCheck{"policy.dtensor_cfg.enabled<br/>or policy.megatron_cfg.enabled"}
    DTensorWorker["DTensorPolicyWorker<br/>FSDP2 + TP + CP + SP"]
    MegatronWorker["MegatronPolicyWorker<br/>6D Parallelism"]
    
    YAML --> LoadFn
    LoadFn --> OmegaConf
    OmegaConf --> ParseOverrides
    ParseOverrides --> MasterConfig
    MasterConfig --> PolicyInit
    PolicyInit --> BackendCheck
    BackendCheck -->|"dtensor_cfg.enabled=true"| DTensorWorker
    BackendCheck -->|"megatron_cfg.enabled=true"| MegatronWorker
```

**Diagram: Configuration loading and training backend selection mechanism**

Sources: [examples/run_sft.py:170-177](), [examples/configs/grpo_math_1B.yaml:115-146]()

### Supervised Fine-Tuning (SFT)

Train a model using supervised fine-tuning:

```bash
# Single GPU (default)
uv run examples/run_sft.py

# 8 GPUs with larger model
uv run examples/run_sft.py \
  policy.model_name="meta-llama/Llama-3.2-3B" \
  policy.train_global_batch_size=128 \
  cluster.gpus_per_node=8
```

**Default configuration:** [examples/configs/sft.yaml:1-206]()

**Key parameters:**
| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `policy.model_name` | `meta-llama/Llama-3.2-1B` | Model to fine-tune |
| `sft.max_num_steps` | `60` | Maximum training steps |
| `sft.val_period` | `10` | Validation frequency |
| `policy.tokenizer.chat_template` | Custom Jinja | Template for formatting data |

Sources: [examples/configs/sft.yaml:2-37](), [examples/run_sft.py:9-15]()

### Direct Preference Optimization (DPO)

Train with preference data:

```bash
# Single GPU (default)
uv run examples/run_dpo.py

# 8 GPUs with custom parameters
uv run python examples/run_dpo.py \
  policy.model_name="meta-llama/Llama-3.2-3B-Instruct" \
  policy.train_global_batch_size=256 \
  cluster.gpus_per_node=8
```

**Default configuration:** [examples/configs/dpo.yaml:1-206]()

**Key parameters:**
| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `policy.model_name` | `meta-llama/Llama-3.2-1B-Instruct` | Actor model |
| `dpo.reference_policy_kl_penalty` | `0.05` | KL penalty coefficient |
| `dpo.preference_loss_weight` | `1` | Weight for preference loss |
| `policy.train_global_batch_size` | `128` | Number of preference samples per batch |

Sources: [examples/configs/dpo.yaml:2-47]()

### Reward Model Training

Train a Bradley-Terry reward model using preference data:

```bash
# Single GPU (default)
uv run examples/run_rm.py

# 8 GPUs
uv run examples/run_rm.py cluster.gpus_per_node=8
```

**Default configuration:** [examples/configs/rm.yaml:1-151]()

**Key parameters:**
| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `policy.model_name` | `meta-llama/Llama-3.2-1B-Instruct` | Base model |
| `policy.reward_model_cfg.enabled` | `true` | Enable RM mode |
| `policy.reward_model_cfg.reward_model_type` | `bradley_terry` | RM type |
| `rm.val_period` | `16` | Validation frequency |

Sources: [examples/configs/rm.yaml:2-44]()

### On-Policy Distillation

Distill knowledge from a teacher model to a student where the student generates sequences and aligns logits:

```bash
# Single GPU (default)
uv run examples/run_distillation.py

# 8 GPUs with custom teacher/student
uv run examples/run_distillation.py \
  policy.model_name="Qwen/Qwen3-1.7B-Base" \
  teacher.model_name="Qwen/Qwen3-4B" \
  cluster.gpus_per_node=8
```

**Default configuration:** [examples/configs/distillation_math.yaml:1-205]()

**Key parameters:**
| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `policy.model_name` | `Qwen/Qwen3-1.7B-Base` | Student model |
| `teacher.model_name` | `Qwen/Qwen3-7B` | Teacher model (defined in YAML) |
| `distillation.topk_logits_k` | `64` | Top-k logits for distillation |
| `loss_fn.kl_type` | `mixed` | KL divergence type |

Sources: [examples/configs/distillation_math.yaml:3-34](), [examples/configs/distillation_math.yaml:194-205]()

## Algorithm Entry Points and Training Functions

```mermaid
flowchart LR
    subgraph EntryPoints["Entry Point Scripts"]
        GRPO_PY["examples/run_grpo.py"]
        SFT_PY["examples/run_sft.py"]
        DPO_PY["examples/run_dpo.py"]
        RM_PY["examples/run_rm.py"]
        DIST_PY["examples/run_distillation.py"]
    end
    
    subgraph SetupFns["Setup Functions"]
        SFT_DATA["setup_data()<br/>examples/run_sft.py:60"]
        GRPO_SETUP["grpo.setup()"]
        SFT_SETUP["sft.setup()"]
    end
    
    subgraph TrainFns["Training Loop Functions"]
        GRPO_TRAIN["grpo_train()"]
        SFT_TRAIN["sft_train()<br/>examples/run_sft.py:24"]
    end
    
    GRPO_PY --> GRPO_SETUP
    SFT_PY --> SFT_DATA
    SFT_DATA --> SFT_SETUP
    
    GRPO_SETUP --> GRPO_TRAIN
    SFT_SETUP --> SFT_TRAIN
```

**Diagram: Algorithm entry points map to setup and training functions**

**Default Configuration Files:**
| Algorithm | Default Config | Alternative Configs |
|-----------|---------------|---------------------|
| GRPO | [examples/configs/grpo_math_1B.yaml]() | [grpo_math_1B_megatron.yaml](), [vlm_grpo_3B.yaml]() |
| SFT | [examples/configs/sft.yaml]() | [sft_openmathinstruct2.yaml]() |
| DPO | [examples/configs/dpo.yaml]() | — |
| RM | [examples/configs/rm.yaml]() | — |
| Distillation | [examples/configs/distillation_math.yaml]() | — |

Sources: [examples/run_sft.py:24-31](), [examples/run_sft.py:60-158](), [examples/configs/grpo_math_1B_megatron.yaml:2-4]()

## Configuration Override Patterns

All examples support command-line configuration overrides using dot-notation. This is handled via `parse_hydra_overrides` which applies CLI arguments to the loaded OmegaConf object.

### Common Override Examples

```bash
# Change model
uv run examples/run_grpo.py \
  policy.model_name="meta-llama/Llama-3.2-1B-Instruct"

# Adjust batch sizes
uv run examples/run_grpo.py \
  policy.train_global_batch_size=256 \
  policy.train_micro_batch_size=2

# Enable LoRA
uv run examples/run_grpo.py \
  policy.dtensor_cfg.lora_cfg.enabled=true
```

Sources: [examples/configs/grpo_math_1B.yaml:101-134](), [examples/run_sft.py:21-28](), [docs/guides/sft.md:21-27]()

## Configuration Parameters Reference

### Core Configuration Sections

| Section | Purpose | Example Parameters |
|---------|---------|-------------------|
| `policy` | Model and training setup | `model_name`, `train_global_batch_size`, `precision` |
| `grpo`/`sft`/`dpo` | Algorithm-specific | `num_prompts_per_step`, `max_num_steps`, `val_period` |
| `checkpointing` | Checkpoint management | `enabled`, `checkpoint_dir`, `keep_top_k` |
| `logger` | Logging configuration | `wandb_enabled`, `tensorboard_enabled` |
| `data` | Dataset configuration | `train.dataset_name`, `validation.dataset_name` |

Sources: [examples/configs/grpo_math_1B.yaml:2-101](), [examples/configs/sft.yaml:2-39]()

### Policy Configuration Structure

```mermaid
flowchart TB
    PolicyConfig["PolicyConfig TypedDict"]
    
    Model["model_name: str<br/>tokenizer: dict<br/>precision: str"]
    Batch["train_global_batch_size: int<br/>train_micro_batch_size: int<br/>max_total_sequence_length: int"]
    
    Backend["Training Backend"]
    DTensorCfg["dtensor_cfg: dict<br/>enabled, tensor_parallel_size,<br/>sequence_parallel, lora_cfg"]
    MegatronCfg["megatron_cfg: dict<br/>enabled, tensor_model_parallel_size,<br/>pipeline_model_parallel_size, peft"]
    
    Opt["optimizer: dict<br/>scheduler: list | dict"]
    
    Gen["generation: dict<br/>backend: 'vllm' | 'megatron'"]
    
    PolicyConfig --> Model
    PolicyConfig --> Batch
    PolicyConfig --> Backend
    PolicyConfig --> Opt
    PolicyConfig --> Gen
    
    Backend --> DTensorCfg
    Backend --> MegatronCfg
```

**Diagram: Policy configuration structure and nested configuration types**

Sources: [examples/configs/grpo_math_1B.yaml:100-171](), [examples/configs/sft.yaml:32-107]()

## Validation and Checkpointing

All algorithms support periodic validation and checkpoint saving using the `checkpointing` block. The system tracks metrics (e.g., `val:accuracy` or `val:val_loss`) to determine the `keep_top_k` best models.

```bash
# Configure checkpointing
uv run examples/run_grpo.py \
  checkpointing.enabled=true \
  checkpointing.checkpoint_dir="results/grpo_experiment" \
  checkpointing.metric_name="val:accuracy" \
  checkpointing.higher_is_better=true \
  checkpointing.keep_top_k=3 \
  checkpointing.save_period=10
```

**Checkpoint Configuration:**
| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `enabled` | Enable checkpoint saving | `true`/`false` |
| `checkpoint_dir` | Directory for checkpoints | `"results/experiment_name"` |
| `metric_name` | Metric to track for best checkpoint | `val:accuracy`, `val:val_loss` |
| `higher_is_better` | Whether higher metric is better | `true` for accuracy, `false` for loss |
| `keep_top_k` | Number of best checkpoints to keep | `3` |
| `save_period` | Save checkpoint every N steps | `10` |

Sources: [examples/configs/grpo_math_1B.yaml:88-98](), [examples/configs/sft.yaml:17-25]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/nsys-multi-report-view.png](docs/assets/nsys-multi-report-view.png)
- [docs/cluster.md](docs/cluster.md)
- [docs/design-docs/logger.md](docs/design-docs/logger.md)
- [docs/design-docs/training-backends.md](docs/design-docs/training-backends.md)
- [docs/nsys-profiling.md](docs/nsys-profiling.md)
- [docs/testing.md](docs/testing.md)
- [nemo_rl/distributed/ray_actor_environment_registry.py](nemo_rl/distributed/ray_actor_environment_registry.py)
- [nemo_rl/distributed/virtual_cluster.py](nemo_rl/distributed/virtual_cluster.py)
- [nemo_rl/distributed/worker_group_utils.py](nemo_rl/distributed/worker_group_utils.py)
- [nemo_rl/distributed/worker_groups.py](nemo_rl/distributed/worker_groups.py)
- [nemo_rl/utils/nsys.py](nemo_rl/utils/nsys.py)
- [nemo_rl/utils/venvs.py](nemo_rl/utils/venvs.py)
- [ray.sub](ray.sub)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [tests/unit/distributed/test_topology_placement.py](tests/unit/distributed/test_topology_placement.py)
- [tests/unit/distributed/test_virtual_cluster.py](tests/unit/distributed/test_virtual_cluster.py)
- [tests/unit/distributed/test_worker_groups.py](tests/unit/distributed/test_worker_groups.py)

</details>



This page explains the fundamental architecture of NeMo RL, focusing on its distributed computing model, policy abstractions, and backend systems. NeMo RL is designed to scale post-training (RLHF, SFT, DPO) from single-GPU setups to massive multi-node clusters using a modular, actor-based approach.

---

## System Overview

NeMo RL is built on a **distributed actor model** using Ray for resource management. The architecture separates concerns into four primary layers:

1.  **Ray Infrastructure**: Virtual clusters and placement groups manage GPU/CPU resources.
2.  **Worker Groups**: Collections of distributed actors execute training and generation tasks.
3.  **Policy Abstraction**: A unified interface for different training backends (DTensor, Megatron).
4.  **Generation Backends**: Specialized inference engines (vLLM, SGLang, Megatron) for fast rollout generation.

### High-Level Component Diagram

The following diagram maps high-level system components to their corresponding code entities and directories.

```mermaid
graph TB
    subgraph UserLayer["User Interface"]
        CLI["CLI Scripts<br/>examples/run_grpo.py<br/>examples/run_sft.py"]
        YAML["YAML Configs<br/>examples/configs/"]
    end
    
    subgraph AlgoLayer["Training Algorithms"]
        GRPO["GRPO/SFT/DPO<br/>nemo_rl/algorithms/"]
    end
    
    subgraph PolicyLayer["Policy Abstraction"]
        PolicyAPI["Policy Interface<br/>nemo_rl/models/policy/lm_policy.py"]
        DTWorker["DTensorPolicyWorker"]
        MWorker["MegatronPolicyWorker"]
    end
    
    subgraph GenLayer["Generation Backends"]
        VLLMWorker["VllmGenerationWorker"]
        SGWorker["SGLangGenerationWorker"]
        MCoreGen["Megatron Inference"]
    end
    
    subgraph RayLayer["Ray Infrastructure"]
        VCluster["RayVirtualCluster<br/>nemo_rl/distributed/virtual_cluster.py"]
        WGroup["RayWorkerGroup<br/>nemo_rl/distributed/worker_groups.py"]
        Builder["RayWorkerBuilder"]
    end
    
    subgraph EnvLayer["Environment Management"]
        Registry["ACTOR_ENVIRONMENT_REGISTRY<br/>ray_actor_environment_registry.py"]
        Venvs["PY_EXECUTABLES<br/>nemo_rl/distributed/virtual_cluster.py"]
    end
    
    CLI --> YAML
    YAML --> GRPO
    GRPO --> PolicyAPI
    PolicyAPI --> DTWorker
    PolicyAPI --> MWorker
    GRPO --> VLLMWorker
    
    DTWorker --> WGroup
    MWorker --> WGroup
    VLLMWorker --> WGroup
    SGWorker --> WGroup
    
    WGroup --> VCluster
    WGroup --> Builder
    Builder --> Registry
    Registry --> Venvs
```

**Sources:** [nemo_rl/distributed/virtual_cluster.py:55-78](), [nemo_rl/distributed/worker_groups.py:132-139]()

---

## Distributed Computing with Ray

NeMo RL leverages **Ray** to manage distributed execution. This allows the framework to handle complex parallelism strategies (Tensor, Pipeline, Data Parallelism) across heterogeneous clusters.

### RayVirtualCluster and Placement Groups
The `RayVirtualCluster` class is responsible for creating **Placement Groups**, which reserve specific bundles of CPUs and GPUs on the cluster to ensure that distributed workers are co-located or distributed according to the training requirements [nemo_rl/distributed/virtual_cluster.py:22-28](). For details, see [Distributed Computing with Ray](#3.2).

### Isolated Environments (PY_EXECUTABLES)
NeMo RL uses the `PY_EXECUTABLES` abstraction to run different workers in isolated virtual environments [nemo_rl/distributed/virtual_cluster.py:55-78](). This allows a single training job to use `vLLM` for generation and `Megatron-Core` for training, even if they have conflicting library requirements.
*   `FSDP`: Environment for DTensor/PyTorch FSDP2 workers [nemo_rl/distributed/virtual_cluster.py:64-65]().
*   `MCORE`: Environment for Megatron-Core workers [nemo_rl/distributed/virtual_cluster.py:70-71]().
*   `VLLM`: Environment for vLLM generation workers [nemo_rl/distributed/virtual_cluster.py:61-62]().
*   `SGLANG`: Environment for SGLang generation workers [nemo_rl/distributed/virtual_cluster.py:76-77]().

**Sources:** [nemo_rl/distributed/virtual_cluster.py:55-78](), [ray.sub:125-127]()

---

## Policy Abstraction and Lifecycle

The `Policy` class acts as the primary interface for all LLM-based RL operations. It abstracts away the underlying training backend, allowing algorithms like GRPO or DPO to work seamlessly with either Megatron or DTensor.

### Key Interface Methods
*   `train(batch)`: Performs forward, backward, and optimizer steps.
*   `get_logprobs(batch)`: Computes log probabilities for importance sampling.
*   `generate(batch)`: Generates completions using the configured generation backend.

For details on the interface and worker initialization logic, see [Policy Abstraction and Lifecycle](#3.3).

**Sources:** [nemo_rl/distributed/ray_actor_environment_registry.py:37-38]()

---

## Worker Group Management

The `RayWorkerGroup` is the core orchestrator for parallel execution. It manages a set of Ray actors, handles data sharding, and ensures environment variables (like `RANK` and `WORLD_SIZE`) are correctly propagated to every process [nemo_rl/distributed/worker_groups.py:132-139]().

### Data Distribution
NeMo RL uses specialized data structures to manage tensors across distributed workers. It supports:
*   **Sharding**: Splitting global batches into micro-batches for DP ranks.
*   **Sequence Packing**: Efficiently packing multiple short sequences into a single block to minimize padding.

For details on actor management and data flow, see [Worker Group Management](#3.4).

**Sources:** [nemo_rl/distributed/worker_groups.py:132-170](), [nemo_rl/distributed/worker_groups.py:304-350]()

---

## Training and Generation Backends

NeMo RL supports multiple backends to optimize for different model sizes and hardware constraints.

### Training Backends
*   **DTensor (FSDP2)**: Best for models < 70B parameters. Uses PyTorch-native distributed tensors.
*   **Megatron-Core**: Best for very large models (> 70B) or multi-node scaling with 6D parallelism.
For details, see [Training Backends](#3.5).

### Generation Backends
During RL training, rollouts must be generated quickly. NeMo RL supports:
*   **vLLM**: High-throughput PagedAttention-based inference.
*   **SGLang**: Fast inference with optimized prefix caching.
*   **Megatron**: Native inference for Megatron-trained models.
*   **TRT-LLM**: TensorRT-LLM for optimized inference.
For details, see [Generation Backends](#3.6).

**Sources:** [docs/design-docs/training-backends.md:4-8](), [nemo_rl/distributed/ray_actor_environment_registry.py:34-42]()

---

## Component Interaction Diagram

This diagram shows how a training algorithm (e.g., GRPO) interacts with the distributed infrastructure to perform a single training step.

```mermaid
sequenceDiagram
    participant Algo as GRPO Algorithm
    participant WG as RayWorkerGroup
    participant Policy as Policy (LM_Policy)
    participant Cluster as RayVirtualCluster
    
    Algo->>Cluster: Request Resources (Placement Groups)
    Cluster-->>Algo: Resource Handles
    
    Algo->>Policy: Initialize (Weights/Config)
    Policy->>WG: Spawn Workers (DTensor/Megatron)
    
    Note over Algo, WG: Training Loop Start
    
    Algo->>WG: generate(prompts)
    WG-->>Algo: rollouts (BatchedDataDict)
    
    Algo->>WG: train(rollouts + rewards)
    WG->>WG: Shard data across RANKS
    WG-->>Algo: loss/metrics
    
    Note over Algo, WG: Training Loop End
```

**Sources:** [nemo_rl/distributed/worker_groups.py:132-165](), [nemo_rl/distributed/virtual_cluster.py:21-31]()

---

# Page: System Architecture Overview

# System Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adding-new-models.md](docs/adding-new-models.md)
- [docs/design-docs/chat-datasets.md](docs/design-docs/chat-datasets.md)
- [docs/design-docs/design-and-philosophy.md](docs/design-docs/design-and-philosophy.md)
- [docs/design-docs/generation.md](docs/design-docs/generation.md)
- [docs/design-docs/padding.md](docs/design-docs/padding.md)
- [docs/design-docs/training-backends.md](docs/design-docs/training-backends.md)
- [docs/design-docs/uv.md](docs/design-docs/uv.md)
- [docs/local-workstation.md](docs/local-workstation.md)
- [nemo_rl/distributed/batched_data_dict.py](nemo_rl/distributed/batched_data_dict.py)
- [tests/unit/distributed/test_batched_data_dict.py](tests/unit/distributed/test_batched_data_dict.py)
- [tools/model_diagnostics/1.max_model_len_respected.py](tools/model_diagnostics/1.max_model_len_respected.py)
- [tools/model_diagnostics/2.long_generation_decode_vs_prefill.py](tools/model_diagnostics/2.long_generation_decode_vs_prefill.py)
- [tools/model_diagnostics/5.prefix_caching_nan.py](tools/model_diagnostics/5.prefix_caching_nan.py)

</details>



## Purpose and Scope

This document presents the high-level system architecture of NeMo RL, explaining how the major subsystems interact to enable scalable post-training of large language models (LLMs) and multimodal models (VLMs). It covers:

- The five-layer architecture from user configuration to distributed execution.
- Core component relationships and data flow between training and generation.
- Backend selection criteria and deployment modes (colocated vs. non-colocated).
- Key abstractions like `Policy`, `RayWorkerGroup`, and `RayVirtualCluster`.

NeMo RL is designed for flexibility, allowing both native PyTorch-only paths for research and high-performance Megatron Core paths for production scale [README.md:68-75]().

**Sources**: [README.md:68-75](), [docs/index.md:1-6]()

## Five-Layer Architecture

NeMo RL is organized into five distinct architectural layers that separate concerns and enable flexible configuration:

```mermaid
graph TB
    subgraph Layer1["1. User Interface Layer"]
        CLI["CLI Entry Points<br/>run_grpo.py<br/>run_sft.py<br/>run_dpo.py"]
        YAML["YAML Configuration<br/>PolicyConfig<br/>GenerationConfig<br/>AlgorithmConfig"]
    end
    
    subgraph Layer2["2. Training Algorithms Layer"]
        GRPO["GRPO<br/>nemo_rl/algorithms/grpo.py"]
        SFT["SFT<br/>docs/guides/sft.md"]
        DPO["DPO<br/>docs/guides/dpo.md"]
        GDPO["GDPO<br/>README.md:24-26"]
        DAPO["DAPO/ProRLv2<br/>README.md:47-48"]
    end
    
    subgraph Layer3["3. Model & Generation Layer"]
        POLICY["Policy<br/>lm_policy.Policy"]
        DTENSOR["DTensorPolicyWorker"]
        MEGATRON["MegatronPolicyWorker"]
        VLLM["VllmGeneration"]
        SGLANG["SGLangBackend"]
    end
    
    subgraph Layer4["4. Distributed Infrastructure"]
        CLUSTER["RayVirtualCluster"]
        WGROUP["RayWorkerGroup"]
        BUILDER["RayWorkerBuilder"]
    end
    
    subgraph Layer5["5. Data & Environment Layer"]
        LOADER["StatefulDataLoader"]
        DATUM["DatumSpec"]
        ENV["Environment Actors<br/>Math/VLM/Gym"]
    end
    
    CLI --> YAML
    YAML --> GRPO
    YAML --> SFT
    YAML --> DPO
    
    GRPO --> POLICY
    SFT --> POLICY
    DPO --> POLICY
    
    POLICY --> DTENSOR
    POLICY --> MEGATRON
    POLICY --> VLLM
    
    DTENSOR --> WGROUP
    MEGATRON --> WGROUP
    VLLM --> WGROUP
    
    WGROUP --> CLUSTER
    WGROUP --> BUILDER
    
    GRPO --> LOADER
    GRPO --> ENV
```

**Layer 1: User Interface** - Entry points parse command-line arguments and load YAML configurations. CLI scripts (e.g., `run_grpo.py`) use `uv` to manage environments [docs/local-workstation.md:8-9]().

**Layer 2: Training Algorithms** - Algorithm implementations orchestrate training loops. Algorithms like GRPO, SFT, and DPO consume data, invoke policy methods, and manage checkpointing [docs/design-docs/design-and-philosophy.md:96-113]().

**Layer 3: Model & Generation** - The `Policy` class provides a unified interface, delegating to backends like `DTensor` (for models < 70B) or `Megatron` (for 6D parallelism) [docs/design-docs/training-backends.md:7-9]().

**Layer 4: Distributed Infrastructure** - Ray-based abstractions manage resource allocation and isolation. `RayVirtualCluster` sections off compute resources via Placement Groups [docs/design-docs/design-and-philosophy.md:36-38]().

**Layer 5: Data & Environment** - Data is encapsulated in `DatumSpec` [docs/design-docs/design-and-philosophy.md:100-100](). Environments (e.g., `MathEnvironment`) run as Ray Remote Actors to compute rewards [docs/design-docs/design-and-philosophy.md:106-106]().

**Sources**: [README.md:68-75](), [docs/design-docs/design-and-philosophy.md:1-32](), [docs/design-docs/training-backends.md:7-9](), [docs/local-workstation.md:8-9](), [docs/design-docs/design-and-philosophy.md:96-113]()

---

## Core Components and Code Mapping

This diagram maps high-level concepts to specific classes and files in the codebase:

```mermaid
graph TB
    subgraph UserConfig["User Configuration"]
        YAML["YAML Files<br/>examples/configs/*.yaml"]
        V2CONFIG["BaseModel Configs<br/>docs/design-docs/design-and-philosophy.md:123"]
    end
    
    subgraph PolicyAbstraction["Policy Abstraction"]
        POLICYINTF["PolicyInterface<br/>nemo_rl/models/policy/interfaces.py"]
        LMPOLICY["Policy<br/>nemo_rl/models/policy/lm_policy.py"]
    end
    
    subgraph TrainingBackends["Training Backends"]
        DTWORKER["DTensorPolicyWorker<br/>nemo_rl/models/policy/workers/dtensor_policy_worker.py"]
        MWORKER["MegatronPolicyWorker<br/>nemo_rl/models/policy/workers/megatron_policy_worker.py"]
    end
    
    subgraph GenerationBackends["Generation Backends"]
        GENINTF["GenerationInterface<br/>nemo_rl/models/generation/interfaces.py"]
        VLLMGEN["VllmGeneration<br/>nemo_rl/models/generation/vllm/vllm_generation.py"]
        MCOREGEN["MegatronGeneration<br/>nemo_rl/models/policy/megatron_policy_worker.py"]
    end
    
    subgraph RayInfra["Ray Infrastructure"]
        VCLUSTER["RayVirtualCluster<br/>nemo_rl/distributed/virtual_cluster.py"]
        WGROUP["RayWorkerGroup<br/>nemo_rl/distributed/worker_groups.py"]
        WBUILDER["RayWorkerBuilder<br/>nemo_rl/distributed/worker_groups.py"]
        REGISTRY["ACTOR_ENVIRONMENT_REGISTRY<br/>nemo_rl/distributed/ray_actor_environment_registry.py"]
    end
    
    YAML --> V2CONFIG
    V2CONFIG --> LMPOLICY
    
    LMPOLICY -.implements.-> POLICYINTF
    LMPOLICY -.implements.-> GENINTF
    
    LMPOLICY --> DTWORKER
    LMPOLICY --> MWORKER
    LMPOLICY --> VLLMGEN
    LMPOLICY --> MCOREGEN
    
    DTWORKER --> WGROUP
    MWORKER --> WGROUP
    VLLMGEN --> WGROUP
    
    WGROUP --> VCLUSTER
    WGROUP --> WBUILDER
    WBUILDER --> REGISTRY
```

### Key Class Responsibilities

| Class | File | Primary Responsibility |
|-------|------|------------------------|
| `Policy` | `nemo_rl/models/policy/lm_policy.py` | Unified interface for training and generation; manages backend workers. |
| `RayVirtualCluster` | `nemo_rl/distributed/virtual_cluster.py` | Manages Ray Placement Groups and resource bundles (GPU/CPU) [docs/design-docs/design-and-philosophy.md:36-69](). |
| `RayWorkerGroup` | `nemo_rl/distributed/worker_groups.py` | SPMD worker orchestration, data sharding, and parallel task execution [docs/design-docs/design-and-philosophy.md:71-86](). |
| `DTensorPolicyWorker` | `nemo_rl/models/policy/workers/dtensor_policy_worker.py` | Implements FSDP2-based training backend [docs/design-docs/training-backends.md:7](). |
| `MegatronPolicyWorker` | `nemo_rl/models/policy/workers/megatron_policy_worker.py` | Integrated training and inference using Megatron Core [docs/design-docs/training-backends.md:8]().

**Sources**: [docs/design-docs/design-and-philosophy.md:36-86](), [docs/design-docs/training-backends.md:1-40]()

---

## Backend Selection and Infrastructure

NeMo RL supports multiple training and generation backends to accommodate different model sizes and hardware configurations [docs/design-docs/training-backends.md:1-5]().

### Training Backend Selection
- **DTensor (FSDP2)**: PyTorch's next-generation distributed path. Best for memory efficiency on smaller to medium models. Supports TP and HSDP via `dp_replicate_size` [docs/design-docs/training-backends.md:7](), [docs/design-docs/training-backends.md:36-41]().
- **Megatron**: NVIDIA's high-performance framework for scaling to large models (>100B parameters) using 6D parallelism [docs/design-docs/training-backends.md:8-9]().

### Generation Backend Selection
- **vLLM**: High-throughput inference engine. Integrated with NeMo RL for fast rollout generation [docs/design-docs/generation.md:68-70](). `VllmGeneration` manages `VllmGenerationWorker` Ray actors, which in turn use `UpdatableVllmInternalWorker` for dynamic weight updates [docs/design-docs/generation.md:73-96]().
- **SGLang**: Supported as an alternative fast inference backend [docs/design-docs/generation.md:63-63]().
- **Megatron**: Native inference within the training backend, useful for avoiding weight transfers [docs/design-docs/generation.md:97-106](). The `MegatronPolicyWorker` implements generation using `DynamicInferenceEngine` and CUDA graphs [docs/design-docs/generation.md:108-116]().

### Configuration Schema Migration
NeMo RL is incrementally migrating its configuration system:
- **v1 (Legacy)**: Uses `typing.TypedDict` for configuration schemas [docs/design-docs/design-and-philosophy.md:118-121]().
- **v2 (Modern)**: Uses `pydantic.BaseModel` for user-facing configs like `MasterConfig` to allow validation and default management [docs/design-docs/design-and-philosophy.md:123-125]().

**Sources**: [docs/design-docs/training-backends.md:1-41](), [docs/design-docs/design-and-philosophy.md:118-125](), [docs/design-docs/generation.md:63-116]()

---

## Communication and Data Flow

NeMo RL coordinates data flow between the single-process controller and distributed workers [docs/design-docs/design-and-philosophy.md:90-94]().

### Training-Generation Synchronization (Refit)
When training and generation backends are separate, weights must be synchronized ("refit").
- **IPC Protocol**: Uses ZMQ and CUDA IPC for zero-copy weight streaming between colocated processes [docs/design-docs/design-and-philosophy.md:29-31]().
- **Packed Broadcast**: Tensors are linearized and packed into buffers (default 2 buffers) to optimize throughput during synchronization [nemo_rl/distributed/batched_data_dict.py:37-38]().
- **Multimodal Data Handling**: `BatchedDataDict` supports multimodal data, including `PackedTensor` for efficient sharing of pixel values and other media [nemo_rl/distributed/batched_data_dict.py:34-38](). The `_prepare_multimodal_sharing` function enables `PackedTensor` provenance and deepcopy memo entries for multimodal data [nemo_rl/distributed/batched_data_dict.py:55-59]().

### GRPO Execution Flow
The `grpo_train` loop exemplifies the system coordination [docs/design-docs/design-and-philosophy.md:96-113]():

```mermaid
sequenceDiagram
    participant Controller as Single Controller
    participant Gen as Generation WorkerGroup
    participant Env as Environment Actors
    participant Policy as Policy WorkerGroup
    
    Controller->>Gen: generate(batch)
    Gen-->>Controller: generations (rollouts)
    Controller->>Env: step(generations)
    Env-->>Controller: rewards
    Controller->>Policy: get_logprobs(generations)
    Policy-->>Controller: logprobs
    Controller->>Policy: train(generations, logprobs, rewards, loss_fn)
    Note over Policy: Update Weights
    Controller->>Gen: refit_weights() (via ZMQ/IPC)
```

**Sources**: [docs/design-docs/design-and-philosophy.md:26-32](), [docs/design-docs/design-and-philosophy.md:96-114](), [nemo_rl/distributed/batched_data_dict.py:34-38](), [nemo_rl/distributed/batched_data_dict.py:55-59]()

---

## Design Philosophy: Composable Abstractions

NeMo RL follows a philosophy of modularity and "hackability" [docs/design-docs/design-and-philosophy.md:22-32]():

1.  **Isolation**: RL Actors run in isolated process environments to avoid global variable or dependency conflicts [docs/design-docs/design-and-philosophy.md:16-17](). This is managed by `RayWorkerGroup` and `RayWorkerBuilder` which use `uv` to create isolated virtual environments for different worker types (e.g., `BASE` for core dependencies, `VLLM` for vLLM-specific dependencies) [docs/design-docs/uv.md:38-58]().
2.  **Resource Abstraction**: Algorithms scale from 1 to 1000 GPUs by interacting with `RayVirtualCluster` and `RayWorkerGroup` instead of raw device IDs [docs/design-docs/design-and-philosophy.md:32-34]().
3.  **Unified Checkpointing**: Supports Hugging Face checkpoints as a common input format for both DTensor and Megatron backends, ensuring cross-compatibility [docs/design-docs/training-backends.md:12-16]().
4.  **Backend Agnosticism**: The `Policy` interface hides whether the model is running on PyTorch FSDP2 or Megatron Core [docs/design-docs/design-and-philosophy.md:96-113]().
5.  **Log Probability Consistency**: A critical aspect of on-policy RL is ensuring that log probabilities from the inference framework closely match those from the training framework. Discrepancies can arise from numerical precision, implementation variations, KV/Prefill cache handling, parallelism effects, or imperfect weight refit [docs/adding-new-models.md:5-57](). NeMo RL uses an error threshold of `1.05` for multiplicative probability error to validate consistency between training and inference backends [docs/adding-new-models.md:107-109]().

**Sources**: [docs/design-docs/design-and-philosophy.md:16-34](), [docs/design-docs/training-backends.md:12-16](), [docs/design-docs/uv.md:38-58](), [docs/design-docs/design-and-philosophy.md:96-113](), [docs/adding-new-models.md:5-57](), [docs/adding-new-models.md:107-109]()

---

# Page: Distributed Computing with Ray

# Distributed Computing with Ray

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/nsys-multi-report-view.png](docs/assets/nsys-multi-report-view.png)
- [docs/cluster.md](docs/cluster.md)
- [docs/design-docs/logger.md](docs/design-docs/logger.md)
- [docs/nsys-profiling.md](docs/nsys-profiling.md)
- [docs/testing.md](docs/testing.md)
- [nemo_rl/algorithms/loss/utils.py](nemo_rl/algorithms/loss/utils.py)
- [nemo_rl/algorithms/loss/wrapper.py](nemo_rl/algorithms/loss/wrapper.py)
- [nemo_rl/distributed/model_utils.py](nemo_rl/distributed/model_utils.py)
- [nemo_rl/distributed/ray_actor_environment_registry.py](nemo_rl/distributed/ray_actor_environment_registry.py)
- [nemo_rl/distributed/virtual_cluster.py](nemo_rl/distributed/virtual_cluster.py)
- [nemo_rl/distributed/worker_group_utils.py](nemo_rl/distributed/worker_group_utils.py)
- [nemo_rl/distributed/worker_groups.py](nemo_rl/distributed/worker_groups.py)
- [nemo_rl/models/megatron/common.py](nemo_rl/models/megatron/common.py)
- [nemo_rl/models/megatron/data.py](nemo_rl/models/megatron/data.py)
- [nemo_rl/models/megatron/train.py](nemo_rl/models/megatron/train.py)
- [nemo_rl/utils/nsys.py](nemo_rl/utils/nsys.py)
- [nemo_rl/utils/venvs.py](nemo_rl/utils/venvs.py)
- [ray.sub](ray.sub)
- [tests/unit/algorithms/test_sequence_packing_fusion.py](tests/unit/algorithms/test_sequence_packing_fusion.py)
- [tests/unit/algorithms/test_sequence_packing_gradients.py](tests/unit/algorithms/test_sequence_packing_gradients.py)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [tests/unit/distributed/test_distributed_logprob.py](tests/unit/distributed/test_distributed_logprob.py)
- [tests/unit/distributed/test_model_utils.py](tests/unit/distributed/test_model_utils.py)
- [tests/unit/distributed/test_topology_placement.py](tests/unit/distributed/test_topology_placement.py)
- [tests/unit/distributed/test_virtual_cluster.py](tests/unit/distributed/test_virtual_cluster.py)
- [tests/unit/distributed/test_worker_groups.py](tests/unit/distributed/test_worker_groups.py)
- [tests/unit/models/megatron/test_megatron_data.py](tests/unit/models/megatron/test_megatron_data.py)
- [tests/unit/models/megatron/test_mtp_metrics.py](tests/unit/models/megatron/test_mtp_metrics.py)

</details>



**Purpose and Scope:**
This document explains how NeMo RL uses Ray for distributed computing across multiple nodes and GPUs. It covers Ray cluster initialization, placement group management, worker orchestration, SLURM-based deployment, and virtual environment management for isolated dependencies.

## Ray Cluster Initialization

NeMo RL uses Ray to orchestrate distributed training across nodes. The `init_ray()` function in [nemo_rl/distributed/virtual_cluster.py:101-205]() handles cluster initialization with smart reusability logic.

**Initialization Flow:**

```mermaid
flowchart TD
    START["init_ray()"]
    CONNECT["Try ray.init(address='auto')"]
    
    CONNECTED{"Connected?"}
    CHECK_TYPE{"Cluster type?"}
    
    LOCAL_MATCH["Local cluster<br/>(CVD tag matches)"]
    LOCAL_MISMATCH["Local cluster<br/>(CVD tag mismatch)"]
    OTHER["External cluster"]
    
    REUSE["Reuse cluster"]
    SHUTDOWN["ray.shutdown()"]
    START_NEW["Start new local cluster<br/>ray.init(resources={cvd_tag: 1})"]
    
    START --> CONNECT
    CONNECT --> CONNECTED
    
    CONNECTED -->|Yes| CHECK_TYPE
    CONNECTED -->|No| START_NEW
    
    CHECK_TYPE --> LOCAL_MATCH
    CHECK_TYPE --> LOCAL_MISMATCH
    CHECK_TYPE --> OTHER
    
    LOCAL_MATCH --> REUSE
    LOCAL_MISMATCH --> SHUTDOWN
    OTHER --> REUSE
    
    SHUTDOWN --> START_NEW
```

**Cluster Reusability:**
- **Local clusters**: Reused only if `CUDA_VISIBLE_DEVICES` tags match (e.g., `nrl_tag_0_1_2_3`). This is verified by checking `ray.cluster_resources()` for the specific tag [nemo_rl/distributed/virtual_cluster.py:145-164]().
- **External clusters**: Always reused if no `nrl_tag_` prefix is found in cluster resources [nemo_rl/distributed/virtual_cluster.py:175-181]().

Sources: [nemo_rl/distributed/virtual_cluster.py:101-205](), [tests/unit/distributed/test_virtual_cluster.py:130-191]()

## SLURM-Based Cluster Orchestration

The `ray.sub` script provides automated Ray cluster setup on SLURM clusters. It orchestrates container-based Ray head and worker processes across allocated nodes.

**Cluster Architecture:**

```mermaid
graph TB
    subgraph "SLURM Job Allocation"
        SBATCH["sbatch ray.sub<br/>--nodes=N"]
        NODELIST["SLURM_JOB_NODELIST"]
    end
    
    subgraph "Ray Cluster Topology"
        HEAD["Ray Head Node<br/>node-0 (colocated)<br/>PORT: 1200"]
        W1["Ray Worker Node<br/>node-1<br/>Ports: 1301-1311"]
        WN["Ray Worker Node<br/>node-N"]
    end
    
    subgraph "Container Environment"
        PYXIS["Pyxis/Enroot Runtime"]
        CONTAINER["NVIDIA PyTorch Container"]
        MOUNTS["Volume Mounts<br/>Code, Data, Logs"]
    end
    
    subgraph "Resource Allocation"
        GPU["GPUS_PER_NODE=8<br/>--gres=gpu:8"]
        CPU["CPUS_PER_WORKER<br/>(auto-detected)"]
        PORTS["Port Configuration<br/>See table below"]
    end
    
    SBATCH --> NODELIST
    NODELIST --> HEAD
    NODELIST --> W1
    NODELIST --> WN
    
    HEAD --> PYXIS
    W1 --> PYXIS
    WN --> PYXIS
    
    PYXIS --> CONTAINER
    CONTAINER --> MOUNTS
    
    HEAD --> GPU
    HEAD --> CPU
    HEAD --> PORTS
```

Sources: [ray.sub:1-135](), [docs/cluster.md:5-26]()

**Key Configuration Variables:**

| Variable | Default | Description |
|----------|---------|-------------|
| `CONTAINER` | Required | Container image path (Docker registry or squashfs) [ray.sub:99]() |
| `MOUNTS` | Required | Volume mounts (e.g., `$PWD:$PWD`) [ray.sub:100]() |
| `COMMAND` | Empty | Script to run after cluster starts (empty = interactive mode) [ray.sub:101]() |
| `GPUS_PER_NODE` | 8 | GPUs per node (auto-detected via `maybe_gres_arg`) [ray.sub:139, 30-46]() |
| `CPUS_PER_WORKER` | Auto-detected | CPUs allocated per Ray worker [docs/cluster.md:144-145]() |
| `PORT` | 1200 | Ray head node main port [ray.sub:113]() |
| `NODE_MANAGER_PORT` | 1301 | Ray node manager port [ray.sub:106]() |
| `OBJECT_MANAGER_PORT` | 1303 | Ray object manager port [ray.sub:107]() |
| `RUNTIME_ENV_AGENT_PORT` | 1305 | Ray runtime environment agent port [ray.sub:108]() |
| `DASHBOARD_AGENT_GRPC_PORT` | 1307 | Ray dashboard agent gRPC port [ray.sub:109]() |
| `METRICS_EXPORT_PORT` | 1309 | Ray metrics export port [ray.sub:110]() |
| `RAY_CLIENT_SERVER_PORT` | 1201 | Ray client server port [ray.sub:114]() |
| `DASHBOARD_PORT` | 8265 | Ray dashboard port [ray.sub:116]() |
| `DASHBOARD_AGENT_LISTEN_PORT` | 1311 | Ray dashboard agent listen port [ray.sub:117]() |

Sources: [ray.sub:48-117](), [docs/cluster.md:92-175]()

## Virtual Cluster Abstraction

`RayVirtualCluster` provides a logical abstraction over Ray placement groups, managing resource allocation and worker placement across physical nodes.

**Key Concepts:**
- **Bundle**: A resource allocation unit (typically 1 GPU + N CPUs) [nemo_rl/distributed/virtual_cluster.py:255]().
- **Placement Group**: Ray's primitive for co-locating or spreading bundles [nemo_rl/distributed/virtual_cluster.py:246]().
- **Virtual Cluster**: Manages placement groups with unified resource semantics [nemo_rl/distributed/virtual_cluster.py:245]().

### Placement Group Creation Flow

```mermaid
flowchart TD
    START["_init_placement_groups()"]
    
    CHECK_CACHED{"Placement groups<br/>already created?"}
    RETURN_CACHED["Return cached PGs"]
    
    STRATEGY_CHECK{"use_unified_pg?"}
    UNIFIED["Create unified PG<br/>all_bundles = flatten(bundles)"]
    PER_NODE["Create per-node PGs<br/>one PG per node"]
    
    VALIDATE["Validate cluster resources"]
    
    CREATE_PG["ray.placement_group(bundles, strategy)"]
    WAIT["ray.get([pg.ready()], timeout=180)"]
    
    TIMEOUT{"Timeout?"}
    CLEANUP["remove_placement_group(pg)"]
    RETRY_CHECK{"Retry < max_retries?"}
    SLEEP["time.sleep(2^i)"]
    
    SUCCESS{"use_unified_pg<br/>&& use_gpus?"}
    SORT_BUNDLES["_get_sorted_bundle_indices()"]
    CACHE["Cache placement groups"]
    
    START --> CHECK_CACHED
    CHECK_CACHED -->|Yes| RETURN_CACHED
    CHECK_CACHED -->|No| STRATEGY_CHECK
    
    STRATEGY_CHECK -->|True| UNIFIED
    STRATEGY_CHECK -->|False| PER_NODE
    
    UNIFIED --> VALIDATE
    PER_NODE --> VALIDATE
    
    VALIDATE --> CREATE_PG
    CREATE_PG --> WAIT
    
    WAIT --> TIMEOUT
    TIMEOUT -->|Yes| CLEANUP
    TIMEOUT -->|No| SUCCESS
    
    CLEANUP --> RETRY_CHECK
    RETRY_CHECK -->|Yes| SLEEP
    RETRY_CHECK -->|No| FAIL["Raise ResourceInsufficientError"]
    SLEEP --> VALIDATE
    
    SUCCESS -->|Yes| SORT_BUNDLES
    SUCCESS -->|No| CACHE
    SORT_BUNDLES --> CACHE
    CACHE --> DONE["Return placement groups"]
```

Sources: [nemo_rl/distributed/virtual_cluster.py:318-472](), [tests/unit/distributed/test_virtual_cluster.py:51-128]()

**Resource Validation:**
Before creating placement groups, the cluster validates that the requested GPUs and CPUs do not exceed `ray.cluster_resources()` [nemo_rl/distributed/virtual_cluster.py:377-404]().

## Worker Group Management

`RayWorkerGroup` orchestrates groups of Ray actors, handling initialization, distributed environment setup, and execution patterns.

### Worker Creation Architecture

```mermaid
flowchart TD
    subgraph "RayWorkerBuilder"
        BUILDER["RayWorkerBuilder(actor_fqn)"]
        INIT_ARGS["Store init args/kwargs"]
    end
    
    subgraph "IsolatedWorkerInitializer"
        ISO_ACTOR["IsolatedWorkerInitializer"]
        IMPORT["Import worker class via FQN"]
        CONFIGURE["Call worker.configure_worker()"]
        MERGE_OPTIONS["Merge runtime_env options"]
        SET_STRATEGY["Set PlacementGroupSchedulingStrategy"]
    end
    
    subgraph "Worker Actor"
        WORKER_ACTOR["Worker Class Instance"]
        INIT["__init__(*args, **kwargs)"]
    end
    
    BUILDER --> INIT_ARGS
    INIT_ARGS --> ISO_ACTOR
    ISO_ACTOR --> IMPORT
    IMPORT --> CONFIGURE
    CONFIGURE --> MERGE_OPTIONS
    MERGE_OPTIONS --> SET_STRATEGY
    SET_STRATEGY --> WORKER_ACTOR
    WORKER_ACTOR --> INIT
```

Sources: [nemo_rl/distributed/worker_groups.py:132-214]()

**Worker Configuration Interface:**
Workers can implement a static `configure_worker()` method to customize their initialization resources, environment variables, and runtime environment overrides [nemo_rl/distributed/worker_groups.py:175-199]().

### Distributed Environment Variables
Each worker receives distributed training environment variables:

| Variable | Description |
|----------|-------------|
| `RANK` | Global rank (0 to world_size-1) [nemo_rl/distributed/worker_groups.py:550]() |
| `LOCAL_RANK` | Local rank on node [nemo_rl/distributed/worker_groups.py:551]() |
| `WORLD_SIZE` | Total number of workers [nemo_rl/distributed/worker_groups.py:552]() |
| `NODE_RANK` | Node index in cluster [nemo_rl/distributed/worker_groups.py:553]() |
| `MASTER_ADDR` | Master node IP address [nemo_rl/distributed/worker_groups.py:578]() |
| `MASTER_PORT` | Master node port [nemo_rl/distributed/worker_groups.py:579]() |

Sources: [nemo_rl/distributed/worker_groups.py:548-600]()

## Virtual Environment Management

NeMo RL uses UV-based virtual environments to isolate dependencies for different worker types. This avoids contention and performance issues seen with Ray's default `uv run` runtime environment [ray.sub:76-79]().

### PY_EXECUTABLES Abstraction
The `PY_EXECUTABLES` class defines commands to launch workers with specific dependency sets [nemo_rl/distributed/virtual_cluster.py:55-78]():

- `BASE`: Standard NeMo RL dependencies.
- `VLLM`: Includes vLLM for generation.
- `FSDP`: Optimized for PyTorch FSDP2.
- `AUTOMODEL`: For nemo-automodel backend.
- `MCORE`: For Megatron-LM core.
- `NEMO_GYM`: For NeMo Gym environments.
- `SGLANG`: For SGLang generation backend.
- `TRTLLM`: For TensorRT-LLM generation backend.

Sources: [nemo_rl/distributed/virtual_cluster.py:55-81]()

### Virtual Environment Creation
The `create_local_venv_on_each_node` function ensures that the required environment is built on every node in the Ray cluster [nemo_rl/utils/venvs.py:151-189](). It uses a `STRICT_SPREAD` placement group to launch one builder per node [nemo_rl/utils/venvs.py:169-172]().

```mermaid
sequenceDiagram
    participant WG as RayWorkerGroup
    participant CLVN as create_local_venv_on_each_node
    participant EB as _env_builder actors
    participant CLV as create_local_venv
    
    WG->>CLVN: Request venv creation
    CLVN->>EB: Launch builder on each node
    EB->>EB: Check for STARTED_ENV_BUILDER file
    alt Is First Builder
        EB->>CLV: Create venv using uv
        CLV->>CLV: uv sync --directory {git_root}
    else Is Secondary Builder
        EB->>EB: Wait for python binary to appear
    end
    EB-->>CLVN: Return python path
    CLVN-->>WG: Final python executable
```

Sources: [nemo_rl/utils/venvs.py:34-189]()

## Summary of Key Entities

| Code Entity | Role |
|-------------|------|
| `RayVirtualCluster` | Logical resource manager for Ray placement groups and port allocation [nemo_rl/distributed/virtual_cluster.py:245](). |
| `RayWorkerGroup` | Orchestrator for groups of distributed actors, managing lifecycle and data distribution [nemo_rl/distributed/worker_groups.py:280](). |
| `IsolatedWorkerInitializer` | Ray actor that imports and configures worker classes in isolation to avoid serialization issues [nemo_rl/distributed/worker_groups.py:134](). |
| `PY_EXECUTABLES` | Enum-like class for UV-based runtime environment commands [nemo_rl/distributed/virtual_cluster.py:55](). |
| `MultiWorkerFuture` | Container for managing multiple Ray ObjectRefs from a group with tied worker logic [nemo_rl/distributed/worker_groups.py:39](). |

Sources: [nemo_rl/distributed/virtual_cluster.py](), [nemo_rl/distributed/worker_groups.py]()

---

# Page: Policy Abstraction and Lifecycle

# Policy Abstraction and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo_rl/modelopt/models/generation/vllm_quant_worker.py](nemo_rl/modelopt/models/generation/vllm_quant_worker.py)
- [nemo_rl/modelopt/utils.py](nemo_rl/modelopt/utils.py)
- [nemo_rl/models/generation/__init__.py](nemo_rl/models/generation/__init__.py)
- [nemo_rl/models/generation/vllm/config.py](nemo_rl/models/generation/vllm/config.py)
- [nemo_rl/models/megatron/setup.py](nemo_rl/models/megatron/setup.py)
- [nemo_rl/models/policy/__init__.py](nemo_rl/models/policy/__init__.py)
- [nemo_rl/models/policy/interfaces.py](nemo_rl/models/policy/interfaces.py)
- [nemo_rl/models/policy/lm_policy.py](nemo_rl/models/policy/lm_policy.py)
- [nemo_rl/models/policy/utils.py](nemo_rl/models/policy/utils.py)
- [nemo_rl/models/policy/workers/megatron_policy_worker.py](nemo_rl/models/policy/workers/megatron_policy_worker.py)
- [tests/test_suites/nightly.txt](tests/test_suites/nightly.txt)
- [tests/unit/models/megatron/test_megatron_setup.py](tests/unit/models/megatron/test_megatron_setup.py)
- [tests/unit/models/policy/test_megatron_quant_worker.py](tests/unit/models/policy/test_megatron_quant_worker.py)
- [tests/unit/models/policy/test_megatron_worker.py](tests/unit/models/policy/test_megatron_worker.py)
- [tests/unit/models/policy/test_utils.py](tests/unit/models/policy/test_utils.py)
- [tests/unit/test_recipes_and_test_suites.py](tests/unit/test_recipes_and_test_suites.py)

</details>



## Purpose and Scope

This document describes the `Policy` abstraction layer in NeMo RL, which provides a unified interface for training and inference across different backend implementations (DTensor, Megatron). The `Policy` class manages the complete lifecycle of model operations including training, logprob computation, generation, and weight synchronization.

For details on the underlying worker implementations, see [Training Backends](). For generation-specific interfaces, see [Generation Backends](). For Ray-based distributed execution mechanics, see [Distributed Computing with Ray]() and [Worker Group Management]().

## Policy Interface Hierarchy

NeMo RL defines a layered abstraction for policy operations through three key interfaces. The primary implementation, `Policy`, inherits from both `ColocatablePolicyInterface` and `GenerationInterface`.

### Interface Definitions

The following diagram bridges the abstract interface requirements with the concrete `Policy` implementation.

**Policy Class Hierarchy**
```mermaid
classDiagram
    class PolicyInterface {
        <<abstract>>
        +get_logprobs(data) BatchedDataDict
        +get_reference_policy_logprobs(data) BatchedDataDict
        +get_topk_logits(data, k) BatchedDataDict
        +train(data, loss_fn) dict
        +calibrate_qkv_fp8_scales(data) dict
        +prepare_for_training()
        +finish_training()
        +save_checkpoint()
        +shutdown() bool
    }

    class ColocatablePolicyInterface {
        <<abstract>>
        +init_collective(ip, port, world_size)
        +offload_before_refit()
        +offload_after_refit()
        +prepare_refit_info() dict
        +stream_weights_via_ipc_zmq()
        +stream_weights_via_http(urls)
        +broadcast_weights_for_collective(kv_scales)
        +prepare_for_lp_inference()
    }

    class GenerationInterface {
        <<abstract>>
        +generate(data, greedy) BatchedDataDict
        +prepare_for_generation() bool
        +finish_generation() bool
        +prepare_refit_info(state_dict_info)
        +update_weights_via_ipc_zmq()
        +update_weights_from_collective()
    }

    class Policy {
        +worker_group: RayWorkerGroup
        +sharding_annotations: NamedSharding
        +cfg: PolicyConfig
        +flops_tracker: FLOPTracker
        +use_dynamic_batches: bool
        +use_sequence_packing: bool
        -All interface methods
    }

    PolicyInterface <|-- ColocatablePolicyInterface
    ColocatablePolicyInterface <|-- Policy
    GenerationInterface <|-- Policy
```

Sources: [nemo_rl/models/policy/lm_policy.py:90-90](), [nemo_rl/models/policy/interfaces.py:51-221](), [nemo_rl/models/generation/interfaces.py:222-262]()

### Interface Responsibilities

| Interface | Purpose |
|-----------|---------|
| `PolicyInterface` | Core training and inference operations that all policies must support. |
| `ColocatablePolicyInterface` | Weight synchronization and collective communication for colocated training/generation. |
| `GenerationInterface` | Text generation capabilities with backend-agnostic API. |
| `Policy` | Concrete implementation managing worker groups and backend selection. |

Sources: [nemo_rl/models/policy/interfaces.py:51-221](), [nemo_rl/models/policy/lm_policy.py:90-90]()

## Policy Creation and Backend Selection

### Initialization Flow

The `Policy` constructor handles the selection of the underlying worker class based on the provided `PolicyConfig`. It resolves the specific worker class (e.g., `MegatronPolicyWorker`, `DTensorPolicyWorkerV2`) and initializes the distributed parallel state.

**Policy Backend Selection Logic**
```mermaid
flowchart TD
    A["Policy.__init__()"] --> B{"megatron_cfg.enabled?"}
    B -->|Yes| C["resolve_policy_worker_cls('MegatronPolicyWorker')"]
    B -->|No| D{"dtensor_cfg.enabled?"}
    D -->|Yes| E{"dtensor_cfg._v2?"}
    E -->|Yes| F["resolve_policy_worker_cls('DTensorPolicyWorkerV2')"]
    E -->|No| G["resolve_policy_worker_cls('DTensorPolicyWorker')"]
    D -->|No| H["Raise ValueError"]

    C --> I["Calculate parallelism dimensions<br/>(TP, PP, CP)"]
    F --> I
    G --> I

    I --> J["Create NamedSharding<br/>layout=[PP, DP, CP, TP]"]
    J --> K["Build RayWorkerGroup<br/>with RayWorkerBuilder"]
    K --> L["Configure dynamic batching<br/>or sequence packing"]
    L --> M["Initialize FLOPTracker"]
    M --> N["Policy instance ready"]
```

Sources: [nemo_rl/models/policy/lm_policy.py:90-165](), [nemo_rl/models/policy/lm_policy.py:174-276](), [nemo_rl/models/policy/utils.py:119-121]()

### Backend Selection Logic

The backend is determined by configuration flags in the following priority:

1.  **Megatron Backend**: If `config.megatron_cfg.enabled=True` [nemo_rl/models/policy/lm_policy.py:118-118]().
    *   Worker class: `MegatronPolicyWorker` [nemo_rl/models/policy/lm_policy.py:120-122]().
    *   Parallelism: TP, PP, and CP are supported [nemo_rl/models/policy/lm_policy.py:123-125]().
2.  **DTensor Backend**: If `config.dtensor_cfg.enabled=True` [nemo_rl/models/policy/lm_policy.py:136-140]().
    *   Worker class: `DTensorPolicyWorkerV2` (if `_v2=True`) [nemo_rl/models/policy/lm_policy.py:145-148]() or `DTensorPolicyWorker` [nemo_rl/models/policy/lm_policy.py:165-168]().
    *   Parallelism: TP and CP are supported; PP is always 1 [nemo_rl/models/policy/lm_policy.py:170-171]().

Sources: [nemo_rl/models/policy/lm_policy.py:118-171]()

### Sharding Annotations

The `Policy` creates a `NamedSharding` layout representing the distributed parallelism grid. This layout is crucial for `RayWorkerGroup` to correctly distribute `BatchedDataDict` shards across the `data_parallel` axis.

```python
# Layout dimensions: [PP, DP, CP, TP]
layout = np.arange(world_size).reshape(
    pp_size,    # Pipeline Parallel
    -1,         # Data Parallel (inferred)
    cp_size,    # Context Parallel
    tp_size,    # Tensor Parallel
)
self.sharding_annotations = NamedSharding(
    layout=layout,
    axis_names=["pipeline_parallel", "data_parallel", "context_parallel", "tensor_parallel"],
)
```

Sources: [nemo_rl/models/policy/lm_policy.py:185-198]()

## Policy Lifecycle States

The `Policy` abstraction moves through several states during a training run. These states are managed via `prepare_*` and `finish_*` methods that coordinate the `RayWorkerGroup`.

**Policy Lifecycle State Machine**
```mermaid
stateDiagram-v2
    [*] --> Initialized: __init__()

    Initialized --> TrainingReady: prepare_for_training()
    TrainingReady --> Training: train()
    Training --> TrainingReady: [step complete]
    TrainingReady --> Initialized: finish_training()

    Initialized --> LogprobReady: prepare_for_lp_inference()
    LogprobReady --> ComputingLogprobs: get_logprobs()
    ComputingLogprobs --> LogprobReady: [batch complete]

    Initialized --> GenerationReady: prepare_for_generation()
    GenerationReady --> Generating: generate()
    Generating --> GenerationReady: [batch complete]
    GenerationReady --> Initialized: finish_generation()

    Initialized --> [*]: shutdown()
```

Sources: [nemo_rl/models/policy/lm_policy.py:582-788]()

### State Transition Rules

| From State | Method | To State | Notes |
|------------|--------|----------|-------|
| Initialized | `prepare_for_training()` | TrainingReady | Sets workers to training mode; initializes optimizer if needed. [nemo_rl/models/policy/lm_policy.py:582-596]() |
| TrainingReady | `train(data, loss_fn)` | Training | Executes forward/backward/optimize steps. [nemo_rl/models/policy/lm_policy.py:598-632]() |
| TrainingReady | `finish_training()` | Initialized | Cleans up training state; may offload optimizer to CPU. [nemo_rl/models/policy/lm_policy.py:634-648]() |
| Initialized | `prepare_for_lp_inference()` | LogprobReady | Sets workers to eval mode; may offload optimizer for memory. [nemo_rl/models/policy/lm_policy.py:303-317]() |
| LogprobReady | `get_logprobs(data)` | ComputingLogprobs | Computes log-probabilities without gradients. [nemo_rl/models/policy/lm_policy.py:319-374]() |
| Initialized | `prepare_for_generation()` | GenerationReady | Configures workers for autoregressive decoding. [nemo_rl/models/policy/lm_policy.py:650-672]() |

Sources: [nemo_rl/models/policy/lm_policy.py:303-374](), [nemo_rl/models/policy/lm_policy.py:582-648](), [nemo_rl/models/policy/lm_policy.py:650-672]()

## Core Training Operations

### Training Execution Flow

The `train` method is the primary entry point for model updates. It shards the input data and aggregates metrics from all workers. In the Megatron backend, this invokes `megatron_forward_backward` on the workers.

```mermaid
sequenceDiagram
    participant Algo as Algorithm
    participant Policy
    participant WG as RayWorkerGroup
    participant Workers as Policy Workers

    Algo->>Policy: train(data, loss_fn)
    Policy->>Policy: Apply Dynamic Batching/Packing
    Policy->>WG: run_all_workers_sharded_data("train", data)
    WG->>Workers: [parallel] train(shard, loss_fn)
    Workers->>Workers: Forward (model_forward) + Backward
    Workers->>Workers: Optimizer Step (setup_optimizer)
    Workers-->>WG: Metrics (loss, grad_norm, moe_metrics)
    WG-->>Policy: Gathered Metrics
    Policy-->>Algo: Aggregated Metrics Dict
```

Sources: [nemo_rl/models/policy/lm_policy.py:598-632](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:139-145](), [nemo_rl/models/megatron/train.py:73-134]()

### Training Method Signature

```python
def train(
    self,
    data: BatchedDataDict,
    loss_fn: LossFunction,
    eval_mode: bool = False,
    *,
    gbs: Optional[int] = None,
    mbs: Optional[int] = None,
    timer: Optional[Timer] = None,
) -> dict[str, Any]:
```

The method performs the following:
1.  Calculates theoretical TFLOPS for the batch using `FLOPTracker` [nemo_rl/models/policy/lm_policy.py:598-605]().
2.  Shards the `BatchedDataDict` across the `data_parallel` axis [nemo_rl/models/policy/lm_policy.py:617-622]().
3.  Invokes the `train` method on all workers in the `RayWorkerGroup` and aggregates results [nemo_rl/models/policy/lm_policy.py:624-631]().

Sources: [nemo_rl/models/policy/lm_policy.py:598-632]()

## Logprob Computation Operations

Log-probability computation is used for calculating policy gradients and KL penalties.

### Logprob Execution Flow

The `get_logprobs` method handles sharding and worker execution. For Megatron workers, this involves computing `vocab_parallel_logits` and converting them to log-probabilities using `from_parallel_logits_to_logprobs`.

```mermaid
sequenceDiagram
    participant Algo as Algorithm
    participant Policy
    participant WG as RayWorkerGroup
    participant Workers
    
    Algo->>Policy: get_logprobs(data)
    Policy->>Policy: Shard data by DP
    Policy->>WG: run_all_workers_sharded_data("get_logprobs", data)
    WG->>Workers: [parallel] get_logprobs(shard)
    Workers->>Workers: model_forward (eval mode)
    Workers->>Workers: from_parallel_logits_to_logprobs
    Workers-->>WG: logprobs tensor
    WG-->>Policy: Concatenated results
    Policy-->>Algo: BatchedDataDict["logprobs"]
```

Sources: [nemo_rl/models/policy/lm_policy.py:319-374](), [nemo_rl/models/megatron/train.py:73-134](), [nemo_rl/distributed/model_utils.py:108-147]()

### Specialized Inference Methods

*   **`get_reference_policy_logprobs`**: Used for DPO or KL penalties where a frozen reference model is required. This may trigger a state swap to the reference model [nemo_rl/models/policy/lm_policy.py:376-447]().
*   **`get_topk_logits`**: Used in Distillation to compute the teacher's top-K predictions [nemo_rl/models/policy/lm_policy.py:449-516]().

Sources: [nemo_rl/models/policy/lm_policy.py:376-516]()

## Generation Operations

The `Policy` class implements `GenerationInterface` to provide text generation capabilities. Depending on the configuration, it may use the training workers (colocated) or separate inference workers (e.g., vLLM).

### Generation Method Signature

```python
def generate(
    self,
    data: BatchedDataDict,
    greedy: bool = False,
    **kwargs,
) -> BatchedDataDict:
```

The `Policy` delegates the actual generation to the `worker_group`. If the generation backend is `megatron`, it uses `MegatronGenerationMixin` on the workers [nemo_rl/models/policy/lm_policy.py:674-688]().

Sources: [nemo_rl/models/policy/lm_policy.py:650-688](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:57-60]()

## Weight Synchronization and Refit

For non-colocated setups (where training and generation happen on different worker groups), the `Policy` facilitates weight updates from the training workers to the generation workers.

### Refit Mechanisms

| Method | Protocol | Use Case |
|--------|----------|----------|
| `stream_weights_via_ipc_zmq` | ZeroMQ over IPC | High-performance sync for workers on the same node using `IPCProtocol`. [nemo_rl/models/policy/lm_policy.py:725-738]() |
| `stream_weights_via_http` | HTTP POST | Weight updates for SGLang or remote generation backends. [nemo_rl/models/policy/lm_policy.py:740-751]() |
| `broadcast_weights_for_collective` | NCCL Collective | Synchronizing weights across nodes via `init_collective`. [nemo_rl/models/policy/lm_policy.py:754-766]() |

Sources: [nemo_rl/models/policy/lm_policy.py:725-766](), [nemo_rl/models/policy/utils.py:101-106]()

## Checkpoint Management

The `Policy` class provides a high-level API for saving and loading model states.

### Checkpoint Operations

*   **`save_checkpoint`**: Triggers a distributed save across all workers. It saves model weights and optionally optimizer/scheduler states [nemo_rl/models/policy/lm_policy.py:768-784]()
*   **`Megatron` Checkpointing**: Uses `save_checkpoint` from Megatron-Bridge [nemo_rl/models/policy/workers/megatron_policy_worker.py:29-32]()
*   **`DTensor` Checkpointing**: Uses PyTorch Distributed Checkpoint (DCP) format [nemo_rl/models/policy/lm_policy.py:53-53]()

Sources: [nemo_rl/models/policy/lm_policy.py:768-784](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:29-32]()

## Shutdown and Cleanup

To ensure clean resource release, the `shutdown` method terminates the underlying `RayWorkerGroup`.

```python
def shutdown(self) -> bool:
    """Shutdown the policy worker group."""
    return self.worker_group.shutdown()
```

Sources: [nemo_rl/models/policy/lm_policy.py:786-788]()

---

# Page: Worker Group Management

# Worker Group Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/nsys-multi-report-view.png](docs/assets/nsys-multi-report-view.png)
- [docs/nsys-profiling.md](docs/nsys-profiling.md)
- [nemo_rl/algorithms/loss/utils.py](nemo_rl/algorithms/loss/utils.py)
- [nemo_rl/algorithms/loss/wrapper.py](nemo_rl/algorithms/loss/wrapper.py)
- [nemo_rl/distributed/batched_data_dict.py](nemo_rl/distributed/batched_data_dict.py)
- [nemo_rl/distributed/model_utils.py](nemo_rl/distributed/model_utils.py)
- [nemo_rl/distributed/worker_group_utils.py](nemo_rl/distributed/worker_group_utils.py)
- [nemo_rl/distributed/worker_groups.py](nemo_rl/distributed/worker_groups.py)
- [nemo_rl/models/megatron/common.py](nemo_rl/models/megatron/common.py)
- [nemo_rl/models/megatron/data.py](nemo_rl/models/megatron/data.py)
- [nemo_rl/models/megatron/train.py](nemo_rl/models/megatron/train.py)
- [nemo_rl/utils/nsys.py](nemo_rl/utils/nsys.py)
- [nemo_rl/utils/venvs.py](nemo_rl/utils/venvs.py)
- [tests/unit/algorithms/test_sequence_packing_fusion.py](tests/unit/algorithms/test_sequence_packing_fusion.py)
- [tests/unit/algorithms/test_sequence_packing_gradients.py](tests/unit/algorithms/test_sequence_packing_gradients.py)
- [tests/unit/distributed/test_batched_data_dict.py](tests/unit/distributed/test_batched_data_dict.py)
- [tests/unit/distributed/test_distributed_logprob.py](tests/unit/distributed/test_distributed_logprob.py)
- [tests/unit/distributed/test_model_utils.py](tests/unit/distributed/test_model_utils.py)
- [tests/unit/distributed/test_worker_groups.py](tests/unit/distributed/test_worker_groups.py)
- [tests/unit/models/megatron/test_megatron_data.py](tests/unit/models/megatron/test_megatron_data.py)
- [tests/unit/models/megatron/test_mtp_metrics.py](tests/unit/models/megatron/test_mtp_metrics.py)

</details>



## Purpose and Scope

This document explains the `RayWorkerGroup` system, which manages distributed Ray worker/actor processes for parallel execution in NeMo RL. Worker groups handle the creation, placement, coordination, and lifecycle of Ray actors across a cluster, enabling distributed training and generation workloads.

For information about the underlying resource allocation layer, see [Distributed Computing with Ray](3.2). For details on specific worker implementations (policy workers, generation workers), see [Training Backends](3.5) and [Generation Backends](3.6).

---

## Core Architecture

### Key Classes

The worker group management system consists of three primary classes:

| Class | Purpose | Key Responsibilities |
|-------|---------|---------------------|
| `RayWorkerGroup` | Manages a group of distributed Ray actors | Worker creation, method execution, result collection, lifecycle management |
| `RayWorkerBuilder` | Factory for creating Ray workers with configuration | Actor instantiation, resource configuration, environment setup |
| `MultiWorkerFuture` | Container for Ray futures with worker metadata | Future management, result collection, tied worker deduplication |

### Class Relationship Diagram

```mermaid
graph TB
    subgraph "Core Components"
        RWG["RayWorkerGroup"]
        RWB["RayWorkerBuilder"]
        MWF["MultiWorkerFuture"]
        IWI["IsolatedWorkerInitializer"]
    end
    
    subgraph "Dependencies"
        RVC["RayVirtualCluster"]
        PG["PlacementGroup"]
        NS["NamedSharding"]
        AEER["ACTOR_ENVIRONMENT_REGISTRY"]
    end
    
    subgraph "Worker Actors"
        DPW["DTensorPolicyWorker"]
        MPW["MegatronPolicyWorker"]
        VGW["VllmGenerationWorker"]
        SGW["SGLangGenerationWorker"]
    end
    
    RWG -->|uses| RWB
    RWG -->|creates| MWF
    RWB -->|creates| IWI
    IWI -->|instantiates| DPW
    IWI -->|instantiates| MPW
    IWI -->|instantiates| VGW
    IWI -->|instantiates| SGW
    
    RWG -->|allocates from| RVC
    RVC -->|provides| PG
    RWG -->|uses| NS
    RWB -->|queries| AEER
    
    MWF -->|returns| Results["ray.ObjectRef[]"]
```

**Sources**: [nemo_rl/distributed/worker_groups.py:1-813]()

### RayWorkerGroup Initialization

The `RayWorkerGroup` constructor accepts parameters for defining the topology and environment of the workers:

```python
RayWorkerGroup(
    cluster: RayVirtualCluster,
    remote_worker_builder: RayWorkerBuilder,
    workers_per_node: Optional[Union[int, list[int]]] = None,
    name_prefix: str = "",
    bundle_indices_list: Optional[list[tuple[int, list[int]]]] = None,
    sharding_annotations: Optional[NamedSharding] = None,
    env_vars: dict[str, str] = {}
)
```

Key initialization behaviors:
- If `bundle_indices_list` is `None`, workers are created one per bundle (default distribution) [nemo_rl/distributed/worker_groups.py:382-385]().
- If provided, `bundle_indices_list` defines tied worker groups where multiple workers share the same node [nemo_rl/distributed/worker_groups.py:387-391]().
- Each worker receives environment variables for distributed coordination (`RANK`, `WORLD_SIZE`, `LOCAL_RANK`, `NODE_RANK`, `MASTER_ADDR`, `MASTER_PORT`) [nemo_rl/distributed/worker_groups.py:432-464]().

**Sources**: [nemo_rl/distributed/worker_groups.py:316-402]()

---

## Worker Creation Lifecycle

### Creation Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant RWG as "RayWorkerGroup"
    participant RWB as "RayWorkerBuilder"
    participant IWI as "IsolatedWorkerInitializer"
    participant RVC as "RayVirtualCluster"
    participant AEER as "ACTOR_ENVIRONMENT_REGISTRY"
    participant Worker as "Ray Actor"
    
    User->>RWG: __init__(cluster, builder, ...)
    RWG->>RVC: get_placement_groups()
    RVC-->>RWG: [PlacementGroup]
    
    RWG->>RVC: get_master_address_and_port()
    RVC-->>RWG: (addr, port)
    
    RWG->>RWB: get actor_fqn
    RWB->>AEER: get_actor_python_env(fqn)
    AEER-->>RWB: py_executable
    
    RWB->>RWB: create_local_venv_on_each_node()
    
    loop For each worker
        RWG->>RWB: create_worker_async()
        RWB->>IWI: remote(fqn, args, kwargs)
        
        IWI->>Worker: configure_worker(num_gpus, bundle_indices)
        Worker-->>IWI: (resources, env_vars, init_kwargs)
        
        IWI->>Worker: options(**opts).remote(*args, **kwargs)
        Worker-->>IWI: actor_handle
        
        IWI-->>RWB: ObjectRef[actor_handle]
        RWB-->>RWG: (future, initializer)
    end
    
    RWG->>RWG: ray.get(futures)
    RWG-->>User: RayWorkerGroup
```

**Sources**: [nemo_rl/distributed/worker_groups.py:413-530]()

### Worker Builder Details

The `RayWorkerBuilder` class provides two creation methods:

1. **Synchronous Creation** (`__call__`): Blocks until worker is created [nemo_rl/distributed/worker_groups.py:259-301]().
2. **Asynchronous Creation** (`create_worker_async`): Returns immediately with futures [nemo_rl/distributed/worker_groups.py:217-257]().

The builder uses an `IsolatedWorkerInitializer` actor to create workers in isolation [nemo_rl/distributed/worker_groups.py:133-146](), preventing parent process memory contamination. This pattern is critical for proper resource management in Ray.

**Sources**: [nemo_rl/distributed/worker_groups.py:131-211]()

### Environment Setup and Nsight Profiling

Workers receive environment variables from multiple sources. Precedence (lowest to highest) is generally: Ray Runtime Env -> System Env -> YAML Config -> Worker `configure_worker` method.

The `RayWorkerBuilder`'s `IsolatedWorkerInitializer.create_worker` method defines the order of precedence for worker options configuration [nemo_rl/distributed/worker_groups.py:151-156]():
1. Options passed by the user to `__call__` (`extra_options`).
2. Options required by the worker via `configure_worker` (may override user options with warning).
3. Options set by the `RayWorkerBuilder.__call__` (specifically scheduling strategy).

NeMo RL supports Nsight profiling for Ray workers through environment variable pattern matching. The `get_nsight_config_if_pattern_matches` function checks if a worker name matches patterns in `NRL_NSYS_WORKER_PATTERNS` [nemo_rl/utils/nsys.py:27-40]().

If a match is found, an `nsight` configuration dictionary is generated, which includes flags like `capture-range=cudaProfilerApi` to control the scope of the profile via `torch.cuda.profiler.start()` [nemo_rl/utils/nsys.py:57-67]().

**Sources**: [nemo_rl/distributed/worker_groups.py:151-156](), [nemo_rl/utils/nsys.py:27-81](), [docs/nsys-profiling.md:1-64]()

### Virtual Environment Management

Each actor class is mapped to a specific Python environment via the `ACTOR_ENVIRONMENT_REGISTRY` [nemo_rl/distributed/ray_actor_environment_registry.py:30-68]().

If the environment specification starts with `"uv"`, the system creates a local virtual environment on each node using `create_local_venv_on_each_node()` [nemo_rl/utils/venvs.py:151-189](). This uses a `STRICT_SPREAD` placement group to ensure one `_env_builder` actor runs on each node to perform the `uv sync` [nemo_rl/utils/venvs.py:169-183]().

**Sources**: [nemo_rl/distributed/ray_actor_environment_registry.py:30-68](), [nemo_rl/utils/venvs.py:151-189]()

---

## Method Execution Patterns

### Execution Methods Overview

The `RayWorkerGroup` provides multiple execution patterns for different parallelism scenarios:

| Method | Use Case | Data Distribution | Return Pattern |
|--------|----------|-------------------|----------------|
| `run_all_workers_single_data` | Broadcast same data to all workers | None | All worker results |
| `run_all_workers_sharded_data` | Distribute data across workers | Sharded by axis | All worker results |
| `run_single_worker_single_data` | Execute on specific worker | Single worker | Single result |
| `run_leader_only` | Execute on DP leader workers | DP leaders only | Leader results |

### Broadcast Execution

Executes a method on all workers with the same data:

```mermaid
graph LR
    Data["data: Any"] --> W0["Worker 0"]
    Data --> W1["Worker 1"]
    Data --> W2["Worker 2"]
    Data --> W3["Worker 3"]
    
    W0 --> R0["result_0"]
    W1 --> R1["result_1"]
    W2 --> R2["result_2"]
    W3 --> R3["result_3"]
    
    R0 --> Results["[result_0, result_1, result_2, result_3]"]
    R1 --> Results
    R2 --> Results
    R3 --> Results
```

**Implementation**:
```python
future = worker_group.run_all_workers_single_data(
    method_name="forward",
    data=input_batch,
    some_kwarg=value
)
results = future.get_results(worker_group)
```

**Sources**: [nemo_rl/distributed/worker_groups.py:558-586]()

### Sharded Data Execution

For data parallel workloads, data is sharded across workers according to sharding annotations:

```mermaid
graph TB
    subgraph "Input Data"
        Data["SlicedDataDict<br/>batch_size=32"]
    end
    
    subgraph "Sharding by 'data' axis"
        S0["Shard 0<br/>batch[0:8]"]
        S1["Shard 1<br/>batch[8:16]"]
        S2["Shard 2<br/>batch[16:24]"]
        S3["Shard 3<br/>batch[24:32]"]
    end
    
    subgraph "Workers"
        W0["Worker 0<br/>dp_rank=0"]
        W1["Worker 1<br/>dp_rank=1"]
        W2["Worker 2<br/>dp_rank=2"]
        W3["Worker 3<br/>dp_rank=3"]
    end
    
    subgraph "Results"
        R0["output[0:8]"]
        R1["output[8:16]"]
        R2["output[16:24]"]
        R3["output[24:32]"]
    end
    
    Data --> S0
    Data --> S1
    Data --> S2
    Data --> S3
    
    S0 --> W0
    S1 --> W1
    S2 --> W2
    S3 --> W3
    
    W0 --> R0
    W1 --> R1
    W2 --> R2
    W3 --> R3
```

**Implementation**:
```python
# Sharding with 4 data parallel replicas
sharding = NamedSharding(layout=[0, 1, 2, 3], names=["data"])
worker_group = RayWorkerGroup(
    cluster=cluster,
    remote_worker_builder=builder,
    sharding_annotations=sharding
)

# Data is automatically sharded
future = worker_group.run_all_workers_sharded_data(
    method_name="train_step",
    data=batch_data,
    sharding_axis="data"
)
results = future.get_results(worker_group)
```

**Sources**: [nemo_rl/distributed/worker_groups.py:588-666]()

---

## Data Sharding and Distribution

### NamedSharding

The `NamedSharding` class defines how data is distributed across workers. It supports multi-dimensional layouts to represent complex parallelism strategies (DP, TP, PP) [nemo_rl/distributed/named_sharding.py:1-201]().

### BatchedDataDict Sharding

The `BatchedDataDict` class provides utilities for sharding data by batch size. When `run_all_workers_sharded_data` is called, it identifies the axis to shard on. If the axis is `"data"`, it shards the input `BatchedDataDict` into `SlicedDataDict` objects for each worker [nemo_rl/distributed/worker_groups.py:623-644]().

The `BatchedDataDict.shard_by_batch_size` method performs the actual sharding. It takes `shards` (number of output shards) and `batch_size` (size of each chunk) as arguments. It iterates through the data, creating chunks of `batch_size` and then distributing elements from these chunks across the specified number of shards [nemo_rl/distributed/batched_data_dict.py:209-261](). This ensures that each worker receives a contiguous slice of the original batch, but distributed across the workers.

**Sources**: [nemo_rl/distributed/worker_groups.py:588-666](), [nemo_rl/distributed/batched_data_dict.py:186-261](), [tests/unit/distributed/test_batched_data_dict.py:26-184]()

---

## Result Collection

### MultiWorkerFuture

The `MultiWorkerFuture` class manages futures from multiple workers and handles result collection [nemo_rl/distributed/worker_groups.py:37-129]().

**Key Features**:
1. **Deduplication for Tied Workers**: When workers are tied (share same node/data), `get_results` uses `worker_group.worker_to_tied_group_index` to identify groups and selects only the first result from each group [nemo_rl/distributed/worker_groups.py:111-128]().
2. **Generator Support**: Can handle `ObjectRefGenerator` for streaming results by iterating them to obtain individual `ObjectRef` instances before calling `ray.get` [nemo_rl/distributed/worker_groups.py:91-109]().

**Sources**: [nemo_rl/distributed/worker_groups.py:37-129]()

---

## Tied Worker Groups

### Concept

Tied workers are multiple workers placed on the same node that process the same data. This is used for model parallelism (TP, PP) where workers need to collaborate on the same input [nemo_rl/distributed/worker_groups.py:668-708]().

**Tied Worker Diagram**:

```mermaid
graph TB
    subgraph "Node 0 - Tied Group 0"
        W0["Worker 0<br/>dp=0, tp=0"]
        W1["Worker 1<br/>dp=0, tp=1"]
        W0 -.same data.-> W1
    end
    
    subgraph "Node 1 - Tied Group 1"
        W2["Worker 2<br/>dp=1, tp=0"]
        W3["Worker 3<br/>dp=1, tp=1"]
        W2 -.same data.-> W3
    end
    
    Data0["Data Shard 0"] --> W0
    Data0 --> W1
    
    Data1["Data Shard 1"] --> W2
    Data1 --> W3
```

**Sources**: [nemo_rl/distributed/worker_groups.py:668-708](), [tests/unit/distributed/test_worker_groups.py:612-686]()

---

## Worker Lifecycle Management

### Shutdown

The `shutdown` method cleans up worker resources [nemo_rl/distributed/worker_groups.py:800-813](). It can perform a graceful shutdown (default) or an immediate termination if `force=True` is specified.

**Sources**: [nemo_rl/distributed/worker_groups.py:800-813]()

---

# Page: Training Backends

# Training Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design-docs/training-backends.md](docs/design-docs/training-backends.md)
- [nemo_rl/models/automodel/data.py](nemo_rl/models/automodel/data.py)
- [nemo_rl/models/automodel/train.py](nemo_rl/models/automodel/train.py)
- [nemo_rl/models/megatron/setup.py](nemo_rl/models/megatron/setup.py)
- [nemo_rl/models/policy/__init__.py](nemo_rl/models/policy/__init__.py)
- [nemo_rl/models/policy/interfaces.py](nemo_rl/models/policy/interfaces.py)
- [nemo_rl/models/policy/lm_policy.py](nemo_rl/models/policy/lm_policy.py)
- [nemo_rl/models/policy/workers/dtensor_policy_worker.py](nemo_rl/models/policy/workers/dtensor_policy_worker.py)
- [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py](nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py)
- [nemo_rl/models/policy/workers/megatron_policy_worker.py](nemo_rl/models/policy/workers/megatron_policy_worker.py)
- [tests/test_suites/nightly.txt](tests/test_suites/nightly.txt)
- [tests/unit/models/automodel/test_automodel_data.py](tests/unit/models/automodel/test_automodel_data.py)
- [tests/unit/models/automodel/test_automodel_train.py](tests/unit/models/automodel/test_automodel_train.py)
- [tests/unit/models/automodel/test_logprob_memory.py](tests/unit/models/automodel/test_logprob_memory.py)
- [tests/unit/models/megatron/test_megatron_setup.py](tests/unit/models/megatron/test_megatron_setup.py)
- [tests/unit/models/policy/test_megatron_worker.py](tests/unit/models/policy/test_megatron_worker.py)
- [tests/unit/test_recipes_and_test_suites.py](tests/unit/test_recipes_and_test_suites.py)

</details>



## Purpose and Scope

This page provides an overview of NeMo RL's two primary training backends: **DTensor** and **Megatron**. It covers backend selection logic, configuration patterns, and criteria for choosing between them. NeMo RL uses these backends to implement the `Policy` interface, enabling scalable training across diverse model architectures. For detailed implementation specifics, see [DTensor Policy Workers](#3.5.1) and [Megatron Policy Workers](#3.5.2). For generation/inference backends, see [Generation Backends](#3.6).

## Available Backends

NeMo RL supports two mutually exclusive training backends for policy optimization:

| Feature | DTensor Backend | Megatron Backend |
|---------|----------------|------------------|
| **Class** | `DTensorPolicyWorker` / `DTensorPolicyWorkerV2` | `MegatronPolicyWorker` |
| **Framework** | PyTorch FSDP2 with native distributed primitives | NVIDIA Megatron-LM with custom kernels |
| **Parallelism** | TP, CP, SP, FSDP2 (4D) | TP, PP, CP, SP, EP, FSDP (6D) |
| **Model Size** | Typically < 70B parameters | > 70B parameters (optimized for 100B+) |
| **Sequence Length** | ≤ 32k tokens | > 32k tokens (up to millions) |
| **Checkpoint Format** | Hugging Face → DCP | Hugging Face → Megatron (via Megatron-Bridge) |
| **Optimizer Config** | `policy.optimizer` | `policy.megatron_cfg.optimizer` |
| **Primary Use Cases** | Rapid prototyping, HF model compatibility | Production-scale training, extreme scale |
| **LoRA Support** | V2 only (via NeMo-Automodel) | Yes (via Megatron-Bridge) |

**Sources:** [nemo_rl/models/policy/lm_policy.py:87-163](), [nemo_rl/models/policy/__init__.py:112-136](), [nemo_rl/models/policy/__init__.py:173-196]()

## Backend Selection Logic

The `Policy` class determines the backend during initialization based on configuration flags in `PolicyConfig`. The selection follows this logic:

```mermaid
graph TD
    Start["Policy.__init__(config)"]
    CheckMegatron["config.megatron_cfg.enabled == True?"]
    CheckDTensor["config.dtensor_cfg.enabled == True?"]
    BothEnabled["Both enabled?"]
    NeitherEnabled["Neither enabled?"]
    
    MegatronPath["Use MegatronPolicyWorker<br/>nemo_rl.models.policy.workers.megatron_policy_worker.MegatronPolicyWorker"]
    
    CheckV2["config.dtensor_cfg._v2 == True?"]
    DTensorV2["Use DTensorPolicyWorkerV2<br/>nemo_rl.models.policy.workers.dtensor_policy_worker_v2.DTensorPolicyWorkerV2"]
    DTensorV1["Use DTensorPolicyWorker<br/>nemo_rl.models.policy.workers.dtensor_policy_worker.DTensorPolicyWorker"]
    
    ErrorBoth["Raise ValueError: Cannot enable both"]
    ErrorNeither["Raise ValueError: Must enable one"]
    
    CreateWorkerGroup["Create RayWorkerGroup with worker_builder_cls"]
    
    Start --> CheckMegatron
    CheckMegatron -->|Yes| CheckDTensor
    CheckMegatron -->|No| CheckDTensor
    
    CheckDTensor -->|Both Yes| BothEnabled
    CheckDTensor -->|Megatron Yes, DTensor No| MegatronPath
    CheckDTensor -->|Megatron No, DTensor Yes| CheckV2
    CheckDTensor -->|Both No| NeitherEnabled
    
    BothEnabled --> ErrorBoth
    NeitherEnabled --> ErrorNeither
    
    CheckV2 -->|Yes| DTensorV2
    CheckV2 -->|No| DTensorV1
    
    MegatronPath --> CreateWorkerGroup
    DTensorV2 --> CreateWorkerGroup
    DTensorV1 --> CreateWorkerGroup
```

**Key Code Entities:**

- **Backend Selection:** Handled in `Policy.__init__` [nemo_rl/models/policy/lm_policy.py:87-163]().
- **DTensor V1:** `DTensorPolicyWorker` [nemo_rl/models/policy/workers/dtensor_policy_worker.py:184-191]().
- **DTensor V2 (AutoModel):** `DTensorPolicyWorkerV2` [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:198-200]().
- **Megatron:** `MegatronPolicyWorker` [nemo_rl/models/policy/workers/megatron_policy_worker.py:139-145]().

**Sources:** [nemo_rl/models/policy/lm_policy.py:87-163](), [nemo_rl/models/policy/utils.py:49-50]()

## Configuration Patterns

### DTensor Configuration (V2/AutoModel)

DTensor V2 leverages `nemo-automodel` for advanced sharding and MoE support. It is enabled by setting `_v2: true` in the `dtensor_cfg`.

```yaml
policy:
  dtensor_cfg:
    enabled: true
    _v2: true
    tensor_parallel_size: 2
    context_parallel_size: 1
    expert_parallel_size: 1
    sequence_parallel: true
    activation_checkpointing: true
    automodel_kwargs:
      use_liger_kernel: true
      backend:
        _target_: "nemo_automodel.components.models.common.utils.BackendConfig"
        attn: "te"
        linear: "te"
        dispatcher: "deepep"
```

**Sources:** [nemo_rl/models/policy/__init__.py:38-71](), [nemo_rl/models/policy/__init__.py:112-136]()

### Megatron Configuration

Megatron configuration is detailed, covering 6D parallelism and specific distributed optimizer settings via `megatron_cfg`.

```yaml
policy:
  megatron_cfg:
    enabled: true
    tensor_model_parallel_size: 4
    pipeline_model_parallel_size: 2
    context_parallel_size: 1
    sequence_parallel: true
    activation_checkpointing: true
    
    optimizer:
      optimizer: "adam"
      lr: 2.0e-5
      use_distributed_optimizer: true
      use_precision_aware_optimizer: true
      optimizer_cpu_offload: false
```

**Sources:** [nemo_rl/models/policy/__init__.py:173-196](), [nemo_rl/models/policy/__init__.py:199-230]()

## Code Architecture Integration

### Policy Worker Initialization Flow

The following diagram bridges the high-level backend selection to the specific code entities that initialize models and optimizers.

```mermaid
graph TB
    subgraph Policy_Layer ["Policy Layer"]
        PolicyClass["Policy (lm_policy.py)"]
        ResolveCls["resolve_policy_worker_cls"]
    end

    subgraph DTensor_V2_Path ["DTensor V2 (AutoModel)"]
        V2_Worker["DTensorPolicyWorkerV2Impl"]
        V2_Setup["setup_model_and_optimizer (automodel/setup.py)"]
        V2_Dist["setup_distributed (automodel/setup.py)"]
    end

    subgraph Megatron_Path ["Megatron Backend"]
        M_Worker["MegatronPolicyWorkerImpl"]
        M_Setup["setup_model_and_optimizer (megatron/setup.py)"]
        M_Dist["setup_distributed (megatron/setup.py)"]
    end

    PolicyClass --> ResolveCls
    ResolveCls -->|returns| V2_Worker
    ResolveCls -->|returns| M_Worker

    V2_Worker --> V2_Dist
    V2_Worker --> V2_Setup
    
    M_Worker --> M_Dist
    M_Worker --> M_Setup
```

**Key Code Paths:**

| Component | DTensor V2 Path | Megatron Path |
|-----------|-----------------|---------------|
| Worker Implementation | `DTensorPolicyWorkerV2Impl` [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:198]() | `MegatronPolicyWorkerImpl` [nemo_rl/models/policy/workers/megatron_policy_worker.py:139]() |
| Setup Module | `nemo_rl.models.automodel.setup` [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:48-53]() | `nemo_rl/models/megatron/setup` [nemo_rl/models/megatron/setup.py:74-81]() |
| Model & Opt Init | `setup_model_and_optimizer` [nemo_rl/models/automodel/setup.py:51]() | `setup_model_and_optimizer` [nemo_rl/models/megatron/setup.py:71]() |
| Distributed Init | `setup_distributed` [nemo_rl/models/automodel/setup.py:50]() | `setup_distributed` [nemo_rl/models/megatron/setup.py:70]() |

**Sources:** [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:198-210](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:139-154](), [nemo_rl/models/policy/lm_policy.py:107-163]()

## Selection Criteria

### When to Use DTensor (V1/V2)

✅ **Use DTensor when:**
- Training models that fit within standard FSDP2/TP/CP 4D parallelism (typically < 70B).
- Requiring native PyTorch FSDP2 integration for compatibility with the Hugging Face ecosystem.
- Using the **AutoModel** backend (V2) for Mixture-of-Experts (MoE) with `DeepEP` or `Liger` kernels [nemo_rl/models/policy/__init__.py:38-60]().
- Implementing LoRA, which is supported in the V2 worker [nemo_rl/models/policy/lm_policy.py:133-142]().

**Sources:** [nemo_rl/models/policy/lm_policy.py:125-163](), [nemo_rl/models/policy/__init__.py:112-136]()

### When to Use Megatron

✅ **Use Megatron when:**
- Scaling to very large models (>70B) requiring **Pipeline Parallelism (PP)** [nemo_rl/models/policy/lm_policy.py:113]().
- Training MoE models at extreme scale using **Expert Parallelism (EP)** [nemo_rl/models/policy/__init__.py:220]().
- Utilizing specialized Megatron-Core features like **Speculative Decoding** (Eagle3) [nemo_rl/models/policy/lm_policy.py:89-106]().
- Training with FP8 precision or using the `Muon` optimizer [nemo_rl/models/policy/workers/megatron_policy_worker.py:80-82]().

**Sources:** [nemo_rl/models/policy/lm_policy.py:107-123](), [nemo_rl/models/policy/__init__.py:199-230]()

## Checkpoint Format and Management

Backends use different checkpointing managers and formats to handle distributed state.

| Backend | Checkpoint Manager | Format |
|---------|-------------------|--------|
| **DTensor V1** | Native PyTorch DCP | Distributed Checkpoint (DCP) [nemo_rl/models/policy/workers/dtensor_policy_worker.py:91-92]() |
| **DTensor V2** | `AutomodelCheckpointManager` | AutoModel DCP [nemo_rl/models/automodel/checkpoint.py:1-3]() |
| **Megatron** | `megatron.bridge.training.checkpointing` | Megatron Distributed [nemo_rl/models/policy/workers/megatron_policy_worker.py:25-28]() |

**Weight Synchronization (Refit):**
Both backends support the `ColocatablePolicyInterface`, enabling weight updates to generation backends (like vLLM) without full restarts.
- **DTensor V2:** Uses `dtensor_params_generator` to convert `DTensors` to local tensors for weight streaming [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:83-114]().
- **Megatron:** Integrates via `MegatronGenerationRefitMixin` and Megatron-Bridge utilities [nemo_rl/models/generation/megatron/megatron_worker.py:53-54]() [nemo_rl/models/policy/workers/megatron_policy_worker.py:58-60]().

**Sources:** [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:83-114](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:139-145]()

## Related Pages

- **[DTensor Policy Workers](#3.5.1):** Detailed implementation of DTensor backend including FSDP2, LoRA, and AutoModel integration.
- **[Megatron Policy Workers](#3.5.2):** Detailed implementation of Megatron backend including 6D parallelism and Megatron-LM bridge.
- **[Generation Backends](#3.6):** Overview of vLLM, SGLang, and Megatron inference backends.
- **[System Architecture Overview](#3.1):** High-level view of how backends interact with algorithms and Ray infrastructure.

---

# Page: DTensor Policy Workers

# DTensor Policy Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/recipes/llm/grpo-glm47-flash-4n8g-automodel.yaml](examples/configs/recipes/llm/grpo-glm47-flash-4n8g-automodel.yaml)
- [examples/configs/recipes/llm/grpo-qwen3.5-35ba3b-2n8g-automodel-ep16.yaml](examples/configs/recipes/llm/grpo-qwen3.5-35ba3b-2n8g-automodel-ep16.yaml)
- [examples/configs/recipes/llm/grpo-qwen3.5-35ba3b-dapo-4n8g-automodel.yaml](examples/configs/recipes/llm/grpo-qwen3.5-35ba3b-dapo-4n8g-automodel.yaml)
- [examples/configs/recipes/vlm/vlm_grpo-qwen3.5-35ba3b-geo3k-2n8g-automodel-ep16.yaml](examples/configs/recipes/vlm/vlm_grpo-qwen3.5-35ba3b-geo3k-2n8g-automodel-ep16.yaml)
- [examples/configs/recipes/vlm/vlm_grpo-qwen3.5-35ba3b-geo3k-2n8g-megatron-ep16.yaml](examples/configs/recipes/vlm/vlm_grpo-qwen3.5-35ba3b-geo3k-2n8g-megatron-ep16.yaml)
- [nemo_rl/models/automodel/checkpoint.py](nemo_rl/models/automodel/checkpoint.py)
- [nemo_rl/models/automodel/data.py](nemo_rl/models/automodel/data.py)
- [nemo_rl/models/automodel/setup.py](nemo_rl/models/automodel/setup.py)
- [nemo_rl/models/automodel/train.py](nemo_rl/models/automodel/train.py)
- [nemo_rl/models/dtensor/parallelize.py](nemo_rl/models/dtensor/parallelize.py)
- [nemo_rl/models/policy/workers/dtensor_policy_worker.py](nemo_rl/models/policy/workers/dtensor_policy_worker.py)
- [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py](nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py)
- [nemo_rl/utils/native_checkpoint.py](nemo_rl/utils/native_checkpoint.py)
- [tests/test_suites/llm/grpo-glm47-flash-4n8g-automodel.sh](tests/test_suites/llm/grpo-glm47-flash-4n8g-automodel.sh)
- [tests/test_suites/llm/grpo-qwen3.5-35ba3b-dapo-4n8g-automodel.sh](tests/test_suites/llm/grpo-qwen3.5-35ba3b-dapo-4n8g-automodel.sh)
- [tests/unit/models/automodel/test_automodel_data.py](tests/unit/models/automodel/test_automodel_data.py)
- [tests/unit/models/automodel/test_automodel_setup.py](tests/unit/models/automodel/test_automodel_setup.py)
- [tests/unit/models/automodel/test_automodel_train.py](tests/unit/models/automodel/test_automodel_train.py)
- [tests/unit/models/automodel/test_logprob_memory.py](tests/unit/models/automodel/test_logprob_memory.py)
- [tests/unit/models/dtensor/test_parallelize.py](tests/unit/models/dtensor/test_parallelize.py)
- [tests/unit/models/policy/test_dtensor_worker.py](tests/unit/models/policy/test_dtensor_worker.py)
- [tests/unit/models/policy/test_policy_validation.py](tests/unit/models/policy/test_policy_validation.py)
- [tests/unit/utils/test_native_checkpoint.py](tests/unit/utils/test_native_checkpoint.py)

</details>



This page details the DTensor backend implementation for policy training in NeMo RL, which uses PyTorch's FSDP2 (Fully Sharded Data Parallel 2) with tensor, context, and sequence parallelism for models under 70B parameters.

For information about the alternative Megatron backend for larger models, see [Megatron Policy Workers](#3.5.2). For the high-level policy abstraction, see [Policy Abstraction and Lifecycle](#3.3). For backend selection criteria, see [Training Backends](#3.5).

## Overview

DTensor Policy Workers provide a PyTorch-native distributed training implementation that leverages:

- **FSDP2**: Next-generation fully sharded data parallelism for memory-efficient training via `fully_shard` [nemo_rl/models/dtensor/parallelize.py:30]().
- **Tensor Parallelism (TP)**: Sharding model layers across GPUs using `parallelize_module` [nemo_rl/models/dtensor/parallelize.py:38]().
- **Context Parallelism (CP)**: Distributing sequence contexts across GPUs using `create_context_parallel_ctx` [nemo_automodel/components/distributed/cp_utils.py:24-26]().
- **Sequence Parallelism (SP)**: Additional sequence-level sharding for memory reduction via `SequenceParallel` styles [nemo_rl/models/dtensor/parallelize.py:37]().
- **Direct HuggingFace Integration**: Loads models directly from HuggingFace checkpoints using `AutoModelForCausalLM` or `AutoModelForImageTextToText` [nemo_rl/models/policy/utils.py:181-185]().

The DTensor backend is implemented in two versions:
- **V1** (`DTensorPolicyWorker`): Base implementation for standard training [nemo_rl/models/policy/workers/dtensor_policy_worker.py:191]().
- **V2** (`DTensorPolicyWorkerV2`): Enhanced version with LoRA support and integration with the `nemo_automodel` backend [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:200]().

**Typical Use Cases:**
- Models < 70B parameters (e.g., Llama-3.1-8B, Qwen2.5-32B) [tests/test_suites/release.txt:9-12]().
- Sequence lengths ≤ 32k tokens.
- Research prototyping with native PyTorch.
- Quick iteration without checkpoint conversion overhead.

Sources: [nemo_rl/models/policy/lm_policy.py:84-133](), [nemo_rl/models/dtensor/parallelize.py:15-41](), [nemo_rl/models/policy/workers/dtensor_policy_worker.py:191](), [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:200](), [tests/test_suites/release.txt:9-12](), [nemo_automodel/components/distributed/cp_utils.py:24-26]()

---

## Architecture Overview

### Worker Selection and Initialization

The `Policy` class in `lm_policy.py` acts as the entry point for backend selection.

Title: DTensor Worker Selection Logic
```mermaid
graph TB
    subgraph "Policy Creation"
        PolicyInit["Policy.__init__()<br/>(nemo_rl/models/policy/lm_policy.py)"]
        CheckConfig["Check Configuration"]
    end
    
    subgraph "Worker Class Selection"
        CheckMegatron{"megatron_cfg.enabled?"}
        CheckDTensor{"dtensor_cfg.enabled?"}
        CheckV2{"dtensor_cfg._v2?"}
        V1Worker["DTensorPolicyWorkerImpl<br/>(nemo_rl/models/policy/workers/dtensor_policy_worker.py)"]
        V2Worker["DTensorPolicyWorkerV2Impl<br/>(nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py)"]
        MegatronWorker["MegatronPolicyWorker"]
    end
    
    subgraph "Ray Infrastructure"
        BuildWorker["RayWorkerBuilder<br/>(nemo_rl/distributed/worker_groups.py)"]
        WorkerGroup["RayWorkerGroup"]
        Registry["ACTOR_ENVIRONMENT_REGISTRY<br/>(nemo_rl/distributed/ray_actor_environment_registry.py)"]
    end
    
    PolicyInit --> CheckConfig
    CheckConfig --> CheckMegatron
    CheckMegatron -->|Yes| MegatronWorker
    CheckMegatron -->|No| CheckDTensor
    CheckDTensor -->|Yes| CheckV2
    CheckDTensor -->|No| Error["ValueError"]
    CheckV2 -->|True| V2Worker
    CheckV2 -->|False| V1Worker
    
    V1Worker --> BuildWorker
    V2Worker --> BuildWorker
    BuildWorker --> WorkerGroup
    V1Worker -.->|Uses FSDP Env| Registry
    V2Worker -.->|Uses AUTOMODEL Env| Registry
```

**Worker Class Resolution**

The `Policy` class determines which worker to instantiate based on configuration flags [nemo_rl/models/policy/lm_policy.py:86-133]():

| Configuration | Worker Class | Python Executable |
|--------------|--------------|-------------|
| `dtensor_cfg._v2=False` | `DTensorPolicyWorker` | `PY_EXECUTABLES.FSDP` |
| `dtensor_cfg._v2=True` | `DTensorPolicyWorkerV2` | `PY_EXECUTABLES.AUTOMODEL` |
| `megatron_cfg.enabled=True` | `MegatronPolicyWorker` | `PY_EXECUTABLES.MCORE` |

Sources: [nemo_rl/models/policy/lm_policy.py:84-133](), [nemo_rl/distributed/ray_actor_environment_registry.py:30-36]()

---

### Parallelism Layout and Sharding

DTensor workers utilize a multi-dimensional `DeviceMesh` for sharding.

Title: Parallelism Sharding Structure
```mermaid
graph TB
    subgraph "Device Mesh Construction"
        Mesh["create_device_mesh<br/>(nemo_automodel/components/distributed/mesh_utils.py)"]
        Layout["4D Array: [PP, DP, CP, TP]"]
    end
    
    subgraph "DTensor Configuration"
        Config["dtensor_cfg"]
        TPSize["tensor_parallel_size"]
        CPSize["context_parallel_size"]
        PPSize["PP = 1 (Fixed for DTensor)"]
    end
    
    subgraph "Resource Allocation"
        WorldSize["cluster.world_size()"]
        ModelParallel["model_parallel_size =<br/>pp * cp * tp"]
        ValidDP["DP = world_size / model_parallel"]
    end
    
    Config --> TPSize
    Config --> CPSize
    TPSize --> TP[TP Dimension]
    CPSize --> CP[CP Dimension]
    PPSize --> PP[PP Dimension]
    
    WorldSize --> ModelParallel
    ModelParallel --> ValidDP
    ValidDP --> DP[DP Dimension]
    
    PP --> Layout
    DP --> Layout
    CP --> Layout
    TP --> Layout
    Layout --> Mesh
```

**Sharding Constraints:**

DTensor workers always use `pp_size=1` (no pipeline parallelism) [nemo_rl/models/policy/lm_policy.py:82](). The world size must be evenly divisible by `CP * TP`, otherwise configuration fails [nemo_rl/models/policy/lm_policy.py:157-160](). Validation ensures `world_size = DP * PP * CP * TP` where `DP >= 1` [tests/unit/models/policy/test_policy_validation.py:167-184]().

Sources: [nemo_rl/models/policy/lm_policy.py:81-187](), [nemo_automodel/components/distributed/mesh_utils.py:31](), [tests/unit/models/policy/test_policy_validation.py:167-184]()

---

## Worker Versions: V1 vs V2

### Version Comparison

| Feature | DTensorPolicyWorker (V1) | DTensorPolicyWorkerV2 (V2) |
|---------|-------------------------|---------------------------|
| **Core Library** | PyTorch FSDP2 / DTensor | `nemo_automodel` |
| **LoRA Training** | Not Supported [nemo_rl/models/policy/lm_policy.py:138-141]() | Supported via `LinearLoRA` [nemo_automodel/components/_peft/lora.py:23]() |
| **MoE Support** | Limited | Enhanced via `DeepEP` and `update_moe_gate_bias` [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:79-98]() |
| **Data Handling** | Native `BatchedDataDict` | `ProcessedMicrobatch` [nemo_rl/models/automodel/data.py]() |
| **Checkpointing** | `ModelState` / `OptimizerState` [nemo_rl/utils/native_checkpoint.py]() | `AutomodelCheckpointManager` [nemo_rl/models/automodel/checkpoint.py]() |

### LoRA Implementation (V2 Only)

V2 workers utilize `nemo_automodel` components to inject LoRA adapters. Weights are merged during generation backend refits using `_maybe_merge_lora_weight` which handles scaling via `alpha / dim` [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:117-151]().

Sources: [nemo_automodel/components/_peft/lora.py:23](), [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:117-151](), [nemo_rl/models/policy/lm_policy.py:138-141]()

---

## Parallelism Strategies

### Tensor Parallelism (TP)

TP shards weights and activations across the `tp` dimension of the mesh. For `TP >= 4`, a batch-variant accuracy check is enforced to ensure `train_micro_batch_size == logprob_batch_size` to maintain numerical parity [nemo_rl/models/policy/lm_policy.py:161-180]().

### Context Parallelism (CP)

CP shards along the sequence dimension. When `cp_size > 1`, the system attaches hooks to attention modules to strip explicit attention masks and set `is_causal=True`, allowing SDPA to handle causal masking internally [nemo_rl/models/policy/workers/dtensor_policy_worker.py:115-133]().

### FSDP2 Parallel Plan Fallback

The system applies parallelization plans in a specific priority:
1. **Custom Plan**: Provided via `dtensor_cfg.custom_parallel_plan` [nemo_rl/models/dtensor/parallelize.py:20]().
2. **Model-Specific Plan**: Built-in plans for Llama, Qwen, Gemma3, Mistral3, etc., in `nemo_rl/models/dtensor/parallelize.py` [nemo_rl/models/dtensor/parallelize.py:170-400]().
3. **Default Plan**: Fallback to standard sharding if no specific plan matches.

Sources: [nemo_rl/models/dtensor/parallelize.py:170-400](), [nemo_rl/models/policy/workers/dtensor_policy_worker.py:115-133]()

---

## Key Workflows

### Training Loop (V2)

Title: DTensor V2 Training Data Flow
```mermaid
graph TD
    subgraph "Policy Interface"
        TrainCall["Policy.train(data, loss_fn)"]
    end
    
    subgraph "Worker Execution"
        WorkerTrain["DTensorPolicyWorkerV2Impl.train()<br/>(nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py)"]
        GlobalProc["process_global_batch()<br/>(nemo_rl/models/automodel/data.py)"]
        MBIter["get_microbatch_iterator()<br/>(nemo_rl/models/automodel/data.py)"]
    end
    
    subgraph "Step Execution"
        FwdBwd["automodel_forward_backward()<br/>(nemo_rl/models/automodel/train.py)"]
        ModelFwd["model_forward()<br/>(nemo_rl/models/automodel/train.py)"]
        LossProc["LossPostProcessor<br/>(nemo_rl/models/automodel/train.py)"]
        Step["Optimizer.step()"]
    end
    
    TrainCall --> WorkerTrain
    WorkerTrain --> GlobalProc
    GlobalProc --> MBIter
    MBIter --> FwdBwd
    FwdBwd --> ModelFwd
    ModelFwd --> LossProc
    LossProc --> Step
```

**Code Reference:**
- Data processing: `process_global_batch` handles sequence sharding and multimodal data [nemo_rl/models/automodel/data.py:46]().
- Execution: `automodel_forward_backward` uses PyTorch autograd for the backward pass [nemo_rl/models/automodel/train.py:24]().
- V2 Training: Implemented in `DTensorPolicyWorkerV2Impl.train` [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:530]().

Sources: [nemo_rl/models/automodel/data.py:46](), [nemo_rl/models/automodel/train.py:15-24](), [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:530]()

---

### Weight Synchronization (Refit)

DTensor workers stream weights to generation backends (like vLLM) via `stream_weights_via_ipc_zmq` [nemo_rl/models/policy/workers/dtensor_policy_worker.py:186]().

**Double Buffering:**
The implementation uses a "ping-pong" double buffering strategy in `stream_weights_via_ipc_zmq_impl` to overlap tensor packing/quantization with ZMQ transmission [nemo_rl/models/policy/utils.py:333-395]().

**LoRA Merging:**
For V2 workers, `dtensor_params_generator` automatically merges LoRA weights into the base weights before streaming to the inference engine to ensure the generation backend sees a single unified model [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:91-122]().

Sources: [nemo_rl/models/policy/utils.py:333-395](), [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py:91-122]()

---

## Configuration Reference

### DTensor Config (YAML)

```yaml
policy:
  dtensor_cfg:
    enabled: true
    _v2: true                  # Use DTensorPolicyWorkerV2
    tensor_parallel_size: 2
    context_parallel_size: 1
    sequence_parallel: true
    activation_checkpointing: true
    cpu_offload: false
    lora:
      enabled: true
      dim: 32
      alpha: 32
      match_all_linear: true
```

Sources: [tests/unit/models/policy/test_dtensor_worker.py:103-124](), [nemo_rl/models/policy/lm_policy.py:86-148]()

---

## Testing and Validation

### Unit Testing
DTensor workers are validated using `RayVirtualCluster` in [tests/unit/models/policy/test_dtensor_worker.py](). Tests cover:
- **Optimizer Restoration**: Verified in `test_dtensor_prepare_for_training_restores_optimizer` [tests/unit/models/policy/test_dtensor_worker.py:41-63]().
- **V2 Preparation**: Verified in `test_dtensor_v2_prepare_for_training_restores_optimizer` [tests/unit/models/policy/test_dtensor_worker.py:41-63]().
- **MoE Support**: Verified in `test_dtensor_v2_update_moe_gate_bias_called_when_supported` [tests/unit/models/policy/test_dtensor_worker.py:41-63]().
- **Checkpointing**: Round-trip validation for `ModelState` and `OptimizerState` [nemo_rl/utils/native_checkpoint.py:34-136]().

Sources: [tests/unit/models/policy/test_dtensor_worker.py:41-63](), [nemo_rl/utils/native_checkpoint.py:34-136]()

---

# Page: Megatron Policy Workers

# Megatron Policy Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [nemo_rl/models/megatron/community_import.py](nemo_rl/models/megatron/community_import.py)
- [nemo_rl/models/megatron/draft/eagle.py](nemo_rl/models/megatron/draft/eagle.py)
- [nemo_rl/models/megatron/draft/hidden_capture.py](nemo_rl/models/megatron/draft/hidden_capture.py)
- [nemo_rl/models/megatron/draft/utils.py](nemo_rl/models/megatron/draft/utils.py)
- [nemo_rl/models/megatron/setup.py](nemo_rl/models/megatron/setup.py)
- [nemo_rl/models/policy/__init__.py](nemo_rl/models/policy/__init__.py)
- [nemo_rl/models/policy/interfaces.py](nemo_rl/models/policy/interfaces.py)
- [nemo_rl/models/policy/lm_policy.py](nemo_rl/models/policy/lm_policy.py)
- [nemo_rl/models/policy/workers/megatron_policy_worker.py](nemo_rl/models/policy/workers/megatron_policy_worker.py)
- [nemo_rl/models/value/workers/megatron_value_worker.py](nemo_rl/models/value/workers/megatron_value_worker.py)
- [tests/test_suites/nightly.txt](tests/test_suites/nightly.txt)
- [tests/unit/models/generation/test_vllm_spec_decode_clamp.py](tests/unit/models/generation/test_vllm_spec_decode_clamp.py)
- [tests/unit/models/megatron/test_draft_grad_norm_group.py](tests/unit/models/megatron/test_draft_grad_norm_group.py)
- [tests/unit/models/megatron/test_eagle_qkv_layout.py](tests/unit/models/megatron/test_eagle_qkv_layout.py)
- [tests/unit/models/megatron/test_megatron_setup.py](tests/unit/models/megatron/test_megatron_setup.py)
- [tests/unit/models/policy/test_megatron_worker.py](tests/unit/models/policy/test_megatron_worker.py)
- [tests/unit/test_recipes_and_test_suites.py](tests/unit/test_recipes_and_test_suites.py)

</details>



## Purpose and Scope

This page documents the `MegatronPolicyWorker` implementation, which provides the Megatron Core training backend for NeMo RL. This backend is designed for models exceeding 70B parameters or requiring sequences longer than 32k tokens, leveraging 6D parallelism (Tensor, Pipeline, Context, Sequence, Expert, Data Parallel) through integration with Megatron-LM and `megatron-bridge`. It also supports advanced features like Mixture of Experts (MoE) and speculative decoding with Eagle3 draft models.

For information about the DTensor backend (suitable for models <70B parameters), see [DTensor Policy Workers](). For general backend selection criteria and configuration, see [Training Backends]().

**Sources:** [nemo_rl/models/policy/workers/megatron_policy_worker.py:100-127](), [nemo_rl/models/policy/lm_policy.py:107-123]()

---

## Architecture Overview

The Megatron Policy Worker is a Ray remote actor that implements both `AbstractPolicyWorker` and `ColocatablePolicyInterface`. It acts as a bridge between NeMo RL algorithms and the Megatron-LM ecosystem, utilizing `megatron-bridge` for model initialization and checkpoint management.

### System to Code Entity Mapping

The following diagram bridges the high-level system components to the specific classes and functions in the codebase.

```mermaid
graph TB
    subgraph "NeMo RL Worker (MegatronPolicyWorkerImpl)"
        Worker["MegatronPolicyWorkerImpl<br/>[megatron_policy_worker.py]"]
        
        subgraph "Training Logic"
            TrainFn["train()<br/>calls megatron_forward_backward"]
            LogprobFn["get_logprobs()<br/>uses LogprobsPostProcessor"]
        end
        
        subgraph "Weight Management"
            Refit["refit_weights()<br/>uses packed_broadcast_producer"]
            RefSwap["use_reference_model()<br/>swaps CUDA/CPU state_dicts"]
        end
    end
    
    subgraph "Megatron-Bridge & Core"
        MB_Setup["setup_model_and_optimizer()<br/>[setup.py]"]
        MB_Import["handle_model_import()<br/>[setup.py]"]
        MC_Parallel["parallel_state<br/>(TP/PP/CP/EP groups)"]
    end
    
    subgraph "Data Pipeline"
        MB_Data["process_global_batch<br/>[data.py]"]
        MB_Iter["get_microbatch_iterator<br/>[data.py]"]
    end

    Worker --> MB_Setup
    Worker --> MB_Import
    Worker --> TrainFn
    Worker --> LogprobFn
    TrainFn --> MB_Data
    TrainFn --> MB_Iter
    TrainFn --> MC_Parallel
```

**Sources:** [nemo_rl/models/policy/workers/megatron_policy_worker.py:139-145](), [nemo_rl/models/megatron/setup.py:71-75](), [nemo_rl/models/megatron/train.py:168-185]()

---

## Initialization and Model Setup

The initialization process handles distributed setup, model conversion from HuggingFace via `AutoBridge`, and state management.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Worker as MegatronPolicyWorker
    participant Dist as setup_distributed()
    participant Bridge as Megatron-Bridge (AutoBridge)
    participant Model as setup_model_and_optimizer()
    
    Worker->>Dist: Initialize NCCL & destroy old states
    Dist-->>Worker: torch.distributed initialized
    
    Worker->>Bridge: validate_model_paths()
    Note right of Bridge: Checks if HF model needs import
    
    alt Needs Import
        Worker->>Bridge: handle_model_import()
        Note right of Bridge: import_model_from_hf_name() conversion
    end
    
    Worker->>Model: setup_model_and_optimizer()
    Note right of Model: Creates MCore Model & ChainedOptimizer
    
    Worker->>Worker: setup_reference_model_state()
    Note right of Worker: Offloads reference weights to CPU
```

**Key Setup Functions:**
- `setup_distributed`: Ensures a clean slate by calling `destroy_parallel_state` before initializing the NCCL process group [nemo_rl/models/megatron/setup.py:153-164]().
- `handle_model_import`: Uses `AutoBridge` and `import_model_from_hf_name` to convert Hugging Face models to Megatron format on-the-fly [nemo_rl/models/megatron/setup.py:69-70](), [nemo_rl/models/megatron/community_import.py:43-74]().
- `setup_model_and_optimizer`: Initializes the Megatron model, optimizer (supporting `ChainedOptimizer`), and learning rate scheduler [nemo_rl/models/megatron/setup.py:71-75](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:40]().
- `_patch_hf_config_double_instantiation`: A patch to address issues with HuggingFace config classes that fail with Megatron's recursive instantiation, specifically for models like `Qwen3OmniMoeTalkerConfig` [nemo_rl/models/megatron/setup.py:77-125](). This ensures `__post_init__` methods handle already-instantiated nested configs correctly.

**Sources:** [nemo_rl/models/policy/workers/megatron_policy_worker.py:151-186](), [nemo_rl/models/megatron/setup.py:101-150](), [nemo_rl/models/megatron/setup.py:77-125]()

---

## Training and Inference Features

### Mixture of Experts (MoE) Support
The Megatron backend provides robust support for MoE models, including:
- **Parallelism:** Supports Expert Parallelism (`expert_model_parallel_size`) and Expert Tensor Parallelism (`expert_tensor_parallel_size`) [nemo_rl/models/policy/__init__.py:212-213]().
- **MoE Metrics:** `get_moe_metrics` aggregates expert load balancing and routing statistics [nemo_rl/models/megatron/common.py:124-144]().
- **Router Replay:** Support for replaying routing decisions during the backward pass for memory efficiency. This is controlled by `policy.router_replay.enabled` and requires the `routed_experts` field in the input data [nemo_rl/models/megatron/router_replay.py:66-67](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:100-118]().

### Speculative Decoding (Eagle3)
NeMo RL integrates Eagle3 draft models within the Megatron backend for speculative decoding.
- **Draft Model Training:** The worker can train a draft model alongside the base model using `build_draft_model` [nemo_rl/models/megatron/setup.py:81-85]().
- **Hidden Capture:** Uses `get_capture_context` to capture base model hidden states required for draft model training [nemo_rl/models/megatron/train.py:55-57]().
- **Draft Loss:** Uses `DraftLossWrapper` to compute losses specific to the speculative draft model [nemo_rl/models/megatron/train.py:37]().
- **Eagle3 Integration**: The `Eagle3DraftModel` class is specifically designed for this purpose, handling the draft model's architecture and training [nemo_rl/models/megatron/draft/eagle.py]().
- **Hidden Capture**: The `HiddenCaptureModule` and related utilities in `nemo_rl/models/megatron/draft/hidden_capture.py` are used to efficiently capture intermediate activations from the main policy model, which are then used as input for the draft model.

**Sources:** [nemo_rl/models/policy/workers/megatron_policy_worker.py:56-62](), [nemo_rl/models/megatron/train.py:163-168](), [nemo_rl/models/megatron/setup.py:81-85](), [nemo_rl/models/megatron/draft/eagle.py](), [nemo_rl/models/megatron/draft/hidden_capture.py]()

---

## Training Workflow and Data Flow

The training loop leverages Megatron's pipeline engine to handle large-scale distribution.

```mermaid
graph LR
    subgraph "Data Preparation"
        Data["BatchedDataDict<br/>(Global Batch)"]
        Shard["process_global_batch<br/>(DP Sharding)"]
        Iter["get_microbatch_iterator<br/>(PP Microbatching)"]
    end
    
    subgraph "Execution Engine"
        FwdBwd["megatron_forward_backward<br/>(Pipeline Engine)"]
        LossProc["LossPostProcessor<br/>(Metrics Aggregation)"]
    end
    
    subgraph "Optimization"
        Grad["Optimizer.zero_grad()"]
        Step["Optimizer.step()"]
    end

    Data --> Shard --> Iter
    Iter --> Grad --> FwdBwd
    FwdBwd --> LossProc
    LossProc --> Step
```

**Key Components:**
- **Pipeline Execution:** `megatron_forward_backward` manages the interleaved forward and backward passes across pipeline stages [nemo_rl/models/megatron/train.py:81-82]().
- **Post-Processors:** Classes like `LossPostProcessor`, `LogprobsPostProcessor`, and `TopkLogitsPostProcessor` handle the distributed aggregation of results from the last pipeline stage [nemo_rl/models/megatron/train.py:77-80]().
- **Logprob Computation:** `DistributedLogprob` (autograd function) computes stable log-softmax across tensor-parallel ranks [nemo_rl/distributed/model_utils.py:108-147]().
- **Model-Owned Packing:** Some models, particularly VLM wrappers from `megatron-bridge`, handle sequence packing and Context Parallel (CP) sharding internally. The `_model_self_packs_for_cp` and `_model_self_packs_mtp_loss_mask` functions detect this capability, allowing NeMo-RL to provide unpacked batches [nemo_rl/models/policy/workers/megatron_policy_worker.py:138-170]().
- **Context Parallel Input Slicing:** Models that consume full input and slice CP after embedding are identified by `_model_slices_context_parallel_inputs` [nemo_rl/models/policy/workers/megatron_policy_worker.py:172-181]().

**Sources:** [nemo_rl/models/policy/workers/megatron_policy_worker.py:242-445](), [nemo_rl/models/megatron/train.py:169-185](), [nemo_rl/distributed/model_utils.py:108-147](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:138-170](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:172-181]()

---

## Configuration

The Megatron backend is configured via the `MegatronConfig` TypedDict.

| Parameter | Type | Description |
|-----------|------|-------------|
| `tensor_model_parallel_size` | `int` | Degree of tensor parallelism [nemo_rl/models/policy/__init__.py:206](). |
| `pipeline_model_parallel_size` | `int` | Degree of pipeline parallelism [nemo_rl/models/policy/__init__.py:207](). |
| `context_parallel_size` | `int` | Degree of context parallelism for long sequences [nemo_rl/models/policy/__init__.py:214](). |
| `expert_model_parallel_size` | `int` | Degree of expert parallelism for MoE [nemo_rl/models/policy/__init__.py:212](). |
| `optimizer_cpu_offload` | `bool` | Whether to offload optimizer states to CPU memory [nemo_rl/models/policy/__init__.py:192](). |
| `empty_unused_memory_level` | `int` | Controls aggressive memory clearing [nemo_rl/models/policy/workers/megatron_policy_worker.py:68]().
| `sequence_parallel` | `bool` | Enables sequence parallelism [nemo_rl/models/policy/__init__.py:215](). |
| `gradient_accumulation_fusion` | `bool` | Enables gradient accumulation fusion [nemo_rl/models/policy/__init__.py:216](). |
| `pipeline_dtype` | `str` | Data type for pipeline communication (e.g., "bf16", "fp32") [nemo_rl/models/policy/__init__.py:217](). |
| `transformer_layer_spec` | `str` | Fully qualified name of the Transformer layer spec to use [nemo_rl/models/policy/__init__.py:218](). |
| `mamba_stack_spec` | `str` | Fully qualified name of the Mamba stack spec to use [nemo_rl/models/policy/__init__.py:219](). |
| `fp8_cfg` | `FP8Config` | Configuration for FP8 training [nemo_rl/models/policy/__init__.py:220](). |

**Sources:** [nemo_rl/models/policy/__init__.py:205-220](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:150-175]()

---

## Weight Synchronization (Refit)

When generation is not colocated, the worker uses a "refit" mechanism to stream updated weights to generation workers (like vLLM).

- **`MegatronGenerationRefitMixin`**: Provides the interface for identifying parameters to synchronize [nemo_rl/models/policy/workers/megatron_policy_worker.py:53-54]().
- **`packed_broadcast_producer`**: Efficiently packages and broadcasts tensors from the training ranks to the generation ranks using NCCL [nemo_rl/models/policy/workers/megatron_policy_worker.py:94]().
- **Pipeline Awareness**: Weights are gathered from different pipeline stages using `broadcast_tensors_from_last_stage` and similar utilities [nemo_rl/models/megatron/pipeline_parallel.py:62-64]().
- **Offload Before/After Refit**: The `offload_before_refit` and `offload_after_refit` methods manage GPU memory by offloading model and optimizer states to CPU before and after the refit operation. This includes finalizing any async checkpoint saves to release tensor references before offloading [nemo_rl/models/policy/workers/megatron_policy_worker.py:203-210](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:212-219]().
- **Refit Tensor Size Estimation**: The `_estimate_refit_tensor_size_in_bytes` function calculates the size of tensors to be refitted, accounting for export dtype, TP size, and EP size [nemo_rl/models/policy/workers/megatron_policy_worker.py:183-190]().

**Sources:** [nemo_rl/models/policy/workers/megatron_policy_worker.py:53-54](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:139-145](), [nemo_rl/models/megatron/pipeline_parallel.py:62-65](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:203-210](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:212-219](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:183-190]()

---

# Page: Generation Backends

# Generation Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/recipes/llm/grpo-llama3.2-1b-instruct-2n8g-megatron_generation-noncolocated.yaml](examples/configs/recipes/llm/grpo-llama3.2-1b-instruct-2n8g-megatron_generation-noncolocated.yaml)
- [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation-async-gym.yaml](examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation-async-gym.yaml)
- [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml](examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml)
- [nemo_rl/models/generation/megatron/megatron_generation.py](nemo_rl/models/generation/megatron/megatron_generation.py)
- [nemo_rl/models/generation/sglang/sglang_generation.py](nemo_rl/models/generation/sglang/sglang_generation.py)
- [nemo_rl/models/generation/sglang/sglang_router.py](nemo_rl/models/generation/sglang/sglang_router.py)
- [nemo_rl/models/generation/sglang/sglang_worker.py](nemo_rl/models/generation/sglang/sglang_worker.py)
- [nemo_rl/models/generation/sglang/utils/ip_port_utils.py](nemo_rl/models/generation/sglang/utils/ip_port_utils.py)
- [nemo_rl/models/generation/sglang/utils/patches.py](nemo_rl/models/generation/sglang/utils/patches.py)
- [nemo_rl/models/generation/sglang/utils/ray_utils.py](nemo_rl/models/generation/sglang/utils/ray_utils.py)
- [tests/functional/L1_Functional_Tests_Megatron_4.sh](tests/functional/L1_Functional_Tests_Megatron_4.sh)
- [tests/functional/grpo_megatron_generation_colocated_gym.sh](tests/functional/grpo_megatron_generation_colocated_gym.sh)
- [tests/functional/grpo_megatron_generation_topology.sh](tests/functional/grpo_megatron_generation_topology.sh)
- [tests/test_suites/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation-async-gym.sh](tests/test_suites/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation-async-gym.sh)
- [tests/unit/distributed/test_megatron_placement_groups.py](tests/unit/distributed/test_megatron_placement_groups.py)
- [tests/unit/models/generation/sglang/helpers.py](tests/unit/models/generation/sglang/helpers.py)
- [tests/unit/models/generation/sglang/test_sglang_router.py](tests/unit/models/generation/sglang/test_sglang_router.py)
- [tests/unit/models/generation/sglang/test_utils_smoke.py](tests/unit/models/generation/sglang/test_utils_smoke.py)
- [tests/unit/models/generation/sglang/test_weight_update_real.py](tests/unit/models/generation/sglang/test_weight_update_real.py)
- [tests/unit/models/generation/test_megatron_generation.py](tests/unit/models/generation/test_megatron_generation.py)

</details>



## Purpose and Scope

Generation backends provide fast, optimized inference engines for generating model outputs during reinforcement learning training. These backends are distinct from **training backends** (see [Training Backends](#3.5)) and are specifically designed for high-throughput token generation during rollout collection in RL algorithms like GRPO.

This page covers:
- Available generation backend implementations (vLLM, Megatron, SGLang, TRT-LLM)
- Backend selection criteria and configuration
- Integration with training workflows
- Weight synchronization mechanisms (Refit)
- Deployment modes (colocated vs non-colocated)
- Advanced features like async generation and HTTP APIs

For information about how generation backends are used in specific algorithms, see [GRPO (Group Relative Policy Optimization)](#4.1) and [Distillation](#4.6).

Sources: [nemo_rl/models/generation/megatron/megatron_generation.py:35-36](), [nemo_rl/models/generation/sglang/sglang_generation.py:58-61]()

## Available Backends

NeMo RL supports multiple generation backend options, each optimized for different use cases:

| Backend | Status | Key Features | When to Use |
|---------|--------|--------------|-------------|
| **vLLM** | Production-ready | PagedAttention, KV cache optimization, OpenAI-compatible HTTP API, Async Engine | Most workloads; required for NeMo Gym integration |
| **Megatron** | Production-ready | Native Megatron-Core inference, no checkpoint conversion overhead | Large models (>70B), very long sequences, MoE models |
| **SGLang** | Experimental | RadixAttention, alternative backend | Future support |
| **TRT-LLM** | Experimental | NVIDIA TensorRT-LLM integration | Future support |

### vLLM Backend

vLLM is the primary generation backend, providing high-throughput inference with memory-efficient KV cache management. Key capabilities include:

- **PagedAttention**: Efficient memory management for variable-length sequences.
- **Tensor/Pipeline Parallelism**: Distributes model across GPUs via Ray actors.
- **HTTP API**: OpenAI-compatible `/v1/chat/completions` endpoint.
- **Async Engine**: Supports concurrent request processing and per-sample streaming.
- **FP8 Quantization**: Reduced memory footprint for weights and KV cache.

For details, see [vLLM Integration](#3.6.1).

Sources: []()

### Megatron Backend

The Megatron generation backend provides native inference using Megatron-Core, eliminating the need for checkpoint conversion between training and inference. It supports optimized configurations like `inference_optimized` transformers and `cuda_graph_impl` [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:29-30](). This backend is particularly suited for large models and complex parallelism strategies.

For details, see [SGLang and Other Backends](#3.6.2).

Sources: [nemo_rl/models/generation/megatron/megatron_generation.py:35-36](), [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:29-30]()

## Backend Architecture

### Generation Interface Hierarchy

```mermaid
graph TB
    subgraph "Interface Layer"
        GenerationInterface["GenerationInterface<br/>(nemo_rl.models.generation.interfaces)"]
    end

    subgraph "Implementation Layer"
        VllmGeneration["VllmGeneration<br/>(nemo_rl.models.generation.vllm.vllm_generation)"]
        MegatronGeneration["MegatronGeneration<br/>(nemo_rl.models.generation.megatron.megatron_generation)"]
        SglangGeneration["SglangGeneration<br/>(nemo_rl.models.generation.sglang.sglang_generation)"]
    end

    subgraph "Worker Layer"
        VllmWorker["BaseVllmGenerationWorker<br/>(nemo_rl.models.generation.vllm.vllm_worker)"]
        VllmAsyncWorker["VllmAsyncGenerationWorkerImpl<br/>(nemo_rl.models.generation.vllm.vllm_worker_async)"]
        SGLangGenerationWorker["SGLangGenerationWorker<br/>(nemo_rl.models.generation.sglang.sglang_worker)"]
    end

    GenerationInterface --> VllmGeneration
    GenerationInterface --> MegatronGeneration
    GenerationInterface --> SglangGeneration
    VllmGeneration --> VllmWorker
    VllmGeneration --> VllmAsyncWorker
    SglangGeneration --> SGLangGenerationWorker
```

`GenerationInterface` defines the core contract that all backends implement, including setup and resource allocation [nemo_rl/models/generation/megatron/megatron_generation.py:35-36]().

Sources: [nemo_rl/models/generation/megatron/megatron_generation.py:35-36](), [nemo_rl/models/generation/sglang/sglang_generation.py:58-61]()

### Data Specifications

Generation backends consume and produce standardized data formats:

**Input: GenerationDatumSpec**
- `input_ids`: Tokenized prompts.
- `input_lengths`: Actual length of each prompt.
- `stop_token_ids`: Optional IDs to terminate generation.

**Output: GenerationOutputSpec**
- `output_ids`: Full sequence (prompt + response).
- `generation_lengths`: Number of tokens generated.
- `logprobs`: Log probabilities for generated tokens.

Sources: [nemo_rl/models/generation/megatron/megatron_generation.py:24-27]()

## MegatronGeneration Implementation

The `MegatronGeneration` class implements the `GenerationInterface` for Megatron-Core models [nemo_rl/models/generation/megatron/megatron_generation.py:35-36](). It can operate in two primary modes:

-   **Colocated**: Reuses the existing training policy for generation, sharing its Megatron configuration [nemo_rl/models/generation/megatron/megatron_generation.py:46-48](). This is efficient as it avoids redundant model loading.
-   **Non-colocated**: Stands up a dedicated inference-only policy with its own Megatron configuration, potentially overriding training parameters [nemo_rl/models/generation/megatron/megatron_generation.py:49-52](). This allows for different parallelism or optimization settings for inference.

### Worker Architecture

Megatron generation workers are managed by Ray and can be configured for various parallelism strategies. The `init_cluster_placement_groups` method ensures proper placement of workers based on NVLink domain span requirements [nemo_rl/models/generation/megatron/megatron_generation.py:66-81]().

```mermaid
graph LR
    subgraph "Ray Infrastructure"
        RayVirtualCluster["RayVirtualCluster"]
    end

    subgraph "Megatron Generation"
        MegatronGeneration["MegatronGeneration<br/>(nemo_rl.models.generation.megatron.megatron_generation)"]
        Policy["Policy<br/>(lm_policy.py)"]
    end

    RayVirtualCluster -- "Manages" --> MegatronGeneration
    MegatronGeneration -- "Initializes/Reuses" --> Policy
    Policy -- "Performs Inference" --> "Megatron-Core Engine"
```

**Key Worker Logic:**
-   **Effective Megatron Config**: Determines the actual Megatron configuration used for generation, considering colocation and potential overrides [nemo_rl/models/generation/megatron/megatron_generation.py:38-52]().
-   **NVLink Domain Span**: Calculates the largest GPU group requiring full NVLink connectivity (max of `TP*CP` or `ETP*EP`) to inform placement group strategy [nemo_rl/models/generation/megatron/megatron_generation.py:54-63]().
-   **Placement Groups**: Initializes Ray placement groups with `PACK` strategy for non-colocated setups, ensuring optimal resource allocation and NVLink connectivity [nemo_rl/models/generation/megatron/megatron_generation.py:66-81]().

Sources: [nemo_rl/models/generation/megatron/megatron_generation.py:38-81](), [tests/unit/distributed/test_megatron_placement_groups.py:77-87]()

### HTTP Server Mode

The Megatron backend can expose an HTTP server for generation, similar to vLLM. This is enabled via the `expose_http_server` flag in `mcore_generation_config` [nemo_rl/models/generation/megatron/megatron_generation.py:129-131]().

Sources: [nemo_rl/models/generation/megatron/megatron_generation.py:129-131](), [tests/functional/grpo_megatron_generation_colocated_gym.sh:68]()

## SGLang Generation Implementation

`SGLangGeneration` is an experimental backend that leverages SGLang for efficient generation. It manages a cluster of `SGLangGenerationWorker` Ray actors and an optional router for request distribution [nemo_rl/models/generation/sglang/sglang_generation.py:58-61]().

### Worker Architecture

Each `SGLangGenerationWorker` is a Ray actor responsible for launching an SGLang HTTP server process [nemo_rl/models/generation/sglang/sglang_worker.py:37-51]().

```mermaid
graph LR
    subgraph "Ray Infrastructure"
        RayVirtualCluster["RayVirtualCluster"]
    end

    subgraph "SGLang Generation"
        SglangGeneration["SglangGeneration<br/>(nemo_rl.models.generation.sglang.sglang_generation)"]
        SGLangRouter["SGLang Router<br/>(sglang_router.py)"]
        SGLangGenerationWorker["SGLangGenerationWorker<br/>(sglang_worker.py)"]
    end

    RayVirtualCluster -- "Manages" --> SglangGeneration
    SglangGeneration -- "Spawns" --> SGLangRouter
    SglangGeneration -- "Manages Actors" --> SGLangGenerationWorker
    SGLangGenerationWorker -- "Launches Process" --> "SGLang HTTP Server"
    SGLangRouter -- "Routes Requests to" --> "SGLang HTTP Server"
```

**Key Worker Logic:**
-   **Router Bootstrap**: An SGLang router can be started to distribute requests among multiple SGLang servers [nemo_rl/models/generation/sglang/sglang_generation.py:106-118]().
-   **Server Launch**: Each worker launches an SGLang HTTP server process, which handles the actual generation [nemo_rl/models/generation/sglang/sglang_worker.py:83-104]().
-   **Weight Updates**: Supports streaming weights via HTTP for dynamic updates during training [nemo_rl/models/generation/sglang/sglang_worker.py:207-210]().

For details, see [SGLang and Other Backends](#3.6.2).

Sources: [nemo_rl/models/generation/sglang/sglang_generation.py:58-124](), [nemo_rl/models/generation/sglang/sglang_worker.py:37-117]()

## Weight Synchronization (Refit)

During RL training, the generation backend weights must be synchronized with the training policy's updated weights. This is handled via the "Refit" mechanism.

### Refit Mechanisms

```mermaid
graph TB
    subgraph "Training Backend"
        PolicyWorker["Megatron/DTensor Policy Worker"]
    end

    subgraph "Communication Layer"
        IPC["IPC via ZMQ<br/>(Colocated)"]
        NCCL["NCCL via StatelessProcessGroup<br/>(Non-colocated)"]
        HTTP["HTTP Streaming<br/>(SGLang)"]
    end

    subgraph "Generation Backend"
        MegatronGeneration["MegatronGeneration"]
        SGLangGenerationWorker["SGLangGenerationWorker"]
    end

    PolicyWorker --> IPC
    PolicyWorker --> NCCL
    PolicyWorker --> HTTP

    IPC --> MegatronGeneration
    NCCL --> MegatronGeneration
    HTTP --> SGLangGenerationWorker
```

-   **Colocated (IPC)**: Uses ZMQ sockets and CUDA IPC handles for zero-copy weight streaming between processes on the same node. This is typically used when the generation backend shares GPUs with the training policy.
-   **Non-colocated (NCCL)**: Uses `StatelessProcessGroup` to initialize NCCL communicators for broadcasting weights across the cluster [nemo_rl/models/generation/megatron/megatron_generation.py:159-176]().
-   **HTTP Streaming (SGLang)**: SGLang workers can receive weight updates via HTTP POST requests, allowing for flexible weight synchronization [nemo_rl/models/generation/sglang/sglang_worker.py:207-210]().

Sources: [nemo_rl/models/generation/megatron/megatron_generation.py:159-176](), [nemo_rl/models/generation/sglang/sglang_worker.py:207-210](), [tests/unit/models/generation/sglang/test_weight_update_real.py:15-24]()

## Configuration Reference

### MegatronGenerationConfig

The configuration for Megatron generation is part of the overall `PolicyConfig` under the `generation` key, with specific settings in `mcore_generation_config` [nemo_rl/models/generation/megatron/config.py:28-30]().

| Key | Description |
|---|---|
| `backend` | Must be `"megatron"` [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:19](). |
| `colocated.enabled` | Whether generation workers share resources with training workers [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:38](). |
| `mcore_generation_config.async_engine` | Enable asynchronous generation engine [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:37](). |
| `mcore_generation_config.transformer_impl` | Transformer implementation, e.g., `"inference_optimized"` [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:29](). |
| `mcore_generation_config.tensor_model_parallel_size` | Tensor parallelism size for generation [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:34](). |
| `mcore_generation_config.expose_http_server` | Whether to expose an HTTP server for generation [tests/functional/grpo_megatron_generation_colocated_gym.sh:68](). |

Sources: [nemo_rl/models/generation/megatron/config.py:28-30](), [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:19-42](), [tests/functional/grpo_megatron_generation_colocated_gym.sh:68]()

### SGLangConfig

The configuration for SGLang is defined in `SGLangConfig` [nemo_rl/models/generation/sglang/config.py:28-30]().

| Key | Description |
|---|---|
| `backend` | Must be `"sglang"`. |
| `sglang_cfg.model_path` | Path to the model weights. |
| `sglang_cfg.tp_size` | Tensor parallelism size for SGLang. |
| `sglang_cfg.sglang_server_config.num_gpus_per_engine` | Number of GPUs allocated per SGLang engine [tests/unit/models/generation/sglang/test_weight_update_real.py:100](). |
| `sglang_cfg.sglang_router_config.sglang_router_ip` | IP address for the SGLang router [tests/unit/models/generation/sglang/test_weight_update_real.py:108](). |

Sources: [nemo_rl/models/generation/sglang/config.py:28-30](), [tests/unit/models/generation/sglang/test_weight_update_real.py:70-112]()

---

### Child Pages
- [vLLM Integration](#3.6.1) — Detailed explanation of vLLM backend architecture, worker initialization, async engine, parallelism strategies, HTTP API support, and custom vLLM builds.
- [SGLang and Other Backends](#3.6.2) — Cover SGLang backend and Megatron native inference and TRT-LLM, explaining when to use each backend, configuration options, and HTTP-based weight streaming.

---

# Page: vLLM Integration

# vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/guides/use-custom-vllm.md](docs/guides/use-custom-vllm.md)
- [nemo_rl/models/generation/interfaces.py](nemo_rl/models/generation/interfaces.py)
- [nemo_rl/models/generation/vllm/quantization/fp8.py](nemo_rl/models/generation/vllm/quantization/fp8.py)
- [nemo_rl/models/generation/vllm/quantization/fp8_train_utils.py](nemo_rl/models/generation/vllm/quantization/fp8_train_utils.py)
- [nemo_rl/models/generation/vllm/utils.py](nemo_rl/models/generation/vllm/utils.py)
- [nemo_rl/models/generation/vllm/vllm_backend.py](nemo_rl/models/generation/vllm/vllm_backend.py)
- [nemo_rl/models/generation/vllm/vllm_generation.py](nemo_rl/models/generation/vllm/vllm_generation.py)
- [nemo_rl/models/generation/vllm/vllm_worker.py](nemo_rl/models/generation/vllm/vllm_worker.py)
- [nemo_rl/models/generation/vllm/vllm_worker_async.py](nemo_rl/models/generation/vllm/vllm_worker_async.py)
- [tests/unit/environments/test_nemo_gym_router_replay.py](tests/unit/environments/test_nemo_gym_router_replay.py)
- [tests/unit/models/generation/test_vllm_fp8_quantization.py](tests/unit/models/generation/test_vllm_fp8_quantization.py)
- [tests/unit/models/generation/test_vllm_generation.py](tests/unit/models/generation/test_vllm_generation.py)
- [tests/unit/models/generation/test_vllm_utils.py](tests/unit/models/generation/test_vllm_utils.py)
- [tools/build-custom-flashinfer.sh](tools/build-custom-flashinfer.sh)
- [tools/build-custom-vllm.sh](tools/build-custom-vllm.sh)

</details>



This document describes the vLLM generation backend integration in NeMo RL, including worker architecture, parallelism strategies, weight synchronization, and asynchronous generation capabilities. For general information about generation backends, see [Generation Backends](#3.6). For policy training backends, see [Training Backends](#3.5).

## Overview

The vLLM integration provides high-throughput inference capabilities for RL training workflows through:

- **Distributed worker management**: Ray-based orchestration with support for tensor, pipeline, and expert parallelism.
- **Weight synchronization (Refit)**: IPC and collective communication mechanisms for updating generation workers with trained policy weights without restarting the engine.
- **Async generation**: HTTP server endpoints for multi-turn environments and background trajectory generation.
- **Optimization features**: FP8 quantization, PagedAttention KV caching, and prefix caching support.

The main entry point is the `VllmGeneration` class in `nemo_rl/models/generation/vllm/vllm_generation.py`, which manages worker groups and coordinates generation requests.

**Sources**: [nemo_rl/models/generation/vllm/vllm_generation.py:50-101](), [nemo_rl/models/generation/vllm/vllm_worker.py:1-48]()

## Architecture

### Component Structure

```mermaid
graph TB
    subgraph "Generation Layer"
        VG["VllmGeneration"]
        WG["RayWorkerGroup"]
    end
    
    subgraph "Worker Types"
        SYNC["VllmGenerationWorkerImpl<br/>Synchronous Engine"]
        ASYNC["VllmAsyncGenerationWorkerImpl<br/>Async Engine + HTTP"]
    end
    
    subgraph "vLLM Engine Integration"
        BASE["BaseVllmGenerationWorker<br/>Shared Configuration"]
        EXT["VllmInternalWorkerExtension<br/>Weight Updates + IPC"]
        ENGINE["vLLM LLM/AsyncLLM<br/>Inference Engine"]
    end
    
    subgraph "Parallelism Support"
        TP["Tensor Parallel<br/>tensor_parallel_size"]
        PP["Pipeline Parallel<br/>pipeline_parallel_size"]
        EP["Expert Parallel<br/>expert_parallel_size"]
        DP["Data Parallel<br/>Computed from world_size"]
    end
    
    subgraph "Weight Synchronization"
        IPC_ZMQ["IPC via ZMQ<br/>Colocated Mode"]
        COLLECTIVE["NCCL Collective<br/>Non-Colocated Mode"]
    end
    
    VG --> WG
    WG --> SYNC
    WG --> ASYNC
    
    SYNC --> BASE
    ASYNC --> BASE
    
    BASE --> ENGINE
    ENGINE --> EXT
    
    BASE --> TP
    BASE --> PP
    BASE --> EP
    BASE --> DP
    
    EXT --> IPC_ZMQ
    EXT --> COLLECTIVE
```

**Diagram: vLLM Integration Architecture**

The architecture consists of four layers:

1.  **Generation Layer**: `VllmGeneration` class manages the overall lifecycle, coordinating with `RayWorkerGroup` for distributed execution [nemo_rl/models/generation/vllm/vllm_generation.py:80-113]().
2.  **Worker Types**: Two worker implementations (`VllmGenerationWorkerImpl` for sync, `VllmAsyncGenerationWorkerImpl` for async) handle different generation modes [nemo_rl/models/generation/vllm/vllm_worker.py:329-335](), [nemo_rl/models/generation/vllm/vllm_worker_async.py:158-167]().
3.  **vLLM Engine Integration**: `BaseVllmGenerationWorker` provides shared configuration, while `VllmInternalWorkerExtension` enables weight updates via ZMQ or NCCL [nemo_rl/models/generation/vllm/vllm_worker.py:59-160](), [nemo_rl/models/generation/vllm/vllm_backend.py:51-60]().
4.  **Infrastructure**: Parallelism strategies and weight synchronization mechanisms using `StatelessProcessGroup` [nemo_rl/models/generation/vllm/vllm_backend.py:61-70]().

**Sources**: [nemo_rl/models/generation/vllm/vllm_generation.py:80-113](), [nemo_rl/models/generation/vllm/vllm_worker.py:59-160](), [nemo_rl/models/generation/vllm/vllm_backend.py:51-81]()

### Worker Initialization Flow

```mermaid
sequenceDiagram
    participant VC as RayVirtualCluster
    participant VG as VllmGeneration
    participant WG as RayWorkerGroup
    participant VW as VllmGenerationWorkerImpl
    participant VLLM as vLLM Engine
    
    VC->>VG: __init__(cluster, config)
    VG->>VG: Validate config<br/>(top_k, top_p thresholds)
    VG->>VG: Calculate parallelism<br/>(dp_size, tp_size, pp_size)
    
    VG->>WG: Create RayWorkerGroup<br/>(cluster, builder)
    
    WG->>VW: Initialize workers<br/>(bundle_indices)
    
    VW->>VW: configure_worker()<br/>(compute seed, env_vars)
    VW->>VW: _apply_vllm_patches()
    
    VW->>VLLM: Create LLM/AsyncLLM<br/>(model, tp_size, pp_size)
    VLLM-->>VW: Engine ready
    
    VW->>VW: maybe_init_zmq()<br/>(if colocated)
    
    VW-->>WG: Worker initialized
    WG-->>VG: Worker group ready
```

**Diagram: Worker Initialization Sequence**

The initialization process:

1.  **Configuration Validation**: `VllmGeneration.__init__` validates sampling parameters (top_k/top_p thresholds) and computes parallelism dimensions [nemo_rl/models/generation/vllm/vllm_generation.py:102-147]().
2.  **Worker Creation**: `RayWorkerGroup` initializes workers using computed bundle indices and a specific `VLLM_EXECUTABLE` [nemo_rl/distributed/ray_actor_environment_registry.py:20-32]().
3.  **vLLM Engine Setup**: Each worker applies necessary patches via `_apply_vllm_patches`, creates the engine with parallelism settings, and initializes IPC sockets if in colocated mode [nemo_rl/models/generation/vllm/vllm_worker.py:38-42](), [nemo_rl/models/generation/vllm/vllm_backend.py:82-97]().

**Sources**: [nemo_rl/models/generation/vllm/vllm_generation.py:102-147](), [nemo_rl/models/generation/vllm/vllm_worker.py:68-160](), [nemo_rl/distributed/ray_actor_environment_registry.py:20-32]()

## Worker Configuration

### Static Configuration Method

The `configure_worker` static method in `BaseVllmGenerationWorker` determines resource allocation and environment setup:

```python
# From nemo_rl/models/generation/vllm/vllm_worker.py:68-160
@staticmethod
def configure_worker(num_gpus, bundle_indices):
    resources = {"num_gpus": num_gpus}
    init_kwargs = {}
    env_vars = {}
    
    # Seed computation for reproducibility
    # node_idx * 1024 + bundle_id
    
    # VLLM_CACHE_ROOT is unique per seed to avoid multi-process contention
    # VLLM_PORT is assigned deterministically based on engine index
```

Key decisions:

-   **Seed Generation**: Each worker receives a unique seed based on `node_idx * 1024 + bundle_id` to ensure reproducible generation across parallel workers [nemo_rl/models/generation/vllm/vllm_worker.py:158-163]().
-   **GPU Assignment**: For parallel workers (TP/PP), `num_gpus` is set to 0 in Ray resources, and `RAY_EXPERIMENTAL_NOSET_CUDA_VISIBLE_DEVICES` is set to 1, allowing vLLM to manage GPU assignment internally [nemo_rl/models/generation/vllm/vllm_worker.py:144-148]().
-   **Port Management**: vLLM engines are given deterministic starting ports via `VLLM_PORT` based on `DEFAULT_VLLM_PORT_RANGE_LOW` to avoid collisions during rendezvous [nemo_rl/models/generation/vllm/vllm_worker.py:126-135]().

**Sources**: [nemo_rl/models/generation/vllm/vllm_worker.py:68-160]()

### Prefix Caching

Prefix caching is automatically enabled for hardware with compute capability 8.0 or higher (Ampere and newer), unless explicitly overridden in the configuration [nemo_rl/models/generation/vllm/vllm_worker.py:51-55]().

**Sources**: [nemo_rl/models/generation/vllm/vllm_worker.py:51-55](), [tests/unit/models/generation/test_vllm_generation.py:192-211]()

## Parallelism Strategies

### Parallelism Dimensions

vLLM supports multiple parallelism dimensions configured via `vllm_cfg`:

```yaml
vllm_cfg:
  tensor_parallel_size: 2      # TP: Shard model weights across GPUs
  pipeline_parallel_size: 1    # PP: Split model layers across GPUs
  expert_parallel_size: 1      # EP: Shard MoE experts (must be multiple of TP)
```

The relationship between dimensions is validated in `VllmGeneration.__init__`. For example, `expert_parallel_size` must be a multiple of `tensor_parallel_size` because vLLM implements EP as DP \* TP internally [nemo_rl/models/generation/vllm/vllm_generation.py:123-134]().

**Sources**: [nemo_rl/models/generation/vllm/vllm_generation.py:105-134]()

### Sharding Annotation

`VllmGeneration` creates a `NamedSharding` with layout `[DP, PP, TP]`:

```python
# From nemo_rl/models/generation/vllm/vllm_generation.py:164-168
self.sharding_annotations = NamedSharding(
    layout=np.arange(cluster.world_size()).reshape(
        self.dp_size, self.pp_size, self.tp_size
    ),
)
```

This sharding annotation is used to distribute data across workers and replicate along parallelism axes during generation [nemo_rl/models/generation/vllm/vllm_generation.py:164-168]().

**Sources**: [nemo_rl/models/generation/vllm/vllm_generation.py:164-168]()

## Weight Synchronization (Refit)

The refit process updates generation weights from the training policy. It supports two paths:

1.  **IPC Path (Colocated)**: Uses CUDA IPC handles streamed via ZMQ for zero-copy transfer when training and generation workers share the same node [nemo_rl/models/generation/vllm/vllm_backend.py:78-97]().
2.  **Collective Path (Non-Colocated)**: Uses NCCL broadcast via `StatelessProcessGroup` for cross-node synchronization [nemo_rl/models/generation/vllm/vllm_backend.py:52-70]().

### FP8 KV Cache Support

When using FP8 KV caches, the refit process includes a specialized step `_maybe_process_fp8_kv_cache` to handle static scales after weights are loaded [nemo_rl/models/generation/vllm/vllm_backend.py:107-137]().

**Sources**: [nemo_rl/models/generation/vllm/vllm_backend.py:52-137]()

## Asynchronous Generation and HTTP API

### Async Engine

The `VllmAsyncGenerationWorkerImpl` utilizes vLLM's `AsyncLLMEngine`. It can optionally expose a FastAPI HTTP server providing OpenAI-compatible endpoints (`/v1/chat/completions`) [nemo_rl/models/generation/vllm/vllm_worker_async.py:158-167]().

### Monotonic Token Preservation

In multi-turn RL training (e.g., NeMo Gym), re-tokenizing previous turns can lead to off-policy data if the chat template tokenization doesn't match the model's original output tokens. The `replace_prefix_tokens` function fixes this by splicing the exact prior model tokens up to the EOS token with the new template tokens [nemo_rl/models/generation/vllm/openai_server_utils.py:1-10](), [nemo_rl/models/generation/vllm/vllm_worker_async.py:56]().

**Sources**: [nemo_rl/models/generation/vllm/openai_server_utils.py:1-10](), [nemo_rl/models/generation/vllm/vllm_worker_async.py:56]()

## Custom vLLM Builds

NeMo RL provides a utility script `tools/build-custom-vllm.sh` to build and link a local vLLM clone. This is useful for applying custom patches or using specific vLLM versions not yet available in official releases.

The script performs the following:
1.  Clones vLLM and checks out a specific ref [tools/build-custom-vllm.sh:23-55]().
2.  Uses `uv` to manage a hermetic build environment [tools/build-custom-vllm.sh:57-62]().
3.  Patches vLLM requirements to use the existing PyTorch version [tools/build-custom-vllm.sh:72]().
4.  Updates the local `pyproject.toml` to point the `vllm` dependency to the local clone in `3rdparty/vllm` [tools/build-custom-vllm.sh:87-158]().

**Sources**: [tools/build-custom-vllm.sh:1-179]()

---

# Page: SGLang and Other Backends

# SGLang and Other Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/swe_qwen3_swe1_reward.png](docs/assets/swe_qwen3_swe1_reward.png)
- [docs/assets/swe_qwen3_swe2_reward_turns.png](docs/assets/swe_qwen3_swe2_reward_turns.png)
- [docs/assets/swe_qwen3_swebench_eval.png](docs/assets/swe_qwen3_swebench_eval.png)
- [docs/guides/swe-rl-qwen3.md](docs/guides/swe-rl-qwen3.md)
- [examples/configs/recipes/llm/grpo-llama3.2-1b-instruct-2n8g-megatron_generation-noncolocated.yaml](examples/configs/recipes/llm/grpo-llama3.2-1b-instruct-2n8g-megatron_generation-noncolocated.yaml)
- [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation-async-gym.yaml](examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation-async-gym.yaml)
- [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml](examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml)
- [examples/swe_bench/grpo_qwen3_30b_async_swe_trtllm.yaml](examples/swe_bench/grpo_qwen3_30b_async_swe_trtllm.yaml)
- [nemo_rl/models/generation/megatron/megatron_generation.py](nemo_rl/models/generation/megatron/megatron_generation.py)
- [nemo_rl/models/generation/openai_server_utils.py](nemo_rl/models/generation/openai_server_utils.py)
- [nemo_rl/models/generation/sglang/sglang_generation.py](nemo_rl/models/generation/sglang/sglang_generation.py)
- [nemo_rl/models/generation/sglang/sglang_router.py](nemo_rl/models/generation/sglang/sglang_router.py)
- [nemo_rl/models/generation/sglang/sglang_worker.py](nemo_rl/models/generation/sglang/sglang_worker.py)
- [nemo_rl/models/generation/sglang/utils/ip_port_utils.py](nemo_rl/models/generation/sglang/utils/ip_port_utils.py)
- [nemo_rl/models/generation/sglang/utils/patches.py](nemo_rl/models/generation/sglang/utils/patches.py)
- [nemo_rl/models/generation/sglang/utils/ray_utils.py](nemo_rl/models/generation/sglang/utils/ray_utils.py)
- [nemo_rl/models/generation/trtllm/config.py](nemo_rl/models/generation/trtllm/config.py)
- [nemo_rl/models/generation/trtllm/trtllm_backend.py](nemo_rl/models/generation/trtllm/trtllm_backend.py)
- [nemo_rl/models/generation/trtllm/trtllm_generation.py](nemo_rl/models/generation/trtllm/trtllm_generation.py)
- [nemo_rl/models/generation/trtllm/trtllm_http_server.py](nemo_rl/models/generation/trtllm/trtllm_http_server.py)
- [nemo_rl/models/generation/trtllm/trtllm_worker_async.py](nemo_rl/models/generation/trtllm/trtllm_worker_async.py)
- [tests/functional/L1_Functional_Tests_Megatron_4.sh](tests/functional/L1_Functional_Tests_Megatron_4.sh)
- [tests/functional/L1_Functional_Tests_Trtllm.sh](tests/functional/L1_Functional_Tests_Trtllm.sh)
- [tests/functional/grpo_megatron_generation_colocated_gym.sh](tests/functional/grpo_megatron_generation_colocated_gym.sh)
- [tests/functional/grpo_megatron_generation_topology.sh](tests/functional/grpo_megatron_generation_topology.sh)
- [tests/test_suites/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation-async-gym.sh](tests/test_suites/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation-async-gym.sh)
- [tests/unit/distributed/test_megatron_placement_groups.py](tests/unit/distributed/test_megatron_placement_groups.py)
- [tests/unit/models/generation/sglang/helpers.py](tests/unit/models/generation/sglang/helpers.py)
- [tests/unit/models/generation/sglang/test_sglang_router.py](tests/unit/models/generation/sglang/test_sglang_router.py)
- [tests/unit/models/generation/sglang/test_utils_smoke.py](tests/unit/models/generation/sglang/test_utils_smoke.py)
- [tests/unit/models/generation/sglang/test_weight_update_real.py](tests/unit/models/generation/sglang/test_weight_update_real.py)
- [tests/unit/models/generation/test_megatron_generation.py](tests/unit/models/generation/test_megatron_generation.py)
- [tests/unit/models/generation/trtllm/test_trtllm_backend.py](tests/unit/models/generation/trtllm/test_trtllm_backend.py)
- [tests/unit/models/generation/trtllm/test_trtllm_http_server.py](tests/unit/models/generation/trtllm/test_trtllm_http_server.py)
- [tests/unit/models/generation/trtllm/test_trtllm_refit.py](tests/unit/models/generation/trtllm/test_trtllm_refit.py)
- [tests/unit/models/generation/trtllm/test_trtllm_worker_async.py](tests/unit/models/generation/trtllm/test_trtllm_worker_async.py)

</details>



## Purpose and Scope

This page documents alternative generation backends to vLLM, including SGLang, Megatron native inference, and TRT-LLM. While vLLM is the primary high-throughput engine, these alternatives provide specialized optimizations for shared prefixes, native Megatron compatibility, or specialized model architectures like MoE. This page covers when to use each backend, their configuration options, and how HTTP-based weight streaming is handled.

## Backend Overview

NeMo RL supports multiple generation backends selectable via the `policy.generation.backend` configuration field. The selection of a backend often depends on the corresponding training backend (DTensor or Megatron).

| Backend | Implementation Class | Primary Use Case | Key Technology |
|---------|----------------------|------------------|----------------|
| `vllm` | `VllmGeneration` | High-throughput inference | PagedAttention + KV cache |
| `sglang` | `SGLangGeneration` | Prefix-sharing optimization | RadixAttention |
| `megatron` | `MegatronGeneration` | Native Megatron workflows | Zero-copy weight sharing, Megatron-Core |
| `trtllm` | `TrtllmGeneration` | NVIDIA TensorRT-LLM optimized inference | TensorRT-LLM, AsyncLLM |
| `hf` | `DTensorPolicyWorker` | DTensor/FSDP2 workflows | HF `.generate()` |

Sources: [nemo_rl/models/policy/lm_policy.py:92-127](), [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:27]()

---

## SGLang Backend

### Overview

SGLang is integrated into NeMo RL to leverage **RadixAttention**, which is particularly efficient for scenarios with long shared prompt prefixes (e.g., few-shot prompting or multi-turn RL). The integration follows a similar pattern to vLLM, utilizing Ray workers for distributed generation.

```mermaid
graph LR
    subgraph "Generation_Control_Plane"
        SGLG[SGLangGeneration]
        SGLW[SGLangGenerationWorker]
    end
    
    subgraph "SGLang_Runtime"
        SRUN[SGLang Runtime Engine]
        RADIX[RadixAttention Cache]
        SRUN --> RADIX
    end

    SGLG -->|"manages"| SGLW
    SGLW -->|"wraps"| SRUN
    
    subgraph "Data_Flow"
        BADD[BatchedDataDict]
        BADD --> SGLG
        SGLW -->|"returns"| GENS[Generated Tokens]
    end
```

**Diagram: SGLang Backend Architecture**

Sources: [nemo_rl/models/generation/sglang/sglang_generation.py:1-50](), [nemo_rl/models/generation/sglang/sglang_worker.py:36-51]()

### Implementation and Data Flow

The SGLang backend is managed through `SGLangGeneration` [nemo_rl/models/generation/sglang/sglang_generation.py:30](). It follows the standard lifecycle:
1.  **Initialization**: `SGLangGeneration.__init__` configures the Ray worker group and the underlying SGLang runtime [nemo_rl/models/generation/sglang/sglang_generation.py:30-100](). The `SGLangGenerationWorker` actor is responsible for launching the SGLang HTTP server process [nemo_rl/models/generation/sglang/sglang_worker.py:83-104]().
2.  **Generation**: Receives `BatchedDataDict` and produces generated tokens.
3.  **Refit**: Updates weights from the training policy using IPC or collective communication mechanisms. The `update_weights_from_tensor` method handles this by making an HTTP request to the SGLang server [nemo_rl/models/generation/sglang/sglang_worker.py:207-211]().

Sources: [nemo_rl/models/generation/sglang/sglang_generation.py:1-50](), [nemo_rl/models/generation/sglang/sglang_worker.py:36-211]()

---

## Megatron Native Inference

### Overview

The Megatron native inference backend (`MegatronGeneration`) is designed for models trained with the Megatron backend. It can operate in two modes:
1.  **Colocated**: Reuses the existing training policy (`Policy` instance) for generation, enabling zero-copy weight sharing [nemo_rl/models/generation/megatron/megatron_generation.py:126-132]().
2.  **Non-colocated**: Stands up a dedicated inference-only policy, merging `mcore_generation_config` into the base Megatron configuration [nemo_rl/models/generation/megatron/megatron_generation.py:135-154]().

This backend is particularly relevant for large-scale models, including Mixture-of-Experts (MoE) models, and supports advanced features like speculative decoding with Eagle3 draft models.

```mermaid
graph TB
    subgraph "Megatron_Worker_Process"
        MPW[MegatronPolicyWorker]
        MCORE[Megatron-Core Model Instance]
        MGEN[MegatronGeneration Logic]
        
        MPW -->|"updates"| MCORE
        MCORE -->|"shared weights (colocated)"| MGEN
        MGEN -->|"generate()"| ROLL[Rollouts]
    end
    
    subgraph "Configuration"
        PCFG[PolicyConfig]
        MCFG[megatron_cfg]
        GMCFG[mcore_generation_config]
    end
    
    PCFG --> MPW
    PCFG --> MGEN
    MCFG --> MGEN
    GMCFG --> MGEN
```

**Diagram: Megatron Native Inference Flow**

Sources: [nemo_rl/models/generation/megatron/megatron_generation.py:35-52](), [nemo_rl/models/generation/megatron/megatron_generation.py:126-154](), [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:15-38]()

### Configuration

The `MegatronGeneration` backend is configured via the `policy.generation` section of the YAML configuration.
-   `policy.generation.backend: megatron` [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:19]()
-   `policy.generation.colocated.enabled`: Controls whether generation reuses the training policy or creates a dedicated one [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:38-40]().
-   `policy.generation.mcore_generation_config`: Specific configurations for the Megatron-Core generation engine, such as `async_engine`, `transformer_impl`, `inference_grouped_gemm_backend`, and parallelism settings [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:28-37]().

Sources: [nemo_rl/models/generation/megatron/megatron_generation.py:28](), [examples/configs/recipes/llm/grpo-nanov3-30BA3B-2n8g-megatron_generation.yaml:19-40]()

### Router Replay (R3)

For Mixture-of-Experts (MoE) models, NeMo RL implements **Router Replay (R3)**. This ensures that the expert assignments made during rollout generation (e.g., in vLLM) are exactly replayed during the Megatron training forward pass.

-   **Purpose**: Prevents train-vs-rollout logprob mismatch caused by different router implementations or floating-point variations [docs/guides/router-replay.md:3-8]().
-   **Activation**: Enabled via `policy.router_replay.enabled=true` [docs/guides/router-replay.md:18-24]().
-   **Mechanism**: vLLM returns routed expert indices which are stored in the `routed_experts` field of the rollout payload [docs/guides/router-replay.md:26-29]().

Sources: [docs/guides/router-replay.md:1-30]()

---

## TRT-LLM Backend

### Overview

The TRT-LLM backend leverages NVIDIA TensorRT-LLM for highly optimized inference. It is implemented via `TrtllmGeneration` and `TrtllmAsyncGenerationWorkerImpl` [nemo_rl/models/generation/trtllm/trtllm_generation.py:30](), [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:47](). This backend is particularly suited for production deployments requiring maximum throughput and minimal latency.

```mermaid
graph LR
    subgraph "Generation_Control_Plane"
        TRTGEN[TrtllmGeneration]
        TRTAW[TrtllmAsyncGenerationWorker]
    end
    
    subgraph "TRT-LLM_Runtime"
        ASYNCLLM[AsyncLLM]
        TRTENGINE[TensorRT-LLM Engine]
        ASYNCLLM --> TRTENGINE
    end

    TRTGEN -->|"manages"| TRTAW
    TRTAW -->|"wraps"| ASYNCLLM
    
    subgraph "Data_Flow"
        BADD[BatchedDataDict]
        BADD --> TRTGEN
        TRTAW -->|"returns"| GENS[Generated Tokens]
    end
```

**Diagram: TRT-LLM Backend Architecture**

Sources: [nemo_rl/models/generation/trtllm/trtllm_generation.py:30](), [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:47]()

### Implementation Details

The `TrtllmAsyncGenerationWorkerImpl` is the core component, wrapping `tensorrt_llm._torch.async_llm.AsyncLLM` [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:117]().
-   **Ray Integration**: The worker is a Ray actor, and methods calling into `AsyncLLM` are exposed as `async def` to run on the actor's asyncio loop [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:15-20]().
-   **Resource Management**: The worker gives up its GPU reservation, as TRT-LLM's internal `RayGPUWorker` creates its own actors that need GPUs [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:60-63]().
-   **Placement Groups**: It must be scheduled within a Ray placement group, which is passed to TRT-LLM's `AsyncLLM` constructor [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:136-155]().

Sources: [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:15-155]()

### HTTP-based Weight Streaming

TRT-LLM supports weight updates through an HTTP server, which is particularly useful for in-flight weight updates during training.
-   **`_build_sampling_params`**: Ensures that HTTP rollout paths sample identically to direct `generate()` calls [tests/unit/models/generation/trtllm/test_trtllm_http_server.py:55-74]().
-   **Tool Parsing**: The HTTP server can infer or be explicitly configured with a tool parser (e.g., `qwen3_coder`) for models that support tool use [tests/unit/models/generation/trtllm/test_trtllm_http_server.py:100-101]().
-   **Refit**: Weight updates flow through `NcclExtension` inside TRT-LLM's internal `RayGPUWorker`, invoked via `llm.collective_rpc()` [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:25-26]().

Sources: [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:25-26](), [tests/unit/models/generation/trtllm/test_trtllm_http_server.py:55-101]()

---

## Weight Streaming and Refit

Weight synchronization (Refit) is critical in RL to ensure the generation policy stays updated with the training policy. NeMo RL supports two primary communication modes, implemented largely in `VllmInternalWorkerExtension` but shared by logic across backends.

### 1. IPC Weight Streaming (ZMQ)
For **colocated** workers, weights are streamed via Inter-Process Communication (IPC) using ZeroMQ.
-   **Socket Creation**: `maybe_init_zmq` establishes a local socket [nemo_rl/models/generation/vllm/vllm_backend.py:82-97]().
-   **Addressing**: Uses the device UUID to create unique socket addresses: `f"ipc:///tmp/{self.report_device_id()}.sock"` [nemo_rl/models/generation/vllm/vllm_backend.py:78-80]().
-   **Timeout**: Set to 120 seconds to handle large weight transfers [nemo_rl/models/generation/vllm/vllm_backend.py:89-94]().

### 2. Collective Communication (NCCL)
For **non-colocated** workers (where generation and training are on different nodes), weights are synchronized across the network.
-   **Group Initialization**: `init_collective` sets up a `StatelessProcessGroup` [nemo_rl/models/generation/vllm/vllm_backend.py:51-70]().
-   **Rank Alignment**: vLLM ranks are placed after training ranks to allow all workers to join the same communicator [nemo_rl/models/generation/vllm/vllm_backend.py:63-65]().
-   **TRT-LLM Specifics**: For TRT-LLM, `NcclExtension.init_collective` initializes the NCCL communicator, calculating the global rank based on `train_world_size` and `rank_prefix` [nemo_rl/models/generation/trtllm/trtllm_backend.py:71-94](). The `update_weights_from_collective` method receives weights via NCCL broadcast and updates model parameters [nemo_rl/models/generation/trtllm/trtllm_backend.py:144-176](). This process always resets the prefix cache [tests/unit/models/generation/trtllm/test_trtllm_refit.py:45]().

Sources: [nemo_rl/models/generation/vllm/vllm_backend.py:51-97](), [nemo_rl/models/policy/utils.py:22-26](), [nemo_rl/models/generation/trtllm/trtllm_backend.py:71-176](), [tests/unit/models/generation/trtllm/test_trtllm_refit.py:45]()

---

## Advanced Backend Features

### Speculative Decoding Support
The generation backends support speculative decoding, specifically for the Eagle3 online-training flow.
-   **Weight Splitting**: `_split_policy_and_draft_weights` separates trainer-owned draft parameters (prefixed with `draft.`) from the main policy weights before refitting the inference engine [nemo_rl/models/generation/vllm/vllm_backend.py:139-158]().
-   **Vocab Trimming**: `_trim_vocab_padding` is used to align Megatron's padded vocab dimensions with vLLM's strict shape requirements [nemo_rl/models/generation/vllm/vllm_backend.py:160-165]().

### FP8 KV Cache Processing
When using FP8 KV caches, the backend must process scales after weight loading.
-   **Detection**: The system checks `cache_config` for `fp8` dtypes [nemo_rl/models/generation/vllm/vllm_backend.py:107-116]().
-   **Processing**: `process_weights_after_loading` is called to handle static KV scales [nemo_rl/models/generation/vllm/vllm_backend.py:121-136]().

Sources: [nemo_rl/models/generation/vllm/vllm_backend.py:107-165]()

---

## Summary of Code Entities

-   **`SGLangGeneration`**: The main class for managing SGLang-backed generation [nemo_rl/models/generation/sglang/sglang_generation.py:30]().
-   **`SGLangGenerationWorker`**: Ray actor responsible for launching and managing the SGLang HTTP server [nemo_rl/models/generation/sglang/sglang_worker.py:36]().
-   **`MegatronGeneration`**: The main class for managing Megatron-backed generation, supporting both colocated and non-colocated modes [nemo_rl/models/generation/megatron/megatron_generation.py:35]().
-   **`TrtllmGeneration`**: The main class for managing TRT-LLM-backed generation [nemo_rl/models/generation/trtllm/trtllm_generation.py:30]().
-   **`TrtllmAsyncGenerationWorkerImpl`**: The core implementation for TRT-LLM asynchronous generation, wrapping `AsyncLLM` [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:47]().
-   **`NcclExtension`**: TRT-LLM specific worker extension for NCCL-based weight synchronization [nemo_rl/models/generation/trtllm/trtllm_backend.py:59]().
-   **`VllmInternalWorkerExtension`**: Provides the low-level refit logic and communication setup for vLLM and SGLang backends [nemo_rl/models/generation/vllm/vllm_backend.py:51]().
-   **`StatelessProcessGroup`**: Used by `init_collective` to manage NCCL communicators across disparate worker groups [nemo_rl/models/generation/vllm/vllm_backend.py:67-70]().

Sources: [nemo_rl/models/generation/sglang/sglang_generation.py:30](), [nemo_rl/models/generation/sglang/sglang_worker.py:36](), [nemo_rl/models/generation/megatron/megatron_generation.py:35](), [nemo_rl/models/generation/trtllm/trtllm_generation.py:30](), [nemo_rl/models/generation/trtllm/trtllm_worker_async.py:47](), [nemo_rl/models/generation/trtllm/trtllm_backend.py:59](), [nemo_rl/models/generation/vllm/vllm_backend.py:51](), [nemo_rl/models/generation/vllm/vllm_backend.py:67-70]()

---

# Page: Training Algorithms

# Training Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/ppo.md](docs/guides/ppo.md)
- [examples/configs/grpo_math_1B.yaml](examples/configs/grpo_math_1B.yaml)
- [examples/configs/ppo_math_1B.yaml](examples/configs/ppo_math_1B.yaml)
- [examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-noncolocated.yaml](examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-noncolocated.yaml)
- [examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-2n8g-megatron-valuetp2sp-dynbatch-noncolocated.yaml](examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-2n8g-megatron-valuetp2sp-dynbatch-noncolocated.yaml)
- [nemo_rl/algorithms/distillation.py](nemo_rl/algorithms/distillation.py)
- [nemo_rl/algorithms/dpo.py](nemo_rl/algorithms/dpo.py)
- [nemo_rl/algorithms/grpo.py](nemo_rl/algorithms/grpo.py)
- [nemo_rl/algorithms/grpo_sync.py](nemo_rl/algorithms/grpo_sync.py)
- [nemo_rl/algorithms/ppo.py](nemo_rl/algorithms/ppo.py)
- [nemo_rl/algorithms/rm.py](nemo_rl/algorithms/rm.py)
- [nemo_rl/algorithms/sft.py](nemo_rl/algorithms/sft.py)
- [nemo_rl/utils/checkpoint.py](nemo_rl/utils/checkpoint.py)
- [tests/functional/L1_Functional_Tests_PPO.sh](tests/functional/L1_Functional_Tests_PPO.sh)
- [tests/functional/ppo_megatron_non_colocated.sh](tests/functional/ppo_megatron_non_colocated.sh)
- [tests/functional/ppo_non_colocated.sh](tests/functional/ppo_non_colocated.sh)
- [tests/test_suites/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-noncolocated.sh](tests/test_suites/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-noncolocated.sh)
- [tests/test_suites/llm/ppo-qwen2.5-1.5b-gsm8k-2n8g-megatron-valuetp2sp-dynbatch-noncolocated.sh](tests/test_suites/llm/ppo-qwen2.5-1.5b-gsm8k-2n8g-megatron-valuetp2sp-dynbatch-noncolocated.sh)
- [tests/unit/algorithms/test_distillation.py](tests/unit/algorithms/test_distillation.py)
- [tests/unit/algorithms/test_dpo.py](tests/unit/algorithms/test_dpo.py)
- [tests/unit/algorithms/test_grpo.py](tests/unit/algorithms/test_grpo.py)
- [tests/unit/algorithms/test_ppo.py](tests/unit/algorithms/test_ppo.py)
- [tests/unit/algorithms/test_rm.py](tests/unit/algorithms/test_rm.py)
- [tests/unit/algorithms/test_sft.py](tests/unit/algorithms/test_sft.py)
- [tests/unit/reference_configs/distillation_math.yaml](tests/unit/reference_configs/distillation_math.yaml)
- [tests/unit/reference_configs/dpo.yaml](tests/unit/reference_configs/dpo.yaml)
- [tests/unit/reference_configs/grpo_math_1B.yaml](tests/unit/reference_configs/grpo_math_1B.yaml)
- [tests/unit/reference_configs/ppo_math_1B_megatron.yaml](tests/unit/reference_configs/ppo_math_1B_megatron.yaml)
- [tests/unit/reference_configs/sft.yaml](tests/unit/reference_configs/sft.yaml)
- [tests/unit/utils/test_checkpoint.py](tests/unit/utils/test_checkpoint.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of all training algorithms supported by NeMo RL, their architectural integration, configuration patterns, and usage. For detailed guides on individual algorithms, see the sub-pages: [GRPO (Group Relative Policy Optimization)](#4.1), [Asynchronous GRPO](#4.2), [SFT (Supervised Fine-Tuning)](#4.3), [DPO (Direct Preference Optimization)](#4.4), [Reward Model Training](#4.5), [Distillation](#4.6), [Loss Functions](#4.7), [DAPO and ProRLv2](#4.8), and [PPO and CISPO](#4.9).

For information about the underlying training backends (DTensor, Megatron), see [Training Backends](#3.5). For generation backends used during rollouts, see [Generation Backends](#3.6).

---

## Algorithm Catalog

NeMo RL supports several primary training algorithms, each designed for different post-training objectives:

| Algorithm | Entry Point | Implementation | Primary Use Case | Key Features |
|-----------|-------------|----------------|------------------|--------------|
| **GRPO** | `examples/run_grpo.py` | `nemo_rl/algorithms/grpo.py` | Reinforcement learning from environment rewards | Group relative policy optimization, multi-turn support, async training |
| **SFT** | `examples/run_sft.py` | `nemo_rl/algorithms/sft.py` | Supervised fine-tuning from demonstrations | Sequence packing, loss masking, LoRA support |
| **DPO** | `examples/run_dpo.py` | `nemo_rl/algorithms/dpo.py` | Learning from preference pairs | Bradley-Terry preference learning, reference model management |
| **RM** | `examples/run_rm.py` | `nemo_rl/algorithms/rm.py` | Training reward models | Bradley-Terry loss, preference dataset support |
| **Distillation** | `examples/run_distillation.py` | `nemo_rl/algorithms/distillation.py` | Knowledge transfer from teacher to student | Top-k logit matching, on-policy generation |
| **GDPO** | `examples/configs/gdpo_math_1B.yaml` | `nemo_rl/algorithms/grpo.py` | Multi-reward RL training | Group reward-Decoupled Normalization Policy Optimization |
| **CISPO** | `examples/configs/recipes/llm/grpo-cispo-mm1-async-lag1-highoffpolicy-qwen3-30ba3b-3n8g-megatron-cispo.yaml` | `nemo_rl/algorithms/loss/loss_functions.py` | Off-policy RL stability | Clipped IS-weight Policy Optimization from MiniMax-M1 |

Each algorithm follows a consistent structure with two main functions:
- `setup(master_config, ...)`: Initializes all components (policy, cluster, dataloaders, loss function, logger, checkpointer).
- `*_train(...)`: Executes the training loop with validation, checkpointing, and logging.

**Sources:** [nemo_rl/algorithms/grpo.py:215-220](), [nemo_rl/algorithms/sft.py:88-103](), [nemo_rl/algorithms/dpo.py:106-121](), [nemo_rl/algorithms/rm.py:93-108](), [nemo_rl/algorithms/distillation.py:157-180]()

---

## Architecture Integration

Training algorithms in NeMo RL are layered on top of the core architecture, utilizing the `Policy` abstraction, distributed infrastructure, and backend systems.

### System Layer Diagram: Natural Language to Code Entity Mapping

This diagram bridges the conceptual training steps to the specific code entities responsible for execution.

```mermaid
graph TB
    subgraph "Algorithm Logic (Code Space)"
        GRPO_TRAIN["grpo.grpo_train()<br/>nemo_rl/algorithms/grpo.py"]
        GRPO_SYNC["grpo_sync.grpo_train_sync()<br/>nemo_rl/algorithms/grpo_sync.py"]
        SFT_TRAIN["sft.sft_train()<br/>nemo_rl/algorithms/sft.py"]
        DPO_TRAIN["dpo.dpo_train()<br/>nemo_rl/algorithms/dpo.py"]
        RM_TRAIN["rm.rm_train()<br/>nemo_rl/algorithms/rm.py"]
        DIST_TRAIN["distillation.distillation_train()<br/>nemo_rl/algorithms/distillation.py"]
    end
    
    subgraph "Loss Computation (Code Space)"
        CLIPPED_PG["ClippedPGLossFn<br/>nemo_rl/algorithms/loss/loss_functions.py"]
        NLL["NLLLossFn<br/>nemo_rl/algorithms/loss/loss_functions.py"]
        DPO_LOSS["DPOLossFn<br/>nemo_rl/algorithms/loss/loss_functions.py"]
        PREF_LOSS["PreferenceLossFn<br/>nemo_rl/algorithms/loss/loss_functions.py"]
        DIST_LOSS["DistillationLossFn<br/>nemo_rl/algorithms/loss/loss_functions.py"]
        DRAFT_CE["DraftCrossEntropyLossFn<br/>nemo_rl/algorithms/loss/loss_functions.py"]
    end
    
    subgraph "Advantage Estimation (Code Space)"
        GRPO_ADV["GRPOAdvantageEstimator<br/>nemo_rl/algorithms/advantage_estimator.py"]
        GDPO_ADV["GDPOAdvantageEstimator<br/>nemo_rl/algorithms/advantage_estimator.py"]
        RPLUS_ADV["ReinforcePlusPlusAdvantageEstimator<br/>nemo_rl/algorithms/advantage_estimator.py"]
    end
    
    subgraph "Model Interface (Code Space)"
        POLICY["Policy<br/>nemo_rl/models/policy/lm_policy.py"]
        TQ_POLICY["TQPolicy<br/>nemo_rl/models/policy/tq_policy.py"]
        GEN_INTERFACE["GenerationInterface<br/>nemo_rl/models/generation/interfaces.py"]
    end
    
    GRPO_TRAIN --> CLIPPED_PG
    GRPO_TRAIN --> GRPO_ADV
    GRPO_SYNC --> CLIPPED_PG
    GRPO_SYNC --> TQ_POLICY
    SFT_TRAIN --> NLL
    DPO_TRAIN --> DPO_LOSS
    RM_TRAIN --> PREF_LOSS
    DIST_TRAIN --> DIST_LOSS
    
    GRPO_TRAIN --> POLICY
    GRPO_TRAIN --> GEN_INTERFACE
    SFT_TRAIN --> POLICY
    DPO_TRAIN --> POLICY
    RM_TRAIN --> POLICY
    DIST_TRAIN --> POLICY
```

**Sources:** [nemo_rl/algorithms/grpo.py:1924-1930](), [nemo_rl/algorithms/grpo_sync.py:14-30](), [nemo_rl/algorithms/sft.py:352-360](), [nemo_rl/algorithms/dpo.py:492-500](), [nemo_rl/algorithms/rm.py:336-345](), [nemo_rl/algorithms/distillation.py:672-680](), [nemo_rl/algorithms/advantage_estimator.py:16-33](), [nemo_rl/algorithms/loss/loss_functions.py:49-161]()

---

## Configuration Structure

All training algorithms share a common configuration pattern with algorithm-specific extensions. The root configuration structure typically includes `policy`, `data`, `logger`, `cluster`, and `checkpointing`.

### MasterConfig Mapping

The following diagram shows how high-level configuration sections map to code-level `TypedDict` definitions.

```mermaid
graph LR
    subgraph "Configuration Entities (Code Space)"
        M_CONFIG["MasterConfig<br/>nemo_rl/algorithms/grpo.py:199"]
        P_CONFIG["PolicyConfig<br/>nemo_rl/models/policy/interfaces.py"]
        D_CONFIG["DataConfig<br/>nemo_rl/data/interfaces.py"]
        L_CONFIG["LoggerConfig<br/>nemo_rl/utils/logger.py:101"]
        C_CONFIG["ClusterConfig<br/>nemo_rl/distributed/virtual_cluster.py:68"]
    end
    
    M_CONFIG --> P_CONFIG
    M_CONFIG --> D_CONFIG
    M_CONFIG --> L_CONFIG
    M_CONFIG --> C_CONFIG
    
    subgraph "Algorithm Specifics"
        GRPO_C["GRPOConfig<br/>nemo_rl/algorithms/grpo.py:157"]
        SFT_C["SFTConfig<br/>nemo_rl/algorithms/sft.py:62"]
        DPO_C["DPOConfig<br/>nemo_rl/algorithms/dpo.py:58"]
        ASYNC_GRPO_C["AsyncGRPOConfig<br/>nemo_rl/algorithms/grpo.py:182"]
        RM_C["RMConfig<br/>nemo_rl/algorithms/rm.py:78"]
        DIST_C["DistillationConfig<br/>nemo_rl/algorithms/distillation.py:100"]
    end
    
    M_CONFIG --> GRPO_C
    M_CONFIG --> SFT_C
    M_CONFIG --> DPO_C
    M_CONFIG --> RM_C
    M_CONFIG --> DIST_C
    GRPO_C --> ASYNC_GRPO_C
```

Each algorithm defines its own configuration and state tracking:

| Algorithm | Config Type | SaveState Type | Key Config Parameters |
|-----------|-------------|----------------|----------------------|
| **GRPO** | `GRPOConfig` [nemo_rl/algorithms/grpo.py:157]() | `GRPOSaveState` [nemo_rl/algorithms/grpo.py:215]() | `num_prompts_per_step`, `num_generations_per_prompt`, `use_dynamic_sampling`, `async_grpo` |
| **SFT** | `SFTConfig` [nemo_rl/algorithms/sft.py:80]() | `SFTSaveState` [nemo_rl/algorithms/sft.py:50]() | `max_num_steps`, `val_period`, `val_global_batch_size` |
| **DPO** | `DPOConfig` [nemo_rl/algorithms/dpo.py:77]() | `DPOSaveState` [nemo_rl/algorithms/dpo.py:48]() | `reference_policy_kl_penalty`, `preference_loss_weight`, `sft_loss_weight` |
| **RM** | `RMConfig` [nemo_rl/algorithms/rm.py:78]() | `RMSaveState` [nemo_rl/algorithms/rm.py:49]() | `max_num_steps`, `val_period` |
| **Distillation** | `DistillationConfig` [nemo_rl/algorithms/distillation.py:100]() | `DistillationSaveState` [nemo_rl/algorithms/distillation.py:119]() | `num_prompts_per_step`, `topk_logits_k`, `max_rollout_turns` |

**Sources:** [nemo_rl/algorithms/grpo.py:133-215](), [nemo_rl/algorithms/sft.py:43-84](), [nemo_rl/algorithms/dpo.py:40-90](), [nemo_rl/algorithms/rm.py:41-81](), [nemo_rl/algorithms/distillation.py:72-125]()

---

## Algorithm Overviews

### GRPO (Group Relative Policy Optimization)
GRPO is a reinforcement learning algorithm that computes advantages relative to a group of completions for the same prompt, eliminating the need for a separate value function model. It supports both synchronous and asynchronous training modes. NeMo RL provides a specialized `grpo_train_sync` path for high-throughput `TransferQueue`-mediated execution [nemo_rl/algorithms/grpo_sync.py:14-30]().
For details, see [GRPO (Group Relative Policy Optimization)](#4.1) and [Asynchronous GRPO](#4.2).

### SFT (Supervised Fine-Tuning)
SFT is the standard supervised learning path where the model is trained to minimize negative log-likelihood (NLL) on target assistant responses. It features advanced optimizations like sequence packing and loss masking for efficiency.
For details, see [SFT (Supervised Fine-Tuning)](#4.3).

### DPO (Direct Preference Optimization)
DPO directly optimizes the policy using preference pairs (chosen vs. rejected responses) without training an explicit reward model. It uses a Bradley-Terry model formulation and a reference policy to stabilize training.
For details, see [DPO (Direct Preference Optimization)](#4.4).

### Reward Model Training
This algorithm trains a reward model to score responses based on preference data. It uses the `PreferenceLossFn` to ensure the reward for a "chosen" response is higher than for a "rejected" response [nemo_rl/algorithms/loss/loss_functions.py:758-760]().
For details, see [Reward Model Training](#4.5).

### Distillation
Distillation transfers knowledge from a larger teacher model to a smaller student model. It supports on-policy generation by the student and aligns student logits to teacher logits using KL divergence.
For details, see [Distillation](#4.6).

### DAPO and ProRLv2
DAPO (Decoupled Clip and Dynamic Sampling Policy Optimization) introduces stability techniques like Clip-Higher and Dynamic Sampling to GRPO. ProRLv2 bundles these techniques with Reinforce++ baselines for robust RL training.
For details, see [DAPO and ProRLv2](#4.8).

### PPO and CISPO
PPO (Proximal Policy Optimization) is supported with an actor-critic setup. CISPO (Clipped Importance Sampling Policy Optimization) is a GRPO-family objective that clips IS weights as detached coefficients instead of hard ratio clipping, specifically useful for off-policy stability [nemo_rl/algorithms/loss/loss_functions.py:170-170]().
For details, see [PPO and CISPO](#4.9).

---

## Loss Functions and Advantage Estimation

Training algorithms utilize a suite of modular loss functions and advantage estimators:

- **Loss Functions**: Includes `ClippedPGLossFn` (RL), `NLLLossFn` (SFT), `DPOLossFn` (DPO), `DistillationLossFn`, and `DraftCrossEntropyLossFn` for speculative decoding draft training.
- **Advantage Estimators**: `GRPOAdvantageEstimator`, `GDPOAdvantageEstimator` (for multi-reward), and `ReinforcePlusPlusAdvantageEstimator` are available to compute policy gradients.
- **Importance Sampling**: Supports techniques like Truncated Importance Sampling (TIS), ICE-POP, and `seq-mask-tis` for off-policy stability [nemo_rl/algorithms/loss/loss_functions.py:121-131]().

For details, see [Loss Functions](#4.7).

**Sources:** [nemo_rl/algorithms/loss/loss_functions.py:49-1012](), [nemo_rl/algorithms/advantage_estimator.py:16-191]()

---

# Page: GRPO (Group Relative Policy Optimization)

# GRPO (Group Relative Policy Optimization)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/grpo.md](docs/guides/grpo.md)
- [docs/guides/sft.md](docs/guides/sft.md)
- [examples/configs/grpo_math_1B.yaml](examples/configs/grpo_math_1B.yaml)
- [nemo_rl/algorithms/grpo.py](nemo_rl/algorithms/grpo.py)
- [nemo_rl/algorithms/grpo_sync.py](nemo_rl/algorithms/grpo_sync.py)
- [nemo_rl/data/datasets/preference_datasets/__init__.py](nemo_rl/data/datasets/preference_datasets/__init__.py)
- [nemo_rl/data/datasets/preference_datasets/binary_preference_dataset.py](nemo_rl/data/datasets/preference_datasets/binary_preference_dataset.py)
- [nemo_rl/data/datasets/preference_datasets/helpsteer3.py](nemo_rl/data/datasets/preference_datasets/helpsteer3.py)
- [nemo_rl/data/datasets/preference_datasets/preference_dataset.py](nemo_rl/data/datasets/preference_datasets/preference_dataset.py)
- [nemo_rl/data/datasets/response_datasets/__init__.py](nemo_rl/data/datasets/response_datasets/__init__.py)
- [nemo_rl/data/datasets/response_datasets/gsm8k.py](nemo_rl/data/datasets/response_datasets/gsm8k.py)
- [nemo_rl/data/datasets/response_datasets/numinamath.py](nemo_rl/data/datasets/response_datasets/numinamath.py)
- [nemo_rl/data/datasets/response_datasets/openr1_math.py](nemo_rl/data/datasets/response_datasets/openr1_math.py)
- [nemo_rl/data/datasets/response_datasets/response_dataset.py](nemo_rl/data/datasets/response_datasets/response_dataset.py)
- [nemo_rl/data/datasets/utils.py](nemo_rl/data/datasets/utils.py)
- [tests/functional/dpo.sh](tests/functional/dpo.sh)
- [tests/functional/eval.sh](tests/functional/eval.sh)
- [tests/functional/eval_async.sh](tests/functional/eval_async.sh)
- [tests/functional/grpo.sh](tests/functional/grpo.sh)
- [tests/functional/grpo_megatron.sh](tests/functional/grpo_megatron.sh)
- [tests/functional/grpo_multiturn.sh](tests/functional/grpo_multiturn.sh)
- [tests/functional/grpo_non_colocated.sh](tests/functional/grpo_non_colocated.sh)
- [tests/functional/sft.sh](tests/functional/sft.sh)
- [tests/run_functional_in_docker.sh](tests/run_functional_in_docker.sh)
- [tests/unit/algorithms/test_grpo.py](tests/unit/algorithms/test_grpo.py)
- [tests/unit/data/datasets/test_numinamath_dataset.py](tests/unit/data/datasets/test_numinamath_dataset.py)
- [tests/unit/data/datasets/test_response_dataset.py](tests/unit/data/datasets/test_response_dataset.py)
- [tests/unit/data/datasets/test_response_dataset_registry.py](tests/unit/data/datasets/test_response_dataset_registry.py)
- [tests/unit/reference_configs/grpo_math_1B.yaml](tests/unit/reference_configs/grpo_math_1B.yaml)

</details>



**Purpose and Scope**: This page provides a technical reference for the Group Relative Policy Optimization (GRPO) algorithm implementation in NeMo RL. It details the complete pipeline from configuration and cluster setup to rollout generation, reward calculation, advantage estimation, and policy optimization.

## Overview

GRPO is a policy gradient RL algorithm that eliminates the need for a separate value function (critic) by using group-relative advantage estimation. NeMo RL's implementation supports single-turn and multi-turn rollouts, multiple task environments, dynamic sampling, and asynchronous training modes.

**Key Features**:
- **Group-relative advantage estimation**: Computes advantages using a leave-one-out baseline or group mean [nemo_rl/algorithms/advantage_estimator.py:31-33]().
- **Flexible Loss**: Clipped policy gradient loss with KL regularization and support for token-level or sequence-level aggregation [nemo_rl/algorithms/loss/interfaces.py:37-39]().
- **Dynamic Sampling**: Filters prompts with zero reward variance to focus on informative samples [nemo_rl/algorithms/grpo.py:181-183]().
- **Asynchronous Mode**: Decouples generation from training via a replay buffer to maximize GPU utilization [nemo_rl/algorithms/grpo.py:133-144]().
- **Multi-backend support**: Integration with vLLM, SGLang, and Megatron backends for generation [nemo_rl/algorithms/grpo.py:86-90]().

**Sources**: [nemo_rl/algorithms/grpo.py:1-198](), [nemo_rl/algorithms/advantage_estimator.py:1-40]()

## Configuration Architecture

The GRPO configuration is defined through a hierarchical structure, typically loaded from YAML files and validated using `TypedDict` and Pydantic models.

```mermaid
graph TB
    MasterConfig["MasterConfig (TypedDict)"]
    
    MasterConfig --> PolicyConfig["policy: PolicyConfig"]
    MasterConfig --> LossFnConfig["loss_fn: ClippedPGLossConfig"]
    MasterConfig --> GRPOConfig["grpo: GRPOConfig"]
    MasterConfig --> DataConfig["data: DataConfig"]
    MasterConfig --> LoggerConfig["logger: LoggerConfig"]
    
    GRPOConfig --> NumPrompts["num_prompts_per_step: int"]
    GRPOConfig --> NumGens["num_generations_per_prompt: int"]
    GRPOConfig --> DynSampling["use_dynamic_sampling: bool"]
    GRPOConfig --> AsyncGRPO["async_grpo: AsyncGRPOConfig"]
    GRPOConfig --> AdvEstimator["adv_estimator: AdvEstimatorConfig"]
    
    LossFnConfig --> KLPenalty["reference_policy_kl_penalty: float"]
    LossFnConfig --> RatioClip["ratio_clip_min/max: float"]
    LossFnConfig --> TokenLevel["token_level_loss: bool"]
```

**Sources**: [nemo_rl/algorithms/grpo.py:157-198](), [examples/configs/grpo_math_1B.yaml:2-87]()

## System Setup Flow

The `setup()` function in `nemo_rl/algorithms/grpo.py` initializes all components, including the Ray virtual cluster, policies, and generation backends.

```mermaid
sequenceDiagram
    participant Main as "run_grpo.py"
    participant Setup as "grpo.setup()"
    participant Cluster as "RayVirtualCluster"
    participant Policy as "Policy (DTensor/Megatron)"
    participant Gen as "Generation Backend (vLLM/SGLang)"
    
    Main->>Setup: "Initialize with MasterConfig"
    Setup->>Cluster: "RayVirtualCluster.from_config()"
    Setup->>Gen: "Initialize GenerationInterface"
    Note over Gen: "Allocates KV cache memory"
    Setup->>Policy: "Initialize PolicyInterface"
    Note over Policy: "Loads weights & optimizer"
    
    alt "Non-colocated mode"
        Setup->>Policy: "init_collective()"
        Setup->>Gen: "init_collective()"
    end
    
    Setup->>Policy: "prepare_refit_info()"
    Setup-->>Main: "Return components"
```

**Sources**: [nemo_rl/algorithms/grpo.py:211-749](), [nemo_rl/distributed/virtual_cluster.py:63-72]()

## Training Loop and Data Flow

The core training loop is implemented in `grpo_train()`. It follows a cycle of generation, reward computation, advantage estimation, and gradient updates.

### Training Loop Architecture

```mermaid
graph TB
    BatchLoop["Batch Loop (DataLoader)"]
    
    BatchLoop --> Rollout["run_multi_turn_rollout()"]
    Rollout --> Gen["policy_generation.generate()"]
    Gen --> Env["Environment.step()"]
    Env --> Rewards["calculate_rewards()"]
    
    Rewards --> RewardShaping["apply_reward_shaping()"]
    RewardShaping --> AdvEst["AdvantageEstimator"]
    
    AdvEst --> DynSampling{"use_dynamic_sampling?"}
    DynSampling -->|Yes| Filter["dynamic_sampling() filtering"]
    DynSampling -->|No| TrainStep
    
    Filter --> TrainStep["policy.train_step()"]
    TrainStep --> LossFn["ClippedPGLossFn"]
    
    LossFn --> WeightSync["refit_policy_generation()"]
    WeightSync --> BatchLoop
```

**Sources**: [nemo_rl/algorithms/grpo.py:891-1442](), [nemo_rl/experience/rollouts.py:42-55]()

### Advantage Estimation

GRPO uses group-relative rewards to compute advantages without a critic model. This is handled by specialized estimator classes.

| Estimator | Class | Logic |
|-----------|-------|-------|
| **GRPO** | `GRPOAdvantageEstimator` | $A_i = \frac{r_i - \text{mean}(G)}{\text{std}(G) + \epsilon}$ where $G$ is the group of generations for a prompt [nemo_rl/algorithms/advantage_estimator.py:33](). |
| **Reinforce++** | `ReinforcePlusPlusAdvantageEstimator` | Uses a baseline subtraction (mean) and optional normalization [nemo_rl/algorithms/advantage_estimator.py:34](). |
| **GDPO** | `GDPOAdvantageEstimator` | Supports multi-reward settings with decoupled components [nemo_rl/algorithms/advantage_estimator.py:32](). |

**Sources**: [nemo_rl/algorithms/advantage_estimator.py:31-35](), [nemo_rl/algorithms/utils.py:86-180]()

## Loss Computation

The `ClippedPGLossFn` computes the policy gradient loss with KL regularization. It supports various KL approximation types (k1, k2, k3) and importance sampling corrections.

### Code-Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        PGLoss["Clipped Policy Gradient"]
        KL["KL Regularization"]
        IS["Importance Sampling"]
    end

    subgraph "Code Entity Space"
        ClippedPGLossFn["nemo_rl/algorithms/loss/loss_functions.py:<br/>ClippedPGLossFn"]
        KLType["reference_policy_kl_type (k1, k2, k3)"]
        TIS["use_importance_sampling_correction"]
    end

    PGLoss --- ClippedPGLossFn
    KL --- KLType
    IS --- TIS
```

**Sources**: [nemo_rl/algorithms/loss/loss_functions.py:19-42](), [examples/configs/grpo_math_1B.yaml:55-87]()

### Multi-turn Rollouts

For complex tasks, GRPO supports multi-turn trajectories where the model interacts with an environment multiple times.

- **Turn Loop**: Trajectories are collected turn-by-turn until termination or `max_rollout_turns` is reached [nemo_rl/algorithms/grpo.py:162]().
- **State Management**: The `message_log` in `DatumSpec` maintains history across turns [nemo_rl/data/interfaces.py:48]().
- **Termination**: Environments return `terminated=True` to end a trajectory early [nemo_rl/environments/interfaces.py:53]().

**Sources**: [nemo_rl/experience/rollouts.py:84-85](), [nemo_rl/algorithms/grpo.py:1050-1090]()

## Weight Synchronization (Refit)

Weights are synchronized from the training policy to the generation backend to ensure rollouts use the latest model.

```mermaid
graph TD
    TrainPolicy["DTensorPolicyWorker /<br/>MegatronPolicyWorker"]
    GenBackend["VllmGeneration /<br/>SGLangGeneration"]
    
    TrainPolicy -->|"1. Collect Weights"| RefitInfo["prepare_refit_info()"]
    RefitInfo -->|"2. Transfer"| RefitCall["refit_policy_generation()"]
    RefitCall -->|"3. Update"| GenBackend
    
    subgraph "Communication Modes"
        IPC["ZMQ (Colocated)"]
        NCCL["NCCL (Non-colocated)"]
    end
```

**Sources**: [nemo_rl/algorithms/grpo.py:91-97](), [nemo_rl/models/generation/vllm.py:90]()

## Reward Shaping and Scaling

Raw environment rewards can be post-processed before advantage calculation to stabilize training.

1.  **Scaling**: Linear mapping from a source range to a target range via `RewardScalingConfig` [nemo_rl/algorithms/grpo.py:115-131]().
2.  **Shaping**: 
    -   **Length Penalty**: Penalizes excessively long responses via `EffortLevelsConfig` [nemo_rl/experience/rollouts.py:129-154]().
    -   **Overlong Filtering**: Discards sequences that hit the maximum length without an EOS token [nemo_rl/algorithms/grpo.py:180]().
    -   **Custom Penalties**: Advantage penalties for malformed thinking tags or invalid tool calls [nemo_rl/algorithms/grpo.py:43-46]().

**Sources**: [nemo_rl/algorithms/reward_functions.py:42-45](), [examples/configs/grpo_math_1B.yaml:22-46]()

## Data Handling

GRPO training in NeMo RL supports various dataset types and configurations, allowing for flexible data input.

### Dataset Structure

GRPO datasets are expected to conform to the HuggingFace chat format. Each example should contain a `messages` field (a list of dictionaries with `role` and `content`) and a `task_name` identifier.

```python
{
  "messages": [
    {"role": "user", "content": "What is 2+2?"},
    {"role": "assistant", "content": "4"}
  ],
  "task_name": "math"
}
```

**Sources**: [docs/guides/grpo.md:40-47]()

### Dataset Loading

Datasets can be loaded from built-in registries, local JSONL files, or Hugging Face datasets. The `load_response_dataset` function handles this logic.

```mermaid
graph TD
    Start["load_response_dataset(data_config)"]
    
    data_config_in["data_config (ResponseDatasetConfig)"]
    
    Start --> CheckRegistry{"dataset_name in DATASET_REGISTRY?"}
    CheckRegistry -- Yes --> BuiltInClass["Use Built-in Class"]
    CheckRegistry -- No --> CheckDottedPath{"'.' in dataset_name?"}
    
    CheckDottedPath -- Yes --> ResolveExternal["resolve_external_dataset_class()"]
    ResolveExternal --> ExternalClass["Dynamically Import Class"]
    
    CheckDottedPath -- No --> Error["Raise ValueError: Unsupported dataset_name"]
    
    BuiltInClass --> Instantiate["dataset_class(**data_config)"]
    ExternalClass --> Instantiate
    
    Instantiate --> SetTaskSpec["dataset.set_task_spec(data_config)"]
    SetTaskSpec --> SetProcessor["dataset.set_processor()"]
    SetProcessor --> End["Return Dataset Object"]
```

**Sources**: [nemo_rl/data/datasets/response_datasets/__init__.py:98-140](), [nemo_rl/data/datasets/utils.py:147-181]()

### Supported Datasets

NeMo RL includes a `DATASET_REGISTRY` [nemo_rl/data/datasets/response_datasets/__init__.py:61]() with several built-in datasets, such as:
- `AIME2024`, `AIME2025`, `AIME2026` [nemo_rl/data/datasets/response_datasets/__init__.py:67-69]()
- `OpenMathInstruct-2` [nemo_rl/data/datasets/response_datasets/__init__.py:83]()
- `GSM8K` [nemo_rl/data/datasets/response_datasets/__init__.py:76]()
- `ResponseDataset` for local JSONL or Hugging Face datasets [nemo_rl/data/datasets/response_datasets/__init__.py:94]()

Users can also provide custom dataset classes by specifying a fully qualified dotted import path in the configuration [docs/guides/grpo.md:127-143]().

**Sources**: [nemo_rl/data/datasets/response_datasets/__init__.py:61-95](), [docs/guides/grpo.md:127-143]()

## Summary of Key Files
- `nemo_rl/algorithms/grpo.py`: Core algorithm logic, configuration schemas, and training loop [nemo_rl/algorithms/grpo.py:1]().
- `nemo_rl/algorithms/advantage_estimator.py`: Implementations for GRPO, GDPO, and Reinforce++ advantage calculation [nemo_rl/algorithms/advantage_estimator.py:1]().
- `nemo_rl/algorithms/loss/loss_functions.py`: Clipped policy gradient and KL loss implementations [nemo_rl/algorithms/loss/loss_functions.py:1]().
- `nemo_rl/experience/rollouts.py`: Trajectory collection logic and reward shaping utilities [nemo_rl/experience/rollouts.py:1]().
- `nemo_rl/data/datasets/response_datasets/__init__.py`: Registry and loading logic for response datasets [nemo_rl/data/datasets/response_datasets/__init__.py:1]().
- `examples/configs/grpo_math_1B.yaml`: Reference configuration for GRPO training on math tasks [examples/configs/grpo_math_1B.yaml:1]().

---

# Page: Asynchronous GRPO

# Asynchronous GRPO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/async-grpo.md](docs/guides/async-grpo.md)
- [examples/configs/grpo_math_1B.yaml](examples/configs/grpo_math_1B.yaml)
- [nemo_rl/algorithms/async_utils/__init__.py](nemo_rl/algorithms/async_utils/__init__.py)
- [nemo_rl/algorithms/async_utils/interfaces.py](nemo_rl/algorithms/async_utils/interfaces.py)
- [nemo_rl/algorithms/async_utils/replay_buffer.py](nemo_rl/algorithms/async_utils/replay_buffer.py)
- [nemo_rl/algorithms/async_utils/staleness_sampler.py](nemo_rl/algorithms/async_utils/staleness_sampler.py)
- [nemo_rl/algorithms/async_utils/trajectory_collector.py](nemo_rl/algorithms/async_utils/trajectory_collector.py)
- [nemo_rl/algorithms/grpo.py](nemo_rl/algorithms/grpo.py)
- [nemo_rl/algorithms/grpo_sync.py](nemo_rl/algorithms/grpo_sync.py)
- [nemo_rl/algorithms/single_controller.py](nemo_rl/algorithms/single_controller.py)
- [nemo_rl/experience/sync_rollout_actor.py](nemo_rl/experience/sync_rollout_actor.py)
- [tests/unit/algorithms/test_async_utils.py](tests/unit/algorithms/test_async_utils.py)
- [tests/unit/algorithms/test_grpo.py](tests/unit/algorithms/test_grpo.py)
- [tests/unit/algorithms/test_grpo_router_replay_async.py](tests/unit/algorithms/test_grpo_router_replay_async.py)
- [tests/unit/experience/test_rollout_manager.py](tests/unit/experience/test_rollout_manager.py)
- [tests/unit/reference_configs/grpo_math_1B.yaml](tests/unit/reference_configs/grpo_math_1B.yaml)
- [tests/unit/single_controller/test_rollout_pump.py](tests/unit/single_controller/test_rollout_pump.py)
- [tests/unit/single_controller/test_sampler_interface.py](tests/unit/single_controller/test_sampler_interface.py)
- [tests/unit/single_controller/test_single_controller.py](tests/unit/single_controller/test_single_controller.py)
- [tests/unit/single_controller/test_train_pump.py](tests/unit/single_controller/test_train_pump.py)
- [tests/unit/test_config_validation.py](tests/unit/test_config_validation.py)

</details>



## Purpose and Scope

Asynchronous GRPO is a variant of the Group Relative Policy Optimization algorithm that decouples trajectory generation from policy training, enabling concurrent execution to improve GPU utilization and training throughput. This page covers the asynchronous training mode implementation, including trajectory versioning, replay buffer mechanics, and background collection infrastructure.

For the standard synchronous GRPO algorithm, see **GRPO (Group Relative Policy Optimization)**. For weight synchronization mechanics used by both modes, see **Weight Synchronization (Refit)**.

## Overview

In synchronous GRPO, the training loop alternates between two phases: (1) generating trajectories using the current policy, and (2) training on those trajectories. This serialization leaves GPUs idle during each phase. Asynchronous GRPO addresses this by running trajectory generation and training concurrently on separate GPU resources, with a replay buffer managing the asynchronous interaction between them.

The key innovation is **trajectory versioning**: each trajectory is tagged with the policy version used to generate it (`generation_version`) and the version to train toward (`target_version`). The loss function uses importance sampling correction to account for the version mismatch, enabling off-policy training while maintaining convergence guarantees.

Sources: [nemo_rl/algorithms/grpo.py:133-145](), [docs/guides/async-grpo.md:1-10]()

## Architecture

### System Components

The async GRPO implementation consists of three Ray actors and one coordinator. In the `data_plane.enabled=true` configuration, the `SingleControllerActor` orchestrates the training loop, managing the `TQReplayBuffer` and coordinating with `GenerationWorkerActor` for rollouts and `TQPolicy` for training.

```mermaid
graph TB
    subgraph "Main Process (SingleControllerActor)"
        SC["SingleControllerActor<br/>@ray.remote<br/>nemo_rl/algorithms/single_controller.py:75"]
    end
    
    subgraph "Ray Actors"
        GEN_WORKER["GenerationWorkerActor<br/>(vLLM/SGLang)<br/>Rollout Generation"]
        TQ_POLICY["TQPolicy<br/>Training Policy"]
        TQ_BUFFER["TQReplayBuffer<br/>nemo_rl/algorithms/async_utils/replay_buffer.py:25<br/>Trajectory storage"]
    end
    
    subgraph "Data Flow"
        DATALOADER["StatefulDataLoader<br/>Prompt batches"]
        DATA_PLANE["DataPlaneClient<br/>nemo_rl/data_plane/interfaces.py:20"]
    end
    
    SC -->|"_rollout_pump()"| DATALOADER
    SC -->|"_rollout_pump() -> generate_and_push()"| GEN_WORKER
    GEN_WORKER -->|"put_samples()"| DATA_PLANE
    
    SC -->|"_train_pump() -> claim_meta()"| TQ_BUFFER
    SC -->|"_train_pump() -> get_samples()"| DATA_PLANE
    SC -->|"_train_pump() -> train_microbatches()"| TQ_POLICY
    TQ_POLICY -->|"get_samples()"| DATA_PLANE
    
    SC -->|"_sync_weights()"| GEN_WORKER
    SC -->|"_sync_weights()"| TQ_POLICY
    
    TQ_BUFFER -->|"evict/select"| DATA_PLANE
```

Sources: [nemo_rl/algorithms/grpo.py:1416-1768](), [nemo_rl/algorithms/async_utils/trajectory_collector.py:36-172](), [nemo_rl/algorithms/async_utils/replay_buffer.py:25-174](), [nemo_rl/algorithms/single_controller.py:75-76]()

### Code Entity Mapping

```mermaid
graph LR
    subgraph "Configuration Space"
        CONFIG["AsyncGRPOConfig<br/>nemo_rl/algorithms/grpo.py:182"]
    end
    
    subgraph "Training Loop"
        ASYNC_TRAIN["async_grpo_train()<br/>nemo_rl/algorithms/grpo.py:1416"]
        SYNC_TRAIN["grpo_train_sync()<br/>nemo_rl/algorithms/grpo_sync.py:122"]
        SINGLE_CONTROLLER["SingleControllerActor<br/>nemo_rl/algorithms/single_controller.py:75"]
    end
    
    subgraph "Ray Actors"
        RB["ReplayBufferImpl<br/>nemo_rl/algorithms/async_utils/replay_buffer.py:25"]
        ATC["AsyncTrajectoryCollector<br/>nemo_rl/algorithms/async_utils/trajectory_collector.py:60"]
        TQ_RB["TQReplayBuffer<br/>nemo_rl/algorithms/async_utils/replay_buffer.py:322"]
    end
    
    subgraph "Helper Functions"
        SHOULD_USE["_should_use_async_rollouts()<br/>nemo_rl/algorithms/grpo.py:1086"]
        CREATE_BUFFER["_create_replay_buffer()<br/>nemo_rl/algorithms/grpo.py:1116"]
        CREATE_COLLECTOR["_create_async_trajectory_collector()<br/>nemo_rl/algorithms/grpo.py:1125"]
    end
    
    CONFIG --> SHOULD_USE
    SHOULD_USE -->|"True (legacy path)"| ASYNC_TRAIN
    SHOULD_USE -->|"False (legacy path)"| SYNC_TRAIN
    
    ASYNC_TRAIN -->|"creates"| RB
    ASYNC_TRAIN -->|"creates"| ATC
    
    CREATE_BUFFER -.->|"instantiates"| RB
    CREATE_COLLECTOR -.->|"instantiates"| ATC

    CONFIG -->|"data_plane.enabled=true"| SINGLE_CONTROLLER
    SINGLE_CONTROLLER -->|"uses"| TQ_RB
```

Sources: [nemo_rl/algorithms/grpo.py:133-145](), [nemo_rl/algorithms/grpo.py:1086-1146](), [nemo_rl/algorithms/async_utils/trajectory_collector.py:60-61](), [nemo_rl/algorithms/async_utils/replay_buffer.py:25-42](), [nemo_rl/algorithms/async_utils/replay_buffer.py:322-323](), [nemo_rl/algorithms/single_controller.py:75-76]()

## Configuration

### Enabling Async GRPO

Async GRPO requires specific configuration settings across multiple sections:

| Configuration Section | Required Setting | Purpose |
|----------------------|------------------|---------|
| `grpo.async_grpo.enabled` | `true` | Activates async mode |
| `policy.generation.vllm_cfg.async_engine` | `true` | Enables vLLM async engine |
| `policy.generation.colocated.enabled` | `false` | Dedicates separate GPUs for generation |
| `loss_fn.use_importance_sampling_correction` | `true` | Corrects for off-policy sampling |

Sources: [docs/guides/async-grpo.md:8-46](), [nemo_rl/algorithms/grpo.py:133-145]()

### Configuration Parameters

The `AsyncGRPOConfig` [nemo_rl/algorithms/grpo.py:182-190]() defines the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `enabled` | `bool` | Master switch for async mode. |
| `max_trajectory_age_steps` | `int` | Maximum age in training steps for trajectories in replay buffer. Trajectories older than this are excluded during sampling; buffer sizing also scales with this value. |
| `max_generation_failures` | `int` | Generation-worker failures tolerated before the `AsyncTrajectoryCollector` aborts the run. A successful batch worker resets the count. `0` (default) means fail on the first worker exception. |
| `in_flight_weight_updates` | `bool` | If `true`, enables faster weight synchronization by allowing the trainer to update weights without waiting for pending generations to complete. |
| `recompute_kv_cache_after_weight_updates` | `bool` | If `true`, invalidates the KV cache in the generation backend after weight updates. |

Sources: [nemo_rl/algorithms/grpo.py:182-190](), [examples/configs/grpo_math_1B.yaml:56-66]()

## Key Components

### ReplayBuffer

The `ReplayBufferImpl` [nemo_rl/algorithms/async_utils/replay_buffer.py:25]() manages trajectory storage with version tracking:

```mermaid
graph TB
    subgraph "ReplayBuffer State"
        TRAJECTORIES["trajectories: list[dict]<br/>nemo_rl/algorithms/async_utils/replay_buffer.py:36"]
        GEN_VERSIONS["trajectory_versions: list[int]<br/>nemo_rl/algorithms/async_utils/replay_buffer.py:38"]
        TARGET_VERSIONS["target_weight_versions: list[int]<br/>nemo_rl/algorithms/async_utils/replay_buffer.py:39"]
        WATERMARK["last_target_weight_already_generated: int<br/>nemo_rl/algorithms/async_utils/replay_buffer.py:41"]
    end
    
    subgraph "ReplayBuffer Methods"
        ADD["add(trajectory, gen_v, target_v)<br/>nemo_rl/algorithms/async_utils/replay_buffer.py:44"]
        SAMPLE["sample(num_prompts, current_v, max_age)<br/>nemo_rl/algorithms/async_utils/replay_buffer.py:97"]
        NEEDED["get_trajectories_needed(target, num, max_age)<br/>nemo_rl/algorithms/async_utils/replay_buffer.py:214"]
        LOAD_STATE["load_state_dict(state, ...)<br/>nemo_rl/algorithms/async_utils/replay_buffer.py:252"]
    end
    
    ADD -->|"appends to"| TRAJECTORIES
    ADD -->|"updates"| GEN_VERSIONS
    ADD -->|"updates"| TARGET_VERSIONS
    
    SAMPLE -->|"evicts old via"| GEN_VERSIONS
    SAMPLE -->|"filters by"| TARGET_VERSIONS
    SAMPLE -->|"reads from"| TRAJECTORIES

    LOAD_STATE -->|"restores and cleans"| TRAJECTORIES
    LOAD_STATE -->|"restores and cleans"| GEN_VERSIONS
    LOAD_STATE -->|"restores and cleans"| TARGET_VERSIONS
    LOAD_STATE -->|"resets"| WATERMARK
```

**Implementation details:**
- **FIFO Eviction**: When `max_size` is reached, older trajectories are popped [nemo_rl/algorithms/async_utils/replay_buffer.py:58-59]().
- **Age Filtering**: Trajectories older than `max_age_steps` are evicted during sampling [nemo_rl/algorithms/async_utils/replay_buffer.py:133-143]().
- **Stalling**: If insufficient trajectories for the current `target_weight_version` are available, `sample()` returns `None` to stall the training loop [nemo_rl/algorithms/async_utils/replay_buffer.py:160-164]().
- **Checkpointing**: The `save_to_path()` method serializes the buffer state, including trajectories and versioning metadata, to a file [nemo_rl/algorithms/async_utils/replay_buffer.py:230-245]().
- **Restoration**: `load_state_dict()` restores the buffer state, performing cleanup like dropping past targets and stale trajectories [nemo_rl/algorithms/async_utils/replay_buffer.py:252-321]().

Sources: [nemo_rl/algorithms/async_utils/replay_buffer.py:25-321]()

### AsyncTrajectoryCollector

The `AsyncTrajectoryCollector` Ray actor [nemo_rl/algorithms/async_utils/trajectory_collector.py:60]() runs background trajectory generation:

```mermaid
graph TB
    subgraph "Collector State"
        RUNNING["running: bool<br/>nemo_rl/algorithms/async_utils/trajectory_collector.py:99"]
        WEIGHT_V["current_weight_version: int<br/>nemo_rl/algorithms/async_utils/trajectory_collector.py:113"]
        SEMA["_pg_lock: threading.Lock<br/>nemo_rl/algorithms/async_utils/trajectory_collector.py:104"]
        GENERATING_TARGETS["_generating_targets: set[int]<br/>nemo_rl/algorithms/async_utils/trajectory_collector.py:131"]
    end
    
    subgraph "Generation Loop"
        LOOP["_generation_loop()<br/>nemo_rl/algorithms/async_utils/trajectory_collector.py:288"]
        SPAWN["_spawn_worker(target_v)<br/>nemo_rl/algorithms/async_utils/trajectory_collector.py:207"]
        GENERATE["run_async_multi_turn_rollout_groups()<br/>nemo_rl/algorithms/async_utils/trajectory_collector.py:42"]
    end
    
    LOOP -->|"checks targets via"| _calculate_target_weights
    LOOP --> SPAWN
    SPAWN -->|"acquires"| SEMA
    SPAWN --> GENERATE
    GENERATE -->|"adds to"| ReplayBuffer
```

**Key responsibilities:**
1. **Target Calculation**: Determines which training steps can be targeted based on current weight version and `max_trajectory_age_steps` [nemo_rl/algorithms/async_utils/trajectory_collector.py:146-162]().
2. **Gap-Filling**: After checkpoint restore, it queries the buffer for missing trajectories to complete partially filled target batches [nemo_rl/algorithms/async_utils/replay_collector.py:270-274]().
3. **In-flight Control**: Limits parallel generation requests using a thread lock (`_pg_lock`) to prevent overwhelming the generation backend [nemo_rl/algorithms/async_utils/trajectory_collector.py:104]().
4. **Weight Updates**: The `set_weight_version()` method updates the collector's `current_weight_version` and signals the generation loop to potentially target new steps [nemo_rl/algorithms/async_utils/trajectory_collector.py:174-180]().
5. **Failure Handling**: Tracks `max_generation_failures` and aborts if too many consecutive generation worker failures occur [nemo_rl/algorithms/async_utils/trajectory_collector.py:138-144]().

Sources: [nemo_rl/algorithms/async_utils/trajectory_collector.py:36-356]()

## Training Loop

### Async GRPO Training Flow

The `async_grpo_train()` function [nemo_rl/algorithms/grpo.py:1416]() orchestrates the process:

1. **Initialization**: Creates `ReplayBuffer` and `AsyncTrajectoryCollector` actors [nemo_rl/algorithms/grpo.py:1463-1481]().
2. **Buffer Fill Wait**: The training loop waits until the replay buffer has enough trajectories to form a complete batch for the current training step [nemo_rl/algorithms/grpo.py:1618-1623]().
3. **Sampling**: Samples a batch of trajectories from the buffer, filtering by `max_trajectory_age_steps` [nemo_rl/algorithms/grpo.py:1625-1630]().
4. **Training**: Executes the standard policy gradient update on the sampled batch using `policy.train()` [nemo_rl/algorithms/grpo.py:1673-1702]().
5. **Weight Sync**: Notifies the collector of new weight versions via `collector.set_weight_version.remote()` and triggers generation backend refits using `refit_policy_generation()` [nemo_rl/algorithms/grpo.py:1704-1738]().
6. **KV Cache Invalidation**: If `recompute_kv_cache_after_weight_updates` is enabled, the generation backend's KV cache is invalidated after weight updates [nemo_rl/algorithms/grpo.py:1729-1731]().

Sources: [nemo_rl/algorithms/grpo.py:1416-1768]()

### Checkpointing and Restore

Async GRPO checkpoints the replay buffer state (`replay_buffer.pt`) to prevent losing in-progress trajectories [docs/guides/async-grpo.md:154-160](). The `_save_async_replay_buffer_checkpoint()` function [nemo_rl/algorithms/grpo.py:152-164]() is responsible for saving the buffer state.

- **Restore Behavior**:
  - On resume, the `ReplayBufferImpl.load_state_dict()` method is called [nemo_rl/algorithms/async_utils/replay_buffer.py:252]().
  - Past targets (trajectories whose `target_weight_version` is earlier than the resume step) are dropped [nemo_rl/algorithms/async_utils/replay_buffer.py:270]().
  - Stale trajectories (older than `max_trajectory_age_steps`) are evicted [nemo_rl/algorithms/async_utils/replay_buffer.py:283-290]().
  - The collector performs **gap-filling** to complete partially buffered target batches by resetting `last_target_weight_already_generated` and re-evaluating targets from the resume step onward [nemo_rl/algorithms/async_utils/replay_buffer.py:292-300](), [docs/guides/async-grpo.md:171-174]().
  - If the restored buffer size exceeds `max_size`, it is truncated, prioritizing entries closest to the resume step [nemo_rl/algorithms/async_utils/replay_buffer.py:302-310]().

Sources: [nemo_rl/algorithms/async_utils/replay_buffer.py:252-321](), [docs/guides/async-grpo.md:154-178](), [nemo_rl/algorithms/grpo.py:152-164]()

## Performance Features

### In-Flight Weight Updates

If `in_flight_weight_updates` is enabled in `AsyncGRPOConfig` [nemo_rl/algorithms/grpo.py:187](), the trainer triggers weight synchronization immediately after the training step finishes, without waiting for the collector to finish its current generation round [nemo_rl/algorithms/grpo.py:1706-1718](). This minimizes training idle time and improves throughput.

### Importance Sampling Correction

Because trajectories in the buffer may have been generated by a policy version slightly older than the current training version (up to `max_trajectory_age_steps` old), the `ClippedPGLossFn` [nemo_rl/algorithms/loss/loss_functions.py:119-121]() must use importance sampling. This is enabled by setting `loss_fn.use_importance_sampling_correction: true` [examples/configs/grpo_math_1B.yaml:99]().

The importance sampling ratio is computed as:
`ratio = exp(current_logprobs - generation_logprobs)` [nemo_rl/algorithms/loss/loss_functions.py:244-245]().

Sources: [nemo_rl/algorithms/grpo.py:133-145](), [nemo_rl/algorithms/loss/loss_functions.py:161-260](), [examples/configs/grpo_math_1B.yaml:99]()

### Throughput vs. Staleness

| Parameter | Impact on Throughput | Impact on Convergence |
|-----------|----------------------|-----------------------|
| `max_trajectory_age_steps` | Higher values increase throughput by allowing more reuse of older data. | Higher values increase staleness, potentially slowing convergence. |
| `num_prompts_per_step` | Larger batches improve GPU utilization but require more buffer memory. | Affects gradient stability. |

Sources: [docs/guides/async-grpo.md:181-189]()

---

# Page: SFT (Supervised Fine-Tuning)

# SFT (Supervised Fine-Tuning)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/grpo.md](docs/guides/grpo.md)
- [docs/guides/sft.md](docs/guides/sft.md)
- [examples/configs/distillation_math.yaml](examples/configs/distillation_math.yaml)
- [examples/configs/distillation_math_megatron.yaml](examples/configs/distillation_math_megatron.yaml)
- [examples/configs/dpo.yaml](examples/configs/dpo.yaml)
- [examples/configs/grpo_math_1B_megatron.yaml](examples/configs/grpo_math_1B_megatron.yaml)
- [examples/configs/rm.yaml](examples/configs/rm.yaml)
- [examples/configs/sft.yaml](examples/configs/sft.yaml)
- [examples/configs/sft_openmathinstruct2_megatron.yaml](examples/configs/sft_openmathinstruct2_megatron.yaml)
- [examples/configs/vlm_grpo_3B.yaml](examples/configs/vlm_grpo_3B.yaml)
- [examples/configs/vlm_grpo_3B_megatron.yaml](examples/configs/vlm_grpo_3B_megatron.yaml)
- [nemo_rl/algorithms/distillation.py](nemo_rl/algorithms/distillation.py)
- [nemo_rl/algorithms/dpo.py](nemo_rl/algorithms/dpo.py)
- [nemo_rl/algorithms/rm.py](nemo_rl/algorithms/rm.py)
- [nemo_rl/algorithms/sft.py](nemo_rl/algorithms/sft.py)
- [nemo_rl/data/datasets/preference_datasets/__init__.py](nemo_rl/data/datasets/preference_datasets/__init__.py)
- [nemo_rl/data/datasets/preference_datasets/binary_preference_dataset.py](nemo_rl/data/datasets/preference_datasets/binary_preference_dataset.py)
- [nemo_rl/data/datasets/preference_datasets/helpsteer3.py](nemo_rl/data/datasets/preference_datasets/helpsteer3.py)
- [nemo_rl/data/datasets/preference_datasets/preference_dataset.py](nemo_rl/data/datasets/preference_datasets/preference_dataset.py)
- [nemo_rl/data/datasets/response_datasets/__init__.py](nemo_rl/data/datasets/response_datasets/__init__.py)
- [nemo_rl/data/datasets/response_datasets/gsm8k.py](nemo_rl/data/datasets/response_datasets/gsm8k.py)
- [nemo_rl/data/datasets/response_datasets/numinamath.py](nemo_rl/data/datasets/response_datasets/numinamath.py)
- [nemo_rl/data/datasets/response_datasets/openr1_math.py](nemo_rl/data/datasets/response_datasets/openr1_math.py)
- [nemo_rl/data/datasets/response_datasets/response_dataset.py](nemo_rl/data/datasets/response_datasets/response_dataset.py)
- [nemo_rl/data/datasets/utils.py](nemo_rl/data/datasets/utils.py)
- [nemo_rl/utils/checkpoint.py](nemo_rl/utils/checkpoint.py)
- [tests/unit/algorithms/test_distillation.py](tests/unit/algorithms/test_distillation.py)
- [tests/unit/algorithms/test_dpo.py](tests/unit/algorithms/test_dpo.py)
- [tests/unit/algorithms/test_rm.py](tests/unit/algorithms/test_rm.py)
- [tests/unit/algorithms/test_sft.py](tests/unit/algorithms/test_sft.py)
- [tests/unit/data/datasets/test_numinamath_dataset.py](tests/unit/data/datasets/test_numinamath_dataset.py)
- [tests/unit/data/datasets/test_response_dataset.py](tests/unit/data/datasets/test_response_dataset.py)
- [tests/unit/data/datasets/test_response_dataset_registry.py](tests/unit/data/datasets/test_response_dataset_registry.py)
- [tests/unit/utils/test_checkpoint.py](tests/unit/utils/test_checkpoint.py)

</details>



SFT (Supervised Fine-Tuning) provides standard supervised learning capabilities for fine-tuning large language models on text completion tasks. This algorithm trains models to predict the next token given a prompt using negative log likelihood loss, making it ideal for instruction following, dialogue, and other sequence-to-sequence tasks.

For reinforcement learning-based training, see [GRPO (Group Relative Policy Optimization)](./4.1_GRPO_(Group_Relative_Policy_Optimization).md). For preference-based alignment, see [DPO (Direct Preference Optimization)](./4.4_DPO_(Direct_Preference_Optimization).md).

## Algorithm Overview

SFT implements classical supervised fine-tuning where the model learns to minimize the negative log likelihood of target sequences. The algorithm trains only on "assistant" role messages while masking losses on "user" and "system" messages, enabling effective instruction-following training.

```mermaid
graph TB
    subgraph "SFT Training Pipeline"
        INPUT["`**Training Data**
        message_log with roles
        loss_multiplier weights`"]
        
        MASK["`**Loss Masking**
        add_loss_mask_to_message_log()
        Train only on 'assistant' tokens`"]
        
        FLATTEN["`**Data Processing**
        batched_message_log_to_flat_message()
        Convert to flat token sequences`"]
        
        TRAIN["`**Model Training**
        Policy.train()
        NLLLoss computation`"]
        
        VALIDATE["`**Validation**
        validate() function
        Compute validation metrics`"]
    end
    
    INPUT --> MASK
    MASK --> FLATTEN
    FLATTEN --> TRAIN
    TRAIN --> VALIDATE
    
    subgraph "Components"
        POLICY["`**Policy Worker**
        DTensor or Megatron backend
        Distributed training`"]
        
        LOSS["`**NLLLoss**
        Standard cross-entropy
        Token-level prediction`"]
        
        CHECKPOINT["`**CheckpointManager**
        Save/restore training state
        Model and optimizer states`"]
    end
    
    TRAIN --> POLICY
    TRAIN --> LOSS
    VALIDATE --> CHECKPOINT
```

Sources: [nemo_rl/algorithms/sft.py:43-81](), [nemo_rl/data/llm_message_utils.py:30-33](), [nemo_rl/algorithms/loss/loss_functions.py:24-24]()

## Core Configuration

The SFT algorithm uses a hierarchical configuration system with distinct sections for different aspects of training:

| Configuration Section | Purpose | Key Parameters |
|----------------------|---------|----------------|
| `sft` | Algorithm-specific settings | `max_num_epochs`, `max_num_steps`, `val_period`, `only_unmask_final` |
| `policy` | Model and training configuration | `model_name`, `train_global_batch_size`, `precision`, `sequence_packing` |
| `data` | Dataset and preprocessing | `dataset_name`, `input_key`, `output_key`, `processor` |
| `checkpointing` | Save/restore behavior | `checkpoint_dir`, `save_period`, `keep_top_k` |
| `cluster` | Distributed computing | `gpus_per_node`, `num_nodes`, `segment_size` |

```mermaid
graph LR
    subgraph "SFTConfig"
        EPOCHS["`**max_num_epochs**
        Training epoch limit`"]
        STEPS["`**max_num_steps**
        Training step limit`"]
        VAL["`**val_period**
        Validation frequency`"]
    end
    
    subgraph "PolicyConfig"
        MODEL["`**model_name**
        HuggingFace model path`"]
        BATCH["`**train_global_batch_size**
        Global batch size`"]
        BACKEND["`**dtensor_cfg / megatron_cfg**
        Distributed backend`"]
        PACKING["`**sequence_packing**
        Algorithm & mb_tokens`"]
    end
    
    subgraph "DataConfig"
        DATASET["`**train**
        ResponseDatasetConfig`"]
        SEQLEN["`**max_total_sequence_length**
        Sequence length limit`"]
    end
    
    EPOCHS --> STEPS
    VAL --> MODEL
    BATCH --> BACKEND
    DATASET --> SEQLEN
    BACKEND --> PACKING
```

Sources: [nemo_rl/algorithms/sft.py:80-93](), [examples/configs/sft.yaml:2-106](), [nemo_rl/data/interfaces.py:48-74]()

## Setup and Initialization

The `setup()` function in `nemo_rl/algorithms/sft.py` initializes all components required for SFT training, including the policy, data loaders, loss function, and infrastructure:

```mermaid
flowchart TD
    START["`**setup() Entry Point**
    master_config, tokenizer, datasets`"] --> SEED["`**Seed Initialization**
    set_seed(sft_config['seed'])`"]
    
    SEED --> LOGGER["`**Logger Setup**
    Logger(logger_config)
    log_hyperparams()`"]
    
    LOGGER --> CHECKPOINT["`**Checkpoint Manager**
    CheckpointManager()
    load_training_info()`"]
    
    CHECKPOINT --> DATA["`**Data Loaders**
    StatefulDataLoader
    rl_collate_fn`"]
    
    DATA --> CLUSTER["`**Ray Cluster**
    RayVirtualCluster
    'sft_cluster'`"]
    
    CLUSTER --> POLICY["`**Policy Initialization**
    Policy(cluster, config, tokenizer)
    DTensor or Megatron backend`"]
    
    POLICY --> LOSS["`**Loss Function**
    NLLLossFn()
    Standard cross-entropy`"]
    
    LOSS --> RETURN["`**Return Components**
    (policy, cluster, dataloaders,
    loss_fn, logger, checkpointer,
    sft_save_state, master_config)`"]
```

Sources: [nemo_rl/algorithms/sft.py:107-211](), [nemo_rl/models/policy/lm_policy.py:75-138]()

## Training Loop Architecture

The `sft_train()` function implements the main training loop with epoch-based iteration, validation, and checkpointing. It tracks progress using `SFTSaveState`.

```mermaid
graph TB
    subgraph "Training State Management"
        STATE["`**SFTSaveState**
        epoch, step, total_steps
        consumed_samples, total_valid_tokens`"]
        
        TIMER["`**Timer & Timeout**
        TimeoutChecker
        checkpoint_must_save_by`"]
    end
    
    subgraph "Training Loop"
        EPOCH["`**Epoch Loop**
        while epoch < max_num_epochs
        and total_steps < max_num_steps`"]
        
        BATCH["`**Batch Processing**
        for batch in train_dataloader
        add_loss_mask_to_message_log()`"]
        
        FLAT["`**Message Flattening**
        batched_message_log_to_flat_message()
        Create training data dict`"]
        
        TRAIN["`**Policy Training**
        policy.train(train_data, loss_fn)
        Forward/backward pass`"]
        
        VAL["`**Validation Check**
        if (total_steps + 1) % val_period == 0
        validate() function`"]
        
        SAVE["`**Checkpoint Check**
        should_save_by_step or
        should_save_by_timeout`"]
    end
    
    STATE --> EPOCH
    TIMER --> EPOCH
    EPOCH --> BATCH
    BATCH --> FLAT
    FLAT --> TRAIN
    TRAIN --> VAL
    VAL --> SAVE
    SAVE --> BATCH
```

Sources: [nemo_rl/algorithms/sft.py:50-66](), [nemo_rl/algorithms/sft.py:325-572](), [nemo_rl/data/llm_message_utils.py:30-33]()

## Data Processing and Loss Masking

SFT processes conversational data through role-based masking and message flattening. The primary objective is to compute loss only on the tokens generated by the "assistant".

```mermaid
flowchart LR
    subgraph "Input Data"
        MSG["`**Message Log**
        List of conversation turns
        Each with role and content`"]
        
        ROLES["`**Roles**
        'system', 'user', 'assistant'
        Only 'assistant' generates loss`"]
    end
    
    subgraph "Loss Masking"
        MASK["`**add_loss_mask_to_message_log()**
        roles_to_train_on=['assistant']
        token_loss_mask per message`"]
    end
    
    subgraph "Flattening"
        FLAT["`**batched_message_log_to_flat_message()**
        Convert to flat token sequences
        Pad to sequence length`"]
        
        DICT["`**BatchedDataDict**
        input_ids, input_lengths
        token_mask, sample_mask`"]
    end
    
    MSG --> MASK
    ROLES --> MASK
    MASK --> FLAT
    FLAT --> DICT
```

The training data dictionary structure ensures proper loss computation:
- `input_ids`: Tokenized sequences.
- `input_lengths`: Actual sequence lengths before padding.
- `token_mask`: Binary mask for loss computation (1 for assistant tokens, 0 for others).
- `sample_mask`: Per-sample loss weighting from `loss_multiplier`.

Sources: [nemo_rl/algorithms/sft.py:247-268](), [nemo_rl/algorithms/sft.py:398-424](), [nemo_rl/data/llm_message_utils.py:30-33]()

## Advanced Performance Optimizations

### Chunked Linear Cross-Entropy Fusion
When using the Megatron backend, SFT supports `use_fused_linear_logprobs`. This optimization fuses the linear projection (logit computation) with the cross-entropy loss calculation, significantly reducing memory overhead by avoiding the materialization of the full logit tensor. The chunk size can be tuned via `fused_linear_logprobs_chunk_size`.

Sources: [examples/configs/sft.yaml:111-112](), [examples/configs/dpo.yaml:127-128]()

### Sequence Packing
SFT supports sequence packing to improve training efficiency by concatenating multiple short sequences into a single fixed-length buffer, minimizing padding tokens. This is particularly effective for Megatron backends where it can yield ~20-25% speedup when combined with `apply_rope_fusion` and `bias_activation_fusion`.

Sources: [examples/configs/sft.yaml:85-90](), [examples/configs/grpo_math_1B_megatron.yaml:70-75](), [examples/configs/grpo_math_1B_megatron.yaml:143-145]()

## Backend Integration and LoRA Support

SFT supports both DTensor and Megatron distributed training backends. It also natively supports LoRA (Low-Rank Adaptation) for parameter-efficient fine-tuning on both backends.

| Backend | Use Case | Configuration |
|---------|----------|---------------|
| **DTensor/FSDP2** | Models up to 70B parameters | `policy.dtensor_cfg.enabled: true` |
| **Megatron-LM** | Large models (100B+ parameters) | `policy.megatron_cfg.enabled: true` |

**LoRA Configuration:** LoRA is configured within the `policy.dtensor_cfg.lora_cfg` or `policy.megatron_cfg.peft` section. When enabled, only the adapter weights are updated, reducing memory requirements.

Sources: [examples/configs/sft.yaml:46-78](), [examples/configs/sft.yaml:153-165]()

## Validation and Metrics

The validation system evaluates model performance during training without updating model parameters.

Key validation metrics:
- `val_loss`: Average negative log likelihood on the validation set.
- `total_valid_tokens`: Cumulative count of non-padding tokens processed.
- `consumed_samples`: Total number of training samples seen by the model.

Sources: [nemo_rl/algorithms/sft.py:49-55](), [nemo_rl/algorithms/sft.py:217-322]()

## Example Pattern: OpenMathInstruct-2

The OpenMathInstruct-2 configuration demonstrates a production-grade SFT setup using the Megatron backend:

```yaml
sft:
  max_num_steps: 1000000
  val_period: 500
policy:
  model_name: meta-llama/Llama-3.1-8B
  megatron_cfg:
    enabled: true
    tensor_model_parallel_size: 4
    use_fused_linear_logprobs: true
  optimizer:
    optimizer: "adam"
    lr: 2.0e-05
data:
  train:
    dataset_name: OpenMathInstruct-2
    output_key: generated_solution
    split: train_1M
```

Sources: [examples/configs/sft_openmathinstruct2_megatron.yaml:1-50]()

---

# Page: DPO (Direct Preference Optimization)

# DPO (Direct Preference Optimization)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/dpo.md](docs/guides/dpo.md)
- [docs/guides/rm.md](docs/guides/rm.md)
- [examples/configs/distillation_math.yaml](examples/configs/distillation_math.yaml)
- [examples/configs/distillation_math_megatron.yaml](examples/configs/distillation_math_megatron.yaml)
- [examples/configs/dpo.yaml](examples/configs/dpo.yaml)
- [examples/configs/grpo_math_1B_megatron.yaml](examples/configs/grpo_math_1B_megatron.yaml)
- [examples/configs/rm.yaml](examples/configs/rm.yaml)
- [examples/configs/sft.yaml](examples/configs/sft.yaml)
- [examples/configs/sft_openmathinstruct2_megatron.yaml](examples/configs/sft_openmathinstruct2_megatron.yaml)
- [examples/configs/vlm_grpo_3B.yaml](examples/configs/vlm_grpo_3B.yaml)
- [examples/configs/vlm_grpo_3B_megatron.yaml](examples/configs/vlm_grpo_3B_megatron.yaml)
- [examples/run_dpo.py](examples/run_dpo.py)
- [examples/run_rm.py](examples/run_rm.py)
- [nemo_rl/algorithms/distillation.py](nemo_rl/algorithms/distillation.py)
- [nemo_rl/algorithms/dpo.py](nemo_rl/algorithms/dpo.py)
- [nemo_rl/algorithms/rm.py](nemo_rl/algorithms/rm.py)
- [nemo_rl/algorithms/sft.py](nemo_rl/algorithms/sft.py)
- [nemo_rl/utils/checkpoint.py](nemo_rl/utils/checkpoint.py)
- [tests/unit/algorithms/test_distillation.py](tests/unit/algorithms/test_distillation.py)
- [tests/unit/algorithms/test_dpo.py](tests/unit/algorithms/test_dpo.py)
- [tests/unit/algorithms/test_rm.py](tests/unit/algorithms/test_rm.py)
- [tests/unit/algorithms/test_sft.py](tests/unit/algorithms/test_sft.py)
- [tests/unit/utils/test_checkpoint.py](tests/unit/utils/test_checkpoint.py)

</details>



## Purpose and Scope

This document covers Direct Preference Optimization (DPO) implementation in NeMo RL, including algorithm configuration, training pipeline, loss functions, and data processing. DPO is a method for aligning language models with human preferences without requiring explicit reward models, by directly optimizing on preference datasets containing chosen and rejected response pairs.

For reinforcement learning approaches to preference optimization, see [GRPO (Group Relative Policy Optimization)](#4.1). For supervised fine-tuning without preference data, see [SFT (Supervised Fine-Tuning)](#4.3). For detailed loss function implementations, see [Loss Functions](#4.7).

## Algorithm Overview

DPO trains language models to align with human preferences by optimizing a loss function that increases the likelihood of chosen responses while decreasing the likelihood of rejected responses, relative to a reference model. The algorithm operates on preference datasets where each example contains a prompt with both a preferred (chosen) and non-preferred (rejected) response.

### Code Entity Space Mapping

The following diagram maps the logical DPO flow to specific classes and functions in the codebase.

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        Prompt["`User Prompt`"]
        Chosen["`Preferred Response`"]
        Rejected["`Non-preferred Response`"]
    end

    subgraph "Code Entity Space"
        Dataset["`AllTaskProcessedDataset`"]
        Collate["`preference_collate_fn`"]
        RefModel["`Policy(init_reference_model=True)`"]
        LossFn["`DPOLossFn`"]
        TrainLoop["`dpo_train()`"]
    end

    Prompt & Chosen & Rejected --> Dataset
    Dataset -- "Batching" --> Collate
    Collate -- "Reference Logprobs" --> RefModel
    RefModel -- "Combined Logprobs" --> LossFn
    LossFn -- "Gradients" --> TrainLoop
```

Sources: [nemo_rl/algorithms/dpo.py:30-30](), [nemo_rl/algorithms/dpo.py:110-125](), [nemo_rl/data/collate_fn.py:28-28]()

## Configuration System

DPO uses a hierarchical configuration system with algorithm-specific parameters, policy settings, and data configuration. The main configuration structure is defined in `DPOConfig` and `MasterConfig`.

### Core DPO Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `max_num_epochs` | int | Maximum training epochs [nemo_rl/algorithms/dpo.py:78-78]() |
| `max_num_steps` | int | Maximum training steps across all epochs [nemo_rl/algorithms/dpo.py:79-79]() |
| `val_period` | int | Steps between validation runs [nemo_rl/algorithms/dpo.py:80-80]() |
| `reference_policy_kl_penalty` | float | KL divergence penalty weight ($\beta$) [nemo_rl/algorithms/dpo.py:90-90]() |
| `preference_average_log_probs` | bool | Whether to normalize log probabilities by sequence length in the preference loss [nemo_rl/algorithms/dpo.py:91-91]() |
| `sft_average_log_probs` | bool | Whether to normalize log probabilities by sequence length in the SFT loss [nemo_rl/algorithms/dpo.py:92-92]() |
| `preference_loss_weight` | float | The coefficient of the preference loss [nemo_rl/algorithms/dpo.py:96-96]() |
| `sft_loss_weight` | float | The coefficient of the SFT loss [nemo_rl/algorithms/dpo.py:97-97]() |

Sources: [nemo_rl/algorithms/dpo.py:77-98](), [examples/configs/dpo.yaml:3-20]()

## Setup and Initialization

The `setup` function initializes all components required for DPO training [nemo_rl/algorithms/dpo.py:126-141]().

### Constraints and Guardrails
DPO in NeMo RL currently has specific architectural constraints to ensure mathematical correctness of the paired loss:
1. **Dynamic Batching:** Must be disabled to maintain the alignment of chosen/rejected pairs within the batch [nemo_rl/algorithms/dpo.py:163-166]().
2. **Sequence Packing:** Currently not supported as it complicates the chosen/rejected pairing logic and logprob aggregation [nemo_rl/algorithms/dpo.py:167-170]().
3. **Chunked Linear CE Fusion:** A specific guardrail exists to prevent using linear CE fusion loss with sequence packing in Megatron backends until the `cu_seqlens` logic is validated for DPO [nemo_rl/algorithms/dpo.py:174-181]().

### Component Initialization
- **Reference Model:** Initialized by the `Policy` class when the configuration dictates. The algorithm loop ensures reference model weights are kept synchronized or frozen as needed [nemo_rl/algorithms/dpo.py:230-240]().
- **Data Loading:** Uses `StatefulDataLoader` with `preference_collate_fn` to handle the dual-response format [nemo_rl/algorithms/dpo.py:183-219]().

Sources: [nemo_rl/algorithms/dpo.py:161-219](), [nemo_rl/algorithms/dpo.py:230-240]()

## Training Pipeline

The `dpo_train` function implements the main training loop [nemo_rl/algorithms/dpo.py:420-599]().

### Reference Logprob Computation
A critical step in DPO is computing the logprobs of the reference model for both chosen and rejected sequences. This is handled by `add_ref_logprobs_to_data` [nemo_rl/algorithms/dpo.py:253-278]().

```mermaid
sequenceDiagram
    participant DL as Dataloader
    participant AL as add_ref_logprobs_to_data
    participant RM as Reference Model
    participant P as Policy (Trainable)

    DL->>AL: Fetch Batch (Chosen + Rejected)
    AL->>RM: get_reference_policy_logprobs()
    RM-->>AL: Logprobs
    Note over AL: Roll logprobs -1 to align with targets
    AL->>P: policy.train(batch + ref_logprobs)
    P-->>P: Compute DPOLossFn
```

The reference logprobs are rolled left by one position (`torch.roll(..., shifts=-1, dims=-1)`) to align the predicted distribution with the actual next-token labels [nemo_rl/algorithms/dpo.py:271-272]().

### Optimization Step
DPO effectively doubles the batch size because every "prompt" in the global batch size actually consists of two forward passes (chosen and rejected). The policy training call accounts for this by passing the combined data to the policy backend [nemo_rl/algorithms/dpo.py:448-451]().

Sources: [nemo_rl/algorithms/dpo.py:253-278](), [nemo_rl/algorithms/dpo.py:445-453]()

## Loss Function: DPOLossFn

The DPO loss is implemented in `DPOLossFn` [nemo_rl/algorithms/loss/loss_functions.py:24-24](). It computes the log-likelihood of the policy model relative to the reference model for both preferred and rejected completions.

### Implementation Logic
1. **Logprob Extraction:** Extracts logprobs for the tokens actually present in the sequence (using `token_mask`).
2. **Preference Loss:** Implements the DPO objective:
   $$\mathcal{L}_{DPO} = -\mathbb{E}_{(x, y_w, y_l) \sim D} [\log \sigma (\beta \log \frac{\pi_\theta(y_w|x)}{\pi_{ref}(y_w|x)} - \beta \log \frac{\pi_\theta(y_l|x)}{\pi_{ref}(y_l|x)})]$$
3. **SFT Regularization:** Optionally adds a standard cross-entropy loss (SFT loss) on the chosen sequences to prevent model collapse [nemo_rl/algorithms/dpo.py:97-97]().
4. **Chunked Optimization:** For Megatron backends, it can utilize `use_fused_linear_logprobs` to optimize memory during logit computation [examples/configs/dpo.yaml:130-130]().

Sources: [nemo_rl/algorithms/dpo.py:90-97](), [nemo_rl/algorithms/loss/loss_functions.py:24-24](), [tests/unit/algorithms/test_loss_functions.py:125-193](), [examples/configs/dpo.yaml:130-130]()

## Validation and Metrics

Validation is performed periodically via the `validate` function [nemo_rl/algorithms/dpo.py:283-367](). It tracks:
- **Accuracy:** The frequency with which the model assigns a higher implicit reward to the chosen response than the rejected one [nemo_rl/algorithms/dpo.py:115-115]()
- **Reward Margins:** The mean rewards for chosen and rejected samples [nemo_rl/algorithms/dpo.py:116-117]()
- **Loss Components:** Breakdown of preference loss vs SFT loss [nemo_rl/algorithms/dpo.py:113-114]()

Sources: [nemo_rl/algorithms/dpo.py:111-121](), [nemo_rl/algorithms/dpo.py:283-367]()

---

# Page: Reward Model Training

# Reward Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/dpo.md](docs/guides/dpo.md)
- [docs/guides/rm.md](docs/guides/rm.md)
- [examples/configs/distillation_math.yaml](examples/configs/distillation_math.yaml)
- [examples/configs/distillation_math_megatron.yaml](examples/configs/distillation_math_megatron.yaml)
- [examples/configs/dpo.yaml](examples/configs/dpo.yaml)
- [examples/configs/grpo_math_1B_megatron.yaml](examples/configs/grpo_math_1B_megatron.yaml)
- [examples/configs/rm.yaml](examples/configs/rm.yaml)
- [examples/configs/sft.yaml](examples/configs/sft.yaml)
- [examples/configs/sft_openmathinstruct2_megatron.yaml](examples/configs/sft_openmathinstruct2_megatron.yaml)
- [examples/configs/vlm_grpo_3B.yaml](examples/configs/vlm_grpo_3B.yaml)
- [examples/configs/vlm_grpo_3B_megatron.yaml](examples/configs/vlm_grpo_3B_megatron.yaml)
- [examples/run_dpo.py](examples/run_dpo.py)
- [examples/run_rm.py](examples/run_rm.py)
- [nemo_rl/algorithms/distillation.py](nemo_rl/algorithms/distillation.py)
- [nemo_rl/algorithms/dpo.py](nemo_rl/algorithms/dpo.py)
- [nemo_rl/algorithms/rm.py](nemo_rl/algorithms/rm.py)
- [nemo_rl/algorithms/sft.py](nemo_rl/algorithms/sft.py)
- [nemo_rl/utils/checkpoint.py](nemo_rl/utils/checkpoint.py)
- [tests/unit/algorithms/test_distillation.py](tests/unit/algorithms/test_distillation.py)
- [tests/unit/algorithms/test_dpo.py](tests/unit/algorithms/test_dpo.py)
- [tests/unit/algorithms/test_rm.py](tests/unit/algorithms/test_rm.py)
- [tests/unit/algorithms/test_sft.py](tests/unit/algorithms/test_sft.py)
- [tests/unit/utils/test_checkpoint.py](tests/unit/utils/test_checkpoint.py)

</details>



## Purpose and Scope

This page describes the reward model (RM) training system in NeMo RL, which trains models to predict scalar rewards for given text sequences using preference data. Reward models are trained using Bradley-Terry preference learning on pairs of responses (chosen vs. rejected) to learn a function that assigns higher scores to preferred responses.

For supervised fine-tuning, see [SFT (Supervised Fine-Tuning)](nemo_rl/algorithms/sft.py)(). For preference-based policy optimization, see [DPO (Direct Preference Optimization)](nemo_rl/algorithms/dpo.py)(). For using trained reward models in reinforcement learning, see [GRPO (Group Relative Policy Optimization)](nemo_rl/algorithms/grpo.py)().

**Note**: Currently, reward model training only supports the DTensor backend. Megatron backend support is tracked in [issue #720](https://github.com/NVIDIA-NeMo/RL/issues/720). Context parallelism is explicitly blocked for RM training on DTensor due to `log_sigmoid` sharding limitations [nemo_rl/algorithms/rm.py:125-137]().

## Overview

Reward model training differs from standard language model training in several key ways:

| Aspect | Standard LM Training | Reward Model Training |
|--------|---------------------|----------------------|
| **Output** | Next token logits (vocab size) | Scalar reward value |
| **Data Format** | Single text sequences | Preference pairs (chosen/rejected) |
| **Loss Function** | Cross-entropy (NLLLoss) | Bradley-Terry preference loss |
| **Training Objective** | Predict next tokens | Rank preferred responses higher |
| **Model Architecture** | Standard transformer | Transformer + reward head |

The reward model is trained to satisfy: `P(chosen > rejected) = sigmoid(reward(chosen) - reward(rejected))`

Sources: [nemo_rl/algorithms/rm.py:1-250](), [nemo_rl/algorithms/rm.py:232]()

## Configuration Structure

### Configuration Overview Diagram

```mermaid
graph TB
    MasterConfig["MasterConfig"]
    
    MasterConfig --> PolicyConfig["policy: PolicyConfig"]
    MasterConfig --> DataConfig["data: DataConfig"]
    MasterConfig --> RMConfig["rm: RMConfig"]
    MasterConfig --> LoggerConfig["logger: LoggerConfig"]
    MasterConfig --> ClusterConfig["cluster: ClusterConfig"]
    MasterConfig --> CheckpointConfig["checkpointing: CheckpointingConfig"]
    
    RMConfig --> MaxSteps["max_num_steps: int"]
    RMConfig --> MaxEpochs["max_num_epochs: int"]
    RMConfig --> ValPeriod["val_period: int"]
    RMConfig --> ValBatches["val_batches: int"]
    RMConfig --> ValBatchSize["val_global_batch_size: int"]
    RMConfig --> ValMBS["val_micro_batch_size: int"]
    RMConfig --> ValAtStart["val_at_start: bool"]
    RMConfig --> ValAtEnd["val_at_end: bool"]
    RMConfig --> Seed["seed: int"]
    
    PolicyConfig --> RewardModelCfg["reward_model_cfg:<br/>enabled: true<br/>reward_model_type: 'bradley_terry'"]
    PolicyConfig --> ModelName["model_name: str"]
    PolicyConfig --> TrainGBS["train_global_batch_size: int"]
    PolicyConfig --> TrainMBS["train_micro_batch_size: int"]
```

Sources: [nemo_rl/algorithms/rm.py:65-86](), [nemo_rl/models/policy/__init__.py]()

### RMConfig Parameters

The `RMConfig` TypedDict defines reward model-specific training parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `max_num_steps` | `int` | Maximum training steps across all epochs |
| `max_num_epochs` | `int` | Maximum number of epochs to train |
| `val_period` | `int` | Validate every N steps (0 to disable) |
| `val_batches` | `int` | Number of validation batches to process |
| `val_global_batch_size` | `int` | Global batch size for validation |
| `val_micro_batch_size` | `int` | Micro batch size for validation |
| `val_at_start` | `bool` | Run validation before training starts |
| `val_at_end` | `bool` | Run validation on final training step |
| `seed` | `int` | Random seed for reproducibility |

Sources: [nemo_rl/algorithms/rm.py:65-76]()

### Reward Model Configuration

The reward model must be explicitly enabled in the policy configuration. This triggers the addition of a scalar reward head to the language model architecture. An example configuration can be found in [examples/configs/rm.yaml]().

Sources: [nemo_rl/algorithms/rm.py:99-101](), [nemo_rl/algorithms/rm.py:216-230]()

## Dataset Format

### Preference Data Structure

Reward model training requires preference datasets where each entry contains a context and completions with relative rankings. The `preference_collate_fn` handles the formatting of these pairs [nemo_rl/algorithms/rm.py:171-178]().

**Key Requirements**:
- Exactly two completions (chosen and rejected) are typically selected for pairwise loss.
- Lower rank indicates preferred response.
- Context includes all previous conversation turns.

Sources: [nemo_rl/algorithms/rm.py:167-181](), [nemo_rl/data/collate_fn.py]()

### Dataset Classes

```mermaid
classDiagram
    class RawDataset {
        <<abstract>>
        +dataset
        +task_name
    }
    
    class PreferenceDataset {
        +data_path: str
        +subset: Optional[str]
        +split: Optional[str]
        +task_name: str
        +dataset
        +__init__(data_path, subset, split)
    }
    
    class BinaryPreferenceDataset {
        +data_path: str
        +prompt_key: str
        +chosen_key: str
        +rejected_key: str
        +task_name: str
        +dataset
        +__init__(data_path, prompt_key, chosen_key, rejected_key)
        +format_data(data)
    }

    class ResponseDataset {
        +input_key: str
        +output_key: str
        +format_data(data)
    }
    
    RawDataset <|-- PreferenceDataset
    RawDataset <|-- BinaryPreferenceDataset
    RawDataset <|-- ResponseDataset
```

Sources: [nemo_rl/data/datasets/preference_datasets/preference_dataset.py:1-65](), [nemo_rl/data/datasets/preference_datasets/binary_preference_dataset.py:1-94](), [nemo_rl/data/datasets/response_datasets/response_dataset.py:21-40]()

## Setup Process

### Setup Function Overview

```mermaid
graph TB
    setup_start["rm.setup()"]
    
    setup_start --> set_seed["set_seed(rm.seed)"]
    set_seed --> init_logger["Initialize Logger"]
    init_logger --> init_checkpoint["Initialize CheckpointManager"]
    
    init_checkpoint --> create_dataloaders["Create StatefulDataLoaders"]
    create_dataloaders --> train_dl["Train DataLoader<br/>preference_collate_fn<br/>add_loss_mask=False"]
    
    train_dl --> create_cluster["Create RayVirtualCluster<br/>name='rm_cluster'"]
    create_cluster --> init_policy["Initialize Policy"]
    init_policy --> policy_config["Load model with<br/>reward_model_cfg.enabled=true"]
    
    policy_config --> create_loss["Create PreferenceLossFn"]
    create_loss --> return_components["Return Components"]
```

Sources: [nemo_rl/algorithms/rm.py:99-250]()

### Key Setup Steps

The `setup()` function at [nemo_rl/algorithms/rm.py:99-250]() performs the following initialization:

1.  **Random Seed**: Sets random seed for reproducibility using `set_seed()` at [nemo_rl/algorithms/rm.py:120]().
2.  **Logger**: Initializes logger with hyperparameter logging at [nemo_rl/algorithms/rm.py:166-167]().
3.  **Checkpointing**: Creates `CheckpointManager` and loads last checkpoint if resuming at [nemo_rl/algorithms/rm.py:172-176]().
4.  **Data Loading**: Creates train and validation dataloaders at [nemo_rl/algorithms/rm.py:181-203]().
    -   Uses `StatefulDataLoader` for checkpoint resumption [nemo_rl/algorithms/rm.py:181]().
    -   Uses `preference_collate_fn` with `add_loss_mask=False` [nemo_rl/algorithms/rm.py:185-191]().
5.  **Cluster**: Initializes `RayVirtualCluster` for distributed training at [nemo_rl/algorithms/rm.py:209-214]().
6.  **Policy**: Creates policy model with reward head at [nemo_rl/algorithms/rm.py:216-230]().
7.  **Loss Function**: Creates `PreferenceLossFn` for Bradley-Terry training at [nemo_rl/algorithms/rm.py:26]().

Sources: [nemo_rl/algorithms/rm.py:99-250]()

## Training Loop

### Training Loop Flow

The training loop iterates through epochs and steps, calling `policy.train` with the `PreferenceLossFn`. The `rm_train` function orchestrates this loop [examples/run_rm.py]().

```mermaid
graph TB
    batch_loop["Batch Loop"]
    batch_loop --> profile["maybe_gpu_profile_step()"]
    profile --> train_step["policy.train()<br/>with PreferenceLossFn"]
    train_step --> check_val{"val_period reached?"}
    check_val -->|Yes| validate["validate()"]
    check_val -->|No| update_state["Update RMSaveState"]
    update_state --> check_checkpoint{"save_period reached?"}
    check_checkpoint -->|Yes| save_checkpoint["CheckpointManager.save()"]
```

Sources: [examples/run_rm.py](), [nemo_rl/algorithms/rm.py:485-638]() (Algorithm logic inferred from `test_rm.py` and similar algorithm files)

### Batch Size Handling

The reward model training often involves processing pairs of completions. In Megatron-based setups, the training iterations are adjusted because the effective batch size for reward modeling (processing chosen and rejected pairs) is doubled compared to standard SFT.

Sources: [nemo_rl/algorithms/rm.py:201-214]()

## Validation

### Validation Metrics

The `RMValMetrics` TypedDict defines validation metrics:

| Metric | Type | Description |
|--------|------|-------------|
| `loss` | `float` | Bradley-Terry preference loss |
| `accuracy` | `float` | Percentage of correctly ranked pairs |
| `rewards_chosen_mean` | `float` | Average reward for chosen responses |
| `rewards_rejected_mean` | `float` | Average reward for rejected responses |
| `num_valid_samples` | `float` | Number of valid preference pairs |

Sources: [nemo_rl/algorithms/rm.py:88-94]()

### Validation Process

The validation process uses `policy.train` in evaluation mode. It handles multiple validation datasets by iterating through the `val_dataloader` dictionary created during setup [nemo_rl/algorithms/rm.py:186-203](). The `validate` function in [nemo_rl/algorithms/rm.py:390-482]() performs the validation loop.

Sources: [nemo_rl/algorithms/rm.py:186-203](), [nemo_rl/algorithms/rm.py:390-482](), [tests/unit/algorithms/test_rm.py:25-40]()

## Loss Function

### PreferenceLossFn

The `PreferenceLossFn` at [nemo_rl/algorithms/loss/__init__.py]() implements the Bradley-Terry loss. This class is instantiated in the `rm.setup` function [nemo_rl/algorithms/rm.py:232]().

**Mathematical Objective**:
The model is trained to minimize the negative log-likelihood of the preferred response having a higher scalar score than the rejected response:
`loss = -E[log(sigmoid(reward_chosen - reward_rejected))]`

Sources: [nemo_rl/algorithms/rm.py:26](), [nemo_rl/algorithms/rm.py:232](), [tests/unit/algorithms/test_rm.py:78]()

## Save State and Checkpointing

### RMSaveState Structure

The `RMSaveState` tracks the training progress for resumption.

| Field | Type | Description |
|-------|------|-------------|
| `epoch` | `int` | Current epoch number |
| `step` | `int` | Step within current epoch |
| `total_steps` | `int` | Total steps across all epochs |
| `consumed_samples` | `int` | Total samples processed |
| `total_valid_tokens` | `int` | Total non-padding tokens processed |

Sources: [nemo_rl/algorithms/rm.py:47-53](), [nemo_rl/algorithms/rm.py:55-62]()

### Checkpoint Contents

Checkpoints include policy weights, optimizer states, and the state of the `StatefulDataLoader` to ensure resumption of the data stream. The `CheckpointManager` class handles the saving and loading logic [nemo_rl/utils/checkpoint.py:142]().

Sources: [nemo_rl/algorithms/rm.py:158-162](), [nemo_rl/utils/checkpoint.py:109-148]()

## Component Interaction

### Core Components Interaction Diagram

```mermaid
graph TB
    subgraph "Algorithm Logic"
        rm_setup["rm.setup"]
        rm_train["rm.rm_train"]
    end
    
    subgraph "Model & Compute"
        Policy["Policy (lm_policy.py)"]
        RayCluster["RayVirtualCluster"]
    end
    
    subgraph "Data Pipeline"
        SDataLoader["StatefulDataLoader"]
        PrefCollate["preference_collate_fn"]
    end
    
    rm_setup --> RayCluster
    rm_setup --> Policy
    rm_setup --> SDataLoader
    
    rm_train --> Policy
    rm_train --> SDataLoader
    SDataLoader --> PrefCollate
    
    Policy --> RayCluster
```

Sources: [nemo_rl/algorithms/rm.py:99-250](), [examples/run_rm.py](), [tests/unit/algorithms/test_rm.py:25-125]()

---

# Page: Distillation

# Distillation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/about/algorithms/dapo.md](docs/about/algorithms/dapo.md)
- [docs/about/algorithms/dpo.md](docs/about/algorithms/dpo.md)
- [docs/about/algorithms/on-policy-distillation.md](docs/about/algorithms/on-policy-distillation.md)
- [docs/about/algorithms/rm.md](docs/about/algorithms/rm.md)
- [docs/about/algorithms/sft.md](docs/about/algorithms/sft.md)
- [docs/design-docs/nemo-gym-integration.md](docs/design-docs/nemo-gym-integration.md)
- [examples/nemo_gym/distillation_qwen3_0_6b.yaml](examples/nemo_gym/distillation_qwen3_0_6b.yaml)
- [examples/nemo_gym/run_distillation_nemo_gym.py](examples/nemo_gym/run_distillation_nemo_gym.py)
- [nemo_rl/algorithms/distillation.py](nemo_rl/algorithms/distillation.py)
- [nemo_rl/algorithms/dpo.py](nemo_rl/algorithms/dpo.py)
- [nemo_rl/algorithms/opd.py](nemo_rl/algorithms/opd.py)
- [nemo_rl/algorithms/rm.py](nemo_rl/algorithms/rm.py)
- [nemo_rl/algorithms/sft.py](nemo_rl/algorithms/sft.py)
- [nemo_rl/utils/checkpoint.py](nemo_rl/utils/checkpoint.py)
- [tests/functional/L1_Functional_Tests_AutoModel.sh](tests/functional/L1_Functional_Tests_AutoModel.sh)
- [tests/functional/L1_Functional_Tests_Eval.sh](tests/functional/L1_Functional_Tests_Eval.sh)
- [tests/functional/L1_Functional_Tests_GRPO_1.sh](tests/functional/L1_Functional_Tests_GRPO_1.sh)
- [tests/functional/L1_Functional_Tests_GRPO_2.sh](tests/functional/L1_Functional_Tests_GRPO_2.sh)
- [tests/functional/L1_Functional_Tests_GRPO_3.sh](tests/functional/L1_Functional_Tests_GRPO_3.sh)
- [tests/functional/L1_Functional_Tests_Gym.sh](tests/functional/L1_Functional_Tests_Gym.sh)
- [tests/functional/L1_Functional_Tests_Megatron_1.sh](tests/functional/L1_Functional_Tests_Megatron_1.sh)
- [tests/functional/L1_Functional_Tests_Megatron_2.sh](tests/functional/L1_Functional_Tests_Megatron_2.sh)
- [tests/functional/L1_Functional_Tests_Megatron_3.sh](tests/functional/L1_Functional_Tests_Megatron_3.sh)
- [tests/functional/L1_Functional_Tests_Other_1.sh](tests/functional/L1_Functional_Tests_Other_1.sh)
- [tests/functional/L1_Functional_Tests_Other_2.sh](tests/functional/L1_Functional_Tests_Other_2.sh)
- [tests/functional/distillation_nemo_gym.sh](tests/functional/distillation_nemo_gym.sh)
- [tests/unit/algorithms/test_distillation.py](tests/unit/algorithms/test_distillation.py)
- [tests/unit/algorithms/test_dpo.py](tests/unit/algorithms/test_dpo.py)
- [tests/unit/algorithms/test_opd.py](tests/unit/algorithms/test_opd.py)
- [tests/unit/algorithms/test_rm.py](tests/unit/algorithms/test_rm.py)
- [tests/unit/algorithms/test_sft.py](tests/unit/algorithms/test_sft.py)
- [tests/unit/utils/test_checkpoint.py](tests/unit/utils/test_checkpoint.py)

</details>



This page documents the knowledge distillation algorithm, which transfers knowledge from a larger teacher model to a smaller student model. Distillation trains the student to match the teacher's output distribution on generated responses, enabling model compression while preserving performance.

For reinforcement learning training using policy gradients, see [GRPO](4.1). For supervised fine-tuning, see [SFT](4.3). For preference-based learning, see [DPO](4.4).

---

## Overview

Knowledge distillation is a model compression technique where a smaller student model learns to imitate a larger teacher model. The student is trained to match the teacher's logit distribution on generated text, not just the final predictions. This soft target learning allows the student to capture the teacher's "dark knowledge" - the relative probabilities it assigns to different tokens.

**Key characteristics:**
- **Top-k Logits Matching**: Student matches only the top-k highest probability tokens from teacher's distribution.
- **Dual Model Training**: Maintains separate teacher (frozen) and student (trainable) models.
- **Generation-Based**: Uses generation backends (vLLM, Megatron) to produce responses for on-policy distillation.
- **KL Divergence Loss**: Minimizes divergence between student and teacher distributions using forward, reverse, or mixed KL.
- **Memory Management**: Teacher weights can be offloaded to CPU when not performing inference to save GPU memory for the student.

Sources: [nemo_rl/algorithms/distillation.py:1-12](), [nemo_rl/algorithms/loss/loss_functions.py:35-39]()

---

## Architecture Overview

The distillation system consists of three main components: a trainable student policy, a frozen teacher policy, and a generation interface for producing on-policy trajectories.

### System Components Diagram

```mermaid
graph TB
    subgraph "Configuration"
        MC["MasterConfig"]
        PC["PolicyConfig (Student)"]
        TC["PolicyConfig (Teacher)"]
        LC["DistillationLossConfig"]
        DC["DistillationConfig"]
    end
    
    subgraph "Training Cluster"
        SP["Policy (Student)<br/>name_prefix='student'"]
        TP["Policy (Teacher)<br/>name_prefix='teacher'"]
    end
    
    subgraph "Generation Cluster"
        SG["GenerationInterface (Student)"]
    end
    
    subgraph "Training Loop"
        DT["distillation_train()"]
        GEN["Generate Responses<br/>student_generation.generate()"]
        TOPK["Get Teacher Logits<br/>teacher_policy.get_topk_logits()"]
        TRAIN["Train Student<br/>student_policy.train()"]
        LOSS["DistillationLossFn"]
    end
    
    subgraph "Data"
        TRD["Train DataLoader"]
        VAL["Val DataLoader"]
    end
    
    MC --> PC
    MC --> TC
    MC --> LC
    MC --> DC
    
    PC --> SP
    TC --> TP
    PC --> SG
    
    TRD --> DT
    VAL --> DT
    
    DT --> GEN
    GEN --> TOPK
    TOPK --> TRAIN
    TRAIN --> LOSS
    LOSS --> SP
    
    TP -.->|"offload_after_refit()"| TP
    SP -.->|"refit weights"| SG
```

**Key Classes and Interfaces:**

| Component | Class/Type | Location | Purpose |
|-----------|------------|----------|---------|
| Student Policy | `Policy` | [nemo_rl/models/policy/lm_policy.py:40-40]() | Trainable model being distilled |
| Teacher Policy | `Policy` | [nemo_rl/models/policy/lm_policy.py:40-40]() | Frozen model providing soft targets |
| Student Generation | `GenerationInterface` | [nemo_rl/models/generation/interfaces.py:69-70]() | Generates responses for training |
| Loss Function | `DistillationLossFn` | [nemo_rl/algorithms/loss/loss_functions.py:236-236]() | Computes KL divergence between distributions |
| Training Loop | `distillation_train()` | [nemo_rl/algorithms/distillation.py:534-534]() | Main training algorithm logic |
| Setup | `setup()` | [nemo_rl/algorithms/distillation.py:176-180]() | Initializes all components |

Sources: [nemo_rl/algorithms/distillation.py:85-142](), [nemo_rl/models/policy/lm_policy.py:40-40](), [nemo_rl/algorithms/loss/loss_functions.py:236-250]()

---

## Configuration

Distillation requires configuring both the student and teacher models, the loss function, and distillation-specific parameters like `topk_logits_k`.

### Master Configuration Structure

```mermaid
graph TB
    MC["MasterConfig [nemo_rl/algorithms/distillation.py:154]"]
    
    PC["policy: PolicyConfig (Student)"]
    TC["teacher: PolicyConfig (Teacher)"]
    LC["loss_fn: DistillationLossConfig"]
    DC["distillation: DistillationConfig"]
    DATAC["data: DataConfig"]
    LOGC["logger: LoggerConfig"]
    CLUC["cluster: ClusterConfig"]
    CHK["checkpointing: CheckpointingConfig"]
    ENV["env: dict[str, Any]"]
    
    MC --> PC
    MC --> TC
    MC --> LC
    MC --> DC
    MC --> DATAC
    MC --> LOGC
    MC --> CLUC
    MC --> CHK
    MC --> ENV
    
    LC --> KLT["kl_type: str<br/>'forward' | 'reverse' | 'mixed'"]
    LC --> MKL["mixed_kl_weight: float"]
    LC --> ZERO["zero_outside_topk: bool"]
    
    DC --> NPS["num_prompts_per_step: int"]
    DC --> NGP["num_generations_per_prompt: int"]
    DC --> TOPK["topk_logits_k: int"]
```

### DistillationConfig Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `num_prompts_per_step` | int | Number of prompts to process per training step [nemo_rl/algorithms/distillation.py:101-101]() |
| `num_generations_per_prompt` | int | Responses generated per prompt [nemo_rl/algorithms/distillation.py:102-102]() |
| `max_rollout_turns` | int | Maximum conversation turns for multi-turn rollouts [nemo_rl/algorithms/distillation.py:103-103]() |
| `topk_logits_k` | int | Number of top logits to match from teacher (e.g., 64) [nemo_rl/algorithms/distillation.py:109-109]() |
| `max_num_steps` | int | Maximum training steps [nemo_rl/algorithms/distillation.py:104-104]() |
| `val_period` | int | Steps between validation runs [nemo_rl/algorithms/distillation.py:107-107]() |

Sources: [nemo_rl/algorithms/distillation.py:100-116]()

### Vocabulary Equality Requirement

The student and teacher models **must have identical vocabularies**. This is verified during setup via `check_vocab_equality()` [nemo_rl/algorithms/distillation.py:171-171](). This ensures the logit dimensions match for distillation loss computation. If the vocabularies differ, the top-k indices from the teacher will not map correctly to the student's output space.

Sources: [nemo_rl/algorithms/distillation.py:171-171]()

---

## Setup Process

The `setup()` function initializes all components required for distillation. It creates Ray virtual clusters, initializes both the student and teacher policies, and configures the student generation backend.

```mermaid
sequenceDiagram
    participant Main
    participant setup as setup() [nemo_rl/algorithms/distillation.py:176]
    participant Cluster as RayVirtualCluster
    participant Teacher as Policy (Teacher)
    participant Student as Policy (Student)
    participant Loss as DistillationLossFn
    
    Main->>setup: master_config, tokenizer, datasets
    setup->>setup: check_vocab_equality()
    
    setup->>Cluster: Initialize RayVirtualCluster
    
    setup->>Teacher: Policy(name_prefix="teacher", init_optimizer=False)
    Note over Teacher: Teacher is frozen
    setup->>Teacher: teacher_policy.offload_after_refit()
    
    setup->>Student: Policy(name_prefix="student", init_optimizer=True)
    
    setup->>Loss: DistillationLossFn(loss_config)
    
    setup-->>Main: policies, generation, dataloaders, loss_fn
```

**Key Setup Steps:**

1.  **Vocabulary Check**: Validates that student and teacher share the same token-to-ID mapping and size [nemo_rl/algorithms/distillation.py:171-171]().
2.  **Teacher Initialization**: The teacher is initialized with `init_optimizer=False` as it is not updated [nemo_rl/algorithms/distillation.py:348-356]().
3.  **Memory Optimization**: `teacher_policy.offload_after_refit()` is called to enable moving teacher weights to CPU when training the student [nemo_rl/algorithms/distillation.py:365-365]().
4.  **Student Initialization**: The student policy is initialized with an optimizer for training [nemo_rl/algorithms/distillation.py:381-390]().

Sources: [nemo_rl/algorithms/distillation.py:176-430](), [nemo_rl/models/policy/lm_policy.py:40-40]()

---

## Training Flow

The distillation training loop alternates between generating responses with the student, computing teacher logits, and training the student.

### Data Flow and Memory Management

To manage memory effectively, the teacher model uses **offloading**. During the training step, teacher logits are extracted for the student-generated sequences.

1.  **Generation**: Student generates sequences using the generation backend (vLLM or Megatron) [nemo_rl/algorithms/distillation.py:612-621]().
2.  **Teacher Inference**: Teacher model computes top-k logits for these sequences via `get_topk_logits()` [nemo_rl/algorithms/distillation.py:651-654]().
3.  **Offloading**: Teacher weights are offloaded from GPU memory when not in use to make room for student training [nemo_rl/algorithms/distillation.py:365-365]().

### Distillation Loss Function

The `DistillationLossFn` computes the KL divergence between the student's logit distribution and the teacher's top-k logit distribution.

| KL Type | Description |
|-------|------|
| `forward` | Minimizes $KL(P_{teacher} || P_{student})$. Forces student to cover teacher's distribution. |
| `reverse` | Minimizes $KL(P_{student} || P_{teacher})$. Forces student to concentrate on teacher's modes. |
| `mixed` | Weighted combination of forward and reverse KL. |

The loss function handles top-k logits by only matching the student's probabilities at the indices provided by the teacher [nemo_rl/algorithms/loss/loss_functions.py:236-320]().

Sources: [nemo_rl/algorithms/loss/loss_functions.py:236-320]()

---

## Validation and Checkpointing

Validation evaluates the student model's performance on a held-out dataset. The process generates responses and computes environment-based metrics (e.g., accuracy in math tasks).

### DistillationSaveState

The training state is tracked using `DistillationSaveState` to allow resumption:

| Field | Type | Purpose |
|-------|------|---------|
| `total_steps` | int | Total training steps across all epochs [nemo_rl/algorithms/distillation.py:119-119]() |
| `current_epoch` | int | Current epoch number [nemo_rl/algorithms/distillation.py:120-120]() |
| `consumed_samples` | int | Total samples processed [nemo_rl/algorithms/distillation.py:123-123]() |

Sources: [nemo_rl/algorithms/distillation.py:118-125]()

### Weight Synchronization (Refit)

For the student model, weights must be synchronized between the training policy and the generation backend (e.g., vLLM) to ensure on-policy generation. This is performed by `refit_policy_generation()` [nemo_rl/algorithms/distillation.py:598-604]().

Sources: [nemo_rl/algorithms/distillation.py:598-604](), [nemo_rl/algorithms/grpo.py:33-34]()

---

## File Summary

| File | Role |
|------|------|
| `nemo_rl/algorithms/distillation.py` | Main algorithm implementation, setup, and training loop. |
| `nemo_rl/algorithms/loss/loss_functions.py` | Implementation of `DistillationLossFn` and KL calculations. |
| `nemo_rl/models/policy/lm_policy.py` | Defines the `Policy` class used for student and teacher models. |
| `examples/nemo_gym/distillation_qwen3_0_6b.yaml` | Example configuration for distillation tasks. |

Sources: [nemo_rl/algorithms/distillation.py:1-142](), [nemo_rl/algorithms/loss/loss_functions.py:236-250](), [nemo_rl/models/policy/lm_policy.py:40-40]()

---

# Page: Loss Functions

# Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/grpo_sliding_puzzle.yaml](examples/configs/grpo_sliding_puzzle.yaml)
- [examples/configs/sft_openmathinstruct2.yaml](examples/configs/sft_openmathinstruct2.yaml)
- [nemo_rl/algorithms/loss/loss_functions.py](nemo_rl/algorithms/loss/loss_functions.py)
- [nemo_rl/algorithms/loss/utils.py](nemo_rl/algorithms/loss/utils.py)
- [nemo_rl/algorithms/loss/wrapper.py](nemo_rl/algorithms/loss/wrapper.py)
- [nemo_rl/algorithms/utils.py](nemo_rl/algorithms/utils.py)
- [nemo_rl/distributed/model_utils.py](nemo_rl/distributed/model_utils.py)
- [nemo_rl/models/megatron/common.py](nemo_rl/models/megatron/common.py)
- [nemo_rl/models/megatron/data.py](nemo_rl/models/megatron/data.py)
- [nemo_rl/models/megatron/train.py](nemo_rl/models/megatron/train.py)
- [nemo_rl/utils/logger.py](nemo_rl/utils/logger.py)
- [tests/unit/algorithms/test_loss_functions.py](tests/unit/algorithms/test_loss_functions.py)
- [tests/unit/algorithms/test_sequence_packing_fusion.py](tests/unit/algorithms/test_sequence_packing_fusion.py)
- [tests/unit/algorithms/test_sequence_packing_gradients.py](tests/unit/algorithms/test_sequence_packing_gradients.py)
- [tests/unit/algorithms/test_utils.py](tests/unit/algorithms/test_utils.py)
- [tests/unit/distributed/test_distributed_logprob.py](tests/unit/distributed/test_distributed_logprob.py)
- [tests/unit/distributed/test_model_utils.py](tests/unit/distributed/test_model_utils.py)
- [tests/unit/models/megatron/test_megatron_data.py](tests/unit/models/megatron/test_megatron_data.py)
- [tests/unit/models/megatron/test_mtp_metrics.py](tests/unit/models/megatron/test_mtp_metrics.py)
- [tests/unit/utils/test_logger.py](tests/unit/utils/test_logger.py)

</details>



This document covers the loss function implementations in NeMo RL, providing technical details on the mathematical objectives for training language models using reinforcement learning, supervised fine-tuning, and distillation.

## Overview

NeMo RL implements several loss functions serving different training paradigms. These functions are typically wrapped by sequence packing or fusion layers to optimize memory and compute efficiency.

| Loss Function | Purpose | Key Implementation |
|--------------|---------|--------------------|
| `ClippedPGLossFn` | Policy gradient with clipping and KL penalty (GRPO/PPO/DAPO) | [nemo_rl/algorithms/loss/loss_functions.py:161-349]() |
| `NLLLossFn` | Negative log-likelihood for SFT | [nemo_rl/algorithms/loss/loss_functions.py:383-445]() |
| `DPOLossFn` | Direct preference optimization | [nemo_rl/algorithms/loss/loss_functions.py:448-586]() |
| `DistillationLossFn` | KL-based knowledge distillation | [nemo_rl/algorithms/loss/loss_functions.py:682-825]() |
| `DraftCrossEntropyLossFn` | Soft-target CE for draft models | [nemo_rl/algorithms/loss/loss_functions.py:49-90]() |

Sources: [nemo_rl/algorithms/loss/loss_functions.py:1-825](), [nemo_rl/algorithms/loss/interfaces.py:20-35]()

## Loss Function Architecture

All loss functions implement the `LossFunction` base class [nemo_rl/algorithms/loss/interfaces.py:35]() and define their `input_type` to inform the data preparation pipeline how to process model outputs (logits) before calculating the loss.

**Natural Language Space to Code Entity Space: Loss Pipeline**
```mermaid
graph TD
    subgraph "Model Output Processing"
        RawLogits["Raw Model Logits"]
        PrepFn["prepare_loss_input<br/>nemo_rl/algorithms/loss/utils.py:34"]
        LogprobCalc["get_next_token_logprobs_from_logits<br/>nemo_rl/algorithms/loss/utils.py:75"]
    end

    subgraph "Loss Entities"
        ClippedPG["ClippedPGLossFn<br/>nemo_rl/algorithms/loss/loss_functions.py:161"]
        NLL["NLLLossFn<br/>nemo_rl/algorithms/loss/loss_functions.py:383"]
        DPO["DPOLossFn<br/>nemo_rl/algorithms/loss/loss_functions.py:448"]
    end

    subgraph "Execution Wrappers"
        SeqWrap["SequencePackingLossWrapper<br/>nemo_rl/algorithms/loss/wrapper.py:28"]
        FusionWrap["SequencePackingFusionLossWrapper<br/>nemo_rl/algorithms/loss/wrapper.py:169"]
    end

    RawLogits --> PrepFn
    PrepFn --> LogprobCalc
    LogprobCalc --> ClippedPG
    LogprobCalc --> NLL
    
    ClippedPG --> SeqWrap
    NLL --> FusionWrap
```
Sources: [nemo_rl/algorithms/loss/utils.py:34-107](), [nemo_rl/algorithms/loss/wrapper.py:28-166](), [nemo_rl/algorithms/loss/loss_functions.py:161-586]()

## ClippedPGLossFn

The `ClippedPGLossFn` [nemo_rl/algorithms/loss/loss_functions.py:161-349]() is a generalized implementation supporting PPO, GRPO, DAPO, and ProRLv2.

### Mathematical Formulation
The implementation calculates:
$$L(\theta) = \mathbb{E}_t [\min(r_t(\theta) \hat{A}_t, \text{clip}(r_t(\theta), 1-\epsilon, 1+\epsilon) \hat{A}_t)] - \beta \text{KL}(\pi_\theta || \pi_{ref})$$

Key features include:
- **Dual-Clipping**: Imposes an additional lower bound on the objective when advantages are negative to prevent excessive updates [nemo_rl/algorithms/loss/loss_functions.py:123-125]().
- **CISPO**: Clipped Importance Sampling Policy Optimization, which clips IS weights as detached coefficients [nemo_rl/algorithms/loss/loss_functions.py:159]().
- **VAPO Support**: Adds a weighted NLL loss term on positive examples to stabilize training [nemo_rl/algorithms/loss/loss_functions.py:162-164]().

### Importance Sampling Correction
To handle off-policy data (crucial for Async GRPO), NeMo RL implements several correction techniques via `truncated_importance_sampling_type` [nemo_rl/algorithms/loss/loss_functions.py:141-149]():
- **TIS (Truncated Importance Sampling)**: Clamps IS weights to `[min, max]` [nemo_rl/algorithms/loss/loss_functions.py:142]().
- **ICE-POP**: Zeroes out tokens with IS weights outside `[min, max]` [nemo_rl/algorithms/loss/loss_functions.py:143]().
- **seq-mask-tis**: Zeroes out sequences by geometric-mean IS ratio, applying non-truncated token IS correction [nemo_rl/algorithms/loss/loss_functions.py:144]().

Sources: [nemo_rl/algorithms/loss/loss_functions.py:92-164](), [nemo_rl/algorithms/loss/loss_functions.py:255-349]()

## SFT and DPO Losses

### NLLLossFn
Used for Supervised Fine-Tuning, it computes the standard cross-entropy over unmasked tokens [nemo_rl/algorithms/loss/loss_functions.py:383-445](). It uses `global_valid_toks` for normalization across the entire distributed batch [nemo_rl/algorithms/loss/loss_functions.py:439]().

### DPOLossFn
Implements RL-free preference learning [nemo_rl/algorithms/loss/loss_functions.py:448-586]().
- **Preference Loss**: Uses the Bradley-Terry model to increase the likelihood of chosen responses over rejected ones [nemo_rl/algorithms/loss/loss_functions.py:509-510]().
- **SFT Constraint**: Optionally includes an NLL loss term on the chosen responses to maintain model stability [nemo_rl/algorithms/loss/loss_functions.py:546-566]().
- **Average Logprobs**: Supports averaging logprobs over sequence length for preference and SFT terms [nemo_rl/algorithms/loss/loss_functions.py:456-457]().

Sources: [nemo_rl/algorithms/loss/loss_functions.py:383-586](), [tests/unit/algorithms/test_loss_functions.py:125-214]()

## Distillation and Draft Losses

### DistillationLossFn
Facilitates knowledge transfer by aligning student logprobs with teacher top-k logits [nemo_rl/algorithms/loss/loss_functions.py:682-825]().
- Supports **Forward KL**, **Reverse KL**, and **Mixed KL** [nemo_rl/algorithms/loss/loss_functions.py:752-775]().
- **Zero-outside-topk**: Optionally zeroes out student probabilities for tokens not in the teacher's top-k set [nemo_rl/algorithms/loss/loss_functions.py:737-746]().

### DraftCrossEntropyLossFn
Computes soft-target cross-entropy for speculative decoding draft models [nemo_rl/algorithms/loss/loss_functions.py:49-90](). It utilizes `DistributedCrossEntropy` [nemo_rl/distributed/model_utils.py:22]() for efficient calculation across tensor parallel groups when `vocab_parallel_group` is provided [nemo_rl/algorithms/loss/loss_functions.py:71-78]().

Sources: [nemo_rl/algorithms/loss/loss_functions.py:49-90](), [nemo_rl/algorithms/loss/loss_functions.py:682-825]()

## Sequence Packing Wrappers

NeMo RL uses wrappers to handle data where multiple sequences are packed into a single tensor for efficiency.

### SequencePackingLossWrapper
Iterates through packed sequences one by one, slicing the logits and data tensors to avoid excessive padding during loss calculation [nemo_rl/algorithms/loss/wrapper.py:28-166]().

### SequencePackingFusionLossWrapper
A more optimized wrapper that utilizes fused kernels (like `LinearCEFusion`) to compute loss directly on packed sequences without explicit slicing [nemo_rl/algorithms/loss/wrapper.py:169-232]().

**Natural Language Space to Code Entity Space: Sequence Packing**
```mermaid
graph LR
    subgraph "Packed Data Input"
        CuSeqLens["cu_seqlens_padded<br/>Cumulative sequence lengths"]
        PackedLogits["Packed Logits<br/>Total tokens across batch"]
    end

    subgraph "Wrapper Logic"
        Iterate["Loop over sequences<br/>nemo_rl/algorithms/loss/wrapper.py:86"]
        Slice["Slice Logits/Data<br/>nemo_rl/algorithms/loss/wrapper.py:123"]
        Compute["Call wrapped loss_fn<br/>nemo_rl/algorithms/loss/wrapper.py:136"]
    end

    CuSeqLens --> Iterate
    PackedLogits --> Slice
    Iterate --> Slice
    Slice --> Compute
```
Sources: [nemo_rl/algorithms/loss/wrapper.py:28-166](), [nemo_rl/models/megatron/data.py:53-82]()

## Distributed Logprob Calculation

Loss functions rely on `DistributedLogprob` and its variants to compute log probabilities across Tensor Parallel (TP) and Context Parallel (CP) groups.

- **`DistributedLogprob`**: A custom autograd function for computing logprobs in a distributed setting [nemo_rl/distributed/model_utils.py:108-206]().
- **`from_parallel_logits_to_logprobs`**: High-level utility that handles TP and CP sharding to produce logprobs for specific target tokens [nemo_rl/distributed/model_utils.py:209-269]().
- **`_compute_distributed_log_softmax`**: Computes stable distributed log softmax across TP workers [nemo_rl/distributed/model_utils.py:33-68]().

Sources: [nemo_rl/distributed/model_utils.py:33-269](), [nemo_rl/algorithms/loss/utils.py:75-107]()

---

# Page: DAPO and ProRLv2

# DAPO and ProRLv2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/deepseek.md](docs/guides/deepseek.md)
- [examples/configs/grpo_math_1B.yaml](examples/configs/grpo_math_1B.yaml)
- [examples/configs/grpo_sliding_puzzle.yaml](examples/configs/grpo_sliding_puzzle.yaml)
- [examples/configs/recipes/llm/grpo-dapomath17k-dsv3-megatron.yaml](examples/configs/recipes/llm/grpo-dapomath17k-dsv3-megatron.yaml)
- [examples/configs/recipes/llm/grpo-gptoss-20b-8n8g-megatron.yaml](examples/configs/recipes/llm/grpo-gptoss-20b-8n8g-megatron.yaml)
- [examples/configs/recipes/llm/performance/dapo-deepseek-v3-64n8g.v2.yaml](examples/configs/recipes/llm/performance/dapo-deepseek-v3-64n8g.v2.yaml)
- [examples/configs/recipes/llm/performance/grpo-deepseek-v3-32n8g.yaml](examples/configs/recipes/llm/performance/grpo-deepseek-v3-32n8g.yaml)
- [examples/configs/recipes/llm/performance/grpo-qwen3-235b-16n8g.yaml](examples/configs/recipes/llm/performance/grpo-qwen3-235b-16n8g.yaml)
- [examples/configs/recipes/llm/performance/grpo-qwen3-30ba3b-4n4g.yaml](examples/configs/recipes/llm/performance/grpo-qwen3-30ba3b-4n4g.yaml)
- [examples/configs/recipes/llm/performance/grpo-qwen3-30ba3b-4n8g-40K.yaml](examples/configs/recipes/llm/performance/grpo-qwen3-30ba3b-4n8g-40K.yaml)
- [examples/configs/recipes/llm/performance/grpo-qwen3-30ba3b-4n8g.yaml](examples/configs/recipes/llm/performance/grpo-qwen3-30ba3b-4n8g.yaml)
- [examples/configs/sft_openmathinstruct2.yaml](examples/configs/sft_openmathinstruct2.yaml)
- [nemo_rl/algorithms/grpo.py](nemo_rl/algorithms/grpo.py)
- [nemo_rl/algorithms/grpo_sync.py](nemo_rl/algorithms/grpo_sync.py)
- [nemo_rl/algorithms/loss/loss_functions.py](nemo_rl/algorithms/loss/loss_functions.py)
- [nemo_rl/algorithms/utils.py](nemo_rl/algorithms/utils.py)
- [nemo_rl/utils/logger.py](nemo_rl/utils/logger.py)
- [tests/unit/algorithms/test_grpo.py](tests/unit/algorithms/test_grpo.py)
- [tests/unit/algorithms/test_loss_functions.py](tests/unit/algorithms/test_loss_functions.py)
- [tests/unit/algorithms/test_utils.py](tests/unit/algorithms/test_utils.py)
- [tests/unit/reference_configs/grpo_math_1B.yaml](tests/unit/reference_configs/grpo_math_1B.yaml)
- [tests/unit/utils/test_logger.py](tests/unit/utils/test_logger.py)

</details>



Decoupled Clip and Dynamic Sampling Policy Optimization (**DAPO**) is a set of training stability and efficiency techniques designed to improve Group Relative Policy Optimization (GRPO). **ProRLv2** is a consolidated bundle of these techniques, including Reinforce++ baselines and specific reward shaping strategies, optimized for large-scale models like DeepSeek-V3.

## Overview

DAPO and ProRLv2 address common instabilities in large-scale RL post-training:
*   **Decoupled Clipping**: Uses separate clipping thresholds for positive and negative advantages to prevent premature convergence or divergence.
*   **Dynamic Sampling**: Improves sample efficiency by discarding prompts where all generated completions have zero reward variance (e.g., all correct or all incorrect).
*   **Overlong Reward Shaping**: Penalizes responses that exceed target lengths to prevent "reward hacking" through verbosity.
*   **Reinforce++ Baseline**: Integrates an improved advantage estimation baseline for variance reduction.
*   **Token-Level PG Loss**: Standardizes policy gradient calculations at the token level for finer-grained updates.

## System Architecture and Data Flow

The implementation of DAPO and ProRLv2 is integrated into the core GRPO training loop in `nemo_rl/algorithms/grpo.py` [nemo_rl/algorithms/grpo.py:39-41]().

### DAPO Logic Flow
The following diagram illustrates how DAPO-specific features (Dynamic Sampling and Decoupled Clipping) interact with the standard GRPO rollout and training process.

**DAPO Training Loop Integration**
```mermaid
graph TD
    subgraph "Experience Generation"
        A["DataLoader"] --> B["Generate Completions"]
        B --> C["Compute Rewards"]
        C --> D{"grpo.use_dynamic_sampling?"}
        D -- "Yes" --> E["dynamic_sampling()"]
        E -- "Filter Low Variance" --> F["Filtered Trajectories"]
        D -- "No" --> F
    end

    subgraph "Advantage & Loss"
        F --> G["Advantage Estimator"]
        G --> H["ClippedPGLossFn"]
        H --> I["Decoupled Clipping Logic"]
    end

    subgraph "Code Entities"
        E_code["nemo_rl.algorithms.grpo.dynamic_sampling"]
        H_code["nemo_rl.algorithms.loss.ClippedPGLossFn"]
        I_code["nemo_rl.algorithms.loss.ClippedPGLossConfig"]
    end

    E -.-> E_code
    H -.-> H_code
    I -.-> I_code
```
**Sources:** [nemo_rl/algorithms/grpo.py:181-185](), [nemo_rl/algorithms/grpo.py:1255-1320](), [nemo_rl/algorithms/loss/loss_functions.py:110-113]()

## Key Components

### 1. Decoupled Clipping (Clip-Higher)
Standard PPO/GRPO uses a single epsilon for clipping the probability ratio. DAPO introduces `ratio_clip_max` (Clip-Higher) and `ratio_clip_min` (Clip-Lower) along with a coefficient `ratio_clip_c` to control the importance sampling weight more granularly.

*   **Implementation**: Defined in `ClippedPGLossConfig` [nemo_rl/algorithms/loss/loss_functions.py:110-113]() and applied within the `ClippedPGLossFn` forward pass [nemo_rl/algorithms/loss/loss_functions.py:180-200]().
*   **Logic**: If `ratio_clip_c` is set, it scales the importance sampling correction to maintain stability during large updates.

**Sources:** [nemo_rl/algorithms/loss/loss_functions.py:110-113](), [nemo_rl/algorithms/loss/loss_functions.py:180-200](), [examples/configs/grpo_math_1B.yaml:86-88]()

### 2. Dynamic Sampling
Dynamic sampling optimizes the training process by ensuring the model only learns from "informative" groups. A group is considered uninformative if all completions have the same reward (zero standard deviation).

*   **Function**: `dynamic_sampling` in `nemo_rl/algorithms/grpo.py` [nemo_rl/algorithms/grpo.py:1255-1320]() or `_apply_dynamic_sampling` in `nemo_rl/algorithms/grpo_sync.py` [nemo_rl/algorithms/grpo_sync.py:135-177]() for the TQ-mediated path.
*   **Mechanism**: It checks the standard deviation of rewards within a prompt group using `calculate_baseline_and_std_per_prompt` [nemo_rl/algorithms/grpo.py:1286](). If `std == 0`, the prompt is discarded.
*   **Config**: Controlled by `use_dynamic_sampling` and `dynamic_sampling_max_gen_batches` [nemo_rl/algorithms/grpo.py:181-185]().

**Sources:** [nemo_rl/algorithms/grpo.py:181-185](), [nemo_rl/algorithms/grpo.py:1255-1320](), [nemo_rl/algorithms/grpo_sync.py:135-177](), [tests/unit/algorithms/test_grpo.py:53]()

### 3. Overlong Reward Shaping
To prevent models from becoming excessively verbose to maximize rewards, DAPO applies a penalty based on token length.

*   **Config**: `RewardShapingConfig` [nemo_rl/algorithms/grpo.py:167-179]() includes `overlong_buffer_length`, `overlong_buffer_penalty`, and `max_response_length`.
*   **Implementation**: `apply_reward_shaping` is called after rewards are calculated but before advantage estimation [nemo_rl/algorithms/reward_functions.py:56-70]().

**Sources:** [nemo_rl/algorithms/grpo.py:167-179](), [nemo_rl/algorithms/reward_functions.py:56-70](), [examples/configs/grpo_math_1B.yaml:30-34]()

### 4. Reinforce++ Advantage Estimator
ProRLv2 utilizes the `ReinforcePlusPlusAdvantageEstimator` which provides a more stable baseline for policy gradients compared to standard leave-one-out GRPO baselines.

*   **Class**: `ReinforcePlusPlusAdvantageEstimator` imported in `grpo.py` [nemo_rl/algorithms/grpo.py:39]().
*   **Usage**: Configured via `adv_estimator` with `name: "reinforce_plus_plus"` and `minus_baseline: true` [nemo_rl/algorithms/grpo.py:146-156]().

**Sources:** [nemo_rl/algorithms/grpo.py:39](), [nemo_rl/algorithms/grpo.py:146-156](), [examples/configs/grpo_math_1B.yaml:37-41]()

### 5. CISPO (Clipped Importance Sampling Policy Optimization)
ProRLv2 supports CISPO, which clips importance sampling weights as detached coefficients instead of hard ratio clipping, improving gradient stability.

*   **Implementation**: Enabled via `use_cispo: true` in `ClippedPGLossConfig` [nemo_rl/algorithms/loss/loss_functions.py:159]().
*   **Code Reference**: Handled within the `ClippedPGLossFn` logic [nemo_rl/algorithms/loss/loss_functions.py:202-205]().

**Sources:** [nemo_rl/algorithms/loss/loss_functions.py:159](), [nemo_rl/algorithms/loss/loss_functions.py:202-205](), [examples/configs/grpo_math_1B.yaml:105]()

## Configuration

DAPO and ProRLv2 are configured via YAML recipes. Key parameters are nested under `grpo` and `loss_fn`.

| Parameter | Location | Description |
| :--- | :--- | :--- |
| `use_dynamic_sampling` | `grpo` | Enables filtering of zero-variance reward groups [examples/configs/grpo_math_1B.yaml:27](). |
| `dynamic_sampling_max_gen_batches` | `grpo` | Maximum generation attempts for dynamic sampling [examples/configs/grpo_math_1B.yaml:28](). |
| `ratio_clip_max` | `loss_fn` | Upper bound for importance sampling clipping [examples/configs/grpo_math_1B.yaml:88](). |
| `ratio_clip_min` | `loss_fn` | Lower bound for importance sampling clipping [examples/configs/grpo_math_1B.yaml:87](). |
| `reward_shaping` | `grpo` | Configuration for length-based penalties [examples/configs/grpo_math_1B.yaml:30-34](). |
| `adv_estimator` | `grpo` | Selects estimator: `grpo`, `gdpo`, or `reinforce_plus_plus` [examples/configs/grpo_math_1B.yaml:37-41](). |
| `token_level_loss` | `loss_fn` | If `true`, applies loss at the token level [examples/configs/grpo_math_1B.yaml:102](). |
| `use_cispo` | `loss_fn` | If `true`, enables CISPO for clipped IS-weight policy optimization [examples/configs/grpo_math_1B.yaml:105](). |

**Sources:** [examples/configs/grpo_math_1B.yaml:19-41](), [examples/configs/grpo_math_1B.yaml:86-105]()

## Implementation Mapping

This table maps conceptual features to their specific code implementations.

| Feature | Code Entity | File Path |
| :--- | :--- | :--- |
| **Dynamic Sampling** | `dynamic_sampling()` | [nemo_rl/algorithms/grpo.py:1255]() |
| **Decoupled Clipping** | `ClippedPGLossFn` | [nemo_rl/algorithms/loss/loss_functions.py:161]() |
| **Reward Shaping** | `apply_reward_shaping()` | [nemo_rl/algorithms/reward_functions.py:56]() |
| **Reinforce++** | `ReinforcePlusPlusAdvantageEstimator` | [nemo_rl/algorithms/advantage_estimator.py:39]() |
| **CISPO** | `use_cispo` | [nemo_rl/algorithms/loss/loss_functions.py:159]() |
| **Token-Level PG Loss** | `token_level_loss` | [nemo_rl/algorithms/loss/loss_functions.py:111]() |

**Sources:** [nemo_rl/algorithms/grpo.py:1255](), [nemo_rl/algorithms/loss/loss_functions.py:111](), [nemo_rl/algorithms/loss/loss_functions.py:159](), [nemo_rl/algorithms/loss/loss_functions.py:161](), [nemo_rl/algorithms/reward_functions.py:56](), [nemo_rl/algorithms/advantage_estimator.py:39]()

---

# Page: PPO and CISPO

# PPO and CISPO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/about/algorithms/cispo.md](docs/about/algorithms/cispo.md)
- [docs/about/algorithms/grpo.md](docs/about/algorithms/grpo.md)
- [docs/about/algorithms/index.md](docs/about/algorithms/index.md)
- [docs/about/algorithms/ppo.md](docs/about/algorithms/ppo.md)
- [docs/guides/cispo.md](docs/guides/cispo.md)
- [docs/guides/ppo.md](docs/guides/ppo.md)
- [examples/configs/ppo_math_1B.yaml](examples/configs/ppo_math_1B.yaml)
- [examples/configs/ppo_math_1B_megatron.yaml](examples/configs/ppo_math_1B_megatron.yaml)
- [examples/configs/recipes/llm/grpo-cispo-mm1-async-lag1-highoffpolicy-qwen3-30ba3b-3n8g-megatron-cispo.yaml](examples/configs/recipes/llm/grpo-cispo-mm1-async-lag1-highoffpolicy-qwen3-30ba3b-3n8g-megatron-cispo.yaml)
- [examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-noncolocated.yaml](examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-noncolocated.yaml)
- [examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-valuetp2sp.yaml](examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-valuetp2sp.yaml)
- [examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-megatron-valuetp2sp-dynbatch.yaml](examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-megatron-valuetp2sp-dynbatch.yaml)
- [examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-megatron-valuetp2sp-pp2cp2-pack.yaml](examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-megatron-valuetp2sp-pp2cp2-pack.yaml)
- [examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-2n8g-megatron-valuetp2sp-dynbatch-noncolocated.yaml](examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-2n8g-megatron-valuetp2sp-dynbatch-noncolocated.yaml)
- [examples/run_ppo.py](examples/run_ppo.py)
- [nemo_rl/algorithms/ppo.py](nemo_rl/algorithms/ppo.py)
- [nemo_rl/models/value/config.py](nemo_rl/models/value/config.py)
- [tests/functional/L1_Functional_Tests_PPO.sh](tests/functional/L1_Functional_Tests_PPO.sh)
- [tests/functional/ppo_automodel.sh](tests/functional/ppo_automodel.sh)
- [tests/functional/ppo_megatron_non_colocated.sh](tests/functional/ppo_megatron_non_colocated.sh)
- [tests/functional/ppo_non_colocated.sh](tests/functional/ppo_non_colocated.sh)
- [tests/test_suites/llm/grpo-cispo-mm1-async-lag1-highoffpolicy-qwen3-30ba3b-3n8g-megatron-cispo.sh](tests/test_suites/llm/grpo-cispo-mm1-async-lag1-highoffpolicy-qwen3-30ba3b-3n8g-megatron-cispo.sh)
- [tests/test_suites/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-noncolocated.sh](tests/test_suites/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-noncolocated.sh)
- [tests/test_suites/llm/ppo-qwen2.5-1.5b-gsm8k-2n8g-megatron-valuetp2sp-dynbatch-noncolocated.sh](tests/test_suites/llm/ppo-qwen2.5-1.5b-gsm8k-2n8g-megatron-valuetp2sp-dynbatch-noncolocated.sh)
- [tests/unit/algorithms/test_ppo.py](tests/unit/algorithms/test_ppo.py)
- [tests/unit/models/value/test_dtensor_value_worker.py](tests/unit/models/value/test_dtensor_value_worker.py)
- [tests/unit/models/value/test_megatron_value_worker.py](tests/unit/models/value/test_megatron_value_worker.py)
- [tests/unit/reference_configs/distillation_math.yaml](tests/unit/reference_configs/distillation_math.yaml)
- [tests/unit/reference_configs/dpo.yaml](tests/unit/reference_configs/dpo.yaml)
- [tests/unit/reference_configs/ppo_math_1B_megatron.yaml](tests/unit/reference_configs/ppo_math_1B_megatron.yaml)
- [tests/unit/reference_configs/sft.yaml](tests/unit/reference_configs/sft.yaml)

</details>



This page documents the implementation of **Proximal Policy Optimization (PPO)** and **Clipped Importance Sampling Policy Optimization (CISPO)** in NeMo RL. While both are policy gradient algorithms, PPO utilizes an actor-critic architecture with a value model and Generalized Advantage Estimation (GAE), whereas CISPO is a GRPO-family objective that modifies how importance sampling weights are handled to improve stability.

## Proximal Policy Optimization (PPO)

PPO in NeMo RL is implemented as a synchronous actor-critic algorithm. Unlike GRPO, which uses group-relative rewards for advantage estimation, PPO relies on a learned **Value Model** to estimate the state-value function $V(s)$ and compute advantages using Generalized Advantage Estimation (GAE) [nemo_rl/algorithms/ppo.py:28-31]().

### Actor-Critic Architecture
The PPO implementation manages two distinct models:
1.  **Policy (Actor):** Generates responses and is updated via the clipped policy gradient loss [nemo_rl/algorithms/ppo.py:41]().
2.  **Value Model (Critic):** Estimates the expected return and is updated via Mean Squared Error (MSE) loss against the target returns [nemo_rl/algorithms/loss/loss_functions.py:47]().

The training loop supports a `policy_training_start_step` configuration, allowing the value model to "warm up" and provide stable advantage estimates before the policy starts training [nemo_rl/algorithms/ppo.py:138-141]().

### Advantage Estimation and GAE
PPO supports multiple advantage estimators configured via `AdvEstimatorConfig` [nemo_rl/algorithms/ppo.py:106-119]():
*   **GAE (Generalized Advantage Estimation):** Uses `gae_lambda` and `gae_gamma` to balance bias and variance [nemo_rl/algorithms/ppo.py:111-112]().
*   **VAPO Decoupled GAE:** A variant (arXiv:2504.05118) that allows using different $\lambda$ values for the value target and the policy advantage (`gae_lambda_value` vs `gae_lambda_policy`) [nemo_rl/algorithms/ppo.py:114-115]().
*   **Length-Adaptive $\lambda$:** Implements $\lambda_{\text{policy}} = 1 - 1/(\alpha \cdot l)$, where $l$ is the sequence length, to adapt the estimator to different response lengths [nemo_rl/algorithms/ppo.py:117-118]().

### Value Model Implementation (Megatron and DTensor)
The value model is implemented using the `Value` class [nemo_rl/models/value/lm_value.py:1-10](), which wraps a `RayWorkerGroup` of `ValueInterface` workers. It supports both the **Megatron-Core backend** (`value.megatron_cfg.enabled: true`) and the **DTensor backend** (`value.dtensor_cfg.enabled: true`) [nemo_rl/models/value/config.py:100-101](). The LM head of the base model is replaced by a `LinearForLastLayer` (hidden_size $\to$ 1) value head [tests/unit/models/value/test_megatron_value_worker.py:19-21]().

#### Value Model Data Flow
The value model produces per-token values. The implementation shifts these values right by 1 so that `values[t]` corresponds to the value of the state *before* token `t` is generated [tests/unit/models/value/test_dtensor_value_worker.py:54-55](). This is handled by `right_shift_values` [tests/unit/models/value/test_dtensor_value_worker.py:54]() and `RightShiftLossWrapper` [tests/unit/models/value/test_dtensor_value_worker.py:76]().

### PPO System Architecture
The following diagram illustrates the relationship between the PPO trainer, the Policy, and the Value Model.

**Diagram: PPO Actor-Critic Data Flow**
```mermaid
graph TD
    subgraph Trainer ["nemo_rl.algorithms.ppo.py"]
        LOOP["ppo_train loop"]
        GAE["GeneralizedAdvantageEstimator"]
    end

    subgraph Models ["Code Entities"]
        POL["Policy (Actor)"]
        VAL["Value (Critic)"]
    end

    subgraph LossFunctions ["Loss Functions"]
        PGLOSS["ClippedPGLossFn"]
        VLLOSS["MseValueLossFn"]
    end

    LOOP -->|generate| POL
    LOOP -->|rollout| ENV["EnvironmentInterface"]
    ENV -->|rewards| GAE
    VAL -->|values| GAE
    GAE -->|advantages| PGLOSS
    GAE -->|returns| VLLOSS
    
    PGLOSS -->|update| POL
    VLLOSS -->|update| VAL
```
Sources: [nemo_rl/algorithms/ppo.py:106-181](), [nemo_rl/models/value/lm_value.py:1-10](), [nemo_rl/algorithms/loss/loss_functions.py:47-179]()

### Deployment Architectures
By default, PPO uses a colocated architecture where the **policy**, **value model**, and **generation engine** share one `RayVirtualCluster`. GPU memory is managed by offloading models to CPU between stages: the value model is loaded to GPU only during its inference and training phases, then offloaded to make room for the other components [docs/guides/ppo.md:39-42]().

PPO also supports non-colocated vLLM generation. In this mode, the policy and value model continue to time-share one training `RayVirtualCluster`, while vLLM runs on a separate inference `RayVirtualCluster` in the same Ray cluster. Updated policy weights are transferred to vLLM through the cross-cluster collective refit path [docs/guides/ppo.md:44-47]().

```yaml
policy:
  generation:
    backend: vllm
    colocated:
      enabled: false
      resources:
        gpus_per_node: 2
        num_nodes: null
```
Sources: [docs/guides/ppo.md:39-59](), [examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-noncolocated.yaml:28-32]()

### Value Model Configuration
The value model is configured under the `value` block in the YAML configuration.
```yaml
value:
  model_name: ${policy.model_name}       # Same architecture as policy
  train_global_batch_size: 512
  train_micro_batch_size: 4
  max_total_sequence_length: 16384
  precision: "bfloat16"

  megatron_cfg:
    enabled: true
    tensor_model_parallel_size: 1
    pipeline_model_parallel_size: 1
    context_parallel_size: 1
    activation_checkpointing: false

    optimizer:
      optimizer: "adam"
      lr: 2.0e-6                         # Typically higher than policy LR
      weight_decay: 0.1
      clip_grad: 1.0

    scheduler:
      lr_decay_style: "constant"
      lr_warmup_iters: 10

    distributed_data_parallel_config:
      overlap_grad_reduce: true
      overlap_param_gather: true
      data_parallel_sharding_strategy: "optim_grads_params"
```
Sources: [docs/guides/ppo.md:61-91](), [nemo_rl/models/value/config.py:1-101]()

## Clipped Importance Sampling Policy Optimization (CISPO)

CISPO is a policy optimization objective designed for the GRPO family. It is enabled by setting `use_cispo: True` in the `ClippedPGLossConfig` [nemo_rl/algorithms/loss/loss_functions.py:141]().

### Technical Objective
In standard PPO/GRPO, the probability ratio $r_t(\theta) = \frac{\pi_\theta(a_t|s_t)}{\pi_{\theta_{old}}(a_t|s_t)}$ is clipped directly. CISPO (arXiv:2506.13585) instead treats the clipped importance sampling weights as detached coefficients [nemo_rl/algorithms/loss/loss_functions.py:170]().

When `use_cispo` is enabled, the loss calculation in `ClippedPGLossFn` changes how the gradients are propagated through the importance sampling ratio. This is particularly useful in high off-policy scenarios, such as the "Async Lag-1" recipe where the policy being trained is significantly ahead of the rollout policy [docs/about/algorithms/index.md:11]().

### Loss Function Implementation
The `ClippedPGLossFn` is a generalized class that implements PPO, GRPO, and CISPO based on configuration [nemo_rl/algorithms/loss/loss_functions.py:161-171]().

| Feature | PPO/GRPO | CISPO |
| :--- | :--- | :--- |
| **Ratio Clipping** | `torch.clamp(ratio, 1-eps, 1+eps)` | Detached IS-weight clipping |
| **KL Penalty** | Applied to loss or reward | Usually applied to loss |
| **Primary Use** | Standard On-Policy RL | High Off-Policy Stability |

**Diagram: Loss Function Abstraction**
```mermaid
graph LR
    subgraph Config ["nemo_rl.algorithms.loss.loss_functions"]
        CFG["ClippedPGLossConfig"]
    end

    subgraph Implementation ["nemo_rl.algorithms.loss.loss_functions"]
        FN["ClippedPGLossFn"]
    end

    CFG -->|use_cispo=True| FN
    CFG -->|disable_ppo_ratio=True| FN
    
    FN -->|Logic| PPO["Standard PPO"]
    FN -->|Logic| GRPO["Standard GRPO"]
    FN -->|Logic| CISPO["CISPO Objective"]
```
Sources: [nemo_rl/algorithms/loss/loss_functions.py:92-145](), [nemo_rl/algorithms/loss/loss_functions.py:161-180]()

## Configuration and Recipes

### PPO Configuration
PPO is configured via the `ppo` block in YAML files. Key parameters include:
*   `ppo_epochs`: Number of optimization passes over the collected rollout data [nemo_rl/algorithms/ppo.py:131]().
*   `adv_estimator`: Configures GAE parameters [nemo_rl/algorithms/ppo.py:137]().
*   `reward_scaling`: Maps raw rewards to a target interval (e.g., [-1, 1] for DAPO-style PPO) [nemo_rl/algorithms/ppo.py:133]().

### Example: PPO-DAPO
A common recipe combines PPO with **DAPO** (Decoupled Clip and Dynamic Sampling) techniques, featuring asymmetric clipping and no KL penalty [examples/configs/ppo_math_1B_megatron.yaml:1-3]().

```yaml
ppo:
  ppo_epochs: 4
  adv_estimator:
    name: "gae"
    gae_lambda: 0.95
    normalize_advantages: true
loss_fn:
  reference_policy_kl_penalty: 0.0
  ratio_clip_min: 0.2
  ratio_clip_max: 0.28 # Asymmetric clipping
  ratio_clip_c: 10     # Dual-clip
```
Sources: [examples/configs/ppo_math_1B_megatron.yaml:5-75](), [nemo_rl/algorithms/ppo.py:106-141]()

### CISPO Configuration
CISPO is typically used in asynchronous GRPO setups to handle the "lag" between the generation policy and the training policy.

```yaml
loss_fn:
  use_cispo: true
  use_importance_sampling_correction: true
```
Sources: [nemo_rl/algorithms/loss/loss_functions.py:121-141](), [docs/about/algorithms/cispo.md:1-10]()

## Key Files and Functions

| Entity | Location | Role |
| :--- | :--- | :--- |
| `ppo_train` | [nemo_rl/algorithms/ppo.py:185]() | PPO training loop with Value Model management. |
| `ClippedPGLossFn` | [nemo_rl/algorithms/loss/loss_functions.py:161]() | Implements clipped loss for PPO, GRPO, and CISPO. |
| `MseValueLossFn` | [nemo_rl/algorithms/loss/loss_functions.py:47]() | MSE loss for training the Value Model. |
| `GeneralizedAdvantageEstimator` | [nemo_rl/algorithms/advantage_estimator.py:29]() | Computes GAE for PPO. |
| `Value` | [nemo_rl/models/value/lm_value.py:1-10]() | Wrapper for the Value Model, managing workers. |
| `_create_value_test_config` | [tests/unit/models/value/test_megatron_value_worker.py:52]() | Helper to create Megatron ValueConfig for testing. |
| `_create_value_test_config` | [tests/unit/models/value/test_dtensor_value_worker.py:119]() | Helper to create DTensor ValueConfig for testing. |

Sources: [nemo_rl/algorithms/ppo.py:28-84](), [nemo_rl/algorithms/loss/loss_functions.py:47-179](), [nemo_rl/models/value/lm_value.py:1-10](), [tests/unit/models/value/test_megatron_value_worker.py:52](), [tests/unit/models/value/test_dtensor_value_worker.py:119]()

---

# Page: Data Pipeline and Environments

# Data Pipeline and Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/grpo.md](docs/guides/grpo.md)
- [docs/guides/sft.md](docs/guides/sft.md)
- [examples/run_eval.py](examples/run_eval.py)
- [nemo_rl/data/datasets/preference_datasets/__init__.py](nemo_rl/data/datasets/preference_datasets/__init__.py)
- [nemo_rl/data/datasets/preference_datasets/binary_preference_dataset.py](nemo_rl/data/datasets/preference_datasets/binary_preference_dataset.py)
- [nemo_rl/data/datasets/preference_datasets/helpsteer3.py](nemo_rl/data/datasets/preference_datasets/helpsteer3.py)
- [nemo_rl/data/datasets/preference_datasets/preference_dataset.py](nemo_rl/data/datasets/preference_datasets/preference_dataset.py)
- [nemo_rl/data/datasets/response_datasets/__init__.py](nemo_rl/data/datasets/response_datasets/__init__.py)
- [nemo_rl/data/datasets/response_datasets/arrow_text_dataset.py](nemo_rl/data/datasets/response_datasets/arrow_text_dataset.py)
- [nemo_rl/data/datasets/response_datasets/gsm8k.py](nemo_rl/data/datasets/response_datasets/gsm8k.py)
- [nemo_rl/data/datasets/response_datasets/numinamath.py](nemo_rl/data/datasets/response_datasets/numinamath.py)
- [nemo_rl/data/datasets/response_datasets/openr1_math.py](nemo_rl/data/datasets/response_datasets/openr1_math.py)
- [nemo_rl/data/datasets/response_datasets/response_dataset.py](nemo_rl/data/datasets/response_datasets/response_dataset.py)
- [nemo_rl/data/datasets/utils.py](nemo_rl/data/datasets/utils.py)
- [nemo_rl/data/processors.py](nemo_rl/data/processors.py)
- [nemo_rl/environments/nemo_gym.py](nemo_rl/environments/nemo_gym.py)
- [nemo_rl/experience/interfaces.py](nemo_rl/experience/interfaces.py)
- [nemo_rl/experience/rollout_manager.py](nemo_rl/experience/rollout_manager.py)
- [nemo_rl/experience/rollouts.py](nemo_rl/experience/rollouts.py)
- [tests/unit/data/datasets/test_arrow_text_dataset.py](tests/unit/data/datasets/test_arrow_text_dataset.py)
- [tests/unit/data/datasets/test_mmpr_tiny.py](tests/unit/data/datasets/test_mmpr_tiny.py)
- [tests/unit/data/datasets/test_numinamath_dataset.py](tests/unit/data/datasets/test_numinamath_dataset.py)
- [tests/unit/data/datasets/test_response_dataset.py](tests/unit/data/datasets/test_response_dataset.py)
- [tests/unit/data/datasets/test_response_dataset_registry.py](tests/unit/data/datasets/test_response_dataset_registry.py)
- [tests/unit/data/test_data_processor.py](tests/unit/data/test_data_processor.py)
- [tests/unit/environments/test_nemo_gym.py](tests/unit/environments/test_nemo_gym.py)
- [tests/unit/experience/test_rollouts.py](tests/unit/experience/test_rollouts.py)

</details>



## Purpose and Scope

This page explains how data flows through NeMo RL from raw datasets to training batches, and how environments evaluate model outputs. The data pipeline handles loading datasets, applying task-specific processing, formatting data into standardized structures (`DatumSpec`), and coordinating with environment actors for reward computation.

**Related pages:**
- For detailed dataset loading and processing mechanics, see [Dataset Loading and Processing](#5.1)
- For environment interface and implementation details, see [Task Environments](#5.2)
- For NeMo Gym integration specifics, see [NeMo Gym Integration](#5.3)
- For rollout execution mechanics, see [Rollout Execution](#5.4)

## High-Level Data Flow

The data pipeline transforms raw datasets into training batches through several stages, with environments providing feedback on generated outputs.

Title: System Data Flow from Raw Sources to Training
```mermaid
graph TB
    subgraph "Configuration Layer"
        YAML["YAML Config<br/>grpo_math_1B.yaml"]
        DataConfig["DataConfig TypedDict<br/>nemo_rl/data/__init__.py"]
        EnvConfig["Environment Config<br/>env: {math, sliding_puzzle, ...}"]
    end
    
    subgraph "Dataset Loading"
        RawData["Raw Data Sources<br/>JSONL, HuggingFace, Local"]
        DatasetClass["Dataset Classes<br/>OpenMathInstruct2Dataset<br/>DeepScalerDataset<br/>NemoGymDataset"]
        TaskSpec["TaskDataSpec<br/>nemo_rl/data/interfaces.py"]
    end
    
    subgraph "Data Processing"
        Processor["Data Processor<br/>math_hf_data_processor<br/>sft_processor<br/>helpsteer3_data_processor"]
        DatumSpec["DatumSpec<br/>nemo_rl/data/interfaces.py"]
        ProcessedDataset["AllTaskProcessedDataset<br/>Standardized format"]
    end
    
    subgraph "DataLoader Layer"
        SingleLoader["StatefulDataLoader<br/>Checkpointable iterator"]
        MultiLoader["MultipleDataloaderWrapper<br/>Custom sampling logic"]
    end
    
    subgraph "Environment Layer"
        EnvActor["Environment Actors<br/>Ray Remote"]
        MathEnv["MathEnvironment"]
        PuzzleEnv["SlidingPuzzleEnv"]
        NemoGym["NemoGym Actor<br/>nemo_rl/environments/nemo_gym.py"]
    end
    
    subgraph "Training Loop"
        Prompt["Prompts<br/>num_prompts_per_step"]
        Generation["Generation Backend<br/>vLLM/SGLang"]
        Rollout["Rollout Execution<br/>nemo_rl/experience/rollouts.py"]
        Rewards["Rewards + Metadata"]
    end
    
    YAML --> DataConfig
    YAML --> EnvConfig
    DataConfig --> RawData
    RawData --> DatasetClass
    DataConfig --> TaskSpec
    
    DatasetClass --> Processor
    TaskSpec --> Processor
    Processor --> DatumSpec
    DatumSpec --> ProcessedDataset
    
    ProcessedDataset --> SingleLoader
    ProcessedDataset --> MultiLoader
    
    EnvConfig --> EnvActor
    EnvActor --> MathEnv
    EnvActor --> PuzzleEnv
    EnvActor --> NemoGym
    
    SingleLoader --> Prompt
    MultiLoader --> Prompt
    Prompt --> Generation
    Generation --> Rollout
    Rollout --> MathEnv
    Rollout --> PuzzleEnv
    Rollout --> NemoGym
    MathEnv --> Rewards
    PuzzleEnv --> Rewards
    NemoGym --> Rewards
```
Sources: [docs/guides/grpo.md:29-38](), [nemo_rl/data/processors.py:37-187](), [nemo_rl/experience/rollouts.py:15-54]()

## Data Configuration Structure

NeMo RL uses a structured configuration system to define the data pipeline. The `DataConfig` TypedDict governs how training and validation datasets are instantiated.

Title: Data Configuration Hierarchy
```mermaid
graph LR
    subgraph "DataConfig [nemo_rl/data/__init__.py]"
        MaxSeqLen["max_input_seq_length"]
        Shuffle["shuffle"]
        NumWorkers["num_workers"]
        
        subgraph "Dataset Configs"
            Train["train:<br/>ResponseDatasetConfig"]
            Val["validation:<br/>ResponseDatasetConfig"]
            Default["default:<br/>Default settings"]
        end
        
        subgraph "Multiple Dataloader"
            UseMulti["use_multiple_dataloader"]
            NumPerLoader["num_prompts_per_dataloader"]
            CustomFunc["custom_dataloader"]
        end
    end
    
    subgraph "ResponseDatasetConfig"
        DatasetName["dataset_name"]
        DataPath["data_path"]
        PromptFile["prompt_file"]
        EnvName["env_name"]
        SplitValSize["split_validation_size"]
    end
    
    Train --> ResponseDatasetConfig
    Val --> ResponseDatasetConfig
    Default --> ResponseDatasetConfig
```

| Field | Type | Description |
|-------|------|-------------|
| `max_input_seq_length` | `int` | Maximum sequence length for inputs [nemo_rl/data/__init__.py:49]() |
| `num_workers` | `int` | Number of DataLoader workers (8-10 recommended) [nemo_rl/data/__init__.py:59]() |
| `use_multiple_dataloader` | `bool` | Enable multiple dataloader support for GRPO [nemo_rl/data/__init__.py:62]() |
| `split_validation_size` | `float` | Fraction of training data to use for validation [nemo_rl/data/__init__.py:31]() |

Sources: [nemo_rl/data/__init__.py:18-75]()

## DatumSpec: Standardized Data Format

All raw data is transformed into a `DatumSpec`. This ensures that training algorithms like GRPO or SFT receive a uniform data structure regardless of the source.

**Key components of `DatumSpec`:** [nemo_rl/data/interfaces.py:18-33]()
- **`message_log`**: A list of messages (role/content) following the chat template format.
- **`extra_env_info`**: Metadata required by environments, such as the `ground_truth` for math verifiers [nemo_rl/data/processors.py:115]().
- **`loss_multiplier`**: A scalar (usually 1.0) used to mask out samples that exceed `max_seq_length` [nemo_rl/data/processors.py:171-178]().

Sources: [nemo_rl/data/interfaces.py:18-33](), [nemo_rl/data/processors.py:128-134]()

## Data Processor System

Data processors are functions that convert raw dictionary entries from a `Dataset` into the standardized `DatumSpec`.

Title: Processor Execution Flow
```mermaid
graph TB
    subgraph "Processor Input"
        RawEntry["Raw Dict<br/>{'problem': ..., 'answer': ...}"]
        TSpec["TaskDataSpec<br/>prompt_file, system_prompt"]
    end
    
    subgraph "Logic [nemo_rl/data/processors.py]"
        ChatTemp["get_formatted_message_log()"]
        Tokenize["tokenizer()"]
        Truncate["Length Truncation Logic"]
    end
    
    subgraph "Processor Output"
        DSpec["DatumSpec"]
    end
    
    RawEntry --> ChatTemp
    TSpec --> ChatTemp
    ChatTemp --> Tokenize
    Tokenize --> Truncate
    Truncate --> DSpec
```

Common processors include:
- `math_hf_data_processor`: Standard processor for math datasets [nemo_rl/data/processors.py:45]().
- `sft_processor`: Used for supervised fine-tuning, supports BOS/EOS addition [nemo_rl/data/processors.py:140]().
- `helpsteer3_data_processor`: Converts HelpSteer3 preference data into prompts for GRPO [nemo_rl/data/processors.py:37]().
- `preference_preprocessor`: Specifically for Reward Model (RM) and DPO training [nemo_rl/data/processors.py:190]().

Sources: [nemo_rl/data/processors.py:37-210]()

## Dataset Loading and DataLoader

The loading pipeline supports multiple datasets and automatic validation splitting.

1.  **Dataset Instantiation**: `load_response_dataset` is called based on the config [nemo_rl/data/datasets/response_datasets/__init__.py:98](). This function resolves dataset names to classes, including built-in datasets like `OpenMathInstruct2Dataset` [nemo_rl/data/datasets/response_datasets/__init__.py:49]() or external classes via dotted import paths [nemo_rl/data/datasets/utils.py:147-182]().
2.  **Task Processing**: The `AllTaskProcessedDataset` class wraps the raw data and applies the processors [tests/unit/data/test_data_processor.py:95-101]().
3.  **Validation Handling**: Validation sets can be split from training data via `split_validation_size` [docs/guides/grpo.md:71]() or loaded from separate configs [docs/guides/grpo.md:101-123]().
4.  **Collation**: `rl_collate_fn` handles batching of processed data [tests/unit/experience/test_rollouts.py:27]().

Sources: [nemo_rl/data/datasets/response_datasets/__init__.py:98-141](), [nemo_rl/data/datasets/utils.py:147-182](), [tests/unit/data/test_data_processor.py:95-101](), [docs/guides/grpo.md:71](), [docs/guides/grpo.md:101-123](), [tests/unit/experience/test_rollouts.py:27]()

## Task Environments

Environments provide the reward signals during RL training. They are typically implemented as Ray actors to allow for heavy computation (like running code or math verifiers) to happen in parallel with model generation.

Title: Task-to-Environment Mapping
```mermaid
graph TB
    subgraph "Data Samples"
        S1["Sample 1<br/>task_name: 'math'"]
        S2["Sample 2<br/>task_name: 'sliding_puzzle'"]
    end
    
    subgraph "Environment Registry"
        TaskMap["RayActorEnvironmentRegistry"]
    end
    
    subgraph "Ray Actors"
        MEnv["MathEnvironment"]
        PEnv["SlidingPuzzleEnv"]
    end
    
    S1 --> TaskMap
    S2 --> TaskMap
    TaskMap --> MEnv
    TaskMap --> PEnv
```

-   **`MathEnvironment`**: Verifies mathematical answers against ground truth [tests/unit/data/test_data_processor.py:44]().
-   **`SlidingPuzzleEnv`**: A logic-based game environment used for testing complex reasoning [tests/unit/experience/test_rollouts.py:41-46]().
-   **`NemoGym`**: A specialized integration for multi-turn, tool-using environments via HTTP-based communication [nemo_rl/environments/nemo_gym.py:170](). It supports features like detecting invalid tool calls and malformed thinking tags [nemo_rl/environments/nemo_gym.py:131-180]().

For details, see [Task Environments](#5.2) and [NeMo Gym Integration](#5.3).

Sources: [nemo_rl/environments/nemo_gym.py:131-180](), [nemo_rl/environments/nemo_gym.py:170](), [tests/unit/experience/test_rollouts.py:41-46](), [tests/unit/data/test_data_processor.py:44]()

## Rollout and Training Integration

During training, data flows from the dataloader to the generation backend, and then to the environments for feedback.

1.  **Sample Prompts**: The dataloader provides a batch of prompts based on `num_prompts_per_step`.
2.  **Generation**: The policy generates completions. For multi-turn, `AsyncRolloutImpl._run_single_rollout` coordinates multiple steps [nemo_rl/experience/rollout_manager.py:113](). Multimodal data, such as images, is attached to generation inputs via `_add_multimodal_generation_payload` [nemo_rl/experience/rollouts.py:120-169]() and reattached to results via `_reattach_original_multimodal_payloads` [nemo_rl/experience/rollouts.py:171-197]().
3.  **Evaluation**: Generated responses are sent to environments. NeMo Gym uses a `RolloutCollectionHelper` to manage multi-turn trajectories [nemo_rl/environments/nemo_gym.py:162](). Reward components can be extracted and validated for multi-reward scenarios [tests/unit/environments/test_nemo_gym.py:53-134]().
4.  **Reward Shaping**: Techniques like `EffortLevelsConfig` can be applied to penalize overly long responses [nemo_rl/experience/rollouts.py:129-154]().

For details, see [Rollout Execution](#5.4).

Sources: [nemo_rl/experience/rollout_manager.py:113](), [nemo_rl/experience/rollouts.py:120-169](), [nemo_rl/experience/rollouts.py:171-197](), [nemo_rl/environments/nemo_gym.py:162](), [tests/unit/environments/test_nemo_gym.py:53-134](), [nemo_rl/experience/rollouts.py:129-154]()

---

# Page: Dataset Loading and Processing

# Dataset Loading and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/grpo.md](docs/guides/grpo.md)
- [docs/guides/sft.md](docs/guides/sft.md)
- [examples/configs/grpo_multiple_datasets.yaml](examples/configs/grpo_multiple_datasets.yaml)
- [examples/configs/recipes/vlm/vlm_grpo-nemotron-omni-30ba3b-circle-click-2n8g-megatron-tp2ep8.v1.yaml](examples/configs/recipes/vlm/vlm_grpo-nemotron-omni-30ba3b-circle-click-2n8g-megatron-tp2ep8.v1.yaml)
- [examples/configs/recipes/vlm/vlm_grpo-qwen2.5-omni-7b-audiomcq-1n8g-megatron.v1.yaml](examples/configs/recipes/vlm/vlm_grpo-qwen2.5-omni-7b-audiomcq-1n8g-megatron.v1.yaml)
- [examples/configs/recipes/vlm/vlm_grpo-qwen3-omni-30ba3b-audiomcq-4n8g-megatron.v1.yaml](examples/configs/recipes/vlm/vlm_grpo-qwen3-omni-30ba3b-audiomcq-4n8g-megatron.v1.yaml)
- [examples/custom_dataloader/custom_dataloader.py](examples/custom_dataloader/custom_dataloader.py)
- [examples/nemo_gym/run_grpo_nemo_gym.py](examples/nemo_gym/run_grpo_nemo_gym.py)
- [examples/run_eval.py](examples/run_eval.py)
- [examples/run_grpo.py](examples/run_grpo.py)
- [examples/run_grpo_sliding_puzzle.py](examples/run_grpo_sliding_puzzle.py)
- [examples/run_sft.py](examples/run_sft.py)
- [examples/run_vlm_grpo.py](examples/run_vlm_grpo.py)
- [nemo_rl/data/__init__.py](nemo_rl/data/__init__.py)
- [nemo_rl/data/dataloader.py](nemo_rl/data/dataloader.py)
- [nemo_rl/data/datasets/preference_datasets/__init__.py](nemo_rl/data/datasets/preference_datasets/__init__.py)
- [nemo_rl/data/datasets/preference_datasets/binary_preference_dataset.py](nemo_rl/data/datasets/preference_datasets/binary_preference_dataset.py)
- [nemo_rl/data/datasets/preference_datasets/helpsteer3.py](nemo_rl/data/datasets/preference_datasets/helpsteer3.py)
- [nemo_rl/data/datasets/preference_datasets/preference_dataset.py](nemo_rl/data/datasets/preference_datasets/preference_dataset.py)
- [nemo_rl/data/datasets/raw_dataset.py](nemo_rl/data/datasets/raw_dataset.py)
- [nemo_rl/data/datasets/response_datasets/__init__.py](nemo_rl/data/datasets/response_datasets/__init__.py)
- [nemo_rl/data/datasets/response_datasets/arrow_text_dataset.py](nemo_rl/data/datasets/response_datasets/arrow_text_dataset.py)
- [nemo_rl/data/datasets/response_datasets/audiomcq.py](nemo_rl/data/datasets/response_datasets/audiomcq.py)
- [nemo_rl/data/datasets/response_datasets/gsm8k.py](nemo_rl/data/datasets/response_datasets/gsm8k.py)
- [nemo_rl/data/datasets/response_datasets/numinamath.py](nemo_rl/data/datasets/response_datasets/numinamath.py)
- [nemo_rl/data/datasets/response_datasets/openr1_math.py](nemo_rl/data/datasets/response_datasets/openr1_math.py)
- [nemo_rl/data/datasets/response_datasets/response_dataset.py](nemo_rl/data/datasets/response_datasets/response_dataset.py)
- [nemo_rl/data/datasets/utils.py](nemo_rl/data/datasets/utils.py)
- [nemo_rl/data/llm_message_utils.py](nemo_rl/data/llm_message_utils.py)
- [nemo_rl/data/multimodal_utils.py](nemo_rl/data/multimodal_utils.py)
- [nemo_rl/data/processors.py](nemo_rl/data/processors.py)
- [nemo_rl/data/utils.py](nemo_rl/data/utils.py)
- [tests/test_suites/vlm/vlm_grpo-qwen2.5-omni-7b-audiomcq-1n8g-megatron.v1.sh](tests/test_suites/vlm/vlm_grpo-qwen2.5-omni-7b-audiomcq-1n8g-megatron.v1.sh)
- [tests/test_suites/vlm/vlm_grpo-qwen3-omni-30ba3b-audiomcq-4n8g-megatron.v1.sh](tests/test_suites/vlm/vlm_grpo-qwen3-omni-30ba3b-audiomcq-4n8g-megatron.v1.sh)
- [tests/unit/data/datasets/test_arrow_text_dataset.py](tests/unit/data/datasets/test_arrow_text_dataset.py)
- [tests/unit/data/datasets/test_audiomcq_dataset.py](tests/unit/data/datasets/test_audiomcq_dataset.py)
- [tests/unit/data/datasets/test_mmpr_tiny.py](tests/unit/data/datasets/test_mmpr_tiny.py)
- [tests/unit/data/datasets/test_numinamath_dataset.py](tests/unit/data/datasets/test_numinamath_dataset.py)
- [tests/unit/data/datasets/test_response_dataset.py](tests/unit/data/datasets/test_response_dataset.py)
- [tests/unit/data/datasets/test_response_dataset_registry.py](tests/unit/data/datasets/test_response_dataset_registry.py)
- [tests/unit/data/test_data_processor.py](tests/unit/data/test_data_processor.py)
- [tests/unit/data/test_llm_message_utils.py](tests/unit/data/test_llm_message_utils.py)

</details>



This document explains how NeMo RL loads, processes, and prepares datasets for training. It covers dataset classes, the standardized `DatumSpec` format, data processors, and the dataloader system including support for multiple concurrent dataloaders, chat templates, and multimodal data handling.

For information about task environments that consume this data during rollouts, see [Task Environments](5.2). For NeMo Gym integration, see [NeMo Gym Integration](5.3).

---

## Purpose and Scope

The dataset loading and processing system in NeMo RL transforms raw data from various sources (JSONL files, HuggingFace datasets, Arrow files) into a standardized format suitable for training. The system supports:

- Multiple dataset types (response datasets for GRPO/SFT, preference datasets for DPO/RM)
- Task-specific data processing pipelines and chat templates.
- Stateful dataloaders with checkpoint resumption.
- Multiple concurrent dataloaders for mixed-task training.
- Multimodal data handling (images/video) via `PackedTensor`.
- Dynamic batch composition and sequence packing.

**Sources:** [nemo_rl/data/processors.py:1-15]() [nemo_rl/data/llm_message_utils.py:1-35]() [nemo_rl/data/datasets/utils.py:1-35]()

---

## Dataset Architecture Overview

### Data Flow Diagram

```mermaid
graph TB
    subgraph "Raw Data Sources"
        JSONL["JSONL Files<br/>.json, .jsonl, .csv, .parquet"]
        HF["HuggingFace Datasets<br/>load_dataset()"]
        ARROW["Arrow Files<br/>ArrowTextDataset"]
        BUILTIN["Built-in Datasets<br/>OpenMathInstruct2, DeepScaler, etc."]
    end
    
    subgraph "Dataset Classes"
        RD["ResponseDataset<br/>response_dataset.py"]
        PD["PreferenceDataset<br/>preference_dataset.py"]
        BPD["BinaryPreferenceDataset<br/>binary_preference_dataset.py"]
        ATD["ArrowTextDataset<br/>arrow_text_dataset.py"]
        OMI2["OpenMathInstruct2Dataset<br/>openmathinstruct2.py"]
    end
    
    subgraph "Data Processing & Utilities"
        FMT["get_formatted_message_log()<br/>Chat Templates & BOS/EOS"]
        PROC["Data Processors<br/>sft_processor, helpsteer3_data_processor"]
        MM["Multimodal Utils<br/>PackedTensor, load_media_from_message"]
        DS["DatumSpec<br/>Standardized format"]
    end
    
    subgraph "Processed Dataset"
        ATPD["AllTaskProcessedDataset<br/>processed_dataset.py"]
    end
    
    subgraph "Dataloader Layer"
        SDL["StatefulDataLoader<br/>torchdata.stateful_dataloader"]
        MDW["MultipleDataloaderWrapper<br/>dataloader.py"]
    end
    
    JSONL --> RD
    JSONL --> PD
    HF --> RD
    HF --> PD
    HF --> BUILTIN
    ARROW --> ATD
    
    BUILTIN --> OMI2
    
    RD --> FMT
    PD --> FMT
    BPD --> FMT
    ATD --> PROC
    
    FMT --> PROC
    PROC --> MM
    MM --> DS
    DS --> ATPD
    
    ATPD --> SDL
    SDL --> MDW
```

**Dataset Loading Flow:** Raw data sources are loaded via `load_dataset_from_path` [nemo_rl/data/datasets/utils.py:97-144](). Dataset-specific classes format data into message logs. Utilities like `get_formatted_message_log` [nemo_rl/data/llm_message_utils.py:31]() apply chat templates. Data processors convert this to the standardized `DatumSpec` format, which is wrapped in `AllTaskProcessedDataset` and served through the dataloader layer.

**Sources:** [nemo_rl/data/datasets/utils.py:97-144]() [nemo_rl/data/processors.py:37-187]() [nemo_rl/data/llm_message_utils.py:40-127]()

---

## Dataset Classes

### Response Datasets

Response datasets contain input-output pairs used for GRPO, SFT, and Distillation.

**Built-in Response Datasets:**

| Dataset Class | Source | Use Case |
|---------------|--------|----------|
| `ResponseDataset` | Local files or HuggingFace | Generic response data (SFT/GRPO) [nemo_rl/data/datasets/response_datasets/response_dataset.py:21]() |
| `ArrowTextDataset` | `.arrow`, `.parquet`, `.json`, `.txt` | Cross-tokenizer distillation [nemo_rl/data/datasets/response_datasets/arrow_text_dataset.py:33]() |
| `OpenMathInstruct2Dataset` | HuggingFace | Math reasoning [nemo_rl/data/datasets/response_datasets/__init__.py:50]() |
| `DeepScalerDataset` | HuggingFace | RL-tuned math scaling [nemo_rl/data/datasets/response_datasets/__init__.py:28]() |
| `HelpSteer3Dataset` | `nvidia/HelpSteer3` | Helpfulness/Reward alignment [nemo_rl/data/datasets/response_datasets/__init__.py:34]() |

**Sources:** [nemo_rl/data/datasets/response_datasets/response_dataset.py:21-86]() [nemo_rl/data/datasets/response_datasets/arrow_text_dataset.py:33-108]() [nemo_rl/data/datasets/response_datasets/__init__.py:15-95]()

#### ResponseDataset Implementation
The `ResponseDataset` class handles the mapping of custom keys (e.g., `input_key`, `output_key`) to a standardized `messages` format [nemo_rl/data/datasets/response_datasets/response_dataset.py:42-86]().

#### ArrowTextDataset and Packing
`ArrowTextDataset` supports packing consecutive rows into larger samples based on character count via `_pack_generator` [nemo_rl/data/datasets/response_datasets/arrow_text_dataset.py:111-145](). This is particularly useful for distillation where high throughput is required.

### Preference Datasets

Preference datasets contain prompt-chosen-rejected triples for DPO and Reward Model training [docs/guides/rm.md:22-47]().

**Built-in Preference Datasets:**

| Dataset Class | Source | Format |
|---------------|--------|--------|
| `PreferenceDataset` | Generic preference data | Prompt + chosen/rejected message logs [nemo_rl/data/datasets/preference_datasets/preference_dataset.py:21]() |
| `BinaryPreferenceDataset` | Binary preference data | Simplified chosen/rejected strings [nemo_rl/data/datasets/preference_datasets/binary_preference_dataset.py:21]() |

**Sources:** [nemo_rl/data/datasets/preference_datasets/preference_dataset.py:21-86]() [nemo_rl/data/datasets/preference_datasets/binary_preference_dataset.py:21-86]()

---

## LLM Message Utilities and Chat Templates

### Message Log Structure

NeMo RL uses `LLMMessageLogType`, which is a list of dictionaries representing conversation turns [nemo_rl/data/llm_message_utils.py:24]().

```python
# Example Message Log
[
    {"role": "user", "content": "What is 2+2?"},
    {"role": "assistant", "content": "2+2 is 4."}
]
```

### Chat Template Application

The utility `get_formatted_message_log` applies chat templates and handles generation prompts [nemo_rl/data/llm_message_utils.py:31]().

**Key Features:**
- **BOS/EOS Handling**: Automatically adds BOS/EOS tokens based on tokenizer config [nemo_rl/data/datasets/utils.py:54-79]().
- **Double BOS Prevention**: `assert_no_double_bos` ensures templates don't accidentally double-add start tokens [nemo_rl/data/datasets/utils.py:54-75]().
- **System Prompts**: Supports injecting system prompts into the conversation [nemo_rl/data/processors.py:204-230]().

**Sources:** [nemo_rl/data/llm_message_utils.py:22-34]() [nemo_rl/data/datasets/utils.py:54-79]() [nemo_rl/data/processors.py:159-167]()

---

## DatumSpec: Standardized Data Format

`DatumSpec` is the internal exchange format. Every data processor must return this type [nemo_rl/data/processors.py:25]().

```python
class DatumSpec(TypedDict):
    message_log: LLMMessageLogType  # Processed messages with token_ids
    length: int                     # Total sequence length (tokens)
    extra_env_info: dict[str, Any]  # Ground truth, metadata for environments
    loss_multiplier: float          # 1.0 for training, 0.0 for masked/truncated
    idx: int                        # Original dataset index
    task_name: Optional[str]        # Task identifier
```

**Sources:** [nemo_rl/data/processors.py:128-137]() [nemo_rl/data/processors.py:180-187]()

---

## Data Processors

### sft_processor
Processes data for Supervised Fine-Tuning. It applies chat templates and handles sequence truncation by setting `loss_multiplier = 0.0` for sequences exceeding `max_seq_length` [nemo_rl/data/processors.py:140-187]().

### helpsteer3_data_processor
Specifically designed for HelpSteer3 preference data. It converts preference pairs into a format where the preferred completion is the target response [nemo_rl/data/processors.py:37-138]().

### preference_preprocessor
Used for DPO and Reward Model training. It handles the comparison between "chosen" and "rejected" responses, ensuring they share the same prompt context [nemo_rl/data/processors.py:190-210]().

**Sources:** [nemo_rl/data/processors.py:37-210]()

---

## Multimodal Data Handling

NeMo RL supports Vision-Language Models (VLMs) through specialized utilities.

### PackedTensor
Multimodal data (like images) is often variable-sized. `PackedTensor` allows concatenating these into a single flat tensor while maintaining metadata for unpacking [nemo_rl/data/llm_message_utils.py:28]().

### Media Loading
`load_media_from_message` handles the extraction and preprocessing of images/video from message logs using `AutoProcessor` [nemo_rl/data/llm_message_utils.py:32]().

**Sources:** [nemo_rl/data/llm_message_utils.py:27-33]() [nemo_rl/data/datasets/utils.py:81-94]()

---

## Multiple Dataloader System

For algorithms like GRPO that may train on multiple tasks simultaneously, NeMo RL utilizes a wrapper around multiple `StatefulDataLoader` instances.

### System Entity Map

```mermaid
graph LR
    subgraph "Code Entities"
        ATPD["AllTaskProcessedDataset<br/>(processed_dataset.py)"]
        SDL["StatefulDataLoader<br/>(torchdata)"]
        MDW["MultipleDataloaderWrapper<br/>(dataloader.py)"]
    end

    subgraph "Logical Space"
        TASK1["Task: Math"]
        TASK2["Task: Code"]
        MIX["Balanced Batch"]
    end

    TASK1 --> ATPD
    TASK2 --> ATPD
    ATPD --> SDL
    SDL --> MDW
    MDW --> MIX
```

**Implementation Details:**
- **State Management**: The system ensures resumption works correctly across all tasks by saving the state of each underlying dataloader.
- **Data Setup**: `setup_data` in `examples/run_sft.py` demonstrates initializing `AllTaskProcessedDataset` with specific task processors [examples/run_sft.py:60-158]().

**Sources:** [examples/run_sft.py:60-158]() [examples/run_grpo.py:42]()

---

## Key Functions Reference

| Function | Location | Purpose |
|----------|----------|---------|
| `message_log_to_flat_messages` | [nemo_rl/data/llm_message_utils.py:40-127]() | Flattens message logs into tensors for training. |
| `add_loss_mask_to_message_log` | [nemo_rl/data/llm_message_utils.py:145-181]() | Generates `token_loss_mask` based on roles (e.g., train on assistant). |
| `load_dataset_from_path` | [nemo_rl/data/datasets/utils.py:97-144]() | Unified loader for HF, local Arrow, JSON, CSV, and Parquet. |
| `assert_no_double_bos` | [nemo_rl/data/datasets/utils.py:54-79]() | Safety check for tokenizer token insertion. |
| `pil_to_base64` | [nemo_rl/data/datasets/utils.py:81-94]() | Converts PIL images to base64 for multimodal processing. |

**Sources:** [nemo_rl/data/llm_message_utils.py]() [nemo_rl/data/datasets/utils.py]() [nemo_rl/data/processors.py]()

---

# Page: Task Environments

# Task Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/environments.md](docs/guides/environments.md)
- [examples/configs/evals/mmlu_pro.yaml](examples/configs/evals/mmlu_pro.yaml)
- [examples/prompts/mmlu_pro.txt](examples/prompts/mmlu_pro.txt)
- [nemo_rl/environments/games/sliding_puzzle.py](nemo_rl/environments/games/sliding_puzzle.py)
- [nemo_rl/environments/interfaces.py](nemo_rl/environments/interfaces.py)
- [nemo_rl/environments/math_environment.py](nemo_rl/environments/math_environment.py)
- [nemo_rl/environments/nemo_gym.py](nemo_rl/environments/nemo_gym.py)
- [nemo_rl/evals/answer_parsing.py](nemo_rl/evals/answer_parsing.py)
- [nemo_rl/experience/interfaces.py](nemo_rl/experience/interfaces.py)
- [nemo_rl/experience/rollout_manager.py](nemo_rl/experience/rollout_manager.py)
- [nemo_rl/experience/rollouts.py](nemo_rl/experience/rollouts.py)
- [tests/test_suites/release.txt](tests/test_suites/release.txt)
- [tests/unit/environments/test_math_environment.py](tests/unit/environments/test_math_environment.py)
- [tests/unit/environments/test_nemo_gym.py](tests/unit/environments/test_nemo_gym.py)
- [tests/unit/experience/test_rollouts.py](tests/unit/experience/test_rollouts.py)
- [tests/unit/test_envs.py](tests/unit/test_envs.py)

</details>



## Purpose and Scope

Task environments in NeMo RL evaluate model-generated responses and assign rewards during reinforcement learning training. They implement a standardized interface for different evaluation tasks (math, code, games, etc.) and run as Ray Remote Actors to enable parallel evaluation across training steps.

This document covers the environment interface, built-in environment types (including math, code, and VLM), multi-reward support for algorithms like GDPO, and the creation of custom environments.

## Environment Interface

All environments implement the `EnvironmentInterface` abstract base class, which defines a standardized API for reward computation and multi-turn interaction.

### Core Interface Structure

```mermaid
classDiagram
    class EnvironmentInterface {
        <<abstract>>
        +step(message_log_batch, metadata) EnvironmentReturn
        +global_post_process_and_metrics(batch) tuple
    }
    
    class MathEnvironment {
        +step(message_log_batch, metadata)
        -HFVerifyWorker[] workers
    }
    
    class CodeEnvironment {
        +step(message_log_batch, metadata)
        -CodeExecutionWorker[] workers
    }
    
    class SlidingPuzzleEnv {
        +step(message_log_batch, metadata)
    }

    class VLMEnvironment {
        +step(message_log_batch, metadata)
    }

    class NemoGym {
        +step(message_log_batch, metadata)
        +_spinup()
    }
    
    EnvironmentInterface <|-- MathEnvironment
    EnvironmentInterface <|-- CodeEnvironment
    EnvironmentInterface <|-- SlidingPuzzleEnv
    EnvironmentInterface <|-- VLMEnvironment
    EnvironmentInterface <|-- NemoGym
```
The `step` method is a Ray remote call that processes a batch of interactions. Environments are typically instantiated via the `create_env` factory function which looks up the `ENV_REGISTRY`.

**Sources:** [nemo_rl/environments/interfaces.py:52-82](), [nemo_rl/environments/math_environment.py:32-35](), [nemo_rl/environments/utils.py:31-56](), [nemo_rl/environments/utils.py:106-132]()

### Environment Return Type

The `EnvironmentReturn` NamedTuple ensures consistent data flow back to the training algorithm.

| Field | Type | Description |
| :--- | :--- | :--- |
| `observations` | `list[dict[str, str]]` | New observations (e.g., code output or game state). |
| `metadata` | `list[MetadataT]` | Updated environment state/context for the next turn. |
| `next_stop_strings`| `list[list[str] \| None]` | Dynamic stop strings for the next generation turn. |
| `rewards` | `Tensor \| dict[str, Tensor]` | `Tensor[B]` for single-reward, `dict of {name: Tensor[B]}` for multi-reward (e.g. GDPO). |
| `terminateds` | `Tensor` | Boolean flags indicating if the episode ended. |
| `answers` | `list[str \| None]` | Extracted or ground truth answers. |

**Sources:** [nemo_rl/environments/interfaces.py:26-50]()

## Built-in Environment Types

### Math Environment

`MathEnvironment` evaluates mathematical problem-solving. It supports multiple verifier types including standard math, multilingual multiple choice, and DAPO math verifiers.

**Key Components:**
- **`HFVerifyWorker`**: Uses the HuggingFace `math_verify` library to parse and grade LaTeX/boxed expressions. It supports multiple implementations like `hf_math_verify` and `dapo_math_verify` [nemo_rl/environments/math_environment.py:61-143]().
- **`MultilingualMultichoiceVerifyWorker`**: Parses multiple choice answers (A-D) across various languages using regex patterns defined in `answer_parsing.py` [nemo_rl/environments/math_environment.py:145-200]().
- **DAPO Integration**: Supports `dapo_math_verify` for specific reward shaping used in DAPO algorithms [nemo_rl/environments/math_environment.py:31-31]().

**Sources:** [nemo_rl/environments/math_environment.py:1-200](), [nemo_rl/evals/answer_parsing.py:17-64]()

### Code Environment

`CodeEnvironment` provides a sandboxed execution environment for Python code.

**Key Features:**
- **Sandboxing**: Uses a restricted `__builtins__` dictionary and overrides `open` and `__import__` to block risky modules like `os`, `shutil`, and `subprocess` [nemo_rl/environments/code_environment.py:53-58](), [nemo_rl/environments/code_environment.py:171-186]() (not shown in provided files).
- **Interactive Mode**: If the last statement in a `<code>` block is an expression, it is evaluated and the result is returned to the model [nemo_rl/environments/code_environment.py:118-126]() (not shown in provided files).
- **State Persistence**: Metadata tracks the `context` (variables/functions) across multiple turns of execution [nemo_rl/environments/code_environment.py:44-47]() (not shown in provided files).

**Sources:** [nemo_rl/environments/code_environment.py:50-149]() (not shown in provided files)

### VLM and Reward Model Environments

- **`VLMEnvironment`**: Specialized environment for Vision-Language Models, often used in multimodal GRPO pipelines [nemo_rl/environments/utils.py:50-52]() (not shown in provided files), [examples/run_vlm_grpo.py:105-105]() (not shown in provided files).
- **`RewardModelEnvironment`**: Integrates an external reward model as an RL environment, returning model scores as rewards [nemo_rl/environments/utils.py:44-46]() (not shown in provided files).

**Sources:** [nemo_rl/environments/utils.py:31-56]() (not shown in provided files)

### Sliding Puzzle Game

The `SlidingPuzzleEnv` is a multi-turn game environment used to test reasoning and planning.

- **Logic**: Manages a grid (e.g., 3x3) where the model slides tiles into an empty space using commands like `up`, `down`, `left`, `right` or `slide row col` [nemo_rl/environments/games/sliding_puzzle.py:164-190]().
- **State Management**: Uses `SlidingPuzzleMetadata` to track `game_state`, `num_moves`, and `max_moves` [nemo_rl/environments/games/sliding_puzzle.py:37-39]().
- **Indefinite Generation**: The `SlidingPuzzleGameLogic.generate` method can create new puzzle configurations [nemo_rl/environments/games/sliding_puzzle.py:42-91]().

**Sources:** [nemo_rl/environments/games/sliding_puzzle.py:1-200]()

### NeMo Gym Integration

`NemoGym` acts as an integration wrapper for the NeMo-Gym library, allowing multi-turn tool-use and complex environment interactions.

- **`_spinup()`**: Starts the NeMo-Gym head server and `RolloutCollectionHelper` after the Ray actor is scheduled [nemo_rl/environments/nemo_gym.py:300-313]() (not shown in provided files).
- **Resource Management**: Uses NeMo RL's Ray infrastructure as the source of truth for scheduling [nemo_rl/environments/nemo_gym.py:143-144]() (not shown in provided files).
- **Malformed Output Detection**: Includes logic to flag invalid tool calls or malformed thinking tags (e.g., tags leaking into final content) [nemo_rl/environments/nemo_gym.py:137-178]().

**Sources:** [nemo_rl/environments/nemo_gym.py:65-172]()

## Multi-Reward Support for GDPO

NeMo RL supports environments that return multiple reward components. This is primarily used for **GDPO (Generalized Group Relative Policy Optimization)**, where different aspects of a response (e.g., correctness, formatting, and length) are optimized simultaneously.

- **Implementation**: The `rewards` field in `EnvironmentReturn` can be a `dict[str, Tensor]` where keys are reward component names and values are `Tensor[B]` [nemo_rl/environments/interfaces.py:47-49]().
- **Math Multi-Reward**: `MathMultiRewardEnvironment` (not explicitly shown in provided files, but implied by `test_math_multi_reward_env` fixture [tests/unit/environments/test_math_environment.py:39-48]()) returns a vector containing both the correctness score and specific formatting rewards. The `extract_reward_components` and `build_reward_component_columns` functions handle the conversion and aggregation of these components [tests/unit/environments/test_nemo_gym.py:54-102]().

**Sources:** [nemo_rl/environments/interfaces.py:47-49](), [tests/unit/environments/test_nemo_gym.py:54-102](), [tests/unit/environments/test_math_environment.py:39-48]()

## Custom Environment Creation

### Implementation Pattern

To create a custom environment, developers should follow the "Natural Language Space" to "Code Entity Space" mapping shown below:

```mermaid
graph TD
    subgraph "Natural Language Space (User Logic)"
        UL["Define Task Logic"]
        UR["Define Reward Criteria"]
        US["Define Multi-turn State"]
    end

    subgraph "Code Entity Space (Implementation)"
        EI["EnvironmentInterface<br/>(nemo_rl/environments/interfaces.py)"]
        ENV_REG["ENV_REGISTRY<br/>(nemo_rl/environments/utils.py)"]
        ER["EnvironmentReturn<br/>(nemo_rl/environments/interfaces.py)"]
        CE["create_env()<br/>(nemo_rl/environments/utils.py)"]
    end

    UL --> EI
    UR --> EI
    US --> ER
    EI --> ENV_REG
    ENV_REG --> CE
```

### Steps to Implement:
1. **Define Config and Metadata**: Create `TypedDict` classes for configuration and per-sample state, similar to `MathEnvConfig` [nemo_rl/environments/math_environment.py:43-49]() or `SlidingPuzzleConfig` and `SlidingPuzzleMetadata` [nemo_rl/environments/games/sliding_puzzle.py:30-39]().
2. **Implement Logic**: Subclass `EnvironmentInterface` and implement the `step` method to handle batching and reward calculation [nemo_rl/environments/interfaces.py:52-82](). The `_MultiStepCalculatorLogic` in `tests/unit/test_envs.py` provides a good example of the core game logic [tests/unit/test_envs.py:35-174]().
3. **Handle Metrics**: Implement `global_post_process_and_metrics` for aggregate logging [nemo_rl/environments/interfaces.py:84-90]().
4. **Register**: Add the new environment to the `ENV_REGISTRY` in `nemo_rl/environments/utils.py` (not shown in provided files) or call `register_env()` (not shown in provided files).

**Sources:** [nemo_rl/environments/interfaces.py:1-90](), [nemo_rl/environments/math_environment.py:43-49](), [nemo_rl/environments/games/sliding_puzzle.py:30-39](), [tests/unit/test_envs.py:35-174]()

## Data Flow: Interaction Loop

The following diagram illustrates how the environment interacts with the training loop during rollout collection.

```mermaid
sequenceDiagram
    participant P as "Policy (LLM)"
    participant R as "Rollout Execution (AsyncRolloutImpl)"
    participant E as "EnvironmentInterface (Ray Actor)"
    participant W as "HFVerifyWorker / CodeWorker"

    Note over P, E: Rollout Step
    P->>R: "Generate Tokens (Actions/Code)"
    R->>E: "step(message_log_batch, metadata)"
    E->>W: "chunk_list_to_workers()"
    W-->>E: "Verification Results / Rewards"
    E-->>R: "EnvironmentReturn (Obs, Rewards, Terminated)"
    R->>P: "Update Message Logs for Next Turn"
```

The `AsyncRolloutImpl` class orchestrates the multi-turn rollouts, calling the policy for generation and then the environment for stepping [nemo_rl/experience/rollout_manager.py:140-181](). The `calculate_rewards` function is responsible for processing the environment's return and preparing it for the training algorithm [nemo_rl/experience/rollout_manager.py:35-36]().

**Sources:** [nemo_rl/environments/interfaces.py:54-82](), [nemo_rl/environments/math_environment.py:39-40](), [nemo_rl/experience/rollout_manager.py:46-111](), [nemo_rl/experience/rollout_manager.py:140-181]()

---

# Page: NeMo Gym Integration

# NeMo Gym Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/about/algorithms/dapo.md](docs/about/algorithms/dapo.md)
- [docs/about/algorithms/dpo.md](docs/about/algorithms/dpo.md)
- [docs/about/algorithms/on-policy-distillation.md](docs/about/algorithms/on-policy-distillation.md)
- [docs/about/algorithms/rm.md](docs/about/algorithms/rm.md)
- [docs/about/algorithms/sft.md](docs/about/algorithms/sft.md)
- [docs/design-docs/nemo-gym-integration.md](docs/design-docs/nemo-gym-integration.md)
- [examples/configs/grpo_multiple_datasets.yaml](examples/configs/grpo_multiple_datasets.yaml)
- [examples/configs/recipes/vlm/vlm_grpo-nemotron-omni-30ba3b-circle-click-2n8g-megatron-tp2ep8.v1.yaml](examples/configs/recipes/vlm/vlm_grpo-nemotron-omni-30ba3b-circle-click-2n8g-megatron-tp2ep8.v1.yaml)
- [examples/custom_dataloader/custom_dataloader.py](examples/custom_dataloader/custom_dataloader.py)
- [examples/nemo_gym/distillation_qwen3_0_6b.yaml](examples/nemo_gym/distillation_qwen3_0_6b.yaml)
- [examples/nemo_gym/grpo_nanov3.yaml](examples/nemo_gym/grpo_nanov3.yaml)
- [examples/nemo_gym/grpo_workplace_assistant_nemotron_nano_v2_9b.yaml](examples/nemo_gym/grpo_workplace_assistant_nemotron_nano_v2_9b.yaml)
- [examples/nemo_gym/nemotron-3-super/stage1_rlvr.yaml](examples/nemo_gym/nemotron-3-super/stage1_rlvr.yaml)
- [examples/nemo_gym/nemotron-3-super/stage2_swe1.yaml](examples/nemo_gym/nemotron-3-super/stage2_swe1.yaml)
- [examples/nemo_gym/nemotron-3-super/stage2_swe2.yaml](examples/nemo_gym/nemotron-3-super/stage2_swe2.yaml)
- [examples/nemo_gym/nemotron-3-super/stage3_rlhf.yaml](examples/nemo_gym/nemotron-3-super/stage3_rlhf.yaml)
- [examples/nemo_gym/run_grpo_nemo_gym.py](examples/nemo_gym/run_grpo_nemo_gym.py)
- [examples/run_grpo.py](examples/run_grpo.py)
- [examples/run_grpo_sliding_puzzle.py](examples/run_grpo_sliding_puzzle.py)
- [examples/run_sft.py](examples/run_sft.py)
- [examples/run_vlm_grpo.py](examples/run_vlm_grpo.py)
- [nemo_rl/data/__init__.py](nemo_rl/data/__init__.py)
- [nemo_rl/data/dataloader.py](nemo_rl/data/dataloader.py)
- [nemo_rl/data/llm_message_utils.py](nemo_rl/data/llm_message_utils.py)
- [nemo_rl/data/multimodal_utils.py](nemo_rl/data/multimodal_utils.py)
- [nemo_rl/data/utils.py](nemo_rl/data/utils.py)
- [nemo_rl/environments/nemo_gym.py](nemo_rl/environments/nemo_gym.py)
- [nemo_rl/experience/interfaces.py](nemo_rl/experience/interfaces.py)
- [nemo_rl/experience/rollout_manager.py](nemo_rl/experience/rollout_manager.py)
- [nemo_rl/experience/rollouts.py](nemo_rl/experience/rollouts.py)
- [research/template_project/configs/grpo_math_1B.yaml](research/template_project/configs/grpo_math_1B.yaml)
- [tests/functional/distillation_nemo_gym.sh](tests/functional/distillation_nemo_gym.sh)
- [tests/unit/data/test_llm_message_utils.py](tests/unit/data/test_llm_message_utils.py)
- [tests/unit/environments/test_nemo_gym.py](tests/unit/environments/test_nemo_gym.py)
- [tests/unit/experience/test_rollouts.py](tests/unit/experience/test_rollouts.py)

</details>



## Purpose and Scope

This document describes how NeMo RL integrates with [NeMo Gym](https://docs.nvidia.com/nemo/gym/v0.2.1/index.html) to enable multi-turn, tool-using reinforcement learning environments for LLM training. NeMo Gym is a CPU-only environment framework that orchestrates complex agent interactions via HTTP, while NeMo RL provides the policy training infrastructure and exposes its vLLM generation engine as an OpenAI-compatible HTTP server.

NeMo Gym rollouts are primarily supported by the GRPO and on-policy distillation algorithms. For information about single-turn RL environments (math, code), see [5.2 Task Environments](). For general rollout execution mechanics, see [5.4 Rollout Execution]().

## Architecture Overview

NeMo Gym runs as a Ray actor within the NeMo RL cluster and communicates with the vLLM generation backend via HTTP. This decoupled architecture allows NeMo Gym to orchestrate complex multi-step interactions without needing direct access to model internals.

### System Components

```mermaid
graph TD
    subgraph "NeMo RL Training Loop"
        GRPO["GRPO Algorithm<br/>nemo_rl/algorithms/grpo.py"]
        Distill["Distillation Algorithm<br/>nemo_rl/algorithms/distillation.py"]
    end
    
    subgraph "NeMo RL Generation Backend"
        VllmGen["VllmGeneration<br/>nemo_rl/models/generation/vllm.py"]
        HttpServer["OpenAI HTTP Server<br/>/v1/chat/completions<br/>/tokenize"]
    end
    
    subgraph "NeMo RL Environment Actor"
        NemoGymActor["NemoGym Ray Actor<br/>nemo_rl/environments/nemo_gym.py::NemoGym"]
        RCH["RolloutCollectionHelper<br/>nemo_rl/experience/rollouts.py"]
    end
    
    subgraph "NeMo Gym Servers (CPU-only subprocesses)"
        HeadServer["Head Server<br/>Coordination"]
        AgentServer["Agent Server<br/>Multi-step orchestration"]
        ModelServer["Model Server (Proxy)<br/>HTTP forwarding"]
        ResourceServer["Resource Servers<br/>Tools, judges, etc."]
    end
    
    GRPO -->|"calls run_nemo_gym_rollout_sync()"| NemoGymActor
    Distill -->|"calls run_nemo_gym_rollout_sync()"| NemoGymActor
    
    VllmGen -->|"exposes"| HttpServer
    
    NemoGymActor -->|"spawns as subprocesses"| HeadServer
    NemoGymActor -->|"uses"| RCH
    RCH -->|"POST /run"| AgentServer
    
    AgentServer -->|"orchestrates"| ModelServer
    AgentServer -->|"calls"| ResourceServer
    ModelServer -->|"HTTP POST"| HttpServer
    
    NemoGymActor -->|"returns rollout results"| GRPO
```
**Sources:** [nemo_rl/environments/nemo_gym.py:142-144](), [examples/nemo_gym/run_grpo_nemo_gym.py:90-100]()

### Key Characteristics

| Aspect | NeMo RL | NeMo Gym |
|--------|---------|----------|
| **Resource Usage** | GPU-intensive (model training/inference) | CPU-only (orchestration) |
| **Ray Integration** | Initializes cluster, manages workers | Joins existing cluster as actor |
| **HTTP Role** | Exposes vLLM as OpenAI-compatible server | Makes HTTP requests to vLLM |
| **Model Access** | Direct vLLM engine | Proxy-only (no model weights) |
| **Venv Management** | Standard NeMo RL environment | Optional `NEMO_GYM_VENV_DIR` for isolated Gym envs |

**Sources:** [nemo_rl/environments/nemo_gym.py:62-63](), [nemo_rl/environments/nemo_gym.py:98-99]()

## The NemoGym Ray Actor

The `NemoGym` class is the central integration point. It is a Ray remote actor that bridges NeMo RL's training loop with NeMo Gym's environment orchestration.

### NemoGym Class Structure

```mermaid
classDiagram
    class NemoGym {
        +NemoGymConfig cfg
        +str node_ip
        +int head_server_port
        +RunHelper rh
        +RolloutCollectionHelper rch
        +__init__(cfg)
        +_spinup()
        +run_rollouts(nemo_gym_examples, tokenizer, timer_prefix) list
        +shutdown() None
        -_postprocess_nemo_gym_to_nemo_rl_result(result, tokenizer) dict
        -_detect_invalid_tool_call_and_malformed_thinking(output_item_dict) tuple
    }
    
    class NemoGymConfig {
        <<TypedDict>>
        +str model_name
        +List[str] base_urls
        +Dict initial_global_config_dict
        +List[str] invalid_tool_call_patterns
        +List[str] thinking_tags
        +bool require_routed_experts
        +str routed_experts_dtype
        +bool use_fastokens
        +TokenizerConfig tokenizer_config
    }
    
    NemoGym --> NemoGymConfig : uses
```
**Sources:** [nemo_rl/environments/nemo_gym.py:101-129](), [nemo_rl/environments/nemo_gym.py:142-146]()

### Initialization and Spin-up

Initialization is split into two phases to allow vLLM model loading to overlap with Gym environment preparation:

1.  **`__init__`**: Cheap actor creation scheduled onto reserved nodes [nemo_rl/environments/nemo_gym.py:146-148]().
2.  **`_spinup`**: Starts the NeMo Gym head server and subprocesses once vLLM URLs are available [nemo_rl/environments/nemo_gym.py:149-155]().

During spin-up, the actor:
*   Detects local node IP and finds a free port for the head server [nemo_rl/environments/nemo_gym.py:42-43]().
*   Configures `uv` cache and `venv` directories if running inside a container [nemo_rl/environments/nemo_gym.py:77-99]().
*   Spawns NeMo Gym servers (Agent, Model, Resources) as OS subprocesses via `RunHelper` [nemo_rl/environments/nemo_gym.py:161-175]().
*   Injects vLLM base URLs so the Model Server can proxy requests to the active training policy [nemo_rl/environments/nemo_gym.py:192-205]().

**Sources:** [nemo_rl/environments/nemo_gym.py:149-215]()

## Pipelined Post-Processing

NeMo Gym returns complex conversation objects that must be mapped back to NeMo RL's internal trajectory formats. The actor implements a pipelined post-processor to handle this conversion.

### Tokenization and Decoding

To optimize performance, the `_postprocess_nemo_gym_to_nemo_rl_result` method utilizes batch decoding. It collects all token IDs from the Gym response and decodes them in two large batches (prompts and generations) rather than message-by-message [nemo_rl/environments/nemo_gym.py:240-248]().

### Tool Call and Thinking Validation

The integration includes logic to detect malformed model outputs that often occur during early RL training:

*   **Invalid Tool Calls**: Inspects content for textual patterns like `<tool_call>` that indicate the model attempted to use a tool but failed to follow the required protocol [nemo_rl/environments/nemo_gym.py:59-62](), [nemo_rl/environments/nemo_gym.py:118-126]().
*   **Malformed Thinking**: Checks for leaked `<think>` tags in final assistant responses or repeated tags in reasoning summaries [nemo_rl/environments/nemo_gym.py:63-64](), [nemo_rl/environments/nemo_gym.py:127-137]().

**Sources:** [nemo_rl/environments/nemo_gym.py:82-139]()

## Training Loop Integration

### Rollout Execution Flow

The training loop (e.g., `run_grpo_nemo_gym.py`) interacts with NeMo Gym through the `run_nemo_gym_rollout_sync` helper:

```mermaid
sequenceDiagram
    participant Loop as Training Loop
    participant Helper as run_nemo_gym_rollout_sync
    participant Actor as NemoGym Actor
    participant RCH as RolloutCollectionHelper
    participant vLLM as vLLM HTTP Server
    
    Loop->>Helper: calls run_nemo_gym_rollout_sync()
    Helper->>Actor: run_rollouts.remote(batch)
    Actor->>RCH: run_examples(batch)
    RCH->>vLLM: HTTP POST /v1/chat/completions
    vLLM-->>RCH: Generation result
    RCH-->>Actor: Conversation logs + Rewards
    Actor->>Actor: _postprocess (Batch Decode)
    Actor-->>Helper: Processed Trajectories
    Helper-->>Loop: RolloutMetrics
```
**Sources:** [examples/nemo_gym/run_grpo_nemo_gym.py:90-100](), [nemo_rl/experience/rollouts.py:1000-1008]()

### Configuration Requirements

To enable the integration, the following YAML configuration is required:

```yaml
policy:
  generation:
    backend: vllm
    vllm_cfg:
      async_engine: true          # Required for HTTP server
      expose_http_server: true    # Starts the OpenAI-compatible server

env:
  should_use_nemo_gym: true       # Activates the NemoGym actor path
  nemo_gym:
    initial_global_config_dict:   # NeMo Gym specific orchestration config
      openai_model:
        responses_api_models:
          vllm_model:
            entrypoint: app.py
            base_url: ${policy_base_url}
            model: ${policy_model_name}
```
**Sources:** [examples/nemo_gym/grpo_workplace_assistant_nemotron_nano_v2_9b.yaml:205-219](), [examples/nemo_gym/grpo_nanov3.yaml:208-222](), [examples/nemo_gym/nemotron-3-super/stage3_rlhf.yaml:223-237]()

### Validation and Constraints

*   **Validation Samples**: For NeMo Gym, the validation batch size and max samples are strictly tied to the dataset length. User-provided `max_val_samples` that conflict with the dataset size are rejected to ensure "what you see is what you get" [examples/nemo_gym/run_grpo_nemo_gym.py:170-177]().
*   **Async Engine**: NeMo Gym requires the vLLM `async_engine` to be enabled to handle concurrent HTTP requests from the Gym Model Server load-balancer [examples/nemo_gym/run_grpo_nemo_gym.py:181-184]().

**Sources:** [examples/nemo_gym/run_grpo_nemo_gym.py:170-185]()

---

# Page: Rollout Execution

# Rollout Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/grpo_math_1B.yaml](examples/configs/grpo_math_1B.yaml)
- [nemo_rl/algorithms/async_utils/staleness_sampler.py](nemo_rl/algorithms/async_utils/staleness_sampler.py)
- [nemo_rl/algorithms/grpo.py](nemo_rl/algorithms/grpo.py)
- [nemo_rl/algorithms/grpo_sync.py](nemo_rl/algorithms/grpo_sync.py)
- [nemo_rl/algorithms/single_controller.py](nemo_rl/algorithms/single_controller.py)
- [nemo_rl/environments/nemo_gym.py](nemo_rl/environments/nemo_gym.py)
- [nemo_rl/experience/interfaces.py](nemo_rl/experience/interfaces.py)
- [nemo_rl/experience/rollout_manager.py](nemo_rl/experience/rollout_manager.py)
- [nemo_rl/experience/rollouts.py](nemo_rl/experience/rollouts.py)
- [tests/unit/algorithms/test_grpo.py](tests/unit/algorithms/test_grpo.py)
- [tests/unit/environments/test_nemo_gym.py](tests/unit/environments/test_nemo_gym.py)
- [tests/unit/experience/test_rollout_manager.py](tests/unit/experience/test_rollout_manager.py)
- [tests/unit/experience/test_rollouts.py](tests/unit/experience/test_rollouts.py)
- [tests/unit/reference_configs/grpo_math_1B.yaml](tests/unit/reference_configs/grpo_math_1B.yaml)
- [tests/unit/single_controller/test_rollout_pump.py](tests/unit/single_controller/test_rollout_pump.py)
- [tests/unit/single_controller/test_sampler_interface.py](tests/unit/single_controller/test_sampler_interface.py)
- [tests/unit/single_controller/test_single_controller.py](tests/unit/single_controller/test_single_controller.py)
- [tests/unit/single_controller/test_train_pump.py](tests/unit/single_controller/test_train_pump.py)

</details>



## Purpose and Scope

This page explains how rollouts are executed in NeMo RL, covering the complete flow from prompt sampling through response generation, environment interaction, and trajectory collection. A **rollout** is the process of generating model responses for a batch of prompts and computing rewards from task environments.

For information about:
- Dataset preparation and prompt sampling, see [Dataset Loading and Processing](5.1)
- Environment interfaces and reward computation details, see [Task Environments](5.2)
- NeMo Gym-specific rollout execution, see [NeMo Gym Integration](5.3)
- How rollouts integrate into the training loop, see [GRPO](4.1)
- Asynchronous rollout patterns, see [Asynchronous GRPO](4.2)

---

## What is a Rollout?

A rollout executes one complete cycle of:
1.  **Generation**: Sample responses from the policy model for a batch of prompts.
2.  **Environment Stepping**: Submit responses to task environments to compute rewards.
3.  **Trajectory Collection**: Gather all data (prompts, responses, rewards, logprobs) into structured batches for training.

Rollouts produce trajectories that contain everything needed to compute advantages and train the policy model using reinforcement learning algorithms like GRPO.

**Sources:** [nemo_rl/experience/rollouts.py:15-25](), [nemo_rl/algorithms/grpo.py:80-85]()

---

## Rollout Execution Flow

The following diagram shows the high-level flow of rollout execution:

**Rollout Execution Data Flow**
```mermaid
graph TB
    subgraph "Input"
        PROMPTS["batch<br/>(BatchedDataDict[DatumSpec])"]
        POLICY["Policy<br/>(PolicyInterface)"]
        POLICYGEN["policy_generation<br/>(GenerationInterface)"]
        ENV["task_to_env<br/>(Dict[str, EnvironmentInterface])"]
    end
    
    subgraph "Rollout Execution Functions"
        MULTIROLLOUT["run_multi_turn_rollout()"]
        ASYNCROLLOUT["run_async_multi_turn_rollout()"]
        GYMROLLOUT["run_async_nemo_gym_rollout()"]
    end
    
    subgraph "Generation Phase"
        GENLOOP["Generation Loop<br/>(for each turn)"]
        GENERATE["generate_responses()"]
        GETLOGPROBS["policy.get_logprobs()"]
    end
    
    subgraph "Environment Phase"
        CALCREWARDS["calculate_rewards()"]
        ENVSTEP["env.step()"]
        GROUPBYTASK["Group by task_name"]
    end
    
    subgraph "Output"
        OUT_BATCH["Rollout Batch<br/>(BatchedDataDict)"]
        METRICS["Rollout Metrics<br/>(dict)"]
    end
    
    PROMPTS --> MULTIROLLOUT
    MULTIROLLOUT --> GENLOOP
    
    GENLOOP --> GENERATE
    POLICYGEN --> GENERATE
    GENERATE --> GETLOGPROBS
    POLICY --> GETLOGPROBS
    GETLOGPROBS --> CALCREWARDS
    
    CALCREWARDS --> GROUPBYTASK
    GROUPBYTASK --> ENVSTEP
    ENV --> ENVSTEP
    ENVSTEP --> OUT_BATCH
    
    GENLOOP -->|"turn < max_rollout_turns"| GENLOOP
    GENLOOP -->|"done"| METRICS
    
    OUT_BATCH --> Output
    METRICS --> Output
    
    PROMPTS -.->|"async mode"| ASYNCROLLOUT
    PROMPTS -.->|"nemo gym mode"| GYMROLLOUT
```

**Sources:** [nemo_rl/experience/rollouts.py:322-544](), [nemo_rl/experience/rollouts.py:57-125](), [nemo_rl/experience/rollouts.py:128-216]()

---

## Synchronous Rollout Execution

The main entry point for rollout execution is `run_multi_turn_rollout`, which implements synchronous rollout execution for standard (non-NeMo Gym) environments.

### Function Signature

```python
def run_multi_turn_rollout(
    batch: BatchedDataDict[DatumSpec],
    policy: PolicyInterface,
    policy_generation: Optional[GenerationInterface],
    task_to_env: dict[str, EnvironmentInterface],
    max_rollout_turns: int,
    config: dict,
    tokenizer: TokenizerType,
    timer: Timer,
    greedy: bool = False,
) -> tuple[BatchedDataDict[DatumSpec], dict[str, Any]]:
```

Located at [nemo_rl/experience/rollouts.py:322-544]()

### Rollout Steps

| Step | Function | Description |
|------|----------|-------------|
| 1. **Initialize** | `BatchedDataDict` preparation | Extract prompts, initialize `terminateds` and `total_reward` [nemo_rl/experience/rollouts.py:341-358](). |
| 2. **Generate Loop** | `for turn in range(max_rollout_turns)` | Execute generation for each turn until all samples terminate [nemo_rl/experience/rollouts.py:365-501](). |
| 3. **Generate Responses** | `generate_responses()` | Sample responses from generation backend and append to `message_log` [nemo_rl/experience/rollouts.py:378-386](). |
| 4. **Compute Logprobs** | `policy.get_logprobs()` | Get training policy logprobs for the full sequence [nemo_rl/experience/rollouts.py:408-410](). |
| 5. **Calculate Rewards** | `calculate_rewards()` | Submit to task environments and collect rewards/observations [nemo_rl/experience/rollouts.py:421-423](). |
| 6. **Update Batch** | Metadata & termination | Update `total_reward`, `terminateds`, and `stop_strings` for next turn [nemo_rl/experience/rollouts.py:426-476](). |
| 7. **Check Termination** | `all(terminateds)` | Exit loop if all trajectories are complete [nemo_rl/experience/rollouts.py:499-501](). |
| 8. **Return** | Package results | Return final batch and rollout metrics [nemo_rl/experience/rollouts.py:544](). |

**Sources:** [nemo_rl/experience/rollouts.py:322-544]()

---

## Generation Phase

### Generation Backend Invocation

Generation is abstracted through `generate_responses` (sync) or `generate_responses_async` (async). It uses the `GenerationInterface` to produce tokens and logprobs.

**Natural Language to Code Entity: Generation Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        PROMPT["User Prompt"]
        STOP["Stop Strings"]
        NUM_GEN["Gen Multiplier"]
    end
    
    subgraph "Code Entity Space"
        BATCH["BatchedDataDict[DatumSpec]"]
        GEN_INPUT["GenerationDatumSpec"]
        VLLM_GEN["VllmGeneration.generate()"]
        SGL_GEN["SGLangGeneration.generate()"]
        OUT_SPEC["GenerationOutputSpec"]
    end
    
    PROMPT --> BATCH
    STOP --> BATCH
    BATCH --> GEN_INPUT
    GEN_INPUT --> VLLM_GEN
    GEN_INPUT --> SGL_GEN
    VLLM_GEN --> OUT_SPEC
    SGL_GEN --> OUT_SPEC
```

Key configuration parameters in `GenerationConfig`:
- `num_generations_per_prompt`: Number of responses to generate per prompt [examples/configs/grpo_math_1B.yaml:4]().
- `temperature`: Sampling temperature [nemo_rl/models/generation/interfaces.py:47]().
- `stop_strings`: Per-sample stop sequences extracted from the batch [nemo_rl/experience/rollouts.py:68-72]().

**Sources:** [nemo_rl/experience/rollouts.py:57-125](), [nemo_rl/experience/rollouts.py:128-216](), [nemo_rl/models/generation/interfaces.py:40-54](), [examples/configs/grpo_math_1B.yaml:4]()

### Logprob Computation

After generation, the training policy computes logprobs for the generated responses. This is critical for policy gradient algorithms like GRPO to compute importance ratios.

```python
# From nemo_rl/experience/rollouts.py:408-410
with timer.time("logprobs"):
    logprobs = policy.get_logprobs(batch)
    batch["train_logprobs"] = logprobs
```

The `train_logprobs` are stored in the batch for use in the loss function [nemo_rl/experience/rollouts.py:410]().

**Sources:** [nemo_rl/experience/rollouts.py:408-410]()

---

## Environment Stepping

### Reward Calculation Flow

The `calculate_rewards` function orchestrates environment stepping by grouping samples by their `task_name`.

**Natural Language to Code Entity: Environment Interaction**
```mermaid
graph TB
    subgraph "Code Entity Space"
        BATCH["batch: BatchedDataDict"]
        MAP["task_to_env: Dict"]
        FN_CALC["calculate_rewards()"]
        ENV_INT["EnvironmentInterface"]
        RET_SPEC["EnvironmentReturn"]
    end

    subgraph "Natural Language Space"
        TASK["Task (e.g. 'math')"]
        STEP["Environment Step"]
        REWARD["Scalar Reward"]
        OBS["Environment Feedback"]
    end

    BATCH --> FN_CALC
    MAP --> FN_CALC
    FN_CALC --> TASK
    TASK --> ENV_INT
    ENV_INT --> STEP
    STEP --> RET_SPEC
    RET_SPEC --> REWARD
    RET_SPEC --> OBS
```

**Sources:** [nemo_rl/experience/rollouts.py:219-319](), [nemo_rl/environments/interfaces.py:42-56]()

### Environment.step() Interface

Each environment implements the `EnvironmentInterface.step()` method:

```python
def step(
    self,
    messages: list[LLMMessageLogType],
    env_info: list[dict],
) -> EnvironmentReturn:
```

The environment returns an `EnvironmentReturn` object containing:
- `observations`: Updated message logs with environment response [nemo_rl/environments/interfaces.py:48]().
- `rewards`: Scalar rewards for each sample [nemo_rl/environments/interfaces.py:51]().
- `terminateds`: Boolean flags indicating if the trajectory ended [nemo_rl/environments/interfaces.py:52]().
- `next_stop_strings`: Stop strings to use in the next generation turn [nemo_rl/environments/interfaces.py:50]().

**Sources:** [nemo_rl/environments/interfaces.py:42-56](), [nemo_rl/experience/rollouts.py:265-275]()

### Reward Shaping and Penalties

Reward shaping can be applied to modify the raw rewards from the environment. This is configured via `RewardShapingConfig` [nemo_rl/algorithms/grpo.py:167-172](). For NeMo Gym environments, specific penalties can be applied, such as penalizing duplicated reasoning or malformed thinking tags, configured by `RewardPenaltyConfig` [examples/configs/grpo_math_1B.yaml:67-78]().

The `apply_reward_shaping` function is responsible for applying these modifications [nemo_rl/algorithms/grpo.py:1200](). Additionally, message-level advantage penalties can be applied for invalid tool calls or malformed thinking tags, which directly modify the advantage values [nemo_rl/algorithms/grpo.py:1210-1212](). These message-level penalties are not supported with the `data_plane.enabled=true` configuration [nemo_rl/algorithms/grpo_sync.py:93-119]().

**Sources:** [nemo_rl/algorithms/grpo.py:167-172](), [examples/configs/grpo_math_1B.yaml:67-78](), [nemo_rl/algorithms/grpo.py:1200](), [nemo_rl/algorithms/grpo.py:1210-1212](), [nemo_rl/algorithms/grpo_sync.py:93-119]()

### Advantage Estimation

After rewards are calculated, advantage estimation is performed. The `AdvEstimatorConfig` allows selection between different estimators like "grpo" (default) or "reinforce_plus_plus" [examples/configs/grpo_math_1B.yaml:37-42](). The `_create_advantage_estimator` function initializes the chosen estimator [nemo_rl/algorithms/grpo.py:1170]().

The `GRPOAdvantageEstimator` calculates advantages based on the policy's log probabilities and rewards, potentially using a leave-one-out baseline [nemo_rl/algorithms/advantage_estimator.py:100-102](). `ReinforcePlusPlusAdvantageEstimator` can subtract a per-prompt mean baseline [nemo_rl/algorithms/advantage_estimator.py:103-105](). For GDPO, `GDPOAdvantageEstimator` handles multiple reward components [nemo_rl/algorithms/advantage_estimator.py:106-108]().

Reward scaling can also be applied using `RewardScalingConfig` to clamp and linearly map rewards to a target interval [nemo_rl/algorithms/grpo.py:167-172]().

**Sources:** [examples/configs/grpo_math_1B.yaml:37-42](), [nemo_rl/algorithms/grpo.py:1170](), [nemo_rl/algorithms/advantage_estimator.py:100-102](), [nemo_rl/algorithms/advantage_estimator.py:103-105](), [nemo_rl/algorithms/advantage_estimator.py:106-108](), [nemo_rl/algorithms/grpo.py:167-172]()

---

## Trajectory Collection

### Batch Structure Evolution

The rollout process transforms the initial prompt batch into a complete trajectory batch.

| Field | Initial State | After Generation | After Env Step |
| :--- | :--- | :--- | :--- |
| `message_log` | Prompt messages | + Assistant response | + Env observation |
| `generation_logprobs` | N/A | Added from backend | Unchanged |
| `train_logprobs` | N/A | Added from policy | Unchanged |
| `total_reward` | 0.0 | Unchanged | Updated from env |
| `terminateds` | False | Unchanged | Updated from env |

**Sources:** [nemo_rl/experience/rollouts.py:102-113](), [nemo_rl/experience/rollouts.py:410](), [nemo_rl/experience/rollouts.py:432-436]()

### Repeated Batch Structure

For algorithms like GRPO, the batch is repeated by `num_generations_per_prompt` before the rollout starts. This allows the model to generate multiple diverse responses for the same prompt in parallel.

```python
# In nemo_rl/algorithms/grpo.py:1124-1127
batch = batch.repeat_interleave(
    grpo_config["num_generations_per_prompt"], dim=0
)
```

**Sources:** [nemo_rl/algorithms/grpo.py:1124-1127]()

---

## Multi-turn Rollouts

### Turn-by-Turn Execution

If `max_rollout_turns > 1`, the rollout loop continues until all trajectories are terminated or the maximum turns are reached.

1.  **Stop String Updates**: Environments can return `next_stop_strings` to dynamically change the model's termination condition for the next turn [nemo_rl/experience/rollouts.py:466-476]().
2.  **State Accumulation**: The `message_log` grows with each turn, providing context for subsequent generations [nemo_rl/experience/rollouts.py:102-113]().

**Sources:** [nemo_rl/experience/rollouts.py:365-501]()

---

## Asynchronous Rollout Execution

### Async Rollout Functions

Asynchronous rollouts are used in **Async GRPO** to decouple generation from training. The `SingleControllerActor` orchestrates the asynchronous rollout and training pumps [nemo_rl/algorithms/single_controller.py:15-33]().

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `run_async_multi_turn_rollout` | Standard async rollout | Uses `generate_responses_async` for streaming [nemo_rl/experience/rollouts.py:547](). |
| `run_async_nemo_gym_rollout` | NeMo Gym rollout | Integrates with `nemo_gym` HTTP server [nemo_rl/experience/rollouts.py:756](). |
| `AsyncRolloutImpl.run_rollout` | Manages per-prompt multi-turn rollouts | Produces a `PromptGroupRecord` per call, generating `num_generations_per_prompt` completions concurrently [nemo_rl/experience/rollout_manager.py:47-111](). |

### Weight Versioning

Async rollouts track the `generation_version` of the weights used. This is stored in the trajectory metadata so the training loop can perform importance sampling corrections if the weights have changed since generation [nemo_rl/experience/rollouts.py:698-701](). The `WeightFifoSampler` and `InOrderSampler` are examples of staleness samplers used in asynchronous GRPO to manage trajectory age and ensure appropriate weight versions are used for training [nemo_rl/algorithms/async_utils/staleness_sampler.py:15-25](), [tests/unit/single_controller/test_rollout_pump.py:65-74]().

**Sources:** [nemo_rl/experience/rollouts.py:698-701](), [nemo_rl/algorithms/grpo.py:133-144](), [nemo_rl/algorithms/single_controller.py:15-33](), [nemo_rl/experience/rollout_manager.py:47-111](), [nemo_rl/algorithms/async_utils/staleness_sampler.py:15-25](), [tests/unit/single_controller/test_rollout_pump.py:65-74]()

---

## Rollout Metrics

Rollouts collect performance and quality metrics for logging to WandB/TensorBoard.

| Metric | Code Key | Description |
| :--- | :--- | :--- |
| Accuracy | `accuracy` | Task-specific correctness [nemo_rl/experience/rollouts.py:534](). |
| Gen Length | `mean_generation_length` | Average tokens generated [nemo_rl/experience/rollouts.py:117](). |
| Total Reward | `total_reward/mean` | Mean cumulative reward [nemo_rl/experience/rollouts.py:536](). |
| Timing | `timer.get_metrics()` | Latency breakdown for gen/env/logprobs [nemo_rl/experience/rollouts.py:541]().
| Multimodal Payload Metrics | `multimodal_payload_metrics` | Metrics related to multimodal data handling, such as deduplication efficiency [nemo_rl/utils/multimodal_payload_metrics.py:15-20]().

**Sources:** [nemo_rl/experience/rollouts.py:116-120](), [nemo_rl/experience/rollouts.py:520-544](), [nemo_rl/utils/multimodal_payload_metrics.py:15-20]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/nemotron-3-ultra.md](docs/guides/nemotron-3-ultra.md)
- [examples/configs/distillation_math.yaml](examples/configs/distillation_math.yaml)
- [examples/configs/distillation_math_megatron.yaml](examples/configs/distillation_math_megatron.yaml)
- [examples/configs/dpo.yaml](examples/configs/dpo.yaml)
- [examples/configs/grpo_math_1B.yaml](examples/configs/grpo_math_1B.yaml)
- [examples/configs/grpo_math_1B_megatron.yaml](examples/configs/grpo_math_1B_megatron.yaml)
- [examples/configs/rm.yaml](examples/configs/rm.yaml)
- [examples/configs/sft.yaml](examples/configs/sft.yaml)
- [examples/configs/sft_openmathinstruct2_megatron.yaml](examples/configs/sft_openmathinstruct2_megatron.yaml)
- [examples/configs/vlm_grpo_3B.yaml](examples/configs/vlm_grpo_3B.yaml)
- [examples/configs/vlm_grpo_3B_megatron.yaml](examples/configs/vlm_grpo_3B_megatron.yaml)
- [examples/nemo_gym/nemotron-3-ultra/ifbench_teacher.yaml](examples/nemo_gym/nemotron-3-ultra/ifbench_teacher.yaml)
- [examples/nemo_gym/nemotron-3-ultra/mopd.yaml](examples/nemo_gym/nemotron-3-ultra/mopd.yaml)
- [examples/nemo_gym/nemotron-3-ultra/reasoning_teacher.yaml](examples/nemo_gym/nemotron-3-ultra/reasoning_teacher.yaml)
- [examples/nemo_gym/nemotron-3-ultra/rlhf_teacher.yaml](examples/nemo_gym/nemotron-3-ultra/rlhf_teacher.yaml)
- [examples/nemo_gym/nemotron-3-ultra/student_rlvr1.yaml](examples/nemo_gym/nemotron-3-ultra/student_rlvr1.yaml)
- [examples/nemo_gym/nemotron-3-ultra/student_rlvr2.yaml](examples/nemo_gym/nemotron-3-ultra/student_rlvr2.yaml)
- [examples/nemo_gym/nemotron-3-ultra/swe_teacher.yaml](examples/nemo_gym/nemotron-3-ultra/swe_teacher.yaml)
- [examples/nemo_gym/nemotron-3-ultra/ultra_launch.sh](examples/nemo_gym/nemotron-3-ultra/ultra_launch.sh)
- [nemo_rl/algorithms/grpo.py](nemo_rl/algorithms/grpo.py)
- [nemo_rl/algorithms/grpo_sync.py](nemo_rl/algorithms/grpo_sync.py)
- [nemo_rl/utils/config.py](nemo_rl/utils/config.py)
- [tests/unit/algorithms/test_grpo.py](tests/unit/algorithms/test_grpo.py)
- [tests/unit/reference_configs/grpo_math_1B.yaml](tests/unit/reference_configs/grpo_math_1B.yaml)

</details>



## Purpose and Scope

The Configuration System in NeMo RL provides a YAML-based, type-safe interface for defining all aspects of training runs. This page documents the configuration architecture, schema definitions, and how configurations are loaded and validated. For information about specific algorithm parameters, see their respective pages: [GRPO (Group Relative Policy Optimization)](#4.1), [SFT (Supervised Fine-Tuning)](#4.3), [DPO (Direct Preference Optimization)](#4.4), [Reward Model Training](#4.5), and [Distillation](#4.6). For backend-specific settings, see [Training Backends](#3.5) and [Generation Backends](#3.6).

## Configuration Architecture

### High-Level Structure

```mermaid
graph TB
    subgraph "User Interface"
        YAML["YAML Configuration Files<br/>examples/configs/*.yaml"]
    end
    
    subgraph "OmegaConf Layer"
        OMEGA["OmegaConf DictConfig<br/>Variable Resolution"]
        INHERIT["defaults Inheritance"]
        INTERP["Variable Interpolation<br/>${...} syntax"]
    end
    
    subgraph "Schema Layer"
        MASTER["MasterConfig TypedDict<br/>e.g. GRPOMasterConfig"]
        POLICY["PolicyConfig TypedDict<br/>nemo_rl.models.policy"]
        LOSS["Loss Function Config<br/>nemo_rl.algorithms.loss"]
        DATA["DataConfig TypedDict<br/>nemo_rl.data"]
        ALGO["Algorithm-Specific Config<br/>GRPOConfig, SFTConfig, etc."]
    end
    
    subgraph "Validation Layer"
        PYD["Pydantic TypeAdapter<br/>test_config_validation.py:58"]
        VAL["validate_config_section<br/>test_config_validation.py:45"]
    end
    
    subgraph "Runtime"
        LOAD["load_config_with_inheritance<br/>nemo_rl.utils.config:34"]
        RESOLVE["register_omegaconf_resolvers<br/>nemo_rl.utils.config:42"]
    end
    
    YAML --> OMEGA
    OMEGA --> INHERIT
    OMEGA --> INTERP
    INHERIT --> MASTER
    INTERP --> MASTER
    MASTER --> POLICY
    MASTER --> LOSS
    MASTER --> DATA
    MASTER --> ALGO
    MASTER --> VAL
    VAL --> PYD
    OMEGA --> LOAD
    LOAD --> RESOLVE
    
    style MASTER fill:#f9f9f9
```

**Sources:** [examples/configs/grpo_math_1B.yaml:1-115](), [tests/unit/algorithms/test_grpo.py:33-36](), [nemo_rl/utils/config.py:34-42]()

### MasterConfig Schema

The top-level configuration schema for each algorithm is defined using `TypedDict`. Each entrypoint (e.g., GRPO, SFT) uses a specific `MasterConfig` to ensure all required blocks are present.

```mermaid
graph LR
    subgraph "MasterConfig Entity Mapping"
        MC["MasterConfig (TypedDict)"]
        
        MC --> PC["policy: PolicyConfig"]
        MC --> LC["loss_fn: Algorithm Loss Config"]
        MC --> EC["env: dict[str, Any]"]
        MC --> DC["data: DataConfig"]
        MC --> AC["Algorithm Block<br/>(grpo, sft, dpo, rm, distillation)"]
        MC --> LOG["logger: LoggerConfig"]
        MC --> CC["cluster: ClusterConfig"]
        MC --> CHK["checkpointing: CheckpointingConfig"]
    end
    
    PC --> DTCFG["dtensor_cfg: DTensorConfig"]
    PC --> MCFG["megatron_cfg: MegatronConfig"]
    PC --> GENCFG["generation: GenerationConfig"]
    PC --> OPTCFG["optimizer: OptimizerConfig"]
    
    AC --> GRPOC["GRPOConfig"]
    AC --> SFTC["SFTConfig"]
    AC --> RMOC["RMConfig"]
    
    style MC fill:#f9f9f9
```

**Sources:** [tests/unit/algorithms/test_grpo.py:33-36](), [examples/configs/grpo_math_1B.yaml:2-115]()

## Core Configuration Sections

### Algorithm Configuration

Each algorithm defines its own configuration TypedDict with algorithm-specific parameters. For details, see [Algorithm Configuration](#6.3).

| Algorithm | Key Parameters | File Reference |
|-----------|----------------|----------------|
| GRPO | `num_prompts_per_step`, `num_generations_per_prompt`, `adv_estimator` | [examples/configs/grpo_math_1B.yaml:2-47]() |
| SFT | `max_num_epochs`, `max_num_steps`, `val_period` | [examples/configs/sft.yaml:2-15]() |
| DPO | `reference_policy_kl_penalty`, `preference_loss_weight`, `sft_loss_weight` | [examples/configs/dpo.yaml:2-21]() |
| Distillation | `topk_logits_k`, `num_prompts_per_step`, `kl_type` | [examples/configs/distillation_math.yaml:2-20]() |
| RM | `max_num_epochs`, `val_period`, `reward_model_type` | [examples/configs/rm.yaml:2-14]() |

**Sources:** [examples/configs/grpo_math_1B.yaml:2-47](), [examples/configs/sft.yaml:2-15](), [examples/configs/dpo.yaml:2-21](), [examples/configs/distillation_math.yaml:2-20](), [examples/configs/rm.yaml:2-14]()

### Policy Configuration

The `policy` section is central to NeMo RL, controlling model architecture and backend selection. For details, see [Policy Configuration](#6.2).

```mermaid
graph TB
    subgraph "Policy Entity Configuration"
        PC["policy block"]
        
        PC --> MODEL["model_name: str"]
        PC --> PREC["precision: str (e.g. bfloat16)"]
        PC --> BATCH["train_global_batch_size: int<br/>train_micro_batch_size: int"]
        PC --> BACKEND["Backend Selection"]
        PC --> OPT["optimizer: TypedDict"]
        
        BACKEND --> DT["dtensor_cfg: enabled=true"]
        BACKEND --> MG["megatron_cfg: enabled=true"]
    end
    
    style PC fill:#f9f9f9
```

**Sources:** [examples/configs/grpo_math_1B.yaml:125-144](), [examples/configs/sft.yaml:32-42]()

### Backend Configuration Schemas

#### DTensor Configuration
The `dtensor_cfg` enables the FSDP2-based backend. It includes settings for parallelism and LoRA.

```yaml
dtensor_cfg:
  _v2: true
  enabled: true
  tensor_parallel_size: 1
  context_parallel_size: 1
  lora_cfg:
    enabled: false
    dim: 8
```
**Sources:** [examples/configs/grpo_math_1B.yaml:146-167](), [examples/configs/sft.yaml:46-78]()

#### Megatron Configuration
The `megatron_cfg` handles large-scale 6D parallelism and advanced memory optimizations like activation checkpointing granularity.

```yaml
megatron_cfg:
  enabled: true
  tensor_model_parallel_size: 1
  pipeline_model_parallel_size: 1
  recompute_granularity: "full"
  optimizer:
    use_distributed_optimizer: true
```
**Sources:** [examples/configs/grpo_math_1B_megatron.yaml:87-154](), [examples/configs/sft.yaml:109-151]()

### Generation Configuration

Generation settings control the rollout phase. For details, see [Generation Backends](#3.6).

```yaml
generation:
  backend: "vllm"
  max_new_tokens: 512
  vllm_cfg:
    gpu_memory_utilization: 0.6
    tensor_parallel_size: 1
  colocated:
    enabled: true
```
**Sources:** [examples/configs/grpo_math_1B_megatron.yaml:175-185](), [examples/configs/distillation_math.yaml:33-34]()

## Variable Interpolation and Resolution

NeMo RL uses OmegaConf for dynamic resolution:

- **Global References**: `${policy.model_name}` [examples/configs/grpo_math_1B.yaml:127]().
- **Relative References**: `${..max_total_sequence_length}` [examples/configs/distillation_math.yaml:60]().
- **Custom Resolvers**: `${mul: ...}` for arithmetic in batch size calculations [examples/configs/sft.yaml:82]().

## Configuration Inheritance

The `defaults` key allows child configurations to override specific keys while inheriting the rest from a parent. This is used extensively to switch between DTensor and Megatron backends.

```yaml
# grpo_math_1B_megatron.yaml
defaults: "grpo_math_1B.yaml"
policy:
  dtensor_cfg:
    enabled: false
  megatron_cfg:
    enabled: true
```
**Sources:** [examples/configs/grpo_math_1B_megatron.yaml:1-57](), [examples/configs/vlm_grpo_3B_megatron.yaml:1-9]()

## Loading and Validation

The system enforces strict validation via Pydantic and unit tests:
- **Type Safety**: `test_config_validation.py` uses `TypeAdapter` to validate YAML against `MasterConfig` TypedDicts [tests/unit/algorithms/test_grpo.py:33-36]().
- **Accuracy Checks**: Validates that configurations do not use problematic TP sizes without explicit overrides [tests/unit/algorithms/test_grpo.py:33-36]().
- **Minimization**: A pre-commit hook ensures configurations are minimized relative to their parents [ .pre-commit-config.yaml:69-80]().

## Training Recipes and Test Suites

Configurations in `examples/configs/` serve as the source of truth for training recipes. These YAML files are directly associated with shell scripts in `tests/test_suites/` that launch the training jobs. For details, see [Training Recipes and Test Suites](#6.4).

**Sources:** [examples/configs/grpo_math_1B.yaml:1-115](), [examples/configs/sft.yaml:1-15](), [examples/configs/dpo.yaml:1-21](), [examples/configs/rm.yaml:1-15](), [examples/configs/distillation_math.yaml:1-15]()

---

# Page: Configuration Architecture

# Configuration Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-nightly-docs.yml](.github/workflows/release-nightly-docs.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/conf.py](docs/conf.py)
- [docs/design-docs/loss-functions.md](docs/design-docs/loss-functions.md)
- [docs/documentation.md](docs/documentation.md)
- [docs/guides/nemotron-3.5-lightning.md](docs/guides/nemotron-3.5-lightning.md)
- [docs/project.json](docs/project.json)
- [docs/versions1.json](docs/versions1.json)
- [examples/configs/grpo_math_1B.yaml](examples/configs/grpo_math_1B.yaml)
- [examples/nemo_gym/nemotron-3.5-lightning/lightning35_launch.sh](examples/nemo_gym/nemotron-3.5-lightning/lightning35_launch.sh)
- [examples/nemo_gym/nemotron-3.5-lightning/rlvr.yaml](examples/nemo_gym/nemotron-3.5-lightning/rlvr.yaml)
- [nemo_rl/algorithms/grpo.py](nemo_rl/algorithms/grpo.py)
- [nemo_rl/algorithms/grpo_sync.py](nemo_rl/algorithms/grpo_sync.py)
- [tests/unit/algorithms/test_grpo.py](tests/unit/algorithms/test_grpo.py)
- [tests/unit/reference_configs/grpo_math_1B.yaml](tests/unit/reference_configs/grpo_math_1B.yaml)
- [tests/unit/tools/test_config_cli.py](tests/unit/tools/test_config_cli.py)
- [tests/unit/tools/test_external_gym_vllm.py](tests/unit/tools/test_external_gym_vllm.py)
- [tests/unit/utils/test_config.py](tests/unit/utils/test_config.py)
- [tools/config_cli.py](tools/config_cli.py)

</details>



This page documents the configuration architecture of NeMo RL, explaining how YAML files are structured, loaded, and validated using `TypedDict` schemas. The configuration system provides type-safe, hierarchical settings management for all training algorithms.

For algorithm-specific configuration details, see **6.3 Algorithm Configuration**. For policy-specific settings, see **6.2 Policy Configuration**.

## Overview

NeMo RL uses a **unified configuration architecture** where all experiment settings are defined in YAML files and loaded into a `MasterConfig` structure. This approach provides:

- **Type safety** through `TypedDict` schemas defined in Python.
- **Hierarchical organization** with nested configuration sections.
- **Variable interpolation** using OmegaConf syntax (e.g., `${policy.precision}`).
- **Configuration inheritance** through a custom YAML `defaults` mechanism.
- **Validation** at load time using Pydantic `TypeAdapter` to catch errors early.

The configuration system is built on three layers:
1.  **YAML files** define user-facing configuration.
2.  **OmegaConf** handles loading, interpolation, and merging.
3.  **TypedDict schemas** provide type hints and structure validation.

## Configuration Structure

### MasterConfig TypedDict

The `MasterConfig` is the root configuration structure. Each algorithm (GRPO, SFT, DPO, RM, Distillation) defines its own `MasterConfig` in its respective module.

**Natural Language to Code Entity Space: Configuration Flow**

Title: Configuration Loading and Object Mapping
```mermaid
graph TB
    subgraph "YAML Configuration File"
        YAML["grpo_math_1B.yaml"]
    end
    
    subgraph "OmegaConf Layer [nemo_rl/utils/config.py]"
        OMEGA["load_config_with_inheritance()"]
        INTERP["Variable Interpolation"]
        MERGE["merge_with_override()"]
    end
    
    subgraph "TypedDict Schema Layer"
        MASTER["MasterConfig [nemo_rl/algorithms/grpo.py]"]
        POLICY["PolicyConfig"]
        LOSS["ClippedPGLossConfig"]
        DATA["DataConfig [nemo_rl/data/__init__.py]"]
        GRPO["GRPOConfig"]
        LOGGER["GRPOLoggerConfig"]
    end
    
    subgraph "Validation Logic [tests/unit/test_config_validation.py]"
        VAL["validate_config_section()"]
        ADAPTER["TypeAdapter.validate_python()"]
    end
    
    YAML --> OMEGA
    OMEGA --> INTERP
    INTERP --> MERGE
    MERGE --> MASTER
    
    MASTER --> VAL
    VAL --> ADAPTER
    
    MASTER --> POLICY
    MASTER --> LOSS
    MASTER --> DATA
    MASTER --> GRPO
    MASTER --> LOGGER
```
Sources: `[nemo_rl/utils/config.py:35-37]()`, `[tests/unit/test_config_validation.py:24-33]()`, `[tests/unit/test_config_validation.py:45-59]()`

**MasterConfig Structure for GRPO**

The `MasterConfig` for GRPO contains the following top-level keys, as seen in the configuration recipes:

| Key | Purpose | Example File Reference |
|-----|---------|------------------------|
| `grpo` | GRPO algorithm hyperparameters (steps, epochs, baseline). | `[examples/configs/grpo_math_1B.yaml:2-27]()` |
| `loss_fn` | Policy gradient loss hyperparameters (KL penalty, clipping). | `[examples/configs/grpo_math_1B.yaml:55-86]()` |
| `checkpointing` | Checkpoint saving/loading settings (dir, frequency). | `[examples/configs/grpo_math_1B.yaml:113-129]()` |
| `policy` | Model, precision, and parallelism settings (DTensor/Megatron). | `[examples/configs/grpo_math_1B.yaml:125-140]()` |
| `env` | Environment configurations (math workers, reward functions). | `[examples/configs/grpo_math_1B.yaml:183-187]()` |
| `logger` | Logging configuration (WandB, TensorBoard, MLflow). | `[examples/configs/grpo_math_1B.yaml:188-198]()` |

Sources: `[examples/configs/grpo_math_1B.yaml:1-200]()`

## TypedDict Schema Hierarchy

The configuration system uses nested `TypedDict` definitions. This allows the codebase to maintain strict typing while using standard Python dictionaries at runtime.

### MasterConfig Mapping

The test suite maps algorithm types to their respective `MasterConfig` classes for validation:

| Algorithm | MasterConfig Class |
|-----------|--------------------|
| GRPO | `GRPOMasterConfig` |
| SFT | `SFTMasterConfig` |
| DPO | `DPOMasterConfig` |
| RM | `RMMasterConfig` |
| Distillation | `DistillationMasterConfig` |
| PPO | `PPOMasterConfig` |

Sources: `[tests/unit/algorithms/test_grpo.py:33]()`, `[tests/unit/test_config_validation.py:24-33]()`, `[tests/unit/test_config_validation.py:116-146]()`

### Policy and Parallelism Configs

Policies support two primary backends, each with distinct configuration blocks:
- **DTensor (`dtensor_cfg`)**: Controls FSDP2, Tensor Parallel, and LoRA for models under 70B. `[examples/configs/grpo_math_1B.yaml:141-155]()`
- **Megatron (`megatron_cfg`)**: Controls 6D parallelism and MCore features for large models. `[examples/configs/grpo_math_1B.yaml:167-179]()`

## Configuration Loading and Validation

### Loading Process

The entry point for configuration loading is `load_config_with_inheritance` in `[nemo_rl/utils/config.py:35-37]()`. It follows these steps:
1.  **Read YAML**: Loads the file using `OmegaConf`.
2.  **Inheritance**: Recursively resolves the `defaults` key to merge parent configs. `[tests/unit/utils/test_config.py:64-64]()`
3.  **Interpolation**: Resolves `${...}` variable references. `[tests/unit/utils/test_config.py:225-228]()`
4.  **Conversion**: Converts the `DictConfig` to a plain Python dictionary using `OmegaConf.to_container(config, resolve=True)`. `[tests/unit/test_config_validation.py:106-107]()`

### Validation Patterns

NeMo RL implements rigorous validation to ensure configuration consistency.

**1. Pydantic Validation**
The test suite uses Pydantic's `TypeAdapter` to validate every YAML file in the `examples/configs` directory against its corresponding `MasterConfig` TypedDict.
Sources: `[tests/unit/test_config_validation.py:45-61]()`

**2. Accuracy Checks (TP Size)**
A specific validation check exists to prevent accuracy issues when `tensor_parallel_size >= 4`. This ensures that configuration parameters that could lead to batch-variant results are flagged unless explicitly ignored.
Sources: `[tests/unit/test_config_validation.py:156-175]()`

## Tooling: config_cli

The `tools/config_cli.py` script provides utilities for managing the configuration files.

| Subcommand | Purpose |
|------------|---------|
| `minimize-check` | Used in pre-commit to ensure recipes only contain overrides and not redundant default values. |

Sources: `[tools/config_cli.py:80-80]()`, `[.pre-commit-config.yaml:71-80]()`

## Variable Interpolation and Resolvers

NeMo RL registers custom OmegaConf resolvers to perform arithmetic within YAML files, reducing manual calculations for batch sizes and sequence lengths.

**Registered Resolvers:**
- `mul`: `${mul:a, b}`
- `div`: `${div:a, b}`

Sources: `[nemo_rl/utils/config.py:42-42]()`

**Example Interpolation:**
```yaml
policy:
  train_micro_batch_size: 4
  max_total_sequence_length: 512
  sequence_packing:
    train_mb_tokens: ${mul:${policy.max_total_sequence_length}, ${policy.train_micro_batch_size}}
```
Sources: `[examples/configs/grpo_math_1B.yaml:161-163]()`

## Configuration Inheritance

The system supports inheritance via the `defaults` key. This allows specialized configurations (like Megatron-based GRPO) to inherit from base configurations.

**Inheritance Example:**
- `grpo_math_1B_megatron.yaml` inherits from `grpo_math_1B.yaml`. `[tests/unit/reference_configs/grpo_math_1B.yaml:1-1]()`
- `rlvr.yaml` inherits from `lightning35_launch.sh`. `[examples/nemo_gym/nemotron-3.5-lightning/rlvr.yaml:1-1]()`

Sources: `[nemo_rl/utils/config.py:35-37]()`, `[tools/config_cli.py:67-68]()`

---

# Page: Policy Configuration

# Policy Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/distillation_math.yaml](examples/configs/distillation_math.yaml)
- [examples/configs/distillation_math_megatron.yaml](examples/configs/distillation_math_megatron.yaml)
- [examples/configs/dpo.yaml](examples/configs/dpo.yaml)
- [examples/configs/grpo_math_1B_megatron.yaml](examples/configs/grpo_math_1B_megatron.yaml)
- [examples/configs/rm.yaml](examples/configs/rm.yaml)
- [examples/configs/sft.yaml](examples/configs/sft.yaml)
- [examples/configs/sft_openmathinstruct2_megatron.yaml](examples/configs/sft_openmathinstruct2_megatron.yaml)
- [examples/configs/vlm_grpo_3B.yaml](examples/configs/vlm_grpo_3B.yaml)
- [examples/configs/vlm_grpo_3B_megatron.yaml](examples/configs/vlm_grpo_3B_megatron.yaml)
- [nemo_rl/modelopt/models/generation/vllm_quant_worker.py](nemo_rl/modelopt/models/generation/vllm_quant_worker.py)
- [nemo_rl/modelopt/utils.py](nemo_rl/modelopt/utils.py)
- [nemo_rl/models/generation/__init__.py](nemo_rl/models/generation/__init__.py)
- [nemo_rl/models/generation/vllm/config.py](nemo_rl/models/generation/vllm/config.py)
- [nemo_rl/models/megatron/setup.py](nemo_rl/models/megatron/setup.py)
- [nemo_rl/models/policy/__init__.py](nemo_rl/models/policy/__init__.py)
- [nemo_rl/models/policy/interfaces.py](nemo_rl/models/policy/interfaces.py)
- [nemo_rl/models/policy/lm_policy.py](nemo_rl/models/policy/lm_policy.py)
- [nemo_rl/models/policy/utils.py](nemo_rl/models/policy/utils.py)
- [nemo_rl/models/policy/workers/megatron_policy_worker.py](nemo_rl/models/policy/workers/megatron_policy_worker.py)
- [tests/test_suites/nightly.txt](tests/test_suites/nightly.txt)
- [tests/unit/models/megatron/test_megatron_setup.py](tests/unit/models/megatron/test_megatron_setup.py)
- [tests/unit/models/policy/test_megatron_quant_worker.py](tests/unit/models/policy/test_megatron_quant_worker.py)
- [tests/unit/models/policy/test_megatron_worker.py](tests/unit/models/policy/test_megatron_worker.py)
- [tests/unit/models/policy/test_utils.py](tests/unit/models/policy/test_utils.py)
- [tests/unit/test_recipes_and_test_suites.py](tests/unit/test_recipes_and_test_suites.py)

</details>



## Purpose and Scope

This document describes the `PolicyConfig` TypedDict and its nested configuration structures, which provide a unified interface for configuring models in NeMo RL. The `PolicyConfig` appears in the `policy` section of algorithm configuration files and controls:

- **Model selection and loading** (model name, tokenizer, precision, and `hf_config_overrides`).
- **Training backend selection** (DTensor or Megatron, mutually exclusive).
- **Optimization settings** (optimizer, scheduler, learning rate, gradient clipping).
- **Batch processing** (dynamic batching, sequence packing).
- **Advanced features** (LoRA, FP8 quantization, activation checkpointing).
- **Speculative decoding** (Eagle3 draft model training and inference).
- **Generation configuration** (nested `GenerationConfig`).

For information about the broader configuration system and YAML inheritance, see page 6.1. For algorithm-specific configurations, see page 6.3. For generation backend details, see pages 3.6, 3.6.1, and 3.6.2.

---

## PolicyConfig Structure

The `PolicyConfig` is defined as a TypedDict in [nemo_rl/models/policy/__init__.py:221-253]() and serves as the schema for the `policy` section in algorithm configurations. It contains both required and optional fields that control all aspects of model behavior.

### Core Configuration Fields

**PolicyConfig TypedDict Composition**

```mermaid
graph TB
    PolicyConfigFile["nemo_rl/models/policy/__init__.py"]
    
    subgraph TypedDictSchema["PolicyConfig TypedDict Schema"]
        PolicyConfig["PolicyConfig<br/>(lines 221-253)"]
        
        ModelFields["model_name: str<br/>tokenizer: TokenizerConfig<br/>precision: str<br/>hf_config_overrides: dict"]
        
        BatchFields["train_global_batch_size: int<br/>train_micro_batch_size: int<br/>logprob_batch_size: int<br/>generation_batch_size: int"]
        
        BackendFields["dtensor_cfg: DTensorConfig | DTensorConfigDisabled<br/>megatron_cfg: MegatronConfig | MegatronConfigDisabled"]
        
        OptimFields["optimizer: PytorchOptimizerConfig | None<br/>scheduler: list[SchedulerConfig] | None<br/>max_grad_norm: float | int | None<br/>max_total_sequence_length: int"]
        
        AdvancedFields["dynamic_batching: DynamicBatchingConfig | DynamicBatchingConfigDisabled<br/>sequence_packing: SequencePackingConfig | SequencePackingConfigDisabled<br/>generation: GenerationConfig<br/>draft: DraftConfig | None"]
    end
    
    subgraph NestedTypes["Referenced Type Definitions"]
        TokenizerCfg["TokenizerConfig<br/>(lines 271-273)"]
        DTensorCfg["DTensorConfig<br/>(lines 112-136)"]
        MegatronCfg["MegatronConfig<br/>(lines 201-218)"]
        DraftCfg["DraftConfig<br/>(lines 276-282)"]
        GenCfg["GenerationConfig<br/>generation/interfaces.py"]
    end
    
    PolicyConfigFile --> PolicyConfig
    PolicyConfig --> ModelFields
    PolicyConfig --> BatchFields
    PolicyConfig --> BackendFields
    PolicyConfig --> OptimFields
    PolicyConfig --> AdvancedFields
    
    BackendFields -.-> DTensorCfg
    BackendFields -.-> MegatronCfg
    ModelFields -.-> TokenizerCfg
    AdvancedFields -.-> GenCfg
    AdvancedFields -.-> DraftCfg
```

**Sources:** [nemo_rl/models/policy/__init__.py:221-253](), [nemo_rl/models/policy/__init__.py:112-136](), [nemo_rl/models/policy/__init__.py:201-218](), [nemo_rl/models/policy/__init__.py:276-282]()

### Configuration Table

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `model_name` | `str` | ✓ | HuggingFace model identifier (e.g., `"Qwen/Qwen2.5-1.5B"`) |
| `tokenizer` | `TokenizerConfig` | ✓ | Tokenizer configuration (name, chat template, kwargs) |
| `train_global_batch_size` | `int` | ✓ | Total batch size across all workers |
| `train_micro_batch_size` | `int` | ✓ | Per-worker batch size for training |
| `logprob_batch_size` | `int` | - | Per-worker batch size for log probability computation |
| `precision` | `str` | ✓ | Model precision: `"float32"`, `"bfloat16"`, `"float16"` |
| `max_total_sequence_length` | `int` | ✓ | Maximum sequence length (prompt + generation) |
| `dtensor_cfg` | `DTensorConfig \| DTensorConfigDisabled` | ✓ | DTensor backend configuration |
| `megatron_cfg` | `MegatronConfig \| MegatronConfigDisabled` | - | Megatron backend configuration |
| `optimizer` | `PytorchOptimizerConfig \| None` | - | PyTorch optimizer (DTensor only) |
| `scheduler` | `list[SchedulerConfig] \| None` | - | Learning rate scheduler (DTensor only) |
| `draft` | `DraftConfig \| None` | - | Eagle3 speculative decoding configuration |
| `dynamic_batching` | `DynamicBatchingConfig \| DynamicBatchingConfigDisabled` | ✓ | Dynamic batch sizing based on token count |
| `sequence_packing` | `SequencePackingConfig \| SequencePackingConfigDisabled` | - | Sequence packing to eliminate padding |

**Sources:** [nemo_rl/models/policy/__init__.py:221-253](), [examples/configs/grpo_math_1B_megatron.yaml:45-55]()

---

## Backend Configuration

NeMo RL supports two training backends. Exactly one must have `enabled: true`. This is enforced during `Policy` initialization [nemo_rl/models/policy/lm_policy.py:90-94]().

### DTensor Configuration

DTensor uses PyTorch's native FSDP2 for distributed training. It is ideal for models under 70B and LoRA fine-tuning. Version 2 (`_v2: true`) utilizes the `nemo_automodel` backend [nemo_rl/models/policy/lm_policy.py:133-137]().

**DTensorConfig Structure** ([nemo_rl/models/policy/__init__.py:112-136]()):

| Field | Type | Description |
|-------|------|-------------|
| `enabled` | `Literal[True]` | Must be `True` to use DTensor backend |
| `_v2` | `bool` | Use `DTensorPolicyWorkerV2` (AutoModel backend) |
| `tensor_parallel_size` | `int` | Tensor parallelism degree |
| `context_parallel_size` | `int` | Context parallelism degree |
| `dp_replicate_size` | `int` | Size of HSDP replicate dimension (v2 only) |
| `sequence_parallel` | `bool` | Enable sequence parallelism |
| `activation_checkpointing` | `bool` | Enable gradient checkpointing |
| `lora_cfg` | `LoRAConfig` | LoRA configuration |
| `automodel_kwargs` | `AutomodelKwargs` | Kwargs for `from_pretrained` (e.g., `force_hf`, `backend`) |

**Sources:** [nemo_rl/models/policy/__init__.py:112-136](), [nemo_rl/models/policy/lm_policy.py:131-157](), [examples/configs/sft.yaml:46-66]()

### Megatron Configuration

Megatron backend provides 6D parallelism and is designed for multi-node, large-scale training using Megatron-LM and Megatron-Bridge [nemo_rl/models/policy/workers/megatron_policy_worker.py:25-33]().

**MegatronConfig Structure** ([nemo_rl/models/policy/__init__.py:201-218]()):

| Field | Type | Description |
|-------|------|-------------|
| `enabled` | `Literal[True]` | Must be `True` to use Megatron backend |
| `empty_unused_memory_level` | `int` | Memory cleanup level (use `1` for RL to allow offloading) |
| `tensor_model_parallel_size` | `int` | TP degree |
| `pipeline_model_parallel_size` | `int` | PP degree |
| `context_parallel_size` | `int` | CP degree |
| `expert_model_parallel_size` | `int` | EP degree for MoE |
| `apply_rope_fusion` | `bool` | Enable RoPE fusion |
| `moe_enable_deepep` | `bool` | Enable DeepEP for MoE models |
| `peft` | `MegatronPeftConfig` | PEFT/LoRA for Megatron |

**Sources:** [nemo_rl/models/policy/__init__.py:201-218](), [examples/configs/grpo_math_1B_megatron.yaml:87-135](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:148]()

---

## Speculative Decoding (DraftConfig)

NeMo RL supports speculative decoding via Eagle3 draft models. This is only supported with the Megatron backend [nemo_rl/models/policy/lm_policy.py:95-99]().

**DraftConfig Structure** ([nemo_rl/models/policy/__init__.py:276-282]()):

| Field | Type | Description |
|-------|------|-------------|
| `enabled` | `bool` | Enable Eagle3 draft model training/inference |
| `model_name` | `str \| None` | HF model name for the draft model |
| `loss_weight` | `float` | Weight for the draft model's loss in the total loss |
| `num_layers` | `int \| None` | Number of draft layers to use |
| `aux_layer_indices` | `list[int] \| None` | Indices of target model layers to attach draft layers |

**Sources:** [nemo_rl/models/policy/__init__.py:276-282](), [nemo_rl/models/policy/lm_policy.py:89-99](), [nemo_rl/models/megatron/setup.py:81-85]()

---

## Batching and Packing

NeMo RL provides **dynamic batching** and **sequence packing** to optimize GPU utilization. These are mutually exclusive with speculative decoding [nemo_rl/models/policy/lm_policy.py:100-106]().

### Dynamic Batching
Adjusts micro-batch size based on total tokens. Configured via `DynamicBatchingConfig` [nemo_rl/models/policy/__init__.py:180-190]().
- `train_mb_tokens`: Target tokens per training micro-batch.
- `sequence_length_round`: Rounding factor for sequence lengths (e.g., 64).

### Sequence Packing
Concatenates multiple sequences into one packed sequence to eliminate padding. Configured via `SequencePackingConfig` [nemo_rl/models/policy/__init__.py:142-148]().
- `algorithm`: Usually `"modified_first_fit_decreasing"`.
- `train_mb_tokens`: Total tokens in a packed sequence.

**Sources:** [nemo_rl/models/policy/__init__.py:142-148](), [nemo_rl/models/policy/__init__.py:180-190](), [examples/configs/grpo_math_1B_megatron.yaml:64-75]()

---

## LoRA Configuration

LoRA is supported in both DTensor and Megatron backends with different configuration schemas.

### DTensor LoRA
Configured via `lora_cfg` [nemo_rl/models/policy/__init__.py:95-105]() (previously [nemo_rl/models/policy/__init__.py:25-35]()).
- `target_modules`: List of module names (e.g., `["q_proj", "v_proj"]`).
- `match_all_linear`: If `True`, applies to all linear layers.
- `use_triton`: Optimized kernels (requires `flash-attn`, disable if TP > 1) [examples/configs/sft.yaml:79]().

### Megatron PEFT
Configured via `megatron_cfg.peft` [nemo_rl/models/policy/__init__.py:159-171]() (previously [nemo_rl/models/policy/__init__.py:159-171]()).
- `lora_A_init_method`: Initialization for A matrix (e.g., `"xavier"`).
- `lora_B_init_method`: Initialization for B matrix (e.g., `"zero"`).

**Sources:** [nemo_rl/models/policy/__init__.py:95-105](), [nemo_rl/models/policy/__init__.py:159-171](), [examples/configs/sft.yaml:68-79]()

---

## Implementation and Data Flow

The `Policy` class acts as the primary entry point, dispatching to either `DTensorPolicyWorker` or `MegatronPolicyWorker` based on the configuration [nemo_rl/models/policy/lm_policy.py:107-163]().

**Configuration to Worker Mapping**

```mermaid
graph LR
    subgraph ConfigSpace["Configuration Space (YAML/TypedDict)"]
        PC["PolicyConfig"]
        DTC["DTensorConfig"]
        MGC["MegatronConfig"]
        LC["LoRAConfig"]
        DRC["DraftConfig"]
    end

    subgraph EntitySpace["Code Entity Space (Classes)"]
        Policy["Policy<br/>(lm_policy.py)"]
        DTWorker["DTensorPolicyWorkerV2<br/>(dtensor_policy_worker_v2.py)"]
        MGWorker["MegatronPolicyWorker<br/>(megatron_policy_worker.py)"]
        AutoModel["AutoModel<br/>(DTensor Backend)"]
        Bridge["AutoBridge<br/>(Megatron Backend)"]
        DraftBuilder["build_draft_model<br/>(megatron/draft/utils.py)"]
    end

    PC --> Policy
    DTC --> DTWorker
    MGC --> MGWorker
    LC --> DTWorker
    LC --> MGWorker
    DRC --> DraftBuilder
    
    DTWorker --> AutoModel
    MGWorker --> Bridge
    MGWorker --> DraftBuilder
```

**Sources:** [nemo_rl/models/policy/lm_policy.py:62-163](), [nemo_rl/models/megatron/setup.py:24-26](), [nemo_rl/models/megatron/setup.py:81-85](), [nemo_rl/models/policy/__init__.py:221-253]()

---

# Page: Algorithm Configuration

# Algorithm Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/ppo.md](docs/guides/ppo.md)
- [examples/configs/distillation_math.yaml](examples/configs/distillation_math.yaml)
- [examples/configs/distillation_math_megatron.yaml](examples/configs/distillation_math_megatron.yaml)
- [examples/configs/dpo.yaml](examples/configs/dpo.yaml)
- [examples/configs/grpo_math_1B.yaml](examples/configs/grpo_math_1B.yaml)
- [examples/configs/grpo_math_1B_megatron.yaml](examples/configs/grpo_math_1B_megatron.yaml)
- [examples/configs/ppo_math_1B.yaml](examples/configs/ppo_math_1B.yaml)
- [examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-noncolocated.yaml](examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-noncolocated.yaml)
- [examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-2n8g-megatron-valuetp2sp-dynbatch-noncolocated.yaml](examples/configs/recipes/llm/ppo-qwen2.5-1.5b-gsm8k-2n8g-megatron-valuetp2sp-dynbatch-noncolocated.yaml)
- [examples/configs/rm.yaml](examples/configs/rm.yaml)
- [examples/configs/sft.yaml](examples/configs/sft.yaml)
- [examples/configs/sft_openmathinstruct2_megatron.yaml](examples/configs/sft_openmathinstruct2_megatron.yaml)
- [examples/configs/vlm_grpo_3B.yaml](examples/configs/vlm_grpo_3B.yaml)
- [examples/configs/vlm_grpo_3B_megatron.yaml](examples/configs/vlm_grpo_3B_megatron.yaml)
- [nemo_rl/algorithms/grpo.py](nemo_rl/algorithms/grpo.py)
- [nemo_rl/algorithms/grpo_sync.py](nemo_rl/algorithms/grpo_sync.py)
- [nemo_rl/algorithms/ppo.py](nemo_rl/algorithms/ppo.py)
- [tests/functional/L1_Functional_Tests_PPO.sh](tests/functional/L1_Functional_Tests_PPO.sh)
- [tests/functional/ppo_megatron_non_colocated.sh](tests/functional/ppo_megatron_non_colocated.sh)
- [tests/functional/ppo_non_colocated.sh](tests/functional/ppo_non_colocated.sh)
- [tests/test_suites/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-noncolocated.sh](tests/test_suites/llm/ppo-qwen2.5-1.5b-gsm8k-1n8g-automodel-noncolocated.sh)
- [tests/test_suites/llm/ppo-qwen2.5-1.5b-gsm8k-2n8g-megatron-valuetp2sp-dynbatch-noncolocated.sh](tests/test_suites/llm/ppo-qwen2.5-1.5b-gsm8k-2n8g-megatron-valuetp2sp-dynbatch-noncolocated.sh)
- [tests/unit/algorithms/test_grpo.py](tests/unit/algorithms/test_grpo.py)
- [tests/unit/algorithms/test_ppo.py](tests/unit/algorithms/test_ppo.py)
- [tests/unit/reference_configs/distillation_math.yaml](tests/unit/reference_configs/distillation_math.yaml)
- [tests/unit/reference_configs/dpo.yaml](tests/unit/reference_configs/dpo.yaml)
- [tests/unit/reference_configs/grpo_math_1B.yaml](tests/unit/reference_configs/grpo_math_1B.yaml)
- [tests/unit/reference_configs/ppo_math_1B_megatron.yaml](tests/unit/reference_configs/ppo_math_1B_megatron.yaml)
- [tests/unit/reference_configs/sft.yaml](tests/unit/reference_configs/sft.yaml)

</details>



## Purpose and Scope

This page documents algorithm-specific configuration for the training algorithms supported by NeMo RL: GRPO, SFT, DPO, Reward Model Training, Distillation, DAPO, and ProRLv2. Each algorithm has its own configuration schema defined as a `TypedDict` or `BaseModel` in its respective module. These configurations control training parameters, validation schedules, loss function behavior, and algorithm-specific hyperparameters like advantage estimation or KL penalty types.

For policy model configuration (training backends, parallelism, optimizer), see [Policy Configuration](6.2). For data pipeline configuration, see [Dataset Loading and Processing](5.1). For the overall configuration system architecture, see [Configuration Architecture](6.1).

## Configuration Structure

All algorithms share a common `MasterConfig` structure that combines algorithm-specific settings with shared infrastructure configuration.

### MasterConfig Architecture

```mermaid
graph TB
    subgraph "MasterConfig_Structure"
        ALG["Algorithm_Config<br/>(GRPOConfig | SFTConfig | DPOConfig | DistillationConfig | PPOConfig)"]
        POLICY["policy: PolicyConfig"]
        DATA["data: DataConfig"]
        CLUSTER["cluster: ClusterConfig"]
        LOGGER["logger: LoggerConfig"]
        CHECKPOINT["checkpointing: CheckpointingConfig"]
        LOSS["loss_fn: LossConfig<br/>(ClippedPGLossConfig | DPOLossConfig | DistillationLossConfig | MseValueLossConfig)"]
        ENV["env: dict[str, Any]<br/>(Environment settings)"]
    end

    YAML["YAML_Configuration_File"] --> OMEGA["OmegaConf.load"]
    OMEGA --> MASTER["MasterConfig_Instance"]

    MASTER --> ALG
    MASTER --> POLICY
    MASTER --> DATA
    MASTER --> CLUSTER
    MASTER --> LOGGER
    MASTER --> CHECKPOINT
    MASTER --> LOSS
    MASTER --> ENV

    ALG --> SETUP["setup() function"]
    POLICY --> SETUP
    DATA --> SETUP
    LOSS --> SETUP

    SETUP --> TRAIN_SYNC["grpo_train() / sft.setup() / ppo.setup()"]
    SETUP --> TRAIN_ASYNC["async_grpo_train()"]
```

Sources: [nemo_rl/algorithms/grpo.py:214-223](), [nemo_rl/algorithms/sft.py:83-89](), [nemo_rl/algorithms/dpo.py:85-91](), [nemo_rl/algorithms/distillation.py:131-142](), [nemo_rl/algorithms/ppo.py:200-209]()

## Algorithm-Specific Configurations

### GRPO Configuration

`GRPOConfig` controls Group Relative Policy Optimization training. GRPO is an on-policy RL algorithm that requires generation during training to estimate relative advantages within groups of responses.

#### Core Training Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_prompts_per_step` | `int` | Number of unique prompts sampled per training step. |
| `num_generations_per_prompt` | `int` | Number of responses generated for each prompt (group size $G$). |
| `max_rollout_turns` | `int` | Maximum number of environment interaction turns per rollout. |
| `max_num_epochs` | `int` | Maximum training epochs. |
| `max_num_steps` | `int` | Maximum training steps. |
| `seed` | `int` | Random seed for reproducibility. |

Sources: [nemo_rl/algorithms/grpo.py:157-178](), [examples/configs/grpo_math_1B.yaml:3-18]()

#### Advantage Estimation

GRPO supports multiple advantage estimators via `AdvEstimatorConfig`.

```mermaid
graph LR
    subgraph "Advantage_Estimator_Logic"
        CFG["AdvEstimatorConfig"]
        CFG -->|"name: 'grpo'"| GRPOEST["GRPOAdvantageEstimator"]
        CFG -->|"name: 'gdpo'"| GDPOEST["GDPOAdvantageEstimator"]
        CFG -->|"name: 'reinforce_plus_plus'"| REINEST["ReinforcePlusPlusAdvantageEstimator"]
        CFG -->|"name: 'opd'"| OPDEST["OPDAdvantageEstimator"]
    end

    subgraph "Estimator_Params"
        NORM["normalize_rewards"]
        LOO["use_leave_one_out_baseline"]
        MINUS["minus_baseline"]
        RW["reward_weights"]
    end

    GRPOEST -.-> NORM
    GRPOEST -.-> LOO
    REINEST -.-> NORM
    REINEST -.-> MINUS
    GDPOEST -.-> RW
```

- **GRPO**: Uses the mean and standard deviation of rewards within a group to compute advantages. [nemo_rl/algorithms/advantage_estimator.py:33]()
- **Reinforce++**: Subtracts a per-prompt mean baseline and can add KL penalty directly to the reward instead of the loss (`use_kl_in_reward`). [nemo_rl/algorithms/advantage_estimator.py:34]()
- **GDPO**: Extension for multi-objective reward components. [nemo_rl/algorithms/advantage_estimator.py:32]()
- **OPD**: On-Policy Distillation advantage estimator. [nemo_rl/algorithms/advantage_estimator.py:31]()

Sources: [nemo_rl/algorithms/grpo.py:146-156](), [examples/configs/grpo_math_1B.yaml:31-35]()

#### Async GRPO Configuration

Asynchronous GRPO allows for decoupling generation and training via a replay buffer.

| Parameter | Type | Description |
|-----------|------|-------------|
| `enabled` | `bool` | Enable async training mode. |
| `max_trajectory_age_steps` | `int` | Max age (in training steps) for trajectories in buffer. |
| `max_generation_failures` | `int` | Number of generation-worker failures tolerated before aborting. |
| `in_flight_weight_updates` | `bool` | Sync weights immediately after training without waiting for generations. |
| `recompute_kv_cache_after_weight_updates` | `bool` | Recompute KV cache after weight updates. |

Sources: [nemo_rl/algorithms/grpo.py:182-190](), [examples/configs/grpo_math_1B.yaml:56-61]()

#### Dynamic Sampling (DAPO/ProRLv2)

Dynamic sampling (a key component of DAPO) filters prompts with zero reward variance to improve training efficiency.

| Parameter | Type | Description |
|-----------|------|-------------|
| `use_dynamic_sampling` | `bool` | Enable dynamic sampling to discard prompts with zero reward std. |
| `batch_multiplier` | `float` | Multiplier for generation batch size when dynamic sampling is enabled. |
| `dynamic_sampling_max_gen_batches` | `int` | Maximum generation attempts before error if insufficient variance. |

Sources: [nemo_rl/algorithms/grpo.py:179-181](), [examples/configs/grpo_math_1B.yaml:27-28]()

#### Reward Processing and Shaping

Reward shaping applies penalties for undesirable behavior like overlong responses or improper stopping.

```mermaid
graph LR
    RAW["Environment Rewards"] --> SHAPE["apply_reward_shaping()"]
    SHAPE --> SCALE["RewardScalingConfig"]
    SCALE --> ADV["Advantage Estimation"]

    subgraph "Shaping_Parameters"
        OLP["overlong_buffer_penalty"]
        SPP["stop_properly_penalty_coef"]
        MRL["max_response_length"]
    end

    subgraph "Scaling_Parameters"
        SMIN["source_min"]
        SMAX["source_max"]
        TMIN["target_min"]
        TMAX["target_max"]
    end
```

Sources: [nemo_rl/algorithms/grpo.py:175-178](), [nemo_rl/algorithms/reward_functions.py:42-45](), [examples/configs/grpo_math_1B.yaml:30-34]()

### SFT Configuration

`SFTConfig` controls Supervised Fine-Tuning. It primarily manages the training duration and validation schedule for standard Cross-Entropy loss training.

| Parameter | Type | Description |
|-----------|------|-------------|
| `max_num_steps` | `int` | Maximum training steps. |
| `max_num_epochs` | `int` | Maximum training epochs. |
| `val_period` | `int` | Frequency of validation steps. |
| `val_batches` | `int` | Number of batches to evaluate during validation. |
| `only_unmask_final` | `bool` | If true, only the final turn in a conversation is unmasked for loss. |

Sources: [nemo_rl/algorithms/sft.py:68-81](), [examples/configs/sft.yaml:2-15]()

### DPO Configuration

`DPOConfig` controls Direct Preference Optimization. DPO trains on preference pairs (chosen/rejected) and uses a preference loss based on the log-ratio of current and reference model probabilities.

#### DPO-Specific Loss Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `reference_policy_kl_penalty` | `float` | $\beta$ coefficient for divergence from reference policy. |
| `preference_average_log_probs` | `bool` | Whether to normalize log probs by sequence length in preference loss. |
| `preference_loss_weight` | `float` | Coefficient for the DPO preference loss. |
| `sft_loss_weight` | `float` | Coefficient for auxiliary SFT loss (default 0). |

Sources: [nemo_rl/algorithms/dpo.py:61-82](), [examples/configs/dpo.yaml:13-21]()

### Reward Model Training Configuration

Reward Model training uses a `RewardModelConfig` to define its training parameters. This typically involves training a model to predict human preferences using a Bradley-Terry loss.

| Parameter | Type | Description |
|-----------|------|-------------|
| `max_num_epochs` | `int` | Maximum training epochs. |
| `max_num_steps` | `int` | Maximum training steps. |
| `val_period` | `int` | Frequency of validation steps. |
| `val_batches` | `int` | Number of batches to evaluate during validation. |
| `preference_average_log_probs` | `bool` | Whether to normalize log probabilities by sequence length. |

Sources: [nemo_rl/algorithms/reward_model.py:46-59](), [examples/configs/rm.yaml:2-12]()

### Distillation Configuration

Distillation involves a teacher-student setup where the student learns from teacher logits or top-k logprobs.

| Parameter | Type | Description |
|-----------|------|-------------|
| `topk_logits_k` | `int` | Number of top-k logits to extract from the teacher. |
| `num_prompts_per_step` | `int` | Prompts per step for on-policy distillation. |
| `num_generations_per_prompt` | `int` | Generations per prompt. |
| `max_rollout_turns` | `int` | Maximum number of environment interaction turns per rollout. |
| `max_num_steps` | `int` | Maximum training steps. |
| `max_num_epochs` | `int` | Maximum training epochs. |

Sources: [nemo_rl/algorithms/distillation.py:91-107](), [examples/configs/distillation_math.yaml:3-15]()

### PPO Configuration

`PPOConfig` controls Proximal Policy Optimization training. PPO is an on-policy RL algorithm that uses an actor-critic setup with a value model.

#### Core Training Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_prompts_per_step` | `int` | Number of unique prompts sampled per training step. |
| `num_generations_per_prompt` | `int` | Number of responses generated for each prompt. |
| `max_num_epochs` | `int` | Maximum training epochs. |
| `max_num_steps` | `int` | Maximum training steps. |
| `max_rollout_turns` | `int` | Maximum number of environment interaction turns per rollout. |
| `ppo_epochs` | `int` | Number of PPO epochs for policy and value updates. |
| `seed` | `int` | Random seed for reproducibility. |
| `policy_training_start_step` | `int` | Number of critic-only warmup steps before policy training begins. |

Sources: [nemo_rl/algorithms/ppo.py:121-160](), [examples/configs/ppo_math_1B.yaml:2-16]()

#### Advantage Estimation (PPO)

PPO uses `AdvEstimatorConfig` to configure its advantage estimator, typically Generalized Advantage Estimation (GAE).

```mermaid
graph LR
    subgraph "PPO_Advantage_Estimator_Logic"
        PPO_CFG["PPOConfig.adv_estimator"]
        PPO_CFG -->|"name: 'gae'"| GAE_EST["GeneralizedAdvantageEstimator"]
        PPO_CFG -->|"name: 'raw_reward'"| RAW_EST["RawRewardAdvantageEstimator"]
    end

    subgraph "GAE_Parameters"
        GAE_LAMBDA["gae_lambda"]
        GAE_GAMMA["gae_gamma"]
        NORM_ADV["normalize_advantages"]
        GAE_LAMBDA_VALUE["gae_lambda_value (VAPO)"]
        GAE_LAMBDA_POLICY["gae_lambda_policy (VAPO)"]
        LENGTH_ADAPTIVE_ALPHA["length_adaptive_alpha"]
    end

    GAE_EST -.-> GAE_LAMBDA
    GAE_EST -.-> GAE_GAMMA
    GAE_EST -.-> NORM_ADV
    GAE_EST -.-> GAE_LAMBDA_VALUE
    GAE_EST -.-> GAE_LAMBDA_POLICY
    GAE_EST -.-> LENGTH_ADAPTIVE_ALPHA
```

- **GAE**: Generalized Advantage Estimation, configured with `gae_lambda` and `gae_gamma`. Can also normalize advantages. [nemo_rl/algorithms/advantage_estimator.py:29]()
- **VAPO Decoupled GAE**: Allows separate `gae_lambda` for value and policy updates (`gae_lambda_value`, `gae_lambda_policy`). [nemo_rl/algorithms/ppo.py:115-116]()
- **Raw Reward**: Uses raw rewards as advantages. [nemo_rl/algorithms/advantage_estimator.py:30]()

Sources: [nemo_rl/algorithms/ppo.py:106-120](), [examples/configs/ppo_math_1B.yaml:30-36]()

## Loss Function Parameters

Algorithm-specific loss functions are configured under the `loss_fn` block in YAML.

### Clipped Policy Gradient Loss (GRPO/DAPO/ProRLv2/PPO)
`ClippedPGLossConfig` provides detailed control over the surrogate objective.

| Parameter | Type | Description |
|-----------|------|-------------|
| `reference_policy_kl_penalty` | `float` | KL penalty coefficient ($\beta$). |
| `reference_policy_kl_type` | `str` | KL approximation type (e.g., `k1`, `k2`, `k3`). |
| `kl_input_clamp_value` | `float` | Clamping value for KL input. |
| `kl_output_clamp_value` | `float` | Clamping value for KL output. |
| `ratio_clip_min` / `max` | `float` | PPO-style clipping range ($\epsilon$). |
| `ratio_clip_c` | `float` | Clipping constant for ratio. |
| `use_on_policy_kl_approximation` | `bool` | Use on-policy KL approximation. |
| `use_importance_sampling_correction` | `bool` | Enable TIS/ICE-POP for off-policy or async training. |
| `truncated_importance_sampling_type` | `str` | Type of correction: `tis`, `icepop`, or `seq-mask-tis`. |
| `truncated_importance_sampling_ratio` | `float` | Truncation ratio for importance sampling. |
| `truncated_importance_sampling_ratio_min` | `float` | Minimum truncation ratio for importance sampling. |
| `sequence_level_importance_ratios` | `bool` | Use sequence-level importance ratios. |
| `token_level_loss` | `bool` | Apply loss at the token level. |
| `force_on_policy_ratio` | `bool` | Force ratio=1.0. |
| `use_kl_in_reward` | `bool` | Reinforce++: add KL penalty to reward instead of loss. |
| `use_cispo` | `bool` | Clipped IS-weight Policy Optimization (CISPO). |
| `disable_ppo_ratio` | `bool` | Disable PPO ratio, falls back to REINFORCE-style surrogate loss. |
| `positive_example_nll_weight` | `float` | VAPO positive-example NLL loss weight. |

Sources: [nemo_rl/algorithms/loss/loss_functions.py:92-145](), [examples/configs/grpo_math_1B.yaml:79-112]()

### NLL Loss (SFT)
Configured via `NLLLossFn`. It calculates standard negative log-likelihood on masked tokens.

Sources: [nemo_rl/algorithms/loss/loss_functions.py:24-25](), [nemo_rl/algorithms/sft.py:105]()

### DPO Loss
Configured via `DPOLossFn`. This loss function is specific to DPO and handles preference pairs.

Sources: [nemo_rl/algorithms/loss/loss_functions.py:147-148](), [nemo_rl/algorithms/dpo.py:103]()

### Distillation Loss
Configured via `DistillationLossFn`. This loss function is used for knowledge distillation, typically involving KL divergence between teacher and student logits.

| Parameter | Type | Description |
|-----------|------|-------------|
| `kl_type` | `str` | Type of KL divergence: `forward`, `reverse`, or `mixed`. |
| `mixed_kl_weight` | `float` | Weight for forward KL when `kl_type` is `mixed`. |
| `zero_outside_topk` | `bool` | Zero out teacher logits outside the top-k for forward KL. |

Sources: [nemo_rl/algorithms/loss/loss_functions.py:150-156](), [examples/configs/distillation_math.yaml:16-18]()

### MSE Value Loss (PPO)
Configured via `MseValueLossConfig`. This loss function is used in PPO for training the value function.

Sources: [nemo_rl/algorithms/loss/loss_functions.py:158-160](), [nemo_rl/algorithms/ppo.py:47]()

## Common Patterns and Resumption

### Training Duration
All algorithms follow a unified duration logic: `total_steps = min(max_num_steps, max_num_epochs * len(dataloader))`.

Sources: [nemo_rl/algorithms/grpo.py:628-632](), [nemo_rl/algorithms/sft.py:197-201](), [nemo_rl/algorithms/ppo.py:269-273]()

### Save States and Resumption
Each algorithm defines a `SaveState` to track progress across checkpoints.

| Algorithm | State Structure | Key Fields |
|-----------|-----------------|------------|
| GRPO | `GRPOSaveState` | `current_step`, `consumed_samples`, `total_valid_tokens` |
| SFT | `SFTSaveState` | `step`, `epoch`, `consumed_samples`, `total_valid_tokens` |
| DPO | `DPOSaveState` | `step`, `epoch`, `total_steps`, `total_valid_tokens` |
| Distillation | `DistillationSaveState` | `current_step`, `current_epoch`, `total_steps` |
| PPO | `PPOSaveState` | `current_step`, `consumed_samples`, `total_valid_tokens` |

Sources: [nemo_rl/algorithms/grpo.py:193-211](), [nemo_rl/algorithms/sft.py:49-56](), [nemo_rl/algorithms/dpo.py:46-52](), [nemo_rl/algorithms/distillation.py:109-118](), [nemo_rl/algorithms/ppo.py:162-181]()

---

# Page: Training Recipes and Test Suites

# Training Recipes and Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/deepseek.md](docs/guides/deepseek.md)
- [examples/configs/recipes/llm/grpo-dapomath17k-dsv3-megatron.yaml](examples/configs/recipes/llm/grpo-dapomath17k-dsv3-megatron.yaml)
- [examples/configs/recipes/llm/grpo-gptoss-20b-8n8g-megatron.yaml](examples/configs/recipes/llm/grpo-gptoss-20b-8n8g-megatron.yaml)
- [examples/configs/recipes/llm/performance/dapo-deepseek-v3-64n8g.v2.yaml](examples/configs/recipes/llm/performance/dapo-deepseek-v3-64n8g.v2.yaml)
- [examples/configs/recipes/llm/performance/grpo-deepseek-v3-32n8g.yaml](examples/configs/recipes/llm/performance/grpo-deepseek-v3-32n8g.yaml)
- [examples/configs/recipes/llm/performance/grpo-qwen3-235b-16n8g.yaml](examples/configs/recipes/llm/performance/grpo-qwen3-235b-16n8g.yaml)
- [examples/configs/recipes/llm/performance/grpo-qwen3-30ba3b-24n8g-async-8off.yaml](examples/configs/recipes/llm/performance/grpo-qwen3-30ba3b-24n8g-async-8off.yaml)
- [examples/configs/recipes/llm/performance/grpo-qwen3-30ba3b-4n4g.yaml](examples/configs/recipes/llm/performance/grpo-qwen3-30ba3b-4n4g.yaml)
- [examples/configs/recipes/llm/performance/grpo-qwen3-30ba3b-4n8g-40K.yaml](examples/configs/recipes/llm/performance/grpo-qwen3-30ba3b-4n8g-40K.yaml)
- [examples/configs/recipes/llm/performance/grpo-qwen3-30ba3b-4n8g.yaml](examples/configs/recipes/llm/performance/grpo-qwen3-30ba3b-4n8g.yaml)
- [nemo_rl/models/megatron/setup.py](nemo_rl/models/megatron/setup.py)
- [nemo_rl/models/policy/__init__.py](nemo_rl/models/policy/__init__.py)
- [nemo_rl/models/policy/interfaces.py](nemo_rl/models/policy/interfaces.py)
- [nemo_rl/models/policy/lm_policy.py](nemo_rl/models/policy/lm_policy.py)
- [nemo_rl/models/policy/workers/megatron_policy_worker.py](nemo_rl/models/policy/workers/megatron_policy_worker.py)
- [tests/test_suites/README.md](tests/test_suites/README.md)
- [tests/test_suites/llm/grpo-qwen3-1.7b-6n8g-megatron-super-rlvr.sh](tests/test_suites/llm/grpo-qwen3-1.7b-6n8g-megatron-super-rlvr.sh)
- [tests/test_suites/llm/performance/grpo-qwen3-30ba3b-24n8g-async-8off.sh](tests/test_suites/llm/performance/grpo-qwen3-30ba3b-24n8g-async-8off.sh)
- [tests/test_suites/nightly.txt](tests/test_suites/nightly.txt)
- [tests/test_suites/performance.txt](tests/test_suites/performance.txt)
- [tests/unit/models/megatron/test_megatron_setup.py](tests/unit/models/megatron/test_megatron_setup.py)
- [tests/unit/models/policy/test_megatron_worker.py](tests/unit/models/policy/test_megatron_worker.py)
- [tests/unit/test_recipes_and_test_suites.py](tests/unit/test_recipes_and_test_suites.py)
- [tools/launch](tools/launch)

</details>



This page documents the pre-configured training recipes and automated test suite system that validates NeMo RL's functionality across different algorithms, models, hardware configurations, and training backends.

**Purpose**: Training recipes provide ready-to-use configurations for common training scenarios, from single-node experiments to multi-node production deployments. The test suite system ensures all recipes remain functional and tracks GPU hour budgets across different hardware platforms (H100, GB200).

**Scope**: This page covers:
- Recipe file structure and naming conventions.
- Test suite organization and validation.
- Recipe inheritance from base configurations.
- GPU hour budgeting and tracking.
- The `launch` tool for cluster job submission and code snapshots.

---

## Recipe System Architecture

Training recipes are specialized YAML configurations stored in `examples/configs/recipes/` that inherit from base configurations using Hydra's `defaults` mechanism. Each recipe corresponds to a test script that validates its functionality.

### Recipe File Organization

```mermaid
graph TB
    subgraph "Base Configurations (examples/configs/)"
        GRPO_BASE["grpo_math_1B.yaml"]
        SFT_BASE["sft.yaml"]
        DPO_BASE["dpo.yaml"]
        RM_BASE["rm.yaml"]
        DIST_BASE["distillation_math.yaml"]
        VLM_BASE["vlm_grpo_3B.yaml"]
        PRORL_BASE["prorlv2.v2.yaml"]
    end
    
    subgraph "Recipe Directory"
        LLM_DIR["examples/configs/recipes/llm/"]
        VLM_DIR["examples/configs/recipes/vlm/"]
    end
    
    subgraph "Recipe Files (llm/)"
        GRPO_REC1["grpo-qwen2.5-math-1.5b...yaml"]
        SFT_REC1["sft-llama3.2-1b-1n8g-fsdp2tp1.v3.yaml"]
        DPO_REC1["dpo-llama3.2-1b-instruct-1n8g-fsdp2tp1.v2.yaml"]
        DIST_REC1["distillation-qwen3-32b-to-1.7b-base-1n8g-fsdp2tp1.v1.yaml"]
    end
    
    subgraph "Recipe Files (vlm/)"
        VLM_REC1["vlm_grpo-qwen2.5-vl-3b-instruct-clevr-1n8g-dtensor2tp1.v1.yaml"]
    end
    
    GRPO_BASE --> GRPO_REC1
    SFT_BASE --> SFT_REC1
    DPO_BASE --> DPO_REC1
    DIST_BASE --> DIST_REC1
    VLM_BASE --> VLM_REC1
    
    LLM_DIR --> GRPO_REC1
    LLM_DIR --> SFT_REC1
    LLM_DIR --> DPO_REC1
    LLM_DIR --> DIST_REC1
    
    VLM_DIR --> VLM_REC1
```
**Sources**: [tests/unit/test_recipes_and_test_suites.py:25-50](), [tests/unit/test_recipes_and_test_suites.py:148-155]()

### Recipe Naming Convention

Recipe files follow a strict naming pattern that encodes their configuration [tests/test_suites/README.md:16-34]():

`{algo}-{model}-{nodes}n{gpus}g-{strategy-and-params}[-modifiers][-long][.vN].yaml`

- **algo**: Algorithm name (`grpo`, `sft`, `dpo`, `rm`, `distillation`, `vlm_grpo`, `dapo`, `prorlv2`, `ppo`).
- **model**: Model identifier (e.g., `llama3.2-1b-instruct`, `qwen2.5-math-1.5b`).
- **nodes/gpus**: Cluster allocation (e.g., `1n8g` = 1 node, 8 GPUs).
- **strategy-and-params**: Parallelism or backend detail (e.g., `fsdp2tp1`, `megatron`, `dtensor2tp1`, `automodel`).
- **modifiers**: Optional flags like `sp` (sequence packing), `actckpt` (activation checkpointing), `fp8`, `lora`, `async`, `tq_simple`.
- **.vN**: Version suffix for convergence-impacting changes (e.g., `.v3`).

**Sources**: [tests/test_suites/README.md:16-43](), [tests/test_suites/nightly.txt:6-11](), [tests/unit/test_recipes_and_test_suites.py:40-50]()

---

## Test Suite Organization

Test suites are defined in `.txt` files in `tests/test_suites/` that list the relative paths to test scripts [tests/test_suites/README.md:5-12]().

### Test Suite Categories
| Suite File | Hardware Target | Purpose |
|------------|-----------------|---------|
| `nightly.txt` | H100 (8 GPUs/node) | Nightly CI validation of convergence and functionality [tests/test_suites/README.md:7]() |
| `release.txt` | H100 (8 GPUs/node) | Critical tests for release candidate validation [tests/test_suites/README.md:8]() |
| `nightly_gb200.txt` | GB200 (4 GPUs/node) | Nightly CI for Blackwell architecture [tests/test_suites/README.md:9]() |
| `performance.txt` | H100 (8 GPUs/node) | Performance and throughput benchmarks [tests/test_suites/README.md:11]() |
| `performance_gb200.txt`| GB200 (4 GPUs/node) | Performance benchmarks for Blackwell [tests/unit/test_recipes_and_test_suites.py:34-36]() |

**Sources**: [tests/test_suites/README.md:3-13](), [tests/unit/test_recipes_and_test_suites.py:29-37](), [tests/test_suites/nightly.txt:1-142]()

### Validation and Constraints
The system maintains strict synchronization between configs and tests via `test_recipes_and_test_suites.py`:
- **1:1 Mapping**: Every `.yaml` recipe must have a corresponding `.sh` test script [tests/unit/test_recipes_and_test_suites.py:208-211]().
- **No Overlap**: A test script cannot appear in multiple suites [tests/unit/test_recipes_and_test_suites.py:185-189]().
- **Completeness**: Every script in `tests/test_suites/` must be assigned to at least one suite [tests/unit/test_recipes_and_test_suites.py:192-205]().

**Sources**: [tests/unit/test_recipes_and_test_suites.py:185-211]()

---

## The Launch Tool and GPU Hour Budgeting

The `tools/launch` script is the primary utility for submitting cluster jobs and managing experiment reproducibility.

### Launch Logic and Snapshots
The launch tool performs the following steps [tools/launch:15-24]():
1.  **Config Extraction**: Reads a demarcated `# ===== BEGIN CONFIG =====` section in the `.sh` script to determine `NUM_NODES`, `GPUS_PER_NODE`, and `NUM_MINUTES` [tools/launch:34-54]().
2.  **GPU Hour Calculation**: Estimates the total compute cost before submission [tools/launch:129-131]().
3.  **Code Snapshot**: Creates a hermetic copy of the codebase in `../code_snapshots/{EXP_NAME}`. This ensures that even if the main repository is modified, the chained SLURM jobs run on the same code version [tools/launch:140-141]().
4.  **SLURM Submission**: Generates a `continue.sh` script and submits the job using `sbatch` [tools/launch:168-187]().

### Budget Enforcement
For CI purposes, the nightly suite is subject to a GPU hour budget. The system tracks budgets for both H100 and GB200 architectures. Unit tests aggregate estimated hours for all scripts in a suite and assert they stay below defined limits (e.g., 1300 hours for nightly).

**Sources**: [tools/launch:15-54](), [tools/launch:129-141](), [tests/test_suites/README.md:92-111]()

---

## Test Script Implementation

Test scripts serve as the entry point for both manual execution and automated CI.

### Configuration Flow
```mermaid
graph LR
    subgraph "Environment Setup"
        COMMON["common.env"]
    end
    
    subgraph "Test Script (.sh)"
        SH_FILE["grpo-qwen2.5-math-1.5b...sh<br/>1. Define Cluster Config<br/>2. Source common.env<br/>3. Invoke run_*.py"]
    end
    
    subgraph "Recipe (.yaml)"
        YAML_FILE["grpo-qwen2.5-math-1.5b...yaml<br/>1. Inherit from base<br/>2. Override model/params"]
    end

    SH_FILE -- "Sources" --> COMMON
    SH_FILE -- "Maps to" --> YAML_FILE
    COMMON -- "Sets" --> PYTHONPATH
    COMMON -- "Checks" --> MAX_STEPS
```
**Sources**: [tests/test_suites/llm/common.env:7-36](), [tests/test_suites/README.md:49-52]()

### Key Functions in `common.env`
- **`exit_if_max_steps_reached`**: Checks the `metrics.json` file via `jq` to see if the experiment has already completed the target `MAX_STEPS`. This prevents redundant compute usage in chained SLURM jobs [tests/test_suites/llm/common.env:12-20]().
- **Path Mapping**: Automatically derives the `CONFIG_PATH` by replacing `tests/test_suites` with `examples/configs/recipes` in the script's path [tests/test_suites/llm/common.env:32]().

**Sources**: [tests/test_suites/llm/common.env:12-36]()

---

## Performance Recipes and High-Scale Configurations

Performance recipes demonstrate the system's ability to scale to hundreds of GPUs and support advanced features like MoE, FP8, and Speculative Decoding.

### DeepSeek-V3 32-Node Recipe
This recipe configures GRPO for a high-scale DeepSeek-V3 run [examples/configs/recipes/llm/performance/grpo-deepseek-v3-32n8g.yaml:1-67]():
- **Cluster**: 32 nodes, 8 GPUs per node (256 total GPUs) [examples/configs/recipes/llm/performance/grpo-deepseek-v3-32n8g.yaml:65-66]().
- **Parallelism**: Pipeline Parallel (PP) = 16, Expert Parallel (EP) = 16 [examples/configs/recipes/llm/performance/grpo-deepseek-v3-32n8g.yaml:26-27]().
- **Speculative Decoding**: Uses `deepseek_mtp` speculative config with 1 token [examples/configs/recipes/llm/performance/grpo-deepseek-v3-32n8g.yaml:54-56]().
- **Generation**: vLLM with `tensor_parallel_size: 32` and `async_engine: true` [examples/configs/recipes/llm/performance/grpo-deepseek-v3-32n8g.yaml:48-49]().

### Qwen3-235B 16-Node Recipe
Configures a massive Qwen3 model using Megatron backend [examples/configs/recipes/llm/performance/grpo-qwen3-235b-16n8g.yaml:1-66]():
- **Parallelism**: TP=2, PP=8, CP=2, EP=16 [examples/configs/recipes/llm/performance/grpo-qwen3-235b-16n8g.yaml:28-32]().
- **Memory**: Activation checkpointing and `empty_unused_memory_level: 1` enabled [examples/configs/recipes/llm/performance/grpo-qwen3-235b-16n8g.yaml:27,33]().

**Sources**: [examples/configs/recipes/llm/performance/grpo-deepseek-v3-32n8g.yaml:1-67](), [examples/configs/recipes/llm/performance/grpo-qwen3-235b-16n8g.yaml:1-66]()

---

# Page: Weight Management

# Weight Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/sft-openmathinstruct2-train-loss.png](docs/assets/sft-openmathinstruct2-train-loss.png)
- [docs/assets/sft-openmathinstruct2-train1M-loss.png](docs/assets/sft-openmathinstruct2-train1M-loss.png)
- [docs/design-docs/checkpointing.md](docs/design-docs/checkpointing.md)
- [docs/guides/sft-openmathinstruct2.md](docs/guides/sft-openmathinstruct2.md)
- [examples/converters/convert_dcp_to_hf.py](examples/converters/convert_dcp_to_hf.py)
- [examples/converters/convert_lora_to_hf.py](examples/converters/convert_lora_to_hf.py)
- [examples/converters/convert_megatron_to_hf.py](examples/converters/convert_megatron_to_hf.py)
- [examples/prompts/math.txt](examples/prompts/math.txt)
- [nemo_rl/models/generation/constants.py](nemo_rl/models/generation/constants.py)
- [nemo_rl/weight_sync/__init__.py](nemo_rl/weight_sync/__init__.py)
- [nemo_rl/weight_sync/collective_weight_synchronizer.py](nemo_rl/weight_sync/collective_weight_synchronizer.py)
- [nemo_rl/weight_sync/factory.py](nemo_rl/weight_sync/factory.py)
- [nemo_rl/weight_sync/http_weight_synchronizer.py](nemo_rl/weight_sync/http_weight_synchronizer.py)
- [nemo_rl/weight_sync/interfaces.py](nemo_rl/weight_sync/interfaces.py)
- [nemo_rl/weight_sync/ipc_weight_synchronizer.py](nemo_rl/weight_sync/ipc_weight_synchronizer.py)
- [tests/functional/test_converter_roundtrip.py](tests/functional/test_converter_roundtrip.py)
- [tests/functional/test_converters.sh](tests/functional/test_converters.sh)
- [tests/unit/weight_sync/__init__.py](tests/unit/weight_sync/__init__.py)
- [tests/unit/weight_sync/test_weight_synchronizer.py](tests/unit/weight_sync/test_weight_synchronizer.py)

</details>



## Purpose and Scope

Weight Management in NeMo RL encompasses all mechanisms for synchronizing model weights between training and generation backends, as well as converting checkpoints between different storage formats. This system is critical for enabling the decoupled training-generation architecture where a policy is trained on one backend (DTensor or Megatron) while generation happens on a separate backend (vLLM, SGLang, or Megatron).

**Related Pages:**
- For details on updating generation backend weights from the training policy, see [Weight Synchronization (Refit)](#7.1).
- For documentation on conversion between HuggingFace, Megatron, and DCP checkpoint formats, see [Model Checkpoint Conversion](#7.2).
- For details on IPC via ZMQ and NCCL collective communication patterns, see [IPC and Collective Communication](#7.3).

**Key Responsibilities:**
1. **Weight Synchronization (Refit)**: Transferring updated weights from training policy to generation backend using specialized synchronizers [nemo_rl/weight_sync/factory.py:15-20]().
2. **Checkpoint Format Conversion**: Converting between HuggingFace, Megatron, and DCP formats using dedicated converter scripts [docs/design-docs/checkpointing.md:1-11]().
3. **Communication Protocol Management**: Handling IPC via ZMQ for colocated workers, HTTP streaming for SGLang, and NCCL for non-colocated distributed setups [nemo_rl/weight_sync/factory.py:32-40]().

---

## Weight Synchronization Architecture

Weight synchronization, also called "refit," is the process of updating the generation backend's model weights to match the training policy's current state. The `WeightSynchronizer` abstraction [nemo_rl/weight_sync/interfaces.py:29-33]() defines the lifecycle for these updates.

### System Overview Diagram

```mermaid
graph TB
    subgraph "Training Policy Side"
        TP["Policy Training Workers<br/>(DTensor/Megatron)"]
        TPW["Training Weights<br/>(BF16/FP16)"]
        PRI["prepare_refit_info()<br/>Returns state_dict metadata"]
    end
    
    subgraph "Generation Backend Side"
        GW["Generation Workers<br/>(vLLM/SGLang/Megatron)"]
        GWW["Generation Weights<br/>(May be FP8 quantized)"]
        GPRI["prepare_refit_info()<br/>Receives metadata"]
    end
    
    subgraph "WeightSynchronizer Implementations"
        IPC["IPCWeightSynchronizer<br/>ZMQ/CUDA IPC handles"]
        COLL["CollectiveWeightSynchronizer<br/>NCCL communicator"]
        HTTP["HTTPWeightSynchronizer<br/>SGLang HTTP API"]
    end
    
    subgraph "Deployment Modes"
        COLOC["Colocated Mode<br/>Training & Gen share GPUs"]
        NONCOLOC["Non-Colocated Mode<br/>Dedicated inference GPUs"]
    end
    
    TP --> TPW
    TPW --> PRI
    PRI -->|"state_dict info"| GPRI
    
    COLOC -->|"Uses"| IPC
    COLOC -->|"Uses"| HTTP
    NONCOLOC -->|"Uses"| COLL
    
    IPC -->|"stream_weights_via_ipc_zmq()"| GWW
    COLL -->|"broadcast_weights_for_collective()"| GWW
    HTTP -->|"stream_weights_via_http()"| GWW
    
    TPW -.->|"Synchronous: refit before generation"| GWW
    
    GWW --> GW
```

Sources: [nemo_rl/weight_sync/factory.py:32-58](), [nemo_rl/weight_sync/http_weight_synchronizer.py:21-27](), [tests/functional/test_converters.sh]()

### Deployment and Synchronizers

The `create_weight_synchronizer` factory selects the implementation based on backend and topology [nemo_rl/weight_sync/factory.py:32-40]():

| Mode | Generation Backend | Synchronizer Class | Protocol |
|------|-------------------|--------------------|----------|
| **Colocated** | vLLM / Megatron | `IPCWeightSynchronizer` | ZMQ + CUDA IPC [nemo_rl/weight_sync/factory.py:102-110]() |
| **Colocated** | SGLang | `HTTPWeightSynchronizer` | HTTP Streaming [nemo_rl/weight_sync/http_weight_synchronizer.py:39-44]() |
| **Non-Colocated** | vLLM / Megatron | `CollectiveWeightSynchronizer` | NCCL Collective [nemo_rl/weight_sync/factory.py:80-89]() |

The `refit_verifier.py` tool is provided to validate that weights have been correctly synchronized by comparing logprobs between training and generation backends.

---

## Checkpoint Format Conversion

NeMo RL supports three primary checkpoint formats and provides utilities for converting between them to ensure interoperability.

### Supported Formats

| Format | Description | Use Case |
|--------|-------------|----------|
| **HuggingFace** | Standard state dict with `safetensors` or `bin` [docs/design-docs/checkpointing.md:1-3]() | Interoperability and `AutoModel` compatibility |
| **Megatron** | Native Megatron-Core checkpoint with 6D parallelism [docs/design-docs/checkpointing.md:23-27]() | Large-scale training on Megatron backend |
| **DCP** | PyTorch Distributed Checkpoint (sharded) [docs/design-docs/checkpointing.md:5-7]() | Efficient sharded saving for FSDP2/DTensor training |

### Conversion Utilities

The codebase provides several standalone scripts for format translation:

*   **DCP to HF**: `convert_dcp_to_hf.py` converts sharded DCP weights to standard HuggingFace format [examples/converters/convert_dcp_to_hf.py:69-75]().
*   **Megatron to HF**: `convert_megatron_to_hf.py` exports Megatron-Core checkpoints to HuggingFace, supporting overrides for precision and model names [examples/converters/convert_megatron_to_hf.py:85-92]().
*   **LoRA Merging**: `convert_lora_to_hf.py` supports both merging adapters into a base model or exporting standalone PEFT-compatible adapters [docs/design-docs/checkpointing.md:40-48]().

For detailed usage and roundtrip validation procedures, see [Model Checkpoint Conversion](#7.2).

Sources: [docs/design-docs/checkpointing.md:1-88](), [tests/functional/test_converter_roundtrip.py:19-25]()

---

## LoRA Weight Management

When using Low-Rank Adaptation (LoRA), the system manages both base model weights and adapter weights.

### Conversion Flow for LoRA

```mermaid
graph LR
    subgraph "Megatron Storage"
        MC_BASE["Base Model Checkpoint<br/>(iter_N)"]
        MC_LORA["LoRA Adapter Checkpoint<br/>(run_config.yaml + weights)"]
    end

    subgraph "Converter: convert_lora_to_hf.py"
        BUILD["_build_megatron_model_with_lora()"]
        MERGE{"Merge?"}
        SAVE_M["Save Merged HF Model"]
        SAVE_A["Save PEFT Adapter"]
    end

    MC_BASE --> BUILD
    MC_LORA --> BUILD
    BUILD --> MERGE
    MERGE -- Yes --> SAVE_M
    MERGE -- No --> SAVE_A
```

Sources: [examples/converters/convert_lora_to_hf.py:18-22](), [examples/converters/convert_lora_to_hf.py:94-112]()

*   **Merged Mode**: Folds LoRA weights into base weights for a standalone HF model [docs/design-docs/checkpointing.md:49-52]().
*   **Adapter-only Mode**: Exports weights in HuggingFace PEFT format, useful for serving with vLLM's multi-LoRA support [docs/design-docs/checkpointing.md:63-68]().

---

## Communication Protocols

For efficient weight transfer, NeMo RL implements custom protocols for both local and distributed environments.

### IPC and Shared Memory
`IPCWeightSynchronizer` manages weight staging via a buffer whose size can be fixed via `refit_buffer_size_gb` or computed dynamically based on free GPU memory [nemo_rl/weight_sync/ipc_weight_synchronizer.py:135-144](). It uses `NRL_REFIT_BUFFER_MEMORY_RATIO` (default 0.3) to determine buffer allocation [nemo_rl/weight_sync/http_weight_synchronizer.py:113-123]().

### HTTP Streaming
For SGLang, `HTTPWeightSynchronizer` streams weights directly to the rollout engine URLs using SGLang's internal weight-update API [nemo_rl/weight_sync/http_weight_synchronizer.py:15-19]().

For details on low-level communication patterns, see [IPC and Collective Communication](#7.3).

Sources: [nemo_rl/weight_sync/ipc_weight_synchronizer.py:102-120](), [nemo_rl/weight_sync/http_weight_synchronizer.py:63-89]()

---

# Page: Weight Synchronization (Refit)

# Weight Synchronization (Refit)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo_rl/models/generation/constants.py](nemo_rl/models/generation/constants.py)
- [nemo_rl/models/generation/interfaces.py](nemo_rl/models/generation/interfaces.py)
- [nemo_rl/models/generation/vllm/utils.py](nemo_rl/models/generation/vllm/utils.py)
- [nemo_rl/models/generation/vllm/vllm_backend.py](nemo_rl/models/generation/vllm/vllm_backend.py)
- [nemo_rl/models/generation/vllm/vllm_generation.py](nemo_rl/models/generation/vllm/vllm_generation.py)
- [nemo_rl/models/generation/vllm/vllm_worker.py](nemo_rl/models/generation/vllm/vllm_worker.py)
- [nemo_rl/models/generation/vllm/vllm_worker_async.py](nemo_rl/models/generation/vllm/vllm_worker_async.py)
- [nemo_rl/weight_sync/__init__.py](nemo_rl/weight_sync/__init__.py)
- [nemo_rl/weight_sync/collective_weight_synchronizer.py](nemo_rl/weight_sync/collective_weight_synchronizer.py)
- [nemo_rl/weight_sync/factory.py](nemo_rl/weight_sync/factory.py)
- [nemo_rl/weight_sync/http_weight_synchronizer.py](nemo_rl/weight_sync/http_weight_synchronizer.py)
- [nemo_rl/weight_sync/interfaces.py](nemo_rl/weight_sync/interfaces.py)
- [nemo_rl/weight_sync/ipc_weight_synchronizer.py](nemo_rl/weight_sync/ipc_weight_synchronizer.py)
- [tests/unit/environments/test_nemo_gym_router_replay.py](tests/unit/environments/test_nemo_gym_router_replay.py)
- [tests/unit/models/generation/test_vllm_generation.py](tests/unit/models/generation/test_vllm_generation.py)
- [tests/unit/models/generation/test_vllm_utils.py](tests/unit/models/generation/test_vllm_utils.py)
- [tests/unit/weight_sync/__init__.py](tests/unit/weight_sync/__init__.py)
- [tests/unit/weight_sync/test_weight_synchronizer.py](tests/unit/weight_sync/test_weight_synchronizer.py)
- [tools/refit_verifier.py](tools/refit_verifier.py)

</details>



Weight synchronization, commonly referred to as "refit," is the mechanism by which updated policy weights from training are transferred to the generation backend. This enables the generation backend (e.g., vLLM or SGLang) to produce samples using the most recent policy for on-policy reinforcement learning algorithms like GRPO.

---

## Overview

After each training step updates the policy model's weights, those weights must be propagated to the generation backend before generating the next batch of rollouts. The refit process ensures that:

1.  **On-policy sampling**: Generated trajectories use the current policy weights.
2.  **Memory efficiency**: Weights are transferred without unnecessary copies where possible.
3.  **Performance**: Minimal overhead between training and generation phases.

The refit mechanism supports multiple deployment topologies and backends via a specialized factory:

| Deployment Mode | Backend | Communication Method | Use Case |
| :--- | :--- | :--- | :--- |
| **Colocated** | vLLM / Megatron | IPC via ZMQ | Training and generation share GPUs on the same node. |
| **Colocated** | SGLang | HTTP Streaming | SGLang-specific weight update API. |
| **Non-colocated** | vLLM / Megatron | NCCL Collective | Dedicated GPUs for generation, often on different nodes. |

Sources: [nemo_rl/weight_sync/factory.py:32-60](), [nemo_rl/weight_sync/factory.py:69-110]()

---

## Refit Architecture

The refit logic is abstracted behind the `WeightSynchronizer` interface, which defines the lifecycle for weight updates.

### Natural Language to Code Entity Mapping

The following diagram maps high-level refit concepts to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "Interface & Factory"
        WS_INT["WeightSynchronizer (Interface)"]
        WS_FAC["create_weight_synchronizer (Factory)"]
    end

    subgraph "Implementation Classes"
        IPC_WS["IPCWeightSynchronizer"]
        HTTP_WS["HTTPWeightSynchronizer"]
        COLL_WS["CollectiveWeightSynchronizer"]
    end

    subgraph "Policy/Generation Interface"
        CPP["ColocatablePolicyInterface"]
        GI["GenerationInterface"]
    end

    WS_FAC -- "returns" --> WS_INT
    WS_INT <|-- IPC_WS
    WS_INT <|-- HTTP_WS
    WS_INT <|-- COLL_WS

    IPC_WS -- "calls" --> CPP
    IPC_WS -- "calls" --> GI
```

Sources: [nemo_rl/weight_sync/interfaces.py:1-30](), [nemo_rl/weight_sync/factory.py:32-110](), [nemo_rl/weight_sync/http_weight_synchronizer.py:39-60]()

---

## Refit Workflow

### Basic Refit Pattern

The standard refit workflow is orchestrated by the training algorithm (e.g., GRPO) and consists of three phases managed by the `WeightSynchronizer`.

```mermaid
sequenceDiagram
    participant P as Policy (Training)
    participant WS as WeightSynchronizer
    participant G as Generation Backend

    Note over P, G: Phase 1: Preparation
    WS->>P: offload_before_refit()
    WS->>G: prepare_for_generation(tags=["weights"])
    
    Note over P, G: Phase 2: Synchronization
    WS->>P: stream_weights_via_ipc/http()
    P-->>G: [Weight Data Transfer]
    
    Note over P, G: Phase 3: Restoration
    WS->>P: offload_after_refit()
    WS->>G: prepare_for_generation(tags=["kv_cache"])
```

**Phase 1: Preparation**
The policy often offloads optimizer states to CPU to free GPU memory for the weight staging buffers. Backends like vLLM or SGLang allocate necessary internal buffers via `prepare_for_generation(tags=["weights"])`.

**Phase 2: Synchronization**
Weights are transferred. For `HTTPWeightSynchronizer`, this uses `stream_weights_via_http` to push weights to the SGLang server. For `IPCWeightSynchronizer`, it uses ZMQ to pass CUDA IPC handles for zero-copy access.

**Phase 3: Restoration**
The policy restores its training state (e.g., re-loading optimizer to GPU). The generation backend may rebuild its KV cache or re-quantize weights if using FP8.

Sources: [nemo_rl/weight_sync/http_weight_synchronizer.py:63-91](), [nemo_rl/weight_sync/factory.py:91-110](), [nemo_rl/models/generation/vllm/vllm_generation.py:102-135]()

---

## Deployment Modes

### Colocated Mode (IPC via ZMQ)

In colocated mode, training and generation workers reside on the same GPU. The `IPCWeightSynchronizer` manages this by using ZMQ to exchange metadata and CUDA IPC handles.

**Implementation Details**:
*   **Buffer Sizing**: The system computes a buffer size for weight staging, typically controlled by `NRL_REFIT_BUFFER_MEMORY_RATIO` (default 0.3) or a fixed `refit_buffer_size_gb`. [nemo_rl/weight_sync/http_weight_synchronizer.py:113-124]()
*   **Zero-Copy**: The generation worker maps the training worker's memory into its own address space using the IPC handle. This is handled by `rebuild_cuda_tensor_from_ipc` [nemo_rl/models/policy/utils.py:33-34]() and `packed_broadcast_consumer` [nemo_rl/utils/packed_tensor.py:29-30]().
*   **Manifest Validation**: The `_IPCWeightManifest` class [nemo_rl/models/generation/vllm/vllm_backend.py:74-117]() validates the integrity of the IPC stream against the expected state-dict manifest, ensuring all weights are transferred correctly and no unexpected keys are present.

Sources: [nemo_rl/weight_sync/http_weight_synchronizer.py:107-124](), [nemo_rl/weight_sync/factory.py:102-110](), [nemo_rl/models/generation/vllm/vllm_backend.py:74-117]()

### HTTP Weight Synchronization (SGLang)

Specifically for SGLang backends, the `HTTPWeightSynchronizer` uses HTTP streaming to update weights.

```mermaid
graph LR
    subgraph "Policy Worker"
        W_BUF["Weight Buffer"]
        S_HTTP["stream_weights_via_http"]
    end

    subgraph "SGLang Server"
        H_EP["HTTP Weight Endpoint"]
        S_WEIGHTS["SGLang Model Weights"]
    end

    S_HTTP -- "Streaming POST" --> H_EP
    H_EP -- "Update" --> S_WEIGHTS
```

Sources: [nemo_rl/weight_sync/http_weight_synchronizer.py:15-27](), [nemo_rl/weight_sync/http_weight_synchronizer.py:79-85]()

### Collective Communication

For non-colocated setups, where training and generation workers might be on different nodes or separate GPU clusters, `CollectiveWeightSynchronizer` uses NCCL collective communication. This involves setting up a process group and performing all-reduce or broadcast operations to synchronize weights. This transport is a pure data mover, meaning phase transitions (like offloading/restoring optimizer state) are handled externally by the orchestrator.

Sources: [nemo_rl/weight_sync/interfaces.py:26-29](), [nemo_rl/weight_sync/collective_weight_synchronizer.py:1-50]()

---

## Refit Verifier Tool

The utility `tools/refit_verifier.py` provides a technical validation of the refit process. It compares logprobs between a training policy (e.g., Megatron) and a generation backend (e.g., vLLM) after a refit to ensure consistency.

**Workflow in Verifier**:
1.  **Initialize**: Sets up both `Policy` and `VllmGeneration` (or `SGLangGeneration`). [tools/refit_verifier.py:149-158]()
2.  **Refit**: Calls `refit_policy_generation` [nemo_rl/algorithms/grpo.py:29]() to synchronize weights. [tools/refit_verifier.py:240]()
3.  **Validate**: Computes logprobs for the same prompt on both backends. [tools/refit_verifier.py:243-244]()
4.  **Compare**: Reports the Mean Absolute Difference (MAD) and Max Absolute Difference. [tools/refit_verifier.py:250-251]()

Sources: [tools/refit_verifier.py:14-66](), [tools/refit_verifier.py:79-91](), [tools/refit_verifier.py:159-183]()

---

## Summary of Key Classes and Functions

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `create_weight_synchronizer` | Factory to select IPC, HTTP, or Collective sync. | [nemo_rl/weight_sync/factory.py:32-58]() |
| `IPCWeightSynchronizer` | Manages zero-copy weight sync via ZMQ and IPC handles. | [nemo_rl/weight_sync/ipc_weight_synchronizer.py:1-50]() |
| `HTTPWeightSynchronizer` | Streams weights to SGLang via HTTP endpoints. | [nemo_rl/weight_sync/http_weight_synchronizer.py:39-60]() |
| `CollectiveWeightSynchronizer` | Uses NCCL for weight synchronization across non-colocated workers. | [nemo_rl/weight_sync/collective_weight_synchronizer.py:1-50]() |
| `refit_policy_generation` | High-level utility for executing a refit operation. | [nemo_rl/algorithms/grpo.py:29-29]() |
| `VllmConfig` | Configuration for vLLM including refit port ranges. | [nemo_rl/models/generation/vllm/config.py:20-59]() |
| `_IPCWeightManifest` | Validates IPC stream against expected state-dict manifest. | [nemo_rl/models/generation/vllm/vllm_backend.py:74-117]() |

Sources: [nemo_rl/weight_sync/factory.py:1-110](), [nemo_rl/weight_sync/http_weight_synchronizer.py:1-100](), [tools/refit_verifier.py:1-150](), [nemo_rl/models/generation/vllm/vllm_backend.py:74-117]()

---

# Page: Model Checkpoint Conversion

# Model Checkpoint Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/sft-openmathinstruct2-train-loss.png](docs/assets/sft-openmathinstruct2-train-loss.png)
- [docs/assets/sft-openmathinstruct2-train1M-loss.png](docs/assets/sft-openmathinstruct2-train1M-loss.png)
- [docs/design-docs/checkpointing.md](docs/design-docs/checkpointing.md)
- [docs/guides/sft-openmathinstruct2.md](docs/guides/sft-openmathinstruct2.md)
- [examples/converters/convert_dcp_to_hf.py](examples/converters/convert_dcp_to_hf.py)
- [examples/converters/convert_lora_to_hf.py](examples/converters/convert_lora_to_hf.py)
- [examples/converters/convert_megatron_to_hf.py](examples/converters/convert_megatron_to_hf.py)
- [examples/prompts/math.txt](examples/prompts/math.txt)
- [nemo_rl/algorithms/distillation.py](nemo_rl/algorithms/distillation.py)
- [nemo_rl/algorithms/dpo.py](nemo_rl/algorithms/dpo.py)
- [nemo_rl/algorithms/rm.py](nemo_rl/algorithms/rm.py)
- [nemo_rl/algorithms/sft.py](nemo_rl/algorithms/sft.py)
- [nemo_rl/utils/checkpoint.py](nemo_rl/utils/checkpoint.py)
- [tests/functional/test_converter_roundtrip.py](tests/functional/test_converter_roundtrip.py)
- [tests/functional/test_converters.sh](tests/functional/test_converters.sh)
- [tests/unit/algorithms/test_distillation.py](tests/unit/algorithms/test_distillation.py)
- [tests/unit/algorithms/test_dpo.py](tests/unit/algorithms/test_dpo.py)
- [tests/unit/algorithms/test_rm.py](tests/unit/algorithms/test_rm.py)
- [tests/unit/algorithms/test_sft.py](tests/unit/algorithms/test_sft.py)
- [tests/unit/utils/test_checkpoint.py](tests/unit/utils/test_checkpoint.py)

</details>



This page documents the checkpoint conversion system in NeMo RL, which enables bidirectional conversion between HuggingFace, Megatron, and PyTorch Distributed Checkpoint (DCP) formats. The conversion infrastructure is critical for enabling model training with different backends while maintaining compatibility with the broader ecosystem.

For information about runtime weight synchronization between training and generation workers, see [Weight Synchronization (Refit)](#7.1). For details on checkpoint saving and management during training, see [Checkpointing System](#8.3).

## Checkpoint Format Overview

NeMo RL supports three checkpoint formats, each serving different use cases:

| Format | Backend | Use Case | Structure |
|--------|---------|----------|-----------|
| **HuggingFace** | DTensor, vLLM, SGLang | Community models, inference | Single directory with `pytorch_model.bin` or sharded `.safetensors` files |
| **Megatron** | Megatron-LM | Large-scale training with 6D parallelism | Hierarchical directory structure with iteration folders (`iter_0000000/`) |
| **DCP (Distributed Checkpoint)** | DTensor | PyTorch-native checkpointing | Distributed checkpoint format with `.distcp` metadata |

The conversion system enables the following workflows:

Title: Checkpoint Conversion Data Flow
```mermaid
graph TB
    HF["HuggingFace Format<br/>(pytorch_model.bin, .safetensors)"]
    MEG["Megatron Format<br/>(iter_XXXXXXX/)"]
    DCP["DCP Format<br/>(.distcp metadata)"]
    
    HF -->|"import_model_from_hf_name()"| MEG
    MEG -->|"export_model_from_megatron()"| HF
    HF -->|"Policy.save_checkpoint()"| DCP
    DCP -->|"convert_dcp_to_hf()"| HF
    
    HF -->|"AutoBridge.from_hf_pretrained()"| BRIDGE["Megatron Bridge"]
    BRIDGE -->|"to_megatron_provider()"| MEG
    BRIDGE -->|"save_hf_pretrained()"| HF
```

Sources: [tests/functional/test_converter_roundtrip.py:1-25](), [docs/design-docs/checkpointing.md:1-11]()

## Megatron Bridge and AutoBridge

The Megatron Bridge is the core abstraction that enables conversion between HuggingFace and Megatron formats. It handles the complex mapping of model architectures and weight layouts.

### AutoBridge Class

`AutoBridge` automatically detects the model architecture and creates the appropriate bridge implementation.

Title: AutoBridge Implementation Logic
```mermaid
graph LR
    HF["HuggingFace Model<br/>(model_name or path)"]
    AUTO["AutoBridge.from_hf_pretrained()"]
    BRIDGE["Bridge Instance<br/>(LlamaHFToMCoreBridge, etc.)"]
    PROVIDER["ModelProvider<br/>(Megatron model factory)"]
    
    HF --> AUTO
    AUTO --> BRIDGE
    BRIDGE -->|"to_megatron_provider()"| PROVIDER
    BRIDGE -->|"save_hf_pretrained()"| HF
    BRIDGE -->|"save_megatron_model()"| MEG["Megatron Checkpoint"]
    BRIDGE -->|"load_megatron_model()"| MEG
```

The bridge handles:
- **Architecture Detection**: Identifies model type from HuggingFace config.
- **Weight Mapping**: Translates parameter names between HuggingFace and Megatron conventions.
- **Parallelism Configuration**: Manages tensor parallelism (TP), pipeline parallelism (PP), and expert parallelism (EP) settings.
- **Dtype Management**: Handles precision conversion (BF16, FP16, FP32).

Sources: [examples/converters/convert_megatron_to_hf.py:15-19](), [tests/functional/test_converter_roundtrip.py:41-44]()

## HuggingFace to Megatron Conversion

### Function: `import_model_from_hf_name()`

This function converts HuggingFace models to Megatron format for training with the Megatron backend.

Title: HF to Megatron Conversion Logic
```mermaid
graph TB
    INPUT["Input Parameters"]
    INPUT -->|"hf_model_name"| LOAD["AutoBridge.from_hf_pretrained()"]
    INPUT -->|"megatron_config (optional)"| PARALLEL["Configure Parallelism"]
    
    LOAD --> BRIDGE["Bridge Instance"]
    BRIDGE -->|"to_megatron_provider(load_weights=True)"| PROVIDER["ModelProvider"]
    
    PROVIDER --> PARALLEL
    PARALLEL -->|"TP, PP, CP, EP, SP settings"| INIT["Initialize Parallelism"]
    
    INIT -->|"parallel_state.model_parallel_is_initialized()"| CHECK{Initialized?}
    CHECK -->|No| INITMP["model_provider.initialize_model_parallel()"]
    CHECK -->|Yes| SEED["model_parallel_cuda_manual_seed()"]
    
    INITMP --> DISTMODEL["provide_distributed_model()"]
    SEED --> DISTMODEL
    
    DISTMODEL --> CONFIG["Reset Config Parallelism"]
    CONFIG --> SAVE["bridge.save_megatron_model()"]
    SAVE --> OUTPUT["Megatron Checkpoint<br/>(output_path/iter_0000000/)"]
```

**Key Steps:**
1. **Load HuggingFace Model**: Uses `AutoBridge` to resolve the architecture.
2. **Configure Parallelism**: Overrides settings like TP, PP, and CP based on the provided `megatron_cfg`.
3. **Initialize Parallel State**: Sets up the distributed environment for sharding the weights.
4. **Save Checkpoint**: Writes the Megatron-format files into an iteration folder (e.g., `iter_0000000`).

Sources: [tests/functional/test_converter_roundtrip.py:41-44](), [nemo_rl/utils/checkpoint.py:37-65]()

## Megatron to HuggingFace Conversion

### Script: `convert_megatron_to_hf.py`

This script converts Megatron checkpoints back to HuggingFace format. It is particularly useful for exporting models after large-scale RL training.

**Usage:**
```sh
uv run --extra mcore python examples/converters/convert_megatron_to_hf.py \
  --config <path_to_ckpt>/config.yaml \
  --hf-model-name <repo>/model_name \
  --megatron-ckpt-path <path_to_ckpt>/policy/weights/iter_xxxxx \
  --hf-ckpt-path <path_to_save_hf_ckpt>
```

**Implementation Details:**
- Uses `export_model_from_megatron` internally [examples/converters/convert_megatron_to_hf.py:19-19]().
- Resolves the model name and tokenizer from the training `config.yaml`.
- Supports overriding the model name for specific architectures like GPT-OSS whose base checkpoint precision differs from supported export precision [docs/design-docs/checkpointing.md:25-28]().

Sources: [examples/converters/convert_megatron_to_hf.py:22-27](), [docs/design-docs/checkpointing.md:23-38]()

## DCP to HuggingFace Conversion

### Function: `convert_dcp_to_hf()`

The DTensor backend saves checkpoints using PyTorch Distributed Checkpoint (DCP). This utility converts them to standard HuggingFace format.

**Key Components:**
- **`ModelState`**: A `Stateful` wrapper that manages FSDP/DTensor FQN mapping and CPU offloading.
- **`OptimizerState`**: Manages the distributed state of the optimizer and scheduler.

**Script Usage:**
```sh
uv run examples/converters/convert_dcp_to_hf.py \
  --config=<YAML CONFIG USED DURING TRAINING> \
  --dcp-ckpt-path=<PATH TO DIST CHECKPOINT TO CONVERT> \
  --hf-ckpt-path=<WHERE TO SAVE HF CHECKPOINT>
```

**Data Flow:**
1. Loads the DCP metadata from the specified path.
2. Maps the sharded tensors to the HuggingFace state dict format using `convert_dcp_to_hf` [tests/functional/test_converter_roundtrip.py:46-46]().
3. Saves the model using the HuggingFace `save_pretrained` API.

Sources: [docs/design-docs/checkpointing.md:7-11](), [tests/functional/test_converter_roundtrip.py:46-46]()

## LoRA Weight Merging

### Script: `convert_lora_to_hf.py`

When training with LoRA on the Megatron backend, the resulting checkpoint contains only the adapter weights. The `convert_lora_to_hf.py` script supports two export modes:

1.  **Merged**: Fold the LoRA adapter into the base model and export a single standalone HuggingFace checkpoint [docs/design-docs/checkpointing.md:44-44]().
2.  **Adapter-only**: Export only the LoRA adapter weights in HuggingFace PEFT format, keeping the base model separate [docs/design-docs/checkpointing.md:45-45]().

**Example (Merged):**
```sh
uv run --extra mcore python examples/converters/convert_lora_to_hf.py \
    --base-ckpt <path_to_base_megatron_checkpoint>/iter_0000000 \
    --adapter-ckpt <path_to_lora_adapter_checkpoint>/iter_0000000 \
    --hf-model-name <huggingface_model_name> \
    --hf-ckpt-path <output_path_for_merged_hf_model>
```

**Example (Adapter-only):**
```sh
uv run --extra mcore python examples/converters/convert_lora_to_hf.py \
    --base-ckpt <path_to_base_megatron_checkpoint>/iter_0000000 \
    --adapter-only \
    --adapter-ckpt <path_to_lora_adapter_checkpoint>/iter_0000000 \
    --hf-model-name <huggingface_model_name> \
    --hf-ckpt-path <output_path_for_hf_adapter>
```

Sources: [docs/design-docs/checkpointing.md:40-79](), [tests/functional/test_converter_roundtrip.py:48-57]()

## Roundtrip Validation

To ensure conversion integrity, NeMo RL uses functional tests that perform a full roundtrip between formats.

Title: Roundtrip Validation Flow
```mermaid
graph TB
    ORIG["Original HuggingFace Model<br/>(Qwen/Qwen2-0.5B)"]
    
    ORIG --> DCP["DCP Checkpoint<br/>(via DTensor)"]
    ORIG --> MEG["Megatron Checkpoint<br/>(via Bridge)"]
    
    DCP --> HF_DCP["convert_dcp_to_hf()"]
    MEG --> HF_MEG["export_model_from_megatron()"]
    
    HF_DCP --> COMPARE["assert_state_dicts_equal()"]
    HF_MEG --> COMPARE
    ORIG --> COMPARE
```

### Validation Logic
The system validates equality using:
- **`assert_state_dicts_equal`**: Checks that keys match exactly and tensor values are within a tolerance of `1e-5` [tests/functional/test_converter_roundtrip.py:163-194]().
- **State Dict Extraction**: Tensors are detached and moved to CPU for comparison [tests/functional/test_converter_roundtrip.py:151-160]().

Sources: [tests/functional/test_converter_roundtrip.py:16-25](), [tests/functional/test_converter_roundtrip.py:163-199]()

## Implementation Summary Table

| Script/Function | Source File | Key Dependency |
|-----------------|-------------|----------------|
| `convert_dcp_to_hf` | `nemo_rl/utils/native_checkpoint.py` | PyTorch DCP |
| `convert_megatron_to_hf.py` | `examples/converters/convert_megatron_to_hf.py` | Megatron-Bridge |
| `convert_lora_to_hf.py` | `examples/converters/convert_lora_to_hf.py` | Megatron-Core |
| `import_model_from_hf_name` | `nemo_rl/models/megatron/community_import.py` | Megatron-Bridge |
| `merge_lora_to_hf` | `examples/converters/convert_lora_to_hf.py` | Megatron-Core |

Sources: [examples/converters/convert_megatron_to_hf.py:1-20](), [docs/design-docs/checkpointing.md:23-44](), [tests/functional/test_converter_roundtrip.py:48-57]()

---

# Page: IPC and Collective Communication

# IPC and Collective Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo_rl/algorithms/loss/utils.py](nemo_rl/algorithms/loss/utils.py)
- [nemo_rl/algorithms/loss/wrapper.py](nemo_rl/algorithms/loss/wrapper.py)
- [nemo_rl/distributed/model_utils.py](nemo_rl/distributed/model_utils.py)
- [nemo_rl/models/generation/constants.py](nemo_rl/models/generation/constants.py)
- [nemo_rl/models/megatron/common.py](nemo_rl/models/megatron/common.py)
- [nemo_rl/models/megatron/data.py](nemo_rl/models/megatron/data.py)
- [nemo_rl/models/megatron/setup.py](nemo_rl/models/megatron/setup.py)
- [nemo_rl/models/megatron/train.py](nemo_rl/models/megatron/train.py)
- [nemo_rl/models/policy/__init__.py](nemo_rl/models/policy/__init__.py)
- [nemo_rl/models/policy/interfaces.py](nemo_rl/models/policy/interfaces.py)
- [nemo_rl/models/policy/lm_policy.py](nemo_rl/models/policy/lm_policy.py)
- [nemo_rl/models/policy/workers/megatron_policy_worker.py](nemo_rl/models/policy/workers/megatron_policy_worker.py)
- [nemo_rl/weight_sync/__init__.py](nemo_rl/weight_sync/__init__.py)
- [nemo_rl/weight_sync/collective_weight_synchronizer.py](nemo_rl/weight_sync/collective_weight_synchronizer.py)
- [nemo_rl/weight_sync/factory.py](nemo_rl/weight_sync/factory.py)
- [nemo_rl/weight_sync/http_weight_synchronizer.py](nemo_rl/weight_sync/http_weight_synchronizer.py)
- [nemo_rl/weight_sync/interfaces.py](nemo_rl/weight_sync/interfaces.py)
- [nemo_rl/weight_sync/ipc_weight_synchronizer.py](nemo_rl/weight_sync/ipc_weight_synchronizer.py)
- [tests/test_suites/nightly.txt](tests/test_suites/nightly.txt)
- [tests/unit/algorithms/test_sequence_packing_fusion.py](tests/unit/algorithms/test_sequence_packing_fusion.py)
- [tests/unit/algorithms/test_sequence_packing_gradients.py](tests/unit/algorithms/test_sequence_packing_gradients.py)
- [tests/unit/distributed/test_distributed_logprob.py](tests/unit/distributed/test_distributed_logprob.py)
- [tests/unit/distributed/test_model_utils.py](tests/unit/distributed/test_model_utils.py)
- [tests/unit/models/megatron/test_megatron_data.py](tests/unit/models/megatron/test_megatron_data.py)
- [tests/unit/models/megatron/test_megatron_setup.py](tests/unit/models/megatron/test_megatron_setup.py)
- [tests/unit/models/megatron/test_mtp_metrics.py](tests/unit/models/megatron/test_mtp_metrics.py)
- [tests/unit/models/policy/test_megatron_worker.py](tests/unit/models/policy/test_megatron_worker.py)
- [tests/unit/test_recipes_and_test_suites.py](tests/unit/test_recipes_and_test_suites.py)
- [tests/unit/weight_sync/__init__.py](tests/unit/weight_sync/__init__.py)
- [tests/unit/weight_sync/test_weight_synchronizer.py](tests/unit/weight_sync/test_weight_synchronizer.py)

</details>



## Purpose and Scope

This page documents the communication mechanisms used to synchronize model weights between training and generation workers and the distributed primitives for computing log probabilities. NeMo RL supports two primary synchronization protocols:

1.  **IPC (Inter-Process Communication) via ZMQ**: Optimized for colocated workers sharing GPUs on the same node.
2.  **Collective Communication via NCCL**: Designed for non-colocated setups where generation occurs on dedicated nodes/GPUs.

It also details the `DistributedLogprob` mechanism, which is essential for computing RL objectives (like GRPO and PPO) across Tensor Parallel (TP) and Context Parallel (CP) process groups.

---

## Weight Synchronization Mechanisms

The choice of communication backend is determined by the `colocated` configuration. Weight synchronization (often referred to as "refit") ensures the generation backend (vLLM, SGLang, or Megatron) uses the latest weights from the training policy.

### Communication Strategy Selection

The system selects the appropriate `WeightSynchronizer` implementation based on the worker layout.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Refit Request"]
        B["Colocated?"]
        C["Local Node Sync"]
        D["Remote Node Sync"]
    end

    subgraph "Code Entity Space"
        A --> SYNC_FACTORY["WeightSynchronizerFactory<br/>(nemo_rl/weight_sync/factory.py)"]
        SYNC_FACTORY --> B
        B -- "Yes" --> IPC_SYNC["IpcWeightSynchronizer<br/>(nemo_rl/weight_sync/ipc_weight_synchronizer.py)"]
        B -- "No" --> COLL_SYNC["CollectiveWeightSynchronizer<br/>(nemo_rl/weight_sync/collective_weight_synchronizer.py)"]
        IPC_SYNC --> C
        COLL_SYNC --> D
        HTTP_SYNC["HttpWeightSynchronizer<br/>(nemo_rl/weight_sync/http_weight_synchronizer.py)"]
    end
```
Sources: [nemo_rl/weight_sync/factory.py:1-40](), [nemo_rl/weight_sync/ipc_weight_synchronizer.py:1-30](), [nemo_rl/weight_sync/collective_weight_synchronizer.py:1-30]().

### IPC via ZMQ (Colocated Mode)
In colocated mode, training and generation processes reside on the same GPU. The `IpcWeightSynchronizer` uses ZMQ to exchange CUDA IPC handles, allowing the generation process to map the trainer's GPU memory directly without copies [nemo_rl/weight_sync/ipc_weight_synchronizer.py:1-50]().

### Collective Communication (Non-Colocated Mode)
When workers are distributed across different nodes, `CollectiveWeightSynchronizer` utilizes NCCL `broadcast` operations.
*   **Producer**: The training worker (rank 0 of the TP group) packs parameters into a contiguous buffer [nemo_rl/models/megatron/common.py:35-50]().
*   **Consumer**: Generation workers receive the broadcasted data and update their local state dicts [nemo_rl/models/megatron/common.py:91-121]().

---

## Distributed Logprob Computation

Large-scale RL requires computing log probabilities for sequences sharded across multiple GPUs. This involves coordinating across Tensor Parallel (TP) and Context Parallel (CP) groups.

### DistributedLogprob Implementation
The `DistributedLogprob` class is a custom `torch.autograd.Function` that performs a stable distributed log-softmax [nemo_rl/distributed/model_utils.py:120-122]().

**Implementation Logic:**
1.  **Local Masking**: Each TP rank identifies if the target tokens fall within its vocabulary shard [nemo_rl/distributed/model_utils.py:137-140]().
2.  **Distributed Max/Sum**: `_compute_distributed_log_softmax` uses `all_reduce` with `ReduceOp.MAX` and `ReduceOp.SUM` across the TP group to normalize logits globally [nemo_rl/distributed/model_utils.py:70-79]().
3.  **Gathering Results**: The specific logprobs for target tokens are gathered locally and then summed across the TP group via `all_reduce` [nemo_rl/distributed/model_utils.py:152-157]().

### Data Flow for Distributed Logprobs

```mermaid
graph LR
    subgraph "Code Entities"
        FWD["DistributedLogprob.forward<br/>(nemo_rl/distributed/model_utils.py)"]
        LOG_SOFT["_compute_distributed_log_softmax<br/>(nemo_rl/distributed/model_utils.py)"]
        CP_UTILS["allgather_cp_sharded_tensor<br/>(nemo_rl/distributed/model_utils.py)"]
    end

    subgraph "Distributed Operations"
        TP_MAX["TP All-Reduce (MAX)"]
        TP_SUM["TP All-Reduce (SUM)"]
        CP_GATHER["CP All-Gather"]
    end

    FWD --> LOG_SOFT
    LOG_SOFT --> TP_MAX
    LOG_SOFT --> TP_SUM
    FWD --> CP_UTILS
    CP_UTILS --> CP_GATHER
```
Sources: [nemo_rl/distributed/model_utils.py:70-79](), [nemo_rl/distributed/model_utils.py:120-166](), [nemo_rl/distributed/model_utils.py:200-215]().

---

## Sequence Packing and Loss Communication

NeMo RL optimizes throughput by packing multiple sequences into a single batch. This requires the communication of metadata (like cumulative sequence lengths) to ensure correct loss calculation.

### SequencePackingLossWrapper
The `SequencePackingLossWrapper` acts as a decorator for loss functions. It unpacks the `BatchedDataDict` based on `cu_seqlens` before passing individual sequences to the core loss logic [nemo_rl/algorithms/loss/wrapper.py:28-54]().

**Key Functions:**
*   `prepare_packed_loss_input`: Extracts logits/logprobs specifically for the non-padded tokens in a packed batch [nemo_rl/algorithms/loss/utils.py:65-80]().
*   `SequencePackingFusionLossWrapper`: An optimized version for fused kernels (e.g., fused cross-entropy) that accepts packed tensors directly [nemo_rl/algorithms/loss/wrapper.py:169-180]().

Sources: [nemo_rl/algorithms/loss/wrapper.py:28-180](), [nemo_rl/algorithms/loss/utils.py:65-80]().

---

## Implementation Details: Ray Worker Groups

Communication is orchestrated by the `RayWorkerGroup`, which manages the lifecycle of Ray actors and handles the sharding of `BatchedDataDict` across workers [nemo_rl/distributed/worker_groups.py:186-216]().

### Data Distribution Pattern
1.  **Master Process**: Holds the global `BatchedDataDict`.
2.  **Sharding**: The `RayWorkerGroup` shards the data based on the number of workers [nemo_rl/distributed/worker_groups.py:400-420]().
3.  **Remote Execution**: Workers receive their shards and perform local computation (forward/backward) [nemo_rl/distributed/worker_groups.py:440-460]().

### Metadata Broadcasting
The `broadcast_tensor` utility is used within Megatron backends to sync metadata (shapes/dtypes) before performing heavy NCCL operations [nemo_rl/models/megatron/common.py:35-60](). It uses `dist.broadcast_object_list` for the initial metadata handshake [nemo_rl/models/megatron/common.py:80-85]().

Sources: [nemo_rl/distributed/worker_groups.py:186-460](), [nemo_rl/models/megatron/common.py:35-121]().

---

## Environment Configuration

| Variable | Default | Description |
| :--- | :--- | :--- |
| `NRL_FORCE_REBUILD_VENVS` | `false` | If true, recreates the virtual environments for Ray workers [nemo_rl/utils/venvs.py:174-174](). |
| `NEMO_RL_VENV_DIR` | `venvs/` | Directory where worker-specific venvs are stored [nemo_rl/utils/venvs.py:61-63](). |
| `NRL_VIRTUAL_CLUSTER_MAX_RETRIES` | `6` | Max retries for Ray placement group allocation [nemo_rl/distributed/virtual_cluster.py:75-95](). |

Sources: [nemo_rl/utils/venvs.py:61-174](), [nemo_rl/distributed/virtual_cluster.py:75-95]().

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/quantization-aware-rl.md](docs/guides/quantization-aware-rl.md)
- [examples/modelopt/quant_configs/kv_cache_fp8.yaml](examples/modelopt/quant_configs/kv_cache_fp8.yaml)
- [examples/modelopt/quant_configs/kv_cache_nvfp4.yaml](examples/modelopt/quant_configs/kv_cache_nvfp4.yaml)
- [nemo_rl/modelopt/models/generation/vllm_quant_backend.py](nemo_rl/modelopt/models/generation/vllm_quant_backend.py)
- [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py](nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py)
- [nemo_rl/models/megatron/draft/eagle.py](nemo_rl/models/megatron/draft/eagle.py)
- [nemo_rl/models/megatron/draft/hidden_capture.py](nemo_rl/models/megatron/draft/hidden_capture.py)
- [nemo_rl/models/megatron/draft/utils.py](nemo_rl/models/megatron/draft/utils.py)
- [nemo_rl/utils/flops_formulas.py](nemo_rl/utils/flops_formulas.py)
- [nemo_rl/utils/flops_tracker.py](nemo_rl/utils/flops_tracker.py)
- [nemo_rl/utils/packed_tensor.py](nemo_rl/utils/packed_tensor.py)
- [tests/test_suites/disabled.txt](tests/test_suites/disabled.txt)
- [tests/unit/L0_Unit_Tests_Vllm_3.sh](tests/unit/L0_Unit_Tests_Vllm_3.sh)
- [tests/unit/models/generation/test_vllm_modelopt_real_quant_config.py](tests/unit/models/generation/test_vllm_modelopt_real_quant_config.py)
- [tests/unit/models/generation/test_vllm_quant_backend.py](tests/unit/models/generation/test_vllm_quant_backend.py)
- [tests/unit/models/generation/test_vllm_spec_decode_clamp.py](tests/unit/models/generation/test_vllm_spec_decode_clamp.py)
- [tests/unit/models/megatron/test_draft_grad_norm_group.py](tests/unit/models/megatron/test_draft_grad_norm_group.py)
- [tests/unit/models/megatron/test_eagle_qkv_layout.py](tests/unit/models/megatron/test_eagle_qkv_layout.py)
- [tests/unit/utils/test_flops_counter.py](tests/unit/utils/test_flops_counter.py)
- [tests/unit/utils/test_flops_tracker.py](tests/unit/utils/test_flops_tracker.py)
- [tests/unit/utils/test_packed_tensor.py](tests/unit/utils/test_packed_tensor.py)

</details>



This page introduces advanced features for optimizing performance, memory efficiency, and scalability in NeMo RL. These features enable training large models efficiently across distributed hardware while managing memory constraints and computational resources.

**Scope**: This document provides an architectural overview of advanced optimization features. For detailed implementation guides, refer to the child pages:
- [Parallelization Strategies](#8.1) — Tensor, pipeline, context, sequence, and data parallelism with layout configuration and FSDP2 parallel plan fallback priority.
- [Dynamic Batching and Sequence Packing](#8.2) — Document dynamic batching for load balancing and sequence packing for memory efficiency.
- [Checkpointing System](#8.3) — Explain checkpoint management including DCP format, SaveState, top-k retention, and resumption logic.
- [Precision and FP8 Training](#8.4) — Cover BF16/FP16 training, FP8 quantization for vLLM, and mixed precision strategies.
- [Logging and Monitoring](#8.5) — Document Logger interface, metrics tracking, FLOPs tracker, and Ray dashboard usage.
- [Speculative Decoding and Advanced Optimizations](#8.6) — Cover Eagle3 speculative decoding and Muon optimizer for Megatron backend.
- [Quantization-Aware RL and ModelOpt](#8.7) — Document QARL integration with NVIDIA ModelOpt, fake quantization, and NVFP4 weight quantization.
- [Data Plane and TransferQueue](#8.8) — Document the data plane abstraction layer (`DataPlaneClient`), `TransferQueue` (TQ) backend, and `Mooncake` transfer engine.
- [Single Controller Architecture](#8.9) — Document the `SingleController` asyncio orchestrator for the RL training loop, its rollout and train pumps, staleness sampler, and how it coordinates generation and training actors via lightweight RPCs without moving bulk tensors through the driver.

## Overview

NeMo RL implements multiple optimization strategies to enable efficient training at scale:

| Feature | Purpose | Backend Support |
|---------|---------|-----------------|
| **Data Parallelism (DP)** | Replicate model across devices, shard data | DTensor, Megatron |
| **Tensor Parallelism (TP)** | Shard model weights across devices | DTensor, Megatron |
| **Pipeline Parallelism (PP)** | Split model layers across devices | Megatron only |
| **Context Parallelism (CP)** | Shard sequence dimension for long contexts | DTensor, Megatron |
| **Sequence Parallelism (SP)** | Shard activations along sequence | DTensor, Megatron |
| **Expert Parallelism (EP)** | Shard MoE experts across devices | Megatron, DTensor v2 |
| **Sequence Packing** | Pack multiple sequences into fixed-length batches | Both backends |
| **Dynamic Batching** | Handle variable-length sequences efficiently | Both backends |
| **FP8 Training** | Reduced precision for faster training | Megatron (TransformerEngine) |
| **Quantization-Aware RL** | Train with quantization effects (NVFP4/INT8) | ModelOpt Integration |

**Sources**: [nemo_rl/models/policy/lm_policy.py:87-162](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:139-164](), [nemo_rl/models/policy/__init__.py:112-136]()

## Architecture Integration

The following diagram bridges the high-level configuration space to the internal code entities responsible for advanced optimizations.

### Natural Language to Code Entity Mapping
```mermaid
graph TB
    subgraph "Configuration Space"
        PolicyCfg["PolicyConfig<br/>(nemo_rl/models/policy/__init__.py)"]
        DTensorCfg["DTensorConfig<br/>(nemo_rl/models/policy/__init__.py)"]
        MegatronCfg["MegatronConfig<br/>(nemo_rl/models/policy/__init__.py)"]
        DataPlaneCfg["DataPlaneConfig<br/>(nemo_rl/data_plane/interfaces.py)"]
        QuantCfg["QuantizationConfig<br/>(nemo_rl/modelopt/utils.py)"]
    end
    
    subgraph "Parallelism Entities"
        FSDP2["FullyShardedDataParallel<br/>(megatron.core.distributed.fsdp)"]
        TPStyle["NamedSharding<br/>(nemo_rl.distributed.named_sharding)"]
        CPCtx["ContextParallelRank<br/>(parallel_state)"]
        EPGroup["ExpertParallelGroup<br/>(parallel_state)"]
    end
    
    subgraph "Optimization Entities"
        SeqPack["SequencePackingConfig<br/>(nemo_rl/models/policy/__init__.py)"]
        TQBackend["TransferQueue<br/>(nemo_rl/data_plane/backend)"]
        QARLWorker["MegatronQuantPolicyWorker<br/>(nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py)"]
        VLLMQABackend["VllmQuantBackend<br/>(nemo_rl/modelopt/models/generation/vllm_quant_backend.py)"]
    end

    PolicyCfg --> DTensorCfg
    PolicyCfg --> MegatronCfg
    PolicyCfg --> DataPlaneCfg
    PolicyCfg --> QuantCfg
    
    DTensorCfg --> FSDP2
    DTensorCfg --> TPStyle
    DTensorCfg --> EPGroup
    
    MegatronCfg --> CPCtx
    MegatronCfg --> EPGroup
    MegatronCfg --> QARLWorker
    
    QuantCfg --> QARLWorker
    QuantCfg --> VLLMQABackend
    
    DataPlaneCfg --> TQBackend
    PolicyCfg --> SeqPack
```

**Sources**: [nemo_rl/models/policy/__init__.py:112-149](), [nemo_rl/models/policy/lm_policy.py:27-35](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:35-50](), [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py:149-150](), [nemo_rl/modelopt/models/generation/vllm_quant_backend.py:31-36]()

## Backend-Specific Features

NeMo RL supports two primary training backends, each with distinct advanced optimization capabilities.

```mermaid
graph LR
    subgraph "DTensor Backend"
        DTWorker["DTensorPolicyWorkerV2"]
        Parallelize["_parallelize_model"]
        CustomPlan["custom_parallel_plan"]
        DeepEP["enable_deepep"]
    end
    
    subgraph "Megatron Backend"
        MegaWorker["MegatronPolicyWorkerImpl"]
        TE["TransformerEngine"]
        Eagle["Eagle3 Speculative<br/>(nemo_rl/models/megatron/draft/eagle.py)"]
        RouterReplay["router_replay_enabled"]
        MuonOpt["MuonOptimizer"]
    end
    
    subgraph "Shared Optimizations"
        Checkpointer["CheckpointManager"]
        Timer["Timer"]
        Flops["FLOPTracker<br/>(nemo_rl/utils/flops_tracker.py)"]
        DataPlane["DataPlaneClient"]
        PackedBroadcast["packed_broadcast_producer<br/>(nemo_rl/utils/packed_tensor.py)"]
    end

    DTWorker --> Parallelize
    DTWorker --> CustomPlan
    DTWorker --> DeepEP
    
    MegaWorker --> TE
    MegaWorker --> Eagle
    MegaWorker --> RouterReplay
    MegaWorker --> MuonOpt
    
    DTWorker --> DataPlane
    MegaWorker --> DataPlane
    DataPlane --> Checkpointer
    MegaWorker --> PackedBroadcast
```

**Key Differences**:
- **DTensor**: Leverages PyTorch FSDP2 and `DeviceMesh` for flexible sharding. It supports custom parallel plans and LoRA via `lora_cfg`. Version 2 (`_v2: true`) adds support for `dp_replicate_size` (HSDP) and `expert_parallel_size` [nemo_rl/models/policy/lm_policy.py:131-157](), [nemo_rl/models/policy/__init__.py:112-136]().
- **Megatron**: Optimized for massive scale with 6D parallelism and native `TransformerEngine` integration for FP8 training. It supports `router_replay` for MoE models and speculative decoding via Eagle3 [nemo_rl/models/policy/lm_policy.py:90-114](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:100-118](). The `MuonOptimizer` is also available for advanced optimization in the Megatron backend.
- **Packed Broadcast**: The `packed_broadcast_producer` and `packed_broadcast_consumer` functions in `nemo_rl/utils/packed_tensor.py` are used for efficient weight transfer, especially for real-quantization rollouts, by packing multiple tensors into a single large tensor for collective communication [nemo_rl/utils/packed_tensor.py:39-110](), [nemo_rl/utils/packed_tensor.py:112-127]().

**Sources**: [nemo_rl/models/policy/lm_policy.py:87-162](), [nemo_rl/models/policy/__init__.py:112-136](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:139-145](), [nemo_rl/utils/packed_tensor.py:39-110](), [nemo_rl/utils/packed_tensor.py:112-127]()

## Precision and FP8 Training

NeMo RL provides specialized support for FP8 quantization to accelerate both training and generation.

- **Generation**: Supports FP8 quantization for vLLM backends, including calibration for QKV scales. This is managed by `VllmQuantBackend` [nemo_rl/modelopt/models/generation/vllm_quant_backend.py:31-36]().
- **Training**: Integrates with `TransformerEngine` in the Megatron backend for FP8 training.
- **Numerical Stability**: Uses `MoEFloat16Module` for MoE models to maintain stability during low-precision training [nemo_rl/models/megatron/setup.py:61-63]().
- **Quantization-Aware RL (QARL)**: Integrates with NVIDIA ModelOpt for fake quantization during training, enabling deployment of optimized models in NVFP4 or INT8 formats. The `MegatronQuantPolicyWorker` handles the quantization-aware training loop [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py:149-150]().
- **Simulated KV-Cache Quantization**: QARL can apply ModelOpt fake quantization to attention K/V tensors in both the Megatron policy and vLLM rollout model, using configurations like `kv_cache_fp8.yaml` and `kv_cache_nvfp4.yaml` [docs/guides/quantization-aware-rl.md:33-34](), [docs/guides/quantization-aware-rl.md:54-55]().

**Sources**: [nemo_rl/models/megatron/setup.py:61-63](), [nemo_rl/models/policy/__init__.py:173-196](), [nemo_rl/modelopt/models/generation/vllm_quant_backend.py:31-36](), [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py:149-150](), [docs/guides/quantization-aware-rl.md:33-34](), [docs/guides/quantization-aware-rl.md:54-55]()

## Checkpointing and Resumption

The system uses a robust distributed checkpointing (DCP) mechanism to handle large-scale model states.

- **CheckpointManager**: Interfaces with the distributed environment to save and load states, managing top-k retention and resumption logic [nemo_rl/utils/checkpoint.py:98-103]().
- **SaveState**: A structured format for saving model weights, optimizer states, and training metadata.
- **Async Saving**: Megatron backend supports `maybe_finalize_async_save` for non-blocking checkpointing [nemo_rl/models/policy/workers/megatron_policy_worker.py:25-28]().
- **Quantized Checkpoint Caching**: For QARL, `_quant_checkpoint_cache_suffix` and `_find_other_quant_checkpoint_caches` are used to manage cached checkpoints with ModelOpt state, preventing redundant quantization during startup [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py:31-74]().

**Sources**: [nemo_rl/utils/checkpoint.py:98-103](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:25-28](), [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py:31-74]()

## Data Plane and TransferQueue

For large-scale production runs, NeMo RL abstracts data movement through a specialized Data Plane.

- **DataPlaneClient**: A unified interface for fetching training batches and writing rollout data.
- **TransferQueue (TQ)**: A backend for bulk tensor storage that decouples generation from training. It supports multiple backends including `simple` (IPC/Shared Memory) and `mooncake_cpu` for multi-node scale [nemo_rl/data_plane/interfaces.py:63-65](), [tests/test_suites/nightly.txt:116-141]().
- **KVBatchMeta**: Manages metadata for batched KV caches in asynchronous training scenarios.

**Sources**: [nemo_rl/data_plane/worker_mixin.py:47-49](), [nemo_rl/algorithms/grpo.py:63-65](), [tests/test_suites/nightly.txt:116-141]()

## Performance Monitoring

- **FLOPs Tracking**: `FLOPTracker` calculates theoretical vs. actual TFLOPS based on model architecture and batch sizes [nemo_rl/utils/flops_tracker.py:142-159](). It uses `FLOPSConfig` and model-specific formulas (e.g., `qwen3`) to estimate FLOPs [nemo_rl/utils/flops_tracker.py:47-101](). The `_aggregate_megatron_flops_metrics` function aggregates FLOPs from multiple workers [nemo_rl/models/policy/lm_policy.py:51-55]().
- **MoE Metrics**: Specialized logging for Mixture-of-Experts, including router load balancing and expert utilization [nemo_rl/models/policy/workers/megatron_policy_worker.py:56-57]().
- **Timer & Timeout**: Robust tracking of step times and rollout durations with `TimeoutChecker` [nemo_rl/algorithms/grpo.py:104-106]().

**Sources**: [nemo_rl/models/policy/lm_policy.py:51-55](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:56-57](), [nemo_rl/algorithms/grpo.py:104-106](), [nemo_rl/utils/flops_tracker.py:142-159](), [nemo_rl/utils/flops_tracker.py:47-101]()

---

# Page: Parallelization Strategies

# Parallelization Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/about/tips-and-tricks.md](docs/about/tips-and-tricks.md)
- [docs/broken_links_false_positives.json](docs/broken_links_false_positives.json)
- [docs/guides/dtensor-tp-accuracy.md](docs/guides/dtensor-tp-accuracy.md)
- [examples/configs/recipes/llm/grpo-qwen2.5-32b-32n8g-fsdp2tp8-actckpt-long.v3.yaml](examples/configs/recipes/llm/grpo-qwen2.5-32b-32n8g-fsdp2tp8-actckpt-long.v3.yaml)
- [examples/configs/recipes/llm/grpo-qwen2.5-32b-32n8g-fsdp2tp8-actckpt.v3.yaml](examples/configs/recipes/llm/grpo-qwen2.5-32b-32n8g-fsdp2tp8-actckpt.v3.yaml)
- [nemo_rl/algorithms/loss/utils.py](nemo_rl/algorithms/loss/utils.py)
- [nemo_rl/algorithms/loss/wrapper.py](nemo_rl/algorithms/loss/wrapper.py)
- [nemo_rl/distributed/model_utils.py](nemo_rl/distributed/model_utils.py)
- [nemo_rl/models/automodel/data.py](nemo_rl/models/automodel/data.py)
- [nemo_rl/models/automodel/train.py](nemo_rl/models/automodel/train.py)
- [nemo_rl/models/megatron/common.py](nemo_rl/models/megatron/common.py)
- [nemo_rl/models/megatron/data.py](nemo_rl/models/megatron/data.py)
- [nemo_rl/models/megatron/setup.py](nemo_rl/models/megatron/setup.py)
- [nemo_rl/models/megatron/train.py](nemo_rl/models/megatron/train.py)
- [nemo_rl/models/policy/__init__.py](nemo_rl/models/policy/__init__.py)
- [nemo_rl/models/policy/interfaces.py](nemo_rl/models/policy/interfaces.py)
- [nemo_rl/models/policy/lm_policy.py](nemo_rl/models/policy/lm_policy.py)
- [nemo_rl/models/policy/workers/dtensor_policy_worker.py](nemo_rl/models/policy/workers/dtensor_policy_worker.py)
- [nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py](nemo_rl/models/policy/workers/dtensor_policy_worker_v2.py)
- [nemo_rl/models/policy/workers/megatron_policy_worker.py](nemo_rl/models/policy/workers/megatron_policy_worker.py)
- [tests/test_suites/nightly.txt](tests/test_suites/nightly.txt)
- [tests/unit/algorithms/test_sequence_packing_fusion.py](tests/unit/algorithms/test_sequence_packing_fusion.py)
- [tests/unit/algorithms/test_sequence_packing_gradients.py](tests/unit/algorithms/test_sequence_packing_gradients.py)
- [tests/unit/distributed/test_distributed_logprob.py](tests/unit/distributed/test_distributed_logprob.py)
- [tests/unit/distributed/test_model_utils.py](tests/unit/distributed/test_model_utils.py)
- [tests/unit/models/automodel/test_automodel_data.py](tests/unit/models/automodel/test_automodel_data.py)
- [tests/unit/models/automodel/test_automodel_train.py](tests/unit/models/automodel/test_automodel_train.py)
- [tests/unit/models/automodel/test_logprob_memory.py](tests/unit/models/automodel/test_logprob_memory.py)
- [tests/unit/models/megatron/test_megatron_data.py](tests/unit/models/megatron/test_megatron_data.py)
- [tests/unit/models/megatron/test_megatron_setup.py](tests/unit/models/megatron/test_megatron_setup.py)
- [tests/unit/models/megatron/test_mtp_metrics.py](tests/unit/models/megatron/test_mtp_metrics.py)
- [tests/unit/models/policy/test_megatron_worker.py](tests/unit/models/policy/test_megatron_worker.py)
- [tests/unit/test_recipes_and_test_suites.py](tests/unit/test_recipes_and_test_suites.py)

</details>



## Purpose and Scope

This page explains the parallelization strategies supported in NeMo RL for scaling large language model (LLM) and vision-language model (VLM) training and inference across multiple GPUs and nodes. It covers the dimensions of parallelism (Tensor, Pipeline, Context, Sequence, Data, and Expert Parallelism), how they are configured for different backends, and the `NamedSharding` abstraction that manages the 4D GPU layout.

NeMo RL supports two primary training backends: **Megatron** (for large-scale 6D parallelism) and **DTensor/FSDP2** (for models typically under 70B parameters). Selection is controlled via `policy.megatron_cfg.enabled` or `policy.dtensor_cfg.enabled` in the configuration [nemo_rl/models/policy/lm_policy.py:118-125]().

Sources: [nemo_rl/models/policy/lm_policy.py:118-125]()

---

## Parallelization Dimensions

NeMo RL supports multiple orthogonal parallelization strategies that can be combined:

### Tensor Parallelism (TP)
Partitions individual weight matrices across multiple GPUs. Each GPU computes a slice of the layer, requiring all-reduce communication.
- **Backend Support**: Both DTensor and Megatron.
- **Configuration**:
  - DTensor: `policy.dtensor_cfg.tensor_model_parallel_size` [nemo_rl/models/policy/__init__.py:121]()
  - Megatron: `policy.megatron_cfg.tensor_model_parallel_size` [nemo_rl/models/policy/lm_policy.py:143]()

### Pipeline Parallelism (PP)
Splits the model vertically by layers across GPUs. Different GPUs process different layers.
- **Backend Support**: Megatron only.
- **Configuration**: `policy.megatron_cfg.pipeline_model_parallel_size` [nemo_rl/models/policy/lm_policy.py:144]()

### Context Parallelism (CP)
Partitions the sequence dimension across GPUs, enabling training on very long sequences.
- **Backend Support**: Both DTensor and Megatron.
- **Configuration**:
  - DTensor: `policy.dtensor_cfg.context_parallel_size` [nemo_rl/models/policy/__init__.py:122]()
  - Megatron: `policy.megatron_cfg.context_parallel_size` [nemo_rl/models/policy/lm_policy.py:145]()
- **Constraints**: Sequence length must be divisible by `2 * CP * TP` (if CP > 1) [nemo_rl/models/policy/lm_policy.py:260-264]().

### Sequence Parallelism (SP)
Reduces memory by partitioning activations along the sequence dimension within a TP group.
- **Backend Support**: Both DTensor and Megatron.
- **Configuration**:
  - DTensor: `policy.dtensor_cfg.sequence_parallel` [nemo_rl/models/policy/__init__.py:125]()
  - Megatron: `policy.megatron_cfg.sequence_parallel` [nemo_rl/models/policy/__init__.py:212]()

### Expert Parallelism (EP)
Specific to Mixture-of-Experts (MoE) models, partitioning experts across GPUs.
- **Backend Support**: Megatron and DTensor (via `Automodel` backend).
- **Configuration**:
  - DTensor: `policy.dtensor_cfg.expert_model_parallel_size` [nemo_rl/models/policy/__init__.py:123]()
  - Megatron: `policy.megatron_cfg.expert_model_parallel_size` [nemo_rl/models/policy/lm_policy.py:146]()

Sources: [nemo_rl/models/policy/lm_policy.py:118-163](), [nemo_rl/models/policy/__init__.py:121-125](), [nemo_rl/models/policy/lm_policy.py:143-146](), [nemo_rl/models/policy/lm_policy.py:260-264]()

---

## Parallelism Layout and NamedSharding

NeMo RL organizes GPUs into a 4D tensor layout: `[PP, DP, CP, TP]`. The `NamedSharding` class manages this coordinate system.

### 4D GPU Layout Mapping

```mermaid
graph TB
    subgraph "NamedSharding_4D_Mesh"
        LAYOUT["layout = np.arange(world_size).reshape(pp, dp, cp, tp)"]
        DIMS["'pipeline_parallel'<br/>'data_parallel'<br/>'context_parallel'<br/>'tensor_parallel'"]
    end
    
    subgraph "Code_Entity_Space"
        POLICY["Policy Class<br/>(nemo_rl/models/policy/lm_policy.py)"]
        NS["NamedSharding Class<br/>(nemo_rl/distributed/named_sharding.py)"]
        WORKER["MegatronPolicyWorkerImpl<br/>(nemo_rl/models/policy/workers/megatron_policy_worker.py)"]
    end

    POLICY -- "Calculates sizes" --> LAYOUT
    NS -- "Wraps layout" --> LAYOUT
    WORKER -- "Calls _local_coords" --> DIMS
```

Sources: [nemo_rl/models/policy/lm_policy.py:174-187](), [nemo_rl/distributed/named_sharding.py](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:156-163]()

### World Size Validation
The system ensures that the allocated cluster matches the parallelism configuration [nemo_rl/models/policy/lm_policy.py:189-204]():
1. `model_parallel_size = PP * CP * TP`
2. `world_size % model_parallel_size == 0` (to ensure integer DP size).

Sources: [nemo_rl/models/policy/lm_policy.py:189-204]()

---

## FSDP2 Parallel Plan Fallback Priority

For the DTensor (AutoModel) backend, NeMo RL uses PyTorch FSDP2. Parallelization is applied via a "Parallel Plan" which defines how modules are sharded.

### Parallel Plan Selection Flow

```mermaid
graph TD
    A["Initialize DTensorPolicyWorkerV2"] --> B{"custom_parallel_plan<br/>in config?"}
    B -- "Yes" --> C["Load via hydra.utils.get_class"]
    B -- "No" --> D{"Model in native<br/>registry?"}
    D -- "Yes" --> E["Load native plan<br/>(e.g., _parallelize_qwen2)"]
    D -- "No" --> F["Raise NotImplementedError"]

    subgraph "Entity_Mapping"
        C_ENTITY["custom_parallel_plan string"]
        E_ENTITY["nemo_rl/models/dtensor/parallelize.py"]
    end
    C -.-> C_ENTITY
    E -.-> E_ENTITY
```

Native plans are provided for Llama, Qwen2, Qwen3, Gemma3, and several VLM architectures [nemo_rl/models/dtensor/parallelize.py:170-220]().

Sources: [nemo_rl/models/dtensor/parallelize.py:15-220](), [nemo_rl/models/policy/lm_policy.py:163](), [nemo_rl/models/policy/__init__.py:127]()

---

## Backend-Specific Parallelism Support

| Parallelism Type | DTensor Backend (V2) | Megatron Backend |
|------------------|----------------------|------------------|
| Tensor Parallel (TP) | ✅ (via DTensor) | ✅ (via MCore) |
| Pipeline Parallel (PP) | ❌ | ✅ |
| Context Parallel (CP) | ✅ | ✅ |
| Sequence Parallel (SP) | ✅ | ✅ |
| Expert Parallel (EP) | ✅ (via DeepEP/Automodel) | ✅ |
| HSDP (DP Replicate) | ✅ (`dp_replicate_size`) | ❌ (Standard DP) |

### DTensor Backend Parallelism
- **HSDP Support**: In DTensor V2, `dp_replicate_size` allows for Hybrid Sharded Data Parallelism, where weights are replicated across a sub-group of the data-parallel axis [nemo_rl/models/policy/lm_policy.py:150-155]().
- **Custom Parallel Plans**: Users can provide a Hydra-compatible path to a function that returns a `ParallelStyle` dictionary [nemo_rl/models/policy/__init__.py:127]().

### Megatron Backend Parallelism
- **6D Parallelism**: Supports combinations of TP, PP, CP, EP, DP, and Sequence Parallelism.
- **Router Replay**: For MoE models, Megatron workers can use router replay to ensure consistency between training and reference logprob passes [nemo_rl/models/policy/workers/megatron_policy_worker.py:118-135]().

Sources: [nemo_rl/models/policy/lm_policy.py:150-155](), [nemo_rl/models/policy/__init__.py:127](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:118-135]()

---

## Implementation Details

### Coordinate Mapping
The `MegatronPolicyWorkerImpl` uses `parallel_state` from Megatron-Core to identify its position in the 3D/4D mesh [nemo_rl/models/policy/workers/megatron_policy_worker.py:156-163]():
```python
# nemo_rl/models/policy/workers/megatron_policy_worker.py:160-162
return {
    "tensor_parallel": parallel_state.get_tensor_model_parallel_rank(),
    "context_parallel": parallel_state.get_context_parallel_rank(),
    "pipeline_parallel": parallel_state.get_pipeline_model_parallel_rank(),
}
```

### Accuracy Constraints
When using high Tensor Parallelism (TP >= 4), NeMo RL enforces matching batch sizes for training and logprob computation to avoid batch-variant accuracy issues [nemo_rl/models/policy/lm_policy.py:165-172]().

Sources: [nemo_rl/models/policy/lm_policy.py:148-204](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:156-163](), [nemo_rl/models/dtensor/parallelize.py:72-109]()

---

# Page: Dynamic Batching and Sequence Packing

# Dynamic Batching and Sequence Packing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/quantization-aware-rl.md](docs/guides/quantization-aware-rl.md)
- [examples/modelopt/quant_configs/kv_cache_fp8.yaml](examples/modelopt/quant_configs/kv_cache_fp8.yaml)
- [examples/modelopt/quant_configs/kv_cache_nvfp4.yaml](examples/modelopt/quant_configs/kv_cache_nvfp4.yaml)
- [nemo_rl/algorithms/distillation.py](nemo_rl/algorithms/distillation.py)
- [nemo_rl/algorithms/dpo.py](nemo_rl/algorithms/dpo.py)
- [nemo_rl/algorithms/loss/utils.py](nemo_rl/algorithms/loss/utils.py)
- [nemo_rl/algorithms/loss/wrapper.py](nemo_rl/algorithms/loss/wrapper.py)
- [nemo_rl/algorithms/rm.py](nemo_rl/algorithms/rm.py)
- [nemo_rl/algorithms/sft.py](nemo_rl/algorithms/sft.py)
- [nemo_rl/distributed/model_utils.py](nemo_rl/distributed/model_utils.py)
- [nemo_rl/modelopt/models/generation/vllm_quant_backend.py](nemo_rl/modelopt/models/generation/vllm_quant_backend.py)
- [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py](nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py)
- [nemo_rl/models/megatron/common.py](nemo_rl/models/megatron/common.py)
- [nemo_rl/models/megatron/data.py](nemo_rl/models/megatron/data.py)
- [nemo_rl/models/megatron/train.py](nemo_rl/models/megatron/train.py)
- [nemo_rl/utils/checkpoint.py](nemo_rl/utils/checkpoint.py)
- [nemo_rl/utils/packed_tensor.py](nemo_rl/utils/packed_tensor.py)
- [tests/test_suites/disabled.txt](tests/test_suites/disabled.txt)
- [tests/unit/L0_Unit_Tests_Vllm_3.sh](tests/unit/L0_Unit_Tests_Vllm_3.sh)
- [tests/unit/algorithms/test_distillation.py](tests/unit/algorithms/test_distillation.py)
- [tests/unit/algorithms/test_dpo.py](tests/unit/algorithms/test_dpo.py)
- [tests/unit/algorithms/test_rm.py](tests/unit/algorithms/test_rm.py)
- [tests/unit/algorithms/test_sequence_packing_fusion.py](tests/unit/algorithms/test_sequence_packing_fusion.py)
- [tests/unit/algorithms/test_sequence_packing_gradients.py](tests/unit/algorithms/test_sequence_packing_gradients.py)
- [tests/unit/algorithms/test_sft.py](tests/unit/algorithms/test_sft.py)
- [tests/unit/distributed/test_distributed_logprob.py](tests/unit/distributed/test_distributed_logprob.py)
- [tests/unit/distributed/test_model_utils.py](tests/unit/distributed/test_model_utils.py)
- [tests/unit/models/generation/test_vllm_modelopt_real_quant_config.py](tests/unit/models/generation/test_vllm_modelopt_real_quant_config.py)
- [tests/unit/models/generation/test_vllm_quant_backend.py](tests/unit/models/generation/test_vllm_quant_backend.py)
- [tests/unit/models/megatron/test_megatron_data.py](tests/unit/models/megatron/test_megatron_data.py)
- [tests/unit/models/megatron/test_mtp_metrics.py](tests/unit/models/megatron/test_mtp_metrics.py)
- [tests/unit/utils/test_checkpoint.py](tests/unit/utils/test_checkpoint.py)
- [tests/unit/utils/test_packed_tensor.py](tests/unit/utils/test_packed_tensor.py)

</details>





## Purpose and Scope

This document describes two memory optimization strategies for variable-length sequence processing in NeMo RL: **Dynamic Batching** and **Sequence Packing**. These features improve GPU utilization by reducing padding overhead when training or performing inference on sequences of different lengths.

Dynamic Batching groups sequences by similar lengths to minimize per-batch padding. Sequence Packing concatenates multiple sequences into a single packed sequence to maximize token density. Both strategies are mutually exclusive and require specific architectural support (e.g., FlashAttention2 for packing).

---

## Dynamic Batching

### Overview

Dynamic Batching is a token-budget-based batching strategy that groups sequences by similar lengths within a microbatch, subject to a maximum token budget. This reduces padding overhead compared to fixed-size batching when sequence lengths vary significantly.

**Key characteristics:**
- Sorts input sequences by length before batching.
- Groups similar-length sequences together.
- Enforces maximum token count per microbatch.
- Returns data to original order after processing.
- Only supported with Pipeline Parallel (PP) size = 1.

### Configuration

Dynamic batching settings are defined in `DynamicBatchingArgs` [nemo_rl/distributed/batched_data_dict.py:59-73]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `max_tokens_per_microbatch` | int | Each microbatch contains at most this many tokens [nemo_rl/distributed/batched_data_dict.py:65-65](). |
| `sequence_length_round` | int | Round each microbatch's sequence length to this multiple for better memory alignment [nemo_rl/distributed/batched_data_dict.py:66-68](). |
| `input_key` | str | The key in the data dict that specifies the input IDs [nemo_rl/distributed/batched_data_dict.py:69-69](). |
| `input_lengths_key` | str | The key in the data dict that specifies the sequence length per datum [nemo_rl/distributed/batched_data_dict.py:70-72](). |

Sources: [nemo_rl/distributed/batched_data_dict.py:59-73]()

### How Dynamic Batching Works

The process involves sorting sequences by length, grouping them into microbatches that respect a token budget, and then processing them.

**Process Flow:**
1. **Sort**: Sequences are sorted by length to minimize padding within each microbatch.
2. **Group**: Sequences are assigned to microbatches until the `max_tokens_per_microbatch` limit is reached.
3. **Round**: Sequence lengths are rounded to `sequence_length_round` for better alignment with Tensor Parallel (TP) or Context Parallel (CP) requirements [nemo_rl/distributed/batched_data_dict.py:66-68]().
4. **Process**: The model processes the microbatches.
5. **Unsort**: Results are reordered to match the original input order of the global batch.

Sources: [nemo_rl/distributed/batched_data_dict.py:59-73](), [nemo_rl/distributed/batched_data_dict.py:103-118]()

---

## Sequence Packing

### Overview

Sequence Packing concatenates multiple short sequences into a single longer sequence (up to a token limit) to maximize token utilization per forward pass. This is particularly effective for RL rollouts where many sequences may be short, as it eliminates inter-sequence padding entirely within a packed batch.

**Key characteristics:**
- Packs multiple sequences into one contiguous sequence.
- Requires specialized attention masking (e.g., FlashAttention2).
- Requires cumulative sequence length metadata (`cu_seqlens`) for attention and loss computation.
- Not supported for all model types (e.g., Mamba currently does not support `packed_seq_params` [nemo_rl/models/megatron/train.py:109-111]()).

### Configuration

Sequence packing settings are defined in `SequencePackingArgs` [nemo_rl/distributed/batched_data_dict.py:44-57]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `max_tokens_per_microbatch` | int | Target token count for the packed sequence [nemo_rl/distributed/batched_data_dict.py:50-50](). |
| `algorithm` | str | Packing algorithm to use (e.g., first-fit-decreasing) [nemo_rl/distributed/batched_data_dict.py:53-53](). |
| `sequence_length_pad_multiple`| int | Pad each sequence to a multiple of this value for CP/TP alignment [nemo_rl/distributed/batched_data_dict.py:54-56](). |

Sources: [nemo_rl/distributed/batched_data_dict.py:44-57](), [nemo_rl/models/megatron/data.py:112-112]()

### Implementation Details

**Packing Algorithm:**
The system uses algorithms defined in `nemo_rl.data.packing.algorithms` [nemo_rl/distributed/batched_data_dict.py:35]() to bin sequences into microbatches.

**Megatron-Core Integration:**
For Megatron-based training, packed sequences utilize the `PackedSeqParams` dataclass [nemo_rl/models/megatron/data.py:20](). The `ProcessedMicrobatch` container holds these parameters along with `cu_seqlens_padded` [nemo_rl/models/megatron/data.py:53-82]().

**Microbatch Processing:**
The `process_microbatch` function handles the transition from a raw `BatchedDataDict` to a `ProcessedMicrobatch`. If packing is enabled, it computes `cu_seqlens` and sets up the `PackedSeqParams` [nemo_rl/models/megatron/data.py:119-128]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        S1["Prompt A: 'What is 2+2?'"]
        S2["Prompt B: 'Explain RL.'"]
        S3["Prompt C: 'Hi'"]
    end

    subgraph "Code Entity Space"
        BDD["BatchedDataDict"]
        SPA["SequencePackingArgs"]
        PKR["get_packer()"]
        PMB["ProcessedMicrobatch"]
        PSP["PackedSeqParams"]
    end

    S1 & S2 & S3 --> BDD
    BDD --> SPA
    SPA --> PKR
    PKR --> PMB
    PMB --> PSP
```
Sources: [nemo_rl/models/megatron/data.py:15-82](), [nemo_rl/distributed/batched_data_dict.py:35-57]()

---

## Comparison of Strategies

| Feature | Dynamic Batching | Sequence Packing |
|---------|------------------|------------------|
| **Strategy** | Groups similar lengths | Concatenates sequences |
| **Padding** | Reduced within MB | Eliminated between sequences |
| **Attention** | Standard | `PackedSeqParams` + `cu_seqlens` |
| **PP Support** | PP=1 typically | PP=1 typically |
| **VLM Support** | Yes | Limited |
| **Loss Handling** | Standard | Requires `SequencePackingLossWrapper` |

Sources: [nemo_rl/distributed/batched_data_dict.py:44-73](), [nemo_rl/models/megatron/train.py:36-43]()

---

## Data Flow and Logic

### Sharding and Microbatching

The `shard_by_batch_size` method in `BatchedDataDict` is the entry point for slicing a global batch. It accepts either `DynamicBatchingArgs` or `SequencePackingArgs` to determine the slicing strategy [nemo_rl/distributed/batched_data_dict.py:44-73]().

```mermaid
graph TB
    subgraph "Data Distribution"
        GB["Global Batch (BatchedDataDict)"]
        SHARD["shard_by_batch_size()"]
        
        subgraph "Path: Dynamic Batching"
            DBA["DynamicBatchingArgs"]
            SORT["Sort by Length"]
            MB_DB["Microbatches (Variable Size)"]
        end
        
        subgraph "Path: Sequence Packing"
            SPA["SequencePackingArgs"]
            PACK["Concatenate Sequences"]
            MB_SP["Microbatches (Packed)"]
        end
    end

    GB --> SHARD
    SHARD --> DBA
    SHARD --> SPA
    DBA --> SORT
    SORT --> MB_DB
    SPA --> PACK
    PACK --> MB_SP
```
Sources: [nemo_rl/distributed/batched_data_dict.py:44-73](), [nemo_rl/models/megatron/data.py:144-151]()

### Loss Computation and Wrappers

When sequences are packed, the loss must be calculated correctly across the concatenated tokens. NeMo RL provides specialized wrappers for this:

1.  **`SequencePackingLossWrapper`**: Wraps standard loss functions to handle packed inputs and ensure proper masking using `cu_seqlens` [nemo_rl/algorithms/loss/wrapper.py:10-10]().
2.  **`SequencePackingFusionLossWrapper`**: Used specifically for fused operations like linear cross-entropy when packing is enabled [nemo_rl/algorithms/loss/wrapper.py:11-11]().
3.  **`prepare_packed_loss_input`**: A utility to format logits and data for packed loss functions [nemo_rl/models/megatron/train.py:41-41]().

In the Megatron training loop, the `from_parallel_logits_to_logprobs_packed_sequences` function is used to compute logprobs from parallel logits while respecting the sequence boundaries within the packed buffer [nemo_rl/models/megatron/train.py:51-51]().

Sources: [nemo_rl/models/megatron/train.py:36-52](), [nemo_rl/algorithms/loss/utils.py:26-31](), [nemo_rl/algorithms/loss/wrapper.py:10-11]()

### Compatibility with Algorithms

It's important to note that not all algorithms currently support dynamic batching or sequence packing. For instance:
- **DPO (Direct Preference Optimization)**: Dynamic batching and sequence packing are explicitly not supported due to potential issues with data ordering and loss calculation [nemo_rl/algorithms/dpo.py:162-170]().
- **SFT (Supervised Fine-Tuning)**: Supports sequence packing, and if `use_fused_linear_logprobs` is enabled in Megatron, it will use `SequencePackingFusionLossWrapper` [nemo_rl/algorithms/sft.py:300-302]().
- **Reward Model Training**: Dynamic batching and sequence packing are not supported [nemo_rl/algorithms/rm.py:269-271]().
- **Distillation**: Dynamic batching and sequence packing are not supported [nemo_rl/algorithms/distillation.py:304-306]().

Sources: [nemo_rl/algorithms/dpo.py:162-170](), [nemo_rl/algorithms/sft.py:300-302](), [nemo_rl/algorithms/rm.py:269-271](), [nemo_rl/algorithms/distillation.py:304-306]()

---

# Page: Checkpointing System

# Checkpointing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/sft-openmathinstruct2-train-loss.png](docs/assets/sft-openmathinstruct2-train-loss.png)
- [docs/assets/sft-openmathinstruct2-train1M-loss.png](docs/assets/sft-openmathinstruct2-train1M-loss.png)
- [docs/design-docs/checkpointing.md](docs/design-docs/checkpointing.md)
- [docs/guides/sft-openmathinstruct2.md](docs/guides/sft-openmathinstruct2.md)
- [examples/converters/convert_dcp_to_hf.py](examples/converters/convert_dcp_to_hf.py)
- [examples/converters/convert_lora_to_hf.py](examples/converters/convert_lora_to_hf.py)
- [examples/converters/convert_megatron_to_hf.py](examples/converters/convert_megatron_to_hf.py)
- [examples/prompts/math.txt](examples/prompts/math.txt)
- [nemo_rl/algorithms/distillation.py](nemo_rl/algorithms/distillation.py)
- [nemo_rl/algorithms/dpo.py](nemo_rl/algorithms/dpo.py)
- [nemo_rl/algorithms/rm.py](nemo_rl/algorithms/rm.py)
- [nemo_rl/algorithms/sft.py](nemo_rl/algorithms/sft.py)
- [nemo_rl/models/dtensor/parallelize.py](nemo_rl/models/dtensor/parallelize.py)
- [nemo_rl/utils/checkpoint.py](nemo_rl/utils/checkpoint.py)
- [nemo_rl/utils/native_checkpoint.py](nemo_rl/utils/native_checkpoint.py)
- [tests/functional/test_converter_roundtrip.py](tests/functional/test_converter_roundtrip.py)
- [tests/functional/test_converters.sh](tests/functional/test_converters.sh)
- [tests/unit/algorithms/test_distillation.py](tests/unit/algorithms/test_distillation.py)
- [tests/unit/algorithms/test_dpo.py](tests/unit/algorithms/test_dpo.py)
- [tests/unit/algorithms/test_rm.py](tests/unit/algorithms/test_rm.py)
- [tests/unit/algorithms/test_sft.py](tests/unit/algorithms/test_sft.py)
- [tests/unit/models/dtensor/test_parallelize.py](tests/unit/models/dtensor/test_parallelize.py)
- [tests/unit/models/policy/test_dtensor_worker.py](tests/unit/models/policy/test_dtensor_worker.py)
- [tests/unit/utils/test_checkpoint.py](tests/unit/utils/test_checkpoint.py)
- [tests/unit/utils/test_native_checkpoint.py](tests/unit/utils/test_native_checkpoint.py)

</details>



## Purpose and Scope

The Checkpointing System manages model state persistence during training, including model weights, optimizer state, scheduler state, training metadata, and dataloader state. It provides automatic checkpoint retention policies, metric-based selection, and distributed checkpoint format (DCP) support.

This document covers the `CheckpointManager` class and checkpoint directory structure. For policy-level checkpoint operations, see [Policy Abstraction and Lifecycle](#3.3).

## System Architecture

The checkpointing system operates at two levels: algorithm-level coordination via `CheckpointManager`, and policy-level serialization via backend-specific checkpoint utilities.

### Algorithm-Level Checkpointing Architecture

```mermaid
graph TB
    subgraph AlgorithmLevel["Algorithm Level (sft.py, dpo.py, grpo.py)"]
        CheckpointManager["CheckpointManager<br/>(nemo_rl/utils/checkpoint.py)"]
        InitTmp["init_tmp_checkpoint()"]
        Finalize["finalize_checkpoint()"]
    end
    
    subgraph CheckpointDir["Checkpoint Directory: checkpoint_dir/step_N/"]
        TrainingInfoJSON["training_info.json<br/>(SFTSaveState, DPOSaveState, etc.)"]
        ConfigYAML["config.yaml<br/>(Full MasterConfig)"]
        PolicyDir["policy/"]
        DataloaderPT["train_dataloader.pt<br/>(StatefulDataLoader state)"]
    end
    
    subgraph PolicyLevel["Policy Level (Policy.save_checkpoint)"]
        SaveWeights["save_checkpoint<br/>(weights_path, optimizer_path, tokenizer_path)"]
        DTensorWorker["DTensorPolicyWorkerV2"]
        MegatronWorker["MegatronPolicyWorker"]
    end
    
    subgraph BackendCheckpointers["Backend-Specific Checkpointers"]
        NativeCkpt["native_checkpoint.py"]
        MegatronCheckpoint["Megatron-Core dist_checkpointing"]
    end
    
    subgraph FileFormats["Serialization Formats"]
        DCPFormat["DCP (.distcp)<br/>Distributed sharded format"]
        SafetensorsFormat["Safetensors<br/>Single-file format"]
        HFFormat["HuggingFace<br/>(convert_dcp_to_hf.py)"]
    end
    
    CheckpointManager --> InitTmp
    InitTmp --> TrainingInfoJSON
    InitTmp --> ConfigYAML
    
    SaveWeights --> PolicyDir
    SaveWeights --> DTensorWorker
    SaveWeights --> MegatronWorker
    
    DTensorWorker --> NativeCkpt
    MegatronWorker --> MegatronCheckpoint
    
    NativeCkpt --> DCPFormat
    NativeCkpt --> SafetensorsFormat
    DCPFormat --> HFFormat
    
    Finalize --> CheckpointDir
    CheckpointManager -.manages retention.-> CheckpointDir
```
Sources: [nemo_rl/utils/checkpoint.py:109-152](), [nemo_rl/utils/native_checkpoint.py:25-31](), [docs/design-docs/checkpointing.md:1-12]()

## CheckpointManager Class

The `CheckpointManager` class provides the primary interface for checkpoint management at the algorithm level. It handles checkpoint directory creation, training state persistence, and retention policies.

### Configuration

Checkpointing behavior is controlled by `CheckpointingConfig` TypedDict:

| Field | Type | Description |
|-------|------|-------------|
| `enabled` | `bool` | Enable/disable checkpointing |
| `checkpoint_dir` | `PathLike` | Root directory for checkpoints |
| `metric_name` | `str \| None` | Metric for ranking checkpoints (e.g., `"val:loss"`) |
| `higher_is_better` | `bool` | Whether higher metric values are better |
| `save_period` | `int` | Save checkpoint every N steps |
| `keep_top_k` | `int \| None` | Number of best checkpoints to retain. If `None`, all are kept. |
| `ft_keep_latest_k` | `int \| None` | Number of most recent checkpoints to keep for crash recovery. |
| `ft_save_period` | `int` | How often to save fault-tolerance checkpoints, in steps. |
| `checkpoint_must_save_by` | `str \| None` | Timeout for saving a checkpoint (e.g., "1h", "30m"). |
| `pretrained_checkpoint` | `PretrainedCheckpointConfig` | Configuration for restoring initial weights from a pre-existing Megatron checkpoint. |
| `save_optimizer` | `bool` | Whether to save optimizer state with checkpoints. |
| `model_save_format` | `str \| None` | Format for model weights: `"torch_save"` or `"safetensors"`. |
| `save_consolidated` | `bool` | Whether to save consolidated checkpoints (for HF compatibility). |
| `model_cache_dir` | `str` | Directory for model cache (for safetensors format). |
| `model_repo_id` | `str` | Repository ID for the model (for safetensors format). |
| `is_peft` | `bool` | Whether the model uses PEFT. |
| `peft_config` | `Any` | PEFT configuration. |
| `is_async` | `bool` | Whether checkpoint saving is asynchronous. |

Sources: [nemo_rl/utils/checkpoint.py:98-140]()

### Core Operations

The checkpoint lifecycle involves three phases: initialization, component saving, and finalization.

### Checkpoint Lifecycle Sequence
```mermaid
sequenceDiagram
    participant TrainingLoop as "Training Loop"
    participant CM as "CheckpointManager"
    participant FS as "File System"
    participant Policy as "Policy"
    
    Note over TrainingLoop: Training step completed
    
    TrainingLoop->>CM: init_tmp_checkpoint(step, training_info, run_config)
    CM->>FS: Create tmp_step_N/
    CM->>FS: Save training_info.json
    CM->>FS: Save config.yaml
    CM-->>TrainingLoop: Return tmp_checkpoint_path
    
    TrainingLoop->>Policy: save_checkpoint(weights_path, optimizer_path, ...)
    Policy->>FS: Save model weights/optimizer to policy/
    
    TrainingLoop->>CM: finalize_checkpoint(tmp_checkpoint_path)
    CM->>FS: Rename tmp_step_N/ to step_N/
    CM->>CM: remove_old_checkpoints()
    Note over CM: Apply top-k retention policy
```
Sources: [nemo_rl/utils/checkpoint.py:149-228](), [nemo_rl/algorithms/sft.py:151-154]()

### Temporary Checkpoint Pattern

The system uses a two-phase commit pattern to ensure checkpoint atomicity. `init_tmp_checkpoint` creates a directory named `tmp_step_{step}` [nemo_rl/utils/checkpoint.py:163-164](). Once the algorithm loop finishes saving weights and metadata, `finalize_checkpoint` renames it to `step_{step}` [nemo_rl/utils/checkpoint.py:176-180]().

This prevents partial checkpoints from being loaded during resume scenarios. If a directory `step_{step}` already exists, it is moved to `old_step_{step}` before being replaced and subsequently deleted [nemo_rl/utils/checkpoint.py:173-180]().

## Checkpoint Directory Structure

Each checkpoint is stored in a self-contained directory with the following layout:

```
checkpoint_dir/
├── step_0/
│   ├── training_info.json          # Algorithm state (step, metrics)
│   ├── config.yaml                  # Full master configuration
│   ├── policy/
│   │   ├── weights/
│   │   │   ├── .metadata            # DCP metadata
│   │   │   └── __0_0.distcp         # Distributed shard
│   │   └── optimizer/
│   │       ├── .metadata
│   │       └── __0_0.distcp
│   └── train_dataloader.pt          # Dataloader state
├── step_100/
│   └── ...
```
Sources: [nemo_rl/utils/checkpoint.py:142-148](), [nemo_rl/utils/checkpoint.py:162-171]()

### Distributed Checkpoint Format (DCP)

Model weights and optimizer state use PyTorch's Distributed Checkpoint (DCP) format by default for efficiency [docs/design-docs/checkpointing.md:3]().

- **Weights Path**: `step_N/policy/weights` [nemo_rl/utils/checkpoint.py:163]()
- **Optimizer Path**: `step_N/policy/optimizer` [nemo_rl/utils/checkpoint.py:164]()

For Megatron backends, the optimizer state may be embedded within the weights path, indicated by the presence of a `common.pt` file containing an `"optimizer"` key [nemo_rl/utils/checkpoint.py:50-61]().

## Top-K Checkpoint Retention

The `CheckpointManager` implements automatic cleanup to retain only the best checkpoints based on configurable metrics.

### Retention Algorithm

```mermaid
flowchart TD
    Start["finalize_checkpoint() called"] --> LoadHistory["Load checkpoint history<br/>(step, path, training_info)"]
    LoadHistory --> CheckTopK{"keep_top_k<br/>configured?"}
    
    CheckTopK -->|No| End["Keep all checkpoints"]
    CheckTopK -->|Yes| SortByMetric["Sort by metric value<br/>(higher_is_better flag)"]
    
    SortByMetric --> KeepTopK["Keep top K + latest"]
    KeepTopK --> DeleteRest["Delete remaining directories"]
    DeleteRest --> End
```
Sources: [nemo_rl/utils/checkpoint.py:182-228]()

### Metric-Based Selection and Tie-Breaking

When `metric_name` is configured, checkpoints are ranked by their metric value. Missing metrics are treated as worst-case values (`-inf` for `higher_is_better=True`, `inf` for `False`) [nemo_rl/utils/checkpoint.py:210-217]().

If multiple checkpoints have identical metric values, the system breaks ties by preferring the most recent checkpoints (highest step numbers) [nemo_rl/utils/checkpoint.py:213-217](). The latest checkpoint is always preserved regardless of its metric rank [nemo_rl/utils/checkpoint.py:221-222]().

## Checkpoint Conversion and Export

The system supports converting native DCP and Megatron checkpoints to HuggingFace format for compatibility.

### Conversion Tools

| Tool | Source File | Purpose |
|------|-------------|---------|
| DCP to HF | `examples/converters/convert_dcp_to_hf.py` | Converts Torch DCP sharded weights to consolidated HF format [examples/converters/convert_dcp_to_hf.py:19]() |
| Megatron to HF | `examples/converters/convert_megatron_to_hf.py` | Converts Megatron-LM backend checkpoints to HF format [examples/converters/convert_megatron_to_hf.py:19]() |
| LoRA to HF | `examples/converters/convert_lora_to_hf.py` | Merges Megatron LoRA adapter with base model into a full HF checkpoint [docs/design-docs/checkpointing.md:42-45]() |

### Conversion Roundtrip Validation

A functional test `test_converter_roundtrip.py` ensures that models can be converted between HF, DCP, and Megatron formats without loss of precision or state [tests/functional/test_converter_roundtrip.py:20-25](). It asserts that the resulting state dicts are identical within a tolerance of `1e-5` [tests/functional/test_converter_roundtrip.py:188-193]().

## Resumption Logic

The `CheckpointManager.get_latest_checkpoint_path` method identifies the latest checkpoint for resuming training [nemo_rl/utils/checkpoint.py:230-231](). The `CheckpointManager.load_training_info` method then loads the algorithm-specific state (e.g., `SFTSaveState`, `DPOSaveState`, `RMSaveState`, `DistillationSaveState`) from the `training_info.json` file within that checkpoint [nemo_rl/utils/checkpoint.py:240-241]().

The `_get_sft_save_state`, `_get_dpo_save_state`, `_get_rm_save_state`, and `_get_distillation_save_state` functions handle loading this state, ensuring compatibility with partial or legacy checkpoints by updating only known fields and using default values for missing ones [nemo_rl/algorithms/sft.py:66-77](), [nemo_rl/algorithms/dpo.py:62-73](), [nemo_rl/algorithms/rm.py:63-74](), [nemo_rl/algorithms/distillation.py:140-151]().

The `load_dataloader_state` utility is used to restore the state of `StatefulDataLoader` instances, ensuring that data iteration resumes from the correct point [nemo_rl/data/utils.py:25-30]().

Sources: [nemo_rl/utils/checkpoint.py:230-241](), [nemo_rl/algorithms/sft.py:151-154](), [nemo_rl/algorithms/dpo.py:192-195](), [nemo_rl/algorithms/rm.py:173-176](), [nemo_rl/algorithms/distillation.py:300-303]()

---

# Page: Precision and FP8 Training

# Precision and FP8 Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/about/installation.md](docs/about/installation.md)
- [docs/assets/fp8_e2e_curve.png](docs/assets/fp8_e2e_curve.png)
- [docs/fp8.md](docs/fp8.md)
- [docs/index.md](docs/index.md)
- [examples/configs/grpo_math_70B_megatron_fp8.yaml](examples/configs/grpo_math_70B_megatron_fp8.yaml)
- [examples/configs/grpo_math_8B_megatron_fp8.yaml](examples/configs/grpo_math_8B_megatron_fp8.yaml)
- [nemo_rl/models/generation/vllm/quantization/fp8.py](nemo_rl/models/generation/vllm/quantization/fp8.py)
- [nemo_rl/models/generation/vllm/quantization/fp8_train_utils.py](nemo_rl/models/generation/vllm/quantization/fp8_train_utils.py)
- [nemo_rl/models/megatron/setup.py](nemo_rl/models/megatron/setup.py)
- [nemo_rl/models/policy/__init__.py](nemo_rl/models/policy/__init__.py)
- [nemo_rl/models/policy/interfaces.py](nemo_rl/models/policy/interfaces.py)
- [nemo_rl/models/policy/lm_policy.py](nemo_rl/models/policy/lm_policy.py)
- [nemo_rl/models/policy/workers/megatron_policy_worker.py](nemo_rl/models/policy/workers/megatron_policy_worker.py)
- [tests/test_suites/nightly.txt](tests/test_suites/nightly.txt)
- [tests/test_suites/nightly_gb200.txt](tests/test_suites/nightly_gb200.txt)
- [tests/unit/models/generation/test_vllm_fp8_quantization.py](tests/unit/models/generation/test_vllm_fp8_quantization.py)
- [tests/unit/models/megatron/test_megatron_setup.py](tests/unit/models/megatron/test_megatron_setup.py)
- [tests/unit/models/policy/test_megatron_worker.py](tests/unit/models/policy/test_megatron_worker.py)
- [tests/unit/test_recipes_and_test_suites.py](tests/unit/test_recipes_and_test_suites.py)

</details>



## Purpose and Scope

This page documents precision management and FP8 (8-bit floating-point) training in NeMo RL. It covers:

- **Training precision modes** (BF16, FP16, FP32) for policy models.
- **FP8 training configuration** using Transformer Engine for the Megatron backend.
- **FP8 quantization for vLLM generation** using DeepSeek-style sub-channel scaling.
- **Quantization-Aware RL (QARL)** integration with NVIDIA ModelOpt for fake-quantized training.
- **Numerical stability** techniques and weight synchronization across precision formats.

For general policy training configuration, see [Policy Configuration](6.2). For generation backend details, see [vLLM Integration](3.6.1).

---

## Overview

NeMo RL balances training throughput and numerical stability by decoupling training and generation precisions. Training typically uses BF16 or FP8 for speed, while generation can leverage specialized FP8 kernels (like DeepGemm) or fake-quantization via ModelOpt to reduce memory footprints and quantization error.

### Precision Mapping: Config to Code Entities

The following diagram illustrates how precision settings propagate from configuration to model execution and weight synchronization.

```mermaid
graph TD
    subgraph "Configuration Space"
        PC["PolicyConfig.precision"]
        MC["MegatronConfig.fp8_cfg"]
        VC["VllmConfig.precision"]
        QC["PolicyConfig.quant_cfg"]
    end

    subgraph "Code Entity Space"
        M_Worker["MegatronPolicyWorker"]
        MQ_Worker["MegatronQuantPolicyWorker"]
        V_Worker["VllmGenerationWorker"]
        VQ_Worker["VllmQuantGenerationWorker"]
        TE["TransformerEngine (FP8)"]
        MTQ["ModelOpt (mtq.quantize)"]
    end

    PC -->|"Sets dtype"| M_Worker
    MC -->|"Enables"| TE
    VC -->|"Triggers init_fp8()"| V_Worker
    QC -->|"Initializes QARL"| MQ_Worker
    QC -->|"Initializes QARL"| VQ_Worker
    MQ_Worker -->|"Calls"| MTQ
```

Sources: [nemo_rl/models/generation/vllm/quantization/fp8.py:156-160](), [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py:47-77](), [docs/fp8.md:18-34]()

---

## Training Precision Modes

### Supported Formats

Precision is primarily controlled via `policy.precision`.

| Precision | Bits | Implementation | Recommended Use |
|-----------|------|----------------|-----------------|
| `bfloat16` | 16 | Native PyTorch / Megatron | **Default**. High stability, no loss scaling. |
| `float16` | 16 | Native PyTorch / Megatron | Legacy hardware; requires loss scaling. |
| `float32` | 32 | Native PyTorch / Megatron | Debugging and baseline comparisons. |

Sources: [docs/fp8.md:14-17](), [nemo_rl/models/generation/vllm/quantization/fp8.py:41-42]()

---

## FP8 Training (Megatron Backend)

FP8 training in NeMo RL leverages **NVIDIA Transformer Engine (TE)**. It supports both DeepSeek-style sub-channel scaling and standard per-tensor scaling.

### FP8 Training Architecture

```mermaid
graph LR
    subgraph "MegatronPolicyWorker Setup"
        Setup["MegatronPolicyWorkerImpl"]
        FP8_Cfg["megatron_cfg.fp8_cfg"]
    end

    subgraph "Transformer Engine Integration"
        Linear["TE.Linear Layers"]
        Autocast["fp8_autocast context"]
        Recipe["FP8 Recipe (tensorwise/blockwise)"]
    end

    Setup --> FP8_Cfg
    FP8_Cfg -->|"If enabled"| Autocast
    Autocast --> Recipe
    Recipe --> Linear
```

Sources: [docs/fp8.md:60-70](), [docs/fp8.md:78-84]()

### Configuration Parameters

| Key | Values | Description |
|-----|--------|-------------|
| `fp8` | `hybrid`, `e4m3` | `e4m3` is standard for training; `hybrid` uses `e5m2` for gradients. |
| `fp8_recipe` | `tensorwise`, `blockwise` | `blockwise` (DeepSeek-style) provides better convergence for large models. |
| `fp8_param` | `true`, `false` | Whether to store weights in FP8. |

**Compatibility Note**: DeepSeek-style FP8 training requires **CUDA ≥ 12.9** and Hopper architecture [docs/fp8.md:71-84](). On Blackwell GPUs, BF16 training with FP8 generation is currently recommended [docs/fp8.md:16-16]().

---

## FP8 Generation (vLLM Backend)

NeMo RL integrates FP8 into the vLLM backend to accelerate the rollout phase. This includes monkey-patching vLLM to support specialized quantization features like DeepGemm.

### Implementation and Monkey-Patching
When `init_fp8` is called, NeMo RL applies several patches to vLLM components:
- **RayDistributedExecutor**: Patched to ensure all worker processes apply FP8 patches before model initialization [nemo_rl/models/generation/vllm/quantization/fp8.py:81-101]().
- **Weight Loading**: A custom `process_weights_after_loading` handles on-the-fly quantization of model weights to FP8 [nemo_rl/models/generation/vllm/quantization/fp8.py:120-132]().
- **Scaling Factors**: Supports power-of-2 scaling for weights and activations to improve quantization fidelity [nemo_rl/models/generation/vllm/quantization/fp8.py:134-143]().

### Configuration
FP8 generation is enabled via `policy.generation.vllm_cfg.precision: 'fp8'`. Users can also specify `num_last_layers_in_bf16` or `num_first_layers_in_bf16` to maintain precision in sensitive parts of the model [docs/fp8.md:45-53]().

Sources: [nemo_rl/models/generation/vllm/quantization/fp8.py:156-170](), [docs/fp8.md:18-34]()

---

## Quantization-Aware RL (QARL)

QARL integrates **NVIDIA Model Optimizer (ModelOpt)** to perform fake-quantized training. Unlike TransformerEngine FP8 which focuses on speed, QARL focuses on reducing quantization error for low-precision deployment (e.g., W4A4 or W4A16).

### QARL Workflow
1. **Initialization**: The model is quantized at start-up using a calibration dataset (e.g., `cnn_dailymail`) [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py:89-109]().
2. **Training**: The forward pass uses fake quantization, while the backward pass uses full precision with a Straight-Through Estimator (STE) [docs/guides/quantization-aware-rl.md:7-7]().
3. **Generation**: Quantizer states (amax values) are transferred to vLLM during weight refit to ensure consistent generation [docs/guides/quantization-aware-rl.md:3-3]().

### ModelOpt Integration Components

| Entity | Role |
|--------|------|
| `MegatronQuantPolicyWorker` | Handles ModelOpt state restoration and calibration during training [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py:47-77](). |
| `VllmQuantGenerationWorker` | Manages fake-quantized generation in vLLM [nemo_rl/modelopt/models/generation/vllm_quant_worker.py:44-55](). |
| `FakeQuantWorker` | vLLM worker subclass that runs a calibration prolog with dummy data before loading real weights [nemo_rl/modelopt/models/generation/vllm_quant_patch.py:103-118](). |

Sources: [docs/guides/quantization-aware-rl.md:1-20](), [nemo_rl/modelopt/models/policy/workers/utils.py:94-115]()

---

## Weight Synchronization and Refit

During RL training, generation weights are updated from the training policy. This requires precision conversion:

1. **Extraction**: BF16 weights and ModelOpt amax values are extracted from the policy worker.
2. **Quantization**: For standard FP8, `load_weights` quantizes weights on-the-fly [docs/fp8.md:31-33](). For QARL, `input_amax_loader` updates vLLM quantizers with real amax values from the training actor [nemo_rl/modelopt/models/generation/vllm_quant_patch.py:41-46]().
3. **Refit**: The updated weights and scales are applied to the generation backend to ensure rollouts reflect the latest policy state.

Sources: [nemo_rl/models/generation/vllm/quantization/fp8.py:121-132](), [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py:145-161]()

---

## Performance and Accuracy

### Convergence
Experiments with Llama-3.1-8B GRPO show that enabling FP8 rollout and training results in a **15%-25% decrease in step time** while validation accuracy curves match the BF16 baseline for at least 1000 steps [docs/fp8.md:87-97]().

### Verified QARL Recipes
| Workflow | Quantization | Recipe | Status |
|----------|--------------|--------|--------|
| QA-Distillation | W4A4 | `NVFP4_DEFAULT_CFG` | ✅ Converges |
| QA-GRPO | W4A16 | `nvfp4_a16.yaml` | ✅ Converges |
| QA-GRPO | W4A4 | `NVFP4_DEFAULT_CFG` | ⚠️ Known issues |

Sources: [docs/guides/quantization-aware-rl.md:11-23](), [docs/fp8.md:95-96]()

---

# Page: Logging and Monitoring

# Logging and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/grpo-deepscaler.md](docs/guides/grpo-deepscaler.md)
- [examples/configs/grpo_sliding_puzzle.yaml](examples/configs/grpo_sliding_puzzle.yaml)
- [examples/configs/sft_openmathinstruct2.yaml](examples/configs/sft_openmathinstruct2.yaml)
- [nemo_rl/algorithms/loss/loss_functions.py](nemo_rl/algorithms/loss/loss_functions.py)
- [nemo_rl/algorithms/utils.py](nemo_rl/algorithms/utils.py)
- [nemo_rl/utils/flops_formulas.py](nemo_rl/utils/flops_formulas.py)
- [nemo_rl/utils/flops_tracker.py](nemo_rl/utils/flops_tracker.py)
- [nemo_rl/utils/logger.py](nemo_rl/utils/logger.py)
- [tests/json_dump_tb_logs.py](tests/json_dump_tb_logs.py)
- [tests/test_suites/llm/grpo-deepscaler-1.5b-16K.sh](tests/test_suites/llm/grpo-deepscaler-1.5b-16K.sh)
- [tests/test_suites/llm/grpo-deepscaler-1.5b-1n4g-8K.sh](tests/test_suites/llm/grpo-deepscaler-1.5b-1n4g-8K.sh)
- [tests/test_suites/llm/grpo-deepscaler-1.5b-24K.sh](tests/test_suites/llm/grpo-deepscaler-1.5b-24K.sh)
- [tests/test_suites/llm/grpo-deepscaler-1.5b-8K.sh](tests/test_suites/llm/grpo-deepscaler-1.5b-8K.sh)
- [tests/test_suites/llm/grpo-gspo-deepscaler-1.5b-8K.sh](tests/test_suites/llm/grpo-gspo-deepscaler-1.5b-8K.sh)
- [tests/unit/algorithms/test_loss_functions.py](tests/unit/algorithms/test_loss_functions.py)
- [tests/unit/algorithms/test_utils.py](tests/unit/algorithms/test_utils.py)
- [tests/unit/utils/test_flops_counter.py](tests/unit/utils/test_flops_counter.py)
- [tests/unit/utils/test_flops_tracker.py](tests/unit/utils/test_flops_tracker.py)
- [tests/unit/utils/test_logger.py](tests/unit/utils/test_logger.py)
- [tools/code_snapshot.sh](tools/code_snapshot.sh)

</details>



## Purpose and Scope

This page documents the logging and monitoring infrastructure in NeMo RL, including the unified `Logger` interface, experiment tracking backends (WandB, TensorBoard, MLflow, SwanLab), automated GPU monitoring, and specialized tools like the FLOPs tracker and TensorBoard event redaction. The system is designed to provide consistent metric tracking across distributed Ray workers and various training algorithms.

For information about checkpointing and model saving, see [8.3 Checkpointing System](). For Ray cluster management and debugging, see [9.3 Interactive Development and Debugging]().

---

## Logger Architecture

NeMo RL uses a centralized `Logger` class that abstracts multiple experiment tracking backends. All training algorithms (GRPO, SFT, DPO, etc.) interface with this common wrapper, ensuring that metrics are synchronized across all enabled platforms.

### Logger Interface and Core Classes

The logging system is built around an abstract base class `LoggerInterface` [[nemo_rl/utils/logger.py:103-132]()] which defines the contract for all backends. The main `Logger` class [[nemo_rl/utils/logger.py:341-532]()] acts as a dispatcher, maintaining a list of active backend instances.

**Key Components**:
- **`LoggerInterface`**: Defines `log_metrics`, `log_hyperparams`, `log_histogram`, and `log_plot` [[nemo_rl/utils/logger.py:106-130]()].
- **`Logger`**: The primary user-facing class. It handles the logic for enabling/disabling backends based on the `LoggerConfig` [[nemo_rl/utils/logger.py:341-377]()].
- **Backend Implementations**:
    - `WandbLogger` [[nemo_rl/utils/logger.py:224-280]()]
    - `TensorboardLogger` [[nemo_rl/utils/logger.py:133-223]()]
    - `MLflowLogger` [[nemo_rl/utils/logger.py:281-340]()]
    - `SwanlabLogger` [[nemo_rl/utils/logger.py:533-591]()]

### Configuration Schema

The logger is configured via the `LoggerConfig` TypedDict [[nemo_rl/utils/logger.py:81-94]()].

| Field | Type | Description |
|-------|------|-------------|
| `log_dir` | `str` | Base directory for local logs and artifacts. |
| `wandb_enabled` | `bool` | Toggle for Weights & Biases integration. |
| `tensorboard_enabled` | `bool` | Toggle for TensorBoard event generation. |
| `mlflow_enabled` | `bool` | Toggle for MLflow tracking. |
| `swanlab_enabled` | `bool` | Toggle for SwanLab integration. |
| `monitor_gpus` | `bool` | Enable background GPU metric collection. |
| `gpu_monitoring` | `GPUMonitoringConfig` | Intervals for collection and flushing [[nemo_rl/utils/logger.py:76-79]()]. |
| `num_val_samples_to_print`| `int` | Number of validation samples to pretty-print to console. |

**Sources**: [[nemo_rl/utils/logger.py:76-132]()], [[nemo_rl/utils/logger.py:341-377]()], [[examples/configs/grpo_sliding_puzzle.yaml:60-81]()]

---

## Code Entity Space: Logger Mapping

The following diagram maps the high-level logging concepts to the specific classes and functions in the codebase.

```mermaid
graph TD
    subgraph "Public API (nemo_rl/utils/logger.py)"
        LoggerClass["class Logger"]
        LogMetrics["Logger.log_metrics()"]
        LogHParams["Logger.log_hyperparams()"]
    end

    subgraph "Internal Interfaces"
        Interface["abstract class LoggerInterface"]
        TB["class TensorboardLogger"]
        WB["class WandbLogger"]
        ML["class MLflowLogger"]
        SL["class SwanlabLogger"]
    end

    subgraph "Data Structures"
        LConfig["TypedDict LoggerConfig"]
        WConfig["TypedDict WandbConfig"]
        TConfig["TypedDict TensorboardConfig"]
    end

    LoggerClass -- "implements" --> Interface
    TB -- "implements" --> Interface
    WB -- "implements" --> Interface
    ML -- "implements" --> Interface
    SL -- "implements" --> Interface

    LoggerClass -- "uses" --> LConfig
    LConfig -- "contains" --> WConfig
    LConfig -- "contains" --> TConfig
    
    LogMetrics -- "iterates" --> Interface
```

**Sources**: [[nemo_rl/utils/logger.py:53-132]()], [[nemo_rl/utils/logger.py:341-359]()]

---

## GPU Monitoring and Metrics

NeMo RL provides integrated GPU monitoring that polls metrics from Ray nodes and logs them to the active backends.

### Background Monitoring
When `monitor_gpus` is enabled [[examples/configs/grpo_sliding_puzzle.yaml:67]()], the `Logger` initializes a `RayGpuMonitorLogger` [[nemo_rl/utils/logger.py:592-700]()]. This component runs a background thread that:
1.  **Collects**: Queries Ray's internal metrics (which pull from NVML) at the `collection_interval` [[nemo_rl/utils/logger.py:650-670]()].
2.  **Aggregates**: Stores time-series data for GPU utilization and memory.
3.  **Flushes**: Sends the aggregated metrics to the loggers at the `flush_interval` [[nemo_rl/utils/logger.py:672-690]()].

### Tracked GPU Metrics
- `gpu_utilization_percent`: Compute utilization.
- `gpu_memory_used_bytes`: Current memory allocation.
- `gpu_memory_total_bytes`: Total available memory.

**Sources**: [[nemo_rl/utils/logger.py:592-700]()], [[examples/configs/grpo_sliding_puzzle.yaml:79-81]()]

---

## FLOPs Tracking

NeMo RL includes a theoretical FLOPs (Floating Point Operations) tracker to measure training efficiency (TFLOPS/GPU) independently of the training backend.

### Implementation Details
The `FLOPTracker` class [[nemo_rl/utils/flops_tracker.py:142-181]()] calculates operations based on model architecture and batch statistics.

- **Formula Selection**: The system automatically maps model configurations (Llama, Qwen2, Qwen3, DeepSeek-V3) to their respective FLOP formulas [[nemo_rl/utils/flops_tracker.py:43-101]()].
- **Hardware Reference**: It maintains a registry of theoretical peak performance for various NVIDIA GPUs (A100, H100, H200, B200, GB200) in different precisions (BF16, FP32, TF32) [[nemo_rl/utils/flops_tracker.py:114-129]()].
- **Usage**:
    - `track(n_samples, padded_seq_len)`: Accumulates FLOPs for a specific training step [[nemo_rl/utils/flops_tracker.py:161-175]()].
    - `get_theoretical_tflops(device_name, model_dtype)`: Retrieves peak hardware capability for MFU (Model Flops Utilization) calculations [[nemo_rl/utils/flops_tracker.py:132-140]()].

**Sources**: [[nemo_rl/utils/flops_tracker.py:43-175]()], [[nemo_rl/utils/flops_formulas.py:72-210]()]

---

## TensorBoard Event Redaction

To facilitate safe sharing of training logs (e.g., for release runs), NeMo RL provides a tool to redact sensitive information from TensorBoard event files.

### `copy_tbevent_maybe_redact.py`
This utility processes `.tfevents` files to remove potentially sensitive paths or hostnames.

- **Detection**: `check_needs_redaction` scans HParams for string values starting with `/` (typically absolute paths).
- **Redaction**: `redact_hparams_and_write` recreates the event file, replacing sensitive strings with `[REDACTED]` while preserving all scalar metrics and other summaries.
- **Automation**: Release scripts use this tool to prepare public log artifacts, also redacting hostnames from the filenames themselves.

**Sources**: [[nemo_rl/utils/logger.py:133-223]()]

---

## Validation and Pretty Logging

For human-in-the-loop monitoring, the logger supports formatting LLM message logs for terminal display.

### Implementation
- **`print_message_log_samples`**: This function [[nemo_rl/utils/logger.py:743-811]()] uses the `rich` library to create panels showing the "Prompt", "Response", and "Reward/Metrics" for validation samples.
- **Configuration**: The `num_val_samples_to_print` parameter in `LoggerConfig` determines how many samples from the validation batch are rendered to the console [[nemo_rl/utils/logger.py:93]()].

```mermaid
sequenceDiagram
    participant V as Validator
    participant L as Logger
    participant R as RichConsole
    
    V->>L: log_metrics(val_metrics, step, prefix="val")
    Note over L: Check num_val_samples_to_print > 0
    L->>L: extract_samples(val_metrics)
    L->>R: print_message_log_samples(samples)
    R-->>Console: Rendered Panels (Prompt/Response)
```

**Sources**: [[nemo_rl/utils/logger.py:743-811]()], [[examples/configs/grpo_sliding_puzzle.yaml:62]()]

---

## Ray Dashboard Usage

The Ray Dashboard serves as the primary real-time monitoring tool for infrastructure-level health.

- **Access**: Typically hosted on port 8265 [[tests/test_suites/llm/grpo-deepscaler-1.5b-8K.sh:29]()].
- **Resource Monitoring**: Provides per-node and per-worker breakdown of CPU, GPU, and Object Store memory usage.
- **Actor Tracking**: Allows monitoring the status of distributed actors.
- **Log Aggregation**: Aggregates `stdout`/`stderr` from all distributed workers into a single searchable interface [[tests/test_suites/llm/grpo-deepscaler-1.5b-24K.sh:36]()].

**Sources**: [[tests/test_suites/llm/grpo-deepscaler-1.5b-8K.sh:29]()], [[tests/test_suites/llm/grpo-deepscaler-1.5b-24K.sh:36]()]

---

# Page: Speculative Decoding and Advanced Optimizations

# Speculative Decoding and Advanced Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/router-replay.md](docs/guides/router-replay.md)
- [nemo_rl/models/megatron/draft/eagle.py](nemo_rl/models/megatron/draft/eagle.py)
- [nemo_rl/models/megatron/draft/hidden_capture.py](nemo_rl/models/megatron/draft/hidden_capture.py)
- [nemo_rl/models/megatron/draft/utils.py](nemo_rl/models/megatron/draft/utils.py)
- [nemo_rl/models/megatron/router_replay.py](nemo_rl/models/megatron/router_replay.py)
- [nemo_rl/models/megatron/setup.py](nemo_rl/models/megatron/setup.py)
- [nemo_rl/models/policy/__init__.py](nemo_rl/models/policy/__init__.py)
- [nemo_rl/models/policy/interfaces.py](nemo_rl/models/policy/interfaces.py)
- [nemo_rl/models/policy/lm_policy.py](nemo_rl/models/policy/lm_policy.py)
- [nemo_rl/models/policy/workers/megatron_policy_worker.py](nemo_rl/models/policy/workers/megatron_policy_worker.py)
- [nemo_rl/utils/r3_trace.py](nemo_rl/utils/r3_trace.py)
- [tests/test_suites/nightly.txt](tests/test_suites/nightly.txt)
- [tests/unit/models/generation/test_vllm_spec_decode_clamp.py](tests/unit/models/generation/test_vllm_spec_decode_clamp.py)
- [tests/unit/models/megatron/test_draft_grad_norm_group.py](tests/unit/models/megatron/test_draft_grad_norm_group.py)
- [tests/unit/models/megatron/test_eagle_qkv_layout.py](tests/unit/models/megatron/test_eagle_qkv_layout.py)
- [tests/unit/models/megatron/test_megatron_setup.py](tests/unit/models/megatron/test_megatron_setup.py)
- [tests/unit/models/megatron/test_router_replay.py](tests/unit/models/megatron/test_router_replay.py)
- [tests/unit/models/policy/test_megatron_worker.py](tests/unit/models/policy/test_megatron_worker.py)
- [tests/unit/test_recipes_and_test_suites.py](tests/unit/test_recipes_and_test_suites.py)

</details>



This page documents advanced performance optimizations in NeMo RL, focusing on **Eagle3 speculative decoding** for accelerated inference during training and the **Muon optimizer** for enhanced sample efficiency in the Megatron backend.

## Eagle3 Speculative Decoding

Speculative decoding is a technique to accelerate LLM inference by using a smaller, faster "draft" model to predict multiple future tokens, which are then validated in parallel by the larger "target" model. NeMo RL implements **Eagle3**, a state-of-the-art speculative decoding method that uses a lightweight autoregressive head for draft generation.

### Architecture and Data Flow

In NeMo RL, Eagle3 can be used during the rollout phase of RL training (e.g., GRPO) to speed up trajectory generation. The system supports both using a pre-trained draft model and further training the draft model during the RL process (Online Draft Training).

#### Component Interaction
The following diagram shows how the draft model is integrated into the policy and generation backends:

**Eagle3 Integration Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P["Prompt Tokens"]
        G["Generated Trajectory"]
    end

    subgraph "Code Entity Space"
        direction TB
        PC["PolicyConfig [nemo_rl/models/policy/__init__.py]"]
        DC["DraftConfig [nemo_rl/models/policy/__init__.py]"]
        VLLM["vLLM Generation Backend"]
        MGT["MegatronPolicyWorker [nemo_rl/models/policy/workers/megatron_policy_worker.py]"]
        
        PC --> DC
        DC -->|Speculative Config| VLLM
        DC -->|Draft Loss Weight| MGT
    end

    P --> VLLM
    VLLM -->|Eagle3 Verification| G
    MGT -->|Update Weights| DC
```
Sources: [nemo_rl/models/policy/__init__.py:237-253](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:139-145](), [nemo_rl/models/megatron/setup.py:81-85](), [tests/test_suites/nightly.txt:22]()

### Configuration
To enable Eagle3, the `DraftConfig` must be populated within the `PolicyConfig` [nemo_rl/models/policy/__init__.py:237-253](). Key parameters include:
*   `model_name`: The path or HuggingFace ID of the draft model [nemo_rl/models/policy/__init__.py:240]().
*   `loss_weight`: Enables online training of the draft model by adding its loss to the total training objective [nemo_rl/models/policy/__init__.py:241]().
*   `vllm_kwargs`: Specific settings for the vLLM engine, including the number of speculative tokens [tests/test_suites/nightly.txt:22]().

The `Policy` class checks for `draft_enabled` and ensures it's only used with the Megatron backend and without sequence packing [nemo_rl/models/policy/lm_policy.py:120-137]().

### Online Draft Training
NeMo RL supports training the draft model simultaneously with the main policy. This ensures the draft model stays aligned with the evolving target model distribution during RL.
*   The draft model is built using `build_draft_model` [nemo_rl/models/megatron/setup.py:82]().
*   The system checks for attached draft models using `get_attached_draft_model` [nemo_rl/models/megatron/setup.py:84]().
*   During training, the `MegatronPolicyWorker` handles the model state which can include draft parameters [nemo_rl/models/policy/workers/megatron_policy_worker.py:71-72]().
*   The `_EagleModelLayout` class in `nemo_rl/models/megatron/draft/utils.py` detects the structure of the Eagle model from its state dictionary, identifying layers, norms, and the LM head [nemo_rl/models/megatron/draft/utils.py:93-174](). This is crucial for correctly loading and manipulating draft model weights.
*   The `_interleave_qkv` function handles reordering QKV weights from HuggingFace format to Megatron's interleaved layout, which is necessary for GQA models [nemo_rl/models/megatron/draft/utils.py:184-201]().

Sources: [nemo_rl/models/policy/__init__.py:237-253](), [nemo_rl/models/megatron/setup.py:81-85](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:71-72](), [nemo_rl/models/policy/lm_policy.py:120-137](), [nemo_rl/models/megatron/draft/utils.py:93-174](), [nemo_rl/models/megatron/draft/utils.py:184-201]()

---

## Muon Optimizer

**Muon (MomentUm Orthogonalized by Newton-schulz)** is an advanced optimizer that achieves higher sample efficiency than AdamW by applying Newton-Schulz orthogonalization to momentum-based updates.

### Requirements and Support
*   **Backend**: Muon is currently supported within the **Megatron backend** [nemo_rl/models/policy/__init__.py:173-174]().
*   **Restrictions**: When using advanced optimizers in Megatron, users configure `use_distributed_optimizer` and `use_precision_aware_optimizer` [nemo_rl/models/policy/__init__.py:188-189]().

### Implementation Details
Muon is typically applied to linear layers. In NeMo RL, the optimizer setup is handled during the Megatron initialization phase. The `setup_optimizer` function from `megatron.bridge.training.optim` is responsible for configuring the optimizer based on the provided `OptimizerConfig` [nemo_rl/models/megatron/setup.py:55]().

**Optimizer Data Flow**
```mermaid
graph LR
    subgraph "Code Entity Space"
        MOC["MegatronOptimizerConfig [nemo_rl/models/policy/__init__.py]"]
        SO["setup_optimizer [megatron.bridge.training.optim]"]
        MGT_SETUP["setup_model_and_optimizer [nemo_rl/models/megatron/setup.py]"]
    end

    MOC -->|optimizer: dist_muon| MGT_SETUP
    MGT_SETUP -->|OptimizerConfig| SO
    SO -->|Orthogonalized Updates| Weights["Model Weights"]
```
Sources: [nemo_rl/models/policy/__init__.py:173-196](), [nemo_rl/models/megatron/setup.py:48-51](), [nemo_rl/models/megatron/setup.py:55]()

### Configuration Example
The optimizer is configured within the `megatron_cfg` block of the policy:

```yaml
policy:
  megatron_cfg:
    optimizer:
      optimizer: "dist_muon"
      lr: 5.0e-7
      use_distributed_optimizer: false
      use_precision_aware_optimizer: true
```
Sources: [nemo_rl/models/policy/__init__.py:173-196](), [tests/test_suites/nightly.txt:22]()

---

## Other Performance Optimizations

### Sequence Packing
Sequence packing significantly improves throughput by concatenating multiple short sequences into a single batch, minimizing padding tokens.
*   **Fusion**: The `fuse_loss` parameter allows for memory-efficient loss calculation on packed sequences [tests/test_suites/nightly.txt:22]().
*   **Alignment**: The `make_sequence_length_divisible_by` parameter ensures compatibility with Tensor Parallelism and Context Parallelism requirements [tests/test_suites/nightly.txt:22]().
*   The `_model_self_packs_for_cp` and `_model_self_packs_mtp_loss_mask` functions in `megatron_policy_worker.py` detect if a model handles sequence packing and multi-turn loss mask packing internally, which affects how NeMo-RL prepares input data [nemo_rl/models/policy/workers/megatron_policy_worker.py:139-168](). This is important for models like mbridge VLM wrappers.

Sources: [tests/test_suites/nightly.txt:22](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:139-168]()

### Fusion Kernels
For Megatron-based training, several fusion optimizations are available:
*   **RoPE Fusion**: Controlled via `apply_rope_fusion` [tests/test_suites/nightly.txt:22]().
*   **Linear CE Fusion**: The system can patch GPT models to use fused linear cross-entropy via `patch_gpt_model_forward_for_linear_ce_fusion` [nemo_rl/models/megatron/setup.py:71]().
*   **MoE Grouped GEMM**: Optimizes Mixture-of-Experts execution via `moe_grouped_gemm` [tests/test_suites/nightly.txt:22]().
*   **Router Replay**: For MoE models, `router_replay` can be enabled to reuse expert routing decisions from a previous forward pass, reducing computation. This requires vLLM generation and the Megatron backend [nemo_rl/models/megatron/router_replay.py:39-70](). The `_should_use_router_replay` function in `megatron_policy_worker.py` determines if router replay should be active for a given batch [nemo_rl/models/policy/workers/megatron_policy_worker.py:118-135]().

Sources: [nemo_rl/models/megatron/setup.py:71](), [tests/test_suites/nightly.txt:22](), [nemo_rl/models/megatron/router_replay.py:39-70](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:118-135]()

### Memory Management
*   **Empty Unused Memory**: The `empty_unused_memory_level` knob controls how aggressively the worker calls `torch.cuda.empty_cache()` to prevent OOM during the transition between generation and training [nemo_rl/models/policy/workers/megatron_policy_worker.py:68]().
*   **Optimizer Offloading**: Support for `optimizer_cpu_offload` to save VRAM for large model training [nemo_rl/models/policy/__init__.py:192](). The `_force_sync_optimizer_fp32_from_model` function ensures that when `HybridDeviceOptimizer` is used with CPU offloading, the FP32 master copies of parameters are correctly synchronized from the BF16 model parameters after a checkpoint load, preventing training divergence [nemo_rl/models/megatron/setup.py:138-167]().
*   **FP32 Logits Deferral**: The `defer_fp32_logits` option allows keeping logits in lower precision longer to save memory [tests/test_suites/nightly.txt:22]().
*   **Refit Tensor Size Estimation**: The `_estimate_refit_tensor_size_in_bytes` function calculates the memory required for refitting tensors, accounting for export dtype, TP size, and EP size [nemo_rl/models/policy/workers/megatron_policy_worker.py:183-190](). This helps in managing memory during weight synchronization.
*   **Offload Before/After Refit**: The `offload_before_refit` and `offload_after_refit` methods in `MegatronPolicyWorkerImpl` manage GPU memory by finalizing async saves and moving models to/from CPU before and after refit operations, ensuring checkpoint tensor references are released and model storage is correctly handled [tests/unit/models/policy/test_megatron_worker.py:168-210]().

Sources: [nemo_rl/models/policy/__init__.py:192-205](), [nemo_rl/models/megatron/setup.py:138-167](), [tests/test_suites/nightly.txt:22](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:68](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:183-190](), [tests/unit/models/policy/test_megatron_worker.py:168-210]()

---

# Page: Quantization-Aware RL and ModelOpt

# Quantization-Aware RL and ModelOpt

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/quantization-aware-rl.md](docs/guides/quantization-aware-rl.md)
- [examples/modelopt/quant_configs/kv_cache_fp8.yaml](examples/modelopt/quant_configs/kv_cache_fp8.yaml)
- [examples/modelopt/quant_configs/kv_cache_nvfp4.yaml](examples/modelopt/quant_configs/kv_cache_nvfp4.yaml)
- [nemo_rl/modelopt/models/generation/vllm_quant_backend.py](nemo_rl/modelopt/models/generation/vllm_quant_backend.py)
- [nemo_rl/modelopt/models/generation/vllm_quant_worker.py](nemo_rl/modelopt/models/generation/vllm_quant_worker.py)
- [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py](nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py)
- [nemo_rl/modelopt/utils.py](nemo_rl/modelopt/utils.py)
- [nemo_rl/models/generation/__init__.py](nemo_rl/models/generation/__init__.py)
- [nemo_rl/models/generation/vllm/config.py](nemo_rl/models/generation/vllm/config.py)
- [nemo_rl/models/policy/utils.py](nemo_rl/models/policy/utils.py)
- [nemo_rl/utils/packed_tensor.py](nemo_rl/utils/packed_tensor.py)
- [tests/test_suites/disabled.txt](tests/test_suites/disabled.txt)
- [tests/unit/L0_Unit_Tests_Vllm_3.sh](tests/unit/L0_Unit_Tests_Vllm_3.sh)
- [tests/unit/models/generation/test_vllm_modelopt_real_quant_config.py](tests/unit/models/generation/test_vllm_modelopt_real_quant_config.py)
- [tests/unit/models/generation/test_vllm_quant_backend.py](tests/unit/models/generation/test_vllm_quant_backend.py)
- [tests/unit/models/policy/test_megatron_quant_worker.py](tests/unit/models/policy/test_megatron_quant_worker.py)
- [tests/unit/models/policy/test_utils.py](tests/unit/models/policy/test_utils.py)
- [tests/unit/utils/test_packed_tensor.py](tests/unit/utils/test_packed_tensor.py)

</details>



Quantization-Aware RL (QARL) integrates the **NVIDIA Model Optimizer (ModelOpt)** into the NeMo RL training loop to enable quantization-aware training (QAT) and generation for GRPO and Distillation workflows [docs/guides/quantization-aware-rl.md:3-3](). Unlike standard training where weights are in full precision, QARL applies fake quantization so that both the training policy forward pass and the vLLM rollout generation forward pass use quantized weights and activations [docs/guides/quantization-aware-rl.md:7-7]().

## System Overview

QARL bridges the gap between high-precision training and low-precision deployment by maintaining quantizer states (such as `amax` values) throughout the RL loop [docs/guides/quantization-aware-rl.md:3-3](). The policy backward pass remains in full precision, utilizing the **straight-through estimator (STE)** to propagate gradients through quantization nodes [docs/guides/quantization-aware-rl.md:7-7]().

### Data Flow and Lifecycle
1.  **Initialization**: The model is quantized at the start using a calibration dataset (e.g., `cnn_dailymail`) [docs/guides/quantization-aware-rl.md:42-43]().
2.  **Training**: `MegatronQuantPolicyWorker` handles the training loop, updating weights and quantizer states [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py:47-68]().
3.  **Refit**: During the weight refit phase, both trained weights and their associated `amax` buffers are transferred to the generation backend [docs/guides/quantization-aware-rl.md:3-3]().
4.  **Generation**: `VllmQuantGenerationWorker` uses the transferred `amax` values to perform fake-quantized generation [nemo_rl/modelopt/models/generation/vllm_quant_worker.py:44-55]() or real-quantized generation if configured [docs/guides/quantization-aware-rl.md:12-13]().

### Component Architecture
The following diagram illustrates the relationship between the QARL-specific policy workers and the generation backend.

**QARL Entity Relationship**
```mermaid
graph TD
    subgraph "Training Plane (Megatron-Bridge)"
        A[MegatronQuantPolicyWorker] -- "uses" --> B[quantize_model()]
        A -- "manages" --> C[ModelOpt Quantizers (amax)]
        B -- "calls" --> D[mtq.quantize]
    end

    subgraph "Generation Plane (vLLM)"
        E[VllmQuantGenerationWorker] -- "spawns" --> F[FakeQuantWorker]
        F -- "runs" --> G[_fakequant_run_prolog_worker]
        G -- "disables" --> H[Weight Quantizers (for CUDA Graphs)]
    end

    A -- "Refit (Weights + amax)" --> E
```
Sources: [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py:47-68](), [nemo_rl/modelopt/models/generation/vllm_quant_worker.py:44-55](), [nemo_rl/modelopt/models/generation/vllm_quant_patch.py:73-101]()

---

## Key Classes and Implementation

### MegatronQuantPolicyWorker
Located in `nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py`, this class extends the base `MegatronPolicyWorkerImpl` to support ModelOpt-driven quantization [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py:47-47]().

*   **`_quantize(model)`**: Invokes the calibration process using `quantize_model` from the utility module [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py:209-211]().
*   **`_restore_modelopt_state_pre_load`**: Ensures that if a checkpoint contains ModelOpt state, the quantizers are properly resumed before weights are loaded [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py:175-177]().
*   **`_patch_validate_model_paths`**: Redirects model paths to include a `_modelopt_` suffix when handling teacher/student models in distillation to avoid path collisions [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py:170-171](). This also includes a hash of the quantization configuration to prevent reusing caches from different quantization setups [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py:53-74]().

### VllmQuantGenerationWorker
This worker, defined in `nemo_rl/modelopt/models/generation/vllm_quant_worker.py`, extends `VllmInternalWorkerExtension` to handle quantized models for generation. It supports both fake-quant and real-quant rollouts.

*   **Fake-quant rollout**: The default behavior when `policy.generation.quant_cfg` is set. vLLM receives folded full-precision weights and runs fake-quantized layers [docs/guides/quantization-aware-rl.md:10-11]().
*   **Real-quant rollout**: Enabled with `policy.generation.real_quant: true`. vLLM is initialized with ModelOpt NVFP4 kernels and receives packed NVFP4 weights plus scale tensors during every refit [docs/guides/quantization-aware-rl.md:12-13]().
    *   **`_w13_num_shards_from_state_dict_info`**: Validates fused-MoE families and resolves their W13 layout for proper sharding [nemo_rl/modelopt/models/generation/vllm_quant_backend.py:64-138]().
    *   **`_batch_fused_modelopt_moe_weights`**: Maps fused ModelOpt payloads to vLLM per-projection checkpoint names, handling batched and scalar views for weights and scales [nemo_rl/modelopt/models/generation/vllm_quant_backend.py:140-200]().
    *   **`packed_broadcast_producer` / `packed_broadcast_consumer`**: These functions in `nemo_rl/utils/packed_tensor.py` are used for efficient transfer of packed tensors during refit, especially for real-quantization [nemo_rl/utils/packed_tensor.py:39-110](), [nemo_rl/utils/packed_tensor.py:112-200]().

Sources: [nemo_rl/modelopt/models/policy/workers/megatron_quant_policy_worker.py:47-109](), [nemo_rl/modelopt/models/generation/vllm_quant_worker.py:44-55](), [nemo_rl/modelopt/models/generation/vllm_quant_backend.py:64-200](), [nemo_rl/utils/packed_tensor.py:39-200]()

---

## Workflows: QA-GRPO and QA-Distillation

### QA-GRPO
QA-GRPO extends standard GRPO by adding quantization parameters to the policy configuration. It has been validated with **W4A16** (NVFP4 weights, native activations) for convergence [docs/guides/quantization-aware-rl.md:18-18]().

**Configuration Example:**
```yaml
# examples/modelopt/qa_grpo_llama8b_megatron.v2.yaml
defaults: "../configs/grpo_math_8B_megatron.yaml"

policy:
  quant_cfg: "examples/modelopt/quant_configs/nvfp4_a16.yaml"
  quant_calib_data: "cnn_dailymail"
  quant_calib_size: 512
  quant_batch_size: 1
  quant_sequence_length: 2048

  generation:
    quant_cfg: "examples/modelopt/quant_configs/nvfp4_a16.yaml"
```
Sources: [docs/guides/quantization-aware-rl.md:40-53]()

### QA-Distillation (QAD)
QAD performs on-policy distillation where the student is quantized (e.g., **W4A4**) and the teacher remains in full precision. This allows the student to recover accuracy lost during quantization [docs/guides/quantization-aware-rl.md:84-86]().

**QAD Execution Flow**
```mermaid
sequenceDiagram
    participant T as Teacher (FP16/BF16)
    participant S as Student (W4A4 Fake Quant)
    participant E as Environment
    
    S->>E: Generate Rollouts (Fake Quantized)
    E->>S: Rewards/Trajectories
    T->>S: Logits/Distillation Loss (Full Precision)
    S->>S: Optimizer.step() (Update Weights + amax)
```
Sources: [docs/guides/quantization-aware-rl.md:84-103](), [examples/modelopt/qa_distillation_math_megatron.yaml]()

---

## Quantization Formats and Configs

The `resolve_quant_cfg` function handles the resolution of quantization settings [nemo_rl/modelopt/utils.py:23-23](). It supports three types of inputs:
1.  **Built-in Constants**: e.g., `NVFP4_DEFAULT_CFG`, `FP8_DEFAULT_CFG` [nemo_rl/modelopt/utils.py:28-29]().
2.  **Built-in PTQ Recipes**: Named recipes from the ModelOpt library (e.g., `general/ptq/nvfp4_default-fp8_kv`) [nemo_rl/modelopt/utils.py:30-31]().
3.  **Custom YAML Paths**: Absolute paths to user-defined YAML files [nemo_rl/modelopt/utils.py:32-33]().

| Feature | TransformerEngine FP8 | QARL (ModelOpt) |
|---|---|---|
| **Primary Goal** | Throughput/Speedup | Quantization Accuracy Recovery |
| **Quantization Type** | Real FP8 | Fake Quantization (Simulated) / Real NVFP4 |
| **Supported Precision** | FP8 (E4M3/Hybrid) | NVFP4, INT8, etc. |
| **Linear Layer** | TE-native FP8 | Standard + Quant Nodes |

Sources: [nemo_rl/modelopt/utils.py:23-48](), [docs/guides/quantization-aware-rl.md:136-145](), [docs/guides/quantization-aware-rl.md:12-13]()

### Simulated KV-Cache Quantization
QARL can apply ModelOpt fake quantization to attention K/V tensors in both the Megatron policy and vLLM rollout model. This requires using the same quantization recipe for both workers to transfer calibrated K/V `amax` values [docs/guides/quantization-aware-rl.md:35-38]().

**Example KV-only configs:**
*   `kv_cache_fp8.yaml`: FP8 E4M3 K/V fake quantization with constant `amax` [examples/modelopt/quant_configs/kv_cache_fp8.yaml]().
*   `kv_cache_nvfp4.yaml`: calibrated NVFP4 K/V fake quantization with dynamic per-block scales and a calibrated global `amax` [examples/modelopt/quant_configs/kv_cache_nvfp4.yaml]().

Sources: [docs/guides/quantization-aware-rl.md:35-62](), [examples/modelopt/quant_configs/kv_cache_fp8.yaml](), [examples/modelopt/quant_configs/kv_cache_nvfp4.yaml]()

---

## Exporting to HuggingFace

Once training is complete, the quantized Megatron checkpoint must be converted to a real low-precision HuggingFace format for production use. NeMo RL provides a wrapper script for this purpose [examples/modelopt/export_quantized_to_hf.py:15-20]().

**Export Steps:**
1.  Identify the policy weight directory (e.g., `step_1/policy/weights`) [tests/test_suites/disabled.txt:6-7]().
2.  Run the export script which delegates to **Megatron-Bridge** [examples/modelopt/export_quantized_to_hf.py:37-44]().
3.  The output includes `safetensors` with actual low-precision weights and a `config.json` compatible with HuggingFace [tests/test_suites/disabled.txt:6-7]().

Sources: [examples/modelopt/export_quantized_to_hf.py:1-48](), [tests/test_suites/disabled.txt:6-7]()

---

# Page: Data Plane and TransferQueue

# Data Plane and TransferQueue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/grpo_math_1B.yaml](examples/configs/grpo_math_1B.yaml)
- [nemo_rl/algorithms/grpo.py](nemo_rl/algorithms/grpo.py)
- [nemo_rl/algorithms/grpo_sync.py](nemo_rl/algorithms/grpo_sync.py)
- [nemo_rl/algorithms/loss/interfaces.py](nemo_rl/algorithms/loss/interfaces.py)
- [nemo_rl/data_plane/adapters/transfer_queue.py](nemo_rl/data_plane/adapters/transfer_queue.py)
- [nemo_rl/data_plane/column_io.py](nemo_rl/data_plane/column_io.py)
- [nemo_rl/data_plane/interfaces.py](nemo_rl/data_plane/interfaces.py)
- [nemo_rl/data_plane/schema.py](nemo_rl/data_plane/schema.py)
- [nemo_rl/data_plane/worker_mixin.py](nemo_rl/data_plane/worker_mixin.py)
- [nemo_rl/models/policy/tq_policy.py](nemo_rl/models/policy/tq_policy.py)
- [tests/unit/algorithms/test_grpo.py](tests/unit/algorithms/test_grpo.py)
- [tests/unit/data_plane/README.md](tests/unit/data_plane/README.md)
- [tests/unit/data_plane/conftest.py](tests/unit/data_plane/conftest.py)
- [tests/unit/data_plane/test_codec_mooncake.py](tests/unit/data_plane/test_codec_mooncake.py)
- [tests/unit/data_plane/test_kvbatchmeta.py](tests/unit/data_plane/test_kvbatchmeta.py)
- [tests/unit/data_plane/test_seqpack_equivalence.py](tests/unit/data_plane/test_seqpack_equivalence.py)
- [tests/unit/data_plane/test_tq_lifecycle.py](tests/unit/data_plane/test_tq_lifecycle.py)
- [tests/unit/models/policy/test_megatron_split_parity.py](tests/unit/models/policy/test_megatron_split_parity.py)
- [tests/unit/models/policy/test_megatron_split_state.py](tests/unit/models/policy/test_megatron_split_state.py)
- [tests/unit/models/policy/test_split_api_wrappers.py](tests/unit/models/policy/test_split_api_wrappers.py)
- [tests/unit/reference_configs/grpo_math_1B.yaml](tests/unit/reference_configs/grpo_math_1B.yaml)

</details>



The Data Plane is an abstraction layer in NeMo RL designed to decouple bulk tensor storage and transport from the training control logic. Its primary implementation, the **TransferQueue (TQ)**, provides a high-performance backend for large-scale RL training, enabling efficient data movement between rollout workers and training nodes while minimizing driver-side memory bottlenecks.

## Overview and Purpose

In standard RL training loops, the driver often acts as a bottleneck by receiving large batches of rollout data (tensors) from Ray actors before redistributing them to training workers. The Data Plane architecture solves this by:
1.  **Offloading Bulk Tensors**: Moving large tensors (e.g., `input_ids`, `logprobs`, `advantages`) directly from rollout actors to TQ storage [nemo_rl/experience/sync_rollout_actor.py:25-29]().
2.  **Metadata-Only Orchestration**: The driver only handles small metadata objects (`KVBatchMeta`), significantly reducing its memory footprint [nemo_rl/experience/sync_rollout_actor.py:21-23]().
3.  **Multi-Node Scaling**: Utilizing the **Mooncake** transfer engine for high-bandwidth, multi-node tensor transfers [nemo_rl/data_plane/adapters/transfer_queue.py:107-112]().

Sources: [nemo_rl/experience/sync_rollout_actor.py:14-35](), [nemo_rl/data_plane/interfaces.py:60-72]().

---

## Architecture and Data Flow

The system operates on a "Put-Claim-Get" lifecycle. Rollout actors "put" bulk data into TQ; the driver "claims" metadata to organize batches; and training workers "get" the specific shards they need for computation.

### System Entity Mapping

The following diagram maps high-level system components to their specific code entities and data structures.

**Diagram: Data Plane Code Entity Map**
```mermaid
graph TD
    subgraph "Control Plane (Driver)"
        D["grpo_train_sync"] -- "manages" --> TQP["TQPolicy"]
        TQP -- "claims" --> KVM["KVBatchMeta"]
    end

    subgraph "Rollout Plane (Ray Actors)"
        SRA["SyncRolloutActor"] -- "writes" --> KFW["kv_first_write"]
        KFW -- "seeds" --> TQ["TransferQueue (TQ)"]
    end

    subgraph "Training Plane (FSDP/Megatron Workers)"
        DPC["DataPlaneClient"] -- "fetches" --> H["get_data / get_samples"]
        H -- "materializes" --> BDD["BatchedDataDict"]
    end

    TQ -. "Bulk Tensors" .-> DPC
    KVM -. "Metadata" .-> TQP
```
Sources: [nemo_rl/algorithms/grpo_sync.py:14-30](), [nemo_rl/experience/sync_rollout_actor.py:102-113](), [nemo_rl/data_plane/column_io.py:46-47]().

---

## DataPlaneClient and TransferQueue

The `DataPlaneClient` is the abstract interface defining how workers interact with the storage backend [nemo_rl/data_plane/interfaces.py:81-95](). The TQ implementation (`TQDataPlaneClient`) manages partitions and sample lifecycles.

### Key Implementation Details
-   **Partitions**: TQ organizes data into partitions (e.g., `"train"`, `"val"`) to isolate different data streams [nemo_rl/algorithms/grpo_sync.py:23-27](). The `TQPolicy.prepare_step` method registers the `"train"` partition for a given step, defining its schema and expected number of samples [nemo_rl/models/policy/tq_policy.py:145-169]().
-   **Backends**:
    -   `simple`: An in-memory backend for single-node or testing scenarios [tests/unit/data_plane/test_tq_lifecycle.py:103-105]().
    -   `mooncake_cpu`: A distributed backend using the Mooncake transfer engine for multi-node scale [tests/unit/data_plane/test_tq_lifecycle.py:117-120]().
-   **KVBatchMeta**: A dataclass that tracks the location and schema of a batch without holding the tensor data. It includes `partition_id`, `sample_ids`, and `sequence_lengths` [nemo_rl/data_plane/interfaces.py:47-57](). The `KVBatchMeta` also carries `extra_info` which can contain per-shard packing metadata like `micro_batch_indices` and `micro_batch_lengths` [nemo_rl/data_plane/schema.py:22-25]().

### The Sync GRPO Path (`grpo_train_sync`)
The `grpo_train_sync` function is a specialized training loop that utilizes TQ. Unlike the legacy path, it uses `SyncRolloutActor` to perform rollouts and immediately write results to TQ [nemo_rl/algorithms/grpo_sync.py:14-22](). It explicitly checks for and raises `NotImplementedError` if message-level advantage penalties are enabled, as they are not yet supported with `data_plane.enabled=true` [nemo_rl/algorithms/grpo_sync.py:93-120]().

Sources: [nemo_rl/data_plane/interfaces.py:47-95](), [nemo_rl/algorithms/grpo_sync.py:14-30](), [tests/unit/data_plane/test_tq_lifecycle.py:117-154](), [nemo_rl/models/policy/tq_policy.py:145-169](), [nemo_rl/data_plane/schema.py:22-25]().

---

## Data Flow Implementation

The following sequence diagram details the interaction between the Driver, Rollout Actor, and TQ during a single training step.

**Diagram: Sync GRPO Step Data Flow**
```mermaid
sequenceDiagram
    participant D as "Driver (grpo_train_sync)"
    participant A as "SyncRolloutActor"
    participant TQ as "TransferQueue"
    participant W as "Training Worker (TQPolicy)"

    D->>A: "rollout_to_tq(input_batch)"
    Note over A: "run_multi_turn_rollout"
    Note over A: "flatten + mask + baseline/std"
    A->>TQ: "kv_first_write(bulk_tensors)"
    A-->>D: "returns (KVBatchMeta, driver_carry)"
    
    Note over D: "Perform Advantage Compute & Dynamic Sampling"
    D->>D: "_apply_dynamic_sampling(meta, driver_carry)"
    D->>TQ: "policy.discard_samples(filtered_uids)"
    
    D->>W: "dispatch(KVBatchMeta)"
    W->>TQ: "get_data(meta)"
    TQ-->>W: "bulk_tensors"
    Note over W: "Policy Update (Train)"
    
    D->>TQ: "clear_samples(partition_id)"
```
Sources: [nemo_rl/experience/sync_rollout_actor.py:132-173](), [nemo_rl/algorithms/grpo_sync.py:123-145](), [nemo_rl/data_plane/column_io.py:46-47](), [nemo_rl/algorithms/grpo_sync.py:179-185]().

---

## Dynamic Sampling and Sequence Packing

The Data Plane supports advanced training optimizations like **DAPO dynamic sampling** and **Sequence Packing** while maintaining byte-level equivalence with the legacy non-TQ paths.

### Dynamic Sampling (`_apply_dynamic_sampling`)
In the TQ path, dynamic sampling is performed by the driver using the `meta.tags` (which contain the standard deviation of rewards).
1.  The driver identifies "keep" vs "drop" indices based on `std != 0.0` [nemo_rl/algorithms/grpo_sync.py:179-180]().
2.  Filtered keys are removed from TQ via `policy.discard_samples` [nemo_rl/algorithms/grpo_sync.py:183-185]().
3.  The `KVBatchMeta` is sliced to include only the survivors for the final training batch [nemo_rl/algorithms/grpo_sync.py:210-215]().

### Sequence Packing Equivalence
To ensure training stability, the TQ path maintains byte-level equivalence with legacy sequence packing.
-   The driver performs the bin-packing math using `shard_by_batch_size` [tests/unit/data_plane/test_seqpack_equivalence.py:16-19]().
-   Workers fetch their specific shards from TQ and re-attach the packing metadata (`extra_info`) before materializing the `BatchedDataDict` [tests/unit/data_plane/test_seqpack_equivalence.py:31-35](). The fields involved in this process are defined in `_DP_SEED_FIELDS` [tests/unit/data_plane/test_seqpack_equivalence.py:55-64]().

Sources: [nemo_rl/algorithms/grpo_sync.py:123-215](), [tests/unit/data_plane/test_seqpack_equivalence.py:14-36](), [tests/unit/data_plane/test_seqpack_equivalence.py:55-64]().

---

## Mooncake Transfer Engine

For multi-node deployments, the Data Plane integrates with **Mooncake**, a high-performance transfer engine.

| Feature | Description | Code Pointer |
| :--- | :--- | :--- |
| **Backend Selection** | Configured via `data_plane.backend="mooncake_cpu"`. | [tests/unit/data_plane/test_tq_lifecycle.py:117-120]() |
| **Memory Management** | Requires `global_segment_size` and `local_buffer_size` configuration. | [tests/unit/data_plane/test_tq_lifecycle.py:149-150]() |
| **Node Discovery** | Uses Ray for bootstrapping the Mooncake master and worker endpoints. The `_get_local_node_ip` function ensures that each Ray actor process uses its own node's IP for Mooncake's announce address, preventing connection issues [nemo_rl/data_plane/adapters/transfer_queue.py:50-73](). | [nemo_rl/data_plane/adapters/transfer_queue.py:107-112](), [nemo_rl/data_plane/adapters/transfer_queue.py:50-73]() |
| **1D Field Promotion** | Mooncake's `KVStorageManager` can silently unsqueeze 1D fields. The `_promote_1d_leaves` and `_from_wire` functions in the TQ adapter handle this by promoting `(N,)` fields to `(N, 1)` on write and squeezing them back on read, based on the `PROMOTE_1D_FIELDS` schema [nemo_rl/data_plane/adapters/transfer_queue.py:34-35](), [nemo_rl/data_plane/adapters/transfer_queue.py:44-45](), [nemo_rl/data_plane/schema.py:66-83](). | [nemo_rl/data_plane/adapters/transfer_queue.py:34-35](), [nemo_rl/data_plane/adapters/transfer_queue.py:44-45](), [nemo_rl/data_plane/schema.py:66-83]() |
| **TQ Actor Runtime Environment Patch** | A monkey-patch (`_patch_tq_actor_runtime_env`) is applied to inject a per-actor `runtime_env` pin for `TransferQueue` dependencies. This ensures that TQ actors (like `SimpleStorageUnit` and `TransferQueueController`) have the correct environment in multi-node container deployments, preventing `ModuleNotFoundError` [nemo_rl/data_plane/adapters/transfer_queue.py:133-157](). | [nemo_rl/data_plane/adapters/transfer_queue.py:133-157]() |

Sources: [nemo_rl/data_plane/adapters/transfer_queue.py:107-112](), [tests/unit/data_plane/test_tq_lifecycle.py:117-154](), [nemo_rl/data_plane/adapters/transfer_queue.py:50-73](), [nemo_rl/data_plane/adapters/transfer_queue.py:34-35](), [nemo_rl/data_plane/adapters/transfer_queue.py:44-45](), [nemo_rl/data_plane/schema.py:66-83](), [nemo_rl/data_plane/adapters/transfer_queue.py:133-157]().

---

# Page: Single Controller Architecture

# Single Controller Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/async-grpo.md](docs/guides/async-grpo.md)
- [examples/run_grpo_single_controller.py](examples/run_grpo_single_controller.py)
- [nemo_rl/algorithms/async_utils/__init__.py](nemo_rl/algorithms/async_utils/__init__.py)
- [nemo_rl/algorithms/async_utils/interfaces.py](nemo_rl/algorithms/async_utils/interfaces.py)
- [nemo_rl/algorithms/async_utils/replay_buffer.py](nemo_rl/algorithms/async_utils/replay_buffer.py)
- [nemo_rl/algorithms/async_utils/staleness_sampler.py](nemo_rl/algorithms/async_utils/staleness_sampler.py)
- [nemo_rl/algorithms/async_utils/trajectory_collector.py](nemo_rl/algorithms/async_utils/trajectory_collector.py)
- [nemo_rl/algorithms/single_controller.py](nemo_rl/algorithms/single_controller.py)
- [nemo_rl/algorithms/single_controller_utils/setup.py](nemo_rl/algorithms/single_controller_utils/setup.py)
- [nemo_rl/experience/sync_rollout_actor.py](nemo_rl/experience/sync_rollout_actor.py)
- [tests/functional/grpo_async_gym_single_controller.sh](tests/functional/grpo_async_gym_single_controller.sh)
- [tests/unit/algorithms/test_async_utils.py](tests/unit/algorithms/test_async_utils.py)
- [tests/unit/algorithms/test_grpo_router_replay_async.py](tests/unit/algorithms/test_grpo_router_replay_async.py)
- [tests/unit/experience/test_rollout_manager.py](tests/unit/experience/test_rollout_manager.py)
- [tests/unit/single_controller/test_rollout_pump.py](tests/unit/single_controller/test_rollout_pump.py)
- [tests/unit/single_controller/test_run_grpo_single_controller.py](tests/unit/single_controller/test_run_grpo_single_controller.py)
- [tests/unit/single_controller/test_sampler_interface.py](tests/unit/single_controller/test_sampler_interface.py)
- [tests/unit/single_controller/test_single_controller.py](tests/unit/single_controller/test_single_controller.py)
- [tests/unit/single_controller/test_single_controller_setup.py](tests/unit/single_controller/test_single_controller_setup.py)
- [tests/unit/single_controller/test_train_pump.py](tests/unit/single_controller/test_train_pump.py)
- [tests/unit/test_config_validation.py](tests/unit/test_config_validation.py)

</details>



The Single Controller Architecture is a CPU-only Ray actor that orchestrates the asynchronous Reinforcement Learning (RL) training loop. Its primary purpose is to coordinate generation and training actors via lightweight Remote Procedure Calls (RPCs), avoiding the movement of bulk tensors through the driver. This design improves GPU utilization and throughput by allowing trajectory generation and policy training to run concurrently.

## Purpose and Scope

The `SingleControllerActor` [nemo_rl/algorithms/single_controller.py:75-86]() manages the entire RL training process, specifically for asynchronous GRPO (Group Relative Policy Optimization). It runs two concurrent asyncio tasks: a rollout pump and a train pump. These pumps interact with other Ray actors (e.g., generation workers, trainers, replay buffer) using RPCs, where the Single Controller sends control signals and reads metadata. Bulk tensor data, however, is handled by the DataPlane or NCCL, ensuring efficient data flow without bottlenecking the controller.

## Core Components

The Single Controller Architecture is built around several key components that work together to manage the asynchronous RL training loop.

### SingleControllerActor

The `SingleControllerActor` [nemo_rl/algorithms/single_controller.py:75-86]() is the central orchestrator. It is a CPU-only Ray actor that owns and manages the `_rollout_pump` and `_train_pump` asyncio tasks. It coordinates all other actors through RPCs, ensuring that control signals and metadata are exchanged efficiently.

The `SingleControllerActor`'s `__init__` method [nemo_rl/algorithms/single_controller.py:91-151]() initializes various components:
*   `_dp_client`: A DataPlane client for interacting with the data plane.
*   `_gen`: The generation backend (e.g., vLLM, SGLang) for generating trajectories.
*   `_trainer`: The `TQPolicy` instance responsible for training.
*   `_dataloader`: Provides prompts for generation.
*   `_weight_synchronizer`: Manages weight updates between the trainer and generator.
*   `_advantage_estimator`: Computes advantages for policy updates.
*   `_loss_fn`: The loss function used for training.
*   `_buffer`: The `TQReplayBuffer` for storing trajectories.
*   `_rollout_manager`: Manages the rollout process.
*   `_sampler`: A `StalenessSampler` for selecting trajectories from the buffer.

The actor also initializes asyncio events like `_rollout_permitted` and `_rollout_exhausted` to manage the flow of generation and training.

Sources:
*   [nemo_rl/algorithms/single_controller.py:75-86]()
*   [nemo_rl/algorithms/single_controller.py:91-151]()

### Rollout Pump (`_rollout_pump`)

The `_rollout_pump` [nemo_rl/algorithms/single_controller.py:209-210]() is an asyncio task within the `SingleControllerActor` responsible for dispatching prompts to the generation workers and pushing the collected trajectories to the data plane.

The pump operates in a loop, continuously:
1.  **Waiting for Permission**: It waits for the `_rollout_permitted` event to be set, indicating that generation can proceed (e.g., after a weight synchronization).
2.  **Fetching Prompts**: It fetches prompt batches from the `_dataloader` [nemo_rl/algorithms/single_controller.py:219-220]().
3.  **Sampling Target Steps**: It uses the `_sampler` to determine the target training step for each prompt group [nemo_rl/algorithms/single_controller.py:222-223](). This is crucial for managing trajectory staleness.
4.  **Dispatching Generation**: It calls `_rollout_manager.generate_and_push` [nemo_rl/algorithms/single_controller.py:230-231]() to initiate trajectory generation. This method internally uses the `_gen` (generation backend) to produce responses and then pushes them to the `_dp_client`.
5.  **Tracking In-flight Rollouts**: It maintains a count of `_inflight_rollouts` [nemo_rl/algorithms/single_controller.py:142]() and a registry `_dispatched_rollouts` [nemo_rl/algorithms/single_controller.py:145]() to manage concurrent generation tasks.
6.  **Handling Failures**: If a rollout fails, it cancels sibling tasks and releases capacity [tests/unit/single_controller/test_rollout_pump.py:182-183]().
7.  **Exhaustion**: Once all configured epochs are processed and all dispatched tasks complete, it sets the `_rollout_exhausted` event [nemo_rl/algorithms/single_controller.py:140]().

The `_rollout_pump` stamps `target_step` values on the generated trajectories, which are then used by the `StalenessSampler` to manage the replay buffer [tests/unit/single_controller/test_rollout_pump.py:73-74]().

```mermaid
graph TD
    subgraph SingleControllerActor
        SC["SingleControllerActor"]
        RP["_rollout_pump"]
        TP["_train_pump"]
        WS["_weight_synchronizer"]
        SS["_sampler"]
        RM["_rollout_manager"]
        DL["_dataloader"]
    end

    subgraph External Actors
        GW["GenerationWorkerActor"]
        TR["TQPolicy (Trainer)"]
        DP["DataPlaneClient"]
        RB["TQReplayBuffer"]
    end

    DL -- "Prompt Batches" --> RP
    RP -- "generate_and_push(prompt, target_step)" --> RM
    RM -- "RPC: generate(prompt)" --> GW
    GW -- "Generated Trajectories" --> DP
    DP -- "put_samples(...)" --> RB
    RP -- "Reserves slot in RB" --> RB
    RM -- "Commits to RB" --> RB
    RP -- "Manages _rollout_permitted event" --> SC
    SC -- "Sets/Clears _rollout_permitted" --> RP
    SS -- "Determines target_step" --> RP

    style SC fill:#f9f,stroke:#333,stroke-width:2px
    style RP fill:#bbf,stroke:#333,stroke-width:2px
    style TP fill:#bbf,stroke:#333,stroke-width:2px
    style WS fill:#bbf,stroke:#333,stroke-width:2px
    style SS fill:#bbf,stroke:#333,stroke-width:2px
    style RM fill:#bbf,stroke:#333,stroke-width:2px
    style DL fill:#bbf,stroke:#333,stroke-width:2px
    style GW fill:#ccf,stroke:#333,stroke-width:2px
    style TR fill:#ccf,stroke:#333,stroke-width:2px
    style DP fill:#ccf,stroke:#333,stroke-width:2px
    style RB fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: Rollout Pump Data Flow**

Sources:
*   [nemo_rl/algorithms/single_controller.py:140]()
*   [nemo_rl/algorithms/single_controller.py:142]()
*   [nemo_rl/algorithms/single_controller.py:145]()
*   [nemo_rl/algorithms/single_controller.py:209-210]()
*   [nemo_rl/algorithms/single_controller.py:219-220]()
*   [nemo_rl/algorithms/single_controller.py:222-223]()
*   [nemo_rl/algorithms/single_controller.py:230-231]()
*   [tests/unit/single_controller/test_rollout_pump.py:73-74]()
*   [tests/unit/single_controller/test_rollout_pump.py:182-183]()

### Train Pump (`_train_pump`)

The `_train_pump` [nemo_rl/algorithms/single_controller.py:260-261]() is another asyncio task within the `SingleControllerActor` responsible for orchestrating the training steps.

Its main responsibilities include:
1.  **Sampling Trajectories**: It uses the `_sampler` to select a batch of trajectories from the `_buffer` for training [nemo_rl/algorithms/single_controller.py:270-271](). The sampler ensures that trajectories are not too stale.
2.  **Advantage Estimation**: It retrieves samples from the `_dp_client` and computes advantages using the `_advantage_estimator` [nemo_rl/algorithms/single_controller.py:280-281](). The computed advantages are then pushed back to the `_dp_client` [nemo_rl/algorithms/single_controller.py:282-283]().
3.  **Training**: It calls the `_trainer` (a `TQPolicy` instance) to perform training microbatches [nemo_rl/algorithms/single_controller.py:290-291](). The `TQPolicy` pulls data directly from the `DataPlaneClient` [nemo_rl/models/policy/tq_policy.py:100-101]().
4.  **Weight Synchronization**: After each optimizer step, it calls `_sync_weights` [nemo_rl/algorithms/single_controller.py:300-301]() to update the generation model's weights. This involves pausing rollouts, performing the sync, and then resuming rollouts.
5.  **Clearing Samples**: Once samples are consumed by training, the `_dp_client` clears them [nemo_rl/algorithms/single_controller.py:303-304]().
6.  **Logging and Metrics**: It logs various training metrics and timings [nemo_rl/algorithms/single_controller.py:306-307]().

The `_train_pump` ensures that training progresses efficiently by continuously consuming available trajectories and updating the policy.

```mermaid
graph TD
    subgraph SingleControllerActor
        SC["SingleControllerActor"]
        TP["_train_pump"]
        SS["_sampler"]
        AE["_advantage_estimator"]
        WS["_weight_synchronizer"]
        LF["_loss_fn"]
    end

    subgraph External Actors
        TR["TQPolicy (Trainer)"]
        DP["DataPlaneClient"]
        RB["TQReplayBuffer"]
        GW["GenerationWorkerActor"]
    end

    TP -- "Sample Trajectories" --> SS
    SS -- "Selected Meta" --> RB
    RB -- "Claim Meta" --> DP
    DP -- "get_samples(meta)" --> TP
    TP -- "compute_advantage(samples)" --> AE
    AE -- "Advantages" --> DP
    DP -- "put_samples(advantages)" --> TP
    TP -- "begin_train_step()" --> TR
    TR -- "get_samples(meta)" --> DP
    TR -- "train_microbatches()" --> TR
    TR -- "finish_train_step()" --> TR
    TP -- "Calls _sync_weights()" --> WS
    WS -- "sync_weights()" --> GW
    DP -- "clear_samples(meta)" --> TP

    style SC fill:#f9f,stroke:#333,stroke-width:2px
    style TP fill:#bbf,stroke:#333,stroke-width:2px
    style SS fill:#bbf,stroke:#333,stroke-width:2px
    style AE fill:#bbf,stroke:#333,stroke-width:2px
    style WS fill:#bbf,stroke:#333,stroke-width:2px
    style LF fill:#bbf,stroke:#333,stroke-width:2px
    style TR fill:#ccf,stroke:#333,stroke-width:2px
    style DP fill:#ccf,stroke:#333,stroke-width:2px
    style RB fill:#ccf,stroke:#333,stroke-width:2px
    style GW fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: Train Pump Data Flow**

Sources:
*   [nemo_rl/algorithms/single_controller.py:260-261]()
*   [nemo_rl/algorithms/single_controller.py:270-271]()
*   [nemo_rl/algorithms/single_controller.py:280-281]()
*   [nemo_rl/algorithms/single_controller.py:282-283]()
*   [nemo_rl/algorithms/single_controller.py:290-291]()
*   [nemo_rl/algorithms/single_controller.py:300-301]()
*   [nemo_rl/algorithms/single_controller.py:303-304]()
*   [nemo_rl/algorithms/single_controller.py:306-307]()
*   [nemo_rl/models/policy/tq_policy.py:100-101]()

### Staleness Sampler

The `StalenessSampler` [nemo_rl/algorithms/async_utils/staleness_sampler.py:1-10]() is responsible for selecting trajectories from the `TQReplayBuffer` [nemo_rl/algorithms/async_utils/replay_buffer.py:40-41]() for training, while managing their "staleness." Staleness refers to how old the policy weights used to generate a trajectory are, relative to the current training policy weights.

The `SingleControllerActor` creates a sampler using `create_sampler` [nemo_rl/algorithms/single_controller.py:146-148](). The choice of sampler (e.g., `WeightFifoSampler`, `InOrderSampler`, `WindowedSampler`) depends on the `async_rl.sampler` configuration [nemo_rl/algorithms/single_controller_utils/config.py:46-47]().

Key aspects of staleness sampling:
*   **Weight Version Tracking**: Trajectories are stored with a `trajectory_version` (the weight version used for generation) and a `target_weight_version` (the intended training step) [nemo_rl/algorithms/async_utils/replay_buffer.py:53-54]().
*   **Max Trajectory Age**: The `max_trajectory_age_steps` parameter in the `AsyncGRPOConfig` [docs/guides/async-grpo.md:42-43]() defines how many training steps old a trajectory can be before it's considered stale and discarded. For example, if `max_trajectory_age_steps: 1`, a trajectory generated with weights v10 can be used for training steps v10 or v11, but not v12 [docs/guides/async-grpo.md:113-116]().
*   **Gap-filling**: After a checkpoint restore, the sampler can "gap-fill" missing trajectories for target steps that don't have a full batch, by only spawning workers for the required trajectories [docs/guides/async-grpo.md:173-175]().
*   **Buffer Sizing**: The replay buffer size is automatically calculated based on `num_prompts_per_step` and `max_trajectory_age_steps` [docs/guides/async-grpo.md:183-185]().

The sampler's `select` method [nemo_rl/algorithms/async_utils/interfaces.py:29-30]() is called by the `_train_pump` to get a batch of `KVBatchMeta` objects, which represent the metadata for the trajectories to be trained on.

Sources:
*   [docs/guides/async-grpo.md:42-43]()
*   [docs/guides/async-grpo.md:113-116]()
*   [docs/guides/async-grpo.md:173-175]()
*   [docs/guides/async-grpo.md:183-185]()
*   [nemo_rl/algorithms/async_utils/interfaces.py:29-30]()
*   [nemo_rl/algorithms/async_utils/replay_buffer.py:40-41]()
*   [nemo_rl/algorithms/async_utils/replay_buffer.py:53-54]()
*   [nemo_rl/algorithms/async_utils/staleness_sampler.py:1-10]()
*   [nemo_rl/algorithms/single_controller.py:146-148]()
*   [nemo_rl/algorithms/single_controller_utils/config.py:46-47]()

### TQReplayBuffer

The `TQReplayBuffer` [nemo_rl/algorithms/async_utils/replay_buffer.py:40-41]() is the concrete implementation of the replay buffer used in the Single Controller Architecture. It stores `PromptGroupRecord` objects, which represent a single prompt repeated by `grpo.num_generations_per_prompt` [nemo_rl/algorithms/async_utils/replay_buffer.py:43-45]().

Key functionalities:
*   **Storage**: It maintains lists of `trajectories`, `trajectory_versions`, and `target_weight_versions` [nemo_rl/algorithms/async_utils/replay_buffer.py:51-54]().
*   **Add Operation**: The `add` method [nemo_rl/algorithms/async_utils/replay_buffer.py:78-91]() adds a new trajectory group with its associated weight versions. It checks for buffer capacity before adding.
*   **Checkpointing**: The replay buffer is checkpointed alongside the rest of the training state. This includes all trajectories, their weight/target versions, and the `last_target_weight_already_generated` watermark [docs/guides/async-grpo.md:159-162]().
*   **Restore Behavior**: On resume, the buffer is restored and then cleaned up:
    *   Past targets are dropped.
    *   Stale trajectories are evicted based on `max_trajectory_age_steps`.
    *   Incomplete targets are kept for gap-filling.
    *   The buffer is truncated if it exceeds `max_size` [docs/guides/async-grpo.md:166-175]().
*   **Debug Information**: The `get_debug_info` method [nemo_rl/algorithms/async_utils/replay_buffer.py:106-107]() provides diagnostic information about the buffer's state, including trajectory durations and turn counts.

The `TQReplayBuffer` works in conjunction with the `DataPlaneClient` to manage the actual bulk data. The `RolloutManager` reserves slots in the buffer and then commits the `PromptGroupRecord` after generation [tests/unit/experience/test_rollout_manager.py:87-95]().

Sources:
*   [docs/guides/async-grpo.md:159-162]()
*   [docs/guides/async-grpo.md:166-175]()
*   [nemo_rl/algorithms/async_utils/replay_buffer.py:40-41]()
*   [nemo_rl/algorithms/async_utils/replay_buffer.py:43-45]()
*   [nemo_rl/algorithms/async_utils/replay_buffer.py:51-54]()
*   [nemo_rl/algorithms/async_utils/replay_buffer.py:78-91]()
*   [nemo_rl/algorithms/async_utils/replay_buffer.py:106-107]()
*   [tests/unit/experience/test_rollout_manager.py:87-95]()

## Coordination and Data Flow

The `SingleControllerActor` coordinates the entire RL training loop using lightweight RPCs and the `DataPlaneClient` for bulk data transfer.

### RPC-based Coordination

The `SingleControllerActor` [nemo_rl/algorithms/single_controller.py:75-86]() acts as a central hub, sending control signals and receiving metadata from other actors. This approach minimizes data movement through the driver, which is crucial for performance in distributed systems.

Examples of RPCs:
*   **Generation**: The `_rollout_pump` calls `_rollout_manager.generate_and_push` [nemo_rl/algorithms/single_controller.py:230-231](), which in turn makes RPC calls to `GenerationWorkerActor` instances to perform the actual generation.
*   **Training**: The `_train_pump` calls methods on the `_trainer` (a `TQPolicy` instance) like `begin_train_step`, `train_microbatches`, and `finish_train_step` [nemo_rl/algorithms/single_controller.py:290-291]().
*   **Weight Synchronization**: The `_sync_weights` method [nemo_rl/algorithms/single_controller.py:300-301]() calls `_weight_synchronizer.sync_weights()` [nemo_rl/algorithms/single_controller.py:330-331]() which then communicates with the generation workers to update their model weights.

### DataPlaneClient for Bulk Data

While control signals are lightweight RPCs, bulk data (like generated trajectories and training batches) is handled by the `DataPlaneClient` [nemo_rl/data_plane/client.py:1-10](). This client provides an abstraction layer for efficient data transfer and storage, often backed by a `TransferQueue` (TQ) [nemo_rl/data_plane/transfer_queue.py:1-10]().

Data flow through the `DataPlaneClient`:
1.  **Generation**: `GenerationWorkerActor` instances, after generating trajectories, use `dp_client.put_samples(...)` [nemo_rl/algorithms/single_controller.py:20-21]() to store the generated data in the data plane.
2.  **Advantage Estimation**: The `_train_pump` retrieves samples for advantage computation using `dp_client.get_samples(...)` [nemo_rl/algorithms/single_controller.py:25-26](), computes advantages, and then pushes them back with `dp_client.put_samples(...)` [nemo_rl/algorithms/single_controller.py:27-28]().
3.  **Training**: The `TQPolicy` (trainer) uses its own `DataPlaneClient` to `get_samples(...)` [nemo_rl/algorithms/single_controller.py:29-30]() for training microbatches.
4.  **Cleanup**: After training, the `SingleControllerActor` clears the consumed samples from the data plane using `dp_client.clear_samples(...)` [nemo_rl/algorithms/single_controller.py:31-32]().

This separation of control and data flow ensures that the `SingleControllerActor` remains responsive and does not become a bottleneck for large-scale training.

Sources:
*   [nemo_rl/algorithms/single_controller.py:20-21]()
*   [nemo_rl/algorithms/single_controller.py:25-26]()
*   [nemo_rl/algorithms/single_controller.py:27-28]()
*   [nemo_rl/algorithms/single_controller.py:29-30]()
*   [nemo_rl/algorithms/single_controller.py:31-32]()
*   [nemo_rl/algorithms/single_controller.py:75-86]()
*   [nemo_rl/algorithms/single_controller.py:230-231]()
*   [nemo_rl/algorithms/single_controller.py:290-291]()
*   [nemo_rl/algorithms/single_controller.py:300-301]()
*   [nemo_rl/algorithms/single_controller.py:330-331]()
*   [nemo_rl/data_plane/client.py:1-10]()
*   [nemo_rl/data_plane/transfer_queue.py:1-10]()

## Setup and Configuration

The `setup_single_controller` function [nemo_rl/algorithms/single_controller_utils/setup.py:74-75]() is responsible for building all the necessary components and arguments for the `SingleControllerActor` on the driver. This ensures that the `SingleControllerActor`'s `__init__` method receives fully constructed and cloudpickled objects, avoiding complex initialization logic within the actor itself.

### SingleControllerActorArgs

The `SingleControllerActorArgs` dataclass [nemo_rl/algorithms/single_controller_utils/setup.py:75-95]() encapsulates all the inputs required by the `SingleControllerActor`. This includes:
*   `gen_handle`: Handle to the generation actor (e.g., `VllmGeneration`, `SGLangGeneration`).
*   `trainer_handle`: The driver-side `TQPolicy` instance.
*   `env_handles`: Dictionary of environment actors.
*   `train_cluster`, `inference_cluster`: Ray virtual clusters for training and inference.
*   `dp_client`: The `DataPlaneClient`.
*   `dataloader`: The `StatefulDataLoader` for prompts.
*   `weight_synchronizer`: The `WeightSynchronizer` instance.
*   `advantage_estimator`: The advantage estimator.
*   `loss_fn`: The loss function.
*   `rollout_manager`: The `RolloutManager` instance.
*   `tq_buffer`: The `TQReplayBuffer`.
*   `partition_id`: Identifier for the data plane partition.

### Cluster Management

The `_build_clusters` function [nemo_rl/algorithms/single_controller_utils/setup.py:97-100]() allocates the Ray virtual clusters for training and inference.
*   **Colocated**: If `policy.generation.colocated.enabled` is true, a single shared cluster is created for both policy and generation, meaning they share GPUs [nemo_rl/algorithms/single_controller_utils/setup.py:111-122]().
*   **Non-colocated**: If not colocated, separate clusters are created for training and inference. This requires careful resource allocation to ensure enough GPUs for both [nemo_rl/algorithms/single_controller_utils/setup.py:124-167]().

### Generation Backend Setup

The `_build_generation` function [nemo_rl/algorithms/single_controller_utils/setup.py:170-175]() spins up the chosen generation backend (vLLM or SGLang). This involves configuring the generation model and its associated resources.

### Weight Synchronization

The `create_weight_synchronizer` function [nemo_rl/weight_sync/factory.py:1-10]() creates the `WeightSynchronizer` instance, which is responsible for updating the generation model's weights from the training policy. This can involve IPC or collective communication depending on the setup.

### Configuration Validation

The `validate_single_controller_config` function [nemo_rl/algorithms/single_controller_utils/config.py:49-50]() ensures that the provided `MasterConfig` for the Single Controller is valid, checking for consistency between parameters like `num_prompts_per_step`, `num_generations_per_prompt`, and `train_global_batch_size` [tests/unit/single_controller/test_single_controller.py:71-75]().

Sources:
*   [nemo_rl/algorithms/single_controller_utils/config.py:49-50]()
*   [nemo_rl/algorithms/single_controller_utils/setup.py:74-75]()
*   [nemo_rl/algorithms/single_controller_utils/setup.py:75-95]()
*   [nemo_rl/algorithms/single_controller_utils/setup.py:97-100]()
*   [nemo_rl/algorithms/single_controller_utils/setup.py:111-122]()
*   [nemo_rl/algorithms/single_controller_utils/setup.py:124-167]()
*   [nemo_rl/algorithms/single_controller_utils/setup.py:170-175]()
*   [nemo_rl/weight_sync/factory.py:1-10]()
*   [tests/unit/single_controller/test_single_controller.py:71-75]()

## Lifecycle and Error Handling

The `SingleControllerActor` manages the lifecycle of the training process, including startup, continuous operation, and graceful shutdown, with robust error handling.

### Startup

During startup, the `SingleControllerActor` initializes its components and logs hyperparameters and setup timing metrics [nemo_rl/algorithms/single_controller.py:129-134](). It also sets the `_rollout_permitted` event, allowing the `_rollout_pump` to begin dispatching generation tasks [nemo_rl/algorithms/single_controller.py:155-156]().

### Continuous Operation

The `run` method [nemo_rl/algorithms/single_controller.py:180-181]() of the `SingleControllerActor` is the main entry point for the asynchronous training loop. It starts the `_rollout_pump` and `_train_pump` as concurrent asyncio tasks [nemo_rl/algorithms/single_controller.py:187-188]().

The pumps run continuously, coordinating through shared state and asyncio events:
*   `_rollout_permitted`: Controls when the `_rollout_pump` can dispatch new generation tasks. It is cleared during weight synchronization and set when generation can resume [nemo_rl/algorithms/single_controller.py:155-156]().
*   `_rollout_exhausted`: Set when the `_rollout_pump` has completed all its configured epochs [nemo_rl/algorithms/single_controller.py:140]().
*   `_train_exhausted`: Set when the `_train_pump` has completed all its configured training steps [nemo_rl/algorithms/single_controller.py:160]().

The `run` method waits for both pumps to complete or for an exception to occur [nemo_rl/algorithms/single_controller.py:190-191]().

### Error Handling and Shutdown

The `SingleControllerActor` implements robust error handling:
*   **Rollout Failures**: If a rollout task fails, the `_rollout_pump` cancels sibling tasks and releases buffer capacity [tests/unit/single_controller/test_rollout_pump.py:182-183]().
*   **Cleanup Failures**: The system is designed to ensure that cleanup failures (e.g., during `remove_group` in the replay buffer) do not mask the original exception that caused the rollout to fail [tests/unit/experience/test_rollout_manager.py:180-194]().
*   **Best-effort Cleanup**: During shutdown, the `run_grpo_single_controller.main()` function attempts to shut down all actors (environments, generation, trainer) in a best-effort manner, logging any cleanup failures but not preventing the propagation of the original training error [tests/unit/single_controller/test_run_grpo_single_controller.py:131-142](). This ensures that the root cause of a failure is reported.

Sources:
*   [nemo_rl/algorithms/single_controller.py:129-134]()
*   [nemo_rl/algorithms/single_controller.py:140]()
*   [nemo_rl/algorithms/single_controller.py:155-156]()
*   [nemo_rl/algorithms/single_controller.py:160]()
*   [nemo_rl/algorithms/single_controller.py:180-181]()
*   [nemo_rl/algorithms/single_controller.py:187-188]()
*   [nemo_rl/algorithms/single_controller.py:190-191]()
*   [tests/unit/algorithms/test_async_utils.py:15-20]()
*   [tests/unit/experience/test_rollout_manager.py:180-194]()
*   [tests/unit/single_controller/test_rollout_pump.py:182-183]()
*   [tests/unit/single_controller/test_run_grpo_single_controller.py:131-142]()

---

# Page: Cluster Deployment

# Cluster Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cluster.md](docs/cluster.md)
- [docs/design-docs/logger.md](docs/design-docs/logger.md)
- [docs/testing.md](docs/testing.md)
- [infra/kind/get-helm.sh](infra/kind/get-helm.sh)
- [infra/kind/get-kubectl.sh](infra/kind/get-kubectl.sh)
- [infra/nrl_k8s/src/nrl_k8s/cli.py](infra/nrl_k8s/src/nrl_k8s/cli.py)
- [infra/nrl_k8s/src/nrl_k8s/defaults/defaults.example.yaml](infra/nrl_k8s/src/nrl_k8s/defaults/defaults.example.yaml)
- [infra/nrl_k8s/src/nrl_k8s/inspect.py](infra/nrl_k8s/src/nrl_k8s/inspect.py)
- [infra/nrl_k8s/src/nrl_k8s/k8s.py](infra/nrl_k8s/src/nrl_k8s/k8s.py)
- [infra/nrl_k8s/src/nrl_k8s/manifest.py](infra/nrl_k8s/src/nrl_k8s/manifest.py)
- [infra/nrl_k8s/src/nrl_k8s/orchestrate.py](infra/nrl_k8s/src/nrl_k8s/orchestrate.py)
- [infra/nrl_k8s/src/nrl_k8s/schema.py](infra/nrl_k8s/src/nrl_k8s/schema.py)
- [infra/nrl_k8s/tests/unit/test_manifest.py](infra/nrl_k8s/tests/unit/test_manifest.py)
- [infra/nrl_k8s/tests/unit/test_orchestrate.py](infra/nrl_k8s/tests/unit/test_orchestrate.py)
- [nemo_rl/distributed/ray_actor_environment_registry.py](nemo_rl/distributed/ray_actor_environment_registry.py)
- [nemo_rl/distributed/virtual_cluster.py](nemo_rl/distributed/virtual_cluster.py)
- [ray.sub](ray.sub)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [tests/unit/distributed/test_topology_placement.py](tests/unit/distributed/test_topology_placement.py)
- [tests/unit/distributed/test_virtual_cluster.py](tests/unit/distributed/test_virtual_cluster.py)

</details>



This page provides an overview of deploying NeMo RL on distributed compute clusters. It covers the containerization strategy, Ray cluster lifecycle management, and platform options. For platform-specific deployment instructions, see [SLURM Deployment](#9.1) and [Kubernetes Deployment](#9.2). For debugging and interactive development workflows, see [Interactive Development and Debugging](#9.3).

## Deployment Architecture Overview

NeMo RL uses a container-based deployment model where all training and inference workloads run inside Docker containers managed by Ray. The deployment architecture consists of three layers:

NeMo RL Cluster Deployment Layers
```mermaid
graph TB
    subgraph "Platform_Layer"
        [SLURM_Scheduler] -->|srun_containers| [Ray_Head_Node]
        [K8S_KubeRay_Operator] -->|pod_specs| [Ray_Head_Node]
    end

    subgraph "Ray_Cluster_Layer"
        [Ray_Head_Node] --- [Ray_Worker_Node_1]
        [Ray_Head_Node] --- [Ray_Worker_Node_2]
        [Ray_Head_Node] --- [DASHBOARD_PORT_8265]
    end

    subgraph "Container_Layer"
        [nemo_rl_Container] --> [PY_EXECUTABLES_BASE]
        [nemo_rl_Container] --> [PY_EXECUTABLES_VLLM]
    end

    subgraph "Execution_Layer"
        [Driver_Script] -->|ray.remote| [Policy_Actors]
        [Driver_Script] -->|ray.remote| [Generation_Actors]
        [Policy_Actors] -->|uses| [PY_EXECUTABLES_MCORE]
        [Generation_Actors] -->|uses| [PY_EXECUTABLES_VLLM]
    end

    [Ray_Head_Node] --> [nemo_rl_Container]
    [Ray_Worker_Node_1] --> [nemo_rl_Container]
```

**Sources:** [ray.sub:50-136](), [nemo_rl/distributed/virtual_cluster.py:55-78](), [docs/cluster.md:3-80]()

The architecture separates concerns across four layers:

| Layer | Responsibility | Key Components |
|---|---|---|
| **Platform Layer** | Resource allocation, job scheduling | SLURM (`sbatch`/`srun`) or Kubernetes (KubeRay, `nrl-k8s`) |
| **Ray Cluster Layer** | Distributed execution, actor placement | Head node (`PORT` 1200), worker nodes with placement groups |
| **Container Layer** | Environment isolation, dependency management | Docker image with multiple `uv` virtual environments |
| **Execution Layer** | Training/inference logic | Driver script, Policy/Generation actors |

## Containerization Strategy

NeMo RL uses a multi-stage Docker build to create optimized containers with isolated virtual environments for different backend combinations. This is critical for managing conflicting dependencies between backends like vLLM and Megatron.

### Environment Isolation

The container manages multiple Python environments to avoid dependency hell, abstracted via the `PY_EXECUTABLES` class [nemo_rl/distributed/virtual_cluster.py:55-78]():

| Environment | Purpose | Selection Extra |
|---|---|---|
| **SYSTEM** | System Python executable | `sys.executable` [nemo_rl/distributed/virtual_cluster.py:57]() |
| **BASE** | Core NeMo RL logic | `uv run --locked --directory {git_root}` [nemo_rl/distributed/virtual_cluster.py:59]() |
| **VLLM** | vLLM generation | `--extra vllm` [nemo_rl/distributed/virtual_cluster.py:62]() |
| **FSDP** | DTensor/FSDP2 training | `--extra fsdp` [nemo_rl/distributed/virtual_cluster.py:65]() |
| **AUTOMODEL** | NeMo AutoModel backend | `--extra automodel` [nemo_rl/distributed/virtual_cluster.py:68]() |
| **MCORE** | Megatron-Core training | `--extra mcore` [nemo_rl/distributed/virtual_cluster.py:71]() |
| **NEMO_GYM** | NeMo Gym environments | `--extra nemo_gym` [nemo_rl/distributed/virtual_cluster.py:74]() |
| **SGLANG** | SGLang generation | `--extra sglang` [nemo_rl/distributed/virtual_cluster.py:77]() |
| **TRTLLM** | TensorRT-LLM generation | `--extra trtllm` [nemo_rl/distributed/virtual_cluster.py:80]() |

**Sources:** [nemo_rl/distributed/virtual_cluster.py:55-80](), [nemo_rl/distributed/ray_actor_environment_registry.py:18-63](), [tests/unit/conftest.py:113-197]()

Ray actors are launched using these specific commands to ensure they load the correct shared libraries and dependencies. This is handled by setting `PY_EXECUTABLES.BASE` (or others) as the executable path in Ray task/actor definitions, as seen in `ACTOR_ENVIRONMENT_REGISTRY` [nemo_rl/distributed/ray_actor_environment_registry.py:33-63]().

## Ray Cluster Lifecycle Management

NeMo RL manages Ray clusters through the `RayVirtualCluster` class and the `init_ray` utility.

### Cluster Initialization Flow

NeMo RL Cluster Initialization Logic
```mermaid
graph TD
    A[init_ray()] --> B{Is Ray already initialized?};
    B -- Yes --> C[Check for CUDA_VISIBLE_DEVICES mismatch];
    C -- Mismatch --> D[ray.shutdown()];
    D --> E[ray.init(address="auto", resources={...})];
    C -- No mismatch --> F[Reuse existing Ray cluster];
    B -- No --> E;
    E --> G[RayVirtualCluster._init_placement_groups()];
    G --> H{Placement Group Creation Attempts};
    H -- Success --> I[Placement Group Ready];
    H -- Failure (ResourceInsufficientError) --> J[Retry with exponential backoff];
    J -- Max retries exhausted --> K[Raise ResourceInsufficientError];
    I --> L[Topology-aware sorting of bundles];
    L --> M[Assign bundles to placement groups];

    subgraph "Topology Awareness"
        L --> N[Read NVLINK_DOMAIN_PREFIX from Ray resources];
        L --> O[Read TOPO_RANK_KEY from Ray resources];
        N & O --> P[Sort nodes by NVLink domain and topological rank];
    end
```

**Sources:** [nemo_rl/distributed/virtual_cluster.py:21-28](), [nemo_rl/distributed/virtual_cluster.py:103-134](), [tests/unit/conftest.py:29-30](), [tests/unit/distributed/test_virtual_cluster.py:141-177](), [tests/unit/distributed/test_virtual_cluster.py:61-139]()

Key lifecycle steps:
- **init_ray()**: Attempts to attach to an existing cluster using `ray.init(address="auto")` [tests/unit/conftest.py:29-30](). It also handles reinitialization if `CUDA_VISIBLE_DEVICES` changes, ensuring correct GPU visibility [tests/unit/distributed/test_virtual_cluster.py:141-177]().
- **Placement Group Initialization**: The `RayVirtualCluster` class manages the creation of Ray placement groups, retrying with exponential backoff if resources are temporarily insufficient [tests/unit/distributed/test_virtual_cluster.py:61-139]().
- **Topology Awareness**: The cluster detects physical topology using custom Ray resources like `topo_rank` [nemo_rl/distributed/virtual_cluster.py:122]() and `nvlink_domain_` [nemo_rl/distributed/virtual_cluster.py:115]() to optimize rank placement across NVLink switches. This ensures that communication-intensive actors are placed on physically proximate nodes [tests/unit/distributed/test_topology_placement.py:137-161]().
- **Port Ranges**: To avoid collisions with the OS ephemeral range, NeMo RL uses strict port layouts (e.g., 1400-1999 for `DEFAULT_MASTER_PORT_RANGE`) [nemo_rl/distributed/virtual_cluster.py:80-117]().

## Deployment Platform Options

### SLURM Deployment

SLURM deployment uses the `ray.sub` script to manage the Ray cluster lifecycle on HPC systems.

**Key Features:**
- **GRES Detection**: The `maybe_gres_arg` function automatically detects GPU resources via `sinfo` to set the appropriate `--gres=gpu:X` flags [ray.sub:43-59]().
- **Port Management**: Configures internal Ray ports (e.g., `NODE_MANAGER_PORT` 1301, `OBJECT_MANAGER_PORT` 1303) to avoid the OS ephemeral range [ray.sub:104-110]().
- **Interactive Mode**: If no `COMMAND` is provided, the cluster remains idle, and a `[JOB_ID]-attach.sh` script is generated for interactive debugging [docs/cluster.md:43-80]().
- **Environment Variables**: Supports various environment variables for configuration, including `CONTAINER`, `MOUNTS`, `HF_HOME`, `WANDB_API_KEY`, and `GPUS_PER_NODE` [docs/cluster.md:98-152]().

For details, see [SLURM Deployment](#9.1).

### Kubernetes Deployment

Kubernetes deployment leverages the KubeRay operator and specialized tooling like `nrl-k8s`.

**Key Features:**
- **nrl-k8s CLI**: A command-line utility for managing `RayCluster` and `RayJob` manifests [infra/nrl_k8s/src/nrl_k8s/cli.py:14-38](). It supports various modes like `INTERACTIVE` and `BATCH` [infra/nrl_k8s/src/nrl_k8s/cli.py:135-136]().
- **Disaggregated Architecture**: Supports splitting generation, gym, and training into separate clusters, each with its own `RayCluster` manifest [infra/nrl_k8s/src/nrl_k8s/orchestrate.py:14-31]().
- **KAI Scheduler**: Integrates with the KAI scheduler for gang-scheduling and topology-aware placement on NVIDIA clusters.
- **Manifest Generation**: The `nrl-k8s` tool generates Kubernetes manifests for `RayCluster`, `ComputeDomain`, `DynamoGraphDeployment`, and `ResourceClaimTemplate` [infra/nrl_k8s/src/nrl_k8s/manifest.py]().

For details, see [Kubernetes Deployment](#9.2).

## Resource and Port Configuration

NeMo RL requires specific port ranges to be open for Ray's internal communication and backend services.

| Component | Default Port / Range | Source Reference |
|---|---|---|
| Ray Head Node Port | 1200 | [ray.sub:112]() |
| Ray Client Server Port | 1201 | [ray.sub:113]() |
| Ray Dashboard | 8265 | [ray.sub:115]() |
| Node Manager Port | 1301 | [ray.sub:104]() |
| Object Manager Port | 1303 | [ray.sub:105]() |
| Runtime Env Agent Port | 1305 | [ray.sub:106]() |
| Dashboard Agent gRPC Port | 1307 | [ray.sub:107]() |
| Metrics Export Port | 1309 | [ray.sub:108]() |
| Master Address / TCPStore | 1400-1999 | [nemo_rl/distributed/virtual_cluster.py:114-117]() |
| NeMo RL Generation HTTP Servers | 3000-4999 | [nemo_rl/distributed/virtual_cluster.py:97-98]() |
| NeMo Gym HTTP Servers | 5000-5999 | [nemo_rl/distributed/virtual_cluster.py:99-100]() |
| vLLM Engine Rendezvous | 7000+ (100 per engine) | [nemo_rl/distributed/virtual_cluster.py:103-104]() |
| SGLang Router | 8600-8799 | [nemo_rl/distributed/virtual_cluster.py:110-111]() |
| SGLang Prometheus Metrics | 8800-8999 | [nemo_rl/distributed/virtual_cluster.py:112-113]() |

**Sources:** [ray.sub:104-115](), [nemo_rl/distributed/virtual_cluster.py:97-117]()

---
**Sources:**
- [ray.sub:1-157]()
- [nemo_rl/distributed/virtual_cluster.py:34-178]()
- [docs/cluster.md:1-180]()
- [infra/nrl_k8s/src/nrl_k8s/orchestrate.py:14-61]()
- [infra/nrl_k8s/src/nrl_k8s/cli.py:14-206]()
- [tests/unit/conftest.py:74-197]()
- [nemo_rl/distributed/ray_actor_environment_registry.py:18-63]()
- [tests/unit/distributed/test_virtual_cluster.py:61-177]()
- [tests/unit/distributed/test_topology_placement.py:137-161]()

---

# Page: SLURM Deployment

# SLURM Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [docker/install_apptainer.sh](docker/install_apptainer.sh)
- [docs/cluster.md](docs/cluster.md)
- [docs/design-docs/logger.md](docs/design-docs/logger.md)
- [docs/docker.md](docs/docker.md)
- [docs/testing.md](docs/testing.md)
- [examples/nemo_gym/prefetch_super_all_envs.yaml](examples/nemo_gym/prefetch_super_all_envs.yaml)
- [examples/nemo_gym/prefetch_venvs.py](examples/nemo_gym/prefetch_venvs.py)
- [nemo_rl/distributed/ray_actor_environment_registry.py](nemo_rl/distributed/ray_actor_environment_registry.py)
- [nemo_rl/distributed/virtual_cluster.py](nemo_rl/distributed/virtual_cluster.py)
- [ray.sub](ray.sub)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [tests/unit/distributed/test_topology_placement.py](tests/unit/distributed/test_topology_placement.py)
- [tests/unit/distributed/test_virtual_cluster.py](tests/unit/distributed/test_virtual_cluster.py)
- [tests/unit/environments/test_nemo_gym_utils.py](tests/unit/environments/test_nemo_gym_utils.py)

</details>



This document provides detailed technical documentation for deploying NeMo RL on SLURM clusters using the `ray.sub` script. This page covers the script architecture, cluster lifecycle management, resource allocation, port configuration, and operational sidecars.

For Kubernetes deployment, see [9.2. Kubernetes Deployment](). For interactive debugging, see [9.3. Interactive Development and Debugging]().

---

## Overview

The `ray.sub` script is a SLURM batch submission script that automates the deployment and management of Ray clusters on HPC systems. It handles:

- **Ray Cluster Lifecycle**: Automatic startup of Ray head and worker nodes within a SLURM allocation.
- **Resource Management**: GPU/CPU allocation, GRES detection, and custom Ray resource registration.
- **Container Orchestration**: Enroot/Pyxis container launching with volume mounts and setup commands.
- **Network Configuration**: Management of ports for Ray GCS, object managers, and dashboard agents.
- **Job Execution**: Support for both automated batch commands and interactive attach modes.
- **Sidecar Services**: Log synchronization and cluster health monitoring.

**Sources**: [ray.sub:1-133](), [docs/cluster.md:5-25]()

---

## Script Architecture

### Core Components and Execution Flow

The `ray.sub` script acts as the entry point for SLURM. It records the job start epoch to measure overhead [ray.sub:28]() and sets up traps to ensure timestamped logging on exit [ray.sub:37-38]().

**Diagram: ray.sub Deployment Architecture**
```mermaid
graph TB
    subgraph "SLURM_Environment"
        SBATCH["#SBATCH Directives<br/>nodes, account, partition"]
        ENV_VARS["Environment Variables<br/>CONTAINER, COMMAND, MOUNTS"]
    end
    
    subgraph "ray.sub_Logic"
        GRES["maybe_gres_arg()<br/>Detect GPU resources"]
        CPU_DET["detect_cpus_per_node()<br/>Query Scontrol CPUTot"]
        IP_RES["Node IP Resolution<br/>host/getent/nslookup/ping"]
    end
    
    subgraph "Container_Orchestration"
        SRUN_HEAD["srun (Head Node)<br/>head_cmd"]
        SRUN_WORKER["srun (Worker Nodes)<br/>worker_cmd"]
    end

    subgraph "Ray_Cluster_Entities"
        RAY_HEAD["ray start --head<br/>GCS, Dashboard, Sidecars"]
        RAY_WORKER["ray start --address<br/>Object Manager, Runtime Agent"]
    end
    
    SBATCH --> ray.sub
    ENV_VARS --> ray.sub
    ray.sub --> GRES
    ray.sub --> CPU_DET
    ray.sub --> IP_RES
    IP_RES --> SRUN_HEAD
    IP_RES --> SRUN_WORKER
    SRUN_HEAD --> RAY_HEAD
    SRUN_WORKER --> RAY_WORKER
```

**Sources**: [ray.sub:1-100](), [ray.sub:180-225](), [ray.sub:434-436]()

### Key Functions

| Function | Location | Purpose |
| :--- | :--- | :--- |
| `maybe_gres_arg()` | [ray.sub:43-59]() | Checks `sinfo` for GPU GRES support and asserts that `GPUS_PER_NODE` matches the partition configuration. |
| `detect_cpus_per_node()` | [ray.sub:64-93]() | Queries `scontrol show node` for the first node in the allocation to determine `CPUTot` for Ray CPU resources. |
| `log_phase()` | [ray.sub:31-33]() | Logs timestamped markers relative to `NRL_JOB_START_EPOCH` to track setup latency. |
| `_get_node_ip_and_free_port` | [nemo_rl/distributed/virtual_cluster.py:153-157]() | Ray actor used internally to find available ports within the defined ranges. |

**Sources**: [ray.sub:31-93](), [nemo_rl/distributed/virtual_cluster.py:153-157]()

---

## Resource Allocation and Topology

### Resource Detection

The script performs automated detection of node capabilities to ensure Ray sees the full hardware capacity. By default, it uses `--exclusive` allocations [ray.sub:3](). 

- **CPUs**: Ray is configured to see all CPUs on the node via `CPUTot` detection [ray.sub:67-68]().
- **GPUs**: The script injects custom resources like `worker_units` and `slurm_managed_ray_cluster` into the Ray start command [ray.sub:301-303]().
- **UV Runtime**: `RAY_ENABLE_UV_RUN_RUNTIME_ENV` is disabled (set to 0) to prevent contention, as NeMo RL manages venvs per node rather than per task [ray.sub:125]().

### Topology-Aware Placement

NeMo RL uses Ray custom resources to encode physical hardware topology, which `RayVirtualCluster` uses for rank assignment.

**Diagram: Topology Resource Mapping**
```mermaid
graph LR
    subgraph "Hardware_Probe (ray.sub)"
        SMI["nvidia-smi -q"]
        SLURM_TOPO["SLURM_TOPOLOGY_ADDR"]
    end

    subgraph "Ray_Custom_Resources"
        NV_DOM["nvlink_domain_&lt;UUID&gt;"]
        TOPO_R["topo_rank"]
    end

    subgraph "Code_Entities (virtual_cluster.py)"
        VC["RayVirtualCluster"]
        SORT["_sort_bundle_indices_by_topology()"]
    end

    SMI --> NV_DOM
    SLURM_TOPO --> TOPO_R
    NV_DOM --> VC
    TOPO_R --> VC
    VC --> SORT
```

**Sources**: [nemo_rl/distributed/virtual_cluster.py:132-150](), [ray.sub:301-303](), [tests/unit/distributed/test_topology_placement.py:21-27]()

---

## Port Configuration

NeMo RL uses a specific port layout to avoid the OS ephemeral range (typically 32768-60999). Every service port is pinned below 9000 on systems like GB200 where the floor is low [nemo_rl/distributed/virtual_cluster.py:83-86]().

| Service | Port / Range | Code Reference |
| :--- | :--- | :--- |
| Node Manager | 1301 | [ray.sub:105]() |
| Object Manager | 1303 | [ray.sub:106]() |
| Dashboard Agent | 1307 (gRPC), 1311 (Listen) | [ray.sub:108](), [ray.sub:116]() |
| Ray Dashboard | 8265 | [ray.sub:115]() |
| Master / TCPStore | 1400 - 1999 | [nemo_rl/distributed/virtual_cluster.py:115-116]() |
| Generation HTTP | 3000 - 4999 | [nemo_rl/distributed/virtual_cluster.py:97-98]() |
| NeMo Gym HTTP | 5000 - 5999 | [nemo_rl/distributed/virtual_cluster.py:99-100]() |
| vLLM Rendezvous | 7000 - 8999 | [nemo_rl/distributed/virtual_cluster.py:104-105]() |

**Sources**: [ray.sub:105-116](), [nemo_rl/distributed/virtual_cluster.py:83-116]()

---

## Log Management and Sidecars

### Sidecar Processes

The `ray.sub` script launches two critical sidecar processes on each node to ensure system health and data persistence:

1.  **Monitor Sidecar**: Polls for the existence of an `ENDED` file or the termination of the main job process. If detected, it kills the local Ray processes to clean up the node [ray.sub:251-274]().
2.  **Log-Sync Sidecar**: Periodically (controlled by `RAY_LOG_SYNC_FREQUENCY`) copies Ray logs and Nsight profiles from the container's ephemeral `/tmp/ray` directory to the persistent SLURM log directory [ray.sub:276-308]().

### Batch vs. Interactive Modes

- **Batch Mode**: When `COMMAND` is provided, the script executes it on the head node and automatically shuts down the cluster upon completion [docs/cluster.md:9-25]().
- **Interactive Mode**: If `COMMAND` is empty, the script creates a `JOBID-attach.sh` script. This allows users to attach to the running head node container multiple times to run experiments without re-queueing [docs/cluster.md:43-79]().

**Sources**: [ray.sub:251-308](), [docs/cluster.md:9-79]()

---

## Deployment Configuration

### Environment Variables

Common configuration is passed via environment variables during `sbatch` invocation:

| Variable | Description |
| :--- | :--- |
| `CONTAINER` | Path to the squashfs or docker image. |
| `MOUNTS` | Filesystem paths to mount into the container. |
| `DEDICATED_RAY_HEAD` | If `1`, the first node runs only the head and driver (no GPU actors) [docs/cluster.md:153-158](). |
| `GPUS_PER_NODE` | Number of GPUs to claim per node (default 8; use 4 for GB200) [docs/cluster.md:151-152](). |
| `UV_CACHE_DIR_OVERRIDE`| Shared filesystem path for persistent UV package cache [docs/cluster.md:134-143](). |

**Sources**: [docs/cluster.md:92-173](), [ray.sub:99-101]()

---

# Page: Kubernetes Deployment

# Kubernetes Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [infra/README.md](infra/README.md)
- [infra/examples/disagg-jobset.yaml](infra/examples/disagg-jobset.yaml)
- [infra/examples/disagg-rayclusters.yaml](infra/examples/disagg-rayclusters.yaml)
- [infra/examples/kai-queue.yaml](infra/examples/kai-queue.yaml)
- [infra/examples/rayjob-monolithic.yaml](infra/examples/rayjob-monolithic.yaml)
- [infra/kind/get-helm.sh](infra/kind/get-helm.sh)
- [infra/kind/get-kubectl.sh](infra/kind/get-kubectl.sh)
- [infra/nrl_k8s/examples/qwen3_30b_math_4n_4gpu.gb300.infra.yaml](infra/nrl_k8s/examples/qwen3_30b_math_4n_4gpu.gb300.infra.yaml)
- [infra/nrl_k8s/examples/ultra_48n_pipeclean.gb300.infra.yaml](infra/nrl_k8s/examples/ultra_48n_pipeclean.gb300.infra.yaml)
- [infra/nrl_k8s/examples/ultra_64n_pipeclean.gb300.infra.yaml](infra/nrl_k8s/examples/ultra_64n_pipeclean.gb300.infra.yaml)
- [infra/nrl_k8s/src/nrl_k8s/cli.py](infra/nrl_k8s/src/nrl_k8s/cli.py)
- [infra/nrl_k8s/src/nrl_k8s/config.py](infra/nrl_k8s/src/nrl_k8s/config.py)
- [infra/nrl_k8s/src/nrl_k8s/defaults/defaults.example.yaml](infra/nrl_k8s/src/nrl_k8s/defaults/defaults.example.yaml)
- [infra/nrl_k8s/src/nrl_k8s/inspect.py](infra/nrl_k8s/src/nrl_k8s/inspect.py)
- [infra/nrl_k8s/src/nrl_k8s/k8s.py](infra/nrl_k8s/src/nrl_k8s/k8s.py)
- [infra/nrl_k8s/src/nrl_k8s/manifest.py](infra/nrl_k8s/src/nrl_k8s/manifest.py)
- [infra/nrl_k8s/src/nrl_k8s/orchestrate.py](infra/nrl_k8s/src/nrl_k8s/orchestrate.py)
- [infra/nrl_k8s/src/nrl_k8s/schema.py](infra/nrl_k8s/src/nrl_k8s/schema.py)
- [infra/nrl_k8s/src/nrl_k8s/workdir.py](infra/nrl_k8s/src/nrl_k8s/workdir.py)
- [infra/nrl_k8s/tests/unit/test_cli.py](infra/nrl_k8s/tests/unit/test_cli.py)
- [infra/nrl_k8s/tests/unit/test_manifest.py](infra/nrl_k8s/tests/unit/test_manifest.py)
- [infra/nrl_k8s/tests/unit/test_orchestrate.py](infra/nrl_k8s/tests/unit/test_orchestrate.py)

</details>



This page describes deploying NeMo RL on Kubernetes clusters using the KubeRay operator and the specialized `nrl-k8s` CLI. It covers pod configuration, shared storage setup with PVCs, networking requirements for NCCL, and resource management strategies for disaggregated architectures.

## Prerequisites

### Cluster Access and Infrastructure
To deploy NeMo RL on Kubernetes, you must have authenticated access via `kubectl` and a valid `KUBECONFIG`. The cluster requires the following operators:

| Operator | Purpose |
|----------|---------|
| **NVIDIA GPU Operator** | Provisions GPU resources and drivers to pods. |
| **KubeRay Operator** | Manages Ray cluster lifecycle via `RayCluster` CRDs [infra/nrl_k8s/src/nrl_k8s/cli.py:68-69](). |
| **KAI Scheduler** | Used for fairshare and gang-scheduling [infra/nrl_k8s/examples/qwen3_30b_math_4n_4gpu.gb300.infra.yaml:159-170](). |
| **JobSet Controller** | (Optional) Manages groups of jobs as a single unit [infra/examples/disagg-jobset.yaml:36-39](). |

### Registry Secrets
Create a Kubernetes secret to enable pod image pulls from NVIDIA NGC:
```bash
kubectl create secret docker-registry nvcr-secret \
  --docker-server=nvcr.io \
  --docker-username='$oauthtoken' \
  --docker-password=<YOUR_NGC_API_KEY>
```
This is referenced in infra configurations via `imagePullSecrets` [infra/nrl_k8s/examples/qwen3_30b_math_4n_4gpu.gb300.infra.yaml:101]().

**Sources:** [infra/nrl_k8s/examples/qwen3_30b_math_4n_4gpu.gb300.infra.yaml:100-102](), [infra/nrl_k8s/cli.py:50-115]()

## Storage and Networking

### Shared Workspace (PVC)
NeMo RL requires a shared filesystem (e.g., FSx Lustre or NFS) visible to all pods for code, datasets, and checkpoints [infra/nrl_k8s/examples/qwen3_30b_math_4n_4gpu.gb300.infra.yaml:82-87]().

```yaml
# Example PVC mount in infra config
codeMounts:
  - {mountPath: /opt/nemo-rl, name: rl-workspace, subPath: "${user:}/nemo-rl"}
  - {mountPath: /mnt/rl-workspace, name: rl-workspace}
```
`HF_HOME` should be set to a subdirectory on the shared volume to cache assets [infra/nrl_k8s/examples/qwen3_30b_math_4n_4gpu.gb300.infra.yaml:47-55]().

### Networking for NCCL
For multi-node training, high-performance networking is critical. NeMo RL configurations often use `hostNetwork: true` to bypass Kubernetes networking overhead [infra/nrl_k8s/examples/qwen3_30b_math_4n_4gpu.gb300.infra.yaml:181]().
On GB200/GB300 systems, NCCL MNNVL and RoCE are configured via Dynamic Resource Allocation (DRA) [infra/nrl_k8s/examples/qwen3_30b_math_4n_4gpu.gb300.infra.yaml:4-7]().

**Sources:** [infra/nrl_k8s/examples/qwen3_30b_math_4n_4gpu.gb300.infra.yaml:47-87](), [infra/nrl_k8s/src/nrl_k8s/orchestrate.py:50-56]()

## The nrl-k8s CLI

The `nrl-k8s` tool provides a Hydra-style CLI for managing Kubernetes deployments [infra/nrl_k8s/src/nrl_k8s/cli.py:14-19]().

### Key Commands
- `nrl-k8s run <recipe> --infra <infra_yaml>`: One-shot submission that brings up clusters and runs the entrypoint [infra/nrl_k8s/src/nrl_k8s/orchestrate.py:16-25]().
- `nrl-k8s cluster up`: Idempotently brings up a long-lived Ray cluster [infra/nrl_k8s/src/nrl_k8s/orchestrate.py:114-122]().
- `nrl-k8s cluster down`: Tears down the specified cluster.
- `nrl-k8s check`: Validates the merged recipe and infra configuration and renders the Kubernetes manifests [infra/nrl_k8s/tests/unit/test_cli.py:69-80]().

### Execution Modes
The CLI supports different `RunMode` and `SubmitterMode` options [infra/nrl_k8s/src/nrl_k8s/cli.py:134-137]():
- **Interactive**: Uses `port-forward` and uploads the local working directory to the cluster [infra/nrl_k8s/src/nrl_k8s/cli.py:135]().
- **Batch**: Uses `kubectl exec` and runs code directly from the container image [infra/nrl_k8s/src/nrl_k8s/cli.py:136]().

**Sources:** [infra/nrl_k8s/src/nrl_k8s/cli.py:14-161](), [infra/nrl_k8s/src/nrl_k8s/orchestrate.py:14-111](), [infra/nrl_k8s/src/nrl_k8s/workdir.py:66-83]()

## Disaggregated Architecture

NeMo RL supports disaggregated deployments where generation, environment (Gym), and training roles run on separate Ray clusters [infra/nrl_k8s/src/nrl_k8s/orchestrate.py:60-61]().

### Orchestration Flow
The `orchestrate` module manages the dependency chain [infra/nrl_k8s/src/nrl_k8s/orchestrate.py:18-25]():
1. **Bring up clusters**: Generation -> Gym -> Training using `ensure_cluster` [infra/nrl_k8s/src/nrl_k8s/orchestrate.py:114-122]().
2. **Submit Daemons**: For roles with a `daemon` entrypoint, the CLI submits a Ray Job and waits for a health-check URL [infra/nrl_k8s/src/nrl_k8s/orchestrate.py:19-23]().
3. **Submit Training**: Once dependencies are healthy, the training entrypoint is submitted to the training cluster.

```mermaid
sequenceDiagram
    participant CLI as "nrl-k8s CLI"
    participant K8s as "Kubernetes API"
    participant Gen as "Generation Cluster"
    participant Gym as "Gym Cluster"
    participant Train as "Training Cluster"

    CLI->>K8s: "apply_raycluster (Generation)"
    K8s-->>Gen: "Provision Pods"
    CLI->>Gen: "submit_ray_job (vLLM/SGLang)"
    Gen-->>CLI: "Health Check OK"

    CLI->>K8s: "apply_raycluster (Gym)"
    K8s-->>Gym: "Provision Pods"
    CLI->>Gym: "submit_ray_job (NeMo Gym)"
    Gym-->>CLI: "Health Check OK"

    CLI->>K8s: "apply_raycluster (Training)"
    K8s-->>Train: "Provision Pods"
    CLI->>Train: "submit_training (run_grpo.py)"
```

**Diagram: Disaggregated Orchestration Sequence**
This diagram illustrates the ordered bring-up of clusters and daemons managed by `orchestrate.py` [infra/nrl_k8s/src/nrl_k8s/orchestrate.py:14-31]().

### JobSet-based Deployment
As an alternative to independent `RayCluster` resources, NeMo RL supports `JobSet` for disaggregated runs [infra/examples/disagg-jobset.yaml:1-14](). This provides native failure cascading and predictable DNS names for head discovery without requiring extra sidecars [infra/examples/disagg-jobset.yaml:10-13]().

**Sources:** [infra/nrl_k8s/src/nrl_k8s/orchestrate.py:14-61](), [infra/examples/disagg-jobset.yaml:1-74]()

## Pod Configuration and Resource Claims

### RayCluster Manifests
The manifest generation logic in `nrl-k8s` handles:
- **Topology Awareness**: Configuring `segmentSize` for KAI scheduling [infra/nrl_k8s/examples/qwen3_30b_math_4n_4gpu.gb300.infra.yaml:155]().
- **DRA Resource Claims**: Auto-creating `ComputeDomain` and `RoCE` resource claims based on worker pod specs [infra/nrl_k8s/examples/qwen3_30b_math_4n_4gpu.gb300.infra.yaml:4-7]().

### Resource Limits and Requests
Pod resources are strictly defined to ensure stable scheduling [infra/nrl_k8s/examples/qwen3_30b_math_4n_4gpu.gb300.infra.yaml:61-74]().
```yaml
# Example GB300 worker resources
gpuWorkerResources:
  limits:
    cpu: "132"
    memory: "900Gi"
    nvidia.com/gpu: "4"
  requests:
    cpu: "120"
    memory: "850Gi"
    nvidia.com/gpu: "4"
  claims:
    - {name: compute-domain-channel}
    - {name: roce-channel}
```

**Sources:** [infra/nrl_k8s/src/nrl_k8s/orchestrate.py:50-56](), [infra/nrl_k8s/examples/qwen3_30b_math_4n_4gpu.gb300.infra.yaml:61-98]()

## Code Entity Mapping

The following diagram maps high-level Kubernetes concepts to the specific implementation classes and functions in the `infra/nrl_k8s` package.

```mermaid
graph TD
    subgraph "CLI Layer"
        CLI_Entry["nrl_k8s.cli.main"]
        ConfigLoad["nrl_k8s.config.load_recipe_with_infra"]
    end

    subgraph "Orchestration Layer"
        Orch["nrl_k8s.orchestrate.submit_training"]
        ClusterUp["nrl_k8s.orchestrate.ensure_cluster"]
        DaemonSub["nrl_k8s.orchestrate.submit_daemon"]
        Workdir["nrl_k8s.workdir.stage_workdir"]
    end

    subgraph "Manifest Generation"
        BuildRC["nrl_k8s.manifest.build_raycluster_manifest"]
        BuildDRA["nrl_k8s.manifest.build_compute_domain_manifest"]
    end

    subgraph "K8s Interaction"
        K8sApply["nrl_k8s.k8s.apply_raycluster"]
        K8sWait["nrl_k8s.k8s.wait_for_raycluster_ready"]
    end

    CLI_Entry --> ConfigLoad
    ConfigLoad --> Orch
    Orch --> ClusterUp
    Orch --> DaemonSub
    Orch --> Workdir
    ClusterUp --> BuildRC
    ClusterUp --> BuildDRA
    BuildRC --> K8sApply
    K8sApply --> K8sWait
```

**Diagram: Code Entity Space Mapping**
This diagram bridges the natural language deployment steps to the code entities in `nrl_k8s`. `orchestrate.py` coordinates the high-level logic, while `manifest.py` handles YAML generation and `k8s.py` wraps the `kubernetes` python client [infra/nrl_k8s/src/nrl_k8s/orchestrate.py:14-31](), [infra/nrl_k8s/src/nrl_k8s/k8s.py:1-104]().

**Sources:** [infra/nrl_k8s/src/nrl_k8s/cli.py:14-35](), [infra/nrl_k8s/src/nrl_k8s/orchestrate.py:14-111](), [infra/nrl_k8s/src/nrl_k8s/k8s.py:1-104](), [infra/nrl_k8s/src/nrl_k8s/workdir.py:66-83]()

---

# Page: Interactive Development and Debugging

# Interactive Development and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Makefile](docs/Makefile)
- [docs/about/model-support.md](docs/about/model-support.md)
- [docs/about/performance-summary.md](docs/about/performance-summary.md)
- [docs/assets/nsys-multi-report-view.png](docs/assets/nsys-multi-report-view.png)
- [docs/debugging.md](docs/debugging.md)
- [docs/model-quirks.md](docs/model-quirks.md)
- [docs/nsys-profiling.md](docs/nsys-profiling.md)
- [nemo_rl/distributed/worker_group_utils.py](nemo_rl/distributed/worker_group_utils.py)
- [nemo_rl/distributed/worker_groups.py](nemo_rl/distributed/worker_groups.py)
- [nemo_rl/utils/nsys.py](nemo_rl/utils/nsys.py)
- [nemo_rl/utils/venvs.py](nemo_rl/utils/venvs.py)
- [tests/unit/distributed/test_worker_groups.py](tests/unit/distributed/test_worker_groups.py)

</details>



## Purpose and Scope

This page covers techniques for interactively developing and debugging NeMo RL applications in distributed Ray clusters. Topics include:

- Attaching to running SLURM clusters for interactive experimentation.
- Debugging distributed Ray workers and actors using breakpoints and the Ray Distributed Debugger.
- Port forwarding for accessing the Ray dashboard and debugger.
- Profiling with NVIDIA Nsight Systems using environment-based pattern matching.
- Handling model-specific quirks and diagnostic tools.
- Managing virtual environments across distributed workers.

For cluster setup and configuration, see [9.1 SLURM Deployment]() and [9.2 Kubernetes Deployment]().

## Interactive Cluster Attachment

The `ray.sub` script supports both batch and interactive modes. When launched without a `COMMAND` environment variable, it creates an idle cluster and generates an attach script for interactive access [docs/debugging.md:12-12]().

### Launching an Interactive Cluster

To create an interactive cluster, omit the `COMMAND` variable from the `sbatch` invocation:

```bash
CONTAINER=YOUR_CONTAINER \
MOUNTS="$PWD:$PWD" \
sbatch \
    --nodes=2 \
    --account=YOUR_ACCOUNT \
    --job-name=YOUR_JOBNAME \
    --partition=YOUR_PARTITION \
    --time=1:0:0 \
    --gres=gpu:8 \
    ray.sub
```

Once the Ray cluster is running, an attach script is generated at `{SLURM_JOB_ID}-attach.sh` in the submission directory [docs/debugging.md:77-77]().

### Attach Script Architecture

**Diagram: Interactive Cluster Attachment Mechanism**

```mermaid
graph TB
    subgraph "SLURM Job Allocation"
        HEAD["Ray Head Node<br/>ray-head container"]
        W1["Worker Node 1<br/>ray-worker-1 container"]
        W2["Worker Node 2<br/>ray-worker-2 container"]
    end
    
    subgraph "Generated Attach Script"
        ATTACH["SLURM_JOB_ID-attach.sh<br/>Generated by ray.sub"]
        WORKER_ARG["Worker Index Argument<br/>empty=head, 1-N=workers"]
    end
    
    subgraph "Access Modes"
        INTERACTIVE["Interactive Shell<br/>srun --overlap --pty bash"]
        NONINTERACTIVE["Non-Interactive Command<br/>srun --overlap bash -c COMMAND"]
    end
    
    ATTACH -->|"No args"| HEAD
    ATTACH -->|"Arg 1"| W1
    ATTACH -->|"Arg 2"| W2
    
    ATTACH --> WORKER_ARG
    WORKER_ARG --> INTERACTIVE
    WORKER_ARG --> NONINTERACTIVE
```

Sources: [docs/debugging.md:71-77]()

The attach script provides flexible access to cluster nodes:

| Usage Pattern | Command | Description |
|--------------|---------|-------------|
| Head node (interactive) | `bash {JOB_ID}-attach.sh` | Opens interactive shell on head node |
| Head node (command) | `COMMAND='echo hello' bash {JOB_ID}-attach.sh` | Executes command on head node |
| Worker N (interactive) | `bash {JOB_ID}-attach.sh N` | Opens shell on worker N (1-indexed) |
| Worker N (command) | `COMMAND='...' bash {JOB_ID}-attach.sh N` | Executes command on worker N |

Sources: [docs/debugging.md:77-77]()

## Ray Distributed Debugger

The Ray Distributed Debugger provides IDE-integrated debugging for distributed workers and actors, supporting VS Code and Cursor editors [docs/debugging.md:7-11]().

### Setup Prerequisites

1. **Install Ray Debugger Extension**: Install the Ray Debugger VS Code/Cursor extension [docs/debugging.md:11-11]().
2. **Launch Interactive Cluster**: Use `ray.sub` as described above [docs/debugging.md:12-12]().
3. **Ensure Default Debugger**: Ensure `RAY_DEBUG=legacy` is NOT set to use the default distributed debugger [docs/debugging.md:15-15](). For legacy mode, `RAY_DEBUG=legacy` must be set before `sbatch` [docs/debugging.md:74-75]().

### Port Forwarding Configuration

The Ray dashboard runs on port 8265 on the head node. Forward this port through the SLURM login node:

```bash
# 1. Find the head node from squeue output
squeue --me
# Example output: node-12,node-22,node-30 (first is head)

# 2. Set up SSH tunnel from login node to head node
# Choose LOCAL_PORT that isn't taken (e.g., 52640)
ssh -L 52640:localhost:8265 -N node-12
```

Sources: [docs/debugging.md:22-38]()

### Connecting the Debugger

1. Open the Ray Debugger extension in VS Code/Cursor [docs/debugging.md:49-51]().
2. Click "Add Cluster" and enter `127.0.0.1:52640` (or your chosen local port) [docs/debugging.md:55-61]().
3. Add `breakpoint()` calls in code decorated with `@ray.remote` [docs/debugging.md:14-14]().
4. Run the program; when it hits a breakpoint, select it in the Ray Debugger panel and click "Start Debugging" [docs/debugging.md:65-69]().

## Profiling with Nsight Systems

NeMo RL supports Nsight profiling for Ray workers through environment variable pattern matching [docs/nsys-profiling.md:3-3]().

### Configuration

Set the following environment variables:

- `NRL_NSYS_WORKER_PATTERNS`: Comma-separated list of patterns (e.g., `"*policy*,*vllm*"`). Patterns are matched against worker names using `fnmatch` [docs/nsys-profiling.md:17-21]().
- `NRL_NSYS_PROFILE_STEP_RANGE`: `start:stop` format (1-indexed, inclusive:exclusive) to control captured steps (e.g., `3:5`) [docs/nsys-profiling.md:23-28]().
- `NRL_NSYS_EXTRA_OPTIONS`: (Optional) JSON object to add/override `nsys` CLI flags, such as `gpu-metrics-device` or `cuda-memory-usage` [docs/nsys-profiling.md:33-40]().

### Supported Workers

| Worker Type | Pattern Match String |
|-------------|----------------------|
| `DTensorPolicyWorker` | `"dtensor_policy_worker"` |
| `VllmGenerationWorker` | `"vllm_generation_worker"` |
| `TrtllmAsyncGenerationWorker` | `"trtllm_async_generation_worker"` |
| `MegatronPolicyWorker` | `"megatron_policy_worker"` |

Sources: [docs/nsys-profiling.md:61-64](), [docs/nsys-profiling.md:85-85](), [docs/nsys-profiling.md:98-98]()

### Implementation Details

The configuration is resolved via `get_nsight_config_if_pattern_matches`, which returns a dictionary containing the `nsight` runtime environment setup if the worker name matches the provided patterns [nemo_rl/distributed/worker_group_utils.py:27-37]().

**Diagram: Nsight Profiling Configuration Flow**

```mermaid
graph TD
    ENV["Environment Variables<br/>NRL_NSYS_WORKER_PATTERNS"] --> MATCH["get_nsight_config_if_pattern_matches(worker_name)"]
    MATCH -->|"Match Found"| CFG["nsight_config Dict<br/>capture-range=cudaProfilerApi"]
    CFG --> RAY["Ray runtime_env"]
    RAY --> PROC["Worker Process launched with nsys"]
    
    subgraph "Profiling Trigger"
        TRAIN["Training Step"] -->|maybe_gpu_profile_step| START["policy.start_gpu_profiling()"]
        TRAIN -->|Step Completion| STOP["policy.stop_gpu_profiling()"]
    end
```

Sources: [nemo_rl/distributed/worker_group_utils.py:27-79](), [nemo_rl/utils/nsys.py:62-110](), [docs/nsys-profiling.md:109-109]()

## Model Diagnostics and Quirks

Debugging RL models often involves identifying numerical discrepancies or specific runtime behaviors that affect convergence.

### Common Model Quirks

| Model / Feature | Quirk Description | Debugging / Resolution |
|-----------------|-------------------|-------------------------|
| **Gemma-3** | vLLM dummy weight initialization bug for `normalizer` buffer [docs/model-quirks.md:7-9](). | Force `load_format="auto"` to load full weights at init [docs/model-quirks.md:12-13](). |
| **DeepScaleR** | Convergence issues when CUDA graphs are enabled in vLLM [docs/model-quirks.md:34-36](). | Disable CUDA graphs by setting `enforce_eager: True` [docs/model-quirks.md:39-40](). |
| **vLLM Async** | Rollout timeouts for long sequences [docs/model-quirks.md:41-43](). | Increase `NRL_VLLM_ASYNC_TIMEOUT_SECONDS` (default 600) [docs/model-quirks.md:45-47](). |
| **AutoModel** | `freeze_config` typos fail silently, leading to checkpoint mismatches [docs/model-quirks.md:51-76](). | Verify keys: `freeze_vision_tower`, `freeze_audio_tower`, `freeze_language_model` [docs/model-quirks.md:74-76](). |

Sources: [docs/model-quirks.md:1-80]()

### Diagnostic Logic for GPU Profiling
The `maybe_gpu_profile_step` function in `nemo_rl/utils/nsys.py` manages the lifecycle of a profile capture based on the `step` index [nemo_rl/utils/nsys.py:62-65](). It uses `atexit.register` to ensure `stop_gpu_profiling()` is called even if the script terminates unexpectedly during a profiled step [nemo_rl/utils/nsys.py:97-103]().

## Virtual Environment Management

NeMo RL automates virtual environment creation across distributed nodes to ensure dependency consistency using `uv`.

### `RayWorkerGroup` Initialization
When a `RayWorkerGroup` is created, it can trigger `create_local_venv_on_each_node` if `py_executable` is provided [nemo_rl/distributed/worker_groups.py:218-220](). This uses a `STRICT_SPREAD` placement group to ensure the environment builder runs on every node in the cluster [nemo_rl/utils/venvs.py:163-172]().

### Precedence of Configuration
The `RayWorkerBuilder` handles the merging of configuration options with the following priority (lowest to highest):
1. User-provided `extra_options` [nemo_rl/distributed/worker_groups.py:151-151]().
2. Options required by the worker via `configure_worker` (e.g., `num_gpus`, `env_vars`) [nemo_rl/distributed/worker_groups.py:152-152]().
3. Options set by the `RayWorkerBuilder.__call__` (specifically scheduling strategy) [nemo_rl/distributed/worker_groups.py:153-153]().

**Diagram: Worker Configuration Precedence**

```mermaid
graph TD
    subgraph "Code Entities"
        BUILDER["RayWorkerBuilder.__call__"]
        CONFIG_FN["WorkerClass.configure_worker"]
        EXTRA["User extra_options"]
    end

    EXTRA -->|"Merged into"| MERGE["recursive_merge_options"]
    CONFIG_FN -->|"Overrides"| MERGE
    BUILDER -->|"Final Overrides"| MERGE
    MERGE -->|"Result"| RAY_ACTOR["ray.remote(options=...)"]
```

Sources: [nemo_rl/distributed/worker_groups.py:148-154](), [nemo_rl/distributed/worker_group_utils.py:82-122](), [nemo_rl/utils/venvs.py:151-168]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/actions/test-template/action.yml](.github/actions/test-template/action.yml)
- [.github/workflows/_build_container.yml](.github/workflows/_build_container.yml)
- [.github/workflows/_pr_comment.yml](.github/workflows/_pr_comment.yml)
- [.github/workflows/_submodule_check.yml](.github/workflows/_submodule_check.yml)
- [.github/workflows/cicd-approve-test-queue.yml](.github/workflows/cicd-approve-test-queue.yml)
- [.github/workflows/cicd-main.yml](.github/workflows/cicd-main.yml)
- [.github/workflows/claude-review.yml](.github/workflows/claude-review.yml)
- [.github/workflows/close-inactive-issue-pr.yml](.github/workflows/close-inactive-issue-pr.yml)
- [.github/workflows/community-bot.yml](.github/workflows/community-bot.yml)
- [.github/workflows/detect-secrets.yml](.github/workflows/detect-secrets.yml)
- [.github/workflows/release-docs.yml](.github/workflows/release-docs.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker/Dockerfile](docker/Dockerfile)
- [examples/nemo_gym/prefetch_omni_envs.yaml](examples/nemo_gym/prefetch_omni_envs.yaml)
- [nemo_rl/package_info.py](nemo_rl/package_info.py)
- [pyproject.toml](pyproject.toml)
- [pyrefly.toml](pyrefly.toml)
- [tests/functional/grpo_async_gym.sh](tests/functional/grpo_async_gym.sh)
- [tests/unit/L0_Unit_Tests_Other.sh](tests/unit/L0_Unit_Tests_Other.sh)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page guides developers through contributing to NeMo RL, including setting up a development environment, understanding the testing strategy, navigating the CI/CD pipeline, and building containers. For information about deploying on clusters, see [Cluster Deployment](#9). For interactive debugging workflows, see [Interactive Development and Debugging](#9.3).

---

## Development Environment Setup

### UV Package Manager

NeMo RL uses **UV** (version 0.11.28+) as its primary package manager for fast, reproducible dependency resolution. The project is defined in `pyproject.toml` [pyproject.toml:1-109](). UV manages both core dependencies and optional extras for different backends like `fsdp`, `automodel`, and `vllm` [pyproject.toml:111-125]().

**Installation workflow**:

```mermaid
graph TB
    subgraph "Initial Setup"
        CLONE["Clone Repository<br/>git clone + submodules"]
        UVINSTALL["Install UV<br/>curl astral.sh/uv/0.11.28/install.sh"]
        PYVERSION["Install Python 3.13.14<br/>uv python install 3.13.14"]
    end
    
    subgraph "Dependency Management"
        VENV["Create Virtual Environment<br/>uv venv"]
        SYNC["Install Dependencies<br/>uv sync"]
        EXTRAS["Optional Extras<br/>--extra vllm/sglang/mcore/automodel"]
    end
    
    subgraph "Build System"
        LOCKFILE["uv.lock<br/>Locked dependency versions"]
        WORKSPACE["UV Workspace<br/>nemo-gym, nemo-rl, template-project"]
    end
    
    CLONE --> UVINSTALL
    UVINSTALL --> PYVERSION
    PYVERSION --> VENV
    VENV --> SYNC
    SYNC --> EXTRAS
    
    LOCKFILE --> SYNC
    WORKSPACE --> SYNC
```

**Sources**: [pyproject.toml:1-125](), [uv.lock:1-70](), [docker/Dockerfile:108-113]()

### Submodule Management

NeMo RL integrates external dependencies as git submodules in the `3rdparty/` directory to facilitate workspace-wide dependency resolution. These are managed as members of the UV workspace [uv.lock:65-70]().

| Submodule | Path | Purpose |
|-----------|------|---------|
| **Megatron-Bridge** | `3rdparty/Megatron-Bridge-workspace/Megatron-Bridge` | Checkpoint conversion between HF and Megatron |
| **Automodel** | `3rdparty/Automodel-workspace/Automodel` | Custom model implementations with optimizations |
| **NeMo Gym** | `3rdparty/Gym-workspace/Gym` | Multi-turn RL environments and evaluators [tests/functional/grpo_async_gym.sh:29-30]() |

**Sources**: [uv.lock:65-70](), [tests/functional/grpo_async_gym.sh:29-30]()

---

## Testing Strategy

### Test Level Hierarchy

NeMo RL uses a **four-tier testing strategy** optimized for cost and coverage:

```mermaid
graph LR
    subgraph "Test Levels"
        L0["L0: Unit/Docs/Lint<br/>No GPU required"]
        L1["L1: Functional<br/>L0 + Recipe validation"]
        L2["L2: Convergence<br/>L1 + Full training runs"]
        LFAST["Lfast: Quick Subset<br/>Reuses main container"]
    end
    
    subgraph "Execution Context"
        PR["Pull Request"]
        MERGE["Merge Group"]
        NIGHTLY["Nightly Schedule"]
        DISPATCH["Workflow Dispatch"]
    end
    
    PR -->|Labels| L0
    PR -->|Labels| LFAST
    MERGE --> L1
    NIGHTLY --> L1
    DISPATCH --> L2
```

The pre-flight job in `.github/workflows/cicd-main.yml` determines the test level based on labels like `CI:L0`, `CI:L1`, or `CI:Lfast` [.github/workflows/cicd-main.yml:139-165]().

**Sources**: [.github/workflows/cicd-main.yml:24-35](), [.github/workflows/cicd-main.yml:139-165]()

### Functional Test Execution

Functional tests validate algorithm implementations (GRPO, SFT, DPO) by running small-scale training jobs and checking metrics against thresholds. For example, the `grpo_async_gym.sh` test validates `gen_kl_error` and `validation/accuracy` [tests/functional/grpo_async_gym.sh:98-100]().

| Algorithm | Test Script | Key Metrics Checked |
|-----------|-------------|---------------------|
| **GRPO (Async)** | `tests/functional/grpo_async_gym.sh` | `gen_kl_error`, `validation/accuracy` [tests/functional/grpo_async_gym.sh:98-100]() |
| **Unit Tests** | `tests/unit/L0_Unit_Tests_Other.sh` | Sharded coverage of algorithms, data, and distributed utils [tests/unit/L0_Unit_Tests_Other.sh:22-30]() |

Tests are executed within the container using `uv run coverage run` to track code coverage [tests/functional/grpo_async_gym.sh:55-56]().

**Sources**: [tests/functional/grpo_async_gym.sh:55-100](), [tests/unit/L0_Unit_Tests_Other.sh:22-30]()

---

## CI/CD Pipeline

The CI/CD pipeline is managed via GitHub Actions. It includes quality gates for:
* **DCO Checks**: Ensuring all commits are signed-off.
* **Linting**: Pyrefly static analysis configured via `pyrefly.toml` [pyrefly.toml:1-23]().
* **Container Builds**: Building fresh images for L0/L1/L2 tests unless `image_tag` is overridden [.github/workflows/cicd-main.yml:36-39]().

The pipeline uses a `Test Template` action to standardize docker execution across different runners, mounting test data and handling `uv` virtual environment prefetching at startup [.github/actions/test-template/action.yml:132-138]().

**Sources**: [.github/workflows/cicd-main.yml:14-173](), [.github/actions/test-template/action.yml:132-138](), [pyrefly.toml:1-23]()

---

## Docker and Containerization

### Multi-Stage Build Architecture

The NeMo RL container uses a **hermetic multi-stage build** for reproducibility:

```mermaid
graph TB
    subgraph "Build Stages"
        BASE["Base Stage<br/>CUDA-DL-Base 26.05<br/>UV + Python 3.13.14"]
        HERMETIC["Hermetic Stage<br/>Dependency Sync<br/>Custom vLLM Build"]
        RELEASE["Release Stage<br/>Source Code<br/>Venv Prefetching"]
    end
    
    BASE --> HERMETIC
    HERMETIC --> RELEASE
```

**Key Container Features**:
* **Base Image**: Uses `nvcr.io/nvidia/cuda-dl-base:26.05-cuda13.2-devel-ubuntu24.04` [docker/Dockerfile:26]().
* **UV Integration**: Installs UV version 0.11.28 and pre-compiles heavy dependencies like `transformer-engine` and `flash-attn` [docker/Dockerfile:108-113]().
* **Venv Prefetching**: Pre-creates virtual environments for Ray workers to prevent runtime compilation overhead, stored in `/opt/ray_venvs` [docker/Dockerfile:122]().
* **Fingerprinting**: Generates a container fingerprint to detect environment drifts [.github/actions/test-template/action.yml:137]().

**Sources**: [docker/Dockerfile:26-123](), [.github/actions/test-template/action.yml:132-138]()

---

## Development Environment Setup Details

For detailed setup instructions, including pre-commit hooks and code style conventions, see the following child pages:

*   [CI/CD Pipeline](#10.1) — Detailed GitHub Actions workflow and quality gates.
*   [Testing Strategy](#10.2) — Test levels, recipe validation, and GPU budgets.
*   [Docker and Containerization](#10.3) — Dockerfile structure and multi-stage build details.
*   [Development Environment](#10.4) — Local setup with UV, submodules, and pre-commit hooks.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/contributor-skills/build-and-dependency/SKILL.md](.agents/contributor-skills/build-and-dependency/SKILL.md)
- [.github/actions/test-template/action.yml](.github/actions/test-template/action.yml)
- [.github/workflows/_build_container.yml](.github/workflows/_build_container.yml)
- [.github/workflows/_pr_comment.yml](.github/workflows/_pr_comment.yml)
- [.github/workflows/_submodule_check.yml](.github/workflows/_submodule_check.yml)
- [.github/workflows/cherry-pick-release-commit.yml](.github/workflows/cherry-pick-release-commit.yml)
- [.github/workflows/cicd-approve-test-queue.yml](.github/workflows/cicd-approve-test-queue.yml)
- [.github/workflows/cicd-main.yml](.github/workflows/cicd-main.yml)
- [.github/workflows/claude-review.yml](.github/workflows/claude-review.yml)
- [.github/workflows/close-inactive-issue-pr.yml](.github/workflows/close-inactive-issue-pr.yml)
- [.github/workflows/community-bot.yml](.github/workflows/community-bot.yml)
- [.github/workflows/copyright-check.yml](.github/workflows/copyright-check.yml)
- [.github/workflows/detect-secrets.yml](.github/workflows/detect-secrets.yml)
- [.github/workflows/labeler.yaml](.github/workflows/labeler.yaml)
- [.github/workflows/release-docs.yml](.github/workflows/release-docs.yml)
- [.github/workflows/release-freeze.yml](.github/workflows/release-freeze.yml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/semantic-pull-request.yml](.github/workflows/semantic-pull-request.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docs/ci-cd.md](docs/ci-cd.md)
- [examples/nemo_gym/prefetch_omni_envs.yaml](examples/nemo_gym/prefetch_omni_envs.yaml)
- [nemo_rl/__init__.py](nemo_rl/__init__.py)
- [pyproject.toml](pyproject.toml)
- [pyrefly.toml](pyrefly.toml)
- [tests/functional/grpo_async_gym.sh](tests/functional/grpo_async_gym.sh)
- [tests/unit/L0_Unit_Tests_Other.sh](tests/unit/L0_Unit_Tests_Other.sh)
- [uv.lock](uv.lock)

</details>



## Overview

The NeMo RL CI/CD pipeline implements a sophisticated multi-level testing strategy using GitHub Actions to ensure code quality and correctness across all training algorithms, backends, and deployment configurations. The pipeline dynamically selects test levels based on trigger conditions, manages containerized builds with hermetic dependency locking using `uv`, and enforces strict validation rules for recipes and quality gates.

## Workflow Architecture

The CI/CD pipeline is defined in [.github/workflows/cicd-main.yml:1-498]() and consists of multiple jobs that execute sequentially and conditionally based on test level selection.

### Natural Language to Code Entity Mapping: Workflow Flow

The following diagram maps high-level CI/CD stages to the specific GitHub Action jobs and scripts that implement them.

```mermaid
graph TB
    subgraph "Triggers"
        PR["pull_request<br/>on main or r**"]
        MergeGroup["merge_group<br/>checks_requested"]
        Schedule["schedule<br/>0 9 * * * (nightly)"]
        Dispatch["workflow_dispatch<br/>manual execution"]
    end
    
    subgraph "Pre-flight Job [.github/workflows/cicd-main.yml]"
        PreFlight["pre-flight<br/>evaluate conditions"]
        TestLevel["test_level output<br/>none/docs/Lfast/L0/L1/L2"]
        ImageTag["image_tag output<br/>main or custom"]
    end
    
    subgraph "Quality Checks"
        PRCheck["pr-branch-up-to-date-check<br/>MAX_COMMITS_BEHIND=10"]
        LintCheck["lint-check<br/>pre-commit + ruff + pyrefly"]
        SphinxBuild["sphinx-build<br/>documentation validation"]
    end
    
    subgraph "Build Stage [docker/Dockerfile]"
        BuildContainer["build-container<br/>Dockerfile multi-stage"]
        UVSync["uv sync --locked"]
        PrefetchVenvs["nemo_rl/utils/prefetch_venvs.py"]
    end
    
    subgraph "Test Execution [.github/actions/test-template]"
        DocTests["cicd-doc-tests<br/>tests/docs/Docs_Tests.sh"]
        UnitTests["cicd-unit-tests<br/>tests/unit/L0_Unit_Tests_*.sh"]
        FunctionalTests["cicd-functional-tests<br/>tests/functional/L1_Functional_Tests_GPU.sh"]
        FastFunctional["cicd-fast-functional-tests<br/>FAST=1 subset"]
    end
    
    subgraph "Quality Gates"
        QAGate["CI_QA_Gate<br/>aggregate all results"]
        Coverage["Coverage<br/>upload to Codecov"]
        Notify["notify-nightly-failure<br/>Slack webhook"]
    end
    
    PR --> PreFlight
    MergeGroup --> PreFlight
    Schedule --> PreFlight
    Dispatch --> PreFlight
    
    PreFlight --> TestLevel
    PreFlight --> ImageTag
    
    TestLevel --> PRCheck
    TestLevel --> LintCheck
    TestLevel --> SphinxBuild
    TestLevel --> BuildContainer
    
    BuildContainer --> UVSync
    UVSync --> PrefetchVenvs
    
    BuildContainer --> DocTests
    DocTests --> UnitTests
    UnitTests --> FunctionalTests
    
    ImageTag --> FastFunctional
    
    FunctionalTests --> QAGate
    FastFunctional --> QAGate
    DocTests --> Coverage
    UnitTests --> Coverage
    FunctionalTests --> Coverage
    
    QAGate --> Notify
```

**Figure 1: CI/CD Workflow Architecture**

Sources: [.github/workflows/cicd-main.yml:1-498](), [docker/Dockerfile:1-208](), [.github/actions/test-template/action.yml:1-186]()

## Workflow Triggers and Test Levels

The pipeline supports four trigger types, each with different default test levels determined in the `pre-flight` job:

| Trigger | Default Test Level | Configuration |
|---------|-------------------|---------------|
| `push` (main/PR) | `none` (requires label) | [.github/workflows/cicd-main.yml:16-20]() |
| `schedule` | `L1` (nightly at 9am UTC) | [.github/workflows/cicd-main.yml:21-22]() |
| `workflow_dispatch` | User-specified | [.github/workflows/cicd-main.yml:23-40]() |

### Test Level Definitions

The `test_to_run` input in `workflow_dispatch` defines the available levels [.github/workflows/cicd-main.yml:25-35]():

| Level | Description | Included Tests | GPU Required |
|-------|-------------|----------------|--------------|
| `docs` | Documentation only | Sphinx build, doctests | No |
| `Lfast` | Fast subset with container reuse | Unit + fast functional | Yes |
| `L0` | Unit tests + docs + lint | Unit tests, docs, linting | No |
| `L1` | L0 + functional GPU tests | All unit + functional tests | Yes |
| `L2` | L1 + convergence tests | All tests including long-running | Yes |

Sources: [.github/workflows/cicd-main.yml:25-35]()

## Pre-flight Job and Dynamic Test Selection

The `pre-flight` job ([.github/workflows/cicd-main.yml:49-166]()) determines which test level to execute using conditional logic based on changed files and PR labels.

### Dynamic Selection Logic

The selection follows a priority order:
1. **Manual Override**: If triggered via `workflow_dispatch`, the user input takes precedence [.github/workflows/cicd-main.yml:162-165]().
2. **Nightly Schedule**: Nightly runs default to `L1` [.github/workflows/cicd-main.yml:156-159]().
3. **PR Labels**: Labels like `CI:L0`, `CI:L1`, `CI:L2`, or `CI:Lfast` set the level [.github/workflows/cicd-main.yml:142-150]().
4. **File-based Optimization**: If only documentation files are changed, it defaults to `docs` [.github/workflows/cicd-main.yml:139-141]().

```mermaid
graph TD
    Start["Evaluate conditions"]
    
    CheckDocs{"DOCS_ONLY?<br/>(only .md or docs/** changed)"}
    CheckLabel{"PR label?"}
    CheckTrigger{"Event type?"}
    
    DocsLevel["test_level=docs"]
    LfastLevel["test_level=Lfast"]
    L0Level["test_level=L0"]
    L1Level["test_level=L1"]
    L2Level["test_level=L2"]
    NoneLevel["test_level=none"]
    
    OverrideSchedule{"schedule event?"}
    OverrideDispatch{"workflow_dispatch?"}
    
    ImageTag["Determine image_tag<br/>Lfast/docs=main<br/>dispatch=input"]
    
    Start --> CheckDocs
    CheckDocs -->|true or CI:docs label| DocsLevel
    CheckDocs -->|false| CheckLabel
    
    CheckLabel -->|CI:Lfast| LfastLevel
    CheckLabel -->|CI:L0| L0Level
    CheckLabel -->|CI:L1| L1Level
    CheckLabel -->|CI:L2| L2Level
    CheckLabel -->|no label| CheckTrigger
    
    CheckTrigger -->|not PR| L1Level
    CheckTrigger -->|PR without label| NoneLevel
    
    DocsLevel --> OverrideSchedule
    LfastLevel --> OverrideSchedule
    L0Level --> OverrideSchedule
    L1Level --> OverrideSchedule
    L2Level --> OverrideSchedule
    NoneLevel --> OverrideSchedule
    
    OverrideSchedule -->|yes| L1Override["test_level=L1"]
    OverrideSchedule -->|no| OverrideDispatch
    
    L1Override --> OverrideDispatch
    
    OverrideDispatch -->|yes| DispatchOverride["test_level=inputs.test_to_run"]
    OverrideDispatch -->|no| ImageTag
    
    DispatchOverride --> ImageTag
    ImageTag --> Output["Outputs:<br/>test_level<br/>image_tag"]
```

**Figure 2: Test Level Selection Logic**

Sources: [.github/workflows/cicd-main.yml:117-166]()

## Linting and Quality Gates

The CI pipeline enforces strict code quality through several gates:

1. **DCO Check**: Commits must be signed with `--signoff` to certify the Developer Certificate of Origin.
2. **Pyrefly**: The pipeline uses `pyrefly` for type checking and static analysis. The configuration in `pyrefly.toml` defines the target `python-version` as `3.13.13` [pyrefly.toml:1]() and maintains an allow-list of files that have achieved 100% correctness [pyrefly.toml:37-144](). It replaces complex imports (e.g., `nemo_automodel.*`, `vllm.*`, `ray.*`) with `Any` to simplify analysis [pyrefly.toml:2-23]().
3. **Submodule Integrity**: Workflows ensure submodules are properly initialized and ahead of the target branch.

Sources: [.github/workflows/cicd-main.yml:171-221](), [pyrefly.toml:1-144](), [pyproject.toml:24-104]()

## Container Build Process

The Docker build uses a multi-stage approach defined in [docker/Dockerfile]().

### Dependency Management with UV
The project uses `uv` for high-performance dependency management and virtual environment creation:
- **Locking**: Dependencies are strictly locked in `uv.lock` [uv.lock:1-3]().
- **Base Requirements**: The `pyproject.toml` defines core dependencies including `torch==2.11.0`, `ray[default]>=2.55.1`, and specialized backends like `mooncake-transfer-engine-cuda13` [pyproject.toml:28-108]().
- **Multi-stage Sync**: The `hermetic` stage in the Dockerfile performs `uv sync --locked` to ensure reproducibility [docker/Dockerfile:157-180]().
- **Link Mode**: Uses `UV_LINK_MODE=copy` to ensure the virtual environment is self-contained [docker/Dockerfile:158]().

### Pre-built Virtual Environments
To prevent runtime overhead during distributed Ray training, the container build includes a pre-fetching step:
- **Prefetch Script**: `nemo_rl/utils/prefetch_venvs.py` is executed during the build to pre-populate backend-specific environments [docker/Dockerfile:195-199]().
- **Container Fingerprinting**: A fingerprint is generated to track the container's state, which is validated during test execution [.github/actions/test-template/action.yml:137]().

Sources: [docker/Dockerfile:1-208](), [uv.lock:1-3](), [pyproject.toml:24-109]()

## Test Execution Pipeline

Tests are executed using the `test-template` composite action [.github/actions/test-template/action.yml]().

### Test Sharding and Execution
Tests are split into logical shards to optimize execution time:
- **Unit Tests**: Executed via shards like `tests/unit/L0_Unit_Tests_Other.sh`, which uses `uv run --no-sync` to run `pytest` within the containerized environment [tests/unit/L0_Unit_Tests_Other.sh:30](). This specific shard ignores directories like `models/`, `algorithms/`, and `data/` which are handled by other shards [tests/unit/L0_Unit_Tests_Other.sh:22-28]().
- **Functional Tests**: Covers GPU-intensive end-to-end scenarios like `grpo_async_gym.sh`.
- **Fast Mode**: When `FAST=1` is passed, the runner skips container builds and reuses existing images, only updating the source code and fingerprint [.github/actions/test-template/action.yml:135-138]().

### Natural Language to Code Entity Mapping: Test Execution

```mermaid
graph LR
    subgraph "GHA Runner"
        Template["test-template<br/>(action.yml)"]
    end

    subgraph "Docker Container"
        Prefetch["prefetch_venvs.py"]
        Fingerprint["generate_fingerprint.py"]
        TestRunner["run_unit.sh<br/>(pytest)"]
    end

    Template -->|"docker run"| Prefetch
    Prefetch --> Fingerprint
    Fingerprint --> TestRunner
    TestRunner -->|"uv run pytest"| Code["nemo_rl source"]
```

**Figure 3: Test Execution Data Flow**

Sources: [.github/actions/test-template/action.yml:97-140](), [tests/unit/L0_Unit_Tests_Other.sh:15-41]()

## Release and Versioning

The release process is automated via `release.yaml` and `release-freeze.yml`.

1. **Automated Release**: The `release` job uses templates to build, validate, and publish NeMo-RL to registries using `uv` as the packaging tool [.github/workflows/release.yaml:63-84]().
2. **Code Freeze**: Manual triggers allow cutting release branches (e.g., `r0.6.0`) from `main` [.github/workflows/release-freeze.yml:14-47]().
3. **Docs Release**: Documentation is built and published to Akamai/S3, with options to publish as the "latest" stable version [.github/workflows/release-docs.yml:82-123]().

Sources: [.github/workflows/release.yaml:14-104](), [.github/workflows/release-freeze.yml:14-49](), [.github/workflows/release-docs.yml:1-123]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/recipes/llm/grpo-llama3.1-8b-instruct-1n8g-megatron-fp8-rollouts.v3.yaml](examples/configs/recipes/llm/grpo-llama3.1-8b-instruct-1n8g-megatron-fp8-rollouts.v3.yaml)
- [examples/nemo_gym/run_distillation_nemo_gym.py](examples/nemo_gym/run_distillation_nemo_gym.py)
- [nemo_rl/models/megatron/setup.py](nemo_rl/models/megatron/setup.py)
- [nemo_rl/models/policy/__init__.py](nemo_rl/models/policy/__init__.py)
- [nemo_rl/models/policy/interfaces.py](nemo_rl/models/policy/interfaces.py)
- [nemo_rl/models/policy/lm_policy.py](nemo_rl/models/policy/lm_policy.py)
- [nemo_rl/models/policy/workers/megatron_policy_worker.py](nemo_rl/models/policy/workers/megatron_policy_worker.py)
- [tests/check_metrics.py](tests/check_metrics.py)
- [tests/functional/L1_Functional_Tests_AutoModel.sh](tests/functional/L1_Functional_Tests_AutoModel.sh)
- [tests/functional/L1_Functional_Tests_Eval.sh](tests/functional/L1_Functional_Tests_Eval.sh)
- [tests/functional/L1_Functional_Tests_GRPO_1.sh](tests/functional/L1_Functional_Tests_GRPO_1.sh)
- [tests/functional/L1_Functional_Tests_GRPO_2.sh](tests/functional/L1_Functional_Tests_GRPO_2.sh)
- [tests/functional/L1_Functional_Tests_GRPO_3.sh](tests/functional/L1_Functional_Tests_GRPO_3.sh)
- [tests/functional/L1_Functional_Tests_Gym.sh](tests/functional/L1_Functional_Tests_Gym.sh)
- [tests/functional/L1_Functional_Tests_Megatron_1.sh](tests/functional/L1_Functional_Tests_Megatron_1.sh)
- [tests/functional/L1_Functional_Tests_Megatron_2.sh](tests/functional/L1_Functional_Tests_Megatron_2.sh)
- [tests/functional/L1_Functional_Tests_Megatron_3.sh](tests/functional/L1_Functional_Tests_Megatron_3.sh)
- [tests/functional/L1_Functional_Tests_Other_1.sh](tests/functional/L1_Functional_Tests_Other_1.sh)
- [tests/functional/L1_Functional_Tests_Other_2.sh](tests/functional/L1_Functional_Tests_Other_2.sh)
- [tests/functional/dpo.sh](tests/functional/dpo.sh)
- [tests/functional/eval.sh](tests/functional/eval.sh)
- [tests/functional/eval_async.sh](tests/functional/eval_async.sh)
- [tests/functional/grpo.sh](tests/functional/grpo.sh)
- [tests/functional/grpo_megatron.sh](tests/functional/grpo_megatron.sh)
- [tests/functional/grpo_multiturn.sh](tests/functional/grpo_multiturn.sh)
- [tests/functional/grpo_non_colocated.sh](tests/functional/grpo_non_colocated.sh)
- [tests/functional/sft.sh](tests/functional/sft.sh)
- [tests/run_functional_in_docker.sh](tests/run_functional_in_docker.sh)
- [tests/test_suites/llm/grpo-llama3.1-8b-instruct-1n8g-megatron-fp8-rollouts.v3.sh](tests/test_suites/llm/grpo-llama3.1-8b-instruct-1n8g-megatron-fp8-rollouts.v3.sh)
- [tests/test_suites/llm/grpo-llama3.2-1b-instruct-1n8g-megatron_generation.sh](tests/test_suites/llm/grpo-llama3.2-1b-instruct-1n8g-megatron_generation.sh)
- [tests/test_suites/nightly.txt](tests/test_suites/nightly.txt)
- [tests/unit/models/megatron/test_megatron_setup.py](tests/unit/models/megatron/test_megatron_setup.py)
- [tests/unit/models/policy/test_megatron_worker.py](tests/unit/models/policy/test_megatron_worker.py)
- [tests/unit/test_check_metrics.py](tests/unit/test_check_metrics.py)
- [tests/unit/test_recipes_and_test_suites.py](tests/unit/test_recipes_and_test_suites.py)

</details>



## Purpose and Scope

This document describes NeMo RL's comprehensive testing strategy, including test organization, test levels, test suites, GPU hour budgets, and CI/CD integration. NeMo RL employs a multi-tiered testing approach to ensure both code correctness and algorithmic convergence across diverse backends (DTensor, Megatron) and models.

## Test Level System

NeMo RL uses a hierarchical test level system to balance coverage with execution time and resource utilization. The level is determined by the CI/CD pipeline based on PR labels and change types.

### Test Levels and Triggers

| Level | Name | Description | Trigger |
| :--- | :--- | :--- | :--- |
| **docs** | Documentation | Documentation tests and Sphinx builds only. | Doc-only changes. |
| **Lfast** | Fast Unit | Subset of unit tests excluding expensive Ray/GPU setups. | PRs without specific labels. |
| **L0** | Unit | All unit tests + Docs + Linting. | PR with `CI:L0` label. |
| **L1** | Functional | L0 + End-to-end functional tests on GPUs. | PR with `CI:L1` label or push to `main`. |
| **L2** | Convergence | L1 + Long-running convergence tests. | PR with `CI:L2` label or nightly schedule. |

Sources: [tests/unit/test_recipes_and_test_suites.py:21](), [tests/unit/test_recipes_and_test_suites.py:160-185]()

### Test Level Flow

```mermaid
graph TB
    subgraph "Test Levels"
        docs["docs<br/>Documentation tests only"]
        Lfast["Lfast<br/>Cheap Unit Tests"]
        L0["L0<br/>Full Unit + Docs + Lint"]
        L1["L1<br/>L0 + Functional tests"]
        L2["L2<br/>L1 + Convergence tests"]
    end
    
    subgraph "Trigger Conditions"
        doc_only["Doc-only changes"]
        unlabeled["Unlabeled PR"]
        labeled_pr["Labeled PR (CI:L0/L1)"]
        main_push["Push to main"]
        nightly["Nightly schedule"]
    end
    
    doc_only --> docs
    unlabeled --> Lfast
    labeled_pr --> L0
    main_push --> L1
    nightly --> L2
    
    docs --> sphinx["Sphinx Build"]
    Lfast --> unit_cheap["Unit: Cheap Math/Mocks"]
    L0 --> unit_full["Unit: Full Suite"]
    L1 --> func["Functional: GPU integration"]
    L2 --> conv["Convergence: 1B+ Model Training"]
```

Sources: [tests/unit/test_recipes_and_test_suites.py:21](), [tests/unit/test_recipes_and_test_suites.py:61-129]()

## Test Organization

### Directory Structure

| Directory | Purpose | Test Type |
| :--- | :--- | :--- |
| `tests/unit/` | Pytest-based unit tests for core logic. | L0 / Lfast |
| `tests/functional/` | End-to-end scripts (e.g., `grpo.sh`, `sft.sh`) validating E2E flow. | L1 |
| `tests/test_suites/` | Manifests (`.txt`) and launch scripts (`.sh`) for convergence. | L2 |

### Test Suite Manifests

Test suites are organized into manifest files that list specific shell scripts to execute. These scripts typically map 1:1 to a recipe YAML configuration [tests/unit/test_recipes_and_test_suites.py:208-212]().

| Manifest File | Purpose | Hardware |
| :--- | :--- | :--- |
| `nightly.txt` | Daily validation of GRPO, SFT, DPO, and Distillation. | H100 |
| `release.txt` | Critical path validation for release candidates. | H100 |
| `nightly_gb200.txt` | Daily validation for Blackwell architecture. | GB200 |
| `performance.txt` | Throughput and memory benchmarks. | H100 |

The `nightly.txt` suite provides extensive coverage for both DTensor and Megatron backends, including specialized features like `TransferQueue` (TQ) [tests/test_suites/nightly.txt:143-151](), `SGLang` backend [tests/test_suites/nightly.txt:13-15](), and `FP8` training [tests/test_suites/nightly.txt:91-96]().

Sources: [tests/test_suites/nightly.txt:1-165](), [tests/unit/test_recipes_and_test_suites.py:29-37]()

## Unit Test Architecture

Unit tests are categorized to allow parallel execution in CI. NeMo RL splits them into primary categories like `Generation`, `Policy`, and `Other`.

### Test Runners and Filters
The unit tests utilize specific runners to isolate components. For example, `test_megatron_worker.py` contains unit tests for the `MegatronPolicyWorker` logic, verifying capabilities like `model_owns_packing` [tests/unit/models/policy/test_megatron_worker.py:49-58]() and `model_slices_context_parallel_inputs` [tests/unit/models/policy/test_megatron_worker.py:80-89]().

```mermaid
graph TD
    subgraph "Unit Test Categories"
        other_tests["Unit: Other"]
        gen_tests["Unit: Generation"]
        pol_tests["Unit: Policy"]
    end

    subgraph "Pytest Execution"
        other_tests --> p1["pytest tests/unit/ --ignore=tests/unit/models/"]
        gen_tests --> p2["pytest tests/unit/models/generation/"]
        pol_tests --> p3["pytest tests/unit/models/policy/"]
    end

    subgraph "Backend Specific Marks"
        p3 --> mcore["@pytest.mark.mcore"]
        p3 --> vllm["@pytest.mark.vllm"]
    end
```

Sources: [tests/unit/models/policy/test_megatron_worker.py:46-49](), [tests/unit/models/megatron/test_megatron_setup.py:59-62]()

### Lfast (Fast CI) Mode
To reduce latency, `Lfast` mode excludes expensive tests that spin up Ray clusters or load large models. The configuration validation tests are marked with `@pytest.mark.run_first` to ensure they execute early in the cycle [tests/unit/test_recipes_and_test_suites.py:21]().

Sources: [tests/unit/test_recipes_and_test_suites.py:21]()

## Functional Test Execution

Functional tests validate end-to-end algorithm execution on real GPUs with minimal iterations. They follow a strict "Run and Check" pattern.

### Execution Pattern
Functional scripts (e.g., `tests/functional/grpo.sh`) execute the algorithm for a few steps and use `check_metrics.py` to verify metrics like `train/gen_kl_error` and `train/probs_ratio_clamped` against specific thresholds [tests/functional/grpo.sh:40-45]().

```mermaid
graph LR
    subgraph "Natural Language Requirement"
        req["Verify GRPO stability and KL error"]
    end

    subgraph "Code Entity Space"
        run_grpo["run_grpo.py"]
        check_met["check_metrics.py"]
        tb_dump["json_dump_tb_logs.py"]
        
        run_grpo -- "Produces" --> tb_logs["TensorBoard Logs"]
        tb_logs -- "Processed by" --> tb_dump
        tb_dump -- "Outputs" --> metrics_json["metrics.json"]
        metrics_json -- "Validated by" --> check_met
    end

    req -.-> run_grpo
```

Sources: [tests/functional/grpo.sh:21-45](), [tests/functional/dpo.sh:21-42](), [tests/check_metrics.py:1-20]()

## Recipe and Manifest Validation

NeMo RL ensures that the configuration recipes in `examples/configs/recipes/` stay in sync with the test manifests via `tests/unit/test_recipes_and_test_suites.py`.

### Synchronization Logic
The validation module performs static analysis to ensure:
1.  Every recipe YAML has a corresponding `.sh` test script [tests/unit/test_recipes_and_test_suites.py:208-212]().
2.  Every test script is accounted for in exactly one manifest (e.g., `nightly.txt`) [tests/unit/test_recipes_and_test_suites.py:192-206]().
3.  Algorithm prefixes in filenames match the `ALGO_MAPPING_TO_BASE_YAML` [tests/unit/test_recipes_and_test_suites.py:40-52]().

```python
ALGO_MAPPING_TO_BASE_YAML = {
    "sft": "examples/configs/sft.yaml",
    "dpo": "examples/configs/dpo.yaml",
    "grpo": "examples/configs/grpo_math_1B.yaml",
    "vlm_grpo": "examples/configs/vlm_grpo_3B.yaml",
    "distillation": "examples/configs/distillation_math.yaml",
    "rm": "examples/configs/rm.yaml",
    "dapo": "examples/configs/grpo_math_1B.yaml",
    "prorlv2": "examples/configs/prorlv2.v2.yaml",
    "ppo": "examples/configs/ppo_math_1B_megatron.yaml",
    "mopd": "examples/configs/grpo_math_1B.yaml",
    "gdpo": "examples/configs/gdpo_math_1B.yaml",
}
```

Sources: [tests/unit/test_recipes_and_test_suites.py:40-52](), [tests/unit/test_recipes_and_test_suites.py:191-218]()

## GPU Hour Budgets

To manage costs on large clusters, the nightly test suite is restricted to a specific budget.

### Budget Calculation
The budget is enforced by a dry-run mechanism. It parses the `num_nodes`, `gpus_per_node`, and expected `wall_time` from the test scripts without actually executing the training [tests/unit/test_recipes_and_test_suites.py:220-256]().

```python
# Validation in tests/unit/test_recipes_and_test_suites.py
def test_nightly_compute_stays_below_1300_hours(nightly_test_suite, tracker):
    # Executes DRYRUN=1 ./tools/launch ...
    # total_gpu_hours = sum(job.nodes * job.gpus_per_node * job.walltime)
    assert total_gpu_hours <= 1300
```

Sources: [tests/unit/test_recipes_and_test_suites.py:220-256]()

## Coverage Aggregation

Coverage is collected across all test levels and backends, then aggregated into a single report.

1.  **Collection**: Individual jobs run with `coverage run -a` to append data to `.coverage` files [tests/functional/grpo.sh:21](), [tests/functional/dpo.sh:21]().
2.  **Naming**: Files are typically aggregated at the project root level.
3.  **Combination**: The `coverage combine` command merges these files into a unified dataset.
4.  **Reporting**: Final reports are generated to ensure code paths in `nemo_rl` are exercised [tests/functional/grpo.sh:21]().

Sources: [tests/functional/grpo.sh:21](), [tests/functional/dpo.sh:21](), [tests/functional/sft.sh:24]()

---

# Page: Docker and Containerization

# Docker and Containerization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/actions/test-template/action.yml](.github/actions/test-template/action.yml)
- [.github/workflows/cicd-main.yml](.github/workflows/cicd-main.yml)
- [.python-version](.python-version)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.ngc_pytorch](docker/Dockerfile.ngc_pytorch)
- [docker/install_apptainer.sh](docker/install_apptainer.sh)
- [docs/docker.md](docs/docker.md)
- [examples/nemo_gym/prefetch_omni_envs.yaml](examples/nemo_gym/prefetch_omni_envs.yaml)
- [examples/nemo_gym/prefetch_super_all_envs.yaml](examples/nemo_gym/prefetch_super_all_envs.yaml)
- [examples/nemo_gym/prefetch_venvs.py](examples/nemo_gym/prefetch_venvs.py)
- [pyproject.toml](pyproject.toml)
- [pyrefly.toml](pyrefly.toml)
- [research/README.md](research/README.md)
- [research/template_project/.python-version](research/template_project/.python-version)
- [research/template_project/README.md](research/template_project/README.md)
- [research/template_project/pyproject.toml](research/template_project/pyproject.toml)
- [research/template_project/template_project/worker_extension.py](research/template_project/template_project/worker_extension.py)
- [research/template_project/tests/functional/single_update.sh](research/template_project/tests/functional/single_update.sh)
- [tests/functional/grpo_async_gym.sh](tests/functional/grpo_async_gym.sh)
- [tests/unit/L0_Unit_Tests_Other.sh](tests/unit/L0_Unit_Tests_Other.sh)
- [tests/unit/environments/test_nemo_gym_utils.py](tests/unit/environments/test_nemo_gym_utils.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page documents NeMo RL's Docker containerization strategy, including multi-stage builds, dependency management, and the pre-cached virtual environment workflow. Containers provide reproducible execution environments across development, CI/CD, and production deployments, specifically optimized for high-performance RL workloads using Ray and multiple inference backends.

Key features covered include:
- Multi-stage Docker build process (base/hermetic/release).
- Pre-fetching of specialized virtual environments for Ray workers.
- Support for custom vLLM and TRT-LLM builds within the container.
- Container fingerprinting for environment validation.
- Integration with UV for fast, deterministic dependency management.
- NGC PyTorch base image variant for enterprise environments.

---

## Container Architecture

NeMo RL utilizes a multi-stage build process to optimize layer caching and minimize the final image size while ensuring all specialized dependencies (like Megatron-Core, vLLM, and SGLang) are pre-installed and ready for use.

### Build Stage Flow

```mermaid
graph TD
    subgraph "Stage 1: nemo-rl (Source)"
        A["ADD --keep-git-dir=true RL.git"]
    end
    
    subgraph "Stage 2: base (Environment)"
        B["BASE_IMAGE (cuda-dl-base:26.05)"]
        C["apt-get install (jq, nsight, etc.)"]
        D["Install uv & python (3.13.14)"]
    end
    
    subgraph "Stage 3: hermetic (Dependencies)"
        E["COPY pyproject.toml uv.lock"]
        F["uv sync (Sequential Extras)"]
        G["BUILD_CUSTOM_VLLM (Optional)"]
    end
    
    subgraph "Stage 4: release (Finalization)"
        H["COPY --from=nemo-rl"]
        I["prefetch_venvs.py"]
        J["python-ClassName Wrappers"]
    end

    A --> H
    B --> C --> D --> E
    E --> F --> G --> H
    H --> I --> J
```
**Sources:** [docker/Dockerfile:26-53](), [docker/Dockerfile:126-150](), [docker/Dockerfile:188-220](), [docker/Dockerfile:250-280]()

### Stage Breakdown

1.  **nemo-rl**: A scratch stage that clones the repository. Preserving the `.git` directory is essential for version tracking [docker/Dockerfile:27-29]().
2.  **base**: Sets up the core OS environment. It installs `uv` (version 0.11.28) and Python 3.13.14 [docker/Dockerfile:108-113](). It configures `RAY_ENABLE_UV_RUN_RUNTIME_ENV=0` to prevent Ray from creating redundant environments at runtime, favoring the NeMo RL pre-cached implementation [docker/Dockerfile:121]().
3.  **hermetic**: The dependency resolution stage. It copies manifests and 3rd-party code first to maximize cache hits [docker/Dockerfile:188-190](). It performs sequential `uv sync` for each extra (`vllm`, `sglang`, `mcore`, `automodel`, `modelopt`) to warm the cache and resolve backend-specific dependencies [docker/Dockerfile:209-220]().
4.  **release**: The final production image. It runs `prefetch_venvs.py` to create isolated environments for every worker type defined in the system [docker/Dockerfile:267]().

---

## Dependency Management and UV

NeMo RL relies on `uv` for all dependency operations. The container is configured with `UV_PROJECT_ENVIRONMENT=/opt/nemo_rl_venv` and uses `UV_LINK_MODE=copy` to ensure environment isolation [docker/Dockerfile:157-158]().

### Sequential Sync Strategy
To ensure all optional backends are ready, the Dockerfile syncs them one by one. This populates the `uv` cache with the necessary wheels for different worker types.

| Step | Command | Purpose |
| :--- | :--- | :--- |
| 1 | `uv sync --locked --no-install-project` | Install core dependencies [docker/Dockerfile:209](). |
| 2 | `uv sync --extra vllm` | Warm vLLM backend cache [docker/Dockerfile:211](). |
| 3 | `uv sync --extra sglang` | Warm SGLang backend cache [docker/Dockerfile:212](). |
| 4 | `uv sync --extra mcore` | Warm Megatron-Core backend cache [docker/Dockerfile:213](). |
| 5 | `uv sync --all-groups` | Install dev/test/build tools [docker/Dockerfile:216](). |

**Sources:** [docker/Dockerfile:209-220](), [pyproject.toml:24-109]()

---

## Worker Environment Prefetching

One of the most critical steps in the container build is pre-fetching virtual environments for Ray actors. This avoids the overhead of environment creation during a training job.

### Prefetch Execution
During the build, `prefetch_venvs.py` is invoked to prepare environments for all backends not explicitly skipped via build arguments [docker/Dockerfile:267](). In CI environments, this script is also used to regenerate the container fingerprint at startup when reusing pre-built images [ .github/actions/test-template/action.yml:136-137]().

### Frozen Environment Wrappers
In the container (`NRL_CONTAINER=1`), the prefetch logic generates "frozen environment" wrapper scripts in `/usr/local/bin`. For example, a worker class like `MegatronPolicyWorker` receives a script named `python-MegatronPolicyWorker` that automatically activates its specific virtual environment before execution.

```mermaid
classDiagram
    class ACTOR_ENVIRONMENT_REGISTRY {
        <<dict>>
        VllmGenerationWorker: VLLM_EXECUTABLE
        MegatronPolicyWorker: MCORE_EXECUTABLE
    }
    class prefetch_venvs {
        +prefetch_venvs()
        +create_frozen_environment_symlinks()
    }
    class RayWorkerGroup {
        +worker_venv_dir
        +py_executable
    }

    prefetch_venvs --> ACTOR_ENVIRONMENT_REGISTRY : reads mappings
    RayWorkerGroup ..> /usr/local/bin/python-ClassName : executes via wrapper
```
**Sources:** [docker/Dockerfile:122-123](), [docker/Dockerfile:267](), [ .github/actions/test-template/action.yml:136-137]()

---

## Custom Builds and Build Arguments

The Dockerfile provides hooks to build specialized versions of inference libraries or skip them to reduce image size.

*   **Custom vLLM**: Controlled by `BUILD_CUSTOM_VLLM`. It can pull from a specific Git ref and use pre-compiled wheels if provided [docker/Dockerfile:138-141]().
*   **TRT-LLM Cache**: The build supports seeding TRT-LLM wheels and ccache from external contexts to accelerate builds [docker/Dockerfile:34-40]().
*   **Skip Options**: Build times can be reduced using `SKIP_VLLM_BUILD=1`, `SKIP_SGLANG_BUILD=1`, or `SKIP_TRTLLM_BUILD=1` [docker/Dockerfile:148-150]().

**Sources:** [docker/Dockerfile:138-150](), [docs/docker.md:38-66]()

---

## NGC PyTorch Base Image Variant

A specialized Dockerfile, `docker/Dockerfile.ngc_pytorch`, is available for building NeMo RL on top of the NVIDIA NGC PyTorch container (`nvcr.io/nvidia/pytorch:25.06-py3`).

*   **System Site Packages**: This variant uses `uv venv --system-site-packages` to leverage pre-installed optimized libraries like PyTorch and CUDA [docker/Dockerfile.ngc_pytorch:115]().
*   **Dependency Exclusion**: To avoid overwriting optimized system libraries, `UV_NO_INSTALL_PACKAGES` is used to skip installation of `torch`, `triton`, `transformer-engine`, and `numpy` during `uv sync` [docker/Dockerfile.ngc_pytorch:94-95]().
*   **vLLM Source Build**: vLLM is built from source within the container to ensure compatibility with the specific PyTorch version provided by the NGC base [docker/Dockerfile.ngc_pytorch:61-77]().

**Sources:** [docker/Dockerfile.ngc_pytorch:11-124]()

---

## Build Arguments and Environment Variables

### Key Build Arguments
| Argument | Default | Description |
| :--- | :--- | :--- |
| `BASE_IMAGE` | `nvcr.io/nvidia/cuda-dl-base:26.05...` | The underlying CUDA image [docker/Dockerfile:26](). |
| `PYTHON_VERSION` | `3.13.14` | Target Python version [docker/Dockerfile:110](). |
| `TORCH_CUDA_ARCH_LIST` | `"9.0 10.0"` | Targets H100 and B200 architectures [docker/Dockerfile:161](). |

### Runtime Environment Variables
| Variable | Value | Description |
| :--- | :--- | :--- |
| `NRL_CONTAINER` | `1` | Indicates code is running inside a NeMo RL container [docker/Dockerfile:55](). |
| `NEMO_RL_VENV_DIR` | `/opt/ray_venvs` | Base directory for Ray worker virtual environments [docker/Dockerfile:122](). |
| `LD_LIBRARY_PATH` | Includes AWS EFA paths | Configured for SRD/EFA support on AWS P4/P5 instances [docker/Dockerfile:276](). |

**Sources:** [docker/Dockerfile:26-276](), [docker/Dockerfile.ngc_pytorch:48-59]()

---

## CI/CD Integration

The Docker container is a central artifact in the NeMo RL CI/CD pipeline defined in `cicd-main.yml`.

*   **Test Levels**: The pipeline determines the `test_level` (docs, Lfast, L0, L1, L2) based on PR labels or file changes [ .github/workflows/cicd-main.yml:139-167]().
*   **Image Tagging**: For scheduled runs or PRs, images are tagged using the GitHub run ID or a custom override [ .github/workflows/cicd-main.yml:173-182]().
*   **Fast Execution**: When `FAST=1` is set (e.g., reusing a pre-built container), the test template invokes `prefetch_venvs.py` and generates a new fingerprint to ensure the environment is valid for the current source code [ .github/actions/test-template/action.yml:135-138]().

**Sources:** [ .github/workflows/cicd-main.yml:139-182](), [ .github/actions/test-template/action.yml:127-140]()

---

**Sources for this page:**
- [docker/Dockerfile:1-280]()
- [docker/Dockerfile.ngc_pytorch:1-160]()
- [pyproject.toml:1-109]()
- [docs/docker.md:1-103]()
- [.github/workflows/cicd-main.yml:1-182]()
- [.github/actions/test-template/action.yml:127-140]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/contributor-skills/cicd/SKILL.md](.agents/contributor-skills/cicd/SKILL.md)
- [.agents/contributor-skills/config-conventions/SKILL.md](.agents/contributor-skills/config-conventions/SKILL.md)
- [.agents/contributor-skills/contributing/SKILL.md](.agents/contributor-skills/contributing/SKILL.md)
- [.agents/contributor-skills/copyright/SKILL.md](.agents/contributor-skills/copyright/SKILL.md)
- [.agents/contributor-skills/error-handling/SKILL.md](.agents/contributor-skills/error-handling/SKILL.md)
- [.agents/contributor-skills/linting-and-formatting/SKILL.md](.agents/contributor-skills/linting-and-formatting/SKILL.md)
- [.agents/contributor-skills/review-pr/SKILL.md](.agents/contributor-skills/review-pr/SKILL.md)
- [.agents/contributor-skills/review-pr/advanced.md](.agents/contributor-skills/review-pr/advanced.md)
- [.agents/contributor-skills/testing/SKILL.md](.agents/contributor-skills/testing/SKILL.md)
- [.github/actions/test-template/action.yml](.github/actions/test-template/action.yml)
- [.github/workflows/cicd-main.yml](.github/workflows/cicd-main.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.python-version](.python-version)
- [AGENTS.md](AGENTS.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/Dockerfile.ngc_pytorch](docker/Dockerfile.ngc_pytorch)
- [docs/design-docs/loss-functions.md](docs/design-docs/loss-functions.md)
- [examples/nemo_gym/prefetch_omni_envs.yaml](examples/nemo_gym/prefetch_omni_envs.yaml)
- [pyproject.toml](pyproject.toml)
- [pyrefly.toml](pyrefly.toml)
- [research/README.md](research/README.md)
- [research/template_project/.python-version](research/template_project/.python-version)
- [research/template_project/README.md](research/template_project/README.md)
- [research/template_project/pyproject.toml](research/template_project/pyproject.toml)
- [research/template_project/template_project/worker_extension.py](research/template_project/template_project/worker_extension.py)
- [research/template_project/tests/functional/single_update.sh](research/template_project/tests/functional/single_update.sh)
- [tests/functional/grpo_async_gym.sh](tests/functional/grpo_async_gym.sh)
- [tests/unit/L0_Unit_Tests_Other.sh](tests/unit/L0_Unit_Tests_Other.sh)
- [tests/unit/tools/test_config_cli.py](tests/unit/tools/test_config_cli.py)
- [tools/config_cli.py](tools/config_cli.py)
- [uv.lock](uv.lock)

</details>



This guide details the setup and configuration of a local development environment for NeMo RL. It covers dependency management using `uv`, repository structure with submodules, code style enforcement, and the use of the research template project for rapid experimentation.

## Core Tooling and Prerequisites

NeMo RL is built as a Python-first repository requiring **Python 3.13.14** as specified in the project root and research templates [[.python-version:1-1](), [research/template_project/.python-version:1-1](), [pyproject.toml:16-16]()]. The environment is managed by `uv`, which handles virtual environments, dependency resolution, and script execution.

### Key Development Tools

| Tool | Version | Purpose |
| :--- | :--- | :--- |
| `uv` | 0.11.28 | High-performance Python package and environment manager [[docker/Dockerfile:109-110]()]. |
| `ruff` | 0.9.9 | Fast Python linter and formatter used in pre-commit hooks [[.pre-commit-config.yaml:11-17]()]. |
| `pyrefly` | 3.13.13 | Static analysis tool for type checking and import validation [[pyrefly.toml:1-1](), [.pre-commit-config.yaml:45-54]()]. |
| `taplo` | 0.9.3 | Formatter for TOML configuration files [[.pre-commit-config.yaml:19-23]()]. |

Sources: [[.python-version:1-1](), [pyproject.toml:16-16](), [docker/Dockerfile:109-110](), [.pre-commit-config.yaml:11-54](), [pyrefly.toml:1-1]()]

## Repository Setup

### Cloning and Submodules
The repository relies on internal libraries and 3rd-party dependencies managed as git submodules, such as the `Gym-workspace` [[tests/functional/grpo_async_gym.sh:29-29]()]. To set up the environment:

```bash
git clone --recursive https://github.com/NVIDIA-NeMo/RL.git
cd RL
```

If the repository was cloned without submodules, initialize them manually:
```bash
git submodule update --init --recursive
```

### Dependency Installation with UV
NeMo RL uses `uv sync` to manage the environment. Dependencies are partitioned into groups (e.g., `dev`, `test`) and extras (e.g., `vllm`, `mcore`, `automodel`, `trtllm`) [[pyproject.toml:111-125](), [uv.lock:13-63]()].

```bash
# Standard development install (includes dev/test groups)
uv sync --all-groups

# Install with specific backends and extras
uv sync --extra vllm --extra mcore --extra automodel --extra trtllm
```

The `uv.lock` file ensures reproducible builds across different environments [[uv.lock:1-70]()]. In Docker environments, the build process uses `uv pip` and `uv sync` with `--no-install-package` flags for core libraries like `torch` and `vllm` to leverage optimized base image installations [[docker/Dockerfile.ngc_pytorch:94-124]()].

Sources: [[pyproject.toml:111-125](), [uv.lock:1-70](), [docker/Dockerfile.ngc_pytorch:94-124](), [tests/functional/grpo_async_gym.sh:29-29]()]

## Pre-commit Hooks

Pre-commit hooks are mandatory for ensuring code quality before submission. They are configured in `.pre-commit-config.yaml`.

### Installation and Usage
```bash
# Install hooks into the git lifecycle
uv run --group dev pre-commit install

# Run manually on all files
uv run --group dev pre-commit run --all-files
```

### Configured Checks
1. **Ruff**: Handles formatting and import sorting (using the `I` select) [[.pre-commit-config.yaml:13-17]()].
2. **Pyrefly**: Performs static type checking and project-specific linting via `uv run --group dev pyrefly check` [[.pre-commit-config.yaml:45-54]()]. It includes specific configurations for handling library imports like `nemo_automodel`, `transformers`, and `vllm` [[pyrefly.toml:2-23]()].
3. **Config Minimization**: The `configs-minimize-check` hook ensures that YAML recipes in `examples/configs/recipes/` are minimized relative to their `defaults` parent using `tools/config_cli.py` [[.pre-commit-config.yaml:69-81]()].
4. **Markdown Linting**: Disallows underscores in Markdown filenames to maintain consistent URL structure [[.pre-commit-config.yaml:25-42]()].

Sources: [[.pre-commit-config.yaml:11-81](), [pyrefly.toml:1-23]()]

## Configuration Management Tool (`config_cli.py`)

The `tools/config_cli.py` utility is a standalone tool (it does not depend on the `nemo_rl` package) for manipulating YAML configurations [[tools/config_cli.py:1-20]()].

### Core Commands
- **expand**: Resolves all `defaults` inheritance and OmegaConf interpolations to show the final resolved config [[tools/config_cli.py:23]()].
- **minimize**: Removes keys from a child config that are identical to the parent defined in its `defaults` chain, keeping recipes clean [[tools/config_cli.py:24-28]()].
- **minimize-check**: Validates if a config is already minimized; used in CI/CD and pre-commit [[tools/config_cli.py:29-31]()].
- **compare**: Compares two configurations and highlights differences [[tools/config_cli.py:58-59]()].

### Implementation Details
The tool implements a `merge_with_override` function that respects the `_override_` marker. This allows a child config to completely replace a parent dictionary section rather than performing a deep merge [[tools/config_cli.py:86-100]()].

Sources: [[tools/config_cli.py:1-100](), [tests/unit/tools/test_config_cli.py:166-210]() (inferred from file list)]

## Research Template Project

For new experiments, the `research/template_project/` directory provides a standardized starting point [[research/README.md:7-21]() (inferred from file list)].

### Structure and Customization
1. **Copying**: Developers should copy the template to a new location within the `research/` directory: `cp -r research/template_project research/my_experiment` [[research/template_project/README.md:8]() (inferred from file list)].
2. **Worker Extensions**: To add custom logic to policy workers, subclass `DTensorPolicyWorkerV2` (or similar) and register it in the `ACTOR_ENVIRONMENT_REGISTRY` mapping it to a `PY_EXECUTABLES` backend [[research/template_project/README.md:34-48]() (inferred from file list)].

### Data Flow: Single Update Loop
The `single_update.py` script illustrates the interaction between the driver and Ray-based actors:

**Diagram: Training Loop Sequence**
```mermaid
sequenceDiagram
    participant Driver as "Driver (single_update.py)"
    participant Ray as "Ray Cluster"
    participant Policy as "Policy Worker (DTensorPolicyWorkerV2Extension)"
    participant Gen as "Generation Backend (vLLM)"

    Driver->>Ray: "init_ray()"
    Driver->>Policy: "Instantiate Workers"
    Driver->>Gen: "Initialize Engine"
    
    loop "Training Step"
        Driver->>Policy: "run_all_workers('train_step')"
        Policy->>Policy: "Compute Loss & Update Weights"
        Driver->>Policy: "prepare_refit_info()"
        Policy-->>Driver: "Return Weight Metadata"
        Driver->>Gen: "refit_policy_generation(weight_info)"
        Gen->>Gen: "Update Inference Weights"
        Driver->>Gen: "generate(prompts)"
        Gen-->>Driver: "Return Trajectories"
    end
```

### Environment Registry Mapping
The system maps research code to execution environments to ensure dependencies are resolved correctly across the Ray cluster:

**Diagram: Research Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CustomLogic["Custom Research Logic"]
        DTensorBackend["DTensor Training Backend"]
    end

    subgraph "Code Entity Space"
        WorkerClass["template_project.worker_extension.DTensorPolicyWorkerV2Extension"]
        Registry["ACTOR_ENVIRONMENT_REGISTRY"]
        Exec["PY_EXECUTABLES.AUTOMODEL"]
    end

    CustomLogic --> WorkerClass
    WorkerClass --> Registry
    Registry --> Exec
    Exec --> DTensorBackend
```

Sources: [[research/template_project/README.md:1-48](), [research/README.md:7-50]() (inferred from file list)]

## Docker-based Development

For environments requiring strict consistency (e.g., NGC base images), the `docker/Dockerfile.ngc_pytorch` and `docker/Dockerfile` are provided [[docker/Dockerfile:1-26](), [docker/Dockerfile.ngc_pytorch:1-11]()].

### Container Environment Variables
The Docker environment enforces specific behaviors to optimize performance and stability:
- `RAY_ENABLE_UV_RUN_RUNTIME_ENV=0`: Disables Ray's default uv behavior to prevent contention during large dependency resolution [[docker/Dockerfile:121-121](), [docker/Dockerfile.ngc_pytorch:57-57]()].
- `NEMO_RL_VENV_DIR=/opt/ray_venvs`: Centralized location for Ray worker virtual environments [[docker/Dockerfile:122-122](), [docker/Dockerfile.ngc_pytorch:58-58]()].
- `NEMO_RL_PY_EXECUTABLES_SYSTEM=1`: In release builds, forces workers to use the pre-installed system environment [[docker/Dockerfile.ngc_pytorch:141-141]()].
- `UV_PROJECT_ENVIRONMENT=/opt/nemo_rl_venv`: Defines the path for the primary virtual environment [[docker/Dockerfile:157-157](), [docker/Dockerfile.ngc_pytorch:88-88]()].

Sources: [[docker/Dockerfile:121-157](), [docker/Dockerfile.ngc_pytorch:57-141]()]

## Testing in Development

The environment supports three levels of testing to validate changes:
1. **Unit Tests**: `uv run --group test pytest tests/unit/`. These are fast, isolated component validations [[tests/unit/L0_Unit_Tests_Other.sh:30-30]()].
2. **Functional Tests**: `uv run bash tests/functional/grpo_async_gym.sh`. These are end-to-end tests with minimal configuration [[tests/functional/grpo_async_gym.sh:55-93]()].
3. **CI/CD Levels**: The CI/CD pipeline categorizes tests into `Lfast`, `L0`, `L1`, and `L2` based on duration and coverage requirements [[.github/workflows/cicd-main.yml:31-35]()].

Sources: [[tests/unit/L0_Unit_Tests_Other.sh:30-30](), [tests/functional/grpo_async_gym.sh:55-93](), [.github/workflows/cicd-main.yml:31-35]()]

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/environments.md](docs/guides/environments.md)
- [docs/guides/eval.md](docs/guides/eval.md)
- [examples/configs/evals/eval.yaml](examples/configs/evals/eval.yaml)
- [examples/configs/evals/mmlu_pro.yaml](examples/configs/evals/mmlu_pro.yaml)
- [examples/prompts/mmlu_pro.txt](examples/prompts/mmlu_pro.txt)
- [nemo_rl/data/datasets/eval_datasets/__init__.py](nemo_rl/data/datasets/eval_datasets/__init__.py)
- [nemo_rl/data/datasets/response_datasets/aime.py](nemo_rl/data/datasets/response_datasets/aime.py)
- [nemo_rl/environments/games/sliding_puzzle.py](nemo_rl/environments/games/sliding_puzzle.py)
- [nemo_rl/environments/interfaces.py](nemo_rl/environments/interfaces.py)
- [nemo_rl/environments/math_environment.py](nemo_rl/environments/math_environment.py)
- [nemo_rl/evals/answer_parsing.py](nemo_rl/evals/answer_parsing.py)
- [nemo_rl/evals/eval.py](nemo_rl/evals/eval.py)
- [nemo_rl/models/huggingface/common.py](nemo_rl/models/huggingface/common.py)
- [tests/test_suites/release.txt](tests/test_suites/release.txt)
- [tests/unit/data/datasets/test_eval_dataset.py](tests/unit/data/datasets/test_eval_dataset.py)
- [tests/unit/environments/test_math_environment.py](tests/unit/environments/test_math_environment.py)
- [tests/unit/models/generation/test_vllm_large_model.py](tests/unit/models/generation/test_vllm_large_model.py)
- [tests/unit/models/huggingface/test_common.py](tests/unit/models/huggingface/test_common.py)
- [tests/unit/reference_configs/eval.yaml](tests/unit/reference_configs/eval.yaml)
- [tests/unit/test_envs.py](tests/unit/test_envs.py)

</details>



The NeMo RL evaluation framework provides a standardized way to assess model performance across a variety of benchmarks. It supports zero-shot and few-shot evaluation using the `vLLM` backend for high-throughput inference and includes built-in parsers for common reasoning and multiple-choice tasks.

The evaluation system is designed to work with models in HuggingFace format. For models trained within NeMo RL using the PyTorch Distributed Checkpoint (DCP) format, a conversion step is required using `convert_dcp_to_hf.py` before running evaluation [docs/guides/eval.md:9-23]().

### Evaluation Architecture

The evaluation process is orchestrated by `run_eval.py`, which utilizes a `RayVirtualCluster` to manage compute resources and a `VllmGeneration` backend to handle model inference [nemo_rl/evals/eval.py:135-157](). Data is prepared using `eval_collate_fn`, which handles both text-based and multimodal (VLM) data formats [nemo_rl/evals/eval.py:126-131]().

**Evaluation System Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Benchmark Datasets (MMLU, GPQA, MATH)"] --> B["Prompt Templates (.txt)"]
    end

    subgraph "Code Entity Space"
        B --> C["run_eval.py (Entrypoint)"]
        C --> D["EvalConfig (nemo_rl/evals/eval.py)"]
        D --> E["RayVirtualCluster (nemo_rl/distributed/virtual_cluster.py)"]
        E --> F["VllmGeneration (nemo_rl/models/generation/vllm.py)"]
        F --> G["MathEnv (nemo_rl/environments/math_environment.py)"]
        G --> H["eval_pass_k / eval_cons_k (nemo_rl/evals/eval.py)"]
    end
```
**Sources:** [nemo_rl/evals/eval.py:44-63](), [nemo_rl/evals/eval.py:135-157](), [nemo_rl/evals/eval.py:175-215](), [docs/guides/eval.md:38-46]()

---

### Evaluation Framework

The framework is built around the `EvalConfig` and `MasterConfig` structures, which define metrics, sampling parameters, and hardware requirements [nemo_rl/evals/eval.py:44-63](). It supports two primary metrics for assessing model reliability:
*   **pass@k**: An unbiased estimator for the probability that at least one of $k$ generated samples is correct [nemo_rl/evals/eval.py:178-203]().
*   **cons@k**: A self-consistency metric that evaluates the model's ability to arrive at the correct answer across multiple reasoning paths [nemo_rl/evals/eval.py:206-215]().

The `setup` function handles data loading via `DataLoader` using `eval_collate_fn` and manages the initialization of the `VllmGeneration` engine on a `RayVirtualCluster` [nemo_rl/evals/eval.py:74-170](). Evaluation can be performed on local datasets by specifying `problem_key` and `solution_key` in the configuration [nemo_rl/data/datasets/eval_datasets/__init__.py:99-107]().

For details, see [Evaluation Framework](#11.1).

**Sources:** [nemo_rl/evals/eval.py:44-63](), [nemo_rl/evals/eval.py:74-170](), [nemo_rl/evals/eval.py:178-215](), [nemo_rl/data/datasets/eval_datasets/__init__.py:99-107]()

---

### Evaluation Configurations and Benchmarks

NeMo RL includes pre-configured YAML files for standard industry benchmarks. These configurations specify the dataset, the appropriate prompt template, and the required verifier (e.g., `multilingual_multichoice` for MMLU and GPQA) [examples/configs/evals/eval.yaml:1-61](), [docs/guides/eval.md:63-88]().

| Benchmark | Dataset Name | Verifier Type | Config File |
| :--- | :--- | :--- | :--- |
| **MMLU** | `mmlu` | `multilingual_multichoice` | `mmlu.yaml` |
| **GPQA** | `gpqa` | `multilingual_multichoice` | `gpqa_eval.yaml` |
| **MATH** | `math` | `math` | `math_eval.yaml` |
| **AIME** | `AIME2024` | `math` | `eval.yaml` |

The `load_eval_dataset` utility acts as a factory for various benchmark classes including `MathDataset`, `GPQADataset`, and `MMLUDataset` [nemo_rl/data/datasets/eval_datasets/__init__.py:32-110](). It also supports multimodal datasets like `MMAUDataset` and `DailyOmniEvalDataset` [nemo_rl/data/datasets/eval_datasets/__init__.py:82-95](). Users can evaluate against local datasets in CSV or JSONL formats by overriding `data.dataset_name` to a local path [docs/guides/eval.md:69-74]().

For details, see [Evaluation Configurations and Benchmarks](#11.2).

**Sources:** [docs/guides/eval.md:106-114](), [nemo_rl/data/datasets/eval_datasets/__init__.py:32-110](), [examples/configs/evals/eval.yaml:1-61](), [docs/guides/eval.md:63-88]()

---

### Key Components Mapping

The following diagram bridges the conceptual evaluation steps to the specific classes and files implementing them.

**Code Entity Mapping**

```mermaid
graph LR
    subgraph "Configuration"
        "eval.yaml" --> "EvalConfig (nemo_rl/evals/eval.py)"
        "eval.yaml" --> "GenerationConfig (nemo_rl/models/generation/interfaces.py)"
        "eval.yaml" --> "TokenizerConfig (nemo_rl/models/policy.py)"
    end

    subgraph "Execution"
        "run_eval.py" --> "setup()"
        "setup()" --> "VllmGeneration (nemo_rl/models/generation/vllm.py)"
        "setup()" --> "eval_collate_fn (nemo_rl/data/collate_fn.py)"
        "VllmGeneration" --> "RayVirtualCluster (nemo_rl/distributed/virtual_cluster.py)"
    end

    subgraph "Verification"
        "HFVerifyWorker" --> "nemo_rl/environments/math_environment.py"
        "eval_pass_k" --> "nemo_rl/evals/eval.py"
        "load_eval_dataset" --> "nemo_rl/data/datasets/eval_datasets/__init__.py"
    end

    "EvalConfig" -- "configures" --> "setup()"
    "load_eval_dataset" -- "instantiates" --> "MathDataset"
```
**Sources:** [nemo_rl/evals/eval.py:44-90](), [nemo_rl/data/datasets/eval_datasets/__init__.py:32-110](), [nemo_rl/environments/math_environment.py:61-143](), [examples/configs/evals/eval.yaml:1-61]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/environments.md](docs/guides/environments.md)
- [docs/guides/eval.md](docs/guides/eval.md)
- [examples/configs/evals/eval.yaml](examples/configs/evals/eval.yaml)
- [examples/configs/evals/mmlu_pro.yaml](examples/configs/evals/mmlu_pro.yaml)
- [examples/prompts/mmlu_pro.txt](examples/prompts/mmlu_pro.txt)
- [nemo_rl/data/datasets/eval_datasets/__init__.py](nemo_rl/data/datasets/eval_datasets/__init__.py)
- [nemo_rl/data/datasets/response_datasets/aime.py](nemo_rl/data/datasets/response_datasets/aime.py)
- [nemo_rl/environments/games/sliding_puzzle.py](nemo_rl/environments/games/sliding_puzzle.py)
- [nemo_rl/environments/interfaces.py](nemo_rl/environments/interfaces.py)
- [nemo_rl/environments/math_environment.py](nemo_rl/environments/math_environment.py)
- [nemo_rl/evals/answer_parsing.py](nemo_rl/evals/answer_parsing.py)
- [nemo_rl/evals/eval.py](nemo_rl/evals/eval.py)
- [nemo_rl/models/huggingface/common.py](nemo_rl/models/huggingface/common.py)
- [tests/test_suites/release.txt](tests/test_suites/release.txt)
- [tests/unit/data/datasets/test_eval_dataset.py](tests/unit/data/datasets/test_eval_dataset.py)
- [tests/unit/environments/test_math_environment.py](tests/unit/environments/test_math_environment.py)
- [tests/unit/models/generation/test_vllm_large_model.py](tests/unit/models/generation/test_vllm_large_model.py)
- [tests/unit/models/huggingface/test_common.py](tests/unit/models/huggingface/test_common.py)
- [tests/unit/reference_configs/eval.yaml](tests/unit/reference_configs/eval.yaml)
- [tests/unit/test_envs.py](tests/unit/test_envs.py)

</details>



The NeMo RL evaluation framework provides a standardized entrypoint for assessing model performance on various benchmarks. It leverages the **vLLM** backend for high-throughput inference and integrates with specialized environments for automated answer verification and scoring.

## Entrypoint and Workflow

The primary entrypoint for evaluation is `run_eval.py` (which invokes `nemo_rl/evals/eval.py`), a script designed to load a model in HuggingFace format and evaluate it against specified datasets [docs/guides/eval.md:40-42]().

### Data Flow
1.  **Configuration Loading**: The script loads a `MasterConfig` containing `EvalConfig`, `GenerationConfig`, `TokenizerConfig`, `EvalDataConfigType`, and `ClusterConfig` [nemo_rl/evals/eval.py:60-66]().
2.  **Cluster Setup**: A `RayVirtualCluster` is initialized based on the requested number of nodes and GPUs [nemo_rl/evals/eval.py:138-145]().
3.  **Model Initialization**: The `VllmGeneration` backend is instantiated within the cluster. Currently, only the vLLM backend is supported for evaluation [nemo_rl/evals/eval.py:153-157]().
4.  **Dataset Processing**: Datasets are loaded via `load_eval_dataset` and wrapped in a `DataLoader` using `eval_collate_fn` [nemo_rl/evals/eval.py:124-131](), [nemo_rl/data/datasets/eval_datasets/__init__.py:32-34]().
5.  **Inference**: The model generates responses for the prompts. If `num_tests_per_prompt > 1`, multiple samples are generated per prompt to support metrics like `pass@k` [nemo_rl/evals/eval.py:111-112]().
6.  **Verification**: Responses are passed to task-specific verifiers (e.g., `HFVerifyWorker` for math or `MultilingualMultichoiceVerifyWorker` for MMLU) to compute rewards and extract final answers [nemo_rl/environments/math_environment.py:62-173]().

### Natural Language to Code Mapping: Evaluation Loop

The following table bridges high-level evaluation concepts to the specific code entities responsible for them.

| Natural Language Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Main Entrypoint** | `run_eval.py` | `examples/run_eval.py` |
| **Config Schema** | `MasterConfig` | [nemo_rl/evals/eval.py:60-66]() |
| **Inference Engine** | `VllmGeneration` | [nemo_rl/models/generation/vllm.py]() |
| **Evaluation Setup** | `setup` | [nemo_rl/evals/eval.py:74-170]() |
| **Math Verifier** | `HFVerifyWorker` | [nemo_rl/environments/math_environment.py:62]() |
| **Choice Verifier** | `MultilingualMultichoiceVerifyWorker` | [nemo_rl/environments/math_environment.py:146]() |

**Evaluation System Architecture**
```mermaid
graph TD
    subgraph "Configuration_Space"
        EC["EvalConfig"]
        GC["GenerationConfig"]
        DC["EvalDataConfigType"]
    end

    subgraph "Execution_Space_Ray_Cluster"
        RVC["RayVirtualCluster"]
        VLLM["VllmGeneration"]
        ENV["MathEnvironment_or_MultichoiceVerifyWorker"]
    end

    EC --> |"num_tests_per_prompt"| VLLM
    GC --> |"model_name_vllm_cfg"| VLLM
    DC --> |"dataset_name"| DATA["AllTaskProcessedDataset"]

    DATA --> |"Prompts"| VLLM
    VLLM --> |"Responses"| ENV
    ENV --> |"Rewards_Scores"| METRICS["eval_pass_k_or_eval_cons_k"]

    Sources: [nemo_rl/evals/eval.py:46-170](), [nemo_rl/environments/math_environment.py:61-173]()
```

## Supported Evaluation Tasks

The framework supports several benchmark categories, each utilizing different answer parsing and verification logic.

### 1. Mathematical Reasoning (AIME, MATH, MATH-500)
Math evaluation uses the `math_verify` library and specialized workers to handle LaTeX extraction and equivalence checking.

*   **AIME Variants**: Supports AIME 2024, 2025, and 2026 via the response dataset registry [docs/guides/eval.md:108]().
*   **Logic**: Uses `HFVerifyWorker` which employs `LatexExtractionConfig` and `ExprExtractionConfig` to find answers inside `\boxed{}` tags [nemo_rl/environments/math_environment.py:68-74]().
*   **Verification**: Supports multiple implementations: `hf_math_verify` (default) and `dapo_math_verify` [nemo_rl/environments/math_environment.py:100-114]().

### 2. Multiple Choice (MMLU, GPQA, MMLU-Pro)
Multiple choice tasks rely on regex-based parsing to identify the selected option (e.g., A, B, C, D) from the model's response.

*   **GPQA**: Supports "main" and "diamond" variants [nemo_rl/data/datasets/eval_datasets/__init__.py:56-67]().
*   **MMLU**: Includes Multilingual MMLU (MMMLU) covering 14 languages such as `mmlu_zh-cn` [docs/guides/eval.md:111]().
*   **Logic**: `MultilingualMultichoiceVerifyWorker` iterates through `MULTILINGUAL_ANSWER_REGEXES` to find patterns like "Answer: $LETTER" [nemo_rl/environments/math_environment.py:146-173]().
*   **Normalization**: The system uses `answer_parsing.normalize_response` to clean the model output before regex matching [nemo_rl/environments/math_environment.py:169]().

### 3. Metric Computation
The framework computes metrics for model performance:
*   **pass@k**: Calculated using an unbiased estimator for sampling $n$ times and taking $k$ samples [nemo_rl/evals/eval.py:178-203]().
*   **cons@k (Consistency)**: Measures the consistency of the model's answers across multiple samples [nemo_rl/evals/eval.py:206-210]().

Sources: [nemo_rl/environments/math_environment.py:62-173](), [nemo_rl/evals/eval.py:178-210](), [nemo_rl/data/datasets/eval_datasets/__init__.py:32-109]()

## Integration with Training Loop

Evaluation logic is shared with the training lifecycle to provide consistent reward signals and validation metrics.

### Trajectory Collection and Environment Interaction
During training (e.g., GRPO), the model interacts with the same `EnvironmentInterface` used in evaluation for reward computation.

**Environment Interaction Pattern**
```mermaid
sequenceDiagram
    participant P as "Policy_Worker"
    participant E as "EnvironmentInterface"
    participant W as "HFVerifyWorker_Ray_Actor"

    P->>E: "step(message_log_batch, metadata)"
    E->>W: "verify(pred_responses, ground_truths)"
    W-->>E: "return_rewards_extracted_answers"
    E-->>P: "EnvironmentReturn(observations, rewards, terminateds)"

    Sources: [nemo_rl/environments/math_environment.py:76-142](), [nemo_rl/environments/interfaces.py:32-35]()
```

### Key Configuration and Structures
*   **`EvalConfig`**: Defines `metric`, `num_tests_per_prompt`, `seed`, `k_value`, and `save_path` [nemo_rl/evals/eval.py:46-51]().
*   **`EnvironmentReturn`**: A structure containing `observations`, `rewards`, `terminateds`, and `answers` [nemo_rl/environments/interfaces.py:34-35]().
*   **`MathEnvConfig`**: Configures the number of workers and the specific `math_verify_impl` to use [nemo_rl/environments/math_environment.py:43-49]().

Sources: [nemo_rl/evals/eval.py:46-66](), [nemo_rl/environments/math_environment.py:43-49](), [nemo_rl/environments/interfaces.py:32-35]()

## Usage Examples

Evaluation is controlled via YAML files or CLI overrides. The default configuration uses greedy sampling [examples/configs/evals/eval.yaml:12]().

### Standalone Evaluation
To run evaluation on a local dataset with custom keys:
```bash
uv run python examples/run_eval.py \
    --config examples/configs/evals/local_eval.yaml \
    data.dataset_name=/path/to/dataset \
    data.problem_key=Question \
    data.solution_key=Answer
```
[docs/guides/eval.md:69-74]()

### Checkpoint Conversion
The evaluation script requires models in HuggingFace format. If a model was saved as a PyTorch DCP checkpoint, it must be converted:
```bash
uv run python examples/converters/convert_dcp_to_hf.py \
    --config results/grpo/step_170/config.yaml \
    --dcp-ckpt-path results/grpo/step_170/policy/weights/ \
    --hf-ckpt-path results/grpo/hf
```
[docs/guides/eval.md:18-21]()

Sources: [examples/configs/evals/eval.yaml:1-61](), [docs/guides/eval.md:1-87]()

---

# Page: Evaluation Configurations and Benchmarks

# Evaluation Configurations and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/eval.md](docs/guides/eval.md)
- [examples/configs/evals/eval.yaml](examples/configs/evals/eval.yaml)
- [examples/run_eval.py](examples/run_eval.py)
- [nemo_rl/data/datasets/eval_datasets/__init__.py](nemo_rl/data/datasets/eval_datasets/__init__.py)
- [nemo_rl/data/datasets/response_datasets/aime.py](nemo_rl/data/datasets/response_datasets/aime.py)
- [nemo_rl/data/datasets/response_datasets/arrow_text_dataset.py](nemo_rl/data/datasets/response_datasets/arrow_text_dataset.py)
- [nemo_rl/data/processors.py](nemo_rl/data/processors.py)
- [nemo_rl/evals/eval.py](nemo_rl/evals/eval.py)
- [nemo_rl/models/huggingface/common.py](nemo_rl/models/huggingface/common.py)
- [tests/unit/data/datasets/test_arrow_text_dataset.py](tests/unit/data/datasets/test_arrow_text_dataset.py)
- [tests/unit/data/datasets/test_eval_dataset.py](tests/unit/data/datasets/test_eval_dataset.py)
- [tests/unit/data/datasets/test_mmpr_tiny.py](tests/unit/data/datasets/test_mmpr_tiny.py)
- [tests/unit/data/test_data_processor.py](tests/unit/data/test_data_processor.py)
- [tests/unit/models/generation/test_vllm_large_model.py](tests/unit/models/generation/test_vllm_large_model.py)
- [tests/unit/models/huggingface/test_common.py](tests/unit/models/huggingface/test_common.py)
- [tests/unit/reference_configs/eval.yaml](tests/unit/reference_configs/eval.yaml)

</details>



The NeMo RL evaluation framework provides a standardized way to assess the performance of Large Language Models (LLMs) and Vision-Language Models (VLMs) across a variety of reasoning, mathematical, and knowledge-based benchmarks. It utilizes the `vLLM` backend for high-throughput inference and supports both local datasets and popular open-source benchmarks.

## Overview of Evaluation System

The evaluation process is centered around the `run_eval.py` entry point, which leverages `nemo_rl/evals/eval.py` to orchestrate model loading, data streaming, and metric calculation. The system is designed to be highly configurable via YAML files, allowing users to toggle between different datasets, sampling strategies (e.g., greedy vs. pass@k), and hardware configurations.

### Evaluation Architecture

The following diagram illustrates the flow from configuration to metric output, highlighting the relationship between the `MasterConfig` and the underlying Ray infrastructure.

**Evaluation Data and Execution Flow**
```mermaid
graph TD
    subgraph "Configuration Space"
        YAML["eval.yaml / gpqa_eval.yaml"] --> MC["MasterConfig (BaseModel)"]
    end

    subgraph "Execution Space (nemo_rl/evals/eval.py)"
        MC --> SETUP["setup() function"]
        SETUP --> RVC["RayVirtualCluster"]
        SETUP --> VLLM["VllmGeneration Engine"]
        SETUP --> DL["DataLoader (eval_collate_fn)"]
    end

    subgraph "Data Space (nemo_rl/data/)"
        DL --> DS["AllTaskProcessedDataset"]
        DS --> BDD["BatchedDataDict"]
        DS --> LED["load_eval_dataset()"]
    end

    VLLM --> GEN["Generate Responses"]
    GEN --> METRIC["eval_pass_k / eval_cons_k"]
    METRIC --> OUT["Final Score (Score/Total)"]
```
**Sources:** [nemo_rl/evals/eval.py:60-66](), [nemo_rl/evals/eval.py:74-170](), [examples/configs/evals/eval.yaml:1-61](), [nemo_rl/data/datasets/eval_datasets/__init__.py:32-109]()

---

## Supported Benchmarks

NeMo RL includes built-in support for several prominent benchmarks. These are configured by setting the `data.dataset_name` in the YAML configuration. The `load_eval_dataset` function acts as a factory to instantiate the appropriate dataset class.

| Benchmark | Dataset Name (`data.dataset_name`) | Implementation Class | Description |
| :--- | :--- | :--- | :--- |
| **AIME** | `AIME2024`, `AIME2025`, `AIME2026` | `AIMEDataset` | American Invitational Mathematics Examination problems. |
| **GPQA** | `gpqa`, `gpqa_diamond` | `GPQADataset` | Graduate-level Google-Proof Q&A for science. |
| **MATH** | `math`, `math500` | `MathDataset` | Challenging competition-level mathematics problems. |
| **MMLU** | `mmlu` | `MMLUDataset` | Massive Multitask Language Understanding (English). |
| **MMLU-ZH** | `mmlu_ZH-CN` | `MMLUDataset` | Multilingual MMLU for Chinese. |
| **MMLU-Pro** | `mmlu_pro` | `MMLUProDataset` | An enhanced, more difficult version of MMLU. |
| **MMAU** | `mmau` | `MMAUDataset` | Multimodal benchmark for VLM evaluation. |

**Sources:** [docs/guides/eval.md:106-115](), [nemo_rl/data/datasets/eval_datasets/__init__.py:32-109](), [nemo_rl/data/datasets/response_datasets/aime.py:26-56]()

### Multilingual and Multimodal Support
- **MMLU:** The framework supports 14 languages for MMLU. To evaluate a specific language, the format `mmlu_{language_code}` is used (e.g., `mmlu_JA-JP` for Japanese). [docs/guides/eval.md:111-111](), [nemo_rl/data/datasets/eval_datasets/__init__.py:43-49]()
- **VLM:** Datasets like `mmau` and `daily-omni` are identified via `MULTIMODAL_DATASETS` to trigger multimodal processing paths using `get_tokenizer(..., get_processor=True)`. [nemo_rl/data/datasets/eval_datasets/__init__.py:24-29](), [examples/run_eval.py:116-117]()

---

## Configuration Details

Evaluation is governed by the `MasterConfig` structure [nemo_rl/evals/eval.py:60-66](), which aggregates settings for evaluation logic, generation engine, tokenizer, and cluster resources.

### 1. Evaluation Settings (`eval`)
Defined in `EvalConfig` [nemo_rl/evals/eval.py:46-51]():
- `metric`: Supports `pass@k` (unbiased estimator for multiple samples) and `cons@k` (consistency-based scoring).
- `num_tests_per_prompt`: Number of samples to generate for each question.
- `k_value`: The $k$ in pass@k.
- `save_path`: Optional path to save results.

### 2. Generation Settings (`generation`)
NeMo RL uses `vLLM` as the primary backend for evaluation [nemo_rl/evals/eval.py:153-154]():
- `model_name`: Path to a HuggingFace format model or HF Hub ID.
- `vllm_cfg`: Parameters for the vLLM engine, including `tensor_parallel_size`, `pipeline_parallel_size`, and `max_model_len`.
- `temperature`: Set to `0.0` for greedy decoding or `>0` for sampling-based metrics.
**Sources:** [examples/configs/evals/eval.yaml:9-38](), [nemo_rl/evals/eval.py:149-160]()

### 3. Data and Prompting (`data` & `tokenizer`)
- `prompt_file`: Path to a text file for task-specific instructions (e.g., `examples/prompts/cot.txt`).
- `chat_template`: Usually set to `default` to use the model's native template.
- `chat_template_kwargs`: Can enable specific modes like `enable_thinking=true` for Qwen models. [docs/guides/eval.md:53-61]()
- `processor`: Specifies the data processing function, such as `math_hf_data_processor`. [examples/configs/evals/eval.yaml:51]()
**Sources:** [examples/configs/evals/eval.yaml:41-52](), [nemo_rl/data/processors.py:140-149]()

---

## Evaluation Modes

### Local vs. Remote Evaluation
- **Local Mode:** Evaluation on datasets stored on the local filesystem. Configured by providing a path to `data.dataset_name` and specifying `data.problem_key` and `data.solution_key`. This triggers the `LocalMathDataset` loader. [docs/guides/eval.md:69-74](), [nemo_rl/data/datasets/eval_datasets/__init__.py:97-107]()
- **Benchmark Mode:** Uses pre-defined loaders in `nemo_rl/data/datasets/eval_datasets/` which handle specific parsing for standard benchmarks. [nemo_rl/data/datasets/eval_datasets/__init__.py:32-109]()

### Resource Allocation
The `cluster` configuration [nemo_rl/evals/eval.py:97]() determines how many GPUs and nodes are allocated via Ray.
- `gpus_per_node`: Number of GPUs to use for the vLLM engine.
- `num_nodes`: Number of nodes in the Ray cluster.
**Sources:** [nemo_rl/evals/eval.py:135-146](), [examples/configs/evals/eval.yaml:58-61]()

---

## Implementation Logic

The `setup` function [nemo_rl/evals/eval.py:74]() initializes the environment. It validates that if `num_tests_per_prompt > 1`, the sampling parameters (`temperature` and `top_k`) are set correctly to allow for variance [nemo_rl/evals/eval.py:111-114]().

**Metric Calculation Code Entities**
```mermaid
graph LR
    subgraph "Metric Functions (nemo_rl/evals/eval.py)"
        PK["eval_pass_k()"]
        CK["eval_cons_k()"]
    end

    subgraph "Internal Logic"
        SC["eval_single_chunk()"]
        COMB["torch.prod (Combinatorial)"]
    end

    PK --> SC
    SC --> COMB
    
    REWARDS["rewards (torch.Tensor)"] --> PK
    REWARDS --> CK
    ANSWERS["extracted_answers (list)"] --> CK
```
**Sources:** [nemo_rl/evals/eval.py:178-203](), [nemo_rl/evals/eval.py:206-210]()

### Key Functions and Classes
- `eval_pass_k`: Implements an unbiased estimator for the pass@k metric by calculating $1 - \frac{\text{comb}(n-c, k)}{\text{comb}(n, k)}$. [nemo_rl/evals/eval.py:178-203]()
- `AllTaskProcessedDataset`: The core dataset class that applies `task_data_processors` (like `math_hf_data_processor`) to raw samples. [examples/run_eval.py:74-81](), [nemo_rl/data/processors.py:140-149]()
- `VllmGeneration`: The interface for interacting with the vLLM engine on the `RayVirtualCluster`. [nemo_rl/evals/eval.py:157]()
- `AIMEDataset`: An example of a benchmark implementation that formats source data into a uniform `messages` structure with a `user` prompt and `assistant` answer. [nemo_rl/data/datasets/response_datasets/aime.py:26-75]()
- `math_hf_data_processor`: A specific processor that extracts the `ground_truth` from the assistant's message in the dataset for environment-based reward calculation. [nemo_rl/data/processors.py:44-46]() (Referenced via registry).

**Sources:** [nemo_rl/evals/eval.py:178-203](), [nemo_rl/data/processors.py:140-187](), [nemo_rl/data/datasets/response_datasets/aime.py:67-75]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cluster.md](docs/cluster.md)
- [docs/design-docs/logger.md](docs/design-docs/logger.md)
- [docs/testing.md](docs/testing.md)
- [examples/configs/grpo_math_1B.yaml](examples/configs/grpo_math_1B.yaml)
- [examples/configs/grpo_sliding_puzzle.yaml](examples/configs/grpo_sliding_puzzle.yaml)
- [examples/configs/sft_openmathinstruct2.yaml](examples/configs/sft_openmathinstruct2.yaml)
- [nemo_rl/algorithms/async_utils/staleness_sampler.py](nemo_rl/algorithms/async_utils/staleness_sampler.py)
- [nemo_rl/algorithms/grpo.py](nemo_rl/algorithms/grpo.py)
- [nemo_rl/algorithms/grpo_sync.py](nemo_rl/algorithms/grpo_sync.py)
- [nemo_rl/algorithms/loss/loss_functions.py](nemo_rl/algorithms/loss/loss_functions.py)
- [nemo_rl/algorithms/single_controller.py](nemo_rl/algorithms/single_controller.py)
- [nemo_rl/algorithms/utils.py](nemo_rl/algorithms/utils.py)
- [nemo_rl/data_plane/adapters/transfer_queue.py](nemo_rl/data_plane/adapters/transfer_queue.py)
- [nemo_rl/data_plane/column_io.py](nemo_rl/data_plane/column_io.py)
- [nemo_rl/data_plane/schema.py](nemo_rl/data_plane/schema.py)
- [nemo_rl/distributed/ray_actor_environment_registry.py](nemo_rl/distributed/ray_actor_environment_registry.py)
- [nemo_rl/distributed/virtual_cluster.py](nemo_rl/distributed/virtual_cluster.py)
- [nemo_rl/environments/nemo_gym.py](nemo_rl/environments/nemo_gym.py)
- [nemo_rl/experience/interfaces.py](nemo_rl/experience/interfaces.py)
- [nemo_rl/experience/rollout_manager.py](nemo_rl/experience/rollout_manager.py)
- [nemo_rl/experience/rollouts.py](nemo_rl/experience/rollouts.py)
- [nemo_rl/models/generation/interfaces.py](nemo_rl/models/generation/interfaces.py)
- [nemo_rl/models/generation/vllm/utils.py](nemo_rl/models/generation/vllm/utils.py)
- [nemo_rl/models/generation/vllm/vllm_backend.py](nemo_rl/models/generation/vllm/vllm_backend.py)
- [nemo_rl/models/generation/vllm/vllm_generation.py](nemo_rl/models/generation/vllm/vllm_generation.py)
- [nemo_rl/models/generation/vllm/vllm_worker.py](nemo_rl/models/generation/vllm/vllm_worker.py)
- [nemo_rl/models/generation/vllm/vllm_worker_async.py](nemo_rl/models/generation/vllm/vllm_worker_async.py)
- [nemo_rl/models/megatron/setup.py](nemo_rl/models/megatron/setup.py)
- [nemo_rl/models/policy/__init__.py](nemo_rl/models/policy/__init__.py)
- [nemo_rl/models/policy/interfaces.py](nemo_rl/models/policy/interfaces.py)
- [nemo_rl/models/policy/lm_policy.py](nemo_rl/models/policy/lm_policy.py)
- [nemo_rl/models/policy/workers/megatron_policy_worker.py](nemo_rl/models/policy/workers/megatron_policy_worker.py)
- [nemo_rl/utils/logger.py](nemo_rl/utils/logger.py)
- [ray.sub](ray.sub)
- [tests/test_suites/nightly.txt](tests/test_suites/nightly.txt)
- [tests/unit/algorithms/test_grpo.py](tests/unit/algorithms/test_grpo.py)
- [tests/unit/algorithms/test_loss_functions.py](tests/unit/algorithms/test_loss_functions.py)
- [tests/unit/algorithms/test_utils.py](tests/unit/algorithms/test_utils.py)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [tests/unit/data_plane/README.md](tests/unit/data_plane/README.md)
- [tests/unit/data_plane/conftest.py](tests/unit/data_plane/conftest.py)
- [tests/unit/data_plane/test_codec_mooncake.py](tests/unit/data_plane/test_codec_mooncake.py)
- [tests/unit/data_plane/test_seqpack_equivalence.py](tests/unit/data_plane/test_seqpack_equivalence.py)
- [tests/unit/data_plane/test_tq_lifecycle.py](tests/unit/data_plane/test_tq_lifecycle.py)
- [tests/unit/distributed/test_topology_placement.py](tests/unit/distributed/test_topology_placement.py)
- [tests/unit/distributed/test_virtual_cluster.py](tests/unit/distributed/test_virtual_cluster.py)
- [tests/unit/environments/test_nemo_gym.py](tests/unit/environments/test_nemo_gym.py)
- [tests/unit/environments/test_nemo_gym_router_replay.py](tests/unit/environments/test_nemo_gym_router_replay.py)
- [tests/unit/experience/test_rollout_manager.py](tests/unit/experience/test_rollout_manager.py)
- [tests/unit/experience/test_rollouts.py](tests/unit/experience/test_rollouts.py)
- [tests/unit/models/generation/test_vllm_generation.py](tests/unit/models/generation/test_vllm_generation.py)
- [tests/unit/models/generation/test_vllm_utils.py](tests/unit/models/generation/test_vllm_utils.py)
- [tests/unit/models/megatron/test_megatron_setup.py](tests/unit/models/megatron/test_megatron_setup.py)
- [tests/unit/models/policy/test_megatron_worker.py](tests/unit/models/policy/test_megatron_worker.py)
- [tests/unit/reference_configs/grpo_math_1B.yaml](tests/unit/reference_configs/grpo_math_1B.yaml)
- [tests/unit/single_controller/test_rollout_pump.py](tests/unit/single_controller/test_rollout_pump.py)
- [tests/unit/single_controller/test_sampler_interface.py](tests/unit/single_controller/test_sampler_interface.py)
- [tests/unit/single_controller/test_single_controller.py](tests/unit/single_controller/test_single_controller.py)
- [tests/unit/single_controller/test_train_pump.py](tests/unit/single_controller/test_train_pump.py)
- [tests/unit/test_recipes_and_test_suites.py](tests/unit/test_recipes_and_test_suites.py)
- [tests/unit/utils/test_logger.py](tests/unit/utils/test_logger.py)

</details>



This page provides definitions and technical details for codebase-specific terms, jargon, and domain concepts used in NeMo RL. It serves as a reference for engineers to understand the implementation and data flow of the system.

## Core System Concepts

### RayVirtualCluster
A logical abstraction over a Ray cluster that manages resource allocation for different model components (Policy, Reference Model, Reward Model). It handles the mapping of logical "worker groups" to physical Ray nodes and GPUs.
*   **Implementation**: Manages `PlacementGroup` creation and resource requests (CPUs, GPUs) based on the `ClusterConfig`. It tracks node-local resources to ensure optimal placement for colocated workers [nemo_rl/distributed/virtual_cluster.py:68-72]().
*   **Key Function**: `world_size()` returns the total number of available slots in the virtual cluster [nemo_rl/models/policy/lm_policy.py:158-158]().
*   **Sources**: [nemo_rl/distributed/virtual_cluster.py:68-72](), [nemo_rl/models/policy/lm_policy.py:63-158]()

### RayWorkerGroup
A collection of Ray actors (workers) that execute distributed tasks. It provides a unified interface for data distribution and parallel execution across a set of Ray nodes.
*   **Data Flow**: Uses `BatchedDataDict` to shard and distribute data to individual workers based on their rank and parallel group membership [nemo_rl/distributed/worker_groups.py:35-35]().
*   **Sources**: [nemo_rl/distributed/worker_groups.py](), [nemo_rl/models/policy/lm_policy.py:35-35]()

### BatchedDataDict
A specialized dictionary-like structure used to manage and move sharded data across the distributed system. It supports slicing, sharding, and padding for multi-GPU communication.
*   **Usage**: Used in `Policy.train` and `Policy.get_logprobs` to pass data to workers. It encapsulates `DynamicBatchingArgs` and `SequencePackingArgs` to handle complex batching logic [nemo_rl/distributed/batched_data_dict.py:27-32]().
*   **Sources**: [nemo_rl/distributed/batched_data_dict.py:27-32](), [nemo_rl/models/policy/lm_policy.py:27-32]()

---

## Model & Policy Terms

### Policy
The primary abstraction for a trainable language model. It wraps the underlying training backend (DTensor or Megatron) and provides high-level methods for training and inference.
*   **Interface**: Implements `ColocatablePolicyInterface` and `GenerationInterface` [nemo_rl/models/policy/lm_policy.py:61-61]().
*   **Backends**: 
    *   **Megatron**: Uses Megatron-Core for large-scale 6D parallelism, supporting features like `router_replay` for MoE models [nemo_rl/models/policy/lm_policy.py:107-123]().
    *   **DTensor**: Uses PyTorch DTensor and FSDP2. `DTensorPolicyWorkerV2` supports advanced features like DeepEP and HSDP [nemo_rl/models/policy/lm_policy.py:133-143]().
*   **Sources**: [nemo_rl/models/policy/lm_policy.py:60-154](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:139-164]()

### Refit (Weight Synchronization)
The process of synchronizing weights from the training policy workers to the generation (inference) backend workers. This is critical for on-policy RL where the generator must use the latest trained weights.
*   **Mechanism**: Implemented in `MegatronGenerationRefitMixin` and handled via `refit_policy_generation` calls [nemo_rl/models/policy/workers/megatron_policy_worker.py:141-141](), [nemo_rl/algorithms/grpo.py:54-54]().
*   **Sources**: [nemo_rl/models/policy/workers/megatron_policy_worker.py:141-141](), [nemo_rl/algorithms/grpo.py:54-54](), [tests/unit/models/generation/test_vllm_generation.py:29-29]()

### Transfer Queue (TQ)
An abstraction layer for high-performance data transfer between workers, supporting backends like `simple` and `mooncake_cpu`.
*   **Implementation**: Integrated into workers via `TQWorkerMixin` [nemo_rl/models/policy/workers/megatron_policy_worker.py:53-53]().
*   **Sources**: [nemo_rl/models/policy/workers/megatron_policy_worker.py:53-53](), [tests/test_suites/nightly.txt:143-151]()

---

## Algorithm Specific Jargon

### GRPO (Group Relative Policy Optimization)
An RL algorithm that eliminates the need for a separate critic model by computing advantages relative to a group of outputs for the same prompt.
*   **Advantage Estimation**: Configurable via `AdvEstimatorConfig`, supporting "grpo", "gdpo", or "reinforce_plus_plus" [nemo_rl/algorithms/grpo.py:33-39]().
*   **Loss Function**: Employs `ClippedPGLossFn` which implements the clipped policy gradient objective [nemo_rl/algorithms/grpo.py:44-48]().
*   **Sources**: [nemo_rl/algorithms/grpo.py:33-39](), [nemo_rl/algorithms/grpo.py:44-48]()

### GDPO (Group reward-Decoupled Normalization Policy Optimization)
A variant of GRPO for multi-reward RL training where normalization is decoupled per reward component.
*   **Implementation**: Uses `GDPOAdvantageEstimator` and requires `get_gdpo_reward_component_keys` [nemo_rl/algorithms/grpo.py:35-35](), [nemo_rl/algorithms/utils.py:61-61]().
*   **Sources**: [nemo_rl/algorithms/grpo.py:35-35](), [nemo_rl/algorithms/utils.py:61-61]()

### Sequence Packing
A performance optimization that packs multiple variable-length sequences into a single fixed-length tensor to eliminate padding waste.
*   **Implementation**: Managed via `SequencePackingArgs` in `BatchedDataDict`. It is explicitly disabled in certain configurations like `policy.draft` [nemo_rl/models/policy/lm_policy.py:100-106]().
*   **Sources**: [nemo_rl/models/policy/lm_policy.py:100-106](), [nemo_rl/distributed/batched_data_dict.py:30-30]()

---

## Data & Environment Terms

### DatumSpec
The internal data contract representing a single training or rollout example.
*   **Fields**: A `TypedDict` that typically includes `message_log`, `task_name`, and `extra_env_info` [nemo_rl/data/interfaces.py:71-71]().
*   **Sources**: [nemo_rl/data/interfaces.py:71-71](), [nemo_rl/experience/rollouts.py:35-40]()

### Environment (RL Environment)
A Ray actor or local object that evaluates model outputs and provides rewards.
*   **Interface**: Defined in `EnvironmentInterface`, requiring methods like `step` and `global_post_process_and_metrics` [nemo_rl/environments/interfaces.py:87-87]().
*   **Sources**: [nemo_rl/environments/interfaces.py:87-87](), [nemo_rl/environments/nemo_gym.py:44-44]()

---

## System Architecture Diagrams

### Policy Initialization Flow
The following diagram bridges the high-level `Policy` class to the specific backend worker implementations and their initialization steps.

**Diagram: Policy to Worker Mapping**
```mermaid
graph TD
    subgraph "Natural Language / Concept Space"
        A["User Configures Training Backend"]
    end

    subgraph "Code Entity Space (nemo_rl/models/policy/)"
        B["lm_policy.py: Policy Class"]
        C{"Backend Selection Logic"}
        D["workers/megatron_policy_worker.py: MegatronPolicyWorker"]
        E["workers/dtensor_policy_worker.py: DTensorPolicyWorker"]
        F["workers/dtensor_policy_worker_v2.py: DTensorPolicyWorkerV2"]
    end

    A --> B
    B -- "resolve_policy_worker_cls()" --> C
    C -- "megatron_cfg.enabled=true" --> D
    C -- "dtensor_cfg.enabled=true" --> E
    C -- "dtensor_cfg._v2=true" --> F

    subgraph "Backend Setup Actions"
        D_Setup["setup_model_and_optimizer()"]
        E_Mesh["DTensor DeviceMesh Init"]
        F_EP["DeepEP / HSDP Config"]
    end

    D --> D_Setup
    E --> E_Mesh
    F --> F_EP
```
**Sources**: [nemo_rl/models/policy/lm_policy.py:87-157](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:96-102](), [nemo_rl/models/megatron/setup.py:77-81]()

### Data Flow in GRPO Training
This diagram shows how data moves from the `StatefulDataLoader` through the `Policy` and into the distributed workers.

**Diagram: GRPO Data Sharding and Processing**
```mermaid
graph LR
    subgraph "Data Input"
        DL["torchdata: StatefulDataLoader"]
        Batch["Raw Data Batch"]
    end

    subgraph "NeMo RL Core"
        P["lm_policy.py: Policy.train()"]
        BDD["batched_data_dict.py: BatchedDataDict"]
        RWG["worker_groups.py: RayWorkerGroup"]
    end

    subgraph "Distributed Execution"
        Worker["AbstractPolicyWorker.train()"]
        Loss["loss.py: LossFunction.forward()"]
    end

    DL --> Batch
    Batch --> P
    P -- "Wrap in" --> BDD
    BDD -- "Shard via" --> RWG
    RWG -- "Invoke" --> Worker
    Worker --> Loss
```
**Sources**: [nemo_rl/algorithms/grpo.py:28-28](), [nemo_rl/models/policy/lm_policy.py:27-35](), [nemo_rl/distributed/batched_data_dict.py:78-78](), [nemo_rl/models/policy/workers/megatron_policy_worker.py:82-88]()

---

## Infrastructure & Deployment

### GRES (Generic Resources)
Slurm-specific resources (usually GPUs) that must be detected and requested during job submission.
*   **Detection**: Handled in `ray.sub` via the `maybe_gres_arg` function which checks `sinfo` for GPU configurations [ray.sub:43-59]().
*   **Sources**: [ray.sub:43-59]()

### UV (Package Manager)
The primary tool used for dependency management and environment isolation.
*   **Usage**: NeMo RL manages `uv` venvs per node to avoid contention and handles `uv` cache directories inside containers [ray.sub:125-125](), [nemo_rl/environments/nemo_gym.py:77-87]().
*   **Sources**: [ray.sub:125-125](), [nemo_rl/environments/nemo_gym.py:77-87]()

### Nsight Systems
A profiling tool used to optimize GPU kernels and communication patterns.
*   **Integration**: Workers are configured with `runtime_env` containing `nsight` configs if pattern matching is met [nemo_rl/models/generation/vllm/vllm_worker.py:31-31](), [nemo_rl/models/generation/vllm/vllm_worker.py:136-143]().
*   **Sources**: [nemo_rl/models/generation/vllm/vllm_worker.py:31-31](), [nemo_rl/models/generation/vllm/vllm_worker.py:136-143]()