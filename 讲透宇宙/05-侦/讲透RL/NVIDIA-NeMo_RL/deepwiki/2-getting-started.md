<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/RL · page 2 Getting Started · fetched 2026-11-13 -->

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

