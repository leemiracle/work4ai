# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_and_test_tunix_nightly_regression.yml](.github/workflows/build_and_test_tunix_nightly_regression.yml)
- [.github/workflows/cpu-tests.yml](.github/workflows/cpu-tests.yml)
- [.github/workflows/tpu-nightly-regression.yml](.github/workflows/tpu-nightly-regression.yml)
- [.github/workflows/tpu-tests.yml](.github/workflows/tpu-tests.yml)
- [README.md](README.md)
- [docs/agentic_rl.md](docs/agentic_rl.md)
- [docs/algorithms.md](docs/algorithms.md)
- [docs/design.md](docs/design.md)
- [docs/intro.md](docs/intro.md)
- [docs/models.md](docs/models.md)
- [docs/performance.md](docs/performance.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/rollout.md](docs/rollout.md)
- [pyproject.toml](pyproject.toml)
- [scripts/setup_notebook_tpu_single_host.sh](scripts/setup_notebook_tpu_single_host.sh)
- [tests/examples/deepswe_mllog_utils_test.py](tests/examples/deepswe_mllog_utils_test.py)
- [tests/sft/sft_tpu_smoke_test.sh](tests/sft/sft_tpu_smoke_test.sh)
- [tunix/utils/mllog_utils.py](tunix/utils/mllog_utils.py)

</details>



Tunix (`Tune-in-JAX`) is a JAX-native library designed to streamline the post-training of Large Language Models on TPU and accelerator hardware [README.md:9-10](). It provides efficient and scalable support for supervised fine-tuning, reinforcement learning (RL), and agentic RL workflows across distributed device meshes [README.md:9-16]().

This page provides a high-level overview of Tunix's purpose, architecture, and role in the ML ecosystem. 

- For installation guides, dependency setup (`requirements/`), and running your first job, see [Installation and Getting Started](#1.1).
- For fundamental concepts, design philosophy, and distributed execution models, see [Core Concepts and Architecture](#1.2).
- For development workflows, testing infrastructure, and CI/CD pipelines, see [Development, Testing, and CI/CD](#1.3).

Sources: [README.md:1-29](), [pyproject.toml:1-20]()

## What Tunix Provides

Tunix delivers state-of-the-art training and alignment capabilities across three primary methodologies:

| Methodology | Supported Algorithms / Classes | Key Code Entity / Entry Point |
|-------------|-------------------------------|------------------------------|
| **Supervised Fine-Tuning** | Full Weights, LoRA, QLoRA, DPO, ORPO | `tunix.cli.peft_main` [tests/sft/sft_tpu_smoke_test.sh:18](), `PeftTrainer` |
| **Reinforcement Learning** | PPO, GRPO, GSPO-Token, DAPO, Dr.GRPO | `RLLearner`, `RLCluster` [README.md:48-57]() |
| **Agentic RL** | Multi-turn tool use, async rollout collection | `AgenticRLLearner`, `TrajectoryCollectEngine` [README.md:58-61]() |

Sources: [README.md:42-62](), [pyproject.toml:20-43](), [tests/sft/sft_tpu_smoke_test.sh:18]()

## Position in the JAX Ecosystem

Tunix occupies an intermediate layer between foundational JAX libraries (`flax`, `optax`, `orbax`) and optimized LLM backbones (`maxtext`) [README.md:32-37](). It abstracts away low-level training loops while exposing fine-grained control over model sharding and execution.

Title: "Tunix Ecosystem and Component Mapping"
```mermaid
graph TB
    subgraph "Hardware Layer"
        TPU["TPU v5e/v6e Pods"]
        XLA["XLA Compiler"]
    end
    
    subgraph "Core JAX Stack"
        JAX["jax>=0.6.0 [pyproject.toml:31]()"]
        Flax["flax>=0.12.5 [pyproject.toml:22]()<br/>nnx.Module"]
        Optax["optax<br/>Optimizers"]
        Orbax["orbax-checkpoint>=0.12.0 [pyproject.toml:37]()"]
    end
    
    subgraph "Tunix Framework"
        Models["tunix.models<br/>AutoModel"]
        Training["tunix.training<br/>PeftTrainer"]
        RL["tunix.rl<br/>RLCluster"]
        Generation["tunix.generate<br/>Sampler / VllmSampler"]
    end
    
    subgraph "External Integrations"
        HF["huggingface_hub [pyproject.toml:27]()"]
        vLLM["vLLM / tpu-inference [docs/rollout.md:19]()"]
        SGLang["sglang_jax [docs/rollout.md:20]()"]
        MaxText["MaxText Interop [README.md:77]()"]
    end
    
    XLA --> JAX
    JAX --> Flax
    JAX --> Optax
    JAX --> Orbax
    
    Flax --> Models
    Flax --> Training
    Optax --> Training
    Orbax --> Training
    
    Models --> RL
    Training --> RL
    Models --> Generation
    
    HF --> Models
    vLLM --> Generation
    SGLang --> Generation
    MaxText --> Models
    
    TPU --> XLA
    
    style Tunix Framework fill:#f9f9f9
```

Sources: [README.md:32-39](), [pyproject.toml:20-63]()

## Core Architecture

Tunix is organized into modular subsystems handling model creation, supervised optimization, RL orchestration, and high-performance inference rollout.

Title: "Tunix Architecture and Code Entities"
```mermaid
graph TB
    subgraph "Model Management"
        AutoModel["tunix.models.automodel.AutoModel<br/>from_pretrained()"]
        ModelClasses["Model Implementations<br/>GemmaModel, LlamaModel, QwenModel"]
        LoRA["LoRA / QLoRA Integration<br/>apply_lora_to_model()"]
    end
    
    subgraph "Training Infrastructure"
        PeftTrainer["tunix.sft.PeftTrainer<br/>Base training loop"]
        Trainer["tunix.rl.learners.RLLearner<br/>RL algorithm base"]
        CheckpointMgr["CheckpointManager<br/>Orbax Checkpointing"]
    end
    
    subgraph "RL System"
        RLCluster["tunix.rl.rl_cluster.RLCluster<br/>Device & model orchestration"]
        GRPOLearner["GRPOLearner, PPOLearner<br/>Policy learners"]
        BaseRollout["tunix.rl.rollout.base_rollout.BaseRollout<br/>Generation interface"]
    end
    
    subgraph "Generation"
        Sampler["tunix.generate.Sampler<br/>JAX-native Sampler"]
        VllmSampler["tunix.generate.vllm_sampler.VllmSampler<br/>vLLM Rollout"]
        TokenAdapter["tunix.generate.tokenizer_adapter.Tokenizer<br/>Tokenizer abstraction"]
    end
    
    AutoModel --> ModelClasses
    ModelClasses --> LoRA
    LoRA --> PeftTrainer
    
    PeftTrainer --> Trainer
    Trainer --> GRPOLearner
    
    RLCluster --> GRPOLearner
    ModelClasses --> RLCluster
    
    BaseRollout --> RLCluster
    Sampler --> BaseRollout
    VllmSampler --> BaseRollout
    TokenAdapter --> Sampler
    
    CheckpointMgr --> PeftTrainer
```

Sources: [pyproject.toml:72](), [README.md:32-80](), [docs/rollout.md:32](), [docs/models.md:82]()

## Supported Models and Algorithms

Tunix supports a wide array of transformer architectures across major open model families, loadable via the unified `AutoModel` factory [docs/models.md:70]().

- **Model Families**: Gemma (Gemma, Gemma2, Gemma3, Gemma4), Llama (Llama3, Llama3.1, Llama3.2), and Qwen (Qwen2.5, Qwen3, Qwen3.5), including Mixture-of-Experts (MoE) and multimodal configurations [docs/models.md:9-20]().
- **Supervised Methods**: Full fine-tuning, PEFT/LoRA, Direct Preference Optimization (`DPO`), and Odds Ratio Preference Optimization (`ORPO`) [README.md:42-47]().
- **Reinforcement Learning**: Proximal Policy Optimization (`PPO`), Group Relative Policy Optimization (`GRPO`), Token-level GSPO (`GSPO-Token`), Direct Alignment via Preference Optimization (`DAPO`), and Distributionally Robust GRPO (`Dr.GRPO`) [README.md:48-57]().

Sources: [README.md:42-62](), [docs/models.md:9-20]()

## Key Infrastructure Components

- **Distributed Mesh & Sharding**: Leverages JAX meshes with FSDP (Fully Sharded Data Parallel) and TP (Tensor Parallel) partitioning strategies, scaling across multi-host TPU pods via Pathways [README.md:75-83]().
- **Inference Rollout Engines**: Integrates JAX-native `Sampler` alongside high-throughput inference backends like `VllmSampler` and `sglang_jax` for continuous batching and agentic rollout [README.md:21](), [docs/rollout.md:16-20]().
- **Checkpointing and Logging**: Utilizes `orbax-checkpoint` for reliable asynchronous state persistence and Metrax/OpenTelemetry for telemetry and performance profiling [pyproject.toml:24-37](), [README.md:84]().

Sources: [README.md:75-85](), [pyproject.toml:20-50](), [docs/rollout.md:16-20]()

## Training Pipeline Data Flow

The RL and fine-tuning pipelines coordinate data loading, tokenization, model generation, reward evaluation, and weight synchronization.

```mermaid
graph LR
    subgraph "Data Input"
        Dataset["HuggingFace / TFDS / Grain<br/>datasets, grain"]
    end
    
    subgraph "Preprocessing"
        Tokenizer["TokenizerAdapter<br/>tunix.generate.tokenizer_adapter"]
        DataLoader["Grain DataLoader<br/>Batching & shuffling"]
    end
    
    subgraph "RL Training Loop"
        Rollout["Rollout Generation<br/>BaseRollout.generate()"]
        Reward["Reward Computation<br/>reward_manager"]
        Advantage["Advantage Estimation<br/>GAE / Group-relative"]
        Update["Model Update<br/>PeftTrainer / RLLearner"]
    end
    
    subgraph "Checkpointing"
        Save["CheckpointManager<br/>Orbax persistence"]
    end
    
    Dataset --> Tokenizer
    Tokenizer --> DataLoader
    DataLoader --> Rollout
    Rollout --> Reward
    Reward --> Advantage
    Advantage --> Update
    Update --> Save
    Update -.->|"In-memory weight sync"| Rollout
```

Sources: [pyproject.toml:20-43](), [docs/rollout.md:53-59]()

## Extension Points

Tunix provides clean extension points via object-oriented interfaces and function registries:
- **Models**: Implement custom architectures via the `nnx.Module` base class [README.md:70]().
- **Tokenizers**: Adapt tokenization schemes using `TokenizerAdapter` [docs/quickstart.md:224]().
- **Rollout Backends**: Add custom generation engines by subclassing `BaseRollout` [docs/rollout.md:32]().
- **Training Hooks & Metrics**: Customize execution loops and callback hooks within `PeftTrainer` and `MetricsLogger`.

Sources: [README.md:70-75](), [docs/quickstart.md:224](), [docs/rollout.md:32]()

## Version and Status

- **Current Version**: `0.1.8` [pyproject.toml:3]()
- **Development Status**: Alpha / V2 Release [pyproject.toml:12](), [README.md:25]()
- **Python Compatibility**: Python `>=3.11` [pyproject.toml:8]()
- **License**: Apache-2.0 [pyproject.toml:10]()

For complete instructions on getting started, refer to [Installation and Getting Started](#1.1).

Sources: [pyproject.toml:1-20](), [README.md:25-29]()

---

# Page: Installation and Getting Started

# Installation and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [build_docker.sh](build_docker.sh)
- [docs/agentic_rl.md](docs/agentic_rl.md)
- [docs/algorithms.md](docs/algorithms.md)
- [docs/design.md](docs/design.md)
- [docs/intro.md](docs/intro.md)
- [docs/models.md](docs/models.md)
- [docs/performance.md](docs/performance.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/rollout.md](docs/rollout.md)
- [examples/deepswe/r2e_gym_helper.py](examples/deepswe/r2e_gym_helper.py)
- [examples/deepswe/swe_env.py](examples/deepswe/swe_env.py)
- [examples/deepswe/train_maxtext_nb.py](examples/deepswe/train_maxtext_nb.py)
- [requirements/maxtext_requirements.txt](requirements/maxtext_requirements.txt)
- [requirements/requirements.txt](requirements/requirements.txt)
- [requirements/special_requirements.txt](requirements/special_requirements.txt)
- [scripts/install_tunix_vllm_requirement.sh](scripts/install_tunix_vllm_requirement.sh)
- [scripts/setup_cli_gpu_single_host.sh](scripts/setup_cli_gpu_single_host.sh)
- [scripts/setup_cli_tpu_single_host.sh](scripts/setup_cli_tpu_single_host.sh)
- [scripts/setup_notebook_tpu_single_host.sh](scripts/setup_notebook_tpu_single_host.sh)

</details>



This page provides comprehensive, step-by-step instructions for installing Tunix, setting up dependencies via setup scripts and the `Dockerfile`, and running your first training job. It covers installation paths for production, local development, and high-performance rollout backends (vLLM and SGLang-Jax) on TPU and CPU hardware.

For core abstractions and API details, see [Core Concepts and Architecture](#1.2). For development and CI/CD workflows, see [Development, Testing, and CI/CD](#1.3).

---

## Purpose and Scope

Tunix (Tune-in-JAX) is a JAX-native library designed to streamline large language model post-training, supporting Supervised Fine-Tuning (SFT), Reinforcement Learning (RL), and Agentic RL [README.md:9-16](). This guide details how to provision the runtime environment, configure specialized TPU dependencies, manage containerized deployments via `Dockerfile` [Dockerfile:1-116](), and verify setup health before launching training workloads.

Sources: [README.md:9-16](), [Dockerfile:1-116]()

---

## Prerequisites and System Requirements

### Python Version and Core Tools
Tunix requires Python 3.12 (as specified in the container base image) or Python 3.11+. The project utilizes modern Python packaging standards via `pyproject.toml` and `uv` for high-speed dependency resolution [Dockerfile:17-24]().

Sources: [Dockerfile:1-24](), [docs/quickstart.md:12-13]()

### Hardware Support and Accelerators
Tunix is optimized for Google Cloud TPU accelerators (such as v5e, v5litepod, v6e) alongside CPU support for lightweight testing, unit tests, and development workflows [README.md:13]().

Sources: [README.md:13](), [Dockerfile:1-116]()

---

## Installation Methods & Docker Setup

Tunix provides multiple installation routes depending on your deployment target: direct PyPI installation, editable source installations, or containerized Docker builds.

### 1. Dockerfile & Container Build Architecture

For TPU users integrating `vllm` and `tpu-inference`, containerized execution is managed via the root `Dockerfile` [Dockerfile:1-116]() and built using `build_docker.sh` [build_docker.sh:1-110]().

```mermaid
graph TB
    SubStart["Start Container Build"] --> BaseImage["FROM python:3.12-slim<br/>Dockerfile:2"]
    BaseImage --> SysDeps["Install apt dependencies, git, python3-pip<br/>Dockerfile:9-11"]
    SysDeps --> VenvSetup["Create virtual environment /opt/venv<br/>Dockerfile:17-18"]
    VenvSetup --> InstallTools["Install uv & gcsfs & wandb<br/>Dockerfile:24-30"]
    
    InstallTools --> CopyReqs["Copy scripts/install_tunix_vllm_requirement.sh & requirements/<br/>Dockerfile:36-37"]
    CopyReqs --> RunInstallScript["Run bash scripts/install_tunix_vllm_requirement.sh<br/>Dockerfile:39"]
    
    RunInstallScript --> InstallTunix["Install Tunix (uv pip install .)<br/>Dockerfile:44"]
    InstallTunix --> OptionalArgs{"Build Arguments?"}
    
    OptionalArgs -->|"--maxtext"| MaxtextDeps["Install maxtext_requirements.txt<br/>Dockerfile:55-56"]
    OptionalArgs -->|"--raiden"| RaidenDeps["Install tpu-raiden-jax wheels<br/>Dockerfile:67-74"]
    OptionalArgs -->|"--deepswe"| DeepSWEDeps["Install swebench & agent-sandbox<br/>Dockerfile:80-87"]
    OptionalArgs -->|"--k8s"| K8sTools["Install gcloud, kubectl, k9s<br/>Dockerfile:93-101"]
    
    MaxtextDeps --> CompileProto["Compile proto buffer for discovery service<br/>Dockerfile:107-108"]
    RaidenDeps --> CompileProto
    DeepSWEDeps --> CompileProto
    K8sTools --> CompileProto
    OptionalArgs -->|None| CompileProto
    
    CompileProto --> Editable["uv pip install --no-deps -e .<br/>Dockerfile:111"]
    Editable --> Final["Ready for Distributed Training Execution"]

    classDef codeNode fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class BaseImage,RunInstallScript,InstallTunix,MaxtextDeps,RaidenDeps,CompileProto codeNode;
```

**Diagram:** Mapping system components to `Dockerfile` build instructions (`Dockerfile` [Dockerfile:1-116](), `build_docker.sh` [build_docker.sh:1-110]()).

Sources: [Dockerfile:1-116](), [build_docker.sh:1-110]()

### 2. Local Setup and Install Scripts

For local TPU VMs or developer machines without Docker, dependencies are installed using `scripts/install_tunix_vllm_requirement.sh` [scripts/install_tunix_vllm_requirement.sh:1-42](), which parses pinned files in `requirements/` [requirements/requirements.txt:1-1](), [requirements/special_requirements.txt:1-5]().

```mermaid
graph TB
    LocalStart["Developer Machine / TPU VM"] --> CheckUv["Check/Install uv package manager<br/>scripts/install_tunix_vllm_requirement.sh:23-26"]
    CheckUv --> UpgradePip["Upgrade pip, setuptools, wheel, setuptools-rust<br/>scripts/install_tunix_vllm_requirement.sh:32-33"]
    UpgradePip --> AuthDeps["Install aiohttp, keyring, google-artifactregistry-auth<br/>scripts/install_tunix_vllm_requirement.sh:35-38"]
    
    AuthDeps --> InstallReqs["VLLM_TARGET_DEVICE=tpu uv pip install -r requirements.txt<br/>scripts/install_tunix_vllm_requirement.sh:40"]
    InstallReqs --> InstallSpecial["uv pip install -r special_requirements.txt<br/>scripts/install_tunix_vllm_requirement.sh:41"]
    InstallSpecial --> InstallQwix["uv pip install --no-deps qwix>=0.1.6<br/>scripts/install_tunix_vllm_requirement.sh:42"]
    InstallQwix --> EnvReady["Environment Configured for Tunix + vLLM"]

    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class CheckUv,InstallReqs,InstallSpecial,InstallQwix codeEntity;
```

**Diagram:** Association of local installation phases with `scripts/install_tunix_vllm_requirement.sh` [scripts/install_tunix_vllm_requirement.sh:1-42]().

Sources: [scripts/install_tunix_vllm_requirement.sh:1-42](), [requirements/requirements.txt:1-1](), [requirements/special_requirements.txt:1-5]()

### 3. PyPI and Source Installation Options

Users can install Tunix directly from PyPI or clone the repository for development [docs/quickstart.md:38-106]():

- **PyPI (Production TPU):**
  ```bash
  pip install "google-tunix[prod]"
  ```
- **PyPI (GPU/CPU):**
  ```bash
  pip install google-tunix
  ```
- **Source (Editable with dev tools):**
  ```bash
  git clone https://github.com/google/tunix.git
  cd tunix
  pip install -e ".[dev]"
  ```

Sources: [docs/quickstart.md:38-106](), [README.md:86-90]()

---

## Dependency Structure & Rollout Backends

Tunix integrates closely with high-performance inference engines for RL rollouts (vLLM and SGLang-Jax) [README.md:21-22]().

### vLLM Integration
The vLLM rollout backend uses pinned repositories specified in `requirements/requirements.txt` [requirements/requirements.txt:1-1]() and `requirements/special_requirements.txt` [requirements/special_requirements.txt:1-5](), interacting via `tunix.generate.vllm_sampler` [docs/rollout.md:47-51](). It supports in-memory weight synchronization from the actor trainer to vLLM workers [docs/rollout.md:52-59]().

### SGLang-Jax Integration
SGLang-Jax provides an alternative rollout engine optimized for high throughput [README.md:21-22](). It can be installed from source after setting up the core Tunix package [docs/quickstart.md:150-158]().

### Google Cloud Storage (GCS) Access
For loading models and tokenizers stored in GCS buckets (common for Gemma3 workflows), ensure `gcsfs` is installed [docs/quickstart.md:160-168]():
```bash
pip install gcsfs
```

Sources: [README.md:21-22](), [docs/quickstart.md:150-168](), [docs/rollout.md:47-59](), [requirements/requirements.txt:1-1](), [requirements/special_requirements.txt:1-5]()

---

## Running Your First Training Job

To verify your installation, you can run a sample GRPO training configuration or inspect the quickstart notebooks [docs/quickstart.md:170-229]().

### Verifying JAX Devices
Verify that JAX detects your target hardware correctly:
```python
import jax
print("JAX version:", jax.__version__)
print("JAX devices:", jax.devices())
```

### Running GRPO Demo
A lightweight GRPO integration test can be executed via script entrypoints:
```bash
python3 scripts/grpo_demo_llama3_qwen2.py \
  --root-dir=/tmp/grpo_test \
  --num-batches=2 \
  --global-batch-size=2 \
  --rollout-engine=vanilla
```

Sources: [docs/quickstart.md:170-229](), [README.md:86-104]()

---

# Page: Core Concepts and Architecture

# Core Concepts and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agentic_rl.md](docs/agentic_rl.md)
- [docs/algorithms.md](docs/algorithms.md)
- [docs/design.md](docs/design.md)
- [docs/intro.md](docs/intro.md)
- [docs/models.md](docs/models.md)
- [docs/performance.md](docs/performance.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/rollout.md](docs/rollout.md)
- [scripts/setup_notebook_tpu_single_host.sh](scripts/setup_notebook_tpu_single_host.sh)
- [tests/common/configs_test.py](tests/common/configs_test.py)
- [tests/rl/grpo/grpo_learner_test.py](tests/rl/grpo/grpo_learner_test.py)
- [tests/rl/ppo/ppo_helpers_test.py](tests/rl/ppo/ppo_helpers_test.py)
- [tests/rl/ppo/ppo_learner_test.py](tests/rl/ppo/ppo_learner_test.py)
- [tests/rl/rl_cluster_test.py](tests/rl/rl_cluster_test.py)
- [tests/rl/rl_learner_test.py](tests/rl/rl_learner_test.py)
- [tests/rl/rl_utils_test.py](tests/rl/rl_utils_test.py)
- [tunix/common/configs.py](tunix/common/configs.py)
- [tunix/common/datatypes.py](tunix/common/datatypes.py)
- [tunix/rl/grpo/grpo_learner.py](tunix/rl/grpo/grpo_learner.py)
- [tunix/rl/ppo/ppo_learner.py](tunix/rl/ppo/ppo_learner.py)
- [tunix/rl/rl_cluster.py](tunix/rl/rl_cluster.py)
- [tunix/rl/rl_learner.py](tunix/rl/rl_learner.py)
- [tunix/rl/utils.py](tunix/rl/utils.py)

</details>



## Purpose and Scope

This page explains the fundamental design philosophy, high-level architecture, and core abstractions of Tunix (Tune-in-JAX). It details how Tunix leverages JAX and Flax NNX to provide a high-performance post-training stack for Large Language Models (LLMs), covering distributed execution models, training orchestrators (`RLEngine`, `RLLearner`), and state management utilities.

For installation details, see [Installation and Getting Started](#1.1). For training implementations, see [Training Frameworks](#4).

---

## 1. Design Philosophy and the JAX/Flax NNX Stack

Tunix is designed around JAX's functional programming model and Flax NNX's stateful, object-oriented module system. This separation decouples graph definition from parameter state (`nnx.State`), enabling efficient distributed execution, weight sharing, and memory optimization.

### Functional Transformations and JIT Compilation

Training loops in Tunix utilize JAX's compilation (`@jax.jit`) and automatic differentiation (`jax.grad`) to achieve peak TPU/GPU performance. For example, log probability computations are JIT-compiled across distributed model shards [tunix/sft/dpo/dpo_trainer.py:102-124]().

### Flax NNX Module System

Flax NNX provides structured components where parameters (`nnx.Param`) and LoRA weights (`nnx.LoRAParam`) are explicitly partitioned. State extractions via `nnx.state()` allow seamless checkpointing and inter-model weight transfer [tunix/rl/utils.py:112-133]().

### PyTrees as Universal Data Structures

All parameter sets, optimizers, states, and data batches in Tunix are represented as PyTrees. Utilities such as `to_flat_dict` flatten these PyTrees for inspection or cross-replica transport [tunix/rl/utils.py:72-78]():

```python
def to_flat_dict(
    tree: jaxtyping.PyTree | statelib.State,
) -> tuple[dict[tuple[str, ...], jaxtyping.Array], jaxtyping.PyTreeDef]:
  if isinstance(tree, statelib.State):
    tree = nnx.to_pure_dict(tree)
  flattened, tree_def = jax.tree.flatten_with_path(tree)
  return {tuple(k.key for k in keys): v for keys, v in flattened}, tree_def
```

Sources: [tunix/sft/dpo/dpo_trainer.py:102-124](), [tunix/rl/utils.py:72-78]()

---

## 2. High-Level Architecture and Core Abstractions

Tunix organizes its training workflows into modular abstractions. The reinforcement learning stack is centered around `RLEngine` (also aliased as `RLCluster`) defined in [tunix/rl/rl_cluster.py:73](), which coordinates models across different execution roles (`ACTOR`, `REFERENCE`, `ROLLOUT`, `CRITIC`, `REWARD`), and concrete learners like `GRPOLearner` [tunix/rl/grpo/grpo_learner.py:133]() and `PPOLearner` [tunix/rl/ppo/ppo_learner.py:118]().

### Diagram: Training Stack & Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space: Training Stack"
        Orchestrator["Cluster Orchestration & Role Management"]
        PolicyLearner["Policy Optimization (GRPO / PPO / SFT)"]
        RolloutEngine["High-Performance Rollout (vLLM / SGLang / Vanilla)"]
    end

    subgraph "Code Entity Space: tunix Implementation"
        RLEngine["tunix.rl.rl_cluster.RLEngine / RLCluster"]
        GRPOLearner["tunix.rl.grpo.grpo_learner.GRPOLearner"]
        PPOLearner["tunix.rl.ppo.ppo_learner.PPOLearner"]
        PeftTrainer["tunix.sft.peft_trainer.PeftTrainer"]
        BaseRollout["tunix.rl.rollout.base_rollout.BaseRollout"]
    end

    Orchestrator --> RLEngine
    PolicyLearner --> GRPOLearner
    PolicyLearner --> PPOLearner
    PolicyLearner --> PeftTrainer
    RolloutEngine --> BaseRollout

    style Orchestrator fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RLEngine fill:#e8f4f8,stroke:#333,stroke-width:2px
    style GRPOLearner fill:#e8f4f8,stroke:#333,stroke-width:2px
    style PPOLearner fill:#e8f4f8,stroke:#333,stroke-width:2px
    style PeftTrainer fill:#e8f4f8,stroke:#333,stroke-width:2px
    style BaseRollout fill:#e8f4f8,stroke:#333,stroke-width:2px
```

Sources: [tunix/rl/rl_cluster.py:73-158](), [tunix/rl/grpo/grpo_learner.py:133-150](), [tunix/rl/ppo/ppo_learner.py:118-141]()

---

## 3. Distributed Execution Model and Mesh Sharding

Distributed training across multi-host TPU/GPU infrastructure relies on JAX `Mesh` topologies and `NamedSharding` specifications. The cluster configuration maps logical roles to device meshes via `ClusterConfig` [tunix/rl/rl_cluster.py:87-90]().

### Diagram: Distributed Topology and Role Mapping

```mermaid
graph TB
    subgraph "Natural Language Space: Multi-Host Mesh"
        MeshConfig["JAX Mesh (FSDP & TP axes)"]
        RoleAssignment["Model Role Allocation"]
    end

    subgraph "Code Entity Space: Sharding & Configs"
        Mesh["jax.sharding.Mesh"]
        ClusterConfig["tunix.rl.rl_cluster.ClusterConfig"]
        Role["tunix.common.datatypes.Role"]
        GetMeshInfo["tunix.rl.utils.get_pytree_mesh_info"]
    end

    MeshConfig --> Mesh
    MeshConfig --> ClusterConfig
    RoleAssignment --> Role
    Mesh --> GetMeshInfo

    style MeshConfig fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Mesh fill:#e8f4f8,stroke:#333,stroke-width:2px
    style ClusterConfig fill:#e8f4f8,stroke:#333,stroke-width:2px
    style Role fill:#e8f4f8,stroke:#333,stroke-width:2px
    style GetMeshInfo fill:#e8f4f8,stroke:#333,stroke-width:2px
```

Sharding info inspection and validation are performed dynamically through utility functions [tunix/rl/utils.py:81-98]():

```python
def get_pytree_mesh_info(tree: jaxtyping.PyTree) -> Mesh | None:
  """Returns the mesh info for the pytree."""
  mesh_info = set()
  def _get_mesh_info(leaf: jaxtyping.PyTree):
    if isinstance(leaf, jax.Array):
      if hasattr(leaf, "sharding") and leaf.sharding:
        sharding = leaf.sharding
        if isinstance(sharding, NamedSharding):
          mesh_info.add(sharding.mesh)
    return leaf
  jax.tree_util.tree_map(_get_mesh_info, tree)
  if len(mesh_info) > 1:
    raise ValueError(f"All leaves of the pytree must have the same mesh. Found: {mesh_info}")
  return mesh_info.pop() if mesh_info else None
```

Sources: [tunix/rl/rl_cluster.py:87-143](), [tunix/rl/utils.py:81-98]()

---

## 4. Module/State Management and Weight Sharing

Tunix optimizes memory overhead during reinforcement learning and fine-tuning by detecting backbone sharing or constructing derived models (e.g., critic models from actor backbones) [tunix/rl/utils.py:112-133]():

```python
def is_sharing_weights(
    m1: Optional[nnx.Module],
    m2: Optional[nnx.Module],
) -> bool:
  """Returns whether two models are sharing same copy of weights."""
  if m1 is None or m2 is None:
    return False
  s1 = nnx.state(m1)
  s2 = nnx.state(m2)
  return _is_same_state(s1, s2)

def is_sharing_backbone(
    m1: nnx.Module,
    m2: nnx.Module,
) -> bool:
  """Returns whether two models are sharing same copy of backbone."""
  s1 = nnx.state(m1, filterlib.Not(nnx.LoRAParam))
  s2 = nnx.state(m2, filterlib.Not(nnx.LoRAParam))
  return _is_same_state(s1, s2)
```

Furthermore, critic value models are instantiated directly from actors by replacing language modeling heads with scalar output layers [tunix/rl/utils.py:182-202]().

Sources: [tunix/rl/utils.py:112-146](), [tunix/rl/utils.py:182-202]()

---

## 5. Configuration and Dataclass Patterns

Configuration management across Tunix relies on Python dataclasses with `slots=True` and `kw_only=True`, ensuring strong typing, extensibility, and immutability where appropriate (`@flax.struct.dataclass`) [tunix/rl/grpo/grpo_learner.py:47-49](), [tunix/rl/ppo/ppo_learner.py:49-51]().

Examples include `GRPOConfig`, `PPOConfig`, and `DPOTrainingConfig`, which inherit from base configuration primitives and expose algorithm hyperparameters (such as $\beta$, clipping $\epsilon$, and reward manager policies).

Sources: [tunix/rl/grpo/grpo_learner.py:47-110](), [tunix/rl/ppo/ppo_learner.py:49-100]()

---

# Page: Development, Testing, and CI/CD

# Development, Testing, and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/build_and_test_tunix.yml](.github/workflows/build_and_test_tunix.yml)
- [.github/workflows/build_and_test_tunix_nightly_regression.yml](.github/workflows/build_and_test_tunix_nightly_regression.yml)
- [.github/workflows/cpu-tests.yml](.github/workflows/cpu-tests.yml)
- [.github/workflows/issue-auto-assign.js](.github/workflows/issue-auto-assign.js)
- [.github/workflows/issue-auto-assign.yaml](.github/workflows/issue-auto-assign.yaml)
- [.github/workflows/tpu-nightly-regression.yml](.github/workflows/tpu-nightly-regression.yml)
- [.github/workflows/tpu-tests.yml](.github/workflows/tpu-tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pylintrc](.pylintrc)
- [.pylintrc-notebooks](.pylintrc-notebooks)
- [LICENSE](LICENSE)
- [docs/_static/custom.css](docs/_static/custom.css)
- [docs/_static/img/sphx_glr_local_module_thumb.png](docs/_static/img/sphx_glr_local_module_thumb.png)
- [docs/_static/img/tunix.png](docs/_static/img/tunix.png)
- [docs/conf.py](docs/conf.py)
- [docs/contributing.md](docs/contributing.md)
- [docs/gallery.rst](docs/gallery.rst)
- [docs/index.md](docs/index.md)
- [examples/README.rst](examples/README.rst)
- [pyproject.toml](pyproject.toml)
- [tests/examples/deepswe_mllog_utils_test.py](tests/examples/deepswe_mllog_utils_test.py)
- [tests/sft/sft_tpu_smoke_test.sh](tests/sft/sft_tpu_smoke_test.sh)
- [tunix/utils/mllog_utils.py](tunix/utils/mllog_utils.py)

</details>



This document details the development workflow, testing infrastructure, continuous integration and deployment (CI/CD) pipelines, documentation building, and code quality standards for Tunix. It covers setting up a local development environment, running unit and integration tests across CPU and TPU hardware, understanding the automated GitHub Actions workflows, and adhering to contribution guidelines.

For installation instructions intended for end-users, see [Installation and Getting Started](#1.1).

---

## Development Environment Setup

Tunix supports editable installations for contributors modifying the codebase. The development setup utilizes bleeding-edge dependencies and optional tools.

### Installation Methods

**Editable Development Installation**

Contributors should create an isolated virtual environment and install Tunix in editable mode with development extras:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -e .[dev]
```

This installs dependencies defined under `[project.optional-dependencies]` in `pyproject.toml` [pyproject.toml:66-68]().

**Production Installation**

For standard production workloads without development tooling:

```bash
pip install -e .[prod]
```

**vLLM and TPU Inference Requirements**

RL training workflows utilizing vLLM-accelerated rollouts require manual installation steps for `vllm-tpu` and `tpu-inference` [pyproject.toml:66-68]() due to platform-specific constraints.

### Dependency Management

The dependency specification in `pyproject.toml` categorizes packages into functional groups [pyproject.toml:20-94]():

| Dependency Group | Target Use Case | Key Packages |
|------------------|-----------------|--------------|
| Core (`dependencies`) | General library usage | `datasets`, `flax>=0.12.5`, `grain`, `jax>=0.6.0`, `transformers!=4.57.2` [pyproject.toml:20-50]() |
| Production (`prod`) | Accelerator-backed execution | TPU-enabled JAX runtime extras [pyproject.toml:64-65]() |
| Development (`dev`) | Local contributor workflow | Bleeding-edge environment configurations [pyproject.toml:66-68]() |
| Test (`test`) | Pytest suite execution | `pytest`, `pytest-xdist`, `gcsfs`, `chex`, `opentelemetry-sdk`, `wandb` [pyproject.toml:69-77]() |
| Documentation (`docs`) | Sphinx documentation build | `sphinx>=8.2.3`, `sphinx-book-theme>=1.1.4`, `myst-nb>=1.3.0` [pyproject.toml:52-63]() |
| Experimental (`experimental`) | Distributed orchestration | `cloudpickle`, `grpcio`, `pydantic`, `simple_parsing` [pyproject.toml:89-94]() |

Sources: [pyproject.toml:1-102]()

---

## Code Quality Standards

Tunix enforces style and correctness via Pyink, Pylint, isort, and mdformat through pre-commit hooks [/.pre-commit-config.yaml:1-53]().

### Formatting and Linting Architecture

```mermaid
graph TB
    subgraph "Code Quality Tools"
        PreCommit["pre-commit"]
        Pyink["pyink<br/>tool.pyink"]
        Pylint["pylint<br/>.pylintrc"]
        Isort["isort<br/>tool.isort"]
        Mdformat["mdformat<br/>mdformat-gfm"]
    end
    
    subgraph "Configuration Files"
        PreCommitConfig[".pre-commit-config.yaml"]
        PyprojectToml["pyproject.toml"]
        PylintRC[".pylintrc"]
    end
    
    subgraph "Execution Flow"
        GitCommit["git commit"]
        AutoFormat["Auto-format & Lint Check"]
    end
    
    PreCommitConfig --> PreCommit
    PyprojectToml --> Pyink
    PyprojectToml --> Isort
    PylintRC --> Pylint
    
    PreCommit --> Pyink
    PreCommit --> Pylint
    PreCommit --> Isort
    PreCommit --> Mdformat
    
    GitCommit --> PreCommit
    Pyink --> AutoFormat
    Pylint --> AutoFormat
```
Sources: [.pre-commit-config.yaml:1-53](), [pyproject.toml:106-133]()

### Pyink and Pylint Configuration

- **Pyink**: Configured with a line length of 80 characters, 2-space indentation, and preservation of annotation pragmas (`# noqa`, `# type: ignore`, `# pylint:`) [pyproject.toml:106-125]().
- **Pylint**: Evaluates Python code against internal Google style standards, configured via `.pylintrc`. Test files are excluded from strict module docstring requirements [/.pre-commit-config.yaml:22-23]().

First-time contributors must initialize pre-commit:
```bash
pre-commit install
```

Sources: [.pre-commit-config.yaml:1-53](), [pyproject.toml:106-133](), [docs/contributing.md:102-148]()

---

## Testing Infrastructure

Testing in Tunix spans unit tests, model alignment verification, and end-to-end TPU workflow tests.

### Test Organization

The test suite is structured by subsystem under the `tests/` directory:

| Test Directory | Target Subsystem | Key Modules Tested |
|----------------|------------------|--------------------|
| `tests/models/` | Model architectures | `tunix.models.gemma_model`, `tunix.models.qwen2_model`, `tunix.models.llama3_model` |
| `tests/generate/` | Inference & Sampling | `tunix.generate.sampler`, `tunix.generate.vllm_sampler`, `tunix.generate.tokenizer_adapter` |
| `tests/sft/` | Supervised Fine-Tuning | `tunix.sft.peft_trainer`, `tunix.sft.dpo.dpo_trainer` |
| `tests/rl/` | Reinforcement Learning | `tunix.rl.grpo_learner`, `tunix.rl.ppo_learner`, `tunix.rl.rl_cluster` |
| `tests/cli/` | CLI & Configuration | `tunix.cli.utils.model`, entrypoints (`peft_main`, `grpo_main`) |

Sources: [.github/workflows/tpu-tests.yml:97-129](), [.github/workflows/cpu-tests.yml:70-94]()

### Running Tests Locally

To run core unit tests locally on CPU or available accelerators:
```bash
python -m pytest tests/sft/ -v --tb=short
python -m pytest tests/models/ -v --tb=short --ignore=tests/models/naming_test.py
```

Sources: [.github/workflows/tpu-tests.yml:97-129](), [.github/workflows/cpu-tests.yml:70-107]()

---

## CI/CD Pipeline

Tunix uses GitHub Actions for continuous integration, executing tests across CPU runners, live TPU v6e-8 container environments [.github/workflows/tpu-tests.yml:48-52](), and automated documentation verification workflows [.github/workflows/build_docs.yml:1-32]().

### CI/CD Architecture Flow

```mermaid
graph TB
    subgraph "Triggers"
        PR["pull_request"]
        Schedule["schedule<br/>(Every 4 hours)"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Build Phase"
        BuildWorkflow["build_package.yml"]
        BuildWheel["Build tunix-wheel"]
    end
    
    subgraph "Test Execution Phase"
        CPUJob["cpu-tests.yml<br/>(ubuntu-latest)"]
        TPUProd["tpu-tests.yml : run_core<br/>(linux-x86-ct6e-180-8tpu)"]
        TPUDev["tpu-tests.yml : run_dev<br/>(vllm/vllm-tpu container)"]
    end
    
    subgraph "Reporting"
        Notify["notify_failure<br/>(GitHub Issues Action)"]
    end
    
    PR --> BuildWorkflow
    Schedule --> BuildWorkflow
    Manual --> BuildWorkflow
    
    BuildWorkflow --> BuildWheel
    
    BuildWheel --> CPUJob
    BuildWheel --> TPUProd
    BuildWheel --> TPUDev
    
    CPUJob --> Notify
    TPUProd --> Notify
    TPUDev --> Notify
```
Sources: [.github/workflows/build_and_test_tunix.yml:1-78](), [.github/workflows/tpu-tests.yml:47-180](), [.github/workflows/cpu-tests.yml:35-108]()

### Workflow Definitions

1. **Package Build (`build_package.yml`)**: Builds the Python wheel artifact (`tunix-wheel`) using setuptools [.github/workflows/build_and_test_tunix.yml:44-46]().
2. **CPU Unit Tests (`cpu-tests.yml`)**: Downloads the wheel, verifies module imports, runs agentic RL, CLI, model alignment, and performance benchmarks on `ubuntu-latest` [.github/workflows/cpu-tests.yml:36-107]().
3. **TPU Core Tests (`tpu-tests.yml` - `run_core`)**: Runs sharded model, generation, SFT, distillation, and RL unit tests on a live TPU v6e-8 accelerator container (`us-docker.pkg.dev/tpu-prod-env-multipod/jax-stable-stack/candidate/tpu:latest`) [.github/workflows/tpu-tests.yml:47-130]().
4. **TPU Development Tests (`tpu-tests.yml` - `run_dev`)**: Executes end-to-end GRPO RL training demos and PEFT integration tests using the `vllm/vllm-tpu` nightly container image [.github/workflows/tpu-tests.yml:138-169]().
5. **Documentation Build (`build_docs.yml`)**: Compiles Sphinx documentation with warnings treated as errors (`sphinx-build -W -b html`) [.github/workflows/build_docs.yml:25-32]().

Sources: [.github/workflows/build_and_test_tunix.yml:1-78](), [.github/workflows/tpu-tests.yml:47-169](), [.github/workflows/cpu-tests.yml:35-107](), [.github/workflows/build_docs.yml:1-32]()

---

## Documentation Build

Tunix documentation is built using Sphinx and MyST-Parser [docs/conf.py:21-30](), [docs/contributing.md:151-158]().

### Local Documentation Preview

To build and serve documentation locally:

```bash
pip install ".[docs]"
cd docs
make html
python -m http.server -d _build/html
```
Navigate to `http://localhost:8000` to review the rendered site [docs/contributing.md:169-188]().

Sources: [docs/conf.py:1-152](), [docs/contributing.md:149-195](), [pyproject.toml:52-63]()

---

## Contributing Guidelines

Contributions must adhere to the workflows outlined in `CONTRIBUTING.md`:

1. **Issue Proposing**: Open an issue for significant proposals before coding [docs/contributing.md:14-22]().
2. **Environment Setup**: Install editable development dependencies (`pip install -e .[dev]`) [docs/contributing.md:35-49]().
3. **Pull Request Validation**: Submit pull requests against `main`. Automated CPU checks run on every PR push.
4. **TPU Verification (`ready-to-submit`)**: Due to shared hardware constraints, multi-device TPU integration tests (`tunix_tpu_unit_tests`) trigger when a maintainer applies the `ready-to-submit` label [docs/contributing.md:72-86]().
5. **Internal Sync**: PRs are merged via Google's internal repository synchronization pipeline. Contributors should not use the direct GitHub merge button [docs/contributing.md:87-98]().

Sources: [docs/contributing.md:1-199](), [.github/CODEOWNERS:1-5]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tunix/models/gemma/model.py](tunix/models/gemma/model.py)
- [tunix/models/gemma3/model.py](tunix/models/gemma3/model.py)
- [tunix/models/llama3/model.py](tunix/models/llama3/model.py)
- [tunix/models/qwen2/model.py](tunix/models/qwen2/model.py)
- [tunix/models/qwen3/model.py](tunix/models/qwen3/model.py)

</details>



Tunix implements several modern large language model architectures as JAX/NNX modules, optimized for TPU training and inference. This page provides a high-level overview of the supported model families, their components, and their integration into Tunix's training and generation systems. 

As a parent page, this document outlines the common architectural patterns and defers deep technical details to the following child pages:
- [Shared Components and Design Patterns](#2.1) — Document common building blocks across model families including attention mechanisms, feed-forward networks, normalization layers, KV cache utilities, and architectural patterns
- [Qwen Models (Qwen2 and Qwen3)](#2.2) — Detailed documentation of Qwen2 and Qwen3 model implementations, including MoE support and backend key mappings
- [Gemma Models (Gemma, Gemma2, and Gemma3)](#2.3) — Document Gemma model family implementations, including multimodal Gemma3 with vision encoder integration and embedding merging
- [Gemma4 Multimodal Architecture](#2.3.1) — Document the gemma4 package: model, attention, MoE layers, config, vision and audio encoders, image/audio processors, and safetensors params loading
- [Llama3 Models](#2.4) — Document Llama3 model architecture, params loading, and implementation details
- [Configuration and Sharding Strategies](#2.5) — Explain model configuration dataclasses, sharding specifications, distributed strategies (FSDP, TP), mesh/topology utilities
- [Model Loading and AutoModel System](#2.6) — Document the AutoModel factory, naming/registry conventions, safetensors loader/saver, loading from HuggingFace/Kaggle/GCS, dummy model creation, and LoRA/QLoRA integration

---

## Supported Model Architectures

Tunix supports major LLM families with multiple variants each. All implementations are decoder-only transformers with causal attention, KV caching, and distributed sharding support.

| Model Family | Variants | Implementation | Key Distinguishing Features |
|-------------|----------|---------------|----------------------------|
| **Qwen2** | 0.5B, 1.5B, 3B, 7B | [tunix/models/qwen2/model.py]() | QKV biases, tied embeddings (small models), high RoPE theta |
| **Qwen3** | 0.6B, 1.7B, 4B, 8B, 14B, 30B | [tunix/models/qwen3/model.py]() | Q/K normalization, MoE support (30B: 128 experts, top-8) |
| **Gemma** | 2B, 7B | [tunix/models/gemma/model.py]() | Standard transformer, GELU activation |
| **Gemma2** | 2B, 9B | [tunix/models/gemma/model.py]() | Alternating local/global attention, soft-capping |
| **Gemma3** | 270M, 1B, 4B, 12B, 27B | [tunix/models/gemma3/model.py]() | 5:1 local/global pattern, dual RoPE frequencies |
| **Llama3.2** | 1B, 3B | [tunix/models/llama3/model.py]() | Weight tying, standard architecture |
| **Llama3.1** | 8B, 70B, 405B | [tunix/models/llama3/model.py]() | Separate LM head, SiLU activation |

**Note:** Instruction-tuned (IT) variants share the same architecture as their base counterparts and differ only in checkpoint weights. For deep dives into specific model implementations, refer to [Qwen Models (Qwen2 and Qwen3)](#2.2), [Gemma Models (Gemma, Gemma2, and Gemma3)](#2.3), and [Llama3 Models](#2.4).

Sources: [tunix/models/gemma/model.py:108-210](), [tunix/models/gemma3/model.py:113-287](), [tunix/models/llama3/model.py:98-174](), [tunix/models/qwen2/model.py:104-198](), [tunix/models/qwen3/model.py:105-213]()

---

## Architecture Overview

All Tunix models are implemented as `nnx.Module` classes following a consistent decoder-only transformer pattern. The diagram below bridges natural language model descriptions to concrete code entities in the codebase.

Title: Model to Code Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TopModels["Top-Level Transformer Models"]
        Layers["Decoder Layers & Blocks"]
        Norms["Normalization Layers"]
        AttentionSys["Attention Mechanisms"]
    end
    
    subgraph "CodeEntitySpace"
        Qwen2["tunix/models/qwen2/model.py:Qwen2"]
        Qwen3["tunix/models/qwen3/model.py:Qwen3"]
        Gemma["tunix/models/gemma/model.py:Gemma"]
        Gemma3["tunix/models/gemma3/model.py:Gemma3"]
        Llama3["tunix/models/llama3/model.py:Llama3"]
        
        DecoderLayer["DecoderLayer / Block"]
        RMSNorm["RMSNorm"]
        Attention["Attention"]
        Embedder["Embedder"]
        MLP["MLP / MoELayer"]
    end
    
    TopModels --> Qwen2
    TopModels --> Qwen3
    TopModels --> Gemma
    TopModels --> Gemma3
    TopModels --> Llama3
    
    Qwen2 --> DecoderLayer
    Qwen3 --> DecoderLayer
    Gemma --> DecoderLayer
    Gemma3 --> DecoderLayer
    Llama3 --> DecoderLayer
    
    DecoderLayer --> Embedder
    DecoderLayer --> RMSNorm
    DecoderLayer --> Attention
    DecoderLayer --> MLP
```
Sources: [tunix/models/qwen2/model.py:609-717](), [tunix/models/qwen3/model.py:662-780](), [tunix/models/gemma/model.py:827-949](), [tunix/models/gemma3/model.py:880-1004](), [tunix/models/llama3/model.py:527-625]()

### Component Composition

```mermaid
graph TB
    subgraph "Component Hierarchy"
        InputTokens["input_tokens [B, L]"] --> EmbedderMod["Embedder.encode()"]
        EmbedderMod --> DecLayer["DecoderLayer / Block"]
        DecLayer --> PreNorm["RMSNorm (pre_attention_norm)"]
        PreNorm --> AttnMod["Attention (q_proj, k_proj, v_proj, o_proj)"]
        AttnMod --> PostNorm["RMSNorm (post_attention_norm)"]
        PostNorm --> FfnNorm["RMSNorm (pre_ffw_norm)"]
        FfnNorm --> MlpMod["MLP / MoELayer"]
        MlpMod --> FinalNormMod["RMSNorm (final_norm)"]
        FinalNormMod --> DecodeMod["Embedder.decode() / lm_head"]
        DecodeMod --> LogitsOut["logits [B, L, V]"]
    end
```
Sources: [tunix/models/qwen2/model.py:609-717](), [tunix/models/qwen3/model.py:662-780](), [tunix/models/gemma/model.py:827-949](), [tunix/models/gemma3/model.py:880-1004](), [tunix/models/llama3/model.py:527-625]()

For detailed component implementations, shared building blocks, and design patterns, see [Shared Components and Design Patterns](#2.1).

---

## Model Interface and Forward Pass

All models implement a uniform call signature for forward execution and cache updating:

```python
def __call__(
    self,
    input_tokens: Array,      # [B, L] - Input token IDs
    positions: Array,          # [B, L] - Absolute positions for RoPE
    cache: Cache | None,       # Optional KV cache for generation
    attention_mask: Array,     # [B, L, L'] - Causal/padding mask
    output_hidden_states: bool = False  # For distillation/RL
) -> tuple[Array, Cache | None]:
    """Returns (logits, new_cache)"""
```

### Cache Management

The KV cache is structured as nested dictionaries per layer to track keys, values, and sequence positions during autoregressive generation:

```python
LayerCache = dict[str, Array]  # {'k': Array, 'v': Array, 'end_index': Array}
Cache = dict[str, LayerCache]  # {'layer_0': LayerCache, ..., 'layer_N': LayerCache}
```

Sources: [tunix/models/gemma/model.py:888-936](), [tunix/models/llama3/model.py:573-616](), [tunix/models/qwen2/model.py:643-695](), [tunix/models/qwen3/model.py:672-715]()

---

## Configuration and Distributed Sharding

All models integrate with JAX's sharding infrastructure via `ShardingConfig` dataclasses [tunix/models/qwen3/model.py:118-159](), [tunix/models/gemma3/model.py:51-90](), [tunix/models/llama3/model.py:48-82](). Tensors are mapped across logical mesh dimensions (such as `'tp'` for tensor parallelism and `'fsdp'` for fully sharded data parallelism).

For comprehensive details on sharding specifications, mesh topologies, and configuration dataclasses, refer to [Configuration and Sharding Strategies](#2.5).

Sources: [tunix/models/gemma/model.py:51-85](), [tunix/models/llama3/model.py:46-78](), [tunix/models/qwen2/model.py:45-83]()

---

## Model Loading and Integration

Models integrate with the `AutoModel` system, checkpoint safetensors loaders, and HuggingFace/Kaggle/GCS integration layers. For details on loading workflows, naming conventions, and parameter initialization, see [Model Loading and AutoModel System](#2.6).

Sources: [tunix/generate/mappings.py:28](), [tunix/models/gemma/model.py:827-848]()

---

# Page: Shared Components and Design Patterns

# Shared Components and Design Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/models/cache_utils_test.py](tests/models/cache_utils_test.py)
- [tests/models/flash_attention_cache_test.py](tests/models/flash_attention_cache_test.py)
- [tests/models/gemma4/attention_test.py](tests/models/gemma4/attention_test.py)
- [tests/models/gemma4/model_test.py](tests/models/gemma4/model_test.py)
- [tunix/models/cache_utils.py](tunix/models/cache_utils.py)
- [tunix/models/gemma/model.py](tunix/models/gemma/model.py)
- [tunix/models/gemma3/model.py](tunix/models/gemma3/model.py)
- [tunix/models/gemma4/attention.py](tunix/models/gemma4/attention.py)
- [tunix/models/gemma4/config.py](tunix/models/gemma4/config.py)
- [tunix/models/gemma4/layers.py](tunix/models/gemma4/layers.py)
- [tunix/models/gemma4/model.py](tunix/models/gemma4/model.py)
- [tunix/models/gemma4/moe.py](tunix/models/gemma4/moe.py)
- [tunix/models/gemma4/params_safetensors.py](tunix/models/gemma4/params_safetensors.py)
- [tunix/models/llama3/model.py](tunix/models/llama3/model.py)
- [tunix/models/qwen2/model.py](tunix/models/qwen2/model.py)
- [tunix/models/qwen3/model.py](tunix/models/qwen3/model.py)
- [tunix/utils/sharding_utils.py](tunix/utils/sharding_utils.py)

</details>



This document describes the common building blocks and design patterns used across all transformer model families in Tunix (Qwen2/3, Llama3, Gemma/3/4). These shared components provide a consistent architecture foundation while allowing model-specific customizations.

For model-specific implementations and configurations, see [Qwen Models (Qwen2 and Qwen3)](#2.2), [Gemma Models (Gemma, Gemma2, and Gemma3)](#2.3), and [Llama3 Models](#2.4). For parameter management and checkpoint operations, see [Model Loading and AutoModel System](#2.6).

---

## Architecture Overview

All transformer models in Tunix share a common layered architecture composed from fundamental building blocks: `Embedder`, `RMSNorm`, `Attention`, `FeedForward` / `MoERagged`, and `DecoderLayer` / `Block`.

**High-Level Model Architecture**

```mermaid
graph TB
    Input["input_tokens: Array[B,L]"]
    
    subgraph Embedding["Embedding Layer"]
        EmbedderEncode["Embedder.encode() [tunix/models/llama3/model.py:221-229]()"]
        EmbedScale["Gemma: × sqrt(embed_dim) [tunix/models/gemma3/model.py:267-305]()"]
    end
    
    subgraph Layers["Transformer Layers"]
        subgraph LayerN["DecoderLayer / Block [tunix/models/gemma4/model.py:138-148]()"]
            PreAttn["input_layernorm: RMSNorm [tunix/models/gemma4/model.py:151-157]()"]
            AttnMod["attn: Attention [tunix/models/gemma4/attention.py:133-141]()"]
            PostAttn["post_attention_layernorm: RMSNorm [tunix/models/gemma4/model.py:164-170]()"]
            Res1["+ residual"]
            
            PreFF["pre_ffw_norm: RMSNorm [tunix/models/gemma4/model.py:171-177]()"]
            MLPMod["mlp: FeedForward / MoERagged [tunix/models/gemma4/model.py:67-76]()"]
            PostFF["post_ffw_norm: RMSNorm [tunix/models/gemma4/model.py:206-212]()"]
            Res2["+ residual"]
        end
    end
    
    FinalNorm["final_norm: RMSNorm"]
    
    subgraph Output["Output Projection"]
        Decode["embedder.decode() or lm_head"]
    end
    
    OutputLogits["logits: Array[B,L,V]"]
    CacheOut["cache: Cache [tunix/models/gemma4/config.py:65-66]()"]
    
    Input --> EmbedderEncode --> EmbedScale
    EmbedScale --> PreAttn --> AttnMod --> PostAttn --> Res1
    EmbedScale -.->|"skip"| Res1
    
    Res1 --> PreFF --> MLPMod --> PostFF --> Res2
    Res1 -.->|"skip"| Res2
    
    Res2 -.->|"for layer in layers"| PreAttn
    Res2 --> FinalNorm --> Decode --> OutputLogits
    AttnMod -.->|"if cache"| CacheOut
```

**Code Entity Mapping**

```mermaid
graph LR
    subgraph Models["Model Classes"]
        Qwen2["Qwen2 [tunix/models/qwen2/model.py:15]()"]
        Qwen3["Qwen3 [tunix/models/qwen3/model.py:15]()"]
        Llama3["Llama3 [tunix/models/llama3/model.py:15]()"]
        Gemma3["Gemma3 [tunix/models/gemma3/model.py:15]()"]
        Gemma4["Gemma4 [tunix/models/gemma4/model.py:15]()"]
    end
    
    subgraph Components["Shared Building Blocks"]
        Emb["Embedder [tunix/models/llama3/model.py:221-229]()"]
        Norm["RMSNorm [tunix/models/gemma4/layers.py:54]()"]
        Att["Attention [tunix/models/gemma4/attention.py:133-141]()"]
        FF["FeedForward [tunix/models/gemma4/model.py:67-76]()"]
        MoE["MoERagged [tunix/models/gemma4/moe.py:80-88]()"]
    end
    
    subgraph Utilities["Core Utilities"]
        Ein["Einsum [tunix/models/gemma4/layers.py:52]()"]
        RoPE["apply_rope() [tunix/models/gemma4/layers.py:59]()"]
        Shd["shard() [tunix/models/gemma4/attention.py:41]()"]
        Cache["LayerCache, Cache [tunix/models/gemma4/config.py:65-66]()"]
    end
    
    Qwen2 --> Emb
    Qwen2 --> Norm
    Qwen2 --> Att
    Qwen2 --> FF
    
    Qwen3 --> Emb
    Llama3 --> Emb
    Gemma3 --> Emb
    Gemma4 --> Emb
    Gemma4 --> MoE
    
    Att --> Ein
    Att --> RoPE
    Att --> Cache
    FF --> Ein
    Norm --> Shd
```

**Sources:** [tunix/models/qwen2/model.py:15](), [tunix/models/qwen3/model.py:15](), [tunix/models/llama3/model.py:15](), [tunix/models/gemma3/model.py:15](), [tunix/models/gemma4/model.py:15](), [tunix/models/gemma4/attention.py:133-141](), [tunix/models/gemma4/config.py:65-66]()

---

## Core Building Blocks

### Embedder

The `Embedder` module handles token-to-vector conversion and logit projection. All models use an embedding matrix for input encoding and output decoding.

**Key Components:**
- `input_embedding` or `input_embedding.value`: Parameter of shape `(vocab_size, embed_dim)` or `(num_embed, embed_dim)`
- `encode(x)`: Converts token IDs to embeddings
- `decode(x)`: Projects hidden states to vocabulary logits

**Implementation Variations:**

| Model Family | Embedding Scaling | Weight Tying | Sharding |
|--------------|------------------|--------------|----------|
| Qwen2 | None | Optional (`use_tied_embedding`) `[tunix/models/qwen2/model.py:108]()` | `emb_vd` `[tunix/models/qwen2/model.py:76]()` |
| Qwen3 | None | Optional (`use_tied_embedding`) `[tunix/models/qwen3/model.py:175]()` | `emb_vd` `[tunix/models/qwen3/model.py:143]()` |
| Llama3 | None | Optional (`weight_tying`) `[tunix/models/llama3/model.py:99]()` | `emb_vd` `[tunix/models/llama3/model.py:70]()` |
| Gemma/3/4 | × √embed_dim | Always tied | `emb_vd` `[tunix/models/gemma3/model.py:75]()` |

**Sources:** [tunix/models/qwen2/model.py:108](), [tunix/models/qwen3/model.py:175](), [tunix/models/llama3/model.py:99](), [tunix/models/gemma3/model.py:75]()

---

### RMSNorm (Root Mean Square Normalization)

`RMSNorm` is the layer normalization primitive used across models. It normalizes activations by their root mean square without centering.

**Two Implementation Variants:**

#### Variant 1: Multiplicative Scaling (Qwen, Llama)
```python
rms = jnp.sqrt(jnp.mean(jnp.square(x), axis=-1, keepdims=True) + eps)
output = w * (x / rms)
```
*Sources:* [tunix/models/qwen2/model.py:330-337](), [tunix/models/llama3/model.py:277-284]()

#### Variant 2: Additive Scaling (Gemma, Gemma3, Gemma4)
```python
var = jnp.mean(jnp.square(x.astype(jnp.float32)), axis=-1, keepdims=True)
normed = x * jax.lax.rsqrt(var + eps)
output = normed * (1 + scale)
```
*Sources:* [tunix/models/gemma/model.py:696-706](), [tunix/models/gemma3/model.py:867-877]()

**Parameters:**
- `scale` or `w`: Learned parameter of shape `(dim,)`, initialized to ones (Qwen/Llama) or zeros (Gemma)
- `norm_eps`: Small constant for numerical stability (typically `1e-6` or `1e-5`)

**Sources:** [tunix/models/qwen2/model.py:313-338](), [tunix/models/gemma3/model.py:819-846]()

---

### Attention

The `Attention` module implements multi-head self-attention with Rotary Position Embeddings (`apply_rope` `[tunix/models/gemma4/layers.py:59]()`) and Grouped Query Attention (GQA).

**Key Features across Implementations:**
- **Q/K/V Projections:** Implemented via `Einsum` `[tunix/models/gemma4/layers.py:52]()` or standard `nnx.Linear`.
- **Splash Attention (Flash Attention):** Supported on TPU via Pallas kernels (`SplashAttentionImpl.JAX` or `SplashAttentionImpl.TOKAMAX` `[tunix/models/qwen3/model.py:92-100]`, `[tunix/models/gemma4/config.py:75-84]()`).
- **Sliding Window Attention:** Supported via `AttentionType.LOCAL_SLIDING` `[tunix/models/gemma4/config.py:38]()`, utilizing `mask_lib.LocalMask` `[tunix/models/gemma4/attention.py:54-63]()`.

**Code Locations:**
- Qwen2: [tunix/models/qwen2/model.py:340-506]()
- Qwen3: [tunix/models/qwen3/model.py:325-477]()
- Gemma4: [tunix/models/gemma4/attention.py:133-194]()

**Sources:** [tunix/models/qwen2/model.py:340-506](), [tunix/models/qwen3/model.py:325-477](), [tunix/models/gemma4/attention.py:133-194]()

---

### MLP, FeedForward, and MoE Layers

Transformer layers utilize either dense feed-forward networks or Mixture of Experts (MoE) modules.

#### FeedForward (Dense MLP)
Implements gated SiLU or GELU feedforward projections:
```python
activations = activation_fn(self.gate_proj(x)) * self.up_proj(x)
outputs = self.down_proj(activations)
```
*Sources:* [tunix/models/gemma4/model.py:67-119]()

#### MoERagged (Mixture of Experts)
Gemma4 and Qwen3 support sparse MoE layers using `jax.lax.ragged_dot` `[tunix/models/gemma4/moe.py:80-164]()`.
- **Router:** Computes router logits, applies softmax, and routes tokens to top-$k$ experts via `jax.lax.top_k` `[tunix/models/gemma4/moe.py:119-128]()`.
- **Dispatch/Collect:** Uses `_expert_dispatch` and `_expert_collect` to group and ungroup token computations per expert `[tunix/models/gemma4/moe.py:32-77]`.

**Code Locations:**
- Qwen3 MoE: [tunix/models/qwen3/model.py:478-554]()
- Gemma4 MoE: [tunix/models/gemma4/moe.py:80-206]()

**Sources:** [tunix/models/qwen3/model.py:478-554](), [tunix/models/gemma4/moe.py:80-206]()

---

## Design Patterns

### Rotary Position Embeddings (RoPE)

RoPE encodes positional information by rotating query and key representations.
- **Inline RoPE Computation:** Used in Qwen3, Llama3, and Gemma4 via `apply_rope` `[tunix/models/gemma4/layers.py:59]()`. Computes frequencies on the fly using `rope_theta`.
- **Dual-Frequency Systems:** Gemma3 and Gemma4 support distinct base frequencies and scale factors for local sliding window vs. global attention (`local_base_frequency`, `global_base_frequency` `[tunix/models/gemma4/config.py:171-174]()`).

**Sources:** [tunix/models/qwen3/model.py:274-296](), [tunix/models/gemma4/layers.py:59]()

---

### KV Cache Management

KV cache structures adhere to standard dictionary typing across all models (`LayerCache` and `Cache` `[tunix/models/gemma4/config.py:65-66]()`).
- Incremental decoding updates slices using `jax.lax.dynamic_update_slice`.
- Gemma4 supports KV cache sharing patterns across layers via `create_kv_cache_sharing_patterns` `[tunix/models/gemma4/model.py:49]()`.

**Sources:** [tunix/models/gemma4/config.py:65-66](), [tests/models/gemma4/model_test.py:89-96]()

---

### Sharding and Distribution

`ShardingConfig` defines partition specifications (`PartitionSpec` / `P`) for parameters and activations to coordinate Fully Sharded Data Parallel (FSDP) and Tensor Parallel (TP) `[tunix/models/gemma4/config.py:87-145]()`.
- `shard()` utility applies JAX sharding constraints safely across meshes `[tunix/models/gemma4/attention.py:41]()`.
- `RematConfig` (`NONE`, `BLOCK`, `DECODER`) governs activation checkpointing policies to balance accelerator memory and compute (`jax.checkpoint`) `[tunix/models/gemma4/config.py:69-73]()`.

**Sources:** [tunix/models/gemma4/config.py:87-145](), [tunix/models/gemma4/attention.py:41]()

---

## Component Comparison Table

| Component | Qwen2 | Qwen3 | Llama3 | Gemma3 | Gemma4 |
|-----------|-------|-------|--------|--------|--------|
| **Embedding Scaling** | None | None | None | √embed_dim | √embed_dim |
| **RMSNorm Formula** | w × (x/rms) | w × (x/rms) | w × (x/rms) | (x/rms) × (1+w) | (x/rms) × (1+w) |
| **MoE Support** | ✗ | ✓ | ✗ | ✗ | ✓ (`MoERagged`) |
| **Flash Attention / Pallas** | Optional | Optional | Optional | Optional | ✓ (`SplashAttentionImpl`) |
| **KV Cache Sharing** | ✗ | ✗ | ✗ | ✗ | ✓ |

**Sources:** [tunix/models/qwen2/model.py](), [tunix/models/qwen3/model.py](), [tunix/models/llama3/model.py](), [tunix/models/gemma3/model.py](), [tunix/models/gemma4/model.py]()

---

# Page: Qwen Models (Qwen2 and Qwen3)

# Qwen Models (Qwen2 and Qwen3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/generate/vllm_sampler_qwen_test.py](tests/generate/vllm_sampler_qwen_test.py)
- [tunix/models/gemma/model.py](tunix/models/gemma/model.py)
- [tunix/models/gemma3/model.py](tunix/models/gemma3/model.py)
- [tunix/models/llama3/model.py](tunix/models/llama3/model.py)
- [tunix/models/qwen2/mapping_vllm_jax.py](tunix/models/qwen2/mapping_vllm_jax.py)
- [tunix/models/qwen2/model.py](tunix/models/qwen2/model.py)
- [tunix/models/qwen3/__init__.py](tunix/models/qwen3/__init__.py)
- [tunix/models/qwen3/mapping_sglang_jax.py](tunix/models/qwen3/mapping_sglang_jax.py)
- [tunix/models/qwen3/mapping_vllm_jax.py](tunix/models/qwen3/mapping_vllm_jax.py)
- [tunix/models/qwen3/model.py](tunix/models/qwen3/model.py)

</details>



This document details the implementation of Qwen2 and Qwen3 model architectures within Tunix, including decoder blocks, attention mechanisms, Mixture-of-Experts (MoE) support, sharding configurations, and backend key mappings for inference integration (vLLM and SGLang-JAX). Both models are implemented as `flax.nnx.Module` subclasses [tunix/models/qwen2/model.py:22](), [tunix/models/qwen3/model.py:23]().

For information about model loading and LoRA integration, see [Model Loading and AutoModel System](#2.6). For sharding strategy details, see [Configuration and Sharding Strategies](#2.5).

## Architecture Overview

Both Qwen2 and Qwen3 follow standard decoder-only transformer architectures with RMSNorm pre-normalization, SwiGLU activation, and Grouped Query Attention (GQA).

```mermaid
graph TB
    subgraph "Qwen2 & Qwen3 Architecture"
        Input["Input Tokens<br/>[B, L]"]
        Embedder["Embedder<br/>tunix/models/qwen2/model.py:231"]
        Layers["N × DecoderLayer<br/>tunix/models/qwen2/model.py:555"]
        FinalNorm["RMSNorm<br/>final_norm"]
        Head["LM Head<br/>embedder.decode()"]
        Output["Logits<br/>[B, L, V]"]
        
        Input --> Embedder
        Embedder --> Layers
        Layers --> FinalNorm
        FinalNorm --> Head
        Head --> Output
    end
```

**Sources:** [tunix/models/qwen2/model.py:609-696](), [tunix/models/qwen3/model.py:662-759]()

## Model Variants and Configurations

### Qwen2 Configurations

The `ModelConfig` class provides factory methods for Qwen2 variants:

| Variant | Layers | Embed Dim | Hidden Dim | Heads | KV Heads | Vocab Size | RoPE θ | Tied Embedding |
|---------|--------|-----------|------------|-------|----------|------------|---------|----------------|
| `qwen2p5_0p5b` | 24 | 896 | 4864 | 14 | 2 | 151936 | 1,000,000 | Yes |
| `qwen2p5_1p5b` | 28 | 1536 | 8960 | 12 | 2 | 151936 | 1,000,000 | Yes |
| `deepseek_r1_distill_qwen_1p5b` | 28 | 1536 | 8960 | 12 | 2 | 151936 | 10,000 | No |
| `qwen2p5_math_1p5b` | 28 | 1536 | 8960 | 12 | 2 | 151936 | 10,000 | Yes |
| `qwen2p5_3b` | 36 | 2048 | 11008 | 16 | 2 | 151936 | 1,000,000 | Yes |

**Sources:** [tunix/models/qwen2/model.py:96-213]()

### Qwen3 Configurations

Qwen3 supports extended sizes and sparse MoE configurations:

| Variant | Layers | Embed Dim | Hidden Dim | Heads | KV Heads | Experts | Experts/Tok | RoPE θ | Tied Embedding |
|---------|--------|-----------|------------|-------|----------|---------|-------------|---------|----------------|
| `qwen3_0p6b` | 28 | 1024 | 3072 | 16 | 8 | None | None | 1,000,000 | No |
| `qwen3_1p7b` | 28 | 2048 | 6144 | 16 | 8 | None | None | 1,000,000 | No |
| `qwen3_4b` | 36 | 2560 | 9728 | 32 | 8 | None | None | 1,000,000 | Yes |
| `qwen3_30b_a3b` | 48 | 2048 | 768 | 32 | 4 | 128 | 8 | 1,000,000 | No |

**Sources:** [tunix/models/qwen3/model.py:163-223]()

## Core Components

### Embedder and Parameter Sharding

The `Embedder` module handles token embedding lookup and linear vocabulary projection [tunix/models/qwen2/model.py:231-257](), [tunix/models/qwen3/model.py:246-272]().

```mermaid
graph LR
    Tokens["Token IDs<br/>[B, L]"] --> Embed["Embedder.encode()<br/>input_embedding"]
    Embed --> Act["Hidden States<br/>[B, L, D]"]
    Act --> Decode["Embedder.decode()<br/>Logits Projection"]
    Decode --> Logits["Logits<br/>[B, L, V]"]
```

**Sources:** [tunix/models/qwen2/model.py:231-257](), [tunix/models/qwen3/model.py:246-272]()

### Attention Mechanism

```mermaid
graph TB
    subgraph "Attention Subsystem"
        Input["Input x<br/>[B, T, D]"]
        QProj["q_proj<br/>Einsum"]
        KProj["k_proj<br/>Einsum"]
        VProj["v_proj<br/>Einsum"]
        
        Input --> QProj
        Input --> KProj
        Input --> VProj
        
        Q3Norm["Q/K Normalization<br/>RMSNorm (Qwen3 only)"]
        QProj --> Q3Norm
        KProj --> Q3Norm
        
        RoPE["Rotary Position Embedding<br/>apply_rope"]
        Q3Norm --> RoPE
        VProj --> GQA["Grouped Query Attention<br/>scale = head_dim^-0.5"]
        RoPE --> GQA
        
        OProj["o_proj<br/>Einsum"]
        GQA --> OProj
        OProj --> Output["Attention Output"]
    end
```

**Sources:** [tunix/models/qwen2/model.py:340-506](), [tunix/models/qwen3/model.py:325-476]()

### Mixture of Experts (MoE) in Qwen3

The `MoELayer` implements sparse MoE routing where tokens are dispatched to top-$K$ experts [tunix/models/qwen3/model.py:478-554]().

```mermaid
graph TB
    Input["Tokens [B, T, D]"] --> Router["router<br/>Linear(D, num_experts)"]
    Router --> Softmax["softmax + top_k"]
    Softmax --> Weights["routing_weights"]
    Softmax --> Indices["routing_idx"]
    
    Indices --> Dispatch["dispatch_mask"]
    Input --> Dispatch
    
    Dispatch --> ExpertProc["Expert MLP Processing<br/>gate_proj, up_proj, down_proj"]
    ExpertProc --> Combine["Weighted Combination<br/>einsum"]
    Weights --> Combine
    Combine --> Output["MoE Output [B, T, D]"]
```

**Sources:** [tunix/models/qwen3/model.py:478-554]()

## Backend Key Mappings and Inference Integration

Tunix provides backend mapping configurations in `tunix/models/qwen2/mapping_vllm_jax.py`, `tunix/models/qwen3/mapping_vllm_jax.py`, and `tunix/models/qwen3/mapping_sglang_jax.py` to synchronize weights between Tunix actors and inference engines (vLLM and SGLang-JAX).

```mermaid
graph TB
    subgraph "Tunix Model Representation"
        TModel["Tunix Actor Model<br/>nnx.Module state"]
    end
    
    subgraph "Mapping Subsystem"
        MapConfig["MappingConfig<br/>BackendMappingMixin"]
        VLLMMap["VLLM_JAX_MAPPING<br/>mapping_vllm_jax.py"]
        SGLMap["SGLANG_JAX_MAPPING<br/>mapping_sglang_jax.py"]
        
        TModel --> MapConfig
        MapConfig --> VLLMMap
        MapConfig --> SGLMap
    end
    
    subgraph "Inference Backends"
        VLLM["vLLM JAX Engine"]
        SGLang["SGLang-JAX Engine"]
        
        VLLMMap --> VLLM
        SGLMap --> SGLang
    end
```

The mapping dictionaries specify key translations, tensor transpose rules (e.g., embedding weight transposition), and sharding partition specs across TPU mesh axes (`tp`, `fsdp`).

**Sources:** [tunix/models/qwen2/mapping_vllm_jax.py:25-77](), [tunix/models/qwen3/mapping_vllm_jax.py:25-85](), [tunix/models/qwen3/mapping_sglang_jax.py:27-91]()

## Class Hierarchy and Code Mapping

```mermaid
graph TB
    Module["flax.nnx.Module"] --> Qwen2["Qwen2<br/>tunix/models/qwen2/model.py"]
    Module --> Qwen3["Qwen3<br/>tunix/models/qwen3/model.py"]
    
    Qwen2 --> Decoder2["DecoderLayer<br/>qwen2/model.py:555"]
    Qwen3 --> Decoder3["DecoderLayer<br/>qwen3/model.py:603"]
    
    Decoder2 --> Attn2["Attention<br/>qwen2/model.py:340"]
    Decoder2 --> MLP2["MLP<br/>qwen2/model.py:508"]
    
    Decoder3 --> Attn3["Attention<br/>qwen3/model.py:325"]
    Decoder3 --> MLP3["MLP<br/>qwen3/model.py:556"]
    Decoder3 --> MoE3["MoELayer<br/>qwen3/model.py:478"]
```

**Sources:** [tunix/models/qwen2/model.py:1-717](), [tunix/models/qwen3/model.py:1-780]()

---

# Page: Gemma Models (Gemma, Gemma2, and Gemma3)

# Gemma Models (Gemma, Gemma2, and Gemma3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/sft/vlm_training.py](examples/sft/vlm_training.py)
- [tests/models/gemma3/merge_embeddings_test.py](tests/models/gemma3/merge_embeddings_test.py)
- [tests/models/gemma3/utils_test.py](tests/models/gemma3/utils_test.py)
- [tests/models/gemma_all/gemma_params_test.py](tests/models/gemma_all/gemma_params_test.py)
- [tests/models/qwen3/qwen_params_test.py](tests/models/qwen3/qwen_params_test.py)
- [tunix/models/gemma/model.py](tunix/models/gemma/model.py)
- [tunix/models/gemma/params_safetensors.py](tunix/models/gemma/params_safetensors.py)
- [tunix/models/gemma3/merge_embeddings.py](tunix/models/gemma3/merge_embeddings.py)
- [tunix/models/gemma3/model.py](tunix/models/gemma3/model.py)
- [tunix/models/gemma3/params_safetensors.py](tunix/models/gemma3/params_safetensors.py)
- [tunix/models/gemma3/utils.py](tunix/models/gemma3/utils.py)
- [tunix/models/gemma3/vision.py](tunix/models/gemma3/vision.py)
- [tunix/models/llama3/model.py](tunix/models/llama3/model.py)
- [tunix/models/qwen2/model.py](tunix/models/qwen2/model.py)
- [tunix/models/qwen3/model.py](tunix/models/qwen3/model.py)
- [tunix/utils/torch_utils.py](tunix/utils/torch_utils.py)

</details>



## Purpose and Scope

This document covers the high-level implementation of the Gemma model family in Tunix, spanning the original Gemma, Gemma2, and Gemma3 architectures. It outlines key architectural innovations such as alternating and fixed sliding window attention patterns, soft-capping techniques, normalization variants, dual-frequency RoPE, and multimodal vision encoder integration. 

Because this is a parent page, deep technical dives into multimodal components, processors, and parameter loading are delegated to child pages. For detailed documentation on multimodal packages, vision/audio encoders, and safetensors loading, see [Gemma4 Multimodal Architecture](#2.3.1). For general shared building blocks like embeddings and standard feed-forward networks, see [Shared Components and Design Patterns](#2.1).

Sources: [tunix/models/gemma/model.py:15-112](), [tunix/models/gemma3/model.py:15-128]()

---

## Model Family Overview and Configurations

Tunix implements three generations of Gemma models, ranging from lightweight text variants to multimodal configurations. Each model family is driven by dedicated configuration dataclasses defining dimensions, heads, layer counts, and architectural switches.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Gemma1["Original Gemma (2B, 7B)"]
        Gemma2["Gemma 2 (2B, 9B)"]
        Gemma3["Gemma 3 (Text & Vision)"]
    end

    subgraph "Code Entity Space"
        CFG1["tunix.models.gemma.model.ModelConfig"]
        CFG2["tunix.models.gemma.model.ModelConfig.gemma2_9b"]
        CFG3["tunix.models.gemma3.model.ModelConfig"]
    end

    Gemma1 --> CFG1
    Gemma2 --> CFG2
    Gemma3 --> CFG3

    style Gemma1 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Gemma2 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Gemma3 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CFG1 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CFG2 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CFG3 fill:#f9f9f9,stroke:#333,stroke-width:2px
```

*Diagram: Mapping Gemma model generations to their respective JAX configuration classes.*

Sources: [tunix/models/gemma/model.py:91-111](), [tunix/models/gemma3/model.py:103-128]()

---

## Architectural Evolution and Components

The Gemma architecture evolved across generations to incorporate enhanced training stability and multimodal features:
- **Gemma:** Standard pre-normalization transformer with global attention across all layers and GELU activations [tunix/models/gemma/model.py:113-152]().
- **Gemma2:** Introduces alternating local sliding window and global attention, post-normalization layers, and attention/final logit soft-capping [tunix/models/gemma/model.py:163-211]().
- **Gemma3:** Features a fixed attention pattern (e.g., 5 local sliding window layers followed by 1 global layer), dual-frequency RoPE, Q/K normalization per head dimension, and integrated multimodal embedding merging [tunix/models/gemma3/model.py:104-124]().

Sources: [tunix/models/gemma/model.py:113-211](), [tunix/models/gemma3/model.py:104-124]()

---

## Multimodal Integration and Embedding Merging

Gemma3 incorporates vision encoder integration via SigLIP to process image inputs alongside text tokens [tunix/models/gemma3/vision.py:15-80](). The vision patches are processed through the vision tower and projected into the transformer's hidden dimension space before being merged into the text embedding sequence.

```mermaid
graph TB
    subgraph "Natural Language Space"
        MultimodalInput["Multimodal Image-Text Inputs"]
        VisionTower["SigLIP Vision Encoder"]
        EmbeddingMerge["Embedding Merging Module"]
    end

    subgraph "Code Entity Space"
        VisionConfig["tunix.models.gemma3.vision.SigLIPConfig"]
        VisionAttn["tunix.models.gemma3.vision.VisionAttention"]
        MergeFn["tunix.models.gemma3.merge_embeddings.merge_embeddings"]
        ModelCfg["tunix.models.gemma3.model.ModelConfig"]
    end

    MultimodalInput --> VisionConfig
    VisionTower --> VisionAttn
    EmbeddingMerge --> MergeFn
    ModelCfg --> VisionConfig

    style MultimodalInput fill:#f9f9f9,stroke:#333,stroke-width:2px
    style VisionTower fill:#f9f9f9,stroke:#333,stroke-width:2px
    style EmbeddingMerge fill:#f9f9f9,stroke:#333,stroke-width:2px
    style VisionConfig fill:#f9f9f9,stroke:#333,stroke-width:2px
    style VisionAttn fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MergeFn fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ModelCfg fill:#f9f9f9,stroke:#333,stroke-width:2px
```

*Diagram: Associating multimodal concepts with Gemma3 vision and merging code entities.*

Embedding merging is handled by specialized utilities that substitute placeholder token positions in text embeddings with projected visual features [tunix/models/gemma3/merge_embeddings.py:23-32](). For comprehensive documentation on multimodal architectures, encoders, processors, and weights loading, see [Gemma4 Multimodal Architecture](#2.3.1).

Sources: [tunix/models/gemma3/vision.py:33-76](), [tunix/models/gemma3/merge_embeddings.py:23-32]()

---

# Page: Gemma4 Multimodal Architecture

# Gemma4 Multimodal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/models/cache_utils_test.py](tests/models/cache_utils_test.py)
- [tests/models/flash_attention_cache_test.py](tests/models/flash_attention_cache_test.py)
- [tests/models/gemma4/attention_test.py](tests/models/gemma4/attention_test.py)
- [tests/models/gemma4/gemma4_params_test.py](tests/models/gemma4/gemma4_params_test.py)
- [tests/models/gemma4/model_test.py](tests/models/gemma4/model_test.py)
- [tests/processors/audio_processor_test.py](tests/processors/audio_processor_test.py)
- [tests/processors/image_processor_test.py](tests/processors/image_processor_test.py)
- [tunix/models/cache_utils.py](tunix/models/cache_utils.py)
- [tunix/models/gemma4/attention.py](tunix/models/gemma4/attention.py)
- [tunix/models/gemma4/audio.py](tunix/models/gemma4/audio.py)
- [tunix/models/gemma4/config.py](tunix/models/gemma4/config.py)
- [tunix/models/gemma4/layers.py](tunix/models/gemma4/layers.py)
- [tunix/models/gemma4/model.py](tunix/models/gemma4/model.py)
- [tunix/models/gemma4/moe.py](tunix/models/gemma4/moe.py)
- [tunix/models/gemma4/params.py](tunix/models/gemma4/params.py)
- [tunix/models/gemma4/params_safetensors.py](tunix/models/gemma4/params_safetensors.py)
- [tunix/models/gemma4/sampling_example.ipynb](tunix/models/gemma4/sampling_example.ipynb)
- [tunix/models/gemma4/vision.py](tunix/models/gemma4/vision.py)
- [tunix/processors/audio_processor.py](tunix/processors/audio_processor.py)
- [tunix/processors/image_processor.py](tunix/processors/image_processor.py)
- [tunix/utils/sharding_utils.py](tunix/utils/sharding_utils.py)

</details>



## Purpose and Scope
This document details the technical implementation of the Gemma 4 multimodal architecture within the `tunix` framework (`tunix/models/gemma4/`). It covers model configuration, attention mechanisms, Mixture of Experts (MoE) layers, vision and audio encoders, and parameter loading utilities utilizing Flax NNX and JAX.

---

## 1. Configuration and Sharding Framework
The Gemma 4 architecture is governed by declarative dataclasses defined in `tunix/models/gemma4/config.py`. The `ModelConfig` class controls architectural hyperparameters, attention patterns, sequence chunking, and kv cache sharing ratios [tunix/models/gemma4/config.py:148-198]().

Key configuration options include:
- `num_layers`: Total depth of the transformer stack.
- `embed_dim`: Hidden embedding size of the model.
- `hidden_dim`: Feed-forward intermediate dimension.
- `attention_pattern`: A tuple of `AttentionType` elements (e.g., `AttentionType.LOCAL_SLIDING`, `AttentionType.GLOBAL`) dictating the attention type per layer [tunix/models/gemma4/config.py:164]().
- `frac_shared_layers`: Fraction of KV caches shared across layers to optimize memory consumption.

The `ShardingConfig` class specifies JAX `PartitionSpec` rules for tensor parallelism (`tp`) and Fully Sharded Data Parallel (`fsdp`) across model parameters and intermediate activations [tunix/models/gemma4/config.py:86-145]().

```mermaid
graph TD
    A["ModelConfig"] --> B["ShardingConfig"]
    A --> C["AttentionType Pattern"]
    B --> D["VisionShardingConfig"]
    B --> E["MoE Weight Partitions"]
```
*Sources: `tunix/models/gemma4/config.py:86-198`*

---

## 2. Model Topology, Attention, and Layers
The core transformer execution graph is implemented in `tunix/models/gemma4/model.py`. The top-level model is structured around `DecoderLayer`, which coordinates normalization, attention, dense feed-forward networks, and optional MoE layers [tunix/models/gemma4/model.py:138-231]().

### Decoder Layers and Feed-Forward Blocks
Each `DecoderLayer` applies pre-attention normalization (`RMSNorm`), multi-head or grouped-query attention (`Attention`), post-attention normalization, and feed-forward transformation (`FeedForward` or `MoERagged`) [tunix/models/gemma4/model.py:151-212](). 

The `FeedForward` module computes standard gated linear units (GELU) with optional checkpointing policies defined via `RematConfig` [tunix/models/gemma4/model.py:67-136]().

```mermaid
graph TD
    Input["Input Tensor (BTD)"] --> PreNorm["RMSNorm (pre_attention_norm)"]
    PreNorm --> Attn["Attention (Attention)"]
    Attn --> PostNorm["RMSNorm (post_attention_norm)"]
    PostNorm --> Residual["Residual Add"]
    Residual --> PreFfNorm["RMSNorm (pre_ffw_norm)"]
    PreFfNorm --> MLP["FeedForward / MoERagged"]
    MLP --> FinalNorm["RMSNorm (post_ffw_norm)"]
    FinalNorm --> Output["Decoder Layer Output"]
```
*Natural Language to Code Entity Space Mapping for Decoder Layer execution.*

*Sources: `tunix/models/gemma4/model.py:67-231`*

### Attention Mechanism and Pallas Splash Kernels
The `Attention` module in `tunix/models/gemma4/attention.py` handles multi-head attention, local sliding-window attention, and global attention variants with variable key sizes and KV head counts [tunix/models/gemma4/attention.py:133-194](). 

It integrates with TPU Pallas Splash Attention kernels (`splash_attention_kernel`) and memoized mask generators (`_get_local_mask`, `_get_causal_mask`) to optimize high-performance prefill and decode phases [tunix/models/gemma4/attention.py:55-72]().

```mermaid
graph TD
    Q["Query Tensor (BTNH)"] --> AttnOp["Attention Module (tunix/models/gemma4/attention.py)"]
    K["Key Tensor (BSKH)"] --> AttnOp
    V["Value Tensor (BSKH)"] --> AttnOp
    Mask["Memoized Mask (_get_local_mask / _get_causal_mask)"] --> AttnOp
    AttnOp --> Splash["Pallas Splash Kernel / Eager Attention"]
    Splash --> Output["Attention Output (BTD)"]
```
*Natural Language to Code Entity Space Mapping for Attention execution.*

*Sources: `tunix/models/gemma4/attention.py:55-194`*

### Mixture of Experts (MoE) Layers
When `enable_moe` is active, layers incorporate `MoERagged` from `tunix/models/gemma4/moe.py` [tunix/models/gemma4/model.py:180-198](). 
- `_expert_dispatch`: Groups and sorts tokens across experts based on routing choices [tunix/models/gemma4/moe.py:32-65]().
- `_expert_collect`: Recombines expert outputs back to original token ordering [tunix/models/gemma4/moe.py:68-78]().
- `MoERagged.block`: Executes ragged dot products over sparse expert weights using `jax.lax.ragged_dot` [tunix/models/gemma4/moe.py:80-206]().

*Sources: `tunix/models/gemma4/moe.py:32-206`, `tunix/models/gemma4/model.py:180-198`*

---

## 3. Vision and Audio Encoders and Processors
Multimodal inputs are processed via specialized encoders and processors:
- **Vision Encoder**: Configured via `VisionEncoderConfig` in `tunix/models/gemma4/vision.py` [tunix/models/gemma4/vision.py:75-110](). It handles patch embedding, multi-dimensional RoPE (`apply_multidimensional_rope`), factorized positional embeddings (`factorized_posemb`), and average pooling by positions (`avg_pool_by_positions`) [tunix/models/gemma4/vision.py:151-213]().
- **Vision Sharding**: Managed by `VisionShardingConfig`, defining sharding specs for patch kernels, attention projections, and feed-forward activations [tunix/models/gemma4/vision.py:27-66]().
- **Audio Encoder**: Located in `tunix/models/gemma4/audio.py`, integrated into multimodal instruction-tuned model configurations via `PreprocessedAudioInput` containers [tunix/models/gemma4/config.py:48-61]().

*Sources: `tunix/models/gemma4/vision.py:27-213`, `tunix/models/gemma4/config.py:33-61`*

---

## 4. Safetensors and Checkpoint Parameter Loading
Parameter loading is split between `params_safetensors.py` (for Hugging Face safetensors parsing) and `params.py` (for Orbax checkpoint restoration).

- `_get_key_and_transform_mapping`: Maps upstream torch parameter names and structures to Tunix NNX parameter paths, applying required transposition or reshaping rules for attention and feed-forward weights [tunix/models/gemma4/params_safetensors.py:27-160]().
- `create_model_from_checkpoint`: Restores raw Orbax/safetensors parameters, prunes multimodal parameters for text-only configurations (`_prune_to_model_keys`), validates expected shapes (`_validate_param_shapes`), and updates model state under an optional JAX mesh [tunix/models/gemma4/params.py:49-96]().

*Sources: `tunix/models/gemma4/params_safetensors.py:27-160`, `tunix/models/gemma4/params.py:49-189`*

---

# Page: Llama3 Models

# Llama3 Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/llama3_example.py](scripts/llama3_example.py)
- [tests/generate/mappings_config_test.py](tests/generate/mappings_config_test.py)
- [tests/model_alignment/qwen_align_test.py](tests/model_alignment/qwen_align_test.py)
- [tunix/models/gemma/model.py](tunix/models/gemma/model.py)
- [tunix/models/gemma3/model.py](tunix/models/gemma3/model.py)
- [tunix/models/llama3/model.py](tunix/models/llama3/model.py)
- [tunix/models/qwen2/model.py](tunix/models/qwen2/model.py)
- [tunix/models/qwen3/model.py](tunix/models/qwen3/model.py)

</details>



The Llama3 model implementation provides JAX/Flax-native decoder-only transformer architectures for Meta's Llama 3.1 and 3.2 model families. The implementation is located in [tunix/models/llama3/model.py]() and follows the shared component design described in section 2.1.

The `Llama3` class supports Grouped Query Attention (GQA), Rotary Position Embeddings (RoPE), optional weight tying for smaller models, and KV caching for efficient inference. The implementation integrates with Tunix's sharding system (see section 2.5) and generation infrastructure (see section 3).

Sources: [tunix/models/llama3/model.py:1-701]()

## Model Architecture

The `Llama3` class in [tunix/models/llama3/model.py]() implements a standard decoder-only transformer with the hierarchical structure shown below, bridging natural language spaces to concrete JAX/NNX code entities.

**Llama3 Model Hierarchy**

```mermaid
graph TB
    subgraph "Natural Language Space"
        Model["Llama 3.1 / 3.2 Model Family"]
        DecoderLayers["Decoder Blocks with GQA & SwiGLU"]
        TokenizerVocab["Tokenizer & Vocabulary (128k+)"]
    end

    subgraph "Code Entity Space [tunix/models/llama3/model.py]"
        Llama3Class["Llama3 (nnx.Module)"]
        Embedder["Embedder<br/>input_embedding: nnx.Param"]
        Layers["layers: nnx.List[DecoderLayer]<br/>× config.num_layers"]
        FinalNorm["final_norm: RMSNorm"]
        LMHead["lm_head: Einsum<br/>(optional, if not weight_tying)"]
    end
    
    subgraph "DecoderLayer [tunix/models/llama3/model.py]"
        InputNorm["input_layernorm: RMSNorm"]
        Attn["attn: Attention"]
        PostNorm["post_attention_layernorm: RMSNorm"]
        MLPBlock["mlp: MLP"]
    end
    
    subgraph "Attention [tunix/models/llama3/model.py]"
        QProj["q_proj: Einsum<br/>'BTD,DNH->BTNH'"]
        KProj["k_proj: Einsum<br/>'BSD,DKH->BSKH'"]
        VProj["v_proj: Einsum<br/>'BSD,DKH->BSKH'"]
        OProj["o_proj: Einsum<br/>'BTNH,NHD->BTD'"]
    end
    
    subgraph "MLP [tunix/models/llama3/model.py]"
        GateProj["gate_proj: nnx.Linear"]
        UpProj["up_proj: nnx.Linear"]
        DownProj["down_proj: nnx.Linear"]
    end

    Model --> Llama3Class
    TokenizerVocab --> Embedder
    DecoderLayers --> Layers
    
    Llama3Class --> Embedder
    Llama3Class --> Layers
    Llama3Class --> FinalNorm
    Llama3Class --> LMHead
    
    Layers --> InputNorm
    Layers --> Attn
    Layers --> PostNorm
    Layers --> MLPBlock
    
    Attn --> QProj
    Attn --> KProj
    Attn --> VProj
    Attn --> OProj
    
    MLPBlock --> GateProj
    MLPBlock --> UpProj
    MLPBlock --> DownProj
```

Sources: [tunix/models/llama3/model.py:474-508](), [tunix/models/llama3/model.py:420-471](), [tunix/models/llama3/model.py:247-369](), [tunix/models/llama3/model.py:372-417]()

### Forward Pass Signature

The `Llama3.__call__()` method has the following signature:

```python
def __call__(
    self,
    input_tokens: jaxtyping.Array,  # [B, L]
    positions: jaxtyping.Array,      # [B, L]
    cache: Cache | None,             # Optional KV cache
    attention_mask: jaxtyping.Array, # [B, L, L']
) -> tuple[jaxtyping.Array, Cache | None]:
    # Returns: (logits, updated_cache)
```

The model processes inputs through the embedding layer, applies all decoder layers sequentially, normalizes with `final_norm`, and produces logits either through `lm_head` or by reusing the embedding matrix (if `weight_tying=True`).

Sources: [tunix/models/llama3/model.py:526-569]()

## Model Configuration

The `ModelConfig` dataclass in [tunix/models/llama3/model.py:86-189]() specifies model architecture parameters:

**Configuration Fields**

| Field | Type | Description |
|-------|------|-------------|
| `num_layers` | `int` | Number of decoder layers |
| `vocab_size` | `int` | Vocabulary size |
| `embed_dim` | `int` | Hidden state dimension |
| `hidden_dim` | `int` | MLP intermediate dimension |
| `num_heads` | `int` | Number of attention heads |
| `head_dim` | `int` | Dimension per attention head |
| `num_kv_heads` | `int` | Number of key-value heads (for GQA) |
| `rope_theta` | `int` | RoPE frequency base |
| `norm_eps` | `float` | RMSNorm epsilon |
| `shd_config` | `ShardingConfig` | Sharding configuration |
| `weight_tying` | `bool` | Share embedding/output weights |

### Predefined Model Variants

The class provides factory methods for standard model sizes:

- **Llama3.2 1B** (`ModelConfig.llama3p2_1b()`): 16 layers, 2048 embed_dim, 32 heads, 8 KV heads, weight_tying=True [tunix/models/llama3/model.py:104-116]()
- **Llama3.2 3B** (`ModelConfig.llama3p2_3b()`): 28 layers, 3072 embed_dim, 24 heads, 8 KV heads, weight_tying=True [tunix/models/llama3/model.py:124-136]()
- **Llama3.1 8B** (`ModelConfig.llama3p1_8b()`): 32 layers, 4096 embed_dim, 32 heads, 8 KV heads, weight_tying=False [tunix/models/llama3/model.py:143-155]()

Sources: [tunix/models/llama3/model.py:86-189]()

## Sharding Configuration

The `ShardingConfig` dataclass in [tunix/models/llama3/model.py:49-83]() controls tensor placement across device meshes for distributed training. It specifies partition specs for all model parameters and activations.

**Sharding Specification Fields**

| Field | Shape Pattern | Default Sharding |
|-------|---------------|------------------|
| `emb_vd` | `(vocab, dim)` | `('tp', 'fsdp')` [tunix/models/llama3/model.py:70]() |
| `emb_dv` | `(dim, vocab)` | `('fsdp', 'tp')` [tunix/models/llama3/model.py:71]() |
| `q_weight_dnh` | `(dim, heads, head_dim)` | `('tp', 'fsdp', None)` [tunix/models/llama3/model.py:72]() |
| `kv_weight_dnh` | `(dim, kv_heads, head_dim)` | `('tp', 'fsdp', None)` [tunix/models/llama3/model.py:73]() |
| `o_weight_nhd` | `(heads, head_dim, dim)` | `('tp', None, 'fsdp')` [tunix/models/llama3/model.py:74]() |
| `ffw_weight_df` | `(dim, hidden)` | `('fsdp', 'tp')` [tunix/models/llama3/model.py:75]() |
| `ffw_weight_fd` | `(hidden, dim)` | `('tp', 'fsdp')` [tunix/models/llama3/model.py:76]() |
| `rms_norm_weight` | `(dim,)` | `('tp',)` [tunix/models/llama3/model.py:77]() |
| `act_btd` | `(batch, time, dim)` | `('fsdp', None, 'tp')` [tunix/models/llama3/model.py:78]() |

The `get_default_sharding(is_sampling=False)` factory method returns the standard configuration [tunix/models/llama3/model.py:66-82](). The `shard()` function in [tunix/models/llama3/model.py:190-196]() applies sharding constraints using `jax.lax.with_sharding_constraint()`.

Sources: [tunix/models/llama3/model.py:49-83](), [tunix/models/llama3/model.py:190-196]()

## Architecture Components

### Attention Mechanism

The `Attention` class in [tunix/models/llama3/model.py:247-369]() implements Grouped Query Attention with RoPE:

**Attention Component Structure**
```mermaid
graph LR
    Input["x: [B,T,D]"] --> QProjEinsum["q_proj: Einsum<br/>BTD,DNH->BTNH"]
    Input --> KProjEinsum["k_proj: Einsum<br/>BSD,DKH->BSKH"]
    Input --> VProjEinsum["v_proj: Einsum<br/>BSD,DKH->BSKH"]
    
    QProjEinsum --> RoPEQ["apply_rope()"]
    KProjEinsum --> RoPEK["apply_rope()"]
    
    RoPEQ --> GQA["GQA Attention<br/>BTHGD,BSHD->BHGTS"]
    RoPEK --> GQA
    VProjEinsum --> CacheUpdate["Cache Update<br/>dynamic_update_slice"]
    CacheUpdate --> GQA
    
    GQA --> Softmax["softmax"]
    Softmax --> MatMul["BHGTS,BSHD->BTHGD"]
    MatMul --> OProjEinsum["o_proj: Einsum<br/>BTNH,NHD->BTD"]
    OProjEinsum --> Output["output: [B,T,D]"]
```

**Key Features:**
- **Grouped Query Attention**: `num_heads // num_kv_heads` query groups share each KV head [tunix/models/llama3/model.py:247-369]()
- **RoPE Application**: `apply_rope()` applies rotary embeddings [tunix/models/llama3/model.py:196-217]()
- **KV Caching**: Cache stored in `LayerCache` dict with keys `'k'`, `'v'`, `'end_index'` [tunix/models/llama3/model.py:35-36]()

Sources: [tunix/models/llama3/model.py:247-369](), [tunix/models/llama3/model.py:196-217]()

### MLP (Feed-Forward Network)

The `MLP` class in [tunix/models/llama3/model.py:372-417]() implements the SwiGLU variant using three linear layers (`gate_proj`, `up_proj`, `down_proj`) without bias.

Sources: [tunix/models/llama3/model.py:372-417]()

### RMSNorm and Embedder

- `RMSNorm` provides root mean square normalization computed in `float32` precision [tunix/models/llama3/model.py:220-244]().
- `Embedder` handles token embedding lookup via `encode()` and output projection via `decode()` [tunix/models/llama3/model.py:221-246]().

Sources: [tunix/models/llama3/model.py:220-246]()

## Parameters Loading

Parameters are loaded via the `params` module in `tunix/models/llama3/params.py` (referenced in scripts such as [scripts/llama3_example.py:45]()), supporting safetensors format conversion from HuggingFace repositories and zero-copy sharding setup across meshes.

Sources: [scripts/llama3_example.py:45]()

---

# Page: Configuration and Sharding Strategies

# Configuration and Sharding Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reliability.md](docs/reliability.md)
- [tests/sft/checkpoint_manager_test.py](tests/sft/checkpoint_manager_test.py)
- [tests/sft/peft_trainer_test.py](tests/sft/peft_trainer_test.py)
- [tests/sft/sharding_utils_test.py](tests/sft/sharding_utils_test.py)
- [tests/utils/mesh_test.py](tests/utils/mesh_test.py)
- [tests/utils/topology_test.py](tests/utils/topology_test.py)
- [tunix/models/gemma/model.py](tunix/models/gemma/model.py)
- [tunix/models/gemma3/model.py](tunix/models/gemma3/model.py)
- [tunix/models/llama3/model.py](tunix/models/llama3/model.py)
- [tunix/models/qwen2/model.py](tunix/models/qwen2/model.py)
- [tunix/models/qwen3/model.py](tunix/models/qwen3/model.py)
- [tunix/rl/trainer.py](tunix/rl/trainer.py)
- [tunix/sft/checkpoint_manager.py](tunix/sft/checkpoint_manager.py)
- [tunix/sft/peft_trainer.py](tunix/sft/peft_trainer.py)
- [tunix/sft/sharding_utils.py](tunix/sft/sharding_utils.py)
- [tunix/utils/mesh.py](tunix/utils/mesh.py)
- [tunix/utils/topology.py](tunix/utils/topology.py)

</details>



This document explains how Tunix configures model architectures and distributes computation across devices using JAX's sharding primitives. It covers the `ModelConfig` and `ShardingConfig` dataclasses, two-axis parallelism strategies (FSDP and tensor parallelism), tensor-level sharding specifications, and how these configurations are applied during model initialization and execution.

For information about model loading and the AutoModel system, see [Model Loading and AutoModel System](#2.6). For details on distributed training infrastructure and mesh configuration, see [Distributed Training and Sharding](#5.1).

## Configuration Architecture

Tunix uses a two-level configuration system: `ModelConfig` defines the model architecture parameters, while `ShardingConfig` specifies how tensors are distributed across devices.

### ModelConfig Dataclass

The `ModelConfig` dataclass encapsulates all architectural hyperparameters for a model. Every model family (Qwen, Llama, Gemma) defines its own `ModelConfig` with family-specific parameters.

**Common Fields Across Model Families:**

| Field | Type | Description |
|-------|------|-------------|
| `num_layers` | int | Number of transformer layers |
| `vocab_size` / `num_embed` | int | Vocabulary size |
| `embed_dim` | int | Hidden dimension size |
| `hidden_dim` | int | Feed-forward intermediate dimension |
| `num_heads` | int | Number of attention heads |
| `head_dim` | int | Dimension per attention head |
| `num_kv_heads` | int | Number of key-value heads (for GQA) |
| `shd_config` | ShardingConfig | Sharding strategy specification |
| `remat_config` | RematConfig | Activation checkpointing strategy |

**Model-Specific Configuration Examples:**

```mermaid
graph TD
    subgraph "Qwen3 ModelConfig"
        QC["ModelConfig"]
        QC --> QP1["num_layers: int"]
        QC --> QP2["embed_dim: int"]
        QC --> QP3["num_experts: int | None"]
        QC --> QP4["num_experts_per_tok: int | None"]
        QC --> QP5["rope_theta: int"]
        QC --> QP6["use_tied_embedding: bool"]
        QC --> QSC["shd_config: ShardingConfig"]
        QC --> QRC["remat_config: RematConfig"]
    end
    
    subgraph "Llama3 ModelConfig"
        LC["ModelConfig"]
        LC --> LP1["num_layers: int"]
        LC --> LP2["embed_dim: int"]
        LC --> LP3["rope_theta: int"]
        LC --> LP4["weight_tying: bool"]
        LC --> LSC["shd_config: ShardingConfig"]
        LC --> LRC["remat_config: RematConfig"]
    end
    
    subgraph "Gemma3 ModelConfig"
        GC["ModelConfig"]
        GC --> GP1["num_layers: int"]
        GC --> GP2["embed_dim: int"]
        GC --> GP3["sliding_window_size: int | None"]
        GC --> GP4["query_pre_attn_norm: Enum"]
        GC --> GP5["vision_config: SigLIPConfig | None"]
        GC --> GSC["shd_config: ShardingConfig"]
        GC --> GRC["remat_config: RematConfig"]
    end
```

Sources: [tunix/models/qwen3/model.py:162-185](), [tunix/models/llama3/model.py:85-101](), [tunix/models/gemma3/model.py:103-128]()

### ShardingConfig Dataclass

The `ShardingConfig` dataclass specifies how each tensor type should be partitioned across the device mesh. It uses tuples of axis names (or `None`) to define the `PartitionSpec` for each tensor dimension.

**Common ShardingConfig Fields:**

| Field | Tensor Type | Shape Convention | Description |
|-------|-------------|------------------|-------------|
| `emb_vd` | Embedding weights | (vocab, embed_dim) | Input embedding table |
| `emb_dv` | LM head weights | (embed_dim, vocab) | Output projection |
| `q_weight_dnh` | Query projection | (embed_dim, num_heads, head_dim) | Q matrix |
| `kv_weight_dnh` | Key/Value projection | (embed_dim, num_kv_heads, head_dim) | K/V matrices |
| `o_weight_nhd` | Output projection | (num_heads, head_dim, embed_dim) | Attention output |
| `ffw_weight_df` | FFN gate/up | (embed_dim, hidden_dim) | Feed-forward expansion |
| `ffw_weight_fd` | FFN down | (hidden_dim, embed_dim) | Feed-forward reduction |
| `rms_norm_weight` | Normalization | (embed_dim,) | RMSNorm scale |
| `act_btd` | Activations | (batch, seq_len, embed_dim) | Hidden states |
| `act_btf` | FFN activations | (batch, seq_len, hidden_dim) | FFN intermediate |
| `act_btnh` | Attention activations | (batch, seq_len, num_heads, head_dim) | Q/K/V projections |

Sources: [tunix/models/qwen3/model.py:117-159](), [tunix/models/qwen2/model.py:50-92](), [tunix/models/llama3/model.py:48-82]()

---

## Sharding Strategy Overview

Tunix uses a **two-axis parallelism strategy** combining Fully Sharded Data Parallel (FSDP) and Tensor Parallelism (TP). This approach enables efficient scaling across large device clusters while balancing memory usage and communication overhead.

### Two-Axis Device Mesh

```mermaid
graph LR
    subgraph "JAX Device Mesh"
        direction TB
        M["Mesh 'fsdp', 'tp'"]
        M --> FSDP["FSDP Axis<br/>Data/Model Parallelism<br/>Shards across replicas"]
        M --> TP["TP Axis<br/>Tensor Parallelism<br/>Shards within layers"]
    end
    
    subgraph "Example: 8 Devices"
        D["Device Layout<br/>fsdp=2, tp=4"]
        D --> R1["Replica 0<br/>Devices 0-3"]
        D --> R2["Replica 1<br/>Devices 4-7"]
        R1 --> D0["D0"]
        R1 --> D1["D1"]
        R1 --> D2["D2"]
        R1 --> D3["D3"]
        R2 --> D4["D4"]
        R2 --> D5["D5"]
        R2 --> D6["D6"]
        R2 --> D7["D7"]
    end
```

The mesh is created with two named axes:
- **`fsdp`**: Used for data parallelism (sharding across batch) and model parallelism (sharding model weights)
- **`tp`**: Used for tensor parallelism (splitting individual weight matrices and computations)

Sources: [tunix/models/qwen3/model.py:137-159](), [tunix/models/llama3/model.py:66-82]()

### Axis Naming Conventions

Axis names in `PartitionSpec` tuples indicate how each dimension should be partitioned:
- `'fsdp'`: Partition this dimension across the FSDP axis
- `'tp'`: Partition this dimension across the TP axis  
- `None`: Replicate this dimension across all devices

The `get_default_sharding()` method configures sharding based on mode:

```mermaid
graph TD
    GDS["get_default_sharding(is_sampling)"]
    GDS --> C{"is_sampling?"}
    C -->|False| TRAIN["Training Mode<br/>fsdp = 'fsdp'"]
    C -->|True| INFER["Inference Mode<br/>fsdp = None"]
    
    TRAIN --> TS["ShardingConfig with<br/>FSDP + TP axes"]
    INFER --> IS["ShardingConfig with<br/>TP axis only"]
    
    TS --> Example1["emb_vd=('tp', 'fsdp')<br/>act_btd=('fsdp', None, 'tp')"]
    IS --> Example2["emb_vd=('tp', None)<br/>act_btd=('fsdp', None, None)"]
```

Sources: [tunix/models/qwen3/model.py:137-159](), [tunix/models/llama3/model.py:65-82]()

---

## Tensor-Level Sharding Specifications

Different tensor types use different sharding patterns optimized for their access patterns and communication requirements.

### Weight Tensor Sharding

```mermaid
graph TD
    subgraph "Embedding Weights"
        EMB["emb_vd: ('tp', 'fsdp')<br/>(vocab_size, embed_dim)"]
        EMB --> EMBTP["Vocab sharded on TP<br/>Reduces memory per device"]
        EMB --> EMBFSDP["Embed_dim sharded on FSDP<br/>Enables parallel matmul"]
    end
    
    subgraph "Attention Weights"
        QPROJ["q_weight_dnh: ('fsdp', 'tp', None)<br/>(embed_dim, num_heads, head_dim)"]
        QPROJ --> QFSDP["Input dim on FSDP<br/>Matches activation sharding"]
        QPROJ --> QTP["Heads on TP<br/>Head-parallel attention"]
        
        KVPROJ["kv_weight_dnh: ('fsdp', 'tp', None)<br/>(embed_dim, num_kv_heads, head_dim)"]
        OPROJ["o_weight_nhd: ('tp', None, 'fsdp')<br/>(num_heads, head_dim, embed_dim)"]
    end
    
    subgraph "FFN Weights"
        GATE["ffw_weight_df: ('fsdp', 'tp')<br/>(embed_dim, hidden_dim)"]
        DOWN["ffw_weight_fd: ('tp', 'fsdp')<br/>(hidden_dim, embed_dim)"]
        GATE --> GATEFSDP["Input on FSDP"]
        GATE --> GATETP["Output on TP<br/>Column-parallel"]
        DOWN --> DOWNTP["Input on TP"]
        DOWN --> DOWNFSDP["Output on FSDP<br/>Row-parallel"]
    end
```

**Key Patterns:**
1. **Column-parallel layers** (gate_proj, up_proj): Shard output dimension on TP → `('fsdp', 'tp')`
2. **Row-parallel layers** (down_proj, o_proj): Shard input dimension on TP → `('tp', 'fsdp')`
3. **Attention heads**: Always sharded on TP axis for head-parallel computation

Sources: [tunix/models/qwen3/model.py:117-159](), [tunix/models/llama3/model.py:48-82]()

### Activation Tensor Sharding

Activations are sharded to match the weight sharding patterns they interact with:

| Activation | Shape | Sharding Spec | Rationale |
|------------|-------|---------------|-----------|
| `act_btd` | (batch, seq_len, embed_dim) | `('fsdp', sp, 'tp')` in training<br/>`('fsdp', sp, None)` in sampling | Batch on FSDP, sequence parallelism (sp), embed_dim on TP |
| `act_btf` | (batch, seq_len, hidden_dim) | `('fsdp', sp, 'tp')` | Matches FFN intermediate layer sharding |
| `act_btnh` | (batch, seq_len, num_heads, head_dim) | `('fsdp', sp, 'tp', None)` | Batch on FSDP, sequence parallelism, heads on TP |

Sources: [tunix/models/qwen3/model.py:137-159](), [tunix/models/qwen2/model.py:70-92]()

### Model-Specific Sharding Extensions

**Qwen2 QKV Bias:**
```python
qkv_bias: Tuple[str | None, ...] = ('tp',)  # Sharded along head dimension
```

**Qwen3 MoE Weights:**
```python
exp_weight_edf: Tuple[str | None, ...] = ('fsdp', None, 'tp')
exp_weight_efd: Tuple[str | None, ...] = ('fsdp', 'tp', None)
```

**Gemma3 Vision Components:**
```python
vision_proj: Tuple[str | None, ...] = ('fsdp', 'tp')  # Vision-to-text projection
vision_soft_emb_norm_weight: Tuple[str | None, ...] = ('tp',)  # Vision embedding norm
siglip: vision.SigLIPShardingConfig | None  # Separate config for vision encoder
```

Sources: [tunix/models/qwen2/model.py:67-91](), [tunix/models/qwen3/model.py:132-159](), [tunix/models/gemma3/model.py:65-90]()

---

## Applying Sharding Constraints

### The shard() Function & Utility Sharding

Sharding constraints are applied via `shard()` functions or utility modules like `sharding_utils.shard_input`:

```mermaid
graph LR
    subgraph "Sharding Application Flow"
        T["Tensor x"]
        S["ShardingConfig spec"]
        T --> SHARD["shard_input(x, data_sharding_axis)"]
        S --> SHARD
        SHARD --> M{Mesh available?}
        M -->|Yes| WSC["jax.make_array_from_process_local_data"]
        M -->|No| NOOP["Return x unchanged"]
        WSC --> NS["NamedSharding(mesh, PartitionSpec)"]
        NS --> SHARDED["Sharded Tensor"]
    end
```

Implementation details in [tunix/sft/sharding_utils.py:25-73]() handle checks for physical mesh availability, global array flags, and divisibility.

Sources: [tunix/sft/sharding_utils.py:25-73](), [tunix/models/llama3/model.py:190-197]()

---

## Model-Specific Configuration Examples

### Qwen2/Qwen3 Configuration

Qwen models support standard dense transformers (Qwen2) and Mixture-of-Experts (Qwen3):

```mermaid
graph TD
    subgraph "Qwen3 ModelConfig"
        QC["ModelConfig (Qwen3)"]
        QC --> DENSE["Standard Fields<br/>num_layers, embed_dim, hidden_dim"]
        QC --> MOE["MoE Fields<br/>num_experts, num_experts_per_tok"]
        QC --> SHARD["ShardingConfig<br/>with exp_weight_edf / exp_weight_efd"]
    end
    
    subgraph "Qwen2 ModelConfig"
        Q2C["ModelConfig (Qwen2)"]
        Q2C --> D2["Standard Fields<br/>q2p5_0p5b / deepseek_r1_distill"]
        Q2C --> QKV["use_tied_embedding, qkv_bias"]
    end
```

Sources: [tunix/models/qwen3/model.py:162-185](), [tunix/models/qwen2/model.py:95-155]()

### Llama3 Configuration

Llama3 models use a simpler configuration with weight tying for small models:

```mermaid
graph TD
    subgraph "Llama3.2 1B"
        L1B["ModelConfig.llama3p2_1b()"]
        L1B --> L1BP["num_layers=16<br/>embed_dim=2048<br/>num_heads=32<br/>num_kv_heads=8"]
        L1B --> L1BWT["weight_tying=True<br/>Shared input/output embeddings"]
    end
    
    subgraph "Llama3.1 8B"
        L8B["ModelConfig.llama3p1_8b()"]
        L8B --> L8BP["num_layers=32<br/>embed_dim=4096<br/>num_heads=32<br/>num_kv_heads=8"]
        L8B --> L8BWT["weight_tying=False<br/>Separate LM head"]
    end
```

Sources: [tunix/models/llama3/model.py:85-117](), [tunix/models/llama3/model.py:143-156]()

### Gemma Family Configuration

Gemma models feature local sliding-window attention and optional multimodal capabilities:

```mermaid
graph TD
    subgraph "Gemma3 Configuration"
        G3["ModelConfig (Gemma3)"]
        G3 --> ATT["Attention Config<br/>sliding_window_size<br/>local_base_frequency<br/>global_base_frequency"]
        G3 --> VIS["Vision Config<br/>vision_config: SigLIPConfig | None"]
        G3 --> PAR["Parameter Dtype<br/>param_dtype: jnp.bfloat16"]
    end
    
    subgraph "Gemma/Gemma2 Configuration"
        G2["ModelConfig (Gemma)"]
        G2 --> ATT2["Attention Types<br/>attention_types: Iterable[AttentionType]"]
        G2 --> NORM["Post-Norm Flags<br/>use_post_attn_norm, use_post_ffw_norm"]
        G2 --> CAP["Logit Softcapping<br/>attn_logits_soft_cap, final_logit_softcap"]
    end
```

Sources: [tunix/models/gemma3/model.py:103-128](), [tunix/models/gemma/model.py:91-110]()

---

## Remat Configuration

Remat (rematerialization/activation checkpointing) trades compute for memory by recomputing activations during backward pass instead of storing them.

### RematConfig Enumeration

```mermaid
graph LR
    subgraph "RematConfig Options"
        RC["RematConfig (Enum)"]
        RC --> NONE["NONE<br/>Store all activations"]
        RC --> BLOCK["BLOCK<br/>Remat entire attn block"]
        RC --> DECODER["DECODER<br/>Remat entire decoder layer"]
    end
```

Sources: [tunix/models/qwen3/model.py:86-90](), [tunix/models/qwen2/model.py:44-48](), [tunix/models/llama3/model.py:42-46]()

---

## Training vs Inference Sharding

The `is_sampling` parameter in `get_default_sharding()` controls whether the model is configured for training or inference:

```mermaid
graph TD
    subgraph "Training Sharding (is_sampling=False)"
        TRAIN["fsdp = 'fsdp', enable_sp = True"]
        TRAIN --> T1["act_btd = ('fsdp', sp, 'tp')"]
        TRAIN --> T2["emb_vd = ('tp', 'fsdp')"]
    end
    
    subgraph "Inference Sharding (is_sampling=True)"
        INFER["fsdp = None, sp = None"]
        INFER --> I1["act_btd = ('fsdp', None, None)"]
        INFER --> I2["emb_vd = ('tp', None)"]
    end
```

Sources: [tunix/models/qwen3/model.py:137-159](), [tunix/models/qwen2/model.py:70-92]()

---

# Page: Model Loading and AutoModel System

# Model Loading and AutoModel System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/cli/utils/model_test.py](tests/cli/utils/model_test.py)
- [tests/models/automodel_test.py](tests/models/automodel_test.py)
- [tests/models/dummy_model_creator_test.py](tests/models/dummy_model_creator_test.py)
- [tests/models/llama3/params_test.py](tests/models/llama3/params_test.py)
- [tests/models/naming_test.py](tests/models/naming_test.py)
- [tests/models/registry_test.py](tests/models/registry_test.py)
- [tests/models/safetensors_loader_test.py](tests/models/safetensors_loader_test.py)
- [tunix/cli/utils/model.py](tunix/cli/utils/model.py)
- [tunix/models/automodel.py](tunix/models/automodel.py)
- [tunix/models/dummy_model_creator.py](tunix/models/dummy_model_creator.py)
- [tunix/models/gemma3/params.py](tunix/models/gemma3/params.py)
- [tunix/models/llama3/params.py](tunix/models/llama3/params.py)
- [tunix/models/naming.py](tunix/models/naming.py)
- [tunix/models/qwen2/params.py](tunix/models/qwen2/params.py)
- [tunix/models/qwen3/params.py](tunix/models/qwen3/params.py)
- [tunix/models/registry.py](tunix/models/registry.py)
- [tunix/models/safetensors_loader.py](tunix/models/safetensors_loader.py)
- [tunix/models/safetensors_saver.py](tunix/models/safetensors_saver.py)
- [tunix/utils/env_utils.py](tunix/utils/env_utils.py)

</details>



## Purpose and Scope

This document details the **AutoModel factory system** and weight loading infrastructure in Tunix. The system provides a unified interface for dynamic model configuration, multi-source weight loading (HuggingFace, Kaggle, GCS, MaxText), optimized zero-copy safetensors parsing via memory-mapping (`mmap`), dummy model initialization for testing, and Parameter-Efficient Fine-Tuning (PEFT) integration with LoRA and QLoRA.

---

## Model Naming and Registry Conventions

Tunix implements a centralized naming and registration system to bridge external model identifiers (e.g., HuggingFace model IDs) with internal JAX/NNX model configurations.

### ModelNaming Dataclass

The `ModelNaming` dataclass (`tunix/models/naming.py`) parses and standardizes model strings into canonical components [tunix/models/naming.py:40-127]():

| Field | Description | Example |
|-------|-------------|---------|
| `model_id` | Unique string identifier or HuggingFace ID | `meta-llama/Llama-3.1-8B` |
| `model_name` | Lowercase normalized name | `llama-3.1-8b` |
| `model_family` | Standardized architecture family | `llama3p1` |
| `model_version` | Standardized version and variant string | `8b` |
| `model_config_category` | Python module directory/category | `llama3` |
| `model_config_id` | Target method name on `ModelConfig` | `llama3p1_8b` |

**Standardization Rules**:
- Hyphens in version strings are replaced with underscores (`2b-it` → `2b_it`).
- Dots in model versions are mapped to `'p'` (`3.1` → `3p1`, `0.5` → `0p5`).
- Prefixes like `google/` or `meta-llama/` are parsed to isolate the canonical model name.

### Model Catalog Registry

The `MODEL_CATALOG` in `tunix/models/registry.py` defines the canonical registry of supported models [tunix/models/registry.py:19-544](). Each entry instantiates a `ModelNaming` object mapping explicit `model_id` strings to their internal configuration categories and methods.

```mermaid
graph TB
    subgraph "Registry Space"
        Catalog["MODEL_CATALOG<br/>(tunix/models/registry.py)"]
        Naming["ModelNaming<br/>(tunix/models/naming.py)"]
    end
    
    subgraph "Resolution"
        GetId["get_model_config_id()"]
        GetCat["get_model_config_category()"]
    end
    
    Catalog --> Naming
    Naming --> GetId
    Naming --> GetCat
```

**Sources:** [tunix/models/naming.py:40-127](), [tunix/models/registry.py:19-544]()

---

## AutoModel Factory System

The `AutoModel` class (`tunix/models/automodel.py`) acts as the primary entrypoint for instantiating model architectures and weights uniformly [tunix/models/automodel.py:31-117]().

### Dynamic Configuration and Module Loading

`AutoModel` uses `call_model_config()` and `get_model_module()` to dynamically locate and invoke configuration builders without hardcoded imports [tunix/models/automodel.py:52-117]():

```mermaid
graph TB
    subgraph "Factory Entry"
        FromPretrained["AutoModel.from_pretrained()"]
    end
    
    subgraph "Dynamic Resolution"
        ModelNaming["ModelNaming()"]
        GetModule["get_model_module()"]
        CallConfig["call_model_config()"]
    end
    
    subgraph "Target Classes"
        ModFile["tunix.models.{category}.model"]
        ConfigObj["ModelConfig.{config_id}()"]
    end
    
    FromPretrained --> ModelNaming
    ModelNaming --> GetModule
    ModelNaming --> CallConfig
    GetModule --> ModFile
    CallConfig --> ConfigObj
```

**Sources:** [tunix/models/automodel.py:31-117]()

---

## Model Sources and Pipeline Loading

Tunix supports multiple external and internal model sources via the `ModelSource` enumeration [tunix/models/automodel.py:42-50]():

| Source Enum | Description | Loader Path |
|-------------|-------------|-------------|
| `ModelSource.HUGGINGFACE` | Downloads via HuggingFace Hub pipeline | `oss_utils.hf_pipeline()` |
| `ModelSource.KAGGLE` | Downloads via Kaggle Models pipeline | Requires NNX conversion |
| `ModelSource.GCS` | Direct file loading from Google Cloud Storage (`gs://`) | Direct path evaluation |
| `ModelSource.MAXTEXT` | Interoperability with MaxText checkpoints | `maxtext.model_creation_utils` |
| `ModelSource.INTERNAL` | Enterprise/internal repository storage | Internal pipelines |

**Sources:** [tunix/models/automodel.py:42-50](), [tests/models/automodel_test.py:136-179]()

---

## Safetensors Loader and Saver Subsystem

The `safetensors_loader` (`tunix/models/safetensors_loader.py`) parses PyTorch-compatible `.safetensors` weight files efficiently for JAX/NNX models.

### Zero-Copy Memory Mapping

For large checkpoint files, `load_safetensors_with_offsets()` opens files using `mmap` to inspect headers and extract tensor slices without loading the entire binary blob into heap memory [tunix/models/safetensors_loader.py:73-139]():

```mermaid
graph TB
    subgraph "File Parsing"
        OpenFile["open(filepath, 'rb')"]
        ReadHeader["Read Header Size & JSON"]
        MMap["mmap.mmap()"]
    end
    
    subgraph "Buffer View"
        NumPy["np.frombuffer(mm, dtype, count, offset)"]
        Metadata["Extract tensor_metadata offsets"]
    end
    
    OpenFile --> ReadHeader
    ReadHeader --> MMap
    MMap --> NumPy
    ReadHeader --> Metadata
```

### Concurrency and Thread Safety

When loading distributed weights across multiple threads or files, `load_and_create_model_orig()` uses thread locks (`threading.Lock`) to guard dictionary writes and detect duplicate key mappings [tunix/models/safetensors_loader.py:163-227]().

### Safetensors Saving and LoRA Merging

Conversely, `safetensors_saver` and family-specific parameter utilities (e.g., `save_lora_merged_model_as_safetensors` in `tunix/models/qwen3/params.py`) export trained NNX models—including merged LoRA weights—back into standard HuggingFace-compatible `.safetensors` files [tunix/models/qwen3/params.py:158-182]().

**Sources:** [tunix/models/safetensors_loader.py:73-227](), [tunix/models/qwen3/params.py:158-182]()

---

## Dummy Model Creation

For rapid unit testing, pipeline dry-runs, and sharding validation without downloading multi-gigabyte checkpoints, Tunix provides `dummy_model_creator.py` (`tunix/models/dummy_model_creator.py`). It initializes random or zero-filled NNX parameters conforming to the exact shape and dtype specifications of any registered model config [tests/models/dummy_model_creator_test.py]()].

**Sources:** [tunix/models/dummy_model_creator.py]()

---

## LoRA and QLoRA Integration

Parameter-Efficient Fine-Tuning (PEFT) is integrated via the `qwix` library (`qwix.LoraProvider` and `qwix.apply_lora_to_model`) orchestrated inside `tunix/cli/utils/model.py` [tunix/cli/utils/model.py:31-78]().

### LoRA Application Flow

```mermaid
graph TB
    subgraph "Model Instantiation"
        BaseModel["AutoModel.from_pretrained()"]
    end
    
    subgraph "PEFT Configuration"
        LoraConfig["lora_config:<br/>rank, alpha, tile_size, weight_qtype"]
        Provider["qwix.LoraProvider"]
    end
    
    subgraph "Transformation"
        DisableRemat["Temporarily disable remat"]
        ApplyLora["qwix.apply_lora_to_model()"]
        Reshard["reshard_model_to_mesh()"]
    end
    
    BaseModel --> ApplyLora
    LoraConfig --> Provider
    Provider --> ApplyLora
    ApplyLora --> DisableRemat
    DisableRemat --> Reshard
```

**Quantized LoRA (QLoRA)**: Adding `tile_size` and `weight_qtype` (e.g., `'int8'`) to `lora_config` automatically triggers quantized base-weight adaptation during `qwix` application [tunix/cli/utils/model.py:40-46]().

**Sources:** [tunix/cli/utils/model.py:31-78](), [tests/cli/utils/model_test.py:59-121]()

---

# Page: Text Generation and Inference

# Text Generation and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/grpo_demo_llama3_qwen2.py](scripts/grpo_demo_llama3_qwen2.py)
- [tests/generate/beam_search_test.py](tests/generate/beam_search_test.py)
- [tests/generate/sampler_test.py](tests/generate/sampler_test.py)
- [tests/generate/utils_test.py](tests/generate/utils_test.py)
- [tests/generate/vllm_sampler_test.py](tests/generate/vllm_sampler_test.py)
- [tunix/generate/base_sampler.py](tunix/generate/base_sampler.py)
- [tunix/generate/beam_search.py](tunix/generate/beam_search.py)
- [tunix/generate/mappings.py](tunix/generate/mappings.py)
- [tunix/generate/sampler.py](tunix/generate/sampler.py)
- [tunix/generate/utils.py](tunix/generate/utils.py)
- [tunix/generate/vllm_sampler.py](tunix/generate/vllm_sampler.py)
- [tunix/models/gemma/sampler.py](tunix/models/gemma/sampler.py)
- [tunix/models/gemma4/__init__.py](tunix/models/gemma4/__init__.py)
- [tunix/models/gemma4/mapping_vllm_jax.py](tunix/models/gemma4/mapping_vllm_jax.py)
- [tunix/rl/rollout/base_rollout.py](tunix/rl/rollout/base_rollout.py)
- [tunix/rl/rollout/vllm_rollout.py](tunix/rl/rollout/vllm_rollout.py)
- [tunix/tests/test_common.py](tunix/tests/test_common.py)

</details>



## Purpose and Scope

This section documents Tunix's text generation and inference system, which provides two complementary approaches for autoregressive language model generation: a JAX-native sampler with explicit KV cache management and high-performance inference backends like vLLM and SGLang-JAX. The system supports both standalone inference and integration with reinforcement learning training workflows (`RLCluster`) [scripts/grpo_demo_llama3_qwen2.py:52-52]().

As a parent page, this section provides a high-level overview of the generation stack. For detailed technical mechanics, implementation of autoregressive loops, specialized backends, rollout wrappers, and state synchronization, refer to the child sections:
- [JAX-Native Sampler](#3.1)
- [vLLM Integration for High-Performance Rollout](#3.2)
  - [SGLang-JAX Sampler Backend](#3.2.1)
- [Rollout Workers and Backend Abstraction](#3.3)
- [State Transfer and Weight Synchronization](#3.4)

For information on core transformer model architectures, see [Model Architectures](#2). For how generation integrates into reinforcement learning algorithms, see [Reinforcement Learning (RL)](#4.2).

## System Architecture

Tunix unifies different generation backends under the `BaseSampler` [tunix/generate/base_sampler.py:56-56]() and `BaseRollout` [tunix/rl/rollout/base_rollout.py:67-67]() abstractions, bridging user prompts to distributed generation workers and output buffers.

```mermaid
graph TB
    subgraph "Input Layer"
        Prompts["Input Prompts<br/>List[str]"]
        GenConfig["RolloutConfig<br/>tunix.common.configs"]
    end
    
    subgraph "Generation Backends"
        VanillaSampler["Sampler<br/>tunix.generate.sampler.Sampler"]
        VllmSampler["VllmSampler<br/>tunix.generate.vllm_sampler.VllmSampler"]
    end
    
    subgraph "Core Processing - Vanilla Path"
        JAXModel["nnx.Module<br/>Transformer forward pass"]
        KVCache["_init_cache<br/>Incremental cache updates"]
        AutoregressiveLoop["jax.lax.fori_loop<br/>Token-by-token generation"]
    end
    
    subgraph "Core Processing - vLLM Path"
        VLLMEngine["vLLM LLM<br/>TPU-optimized inference"]
        VLLMDriver["VLLMInProcessDriver<br/>tunix.generate.vllm_async_driver"]
    end
    
    subgraph "Shared Components"
        TokenizerAdapter["TokenizerAdapter<br/>tunix.generate.tokenizer_adapter"]
        AttentionMasks["compute_attention_masks<br/>tunix.generate.utils"]
        OutputProcessing["padded_fill_tokens_and_logits<br/>tunix.generate.utils"]
    end
    
    subgraph "Rollout Workers"
        VanillaRollout["VanillaRollout<br/>tunix.rl.rollout.vanilla_rollout"]
        VllmRollout["VllmRollout<br/>tunix.rl.rollout.vllm_rollout"]
        RolloutOutput["RolloutOutput<br/>tunix.rl.rollout.base_rollout"]
    end
    
    Prompts --> VanillaSampler
    Prompts --> VllmSampler
    GenConfig --> VanillaSampler
    GenConfig --> VllmSampler
    
    VanillaSampler --> JAXModel
    JAXModel --> KVCache
    KVCache --> AutoregressiveLoop
    
    VllmSampler --> VLLMEngine
    VLLMEngine --> VLLMDriver
    
    VanillaSampler --> TokenizerAdapter
    VllmSampler --> TokenizerAdapter
    TokenizerAdapter --> AttentionMasks
    AttentionMasks --> OutputProcessing
    
    AutoregressiveLoop --> OutputProcessing
    VLLMDriver --> OutputProcessing
    
    OutputProcessing --> RolloutOutput
    
    VanillaSampler -.-> VanillaRollout
    VllmSampler -.-> VllmRollout
    VanillaRollout --> RolloutOutput
    VllmRollout --> RolloutOutput
```

**Sources:** [tunix/generate/vllm_sampler.py:116-165](), [tunix/generate/sampler.py:202-208](), [tunix/rl/rollout/vllm_rollout.py:27-122](), [tunix/rl/rollout/base_rollout.py:36-65]()

---

## Sub-Topics and Child Pages

### 3.1 JAX-Native Sampler

The JAX-native path implements full autoregressive generation directly using `nnx.Module` definitions. It provides explicit control over KV cache tensors, attention mask construction via `compute_attention_masks` [tunix/generate/utils.py:34-58](), and sampling strategies such as greedy decoding (`sample_best`), nucleus sampling (`sample_top_p`), and beam search (`beam_search.py`).

For details on configuration dataclasses, caching mechanisms, tokenization adapters, and compilation pipelines, see the child page [JAX-Native Sampler](#3.1).

**Sources:** [tunix/generate/sampler.py:109-208](), [tunix/generate/utils.py:34-84]()

---

### 3.2 vLLM Integration for High-Performance Rollout

To maximize generation throughput during reinforcement learning training, Tunix integrates with vLLM via `VllmSampler` [tunix/generate/vllm_sampler.py:116-185]() and `VllmConfig` [tunix/generate/vllm_sampler.py:46-114](). It manages TPU HBM memory utilization, prefix caching, batch/server operational modes, and asynchronous request scheduling.

For details on engine arguments, asynchronous drivers (`VLLMInProcessDriver`), and TPU-optimized batching, see [vLLM Integration for High-Performance Rollout](#3.2).

**Sources:** [tunix/generate/vllm_sampler.py:46-185](), [tests/generate/vllm_sampler_test.py:157-190]()

#### 3.2.1 SGLang-JAX Sampler Backend

In addition to vLLM, Tunix supports alternative high-performance inference backends like SGLang (`sglang_jax`) for rollout acceleration, featuring custom model key mappings and low-overhead tensor manipulation.

For details, see [SGLang-JAX Sampler Backend](#3.2.1) under [vLLM Integration for High-Performance Rollout](#3.2).

**Sources:** [scripts/grpo_demo_llama3_qwen2.py:161-167]()

---

### 3.3 Rollout Workers and Backend Abstraction

Reinforcement learning pipelines abstract generation workers behind the `BaseRollout` interface [tunix/rl/rollout/base_rollout.py:67-109](). Concrete implementations like `VanillaRollout` and `VllmRollout` [tunix/rl/rollout/vllm_rollout.py:27-28]() handle tokenization, generation parameters via `RolloutConfig`, per-token log-probability extraction (`get_per_token_logps`), and parameter updates (`update_params`) from trainer meshes.

For implementation details of rollout workers, evaluation queues, and RL pipeline integration, see [Rollout Workers and Backend Abstraction](#3.3).

**Sources:** [tunix/rl/rollout/base_rollout.py:36-109](), [tunix/rl/rollout/vllm_rollout.py:27-148]()

---

### 3.4 State Transfer and Weight Synchronization

As training loops update actor parameters, inference backends and rollout samplers must periodically synchronize their weights. Tunix provides mapping utilities (`MappingConfig`) and resharding mechanisms to translate between JAX trainer representations and HuggingFace/vLLM/SGLang parameter formats, handling transposition and shard layouts.

For details on parameter transfer utilities, resharding chunk sizes, and buffer management, see [State Transfer and Weight Synchronization](#3.4).

**Sources:** [tunix/generate/mappings.py](), [tunix/generate/vllm_sampler.py:75-77](), [tunix/rl/reshard.py]()

---

# Page: JAX-Native Sampler

# JAX-Native Sampler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/deepswe/deepswe_data.py](examples/deepswe/deepswe_data.py)
- [tests/generate/beam_search_test.py](tests/generate/beam_search_test.py)
- [tests/generate/sampler_test.py](tests/generate/sampler_test.py)
- [tests/generate/tokenizer_adapter_test.py](tests/generate/tokenizer_adapter_test.py)
- [tunix/generate/beam_search.py](tunix/generate/beam_search.py)
- [tunix/generate/sampler.py](tunix/generate/sampler.py)
- [tunix/generate/tokenizer_adapter.py](tunix/generate/tokenizer_adapter.py)
- [tunix/models/gemma/sampler.py](tunix/models/gemma/sampler.py)
- [tunix/tests/test_common.py](tunix/tests/test_common.py)

</details>



The JAX-Native Sampler provides pure JAX/Flax text generation for transformer models in Tunix. It implements autoregressive token generation with support for multiple sampling strategies (greedy, top-p, top-k, beam search), KV cache management, and efficient prefill/decode phases. This sampler is primarily used during training, development, and small-scale inference scenarios where vLLM integration overhead is unnecessary.

For production-scale inference with TPU optimization, see [vLLM Integration for High-Performance Rollout](#3.2). For the broader generation system architecture, see [Text Generation and Inference](#3).

---

## System Architecture

The native sampler operates as a stateful wrapper around transformer models, managing the complete generation lifecycle from tokenization through decoding. It separates model structure (`nnx.GraphDef`) from mutable state (`nnx.State`) to enable efficient JIT compilation and state updates.

Title: Natural Language to Code Entity Space: Sampler Architecture
```mermaid
graph TB
    User[""User Code""]
    SamplerCall[""Sampler.__call__()<br/>tunix/generate/sampler.py:632-806""]
    
    subgraph "Initialization Phase"
        Tokenize[""tokenize()<br/>tunix/generate/sampler.py:398-405""]
        InitState[""init_sample_state()<br/>tunix/generate/sampler.py:305-396""]
        InitCache[""init_cache()<br/>Model method""]
    end
    
    subgraph "Generation Phases"
        Prefill[""_prefill_fn()<br/>JIT compiled<br/>tunix/generate/sampler.py:478-567""]
        DecodeLoop[""_decode_fn()<br/>JIT compiled<br/>tunix/generate/sampler.py:569-584""]
        SampleStep[""_sample_step()<br/>tunix/generate/sampler.py:586-630""]
    end
    
    subgraph "Sampling Logic"
        Sample[""_sample()<br/>tunix/generate/sampler.py:407-476""]
        Greedy[""sample_best()<br/>tunix/generate/sampler.py:155-165""]
        TopP[""sample_top_p()<br/>tunix/generate/sampler.py:109-152""]
        BeamSearch[""beam_search_lib<br/>tunix/generate/beam_search.py""]
    end
    
    subgraph "State Management"
        SamplingState[""_SamplingState<br/>flax.struct.dataclass<br/>tunix/generate/sampler.py:53-107""]
        TransformerState[""transformer_state<br/>nnx.State property<br/>tunix/generate/sampler.py:208-299""]
        Cache[""KV Cache<br/>dict[str, LayerCache]<br/>tunix/generate/sampler.py:49-50""]
    end
    
    subgraph "Model Integration"
        GraphDef[""_transformer_graphdef<br/>nnx.GraphDef<br/>tunix/generate/sampler.py:189""]
        Transformer[""transformer<br/>nnx.Module<br/>tunix/generate/sampler.py:202-205""]
        TokenizerAdapter[""TokenizerAdapter<br/>tunix/generate/tokenizer_adapter.py:34-147""]
    end
    
    User --> SamplerCall
    SamplerCall --> Tokenize
    Tokenize --> TokenizerAdapter
    SamplerCall --> InitState
    InitState --> InitCache
    InitState --> SamplingState
    
    SamplerCall --> Prefill
    Prefill --> Transformer
    Prefill --> Sample
    
    SamplerCall --> DecodeLoop
    DecodeLoop --> SampleStep
    SampleStep --> Transformer
    SampleStep --> Sample
    
    Sample --> Greedy
    Sample --> TopP
    Sample --> BeamSearch
    
    Transformer --> GraphDef
    Transformer --> TransformerState
    
    SamplingState --> Cache
```
Sources: [tunix/generate/sampler.py:1-806](), [tunix/generate/beam_search.py:1-276]()

---

## Core Components

### Sampler Class

The `Sampler` class is the main interface for text generation. It wraps a transformer model and manages the complete generation process.

**Key Responsibilities:**
- Separates model structure (`_transformer_graphdef`) from parameters (`_transformer_state`) for efficient JIT compilation
- Maintains compiled functions (`_compiled_prefill_fn`, `_compiled_decode_fn`) to avoid recompilation
- Provides state update mechanisms supporting both full parameter updates and LoRA adapter updates
- Integrates with `TokenizerAdapter` for flexible tokenization backends

**Initialization:**

```python
class Sampler(base_sampler.BaseSampler):
  def __init__(
      self,
      transformer: nnx.Module,
      tokenizer: Any,
      cache_config: CacheConfig,
  ):
```

The constructor splits the transformer into `nnx.GraphDef` (static structure) and `nnx.State` (mutable parameters), preventing the entire model structure from being treated as a static argument during JIT compilation.

Sources: [tunix/generate/sampler.py:171-200]()

---

### _SamplingState Dataclass

The `_SamplingState` is an immutable `flax.struct.dataclass` that tracks all generation state across decoding steps. It is the primary state object passed through the generation loop.

| Field | Type | Shape | Description |
|-------|------|-------|-------------|
| `decoding_step` | `jnp.int32` | scalar | Current position in generation |
| `token_buffer` | `jnp.ndarray` | `[B, L]` | Fixed-size buffer accumulating generated tokens |
| `positions` | `jnp.ndarray` | `[B, L]` | Position indices ignoring pad tokens |
| `cache` | `dict[str, LayerCache]` | - | KV cache per transformer layer |
| `done` | `jnp.ndarray` | `[B]` | Boolean array marking completed sequences |
| `total_sampling_steps` | `int` | scalar | Maximum generation length |
| `logits_buffer` | `jnp.ndarray \| None` | `[B, L, V]` | Optional buffer for storing per-step logits |
| `forbidden_token_ids` | `tuple[int, ...] \| None` | - | Tokens to mask with `-inf` logit |
| `seed` | `jax.Array` | - | Random seed for stochastic sampling |
| `sampling_mode` | `str` | - | One of: `"greedy"`, `"top_p"`, `"beam_search"` |
| `temperature` | `float` | - | Temperature for probabilistic sampling |
| `sampling_parameters` | `dict` | - | Mode-specific parameters (e.g., `top_p`, `beam_size`) |
| `beam_search_sampling_state` | `_BeamSearchSamplingState \| None` | - | Additional state for beam search |

Sources: [tunix/generate/sampler.py:53-107]()

---

### CacheConfig

The `CacheConfig` dataclass specifies the dimensions of the KV cache that the sampler initializes.

```python
@dataclasses.dataclass(frozen=True)
class CacheConfig:
  cache_size: int       # Maximum sequence length
  num_layers: int       # Number of transformer layers
  num_kv_heads: int     # Number of key-value attention heads
  head_dim: int         # Dimension per attention head
```

**Cache Structure:**

The cache is a nested dictionary: `dict[str, dict[str, jaxtyping.Array]]` where:
- Outer key: `f"layer_{i}"` for layer index `i`
- Inner keys: `"k"`, `"v"`, `"end_index"` for keys, values, and current cache position
- Arrays shape: `[batch_size, cache_size, num_kv_heads, head_dim]`

Sources: [tunix/generate/sampler.py:47-51](), [tunix/generate/sampler.py:168-199]()

---

## Generation Phases

The sampler divides generation into two distinct phases: **prefill** (processing the full prompt in parallel) and **decode** (autoregressive token-by-token generation).

Title: Natural Language to Code Entity Space: Generation Pipeline
```mermaid
graph LR
    subgraph "Prefill Phase"
        P1[""Input Prompt<br/>[B, prompt_len]""]
        P2[""Causal Attention Mask<br/>utils.make_causal_attn_mask()""]
        P3[""Transformer Forward<br/>All tokens in parallel""]
        P4[""Populate KV Cache<br/>[B, cache_size, ...]""]
        P5[""Sample First Token<br/>_sample()""]
    end
    
    subgraph "Decode Loop"
        D1[""Current Token<br/>[B, 1]""]
        D2[""Decode Attention Mask<br/>utils.compute_attention_masks()""]
        D3[""Transformer Forward<br/>Single token""]
        D4[""Update KV Cache<br/>Append to cache""]
        D5[""Sample Next Token<br/>_sample()""]
        D6{""Done?<br/>EOS or max_len""}
    end
    
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> D1
    
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> D5
    D5 --> D6
    D6 -->|No| D1
    D6 -->|Yes| Output[""Generated Tokens""]
```
Sources: [tunix/generate/sampler.py:478-584](), [tunix/generate/utils.py]()

---

### Prefill Phase

The `_prefill_fn` processes the entire input prompt in a single forward pass, populating the KV cache and generating the first output token.

**Key Operations:**
1. Extract prompt tokens using `jax.lax.dynamic_slice` to handle variable-length prompts padded to `num_input_tokens`
2. Build causal attention mask via `utils.make_causal_attn_mask()`
3. Run transformer forward pass with shape `[B, num_input_tokens]`
4. Initialize beam search state if `sampling_mode == "beam_search"`
5. Sample first token using `_sample()` method

Sources: [tunix/generate/sampler.py:478-567]()

---

### Decode Loop

The `_decode_fn` implements the autoregressive decoding loop using `jax.lax.while_loop` for efficient compilation.

```python
def _decode_fn(self, params: statelib.State, sampling_state: _SamplingState):
  def sample_with_params(sampler_state: _SamplingState):
    return self._sample_step(params, sampler_state)
  
  def cond_fn(sampler_state: _SamplingState):
    return (
        sampler_state.decoding_step < sampler_state.total_sampling_steps
    ) & jnp.any(jnp.logical_not(sampler_state.done))
  
  return jax.lax.while_loop(cond_fn, sample_with_params, sampling_state)
```

Sources: [tunix/generate/sampler.py:569-584]()

---

## Sampling Strategies

The sampler supports three primary sampling strategies, selected automatically based on input parameters to `__call__()`.

Title: Sampling Mode Execution Paths
```mermaid
graph TB
    SampleCall[""_sample()<br/>tunix/generate/sampler.py:407-476""]
    ModeCheck{""sampling_mode?""}
    
    Greedy[""Greedy Sampling<br/>sample_best()<br/>tunix/generate/sampler.py:155-165""]
    GreedyLogic[""argmax(logits[:, -1])""]
    
    TopP[""Top-P Sampling<br/>sample_top_p()<br/>tunix/generate/sampler.py:109-152""]
    TopPLogic[""1. Temperature scaling<br/>2. Softmax to probs<br/>3. Top-k filtering<br/>4. Cumulative sum & mask""]
    
    Beam[""Beam Search<br/>beam_search_lib.beam_search_step<br/>tunix/generate/beam_search.py:89-187""]
    BeamLogic[""1. Expand candidates<br/>2. Score sequences<br/>3. Select top beams<br/>4. Reorder cache/buffer""]
    
    ForbiddenMask[""Mask Forbidden Tokens<br/>logits[forbidden] = -inf""]
    UpdateState[""Update _SamplingState<br/>token_buffer, done, cache""]
    
    SampleCall --> ForbiddenMask
    ForbiddenMask --> ModeCheck
    
    ModeCheck -->|greedy| Greedy
    ModeCheck -->|top_p| TopP
    ModeCheck -->|beam_search| Beam
    
    Greedy --> GreedyLogic
    TopP --> TopPLogic
    Beam --> BeamLogic
    
    GreedyLogic --> UpdateState
    TopPLogic --> UpdateState
    BeamLogic --> UpdateState
```
Sources: [tunix/generate/sampler.py:109-165](), [tunix/generate/sampler.py:407-476](), [tunix/generate/beam_search.py:89-187]()

---

### Greedy Sampling

Deterministic sampling that selects the highest-probability token at each step via `sample_best()` [tunix/generate/sampler.py:155-165]().

Sources: [tunix/generate/sampler.py:155-165]()

---

### Top-P Nucleus Sampling

Stochastic sampling that selects from the smallest set of tokens whose cumulative probability exceeds threshold `p` via `sample_top_p()` [tunix/generate/sampler.py:109-152]().

Sources: [tunix/generate/sampler.py:109-152]()

---

### Beam Search

Maintains multiple candidate sequences (beams) and explores the most promising paths through the token space using `beam_search_lib` [tunix/generate/beam_search.py:1-276]().

Sources: [tunix/generate/beam_search.py:1-276](), [tests/generate/beam_search_test.py:1-185]()

---

## State Management

The sampler provides flexible state management supporting both full parameter replacement and LoRA adapter updates [tunix/generate/sampler.py:208-299]().

Sources: [tunix/generate/sampler.py:208-299](), [tests/generate/sampler_test.py:257-332]()

---

## KV Cache Management

The KV cache stores key and value tensors from previous tokens, enabling efficient autoregressive generation without recomputing attention.

```python
def _init_cache(
    n_layers: int,
    cache_size: int,
    batch_size: int,
    num_kv_heads: int,
    head_dim: int,
    dtype: jnp.dtype,
) -> Cache:
```

Sources: [tunix/generate/sampler.py:168-199](), [tunix/generate/sampler.py:338-356]()

---

## Integration Points

### Tokenizer Integration

The sampler uses `TokenizerAdapter` [tunix/generate/tokenizer_adapter.py:34-147]() to support multiple tokenizer backends transparently (SentencePiece, HuggingFace, custom).

Sources: [tunix/generate/tokenizer_adapter.py:34-147](), [tunix/generate/sampler.py:187]()

---

### Model Integration

The sampler expects transformer models to implement standard call interfaces taking tokens, positions, cache, and attention masks, returning logits and updated caches.

Sources: [tunix/generate/sampler.py:504-510]()

---

## Performance Considerations

- **JIT Compilation Strategy:** Splitting `GraphDef` from `State` [tunix/generate/sampler.py:189-199]() avoids recompilation on parameter updates.
- **Prompt Padding Strategy:** Left-padding prompts ensures correct causal alignment.
- **Cache Size Validation:** Ensures `total_sampling_steps <= cache_size` [tunix/generate/sampler.py:713-717]().

Sources: [tunix/generate/sampler.py:189-199](), [tunix/generate/sampler.py:713-717]()

---

## Testing and Validation

Extensively tested via unit tests covering basic sampling, beam search, padded output, and state updates.

Sources: [tests/generate/sampler_test.py:1-220](), [tests/generate/beam_search_test.py:1-185]()

---

# Page: vLLM Integration for High-Performance Rollout

# vLLM Integration for High-Performance Rollout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/grpo_demo_llama3_qwen2.py](scripts/grpo_demo_llama3_qwen2.py)
- [tests/experimental/queue_manager/trajectory_queue_manager_test.py](tests/experimental/queue_manager/trajectory_queue_manager_test.py)
- [tests/generate/utils_test.py](tests/generate/utils_test.py)
- [tests/generate/vllm_driver_test.py](tests/generate/vllm_driver_test.py)
- [tests/generate/vllm_sampler_test.py](tests/generate/vllm_sampler_test.py)
- [tests/rl/agentic/pipeline/rollout_orchestrator_test.py](tests/rl/agentic/pipeline/rollout_orchestrator_test.py)
- [tests/rl/agentic/queue_manager/group_queue_manager_test.py](tests/rl/agentic/queue_manager/group_queue_manager_test.py)
- [tunix/experimental/queue_manager/trajectory_queue_manager.py](tunix/experimental/queue_manager/trajectory_queue_manager.py)
- [tunix/generate/base_sampler.py](tunix/generate/base_sampler.py)
- [tunix/generate/mappings.py](tunix/generate/mappings.py)
- [tunix/generate/utils.py](tunix/generate/utils.py)
- [tunix/generate/vllm_async_driver.py](tunix/generate/vllm_async_driver.py)
- [tunix/generate/vllm_sampler.py](tunix/generate/vllm_sampler.py)
- [tunix/models/gemma4/__init__.py](tunix/models/gemma4/__init__.py)
- [tunix/models/gemma4/mapping_vllm_jax.py](tunix/models/gemma4/mapping_vllm_jax.py)
- [tunix/rl/agentic/pipeline/rollout_orchestrator.py](tunix/rl/agentic/pipeline/rollout_orchestrator.py)
- [tunix/rl/agentic/queue_manager/group_queue_manager.py](tunix/rl/agentic/queue_manager/group_queue_manager.py)
- [tunix/rl/rollout/base_rollout.py](tunix/rl/rollout/base_rollout.py)
- [tunix/rl/rollout/vllm_rollout.py](tunix/rl/rollout/vllm_rollout.py)

</details>



## Purpose and Scope

This page documents `VllmSampler`, Tunix's integration with vLLM for high-performance text generation on TPU [tunix/generate/vllm_sampler.py:15-124](). vLLM is an optimized inference engine that provides significantly higher throughput compared to the vanilla JAX sampler [tunix/generate/sampler.py](), making it essential for reinforcement learning (RL) training workflows where generation speed is critical.

This parent page provides a high-level overview of the vLLM rollout infrastructure. For alternative rollout backends like SGLang-JAX, see [SGLang-JAX Sampler Backend](#3.2.1).

This page covers:
- **`VllmSampler` & `VllmConfig`**: Core API wrapping the vLLM engine and its configuration dataclass [tunix/generate/vllm_sampler.py:46-120]()
- **Operating Modes**: Batch inference vs asynchronous server mode using `VLLMInProcessDriver` [tunix/generate/vllm_async_driver.py]()
- **TPU-Optimized Rollout**: `VllmRollout` adapter implementing the `BaseRollout` interface for RL training [tunix/rl/rollout/vllm_rollout.py:27-148]()
- **Weight Synchronization**: Transferring Tunix model states via `MappingConfig` [tunix/generate/mappings.py]()

Sources: [tunix/generate/vllm_sampler.py:15-124](), [tunix/rl/rollout/vllm_rollout.py:27-148]()

---

## Architecture Overview and Core Components

The vLLM integration consists of configuration classes, sampler abstractions, and RL rollout wrappers that interface directly with the underlying vLLM TPU inference engine.

```mermaid
graph TB
    subgraph "Code Entity Space: Tunix Models"
        TunixModel["nnx.Module<br/>tunix/models"]
        TunixState["nnx.state(model)<br/>JAX PyTree"]
    end
    
    subgraph "Code Entity Space: Sampler & Config"
        VllmSampler["VllmSampler<br/>tunix/generate/vllm_sampler.py:116"]
        VllmConfig["VllmConfig<br/>tunix/generate/vllm_sampler.py:46"]
        MappingConfig["MappingConfig<br/>tunix/generate/mappings.py"]
    end
    
    subgraph "Code Entity Space: vLLM Backend"
        LLM["vllm.LLM<br/>batch mode"]
        VllmDriver["VLLMInProcessDriver<br/>tunix/generate/vllm_async_driver.py"]
        ModelRunner["model_runner.state<br/>vLLM engine"]
    end
    
    subgraph "Code Entity Space: RL Rollout"
        VllmRollout["VllmRollout<br/>tunix/rl/rollout/vllm_rollout.py:27"]
        BaseRollout["BaseRollout<br/>tunix/rl/rollout/base_rollout.py:67"]
    end
    
    TunixModel -->|"nnx.state()"| TunixState
    TunixState -->|"load_checkpoint()"| VllmSampler
    
    VllmConfig --> VllmSampler
    MappingConfig --> VllmSampler
    
    VllmSampler -->|"server_mode=True"| VllmDriver
    VllmSampler -->|"server_mode=False"| LLM
    
    VllmDriver --> ModelRunner
    LLM --> ModelRunner
    
    VllmRollout -->|"wraps"| VllmSampler
    VllmRollout -.->|"implements"| BaseRollout
```
*Diagram: vLLM Integration Architecture bridging Natural Language concepts to `tunix` code entities.*

The core execution flow proceeds as follows:
1. Model weights are held by the Tunix `nnx.Module` and extracted via `nnx.state(model)` [tunix/rl/rollout/vllm_rollout.py:88]().
2. `VllmSampler` initializes either a synchronous `vllm.LLM` instance or an asynchronous `VLLMInProcessDriver` [tunix/generate/vllm_sampler.py:160-164]().
3. Weights are synchronized into vLLM's internal model execution state using `MappingConfig` definitions [tunix/generate/vllm_sampler.py:166-168]().
4. `VllmRollout` exposes these capabilities to the RL training pipeline by implementing `BaseRollout` [tunix/rl/rollout/vllm_rollout.py:27]().

Sources: [tunix/generate/vllm_sampler.py:46-168](), [tunix/rl/rollout/vllm_rollout.py:27-89]()

---

## Operating Modes and the Async Driver

`VllmSampler` supports two primary execution configurations managed by `VllmConfig.server_mode` [tunix/generate/vllm_sampler.py:51]():

1. **Batch Mode (`server_mode=False`)**: Instantiates `vllm.LLM` directly [tunix/generate/vllm_sampler.py:164](). Requests are executed in a synchronous, blocking batch generation call [tunix/generate/vllm_sampler.py:412](). This mode is ideal for offline evaluation and straightforward inference scripts.
2. **Server Mode (`server_mode=True`)**: Instantiates `VLLMInProcessDriver` [tunix/generate/vllm_sampler.py:161]() which coordinates background asynchronous request scheduling. Prompts are submitted asynchronously, returning `Future` objects that unblock as completions finish [tunix/generate/vllm_sampler.py:332-341](). This enables high-concurrency rollout collection during RL training.

Sources: [tunix/generate/vllm_sampler.py:51-53](), [tunix/generate/vllm_sampler.py:160-164](), [tunix/generate/vllm_sampler.py:327-347]()

---

## TPU-Optimized Rollout and RL Integration

For reinforcement learning pipelines (such as GRPO and PPO), `VllmRollout` wraps `VllmSampler` to conform to the `BaseRollout` abstract base class [tunix/rl/rollout/vllm_rollout.py:27](). 

`VllmRollout` handles:
- **Prompt Generation**: Translates high-level prompt strings into vLLM-compatible requests via `generate()` [tunix/rl/rollout/vllm_rollout.py:95]().
- **Log Probability Extraction**: Retrieves per-token log probabilities using `get_per_token_logps()` for policy loss calculations [tunix/rl/rollout/vllm_rollout.py:124]().
- **Parameter Updates**: Synchronizes weights between the trainer network and the rollout inference engine via `update_params()` [tunix/rl/rollout/vllm_rollout.py:134]().

Sources: [tunix/rl/rollout/vllm_rollout.py:27-148]()

---

## Alternative Backends and Child Pages

While vLLM provides high-throughput rollout execution, Tunix also supports alternative sampling engines designed for JAX environments. 

- For details on the alternative sglang-based rollout backend, model key mappings, and LoRA handling, see [SGLang-JAX Sampler Backend](#3.2.1).

Sources: [scripts/grpo_demo_llama3_qwen2.py:161-167]()

---

# Page: SGLang-JAX Sampler Backend

# SGLang-JAX Sampler Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/generate/sglang_jax_lora_test.py](tests/generate/sglang_jax_lora_test.py)
- [tests/generate/sglang_jax_sampler_test.py](tests/generate/sglang_jax_sampler_test.py)
- [tunix/generate/sglang_jax_sampler.py](tunix/generate/sglang_jax_sampler.py)
- [tunix/models/llama3/mapping_sglang_jax.py](tunix/models/llama3/mapping_sglang_jax.py)
- [tunix/models/qwen2/mapping_sglang_jax.py](tunix/models/qwen2/mapping_sglang_jax.py)
- [tunix/rl/rollout/sglang_jax_rollout.py](tunix/rl/rollout/sglang_jax_rollout.py)

</details>



## Purpose and Scope
This page documents the `sglang_jax` sampler and rollout backend in Tunix. The `SglangJaxSampler` and `SglangJaxRollout` classes integrate the high-performance `sgl_jax` engine (`sgl_jax.srt.entrypoints.engine.Engine`) into JAX-native NNX model training and reinforcement learning workflows. This backend provides optimized KV cache allocation, chunked prefill, paged attention, and static LoRA support for distributed TPU execution.

Sources: `tunix/generate/sglang_jax_sampler.py:15-122()`, `tunix/rl/rollout/sglang_jax_rollout.py:28-72()`

---

## Core Components and Architecture

The SGLang-JAX integration consists of several core classes bridging Tunix RL loops with the `sgl_jax` engine:

*   `SglangJaxConfig`: A dataclass containing configuration options such as mesh topology, mapping configurations, memory fraction (`mem_fraction_static`), LoRA settings, and padding specifications [tunix/generate/sglang_jax_sampler.py:59-92()].
*   `SglangJaxSampler`: Subclass of `base_sampler.BaseSampler` that wraps an NNX transformer model and tokenizer, initializing the `Engine` and handling in-memory weight synchronization via `update_params()` [tunix/generate/sglang_jax_sampler.py:93-176()].
*   `SglangJaxRollout`: Subclass of `base_rollout.BaseRollout` used in RL pipelines to run prompt generation and compute token log-probabilities [tunix/rl/rollout/sglang_jax_rollout.py:28-133()].

```mermaid
graph TD
    SR["SglangJaxRollout"] --> SS["SglangJaxSampler"]
    SS --> ENG["Engine"]
    SS --> MC["MappingConfig"]
    SS --> TA["TokenizerAdapter"]
    SS --> MR["_model_runner"]
```
*Figure 1: Component hierarchy bridging high-level rollout abstractions to underlying `sgl_jax` engine primitives.*

Sources: `tunix/generate/sglang_jax_sampler.py:59-176()`, `tunix/rl/rollout/sglang_jax_rollout.py:28-133()`

---

## Model Key Mappings and Tensor Transpositions

To synchronize weights between the Tunix trainer model and the SGLang-JAX execution runtime, tensor name mappings and transposition rules are defined per model architecture (e.g., Llama3 and Qwen2). These mappings translate Tunix internal parameter paths to HuggingFace / SGLang-JAX paths along with tensor sharding specifications over the JAX mesh (`SGLANG_JAX_TP_AXIS_NAME`).

### Key Mapping Example (Llama3 & Qwen2)
| Tunix Source Path | SGLang-JAX Target Path | Sharding Spec |
| :--- | :--- | :--- |
| `lm_head.w` | `lm_head.embedding` | `(None, SGLANG_JAX_TP_AXIS_NAME)` |
| `embedder.input_embedding` | `model.embed_tokens.embedding` | `(SGLANG_JAX_TP_AXIS_NAME, None)` |
| `layers.*.attn.q_proj.w` | `model.layers.*.self_attn.q_proj.weight` | `(None, SGLANG_JAX_TP_AXIS_NAME, None)` |
| `layers.*.mlp.gate_proj.kernel` | `model.layers.*.mlp.gate_proj.weight` | `(None, SGLANG_JAX_TP_AXIS_NAME)` |

Sources: `tunix/models/llama3/mapping_sglang_jax.py:14-58()`, `tunix/models/qwen2/mapping_sglang_jax.py:14-70()`

---

## LoRA Support and Dynamic Weight Updates

SGLang-JAX supports static LoRA adapters via `update_hf_key_mappings_with_lora` and specialized buffer mappings (`A_buffer`, `B_buffer`). When `enable_static_lora` is enabled, target module paths are dynamically rewritten to insert `.base_layer.` where applicable, and LoRA rank/scaling buffers are synchronized.

```python
# Example of key transformation when static LoRA is enabled
# 'model.layers.*.mlp.gate_proj.weight' -> 'model.layers.*.mlp.gate_proj.base_layer.weight'
```

### LoRA Key Mappings
*   `layers.*.mlp.gate_proj.kernel_lora_a` $\rightarrow$ `model.layers.*.mlp.gate_proj.A_buffer` [tunix/models/llama3/mapping_sglang_jax.py:64-67()]
*   `layers.*.mlp.gate_proj.kernel_lora_b` $\rightarrow$ `model.layers.*.mlp.gate_proj.B_buffer` [tunix/models/llama3/mapping_sglang_jax.py:68-71()]
*   `layers.*.attn.q_proj.w_lora_a` $\rightarrow$ `model.layers.*.self_attn.q_proj.A_buffer` [tunix/models/llama3/mapping_sglang_jax.py:88-91()]
*   `layers.*.attn.q_proj.w_lora_b` $\rightarrow$ `model.layers.*.self_attn.q_proj.B_buffer` [tunix/models/llama3/mapping_sglang_jax.py:92-95()]

Sources: `tunix/generate/sglang_jax_sampler.py:37-56()`, `tunix/models/llama3/mapping_sglang_jax.py:61-120()`

---

## Weight Synchronization Dataflow

Weight synchronization from the training loop to the SGLang-JAX inference sampler occurs in-memory via `SglangJaxSampler.update_params()`.

```mermaid
graph TD
    TS["updated_weights"] --> US["SglangJaxSampler.update_params"]
    US --> TSM["utils.transfer_state_with_mappings"]
    TSM --> RSP["reshard.reshard_pytree"]
    RSP --> MRL["_model_runner.model_state_leaves"]
```
*Figure 2: Dataflow diagram for in-memory weight synchronization between trainer weights and SGLang-JAX sampler states.*

Sources: `tunix/generate/sglang_jax_sampler.py:143-169()`, `tunix/rl/rollout/sglang_jax_rollout.py:115-121()`

---

## Testing and Verification

The SGLang-JAX backend is validated through dedicated test suites covering generation fidelity, parameter mapping correctness, and dynamic LoRA weight transfer:

*   `tests/generate/sglang_jax_sampler_test.py`: Validates model loading, sampling outputs against vanilla samplers, and embedding weight equality [tests/generate/sglang_jax_sampler_test.py:35-176()].
*   `tests/generate/sglang_jax_lora_test.py`: Verifies `update_params()` for LoRA buffers, confirming correct transposition and tensor value propagation into `sampler.transformer_state` [tests/generate/sglang_jax_lora_test.py:40-201()].

Sources: `tests/generate/sglang_jax_sampler_test.py:35-176()`, `tests/generate/sglang_jax_lora_test.py:40-201()`

---

# Page: Rollout Workers and Backend Abstraction

# Rollout Workers and Backend Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/grpo_demo_llama3_qwen2.py](scripts/grpo_demo_llama3_qwen2.py)
- [tests/generate/utils_test.py](tests/generate/utils_test.py)
- [tests/generate/vllm_sampler_test.py](tests/generate/vllm_sampler_test.py)
- [tests/rl/common_test.py](tests/rl/common_test.py)
- [tunix/generate/base_sampler.py](tunix/generate/base_sampler.py)
- [tunix/generate/mappings.py](tunix/generate/mappings.py)
- [tunix/generate/utils.py](tunix/generate/utils.py)
- [tunix/generate/vllm_sampler.py](tunix/generate/vllm_sampler.py)
- [tunix/models/gemma4/__init__.py](tunix/models/gemma4/__init__.py)
- [tunix/models/gemma4/mapping_vllm_jax.py](tunix/models/gemma4/mapping_vllm_jax.py)
- [tunix/rl/common.py](tunix/rl/common.py)
- [tunix/rl/inference/inference_worker.py](tunix/rl/inference/inference_worker.py)
- [tunix/rl/rollout/base_rollout.py](tunix/rl/rollout/base_rollout.py)
- [tunix/rl/rollout/mock_rollout.py](tunix/rl/rollout/mock_rollout.py)
- [tunix/rl/rollout/vanilla_rollout.py](tunix/rl/rollout/vanilla_rollout.py)
- [tunix/rl/rollout/vllm_rollout.py](tunix/rl/rollout/vllm_rollout.py)

</details>



## Purpose and Scope

This page documents the rollout worker abstraction layer that enables flexible backend selection for trajectory generation in reinforcement learning (RL) training pipelines. Rollout workers provide a unified interface for generating model outputs (trajectories) using different inference engines, allowing seamless switching between vanilla JAX sampling (`VanillaRollout`), vLLM (`VllmRollout`), SGLang-JAX, and mock implementations without modifying training code [tunix/rl/rollout/base_rollout.py:67-109](), [tunix/rl/rollout/vllm_rollout.py:27-148](), [tunix/rl/rollout/vanilla_rollout.py:28-102]().

---

## Rollout Worker Architecture

The rollout worker system provides a backend-agnostic abstraction for trajectory generation during RL training. The architecture separates the interface contract (`BaseRollout`) from concrete implementations (`VllmRollout`, `VanillaRollout`), enabling flexible backend selection at runtime.

```mermaid
graph TB
    subgraph "RolloutWorkerAbstractionLayer [tunix/rl/rollout/base_rollout.py]"
        BaseRollout["BaseRollout"]
        RolloutConfig["RolloutConfig"]
        RolloutOutput["RolloutOutput"]
    end
    
    subgraph "ConcreteImplementations [tunix/rl/rollout/]"
        VllmRollout["VllmRollout [vllm_rollout.py]"]
        VanillaRollout["VanillaRollout [vanilla_rollout.py]"]
    end
    
    subgraph "UnderlyingSamplerBackends [tunix/generate/]"
        VllmSampler["VllmSampler [vllm_sampler.py]"]
        Sampler["Sampler [sampler.py]"]
    end
    
    subgraph "RLTrainingPipeline [tunix/rl/]"
        RLCluster["RLCluster [rl_cluster.py]"]
        GRPOLearner["GRPOLearner [grpo_learner.py]"]
    end
    
    BaseRollout --> VllmRollout
    BaseRollout --> VanillaRollout
    
    RolloutConfig --> VllmRollout
    RolloutConfig --> VanillaRollout
    
    VllmRollout --> VllmSampler
    VanillaRollout --> Sampler
    
    VllmRollout --> RolloutOutput
    VanillaRollout --> RolloutOutput
    
    RLCluster --> BaseRollout
    GRPOLearner --> RLCluster
```

**Sources:** [tunix/rl/rollout/base_rollout.py:35-109](), [tunix/rl/rollout/vllm_rollout.py:27-148](), [tunix/rl/rollout/vanilla_rollout.py:28-102]()

---

## BaseRollout Interface

The `BaseRollout` abstract base class defines the contract that all rollout worker implementations must satisfy [tunix/rl/rollout/base_rollout.py:67-109](). This interface ensures that different backends can be used interchangeably within the RL training pipeline.

```mermaid
classDiagram
    class BaseRollout {
        <<abstract>>
        +__init__(**kwargs)
        +generate(prompts, rollout_config, **kwargs) RolloutOutput
        +get_per_token_logps(prompt_tokens, completion_tokens) jax.Array
        +update_params(params, filter_types) None
        +pad_id() int
        +eos_id() int
        +model() Any
    }
    
    class RolloutOutput {
        +text: list[str]
        +logits: list[jax.Array] | None
        +tokens: list[np.ndarray]
        +left_padded_prompt_tokens: np.ndarray
        +logprobs: list[np.ndarray] | None
        +routed_experts: list[np.ndarray | None] | None
    }
    
    class VanillaRollout {
        -_sampler: Sampler
        +generate(...) RolloutOutput
        +get_per_token_logps(...) jax.Array
        +update_params(...) None
    }

    class VllmRollout {
        -_sampler: VllmSampler
        +generate(...) RolloutOutput
        +get_per_token_logps(...) jax.Array
        +update_params(...) None
    }

    BaseRollout <|-- VanillaRollout
    BaseRollout <|-- VllmRollout
    BaseRollout ..> RolloutOutput : returns
```

### Core Interface Methods

- `generate()`: Generates samples and trajectories from prompts using `RolloutOutput` [tunix/rl/rollout/base_rollout.py:75-81]().
- `get_per_token_logps()`: Computes or returns per-token log probabilities from the rollout policy [tunix/rl/rollout/base_rollout.py:84-88]().
- `update_params()`: Synchronizes updated model parameters to the rollout backend [tunix/rl/rollout/base_rollout.py:92-96]().
- `pad_id()` / `eos_id()`: Retrieve tokenizer control token identifiers [tunix/rl/rollout/base_rollout.py:100-105]().
- `model()`: Returns the underlying rollout model [tunix/rl/rollout/base_rollout.py:108-109]().

**Sources:** [tunix/rl/rollout/base_rollout.py:67-109]()

---

## Concrete Rollout Implementations

### VanillaRollout Implementation

`VanillaRollout` wraps the JAX-native `sampler.Sampler` [tunix/rl/rollout/vanilla_rollout.py:28-42](). It uses pure JAX execution for text generation and leverages `common.compute_per_token_logps` for computing log probabilities under the hood [tunix/rl/rollout/vanilla_rollout.py:71-86]().

- **Generation:** Delegates directly to `self._sampler(...)` with `pad_output=False` [tunix/rl/rollout/vanilla_rollout.py:43-69]().
- **Log Probabilities:** Uses `common.compute_per_token_logps` with `stop_gradient=True` [tunix/rl/rollout/vanilla_rollout.py:71-86]().

### VllmRollout Implementation

`VllmRollout` wraps `vllm_sampler.VllmSampler` to provide high-performance inference via vLLM [tunix/rl/rollout/vllm_rollout.py:27-148]().

- **Initialization:** Automatically builds mapping configurations via `mappings.MappingConfig.build()` and initializes the vLLM engine with checkpoints loaded via `nnx.state(model)` [tunix/rl/rollout/vllm_rollout.py:38-89]().
- **Log Probabilities:** Returns log probabilities natively returned from the underlying vLLM output buffers [tunix/rl/rollout/vllm_rollout.py:124-133]().

**Sources:** [tunix/rl/rollout/vanilla_rollout.py:28-102](), [tunix/rl/rollout/vllm_rollout.py:27-148]()

---

## Integration with RL Training Pipeline

Rollout workers integrate directly with the RL execution stack (`RLCluster` and learners like `GRPOLearner`), supplying generated trajectories containing prompt and completion tokens, advantages, and log probabilities [scripts/grpo_demo_llama3_qwen2.py:1130-1168]().

```mermaid
graph LR
    subgraph "RLTrainingStack [tunix/rl/]"
        RLCluster["RLCluster [rl_cluster.py]"]
        BaseRollout["BaseRollout Workers<br/>(Vanilla / vLLM)"]
    end
    
    subgraph "ExecutionFlow"
        Prompts["Prompt Inputs"]
        Gen["BaseRollout.generate()"]
        Trajectories["RolloutOutput Trajectories"]
        Update["BaseRollout.update_params()"]
    end
    
    RLCluster --> BaseRollout
    Prompts --> Gen
    Gen --> Trajectories
    Trajectories --> RLCluster
    RLCluster --> Update
    Update --> BaseRollout
```

**Sources:** [tunix/rl/rollout/base_rollout.py:67-109](), [tunix/rl/rollout/vllm_rollout.py:27-148](), [tunix/rl/rollout/vanilla_rollout.py:28-102]()

---

# Page: State Transfer and Weight Synchronization

# State Transfer and Weight Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/grpo_demo_llama3_qwen2.py](scripts/grpo_demo_llama3_qwen2.py)
- [tests/generate/utils_test.py](tests/generate/utils_test.py)
- [tests/generate/vllm_sampler_test.py](tests/generate/vllm_sampler_test.py)
- [tunix/cli/grpo_vllm_main.py](tunix/cli/grpo_vllm_main.py)
- [tunix/generate/base_sampler.py](tunix/generate/base_sampler.py)
- [tunix/generate/mappings.py](tunix/generate/mappings.py)
- [tunix/generate/utils.py](tunix/generate/utils.py)
- [tunix/generate/vllm_sampler.py](tunix/generate/vllm_sampler.py)
- [tunix/models/gemma4/__init__.py](tunix/models/gemma4/__init__.py)
- [tunix/models/gemma4/mapping_vllm_jax.py](tunix/models/gemma4/mapping_vllm_jax.py)
- [tunix/rl/reshard.py](tunix/rl/reshard.py)
- [tunix/rl/rollout/base_rollout.py](tunix/rl/rollout/base_rollout.py)
- [tunix/rl/rollout/vllm_rollout.py](tunix/rl/rollout/vllm_rollout.py)

</details>



## Purpose and Scope

This document describes Tunix's weight transfer and synchronization infrastructure, which enables moving model weights between different representations (e.g., Tunix models to vLLM inference engines), resharding weights across different device meshes, and keeping multiple model instances synchronized during RL training. This system is critical for distributed RL training where actor models and rollout models may use different backends, sharding strategies, or device configurations.

For information about model loading from checkpoints, see [Model Loading and AutoModel System](#2.6). For information about distributed training configurations, see [Distributed Training and Sharding](#5.1).

Sources: `tunix/generate/vllm_sampler.py:116-186`(), `tunix/rl/rollout/vllm_rollout.py:27-149`()

## System Architecture

The state transfer system consists of three main subsystems: **Weight Mapping** (converting parameter names and structures), **Resharding** (changing device placement), and **Synchronization** (updating model weights during training).

### High-Level State Transfer Flow

Diagram: High-Level State Transfer Flow bridging components like `build_flat_dict`, `_unroll_scanned_layers`, and `reshard_pytree`.

```mermaid
graph TB
    subgraph "SourceModel"
        SrcState["SrcState<br/>(nnx.State/Dict)"]
        SrcMesh["SrcMesh<br/>(Device Layout)"]
    end
    
    subgraph "TransferPipeline"
        Flatten["build_flat_dict()<br/>Flatten State Structure"]
        Unroll["_unroll_scanned_layers()<br/>Handle Scanned Layers"]
        Transpose["_apply_transpose()<br/>Apply Transpose Ops"]
        Hook["Apply Hook Functions<br/>(Optional)"]
        Align["_align_shape()<br/>Pad/Repeat Weights"]
        Cast["_apply_dtype_cast()<br/>Type Conversion"]
    end
    
    subgraph "ReshardingEngine"
        IntermediateShard["_maybe_find_intermediate_sharding()<br/>Optimize Resharding"]
        Reshard["reshard_pytree()<br/>Device Transfer"]
    end
    
    subgraph "DestinationModel"
        DstState["DstState<br/>(Updated)"]
        DstMesh["DstMesh<br/>(Device Layout)"]
    end
    
    SrcState --> Flatten
    Flatten --> Unroll
    Unroll --> Transpose
    Transpose --> Hook
    Hook --> Align
    Align --> Cast
    Cast --> IntermediateShard
    IntermediateShard --> Reshard
    Reshard --> DstState
    
    SrcMesh -.-> IntermediateShard
    DstMesh -.-> Reshard
```

Sources: `tunix/generate/utils.py:665-756`(), `tunix/rl/reshard.py:424-489`()

## Weight Mapping System

Weight mapping handles structural differences between model representations. It converts parameter keys, applies transformations, and handles architecture-specific differences.

### Mapping Configuration Components

| Component | Purpose | Example |
|-----------|---------|---------|
| **Key Mappings** | Map source keys to target keys | `"encoder.layer_0.weight" -> "decoder.layer_0.weight"` |
| **Transpose Keys** | Define axes permutations | `"weight": (1, 0)` transposes matrices |
| **Hook Functions** | Apply custom transformations | `lambda x: x * 2` scales weights |
| **Sharding Spec** | Specify layer scanning dimensions | `("layer", None, None)` indicates scanned axis |

Sources: `tunix/generate/utils.py:327-416`(), `tunix/generate/mappings.py:1-175`()

### Key Mapping Processing Flow

Diagram: Key Mapping Processing Flow using code components such as `build_flat_dict` and sharding specs.

```mermaid
graph LR
    subgraph "SourceKeys"
        SK1["transformer.layers.weight<br/>(Scanned: 3 layers)"]
        SK2["embedding.weight"]
        SK3["transformer.layers.bias"]
    end
    
    subgraph "MappingRegistry"
        M1["build_flat_dict()<br/>layers.weight -> decoder.layer.*.weight<br/>sharding: ('layer', None, None)"]
        M2["embedding.weight<br/>-> embedding.weight<br/>sharding: None"]
        M3["layers.bias<br/>-> decoder.layer.*.bias<br/>sharding: (None, 'layer', None)"]
    end
    
    subgraph "TargetKeys"
        TK1["decoder.layer.0.weight"]
        TK2["decoder.layer.1.weight"]
        TK3["decoder.layer.2.weight"]
        TK4["embedding.weight"]
        TK5["decoder.layer.0.bias"]
        TK6["decoder.layer.1.bias"]
        TK7["decoder.layer.2.bias"]
    end
    
    SK1 --> M1
    M1 --> TK1
    M1 --> TK2
    M1 --> TK3
    
    SK2 --> M2
    M2 --> TK4
    
    SK3 --> M3
    M3 --> TK5
    M3 --> TK6
    M3 --> TK7
```

The `build_flat_dict()` function compiles regex patterns from mapping keys and matches them against the actual parameter paths. Wildcards (`*`) in target keys are filled with captured layer indices from the source paths.

Sources: `tunix/generate/utils.py:327-416`()

## State Transfer Methods

Tunix provides two primary state transfer methods depending on whether explicit mappings are available.

### Transfer with Mappings

The `transfer_state_with_mappings()` function handles complex structural transformations with explicit key mappings:

```mermaid
graph TB
    Input["Source State + Target State + Mappings"]
    
    BuildMap["build_flat_dict()<br/>Compile regex patterns<br/>Match source paths"]
    
    Unroll["_unroll_scanned_layers()<br/>Extract individual layers<br/>from scanned arrays"]
    
    Transform["Transform Loop<br/>For each src_key, tgt_key pair"]
    
    Transpose["_apply_transpose()<br/>Permute axes if needed"]
    
    Hook["Apply hook_fn<br/>Custom transformations"]
    
    Align["_align_shape()<br/>Handle dimension mismatches"]
    
    Cast["_apply_dtype_cast()<br/>Convert data types"]
    
    Assign["Assign to target<br/>tgt_param.value = val"]
    
    Reshard["reshard_pytree()<br/>Batch reshard all params<br/>to target mesh"]
    
    Output["Updated Target State"]
    
    Input --> BuildMap
    BuildMap --> Unroll
    Unroll --> Transform
    Transform --> Transpose
    Transpose --> Hook
    Hook --> Align
    Align --> Cast
    Cast --> Assign
    Assign --> Reshard
    Reshard --> Output
```

**Key features:**
- Handles scanned layers (stacked weights along layer dimension)
- Applies transpose operations for weight matrix layout differences
- Supports custom hook functions for value transformations
- Automatically pads or repeats attention weights for architecture mismatches
- Performs batch resharding for efficiency

Sources: `tunix/generate/utils.py:665-756`()

### Direct State Transfer

The `transfer_state_directly()` function handles transfers where source and target have matching structure but may differ in device placement or wrapper keys:

```mermaid
graph TB
    Input["Source State + Target State"]
    
    UnwrapSrc["Unwrap 'base' key<br/>if present in source<br/>(MaxText wrapper)"]
    
    UnwrapDst["Unwrap 'model' keys<br/>recursively from target<br/>(vLLM wrapper)"]
    
    ToPure["to_pure_spec()<br/>Convert to pure dicts<br/>Strip nnx.Variable wrappers"]
    
    Intersect["intersect_trees()<br/>Find common keys<br/>Log mismatches"]
    
    Reshard["reshard_fn()<br/>Transfer to target devices"]
    
    Update["nnx.update()<br/>Update destination state"]
    
    Output["Updated Target State"]
    
    Input --> UnwrapSrc
    UnwrapSrc --> UnwrapDst
    UnwrapDst --> ToPure
    ToPure --> Intersect
    Intersect --> Reshard
    Reshard --> Update
    Update --> Output
```

This method is primarily used for MaxText-to-MaxText transfers in vLLM where structural mapping is not needed. It automatically handles common wrapper keys and focuses on efficient device transfer.

Sources: `tunix/generate/utils.py:759-866`()

### Scanned Layer Handling

Scanned layers store multiple layer weights in a single array (e.g., shape `[num_layers, ...]`). The `_unroll_scanned_layers()` function extracts individual layers:

```mermaid
graph LR
    subgraph "SourceScannedArray"
        Scanned["Shape: (3, 128, 256)<br/>3 layers stacked on axis 0"]
    end
    
    subgraph "ShardingSpec"
        Spec["('layer', None, None)<br/>Indicates axis 0 is layer dimension"]
    end
    
    subgraph "UnrolledLayers"
        L0["Layer 0: (128, 256)"]
        L1["Layer 1: (128, 256)"]
        L2["Layer 2: (128, 256)"]
    end
    
    Scanned --> Spec
    Spec --> L0
    Spec --> L1
    Spec --> L2
```

The function uses the `layer_axis` information from sharding specs to determine which axis to unroll and maps each slice to the corresponding target parameter.

Sources: `tunix/generate/utils.py:440-488`()

## Resharding and Device Placement

Resharding moves weights between different device meshes and sharding strategies, critical for disaggregated cluster setups where trainer and rollout use different device allocations.

### Resharding Process

```mermaid
graph TB
    subgraph "InputConfiguration"
        SrcPytree["Source PyTree<br/>with current sharding"]
        TgtSpec["Target PyTree<br/>with target sharding specs"]
        Options["Options:<br/>cache_plan<br/>donate_input<br/>use_experimental_pre_reshard"]
    end
    
    subgraph "StrategySelection"
        DetectPW["Detect Pathways Proxy<br/>JAX_PLATFORMS=proxy?"]
        TryPW["Try PathwaysUtils<br/>experimental reshard API"]
        FallbackJAX["Fallback to<br/>jax.device_put()"]
    end
    
    subgraph "PreResharding"
        CheckOpt["use_experimental_pre_reshard?"]
        FindIntermediate["_maybe_find_intermediate_sharding()<br/>Detect all-gather scenarios"]
        IntermediateFound{"Intermediate<br/>sharding<br/>found?"}
        PreReshard["Split into intermediate sharding<br/>Avoid expensive all-gather"]
    end
    
    subgraph "MainReshard"
        ExtractSpec["Extract NamedSharding<br/>from target arrays"]
        ExecuteReshard["Execute reshard<br/>with selected backend"]
        Callback["Async callback<br/>Log completion/failure"]
    end
    
    subgraph "Output"
        Resharded["Resharded PyTree<br/>on target devices"]
    end
    
    SrcPytree --> DetectPW
    TgtSpec --> ExtractSpec
    Options --> DetectPW
    
    DetectPW --> TryPW
    TryPW -->|Success| CheckOpt
    TryPW -->|Fail| FallbackJAX
    
    CheckOpt -->|Yes| FindIntermediate
    FindIntermediate --> IntermediateFound
    IntermediateFound -->|Yes| PreReshard
    IntermediateFound -->|No| ExecuteReshard
    PreReshard --> ExecuteReshard
    CheckOpt -->|No| ExecuteReshard
    FallbackJAX --> ExecuteReshard
    
    ExtractSpec --> ExecuteReshard
    ExecuteReshard --> Callback
    Callback --> Resharded
```

**Resharding Backend Priorities:**
1. **PathwaysUtils Experimental API** - Optimized for Pathways proxy, supports plan caching and sidechannel transfers
2. **JAX device_put** - Standard JAX fallback for non-Pathways environments

Sources: `tunix/rl/reshard.py:424-489`(), `tunix/rl/reshard.py:315-377`(), `tunix/rl/reshard.py:380-389`()

### Intermediate Sharding Optimization

When resharding from high sharding factor to lower (e.g., `[fsdp:8, tp:1]` → `[fsdp:1, tp:4]`), a naive approach triggers expensive all-gather operations. The `_maybe_find_intermediate_sharding()` optimization introduces an intermediate sharding that maintains partial sharding:

```mermaid
graph LR
    subgraph "SourceSharding"
        SrcMesh["Mesh: [fsdp:8, tp:1]<br/>Total devices: 8"]
        SrcSpec["PartitionSpec(fsdp, None)"]
    end
    
    subgraph "NaiveApproach"
        AllGather["All-gather to replicate<br/>across all 8 devices<br/>High HBM usage"]
    end
    
    subgraph "IntermediateSharding"
        IntMesh["Mesh: [fsdp_split:4,<br/>fsdp_replica:2, tp:1]<br/>Same devices, reshaped"]
        IntSpec["PartitionSpec(fsdp_split, None)"]
        IntAdvantage["Still sharded on 4 devices<br/>Replicated on 2 groups<br/>Lower HBM peak"]
    end
    
    subgraph "TargetSharding"
        TgtMesh["Mesh: [fsdp:1, tp:4]<br/>4 devices"]
        TgtSpec["PartitionSpec(None, tp)"]
    end
    
    SrcMesh --> AllGather
    SrcSpec --> AllGather
    AllGather --> TgtMesh
    
    SrcMesh -.Optimize.-> IntMesh
    SrcSpec -.Optimize.-> IntSpec
    IntMesh --> TgtMesh
    IntSpec --> TgtSpec
```

The algorithm checks if `src_largest_shards % dst_largest_shards == 0` and computes an intermediate mesh by splitting the largest sharded dimension into `(dst_largest_shards, replicas)`.

Sources: `tunix/rl/reshard.py:69-220`(), `tunix/rl/reshard.py:223-309`()

## Shape Alignment

Shape alignment handles dimension mismatches between source and target weights, particularly for attention mechanisms where head counts or head dimensions may differ.

### Shape Alignment Strategies

```mermaid
graph TB
    Input["Shape Mismatch Detected<br/>src.shape != tgt.shape"]
    
    CheckRank{"Rank<br/>mismatch?"}
    
    CheckPattern{"Attention<br/>weight<br/>pattern?"}
    
    RankMismatchSpecial["Special Cases:<br/>- Reshape attention bias<br/>- Reshape attention proj"]
    
    CheckDims["Check each dimension<br/>src_dim vs tgt_dim"]
    
    DimSmaller{"src_dim <<br/>tgt_dim?"}
    
    CheckAxis{"Which<br/>axis?"}
    
    PadHead["Pad Head Dimension<br/>with zeros<br/>(last axis for q/k/v<br/>second-to-last for o)"]
    
    RepeatHeads["Repeat Num Heads<br/>repeat_factor = tgt_dim / src_dim<br/>Must be evenly divisible"]
    
    Error["Raise ShapeMismatchError"]
    
    Success["Aligned Array<br/>shape = tgt.shape"]
    
    Input --> CheckRank
    CheckRank -->|Yes| RankMismatchSpecial
    CheckRank -->|No| CheckPattern
    
    RankMismatchSpecial --> CheckPattern
    
    CheckPattern -->|No| Error
    CheckPattern -->|Yes| CheckDims
    
    CheckDims --> DimSmaller
    DimSmaller -->|Yes| CheckAxis
    DimSmaller -->|Equal| CheckDims
    DimSmaller -->|src > tgt| Error
    
    CheckAxis -->|Head Dim| PadHead
    CheckAxis -->|Num Heads| RepeatHeads
    
    PadHead --> CheckDims
    RepeatHeads --> CheckDims
    CheckDims --> Success
```

**Attention Weight Patterns Recognized:**
- `.*q_proj.*`, `.*k_proj.*`, `.*v_proj.*`, `.*o_proj.*` (standard)
- `.*query.*`, `.*key.*`, `.*value.*`, `.*output.*` (alternative)
- `.*q_bias.*`, `.*k_bias.*`, `.*v_bias.*` (bias terms)

**Padding Rules:**
- **Head dimension** (last axis for Q/K/V, second-to-last for O): Pad with zeros
- **Number of heads** (other axes): Repeat weights (e.g., MQA to MHA)

Sources: `tunix/generate/utils.py:524-648`()

### Example: Multi-Query to Multi-Head Attention

```mermaid
graph LR
    subgraph "SourceMQA"
        SrcShape["k_proj shape:<br/>(model_dim: 768,<br/>num_heads: 4,<br/>head_dim: 64)"]
    end
    
    subgraph "TargetMHA"
        TgtShape["k_proj shape:<br/>(model_dim: 768,<br/>num_heads: 8,<br/>head_dim: 64)"]
    end
    
    subgraph "AlignmentProcess"
        Repeat["repeat(axis=1, factor=2)<br/>Duplicate each head"]
        Result["Final shape:<br/>(768, 8, 64)"]
    end
    
    SrcShape --> Repeat
    TgtShape -.Target.-> Repeat
    Repeat --> Result
```

Sources: `tests/generate/utils_test.py:585-612`()

## Weight Synchronization in RL Training

During RL training, the actor model (being trained) must periodically synchronize weights to the rollout model (generating trajectories). This synchronization can occur across different backends (e.g., Tunix actor → vLLM rollout).

### RL Weight Synchronization Flow

Diagram: RL Weight Synchronization Flow bridging `VllmSampler.update_params`, `transfer_state_with_mappings`, and `reshard_pytree`.

```mermaid
graph TB
    subgraph "ActorTraining"
        ActorState["Actor Model State<br/>nnx.State"]
        ActorMesh["Actor Mesh<br/>(fsdp:4, tp:2)"]
        TrainStep["Training Step<br/>Update weights"]
    end
    
    subgraph "SyncTrigger"
        Decision{"Time to<br/>sync?"}
        FilterState["Filter State<br/>(LoRA only)"]
    end
    
    subgraph "RolloutGeneration"
        RolloutWorker["BaseRollout Worker<br/>(VllmRollout)"]
        UpdateMethod["VllmSampler.update_params()<br/>Initiate transfer"]
        RolloutMesh["Rollout Mesh<br/>(fsdp:1, tp:8)"]
    end
    
    subgraph "StateTransferPipeline"
        Transfer["transfer_state_with_mappings()<br/>or transfer_state_directly()"]
        Mapping["Apply Mappings"]
        Reshard["reshard_pytree()<br/>Change device placement"]
    end
    
    subgraph "VllmEngine"
        VllmSampler["VllmSampler"]
        VllmState["vLLM Model Runner State"]
        LoadCheckpoint["load_checkpoint()"]
    end
    
    TrainStep --> Decision
    Decision -->|Yes| FilterState
    FilterState --> UpdateMethod
    Decision -->|No| TrainStep
    
    ActorState -.Source.-> FilterState
    ActorMesh -.Source Mesh.-> Transfer
    
    UpdateMethod --> Transfer
    Transfer --> Mapping
    Mapping --> Reshard
    
    RolloutWorker --> UpdateMethod
    RolloutMesh -.Target Mesh.-> Reshard
    
    Reshard --> LoadCheckpoint
    LoadCheckpoint --> VllmState
    VllmSampler --> VllmState
```

Sources: `tunix/rl/rollout/vllm_rollout.py:110-115`(), `tunix/generate/vllm_sampler.py:147-184`()

### VllmSampler Weight Update Implementation

The `VllmSampler.update_params()` method orchestrates the weight transfer:

```python
def update_params(
    self,
    updated_weights: jaxtyping.PyTree,
    filter_types: Optional[Tuple[Any, ...]] = None,
):
    if self.to_hf_key_mappings:
        # Mapped Weight Sync (e.g., Vanilla -> vLLM)
        utils.transfer_state_with_mappings(
            src_state=updated_weights,
            dst_state=self.transformer_state,
            key_mappings=self.to_hf_key_mappings,
            key_mapping_hook_fns=self.to_hf_hook_fns,
            transpose_keys=self.to_hf_transpose_keys,
            reshard_fn=reshard.reshard_pytree,
        )
    else:
        # Direct Weight Sync (e.g., MaxText -> MaxText)
        utils.transfer_state_directly(
            src_state=updated_weights,
            dst_state=self.transformer_state,
            reshard_fn=reshard.reshard_pytree,
        )
```

**Key Decision Points:**
1. **Mapping availability**: If `to_hf_key_mappings` exist, use mapped transfer; otherwise, direct transfer
2. **Filter types**: Can filter which parameter types to transfer (e.g., only LoRA adapters)
3. **Reshard function**: Always uses `reshard_pytree` to handle mesh differences

Sources: `tunix/generate/vllm_sampler.py:147-184`()

## Mapping Configuration System

The `MappingConfig` class centralizes weight mapping definitions for different model backends.

### MappingConfig Structure

```mermaid
graph TB
    subgraph "MappingConfigFields"
        ToHF["to_hf_mappings<br/>Dict[str, Tuple[str, Tuple]]<br/>Source -> HF key mappings"]
        ToHFTranspose["to_hf_transpose_keys<br/>Dict[str, Tuple[int]]<br/>Axes permutations"]
        ToHFHooks["to_hf_hook_fns<br/>Dict[str, Callable]<br/>Value transformations"]
        LoRAMappings["lora_to_hf_mappings<br/>Dict[str, Tuple[str, Tuple]]<br/>LoRA adapter mappings"]
    end
    
    subgraph "BuilderPattern"
        Build["MappingConfig.build()<br/>Factory method"]
        AutoDetect["Auto-detect model family<br/>Llama3, Qwen2, Gemma"]
        LoadPreset["Load preset mappings<br/>from mappings module"]
    end
    
    subgraph "Backends"
        VLLM["vllm_jax"]
        SGLang["sglang_jax"]
        Vanilla["vanilla (none)"]
    end
    
    ToHF --> Build
    ToHFTranspose --> Build
    ToHFHooks --> Build
    LoRAMappings --> Build
    
    Build --> AutoDetect
    AutoDetect --> LoadPreset
    
    LoadPreset --> VLLM
    LoadPreset --> SGLang
    LoadPreset --> Vanilla
```

**Usage Pattern:**
```python
mapping_config = mappings.MappingConfig.build(
    mapping_obj=rollout_config.rollout_mapping_config,
    model=model,
    backend="vllm_jax",
)
```

Sources: `tunix/generate/mappings.py:1-175`(), `tunix/rl/rollout/vllm_rollout.py:38-42`()

## Usage Patterns and Examples

### Example 1: Vanilla to vLLM Transfer with Mappings

From GRPO demo showing transfer from Tunix actor model to vLLM rollout:

```python
# Configure mapping for model family
mapping_config = mappings.MappingConfig.build(tunix_model)

# Initialize vLLM sampler
vl_sampler = vllm_sampler.VllmSampler(
    tokenizer=model_tokenizer,
    config=vllm_sampler.VllmConfig(
        model_version=model_path,
        max_model_len=512,
        mesh=rollout_mesh,
        mapping_config=mapping_config,
        ...
    ),
)

# Load initial weights
state = nnx.state(tunix_model)
vl_sampler.load_checkpoint(state)

# Later: Synchronize updated weights
vl_sampler.update_params(updated_weights)
```

Sources: `scripts/grpo_demo_llama3_qwen2.py:162-184`(), `tests/generate/vllm_sampler_test.py:162-184`()

### Example 2: Resharding Model to Different Mesh

Resharding a model from one mesh to another without changing representation:

```python
from tunix.rl import reshard

# Source model on mesh A
model_mesh_a = jax.make_mesh((4, 2), ("fsdp", "tp"))

# Target mesh B (different device allocation)
model_mesh_b = jax.make_mesh((2, 4), ("fsdp", "tp"))

# Reshard entire model
model = reshard.reshard_model_to_mesh(model, model_mesh_b)
```

The function automatically extracts current mesh, compares with target mesh, generates target sharding specs, and calls `reshard_pytree()`.

Sources: `tunix/rl/reshard.py:492-508`()

### Example 3: Custom Mappings with Transpose and Hooks

Transfer with custom transformations:

```python
mappings = {
    "encoder.layer_0.weight": ("decoder.layer_0.weight", None),
    "encoder.layer_1.weight": ("encoder.layer_0.weight", None),
}

transpose_keys = {"weight": (1, 0)}

hook_fns = {
    "encoder.layer_0.weight": lambda x: x * 2,
}

new_tgt_state = utils.transfer_state_with_mappings(
    src_state,
    tgt_state,
    key_mappings=mappings,
    key_mapping_hook_fns=hook_fns,
    transpose_keys=transpose_keys,
    reshard_fn=reshard.reshard_pytree,
)
```

Sources: `tests/generate/utils_test.py:206-224`()

### Example 4: Handling Scanned Layers

Transfer scanned layers (stacked weights) to individual layer parameters:

```python
src_state = {
    "transformer.layers.weight": array_of_shape_3x4x8,
}

tgt_state = {
    "decoder.layer.0.weight": zeros_4x8,
    "decoder.layer.1.weight": zeros_4x8,
    "decoder.layer.2.weight": zeros_4x8,
}

mappings = {
    "transformer.layers.weight": (
        "decoder.layer.*.weight",
        ("layer", None, None),
    ),
}

new_tgt_state = utils.transfer_state_with_mappings(
    src_state, tgt_state, key_mappings=mappings
)
```

Sources: `tests/generate/utils_test.py:279-414`()

## Verification and Debugging

The `verify_state_closeness()` utility validates successful weight transfers:

```python
from tunix.generate import utils

is_close = utils.verify_state_closeness(
    golden_state=expected_state,
    state=transferred_state,
    atol=1e-2,
)

if not is_close:
    print("Transfer validation failed!")
```

Sources: `tunix/generate/utils.py:868-921`()

## Performance Considerations

### Plan Caching

The `reshard_pytree()` function caches resharding plans by default (`cache_plan=True`), which significantly speeds up repeated resharding operations with the same sharding patterns.

Sources: `tunix/rl/reshard.py:427-428`()

### Input Donation

The `donate_input` flag allows donating source buffers during resharding, reducing memory usage when the source is no longer needed.

Sources: `tunix/rl/reshard.py:428`(), `tunix/rl/reshard.py:468-470`()

### Batch Resharding

The `transfer_state_with_mappings()` function performs batch resharding of all parameters at once rather than resharding individually, optimizing distributed throughput.

Sources: `tunix/generate/utils.py:740-755`()

---

# Page: Training Frameworks

# Training Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reliability.md](docs/reliability.md)
- [tests/distillation/distillation_trainer_test.py](tests/distillation/distillation_trainer_test.py)
- [tests/distillation/strategies/logit_test.py](tests/distillation/strategies/logit_test.py)
- [tests/rl/grpo/grpo_learner_test.py](tests/rl/grpo/grpo_learner_test.py)
- [tests/rl/ppo/ppo_helpers_test.py](tests/rl/ppo/ppo_helpers_test.py)
- [tests/rl/ppo/ppo_learner_test.py](tests/rl/ppo/ppo_learner_test.py)
- [tests/rl/rl_cluster_test.py](tests/rl/rl_cluster_test.py)
- [tests/rl/rl_learner_test.py](tests/rl/rl_learner_test.py)
- [tests/rl/rl_utils_test.py](tests/rl/rl_utils_test.py)
- [tests/sft/checkpoint_manager_test.py](tests/sft/checkpoint_manager_test.py)
- [tests/sft/peft_trainer_test.py](tests/sft/peft_trainer_test.py)
- [tests/sft/sharding_utils_test.py](tests/sft/sharding_utils_test.py)
- [tunix/distillation/distillation_trainer.py](tunix/distillation/distillation_trainer.py)
- [tunix/distillation/strategies/base_strategy.py](tunix/distillation/strategies/base_strategy.py)
- [tunix/distillation/strategies/logit.py](tunix/distillation/strategies/logit.py)
- [tunix/rl/grpo/grpo_learner.py](tunix/rl/grpo/grpo_learner.py)
- [tunix/rl/ppo/ppo_learner.py](tunix/rl/ppo/ppo_learner.py)
- [tunix/rl/rl_cluster.py](tunix/rl/rl_cluster.py)
- [tunix/rl/rl_learner.py](tunix/rl/rl_learner.py)
- [tunix/rl/trainer.py](tunix/rl/trainer.py)
- [tunix/rl/utils.py](tunix/rl/utils.py)
- [tunix/sft/checkpoint_manager.py](tunix/sft/checkpoint_manager.py)
- [tunix/sft/peft_trainer.py](tunix/sft/peft_trainer.py)
- [tunix/sft/sharding_utils.py](tunix/sft/sharding_utils.py)

</details>



Tunix provides a unified post-training framework built on JAX and Flax NNX, supporting three primary training methodologies: Supervised Fine-Tuning (SFT), Reinforcement Learning (RL) including experimental agentic workflows, and Knowledge Distillation. All frameworks share a common infrastructure foundation centered around `PeftTrainer`, Orbax checkpointing, JAX mesh sharding (`jax.sharding.Mesh`), and metrics logging. 

This page provides a high-level overview of Tunix's training infrastructure and methodologies. For comprehensive technical details, see the child pages:
- [Supervised Fine-Tuning (SFT)](#4.1)
- [Reinforcement Learning (RL)](#4.2)
- [Agentic RL (Experimental)](#4.3)
- [Knowledge Distillation](#4.4)

**Sources:** [tunix/sft/peft_trainer.py:167-206](), [tunix/rl/rl_cluster.py:73-158](), [tunix/rl/grpo/grpo_learner.py:133-153]()

## Framework Overview and Architecture

All training frameworks in Tunix leverage `PeftTrainer` as their core execution engine or base class. This ensures consistent gradient accumulation, compiled training steps via `nnx.jit`, memory management, and distributed sharding across multi-device TPU/GPU topologies.

```mermaid
graph TB
    subgraph "Base Infrastructure"
        PeftTrainer["peft_trainer.PeftTrainer"]
        TrainingConfig["configs.TrainingConfig"]
        CheckpointManager["checkpoint_manager.CheckpointManager"]
        MetricsLogger["metrics_logger.MetricsLogger"]
    end
    
    subgraph "Supervised Fine-Tuning [4.1]"
        PeftTrainer
        DPOTrainer["DPOTrainer"]
        ORPOTrainer["ORPOTrainer"]
    end
    
    subgraph "Reinforcement Learning [4.2]"
        RLCluster["rl_cluster.RLEngine / RLCluster"]
        RLLearner["rl_learner.RLLearner"]
        GRPOLearner["grpo_learner.GRPOLearner"]
        PPOLearner["ppo_learner.PPOLearner"]
    end
    
    subgraph "Agentic RL [4.3]"
        AgenticRLLearner["AgenticRLLearner"]
        RolloutOrchestrator["RolloutOrchestrator"]
    end
    
    subgraph "Knowledge Distillation [4.4]"
        DistillationTrainer["DistillationTrainer"]
        LogitStrategy["strategies.LogitStrategy"]
    end
    
    PeftTrainer --> DPOTrainer
    PeftTrainer --> ORPOTrainer
    PeftTrainer --> DistillationTrainer
    
    RLLearner --> GRPOLearner
    RLLearner --> PPOLearner
    RLLearner --> AgenticRLLearner
    
    RLCluster --> RLLearner
    PeftTrainer --> TrainingConfig
    PeftTrainer --> CheckpointManager
    PeftTrainer --> MetricsLogger
    
    style PeftTrainer stroke-width:3px
    style RLCluster stroke-width:3px
```

**Sources:** [tunix/sft/peft_trainer.py:167-241](), [tunix/rl/rl_cluster.py:73-158](), [tunix/rl/rl_learner.py:54-106]()

## Supervised Fine-Tuning (SFT)

The Supervised Fine-Tuning framework enables full fine-tuning and Parameter-Efficient Fine-Tuning (PEFT) such as LoRA and QLoRA, alongside preference optimization techniques like Direct Preference Optimization (DPO) and Odds Ratio Preference Optimization (ORPO). 

The core execution is managed by `PeftTrainer`, which handles gradient computation, micro-batching via `GradientAccumulator`, and optimizer integration with `nnx.Optimizer`.

For complete details on full fine-tuning, PEFT configuration, preference losses, and the training lifecycle, see [Supervised Fine-Tuning (SFT)](#4.1).

**Sources:** [tunix/sft/peft_trainer.py:167-210](), [tests/sft/peft_trainer_test.py:175-196]()

## Reinforcement Learning (RL)

Tunix provides a distributed Reinforcement Learning training stack centered around `RLEngine` (aliased as `RLCluster`) and `RLLearner` subclasses like `GRPOLearner` and `PPOLearner`. The architecture separates responsibilities across model roles (Actor, Critic, Reference, Reward, and Rollout) mapped across distributed JAX meshes.

Algorithms such as Group Relative Policy Optimization (GRPO) and Proximal Policy Optimization (PPO) compute group advantages or GAE estimates, coordinating trajectory rollouts and policy gradient updates.

For in-depth coverage of cluster configuration, advantage estimation algorithms, loss functions, and orchestration, see [Reinforcement Learning (RL)](#4.2).

**Sources:** [tunix/rl/rl_cluster.py:73-158](), [tunix/rl/grpo/grpo_learner.py:133-153](), [tunix/rl/ppo/ppo_learner.py:118-141]()

## Agentic RL (Experimental)

The experimental agentic RL framework extends standard reinforcement learning to multi-turn interactions, tool use, and asynchronous trajectory collection. It introduces components like `AgenticRLLearner`, `RolloutOrchestrator`, and `TrajectoryCollectEngine` utilizing a producer-consumer asynchronous pattern.

This framework supports complex reasoning tasks and tool-use environments with versioned policies and off-policy filtering.

For detailed documentation on multi-turn episode handling, tool integration, and agentic GRPO, see [Agentic RL (Experimental)](#4.3).

**Sources:** [tunix/rl/grpo/grpo_learner.py:48-110](), [tunix/rl/rl_cluster.py:73-95]()

## Knowledge Distillation

Knowledge Distillation enables efficient model compression by transferring capabilities from a large teacher model to a smaller student model. The `DistillationTrainer` coordinates teacher-student forward passes, extracting features or logit distributions to guide student parameter updates.

Tunix supports strategies such as `LogitStrategy` with temperature scaling and KL divergence loss combination alongside standard cross-entropy task loss.

For implementation specifics, feature pooling, and distillation strategies, see [Knowledge Distillation](#4.4).

**Sources:** [tunix/distillation/distillation_trainer.py]()

---

# Page: Supervised Fine-Tuning (SFT)

# Supervised Fine-Tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/perf_metrics_TB.png](docs/images/perf_metrics_TB.png)
- [docs/images/perf_metrics_perfetto.png](docs/images/perf_metrics_perfetto.png)
- [docs/metrics.md](docs/metrics.md)
- [docs/reliability.md](docs/reliability.md)
- [tests/diffusion/types_test.py](tests/diffusion/types_test.py)
- [tests/sft/checkpoint_manager_test.py](tests/sft/checkpoint_manager_test.py)
- [tests/sft/diffusion_sft_test.py](tests/sft/diffusion_sft_test.py)
- [tests/sft/dpo/dpo_trainer_test.py](tests/sft/dpo/dpo_trainer_test.py)
- [tests/sft/dpo/orpo_trainer_test.py](tests/sft/dpo/orpo_trainer_test.py)
- [tests/sft/peft_trainer_test.py](tests/sft/peft_trainer_test.py)
- [tests/sft/sharding_utils_test.py](tests/sft/sharding_utils_test.py)
- [tunix/__init__.py](tunix/__init__.py)
- [tunix/diffusion/README.md](tunix/diffusion/README.md)
- [tunix/diffusion/__init__.py](tunix/diffusion/__init__.py)
- [tunix/diffusion/interfaces.py](tunix/diffusion/interfaces.py)
- [tunix/diffusion/types.py](tunix/diffusion/types.py)
- [tunix/rl/trainer.py](tunix/rl/trainer.py)
- [tunix/sft/checkpoint_manager.py](tunix/sft/checkpoint_manager.py)
- [tunix/sft/diffusion.py](tunix/sft/diffusion.py)
- [tunix/sft/dpo/dpo_trainer.py](tunix/sft/dpo/dpo_trainer.py)
- [tunix/sft/peft_trainer.py](tunix/sft/peft_trainer.py)
- [tunix/sft/sharding_utils.py](tunix/sft/sharding_utils.py)

</details>



## Purpose and Scope

This page serves as a high-level parent overview of Supervised Fine-Tuning (SFT) approaches within Tunix. Tunix provides a robust, JAX-native training infrastructure designed to adapt large language models (LLMs) and multimodal models through various methodologies—ranging from full parameter tuning and parameter-efficient fine-tuning (PEFT/LoRA) to preference alignment methods like Direct Preference Optimization (DPO) and Odds Ratio Preference Optimization (ORPO).

Because this is a parent page, deep implementation details are deferred to dedicated child pages:
- For comprehensive documentation of the `PeftTrainer` architecture, training loop, gradient accumulation, loss computation, sharding, and optimizer integration, see [PeftTrainer Base Class](#4.1.1).
- For algorithmic details and implementations of Direct Preference Optimization and Odds Ratio Preference Optimization, see [DPO and ORPO Training](#4.1.2).
- For training hooks, checkpoint management via Orbax, progress visualization, and extensibility mechanisms, see [Training Lifecycle, Hooks, and Extensibility](#4.1.3).

---

## SFT Architecture and Overview

Tunix unifies all supervised adaptation under core modules located in `tunix/sft/`. The framework orchestrates multi-device distributed execution using JAX meshes, `flax.nnx` modules, and Optax optimizers.

```mermaid
graph TB
    subgraph "SFT Subsystem (tunix/sft)"
        Trainer["PeftTrainer<br/>tunix/sft/peft_trainer.py"]
        DPO["DPOTrainer / ORPOTrainer<br/>tunix/sft/dpo/dpo_trainer.py"]
        CP["CheckpointManager<br/>tunix/sft/checkpoint_manager.py"]
        Hooks["TrainingHooks & DataHooks<br/>tunix/sft/hooks.py"]
    end

    subgraph "Core Dependencies"
        NNX["flax.nnx Module & Optimizer"]
        Optax["optax Optimization & Schedules"]
        Orbax["ocp.training.Checkpointer"]
    end

    Trainer --> NNX
    Trainer --> Optax
    Trainer --> CP
    Trainer --> Hooks
    DPO --> Trainer
    CP --> Orbax
```
**Diagram: SFT Subsystem Overview and Code Entities**

Sources: [tunix/sft/peft_trainer.py:167-263](), [tunix/sft/dpo/dpo_trainer.py:194-205](), [tunix/sft/checkpoint_manager.py:124-151]()

---

## Fine-Tuning Approaches

Tunix supports several primary paradigms for adapting transformer models:

| Approach | Target Parameters | Key Abstraction / File | Primary Use Case |
|----------|-------------------|------------------------|------------------|
| **Full Fine-Tuning** | All model weights (`nnx.Param`) | `peft_trainer.py` [tunix/sft/peft_trainer.py:203-206]() | High data availability, maximum flexibility |
| **PEFT / LoRA** | Low-rank adapters (`nnx.LoRAParam`) | `peft_trainer.py` [tunix/sft/peft_trainer.py:198-199]() | Memory-efficient adaptation with limited compute |
| **Preference Methods (DPO/ORPO)** | Policy model vs reference model | `dpo_trainer.py` [tunix/sft/dpo/dpo_trainer.py:194-210]() | Alignment from human or AI preference pairs |

For detailed breakdowns of how these approaches handle gradients, sharding, and state updates, refer to the child pages.

Sources: [tunix/sft/peft_trainer.py:198-206](), [tunix/sft/dpo/dpo_trainer.py:194-210]()

---

## Summary of Child Pages

### 4.1.1 PeftTrainer Base Class
The `PeftTrainer` class manages the core training loop, JIT-compiled train and evaluation steps, gradient accumulation across micro-batches, loss function evaluations, and optimizer states. For details, see [PeftTrainer Base Class](#4.1.1).

Sources: [tunix/sft/peft_trainer.py:167-399]()

### 4.1.2 DPO and ORPO Training
Preference alignment algorithms optimize models directly on pairs of chosen and rejected completions. `DPOTrainer` and `ORPOTrainer` extend `PeftTrainer` to compute implicit rewards, log probabilities, reference model divergence penalties, and odds ratios. For details, see [DPO and ORPO Training](#4.1.2).

Sources: [tunix/sft/dpo/dpo_trainer.py:140-210]()

### 4.1.3 Training Lifecycle, Hooks, and Extensibility
Tunix provides structured extension points via `TrainingHooks`, `DataHooks`, custom metrics loggers, progress bar integrations, and stateful checkpoint management via Orbax (`CheckpointManager`). For details, see [Training Lifecycle, Hooks, and Extensibility](#4.1.3).

Sources: [tunix/sft/checkpoint_manager.py:124-215](), [tunix/sft/peft_trainer.py:405-472]()

---

# Page: PeftTrainer Base Class

# PeftTrainer Base Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reliability.md](docs/reliability.md)
- [tests/sft/checkpoint_manager_test.py](tests/sft/checkpoint_manager_test.py)
- [tests/sft/peft_trainer_test.py](tests/sft/peft_trainer_test.py)
- [tests/sft/sharding_utils_test.py](tests/sft/sharding_utils_test.py)
- [tunix/rl/trainer.py](tunix/rl/trainer.py)
- [tunix/sft/checkpoint_manager.py](tunix/sft/checkpoint_manager.py)
- [tunix/sft/peft_trainer.py](tunix/sft/peft_trainer.py)
- [tunix/sft/sharding_utils.py](tunix/sft/sharding_utils.py)
- [tunix/sft/utils.py](tunix/sft/utils.py)

</details>



## Purpose and Scope

`PeftTrainer` is the foundational trainer class for supervised fine-tuning (SFT) within Tunix [tunix/sft/peft_trainer.py]() and serves as the underlying engine for preference optimization [tunix/sft/peft_trainer.py]() and reinforcement learning trainers [tunix/rl/trainer.py](). It provides a robust JAX/Flax NNX native execution pipeline [tunix/sft/peft_trainer.py]() supporting parameter-efficient fine-tuning (such as LoRA via `nnx.LoRAParam`) [tunix/sft/peft_trainer.py:](), full fine-tuning (`nnx.Param`) [tunix/sft/peft_trainer.py:](), gradient accumulation [tunix/sft/peft_trainer.py:](), distributed sharding via meshes [tunix/sft/peft_trainer.py:](), checkpoint management via Orbax [tunix/sft/checkpoint_manager.py:](), and asynchronous telemetry logging [tunix/sft/peft_trainer.py:]().

Sources: `[tunix/sft/peft_trainer.py:16-58]`, `[tunix/sft/checkpoint_manager.py:124-150]`, `[tunix/rl/trainer.py:29-52]()`

---

## Core Architecture

### Class Structure and Code Entity Mapping

The following diagram maps high-level conceptual abstractions in the SFT framework to their concrete code entities within `tunix/sft/peft_trainer.py` and supporting modules.

```mermaid
graph TB
    subgraph "Code Entity Space"
        PeftTrainer["PeftTrainer"]
        TrainingConfig["configs.TrainingConfig"]
        TrainingInput["TrainingInput"]
        MetricsBuffer["MetricsBuffer"]
        Model["nnx.Module"]
        Optimizer["nnx.Optimizer"]
        CheckpointMgr["checkpoint_manager.CheckpointManager"]
        MetricsLogger["sft_metrics_logger.MetricsLogger"]
        TrainStep["_train_step"]
        EvalStep["_eval_step"]
    end

    PeftTrainer --> TrainingConfig
    PeftTrainer --> TrainingInput
    PeftTrainer --> MetricsBuffer
    PeftTrainer --> Model
    PeftTrainer --> Optimizer
    PeftTrainer --> CheckpointMgr
    PeftTrainer --> MetricsLogger
    PeftTrainer --> TrainStep
    PeftTrainer --> EvalStep
```

Sources: `[tunix/sft/peft_trainer.py:48-240]`, `[tunix/sft/checkpoint_manager.py:124-150]()`

---

## Configuration System

### TrainingConfig and TrainingInput

Training behavior is governed by `configs.TrainingConfig` (aliased as `TrainingConfig`) [tunix/sft/peft_trainer.py:](), which specifies hyperparameters, evaluation frequency (`eval_every_n_steps`), maximum steps (`max_steps`), and gradient accumulation limits (`gradient_accumulation_steps`).

Model inputs are structured via the `TrainingInput` frozen dataclass:

```python
@flax.struct.dataclass(frozen=True)
class TrainingInput:
  input_tokens: jax.Array | np.ndarray
  input_mask: jax.Array | np.ndarray
  images: jax.Array | np.ndarray | None = None
```

Sources: `[tunix/sft/peft_trainer.py:50-71]`, `[tests/sft/peft_trainer_test.py:125-158]()`

---

## Initialization and Setup

During `PeftTrainer.__init__()`, the trainer detects whether LoRA is active by checking the model graph (`utils.is_lora_enabled`) [tunix/sft/utils.py:](), wraps the optimizer with `optax.MultiSteps` if gradient accumulation is enabled [tunix/sft/peft_trainer.py:](), and initializes an `nnx.Optimizer` targeting either `nnx.LoRAParam` or `nnx.Param` [tunix/sft/peft_trainer.py:](). It also instantiates the `CheckpointManager` forOrbax checkpoint recovery [tunix/sft/checkpoint_manager.py:]() and sets up metrics logging [tunix/sft/peft_trainer.py:]().

Sources: `[tunix/sft/peft_trainer.py:183-252]`, `[tunix/sft/utils.py:73-77]`, `[tunix/sft/checkpoint_manager.py:124-150]()`

---

## Training Pipeline and Data Flow

```mermaid
graph TB
    subgraph "Execution Flow"
        Start["PeftTrainer.train"]
        Prep["_prepare_inputs"]
        Shard["sharding_utils.shard_input"]
        Throttle["InflightThrottler.wait_for_next"]
        Step["_train_step"]
        OptUpdate["optimizer.update"]
        Buf["_buffer_metrics"]
        Checkpt["CheckpointManager.save"]
    end

    Start --> Prep
    Prep --> Shard
    Shard --> Throttle
    Throttle --> Step
    Step --> OptUpdate
    OptUpdate --> Buf
    Buf --> Checkpt
```

Sources: `[tunix/sft/peft_trainer.py:568-699]`, `[tunix/sft/sharding_utils.py:25-74]()`

---

## JIT Compilation Strategy

The trainer compiles the training and evaluation steps using `nnx.jit`. Optimization states are pre-sharded prior to compilation (`_shard_optimizer`) to prevent double-compilation [tunix/sft/peft_trainer.py:](). Argument donation (`donate_argnames`) is employed on `optimizer` and `model` to allow JAX memory buffer reuse [tunix/sft/peft_trainer.py:]().

Sources: `[tunix/sft/peft_trainer.py:349-391]()`

---

## Distributed Training Support

Input data is distributed across the physical mesh using `sharding_utils.shard_input()` [tunix/sft/sharding_utils.py:](). If a mesh is active (`pxla.thread_resources.env.physical_mesh`) [tunix/sft/sharding_utils.py:](), arrays are sharded along the configured `data_sharding_axis` (defaulting to `fsdp`) [tunix/sft/peft_trainer.py:]().

Sources: `[tunix/sft/sharding_utils.py:25-74]`, `[tunix/sft/peft_trainer.py:393-427]()`

---

## Loss Functions

The default loss function (`_default_loss_fn`) computes token-shifted cross-entropy loss with masking [tunix/sft/peft_trainer.py:](). Custom loss functions can be injected via `with_loss_fn(loss_fn, has_aux=True)` to handle auxiliary outputs and custom metrics [tunix/sft/peft_trainer.py:]().

Sources: `[tunix/sft/peft_trainer.py:270-281]`, `[tunix/sft/peft_trainer.py:788-814]()`

---

## Metrics and Logging

Metrics are aggregated asynchronously using `MetricsBuffer` to overlap I/O with compute [tunix/sft/peft_trainer.py:](). Unreduced weighted metrics are safely aggregated via `_weighted_metric_mean` to avoid microbatch-mean bias [tunix/sft/peft_trainer.py:]().

Sources: `[tunix/sft/peft_trainer.py:72-137]`, `[tunix/sft/peft_trainer.py:506-524]()`

---

## Checkpointing System

Checkpoint management is delegated to `CheckpointManager`, which integrates Orbax v1 training APIs (`ocp.training.Checkpointer`) [tunix/sft/checkpoint_manager.py:](). It supports asynchronous writing, retention policies, and restoring parameters or LoRA weights specifically [tunix/sft/checkpoint_manager.py:]().

Sources: `[tunix/sft/checkpoint_manager.py:124-150]`, `[tunix/sft/peft_trainer.py:222-227]()`

---

## Hook System

`PeftTrainer` accepts lifecycle hooks via `TrainingHooks` (`on_train_start`, `on_train_step_start`, `on_train_step_end`, etc.) and data loading hooks via `DataHooks` (`load_next_train_batch`, `load_next_eval_batch`) [tunix/sft/hooks.py]().

Sources: `[tunix/sft/hooks.py:23-76]`, `[tunix/sft/peft_trainer.py:594-621]()`

---

## Gradient Accumulation

Gradient accumulation over multiple micro-steps is managed by `optax.MultiSteps` [tunix/sft/peft_trainer.py:](). Step counters track `iter_steps` (every micro-batch) and `train_steps` (every weight update) [tunix/sft/peft_trainer.py:]().

Sources: `[tunix/sft/peft_trainer.py:191-194]`, `[tunix/sft/peft_trainer.py:712-719]()`

---

## Performance Optimizations

To prevent out-of-memory errors and pipeline stalls, `PeftTrainer` integrates `InflightThrottler` to bound concurrent asynchronous execution [tunix/sft/peft_trainer.py:](), along with initial TFLOPS profiling via `system_metrics_calculator` [tunix/sft/peft_trainer.py:]().

Sources: `[tunix/sft/peft_trainer.py:214-216]`, `[tunix/sft/peft_trainer.py:636-648]()`

---

## Usage Examples

Trainers are instantiated with a model, optimizer, and configuration, and executed via `.train()` [tests/sft/peft_trainer_test.py:](). 

```python
trainer = peft_trainer.PeftTrainer(
    model=model,
    optimizer=optimizer,
    training_config=config
)
trainer.train(train_ds, eval_ds)
```

Sources: `[tests/sft/peft_trainer_test.py:175-188]()`

---

## Extension Points and Common Patterns

Subclasses can override `_train_step`, `_eval_step`, `_post_process_train_step`, and `_post_process_eval_step` [tunix/sft/peft_trainer.py:](). When altering loss functions or input transformation functions, the JIT cache is automatically cleared or can be manually invalidated via `clear_jit_cache()` [tunix/sft/peft_trainer.py:]().

Sources: `[tunix/sft/peft_trainer.py:261-281]`, `[tunix/sft/peft_trainer.py:341-347]()`

---

# Page: DPO and ORPO Training

# DPO and ORPO Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/perf_metrics_TB.png](docs/images/perf_metrics_TB.png)
- [docs/images/perf_metrics_perfetto.png](docs/images/perf_metrics_perfetto.png)
- [docs/metrics.md](docs/metrics.md)
- [tests/sft/dpo/dpo_trainer_test.py](tests/sft/dpo/dpo_trainer_test.py)
- [tests/sft/dpo/orpo_trainer_test.py](tests/sft/dpo/orpo_trainer_test.py)
- [tunix/__init__.py](tunix/__init__.py)
- [tunix/sft/dpo/dpo_trainer.py](tunix/sft/dpo/dpo_trainer.py)

</details>



## Purpose and Scope

This document describes Direct Preference Optimization (DPO) and Odds Ratio Preference Optimization (ORPO) training methods in Tunix, implemented via `DPOTrainer` and `ORPOTrainer` in `[tunix/sft/dpo/dpo_trainer.py]`. These supervised fine-tuning approaches learn from preference data containing pairs of preferred and dispreferred responses without requiring a separate reward model or reinforcement learning training loop.

For information about the base training infrastructure shared by all supervised methods, see [PeftTrainer Base Class](#4.1.1). For reinforcement learning approaches like PPO and GRPO, see [Reinforcement Learning (RL)](#4.2).

Sources: `[tunix/sft/dpo/dpo_trainer.py:1-196]()`

## Overview

DPO and ORPO are preference-based optimization algorithms that directly fine-tune language models on human preference data. Unlike reinforcement learning from human feedback (RLHF), these methods optimize the model policy directly using a closed-form loss function derived from the Bradley-Terry preference model.

| Algorithm | Class Name | Key Characteristic | Reference Model Required |
|-----------|------------|-------------------|-------------------------|
| DPO | `DPOTrainer` | KL-constrained preference optimization | Yes (optional reference model handling) |
| ORPO | `ORPOTrainer` | Odds ratio formulation with combined SFT loss | No |

Both algorithms operate on preference datasets where each example contains a prompt, a chosen (preferred) response, and a rejected (dispreferred) response.

Sources: `[tunix/sft/dpo/dpo_trainer.py:105-200]()`

## Theoretical Foundation and Configuration

### Configuration Dataclasses

Training parameters for both algorithms are encapsulated in `DPOTrainingConfig` (which also serves as `ORPOTrainingConfig` when `algorithm="orpo"`), inheriting from `peft_trainer.TrainingConfig` `[tunix/sft/dpo/dpo_trainer.py:105-139]()`.

```python
@dataclasses.dataclass(slots=True, kw_only=True)
class DPOTrainingConfig(peft_trainer.TrainingConfig):
  algorithm: str = "dpo"  # "dpo" or "orpo"
  beta: float = 0.1  # 𝛽 for KL penalty (DPO only)
  lambda_orpo: float = 0.1  # Weight for preference loss (ORPO only)
  label_smoothing: float = 0.0
  enable_prompt_loss_orpo: bool = True
  average_log_prob_orpo: bool = True
  max_prompt_length: int | None = None
  max_response_length: int | None = None
```

Sources: `[tunix/sft/dpo/dpo_trainer.py:105-139]()`

## Architecture and Implementation

### Core Class Entity Mapping

The relationship between configuration dataclasses, data structures, computation utilities, and trainer classes in the codebase is illustrated below.

```mermaid
graph TB
    subgraph "Code Entity Space: tunix/sft/dpo/dpo_trainer.py"
        DataInput["DataInput<br/>Raw strings & images"]
        TrainingInput["TrainingInput<br/>Tokenized arrays & masks"]
        TrainExample["TrainExample<br/>Processed batch structure"]
        
        DPOTrainingConfig["DPOTrainingConfig / ORPOTrainingConfig<br/>Configuration Dataclass"]
        
        ComputeLogps["compute_logps()<br/>NNX JIT Log Probability Function"]
        
        PeftTrainer["peft_trainer.PeftTrainer<br/>Base Training Loop"]
        
        DPOTrainer["DPOTrainer<br/>Direct Preference Optimization"]
        ORPOTrainer["ORPOTrainer<br/>Odds Ratio Preference Optimization"]
    end
    
    DataInput --> TrainingInput
    TrainingInput --> TrainExample
    DPOTrainingConfig --> DPOTrainer
    DPOTrainingConfig --> ORPOTrainer
    DPOTrainer --> PeftTrainer
    ORPOTrainer --> PeftTrainer
    ComputeLogps --> DPOTrainer
    ComputeLogps --> ORPOTrainer
```

Sources: `[tunix/sft/dpo/dpo_trainer.py:42-200]()`

## Data Format Requirements

### Input Datatypes

Tunix supports two input formats via `DataInput` (for raw strings requiring on-the-fly tokenization) and `TrainingInput` (for pre-tokenized arrays) `[tunix/sft/dpo/dpo_trainer.py:43-91]()`:

- **`DataInput`**: Contains raw `prompts`, `chosen_responses`, `rejected_responses`, and optional `images`.
- **`TrainingInput`**: Contains pre-tokenized fields including `prompt_ids`, `prompt_mask`, `chosen_ids`, `chosen_mask`, `rejected_ids`, and `rejected_mask`.

```mermaid
graph LR
    subgraph "Data Flow"
        Raw["DataInput (Strings)"] --> Tokenizer["TokenizerAdapter"]
        PreTokenized["TrainingInput (Arrays)"] --> Prep["TrainExample Batch"]
        Tokenizer --> Prep
        Prep --> Model["compute_logps()"]
    end
```

Sources: `[tunix/sft/dpo/dpo_trainer.py:43-103]()`, `[tests/sft/dpo/dpo_trainer_test.py:32-88]()`

## Log Probability Computation and Loss Logic

### `compute_logps` Function

The core computation of log probabilities across chosen and rejected completions is handled by the `compute_logps` helper function, decorated with `@nnx.jit` `[tunix/sft/dpo/dpo_trainer.py:140-192]()`. It computes per-token log probabilities using `common.get_per_token_logps` and aggregates them over the completion masks.

```mermaid
graph TB
    subgraph "Log Probability Computation Flow"
        Inputs["compute_logps()<br/>input_ids, positions, attention_mask"]
        TokenLogPs["common.get_per_token_logps()<br/>Per-token log probabilities"]
        Masking["Multiply by completion_mask<br/>and sum across axis=-1"]
        Split["Split batch into<br/>chosen_logps and rejected_logps"]
    end
    
    Inputs --> TokenLogPs
    TokenLogPs --> Masking
    Masking --> Split
```

Sources: `[tunix/sft/dpo/dpo_trainer.py:140-192]()`

## Evaluation Metrics

During training, preference alignment metrics are logged via `MetricsLogger` (`[docs/metrics.md:38-51]()`):

- **`rewards/chosen`**: Average implicit reward for chosen responses.
- **`rewards/rejected`**: Average implicit reward for rejected responses.
- **`rewards/margin`**: Difference (`rewards/chosen - rewards/rejected`).
- **`rewards/accuracy`**: Frequency with which chosen reward exceeds rejected reward.
- **`log_probs/chosen`**: Average log probability of chosen responses under policy.
- **`log_probs/rejected`**: Average log probability of rejected responses under policy.
- **`odds_ratio`** *(ORPO only)*: Average odds ratio between chosen and rejected responses.
- **`sft_loss`** / **`or_loss`** *(ORPO only)*: Component losses of ORPO.

Sources: `[docs/metrics.md:38-51]()`, `[tests/sft/dpo/dpo_trainer_test.py:163-182]()`, `[tests/sft/dpo/orpo_trainer_test.py:149-169]()`

---

# Page: Training Lifecycle, Hooks, and Extensibility

# Training Lifecycle, Hooks, and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/launching.md](docs/launching.md)
- [docs/reliability.md](docs/reliability.md)
- [examples/qlora_llama3_gpu.ipynb](examples/qlora_llama3_gpu.ipynb)
- [tests/sft/checkpoint_manager_test.py](tests/sft/checkpoint_manager_test.py)
- [tests/sft/checkpoint_options_test.py](tests/sft/checkpoint_options_test.py)
- [tests/sft/peft_trainer_test.py](tests/sft/peft_trainer_test.py)
- [tests/sft/sharding_utils_test.py](tests/sft/sharding_utils_test.py)
- [tunix/rl/queue/data_queue.py](tunix/rl/queue/data_queue.py)
- [tunix/rl/trainer.py](tunix/rl/trainer.py)
- [tunix/sft/checkpoint_manager.py](tunix/sft/checkpoint_manager.py)
- [tunix/sft/checkpoint_options.py](tunix/sft/checkpoint_options.py)
- [tunix/sft/hooks.py](tunix/sft/hooks.py)
- [tunix/sft/peft_trainer.py](tunix/sft/peft_trainer.py)
- [tunix/sft/sharding_utils.py](tunix/sft/sharding_utils.py)

</details>



## Purpose and Scope

This document details the training lifecycle within the `PeftTrainer` class (`[tunix/sft/peft_trainer.py]()`), including the execution flow of training and evaluation steps, the hooks system for customizing training behavior (`[tunix/sft/hooks.py]()`), checkpoint management and options (`[tunix/sft/checkpoint_manager.py]()` and `[tunix/sft/checkpoint_options.py]()`), and data sharding utilities (`[tunix/sft/sharding_utils.py]()`). 

For information about the `PeftTrainer` base class architecture and configuration, see [PeftTrainer Base Class](#4.1.1). For algorithm-specific trainers like DPO and ORPO, see [DPO and ORPO Training](#4.1.2). For distributed model sharding strategies (FSDP, TP, DP), see [Configuration and Sharding Strategies](#2.5).

This page focuses on:
- The training loop lifecycle and step execution in `PeftTrainer.train()`
- The hooks interfaces (`TrainingHooks` and `DataHooks`)
- Checkpoint persistence via `CheckpointManager` and policy resolution via `checkpoint_options`
- Data sharding via `shard_input()`
- Metrics buffering and logging during training

---

## Training Loop Architecture

The `PeftTrainer.train()` method implements the core training loop that orchestrates data loading, step execution, evaluation, and checkpointing.

### Training Loop Flow

```mermaid
graph TB
    Start["PeftTrainer.train()"]
    JIT["jit_train_and_eval_step()"]
    InitEval["Run initial evaluation"]
    InitHook["TrainingHooks.on_train_start()"]
    LoopStart["Begin training loop"]
    
    LoadData["DataHooks.load_next_train_batch()"]
    CheckSkip{"Skip batch?"}
    CheckMaxSteps{"Reached max_steps?"}
    
    PrepareInput["_prepare_inputs()"]
    ShardInput["sharding_utils.shard_input()"]
    Throttle["inflight_throttler.wait_for_next()"]
    
    TrainStepStart["TrainingHooks.on_train_step_start()"]
    ExecuteStep["_train_step() (JIT)"]
    BufferMetrics["MetricsBuffer update"]
    PostProcess["_post_process_train_step()"]
    
    IncrIter["Increment _iter_steps"]
    CheckGradAccu{"iter_steps % grad_accum == 0?"}
    IncrTrain["Increment _train_steps"]
    WriteMetrics["_write_train_metrics()"]
    TrainStepEnd["TrainingHooks.on_train_step_end()"]
    
    Checkpoint["CheckpointManager.save()"]
    CheckEval{"Eval step?"}
    RunEval["_eval_step() loop"]
    
    WaitAll["Throttler.wait_for_all()"]
    EndHook["TrainingHooks.on_train_end()"]
    End["Return"]
    
    Start --> JIT
    JIT --> InitEval
    InitEval --> InitHook
    InitHook --> LoopStart
    
    LoopStart --> LoadData
    LoadData --> CheckSkip
    CheckSkip -->|Yes| LoopStart
    CheckSkip -->|No| CheckMaxSteps
    CheckMaxSteps -->|Yes| WaitAll
    CheckMaxSteps -->|No| PrepareInput
    
    PrepareInput --> ShardInput
    ShardInput --> Throttle
    Throttle --> TrainStepStart
    
    TrainStepStart --> ExecuteStep
    ExecuteStep --> BufferMetrics
    BufferMetrics --> PostProcess
    PostProcess --> IncrIter
    
    IncrIter --> CheckGradAccu
    CheckGradAccu -->|No| LoopStart
    CheckGradAccu -->|Yes| IncrTrain
    IncrTrain --> WriteMetrics
    WriteMetrics --> TrainStepEnd
    TrainStepEnd --> Checkpoint
    
    Checkpoint --> CheckEval
    CheckEval -->|Yes| RunEval
    CheckEval -->|No| LoopStart
    RunEval --> LoopStart
    
    LoadData -->|StopIteration| WaitAll
    WaitAll --> EndHook
    EndHook --> End
```

Sources: `[tunix/sft/peft_trainer.py:548-688]()`

### Step Counting: `train_steps` vs `iter_steps`

The trainer maintains two step counters with distinct meanings:

| Counter | Description | Increment Condition |
|---------|-------------|-------------------|
| `_iter_steps` | Number of times the training loop has executed | After every batch processed `[tunix/sft/peft_trainer.py:658-665]()` |
| `_train_steps` | Number of model parameter updates | After gradient accumulation completes `[tunix/sft/peft_trainer.py:658-665]()` |

When `gradient_accumulation_steps=N`:
- `_iter_steps` increments N times for each model update
- `_train_steps` increments once every N iterations
- `_train_steps = _iter_steps // gradient_accumulation_steps`

This distinction is critical for:
- **Checkpoint restoration**: Resume from `_iter_steps` to skip already-trained batches `[tunix/sft/peft_trainer.py:226-233]()`
- **Max steps enforcement**: Stop when `_train_steps >= max_steps` `[tunix/sft/peft_trainer.py:608-612]()`
- **Evaluation scheduling**: Evaluate every N `_train_steps` `[tunix/sft/peft_trainer.py:676-679]()`
- **Metrics logging**: Log at `_train_steps` granularity `[tunix/sft/peft_trainer.py:488]()`

Sources: `[tunix/sft/peft_trainer.py:216-217]()`, `[tunix/sft/peft_trainer.py:231-233]`, `[tunix/sft/peft_trainer.py:658-665]()`

---

## Training and Evaluation Step Execution

### Step Function Creation and JIT Compilation

The trainer creates and JIT-compiles step functions through the `jit_train_and_eval_step()` method (`[tunix/sft/peft_trainer.py:339-387]()`).

**Key implementation details:**
1. **Optimizer sharding**: Before JIT compilation, optimizer states are explicitly sharded via `_shard_optimizer()` to avoid double compilation `[tunix/sft/peft_trainer.py:347-363]()`.
2. **Donation strategy**: The `optimizer` argument is donated using `donate_argnames` to avoid memory copies `[tunix/sft/peft_trainer.py:384]()`.
3. **Caching**: Compiled functions are cached in `_jitted_train_step_fn` and `_jitted_eval_step_fn` `[tunix/sft/peft_trainer.py:381-386]()`.

Sources: `[tunix/sft/peft_trainer.py:339-387]()`

### Train Step Function

The `_train_step()` method executes a single training iteration (`[tunix/sft/peft_trainer.py:300-327]()`):
- When LoRA is enabled, gradients are computed only with respect to `nnx.LoRAParam` `[tunix/sft/peft_trainer.py:318]()`.
- Otherwise, gradients are computed for all `nnx.Param` `[tunix/sft/peft_trainer.py:200]()`.
- Loss functions returning auxiliary data via `has_aux=True` pass outputs to `_post_process_train_step()` `[tunix/sft/peft_trainer.py:274]`, `[tunix/sft/peft_trainer.py:393-395]()`.

Sources: `[tunix/sft/peft_trainer.py:300-327]()`

---

## Hooks System

Hooks provide extension points for customizing training behavior without modifying the trainer core.

### TrainingHooks Interface

The `TrainingHooks` abstract base class (`[tunix/sft/hooks.py:25-65]()`) defines lifecycle callbacks:

| Hook Method | Invocation Point | Parameters | Purpose |
|-------------|------------------|------------|---------|
| `on_train_start` | Before training loop begins | `train_ctx` | Initialize external systems, logging |
| `on_train_end` | After training loop completes | `train_ctx` | Cleanup, final logging |
| `on_train_step_start` | Before each training step | `train_ctx` | Pre-step profiling, synchronization |
| `on_train_step_end` | After each training step | `train_ctx, train_step, train_loss` | Log custom metrics, update progress |
| `on_eval_step_start` | Before each eval step | `train_ctx` | Pre-evaluation setup |
| `on_eval_step_end` | After eval loop completes | `train_ctx, eval_loss` | Post-evaluation processing |

Sources: `[tunix/sft/hooks.py:25-65]()`

### DataHooks Interface

The `DataHooks` abstract base class (`[tunix/sft/hooks.py:67-77]()`) enables custom data loading:
- `load_next_train_batch(train_ctx)`: Loads the next batch for training `[tunix/sft/hooks.py:70-72]()`.
- `load_next_eval_batch(train_ctx)`: Loads the next batch for evaluation `[tunix/sft/hooks.py:75-77]()`.

Sources: `[tunix/sft/hooks.py:67-78]`, `[tunix/sft/peft_trainer.py:588-603]()`

---

## Checkpoint Management and Options

Tunix integrates Orbax V1 checkpointing through `CheckpointManager` (`[tunix/sft/checkpoint_manager.py:124-150]()`) and structured options via `checkpoint_options` (`[tunix/sft/checkpoint_options.py:53-134]()`).

### Checkpoint Subsystem Architecture

```mermaid
graph TB
    Trainer["PeftTrainer"] --> CM["CheckpointManager<br/>(tunix/sft/checkpoint_manager.py)"]
    CM --> Opts["CheckpointingOptions / TunixCheckpointingOptions<br/>(tunix/sft/checkpoint_options.py)"]
    Opts --> Resolve["resolve_checkpointing_defaults()"]
    CM --> Ocp["ocp.training.Checkpointer"]
    Ocp --> Async["ocp.Context (AsyncOptions & Pathways)"]
    CM --> Save["save_checkpointables_async()"]
    CM --> Restore["maybe_restore()"]
```

Sources: `[tunix/sft/checkpoint_manager.py:124-185]`, `[tunix/sft/checkpoint_options.py:53-134]()`

### Checkpoint Options and Policies

The `checkpoint_options` module defines the `CheckpointingOptions` protocol and `TunixCheckpointingOptions` dataclass (`[tunix/sft/checkpoint_options.py:53-95]()`). 
- **`save_decision_policy`**: Determines when checkpoints are saved (e.g., `ContinuousCheckpointingPolicy` or `FixedIntervalPolicy`) `[tunix/sft/checkpoint_options.py:62-64]`, `[tunix/sft/checkpoint_options.py:104-106]()`.
- **`preservation_policy`**: Defines checkpoint retention (e.g., `LatestN(n=3)`) `[tunix/sft/checkpoint_options.py:67-69]`, `[tunix/sft/checkpoint_options.py:107]()`.
- **`enable_async_checkpointing`**: Controls asynchronous checkpointing via Orbax `[tunix/sft/checkpoint_options.py:77-79]()`.
- **`resolve_checkpointing_defaults()`**: Handles backwards compatibility for legacy v0 `CheckpointManagerOptions` (`save_interval_steps`, `max_to_keep`) and maps them to Orbax V1 policies `[tunix/sft/checkpoint_options.py:132-186]()`.

Sources: `[tunix/sft/checkpoint_options.py:1-186]`, `[tests/sft/checkpoint_options_test.py:24-111]()`

---

## Data Sharding

Data sharding distributes input batches across devices for parallel processing, complementing model parameter sharding (FSDP/TP/DP).

### `shard_input()` Function

The `shard_input()` function in `sharding_utils` (`[tunix/sft/sharding_utils.py:25-74]()`) handles data distribution across devices using the active physical mesh `[tunix/sft/sharding_utils.py:38-40]()`. It avoids redundant resharding by checking if input arrays already match the target `PartitionSpec` and mesh `[tunix/sft/sharding_utils.py:45-55]()`.

Sources: `[tunix/sft/sharding_utils.py:25-74]()`

---

## Metrics Buffering and Logging

The trainer uses a two-stage metrics collection system: buffering during gradient accumulation, then logging when model updates occur (`[tunix/sft/peft_trainer.py:108-137]()`, `[tunix/sft/peft_trainer.py:461-497]()`).

### Trainer Metrics Extension
The `Trainer` class in `tunix.rl.trainer` (`[tunix/rl/trainer.py:29-116]`) extends `PeftTrainer` to buffer and display RL-specific auxiliary metrics (e.g., `reward_mean`, `kl_divergence`) using custom aggregation callables `[tunix/rl/trainer.py:66-92]()`.

Sources: `[tunix/sft/peft_trainer.py:108-137]`, `[tunix/rl/trainer.py:29-115]()`

---

# Page: Reinforcement Learning (RL)

# Reinforcement Learning (RL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/rl/grpo/grpo_learner_test.py](tests/rl/grpo/grpo_learner_test.py)
- [tests/rl/ppo/ppo_helpers_test.py](tests/rl/ppo/ppo_helpers_test.py)
- [tests/rl/ppo/ppo_learner_test.py](tests/rl/ppo/ppo_learner_test.py)
- [tests/rl/rl_cluster_test.py](tests/rl/rl_cluster_test.py)
- [tests/rl/rl_learner_test.py](tests/rl/rl_learner_test.py)
- [tests/rl/rl_utils_test.py](tests/rl/rl_utils_test.py)
- [tunix/rl/grpo/grpo_learner.py](tunix/rl/grpo/grpo_learner.py)
- [tunix/rl/ppo/ppo_learner.py](tunix/rl/ppo/ppo_learner.py)
- [tunix/rl/rl_cluster.py](tunix/rl/rl_cluster.py)
- [tunix/rl/rl_learner.py](tunix/rl/rl_learner.py)
- [tunix/rl/utils.py](tunix/rl/utils.py)

</details>



## Purpose and Scope

Tunix provides a JAX-native reinforcement learning (RL) post-training framework designed for large language models. The RL stack coordinates distributed model execution across multiple device meshes, orchestrates trajectory collection through modular rollout engines, and executes policy optimization algorithms. 

As a parent page, this document provides a high-level architectural overview of the RL subsystem. Detailed technical breakdowns are delegated to the child pages:
- [RLCluster Architecture and Model Management](#4.2.1)
- [GRPO and PPO Learners](#4.2.2)
- [Advanced RL Algorithms](#4.2.3)
- [RLLearner Base and Training Orchestration](#4.2.4)
- [Rollout and Inference Workers](#4.2.5)
- [RL Utilities and Reward Management](#4.2.6)

Sources: [tunix/rl/rl_cluster.py:15-86](), [tunix/rl/grpo/grpo_learner.py:133-143]()

---

## Architecture Overview

The RL framework connects high-level algorithm learners (`RLLearner`, `GRPOLearner`, `PPOLearner`) with cluster orchestration (`RLEngine`, `ClusterConfig`) and execution workers. 

```mermaid
graph TB
    subgraph "Algorithm Layer"
        GRPOLearner["GRPOLearner"]
        PPOLearner["PPOLearner"]
        RLLearner["RLLearner"]
    end
    
    subgraph "Orchestration Layer"
        RLEngine["RLEngine / RLCluster"]
        ClusterConfig["ClusterConfig"]
        RLTrainingConfig["RLTrainingConfig"]
    end
    
    subgraph "Worker Layer"
        InferenceWorker["InferenceWorker"]
        VanillaRollout["vanilla_rollout"]
    end
    
    GRPOLearner --> RLLearner
    PPOLearner --> RLLearner
    RLLearner --> RLEngine
    ClusterConfig --> RLEngine
    RLTrainingConfig --> RLEngine
    RLEngine --> InferenceWorker
    RLEngine --> VanillaRollout

    style RLEngine fill:#f9f9f9
    style RLLearner fill:#f9f9f9
```

Sources: [tunix/rl/rl_cluster.py:73-144](), [tunix/rl/rl_learner.py:54-95](), [tunix/rl/grpo/grpo_learner.py:133-143](), [tunix/rl/ppo/ppo_learner.py:118-131]()

---

## Sub-Topics and Child Pages

### 4.2.1 RLCluster Architecture and Model Management
The `RLEngine` (aliased as `RLCluster`) manages the lifecycle and device mesh placement for `Role.ACTOR`, `Role.CRITIC`, `Role.REFERENCE`, `Role.REWARD`, and `Role.ROLLOUT` models. It supports both colocated and disaggregated distributed topologies, handling model weight synchronization and CPU offloading where applicable.

For details, see [RLCluster Architecture and Model Management](#4.2.1).

Sources: [tunix/rl/rl_cluster.py:73-144](), [tests/rl/rl_cluster_test.py:55-57]()

### 4.2.2 GRPO and PPO Learners
Tunix implements Group Relative Policy Optimization (`GRPOLearner`) and Proximal Policy Optimization (`PPOLearner`). `GRPOLearner` eliminates the need for a critic model by computing group-relative advantages across multiple generations, whereas `PPOLearner` utilizes Generalized Advantage Estimation (GAE) alongside a value network.

For details, see [GRPO and PPO Learners](#4.2.2).

Sources: [tunix/rl/grpo/grpo_learner.py:133-143](), [tunix/rl/ppo/ppo_learner.py:118-131]()

### 4.2.3 Advanced RL Algorithms
The framework supports specialized reinforcement learning variations such as GSPO-Token, DAPO, and Dr.GRPO. These variants integrate with `algo_core` and function registries to customize loss aggregation, divergence penalties, and per-token importance sampling.

For details, see [Advanced RL Algorithms](#4.2.3).

Sources: [tunix/rl/grpo/grpo_learner.py:48-89](), [tunix/rl/function_registry.py:1-40]()

### 4.2.4 RLLearner Base and Training Orchestration
`RLLearner` serves as the abstract base class orchestrating the training loop, micro-batching, data queue management, sequence packing budgets, and step synchronization between rollout collection and gradient updates.

For details, see [RLLearner Base and Training Orchestration](#4.2.4).

Sources: [tunix/rl/rl_learner.py:54-163](), [tests/rl/rl_learner_test.py:21-78]()

### 4.2.5 Rollout and Inference Workers
Rollout generation and inference workers bridge text generation backends (`VanillaRollout`, `VllmRollout`, `SglangJaxRollout`) with the training cluster. They manage trajectory collection, KV cache sizing, and reference log-probability computations.

For details, see [Rollout and Inference Workers](#4.2.5).

Sources: [tunix/rl/rl_cluster.py:96-144](), [tunix/rl/inference/inference_worker.py:1-50]()

### 4.2.6 RL Utilities and Reward Management
Reward management utilities handle reward function registration, batch execution, sequence evaluation metrics, weight sharing detection (`is_sharing_backbone`), and memory placement (`put_params_on_memory_kind`).

For details, see [RL Utilities and Reward Management](#4.2.6).

Sources: [tunix/rl/utils.py:112-132](), [tunix/rl/utils.py:207-223](), [tunix/rl/reward_manager.py:1-40]()

---

# Page: RLCluster Architecture and Model Management

# RLCluster Architecture and Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/rl/grpo/grpo_learner_test.py](tests/rl/grpo/grpo_learner_test.py)
- [tests/rl/ppo/ppo_helpers_test.py](tests/rl/ppo/ppo_helpers_test.py)
- [tests/rl/ppo/ppo_learner_test.py](tests/rl/ppo/ppo_learner_test.py)
- [tests/rl/rl_cluster_test.py](tests/rl/rl_cluster_test.py)
- [tests/rl/rl_learner_test.py](tests/rl/rl_learner_test.py)
- [tests/rl/rl_utils_test.py](tests/rl/rl_utils_test.py)
- [tunix/cli/grpo_vllm_main.py](tunix/cli/grpo_vllm_main.py)
- [tunix/rl/grpo/grpo_learner.py](tunix/rl/grpo/grpo_learner.py)
- [tunix/rl/ppo/ppo_learner.py](tunix/rl/ppo/ppo_learner.py)
- [tunix/rl/reshard.py](tunix/rl/reshard.py)
- [tunix/rl/rl_cluster.py](tunix/rl/rl_cluster.py)
- [tunix/rl/rl_learner.py](tunix/rl/rl_learner.py)
- [tunix/rl/utils.py](tunix/rl/utils.py)

</details>



## Purpose and Scope

This page documents `RLCluster` (also known as `RLEngine`), the central orchestration component in Tunix for reinforcement learning (RL) training. `RLCluster` is responsible for managing multiple model instances, each playing a distinct role in the RL training pipeline — such as actor, critic, reference, reward, and rollout models — distributing them across device meshes, and coordinating their interactions.

This documentation covers:

- Definitions and responsibilities of each model role
- Role-to-mesh mappings enabling flexible distributed executions
- Model loading, resharding, and initialization flows
- Backbone sharing optimizations between colocated model roles
- CPU offloading strategies to optimize memory usage
- Weight synchronization across models, especially actor and rollout
- Public APIs for generation, training, inference, and metrics logging
- Execution patterns supported by `RLCluster`

For algorithmic integration (e.g., GRPO, PPO learners) and rollout/inference workers, see related sections [GRPO and PPO Learners](#4.2.2) and [Rollout and Inference Workers](#4.2.5).

**Sources:** [tunix/rl/rl_cluster.py:15-184](), [tunix/rl/rl_cluster.py:186-265](), [tunix/rl/utils.py:94-114](), [tests/rl/rl_cluster_test.py:42-488]()

---

## Overview

`RLCluster` acts as a client-facing abstraction that manages the lifecycle and execution of multiple neural network models with distinct roles within an RL training workflow. It supports various device mesh mappings, enabling either colocated or distributed deployments for these roles.

Key functionalities:

- **Model orchestration:** Loads and shards actor, critic, reference, reward, and rollout models according to assigned meshes.
- **Backbone sharing:** Optimizes memory by enabling shared parameters between models in certain configurations, especially for LoRA-adapted networks.
- **Resource management:** Supports CPU offloading and efficient transfer of model weights.
- **Execution orchestration:** Initializes specialized components (trainers, rollout engines, inference workers) and manages their intercommunication.
- **Public APIs:** Provides unified interfaces for generation, model updates, inference calls, and metrics collection.

### Initialization Flow of RLCluster

```mermaid
graph TD
    Init["RLCluster.__init__()"] --> LoadModels["Load all role models"]
    LoadModels --> Actor["Load actor on ACTOR mesh"]
    LoadModels --> Critic["Load critic on CRITIC mesh"]
    LoadModels --> Reference["Load reference on REFERENCE mesh"]
    LoadModels --> Rollout["Load rollout on ROLLOUT mesh"]
    LoadModels --> Reward["Load reward on REWARD mesh"]

    Actor --> CheckSharing["Initialize backbone sharing map"]
    Reference --> CheckSharing
    Rollout --> CheckSharing

    CheckSharing --> InitTrainers["Initialize trainer(s)"]
    CheckSharing --> InitRollout["Initialize rollout engine"]
    CheckSharing --> InitInference["Initialize inference worker"]
    
    InitTrainers --> Ready["Ready for training"]
    InitRollout --> Ready
    InitInference --> Ready
```

**Sources:** [tunix/rl/rl_cluster.py:186-265]()

---

## Model Roles and Role-to-Mesh Mapping

`RLCluster` distinguishes models by their role in RL training, each potentially deployed on distinct device meshes for performance and scaling.

### Role Definitions

| Role       | Purpose                      | Training Status            | Description                                           |
|------------|------------------------------|---------------------------|-------------------------------------------------------|
| `ACTOR`    | Policy model                 | Yes                       | The primary trainable policy network                   |
| `CRITIC`   | Value function approximator | Yes (PPO only)            | Estimates state values for advantage calculations      |
| `REFERENCE`| Frozen policy baseline       | No                        | Used to calculate KL-divergence penalties              |
| `REWARD`   | Reward model                 | No                        | Computes scalar rewards from completions               |
| `ROLLOUT`  | Rollout/generation policy   | No                        | Generates candidate responses during training          |

```mermaid
graph TB
    subgraph "RLCluster Model Roles"
        Actor["ACTOR<br/>Role.ACTOR"]
        Critic["CRITIC<br/>Role.CRITIC"]
        Reference["REFERENCE<br/>Role.REFERENCE"]
        Reward["REWARD<br/>Role.REWARD"]
        Rollout["ROLLOUT<br/>Role.ROLLOUT"]
    end
```

### Role-to-Mesh Mapping

The `ClusterConfig.role_to_mesh` dictionary defines the device mesh assignment for each role, allowing flexible distributed topologies.

Example:

```python
role_to_mesh = {
    Role.ACTOR: actor_mesh,
    Role.REFERENCE: actor_mesh,
    Role.CRITIC: actor_mesh,
    Role.ROLLOUT: rollout_mesh,
}
```

- If two roles share the same mesh, they can potentially share model backbones.
- Disaggregated setups can dedicate separate meshes to trainer and rollout tasks.

**Sources:** [tunix/rl/rl_cluster.py:141-182](), [tunix/rl/rl_cluster.py:273-296]()

---

## Configuration Classes

`RLCluster` and its components are configured through two primary dataclasses:

### ClusterConfig

| Field                     | Type                              | Description                                                           |
|---------------------------|----------------------------------|-----------------------------------------------------------------------|
| `role_to_mesh`            | `dict[Role, Mesh]`                | Maps each role to a JAX device mesh                                   |
| `role_to_logical_axis_rule`| `dict[Role, LogicalRules]` or None| Logical axis rules for mapping logical to physical device axes        |
| `rollout_engine`          | `str` or subtype of `BaseRollout`| Rollout backend engine to use (e.g., "vanilla", "vllm", "sglang_jax") |
| `offload_to_cpu`          | `bool`                           | Whether to offload models to CPU memory between computations          |
| `training_config`         | `RLTrainingConfig`               | Hyperparameters for training and optimization                         |
| `rollout_config`          | `RolloutConfig` or dict          | Rollout generation parameters, can be per-mode                        |

### RLTrainingConfig

Extends PEFT training config with RL-specific batch settings:

| Field                        | Type                                   | Description                                            |
|------------------------------|---------------------------------------|--------------------------------------------------------|
| `actor_optimizer`            | `optax.GradientTransformation`        | Optimizer for the actor model                           |
| `critic_optimizer`           | `optax.GradientTransformation` or None| Optimizer for critic model (PPO)                        |
| `mini_batch_size`            | `int` or None                         | Mini-batch size for optimizer updates                   |
| `train_micro_batch_size`     | `int` or None                         | Micro-batch size for training steps                      |
| `rollout_micro_batch_size`   | `int` or None                         | Micro-batch size for rollout/generation                  |
| `compute_logps_micro_batch_size` | `int` or None                   | Micro-batch size for log probability calculation        |

Gradient accumulation steps are automatically derived:
`gradient_accumulation_steps = mini_batch_size // train_micro_batch_size`

**Sources:** [tunix/rl/rl_cluster.py:81-139](), [tunix/rl/rl_cluster.py:141-182]()

---

## Model Lifecycle Management

### Model Loading and Resharding

`RLCluster._load_model()` is responsible for loading a model or resharding it to a target mesh, supporting three primary cases:

- If the model is already an `nnx.Module` on the target mesh, no reshard is performed.
- If the model is an `nnx.Module` on a different mesh, resharding to the target mesh occurs.
- If the model input is a path (string), loading from checkpoint is planned (not yet implemented).

Data type casting and optional CPU offloading are applied after loading/rescaling.

```mermaid
graph TD
    LoadModel["_load_model(model_or_path, target_mesh)"]
    LoadModel --> CheckType{"Is nnx.Module or str?"}
    CheckType -->|"nnx.Module"| CheckMesh["Is on target mesh?"]
    CheckType -->|"str"| NotImplemented["Raise NotImplementedError"]
    CheckMesh -->|"Yes"| MaybeOffload["Offload if configured"]
    CheckMesh -->|"No"| Reshard["Reshard model to target mesh"]
    Reshard --> CastType["Cast to rollout data_type (if any)"]
    CastType --> MaybeOffload
    MaybeOffload --> ReturnModel["Return loaded model instance"]
```

The resharding uses `reshard.reshard_pytree()` to transfer parameters while preserving parameter partitioning specs and memory location.

**Sources:** [tunix/rl/rl_cluster.py:298-357]()

---

### Backbone Sharing Optimization

When using LoRA fine-tuning adapters, `RLCluster` can share the base backbone weights between the actor and reference models if colocated on the same device mesh, saving memory substantially.

The sharing map is stored in `_backbone_sharing_map` and built during initialization:

- Actor and rollout share backbone if colocated on the same mesh.
- Actor and reference share backbone if LoRA is enabled and colocated.
- Sharing relations are transitively propagated.

```mermaid
graph TB
    InitSharing["_init_backbone_sharing_map()"]
    InitSharing --> ActorRolloutMesh["Actor mesh == Rollout mesh?"]
    ActorRolloutMesh -->|"Yes"| AddActorRollout["Add rollout to actor's sharing list"]
    ActorRolloutMesh -->|"No"| CheckLoRA
    AddActorRollout --> CheckLoRA["Actor is LoRA-enabled?"]
    CheckLoRA -->|"Yes"| ActorRefMesh["Actor mesh == Reference mesh?"]
    CheckLoRA -->|"No"| Done
    ActorRefMesh -->|"Yes"| AddActorRef["Add reference to actor's sharing list"]
    ActorRefMesh -->|"No"| Done
    AddActorRef --> Propagate["Propagate sharing map transitively"]
    Propagate --> Done["Complete backbone sharing map"]
```

`RLCluster._update_models_sharing_weights()` is used to update all models sharing the backbone weights once the actor is updated.

**Note:** LoRA adapter parameters themselves are never shared between models — only the base backbone weights.

**Sources:** [tunix/rl/rl_cluster.py:160-183](), [tunix/rl/utils.py:125-133](), [tunix/rl/rl_cluster.py:540-573]()

---

### CPU Offloading

To reduce GPU/TPU memory pressure, `RLCluster` supports offloading model weights to CPU memory (specifically pinned host memory) between computations.

- Methods `_maybe_load_model_from_cpu()` and `_maybe_offload_model_to_cpu()` handle transfers before and after model usage.
- `_put_model_on_memory_kind()` performs low-level device/host memory relocation.
- Backbone sharing is respected by updating all shared copies together upon transfer.

This feature is controlled by the `offload_to_cpu` flag in `ClusterConfig`.

**Sources:** [tunix/rl/rl_cluster.py:533-586]()

---

## Execution Patterns

`RLCluster` supports flexible deployment topologies that trade off memory and communication costs:

### 1. Colocated

All models run on the **same single mesh**.

- All models fully share the device resource pool.
- Maximum memory use but zero inter-mesh communication.
- Actor, rollout, and reference can share backbones when appropriate.

```mermaid
graph LR
    subgraph "Single Mesh"
      Actor["ACTOR"]
      Reference["REFERENCE"]
      Rollout["ROLLOUT"]
      Critic["CRITIC"]
    end

    Actor -.->|"sharing backbone"| Reference
    Actor -.->|"shared weights"| Rollout
```

### 2. Disaggregated-2

Trainer roles (actor, reference, critic) colocated on one mesh; rollout on a separate mesh.

- Enables asynchronous overlap of training and rollout.
- Rollout can be done on specialized hardware optimized for generation.
- Synchronization between actor and rollout through explicit weight sync.

```mermaid
graph TB
    subgraph TrainerMesh
      Actor["ACTOR"]
      Reference["REFERENCE"]
      Critic["CRITIC"]
    end
    
    subgraph RolloutMesh
      Rollout["ROLLOUT"]
    end
    
    Actor -->|"sync_weights()"| Rollout
```

### 3. Disaggregated-3

Each model role is isolated on a distinct mesh for maximum parallelism.

- Actor and critic meshes separated from reference and rollout.
- Useful when reference model differs in size or sharding requirements.
- Highest communication overhead, but maximum hardware utilization.

```mermaid
graph TB
    subgraph TrainerMesh
      Actor["ACTOR"]
      Critic["CRITIC"]
    end

    subgraph ReferenceMesh
      Reference["REFERENCE"]
    end

    subgraph RolloutMesh
      Rollout["ROLLOUT"]
    end

    Actor -->|"sync_weights()"| Rollout
```

**Sources:** [tunix/rl/rl_cluster.py:266-296](), [tunix/rl/rl_learner.py:106-122]()

---

## Weight Synchronization

The `sync_weights()` method propagates updated actor parameters to the rollout model for generation consistency.

- Applies filters based on LoRA usage to reduce transferred parameters (only `LoRAParam` or full `Param`).
- On non-TPU/GPU backends, JAX transfer guards are enabled to detect unintended host-device synchronization.
- Skips synchronization if actor and rollout share the same weights (colocated without LoRA).

```mermaid
sequenceDiagram
    participant Learner as RLLearner
    participant Cluster as RLCluster
    participant ActorTrainer as actor_trainer
    participant Rollout as rollout
    
    Learner->>Cluster: sync_weights()
    Cluster->>ActorTrainer: get actor model parameters
    ActorTrainer-->>Cluster: parameters (filtered by LoRA or full)
    Cluster->>Rollout: update rollout model parameters
    Rollout->>Rollout: update parameters live
    Cluster->>Learner: confirmation, increment global_steps
```

**Sources:** [tunix/rl/rl_cluster.py:930-952](), [tunix/rl/rl_learner.py:106-112]()

---

## Public API

### Generating Text Through Rollout Model

```python
def generate(
    prompts: list[str] | list[list[dict[str, str]]],
    apply_chat_template: bool = False,
    mode: Mode = Mode.TRAIN,
    micro_batch_size: int | None = None,
) -> base_rollout.RolloutOutput
```

- Applies optional chat templates on prompts.
- Loads rollout model from CPU host memory if offloaded.
- Runs the rollout engine's generate function in micro-batches.
- Returns concatenated outputs.
- Offloads model back to CPU after generation.

### Training Update Calls

```python
def update_actor(
    train_ds: Iterable[Mapping[str, Any]],
    eval_ds: Iterable[Mapping[str, Any]] | None = None,
    skip_jit: bool = False,
) -> dict
```

```python
def update_critic(
    train_ds: Iterable[Mapping[str, Any]],
    eval_ds: Iterable[Mapping[str, Any]] | None = None,
    skip_jit: bool = False,
) -> dict
```

- Manage mesh context and model load/offload.
- Produce updated training results.
- Delegate most work to respective `actor_trainer` and `critic_trainer`.

### Inference API

Methods to compute various per-token or sequence-level quantities:

- `get_ref_per_token_logps`: Compute log probabilities from the frozen reference model.
- `get_old_per_token_logps`: Compute log probabilities from the rollout policy.
- `get_values`: Obtain value function estimates from the critic (PPO only).
- `get_rewards`: Score completions with the reward model.

These methods automatically handle:

- Offloading models to device if needed
- Mesh and logical axis rules context management
- Micro-batching input tokens for memory efficiency

Example synopsis for `get_ref_per_token_logps`:

```python
def get_ref_per_token_logps(
    prompt_tokens, completion_tokens, pad_id, eos_id,
    micro_batch_size=None, completion_mask=None
) -> jax.Array
```

**Sources:** [tunix/rl/rl_cluster.py:732-987]()

---

## Metrics and Performance Management

### Metrics Buffering

`RLCluster` buffers training and evaluation metrics separately using lists of `MetricsBuffer` objects.

- `buffer_metrics()` appends metric snapshots to buffers.
- Metrics are flushed/logged when global training step increments to avoid premature logging.
- `buffer_metrics_async()` supports asynchronous multi-step buffering.

### Performance Tracing

When provided with `perf_config`, `RLCluster` initializes `PerfTracer` instances which trace code execution spans, device placement, and timing.

```python
with self._perf.span("rollout", devices) as span:
    outputs = self.rollout.generate(...)
    span.device_end([output.logits for output in outputs])
```

Traces can be exported for profiling.

### Logical Axis Rules Context Manager

Operations on models that use flax's logical partitioning rules are wrapped in a context manager to install the correct logical axis mappings per role:

```python
with self._get_logical_axis_rules_cm(Role.REFERENCE):
    # Model eval or inference calls
    ...
```

This mechanism ensures the correct sharding annotations and physical mesh mapping during computations.

**Sources:** [tunix/rl/rl_cluster.py:640-730](), [tunix/rl/rl_cluster.py:989-1009]()

---

## Summary

`RLCluster` (aliased as `RLEngine`) delivers a comprehensive, modular system managing all RL training components in Tunix:

- Role-driven model abstractions let multiple models coexist and be scheduled on flexible device meshes.
- Backbone sharing and CPU offloading conserve precious HBM memory.
- Support for several rollout backends enables varied generation strategies.
- Explicit synchronization API separates training updates from rollout usage.
- Extensive use of micro-batching for memory and compute efficiency.
- Rich public APIs expose model generation, inference, training update, and metrics collection.

This architecture enables Tunix RL algorithms like GRPO and PPO to operate at scale across TPU pods or multi-node GPU clusters, providing a clean separation between algorithm logic and distributed model management.

---

# Maps from Natural Language to Code Entities

### RLCluster Architecture Overview

```mermaid
graph LR
    RLCluster["RLCluster / RLEngine<br/> (tunix.rl.rl_cluster.RLEngine)"]
    ActorModel["Actor Model<br/> (actor parameter, nnx.Module or str)"]
    CriticModel["Critic Model<br/> (critic parameter)"]
    ReferenceModel["Reference Model<br/> (reference parameter)"]
    RewardModel["Reward Model<br/> (reward parameter)"]
    RolloutModel["Rollout Model<br/> (rollout_actor field in RLEngine)"]
    MeshMapping["role_to_mesh mapping<br/> (ClusterConfig.role_to_mesh)"]
    BackboneMap["Backbone Sharing Map<br/> (_backbone_sharing_map)"]
    TrainerActor["actor_trainer instance"]
    TrainerCritic["critic_trainer instance"]
    RolloutEngine["rollout attribute: BaseRollout implementation"]
    InferenceWorker["inference_worker attribute<br/> (e.g., InferenceWorker class)"]
    SyncWeights["sync_weights() method"]

    ActorModel --> RLCluster
    CriticModel --> RLCluster
    ReferenceModel --> RLCluster
    RewardModel --> RLCluster
    MeshMapping --> RLCluster
    BackboneMap --> RLCluster
    RolloutModel --> RLCluster

    RLCluster --> TrainerActor
    RLCluster --> TrainerCritic
    RLCluster --> RolloutEngine
    RLCluster --> InferenceWorker

    TrainerActor --> SyncWeights
    SyncWeights --> RolloutModel
```

### Model Roles and Roles-to-Mesh

```mermaid
graph TB
    subgraph "Roles (tunix.rl.datatypes.Role)"
        ACTOR["Role.ACTOR"]
        CRITIC["Role.CRITIC"]
        REFERENCE["Role.REFERENCE"]
        REWARD["Role.REWARD"]
        ROLLOUT["Role.ROLLOUT"]
    end
    subgraph "Cluster Configuration (tunix.rl.configs.ClusterConfig)"
        RoleToMesh["role_to_mesh dict"]
        RolloutEngine["rollout_engine field"]
    end
    ModelLoading["_load_model(...) method in rl_cluster.py"]
    Sharing["_init_backbone_sharing_map()"]
    SyncMethod["sync_weights()"]

    ACTOR --> RoleToMesh
    CRITIC --> RoleToMesh
    REFERENCE --> RoleToMesh
    REWARD --> RoleToMesh
    ROLLOUT --> RoleToMesh

    ClusterConfig --> ModelLoading
    ModelLoading --> Sharing
    Sharing --> SyncMethod
```

---

# References

- [Primary RLCluster implementation](tunix/rl/rl_cluster.py:15-1009)  
- [Utility functions for model checking and weight sharing](tunix/rl/utils.py:94-114)  
- [Unit tests and integration tests](tests/rl/rl_cluster_test.py:42-488)

---

# Page: GRPO and PPO Learners

# GRPO and PPO Learners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/rl/grpo/grpo_learner_test.py](tests/rl/grpo/grpo_learner_test.py)
- [tests/rl/ppo/ppo_helpers_test.py](tests/rl/ppo/ppo_helpers_test.py)
- [tests/rl/ppo/ppo_learner_test.py](tests/rl/ppo/ppo_learner_test.py)
- [tests/rl/rl_cluster_test.py](tests/rl/rl_cluster_test.py)
- [tests/rl/rl_learner_test.py](tests/rl/rl_learner_test.py)
- [tests/rl/rl_utils_test.py](tests/rl/rl_utils_test.py)
- [tunix/rl/grpo/grpo_learner.py](tunix/rl/grpo/grpo_learner.py)
- [tunix/rl/ppo/ppo_learner.py](tunix/rl/ppo/ppo_learner.py)
- [tunix/rl/rl_cluster.py](tunix/rl/rl_cluster.py)
- [tunix/rl/rl_learner.py](tunix/rl/rl_learner.py)
- [tunix/rl/utils.py](tunix/rl/utils.py)

</details>



This page documents the reinforcement learning (RL) learner implementations in Tunix: **GRPO (Group Relative Policy Optimization)** and **PPO (Proximal Policy Optimization)**. It covers their algorithmic formulations, configuration dataclasses (`GRPOConfig` and `PPOConfig`), advantage estimation methods, loss functions, and integration with the base `RLLearner` and `RLEngine` orchestration stack.

---

## 1. Common RL Foundation and Abstraction Architecture

Both GRPO and PPO learners inherit from the abstract base class `RLLearner` (`[tunix/rl/rl_learner.py:54-56]()`) and interact with the distributed RL cluster managed by `RLEngine` (`[tunix/rl/rl_cluster.py:73-75]()`). 

The system separates training compute (actor and critic trainers), reference models, reward models, and rollout generation workers. The mapping between natural language architectural concepts and codebase code entities is illustrated below.

### Diagram: System Concepts to Code Entities

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ActorModel["Actor Policy Model"]
        ReferenceModel["Reference Policy Model"]
        ValueModel["Critic Value Model"]
        RewardSystem["Reward Manager & Functions"]
        RolloutEngine["Rollout Worker / Inference Engine"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        TrainActor["RLEngine.train_actor<br/>[tunix/rl/rl_cluster.py:94]"]
        RefModel["RLEngine.reference<br/>[tunix/rl/rl_cluster.py:124]"]
        CriticModel["RLEngine.critic<br/>[tunix/rl/rl_cluster.py:134]"]
        RewardMgr["reward_manager.py<br/>[tunix/rl/rl_learner.py:88]"]
        RolloutWorker["RLEngine.rollout_actor<br/>[tunix/rl/rl_cluster.py:107]"]
    end

    ActorModel --> TrainActor
    ReferenceModel --> RefModel
    ValueModel --> CriticModel
    RewardSystem --> RewardMgr
    RolloutEngine --> RolloutWorker
```
Sources: `[tunix/rl/rl_cluster.py:73-144]()`, `[tunix/rl/rl_learner.py:54-95]()`

---

## 2. Group Relative Policy Optimization (GRPO)

`GRPOLearner` (`[tunix/rl/grpo/grpo_learner.py:133-143]`) is a memory-efficient RL algorithm that eliminates the separate value function model required by PPO. It generates multiple responses per prompt and computes relative advantages across the group.

### Configuration (`GRPOConfig`)

The `GRPOConfig` class (`[tunix/rl/grpo/grpo_learner.py:47-110]()`) defines hyperparameters for group sampling, loss calculation, and KL divergence penalties.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_generations` | `int` | `2` | Number of completions generated per prompt ($G$). Must be $> 1$. |
| `num_iterations` | `int` | `1` | Number of inner optimization epochs per rollout batch ($\mu$). |
| `beta` | `float` | `0.04` | KL divergence penalty coefficient ($\beta$). Set to `0.0` to disable. |
| `epsilon` | `float` | `0.2` | Clipping parameter ($\epsilon$) for the surrogate loss. |
| `loss_algo` | `str` | `"grpo"` | Loss aggregation algorithm: `"grpo"` or `"gspo-token"`. |
| `use_rollout_logps` | `bool` | `True` | Whether to reuse rollout-side log probabilities as old-policy logps. |

Sources: `[tunix/rl/grpo/grpo_learner.py:47-110]()`

### Advantage Estimation and Loss Function

GRPO computes group-relative advantages without a critic. For a prompt with $G$ generations, given rewards $r_1, \dots, r_G$, the advantage for response $i$ is standardized within the group:

$$\hat{A}_i = \frac{r_i - \text{mean}(\mathbf{r})}{\text{std}(\mathbf{r}) + \epsilon}$$

The objective combines clipped policy loss with a reference KL penalty (`grpo_loss_fn` in `[tunix/rl/grpo/grpo_learner.py:369-461]()`):

$$\mathcal{L}_{\text{GRPO}} = -\frac{1}{N} \sum_{i=1}^{N} \min\left(r_i(\theta)\hat{A}_i, \text{clip}(r_i(\theta), 1-\epsilon, 1+\epsilon)\hat{A}_i\right) + \beta D_{\text{KL}}(\pi_\theta || \pi_{\text{ref}})$$

### Diagram: GRPO Execution & Loss Flow

```mermaid
flowchart TB
    subgraph PromptGeneration["Generation Phase"]
        PromptIn["training_input<br/>[tunix/rl/rl_learner.py:165]"] --> Gen["rl_engine.generate()<br/>[tunix/rl/grpo/grpo_learner.py:228]"]
        Gen --> Completions["Completions & Prompts"]
    end

    subgraph RewardAndAdvantage["Advantage Calculation"]
        Completions --> Rew["_compute_rewards()<br/>[tunix/rl/rl_learner.py:186]"]
        Rew --> GroupStd["Compute Group Mean & Std<br/>[tunix/rl/grpo/grpo_learner.py]"]
        GroupStd --> Adv["Advantages Âi"]
    end

    subgraph PolicyUpdate["Actor Optimization"]
        Adv --> LossFn["grpo_loss_fn<br/>[tunix/rl/grpo/grpo_learner.py:369]"]
        RefLogps["ref_per_token_logps"] --> LossFn
        OldLogps["old_per_token_logps"] --> LossFn
        LossFn --> Clip["Clipped Surrogate Ratio"]
        Clip --> Backward["actor_trainer.train()<br/>[tunix/rl/rl_cluster.py]"]
    end
```
Sources: `[tunix/rl/grpo/grpo_learner.py:166-461]()`

---

## 3. Proximal Policy Optimization (PPO)

`PPOLearner` (`[tunix/rl/ppo/ppo_learner.py:118-131]()`) implements the classic actor-critic architecture. It uses a separate value network (`critic`) to estimate state-value functions and computes advantages using Generalized Advantage Estimation (GAE).

### Configuration (`PPOConfig`)

The `PPOConfig` dataclass (`[tunix/rl/ppo/ppo_learner.py:49-117]()`) controls PPO-specific parameters including value loss coefficients, GAE lambda, and entropy regularization.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `advantage_estimator` | `str` | `"gae"` | Advantage estimation algorithm (default: Generalized Advantage Estimation). |
| `gamma` | `float` | `1.0` | Discount factor for future rewards in GAE. |
| `gae_lambda` | `float` | `0.95` | GAE trade-off parameter ($\lambda$). |
| `clip_range_value` | `float` | `0.2` | Clipping threshold for value function loss. |
| `kl_method` | `str` | `"low_var_kl"` | KL divergence estimation method (`"kl"`, `"mse_kl"`, `"low_var_kl"`). |
| `entropy_coef` | `float \| None` | `None` | Entropy regularization coefficient. |

Sources: `[tunix/rl/ppo/ppo_learner.py:49-117]()`

### Generalized Advantage Estimation (GAE)

PPO relies on value predictions from the critic model to compute Temporal Difference (TD) residuals and GAE advantages. The implementation resides in `compute_gae_advantages` (`[tunix/rl/algo_core.py]`):

$$\delta_t^V = r_t + \gamma V(s_{t+1}) - V(s_t)$$

$$\hat{A}_t^{\text{GAE}(\gamma, \lambda)} = \sum_{l=0}^{T-t-1} (\gamma \lambda)^l \delta_{t+l}^V$$

The returns are defined as $\hat{R}_t = \hat{A}_t + V(s_t)$.

### Diagram: PPO Actor-Critic and GAE Data Flow

```mermaid
flowchart TB
    subgraph RolloutStage["Rollout & Value Estimation"]
        Input["Prompts"] --> ActorGen["Actor Model<br/>Generate Completions"]
        ActorGen --> CriticEval["Critic Model<br/>Estimate Values V(s)<br/>[tunix/rl/utils.py:150]"]
    end

    subgraph AdvantageStage["GAE Computation"]
        CriticEval --> TD["Compute TD Residuals δ"]
        TD --> GAE["compute_gae_advantages()<br/>[tunix/rl/algo_core.py]"]
        GAE --> Whitening["Masked Whitening<br/>[tunix/rl/algo_core.py]"]
    end

    subgraph DualOptimization["PPO Optimization"]
        Whitening --> PolicyLoss["Actor Policy Loss<br/>Clipped Surrogate Objective"]
        Whitening --> ValueLoss["Critic Value Loss<br/>Clipped Value Objective"]
        PolicyLoss --> ActorUpdate["Update Actor Weights"]
        ValueLoss --> CriticUpdate["Update Critic Weights"]
    end
```
Sources: `[tunix/rl/ppo/ppo_learner.py:118-172]`, `[tunix/rl/algo_core.py]()`

---

## 4. Training Loop Orchestration & Micro-Batching

Both learners inherit the training lifecycle from `RLLearner` (`[tunix/rl/rl_learner.py:54]()`). They manage micro-batching across rollout generation, log-probability computation, and gradient accumulation.

### Micro-Batching Parameters

To prevent out-of-memory (OOM) errors on large sequence lengths, Tunix decouples batch sizes into three distinct configurations (`[tunix/rl/rl_cluster.py:102-112]()`):

1. **`rollout_micro_batch_size`**: Controls batch sizes sent to the sampler during rollout generation.
2. **`compute_logps_micro_batch_size`**: Controls batch chunking when recomputing reference or old policy log probabilities.
3. **`train_micro_batch_size`**: Controls gradient accumulation micro-batches during trainer updates.

Micro-batches are merged using `utils.merge_micro_batches` (`[tunix/rl/utils.py:175-204]()`) when assembling training tensors.

Sources: `[tunix/rl/rl_learner.py:156-161]()`, `[tunix/rl/utils.py:175-204]()`

---

# Page: Advanced RL Algorithms

# Advanced RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/rl/algorithm_config_test.py](tests/rl/algorithm_config_test.py)
- [tests/rl/function_registry_test.py](tests/rl/function_registry_test.py)
- [tests/rl/grpo/dapo_learner_test.py](tests/rl/grpo/dapo_learner_test.py)
- [tests/rl/grpo/drgrpo_learner_test.py](tests/rl/grpo/drgrpo_learner_test.py)
- [tunix/rl/algo_core.py](tunix/rl/algo_core.py)
- [tunix/rl/algorithm_config.py](tunix/rl/algorithm_config.py)
- [tunix/rl/function_registry.py](tunix/rl/function_registry.py)
- [tunix/rl/grpo/dapo_learner.py](tunix/rl/grpo/dapo_learner.py)
- [tunix/rl/grpo/drgrpo_learner.py](tunix/rl/grpo/drgrpo_learner.py)

</details>



This page documents specialized reinforcement learning (RL) variants and extensions implemented in Tunix, including GSPO-Token, DAPO (Decoupled Advantage Policy Optimization), Dr.GRPO, core algorithmic utilities in `algo_core`, and the thread-safe `FunctionRegistry` system. These advanced techniques provide token-level optimization, robust handling of negative advantages, overlong penalty shaping, and clean extensibility.

For core GRPO and PPO implementations, see [GRPO and PPO Learners](#4.2.2). For the base RL training infrastructure and orchestration, see [RLLearner Base and Training Orchestration](#4.2.4).

Sources: `[tunix/rl/algorithm_config.py:1-41]()`, `[tunix/rl/algo_core.py:1-42]()`

---

## Overview and Configuration System

Tunix configures RL variants via `AlgorithmConfig` and its specialized child classes (such as `DrGRPOConfig` and `DAPOConfig`), which validate allowed algorithm variants, advantage estimators, and policy loss functions upon initialization `[tunix/rl/algorithm_config.py:18-75]()`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        ConfigDesc["Algorithm Configuration"]
        AlgoVariant["Algorithm Variant Selector"]
        AdvEstimator["Advantage Estimator"]
        LossFn["Policy Loss Function"]
    end
    
    subgraph "Code Entity Space"
        AlgConfig["AlgorithmConfig<br/>(algorithm_config.py:19)"]
        DrConfig["DrGRPOConfig<br/>(drgrpo_learner.py:29)"]
        DapoConfig["DAPOConfig<br/>(dapo_learner.py:28)"]
        PostInit["AlgorithmConfig.__post_init__<br/>(algorithm_config.py:42)"]
    end
    
    ConfigDesc --> AlgConfig
    AlgoVariant --> AlgConfig
    AdvEstimator --> AlgConfig
    LossFn --> AlgConfig
    AlgConfig --> PostInit
    AlgConfig --> DrConfig
    AlgConfig --> DapoConfig
```

**Sources:** `[tunix/rl/algorithm_config.py:18-75]()`, `[tunix/rl/grpo/drgrpo_learner.py:28-36]()`, `[tunix/rl/grpo/dapo_learner.py:28-74]()`

---

## Core Algorithm Utilities (`algo_core`)

The `tunix/rl/algo_core.py` module provides foundational JAX-jit compiled functions for advantage estimation, masking, whitening, and policy loss calculation `[tunix/rl/algo_core.py:15-220]()`.

### Generalized Advantage Estimation (GAE)
`compute_gae_advantages` calculates temporal difference residuals (`δ_t`) and recursive GAE advantages (`A_t`) across rollout steps `[tunix/rl/algo_core.py:33-114]()`:

```
δ_t = r_t + γ * V(s_{t+1}) - V(s_t)
A_t = δ_t + (γ * λ) * A_{t+1}
```

It relies on helper routines like `masked_whiten`, `masked_mean`, and `masked_var` to ensure padding tokens are excluded from normalization statistics `[tunix/rl/algo_core.py:117-159]()`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        RawRewards["Rewards & Values"]
        Mask["Completion Mask"]
        NormalizedAdv["Whitened Advantages"]
    end
    
    subgraph "Code Entity Space"
        GAE["compute_gae_advantages<br/>(algo_core.py:35)"]
        Scan["jax.lax.scan<br/>(algo_core.py:98)"]
        Whiten["masked_whiten<br/>(algo_core.py:117)"]
        MeanVar["masked_mean / masked_var<br/>(algo_core.py:133-144)"]
    end
    
    RawRewards --> GAE
    Mask --> GAE
    GAE --> Scan
    Scan --> Whiten
    Whiten --> MeanVar
    MeanVar --> NormalizedAdv
```

**Sources:** `[tunix/rl/algo_core.py:33-159]()`

---

## Dr.GRPO: Decoupled Relative Policy Optimization

Dr. GRPO introduces modifications to standard GRPO by omitting the standard deviation scaling factor in advantage calculation and employing a specific loss aggregation mode `[tunix/rl/grpo/drgrpo_learner.py:28-39]()`.

### Implementation and Configuration

`DrGRPOConfig` inherits from `GRPOConfig`, setting `algo_variant="drgrpo"`, `advantage_estimator="drgrpo"`, and `loss_agg_mode="sequence-mean-token-scale"` `[tunix/rl/grpo/drgrpo_learner.py:28-36]()`. The corresponding learner `DrGRPOLearner` wraps `GrpoLearner` `[tunix/rl/grpo/drgrpo_learner.py:38-39]()`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        DrGrpoDesc["Dr. GRPO Configuration"]
        AdvCalc["Advantage without Std Scaling"]
    end
    
    subgraph "Code Entity Space"
        ConfigClass["DrGRPOConfig<br/>(drgrpo_learner.py:29)"]
        ParentConfig["grpo_learner_lib.GRPOConfig<br/>(grpo_learner.py)"]
        LearnerClass["DrGRPOLearner<br/>(drgrpo_learner.py:38)"]
        AdvCompute["algo_core.compute_drgrpo_advantages<br/>(algo_core.py:143)"]
    end
    
    DrGrpoDesc --> ConfigClass
    ConfigClass --> ParentConfig
    ConfigClass --> LearnerClass
    AdvCalc --> AdvCompute
```

**Sources:** `[tunix/rl/grpo/drgrpo_learner.py:28-40]`, `[tests/rl/grpo/drgrpo_learner_test.py:73-148]()`

---

## DAPO: Decoupled Advantage Policy Optimization

DAPO builds on GRPO by utilizing dynamic sampling, higher clipping bounds (`epsilon_high`), no KL penalty (`beta=None`), token-level loss aggregation (`loss_agg_mode="token-mean"`), and built-in overlong buffer reward shaping `[tunix/rl/grpo/dapo_learner.py:28-74]()`.

### DAPO Configuration and Reward Shaping

`DAPOConfig` validates configuration constraints such as `epsilon_high >= epsilon` and requires valid overlong buffer parameters if enabled `[tunix/rl/grpo/dapo_learner.py:76-104]()`. The `reward_shaping` function computes negative penalties for responses exceeding expected length thresholds `[tunix/rl/grpo/dapo_learner.py:106-132]()`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        DapoConfig["DAPO Configuration"]
        OverlongShaping["Overlong Reward Shaping"]
        Learner["DAPOLearner Initialization"]
    end
    
    subgraph "Code Entity Space"
        ConfigDef["DAPOConfig<br/>(dapo_learner.py:28)"]
        PostInit["DAPOConfig.__post_init__<br/>(dapo_learner.py:76)"]
        ShapingFn["reward_shaping<br/>(dapo_learner.py:106)"]
        LearnerClass["DAPOLearner<br/>(dapo_learner.py:134)"]
    end
    
    DapoConfig --> ConfigDef
    ConfigDef --> PostInit
    OverlongShaping --> ShapingFn
    Learner --> LearnerClass
    LearnerClass --> ShapingFn
```

**Sources:** `[tunix/rl/grpo/dapo_learner.py:28-159]`, `[tests/rl/grpo/dapo_learner_test.py:68-199]()`

---

## GSPO-Token: Token-Level Group Sampling

GSPO-Token (Group-wise Sampling Policy Optimization at Token level) extends GRPO by computing importance sampling ratios at the token level rather than sequence level `[tunix/rl/grpo/grpo_learner.py:469-479]()`.

### Key Computation Steps

1. **Sequence-level aggregation**: Average token-level log probabilities over the completion mask.
2. **Gradient detachment**: Stop gradients on current log probs and reattach sequence-level ratio.
3. **Clipping**: Limit importance ratios to a maximum of 10.0 to prevent instability.

```python
grpo_config = GRPOConfig(
    num_generations=2,
    num_iterations=1,
    loss_algo="gspo-token",
    epsilon=0.2,
    beta=0.04
)
```

**Sources:** `[tunix/rl/grpo/grpo_learner.py:79-84]`, `[tunix/rl/grpo/grpo_learner.py:469-479]()`

---

## Dual-Clip PPO & Entropy Regularization

Dual-Clip PPO adds a second clipping bound `ε_c > 1` specifically applied to negative advantages to prevent over-penalizing policies when the value function overestimates returns `[tunix/rl/ppo/ppo_learner.py:543]()`. Entropy regularization adds an entropy bonus term (`entropy_coef`) to encourage exploration `[tunix/rl/ppo/ppo_learner.py:543]()`.

### PPO Extension Matrix

| Feature | Parameter | Default | Valid Range | Logged Metrics |
|---------|-----------|---------|-------------|----------------|
| Dual-Clip | `epsilon_c` | `None` | `> 1.0` | `pg_clipfrac_lower` |
| Entropy Reg | `entropy_coef` | `None` | `≥ 0.0` | `loss/entropy` |
| Asym Clip | `epsilon_low/high` | `epsilon` | `> 0.0` | — |

**Sources:** `[tunix/rl/ppo/ppo_learner.py:46-112]`, `[tunix/rl/ppo/ppo_learner.py:543]()`

---

## Function and Algorithm Registries

Tunix uses `FunctionRegistry` (`tunix/rl/function_registry.py`) to manage thread-safe registrations for policy loss functions, value loss functions, advantage estimators, and reward managers `[tunix/rl/function_registry.py:26-120]()`.

### Registry Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        CustomLoss["Custom Loss Registration"]
        CustomAdv["Custom Advantage Estimator"]
        Lookup["Registry Lookup"]
    end
    
    subgraph "Code Entity Space"
        RegistryClass["FunctionRegistry<br/>(function_registry.py:26)"]
        DefaultRegistry["default_registry<br/>(function_registry.py:120)"]
        RegisterFn["FunctionRegistry.register<br/>(function_registry.py:68)"]
        GetFn["FunctionRegistry.get<br/>(function_registry.py:91)"]
    end
    
    CustomLoss --> RegistryClass
    CustomAdv --> RegistryClass
    RegistryClass --> DefaultRegistry
    RegisterFn --> DefaultRegistry
    Lookup --> GetFn
    GetFn --> DefaultRegistry
```

### Registering Custom Functions

```python
from tunix.rl import function_registry

@function_registry.register_policy_loss_fn("my_custom_loss")
def my_custom_loss_fn(model, train_example, algo_config, pad_id, eos_id):
    ...
    return loss, {"custom_metric": value}
```

**Sources:** `[tunix/rl/function_registry.py:26-169]`, `[tests/rl/function_registry_test.py:31-125]()`

---

# Page: RLLearner Base and Training Orchestration

# RLLearner Base and Training Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/qlora_llama3_gpu.ipynb](examples/qlora_llama3_gpu.ipynb)
- [tests/rl/grpo/grpo_learner_test.py](tests/rl/grpo/grpo_learner_test.py)
- [tests/rl/ppo/ppo_helpers_test.py](tests/rl/ppo/ppo_helpers_test.py)
- [tests/rl/ppo/ppo_learner_test.py](tests/rl/ppo/ppo_learner_test.py)
- [tests/rl/rl_cluster_test.py](tests/rl/rl_cluster_test.py)
- [tests/rl/rl_learner_test.py](tests/rl/rl_learner_test.py)
- [tests/rl/rl_utils_test.py](tests/rl/rl_utils_test.py)
- [tunix/rl/grpo/grpo_learner.py](tunix/rl/grpo/grpo_learner.py)
- [tunix/rl/ppo/ppo_learner.py](tunix/rl/ppo/ppo_learner.py)
- [tunix/rl/queue/data_queue.py](tunix/rl/queue/data_queue.py)
- [tunix/rl/rl_cluster.py](tunix/rl/rl_cluster.py)
- [tunix/rl/rl_learner.py](tunix/rl/rl_learner.py)
- [tunix/rl/utils.py](tunix/rl/utils.py)
- [tunix/sft/hooks.py](tunix/sft/hooks.py)

</details>



## Purpose and Scope

This document details the reinforcement learning (RL) training orchestration stack in Tunix, centered around the `RLLearner` abstract base class located in `tunix/rl/rl_learner.py`. It covers abstract interface requirements, data preparation pipelines, queue management, micro-batching, sequence packing token budgets, and how concrete algorithm implementations like `GRPOLearner` and `PPOLearner` drive the actor-critic training loop interacting with `RLEngine`.

For rollout and inference worker details, see page 4.2.5. For GRPO/PPO algorithm specifics, see page 4.2.2.

---

## The `RLLearner` Abstract Base Class

The `RLLearner` abstract base class [tunix/rl/rl_learner.py:54-56]() defines the standardized framework for all RL training algorithms in Tunix. It manages state synchronization, reward manager setup, metric logging hooks, training and evaluation iteration counters, and validation of token budgets against hardware constraints.

### Class Architecture and Code Mapping

```mermaid
classDiagram
    class RLLearner["RLLearner<br/>(tunix/rl/rl_learner.py)"] {
        +rl_engine: RLEngine
        +algo_config: TConfig
        +reward_manager: BaseRewardManager
        +metric_fns: Sequence[MetricFn]
        +_generate_and_compute_advantage(training_input, mode) TrainExample
        +_compute_trajectory_ids(example, steps) List[str]
        +_num_iterations() int
        +_num_generations() int
    }
    
    class GRPOLearner["GRPOLearner<br/>(tunix/rl/grpo/grpo_learner.py)"] {
        +algo_config: GRPOConfig
        +_generate_and_compute_advantage() TrainExample
    }
    
    class PPOLearner["PPOLearner<br/>(tunix/rl/ppo/ppo_learner.py)"] {
        +algo_config: PPOConfig
        +_generate_and_compute_advantage() TrainExample
    }
    
    RLLearner <|-- GRPOLearner
    RLLearner <|-- PPOLearner
```
**Sources:** [tunix/rl/rl_learner.py:54-180](), [tunix/rl/grpo/grpo_learner.py:133-145](), [tunix/rl/ppo/ppo_learner.py:118-132]()

Key responsibilities initialized in `RLLearner.__init__` [tunix/rl/rl_learner.py:58-163]():
- **Reward Manager Resolution**: Looks up and instantiates reward manager functions via the function registry [tunix/rl/rl_learner.py:88-94]().
- **Trainer External Management**: Marks `rl_engine.actor_trainer` and `critic_trainer` as externally managed (`is_managed_externally = True`) to let the learner orchestrate step execution [tunix/rl/rl_learner.py:97-100]().
- **Packing Budget Validation**: Validates `max_seq_token_per_tpu` against maximum prompt and response lengths to prevent sequence overflow during training [tunix/rl/rl_learner.py:109-128]().
- **Weight Synchronization Checks**: Determines whether weight synchronization (`should_sync_weights`) is necessary based on model backbone and weight sharing between actor and rollout modules [tunix/rl/rl_learner.py:137-142]().

---

## Data Preparation and Queue Management

Data flow into `RLLearner` involves iterator processing, shuffling seeds, batch repetition, and data queues. During training orchestration, data is fetched from datasets using asynchronous or synchronous queue mechanisms.

### Data Queue and Iteration Pipeline

```mermaid
graph TB
    subgraph DataPipeline["Data Pipeline & Queue (tests/rl/grpo/grpo_learner_test.py)"]
        Dataset["Dataset / Grain Iterator"] -->|"iterator.next()"| PrepareData["_prepare_data()"]
        PrepareData -->|"Shuffle & Repeat"| Queue["SimpleDataQueue<br/>(queue_lib.SimpleDataQueue)"]
        Queue -->|"get(block=True)"| Batch["Training Batch"]
    end
    
    subgraph Learner["RLLearner Orchestration"]
        Batch --> GenAdv["_generate_and_compute_advantage()"]
        GenAdv --> Optimizer["Actor / Critic Update Loop"]
    end
```
**Sources:** [tests/rl/grpo/grpo_learner_test.py:183-200](), [tests/rl/ppo/ppo_learner_test.py:102-117]()

The data queue pattern uses `SimpleDataQueue` (backed by `tunix/rl/queue/data_queue.py`) to buffer batches ahead of consumer consumption, decoupling data ingestion from GPU/TPU rollout generation and training forward-backward passes.

---

## Micro-Batching and Gradient Accumulation

To handle memory constraints during rollout generation and gradient computation, `RLLearner` and `RLEngine` split large batch inputs into manageable micro-batches using slice utilities.

### Micro-Batch Operations

Functions in `tunix/rl/utils.py` orchestrate batch slicing and merging:
- `chunk_slices_by_size(stop, step)`: Yields slice objects `slice(i, min(i + step, stop))` for partitioning inputs [tunix/rl/utils.py:135-148]().
- `get_batch_slice(tree, batch_slice)`: Applies batch slicing across PyTree leaves along the first dimension [tunix/rl/utils.py:150-173]().
- `merge_micro_batches(batches)`: Concatenates micro-batch dictionaries back into a unified batch structure along the batch dimension [tunix/rl/utils.py:175-204]().

---

## Sequence Packing and Token Budgets

When training models under high concurrency or long sequence lengths, Tunix supports sequence packing to maximize TPU matrix unit utilization. 

- **Token Budget Validation**: `RLLearner.__init__` checks `max_seq_token_per_tpu` against rollout and response lengths [tunix/rl/rl_learner.py:109-128]():
  ```python
  rl_utils.validate_packing_budget(
      self._training_config.max_seq_token_per_tpu,
      getattr(r_config, "max_prompt_length", 1000000),
      getattr(algo_config, "max_response_length", None)
      or r_config.max_tokens_to_generate,
  )
  ```
  This ensures that maximal sequences fit within a single packed row or TPU memory budget without truncation errors.

**Sources:** [tunix/rl/rl_learner.py:109-128](), [tunix/rl/utils.py]()

---

## Algorithm Subclasses: `GRPOLearner` and `PPOLearner`

Concrete learner implementations extend `RLLearner` to implement algorithm-specific loss computations, advantage estimators, and iteration loops.

### `GRPOLearner`
`GRPOLearner` [tunix/rl/grpo/grpo_learner.py:133-143]() implements Group Relative Policy Optimization. It eliminates the separate value network, generating multiple completions ($G$) per prompt and normalizing advantages within each group.
- **Config (`GRPOConfig`)**: Configures `num_generations`, `beta`, `epsilon`, `loss_agg_mode`, and truncated importance sampling (`sampler_is`) [tunix/rl/grpo/grpo_learner.py:48-110]().

### `PPOLearner`
`PPOLearner` [tunix/rl/ppo/ppo_learner.py:118-131]() implements Proximal Policy Optimization using an actor-critic architecture. It relies on Generalized Advantage Estimation (GAE) via `compute_gae_advantages` and value function clipping.
- **Config (`PPOConfig`)**: Configures `gamma`, `gae_lambda`, `clip_range_value`, `kl_method`, and value loss coefficients [tunix/rl/ppo/ppo_learner.py:49-100]().

**Sources:** [tunix/rl/grpo/grpo_learner.py:48-143](), [tunix/rl/ppo/ppo_learner.py:49-131]()

---

# Page: Rollout and Inference Workers

# Rollout and Inference Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/grpo_demo_llama3_qwen2.py](scripts/grpo_demo_llama3_qwen2.py)
- [tests/generate/utils_test.py](tests/generate/utils_test.py)
- [tests/generate/vllm_sampler_test.py](tests/generate/vllm_sampler_test.py)
- [tests/rl/common_test.py](tests/rl/common_test.py)
- [tunix/generate/base_sampler.py](tunix/generate/base_sampler.py)
- [tunix/generate/mappings.py](tunix/generate/mappings.py)
- [tunix/generate/utils.py](tunix/generate/utils.py)
- [tunix/generate/vllm_sampler.py](tunix/generate/vllm_sampler.py)
- [tunix/models/gemma4/__init__.py](tunix/models/gemma4/__init__.py)
- [tunix/models/gemma4/mapping_vllm_jax.py](tunix/models/gemma4/mapping_vllm_jax.py)
- [tunix/rl/common.py](tunix/rl/common.py)
- [tunix/rl/inference/inference_worker.py](tunix/rl/inference/inference_worker.py)
- [tunix/rl/rollout/base_rollout.py](tunix/rl/rollout/base_rollout.py)
- [tunix/rl/rollout/vanilla_rollout.py](tunix/rl/rollout/vanilla_rollout.py)
- [tunix/rl/rollout/vllm_rollout.py](tunix/rl/rollout/vllm_rollout.py)

</details>



## Purpose and Scope

This document describes how rollout generation and inference workers integrate with `RLCluster` (`tunix/rl/rl_cluster.py`) for trajectory collection and model evaluation during reinforcement learning training. Rollout workers handle text generation from the current policy, while inference workers compute log probabilities from reference, reward, and critic models via `InferenceWorker` (`tunix/rl/inference/inference_worker.py`).

For information about the broader RL training architecture, see [RLCluster Architecture and Model Management](#4.2.1). For details on the training orchestration that consumes rollout outputs, see [RLLearner Base and Training Orchestration](#4.2.4).

---

## Rollout Worker Architecture

### BaseRollout Interface

The `BaseRollout` abstract class (`tunix/rl/rollout/base_rollout.py`) defines the contract that all rollout implementations must satisfy. It provides a unified interface for text generation regardless of the underlying inference engine.

**Core Interface Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
`generate()` | Generate text completions from prompts | `RolloutOutput` |
`get_per_token_logps()` | Compute log probabilities for given tokens | `jax.Array` |
`update_params()` | Synchronize model parameters from trainer | `None` |
`pad_id()` | Return tokenizer pad token ID | `int` |
`eos_id()` | Return tokenizer end-of-sequence token ID | `int` |
`model()` | Access underlying model instance | `nnx.Module` or `None` |

**RolloutConfig Dataclass:**

The `RolloutConfig` dataclass (`tunix/rl/rollout/base_rollout.py:28`) encapsulates all generation parameters:

```python
@dataclasses.dataclass
class RolloutConfig:
  max_tokens_to_generate: int = 64
  temperature: float = 0.9
  top_p: float | None = 1.0
  top_k: int | None = None
  seed: jax.Array | None = None
  max_prompt_length: int = 64
  kv_cache_size: int = 1024
  data_type: jnp.dtype | None = None
  eos_tokens: list[int] | None = None
  
  # vLLM-specific configurations
  rollout_vllm_server_mode: bool = False
  rollout_vllm_model_version: str = ""
  rollout_vllm_hbm_utilization: float = 0.2
```

**RolloutOutput Dataclass:**

The `RolloutOutput` (`tunix/rl/rollout/base_rollout.py:36-65`) encapsulates generation results:

| Field | Type | Description |
|-------|------|-------------|
| `text` | `list[str]` | Generated text completions |
| `logits` | `list[jax.Array] \| None` | Per-step logits during sampling |
| `tokens` | `list[np.ndarray]` | Token IDs for generated text |
| `left_padded_prompt_tokens` | `np.ndarray` | Left-padded input prompt tokens |
| `logprobs` | `list[np.ndarray] \| None` | Log probabilities from generation |
| `routed_experts` | `list[np.ndarray \| None] \| None` | Per-generation MoE routing decisions |

Sources: `[tunix/rl/rollout/base_rollout.py:1-109]()`

### Rollout Implementation Hierarchy

This diagram bridges natural language descriptions to code entities within the rollout subsystem (`tunix/rl/rollout/` and `tunix/generate/`).

```mermaid
graph TB
    subgraph "Code_Entity_Space_Rollout_Interface"
        BaseRollout["BaseRollout<br/>tunix/rl/rollout/base_rollout.py"]
    end
    
    subgraph "Code_Entity_Space_Implementations"
        VanillaRollout["VanillaRollout<br/>tunix/rl/rollout/vanilla_rollout.py"]
        VllmRollout["VllmRollout<br/>tunix/rl/rollout/vllm_rollout.py"]
        SglangRollout["SglangJaxRollout<br/>tunix/rl/rollout/sglang_jax_rollout.py"]
    end
    
    subgraph "Code_Entity_Space_Sampling_Backends"
        Sampler["sampler.Sampler<br/>tunix/generate/sampler.py"]
        VllmSampler["vllm_sampler.VllmSampler<br/>tunix/generate/vllm_sampler.py"]
        SglangSampler["SglangJAXSampler<br/>tunix/generate/sglang_jax.py"]
    end
    
    BaseRollout --> VanillaRollout
    BaseRollout --> VllmRollout
    BaseRollout --> SglangRollout
    
    VanillaRollout --> Sampler
    VllmRollout --> VllmSampler
    SglangRollout --> SglangSampler
    
    VllmSampler --> VllmEngine["vLLM LLM Engine<br/>vllm.LLM"]

    classDef interface fill:#f9f9f9,stroke:#333,stroke-width:2px;
    classDef impl fill:#e1f5ff,stroke:#333,stroke-width:2px;
    classDef backend fill:#ffe1e1,stroke:#333,stroke-width:2px;
    
    class BaseRollout interface;
    class VanillaRollout,VllmRollout,SglangRollout impl;
    class Sampler,VllmSampler,SglangSampler,VllmEngine backend;
```

Sources: `[tunix/rl/rollout/base_rollout.py:109]()`, `[tunix/rl/rollout/vllm_rollout.py:1-125](), [tunix/rl/rollout/vanilla_rollout.py:28-102]()`

---

## VllmRollout: High-Performance Text Generation

### Architecture and Integration

`VllmRollout` provides a high-throughput rollout implementation using the vLLM inference engine optimized for TPU/GPU. It wraps `VllmSampler` to provide the `BaseRollout` interface.

**Initialization Flow:**

```mermaid
graph LR
    subgraph "RLCluster_Initialization"
        Actor["Actor Model<br/>nnx.Module"]
        Config["RolloutConfig<br/>vLLM settings"]
    end
    
    subgraph "VllmRollout_Creation"
        VllmRollout["VllmRollout.__init__<br/>tunix/rl/rollout/vllm_rollout.py"]
        MappingConfig["MappingConfig.build()<br/>tunix/generate/mappings.py"]
        VllmConfig["VllmConfig<br/>tunix/generate/vllm_sampler.py"]
    end
    
    subgraph "VllmSampler_Setup"
        VllmSampler["VllmSampler.__init__"]
        VllmEngine["vLLM LLM Engine"]
        LoadCheckpoint["load_checkpoint()"]
    end
    
    Actor --> VllmRollout
    Config --> VllmRollout
    VllmRollout --> MappingConfig
    MappingConfig --> VllmConfig
    VllmConfig --> VllmSampler
    VllmSampler --> VllmEngine
    Actor --> LoadCheckpoint
    VllmEngine --> LoadCheckpoint
```

**Key Implementation Details:**

The `VllmRollout` constructor (`[tunix/rl/rollout/vllm_rollout.py:30-67]()`) performs:
1. **Weight Mapping Configuration**: Builds `MappingConfig` (`[tunix/generate/mappings.py]()`) to translate between Tunix and vLLM weight structures.
2. **vLLM Configuration**: Constructs `VllmConfig` (`[tunix/generate/vllm_sampler.py:46-115]()`) with mesh, HBM utilization, and parallelism settings.
3. **Sampler Initialization**: Creates `VllmSampler` (`[tunix/generate/vllm_sampler.py:116-175]()`).
4. **Initial Weight Sync**: Loads model state into the vLLM engine via `load_checkpoint()` (`[tunix/generate/vllm_sampler.py:180-185]()`).

Sources: `[tunix/rl/rollout/vllm_rollout.py:27-68]`, `[tunix/generate/vllm_sampler.py:76-132]()`

### VllmSampler Configuration

The `VllmConfig` dataclass (`[tunix/generate/vllm_sampler.py:46-115]`) controls vLLM behavior parameters such as `hbm_utilization`, `tpu_backend_type`, `tensor_parallel_size`, `data_parallel_size`, and `server_mode`.

- **Batch Mode**: Synchronous generation via `LLM.generate()` (`[tunix/generate/vllm_sampler.py:164]()`).
- **Server Mode**: Asynchronous request handling via `VLLMInProcessDriver` (`[tunix/generate/vllm_sampler.py:33-33]()`).

Sources: `[tunix/generate/vllm_sampler.py:45-127]()`

### Weight Synchronization Mechanism

Weight synchronization between the trainer model and vLLM rollout model occurs via `update_params()` (`[tunix/generate/vllm_sampler.py:145-184]()`), which leverages `utils.transfer_state_with_mappings` along with `reshard.reshard_pytree` (`[tunix/rl/reshard.py]()`) when key mappings are defined.

Sources: `[tunix/generate/vllm_sampler.py:145-184]`, `[tunix/rl/rollout/vllm_rollout.py:134-139]()`

### Generation Workflow

The `generate()` method in `VllmRollout` (`[tunix/rl/rollout/vllm_rollout.py:95-122]()`) delegates to `VllmSampler.__call__()` to execute token generation, detokenize outputs, and return a `RolloutOutput` containing text, tokens, logprobs, and routed experts.

Sources: `[tunix/rl/rollout/vllm_rollout.py:73-98]`, `[tunix/generate/vllm_sampler.py:370-476]()`

---

## Inference Worker

### Purpose and Architecture

The `InferenceWorker` (`[tunix/rl/inference/inference_worker.py:22-100]()`) manages inference for auxiliary models that do not undergo training optimization steps: reference models (for KL divergence calculation), reward models (for completion scoring), and critic models (for value estimation in PPO).

**Core Methods:**
- `get_rewards()` (`[tunix/rl/inference/inference_worker.py:38-50]()`): Computes scores using the reward model via `common.compute_score()`.
- `get_ref_per_token_logps()` (`[tunix/rl/inference/inference_worker.py:52-76]()`): Computes reference policy log probabilities via `common.compute_per_token_logps()`.
- `get_values()` (`[tunix/rl/inference/inference_worker.py:78-95]()`): Computes value estimates using the critic model.

Sources: `[tunix/rl/inference/inference_worker.py:1-100]()`

---

## Integration with RLCluster

### Initialization and Configuration

`RLCluster` (`[tunix/rl/rl_cluster.py:187-254]()`) orchestrates rollout and inference workers across distributed device meshes (`ClusterConfig`).

**Initialization Sequence (`_init_cluster`)**:
1. Initializes rollout workers (`VanillaRollout`, `VllmRollout`, or `SglangJaxRollout`) based on `cluster_config.rollout_engine` (`[tunix/rl/rl_cluster.py:353-466]()`).
2. Instantiates `InferenceWorker` housing critic, reference, and reward models (`[tunix/rl/rl_cluster.py:478-488]()`).

Sources: `[tunix/rl/rl_cluster.py:187-254]`, `[tunix/rl/rl_cluster.py:353-488]()`

### Weight Synchronization Strategy

The `sync_weights()` method (`[tunix/rl/rl_cluster.py:974-994]()`) extracts filtered states (`nnx.LoRAParam` or `nnx.Param`) from `actor_trainer.model` and calls `self.rollout.update_params()`.

Sources: `[tunix/rl/rl_cluster.py:974-994]()`

### CPU Offloading for Memory Management

`RLCluster` supports offloading inactive models between device HBM and host CPU memory (`"pinned_host"`) using `_maybe_load_model_from_cpu()` and `_maybe_offload_model_to_cpu()` (`[tunix/rl/rl_cluster.py:585-597]()`). Parameter placement is managed by `_put_model_on_memory_kind()` (`[tunix/rl/rl_cluster.py:544-552]()`).

Sources: `[tunix/rl/rl_cluster.py:544-552]`, `[tunix/rl/rl_cluster.py:585-597]()`

---

## Usage Patterns

### Text Generation During Training

During RL training, `RLCluster.generate()` (`[tunix/rl/rl_cluster.py:791-878]()`) handles micro-batching across prompts, applies chat templates if enabled, manages mesh context switches, and coordinates device-to-host transfers.

Sources: `[tunix/rl/rl_cluster.py:791-878]()`

### Example: GRPO Training with VllmRollout

The GRPO demo script (`[scripts/grpo_demo_llama3_qwen2.py:717-750]()`) sets up a distributed rollout mesh with `vllm` rollout configuration and passes it into `rl_cluster_lib.ClusterConfig` and `grpo_learner.GRPOLearner`.

Sources: `[scripts/grpo_demo_llama3_qwen2.py:717-750]`, `[scripts/grpo_demo_llama3_qwen2.py:899-1020]()`

---

## Summary

Rollout and inference workers provide core generation and auxiliary evaluation capabilities in Tunix:
- `BaseRollout` provides a uniform abstraction implemented by `VanillaRollout`, `VllmRollout`, and `SglangJaxRollout`.
- `VllmRollout` integrates high-throughput TPU vLLM execution via `VllmSampler`.
- `InferenceWorker` manages evaluation and reference policy log-prob calculations.
- `RLCluster` orchestrates workers with sharding, weight synchronization, and memory offloading.

Sources: `[tunix/rl/rollout/base_rollout.py:1-259]`, `[tunix/rl/rollout/vllm_rollout.py:1-125]`, `[tunix/rl/inference/inference_worker.py:1-101]`, `[tunix/rl/rl_cluster.py:1-1000]()`

---

# Page: RL Utilities and Reward Management

# RL Utilities and Reward Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/deepscaler/math_eval_nb.py](examples/deepscaler/math_eval_nb.py)
- [examples/rl/grpo/gsm8k/configs/gemma3_12b.yaml](examples/rl/grpo/gsm8k/configs/gemma3_12b.yaml)
- [examples/rl/grpo/gsm8k/configs/gemma3_1b.yaml](examples/rl/grpo/gsm8k/configs/gemma3_1b.yaml)
- [examples/rl/grpo/gsm8k/configs/gemma3_4b.yaml](examples/rl/grpo/gsm8k/configs/gemma3_4b.yaml)
- [tests/rl/grpo/grpo_learner_test.py](tests/rl/grpo/grpo_learner_test.py)
- [tests/rl/ppo/ppo_helpers_test.py](tests/rl/ppo/ppo_helpers_test.py)
- [tests/rl/ppo/ppo_learner_test.py](tests/rl/ppo/ppo_learner_test.py)
- [tests/rl/reward_manager_test.py](tests/rl/reward_manager_test.py)
- [tests/rl/rl_cluster_test.py](tests/rl/rl_cluster_test.py)
- [tests/rl/rl_learner_test.py](tests/rl/rl_learner_test.py)
- [tests/rl/rl_utils_test.py](tests/rl/rl_utils_test.py)
- [tests/utils/math_utils_test.py](tests/utils/math_utils_test.py)
- [tunix/cli/reward_fn/gsm8k.py](tunix/cli/reward_fn/gsm8k.py)
- [tunix/cli/reward_fn/simple_math.py](tunix/cli/reward_fn/simple_math.py)
- [tunix/rl/grpo/grpo_learner.py](tunix/rl/grpo/grpo_learner.py)
- [tunix/rl/ppo/ppo_learner.py](tunix/rl/ppo/ppo_learner.py)
- [tunix/rl/reward_manager.py](tunix/rl/reward_manager.py)
- [tunix/rl/rl_cluster.py](tunix/rl/rl_cluster.py)
- [tunix/rl/rl_learner.py](tunix/rl/rl_learner.py)
- [tunix/rl/utils.py](tunix/rl/utils.py)
- [tunix/utils/math_rewards.py](tunix/utils/math_rewards.py)
- [tunix/utils/math_utils.py](tunix/utils/math_utils.py)

</details>



This page documents the utility functions and reward management infrastructure that support reinforcement learning (RL) training in Tunix. These components handle reward computation, built-in reward scoring (such as mathematical evaluation), batch processing, weight sharing detection, memory management, and metrics buffering. For overall RL training orchestration, see [RLLearner Base and Training Orchestration](#4.2.4). For model management across device meshes, see [RLCluster Architecture and Model Management](#4.2.1).

---

## Reward Management System

The reward management system provides a flexible, extensible interface for computing and aggregating rewards from multiple scorers during RL training.

### Reward Function Interface

Reward functions follow a standardized callable signature defined in `tunix/rl/rl_learner.py` [tunix/rl/rl_learner.py:44]():

```python
RewardFn = Callable[..., List[float]]
```

Reward functions accept prompts, completions, and optional keyword arguments, returning a list of scalar float rewards corresponding to each prompt-completion pair.

Sources: [tunix/rl/rl_learner.py:44]()

### Reward Computation and Aggregation Flow

Diagram Title: "Reward Manager and Learner Code Mapping"
```mermaid
graph TB
    Prompts["Prompts<br/>(List[str])"]
    Completions["Completions<br/>(List[str])"]
    
    subgraph "RLLearner"
        ComputeRewards["RLLearner._compute_rewards<br/>tunix/rl/rl_learner.py"]
    end
    
    subgraph "Reward Managers"
        AbstractRM["AbstractRewardManager<br/>tunix/rl/reward_manager.py:45-90"]
        SeqRM["SequenceRewardManager<br/>tunix/rl/reward_manager.py:92-192"]
    end
    
    subgraph "Reward Functions"
        MathReward["math_reward<br/>tunix/utils/math_rewards.py:26-106"]
        CustomReward["Custom RewardFn"]
    end
    
    Prompts --> ComputeRewards
    Completions --> ComputeRewards
    ComputeRewards -->|Calls| AbstractRM
    AbstractRM -->|Inherited by| SeqRM
    SeqRM -->|Iterates reward_fns| MathReward
    SeqRM -->|Iterates reward_fns| CustomReward
    MathReward -->|Returns List[float]| SeqRM
    CustomReward -->|Returns List[float]| SeqRM
    SeqRM -->|Returns dict| ComputeRewards
```

Sources: [tunix/rl/rl_learner.py:162-206](), [tunix/rl/reward_manager.py:45-192]()

### Reward Manager Implementation

The base class `AbstractRewardManager` in `tunix/rl/reward_manager.py` defines the initialization and calling contract [tunix/rl/reward_manager.py:45-90]():

- `__init__(self, reward_fns, algo_config)` [tunix/rl/reward_manager.py:48-69](): Validates that at least one reward function is provided and stores the configuration.
- `__call__(self, prompts, completions, **kwargs)` [tunix/rl/reward_manager.py:71-89](): Abstract method implemented by concrete managers.

`SequenceRewardManager` (registered under the name `"sequence-level"`) implements sequence-level reward accumulation [tunix/rl/reward_manager.py:92-192]():
- Inspects signature parameters of each `reward_fn` against `algo_config` [tunix/rl/reward_manager.py:132-146]().
- Evaluates each function over the batch [tunix/rl/reward_manager.py:148-162]().
- Aggregates metrics via `_prepare_log_metrics()` and sums multi-reward outputs [tunix/rl/reward_manager.py:165-174]().

Sources: [tunix/rl/reward_manager.py:45-192]()

---

## Built-In Reward Functions and Math Evaluation Utilities

Tunix includes specialized reward functions and evaluation utils for domain-specific tasks, particularly mathematical reasoning (e.g., GSM8K and DeepScaler math benchmarks).

### Math Reward Function (`deepscaler_math`)

The `math_reward` function registered under `"deepscaler_math"` in `tunix/utils/math_rewards.py` implements the reward protocol for math tasks [tunix/utils/math_rewards.py:26-106]():
- Strips thought delimiters (`</think>`) from completions [tunix/utils/math_rewards.py:48-51]().
- Extracts answers using `math_utils.extract_answer()` [tunix/utils/math_rewards.py:53]().
- Parses ground truth answers and handles LaTeX formatting (`\boxed`) [tunix/utils/math_rewards.py:60-79]().
- Grades correctness using `math_utils.grade_answer_mathd()`, `sympy`, or special handling [tunix/utils/math_rewards.py:90-96]().
- Returns a float reward of `1.0` for correct answers and `0.0` otherwise [tunix/utils/math_rewards.py:99-105]().

Sources: [tunix/utils/math_rewards.py:26-106]()

---

## Batch Processing Utilities

Batch processing utilities handle micro-batching, slicing, validation, and merging for RL data pipelines.

### Batch Size Configuration and Validation

The `RLTrainingConfig` dataclass in `tunix/common/configs.py` (and referenced in `RLEngine`) defines batch parameters:
- `mini_batch_size`: Batch size for optimizer updates.
- `train_micro_batch_size`: Micro-batch size for gradient accumulation.
- `rollout_micro_batch_size`: Micro-batch size for rollout generation.
- `compute_logps_micro_batch_size`: Micro-batch size for log probability evaluation.

Validation utility functions in `tunix/rl/utils.py` ensure structural correctness:
- `is_positive_integer(value, name)` [tunix/rl/utils.py:44-57](): Validates that integers are strictly positive while rejecting boolean types.
- `check_divisibility(small_size, big_size, ...)` [tunix/rl/utils.py:59-70](): Verifies alignment between micro-batch and mini-batch sizes.

Sources: [tunix/rl/utils.py:44-70]()

### Micro-Batch Operations

Three primary helper functions in `tunix/rl/utils.py` manage data chunking and merging:
1. `chunk_slices_by_size(stop, step)` [tunix/rl/utils.py:135-148](): Yields `slice` objects of maximum length `step` up to `stop`.
2. `get_batch_slice(tree, batch_slice)` [tunix/rl/utils.py:150-173](): Slices array leaves in a PyTree along the leading batch dimension using `jax.tree_util.tree_map`.
3. `merge_micro_batches(batches)` [tunix/rl/utils.py:175-205](): Concatenates a sequence of micro-batch dictionaries along the batch dimension (`np.concatenate` for arrays, `itertools.chain` for lists).

Sources: [tunix/rl/utils.py:135-205]()

---

## Weight Sharing Detection

Weight sharing detection determines whether distinct models or roles within `RLEngine` share underlying parameter tensors, enabling memory optimization.

### Weight Sharing Functions and Backbone Mapping

Diagram Title: "Weight Sharing and Backbone Detection"
```mermaid
graph TB
    subgraph "tunix/rl/utils.py"
        IsSameState["_is_same_state(s1, s2)"]
        IsSharingWeights["is_sharing_weights(m1, m2)"]
        IsSharingBackbone["is_sharing_backbone(m1, m2)"]
    end
    
    subgraph "tunix/rl/rl_cluster.py"
        InitSharingMap["RLEngine._init_backbone_sharing_map"]
    end
    
    IsSharingWeights -->|Calls| IsSameState
    IsSharingBackbone -->|Filters LoRAParam| IsSameState
    InitSharingMap -->|Checks role meshes| IsSharingBackbone
```

Sources: [tunix/rl/utils.py:101-133](), [tunix/rl/rl_cluster.py:160-185]()

Functions defined in `tunix/rl/utils.py`:
- `_is_same_state(s1, s2)` [tunix/rl/utils.py:101-109](): Validates tensor reference identity (`x is y`) across state leaves.
- `is_sharing_weights(m1, m2)` [tunix/rl/utils.py:112-123](): Compares complete states of models `m1` and `m2`.
- `is_sharing_backbone(m1, m2)` [tunix/rl/utils.py:125-133](): Compares model states excluding `nnx.LoRAParam`, allowing actor and reference models to share base weights while maintaining distinct adapters.

`RLEngine._init_backbone_sharing_map()` in `tunix/rl/rl_cluster.py` populates the backbone sharing map based on mesh alignment between `ACTOR`, `ROLLOUT`, and `REFERENCE` roles [tunix/rl/rl_cluster.py:160-185]().

Sources: [tunix/rl/utils.py:101-133](), [tunix/rl/rl_cluster.py:160-185]()

---

## Memory Management

Memory management utilities control parameter placement and offloading across device HBM and host memory.

### Memory Kind Placement

The `put_params_on_memory_kind(params, memory_kind)` function in `tunix/rl/utils.py` transfers parameter PyTrees between memory spaces [tunix/rl/utils.py:207-224]():
- Supported kinds: `"device"`, `"pinned_host"`, `"unpinned_host"` [tunix/rl/utils.py:212-216]().
- Preserves existing sharding structures while updating the target memory tier [tunix/rl/utils.py:223]().

`RLEngine` integrates CPU offloading via `ClusterConfig.offload_to_cpu`, moving inactive models (such as reference or reward models) to host memory (`pinned_host`) to conserve accelerator HBM [tunix/rl/rl_cluster.py:87-142]().

Sources: [tunix/rl/utils.py:207-224](), [tunix/rl/rl_cluster.py:87-142]()

---

## Critic Model Creation

For algorithms like PPO that require a value function, Tunix provides utility constructors to derive critic models from actor architectures.

The `create_critic_model()` function and `TransformerWithScoreHead` class in `tunix/rl/utils.py` handle this [tunix/rl/utils.py:227-250]():
- Copies the actor model graph and state structure [tunix/rl/utils.py:231-235]().
- Replaces the language modeling head (`lm_head`) with a linear score head projecting hidden states to a scalar dimension (`[B, T, 1]`) [tunix/rl/utils.py:236-250]().

Sources: [tunix/rl/utils.py:227-250]()

---

## PyTree Utilities

Tunix uses helper functions to inspect and serialize model and data states:
- `to_flat_dict(tree)` [tunix/rl/utils.py:72-78](): Flattens an NNX State or PyTree into a dictionary with tuple path keys.
- `get_pytree_mesh_info(tree)` [tunix/rl/utils.py:81-98](): Extracts and validates the uniform JAX `Mesh` across all sharded leaves in a PyTree.

Sources: [tunix/rl/utils.py:72-98]()

---

# Page: Agentic RL (Experimental)

# Agentic RL (Experimental)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/deepscaler/train_deepscaler_nb.py](examples/deepscaler/train_deepscaler_nb.py)
- [examples/deepswe/train_deepswe_nb.py](examples/deepswe/train_deepswe_nb.py)
- [tests/experimental/worker/trainer_worker_test.py](tests/experimental/worker/trainer_worker_test.py)
- [tests/rl/agentic/agentic_grpo_learner_test.py](tests/rl/agentic/agentic_grpo_learner_test.py)
- [tests/rl/agentic/agentic_rl_learner_test.py](tests/rl/agentic/agentic_rl_learner_test.py)
- [tests/rl/agentic/trajectory/trajectory_collect_engine_test.py](tests/rl/agentic/trajectory/trajectory_collect_engine_test.py)
- [tests/rl/packing_test.py](tests/rl/packing_test.py)
- [tunix/rl/agentic/agentic_grpo_learner.py](tunix/rl/agentic/agentic_grpo_learner.py)
- [tunix/rl/agentic/agentic_rl_learner.py](tunix/rl/agentic/agentic_rl_learner.py)
- [tunix/rl/agentic/agents/agent_types.py](tunix/rl/agentic/agents/agent_types.py)
- [tunix/rl/agentic/trajectory/trajectory_collect_engine.py](tunix/rl/agentic/trajectory/trajectory_collect_engine.py)

</details>



## Purpose and Scope

This document provides a high-level overview of Tunix's experimental Agentic RL framework, designed for training language models through multi-turn interactions, tool use, and asynchronous trajectory collection. Unlike standard single-turn reinforcement learning ([Reinforcement Learning (RL)](#4.2)), Agentic RL allows models to act as interactive agents that observe environment states, execute tools, and receive step-wise feedback before completing a task.

This is a parent page. For detailed technical specifications, consult the following child pages:
- For architecture, components, and async orchestration, see [Agentic RL Architecture](#4.3.1).
- For algorithmic details, policy versioning, and importance sampling, see [Agentic GRPO Implementation](#4.3.2).
- For agent interfaces, environments, tool managers, and parsers, see [Agents, Environments, Tools, and Parsers](#4.3.3).

Sources: [tunix/rl/agentic/agentic_rl_learner.py:15-60](), [tunix/rl/agentic/trajectory/trajectory_collect_engine.py:15-35]()

## Overview and Core Architecture

Agentic RL extends Tunix's training stack to handle iterative conversation loops. The framework coordinates several subsystems: an asynchronous learner (`AgenticRLLearner`), a rollout orchestrator (`RolloutOrchestrator`), episode execution engines (`TrajectoryCollectEngine`), and agent-environment definitions.

```mermaid
graph TB
    subgraph "Training Stack"
        Learner["AgenticRLLearner<br/>(agentic_rl_learner.py)"]
        GRPO["GRPOLearner<br/>(agentic_grpo_learner.py)"]
    end
    
    subgraph "Asynchronous Pipeline"
        Orchestrator["RolloutOrchestrator<br/>(rollout_orchestrator.py)"]
        Engine["TrajectoryCollectEngine<br/>(trajectory_collect_engine.py)"]
    end
    
    subgraph "Environment and Agents"
        Agent["ConversationAgentBase<br/>(base_agent.py)"]
        Env["BaseTaskEnv<br/>(base_environment.py)"]
    end
    
    Learner --> GRPO
    Learner --> Orchestrator
    Orchestrator --> Engine
    Engine --> Agent
    Engine --> Env
    
    style Learner fill:#none
    style Orchestrator fill:#none
    style Engine fill:#none
```
Sources: [tunix/rl/agentic/agentic_rl_learner.py:101-140](), [tunix/rl/agentic/trajectory/trajectory_collect_engine.py:43-110]()

## Child Topics Summary

### 1. Agentic RL Architecture & Async Orchestration
The core training loop relies on an asynchronous producer-consumer architecture. `AgenticRLLearner` manages the interaction between the main JAX training loop and background trajectory collection. `RolloutOrchestrator` schedules concurrent episodes across multiple rollout workers using a group queue manager, while `TrajectoryCollectEngine` drives individual multi-turn loops.
- For complete architecture details, see [Agentic RL Architecture](#4.3.1).

Sources: [tunix/rl/agentic/agentic_rl_learner.py:101-180]()

### 2. Agentic GRPO Implementation
The primary algorithm implemented for agentic tasks is Group-wise Reward Policy Optimization (`GRPOLearner`). It handles group-relative advantage computation over multi-turn episodes, off-policy filtering via explicit policy versioning, and truncated importance sampling (TIS) to stabilize updates when sampler-trainer log-probability divergence occurs.
- For algorithm mechanics and code pointers, see [Agentic GRPO Implementation](#4.3.2).

Sources: [tunix/rl/agentic/agentic_grpo_learner.py:15-152]()

### 3. Agents, Environments, Tools, and Parsers
Agentic tasks require modular abstractions for conversation management and external interactions. The framework defines base, model, and tool agents (`ConversationAgentBase`, `ModelAgent`), task and tool environments (`BaseTaskEnv`, `TaskEnvironment`), tool managers, reward plugins, and chat-template/tool parsers.
- For detailed component APIs, see [Agents, Environments, Tools, and Parsers](#4.3.3).

Sources: [tunix/rl/agentic/agents/base_agent.py:1-40](), [tunix/rl/agentic/environments/base_environment.py:1-40]()

---

# Page: Agentic RL Architecture

# Agentic RL Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/deepscaler/train_deepscaler_nb.py](examples/deepscaler/train_deepscaler_nb.py)
- [examples/deepswe/train_deepswe_nb.py](examples/deepswe/train_deepswe_nb.py)
- [tests/experimental/queue_manager/trajectory_queue_manager_test.py](tests/experimental/queue_manager/trajectory_queue_manager_test.py)
- [tests/experimental/worker/trainer_worker_test.py](tests/experimental/worker/trainer_worker_test.py)
- [tests/generate/vllm_driver_test.py](tests/generate/vllm_driver_test.py)
- [tests/rl/agentic/agentic_grpo_learner_test.py](tests/rl/agentic/agentic_grpo_learner_test.py)
- [tests/rl/agentic/agentic_rl_learner_test.py](tests/rl/agentic/agentic_rl_learner_test.py)
- [tests/rl/agentic/pipeline/rollout_orchestrator_test.py](tests/rl/agentic/pipeline/rollout_orchestrator_test.py)
- [tests/rl/agentic/queue_manager/group_queue_manager_test.py](tests/rl/agentic/queue_manager/group_queue_manager_test.py)
- [tests/rl/agentic/trajectory/trajectory_collect_engine_test.py](tests/rl/agentic/trajectory/trajectory_collect_engine_test.py)
- [tests/rl/packing_test.py](tests/rl/packing_test.py)
- [tests/utils/trajectory_logger_test.py](tests/utils/trajectory_logger_test.py)
- [tunix/experimental/queue_manager/trajectory_queue_manager.py](tunix/experimental/queue_manager/trajectory_queue_manager.py)
- [tunix/generate/vllm_async_driver.py](tunix/generate/vllm_async_driver.py)
- [tunix/rl/agentic/agentic_grpo_learner.py](tunix/rl/agentic/agentic_grpo_learner.py)
- [tunix/rl/agentic/agentic_rl_learner.py](tunix/rl/agentic/agentic_rl_learner.py)
- [tunix/rl/agentic/agents/agent_types.py](tunix/rl/agentic/agents/agent_types.py)
- [tunix/rl/agentic/pipeline/rollout_orchestrator.py](tunix/rl/agentic/pipeline/rollout_orchestrator.py)
- [tunix/rl/agentic/queue_manager/group_queue_manager.py](tunix/rl/agentic/queue_manager/group_queue_manager.py)
- [tunix/rl/agentic/trajectory/trajectory_collect_engine.py](tunix/rl/agentic/trajectory/trajectory_collect_engine.py)
- [tunix/utils/trajectory_logger.py](tunix/utils/trajectory_logger.py)

</details>



## Purpose and Scope

This document explains the experimental agentic reinforcement learning (RL) architecture in Tunix (`tunix/rl/agentic/`), designed to support multi-turn agent-environment interactions, tool use, and asynchronous trajectory collection. It covers core classes such as `AgenticRLLearner`, `RolloutOrchestrator`, `GroupQueueManager`, and `TrajectoryCollectEngine`, along with the producer-consumer async pattern that decouples parallel trajectory generation from model updates.

Sources: `tunix/rl/agentic/agentic_rl_learner.py:15-186]`, `tunix/rl/agentic/pipeline/rollout_orchestrator.py:47-90]`, `tunix/rl/agentic/queue_manager/group_queue_manager.py:37-96]`, `tunix/rl/agentic/trajectory/trajectory_collect_engine.py:43-125]()

## Architecture Overview and Code Entity Mapping

The agentic RL framework translates natural language specifications of agentic loops and reinforcement learning objectives into concrete JAX/Python code entities. The diagram below bridges the natural language conceptual space to the exact code classes and files implemented in Tunix.

### Natural Language to Code Entity Space

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Learner[""Agentic RL Learner""]
        NL_Orchestrator[""Parallel Rollout Orchestrator""]
        NL_Queue[""Group Queue Manager""]
        NL_Engine[""Single Episode Trajectory Engine""]
        NL_Config[""Algorithm Configuration""]
    end

    subgraph "Code Entity Space"
        CE_Learner[""AgenticRLLearner<br/>tunix/rl/agentic/agentic_rl_learner.py:101""]
        CE_Grpo[""GRPOLearner<br/>tunix/rl/agentic/agentic_grpo_learner.py""]
        CE_Orchestrator[""RolloutOrchestrator<br/>tunix/rl/agentic/pipeline/rollout_orchestrator.py:47""]
        CE_Queue[""GroupQueueManager<br/>tunix/rl/agentic/queue_manager/group_queue_manager.py:37""]
        CE_Engine[""TrajectoryCollectEngine<br/>tunix/rl/agentic/trajectory/trajectory_collect_engine.py:43""]
        CE_Config[""AgenticRLConfig<br/>tunix/rl/agentic/agentic_rl_learner.py:67""]
    end

    NL_Learner -.-> CE_Learner
    NL_Learner -.-> CE_Grpo
    NL_Orchestrator -.-> CE_Orchestrator
    NL_Queue -.-> CE_Queue
    NL_Engine -.-> CE_Engine
    NL_Config -.-> CE_Config

    style CE_Learner fill:#f9f9f9,stroke:#333,stroke-width:1px
    style CE_Grpo fill:#f9f9f9,stroke:#333,stroke-width:1px
    style CE_Orchestrator fill:#f9f9f9,stroke:#333,stroke-width:1px
    style CE_Queue fill:#f9f9f9,stroke:#333,stroke-width:1px
    style CE_Engine fill:#f9f9f9,stroke:#333,stroke-width:1px
    style CE_Config fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: `tunix/rl/agentic/agentic_rl_learner.py:67-101]`, `tunix/rl/agentic/pipeline/rollout_orchestrator.py:47-85]`, `tunix/rl/agentic/queue_manager/group_queue_manager.py:37-63]`, `tunix/rl/agentic/trajectory/trajectory_collect_engine.py:43-71]()

## Core Components

### AgenticRLLearner Base Class

`AgenticRLLearner` (`tunix/rl/agentic/agentic_rl_learner.py`) is the abstract base class managing asynchronous agentic RL workflows. It wraps an `RLEngine` (`rl_engine`), initializes reward managers via `function_registry`, sets external management flags on trainers, and coordinates the producer-consumer async queues.

The base configuration is defined by `AgenticRLConfig`:

```python
@dataclasses.dataclass(slots=True, kw_only=True)
class AgenticRLConfig(algo_config_lib.AlgorithmConfig):
  system_prompt: str = ""
  reward_manager: str = "agentic-sequence-level"
  max_response_length: int = 1024
  max_concurrency: int = 32
  off_policy_steps: int = 0
  num_generations: int = 1
  num_iterations: int = 1
  episode_timeout: float = 1800.0
  filter_statuses: Optional[Set] = None
  overlong_filter: bool = False
  use_rollout_logps: bool = True
```

Sources: `tunix/rl/agentic/agentic_rl_learner.py:67-96]`, `tunix/rl/agentic/agentic_rl_learner.py:101-170]()

### RolloutOrchestrator

`RolloutOrchestrator` (`tunix/rl/agentic/pipeline/rollout_orchestrator.py`) manages concurrent execution of multiple agent-environment pairs using `TrajectoryCollectEngine` instances. It coordinates batching through `GroupQueueManager` and uses a `RolloutSyncLock` to synchronize rollouts.

Key methods include `_collect_trajectory()`, `_run_and_queue_one_episode()`, and `_runner()` which runs the episodic loop for each pair `[tunix/rl/agentic/pipeline/rollout_orchestrator.py:91-176]()`.

Sources: `tunix/rl/agentic/pipeline/rollout_orchestrator.py:47-90]`, `tunix/rl/agentic/pipeline/rollout_orchestrator.py:91-176]()`

### Group Queue Manager

`GroupQueueManager` (`tunix/rl/agentic/queue_manager/group_queue_manager.py`) manages collections of items grouped by pluggable strategies (such as `group_id` or prompt indices). 

- **Buckets**: Items are accumulated in `self._buckets` until a group reaches `group_size` or satisfies `group_fn` `[tunix/rl/agentic/queue_manager/group_queue_manager.py:74-86]()`.
- **Filtering**: Candidate groups pass through `filter_fn` to separate valid items from filtered-out items `[tunix/rl/agentic/queue_manager/group_queue_manager.py:158-171]()`.
- **Concurrency**: Consumers await ready groups using `asyncio.Lock` and `asyncio.Event` (`self._have_ready`) `[tunix/rl/agentic/queue_manager/group_queue_manager.py:98-100]`, `[tunix/rl/agentic/queue_manager/group_queue_manager.py:182-195]()`.

Sources: `tunix/rl/agentic/queue_manager/group_queue_manager.py:37-96]`, `tunix/rl/agentic/queue_manager/group_queue_manager.py:128-195]()`

### TrajectoryCollectEngine

`TrajectoryCollectEngine` (`tunix/rl/agentic/trajectory/trajectory_collect_engine.py`) executes complete rollout episodes by managing the interaction loop between an LLM-based agent (`ConversationAgentBase`) and a task environment (`BaseTaskEnv`) `[tunix/rl/agentic/trajectory/trajectory_collect_engine.py:43-54]()`.

It supports running synchronous functions via `_run_with_timing` in executors, tracks environment latencies (`env_time`), computes Monte Carlo returns, and respects response token limits and timeouts `[tunix/rl/agentic/trajectory/trajectory_collect_engine.py:106-170]()`.

Sources: `tunix/rl/agentic/trajectory/trajectory_collect_engine.py:43-125]`, `tunix/rl/agentic/trajectory/trajectory_collect_engine.py:146-172]()`

## Producer-Consumer Async Pattern

The agentic RL pipeline operates via an asynchronous producer-consumer architecture, decoupling trajectory generation from gradient updates.

### Asynchronous Data Flow Diagram

```mermaid
graph TB
    subgraph "Producer Loop (Async)"
        Dataset["Dataset Iterator<br/>(Prompts)"]
        PromptQ["Prompt Queue<br/>(queue.Queue)"]
        Producer["_producer()<br/>(Async Coroutine)"]
        Orchestrator["RolloutOrchestrator<br/>(_runner tasks)"]
        Engine["TrajectoryCollectEngine<br/>(Agent-Env Interaction)"]
        TrainDataQ["Train Data Queue<br/>(queue.Queue)"]
    end

    subgraph "Consumer Loop (Main Trainer)"
        Consumer["_data_consumer_batch_generator()"]
        Trainer["rl_engine.actor_trainer.update()"]
        Sync["sync_weights()<br/>(Policy Version Increment)"]
    end

    Dataset --> PromptQ
    PromptQ --> Producer
    Producer --> Orchestrator
    Orchestrator --> Engine
    Engine --> TrainDataQ
    TrainDataQ --> Consumer
    Consumer --> Trainer
    Trainer --> Sync
    Sync -.->|"Updated Weights"| Engine

    style PromptQ fill:#f9f9f9,stroke:#333,stroke-width:1px
    style TrainDataQ fill:#f9f9f9,stroke:#333,stroke-width:1px
```

### Async Iterator and Queue Synchronization

`AgenticRLLearner` defines an internal `_AsyncQueueIterator` class that bridges synchronous `queue.Queue` instances to asynchronous iteration loops using `loop.run_in_executor(None, self.q.get)` `[tunix/rl/agentic/agentic_rl_learner.py:104-123]()`. 

Sources: `tunix/rl/agentic/agentic_rl_learner.py:101-123]()`

---

# Page: Agentic GRPO Implementation

# Agentic GRPO Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/deepscaler/train_deepscaler_nb.py](examples/deepscaler/train_deepscaler_nb.py)
- [examples/deepswe/train_deepswe_nb.py](examples/deepswe/train_deepswe_nb.py)
- [tests/experimental/worker/trainer_worker_test.py](tests/experimental/worker/trainer_worker_test.py)
- [tests/rl/agentic/agentic_grpo_learner_test.py](tests/rl/agentic/agentic_grpo_learner_test.py)
- [tests/rl/agentic/agentic_rl_learner_test.py](tests/rl/agentic/agentic_rl_learner_test.py)
- [tests/rl/agentic/agentic_utils_test.py](tests/rl/agentic/agentic_utils_test.py)
- [tests/rl/agentic/trajectory/trajectory_collect_engine_test.py](tests/rl/agentic/trajectory/trajectory_collect_engine_test.py)
- [tests/rl/packing_test.py](tests/rl/packing_test.py)
- [tunix/rl/agentic/agentic_grpo_learner.py](tunix/rl/agentic/agentic_grpo_learner.py)
- [tunix/rl/agentic/agentic_rl_learner.py](tunix/rl/agentic/agentic_rl_learner.py)
- [tunix/rl/agentic/agents/agent_types.py](tunix/rl/agentic/agents/agent_types.py)
- [tunix/rl/agentic/trajectory/trajectory_collect_engine.py](tunix/rl/agentic/trajectory/trajectory_collect_engine.py)
- [tunix/rl/agentic/utils.py](tunix/rl/agentic/utils.py)

</details>



This page documents the implementation of Group Relative Policy Optimization (GRPO) for agentic reinforcement learning tasks in Tunix. Agentic GRPO extends standard GRPO to support multi-turn agent-environment interactions where the model acts as an agent that can observe feedback, take sequential actions, handle policy versioning, off-policy filtering, and truncated importance sampling.

For standard (non-agentic) GRPO training on single-turn completion tasks, see [GRPO and PPO Learners](#4.2.2). For the base infrastructure components (trajectory collection, orchestration), see [Agentic RL Architecture](#4.3.1).

## Overview

Agentic GRPO implements policy optimization for multi-turn conversational tasks where:
- An LLM-based agent interacts with an environment over multiple steps
- Each step produces an observation, reward, and done signal
- Complete trajectories (episodes) are collected and used for training
- Multiple trajectories per prompt are generated to compute group-relative advantages
- Training supports truncated importance-sampling (TIS) for residual mismatch correction between the rollout sampler and the trainer's recomputed log-probabilities

Sources: [tunix/rl/agentic/agentic_grpo_learner.py:15-28]()

## Core Components

### GRPOLearner and GRPOConfig

`GRPOLearner` orchestrates generating multiple text completions per prompt, computing rewards/advantages via the GRPO algorithm, and training the actor model. `GRPOConfig` defines hyperparameters such as `num_generations`, `num_iterations`, `beta`, `epsilon`, `sampler_is`, and `sampler_is_threshold`.

```mermaid
graph TB
    subgraph "Code Entity Space: tunix/rl/agentic/agentic_grpo_learner.py"
        AgenticRLLearner["AgenticRLLearner"]
        GRPOLearner["GRPOLearner"]
        GRPOConfig["GRPOConfig"]
        
        AgenticRLLearner --> GRPOLearner
        GRPOConfig -.configures.-> GRPOLearner
    end
    
    subgraph "Natural Language Space: Algorithm Configuration"
        ConfigDesc["Defines num_generations (G),<br/>num_iterations (μ), KL beta,<br/>epsilon clipping, and TIS settings"]
        GRPOConfig -.-> ConfigDesc
    end
```

Sources: [tunix/rl/agentic/agentic_grpo_learner.py:62-152](), [tunix/rl/agentic/agentic_rl_learner.py:101-110]()

### Truncated Importance Sampling (TIS) & Force On-Policy Ratio

When training off-policy or using separate rollout engines, mismatch between the rollout sampler and trainer log-probabilities can destabilize gradient updates. `GRPOConfig` exposes parameters to mitigate this:
- `sampler_is`: Set to `"token"` to enable per-token Truncated Importance Sampling (TIS) weights. It computes detached weights $w_t = \text{clip}(\exp(\text{clip}(\text{trainer\_logp}_t - \text{sampler\_logp}_t, \pm 20)), \text{max}=\text{threshold})$.
- `force_on_policy_ratio`: Pins the surrogate ratio to $1.0$ by setting $\text{old\_logp} := \text{stop\_gradient}(\text{current\_logp})$ when `num_iterations == 1`.

Sources: [tunix/rl/agentic/agentic_grpo_learner.py:88-146]()

## Trajectory Collection and Multi-Turn Episodes

The `TrajectoryCollectEngine` facilitates asynchronous collection of rollouts by managing the interaction loop between an LLM-based agent and an environment.

```mermaid
graph TB
    subgraph "Code Entity Space: trajectory_collect_engine.py"
        TCE["TrajectoryCollectEngine"]
        Agent["ConversationAgentBase"]
        Env["BaseTaskEnv"]
        RolloutOut["base_rollout.RolloutOutput"]
        
        TCE --> Agent
        TCE --> Env
        Agent --> RolloutOut
    end
    
    subgraph "Natural Language Space: Multi-Turn Execution"
        Loop["Reset → Step Loop → Final Reward → MC Return Calculation"]
        TCE -.-> Loop
    end
```

Sources: [tunix/rl/agentic/trajectory/trajectory_collect_engine.py:43-112](), [tunix/rl/agentic/agents/base_agent.py](), [tunix/rl/agentic/environments/base_environment.py]()

## Testing and Validation

The test suite in `tests/rl/agentic/agentic_grpo_learner_test.py` validates components such as `GRPOLearner`, exception propagation, mock vocabularies, and trajectory collection mechanics.

Sources: [tests/rl/agentic/agentic_grpo_learner_test.py:1-225]()

## Sources
- [tunix/rl/agentic/agentic_grpo_learner.py]()
- [tunix/rl/agentic/trajectory/trajectory_collect_engine.py]()
- [tunix/rl/agentic/agentic_rl_learner.py]()
- [tests/rl/agentic/agentic_grpo_learner_test.py]()

---

# Page: Agents, Environments, Tools, and Parsers

# Agents, Environments, Tools, and Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/rl/agentic/parser/chat_template_parser/chat_template_parser_test.py](tests/rl/agentic/parser/chat_template_parser/chat_template_parser_test.py)
- [tests/rl/agentic/rewards/reward_test.py](tests/rl/agentic/rewards/reward_test.py)
- [tests/rl/agentic/tools/agentic_tool_test.py](tests/rl/agentic/tools/agentic_tool_test.py)
- [tests/rl/agentic/tools/calculator_test.py](tests/rl/agentic/tools/calculator_test.py)
- [tunix/rl/agentic/agents/base_agent.py](tunix/rl/agentic/agents/base_agent.py)
- [tunix/rl/agentic/agents/model_agent.py](tunix/rl/agentic/agents/model_agent.py)
- [tunix/rl/agentic/agents/tool_agent.py](tunix/rl/agentic/agents/tool_agent.py)
- [tunix/rl/agentic/environments/base_environment.py](tunix/rl/agentic/environments/base_environment.py)
- [tunix/rl/agentic/environments/task_environment.py](tunix/rl/agentic/environments/task_environment.py)
- [tunix/rl/agentic/environments/tool_environment.py](tunix/rl/agentic/environments/tool_environment.py)
- [tunix/rl/agentic/parser/chat_template_parser/parser.py](tunix/rl/agentic/parser/chat_template_parser/parser.py)
- [tunix/rl/agentic/parser/tool_parser/tool_parser_base.py](tunix/rl/agentic/parser/tool_parser/tool_parser_base.py)
- [tunix/rl/agentic/rewards/reward.py](tunix/rl/agentic/rewards/reward.py)
- [tunix/rl/agentic/tools/base_tool.py](tunix/rl/agentic/tools/base_tool.py)
- [tunix/rl/agentic/tools/calculator_tool.py](tunix/rl/agentic/tools/calculator_tool.py)
- [tunix/rl/agentic/tools/tool_manager.py](tunix/rl/agentic/tools/tool_manager.py)
- [tunix/utils/immutable.py](tunix/utils/immutable.py)

</details>



## Purpose and Scope
This document covers Section 4.3.3 of the Tunix documentation, detailing the agentic RL framework's core abstractions. Specifically, it explains base, model, and tool agents (`LLMBaseAgent`, `ConversationAgentBase`, `ModelAgent`, `ToolAgent`), task and tool environments (`BaseEnv`, `BaseTaskEnv`, `TaskEnvironment`, `ToolEnvironment`), the tool management system and built-in calculator tool (`BaseTool`, `ToolManager`, `CalculatorTool`), reward plugins and registries (`reward.py`), and chat-template/tool parsers (`BaseChatTemplateParser`, `DefaultChatTemplateParser`, `QwenChatTemplateParser`).

---

## 1. Agent Architecture

Tunix's agent stack is structured around the `LLMBaseAgent` abstract base class and extended via `ConversationAgentBase` to support multi-turn conversations and trajectory recording for reinforcement learning.

### Class Hierarchy and Interfaces
* `LLMBaseAgent` [tunix/rl/agentic/agents/base_agent.py:36-115]() provides properties for `chat_completions` and `trajectory`, along with environment and model update hooks (`update_from_env`, `update_from_model`, and their asynchronous variants).
* `ConversationAgentBase` [tunix/rl/agentic/agents/base_agent.py:116-190]() builds upon `LLMBaseAgent`, maintaining internal message histories (`_messages`) and step-based trajectories (`_trajectory`).
* `ModelAgent` [tunix/rl/agentic/agents/model_agent.py:23-49]() is a concrete agent optimized for single-turn interactions, taking the environment observation, querying the model, and directly returning the model's textual output as an action.
* `ToolAgent` [tunix/rl/agentic/agents/tool_agent.py:31-160]() supports multi-turn tool use by integrating a `ToolManager` and a model-specific `ToolParser`, converting raw LLM outputs into structured tool calls.

```mermaid
classDiagram
    class LLMBaseAgent {
        <<abstract>>
        +chat_completions list[dict]
        +trajectory Trajectory
        +update_from_env(...)
        +update_from_model(...)
        +reset()
    }
    class ConversationAgentBase {
        #_messages list[dict]
        #_trajectory Trajectory
        +_init_messages(system_prompt)
        +_observation_to_messages(...)
    }
    class ModelAgent {
        +update_from_model(response) Action
    }
    class ToolAgent {
        +tool_manager ToolManager
        +tool_parser ToolParser
        +tools_prompt str
        +update_from_model(response) Action
    }
    LLMBaseAgent <|-- ConversationAgentBase
    ConversationAgentBase <|-- ModelAgent
    ConversationAgentBase <|-- ToolAgent
```
*Sources: `tunix/rl/agentic/agents/base_agent.py`, `tunix/rl/agentic/agents/model_agent.py`, `tunix/rl/agentic/agents/tool_agent.py`*

---

## 2. Environments: Task and Tool Execution

Environments govern the dynamics of state transitions, step limits, and reward computation.

### Core Environment Abstractions
* `BaseEnv` [tunix/rl/agentic/environments/base_environment.py:58-186]() defines the minimal abstract interface with `reset()`, `step()`, `step_async()`, and `from_dict()`.
* `BaseTaskEnv` adds episode accounting via `max_steps` and wraps execution around `EnvStepResult` dataclass containers [tunix/rl/agentic/environments/base_environment.py:38-56]().
* `TaskEnvironment` [tunix/rl/agentic/environments/task_environment.py:25-117]() enforces `max_steps=1`, evaluating single responses immediately using a provided `reward_fn`.
* `ToolEnvironment` [tunix/rl/agentic/environments/tool_environment.py:35-187]() supports multi-step interactions where agents can invoke external tools through the `ToolManager`, accumulating outputs in observation dictionaries until a `finish` action or `max_steps` is reached.

```mermaid
graph TD
    A["BaseEnv"] --> B["BaseTaskEnv"]
    B --> C["TaskEnvironment (max_steps=1)"]
    B --> D["ToolEnvironment (Multi-turn, max_steps=N)"]
    D --> E["ToolManager"]
    E --> F["BaseTool Subclasses"]
```
*Sources: `tunix/rl/agentic/environments/base_environment.py`, `tunix/rl/agentic/environments/task_environment.py`, `tunix/rl/agentic/environments/tool_environment.py`*

---

## 3. Tool Management and Calculator Tool

The tool subsystem provides immutable tool definitions, validation schemas, and execution managers.

### Tool Components
* `ToolCall` and `ToolOutput` [tunix/rl/agentic/tools/base_tool.py:36-74]() encapsulate invocation requests and results. `ToolOutput` formats values (dicts, lists, strings, errors) into human-readable representations.
* `BaseTool` [tunix/rl/agentic/tools/base_tool.py:94-189]() uses `immutable.ImmutableMeta` to prevent post-initialization modifications. Subclasses implement `get_json_schema()` and `apply()` or `apply_async()`.
* `ToolManager` coordinates tool discovery, JSON/MCP schema generation, and synchronous/asynchronous execution by routing calls to registered `BaseTool` instances.
* `CalculatorTool` provides safe mathematical evaluations utilized in math-reasoning and agentic tasks.

```mermaid
classDiagram
    class BaseTool {
        <<abstract>>
        +str name
        +str description
        +get_json_schema() dict
        +to_mcp_json() dict
        +apply(**kwargs) ToolOutput
        +apply_async(**kwargs) ToolOutput
    }
    class CalculatorTool {
        +get_json_schema() dict
        +apply(expr) ToolOutput
    }
    class ToolManager {
        -_tool_dict dict
        +names list
        +get_json_schema() list
        +run(name, **kwargs) ToolOutput
        +run_async(name, **kwargs) ToolOutput
    }
    BaseTool <|-- CalculatorTool
    ToolManager o-- BaseTool
```
*Sources: `tunix/rl/agentic/tools/base_tool.py`, `tests/rl/agentic/tools/agentic_tool_test.py`*

---

## 4. Reward Plugins and Registries

The reward plugin system [`tunix/rl/agentic/rewards/reward.py`] provides a global registry (`_REGISTRY`) to support configuration-driven reward engineering.

### Built-in Reward Functions
* `exact_match` [tunix/rl/agentic/rewards/reward.py:90-107](): Evaluates binary string equivalence after whitespace stripping against `task["ground_truth"]`.
* `is_two_reward` [tunix/rl/agentic/rewards/reward.py:139-160](): Checks if numerical evaluation of the action equals `2.0`.
* `calculate_reward` [tunix/rl/agentic/rewards/reward.py:202-217](): Parses and evaluates mathematical expressions securely via AST nodes (`_safe_eval`), scoring answers within tolerance.
* `combine_rewards` [tunix/rl/agentic/rewards/reward.py:109-135](): Composes weighted linear combinations of multiple registered reward functions.

```mermaid
graph LR
    subgraph RewardRegistry ["tunix.rl.agentic.rewards.reward"]
        R1["exact_match"]
        R2["is_two"]
        R3["calculate"]
        R4["dummy"]
    end
    T["Task + Action"] --> R1 & R2 & R3 & R4
    R1 & R2 & R3 --> O["RewardOutput (score, metadata)"]
```
*Sources: `tunix/rl/agentic/rewards/reward.py`, `tests/rl/agentic/rewards/reward_test.py`*

---

## 5. Chat-Template and Tool Parsers

Tunix translates chat messages into model-specific prompts via parser classes inheriting from `BaseChatTemplateParser` [tunix/rl/agentic/parser/chat_template_parser/parser.py:49-164]().

### Parser Architecture
* `TokenConfig` manages control tokens (`bos_token`, `eos_token`, `eot_token`, `system_token`, `user_token`, `assistant_token`, `tool_start_token`, etc.).
* `DefaultChatTemplateParser` delegates directly to the tokenizer's `apply_chat_template` method.
* `QwenChatTemplateParser` and `LlamaChatTemplateParser` implement explicit role formatting, control token sanitization, and support for multi-turn incremental rendering via `is_first_msg` and `message_separator`.

```mermaid
classDiagram
    class BaseChatTemplateParser {
        <<abstract>>
        +TokenConfig tokens
        +str generation_prompt
        +_init_tokens() TokenConfig
        +_init_generation_prompt() str
        +parse(messages, add_generation_prompt, is_first_msg) str
        +_parse_message(message) str
    }
    class DefaultChatTemplateParser {
        +parse(...) str
    }
    class QwenChatTemplateParser {
        +_init_tokens() TokenConfig
    }
    class LlamaChatTemplateParser {
        +_init_tokens() TokenConfig
    }
    BaseChatTemplateParser <|-- DefaultChatTemplateParser
    BaseChatTemplateParser <|-- QwenChatTemplateParser
    BaseChatTemplateParser <|-- LlamaChatTemplateParser
```
*Sources: `tunix/rl/agentic/parser/chat_template_parser/parser.py`, `tests/rl/agentic/parser/chat_template_parser/chat_template_parser_test.py`*

---

# Page: Knowledge Distillation

# Knowledge Distillation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/distillation/distillation_trainer_test.py](tests/distillation/distillation_trainer_test.py)
- [tests/distillation/strategies/logit_test.py](tests/distillation/strategies/logit_test.py)
- [tunix/distillation/distillation_trainer.py](tunix/distillation/distillation_trainer.py)
- [tunix/distillation/strategies/base_strategy.py](tunix/distillation/strategies/base_strategy.py)
- [tunix/distillation/strategies/logit.py](tunix/distillation/strategies/logit.py)

</details>



## Purpose and Scope

This document covers the high-level knowledge distillation framework in Tunix, which enables training smaller student models to mimic larger teacher models for model compression. Knowledge distillation is one of the core training paradigms in Tunix, complementing Supervised Fine-Tuning (see [Supervised Fine-Tuning (SFT)](#4.1)) and Reinforcement Learning (see [Reinforcement Learning (RL)](#4.2)).

As a parent page, this document provides a high-level overview of the distillation architecture and strategies. For deep technical details, see the child pages:
- For the trainer architecture and loop mechanics, see [DistillationTrainer and Workflow](#4.4.1).
- For strategy implementations, loss computations, and feature extraction, see [Distillation Strategies](#4.4.2).

---

## Overview of Knowledge Distillation

Knowledge distillation in Tunix transfers insights from a pre-trained `teacher_model` to a `student_model` using specialized loss functions managed by `DistillationTrainer` [tunix/distillation/distillation_trainer.py:41-51](). Rather than relying solely on hard ground-truth labels, the student learns from the softened output distributions or intermediate features of the teacher.

The following diagram maps the high-level distillation concepts to their concrete code entities in the codebase:

```mermaid
graph TB
    subgraph "Natural Language Space"
        TeacherConcept["Teacher Model (Large Reference)"]
        StudentConcept["Student Model (Compact Target)"]
        StrategyConcept["Distillation Strategy (Loss & Transfer)"]
        TrainerConcept["Distillation Trainer (Orchestrator)"]
    end
    
    subgraph "Code Entity Space"
        TeacherModule["nnx.Module<br/>(teacher_model)"]
        StudentModule["nnx.Module<br/>(student_model)"]
        BaseStrat["BaseStrategy<br/>(tunix/distillation/strategies/base_strategy.py)"]
        LogitStrat["LogitStrategy<br/>(tunix/distillation/strategies/logit.py)"]
        TrainerClass["DistillationTrainer<br/>(tunix/distillation/distillation_trainer.py)"]
    end
    
    TeacherConcept --> TeacherModule
    StudentConcept --> StudentModule
    StrategyConcept --> BaseStrat
    StrategyConcept --> LogitStrat
    TrainerConcept --> TrainerClass
```

**Sources:** [tunix/distillation/distillation_trainer.py:41-69](), [tunix/distillation/strategies/base_strategy.py:34-40](), [tunix/distillation/strategies/logit.py:27-34]()

---

## DistillationTrainer Architecture

The `DistillationTrainer` class extends `PeftTrainer` to coordinate both teacher and student models during the training loop [tunix/distillation/distillation_trainer.py:41-64](). It preprocesses models using strategies, handles custom input mappings via `gen_model_input_fn`, and computes combined losses [tunix/distillation/distillation_trainer.py:61-121]().

For detailed information on the `DistillationTrainer` setup, input preprocessing, and training lifecycle, see [DistillationTrainer and Workflow](#4.4.1).

**Sources:** [tunix/distillation/distillation_trainer.py:41-170]()

---

## Distillation Strategies

Distillation strategies are subclasses of `BaseStrategy` that encapsulate how teacher outputs and student outputs are compared [tunix/distillation/strategies/base_strategy.py:34-40](). Strategies such as `LogitStrategy` handle temperature scaling, KL divergence on probability distributions, and weighting against standard task cross-entropy loss [tunix/distillation/strategies/logit.py:27-167]().

The interaction between the trainer execution flow and strategy components is illustrated below:

```mermaid
graph LR
    subgraph "Execution Flow"
        TrainerRun["DistillationTrainer.train()<br/>(distillation_trainer.py)"]
        PrepareInputs["_prepare_inputs()<br/>(distillation_trainer.py)"]
        GetLoss["get_train_loss()<br/>(distillation_trainer.py)"]
    end
    
    subgraph "Strategy Logic"
        BaseClass["BaseStrategy<br/>(base_strategy.py)"]
        ComputeLoss["compute_loss()<br/>(logit.py)"]
    end
    
    TrainerRun --> PrepareInputs
    PrepareInputs --> GetLoss
    GetLoss --> BaseClass
    BaseClass --> ComputeLoss
```

For complete details on logit strategies, attention transfer, feature projection, and temperature configurations, see [Distillation Strategies](#4.4.2).

**Sources:** [tunix/distillation/distillation_trainer.py:108-165](), [tunix/distillation/strategies/base_strategy.py:127-140](), [tunix/distillation/strategies/logit.py:94-169]()

---

# Page: DistillationTrainer and Workflow

# DistillationTrainer and Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/distillation/distillation_trainer_test.py](tests/distillation/distillation_trainer_test.py)
- [tests/distillation/strategies/logit_test.py](tests/distillation/strategies/logit_test.py)
- [tunix/distillation/distillation_trainer.py](tunix/distillation/distillation_trainer.py)
- [tunix/distillation/strategies/base_strategy.py](tunix/distillation/strategies/base_strategy.py)
- [tunix/distillation/strategies/logit.py](tunix/distillation/strategies/logit.py)

</details>



## Purpose and Scope

This document covers the knowledge distillation training system in Tunix, focusing on the `DistillationTrainer` class, the underlying distillation strategy abstractions, and the end-to-end training loop workflow. Knowledge distillation enables model compression by training a smaller student model to mimic a larger teacher model's outputs and internal representations.

For details on specific distillation algorithms and loss functions (such as `LogitStrategy`), see [Agentic GRPO Implementation](#4.3.2). For the base training infrastructure shared across Tunix, see [PeftTrainer Base Class](#4.1.1).

Sources: `tunix/distillation/distillation_trainer.py:15-42` [tunix/distillation/distillation_trainer.py:15-42](), `tunix/distillation/strategies/base_strategy.py:1-40` [tunix/distillation/strategies/base_strategy.py:1-40]()

---

## Overview

The distillation training system consists of three primary components:
1. **`DistillationTrainer`**: Extends `peft_trainer.PeftTrainer` to orchestrate dual-model training, maintaining a trainable student model and a frozen teacher model [tunix/distillation/distillation_trainer.py:41-42]().
2. **`BaseStrategy` and Subclasses**: Implement specific distillation logic (e.g., logit distillation, attention transfer) managing forward functions and loss calculations [tunix/distillation/strategies/base_strategy.py:34-40](), [tunix/distillation/strategies/logit.py:27-33]().
3. **Data Pipeline and Inputs**: Formats batches via `TrainingInput` to carry tokenized inputs alongside teacher outputs [tunix/distillation/distillation_trainer.py:34-40]().

Sources: `tunix/distillation/distillation_trainer.py:41-80` [tunix/distillation/distillation_trainer.py:41-80](), `tunix/distillation/strategies/base_strategy.py:34-60` [tunix/distillation/strategies/base_strategy.py:34-60]()

---

## Distillation Training Architecture

The following diagram bridges natural language descriptions to the concrete code entities involved in setting up and executing distillation training.

```mermaid
graph TB
    subgraph "Code Entity Space"
        DT["DistillationTrainer<br/>tunix/distillation/distillation_trainer.py"]
        PT["PeftTrainer<br/>tunix/sft/peft_trainer.py"]
        BS["BaseStrategy<br/>tunix/distillation/strategies/base_strategy.py"]
        LS["LogitStrategy<br/>tunix/distillation/strategies/logit.py"]
        TI["TrainingInput<br/>tunix/distillation/distillation_trainer.py"]
        TC["TrainingConfig<br/>tunix/distillation/distillation_trainer.py"]
    end
    
    subgraph "Execution Flow"
        PreProc["strategy.pre_process_models()"]
        PrepInputs["_prepare_inputs()"]
        GetTeacher["strategy.get_teacher_outputs()"]
        TrainLoss["get_train_loss()"]
        EvalLoss["get_eval_loss()"]
    end

    DT -->|inherits| PT
    DT -->|uses| BS
    BS -->|implemented by| LS
    DT -->|processes| TI
    DT -->|configured by| TC
    DT -->|calls during init| PreProc
    DT -->|invokes per step| PrepInputs
    PrepInputs -->|computes grad-free| GetTeacher
    DT -->|delegates to| TrainLoss
    DT -->|delegates to| EvalLoss
```

Sources: `tunix/distillation/distillation_trainer.py:29-68` [tunix/distillation/distillation_trainer.py:29-68](), `tunix/distillation/strategies/base_strategy.py:34-60` [tunix/distillation/strategies/base_strategy.py:34-60]()

---

## DistillationTrainer Class and Implementation

The `DistillationTrainer` class inherits from `peft_trainer.PeftTrainer` [tunix/distillation/distillation_trainer.py:41](). During initialization, it preprocesses the student and teacher models using the provided distillation strategy [tunix/distillation/distillation_trainer.py:61-63]():

```python
student_model, teacher_model = strategy.pre_process_models(
    student_model, teacher_model
)
super().__init__(student_model, optimizer, training_config)
self.strategy = strategy
self.teacher_model = teacher_model
self.loss_fn = self.get_train_loss
self.eval_loss_fn = self.get_eval_loss
self._has_aux = True
```

### Input Preparation and Handling

The trainer defines a specialized `TrainingInput` dataclass that accepts `teacher_output` alongside token inputs [tunix/distillation/distillation_trainer.py:34-40](). In `_prepare_inputs()`, the trainer computes teacher outputs without gradient tracking if operating in training mode (`metrics_logger.Mode.EVAL` bypasses teacher inference) [tunix/distillation/distillation_trainer.py:108-121]():

```python
  @override
  def _prepare_inputs(self, input_data: TrainingInput) -> TrainingInput:
    inputs = self.gen_model_input_fn(input_data)["inputs"]
    if self._mode == metrics_logger.Mode.EVAL:
      teacher_output = None
    else:
      teacher_output = self.strategy.get_teacher_outputs(
          self.teacher_model, inputs
      )

    return TrainingInput(
        input_tokens=input_data.input_tokens,
        input_mask=input_data.input_mask,
        teacher_output=teacher_output,
    )
```

Sources: `tunix/distillation/distillation_trainer.py:41-122` [tunix/distillation/distillation_trainer.py:41-122]()

---

## Strategy Abstraction and LogitStrategy

The distillation strategy governs how losses are computed between student and teacher models.

```mermaid
graph TB
    subgraph "Strategy Hierarchy"
        ABS["BaseStrategy<br/>tunix/distillation/strategies/base_strategy.py"]
        LOG["LogitStrategy<br/>tunix/distillation/strategies/logit.py"]
    end
    
    subgraph "Core Methods"
        CP["compute_loss()"]
        CE["compute_eval_loss()"]
        GT["get_teacher_outputs()"]
        GS["get_student_outputs()"]
    end

    LOG -->|inherits| ABS
    ABS -->|defines abstract| CP
    ABS -->|defines abstract| CE
    ABS -->|implements| GT
    ABS -->|implements| GS
```

### `BaseStrategy` Interface

`BaseStrategy` wraps student and teacher forward functions with `nnx.jit` and provides default loss wrappers [tunix/distillation/strategies/base_strategy.py:34-57]():
- `get_teacher_outputs()`: Executes the teacher forward function and applies `jax.lax.stop_gradient(output)` [tunix/distillation/strategies/base_strategy.py:109-117]().
- `get_student_outputs()`: Executes the student forward pass [tunix/distillation/strategies/base_strategy.py:119-126]().

### `LogitStrategy` Implementation

`LogitStrategy` minimizes the KL divergence between student and teacher logits scaled by temperature, combined with standard task cross-entropy loss [tunix/distillation/strategies/logit.py:27-33]():
- **Temperature Scaling**: Softens probability distributions using `temperature` (`temperature > 0`), scaling KL loss by `temperature**2` [tunix/distillation/strategies/logit.py:56-65, 141-146]().
- **Top-K Distillation**: If `distill_top_k > 0`, it isolates the top-$k$ logits from the teacher to filter out noisy tail distributions before computing KL divergence [tunix/distillation/strategies/logit.py:116-140]().
- **Alpha Blending**: Balances distillation loss against task loss using `alpha` ($\alpha \in [0, 1]$) [tunix/distillation/strategies/logit.py:60-66, 157-160]().

Sources: `tunix/distillation/strategies/base_strategy.py:34-155` [tunix/distillation/strategies/base_strategy.py:34-154](), `tunix/distillation/strategies/logit.py:27-170` [tunix/distillation/strategies/logit.py:27-169]()

---

## Training Loop and Data Flow

During each step of `DistillationTrainer.train()`, inputs flow through model generation, teacher evaluation, student updates, and metric standardization.

```mermaid
sequenceDiagram
    participant Trainer as "DistillationTrainer"
    participant Strategy as "BaseStrategy / LogitStrategy"
    participant Teacher as "teacher_model"
    participant Student as "student_model"
    participant Opt as "Optimizer (optax)"

    Trainer->>Trainer: _prepare_inputs(input_data)
    Trainer->>Strategy: get_teacher_outputs(teacher_model, inputs)
    Note over Teacher: Wrapped in jax.lax.stop_gradient
    Strategy-->>Trainer: teacher_output
    
    Trainer->>Trainer: get_train_loss(model, teacher_output, inputs)
    Trainer->>Strategy: get_train_loss(student_model, teacher_output, inputs)
    Strategy->>Student: get_student_outputs(student_model, inputs)
    Student-->>Strategy: student_output
    Strategy->>Strategy: compute_loss(student_output, teacher_output, labels)
    Strategy-->>Trainer: (loss, metrics)
    
    Trainer->>Trainer: _standardize_loss_output()
    Trainer->>Opt: Compute gradients & apply updates to student_model
```

Sources: `tunix/distillation/distillation_trainer.py:108-170` [tunix/distillation/distillation_trainer.py:108-170](), `tunix/distillation/strategies/base_strategy.py:127-141` [tunix/distillation/strategies/base_strategy.py:127-141]()

---

# Page: Distillation Strategies

# Distillation Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/distillation/feature_extraction/projection_test.py](tests/distillation/feature_extraction/projection_test.py)
- [tests/distillation/feature_extraction/sowed_module_test.py](tests/distillation/feature_extraction/sowed_module_test.py)
- [tests/distillation/strategies/attention_test.py](tests/distillation/strategies/attention_test.py)
- [tests/distillation/strategies/feature_pooling_test.py](tests/distillation/strategies/feature_pooling_test.py)
- [tests/distillation/strategies/feature_projection_test.py](tests/distillation/strategies/feature_projection_test.py)
- [tests/perf/trace_test.py](tests/perf/trace_test.py)
- [tunix/distillation/feature_extraction/__init__.py](tunix/distillation/feature_extraction/__init__.py)
- [tunix/distillation/feature_extraction/projection.py](tunix/distillation/feature_extraction/projection.py)
- [tunix/distillation/feature_extraction/sowed_module.py](tunix/distillation/feature_extraction/sowed_module.py)
- [tunix/distillation/strategies/__init__.py](tunix/distillation/strategies/__init__.py)
- [tunix/distillation/strategies/attention.py](tunix/distillation/strategies/attention.py)
- [tunix/distillation/strategies/feature_pooling.py](tunix/distillation/strategies/feature_pooling.py)
- [tunix/distillation/strategies/feature_projection.py](tunix/distillation/strategies/feature_projection.py)
- [tunix/perf/trace.py](tunix/perf/trace.py)

</details>



This wiki page provides a comprehensive technical reference for knowledge distillation strategies implemented in the Tunix framework. It details the architecture of logit-based distillation, sowed-module feature extraction, feature pooling and projection mechanisms, attention transfer, temperature scaling, and composite loss computation.

---

## 1. Strategy Architecture Overview

Tunix structures knowledge distillation around the `BaseStrategy` abstract base class located in `tunix/distillation/strategies/base_strategy.py` [tunix/distillation/strategies/base_strategy.py:1](). Concrete strategies inherit from `BaseStrategy` to implement specialized knowledge transfer modalities, including logit matching, feature pooling, feature projection, and attention transfer.

```mermaid
graph TB
    subgraph "Code Entity Space: Strategy Hierarchy"
        BaseStrategy["BaseStrategy<br/>tunix.distillation.strategies.base_strategy"]
        LogitStrategy["LogitStrategy<br/>tunix.distillation.strategies.logit"]
        FeaturePoolingStrategy["FeaturePoolingStrategy<br/>tunix.distillation.strategies.feature_pooling"]
        FeatureProjectionStrategy["FeatureProjectionStrategy<br/>tunix.distillation.strategies.feature_projection"]
        AttentionTransferStrategy["AttentionTransferStrategy<br/>tunix.distillation.strategies.attention"]
        AttentionProjectionStrategy["AttentionProjectionStrategy<br/>tunix.distillation.strategies.attention"]
    end

    BaseStrategy --> LogitStrategy
    BaseStrategy --> FeaturePoolingStrategy
    BaseStrategy --> FeatureProjectionStrategy
    FeaturePoolingStrategy --> AttentionTransferStrategy
    FeatureProjectionStrategy --> AttentionProjectionStrategy
```

Sources: [tunix/distillation/strategies/base_strategy.py](), [tunix/distillation/strategies/logit.py](), [tunix/distillation/strategies/feature_pooling.py](), [tunix/distillation/strategies/feature_projection.py](), [tunix/distillation/strategies/attention.py]()

---

## 2. LogitStrategy and Temperature Scaling

The `LogitStrategy` class implemented in `tunix/distillation/strategies/logit.py` performs logit-based knowledge distillation. It matches soft probability distributions between the teacher model and student model using temperature scaling alongside a standard task cross-entropy loss.

### Constructor Parameters and Data Flow

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `student_forward_fn` | `ModelForwardCallable[jax.Array]` | Required | Callable executing the student forward pass |
| `teacher_forward_fn` | `ModelForwardCallable[jax.Array]` | Required | Callable executing the teacher forward pass |
| `labels_fn` | `Callable[..., jax.Array]` | Required | Function generating ground truth labels |
| `temperature` | `float` | `2.0` | Softening temperature factor ($T > 0$) |
| `alpha` | `float` | `0.5` | Weight balance between distillation loss and task loss ($[0.0, 1.0]$) |

Sources: [tunix/distillation/strategies/logit.py]()

```mermaid
graph TB
    subgraph "Code Entity Space: LogitStrategy Execution"
        Inputs["inputs: dict[str, jax.Array]"]
        StudentFwd["_student_forward_fn(student_model, **inputs)<br/>tunix.distillation.strategies.logit"]
        TeacherFwd["_teacher_forward_fn(teacher_model, **inputs)<br/>tunix.distillation.strategies.logit"]
        ScaleTemp["Divide by temperature T<br/>logit / temperature"]
        ComputeKL["jax.nn.log_softmax & softmax<br/>KL Divergence calculation"]
        TaskLoss["optax.softmax_cross_entropy<br/>Task Loss"]
        CombineLoss["alpha * distillation_loss + (1 - alpha) * task_loss"]
    end

    Inputs --> StudentFwd
    Inputs --> TeacherFwd
    StudentFwd --> ScaleTemp
    TeacherFwd --> ScaleTemp
    ScaleTemp --> ComputeKL
    StudentFwd --> TaskLoss
    ComputeKL --> CombineLoss
    TaskLoss --> CombineLoss
```

Sources: [tunix/distillation/strategies/logit.py]()

---

## 3. Sowed-Module Feature Extraction

To capture intermediate representations without altering model definitions manually, Tunix provides the `SowedModule` utility in `tunix/distillation/feature_extraction/sowed_module.py`. This wraps `nnx.Module` instances to store intermediate outputs using Flax's `nnx.Intermediate` state tagging [tunix/distillation/feature_extraction/sowed_module.py:21-44]().

### Key Functions and Classes

* `SowedModule`: An `nnx.Module` wrapper that captures the return value of its `wrapped_model` during `__call__` and records it under the tag `intermediate_output` [tunix/distillation/feature_extraction/sowed_module.py:21-44]().
* `wrap_model_with_sowed_modules`: Recursively traverses an `nnx.Module` and replaces instances of target modules with `SowedModule` in-place [tunix/distillation/feature_extraction/sowed_module.py:54-121]().
* `pop_sowed_intermediate_outputs`: Extracts and pops sowed intermediate states from the model container [tunix/distillation/feature_extraction/sowed_module.py:47-51]().
* `unwrap_sowed_modules`: Restores original modules by unwrapping `SowedModule` instances in-place [tunix/distillation/feature_extraction/sowed_module.py:123-179]().

```mermaid
graph TB
    subgraph "Code Entity Space: SowedModule Wrapping"
        RootModel["nnx.Module<br/>Root Model Instance"]
        IterModules["model.iter_modules()<br/>Traversal"]
        CheckType["isinstance(module, modules_to_capture)"]
        WrapInstance["SowedModule(module)<br/>tunix.distillation.feature_extraction.sowed_module"]
        StoreIntermediate["self.sow(nnx.Intermediate, 'intermediate_output', output)<br/>Sow Operation"]
        PopIntermediates["pop_sowed_intermediate_outputs(model)<br/>Extract State"]
    end

    RootModel --> IterModules
    IterModules --> CheckType
    CheckType -->|Match| WrapInstance
    WrapInstance --> StoreIntermediate
    StoreIntermediate --> PopIntermediates
```

Sources: [tunix/distillation/feature_extraction/sowed_module.py:21-179]()

---

## 4. Feature Pooling and Projection Strategies

When distilling internal representations across models with mismatched hidden dimensions or layer counts, Tunix offers `FeaturePoolingStrategy` and `FeatureProjectionStrategy`.

### FeaturePoolingStrategy

Implemented in `tunix/distillation/strategies/feature_pooling.py`, this strategy extracts feature maps using `SowedModule`, aligns their shapes via average pooling (`avg_pool_array_to_target_shape`), and computes the loss using cosine distance (`optax.cosine_distance`) [tunix/distillation/strategies/feature_pooling.py:30-79]().

```python
# Default cosine distance feature loss calculation
lambda student_features, teacher_features: jnp.mean(
    optax.cosine_distance(
        student_features, teacher_features, axis=cosine_distance_axis
    )
)
```
Sources: [tunix/distillation/strategies/feature_pooling.py:73-79]()

### FeatureProjectionStrategy & ModelWithFeatureProjection

Implemented in `tunix/distillation/strategies/feature_projection.py` and `tunix/distillation/feature_extraction/projection.py`, this approach passes captured student features through a linear projection layer (`nnx.LinearGeneral`) to match the teacher's feature dimension space [tunix/distillation/feature_extraction/projection.py:26-64]().

* `ModelWithFeatureProjection`: Wraps a base model, captures intermediate features, and applies `projection_layer` [tunix/distillation/feature_extraction/projection.py:26-64]().
* `setup_models_with_feature_projection`: Wraps student and teacher models, runs a dummy forward pass to infer shapes, and instantiates the projection layer [tunix/distillation/feature_extraction/projection.py:67-120]().

```mermaid
graph TB
    subgraph "Code Entity Space: Feature Projection Workflow"
        Student["Student Model"]
        Teacher["Teacher Model"]
        SetupProj["setup_models_with_feature_projection()<br/>tunix.distillation.feature_extraction.projection"]
        WrapProj["ModelWithFeatureProjection<br/>tunix.distillation.feature_extraction.projection"]
        LinearGeneral["nnx.LinearGeneral<br/>Projection Layer"]
        ComputeProjLoss["Feature Loss via MSE<br/>FeatureProjectionStrategy"]
    end

    Student --> SetupProj
    Teacher --> SetupProj
    SetupProj --> WrapProj
    WrapProj --> LinearGeneral
    LinearGeneral --> ComputeProjLoss
```

Sources: [tunix/distillation/feature_extraction/projection.py:26-120](), [tunix/distillation/strategies/feature_projection.py:30-198]()

---

## 5. Attention Transfer and Attention Projection

The `AttentionTransferStrategy` and `AttentionProjectionStrategy` inherit from `FeaturePoolingStrategy` and `FeatureProjectionStrategy` respectively, specializing in distilling attention map distributions from specific attention modules [tunix/distillation/strategies/attention.py:28-115]().

* `AttentionTransferStrategy`: Minimizes cosine distance between student and teacher attention maps [tunix/distillation/strategies/attention.py:28-67]().
* `AttentionProjectionStrategy`: Projects student attention maps using mean squared error over projected dimensions [tunix/distillation/strategies/attention.py:70-115]().

Sources: [tunix/distillation/strategies/attention.py:28-115]()

---

## 6. Loss Computation and Evaluation

All distillation strategies implement two primary loss computation hooks invoked by `DistillationTrainer`:

1. `compute_loss`: Computes the composite loss combining the distillation objective (KL divergence, MSE, or cosine distance) and the task objective (softmax cross-entropy) weighted by $\alpha$ [tunix/distillation/strategies/feature_projection.py:159-198](), [tunix/distillation/strategies/feature_pooling.py:157-199]().
2. `compute_eval_loss`: Computes the task-specific validation loss (softmax cross-entropy on final logits) independently of the distillation objective [tunix/distillation/strategies/feature_projection.py:137-157]().

Sources: [tunix/distillation/strategies/feature_projection.py:137-198](), [tunix/distillation/strategies/feature_pooling.py:135-199]()

---

# Page: Infrastructure and Utilities

# Infrastructure and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rl/grpo/gsm8k/configs/gemma2_2b.yaml](examples/rl/grpo/gsm8k/configs/gemma2_2b.yaml)
- [tests/cli/config_test.py](tests/cli/config_test.py)
- [tests/sft/metrics_logger_test.py](tests/sft/metrics_logger_test.py)
- [tests/sft/profiler_test.py](tests/sft/profiler_test.py)
- [tests/sft/progress_bar_test.py](tests/sft/progress_bar_test.py)
- [tunix/cli/base_config.yaml](tunix/cli/base_config.yaml)
- [tunix/cli/config.py](tunix/cli/config.py)
- [tunix/cli/grpo_main.py](tunix/cli/grpo_main.py)
- [tunix/sft/metrics_logger.py](tunix/sft/metrics_logger.py)
- [tunix/sft/profiler.py](tunix/sft/profiler.py)
- [tunix/sft/progress_bar.py](tunix/sft/progress_bar.py)

</details>



## Overview

The infrastructure and utilities package in Tunix provides foundational supporting systems that underpin all model training, evaluation, and inference workflows. These modules handle distributed execution topologies, logging and observability, data streaming and tokenization, and command-line configuration management. 

By centralizing these concerns, Tunix maintains a clean separation between core algorithmic logic (such as SFT, reinforcement learning, and distillation) and execution plumbing. For detailed documentation on specific child components, consult the dedicated child pages linked below.

```mermaid
graph TB
    subgraph "Infrastructure Subsystems"
        DIST["Distributed Training & Sharding<br/>tunix/utils/mesh.py"]
        METRICS["Metrics, Logging & Checkpointing<br/>tunix/sft/metrics_logger.py"]
        DATA["Data Pipeline & Tokenization<br/>tunix/cli/utils/data.py"]
        CLI["CLI & Model Configuration<br/>tunix/cli/config.py"]
    end

    subgraph "Execution Consumers"
        SFT["PeftTrainer"]
        RL["GrpoLearner / GRPOLearner"]
        DISTILL["DistillationTrainer"]
    end

    DIST --> SFT
    DIST --> RL
    METRICS --> SFT
    METRICS --> RL
    METRICS --> DISTILL
    DATA --> SFT
    DATA --> RL
    CLI --> SFT
    CLI --> RL
    CLI --> DISTILL
```
Sources: [tunix/cli/config.py:34-39](), [tunix/cli/grpo_main.py:39-40]()

---

## 5.1 Distributed Training and Sharding

Tunix leverages JAX's native sharding and mesh abstractions to scale model training and inference across single-host accelerators and multi-node TPU/GPU clusters. This layer configures device topologies, maps model roles to specific logical meshes, and manages distributed parallel strategies including Fully Sharded Data Parallel (FSDP), Tensor Parallelism (TP), and Data Parallelism (DP).

For comprehensive details on mesh construction, role placement, dynamic PyTree resharding, MaxText interoperability, and Pathways integration, see [Distributed Training and Sharding](#5.1).

```mermaid
graph TB
    subgraph "Mesh & Topology Space"
        MESH_UTIL["jax.sharding.Mesh<br/>tunix/utils/mesh.py"]
        ROLE_MESH["role_to_mesh<br/>Role-based placement"]
    end

    subgraph "Strategy Space"
        FSDP["FSDP Sharding<br/>PartitionSpec('fsdp', None)"]
        TP["Tensor Parallelism<br/>PartitionSpec('fsdp', 'tp')"]
    end

    MESH_UTIL --> ROLE_MESH
    ROLE_MESH --> FSDP
    ROLE_MESH --> TP
```
Sources: [tunix/cli/config.py:38](), [examples/rl/grpo/gsm8k/configs/gemma2_2b.yaml:20-37]()

---

## 5.2 Metrics, Logging, and Checkpointing

Observability and state persistence are handled through a unified metrics logging backend, Orbax-based checkpoint managers, and profiling utilities. The metrics infrastructure supports multi-backend emission (TensorBoard, Weights & Biases, and Google-internal Clu) along with optional OpenTelemetry double-writing.

For complete documentation on metrics collection, system telemetry, MLPerf logging utilities, Orbax checkpoints, and profiling hooks, see [Metrics, Logging, and Checkpointing](#5.2).

```mermaid
graph TB
    subgraph "Logging & Telemetry Space"
        LOGGER["MetricsLogger<br/>tunix/sft/metrics_logger.py"]
        PROGRESS["ProgressBar<br/>tunix/sft/progress_bar.py"]
    end

    subgraph "Backend Space"
        TB["TensorboardBackend"]
        WANDB["WandbBackend"]
        OTEL["OpenTelemetry Gauges"]
    end

    LOGGER --> TB
    LOGGER --> WANDB
    LOGGER --> OTEL
    PROGRESS --> LOGGER
```
Sources: [tunix/sft/metrics_logger.py:34-38](), [tunix/sft/progress_bar.py:7-8]()

### 5.2.1 Performance Tracing (`tunix/perf`)

The `tunix/perf` package provides lightweight performance tracing primitives, metrics buffers, span management, and Perfetto-compatible trace exports for profiling execution bottlenecks.

For details on trace contexts and timeline writers, see [Metrics, Logging, and Checkpointing](#5.2).

```mermaid
graph TB
    subgraph "Performance Tracing"
        PERF_METRICS["perf.metrics<br/>Buffers & Spans"]
        PROFILER["Profiler<br/>tunix/sft/profiler.py"]
    end

    PROFILER --> PERF_METRICS
```
Sources: [tunix/cli/config.py:34](), [tunix/sft/profiler.py:45-46]()

---

## 5.3 Data Pipeline and Tokenization

Data ingestion and tokenization are managed via modular adapters supporting HuggingFace datasets, TFDS, and Grain pipelines. This subsystem handles chat template application, custom batching functions, translation/math dataset loaders, and a unified tokenizer adapter pattern.

For details on dataset builders, batch iterators, CLI data helpers, and tokenizer abstractions, see [Data Pipeline and Tokenization](#5.3).

```mermaid
graph TB
    subgraph "Data & Tokenization Space"
        DATA_LIB["data_lib.post_init_dataset<br/>tunix/cli/utils/data.py"]
        TOKENIZER["TokenizerAdapter<br/>SentencePiece / HF"]
    end

    DATA_LIB --> TOKENIZER
```
Sources: [tunix/cli/grpo_main.py:40](), [examples/rl/grpo/gsm8k/configs/gemma2_2b.yaml:38-46]()

---

## 5.4 CLI and Model Configuration System

The command-line interface and configuration framework process entrypoint scripts (`peft_main`, `grpo_main`, `ppo_main`), YAML configuration files, environment variable overrides (`T_`), and hyperparameter dataclasses. 

For comprehensive documentation on configuration precedence, `HyperParameters`, reward function dynamic loading, and CLI utility functions, see [CLI and Model Configuration System](#5.4).

```mermaid
graph TB
    subgraph "CLI & Config Space"
        HP["HyperParameters<br/>tunix/cli/config.py"]
        MAIN["GrpoPipeline<br/>tunix/cli/grpo_main.py"]
        YAML["Base Config<br/>tunix/cli/base_config.yaml"]
    end

    YAML --> HP
    HP --> MAIN
```
Sources: [tunix/cli/config.py:170-185](), [tunix/cli/grpo_main.py:43-66](), [tunix/cli/base_config.yaml:16-111]()

---

# Page: Distributed Training and Sharding

# Distributed Training and Sharding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_remote_pw.sh](scripts/run_remote_pw.sh)
- [tests/experimental/examples/common/run_trainer_node_test.py](tests/experimental/examples/common/run_trainer_node_test.py)
- [tests/utils/mesh_test.py](tests/utils/mesh_test.py)
- [tests/utils/topology_test.py](tests/utils/topology_test.py)
- [tunix/cli/grpo_vllm_main.py](tunix/cli/grpo_vllm_main.py)
- [tunix/experimental/examples/common/run_trainer_node.py](tunix/experimental/examples/common/run_trainer_node.py)
- [tunix/experimental/examples/math_gsm8k_dist/k8s_launcher.sh](tunix/experimental/examples/math_gsm8k_dist/k8s_launcher.sh)
- [tunix/experimental/examples/math_gsm8k_dist/launcher.sh](tunix/experimental/examples/math_gsm8k_dist/launcher.sh)
- [tunix/rl/reshard.py](tunix/rl/reshard.py)
- [tunix/utils/maxtext_utils.py](tunix/utils/maxtext_utils.py)
- [tunix/utils/mesh.py](tunix/utils/mesh.py)
- [tunix/utils/topology.py](tunix/utils/topology.py)

</details>



## Purpose and Scope
This page documents Tunix's distributed training infrastructure, focusing on JAX mesh configuration, accelerator topology utilities (`tunix/utils/topology.py`), device allocation helpers (`tunix/utils/mesh.py`), FSDP and Tensor Parallelism strategies, robust resharding implementations (`tunix/rl/reshard.py`), MaxText interoperability (`tunix/utils/maxtext_utils.py`), and Pathways multi-host coordination (`scripts/run_remote_pw.sh`). 

---

## 1. Overview and Architecture

Tunix's distributed execution model relies on JAX's native sharding and mesh abstractions, extended to support multi-role RL training clusters (`RLCluster`), dynamic resharding across device boundaries, and seamless integration with high-performance production training stacks like MaxText.

```mermaid
graph TB
    subgraph "Control Plane"
        ClusterConfig["ClusterConfig"]
        RoleToMesh["role_to_mesh"]
    end
    
    subgraph "Topology & Mesh Management"
        TopUtil["topology.py:<br/>_best_single_host_fish_shape"]
        MeshUtil["mesh.py:<br/>create_mesh()"]
    end
    
    subgraph "Execution Backends"
        TunixEngine["PeftTrainer"]
        MaxTextEngine["maxtext_utils.py:<br/>create_maxtext_engine()"]
    end
    
    subgraph "Resharding & Sync"
        ReshardPy["reshard.py:<br/>reshard_pytree()"]
        PathwaysUtil["_get_reshard_fn_pathwaysutils()"]
    end

    ClusterConfig --> RoleToMesh
    RoleToMesh --> MeshUtil
    MeshUtil --> TopUtil
    MeshUtil --> TunixEngine
    MeshUtil --> MaxTextEngine
    TunixEngine --> ReshardPy
    MaxTextEngine --> ReshardPy
    ReshardPy --> PathwaysUtil
```

**Sources:** `[tunix/utils/mesh.py:51-121]`, `[tunix/utils/topology.py:79-104]`, `[tunix/utils/maxtext_utils.py:130-188]`, `[tunix/rl/reshard.py:64-125]`

---

## 2. JAX Mesh Configuration and Topology Utilities

Tunix manages device layouts by normalizing physical topologies (edge vs. fish families) and mapping logical tensor axes to physical device arrays.

### Accelerator Topology Resolution
The module `tunix/utils/topology.py` classifies accelerator architectures into edge families (`v5e`, `v6e`) exposing 2D chip tori, and fish families (`v4`, `v5p`, `v7x`) exposing 3D chip tori `[tunix/utils/topology.py:48-52]()`. 

```mermaid
graph TB
    subgraph "Code Entity Space: Topology & Mesh"
        TopologyPy["tunix/utils/topology.py:<br/>_supported_single_host_fish_shapes()"]
        MeshPy["tunix/utils/mesh.py:<br/>create_mesh()"]
        CoordTopo["tunix/utils/mesh.py:<br/>CoordTopology"]
    end

    subgraph "Device Allocation Flow"
        DevicePool["JAX Devices Pool"]
        AxisMetadata["Axis Shapes & Names<br/>e.g. (2, 4) over ('fsdp', 'tp')"]
        NamedSharding["jax.sharding.NamedSharding"]
    end

    DevicePool --> CoordTopo
    CoordTopo --> TopologyPy
    TopologyPy --> AxisMetadata
    AxisMetadata --> MeshPy
    MeshPy --> NamedSharding
```

**Sources:** `[tunix/utils/topology.py:48-146]`, `[tunix/utils/mesh.py:51-145]`

### Creating and Validating Meshes
Meshes are initialized via `create_mesh()` in `tunix/utils/mesh.py`, which validates that the assigned devices match the requested product of axis shapes `[tunix/utils/mesh.py:81-120]()`:

```python
def create_mesh(
    axis_shapes: tuple[int, ...],
    axis_names: tuple[str, ...],
    devices: Sequence[Any] | None = None,
):
  ...
  return jax.sharding.Mesh(
      np.array(list(devices)).reshape(axis_shapes),
      axis_names,
      axis_types=(jax.sharding.AxisType.Auto,) * len(axis_names),
  )
```

**Sources:** `[tunix/utils/mesh.py:51-120]`

---

## 3. Parallelism Strategies: FSDP, TP, and DP

Tunix combines Fully Sharded Data Parallel (FSDP), Tensor Parallelism (TP), and Data Parallelism (DP) through model configuration dataclasses.

### PartitionSpec Semantics
- **FSDP (`'fsdp'`):** Shards parameter dimensions or batch dimensions across the data-parallel mesh axis `[tunix/models/qwen2/model.py:65-83]()`.
- **Tensor Parallelism (`'tp'`):** Shards inner weight matrices (such as heads or intermediate MLP dimensions) across the tensor-parallel mesh axis `[tunix/models/qwen2/model.py:71-75]()`.
- **Replicated (`None`):** Leaves tensors replicated across the specified axis.

**Sources:** `[tunix/models/qwen2/model.py:46-83]`, `[tunix/models/llama3/model.py:46-78]`

---

## 4. Resharding Infrastructure

When transferring states between distinct meshes or execution roles (e.g., trainer to rollout workers), `tunix/rl/reshard.py` provides `reshard_pytree()` `[tunix/rl/reshard.py:171-227]()`.

### Resharding Implementation Flow
```mermaid
graph TB
    subgraph "Resharding Execution"
        InputPytree["Source PyTree & Sharding"]
        GetDstShd["_get_dst_sharding()"]
        GetReshardFn["_get_reshard_fn()"]
        PathwaysBackend["_get_reshard_fn_pathwaysutils()"]
        DevicePutBackend["_get_reshard_fn_jax_device_put()"]
        TargetPytree["Resharded Target PyTree"]
    end

    InputPytree --> GetDstShd
    GetDstShd --> GetReshardFn
    GetReshardFn --> PathwaysBackend
    GetReshardFn --> DevicePutBackend
    PathwaysBackend --> TargetPytree
    DevicePutBackend --> TargetPytree
```

**Sources:** `[tunix/rl/reshard.py:64-138]`, `[tunix/rl/reshard.py:171-227]`

---

## 5. MaxText Interoperability

Tunix integrates with MaxText through `tunix/utils/maxtext_utils.py`, allowing models to run under MaxText's high-performance training engine while leveraging Tunix's orchestration and RL logic `[tunix/utils/maxtext_utils.py:15-188]()`.

```mermaid
graph TB
    subgraph "Natural Language & Config Space"
        UserScript["Launcher Script:<br/>math_gsm8k_dist/launcher.sh"]
        MaxTextYml["MaxText base.yml"]
    end

    subgraph "Code Entity Space: maxtext_utils.py"
        BuildCfg["build_maxtext_config()"]
        CreateMesh["create_maxtext_mesh()"]
        CreateEngine["create_maxtext_engine()"]
        TunixAdapter["TunixMaxTextAdapter"]
    end

    UserScript --> BuildCfg
    MaxTextYml --> BuildCfg
    BuildCfg --> CreateMesh
    CreateMesh --> CreateEngine
    CreateEngine --> TunixAdapter
```

### Key Functions in MaxText Interop
- `build_maxtext_config()`: Initializes MaxText configurations from parameters like `mesh_fsdp`, `mesh_tp`, and model names `[tunix/utils/maxtext_utils.py:48-127]()`.
- `create_maxtext_mesh()`: Builds the JAX device `Mesh` utilizing MaxText axis names `[tunix/utils/maxtext_utils.py:130-136]()`.
- `create_maxtext_engine()`: Instantiates `MaxTextTrainingEngine` and verifies the model wrapper `TunixMaxTextAdapter` `[tunix/utils/maxtext_utils.py:159-188]`.

**Sources:** `[tunix/utils/maxtext_utils.py:24-188]`, `[tunix/experimental/examples/math_gsm8k_dist/launcher.sh:99-110]`

---

## 6. Pathways Integration and Multi-Host Coordination

For scaling across multi-host TPU slices, Tunix provides deployment tools and Pathways integration. 

### Pathways Runtime & Resharding
Pathways proxy environments are detected via `JAX_PLATFORMS=proxy` `[tunix/rl/reshard.py:90-94]()`. When active, `_get_reshard_fn_pathwaysutils()` leverages `pathwaysutils.experimental.reshard` to execute optimized cross-host communication and side-channel resharding plans `[tunix/rl/reshard.py:64-125]()`.

Scripts like `scripts/run_remote_pw.sh` generate JobSet manifests configuring Pathways Resource Managers and Proxy servers to orchestrate multi-slice training workloads `[scripts/run_remote_pw.sh:73-175]()`.

**Sources:** `[tunix/rl/reshard.py:64-125]`, `[scripts/run_remote_pw.sh:73-175]`

---

# Page: Metrics, Logging, and Checkpointing

# Metrics, Logging, and Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_and_test_tunix_nightly_regression.yml](.github/workflows/build_and_test_tunix_nightly_regression.yml)
- [.github/workflows/cpu-tests.yml](.github/workflows/cpu-tests.yml)
- [.github/workflows/tpu-nightly-regression.yml](.github/workflows/tpu-nightly-regression.yml)
- [.github/workflows/tpu-tests.yml](.github/workflows/tpu-tests.yml)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/examples/deepswe_mllog_utils_test.py](tests/examples/deepswe_mllog_utils_test.py)
- [tests/sft/metrics_logger_test.py](tests/sft/metrics_logger_test.py)
- [tests/sft/otel_wandb_test.py](tests/sft/otel_wandb_test.py)
- [tests/sft/profiler_test.py](tests/sft/profiler_test.py)
- [tests/sft/progress_bar_test.py](tests/sft/progress_bar_test.py)
- [tests/sft/sft_tpu_smoke_test.sh](tests/sft/sft_tpu_smoke_test.sh)
- [tests/sft/system_metrics_calculator_test.py](tests/sft/system_metrics_calculator_test.py)
- [tunix/sft/metrics_logger.py](tunix/sft/metrics_logger.py)
- [tunix/sft/otel_wandb.py](tunix/sft/otel_wandb.py)
- [tunix/sft/profiler.py](tunix/sft/profiler.py)
- [tunix/sft/progress_bar.py](tunix/sft/progress_bar.py)
- [tunix/sft/system_metrics_calculator.py](tunix/sft/system_metrics_calculator.py)
- [tunix/utils/mllog_utils.py](tunix/utils/mllog_utils.py)

</details>



## Purpose and Scope

This document provides a high-level overview of Tunix's infrastructure for metrics collection, logging, system metrics calculation, MLPerf compliance logging, checkpoint management via Orbax, and execution profiling. These systems allow users to track training progress, record performance statistics, export data to external backends like TensorBoard, Weights & Biases (W&B), and OpenTelemetry (OTel), and serialize model states reliably across distributed TPU/CPU clusters.

For deep technical details on performance tracing, metrics buffers, spans, trace export, and Perfetto output, see [Performance Tracing (tunix/perf)](#5.2.1). For information about distributed training execution patterns, see [Distributed Training and Sharding](#5.1).

---

## Core Components Overview

Tunix's telemetry stack bridges high-level training lifecycle events with concrete infrastructure abstractions such as `MetricsLogger`, `CheckpointManager`, and `Profiler`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        TrainingRun["Training Run"]
        ModelPersistence["Model Checkpointing"]
        ExecutionProfiling["Execution Profiling"]
    end

    subgraph "Code Entity Space"
        MetricsLogger["MetricsLogger<br/>tunix/sft/metrics_logger.py"]
        CheckpointManager["CheckpointManager<br/>tunix/sft/checkpoint_manager.py"]
        Profiler["Profiler<br/>tunix/sft/profiler.py"]
        SystemMetrics["system_metrics_calculator.py<br/>measure_tflops_per_step()"]
        MllogUtils["mllog_utils.py<br/>MLPerf logging"]
    end

    TrainingRun --> MetricsLogger
    TrainingRun --> SystemMetrics
    TrainingRun --> MllogUtils
    ModelPersistence --> CheckpointManager
    ExecutionProfiling --> Profiler

    style MetricsLogger fill:#e1f5ff
    style CheckpointManager fill:#ffe1e1
    style Profiler fill:#fff4e1
```

**Sources:** [tunix/sft/metrics_logger.py:121-155](), [tunix/sft/profiler.py:45-56](), [tunix/sft/system_metrics_calculator.py:23-48]()

---

## Metrics Logging, System Metrics, and Integrations

The metrics logging subsystem is built around `MetricsLogger` and `MetricsLoggerOptions` defined in `tunix/sft/metrics_logger.py` [tunix/sft/metrics_logger.py:121-155](). It aggregates scalar metrics during training steps and dispatches them to configured logging backends, such as TensorBoard or Weights & Biases (`WandbBackend`) [tunix/sft/metrics_logger.py:180-198]().

### OpenTelemetry and W&B Integration

Tunix supports an opt-in OpenTelemetry double-write path. When `MetricsLoggerOptions.enable_opentelemetry` is set to `True`, every scalar logged through `MetricsLogger.log` is emitted both through standard Metrax backends and as an OpenTelemetry gauge measurement [tunix/sft/metrics_logger.py:121-154](). Applications own the global meter provider and exporters, while Tunix translates scalar names into standardized OpenTelemetry instrument names [tunix/sft/metrics_logger.py:86-102](). W&B integration is configured via `backend_kwargs['wandb']` within `MetricsLoggerOptions` [tunix/sft/metrics_logger.py:134-140]().

### System Metrics and MLPerf Utilities

System-level computations—such as tracking FLOPS, TFLOPs per step, and step execution speed—are managed by `tunix/sft/system_metrics_calculator.py` [tunix/sft/system_metrics_calculator.py:15-76](). It provides static cost analysis via `measure_tflops_per_step` on JIT-compiled training step functions and runtime estimation via `approximate_tflops_per_second` [tunix/sft/system_metrics_calculator.py:23-76](). Additionally, Tunix includes MLPerf `mllog` utilities (`tunix/utils/mllog_utils.py`) to standardize logging for compliance benchmarks.

```mermaid
graph LR
    StepFn["train_step_fn"] -->|Cost Analysis| MeasureTflops["measure_tflops_per_step()<br/>tunix/sft/system_metrics_calculator.py"]
    Params["Model Parameters & Batch Size"] --> ApproxTflops["approximate_tflops_per_second()<br/>tunix/sft/system_metrics_calculator.py"]
    MetricsLogger["MetricsLogger<br/>tunix/sft/metrics_logger.py"] --> OTel["OpenTelemetry / W&B Backends"]
    Mllog["mllog_utils.py"] --> MLPerf["MLPerf Compliance Logs"]

    style MeasureTflops fill:#e1f5ff
    style ApproxTflops fill:#e1f5ff
    style MetricsLogger fill:#e1f5ff
```

**Sources:** [tunix/sft/metrics_logger.py:121-198](), [tunix/sft/system_metrics_calculator.py:23-76](), [tunix/utils/mllog_utils.py:1-20]()

---

## Checkpoint Management (Orbax)

Model state persistence and restoration across distributed training jobs are managed by `CheckpointManager`, which wraps Orbax checkpointing primitives (`orbax-checkpoint`) [pyproject.toml:37](). Checkpoints handle full model states or parameter-efficient subsets like LoRA parameters (`save_only_lora_params`, `restore_only_lora_params`) [tunix/sft/peft_trainer.py:692-697]().

During trainer initialization, `maybe_restore()` checks the `checkpoint_root_directory` for existing checkpoints, deserializes the model state, applies updates via Flax NNX, and fast-forwards the training step counter [tunix/sft/peft_trainer.py:231-238](). RL architectures (such as `RLCluster`) initialize separate checkpoint managers for actor and critic models with synchronized global step metadata [tunix/sft/peft_trainer.py:60-63]().

```mermaid
graph TB
    Trainer["PeftTrainer / RLCluster"] -->|Initialize| Restore["maybe_restore()<br/>tunix/sft/checkpoint_manager.py"]
    Restore -->|Read latest checkpoint| Orbax["Orbax CheckpointManager<br/>orbax.checkpoint"]
    Trainer -->|Save frequency met| Save["save()<br/>tunix/sft/checkpoint_manager.py"]
    Save -->|Serialize state| Orbax

    style Restore fill:#ffe1e1
    style Save fill:#ffe1e1
    style Orbax fill:#ffe1e1
```

**Sources:** [tunix/sft/peft_trainer.py:60-63,206-238,692-722]()

---

## Profiling and Performance Tracing

Tunix separates lightweight step timing from deep XLA execution profiling using `Profiler` and `ProfilerOptions` in `tunix/sft/profiler.py` [tunix/sft/profiler.py:15-56](). 

The `Profiler` class activates and deactivates JAX traces on process index 0 based on step windows (`skip_first_n_steps` and `profiler_steps`) [tunix/sft/profiler.py:45-88](). It supports host and Python tracer levels to capture hardware accelerator profiles (such as HBM usage on TPUs) [tunix/sft/profiler.py:37-43]().

For detailed documentation on the `tunix/perf` package (metrics buffers, span groups, trace export, and Perfetto output), see [Performance Tracing (tunix/perf)](#5.2.1).

```mermaid
graph TB
    TrainingLoop["Training Loop Steps"] -->|Check Step Window| Profiler["Profiler<br/>tunix/sft/profiler.py"]
    Profiler -->|maybe_activate()| JAXStart["jax.profiler.start_trace()"]
    Profiler -->|maybe_deactivate()| JAXStop["jax.profiler.stop_trace()"]
    JAXStart --> XLA["XLA Host/HBM Profiles"]

    style Profiler fill:#fff4e1
    style JAXStart fill:#fff4e1
```

**Sources:** [tunix/sft/profiler.py:26-173](), [tests/sft/profiler_test.py:40-62]()

---

# Page: Performance Tracing (tunix/perf)

# Performance Tracing (tunix/perf)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/perf/experimental/export_v2_test.py](tests/perf/experimental/export_v2_test.py)
- [tests/perf/experimental/timeline_test.py](tests/perf/experimental/timeline_test.py)
- [tests/perf/experimental/timeline_utils_test.py](tests/perf/experimental/timeline_utils_test.py)
- [tests/perf/experimental/trace_writer_test.py](tests/perf/experimental/trace_writer_test.py)
- [tests/perf/experimental/tracer_test.py](tests/perf/experimental/tracer_test.py)
- [tests/perf/export_test.py](tests/perf/export_test.py)
- [tests/perf/metrics_test.py](tests/perf/metrics_test.py)
- [tests/perf/perfetto_test.py](tests/perf/perfetto_test.py)
- [tests/perf/span_test.py](tests/perf/span_test.py)
- [tunix/perf/experimental/constants.py](tunix/perf/experimental/constants.py)
- [tunix/perf/experimental/export.py](tunix/perf/experimental/export.py)
- [tunix/perf/experimental/timeline.py](tunix/perf/experimental/timeline.py)
- [tunix/perf/experimental/timeline_utils.py](tunix/perf/experimental/timeline_utils.py)
- [tunix/perf/experimental/trace_writer.py](tunix/perf/experimental/trace_writer.py)
- [tunix/perf/experimental/tracer.py](tunix/perf/experimental/tracer.py)
- [tunix/perf/export.py](tunix/perf/export.py)
- [tunix/perf/metrics.py](tunix/perf/metrics.py)
- [tunix/perf/perfetto.py](tunix/perf/perfetto.py)
- [tunix/perf/span.py](tunix/perf/span.py)

</details>



The `tunix/perf` package provides low-overhead, JAX-native performance tracing, metrics buffering, and trace export infrastructure tailored for distributed LLM post-training workflows (such as reinforcement learning clusters and SFT). The package supports two parallel architectures: a legacy v1 span-group query model (`tunix/perf/metrics.py`) and an experimental v2 asynchronous timeline and tracer stack (`tunix/perf/experimental/tracer.py`) that exports directly to Perfetto protocol buffers (`tunix/perf/experimental/trace_writer.py`).

---

## 1. Core Data Structures: Spans, Timelines, and Metrics Buffers

Performance tracking relies on recording time durations ("spans") across host threads and TPU devices, organizing them into chronological streams ("timelines"), and aggregating them into metrics buffers.

### Metrics Buffers and Configuration
The v1 metrics subsystem defines `MetricsBuffer` to aggregate metrics per global step and `PerfMetricsOptions` to configure tracing behaviors, such as enabling v1/v2 tracing and specifying trace directories [tunix/perf/metrics.py:65-122]().

```python
@dataclasses.dataclass(slots=True)
class MetricsBuffer:
  global_steps: int
  metrics: dict[str, tuple[list[ArrayLike | str], Callable[[ArrayLike], ArrayLike] | None]] = dataclasses.field(default_factory=dict)
  mode: str = "train"
``` [tunix/perf/metrics.py:65-74]()

### Experimental Timelines and Spans
In the experimental v2 subsystem, execution intervals are represented by `Span` objects containing timestamps, IDs, and arbitrary tag dictionaries [tunix/perf/experimental/timeline.py:31-53](). 

Timelines manage thread-safe nested span stacks and step boundaries via `Timeline` [tunix/perf/experimental/timeline.py:142-182]() and `AsyncTimeline` classes. When `commit_step()` is called on a `Timeline`, active steps are archived into `_committed_steps` for lock-free read access [tunix/perf/experimental/timeline.py:149-186]().

```mermaid
title "Timeline and Span Architecture"
graph TD
    PT[PerfTracer] -->|Manages| HT[Timeline Host Thread]
    PT -->|Manages| DT[AsyncTimeline TPU Device]
    HT -->|Contains| CS[_cur_step dict]
    DT -->|Contains| AS[Async Span Stack]
    CS -->|Wraps| SP[Span Dataclass]
    AS -->|Waits On| AW[_async_wait JAX Future]
```
*Sources: [tunix/perf/experimental/timeline.py:31-140](), [tunix/perf/experimental/timeline.py:142-198](), [tunix/perf/experimental/tracer.py:114-168]()*

Sources:
- `tunix/perf/metrics.py:65-122`
- `tunix/perf/experimental/timeline.py:31-186`
- `tunix/perf/experimental/tracer.py:114-168`

---

## 2. Query API and Metrics Extraction

The v1 metrics framework includes `PerfSpanQuery` to extract specific span groups from hierarchical trace collections using a fluent selector pattern [tunix/perf/metrics.py:133-204]().

```python
# Example query pattern
query.timeline("tpu0").group("global_step").group("mini_batch").get()
``` [tunix/perf/metrics.py:147-156]()

### Metrics Export Helpers
`PerfMetricsExport` converts cluster topologies (such as `ClusterConfig` role-to-mesh assignments) into concrete metrics export functions [tunix/perf/export.py:53-150](). It inspects whether rollout, actor, and reference roles are colocated or disaggregated across TPU meshes and selects the appropriate span extraction handler [tunix/perf/export.py:73-125]().

```mermaid
title "Metrics Export and Query Flow"
graph TD
    CC[ClusterConfig role_to_mesh] -->|Passed to| PME[PerfMetricsExport.from_cluster_config]
    PME -->|Inspects Meshes| R2D[Role-to-Devices Mapping]
    R2D -->|Colocated / Disaggregated| EF[MetricsExportFn Callables]
    EF -->|Queries Timelines| PSQ[PerfSpanQuery Builder]
    PSQ -->|Returns| SG[SpanGroup collections]
```
*Sources: [tunix/perf/export.py:53-181](), [tunix/perf/metrics.py:133-204]()*

Sources:
- `tunix/perf/metrics.py:133-204`
- `tunix/perf/export.py:53-181`

---

## 3. Experimental Tracer and Timeline Management

The experimental `PerfTracer` class (`tunix/perf/experimental/tracer.py`) provides context managers for tracking synchronous host operations and asynchronous JAX device computations.

### Asynchronous Execution and Waitlists
Device spans utilize `AsyncWaitlist` to register JAX PyTrees (`waitlist`) that block completion until device execution finishes [tunix/perf/experimental/tracer.py:45-64](). The background function `_async_wait` wraps `jax.block_until_ready` inside a concurrent `futures.Future` callback handler [tunix/perf/experimental/timeline.py:102-140]().

```python
with tracer.span("rollout", mesh.devices) as span:
  # execute jax operations...
  span.async_end(waitlist)
``` [tunix/perf/experimental/tracer.py:126-130]()

Sources:
- `tunix/perf/experimental/tracer.py:45-131`
- `tunix/perf/experimental/timeline.py:102-140`

---

## 4. Perfetto Output and Trace Export

Both legacy and experimental stacks support serializing traces into Perfetto-compatible trace files.

### Experimental v2 Trace Writer (`PerfettoTraceWriter`)
The v2 trace writer (`tunix/perf/experimental/trace_writer.py`) translates captured `Timeline` objects into Perfetto protocol buffers using `TraceProtoBuilder` [tunix/perf/experimental/trace_writer.py:144-187](). 

Because Perfetto requires strictly nested spans on a single track without arbitrary overlaps, `_assign_lanes` sorts spans by start time and allocates non-overlapping lane indices [tunix/perf/experimental/trace_writer.py:79-113](). `_create_span_name` formats descriptive metadata (such as step numbers, micro-batch indices, and role tags) directly into slice names [tunix/perf/experimental/trace_writer.py:42-76]().

```mermaid
title "Trace Export and Serialization Architecture"
graph TD
    PT[PerfTracer] -->|Yields Timelines| PME2[experimental.export.PerfMetricsExport]
    PME2 -->|Submits Task| EE[ThreadPoolExecutor max_workers=1]
    EE -->|Invokes| PTW[PerfettoTraceWriter]
    PTW -->|Assigns Lanes| LA[_assign_lanes]
    LA -->|Builds Protos| TPB[TraceProtoBuilder]
    TPB -->|Serializes to File| FP[perfetto_trace_v2_timestamp.pb]
```
*Sources: [tunix/perf/experimental/export.py:77-143](), [tunix/perf/experimental/trace_writer.py:79-113](), [tunix/perf/experimental/trace_writer.py:144-187]()*

Sources:
- `tunix/perf/experimental/trace_writer.py:42-187`
- `tunix/perf/experimental/export.py:77-161`
- `tunix/perf/perfetto.py:152-192`

---

# Page: Data Pipeline and Tokenization

# Data Pipeline and Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/deepswe/deepswe_data.py](examples/deepswe/deepswe_data.py)
- [tests/cli/utils/data_test.py](tests/cli/utils/data_test.py)
- [tests/examples/data/math_dataset_test.py](tests/examples/data/math_dataset_test.py)
- [tests/generate/tokenizer_adapter_test.py](tests/generate/tokenizer_adapter_test.py)
- [tunix/cli/utils/data.py](tunix/cli/utils/data.py)
- [tunix/examples/data/math_dataset.py](tunix/examples/data/math_dataset.py)
- [tunix/examples/data/translation_dataset.py](tunix/examples/data/translation_dataset.py)
- [tunix/generate/tokenizer_adapter.py](tunix/generate/tokenizer_adapter.py)

</details>



## Purpose and Scope

This document describes Tunix's data loading, preprocessing, and tokenization infrastructure. It covers:

1. **Tokenizer Adapter System**: The unified `TokenizerAdapter` wrapping SentencePiece, HuggingFace, and custom tokenizers (`[tunix/generate/tokenizer_adapter.py:34-147]()`).
2. **Core Data Sources & Pipelines**: Loading from HuggingFace, TensorFlow Datasets (TFDS), and Grain (`[tunix/examples/data/math_dataset.py:95-157]()`).
3. **Domain Datasets**: Specialized data loaders for math reasoning tasks (GSM8K) and machine translation (MTNT, OPUS-100) (`[tunix/examples/data/math_dataset.py:1-202]()`, `[tunix/examples/data/translation_dataset.py:39-96]()`).
4. **CLI Data Utilities**: Dynamic module loading, argument string parsing, and post-initialization dataset filtering (`[tunix/cli/utils/data.py:38-166]()`).

For information about distributed training and sharding, see [Distributed Training and Sharding](#5.1). For metrics and checkpointing, see [Metrics, Logging, and Checkpointing](#5.2).

---

## Tokenizer Adapter System

The `TokenizerAdapter` class provides a normalized interface across disparate tokenizer libraries, automatically inspecting the underlying tokenizer instance to select the appropriate backend methods (`[tunix/generate/tokenizer_adapter.py:34-147]`).

### Tokenizer Type Detection and Structure

```mermaid
graph TB
    Input["Tokenizer Instance"]
    CheckSP{"isinstance(spm.SentencePieceProcessor)"}
    CheckHF{"_is_hf_tokenizer()<br/>(PreTrainedTokenizerBase in MRO)"}
    CheckNone{"_missing_methods() == []"}
    
    SP["TokenizerType.SP<br/>(SentencePiece)"]
    HF["TokenizerType.HF<br/>(HuggingFace)"]
    Custom["TokenizerType.NONE<br/>(Custom)"]
    Error["ValueError: Missing required methods"]
    
    Interface["Unified TokenizerAdapter Interface<br/>encode(), decode(), bos_id(), eos_id(), pad_id(), apply_chat_template()"]
    
    Input --> CheckSP
    CheckSP -->|Yes| SP
    CheckSP -->|No| CheckHF
    CheckHF -->|Yes| HF
    CheckHF -->|No| CheckNone
    CheckNone -->|Yes| Custom
    CheckNone -->|No| Error
    
    SP --> Interface
    HF --> Interface
    Custom --> Interface
```

**Sources**: `[tunix/generate/tokenizer_adapter.py:28-56]()`, `[tests/generate/tokenizer_adapter_test.py:26-62]()`

### Core Methods and Delegation

The adapter exposes standard methods and delegates unknown attributes back to the underlying tokenizer via `__getattr__` (`[tunix/generate/tokenizer_adapter.py:139-146]()`):

| Method / Property | Return Type | Description |
|-------------------|-------------|-------------|
| `encode(text, **kwargs)` | `list[int]` | Converts text string to token IDs using backend-specific calls (`[tunix/generate/tokenizer_adapter.py:58-64]()`). |
| `decode(ids, **kwargs)` | `str` | Converts token IDs back to a text string (`[tunix/generate/tokenizer_adapter.py:66-72]()`). |
| `bos_id()` | `int` | Returns the beginning-of-sequence token ID (`[tunix/generate/tokenizer_adapter.py:74-80]()`). |
| `eos_id()` | `int` | Returns the end-of-sequence token ID (`[tunix/generate/tokenizer_adapter.py:82-88]()`). |
| `pad_id()` | `int` | Returns padding token ID, fallback-assigning `eos_token` if `pad_token_id` is `None` in HuggingFace (`[tunix/generate/tokenizer_adapter.py:90-103]()`). |
| `dedup_bos_ids(ids)` | `list[int]` | Deduplicates adjacent BOS tokens at sequence start (`[tunix/generate/tokenizer_adapter.py:105-110]()`). |
| `apply_chat_template(...)` | `str \| list[int]` | Applies conversation formatting templates, sanitizing control tokens (`[tunix/generate/tokenizer_adapter.py:148-185]()`). |

**Sources**: `[tunix/generate/tokenizer_adapter.py:58-146]()`

---

## Core Data Sources and Grain Pipelines

Tunix leverages Google's `grain` library alongside `datasets` (HuggingFace) and `tensorflow_datasets` (TFDS) to construct efficient data iterators (`[tunix/examples/data/math_dataset.py:18-20]`).

### Generic Source Loaders

1. **TensorFlow Datasets (TFDS)**: Loads data sources via `tfds.data_source` with ArrayRecord formats and builds `grain.MapDataset` sources (`[tunix/examples/data/math_dataset.py:95-126]()`).
2. **HuggingFace Datasets**: Parses dataset names and configurations (e.g., `repo_id:config_name`) via `_parse_huggingface_dataset_name` and loads via `datasets.load_dataset` (`[tunix/examples/data/math_dataset.py:129-156]()`).
3. **Local Parquet Files**: Instantiates `grain.experimental.ParquetIterDataset` for local file ingestion (`[tunix/examples/data/math_dataset.py:195-196]()`).

**Sources**: `[tunix/examples/data/math_dataset.py:95-202]()`

---

## Domain Datasets

### Math Datasets (`tunix/examples/data/math_dataset.py`)

The math dataset pipeline structures problem-solving inputs (such as GSM8K) with custom system prompts, answer extraction, and chat templates (`[tunix/examples/data/math_dataset.py:29-92]()`).

```mermaid
graph LR
    Raw["Raw Dataset Record<br/>{'question': ..., 'answer': ...}"] --> DecodeBytes["Decode bytes to utf-8 if needed<br/>Sanitize control tokens"]
    DecodeBytes --> ApplyTpl{"Tokenizer has<br/>apply_chat_template?"}
    ApplyTpl -->|Yes| HFPrompt["tokenizer.apply_chat_template()<br/>System + User messages"]
    ApplyTpl -->|No| CustomPrompt["TEMPLATE.format()<br/>System Prompt + Question"]
    HFPrompt --> Extract["extract_hash_answer()<br/>Parse '####' answer"]
    CustomPrompt --> Extract
    Extract --> Output["Processed Record<br/>{'prompts': ..., 'question': ..., 'answer': ...}"]
```

**Sources**: `[tunix/examples/data/math_dataset.py:47-92]()`, `[tests/examples/data/math_dataset_test.py:61-139]()`

### Translation Datasets (`tunix/examples/data/translation_dataset.py`)

Translation recipes (e.g., MTNT `mtnt/en-fr` and OPUS-100 `Helsinki-NLP/opus-100`) tokenize source and target text, bundle them into `TrainingInput` structures, and apply target masking (`[tunix/examples/data/translation_dataset.py:39-186]`).

#### Key Translation Pipeline Classes

* `_Tokenize`: Tokenizes source text with prefixes/suffixes and target text with EOS tokens (`[tunix/examples/data/translation_dataset.py:125-157]()`).
* `_BuildTrainInput`: Concatenates source and target tokens, constructs a target mask (`q_mask=0` for inputs, `a_mask=1` for targets), and pads up to `max_seq_len` (`[tunix/examples/data/translation_dataset.py:159-190]()`).

**Sources**: `[tunix/examples/data/translation_dataset.py:39-190]()`

---

## CLI Data Utilities (`tunix/cli/utils/data.py`)

The CLI data utility module provides dynamic data loading and post-processing for training scripts (`[tunix/cli/utils/data.py:1-261]()`).

### Module Specifier Loading

`get_dataset_from_module()` parses dataset specifiers (e.g., `data.coding:create_dataset(name='v0')` or file paths like `/path/to/data.py:get_dataset`) using abstract syntax tree (AST) argument parsing (`[tunix/cli/utils/data.py:38-166]()`).

```mermaid
graph TB
    Spec["Specifier String<br/>'data.module:create_dataset(arg1=val)'"] --> ParseSpec["Split module path, function name, and args part"]
    ParseSpec --> LoadMod{Is file path or module name?}
    LoadMod -->|File Path| FileLoader["importlib.util.spec_from_file_location()<br/>exec_module()"]
    LoadMod -->|Module Name| ImportMod["importlib.import_module()"]
    FileLoader --> ParseArgs["parse_call_string()<br/>AST-based argument parsing"]
    ImportMod --> ParseArgs
    ParseArgs --> CallFunc["Invoke factory function<br/>func(*args, **kwargs)"]
    CallFunc --> ApplyChat{"apply_chat_template_to_dataset?"}
    ApplyChat -->|Yes| MapChat["dataset.map(apply_chat_template)"]
    ApplyChat -->|No| ReturnDS["Return dataset"]
    MapChat --> ReturnDS
```

**Sources**: `[tunix/cli/utils/data.py:38-166]()`, `[tests/cli/utils/data_test.py:105-187]()`

### Post-Initialization Dataset Processing

`post_init_dataset()` applies transformations such as normalization, prompt length filtering, dataset splitting by fraction, epoch repetition, and batching (`[tunix/cli/utils/data.py:168-261]()`).

**Sources**: `[tunix/cli/utils/data.py:168-262]`, `[tests/cli/utils/data_test.py:188-371]()`

---

# Page: CLI and Model Configuration System

# CLI and Model Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rl/grpo/gsm8k/configs/gemma2_2b.yaml](examples/rl/grpo/gsm8k/configs/gemma2_2b.yaml)
- [tests/cli/config_test.py](tests/cli/config_test.py)
- [tests/cli/ppo_main_test.py](tests/cli/ppo_main_test.py)
- [tunix/cli/README.md](tunix/cli/README.md)
- [tunix/cli/base_config.yaml](tunix/cli/base_config.yaml)
- [tunix/cli/config.py](tunix/cli/config.py)
- [tunix/cli/grpo_main.py](tunix/cli/grpo_main.py)
- [tunix/cli/ppo_main.py](tunix/cli/ppo_main.py)
- [tunix/oss/utils.py](tunix/oss/utils.py)
- [tunix/utils/script_utils.py](tunix/utils/script_utils.py)

</details>



## Purpose and Scope

The CLI and Model Configuration System provides the foundational command-line interface, configuration resolution engine, component factories, and execution pipelines for the Tunix framework. It bridges user-specified YAML configuration files, environment variables, and CLI overrides (`key=value`), handling end-to-end orchestration for Supervised Fine-Tuning (SFT) and Reinforcement Learning (RL) pipelines such as Group Relative Policy Optimization (GRPO) and Proximal Policy Optimization (PPO).

This page details:
1. **CLI Entrypoints and Pipelines** ([tunix/cli/grpo_main.py](), [tunix/cli/ppo_main.py](), [tunix/cli/README.md]()): Executable scripts and pipeline classes (`GrpoPipeline`, `PpoPipeline`) driving training workflows.
2. **Configuration Management** ([tunix/cli/config.py]()): The `HyperParameters` class, configuration precedence, and OmegaConf integration.
3. **Environment Variable System** ([tunix/cli/config.py:40-59]()): The `T_` prefix mapping, type parsing, and conflict resolution.
4. **Component Factories & Helpers**: Creation of Optax optimizers, JAX device meshes, training configuration dictionaries, tokenizers, and reward functions.

---

## CLI Entrypoints and Pipeline Architecture

Tunix provides distinct entry points under `tunix/cli/` to trigger different post-training tasks:
- `peft_main.py`: Triggers Parameter-Efficient Fine-Tuning (PEFT/LoRA) using `PeftTrainer`.
- `grpo_main.py`: Triggers standard or agentic GRPO training via `GrpoPipeline`.
- `ppo_main.py`: Triggers PPO training via `PpoPipeline`.

### Pipeline Execution Flow

```mermaid
graph TB
    subgraph "CLI Entrypoints"
        PeftMain["tunix/cli/peft_main.py"]
        GrpoMain["tunix/cli/grpo_main.py<br/>GrpoPipeline"]
        PpoMain["tunix/cli/ppo_main.py<br/>PpoPipeline"]
    end
    
    subgraph "Pipeline Base & Config"
        BasePipeline["base_rl_pipeline.BasePipeline"]
        HP["config.HyperParameters<br/>YAML + Env + CLI"]
    end
    
    subgraph "Execution & Learners"
        PeftTrainer["PeftTrainer"]
        GrpoLearner["GrpoLearner / GRPOLearner"]
        PpoLearner["PpoLearner"]
    end
    
    PeftMain --> HP
    GrpoMain --> GrpoPipeline
    GrpoPipeline --> BasePipeline
    PpoMain --> PpoPipeline
    PpoPipeline --> BasePipeline
    
    BasePipeline --> HP
    HP --> PeftTrainer
    HP --> GrpoLearner
    HP --> PpoLearner
    
    style GrpoPipeline fill:#f9f9f9
    style PpoPipeline fill:#f9f9f9
    style HP fill:#f9f9f9
```

### GrpoPipeline and PpoPipeline Implementation

The `GrpoPipeline` ([tunix/cli/grpo_main.py:43-180]()) and `PpoPipeline` ([tunix/cli/ppo_main.py:35-101]()) inherit from `BasePipeline` and manage initialization of tokenizers, data loaders, reward functions, and the underlying RL engines (`rl_cluster.py`).

- **`GrpoPipeline`**: Supports `training_mode: "grpo"` (default single-turn using `GrpoLearner`) and `training_mode: "agentic_grpo"` (multi-turn agentic workflows using `GRPOLearner`) [tunix/cli/grpo_main.py:43-66]. It dynamically resolves agent and environment class paths via `_load_class_from_path` [tunix/cli/grpo_main.py:164-176].
- **`PpoPipeline`**: Supports `training_mode: "ppo"` using `PpoLearner` [tunix/cli/ppo_main.py:35-96].

Sources: [tunix/cli/grpo_main.py:43-180](), [tunix/cli/ppo_main.py:35-101](), [tunix/cli/README.md:1-16]()

---

## Configuration Management and HyperParameters

Configuration parsing, merging, validation, and component instantiation are handled by the `HyperParameters` class in `tunix/cli/config.py`.

### Configuration Precedence Order

Configurations are merged from three distinct layers, with later sources overriding earlier ones:
1. **Base Config File**: The primary positional argument (e.g., `base_config.yaml`).
2. **Config File Override**: An optional `override_config_file=/path/to/file.yaml` argument.
3. **CLI Arguments**: Explicit `key=value` overrides parsed via OmegaConf.
4. **Environment Variables**: Prefixed with `T_` (e.g., `T_LEARNING_RATE=1e-4`), subject to strict conflict checks against CLI arguments.

```mermaid
graph TB
    YAML["1. Base YAML Config<br/>(e.g., base_config.yaml)"]
    OverrideFile["2. Override YAML File<br/>(override_config_file=...)"]
    EnvVars["3. Environment Variables<br/>(T_* prefix)"]
    CLIArgs["4. CLI Arguments<br/>(key=value pairs)"]
    
    YAML --> Merge
    OverrideFile --> Merge
    EnvVars --> Merge
    CLIArgs --> Merge
    
    subgraph "Merge & Validation Engine [tunix/cli/config.py]"
        Merge["OmegaConf.from_cli & Merge"]
        ConflictCheck["_validate_env_variable<br/>Reject CLI+ENV conflicts"]
        TypeParse["_yaml_types_to_parser<br/>Type Conversion"]
        Validation["Validation Passes<br/>(_validate_tokenizer, _validate_model_source)"]
    end
    
    Merge --> ConflictCheck
    ConflictCheck --> TypeParse
    TypeParse --> Validation
    Validation --> FinalHP["HyperParameters.config<br/>OrderedDict"]
    
    style FinalHP fill:#f9f9f9
    style Merge fill:#f9f9f9
```

Sources: [tunix/cli/config.py:170-207](), [tests/cli/config_test.py:103-132]()

---

## Environment Variable System

Environment variables provide an alternative configuration channel using the `T_` prefix and uppercase naming convention (`yaml_key_to_env_key`) [tunix/cli/config.py:40-53].

### Naming Mapping and Type Parsers

| YAML Key | Environment Variable | Parsing Logic |
|----------|---------------------|---------------|
| `model_name` | `T_MODEL_NAME` | String pass-through |
| `learning_rate` | `T_LEARNING_RATE` | `float()` |
| `max_steps` | `T_MAX_STEPS` | `int()` |
| `use_flash_attention` | `T_USE_FLASH_ATTENTION` | `string_to_bool()` |

If a parameter is specified via **both** a command-line argument and an environment variable, `_validate_env_variable` raises a `ValueError` to prevent ambiguity [tunix/cli/config.py:185-207].

Sources: [tunix/cli/config.py:40-71](), [tunix/cli/config.py:185-207]()

---

## Component Factories and Helper Utilities

The `HyperParameters` class provides factory methods to instantiate optimizers, device meshes, and training dictionaries directly from the parsed configuration structure.

```mermaid
graph TB
    HP["HyperParameters Instance"]
    
    subgraph "Factory Methods"
        Opt["create_optimizer(*keys)<br/>Optax GradientTransformation"]
        Mesh["create_mesh(model_key)<br/>jax.sharding.Mesh"]
        TrainCfg["obtain_training_config_dict(key)<br/>TrainingConfig Dict"]
        Reward["obtain_reward_fn()<br/>List[Callable]"]
    end
    
    HP --> Opt
    HP --> Mesh
    HP --> TrainCfg
    HP --> Reward
    
    style HP fill:#f9f9f9
    style Opt fill:#f9f9f9
    style Mesh fill:#f9f9f9
```

### Optimizer Creation (`create_optimizer`)
The `create_optimizer` method parses `optimizer_config` sub-dictionaries, resolves Optax optimizers (e.g., `adamw`, `sgd`), and builds learning rate schedules (such as `warmup_cosine_decay_schedule`) with argument signature verification [tunix/cli/config.py:272-397].

### Mesh Creation (`create_mesh`)
The `create_mesh` method parses shape tuples (e.g., `"(2, 4)"`) and axis names (`"('fsdp', 'tp')"`) using `ast.literal_eval`, validates device counts against `jax.device_count()`, and returns a `jax.sharding.Mesh` [tunix/cli/config.py:399-488].

Sources: [tunix/cli/config.py:272-488](), [tests/cli/config_test.py:191-317]()

---

## Reward Function Loading

The `obtain_reward_fn` method dynamically loads reward evaluation callables from paths specified under the `reward_functions` list in the YAML configuration [tunix/cli/config.py:708-754].

```mermaid
graph LR
    Config["reward_functions list<br/>(e.g., ['tunix/cli/reward_fn/gsm8k.py'])"]
    VerlFlag["verl_compatible: bool"]
    
    CheckVerl{"verl_compatible?"}
    LoadModule["importlib / exec<br/>Load Python module"]
    
    Native["Return all callable functions<br/>from module"]
    VerlWrapper["Wrap module.compute_score<br/>as reward callable"]
    
    Config --> CheckVerl
    VerlFlag --> CheckVerl
    
    CheckVerl -->|False| LoadModule --> Native
    CheckVerl -->|True| LoadModule --> VerlWrapper
    
    style Native fill:#f9f9f9
    style VerlWrapper fill:#f9f9f9
```

- **Native Mode (`verl_compatible: false`)**: Dynamically loads the specified python files and returns all defined functions [tunix/cli/config.py:708-754].
- **Verl Compatible Mode (`verl_compatible: true`)**: Wraps the module's `compute_score` function into a standard scoring callable [tunix/cli/config.py:708-754].

Sources: [tunix/cli/config.py:708-754](), [tests/cli/config_test.py:403-437]()

---

## Configuration Validation

Before pipeline execution, `HyperParameters` performs strict validation passes:
1. **Tokenizer Validation (`_validate_tokenizer`)**: Confirms `tokenizer_type` is valid (`sentencepiece` or `huggingface`) and that `HF_TOKEN` is present in the environment if using HuggingFace tokenizers [tunix/cli/config.py:114-133].
2. **Model Source Validation (`_validate_model_source`)**: Checks that `model_source` belongs to supported backends (`kaggle`, `huggingface`, `gcs`, `internal`, `maxtext`, or empty) and requires `intermediate_ckpt_dir` for Kaggle/HuggingFace conversions [tunix/cli/config.py:168-184].
3. **Workflow Support Checks**: Ensures model prefixes (e.g., `gemma`, `gemma3`, `llama`) align with valid download workflows [tunix/cli/config.py:186-228].

Sources: [tunix/cli/config.py:114-228](), [tests/cli/config_test.py:158-188]()

---

# Page: Experimental Distributed Orchestration

# Experimental Distributed Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/experimental/common/datatypes_test.py](tests/experimental/common/datatypes_test.py)
- [tests/experimental/common/rpc_utils_test.py](tests/experimental/common/rpc_utils_test.py)
- [tests/experimental/orchestrator/algorithm_adapter_test.py](tests/experimental/orchestrator/algorithm_adapter_test.py)
- [tests/experimental/orchestrator/batch_assembly_test.py](tests/experimental/orchestrator/batch_assembly_test.py)
- [tests/experimental/orchestrator/orchestrator_test.py](tests/experimental/orchestrator/orchestrator_test.py)
- [tests/experimental/orchestrator/rl_program_test.py](tests/experimental/orchestrator/rl_program_test.py)
- [tests/experimental/rollout/router_replay_end_to_end_test.py](tests/experimental/rollout/router_replay_end_to_end_test.py)
- [tunix/experimental/common/datatypes.py](tunix/experimental/common/datatypes.py)
- [tunix/experimental/common/rpc_utils.py](tunix/experimental/common/rpc_utils.py)
- [tunix/experimental/docs/orchestrator_plan_v2.md](tunix/experimental/docs/orchestrator_plan_v2.md)
- [tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py](tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py)
- [tunix/experimental/orchestrator/algorithm_adapter.py](tunix/experimental/orchestrator/algorithm_adapter.py)
- [tunix/experimental/orchestrator/batch_assembly.py](tunix/experimental/orchestrator/batch_assembly.py)
- [tunix/experimental/orchestrator/orchestrator.py](tunix/experimental/orchestrator/orchestrator.py)
- [tunix/experimental/orchestrator/rl_program.py](tunix/experimental/orchestrator/rl_program.py)
- [tunix/experimental/orchestrator/simple_orchestrator_nb.py](tunix/experimental/orchestrator/simple_orchestrator_nb.py)
- [tunix/experimental/worker/rollout_worker.py](tunix/experimental/worker/rollout_worker.py)

</details>



The `tunix/experimental` stack provides a disaggregated Orchestrator V2 architecture designed for distributed Reinforcement Learning training of Large Language Models. By decoupling the control-plane scheduling from heavy data-plane execution across heterogeneous worker nodes (such as TPU trainers and CPU rollout servers), the experimental stack achieves high TPU utilization, flexible batch assembly, low-latency rollout generation, and robust weight synchronization.

```mermaid
graph TD
    subgraph "Control Plane"
        A["ClusterOrchestrator"] -->|"supervises"| B["WorkerRegistry"]
        A -->|"runs"| C["StandardRLProgram"]
        C -->|"uses"| D["AlgorithmAdapter"]
    end
    subgraph "Data Plane Workers"
        C -->|"dispatches"| E["DistributedRLEngine"]
        E -->|"rpc"| F["TrainerWorker"]
        E -->|"rpc"| G["RolloutWorker"]
        E -->|"rpc"| H["InferenceWorker"]
    end
    
    classDef default stroke:#333,fill:#fff;
```
*Sources: tunix/experimental/orchestrator/orchestrator.py:42-70, tunix/experimental/orchestrator/rl_program.py:88-116*

---

## 6.1. Orchestrator V2 and RL Programs

The orchestrator subsystem coordinates cluster-wide operations through `ClusterOrchestrator`, which manages worker registration, lifecycle events, health monitoring, and startup validation. Multi-stage asynchronous workflows are executed via `StandardRLProgram`, driving concurrent stages for rollout dispatching, response polling, advantage critique, and streaming gradient accumulation.

Batch assembly is handled by `BatchAssembler` implementations (`SequencePackedBatchAssembler` and `PaddedBatchAssembler`), which structure unbatched `RLTrainerPayload` objects into packed 1D token sequences or padded 2D rectangular tensors.

For details, see [Orchestrator V2 and RL Programs](#6.1).

*Sources: tunix/experimental/orchestrator/orchestrator.py:42-70, tunix/experimental/orchestrator/rl_program.py:88-116, tunix/experimental/orchestrator/batch_assembly.py:84-111*

---

## 6.2. Distributed RL Engine and Workers

The `DistributedRLEngine` abstracts remote worker communication, routing training steps, rollout requests, and log-probability computations across worker instances. Worker roles are divided into `TrainerWorker` (backed by experimental `PeftTrainer` v2), `RolloutWorker`, and `InferenceWorker` (reference policy), communicating via gRPC remote execution wrappers.

For details, see [Distributed RL Engine and Workers](#6.2).

*Sources: tunix/experimental/orchestrator/distributed_rl_engine.py:1-50, tunix/experimental/worker/abstract_worker.py:1-40*

---

## 6.3. Rollout Adapters, Managers, and Collectors

The experimental rollout package provides sampler adapters (`vanilla`, `vLLM`, `inprocess_vllm`), rollout managers, and collectors. These components execute asynchronous episode loops, interact with task environments and agents, and convert generated text and tokens into standardized trajectory items.

For details, see [Rollout Adapters, Managers, and Collectors](#6.3).

*Sources: tunix/experimental/rollout/manager.py:1-50, tunix/experimental/worker/rollout_worker.py:60-99*

---

## 6.4. Weight Synchronization (Raiden)

Weight synchronization is managed by the `weight_sync` subsystem, which includes the Raiden synchronizer, coordinators, handlers, preloaders, and delegate mechanisms. These components push updated model parameters from the trainer workers to rollout and inference workers across the cluster.

For details, see [Weight Synchronization (Raiden)](#6.4).

*Sources: tunix/experimental/weight_sync/weight_sync.py:1-60*

---

## 6.5. Trajectory Storage and Queues

Trajectory management relies on core datatypes, formatters, in-memory and file-based stores, asynchronous writers, lineage tracking utilities, and the trajectory queue manager. These components coordinate asynchronous producer-consumer handoffs between rollout collection and training steps.

For details, see [Trajectory Storage and Queues](#6.5).

*Sources: tunix/experimental/common/datatypes.py:55-77, tunix/experimental/queue_manager/trajectory_queue_manager.py:1-50*

---

## 6.6. Distributed Runtime and Deployment

The distributed runtime package provides execution contexts, service discovery utilities, remote executors, and automated configuration generators for deploying workloads on Kubernetes, JobSet, and Pathways infrastructures.

For details, see [Distributed Runtime and Deployment](#6.6).

*Sources: tunix/experimental/distributed/runtime/context.py:1-40*

---

## 6.7. Distributed Example Workloads

The experimental stack includes end-to-end distributed example workloads such as the distributed GSM8K GRPO training script (`run_gsm8k_dist_grpo.py`), DeepSWE training demos, and remote-execution integration tests.

```mermaid
graph LR
    subgraph "Code Entity Space"
        CLI["run_gsm8k_dist_grpo.py"] -->|"instantiates"| Orch["ClusterOrchestrator"]
        Orch -->|"runs"| Prog["StandardRLProgram"]
        Prog -->|"uses"| Adap["GRPOAdapter"]
        Adap -->|"delegates"| Core["algo_core.grpo_loss_fn"]
    end
    
    classDef default stroke:#333,fill:#fff;
```
*Sources: tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py:15-26, tunix/experimental/orchestrator/rl_program.py:88-116, tunix/experimental/orchestrator/algorithm_adapter.py:141-188*

For details, see [Distributed Example Workloads](#6.7).

*Sources: tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py:15-58*

---

# Page: Orchestrator V2 and RL Programs

# Orchestrator V2 and RL Programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/experimental/common/datatypes_test.py](tests/experimental/common/datatypes_test.py)
- [tests/experimental/common/rpc_utils_test.py](tests/experimental/common/rpc_utils_test.py)
- [tests/experimental/orchestrator/algorithm_adapter_test.py](tests/experimental/orchestrator/algorithm_adapter_test.py)
- [tests/experimental/orchestrator/batch_assembly_test.py](tests/experimental/orchestrator/batch_assembly_test.py)
- [tests/experimental/orchestrator/health_monitor_test.py](tests/experimental/orchestrator/health_monitor_test.py)
- [tests/experimental/orchestrator/lifecycle_test.py](tests/experimental/orchestrator/lifecycle_test.py)
- [tests/experimental/orchestrator/orchestrator_test.py](tests/experimental/orchestrator/orchestrator_test.py)
- [tests/experimental/orchestrator/rl_program_test.py](tests/experimental/orchestrator/rl_program_test.py)
- [tests/experimental/orchestrator/worker_registry_test.py](tests/experimental/orchestrator/worker_registry_test.py)
- [tests/experimental/rollout/router_replay_end_to_end_test.py](tests/experimental/rollout/router_replay_end_to_end_test.py)
- [tunix/experimental/common/datatypes.py](tunix/experimental/common/datatypes.py)
- [tunix/experimental/common/rpc_utils.py](tunix/experimental/common/rpc_utils.py)
- [tunix/experimental/docs/orchestrator_plan_v2.md](tunix/experimental/docs/orchestrator_plan_v2.md)
- [tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py](tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py)
- [tunix/experimental/orchestrator/algorithm_adapter.py](tunix/experimental/orchestrator/algorithm_adapter.py)
- [tunix/experimental/orchestrator/batch_assembly.py](tunix/experimental/orchestrator/batch_assembly.py)
- [tunix/experimental/orchestrator/health_monitor.py](tunix/experimental/orchestrator/health_monitor.py)
- [tunix/experimental/orchestrator/lifecycle.py](tunix/experimental/orchestrator/lifecycle.py)
- [tunix/experimental/orchestrator/orchestrator.py](tunix/experimental/orchestrator/orchestrator.py)
- [tunix/experimental/orchestrator/rl_program.py](tunix/experimental/orchestrator/rl_program.py)
- [tunix/experimental/orchestrator/simple_orchestrator_nb.py](tunix/experimental/orchestrator/simple_orchestrator_nb.py)
- [tunix/experimental/orchestrator/worker_registry.py](tunix/experimental/orchestrator/worker_registry.py)
- [tunix/experimental/worker/rollout_worker.py](tunix/experimental/worker/rollout_worker.py)

</details>



## Purpose and Scope

This section documents the experimental disaggregated orchestrator architecture (**Orchestrator V2**) and multi-stage Reinforcement Learning programs (`RLProgram`) within the `tunix.experimental.orchestrator` package. It covers the cluster control-plane coordination (`ClusterOrchestrator`), worker registration and discovery (`WorkerRegistry`), lifecycle management (`LifecycleDriver`), health checking (`HealthMonitor`), asynchronous training execution (`StandardRLProgram`), batch assembly mechanics (sequence packing vs. rectangular padding), and algorithmic integration via `AlgorithmAdapter`.

Sources: `tunix/experimental/orchestrator/orchestrator.py:15-70()`, `tunix/experimental/orchestrator/rl_program.py:15-68()`

---

## Cluster Orchestrator and Control Plane

The `ClusterOrchestrator` class acts as the centralized control-plane supervisor for distributed reinforcement learning jobs. It manages worker handles, coordinates bring-up and teardown routines, initializes the `DistributedRLEngine`, and oversees worker health.

### Key Components and Registration Flow

`ClusterOrchestrator` maintains worker mappings via `_remote_worker_handles`, `_remote_worker_handles_by_id`, and `_remote_worker_infos`. Workers register either programmatically via `register_worker_handle()` or dynamically via network discovery using `register_worker_from_hostname()`.

```mermaid
graph TD
    subgraph "Control Plane"
        CO["ClusterOrchestrator\n(tunix/experimental/orchestrator/orchestrator.py)"]
        WR["WorkerRegistry\n(tunix/experimental/orchestrator/worker_registry.py)"]
        LD["LifecycleDriver\n(tunix/experimental/orchestrator/lifecycle.py)"]
        HM["HealthMonitor\n(tunix/experimental/orchestrator/health_monitor.py)"]
    end

    subgraph "Remote Workers"
        TW["TrainerWorker\n(ActorHandle grpc://...)"]
        RW["RolloutWorker\n(ActorHandle grpc://...)"]
        IW["InferenceWorker\n(ActorHandle grpc://...)"]
    end

    CO -->|Manages| WR
    CO -->|Drives bringup| LD
    CO -->|Polls health| HM
    CO -->|Registers gRPC handles| TW
    CO -->|Registers gRPC handles| RW
    CO -->|Registers gRPC handles| IW
```
*Figure 1: ClusterOrchestrator Control Plane and Worker Architecture bridging natural language components to code entities.*

Sources: `tunix/experimental/orchestrator/orchestrator.py:42-165()`, `tests/experimental/orchestrator/orchestrator_test.py:31-46()`

---

## Worker Registry, Lifecycle, and Health Monitoring

Orchestrator V2 decouples cluster infrastructure management into distinct modular subsystems:

1. **`WorkerRegistry`**: Tracks active workers, role bindings (`datatypes.Role`), and metadata structures. It supports lookup queries and group management.
2. **`LifecycleDriver`**: Orchestrates state transitions (`PENDING`, `INITIALIZING`, `COMPILING`, `READY`, `SYNCING`, `DRAINING`, `STOPPED`, `ERROR`) across worker pools during bring-up and shutdown sequences.
3. **`HealthMonitor`**: Periodically pings worker health endpoints via heartbeats, logging unresponsive nodes and managing fault tolerance.
4. **`StartupValidator`**: Validates configuration parameters, sharding specs, mesh dimensions, and worker topology before launching training loops.

Sources: `tunix/experimental/orchestrator/worker_registry.py:1-80()`, `tunix/experimental/orchestrator/lifecycle.py:1-60()`, `tunix/experimental/orchestrator/health_monitor.py:1-75()`

---

## Standard RL Programs and Multi-Stage Workflow

`StandardRLProgram` extends the abstract base class `RLProgram` to run asynchronous multi-stage reinforcement learning pipelines. It coordinates four concurrent execution stages:

1. **Rollout Dispatch Stage**: Dispatches generation prompts to the `RolloutWorker` pool with backpressure controls governed by policy staleness bounds (`max_staleness`).
2. **Polling Stage**: Long-polls completed rollout trajectories from the `TrajectoryQueueManager` (`raw_q`).
3. **Critique Stage**: Evaluates environment rewards, computes token advantages via `AlgorithmAdapter`, and computes reference KL log-probabilities if required.
4. **Train Stage**: Feeds assembled microbatches into the `DistributedRLEngine` for streaming gradient accumulation and parameter updates.

```mermaid
graph TD
    subgraph "StandardRLProgram Execution DAG"
        DS["Dataset Stream"] -->|Prompts| RD["Rollout Dispatch Stage\n(_wait_for_dispatch_window)"]
        RD -->|RolloutRequest| RW["RolloutWorker\n(vLLM / Vanilla)"]
        RW -->|RolloutResponse| PS["Polling Stage\n(TrajectoryQueueManager raw_q)"]
        PS -->|Raw Trajectories| CS["Critique Stage\n(Reward & Advantage Calculation)"]
        CS -->|Scored Items| BA["Batch Assembler\n(SequencePacked / Padded)"]
        BA -->|RLTrainerPayload| TS["Train Stage\n(DistributedRLEngine.train_step)"]
        TS -->|Updated Weights| WS["Weight Synchronization\n(Raiden / Protocol Sync)"]
        WS -.->|Sync Policy Version| RD
    end
```
*Figure 2: StandardRLProgram execution flow bridging stage semantics to `StandardRLProgram` implementation details.*

Sources: `tunix/experimental/orchestrator/rl_program.py:60-177()`, `tests/experimental/orchestrator/rl_program_test.py:172-202()`

---

## Batch Assembly: Sequence Packing vs. Padded

The batch assembly subsystem (`tunix/experimental/orchestrator/batch_assembly.py`) transforms unbatched `RLTrainerPayload` items into fixed-shape microbatches suitable for JAX compilation and tensor execution.

### BatchAssembler Implementations

- **`PaddedBatchAssembler`**: Performs rectangular 2D padding on prompt and response token arrays up to `max_prompt_length` and `max_response_length`, attaching corresponding attention masks.
- **`SequencePackedBatchAssembler`**: Packs multiple variable-length prompt-response sequences into a single 1D tensor up to `max_seq_token_per_tpu`, optimizing MXU utilization (>90%) for Flash/FlexAttention backends.

```python
@dataclasses.dataclass
class BatchConfig:
  pad_id: int = 0
  max_prompt_length: int | None = None
  max_response_length: int | None = None
  max_seq_token_per_tpu: int | None = None
  max_segments_per_packed_row: int | None = None
  trainer_fsdp: int | None = None
  trainer_dp: int | None = None
```

Sources: `tunix/experimental/orchestrator/batch_assembly.py:43-76()`, `tests/experimental/orchestrator/batch_assembly_test.py:27-138()`

---

## Algorithm Adapters and Loss Wiring

`AlgorithmAdapter` subclasses encapsulate policy optimization math, return computations, advantage estimators, and loss functions by delegating core tensor computations to `tunix.rl.algo_core`.

### GRPOAdapter Mechanics

`GRPOAdapter` implements Group Relative Policy Optimization (GRPO):
- Computes group-normalized advantages over rollout groups of size $G$ (`group_size`).
- Exposes `loss_fn()` returning `algo_core.grpo_loss_fn`.
- Translates `TrajectoryItem` sequences into typed `RLTrainerPayload` objects containing prompt IDs, completion IDs, action masks, advantages, and old per-token log-probabilities.

```python
class GRPOAdapter(AlgorithmAdapter):
  def compute_advantages(
      self,
      rewards: np.ndarray | jnp.ndarray | Sequence[float],
      num_generations: int | None = None,
      **kwargs: Any,
  ) -> jnp.ndarray:
    ...
```

Sources: `tunix/experimental/orchestrator/algorithm_adapter.py:88-207()`, `tests/experimental/orchestrator/algorithm_adapter_test.py:22-95()`

---

# Page: Distributed RL Engine and Workers

# Distributed RL Engine and Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/experimental/orchestrator/distributed_rl_engine_test.py](tests/experimental/orchestrator/distributed_rl_engine_test.py)
- [tests/experimental/train/peft_trainer_v2_test.py](tests/experimental/train/peft_trainer_v2_test.py)
- [tests/experimental/worker/inference_worker_test.py](tests/experimental/worker/inference_worker_test.py)
- [tests/experimental/worker/remote_execution_test.py](tests/experimental/worker/remote_execution_test.py)
- [tests/experimental/worker/traffic_controller_test.py](tests/experimental/worker/traffic_controller_test.py)
- [tests/experimental/worker/trainer_worker_weight_sync_test.py](tests/experimental/worker/trainer_worker_weight_sync_test.py)
- [tunix/experimental/orchestrator/distributed_rl_engine.py](tunix/experimental/orchestrator/distributed_rl_engine.py)
- [tunix/experimental/orchestrator/rl_engine_interface.py](tunix/experimental/orchestrator/rl_engine_interface.py)
- [tunix/experimental/train/abstract_trainer.py](tunix/experimental/train/abstract_trainer.py)
- [tunix/experimental/train/peft_trainer_v2.py](tunix/experimental/train/peft_trainer_v2.py)
- [tunix/experimental/worker/abstract_worker.py](tunix/experimental/worker/abstract_worker.py)
- [tunix/experimental/worker/inference_worker.py](tunix/experimental/worker/inference_worker.py)
- [tunix/experimental/worker/remote_execution.py](tunix/experimental/worker/remote_execution.py)
- [tunix/experimental/worker/traffic_controller.py](tunix/experimental/worker/traffic_controller.py)
- [tunix/experimental/worker/trainer_worker.py](tunix/experimental/worker/trainer_worker.py)

</details>



This page documents the distributed compute routing surface and worker abstraction layer under Tunix's Orchestrator V2 architecture (`tunix/experimental/orchestrator/` and `tunix/experimental/worker/`). It covers `DistributedRLEngine`, the `AbstractRLEngine` interface contract, `PeftTrainer v2`, role-based worker wrappers (`TrainerWorker`, `InferenceWorker`), gRPC remote execution models, and traffic control.

---

## 1. Purpose and Scope

In Tunix's disaggregated reinforcement learning pipeline, the orchestration tier decouples training loops from rollout generation and reference/reward scoring. The components documented here provide:
1. **Compute Routing**: A unified protocol (`AbstractRLEngine`) and router implementation (`DistributedRLEngine`) for dispatching tasks across asynchronous worker pools [tunix/experimental/orchestrator/distributed_rl_engine:134-154](), [tunix/experimental/orchestrator/rl_engine_interface:27-180]().
2. **Unified Remote Execution**: A universal Actor Model (`ActorHandle`, `RoutingActorPool`, `GrpcRemoteExecutionServer`) that serializes arbitrary method calls over gRPC using `cloudpickle` [tunix/experimental/worker/remote_execution:15-35]().
3. **Role-Based Workers**: Encapsulation wrappers (`TrainerWorker`, `InferenceWorker`) that expose domain logic to the orchestrator through standard lifecycle and RPC boundaries [tunix/experimental/worker/trainer_worker:27-34](), [tunix/experimental/worker/inference_worker:60-68]().
4. **Trainer Core**: Step-level PEFT training logic (`PeftTrainer`) supporting sequence packing, gradient accumulation, and compilation caching [tunix/experimental/train/peft_trainer_v2:60-113]().

---

## 2. Architecture and Data Flow

The distributed engine sits between the cluster orchestrator and specialized worker pools (actor trainers, rollout servers, reference models, and reward models).

```mermaid
graph TD
    subgraph Orchestration["Orchestration Tier"]
        O2[ClusterOrchestrator V2] -->|implements| ARE[AbstractRLEngine]
        ARE -->|routed via| DRE[DistributedRLEngine]
    end

    subgraph Routing["Routing & Transport"]
        DRE -->|RoutingActorPool| RAP[RoutingActorPool]
        RAP -->|gRPC / cloudpickle| RE[remote_execution]
    end

    subgraph Workers["Worker Pools"]
        RE --> TW[TrainerWorker]
        RE --> RW[RolloutWorker]
        RE --> IW[InferenceWorker]
        
        TW --> PT[PeftTrainer v2]
        IW --> SC[ReferenceScoringCore]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class Orchestration,Routing,Workers default;
```

**Sources:**
- `tunix/experimental/orchestrator/distributed_rl_engine.py`
- `tunix/experimental/orchestrator/rl_engine_interface.py`
- `tunix/experimental/worker/remote_execution.py`

---

## 3. Core Classes and Interfaces

### 3.1. The RL Engine Interface (`AbstractRLEngine`)

`AbstractRLEngine` defines the stateless compute primitives and RPC contracts required for distributed worker meshes [tunix/experimental/orchestrator/rl_engine_interface:27-28]().

| Method | Role / Description | Sources |
| :--- | :--- | :--- |
| `dispatch_rollout_requests()` | Low-level primitive dispatching pre-formed `RolloutRequest` DTOs using prefix routing. | `[tunix/experimental/orchestrator/rl_engine_interface:30-45]()` |
| `dispatch_rollouts()` | High-level convenience method expanding prompts by `group_size` with deterministic IDs. | `[tunix/experimental/orchestrator/rl_engine_interface:47-83]()` |
| `poll_rollouts()` | Long-poll retrieval of completed trajectories from worker buffers. | `[tunix/experimental/orchestrator/rl_engine_interface:85-90]()` |
| `generate()` | Synchronous batched rollout generation over rollout workers. | `[tunix/experimental/orchestrator/rl_engine_interface:91-100]()` |
| `score()` | Evaluates completion responses under a reward model. | `[tunix/experimental/orchestrator/rl_engine_interface:101-106]()` |
| `per_token_logps()` | Computes per-token log probabilities for batched inputs. | `[tunix/experimental/orchestrator/rl_engine_interface:107-111]()` |
| `train_step()` | Executes forward/backward gradient update on trainer workers. | `[tunix/experimental/orchestrator/rl_engine_interface:113-121]()` |
| `sync_weights()` | Coordinates decentralized peer-to-peer weight synchronization. | `[tunix/experimental/orchestrator/rl_engine_interface:161-170]()` |

---

### 3.2. Distributed RL Engine (`DistributedRLEngine`)

`DistributedRLEngine` implements `AbstractRLEngine`, acting as a worker-backed compute router that dispatches asynchronous RPCs across role-specific actor pools [tunix/experimental/orchestrator/distributed_rl_engine:134-135]().

```mermaid
classDiagram
    class AbstractRLEngine {
        <<Protocol>>
        +dispatch_rollouts(...)
        +poll_rollouts(...)
        +generate(...)
        +score(...)
        +per_token_logps(...)
        +train_step(...)
        +sync_weights(...)
    }

    class DistributedRLEngine {
        -_rollout_workers: List[ActorHandle]
        -_rollout_pool: RoutingActorPool
        -_trainer_workers: Mapping[Role, ActorHandle]
        -_inference_workers: Mapping[Role, ActorHandle]
        -_policy_version: int
        +_invoke_worker(...)
        +dispatch_rollout_requests(...)
        +generate(...)
    }

    AbstractRLEngine <|.. DistributedRLEngine : implements
    DistributedRLEngine --> RoutingActorPool : manages
```

**Sources:**
- `tunix/experimental/orchestrator/distributed_rl_engine.py`
- `tunix/experimental/orchestrator/rl_engine_interface.py`

---

### 3.3. PeftTrainer v2 (`PeftTrainer`)

`PeftTrainer` provides the step-level ML core for parameter-efficient fine-tuning (e.g., LoRA/QLoRA) [tunix/experimental/train/peft_trainer_v2:39](), [tunix/experimental/train/abstract_trainer:27-31](). It inherits from `AbstractTrainer` and handles:
- **Gradient Accumulation**: Internal tracking of micro-batch losses and gradients over $N$ steps before calling `update()` [tunix/experimental/train/abstract_trainer:98-125]().
- **Compilation Caching**: JIT compilation management with `compile()` and graph caching options [tunix/experimental/train/peft_trainer_v2:135-146](), [tunix/experimental/train/abstract_trainer:83-95]().
- **Sequence Packing**: Configuration of packed token budgets (`max_seq_token_per_tpu`) and segment-aware loss masks (`max_segments_per_packed_row`) [tunix/experimental/train/peft_trainer_v2:98-106]().

```mermaid
sequenceDiagram
    participant Orch as Orchestrator / Engine
    participant TW as TrainerWorker
    participant PT as PeftTrainer

    Orch->>TW: fwd_bwd(request, **kwargs)
    TW->>PT: fwd_bwd(payload)
    Note over PT: Computes forward & backward pass<br/>Accumulates gradients locally
    PT-->>TW: returns (cached metrics)
    TW-->>Orch: Response (queued=True)

    Orch->>TW: update()
    TW->>PT: update()
    Note over PT: Applies mean gradients via optimizer<br/>Increments train step counter
    PT-->>TW: new_train_step
    TW-->>Orch: train_step int
```

**Sources:**
- `tunix/experimental/train/peft_trainer_v2.py`
- `tunix/experimental/train/abstract_trainer.py`
- `tunix/experimental/worker/trainer_worker.py`

---

## 4. Worker Implementations

### 4.1. Trainer Worker (`TrainerWorker`)
`TrainerWorker` wraps an `AbstractTrainer` instance, managing its lifecycle (`PENDING`, `INITIALIZING`, `READY`, `COMPILING`, `DRAINING`, `STOPPED`) and exposing methods for compilation, forward-backward passes, optimizer updates, and checkpointing `[tunix/experimental/worker/trainer_worker:27-52]()`.

### 4.2. Inference Worker (`InferenceWorker`)
`InferenceWorker` hosts frozen reference models and reward scoring cores (`ReferenceScoringCore`), handling host-to-device array conversions, chunked batch scoring to prevent memory spikes, and log-probability computations `[tunix/experimental/worker/inference_worker:15-68]()`. It explicitly rejects updates or non-reference role requests `[tunix/experimental/worker/inference_worker:143-150]()`.

```mermaid
graph LR
    subgraph InferenceWorker["InferenceWorker"]
        REQ[LogprobsRequest / ScoreRequest] --> CHK[batch_utils.apply_chunked]
        CHK --> COR[ReferenceScoringCore]
        COR --> RES[LogprobsResponse / ScoreResponse]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class InferenceWorker default;
```

**Sources:**
- `tunix/experimental/worker/trainer_worker.py`
- `tunix/experimental/worker/inference_worker.py`
- `tunix/experimental/common/datatypes.py`

---

## 5. gRPC Remote Execution and Transport

Remote execution is powered by `tunix/experimental/worker/remote_execution.py`, which implements a universal Actor Model over gRPC `[tunix/experimental/worker/remote_execution:15-19]()`:
- **`ExecutionRequest`**: Serializes method names, positional arguments, and keyword arguments using `cloudpickle` `[tunix/experimental/worker/remote_execution:106-131]()`.
- **`ExecutionResponse`**: Encapsulates return values or structured exception tracebacks `[tunix/experimental/worker/inference_worker:173-180]()`.
- **Channel Options**: Enforces large message size caps (`_MAX_MESSAGE_BYTES = 128 MiB`) and keepalive probes to handle heavy multi-megabyte training and trajectory payloads `[tunix/experimental/worker/remote_execution:80-95]`.

> **Security Note**: Because `cloudpickle.loads()` executes arbitrary code during unpickling, remote execution servers must only be exposed across trusted internal networks or secured via mTLS / ALTS channels `[tunix/experimental/worker/remote_execution:21-30]()`.

**Sources:**
- `tunix/experimental/worker/remote_execution.py`
- `tests/experimental/worker/remote_execution_test.py`

---

# Page: Rollout Adapters, Managers, and Collectors

# Rollout Adapters, Managers, and Collectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/experimental/rollout/collector_test.py](tests/experimental/rollout/collector_test.py)
- [tests/experimental/rollout/inprocess_vllm_sampler_adapter_test.py](tests/experimental/rollout/inprocess_vllm_sampler_adapter_test.py)
- [tests/experimental/rollout/manager_test.py](tests/experimental/rollout/manager_test.py)
- [tests/experimental/rollout/rollout_test.py](tests/experimental/rollout/rollout_test.py)
- [tests/experimental/rollout/sampler_test.py](tests/experimental/rollout/sampler_test.py)
- [tests/experimental/rollout/vanilla_sampler_adapter_test.py](tests/experimental/rollout/vanilla_sampler_adapter_test.py)
- [tests/experimental/train/peft_trainer_v2_weight_sync_test.py](tests/experimental/train/peft_trainer_v2_weight_sync_test.py)
- [tests/experimental/weight_sync/raiden_integration_test.py](tests/experimental/weight_sync/raiden_integration_test.py)
- [tests/experimental/weight_sync/raiden_weight_sync_delegate_test.py](tests/experimental/weight_sync/raiden_weight_sync_delegate_test.py)
- [tests/experimental/worker/abstract_worker_test.py](tests/experimental/worker/abstract_worker_test.py)
- [tests/experimental/worker/rollout_worker_test.py](tests/experimental/worker/rollout_worker_test.py)
- [tests/experimental/worker/rollout_worker_weight_sync_test.py](tests/experimental/worker/rollout_worker_weight_sync_test.py)
- [tunix/experimental/examples/common/models.py](tunix/experimental/examples/common/models.py)
- [tunix/experimental/examples/common/run_inference_node.py](tunix/experimental/examples/common/run_inference_node.py)
- [tunix/experimental/examples/common/run_rollout_node.py](tunix/experimental/examples/common/run_rollout_node.py)
- [tunix/experimental/rollout/__init__.py](tunix/experimental/rollout/__init__.py)
- [tunix/experimental/rollout/collector.py](tunix/experimental/rollout/collector.py)
- [tunix/experimental/rollout/inprocess_vllm_sampler_adapter.py](tunix/experimental/rollout/inprocess_vllm_sampler_adapter.py)
- [tunix/experimental/rollout/manager.py](tunix/experimental/rollout/manager.py)
- [tunix/experimental/rollout/sampler.py](tunix/experimental/rollout/sampler.py)
- [tunix/experimental/rollout/vanilla_sampler_adapter.py](tunix/experimental/rollout/vanilla_sampler_adapter.py)
- [tunix/experimental/weight_sync/raiden_weight_sync_delegate.py](tunix/experimental/weight_sync/raiden_weight_sync_delegate.py)

</details>



This page documents the experimental rollout subsystem within `tunix`, covering the sampler protocol definitions, specific sampler adapters (Vanilla JAX, vLLM, and in-process vLLM), trajectory collection engines, rollout managers, and node entrypoints designed for disaggregated reinforcement learning (RL) workflows.

---

### Purpose and Scope

The experimental rollout package provides the infrastructure required to generate multi-turn trajectories, execute agent environments concurrently, interface with heterogeneous inference backends (JAX native vs. vLLM), and manage weight synchronization between the training cluster and rollout workers.

Sources: `tunix/experimental/rollout/sampler.py:15-25](), [tunix/experimental/rollout/manager.py:15-39]()`

---

### 1. Sampler Protocol and Unified Abstraction

The rollout subsystem defines an engine-neutral protocol (`Sampler`) and request/response structures in `tunix/experimental/rollout/sampler.py`. This decouples the RL training loop and trajectory collector from specific inference runtimes.

*   `SamplingParams`: Encapsulates engine-neutral parameters such as `max_tokens`, `temperature`, `top_p`, `top_k`, `seed`, `return_logprobs`, `return_logits`, `return_routed_experts`, and `beam_size` [`tunix/experimental/rollout/sampler.py:27-57]()].
*   `SamplingRequest`: Wraps prompt sources (strings, token arrays, or chat dictionaries) along with `SamplingParams` [`tunix/experimental/rollout/sampler.py:60-71]()].
*   `SamplingResponse`: Contains detokenized text, unpadded `token_ids`, `prompt_token_ids`, optional per-token `logprobs`, `finish_reason`, and MoE `routed_experts` [`tunix/experimental/rollout/sampler.py:73-114]()].
*   `WeightSyncRequest`: Carries controller IDs, target `policy_version`, and weight payloads or metadata for synchronization [`tunix/experimental/rollout/sampler.py:117-135]()].
*   `Sampler`: A `runtime_checkable` Protocol defining asynchronous lifecycle methods (`start`, `stop`, `pause`, `resume`, `get_mesh`, `sample`) and weight synchronization hooks [`tunix/experimental/rollout/sampler.py:145-192]()].

```mermaid
Title: "Rollout Architecture and Data Flow"
graph TD
  RM["manager.RolloutManager"] --> TCE["collector.TrajectoryCollectorEngine"]
  TCE --> SP["sampler.SamplingRequest"]
  SP --> SA["sampler.Sampler"]
  SA --> VSA["vanilla_sampler_adapter.VanillaSamplerAdapter"]
  SA --> IVSA["inprocess_vllm_sampler_adapter.InprocessVllmSamplerAdapter"]
  VSA --> GS["generate_sampler_lib.Sampler"]
  IVSA --> VS["generate_vllm_lib.VllmSampler"]
```

Sources: `tunix/experimental/rollout/sampler.py:27-192]()`

---

### 2. Sampler Adapters: Vanilla, vLLM, and In-Process vLLM

Tunix implements concrete adapters conforming to the `Sampler` protocol to bridge different execution backends:

#### Vanilla Sampler Adapter
`VanillaSamplerAdapter` wraps the native JAX sampler (`tunix.generate.sampler.Sampler`) [`tunix/experimental/rollout/vanilla_sampler_adapter.py:31-47]()]. It supports two weight synchronization modes:
1.  **Raiden Mode (`WEIGHT_SYNC_MODE == RAIDEN`)**: Delegates decentralized P2P weight synchronization to `RaidenWeightSyncDelegate`, binding memory buffers using `self.sampler.transformer_state` [`tunix/experimental/rollout/vanilla_sampler_adapter.py:37-43]()].
2.  **Fallback Direct Mode (`WEIGHT_SYNC_MODE == FALLBACK`)**: Directly updates the underlying JAX sampler parameters when weight payloads arrive [`tunix/experimental/rollout/vanilla_sampler_adapter.py:44-46]()].

#### In-Process vLLM Sampler Adapter
`InprocessVllmSamplerAdapter` wraps `tunix.generate.vllm_sampler.VllmSampler` for in-process execution while maintaining compatibility with the `Sampler` protocol and `RaidenWeightSyncDelegate` [`tunix/experimental/rollout/inprocess_vllm_sampler_adapter.py:36-97]()]. It handles chat template application, prompt token unpadding, and asynchronous lifecycle controls (`start`, `stop`, `pause`, `resume`) [`tunix/experimental/rollout/inprocess_vllm_sampler_adapter.py:115-184]()].

Sources: `tunix/experimental/rollout/vanilla_sampler_adapter.py:31-133](), [tunix/experimental/rollout/inprocess_vllm_sampler_adapter.py:36-114]()`

---

### 3. Trajectory Collector Engine

The `TrajectoryCollectorEngine` class in `tunix/experimental/rollout/collector.py` wraps multi-turn agentic rollout execution, handling communication between the agent, environment, and sampler backend [`tunix/experimental/rollout/collector.py:59-115]()].

*   **Deterministic Vanilla Seeding**: `generate_vanilla_rollout_seed` generates reproducible non-negative 31-bit integer seeds using CRC32 hashing of the prompt ID combined with the group index:
    $$\text{seed} = (\text{crc32}(\text{prompt\_id}) \ \& \ 0x7FFFFFFF + \text{group\_index}) \ \& \ 0x7FFFFFFF$$
    [`tunix/experimental/rollout/collector.py:30-47]()].
*   **Prompt Formatting**: `_build_prompt` checks for chat parsers and converts multi-turn message dictionaries into prompt strings [`tunix/experimental/rollout/collector.py:50-56]()].
*   **Episode Execution**: `run_episode` executes inference calls via an asynchronous callback (`model_call`), handles timeouts, collects token ids and logprobs, and produces standardized `Trajectory` objects [`tunix/experimental/rollout/collector.py:114-180]()].

Sources: `tunix/experimental/rollout/collector.py:30-180]()`

---

### 4. Rollout Manager and Concurrency Control

`RolloutManager` controls concurrency, manages active trajectory collector tasks, handles out-of-order completion streaming, and orchestrates weight synchronization migrations [`tunix/experimental/rollout/manager.py:34-40]()].

*   **Sampler Initialization**: Automatically instantiates `VanillaSamplerAdapter`, `VllmSamplerAdapter`, or `InprocessVllmSamplerAdapter` based on rollout configuration and weight synchronization settings [`tunix/experimental/rollout/manager.py:66-116]()].
*   **Admission Control & Traffic Gate**: Integrates with `TrafficController` to pause prompt admission during weight synchronization phases [`tunix/experimental/rollout/manager.py:142-156]()].
*   **Lifecycle Hooks**: Coordinates pre-weight sync draining, binding, and post-weight sync resume operations across worker slices [`tests/experimental/rollout/manager_test.py:166-205]()].

```mermaid
Title: "Weight Synchronization and Admission Control Workflow"
graph TD
  RM_Pre["RolloutManager.pre_weight_sync"] --> TC["traffic_controller.TrafficController"]
  TC -->|Close Admission| Closed["AdmissionClosedError"]
  RM_Bind["RolloutManager.bind_weight_sync"] --> RS["RaidenWeightSyncDelegate"]
  RS --> WS["VanillaSamplerAdapter.weight_sync"]
```

Sources: `tunix/experimental/rollout/manager.py:34-146](), [tests/experimental/rollout/manager_test.py:166-205]()`

---

### 5. Node Entrypoints and Distributed Deployment

Distributed RL workloads use shared worker process runners such as `tunix/experimental/examples/common/run_rollout_node.py` to launch rollout nodes [tunix/experimental/examples/common/run_rollout_node.py:15-33]()].

*   **Argument Parsing**: Configures ports, worker IDs, model directories, tokenizer paths, FSDP/TP mesh dimensions, LoRA settings, sampler backends (`vllm`, `inprocess_vllm`, `vanilla`), and weight sync modes [`tunix/experimental/examples/common/run_rollout_node.py:73-165]()].
*   **Environment and Agent Setup**: Dynamically loads registered environment and agent modules (e.g., GSM8K math reasoning environments) and sets up chat template parsers (`QwenChatTemplateParser`, `LlamaChatTemplateParser`, `GemmaChatTemplateParser`) [`tunix/experimental/examples/common/run_rollout_node.py:43-70]()].

Sources: `tunix/experimental/examples/common/run_rollout_node.py:15-194]()`

---

# Page: Weight Synchronization (Raiden)

# Weight Synchronization (Raiden)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/experimental/rollout/vllm_sampler_adapter_test.py](tests/experimental/rollout/vllm_sampler_adapter_test.py)
- [tests/experimental/weight_sync/raiden_handler_test.py](tests/experimental/weight_sync/raiden_handler_test.py)
- [tests/experimental/weight_sync/raiden_preload_test.py](tests/experimental/weight_sync/raiden_preload_test.py)
- [tests/experimental/weight_sync/raiden_synchronizer_test.py](tests/experimental/weight_sync/raiden_synchronizer_test.py)
- [tests/experimental/weight_sync/weight_sync_coordinator_test.py](tests/experimental/weight_sync/weight_sync_coordinator_test.py)
- [tests/experimental/weight_sync/weight_sync_test.py](tests/experimental/weight_sync/weight_sync_test.py)
- [tunix/experimental/distributed/runtime/main.py](tunix/experimental/distributed/runtime/main.py)
- [tunix/experimental/rollout/vllm_sampler_adapter.py](tunix/experimental/rollout/vllm_sampler_adapter.py)
- [tunix/experimental/weight_sync/raiden_handler.py](tunix/experimental/weight_sync/raiden_handler.py)
- [tunix/experimental/weight_sync/raiden_preload.py](tunix/experimental/weight_sync/raiden_preload.py)
- [tunix/experimental/weight_sync/raiden_synchronizer.py](tunix/experimental/weight_sync/raiden_synchronizer.py)
- [tunix/experimental/weight_sync/weight_sync.py](tunix/experimental/weight_sync/weight_sync.py)
- [tunix/experimental/weight_sync/weight_sync_coordinator.py](tunix/experimental/weight_sync/weight_sync_coordinator.py)

</details>



## Purpose and Scope
The `weight_sync` subsystem provides high-performance, out-of-band weight synchronization between distributed training workers (trainers) and inference rollout workers (samplers/vLLM engines) in Tunix's experimental distributed orchestrator stack. Its primary purpose is to push updated model weights from the trainer to rollout workers without passing any weight bytes through the orchestrator control plane. This page documents the core transport-neutral contracts, the TPU Raiden transport implementation, the coordinator round state machine, the rollout adapter destination interface, and the native module preload mechanisms.

Sources: `tunix/experimental/weight_sync/weight_sync.py:15-24`()

---

## 1. Transport-Neutral Contracts (`weight.py`)
The subsystem separates transport-agnostic abstractions from hardware-specific implementations (such as TPU Raiden). Workers, coordinators, and results communicate exclusively via transport-neutral dataclasses defined in `weight_sync.py`.

### Key Data Structures
*   `WeightSyncMode`: An enum defining synchronization modes (`NONE`, `FALLBACK`, `RAIDEN`) [tunix/experimental/weight_sync/weight_sync.py:34-40]().
*   `WorkUnitId`: Transport-neutral identity for a data work unit (`job_name`, `job_replica_id`, `data_name`, `data_replica_idx`) [tunix/experimental/weight_sync/weight_sync.py:42-56]().
*   `TensorMetadata`: Describes a single weight tensor, including `name`, `shape`, `mesh_shape`, `layout`, `item_size`, `layer_idx`, and `sharding_spec` (JAX PartitionSpec subset) [tunix/experimental/weight_sync/weight_sync.py:65-94]().
*   `WorkUnitMetadata`: Wire-safe metadata describing source or destination work units, containing network shard endpoints (`shards`), control plane RPC addresses, and multi-variable manifests (`variables`) [tunix/experimental/weight_sync/weight_sync.py:141-171]().

```mermaid
graph TD
    subgraph "weight_sync.py"
    A["WeightSyncMode"] --> B["WorkUnitId"]
    B --> C["TensorMetadata"]
    C --> D["WorkUnitMetadata"]
    end
```
*Sources: `tunix/experimental/weight_sync/weight_sync.py:34-171`()*

---

## 2. Raiden Synchronizer (`raiden_synchronizer.py`)
The `RaidenSynchronizer` binds local host weights to the Raiden transport layer and exports metadata for synchronization rounds [tunix/experimental/weight_sync/raiden_synchronizer.py:15-15]().

### Implementation Details
*   **Weight Flattening**: `flatten_weights(state)` extracts all array leaves from JAX pytrees in stable tree order along with their keystrings [tunix/experimental/weight_sync/raiden_synchronizer.py:127-135]().
*   **Bindable Census**: `_filter_bindable()` filters out unbindable leaves (e.g., RNG keys, scalar arrays, non-floating or non-TPU/CPU devices) to prevent native segmentation faults [tunix/experimental/weight_sync/raiden_synchronizer.py:138-190]().
*   **FFI Compatibility**: `_ensure_ffi_compute_on_compat()` bridges TPU-sync wheels calling newer `compute_on` decorator APIs [tunix/experimental/weight_sync/raiden_synchronizer.py:64-96]().

```mermaid
graph TD
    A["PyTreeState"] --> B["flatten_weights"]
    B --> C["_filter_bindable"]
    C --> D["RaidenSynchronizer"]
    D --> E["tpu_sync.api.jax.weight_synchronizer"]
```
*Sources: `tunix/experimental/weight_sync/raiden_synchronizer.py:64-190`()*

---

## 3. Handler and Transport (`raiden_handler.py`)
`RaidenHandler` acts as the orchestrator-facing facade for the TPU Raiden weight transport [tunix/experimental/weight_sync/raiden_handler.py:15-31]().

### Classes and Options
*   `RaidenTransferOptions`: Dataclass specifying Raiden planner configuration knobs such as `parallelism`, `expected_block_count`, `skip_d2h`, `skip_tiling`, and `group_size` [tunix/experimental/weight_sync/raiden_handler.py:49-77]().
*   `make_host_staged_transfer_options()`: Generates optimized transfer options for host-staged (CPU) weight sources by supplying an explicit all-False `skip_tiling` map [tunix/experimental/weight_sync/raiden_handler.py:79-105]().
*   `_RaidenTransport`: Private container managing the `RaidenController`, `RaidenControllerServer`, and worker registration [tunix/experimental/weight_sync/raiden_handler.py:108-166]().

Sources: `tunix/experimental/weight_sync/raiden_handler.py:15-166`()

---

## 4. Coordinator and Round Lifecycle (`weight_sync_coordinator.py`)
The coordinator manages synchronization rounds across the orchestrator worker registry. It looks up workers by role, collects work-unit metadata, and drives the multi-phase synchronization protocol [tunix/experimental/weight_sync/weight_sync_coordinator.py:15-24]().

### Synchronization Round Sequence
1.  **Bind**: Destinations call `bind_weight_sync()` to initialize synchronizers idempotently.
2.  **Metadata Collection**: Destinations query `get_weight_sync_metadata()`.
3.  **Source Prepare**: Sources run `prepare_weight_sync()` (rebinds arrays, triggers FFI D2H if needed, and returns metadata).
4.  **Destination Preparation**: Destinations run `pre_weight_sync()` to stop admission, drain, and free prefix/KV cache.
5.  **Transfer**: The handler transfers weights directly from source shards to destination staging buffers.
6.  **Materialization**: Destinations execute `weight_sync()` to load weights into the staging copy.
7.  **Publish**: Destinations execute `post_weight_sync()` to atomically promote staging weights to serving weights, rebuild KV caches, and resume admission.
8.  **Release**: Sources clean up via `release_weight_sync()`.

```mermaid
sequenceDiagram
    participant C as Coordinator
    participant S as TrainerSource
    participant D as RolloutDestination
    
    D->>D: bind_weight_sync()
    D->>C: get_weight_sync_metadata()
    S->>S: prepare_weight_sync()
    C->>D: pre_weight_sync()
    Note over S,D: Handler Transfer (Out-of-band P2P)
    C->>D: weight_sync() (Staging)
    C->>D: post_weight_sync() (Atomic Publish)
    C->>S: release_weight_sync()
```
*Sources: `tunix/experimental/weight_sync/weight_sync_coordinator.py:25-48`()*

### Failure Handling & Rollback
If a failure occurs prior to `weight_sync()`, destinations execute `abort_weight_sync()` to discard staging buffers, restore serving weights, and rebuild the KV cache [tunix/experimental/weight_sync/weight_sync_coordinator.py:49-51](). Round states include `ABORTED`, `PARTIALLY_COMMITTED`, `FAILED_NEEDS_RESTART`, and `UNKNOWN_TRANSFER_STATE` [tunix/experimental/weight_sync/weight_sync_coordinator.py:66-80]().

Sources: `tunix/experimental/weight_sync/weight_sync_coordinator.py:25-85`()

---

## 5. Rollout Integration and Delegate Mechanisms (`vllm_sampler_adapter.py`)
Rollout samplers integrate with the weight synchronization subsystem by implementing the `WeightSyncDestination` protocol [tunix/experimental/rollout/vllm_sampler_adapter.py:87-88]().

### `VllmSamplerAdapter` Protocol
The adapter wraps `tpu_inference.rl.RLVllmSampler` and verifies that the underlying sampler exposes required Raiden hook methods (`bind_raiden_sync`, `get_raiden_metadata`, `pre_weight_sync`, `raiden_h2d`, `post_weight_sync`) upon initialization [tunix/experimental/rollout/vllm_sampler_adapter.py:49-88]().

```mermaid
graph TD
    subgraph "Code Entity Space: Rollout & Weight Sync Integration"
    A["WeightSyncCoordinator"] -->|Calls RPC| B["VllmSamplerAdapter"]
    B -->|Delegates to| C["RLVllmSampler"]
    C -->|Drives| D["RaidenSynchronizer"]
    end
```
*Sources: `tunix/experimental/rollout/vllm_sampler_adapter.py:49-170`()*

---

## 6. Preload Subsystem (`raiden_preload.py`)
The preload module ensures that native C++ Raiden extensions and TPU-sync framework modules are safely loaded across worker nodes before execution [tunix/experimental/weight_sync/raiden_preload.py:1-47]().

*   `import_raiden()`: Iterates through `RAIDEN_MODULES` (`_weight_synchronizer`, etc.) under `tpu_sync.frameworks.jax` and imports them, suppressing `ImportError` exceptions on nodes where the hardware-specific wheel is not installed [tunix/experimental/weight_sync/raiden_preload.py:23-41]().

Sources: `tunix/experimental/weight_sync/raiden_preload.py:1-47`()

---

# Page: Trajectory Storage and Queues

# Trajectory Storage and Queues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/experimental/common/lineage_test.py](tests/experimental/common/lineage_test.py)
- [tests/experimental/trajectory/action_converter_test.py](tests/experimental/trajectory/action_converter_test.py)
- [tests/experimental/trajectory/async_writer_test.py](tests/experimental/trajectory/async_writer_test.py)
- [tests/experimental/trajectory/converter_test.py](tests/experimental/trajectory/converter_test.py)
- [tests/experimental/trajectory/file_store_test.py](tests/experimental/trajectory/file_store_test.py)
- [tests/experimental/trajectory/in_memory_store_test.py](tests/experimental/trajectory/in_memory_store_test.py)
- [tests/experimental/trajectory/trajectory_test.py](tests/experimental/trajectory/trajectory_test.py)
- [tunix/experimental/common/lineage.py](tunix/experimental/common/lineage.py)
- [tunix/experimental/trajectory/action_converter.py](tunix/experimental/trajectory/action_converter.py)
- [tunix/experimental/trajectory/async_writer.py](tunix/experimental/trajectory/async_writer.py)
- [tunix/experimental/trajectory/converter.py](tunix/experimental/trajectory/converter.py)
- [tunix/experimental/trajectory/file_store.py](tunix/experimental/trajectory/file_store.py)
- [tunix/experimental/trajectory/in_memory_store.py](tunix/experimental/trajectory/in_memory_store.py)
- [tunix/experimental/trajectory/store.py](tunix/experimental/trajectory/store.py)
- [tunix/experimental/trajectory/store_testing.py](tunix/experimental/trajectory/store_testing.py)
- [tunix/experimental/trajectory/testdata/sample_atif_v1_7.json](tunix/experimental/trajectory/testdata/sample_atif_v1_7.json)
- [tunix/experimental/trajectory/trajectory.py](tunix/experimental/trajectory/trajectory.py)
- [tunix/experimental/trajectory/trajectory_testing.py](tunix/experimental/trajectory/trajectory_testing.py)

</details>



## Purpose and Scope

This page documents the trajectory storage, datatype definitions, format converters, in-memory and file-backed storage backends, asynchronous writing mechanisms, and lineage tracking infrastructure used within Tunix's experimental distributed RL orchestration stack. These components manage the lifecycle, persistence, provenance, and format translation of multi-step trajectories generated during rollout and agentic RL workflows.

---

## 1. Trajectory Datatypes and ATIF Standard

Tunix represents multi-step agent interactions using the Agent Trajectory Interchange Format (ATIF) specification. The datatype definitions are structured around Pydantic base models that enforce strict validation rules for steps, turns, tool calls, and execution metrics [tunix/experimental/trajectory/trajectory.py:1]().

### Core Datatypes and Schemas

- `Source`: An enumeration (`SYSTEM`, `USER`, `AGENT`) defining the origin of a message in a step [tunix/experimental/trajectory/trajectory.py:23-29]().
- `Metrics`: Operational metrics for LLM calls, tracking `prompt_tokens`, `completion_tokens`, `cached_tokens`, `cost_usd`, `prompt_token_ids`, `completion_token_ids`, and `logprobs` [tunix/experimental/trajectory/trajectory.py:146-181]().
- `Observation`: Container for environment feedback containing a list of `ObservationResult` objects [tunix/experimental/trajectory/trajectory.py:116-144]().
- `SubagentTrajectoryRef`: Reference pointer for delegated subagent trajectories (`trajectory_id`, `session_id`, `trajectory_path`) [tunix/experimental/trajectory/trajectory.py:86-114]().
- `Trajectory`: Top-level container representing a complete interaction session conforming to ATIF-v1.7 schema standards.
- `TunixTrajectory`: Specialized subclass supporting Tunix-specific metadata (`TunixTrajectoryMetadata`) and structured step histories.
- `TunixAgentStep` & `TunixEnvStep`: Extended step datatypes carrying assistant tokens, masks, policy versions, Monte Carlo returns (`mc_return`), and raw action dictionaries.

```mermaid
graph TD
    A["TrajectoryMetadata"] --> B["TunixTrajectoryMetadata"]
    C["Step"] --> D["TunixAgentStep"]
    C --> E["TunixEnvStep"]
    F["TunixTrajectory"] --> G["TrajectoryMetadata"]
    F --> H["Step"]
    D --> I["Metrics"]
    D --> J["ToolCall"]
    E --> K["Observation"]

    classDef default stroke:#333,fill:#fff;
```
*Diagram 1: ATIF and Tunix Trajectory Datatype Hierarchy.*

Sources: `tunix/experimental/trajectory/trajectory.py:1-220`

---

## 2. Converters (Tunix Steps to ATIF)

The converter subsystem translates internal Tunix RL step objects (`agent_types.Step`) into standardized ATIF trajectory steps (`TunixAgentStep` and `TunixEnvStep`) [tunix/experimental/trajectory/converter.py:15-21]().

### Key Translation Functions

- `create_task_step`: Translates initial prompt strings or prompt dictionaries into a `TunixEnvStep` with `step_id=0` and `source=USER` [tunix/experimental/trajectory/converter.py:73-105]().
- `create_agent_step`: Converts an agent inference step into a `TunixAgentStep`. It maps 0-based interaction turn indices (`tunix_step_id`) to converted ATIF step IDs using the formula `converted_step_id = 2 * tunix_step_id + 1` [tunix/experimental/trajectory/converter.py:108-170]().
- `create_env_step`: Converts an environment step into a `TunixEnvStep`, mapping 0-based turn indices via `converted_step_id = 2 * tunix_step_id + 2` [tunix/experimental/trajectory/converter.py:173-206]().
- `_extract_metrics`: Helper that validates sequence length alignment between `assistant_tokens` and `logprobs`, constructing a `Metrics` instance [tunix/experimental/trajectory/converter.py:25-60]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Domain Workflow Space"]
        T["Raw RL Step / Task Prompt"] --> C["Converter Function"]
    end

    subgraph CodeEntitySpace["tunix.experimental.trajectory.converter"]
        C -->|Prompt Input| CAS["create_task_step"]
        C -->|Agent Response| CAR["create_agent_step"]
        C -->|Environment Feedback| CES["create_env_step"]
        CAR --> EM["_extract_metrics"]
        CAR --> AC["action_converter.extract_tool_calls"]
    end

    CAS --> TS["TunixEnvStep (step_id=0)"]
    CAR --> TAS["TunixAgentStep (step_id=2n+1)"]
    CES --> TES["TunixEnvStep (step_id=2n+2)"]

    classDef default stroke:#333,fill:#fff;
```
*Diagram 2: Converter subsystem translation flow bridging domain inputs to ATIF step entities.*

Sources: `tunix/experimental/trajectory/converter.py:1-207`, `tunix/experimental/trajectory/action_converter.py`

---

## 3. Storage Protocols and Store Implementations

Tunix decouples storage consumers from physical backends using abstract structural protocols (`TrajectoryReader` and `TrajectoryWriter`) [tunix/experimental/trajectory/store.py:33-127]().

### Protocols and Exceptions

- `TrajectoryReader`: Protocol defining read-only operations `get_trajectories_metadata(trajectory_ids)` and `get_trajectories(trajectory_ids)` [tunix/experimental/trajectory/store.py:33-70]().
- `TrajectoryWriter`: Protocol defining persistence operations `add_step(step, metadata)`, `update_metadata(metadata)`, `flush()`, and `close()` [tunix/experimental/trajectory/store.py:73-127]().
- `TrajectoryNotFoundError` / `TrajectoryMetadataNotFoundError`: Custom `KeyError` subclasses raised when requested IDs cannot be located [tunix/experimental/trajectory/store.py:12-26]().

### Backend Implementations

- `InMemoryTrajectoryStore`: A thread-safe, in-memory implementation storing metadata and step lists in Python dictionaries, providing deep-copy isolation on reads and writes [tunix/experimental/trajectory/in_memory_store.py:26-155]().
- `FileTrajectoryStore`: A file-backed implementation managing hierarchical directory layouts (`<root_dir>/[<run_id>/]/traj_<trajectory_id>/`) containing `metadata.json` and numbered step files (`step_000001.json`) [tunix/experimental/trajectory/file_store.py:53-154]().
- `AsyncFileWriter`: Handles background asynchronous disk I/O, error suppression for rollout resilience, and flush barriers for `FileTrajectoryStore` [tunix/experimental/trajectory/file_store.py:53-93]().

```mermaid
graph TD
    subgraph CodeEntitySpace["tunix.experimental.trajectory.store"]
        TR["TrajectoryReader"] --> IMT1["InMemoryTrajectoryStore"]
        TR --> FTS1["FileTrajectoryStore"]
        TW["TrajectoryWriter"] --> IMT2["InMemoryTrajectoryStore"]
        TW --> FTS2["FileTrajectoryStore"]
    end

    subgraph Backends["Storage Execution Backends"]
        IMT1 --> MD["In-Memory Dicts"]
        IMT2 --> MD
        FTS1 --> AFW["AsyncFileWriter"]
        FTS2 --> AFW
        AFW --> Disk["Local Filesystem / GCS (etils.epath)"]
    end

    classDef default stroke:#333,fill:#fff;
```
*Diagram 3: Trajectory Storage Architecture and Protocol Mapping.*

Sources: `tunix/experimental/trajectory/store.py:1-128`, `tunix/experimental/trajectory/in_memory_store.py:1-156`, `tunix/experimental/trajectory/file_store.py:1-102`

---

## 4. Provenance and Lineage Tracking

Distributed RL workflows track artifact derivation and execution provenance using the lineage tracking subsystem defined in `lineage.py` [tunix/experimental/common/lineage.py:15-20]().

### Core Components

- `LineageEvent`: Records telemetry for operations on tracked entities, storing `component`, `operation`, `timestamp_s`, and arbitrary `attributes` [tunix/experimental/common/lineage.py:28-46]().
- `LineageContext`: Represents a provenance tree node containing a semantic `tracking_id`, a list of `parent_tracking_ids` (causal DAG edges), and a chronological list of `LineageEvent` records [tunix/experimental/common/lineage.py:49-64]().
- `add_event`: Appends execution events (e.g., component `worker.rollout`, operation `generate`) to the lineage context [tunix/experimental/common/lineage.py:65-87]().
- `merge`: Class method used by batch assemblers to merge multiple upstream trajectory contexts into a single child batch context while deduplicating parent tracking IDs [tunix/experimental/common/lineage.py:89-124]().

```mermaid
graph TD
    subgraph CodeEntitySpace["tunix.experimental.common.lineage"]
        LC["LineageContext"] --> LE["LineageEvent"]
        LC -->|merge Method| MCTX["Merged Child LineageContext"]
    end

    subgraph ProvenanceGraph["Causal DAG Representation"]
        P1["Parent Tracking ID 1"] --> LC
        P2["Parent Tracking ID 2"] --> LC
        LC -->|add_event| E1["LineageEvent (component: worker.rollout)"]
        LC -->|add_event| E2["LineageEvent (component: worker.trainer)"]
    end

    classDef default stroke:#333,fill:#fff;
```
*Diagram 4: Provenance tracking DAG and LineageContext relationships.*

Sources: `tunix/experimental/common/lineage.py:1-124`

---

# Page: Distributed Runtime and Deployment

# Distributed Runtime and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/experimental/distributed/deployment/yaml_generator_test.py](tests/experimental/distributed/deployment/yaml_generator_test.py)
- [tests/experimental/distributed/runtime/context_test.py](tests/experimental/distributed/runtime/context_test.py)
- [tests/experimental/distributed/runtime/contexts/k8s_context_test.py](tests/experimental/distributed/runtime/contexts/k8s_context_test.py)
- [tests/experimental/distributed/runtime/contexts/local_context_test.py](tests/experimental/distributed/runtime/contexts/local_context_test.py)
- [tests/experimental/distributed/runtime/discovery/discovery_test.py](tests/experimental/distributed/runtime/discovery/discovery_test.py)
- [tests/experimental/distributed/runtime/executors/executor_test.py](tests/experimental/distributed/runtime/executors/executor_test.py)
- [tests/experimental/distributed/runtime/main_test.py](tests/experimental/distributed/runtime/main_test.py)
- [tests/experimental/examples/common/run_trainer_node_test.py](tests/experimental/examples/common/run_trainer_node_test.py)
- [tunix/experimental/distributed/deployment/yaml_generator.py](tunix/experimental/distributed/deployment/yaml_generator.py)
- [tunix/experimental/distributed/deployment/yamls/jobset.mcjax.yaml](tunix/experimental/distributed/deployment/yamls/jobset.mcjax.yaml)
- [tunix/experimental/distributed/deployment/yamls/jobset.pathways.yaml](tunix/experimental/distributed/deployment/yamls/jobset.pathways.yaml)
- [tunix/experimental/distributed/deployment/yamls/leaderworkerset.mcjax.ray.yaml](tunix/experimental/distributed/deployment/yamls/leaderworkerset.mcjax.ray.yaml)
- [tunix/experimental/distributed/examples/README.md](tunix/experimental/distributed/examples/README.md)
- [tunix/experimental/distributed/examples/basics/basic.py](tunix/experimental/distributed/examples/basics/basic.py)
- [tunix/experimental/distributed/examples/basics/door.py](tunix/experimental/distributed/examples/basics/door.py)
- [tunix/experimental/distributed/examples/basics/flag.py](tunix/experimental/distributed/examples/basics/flag.py)
- [tunix/experimental/distributed/examples/basics/knocker.py](tunix/experimental/distributed/examples/basics/knocker.py)
- [tunix/experimental/distributed/examples/basics/tpu.py](tunix/experimental/distributed/examples/basics/tpu.py)
- [tunix/experimental/distributed/examples/rl/launcher.sh](tunix/experimental/distributed/examples/rl/launcher.sh)
- [tunix/experimental/distributed/examples/rl/orchestrator.py](tunix/experimental/distributed/examples/rl/orchestrator.py)
- [tunix/experimental/distributed/examples/rl/rollout.py](tunix/experimental/distributed/examples/rl/rollout.py)
- [tunix/experimental/distributed/examples/rl/service.proto](tunix/experimental/distributed/examples/rl/service.proto)
- [tunix/experimental/distributed/examples/rl/trainer.py](tunix/experimental/distributed/examples/rl/trainer.py)
- [tunix/experimental/distributed/examples/vllm_rollout/orchestrator.py](tunix/experimental/distributed/examples/vllm_rollout/orchestrator.py)
- [tunix/experimental/distributed/examples/vllm_rollout/rollout.py](tunix/experimental/distributed/examples/vllm_rollout/rollout.py)
- [tunix/experimental/distributed/runtime/contexts/k8s_context.py](tunix/experimental/distributed/runtime/contexts/k8s_context.py)
- [tunix/experimental/distributed/runtime/discovery/discovery.py](tunix/experimental/distributed/runtime/discovery/discovery.py)
- [tunix/experimental/examples/common/run_trainer_node.py](tunix/experimental/examples/common/run_trainer_node.py)
- [tunix/experimental/examples/math_gsm8k_dist/k8s_launcher.sh](tunix/experimental/examples/math_gsm8k_dist/k8s_launcher.sh)
- [tunix/experimental/examples/math_gsm8k_dist/launcher.sh](tunix/experimental/examples/math_gsm8k_dist/launcher.sh)
- [tunix/utils/maxtext_utils.py](tunix/utils/maxtext_utils.py)

</details>



## Purpose and Scope

This document details the distributed runtime and deployment stack of Tunix (`tunix.experimental.distributed`), which provides a platform-agnostic execution framework enabling Python worker processes to run locally or across distributed Kubernetes (`Kubernetes/GKE`) pods without modifying application logic. It covers runtime contexts, gRPC peer discovery, process executors, Kubernetes YAML generation (`JobSet`, `Pathways`, `MCJAX`), launcher scripts, and runtime execution patterns [tunix/experimental/distributed/examples/README.md:1-5]().

---

## 1. Runtime Architecture and Abstractions

The Tunix distributed runtime abstracts platform-specific initialization and process management into pluggable components. Workers discover peers dynamically via a built-in gRPC discovery service [tunix/experimental/distributed/examples/README.md:1-5]().

### Diagram: Distributed Runtime & Code Mapping
```mermaid
graph TD
    sub5["Natural Language Space"] --> |Maps To| sub6["Code Entity Space"]
    
    sub5_1["Platform-Agnostic Process Main"] --> sub6_1["tunix.experimental.distributed.runtime.main"]
    sub5_2["Process Context (Jax, Discovery, IPC)"] --> sub6_2["tunix.experimental.distributed.runtime.context.ProcessContext"]
    sub5_3["Kubernetes Discovery & Host FQDN"] --> sub6_3["tunix.experimental.distributed.runtime.contexts.k8s_context.K8sDiscoveryContext"]
    sub5_4["gRPC Peer Discovery Service"] --> sub6_4["tunix.experimental.distributed.runtime.discovery.discovery.DiscoveryServer"]

    sub6_1 --> sub6_2
    sub6_2 --> sub6_3
    sub6_3 --> sub6_4
```
*Sources: [tunix/experimental/distributed/examples/README.md:1-60](), [tunix/experimental/distributed/runtime/contexts/k8s_context.py:78-155](), [tunix/experimental/distributed/runtime/discovery/discovery.py:26-83]()*

---

## 2. Contexts and Peer Discovery

The runtime relies on `ProcessContext`, `JaxContext`, `DiscoveryContext`, and `IpcContext` to isolate execution parameters across backends (Local vs Kubernetes).

### Peer Discovery Protocol
Peer discovery uses a lightweight gRPC service (`DiscoveryService`) defined in `discovery_service.proto`. Worker nodes register their host address, port, and serialized metadata via exponential backoff.

```mermaid
sequenceDiagram
    participant Worker as "Worker Node (K8s Pod)"
    participant DiscServ as "DiscoveryServer (grpc.server)"
    participant Callback as "on_register Callback"

    Worker->>DiscServ: "RegisterRequest(hostname, port, metadata)"
    Note over Worker,DiscServ: "Exponential backoff on UNAVAILABLE"
    DiscServ->>Callback: "callback(hostname, port, metadata)"
    DiscServ-->>Worker: "RegisterResponse()"
```
*Sources: [tunix/experimental/distributed/runtime/contexts/k8s_context.py:101-155](), [tunix/experimental/distributed/runtime/discovery/discovery.py:26-130]()*

### Key Classes and Functions
- `tunix.experimental.distributed.runtime.context.ProcessContext`: Base interface for process-level contexts.
- `tunix.experimental.distributed.runtime.contexts.k8s_context.K8sJaxContext`: Initializes multi-controller JAX, Ray, or Pathways (`pathwaysutils.initialize()`) depending on environment variables [tunix/experimental/distributed/runtime/contexts/k8s_context.py:78-100]().
- `tunix.experimental.distributed.runtime.contexts.k8s_context.K8sDiscoveryContext`: Resolves Kubernetes pod FQDNs via `JOBSET_NAME`, `REPLICATED_JOB_NAME`, `JOB_INDEX`, and `POD_INDEX`, or `LWS_LEADER_ADDRESS` [tunix/experimental/distributed/runtime/contexts/k8s_context.py:44-76,101-155]().
- `tunix.experimental.distributed.runtime.discovery.discovery.DiscoveryServer`: Hosts the gRPC registration endpoint [tunix/experimental/distributed/runtime/discovery/discovery.py:26-83]().

---

## 3. Kubernetes / JobSet / Pathways YAML Generation

Tunix includes template-driven YAML generation via `yaml_generator.py` to target GKE TPU slices (`tpuv5e`, `tpuv6e`, `tpu7x`) and CPU control planes [tests/experimental/distributed/deployment/yaml_generator_test.py:37-122]().

### YAML Templates and Deployment Structure
```mermaid
graph TD
    sub1["CLI / Launcher"] --> |Invokes| sub2["tunix.experimental.distributed.deployment.yaml_generator"]
    sub2 --> sub3["yamls/jobset.cpu.yaml"]
    sub2 --> sub4["yamls/jobset.pathways.yaml"]
    sub2 --> sub5["yamls/jobset.mcjax.yaml"]
    
    sub4 --> |Includes| sub4_1["pathways-rm (Resource Manager)"]
    sub4 --> |Includes| sub4_2["pathways-proxy (Proxy Server)"]
    sub4 --> |Includes| sub4_3["User Container (JAX/Tunix Worker)"]
```
*Sources: [tunix/experimental/examples/math_gsm8k_dist/k8s_launcher.sh:117-147](), [tunix/experimental/distributed/deployment/yamls/jobset.pathways.yaml:64-181](), [tests/experimental/distributed/deployment/yaml_generator_test.py:37-122]()*

### Replicated Job Parameters
The `jobset.pathways.yaml` manifest configures host networking, cluster DNS (`ClusterFirstWithHostNet`), and sidecar injection for Pathways proxy servers (`grpc://localhost:29000`) [tunix/experimental/distributed/deployment/yamls/jobset.pathways.yaml:41-177]().

| Environment Variable | Source / FieldRef | Purpose |
| :--- | :--- | :--- |
| `JOBSET_NAME` | `metadata.labels['jobset.sigs.k8s.io/jobset-name']` | Identifies the parent JobSet [tunix/experimental/distributed/deployment/yamls/jobset.pathways.yaml:155-158]() |
| `REPLICATED_JOB_NAME` | `metadata.labels['jobset.sigs.k8s.io/replicatedjob-name']` | Identifies the replicated job group [tunix/experimental/distributed/deployment/yamls/jobset.pathways.yaml:159-163]() |
| `JOB_INDEX` | `metadata.labels['jobset.sigs.k8s.io/job-index']` | Index of the replicated job [tunix/experimental/distributed/deployment/yamls/jobset.pathways.yaml:164-168]() |
| `POD_INDEX` | `metadata.labels['batch.kubernetes.io/job-completion-index']` | Pod completion index for FQDN resolution [tunix/experimental/distributed/deployment/yamls/jobset.pathways.yaml:169-173]() |
| `JAX_PLATFORMS` | Constant `"proxy,cpu"` | Configures JAX to route through Pathways proxy [tunix/experimental/distributed/deployment/yamls/jobset.pathways.yaml:174-175]() |
| `JAX_BACKEND_TARGET` | Constant `"grpc://localhost:29000"` | Pathways proxy server endpoint [tunix/experimental/distributed/deployment/yamls/jobset.pathways.yaml:176-177]() |

---

## 4. Launcher Scripts and Runtime Examples

Tunix provides reference launcher scripts for local execution and Kubernetes deployment of reinforcement learning workloads (e.g., GSM8K distributed GRPO) [tunix/experimental/examples/math_gsm8k_dist/launcher.sh:1-90]().

### Script Execution Flow
1. **Local Launcher (`launcher.sh`)**: Sets up environment variables (`TRAINER_TPU_CHIPS`, `ROLLOUT_TPU_CHIPS`, `MODEL_NAME`), configures sharding meshes (`TRAINER_FSDP`, `TRAINER_TP`), and spawns orchestrator, trainer, and rollout worker nodes [tunix/experimental/examples/math_gsm8k_dist/launcher.sh:23-126]().
2. **Kubernetes Launcher (`k8s_launcher.sh`)**: Manages `kubectl jobset` lifecycles (`start`, `stop`), generating dynamic manifests via `yaml_generator.py` [tunix/experimental/examples/math_gsm8k_dist/k8s_launcher.sh:16-147]().

### Code Snippet: Mesh and Worker Binding
The shared trainer worker runner (`run_trainer_node.py`) binds JAX meshes using `jax.sharding.Mesh` and coordinates checkpoint serialization inside context managers [tunix/experimental/examples/common/run_trainer_node.py:31-44](), [tests/experimental/examples/common/run_trainer_node_test.py:35-68]():

```python
class _MeshBoundTrainer:
  """Binds a trainer instance to a JAX device mesh context."""
  def __init__(self, trainer, mesh):
    self._trainer = trainer
    self._mesh = mesh

  def save_checkpoint(self, metadata=None, **kwargs):
    with self._mesh:
      return self._trainer.save_checkpoint(metadata, **kwargs)
```
*Sources: [tunix/experimental/examples/common/run_trainer_node.py:31-44](), [tests/experimental/examples/common/run_trainer_node_test.py:35-68]*

Sources:
- [tunix/experimental/distributed/examples/README.md]()
- [tunix/experimental/distributed/runtime/contexts/k8s_context.py]()
- [tunix/experimental/distributed/runtime/discovery/discovery.py]()
- [tunix/experimental/distributed/deployment/yamls/jobset.pathways.yaml]()
- [tunix/experimental/examples/math_gsm8k_dist/launcher.sh]()
- [tunix/experimental/examples/math_gsm8k_dist/k8s_launcher.sh]()
- [tunix/experimental/examples/common/run_trainer_node.py]()
- [tests/experimental/distributed/deployment/yaml_generator_test.py]()

---

# Page: Distributed Example Workloads

# Distributed Example Workloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/experimental/examples/math_gsm8k_dist/gsm8k_test.py](tests/experimental/examples/math_gsm8k_dist/gsm8k_test.py)
- [tests/experimental/rl/agentic/registry_test.py](tests/experimental/rl/agentic/registry_test.py)
- [tests/experimental/worker/examples/agentic_remote_execution_demo_test.py](tests/experimental/worker/examples/agentic_remote_execution_demo_test.py)
- [tests/experimental/worker/examples/rl_loop_remote_execution_demo_test.py](tests/experimental/worker/examples/rl_loop_remote_execution_demo_test.py)
- [tunix/experimental/common/test_utils.py](tunix/experimental/common/test_utils.py)
- [tunix/experimental/examples/deepswe_dist/README.md](tunix/experimental/examples/deepswe_dist/README.md)
- [tunix/experimental/examples/deepswe_dist/deepswe.py](tunix/experimental/examples/deepswe_dist/deepswe.py)
- [tunix/experimental/examples/deepswe_dist/k8s_launcher.sh](tunix/experimental/examples/deepswe_dist/k8s_launcher.sh)
- [tunix/experimental/examples/deepswe_dist/launcher.sh](tunix/experimental/examples/deepswe_dist/launcher.sh)
- [tunix/experimental/examples/deepswe_dist/run_deepswe_dist.py](tunix/experimental/examples/deepswe_dist/run_deepswe_dist.py)
- [tunix/experimental/examples/math_gsm8k_dist/gsm8k.py](tunix/experimental/examples/math_gsm8k_dist/gsm8k.py)
- [tunix/experimental/rl/agentic/registry.py](tunix/experimental/rl/agentic/registry.py)
- [tunix/experimental/worker/examples/agentic_remote_execution_demo.py](tunix/experimental/worker/examples/agentic_remote_execution_demo.py)
- [tunix/experimental/worker/examples/rl_loop_remote_execution_demo.py](tunix/experimental/worker/examples/rl_loop_remote_execution_demo.py)
- [tunix/experimental/worker/examples/sample_agent_and_env.py](tunix/experimental/worker/examples/sample_agent_and_env.py)

</details>



## Purpose and Scope
This page walks through the experimental distributed examples in Tunix (`tunix/experimental/examples`), focusing on the GSM8K distributed GRPO workload, the DeepSWE distributed training pipeline, and remote-execution actor pool demonstrations. It details the orchestration control-planes, dataset loaders, environment/agent registries, and launcher scripts (`launcher.sh`, `k8s_launcher.sh`) that coordinate distributed CPU control-planes and TPU trainer/rollout workers.

Sources: 
- `tunix/experimental/examples/deepswe_dist/README.md:1-52` [tunix/experimental/examples/deepswe_dist/README.md:1-51]()

---

## 1. Experimental Distributed Workloads Architecture Overview
The experimental distributed stack coordinates asynchronous training loops between a CPU orchestrator node, distributed rollout/inference workers, and parameter-sharded trainer workers. 

```mermaid
graph TD
    subgraph "Natural Language Space: Orchestrator Control-Plane"
        CPU["CPU Orchestrator Node"]
    end

    subgraph "Code Entity Space: Control & Runtime"
        Main["run_deepswe_dist.py:main()"] --> Orch["cluster_orchestrator.py:ClusterOrchestrator"]
        Orch --> Datasets["deepswe.py:load_deepswe_dataset()"]
        Orch --> Adapter["algorithm_adapter.py:GRPOAdapter"]
    end

    subgraph "Natural Language Space: Worker Node Execution"
        RolloutWorker["Rollout Worker Node"]
        TrainerWorker["Trainer Worker Node"]
    end

    subgraph "Code Entity Space: Workers & Remote RPC"
        RolloutNode["run_rollout_node.py"] --> Worker["remote_execution.py:GrpcRemoteExecutionServer"]
        Worker --> EnvReg["registry.py:ENV_REGISTRY"]
        Worker --> AgentReg["registry.py:AGENT_REGISTRY"]
        TrainerNode["run_trainer_node.py"] --> Trainer["peft_trainer.py:PeftTrainer"]
    end

    CPU --> Main
    Orch -.->|gRPC RolloutRequest| RolloutNode
    Orch -.->|Weight Sync / Raiden| TrainerNode

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Bridging Natural Language Control Planes to Code Entities in Tunix Distributed Workloads.*

Sources:
- `tunix/experimental/examples/deepswe_dist/run_deepswe_dist.py:15-187` [tunix/experimental/examples/deepswe_dist/run_deepswe_dist.py:15-187]()
- `tunix/experimental/examples/deepswe_dist/deepswe.py:67-105` [tunix/experimental/examples/deepswe_dist/deepswe.py:67-105]()

---

## 2. GSM8K Distributed GRPO Walkthrough (`math_gsm8k_dist`)
The GSM8K distributed GRPO example (`tunix/experimental/examples/math_gsm8k_dist`) implements an agentic math reasoning task leveraging TensorFlow Datasets (TFDS) and grain.

### Dataset Loading and Formatting
The dataset loader fetches the `gsm8k` split via TFDS, applying array-record formatting and shuffle strategies [tunix/experimental/examples/math_gsm8k_dist/gsm8k.py:81-112](). 

- `load_gsm8k_dataset`: Loads the `gsm8k` TFDS source and maps examples to prompt-question-answer dicts [tunix/experimental/examples/math_gsm8k_dist/gsm8k.py:81-112]().
- `build_prompt`: Formats questions into the required `<reasoning>` and `<answer>\boxed{}</answer>` template [tunix/experimental/examples/math_gsm8k_dist/gsm8k.py:57-59]().

```python
GSM8K_PROMPT_TEMPLATE = (
    "Solve the following math problem.\n"
    "First, put your detailed step-by-step reasoning process inside "
    "<reasoning>...</reasoning> tags.\n"
    "Then, put your final numerical answer inside "
    "<answer>\\boxed{{}}</answer> tags. Do not put anything else in the "
    "answer tags.\n\n"
    "Problem: {}\n"
    "<reasoning>\n"
)
```

### Reward Function and Scoring
Completions are evaluated using `score_gsm8k_completion`, which inspects format correctness and numerical equivalence against gold answers [tunix/experimental/examples/math_gsm8k_dist/gsm8k.py:160-184]().

| Condition | Reward | Description |
| :--- | :--- | :--- |
| Format Correct & Answer Correct | `1.0` | Fully compliant reasoning block and correct boxed answer. |
| Format Correct & Answer Incorrect | `0.1` | Valid tags present, but numerical answer mismatch. |
| Format Incorrect & Answer Correct | `0.5` | Correct answer derived without strict tags. |
| Format Incorrect & Answer Incorrect | `0.0` | Failed both constraints. |

Sources:
- `tunix/experimental/examples/math_gsm8k_dist/gsm8k.py:1-205` [tunix/experimental/examples/math_gsm8k_dist/gsm8k.py:1-205]()
- `tests/experimental/examples/math_gsm8k_dist/gsm8k_test.py:1-194` [tests/experimental/examples/math_gsm8k_dist/gsm8k_test.py:1-194]()

---

## 3. DeepSWE Distributed Training Pipeline (`deepswe_dist`)
The DeepSWE distributed GRPO pipeline executes on real SWE-bench subsets (`R2E-Gym/R2E-Gym-Subset`) using Qwen models (`Qwen3-1.7B`) [tunix/experimental/examples/deepswe_dist/launcher.sh:29-61]().

### Control-Plane & Launch Scripts
- `run_deepswe_dist.py`: Initializes the JAX CPU execution context, parses arguments (such as `--batch_size`, `--num_generations`, `--max_turns`, and `--weight_sync_mode`), and builds the `GRPOAdapter` algorithm instance [tunix/experimental/examples/deepswe_dist/run_deepswe_dist.py:15-187]().
- `launcher.sh`: Local execution script that downloads models via HuggingFace pipelines, checks port readiness, starts the orchestrator and worker nodes, and coordinates cleanup traps [tunix/experimental/examples/deepswe_dist/launcher.sh:1-208]().
- `k8s_launcher.sh`: Kubernetes deployment generator that invokes `yaml_generator.py` to deploy JobSets for CPU orchestrators, TPU trainers, and rollout workers [tunix/experimental/examples/deepswe_dist/k8s_launcher.sh:1-159]().

```mermaid
graph TD
    subgraph "Natural Language Space: DeepSWE Execution Flow"
        Launcher["launcher.sh / k8s_launcher.sh"] --> OrchProc["run_deepswe_dist.py"]
        OrchProc --> Dataset["deepswe.py:load_deepswe_dataset()"]
        Dataset --> PromptBuilder["deepswe.py:build_prompt_item()"]
        PromptBuilder --> RolloutNode["run_rollout_node.py"]
    end

    subgraph "Code Entity Space: SWE Environment Integration"
        RolloutNode --> Server["remote_execution.py:GrpcRemoteExecutionServer"]
        Server --> EnvReg["registry.py:register_env('deepswe_env')"]
        EnvReg --> SWEEnv["deepswe.py:DeepSWEEnv"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: DeepSWE Distributed Pipeline Component and Dataflow Shuttling.*

Sources:
- `tunix/experimental/examples/deepswe_dist/launcher.sh:1-208` [tunix/experimental/examples/deepswe_dist/launcher.sh:1-208]()
- `tunix/experimental/examples/deepswe_dist/run_deepswe_dist.py:1-187` [tunix/experimental/examples/deepswe_dist/run_deepswe_dist.py:1-187]()
- `tunix/experimental/examples/deepswe_dist/deepswe.py:1-216` [tunix/experimental/examples/deepswe_dist/deepswe.py:1-216]()
- `tunix/experimental/examples/deepswe_dist/k8s_launcher.sh:1-159` [tunix/experimental/examples/deepswe_dist/k8s_launcher.sh:1-159]()

---

## 4. Remote-Execution Demos and Actor Pools
The remote execution subsystem (`tunix/experimental/worker/remote_execution.py`) provides gRPC-based worker distribution, routing actor pools, and out-of-order trajectory collection.

### Key Classes and Dataflow
- `MockRolloutWorker`: Implements `abstract_worker.Worker`, dynamically constructing agent-environment pairs using registry lookups (`registry.AGENT_REGISTRY` and `registry.ENV_REGISTRY`) [tunix/experimental/worker/examples/rl_loop_remote_execution_demo.py:34-106]().
- `RoutingActorPool`: Manages a pool of remote worker addresses and provides an asynchronous `execution_session()` context manager for resilient task submission and fault isolation [tunix/experimental/worker/examples/rl_loop_remote_execution_demo.py:170-202]().
- `GrpcRemoteExecutionServer`: Serves remote method calls (`generate`, `sync_weights`, `heartbeat`) over gRPC [tunix/experimental/worker/examples/agentic_remote_execution_demo.py:122-133]().

```mermaid
graph TD
    subgraph "Natural Language Space: Actor Pool & Remote Execution"
        Orchestrator["Orchestrator Control Loop"] --> Pool["RoutingActorPool"]
    end

    subgraph "Code Entity Space: gRPC Remote Execution"
        Pool -->|async with pool.execution_session()| Session["PoolExecutionSession"]
        Session -->|handle.asubmit('generate', request)| ActorHandle["ActorHandle.from_address()"]
        ActorHandle --> Server["GrpcRemoteExecutionServer"]
        Server --> Worker["MockRolloutWorker.generate()"]
        Worker --> Env["MockEnvironment.step()"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 3: Remote Execution Control Flow via RoutingActorPool and GrpcRemoteExecutionServer.*

Sources:
- `tunix/experimental/worker/examples/rl_loop_remote_execution_demo.py:1-202` [tunix/experimental/worker/examples/rl_loop_remote_execution_demo.py:1-202]()
- `tunix/experimental/worker/examples/agentic_remote_execution_demo.py:1-162` [tunix/experimental/worker/examples/agentic_remote_execution_demo.py:1-162]()
- `tests/experimental/worker/examples/rl_loop_remote_execution_demo_test.py:1-62` [tests/experimental/worker/examples/rl_loop_remote_execution_demo_test.py:1-62]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dpo_gemma.ipynb](examples/dpo_gemma.ipynb)
- [examples/grpo_gemma.ipynb](examples/grpo_gemma.ipynb)
- [examples/logit_distillation.ipynb](examples/logit_distillation.ipynb)
- [examples/model_load/from_safetensor_load/gemma2_model_load.ipynb](examples/model_load/from_safetensor_load/gemma2_model_load.ipynb)
- [examples/model_load/from_safetensor_load/gemma3_model_load.ipynb](examples/model_load/from_safetensor_load/gemma3_model_load.ipynb)
- [examples/qlora_gemma.ipynb](examples/qlora_gemma.ipynb)
- [examples/rl/grpo/gsm8k/run_gemma2_2b.sh](examples/rl/grpo/gsm8k/run_gemma2_2b.sh)
- [examples/rl/grpo/gsm8k/run_gemma3_12b.sh](examples/rl/grpo/gsm8k/run_gemma3_12b.sh)
- [examples/rl/grpo/gsm8k/run_gemma3_1b.sh](examples/rl/grpo/gsm8k/run_gemma3_1b.sh)
- [examples/rl/grpo/gsm8k/run_gemma3_4b.sh](examples/rl/grpo/gsm8k/run_gemma3_4b.sh)
- [examples/rl/grpo/gsm8k/run_gemma_7b.sh](examples/rl/grpo/gsm8k/run_gemma_7b.sh)
- [examples/rl/grpo/gsm8k/run_llama3.1_8b.sh](examples/rl/grpo/gsm8k/run_llama3.1_8b.sh)
- [examples/rl/grpo/gsm8k/run_llama3.2_1b.sh](examples/rl/grpo/gsm8k/run_llama3.2_1b.sh)
- [examples/rl/grpo/gsm8k/run_qwen3.sh](examples/rl/grpo/gsm8k/run_qwen3.sh)
- [examples/rl/grpo/gsm8k/run_qwen3_simplereward.sh](examples/rl/grpo/gsm8k/run_qwen3_simplereward.sh)
- [examples/rl/grpo/gsm8k/verl_compatible/run_llama3.2_1b.sh](examples/rl/grpo/gsm8k/verl_compatible/run_llama3.2_1b.sh)
- [scripts/forward_pass_logit_checker.py](scripts/forward_pass_logit_checker.py)
- [tunix/tests/lora_params_test_base.py](tunix/tests/lora_params_test_base.py)

</details>



The purpose of this page is to provide a high-level overview of practical examples and step-by-step tutorials demonstrating Tunix capabilities across fine-tuning, reinforcement learning, preference optimization, knowledge distillation, and agentic workloads. Tunix provides JAX-native workflows for post-training large language models on TPU infrastructures using utilities like `grain` for data pipelines and Orbax for checkpointing.

For details on core training frameworks, see [Training Frameworks](#4). For model loading and auto-model factories, see [Model Architectures](#2).

## Overview of Tunix Example Workloads

Tunix includes end-to-end examples and scripts demonstrating supervised fine-tuning, preference alignment, reinforcement learning, and model compression. The following diagram illustrates how the core example categories map to underlying Tunix engine components and model families.

```mermaid
graph TB
    subgraph "Example Workloads"
        GRPO_EX["GRPO GSM8K<br/>examples/rl/grpo/gsm8k"]
        QLORA_EX["QLoRA Fine-Tuning<br/>examples/qlora_gemma.ipynb"]
        DPO_EX["DPO Preference Optimization<br/>examples/dpo_gemma.ipynb"]
        DIST_EX["Knowledge Distillation<br/>examples/logit_distillation.ipynb"]
    end
    
    subgraph "Core Systems"
        GRPO_LEARNER["GrpoLearner"]
        PEFT_TRAINER["PeftTrainer"]
        DPO_TRAINER["DPOTrainer"]
        DIST_TRAINER["DistillationTrainer"]
    end
    
    subgraph "Model Architectures"
        GEMMA_FAM["Gemma Family<br/>tunix.models.gemma3"]
        QWEN_FAM["Qwen Family<br/>tunix.models.qwen3"]
        LLAMA_FAM["Llama Family<br/>tunix.models.llama3"]
    end
    
    GRPO_EX --> GRPO_LEARNER
    QLORA_EX --> PEFT_TRAINER
    DPO_EX --> DPO_TRAINER
    DIST_EX --> DIST_TRAINER
    
    GRPO_LEARNER --> QWEN_FAM
    GRPO_LEARNER --> GEMMA_FAM
    GRPO_LEARNER --> LLAMA_FAM
    PEFT_TRAINER --> GEMMA_FAM
    DPO_TRAINER --> GEMMA_FAM
    DIST_TRAINER --> GEMMA_FAM
```

Sources: [examples/rl/grpo/gsm8k/run_qwen3.sh:39-100](), [examples/qlora_gemma.ipynb:1-50](), [examples/dpo_gemma.ipynb:1-35](), [examples/logit_distillation.ipynb:9-37]()

---

## 7.1. GRPO Training on GSM8K (Llama3/Qwen2)

Group Relative Policy Optimization (GRPO) eliminates the need for a separate value function model by generating multiple rollout responses per prompt and calculating relative advantages within the group. Tunix provides automated run scripts and CLI entrypoints for training models like Llama3, Qwen2/Qwen3, and Gemma on the GSM8K math reasoning benchmark.

Run scripts such as `examples/rl/grpo/gsm8k/run_qwen3.sh` and `examples/rl/grpo/gsm8k/run_gemma3_1b.sh` configure distributed mesh topologies, LoRA ranks, optimizer settings, and reward function paths.

For details, see [GRPO Training on GSM8K (Llama3/Qwen2)](#7.1).

Sources: [examples/rl/grpo/gsm8k/run_qwen3.sh:1-100](), [examples/rl/grpo/gsm8k/run_gemma3_1b.sh:1-57]()

---

## 7.2. QLoRA Fine-Tuning Example

Parameter-efficient fine-tuning (PEFT) with Quantized LoRA enables training large models under strict memory constraints by freezing base weights and introducing low-rank trainable matrices. The QLoRA tutorial demonstrates loading pre-trained weights from HuggingFace or Kaggle, attaching LoRA adapters via `lora.LoraProvider`, and executing fine-tuning pipelines on translation or instruction datasets.

The workflow integrates `grain` data loaders and `PeftTrainer` to manage gradient updates and memory efficiency on TPU devices.

For details, see [QLoRA Fine-Tuning Example](#7.2).

Sources: [examples/qlora_gemma.ipynb:1-50]()

---

## 7.3. DPO Preference Optimization (Gemma3)

Direct Preference Optimization (DPO) aligns language models with human preferences using prompt, chosen, and rejected response pairs without training a separate reward model. The DPO example demonstrates fine-tuning Gemma3 instruction-tuned variants using `DPOTrainer` and preference datasets.

This setup supports vision-language preference alignment and integrates with Weights & Biases for metric tracking.

For details, see [DPO Preference Optimization (Gemma3)](#7.3).

Sources: [examples/dpo_gemma.ipynb:1-40]()

---

## 7.4. Knowledge Distillation (Gemma 7B to 2B)

Knowledge distillation transfers capabilities from a larger teacher model to a smaller student model using logit-based matching. The distillation tutorial uses `DistillationTrainer` and `LogitStrategy` to train a Gemma 2B student model to mimic the raw logits of a Gemma 7B teacher model.

The setup utilizes custom model forward functions, one-hot label generation, and temperature scaling to balance distillation loss with task-specific cross-entropy loss.

For details, see [Knowledge Distillation (Gemma 7B to 2B)](#7.4).

Sources: [examples/logit_distillation.ipynb:1-50]()

---

## 7.5. Agentic Examples: DeepSWE, DeepScaleR, FrozenLake

Tunix supports experimental agentic workloads involving multi-turn interactions, tool use, and asynchronous trajectory collection. The agentic examples cover DeepSWE (SWE-bench agent and environment with safety action guards), DeepScaleR (large-scale math reasoning training and evaluation), and the FrozenLake environment demo for grid-world reinforcement learning.

These workloads coordinate asynchronous rollout generation, tool execution engines, and policy updates within the experimental orchestration framework.

For details, see [Agentic Examples: DeepSWE, DeepScaleR, FrozenLake](#7.5).

Sources: [examples/rl/grpo/gsm8k/run_qwen3.sh:1-30]()

---

# Page: GRPO Training on GSM8K (Llama3/Qwen2)

# GRPO Training on GSM8K (Llama3/Qwen2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_package.yml](.github/workflows/build_package.yml)
- [examples/deepscaler/run_deepscaler_disagg_v5p16.sh](examples/deepscaler/run_deepscaler_disagg_v5p16.sh)
- [examples/deepswe/run_deepswe_disagg_v5p_32.sh](examples/deepswe/run_deepswe_disagg_v5p_32.sh)
- [examples/math_gsm8k/gemma_grpo_demo_nb.py](examples/math_gsm8k/gemma_grpo_demo_nb.py)
- [examples/math_gsm8k/qwen3_grpo_demo.py](examples/math_gsm8k/qwen3_grpo_demo.py)
- [examples/math_gsm8k/qwen_agentic_maxtext.py](examples/math_gsm8k/qwen_agentic_maxtext.py)
- [examples/rl/grpo/gsm8k/configs/llama3.1_8b.yaml](examples/rl/grpo/gsm8k/configs/llama3.1_8b.yaml)
- [examples/rl/grpo/gsm8k/configs/llama3.2_1b.yaml](examples/rl/grpo/gsm8k/configs/llama3.2_1b.yaml)
- [examples/rl/grpo/gsm8k/run_gemma2_2b.sh](examples/rl/grpo/gsm8k/run_gemma2_2b.sh)
- [examples/rl/grpo/gsm8k/run_gemma3_12b.sh](examples/rl/grpo/gsm8k/run_gemma3_12b.sh)
- [examples/rl/grpo/gsm8k/run_gemma3_1b.sh](examples/rl/grpo/gsm8k/run_gemma3_1b.sh)
- [examples/rl/grpo/gsm8k/run_gemma3_4b.sh](examples/rl/grpo/gsm8k/run_gemma3_4b.sh)
- [examples/rl/grpo/gsm8k/run_gemma_7b.sh](examples/rl/grpo/gsm8k/run_gemma_7b.sh)
- [examples/rl/grpo/gsm8k/run_llama3.1_8b.sh](examples/rl/grpo/gsm8k/run_llama3.1_8b.sh)
- [examples/rl/grpo/gsm8k/run_llama3.2_1b.sh](examples/rl/grpo/gsm8k/run_llama3.2_1b.sh)
- [examples/rl/grpo/gsm8k/run_qwen3.sh](examples/rl/grpo/gsm8k/run_qwen3.sh)
- [examples/rl/grpo/gsm8k/run_qwen3_8b_disagg.sh](examples/rl/grpo/gsm8k/run_qwen3_8b_disagg.sh)
- [examples/rl/grpo/gsm8k/run_qwen3_8b_disagg_maxtext.sh](examples/rl/grpo/gsm8k/run_qwen3_8b_disagg_maxtext.sh)
- [examples/rl/grpo/gsm8k/run_qwen3_simplereward.sh](examples/rl/grpo/gsm8k/run_qwen3_simplereward.sh)
- [examples/rl/grpo/gsm8k/run_qwen3_vllm_disagg.sh](examples/rl/grpo/gsm8k/run_qwen3_vllm_disagg.sh)
- [examples/rl/grpo/gsm8k/verl_compatible/run_llama3.2_1b.sh](examples/rl/grpo/gsm8k/verl_compatible/run_llama3.2_1b.sh)
- [tests/cli/grpo_main_test.py](tests/cli/grpo_main_test.py)
- [tunix/cli/base_agentic_config.yaml](tunix/cli/base_agentic_config.yaml)

</details>



## Purpose and Scope

This page provides a complete, hands-on walkthrough for training language models using Group Relative Policy Optimization (GRPO) on the GSM8K mathematical reasoning dataset within Tunix. It covers script-based execution (`run_qwen3.sh`, `run_llama3.2_1b.sh`), cluster configuration, reward function design (including `gsm8k.py`, `simple_math.py`, and `gsm8k_verl.py`), run scripts, YAML configurations, and disaggregated execution variants.

Sources: [examples/rl/grpo/gsm8k/run_qwen3.sh:1-101](), [examples/rl/grpo/gsm8k/run_llama3.2_1b.sh:1-56](), [examples/rl/grpo/gsm8k/verl_compatible/run_llama3.2_1b.sh:1-99]()

---

## Overview

GRPO is a memory-efficient reinforcement learning algorithm designed for training language models on reasoning tasks. Unlike PPO, GRPO eliminates the need for a separate critic/value model by computing relative advantages across multiple generations for the same prompt. This makes it particularly well-suited for mathematical problem-solving tasks like GSM8K where multiple solution attempts can be sampled and ranked.

**Key characteristics of GRPO in Tunix:**
- **No critic model required**: Reduces memory footprint by ~40% compared to PPO.
- **Group-relative advantages**: Computed by normalizing rewards across multiple generations per prompt.
- **Simpler architecture**: Fewer models to manage and synchronize.
- **CLI-Driven Execution**: Integrated directly with `tunix.cli.grpo_main`.

Sources: [tunix/rl/grpo/grpo_learner.py:107-118](), [tests/cli/grpo_main_test.py:15-18]()

---

## Architecture and Data Flow

```mermaid
graph TB
    subgraph "CLI_Execution"
        CLI["tunix.cli.grpo_main<br/>grpo_main.py"]
        YAML["Base_and_Override_YAMLs<br/>base_config.yaml"]
    end
    
    subgraph "Cluster_Setup"
        Cluster["RLCluster<br/>rl_cluster.py"]
        Actor["ActorModel<br/>actor_model_config"]
        Reference["ReferenceModel<br/>reference_model_config"]
        Rollout["RolloutEngine<br/>rollout_engine"]
    end
    
    subgraph "Training_Loop"
        PromptGen["GSM8KDataset<br/>dataset_name=gsm8k"]
        RewardFn["RewardFunction<br/>gsm8k.py / simple_math.py"]
        Advantage["AdvantageEstimation<br/>compute_advantages"]
        Loss["PolicyUpdate<br/>grpo_loss_fn"]
    end
    
    CLI --> YAML
    YAML --> Cluster
    Cluster --> Actor
    Cluster --> Reference
    Cluster --> Rollout
    PromptGen --> Rollout
    Rollout --> RewardFn
    RewardFn --> Advantage
    Advantage --> Loss
    Loss --> Actor
    
    style CLI fill:#f9f9f9
    style Cluster fill:#f9f9f9
    style Loss fill:#f9f9f9
```

**Diagram: GRPO Execution Flow from CLI to Policy Update**

Sources: [tunix/cli/grpo_main.py](), [tunix/rl/rl_cluster.py](), [tunix/rl/grpo/grpo_learner.py:190-320]()

---

## Run Scripts and Configuration Setup

Tunix provides standard bash run scripts under `examples/rl/grpo/gsm8k/` that wrap `tunix.cli.grpo_main`. These scripts pass hyperparameters, mesh topologies, optimizer configurations, and dataset paths.

### Qwen3 Execution (`run_qwen3.sh`)

The Qwen3 training script configures a 1.7B base model with a `(2, 4)` mesh layout (FSDP $\times$ TP) and LoRA enabled on projection modules [examples/rl/grpo/gsm8k/run_qwen3.sh:19-54]().

```bash
python3 -m tunix.cli.grpo_main \
  base_config.yaml \
  model_config.model_name=${model_name} \
  model_config.model_id=Qwen/${model_name} \
  model_config.model_source=huggingface \
  model_config.use_flash_attention=true \
  model_config.mesh.shape="(2,4)" \
  model_config.mesh.axis_names="('fsdp','tp')" \
  actor_model_config.lora_config.rank=64 \
  actor_model_config.lora_config.alpha=64.0 \
  dataset_name="gsm8k" \
  grpo_config.num_generations=4 \
  grpo_config.beta=0.08 \
  reward_functions="['tunix/cli/reward_fn/gsm8k.py']" \
  "$@"
```

Sources: [examples/rl/grpo/gsm8k/run_qwen3.sh:39-100]()

### Llama 3.2 1B Execution (`run_llama3.2_1b.sh`)

The Llama 3.2 1B script overrides configuration parameters using model-specific YAML files [examples/rl/grpo/gsm8k/run_llama3.2_1b.sh:41-43]() located under `examples/rl/grpo/gsm8k/configs/`.

```bash
python3 -m tunix.cli.grpo_main \
  tunix/cli/base_config.yaml \
  override_config_file=examples/rl/grpo/gsm8k/configs/llama3.2_1b.yaml \
  model_config.model_download_path="/tmp/models/llama3.2-1b" \
  tokenizer_config.tokenizer_path="meta-llama/Llama-3.2-1B" \
  rl_training_config.max_steps=$max_steps \
  "$@"
```

Sources: [examples/rl/grpo/gsm8k/run_llama3.2_1b.sh:41-56]()

---

## Code Entity Mapping for GRPO Training

```mermaid
graph LR
    subgraph "Execution Pipeline"
        Main["grpo_main.GrpoPipeline<br/>grpo_main.py"]
        Learner["grpo_lib.GRPOLearner<br/>grpo_learner.py"]
        Cluster["rl_engine_lib.RLCluster<br/>rl_cluster.py"]
    end
    
    subgraph "Loss & Advantage Math"
        LossFn["grpo_loss_fn<br/>grpo_learner.py"]
        AdvFn["compute_advantages<br/>grpo_learner.py"]
        RewardMgr["Reward Manager<br/>gsm8k.py"]
    end
    
    Main --> Learner
    Learner --> Cluster
    Learner --> AdvFn
    Learner --> LossFn
    AdvFn --> RewardMgr
    
    style Main fill:#f9f9f9
    style Learner fill:#f9f9f9
```

**Diagram: Mapping CLI Pipeline to Code Entities**

Sources: [tunix/cli/grpo_main.py](), [tunix/rl/grpo/grpo_learner.py]()

---

## Reward Functions and Evaluation

GSM8K training relies on precise answer extraction to determine correctness. Tunix supports multiple reward file paths passed via CLI flags.

### Built-in Reward Modules

| Reward Module Path | Target / Format | Description |
|--------------------|-----------------|-------------|
| `tunix/cli/reward_fn/gsm8k.py` | Standard GSM8K | Extracts numerical answer following `####` syntax and compares against ground truth. |
| `tunix/cli/reward_fn/simple_math.py` | Simple Math | Simplified verification logic for generic math reasoning tasks. |
| `tunix/cli/reward_fn/gsm8k_verl.py` | VERL Compatible | Compatible with data formats from the VERL ecosystem (`verl_compatible=true`). |

Sources: [examples/rl/grpo/gsm8k/run_qwen3.sh:99](), [examples/rl/grpo/gsm8k/run_qwen3_simplereward.sh:100](), [examples/rl/grpo/gsm8k/verl_compatible/run_llama3.2_1b.sh:98-99]()

---

## Disaggregated Training Variants

For large-scale models where fitting Actor, Reference, and Rollout models on a single mesh causes memory pressure, Tunix supports disaggregated execution.

- **MaxText Backend Integration**: Utilizes MaxText checkpoints and sharding rules (`run_qwen3_8b_disagg_maxtext.sh`).
- **vLLM Rollout Workers**: Offloads generation throughput to vLLM servers (`run_qwen3_vllm_disagg.sh`).

Sources: [examples/rl/grpo/gsm8k/run_qwen3_8b_disagg_maxtext.sh](), [examples/rl/grpo/gsm8k/run_qwen3_vllm_disagg.sh]()

---

## Summary

This page documented the end-to-end execution of GRPO training on GSM8K using Llama3 and Qwen2/Qwen3 architectures. Key components include:
1. Shell run scripts invoking `tunix.cli.grpo_main`.
2. Mesh topology configurations (`fsdp`, `tp`) in YAML and CLI overrides.
3. Plug-and-play reward functions (`gsm8k.py`, `simple_math.py`, `gsm8k_verl.py`).
4. Disaggregated setups for high-throughput scaling.

Sources: [examples/rl/grpo/gsm8k/run_qwen3.sh:1-101](), [examples/rl/grpo/gsm8k/run_llama3.2_1b.sh:1-56]()

---

# Page: QLoRA Fine-Tuning Example

# QLoRA Fine-Tuning Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dpo_gemma.ipynb](examples/dpo_gemma.ipynb)
- [examples/grpo_gemma.ipynb](examples/grpo_gemma.ipynb)
- [examples/logit_distillation.ipynb](examples/logit_distillation.ipynb)
- [examples/model_load/from_safetensor_load/gemma2_model_load.ipynb](examples/model_load/from_safetensor_load/gemma2_model_load.ipynb)
- [examples/model_load/from_safetensor_load/gemma3_model_load.ipynb](examples/model_load/from_safetensor_load/gemma3_model_load.ipynb)
- [examples/qlora_gemma.ipynb](examples/qlora_gemma.ipynb)
- [examples/qlora_llama3_gpu.ipynb](examples/qlora_llama3_gpu.ipynb)
- [examples/sft/mtnt/configs/gemma2_2b.yaml](examples/sft/mtnt/configs/gemma2_2b.yaml)
- [examples/sft/mtnt/run_gemma2_2b.sh](examples/sft/mtnt/run_gemma2_2b.sh)
- [examples/sft/mtnt/run_gemma3_4b.sh](examples/sft/mtnt/run_gemma3_4b.sh)
- [examples/sft/mtnt/run_gemma_2b.sh](examples/sft/mtnt/run_gemma_2b.sh)
- [examples/sft/mtnt/run_llama3.2_3b.sh](examples/sft/mtnt/run_llama3.2_3b.sh)
- [examples/sft/mtnt/run_qwen2.5_0.5b.sh](examples/sft/mtnt/run_qwen2.5_0.5b.sh)
- [scripts/forward_pass_logit_checker.py](scripts/forward_pass_logit_checker.py)
- [tests/smoke_tests/model_creation_test.py](tests/smoke_tests/model_creation_test.py)
- [tunix/cli/peft_main.py](tunix/cli/peft_main.py)
- [tunix/rl/queue/data_queue.py](tunix/rl/queue/data_queue.py)
- [tunix/sft/hooks.py](tunix/sft/hooks.py)
- [tunix/tests/lora_params_test_base.py](tunix/tests/lora_params_test_base.py)

</details>



## Purpose and Scope

This page documents parameter-efficient fine-tuning (PEFT) using Quantized Low-Rank Adaptation (QLoRA) within the Tunix framework. It covers the theoretical foundations of QLoRA, weight quantization mechanisms (such as `nf4`), configuration parameters, and practical execution using the Supervised Fine-Tuning (SFT) MTNT run scripts (`run_gemma_2b.sh` and `run_llama3.2_3b.sh`) via `tunix.cli.peft_main`.

---

## What is QLoRA?

**QLoRA (Quantized Low-Rank Adaptation)** is an advanced parameter-efficient fine-tuning technique that minimizes memory overhead by quantizing the base model weights to low-bit representations (e.g., 4-bit NormalFloat) while training small, unquantized low-rank adapter matrices. 

The approach operates through:
1. **Base Weight Quantization** - Compressing original pre-trained model weights into high-efficiency formats (`nf4`) without significant loss in downstream task accuracy.
2. **Freezing Quantized Weights** - Keeping base weights fixed during the backward pass.
3. **Low-Rank Adaptation** - Injecting trainable adapter matrices (`ΔW = BA`) into attention and feed-forward layers.

**Benefits:**
- Drastically reduced High Bandwidth Memory (HBM) footprint during training.
- Enables fine-tuning large models (e.g., 8B+ parameters) on constrained hardware.
- Seamless integration with JAX mesh sharding and FSDP/Tensor Parallelism.

Sources: [examples/sft/mtnt/run_gemma_2b.sh:1-55](), [examples/qlora_gemma.ipynb:1-35]()

---

## SFT MTNT Run Scripts and CLI Execution

Tunix provides production-ready shell scripts under `examples/sft/mtnt/` to execute QLoRA and PEFT training jobs on machine translation benchmarks like the MTNT (Machine Translation of Noisy Text) dataset (`mtnt/en-fr`).

### Gemma 2B QLoRA Run Script (`run_gemma_2b.sh`)

The Gemma 2B script demonstrates 4-bit NormalFloat quantization combined with LoRA adapters targeting attention and FFN layers:

```bash
python3 -m tunix.cli.peft_main \
  base_config.yaml \
  model_config.model_name="${model_name}" \
  model_config.model_id="gemma_2b" \
  model_config.model_path="google/gemma/flax/2b" \
  model_config.model_source="kaggle" \
  model_config.model_download_path="/tmp/models/gemma_2b" \
  model_config.intermediate_ckpt_dir="$intermediate_ckpt_dir" \
  model_config.mesh.shape="(2,2)" \
  model_config.mesh.axis_names="('fsdp','tp')" \
  model_config.lora_config.rank=16 \
  model_config.lora_config.alpha=2.0 \
  model_config.lora_config.weight_qtype="nf4" \
  model_config.lora_config.tile_size=256 \
  model_config.lora_config.module_path=".*q_einsum|.*kv_einsum|.*gate_proj|.*down_proj|.*up_proj" \
  dataset_name="mtnt/en-fr" \
  optimizer_config.opt_type="adamw" \
  optimizer_config.learning_rate=1e-5 \
  training_config.max_steps=$max_steps
```

### Llama 3.2 3B PEFT Run Script (`run_llama3.2_3b.sh`)

Similarly, the Llama 3.2 script invokes `tunix.cli.peft_main` using Hugging Face integration:

```bash
python3 -m tunix.cli.peft_main \
  base_config.yaml \
  model_config.model_name="llama-3.2-3b" \
  model_config.model_id="meta-llama/Llama-3.2-3B" \
  model_config.model_source="huggingface" \
  model_config.model_download_path="/tmp/models/llama3.2-3b" \
  model_config.mesh.shape="(2,2)" \
  model_config.mesh.axis_names="('fsdp','tp')" \
  dataset_name="mtnt/en-fr" \
  max_target_length=512 \
  optimizer_config.opt_type="adamw" \
  optimizer_config.learning_rate=1e-5 \
  training_config.max_steps=$max_steps
```

Sources: [examples/sft/mtnt/run_gemma_2b.sh:30-55](), [examples/sft/mtnt/run_llama3.2_3b.sh:25-46]()

---

## Model Architecture with Quantized LoRA Layers

```mermaid
graph TB
    subgraph "Base Model (Quantized NF4 & Frozen)"
        EMB["Embedder<br/>Token → Dense"]
        
        subgraph "Transformer Blocks"
            ATTN["Attention Block<br/>(Quantized Weights)"]
            FFN["Feed-Forward Network<br/>(Quantized Weights)"]
        end
        
        LM_HEAD["LM Head"]
    end
    
    subgraph "Trainable Adapters"
        LORA_ATTN["LoRA Adapters<br/>(Rank r, FP32/BF16)"]
        LORA_FFN["LoRA Adapters<br/>(Rank r, FP32/BF16)"]
    end
    
    EMB --> ATTN
    ATTN -.-> LORA_ATTN
    ATTN --> FFN
    FFN -.-> LORA_FFN
    FFN --> LM_HEAD
    
    style EMB fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ATTN fill:#f9f9f9,stroke:#333,stroke-width:2px
    style FFN fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LM_HEAD fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LORA_ATTN fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LORA_FFN fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [examples/sft/mtnt/run_gemma_2b.sh:40-44]()

---

## Training Pipeline Data Flow

```mermaid
graph TB
    subgraph "Data Pipeline"
        DATA["HuggingFace / MTNT Dataset<br/>mtnt/en-fr"]
        TOK["Tokenizer Adapter"]
    end
    
    subgraph "PeftTrainer Execution"
        CONFIG["YAML Config & CLI Overrides<br/>tunix.cli.peft_main"]
        MESH["JAX Mesh<br/>(FSDP, TP)"]
        TRAINER["PeftTrainer<br/>SFT Training Loop"]
    end
    
    subgraph "Model & Optimization"
        MODEL["Transformer + Qwix Quantized LoRA"]
        LOSS["Cross-Entropy Loss"]
        OPT["AdamW Optimizer"]
    end
    
    DATA --> TOK
    TOK --> TRAINER
    CONFIG --> MESH
    MESH --> TRAINER
    TRAINER --> MODEL
    MODEL --> LOSS
    LOSS --> OPT
    OPT --> MODEL
```

Sources: [examples/sft/mtnt/run_gemma_2b.sh:30-55](), [examples/sft/mtnt/run_llama3.2_3b.sh:25-46]()

---

## Key Configuration Parameters

The following table details the key configuration flags exposed by `tunix.cli.peft_main` and utilized in the MTNT run scripts:

| Parameter Category | Configuration Key | Typical Value | Description |
|---|---|---|---|
| **Model Config** | `model_config.model_id` | `google/gemma/flax/2b` | Identifier for model weights source |
| **Model Config** | `model_config.model_source` | `kaggle` / `huggingface` | Origin repository type |
| **Mesh Sharding** | `model_config.mesh.shape` | `(2,2)` | 2D device mesh dimensions |
| **Mesh Sharding** | `model_config.mesh.axis_names` | `('fsdp','tp')` | Sharding axis strategy |
| **QLoRA** | `model_config.lora_config.weight_qtype` | `nf4` | Base weight quantization type |
| **QLoRA** | `model_config.lora_config.rank` | `16` | Rank ($r$) of low-rank adapter matrices |
| **QLoRA** | `model_config.lora_config.alpha` | `2.0` | Scaling factor ($\alpha$) |
| **QLoRA** | `model_config.lora_config.tile_size` | `256` | Block tile size for quantization |
| **Dataset** | `dataset_name` | `mtnt/en-fr` | Benchmark dataset identifier |
| **Optimizer** | `optimizer_config.opt_type` | `adamw` | Optimizer implementation |
| **Optimizer** | `optimizer_config.learning_rate` | `1e-5` | Learning rate for adapter updates |

Sources: [examples/sft/mtnt/run_gemma_2b.sh:18-55](), [examples/sft/mtnt/run_llama3.2_3b.sh:18-46]()

---

## Code Entities and File Locations

```mermaid
graph TB
    subgraph "CLI Entrypoints"
        PEFT_MAIN["tunix.cli.peft_main<br/>CLI Entrypoint"]
    end
    
    subgraph "Trainer Stack"
        PEFT_TRAINER["tunix.sft.peft_trainer<br/>PeftTrainer"]
        HOOKS["tunix.sft.hooks<br/>TrainingHooks & DataHooks"]
    end
    
    subgraph "Run Scripts"
        GEMMA_SH["examples/sft/mtnt/run_gemma_2b.sh"]
        LLAMA_SH["examples/sft/mtnt/run_llama3.2_3b.sh"]
    end
    
    GEMMA_SH --> PEFT_MAIN
    LLAMA_SH --> PEFT_MAIN
    PEFT_MAIN --> PEFT_TRAINER
    PEFT_TRAINER --> HOOKS
```

**Key File References:**
- Gemma 2B MTNT script: [examples/sft/mtnt/run_gemma_2b.sh:1-55]()
- Llama 3.2 3B MTNT script: [examples/sft/mtnt/run_llama3.2_3b.sh:1-46]()
- Training Hooks definition: [tunix/sft/hooks.py:25-77]()
- Model integration tests: [tests/smoke_tests/model_creation_test.py:72-126]()

Sources: [examples/sft/mtnt/run_gemma_2b.sh:1-55](), [tunix/sft/hooks.py:25-77]()

---

# Page: DPO Preference Optimization (Gemma3)

# DPO Preference Optimization (Gemma3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dpo_gemma.ipynb](examples/dpo_gemma.ipynb)
- [examples/grpo_gemma.ipynb](examples/grpo_gemma.ipynb)
- [examples/logit_distillation.ipynb](examples/logit_distillation.ipynb)
- [examples/model_load/from_safetensor_load/gemma2_model_load.ipynb](examples/model_load/from_safetensor_load/gemma2_model_load.ipynb)
- [examples/model_load/from_safetensor_load/gemma3_model_load.ipynb](examples/model_load/from_safetensor_load/gemma3_model_load.ipynb)
- [examples/qlora_gemma.ipynb](examples/qlora_gemma.ipynb)
- [examples/vl_dpo_gemma3.ipynb](examples/vl_dpo_gemma3.ipynb)
- [scripts/forward_pass_logit_checker.py](scripts/forward_pass_logit_checker.py)
- [tunix/tests/lora_params_test_base.py](tunix/tests/lora_params_test_base.py)

</details>



## Purpose and Scope

This page provides a practical technical guide for Direct Preference Optimization (DPO) and Vision-Language DPO (VL-DPO) training using Gemma3 models within the Tunix framework. It outlines the end-to-end workflow from preference dataset ingestion and image processing for VLMs to model training via `tunix.sft.dpo_trainer.DPOTrainer`, configuration management with `DPOTrainingConfig`, and evaluation [examples/dpo_gemma.ipynb](), [examples/vl_dpo_gemma3.ipynb]().

---

## Overview of DPO and Vision-Language DPO Training

Direct Preference Optimization aligns language and vision-language models to human preferences using preference pairs (`prompt`, `chosen`, `rejected`) without requiring an explicit reward model. Tunix extends this capability to multimodal models like Gemma3-4B-IT by handling interleaved image and text inputs through `tunix.processors.image_processor` [examples/vl_dpo_gemma3.ipynb]().

```mermaid
graph TB
    subgraph "Data Pipeline"
        RawData["Raw Dataset<br/>(datasets.load_dataset)"]
        ImgProc["Image Processor<br/>tunix.processors.image_processor"]
        Tokenizer["TokenizerAdapter<br/>tokenizer_lib"]
        DataInput["DataInput / TrainingInput<br/>tunix.sft.dpo_trainer"]
    end
    
    subgraph "Model Components"
        BaseModel["Gemma3 Model<br/>tunix.models.gemma3.model"]
        Safetensors["Params Loader<br/>tunix.models.gemma3.params"]
        LoRAProvider["LoRA Adaptation<br/>qwix.LoraProvider"]
    end
    
    subgraph "Training Engine"
        DPOTrainer["DPOTrainer<br/>tunix.sft.dpo_trainer.DPOTrainer"]
        DPOConfig["DPOTrainingConfig<br/>tunix.sft.dpo_trainer.DPOTrainingConfig"]
        OptaxOptimizer["Optimizer<br/>optax.adamw"]
    end
    
    RawData --> ImgProc
    ImgProc --> Tokenizer
    Tokenizer --> DataInput
    
    BaseModel --> Safetensors
    Safetensors --> LoRAProvider
    LoRAProvider --> DPOTrainer
    
    DataInput --> DPOTrainer
    DPOConfig --> DPOTrainer
    OptaxOptimizer --> DPOTrainer
    
    style DPOTrainer fill:#f5f5f5
    style ImgProc fill:#f5f5f5
    style LoRAProvider fill:#f5f5f5
```
**Title:** DPO Code Entity Architecture
Sources: [examples/dpo_gemma.ipynb](), [examples/vl_dpo_gemma3.ipynb]()

---

## Vision-Language DPO Data Pipeline

For multimodal preference optimization (e.g., Gemma3-4B-IT), preference pairs include image assets alongside text prompts. The image processor handles resizing and normalization before tokenization.

```mermaid
graph LR
    subgraph "Multimodal Input"
        ImageFile["PIL.Image.Image"]
        TextPrompt["Prompt & Response Pairs"]
    end
    
    subgraph "Processing Code Space"
        ImageProc["image_processor_lib.ImageProcessor"]
        Tokenizer["tokenizer_adapter.TokenizerAdapter"]
    end
    
    subgraph "Training Tensors"
        PixelValues["Vision Embeddings / Pixel Tensors"]
        TokenIDs["Prompt/Chosen/Rejected Input IDs"]
        TrainingInput["TrainingInput Batch"]
    end
    
    ImageFile --> ImageProc
    TextPrompt --> Tokenizer
    ImageProc --> PixelValues
    Tokenizer --> TokenIDs
    PixelValues --> TrainingInput
    TokenIDs --> TrainingInput
    
    style ImageProc fill:#f5f5f5
    style TrainingInput fill:#f5f5f5
```
**Title:** Vision-Language DPO Data Flow
Sources: [examples/vl_dpo_gemma3.ipynb]()

---

## Configuration and Hyperparameters

DPO training configuration utilizes `DPOTrainingConfig` combined with optimizer settings from `optax` and sharding topologies via JAX meshes [examples/dpo_gemma.ipynb](), [examples/vl_dpo_gemma3.ipynb]().

```python
from tunix.sft.dpo.dpo_trainer import DPOTrainer, DPOTrainingConfig, TrainingInput

config = DPOTrainingConfig(
    max_steps=5000,
    learning_rate=5e-6,
    beta=0.1,
    max_grad_norm=0.1,
    batch_size=1,
)
```

Sources: [examples/vl_dpo_gemma3.ipynb]()

---

## Training Execution

The training loop instantiates `DPOTrainer` with a policy model and a reference model, executing forward passes to compute log-likelihood ratios for chosen and rejected responses [examples/dpo_gemma.ipynb](), [examples/vl_dpo_gemma3.ipynb]().

Sources: [examples/dpo_gemma.ipynb](), [examples/vl_dpo_gemma3.ipynb]()

---

# Page: Knowledge Distillation (Gemma 7B to 2B)

# Knowledge Distillation (Gemma 7B to 2B)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dpo_gemma.ipynb](examples/dpo_gemma.ipynb)
- [examples/grpo_gemma.ipynb](examples/grpo_gemma.ipynb)
- [examples/logit_distillation.ipynb](examples/logit_distillation.ipynb)
- [examples/model_load/from_safetensor_load/gemma2_model_load.ipynb](examples/model_load/from_safetensor_load/gemma2_model_load.ipynb)
- [examples/model_load/from_safetensor_load/gemma3_model_load.ipynb](examples/model_load/from_safetensor_load/gemma3_model_load.ipynb)
- [examples/qlora_gemma.ipynb](examples/qlora_gemma.ipynb)
- [scripts/forward_pass_logit_checker.py](scripts/forward_pass_logit_checker.py)
- [tests/distillation/distillation_trainer_test.py](tests/distillation/distillation_trainer_test.py)
- [tests/distillation/strategies/logit_test.py](tests/distillation/strategies/logit_test.py)
- [tunix/distillation/distillation_trainer.py](tunix/distillation/distillation_trainer.py)
- [tunix/distillation/strategies/base_strategy.py](tunix/distillation/strategies/base_strategy.py)
- [tunix/distillation/strategies/logit.py](tunix/distillation/strategies/logit.py)
- [tunix/tests/lora_params_test_base.py](tunix/tests/lora_params_test_base.py)

</details>



## Purpose and Scope

This page provides a technical guide to performing knowledge distillation using Tunix, specifically detailing logit-based model compression from a Gemma 7B teacher model to a Gemma 2B student model. It outlines model loading, dataset configuration, the `LogitStrategy` abstraction, and execution via `DistillationTrainer` based on `examples/logit_distillation.ipynb` and underlying framework modules.

Sources: [examples/logit_distillation.ipynb:1-493](), [tunix/distillation/distillation_trainer.py:1-170]()

---

## Workflow Overview

The distillation pipeline coordinates teacher and student models across a distributed JAX mesh, computing a combined loss containing temperature-scaled Kullback-Leibler (KL) divergence and cross-entropy task loss.

```mermaid
graph TB
    subgraph "Model Acquisition Space"
        Kaggle["kagglehub.model_download"]
        Teacher7B["Gemma7BTeacher<br/>google/gemma/flax/1.1-7b-it"]
        Student2B["Gemma2BStudent<br/>google/gemma/flax/1.1-2b-it"]
    end
    
    subgraph "Code Entity Space"
        Trainer["DistillationTrainer<br/>tunix.distillation.distillation_trainer.DistillationTrainer"]
        Strategy["LogitStrategy<br/>tunix.distillation.strategies.logit.LogitStrategy"]
        Base["BaseStrategy<br/>tunix.distillation.strategies.base_strategy.BaseStrategy"]
        ForwardFn["model_forward_fn"]
        LabelsFn["labels_fn"]
    end
    
    Kaggle --> Teacher7B
    Kaggle --> Student2B
    Teacher7B --> Trainer
    Student2B --> Trainer
    Strategy --> Trainer
    Base --> Strategy
    ForwardFn --> Strategy
    LabelsFn --> Strategy

    subgraph "Execution Space"
        Mesh["jax.make_mesh"]
        TrainLoop["trainer.train()"]
        Sampler["sampler_lib.Sampler"]
    end
    
    Mesh --> Trainer
    Trainer --> TrainLoop
    TrainLoop --> Sampler
```

Sources: [examples/logit_distillation.ipynb:1-493](), [tunix/distillation/distillation_trainer.py:41-170](), [tunix/distillation/strategies/logit.py:27-169]()

---

## Model Loading and Checkpoint Management

### Downloading and Saving Checkpoints

Because loading both full models simultaneously into TPU HBM exceeds memory limits, models are initially fetched via `kagglehub`, loaded into CPU memory, converted into standard checkpoints, and then released.

```mermaid
sequenceDiagram
    participant User as "UserScript"
    participant KHub as "kagglehub"
    participant CPU as "jax.default_device(cpu)"
    participant Params as "params_lib"
    participant Disk as "Disk Checkpoint"
    
    User->>KHub: model_download()
    KHub-->>User: local_path
    User->>CPU: jax.default_device(cpu)
    User->>Params: load_and_format_params()
    Params-->>User: raw_params
    User->>Disk: ocp.StandardCheckpointer.save()
    Note over User,Disk: Free memory via gc.collect()
```

Sources: [examples/logit_distillation.ipynb:165-200]()

### Sharded Model Allocation

After saving to local disk checkpoints, models are restored using sharding constraints defined by the JAX device mesh `[(1, 8), ("fsdp", "tp")]` [examples/logit_distillation.ipynb:125]():

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1 | Abstract Shape Evaluation | `nnx.eval_shape` [examples/logit_distillation.ipynb:220-225]() |
| 2 | Named Sharding Generation | `nnx.get_named_sharding` [examples/logit_distillation.ipynb:226-230]() |
| 3 | Checkpoint Restoration | `ocp.StandardCheckpointer().restore` [examples/logit_distillation.ipynb:235-245]() |
| 4 | Parameter Graph Merging | `nnx.merge` [examples/logit_distillation.ipynb:246-250]() |

Sources: [examples/logit_distillation.ipynb:220-260]()

---

## Data Pipeline Configuration

Training data is tokenized and batched via the dataset utilities [examples/logit_distillation.ipynb:119-138](). The `TrainingInput` dataclass structured in `distillation_trainer.py` carries input tokens, masks, and precomputed or lazily evaluated teacher outputs.

```mermaid
graph LR
    subgraph "Dataset Space"
        MTNT["datasets.load_dataset('mtnt')"]
        Tokenizer["tokenizer_lib.Tokenizer"]
    end
    
    subgraph "Data Pipeline Space"
        CreateDS["data_lib.create_datasets"]
        TrainInput["TrainingInput<br/>tunix.distillation.distillation_trainer.TrainingInput"]
    end
    
    MTNT --> CreateDS
    Tokenizer --> CreateDS
    CreateDS --> TrainInput
```

Sources: [examples/logit_distillation.ipynb:119-138](), [tunix/distillation/distillation_trainer.py:34-40]()

---

## LogitStrategy Configuration

The `LogitStrategy` class inherits from `BaseStrategy` [tunix.distillation.strategies.base_strategy.BaseStrategy]() and calculates a composite loss balancing temperature-scaled KL divergence against cross-entropy task loss.

```mermaid
graph TB
    subgraph "Strategy Architecture"
        BaseStrat["BaseStrategy<br/>tunix.distillation.strategies.base_strategy.BaseStrategy"]
        LogitStrat["LogitStrategy<br/>tunix.distillation.strategies.logit.LogitStrategy"]
    end
    
    subgraph "Computation Pipeline"
        StudentOutputs["student_output<br/>Logits"]
        TeacherOutputs["teacher_output<br/>Logits"]
        Labels["labels<br/>One-Hot Targets"]
        
        TempScale["Temperature Scaling<br/>s_logits / temperature"]
        Softmax["Softmax & LogSoftmax"]
        KLLoss["optax.kl_divergence * (T^2)"]
        TaskLoss["optax.softmax_cross_entropy"]
        Combined["combined_loss = alpha * distill + (1 - alpha) * task"]
    end

    BaseStrat --> LogitStrat
    LogitStrat --> StudentOutputs
    LogitStrat --> TeacherOutputs
    LogitStrat --> Labels
    StudentOutputs --> TempScale
    TeacherOutputs --> TempScale
    TempScale --> Softmax
    Softmax --> KLLoss
    StudentOutputs --> TaskLoss
    Labels --> TaskLoss
    KLLoss --> Combined
    TaskLoss --> Combined
```

### Core Functions in Logit Strategy

- **`compute_loss`**: Computes the weighted combination of soft distillation loss and hard label cross-entropy loss [tunix/distillation/strategies/logit.py:94-169]().
- **`compute_eval_loss`**: Evaluates student performance using pure cross-entropy loss against ground truth labels without invoking the teacher model [tunix/distillation/strategies/logit.py:69-92]().
- **Top-K Filtering**: If `distill_top_k > 0`, logits are filtered to the top-k indices to reduce memory overhead and ignore noise in the tail of the distribution [tunix/distillation/strategies/logit.py:117-130]().

Sources: [tunix/distillation/strategies/base_strategy.py:34-154](), [tunix/distillation/strategies/logit.py:27-169]()

---

## Training Execution

The `DistillationTrainer` subclass overrides `PeftTrainer` to manage two models simultaneously: the student model (which receives gradient updates) and the teacher model (whose parameters are frozen and wrapped with `jax.lax.stop_gradient`) [tunix/distillation/distillation_trainer.py:41-121]().

```mermaid
graph TB
    subgraph "Trainer Control Flow"
        TrainerInit["DistillationTrainer.__init__<br/>tunix.distillation.distillation_trainer.DistillationTrainer"]
        PrepareInputs["_prepare_inputs()<br/>Computes teacher outputs"]
        GetTrainLoss["get_train_loss()<br/>Delegates to LogitStrategy"]
        Standardize["_standardize_loss_output()<br/>Returns (loss, metrics)"]
    end
    
    TrainerInit --> PrepareInputs
    PrepareInputs --> GetTrainLoss
    GetTrainLoss --> Standardize
```

Sources: [tunix/distillation/distillation_trainer.py:41-170]()

---

## Evaluation and Inference

Following training completion, the checkpointed student parameters are loaded into a generation pipeline using `sampler_lib.Sampler` [examples/logit_distillation.ipynb:432-442]().

```mermaid
graph LR
    subgraph "Inference Pipeline"
        StudentModel["Trained Student Model"]
        Tokenizer["tokenizer_lib.Tokenizer"]
        Sampler["sampler_lib.Sampler<br/>tunix.generate.sampler.Sampler"]
        Output["SamplerOutput<br/>Generated Translations"]
    end
    
    StudentModel --> Sampler
    Tokenizer --> Sampler
    Sampler --> Output
```

Sources: [examples/logit_distillation.ipynb:432-470]()

---

# Page: Agentic Examples: DeepSWE, DeepScaleR, FrozenLake

# Agentic Examples: DeepSWE, DeepScaleR, FrozenLake

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/deepscaler/math_eval_nb.py](examples/deepscaler/math_eval_nb.py)
- [examples/deepswe/action_guard.py](examples/deepswe/action_guard.py)
- [examples/deepswe/eval_deepswe.py](examples/deepswe/eval_deepswe.py)
- [examples/deepswe/guarded_swe_env.py](examples/deepswe/guarded_swe_env.py)
- [examples/deepswe/swe_agent.py](examples/deepswe/swe_agent.py)
- [examples/deepswe/system_prompts.py](examples/deepswe/system_prompts.py)
- [examples/frozenlake/agent.py](examples/frozenlake/agent.py)
- [examples/frozenlake/configs/gemma4_e2b.yaml](examples/frozenlake/configs/gemma4_e2b.yaml)
- [examples/frozenlake/data.py](examples/frozenlake/data.py)
- [examples/frozenlake/env.py](examples/frozenlake/env.py)
- [examples/frozenlake/run_gemma4_e2b.sh](examples/frozenlake/run_gemma4_e2b.sh)
- [examples/frozenlake/train_frozenlake.py](examples/frozenlake/train_frozenlake.py)
- [examples/frozenlake/train_frozenlake_qwen3.py](examples/frozenlake/train_frozenlake_qwen3.py)
- [tests/utils/math_utils_test.py](tests/utils/math_utils_test.py)
- [tunix/utils/math_rewards.py](tunix/utils/math_rewards.py)
- [tunix/utils/math_utils.py](tunix/utils/math_utils.py)

</details>



This page documents the agentic example workloads implemented within the Tunix framework: the DeepSWE SWE-bench integration featuring failure-aware action guards and task-level parallel evaluation, the DeepScaleR math reasoning pipelines with robust answer extraction and grading, and the FrozenLake interactive grid environment demo trained using Agentic GRPO on single-host TPUs with models like Gemma4 and Qwen3.

---

## 1. DeepSWE: SWE-bench Integration & Action Guards

DeepSWE adapts Tunix's agentic RL and inference engine to software engineering tasks via SWE-bench. Because code editing agents frequently encounter repetitive syntax errors, non-unique search replacements, or infinite loops, Tunix provides a runtime policy layer (`ActionGuard`) integrated into a guarded environment (`GuardedSWEEnv`) [examples/deepswe/action_guard.py:1-17](), [examples/deepswe/guarded_swe_env.py:1-13]().

### Core Components and Implementation
*   **`ActionGuard` (`examples/deepswe/action_guard.py`)**: Sits between `agent.update_from_model()` and `env.step()`. It tracks consecutive failures and evaluates actions against safety rules [examples/deepswe/action_guard.py:86-104]().
    *   *Rule 1 (Repeated Failure)*: Blocks identical actions that previously resulted in a failure observation [examples/deepswe/action_guard.py:137-141]().
    *   *Rule 2 (Failure Transitions)*: Enforces state recovery (such as requiring a view or search tool call after a file-not-found or non-unique replacement error) [examples/deepswe/action_guard.py:143-147]().
    *   *Rule 3 (Consecutive Edit Failures)*: Caps failed editing attempts (`max_consecutive_edit_failures`), blocking further edits if exceeded [examples/deepswe/action_guard.py:35-36](), [examples/deepswe/action_guard.py:149-153]().
    *   *Rule 4 (Finish Preconditions)*: Optionally blocks `submit`/`finish` calls until edited files have been verified [examples/deepswe/action_guard.py:44-45](), [examples/deepswe/action_guard.py:155-159]().
*   **`GuardedSWEEnv` (`examples/deepswe/guarded_swe_env.py`)**: Subclasses `SWEEnv` to inject the action guard during environment stepping. If `guard.evaluate(action)` returns `blocked=True`, the environment intercepts the step, bypasses backend execution, and immediately returns a synthetic failure observation with zero reward [examples/deepswe/guarded_swe_env.py:8-52]().
*   **Evaluation Pipeline (`examples/deepswe/eval_deepswe.py`)**: Leverages `RolloutOrchestrator` and `trajectory_collect_engine` to execute full agent trajectories concurrently across tasks up to `MAX_CONCURRENT` limits using backends like `vllm` or `sglang_jax` [examples/deepswe/eval_deepswe.py:17-44](), [examples/deepswe/eval_deepswe.py:84-85]().

```mermaid
graph TD
    A["SWEAgent"] -->|"update_from_model"| B["GuardedSWEEnv"]
    B -->|"_parse_action"| C{"Action Valid?"}
    C -->|"No"| D["Inject Missing-Call Observation"]
    C -->|"Yes"| E["ActionGuard.evaluate"]
    E -->|"Blocked"| F["Inject Guard Verdict Message"]
    E -->|"Allowed"| G["SWEEnv._step_impl"]
    G -->|"Record Outcome"| H["ActionGuard.record_outcome"]
```
*Sources: [examples/deepswe/action_guard.py:86-162](), [examples/deepswe/guarded_swe_env.py:8-52](), [examples/deepswe/eval_deepswe.py:75-87]()*

---

## 2. DeepScaleR: Math Reasoning Training and Evaluation

The DeepScaleR workload focuses on long-form chain-of-thought math reasoning (evaluated on datasets like Math500 and AIME). Tunix provides specialized parsing, reward functions, and verification utilities to grade complex LaTeX math solutions.

### Core Components and Implementation
*   **Robust Answer Extraction (`examples/deepscaler/math_eval_nb.py`)**: The `extract_answer_robust` function extracts answers enclosed in LaTeX `\boxed{...}` tags, managing nested braces, missing backslashes, and trailing terminal punctuation [examples/deepscaler/math_eval_nb.py:70-133]().
*   **Math Evaluation and Grading (`tunix/utils/math_utils.py`)**: Provides normalization helpers (`mathd_normalize_answer`), LaTeX-to-text converters (`_parse_latex`), and symbolic verification through SymPy (`_sympy_parse`) combined with numerical checks [examples/tunix/utils/math_utils.py:25-210]().
*   **Reward Plugin (`tunix/utils/math_rewards.py`)**: Registered under the `@reward.register("deepscaler_math")` decorator, `math_reward` processes batched prompts and completions, strips thought delimiters (`</think>`), extracts model answers, and compares them against ground truths using mathd, SymPy, and special handling graders [examples/tunix/utils/math_rewards.py:26-107]().

```mermaid
graph TD
    A["Completions List"] --> B["math_reward"]
    B --> C["Split thought_delimiter_end"]
    C --> D["math_utils.extract_answer"]
    D --> E["Extract Ground Truths"]
    E --> F{"Grade Match?"}
    F -->|"mathd / sympy / special"| G["Reward = 1.0"]
    F -->|"Mismatch / None"| H["Reward = 0.0"]
```
*Sources: [examples/deepscaler/math_eval_nb.py:70-133](), [tunix/utils/math_utils.py:25-210](), [tunix/utils/math_rewards.py:26-106]()*

---

## 3. FrozenLake: Agentic Environment Demo with Gemma4/Qwen3

FrozenLake is an interactive grid environment demo demonstrating multi-turn agentic reinforcement learning via Group Relative Policy Optimization (GRPO) on single-host TPU architectures.

### Core Components and Implementation
*   **Environment Configuration & Dataset (`examples/frozenlake/data.py`)**: Dynamically generates or loads train and test parquet datasets containing environment parameters (`seed`, grid `size`, slip probability `p`) [examples/frozenlake/data.py:31-124]().
*   **Environment & Agent (`examples/frozenlake/env.py`, `examples/frozenlake/agent.py`)**: Wraps Gymnasium's FrozenLake environment into Tunix's agentic environment abstraction, paired with an LLM agent configured for multi-turn prompt loops [examples/frozenlake/train_frozenlake.py:77-78]().
*   **Training Recipes & YAML Configs (`examples/frozenlake/train_frozenlake.py`, `examples/frozenlake/configs/gemma4_e2b.yaml`)**:
    *   Executes GRPO training on Gemma4-2B (`examples/frozenlake/train_frozenlake.py`) or Qwen3-8B (`examples/frozenlake/train_frozenlake_qwen3.py`) [examples/frozenlake/train_frozenlake.py:1-24](), [examples/frozenlake/train_frozenlake_qwen3.py:1-7]().
    *   Configures optimizer parameters (AdamW with adapted $\beta_2=0.95$), rollout engine (`vllm`), sequence-mean token-mean loss aggregation (`gspo-token`), and low-variance KL loss [examples/frozenlake/configs/gemma4_e2b.yaml:71-148]().
*   **Shell Entrypoint (`examples/frozenlake/run_gemma4_e2b.sh`)**: Installs package extras (`pip install -e .[frozenlake]`) and invokes `tunix.cli.grpo_main` with base agentic configs overridden by `examples/frozenlake/configs/gemma4_e2b.yaml` [examples/frozenlake/run_gemma4_e2b.sh:16-33]().

```mermaid
graph TD
    A["run_gemma4_e2b.sh"] --> B["tunix.cli.grpo_main"]
    B --> C["gemma4_e2b.yaml Config"]
    C --> D["FrozenLakeEnv DataModule"]
    C --> E["GRPOLearner & RLCluster"]
    E --> F["vllm Rollout Engine"]
    F --> G["FrozenLakeAgent Multi-Turn Execution"]
```
*Sources: [examples/frozenlake/run_gemma4_e2b.sh:16-33](), [examples/frozenlake/configs/gemma4_e2b.yaml:45-148](), [examples/frozenlake/train_frozenlake.py:67-79]() *

---

## 4. Architecture & Data Flow Diagrams

The following diagrams bridge natural language concepts to their concrete code entities across the DeepSWE, DeepScaleR, and FrozenLake pipelines.

### Agentic Loop and Guarded Execution

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Agent Action Text"]
        B["Environment Observation"]
    end

    subgraph "CodeEntitySpace"
        C["GuardedSWEEnv._step_impl"] --> D["ActionGuard.evaluate"]
        D -->|"Blocked"| E["GuardVerdict"]
        D -->|"Allowed"| F["SWEEnv._step_impl"]
        F --> G["ActionGuard.record_outcome"]
    end

    A --> C
    E --> B
    G --> B
```
*Sources: [examples/deepswe/action_guard.py:120-171](), [examples/deepswe/guarded_swe_env.py:19-52]()*

### Math Reward Evaluation Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Model Completion / LaTeX Solution"]
        B["Ground Truth Answer"]
    end

    subgraph "CodeEntitySpace"
        C["tunix.utils.math_rewards.math_reward"] --> D["math_utils.extract_answer"]
        D --> E["math_utils.grade_answer_mathd"]
        D --> F["math_utils.grade_answer_sympy"]
        E --> G["Reward Value Output"]
        F --> G
    end

    A --> C
    B --> C
```
*Sources: [tunix/utils/math_rewards.py:26-106](), [tunix/utils/math_utils.py:25-210]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/agentic_rl.md](docs/agentic_rl.md)
- [docs/algorithms.md](docs/algorithms.md)
- [docs/api/api_distillation.rst](docs/api/api_distillation.rst)
- [docs/api/api_generation.rst](docs/api/api_generation.rst)
- [docs/api/api_rl.rst](docs/api/api_rl.rst)
- [docs/api/api_sft.rst](docs/api/api_sft.rst)
- [docs/code-of-conduct.md](docs/code-of-conduct.md)
- [docs/design.md](docs/design.md)
- [docs/intro.md](docs/intro.md)
- [docs/models.md](docs/models.md)
- [docs/performance.md](docs/performance.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/rollout.md](docs/rollout.md)
- [scripts/setup_notebook_tpu_single_host.sh](scripts/setup_notebook_tpu_single_host.sh)
- [tests/experimental/orchestrator/batch_assembly_test.py](tests/experimental/orchestrator/batch_assembly_test.py)
- [tests/experimental/orchestrator/orchestrator_test.py](tests/experimental/orchestrator/orchestrator_test.py)
- [tests/experimental/orchestrator/rl_program_test.py](tests/experimental/orchestrator/rl_program_test.py)
- [tests/experimental/rollout/router_replay_end_to_end_test.py](tests/experimental/rollout/router_replay_end_to_end_test.py)
- [tests/rl/grpo/grpo_learner_test.py](tests/rl/grpo/grpo_learner_test.py)
- [tests/rl/ppo/ppo_helpers_test.py](tests/rl/ppo/ppo_helpers_test.py)
- [tests/rl/ppo/ppo_learner_test.py](tests/rl/ppo/ppo_learner_test.py)
- [tests/rl/rl_cluster_test.py](tests/rl/rl_cluster_test.py)
- [tests/rl/rl_learner_test.py](tests/rl/rl_learner_test.py)
- [tests/rl/rl_utils_test.py](tests/rl/rl_utils_test.py)
- [tunix/experimental/docs/orchestrator_plan_v2.md](tunix/experimental/docs/orchestrator_plan_v2.md)
- [tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py](tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py)
- [tunix/experimental/orchestrator/batch_assembly.py](tunix/experimental/orchestrator/batch_assembly.py)
- [tunix/experimental/orchestrator/orchestrator.py](tunix/experimental/orchestrator/orchestrator.py)
- [tunix/experimental/orchestrator/rl_program.py](tunix/experimental/orchestrator/rl_program.py)
- [tunix/experimental/orchestrator/simple_orchestrator_nb.py](tunix/experimental/orchestrator/simple_orchestrator_nb.py)
- [tunix/models/gemma/model.py](tunix/models/gemma/model.py)
- [tunix/models/gemma3/model.py](tunix/models/gemma3/model.py)
- [tunix/models/llama3/model.py](tunix/models/llama3/model.py)
- [tunix/models/qwen2/model.py](tunix/models/qwen2/model.py)
- [tunix/models/qwen3/model.py](tunix/models/qwen3/model.py)
- [tunix/rl/grpo/grpo_learner.py](tunix/rl/grpo/grpo_learner.py)
- [tunix/rl/ppo/ppo_learner.py](tunix/rl/ppo/ppo_learner.py)
- [tunix/rl/rl_cluster.py](tunix/rl/rl_cluster.py)
- [tunix/rl/rl_learner.py](tunix/rl/rl_learner.py)
- [tunix/rl/utils.py](tunix/rl/utils.py)

</details>



## Purpose and Scope
This page defines codebase-specific terms, abbreviations, domain jargon, and key architectural concepts used across the Tunix library. It serves as a centralized reference for developers navigating the codebase, linking natural language descriptions directly to their corresponding implementations, classes, and modules.

---

## 1. Reinforcement Learning & Algorithm Terminology

- **GRPO (Group Relative Policy Optimization)**: A reinforcement learning algorithm that removes the need for a separate critic/value network by generating multiple response completions per prompt and normalizing rewards within the group to compute relative advantages. Implemented by `GRPOLearner` in `[tunix/rl/grpo/grpo_learner.py:133-143]()`.
- **PPO (Proximal Policy Optimization)**: An actor-critic reinforcement learning method utilizing clipped surrogate objectives and value function fitting. Managed via actor-critic architectures in `[tunix/rl/ppo/ppo_learner.py:1]()`.
- **DAPO (Direct Alignment via Preference Optimization)**: An optimization paradigm aligning LLM outputs directly against preference data without explicit reward modeling [README.md:54-55]().
- **TIS (Truncated Importance Sampling)**: A correction mechanism used when rollout-side log probabilities diverge from trainer-side log probabilities, bounding per-token correction weights to stabilize off-policy updates. Configured via `sampler_is` and `sampler_is_threshold` in `[tunix/rl/grpo/grpo_learner.py:80-84]().`
- **Staleness (`max_staleness`)**: The maximum allowed version lag between the current active policy on the trainer and the policy version used by rollout workers to generate historical trajectories. Managed in `[tunix/experimental/orchestrator/rl_program.py:109-173]()` and `[tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py:129-138]()`.

Sources: `[tunix/rl/grpo/grpo_learner.py:47-143]()`, `[tunix/experimental/orchestrator/rl_program.py:108-173]()`, `[README.md:48-57]()`

---

## 2. Distributed Parallelism & Sharding

- **FSDP (Fully Sharded Data Parallel)**: A distributed training strategy where model parameters, gradients, and optimizer states are sharded across a device mesh, gathering them on-the-fly during forward and backward passes. Defined in sharding configurations such as `[tunix/models/qwen3/model.py:137-160]()`.
- **TP (Tensor Parallelism)**: Sharding individual weight tensors and matrix multiplications across multiple devices (e.g., along head or hidden dimensions). Configured in `[tunix/models/qwen3/model.py:141-158]()` and `[tunix/models/gemma3/model.py:71-90]()`.
- **SP (Sequence Parallelism)**: Sharding activation tensors along the sequence length dimension across a device mesh axis to reduce memory overhead during attention and feed-forward operations. Implemented in `[tunix/models/qwen3/model.py:137-140]()`.
- **Pathways**: Google's distributed framework integration enabling multi-host scaling across thousands of TPU/GPU devices for seamless orchestration [README.md:82-83]().

Sources: `[tunix/models/qwen3/model.py:117-160]()`, `[README.md:81-84]()`

---

## 3. Transformer Architecture & Layers

- **RoPE (Rotary Position Embedding)**: Position embedding scheme that rotates query and key vectors in complex planes based on their absolute positions. Configured via `rope_theta` parameters in `[tunix/models/qwen3/model.py:173]()` and `[tunix/models/llama3/model.py:96]()`.
- **GQA (Grouped-Query Attention)**: An attention mechanism variant where multiple query heads share a smaller number of key-value heads to reduce KV cache memory consumption. Controlled by `num_kv_heads` in `[tunix/models/qwen3/model.py:172]()` and `[tunix/models/llama3/model.py:95]()`.
- **Sequence Packing**: A technique that packs multiple variable-length sequences into a single fixed-length token tensor to maximize hardware utilization and prevent padding waste. Implemented via `BatchAssembler` subclasses in `[tunix/experimental/orchestrator/batch_assembly.py:1-100]()` and invoked in `[tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py:79-87]()`.

Sources: `[tunix/models/qwen3/model.py:162-174]()`, `[tunix/experimental/orchestrator/batch_assembly.py:1-100]()`

---

## 4. Infrastructure, Checkpointing, & Weight Synchronization

- **Rollout Engine (`RLEngine` / `AbstractRLEngine`)**: The core abstraction managing distributed actor, critic, reference, reward, and rollout models, coordinating weight sharing, memory layout, and trajectory generation. Defined in `[tunix/rl/rl_cluster.py:73-86]()` and extended in experimental orchestrators via `[tunix/experimental/orchestrator/rl_engine_interface.py:1-50]()`.
- **Raiden**: The weight synchronization subsystem responsible for pushing updated trainer weights to remote rollout workers during asynchronous training loops. Configured via `WeightSyncMode` in `[tunix/experimental/examples/math_gsm8k_dist/run_gsm8k_dist_grpo.py:140-148]()`.
- **Orbax (`ocp`)**: JAX's standard checkpointing and artifact management library used for robust saving and restoring of model weights and optimizer states across distributed meshes. Utilized in `[tests/rl/grpo/grpo_learner_test.py:33]()`.
- **MLPerf RCP**: Standard benchmarking metrics and logging utilities used for tracking training throughput and compliance.

Sources: `[tunix/rl/rl_cluster.py:73-158]()`, `[tests/rl/grpo/grpo_learner_test.py:30-35]()`

---

## Architecture-to-Code Mapping Diagrams

### Diagram 1: RL Training & Rollout System Entities
This diagram bridges natural language concepts (Actors, Rollout Engines, Learners) to their concrete codebase entities and files.

```mermaid
graph TD
    A["UserConcepts"] --> B["RLEngine"]
    A --> C["GRPOLearner"]
    A --> D["StandardRLProgram"]

    B --> E["tunix/rl/rl_cluster.py:73"]
    C --> F["tunix/rl/grpo/grpo_learner.py:133"]
    D --> G["tunix/experimental/orchestrator/rl_program.py:88"]

    subgraph "Code Entity Space"
        E
        F
        G
    end
```

Sources: `[tunix/rl/rl_cluster.py:73-86]`, `[tunix/rl/grpo/grpo_learner.py:133-143]`, `[tunix/experimental/orchestrator/rl_program.py:88-96]`

### Diagram 2: Weight Synchronization, Checkpointing, and Sharding Subsystems
This diagram connects domain concepts (Sharding, Weight Sync, Checkpointing) to their underlying modules and classes.

```mermaid
graph TD
    H["DomainConcepts"] --> I["ShardingConfig"]
    H --> J["RaidenSynchronizer"]
    H --> K["OrbaxCheckpointer"]

    I --> L["tunix/models/qwen3/model.py:118"]
    J --> M["tunix/experimental/weight_sync/weight_sync.py:1"]
    K --> N["tests/rl/grpo/grpo_learner_test.py:33"]

    subgraph "Code Entity Space"
        L
        M
        N
    end
```

Sources: `[tunix/models/qwen3/model.py:117-135]`, `[tests/rl/grpo/grpo_learner_test.py:30-35]`