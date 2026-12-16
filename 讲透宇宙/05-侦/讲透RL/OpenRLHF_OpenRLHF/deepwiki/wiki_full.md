# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)
- [version.txt](version.txt)

</details>



## Purpose and Scope

OpenRLHF is a high-performance, production-ready framework for Reinforcement Learning from Human Feedback (RLHF) [README.md:31-33](). This document outlines the framework's core architectural innovations, key components, and design philosophy, specifically focusing on the integration of Ray, vLLM, and DeepSpeed to enable scalable training for models exceeding 70B parameters [README.md:90-93]().

**Sources:** [README.md:31-33](), [README.md:90-93]()

---

## What is OpenRLHF

OpenRLHF is the first high-performance RLHF framework that combines a **Ray + vLLM distributed architecture** with a **unified agent-based design paradigm**. This architecture allows for seamless scaling across multi-node GPU clusters while maintaining a consistent interface for various RL algorithms and interaction modes [README.md:31-33]().

### Core Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Distributed Orchestration** | [Ray](https://github.com/ray-project/ray) | Efficient distributed scheduling; separates Actor, Reward, Reference, and Critic models across GPUs [README.md:90-92](). |
| **Inference Engine** | [vLLM](https://github.com/vllm-project/vllm) | High-throughput sample generation (80% of RLHF time) with Auto Tensor Parallelism (AutoTP) and Pipeline Parallelism (PP) [README.md:94-96](). |
| **Training Backend** | [DeepSpeed](https://github.com/microsoft/DeepSpeed) | Memory-efficient training via ZeRO-3, `deepcompile`, and RingAttention [README.md:97-99](). |
| **Model Interface** | [Transformers](https://github.com/huggingface/transformers) | Native integration for model loading, state management, and fine-tuning [README.md:100-102](). |

### Key Framework Features

*   **Hybrid Engine Scheduling**: All models and vLLM engines can share GPU resources, minimizing idle time and maximizing utilization via colocation strategies [README.md:90-93]().
*   **Unified Agent Paradigm**: Implements a "token-in-token-out" execution model that unifies generation and training, ensuring zero text-level mismatches [README.md:115-117]().
*   **Broad Algorithm Support**: Supports PPO, REINFORCE++, GRPO, and RLOO [README.md:42-42]().
*   **Multimodal & Multi-turn**: Supports Vision-Language Model (VLM) RLHF and multi-turn interactions where images can appear in both prompts and environment feedback [README.md:58-60]().
*   **Clean Architecture**: Refactored based on a "Single Controller" and "Unified Packing Samples" for improved code maintainability and training stability [README.md:66-67]().

**Sources:** [README.md:31-105](), [README.md:42-42](), [README.md:58-60](), [README.md:66-67]()

---

## System Architecture Overview

The following diagram maps the major components in OpenRLHF, associating system names with specific code entities:

### OpenRLHF Component Map
```mermaid
graph TB
    subgraph CLI["CLI Entry Points (openrlhf.cli)"]
        TrainSFT["train_sft.py"]
        TrainRM["train_rm.py"]
        TrainPPO["train_ppo_ray.py"]
        TrainDPO["train_dpo.py"]
    end
    
    subgraph Orchestrators["Trainer Layer (openrlhf.trainer)"]
        SFTTrainer["SFTTrainer"]
        RMTrainer["RewardModelTrainer"]
        PPOTrainer["PPOTrainer"]
        DPOTrainer["DPOTrainer"]
    end
    
    subgraph RayActors["Ray Actor Groups (openrlhf.trainer.ray.launcher)"]
        ActorGroup["RayActorGroup: PolicyModelActor"]
        CriticGroup["RayActorGroup: CriticModelActor"]
        RewardGroup["RayActorGroup: RewardModelActor"]
    end
    
    subgraph VLLMEngine["vLLM Inference (openrlhf.trainer.ray.vllm_engine)"]
        LLMRayActor["LLMRayActor: vllm.LLM"]
        SamplesGen["SamplesGenerator: dispatch_prompts()"]
    end
    
    subgraph Experience["Experience Pipeline"]
        ExpMaker["RemoteExperienceMaker (launcher.py)"]
        AgentExec["AgentExecutorBase (openrlhf.utils.agent)"]
    end
    
    subgraph Training["DeepSpeed Training"]
        Strategy["DeepspeedStrategy (deepspeed_strategy.py)"]
        ActorPPO["ActorPPOTrainer (ppo_utils)"]
    end
    
    subgraph Models["Model Layer (openrlhf.models)"]
        Actor["Actor (actor.py)"]
        RewardModel["get_llm_for_sequence_regression (model.py)"]
    end
    
    TrainSFT --> SFTTrainer
    TrainPPO --> PPOTrainer
    
    PPOTrainer --> SamplesGen
    PPOTrainer --> AgentExec
    SamplesGen --> LLMRayActor
    AgentExec --> ExpMaker
    
    ExpMaker --> ActorGroup
    ExpMaker --> CriticGroup
    
    ActorGroup --> ActorPPO
    Strategy --> ActorPPO
    
    SFTTrainer --> Actor
    ActorPPO --> Actor
    ActorPPO -. "weight sync" .-> LLMRayActor
```

**Core component responsibilities:**

| Component | Module Path | Primary Class/Function | Purpose |
|-----------|-------------|------------------------|---------|
| **PPOTrainer** | `openrlhf.trainer.ppo_trainer` | `PPOTrainer` | Orchestrates distributed RL loop: rollout → experience → training [README.md:151-154](). |
| **AgentExecutorBase** | `openrlhf.utils.agent` | `AgentExecutorBase` | Core interface for unified token-in-token-out execution [README.md:121-125](). |
| **RemoteExperienceMaker** | `openrlhf.trainer.ray.launcher` | `RemoteExperienceMaker` | Handles distributed reward computation and advantage estimation [README.md:138-146](). |
| **LLMRayActor** | `openrlhf.trainer.ray.vllm_engine` | `LLMRayActor` | Manages vLLM engine lifecycle and handles weight updates from the training Actor [README.md:94-96](). |
| **DeepspeedStrategy** | `openrlhf.trainer.deepspeed_strategy` | `DeepspeedStrategy` | Abstraction for DeepSpeed initialization, model saving, and distributed communication [README.md:97-99](). |

**Sources:** [README.md:81-147](), [README.md:151-154]()

---

## Agent-Based Execution Paradigm

OpenRLHF unifies all RLHF training through the `AgentExecutorBase` abstraction. This design ensures consistency across different interaction modes (single-turn vs multi-turn) and algorithms by treating the LLM as an agent interacting with an environment.

### Agent Execution Logic
```mermaid
graph TB
    Base["AgentExecutorBase (openrlhf.utils.agent)"]
    
    subgraph SingleTurn["Single-Turn Execution"]
        Single["SingleTurnExecutor"]
        StandardRLHF["Standard RLHF: --reward_pretrain"]
        CustomReward["Custom Reward: --remote_rm_url"]
    end
    
    subgraph MultiTurn["Multi-Turn Execution"]
        Multi["MultiTurnAgentExecutor"]
        AgentInst["AgentInstanceBase"]
        ExtEnv["User Logic: --agent_func_path"]
    end
    
    subgraph Algorithms["RL Algorithms (Decoupled)"]
        PPO["PPO"]
        REINFORCE["REINFORCE++"]
        GRPO["GRPO"]
        RLOO["RLOO"]
    end
    
    Base --> Single
    Base --> Multi
    
    Single --> StandardRLHF
    Single --> CustomReward
    
    Multi --> AgentInst
    AgentInst --> ExtEnv
    
    StandardRLHF -. "Consistent Token Trajectory" .-> Algorithms
    CustomReward -. "Consistent Token Trajectory" .-> Algorithms
    ExtEnv -. "Consistent Token Trajectory" .-> Algorithms
```

**Key Concepts:**
*   **Token-in-Token-out**: All sampling produces token-level trajectories, eliminating text-level mismatches during training [README.md:115-117]().
*   **Single-Turn**: Standard one-shot generation per prompt, used for typical RLHF tasks [README.md:127-134]().
*   **Multi-Turn**: Enables complex reasoning and interaction with external environments (e.g., OpenAI Agent Server) via `AgentInstanceBase`. This includes support for multi-turn VLM RL [README.md:58-60]().
*   **Unified Interface**: Switching between execution modes is handled via a unified API, allowing one-flag toggling between scenarios [README.md:115-117]().

**Sources:** [README.md:58-60](), [README.md:108-172]()

---

## Training Pipeline Flow

OpenRLHF supports both the traditional three-stage RLHF pipeline and modern direct preference alignment methods. The codebase uses "Unified Packing Samples" to ensure data consistency across the pipeline [README.md:66-67]().

### RLHF Pipeline Stages
```mermaid
graph LR
    subgraph Stage1["Stage 1: SFT"]
        SFTTrainer["SFTTrainer (sft_trainer.py)"]
        SFTModel["Actor Model"]
    end
    
    subgraph Stage2["Stage 2: RM Training"]
        RMTrainer["RewardModelTrainer (rm_trainer.py)"]
        RMModel["Reward Model"]
    end
    
    subgraph Stage3["Stage 3: RL Training"]
        PPOTrainer["PPOTrainer (ppo_trainer.py)"]
        RLHFModel["Aligned Actor"]
    end
    
    SFTModel --> RMTrainer
    SFTModel --> PPOTrainer
    RMModel --> PPOTrainer
    PPOTrainer --> RLHFModel
```

**Pipeline Components:**
1.  **SFT**: Supervised Fine-Tuning using `SFTTrainer` to establish a base policy [README.md:45-47]().
2.  **Reward Model**: Training a scalar reward model using `RewardModelTrainer` and preference datasets [README.md:45-47]().
3.  **RL Training**: Large-scale distributed alignment using `PPOTrainer` (or REINFORCE++, GRPO, RLOO) orchestrated by Ray [README.md:42-44](), [README.md:90-93]().
4.  **Direct Alignment**: Methods like DPO (`DPOTrainer`) that bypass explicit reward modeling [README.md:45-47]().

**Sources:** [README.md:42-47](), [README.md:66-67](), [README.md:90-93]()

---

## Design Philosophy

*   **Production-First**: Designed for high-performance training of models up to 70B+ parameters across multi-node clusters [README.md:90-94]().
*   **Modularity**: Components are decoupled; for example, `SFTTrainer` can run without Ray, while `PPOTrainer` leverages Ray for complex orchestration [README.md:45-47](), [README.md:90-93]().
*   **Extensibility**: The framework supports custom reward functions via `--remote_rm_url` and complex environment interactions via `--train.agent_func_path` [README.md:162-172]().
*   **Efficiency**: Optimizes the most time-consuming part of RLHF (generation) using vLLM and hybrid resource sharing (colocation of models and vLLM engines) [README.md:90-96]().
*   **Unified Samples**: Employs "Unified Packing Samples" for consistent data handling across the pipeline, improving stability and performance [README.md:66-67]().

**Sources:** [README.md:1-172](), [README.md:66-67]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dockerfile/Dockerfile](dockerfile/Dockerfile)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope
This page guides users through installing OpenRLHF and setting up the environment for training. It covers installation methods, core and optional dependencies, environment configuration, and distributed infrastructure initialization. 

As a parent page, this section provides a high-level overview of installation pathways. For comprehensive, step-by-step instructions on container configuration and package distribution, refer to the child pages:
- [Docker Installation](#2.1)
- [Package Building and Distribution](#2.2)

Sources: [setup.py:61-92](), [dockerfile/Dockerfile:1-27]()

---

## Installation Overview

OpenRLHF supports multiple installation methods depending on whether you prefer a fully containerized environment or a local installation via pip or source. The Docker-based approach is recommended for production and multi-node clusters because it encapsulates all critical dependencies, including precisely aligned PyTorch, vLLM, and FlashAttention binaries.

### Installation Strategy Diagram

```mermaid
graph TB
    subgraph "Installation_Methods"
        Docker["Docker Container<br/>(Recommended)<br/>nvcr.io/nvidia/pytorch:26.03-py3"]
        Pip["pip install openrlhf"]
        Source["Clone from GitHub<br/>pip install -e ."]
    end
    
    subgraph "Optional_Components_setup_py"
        VllmBase["vLLM 0.29.0<br/>openrlhf[vllm]"]
        VllmLatest["vLLM Latest<br/>openrlhf[vllm_latest]"]
        Ring["Ring Attention<br/>openrlhf[ring]"]
        Liger["Liger Kernel<br/>openrlhf[liger]"]
    end
    
    subgraph "Core_Dependencies"
        ReqTxt["requirements.txt<br/>deepspeed 0.19.5<br/>ray 2.55.0<br/>transformers 5.15.0"]
        Flash["flash-attn 2.8.3<br/>(Prebuilt Wheel)"]
    end
    
    Docker --> ReqTxt
    Docker --> Flash
    Pip --> ReqTxt
    Source --> ReqTxt
    
    Pip --> VllmBase
    Pip --> VllmLatest
    Pip --> Ring
    Pip --> Liger
    
    Source --> VllmBase
    Source --> VllmLatest
    Source --> Ring
    Source --> Liger
```
*Figure: OpenRLHF Installation Strategy and Component Dependencies*

Sources: [setup.py:75-81](), [dockerfile/Dockerfile:1-22](), [requirements.txt:5-26]()

---

## Docker Installation

Docker provides an isolated, pre-configured environment built on top of NVIDIA PyTorch containers. The Dockerfile utilizes `nvcr.io/nvidia/pytorch:26.03-py3` as a base image [dockerfile/Dockerfile:1](), cleans up conflicting packages [dockerfile/Dockerfile:17](), and installs pinned versions of `vLLM` (0.29.0), `DeepSpeed` (0.19.5), and `transformers` (5.15.0) [dockerfile/Dockerfile:19](). It also compiles `flash-attn 2.8.3` directly against the container's PyTorch ABI without isolation [dockerfile/Dockerfile:20-22]().

Container runtime permissions and user environment mapping are handled by `docker-entrypoint.sh` using `gosu` [dockerfile/Dockerfile:5-9, 24-27](). 

For detailed instructions on image building, multi-user container configuration, and development environment setup, see [Docker Installation](#2.1).

Sources: [dockerfile/Dockerfile:1-27]()

---

## Package Building and Source Installation

For custom development or integration into existing Python environments, OpenRLHF can be installed directly from source or via PyPI. The `setup.py` script automatically filters out non-source directories like `data`, `docs`, and `examples` during packaging [setup.py:65-71](). 

OpenRLHF also supports automated nightly builds and custom wheel tagging by evaluating the `OPENRLHF_BUILD_MODE` environment variable, which injects a development timestamp into the version string defined in `version.txt` [setup.py:9-39]().

For detailed instructions on building distribution wheels, nightly releases, and PyPI publishing, see [Package Building and Distribution](#2.2).

Sources: [setup.py:1-92]()

---

## Core and Optional Dependencies

OpenRLHF coordinates a specific set of core dependencies to deliver high-performance distributed reinforcement learning. These are defined across `requirements.txt` and `setup.py`.

| Dependency | Version Requirement | Purpose |
|-----------|---------------------|---------|
| `deepspeed` | `0.19.6` | ZeRO optimization and distributed training [requirements.txt:5]() |
| `ray[default]` | `2.55.0` | Actor-based distributed orchestration [requirements.txt:19]() |
| `transformers` | `5.15.0` | Model loading, tokenization, and architecture support [requirements.txt:26]() |
| `vllm` | `0.29.0` | High-throughput rollouts and inference acceleration [setup.py:77](), [dockerfile/Dockerfile:19]() |
| `flash-attn` | `2.8.3` | Memory-efficient attention kernels [requirements.txt:7](), [dockerfile/Dockerfile:22]() |

Additionally, optional feature groups can be installed via `setup.py` extras [setup.py:76-81]():
- `openrlhf[vllm]` and `openrlhf[vllm_latest]` for inference acceleration.
- `openrlhf[ring]` for Ring Attention support (`ring_flash_attn`) [setup.py:79]().
- `openrlhf[liger]` for Liger Kernel integration (`liger_kernel`) [setup.py:80]().

Sources: [requirements.txt:1-29](), [setup.py:75-81](), [dockerfile/Dockerfile:19-22]()

---

## Ray Cluster Setup and Distributed Initialization

Distributed PPO training in OpenRLHF relies heavily on Ray for cluster resource management, placement groups, and actor communication. Before launching training workloads across multiple nodes, the Ray runtime must be initialized on both head and worker nodes.

### Distributed Initialization Diagram

```mermaid
graph LR
    subgraph "Slurm_Allocation_Logic"
        HeadNode["HeadNode (node_1)"]
        WorkerNodes["WorkerNodes (node_i)"]
    end

    subgraph "Ray_Process_Management"
        RayHead["ray start --head<br/>(Port 6379)"]
        RayWorker["ray start --address<br/>(Connect to Head)"]
    end

    subgraph "Job_Submission"
        RaySubmit["ray job submit<br/>(localhost:8265)"]
        CLI["openrlhf.cli.train_ppo_ray"]
    end

    HeadNode --> RayHead
    WorkerNodes --> RayWorker
    RayWorker -.-> RayHead
    RayHead --> RaySubmit
    RaySubmit --> CLI
```
*Figure: Ray Cluster Initialization and Job Submission Workflow*

Sources: [requirements.txt:19]()

---

## Environment Variables

| Variable | Purpose |
|----------|---------|
| `OPENRLHF_BUILD_MODE` | Set to `nightly` to trigger nightly versioning and package naming suffixes [setup.py:12-39]() |

Sources: [setup.py:9-39]()

---

# Page: Docker Installation

# Docker Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dockerfile/Dockerfile](dockerfile/Dockerfile)
- [dockerfile/docker-entrypoint.sh](dockerfile/docker-entrypoint.sh)
- [examples/scripts/docker_run.sh](examples/scripts/docker_run.sh)
- [examples/scripts/nvidia_docker_install.sh](examples/scripts/nvidia_docker_install.sh)
- [examples/scripts/train_nonrl_slurm.sh](examples/scripts/train_nonrl_slurm.sh)
- [examples/scripts/train_ppo_ray_slurm.sh](examples/scripts/train_ppo_ray_slurm.sh)

</details>



## Purpose and Scope

This document details the Docker-based installation process for OpenRLHF, which is the **recommended installation method** for both development and production environments. Docker installation provides a pre-configured environment with all necessary dependencies including CUDA, PyTorch, vLLM, and Flash Attention already set up.

Sources: [dockerfile/Dockerfile:1-27](), [examples/scripts/docker_run.sh:1-8]()

---

## Overview

OpenRLHF uses Docker containers as the primary deployment mechanism to ensure consistent environments across development workstations and multi-node clusters. The Docker-based approach eliminates dependency conflicts and simplifies the setup of the complex stack required for RLHF training (CUDA, PyTorch, vLLM, DeepSpeed, Ray).

**OpenRLHF Container Architecture**
```mermaid
graph LR
    BaseImage["nvcr.io/nvidia/pytorch:26.03-py3"]
    Dockerfile["dockerfile/Dockerfile"]
    Entrypoint["dockerfile/docker-entrypoint.sh"]
    DevContainer["DevelopmentContainer"]
    
    BaseImage --> Dockerfile
    Dockerfile --> Entrypoint
    Entrypoint --> DevContainer
```
Sources: [dockerfile/Dockerfile:1-27](), [examples/scripts/docker_run.sh:1-8](), [dockerfile/docker-entrypoint.sh:1-25]()

---

## Host System Preparation

Before running OpenRLHF containers, the host system must have Docker and the NVIDIA Container Toolkit installed. The repository provides a utility script for this purpose.

### NVIDIA Docker Installation Script

The script `examples/scripts/nvidia_docker_install.sh` automates the following steps:
1. **Cleanup**: Removes old versions of Docker, Docker Engine, and Containerd [examples/scripts/nvidia_docker_install.sh:4-8]().
2. **Docker Install**: Installs the latest Docker engine via the official install script and enables the service [examples/scripts/nvidia_docker_install.sh:11-12]().
3. **NVIDIA Toolkit**: Configures the NVIDIA package repositories and installs `nvidia-container-toolkit` [examples/scripts/nvidia_docker_install.sh:14-22]().
4. **Runtime Configuration**: Configures the Docker daemon to use the NVIDIA runtime by default [examples/scripts/nvidia_docker_install.sh:23]().
5. **Permissions**: Adds the current user to the `docker` group to allow running containers without `sudo` [examples/scripts/nvidia_docker_install.sh:25-27]().

Sources: [examples/scripts/nvidia_docker_install.sh:1-28]()

---

## Base Image: NVIDIA PyTorch Container

OpenRLHF builds upon the official NVIDIA PyTorch container image `nvcr.io/nvidia/pytorch:26.03-py3`, which provides a high-performance foundation for distributed training.

This base image is specified in multiple locations to ensure consistency:
- **Dockerfile base**: [dockerfile/Dockerfile:1]()
- **Development script**: [examples/scripts/docker_run.sh:4]()

Sources: [dockerfile/Dockerfile:1](), [examples/scripts/docker_run.sh:4]()

---

## Dockerfile Structure

The OpenRLHF Dockerfile adds custom dependencies on top of the NVIDIA base image. The build process follows this sequence:

**Build Pipeline Logic**
```mermaid
graph TB
    Start["FROM nvcr.io/nvidia/pytorch:26.03-py3"]
    WorkDir["WORKDIR /app"]
    SystemPkgs["InstallSystemPackages"]
    Cleanup["UninstallConflictingPackages"]
    StackInstall["InstallTrainingStack"]
    FlashAttn["InstallFlashAttention"]
    Entrypoint["ConfigureEntrypoint"]
    
    Start --> WorkDir
    WorkDir --> SystemPkgs
    SystemPkgs --> Cleanup
    Cleanup --> StackInstall
    StackInstall --> FlashAttn
    FlashAttn --> Entrypoint
```
Sources: [dockerfile/Dockerfile:1-27]()

### System Package Installation

The Dockerfile installs essential system-level dependencies [dockerfile/Dockerfile:5-16]():

| Package Group | Purpose |
|--------------|---------|
| **gosu** | Enables running processes as non-root users inside containers [dockerfile/Dockerfile:7]() |
| **sudo** | Administrative privileges management [dockerfile/Dockerfile:11]() |
| **tzdata** | Timezone database for proper timestamp handling [dockerfile/Dockerfile:14]() |
| **build-essential, git** | Compilation tools for building Python packages [dockerfile/Dockerfile:16]() |
| **python3-dev, python3-pip** | Python development headers [dockerfile/Dockerfile:16]() |
| **OpenGL/X11 libraries** | `libopenexr-dev`, `libxi-dev`, `libglfw3-dev`, `libglew-dev`, etc. [dockerfile/Dockerfile:16]() |
| **libomp-dev** | OpenMP support for parallel computation [dockerfile/Dockerfile:16]() |
| **gdb** | Debugging support [dockerfile/Dockerfile:16]() |

Sources: [dockerfile/Dockerfile:5-16]()

### Dependency Cleanup and Installation

To avoid conflicts with the custom dependency versions required by OpenRLHF, the Dockerfile explicitly removes packages that come pre-installed in the base image [dockerfile/Dockerfile:17]():

```bash
pip uninstall xgboost transformer_engine torchao flash_attn pynvml opencv-python-headless -y
```

Then installs the specific versions needed to maintain a unified PyTorch/CUDA ABI across the training and rollout stacks [dockerfile/Dockerfile:18]():

1. **vLLM 0.29.0, DeepSpeed 0.19.5, Transformers 5.15.0** [dockerfile/Dockerfile:19]().
2. **Flash Attention 2.8.3** [dockerfile/Dockerfile:22]() - Rebuilt after vLLM has installed its exact PyTorch dependency to ensure ABI compatibility [dockerfile/Dockerfile:20-21](). The build uses `MAX_JOBS=8` to cap memory usage during compilation [dockerfile/Dockerfile:22]().

Sources: [dockerfile/Dockerfile:17-22]()

### Entrypoint Configuration

The Dockerfile copies and configures `docker-entrypoint.sh` [dockerfile/Dockerfile:24-27]():

```dockerfile
COPY docker-entrypoint.sh .
RUN chmod a+x docker-entrypoint.sh
ENTRYPOINT ["/app/docker-entrypoint.sh"]
```

Sources: [dockerfile/Dockerfile:24-27]()

---

## Development Environment Setup

For local development, use the provided `docker_run.sh` script to launch an interactive container with proper volume mounts and GPU access.

**Development Container Launch Sequence**
```mermaid
graph TB
    Script["examples/scripts/docker_run.sh"]
    ProjectPath["CalculateProjectPath"]
    VolumeMounts["ConfigureVolumeMounts"]
    GPUAccess["EnableGPUAccess"]
    SHMSize["SetSharedMemory"]
    Launch["LaunchInteractiveBash"]
    
    Script --> ProjectPath
    ProjectPath --> VolumeMounts
    VolumeMounts --> GPUAccess
    GPUAccess --> SHMSize
    SHMSize --> Launch
```
Sources: [examples/scripts/docker_run.sh:1-8]()

### Script Configuration

The development script [examples/scripts/docker_run.sh:1-8]() uses these key Docker parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--runtime=nvidia` | NVIDIA Container Runtime | Enables GPU access inside the container [examples/scripts/docker_run.sh:6]() |
| `-it` | Interactive + TTY | Provides an interactive shell session [examples/scripts/docker_run.sh:6]() |
| `--rm` | Auto-remove | Cleans up container after exit [examples/scripts/docker_run.sh:6]() |
| `--shm-size="10g"` | 10 GB shared memory | Required for multi-process DataLoader and Ray [examples/scripts/docker_run.sh:6]() |
| `--cap-add=SYS_ADMIN` | System admin capability | Needed for certain debugging operations [examples/scripts/docker_run.sh:6]() |
| `-v $PROJECT_PATH:/openrlhf` | Volume mount | Maps local codebase to `/openrlhf` in container [examples/scripts/docker_run.sh:7]() |
| `-v $HOME/.cache:/root/.cache` | Volume mount | Persists HuggingFace/pip cache across sessions [examples/scripts/docker_run.sh:7]() |

Sources: [examples/scripts/docker_run.sh:1-8]()

---

## Entrypoint and User Configuration

The `docker-entrypoint.sh` script manages environment variables and user privileges.

The script checks for a `LOCAL_USER` environment variable [dockerfile/docker-entrypoint.sh:3](). If set to something other than `root`, it performs the following:

1. **User Creation**: Creates a new user with `LOCAL_USER_ID` (defaulting to 9001) [dockerfile/docker-entrypoint.sh:6-11]().
2. **Permissions**: Grants the user `sudo` access and adds them to the `root` group [dockerfile/docker-entrypoint.sh:12-13]().
3. **Password Setup**: Sets a default password "123" for the user [dockerfile/docker-entrypoint.sh:16]().
4. **Environment Setup**: Sets the `$HOME` directory and updates the `$PATH` [dockerfile/docker-entrypoint.sh:18-19]().
5. **Execution**: Uses `gosu` to execute the requested command as the specified user [dockerfile/docker-entrypoint.sh:25]().

If the user is `root`, it simply updates the `$PATH` to include `/root/.local/bin/` [dockerfile/docker-entrypoint.sh:21]().

Sources: [dockerfile/docker-entrypoint.sh:1-25]()

---

## Dependency Version Matrix

The following dependency versions are specifically configured for compatibility in the current environment:

| Dependency | Version | Installation Method | Source |
|------------|---------|-------------------|--------|
| **vLLM** | 0.29.0 | `pip install vllm==0.29.0` | [dockerfile/Dockerfile:19]() |
| **DeepSpeed** | 0.19.5 | `pip install deepspeed==0.19.5` | [dockerfile/Dockerfile:19]() |
| **Transformers** | 5.15.0 | `pip install transformers==5.15.0` | [dockerfile/Dockerfile:19]() |
| **Flash Attention** | 2.8.3 | `pip install flash-attn==2.8.3` | [dockerfile/Dockerfile:22]() |
| **Base Image** | 26.03-py3 | NVIDIA PyTorch Container | [dockerfile/Dockerfile:1]() |

Sources: [dockerfile/Dockerfile:1-22]()

---

# Page: Package Building and Distribution

# Package Building and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [version.txt](version.txt)

</details>



This document explains how OpenRLHF is packaged and distributed as a Python wheel, including build configuration, version management, dependency handling, custom wheel tagging, and quality control configurations.

For installation instructions using pre-built packages, see [Docker Installation](2.1). For deployment on compute clusters, see [Performance and Infrastructure](9.3).

## Package Build Configuration

OpenRLHF uses standard Python packaging tools (`setuptools` and `wheel`) to create distributable packages. The build process is configured in `setup.py` and controlled by the `OPENRLHF_BUILD_MODE` environment variable [setup.py:9-13]().

### Package Naming and Versioning

The package supports two distribution modes: stable releases and nightly builds. The package name and version are determined dynamically at build time via helper functions defined in `setup.py`.

- **Package Name Selection** [setup.py:38-40](): Determined by `_fetch_package_name()`, returning `openrlhf-nightly` when `OPENRLHF_BUILD_MODE` is set to `nightly`, and `openrlhf` otherwise [setup.py:9-13](), [setup.py:38-40]().
- **Version Management** [setup.py:26-35](): Base version is read from `version.txt` (e.g., `0.11.3`) [version.txt:1](), [setup.py:26-28](). Nightly builds append a `.dev{YYYYMMDD}` suffix using `datetime.now()` [setup.py:30-33]().

**Build Configuration Logic**

Title: "Build Configuration Logic"
```mermaid
graph LR
    subgraph "setup.py"
        EnvVar["OPENRLHF_BUILD_MODE"]
        Check["_is_nightly()"]
        VersionFile["version.txt"]
        FetchVer["_fetch_version()"]
        FetchName["_fetch_package_name()"]
        FetchReq["_fetch_requirements()"]
        CustomWheel["bdist_wheel"]
        SetupCall["setup()"]

        EnvVar --> Check
        Check --> FetchVer
        VersionFile --> FetchVer
        Check --> FetchName
        FetchVer --> SetupCall
        FetchName --> SetupCall
        FetchReq --> SetupCall
        CustomWheel --> SetupCall
    end
    SetupCall --> Wheel["*.whl"]
```
Sources: [setup.py:1-92](), [version.txt:1]()

### Dependency Management

Dependencies are organized into core requirements and optional extras to maintain a modular installation footprint. Build system requirements are specified in `pyproject.toml` [pyproject.toml:1-7]().

- **Core Dependencies** [setup.py:75](): Loaded from `requirements.txt` via `_fetch_requirements()` [setup.py:16-18](), including core libraries like `torch`, `deepspeed==0.19.6`, `transformers==5.15.0`, `ray[default]==2.55.0`, and `flash-attn==2.8.3` [requirements.txt:1-29]().
- **Optional Extras** [setup.py:76-81]():

| Extra Name | Package | Purpose |
|------------|---------|---------|
| `vllm` | `vllm==0.29.0` | Pinned vLLM version for inference acceleration [setup.py:77]() |
| `vllm_latest` | `vllm>=0.29.0` | Latest vLLM version [setup.py:78]() |
| `ring` | `ring_flash_attn` | Ring attention for sequence parallelism [setup.py:79]() |
| `liger` | `liger_kernel` | Liger kernel optimizations [setup.py:80]() |

Install with extras using:
```bash
pip install openrlhf[vllm,ring]
```

Sources: [setup.py:16-18](), [setup.py:75-81](), [pyproject.toml:1-7](), [requirements.txt:1-29]()

### Wheel Platform Tags

OpenRLHF uses a custom `bdist_wheel` class [setup.py:43-57]() to generate platform-specific wheel names, ensuring binary compatibility with target environments.

- Marks package as non-pure Python (`root_is_pure = False`) [setup.py:46]().
- Generates custom wheel tags (`python_version`, `abi_tag`, `platform_tag`) [setup.py:48-57]().
- Python version target: `cp310`, `cp311`, `cp312` [setup.py:49]().
- Platform tag: `manylinux1_x86_64` on Linux [setup.py:53]().

Example wheel filename:
`openrlhf-0.11.3-cp312-cp312-manylinux1_x86_64.whl`

Sources: [setup.py:43-57]()

### Package Metadata and Discovery

The `setup()` function defines package metadata for PyPI discovery and packaging rules [setup.py:61-92]().

- **Classifiers** [setup.py:83-90](): Target Python versions (3.10, 3.11, 3.12), GPU environment (`Environment :: GPU :: NVIDIA CUDA`), and scientific/distributed computing topics [setup.py:83-90]().
- **Package Discovery** [setup.py:65-71](): Uses `find_packages()` while explicitly excluding `data`, `docs`, and `examples` directories [setup.py:65-71]().

**Package Module Organization and Discovery**

Title: "Package Module Organization and Discovery"
```mermaid
graph TB
    subgraph "setup.py"
        FindPkg["find_packages()"]
        Exclude["exclude: data, docs, examples"]
        Reqs["install_requires=_fetch_requirements('requirements.txt')"]
        Extras["extras_require: vllm, ring, liger"]
        
        FindPkg --> Exclude
        Reqs --> SetupFn["setup()"]
        Extras --> SetupFn
        FindPkg --> SetupFn
    end
    subgraph "pyproject.toml"
        BuildSystem["[build-system]"]
        PyTest["[tool.pytest.ini_options]"]
    end
    SetupFn --> Dist["Distribution Whl"]
```
Sources: [setup.py:61-92](), [pyproject.toml:1-56]()

## Quality Control and Testing

Before distribution, the codebase is validated using pytest configuration settings defined in `pyproject.toml` [pyproject.toml:25-56]().

- `pytest` executes tests located in the `./tests` directory with verbosity and strict markers enabled [pyproject.toml:25-29]().
- Test categories are marked using pytest markers (`unit`, `integration`, `system`, `acceptance`, `docs`, `skipduringci`, `pleasefixme`) [pyproject.toml:48-56]().
- Build artifacts and directories (`build`, `dist`, `venv`, `external`, `examples`, `docs`, `scripts`, `tools`, `tutorials`) are excluded from test discovery via `norecursedirs` [pyproject.toml:31-46]().

Sources: [pyproject.toml:1-56]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [openrlhf/datasets/__init__.py](openrlhf/datasets/__init__.py)
- [openrlhf/models/__init__.py](openrlhf/models/__init__.py)
- [openrlhf/models/actor.py](openrlhf/models/actor.py)
- [openrlhf/models/model.py](openrlhf/models/model.py)
- [openrlhf/models/utils.py](openrlhf/models/utils.py)
- [openrlhf/trainer/__init__.py](openrlhf/trainer/__init__.py)
- [openrlhf/trainer/ppo_utils/__init__.py](openrlhf/trainer/ppo_utils/__init__.py)
- [openrlhf/trainer/ray/__init__.py](openrlhf/trainer/ray/__init__.py)
- [tests/test_kl_estimator_gradient.py](tests/test_kl_estimator_gradient.py)

</details>



This page explains the foundational components and design patterns that underpin OpenRLHF's training system. It covers the core abstractions (`Actor`, `RewardModel`, `CriticModel`, `SFTTrainer`, `DeepspeedStrategy`, and `AgentExecutorBase`), their relationships, and the modular layered design separating concerns across models, trainers, infrastructure, and agent execution. For detailed information about specific training methods, see [Training Methods](#5). For PPO-specific distributed architecture, see [PPO Training System](#4).

Sources: [README.md:31-33](), [openrlhf/models/actor.py:54-162](), [openrlhf/models/model.py:21-162]()

## Architectural Overview

OpenRLHF follows a layered architecture that separates concerns across five primary dimensions. The framework is built on a **Ray + vLLM distributed architecture** combined with a **unified agent-based design paradigm** [README.md:31-33]().

### Diagram: Layered Architecture Bridge (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "ApplicationLayer"
        CLI_SFT["openrlhf.cli.train_sft"]
        CLI_RM["openrlhf.cli.train_rm"]
        CLI_DPO["openrlhf.cli.train_dpo"]
        CLI_PPO["openrlhf.cli.train_ppo_ray"]
    end
    
    subgraph "TrainingOrchestrationLayer"
        SFTTrainer["openrlhf.trainer.sft_trainer.SFTTrainer"]
        RMTrainer["openrlhf.trainer.rm_trainer.RewardModelTrainer"]
        DPOTrainer["openrlhf.trainer.dpo_trainer.DPOTrainer"]
        PPOTrainer["openrlhf.trainer.ppo_trainer.PPOTrainer"]
    end
    
    subgraph "ModelLayer"
        ActorMod["openrlhf.models.actor.Actor"]
        RewardMod["openrlhf.models.model.get_llm_for_sequence_regression"]
    end
    
    subgraph "InfrastructureLayer"
        Strategy["openrlhf.utils.deepspeed.deepspeed.DeepspeedStrategy"]
        DS["deepspeed.initialize"]
    end
    
    subgraph "DataLayer"
        SFTDataset["openrlhf.datasets.sft_dataset.SFTDataset"]
        RewardDataset["openrlhf.datasets.reward_dataset.RewardDataset"]
        PromptDataset["openrlhf.datasets.prompts_dataset.PromptDataset"]
    end
    
    CLI_SFT --> SFTTrainer
    CLI_RM --> RMTrainer
    CLI_DPO --> DPOTrainer
    CLI_PPO --> PPOTrainer
    
    SFTTrainer --> ActorMod
    RMTrainer --> RewardMod
    DPOTrainer --> ActorMod
    PPOTrainer --> ActorMod
    
    SFTTrainer --> Strategy
    RMTrainer --> Strategy
    DPOTrainer --> Strategy
    PPOTrainer --> Strategy
    
    Strategy --> DS
    
    SFTTrainer --> SFTDataset
    RMTrainer --> RewardDataset
    PPOTrainer --> PromptDataset
```

Sources: [openrlhf/models/actor.py:54-162](), [openrlhf/models/model.py:21-162](), [openrlhf/datasets/__init__.py:1-5]()

The architecture enforces clear separation of responsibilities across the stack:

| Layer | Responsibility | Key Code Entities |
|-------|----------------|-------------------|
| **Application** | CLI parsing, argument configuration | CLI modules in `openrlhf.cli` |
| **Training Orchestration** | Training loops, checkpointing, logging | `SFTTrainer`, `RewardModelTrainer`, `DPOTrainer`, `PPOTrainer` |
| **Model** | Neural network architectures, forward passes | `Actor`, `get_llm_for_sequence_regression` [openrlhf/models/__init__.py:1-25]() |
| **Infrastructure** | Distributed training, optimization | `DeepspeedStrategy`, DeepSpeed, PEFT, Ray, vLLM [openrlhf/utils/deepspeed/deepspeed.py:37-81]() |
| **Data** | Dataset loading, preprocessing, batching | `SFTDataset`, `RewardDataset`, `PromptDataset` [openrlhf/datasets/__init__.py:1-5]() |

Sources: [openrlhf/models/__init__.py:1-25](), [openrlhf/datasets/__init__.py:1-5]()

---

## Core Component Types

### 3.1. Model Components

OpenRLHF defines three primary model wrappers (`Actor`, `RewardModel`, and `CriticModel`), all built on top of HuggingFace Transformers [openrlhf/models/__init__.py:1-25](). These models are managed as Ray actors in distributed PPO scenarios to enable massive scaling [README.md:87-89]().

### Diagram: Model Classes and Factories

```mermaid
graph TB
    subgraph "BaseTransformers"
        AutoCLM["transformers.AutoModelForCausalLM"]
        AutoVLM["transformers.AutoModelForImageTextToText"]
        AutoBase["transformers.AutoModel"]
    end
    
    subgraph "OpenRLHFModels"
        ActorClass["openrlhf.models.actor.Actor"]
        RewardFactory["openrlhf.models.model.get_llm_for_sequence_regression"]
    end
    
    subgraph "ModelAttributes"
        ActorModel["self.model = model_class"]
        RewardHead["self.score = nn.Linear(hidden_size, 1)"]
    end
    
    AutoCLM --> ActorClass
    AutoVLM --> ActorClass
    AutoBase --> RewardFactory
    
    ActorClass --> ActorModel
    RewardFactory --> RewardHead
```

Sources: [openrlhf/models/actor.py:54-162](), [openrlhf/models/model.py:21-162]()

- **Actor**: Wraps `AutoModelForCausalLM` or `AutoModelForImageTextToText` [openrlhf/models/actor.py:136-143](), computing token log probabilities and supporting LoRA, 4-bit quantization, and Liger Kernel integrations [openrlhf/models/actor.py:115-139]().
- **Reward Model & Critic Model**: Built via `get_llm_for_sequence_regression(model_type="reward"|"critic")` [openrlhf/models/model.py:65-82]() to output scalar values for reward ranking or value function estimation.

For detailed configuration options, initialization, and forward pass implementations, see [Model Components](#3.1).

Sources: [openrlhf/models/actor.py:54-162](), [openrlhf/models/model.py:21-162]()

---

### 3.2. Training Framework Components

All trainers (`SFTTrainer`, `RewardModelTrainer`, `DPOTrainer`, and PPO trainers) adhere to a shared lifecycle pattern managed by strategy instances, orchestrating forward/backward passes, evaluation loops, and state checkpoints.

Trainers coordinate gradient accumulation, dataset iteration, and optimizer updates. For detailed class definitions, loss orchestration, and lifecycle methods, see [Training Framework Components](#3.2).

Sources: [README.md:43-45]()

---

### 3.3. DeepSpeed Strategy and Distributed Training

Distributed execution is abstracted through the Strategy pattern (primarily `DeepspeedStrategy`). This module handles DeepSpeed ZeRO optimization stages (ZeRO-1, ZeRO-2, ZeRO-3), tensor parallelism, ring attention, and initialization across multi-node Ray clusters [README.md:96-97](), [openrlhf/utils/deepspeed/deepspeed.py:37-81]().

Key mechanisms include automatic detection of ZeRO-3 leaf modules for MoE and hybrid architectures to ensure stable gradient prefetching [openrlhf/models/utils.py:10-46](), and hybrid engine configurations that colocate vLLM inference and training models on shared GPUs [README.md:91-92]().

For a complete walkthrough of distributed initialization and strategies, see [DeepSpeed Strategy and Distributed Training](#3.3).

Sources: [README.md:91-97](), [openrlhf/models/utils.py:10-46]()

---

## 3.4. Agent Execution Paradigm

OpenRLHF implements a unified Agent paradigm via `AgentExecutorBase` to handle both standard RLHF and complex multi-turn interactions through a consistent token-level execution model [README.md:108-114]().

### Diagram: Unified Agent Execution

```mermaid
graph TB
    subgraph "AgentAbstractions"
        AEB["openrlhf.utils.agent.AgentExecutorBase"]
        MTE["openrlhf.utils.agent.MultiTurnAgentExecutor"]
    end
    
    subgraph "ExecutionOutput"
        TRAJ["Consistent Token Trajectories"]
    end
    
    subgraph "Algorithms"
        ALG["PPO, REINFORCE++, GRPO, RLOO"]
    end
    
    AEB --> MTE
    MTE --> TRAJ
    TRAJ --> ALG
```

Sources: [README.md:108-114]()

### Key Design Principles:
- **Token-in-Token-out**: All sampling produces token-level trajectories, avoiding text-mismatch issues between inference engines and training models [README.md:113-114]().
- **Multi-Turn Interaction**: `MultiTurnAgentExecutor` orchestrates the iterative loop between generation engines and environment feedback.

For deeper details on agent classes and execution loops, see [Agent Execution Paradigm](#3.4).

Sources: [README.md:108-114]()

---

## Summary

OpenRLHF's core architecture divides responsibilities into distinct modular layers:
1. **Model Components**: `Actor`, `Critic`, and `Reward` models built on HuggingFace CausalLM and VLM classes [openrlhf/models/__init__.py:1-25]().
2. **Training Framework Components**: Specialized trainers managing loss optimization and training loops.
3. **Infrastructure Strategy**: Distributed execution management via DeepSpeed ZeRO and Ray.
4. **Agent Execution Paradigm**: Unified token-level trajectory generation supporting single-turn and multi-turn workflows.

For detailed exploration of each subsystem, proceed to the child pages:
- [Model Components](#3.1)
- [Training Framework Components](#3.2)
- [DeepSpeed Strategy and Distributed Training](#3.3)
- [Agent Execution Paradigm](#3.4)

Sources: [openrlhf/models/__init__.py:1-25](), [README.md:31-33]()

---

# Page: Model Components

# Model Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/models/actor.py](openrlhf/models/actor.py)
- [openrlhf/models/model.py](openrlhf/models/model.py)
- [openrlhf/models/ring_attn_utils.py](openrlhf/models/ring_attn_utils.py)
- [openrlhf/models/utils.py](openrlhf/models/utils.py)
- [tests/test_actor_entropy_temperature.py](tests/test_actor_entropy_temperature.py)
- [tests/test_kl_estimator_gradient.py](tests/test_kl_estimator_gradient.py)

</details>



## Overview and Purpose

This page documents the core model classes in OpenRLHF: `Actor`, `RewardModel`, and `CriticModel`. These components serve as the foundational building blocks for all training paradigms, including supervised fine-tuning (SFT), reward modeling, direct preference optimization (DPO), and PPO-based reinforcement learning. The `Actor` implements the policy model for generation and policy optimization [openrlhf/models/actor.py:54-58](). The reward model provides preference scoring, and the critic model estimates value functions for PPO. Each model supports advanced features including LoRA adaptation, 4-bit quantization, Flash Attention, Ring Attention, Liger Kernel optimization, and sample packing.

Sources: [openrlhf/models/actor.py:54-58](), [openrlhf/models/model.py:21-40]()

## Model Architecture Overview

The three primary model components in OpenRLHF are instantiated through two core factory mechanisms: the `Actor` class for policy models and the `get_llm_for_sequence_regression` function for reward and critic sequence classification models [openrlhf/models/actor.py:54](), [openrlhf/models/model.py:21-40]().

Title: Model Creation and Entity Mapping
```mermaid
graph TB
    subgraph "Model_Creation_Code_Space"
        ActorClass["ActorClass<br/>(openrlhf/models/actor.py)"]
        GetLLM["get_llm_for_sequence_regression()<br/>(openrlhf/models/model.py)"]
    end
    
    subgraph "Created_Model_Entities"
        ActorInst["ActorInstance<br/>CausalLM / ImageTextToText"]
        RewardInst["RewardModelInstance<br/>LLM + value_head"]
        CriticInst["CriticModelInstance<br/>LLM + value_head"]
    end
    
    subgraph "Underlying_Transformers"
        HFCausalLM["AutoModelForCausalLM<br/>or AutoLigerKernelForCausalLM"]
        HFVLM["AutoModelForImageTextToText"]
        HFBase["AutoModel base classes<br/>(LlamaModel, etc)"]
    end
    
    ActorClass -->|"instantiates"| ActorInst
    GetLLM -->|"model_type='reward'"| RewardInst
    GetLLM -->|"model_type='critic'"| CriticInst
    
    ActorInst -->|"wraps"| HFCausalLM
    ActorInst -->|"wraps"| HFVLM
    RewardInst -->|"extends"| HFBase
    CriticInst -->|"extends"| HFBase
    
    ActorInst -.->|"forward() returns"| ActionLogProbs["action_log_probs"]
    RewardInst -.->|"forward() returns"| Reward["reward scalars"]
    CriticInst -.->|"forward() returns"| Values["action_values"]
```

Sources: [openrlhf/models/actor.py:54-162](), [openrlhf/models/model.py:21-162]()

## Actor Model Initialization and Architecture

The `Actor` class wraps a causal language model or a vision-language model (VLM) for policy optimization [openrlhf/models/actor.py:54-58](). Its primary responsibility is computing log probabilities of actions and policy entropy during reinforcement learning rollouts and training updates [openrlhf/models/actor.py:176-263]().

### Initialization Workflow

The `Actor` constructor checks whether the input is a pretrained model path (`str`) or an existing `nn.Module` [openrlhf/models/actor.py:76-98](). When ZeRO-3 is enabled, it applies `_patch_zero3_weight_mapping()` to handle weight loading compatibility [openrlhf/models/actor.py:104-106]().

Title: Actor Initialization Logic
```mermaid
graph TB
    Init["Actor.__init__"]
    
    Init -->|"if pretrain_or_model is str"| CheckVLM{"is_vlm_model?"}
    
    CheckVLM -->|"Yes"| VLMClass["AutoModelForImageTextToText"]
    CheckVLM -->|"No"| LigerCheck{"use_liger_kernel?"}
    
    LigerCheck -->|"Yes"| LigerClass["AutoLigerKernelForCausalLM"]
    LigerCheck -->|"No"| CausalClass["AutoModelForCausalLM"]
    
    VLMClass --> LoadModel["model_class.from_pretrained()"]
    LigerClass --> LoadModel
    CausalClass --> LoadModel
    
    LoadModel --> VLMFreeze{"is_vlm and<br/>freeze_visual_encoder?"}
    VLMFreeze -->|"Yes"| Freeze["Freeze non-language params"]
    VLMFreeze -->|"No"| CheckLora{"lora_rank > 0?"}
    Freeze --> CheckLora
    
    CheckLora -->|"Yes"| LoraSetup["LoraConfig(TaskType.CAUSAL_LM)<br/>get_peft_model()"]
    CheckLora -->|"No"| MoE{"MoE model?"}
    
    LoraSetup --> MoE
    MoE -->|"output_router_logits"| SetZ3Leaf["set_z3_leaf_modules()"]
    MoE -->|"No"| Final["Set use_cache=False"]
    SetZ3Leaf --> Final
```

Sources: [openrlhf/models/actor.py:76-162]()

**Key Configuration Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pretrain_or_model` | str or nn.Module | Required | Model path or instance [openrlhf/models/actor.py:78]() |
| `attn_implementation` | str | `"flash_attention_2"` | Attention mechanism implementation [openrlhf/models/actor.py:79]() |
| `param_dtype` | str | `"bf16"` | Model data type (`"bf16"`, `"fp16"`) [openrlhf/models/actor.py:80]() |
| `load_in_4bit` | bool | `False` | Load in 4-bit precision (NF4) [openrlhf/models/actor.py:81]() |
| `lora_rank` | int | `0` | Rank for LoRA adaptation [openrlhf/models/actor.py:82]() |
| `use_liger_kernel` | bool | `False` | Use Liger Kernel (CausalLM only) [openrlhf/models/actor.py:90]() |
| `freeze_visual_encoder`| bool | `False` | Freeze vision params in VLMs [openrlhf/models/actor.py:91]() |

Sources: [openrlhf/models/actor.py:76-162]()

### Forward Pass and Data Flow

The `Actor.forward()` method executes sequence log-probability calculations [openrlhf/models/actor.py:176-263](). 
- **VLM Inputs:** Passes `pixel_values` and `image_grid_thw` to underlying vision-language models [openrlhf/models/actor.py:207-213]().
- **Ring Attention & Unpadding:** When `ring_attn_group` is active, sequences are processed via `unpad_and_slice_tensor()` to split token sequences across distributed ring ranks [openrlhf/models/ring_attn_utils.py:103-148]().
- **Log Probabilities:** Computes log probabilities using `log_probs_from_logits()` [openrlhf/models/utils.py:139-163]().
- **Temperature Scaling:** Incorporates `self.temperature` scaling during action evaluation [openrlhf/models/actor.py:96]().

Sources: [openrlhf/models/actor.py:176-263](), [openrlhf/models/ring_attn_utils.py:103-148](), [openrlhf/models/utils.py:139-163]()

## Reward and Critic Models (Sequence Regression Head)

Both Reward and Critic models are instantiated via the factory function `get_llm_for_sequence_regression()` in `openrlhf/models/model.py` [openrlhf/models/model.py:21-40](). They attach a linear sequence regression head (typically named `score`) on top of a pretrained transformer backbone.

### Model Creation and Initialization

- **Base Class Mapping:** Maps the `AutoConfig` type to the corresponding `AutoModel` base class [openrlhf/models/model.py:77-78]().
- **Value Head Injection:** Dynamically generates subclasses via `_get_reward_model()` or `_get_critic_model()` [openrlhf/models/model.py:79-82]().
- **Manual Value Head Initialization:** When `init_value_head=True`, the regression head weights are explicitly initialized, bypassing DeepSpeed ZeRO-3 uninitialized parameter constraints [openrlhf/models/model.py:164-172]().

Sources: [openrlhf/models/model.py:21-172]()

### Reward Model Implementation

The `RewardModel` extracts scalar preference rewards for complete sequences [openrlhf/models/model.py:79-80]().
- **EOS Extraction:** Identifies end-of-sequence indices from the `attention_mask` (`eos_indices`) [openrlhf/models/model.py:195-196]().
- **Score Projection:** Computes linear regression outputs over hidden states [openrlhf/models/model.py:215]().
- **Reward Normalization:** Scales output rewards using registered `mean` and `std` buffers when `normalize_reward=True` [openrlhf/models/model.py:225-226]().

Sources: [openrlhf/models/model.py:190-230]()

### Critic Model Implementation

The `CriticModel` computes token-level value estimates $V(s)$ across the sequence for PPO training [openrlhf/models/model.py:81-82]().
- **Sequence Values:** Returns value predictions for all sequence tokens [openrlhf/models/model.py:293]().
- **Masking and Alignment:** Applies `action_mask` to zero out padding or non-action token values [openrlhf/models/model.py:307]().

Sources: [openrlhf/models/model.py:280-313]()

## Advanced Configuration Options

### LoRA and Quantization Support

- **LoRA Integration:** When `lora_rank > 0`, models are wrapped using `get_peft_model()` [openrlhf/models/actor.py:137-148](), [openrlhf/models/model.py:130-138](). `enable_input_require_grads()` is invoked on sequence regression models before PEFT configuration [openrlhf/models/model.py:130]().
- **4-bit Quantization:** Leverages `BitsAndBytesConfig` with `nf4` quantization [openrlhf/models/actor.py:117-122](), [openrlhf/models/model.py:98-103](). LoRA layers are explicitly cast to `bfloat16` and normalization layers to `float32` for training numerical stability [openrlhf/models/actor.py:150-159](), [openrlhf/models/model.py:140-149]().

Sources: [openrlhf/models/actor.py:115-159](), [openrlhf/models/model.py:96-149]()

### DeepSpeed ZeRO-3 Leaf Modules

To prevent issues with dynamic parameter prefetching in DeepSpeed ZeRO Stage 3, `set_z3_leaf_modules()` automatically marks specific modules as ZeRO-3 leaves [openrlhf/models/utils.py:10-62]().
- **Mixture of Experts (MoE):** `SparseMoeBlock` modules are designated as leaves to prevent dynamic routing prefetch errors [openrlhf/models/utils.py:42-44]().
- **Hybrid Architectures:** Handles variable submodule layouts across decoder layers when hybrid detection is enabled or triggered via `OPENRLHF_Z3_LEAF_HYBRID=1` [openrlhf/models/utils.py:31-56]().

Sources: [openrlhf/models/utils.py:10-62]()

## Model Utilities and Mathematical Operations

OpenRLHF includes specialized utility functions for policy divergence and reward shaping [openrlhf/models/utils.py:64-156]().

### Approximate KL Divergence with Unbiased Gradients

The `compute_approx_kl()` function computes divergence between current policy log probabilities ($\pi_\theta$) and reference policy log probabilities ($\pi_{\text{ref}}$) [openrlhf/models/utils.py:69-91]().
- **Estimators:** Supports `k1`, `k2`, and `k3` Schulman KL approximation variants [openrlhf/models/utils.py:95-110]().
- **Unbiased Gradient Correction:** When `unbiased_gradient=True`, it applies an importance-sampling-corrected straight-through gradient estimator using clamped importance weights $w = \min(\exp(\pi_\theta - \pi_{\theta,\text{old}}), \text{KL\_IS\_WEIGHT\_CLIP})$ [openrlhf/models/utils.py:115-128]().

Sources: [openrlhf/models/utils.py:64-129](), [tests/test_kl_estimator_gradient.py:34-142]()

### Reward Shaping and Combination

The `compute_reward()` function combines scalar extrinsic rewards with token-level KL penalties [openrlhf/models/utils.py:131-160]().
- **EOS Scattering:** Scatters scalar sequence rewards $r$ to the corresponding end-of-sequence token position determined by `action_mask` [openrlhf/models/utils.py:154-155]().
- **KL Penalty Addition:** Combines token KL penalties with the terminal reward signal: $\text{reward} = \text{last\_reward} - \beta \cdot \text{kl}$ [openrlhf/models/utils.py:157]().

Sources: [openrlhf/models/utils.py:131-160]()

---

# Page: Training Framework Components

# Training Framework Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/trainer/dpo_trainer.py](openrlhf/trainer/dpo_trainer.py)
- [openrlhf/trainer/rm_trainer.py](openrlhf/trainer/rm_trainer.py)
- [openrlhf/trainer/sft_trainer.py](openrlhf/trainer/sft_trainer.py)

</details>



This page documents the trainer class hierarchy and shared infrastructure used across all training methods in OpenRLHF. Each trainer encapsulates the training logic for a specific algorithm (`SFTTrainer`, `RewardModelTrainer`, `DPOTrainer`) while sharing common patterns for optimization, checkpointing, and distributed training.

## Trainer Architecture Overview

OpenRLHF implements trainers as self-contained classes that follow a consistent architectural pattern. While there is no explicit base class, all trainers share a common structure and interface.

### Trainer Architecture Mapping

The following diagram illustrates how the different trainer classes interact with shared infrastructure and specialized loss functions, mapping conceptual components to exact codebase entities.

**Trainer Architecture Mapping**
```mermaid
graph TB
    subgraph "Trainer_Classes"
        SFTTrainer["SFTTrainer<br/>(openrlhf/trainer/sft_trainer.py)"]
        RMTrainer["RewardModelTrainer<br/>(openrlhf/trainer/rm_trainer.py)"]
        DPOTrainer["DPOTrainer<br/>(openrlhf/trainer/dpo_trainer.py)"]
    end
    
    subgraph "Common_Infrastructure"
        Strategy["DeepspeedStrategy<br/>(openrlhf/utils/deepspeed.py)"]
        Optimizer["Optimizer & Scheduler"]
        DataLoader["DataLoader<br/>(with DistributedSampler)"]
        Logger["Logging Infrastructure<br/>(wandb/tensorboard)"]
    end
    
    subgraph "Loss_Functions"
        SFTLoss["SFTLoss<br/>(openrlhf/models/loss.py)"]
        PairWiseLoss["PairWiseLoss / LogExpLoss<br/>(openrlhf/models/loss.py)"]
        DPOLoss["DPOLoss<br/>(openrlhf/models/loss.py)"]
    end
    
    SFTTrainer --> Strategy
    RMTrainer --> Strategy
    DPOTrainer --> Strategy
    
    SFTTrainer --> Optimizer
    RMTrainer --> Optimizer
    DPOTrainer --> Optimizer
    
    SFTTrainer --> DataLoader
    RMTrainer --> DataLoader
    DPOTrainer --> DataLoader
    
    SFTTrainer --> Logger
    RMTrainer --> Logger
    DPOTrainer --> Logger
    
    SFTTrainer -.-> SFTLoss
    RMTrainer -.-> PairWiseLoss
    DPOTrainer -.-> DPOLoss
```
Sources: [openrlhf/trainer/sft_trainer.py:13-65](), [openrlhf/trainer/rm_trainer.py:12-63](), [openrlhf/trainer/dpo_trainer.py:12-64]()

### Common Trainer Interface

All trainers implement core methods to manage the training lifecycle:

| Method | Purpose | Key Responsibilities |
|--------|---------|---------------------|
| `__init__()` | Initialize trainer | Setup models, optimizer, loss functions, and logging infrastructure [openrlhf/trainer/sft_trainer.py:33-102]() |
| `fit()` | Main training loop | Manage epoch iteration, step execution, and gradient accumulation [openrlhf/trainer/sft_trainer.py:104-172]() |
| `evaluate()` | Evaluation loop | Compute metrics on evaluation dataset using `model.eval()` [openrlhf/trainer/sft_trainer.py:220-222]() |
| `save_logs_and_checkpoints()` | Persistence | Log metrics to wandb/tensorboard and save checkpoints at intervals [openrlhf/trainer/sft_trainer.py:187-217]() |

Sources: [openrlhf/trainer/sft_trainer.py:33-222](), [openrlhf/trainer/rm_trainer.py:29-180](), [openrlhf/trainer/dpo_trainer.py:32-172]()

## Common Constructor Pattern

All trainers follow a consistent initialization pattern to integrate with the distributed `DeepspeedStrategy`.

### Constructor Parameters

Common parameters across all trainers:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `torch.nn.Module` | Primary model to train [openrlhf/trainer/sft_trainer.py:18]() |
| `strategy` | `Strategy` | DeepSpeed strategy for distributed training orchestration [openrlhf/trainer/sft_trainer.py:19]() |
| `optim` | `Optimizer` | PyTorch optimizer instance [openrlhf/trainer/sft_trainer.py:20]() |
| `train_dataloader` | `DataLoader` | Training dataset loader [openrlhf/trainer/sft_trainer.py:21]() |
| `eval_dataloader` | `DataLoader` | Evaluation dataset loader [openrlhf/trainer/sft_trainer.py:22]() |
| `scheduler` | `Scheduler` | Learning rate scheduler for dynamic adjustments [openrlhf/trainer/sft_trainer.py:23]() |
| `tokenizer` | `Tokenizer` | Tokenizer for processing input text data [openrlhf/trainer/sft_trainer.py:28]() |
| `max_norm` | `float` | Maximum gradient norm for clipping [openrlhf/trainer/sft_trainer.py:24]() |
| `max_epochs` | `int` | Number of training epochs [openrlhf/trainer/sft_trainer.py:27]() |

Sources: [openrlhf/trainer/sft_trainer.py:13-48](), [openrlhf/trainer/rm_trainer.py:12-43](), [openrlhf/trainer/dpo_trainer.py:12-47]()

### Trainer-Specific Components

Each trainer includes specialized parameters and loss functions:

| Trainer | Specific Components | Purpose |
|---------|-------------------|---------|
| `SFTTrainer` | `pretrain_mode: bool` | If True, disables prompt masking in `SFTLoss` [openrlhf/trainer/sft_trainer.py:42]() |
| `RewardModelTrainer` | `loss: str` | Selects between `PairWiseLoss` ("sigmoid") or `LogExpLoss` [openrlhf/trainer/rm_trainer.py:58-63]() |
| `DPOTrainer` | `ref_model`, `beta: float` | Reference model and regularization coefficient for DPO [openrlhf/trainer/dpo_trainer.py:35-43]() |

Sources: [openrlhf/trainer/sft_trainer.py:42](), [openrlhf/trainer/rm_trainer.py:58-63](), [openrlhf/trainer/dpo_trainer.py:35-43]()

## Individual Trainer Implementations

### SFTTrainer

The `SFTTrainer` handles Supervised Fine-Tuning for causal language models.

- **Loss Computation**: Uses `SFTLoss` to compute token-level cross-entropy loss [openrlhf/trainer/sft_trainer.py:65]().
- **MoE Support**: Supports auxiliary loss for MoE architectures like Mixtral via `args.model.aux_loss_coef` [openrlhf/trainer/sft_trainer.py:68]().
- **Gradient Accumulation**: Integrates `iter_grad_accum_global_norm` to handle gradient accumulation with global token normalization [openrlhf/trainer/sft_trainer.py:155-157]().
- **Sample Packing**: Handles `packing_samples` for increased training throughput [openrlhf/trainer/sft_trainer.py:71]().

Sources: [openrlhf/trainer/sft_trainer.py:13-172](), [openrlhf/trainer/sft_trainer.py:155-157]()

### RewardModelTrainer

The `RewardModelTrainer` is designed for training reward models using pairwise preference data.

- **Concatenated Forward**: Implements `concatenated_forward` to process chosen and rejected samples in a single model forward pass to maximize hardware utilization [openrlhf/trainer/rm_trainer.py:152-154]().
- **Margin Loss**: Supports `margin_loss` to enforce a minimum score margin between chosen and rejected responses [openrlhf/trainer/rm_trainer.py:71]().
- **Numerical Stability**: Optional FP32 loss computation flag (`compute_fp32_loss`) [openrlhf/trainer/rm_trainer.py:72]().

**Concatenated Forward Data Flow**
```mermaid
graph LR
    subgraph "RewardModelTrainer_concatenated_forward"
        Inputs["chosen_ids + reject_ids"] --> Model["self.model()"]
        Model --> AllRewards["All Rewards Tensor"]
        AllRewards --> Split["torch.split()"]
        Split --> ChosenR["chosen_reward"]
        Split --> RejectR["reject_reward"]
    end
```
Sources: [openrlhf/trainer/rm_trainer.py:12-175]()

### DPOTrainer

The `DPOTrainer` implements Direct Preference Optimization, eliminating the need for an explicit reward model.

- **Dual Models**: Manages both a trainable `model` and a frozen `ref_model` [openrlhf/trainer/dpo_trainer.py:52-55]().
- **Loss Formulations**: Supports DPO variants including IPO and label smoothing via `DPOLoss` [openrlhf/trainer/dpo_trainer.py:64]().
- **Regularization**: Optional NLL loss coefficient (`nll_loss_coef`) to regularize policy shift [openrlhf/trainer/dpo_trainer.py:70]().
- **Log Probability Extraction**: Computes log probabilities for both policy and reference models across concatenated chosen and rejected sequences [openrlhf/trainer/dpo_trainer.py:157-163]().

Sources: [openrlhf/trainer/dpo_trainer.py:12-172]()

## Common Training Infrastructure

### Strategy Integration

Trainers rely on the `DeepspeedStrategy` object to perform distributed operations, abstracting DeepSpeed configuration and gradient synchronization details.

```mermaid
graph TB
    Trainer["SFTTrainer / DPOTrainer / RMTrainer"] -- "Updates" --> Strategy["DeepspeedStrategy<br/>(openrlhf/utils/deepspeed.py)"]
    
    subgraph "Execution_Methods"
        Backward["strategy.backward(loss, model, optimizer)"]
        Step["strategy.optimizer_step(optimizer, model, scheduler)"]
    end
    
    Trainer -- "Calls" --> Backward
    Trainer -- "Calls" --> Step
```
Sources: [openrlhf/trainer/sft_trainer.py:166-167](), [openrlhf/trainer/rm_trainer.py:172-173]()

### Logging and Monitoring

Trainers support integrated logging to `wandb` and `TensorBoard`. Metric synchronization is guarded by checking `strategy.is_rank_0()` to ensure only the primary process writes logs.

- `train/global_step`: Current optimization step [openrlhf/trainer/sft_trainer.py:91]()
- `train/loss`: Primary training loss value [openrlhf/trainer/sft_trainer.py:169]()
- `eval/loss`: Validation set loss [openrlhf/trainer/sft_trainer.py:93]()

Sources: [openrlhf/trainer/sft_trainer.py:76-102](), [openrlhf/trainer/rm_trainer.py:75-103]()

### Checkpoint Management and Recovery

OpenRLHF implements a dual checkpointing architecture:
1. **DeepSpeed Checkpoints**: Full state checkpoints (including optimizer and scheduler states) for training recovery, controlled via `disable_ds_ckpt` [openrlhf/trainer/sft_trainer.py:47]().
2. **HuggingFace Checkpoints**: Weights-only format for inference deployment, controlled via `save_hf_ckpt` [openrlhf/trainer/sft_trainer.py:46]().

The `fit()` method computes the correct global `step` and `start_epoch` from `consumed_samples` to resume seamlessly after interruptions [openrlhf/trainer/sft_trainer.py:123-125]().

Sources: [openrlhf/trainer/sft_trainer.py:123-125](), [openrlhf/trainer/sft_trainer.py:46-47]()

## Training Loop Lifecycle

The standard training loop in `fit()` proceeds through the following phases:

1. **Initialization**: Infer steps per epoch and restore state based on `consumed_samples` [openrlhf/trainer/sft_trainer.py:105-125]().
2. **Epoch Loop**: Iterate through `max_epochs` [openrlhf/trainer/sft_trainer.py:133]().
3. **Sampler Synchronization**: Call `set_epoch()` on the `DistributedSampler` to ensure deterministic data shuffling and handle partial epoch consumption [openrlhf/trainer/sft_trainer.py:135-137]().
4. **Step Execution**:
   - Move tensors to target device [openrlhf/trainer/sft_trainer.py:149-151]().
   - Forward pass and loss calculation [openrlhf/trainer/sft_trainer.py:152-165]().
   - Backward pass via `strategy.backward()` [openrlhf/trainer/sft_trainer.py:166]().
   - Optimizer step and learning rate adjustment via `strategy.optimizer_step()` [openrlhf/trainer/sft_trainer.py:167]().
5. **Evaluation & Checkpointing**: Trigger periodic evaluations and model saving based on configured steps [openrlhf/trainer/sft_trainer.py:115-118]().

Sources: [openrlhf/trainer/sft_trainer.py:104-172](), [openrlhf/trainer/rm_trainer.py:105-180]()

---

# Page: DeepSpeed Strategy and Distributed Training

# DeepSpeed Strategy and Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/utils/deepspeed/__init__.py](openrlhf/utils/deepspeed/__init__.py)
- [openrlhf/utils/deepspeed/deepspeed.py](openrlhf/utils/deepspeed/deepspeed.py)
- [openrlhf/utils/deepspeed/deepspeed_utils.py](openrlhf/utils/deepspeed/deepspeed_utils.py)
- [tests/test_deepspeed_save_model.py](tests/test_deepspeed_save_model.py)

</details>



## Purpose and Scope

This document covers the `DeepspeedStrategy` abstraction layer that manages distributed training infrastructure in OpenRLHF. The strategy handles DeepSpeed initialization, ZeRO optimization stages, tensor parallelism, device mesh configuration, and distributed communication primitives. It serves as the primary interface between training logic and low-level distributed training operations.

For model-specific components (Actor, Critic, RewardModel), see [3.1 Model Components](). For training loop implementations, see [3.2 Training Framework Components](). For advanced distributed architectures used in PPO, see [4.5 Ray-based Distributed Orchestration]().

Sources: [openrlhf/utils/deepspeed/deepspeed.py:37-788](), [openrlhf/utils/deepspeed/deepspeed_utils.py:1-211]()

## DeepspeedStrategy Overview

The `DeepspeedStrategy` class [openrlhf/utils/deepspeed/deepspeed.py:37-40]() provides a unified abstraction for distributed training operations. It wraps DeepSpeed functionality and manages the lifecycle of models during training and evaluation.

### Key Responsibilities

| Responsibility | Methods | Description |
|----------------|---------|-------------|
| Initialization | `setup_distributed()`, `setup_ring_attn()` | Configure distributed backend, device mesh, and ring attention groups |
| Model Preparation | `prepare()`, `_ds_init_train_model()`, `_ds_init_eval_model()` | Wrap models with DeepSpeed engines for training/evaluation |
| Optimization | `create_optimizer()`, `backward()`, `optimizer_step()` | Create optimizers and handle gradient computation |
| Data Loading | `setup_dataloader()` | Create distributed data loaders with proper sampling |
| Checkpointing | `save_model()`, `load_model()`, `save_ckpt()`, `load_ckpt()` | Model and optimizer state persistence |
| Communication | `all_reduce()`, `all_gather()`, `is_rank_0()` | Distributed primitives for synchronization |
| EMA Updates | `moving_average()` | Exponential moving average for reference models |

Sources: [openrlhf/utils/deepspeed/deepspeed.py:37-788]()

### Strategy Initialization

The strategy constructor [openrlhf/utils/deepspeed/deepspeed.py:44-81]() accepts parameters that define the distributed training behavior. It supports standard ZeRO stages, ZeRO++, and advanced parallelism techniques like Ring Attention and Tensor Parallelism.

### Strategy Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `seed` | int | 42 | Random seed for reproducibility |
| `full_determinism` | bool | False | Enable full deterministic training (slower) |
| `max_norm` | float | 0.0 | Gradient clipping norm |
| `micro_train_batch_size` | int | 1 | Batch size per GPU per gradient accumulation step |
| `train_batch_size` | int | 1 | Global batch size across all devices |
| `zero_stage` | int | 2 | ZeRO optimization stage (0, 2, or 3) |
| `adam_offload` | bool | False | Offload optimizer states to CPU |
| `zpg` | int | 1 | ZeRO++ partition group size |
| `grad_accum_dtype` | str | None | Gradient accumulation dtype |
| `overlap_comm` | bool | False | Overlap communication with computation |
| `deepcompile` | bool | False | Enable DeepSpeed compilation |
| `ds_tensor_parallel_size` | int | 1 | Tensor parallelism degree |
| `ring_attn_size` | int | 1 | Sequence parallelism degree for ring attention |

Sources: [openrlhf/utils/deepspeed/deepspeed.py:44-81]()

## Distributed Initialization and Device Mesh

### Setup Flow and Code Entity Mapping

The distributed environment is initialized through `setup_distributed()` [openrlhf/utils/deepspeed/deepspeed.py:82-117](). The diagram below bridges the natural language concepts of distributed setup to their exact code implementations in `DeepspeedStrategy`:

```mermaid
flowchart TD
    Start["DeepspeedStrategy.setup_distributed()"] --> Seed["Set seed and determinism<br/>transformers.set_seed() / enable_full_determinism()"]
    Seed --> LocalRank["Read LOCAL_RANK<br/>os.environ['LOCAL_RANK']"]
    LocalRank --> SetDevice["torch.cuda.set_device()"]
    SetDevice --> DSInit["deepspeed.init_distributed()"]
    DSInit --> DeviceMesh["Create 3D device mesh<br/>init_device_mesh('cuda', ..., mesh_dim_names=('dp', 'sp', 'tp'))"]
    DeviceMesh --> RingAttn["DeepspeedStrategy.setup_ring_attn()"]
    RingAttn --> CalcAccum["Calculate accumulated_gradient"]
    CalcAccum --> End["Initialization complete"]
```

**Diagram: Distributed Initialization Flow to Code Entities**

Sources: [openrlhf/utils/deepspeed/deepspeed.py:82-117]()

### Device Mesh Architecture

OpenRLHF uses a 3D device mesh with three parallelism dimensions [openrlhf/utils/deepspeed/deepspeed.py:103-108]():

```mermaid
graph TB
    subgraph "Device_Mesh_Structure"
        WorldSize["world_size = dist.get_world_size()"]
        DPSize["dp_size = world_size // ring_attn_size // ds_tensor_parallel_size"]
        SPSize["sp_size = ring_attn_size"]
        TPSize["tp_size = ds_tensor_parallel_size"]
        Mesh["ds_device_mesh = init_device_mesh('cuda', (dp_size, sp_size, tp_size))"]
        WorldSize --> DPSize
        WorldSize --> SPSize
        WorldSize --> TPSize
        DPSize --> Mesh
        SPSize --> Mesh
        TPSize --> Mesh
    end
    
    subgraph "Parallelism_Types"
        DP["Data_Parallelism_dp<br/>- Replicate model<br/>- Split data across replicas"]
        SP["Sequence_Parallelism_sp<br/>- Ring attention groups<br/>- Long context training"]
        TP["Tensor_Parallelism_tp<br/>- Shard model weights<br/>- deepspeed.tp_model_init"]
    end
    
    Mesh --> DP
    Mesh --> SP
    Mesh --> TP
```

**Diagram: 3D Device Mesh Structure**

The gradient accumulation steps are computed to ensure the global batch size is maintained across the entire mesh [openrlhf/utils/deepspeed/deepspeed.py:110-116]():

```python
self.accumulated_gradient = (
    self.train_batch_size
    * self.ring_attn_size
    * self.ds_tensor_parallel_size
    // self.micro_train_batch_size
    // self.world_size
)
```

Sources: [openrlhf/utils/deepspeed/deepspeed.py:103-116]()

### Ring Attention Setup

Ring attention enables sequence parallelism for training on long contexts [openrlhf/utils/deepspeed/deepspeed.py:118-135]():

1. **Extract Sequence Parallel Group**: Get the process group from the `"sp"` dimension of the `ds_device_mesh` [openrlhf/utils/deepspeed/deepspeed.py:124]().
2. **Set Ring Attention Group**: Register the group globally using `set_ring_attn_group()` [openrlhf/utils/deepspeed/deepspeed.py:126]().
3. **Substitute Flash Attention**: Replace HuggingFace's flash attention implementation with a ring-aware version via `substitute_hf_flash_attn` [openrlhf/utils/deepspeed/deepspeed.py:134]().

Sources: [openrlhf/utils/deepspeed/deepspeed.py:118-138](), [openrlhf/models/ring_attn_utils.py:25-26]()

## ZeRO Optimization Stages

ZeRO (Zero Redundancy Optimizer) reduces memory by partitioning optimizer states, gradients, and parameters across data parallel ranks.

### Configuration Generation

Training and evaluation configurations are generated by `get_train_ds_config()` [openrlhf/utils/deepspeed/deepspeed_utils.py:7-75]() and `get_eval_ds_config()` [openrlhf/utils/deepspeed/deepspeed_utils.py:78-118]():

```mermaid
graph LR
    subgraph "ZeRO_Configuration_Functions"
        Stage0["Stage_0<br/>get_train_ds_config(stage=0)"]
        Stage2["Stage_2<br/>get_train_ds_config(stage=2)"]
        Stage3["Stage_3<br/>get_train_ds_config(stage=3)"]
    end
    
    subgraph "Configuration_Parameters"
        Offload["offload_param / offload_optimizer"]
        ZeroPP["zero_hpz_partition_size (zpg)"]
        OverlapComm["overlap_comm & contiguous_gradients"]
    end
    
    Stage2 --> Offload
    Stage3 --> Offload
    Stage2 --> ZeroPP
    Stage3 --> ZeroPP
    Stage2 --> OverlapComm
    Stage3 --> OverlapComm
```

**Diagram: ZeRO Stage Configuration Options**

Sources: [openrlhf/utils/deepspeed/deepspeed_utils.py:7-118]()

### ZeRO Stage Comparison

| Feature | Stage 0 | Stage 2 | Stage 3 |
|---------|---------|---------|---------|
| Optimizer State Partitioning | ❌ | ✅ | ✅ |
| Gradient Partitioning | ❌ | ✅ | ✅ |
| Parameter Partitioning | ❌ | ❌ | ✅ |
| Memory per GPU | Highest | Medium | Lowest |
| Max Model Size | Limited | 2-3x larger | 10x+ larger |

Sources: [openrlhf/utils/deepspeed/deepspeed_utils.py:7-75]()

### ZeRO Configuration Details

The training configuration [openrlhf/utils/deepspeed/deepspeed_utils.py:22-68]() includes:
- `stage`: 2 or 3.
- `offload_param`: Set to `"cpu"` if `offload` is True [openrlhf/utils/deepspeed/deepspeed_utils.py:21-24]().
- `offload_optimizer`: Set to `"cpu"` if `adam_offload` is True [openrlhf/utils/deepspeed/deepspeed_utils.py:25-28]().
- `zero_hpz_partition_size`: Configures ZeRO++ hierarchical partitioning [openrlhf/utils/deepspeed/deepspeed_utils.py:36]().
- `overlap_comm`: Enables overlapping communication with computation [openrlhf/utils/deepspeed/deepspeed_utils.py:40-42]().

Sources: [openrlhf/utils/deepspeed/deepspeed_utils.py:7-75]()

### Parameter Fetching in ZeRO-3

When using ZeRO-3, parameters are partitioned across ranks and must be gathered before use. The helper function `_z3_params_to_fetch()` [openrlhf/utils/deepspeed/deepspeed_utils.py:147-148]() identifies parameters that need fetching:

```python
def _z3_params_to_fetch(param_list):
    return [p for p in param_list if hasattr(p, "ds_id") and p.ds_status == ZeroParamStatus.NOT_AVAILABLE]
```

This is used in operations like EMA updates [openrlhf/utils/deepspeed/deepspeed.py:329-333]() where parameters must be gathered before manipulation.

Sources: [openrlhf/utils/deepspeed/deepspeed_utils.py:147-148](), [openrlhf/utils/deepspeed/deepspeed.py:319-334]()

## Tensor Parallelism

Tensor parallelism (TP) shards model weights across GPUs, enabling training of models larger than single-GPU memory. OpenRLHF supports TP through DeepSpeed's tensor parallel API.

### Requirements

- DeepSpeed version >= 0.16.4 [openrlhf/utils/deepspeed/deepspeed.py:77]().
- BF16 training must be enabled [openrlhf/utils/deepspeed/deepspeed.py:78]().

Sources: [openrlhf/utils/deepspeed/deepspeed.py:76-79]()

## Model Preparation Workflow

The `prepare()` method is the main entry point for wrapping models with DeepSpeed engines.

### Preparation API and Code Entity Mapping

The diagram below maps the preparation workflow to specific methods in `DeepspeedStrategy`:

```mermaid
flowchart TD
    Prepare["DeepspeedStrategy.prepare(*models_or_pairs)"] --> CheckType{"Input type Tuple or Model?"}
    CheckType -->|"Tuple (model, optim, scheduler)"| TrainModel["DeepspeedStrategy._ds_init_train_model()"]
    CheckType -->|"Model only"| EvalModel["DeepspeedStrategy._ds_init_eval_model()"]
    TrainModel --> TrainSteps["1. get_train_ds_config()<br/>2. deepspeed.tp_model_init()<br/>3. deepspeed.initialize()<br/>4. Optional deepcompile"]
    EvalModel --> EvalSteps["1. get_eval_ds_config()<br/>2. deepspeed.tp_model_init()<br/>3. deepspeed.initialize()"]
    TrainSteps --> Return["Return wrapped DeepSpeedEngine"]
    EvalSteps --> Return
```

**Diagram: Model Preparation Workflow to Code Entities**

Sources: [openrlhf/utils/deepspeed/deepspeed.py:205-250]()

## Optimizer Creation

The `_get_model_parameters()` method [openrlhf/utils/deepspeed/deepspeed.py:140-171]() and helper `get_optimizer_grouped_parameters()` [openrlhf/utils/deepspeed/deepspeed_utils.py:121-144]() manage parameter selection and grouping for the optimizer.

**Optimizer Selection**:
- `DeepSpeedCPUAdam` if `self.adam_offload` is True [openrlhf/utils/deepspeed/deepspeed.py:145]().
- `FusedAdam` otherwise (GPU-based).
- Support for the **Muon** optimizer is provided for DeepSpeed versions >= 0.18.9 [openrlhf/utils/deepspeed/deepspeed.py:148-171]().

**Parameter Grouping** [openrlhf/utils/deepspeed/deepspeed_utils.py:121-144]():
Parameters are grouped via `get_optimizer_grouped_parameters()` to selectively apply weight decay. Bias terms and normalization layers (e.g., `layer_norm.weight`) are excluded from weight decay [openrlhf/utils/deepspeed/deepspeed_utils.py:124]().

Sources: [openrlhf/utils/deepspeed/deepspeed.py:140-171](), [openrlhf/utils/deepspeed/deepspeed_utils.py:121-144]()

## Data Loading and Sampling

The dataloader setup utilizes `DistributedSampler` [openrlhf/utils/deepspeed/deepspeed.py:26]() ensuring each data parallel rank receives different data shards by using the `"dp"` group from the device mesh.

Sources: [openrlhf/utils/deepspeed/deepspeed.py:26]()

## Checkpoint Management

### Model Checkpointing

The `save_model()` method handles model state persistence. When ZeRO-3 or TP is enabled, parameters are consolidated from all ranks using `model._consolidated_16bit_state_dict()` before saving to a standard HuggingFace format, properly handling tied embeddings even when wrapped by PEFT [tests/test_deepspeed_save_model.py:1-157]().

Sources: [tests/test_deepspeed_save_model.py:1-157]()

## Offloading and Reloading States

For memory-intensive tasks like PPO, OpenRLHF can offload DeepSpeed states (optimizer states, gradients) to CPU to free up GPU memory for inference engines.

- `offload_deepspeed_states()`: Moves optimizer states and buffers to CPU [openrlhf/utils/deepspeed/deepspeed_utils.py:151-190](). It utilizes `model.optimizer.offload_states` [openrlhf/utils/deepspeed/deepspeed_utils.py:180-185]().
- `reload_deepspeed_states()`: Reloads states to GPU for the next training iteration [openrlhf/utils/deepspeed/deepspeed_utils.py:192-211]() using `model.reload_states()` [openrlhf/utils/deepspeed/deepspeed_utils.py:208]().

Sources: [openrlhf/utils/deepspeed/deepspeed_utils.py:151-211]()

## Exponential Moving Average (EMA)

The `moving_average()` method updates reference model parameters using EMA: `param_ema = (1 - beta) * param + beta * param_ema`. For ZeRO-3 models, it identifies partitioned parameters using `_z3_params_to_fetch` [openrlhf/utils/deepspeed/deepspeed_utils.py:147-148]() and gathers them within a `deepspeed.zero.GatheredParameters` context manager to perform the update.

Sources: [openrlhf/utils/deepspeed/deepspeed.py:319-334](), [openrlhf/utils/deepspeed/deepspeed_utils.py:147-148]()

---

# Page: Agent Execution Paradigm

# Agent Execution Paradigm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/python/agent_func.py](examples/python/agent_func.py)
- [examples/python/agent_func_gem_multiturn.py](examples/python/agent_func_gem_multiturn.py)
- [examples/python/agent_func_openai_server_executor.py](examples/python/agent_func_openai_server_executor.py)
- [examples/python/vlm_multiturn_agent.py](examples/python/vlm_multiturn_agent.py)
- [openrlhf/utils/agent.py](openrlhf/utils/agent.py)
- [openrlhf/utils/vlm_utils.py](openrlhf/utils/vlm_utils.py)
- [tests/test_agent.py](tests/test_agent.py)

</details>



## Purpose and Scope

This document describes the unified agent execution paradigm in OpenRLHF—a core architectural innovation that ensures consistency between generation and training phases in reinforcement learning. The agent execution system provides a token-level abstraction that decouples execution modes (single-turn vs. multi-turn) from RL algorithms (PPO, REINFORCE++, GRPO, etc.) via the `AgentExecutorBase` class [openrlhf/utils/agent.py:12-15]().

This paradigm enables OpenRLHF to support complex reasoning tasks, multi-modal interactions (VLM), and external tool usage within a high-performance distributed training framework.

**Sources:** [openrlhf/utils/agent.py:12-15]()

---

## Overview

OpenRLHF implements a unified agent-based execution paradigm where every training run follows a consistent pipeline [openrlhf/utils/agent.py:12-30](). This design eliminates text-level mismatches between generation and training by operating exclusively at the token level, ensuring that the exact sequences sampled by the inference engine are used for policy optimization.

### Key Design Principles

| Principle | Description | Benefit |
|-----------|-------------|---------|
| **Token-in-Token-out** | All sampling produces token-level trajectories | Zero text-level mismatch between generation and training |
| **Unified Interface** | Same `AgentExecutorBase` API for all modes | Switch between single-turn and multi-turn with one flag |
| **Algorithm-Agnostic** | RL algorithms decoupled from agent executors | Any algorithm (PPO, GRPO, etc.) works with any mode |
| **Multi-Modal Support** | Integrated VLM processing for images | Enables vision-language RLHF with consistent token alignment |
| **Extensible** | Plug in custom environments via `AgentInstanceBase` | Rapid experimentation for tool-use and reasoning |

**Sources:** [openrlhf/utils/agent.py:12-15](), [openrlhf/utils/agent.py:31-36]()

---

## Agent Execution Architecture

The following diagram maps the logical execution flow to specific code entities within the `openrlhf/utils/agent.py` module and its interaction with the training pipeline.

### Agent System Architecture
```mermaid
graph TB
    subgraph "AgentExecutionLayer"
        Base["AgentExecutorBase"]
        
        Base --> Multi["MultiTurnAgentExecutor"]
        Base --> OpenAI["AgentExecutor"]
    end
    
    subgraph "ExecutionContexts"
        Multi --> Instance["AgentInstanceBase"]
        OpenAI --> LLM_Srv["vLLMAsyncLLMEngine"]
    end
    
    subgraph "vLLMIntegration"
        RolloutActor["RolloutRayActor"]
        LLM["vLLMEngineGenerate"]
        RolloutActor --> LLM
    end
    
    subgraph "VLMUtilities"
        VLM_Proc["process_prompt_with_images"]
        VLM_Accum["accumulate_mm_inputs"]
    end
    
    Multi --> VLM_Proc
    Multi --> VLM_Accum
    Multi -.-> RolloutActor
    OpenAI -.-> RolloutActor
    RolloutActor --> Base
```

**Sources:** [openrlhf/utils/agent.py:12-38](), [openrlhf/utils/agent.py:50-54](), [openrlhf/utils/agent.py:128-136](), [examples/python/agent_func_openai_server_executor.py:52-59]()

---

## Token-in-Token-out Principle

The token-in-token-out principle is the foundational design constraint that ensures perfect consistency between generation and training. This is particularly critical for Vision-Language Models (VLM) where image placeholders must align perfectly with pixel values.

1. **Generation Phase**: vLLM engines produce token-level trajectories via the `llm_engine.generate()` call [openrlhf/utils/agent.py:99-101]().
2. **Experience Processing**: All intermediate computations operate on token IDs (e.g., `current_obs_tokens`) [openrlhf/utils/agent.py:106-108]().
3. **Multi-Modal Alignment**: For VLMs, `process_prompt_with_images` returns token IDs alongside multimodal tensors [openrlhf/utils/agent.py:52-54]().

### Token Flow and Entity Mapping

This diagram bridges the Natural Language space to the Code Entity space, specifically highlighting how Multi-Turn execution handles iterative feedback and token concatenation.

```mermaid
sequenceDiagram
    participant User as "NaturalLanguageSpace"
    participant AE as "MultiTurnAgentExecutor"
    participant Inst as "AgentInstance"
    participant LLM as "vLLMAsyncLLMEngine"
    
    User->>AE: "input_text_prompt"
    Note over AE: "hf_tokenizer(text=observation_text)"
    AE->>LLM: "current_obs_tokens_via_generate"
    LLM->>AE: "request_output_token_ids_and_text"
    Note over AE: "Record_action_ranges"
    AE->>Inst: "step(states)"
    Inst->>AE: "environment_feedback_text"
    Note over AE: "Concatenate_observation_action_feedback"
    AE->>LLM: "Updated_current_obs_tokens"
```

**Sources:** [openrlhf/utils/agent.py:90-117](), [openrlhf/utils/agent.py:149-151](), [examples/python/agent_func.py:26-67]()

---

## MultiTurnAgentExecutor: Iterative Execution

`MultiTurnAgentExecutor` enables multi-step interactions where the agent can perform multiple generation-feedback cycles [openrlhf/utils/agent.py:31-36](). It treats each `AgentInstance` as an isolated environment, binding every prompt to its own independent instance [openrlhf/utils/agent.py:37-38]().

### The Interaction Loop
The executor runs a loop that continues until the environment returns `done=True` or the token budget is exhausted [openrlhf/utils/agent.py:90-123]().

1. **Budget Management**: The `sampling_params.max_tokens` is dynamically adjusted based on the remaining sequence length budget [openrlhf/utils/agent.py:92]().
2. **Environment Step**: Calls `agent_instance.step(states)` which returns rewards, scores, and feedback text [openrlhf/utils/agent.py:111-117]().
3. **Multi-Modal Accumulation**: If the environment provides new images (e.g., a browser screenshot), `accumulate_mm_inputs` merges the new pixel tensors into the running multimodal input [openrlhf/utils/agent.py:127-136]().

### Implementation Requirements
To implement a custom multi-turn agent, users must inherit from `AgentInstanceBase` and implement:
*   `reset()`: Initializes the environment and returns the starting observation [openrlhf/utils/agent.py:23-24]().
*   `step()`: Processes the model's `action_text` and returns a dictionary containing `rewards`, `environment_feedback`, and a `done` flag [openrlhf/utils/agent.py:27-28]().

**Sources:** [openrlhf/utils/agent.py:18-30](), [openrlhf/utils/agent.py:90-151](), [examples/python/agent_func.py:10-67]()

---

## Multi-Modal Integration (VLM)

OpenRLHF provides specialized handling for Vision-Language Models (VLM) within the agent paradigm via `openrlhf/utils/vlm_utils.py` [openrlhf/utils/vlm_utils.py:1-5](). This ensures that image tokens inserted by the processor are preserved and correctly matched with pixel tensors during both inference and training.

*   **Token Deduplication**: The utility `dedup_media_tokens` collapses consecutive image/video pad tokens to a single placeholder to prevent double-expansion in vLLM [openrlhf/utils/vlm_utils.py:120-130]().
*   **Prompt Truncation Protection**: The executor prevents truncation of the initial observation if it would break the alignment between image tokens and pixel values [openrlhf/utils/agent.py:63-69]().
*   **Iterative Image Injection**: When environment feedback includes images (e.g., in `vlm_multiturn_agent.py`), the executor uses `accumulate_mm_inputs` to update the training tensors [openrlhf/utils/agent.py:127-136]().
*   **VLM Tensor Merging**: `merge_mm_train_inputs` handles the batched concatenation of multimodal tensors across multiple samples for the training forward pass [openrlhf/utils/vlm_utils.py:154-170]().

**Sources:** [openrlhf/utils/vlm_utils.py:120-130](), [openrlhf/utils/vlm_utils.py:154-170](), [openrlhf/utils/agent.py:63-69](), [openrlhf/utils/agent.py:127-136]()

---

## Specialized Executors

OpenRLHF supports advanced execution scenarios beyond the standard multi-turn loop:

### OpenAI-Compatible Server Executor
The `AgentExecutor` in `agent_func_openai_server_executor.py` wraps the internal vLLM engine as a local OpenAI-compatible HTTP server [examples/python/agent_func_openai_server_executor.py:52-59](). 
*   **Session Management**: It maintains `_session_buffers` to ensure prefix stability across multi-turn calls [examples/python/agent_func_openai_server_executor.py:68-69]().
*   **Token Traces**: It collects token-level traces (IDs and logprobs) for RL training while allowing external tools to communicate via standard OpenAI API calls [examples/python/agent_func_openai_server_executor.py:175-180]().

### Game and Reasoning Agents
Example implementations show how to wrap specific environments:
*   **VLM Screenshots**: A VLM agent that captures environment screenshots and feeds them back to the model [examples/python/vlm_multiturn_agent.py:42-53]().
*   **Simple Random Environment**: A reference implementation for multi-turn text interaction [examples/python/agent_func.py:10-67]().

**Sources:** [examples/python/agent_func_openai_server_executor.py:52-180](), [examples/python/vlm_multiturn_agent.py:42-53](), [examples/python/agent_func.py:10-67]()

---

## Algorithm Independence

The agent execution paradigm is decoupled from RL algorithm choice. Algorithms like REINFORCE++, PPO, or GRPO work seamlessly with both single-turn and multi-turn executors.

The agent executor produces token-level trajectories with associated rewards [openrlhf/utils/agent.py:119-124](). These rewards are then processed by trainers, utilizing advantage estimators and penalty calculations.

**Sources:** [openrlhf/utils/agent.py:111-124]()

---

# Page: PPO Training System

# PPO Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/cli/train_ppo_ray.py](openrlhf/cli/train_ppo_ray.py)
- [openrlhf/trainer/ppo_trainer.py](openrlhf/trainer/ppo_trainer.py)
- [openrlhf/trainer/ppo_trainer_async.py](openrlhf/trainer/ppo_trainer_async.py)

</details>



## Purpose and Scope

The PPO Training System is OpenRLHF's distributed reinforcement learning pipeline, implementing Proximal Policy Optimization (PPO) and its variants (such as REINFORCE++, RLOO, and GRPO) for Reinforcement Learning from Human Feedback (RLHF). It orchestrates multiple distributed model actor groups (Actor, Critic, Reward, Reference) and vLLM inference engines over a Ray cluster to execute high-throughput experience generation, advantage estimation, and gradient updates [openrlhf/cli/train_ppo_ray.py:19-185](), [openrlhf/trainer/ppo_trainer.py:151-165]().

This is a **parent page**. For detailed technical documentation on each subsystem, refer to the child pages:
- [Experience Generation and Rollout Collection](#4.1) — Explain how `SamplesGenerator` dispatches prompts to vLLM engines, processes responses into `Experience` objects, and implements dynamic filtering [openrlhf/trainer/ppo_trainer_async.py:58-64]().
- [Advantage Computation and RL Algorithms](#4.2) — Detail the `RemoteExperienceMaker`'s enrichment process, advantage estimation methods (GAE, REINFORCE, RLOO, GRPO), reward shaping strategies, and length penalty mechanisms (DAPO, ProRL) [openrlhf/trainer/ppo_trainer.py:178-181]().
- [Actor Training and Policy Optimization](#4.3) — Document the `ActorPPOTrainer` and `PolicyModelActor`, including PPO loss computation, dual-clip mechanisms, importance sampling correction, and weight synchronization with vLLM [openrlhf/cli/train_ppo_ray.py:84-91]().
- [Critic Training and Value Estimation](#4.4) — Explain the `CriticPPOTrainer` and `CriticModelActor`, including value loss computation, replay buffer management, and value clipping [openrlhf/cli/train_ppo_ray.py:119-127]().
- [Ray-based Distributed Orchestration](#4.5) — Describe how `RayActorGroup` manages model groups, placement groups for resource allocation, and distributed initialization across nodes [openrlhf/cli/train_ppo_ray.py:40-50](), [openrlhf/trainer/ray/launcher.py]().
- [vLLM Integration and Inference Acceleration](#4.6) — Detail the `LLMRayActor` and vLLM engine creation, including model weight updates, CUDA IPC optimization, prefix caching, and sleep mode [openrlhf/cli/train_ppo_ray.py:66-82]().
- [Hybrid Engine and Resource Colocation](#4.7) — Explain model colocation strategies (`colocate_actor_ref`, `colocate_critic_reward`, `colocate_all_models`), sleep mode coordination, and GPU memory sharing between training and inference [openrlhf/cli/train_ppo_ray.py:41-50](), [openrlhf/cli/train_ppo_ray.py:109-117]().

Sources: [openrlhf/cli/train_ppo_ray.py:19-185](), [openrlhf/trainer/ppo_trainer.py:148-181](), [openrlhf/trainer/ppo_trainer_async.py:58-64]()

## System Architecture

The PPO Training System uses a distributed actor model managed through Ray. The CLI entrypoint `train()` sets up placement groups (`placement_group`) and initializes the actor groups for the policy, critic, reward, and reference models [openrlhf/cli/train_ppo_ray.py:19-50]().

Title: "PPO Training System Component Hierarchy"
```mermaid
graph TB
    subgraph "CLI Entrypoint"
        CLI["openrlhf/cli/train_ppo_ray.py:train()"]
    end

    subgraph "Ray Cluster Infrastructure"
        PG["ray.util.placement_group.placement_group()"]
        VLLM["openrlhf/trainer/ray/create_vllm_engines()"]
        ActorGrp["openrlhf/trainer/ray/launcher.RayActorGroup<br/>(PolicyModelActor)"]
        CriticGrp["openrlhf/trainer/ray/launcher.RayActorGroup<br/>(CriticModelActor)"]
        RewardGrp["openrlhf/trainer/ray/launcher.RayActorGroup<br/>(RewardModelActor)"]
        RefGrp["openrlhf/trainer/ray/launcher.RayActorGroup<br/>(ReferenceModelActor)"]
    end

    subgraph "Trainer Orchestration"
        TrainerSync["openrlhf/trainer/ppo_trainer.PPOTrainer"]
        TrainerAsync["openrlhf/trainer/ppo_trainer_async.TrainingActor"]
    end

    CLI --> PG
    CLI --> VLLM
    CLI --> ActorGrp
    CLI --> CriticGrp
    CLI --> RewardGrp
    CLI --> RefGrp
    
    ActorGrp --> TrainerSync
    VLLM --> TrainerSync
    CriticGrp --> TrainerSync
    RewardGrp --> TrainerSync
    RefGrp --> TrainerSync

    ActorGrp --> TrainerAsync
    VLLM --> TrainerAsync
```

**Core Code Entities:**

| Component | Code Entity | File Path | Purpose |
|-----------|-------------|-----------|---------|
| CLI Entrypoint | `train()` | [openrlhf/cli/train_ppo_ray.py:19]() | Initializes Ray environment, placement groups, and actors |
| Sync Trainer | `PPOTrainer` | [openrlhf/trainer/ppo_trainer.py:151]() | Synchronous PPO training loop controller |
| Async Trainer | `TrainingActor` | [openrlhf/trainer/ppo_trainer_async.py:168]() | Asynchronous PPO training loop controller |
| Sample Generator | `SamplesGenerator` | [openrlhf/trainer/ppo_utils/samples_generator.py]() | Dispatches prompts to vLLM engines |
| Experience Maker | `RemoteExperienceMaker` | [openrlhf/trainer/ppo_utils/experience_maker.py:19]() | Computes rewards, values, and advantages |
| Actor Worker | `PolicyModelActor` | [openrlhf/trainer/ray/ppo_actor.py:37]() | Actor model worker wrapping DeepSpeed |
| Critic Worker | `CriticModelActor` | [openrlhf/trainer/ray/ppo_critic.py:24]() | Critic model worker wrapping DeepSpeed |

Sources: [openrlhf/cli/train_ppo_ray.py:19-185](), [openrlhf/trainer/ppo_trainer.py:151-186](), [openrlhf/trainer/ppo_trainer_async.py:168-178]()

## Training Loop Execution and Pipeline Subsystems

The training pipeline iterates through four distinct phases per update step: rollout generation via vLLM engines [openrlhf/cli/train_ppo_ray.py:66-82](), experience enrichment and advantage computation via `RemoteExperienceMaker` [openrlhf/trainer/ppo_trainer.py:178-181](), model optimization on training actors [openrlhf/cli/train_ppo_ray.py:84-127](), and parameter synchronization [openrlhf/trainer/ray/ppo_actor.py:105-148]().

Title: "PPO Training Loop Call Graph"
```mermaid
graph TB
    subgraph "Phase 1: Rollout"
        Gen["SamplesGenerator.generate_samples()<br/>openrlhf/trainer/ppo_utils/samples_generator.py"]
        VCall["batch_vllm_engine_call()<br/>openrlhf/trainer/ray/vllm_engine.py"]
        Gen --> VCall
    end

    subgraph "Phase 2: Experience Creation"
        ExpMake["RemoteExperienceMaker.make_experience_batch()<br/>openrlhf/trainer/ppo_utils/experience_maker.py"]
        AdvComp["compute_advantages_and_returns()"]
        ExpMake --> AdvComp
    end

    subgraph "Phase 3: Model Optimization"
        ActorTrain["ActorPPOTrainer.ppo_train()<br/>openrlhf/trainer/ray/ppo_actor.py"]
        CriticTrain["CriticPPOTrainer.ppo_train()<br/>openrlhf/trainer/ray/ppo_critic.py"]
    end

    subgraph "Phase 4: Weight Synchronization"
        Sync["ActorPPOTrainer.broadcast_to_vllm()<br/>openrlhf/trainer/ray/ppo_actor.py"]
    end

    VCall --> ExpMake
    AdvComp --> ActorTrain
    ActorTrain --> CriticTrain
    CriticTrain --> Sync
```

For detailed subsystems, see the respective child pages:
- **Experience Generation**: For rollout collection details, see [Experience Generation and Rollout Collection](#4.1).
- **Advantage Estimation**: For GAE and algorithm details, see [Advantage Computation and RL Algorithms](#4.2).
- **Actor Optimization**: For policy training details, see [Actor Training and Policy Optimization](#4.3).
- **Critic Value Estimation**: For value loss details, see [Critic Training and Value Estimation](#4.4).
- **Ray Orchestration**: For actor groups and placement groups, see [Ray-based Distributed Orchestration](#4.5).
- **vLLM Inference Acceleration**: For engine creation and weight updates, see [vLLM Integration and Inference Acceleration](#4.6).
- **Hybrid Engine Colocation**: For GPU memory sharing, see [Hybrid Engine and Resource Colocation](#4.7).

Sources: [openrlhf/cli/train_ppo_ray.py:66-127](), [openrlhf/trainer/ppo_trainer.py:178-181](), [openrlhf/trainer/ppo_utils/samples_generator.py]()

## Key Data Structure: Experience

The `Experience` dataclass acts as the primary data container transferred between rollout generation and model training [openrlhf/trainer/ppo_utils/experience.py](). It stores token sequences, attention masks, actor/reference log probabilities, value estimates, advantages, and scalar rewards. The `NaiveReplayBuffer` manages these `Experience` objects [openrlhf/trainer/ppo_utils/replay_buffer.py:17-58]().

Sources: [openrlhf/trainer/ppo_utils/experience.py](), [openrlhf/trainer/ppo_utils/replay_buffer.py:17-58]()

---

# Page: Experience Generation and Rollout Collection

# Experience Generation and Rollout Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/trainer/ppo_utils/experience.py](openrlhf/trainer/ppo_utils/experience.py)
- [openrlhf/trainer/ppo_utils/samples_generator.py](openrlhf/trainer/ppo_utils/samples_generator.py)
- [tests/test_experience.py](tests/test_experience.py)
- [tests/test_samples_generator.py](tests/test_samples_generator.py)

</details>



This page documents the rollout collection system in OpenRLHF's PPO training pipeline. The system consists of two main components: the `Experience` data structure (`openrlhf/trainer/ppo_utils/experience.py:29-69]`) that encapsulates training data, and the `SamplesGenerator` class (`openrlhf/trainer/ppo_utils/samples_generator.py:40-41`) that orchestrates prompt dispatch to vLLM engines and response collection.

For information on how experiences are processed to compute advantages and returns, see page 4.2. For the overall PPO training orchestration, see page 4. For vLLM engine implementation details, see page 4.6.

---

## Overview

Rollout collection is the initial phase of the PPO training loop. The `SamplesGenerator` class (`openrlhf/trainer/ppo_utils/samples_generator.py:40-41`) manages this process by:
1. **Data Loading**: Drawing prompts from `PromptDataset` via `_collect_prompt_batch()` (`openrlhf/trainer/ppo_utils/samples_generator.py:16-37`).
2. **vLLM Dispatch**: Dispatching prompts to vLLM actors using load-aware scheduling (`openrlhf/trainer/ppo_utils/samples_generator.py:175-202`).
3. **Asynchronous Collection**: Collecting generated responses asynchronously via Ray (`openrlhf/trainer/ppo_utils/samples_generator.py:161-166`).
4. **Experience Conversion**: Converting responses into `Experience` objects (`openrlhf/trainer/ppo_utils/experience.py:29-69`).
5. **Dynamic Filtering**: Optionally filtering samples based on reward scores (`openrlhf/trainer/ppo_utils/samples_generator.py:167-174`).

Sources: `[openrlhf/trainer/ppo_utils/samples_generator.py:40-269]`, `[openrlhf/trainer/ppo_utils/samples_generator.py:89-138]`

---

## Experience Data Structure

The `Experience` dataclass (`[openrlhf/trainer/ppo_utils/experience.py:29-69]()`) is the fundamental unit of data in PPO training. It encapsulates all information needed for a batch of training samples, including trajectory tokens, policy log-probabilities, and value estimates.

### Field Definitions

| Field | Type | Role | Description |
| :--- | :--- | :--- | :--- |
| `sequences` | `torch.Tensor` | `step` | `(B, T)` token ids [prompt + response] `[openrlhf/trainer/ppo_utils/experience.py:41]()` |
| `attention_mask` | `torch.LongTensor` | `step` | `(B, T)` binary mask `[openrlhf/trainer/ppo_utils/experience.py:42]()` |
| `action_mask` | `torch.BoolTensor` | `step` | `(B, A)` mask over response tokens `[openrlhf/trainer/ppo_utils/experience.py:43]()` |
| `action_log_probs` | `torch.Tensor` | `step` | log $\pi_\theta(a|s)$ current policy `[openrlhf/trainer/ppo_utils/experience.py:46]()` |
| `base_action_log_probs` | `torch.Tensor` | `step` | log $\pi_{\text{ref}}(a|s)$ reference policy `[openrlhf/trainer/ppo_utils/experience.py:47]()` |
| `rollout_log_probs` | `torch.Tensor` | `step` | log $\pi_{\text{old}}(a|s)$ rollout policy `[openrlhf/trainer/ppo_utils/experience.py:48]()` |
| `values` | `torch.Tensor` | `step` | $V(s)$ critic estimates `[openrlhf/trainer/ppo_utils/experience.py:51]()` |
| `returns` | `torch.Tensor` | `step` | $G_t$ target values `[openrlhf/trainer/ppo_utils/experience.py:52]()` |
| `advantages` | `torch.Tensor` | `step` | $\hat{A}(s,a)$ computed advantages `[openrlhf/trainer/ppo_utils/experience.py:53]()` |
| `rewards` | `torch.Tensor` | `episode` | $R$ scalar per sample `[openrlhf/trainer/ppo_utils/experience.py:57]()` |
| `scores` | `torch.Tensor` | `episode` | Binary score for dynamic filtering `[openrlhf/trainer/ppo_utils/experience.py:58]()` |
| `total_length` | `torch.Tensor` | `episode` | Prompt + response length `[openrlhf/trainer/ppo_utils/experience.py:61]()` |
| `mm_train_inputs` | `list` | `metadata` | VLM multimodal inputs (processed pixel values) `[openrlhf/trainer/ppo_utils/experience.py:68]()` |

Sources: `[openrlhf/trainer/ppo_utils/experience.py:29-69]()`

---

## Rollout Collection Architecture

The following diagram bridges natural language concepts to the underlying code entities in `SamplesGenerator` (`[openrlhf/trainer/ppo_utils/samples_generator.py:40-41]()`) and `Experience` (`[openrlhf/trainer/ppo_utils/experience.py:29-69]()`).

Diagram: Rollout Collection Code Architecture
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language & Execution Flow"]
        PromptLoading["Prompt Data Loading"]
        EngineDispatch["vLLM Engine Prompt Dispatch"]
        AsyncWait["Asynchronous Response Waiting"]
        Filtering["Dynamic Reward Filtering"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        PromptDataset["PromptDataset via prompts_dataloader"] --> CollectBatch["_collect_prompt_batch()"]
        CollectBatch --> Dispatch["_dispatch_prompts_to_vllm()"]
        Dispatch --> vLLMEngines["LLMRayActor instances in vllm_engines"]
        vLLMEngines --> RayWait["ray.wait() & ray.get()"]
        RayWait --> ProcessResp["_process_response_into_experience()"]
        ProcessResp --> ExpObj["Experience dataclass"]
        ExpObj --> FilterCheck{"dynamic_filtering_enable"}
        FilterCheck -->|"Passed"| BufferAdd["_sample_buffer.extend()"]
        FilterCheck -->|"Rejected"| Reload["Replace with new prompt"]
    end

    PromptLoading -.-> PromptDataset
    EngineDispatch -.-> Dispatch
    AsyncWait -.-> RayWait
    Filtering -.-> FilterCheck
```
Sources: `[openrlhf/trainer/ppo_utils/samples_generator.py:16-202]`, `[openrlhf/trainer/ppo_utils/experience.py:29-69]`

---

## SamplesGenerator Class Implementation

The `SamplesGenerator` class (`[openrlhf/trainer/ppo_utils/samples_generator.py:40-59]()`) orchestrates rollout collection. It maintains a `_sample_buffer` (`[openrlhf/trainer/ppo_utils/samples_generator.py:98]()`) to decouple vLLM generation batch sizes from PPO training batch sizes.

```mermaid
sequenceDiagram
    participant Trainer as "PPOTrainer"
    participant SG as "SamplesGenerator"
    participant DL as "DataLoader"
    participant vLLM as "LLMRayActor"
    participant Ray as "Ray"

    Trainer->>SG: generate_samples(**generate_kwargs)
    alt vllm.enable_sleep
        SG->>vLLM: batch_vllm_engine_call('wake_up')
    end
    SG->>SG: _generate_vllm(num_prompts=gen_batch_size)
    SG->>DL: _collect_prompt_batch(num_prompts)
    DL-->>SG: prompts, labels, images, exhausted
    SG->>SG: _dispatch_prompts_to_vllm(...)
    loop For each prompt
        SG->>vLLM: generate_responses.remote()
    end
    loop While pending_refs not empty
        SG->>Ray: ray.wait(pending_refs)
        Ray-->>SG: ready_refs, pending_refs
        SG->>Ray: ray.get(ref)
        Ray-->>SG: List[response_dict]
        SG->>SG: _process_response_into_experience()
    end
    alt vllm.enable_sleep
        SG->>vLLM: batch_vllm_engine_call('sleep')
    end
    SG-->>Trainer: rollout_samples, filter_pass_rate, prompts_consumed, exhausted
```
Sources: `[openrlhf/trainer/ppo_utils/samples_generator.py:89-174]`, `[openrlhf/trainer/ray/vllm_engine.py:10-11]`

---

## vLLM Dispatch and Response Processing

The `_dispatch_prompts_to_vllm()` method distributes prompts across vLLM engines using a heap-based load balancing algorithm (`[openrlhf/trainer/ppo_utils/samples_generator.py:175-202]()`).

- **Query Load**: Queries pending request counts from all engines using `get_num_unfinished_requests()` (`[openrlhf/trainer/ppo_utils/samples_generator.py:180-181]()`).
- **Heap Init**: Builds a min-heap with `(count, engine_idx)` (`[openrlhf/trainer/ppo_utils/samples_generator.py:183-184]()`).
- **Scheduling**: Assigns each prompt to the least-loaded engine (`[openrlhf/trainer/ppo_utils/samples_generator.py:187-191]()`).
- **Multimodal Support**: Dispatches the `generate_responses` remote call to `LLMRayActor`, including VLM `images` if provided (`[openrlhf/trainer/ppo_utils/samples_generator.py:195-200]()`).

Sources: `[openrlhf/trainer/ppo_utils/samples_generator.py:175-202]()`

---

## Dynamic Filtering Mechanism

Dynamic filtering rejects samples based on reward scores before training, which is particularly useful for tasks with binary verifiers (`[openrlhf/trainer/ppo_utils/samples_generator.py:167-174]()`).

- **Logic**: If `dynamic_filtering_enable` is true, the generator calculates the average reward for the group of samples generated from a single prompt. If `avg_reward` falls outside the allowed range, the entire group is discarded (`[openrlhf/trainer/ppo_utils/samples_generator.py:169-174]()`).
- **Replacement**: When a sample is rejected, the generator pulls a replacement prompt from the dataloader iterator (`[openrlhf/trainer/ppo_utils/samples_generator.py:16-37]()`) and dispatches a new vLLM request to maintain the target batch size.

Sources: `[openrlhf/trainer/ppo_utils/samples_generator.py:16-37]`, `[openrlhf/trainer/ppo_utils/samples_generator.py:167-174]`

---

# Page: Advantage Computation and RL Algorithms

# Advantage Computation and RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/simplicity-first/SKILL.md](.claude/skills/simplicity-first/SKILL.md)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [openrlhf/trainer/ppo_utils/experience_maker.py](openrlhf/trainer/ppo_utils/experience_maker.py)
- [openrlhf/trainer/ppo_utils/kl_controller.py](openrlhf/trainer/ppo_utils/kl_controller.py)
- [openrlhf/trainer/ppo_utils/length_penalty.py](openrlhf/trainer/ppo_utils/length_penalty.py)
- [tests/test_reward_shaping.py](tests/test_reward_shaping.py)

</details>



This page documents the advantage computation pipeline and RL algorithms implemented in OpenRLHF's PPO training system. It covers the `RemoteExperienceMaker` class, which orchestrates model forward passes and computes advantages using various algorithms (GAE, REINFORCE, RLOO, GRPO), along with advanced reward shaping and length penalty mechanisms (DAPO, ProRL).

---

## Overview

The `RemoteExperienceMaker` serves as the bridge between rollout generation and policy training. It transforms raw rollout samples (token sequences with associated metadata) into complete `Experience` objects containing all necessary signals for RL training: action log probabilities, value estimates, rewards, advantages, and returns [openrlhf/trainer/ppo_utils/experience_maker.py:80-96]().

### Experience Making Pipeline

```mermaid
graph TB
    subgraph "Rollout"
        A["Rollout Samples<br/>(from SamplesGenerator)"]
    end
    subgraph "Batching"
        B["split_rollout_samples()<br/>Batch by micro_rollout_batch_size<br/>or dynamic batching"]
    end
    subgraph "Model Forward Passes"
        C1["Actor Forward<br/>→ action_log_probs"]
        C2["Ref Forward<br/>→ base_action_log_probs"]
        C3["Critic Forward<br/>→ values"]
        C4["Reward Model Forward<br/>→ rewards"]
    end
    subgraph "Advantage & Shaping"
        D["compute_advantages_and_returns()<br/>- Length penalties<br/>- KL penalty<br/>- Advantage estimation"]
    end
    subgraph "Output"
        E["Complete Experience Objects<br/>(ready for training)"]
    end

    A --> B
    B --> C1
    B --> C2
    B --> C3
    B --> C4
    C1 --> D
    C2 --> D
    C3 --> D
    C4 --> D
    D --> E
```

Sources: [openrlhf/trainer/ppo_utils/experience_maker.py:80-96](), [openrlhf/trainer/ppo_utils/experience_maker.py:113-238]()

---

## RemoteExperienceMaker Architecture

The `RemoteExperienceMaker` class [openrlhf/trainer/ppo_utils/experience_maker.py:19]() orchestrates distributed model inference across Ray actor groups to compute all components needed for advantage calculation.

### Initialization and Dependencies

The `RemoteExperienceMaker` is initialized with references to all model groups and the KL controller [openrlhf/trainer/ppo_utils/experience_maker.py:20-42]():

| Component | Type | Purpose |
|-----------|------|---------|
| `actor_model_group` | `RayActorGroup` | Compute action log probabilities from current policy [openrlhf/trainer/ppo_utils/experience_maker.py:37]() |
| `critic_model_group` | `RayActorGroup` | Compute value estimates (PPO only) [openrlhf/trainer/ppo_utils/experience_maker.py:38]() |
| `reward_model_group` | `RayActorGroup` | Compute rewards (if using pre-trained RM) [openrlhf/trainer/ppo_utils/experience_maker.py:39]() |
| `initial_model_group` | `RayActorGroup` | Compute reference log probabilities for KL penalty [openrlhf/trainer/ppo_utils/experience_maker.py:40]() |
| `kl_ctl` | `KLController` | Adaptive or fixed KL coefficient [openrlhf/trainer/ppo_utils/experience_maker.py:42]() |
| `advantage_estimator` | `str` | Algorithm selector (via `args.algo.advantage.estimator`) [openrlhf/trainer/ppo_utils/experience_maker.py:35]() |

Sources: [openrlhf/trainer/ppo_utils/experience_maker.py:20-42]()

### Batch Splitting Strategy

Before model inference, rollout samples are split into micro-batches via `split_rollout_samples` [openrlhf/trainer/ppo_utils/experience_maker.py:44](). The splitting strategy depends on the `dynamic_batch_enable` flag [openrlhf/trainer/ppo_utils/experience_maker.py:49]():

```mermaid
graph TD
    A["Rollout Samples<br/>(List[Experience])"] --> B{"Dynamic Batching Enabled?"}
    B -- "Yes" --> C["Calculate total_length<br/>for each sample"]
    C --> D["get_seqlen_balanced_partitions()<br/>Balance token distribution<br/>across micro-batches"]
    B -- "No" --> E["Split by<br/>rollout.micro_batch_size"]
    D --> F["MicroBatches<br/>(List[Experience])"]
    E --> F
```

**Dynamic batching** optimizes GPU utilization by balancing the total number of tokens per batch rather than number of sequences [openrlhf/trainer/ppo_utils/experience_maker.py:49-65]().

Sources: [openrlhf/trainer/ppo_utils/experience_maker.py:44-77](), [openrlhf/utils/seqlen_balancing.py:1-20]()

---

## Model Forward Passes

The `make_experience` method [openrlhf/trainer/ppo_utils/experience_maker.py:113]() orchestrates parallel forward passes across all model groups using Ray's asynchronous interface.

### Forward Pass Orchestration

```mermaid
sequenceDiagram
    participant EM as "RemoteExperienceMaker"
    participant Actor as "actor_model_group"
    participant Ref as "initial_model_group"
    participant Critic as "critic_model_group"
    participant RM as "reward_model_group"
    
    Note over EM: For each micro-batch
    
    par Parallel Model Calls
        EM->>Actor: _dispatch_forward(forward)
        EM->>Ref: _dispatch_forward(forward)
        EM->>Critic: _dispatch_forward(forward)
        alt Use Reward Model
            EM->>RM: _dispatch_forward(forward)
        end
    end
    
    Actor-->>EM: action_log_probs
    Ref-->>EM: base_action_log_probs
    Critic-->>EM: values
    RM-->>EM: rewards
    
    Note over EM: All results ready,<br/>proceed to advantage calculation
```

Sources: [openrlhf/trainer/ppo_utils/experience_maker.py:113-186](), [openrlhf/trainer/ppo_utils/experience_maker.py:100-106]()

---

## Advantage Computation Algorithms

OpenRLHF supports multiple RL algorithms through the `--algo.advantage.estimator` flag [openrlhf/trainer/ppo_utils/experience_maker.py:35](). Supported estimators include `gae`, `reinforce`, `reinforce_baseline`, `rloo`, `group_norm` (GRPO), `dr_grpo`, and `flash_reinforce` [tests/test_reward_shaping.py:28-30]().

### Algorithm Selection

```mermaid
graph TD
    A["compute_advantages_and_returns()"] --> B["Check args.algo.advantage.estimator"]
    B -->|"gae"| C["GAE (Generalized Advantage Estimation)<br/>Default PPO algorithm with value critic"]
    B -->|"reinforce"| D["REINFORCE++<br/>Raw return-based policy gradient"]
    B -->|"reinforce_baseline"| E["REINFORCE++-baseline<br/>Mean reward baseline subtraction"]
    B -->|"rloo"| F["RLOO (REINFORCE Leave-One-Out)<br/>Leave-one-out rollout baseline"]
    B -->|"group_norm / dr_grpo"| G["GRPO / DR-GRPO<br/>Group-normalized group relative policy optimization"]
    B -->|"flash_reinforce"| H["Flash REINFORCE<br/>Batch-mean centered rollout baseline"]
```

Sources: [openrlhf/trainer/ppo_utils/experience_maker.py:35](), [tests/test_reward_shaping.py:28-30]()

---

## Reward Shaping and Length Penalty Mechanisms

Before advantage computation, rewards undergo transformation via length penalties, KL divergence penalties, and normalization.

### Reward Processing Pipeline

```mermaid
graph TB
    A["Raw Rewards<br/>(from RM or agent)"] --> B["Length Penalty<br/>apply_length_penalties()"]
    B --> C["KL Penalty<br/>-kl_coef * KL_divergence"]
    C --> D["Reward Normalization<br/>--normalize_reward"]
    D --> E["Shaped Rewards<br/>(used for advantage calculation)"]
```

Sources: [openrlhf/trainer/ppo_utils/length_penalty.py:109-153]()

### DAPO Overlong Penalty

The DAPO-style overlong penalty penalizes responses exceeding `(max_new_tokens - overlong_buffer_len)` [openrlhf/trainer/ppo_utils/length_penalty.py:16-58]().
- **Formula:** `penalty = -min(exceed_len, buffer_len) / buffer_len * penalty_factor` [openrlhf/trainer/ppo_utils/length_penalty.py:26]()
- **Parameters:** `--reward.overlong_buffer_len`, `--reward.overlong_penalty_factor` [examples/scripts/train_prorlv2_math_hybrid_engine.sh:95-96]()

Sources: [openrlhf/trainer/ppo_utils/length_penalty.py:16-58]()

### ProRL Stop Properly Penalty

The ProRL-style stop properly penalty addresses truncated samples where `finish_reason == "length"` [openrlhf/trainer/ppo_utils/length_penalty.py:61-106]().
- **Parameters:** `--reward.stop_properly_penalty_coef` [examples/scripts/train_prorlv2_math_hybrid_engine.sh:100]()
- **Behavior:** If `stop_properly_penalty_coef >= 0`, rewards are scaled by this coefficient `[0, 1]`. If `< 0`, truncated samples receive a fixed negative reward override [openrlhf/trainer/ppo_utils/length_penalty.py:70-72]().

Sources: [openrlhf/trainer/ppo_utils/length_penalty.py:61-106]()

---

## Natural Language to Code Entity Space

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NL1["Policy (Actor)"]
        NL2["Value Function (Critic)"]
        NL3["Environment (Reward)"]
        NL4["Experience Container"]
        NL5["Length Penalty"]
    end

    subgraph "Code Entity Space"
        CE1["actor_model_group<br/>(RayActorGroup)"]
        CE2["critic_model_group<br/>(RayActorGroup)"]
        CE3["reward_model_group<br/>(RayActorGroup)"]
        CE4["Experience Class<br/>(openrlhf/trainer/ppo_utils/experience.py)"]
        CE5["RemoteExperienceMaker<br/>(openrlhf/trainer/ppo_utils/experience_maker.py)"]
        CE6["apply_length_penalties<br/>(openrlhf/trainer/ppo_utils/length_penalty.py)"]
    end

    NL1 --- CE1
    NL2 --- CE2
    NL3 --- CE3
    NL4 --- CE4
    NL5 --- CE6
    CE5 --- CE1
    CE5 --- CE2
    CE5 --- CE3
```

Sources: [openrlhf/trainer/ppo_utils/experience_maker.py:19-42](), [openrlhf/trainer/ppo_utils/length_penalty.py:109-122]()

---

# Page: Actor Training and Policy Optimization

# Actor Training and Policy Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/trainer/ray/ppo_actor.py](openrlhf/trainer/ray/ppo_actor.py)
- [tests/test_ppo_trainer.py](tests/test_ppo_trainer.py)

</details>



## Purpose and Scope

This document covers the actor model training subsystem in OpenRLHF's PPO implementation, focusing on policy optimization and weight management. It documents the `ActorPPOTrainer` class [openrlhf/trainer/ray/ppo_actor.py:37](), `PolicyLoss` computation [openrlhf/models/loss.py:116]() with multiple variants (PPO, GSPO, Dual-clip), the training loop, and weight synchronization mechanisms to vLLM engines.

For experience generation and rollout collection, see [Experience Generation and Rollout Collection](4.1). For advantage computation algorithms, see [Advantage Computation and RL Algorithms](4.2). For distributed orchestration, see [Ray-based Distributed Orchestration](4.5).

Sources: [openrlhf/trainer/ray/ppo_actor.py:37](), [openrlhf/models/loss.py:116]()

## ActorPPOTrainer Architecture

The `ActorPPOTrainer` class [openrlhf/trainer/ray/ppo_actor.py:37-154]() is the core component responsible for training the actor (policy) model during PPO training. It manages the replay buffer, executes training epochs, computes policy losses, and synchronizes weights with vLLM engines.

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `actor` | `Actor` | The policy model being trained [openrlhf/trainer/ray/ppo_actor.py:69]() |
| `ema_model` | `Actor` | Optional exponential moving average model for stability [openrlhf/trainer/ray/ppo_actor.py:70]() |
| `actor_optim` | `Optimizer` | Optimizer for actor parameters [openrlhf/trainer/ray/ppo_actor.py:71]() |
| `actor_scheduler` | Scheduler | Learning rate scheduler [openrlhf/trainer/ray/ppo_actor.py:72]() |
| `actor_loss_fn` | `PolicyLoss` | Policy loss function with configurable variants [openrlhf/trainer/ray/ppo_actor.py:76-86]() |
| `replay_buffer` | `NaiveReplayBuffer` | Stores experiences for training [openrlhf/trainer/ray/ppo_actor.py:91-97]() |
| `vllm_engines` | `List` | References to vLLM engines for weight sync [openrlhf/trainer/ray/ppo_actor.py:73]() |

### System Architecture and Code Entities

The following diagram bridges the logical RL training space with the specific code entities in the OpenRLHF codebase.

```mermaid
graph TB
    subgraph "ActorPPOTrainer_[openrlhf/trainer/ray/ppo_actor.py]"
        ReplayBuffer["NaiveReplayBuffer<br/>[openrlhf/trainer/ray/ppo_actor.py]"]
        Actor["Actor_Model<br/>[openrlhf/models/actor.py]"]
        EMA["EMA_Model<br/>(Optional_Actor)"]
        PolicyLoss["PolicyLoss<br/>[openrlhf/models/loss.py]"]
        Optimizer["Actor_Optimizer<br/>(torch.optim.Optimizer)"]
    end
    
    subgraph "Training_Execution"
        Experience["Experience_Object<br/>[openrlhf/trainer/ppo_utils/experience.py]"]
        TrainLoop["ppo_train()<br/>[openrlhf/trainer/ray/ppo_actor.py:153]"]
        ForwardPass["training_step()<br/>[openrlhf/trainer/ray/ppo_actor.py:222]"]
        Backward["strategy.backward()<br/>[openrlhf/trainer/ray/ppo_actor.py:288]"]
        OptimStep["optimizer_step()<br/>[openrlhf/trainer/ray/ppo_actor.py:289]"]
    end
    
    subgraph "Weight_Synchronization"
        VLLMEngines["LLMRayActor<br/>[openrlhf/trainer/ray/vllm_engine.py]"]
        BroadcastWeights["broadcast_to_vllm()<br/>[openrlhf/trainer/ray/ppo_actor.py:315]"]
    end
    
    Experience --> ReplayBuffer
    ReplayBuffer --> TrainLoop
    TrainLoop --> ForwardPass
    ForwardPass --> Actor
    ForwardPass --> PolicyLoss
    PolicyLoss --> Backward
    Backward --> OptimStep
    OptimStep --> Actor
    OptimStep --> EMA
    Actor --> BroadcastWeights
    BroadcastWeights --> VLLMEngines
```

Sources: [openrlhf/trainer/ray/ppo_actor.py:37-154](), [openrlhf/models/loss.py:116-165](), [openrlhf/trainer/ray/ppo_actor.py:222-289]()

## Policy Loss Computation

The `PolicyLoss` class [openrlhf/models/loss.py:116-220]() implements multiple policy loss variants for PPO training, including standard PPO, dual-clip PPO, GSPO, and vLLM importance sampling corrections.

### Policy Loss Logic Flow

```mermaid
graph TB
    subgraph "PolicyLoss.forward()_[openrlhf/models/loss.py:155]"
        Input["log_probs,_old_log_probs,<br/>advantages,_rollout_log_probs"]
        
        subgraph "Ratio_Calculation"
            PPO_Ratio["PPO:_exp(log_probs_-_old_log_probs)<br/>[openrlhf/models/loss.py:169]"]
            GSPO_Ratio["GSPO:_exp(mean(log_ratio))<br/>[openrlhf/models/loss.py:177]"]
        end
        
        subgraph "Clipping_Mechanism"
            Surr1["surr1_=_ratio_*_advantages"]
            Surr2["surr2_=_clamp(ratio)_*_advantages"]
            StandardClip["min(surr1,_surr2)<br/>[openrlhf/models/loss.py:187]"]
            DualClip["max(clip1,_dual_clip_*_adv)<br/>[openrlhf/models/loss.py:192]"]
        end
        
        subgraph "vLLM_Off-Policy_Correction_[openrlhf/models/loss.py:197]"
            TIS["TIS:_clamp(vllm_is)<br/>[openrlhf/models/loss.py:216]"]
            ICEPOP["ICEPOP:_token_mask<br/>[openrlhf/models/loss.py:201]"]
            SeqMaskTIS["seq-mask-tis:_seq_mask<br/>[openrlhf/models/loss.py:206]"]
        end
        
        FinalLoss["loss_=_aggregate_loss(loss)<br/>[openrlhf/models/loss.py:227]"]
    end
    
    Input --> PPO_Ratio
    Input --> GSPO_Ratio
    PPO_Ratio --> Surr1
    GSPO_Ratio --> Surr1
    Surr1 --> Surr2
    Surr2 --> StandardClip
    StandardClip --> DualClip
    DualClip --> TIS
    TIS --> FinalLoss
```

Sources: [openrlhf/models/loss.py:116-227]()

### Loss Variants and Formulas

| Variant | Logic | Code Pointer |
|:---|:---|:---|
| **Standard PPO** | Computes token-level ratios and applies `min(ratio * A, clamp(ratio) * A)`. | [openrlhf/models/loss.py:167-187]() |
| **Dual-Clip PPO** | Adds a lower bound for negative advantages: `max(clip1, dual_clip * A)`. | [openrlhf/models/loss.py:189-194]() |
| **GSPO** | Sequence-level ratio: `exp(mean(log_probs - old_log_probs))` across tokens. | [openrlhf/models/loss.py:170-180]() |
| **TIS Correction** | Token-level importance sampling: `clamp(exp(old - rollout), low, high)`. | [openrlhf/models/loss.py:215-217]() |
| **ICEPOP** | Filters tokens where IS ratio is outside `[low, high]` interval. | [openrlhf/models/loss.py:200-205]() |

Sources: [openrlhf/models/loss.py:167-217]()

## Training Loop and Optimization

### Replay Buffer and Dynamic Batching

The `NaiveReplayBuffer` [openrlhf/trainer/ray/ppo_actor.py:91]() stores experiences and handles sequence length balancing. When `dynamic_batch_enable` is active, the buffer performs `setup_dynamic_batch` [openrlhf/trainer/ray/ppo_actor.py:155-156]() to partition samples into micro-batches that fit within GPU memory constraints using sequence length balancing functions.

### Loss Aggregation and Normalization

OpenRLHF implements precise loss normalization to ensure consistency across different data-parallel (DP) sizes and gradient accumulation steps (GAS).

*   **`aggregate_loss`**: Reduces per-token loss matrices into scalars [openrlhf/models/loss.py:11-40](). It supports `token_level_loss` (masked-sum / global token count) and sample-level loss (mean of per-sequence means).
*   **`iter_grad_accum_global_norm`**: Groups micro-batches into windows of GAS and provides consistent global normalizers across the entire optimizer step [openrlhf/utils/loss_utils.py:26](). This prevents bias when micro-batches have uneven token counts.

### Training Step Execution

The `training_step()` method performs the optimization for a single micro-batch of experience [openrlhf/trainer/ray/ppo_actor.py:222]().

1.  **Forward Pass**: The actor model computes action log probabilities [openrlhf/trainer/ray/ppo_actor.py:234-242]().
2.  **Loss Aggregation**:
    *   `actor_loss`: From `PolicyLoss` [openrlhf/trainer/ray/ppo_actor.py:245-255]().
    *   `kl_loss`: Optional KL divergence penalty against reference model [openrlhf/trainer/ray/ppo_actor.py:257-265]().
    *   `aux_loss`: Load balancing loss for MoE architectures (e.g., Mixtral) [openrlhf/trainer/ray/ppo_actor.py:267-272]().
    *   `entropy_loss`: Encourages exploration via policy entropy [openrlhf/trainer/ray/ppo_actor.py:274-279]().
3.  **Backpropagation**: Calls `strategy.backward()` [openrlhf/trainer/ray/ppo_actor.py:288]().
4.  **Optimizer Step**: Calls `strategy.optimizer_step()` which handles gradient clipping and parameter updates [openrlhf/trainer/ray/ppo_actor.py:289-293]().
5.  **EMA Update**: Updates the `ema_model` parameters if enabled [openrlhf/trainer/ray/ppo_actor.py:295-300]().

Sources: [openrlhf/trainer/ray/ppo_actor.py:155-313](), [openrlhf/models/loss.py:11-39](), [openrlhf/utils/loss_utils.py:26]()

## Weight Synchronization to vLLM

After a training stage (one or more PPO epochs), the updated actor weights must be synchronized to the vLLM inference engines [openrlhf/trainer/ray/ppo_actor.py:315]().

### Sync Mechanism Initialization

The synchronization process group is established during trainer initialization [openrlhf/trainer/ray/ppo_actor.py:102-153]().

*   **NCCL Backend**: Creates a torch distributed group including the DeepSpeed rank 0 and all vLLM engine ranks [openrlhf/trainer/ray/ppo_actor.py:110-153]().
*   **CUDA IPC**: If models are colocated on the same GPUs and async is disabled, OpenRLHF uses CUDA Inter-Process Communication for zero-copy weight sharing [openrlhf/trainer/ray/ppo_actor.py:101]().

### Synchronization Methods

| Method | Implementation | Context |
|:---|:---|:---|
| `broadcast_to_vllm` | [openrlhf/trainer/ray/ppo_actor.py:315]() | Main entry point for synchronization. |
| `_broadcast_param` | [openrlhf/trainer/ray/ppo_actor.py:327]() | Standard NCCL broadcast for distributed engines. |
| `_handle_cuda_ipc` | [openrlhf/trainer/ray/ppo_actor.py:345]() | High-performance sync for colocated training/inference. |

For ZeRO-3, the trainer gathers sharded parameters on rank 0 before broadcasting to vLLM [openrlhf/trainer/ray/ppo_actor.py:379-393]().

Sources: [openrlhf/trainer/ray/ppo_actor.py:102-153](), [openrlhf/trainer/ray/ppo_actor.py:315-398]()

## Ray Actor Implementation

The `PolicyModelActor` wraps the trainer in a Ray actor for distributed orchestration [openrlhf/trainer/ray/ppo_actor.py:33]().

### Key Ray Methods

*   **`init_model_from_pretrained`**: Initializes the actor model, optimizer, and DeepSpeed engine [openrlhf/trainer/ray/ppo_actor.py:403-505]().
*   **`forward`**: Computes log probabilities for experience making [openrlhf/trainer/ray/ppo_actor.py:527-545]().
*   **`fit`**: Triggers the `ppo_train` loop on the accumulated buffer [openrlhf/trainer/ray/ppo_actor.py:507-515]().
*   **`save_model`**: Saves checkpoints in DeepSpeed or HuggingFace format [openrlhf/trainer/ray/ppo_actor.py:562-581]().
*   **`offload_states` / `reload_states`**: Support for "Sleep Mode" via `offload_deepspeed_states` to share GPU memory between training and inference [openrlhf/trainer/ray/ppo_actor.py:556-560]().

Sources: [openrlhf/trainer/ray/ppo_actor.py:33](), [openrlhf/trainer/ray/ppo_actor.py:401-582]()

## Configuration Summary

The behavior of the actor training is controlled by arguments initialized in the CLI entrypoint and passed to the trainer.

| Argument | Code Pointer |
|:---|:---|
| `vllm_sync_backend` | [openrlhf/trainer/ray/ppo_actor.py:102]() |
| `dual_clip` | [openrlhf/trainer/ray/ppo_actor.py:79]() |
| `enable_vllm_is_correction` | [openrlhf/trainer/ray/ppo_actor.py:81]() |

Sources: [openrlhf/trainer/ray/ppo_actor.py:76-88]()

---

# Page: Critic Training and Value Estimation

# Critic Training and Value Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/models/loss.py](openrlhf/models/loss.py)
- [openrlhf/trainer/ppo_utils/replay_buffer.py](openrlhf/trainer/ppo_utils/replay_buffer.py)
- [openrlhf/trainer/ray/ppo_critic.py](openrlhf/trainer/ray/ppo_critic.py)
- [openrlhf/utils/loss_utils.py](openrlhf/utils/loss_utils.py)
- [tests/test_loss_aggregation.py](tests/test_loss_aggregation.py)

</details>



## Purpose and Scope

The critic (value network) estimates expected cumulative rewards $V(s)$ for computing advantages in PPO training. This page documents the implementation of the critic training pipeline, focusing on the coordination between the Ray-distributed actor/critic and the specialized PPO trainer.

Key components covered include:
- **`CriticPPOTrainer`**: Training loop orchestration, loss computation, and replay buffer management [openrlhf/trainer/ray/ppo_critic.py:26-63]().
- **`CriticModelActor`**: Ray-distributed wrapper for multi-GPU critic training and inference [openrlhf/trainer/ray/ppo_critic.py]().
- **`ValueLoss`**: MSE-based value loss with PPO-style value clipping [openrlhf/models/loss.py]().
- **`NaiveReplayBuffer`**: Experience storage with support for CPU offloading and dynamic batching [openrlhf/trainer/ppo_utils/replay_buffer.py:17-48]().

Sources: [openrlhf/trainer/ray/ppo_critic.py:26-63](), [openrlhf/trainer/ppo_utils/replay_buffer.py:17-48]()

---

## Critic Architecture and Distributed Role

The critic model in OpenRLHF is typically a transformer-based LLM with a regression head, initialized via `get_llm_for_sequence_regression`. It predicts a scalar value for each token in the response sequence.

### Code Entity Space Mapping

The following diagram bridges the conceptual RL components to specific classes and functions in the codebase.

**System Architecture to Code Entities**
```mermaid
graph TB
    subgraph "Ray Orchestration Layer"
        CMA["CriticModelActor"]
    end

    subgraph "Training Engine"
        CPT["CriticPPOTrainer"]
        NRB["NaiveReplayBuffer"]
        VL["ValueLoss"]
    end

    subgraph "Model Layer"
        GLSR["get_llm_for_sequence_regression"]
        DS["DeepspeedStrategy"]
    end

    CMA -->|owns| CPT
    CPT -->|uses| NRB
    CPT -->|calls| VL
    CMA -->|initializes| GLSR
    CMA -->|uses| DS
```
Sources: [openrlhf/trainer/ray/ppo_critic.py:26-60](), [openrlhf/trainer/ppo_utils/replay_buffer.py:17-48](), [openrlhf/models/loss.py]()

---

## CriticPPOTrainer Class

The `CriticPPOTrainer` manages the local training loop on each GPU. It handles data loading from the replay buffer, forward/backward passes, and optimizer steps [openrlhf/trainer/ray/ppo_critic.py:26-184]().

### Replay Buffer Management
The trainer utilizes a `NaiveReplayBuffer` [openrlhf/trainer/ray/ppo_critic.py:52-58]() which supports:
- **CPU Offloading**: Moving `Experience` objects to CPU memory to save GPU VRAM during the collection phase [openrlhf/trainer/ppo_utils/replay_buffer.py:50-52]().
- **Dynamic Batching**: Adjusting batch sizes based on sequence lengths to maximize throughput and minimize padding via `setup_dynamic_batch` [openrlhf/trainer/ray/ppo_critic.py:67-68](), [openrlhf/trainer/ppo_utils/replay_buffer.py:91-145]().
- **Sequence Balancing**: Ensuring different data parallel ranks have similar total token counts via `get_seqlen_balanced_partitions` [openrlhf/trainer/ppo_utils/replay_buffer.py:134-144]().

### The Training Loop
The `ppo_train` method iterates through the replay buffer for a configured number of epochs [openrlhf/trainer/ray/ppo_critic.py:65-119](). It uses `iter_grad_accum_global_norm` when dynamic batching is disabled to ensure that loss normalization is performed over the entire optimizer-step window [openrlhf/trainer/ray/ppo_critic.py:99-101](), [openrlhf/utils/loss_utils.py:80-92]().

**Critic Training Data Flow**
```mermaid
sequenceDiagram
    participant RB as NaiveReplayBuffer
    participant DL as DataLoader
    participant CPT as CriticPPOTrainer
    participant DS as DeepspeedStrategy

    CPT->>RB: setup_dynamic_batch()
    CPT->>DL: Iterate batches
    loop Each Batch
        DL->>CPT: Experience Object
        CPT->>CPT: training_step(experience)
        Note over CPT: Compute ValueLoss
        CPT->>DS: backward(loss)
        CPT->>DS: optimizer_step()
        CPT->>DS: all_reduce(status)
    end
```
Sources: [openrlhf/trainer/ray/ppo_critic.py:65-119](), [openrlhf/trainer/ray/ppo_critic.py:170-175](), [openrlhf/trainer/ppo_utils/replay_buffer.py:91-145](), [openrlhf/utils/loss_utils.py:80-105]()

---

## Value Loss and Clipping

OpenRLHF implements a clipped value loss to stabilize training, preventing the value function from changing too drastically in a single update.

### ValueLoss Implementation
The `ValueLoss` class computes the Mean Squared Error (MSE) between predicted values and returns, incorporating PPO-style value clipping [openrlhf/trainer/ray/ppo_critic.py:60]().

**Loss Calculation Logic:**
1. **Unclipped Loss**: $(V_{pred} - R)^2$
2. **Clipped Value**: $V_{old} + \text{clamp}(V_{pred} - V_{old}, -\epsilon, \epsilon)$
3. **Clipped Loss**: $(V_{clipped} - R)^2$
4. **Final Loss**: The `ValueLoss` function handles masking via `action_mask` to ensure only response tokens contribute to the gradient, then aggregates the loss using `aggregate_loss` [openrlhf/models/loss.py:11-40]().

The trainer also computes `loss_batch_info` (DP size, total tokens, global batch size) via `get_loss_batch_info` to ensure correct gradient aggregation across the distributed cluster [openrlhf/trainer/ray/ppo_critic.py:132-140](), [openrlhf/utils/loss_utils.py:15-51]().

Sources: [openrlhf/trainer/ray/ppo_critic.py:132-158](), [openrlhf/utils/loss_utils.py:15-51](), [openrlhf/models/loss.py:11-40]()

---

## CriticModelActor: Ray Distributed Wrapper

The `CriticModelActor` is a Ray remote class that encapsulates the model and trainer for distributed execution, inheriting from `BaseModelActor` [openrlhf/trainer/ray/ppo_critic.py:23]().

### Key Functions

| Function | Description |
| :--- | :--- |
| `init_model_from_pretrained` | Initializes the regression model, optimizer, and scheduler using DeepSpeed strategy. |
| `forward` | Performs inference to get values for advantage computation; returns results to CPU. |
| `append` | Adds new experiences to the local `NaiveReplayBuffer` [openrlhf/trainer/ppo_utils/replay_buffer.py:50-60](). |
| `fit` | Triggers the `ppo_train` loop across all epochs [openrlhf/trainer/ray/ppo_critic.py:65-119](). |
| `offload_states` | Offloads DeepSpeed optimizer states to CPU to free GPU memory [openrlhf/utils/deepspeed/deepspeed_utils.py:17-19](). |

Sources: [openrlhf/trainer/ray/ppo_critic.py](), [openrlhf/utils/deepspeed/deepspeed_utils.py:16-19]()

---

## Value Estimation and Reward Normalization

During initialization, the critic can be configured to normalize rewards. This is critical for training stability when reward scales vary significantly across tasks.

### Normalization Logic
The critic model tracks statistics of rewards if reward normalization is enabled via the regression head setup. These parameters are tracked to ensure consistency during training and inference.

### Inference Flow
During the PPO experience generation phase, the experience maker calls the critic's `forward` method to get "old values" for Generalized Advantage Estimation (GAE) [openrlhf/trainer/ray/ppo_critic.py:142-149]().

**Critic Inference Flow**
```mermaid
graph LR
    subgraph "CriticModelActor_forward"
        Input["sequences"] --> Eval["self.model.eval()"]
        Eval --> NoGrad["torch.no_grad()"]
        NoGrad --> Model["self.model(sequences)"]
        Model --> CPU["to('cpu')"]
        CPU --> Output["values"]
    end
```
Sources: [openrlhf/trainer/ray/ppo_critic.py:142-149]()

---

## Memory Optimization: Offloading and Replay

To support large models, `CriticModelActor` implements state offloading. This allows the critic to release GPU memory when the system is performing actor inference or reward model scoring.

- **`offload_states`**: Uses `offload_deepspeed_states` to move optimizer partitions to CPU [openrlhf/utils/deepspeed/deepspeed_utils.py:17-19]().
- **`reload_states`**: Uses `reload_deepspeed_states` to bring them back before the `fit()` phase [openrlhf/utils/deepspeed/deepspeed_utils.py:17-19]().
- **Replay Buffer**: The `NaiveReplayBuffer` splits batched experiences into single samples and removes padding tokens to minimize storage footprint [openrlhf/trainer/ppo_utils/replay_buffer.py:50-60]().

Sources: [openrlhf/trainer/ray/ppo_critic.py](), [openrlhf/trainer/ppo_utils/replay_buffer.py:50-60](), [openrlhf/utils/deepspeed/deepspeed_utils.py:16-19]()

---

# Page: Ray-based Distributed Orchestration

# Ray-based Distributed Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/trainer/ray/launcher.py](openrlhf/trainer/ray/launcher.py)
- [openrlhf/trainer/ray/utils.py](openrlhf/trainer/ray/utils.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_ray_env_vars.py](tests/test_ray_env_vars.py)

</details>



This page details how OpenRLHF utilizes Ray to orchestrate distributed reinforcement learning from human feedback (RLHF) training. It covers the core infrastructure classes (`BaseDistributedActor`, `BaseModelActor`), resource management via Ray placement groups, multi-node initialization sequences, and distributed execution patterns across actor replicas.

---

## 1. Ray Cluster Architecture & Environment Setup

Ray acts as the distributed orchestration layer, scheduling model actors and vLLM inference engines across a cluster of nodes. The foundation of this orchestration is `BaseDistributedActor`, which initializes distributed training parameters, environment variables (`MASTER_ADDR`, `MASTER_PORT`, `WORLD_SIZE`, `RANK`, `LOCAL_RANK`), and handles device visibility.

Title: "Ray Distributed Actor Architecture and Environment Setup"
```mermaid
graph TB
    subgraph Ray_Cluster_Infrastructure
        RayHead["RayHeadNode<br/>ray.init()"]
        Launcher["train_ppo_ray.py<br/>OrchestrationScript"]
    end
    
    subgraph BaseDistributedActor_Subsystem
        BDA["BaseDistributedActor<br/>openrlhf/trainer/ray/launcher.py:17"]
        BMA["BaseModelActor<br/>openrlhf/trainer/ray/launcher.py:54"]
    end
    
    subgraph Ray_Environment_Variables
        ENV1["MASTER_ADDR_AND_PORT<br/>openrlhf/trainer/ray/launcher.py:28-29"]
        ENV2["WORLD_SIZE_AND_RANK<br/>openrlhf/trainer/ray/launcher.py:30-31"]
        ENV3["LOCAL_RANK<br/>ray.get_gpu_ids()[0]<br/>openrlhf/trainer/ray/launcher.py:36"]
    end
    
    Launcher --> RayHead
    RayHead --> BDA
    BDA --> BMA
    BDA --> ENV1
    BDA --> ENV2
    BDA --> ENV3
```

`BaseDistributedActor` inspects whether Ray's experimental no-set device flags are active via `ray_noset_visible_devices()` to correctly assign `LOCAL_RANK` [openrlhf/trainer/ray/launcher.py:13](), [openrlhf/trainer/ray/launcher.py:32-37](). Furthermore, Ray runtime environment variables such as `NCCL_DEBUG`, `TOKENIZERS_PARALLELISM`, and `RAY_ENABLE_ZERO_COPY_TORCH_TENSORS` are preserved or configured during initialization [tests/test_ray_env_vars.py:131-151]().

Sources: [openrlhf/trainer/ray/launcher.py:17-53](), [openrlhf/trainer/ray/utils.py:20-40](), [tests/test_ray_env_vars.py:131-151]()

---

## 2. Model Actor Hierarchy and RayActorGroup

Model actors inherit from `BaseModelActor`, which extends `BaseDistributedActor` to integrate with `DeepspeedStrategy`. The framework implements specialized actors such as `ReferenceModelActor` and `RewardModelActor` as Ray remote actors decorated with `@ray.remote(num_gpus=1)` [openrlhf/trainer/ray/launcher.py:104](), [openrlhf/trainer/ray/launcher.py:157]().

Title: "Model Actor Class Hierarchy and Execution"
```mermaid
classDiagram
    class BaseDistributedActor {
        +_world_size: int
        +_rank: int
        +_master_addr: str
        +_master_port: int
        +__init__(world_size, rank, master_addr, master_port)
        +_get_current_node_ip()
        +_get_free_port()
        +get_master_addr_port()
    }
    
    class BaseModelActor {
        +strategy: DeepspeedStrategy
        +_setup_distributed(strategy)
        +init_model_from_pretrained()
        +empty_cache()
        +execute_batch(method_name, all_data, start_idx, end_idx)
    }
    
    class ReferenceModelActor {
        +init_model_from_pretrained(strategy, pretrain)
        +forward(sequences, action_mask, attention_mask, ...)
    }
    
    class RewardModelActor {
        +init_model_from_pretrained(strategy, pretrain)
    }
    
    BaseDistributedActor <|-- BaseModelActor
    BaseModelActor <|-- ReferenceModelActor
    BaseModelActor <|-- RewardModelActor
```

The `BaseModelActor` class provides `execute_batch` to slice input data dictionaries and sequentially evaluate model methods across items with progress bar reporting on rank 0 [openrlhf/trainer/ray/launcher.py:67-101]().

Sources: [openrlhf/trainer/ray/launcher.py:17-173]()

---

## 3. Placement Groups and Resource Allocation

Ray placement groups allocate physical GPU resources across nodes for model colocation strategies (e.g., packing Actor, Reference, Critic, and Reward models or vLLM engines onto shared hardware). 

Title: "Placement Group Bundle Management and Resource Packing"
```mermaid
graph TB
    subgraph Placement_Group_Allocation
        PG["ray.util.placement_group()"]
        GBI["get_bundle_indices<br/>openrlhf/trainer/ray/utils.py:7"]
    end
    
    subgraph Node_Hardware_Packing
        Node0["RayNode0"]
        Bundle0["Bundle0_GPU0"]
        Bundle1["Bundle1_GPU1"]
    end
    
    subgraph Co_located_Actors
        ActorP["PolicyModelActor"]
        ActorR["ReferenceModelActor"]
        ActorV["LLMRayActor"]
    end
    
    PG --> GBI
    GBI --> Bundle0
    GBI --> Bundle1
    Bundle0 --> ActorP
    Bundle0 --> ActorR
    Bundle0 --> ActorV
```

To prevent bundle fragmentation across nodes, `get_bundle_indices` inspects the placement group table via `ray.util.placement_group_table()` and groups bundles placed on identical physical node IDs [openrlhf/trainer/ray/utils.py:7-17]().

Sources: [openrlhf/trainer/ray/utils.py:7-18]()

---

## 4. Distributed Initialization Sequence

Distributed actors follow a strict master-worker bootstrap sequence. Rank 0 initializes a TCP socket to determine a free `MASTER_PORT` and its current node IP (`MASTER_ADDR`) [openrlhf/trainer/ray/launcher.py:26-29](). Worker actors then query the master address and port to join the PyTorch distributed process group via NCCL or Gloo.

Title: "Distributed Actor Initialization Sequence"
```mermaid
sequenceDiagram
    participant Orchestrator as train_ppo_ray.py
    participant Actor0 as Actor[0] (Master)
    participant Actor1 as Actor[1] (Worker)
    
    Orchestrator->>Actor0: __init__(world_size=N, rank=0)
    Actor0->>Actor0: Bind socket & get free port
    Actor0-->>Orchestrator: get_master_addr_port()
    
    Orchestrator->>Actor1: __init__(world_size=N, rank=1, master_addr, master_port)
    Actor1->>Actor1: Set os.environ MASTER_ADDR/PORT/RANK/WORLD_SIZE
    
    Actor1->>Actor0: init_model_from_pretrained() (torch.distributed.init_process_group)
    Note over Actor0,Actor1: NCCL/Gloo communication established
```

Sources: [openrlhf/trainer/ray/launcher.py:17-59]()

---

# Page: vLLM Integration and Inference Acceleration

# vLLM Integration and Inference Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/trainer/ray/vllm_engine.py](openrlhf/trainer/ray/vllm_engine.py)
- [openrlhf/trainer/ray/vllm_worker_wrap.py](openrlhf/trainer/ray/vllm_worker_wrap.py)
- [openrlhf/utils/distributed_util.py](openrlhf/utils/distributed_util.py)

</details>



## Purpose and Scope

This document details how OpenRLHF integrates vLLM for high-throughput inference during PPO training. vLLM handles generation workloads that comprise the vast majority of RLHF training execution time. This page covers the `RolloutRayActor` engine wrapper, vLLM engine creation, model weight synchronization (via standard NCCL broadcast and CUDA IPC zero-copy optimization), prefix caching management, sleep mode for dynamic resource allocation, and agent executor integration.

For broader PPO training orchestration, see [Ray-based Distributed Orchestration](4.5). For model colocation and GPU memory sharing strategies between training and inference engines, see [Hybrid Engine and Resource Colocation](4.7).

Sources: [openrlhf/trainer/ray/vllm_engine.py:1-168](), [openrlhf/trainer/ray/vllm_worker_wrap.py:1-70]()

---

## Architecture Overview

The vLLM integration consists of three primary code layers: `RolloutRayActor` wrapping vLLM's `AsyncLLMEngine`, `WorkerWrap` extensions injected into vLLM workers for weight updates, and distributed utilities for process group creation.

### vLLM Integration Architecture

```mermaid
graph TB
    subgraph "PPOOrchestrationLayer"
        PPOTrainer["ActorPPOTrainer"]
        SamplesGen["SamplesGenerator"]
    end
    
    subgraph "vLLMEnginePool"
        Engine1["RolloutRayActor<br/>AsyncLLMEngine"]
    end
    
    subgraph "AgentExecution"
        AgentExec["AgentExecutorBase<br/>SingleTurnAgentExecutor"]
    end
    
    subgraph "vLLMWorkers"
        Worker1["WorkerWrap<br/>GPU0"]
    end
    
    subgraph "ActorTraining"
        ActorModel["ActorModel<br/>TrainableWeights"]
    end
    
    SamplesGen -->|"prompts"| Engine1
    Engine1 -->|"responses"| SamplesGen
    Engine1 --> AgentExec
    Engine1 -.->|"collective_rpc"| Worker1
    ActorModel -->|"broadcast weights<br/>update_weight / update_weight_cuda_ipc"| Worker1
    Engine1 -.->|"sleep / wake_up"| Worker1
    PPOTrainer -->|"_init_vllm_sync_group"| Engine1
```

**Diagram: vLLM Engine Architecture and Integration Points**

Sources: [openrlhf/trainer/ray/vllm_engine.py:34-168](), [openrlhf/trainer/ray/vllm_worker_wrap.py:1-70]()

---

## RolloutRayActor and vLLM Engine Creation

The `RolloutRayActor` class defined at [openrlhf/trainer/ray/vllm_engine.py:34-168]() wraps vLLM's `AsyncLLMEngine` as a Ray remote actor, exposing generation, weight synchronization, and lifecycle control methods.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Caller
    participant RolloutRayActor as "RolloutRayActor"
    participant DeviceConfig as "_configure_device_env"
    participant VLLMConfig as "_configure_vllm_env"
    participant AgentLoader as "_load_agent_executor"
    participant AsyncEngine as "vllm.AsyncLLMEngine"
    
    Caller->>RolloutRayActor: "__init__(bundle_indices, agent_func_path, ...)"
    RolloutRayActor->>DeviceConfig: "_configure_device_env()"
    Note over DeviceConfig: "Manage CUDA_VISIBLE_DEVICES<br/>Set VLLM_RAY_BUNDLE_INDICES"
    RolloutRayActor->>VLLMConfig: "_configure_vllm_env()"
    Note over VLLMConfig: "VLLM_ALLOW_INSECURE_SERIALIZATION=1<br/>VLLM_ENABLE_V1_MULTIPROCESSING"
    
    alt Custom agent executor
        RolloutRayActor->>AgentLoader: "_load_agent_executor(agent_func_path)"
        AgentLoader-->>RolloutRayActor: "AgentExecutorBase instance"
    else Default single-turn
        RolloutRayActor->>RolloutRayActor: "Create SingleTurnAgentExecutor"
    end
    
    RolloutRayActor->>AsyncEngine: "AsyncEngineArgs + from_engine_args()"
    AsyncEngine-->>RolloutRayActor: "AsyncLLMEngine instance"
    RolloutRayActor->>AsyncEngine: "is_sleeping()"
```

**Diagram: RolloutRayActor Initialization Sequence**

The initialization process handles three setup subtasks:

1. **Device Environment Configuration** (`_configure_device_env`) [openrlhf/trainer/ray/vllm_engine.py:71-89](): When `distributed_executor_backend="ray"`, it clears `CUDA_VISIBLE_DEVICES`, `ROCR_VISIBLE_DEVICES`, and `HIP_VISIBLE_DEVICES` to allow Ray to manage device allocation [openrlhf/trainer/ray/vllm_engine.py:72-78](). If Ray experimental no-set visible devices is active, it sets `CUDA_VISIBLE_DEVICES` explicitly [openrlhf/trainer/ray/vllm_engine.py:79-84](). For tensor-parallel vLLM workers, it sets `VLLM_RAY_PER_WORKER_GPUS` and `VLLM_RAY_BUNDLE_INDICES` [openrlhf/trainer/ray/vllm_engine.py:85-87]().
2. **vLLM Environment Configuration** (`_configure_vllm_env`) [openrlhf/trainer/ray/vllm_engine.py:90-106](): Asserts that the vLLM version is greater than `0.8.5` [openrlhf/trainer/ray/vllm_engine.py:91-93](), configures `VLLM_ALLOW_INSECURE_SERIALIZATION="1"` for vLLM $\ge$ `0.9.0` [openrlhf/trainer/ray/vllm_engine.py:95-96](), and handles determinism flags [openrlhf/trainer/ray/vllm_engine.py:98-100]().
3. **Agent Executor Binding** [openrlhf/trainer/ray/vllm_engine.py:53-60](): Loads a custom subclass of `AgentExecutorBase` via `_load_agent_executor` if `agent_func_path` is specified [openrlhf/trainer/ray/vllm_engine.py:19-30](); otherwise, defaults to `SingleTurnAgentExecutor` [openrlhf/trainer/ray/vllm_engine.py:59]().

Sources: [openrlhf/trainer/ray/vllm_engine.py:19-108]()

---

## Model Weight Updates and Worker Wrapping

To keep vLLM inference workers synchronized with the updated parameters of the actor model during PPO iterations, OpenRLHF injects the `WorkerWrap` mixin [openrlhf/trainer/ray/vllm_worker_wrap.py:1-70]() into vLLM worker processes.

### Weight Synchronization Architecture

```mermaid
graph TB
    subgraph "ActorModelProcess"
        ActorWeights["torch.Tensor Weights"]
    end
    
    subgraph "ProcessCoordination"
        StatelessGroup["stateless_init_process_group<br/>PyNcclCommunicator"]
        RayCollective["Ray Collective Group"]
    end
    
    subgraph "vLLMWorkerProcess"
        WorkerWrap["WorkerWrap.update_weight"]
        CUDAIPC["WorkerWrap.update_weight_cuda_ipc"]
        ModelRunner["self.model_runner.model.load_weights"]
    end
    
    ActorWeights -->|"Standard NCCL Broadcast"| StatelessGroup
    ActorWeights -->|"Ray Collective"| RayCollective
    ActorWeights -->|"Zero-Copy IPC Handle"| CUDAIPC
    
    StatelessGroup --> WorkerWrap
    RayCollective --> WorkerWrap
    
    WorkerWrap --> ModelRunner
    CUDAIPC --> ModelRunner
```

**Diagram: Weight Update Routing and Execution**

### Standard Weight Broadcast (`update_weight`)

The `init_process_group` and `update_weight` methods on `WorkerWrap` [openrlhf/trainer/ray/vllm_worker_wrap.py:2-51]() coordinate NCCL communication:
- **Process Group Initialization** [openrlhf/trainer/ray/vllm_worker_wrap.py:2-30](): Establishes communication groups either via Ray collective (`use_ray=True`) [openrlhf/trainer/ray/vllm_worker_wrap.py:14-18]() or via a stateless NCCL communicator initialized through `stateless_init_process_group` [openrlhf/trainer/ray/vllm_worker_wrap.py:20-26](), [openrlhf/utils/distributed_util.py:13-26]().
- **Weight Broadcast** [openrlhf/trainer/ray/vllm_worker_wrap.py:32-48](): Rank 0 broadcasts weights to vLLM workers, after which each worker loads weights directly into the engine model via `self.model_runner.model.load_weights(weights=[(name, weight)])` [openrlhf/trainer/ray/vllm_worker_wrap.py:48]().

### CUDA IPC Optimization (`update_weight_cuda_ipc`)

The `update_weight_cuda_ipc` method [openrlhf/trainer/ray/vllm_worker_wrap.py:52-70]() avoids network or host-staging overhead by transferring weights via zero-copy CUDA Inter-Process Communication:
1. Retrieves the physical GPU ID for the current worker [openrlhf/trainer/ray/vllm_worker_wrap.py:61]() using `get_physical_gpu_id()` [openrlhf/trainer/ray/utils.py]().
2. Remaps the target device ID in the IPC handle arguments to match the current process's CUDA device index [openrlhf/trainer/ray/vllm_worker_wrap.py:64-67]().
3. Reconstructs the tensor directly from the IPC memory handle and loads it into the vLLM model runner [openrlhf/trainer/ray/vllm_worker_wrap.py:68-69]().

Sources: [openrlhf/trainer/ray/vllm_worker_wrap.py:1-70](), [openrlhf/utils/distributed_util.py:13-26]()

---

## Prefix Caching and Generation

To accelerate prompt evaluation across rollout generation iterations, vLLM's automatic prefix caching can be managed explicitly:

- **Prefix Cache Reset** [openrlhf/trainer/ray/vllm_engine.py:127-129](): The `reset_prefix_cache()` method calls `self.llm.reset_prefix_cache()` to flush KV cache blocks when policy updates alter token generation dynamics or prompt distributions.
- **Token-Level Generation** [openrlhf/trainer/ray/vllm_engine.py:153-168](): The `generate()` method constructs a `TokensPrompt` object, handles multimodal media token deduplication if multi-modal inputs are provided (`_mm_pad_token_ids`) [openrlhf/trainer/ray/vllm_engine.py:155-161](), and dispatches requests to `self.llm.generate()`.

Sources: [openrlhf/trainer/ray/vllm_engine.py:127-168]()

---

## Sleep Mode and Resource Management

To allow colocation with training processes on the same GPUs, vLLM engines support sleep and wake states:

- **`sleep(level=1)`** [openrlhf/trainer/ray/vllm_engine.py:136-138](): Releases vLLM KV-cache and allocation memory back to the system.
- **`wake_up(tags=None)`** [openrlhf/trainer/ray/vllm_engine.py:139-152](): Restores the engine. Tags permit selective reactivation (e.g., `tags=["weights"]` for weight synchronization followed by `tags=["kv_cache"]` for generation).
- **Pause/Resume** [openrlhf/trainer/ray/vllm_engine.py:130-135](): `pause_generation()` and `resume_generation()` manage background scheduling states.

Sources: [openrlhf/trainer/ray/vllm_engine.py:130-152]()

---

# Page: Hybrid Engine and Resource Colocation

# Hybrid Engine and Resource Colocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/scripts/train_dapo_ray_hybrid_engine.sh](examples/scripts/train_dapo_ray_hybrid_engine.sh)
- [examples/scripts/train_ppo_ray_hybrid_engine.sh](examples/scripts/train_ppo_ray_hybrid_engine.sh)
- [examples/scripts/train_prorlv2_math_hybrid_engine.sh](examples/scripts/train_prorlv2_math_hybrid_engine.sh)
- [examples/scripts/train_reinforce_baseline_hybrid_engine.sh](examples/scripts/train_reinforce_baseline_hybrid_engine.sh)
- [examples/scripts/train_reinforce_baseline_ray_agent_async.sh](examples/scripts/train_reinforce_baseline_ray_agent_async.sh)
- [openrlhf/cli/train_ppo_ray.py](openrlhf/cli/train_ppo_ray.py)

</details>



## Purpose and Scope

This page documents OpenRLHF's strategies for efficient GPU memory utilization through the **hybrid engine architecture** and **model colocation**. These techniques enable multiple models (actor, critic, reward, reference) and inference engines (`vLLM`) to share GPU resources, dramatically reducing the total GPU count required for distributed PPO training and rollout generation.

The hybrid engine allows training and inference workloads to colocate on the same physical GPUs by coordinating sleep/wake cycles and sharing memory pools. Model colocation places complementary models on the same devices based on their usage patterns during the PPO pipeline via Ray placement groups [openrlhf/cli/train_ppo_ray.py:41-50]().

For general PPO orchestration, see [4.5 Ray-based Distributed Orchestration](). For vLLM-specific integration details, see [4.6 vLLM Integration and Inference Acceleration]().

Sources: [openrlhf/cli/train_ppo_ray.py:41-50]()

---

## Hybrid Engine Architecture

### Overview

The **hybrid engine** is a memory optimization strategy where `vLLM` inference engines and DeepSpeed training processes share the same physical GPUs. This is critical because training models (actor/critic) are idle during text generation, and `vLLM` inference engines are idle during model training updates.

By coordinating these phases and utilizing sleep modes (`--vllm.enable_sleep` and `--ds.enable_sleep`), both workloads can coexist on the same hardware [examples/scripts/train_reinforce_baseline_hybrid_engine.sh:70](). OpenRLHF utilizes `vLLM`'s sleep and wake-up APIs alongside DeepSpeed state offloading to achieve this.

Title: "HybridEngineMemorySharingBetweenTrainingAndInference"
```mermaid
graph TB
    subgraph "GPU_0-3_Actor_vLLM_Hybrid"
        [PolicyModelActor] -- "DeepSpeed Training" --> ActorTrain["Active during ppo_train() in openrlhf/trainer/ppo_trainer.py"]
        [RolloutRayActor] -- "vLLM Engine" --> vLLMEngine["Active during generate in openrlhf/trainer/ray/vllm_engine.py"]
    end
    
    subgraph "GPU_4-7_Critic_Reward_Hybrid"
        [CriticModelActor] -- "DeepSpeed Training" --> CriticTrain["Active during ppo_train() in openrlhf/trainer/ppo_critic.py"]
        [RewardModelActor] -- "Inference Mode" --> RewardInfer["Active during experience enrichment"]
    end
    
    subgraph "Training_Phase"
        ActorTrain -->|"Weights loaded"| ActorTrain
        vLLMEngine -->|"vllm.sleep()"| Sleep1["Memory released"]
        CriticTrain -->|"Weights loaded"| CriticTrain
    end
    
    subgraph "Generation_Phase"
        vLLMEngine2["RolloutRayActor"] -->|"vllm.wake_up()"| vLLMEngine2
        vLLMEngine2 -->|"Weights synced"| vLLMEngine2
        ActorTrain2["PolicyModelActor"] -->|"offload_deepspeed_states"| Sleep2["Memory released to vLLM"]
    end
```

Sources: [openrlhf/cli/train_ppo_ray.py:66-82](), [openrlhf/cli/train_ppo_ray.py:84-91](), [examples/scripts/train_reinforce_baseline_hybrid_engine.sh:61-80]()

### Fractional GPU Allocation

When model colocation is enabled (e.g., via `--train.colocate_all`), OpenRLHF manages GPU resources through Ray placement groups [openrlhf/cli/train_ppo_ray.py:48-50](). For actors that are meant to share a physical GPU, the resource request is reduced via the `num_gpus_per_actor` parameter in `RayActorGroup` [openrlhf/cli/train_ppo_ray.py:89]().

This fractional allocation (typically `0.2` when packed with other models) allows Ray's scheduler to schedule multiple actors (such as `PolicyModelActor`, `ReferenceModelActor`, `CriticModelActor`, and `RewardModelActor`) on the same physical GPU bundle alongside `vLLM` [openrlhf/cli/train_ppo_ray.py:84-142]().

Sources: [openrlhf/cli/train_ppo_ray.py:41-50](), [openrlhf/cli/train_ppo_ray.py:84-142]()

### Placement Group Configuration

Title: "PlacementGroupAllocationStrategies"
```mermaid
graph TB
    subgraph "Non_Colocated_Mode"
        PG_Actor["Actor Placement Group"]
        PG_Critic["Critic Placement Group"]
        
        BundleA["Bundle: GPU=1, CPU=1<br/>PolicyModelActor"]
        BundleC["Bundle: GPU=1, CPU=1<br/>CriticModelActor"]
        
        PG_Actor --> BundleA
        PG_Critic --> BundleC
    end
    
    subgraph "Colocated_Mode_colocate_all"
        SharedPG["Shared placement_group<br/>strategy='PACK' via ray.util.placement_group"]
        
        HybridBundle1["Bundle 0: GPU=1, CPU=1"]
        
        Actor["PolicyModelActor<br/>num_gpus_per_actor=0.2"]
        Ref["ReferenceModelActor<br/>num_gpus_per_actor=0.2"]
        vLLM["RolloutRayActor<br/>num_gpus=1 (TP=1)"]
        
        SharedPG --> HybridBundle1
        HybridBundle1 -.-> Actor
        HybridBundle1 -.-> Ref
        HybridBundle1 -.-> vLLM
    end
```

In colocated mode, the system ensures that different model components are scheduled onto the same set of physical GPUs using Ray's `PACK` strategy via `placement_group(bundles, strategy="PACK")` [openrlhf/cli/train_ppo_ray.py:48-50]().

Sources: [openrlhf/cli/train_ppo_ray.py:41-50](), [openrlhf/cli/train_ppo_ray.py:84-101]()

---

## Model Colocation Strategies

Model colocation places different model types on the same GPUs based on their complementary usage patterns throughout the PPO training loop.

| Strategy | Configuration Flag | Effect | Use Case |
|----------|-------------------|--------|----------|
| **Actor-Reference** | `--train.colocate_actor_ref` | Actor and reference model share GPUs | Reference model is only active during KL divergence computation |
| **Critic-Reward** | `--train.colocate_critic_reward` | Critic and reward model share GPUs | Both models are used during the value/reward calculation phase |
| **All Models** | `--train.colocate_all` | Actor, Ref, Critic, Reward, and vLLM share GPUs | Maximum memory efficiency for large models on limited GPU clusters |

### Colocation Decision Flow

Title: "ModelColocationConfigurationFlow"
```mermaid
graph TB
    Start["train(args) Entrypoint<br/>openrlhf/cli/train_ppo_ray.py:19"]
    
    Start --> CheckAll{"args.train.colocate_all?"}
    
    CheckAll -->|"Yes"| AllSame["Create PG for Actor+Ref+vLLM<br/>openrlhf/cli/train_ppo_ray.py:41"]
    
    CheckAll -->|"No"| CheckActorRef{"args.train.colocate_actor_ref?"}
    
    CheckActorRef -->|"Yes"| ActorRefShare["Actor + Reference<br/>share placement_group<br/>openrlhf/cli/train_ppo_ray.py:41"]
    
    CheckActorRef -->|"No"| CheckCriticReward{"args.train.colocate_critic_reward?"}
    
    CheckCriticReward -->|"Yes"| CriticRewardShare["Critic + Reward<br/>share placement_group<br/>openrlhf/cli/train_ppo_ray.py:108"]
    
    CheckCriticReward -->|"No"| AllSeparate["All models on<br/>separate nodes/GPUs"]
    
    AllSame --> CreatePG["placement_group(bundles, strategy='PACK')<br/>openrlhf/cli/train_ppo_ray.py:49"]
    
    CreatePG --> InitActors["RayActorGroup(..., pg=pg, num_gpus_per_actor=0.2)<br/>openrlhf/cli/train_ppo_ray.py:84"]
```

Sources: [openrlhf/cli/train_ppo_ray.py:40-51](), [openrlhf/cli/train_ppo_ray.py:84-101](), [openrlhf/cli/train_ppo_ray.py:108-117]()

---

## Sleep Mode and Resource Management

### Coordination in Async and Sync Modes
In asynchronous PPO training, cross-actor coordination mechanisms prevent race conditions between generations and training steps. When `partial_rollout_enable` is active, generation and training steps interleave efficiently across asynchronous workers [examples/scripts/train_reinforce_baseline_ray_agent_async.sh:62-63]().

### Weight Synchronization
After training updates on the `PolicyModelActor`, weights must be synchronized with the `vLLM` `RolloutRayActor` instances. OpenRLHF implements optimized synchronization backends, supporting NCCL (`--vllm.sync_backend nccl`) and CUDA IPC when models are colocated on the same node (`colocate_all`) [examples/scripts/train_reinforce_baseline_hybrid_engine.sh:71-74]().

The synchronization process wakes up the inference engine specifically with weight update tags (`tags=["weights"]`) to minimize activation memory overhead during parameter replacement.

Title: "WeightSynchronizationAndMemoryCoordination"
```mermaid
sequenceDiagram
    participant Trainer as PPOTrainer
    participant vLLM as RolloutRayActor
    participant Actor as PolicyModelActor
    
    Note over vLLM, Actor: Generation Phase
    Trainer->>vLLM: generate()
    
    Note over vLLM, Actor: Training Phase
    Trainer->>vLLM: sleep()
    Trainer->>Actor: ppo_train()
    Actor->>vLLM: update_weight()
    vLLM->>vLLM: wake_up(tags=["weights"])
```

Sources: [openrlhf/cli/train_ppo_ray.py:66-82](), [examples/scripts/train_reinforce_baseline_hybrid_engine.sh:61-80](), [examples/scripts/train_reinforce_baseline_ray_agent_async.sh:61-83]()

### GPU Memory Utilization Configuration
In hybrid engine deployments, the memory reserved for `vLLM` caching is controlled by the `--vllm.gpu_memory_utilization` argument (typically set between `0.5` and `0.7` to leave sufficient headroom for DeepSpeed ZeRO-3 optimizer states and activations) [examples/scripts/train_ppo_ray_hybrid_engine.sh:12-15]().

Enabling `--vllm.enable_sleep` and `--ds.enable_sleep` instructs both subsystems to release and reclaim GPU memory blocks dynamically between generation and training phases [examples/scripts/train_ppo_ray_hybrid_engine.sh:40-41]().

Sources: [examples/scripts/train_ppo_ray_hybrid_engine.sh:12-41]()

---

## Resource Utilities

### Environment Configuration
To manage colocated processes correctly, OpenRLHF configures device visibility within `RolloutRayActor` and `RayActorGroup` using Ray bundle indices and `CUDA_VISIBLE_DEVICES` mapping. This ensures `vLLM` processes bind exclusively to the correct hardware fractional slices assigned by the placement group.

### Stateless Process Groups
OpenRLHF initializes stateless process groups for cross-engine communication (such as NCCL weight broadcasting between DeepSpeed training ranks and `vLLM` worker ranks) without interfering with the global PyTorch distributed training state.

Sources: [openrlhf/cli/train_ppo_ray.py:40-142]()

---

# Page: Training Methods

# Training Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/trainer/dpo_trainer.py](openrlhf/trainer/dpo_trainer.py)
- [openrlhf/trainer/rm_trainer.py](openrlhf/trainer/rm_trainer.py)
- [openrlhf/trainer/sft_trainer.py](openrlhf/trainer/sft_trainer.py)

</details>



OpenRLHF implements several distinct training methods for language model fine-tuning and alignment: Supervised Fine-Tuning (SFT), Reward Model Training, and Direct Preference Optimization (DPO). Each method follows a consistent architecture where CLI scripts invoke trainer classes in `openrlhf/trainer/` that apply specific loss functions to datasets processed via DeepSpeed strategies.

**Sub-pages:**
- [Supervised Fine-Tuning (SFT)](#5.1) — Initial instruction tuning with `SFTTrainer`.
- [Reward Model Training](#5.2) — Preference learning with `RewardModelTrainer`.
- [Direct Preference Optimization (DPO)](#5.3) — Direct alignment using `DPOTrainer`.
- [Loss Functions and Optimization](#5.4) — Detailed documentation of all loss implementations including `aggregate_loss` normalization.

For distributed PPO/REINFORCE++ training, see [PPO Training System](#4). For data processing, see [Data Processing Pipeline](#6). For CLI usage, see [Command Line Interface](#7).

## Training Method Architecture

All training methods follow a layered architecture. CLI entrypoints parse arguments and instantiate trainer classes with DeepSpeed strategies, which orchestrate the training loop by consuming datasets and computing losses.

**Training Method Component Mapping**

```mermaid
graph TB
    subgraph "CLI Layer"
        train_sft["openrlhf/cli/train_sft.py"]
        train_rm["openrlhf/cli/train_rm.py"]
        train_dpo["openrlhf/cli/train_dpo.py"]
    end
    
    subgraph "Trainer Layer"
        SFTTrainer["openrlhf.trainer.sft_trainer.SFTTrainer"]
        RewardModelTrainer["openrlhf.trainer.rm_trainer.RewardModelTrainer"]
        DPOTrainer["openrlhf.trainer.dpo_trainer.DPOTrainer"]
    end
    
    subgraph "Loss Computation"
        SFTLoss["openrlhf.models.loss.SFTLoss"]
        PairWiseLoss["openrlhf.models.loss.PairWiseLoss"]
        LogExpLoss["openrlhf.models.loss.LogExpLoss"]
        DPOLoss["openrlhf.models.loss.DPOLoss"]
        aggregate_loss["openrlhf.utils.loss_utils.aggregate_loss"]
    end
    
    subgraph "Dataset Layer"
        SFTDataset["openrlhf.datasets.sft_dataset.SFTDataset"]
        RewardDataset["openrlhf.datasets.reward_dataset.RewardDataset"]
    end
    
    train_sft --> SFTTrainer
    SFTTrainer --> SFTLoss
    
    train_rm --> RewardModelTrainer
    RewardModelTrainer --> PairWiseLoss
    RewardModelTrainer --> LogExpLoss
    
    train_dpo --> DPOTrainer
    DPOTrainer --> DPOLoss
    
    SFTLoss --> aggregate_loss
    
    SFTTrainer -. "uses" .-> SFTDataset
    RewardModelTrainer -. "uses" .-> RewardDataset
    DPOTrainer -. "uses" .-> RewardDataset
```
Sources: [openrlhf/trainer/sft_trainer.py:13-65]() [openrlhf/trainer/rm_trainer.py:12-64]() [openrlhf/trainer/dpo_trainer.py:12-64]()

## Training Method Comparison

Each method differs in data requirements, model components, and computational characteristics:

| Method | Trainer Class | Loss Function | Data Format | Reference Model |
|--------|--------------|---------------|-------------|-----------------|
| **SFT** | `SFTTrainer` | `SFTLoss` | `(prompt, response)` | None |
| **RM** | `RewardModelTrainer` | `PairWiseLoss` or `LogExpLoss` | `(prompt, chosen, rejected)` | None |
| **DPO** | `DPOTrainer` | `DPOLoss` | `(prompt, chosen, rejected)` | Frozen policy |

**Key Implementation Differences:**

- **SFT**: Uses `SFTLoss` which wraps `aggregate_loss` to handle token-level or sample-level reduction. Supports `pretrain_mode` for full-sequence loss [openrlhf/trainer/sft_trainer.py:42]().
- **RM**: Adds a value head for sequence regression. Uses `concatenated_forward` to process chosen and rejected pairs in a single batch [openrlhf/trainer/rm_trainer.py:152-154]().
- **DPO**: Requires a reference model (`ref_model`) for KL regularization [openrlhf/trainer/dpo_trainer.py:55](). The `DPOLoss` supports label smoothing and the IPO variant [openrlhf/trainer/dpo_trainer.py:64]().

Sources: [openrlhf/trainer/sft_trainer.py:13-48]() [openrlhf/trainer/rm_trainer.py:12-43]() [openrlhf/trainer/dpo_trainer.py:12-47]()

## RLHF Training Pipeline Options

OpenRLHF supports multiple paths for alignment. The traditional path involves training a Reward Model followed by PPO. Direct alignment methods like DPO bypass explicit reward modeling.

**RLHF Pipeline Variants**

```mermaid
graph TB
    BaseModel["Model Entity"]
    
    subgraph "Stage 1: SFT"
        SFTTrainer["openrlhf.trainer.sft_trainer.SFTTrainer"]
        SFTModel["ActorModel"]
    end
    
    subgraph "Stage 2A: RM + PPO"
        RewardModelTrainer["openrlhf.trainer.rm_trainer.RewardModelTrainer"]
        RMModel["RewardModel"]
        PPOTrainer["openrlhf.trainer.ppo.actor.ActorPPOTrainer"]
        RLHFModel["PPO Aligned ActorModel"]
    end
    
    subgraph "Stage 2B: DPO"
        DPOTrainer["openrlhf.trainer.dpo_trainer.DPOTrainer"]
        DPOModel["DPO Aligned ActorModel"]
    end
    
    BaseModel --> SFTTrainer
    SFTTrainer --> SFTModel
    SFTModel --> RewardModelTrainer
    RewardModelTrainer --> RMModel
    RMModel --> PPOTrainer
    SFTModel --> PPOTrainer
    PPOTrainer --> RLHFModel
    SFTModel --> DPOTrainer
    DPOTrainer --> DPOModel
```
Sources: [openrlhf/trainer/sft_trainer.py:13-48]() [openrlhf/trainer/rm_trainer.py:12-43]() [openrlhf/trainer/dpo_trainer.py:12-47]()

## Trainer Class Implementation

All trainer classes share a common structure for initialization and execution. The `.fit()` method orchestrates the training loop, including gradient accumulation and periodic evaluation.

**Trainer Execution Flow**

```mermaid
flowchart TD
    Init["Trainer.__init__<br/>Setup Loss, Optim, Strategy"]
    Fit["Trainer.fit()<br/>Epoch Loop"]
    Data["Dataloader Loop<br/>iter_grad_accum_global_norm"]
    Forward["Forward Pass<br/>Model / Reference"]
    Loss["Compute Loss<br/>SFT / PairWise / DPO"]
    Backward["strategy.backward(loss)"]
    Step["strategy.optimizer_step()"]
    Eval["Evaluate & Save Checkpoint"]

    Init --> Fit
    Fit --> Data
    Data --> Forward
    Forward --> Loss
    Loss --> Backward
    Backward --> Step
    Step --> Eval
    Eval -- "Next Batch" --> Data
    Eval -- "Next Epoch" --> Fit
```
Sources: [openrlhf/trainer/sft_trainer.py:104-160]() [openrlhf/trainer/rm_trainer.py:105-165]() [openrlhf/trainer/dpo_trainer.py:106-165]()

**Method-Specific Logic:**

- **SFTTrainer**: Computes log probabilities and applies `SFTLoss` using a loss mask to ignore prompt tokens [openrlhf/trainer/sft_trainer.py:151-166](). It utilizes gradient accumulation utilities to ensure correct loss normalization across the entire gradient accumulation window [openrlhf/trainer/sft_trainer.py:155-157]().
- **RewardModelTrainer**: Compares scalar rewards of chosen vs. rejected responses. It supports `margin_loss` to enforce a minimum reward gap and `compute_fp32_loss` for numerical stability [openrlhf/trainer/rm_trainer.py:156-166]().
- **DPOTrainer**: Performs a concatenated forward pass for both the policy and reference models to compute the preference loss based on log-probability ratios [openrlhf/trainer/dpo_trainer.py:157-168](). It also supports an optional NLL loss term for regularization [openrlhf/trainer/dpo_trainer.py:70]().

Sources: [openrlhf/trainer/sft_trainer.py:146-172]() [openrlhf/trainer/rm_trainer.py:143-175]() [openrlhf/trainer/dpo_trainer.py:146-175]()

## Training Method Implementations

### Supervised Fine-Tuning (SFT) — See [Supervised Fine-Tuning (SFT)](#5.1)
SFT is the initial instruction-tuning phase. `SFTTrainer` manages training epochs, data loading via `SFTDataset`, and optimization [openrlhf/trainer/sft_trainer.py:13-48](). For deep technical details including loss mask generation, pretrain mode, and multi-turn conversation handling, see [Supervised Fine-Tuning (SFT)](#5.1).

Sources: [openrlhf/trainer/sft_trainer.py:13-48]()

### Reward Model Training — See [Reward Model Training](#5.2)
Reward modeling trains a scoring model on human preference pairs. `RewardModelTrainer` coordinates pairwise loss computations using `RewardDataset` [openrlhf/trainer/rm_trainer.py:12-43](). For details on loss formulations, pairwise ranking objectives, and reward normalization, see [Reward Model Training](#5.2).

Sources: [openrlhf/trainer/rm_trainer.py:12-43]()

### Direct Preference Optimization (DPO) — See [Direct Preference Optimization (DPO)](#5.3)
DPO optimizes language models directly on preference pairs without an explicit reward model. `DPOTrainer` contrasts the policy against a frozen reference model [openrlhf/trainer/dpo_trainer.py:12-47](). For details on `DPOLoss`, IPO variants, cDPO, and concatenated forward optimizations, see [Direct Preference Optimization (DPO)](#5.3).

Sources: [openrlhf/trainer/dpo_trainer.py:12-47]()

### Loss Functions and Optimization — See [Loss Functions and Optimization](#5.4)
OpenRLHF provides robust loss classes for all training paradigms. For comprehensive documentation on formulations, Ring Attention support, loss aggregation, and per-optimizer-step gradient norm scaling, see [Loss Functions and Optimization](#5.4).

Sources: [openrlhf/trainer/sft_trainer.py:65]() [openrlhf/trainer/rm_trainer.py:58-63]() [openrlhf/trainer/dpo_trainer.py:64]()

---

# Page: Supervised Fine-Tuning (SFT)

# Supervised Fine-Tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/trainer/sft_trainer.py](openrlhf/trainer/sft_trainer.py)
- [tests/test_pretrain_loss_mask.py](tests/test_pretrain_loss_mask.py)
- [tests/test_sft_trainer.py](tests/test_sft_trainer.py)

</details>



Supervised Fine-Tuning (SFT) is the foundational first phase in the RLHF training pipeline, adapting a pretrained language model to follow instructions and generate desired responses. SFT trains the model using supervised learning on input-output pairs, teaching it to predict target responses given prompts. This phase produces the initial policy model (`Actor`) that serves as the starting point for subsequent reward modeling and RL-based alignment.

## SFT Position in Training Pipeline

Title: SFT Training Flow
```mermaid
graph LR
    Pretrained["Pretrained LLM<br/>openrlhf.models<br/>(e.g., Llama-3-8B)"]
    SFT["SFT Training<br/>openrlhf.cli.train_sft<br/>SFTTrainer"]
    Actor["Actor Model<br/>openrlhf.models.Actor<br/>(Policy for RLHF)"]
    RM["Reward Model<br/>openrlhf.cli.train_rm<br/>RewardModelTrainer"]
    PPO["PPO Training<br/>train_ppo_ray.py"]
    
    Pretrained -->|"--pretrain_mode_enable"| SFT
    SFT -->|"--ckpt.output_dir"| Actor
    Actor -->|Used for RM init| RM
    Actor -->|Initial policy| PPO
```

**Purpose:** SFT transforms a base language model into an instruction-following assistant by training on prompt-response pairs. The resulting `Actor` model [openrlhf/trainer/sft_trainer.py:18]() serves as both the initialization for reward models and the starting policy for PPO training.

Sources: [openrlhf/trainer/sft_trainer.py:13-48]()

## Architecture Components

Title: SFT Code Entity Architecture
```mermaid
graph TB
    subgraph "CLI Layer"
        CLI["openrlhf.cli.train_sft<br/>Entrypoint"]
    end
    
    subgraph "Data Pipeline"
        RawData["Raw Dataset<br/>(HuggingFace)"]
        SFTDataset["SFTDataset<br/>openrlhf.datasets.sft_dataset.py"]
        DataLoader["PyTorch DataLoader<br/>collate_fn()"]
    end
    
    subgraph "Training Components"
        SFTTrainer["SFTTrainer<br/>openrlhf.trainer.sft_trainer.py"]
        Actor["Actor Model<br/>openrlhf.models.Actor"]
        SFTLoss["SFTLoss<br/>openrlhf.models.SFTLoss"]
        Strategy["DeepspeedStrategy<br/>Distributed Strategy"]
    end
    
    subgraph "Output"
        Checkpoint["Model Checkpoint<br/>DeepSpeed + HF formats"]
    end
    
    CLI --> SFTDataset
    RawData --> SFTDataset
    SFTDataset --> DataLoader
    DataLoader --> SFTTrainer
    SFTTrainer --> Actor
    SFTTrainer --> SFTLoss
    SFTTrainer --> Strategy
    SFTTrainer --> Checkpoint
```

Sources: [openrlhf/trainer/sft_trainer.py:13-65](), [openrlhf/datasets/sft_dataset.py:33-86]()

## SFTDataset: Data Processing Pipeline

The `SFTDataset` class handles tokenization, prompt formatting, and loss mask generation. It supports standard fine-tuning, multi-turn conversations, and pretrain mode (for continued pretraining).

### Natural Language to Code Entity Mapping

Title: Natural Language Space to Code Entity Space Transformation
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NLPrompt["User Prompt & Assistant Response<br/>(e.g., 'User: Hello\nAssistant: Hi')"]
        NLPretrain["Raw Text Corpus<br/>(Continued Pretraining)"]
    end

    subgraph "CodeEntitySpace"
        PrepData["preprocess_data()<br/>openrlhf.datasets.sft_dataset.py"]
        TokenFn["PreTrainedTokenizerFast<br/>.tokenize() / __call__()"]
        MaskGen["get_loss_mask()<br/>openrlhf.datasets.sft_dataset.py"]
        Collate["collate_fn()<br/>Padding & Batching"]
        LossCalc["SFTLoss<br/>openrlhf.models.SFTLoss"]
    end

    NLPrompt --> PrepData
    NLPretrain --> PrepData
    PrepData --> TokenFn
    TokenFn --> MaskGen
    MaskGen --> Collate
    Collate --> LossCalc
```

### Data Format and Preprocessing

**Dataset Initialization Flow:**

1. **Template Application**: The preprocessing logic formats prompts using either:
   - `apply_chat_template`: Uses the tokenizer's chat template for structured conversations [openrlhf/datasets/sft_dataset.py:10-23]().
   - `input_template`: Simple string formatting (e.g., `"User: {}\nAssistant: "`) [openrlhf/datasets/sft_dataset.py:26-27]().
   - Raw text (pretrain mode) [openrlhf/datasets/sft_dataset.py:28-29]().

2. **Parallel Processing**: Dataset preprocessing uses `dataset.map()` with worker configuration to parallelize tokenization across CPU cores [openrlhf/datasets/sft_dataset.py:74-78]().

3. **Filtering**: Samples where prompts or outputs are invalid (e.g., exceeding `max_length`) are filtered out [openrlhf/datasets/sft_dataset.py:79]().

Sources: [openrlhf/datasets/sft_dataset.py:9-86]()

### Loss Mask Generation

Loss masks ensure gradients only flow through response tokens, not prompt tokens. This prevents the model from learning to modify the user's input.

Title: SFT Loss Masking Scenarios
```mermaid
graph LR
    subgraph "Single-Turn Example"
        ST_Text["'User: Hello\nAssistant: Hi there!'"]
        ST_Tokens["[1045, 25, 22557, ..., 6324, 736, 0]"]
        ST_Mask["[0, 0, 0, ..., 1, 1, 1]"]
    end
    
    subgraph "Multi-Turn Example"
        MT_Text["[{user}, {assistant}, {user}, {assistant}]"]
        MT_Ranges["response_ranges: [(10,15), (30,40)]"]
        MT_Mask["[0...0, 1...1, 0...0, 1...1]"]
    end
    
    ST_Text --> ST_Tokens
    ST_Tokens --> ST_Mask
    MT_Text --> MT_Ranges
    MT_Ranges --> MT_Mask
```

**Loss Masking Logic:**
- **Pretrain mode**: All valid token positions contribute to loss, ensuring causal next-token prediction across the entire sequence [tests/test_pretrain_loss_mask.py:55-88]().
- **Fine-tuning mode**: Only response tokens contribute to loss. Prompt tokens are masked with `0` [tests/test_pretrain_loss_mask.py:90-100]().
- **Multi-turn**: Multiple response ranges are marked in the loss mask using computed response indices [tests/test_pretrain_loss_mask.py:97-100]().

Sources: [openrlhf/datasets/sft_dataset.py:57](), [openrlhf/datasets/sft_dataset.py:92-134](), [openrlhf/trainer/sft_trainer.py:154-155](), [tests/test_pretrain_loss_mask.py:55-100]()

### Multi-Turn Conversation Support

Multi-turn mode (`--multiturn` flag) handles conversations with multiple user-assistant exchanges by computing separate response ranges for each assistant turn [openrlhf/datasets/sft_dataset.py:52]().

**Processing Flow**:
1. The dataset parser iterates through the conversation trajectory [openrlhf/datasets/sft_dataset.py:99]().
2. For every message with the role "assistant", it calculates the token indices for the start and end of that specific response [openrlhf/datasets/sft_dataset.py:100-132]().
3. These ranges are stored and utilized by `get_loss_mask()` during batch construction [openrlhf/datasets/sft_dataset.py:85]().

Sources: [openrlhf/datasets/sft_dataset.py:52](), [openrlhf/datasets/sft_dataset.py:88-134]()

### Collation and Batching

The collation function handles padding sequences appropriately:

| Component | Padding Direction | Purpose |
|-----------|------------------|---------|
| `input_ids` | Right | Token sequences [tests/test_sft_trainer.py:104-106]() |
| `attention_mask` | Right | Valid token positions [tests/test_sft_trainer.py:106]() |
| `loss_mask` | Right | Response token positions [tests/test_sft_trainer.py:107-109]() |

Sources: [openrlhf/datasets/sft_dataset.py:6-6](), [openrlhf/trainer/sft_trainer.py:154-155](), [tests/test_sft_trainer.py:104-110]()

## SFTTrainer: Training Loop

The `SFTTrainer` class orchestrates the supervised fine-tuning process using the `Strategy` abstraction for distributed training [openrlhf/trainer/sft_trainer.py:13-48]().

### Training Lifecycle

Title: SFTTrainer.fit() Execution Loop
```mermaid
graph TB
    Init["Initialize SFTTrainer<br/>openrlhf.trainer.sft_trainer.py"]
    
    Fit["fit() method called"]
    
    EpochLoop["For each epoch"]
    StepLoop["For each batch"]
    
    Forward["Forward Pass<br/>model(inputs, attention_mask)"]
    Loss["Compute SFTLoss<br/>openrlhf.models.SFTLoss"]
    Backward["Backward Pass<br/>strategy.backward()"]
    OptimizerStep["Optimizer Step<br/>strategy.optimizer_step()"]
    
    Log["Log metrics<br/>wandb/tensorboard"]
    Eval["Evaluate<br/>eval_dataloader"]
    Save["Save checkpoint<br/>DeepSpeed + HF formats"]
    
    Init --> Fit
    Fit --> EpochLoop
    EpochLoop --> StepLoop
    StepLoop --> Forward
    Forward --> Loss
    Loss --> Backward
    Backward --> OptimizerStep
    OptimizerStep --> Log
    Log --> Eval
    Eval --> Save
    Save -.-> StepLoop
    StepLoop -.->|Next batch| StepLoop
    EpochLoop -.->|Next epoch| EpochLoop
```

Sources: [openrlhf/trainer/sft_trainer.py:104-144]()

### Core Training Loop

The training loop performs the following steps:

1. **Forward Pass**: Calls `self.model()` with inputs and attention masks to get token-level log probabilities [openrlhf/trainer/sft_trainer.py:158-164]().

2. **Loss Computation**:
   - Uses `SFTLoss` which computes cross-entropy only on masked tokens [openrlhf/trainer/sft_trainer.py:65]().
   - Auxiliary loss added for Mixture-of-Experts (MoE) models like Mixtral: `loss = gpt_loss + aux_loss * self.args.model.aux_loss_coef` [openrlhf/trainer/sft_trainer.py:68](), [openrlhf/trainer/sft_trainer.py:170]().

3. **Backward and Optimization**: Uses `self.strategy.backward(loss, ...)` and `self.strategy.optimizer_step(...)` to handle distributed gradient updates [openrlhf/trainer/sft_trainer.py:172-173](). It utilizes `iter_grad_accum_global_norm` to normalize the loss by the global token count across the optimizer-step window [openrlhf/trainer/sft_trainer.py:10](), [openrlhf/trainer/sft_trainer.py:149-157]().

Sources: [openrlhf/trainer/sft_trainer.py:65-71](), [openrlhf/trainer/sft_trainer.py:133-178](), [openrlhf/utils/loss_utils.py:10]()

### Checkpoint Management

The trainer handles periodic saving:

| Checkpoint Type | Flag | Format | Purpose |
|----------------|------|--------|---------|
| DeepSpeed | `disable_ds_ckpt=False` | DeepSpeed native | Training recovery, supports ZeRO states [openrlhf/trainer/sft_trainer.py:30]() |
| HuggingFace | `save_hf_ckpt=True` | HF Transformers | Inference, further training without DeepSpeed [openrlhf/trainer/sft_trainer.py:29]() |

Sources: [openrlhf/trainer/sft_trainer.py:29-30]()

## Training Modes

### Pretrain Mode vs Fine-Tuning Mode

Title: SFT Training Mode Comparison
```mermaid
graph TB
    subgraph "Pretrain Mode (--pretrain_mode_enable)"
        PM_Input["Raw text corpus"]
        PM_Mask["Loss mask = all valid next tokens<br/>Learn on entire sequence"]
        PM_Loss["Standard LM loss"]
    end
    
    subgraph "Fine-Tuning Mode (default)"
        FT_Input["Prompt-response pairs"]
        FT_Mask["Loss mask on response only<br/>Ignore prompt tokens"]
        FT_Loss["Masked LM loss"]
    end
    
    PM_Input --> PM_Mask
    PM_Mask --> PM_Loss
    
    FT_Input --> FT_Mask
    FT_Mask --> FT_Loss
```

**Pretrain Mode**:
- Enabled via `pretrain_mode_enable` flag in CLI [openrlhf/trainer/sft_trainer.py:25]().
- Processes text as a continuous stream where valid next tokens are used for causal prediction [tests/test_pretrain_loss_mask.py:55-88]().
- Loss computed across all valid tokens.

**Fine-Tuning Mode** (default):
- Requires prompt-response formatting [openrlhf/datasets/sft_dataset.py:9-30]().
- Loss is masked out on prompt tokens and applied strictly to responses [openrlhf/trainer/sft_trainer.py:154-155]().

Sources: [openrlhf/trainer/sft_trainer.py:25](), [openrlhf/datasets/sft_dataset.py:9-30](), [tests/test_pretrain_loss_mask.py:55-100]()

## Monitoring and Evaluation

### Logging

SFT training supports both W&B and TensorBoard logging [openrlhf/trainer/sft_trainer.py:76-102]():
- Logs training loss, auxiliary loss, learning rate, and global steps.
- Tracks `train/global_step` to synchronize metrics across distributed ranks [openrlhf/trainer/sft_trainer.py:91-94]().

Sources: [openrlhf/trainer/sft_trainer.py:76-102]()

### Evaluation

Evaluation runs periodically during training according to configuration steps [openrlhf/trainer/sft_trainer.py:116-117]():
1. Model set to `eval()` mode [openrlhf/trainer/sft_trainer.py:146]().
2. Forward pass without gradient computation on validation dataloader.
3. Compute validation loss to monitor convergence and prevent overfitting [openrlhf/trainer/sft_trainer.py:22]().

Sources: [openrlhf/trainer/sft_trainer.py:22](), [openrlhf/trainer/sft_trainer.py:116-117](), [openrlhf/trainer/sft_trainer.py:146]()

---

# Page: Reward Model Training

# Reward Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/cli/serve_rm.py](openrlhf/cli/serve_rm.py)
- [openrlhf/trainer/rm_trainer.py](openrlhf/trainer/rm_trainer.py)
- [tests/test_preference_eval.py](tests/test_preference_eval.py)

</details>



## Purpose and Scope

Reward Model Training is the second phase in the RLHF pipeline, following Supervised Fine-Tuning (see [Supervised Fine-Tuning (SFT)](./5.1)). This page covers the training of a reward model that learns to score model outputs based on human preference data. The trained reward model assigns scalar scores to responses and is used during PPO training (see [PPO Training System](./4)) to provide reward signals.

For alternative preference learning methods that do not require a separate reward model, see [Direct Preference Optimization (DPO)](./5.3). For loss function implementation details, see [Loss Functions and Optimization](./5.4).

Sources: `[openrlhf/trainer/rm_trainer.py:12-43]()`, `[openrlhf/cli/serve_rm.py:16-40]()`

---

## Training Pipeline Overview

The reward model training process transforms a pretrained language model into a scoring model by adding a value head and training on preference pairs (chosen vs. rejected responses).

### High-Level Training Flow

Title: Reward Model Training Pipeline Flow
```mermaid
graph LR
    PretrainedLLM["PretrainedLLM"] --> AddHead["get_llm_for_sequence_regression()"]
    PrefData["Preference Dataset<br/>RewardDataset"] --> ConcatFwd["concatenated_forward()"]
    AddHead --> ConcatFwd
    ConcatFwd --> Loss["PairWiseLoss / LogExpLoss"]
    Loss --> Backward["strategy.backward()"]
    Backward --> RewardModel["RewardModelTrainer.fit()"]
```

Sources: `[openrlhf/trainer/rm_trainer.py:29-104]()`, `[openrlhf/trainer/rm_trainer.py:145-175]()`, `[openrlhf/cli/serve_rm.py:18-29]()`

---

## Model Architecture and Value Head

Reward models are constructed by adding a linear value head on top of a pretrained language model. The value head projects the final hidden state to a scalar reward score. In OpenRLHF, this is initialized via `get_llm_for_sequence_regression` `[openrlhf/cli/serve_rm.py:18-29]()`.

### Model Entity Mapping

Title: Code Entity Space Mapping for Reward Model Training
```mermaid
graph TD
    subgraph CodeEntitySpace
        RM_Trainer["RewardModelTrainer<br/>openrlhf/trainer/rm_trainer.py"]
        PW_Loss["PairWiseLoss<br/>openrlhf/models/loss.py"]
        LE_Loss["LogExpLoss<br/>openrlhf/models/loss.py"]
        Proxy["RewardModelProxy<br/>openrlhf/cli/serve_rm.py"]
        LLM_Reg["get_llm_for_sequence_regression<br/>openrlhf/models/utils.py"]
    end

    subgraph LogicFlow
        Proxy -- "Initializes" --> LLM_Reg
        RM_Trainer -- "Executes fit()" --> ConcatFwd["concatenated_forward()"]
        ConcatFwd -- "Computes scores" --> PW_Loss
        ConcatFwd -- "Computes scores" --> LE_Loss
    end
```

**Key Implementation Details:**

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| Model Type | Sequence regression model with value head | `[openrlhf/cli/serve_rm.py:18-29]()` |
| Loss Function | Selected via `loss` parameter in constructor | `[openrlhf/trainer/rm_trainer.py:58-63]()` |
| Token Processing | Handles extraction of reward from the final token | `[openrlhf/trainer/rm_trainer.py:145-165]()` |

Sources: `[openrlhf/trainer/rm_trainer.py:31-63]()`, `[openrlhf/cli/serve_rm.py:18-29]()`

---

## Loss Functions for Preference Learning

The reward model is trained using pairwise ranking losses that encourage chosen responses to receive higher scores than rejected responses.

### PairWiseLoss (Sigmoid Loss)

The default loss function uses a sigmoid-based formulation, implemented in the `PairWiseLoss` class:

```
loss = -log(sigmoid(r_chosen - r_rejected - margin))
```

Where:
- `r_chosen`: Reward score for the chosen response.
- `r_rejected`: Reward score for the rejected response.  
- `margin`: Optional margin term for controlling separation.

Sources: `[openrlhf/trainer/rm_trainer.py:58-60]()`

### LogExpLoss (Alternative)

An alternative loss formulation based on the Bradley-Terry model:

```
loss = log(1 + exp(r_rejected - r_chosen))
```

This loss is selected by setting the `loss` argument to something other than `"sigmoid"` in the `RewardModelTrainer` constructor `[openrlhf/trainer/rm_trainer.py:61-63]()`.

| Loss Type | Class | Formula | Characteristics |
|-----------|-------|---------|-----------------|
| **Sigmoid** | `PairWiseLoss` | `-log(σ(r_c - r_r - m))` | Supports margin for hard constraints |
| **LogExp** | `LogExpLoss` | `log(1 + exp(r_r - r_c))` | Standard Bradley-Terry formulation |

Sources: `[openrlhf/trainer/rm_trainer.py:61-63]()`

---

## Concatenated Forward Pass Pattern

A key optimization in reward model training is the **concatenated forward pass**, which processes chosen and rejected responses together in a single forward pass for efficiency.

### Concatenation Strategy

Title: Concatenated Forward Pass Architecture
```mermaid
graph TB
    subgraph InputPreparation
        ChosenIDs["chosen_ids batch_size x seq_len_c"]
        RejectIDs["reject_ids batch_size x seq_len_r"]
        Pad["Pad to max length"]
        Concat["torch.cat dim=0"]
        ChosenIDs --> Pad
        RejectIDs --> Pad
        Pad --> Concat
    end
    
    subgraph SingleForwardPass
        ConcatInput["concatenated_input 2*batch_size x max_len"]
        Model["model.forward()"]
        AllRewards["all_rewards 2*batch_size"]
        Concat --> ConcatInput
        ConcatInput --> Model
        Model --> AllRewards
    end
    
    subgraph OutputSplit
        Split["torch.chunk dim=0"]
        ChosenR["chosen_rewards batch_size"]
        RejectR["reject_rewards batch_size"]
        AllRewards --> Split
        Split --> ChosenR
        Split --> RejectR
    end
```

### Implementation Details

The `concatenated_forward` method in `RewardModelTrainer`:

1. **Input Handling**: Receives chosen and rejected IDs and masks `[openrlhf/trainer/rm_trainer.py:146-150]()`.
2. **Concatenation**: Stacks chosen and rejected inputs along the batch dimension.
3. **Single Forward Pass**: Processes concatenated batch through the model once `[openrlhf/trainer/rm_trainer.py:152-154]()`.
4. **Reward Extraction**: Extracts rewards from the last token position for each sequence.
5. **Splitting**: Divides output rewards back into chosen and rejected components.

Sources: `[openrlhf/trainer/rm_trainer.py:146-165]()`

---

## Training Loop, Evaluation, and Metrics

### Training Step Mechanics

The `RewardModelTrainer.fit()` method orchestrates the training loop `[openrlhf/trainer/rm_trainer.py:105-150]()`. It computes evaluation metrics including mean evaluation accuracy (`acc_mean`) across preference pairs and `eval_loss` `[tests/test_preference_eval.py:14-72]()`.

**Key Training Logic:**

| Logic | Description | Code Reference |
|-----------|-------------|----------------|
| **Accuracy** | Computed as percentage of samples where `chosen_reward > reject_reward` | `[openrlhf/trainer/rm_trainer.py:145-150]()` |
| **Auxiliary Loss** | Support for MoE load balancing via `aux_loss_coef` | `[openrlhf/trainer/rm_trainer.py:66-66]()` |
| **FP32 Loss** | Optional cast to FP32 for numerical stability via `compute_fp32_loss` | `[openrlhf/trainer/rm_trainer.py:72-72]()` |
| **Margin Loss** | Incorporates margin from dataset into the loss function | `[openrlhf/trainer/rm_trainer.py:71-71]()` |

Sources: `[openrlhf/trainer/rm_trainer.py:66-150]()`, `[tests/test_preference_eval.py:14-72]()`

---

## Dataset Format and Preprocessing

### RewardDataset Structure

The `RewardDataset` class handles preprocessing of preference data. It formats prompts and responses, applying chat templates if configured.

**Expected Dataset Schema:**

| Field | Description | Required |
|-------|-------------|----------|
| `prompt` | Input prompt/question | Optional |
| `chosen` | Preferred response | Yes |
| `rejected` | Rejected response | Yes |
| `margin` | Optional score margin | No |

**Padding Strategy:**
- For standard Reward Modeling, `RewardDataset` uses left padding or specific collate functions.

Sources: `[openrlhf/trainer/rm_trainer.py:146-150]()`

---

## Distributed Setup and Performance

Reward model training uses the `Strategy` pattern for distributed training orchestration.

**Key Strategy Methods Used:**

| Method | Purpose | Location in Code |
|--------|---------|------------------|
| `strategy.backward()` | Backward pass with mixed precision | `[openrlhf/trainer/rm_trainer.py:45-54]()` |
| `strategy.setup_dataloader()` | Setup distributed dataloader | `[openrlhf/trainer/rm_trainer.py:34-36]()` |
| `strategy.prepare()` | Prepare model, optimizer, scheduler | `[openrlhf/trainer/rm_trainer.py:29-54]()` |

### Performance Features
- **Sample Packing**: Enabled via `strategy.args.ds.packing_samples` to improve GPU utilization `[openrlhf/trainer/rm_trainer.py:69-69]()`.
- **MoE Support**: Handles auxiliary losses for Mixture-of-Experts models `[openrlhf/trainer/rm_trainer.py:66-66]()`.
- **Gradient Checkpointing**: Configurable via strategy settings to save memory.

Sources: `[openrlhf/trainer/rm_trainer.py:29-72]()`

---

## Reward Model Inference and Serving

For production use or evaluation outside the training loop, OpenRLHF provides a serving script to host reward models as a web service.

### RewardModelProxy Architecture

Title: RewardModelProxy Serving Architecture
```mermaid
graph TD
    FastAPI["FastAPI App /get_reward"] --> Proxy["RewardModelProxy<br/>openrlhf/cli/serve_rm.py"]
    Proxy -- "tokenize_fn()" --> Model["reward_model<br/>get_llm_for_sequence_regression()"]
    Model -- "Forward Pass" --> Proxy
    Proxy -- "JSON Response" --> FastAPI
```

**Key Features:**
- **Normalization Support**: Optionally normalizes scores using mean/std from model config if `--reward.normalize_enable` is set `[openrlhf/cli/serve_rm.py:21-21]()`.
- **Batching**: Supports batching multiple queries for improved throughput via `--batch_size` `[openrlhf/cli/serve_rm.py:40-40]()`.
- **Value Head Prefix**: Configurable prefix for the value head weight `[openrlhf/cli/serve_rm.py:26-26]()`.

Sources: `[openrlhf/cli/serve_rm.py:16-60]()`, `[openrlhf/cli/serve_rm.py:126-137]()`

---

# Page: Direct Preference Optimization (DPO)

# Direct Preference Optimization (DPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/scripts/train_dpo_llama.sh](examples/scripts/train_dpo_llama.sh)
- [examples/scripts/train_sft_mixtral_lora.sh](examples/scripts/train_sft_mixtral_lora.sh)
- [openrlhf/cli/train_dpo.py](openrlhf/cli/train_dpo.py)
- [openrlhf/trainer/dpo_trainer.py](openrlhf/trainer/dpo_trainer.py)

</details>



This page details the Direct Preference Optimization (DPO) training implementation in OpenRLHF (`[openrlhf/trainer/dpo_trainer.py:12-30]()`), covering the `DPOTrainer` class, the preference loss formulation, variant methods like IPO and cDPO, and the concatenated forward pass optimization strategy.

---

## Overview and Motivation

Direct Preference Optimization (DPO) is a preference-based alignment method that optimizes language model policies directly from preference data without requiring an explicit reward model `[openrlhf/trainer/dpo_trainer.py:12-30]()`. DPO provides an alternative to the traditional three-phase RLHF pipeline (SFT → RM → PPO) by directly training on paired preference examples `[openrlhf/cli/train_dpo.py:68-85]()`.

For the underlying loss function details, see [Loss Functions and Optimization](5.4). For traditional reward model-based RLHF, see [Reward Model Training](5.2) and [PPO Training System](4).

### Key Characteristics

| Aspect | DPO Approach |
|--------|--------------|
| **Models Required** | Policy model (`Actor`) + frozen reference model (`Actor`) `[openrlhf/trainer/dpo_trainer.py:17-18]()` |
| **Training Data** | Pairwise preference data (chosen/rejected) via `RewardDataset` `[openrlhf/cli/train_dpo.py:78-85]()` |
| **Loss Function** | Binary cross-entropy on preference likelihood via `DPOLoss` `[openrlhf/trainer/dpo_trainer.py:64]()` |
| **Optimization** | Standard supervised learning via `DPOTrainer.fit()` `[openrlhf/trainer/dpo_trainer.py:106-133]()` |
| **Memory Efficiency** | Higher than PPO (no critic model, no rollout buffer) `[openrlhf/trainer/dpo_trainer.py:32-47]()` |
| **Training Speed** | Faster than PPO due to simpler gradient-based optimization `[openrlhf/trainer/dpo_trainer.py:106-159]()` |

Sources: `[openrlhf/trainer/dpo_trainer.py:12-30]`, `[openrlhf/models/loss.py:203-210]`, `[openrlhf/cli/train_dpo.py:78-85]`

---

## DPO Training Pipeline

The following diagram illustrates the flow from preference data to policy optimization, mapping high-level concepts to specific code entities.

### System Architecture to Code Mapping

```mermaid
graph TB
    subgraph "Data Preparation"
        RawData["PreferenceDataset<br/>(chosen/rejected pairs)"]
        blending["blending_datasets()"]
        RewardDS["RewardDataset<br/>(is_dpo=True)"]
        Collate["RewardDataset.collate_fn"]
    end
    
    subgraph "Model Space"
        PolicyModel["Actor<br/>(trainable policy)"]
        RefModel["Actor<br/>(frozen reference)"]
    end
    
    subgraph "DPOTrainer Execution"
        ConcatInput["concatenated_forward()<br/>chosen + rejected"]
        PolicyForward["model.forward()<br/>policy logps"]
        RefForward["ref_model.forward()<br/>ref logps (no_grad)"]
        DPOLossFn["DPOLoss<br/>(beta, label_smoothing, ipo)"]
        Backward["strategy.backward()<br/>DeepSpeed optimizer"]
    end
    
    RawData --> blending
    blending --> RewardDS
    RewardDS --> Collate
    
    Collate --> ConcatInput
    ConcatInput --> PolicyForward
    ConcatInput --> RefForward
    PolicyForward --> DPOLossFn
    RefForward --> DPOLossFn
    DPOLossFn --> Backward
    Backward --> PolicyModel
```
Sources: `[openrlhf/cli/train_dpo.py:68-85]`, `[openrlhf/trainer/dpo_trainer.py:146-173]`, `[openrlhf/models/loss.py:203-240]`

**Training Flow:**

1. **Initialization:** Load the model as both policy and reference `[openrlhf/cli/train_dpo.py:20,42]()`. The reference model is frozen and evaluated under `torch.no_grad()` `[openrlhf/trainer/dpo_trainer.py:147,160]()`.
2. **Data Loading:** `RewardDataset` processes preference pairs with `is_dpo=True` `[openrlhf/cli/train_dpo.py:78-85]()`. `prompt_id_lens` are extracted to correctly mask out prompt tokens during log probability calculation `[openrlhf/trainer/dpo_trainer.py:151-158]()`.
3. **Concatenated Forward:** Combine chosen and rejected sequences in a single batched forward pass to optimize GPU throughput `[openrlhf/trainer/dpo_trainer.py:157-159]()`.
4. **Log Probability Computation:** Calculate per-token log probabilities for both policy and reference models `[openrlhf/trainer/dpo_trainer.py:157-163]()`.
5. **Loss Calculation:** `DPOLoss` computes preference loss based on log probability differences relative to the reference model `[openrlhf/trainer/dpo_trainer.py:64,166-168]()`.
6. **Optimization:** Standard gradient update using the configured `Strategy` `[openrlhf/trainer/dpo_trainer.py:172-173]()`.

Sources: `[openrlhf/cli/train_dpo.py:68-85]`, `[openrlhf/trainer/dpo_trainer.py:146-173]`, `[openrlhf/models/loss.py:203-240]`

---

## DPOTrainer Class

The `DPOTrainer` class (`[openrlhf/trainer/dpo_trainer.py:12]`) orchestrates the DPO training process. It manages two models, handles the concatenated forward pass optimization, and implements training and evaluation loops `[openrlhf/trainer/dpo_trainer.py:32-73]()`.

### Class Structure

```mermaid
graph LR
    DPOTrainer["DPOTrainer"]
    
    DPOTrainer --> model["model: Actor<br/>(trainable)"]
    DPOTrainer --> ref_model["ref_model: Actor<br/>(frozen)"]
    DPOTrainer --> loss_fn["loss_fn: DPOLoss"]
    DPOTrainer --> optimizer["optimizer: Optimizer"]
    DPOTrainer --> scheduler["scheduler: Scheduler"]
    
    DPOTrainer --> fit["fit()<br/>Main training loop"]
    DPOTrainer --> concatenated_forward["concatenated_forward()<br/>Batch concatenation logic"]
```
Sources: `[openrlhf/trainer/dpo_trainer.py:32-73]`, `[openrlhf/trainer/dpo_trainer.py:106-159]`

### Key Methods

- **`__init__` Initialization:** Sets up the trainable policy model and reference model `[openrlhf/trainer/dpo_trainer.py:52-55]()`, instantiates `DPOLoss` with `beta`, `label_smoothing`, and `ipo_enable` parameters `[openrlhf/trainer/dpo_trainer.py:64]()`, and configures auxiliary loss coefficients for Mixture-of-Experts models alongside NLL loss regularization `[openrlhf/trainer/dpo_trainer.py:67-70]()`.
- **`fit` Training Loop:** Iterates through epochs and data loader micro-batches, invoking optimizer steps, learning rate scheduling, and logging metrics `[openrlhf/trainer/dpo_trainer.py:106-133]()`.
- **`concatenated_forward` Optimization:** Executes a combined forward pass for chosen and rejected token sequences, returning `chosen_logps`, `rejected_logps`, `aux_loss`, and `nll_loss` `[openrlhf/trainer/dpo_trainer.py:157-159]()`.

Sources: `[openrlhf/trainer/dpo_trainer.py:32-73]`, `[openrlhf/trainer/dpo_trainer.py:106-159]`

---

## DPO Loss Formulation

DPO derives a loss function that optimizes the policy to prefer chosen responses over rejected responses based on the Bradley-Terry preference model `[openrlhf/models/loss.py:203-210]()`.

### Mathematical Formulation

The DPO loss for a preference pair (chosen response $y_w$, rejected response $y_l$) given prompt $x$ is implemented in `DPOLoss` (`[openrlhf/models/loss.py:203]()`):

$$
\mathcal{L}_{\text{DPO}} = -\log \sigma\left(\beta \log \frac{\pi_\theta(y_w|x)}{\pi_{\text{ref}}(y_w|x)} - \beta \log \frac{\pi_\theta(y_l|x)}{\pi_{\text{ref}}(y_l|x)}\right)
$$

Where:
- $\pi_\theta$ is the trainable policy model (`model`) `[openrlhf/trainer/dpo_trainer.py:17]()`.
- $\pi_{\text{ref}}$ is the frozen reference model (`ref_model`) `[openrlhf/trainer/dpo_trainer.py:18]()`.
- $\beta$ is the inverse temperature parameter (`self.beta`) `[openrlhf/models/loss.py:204]()`.

### Implicit Reward

The DPO formulation implicitly defines a reward function from log probability ratios:
`reward = beta * (logps - ref_logps)` `[openrlhf/models/loss.py:246-247]()`. These implicit rewards are evaluated to monitor preference accuracy and logged during training `[openrlhf/trainer/dpo_trainer.py:166-168]()`.

Sources: `[openrlhf/models/loss.py:203-258]`, `[openrlhf/trainer/dpo_trainer.py:166-168]`

---

## Concatenated Forward Pass

A key optimization in OpenRLHF's DPO implementation is the concatenated forward pass, which processes chosen and rejected sequences together in a single batch to minimize parallel communication overhead `[openrlhf/trainer/dpo_trainer.py:157-159]()`.

### Logic Flow

```mermaid
graph TB
    subgraph "Input Preparation"
        ChosenSeq["chosen_ids"]
        RejectSeq["reject_ids"]
        Concat["concatenated_forward()"]
        ConcatSeq["input_ids (2*Batch)"]
    end
    
    subgraph "Model Execution"
        ConcatSeq --> ModelForward["Actor.forward()"]
        ModelForward --> AllLogProbs["per_token_logps"]
    end
    
    subgraph "Log Prob Extraction"
        AllLogProbs --> Split["Split Batch"]
        Split --> ChosenLogPs["chosen_logps"]
        Split --> RejectedLogPs["rejected_logps"]
    end
```
Sources: `[openrlhf/trainer/dpo_trainer.py:146-163]`, `[openrlhf/cli/train_dpo.py:31]`

### Masking and Log Probability Computation

The `concatenated_forward` method handles:
1. **Prompt Masking:** Excludes prompt tokens from loss computation using `prompt_id_lens` to ensure the policy is penalized strictly for response generation `[openrlhf/trainer/dpo_trainer.py:151-158]()`.
2. **Attention Masking:** Uses attention masks (`c_mask`, `r_mask`) to handle variable-length sequences correctly `[openrlhf/trainer/dpo_trainer.py:153-155]()`.
3. **Sequence Packing:** Supports sample packing via `--ds.packing_samples` to combine multiple short sequences into fixed-length tensors and maximize hardware efficiency `[openrlhf/trainer/dpo_trainer.py:73]`, `[openrlhf/cli/train_dpo.py:31]()`.

Sources: `[openrlhf/trainer/dpo_trainer.py:146-163]`, `[openrlhf/cli/train_dpo.py:31]`

---

## DPO Variants and Regularization

OpenRLHF implements several DPO variants and regularization techniques within `DPOLoss` and `DPOTrainer` `[openrlhf/trainer/dpo_trainer.py:64-70]()`.

### IPO (Identity Preference Optimization)

IPO replaces the log-sigmoid objective with a quadratic squared-error objective to mitigate overfitting on preference data `[openrlhf/models/loss.py:253-254]()`.
- **Activation:** Triggered by the `--model.ipo_enable` configuration flag `[examples/scripts/train_dpo_llama.sh:28]()`.
- **Implementation:** When enabled, the loss is calculated using squared differences instead of binary cross-entropy `[openrlhf/models/loss.py:253-254]()`.

### cDPO (Conservative DPO)

cDPO incorporates label smoothing into the preference targets to increase robustness against noisy or incorrect preference annotations `[openrlhf/models/loss.py:251]()`.
- **Activation:** Controlled by the `--model.label_smoothing` argument `[examples/scripts/train_dpo_llama.sh:29]()`.
- **Implementation:** Applies smoothing coefficients directly within the cross-entropy formulation `[openrlhf/models/loss.py:251]()`.

### NLL Loss Regularization

Regularizes the policy model with a standard negative log-likelihood (SFT) loss on chosen responses to preserve general language modeling capabilities and prevent policy degradation `[openrlhf/trainer/dpo_trainer.py:70]()`.
- **Activation:** Configured via `--model.nll_loss_coef` `[examples/scripts/train_dpo_llama.sh:32]()`.
- **Implementation:** The computed `nll_loss` is combined with the main DPO loss objective `[openrlhf/trainer/dpo_trainer.py:157,171]()`.

Sources: `[openrlhf/models/loss.py:203-258]`, `[openrlhf/trainer/dpo_trainer.py:64-71]`, `[examples/scripts/train_dpo_llama.sh:28-32]`

---

## Metrics and Monitoring

During training, `DPOTrainer` tracks key metrics to monitor alignment progress and convergence `[openrlhf/trainer/dpo_trainer.py:174-182]()`:

- **`train/loss`**: Total composite loss combining DPO loss, auxiliary MoE loss, and NLL regularization `[openrlhf/trainer/dpo_trainer.py:181]()`.
- **`train/acc`**: Preference accuracy percentage indicating how frequently the chosen response implicit reward exceeds the rejected response reward `[openrlhf/trainer/dpo_trainer.py:175]()`.
- **`train/chosen_reward`**: Average implicit reward computed for chosen responses `[openrlhf/trainer/dpo_trainer.py:176]()`.
- **`train/reject_reward`**: Average implicit reward computed for rejected responses `[openrlhf/trainer/dpo_trainer.py:177]()`.

Sources: `[openrlhf/trainer/dpo_trainer.py:174-182]`

---

# Page: Loss Functions and Optimization

# Loss Functions and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/models/loss.py](openrlhf/models/loss.py)
- [openrlhf/models/ring_attn_utils.py](openrlhf/models/ring_attn_utils.py)
- [openrlhf/trainer/ppo_utils/replay_buffer.py](openrlhf/trainer/ppo_utils/replay_buffer.py)
- [openrlhf/utils/loss_utils.py](openrlhf/utils/loss_utils.py)
- [tests/test_loss_aggregation.py](tests/test_loss_aggregation.py)

</details>





This page documents all loss functions implemented in OpenRLHF and their optimization features. OpenRLHF provides distinct loss functions covering supervised learning, reinforcement learning, and preference learning, optimized for distributed environments.

---

## Loss Function Taxonomy

All loss functions are implemented as `nn.Module` subclasses in `openrlhf/models/loss.py` [openrlhf/models/loss.py:42-335](). The following diagram maps each active loss function to its primary training paradigm and code entities:

Title: Loss Function to Training Script Mapping
```mermaid
graph TB
    subgraph "Language Model Losses"
        GPTLMLoss["GPTLMLoss<br/>openrlhf/models/loss.py:42"]
        SFTLoss["SFTLoss<br/>openrlhf/models/loss.py:87"]
    end
    
    subgraph "RL Policy & Value Losses"
        PolicyLoss["PolicyLoss<br/>openrlhf/models/loss.py:116"]
        ValueLoss["ValueLoss<br/>openrlhf/models/loss.py:270"]
    end
    
    subgraph "Preference Learning Losses"
        PairWiseLoss["PairWiseLoss<br/>openrlhf/models/loss.py:304"]
        LogExpLoss["LogExpLoss<br/>openrlhf/models/loss.py:327"]
    end
    
    subgraph "Direct Preference Optimization"
        DPOLoss["DPOLoss<br/>openrlhf/models/loss.py:331"]
    end
    
    GPTLMLoss --> PreTrain["train_sft --pretrain_mode"]
    SFTLoss --> SFT["train_sft"]
    PolicyLoss --> PPO["ActorPPOTrainer"]
    ValueLoss --> Critic["CriticPPOTrainer"]
    PairWiseLoss --> RM["RewardModelTrainer"]
    LogExpLoss --> RM
    DPOLoss --> DPO["train_dpo"]
```

Sources: [openrlhf/models/loss.py:42-335]()

---

## Loss Function Reference Table

| Loss Class | Training Method | Loss Type | Key Parameters | Returns |
|------------|----------------|-----------|----------------|---------|
| `GPTLMLoss` | Pretraining, SFT | Cross-entropy | `ring_attn_group` | Scalar loss |
| `SFTLoss` | SFT | Negative log-likelihood | `token_level_loss` | Scalar loss |
| `PolicyLoss` | PPO, GSPO | Clipped surrogate | `clip_eps_low`, `dual_clip`, `policy_loss_type` | loss, clip_ratio, ppo_kl, vllm_kl |
| `ValueLoss` | PPO (Critic) | MSE with clipping | `clip_eps`, `token_level_loss` | Scalar loss |
| `PairWiseLoss` | Reward modeling | Bradley-Terry | `margin` (optional) | Scalar loss |
| `LogExpLoss` | Reward modeling | Log-exponential | None | Scalar loss |
| `DPOLoss` | DPO, IPO, cDPO | KL-regularized | `beta`, `label_smoothing`, `ipo` | loss, chosen_rewards, rejected_rewards |

Sources: [openrlhf/models/loss.py:42-335]()

---

## Language Model Losses

### GPTLMLoss

`GPTLMLoss` implements standard causal language modeling loss using cross-entropy on next-token prediction. It includes native support for Ring Attention sequence parallelism [openrlhf/models/loss.py:42-47]().

**Implementation Details:**
- **Ring Attention Support**: When `ring_attn_group` is provided, the loss computation is partitioned across sequence chunks [openrlhf/models/loss.py:59-64]().
- **Shift Logic**: Applies standard autoregressive shift where `shift_logits` at position $t$ predict `shift_labels` at position $t+1$ [openrlhf/models/loss.py:66-67]().
- **Gradient Preservation**: Handles chunks where all labels are `IGNORE_INDEX` by returning a zeroed mean of logits to maintain the computation graph [openrlhf/models/loss.py:70-72]().
- **Aggregation**: Uses `dist.all_reduce` with `ReduceOp.SUM` across the ring attention group to synchronize loss and divides by the world size [openrlhf/models/loss.py:76-77]().

Sources: [openrlhf/models/loss.py:42-84]()

---

### SFTLoss

`SFTLoss` computes masked negative log-likelihood for supervised fine-tuning, applying loss only to completion tokens [openrlhf/models/loss.py:87-94]().

**Implementation Details:**
- **Loss Aggregation**: Uses the `aggregate_loss` utility to handle different normalization schemes [openrlhf/models/loss.py:104-111]().
- **Token-Level vs Sequence-Level**: 
    - **Token-level** (`token_level_loss=True`): Averages loss across all valid tokens globally using `batch_num_tokens` [openrlhf/models/loss.py:21, 29-32]().
    - **Sequence-level** (`token_level_loss=False`): Averages loss per sequence first, then averages across the global batch using `global_batch_size` [openrlhf/models/loss.py:22, 34-39]().

Sources: [openrlhf/models/loss.py:11-40](), [openrlhf/models/loss.py:87-113]()

---

## RL Policy and Value Losses

### PolicyLoss

`PolicyLoss` implements PPO's clipped surrogate objective with extensions for Dual-Clip PPO, GSPO, and Importance Sampling (IS) correction for vLLM-generated experiences [openrlhf/models/loss.py:116-140]().

Title: PolicyLoss Computation Flow
```mermaid
graph LR
    Input["log_probs, old_log_probs,<br/>advantages, action_mask"]
    
    Input --> RatioCalc["Compute ratio:<br/>r = exp(log_probs - old_log_probs)"]
    
    RatioCalc --> GSPO{"policy_loss_type<br/>== 'gspo'?"}
    
    GSPO -->|Yes| GSPOSeq["Sequence-level ratio:<br/>r = exp(sum(log_ratio * mask) / sum(mask))"]
    GSPO -->|No| StandardPPO["Token-level ratio"]
    
    GSPOSeq --> Clipping
    StandardPPO --> Clipping["Compute surr1 = r * A<br/>surr2 = clip(r, 1±ε) * A"]
    
    Clipping --> DualClip{"dual_clip<br/>enabled?"}
    
    DualClip -->|Yes| DualLogic["Apply dual-clip:<br/>extra bound for A < 0"]
    DualClip -->|No| Standard["loss = -min(surr1, surr2)"]
    
    DualLogic --> Output
    Standard --> Output["loss, clip_ratio,<br/>ppo_kl, vllm_kl"]
```

**Advanced Features:**
1. **Dual-Clip PPO**: Adds a lower bound for negative advantages to prevent excessively large policy updates [openrlhf/models/loss.py:191-193]().
2. **GSPO (Generalized Self-Play Optimization)**: Uses a sequence-level importance ratio instead of token-level [openrlhf/models/loss.py:170-178]().
3. **vLLM IS Correction**: Corrects for the lag between the rollout policy (vLLM) and the training policy (DeepSpeed). Supports `tis` (Truncated IS), `icepop`, and `seq-mask-tis` [openrlhf/models/loss.py:138-140, 207-226](). The `is_correction_level`, `is_correction_mode`, and `is_correction_gating` parameters control how this correction is applied, with checks to ensure valid combinations [openrlhf/models/loss.py:159-169]().

Sources: [openrlhf/models/loss.py:116-243]()

---

### ValueLoss

`ValueLoss` implements the clipped value function objective used in `CriticPPOTrainer` [openrlhf/models/loss.py:270-273]().

**Implementation Details:**
- **Clipping**: If `clip_eps` is provided, the loss is the maximum of the standard squared error and the clipped squared error relative to `old_values` [openrlhf/models/loss.py:287-291]().
- **Normalization**: Returns `0.5 * loss` to align with standard MSE gradient conventions [openrlhf/models/loss.py:300]().

Sources: [openrlhf/models/loss.py:270-301]()

---

## Preference Learning Losses

### PairWiseLoss & LogExpLoss

These losses are used in `RewardModelTrainer` to learn a scalar reward from preference pairs [openrlhf/models/loss.py:304-328]().
- **PairWiseLoss**: Implements the Bradley-Terry model with an optional margin: $-\log(\sigma(r_{chosen} - r_{rejected} - margin))$ [openrlhf/models/loss.py:311-314]().
- **LogExpLoss**: An alternative formulation using `log(1 + exp(rejected - chosen))` [openrlhf/models/loss.py:327]().

Sources: [openrlhf/models/loss.py:304-328]()

---

### DPOLoss

`DPOLoss` implements Direct Preference Optimization, allowing for policy alignment without a separate reward model [openrlhf/models/loss.py:331-335]().

**Implementation Details:**
- **Standard DPO**: Uses a log-sigmoid loss on the difference between policy log-ratios and reference log-ratios [openrlhf/models/loss.py:335]().
- **IPO Variant**: If `ipo=True`, uses a squared error loss on the log-ratio difference [openrlhf/models/loss.py:335]().
- **cDPO**: Supports label smoothing via `label_smoothing` to handle noisy preference data [openrlhf/models/loss.py:335]().

Sources: [openrlhf/models/loss.py:331-335]()

---

## Optimization and Global Normalization

### Loss Aggregation Logic

OpenRLHF uses a unified `aggregate_loss` function to ensure consistent normalization across distributed processes [openrlhf/models/loss.py:11-28]().
- **DP Scaling**: Multiplies by `dp_size` when `batch_num_tokens` or `global_batch_size` is provided to compensate for DeepSpeed's internal gradient averaging across ranks [openrlhf/models/loss.py:32, 39]().
- **Global Normalization**: The `get_loss_batch_info` utility synchronizes token counts and batch sizes across the distributed group using `dist.all_reduce` [openrlhf/utils/loss_utils.py:15-51]().

Sources: [openrlhf/models/loss.py:11-40](), [openrlhf/utils/loss_utils.py:15-51]()

### Gradient Accumulation Global Normalization

To ensure that gradients are correctly normalized across multiple micro-batches in a gradient accumulation window, OpenRLHF provides `iter_grad_accum_global_norm` [openrlhf/utils/loss_utils.py:80-105]().

Title: Gradient Accumulation Global Normalization Workflow
```mermaid
graph TD
    DataIter["data_iter (Micro-batches)"] --> Grouping["Group into window of size 'gas' via iter_grad_accum_global_norm"]
    Grouping --> GlobalNorm["_optimizer_step_loss_norm:<br/>Sum tokens/samples across ranks & window"]
    GlobalNorm --> PreComp["Pre-compensate DeepSpeed:<br/>Divide by 'gas'"]
    PreComp --> Yield["Yield (item, info) for each micro-batch"]
    Yield --> AggregateLoss["aggregate_loss(..., **info)"]
```

- **Invariance**: This ensures the loss is a mean over the whole optimizer step rather than a mean of per-micro-batch means, which is critical when micro-batches have uneven token counts [openrlhf/utils/loss_utils.py:85-87]().
- **DeepSpeed Integration**: It pre-compensates for DeepSpeed's `1/gas` scaling by dividing the global token count by `gas` [openrlhf/utils/loss_utils.py:60-66]().
- **Replay Buffer Integration**: For PPO, `NaiveReplayBuffer` supports `setup_dynamic_batch` to pre-calculate these global normalization constants for each step, ensuring correct loss scaling and optimizer steps for dynamic batching [openrlhf/trainer/ppo_utils/replay_buffer.py:91-170]().

Sources: [openrlhf/utils/loss_utils.py:54-105](), [openrlhf/trainer/ppo_utils/replay_buffer.py:91-170](), [tests/test_loss_aggregation.py:151-180]()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/datasets/prompts_dataset.py](openrlhf/datasets/prompts_dataset.py)
- [openrlhf/datasets/reward_dataset.py](openrlhf/datasets/reward_dataset.py)
- [openrlhf/datasets/sft_dataset.py](openrlhf/datasets/sft_dataset.py)
- [openrlhf/datasets/utils.py](openrlhf/datasets/utils.py)
- [tests/test_dataset_utils.py](tests/test_dataset_utils.py)

</details>





## Purpose and Scope

This document provides a high-level overview of OpenRLHF's data processing pipeline, which transforms raw datasets into properly formatted, tokenized, and batched inputs for model training. The pipeline handles all training methods including Supervised Fine-Tuning (SFT), reward model training, Direct Preference Optimization (DPO), and Reinforcement Learning (PPO/REINFORCE++).

As a parent page, this section introduces the core architecture and dataset mapping. For detailed information about specific dataset classes, parallel map processing, and collation strategies, see [Dataset Classes and Preprocessing](#6.1). For chat template application, input formatting, multi-turn handling, and VLM image tags, see [Chat Templates and Data Formatting](#6.2).

Sources: [openrlhf/datasets/sft_dataset.py:9-30](), [openrlhf/datasets/reward_dataset.py:9-45](), [openrlhf/datasets/prompts_dataset.py:26-45](), [openrlhf/datasets/utils.py:10-99]()

## Overview

OpenRLHF's data processing pipeline follows a three-stage transformation workflow:

1. **Raw Dataset Loading** - Loads data from HuggingFace Hub, ModelScope, or local files via `blending_datasets` [openrlhf/datasets/utils.py:10-99]().
2. **Preprocessing and Tokenization** - Applies chat templates, tokenizes text sequences, and computes loss masks or response ranges [openrlhf/datasets/sft_dataset.py:9-30]().
3. **Batching and Collation** - Pads sequences and constructs mini-batches for distributed trainers using utility functions like `zero_pad_sequences` [openrlhf/utils/utils.py:6]().

Each training method utilizes a specialized dataset class that implements method-specific logic while sharing common patterns for template application and tokenization.

Sources: [openrlhf/datasets/sft_dataset.py:9-30](), [openrlhf/datasets/reward_dataset.py:9-45](), [openrlhf/datasets/prompts_dataset.py:26-45](), [openrlhf/datasets/utils.py:10-99]()

## Data Processing Architecture

The following diagram illustrates the flow from natural language data sources to tensor entities consumed by distributed trainers, bridging high-level concepts with exact code entities.

### Data Flow Pipeline
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        HF["HuggingFace Datasets"]
        MS["ModelScope Datasets"]
        Local["Local JSON/JSONL/Parquet Files"]
    end
    
    subgraph "CodeEntitySpace"
        Blend["blending_datasets()<br/>openrlhf/datasets/utils.py"]
        SFT["SFTDataset<br/>openrlhf/datasets/sft_dataset.py"]
        RM["RewardDataset<br/>openrlhf/datasets/reward_dataset.py"]
        Prompt["PromptDataset<br/>openrlhf/datasets/prompts_dataset.py"]
        ChatTemplate["apply_chat_template()<br/>tokenizer.apply_chat_template"]
        Tokenizer["tokenizer()<br/>HF AutoTokenizer"]
        LossMask["Loss Mask & Response Ranges<br/>sft_dataset.py:92-134"]
        Collate["collate_fn()<br/>Dataset-specific"]
        Padding["zero_pad_sequences()<br/>openrlhf/utils/utils.py"]
        DataLoader["DistributedDataLoader"]
    end
    
    HF --> Blend
    MS --> Blend
    Local --> Blend
    
    Blend --> SFT
    Blend --> RM
    Blend --> Prompt
    
    SFT --> ChatTemplate
    RM --> ChatTemplate
    Prompt --> ChatTemplate
    
    ChatTemplate --> Tokenizer
    Tokenizer --> LossMask
    
    LossMask --> Collate
    Collate --> Padding
    Padding --> DataLoader
```

Sources: [openrlhf/datasets/sft_dataset.py:33-87](), [openrlhf/datasets/reward_dataset.py:48-100](), [openrlhf/datasets/prompts_dataset.py:48-90](), [openrlhf/datasets/utils.py:10-99]()

## Training Method to Dataset Mapping

OpenRLHF maps each training strategy to a dedicated PyTorch `Dataset` subclass:

| Training Method | Dataset Class | Primary File | Key Features |
| :--- | :--- | :--- | :--- |
| **SFT** (Supervised Fine-Tuning) | `SFTDataset` | [openrlhf/datasets/sft_dataset.py:33]() | Loss mask for prompt vs response, pretrain mode, multi-turn support |
| **Reward Model** | `RewardDataset` | [openrlhf/datasets/reward_dataset.py:48]() | Paired chosen/rejected sequences, left padding, margin support |
| **DPO/IPO/cDPO** | `RewardDataset` (`is_dpo=True`) | [openrlhf/datasets/reward_dataset.py:69]() | Right padding, prompt length tracking for concatenated forward |
| **PPO/REINFORCE++** | `PromptDataset` | [openrlhf/datasets/prompts_dataset.py:48]() | Prompt-only dataset, optional labels, VLM image support |

Sources: [openrlhf/datasets/sft_dataset.py:33-61](), [openrlhf/datasets/reward_dataset.py:48-86](), [openrlhf/datasets/prompts_dataset.py:48-73]()

## Dataset Class Architecture

The following diagram details the class hierarchy and relationships between dataset implementations and utility modules.

### Dataset Class Hierarchy and Dependencies
```mermaid
graph TB
    subgraph "Base_Classes"
        TorchDataset["torch.utils.data.Dataset"]
    end
    
    subgraph "OpenRLHF_Dataset_Classes"
        SFTDataset["SFTDataset<br/>openrlhf/datasets/sft_dataset.py"]
        RewardDataset["RewardDataset<br/>openrlhf/datasets/reward_dataset.py"]
        PromptDataset["PromptDataset<br/>openrlhf/datasets/prompts_dataset.py"]
    end
    
    subgraph "Preprocessing_Functions"
        SFTPre["preprocess_data()<br/>sft_dataset.py:9"]
        RMPre["preprocess_data()<br/>reward_dataset.py:9"]
        PromptPre["preprocess_data()<br/>prompts_dataset.py:26"]
    end
    
    subgraph "Shared_Utilities"
        ZeroPad["zero_pad_sequences()<br/>openrlhf/utils/utils.py"]
        Blending["blending_datasets()<br/>openrlhf/datasets/utils.py"]
    end
    
    TorchDataset --> SFTDataset
    TorchDataset --> RewardDataset
    TorchDataset --> PromptDataset
    
    SFTDataset --> SFTPre
    RewardDataset --> RMPre
    PromptDataset --> PromptPre
    
    SFTDataset --> ZeroPad
    RewardDataset --> ZeroPad
    
    SFTDataset --> Blending
    RewardDataset --> Blending
    PromptDataset --> Blending
```

For detailed class implementations, parallel processing logic (`num_proc`), and batch collation methods, see [Dataset Classes and Preprocessing](#6.1).

Sources: [openrlhf/datasets/sft_dataset.py:33-168](), [openrlhf/datasets/reward_dataset.py:48-200](), [openrlhf/datasets/prompts_dataset.py:48-109]()

## Common Processing Patterns

1. **Configuration from Strategy Arguments**: Dataset classes extract configuration attributes from `strategy.args.data` during initialization, such as `input_key`, `prompt_key`, `output_key`, and `apply_chat_template` [openrlhf/datasets/sft_dataset.py:63-65](), [openrlhf/datasets/reward_dataset.py:76-79]().
2. **Dataset Blending**: The `blending_datasets` function merges multiple data sources with optional probability sampling or concatenation [openrlhf/datasets/utils.py:10-99]().
3. **Template Application**: Text is formatted using either HuggingFace chat templates or custom string templates via `preprocess_data` [openrlhf/datasets/sft_dataset.py:9-30](), [openrlhf/datasets/reward_dataset.py:9-45]().
4. **Tokenization and EOS Handling**: Datasets ensure EOS tokens are correctly appended and preserved during tokenization to prevent unexpected truncation [openrlhf/datasets/reward_dataset.py:141-169]().

For deeper coverage on chat templates, structured message handling, and VLM image tag parsing (`_str_to_content_list`), see [Chat Templates and Data Formatting](#6.2).

Sources: [openrlhf/datasets/sft_dataset.py:9-65](), [openrlhf/datasets/reward_dataset.py:9-169](), [openrlhf/datasets/utils.py:10-99]()

## Summary

OpenRLHF's data processing pipeline unifies dataset loading, preprocessing, tokenization, and batch collation across all training paradigms. For further details, navigate to the child pages:
- [Dataset Classes and Preprocessing](#6.1)
- [Chat Templates and Data Formatting](#6.2)

Sources: [openrlhf/datasets/sft_dataset.py](), [openrlhf/datasets/reward_dataset.py](), [openrlhf/datasets/prompts_dataset.py]()

---

# Page: Dataset Classes and Preprocessing

# Dataset Classes and Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/datasets/prompts_dataset.py](openrlhf/datasets/prompts_dataset.py)
- [openrlhf/datasets/reward_dataset.py](openrlhf/datasets/reward_dataset.py)
- [openrlhf/datasets/sft_dataset.py](openrlhf/datasets/sft_dataset.py)
- [tests/test_eval_dataloader.py](tests/test_eval_dataloader.py)

</details>



## Purpose and Scope

This document covers the dataset classes and preprocessing logic in OpenRLHF's data pipeline. It details the three main dataset classes (`SFTDataset` [openrlhf/datasets/sft_dataset.py:33-53](), `RewardDataset` [openrlhf/datasets/reward_dataset.py:48-67](), and `PromptDataset` [openrlhf/datasets/prompts_dataset.py:48-64]()) and their preprocessing, tokenization, and batching mechanisms. These classes transform raw HuggingFace datasets into tokenized batches ready for model consumption.

For information about chat template configuration and multi-turn conversation formatting, see Section 6.2.

---

## Dataset Class Overview

OpenRLHF provides three specialized dataset classes, each designed for a specific training paradigm:

| Dataset Class | Purpose | Training Methods | Key Features |
|--------------|---------|------------------|--------------|
| `SFTDataset` | Supervised fine-tuning | SFT, Pretrain | Loss masking, multi-turn support, pretrain mode |
| `RewardDataset` | Preference learning | RM, DPO | Chosen/rejected pairs, margin loss, DPO length filtering |
| `PromptDataset` | Generation prompts | PPO | VLM image tag support, datasource tracking |

### Dataset Class Hierarchy and Data Flow

The following diagram maps the relationship between dataset classes, their internal preprocessing functions, and the trainers that consume them.

**Data Flow from Natural Language to Code Entities**

```mermaid
graph TB
    subgraph "Dataset_Class_Hierarchy"
        ["Dataset"] --> ["SFTDataset"]
        ["Dataset"] --> ["RewardDataset"]
        ["Dataset"] --> ["PromptDataset"]
    end
    
    subgraph "Preprocessing_Logic"
        ["SFTDataset"] -. "calls" .-> ["sft_dataset.preprocess_data"]
        ["RewardDataset"] -. "calls" .-> ["reward_dataset.preprocess_data"]
        ["PromptDataset"] -. "calls" .-> ["prompts_dataset.preprocess_data"]
    end
    
    subgraph "Training_Consumption"
        ["SFTDataset"] --> ["SFTTrainer"]
        ["RewardDataset"] --> ["RewardModelTrainer"]
        ["RewardDataset"] --> ["DPOTrainer"]
        ["PromptDataset"] --> ["PPOTrainer"]
    end
```

**Sources**: [openrlhf/datasets/sft_dataset.py:33-53](), [openrlhf/datasets/reward_dataset.py:48-67](), [openrlhf/datasets/prompts_dataset.py:48-64]()

---

## Common Preprocessing Patterns

All dataset classes follow a similar preprocessing pattern with task-specific variations:

### Configuration Extraction

All dataset classes extract configuration from `strategy.args` during initialization:

- `input_key` / `prompt_key`: Key for input data (e.g., `"input"`, `"prompt"`) [openrlhf/datasets/sft_dataset.py:63-63](), [openrlhf/datasets/reward_dataset.py:76-76](), [openrlhf/datasets/prompts_dataset.py:71-71]().
- `output_key` / `chosen_key`: Key for output/response data (e.g., `"output"`, `"chosen"`) [openrlhf/datasets/sft_dataset.py:64-64](), [openrlhf/datasets/reward_dataset.py:77-77]().
- `apply_chat_template`: Boolean flag to enable chat template formatting [openrlhf/datasets/sft_dataset.py:65-65](), [openrlhf/datasets/reward_dataset.py:79-79](), [openrlhf/datasets/prompts_dataset.py:73-73]().
- `tokenizer_chat_template`: Optional custom chat template string to override default [openrlhf/datasets/sft_dataset.py:69-71](), [openrlhf/datasets/reward_dataset.py:83-85]().

**Sources**: [openrlhf/datasets/sft_dataset.py:63-73](), [openrlhf/datasets/reward_dataset.py:74-86](), [openrlhf/datasets/prompts_dataset.py:71-73]()

### Parallel Processing and Filtering

Datasets use HuggingFace's `.map()` with `num_proc` for parallel data processing [openrlhf/datasets/sft_dataset.py:74-78](), [openrlhf/datasets/reward_dataset.py:88-90](). They filter out samples where the prompt length exceeds `max_length - 2` to ensure room for response tokens [openrlhf/datasets/sft_dataset.py:154-154](), [openrlhf/datasets/reward_dataset.py:124-124]().

**Sources**: [openrlhf/datasets/sft_dataset.py:74-80](), [openrlhf/datasets/reward_dataset.py:88-93]()

---

## SFTDataset

`SFTDataset` is used for supervised fine-tuning and pretraining. It supports both single-turn and multi-turn conversations with precise loss masking.

### Multi-turn Conversation Handling

For multi-turn conversations (`multiturn=True`), the dataset iterates through messages with `role="assistant"` and calculates `response_ranges` (start and end token indices) to apply loss only on assistant responses [openrlhf/datasets/sft_dataset.py:92-133]().

**Preprocessing Pipeline for Multi-turn SFT**

```mermaid
graph TD
    subgraph "SFTDataset.process_data"
        A["Input: data (dict)"] --> B{"multiturn & output_key"}
        B -- "True" --> C["Append data[output_key] to data[input_key]"]
        B -- "False" --> D["Call preprocess_data (sft_dataset.py)"]
        C --> D
        D --> E{"pretrain_mode"}
        E -- "False" --> F["Tokenize prompt, calculate prompt_ids_len, filter if too long"]
        E -- "True" --> G["Set prompt_ids_len = 0"]
        F --> H["Return: prompt, response, prompt_ids_len, response_ranges"]
        G --> H
    end
```

**Sources**: [openrlhf/datasets/sft_dataset.py:87-164]()

### Loss Mask Generation

In standard mode, only response tokens (determined by `prompt_ids_len` or `response_ranges`) are masked [openrlhf/datasets/sft_dataset.py:207-214](). In `pretrain_mode`, the mask is set to 1 for all tokens [openrlhf/datasets/sft_dataset.py:204-205]().

**Sources**: [openrlhf/datasets/sft_dataset.py:202-214]()

### __getitem__ and Collation

The `__getitem__` method concatenates prompt and response, appends an `eos_token`, and returns `input_ids`, `attention_mask`, and `loss_mask` [openrlhf/datasets/sft_dataset.py:170-200](). The `collate_fn` uses `zero_pad_sequences` with `side="right"` [openrlhf/datasets/sft_dataset.py:216-226]().

**Sources**: [openrlhf/datasets/sft_dataset.py:170-226]()

---

## RewardDataset

`RewardDataset` handles preference pairs (chosen vs rejected) for reward model training and DPO.

### Preprocessing and Margin Loss

The `preprocess_data` function extracts the prompt, chosen response, rejected response, and an optional `margin` value (used for margin loss in reward modeling) [openrlhf/datasets/reward_dataset.py:9-45]().

**RewardDataset Preprocessing Flow**

```mermaid
graph TD
    A["Raw Data (dict)"] --> B["preprocess_data (reward_dataset.py)"]
    B --> C{"apply_chat_template enabled?"}
    C -- "Yes" --> D["Apply chat template to prompt, chosen, rejected"]
    C -- "No" --> E["Format prompt with input_template"]
    D --> F["Extract margin (if exists)"]
    E --> F
    F --> G["Return: prompt, chosen, rejected, margin"]
    G --> H["RewardDataset.process_data"]
    H --> I{"is_dpo enabled?"}
    I -- "Yes" --> J["Tokenize prompt, calculate prompt_ids_len, filter if too long"]
    I -- "No" --> K["Use margin as 'extra'"]
    J --> L["Return: prompt, chosen, reject, extra (prompt_ids_len or margin)"]
    K --> L
```

**Sources**: [openrlhf/datasets/reward_dataset.py:9-45](), [openrlhf/datasets/reward_dataset.py:102-132]()

### Conditional Padding Strategy

The `collate_fn` selects the padding side based on the training objective:
- **DPO Training**: `right` padding (standard for causal LM loss) [openrlhf/datasets/reward_dataset.py:192-193]().
- **Reward Model Training**: `left` padding (required to align the final token/EOS for reward scoring) [openrlhf/datasets/reward_dataset.py:194-195]().

**Sources**: [openrlhf/datasets/reward_dataset.py:179-200]()

---

## PromptDataset

`PromptDataset` is used primarily for PPO experience generation and supports Vision-Language Models (VLM).

### VLM and Image Handling

The dataset includes a utility `_str_to_content_list` to convert strings with `<image>` tags into structured content lists required by VLMs [openrlhf/datasets/prompts_dataset.py:7-23](). It also tracks an `image_key` to extract image data from the raw dataset [openrlhf/datasets/prompts_dataset.py:78-78]().

**Sources**: [openrlhf/datasets/prompts_dataset.py:7-23](), [openrlhf/datasets/prompts_dataset.py:78-78]()

### Minimal Preprocessing

It stores raw strings for prompts and labels. Unlike other datasets, its `collate_fn` returns plain lists of strings because tokenization is deferred to the vLLM engine or the PPO experience maker [openrlhf/datasets/prompts_dataset.py:98-109](). It also tracks `datasources` for logging and analysis [openrlhf/datasets/prompts_dataset.py:83-89]().

**Sources**: [openrlhf/datasets/prompts_dataset.py:83-109]()

---

## Tokenization and Padding Utilities

### zero_pad_sequences

A core utility used by all dataset `collate_fn` implementations to pad batches to the maximum sequence length. It supports both left and right padding [openrlhf/utils/utils.py:6-6]().

### Implementation Summary

| Class | Preprocessing Function | Tokenization Side | Padding Side |
|---|---|---|---|
| `SFTDataset` | `openrlhf.datasets.sft_dataset.preprocess_data` | Right | Right |
| `RewardDataset` | `openrlhf.datasets.reward_dataset.preprocess_data` | Left/Right | Left (RM) / Right (DPO) |
| `PromptDataset` | `openrlhf.datasets.prompts_dataset.preprocess_data` | N/A (List) | N/A |

**Sources**: [openrlhf/datasets/sft_dataset.py:9-30](), [openrlhf/datasets/reward_dataset.py:9-45](), [openrlhf/datasets/prompts_dataset.py:26-45]()

---

# Page: Chat Templates and Data Formatting

# Chat Templates and Data Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/python/agent_func.py](examples/python/agent_func.py)
- [examples/python/agent_func_openai_server_executor.py](examples/python/agent_func_openai_server_executor.py)
- [examples/python/vlm_multiturn_agent.py](examples/python/vlm_multiturn_agent.py)
- [openrlhf/datasets/utils.py](openrlhf/datasets/utils.py)
- [openrlhf/utils/vlm_utils.py](openrlhf/utils/vlm_utils.py)
- [tests/test_dataset_utils.py](tests/test_dataset_utils.py)

</details>



This page documents how OpenRLHF processes and formats input data for training, covering chat template application, input template formatting, message structure handling, and the preprocessing pipeline across different dataset types. It also details specific handling for multi-turn conversations and Vision-Language Model (VLM) image tags.

## Overview of Data Formatting Mechanisms

OpenRLHF supports two primary mechanisms for formatting input data:

1.  **Chat Templates** - Structured formatting using the HuggingFace tokenizer's `apply_chat_template` method, which converts role-based message lists into properly formatted prompts.
2.  **Input Templates** - Simple string-based formatting using Python's `.format()` method for plain text inputs.

These mechanisms are controlled by command-line arguments and can be configured independently per dataset. The choice between them depends on your data format and model requirements.

| Mechanism | Configuration Parameter | Use Case | Data Format Required |
| :--- | :--- | :--- | :--- |
| Chat Template | `--apply_chat_template` | Instruction-following models with conversational structure | List of `{"role": "...", "content": "..."}` dicts |
| Input Template | `--input_template` | Simple prompt formatting | Plain text strings |
| Neither | (default) | Raw text processing or pretrain mode | Plain text strings |

**Sources:** [openrlhf/datasets/sft_dataset.py:9-32](), [openrlhf/datasets/reward_dataset.py:9-45](), [openrlhf/datasets/prompts_dataset.py:26-45]()

## Chat Template Application

### Configuration and Initialization

Chat templates are enabled via the `--apply_chat_template` flag. When enabled, the dataset class retrieves the tokenizer's `apply_chat_template` method and optionally overrides the chat template string using the `--tokenizer_chat_template` argument.

**Diagram: Chat Template Initialization**

```mermaid
graph TB
    subgraph "Initialization Space"
        Args["--apply_chat_template flag<br/>--tokenizer_chat_template (optional)"]
        DatasetInit["SFTDataset.__init__ / RewardDataset.__init__ / PromptDataset.__init__"]
    end

    subgraph "Code Entity Space"
        Tokenizer["self.tokenizer"]
        ApplyMethod["self.apply_chat_template"]
        TemplateStr["self.tokenizer.chat_template"]
    end

    Args --> DatasetInit
    DatasetInit -->|"if apply_chat_template"| ApplyMethod
    ApplyMethod -.->|"references"| Tokenizer
    DatasetInit -->|"if tokenizer_chat_template"| TemplateStr
```

**Initialization Pattern Across Datasets**

All dataset classes follow this initialization pattern to bind the tokenizer's template method to the dataset instance:

```python
# Example from SFTDataset
self.apply_chat_template = getattr(self.strategy.args.data, "apply_chat_template", False)

if self.apply_chat_template:
    self.apply_chat_template = self.tokenizer.apply_chat_template
    tokenizer_chat_template = getattr(self.strategy.args.data, "tokenizer_chat_template", None)
    if tokenizer_chat_template:
        self.tokenizer.chat_template = tokenizer_chat_template
```

**Sources:** [openrlhf/datasets/sft_dataset.py:67-73](), [openrlhf/datasets/reward_dataset.py:79-85](), [openrlhf/datasets/prompts_dataset.py:73-76]()

### Message Structure and Role-Based Formatting

Chat templates expect data in a structured message format. Each message is a dictionary with `role` and `content` keys. If raw strings are provided when `apply_chat_template` is active, the framework automatically wraps them in standard "user" and "assistant" roles.

```python
# Standard message format handled by apply_chat_template
[
    {"role": "user", "content": "What is the capital of France?"},
    {"role": "assistant", "content": "The capital of France is Paris."}
]
```

**Sources:** [openrlhf/datasets/sft_dataset.py:17-19](), [openrlhf/datasets/prompts_dataset.py:29-30]()

### Prompt and Response Separation

The `apply_chat_template` method is called differently depending on whether you need just the prompt or the full conversation. OpenRLHF uses string slicing based on the length of the formatted prompt to isolate the response.

**Diagram: Prompt vs Response Extraction**

```mermaid
graph TB
    subgraph "Natural Language Space"
        InputMsgs["User/Assistant Message List"]
        PromptText["'User: Question\nAssistant:'"]
        FullText["'User: Question\nAssistant: Answer'"]
    end

    subgraph "Code Entity Space"
        Preprocess["preprocess_data()"]
        ApplyChat["tokenizer.apply_chat_template"]
        Slicing["[len(prompt) :]"]
    end

    InputMsgs --> Preprocess
    Preprocess -->|"add_generation_prompt=True"| ApplyChat
    ApplyChat --> PromptText
    Preprocess -->|"full sequence"| ApplyChat
    ApplyChat --> FullText
    FullText --> Slicing
    PromptText -.->|"determines offset"| Slicing
    Slicing --> FinalResponse["Extracted Response"]
```

**Pattern for SFT with Separate Input/Output Keys**

When data has separate input and output fields (e.g., `input_key` and `output_key`), the preprocessing creates distinct prompt and response components:

```python
# From SFTDataset.preprocess_data
if apply_chat_template:
    if output_key:
        prompt_message = data[input_key]  # User messages
        response_message = data[output_key]  # Assistant messages
        
        # Convert strings to message format if needed
        if isinstance(prompt_message, str) and isinstance(response_message, str):
            prompt_message = [{"role": "user", "content": prompt_message}]
            response_message = [{"role": "assistant", "content": response_message}]
        
        # Generate prompt with generation trigger
        prompt = apply_chat_template(prompt_message, tokenize=False, add_generation_prompt=True)
        # Generate full conversation and extract response
        response = apply_chat_template(prompt_message + response_message, tokenize=False)[len(prompt):]
```

**Sources:** [openrlhf/datasets/sft_dataset.py:12-25](), [openrlhf/datasets/reward_dataset.py:18-31]()

## Input Template Formatting

Input templates provide simple string-based formatting for plain text data. This is useful when your data doesn't require conversational structure:

```python
# Configuration
--input_template "Question: {}\nAnswer:"

# Processing in preprocess_data
if input_template:
    prompt = input_template.format(prompt)  # Python string formatting
```

Input templates are **never used** when `apply_chat_template` is enabled. They serve as a fallback for simpler formatting needs.

**Sources:** [openrlhf/datasets/sft_dataset.py:28-29](), [openrlhf/datasets/reward_dataset.py:35-36](), [openrlhf/datasets/prompts_dataset.py:40-41]()

## VLM Image Tag and Multimodal Handling

For Vision-Language Models (VLM), OpenRLHF includes specialized logic to handle `<image>` tags within text strings and manage multimodal tensors via `openrlhf/utils/vlm_utils.py`.

### Image Tag Conversion

The function `_str_to_content_list` converts plain text containing image placeholders into a structured content list compatible with VLM processors (e.g., Qwen2-VL or Qwen3.5).

```python
# Input: "<image>Find x."
# Output: [{"type": "image"}, {"type": "text", "text": "Find x."}]
```

This conversion is automatically applied in `PromptDataset.preprocess_data` when `apply_chat_template` is active. If the input is already a list of messages, the framework performs a deep copy using `copy.deepcopy` and iterates through each message to convert text contents to structured content lists.

**Sources:** [openrlhf/datasets/prompts_dataset.py:7-23](), [openrlhf/datasets/prompts_dataset.py:27-37]()

### Multimodal Tensor Processing

VLM training requires specialized processing to extract pixel values and grid information. The `process_prompt_with_images` function in `openrlhf/utils/vlm_utils.py` handles this by:
1. Loading images from various sources (URLs, base64, paths, or raw bytes) using `load_images` [openrlhf/utils/vlm_utils.py:30-65]().
2. Tokenizing the prompt using a VLM `processor` (AutoProcessor) [openrlhf/utils/vlm_utils.py:68-107]().
3. Extracting multimodal tensors like `pixel_values` or `image_grid_thw` while skipping sequence-length dependent fields like `input_ids` and `attention_mask` [openrlhf/utils/vlm_utils.py:109-117]().

**Sources:** [openrlhf/utils/vlm_utils.py:30-117]()

### Media Token Deduplication

vLLM expects a single placeholder per image and expands it internally. The `dedup_media_tokens` utility collapses consecutive image/video pad tokens to prevent double-expansion during inference by checking for tokens in `pad_token_ids`.

**Sources:** [openrlhf/utils/vlm_utils.py:120-130]()

### Multimodal Input Accumulation and Merging

For multi-turn VLM interactions (e.g., using `AgentInstance`), the framework provides utilities to manage tensors across steps:
- `accumulate_mm_inputs`: Incrementally merges new multimodal tensors into a running accumulator, handling key asymmetry by concatenating tensors along `dim=0` [openrlhf/utils/vlm_utils.py:133-151]().
- `merge_mm_train_inputs`: Batches per-sample multimodal tensor dictionaries into a single dictionary for training, moving tensors to the target `device` [openrlhf/utils/vlm_utils.py:154-170]().

**Sources:** [openrlhf/utils/vlm_utils.py:133-170]()

## Multi-turn Conversation Processing

Multi-turn conversation processing is supported in `SFTDataset` via the `--multiturn` flag. This mode handles full conversational trajectories where multiple assistant responses need distinct loss masks. It is also the primary mechanism used by the `MultiTurnAgentExecutor` during PPO experience generation.

### Multi-turn Data Flow

```mermaid
graph TD
    Input["Full Conversation Trajectory<br/>in data[input_key]"]
    Iterate["Iterate through messages"]
    FindAssistant{{"message['role'] == 'assistant'?"}}
    ComputePrompt["prompt = apply_chat_template(messages[:idx])"]
    ComputeResponse["response = apply_chat_template(messages[:idx+1])[len(prompt):]"]
    Tokenize["Tokenize to find start/end indices"]
    StoreRange["Store (start_idx, end_idx) in response_ranges"]
    
    Input --> Iterate
    Iterate --> FindAssistant
    FindAssistant -->|"Yes"| ComputePrompt
    ComputePrompt --> ComputeResponse
    ComputeResponse --> Tokenize
    Tokenize --> StoreRange
    StoreRange --> Iterate
```

### Response Range Calculation

For each assistant message in a multi-turn conversation, the code calculates token-level start and end positions to determine which parts of the sequence should contribute to the loss:

```python
# From SFTDataset.process_data for multiturn
for idx, message in enumerate(data[input_key]):
    if message["role"] == "assistant":
        # Get everything before this assistant message
        prompt = apply_chat_template(data[input_key][:idx], tokenize=False, add_generation_prompt=True)
        # Get everything including this assistant message
        response = apply_chat_template(data[input_key][:idx + 1], tokenize=False)[len(prompt):]
        
        # Tokenize to find exact positions
        start_idx = self.tokenizer(prompt, ...).int().sum().item()
        end_idx = start_idx + self.tokenizer(response, ...).int().sum().item() - 1
        
        response_ranges.append((start_idx, end_idx))  # Inclusive on both ends
```

In the `MultiTurnAgentExecutor`, `action_ranges` are tracked similarly during the interaction loop to identify the model's generated actions within the growing conversation history. The `AgentInstance` class, as seen in `examples/python/agent_func.py` and `examples/python/vlm_multiturn_agent.py`, defines the `reset` and `step` methods that manage the state and feedback for multi-turn interactions. The `AgentExecutor` in `examples/python/agent_func.py` inherits from `MultiTurnAgentExecutor` to orchestrate these multi-turn interactions.

**Sources:** [openrlhf/datasets/sft_dataset.py:90-136](), [examples/python/vlm_multiturn_agent.py:35-174](), [examples/python/agent_func.py:10-67](), [examples/python/agent_func.py:70-72]()

### OpenAI-Compatible Server Executor for Multi-Turn Agents

The `AgentExecutor` in `examples/python/agent_func_openai_server_executor.py` extends the multi-turn agent capabilities by wrapping vLLM as a local OpenAI-compatible HTTP server. This allows for collecting token-level traces (IDs, logprobs) for RL training.

**Diagram: OpenAI-Compatible Server Executor Flow**

```mermaid
graph TD
    AgentExecutorInit["AgentExecutor.__init__"]
    InitServer["_init_server(llm_engine, hf_tokenizer)"]
    StartServer["_start_server()"]
    FastAPIApp["FastAPI()"]
    Routes["/health, /v1/models, /tokenize, /v1/chat/completions"]
    Client["AsyncOpenAI Client"]

    AgentExecutorInit --> InitServer
    InitServer --> StartServer
    StartServer --> FastAPIApp
    FastAPIApp --> Routes
    InitServer --> Client

    subgraph "Request Processing for /v1/chat/completions"
        RequestIn["HTTP POST /v1/chat/completions"]
        ExtractParams["Extract messages, session_id, sampling_params"]
        ApplyChatTemplate["_apply_chat_template(tokenizer, messages)"]
        TokenizePrompt["hf_tokenizer.encode(prompt_text)"]
        DeltaTokenization["Session-aware delta tokenization<br/>(reuse buffer, append delta)"]
        VLLMGenerate["llm_engine.generate(prompt_token_ids, SamplingParams)"]
        ProcessOutput["Extract generated text, token_ids, logprobs"]
        UpdateSessionBuffer["_session_buffers[session_id] = prompt_token_ids + gen_ids"]
        FormatResponse["Format as OpenAI ChatCompletionResponse"]
        ResponseOut["HTTP Response"]
    end

    RequestIn --> ExtractParams
    ExtractParams --> ApplyChatTemplate
    ApplyChatTemplate --> TokenizePrompt
    TokenizePrompt --> DeltaTokenization
    DeltaTokenization --> VLLMGenerate
    VLLMGenerate --> ProcessOutput
    ProcessOutput --> UpdateSessionBuffer
    UpdateSessionBuffer --> FormatResponse
    FormatResponse --> ResponseOut
```

Key aspects of this executor:
- **Server Initialization**: The `_init_server` method sets up a FastAPI application and starts it in a separate thread, exposing OpenAI-compatible endpoints [examples/python/agent_func_openai_server_executor.py:61-78]().
- **Chat Template Application**: The `_apply_chat_template` helper function ensures messages are correctly formatted for the tokenizer, falling back to a simple string concatenation if `apply_chat_template` is not available [examples/python/agent_func_openai_server_executor.py:42-50]().
- **Delta Tokenization**: For multi-turn conversations, it uses `_session_buffers` to store the token IDs of previous turns. When a new message arrives, it only tokenizes the *delta* (new feedback) and appends it to the existing buffer, assuming prefix stability [examples/python/agent_func_openai_server_executor.py:119-129](). This avoids re-tokenizing the entire conversation history.
- **VLLM Integration**: It directly calls `self.llm_engine.generate` with the accumulated `prompt_token_ids` and `SamplingParams` to get the model's response [examples/python/agent_func_openai_server_executor.py:143]().
- **Logprob Tracing**: It captures token-level logprobs from the vLLM output and formats them into an OpenAI-compatible response, while also storing them for RL training [examples/python/agent_func_openai_server_executor.py:151-168]().

**Sources:** [examples/python/agent_func_openai_server_executor.py:16-168]()

## Preprocessing Pipeline Across Dataset Types

### SFTDataset Preprocessing

`SFTDataset` uses a `process_data` method mapped across the dataset to handle formatting and length validation.

```mermaid
graph TD
    Start["SFTDataset.process_data(data)"]
    CallPre["preprocess_data()"]
    CheckPretrain{{"pretrain_mode?"}}
    Tokenize["self.tokenizer(prompt)"]
    LenCheck{{"prompt_ids_len >= max_length - 2?"}}
    Discard["prompt = None"]
    Return["Return processed dict"]

    Start --> CallPre
    CallPre --> CheckPretrain
    CheckPretrain -->|"No"| Tokenize
    Tokenize --> LenCheck
    LenCheck -->|"Yes"| Discard
    LenCheck -->|"No"| Return
    Discard --> Return
```

**Sources:** [openrlhf/datasets/sft_dataset.py:89-167]()

### RewardDataset Preprocessing

For `RewardDataset`, the `extra` field is repurposed based on whether the training is for DPO or Reward Modeling:
- **DPO Mode:** Stores `prompt_ids_len` for prompt-response separation.
- **RM Mode:** Stores the `margin` value for the pairwise loss.

**Sources:** [openrlhf/datasets/reward_dataset.py:101-132]()

## EOS Token Handling

All datasets ensure proper EOS token placement to signal sequence completion. This is critical for preventing the model from generating infinite sequences.

```python
# Combine prompt and response
text = (prompt + response).rstrip("\n")

# Ensure EOS token is present
if not text.endswith(self.tokenizer.eos_token):
    text += " " + self.tokenizer.eos_token

# After tokenization, ensure EOS isn't truncated
input_ids[0][-1] = self.tokenizer.eos_token_id
attention_mask[0][-1] = True
```

This pattern:
1. Strips trailing newlines from concatenated text.
2. Appends the `eos_token` if not already present.
3. Forces the last token to be the `eos_token_id` even if truncation occurred at the limit.

**Sources:** [openrlhf/datasets/sft_dataset.py:178-199](), [openrlhf/datasets/reward_dataset.py:141-169]()

## Pretrain Mode in SFTDataset

Pretrain mode (`--pretrain_mode`) disables all formatting and treats data as raw text for continued pretraining.

```python
# From SFTDataset.process_data
prompt, response = preprocess_data(
    data,
    None if self.pretrain_mode else self.input_template,
    self.input_key,
    self.output_key,
    apply_chat_template=None if self.pretrain_mode else self.apply_chat_template,
)
```

In pretrain mode:
- No `input_template` or `apply_chat_template` is applied.
- `prompt_ids_len` is set to 0.
- The `response` field is ignored or empty.

**Sources:** [openrlhf/datasets/sft_dataset.py:137-144](), [openrlhf/datasets/sft_dataset.py:160]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/cli/__init__.py](openrlhf/cli/__init__.py)
- [openrlhf/cli/serve_rm.py](openrlhf/cli/serve_rm.py)
- [openrlhf/cli/train_rm.py](openrlhf/cli/train_rm.py)
- [openrlhf/cli/train_sft.py](openrlhf/cli/train_sft.py)

</details>



This page documents all command-line entry points for training, inference, and utility operations in OpenRLHF. For detailed parameter configurations and training workflows, see [Training Script Arguments and Configuration](#7.1). For LoRA-specific options, see [LoRA and Parameter-Efficient Fine-Tuning](#7.2). For checkpoint handling, see [Checkpoint Management and Model Saving](#7.3).

---

## Command Categories

OpenRLHF provides three categories of CLI commands, each with distinct execution patterns and purposes. Typical CLI commands map to specific trainer implementations and execution environments:

**CLI to Implementation Mapping**
```mermaid
graph TB
    subgraph "Training_Commands"
        RayBased["Ray-Based_Training<br/>train_ppo_ray.py"]
        DeepSpeedBased["DeepSpeed-Based_Training<br/>train_sft.py<br/>train_rm.py<br/>train_dpo.py"]
    end
    
    subgraph "Inference_and_Serving"
        ServeRM["serve_rm.py<br/>FastAPI_Reward_Service"]
    end
    
    subgraph "Utility_Commands"
        LoraCombiner["lora_combiner.py<br/>Merge_LoRA_adapters"]
    end
    
    RayBased -->|"ray job submit"| Execution1["Distributed_RL<br/>PPOTrainer"]
    DeepSpeedBased -->|"deepspeed --module"| Execution2["Single-objective<br/>SFT/RM/DPO_Trainer"]
    
    ServeRM -->|"python -m"| Output3["HTTP_API<br/>RewardModelProxy"]
    LoraCombiner -->|"python -m"| Output4["Merged_model<br/>PeftModel.merge_and_unload"]
```

**Sources:** [openrlhf/cli/train_sft.py:128-142](), [openrlhf/cli/train_rm.py:134-147]()

---

## Invocation Patterns

### Ray-Based Training (PPO/REINFORCE)

Ray-based training requires a Ray cluster and uses `ray job submit` for distributed orchestration. It manages multiple `RayActorGroup` instances for the different models involved in RL.

```bash
# Start Ray cluster
ray start --head --node-ip-address 0.0.0.0 --num-gpus 8

# Submit training job
ray job submit --address="http://127.0.0.1:8265" \
   --runtime-env-json='{"working_dir": "/openrlhf"}' \
   -- python3 -m openrlhf.cli.train_ppo_ray \
   --actor_num_nodes 1 \
   --actor_num_gpus_per_node 8 \
   --actor_model_name_or_path meta-llama/Meta-Llama-3-8B \
   ... # additional arguments
```

**Key characteristics:**
- Orchestrates multiple model groups: `PolicyModelActor`, `CriticModelActor`, `RewardModelActor`, and `ReferenceModelActor` using `RayActorGroup`.
- Integrates `vLLM` engines for high-throughput generation via `create_vllm_engines`.
- Supports complex colocation strategies like `colocate_all` or `colocate_actor_ref` to share GPU memory via `placement_group`.

**Sources:** No direct code citations from the provided snippets for `train_ppo_ray.py` were available.

---

### DeepSpeed-Based Training (SFT/RM/DPO)

DeepSpeed-based training uses the `deepspeed` launcher for tasks that typically involve one or two models (e.g., Actor and Reference).

```bash
deepspeed --module openrlhf.cli.train_sft \
   --model.model_name_or_path meta-llama/Meta-Llama-3-8B \
   --data.dataset Open-Orca/OpenOrca \
   --ds.zero_stage 2 \
   --train.max_epochs 1 \
   ... # additional arguments
```

**Applicable commands:**
- `openrlhf.cli.train_sft` - Initializes `Actor` and uses `SFTTrainer` [openrlhf/cli/train_sft.py:19-142]().
- `openrlhf.cli.train_rm` - Initializes regression model via `get_llm_for_sequence_regression` and uses `RewardModelTrainer` [openrlhf/cli/train_rm.py:20-147]().
- `openrlhf.cli.train_dpo` - Initializes `Actor` and `ref_model` and uses `DPOTrainer`.

**Key characteristics:**
- Relies on `strategy.setup_distributed()` for backend initialization [openrlhf/cli/train_sft.py:15-16]().
- Uses `DeepspeedStrategy` (via `get_strategy`) to manage ZeRO stages, optimizers, and gradient clipping [openrlhf/cli/train_sft.py:15-115]().
- Directly saves models via `strategy.save_model` after training [openrlhf/cli/train_sft.py:147]().

**Sources:** [openrlhf/cli/train_sft.py:1-150](), [openrlhf/cli/train_rm.py:1-160]()

---

## Command Reference Map

The following diagram maps CLI entry points to their internal components and data structures:

**CLI Architecture and Data Flow**
```mermaid
graph LR
    subgraph "CLI_Entry_Points"
        TrainPPO["train_ppo_ray.py"]
        TrainSFT["train_sft.py"]
        TrainRM["train_rm.py"]
        TrainDPO["train_dpo.py"]
    end
    
    subgraph "Internal_Logic"
        PPOT["PPOTrainer (Ray_Remote)"]
        SFTT["SFTTrainer"]
        RMT["RewardModelTrainer"]
        DPOT["DPOTrainer"]
    end
    
    subgraph "Data_Structures"
        SFTD["SFTDataset"]
        RWD["RewardDataset"]
    end
    
    subgraph "Inference_Engine"
        vLLM["vLLM_Engines"]
    end
    
    TrainPPO --> PPOT
    TrainSFT --> SFTT
    TrainRM --> RMT
    TrainDPO --> DPOT
    
    PPOT --> vLLM
    
    SFTT --> SFTD
    RMT --> RWD
    DPOT --> RWD
```

**Sources:** [openrlhf/cli/train_sft.py:56-64](), [openrlhf/cli/train_rm.py:55-61]()

---

## Common Argument Patterns

All training commands share several functional argument categories. For a comprehensive reference of all arguments, see [Training Script Arguments and Configuration](#7.1).

### Model and Checkpoint Arguments
Arguments for loading and saving models.
- `--model.model_name_or_path`: Path to pretrained model or HF model ID.
- `--ckpt.load_enable`: Resume training from a specific state [openrlhf/cli/train_sft.py:119]().
- `--ckpt.output_dir`: Output directory for final models and checkpoints [openrlhf/cli/train_sft.py:125]().
- `--ckpt.save_hf`: Save in HuggingFace format for easy deployment [openrlhf/cli/train_sft.py:140]().

### DeepSpeed and Optimization
Arguments for memory efficiency and speed.
- `--ds.zero_stage`: DeepSpeed ZeRO stage [openrlhf/cli/train_sft.py:178]().
- `--model.gradient_checkpointing_enable`: Enable to reduce VRAM usage during training [openrlhf/cli/train_sft.py:41]().
- `--ds.attn_implementation`: Select attention backend, e.g., `flash_attention_2` [openrlhf/cli/train_sft.py:22]().
- `--ds.packing_samples`: Enable sample packing to increase training throughput [openrlhf/cli/train_sft.py:31]().

### LoRA and PEFT
Arguments for Parameter-Efficient Fine-Tuning. For detailed configuration options and interactions with DeepSpeed, see [LoRA and Parameter-Efficient Fine-Tuning](#7.2).
- `--ds.lora.rank`: Rank of LoRA adapters [openrlhf/cli/train_sft.py:26]().
- `--ds.lora.target_modules`: Specific modules to apply LoRA adapters to [openrlhf/cli/train_sft.py:28]().
- `--ds.load_in_4bit`: Enable 4-bit quantization (QLoRA) [openrlhf/cli/train_sft.py:25]().

**Sources:** [openrlhf/cli/train_sft.py:22-178]()

---

## PPO-Specific Arguments

`train_ppo_ray.py` includes unique arguments for distributed RL coordination and multi-model resource management.

### Distributed Resource Allocation
- `--actor.num_nodes` / `--actor.num_gpus_per_node`: GPU resources for the policy model.
- `--vllm.num_engines` / `--vllm.tensor_parallel_size`: Resources for vLLM inference acceleration.
- `--train.colocate_all`: Flag to pack all RL models onto the same GPUs to maximize resource utilization.

### RL Algorithm Configuration
- `--algo.kl.init_coef`: Initial KL divergence penalty coefficient.
- `--algo.advantage.is_correction_enable`: Enable Importance Sampling correction for vLLM rollouts.

**Sources:** No direct code citations from the provided snippets for `train_ppo_ray.py` were available.

---

## Reward Model Serving

The `serve_rm.py` script provides a FastAPI-based proxy for reward modeling. It allows external components to query reward scores via HTTP.

**Serving Architecture**
```mermaid
graph LR
    subgraph "Reward_Service"
        RMProxy["RewardModelProxy"]
        FastAPI["FastAPI_Server"]
    end
    
    subgraph "Model_Components"
        Model["Reward_Model<br/>get_llm_for_sequence_regression"]
        Tok["Tokenizer"]
    end
    
    Client["HTTP_Client"] -->|"/get_reward"| FastAPI
    FastAPI --> RMProxy
    RMProxy --> Model
    RMProxy --> Tok
```

- **Entrypoint**: `python -m openrlhf.cli.serve_rm` [openrlhf/cli/serve_rm.py:74-137]().
- **Implementation**: Uses `RewardModelProxy` to wrap the sequence regression model [openrlhf/cli/serve_rm.py:16-30]().
- **Interface**: Exposes a `/get_reward` POST endpoint accepting queries and prompts [openrlhf/cli/serve_rm.py:128-136]().

**Sources:** [openrlhf/cli/serve_rm.py:1-137]()

---

## Checkpoint Management

OpenRLHF handles both DeepSpeed optimization states and standard HuggingFace weights through unified configuration options.

- **Loading**: Use `--ckpt.path` combined with `--ckpt.load_enable` to restore `consumed_samples` and resume training states [openrlhf/cli/train_sft.py:119-123]().
- **Saving**: Controlled by `--ckpt.save_steps` and rotation policies managed by the underlying strategy [openrlhf/cli/train_sft.py:147]().
- **Merging**: Use the `lora_combiner` utility to merge LoRA adapters back into base models for standard deployment.

For detailed documentation on checkpoint formats, policies, and the LoRA combiner utility, see [Checkpoint Management and Model Saving](#7.3).

**Sources:** [openrlhf/cli/train_sft.py:119-125](), [openrlhf/cli/train_sft.py:147]()

---

# Page: Training Script Arguments and Configuration

# Training Script Arguments and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/cli/train_dpo.py](openrlhf/cli/train_dpo.py)
- [openrlhf/cli/train_ppo_ray.py](openrlhf/cli/train_ppo_ray.py)
- [openrlhf/cli/train_rm.py](openrlhf/cli/train_rm.py)
- [openrlhf/cli/train_sft.py](openrlhf/cli/train_sft.py)
- [openrlhf/utils/config.py](openrlhf/utils/config.py)

</details>



This page provides a comprehensive reference for all command-line arguments used across OpenRLHF training scripts. Each training method (SFT, RM, DPO, PPO) is implemented as a separate CLI script with overlapping and method-specific extensions. This page documents all arguments organized by category: model configuration, data processing, training hyperparameters, checkpointing, distributed training, and logging.

## Training Script Overview

OpenRLHF provides several main training scripts, each implementing a different training paradigm. All scripts follow a common argument structure with shared base arguments and method-specific extensions.

```mermaid
graph TB
    subgraph "Training Scripts in openrlhf/cli/"
        SFT["train_sft.py<br/>Supervised Fine-Tuning"]
        RM["train_rm.py<br/>Reward Model Training"]
        DPO["train_dpo.py<br/>Direct Preference Optimization"]
        PPO["train_ppo_ray.py<br/>Distributed PPO Training"]
    end
    
    subgraph "Argument Categories"
        ModelArgs["Model Arguments<br/>--model.model_name_or_path<br/>--ds.lora.rank<br/>--ds.load_in_4bit"]
        DataArgs["Data Arguments<br/>--data.dataset<br/>--data.max_len<br/>--data.input_template"]
        TrainArgs["Training Arguments<br/>--train.learning_rate<br/>--train.max_epochs<br/>--train.batch_size"]
        DSArgs["DeepSpeed Arguments<br/>--ds.zero_stage<br/>--ds.param_dtype<br/>--model.gradient_checkpointing_enable"]
        CkptArgs["Checkpoint Arguments<br/>--ckpt.output_dir<br/>--ckpt.path<br/>--ckpt.save_steps"]
        LogArgs["Logging Arguments<br/>--logger.logging_steps"]
        RayArgs["Ray/vLLM Arguments<br/>--vllm.num_engines<br/>--actor.num_nodes<br/>--train.colocate_all"]
    end
    
    SFT --> ModelArgs
    RM --> DataArgs
    DPO --> TrainArgs
    PPO --> RayArgs
    PPO --> DSArgs
    PPO --> CkptArgs
```

Sources: [openrlhf/cli/train_sft.py:150-164](), [openrlhf/cli/train_rm.py:160-175](), [openrlhf/cli/train_dpo.py:173-186](), [openrlhf/cli/train_ppo_ray.py:1-32]()

## Argument Processing Flow

Arguments flow from command-line input through `argparse` to the `hierarchize` utility, which converts flat dot-notated strings (e.g., `--train.batch_size`) into nested `SimpleNamespace` objects [openrlhf/utils/config.py:12-26](). These are then used to configure the strategy, models, datasets, and trainer objects.

```mermaid
graph LR
    CLI["openrlhf.cli.train_ppo_ray"] --> Parser["argparse.ArgumentParser"]
    Parser --> Hier["hierarchize(args)<br/>openrlhf.utils.config.hierarchize"]
    Hier --> Strategy["get_strategy(args)<br/>openrlhf.utils.get_strategy"]
    Hier --> Actors["RayActorGroup<br/>PolicyModelActor, CriticModelActor"]
    Hier --> Trainer["PPOTrainer.remote(...)<br/>openrlhf.trainer.ppo_trainer"]
    
    Strategy --> TrainFn["train(args)"]
    Actors --> TrainFn
    Trainer --> TrainFn
```

Sources: [openrlhf/utils/config.py:12-26](), [openrlhf/cli/train_ppo_ray.py:35-36](), [openrlhf/cli/train_sft.py:15-18](), [openrlhf/cli/train_rm.py:15-18](), [openrlhf/cli/train_dpo.py:15-18]()

## Model Configuration Arguments

These arguments control model architecture, loading, and optimization techniques like LoRA and quantization. In the latest version, these are organized under namespaces like `model` and `ds`.

| Argument | Type | Default | Description | Used In Scripts |
|----------|------|---------|-------------|-----------------|
| `--model.model_name_or_path` | str | None | Path or HF model ID for the base model | All |
| `--ref.model_name_or_path` | str | None | Path for reference model | DPO, PPO |
| `--critic.model_name_or_path` | str | None | Path for critic model initialization | PPO |
| `--reward.model_name_or_path` | str | None | Path for reward model initialization | PPO |
| `--ds.attn_implementation` | str | "flash_attention_2" | Attention mechanism: eager, flash_attention_2 | All |
| `--ds.param_dtype` | str | "bf16" | Model data type: bf16 or fp16 | All |
| `--ds.load_in_4bit` | flag | False | Load model in 4-bit quantized format | All |
| `--ds.use_liger_kernel` | flag | False | Enable Liger Kernel optimizations | SFT, DPO |
| `--model.gradient_checkpointing_enable` | flag | False | Enable gradient checkpointing | All |
| `--model.gradient_checkpointing_reentrant` | flag | True | Use reentrant gradient checkpointing | All |
| `--model.loss_type` | str | "sigmoid" | Loss function type for reward model (e.g., sigmoid, log_exp) | RM |
| `--model.pretrain_mode_enable` | flag | False | Enable pretrain mode for SFT (loss on all tokens) | SFT |
| `--model.beta` | float | 0.1 | Beta parameter for DPO/RM loss | DPO |

Sources: [openrlhf/cli/train_sft.py:20-33](), [openrlhf/cli/train_rm.py:20-35](), [openrlhf/cli/train_dpo.py:20-33](), [openrlhf/cli/train_ppo_ray.py:69-82]()

### LoRA Configuration Arguments

OpenRLHF uses PEFT for LoRA integration. If `lora_rank` > 0, the `Actor` [openrlhf/cli/train_sft.py:20-33]() or `get_llm_for_sequence_regression` [openrlhf/cli/train_rm.py:20-35]() classes will wrap the base model with LoRA adapters.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--ds.lora.rank` | int | 0 | Rank of LoRA matrices (0 disables LoRA) |
| `--ds.lora.alpha` | int | 16 | Scaling parameter for LoRA |
| `--ds.lora.dropout` | float | 0 | Dropout for LoRA layers |
| `--ds.lora.target_modules` | str | "all-linear" | Target modules for LoRA adaptation |

Sources: [openrlhf/cli/train_sft.py:26-29](), [openrlhf/cli/train_rm.py:27-30](), [openrlhf/cli/train_dpo.py:26-29]()

## Data Processing Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--data.dataset` | str | None | Path to training dataset |
| `--data.dataset_probs` | str | "1.0" | Probabilities for blending multiple datasets |
| `--data.max_len` | int | 2048 | Maximum sequence length (prompt + response) |
| `--data.input_template` | str | "User: {}\nAssistant: " | Template for formatting raw prompts |
| `--data.disable_fast_tokenizer` | flag | False | Disable HuggingFace fast tokenizer |
| `--ds.packing_samples` | flag | False | Enable sample packing for efficiency |
| `--data.multiturn` | flag | False | Enable multi-turn conversation processing |
| `--data.max_samples` | int | 1e9 | Maximum number of samples to use from the dataset | All |
| `--data.dataset_split` | str | "train" | Dataset split to use (e.g., "train", "validation") | All |
| `--data.dataloader_num_workers` | int | 2 | Number of worker processes for data loading | All |
| `--data.max_images_per_prompt` | int | 0 | Maximum number of images per prompt (for VLM) | PPO |

Sources: [openrlhf/cli/train_sft.py:47-64](), [openrlhf/cli/train_rm.py:45-61](), [openrlhf/cli/train_dpo.py:68-85](), [openrlhf/cli/train_ppo_ray.py:81-82]()

## Distributed PPO (Ray) Arguments

These arguments are specific to `train_ppo_ray.py` and control the orchestration of remote model groups and vLLM engines.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--actor.num_nodes` | int | 1 | Number of Ray nodes for the Actor model |
| `--actor.num_gpus_per_node` | int | 8 | GPUs per node for the Actor model |
| `--vllm.num_engines` | int | None | Number of vLLM engines for experience generation |
| `--vllm.tensor_parallel_size` | int | 1 | Tensor parallel size for each vLLM engine |
| `--train.colocate_actor_ref` | flag | False | Place Actor and Reference model on the same GPUs |
| `--train.colocate_critic_reward` | flag | False | Place Critic and Reward model on the same GPUs |
| `--train.colocate_all` | flag | False | Colocate all models (Actor, Ref, Critic, RM, vLLM) |
| `--vllm.enable_sleep` | flag | False | Enable vLLM sleep mode to free GPU memory |
| `--vllm.gpu_memory_utilization` | float | 0.4 | Fraction of GPU memory for vLLM |
| `--vllm.enable_prefix_caching` | flag | False | Enable prefix caching in vLLM |
| `--vllm.enforce_eager` | flag | False | Enforce eager execution in vLLM |
| `--algo.advantage.is_correction_level` | str | "off" | Importance sampling correction level (off, rloo, reinforce, gae, grpo) | PPO |
| `--reward.remote_url` | str | None | URL for a remote reward model service | PPO |
| `--train.async_enable` | flag | False | Enable asynchronous PPO training | PPO |
| `--rollout.max_new_tokens` | int | 512 | Maximum new tokens to generate during rollout | PPO |
| `--rollout.temperature` | float | 1.0 | Sampling temperature for generation | PPO |
| `--rollout.top_p` | float | 1.0 | Top-p sampling parameter for generation | PPO |
| `--agent_func_path` | str | None | Path to custom agent function for vLLM | PPO |

Sources: [openrlhf/cli/train_ppo_ray.py:1-32]()

## Training Hyperparameters

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--train.learning_rate` | float | 5e-7 | Initial learning rate for Actor/Trainer |
| `--train.batch_size` | int | 128 | Global training batch size |
| `--train.micro_batch_size` | int | 8 | Micro batch size per GPU |
| `--train.max_epochs` | int | 1 | Number of training epochs |
| `--lr_scheduler` | str | "cosine" | Learning rate scheduler type |
| `--lr_warmup_ratio` | float | 0.03 | Ratio of warmup steps to total steps | All |
| `--min_lr_ratio` | float | 0.1 | Minimum learning rate ratio for cosine scheduler | All |
| `--max_norm` | float | 1.0 | Gradient clipping norm | All |
| `--optim` | str | "adamw" | Optimizer type (e.g., adamw, muon) | All |
| `--adam.adam_beta1` | float | 0.9 | AdamW beta1 parameter | All |
| `--adam.adam_beta2` | float | 0.95 | AdamW beta2 parameter | All |
| `--adam.adam_eps` | float | 1e-8 | AdamW epsilon parameter | All |
| `--adam.weight_decay` | float | 0.01 | AdamW weight decay | All |
| `--muon.muon_lr` | float | 1.0 | Muon learning rate | All |
| `--muon.muon_momentum` | float | 0.9 | Muon momentum | All |
| `--muon.muon_beta` | float | 0.9 | Muon beta parameter | All |
| `--muon.muon_gamma` | float | 0.99 | Muon gamma parameter | All |
| `--muon.muon_epsilon` | float | 1e-8 | Muon epsilon parameter | All |
| `--muon.muon_init_lr` | float | 0.1 | Muon initial learning rate | All |
| `--muon.muon_warmup_steps` | int | 1000 | Muon warmup steps | All |
| `--muon.muon_decay_steps` | int | 2000 | Muon decay steps | All |
| `--muon.muon_decay_rate` | float | 0.9 | Muon decay rate | All |
| `--train.seed` | int | 42 | Random seed for reproducibility | All |
| `--train.full_determinism_enable` | flag | False | Enable reproducible behavior during distributed training | All |
| `--local_rank` | int | -1 | Local rank for DeepSpeed distributed training | All |

Sources: [openrlhf/cli/train_sft.py:102-114](), [openrlhf/cli/train_rm.py:101-119](), [openrlhf/cli/train_dpo.py:124-136](), [openrlhf/cli/train_sft.py:170-176](), [openrlhf/cli/train_rm.py:180-186](), [openrlhf/cli/train_dpo.py:181-187]()

## DeepSpeed and ZeRO Configuration

OpenRLHF abstracts DeepSpeed settings through the `Strategy` class (initialized via `get_strategy`), which consumes these arguments to build the `ds_config` [openrlhf/cli/train_sft.py:15-30]().

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--ds.zero_stage` | int | 2 | ZeRO optimization stage (2 or 3) |
| `--ds.adam_offload` | flag | False | Offload optimizer states to CPU |
| `--ds.zpg` | int | 1 | ZeRO++ max partition size |
| `--ds.tensor_parallel_size` | int | 1 | DeepSpeed tensor parallelism degree |
| `--ds.ring_attn_size` | int | 1 | Size of Ring Attention group |
| `--ds.deepcompile` | flag | False | Enable DeepSpeed DeepCompile optimization | All |
| `--ds.value_head_prefix` | str | "value_head" | Prefix for value head in reward model | RM |

Sources: [openrlhf/cli/train_sft.py:178-181](), [openrlhf/cli/train_rm.py:186-186](), [openrlhf/cli/train_dpo.py:187-188]()

## Checkpoint and Logging

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--ckpt.output_dir` | str | "./ckpt" | Output directory for final models |
| `--ckpt.save_steps` | int | -1 | Frequency of saving intermediate checkpoints |
| `--ckpt.load_enable` | flag | False | Resume training from a checkpoint |
| `--logger.logging_steps` | int | 1 | Frequency of metric logging |
| `--ds.use_universal_ckpt` | flag | False | Enable DeepSpeed universal checkpoint loading |
| `--ckpt.save_hf` | flag | False | Save HuggingFace format checkpoint |
| `--ckpt.disable_ds` | flag | False | Disable DeepSpeed checkpoint saving | All |
| `--ckpt.path` | str | "./ckpt/checkpoints_sft" | Path to load checkpoint from | All |
| `--ckpt.max_num` | int | 3 | Maximum number of checkpoints to keep | All |
| `--ckpt.max_mem` | int | 1e8 | Maximum memory (bytes) for checkpoints | All |
| `--eval.steps` | int | -1 | Frequency of evaluation steps | All |
| `--eval.dataset` | str | None | Path to evaluation dataset | All |
| `--eval.split` | str | "test" | Dataset split for evaluation | All |

Sources: [openrlhf/cli/train_sft.py:153-163](), [openrlhf/cli/train_rm.py:164-174](), [openrlhf/cli/train_dpo.py:176-185]()

## Argument Validation Logic

The CLI entrypoints perform sanity checks before initializing Ray or DeepSpeed. In PPO, this includes validating node and GPU counts when colocation is requested.

```mermaid
graph TD
    subgraph "Validation in train_ppo_ray.py"
        Start["Start train(args)"] --> ColocateActorRef{"args.train.colocate_actor_ref or args.train.colocate_all?"}
        ColocateActorRef -->|Yes| ActorRefNodeCheck["Assert actor.num_nodes == ref.num_nodes<br/>AND actor.num_gpus_per_node == ref.num_gpus_per_node"]
        ActorRefNodeCheck --> PG_ActorRef["Create placement_group(bundles, strategy='PACK')"]
        
        PG_ActorRef --> VLLMCheck{"args.vllm.num_engines > 0?"}
        VLLMCheck -->|Yes| ColocateAllVLLM{"args.train.colocate_all and not args.train.async_enable?"}
        ColocateAllVLLM -->|Yes| VLLMColocationCheck["Assert actor_gpus == vllm_engines * vllm_tensor_parallel_size"]
        
        VLLMColocationCheck --> ColocateCriticReward{"args.critic.model_name_or_path and args.train.colocate_critic_reward?"}
        ColocateCriticReward -->|Yes| CriticRewardNodeCheck["Assert critic.num_nodes == reward.num_nodes<br/>AND critic.num_gpus_per_node == reward.num_gpus_per_node"]
        CriticRewardNodeCheck --> PG_CriticReward["Create placement_group(bundles, strategy='PACK')"]
        
        PG_CriticReward --> InitActors["Initialize RayActorGroups<br/>(PolicyModelActor, CriticModelActor, etc.)"]
    end
```

Sources: [openrlhf/cli/train_ppo_ray.py:39-50](), [openrlhf/cli/train_ppo_ray.py:55-64](), [openrlhf/cli/train_ppo_ray.py:109-118]()

## Usage Example: Distributed PPO

```bash
python -m openrlhf.cli.train_ppo_ray \
    --actor.model_name_or_path meta-llama/Llama-3-8b-instruct \
    --reward.model_name_or_path OpenRLHF/Llama-3-8b-rm-70b-data \
    --actor.num_nodes 1 \
    --actor.num_gpus_per_node 4 \
    --vllm.num_engines 1 \
    --vllm.tensor_parallel_size 2 \
    --train.colocate_all \
    --vllm.enable_sleep \
    --ds.zero_stage 3 \
    --train.learning_rate 5e-7 \
    --train.batch_size 128 \
    --train.micro_batch_size 2 \
    --ckpt.output_dir ./llama3-ppo
```

Sources: [openrlhf/cli/train_ppo_ray.py:1-32]()

---

# Page: LoRA and Parameter-Efficient Fine-Tuning

# LoRA and Parameter-Efficient Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/scripts/train_dpo_llama.sh](examples/scripts/train_dpo_llama.sh)
- [examples/scripts/train_sft_mixtral_lora.sh](examples/scripts/train_sft_mixtral_lora.sh)
- [openrlhf/cli/lora_combiner.py](openrlhf/cli/lora_combiner.py)
- [openrlhf/models/actor.py](openrlhf/models/actor.py)
- [openrlhf/models/model.py](openrlhf/models/model.py)
- [openrlhf/models/utils.py](openrlhf/models/utils.py)
- [tests/test_kl_estimator_gradient.py](tests/test_kl_estimator_gradient.py)

</details>



## Overview

This document explains Low-Rank Adaptation (LoRA) and 4-bit quantization support in OpenRLHF, enabling parameter-efficient fine-tuning (PEFT) of large language models with reduced memory footprint. LoRA allows training only a small fraction of model parameters while maintaining performance, making it practical to fine-tune models that would otherwise require prohibitive GPU memory.

OpenRLHF integrates with the Hugging Face `peft` library to provide native LoRA support across all training scripts, including Supervised Fine-Tuning (SFT), Reward Modeling (RM), Direct Preference Optimization (DPO), and Proximal Policy Optimization (PPO).

Sources: [openrlhf/models/actor.py:54-94](), [openrlhf/models/model.py:21-40]()

---

## Enabling LoRA Fine-Tuning

LoRA is disabled by default (`lora_rank=0`) and can be enabled for any training method by setting the rank parameter to a positive integer via the CLI.

### LoRA Initialization Flow

The following diagram illustrates how CLI arguments propagate through the model initialization classes to configure a PEFT-enabled model.

```mermaid
graph TB
    subgraph "CLI_Entrypoint"
        CLI["openrlhf.cli.train_sft"]
    end

    subgraph "Model_Initialization"
        Actor["Actor.__init__<br/>(openrlhf/models/actor.py)"]
        GetLLMForSeqReg["get_llm_for_sequence_regression<br/>(openrlhf/models/model.py)"]
        BaseModel["AutoModelForCausalLM.from_pretrained"]
        LoRACheck{"lora_rank > 0?"}
        EnableGrad["model.enable_input_require_grads()"]
        LoRAConfig["LoraConfig:<br/>r=lora_rank<br/>lora_alpha=lora_alpha<br/>target_modules=target_modules"]
        GetPEFT["peft.get_peft_model(model, lora_config)"]
    end

    CLI -->|"lora_rank, lora_alpha,<br/>target_modules"| Actor
    CLI -->|"lora_rank, lora_alpha,<br/>target_modules"| GetLLMForSeqReg
    Actor --> BaseModel
    GetLLMForSeqReg --> BaseModel
    BaseModel --> LoRACheck
    LoRACheck -->|"Yes"| EnableGrad
    EnableGrad --> LoRAConfig
    LoRAConfig --> GetPEFT
    GetPEFT --> FinalModel["LoRA-wrapped Model"]
    LoRACheck -->|"No"| FinalModel
```

Sources: [openrlhf/models/actor.py:76-94](), [openrlhf/models/actor.py:149-157](), [openrlhf/models/model.py:21-40](), [openrlhf/models/model.py:129-138]()

### LoRA Parameters

LoRA parameters are passed through the configuration namespaces in CLI arguments and handled by the `Actor` or `get_llm_for_sequence_regression` functions.

| Parameter | CLI Flag | Default | Description |
|-----------|------|---------|-------------|
| `lora_rank` | `--ds.lora.rank` | 0 | Rank of LoRA adaptation matrices. Set > 0 to enable LoRA. |
| `lora_alpha` | `--ds.lora.alpha` | 16 | LoRA scaling factor. Controls the magnitude of updates. |
| `lora_dropout` | `--ds.lora.dropout` | 0 | Dropout probability for LoRA layers. |
| `target_modules` | `--ds.lora.target_modules` | None | List of target modules (e.g., `q_proj`, `v_proj`). |

Sources: [openrlhf/models/actor.py:76-94](), [openrlhf/models/model.py:21-40](), [openrlhf/models/model.py:131-137](), [examples/scripts/train_sft_mixtral_lora.sh:23-24]()

---

## 4-bit Quantization with QLoRA

OpenRLHF supports 4-bit quantization using the `bitsandbytes` library, often referred to as QLoRA when combined with LoRA. This dramatically reduces VRAM usage by loading the base model weights in a compressed 4-bit format.

### 4-bit Quantization Architecture

The framework manages the transition from compressed storage to high-precision computation by configuring `BitsAndBytesConfig` and performing targeted dtype casting.

```mermaid
graph TB
    subgraph "Quantization_Logic"
        ActorInit["Actor.__init__<br/>(openrlhf/models/actor.py)"]
        GetLLMForSeqReg["get_llm_for_sequence_regression<br/>(openrlhf/models/model.py)"]
        ParamCheck{"param_dtype == 'bf16'?"}
        BnBConfig["BitsAndBytesConfig:<br/>load_in_4bit=True<br/>bnb_4bit_quant_type='nf4'<br/>bnb_4bit_use_double_quant=True<br/>bnb_4bit_compute_dtype=torch.bfloat16"]
        LoadModel["AutoModelForCausalLM.from_pretrained<br/>quantization_config=nf4_config"]
    end

    subgraph "Precision_Management"
        DtypeLogic["Special casting for stability:<br/>LoraLayer -> bf16<br/>norm -> fp32<br/>embed/head -> bf16"]
    end
    
    ActorInit -->|"load_in_4bit=True"| ParamCheck
    GetLLMForSeqReg -->|"load_in_4bit=True"| ParamCheck
    ParamCheck -->|"Yes"| BnBConfig
    BnBConfig --> LoadModel
    LoadModel --> DtypeLogic
```

Sources: [openrlhf/models/actor.py:115-122](), [openrlhf/models/model.py:96-103]()

### Implementation Details

When `load_in_4bit` is enabled, the framework uses `NF4` (NormalFloat4) quantization with double quantization. To maintain numerical stability, specific layers are cast to higher precision after the model is loaded:

1.  **LoRA Layers:** Cast to `torch.bfloat16` to match the computation dtype [openrlhf/models/model.py:141-143]().
2.  **Normalization Layers:** Cast to `torch.float32` to prevent overflow/underflow during layer normalization [openrlhf/models/model.py:144-145]().
3.  **Embeddings/Heads:** Cast to `torch.bfloat16` to ensure stable token generation and loss calculation [openrlhf/models/model.py:146-149]().

**Key Constraint:** 4-bit quantization in OpenRLHF currently only supports `bf16` as the compute dtype [openrlhf/models/actor.py:116](), [openrlhf/models/model.py:97]().

Sources: [openrlhf/models/actor.py:115-125](), [openrlhf/models/model.py:96-105](), [openrlhf/models/model.py:140-149]()

---

## Interaction with DeepSpeed

LoRA and quantization must interact correctly with DeepSpeed ZeRO optimization, especially ZeRO-3 which partitions model parameters across GPUs.

### ZeRO-3 Leaf Modules

In complex architectures like MoE (Mixture of Experts) or hybrid models (e.g., Qwen), DeepSpeed ZeRO-3 prefetching can break due to dynamic routing or heterogeneous child submodules. OpenRLHF uses `set_z3_leaf_modules` to mark specific modules as "leaves," forcing whole-module allgather instead of per-submodule prefetch.

```mermaid
graph LR
    subgraph "set_z3_leaf_modules"
        Utils["openrlhf/models/utils.py:set_z3_leaf_modules"]
        Iter["Iterate model.modules()"]
        MoECheck{"Is SparseMoeBlock?"}
        HybridCheck{"Inconsistent children<br/>for same class?"}
        MarkLeaf["deepspeed.utils.set_z3_leaf_modules"]
    end

    Utils --> Iter
    Iter --> MoECheck
    MoECheck -->|"Yes"| MarkLeaf
    MoECheck -->|"No"| HybridCheck
    HybridCheck -->|"Yes"| MarkLeaf
```

Sources: [openrlhf/models/utils.py:10-61](), [openrlhf/models/actor.py:104-106](), [openrlhf/models/model.py:156]()

### Model Partitioning and Precision

When ZeRO-3 is enabled, OpenRLHF uses `HfDeepSpeedConfig` to ensure the model is partitioned correctly during the `from_pretrained` call [openrlhf/models/actor.py:104-106](), [openrlhf/models/model.py:86-87](). For reward models and critics, the value head is initialized and managed appropriately across the distributed environment [openrlhf/models/model.py:164-166]().

### Patching ZeRO-3 Weight Mapping
To fix weight mapping issues during ZeRO-3 model loading, OpenRLHF implements a `_patch_zero3_weight_mapping` function that overrides the default Hugging Face DeepSpeed integration to correctly handle renamed keys and metadata [openrlhf/models/actor.py:16-51](). This patch is applied within the `Actor` class constructor if ZeRO-3 is configured [openrlhf/models/actor.py:104-105]().

Sources: [openrlhf/models/actor.py:16-51](), [openrlhf/models/actor.py:104-106](), [openrlhf/models/model.py:86-87](), [openrlhf/models/model.py:156-166]()

---

## LoRA Combiner Utility

After training with LoRA, the weights are stored as small adapter checkpoints. To use the model for inference or further training without PEFT overhead, the `lora_combiner` utility merges the LoRA weights back into the base model.

The utility (invoked via `openrlhf.cli.lora_combiner`) performs the following:
1.  Loads the base model (either `AutoModelForCausalLM` or `AutoModelForSequenceClassification`) in the specified `param_dtype` [openrlhf/cli/lora_combiner.py:10-14]().
2.  Loads the LoRA adapter from the checkpoint path using `PeftModel.from_pretrained` [openrlhf/cli/lora_combiner.py:17-23]().
3.  Executes `lora_model.merge_and_unload()` to fuse weights into the primary layers [openrlhf/cli/lora_combiner.py:25-26]().
4.  Saves the resulting full model and tokenizer [openrlhf/cli/lora_combiner.py:28-30]().

Sources: [openrlhf/cli/lora_combiner.py:10-31]()

---

## Example: Mixtral LoRA Training

A typical LoRA training configuration (e.g., for Mixtral 8x7B) involves setting the rank, alpha, and enabling gradient checkpointing to fit the model within memory constraints.

```bash
# Typical command structure for LoRA fine-tuning
python3 -m openrlhf.cli.train_sft \
    --model.model_name_or_path mistralai/Mixtral-8x7B-v0.1 \
    --ds.lora.rank 64 \
    --ds.lora.alpha 64 \
    --ds.zero_stage 3 \
    --ds.param_dtype bf16 \
    --model.gradient_checkpointing_enable \
    --ds.attn_implementation flash_attention_2
```

Sources: [examples/scripts/train_sft_mixtral_lora.sh:3-27]()

---

# Page: Checkpoint Management and Model Saving

# Checkpoint Management and Model Saving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/scripts/ckpt_ds_zero_to_universal.sh](examples/scripts/ckpt_ds_zero_to_universal.sh)
- [openrlhf/utils/deepspeed/deepspeed.py](openrlhf/utils/deepspeed/deepspeed.py)
- [openrlhf/utils/deepspeed/deepspeed_utils.py](openrlhf/utils/deepspeed/deepspeed_utils.py)
- [tests/test_deepspeed_save_model.py](tests/test_deepspeed_save_model.py)

</details>



This page documents the checkpoint management and model saving systems in OpenRLHF, covering DeepSpeed checkpoint handling (`--ckpt.load_enable`, `--ckpt.save_steps`), HuggingFace model export, training resumption, checkpoint rotation policies, universal checkpoint conversion, and the LoRA combiner utility.

---

## Overview

OpenRLHF supports two distinct checkpoint formats to balance training resumption needs with deployment requirements:

1.  **DeepSpeed Checkpoints**: Complete training state including sharded model weights, optimizer states (e.g., Adam moments), scheduler states, and training progress metadata (`client_state` with `consumed_samples`). Managed by `DeepspeedStrategy` for resuming interrupted runs [openrlhf/utils/deepspeed/deepspeed.py:461-520]().
2.  **HuggingFace Checkpoints**: Consolidated model weights, configuration files, and tokenizers compatible with the `transformers` library, used for evaluation and inference [openrlhf/utils/deepspeed/deepspeed.py:349-407]().

Both formats are coordinated through the `DeepspeedStrategy` class [openrlhf/utils/deepspeed/deepspeed.py:37-80]().

---

## Checkpoint Types and Contents

### Checkpoint Comparison

| Checkpoint Type | Purpose | Contains | Load Method / Entrypoint |
| :--- | :--- | :--- | :--- |
| **DeepSpeed** | Training resumption | Sharded weights + optimizer states + scheduler + metadata | `DeepspeedStrategy.load_ckpt()` [openrlhf/utils/deepspeed/deepspeed.py:499-520]() |
| **HuggingFace** | Deployment / inference | Consolidated weights + `config.json` + tokenizer + PEFT adapters | `DeepspeedStrategy.save_model()` [openrlhf/utils/deepspeed/deepspeed.py:349-407]() |

### System Entity Mapping

The following diagram maps high-level checkpoint concepts to their corresponding code entities in `DeepspeedStrategy` and DeepSpeed runtime.

**Checkpoint Data Flow Diagram**
```mermaid
graph TB
    subgraph "DeepSpeed_Engine_State"
        DS_Model["Model Weights<br/>(DeepspeedStrategy.model)"]
        DS_Optim["Optimizer States<br/>(DeepspeedStrategy.optimizer)"]
        DS_Sched["LR Scheduler<br/>(DeepspeedStrategy.lr_scheduler)"]
        DS_Meta["Client Metadata<br/>(consumed_samples)"]
    end
    
    subgraph "HuggingFace_Format"
        HF_Model["Consolidated Weights<br/>(_consolidated_16bit_state_dict)"]
        HF_Config["Model Config<br/>(config.to_json_file)"]
        HF_PEFT["PEFT Adapters<br/>(get_peft_model_state_dict)"]
    end
    
    subgraph "Storage_Operations"
        DS_Dir["DeepSpeed Checkpoint Dir<br/>(DeepspeedStrategy.save_ckpt)"]
        HF_Dir["HuggingFace Output Dir<br/>(DeepspeedStrategy.save_model)"]
    end
    
    DS_Model --> DS_Dir
    DS_Optim --> DS_Dir
    DS_Sched --> DS_Dir
    DS_Meta --> DS_Dir
    
    HF_Model --> HF_Dir
    HF_Config --> HF_Dir
    HF_PEFT --> HF_Dir
    
    Resume["--ckpt.load_enable"] --> DS_Dir
    Deploy["Inference / Evaluation"] --> HF_Dir
```

**Sources:** [openrlhf/utils/deepspeed/deepspeed.py:349-520]()

---

## Command-Line Arguments

Checkpoint configuration parameters are defined via CLI arguments and handled through strategy configurations [openrlhf/utils/deepspeed/deepspeed.py:56-74]():

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--save_path` | str | `"./ckpt"` | Directory for final HuggingFace model save. |
| `--ckpt_path` | str | - | Path for DeepSpeed training checkpoints. |
| `--ckpt.load_enable` | flag | `False` | Enable loading from `ckpt_path` on startup. |
| `--ckpt.save_steps` | int | `-1` | Frequency (in steps) of DeepSpeed checkpoint saves. |
| `--ckpt.save_hf_ckpt` | flag | `False` | Save HF-format checkpoints during training steps. |
| `--ckpt.max_ckpt_num` | int | `3` | Maximum number of rotating DeepSpeed checkpoints to keep. |
| `--ckpt.max_ckpt_mem` | int | `1e8` | Maximum total storage size for checkpoints. |
| `--ds.use_universal_ckpt` | flag | `False` | Enable DeepSpeed universal checkpoint format (`load_universal`) [openrlhf/utils/deepspeed/deepspeed_utils.py:60](). |

**Sources:** [openrlhf/utils/deepspeed/deepspeed.py:56-74](), [openrlhf/utils/deepspeed/deepspeed_utils.py:59-61]()

---

## DeepSpeed Checkpoint Management

### Save Logic and Rotation

The `save_ckpt()` method inside `DeepspeedStrategy` coordinates saving sharded checkpoints across the distributed cluster and enforcing retention rotation policies [openrlhf/utils/deepspeed/deepspeed.py:461-497]().

**Checkpoint Saving and Rotation Workflow**
```mermaid
graph TD
    A["Trainer Training Loop"] --> B{"Step % save_steps == 0?"}
    B -->|Yes| C["DeepspeedStrategy.save_ckpt()"]
    C --> D{"dist.get_rank() == 0?"}
    D -->|Yes| E["Scan save_dir & Sort by MTime"]
    E --> F["Enforce max_ckpt_num & max_ckpt_mem"]
    F --> G["Remove Old Checkpoint Dirs"]
    G --> H["torch_dist_barrier_and_cuda_sync()"]
    D -->|No| H
    H --> I["DeepSpeedEngine.save_checkpoint()"]
    I --> J["gc.collect() & Synchronize"]
```

**Sources:** [openrlhf/utils/deepspeed/deepspeed.py:461-497]()

### Loading and Resumption

When `--ckpt.load_enable` is specified, `load_ckpt()` restores the training state [openrlhf/utils/deepspeed/deepspeed.py:499-520]().

*   **State Restoration**: `DeepSpeedEngine.load_checkpoint()` reloads model parameters, optimizer states, and lr scheduler state from `ckpt_path` [openrlhf/utils/deepspeed/deepspeed.py:507-512]().
*   **Client State**: Consumed samples count and metadata are extracted from `client_state` to seamlessly resume data iterators [openrlhf/utils/deepspeed/deepspeed.py:515-520]().

**Sources:** [openrlhf/utils/deepspeed/deepspeed.py:499-520]()

---

## HuggingFace Model Saving

The `save_model()` method in `DeepspeedStrategy` handles parameter consolidation and export to HuggingFace format [openrlhf/utils/deepspeed/deepspeed.py:349-407]().

*   **ZeRO Stage 1/2**: Uses strategy state dict extraction or `clone_tensors_for_torch_save` [openrlhf/utils/deepspeed/deepspeed.py:356-357]().
*   **ZeRO Stage 3 / Tensor Parallelism**: Calls `_consolidated_16bit_state_dict()` to gather sharded weights across the distributed process mesh [openrlhf/utils/deepspeed/deepspeed.py:359-360]().

### LoRA and PEFT Handling

For Parameter-Efficient Fine-Tuning using PEFT, adapter weights are saved separately to maintain compatibility with `peft` [openrlhf/utils/deepspeed/deepspeed.py:381-388]().

1.  **Config Export**: Calls `model.save_pretrained(path)` to save adapter configurations (`adapter_config.json`) [openrlhf/utils/deepspeed/deepspeed.py:381]().
2.  **State Extraction**: Extracts adapter weights via `get_peft_model_state_dict(model)` [openrlhf/utils/deepspeed/deepspeed.py:384]().
3.  **Tied Embedding Handling**: Special handling ensures tied word embeddings (e.g., `lm_head.weight` sharing storage with token embeddings under ZeRO-3 with PEFT prefixes like `base_model.model.`) do not trigger strict key mismatch assertions [tests/test_deepspeed_save_model.py:1-128]().

**Sources:** [openrlhf/utils/deepspeed/deepspeed.py:349-407](), [tests/test_deepspeed_save_model.py:1-157]()

---

## Advanced Checkpoint Utilities

### Universal Checkpoint Conversion

OpenRLHF supports converting DeepSpeed ZeRO checkpoints to universal checkpoints using utility scripts [examples/scripts/ckpt_ds_zero_to_universal.sh:1-59]().

*   **Script Utility**: `examples/scripts/ckpt_ds_zero_to_universal.sh` automates tag scanning (`latest` -> `latest_universal`) and invokes `deepspeed.checkpoint.ds_to_universal` [examples/scripts/ckpt_ds_zero_to_universal.sh:17-37]().
*   **PPO Layout Support**: Automatically detects `_actor` and `_critic` subdirectories for PPO training runs [examples/scripts/ckpt_ds_zero_to_universal.sh:43-54]().

### LoRA Combiner Utility

The `lora_combiner` CLI entrypoint merges LoRA adapters into base models for production deployment.
*   Loads base models via `AutoModelForCausalLM` or `AutoModelForSequenceClassification` [openrlhf/cli/lora_combiner.py:10-31]().
*   Invokes `lora_model.merge_and_unload()` to bake adapter weights directly into the base weights.

**Sources:** [examples/scripts/ckpt_ds_zero_to_universal.sh:1-59](), [openrlhf/cli/lora_combiner.py:1-52]()

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ppo_examples.md](docs/ppo_examples.md)
- [examples/scripts/train_rm.sh](examples/scripts/train_rm.sh)
- [examples/scripts/train_sft.sh](examples/scripts/train_sft.sh)

</details>



This page provides a high-level overview of practical workflows using OpenRLHF. It bridges the gap between core architecture and real-world application by showcasing how to orchestrate Supervised Fine-Tuning (SFT), Reward Modeling (RM), and alignment methods like PPO, DPO, and REINFORCE.

The OpenRLHF ecosystem is designed around a unified agent execution paradigm that allows these workflows to scale from single-GPU setups to massive Ray clusters with hundreds of GPUs.

## Workflow Overview: From SFT to Alignment
A typical RLHF pipeline in OpenRLHF follows a sequential progression. Users generally start with SFT to establish a base instruction-following capability, followed by training a Reward Model to capture human preferences, and finally performing RL-based alignment (PPO/REINFORCE) or direct preference optimization (DPO).

### Core Training Flow
The diagram below illustrates the relationship between the different training scripts and the models they produce.

**Training Pipeline and Code Entrypoints**
```mermaid
graph TD
    subgraph "Phase_1_Supervised_Fine_Tuning"
        SFT_DATA["SFT Dataset"] --> SFT_CLI["openrlhf.cli.train_sft"]
        SFT_CLI --> SFT_MODEL["SFT Model (Actor Base)"]
    end

    subgraph "Phase_2_Reward_Modeling"
        PREF_DATA["Preference Dataset"] --> RM_CLI["openrlhf.cli.train_rm"]
        RM_CLI --> RM_MODEL["Reward Model (RM)"]
    end

    subgraph "Phase_3_Alignment"
        SFT_MODEL --> PPO_CLI["openrlhf.cli.train_ppo_ray"]
        RM_MODEL --> PPO_CLI
        PROMPTS["Prompt Dataset"] --> PPO_CLI
        PPO_CLI --> RLHF_MODEL["Final RLHF Model"]
        
        SFT_MODEL --> DPO_CLI["openrlhf.cli.train_dpo"]
        PREF_DATA --> DPO_CLI
        DPO_CLI --> DPO_MODEL["DPO Model"]
    end
```
Sources: [examples/scripts/train_sft.sh:4](), [examples/scripts/train_rm.sh:4]()

---

## Basic Training Pipeline
The basic pipeline covers standard non-distributed or single-node distributed workflows. This includes `openrlhf.cli.train_sft`, `openrlhf.cli.train_rm`, and `openrlhf.cli.train_dpo`. These scripts utilize DeepSpeed for distributed data parallelism across multiple GPUs.

Key features of this pipeline include:
*   **SFT Training:** Fine-tuning on instruction-response pairs (e.g., using `question` and `response` keys), supporting features like sample packing and gradient checkpointing [examples/scripts/train_sft.sh:5-24]().
*   **RM Training:** Training a model to rank responses based on chosen and rejected keys in the dataset [examples/scripts/train_rm.sh:17-20]().
*   **DPO Training:** A simpler alternative to PPO that optimizes the policy directly from preference data.

For details, see [Basic Training Pipeline](#8.1).

Sources: [examples/scripts/train_sft.sh:4-24](), [examples/scripts/train_rm.sh:4-24]()

---

## Distributed PPO Training on Ray Clusters
For large-scale alignment, OpenRLHF utilizes **Ray** to manage multiple model instances (Actor, Critic, Reward, Reference) across a cluster. This allows for high-throughput experience generation using **vLLM** engines while simultaneously training models using DeepSpeed ZeRO-3.

The system supports complex colocation and efficiency strategies to maximize hardware utilization and speed up rollouts.

For details, see [Distributed PPO Training on Ray Clusters](#8.2).

Sources: [docs/ppo_examples.md:1-69]()

---

## Custom Reward Functions and Multi-Turn Agents
Beyond standard preference models, OpenRLHF allows users to define logic-based reward functions or use external agents for feedback through the agent-based execution paradigm.

**System-to-Code Mapping for Rewards and Agents**
```mermaid
graph LR
    subgraph "Ray_Orchestration"
        CLI["openrlhf.cli.train_ppo_ray"]
        SUBMIT["ray job submit"]
    end

    subgraph "Custom_Logic_Entities"
        AGENT_FUNC["Agent Function Logic"]
        REWARD_URL["Remote Reward API"]
        DYNAMIC_FILT["Dynamic Filtering"]
    end

    SUBMIT -- "executes" --> CLI
    CLI -- "utilizes" --> AGENT_FUNC
    CLI -- "calls" --> REWARD_URL
    CLI -- "applies" --> DYNAMIC_FILT
```
Sources: [docs/ppo_examples.md:1-69]()

*   **Agent Functions:** Users can provide custom agent logic to allow for complex multi-turn interactions or specific reasoning steps during rollout.
*   **Remote Rewards:** Support for external reward APIs for flexible reward computation.
*   **Dynamic Filtering:** Fine-grained control over rollout quality using filtering mechanisms during the RL process.

For details, see [Custom Reward Functions and Multi-Turn Agents](#8.3).

Sources: [docs/ppo_examples.md:1-69]()

---

## Example Performance Comparison
OpenRLHF significantly improves model quality over standard SFT. For example, in tasks like introducing complex topics or comparing hardware, PPO-aligned models tend to produce more structured and comprehensive responses compared to their SFT counterparts.

| Feature | SFT Model Output | PPO Aligned Model Output |
| :--- | :--- | :--- |
| **Structure** | Paragraph-based, conversational [docs/ppo_examples.md:14-18]() | Numbered lists, categorized points [docs/ppo_examples.md:24-38]() |
| **Detail** | General overview [docs/ppo_examples.md:49-55]() | Specific technical comparisons (e.g., CUDA vs Stream) [docs/ppo_examples.md:61-69]() |
| **Formatting** | Plain text [docs/ppo_examples.md:49]() | Bold headers and structured summaries [docs/ppo_examples.md:24-38]() |

Sources: [docs/ppo_examples.md:8-69]()

---

# Page: Basic Training Pipeline

# Basic Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/scripts/serve_remote_rm.sh](examples/scripts/serve_remote_rm.sh)
- [examples/scripts/train_dpo_llama.sh](examples/scripts/train_dpo_llama.sh)
- [examples/scripts/train_rm.sh](examples/scripts/train_rm.sh)
- [examples/scripts/train_sft.sh](examples/scripts/train_sft.sh)
- [examples/scripts/train_sft_mixtral_lora.sh](examples/scripts/train_sft_mixtral_lora.sh)

</details>



## Purpose and Scope

This page provides a technical walkthrough of the complete RLHF training pipeline in OpenRLHF: **Supervised Fine-Tuning (SFT) → Reward Model (RM) Training → Alignment (DPO or PPO)**. It explains the data flow, key class interactions, and parameter choices for each stage using example scripts as a reference. The framework is designed to scale from single-GPU LoRA fine-tuning to massive distributed PPO runs on Ray clusters.

---

## Pipeline Overview

The RLHF process typically follows a sequential progression where each stage refines the model's capabilities and alignment.

### Natural Language to Code Entity Space: Pipeline Flow

```mermaid
graph TD
    subgraph "Phase_1_SFT"
    [BaseModel] --> B["openrlhf.cli.train_sft"]
    [SFTDataset] --> B
    B --> [SFTCheckpoint]
    end

    subgraph "Phase_2_RM"
    [SFTCheckpoint] --> E["openrlhf.cli.train_rm"]
    [RewardDataset] --> E
    E --> [RMCheckpoint]
    end

    subgraph "Phase_3_Alignment"
    [SFTCheckpoint] --> H["openrlhf.cli.train_dpo / train_ppo_ray"]
    [RMCheckpoint] -.->|"Used as Reward Signal"| H
    [PromptDataset] --> H
    H --> [AlignedModel]
    end
```

**Sources**: [examples/scripts/train_sft.sh:4-24](), [examples/scripts/train_rm.sh:4-24](), [examples/scripts/train_dpo_llama.sh:4-25]()

---

## Phase 1: Supervised Fine-Tuning (SFT)

### Purpose
The SFT stage adapts a base pretrained model to follow instructions using a dataset of prompt-response pairs. This establishes the "Policy" foundation.

### Technical Implementation
The `openrlhf.cli.train_sft` entry point initializes the training loop [examples/scripts/train_sft.sh:4-4](). It utilizes `SFTDataset` to process input/output pairs.

*   **LoRA Support**: For large models like Mixtral-8x7B, LoRA can be used to reduce memory overhead by setting `--ds.lora.rank` and `--ds.lora.alpha` [examples/scripts/train_sft_mixtral_lora.sh:23-24]().
*   **Key Parameter: `--ds.packing_samples`**: This enables sample packing, which concatenates multiple short sequences into a single `max_len` block to maximize throughput [examples/scripts/train_sft.sh:23-23]().
*   **Key Parameter: `--ds.zero_stage`**: Typically set to `2` for SFT to balance speed and memory [examples/scripts/train_sft.sh:17-17](), or `3` for extremely large models like Mixtral [examples/scripts/train_sft_mixtral_lora.sh:17-17]().
*   **Dataset Mapping**: Input and output keys are mapped using `--data.input_key` and `--data.output_key` to match the source JSON structure [examples/scripts/train_sft.sh:7-8]().

**Sources**: [examples/scripts/train_sft.sh:4-24](), [examples/scripts/train_sft_mixtral_lora.sh:4-26]()

---

## Phase 2: Reward Model (RM) Training

### Purpose
Train a model to output a scalar score representing the quality of a response. This model learns from pairwise preferences (chosen vs. rejected).

### Technical Implementation
The `openrlhf.cli.train_rm` entry point typically starts from an SFT checkpoint [examples/scripts/train_rm.sh:11-11]().
*   **Data Flow**: The `RewardDataset` provides pairs of `chosen` and `rejected` responses identified by specific keys in the JSON source [examples/scripts/train_rm.sh:19-20]().
*   **Chat Templates**: Use `--data.apply_chat_template` to ensure the model sees data in the same format it will encounter during inference or PPO [examples/scripts/train_rm.sh:18-18]().
*   **Configuration**: RM training often requires larger sequence lengths (e.g., `--data.max_len 8192`) to capture full conversational contexts [examples/scripts/train_rm.sh:14-14]().

**Sources**: [examples/scripts/train_rm.sh:4-24]()

---

## Phase 3: Direct Preference Optimization (DPO)

DPO is an alternative to PPO that avoids the complexity of training a separate reward model and reinforcement learning loop by optimizing the policy directly on preference data.

### DPO Execution Script Analysis
The following parameters from the Llama-3 DPO script illustrate the core configuration:

| Parameter | Function | Code Reference |
| :--- | :--- | :--- |
| `--model.model_name_or_path` | The SFT model checkpoint to start from | [examples/scripts/train_dpo_llama.sh:11-11]() |
| `--model.beta` | The KL-divergence penalty coefficient | [examples/scripts/train_dpo_llama.sh:17-17]() |
| `--data.chosen_key` | JSON key for the preferred response | [examples/scripts/train_dpo_llama.sh:20-20]() |
| `--data.rejected_key` | JSON key for the non-preferred response | [examples/scripts/train_dpo_llama.sh:21-21]() |
| `--model.ipo_enable` | Enables Identity Policy Optimization variant | [examples/scripts/train_dpo_llama.sh:28-28]() |
| `--model.label_smoothing` | Enables cDPO (conservative DPO) | [examples/scripts/train_dpo_llama.sh:29-29]() |

### Code Entity Space: DPO Execution Flow

```mermaid
sequenceDiagram
    participant CLI as "openrlhf.cli.train_dpo"
    participant Trainer as "DPOTrainer"
    participant Strategy as "DeepspeedStrategy"
    participant Model as "Actor"

    CLI->>Strategy: "setup_distributed()"
    CLI->>Model: "Actor(model_name_or_path)"
    CLI->>Trainer: "DPOTrainer(model, strategy, args)"
    
    loop "Training Epochs"
        Trainer->>Trainer: "Concatenate(chosen, rejected)"
        Trainer->>Model: "forward(input_ids, attention_mask)"
        Model-->>Trainer: "LogProbs (Policy & Reference)"
        Trainer->>Trainer: "DPOLoss(beta, label_smoothing)"
        Trainer->>Strategy: "backward(loss)"
        Trainer->>Strategy: "optimizer_step()"
    end
```

**Sources**: [examples/scripts/train_dpo_llama.sh:4-25](), [examples/scripts/train_dpo_llama.sh:28-32]()

---

## Key Parameter Choices and Optimization

### 1. Memory and Speed Optimization
*   **Flash Attention 2**: Enabled via `--ds.attn_implementation flash_attention_2` to reduce memory usage and increase speed by using optimized kernels [examples/scripts/train_dpo_llama.sh:22-22]().
*   **Gradient Checkpointing**: Enabled via `--model.gradient_checkpointing_enable` to save VRAM by recomputing activations during the backward pass instead of storing them [examples/scripts/train_dpo_llama.sh:25-25]().
*   **Reference Model Offload**: Using `--ref.offload` allows offloading the static reference model to CPU/NVMe to save GPU memory for the active policy during DPO [examples/scripts/train_dpo_llama.sh:30-30]().

### 2. Training Dynamics
*   **Batch Sizes**: The pipeline distinguishes between `--train.batch_size` (total global batch size) and `--train.micro_batch_size` (batch size per GPU per gradient accumulation step) [examples/scripts/train_dpo_llama.sh:9-10]().
*   **Learning Rate**: Alignment stages (DPO) typically use much lower learning rates (e.g., `5e-7`) compared to SFT (e.g., `5e-6`) to maintain stability [examples/scripts/train_dpo_llama.sh:16-16](), [examples/scripts/train_sft.sh:21-21]().

### 3. Regularization and Variants
*   **NLL Loss Coefficient**: `--model.nll_loss_coef` adds a standard language modeling loss (Negative Log Likelihood) to the DPO objective to prevent degradation of the model's original generation capabilities [examples/scripts/train_dpo_llama.sh:32-32]().
*   **Auxiliary Loss**: For MoE models like Mixtral, `--model.aux_loss_coef` is used to balance expert utilization [examples/scripts/train_sft_mixtral_lora.sh:26-26]().

### 4. Qualitative Results
The impact of the pipeline can be seen in the transition from SFT to PPO or DPO. While SFT provides descriptive and accurate responses, aligned models exhibit better constraint adherence and preferred behaviors.

**Sources**: [examples/scripts/train_dpo_llama.sh:1-37](), [examples/scripts/train_sft_mixtral_lora.sh:1-31](), [examples/scripts/train_sft.sh:1-31]()

---

# Page: Distributed PPO Training on Ray Clusters

# Distributed PPO Training on Ray Clusters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/scripts/docker_run.sh](examples/scripts/docker_run.sh)
- [examples/scripts/train_dapo_ray_hybrid_engine.sh](examples/scripts/train_dapo_ray_hybrid_engine.sh)
- [examples/scripts/train_flash_reinforce_ray_agent_async.sh](examples/scripts/train_flash_reinforce_ray_agent_async.sh)
- [examples/scripts/train_nonrl_slurm.sh](examples/scripts/train_nonrl_slurm.sh)
- [examples/scripts/train_ppo_ray_hybrid_engine.sh](examples/scripts/train_ppo_ray_hybrid_engine.sh)
- [examples/scripts/train_ppo_ray_slurm.sh](examples/scripts/train_ppo_ray_slurm.sh)
- [examples/scripts/train_prorlv2_math_hybrid_engine.sh](examples/scripts/train_prorlv2_math_hybrid_engine.sh)
- [examples/scripts/train_reinforce_baseline_hybrid_engine.sh](examples/scripts/train_reinforce_baseline_hybrid_engine.sh)
- [examples/scripts/train_reinforce_baseline_ray_agent_async.sh](examples/scripts/train_reinforce_baseline_ray_agent_async.sh)

</details>



## Purpose and Scope

This page provides a practical guide for launching distributed PPO training across multiple nodes using Ray. It covers Ray cluster initialization, resource allocation strategies, placement group configuration, and example commands for various deployment scenarios including SLURM integration and reasoning-model training (ProRL v2 / REINFORCE++).

For conceptual details about the PPO training system architecture, see [PPO Training System](). For information about Ray-based distributed orchestration internals, see [Ray-based Distributed Orchestration](). For hybrid engine resource sharing strategies, see [Hybrid Engine and Resource Colocation]().

Sources: `examples/scripts/train_ppo_ray_slurm.sh` [1-58](), `examples/scripts/train_dapo_ray_hybrid_engine.sh` [1-51]()

## Ray Cluster Architecture

OpenRLHF uses Ray as the distributed scheduler to coordinate training across multiple nodes. Ray manages resource allocation, actor placement, and communication between distributed components like vLLM engines and DeepSpeed trainers.

**Distributed PPO Training Topology**

```mermaid
graph TB
    subgraph "Node_1 [Node 1: Head Node]"
        Head["Ray Head Process<br/>ray start --head"]
        Dashboard["Ray Dashboard<br/>:8265"]
        Head --> Dashboard
    end
    
    subgraph "Node_2 [Node 2: Worker]"
        Worker2["Ray Worker Process<br/>ray start --address"]
        GPU2_1["GPU 0-7"]
        Worker2 --> GPU2_1
    end
    
    subgraph "Node_3 [Node 3: Worker]"
        Worker3["Ray Worker Process<br/>ray start --address"]
        GPU3_1["GPU 0-7"]
        Worker3 --> GPU3_1
    end
    
    subgraph "Job_Submission [Training Job Submission]"
        CLI["openrlhf.cli.train_ppo_ray<br/>ray job submit"]
        PPOTrainer["PPOTrainer (Controller)"]
        CLI --> PPOTrainer
    end
    
    subgraph "Model_Groups [Model Groups: Distributed Actors]"
        ActorGroup["RayActorGroup<br/>PolicyModelActor"]
        CriticGroup["RayActorGroup<br/>CriticModelActor"]
        RewardGroup["RayActorGroup<br/>RewardModelActor"]
        RefGroup["RayActorGroup<br/>ReferenceModelActor"]
        vLLMEngines["vLLM Engines<br/>LLMRayActor"]
    end
    
    PPOTrainer --> ActorGroup
    PPOTrainer --> CriticGroup
    PPOTrainer --> RewardGroup
    PPOTrainer --> RefGroup
    PPOTrainer --> vLLMEngines
    
    Head -.->|Schedules| ActorGroup
    Head -.->|Schedules| CriticGroup
    Head -.->|Schedules| RewardGroup
    Head -.->|Schedules| RefGroup
    Head -.->|Schedules| vLLMEngines
    
    ActorGroup -.->|Placed on| GPU2_1
    CriticGroup -.->|Placed on| GPU3_1
    RewardGroup -.->|Placed on| GPU3_1
    RefGroup -.->|Placed on| GPU2_1
    vLLMEngines -.->|Placed on| GPU2_1
```

Sources: `examples/scripts/train_ppo_ray_slurm.sh` [23-48]()

## Setting Up a Ray Cluster

### Multi-Node Setup (Production)

For distributed training across multiple machines, the head node must be initialized first, followed by workers connecting to the head's IP address.

**Step 1: Start Head Node**
```bash
# On head node (e.g., node1 with IP 192.168.1.100)
ray start --head --node-ip-address 192.168.1.100 --num-gpus 8 --port 6379
```

**Step 2: Start Worker Nodes**
```bash
# On worker node 2
ray start --address 192.168.1.100:6379 --num-gpus 8
```

**Step 3: Submit Distributed Training Job**
```bash
ray job submit --address="http://192.168.1.100:8265" \
   --runtime-env-json='{"working_dir": "/openrlhf", "pip": "/openrlhf/requirements.txt"}' \
   -- python3 -m openrlhf.cli.train_ppo_ray \
   --actor.num_nodes 2 \
   --actor.num_gpus_per_node 8 \
   --vllm.num_engines 8 \
   --vllm.tensor_parallel_size 2 \
   --actor.model_name_or_path OpenRLHF/Llama-3-8b-sft-mixture \
   ... [other training arguments]
```

Sources: `examples/scripts/train_ppo_ray_slurm.sh` [34-58](), `examples/scripts/train_ppo_ray_hybrid_engine.sh` [3-13]()

### SLURM Integration

For HPC clusters using SLURM, OpenRLHF provides a template script `examples/scripts/train_ppo_ray_slurm.sh` that automates the Ray cluster lifecycle using `srun`.

**SLURM Ray Cluster Initialization Logic**

```mermaid
graph TD
    Start["sbatch train_ppo_ray_slurm.sh"] --> GetNodes["Get nodes from $SLURM_JOB_NODELIST"]
    GetNodes --> StartHead["srun head_node: ray start --head"]
    StartHead --> WaitHead["sleep 10s"]
    WaitHead --> StartWorkers["srun worker_nodes: ray start --address head_ip"]
    StartWorkers --> WaitCluster["sleep 30s"]
    WaitCluster --> SubmitJob["srun head_node: ray job submit"]
    SubmitJob --> RunCLI["python3 -m openrlhf.cli.train_ppo_ray"]
```

The script dynamically determines the head node IP using `scontrol show hostnames` [examples/scripts/train_ppo_ray_slurm.sh:24-30]() and launches the Ray daemon inside containers. Non-RL jobs (SFT/RM/DPO) use a different entrypoint via `torchrun` [examples/scripts/train_nonrl_slurm.sh:38-40]().

Sources: `examples/scripts/train_ppo_ray_slurm.sh` [1-58](), `examples/scripts/train_nonrl_slurm.sh` [32-40]()

## Resource Allocation Strategies

### Model Distribution Patterns

The training workload is distributed across four primary model types and vLLM engines. The CLI provides specific arguments to control the number of nodes and GPUs per node for each component.

| Model Component | CLI Argument | Typical Resource Allocation |
|----------------|--------------|----------------------------|
| **Actor** | `--actor.num_nodes`, `--actor.num_gpus_per_node` | 1-2 nodes × 8 GPUs |
| **Critic** | `--critic.num_nodes`, `--critic.num_gpus_per_node` | 1 node × 8 GPUs |
| **Reward** | `--reward.num_nodes`, `--reward.num_gpus_per_node` | 1 node × 8 GPUs |
| **Reference** | `--ref.num_nodes`, `--ref.num_gpus_per_node` | 1-2 nodes × 8 GPUs |
| **vLLM Engines** | `--vllm.num_engines`, `--vllm.tensor_parallel_size` | Shared or dedicated GPUs |

Sources: `examples/scripts/train_ppo_ray_slurm.sh` [59-68]()

### Colocation and Hybrid Engine Strategies

OpenRLHF supports colocation and "Hybrid Engine" configurations to optimize GPU usage and enable sharing between training and inference:

1.  **`--train.colocate_actor_ref`**: Actor and Reference models share the same GPUs [examples/scripts/train_ppo_ray_slurm.sh:70]().
2.  **`--train.colocate_critic_reward`**: Critic and Reward models share the same GPUs [examples/scripts/train_ppo_ray_slurm.sh:69]().
3.  **`--train.colocate_all`**: Places all training and inference models on the same set of GPUs [examples/scripts/train_ppo_ray_hybrid_engine.sh:10]().
4.  **Sleep Mode**: To facilitate memory sharing, `--vllm.enable_sleep` and `--ds.enable_sleep` allow one engine to offload to CPU while the other uses the GPU [examples/scripts/train_ppo_ray_hybrid_engine.sh:40-41]().

**Resource Allocation Diagram (Colocated)**

```mermaid
graph TB
    subgraph "Allocation Example: 16 GPUs (2 Nodes × 8 GPUs)"
        subgraph "Node_1 [Node 1: 8 GPUs]"
            N1G1["GPU 0-7<br/>Actor Model + Reference Model<br/>--train.colocate_actor_ref<br/>--actor.num_nodes 1<br/>--ref.num_nodes 1"]
        end
        
        subgraph "Node_2 [Node 2: 8 GPUs]"
            N2G1["GPU 0-7<br/>Critic Model + Reward Model<br/>--train.colocate_critic_reward<br/>--critic.num_nodes 1<br/>--reward.num_nodes 1"]
        end
    end
```

Sources: `examples/scripts/train_ppo_ray_slurm.sh` [59-70](), `examples/scripts/train_ppo_ray_hybrid_engine.sh` [10-41]()

## Reasoning-Model Training (ProRL v2 / REINFORCE++)

For advanced reasoning tasks (e.g., DeepSeek-R1 Distill), OpenRLHF supports techniques optimized for reasoning, including batch advantage normalization and specialized length penalties.

### Key Parameters for Reasoning Tasks
*   **Advantage Estimation**: Uses `reinforce_baseline` for advantage estimation [examples/scripts/train_prorlv2_math_hybrid_engine.sh:42]().
*   **Dynamic Filtering**: Enabled via `--algo.dynamic_filtering_enable` to reduce noise by filtering samples within specific reward ranges [examples/scripts/train_prorlv2_math_hybrid_engine.sh:43-44]().
*   **Importance Sampling (IS)**: Uses `--algo.advantage.is_correction_level token` for token-level vLLM importance sampling correction for off-policy rollouts [examples/scripts/train_prorlv2_math_hybrid_engine.sh:76](). The mode can be `mask` (ICEPOP) or `clip` (TIS clamp) [examples/scripts/train_prorlv2_math_hybrid_engine.sh:77]().
*   **Clip-Higher**: Uses `--actor.eps_clip_low_high` (e.g., `0.2 0.27`) to encourage exploration [examples/scripts/train_prorlv2_math_hybrid_engine.sh:45]().
*   **KL Estimators**: Supports multiple KL estimators like `k2` or `k3` [examples/scripts/train_prorlv2_math_hybrid_engine.sh:41]().
*   **Length Penalty**: Options include `--reward.overlong_buffer_len` and `--reward.overlong_penalty_factor` for scheduled cosine length penalty, and `--reward.stop_properly_penalty_coef` for truncated samples [examples/scripts/train_prorlv2_math_hybrid_engine.sh:93-102]().

Sources: `examples/scripts/train_prorlv2_math_hybrid_engine.sh` [41-45, 76-78, 93-102](), `examples/scripts/train_dapo_ray_hybrid_engine.sh` [12-19, 46, 49-50]()

## Performance Tuning and Monitoring

### Training Configuration

To scale distributed training effectively, several flags should be considered:

*   **`--ds.packing_samples`**: Enables sequence packing to eliminate padding and increase throughput [examples/scripts/train_ppo_ray_slurm.sh:91]().
*   **`--vllm.sync_backend`**: Sets the backend for syncing weights from the Actor to vLLM engines (typically `nccl`) [examples/scripts/train_ppo_ray_slurm.sh:92]().
*   **`--ds.adam_offload`**: Offloads Adam optimizer states to CPU to save GPU memory for larger models [examples/scripts/train_ppo_ray_slurm.sh:90]().
*   **`--ds.zero_stage 3`**: Enables DeepSpeed ZeRO-3 for maximum parameter partitioning [examples/scripts/train_ppo_ray_slurm.sh:81]().
*   **`--train.dynamic_batch_enable`**: Adjusts batch sizes based on sequence lengths to optimize GPU utilization [examples/scripts/train_ppo_ray_hybrid_engine.sh:42]().
*   **`--ds.tensor_parallel_size`**: Enables tensor parallelism within DeepSpeed for very large models [examples/scripts/train_ppo_ray_hybrid_engine.sh:47]().
*   **`--ds.ring_attn_size`**: Enables Ring-Attention for processing very long sequences by partitioning across multiple GPUs [examples/scripts/train_ppo_ray_hybrid_engine.sh:50]().
*   **`--train.async_enable`**: Enables asynchronous training for higher throughput [examples/scripts/train_reinforce_baseline_ray_agent_async.sh:62]().

### SLURM Configuration Parameters

When submitting via SLURM, the following settings are critical for stability:

*   **`--ntasks-per-node=1`**: Only one task (the Ray daemon) per node [examples/scripts/train_ppo_ray_slurm.sh:8]().
*   **`--exclusive`**: Ensures no other jobs interfere with GPU/memory [examples/scripts/train_ppo_ray_slurm.sh:9]().
*   **`--overcommit`**: Required for PyTorch distributed backends to function correctly within the container environment [examples/scripts/train_ppo_ray_slurm.sh:12]().
*   **`--mem=0`**: Requests all available memory on the node [examples/scripts/train_ppo_ray_slurm.sh:10]().

Sources: `examples/scripts/train_ppo_ray_slurm.sh` [1-13](), `examples/scripts/train_ppo_ray_hybrid_engine.sh` [37-44, 46-51](), `examples/scripts/train_reinforce_baseline_ray_agent_async.sh` [62]()

## Summary

Distributed PPO training on Ray clusters enables scalable RLHF training by:

1.  **Automated Cluster Lifecycle**: Using SLURM scripts to initialize Ray head and workers across HPC nodes [examples/scripts/train_ppo_ray_slurm.sh:23-48]().
2.  **Flexible Resource Allocation**: Distributing components (Actor, Critic, Reward, Ref, vLLM) with granular control over node and GPU counts via CLI arguments [examples/scripts/train_ppo_ray_slurm.sh:59-68]().
3.  **Colocation Optimization**: Utilizing colocation flags and Hybrid Engine sleep modes to maximize GPU utilization [examples/scripts/train_ppo_ray_hybrid_engine.sh:14, 40-41]().
4.  **Advanced Training Support**: Implementing techniques like batch advantage normalization, importance sampling correction, and dynamic filtering [examples/scripts/train_prorlv2_math_hybrid_engine.sh:42-44, 76-78]().

Sources: `examples/scripts/train_ppo_ray_slurm.sh` [1-96](), `examples/scripts/train_dapo_ray_hybrid_engine.sh` [1-51](), `examples/scripts/train_prorlv2_math_hybrid_engine.sh` [1-105]()

---

# Page: Custom Reward Functions and Multi-Turn Agents

# Custom Reward Functions and Multi-Turn Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/python/agent_func.py](examples/python/agent_func.py)
- [examples/python/agent_func_gem_multiturn.py](examples/python/agent_func_gem_multiturn.py)
- [examples/python/agent_func_openai_server_executor.py](examples/python/agent_func_openai_server_executor.py)
- [examples/python/reward_func.py](examples/python/reward_func.py)
- [examples/python/vlm_multiturn_agent.py](examples/python/vlm_multiturn_agent.py)
- [examples/scripts/train_ppo_with_reward_fn.sh](examples/scripts/train_ppo_with_reward_fn.sh)
- [examples/scripts/train_vlm_math_hybrid_engine.sh](examples/scripts/train_vlm_math_hybrid_engine.sh)
- [openrlhf/utils/vlm_utils.py](openrlhf/utils/vlm_utils.py)

</details>



## Purpose and Scope

This page provides technical documentation for implementing custom reward logic and multi-turn interactive environments in OpenRLHF. It covers:

1.  **Single-Turn Custom Reward Functions**: Implementing a `reward_func` in Python to provide external or rule-based signals (e.g., math verification, code execution) without requiring a neural Reward Model.
2.  **Multi-Turn Agent Instances**: Implementing `AgentInstanceBase` to create stateful, interactive environments where the LLM acts as an agent receiving feedback over multiple steps.
3.  **VLM Integration**: Handling multimodal inputs (images) in multi-turn agentic workflows, including mid-episode visual feedback via `process_prompt_with_images` and `accumulate_mm_inputs`.
4.  **Advanced Integration**: Using OpenAI-compatible servers for agent execution (`AgentExecutor` in `examples/python/agent_func_openai_server_executor.py`) and environment integration via GEM (`examples/python/agent_func_gem_multiturn.py`).

These features leverage the `AgentExecutorBase` abstraction [openrlhf/utils/agent.py:6-6]() to unify execution across diverse RL scenarios.

---

## Single-Turn Agent: Custom Reward Functions

### Implementation via Custom Reward Modules

OpenRLHF allows loading a custom reward function from a standalone Python file via the reward configuration parameters. The executor dynamically imports a function named `reward_func`.

**Reward Function Signature:**
The function must follow this signature [examples/python/reward_func.py:4-19]():
```python
def reward_func(queries: torch.Tensor, prompts: torch.Tensor, labels: torch.Tensor, **kwargs) -> dict:
```

| Parameter | Source | Description |
| :--- | :--- | :--- |
| `queries` | Model Output | Complete text sequences containing prompts and responses [examples/python/reward_func.py:9]() |
| `prompts` | Dataset | Input prompt sequences [examples/python/reward_func.py:10]() |
| `labels` | Dataset | Ground truth answer sequences mapped via `--data.label_key` [examples/python/reward_func.py:11]() |

**Return Dictionary Requirements:**
The function must return a dictionary containing [examples/python/reward_func.py:27-31]():
*   `rewards`: `torch.Tensor` of shape `(batch_size,)` used for advantage calculation [examples/python/reward_func.py:28]().
*   `scores`: `torch.Tensor` (range `[0, 1]`) used for dynamic filtering [examples/python/reward_func.py:29]().
*   `extra_logs`: A dictionary of metrics for logging (e.g., `dummy_scores`) [examples/python/reward_func.py:30]().

**Natural Language to Code Mapping: Single-Turn Reward Execution**
```mermaid
graph TD
    A[""User Prompt & Model Response""] --> B[""reward_func(queries, prompts, labels)""]
    subgraph "Code Entity Space: openrlhf/utils"
    B --> C[""Extract Response Text (queries vs prompts)""]
    C --> D[""Grade Answer (e.g., extract_boxed_answer)""]
    D --> E[""Return dict { 'rewards', 'scores', 'extra_logs' }""]
    end
```
Sources: [examples/python/reward_func.py:1-31]()

### Example: Math Reward Function

A common use case for custom reward functions is to verify mathematical answers. The `examples/scripts/train_vlm_math_hybrid_engine.sh` script demonstrates how to use a custom math reward function. This function would typically parse the model's response, extract a numerical answer, and compare it against a ground truth label.

The script specifies the path to the custom reward function using `--reward.remote_url` [examples/scripts/train_vlm_math_hybrid_engine.sh:35]().

Sources: [examples/scripts/train_vlm_math_hybrid_engine.sh:35]()

---

## Multi-Turn Agent: Complex Environment Interactions

### Architecture: `MultiTurnAgentExecutor` and `AgentInstanceBase`

Multi-turn execution treats each prompt as an isolated environment session [openrlhf/utils/agent.py:6-6](). The `MultiTurnAgentExecutor` manages the lifecycle of an `AgentInstance` derived from `AgentInstanceBase` [examples/python/agent_func.py:70-72]().

**Core Components:**
1.  **`AgentInstanceBase`**: Abstract class for defining environment behavior [openrlhf/utils/agent.py:6-6]().
2.  **`reset(states)`**: Initializes the episode and returns the starting observation [examples/python/agent_func.py:15-24]().
3.  **`step(states)`**: Processes the agent's `action_text`, interacts with the environment, and returns `environment_feedback` alongside rewards [examples/python/agent_func.py:26-67]().

### Execution Loop Logic

The executor runs a `while True` loop until the environment returns `done=True` or the token generation budget is exhausted.

**Agent Execution Flow**
```mermaid
sequenceDiagram
    participant E as "MultiTurnAgentExecutor"
    participant A as "AgentInstanceBase"
    participant L as "vLLM Engine"

    E->>A: reset(initial_states)
    A-->>E: initial_observation
    loop Interaction Steps
        E->>L: generate(current_obs_tokens, sampling_params)
        L-->>E: action_text, action_tokens
        E->>A: step(states)
        A-->>E: {rewards, environment_feedback, done, extra_logs}
        E->>E: Concatenate: obs + action + feedback
        Note over E: Update current_obs_tokens and token ranges
        alt If done or max_length reached
            E->>E: break
        end
    end
    E-->>E: return final trajectory response
```
Sources: [examples/python/agent_func.py:10-67]()

### Implementation Example: Simple N-Step Random Environment

The `examples/python/agent_func.py` provides a basic multi-turn agent example.
*   **`AgentInstance`**: Initializes with a random `max_steps` [examples/python/agent_func.py:10-14]().
*   **`reset`**: Returns the initial observation from the `states` dictionary [examples/python/agent_func.py:15-24]().
*   **`step`**: Increments `step_idx`, checks if `done` based on `max_steps`, and returns a random reward if done, otherwise 0 [examples/python/agent_func.py:26-67](). It also generates `environment_feedback` indicating whether the episode is complete or if the agent should try again [examples/python/agent_func.py:52-56]().

Sources: [examples/python/agent_func.py:10-67]()

### Implementation Example: Language Games (GEM)
The `agent_func_gem_multiturn.py` example wraps the GEM game environment using `AgentInstanceBase` [examples/python/agent_func_gem_multiturn.py:48-52]():
*   **`__init__`**: Initializes the `gem` environment [examples/python/agent_func_gem_multiturn.py:51]().
*   **`reset`**: Resets the `gem` environment and returns the initial observation [examples/python/agent_func_gem_multiturn.py:63-71]().
*   **`step`**: Calls `self.env.step(action_text)` to receive `next_observation` and `reward` [examples/python/agent_func_gem_multiturn.py:96]().
*   **Feedback Formatting**: Formats environment outputs into chat templates [examples/python/agent_func_gem_multiturn.py:120-124]().
*   **Returns**: Yields a dictionary containing `rewards`, `scores`, `environment_feedback`, and `done` [examples/python/agent_func_gem_multiturn.py:128-138]().

Sources: [examples/python/agent_func_gem_multiturn.py:48-143]()

---

## VLM Multi-Turn Agents

OpenRLHF supports Vision-Language Models (VLM) in multi-turn settings via `process_prompt_with_images` [openrlhf/utils/vlm_utils.py:68-70]():

1.  **Initial Images**: Images from the dataset are processed during `reset()` [examples/python/vlm_multiturn_agent.py:96-108]().
2.  **Environment Images**: The `step()` function can return `environment_images` (e.g., screenshots captured dynamically) [examples/python/vlm_multiturn_agent.py:154-165]().
3.  **Input Accumulation**: Multimodal tensors (`pixel_values`, etc.) are merged across turns using `accumulate_mm_inputs` [openrlhf/utils/vlm_utils.py:133-134]().
4.  **Token Deduplication**: `dedup_media_tokens` ensures consecutive image pad tokens are collapsed to a single placeholder for vLLM [openrlhf/utils/vlm_utils.py:120-125]().

**VLM Data Flow: Environment to Training**
```mermaid
graph LR
    subgraph "Environment Space"
    A[""AgentInstance.step()""] -- ""environment_images (PIL)"" --> B[""MultiTurnAgentExecutor""]
    end
    subgraph "Code Entity Space: vlm_utils"
    B --> C[""process_prompt_with_images()""]
    C --> D[""accumulate_mm_inputs()""]
    D --> E[""Experience.mm_train_inputs""]
    E --> F[""merge_mm_train_inputs()""]
    F --> G[""Actor.forward(pixel_values)""]
    end
```
Sources: [openrlhf/utils/vlm_utils.py:68-70](), [openrlhf/utils/vlm_utils.py:133-134](), [openrlhf/utils/vlm_utils.py:120-125](), [examples/python/vlm_multiturn_agent.py:96-108](), [examples/python/vlm_multiturn_agent.py:154-165]()

### Example: VLM Multi-Turn Agent

The `examples/python/vlm_multiturn_agent.py` demonstrates a multi-turn VLM agent.
*   **`AgentInstance`**: Randomizes `max_steps` for diversity [examples/python/vlm_multiturn_agent.py:94-95]().
*   **`reset`**: Initializes the environment, potentially setting up a task based on `states["label"]` [examples/python/vlm_multiturn_agent.py:96-108]().
*   **`step`**:
    *   If `done`, calculates a reward using `evaluate_action` [examples/python/vlm_multiturn_agent.py:139-150]().
    *   If an intermediate step, it can optionally capture a screenshot via `get_screenshot_from_environment()` and include it in `environment_images` along with a VLM-specific image placeholder in `environment_feedback` [examples/python/vlm_multiturn_agent.py:153-165]().
    *   Alternatively, it can provide text-only feedback [examples/python/vlm_multiturn_agent.py:167-174]().

Sources: [examples/python/vlm_multiturn_agent.py:91-174]()

---

## Advanced: OpenAI-Compatible Server Executor

The `AgentExecutor` in `agent_func_openai_server_executor.py` wraps vLLM as a local OpenAI-compatible HTTP server [examples/python/agent_func_openai_server_executor.py:52-59]():
*   **`_init_server`**: Sets up the FastAPI application and initializes the `AsyncOpenAI` client [examples/python/agent_func_openai_server_executor.py:60-77]().
*   **Session Management**: Tracks multi-turn conversations via `session_id` keys and stores token IDs in `_session_buffers` [examples/python/agent_func_openai_server_executor.py:67-68]().
*   **Delta Tokenization**: Implements session-aware delta tokenization in `chat_completions` to append new feedback while ensuring prefix stability [examples/python/agent_func_openai_server_executor.py:115-128]().
*   **Token Traces**: Collects token-level traces (IDs and logprobs) for RL training loops within the `chat_completions` endpoint [examples/python/agent_func_openai_server_executor.py:151-168]().

Sources: [examples/python/agent_func_openai_server_executor.py:52-184]()

---

## Integration via CLI

To use custom rewards or multi-turn agents, specify the appropriate paths via CLI configuration flags:

| Feature | CLI Argument | Requirement |
| :--- | :--- | :--- |
| **Custom Reward** | `--reward.remote_url path/to/func.py` | Must define a `reward_func` entrypoint |
| **Multi-Turn Agent** | `--train.agent_func_path path/to/agent.py` | Must define an `AgentExecutor` class inheriting from `MultiTurnAgentExecutor` [openrlhf/utils/agent.py:6-6]() |

Sources: [openrlhf/utils/agent.py:6-6]()

---
**Sources:**
*   `openrlhf/utils/agent.py` [openrlhf/utils/agent.py:6-6]()
*   `openrlhf/utils/vlm_utils.py` [openrlhf/utils/vlm_utils.py:68-70](), [openrlhf/utils/vlm_utils.py:120-125](), [openrlhf/utils/vlm_utils.py:133-134]()
*   `examples/python/reward_func.py` [examples/python/reward_func.py:1-31]()
*   `examples/python/agent_func.py` [examples/python/agent_func.py:10-67](), [examples/python/agent_func.py:70-72]()
*   `examples/python/agent_func_gem_multiturn.py` [examples/python/agent_func_gem_multiturn.py:48-143]()
*   `examples/python/vlm_multiturn_agent.py` [examples/python/vlm_multiturn_agent.py:91-174](), [examples/python/vlm_multiturn_agent.py:94-95](), [examples/python/vlm_multiturn_agent.py:96-108](), [examples/python/vlm_multiturn_agent.py:139-150](), [examples/python/vlm_multiturn_agent.py:153-165](), [examples/python/vlm_multiturn_agent.py:167-174]()
*   `examples/python/agent_func_openai_server_executor.py` [examples/python/agent_func_openai_server_executor.py:52-184](), [examples/python/agent_func_openai_server_executor.py:60-77](), [examples/python/agent_func_openai_server_executor.py:67-68](), [examples/python/agent_func_openai_server_executor.py:115-128](), [examples/python/agent_func_openai_server_executor.py:151-168]()
*   `examples/scripts/train_vlm_math_hybrid_engine.sh` [examples/scripts/train_vlm_math_hybrid_engine.sh:35]()

---

# Page: Performance and Infrastructure

# Performance and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [openrlhf/utils/deepspeed/deepspeed.py](openrlhf/utils/deepspeed/deepspeed.py)
- [openrlhf/utils/deepspeed/deepspeed_utils.py](openrlhf/utils/deepspeed/deepspeed_utils.py)

</details>



OpenRLHF achieves high-throughput RLHF training through a three-layer distributed architecture combining Ray orchestration, vLLM inference acceleration, and DeepSpeed memory-efficient training. This page provides a high-level overview of the infrastructure components, resource allocation strategies, and performance optimizations for scaling models up to 70B+ parameters.

For granular implementation details, refer to the following child pages:
- **[Memory Optimization Strategies](#9.1)** — Detail techniques for reducing memory footprint: ZeRO-3, gradient checkpointing, bf16/fp16, 4-bit quantization, LoRA, sample packing, and DeepSpeed sleep/offload modes.
- **[Performance Tuning Guide](#9.2)** — Explain speed optimizations: Flash Attention, Ring Attention, vLLM tuning, hybrid engine configurations, dynamic batching, and sequence length balancing.
- **[Deployment and Infrastructure Setup](#9.3)** — Cover Docker deployment, SLURM integration, multi-node setup, Ray cluster configuration, and production considerations.
- **[Testing and Continuous Integration](#9.4)** — Document the `tests/` suite, GitHub Actions python-package workflow, pre-commit hooks, and contribution guidelines.

**Key Design Principles:**
- **Hybrid Engine Architecture**: Time-multiplexed GPU sharing between training (`DeepspeedStrategy`) and generation (`RolloutRayActor`) phases [README.md:94-95]().
- **Zero-Copy Weight Synchronization**: Efficient GPU-to-GPU communication via NCCL and CUDA IPC (`update_weight_cuda_ipc`) for weight updates from Actor to vLLM workers [openrlhf/trainer/ray/vllm_engine.py:121-127]().
- **Flexible Resource Allocation**: Ray-based scheduling allows separating or colocating Actor, Reward, Reference, and Critic models to fit available hardware [README.md:91-93]().

---

## Infrastructure Architecture

OpenRLHF's distributed architecture separates concerns across three infrastructure layers, each with specific responsibilities in the training pipeline.

### Three-Layer Architecture

```mermaid
%% Title: OpenRLHF Distributed Infrastructure Architecture
graph TB
    subgraph "CLI Entry Point"
        CLI["train_ppo_ray.py"]
        CLI -- "--actor_num_nodes" --> Job["RayJob"]
    end

    subgraph "Ray Orchestration Layer"
        Job -- "ray job submit" --> PG["placement_group()"]
        PG -- "strategy='PACK'" --> ActorGroup["RayActorGroup"]
        ActorGroup -- "_actor_handlers[]" --> ModelRayActors["ModelRayActors"]
    end

    subgraph "Model Ray Actors"
        ModelRayActors -- "@ray.remote" --> PolicyActor["PolicyModelActor"]
        ModelRayActors -- "@ray.remote" --> CriticActor["CriticModelActor"]
    end

    subgraph "vLLM Generation"
        RolloutActor["RolloutRayActor"] -- "openrlhf.trainer.ray.vllm_engine" --> VLLMEngine["AsyncLLMEngine"]
    end

    subgraph "DeepSpeed Backend"
        Strategy["DeepspeedStrategy"] -- "setup_distributed()" --> DSConfig["get_train_ds_config()"]
        DSConfig -- "deepspeed.init_distributed()" --> Training["DSInit"]
    end

    PolicyActor -- "ActorPPOTrainer" --> Strategy
    CriticActor -- "CriticPPOTrainer" --> Strategy
```

**Sources:** [openrlhf/utils/deepspeed/deepspeed.py:82-117](), [openrlhf/utils/deepspeed/deepspeed_utils.py:7-68](), [openrlhf/trainer/ray/vllm_engine.py:34-64]()

**Layer responsibilities:**

1. **Ray Orchestration Layer**: Manages distributed scheduling. It handles resource allocation using `placement_group` to ensure models are correctly placed on cluster nodes [openrlhf/trainer/ray/vllm_engine.py:9-10]().
2. **vLLM Inference Layer**: Handles sample generation via `RolloutRayActor`. It utilizes `AsyncLLMEngine` for high-throughput token generation and supports multimodal data processing via `AgentExecutorBase` [openrlhf/trainer/ray/vllm_engine.py:14-30](), [openrlhf/trainer/ray/vllm_engine.py:63-153]().
3. **DeepSpeed Training Layer**: Orchestrated by `DeepspeedStrategy`, it provides memory-efficient training via ZeRO-1/2/3, tensor parallelism, and Ring Attention [openrlhf/utils/deepspeed/deepspeed.py:51-78]().

---

## Resource Allocation and Hybrid Engines

OpenRLHF supports colocation modes that trade off between GPU count requirements and memory efficiency. The choice determines whether models share GPUs or run in isolation.

### Colocation Modes

| Mode | CLI Flags | Description |
|------|-----------|-------------|
| **Distributed** | Default | Separate GPUs for each model component. |
| **Actor-Ref Colocation** | `--colocate_actor_ref` | Actor and Reference models share the same GPUs. |
| **Critic-Reward Colocation** | `--colocate_critic_reward` | Critic and Reward models share the same GPUs. |
| **Full Colocation** | `--colocate_all_models` | All models and vLLM engines share GPU resources to maximize utilization. |

### Hybrid Engine Memory Management

Hybrid engine scheduling allows models and vLLM engines to share GPU resources. This is achieved by time-multiplexing execution: when the vLLM engine is generating samples, the DeepSpeed training engine is idle and its states can be offloaded to CPU via `offload_deepspeed_states`, and vice versa [openrlhf/utils/deepspeed/deepspeed_utils.py:151-185](). The vLLM engine also supports `sleep()` and `wake_up()` mechanisms to release and reclaim GPU memory [openrlhf/trainer/ray/vllm_engine.py:136-152]().

```mermaid
%% Title: Hybrid Engine Resource Sharing and Weight Synchronization
graph LR
    Train["DeepspeedStrategy"] -- "offload_deepspeed_states()" --> Offload["CPU Offload"]
    Offload -- "llm.wake_up()" --> Rollout["RolloutRayActor.generate()"]
    Rollout -- "update_weight_cuda_ipc()" --> Worker["WorkerWrap"]
    Worker -- "load_weights()" --> VLLMModel["vLLM Model Runner"]
```

**Sources:** [openrlhf/utils/deepspeed/deepspeed_utils.py:151-211](), [openrlhf/trainer/ray/vllm_engine.py:121-152](), [openrlhf/trainer/ray/vllm_worker_wrap.py:32-70]()

---

## Overview of Child Pages

### 9.1 Memory Optimization Strategies
For techniques on reducing GPU memory overhead, see **[Memory Optimization Strategies](#9.1)**. Topics covered include:
- ZeRO-3 configuration and parameter partitioning via `DeepspeedStrategy` [openrlhf/utils/deepspeed/deepspeed.py:51-57]()
- Gradient checkpointing and parameter offloading (`adam_offload`, `offload_deepspeed_states`) [openrlhf/utils/deepspeed/deepspeed_utils.py:21-28](), [openrlhf/utils/deepspeed/deepspeed_utils.py:151-185]()
- Quantization (`load_in_4bit`) and LoRA parameter-efficient tuning
- DeepSpeed sleep and offload states coordination [openrlhf/trainer/ray/vllm_engine.py:136-152]()

### 9.2 Performance Tuning Guide
For optimization of computational speed and generation throughput, see **[Performance Tuning Guide](#9.2)**. Topics covered include:
- Flash Attention and Ring Attention setup via `setup_ring_attn` [openrlhf/utils/deepspeed/deepspeed.py:118-135]()
- vLLM tuning parameters, GPU memory utilization, prefix caching (`reset_prefix_cache`), and CUDA IPC weight synchronization [openrlhf/trainer/ray/vllm_engine.py:121-131]()
- Hybrid engine configurations, dynamic batching (`use_dynamic_batch`), and sequence length balancing [openrlhf/utils/deepspeed/deepspeed.py:74]()

### 9.3 Deployment and Infrastructure Setup
For production deployment, multi-node configuration, and cluster orchestration, see **[Deployment and Infrastructure Setup](#9.3)**. Topics covered include:
- Docker-based image building and container configuration
- SLURM integration and Ray cluster initialization across multi-node infrastructure
- Distributed process group setup (`init_process_group`, `stateless_init_process_group`) [openrlhf/trainer/ray/vllm_worker_wrap.py:1-30](), [openrlhf/utils/distributed_util.py:13-26]()

### 9.4 Testing and Continuous Integration
For validation, testing suites, and contribution workflows, see **[Testing and Continuous Integration](#9.4)**. Topics covered include:
- The `tests/` validation suite covering experience generation, loss aggregation, and PPO trainers
- GitHub Actions CI workflows and pre-commit hooks
- Contribution guidelines and code standards

---

# Page: Memory Optimization Strategies

# Memory Optimization Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/models/actor.py](openrlhf/models/actor.py)
- [openrlhf/models/model.py](openrlhf/models/model.py)
- [openrlhf/models/utils.py](openrlhf/models/utils.py)
- [openrlhf/utils/deepspeed/deepspeed.py](openrlhf/utils/deepspeed/deepspeed.py)
- [openrlhf/utils/deepspeed/deepspeed_utils.py](openrlhf/utils/deepspeed/deepspeed_utils.py)
- [tests/test_kl_estimator_gradient.py](tests/test_kl_estimator_gradient.py)

</details>



This page documents memory optimization techniques in OpenRLHF for training large language models on limited GPU resources. These techniques reduce peak memory consumption during model initialization, forward pass, backward pass, and optimizer updates.

Related pages: [9.2. Performance Tuning Guide]() for throughput optimization, [9.3. Deployment and Infrastructure Setup]() for production configuration.

---

## Overview of Memory Optimization Pipeline

OpenRLHF applies memory optimizations at each stage of the training pipeline. The following diagram shows the primary memory optimization techniques and their implementation classes, bridging natural language concepts to concrete codebase entities.

**Memory Optimization Pipeline**
```mermaid
graph TB
    subgraph "Model Initialization Phase"
        BnB["BitsAndBytesConfig<br/>load_in_4bit=True<br/>nf4_config"]
        PEFT["LoraConfig + get_peft_model<br/>r=lora_rank, alpha=lora_alpha"]
        DType["torch_dtype conversion<br/>convert_to_torch_dtype()"]
        Z3Leaf["set_z3_leaf_modules()<br/>detects MoE/Hybrid blocks"]
    end
    
    subgraph "Forward Pass Memory"
        FA["attn_implementation=flash_attention_2<br/>or attn_implementation=sdpa"]
        Pack["unpad_and_slice_tensor()<br/>packing_samples=True"]
        Ring["init_device_mesh() + ring_attn_group<br/>ring_attn_size > 1"]
        GC["gradient_checkpointing_enable()<br/>use_reentrant=False"]
    end
    
    subgraph "Gradient & Optimizer State"
        GAD["grad_accum_dtype in ds_config<br/>fp32 or bf16"]
        OC["overlap_comm + contiguous_gradients<br/>in zero_optimization"]
    end
    
    subgraph "DeepSpeed ZeRO Partitioning"
        Z2["stage: 2<br/>optimizer + gradient sharding"]
        Z3["stage: 3<br/>optimizer + gradient + param sharding"]
        AO["offload_optimizer to cpu<br/>DeepSpeedCPUAdam"]
        PO["offload_param to cpu<br/>ZeRO-3 offload"]
        SO["offload_deepspeed_states()<br/>reload_deepspeed_states()"]
    end
    
    BnB --> FA
    PEFT --> FA
    DType --> FA
    Z3Leaf --> FA
    
    FA --> GAD
    Pack --> GAD
    Ring --> GAD
    GC --> GAD
    
    GAD --> Z2
    GAD --> Z3
    OC --> Z2
    OC --> Z3
    
    Z2 --> AO
    Z3 --> AO
    Z3 --> PO
    Z2 --> SO
    Z3 --> SO
```

**Sources:** `[openrlhf/models/actor.py:76-157]()`, `[openrlhf/models/model.py:96-156]()`, `[openrlhf/utils/deepspeed/deepspeed.py:44-80]()`, `[openrlhf/utils/deepspeed/deepspeed_utils.py:7-68]`, `[openrlhf/models/utils.py:10-46]()`

---

## Memory Optimization Technique Reference

| Technique | CLI Flag | Memory Saved | Training Speed Impact | When to Use |
|-----------|----------|--------------|----------------------|-------------|
| **Gradient Checkpointing** | `--gradient_checkpointing` | ~30-50% activations | -20% to -30% | Always recommended |
| **ZeRO Stage 2** | `--zero_stage 2` | Gradient + optimizer sharding | Minimal | Default for most cases |
| **ZeRO Stage 3** | `--zero_stage 3` | Full model sharding | -10% to -20% | Large models (>13B) |
| **4-bit Quantization** | `--load_in_4bit` | ~75% model weights | -10% to -15% | Memory-constrained GPUs |
| **LoRA** | `--lora_rank 8` | ~99% trainable params | +10% to +20% | Fine-tuning only |
| **Adam Offload** | `--adam_offload` | Optimizer to CPU | -30% to -50% | Severe OOM issues |
| **Packing Samples** | `--packing_samples` | Remove padding | +20% to +40% | Variable sequence lengths |
| **RingAttention** | `--ring_attn_size 2` | Sequence sharding | -15% to -25% | Long contexts (>8k tokens) |
| **Overlap Comm** | `--overlap_comm` | None (speeds up ZeRO) | +5% to +10% | Sufficient GPU memory |

**Sources:** `[openrlhf/utils/deepspeed/deepspeed_utils.py:7-68]()`, `[openrlhf/utils/deepspeed/deepspeed.py:119-138]()`

---

## Gradient Checkpointing

Gradient checkpointing (also called activation checkpointing) reduces memory consumption during the forward pass by trading computation for memory. Instead of storing all intermediate activations for the backward pass, checkpointing recomputes them on-the-fly during backpropagation.

### Implementation

The `Actor` class `[openrlhf/models/actor.py:76-94]()` and `get_llm_for_sequence_regression` factory `[openrlhf/models/model.py:21-40]()` support gradient checkpointing by exposing the underlying transformer model's capabilities. In the sequence regression model factory, `model.config.use_cache` is explicitly set to `False` to ensure compatibility with training `[openrlhf/models/model.py:159-159]()`.

### Configuration

Enable gradient checkpointing with the `--gradient_checkpointing` flag in all training scripts. The implementation typically uses HuggingFace's `gradient_checkpointing_enable()` which can be configured via strategy settings.

### Memory Impact

- **Activation memory reduction:** 30-50% depending on model size.
- **Computation overhead:** 20-30% slower forward+backward pass.
- **Recommended:** Always enable for training, especially with large batch sizes or long sequences.

**Sources:** `[openrlhf/models/model.py:21-159]()`, `[openrlhf/models/actor.py:76-94]()`

---

## DeepSpeed ZeRO Stages

DeepSpeed's Zero Redundancy Optimizer (ZeRO) partitions model states (optimizer states, gradients, and parameters) across data-parallel ranks to reduce per-GPU memory footprint.

### Stage Configuration

Configure ZeRO stages using the `--zero_stage` argument. The `DeepspeedStrategy` class manages this via `self.stage` `[openrlhf/utils/deepspeed/deepspeed.py:57-57]()`.

| Stage | CLI Flag | Memory Reduction | Communication Overhead | Use Case |
|-------|----------|------------------|----------------------|----------|
| **Stage 1** | `--zero_stage 1` | ~4x optimizer memory | Low | Small models (<7B) |
| **Stage 2** | `--zero_stage 2` | ~4x optimizer + gradients | Medium | **Default** (7B-13B) |
| **Stage 3** | `--zero_stage 3` | Full model sharding | High | Large models (>13B) |

### ZeRO-3 Specific Features

When using ZeRO-3 (`--zero_stage 3`), OpenRLHF automatically:

1.  **Handles parameter gathering** during reward model initialization to ensure the value head is properly randomized across ranks `[openrlhf/models/model.py:164-170]()`.
2.  **Detects ZeRO-3 leaf modules** using `set_z3_leaf_modules()` to prevent prefetch issues in MoE (e.g., `SparseMoeBlock`) or Hybrid architectures (e.g., Qwen3.5) `[openrlhf/models/utils.py:10-61]()`.
3.  **Enables universal checkpoints** with `use_ds_universal_ckpt` for flexible loading `[openrlhf/utils/deepspeed/deepspeed_utils.py:59-61]()`.
4.  **Patches Weight Mapping** for ZeRO-3 via `_patch_zero3_weight_mapping()` to handle specific key renamings during weight loading `[openrlhf/models/actor.py:16-51]()`. This patch addresses an issue where `transformers.integrations.deepspeed._apply_weight_conversions_to_state_dict` might incorrectly handle weight mapping for ZeRO-3, especially when exact matches exist between `state_dict` and `model_state_dict` keys `[openrlhf/models/actor.py:39-43]()`.

### DeepSpeed Configuration Generation

The `get_train_ds_config()` function constructs the `zero_optimization` dictionary `[openrlhf/utils/deepspeed/deepspeed_utils.py:22-39]()`:

```python
zero_opt_dict = {
    "stage": stage,
    "offload_param": {"device": device},
    "offload_optimizer": {
        "device": "cpu" if adam_offload else "none",
        "pin_memory": True,
    },
    "zero_hpz_partition_size": zpg,
    # ...
}
```

**Sources:** `[openrlhf/utils/deepspeed/deepspeed.py:57-72]()`, `[openrlhf/utils/deepspeed/deepspeed_utils.py:7-75]()`, `[openrlhf/models/model.py:161-171]()`, `[openrlhf/models/utils.py:10-61]()`, `[openrlhf/models/actor.py:104-105]()`, `[openrlhf/models/actor.py:16-51]()`

---

## 4-bit Quantization (QLoRA)

4-bit quantization uses the `bitsandbytes` library to load model weights in NF4 (Normal Float 4-bit) format, reducing model memory by ~75%.

### Quantization Configuration

**Quantization Implementation Flow**
```mermaid
graph TB
    subgraph "Actor Initialization"
        Flag["--load_in_4bit flag"]
        BnB["BitsAndBytesConfig<br/>load_in_4bit=True<br/>bnb_4bit_quant_type=nf4<br/>bnb_4bit_use_double_quant=True<br/>bnb_4bit_compute_dtype=torch.bfloat16"]
        Init["AutoModelForCausalLM.from_pretrained()<br/>quantization_config=nf4_config"]
        Cast["Dtype casting after quantization<br/>LoraLayer->bf16, norms->fp32,<br/>lm_head/embed_tokens->bf16"]
    end
    
    Flag --> BnB
    BnB --> Init
    Init --> Cast
```

**Sources:** `[openrlhf/models/actor.py:115-124]()`, `[openrlhf/models/model.py:96-105]()`

### Implementation

Quantization is configured during model initialization in both `Actor` `[openrlhf/models/actor.py:115-124]()` and `get_llm_for_sequence_regression` `[openrlhf/models/model.py:96-105]()`:

```python
if load_in_4bit:
    assert param_dtype == "bf16", "we only support bnb_4bit_compute_dtype = bf16"
    nf4_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.bfloat16,
    )
```

### Type Casting for Mixed Precision

When using 4-bit quantization with LoRA, specific modules are cast to appropriate precisions for stability:
- **LoRA layers:** Cast to `torch.bfloat16` `[openrlhf/models/model.py:143-143]()`.
- **Normalization layers:** Cast to `torch.float32` `[openrlhf/models/model.py:145-145]()`.
- **LM head / embeddings:** Cast to `torch.bfloat16` `[openrlhf/models/model.py:146-148]()`.

**Sources:** `[openrlhf/models/actor.py:115-188]()`, `[openrlhf/models/model.py:96-149]()`

---

## LoRA (Low-Rank Adaptation)

LoRA reduces trainable parameters by adding low-rank adapter matrices to selected layers, enabling parameter-efficient fine-tuning with 99%+ memory reduction in optimizer states.

### Implementation

LoRA is implemented using the `peft` library. The `Actor` and sequence regression models initialize LoRA adapters if `lora_rank > 0`:

**Actor model:** `[openrlhf/models/actor.py:168-179]()`
```python
if lora_rank > 0:
    self.model.enable_input_require_grads()
    lora_config = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=lora_rank,
        lora_alpha=lora_alpha,
        target_modules=target_modules,
        lora_dropout=lora_dropout,
        bias="none",
    )
    self.model = get_peft_model(self.model, lora_config)
```

### Memory Savings

For a 7B parameter model with LoRA rank 8, optimizer states drop significantly, as only the low-rank matrices `A` and `B` require optimizer states. This allows training on consumer hardware where full fine-tuning would OOM.

**Sources:** `[openrlhf/models/actor.py:168-179]()`, `[openrlhf/models/model.py:129-138]()`

---

## Model and Optimizer Offloading

Offloading moves optimizer states and model parameters to CPU memory, freeing GPU memory at the cost of slower updates due to CPU-GPU data transfers.

### Adam Offload

Enable with `--adam_offload` to move Adam optimizer states (momentum and variance) to CPU. OpenRLHF switches from `FusedAdam` to `DeepSpeedCPUAdam` when enabled via the DeepSpeed config `[openrlhf/utils/deepspeed/deepspeed_utils.py:25-28]()`.

### State Offloading for Hybrid Engine

In multi-model RLHF (PPO), `offload_deepspeed_states` is used to free GPU memory during idle periods `[openrlhf/utils/deepspeed/deepspeed_utils.py:151-190]()`. This is particularly useful when vLLM and training engines share GPUs.

```python
model.optimizer.offload_states(
    include=offload_state_types,
    device=OffloadDeviceEnum.cpu,
    pin_memory=pin_memory,
    non_blocking=non_blocking,
)
```

**Reloading:** States are reloaded before the training step using `reload_deepspeed_states` `[openrlhf/utils/deepspeed/deepspeed_utils.py:192-211]()`.

**Sources:** `[openrlhf/utils/deepspeed/deepspeed.py:66-66]()`, `[openrlhf/utils/deepspeed/deepspeed_utils.py:151-211]()`

---

## Packing Samples

Packing samples removes padding tokens by concatenating multiple sequences into a single packed sequence, significantly reducing memory and computation on variable-length inputs.

### Implementation

Packing uses Flash Attention's variable-length sequence support. In `Actor`, the `packing_samples` flag is passed to the underlying model initialization `[openrlhf/models/actor.py:88-88]`. The sequence regression factory also supports this via the `packing_samples` argument `[openrlhf/models/model.py:37-37]()`.

When enabled, `unpad_and_slice_tensor` is used to process sequences efficiently before attention computation, avoiding redundant processing of padding tokens `[openrlhf/models/ring_attn_utils.py:13-13]()`.

**Sources:** `[openrlhf/models/actor.py:88-88]()`, `[openrlhf/models/model.py:37-37]`, `[openrlhf/models/ring_attn_utils.py:13-13]()`

---

## RingAttention for Long Sequences

RingAttention enables training on sequences longer than fit in a single GPU's memory by distributing the sequence dimension across multiple GPUs using ring-based communication.

### Implementation

OpenRLHF uses `init_device_mesh` to create a sequence parallel group (`sp`) `[openrlhf/utils/deepspeed/deepspeed.py:105-107]()`.

```python
self.ds_device_mesh = init_device_mesh(
    "cuda", (dp_size, self.ring_attn_size, self.ds_tensor_parallel_size), mesh_dim_names=("dp", "sp", "tp")
)
self.setup_ring_attn(self.ds_device_mesh)
```

The `setup_ring_attn` function substitutes the standard Flash Attention with `ring_flash_attn` via `substitute_hf_flash_attn` `[openrlhf/utils/deepspeed/deepspeed.py:118-134]()`.

**Sources:** `[openrlhf/utils/deepspeed/deepspeed.py:102-134]()`, `[openrlhf/models/ring_attn_utils.py:25-25]()`

---

## Summary of Memory Optimizations

| Strategy | Primary Code Entity | Role |
|----------|----------------|------|
| **ZeRO-3** | `DeepspeedStrategy` | Partitions model states across GPUs `[openrlhf/utils/deepspeed/deepspeed.py:57]()` |
| **4-bit** | `BitsAndBytesConfig` | Compresses weights to NF4 `[openrlhf/models/actor.py:117]()` |
| **LoRA** | `LoraConfig` | Adds low-rank trainable adapters `[openrlhf/models/actor.py:170]()` |
| **Packing** | `unpad_and_slice_tensor` | Removes padding tokens `[openrlhf/models/ring_attn_utils.py:13]()` |
| **Offload** | `offload_deepspeed_states` | Swaps states to CPU `[openrlhf/utils/deepspeed/deepspeed_utils.py:151]()` |
| **Ring** | `substitute_hf_flash_attn` | Parallelizes attention over sequence `[openrlhf/utils/deepspeed/deepspeed.py:131]()` |

**Sources:** `[openrlhf/models/actor.py:54-197]()`, `[openrlhf/utils/deepspeed/deepspeed.py:37-140]`, `[openrlhf/utils/deepspeed/deepspeed_utils.py:7-144]()`

---

# Page: Performance Tuning Guide

# Performance Tuning Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/models/ring_attn_utils.py](openrlhf/models/ring_attn_utils.py)
- [openrlhf/trainer/ray/vllm_engine.py](openrlhf/trainer/ray/vllm_engine.py)
- [openrlhf/trainer/ray/vllm_worker_wrap.py](openrlhf/trainer/ray/vllm_worker_wrap.py)
- [openrlhf/utils/distributed_util.py](openrlhf/utils/distributed_util.py)
- [openrlhf/utils/seqlen_balancing.py](openrlhf/utils/seqlen_balancing.py)

</details>





This guide provides technical details and best practices for maximizing training throughput and minimizing GPU memory usage in OpenRLHF. It covers resource allocation strategies, batch size tuning, vLLM optimization, and hybrid engine configuration for distributed training.

---

## Overview of Performance Characteristics

OpenRLHF's distributed PPO training alternates between two compute-intensive phases:

1. **Generation Phase (80% of time)**: vLLM engines generate rollout samples.
2. **Training Phase (20% of time)**: DeepSpeed updates Actor and Critic models.

The key to performance is maximizing GPU utilization during both phases while avoiding memory bottlenecks through efficient model placement and synchronization.

### Performance Bottleneck Diagram

```mermaid
graph TB
    subgraph "Generation_Phase_vLLM" ["Generation Phase"]
        LLMRayActor["RolloutRayActor (vllm_engine.py)"]
        vLLM["vLLM AsyncLLMEngine"]
        GenBottleneck["Bottleneck: GPU Idle Time / KV Cache"]
        LLMRayActor --> vLLM
        vLLM --> GenBottleneck
    end
    
    subgraph "Training_Phase_DeepSpeed" ["Training Phase"]
        Actor["ActorPPOTrainer (actor_ppo_trainer.py)"]
        Critic["CriticPPOTrainer (critic_ppo_trainer.py)"]
        TrainBottleneck["Bottleneck: Memory & Communication"]
        Actor --> TrainBottleneck
        Critic --> TrainBottleneck
    end
    
    GenBottleneck -.->|"update_weight_cuda_ipc"| Actor
    Actor -.->|"generate_responses"| LLMRayActor
    
    subgraph "Key_Metrics" ["Key Metrics"]
        ThroughputMetric["samples/sec"]
        MemoryMetric["GPU Memory %"]
        UtilizationMetric["GPU Utilization %"]
    end
```

**Sources:** [openrlhf/trainer/ray/vllm_engine.py:34-64](), [openrlhf/trainer/ray/vllm_engine.py:121-125]()

---

## Resource Allocation Strategy

### Recommended GPU Distribution

The optimal resource allocation typically follows a **1:1:1 ratio** for vLLM, Actor, and Critic. OpenRLHF uses Ray placement groups to ensure that bundles placed on the same node are grouped together for optimal communication.

| Component | GPUs | Purpose | Memory Profile |
|-----------|------|---------|----------------|
| **vLLM Engines** | 33% | Fast generation with PagedAttention | High during generation |
| **Actor Model** | 33% | Policy training with DeepSpeed ZeRO | High during training |
| **Critic Model** | 33% | Value training with DeepSpeed ZeRO | High during training |
| **Reward Model** | Colocated | Frozen inference only | Low (can share) |
| **Reference Model** | Colocated | Frozen inference only | Low (can share) |

### Colocation and Sleep Mode

OpenRLHF supports model colocation to save GPU memory. When models are colocated, the framework uses a "Sleep/Wake" mechanism to manage GPU memory contention.

- **vLLM Sleep**: `RolloutRayActor.sleep(level=1)` pauses the vLLM engine and can release KV cache [openrlhf/trainer/ray/vllm_engine.py:136-138]().
- **vLLM Wake**: `RolloutRayActor.wake_up(tags=["weights", "kv_cache"])` reloads weights or KV cache into GPU memory [openrlhf/trainer/ray/vllm_engine.py:139-152]().
- **Generation Control**: `pause_generation()` and `resume_generation()` provide finer control over the engine state [openrlhf/trainer/ray/vllm_engine.py:130-134]().

**Colocation Strategy Diagram**

```mermaid
graph LR
    subgraph "Standard_Engine" ["Standard Engine"]
        ActorGPU["Actor GPU"]
        vLLMGPU["vLLM GPU"]
    end
    
    subgraph "Hybrid_Engine_Colocated" ["Hybrid Engine (Colocated)"]
        SharedGPU["Shared GPU"]
        DS_Model["DeepSpeed Model"]
        VLLM_Engine["vLLM Engine"]
        
        SharedGPU --> DS_Model
        SharedGPU --> VLLM_Engine
        
        DS_Model -- "sleep()" --> VLLM_Engine
        VLLM_Engine -- "wake_up()" --> DS_Model
    end
```

**Sources:** [openrlhf/trainer/ray/vllm_engine.py:130-152]()

---

## Throughput Optimization

### Sample Packing and Sequence Balancing

Sample packing concatenates multiple sequences into a single batch, maximizing GPU utilization by eliminating padding waste. OpenRLHF integrates this with Flash Attention 2 and Ring Attention. To maintain high throughput across distributed ranks, OpenRLHF employs sequence length balancing algorithms.

**Key Implementation Details:**
- **Sequence Length Balancing**: The `get_seqlen_balanced_partitions` function uses algorithms like Karmarkar-Karp or Greedy Partition to distribute sequences across DP ranks such that the sum of sequence lengths is balanced [openrlhf/utils/seqlen_balancing.py:153-168]().
- **Karmarkar-Karp**: Implements the largest differencing method for multi-way number partitioning to minimize the "spread" (difference between max and min partition sums) [openrlhf/utils/seqlen_balancing.py:24-130]().
- **Unpadding**: `unpad_and_slice_tensor` removes padding and unpads sequences from `(batch, seqlen)` to `(1, total_seqs)` for Ring Attention [openrlhf/models/ring_attn_utils.py:103-148]().

**Sources:** [openrlhf/models/ring_attn_utils.py:103-148](), [openrlhf/utils/seqlen_balancing.py:24-130](), [openrlhf/utils/seqlen_balancing.py:153-168]()

### Ring Attention for Long Context

Ring Attention enables training with sequence lengths beyond single-GPU memory limits by splitting the sequence across multiple GPUs in a "ring" communication pattern.

**Key Functions:**
- `set_ring_attn_group`: Initializes the distributed group for ring attention [openrlhf/models/ring_attn_utils.py:23-26]().
- `get_tensor_in_current_ring_attn_rank`: Deals with padding and slices the input tensor for the specific rank in the ring group [openrlhf/models/ring_attn_utils.py:72-100]().
- `update_ring_attn_params`: Passes calculated `cu_seqlens` to the underlying `ring_flash_attn` implementation [openrlhf/models/ring_attn_utils.py:57-70]().
- `gather_and_pad_tensor`: Reconstructs the full sequence from ring ranks after computation [openrlhf/models/ring_attn_utils.py:151-168]() (and subsequent lines).

**Sources:** [openrlhf/models/ring_attn_utils.py:23-26](), [openrlhf/models/ring_attn_utils.py:57-100](), [openrlhf/models/ring_attn_utils.py:151-168]()

---

## vLLM Optimization

### Weight Synchronization

OpenRLHF implements high-speed weight synchronization between the training Actor (DeepSpeed) and the inference Actor (vLLM).

1.  **Collective RPC**: The `RolloutRayActor` uses `collective_rpc` to invoke weight update methods across the vLLM worker group [openrlhf/trainer/ray/vllm_engine.py:115-119]().
2.  **CUDA IPC**: Uses `update_weight_cuda_ipc` to share weights via shared memory handles on the same node, avoiding explicit copies [openrlhf/trainer/ray/vllm_engine.py:121-125](). The `WorkerWrap` class handles the actual CUDA IPC mechanism by mapping shared memory handles to local tensors based on the physical GPU ID [openrlhf/trainer/ray/vllm_worker_wrap.py:53-68]().
3.  **Multi-Modal Support**: The `generate` method handles multi-modal data by deduping media tokens using `dedup_media_tokens` before passing them to vLLM's processor [openrlhf/trainer/ray/vllm_engine.py:153-162]().
4.  **Worker Wrapping**: The `WorkerWrap` class in `vllm_worker_wrap.py` provides the actual implementation for receiving weights via `collective.broadcast` (for Ray collective) or `stateless_init_process_group` (for PyTorch DDP) [openrlhf/trainer/ray/vllm_worker_wrap.py:1-70](). The `stateless_init_process_group` function uses `vllm.distributed.utils.StatelessProcessGroup` and `vllm.distributed.device_communicators.pynccl.PyNcclCommunicator` to create a process group independent of the global PyTorch process group [openrlhf/utils/distributed_util.py:13-26]().

**Weight Update Data Flow**

```mermaid
sequenceDiagram
    participant Actor as ActorPPOTrainer
    participant Engine as RolloutRayActor
    participant Worker as WorkerWrap (vllm_worker_wrap.py)
    participant vLLM as vLLM ModelRunner
    
    Actor->>Engine: update_weight_cuda_ipc(name, dtype, shape, ipc_handles)
    Engine->>Worker: collective_rpc("update_weight_cuda_ipc", args)
    Worker->>Worker: get_physical_gpu_id()
    Worker->>Worker: Map IPC handles to local tensors
    Worker->>vLLM: load_weights(weights=[(name, weight)])
    Worker-->>Engine: Weight update complete
```

**Sources:** [openrlhf/trainer/ray/vllm_engine.py:115-125](), [openrlhf/trainer/ray/vllm_engine.py:153-162](), [openrlhf/trainer/ray/vllm_worker_wrap.py:1-70](), [openrlhf/utils/distributed_util.py:13-26]()

### Prefix Caching and Determinism

-   **Prefix Caching**: Controlled via `reset_prefix_cache()`, allowing vLLM to reuse prompt KV caches across multiple samples [openrlhf/trainer/ray/vllm_engine.py:127-128]().
-   **Full Determinism**: When enabled, OpenRLHF disables vLLM V1 multiprocessing (`VLLM_ENABLE_V1_MULTIPROCESSING=0`) to ensure reproducible results [openrlhf/trainer/ray/vllm_engine.py:98-100]().
-   **V1 Engine**: OpenRLHF defaults to `VLLM_USE_V1=1` for improved performance.
-   **Version Requirements**: Requires vLLM > 0.8.5 for streaming support [openrlhf/trainer/ray/vllm_engine.py:90-93]().

**Sources:** [openrlhf/trainer/ray/vllm_engine.py:90-100](), [openrlhf/trainer/ray/vllm_engine.py:127-128]()

---

## Performance Tuning Checklist

### Maximum Throughput Config

| Optimization | Flag / Implementation | Purpose |
|--------------|-----------------------|---------|
| **Flash Attention** | `flash_attention_2` | Fast attention computation |
| **Ring Attention** | `ring_attn_size > 1` | Handle long sequences [openrlhf/models/ring_attn_utils.py:23-26]() |
| **CUDA IPC Sync** | `update_weight_cuda_ipc` | Zero-copy weight transfer [openrlhf/trainer/ray/vllm_engine.py:121-125]() |
| **V1 Engine** | `VLLM_USE_V1=1` | Use vLLM V1 engine for performance |
| **Seqlen Balancing** | `karmarkar_karp` | Reduce DP rank idling [openrlhf/utils/seqlen_balancing.py:24-130]() |
| **Prefix Caching** | `reset_prefix_cache` | Reuse KV cache for common prefixes [openrlhf/trainer/ray/vllm_engine.py:127-128]() |

**Sources:** [openrlhf/trainer/ray/vllm_engine.py:121-128](), [openrlhf/utils/seqlen_balancing.py:24-130](), [openrlhf/models/ring_attn_utils.py:23-26]()

---

# Page: Deployment and Infrastructure Setup

# Deployment and Infrastructure Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dockerfile/Dockerfile](dockerfile/Dockerfile)
- [dockerfile/docker-entrypoint.sh](dockerfile/docker-entrypoint.sh)
- [examples/scripts/docker_run.sh](examples/scripts/docker_run.sh)
- [examples/scripts/train_nonrl_slurm.sh](examples/scripts/train_nonrl_slurm.sh)
- [examples/scripts/train_ppo_ray_slurm.sh](examples/scripts/train_ppo_ray_slurm.sh)

</details>



This document provides technical guidance for deploying OpenRLHF in production environments, covering containerization, cluster configuration, networking, and SLURM integration. It focuses on the infrastructure requirements and setup procedures for running distributed RLHF training at scale using Docker and SLURM.

For memory optimization techniques and performance tuning, see [9.1 Memory Optimization Strategies]() and [9.2 Performance Tuning Guide](). For details on Ray-based distributed training, see [4.5 Ray-based Distributed Orchestration]().

---

## Container Deployment

### Docker Setup

OpenRLHF supports containerized deployment using Docker. The recommended approach uses a base image with pre-configured CUDA libraries and high-performance kernels.

**Base Image and Build Configuration**

The framework utilizes the NVIDIA PyTorch base image specified in `dockerfile/Dockerfile`:
```dockerfile
FROM nvcr.io/nvidia/pytorch:26.03-py3
```
[dockerfile/Dockerfile:1-1]()

The `Dockerfile` performs several critical setup steps:
1. **System Dependencies**: Installs `gosu`, `sudo`, `build-essential`, and various development libraries required for compiling kernels [dockerfile/Dockerfile:5-16]().
2. **Package Management**: Uninstalls conflicting versions of packages like `flash_attn` and `vllm` before installing exact target versions [dockerfile/Dockerfile:17-19]().
3. **vLLM Integration**: Installs `vllm==0.29.0`, `deepspeed==0.19.5`, and `transformers==5.15.0` to ensure compatibility with the inference acceleration engine and distributed training backends [dockerfile/Dockerfile:19-19]().
4. **Flash Attention**: Installs `flash-attn==2.8.3` built against the specific PyTorch version in the container to avoid binary incompatibilities, using `MAX_JOBS=8` to manage compile-time memory usage [dockerfile/Dockerfile:20-22]().

**Runtime Execution**

The container must be started with the NVIDIA runtime to access GPUs. The `examples/scripts/docker_run.sh` script provides a template for launching the development environment:

```bash
docker run --runtime=nvidia -it --rm --shm-size="10g" --cap-add=SYS_ADMIN \
	-v $PROJECT_PATH:/openrlhf -v  $HOME/.cache:/root/.cache -v  $HOME/.bash_history2:/root/.bash_history \
	$IMAGE_NAME bash
```
[examples/scripts/docker_run.sh:6-8]()

**Container Configuration Parameters**

| Parameter | Purpose | Recommended Value |
|-----------|---------|-------------------|
| `--runtime=nvidia` | Enable GPU access | Required |
| `--shm-size` | Shared memory for multi-process training | `10g` minimum [examples/scripts/docker_run.sh:6-6]() |
| `--cap-add=SYS_ADMIN` | Required for distributed features and NCCL profiling | `SYS_ADMIN` [examples/scripts/docker_run.sh:6-6]() |
| Volume mounts | Persistent storage for code/cache/data | See below |

**Container Volume Mount Architecture**

```mermaid
graph TB
    subgraph HostSystem["Host System"]
        ProjectDir["$PROJECT_PATH"]
        CacheDir["$HOME/.cache"]
        HistoryDir["$HOME/.bash_history2"]
    end
    
    subgraph Container["Docker Container"]
        ContainerCode["/openrlhf"]
        ContainerCache["/root/.cache"]
        ContainerHistory["/root/.bash_history"]
    end
    
    ProjectDir -->|"Volume Mount"| ContainerCode
    CacheDir -->|"Volume Mount"| ContainerCache
    HistoryDir -->|"Volume Mount"| ContainerHistory
    
    ContainerCode --> TrainingScripts["examples/scripts/"]
    ContainerCode --> OpenRLHFSource["openrlhf/"]
    ContainerCache --> HFModels["HuggingFace Models"]
    ContainerCache --> HFDatasets["HuggingFace Datasets"]
```

Sources: [dockerfile/Dockerfile:1-27](), [examples/scripts/docker_run.sh:1-8]()

---

## Package Building and Distribution

OpenRLHF can be installed from source or distributed as a package. In multi-node SLURM environments, it is common to install the package at runtime across all nodes.

**Runtime Installation in Clusters**
When submitting jobs via SLURM, the framework is often installed dynamically within the container to ensure the latest local changes are applied:
```bash
srun ... bash -c "cd /openrlhf; pip install . ; torchrun ..."
```
[examples/scripts/train_nonrl_slurm.sh:38-38]()

For Ray-based jobs, the `requirements.txt` is passed to the Ray job submitter to synchronize the environment across the cluster:
```bash
ray job submit --address=http://localhost:8265 \
    --runtime-env-json='{"working_dir": "/openrlhf", "pip": "/openrlhf/requirements.txt"}'
```
[examples/scripts/train_ppo_ray_slurm.sh:56-57]()

Sources: [examples/scripts/train_nonrl_slurm.sh:38-38](), [examples/scripts/train_ppo_ray_slurm.sh:55-57]()

---

## SLURM Integration

OpenRLHF provides specialized job scripts for both Ray-based PPO training and standard distributed training (SFT, RM, DPO).

### PPO Training on SLURM (Ray Cluster)

Distributed PPO requires a running Ray cluster. The `examples/scripts/train_ppo_ray_slurm.sh` script automates the creation of a Ray cluster across SLURM nodes.

**Cluster Initialization Sequence:**
1. **Head Node**: Identifies the first node in the SLURM allocation (`nodes_array[0]`) and starts the Ray head process on port `6379` [examples/scripts/train_ppo_ray_slurm.sh:24-37]().
2. **Worker Nodes**: Iterates through the remaining nodes and connects them to the head node's IP using `ray start --address $ip_head` [examples/scripts/train_ppo_ray_slurm.sh:41-48]().
3. **Job Submission**: Submits the `openrlhf.cli.train_ppo_ray` task to the local Ray dashboard at `http://localhost:8265` [examples/scripts/train_ppo_ray_slurm.sh:54-58]().

**Resource Allocation Example:**
The script configures specific node and GPU counts for each model component (Actor, Critic, Reward, Reference) to optimize placement [examples/scripts/train_ppo_ray_slurm.sh:59-66]().

### Non-Ray Training on SLURM

For SFT, RM, and DPO, `torchrun` is used. The script `examples/scripts/train_nonrl_slurm.sh` manages the distributed environment variables.

**Master Address Configuration**
The script determines the master node and port for the PyTorch distributed backend:
```bash
export MASTER_ADDR=$(scontrol show hostnames $SLURM_JOB_NODELIST | head -n 1)
export MASTER_PORT=9901
```
[examples/scripts/train_nonrl_slurm.sh:33-34]()

**Execution via torchrun**
The `srun` command executes `torchrun` on every node, passing the rank (`SLURM_PROCID`) and node count (`SLURM_NNODES`):
```bash
torchrun \
--nproc_per_node $GPUS_PER_NODE --nnodes $SLURM_NNODES --node_rank $SLURM_PROCID \
--master_addr $MASTER_ADDR --master_port $MASTER_PORT -m ${training_commands}
```
[examples/scripts/train_nonrl_slurm.sh:38-40]()

### SLURM Deployment Architecture

The following diagram bridges the natural language concepts of SLURM resource allocation and node orchestration to the underlying code entities and entrypoints.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["System Allocation Concepts"]
        HeadNodeConcept["SLURM Head Node Allocation"]
        WorkerNodeConcept["SLURM Worker Node Allocation"]
    end

    subgraph CodeEntitySpace["Code Entities and Scripts"]
        SlurmPpoScript["examples/scripts/train_ppo_ray_slurm.sh"]
        SlurmNonRLExec["examples/scripts/train_nonrl_slurm.sh"]
        RayHeadProc["ray start --head"]
        RayWorkerProc["ray start --address"]
        TrainCliModule["openrlhf.cli.train_ppo_ray"]
    end

    HeadNodeConcept --> SlurmPpoScript
    WorkerNodeConcept --> SlurmPpoScript
    HeadNodeConcept --> SlurmNonRLExec

    SlurmPpoScript --> RayHeadProc
    SlurmPpoScript --> RayWorkerProc
    SlurmPpoScript --> TrainCliModule
    SlurmNonRLExec --> TorchrunExec["torchrun"]
```

Sources: [examples/scripts/train_ppo_ray_slurm.sh:1-96](), [examples/scripts/train_nonrl_slurm.sh:1-42]()

---

## Production Considerations

### Reward Model Serving

In production, Reward Models can be deployed as standalone inference services using the `openrlhf.cli.serve_rm` entrypoint.

**Infrastructure Component Mapping**

The following diagram maps infrastructure deployment commands and scripts to their corresponding code modules in the OpenRLHF codebase, bridging the natural language deployment description to precise code symbols.

```mermaid
graph LR
    subgraph NaturalLanguageDeployment["Deployment Operations"]
        ServeRmOp["Reward Model Remote Serving"]
        PpoRayClusterOp["Distributed PPO Ray Cluster"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ServeRmCli["openrlhf.cli.serve_rm"]
        TrainPpoRayCli["openrlhf.cli.train_ppo_ray"]
        DockerFileRef["dockerfile/Dockerfile"]
    end

    ServeRmOp --> ServeRmCli
    PpoRayClusterOp --> TrainPpoRayCli
    DockerFileRef --> BaseImageUsage["nvcr.io/nvidia/pytorch:26.03-py3"]
```

### Weight Synchronization Backend
For PPO training, weight synchronization between training actors and vLLM inference engines can use `nccl` for maximum performance:
```bash
--vllm.sync_backend nccl
```
[examples/scripts/train_ppo_ray_slurm.sh:92-92]()

### Model Colocation
To maximize GPU utilization in multi-node setups, models can be colocated on the same GPUs using specific configuration flags:
- `--train.colocate_critic_reward`: Places Critic and Reward models on the same set of GPUs [examples/scripts/train_ppo_ray_slurm.sh:69-69]().
- `--train.colocate_actor_ref`: Places Actor and Reference models on the same set of GPUs [examples/scripts/train_ppo_ray_slurm.sh:70-70]().

### Inference Acceleration
The PPO script enables high-performance inference via vLLM with tensor parallelism:
- `--vllm.num_engines 4`: Number of vLLM engines to spawn [examples/scripts/train_ppo_ray_slurm.sh:67-67]().
- `--vllm.tensor_parallel_size 2`: Tensor parallel size for inference engines [examples/scripts/train_ppo_ray_slurm.sh:68-68]().

Sources: [examples/scripts/train_ppo_ray_slurm.sh:67-92](), [dockerfile/Dockerfile:1-27]()

---

# Page: Testing and Continuous Integration

# Testing and Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [openrlhf/utils/distributed_sampler.py](openrlhf/utils/distributed_sampler.py)
- [openrlhf/utils/logging_utils.py](openrlhf/utils/logging_utils.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_ray_env_vars.py](tests/test_ray_env_vars.py)

</details>



## Purpose and Scope

This section documents the testing suite (`tests/`), continuous integration (CI) workflows, code quality enforcement via pre-commit hooks, and contribution workflows in OpenRLHF. The testing infrastructure is designed to validate distributed execution logic, experience generation, Ray environment variable propagation, and reinforcement learning trainer synchronization without requiring full multi-node GPU hardware for unit tests.

---

## 1. The `tests/` Suite Architecture

The OpenRLHF test suite verifies isolated components such as Ray environment configurations, experience buffer balancing, and PPO trainer lifecycle handling.

### Ray Environment Variable Tests (`test_ray_env_vars.py`)
`[tests/test_ray_env_vars.py:1-191]()` validates that user-specified runtime environment variables passed to Ray (via launcher scripts) are respected and not overwritten by hardcoded defaults. It mocks the `ray` module and verifies variables such as `NCCL_DEBUG`, `TOKENIZERS_PARALLELISM`, and `RAY_ENABLE_ZERO_COPY_TORCH_TENSORS`. The `_mock_ray_module` fixture `[tests/test_ray_env_vars.py:17-57]()` injects a fake `ray` module into `sys.modules` to allow `import ray` to succeed without a Ray installation. The `_ensure_fake_modules` function `[tests/test_ray_env_vars.py:59-78]()` further mocks heavy dependencies like `torch`, `deepspeed`, and `vllm` within the `openrlhf.trainer.ray` subtree. The `_get_ray_init_env_vars` function `[tests/test_ray_env_vars.py:88-124]()` calls the `train` function with a mocked Ray and returns the `env_vars` passed to `ray.init()`.

#### Ray Environment Variable Test Flow
```mermaid
graph TD
    subgraph "Test Execution"
        A["pytest.fixture(_mock_ray_module)"] --> B["Injects fake 'ray' module into sys.modules"]
        B --> C["_ensure_fake_modules()"]
        C --> D["Mocks 'openrlhf.trainer.ray.*' dependencies"]
        D --> E["_reload_train_module()"]
        E --> F["Loads 'openrlhf.cli.train_ppo_ray'"]
        F --> G["_get_ray_init_env_vars(env_overrides)"]
        G --> H["Patches os.environ with env_overrides"]
        H --> I["Calls mod.train(MagicMock())"]
        I --> J["Mocks ray.init() to raise SystemExit"]
        J --> K["Captures kwargs['runtime_env']['env_vars'] from ray.init() call"]
    end

    subgraph "Test Cases"
        L["TestRayEnvVarsDefaults"] --> M["Verifies default values for NCCL_DEBUG, TOKENIZERS_PARALLELISM, RAY_ENABLE_ZERO_COPY_TORCH_TENSORS when not set by user"]
        N["TestRayEnvVarsUserOverride"] --> O["Verifies user-set values for NCCL_DEBUG, TOKENIZERS_PARALLELISM, RAY_ENABLE_ZERO_COPY_TORCH_TENSORS are preserved"]
    end

    K --> M
    K --> O
```
Sources: `[tests/test_ray_env_vars.py:1-191]()`

### Experience Buffer Balancing (`test_experience.py`)
`[tests/test_experience.py:44-74]()` tests `balance_experiences` from `openrlhf.trainer.ppo_utils.experience`, ensuring that generated rollout sequences of varying lengths are correctly partitioned and balanced across tensor-parallel and data-parallel replicas.

#### Experience Balancing Code Entity Space
```mermaid
graph TD
Title["Experience Balancing Code Entity Space"]
A["_make_experience"] -->|Generates Rollouts| B["Experience"]
B -->|Input List| C["balance_experiences"]
C -->|Partitions Batches| D["Processed Batches"]
```
Sources: `[tests/test_experience.py:44-74]()`

### PPO Trainer Synchronization (`test_ppo_trainer.py`)
`[tests/test_ppo_trainer.py:21-118]()` tests `PPOTrainer` execution loops, specifically verifying how exhausted rollout generators and non-empty terminal results are handled during synchronous training steps (`fit()`).

Sources: `[tests/test_ppo_trainer.py:21-118]()`

---

## 2. Continuous Integration & GitHub Actions

Automated building, packaging, and publishing are managed through GitHub Actions workflows.

### Python Package Workflow (`python-package.yml`)
`[.github/workflows/python-package.yml:1-56]()` defines the `python-package.yml` workflow. It triggers on GitHub releases or manual workflow dispatches (`workflow_dispatch`), building wheel distributions across multiple Python versions (3.10, 3.11, 3.12) with CUDA 12.8 support on `ubuntu-24.04` runners, and uploading them to PyPI via Twine.

#### GitHub Actions CI/CD Pipeline
```mermaid
graph TD
Title["GitHub Actions CI/CD Pipeline"]
A["Release or Workflow Dispatch"] -->|Triggers| B["build-and-publish Job"]
B -->|Sets up Python & CUDA| C["Build Package setup.py"]
C -->|Generates Wheel| D["Twine Upload PyPI"]
```
Sources: `[.github/workflows/python-package.yml:1-56]()`

---

## 3. Pre-commit Hooks and Code Quality

OpenRLHF enforces strict formatting, linting, and security checks using pre-commit hooks.

### Configuration (`.pre-commit-config.yaml`)
`[.pre-commit-config.yaml:1-38]()` configures the pre-commit environment with standard code hygiene hooks:
*   `check-yaml`, `check-case-conflict`, `detect-private-key`, and `check-added-large-files` (`--maxkb=1000`) `[.pre-commit-config.yaml:10-19]()`.
*   `autoflake` for removing unused imports (`--remove-all-unused-imports`, `--in-place`) `[.pre-commit-config.yaml:20-25]()`.
*   `isort` for import sorting (`exclude: docs/`) `[.pre-commit-config.yaml:26-32]()`.
*   `black` for code formatting with `click==8.0.2` dependencies `[.pre-commit-config.yaml:33-38]()`.

Sources: `[.pre-commit-config.yaml:1-38]()`

---

## 4. Contribution Guidelines

OpenRLHF follows structured contribution protocols detailed in repository guidelines.

### Developer Workflow & Standards
*   Contributors must install pre-commit hooks locally (`pip install pre-commit` then `pre-commit install`) `[CONTRIBUTING.md:1-7]()`.
*   The project emphasizes a "simplicity-first" engineering standard, treating overly complex or unreadable code as a correctness bug.
*   Local verification before commits should include `python -m compileall -q openrlhf examples tests` and `python -m pytest -q`.

Sources: `[CONTRIBUTING.md:1-7]()`

---

# Page: Utilities and Helper Functions

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/python/math_reward_func.py](examples/python/math_reward_func.py)
- [openrlhf/utils/__init__.py](openrlhf/utils/__init__.py)
- [openrlhf/utils/math_utils.py](openrlhf/utils/math_utils.py)
- [openrlhf/utils/utils.py](openrlhf/utils/utils.py)

</details>



This page documents the utility modules and helper functions used throughout OpenRLHF. These utilities provide core functionality for data type conversion, tokenizer management, sequence manipulation, mathematical operations, logging, and distributed training setup.

For details on core utility functions, see [Core Utilities](#10.1). For Ray-specific and distributed helpers, see [Ray and Distributed Utilities](#10.2).

---

## Utility Module Organization

The following diagram illustrates how utility modules bridge the gap between high-level training requirements and low-level code execution, including support for Vision Language Models (VLM), mathematical verification, and distributed sampling.

### Utility Interaction Flow
```mermaid
graph TB
    subgraph "Core System Utilities [openrlhf/utils/utils.py]"
        DTypeConv["convert_to_torch_dtype()"]
        StratGet["get_strategy()"]
        TokGet["get_tokenizer()"]
        VLMCheck["is_vlm_model()"]
        SeqPad["zero_pad_sequences()"]
        PadRm["remove_pad_token()"]
    end
    
    subgraph "Math Verification [openrlhf/utils/math_utils.py]"
        ExtBox["extract_boxed_answer()"]
        GradeAns["grade_answer()"]
    end

    subgraph "Distributed & Data [openrlhf/utils/distributed_sampler.py]"
        DistSamp["DistributedSampler"]
    end

    subgraph "Logging & Config [openrlhf/utils/]"
        WandbL["WandbLogger"]
        HierCfg["hierarchize()"]
    end
    
    subgraph "Primary Consumers"
        ActorModel["Actor / PolicyModelActor"]
        Trainers["ActorPPOTrainer / SFTTrainer"]
        MathRew["reward_func (math_reward_func.py)"]
    end
    
    DTypeConv --> ActorModel
    TokGet --> ActorModel
    VLMCheck --> TokGet
    StratGet --> Trainers
    SeqPad --> ActorModel
    ExtBox --> MathRew
    GradeAns --> MathRew
    HierCfg --> StratGet
```
Sources: [openrlhf/utils/utils.py:1-122](), [openrlhf/utils/math_utils.py:1-217](), [openrlhf/utils/__init__.py:1-9](), [examples/python/math_reward_func.py:1-52]()

---

## Core Utilities Overview

The core utility module provides foundational functions for environment setup, type conversion, tokenizer configuration, and mathematical validation. For deep technical details, implementation notes, and comprehensive function signatures, see [Core Utilities](#10.1).

- **System Initialization & Tokenization**: Functions like `convert_to_torch_dtype`, `get_strategy`, and `get_tokenizer` standardize how models, precision settings, and tokenizers are instantiated across trainers [openrlhf/utils/utils.py:8-82](). Special handling for Vision Language Models (VLMs) is built directly into `is_vlm_model` and `get_tokenizer` [openrlhf/utils/utils.py:40-81]().
- **Mathematical Answer Grading**: Utilities such as `extract_boxed_answer` and `grade_answer` support rigorous mathematical evaluation in RLHF tasks by parsing LaTeX tags and employing `sympy` for symbolic equivalence checking [openrlhf/utils/math_utils.py:1-217](), [examples/python/math_reward_func.py:10-38]().
- **Tensor Manipulation & Loss Aggregation**: Functions like `zero_pad_sequences`, `remove_pad_token`, and loss aggregation helpers manage variable-length batches and proper per-optimizer-step loss normalization [openrlhf/utils/utils.py:93-122]().

Sources: [openrlhf/utils/utils.py:1-122](), [openrlhf/utils/math_utils.py:1-217](), [examples/python/math_reward_func.py:1-52]()

---

## Ray and Distributed Utilities Overview

OpenRLHF leverages Ray for distributed orchestration, managing actor placement, GPU visibility, and parallel rollout generation. For complete implementation details and configuration options, see [Ray and Distributed Utilities](#10.2).

- **Actor Initialization and Resource Management**: Base classes like `BaseDistributedActor` and `BaseModelActor` handle environment variable configuration (`MASTER_ADDR`, `MASTER_PORT`, rank assignments) and GPU allocation across cluster nodes.
- **Distributed Sampling and Balancing**: Custom samplers and sequence length balancing utilities ensure even workload distribution across data-parallel ranks and prevent out-of-memory errors during generation.

Sources: []()

---

# Page: Core Utilities

# Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [examples/python/math_reward_func.py](examples/python/math_reward_func.py)
- [openrlhf/models/loss.py](openrlhf/models/loss.py)
- [openrlhf/trainer/ppo_utils/replay_buffer.py](openrlhf/trainer/ppo_utils/replay_buffer.py)
- [openrlhf/utils/__init__.py](openrlhf/utils/__init__.py)
- [openrlhf/utils/config.py](openrlhf/utils/config.py)
- [openrlhf/utils/distributed_sampler.py](openrlhf/utils/distributed_sampler.py)
- [openrlhf/utils/logging_utils.py](openrlhf/utils/logging_utils.py)
- [openrlhf/utils/loss_utils.py](openrlhf/utils/loss_utils.py)
- [openrlhf/utils/math_utils.py](openrlhf/utils/math_utils.py)
- [openrlhf/utils/utils.py](openrlhf/utils/utils.py)
- [tests/test_loss_aggregation.py](tests/test_loss_aggregation.py)

</details>



## Purpose and Scope

This document covers the fundamental utility functions in OpenRLHF that provide common functionality across the training pipeline. These utilities handle data type conversions, tokenizer initialization, strategy creation, logging management, tensor manipulation, specialized mathematical evaluation, and loss aggregation. They are foundational building blocks used by all training methods, model classes, and dataset processors.

For model-specific utilities like KL divergence computation, reward calculation, and log probability operations, see **11. Glossary**. For dataset-specific preprocessing and chat template utilities, see **6.2. Chat Templates and Data Formatting**.

---

## System Context

The core utilities serve as the foundational layer that all other components depend on. The following diagram illustrates their position in the system architecture and how they are consumed by higher-level components:

### Core Utilities Dependency Map
```mermaid
graph TB
    subgraph "Core_Utilities_Layer" ["Core Utilities Layer"]
        Utils["openrlhf/utils/utils.py"]
        LoggingUtils["openrlhf/utils/logging_utils.py"]
        MathUtils["openrlhf/utils/math_utils.py"]
        LossUtils["openrlhf/utils/loss_utils.py"]
        ConfigUtils["openrlhf/utils/config.py"]
        
        DtypeConv["convert_to_torch_dtype()"]
        StrategyInit["get_strategy()"]
        TokenizerInit["get_tokenizer()"]
        PadOps["zero_pad_sequences()<br/>remove_pad_token()"]
        LogInit["init_logger()<br/>WandbLogger"]
        MathEval["extract_boxed_answer()<br/>grade_answer()"]
        LossAgg["get_loss_batch_info()<br/>iter_grad_accum_global_norm()"]
        ConfigHelper["hierarchize()"]
    end
    
    subgraph "Training_Framework_Layer" ["Training Framework Layer"]
        SFTTrainer["SFTTrainer"]
        RMTrainer["RewardModelTrainer"]
        DPOTrainer["DPOTrainer"]
        PPOTrainer["ActorPPOTrainer"]
    end
    
    subgraph "Model_Components_Layer" ["Model Components Layer"]
        Actor["Actor"]
        BaseModelActor["BaseModelActor"]
        ReferenceModelActor["ReferenceModelActor"]
    end
    
    subgraph "Data_Pipeline_Layer" ["Data Pipeline Layer"]
        Datasets["Dataset Classes"]
        DistSampler["DistributedSampler"]
    end
    
    Utils --> DtypeConv
    Utils --> StrategyInit
    Utils --> TokenizerInit
    Utils --> PadOps
    
    LoggingUtils --> LogInit
    MathUtils --> MathEval
    LossUtils --> LossAgg
    ConfigUtils --> ConfigHelper
    
    SFTTrainer --> StrategyInit
    SFTTrainer --> LogInit
    
    BaseModelActor --> TokenizerInit
    ReferenceModelActor --> TokenizerInit
    
    Datasets --> TokenizerInit
    Datasets --> DistSampler
    
    StrategyInit --> DeepspeedStrategy
```

**Sources:** [openrlhf/utils/utils.py:1-122](), [openrlhf/utils/logging_utils.py:1-138](), [openrlhf/utils/math_utils.py:1-425](), [openrlhf/utils/loss_utils.py:1-105](), [openrlhf/utils/config.py:1-26]()

---

## Data Type Conversion

### convert_to_torch_dtype

The `convert_to_torch_dtype` function converts string representations of floating-point data types to their corresponding `torch.dtype` objects. This is essential for configuring model precision throughout the training pipeline. [openrlhf/utils/utils.py:8-22]()

| String Parameter | `torch.dtype` | Use Case |
|-----------------|-------------|----------|
| `"bf16"` | `torch.bfloat16` | Training on A100/H100 GPUs with BF16 support |
| `"fp16"` | `torch.float16` | Training on older GPUs (V100) or mixed precision |

The function is used during model initialization to set the compute dtype for model weights and activations. When an invalid dtype string is provided, the function raises a `ValueError`. [openrlhf/utils/utils.py:21-22]()

**Sources:** [openrlhf/utils/utils.py:8-22]()

---

## Strategy and Tokenizer Initialization

### get_strategy

The `get_strategy` function creates a `DeepspeedStrategy` instance from command-line arguments. This strategy object encapsulates all distributed training configuration, including ZeRO optimization stages, batch sizes, gradient clipping, and random seed management. [openrlhf/utils/utils.py:25-37]()

**Key parameters extracted from args:** [openrlhf/utils/utils.py:28-36]()

| Parameter | Default | Description |
|-----------|---------|-------------|
| `seed` | 42 | Random seed for reproducibility |
| `full_determinism` | False | Enable fully deterministic operations |
| `max_norm` | 1.0 | Maximum gradient norm for clipping |
| `micro_train_batch_size` | 1 | Per-device batch size |
| `train_batch_size` | 128 | Global batch size across all devices |
| `zero_stage` | Required | DeepSpeed ZeRO optimization stage (0-3) |

**Sources:** [openrlhf/utils/utils.py:25-37]()

### get_tokenizer

The `get_tokenizer` function loads and configures a HuggingFace tokenizer or VLM processor. It handles multi-modal detection, padding side, and pad token synchronization. [openrlhf/utils/utils.py:51-81]()

**VLM Support**: The function uses `is_vlm_model` to check for `vision_config` in the model's configuration. If detected, it initializes an `AutoProcessor`, which wraps both the tokenizer and image processor. [openrlhf/utils/utils.py:40-49](), [openrlhf/utils/utils.py:54-59]()

**Key behaviors:**
1. **VLM Integration**: Downstream code detects VLMs via `hasattr(tokenizer, "image_processor")`. [openrlhf/utils/utils.py:57-58]()
2. **Left padding**: Default `padding_side="left"` is used for generation-heavy RLHF tasks. [openrlhf/utils/utils.py:51]()
3. **vLLM compatibility**: Explicit warning against `resize_token_embeddings` to avoid vocab mismatches with vLLM engines. [openrlhf/utils/utils.py:72-73]()

**Sources:** [openrlhf/utils/utils.py:40-81]()

---

## Token and Sequence Processing

### convert_token_to_id
Converts a string token to its ID. It asserts that the string encodes to exactly one token to avoid ambiguous mapping. [openrlhf/utils/utils.py:84-90]()

### zero_pad_sequences
Pads a list of tensors to the maximum length in the batch. [openrlhf/utils/utils.py:93-106]()
- **side**: `"left"` (common for input) or `"right"` (common for labels). [openrlhf/utils/utils.py:96]()
- **stack**: If `True`, uses `torch.stack` (returns `[B, S]`); if `False`, uses `torch.cat` (returns `[B*S]`). [openrlhf/utils/utils.py:103-106]()

### remove_pad_token
Extracts non-padding tokens from a batch using the `attention_mask`. Returns a list of tensors where each tensor represents a single sequence without padding. [openrlhf/utils/utils.py:109-122]()

**Sources:** [openrlhf/utils/utils.py:84-122]()

---

## Loss Aggregation and Configuration

### Loss Aggregation Utilities
The framework uses specific utilities to ensure loss normalization is consistent across distributed processes, especially when using dynamic batching or gradient accumulation.

- **aggregate_loss**: A general-purpose function to reduce per-token loss matrices into scalars. It supports two modes: `token_level_loss=True` (masked-sum / global token count) and `token_level_loss=False` (sum of per-sequence token-means / global sample count). [openrlhf/models/loss.py:11-40]()
- **get_loss_batch_info**: Computes metadata required for loss normalization. It calculates `batch_num_tokens` (sum of non-padding tokens across DP ranks) and `global_batch_size` (total number of sequences). [openrlhf/utils/loss_utils.py:15-51]()
- **iter_grad_accum_global_norm**: Groups micro-batches into windows matching DeepSpeed's gradient accumulation steps (GAS). It provides every micro-batch in a window with identical global normalizers. This ensures the loss is a true mean over the whole optimizer step rather than a mean of per-micro-batch means, which is critical when micro-batch token counts are uneven. [openrlhf/utils/loss_utils.py:80-105]()
- **_optimizer_step_loss_norm**: Internal helper that pre-compensates DeepSpeed's `1/gas` scaling by dividing the total token count by GAS before returning it to `aggregate_loss`. [openrlhf/utils/loss_utils.py:54-77]()

### Configuration Helper
- **hierarchize**: Converts a flat `argparse.Namespace` with dot-notated keys (e.g., `train.batch_size`) into a nested `SimpleNamespace`. This allows cleaner access like `args.train.batch_size` instead of `getattr(args, "train.batch_size")`. [openrlhf/utils/config.py:12-26]()

**Sources:** [openrlhf/models/loss.py:11-40](), [openrlhf/utils/loss_utils.py:15-105](), [openrlhf/utils/config.py:12-26](), [tests/test_loss_aggregation.py:42-50]()

---

## Mathematical Utilities

Specialized utilities for verifying mathematical reasoning, primarily used in math reward functions. [openrlhf/utils/math_utils.py:1-4]()

### Answer Extraction and Grading
- **extract_boxed_answer**: Extracts content within LaTeX `\boxed{}` tags from model responses. [openrlhf/utils/__init__.py:1](), [examples/python/math_reward_func.py:36]()
- **grade_answer**: Checks equivalence between predicted and ground-truth answers. It employs heavy normalization via `_strip_string` and `mathd_normalize_answer` to handle LaTeX formatting variations. [openrlhf/utils/math_utils.py:121-132]()
- **Symbolic Verification**: Uses `sympy` to parse expressions. Includes a `_SympyTimeout` mechanism to prevent infinite loops during parsing of complex/malformed expressions. [openrlhf/utils/math_utils.py:17-23](), [openrlhf/utils/math_utils.py:134-140]()

**Sources:** [openrlhf/utils/math_utils.py:1-425](), [examples/python/math_reward_func.py:1-52]()

---

## Logging Infrastructure

### logging_utils.py
OpenRLHF implements a robust logging system. [openrlhf/utils/logging_utils.py:1-3]()

1. **NewLineFormatter**: A custom formatter that aligns multi-line log messages by prefixing every newline with the standard log header. [openrlhf/utils/logging_utils.py:14-25]()
2. **init_logger**: Standardizes logger creation across different modules. [openrlhf/utils/logging_utils.py:53-59]()
3. **WandbLogger**: Manages Weights & Biases integration. It defines specific metrics for `train/` and `eval/` and supports logging a `samples_table` to visualize model generations and their associated rewards during training. [openrlhf/utils/logging_utils.py:62-109]()
4. **TensorboardLogger**: Provides a local alternative to Wandb using `torch.utils.tensorboard`. [openrlhf/utils/logging_utils.py:112-138]()

### Distributed Utilities

- **DistributedSampler**: A custom sampler for distributed data loading. It handles shuffling with a global seed and epoch-based offset. It also supports `consumed_samples`, allowing training to resume from a specific point in the dataset without repeating data. [openrlhf/utils/distributed_sampler.py:16-150]()

**Sources:** [openrlhf/utils/logging_utils.py:1-138](), [openrlhf/utils/distributed_sampler.py:16-150]()

---

## Usage Summary

### Core Utilities Usage
```mermaid
graph TD
    subgraph "Core Utilities"
        A[convert_to_torch_dtype]
        B[get_strategy]
        C[get_tokenizer]
        D[zero_pad_sequences]
        E[remove_pad_token]
        F[aggregate_loss]
        G[get_loss_batch_info]
        H[iter_grad_accum_global_norm]
        I[hierarchize]
        J[WandbLogger]
        K[TensorboardLogger]
        L[extract_boxed_answer]
        M[grade_answer]
        N[DistributedSampler]
    end

    subgraph "Consumers"
        P[CLI Entry Points]
        Q[BaseModelActor]
        R[SFTDataset]
        S[SFTLoss]
        T[PolicyLoss]
        U[DPOLoss]
        V[Trainer Classes]
        W[Command-line Argument Parsing]
        X[SFTTrainer]
        Y[PPOTrainer]
        Z[math_reward_func.py]
        AA[DataLoader]
        BB[NaiveReplayBuffer]
    end

    A --> P
    B --> P
    C --> Q
    C --> R
    D --> R
    E --> R
    F --> S
    F --> T
    F --> U
    G --> V
    G --> BB
    H --> V
    I --> W
    J --> X
    J --> Y
    K --> X
    K --> Y
    L --> Z
    M --> Z
    N --> AA
```

**Sources:** [openrlhf/utils/utils.py:1-122](), [openrlhf/utils/logging_utils.py:1-138](), [openrlhf/utils/loss_utils.py:1-105](), [openrlhf/utils/config.py:1-26](), [openrlhf/trainer/ppo_utils/replay_buffer.py:91-114](), [openrlhf/models/loss.py:11-18]()

---

# Page: Ray and Distributed Utilities

# Ray and Distributed Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/trainer/ray/utils.py](openrlhf/trainer/ray/utils.py)
- [openrlhf/trainer/ray/vllm_engine.py](openrlhf/trainer/ray/vllm_engine.py)
- [openrlhf/trainer/ray/vllm_worker_wrap.py](openrlhf/trainer/ray/vllm_worker_wrap.py)
- [openrlhf/utils/distributed_util.py](openrlhf/utils/distributed_util.py)
- [openrlhf/utils/seqlen_balancing.py](openrlhf/utils/seqlen_balancing.py)

</details>



## Purpose and Scope

This page documents the Ray-based distributed infrastructure and utilities that enable multi-node, multi-GPU RLHF training and inference in OpenRLHF. It covers bundle index management, GPU visibility control, stateless process group initialization for weight synchronization, distributed samplers, and sequence length balancing algorithms.

---

## GPU Visibility Control and Placement Group Helpers

OpenRLHF interacts closely with Ray placement groups and GPU device assignment. When running distributed training or inference engines like vLLM under Ray, standard environment manipulation may need overrides to prevent conflicts.

### Key Utilities in `openrlhf/trainer/ray/utils.py`

- **`get_bundle_indices(placement_group, index, length)`**: Addresses Ray placement group ordering issues by fetching the placement group table via `ray.util.placement_group_table(placement_group)` [openrlhf/trainer/ray/utils.py:7-10](), mapping node IDs to their assigned bundles [openrlhf/trainer/ray/utils.py:12-14](), and ensuring bundles placed on the same node are grouped contiguously [openrlhf/trainer/ray/utils.py:6-7]().
- **`ray_noset_visible_devices(env_vars=os.environ)`**: Checks a list of Ray experimental environment variables (`RAY_EXPERIMENTAL_NOSET_CUDA_VISIBLE_DEVICES`, `RAY_EXPERIMENTAL_NOSET_ROCR_VISIBLE_DEVICES`, etc.) to determine if Ray should skip auto-setting visible devices, allowing OpenRLHF or vLLM to manage device assignments directly [openrlhf/trainer/ray/utils.py:20-40]().
- **`get_physical_gpu_id()`**: Retrieves the physical UUID of the current CUDA device using `torch.cuda.get_device_properties(device).uuid`, which is required for CUDA IPC weight updates across processes with different virtual device mappings [openrlhf/trainer/ray/utils.py:43-48]().

Title: "GPU Visibility and Placement Group Resolution"
```mermaid
graph TD
    Start["RolloutRayActor.__init__()"] --> CheckBackend{"backend == 'ray'?"}
    CheckBackend -->|Yes| PopEnv["Pop CUDA/ROCR/HIP_VISIBLE_DEVICES"]
    CheckBackend -->|No| CheckNoSet["ray_noset_visible_devices()"]
    
    CheckNoSet -->|True| SetCUDA["CUDA_VISIBLE_DEVICES = str(ray.get_gpu_ids()[0])"]
    CheckNoSet -->|False| DefaultEnv["Use Default Ray Mapping"]
    
    PopEnv --> BundleCheck{"bundle_indices is not None?"}
    SetCUDA --> BundleCheck
    DefaultEnv --> BundleCheck
    
    BundleCheck -->|Yes| SetVLLMEnv["Set VLLM_RAY_PER_WORKER_GPUS & VLLM_RAY_BUNDLE_INDICES"]
    BundleCheck -->|No| Finish["Complete Device Configuration"]
    SetVLLMEnv --> Finish
```
Sources: [openrlhf/trainer/ray/vllm_engine.py:46-89](), [openrlhf/trainer/ray/utils.py:7-48]()

---

## Stateless Process Group Initialization and vLLM Weight Updates

To synchronize model weights efficiently between training actors (e.g., PyTorch/DeepSpeed actors) and inference actors (e.g., `RolloutRayActor` wrapping vLLM), OpenRLHF utilizes stateless process groups and NCCL communicators.

### Stateless Process Groups (`openrlhf/utils/distributed_util.py`)

- **`stateless_init_process_group(master_address, master_port, rank, world_size, device)`**: Uses vLLM's `StatelessProcessGroup` and `PyNcclCommunicator` to establish a direct data-plane NCCL communication channel between external training processes and vLLM workers without relying on the global PyTorch distributed process group [openrlhf/utils/distributed_util.py:13-26]().
- **`torch_dist_barrier_and_cuda_sync()`**: Executes a `torch.distributed.barrier()` followed by `torch.cuda.synchronize()` to ensure process-wide synchronization before or after distributed operations [openrlhf/utils/distributed_util.py:1-10]().

### vLLM Worker Wrapper (`openrlhf/trainer/ray/vllm_worker_wrap.py`)

The `WorkerWrap` class mixes into vLLM workers to handle dynamic weight updates:
- **`init_process_group`**: Initializes either a Ray collective group (`ray.util.collective`) or a stateless PyNCCL process group based on the `use_ray` flag [openrlhf/trainer/ray/vllm_worker_wrap.py:2-30](). This function is called by `RolloutRayActor.init_process_group` [openrlhf/trainer/ray/vllm_engine.py:107-113]().
- **`update_weight`**: Receives broadcasted tensor weights from rank 0 (actor model) and loads them directly into the vLLM model runner via `model_runner.model.load_weights()` [openrlhf/trainer/ray/vllm_worker_wrap.py:32-50](). This function is called by `RolloutRayActor.update_weight` [openrlhf/trainer/ray/vllm_engine.py:115-119]().
- **`update_weight_cuda_ipc`**: Performs zero-copy weight sharing using CUDA Inter-Process Communication (IPC) handles indexed by physical GPU IDs [openrlhf/trainer/ray/vllm_worker_wrap.py:52-70](). This function is called by `RolloutRayActor.update_weight_cuda_ipc` [openrlhf/trainer/ray/vllm_engine.py:121-125]().

Title: "Stateless Process Group and Weight Synchronization"
```mermaid
graph TD
    A[RolloutRayActor] --> B{init_process_group(..., use_ray)}
    B --> C{use_ray?}
    C -->|Yes| D[collective.init_collective_group]
    C -->|No| E[stateless_init_process_group]

    A --> F{update_weight(name, dtype, shape)}
    F --> G{_model_update_with_ray?}
    G -->|Yes| H[collective.broadcast]
    G -->|No| I[self._model_update_group.broadcast]
    H --> J[model_runner.model.load_weights]
    I --> J

    A --> K{update_weight_cuda_ipc(name, dtype, shape, ipc_handles)}
    K --> L[get_physical_gpu_id]
    L --> M[Retrieve IPC handle]
    M --> N[Construct weight tensor from IPC]
    N --> J
```
Sources: [openrlhf/utils/distributed_util.py:13-26](), [openrlhf/trainer/ray/vllm_worker_wrap.py:2-70](), [openrlhf/trainer/ray/vllm_engine.py:107-125]()

---

## Distributed Sampler

OpenRLHF implements a custom distributed sampler to partition training samples across data parallel ranks.

### Key Characteristics
- **Deterministic Shuffling**: Utilizes a `torch.Generator` initialized with `seed + epoch` to ensure synchronized shuffling across all ranks [openrlhf/utils/distributed_sampler.py:107-111]().
- **Epoch Management and Resuming**: Tracks `consumed_samples` to enable mid-epoch checkpoint resumption [openrlhf/utils/distributed_sampler.py:104](), [openrlhf/utils/distributed_sampler.py:130]().
- **Drop Last / Padding**: Supports dropping remainder samples or padding indices to ensure clean batch alignments [openrlhf/utils/distributed_sampler.py:115-125]().

Sources: [openrlhf/utils/distributed_sampler.py:16-150]()

---

## Sequence Length Balancing

To maximize computational throughput and avoid straggler ranks in distributed environments, OpenRLHF incorporates sequence length balancing algorithms adapted from `verl` [openrlhf/utils/seqlen_balancing.py:1-16].

### Algorithms

- **`karmarkar_karp(seqlen_list, k_partitions, equal_size)`**: Implements the Largest Differencing Method using a priority queue (`heapq`) of partition states to group sequences such that the sum of sequence lengths across $k$ partitions is tightly balanced [openrlhf/utils/seqlen_balancing.py:24-130]().
- **`greedy_partition(seqlen_list, k_partitions, equal_size)`**: A fast heuristic that assigns each sequence to the partition with the currently smallest total length sum, supporting an `equal_size` constraint via bias adjustment [openrlhf/utils/seqlen_balancing.py:133-150]().
- **`get_seqlen_balanced_partitions(seqlen_list, k_partitions, equal_size)`**: Public entrypoint that validates input constraints and dispatches to partitioning strategies, returning balanced index groupings for Data Parallel ranks and microbatches [openrlhf/utils/seqlen_balancing.py:153-180]().

Title: "Sequence Length Balancing Pipeline"
```mermaid
graph TD
    Input["seqlen_list, k_partitions, equal_size"] --> CheckLen["Assert len(seqlen_list) >= k_partitions"]
    CheckLen --> AlgoChoice{"Choose Partition Strategy"}
    
    AlgoChoice -->|Karmarkar-Karp| KK["karmarkar_karp()<br/>Heap-based Largest Differencing"]
    AlgoChoice -->|Greedy| GP["greedy_partition()<br/>Min-sum assignment"]
    
    KK --> Validate["_check_and_sort_partitions()"]
    GP --> Validate
    Validate --> Output["Partitioned Index Lists"]
```
Sources: [openrlhf/utils/seqlen_balancing.py:24-180]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [openrlhf/models/actor.py](openrlhf/models/actor.py)
- [openrlhf/models/model.py](openrlhf/models/model.py)
- [openrlhf/models/utils.py](openrlhf/models/utils.py)
- [openrlhf/trainer/ppo_utils/experience_maker.py](openrlhf/trainer/ppo_utils/experience_maker.py)
- [tests/test_kl_estimator_gradient.py](tests/test_kl_estimator_gradient.py)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within OpenRLHF. It provides a mapping between reinforcement learning (RL) theory and the specific implementation details in the code.

## 1. Core Abstractions

### Agent Execution Paradigm
The unified design pattern that treats every training scenario (PPO, REINFORCE++, GRPO) as an interaction between an agent and an environment [README.md:31-43](). It ensures that the same code path is used for both simple single-turn generation and complex multi-turn interactions. OpenRLHF is the first framework to implement this unified paradigm to ensure consistency between generation and training [README.md:109-116]().

*   **AgentExecutorBase**: The abstract base class for all execution logic, ensuring a "Token-in-Token-out" interface across algorithms [openrlhf/utils/agent.py:12-15]().
*   **MultiTurnAgentExecutor**: Manages complex environment interactions and multi-step reasoning, including Vision-Language Models (VLM) [openrlhf/utils/agent.py:31-35]().
*   **AgentInstanceBase**: Abstract base for environment logic (e.g., `reset`, `step`) [openrlhf/utils/agent.py:18-28]().

### Strategy
A design pattern used to abstract distributed training backends, specifically DeepSpeed. The `DeepspeedStrategy` class manages ZeRO stages, gradient accumulation, and model partitioning.

*   **DeepspeedStrategy**: Handles the initialization of DeepSpeed engines, coordination of distributed barriers, and creation of optimizers/dataloaders [openrlhf/trainer/ray/ppo_actor.py:19-25](). It abstracts configurations like ZeRO-3, deepcompile, and RingAttention [README.md:97-99]().

Sources: [README.md:31-116](), [openrlhf/trainer/ray/ppo_actor.py:19-25](), [openrlhf/utils/agent.py:12-35]()

---

## 2. Distributed Components (Ray & vLLM)

OpenRLHF uses a distributed actor-based architecture to scale models beyond the memory of a single GPU [README.md:79-85]().

### RayActorGroup
A management class that orchestrates a group of Ray actors (e.g., multiple Actor models or multiple Reward models) across a cluster [openrlhf/trainer/ray/launcher.py:33](). It handles parallel remote calls via methods like `async_run_method_batch` [openrlhf/trainer/ppo_utils/experience_maker.py:102]().

### vLLM Engine
The high-performance inference engine used for sample generation. It is wrapped by Ray actors to enable Auto Tensor Parallelism (AutoTP) and Pipeline Parallelism (PP) [README.md:94-98](). Weight updates are performed via a specialized synchronization group between DeepSpeed rank 0 and vLLM ranks [openrlhf/trainer/ray/ppo_actor.py:110-123]().

### Hybrid Engine
A scheduling mechanism where GPU resources are shared between training and inference. Actor model weights are synchronized from the training engine (DeepSpeed) to the inference engine (vLLM) after training steps [README.md:90-93](). This is managed within `ActorPPOTrainer` which initializes a vLLM sync group [openrlhf/trainer/ray/ppo_actor.py:110-153]().

**Natural Language to Code Mapping: Distributed Orchestration**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Distributed Controller"]
        B["Inference Engine"]
        C["Model Sharding"]
    end

    subgraph "Code Entity Space"
        A1["ActorPPOTrainer"]
        B1["vllm_engines"]
        C1["RayActorGroup"]
        D1["DeepspeedStrategy"]
    end

    A --- A1
    B --- B1
    C --- C1
    C --- D1

    A1 -- "orchestrates" --> C1
    C1 -- "manages" --> B1
    A1 -- "calls" --> B1
    A1 -- "uses" --> D1
```
Sources: [README.md:79-98](), [openrlhf/trainer/ppo_utils/experience_maker.py:102](), [openrlhf/trainer/ray/ppo_actor.py:110-153](), [openrlhf/trainer/ray/launcher.py:33]()

---

## 3. RL Training Terms

### Experience
A dataclass representing a batch of data collected during the rollout phase, used for policy optimization. It contains trajectories, log-probabilities, and advantage estimates [openrlhf/trainer/ppo_utils/experience.py:10]().

| Field | Description | Code Pointer |
| :--- | :--- | :--- |
| `sequences` | Token IDs for prompt + response | [openrlhf/trainer/ppo_utils/experience_maker.py:124]() |
| `action_log_probs` | Log $\pi_\theta(a|s)$ of current policy | [openrlhf/trainer/ppo_utils/experience_maker.py:154]() |
| `values` | Critic's estimate of state value $V(s)$ | [openrlhf/trainer/ppo_utils/experience_maker.py:166]() |
| `advantages` | Estimated advantage $\hat{A}(s,a)$ | [openrlhf/trainer/ppo_utils/experience_maker.py:95]() |
| `mm_train_inputs` | Multimodal tensors for VLM training | [openrlhf/trainer/ppo_utils/experience_maker.py:133]() |

### RemoteExperienceMaker
The component responsible for dispatching prompts to different model groups (Actor, Critic, Reward, Reference) to compute the components of an `Experience` [openrlhf/trainer/ppo_utils/experience_maker.py:19-42](). It handles sequence-length balancing for dynamic batching via `get_seqlen_balanced_partitions` [openrlhf/trainer/ppo_utils/experience_maker.py:65]().

### Importance Sampling Correction
Techniques used to stabilize off-policy training by correcting the ratio between the sampling policy (often vLLM) and the current training policy. This is configured in `PolicyLoss` via parameters like `enable_vllm_is_correction` [openrlhf/trainer/ray/ppo_actor.py:76-88]().

### Async Training
A mode enabled via `--train.async_enable` that decouples experience generation from training [README.md:64-65](). It uses a `VLLMLock` to ensure weight broadcasts do not overlap with generation [openrlhf/trainer/ppo_trainer_async.py:19-35]().

Sources: [openrlhf/trainer/ppo_utils/experience_maker.py:19-166](), [openrlhf/trainer/ray/ppo_actor.py:76-88](), [openrlhf/trainer/ppo_trainer_async.py:19-35](), [openrlhf/trainer/ppo_utils/experience.py:10]()

---

## 4. Model Types

OpenRLHF categorizes models based on their role in the RLHF pipeline:

1.  **Actor**: The policy $\pi_\theta$ being trained. Implemented in the `Actor` class, which supports LoRA, 4-bit quantization, and VLM (Vision-Language Model) support [openrlhf/models/actor.py:54-94]().
2.  **Critic**: The value function $V_\phi(s)$ used to reduce variance in PPO. Loaded via `get_llm_for_sequence_regression` with `model_type="critic"` [openrlhf/models/model.py:82]().
3.  **Reward Model (RM)**: A model that provides a scalar score for a prompt-response pair. Loaded via `get_llm_for_sequence_regression` with `model_type="reward"` [openrlhf/models/model.py:80]().
4.  **Reference Model**: A frozen copy of the initial policy used to compute KL divergence, preventing the Actor from drifting too far from the base model [openrlhf/trainer/ppo_utils/experience_maker.py:182]().

**Natural Language to Code Mapping: Model Roles**

```mermaid
graph LR
    subgraph "Natural Language Space"
        P["Policy"]
        V["Value Function"]
        R["Reward Scorer"]
    end

    subgraph "Code Entity Space"
        P1["Actor class"]
        V1["get_llm_for_sequence_regression(model_type='critic')"]
        R1["get_llm_for_sequence_regression(model_type='reward')"]
    end

    P --- P1
    V --- V1
    R --- R1
```
Sources: [openrlhf/models/actor.py:54-94](), [openrlhf/models/model.py:21-82](), [openrlhf/trainer/ppo_utils/experience_maker.py:182]()

---

## 5. VLM and Performance Concepts

### Multimodal Training Inputs (`mm_train_inputs`)
A dictionary of tensors (e.g., `pixel_values`, `image_grid_thw`) extracted by a VLM processor. These are passed through the distributed pipeline alongside token IDs for vision-language models like Qwen3.5 [openrlhf/utils/vlm_utils.py:106-117]().

### ZeRO-3 Leaf Modules
A mechanism to handle hybrid architectures or MoE (Mixture of Experts) models where standard DeepSpeed ZeRO-3 prefetching fails due to dynamic routing. It forces whole-module allgather for specific layers [openrlhf/models/utils.py:10-33]().

*   **SparseMoeBlock**: Automatically detected as a ZeRO-3 leaf to handle dynamic expert routing [openrlhf/models/utils.py:42-44]().
*   **_patch_zero3_weight_mapping**: A patch applied to `transformers.integrations.deepspeed` to correctly handle weight mapping for ZeRO-3 when loading models, especially with LoRA [openrlhf/models/actor.py:16-51]().

### Log Probabilities from Logits
Efficient computation of log probabilities, utilizing `flash_attn` triton kernels (specifically `cross_entropy_loss`) when available for `float32` dtypes to reduce peak memory [openrlhf/models/utils.py:139-151]().

### KL Estimator
A method for approximating the KL divergence between two probability distributions, used in RL algorithms like PPO to penalize large policy shifts.
*   **k1**: A direct approximation of KL divergence, `log_ratio` [openrlhf/models/utils.py:96]().
*   **k2**: A non-negative KL approximation, `log_ratio**2 / 2.0` [openrlhf/models/utils.py:98-100]().
*   **k3**: Another non-negative KL approximation, `(-k3_log_ratio).exp() - 1 + k3_log_ratio` [openrlhf/models/utils.py:104-109]().
*   **unbiased_gradient**: A flag that, when true, enables an importance-sampling-corrected reverse-KL gradient for `compute_approx_kl`, ensuring a more accurate gradient flow for off-policy updates while preserving the chosen estimator's forward value [openrlhf/models/utils.py:87-91](). This is tested in `test_kl_estimator_gradient.py` [tests/test_kl_estimator_gradient.py:59-67]().

### KL Controller
Manages the KL divergence penalty coefficient.
*   **AdaptiveKLController**: Dynamically adjusts the KL coefficient to hit a target KL value [openrlhf/trainer/ppo_trainer.py:172-174]().
*   **FixedKLController**: Uses a static KL coefficient [openrlhf/trainer/ppo_trainer.py:176]().

### Loss Normalization Utilities
Specialized functions for scaling loss correctly during distributed training and gradient accumulation.
*   **aggregate_loss**: Aggregates losses across ranks [openrlhf/trainer/ray/ppo_actor.py:15]().
*   **iter_grad_accum_global_norm**: Normalizes gradients per optimizer step [openrlhf/utils/loss_utils.py:26]().

Sources: [openrlhf/utils/vlm_utils.py:106-117](), [openrlhf/models/utils.py:10-151](), [openrlhf/trainer/ppo_trainer.py:172-176](), [openrlhf/trainer/ray/ppo_actor.py:15](), [openrlhf/utils/loss_utils.py:26](), [openrlhf/models/actor.py:16-51](), [tests/test_kl_estimator_gradient.py:59-67]()