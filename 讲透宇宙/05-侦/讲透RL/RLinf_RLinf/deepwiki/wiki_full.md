# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/source-en/rst_source/resources/index.rst](docs/source-en/rst_source/resources/index.rst)
- [docs/source-en/rst_source/resources/maintainer_policy.rst](docs/source-en/rst_source/resources/maintainer_policy.rst)
- [docs/source-en/rst_source/resources/release_v0.4.rst](docs/source-en/rst_source/resources/release_v0.4.rst)
- [docs/source-zh/rst_source/resources/index.rst](docs/source-zh/rst_source/resources/index.rst)
- [docs/source-zh/rst_source/resources/maintainer_policy.rst](docs/source-zh/rst_source/resources/maintainer_policy.rst)
- [docs/source-zh/rst_source/resources/release_v0.4.rst](docs/source-zh/rst_source/resources/release_v0.4.rst)

</details>



RLinf is a flexible and scalable open-source reinforcement learning infrastructure designed for **Embodied AI** and **Agentic AI** [README.md:24-25](). The name `RLinf` combines `Infrastructure`—symbolizing a robust backbone for next-generation training—and `Infinite`, representing support for open-ended learning and continuous generalization [README.md:28-29](). RLinf abstracts distributed computing complexity while providing high-performance scaling across heterogeneous GPU clusters without requiring code modifications.

A core architectural innovation of RLinf is its support for advanced dynamic scheduling and optimization paradigms such as **DynaRL** and **FUSCO**, which dynamically allocate compute, memory, and communication resources across heterogeneous RL components to maximize end-to-end training throughput [README.zh-CN.md:56-58]().

- For installation methods, dependency management, and cluster setup, see [Installation and Setup](#1.1).
- For hands-on tutorials on running embodied RL experiments and agentic reasoning tasks, see [Quick Start Guide](#1.2).
- For continuous integration workflows, test categories, and agent skill configurations, see [CI/CD and Testing](#1.3).

Sources: [README.md:24-29](), [README.zh-CN.md:56-58]()

---

## Dual-Domain Architecture

RLinf is architected around a unified core distributed infrastructure that powers two primary application domains: Embodied AI and Agentic AI.

### Architecture Mapping: Code Entities to System Domains

```mermaid
graph TB
    subgraph Core["CoreInfrastructureLayer"]
        ClusterMgr["Cluster rlinf/scheduler/cluster.py"]
        WorkerBase["WorkerFramework rlinf/workers/"]
        DataStruct["DataStructures rlinf/data/"]
        Algos["RLAlgorithms rlinf/algorithms/"]
    end
    
    subgraph Embodied["EmbodiedAIDomain"]
        EnvWorkerCls["EnvWorker rlinf/workers/env/env_worker.py"]
        EnvRegistry["EnvRegistry rlinf/envs/"]
        VLAModels["VLAModels rlinf/models/embodiment/"]
        EmbodiedRunnerCls["EmbodiedRunner rlinf/runners/embodied_runner.py"]
        RolloutWorkerCls["MultiStepRolloutWorker rlinf/workers/rollout/"]
    end
    
    subgraph Agentic["AgenticAIDomain"]
        ReasoningRunnerCls["ReasoningRunner rlinf/runners/reasoning_runner.py"]
        AgentLightningRunner["AgentLightningIntegration rlinf/runners/agent_lightning_runner.py"]
        FSDPActorCls["FSDPActor rlinf/workers/actor/fsdp_actor_worker.py"]
    end
    
    Core --> Embodied
    Core --> Agentic
    
    ClusterMgr --> WorkerBase
    WorkerBase --> DataStruct
    WorkerBase --> Algos
    
    Embodied --> EnvWorkerCls
    Embodied --> EnvRegistry
    Embodied --> VLAModels
    Embodied --> EmbodiedRunnerCls
    Embodied --> RolloutWorkerCls
    Agentic --> ReasoningRunnerCls
    Agentic --> AgentLightningRunner
    Agentic --> FSDPActorCls
```
*Figure 1: Dual-domain architecture bridging natural language concepts to code entities.*

Sources: [README.md:31-54](), [rlinf/models/__init__.py:39-39](), [rlinf/scheduler/__init__.py:1-1]()

### Embodied AI Domain
The Embodied AI domain centers on Vision-Language-Action (VLA) models and robotic control tasks [README.md:31-54](). It integrates diverse simulation platforms, physical robot hardware abstractions, and world models [README.md:31-54](), [docs/source-en/rst_source/examples/index.rst:15-38]().

| Component Category | Code Entities & Implementations | Role & Description |
|---|---|---|
| Simulation Benchmarks | `LIBERO`, `ManiSkill`, `RoboTwin`, `IsaacLab`, `Genesis` | Vectorized environment wrappers handling simulation steps and observation processing [docs/source-en/rst_source/examples/index.rst:15-19]() |
| VLA & Policy Models | `π₀`, `OpenVLA`, `OpenVLA-OFT`, `GR00T`, `StarVLA`, `MolmoAct2` | Neural network architectures mapping multi-modal observations to robotic control actions [README.md:31-54](), [docs/source-en/rst_source/examples/index.rst:27-31]() |
| Training Algorithms | `PPO`, `GRPO`, `SAC`, `IQL`, `DAgger`, `RECAP`, `STEAM` | Optimization algorithms supporting on-policy, off-policy, and offline embodied learning [docs/source-en/rst_source/examples/index.rst:51-55]() |
| Real-World Integration | `RealWorldEnv`, `Franka`, `GimArm`, `Turtle2`, `DOS-W1` | First-class hardware management treating physical robots alongside GPU workers [README.md:44-45](), [docs/source-en/rst_source/examples/index.rst:21-25]() |

Sources: [README.md:31-54](), [docs/source-en/rst_source/examples/index.rst:15-55]()

### Agentic AI Domain
The Agentic AI domain focuses on large language model reasoning workflows, automated tool use, math problem solving, and multi-agent coordination [docs/source-en/rst_source/examples/index.rst:68-73]().

| Component Category | Code Entities & Implementations | Role & Description |
|---|---|---|
| Reasoning Workflows | `ReasoningRunner`, `SearchR1`, `rStar2`, `AgentLightning` | Orchestrates multi-turn agent execution, evaluation protocols, and reward computations [docs/source-en/rst_source/examples/index.rst:68-73]() |
| Multi-Agent Systems | `WideSeek-R1`, `MA Megatron actor` | Manages multi-agent communication, coordination, and distributed actor-critic rollouts [docs/source-en/rst_source/examples/index.rst:68-73]() |
| Fine-Tuning Backends | `Megatron-Bridge`, `SFT` Workers | Provides infrastructure for supervised fine-tuning and large-scale LLM alignment [docs/source-en/rst_source/examples/index.rst:45-49]() |

Sources: [docs/source-en/rst_source/examples/index.rst:45-73]()

---

## Key Features

RLinf provides structural features designed for high-throughput distributed reinforcement learning:

- **Backend Agnosticism**: Abstracts training model management through interchangeable backends. The **FSDP Backend** utilizes PyTorch FSDP/FSDP2 for fast prototyping and HuggingFace integration, while the **Megatron Backend** enables advanced model parallelism (TP/PP/EP/CP/DP) via `Megatron-Bridge` [docs/source-zh/index.rst:78-81]().
- **Multi-Accelerator Support**: Native execution support across NVIDIA (CUDA), Moore Threads (MUSA), Huawei Ascend (CANN), MetaX (MACA), Biren, and AMD (ROCm) hardware platforms [README.md:43-47](), [README.md:53-54]().
- **Hybrid Execution & System Optimizations**: Incorporates **FUSCO** for optimized MoE All-to-All communication [README.zh-CN.md:58-58](), **DynaRL** for dynamic resource reallocation [README.zh-CN.md:56-56](), and a **Training Pipeline Mode** that streams micro-batches through channels to overlap environment rollout generation with actor training [docs/source-zh/index.rst:75-77]().

Sources: [README.md:43-47](), [README.md:53-54](), [README.zh-CN.md:56-58](), [docs/source-zh/index.rst:75-81]()

---

## High-Level System Organization

RLinf's codebase is organized hierarchically from high-level orchestrators down to hardware-level communication primitives.

```mermaid
graph TB
    subgraph Application["ApplicationLayer"]
        Runners["EmbodiedRunner rlinf/runners/embodied_runner.py"]
        Configs["HydraConfigs rlinf/config.py"]
    end
    
    subgraph Algorithm["AlgorithmLayer"]
        RLAlgos["RLAlgorithms rlinf/algorithms/"]
    end
    
    subgraph Worker["WorkerGroupsLayer"]
        ActorGroup["ActorWorkers rlinf/workers/actor/"]
        RolloutGroup["MultiStepRolloutWorker rlinf/workers/rollout/"]
        EnvGroup["EnvWorker rlinf/workers/env/env_worker.py"]
    end
    
    subgraph Communication["CommunicationLayer"]
        Channels["Channel rlinf/scheduler/channel.py"]
        CommMapper["CommMapper rlinf/scheduler/comm_mapper.py"]
    end
    
    subgraph Scheduler["SchedulerLayer"]
        ClusterMgr["ClusterSingleton rlinf/scheduler/cluster.py"]
        Placement["PlacementStrategies rlinf/utils/placement.py"]
    end
    
    Runners --> RLAlgos
    Configs --> Runners
    RLAlgos --> ActorGroup
    RLAlgos --> RolloutGroup
    RLAlgos --> EnvGroup
    
    ActorGroup --> Channels
    RolloutGroup --> Channels
    EnvGroup --> Channels
    
    Channels --> ClusterMgr
    ClusterMgr --> Placement
```
*Figure 2: System layers and corresponding code entities in RLinf.*

Sources: [rlinf/config.py:1-1](), [rlinf/runners/__init__.py:1-1](), [rlinf/algorithms/__init__.py:1-1](), [rlinf/workers/__init__.py:1-1](), [rlinf/scheduler/__init__.py:1-1](), [rlinf/utils/placement.py:1-1]()

1. **Application Layer**: Coordinates training loops via `Runners` (e.g., `EmbodiedRunner`, `ReasoningRunner`) parameterized by Hydra configuration schemas (`rlinf/config.py`).
2. **Algorithm Layer**: Implements core policy updates, advantage estimators (GAE, GRPO), and loss formulations (`rlinf/algorithms/`).
3. **Worker Groups Layer**: Manages distributed Ray actors performing training (`ActorGroup`), policy inference rollouts (`MultiStepRolloutWorker`), and environment interactions (`EnvWorker`).
4. **Communication Layer**: Implements FIFO data pipes (`Channel`) and mapper primitives (`CommMapper`) for transferring trajectories across decoupled workers.
5. **Scheduler Layer**: Coordinates global cluster state (`Cluster`) and hardware placement constraints (`Placement Strategies`) [rlinf/scheduler/cluster.py:1-1](), [rlinf/utils/placement.py:1-1]().

Sources: [rlinf/config.py:1-1](), [rlinf/runners/__init__.py:1-1](), [rlinf/algorithms/__init__.py:1-1](), [rlinf/workers/__init__.py:1-1](), [rlinf/scheduler/__init__.py:1-1](), [rlinf/utils/placement.py:1-1]()

---

## Installation and Setup

RLinf provides streamlined installation paths depending on your workload target and execution platform:

- **UV Custom Setup**: Utilizes `requirements/install.sh` to configure isolated virtual environments for targets such as `embodied`, `agentic`, or `docs` [README.md:57-60]() (referring to installation instructions).
- **Docker Containers**: Supplies pre-built container images bundling ready-to-run software stacks with full GPU acceleration support [README.md:61-64]() (referring to Docker instructions).

For details, see [Installation and Setup](#1.1).

Sources: [README.md:57-64]()

---

## Quick Start Guide

Get started with RLinf by executing baseline experiments across both supported application domains:

- **Embodied RL Tutorial**: Run PPO or GRPO fine-tuning using VLA models (such as OpenVLA or OpenVLA-OFT) inside simulation benchmarks like ManiSkill3 or LIBERO [docs/source-en/index.rst:48-52]().
- **Agentic Reasoning Tutorial**: Execute multi-turn reasoning and math problem-solving tasks using LLM-based agent runners [docs/source-en/index.rst:54-58]().

For details, see [Quick Start Guide](#1.2).

Sources: [docs/source-en/index.rst:48-58]()

---

## CI/CD and Testing

RLinf maintains framework reliability through comprehensive automated testing suites:

- **Test Categories**: Covers unit tests, end-to-end integration tests (e.g., `embodied_filter`, `agent_reason_filter`), and scheduler validation scripts [tests/unit_tests/test_models.py:1-2535](), [.github/workflows/ci-tests.yml:81-149]().
- **Parity and Execution Modes**: Verifies numerical alignment across synchronous, asynchronous, and pipeline execution modes.
- **Agent Skill & Doc Tooling**: Includes automated linting rules, documentation build tooling, and agent configuration templates.

For details, see [CI/CD and Testing](#1.3).

Sources: [tests/unit_tests/test_models.py:1-2535](), [.github/workflows/ci-tests.yml:81-149]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/embodied-e2e-tests.yml](.github/workflows/embodied-e2e-tests.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [requirements/embodied/models/gr00t.txt](requirements/embodied/models/gr00t.txt)
- [requirements/embodied/models/gr00t_n1d6.txt](requirements/embodied/models/gr00t_n1d6.txt)
- [requirements/embodied/models/gr00t_n1d7.txt](requirements/embodied/models/gr00t_n1d7.txt)
- [requirements/install.sh](requirements/install.sh)
- [requirements/sys_deps.sh](requirements/sys_deps.sh)
- [rlinf/scheduler/hardware/accelerators/__init__.py](rlinf/scheduler/hardware/accelerators/__init__.py)
- [rlinf/scheduler/hardware/accelerators/accelerator.py](rlinf/scheduler/hardware/accelerators/accelerator.py)
- [rlinf/scheduler/hardware/accelerators/metax_gpu.py](rlinf/scheduler/hardware/accelerators/metax_gpu.py)
- [rlinf/workers/rollout/hf/huggingface_worker.py](rlinf/workers/rollout/hf/huggingface_worker.py)
- [tests/e2e_tests/embodied/libero_10_ppo_openpi_pi05_metax.yaml](tests/e2e_tests/embodied/libero_10_ppo_openpi_pi05_metax.yaml)
- [tests/unit_tests/test_utils.py](tests/unit_tests/test_utils.py)

</details>



## Purpose and Scope

This page provides full technical details for installing, configuring, and deploying RLinf across diverse hardware platforms and software execution environments. Because RLinf handles conflicting runtime dependencies between high-throughput rollout engines (such as `sglang` and `vllm`), simulators (ManiSkill, LIBERO, IsaacLab), and neural network models (OpenVLA, $\pi_0$, GR00T), it requires precise dependency isolation. This guide covers installation via Docker, automated UV scripts (`requirements/install.sh`), system dependency provisioning (`requirements/sys_deps.sh`), hardware abstraction mapping (`AcceleratorManager`), and cluster bootstrapping [docs/source-en/rst_source/start/installation.rst:1-7](), [pyproject.toml:30-126](), [rlinf/scheduler/hardware/accelerators/accelerator.py:129-186]().

Sources: [docs/source-en/rst_source/start/installation.rst:1-7](), [pyproject.toml:30-126](), [rlinf/scheduler/hardware/accelerators/accelerator.py:129-186]()

---

## Hardware and Software Requirements

RLinf provides production-grade support for NVIDIA GPUs alongside experimental or native support for AMD ROCm, Huawei Ascend CANN, Moore Threads MUSA, Kunlunxin XPU, Biren SUPA, and MetaX MACA accelerators [docker/Dockerfile:3-6](), [docker/README.md:20-27]().

### Hardware Specifications

| Component | Tested Configuration |
|-----------|---------------------|
| GPU / Accelerator | 8× H100 per node (NVIDIA); MI300X (AMD); 910B (Ascend); S4000 (MUSA) [docker/README.md:20-27]() |
| CPU | 192 cores per node |
| Memory | 1.8 TB per node |
| Network | NVLink + RoCE / IB at 3.2 Tbps |
| Storage | 1 TB local (single-node); 10 TB NAS (multi-node) |

Sources: [docker/Dockerfile:3-6](), [docker/README.md:20-27]()

### Software Stack

| Component | Version |
|-----------|---------|
| OS | Ubuntu 22.04 (Ubuntu 20.04/24.04 depending on target platform) [docker/Dockerfile:14-36]() |
| NVIDIA Driver | 535.183.06+ |
| CUDA | 12.8.1 (default in Docker) [docker/Dockerfile:8-8]() |
| Python | `3.11.14` (managed via `uv` and `install.sh`) [requirements/install.sh:10-10](), [docs/source-en/rst_source/start/installation.rst:35-38]() |

Sources: [requirements/install.sh:10-10](), [docker/Dockerfile:8-36](), [docs/source-en/rst_source/start/installation.rst:35-38]()

---

## Installation Targets and Dependency Management

Dependency groups are defined in `pyproject.toml` under optional dependency keys and managed dynamically via `requirements/install.sh` [pyproject.toml:79-101](), [requirements/install.sh:112-126](). The script recognizes targets (`embodied`, `agentic`, `docs`), model architectures (`openvla`, `openpi`, `gr00t`, etc.), and inference engines (`sglang`, `vllm`, `phyai`) [requirements/install.sh:124-126]().

### Target Compatibility Matrix

| Target Group | Optional Dependency Key | Supported Models / Engines / Envs |
|--------------|-------------------------|------------------------------------|
| `embodied` | `[project.optional-dependencies] embodied` | OpenVLA, OpenVLA-OFT, OpenPI, GR00T, ManiSkill, LIBERO [pyproject.toml:92-101](), [requirements/install.sh:125-126]() |
| `agentic` | `[project.optional-dependencies] agentic` | MATH reasoning, SearchR1, AgentLightning, uvloop, hydra-core dev builds [pyproject.toml:80-91](), [requirements/install.sh:125-126]() |
| `docs` | N/A | Documentation compilation requirements [requirements/install.sh:125-126]() |

### Natural Language Space to Code Entity Space: Installation Targets

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        N1["Embodied AI Target"]
        N2["Agentic Reasoning Target"]
        N3["Documentation Target"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        P1["pyproject.toml:[project.optional-dependencies].embodied"]
        P2["pyproject.toml:[project.optional-dependencies].agentic"]
        I1["requirements/install.sh:SUPPORTED_TARGETS"]
    end

    N1 -->|"routes to"| I1
    N1 -->|"installs"| P1
    N2 -->|"routes to"| I1
    N2 -->|"installs"| P2
    N3 -->|"routes to"| I1
```

Sources: [pyproject.toml:30-126](), [requirements/install.sh:112-126]()

---

## Environment Variables and Configuration

Installation and runtime configuration rely on explicit environment variables managed by `install.sh` and Ray bootstrap scripts:
- `UV_PATH`, `UV_CACHE_DIR`, `UV_PYTHON_INSTALL_DIR`: Direct local caching, binary installation paths, and symlink linkage for fast UV package resolution [.github/workflows/embodied-e2e-tests.yml:16-19]().
- `UV_TORCH_BACKEND`: Controls PyTorch backend selection (`auto`, `rocm`, etc.) [requirements/install.sh:97-100]().
- `NVIDIA_DRIVER_CAPABILITIES=all`: Required inside Docker containers for GPU rendering and hardware-accelerated OpenGL/Vulkan contexts [docker/Dockerfile:52-53](), [docs/source-en/rst_source/start/installation.rst:56-63]().
- `RLINF_PLATFORM`: Records active hardware platform state (`nvidia`, `amd`, `ascend`, `musa`, `kunlun`, `biren`, `metax`) inside container images [docker/Dockerfile:95-97]().

Sources: [.github/workflows/embodied-e2e-tests.yml:16-19](), [requirements/install.sh:97-100](), [docker/Dockerfile:52-97](), [docs/source-en/rst_source/start/installation.rst:56-63]()

---

## Method 1: Docker Container Setup (Recommended)

Containerized environments bundle fully resolved dependency trees, simulators, and rendering libraries.

### Container Initialization

```bash
docker pull rlinf/rlinf:agentic-rlinf0.4-maniskill_libero

docker run -it --gpus all \
  --shm-size 100g \
  --net=host \
  --name rlinf \
  -e NVIDIA_DRIVER_CAPABILITIES=all \
  rlinf/rlinf:agentic-rlinf0.4-maniskill_libero /bin/bash
```

> **Note**: Retain `-e NVIDIA_DRIVER_CAPABILITIES=all` to enable hardware-accelerated OpenGL and Vulkan rendering inside containers [docs/source-en/rst_source/start/installation.rst:63-63]().

### Virtual Environment Switching

Docker images provision virtual environments under `/opt/venv/`. Toggle between environments using `switch_env`:

```bash
source switch_env openvla
source switch_env openvla-oft
source switch_env openpi
```

Sources: [docker/Dockerfile:1-129](), [docker/README.md:1-114](), [docs/source-en/rst_source/start/installation.rst:42-70]()

---

## Method 2: Custom Environment Setup via `install.sh`

For host installations, `requirements/install.sh` orchestrates virtual environment provisioning, version overrides, and system dependencies using `uv` [requirements/install.sh:1-127](), [docs/source-en/rst_source/start/installation.rst:8-19]().

### Execution Command

```bash
git clone https://github.com/RLinf/RLinf.git
cd RLinf
bash requirements/install.sh embodied --model openvla --env maniskill_libero
source .venv/bin/activate
```

Supported arguments in `requirements/install.sh`:
- `--venv <dir>`: Custom path for virtual environment generation [requirements/install.sh:9-9]().
- `--use-mirror`: Accelerate downloads via regional mirrors [requirements/install.sh:117-117]().
- `--platform <platform>`: Select target hardware (`nvidia`, `amd`, `ascend`, `musa`, `kunlun`, `biren`, `metax`) [requirements/install.sh:109-109]().

### Natural Language Space to Code Entity Space: Platform and Hardware Abstraction

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        H1["NVIDIA CUDA Platform"]
        H2["AMD ROCm Platform"]
        H3["Huawei Ascend NPU"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        S1["requirements/install.sh:SUPPORTED_PLATFORMS"]
        S2["requirements/sys_deps.sh:detect_pkg_manager"]
        A1["rlinf/scheduler/hardware/accelerators/accelerator.py:AcceleratorManager"]
        A2["rlinf/scheduler/hardware/accelerators/accelerator.py:AcceleratorType"]
    end

    H1 -->|"configures"| S1
    H1 -->|"manages via"| A1
    H2 -->|"configures"| S1
    H2 -->|"maps to"| A2
    H3 -->|"configures"| S1
    H3 -->|"provisions deps"| S2
```

Sources: [requirements/install.sh:100-127](), [requirements/sys_deps.sh:1-21](), [rlinf/scheduler/hardware/accelerators/accelerator.py:115-186]()

---

## Hardware Abstraction Layer

RLinf abstracts hardware devices via `AcceleratorManager` and `AcceleratorType` in `rlinf/scheduler/hardware/accelerators/accelerator.py` [rlinf/scheduler/hardware/accelerators/accelerator.py:115-186]().

```mermaid
classDiagram
    class AcceleratorManager {
        +dict manager_register
        +dict profiling_config_register
        +register_manager(accelerator_type)
        +get_num_devices()
        +get_accelerator_type()
        +get_accelerator_env_var(visible_accelerators)
    }

    class AcceleratorType {
        <<enumeration>>
        NV_GPU
        AMD_GPU
        INTEL_GPU
        NPU
        NO_ACCEL
        MUSA_GPU
        KUNLUN_XPU
        BIREN_GPU
        METAX_GPU
    }

    class ProfileConfig {
        +str BACKEND_TYPE
        +bool enabled
        +list worker_groups
        +list steps
        +profiles_worker_group(worker_group_name)
    }

    AcceleratorManager --> AcceleratorType : "manages"
    AcceleratorManager --> ProfileConfig : "registers"
```

Sources: [rlinf/scheduler/hardware/accelerators/accelerator.py:34-186]()

---

## Cluster Setup Scripts and Toolkits Overview

### Cluster Management (`ray_utils/`)
Distributed scaling across multi-node topologies is coordinated via Ray cluster setup utilities. These scripts automatically discover available accelerators, allocate actor placement groups, configure head/worker node rendezvous, and inject high-performance networking variables (NCCL, InfiniBand/RoCE parameters).

### Toolkits (`toolkits/`)
The `toolkits/` and utility directories supply auxiliary handlers:
- **Dataset and Codec Utilities**: LeRobot format writers, episode chunk converters, and observation compression (`lz4`, `zstandard`) for rollout workers [pyproject.toml:61-64]().
- **Hardware Validation**: Real-world camera and robot interface verifiers (Franka ROS, GimArm, XSquare Turtle2) [requirements/embodied/ros_install.sh:80-112]().

Sources: [pyproject.toml:61-64](), [requirements/embodied/ros_install.sh:80-112](), [docs/source-en/rst_source/start/installation.rst:85-85]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml](examples/embodiment/config/libero_10_grpo_openvlaoft.yaml)

</details>



This page provides hands-on tutorials for running initial experiments with RLinf, demonstrating basic usage patterns through practical examples: an embodied RL experiment using Libero-10 with OpenVLA-OFT and an agentic reasoning task, detailing implementation, data flow, and key classes.

---

## Prerequisites

Before starting, ensure you have:
1. Completed installation via one of the standard methods [docs/source-en/rst_source/start/installation.rst:1-85]().
2. Downloaded required pre-trained weights, such as OpenVLA-OFT checkpoints configured under `actor.model.model_path` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:113-126]().
3. Configured environment variables (e.g., `EMBODIED_PATH`) for Hydra searchpath resolution [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:13-15]().
4. Set the `PYTHONPATH` to include the RLinf repository root.
5. Configured appropriate GPU resources. Quickstart configs typically target 1 or more GPUs depending on the component placement strategy [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:16-20]().

Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-152](), [docs/source-en/rst_source/start/installation.rst:1-85]()

---

## Quickstart 1: Embodied RL with Libero-10 and OpenVLA-OFT

This example demonstrates training a Vision-Language-Action (VLA) model on robotic manipulation tasks using the GRPO algorithm with OpenVLA-OFT. RLinf supports a wide range of environments including ManiSkill, LIBERO, and IsaacLab [docs/source-en/rst_source/start/vla.rst:8-17]().

### System Overview

The diagram below illustrates the relationship between high-level training concepts and the specific code entities responsible for them, bridging natural language concepts to concrete code classes.

**Embodied RL Data Flow and Code Entities**
```mermaid
graph TB
    subgraph "EmbodiedTrainingOrchestration"
        Main["train_embodied_agent.py"] -- "entrypoint" --> Entry["Main"]
        Runner["EmbodiedRunner"] -- "class" --> EmbodiedRunnerCls["rlinf.runners.embodied_runner.EmbodiedRunner"]
        
        subgraph "WorkerEntities"
            EnvWorkerCls["EnvWorker"] -- "class" --> EnvWorkerNode["rlinf.workers.env.env_worker.EnvWorker"]
            RolloutWorkerCls["MultiStepRolloutWorker"] -- "class" --> RolloutWorkerNode["rlinf.workers.rollout.hf.huggingface_worker.MultiStepRolloutWorker"]
            ActorWorkerCls["EmbodiedFSDPActor"] -- "class" --> ActorWorkerNode["rlinf.workers.actor.fsdp_actor_worker.EmbodiedFSDPActor"]
        end
        
        subgraph "Infrastructure"
            ClusterCls["Cluster"] -- "singleton" --> ClusterNode["rlinf.scheduler.cluster.Cluster"]
            ChannelCls["Channel"] -- "primitive" --> ChannelNode["rlinf.scheduler.channel.Channel"]
        end
    end
    
    Entry -->|"initializes"| ClusterNode
    Entry -->|"starts"| EmbodiedRunnerCls
    
    EmbodiedRunnerCls -->|"init_workers"| ActorWorkerNode
    EmbodiedRunnerCls -->|"run loop"| EnvWorkerNode
    EnvWorkerNode -->|"rollout data"| RolloutWorkerNode
    RolloutWorkerNode -->|"trajectories via"| ChannelNode
    ChannelNode -->|"packed tensors"| ActorWorkerNode
```
Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-152](), [docs/source-en/rst_source/start/vla.rst:99-104]()

### Launching the Experiment

1. **Modify Configuration**: Update your YAML config (e.g., `examples/embodiment/config/libero_10_grpo_openvlaoft.yaml`) to point to your local model paths for `rollout.model.model_path` and `actor.model.model_path` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:112-127]().
2. **Start Training**: Launch using the embodiment runner script, ensuring Hydra searchpaths and cluster configurations are properly resolved.

```bash
# Launch training with the Libero-10 GRPO OpenVLA-OFT quickstart config
bash examples/embodiment/run_embodiment.sh libero_10_grpo_openvlaoft
```

3. **Algorithm Parameters**: The config uses group-level advantage estimation (`adv_type: grpo`), group size of 8, action-level rewards, and FSDP training backend configured via hybrid engines [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:5-6,43-49,118]().

Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-152]()

---

## Quickstart 2: Agentic Reasoning Task

RLinf supports agentic reasoning workflows, such as math reasoning and code generation using GRPO. These tasks coordinate LLMs interacting with reasoning environments or datasets to optimize response quality.

### Agentic Training Architecture

The reasoning pipeline coordinates between `ReasoningRunner`, critics, and actors to handle high-variance agentic tasks, mapping abstract execution steps to their concrete worker classes.

**Agentic Reasoning Code Entity Mapping**
```mermaid
graph LR
    subgraph "ReasoningPipeline"
        RunnerCls["ReasoningRunner"] -- "orchestrator" --> ReasoningRunnerNode["rlinf.runners.reasoning_runner.ReasoningRunner"]
        
        subgraph "ReasoningEntities"
            ActorCls["ReasoningMegatronActor"] -- "Megatron/FSDP" --> ActorNode["rlinf.workers.actor.megatron_actor_worker.ReasoningMegatronActor"]
            CriticCls["ReasoningFSDPCritic"] -- "FSDP" --> CriticNode["rlinf.workers.critic.fsdp_critic_worker.ReasoningFSDPCritic"]
            RolloutCls["SGLangRolloutWorker"] -- "SGLang/vLLM" --> RolloutNode["rlinf.workers.rollout.sglang.sglang_worker.SGLangRolloutWorker"]
        end
        
        subgraph "FrameworkIntegration"
            ALPlugin["AgentLightning Integration"] -- "plugin" --> ALNode["AgentLightning"]
        end
    end
    
    ReasoningRunnerNode -->|"orchestrates"| ActorNode
    ReasoningRunnerNode -->|"orchestrates"| CriticNode
    ReasoningRunnerNode -->|"generates via"| RolloutNode
    ReasoningRunnerNode -.->|"optional"| ALNode
```
Sources: [pyproject.toml:80-91]()

### Running a Reasoning Task
To run an agentic task, install the agentic stack which includes optimized inference engine support and dependencies [pyproject.toml:80-91]().

```bash
# Install agentic requirements
bash requirements/install.sh agentic

# Verify installation
python -c "import rlinf; print(rlinf.__file__)"
ray --version
```
Sources: [docs/source-en/rst_source/start/installation.rst:27-75](), [pyproject.toml:80-91]()

---

## Resource Allocation and Scaling

RLinf uses a distributed scheduler to manage component placement via the `cluster` configuration [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:16-20]().

### Placement Strategies
Modify `cluster.component_placement` in your YAML configuration to allocate GPUs across actors, environments, and rollout workers [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:18-20]().

| Strategy | Description | Config Example |
| :--- | :--- | :--- |
| **Collocated (`all`)** | Components share the same GPU set | `actor,env,rollout: all` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:19-19]() |
| **Disaggregated** | Separate GPU allocations for training and sampling | `actor: 0-7`, `env: 0-3`, `rollout: 4-7` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:16-20]() |

Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:16-20]()

---

## Viewing Results

Training metrics and models are saved to the directory specified in the config, typically `../results` or `./logs` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:24-27]().

1. **Metrics**: Use TensorBoard or other configured loggers (e.g. WandB, SwanLab) to monitor returns, success rates, and policy losses [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:23-27]().
2. **Logs & Checkpoints**: Checkpoints are saved periodically according to `save_interval`, supporting automatic resumption via `resume_dir` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:34-37]().

```bash
# Example command to view metrics
tensorboard --host 0.0.0.0 --logdir ../results
```

Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:23-37]()

---

# Page: CI/CD and Testing

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/add-install-docker-ci-e2e/SKILL.md](.agents/skills/add-install-docker-ci-e2e/SKILL.md)
- [.agents/skills/add-install-docker-ci-e2e/reference.md](.agents/skills/add-install-docker-ci-e2e/reference.md)
- [.agents/skills/review-pr/SKILL.md](.agents/skills/review-pr/SKILL.md)
- [.agents/skills/review-pr/lint_review.py](.agents/skills/review-pr/lint_review.py)
- [.agents/skills/review-pr/patterns.md](.agents/skills/review-pr/patterns.md)
- [.agents/skills/review-pr/reference.md](.agents/skills/review-pr/reference.md)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/scripts/ascend_ci_workspace.sh](.github/scripts/ascend_ci_workspace.sh)
- [.github/workflows/agent-e2e-tests.yml](.github/workflows/agent-e2e-tests.yml)
- [.github/workflows/ci-tests.yml](.github/workflows/ci-tests.yml)
- [.github/workflows/offline_rl-e2e-tests.yml](.github/workflows/offline_rl-e2e-tests.yml)
- [.github/workflows/scheduler-tests.yml](.github/workflows/scheduler-tests.yml)
- [.github/workflows/sft-e2e-tests.yml](.github/workflows/sft-e2e-tests.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [AGENTS.md](AGENTS.md)
- [docs/STYLE_GUIDE.md](docs/STYLE_GUIDE.md)
- [examples/reward/preprocess_reward_dataset.py](examples/reward/preprocess_reward_dataset.py)
- [pyproject.toml](pyproject.toml)
- [requirements/agentic/sglang_0.5.4_cu12.txt](requirements/agentic/sglang_0.5.4_cu12.txt)
- [rlinf/hybrid_engines/megatron/megatron_model_manager.py](rlinf/hybrid_engines/megatron/megatron_model_manager.py)
- [rlinf/workers/reward/reward_worker.py](rlinf/workers/reward/reward_worker.py)
- [tests/e2e_tests/agent/coding_online_rl/qwen2.5-1.5b-ppo.yaml](tests/e2e_tests/agent/coding_online_rl/qwen2.5-1.5b-ppo.yaml)
- [tests/unit_tests/test_data.py](tests/unit_tests/test_data.py)

</details>



## Purpose and Scope

This document details RLinf's continuous integration workflow, automated test categories spanning unit tests, end-to-end (e2e) verification, multi-platform hardware test suites, parity verification, agent skill frameworks under `.agents/` and `.claude/`, and documentation build tooling. It covers workflow execution via GitHub Actions (`.github/workflows/ci-tests.yml`, `.github/workflows/unit-tests.yml`, and `.github/workflows/agent-e2e-tests.yml`), test categorization under `tests/unit_tests/` and `tests/e2e_tests/`, scheduler doctests, assistant skill structures, and Sphinx documentation compilation scripts (`docs/autobuild.sh`).

Sources: [.github/workflows/unit-tests.yml:1-30](), [.github/workflows/ci-tests.yml:1-30](), [.github/workflows/agent-e2e-tests.yml:1-32](), [AGENTS.md:11-31](), [docs/autobuild.sh:1-9]()

## CI/CD Workflow and Hardware Matrix

RLinf implements automated validation using GitHub Actions. Pull requests and commits trigger checks through `.github/workflows/ci-tests.yml`, which enforces path filtering, required labels (`run-ci`), and draft PR checks before executing workflows [.github/workflows/ci-tests.yml:1-50](). Additionally, multi-platform unit tests are executed across CUDA, CPU, ROCm, Ascend CANN, and MUSA environments via `.github/workflows/unit-tests.yml` [.github/workflows/unit-tests.yml:1-197](), while reasoning/agent end-to-end tests run via `.github/workflows/agent-e2e-tests.yml` [.github/workflows/agent-e2e-tests.yml:1-53]().

### Diagram: CI/CD Pipeline Workflow and Commit Verification

```mermaid
graph TB
    subgraph "Natural_Language_Workflow_Space"
        PRValidation["Pull Request Path Filtering & Label Validation"]
        MultiPlatformExecution["Multi-Platform Unit Testing Matrix"]
        AgentE2EExecution["Agent and Reasoning E2E Matrix"]
    end
    
    subgraph "Code_Entity_Space_Workflows"
        CIFilterWorkflow[".github/workflows/ci-tests.yml"]
        UnitTestsWorkflow[".github/workflows/unit-tests.yml"]
        AgentE2EWorkflow[".github/workflows/agent-e2e-tests.yml"]
        JobConfig["job: unit-tests-cuda / unit-tests-cpu / reason-qwen-grpo-test"]
    end
    
    PRValidation --> CIFilterWorkflow
    MultiPlatformExecution --> UnitTestsWorkflow
    AgentE2EExecution --> AgentE2EWorkflow
    UnitTestsWorkflow --> JobConfig
    AgentE2EWorkflow --> JobConfig
```

**Diagram: CI/CD Pipeline Workflow and Commit Verification**

Sources: [.github/workflows/ci-tests.yml:1-50](), [.github/workflows/unit-tests.yml:1-44](), [.github/workflows/agent-e2e-tests.yml:1-32]()

## Test Categories and Execution

RLinf organizes test suites into discrete categories to validate components, scheduler logic, and full-stack integration workloads.

*   **Unit Tests**: Located under `tests/unit_tests/test_*.py`, executed iteratively with Ray lifecycle management (`ray stop` / `ray start`) [.github/workflows/unit-tests.yml:25-40]().
*   **Doctests**: Validates scheduler documentation examples using `pytest --doctest-modules rlinf/scheduler` [.github/workflows/unit-tests.yml:42-47]().
*   **End-to-End Tests**: Found in `tests/e2e_tests/` (e.g., reasoning configs under `tests/e2e_tests/reasoning/run.sh` [.github/workflows/agent-e2e-tests.yml:31-38](), and embodied tests [AGENTS.md:40-44]()). The `agent-e2e-tests.yml` workflow specifically runs tests for various configurations of Megatron and FSDP backends with SGLang and vLLM inference engines, as well as AgentLightning tests [.github/workflows/agent-e2e-tests.yml:26-81](), [.github/workflows/agent-e2e-tests.yml:117-123]().
*   **Parity Tests**: Evaluation guides and validation protocols emphasize matching training protocols and configurations for evaluation to ensure comparable execution results across backends and platforms. These are located in `tests/parity_tests/` [AGENTS.md:66]().

### Diagram: Test Categories to Code Entity Space Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Test_Space"
        UnitTesting["Unit Testing Suite"]
        SchedulerVerification["Scheduler & Doctest Validation"]
        E2EIntegration["End-to-End Integration Workloads"]
        ParityTesting["Parity Testing & Evaluation Consistency"]
    end

    subgraph "Code_Entity_Space_Tests"
        UnitTestFiles["tests/unit_tests/test_*.py"]
        SchedulerCode["rlinf/scheduler"]
        E2EConfigs["tests/e2e_tests/"]
        ParityTestFiles["tests/parity_tests/"]
        EvalGuides["evaluations/"]
    end

    UnitTesting --> UnitTestFiles
    SchedulerVerification --> SchedulerCode
    E2EIntegration --> E2EConfigs
    ParityTesting --> ParityTestFiles
    ParityTesting --> EvalGuides
```

**Diagram: Test Categories to Code Entity Space Mapping**

Sources: [.github/workflows/unit-tests.yml:23-47](), [AGENTS.md:40-44](), [.github/workflows/agent-e2e-tests.yml:31-52](), [AGENTS.md:66]()

## Agent Skill Definitions and AI-Assisted Maintenance

RLinf incorporates specialized directory structures under `.agents/skills/` containing canonical project skills shared by coding agents [AGENTS.md:3](). These configurations guide AI coding agents in executing repository maintenance tasks, linting checks (e.g., `.agents/skills/review-pr/lint_review.py`), review checklists (`.agents/skills/review-pr/SKILL.md`), and verifying code parity across distributed components [AGENTS.md:3](), [.agents/skills/review-pr/SKILL.md:1-10](). The `AGENTS.md` file itself serves as a primary instruction set for coding agents on how to build, test, and change RLinf to pass CI and review [AGENTS.md:3]().

Sources: [AGENTS.md:1-4](), [.agents/skills/review-pr/SKILL.md:1-10](), [.agents/skills/review-pr/lint_review.py]()

## Documentation Build Tooling and Validation

Documentation is maintained in reStructuredText and Markdown formats under the `docs/` directory and compiled via Sphinx.

### Core Documentation Files and Scripts

*   **`docs/autobuild.sh`**: Shell script that sets UTF-8 encoding variables and executes `sphinx-build` combined with `sphinx-autobuild` for live-reloading preview servers [docs/autobuild.sh:1-9](). It supports building English (`en`) or Chinese (`zh`) documentation [docs/autobuild.sh:1-9]().
*   **`docs/README.md`**: Guide for setting up documentation virtual environments (`bash requirements/install.sh docs --venv .docs-venv`) and serving compiled HTML files [docs/README.md:1-50]().
*   **`docs/STYLE_GUIDE.md`**: Provides comprehensive guidelines for writing and refining documentation pages in both English and Chinese, focusing on voice, tone, technical accuracy, and structure [docs/STYLE_GUIDE.md:1-101]().

Sources: [docs/autobuild.sh:1-9](), [docs/README.md:1-50](), [docs/STYLE_GUIDE.md:1-101]()

## Running Tests and Local Development

Developers can run checks, pre-commit validations, and build documentation locally using standard terminal commands [AGENTS.md:14-52]():

```bash
# Execute pre-commit checks locally
pip install pre-commit
pre-commit install --hook-type commit-msg
pre-commit run --all-files

# Run unit tests locally
export PYTHONPATH=$(pwd):$(pwd)/tests/unit_tests
source .venv/bin/activate
pytest tests/unit_tests/test_worker.py

# Build documentation locally with autobuild server
export LC_ALL=C.UTF-8
export LANG=C.UTF-8
bash docs/autobuild.sh en
```

Sources: [AGENTS.md:14-52](), [docs/autobuild.sh:1-9](), [.github/workflows/unit-tests.yml:23-24]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlinf/config.py](rlinf/config.py)
- [rlinf/envs/action_utils.py](rlinf/envs/action_utils.py)
- [rlinf/models/embodiment/openpi/__init__.py](rlinf/models/embodiment/openpi/__init__.py)
- [rlinf/models/embodiment/openpi/checkpoint.py](rlinf/models/embodiment/openpi/checkpoint.py)

</details>



RLinf utilizes [Hydra](https://hydra.cc/) for compositional configuration management, enabling modular experiment design through YAML-based configuration files. This system allows users to define complex distributed training setups by composing reusable configuration components and overriding specific parameters without modifying code.

For information about how configurations are used to instantiate workers and manage distributed execution, see [Distributed Scheduler](#3.1). For details on configuring specific RL algorithms and models, see [Algorithm and Model Configuration](#2.3).

Sources: [rlinf/config.py:15-41]()

## Configuration Composition

Hydra enables hierarchical composition where base configuration files are inherited and selectively overridden using OmegaConf [rlinf/config.py:25-26](). Configuration files are organized by component type and can be composed using the `defaults` directive. The `<group>@<target>` syntax is used to mount presets onto specific configuration nodes.

**Title: Configuration Composition Flow**
```mermaid
graph TB
    MainConfig["MainHydraEntryPoint"] --> HydraMain["hydra.main"]
    HydraMain --> ConfigPath["config_path='config'"]
    HydraMain --> ConfigName["config_name='experiment_config'"]
    
    subgraph ConfigResolution["Hydra Configuration Resolution"]
        A["YAMLFiles"] --> B["DefaultsSection"]
        B --> C["GroupOverrides"]
        C --> D["FinalMergedOmegaConfObject"]
    end

    ConfigName --> ConfigResolution
    D --> ValidateCfg["validate_cfg"]
    ValidateCfg --> ClusterInit["Cluster"]
    ValidateCfg --> ComponentPlacementInit["HybridComponentPlacement"]
    
    subgraph WorkerInstantiation["Worker Instantiation Space"]
        ComponentPlacementInit --> ActorPlacement["actor_placement = get_strategy('actor')"]
        ActorPlacement --> ActorWorkerGroup["FSDPActor.create_group"]
        
        ComponentPlacementInit --> RolloutPlacement["rollout_placement = get_strategy('rollout')"]
        RolloutPlacement --> RolloutWorkerGroup["MultiStepRolloutWorker.create_group"]
        
        ComponentPlacementInit --> EnvPlacement["env_placement = get_strategy('env')"]
        EnvPlacement --> EnvWorkerGroup["EnvWorker.create_group"]
    end

    ActorWorkerGroup & RolloutWorkerGroup & EnvWorkerGroup --> EmbodiedRunnerInit["EmbodiedRunner"]
    EmbodiedRunnerInit --> RunnerRun["runner.run()"]
```

For details on how Hydra defaults work, configuration inheritance, overrides, and searchpath resolution for modular experiment design, see [Hydra Composition and Defaults](#2.1).

Sources: [rlinf/config.py:15-41]()

## Configuration File Structure

All RLinf experiments follow a standard configuration structure defined via `omegaconf.DictConfig` [rlinf/config.py:25-26](). The system supports multiple model backends, embodied policies (such as OpenPI and OpenVLA), and execution modes registered via `SupportedModel` [rlinf/config.py:50-86]().

| Section | Purpose | Code Reference / Implementation |
|---------|---------|---------------------------------|
| `cluster` | Distributed execution topology, node counts, and component placement | `rlinf.scheduler.cluster.Cluster` [rlinf/config.py:31]() |
| `runner` | Training loop orchestration, task types, logging, and checkpointing | `EmbodiedRunner`, `ReasoningRunner` |
| `algorithm` | RL hyperparameters (PPO, GRPO, SAC), loss types, and advantage estimation | Advantage estimation and loss configs |
| `actor` | Training worker logic, model architecture (`SupportedModel`), precision, and backend settings | `rlinf.config.SupportedModel` [rlinf/config.py:50-86]() |
| `rollout` | Inference engine settings (vLLM/SGLang/HuggingFace), precision, and backend configuration | `rlinf.config.torch_dtype_from_precision` [rlinf/config.py:38-40]() |
| `env` | Environment simulation settings, parallel env counts, and auto-reset | `rlinf.envs.SupportedEnvType` [rlinf/config.py:30]() |
| `reward` | Reward model usage and configurations (e.g., `ResNet`, trend rewards) | `SupportedModel.RESNET_REWARD` [rlinf/config.py:117]() |
| `critic` | Critic model usage and value-function heads | `SupportedModel.RECAP_VALUE_MODEL` [rlinf/config.py:119-124]() |

Sources: [rlinf/config.py:30-40](), [rlinf/config.py:50-124]()

## Component Placement Strategies

The `cluster` section defines the distributed execution topology using `Cluster` and `HybridComponentPlacement` [rlinf/config.py:31-36](). Placement strategies determine how workers are distributed across nodes, supporting packed, disaggregated, and automated layouts.

**Title: Config Entity to Implementation Mapping**
```mermaid
graph LR
    subgraph ConfigSpace["Natural Language & YAML Config Space"]
        YAMLPlacement["cluster.component_placement"]
        YAMLNodes["cluster.num_nodes"]
        YAMLModel["actor.model.model_type"]
        YAMLBackend["rollout.generation_backend"]
    end
    
    subgraph CodeClasses["Code Entity Space"]
        CC_CC["Cluster"]
        CC_PS["HybridComponentPlacement"]
        CC_SM["SupportedModel"]
        CC_MSW["MultiStepRolloutWorker"]
    end
    
    subgraph SystemExecution["System Execution Space"]
        RunnerEmbodied["EmbodiedRunner"]
    end
    
    YAMLPlacement --> CC_PS
    CC_PS -- "get_strategy" --> CC_SM
    YAMLNodes --> CC_CC
    YAMLModel --> CC_SM
    YAMLBackend --> CC_MSW
```

For details on COLLOCATED, DISAGGREGATED, and AUTO modes, GPU allocation syntax, and how to configure multi-node distributed training, see [Component Placement Strategies](#2.2).

Sources: [rlinf/config.py:31-36](), [rlinf/config.py:50-86]()

## Algorithm and Model Configuration

RLinf provides modular configurations for RL algorithms (such as PPO, SAC, and GRPO), neural network architectures registered via `SupportedModel` (e.g., `SupportedModel.QWEN2_5`, `SupportedModel.OPENPI`, `SupportedModel.OPENVLA`), optimization hyperparameters, and sampling strategies [rlinf/config.py:88-115](). These are organized under the `algorithm`, `actor`, `critic`, and `rollout` config blocks.

For documentation on how to configure RL algorithms, model architectures, training hyperparameters, and sampling parameters, see [Algorithm and Model Configuration](#2.3).

Sources: [rlinf/config.py:88-115]()

---

# Page: Hydra Composition and Defaults

# Hydra Composition and Defaults

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/evaluations/reference/cli.rst](docs/source-en/rst_source/evaluations/reference/cli.rst)
- [docs/source-en/rst_source/evaluations/reference/configuration.rst](docs/source-en/rst_source/evaluations/reference/configuration.rst)
- [docs/source-zh/rst_source/evaluations/reference/cli.rst](docs/source-zh/rst_source/evaluations/reference/cli.rst)
- [docs/source-zh/rst_source/evaluations/reference/configuration.rst](docs/source-zh/rst_source/evaluations/reference/configuration.rst)
- [rlinf/config.py](rlinf/config.py)
- [rlinf/envs/action_utils.py](rlinf/envs/action_utils.py)
- [rlinf/models/embodiment/openpi/__init__.py](rlinf/models/embodiment/openpi/__init__.py)
- [rlinf/models/embodiment/openpi/checkpoint.py](rlinf/models/embodiment/openpi/checkpoint.py)

</details>



## Purpose and Scope

This document details how RLinf utilizes Hydra's compositional configuration system to construct modular, hierarchical experiment configurations [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-15](). It covers the `defaults` list mechanism, package directives (`@`), environment-based `searchpath` resolution, variable interpolation, override priorities, and how configuration namespaces map directly to runtime code entities and worker classes [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-152](). For component placement strategies, see [2.2 Component Placement Strategies](), and for algorithm and model settings, see [2.3 Algorithm and Model Configuration]().

Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-15]()

---

## Overview of Hydra Composition

RLinf experiments are launched using Python entry points that load and compose configuration files at startup [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-15](). The top of each experiment YAML configuration file contains a `defaults` list that specifies base configuration snippets for environments, models, hybrid execution engines, and synchronization utilities [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-7]().

**Key Architectural Elements:**
- **Defaults List**: An ordered list of relative paths to config components that are merged sequentially [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-7]().
- **Package Directive (`@`)**: Specifies the destination subtree within the global `DictConfig` where a default configuration is embedded [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:2-6]().
- **Searchpath Resolution**: Configures Hydra's path resolver using OmegaConf environment variable interpolation [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:9-15]().

Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-15]()

---

## Defaults List Structure and Package Directives

The defaults list controls how modular YAML fragments are assembled into a single `DictConfig` object [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-7](). Each entry combines a configuration group path with an optional target namespace via the `@` symbol [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:2-6]().

### Configuration Composition Flow

Title: "Configuration Composition Flow"
```mermaid
graph TD
    MainConfig["EmbodiedAgentConfig<br/>(examples/embodiment/config/libero_10_grpo_openvlaoft.yaml)"]
    
    DefaultsList["DefaultsList<br/>(- env/libero_10@env.train)<br/>(- env/libero_10@env.eval)<br/>(- model/openvla_oft@actor.model)<br/>(- hybrid_engines/fsdp@actor.fsdp_config)<br/>(- weight_syncer/patch_syncer@weight_syncer)"]
    
    EnvTrain["env/libero_10.yaml (train)"]
    EnvEval["env/libero_10.yaml (eval)"]
    ModelCfg["model/openvla_oft.yaml"]
    FsdpCfg["hybrid_engines/fsdp.yaml"]
    SyncerCfg["weight_syncer/patch_syncer.yaml"]
    
    FinalDictConfig["ResolvedDictConfig<br/>(omegaconf.dictconfig.DictConfig)"]
    
    MainConfig --> DefaultsList
    DefaultsList --> EnvTrain
    DefaultsList --> EnvEval
    DefaultsList --> ModelCfg
    DefaultsList --> FsdpCfg
    DefaultsList --> SyncerCfg
    
    EnvTrain -->|"MergedAtEnvTrain"| FinalDictConfig
    EnvEval -->|"MergedAtEnvEval"| FinalDictConfig
    ModelCfg -->|"MergedAtActorModel"| FinalDictConfig
    FsdpCfg -->|"MergedAtActorFsdpConfig"| FinalDictConfig
    SyncerCfg -->|"MergedAtWeightSyncer"| FinalDictConfig
```

Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-7]()

**Composition Mapping Table:**

| Defaults Entry | Source YAML File | Target Path in `DictConfig` |
|----------------|------------------|-----------------------------|
| `- env/libero_10@env.train` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:2]() | `env/libero_10.yaml` | `cfg.env.train` |
| `- env/libero_10@env.eval` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:3]() | `env/libero_10.yaml` | `cfg.env.eval` |
| `- model/openvla_oft@actor.model` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:4]() | `model/openvla_oft.yaml` | `cfg.actor.model` |
| `- hybrid_engines/fsdp@actor.fsdp_config` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:5]() | `hybrid_engines/fsdp.yaml` | `cfg.actor.fsdp_config` |
| `- weight_syncer/patch_syncer@weight_syncer` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:6]() | `weight_syncer/patch_syncer.yaml` | `cfg.weight_syncer` |

Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-7]()

---

## Searchpath Resolution and Environment Variables

Hydra resolves configuration group requests by checking directories registered in `hydra.searchpath` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:9-15](). RLinf uses OmegaConf string interpolation with environment variables (such as `${oc.env:EMBODIED_PATH}`) to dynamically locate config stores [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:13-15]().

```yaml
hydra:
  run:
    dir: .
  output_subdir: null
  searchpath:
    - file://${oc.env:EMBODIED_PATH}/config/
```
[examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:9-15]()

When a component loader requests a configuration group (e.g., `model/openvla_oft`), Hydra searches the absolute path resolved from `${oc.env:EMBODIED_PATH}/config/model/openvla_oft.yaml`.

Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:9-15]()

---

## Bridging Configuration Namespaces to Code Entities

A core design pattern in RLinf is the deterministic mapping of composed configuration blocks to runtime worker classes and distributed runners, orchestrated via validation and placement utilities [rlinf/config.py:1-40]().

### Configuration Namespace to Code Entity Association

Title: "Configuration Namespace to Code Entity Association"
```mermaid
graph TD
    ConfigRoot["DictConfig<br/>(omegaconf.dictconfig.DictConfig)"]
    
    SubRunner["cfg.runner<br/>(Task Type & Validation)"]
    SubActor["cfg.actor<br/>(Actor Model & Placement)"]
    SubEnv["cfg.env<br/>(Train/Eval Environments)"]
    SubRollout["cfg.rollout<br/>(Rollout Model & Backend)"]
    SubReward["cfg.reward<br/>(Reward Model / API)"]
    
    Validator["validate_cfg<br/>(rlinf/config.py)"]
    Placement["HybridComponentPlacement<br/>(rlinf/utils/placement.py)"]
    ClusterManager["Cluster<br/>(rlinf/scheduler/cluster.py)"]
    
    RunnerEntity["EmbodiedRunner<br/>(rlinf/runners/embodied_runner.py)"]
    ActorEntity["FSDPActor<br/>(rlinf/workers/actor/fsdp_actor_worker.py)"]
    EnvEntity["EnvWorker<br/>(rlinf/workers/env/env_worker.py)"]
    RolloutEntity["MultiStepRolloutWorker<br/>(rlinf/workers/rollout/hf/huggingface_worker.py)"]
    
    ConfigRoot --> Validator
    Validator --> SubRunner
    Validator --> SubActor
    Validator --> SubEnv
    Validator --> SubRollout
    Validator --> SubReward
    
    SubRunner -->|"InitializesLifecycle"| RunnerEntity
    SubActor -->|"ConfiguresActorGroup"| ActorEntity
    SubEnv -->|"BuildsEnvironmentWorkers"| EnvEntity
    SubRollout -->|"BuildsGenerationWorkers"| RolloutEntity
    
    ConfigRoot --> Placement
    Placement --> ClusterManager
    ClusterManager --> RunnerEntity
```

Sources: [rlinf/config.py:1-40](), [rlinf/runners/embodied_runner.py:1-100]()

The `main` function in `examples/embodiment/train_embodied_agent.py` orchestrates the creation of worker groups based on the resolved `cfg` object. For instance, `cfg.actor.group_name` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:116]() directly maps to the `name` argument when launching the actor worker group [examples/embodiment/train_embodied_agent.py:105](). Similarly, `cfg.env.group_name` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:70]() and `cfg.rollout.group_name` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:98]() are used to name their respective worker groups [examples/embodiment/train_embodied_agent.py:135](), [examples/embodiment/train_embodied_agent.py:128]().

The `HybridComponentPlacement` class [rlinf/utils/placement.py:34-37]() uses the `cfg.cluster.component_placement` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:18-20]() to determine how workers are distributed across available hardware. For example, `actor,env,rollout: all` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:19]() indicates that all components should be placed on all available devices. More granular control is shown in other configs, such as `actor: 0-7`, `env: 0-3`, `rollout: 4-7` [examples/embodiment/config/maniskill_ppo_openvla.yaml:19-21](), which explicitly assigns GPU ranges to different worker types.

The `SupportedModel` class [rlinf/config.py:49-85]() and model registry structures provide a registry for various model types, ensuring that the `model_type` specified in the configuration (e.g., `actor.model.model_type: "openvla_oft"` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:127]()) corresponds to an available model builder [rlinf/config.py:88-138]().

Sources: [rlinf/config.py:49-85](), [rlinf/config.py:88-138](), [rlinf/runners/embodied_runner.py:57-77](), [rlinf/workers/actor/fsdp_actor_worker.py:99-117](), [rlinf/workers/env/env_worker.py:46-75](), [rlinf/workers/rollout/hf/huggingface_worker.py:48-68](), [examples/embodiment/train_embodied_agent.py:34-45](), [examples/embodiment/train_embodied_agent.py:104-106](), [examples/embodiment/train_embodied_agent.py:126-130](), [examples/embodiment/train_embodied_agent.py:133-136](), [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:18-20](), [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:70](), [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:98](), [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:116](), [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:127](), [examples/embodiment/config/maniskill_ppo_openvla.yaml:19-21](), [rlinf/utils/placement.py:34-37]()

---

## Configuration Validation and Override Priorities

Once Hydra completes composition, the resulting `DictConfig` is processed for validation and distributed cluster initialization [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-15](). Helper functions such as `validate_fsdp_wrapper_config` [rlinf/config.py:32]() are called to perform domain-specific validation on the composed configuration options.

**Override Precedence Hierarchy:**
1. **Command-Line Overrides**: Arguments passed directly via CLI (e.g., `python train_embodied_agent.py actor.micro_batch_size=64`) take highest precedence.
2. **Experiment Config Overrides**: Inline assignments within main experiment files override base defaults [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:116-147](). For example, `actor.micro_batch_size: 32` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:120]() overrides any default `micro_batch_size` defined in `hybrid_engines/fsdp.yaml`.
3. **Defaults List Order**: Later entries in the `defaults` list override conflicting parameters from earlier entries [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-7](). For instance, if `env/libero_10@env.train` and `env/libero_10@env.eval` both defined a `max_episode_steps` parameter, the one from `env.eval` would take precedence if it appeared later in the defaults list and targeted the same path.

Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-7](), [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:116-147](), [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:120](), [rlinf/config.py:32]()

---

# Page: Component Placement Strategies

# Component Placement Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/e2e_tests/auto_placement/qwen2.5-1.5b-grpo.yaml](tests/e2e_tests/auto_placement/qwen2.5-1.5b-grpo.yaml)
- [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-collocated-fsdp-sgl.yaml](tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-collocated-fsdp-sgl.yaml)

</details>



This page explains how RLinf assigns hardware accelerators (e.g., GPUs, NPUs) to worker components across single-node and multi-node clusters. It details the placement modes (`COLLOCATED`, `DISAGGREGATED`, `HYBRID`, and `AUTO`) defined in `rlinf/utils/placement.py`, the underlying placement strategy classes (`PackedPlacementStrategy` and `FlexiblePlacementStrategy`), GPU allocation syntax, and cluster resource configuration via `Cluster` and `ClusterConfig`.

Sources: `[rlinf/utils/placement.py:28-118]()`, `[rlinf/scheduler/cluster/cluster.py:1-189]`, `[rlinf/scheduler/cluster/config.py:31-138]()`

---

## Core Components and Placement Configuration

RLinf training pipelines coordinate several worker roles across distributed hardware:
- **Actor Workers**: Execute policy optimization, backward passes, and gradient updates using backend managers like `FSDPModelManager` or `MegatronModelManager`.
- **Rollout Workers**: Generate trajectories via policy inference using specialized engines (`SGLangWorker` or `VLLMWorker`) `[rlinf/workers/rollout/sglang/sglang_worker.py:53-115]()`, `[rlinf/workers/rollout/vllm/vllm_worker.py:45-79]()`.
- **Inference Workers**: Perform standalone evaluation or log probability recomputation.
- **Environment (`Env`) Workers**: Interact with simulators (e.g., ManiSkill, LIBERO) in embodied workflows.
- **Reward Workers**: Compute reward signals or manage API-based scoring.

Component placement is defined in Hydra configuration files through the `cluster.component_placement` dictionary, which is parsed by `ModelParallelComponentPlacement` or `HybridComponentPlacement` to allocate hardware resources `[rlinf/utils/placement.py:28-118]()`.

Sources: `[rlinf/utils/placement.py:28-118]()`, `[rlinf/workers/rollout/sglang/sglang_worker.py:53-115]()`, `[rlinf/workers/rollout/vllm/vllm_worker.py:45-79]()`

---

## GPU Allocation Syntax and Placement Strategies

The scheduler maps user-defined hardware ranges to physical accelerators using strategy classes that inherit from `PlacementStrategy`.

### Packed vs. Flexible Placement

- **`PackedPlacementStrategy`**: Allocates hardware contiguously. It fills up available hardware ranks on a node before moving to the next node. Supports `num_hardware_per_process` (for tensor parallelism) and `stride` (for non-contiguous grouped allocation) `[rlinf/scheduler/placement/packed.py:22-148]()`.
- **`FlexiblePlacementStrategy`**: Accepts an explicit list of lists containing *global* or *node-group-local* hardware ranks for each process (`hardware_ranks_list`). It verifies that all hardware ranks assigned to a single process reside on the exact same physical node.

### Allocation Syntax Summary

| Syntax Pattern | Code Representation | Description |
|----------------|---------------------|-------------|
| Single Index | `actor: 0` | Allocates global accelerator rank 0 to actor workers. |
| Range String | `rollout: 0-1` | Allocates a contiguous block of accelerators from rank 0 through 1. |
| Group Sharing | `actor,env,rollout: 0-3` | Shares the specified hardware block across multiple component types. |

### GPU Allocation and Strategy Mapping Diagram

Title: "GPU Allocation and Strategy Mapping"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        YAMLConfig["cluster.component_placement YAML"]
    end

    subgraph "Code_Entity_Space"
        CC["ClusterConfig rlinf/scheduler/cluster/config.py"]
        PPS["PackedPlacementStrategy rlinf/scheduler/placement/packed.py"]
        FPS["FlexiblePlacementStrategy rlinf/scheduler/placement/flexible.py"]
        MPCP["ModelParallelComponentPlacement rlinf/utils/placement.py"]
    end

    YAMLConfig --> CC
    CC --> PPS
    CC --> FPS
    PPS --> MPCP
    FPS --> MPCP
```
Sources: `[rlinf/scheduler/cluster/config.py:68-138]()`, `[rlinf/utils/placement.py:28-118]()`, `[tests/unit_tests/test_cluster_config.py:68-156]()`

---

## Placement Modes

RLinf supports multiple component placement modes defined in `PlacementMode` `[rlinf/utils/placement.py:30-44]()`:

### COLLOCATED Mode
All components (such as actor and rollout) share the exact same set of GPUs `[rlinf/utils/placement.py:30-44]()`. This is configured in YAML by assigning multiple components to the same GPU range, for example:
```yaml
cluster:
  component_placement:
    actor,rollout,reward: all
```
- **Rollout Sync**: Uses `RolloutSyncMode.COLLOCATED`, where rank mapping uses `dict[int, tuple[int, int]]`. No inter-rank communication is required for weights; synchronization is conducted via fast CUDA IPC or pointer sharing `[rlinf/utils/placement.py:46-66]()`. The `CollocateRankMapper` class handles this mapping `[rlinf/workers/rollout/utils.py:136-170]()`.

### DISAGGREGATED Mode
Each component has its own dedicated, non-overlapping set of GPUs `[rlinf/utils/placement.py:30-44]()`. This is configured in YAML by assigning different components to distinct GPU ranges:
- **Rollout Sync**: Uses `RolloutSyncMode.DISAGGREGATED`, where rank mapping uses `dict[int, list[tuple[int, int]]]`. Actor ranks all-gather weights across their TP group and transmit them to rollout engines via NCCL or direct messaging `[rlinf/utils/placement.py:46-66]()`, `[rlinf/workers/rollout/utils.py:172-180]()`. The `DisaggRankMapper` class handles this mapping `[rlinf/workers/rollout/utils.py:172-201]()`.

### HYBRID Mode
Allows components to run on flexible, overlapping or dynamic sets of GPUs across the cluster `[rlinf/utils/placement.py:30-44]()`.

### AUTO Mode
Automatically chooses the placement mode and dynamic scaling behavior based on component placement configuration and graph dependencies `[rlinf/utils/placement.py:30-44]()`. For instance, `SGLangWorker` and `VLLMWorker` check `self._placement.is_auto` to instantiate a `RolloutScalingScheduler` `[rlinf/workers/rollout/sglang/sglang_worker.py:109-123]()`, `[rlinf/workers/rollout/vllm/vllm_worker.py:76-88]()`.

### Placement Mode and Rank Mapping Architecture Diagram

Title: "Placement Mode and Rank Mapping Architecture"
```mermaid
graph TD
    subgraph "RLinf System"
        Driver["Driver Manager"]
        ClusterSingleton["Cluster rlinf/scheduler/cluster/cluster.py"]
        ModelParallelPlacement["ModelParallelComponentPlacement rlinf/utils/placement.py"]
        RankMapperClass["RankMapper rlinf/workers/rollout/utils.py"]
        CollocateMapper["CollocateRankMapper rlinf/workers/rollout/utils.py"]
        DisaggMapper["DisaggRankMapper rlinf/workers/rollout/utils.py"]
        SGLangWorker["SGLangWorker rlinf/workers/rollout/sglang/sglang_worker.py"]
        VLLMWorker["VLLMWorker rlinf/workers/rollout/vllm/vllm_worker.py"]
    end

    Driver --> ClusterSingleton: "Initializes with config"
    ClusterSingleton --> ModelParallelPlacement: "Resolves component_placement"

    ModelParallelPlacement --> RankMapperClass
    RankMapperClass --> CollocateMapper
    RankMapperClass --> DisaggMapper

    CollocateMapper --> SGLangWorker
    DisaggMapper --> SGLangWorker
    CollocateMapper --> VLLMWorker
    DisaggMapper --> VLLMWorker

    SGLangWorker --> RolloutScalingScheduler["RolloutScalingScheduler rlinf/scheduler/dynamic_scheduler/manager.py"]
    VLLMWorker --> RolloutScalingScheduler
```
Sources: `[rlinf/utils/placement.py:28-84]()`, `[rlinf/workers/rollout/utils.py:91-201]()`, `[rlinf/workers/rollout/sglang/sglang_worker.py:109-123]()`, `[rlinf/workers/rollout/vllm/vllm_worker.py:76-88]()`

---

## Cluster Resource Management and Node Discovery

Physical cluster topology, node groups, and environment variables are managed by the singleton `Cluster` class and parsed via `ClusterConfig`.

### Key Configuration Classes
- **`ClusterConfig`**: Parses cluster-level parameters including total nodes (`num_nodes`) and node groups (`node_groups`) `[tests/unit_tests/test_cluster_config.py:68-114]()`.
- **`NodeGroupConfig`**: Defines collections of nodes sharing identical hardware capabilities or labels (e.g., `gpu_nodes`, `robot_nodes`) `[rlinf/scheduler/cluster/config.py:68-138]()`.
- **`NodeGroupEnvConfig`**: Manages node-specific environment overrides (`env_vars`) and custom Python interpreter paths (`python_interpreter_path`) `[rlinf/scheduler/cluster/config.py:31-65]()`.

Sources: `[rlinf/scheduler/cluster/cluster.py:118-189]()`, `[rlinf/scheduler/cluster/config.py:31-138]`, `[tests/unit_tests/test_cluster_config.py:68-114]()`

---

## Multi-Node Distributed Training Configuration

Configuring multi-node training requires specifying node groups and rank distributions within the cluster configuration structure.

### Multi-Node YAML Structure Example
```yaml
num_nodes: 4
cluster:
  component_placement:
    actor: "0-1"
    rollout: "2-3"
  node_groups:
    - label: "gpu_nodes"
      node_ranks: "0-1"
      hardware:
        type: "NvidiaGPU"
    - label: "robot_nodes"
      node_ranks: "2-3"
      hardware:
        type: "Franka"
        configs:
          - node_rank: 2
            robot_ip: "10.10.10.1"
          - node_rank: 3
            robot_ip: "10.10.10.2"
```

### Multi-Node Validation and Resolution
- `ClusterConfig.from_dict_cfg()` validates that node ranks specified in `node_groups` do not exceed `num_nodes` and checks for overlapping allocations `[tests/unit_tests/test_cluster_config.py:68-156]()`.
- Ray runtime environments and environment variables (such as `ClusterEnvVar.NODE_RANK` and `ClusterEnvVar.COMM_NET_DEVICES`) are propagated to workers during initialization via `Cluster` `[rlinf/scheduler/cluster/cluster.py:51-110]()`.
- The `_derive_rollout_node_layout` function in `rlinf/utils/placement.py` determines if a model instance spans multiple nodes (`cross_node`) and calculates the GPU share per node and per process. This is crucial for configuring distributed inference engines like SGLang `[rlinf/utils/placement.py:108-161]()`. The `rollout_backend_supports_cross_node_instances` function checks if the configured rollout backend (e.g., SGLang server) supports multi-node instances `[rlinf/utils/placement.py:164-173]()`.

Sources: `[rlinf/scheduler/cluster/cluster.py:51-110]()`, `[rlinf/scheduler/cluster/config.py:68-138]()`, `[tests/unit_tests/test_cluster_config.py:68-156]()`, `[rlinf/utils/placement.py:108-173]()`

---

# Page: Algorithm and Model Configuration

# Algorithm and Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/reference/algorithms/ppo.rst](docs/source-en/rst_source/reference/algorithms/ppo.rst)
- [docs/source-zh/rst_source/reference/algorithms/ppo.rst](docs/source-zh/rst_source/reference/algorithms/ppo.rst)
- [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml](examples/agent/searchr1/config/train_qwen2.5_ppo.yaml)
- [examples/agent/searchr1/run_train.sh](examples/agent/searchr1/run_train.sh)
- [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml](examples/embodiment/config/libero_10_grpo_openvlaoft.yaml)
- [rlinf/algorithms/utils.py](rlinf/algorithms/utils.py)

</details>



## Purpose and Scope

This page documents the technical configuration of reinforcement learning algorithms (such as PPO, GRPO, and actor-critic methods), model architectures (Vision-Language-Action models like OpenVLA-OFT, OpenPI `pi0` / `pi0.5`, Qwen2.5, and MLP policies), training hyperparameters, and rollout sampling parameters in RLinf. It covers the structure and schema of configuration blocks including `algorithm`, `actor.model`, `rollout.model`, `actor.optim`, and rollout/cluster settings as defined across embodied and agentic YAML configuration files.

Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-152](), [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:45-162]()

---

## Configuration Architecture Overview

RLinf uses Hydra-based hierarchical composition to assemble runtime settings. The configuration is parsed, mapped via data transforms, and dispatched to execution runners and algorithm modules.

### Code-Entity Mapping Diagram: Configuration to System Classes
Title: "Configuration Sections and Associated Code Entities"
```mermaid
graph TB
    subgraph "Natural Language Space"
        A["algorithm settings<br/>(adv_type, loss_type, gamma)"]
        B["actor.model settings<br/>(model_type, precision)"]
        C["actor.optim settings<br/>(lr, clip_grad, adam_beta1)"]
        D["rollout settings<br/>(generation_backend, pipeline_stage_num)"]
        E["env settings<br/>(total_num_envs, max_episode_steps)"]
    end
    subgraph "Code Entity Space"
        F["rlinf.algorithms.utils.preprocess_embodied_advantages_inputs<br/>(data transform)"]
        G["rlinf.models.get_model<br/>(BasePolicy, FSDPModelManager)"]
        H["rlinf.hybrid_engines.fsdp.fsdp_model_manager.FSDPModelManager<br/>(optimizer setup)"]
        I["rlinf.workers.rollout.hf.MultiStepRolloutWorker<br/>(model inference)"]
        J["rlinf.workers.env.EnvWorker<br/>(environment interaction)"]
    end
    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```
Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:39-68](), [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:116-147](), [rlinf/algorithms/utils.py:115-179]()

---

## RL Algorithm Types and Hyperparameters

RLinf supports diverse reinforcement learning algorithms spanning on-policy policy gradient methods (PPO, GRPO) and actor-critic variants. The `algorithm` section in the configuration defines the core RL parameters.

### Algorithm Hyperparameter Structure
Title: "Algorithm Configuration Hierarchy"
```mermaid
graph LR
    subgraph "AlgorithmConfig"
        A["algorithm section"] --> B["Advantage & Loss<br/>(adv_type, loss_type, gamma, gae_lambda)"]
        A --> C["Policy Clipping & Regularization<br/>(clip_ratio_high, clip_ratio_low, kl_beta, entropy_bonus)"]
        A --> D["Value Function<br/>(value_clip, huber_delta)"]
        A --> E["Reward Processing<br/>(normalize_advantages, filter_rewards, rewards_lower_bound, rewards_upper_bound)"]
        A --> F["Group Sampling<br/>(group_size)"]
    end
```
Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:39-68](), [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:45-82]()

### Core Algorithm Parameters Reference

| Parameter Path | Type | Description | PPO / Agent Example | GRPO / Embodied Example |
|----------------|------|-------------|---------------------|------------------------|
| `algorithm.adv_type` | string | Advantage estimation method | `gae_dynamic` [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:74]() | `grpo` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:49]() |
| `algorithm.loss_type` | string | Loss function formulation | `actor` [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:63]() | `actor` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:50]() |
| `algorithm.gamma` | float | Discount factor for future rewards | `1.0` [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:75]() | `0.99` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:60]() |
| `algorithm.gae_lambda` | float | GAE lambda parameter | `1.0` [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:76]() | `0.95` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:61]() |
| `algorithm.clip_ratio_high` | float | Policy clipping ratio (high) | `0.2` [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:72]() | `0.28` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:54]() |
| `algorithm.kl_beta` | float | KL divergence coefficient | `0.0` [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:65]() | `0.0` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:52]() |
| `algorithm.entropy_bonus` | float | Entropy regularization coefficient | `0.0` [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:68]() | `0` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:53]() |
| `algorithm.value_clip` | float | Value function clipping ratio | `0.5` [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:77]() | `0.2` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:57]() |
| `algorithm.group_size` | int | Group size for sampling | `1` [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:46]() | `8` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:43]() |

Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:39-68](), [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:45-82]()

---

## Model Architectures and Component Configuration

RLinf separates policy definitions for actors, critics, and rollout generators. Models are configured under `actor.model` and `rollout.model`. For embodied tasks using OpenVLA-OFT or OpenPI, specific configuration flags control model paths, max prompt length, and precision. For reasoning tasks, models like Qwen2.5 are configured with `model_type` and `model_path`.

### Model Architecture Resolution Flow
Title: "Model and Data Transform Resolution Flow"
```mermaid
graph TB
    subgraph "Configuration Spec"
        A["model/openvla_oft@actor.model<br/>(model_type: openvla_oft)"] --> B["actor.model<br/>(max_prompt_length: 128)"]
        C["rollout.model<br/>(generation_backend: huggingface)"] --> D["rollout.model.precision<br/>(${actor.model.precision})"]
        E["actor.model<br/>(training_backend: fsdp)"] --> F["actor.fsdp_config<br/>(strategy: fsdp, gradient_checkpointing: True)"]
    end
    subgraph "Code Entity Space"
        B --> G["rlinf.models.embodiment.openvla.openvla_oft_policy<br/>(OpenVLA-OFT Policy)"]
        D --> H["rlinf.workers.rollout.hf.MultiStepRolloutWorker<br/>(Rollout Inference)"]
        F --> I["rlinf.hybrid_engines.fsdp.fsdp_model_manager.FSDPModelManager<br/>(FSDP Management)"]
        G --> J["BasePolicy<br/>(Embodied Policy Integration)"]
        H --> J
        I --> J
    end
```
Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:4-5](), [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:112-147]()

### Key Policy Configuration Options
1. **OpenVLA-OFT**: Configured with `model_type: openvla_oft`, `max_prompt_length`, and precision settings matching FSDP hybrid engine configs [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:125-147]().
2. **Qwen2.5 (Agentic/Reasoning)**: Configured via `model_type: qwen2.5`, `model_path`, sequence lengths (`seq_length`), and Megatron-LM options (`mcore_gpt`, `tensor_model_parallel_size`) [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:132-210]().

Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:116-147](), [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:132-210]()

---

## Training Hyperparameters and Optimization

Optimization settings are specified under `actor.optim`, controlling learning rates, optimizer parameters, gradient clipping, and schedules [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:130-138]().

```yaml
actor:
  micro_batch_size: 32
  global_batch_size: 16384
  seed: 1234
  enable_offload: True

  optim:
    lr: 2.0e-5
    value_lr: 3.0e-3
    adam_beta1: 0.9
    adam_beta2: 0.999
    adam_eps: 1.0e-08
    weight_decay: 0.01
    clip_grad: 1.0
```

For distributed optimizer setups, parameters like `weight_decay`, `adam_beta1`, and `clip_grad` are fine-tuned per task and model architecture [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:130-138]().

Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:130-138](), [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:176-194]()

---

## Rollout and Sampling Parameters

Rollout generation is configured under the `rollout` block, defining generation backends (`huggingface`, `vllm`, `sglang`), offloading options, and pipeline parallelism stages [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:98-111](). For reasoning tasks, `rollout.sampling_params` specifies detailed sampling strategies like `temperature`, `top_k`, `top_p`, and `max_new_tokens` [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:84-93]().

### Rollout Configuration Parameters Table

| Parameter Path | Type | Description | Embodied Example Value | Reasoning Example Value |
|----------------|------|-------------|------------------------|-------------------------|
| `rollout.generation_backend` | string | Inference generation engine | `huggingface` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:108]() | N/A |
| `rollout.rollout_backend` | string | Inference generation engine for reasoning | N/A | `sglang` [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:144]() |
| `rollout.enable_offload` | bool | Enable CPU offloading for inference weights | `True` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:109]() | N/A |
| `rollout.pipeline_stage_num` | int | Pipeline parallelism stages for rollout | `1` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:110]() | `1` [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:153]() |
| `rollout.sampling_params.do_sample` | bool | Enable sampling | `True` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:100]() | `true` [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:85]() |
| `rollout.sampling_params.temperature` | float | Sampling temperature | `1.6` [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:101]() | `1.0` [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:86]() |
| `rollout.sampling_params.max_new_tokens` | int | Maximum new tokens to generate | N/A | `3000` [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:90]() |

Sources: [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:98-111](), [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:84-93](), [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml:144-153]()

---

# Page: Core Infrastructure

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/resources/faq.rst](docs/source-en/rst_source/resources/faq.rst)
- [docs/source-zh/rst_source/resources/faq.rst](docs/source-zh/rst_source/resources/faq.rst)
- [rlinf/scheduler/collective/multi_channel_pg.py](rlinf/scheduler/collective/multi_channel_pg.py)
- [tests/unit_tests/test_comm.py](tests/unit_tests/test_comm.py)

</details>



This page documents the distributed infrastructure layer (`rlinf/scheduler/`) that underlies all training and execution in RLinf. The infrastructure provides the foundational primitives for cluster management, remote process orchestration, and high-performance communication across heterogeneous hardware.

Both embodied RL workflows (see [Embodied RL](#6)) and agentic/reasoning workflows (see [Agentic and Reasoning RL](#7)) utilize these primitives to achieve backend-agnostic distributed execution.

---

## Overview

RLinf's core infrastructure enables distributed execution across heterogeneous hardware (GPU clusters, simulators, real robots) via a layered architecture:

| Layer | Responsibility | Key Classes/Files |
|---|---|---|
| **Cluster Discovery** | Ray initialization, node enumeration, hardware detection | `Cluster`, `ClusterEnvVar`, `load_user_extension_module` [rlinf/scheduler/cluster/cluster.py:118-121](), [rlinf/scheduler/cluster/utils.py:77-78]() |
| **Worker Abstraction** | Remote process lifecycle, `RANK`/`WORLD_SIZE` setup, failure handling | `Worker`, `WorkerGroup`, `WorkerMeta` [rlinf/scheduler/worker/worker.py:111-112](), [rlinf/scheduler/worker/worker_group.py:40-41]() |
| **Communication** | Async queues (`Channel`), P2P tensors (`CollectiveGroup`), NCCL backends | `Channel`, `ChannelWorker`, `CollectiveGroup`, `AsyncWork` [rlinf/scheduler/channel/channel.py:45-45](), [rlinf/scheduler/channel/channel_worker.py:29-29](), [rlinf/scheduler/collective/collective_group.py:122-122]() |
| **Hardware Abstraction** | Accelerator detection, environment variable management | `AcceleratorUtil`, `AcceleratorType`, `HardwareInfo` [rlinf/scheduler/worker/worker.py:39-39]() |

All public infrastructure APIs are exposed through `rlinf.scheduler` [rlinf/scheduler/__init__.py:1-93](). Global management services such as worker lookups are coordinated via `WorkerAddress` and `WorkerInfo` [rlinf/scheduler/manager/worker_manager.py:22-181]().

Sources: [rlinf/scheduler/cluster/cluster.py:118-121](), [rlinf/scheduler/cluster/utils.py:77-78](), [rlinf/scheduler/worker/worker.py:39-39](), [rlinf/scheduler/worker/worker.py:111-112](), [rlinf/scheduler/worker/worker_group.py:40-41](), [rlinf/scheduler/channel/channel.py:45-45](), [rlinf/scheduler/channel/channel_worker.py:29-29](), [rlinf/scheduler/collective/collective_group.py:122-122](), [rlinf/scheduler/__init__.py:1-93](), [rlinf/scheduler/manager/worker_manager.py:22-181]()

### Code Organization Map

The following diagram maps conceptual subsystems to their implementation files and primary classes, bridging natural language concepts to codebase entities.

**Diagram: rlinf/scheduler Package Structure and Key Classes**

```mermaid
graph TB
    subgraph "rlinf/scheduler/ (Package Root)"
        INIT["__init__.py"]
    end

    subgraph "cluster/ (Node Discovery)"
        ClusterPy["cluster.py"]
        UtilsPy["utils.py"]
    end

    subgraph "worker/ (Process Abstraction)"
        WorkerPy["worker.py"]
        WGP["worker_group.py"]
        RoutingPy["routing.py"]
    end

    subgraph "manager/ (Global Coordination)"
        WorkerMgrPy["worker_manager.py"]
    end

    subgraph "channel/ (FIFO Queues)"
        ChannelPy["channel.py"]
        ChannelWorkerPy["channel_worker.py"]
    end

    subgraph "collective/ (Tensor P2P)"
        CollGroupPy["collective_group.py"]
        AsyncWorkPy["async_work.py"]
    end

    INIT -->|"exports"| ClusterPy
    INIT -->|"exports"| WorkerPy
    INIT -->|"exports"| ChannelPy
    INIT -->|"exports"| CollGroupPy
    INIT -->|"exports"| WorkerMgrPy
    
    ClusterPy -->|"uses"| UtilsPy
    WorkerPy -->|"uses"| WGP
    WorkerPy -->|"uses"| RoutingPy
    ChannelPy -->|"uses"| ChannelWorkerPy
    CollGroupPy -->|"uses"| AsyncWorkPy
```

Sources: [rlinf/scheduler/cluster/cluster.py:118-121](), [rlinf/scheduler/cluster/utils.py:77-78](), [rlinf/scheduler/worker/worker.py:52-62](), [rlinf/scheduler/worker/worker.py:111-112](), [rlinf/scheduler/worker/worker_group.py:40-41](), [rlinf/scheduler/worker/routing.py:41-42](), [rlinf/scheduler/manager/worker_manager.py:22-181](), [rlinf/scheduler/channel/channel.py:45-45](), [rlinf/scheduler/channel/channel_worker.py:29-29](), [rlinf/scheduler/collective/collective_group.py:122-122](), [rlinf/scheduler/collective/async_work.py:28-29](), [rlinf/scheduler/collective/async_work.py:61-61]()

---

## 3.1 Distributed Scheduler

The `Cluster` class manages Ray initialization, node enumeration, and hardware detection across the cluster. It acts as the central resource manager that provisions nodes and assigns placement strategies for remote actors [rlinf/scheduler/cluster/cluster.py:118-121](). It also defines environment variables via `ClusterEnvVar` [rlinf/scheduler/cluster/cluster.py:51-108]() that influence worker behavior and cluster configuration.

For details, see [Distributed Scheduler](#3.1).

Sources: [rlinf/scheduler/cluster/cluster.py:51-108](), [rlinf/scheduler/cluster/cluster.py:118-121]()

---

## 3.2 Worker Groups and Lifecycle

The `Worker` base class [rlinf/scheduler/worker/worker.py:111-112]() and `WorkerGroup` container [rlinf/scheduler/worker/worker_group.py:40-41]() abstract remote Ray actors into manageable collective process groups. `WorkerMeta` wraps worker methods to capture `SystemExit` exceptions and log tracebacks, ensuring robust distributed execution [rlinf/scheduler/worker/worker.py:52-62]().

For details, see [Worker Groups and Lifecycle](#3.2).

Sources: [rlinf/scheduler/worker/worker.py:52-62](), [rlinf/scheduler/worker/worker.py:111-112](), [rlinf/scheduler/worker/worker_group.py:40-41]()

---

## 3.3 Communication Primitives

RLinf provides `Channel` for asynchronous FIFO queue-based messaging [rlinf/scheduler/channel/channel.py:45-45]() and `CollectiveGroup` for high-performance tensor communication [rlinf/scheduler/collective/collective_group.py:122-122](). Both subsystems utilize `AsyncFuncWork` [rlinf/scheduler/collective/async_work.py:61-61]() and `CollectiveWorkQueue` [rlinf/scheduler/collective/collective_group.py:122-122]() to unify blocking and non-blocking execution modes. `Channel` supports key-based routing and weighted batch processing [rlinf/scheduler/channel/channel.py:60-63]().

**Diagram: Communication Primitives and Async Execution Flow**

```mermaid
graph TB
    subgraph "Queue Communication"
        ChannelObj["Channel<br/>rlinf/scheduler/channel/channel.py"] --> LocalChan["LocalChannel<br/>rlinf/scheduler/channel/channel_worker.py"]
        LocalChan --> PeekQ["PeekQueue<br/>rlinf/scheduler/channel/channel_worker.py"]
    end

    subgraph "Tensor P2P Communication"
        CollGroup["CollectiveGroup<br/>rlinf/scheduler/collective/collective_group.py"] --> WorkQ["CollectiveWorkQueue<br/>rlinf/scheduler/collective/collective_group.py"]
        WorkQ --> AsyncFuncWork["AsyncFuncWork<br/>rlinf/scheduler/collective/async_work.py"]
    end

    ChannelObj -.->|"interoperates"| AsyncFuncWork
    CollGroup -.->|"uses"| AsyncFuncWork
```

Sources: [rlinf/scheduler/channel/channel.py:45-45](), [rlinf/scheduler/channel/channel.py:60-63](), [rlinf/scheduler/channel/channel_worker.py:29-29](), [rlinf/scheduler/channel/channel_worker.py:80-80](), [rlinf/scheduler/collective/collective_group.py:122-122](), [rlinf/scheduler/collective/async_work.py:28-29](), [rlinf/scheduler/collective/async_work.py:61-61]()

For details, see [Communication Primitives](#3.3).

---

## 3.4 Hardware Abstraction Layer

The Hardware Abstraction Layer (HAL) provides `AcceleratorUtil` and `HardwareInfo` to inspect and configure accelerators (NVIDIA, AMD, Ascend, MUSA, Intel, Kunlun, MetaX) and environment variables uniformly across nodes [rlinf/scheduler/worker/worker.py:39-39](). It also manages `CollectiveGroupOptions` for fine-grained control over accelerator communication, such as `accel_cluster_size` and `is_high_priority_stream` [rlinf/scheduler/collective/collective_group.py:86-121]().

For details, see [Hardware Abstraction Layer](#3.4).

Sources: [rlinf/scheduler/worker/worker.py:39-39](), [rlinf/scheduler/collective/collective_group.py:86-121]()

---

## 3.5 Data Structures and I/O

Core structures such as `TensorData` [rlinf/scheduler/collective/collective_group.py:50-84]() and nested dataclass serialization helpers like `pack_dataclass_tensors` and `unpack_dataclass_tensors` [rlinf/scheduler/cluster/utils.py:32-33]() optimize tensor packing, offloading, and observation compression for efficient distributed exchange. `TensorPlaceholder` [rlinf/scheduler/cluster/utils.py:32-33]() is used to mark positions of tensors removed from transport skeletons.

For details, see [Data Structures and I/O](#3.5).

Sources: [rlinf/scheduler/collective/collective_group.py:50-84](), [rlinf/scheduler/cluster/utils.py:32-33]()

---

# Page: Distributed Scheduler

# Distributed Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/resources/faq.rst](docs/source-en/rst_source/resources/faq.rst)
- [docs/source-zh/rst_source/resources/faq.rst](docs/source-zh/rst_source/resources/faq.rst)
- [rlinf/scheduler/collective/multi_channel_pg.py](rlinf/scheduler/collective/multi_channel_pg.py)
- [tests/e2e_tests/dynamic_scheduler/qwen2.5-1.5b-grpo-dynamic-mg-sgl.yaml](tests/e2e_tests/dynamic_scheduler/qwen2.5-1.5b-grpo-dynamic-mg-sgl.yaml)
- [tests/unit_tests/test_comm.py](tests/unit_tests/test_comm.py)

</details>



## Purpose and Scope
This page covers the core distributed infrastructure of RLinf: the `Cluster` [rlinf/scheduler/cluster/cluster.py:118-120]() singleton, node discovery via `NodeProbe` and `NodeInfo`/`NodeGroupInfo` [rlinf/scheduler/cluster/node.py:38-112](), resource allocation, hardware abstraction, manager services, and how the scheduler manages Ray actors, worker groups, and static/dynamic placement strategies.

Communication primitives (`Channel`, `CollectiveGroup`, `AsyncWork`) are described in [3.3 Communication Primitives](). GPU/node placement modes (`COLLOCATED`, `DISAGGREGATED`, etc.) are described in [2.2 Component Placement Strategies]().

Sources: [rlinf/scheduler/cluster/cluster.py:118-120](), [rlinf/scheduler/cluster/node.py:38-112]()

---

## Cluster Singleton and Initialization

`Cluster` [rlinf/scheduler/cluster/cluster.py:118-120]() is a singleton class managing cluster resources for Ray workers. When initialized via `Cluster(num_nodes, cluster_cfg)` [rlinf/scheduler/cluster/cluster.py:181-189](), it connects to or starts a Ray cluster using `ray.init` within the `Cluster.NAMESPACE` [rlinf/scheduler/cluster/cluster.py:121-122](), handles namespace conflicts through `NamespaceConflictError` [rlinf/scheduler/cluster/cluster.py:148-150](), discovers hardware across nodes [rlinf/scheduler/cluster/node.py:15-32](), and instantiates manager actors.

### Architecture and Class Relationships

Title: "SchedulerLayerClassRelationships"
```mermaid
graph TD
    Cluster["Cluster rlinf/scheduler/cluster/cluster.py:118"]
    NodeInfo["NodeInfo rlinf/scheduler/cluster/node.py:38"]
    NodeGroupInfo["NodeGroupInfo rlinf/scheduler/cluster/node.py:112"]
    Worker["Worker rlinf/scheduler/worker/worker.py:111"]
    WorkerMeta["WorkerMeta rlinf/scheduler/worker/worker.py:52"]
    Manager["Manager rlinf/scheduler/manager/manager.py:27"]
    ManagerProxy["ManagerProxy rlinf/scheduler/manager/manager.py:28"]
    ProxyMethod["ProxyMethod rlinf/scheduler/manager/manager.py:57"]
    WorkerManager["WorkerManager rlinf/scheduler/manager/worker_manager.py:21"]
    CollectiveManager["CollectiveManager rlinf/scheduler/manager/manager.py:27"]
    DeviceLockManager["DeviceLockManager rlinf/scheduler/manager/lock_manager.py:88"]
    PortLockManager["PortLockManager rlinf/scheduler/manager/lock_manager.py:136"]

    Cluster --> Manager
    Cluster --> NodeGroupInfo
    NodeGroupInfo --> NodeInfo
    Worker --> Cluster
    ManagerProxy --> Manager
    Manager --> ProxyMethod
    WorkerMeta --> Worker

    WorkerManager --|> Manager
    CollectiveManager --|> Manager
    DeviceLockManager --|> Manager
    PortLockManager --|> Manager
```
Sources: [rlinf/scheduler/cluster/cluster.py:118-181](), [rlinf/scheduler/cluster/node.py:38-134](), [rlinf/scheduler/worker/worker.py:51-110](), [rlinf/scheduler/manager/manager.py:27-106](), [rlinf/scheduler/manager/lock_manager.py:88-142]()

### Manager Services

Managers are implemented as Ray actors that offer a `ManagerProxy` [rlinf/scheduler/manager/manager.py:27-28]() for workers to access global state. The proxy handles remote calls by wrapping class methods into `ProxyMethod` calls [rlinf/scheduler/manager/manager.py:57-61]() that invoke `ray.get` on remote actor handles [rlinf/scheduler/manager/manager.py:63-67]().

| Manager | Purpose | File |
|---|---|---|
| `WorkerManager` | Tracks all worker metadata and addressing across the cluster. | [rlinf/scheduler/manager/worker_manager.py:21-21]() |
| `CollectiveManager` | Tracks NCCL/Gloo process group initialization state. | [rlinf/scheduler/manager/manager.py:27]() |
| `DeviceLockManager` | Distributed mutex for GPU device IDs across the cluster. | [rlinf/scheduler/manager/lock_manager.py:88-88]() |
| `PortLockManager` | Distributed mutex for TCP ports to prevent conflicts. | [rlinf/scheduler/manager/lock_manager.py:136-136]() |
| `NetEmulationManager` | Simulates network conditions (delay, bandwidth) for testing. | [rlinf/scheduler/manager/manager.py:27]() |
| `Tracer` | Collects Chrome Trace events across all workers to a JSONL file. | [rlinf/scheduler/manager/manager.py:27]() |

Sources: [rlinf/scheduler/cluster/cluster.py:118-181](), [rlinf/scheduler/manager/manager.py:94-131](), [rlinf/scheduler/manager/lock_manager.py:88-142]()

### Cluster Environment Variables

`ClusterEnvVar` [rlinf/scheduler/cluster/cluster.py:51-52]() defines system-level environment variables prefixed with `{Cluster.SYS_NAME}_` (typically `RLINF_`):

| Env Var | Default | Description |
|---|---|---|
| `RLINF_CATCH_FAILURE` | `"0"` | Catch failures in workers to avoid exiting main process [rlinf/scheduler/cluster/cluster.py:54-55]() |
| `RLINF_LOG_LEVEL` | `"INFO"` | Logging level for cluster and workers [rlinf/scheduler/cluster/cluster.py:57-58]() |
| `RLINF_TIMEOUT` | `"180"` | Timeout for all inter-worker communications [rlinf/scheduler/cluster/cluster.py:60-61]() |
| `RLINF_NODE_RANK` | `None` | Rank of each node in the cluster [rlinf/scheduler/cluster/cluster.py:63-64]() |
| `RLINF_COMM_NET_DEVICES` | `None` | Network devices for inter-node communication [rlinf/scheduler/cluster/cluster.py:66-67]() |
| `RLINF_EXT_MODULE` | `None` | Load extension modules for custom envs/models [rlinf/scheduler/cluster/cluster.py:69-80]() |
| `RLINF_NET_EMULATION` | `"0"` | Whether net emulation is enabled for the run [rlinf/scheduler/cluster/cluster.py:82-87]() |
| `RLINF_PATH_ENV_MERGE_MODE`| `"append"` | Merge strategy for path-like env vars (append/override) [rlinf/scheduler/cluster/cluster.py:89-96]() |
| `RLINF_CODE_WORKING_DIR` | `"0"` | Ship `rlinf` package to workers via Ray `runtime_env` [rlinf/scheduler/cluster/cluster.py:97-108]() |

Sources: [rlinf/scheduler/cluster/cluster.py:51-108]()

---

## Node Discovery and Hardware Abstraction

Title: "NodeDiscoveryAndHardwareMapping"
```mermaid
graph TD
    NodeProbe["NodeProbe rlinf/scheduler/cluster/node.py:38"]
    NodeInfo["NodeInfo rlinf/scheduler/cluster/node.py:38"]
    NodeGroupInfo["NodeGroupInfo rlinf/scheduler/cluster/node.py:112"]
    ClusterConfig["ClusterConfig rlinf/scheduler/cluster/config.py:68"]
    NodeGroupConfig["NodeGroupConfig rlinf/scheduler/cluster/config.py:72"]
    FrankaConfig["FrankaConfig rlinf/robotics/franka.py:26"]

    NodeProbe --> NodeInfo
    NodeInfo --> NodeGroupInfo
    ClusterConfig --> NodeGroupConfig
    NodeGroupConfig --> FrankaConfig
```
`NodeProbe` [rlinf/scheduler/cluster/node.py:38]() launches Ray actors per node to inspect resources, returning `NodeInfo` [rlinf/scheduler/cluster/node.py:38-39]() and `NodeGroupInfo` [rlinf/scheduler/cluster/node.py:111-112]() instances. Configurations are parsed via `ClusterConfig` and `NodeGroupConfig` [rlinf/scheduler/cluster/config.py:68-72]() supporting heterogeneous hardware types such as NVIDIA/AMD GPUs, NPUs, and robotic arms [tests/unit_tests/test_cluster_config.py:66-104]().

Sources: [rlinf/scheduler/cluster/node.py:38-134](), [rlinf/scheduler/cluster/config.py:68-107](), [tests/unit_tests/test_cluster_config.py:66-104]()

---

## Worker Management and Lifecycle

Distributed execution is managed through the `Worker` class [rlinf/scheduler/worker/worker.py:111-112]() and `WorkerGroup` abstractions.

### Worker Metaclass and Failure Handling
The `WorkerMeta` metaclass [rlinf/scheduler/worker/worker.py:51-52]() automatically wraps worker methods to catch `SystemExit` exceptions [rlinf/scheduler/worker/worker.py:64-107](). This behavior is controlled by the `RLINF_CATCH_FAILURE` environment variable [rlinf/scheduler/cluster/cluster.py:54-55]().

Sources: [rlinf/scheduler/cluster/cluster.py:54-55](), [rlinf/scheduler/worker/worker.py:51-110]()

### Addressing, Routing, and Tracing
Workers are addressed using `WorkerAddress` [rlinf/scheduler/manager/worker_manager.py:21](). Routing utilities handle message splitting and plan building:
* `build_send_plan` and `build_recv_plan` [rlinf/scheduler/worker/routing.py:42-43]() facilitate data routing between worker groups.
* `split_channel_message` [rlinf/scheduler/worker/worker.py:41]() distributes large payloads across multiple channels.
* The `Tracer` [rlinf/scheduler/manager/manager.py:27]() provides timeline profiling by collecting events from workers via context managers and forwarding them to the centralized manager actor.

Sources: [rlinf/scheduler/worker/worker.py:41](), [rlinf/scheduler/worker/routing.py:37-50](), [rlinf/scheduler/manager/manager.py:27]()

---

## Resource Locking

To prevent resource contention, RLinf provides distributed locking:
* **`DeviceLockManager`**: Manages accelerator allocation by maintaining a list of `WorkerDeviceLock` objects [rlinf/scheduler/manager/lock_manager.py:88-102](). It allows workers to acquire and release specific accelerator device IDs [rlinf/scheduler/manager/lock_manager.py:103-133]().
* **`PortLockManager`**: Manages TCP port allocation [rlinf/scheduler/manager/lock_manager.py:136](). It includes a `_release_daemon` thread that periodically checks if lock-holding workers are still alive via `Worker.check_worker_alive` [rlinf/scheduler/manager/lock_manager.py:172-187]().

Sources: [rlinf/scheduler/manager/lock_manager.py:88-187]()

---

## Placement Strategies and Dynamic Scheduling

RLinf maps process component groups (`actor`, `env`, `rollout`, `inference`) to hardware resources using placement strategies [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-pipeline-mg-vllm-rollout-logprobs.yaml:11-14](), alongside dynamic scheduling options (`auto_scheduler: True`) defined in cluster configs [tests/e2e_tests/dynamic_scheduler/qwen2.5-1.5b-grpo-dynamic-mg-sgl.yaml:9-20]():

* **`PackedPlacementStrategy`**: Fills nodes sequentially, allowing processes to hold multiple accelerators [rlinf/scheduler/placement/packed.py:22-23](). This strategy maximizes hardware utilization on a node before moving to the next. It supports `start_hardware_rank`, `end_hardware_rank`, `num_hardware_per_process`, and `stride` for fine-grained control over hardware allocation [rlinf/scheduler/placement/packed.py:93-100]().
    Title: "PackedPlacementStrategyExample"
    ```mermaid
    graph TD
        subgraph Node0
            GPU0["GPU0"]
            GPU1["GPU1"]
            GPU2["GPU2"]
            GPU3["GPU3"]
        end
        subgraph Node1
            GPU4["GPU4"]
            GPU5["GPU5"]
            GPU6["GPU6"]
            GPU7["GPU7"]
        end

        WorkerA["WorkerA"]
        WorkerB["WorkerB"]
        WorkerC["WorkerC"]
        WorkerD["WorkerD"]

        GPU0 --- WorkerA
        GPU1 --- WorkerB
        GPU2 --- WorkerC
        GPU3 --- WorkerD
    ```
    *Example*: `PackedPlacementStrategy(start_hardware_rank=0, end_hardware_rank=3)` on a single node with 4 GPUs assigns one GPU to each of four workers [rlinf/scheduler/placement/packed.py:55-59]().
    Sources: [rlinf/scheduler/placement/packed.py:22-149]()

* **`FlexiblePlacementStrategy`**: Allows manual specification of global hardware ranks for each process [rlinf/scheduler/placement/flexible.py:23-24](). It takes a `hardware_ranks_list` where each inner list defines the hardware ranks for a single process [rlinf/scheduler/placement/flexible.py:70-71]().
    Title: "FlexiblePlacementStrategyExample"
    ```mermaid
    graph TD
        subgraph Node0
            GPU0["GPU0"]
            GPU1["GPU1"]
            GPU2["GPU2"]
            GPU3["GPU3"]
        end

        WorkerX["WorkerX"]
        WorkerY["WorkerY"]
        WorkerZ["WorkerZ"]

        GPU0 --- WorkerX
        GPU1 --- WorkerX
        GPU2 --- WorkerY
        GPU3 --- WorkerZ
    ```
    *Example*: `FlexiblePlacementStrategy([[0, 1], [2], [3]])` assigns GPUs 0 and 1 to Worker X, GPU 2 to Worker Y, and GPU 3 to Worker Z [rlinf/scheduler/placement/flexible.py:58-64]().
    Sources: [rlinf/scheduler/placement/flexible.py:23-122]()

* **`NodePlacementStrategy`**: Places workers based on specific node rank lists in conjunction with `component_placement` (e.g., assigning `actor: 0`, `rollout: 1-2`, `inference: 3`) [tests/e2e_tests/dynamic_scheduler/qwen2.5-1.5b-grpo-dynamic-mg-sgl.yaml:15-18]().

Sources: [rlinf/scheduler/placement/packed.py:22-149](), [rlinf/scheduler/placement/flexible.py:23-122](), [tests/e2e_tests/dynamic_scheduler/qwen2.5-1.5b-grpo-dynamic-mg-sgl.yaml:9-20]()

---

# Page: Worker Groups and Lifecycle

# Worker Groups and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/resources/faq.rst](docs/source-en/rst_source/resources/faq.rst)
- [docs/source-zh/rst_source/resources/faq.rst](docs/source-zh/rst_source/resources/faq.rst)
- [evaluations/eval_embodied_agent.py](evaluations/eval_embodied_agent.py)
- [examples/embodiment/train_embodied_agent.py](examples/embodiment/train_embodied_agent.py)
- [rlinf/scheduler/collective/multi_channel_pg.py](rlinf/scheduler/collective/multi_channel_pg.py)
- [rlinf/workers/actor/fsdp_actor_worker.py](rlinf/workers/actor/fsdp_actor_worker.py)
- [rlinf/workers/actor/megatron_actor_worker.py](rlinf/workers/actor/megatron_actor_worker.py)
- [tests/unit_tests/test_comm.py](tests/unit_tests/test_comm.py)

</details>



This page documents the `Worker` and `WorkerGroup` classes that enable distributed computation in RLinf, including worker creation, initialization, addressing, method execution, and failure handling. These abstractions form the foundation for all distributed training and inference operations in the system.

For cluster-level resource management and node allocation, see [3.1 Distributed Scheduler](). For communication primitives between workers, see [3.3 Communication Primitives]().

---

## Worker and WorkerGroup Overview

RLinf provides two core abstractions for distributed execution:

- **`Worker`**: A base class representing a single remote process (Ray actor) that can execute methods and communicate with other workers [rlinf/scheduler/worker/worker.py:111-116](). Inheriting from this class grants a process the ability to run remotely and automatically sets distributed environment variables like `RANK`, `LOCAL_RANK`, and `WORLD_SIZE` [rlinf/scheduler/worker/worker.py:112-114]().
- **`WorkerGroup`**: A generic container managing multiple `Worker` instances that can execute methods collectively across all workers [rlinf/scheduler/worker/worker_group.py:40-41]().

### Key Characteristics

| Aspect | Worker | WorkerGroup |
|--------|--------|-------------|
| **Execution Context** | Single Ray actor process [rlinf/scheduler/worker/worker.py:111]() | Multiple distributed workers [rlinf/scheduler/worker/worker_group.py:40]() |
| **Instantiation** | Via `Worker.create_group().launch()` [rlinf/scheduler/worker/worker.py:144]() | Created by `Worker.create_group()` [rlinf/scheduler/worker/worker_group.py:56-61]() |
| **Method Calls** | Direct (within worker) | Collective across all ranks [rlinf/scheduler/worker/worker_group.py:316-369]() |
| **Communication** | `send()`, `recv()`, `broadcast()` [rlinf/scheduler/worker/worker.py:167-180]() | Method proxying to all workers [rlinf/scheduler/worker/worker_group.py:316-369]() |
| **Environment Variables** | Auto-configured (`RANK`, `WORLD_SIZE`, etc.) [rlinf/scheduler/worker/worker.py:114]() | Manages per-worker env vars [rlinf/scheduler/worker/worker_group.py:261-290]() |

Sources: [rlinf/scheduler/worker/worker.py:110-180](), [rlinf/scheduler/worker/worker_group.py:40-63]()

---

## Architecture: Worker Groups to Ray Actors

The following diagram bridges natural language configuration concepts to code entities by mapping user-defined worker definitions to underlying Ray actors via `WorkerGroup`.

**Worker Group to Code Entity Mapping**
```mermaid
graph TB
    subgraph "UserCodeSpace"
        UserWorker["MyWorker(Worker)<br/>rlinf/scheduler/worker/worker.py"]
    end
    
    subgraph "WorkerGroupManagement"
        WG["WorkerGroup[WorkerClsType]<br/>rlinf/scheduler/worker/worker_group.py"]
        Launch["launch()<br/>rlinf/scheduler/worker/worker_group.py:144"]
        Proxy["_attach_cls_func()<br/>rlinf/scheduler/worker/worker_group.py:316"]
    end
    
    subgraph "SchedulerAndClusterSpace"
        Cluster["Cluster (Singleton)<br/>rlinf/scheduler/cluster/cluster.py"]
        Allocate["allocate()<br/>rlinf/scheduler/cluster/cluster.py"]
    end
    
    subgraph "RayExecutionSpace"
        Actor0["Ray Actor (Rank 0)<br/>Worker.__init__<br/>rlinf/scheduler/worker/worker.py"]
        Actor1["Ray Actor (Rank 1)<br/>Worker.__init__<br/>rlinf/scheduler/worker/worker.py"]
        ActorN["Ray Actor (Rank N-1)<br/>Worker.__init__<br/>rlinf/scheduler/worker/worker.py"]
    end
    
    UserWorker -->|"create_group()"| WG
    WG -->|"launch()"| Launch
    Launch -->|"Request Resources"| Cluster
    
    Cluster -->|"ray.remote().options()"| Actor0
    Cluster -->|"ray.remote().options()"| Actor1
    Cluster -->|"ray.remote().options()"| ActorN
    
    WG -.->|"Method Proxying"| Proxy
    Proxy -->|"remote_call"| Actor0
    Proxy -->|"remote_call"| Actor1
    Proxy -->|"remote_call"| ActorN
```
Sources: [rlinf/scheduler/worker/worker.py:110-143](), [rlinf/scheduler/worker/worker_group.py:144-369]()

---

## Worker Creation and Initialization Lifecycle

The worker lifecycle consists of distinct phases from creation to readiness.

**Worker Initialization Sequence**
```mermaid
sequenceDiagram
    participant User
    participant WG as WorkerGroup
    participant CL as Cluster
    participant RA as RayActorProcess
    participant W as WorkerInstance
    
    User->>WG: create_group(*args, **kwargs)
    Note over WG: Stores worker_cls, args, kwargs
    
    User->>WG: launch(cluster, placement_strategy)
    WG->>CL: get_placement(placement_strategy)
    CL-->>WG: List[WorkerPlacement]
    
    loop For each rank in group
        WG->>CL: allocate(cls, name, node_rank, env_vars)
        CL->>RA: ray.remote(Worker).options(...).remote()
        Note over RA: __new__() called
        RA->>W: _env_setup_before_init()
        Note over W: Reads RANK, WORLD_SIZE
        
        RA->>W: __init__(parent_address, world_size, rank)
        W->>W: _setup_local_rank_world_size()
        W->>W: _setup_accelerator_info()
        W->>W: _setup_logging()
        W->>W: _setup_hardware()
        W->>W: _setup_managers()
        W->>W: _setup_master_address_and_port()
        
        W-->>WG: ActorHandle (WorkerRank)
    end
    
    WG->>WG: _attach_cls_func()
    Note over WG: Wraps methods as WorkerGroupFunc
    
    WG-->>User: WorkerGroup instance
```
Sources: [rlinf/scheduler/worker/worker_group.py:144-314](), [rlinf/scheduler/worker/worker.py:336-517]()

### Initialization Phases

#### Phase 1: WorkerGroup Creation
`Worker.create_group(*args, **kwargs)` returns a `WorkerGroup` instance without starting any remote processes. It stores the class and arguments for later instantiation [rlinf/scheduler/worker/worker_group.py:50-61]().

#### Phase 2: Placement and Allocation
`WorkerGroup.launch()` determines worker placement using a `PlacementStrategy`. For each rank, `Cluster.allocate()` creates a Ray actor with:
- **Node Affinity**: Assigned to physical nodes based on `NodePlacementStrategy` [rlinf/scheduler/placement/placement.py:32-33]().
- **Environment Variables**: Sets `RANK`, `WORLD_SIZE`, `MASTER_ADDR`, etc. [rlinf/scheduler/worker/worker_group.py:261-290]().
- **Hardware Isolation**: Controls `CUDA_VISIBLE_DEVICES` if `isolate_gpu=True` [rlinf/scheduler/worker/worker_group.py:150](), [rlinf/scheduler/worker/worker_group.py:172]().

#### Phase 3: Worker Initialization
When Ray creates each actor, the `Worker` class executes:
1. **`__new__` phase** [rlinf/scheduler/worker/worker.py:336-353](): Calls `_env_setup_before_init()` to read system-critical environment variables before the Python class is fully initialized.
2. **`__init__` phase** [rlinf/scheduler/worker/worker.py:425-517](): 
   - Configures `WorkerAddress` [rlinf/scheduler/worker/worker.py:476-481]().
   - Sets up `AcceleratorManager` and hardware info [rlinf/scheduler/worker/worker.py:493-502]().
   - Configures `MASTER_ADDR` and `MASTER_PORT` for distributed groups [rlinf/scheduler/worker/worker.py:510]().

#### Phase 4: Method Attachment
`_attach_cls_func()` inspects the worker class and wraps all public methods as `WorkerGroupFunc` objects. This allows the `WorkerGroup` to intercept calls and proxy them to all underlying Ray actors [rlinf/scheduler/worker/worker_group.py:316-369]().

Sources: [rlinf/scheduler/worker/worker.py:336-517](), [rlinf/scheduler/worker/worker_group.py:144-369]()

---

## Worker Addressing System

Workers are identified using a hierarchical `WorkerAddress` system, managed by the `WorkerManager`.

### Address Components

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| **Root Group** | `root_group_name` | The unique name of the top-level worker group. |
| **Rank Path** | `rank_path` | A list of integers representing the path in nested groups. |
| **Global Name** | `get_name()` | Colon-separated string format, e.g., `my_group:0:1`. |

**Key Methods:**
- `get_child_address(rank)`: Generates an address for a sub-worker.
- `get_parent_address()`: Navigates up the hierarchy.
- `WorkerAddress.from_name(name)`: Deserializes a string address.

Sources: [rlinf/scheduler/manager/worker_manager.py]()

---

## Method Execution and Proxying

`WorkerGroup` enables calling user-defined methods collectively through automatic proxying.

### Method Execution Logic
1. **Call Interception**: When `worker_group.my_method()` is called, it triggers `WorkerGroupFunc.__call__` [rlinf/scheduler/worker/worker_group.py:416]().
2. **Rank Selection**: By default, the method executes on all ranks. `execute_on(*ranks)` can be used to target specific workers [rlinf/scheduler/worker/worker_group.py:199-209]().
3. **Asynchronous Dispatch**: Methods are dispatched as Ray remote calls (`actor.method.remote()`) [rlinf/scheduler/worker/worker_group.py:442]().
4. **Result Collection**: Returns a `WorkerGroupFuncResult`, which manages a background thread to wait for all Ray `ObjectRefs` [rlinf/scheduler/worker/worker_group.py:469-557]().

### WorkerGroupFuncResult Handle
- `wait()`: Blocks until all workers return results [rlinf/scheduler/worker/worker_group.py:557]().
- `async_wait()`: Non-blocking awaitable for `asyncio` contexts [rlinf/scheduler/worker/worker_group.py:557]().

Sources: [rlinf/scheduler/worker/worker_group.py:199-209](), [rlinf/scheduler/worker/worker_group.py:399-557]()

---

## Failure Handling Mechanisms

RLinf implements robust failure detection to prevent distributed jobs from hanging.

### WorkerMeta Metaclass
The `WorkerMeta` metaclass wraps all worker methods in a try-except block [rlinf/scheduler/worker/worker.py:52-62](). It specifically catches `SystemExit` and converts them into `RuntimeError` with a full traceback to ensure Ray captures the failure [rlinf/scheduler/worker/worker.py:78-108](). The `ClusterEnvVar.CATCH_FAILURE` environment variable controls whether this mechanism is active [rlinf/scheduler/cluster/cluster.py:54-55]().

### Signal Management
- **SIGUSR1**: Workers and results handles send `SIGUSR1` to the main process upon critical failure [rlinf/scheduler/worker/worker_group.py:511](). The `Cluster` singleton catches this signal and shuts down all actors in the namespace.
- **SIGUSR2**: Triggers a diagnostic stack trace print on the worker for debugging [rlinf/scheduler/worker/worker.py:896-943]().

**Failure Handling Data Flow**
```mermaid
graph TB
    subgraph "WorkerProcessSpace"
        Method["Worker.method()<br/>rlinf/scheduler/worker/worker.py"]
        Meta["WorkerMeta Wrapper<br/>rlinf/scheduler/worker/worker.py:52"]
        SysExit["SystemExit / Error<br/>rlinf/scheduler/worker/worker.py:83"]
    end
    
    subgraph "DriverProcessSpace"
        Result["WorkerGroupFuncResult<br/>rlinf/scheduler/worker/worker_group.py:469"]
        SigHandler["Cluster SIGUSR1 Handler<br/>rlinf/scheduler/cluster/cluster.py"]
        Shutdown["ray.shutdown()<br/>rlinf/scheduler/cluster/cluster.py"]
    end
    
    Method --> Meta
    Meta -->|"Catch Failure (if RLINF_CATCH_FAILURE=1)"| SysExit
    SysExit -->|"Notify Result Handle"| Result
    Result -->|"os.kill(main_pid, SIGUSR1)"| SigHandler
    SigHandler --> Shutdown
```
Sources: [rlinf/scheduler/worker/worker.py:52-108](), [rlinf/scheduler/worker/worker.py:879-943](), [rlinf/scheduler/worker/worker_group.py:506-514](), [rlinf/scheduler/cluster/cluster.py:54-55]()

---

## Worker Environment Variables

The system automatically populates critical environment variables to support distributed backends like PyTorch `dist`.

| Variable | Source | Purpose |
|----------|--------|---------|
| `RANK` | `WorkerGroup` | Global index in the group [rlinf/scheduler/worker/worker_group.py:263](). |
| `WORLD_SIZE` | `WorkerGroup` | Total workers in the group [rlinf/scheduler/worker/worker_group.py:264](). |
| `LOCAL_RANK` | `Worker` | Index on the local physical node [rlinf/scheduler/worker/worker.py:490](). |
| `MASTER_ADDR` | `WorkerGroup` | IP of Rank 0 worker [rlinf/scheduler/worker/worker_group.py:265](). |
| `MASTER_PORT` | `Worker` | Free port allocated on Rank 0 node [rlinf/scheduler/worker/worker.py:510](). |

Sources: [rlinf/scheduler/worker/worker_group.py:261-290](), [rlinf/scheduler/worker/worker.py:490-513]()

---

## Worker Cleanup and Termination

Workers can be explicitly closed via `WorkerGroup._close()` [rlinf/scheduler/worker/worker_group.py:211-221](). This method:
1. Iterates through all `WorkerRank` objects [rlinf/scheduler/worker/worker_group.py:213]().
2. Triggers an internal `_close()` call on the Ray actor if it exists [rlinf/scheduler/worker/worker_group.py:216]().
3. Forcefully terminates the actor using `ray.kill()` [rlinf/scheduler/worker/worker_group.py:217]().
4. Clears the worker list and internal cluster references [rlinf/scheduler/worker/worker_group.py:218-221]().

Sources: [rlinf/scheduler/worker/worker_group.py:211-221]()

---

# Page: Communication Primitives

# Communication Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/resources/faq.rst](docs/source-en/rst_source/resources/faq.rst)
- [docs/source-zh/rst_source/resources/faq.rst](docs/source-zh/rst_source/resources/faq.rst)
- [rlinf/scheduler/collective/multi_channel_pg.py](rlinf/scheduler/collective/multi_channel_pg.py)
- [tests/unit_tests/test_comm.py](tests/unit_tests/test_comm.py)

</details>



This page details the two distinct communication systems available to `Worker` instances in RLinf: the **Channel** system (asynchronous FIFO queues backed by Ray actors) and the **CollectiveGroup** system (synchronous or asynchronous point-to-point and collective operations using NCCL and Gloo). It also documents the `AsyncWork` class hierarchy used for non-blocking operations, tensor compression, buffer pools, and multi-channel support.

For the overall distributed scheduler architecture (how workers are created, how groups are launched, and what `RANK` / `WORLD_SIZE` mean), see [Distributed Scheduler](3.1).

---

## Architectural Overview

Two independent communication primitives exist side by side to handle different data exchange patterns:

- **`Channel`** — A named, FIFO queue abstraction backed by long-lived Ray actor(s) (`ChannelWorker`). It supports arbitrary Python objects, tensors, and dataclasses. Suitable for producer/consumer workflows where data flows one way and timing is decoupled [rlinf/scheduler/channel/channel.py:44-58]().
- **`CollectiveGroup`** — A peer-to-point or multi-party communication group using `torch.distributed` process groups (NCCL for GPU tensors, Gloo for CPU tensors or non-GPU objects). Suitable for time-coupled send/recv pairs and model weight broadcasts [rlinf/scheduler/collective/collective_group.py:187-196]().

Both systems are exposed on the `Worker` base class so that any user-defined worker class has access to them without extra setup [rlinf/scheduler/worker/worker.py:111-117]().

### Communication System Component Map (Code Entity Space)

```mermaid
graph TD
  subgraph "rlinf/scheduler/channel/"
    CH["Channel"]
    CW["ChannelWorker"]
    LC["LocalChannel"]
    PQ["PeekQueue"]
    ACW["AsyncChannelWork"]
    CH --> CW
    CH --> LC
    CW --> LC
    LC --> PQ
    CH --> ACW
  end

  subgraph "rlinf/scheduler/collective/"
    CG["CollectiveGroup"]
    MCPG["MultiChannelProcessGroup"]
    AFW["AsyncFuncWork"]
    ACOL["AsyncCollWork"]
    CWQ["CollectiveWorkQueue"]
    CG --> CWQ
    CG --> MCPG
    CG --> AFW
    MCPG --> ACOL
  end

  subgraph "rlinf/scheduler/worker/"
    W["Worker"]
    W --> CH
    W --> CG
  end

  subgraph "rlinf/scheduler/collective/async_work.py"
    ARW["AsyncRayWork"]
  end
```
Title: "Communication System Component Map"
Sources: [rlinf/scheduler/channel/channel.py:44-58](), [rlinf/scheduler/collective/collective_group.py:122-147](), [rlinf/scheduler/worker/worker.py:111-117](), [rlinf/scheduler/collective/async_work.py:28-61](), [rlinf/scheduler/collective/multi_channel_pg.py:60-80]()

---

## The Channel Abstraction

`Channel` is defined in [rlinf/scheduler/channel/channel.py]() and is the primary mechanism for passing data between worker groups in an asynchronous, decoupled fashion. Its interface mirrors `asyncio.Queue`.

### Creation and Connection

| Method | Description |
|---|---|
| `Channel.create()` | Creates a new channel and its backing `ChannelWorker` actor(s) [rlinf/scheduler/channel/channel.py:148-162](). |
| `Channel.connect()` | Connects to an existing named channel [rlinf/scheduler/channel/channel.py:213-220](). |
| `Worker.create_channel()` | Convenience wrapper callable from inside a worker [rlinf/scheduler/worker/worker_group.py:534-544](). |

The `distributed` flag controls topology [rlinf/scheduler/channel/channel.py:152-157]().

### Channel Creation and Routing Topology (Code Entity Mapping)

```mermaid
graph LR
  subgraph "Driver"
    create["Channel.create"]
  end

  subgraph "Non-distributed"
    CW0["ChannelWorker"]
    create --> CW0
  end

  subgraph "Distributed"
    DCW0["ChannelWorkerRank0"]
    DCW1["ChannelWorkerRank1"]
    create --> DCW0
    create --> DCW1
  end

  subgraph "Local"
    LCH["LocalChannel"]
    create --> LCH
  end

  W1["Worker"] -- "put/get(key)" --> DCW0
  W2["Worker"] -- "put/get(key)" --> DCW1
```
Title: "Channel Creation and Routing Topology"
Sources: [rlinf/scheduler/channel/channel.py:148-162](), [rlinf/scheduler/channel/channel_worker.py:79-86]()

### Core Operations

| Method | Signature | Notes |
|---|---|---|
| `put` | `put(item, weight, key, async_op)` | Returns `AsyncChannelWork` when `async_op=True` [rlinf/scheduler/channel/channel.py:280-305](). |
| `get` | `get(key, async_op)` | Blocks until an item is available (sync) or returns a handle (async) [rlinf/scheduler/channel/channel.py:348-375](). |
| `get_batch` | `get_batch(target_weight, key, async_op)` | Accumulates items until their total weight meets or exceeds `target_weight` [rlinf/scheduler/channel/channel.py:397-422](). |
| `put_nowait` | `put_nowait(item, key)` | Non-blocking put [rlinf/scheduler/channel/channel.py:326-335](). |
| `get_nowait` | `get_nowait(key)` | Non-blocking get [rlinf/scheduler/channel/channel.py:440-450](). |

- **Key-based routing** allows multiple independent logical queues within one named channel [rlinf/scheduler/channel/channel.py:53-59]().
- **Weight-based batching** in `get_batch` is used to retrieve a batch of messages which respects the assigned weights [rlinf/scheduler/channel/channel.py:55-56](). The internal `WeightedItem` class handles priority/weight sorting within the `PeekQueue` [rlinf/scheduler/channel/channel_worker.py:30-36]().

Sources: [rlinf/scheduler/channel/channel.py:44-59](), [rlinf/scheduler/channel/channel.py:280-450](), [rlinf/scheduler/channel/channel_worker.py:30-36]()

---

## The AsyncWork Hierarchy

Every asynchronous operation in both the Channel and CollectiveGroup systems returns an `AsyncWork` object. The hierarchy is defined in [rlinf/scheduler/collective/async_work.py]().

### AsyncWork Class Hierarchy

```mermaid
classDiagram
  class AsyncWork {
    +wait() Any
    +async_wait() Any
    +then(func, args) AsyncFuncWork
    +done() bool
    +get_next_work() AsyncWork
    +get_last_work() AsyncWork
  }

  class AsyncFuncWork {
    -_func Callable
    -_args tuple
    -_kwargs dict
    -_done Future
    -_next_work AsyncWork
    -_cuda_event torch.Event
    +__call__(future)
    +wait() Any
    +async_wait() Any
    +then(func) AsyncFuncWork
  }

  class AsyncCollWork {
    -_works list
    -_futures list
    +wait()
    +async_wait()
    +then(func) AsyncFuncWork
  }

  class AsyncChannelWork {
    -_channel_key str
    -_channel_actor ActorHandle
    -_method str
    -_future Future
    +wait() Any
    +async_wait() Any
  }

  class AsyncRayWork {
    -_ray_object ObjectRef
    +wait() Any
    +async_wait() Any
  }

  AsyncWork <|-- AsyncFuncWork
  AsyncWork <|-- AsyncCollWork
  AsyncWork <|-- AsyncChannelWork
  AsyncWork <|-- AsyncRayWork
```
Title: "AsyncWork Class Hierarchy"
Sources: [rlinf/scheduler/collective/async_work.py:28-197](), [rlinf/scheduler/collective/async_work.py:222-245]()

- **`AsyncFuncWork`**: Wraps any callable with its arguments [rlinf/scheduler/collective/async_work.py:61-90](). Supports chaining via `then()` [rlinf/scheduler/collective/async_work.py:136-150]() and accelerator events [rlinf/scheduler/collective/async_work.py:126-127]().
- **`AsyncCollWork`**: Wraps one or more `torch.distributed.Work` objects [rlinf/scheduler/collective/async_work.py:197-210]().
- **`AsyncChannelWork`**: Used for `Channel.put()` and `Channel.get()` when `async_op=True` [rlinf/scheduler/collective/async_work.py:222-245]().

Sources: [rlinf/scheduler/collective/async_work.py:28-245]()

---

## CollectiveGroup: Point-to-Point and Broadcast

The `CollectiveGroup` class in [rlinf/scheduler/collective/collective_group.py]() implements typed send/recv/broadcast using `torch.distributed`.

### Transport Selection

Each `CollectiveGroup` utilizes a `MultiChannelProcessGroup` [rlinf/scheduler/collective/multi_channel_pg.py:60-70]() which manages multiple `dist.ProcessGroup` instances:
- **NCCL** for GPU tensors when workers have matching accelerator types and models [rlinf/scheduler/collective/multi_channel_pg.py:108-125]().
- **Gloo** for CPU tensors, Python objects, and heterogeneous hardware scenarios [rlinf/scheduler/collective/multi_channel_pg.py:134-145]().

```mermaid
flowchart TD
  send_call["CollectiveGroup.send"]
  detect["DetermineObjectType"]
  
  detect -- "TENSOR / TENSOR_LIST\n/ TENSOR_DICT\n/ DATACLASS_WITH_TENSORS" --> split
  detect -- "OBJECT" --> gloo_only

  split["SplitCpuAccelTensors"]
  split -- "accel tensors present\n+ compatible CCL" --> nccl["SendViaNCCL"]
  split -- "cpu tensors\nor mixed models" --> gloo["SendViaGloo"]
  gloo_only["PickleToBytes\nSendViaGloo"]

  send_call --> detect
```
Title: "CollectiveGroup Transport Selection Flow"
Sources: [rlinf/scheduler/collective/collective_group.py:297-354](), [rlinf/scheduler/collective/multi_channel_pg.py:60-125]()

### Object Types and Metadata

RLinf defines specific object types for optimized communication: `TENSOR`, `TENSOR_LIST`, `TENSOR_DICT`, `OBJECT`, and `DATACLASS_WITH_TENSORS` [rlinf/scheduler/collective/collective_group.py:50-84]().

### Ordering and Async Execution

Both `send()` and `recv()` wrap work in `AsyncFuncWork` and submit it to a `CollectiveWorkQueue` [rlinf/scheduler/collective/collective_group.py:122-147](). This queue runs in a background thread and processes operations sequentially [rlinf/scheduler/collective/collective_group.py:164-185]().

Sources: [rlinf/scheduler/collective/collective_group.py:122-196](), [rlinf/scheduler/collective/collective_group.py:297-354]()

---

## Compression, Buffer Pools, and Multi-Channel PGs

- **Multi-Channel Support**: The `MultiChannelProcessGroup` supports multiple communication channels to avoid head-of-line blocking [rlinf/scheduler/collective/multi_channel_pg.py:60-70](). This is achieved by creating separate `torch.distributed.ProcessGroup` instances for each channel, allowing concurrent communication.
- **Tensor Compression**: Configurable codecs (`LZ4CodecProvider`, `ZstdCodecProvider`) compress CPU tensors on the wire [tests/unit_tests/test_comm.py:60-67](). This reduces network bandwidth usage, especially for large tensors. The `TensorCompressionWireMetadata` dataclass [rlinf/scheduler/collective/tensor_compression.py:64-70]() carries information about the compression scheme.
- **Tensor Buffer Pool**: Pre-allocates and manages device buffer allocations (`TensorBufferPool`, `BufferLease`) to avoid reallocation overhead during transfer loops [rlinf/scheduler/collective/tensor_buffer_pool.py]() and [tests/unit_tests/test_comm.py:59-59](). This is crucial for performance-critical operations involving frequent tensor transfers.

Sources: [rlinf/scheduler/collective/multi_channel_pg.py:60-70](), [rlinf/scheduler/collective/tensor_buffer_pool.py](), [tests/unit_tests/test_comm.py:59-67]()

---

## Worker-Level API Summary

Methods on `Worker` proxy to the underlying `CollectiveGroup`:

| Method | Description | Pairs With |
|---|---|---|
| `send()` | Out-of-place send [rlinf/scheduler/worker/worker.py:570-610](). | `recv` |
| `recv()` | Out-of-place receive [rlinf/scheduler/worker/worker.py:612-646](). | `send` |
| `send_tensor()` | In-place send of a single contiguous tensor [rlinf/scheduler/worker/worker.py:648-682](). | `recv_tensor` |
| `recv_tensor()` | In-place receive into preallocated tensor [rlinf/scheduler/worker/worker.py:684-716](). | `send_tensor` |
| `broadcast()` | One-to-many broadcast [rlinf/scheduler/worker/worker.py:718-812](). | `broadcast` |

Sources: [rlinf/scheduler/worker/worker.py:570-812](), [rlinf/scheduler/collective/collective_group.py:122-147]()

---

## Communication Flow Summary

### Channel Put/Get Flow (Async)

```mermaid
sequenceDiagram
  participant PW as "ProducerWorker"
  participant CH as "Channel"
  participant CW as "ChannelWorker"
  participant ACW as "AsyncChannelWork"
  participant CW2 as "ConsumerWorker"

  PW->>CH: "put(item, key='k1', async_op=True)"
  CH->>ACW: "create AsyncChannelWork"
  ACW->>CW: "CW.put.remote(item, weight, key='k1')"
  PW->>ACW: "work.wait()"

  CW2->>CH: "get(key='k1', async_op=True)"
  CH->>ACW: "create AsyncChannelWork"
  ACW->>CW: "CW.get.remote(key='k1')"
  CW2->>ACW: "work.wait()"
```
Title: "Channel Put and Get Asynchronous Flow"
Sources: [rlinf/scheduler/channel/channel.py:280-450](), [rlinf/scheduler/collective/async_work.py:222-245]()

### CollectiveGroup Send/Recv Flow

```mermaid
sequenceDiagram
  participant SW as "SenderWorker"
  participant CWQ as "CollectiveWorkQueue"
  participant PG as "MultiChannelProcessGroup"
  participant RW as "ReceiverWorker"

  SW->>SW: "send(tensor, dst_group, dst_rank)"
  SW->>CWQ: "enqueue AsyncFuncWork"
  CWQ->>PG: "send(object_type, Gloo)"
  CWQ->>PG: "send(tensor data, NCCL)"

  RW->>RW: "recv(src_group, src_rank)"
  RW->>PG: "recv(object_type, Gloo)"
  RW->>PG: "recv(tensor data, NCCL)"
  RW-->>RW: "returns tensor"
```
Title: "CollectiveGroup Send and Receive Flow"
Sources: [rlinf/scheduler/collective/collective_group.py:122-147](), [rlinf/scheduler/collective/multi_channel_pg.py:114-165]()

---

# Page: Hardware Abstraction Layer

# Hardware Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/embodied-e2e-tests.yml](.github/workflows/embodied-e2e-tests.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [requirements/install.sh](requirements/install.sh)
- [requirements/sys_deps.sh](requirements/sys_deps.sh)
- [rlinf/scheduler/hardware/accelerators/__init__.py](rlinf/scheduler/hardware/accelerators/__init__.py)
- [rlinf/scheduler/hardware/accelerators/accelerator.py](rlinf/scheduler/hardware/accelerators/accelerator.py)
- [rlinf/scheduler/hardware/accelerators/metax_gpu.py](rlinf/scheduler/hardware/accelerators/metax_gpu.py)
- [rlinf/workers/rollout/hf/huggingface_worker.py](rlinf/workers/rollout/hf/huggingface_worker.py)
- [tests/e2e_tests/embodied/libero_10_ppo_openpi_pi05_metax.yaml](tests/e2e_tests/embodied/libero_10_ppo_openpi_pi05_metax.yaml)
- [tests/unit_tests/test_utils.py](tests/unit_tests/test_utils.py)

</details>



## Purpose and Scope

The Hardware Abstraction Layer (HAL) provides a unified interface for managing different accelerator types (NVIDIA CUDA, AMD ROCm, Moore Threads MUSA, Intel GPU, Kunlun XPU, Huawei Ascend NPU, Biren SUPA, and MetaX MACA) and physical robotic hardware descriptors in RLinf's distributed training infrastructure `[rlinf/scheduler/hardware/accelerators/accelerator.py:115-127]`. This abstraction enables the scheduler to allocate and configure hardware resources without coupling to vendor-specific APIs. The HAL manages device visibility, environment variables, collective communication backends, PyTorch platform integration, and robot enumeration/validation.

For cluster-level resource allocation and node placement, see [Distributed Scheduler](3.1). For NCCL/MCCL/HCCL-based tensor communication primitives built on top of the HAL, see [Communication Primitives](3.3).

Sources: `[rlinf/scheduler/hardware/accelerators/accelerator.py:115-127]()`

---

## AcceleratorManager Interface

RLinf abstracts hardware accelerators through the `AcceleratorManager` base class `[rlinf/scheduler/hardware/accelerators/accelerator.py:129-186]`, which defines a common API for device enumeration, environment configuration, and collective communication setup. Concrete implementations register themselves for specific accelerator types using a class decorator pattern `[rlinf/scheduler/hardware/accelerators/accelerator.py:137-144]`.

### Core Manager Architecture

The following diagram bridges natural language accelerator concepts to code entities within `rlinf/scheduler/hardware/accelerators/`.

**Accelerator Class Hierarchy**
```mermaid
classDiagram
    class AcceleratorManager {
        <<abstract>>
        +get_num_devices()* int
        +get_accelerator_type()* AcceleratorType
        +get_accelerator_model()* str
        +get_accelerator_env_var(visible_accelerators)* dict
        +get_visible_devices()* list
        +get_ccl_backend()* str
        +get_ccl_socket_ifname_env_var()* str
        +get_torch_platform()* module
        +get_device_type()* str
        +get_accel_pg_options(options)* ProcessGroupOptions
        +register_manager(accelerator_type)$ decorator
    }
    
    class AMDGPUManager {
        +get_num_devices() int
        +get_accelerator_type() AcceleratorType.AMD_GPU
        +get_accelerator_env_var(visible_accelerators) dict
        +get_ccl_backend() "nccl"
        +get_torch_platform() torch.cuda
    }
    
    class NvidiaGPUManager {
        +get_num_devices() int
        +get_accelerator_type() AcceleratorType.NV_GPU
        +get_accelerator_env_var(visible_accelerators) dict
        +get_ccl_backend() "nccl"
        +get_torch_platform() torch.cuda
    }

    class AscendNPUManager {
        +get_num_devices() int
        +get_accelerator_type() AcceleratorType.NPU
        +get_ccl_backend() "hccl"
        +get_torch_platform() torch_npu
    }

    class IntelGPUManager {
        +get_num_devices() int
        +get_accelerator_type() AcceleratorType.INTEL_GPU
        +get_ccl_backend() "ccl"
        +get_torch_platform() torch.xpu
    }

    class KunlunXPUManager {
        +get_num_devices() int
        +get_accelerator_type() AcceleratorType.KUNLUN_XPU
        +get_ccl_backend() "kccl"
        +get_torch_platform() torch.cuda
    }

    class MUSAGPUManager {
        +get_num_devices() int
        +get_accelerator_type() AcceleratorType.MUSA_GPU
        +get_ccl_backend() "mccl"
        +get_torch_platform() torch.musa
    }

    class BirenSUPAManager {
        +get_num_devices() int
        +get_accelerator_type() AcceleratorType.BIREN_GPU
        +get_accelerator_env_var(visible_accelerators) dict
        +get_ccl_backend() "bccl"
        +get_torch_platform() torch.supa
    }

    class METAXGPUManager {
        +get_num_devices() int
        +get_accelerator_type() AcceleratorType.METAX_GPU
        +get_accelerator_env_var(visible_accelerators) dict
        +get_ccl_backend() "nccl"
        +get_torch_platform() torch.cuda
    }
    
    class AcceleratorType {
        <<enumeration>>
        NV_GPU
        AMD_GPU
        INTEL_GPU
        NPU
        NO_ACCEL
        MUSA_GPU
        KUNLUN_XPU
        BIREN_GPU
        METAX_GPU
    }
    
    AcceleratorManager <|-- AMDGPUManager : "implements"
    AcceleratorManager <|-- NvidiaGPUManager : "implements"
    AcceleratorManager <|-- AscendNPUManager : "implements"
    AcceleratorManager <|-- IntelGPUManager : "implements"
    AcceleratorManager <|-- KunlunXPUManager : "implements"
    AcceleratorManager <|-- MUSAGPUManager : "implements"
    AcceleratorManager <|-- BirenSUPAManager : "implements"
    AcceleratorManager <|-- METAXGPUManager : "implements"
    AcceleratorManager --> AcceleratorType : "uses"
```
Sources: `[rlinf/scheduler/hardware/accelerators/accelerator.py:115-186]`, `[rlinf/scheduler/hardware/accelerators/amd_gpu.py:128-140]`, `[rlinf/scheduler/hardware/accelerators/metax_gpu.py:36-40]`, `[rlinf/scheduler/hardware/accelerators/__init__.py:15-47]`

The `AcceleratorManager` class defines methods that concrete implementations must provide:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `get_num_devices()` | `int` | Number of accelerators on current node `[rlinf/scheduler/hardware/accelerators/accelerator.py:163-165]` |
| `get_accelerator_type()` | `AcceleratorType` | Enum identifying the hardware type `[rlinf/scheduler/hardware/accelerators/accelerator.py:168-170]` |
| `get_accelerator_model()` | `str` | Human-readable model name `[rlinf/scheduler/hardware/accelerators/accelerator.py:173-175]` |
| `get_accelerator_env_var(visible_accelerators)` | `dict[str, str]` | Environment variables for device visibility `[rlinf/scheduler/hardware/accelerators/accelerator.py:178-185]` |
| `get_visible_devices()` | `list[int]` | Parse current visible device IDs `[rlinf/scheduler/hardware/accelerators/kunlun_xpu.py:99-114]` |
| `get_ccl_backend()` | `str` | Collective communication backend (`nccl`, `mccl`, `hccl`, `ccl`, `kccl`, `bccl`) `[rlinf/scheduler/hardware/accelerators/kunlun_xpu.py:116-119]` |
| `get_ccl_socket_ifname_env_var()` | `str` | Network interface environment variable name `[rlinf/scheduler/hardware/accelerators/kunlun_xpu.py:121-128]` |
| `get_torch_platform()` | `module` | PyTorch platform module `[rlinf/scheduler/hardware/accelerators/kunlun_xpu.py:130-135]` |
| `get_device_type()` | `str` | PyTorch device string `[rlinf/scheduler/hardware/accelerators/kunlun_xpu.py:137-140]` |

Sources: `[rlinf/scheduler/hardware/accelerators/accelerator.py:163-185]`, `[rlinf/scheduler/hardware/accelerators/kunlun_xpu.py:99-140]`

---

## Vendor-Specific Accelerators and Backend Support

RLinf supports a wide array of hardware backends through `AcceleratorManager` subclasses registered in `rlinf/scheduler/hardware/accelerators/` `[rlinf/scheduler/hardware/accelerators/__init__.py:15-47]`:

- **NVIDIA GPU (`NvidiaGPUManager`)**: Manages NVIDIA CUDA devices, integrating with `torch.cuda` and NCCL (`nccl`), with custom EGL device mapping (`_query_egl_index_by_cuda_ordinal`) for simulator rendering where CUDA ordinals and EGL indices occupy separate namespaces `[rlinf/scheduler/hardware/accelerators/nvidia_gpu.py:72-131]`.
- **AMD GPU (`AMDGPUManager`)**: Manages AMD ROCm devices via `AMDGPUAcceleratorManager` `[rlinf/scheduler/hardware/accelerators/amd_gpu.py:25]`, setting `HIP_VISIBLE_DEVICES` `[rlinf/scheduler/hardware/accelerators/amd_gpu.py:160]` and supporting `RocprofSysConfig` profiling `[rlinf/scheduler/hardware/accelerators/amd_gpu.py:54-125]`.
- **Huawei Ascend NPU (`AscendNPUManager`)**: Manages Huawei Ascend NPUs using `torch_npu` and HCCL (`hccl`).
- **Moore Threads MUSA (`MUSAGPUManager`)**: Manages MUSA GPUs using `pymtml` for device enumeration, `MUSA_VISIBLE_DEVICES` for visibility, MCCL (`mccl`) for collective communication, and exposes `ProcessGroupMCCL.Options` tuning knobs `[rlinf/scheduler/hardware/accelerators/musa_gpu.py:31-182]`.
- **Intel GPU (`IntelGPUManager`)**: Manages Intel XPU devices via `torch.xpu`, configuring `ONEAPI_DEVICE_SELECTOR` `[rlinf/scheduler/hardware/accelerators/intel_gpu.py:36-126]`.
- **Kunlun XPU (`KunlunXPUManager`)**: Manages Kunlun XPU devices using `xpuml` `[rlinf/scheduler/hardware/accelerators/kunlun_xpu.py:33]`, KCcl (`kccl`) backend `[rlinf/scheduler/hardware/accelerators/kunlun_xpu.py:118]`, and `BKCL_SOCKET_IFNAME` `[rlinf/scheduler/hardware/accelerators/kunlun_xpu.py:127]`.
- **Biren GPU (`BirenSUPAManager`)**: Manages Biren SUPA devices through the `torch_supa` package `[rlinf/scheduler/hardware/accelerators/biren_supa.py:30-40]`, using `SUPA_VISIBLE_DEVICES` and BCCL (`bccl`).
- **MetaX GPU (`METAXGPUManager`)**: Manages MetaX MACA devices using `pymxsml` (`mxSmlInit`, `mxSmlGetDeviceCount`) or `mx-smi` CLI parsing (`_run_mxsmi`, `_query_mxsmi_json`), setting `MACA_VISIBLE_DEVICES` and utilizing PyTorch NCCL bindings on MetaX MACA builds `[rlinf/scheduler/hardware/accelerators/metax_gpu.py:36-189]`.

Sources: `[rlinf/scheduler/hardware/accelerators/__init__.py:15-47]`, `[rlinf/scheduler/hardware/accelerators/amd_gpu.py:25-160]`, `[rlinf/scheduler/hardware/accelerators/kunlun_xpu.py:33-127]`, `[rlinf/scheduler/hardware/accelerators/metax_gpu.py:36-189]`

---

## Robot Hardware Descriptors

In addition to compute accelerators, RLinf provides a hardware enumeration and configuration framework for real-world robotic setups under `rlinf/scheduler/hardware/robots/` `[rlinf/scheduler/hardware/robots/__init__.py:15-34]`.

### Robot Hardware Architecture

The following diagram bridges robot hardware concepts to code entities in `rlinf/scheduler/hardware/robots/`.

**Robot Hardware Enumeration and Configuration**
```mermaid
classDiagram
    class Hardware {
        <<abstract>>
        +enumerate(node_rank, configs)$ HardwareResource
    }
    
    class GimArmRobot {
        +HW_TYPE "GimArm"
        +enumerate(node_rank, configs) HardwareResource
        +_validate_can_interface(can_interface, node_rank)$
    }
    
    class FrankaRobot {
        +HW_TYPE "Franka"
    }

    class DualFrankaRobot {
        +HW_TYPE "DualFranka"
    }

    class Turtle2Robot {
        +HW_TYPE "Turtle2"
    }

    class DOSW1Robot {
        +HW_TYPE "DOSW1"
    }

    class HardwareConfig {
        <<abstract>>
        +node_rank int
        +disable_validate bool
    }

    class GimArmConfig {
        +can_interface str
        +arm_variant str
        +camera_serials list
        +enable_gripper bool
    }

    class RobotAutoConfig {
        +resolve(configs, config_cls, node_rank, count_fields)$ list
    }

    Hardware <|-- GimArmRobot : "implements"
    Hardware <|-- FrankaRobot : "implements"
    Hardware <|-- DualFrankaRobot : "implements"
    Hardware <|-- Turtle2Robot : "implements"
    Hardware <|-- DOSW1Robot : "implements"
    HardwareConfig <|-- GimArmConfig : "inherits"
    GimArmRobot --> GimArmConfig : "uses"
    GimArmRobot --> RobotAutoConfig : "resolves via"
```
Sources: `[rlinf/scheduler/hardware/robots/gim_arm.py:37-145]`, `[rlinf/scheduler/hardware/robots/__init__.py:15-34]`

Each robot hardware manager subclasses `Hardware` `[rlinf/scheduler/hardware/robots/gim_arm.py:38]` and implements `enumerate()` to discover devices, validate interfaces (such as CAN bus sockets for `GimArmRobot` `[rlinf/scheduler/hardware/robots/gim_arm.py:91-99]`), and populate `HardwareInfo` dataclasses. `RobotAutoConfig` automatically resolves missing interface configurations from environment variables (e.g., `CAN_INTERFACE`) `[rlinf/scheduler/hardware/robots/gim_arm.py:67-72]`.

Sources: `[rlinf/scheduler/hardware/robots/gim_arm.py:37-145]`, `[rlinf/scheduler/hardware/robots/__init__.py:15-34]`

---

## Environment Variable Management and Profiling

The HAL manages vendor-specific environment variables to control device visibility and prevent distributed frameworks (like Ray) from overriding user configurations.

### Vendor Environment Variables
- **AMD**: `AMDGPUManager` sets `HIP_VISIBLE_DEVICES` and bypasses Ray overrides via `RAY_EXPERIMENTAL_NOSET_ROCR_VISIBLE_DEVICES` and `RAY_EXPERIMENTAL_NOSET_HIP_VISIBLE_DEVICES` `[rlinf/scheduler/hardware/accelerators/amd_gpu.py:160-164]`.
- **Intel**: `IntelGPUManager` sets `ONEAPI_DEVICE_SELECTOR` and `RAY_EXPERIMENTAL_NOSET_ONEAPI_DEVICE_SELECTOR` `[rlinf/scheduler/hardware/accelerators/intel_gpu.py:68-69]`.
- **MUSA**: `MUSAGPUManager` configures `MUSA_VISIBLE_DEVICES` and `RAY_EXPERIMENTAL_NOSET_MUSA_VISIBLE_DEVICES` `[rlinf/scheduler/hardware/accelerators/musa_gpu.py:102-105]`.
- **Kunlun**: `KunlunXPUManager` sets `CUDA_VISIBLE_DEVICES` and `RAY_EXPERIMENTAL_NOSET_CUDA_VISIBLE_DEVICES` `[rlinf/scheduler/hardware/accelerators/kunlun_xpu.py:94-95]`.
- **Biren**: `BirenSUPAManager` sets `SUPA_VISIBLE_DEVICES` and `RAY_EXPERIMENTAL_NOSET_SUPA_VISIBLE_DEVICES` `[rlinf/scheduler/hardware/accelerators/biren_supa.py:83-85]`.
- **MetaX**: `METAXGPUManager` sets `MACA_VISIBLE_DEVICES` and `RAY_EXPERIMENTAL_NOSET_MACA_VISIBLE_DEVICES` `[rlinf/scheduler/hardware/accelerators/metax_gpu.py:189-195]`.

### Profiling Configuration
The HAL includes a registration system for profiling tools via `ProfileConfig` `[rlinf/scheduler/hardware/accelerators/accelerator.py:34-112]`.
- **AMD**: Supports `RocprofSysConfig` for ROCm Systems Profiler `[rlinf/scheduler/hardware/accelerators/amd_gpu.py:56-125]`, wrapping Python execution with `rocprof-sys-python` `[rlinf/scheduler/hardware/accelerators/amd_gpu.py:118]`.
- **NVIDIA**: Supports `NsightConfig` for Nsight profiling `[rlinf/scheduler/hardware/accelerators/__init__.py:29]`.
- **MetaX**: Registers `METAXGPUProfileConfig` for hardware profiling integration `[rlinf/scheduler/hardware/accelerators/metax_gpu.py:30-33]`.

Sources: `[rlinf/scheduler/hardware/accelerators/accelerator.py:34-112]`, `[rlinf/scheduler/hardware/accelerators/amd_gpu.py:56-164]`, `[rlinf/scheduler/hardware/accelerators/metax_gpu.py:30-33]`

---

## NCCL Configuration and Collective Timeouts

Distributed training across accelerators relies on collective communication primitives initialized through `MultiChannelProcessGroup` `[rlinf/scheduler/collective/multi_channel_pg.py:56-125]` and `create_device_mesh` `[tests/unit_tests/test_fsdp_device_mesh_timeout.py:21-24]`. 

- **Backend Validation**: `MultiChannelProcessGroup` inspects the worker group's accelerator types against `AcceleratorUtil.CCL_SUPPORT_LIST` to ensure backend compatibility, disabling CCL communication if heterogeneous models or CPU-only nodes are detected `[rlinf/scheduler/collective/multi_channel_pg.py:93-111]`.
- **Timeouts**: Default process group watchdogs in PyTorch default to 30 minutes for NCCL/Gloo and ~60 minutes for Ascend HCCL. RLinf configures a robust default collective timeout of 180 minutes (`RLINF_TIMEOUT`), managed by `Cluster.get_collective_timeout()` and applied during device mesh creation `[tests/unit_tests/test_fsdp_device_mesh_timeout.py:15-24, 154-161]`.

Sources: `[rlinf/scheduler/collective/multi_channel_pg.py:56-125]`, `[tests/unit_tests/test_fsdp_device_mesh_timeout.py:15-161]`

---

# Page: Data Structures and I/O

# Data Structures and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/agent-e2e-tests.yml](.github/workflows/agent-e2e-tests.yml)
- [.github/workflows/ci-tests.yml](.github/workflows/ci-tests.yml)
- [docs/source-en/rst_source/examples/embodied/so101.rst](docs/source-en/rst_source/examples/embodied/so101.rst)
- [docs/source-zh/rst_source/examples/embodied/so101.rst](docs/source-zh/rst_source/examples/embodied/so101.rst)
- [examples/embodiment/config/model/so101_pi05.yaml](examples/embodiment/config/model/so101_pi05.yaml)
- [examples/embodiment/config/realworld_so101_collect_data_joint.yaml](examples/embodiment/config/realworld_so101_collect_data_joint.yaml)
- [examples/embodiment/config/realworld_so101_eval_openpi.yaml](examples/embodiment/config/realworld_so101_eval_openpi.yaml)
- [examples/reward/preprocess_reward_dataset.py](examples/reward/preprocess_reward_dataset.py)
- [examples/sft/config/realworld_sft_openpi_so101.yaml](examples/sft/config/realworld_sft_openpi_so101.yaml)
- [pyproject.toml](pyproject.toml)
- [requirements/agentic/sglang_0.5.4_cu12.txt](requirements/agentic/sglang_0.5.4_cu12.txt)
- [requirements/embodied/envs/so101.txt](requirements/embodied/envs/so101.txt)
- [rlinf/data/schema/embodied_types.py](rlinf/data/schema/embodied_types.py)
- [rlinf/data/storage/lerobot/writer.py](rlinf/data/storage/lerobot/writer.py)
- [rlinf/hybrid_engines/megatron/megatron_model_manager.py](rlinf/hybrid_engines/megatron/megatron_model_manager.py)
- [rlinf/workers/env/env_worker.py](rlinf/workers/env/env_worker.py)
- [rlinf/workers/reward/reward_worker.py](rlinf/workers/reward/reward_worker.py)
- [tests/unit_tests/test_data.py](tests/unit_tests/test_data.py)

</details>



This page documents the core data structures and I/O systems that enable data flow across RLinf's distributed training pipeline. These structures serve as the interface between workers (actor, rollout, environment, inference) and handle serialization, transformation, compression, and communication of training data.

Sources: [rlinf/data/schema/embodied_types.py:1-46](), [rlinf/data/schema/embodied_trajectory.py:1-24]()

---

## Overview

RLinf defines two parallel data structure hierarchies to support different task types:

1. **Agentic/Reasoning RL**: Token-based structures for LLM reasoning and multi-turn agent tasks (`RolloutResult`, `SeqGroupInfo`, `RolloutRequest`) [rlinf/workers/reward/reward_worker.py:25-25]().
2. **Embodied RL**: Trajectory-based structures for robotics tasks (`Trajectory`, `EnvOutput`, `PolicyOutput`, `EnvTransition`) [rlinf/data/schema/embodied_types.py:30-150]().

Both hierarchies support common operations: merging batches across workers, splitting for distributed processing, serialization for channel communication, and transformation between worker-specific formats.

Sources: [rlinf/data/schema/embodied_types.py:30-150](), [rlinf/workers/reward/reward_worker.py:25-25]()

---

## Data Structure Hierarchy & Transformations

### Pipeline Transformation Flow
The following diagram maps high-level concepts to the specific code entities used in the RLinf pipelines, bridging natural language and physical sensor spaces to execution code entities.

```mermaid
graph TB
    subgraph "AgenticMathRLPipeline"
        RolloutResult["RolloutResult"]
        BatchResizingIterator["BatchResizingIterator"]
    end
    
    subgraph "EmbodiedRLPipeline"
        EnvOutput["EnvOutput"]
        PolicyOutput["PolicyOutput"]
        Trajectory["Trajectory"]
        EnvTransition["EnvTransition"]
    end
    
    subgraph "TrainingPreparationSpace"
        ActorBatch["Actor Training Batch"]
        FSDPActor["EmbodiedFSDPActor"]
        EnvWorker["EnvWorker"]
        MultiStepRollout["MultiStepRolloutWorker"]
        convert_trajectories_to_batch["convert_trajectories_to_batch"]
    end
    
    EnvOutput -->|"EnvWorker.step()"| EnvWorker
    PolicyOutput -->|"MultiStepRolloutWorker.rollout()"| MultiStepRollout
    EnvOutput -->|"EmbodiedTrajectoryBuilder"| Trajectory
    EnvTransition -->|"EnvWorker._init_pipeline_params"| ActorBatch
    
    Trajectory --> convert_trajectories_to_batch
    convert_trajectories_to_batch --> ActorBatch
    ActorBatch -->|"EmbodiedFSDPActor.run_training()"| FSDPActor
    
    RolloutResult -->|"BatchResizingIterator"| BatchResizingIterator
    BatchResizingIterator -->|"EmbodiedFSDPActor.train_reasoning_step()"| FSDPActor
```
**Data Structure Hierarchy and Transformations**

Sources: [rlinf/data/schema/embodied_types.py:30-150](), [rlinf/workers/actor/fsdp_actor_worker_pipeline.py:84-87]()

---

## Embodied RL Data Structures and Builders

### EnvOutput, PolicyOutput, and Trajectory

In embodied tasks, data is organized into trajectories consisting of observation-action-reward sequences:

*   **EnvOutput**: Captures a single step from the environment, including `obs`, `reward`, `terminated`, `truncations`, and `info` [rlinf/data/schema/embodied_types.py:137-160](). It is typically used to communicate state from `EnvWorker` to `MultiStepRolloutWorker`.
*   **PolicyOutput**: Contains the results of a policy inference, including `actions`, `logprobs`, and optional `values`.
*   **Trajectory**: Represents a complete episode or segment, containing stacked tensors for observations and actions [rlinf/data/schema/embodied_types.py:45-48](). In asynchronous pipelines, `Trajectory` objects are managed across rollout and training workers.
*   **EnvTransition**: Encapsulates environment-owned outcomes of executed action chunks (`rewards`, `dones`, `terminations`, `truncations`, `episode_data`) [rlinf/data/schema/embodied_types.py:137-162]().

### EmbodiedTrajectoryBuilder
The `EmbodiedTrajectoryBuilder` collects chunk-step results and transitions during rollout, converting them into trajectory tensors via `to_trajectory` and supporting splitting for distributed minibatches [rlinf/data/schema/embodied_trajectory.py:185-190](). It maintains lists of actions, rewards, terminations, truncations, prev_logprobs, prev_values, and observation dicts.

Sources: [rlinf/data/schema/embodied_types.py:30-162](), [rlinf/data/schema/embodied_trajectory.py:185-190]()

---

## Nested Dictionary Processing

Embodied data often involves complex nested dictionaries (e.g., multimodal observations containing visual inputs and proprioceptive states). RLinf provides specialized utilities in `rlinf/utils/nested_dict_process.py`:

*   **Configuration Updates**: `update_nested_cfg` recursively merges nested Hydra configuration dictionaries [rlinf/utils/nested_dict_process.py:40-41]().
*   **Device Placement**: `put_tensor_device` recursively moves all tensors in a nested structure to a target device and ensures they are contiguous [rlinf/utils/nested_dict_process.py:41-41]().
*   **Stacking and Splitting**: `stack_list_of_dict_tensor`, `split_dict`, and `split_dict_to_chunk` facilitate moving between individual steps and batched training data or chunked model execution [rlinf/utils/nested_dict_process.py:40-44](), [tests/unit_tests/test_data.py:80-80]().
*   **CPU Cloning**: `clone_nested_to_cpu` provides a deep copy of nested structures moved to CPU memory [rlinf/utils/nested_dict_process.py:38-39]().

Sources: [tests/unit_tests/test_data.py:80-80](), [rlinf/data/schema/embodied_types.py:40-45](), [rlinf/utils/nested_dict_process.py:37-43]()

---

## Observation Compression Subsystem

Image observations are the dominant payload on the `Env` $\rightarrow$ `Rollout` channel in embodied tasks. In bandwidth-constrained or multi-node setups, transferring these frames can throttle rollout throughput. RLinf supports optional **lossless** observation compression before transfer and reconstruction on the rollout side [rlinf/workers/env/env_worker.py:81-96]().

```mermaid
graph TB
    subgraph "EnvWorkerSide"
        EnvWorkerObs["Raw uint8 Observation Tensor"]
        IsImageTensor["is_compression_enabled()"]
        CompressBackend["compress_obs() (lz4 / zstd)"]
        Marker["Self-Describing Marker"]
    end

    subgraph "ChannelTransfer"
        Channel["Channel"]
    end

    subgraph "RolloutWorkerSide"
        DecompressObs["decompress_obs()"]
        RestoreTensor["Unpacked Tensor Structure"]
    end

    EnvWorkerObs --> IsImageTensor
    IsImageTensor -->|"Enabled"| CompressBackend
    CompressBackend --> Marker
    Marker --> Channel
    Channel --> DecompressObs
    DecompressObs --> RestoreTensor
```
**Observation Compression and Decompression Data Flow**

### Compression Mechanism
*   **Target Selection**: Only `uint8` image tensors with at least 3 dimensions are compressed; proprioceptive states (`float32`) and flags are passed untouched [tests/unit_tests/test_data.py:81-88]().
*   **Entropy Coding**: Supported codecs include `lz4` (fastest) and `zstandard` (better compression ratio) using dependencies declared in [pyproject.toml:62-63]().
*   **Self-Describing Markers**: Each compressed tensor is replaced by a `dict` marked with metadata, carrying shape, dtype, device, and compressed bytes, requiring no cross-message state during decompression [rlinf/utils/obs_compression.py:81-88]().

Sources: [pyproject.toml:61-64](), [tests/unit_tests/test_data.py:37-88](), [rlinf/workers/env/env_worker.py:81-96]()

---

## LeRobot Storage and Dataset Integration

RLinf integrates closely with LeRobot formats for dataset storage and offline/SFT training:
*   **Dataset Writer**: `LeRobotDatasetWriter` provides a streamlined interface for writing episodes, managing image writer thread pools, encoding PNG frames, and writing Parquet tables [rlinf/data/storage/lerobot/writer.py:89-131](), [rlinf/data/storage/lerobot/writer.py:52-77]().
*   **Dataset Payload Processing**: Support for loading and balancing multi-view episode frames for reward models and offline data pipelines [examples/reward/preprocess_reward_dataset.py:70-152]().

Sources: [examples/reward/preprocess_reward_dataset.py:70-152](), [rlinf/data/storage/lerobot/writer.py:28-131]()

---

## Replay Buffer

The `TrajectoryReplayBuffer` is a trajectory-based replay buffer designed for embodied RL tasks. It stores batched trajectories with shape `[T, B, ...]`, where `T` is the time dimension and `B` is the batch dimension. Sampling is performed at the chunk-step granularity [tests/unit_tests/test_data.py:103-184]().

### Design Goals
*   **Low memory usage**: Only trajectory indices are maintained in memory [tests/unit_tests/test_data.py:103-120]().
*   **Low I/O overhead**: Trajectories are stored on disk, metadata and indices are separated via `trajectory_index.json` and `metadata.json`, and asynchronous operations reduce training stalls [tests/unit_tests/test_data.py:115-121]().
*   **High-throughput sampling**: Achieved through windowed sampling (`sample_window_size`) with vectorized index mapping [tests/unit_tests/test_data.py:106-143]().
*   **Extensibility**: Supports checkpointing (`save_checkpoint`, `load_checkpoint`) and distributed loading [tests/unit_tests/test_data.py:112-124]().

### Data Flow Overview
Multi-round interactions between the model and environment are collected as trajectories, stored in `TrajectoryReplayBuffer`, and sampled for offline or actor training updates [tests/unit_tests/test_data.py:106-184]().

```mermaid
graph TD
    RolloutWorker["RolloutWorker"] --> TrajectoryPayload["Trajectory Data"]
    TrajectoryPayload --> TrajectoryReplayBuffer["TrajectoryReplayBuffer"]
    TrajectoryReplayBuffer --> DiskCheckpoint["Disk Storage / Checkpoint"]
    TrajectoryReplayBuffer --> TrainingBatch["Sampled Training Batch"]
```
**Replay Buffer Data Flow**

Sources: [tests/unit_tests/test_data.py:37-184](), [rlinf/data/storage/replay/buffer.py:47-50]()

---

## Weight Synchronization I/O

Efficient weight synchronization is critical for hybrid execution where training (Actor) and inference (Rollout) occur on different resources.

```mermaid
graph TD
    subgraph "WeightSyncCodeSpace"
        FSDPActor["EmbodiedFSDPActor"]
        WeightSyncer["WeightSyncer"]
        BucketSyncer["BucketWeightSyncer"]
        PatchSyncer["PatchWeightSyncer"]
    end

    FSDPActor -->|"create()"| WeightSyncer
    WeightSyncer -->|"sync()"| BucketSyncer
    WeightSyncer -->|"sync()"| PatchSyncer
    BucketSyncer -->|"broadcast"| RolloutGroup["Rollout Workers"]
    PatchSyncer -->|"send_patch"| RolloutGroup
```
**Distributed Weight Synchronization Data Flow**

### Weight Syncer Abstractions
The `WeightSyncer` provides a unified interface for transferring model weights:

*   **BucketWeightSyncer**: Groups parameters into buckets based on size (bytes) to optimize transport, casting floating-point tensors to specific reduction data types to reduce bandwidth.
*   **PatchWeightSyncer**: A sparse synchronization method that only transmits changed parameters encoded using CPU or GPU snapshot patch builders.

Sources: [rlinf/workers/actor/fsdp_actor_worker_pipeline.py:1-40]()

---

# Page: Training Orchestration

# Training Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/agentic/searchr1/qwen2.5.rst](docs/source-en/rst_source/examples/agentic/searchr1/qwen2.5.rst)
- [docs/source-zh/rst_source/examples/agentic/searchr1/qwen2.5.rst](docs/source-zh/rst_source/examples/agentic/searchr1/qwen2.5.rst)
- [examples/agent/searchr1/train.py](examples/agent/searchr1/train.py)
- [rlinf/agents/searchr1/searchr1_agent_loop.py](rlinf/agents/searchr1/searchr1_agent_loop.py)
- [rlinf/runners/agent_runner.py](rlinf/runners/agent_runner.py)
- [rlinf/runners/reasoning_runner.py](rlinf/runners/reasoning_runner.py)
- [rlinf/workers/agent/agent_loop.py](rlinf/workers/agent/agent_loop.py)

</details>



Training orchestration in RLinf coordinates distributed worker groups, training loop execution, data channel management, and metric logging. Runners serve as the top-level orchestration layer bridging actor workers (`FSDPActor` in [rlinf/workers/actor/fsdp_actor_worker.py]()), rollout workers (`MultiStepRolloutWorker` in [rlinf/workers/rollout/hf/huggingface_worker.py]()), environment workers (`EnvWorker` in [rlinf/workers/env/env_worker.py]()), agent loop workers (`AgentLoopWorker` in [rlinf/workers/agent/agent_loop.py]()), and optional critic or reward workers [rlinf/runners/embodied_runner.py:60-71](), [rlinf/runners/agent_runner.py:43-59]().

As a PARENT page, this document provides a high-level overview of training orchestration and links to dedicated child pages for deep technical details:
- **Runner Architecture ([Runner Architecture](#4.1))**: Details `EmbodiedRunner`, `ReasoningRunner`, `AgentRunner` [rlinf/runners/agent_runner.py:43](), `SFTRunner`, `OfflineRunner`, evaluation runners, and worker orchestration [rlinf/runners/embodied_runner.py:57-71]().
- **Synchronous vs Asynchronous Execution ([Synchronous vs Asynchronous Execution](#4.2))**: Compares execution modes, asynchronous runner implementations, and worker throughput trade-offs.
- **Weight Synchronization Strategies ([Weight Synchronization Strategies](#4.3))**: Covers blocking/non-blocking sync, bucket/patch syncers, and NCCL transfers [rlinf/workers/rollout/hf/huggingface_worker.py:130-138]().

---

## Overview of Runner Responsibilities

Runners are responsible for worker lifecycle management, executing training sequences, managing channel-based communication, and handling metric collection and checkpoint resumption [rlinf/runners/embodied_runner.py:57-125](), [rlinf/runners/reasoning_runner.py:54-156]().

The core runner classes implemented across different domains include:
*   **`EmbodiedRunner`**: Orchestrates embodied RL tasks like robotic control using algorithms such as PPO, GRPO, SAC, and NFT [rlinf/runners/embodied_runner.py:57-71]().
*   **`ReasoningRunner`**: Orchestrates agentic and reasoning tasks leveraging inference backends like SGLang and vLLM [rlinf/runners/reasoning_runner.py:54-73]().
*   **`AgentRunner`**: Orchestrates agentic RL training with multi-turn tool interactions, built on top of `ReasoningRunner` [rlinf/runners/agent_runner.py:43-71]().
*   **`SFTRunner`**: Coordinates supervised fine-tuning workflows for policy and reward models.
*   **`OfflineRunner`**: Handles offline reinforcement learning workflows where actors train on local datasets while env/rollout handle evaluation.

### Runner Mapping

| Role | Code Entity |
| :--- | :--- |
| **Embodied Orchestrator** | `EmbodiedRunner` [rlinf/runners/embodied_runner.py:57]() |
| **Reasoning Orchestrator** | `ReasoningRunner` [rlinf/runners/reasoning_runner.py:54]() |
| **Agent Orchestrator** | `AgentRunner` [rlinf/runners/agent_runner.py:43]() |
| **SFT Orchestrator** | `SFTRunner` |
| **Offline Orchestrator** | `OfflineRunner` |
| **Actor Worker** | `FSDPActor` [rlinf/workers/actor/fsdp_actor_worker.py:100]() |
| **Rollout Worker** | `MultiStepRolloutWorker` [rlinf/workers/rollout/hf/huggingface_worker.py:48]() |
| **Agent Loop Worker** | `AgentLoopWorker` [rlinf/workers/agent/agent_loop.py:82]() |
| **Env Worker** | `EnvWorker` [rlinf/workers/env/env_worker.py:46]() |

Title: "Runner-to-Worker Orchestration Topology"
```mermaid
graph TB
    EmbodiedRunner["EmbodiedRunner (rlinf/runners/embodied_runner.py)"] --> FSDPActor["FSDPActor (rlinf/workers/actor/fsdp_actor_worker.py)"]
    EmbodiedRunner --> MultiStepRolloutWorker["MultiStepRolloutWorker (rlinf/workers/rollout/hf/huggingface_worker.py)"]
    EmbodiedRunner --> EnvWorker["EnvWorker (rlinf/workers/env/env_worker.py)"]

    AgentRunner["AgentRunner (rlinf/runners/agent_runner.py)"] --> ReasoningRunner["ReasoningRunner (rlinf/runners/reasoning_runner.py)"]
    AgentRunner --> MAMegatronActor["MAMegatronActor (rlinf/workers/actor/ma_megatron_actor_worker.py)"]
    AgentRunner --> AgentLoopWorker["AgentLoopWorker (rlinf/workers/agent/agent_loop.py)"]
    AgentRunner --> ToolWorker["ToolWorker (rlinf/workers/agent/tool_worker.py)"]

    SFTRunner["SFTRunner (rlinf/runners/sft_runner.py)"] --> FSDPSftWorker["FSDPSftWorker (rlinf/workers/sft/fsdp_sft_worker.py)"]

    OfflineRunner["OfflineRunner (rlinf/runners/offline_runner.py)"] --> OActor["FSDPActor (rlinf/workers/actor/fsdp_actor_worker.py)"]
    OfflineRunner --> ORollout["MultiStepRolloutWorker (rlinf/workers/rollout/hf/huggingface_worker.py)"]
```
Sources: [rlinf/runners/embodied_runner.py:57-71](), [rlinf/runners/reasoning_runner.py:54-73](), [rlinf/runners/agent_runner.py:43-71](), [rlinf/workers/actor/fsdp_actor_worker.py:100](), [rlinf/workers/rollout/hf/huggingface_worker.py:48](), [rlinf/workers/env/env_worker.py:46](), [rlinf/workers/agent/agent_loop.py:82]()

---

## 4.1 Runner Architecture

The runner architecture establishes clean boundaries between model training (actors/critics) and environment/agent interaction (rollout/env/tool workers). Specialized runners manage distinct execution modalities, such as `EmbodiedRunner` for robotics, `ReasoningRunner` for LLM reasoning, and `AgentRunner` for multi-turn tool-augmented agent workflows [rlinf/runners/agent_runner.py:43-71](), while handling initialization, checkpoint discovery via `parse_global_step_from_checkpoint_path` [rlinf/utils/checkpoint.py:30]() and auto-resume utilities [rlinf/runners/embodied_runner.py:188-191]().

Title: "Agent Runner Code Entity Mapping"
```mermaid
graph LR
    AgentRunnerClass["AgentRunner (rlinf/runners/agent_runner.py)"] --> Searchr1AgentLoopWorker["Searchr1AgentLoopWorker (rlinf/agents/searchr1/searchr1_agent_loop.py)"]
    Searchr1AgentLoopWorker --> SearchToolWorker["SearchToolWorker (rlinf/agents/searchr1/search_tool_worker.py)"]
    AgentRunnerClass --> MAMegatronActor["MAMegatronActor (rlinf/workers/actor/ma_megatron_actor_worker.py)"]
```
Sources: [rlinf/runners/agent_runner.py:43-71](), [rlinf/agents/searchr1/searchr1_agent_loop.py:32](), [rlinf/agents/searchr1/search_tool_worker.py]()

For detailed coverage of runner subclasses, worker coordination responsibilities, and resume mechanisms, see [Runner Architecture](#4.1).

Sources: [rlinf/runners/embodied_runner.py:188-191](), [rlinf/utils/checkpoint.py:30](), [rlinf/runners/agent_runner.py:43-71]()

---

## 4.2 Synchronous vs Asynchronous Execution

Runners support both strict synchronous iterations and flexible asynchronous execution modes. Synchronous runners step sequentially through weight synchronization, trajectory collection, and policy updates. In contrast, asynchronous runners overlap environment bootstrapping, rollout generation, and training steps using background threads and asynchronous queues to maximize hardware utilization and throughput. For example, asynchronous runners leverage decoupled workers (`AsyncEnvWorker` and `AsyncMultiStepRolloutWorker`) to hide latency between simulation and model updates. The `EmbodiedRunner` can be configured to overlap environment bootstrapping via `overlap_env_bootstrap` [rlinf/runners/embodied_runner.py:79-81]().

For detailed analysis of throughput trade-offs, pipeline stages, and asynchronous worker variants, see [Synchronous vs Asynchronous Execution](#4.2).

Sources: [rlinf/runners/embodied_runner.py:79-81]()

---

## 4.3 Weight Synchronization Strategies

Weight synchronization bridges training engines and rollout/inference engines. Runners control when and how model parameters are transferred from actors to rollout workers using interval configurations (`runner.weight_sync_interval`) [rlinf/runners/embodied_runner.py:78]() and dedicated weight synchronization utilities [rlinf/workers/rollout/hf/huggingface_worker.py:130-138](). Strategies range from blocking transfers to non-blocking background syncs and EMA-based soft updates.

Title: "Weight Synchronization Dataflow and Channel Interaction"
```mermaid
graph LR
    FSDPActor["FSDPActor (rlinf/workers/actor/fsdp_actor_worker.py)"] -- "sync_model_to_rollout()" --> Channel["Channel (rlinf/scheduler/channel.py)"]
    Channel -- "sync_model_from_actor()" --> MultiStepRolloutWorker["MultiStepRolloutWorker (rlinf/workers/rollout/hf/huggingface_worker.py)"]
    MultiStepRolloutWorker -- "metric_logger.log()" --> MetricLogger["MetricLogger (rlinf/utils/metric_logger.py)"]
```
Sources: [rlinf/runners/embodied_runner.py:78](), [rlinf/workers/rollout/hf/huggingface_worker.py:130-138]()

For detailed mechanics on bucket syncers, NCCL transfers, and staleness thresholds, see [Weight Synchronization Strategies](#4.3).

Sources: [rlinf/runners/embodied_runner.py:78](), [rlinf/workers/rollout/hf/huggingface_worker.py:130-138]()

---

# Page: Runner Architecture

# Runner Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/agentic/searchr1/qwen2.5.rst](docs/source-en/rst_source/examples/agentic/searchr1/qwen2.5.rst)
- [docs/source-en/rst_source/guides/resume.rst](docs/source-en/rst_source/guides/resume.rst)
- [docs/source-zh/rst_source/examples/agentic/searchr1/qwen2.5.rst](docs/source-zh/rst_source/examples/agentic/searchr1/qwen2.5.rst)
- [docs/source-zh/rst_source/guides/resume.rst](docs/source-zh/rst_source/guides/resume.rst)
- [examples/agent/searchr1/train.py](examples/agent/searchr1/train.py)
- [rlinf/agents/searchr1/searchr1_agent_loop.py](rlinf/agents/searchr1/searchr1_agent_loop.py)
- [rlinf/hybrid_engines/fsdp/optim.py](rlinf/hybrid_engines/fsdp/optim.py)
- [rlinf/hybrid_engines/fsdp/strategy/base.py](rlinf/hybrid_engines/fsdp/strategy/base.py)
- [rlinf/hybrid_engines/fsdp/strategy/checkpoint.py](rlinf/hybrid_engines/fsdp/strategy/checkpoint.py)
- [rlinf/hybrid_engines/fsdp/strategy/fsdp.py](rlinf/hybrid_engines/fsdp/strategy/fsdp.py)
- [rlinf/runners/agent_runner.py](rlinf/runners/agent_runner.py)
- [rlinf/runners/reasoning_runner.py](rlinf/runners/reasoning_runner.py)
- [rlinf/utils/utils.py](rlinf/utils/utils.py)
- [rlinf/workers/agent/agent_loop.py](rlinf/workers/agent/agent_loop.py)

</details>



## Purpose and Scope
Runners serve as the top-level orchestration layer in RLinf, coordinating the entire reinforcement learning and evaluation lifecycle across distributed worker groups. A runner is responsible for initializing worker infrastructure (`Worker` and `WorkerGroup`), establishing inter-worker communication channels (`Channel`), orchestrating forward/backward training loops, and managing checkpoint persistence and metric logging. RLinf provides specialized runner implementations tailored for Embodied AI (`EmbodiedRunner`) [rlinf/runners/embodied_runner.py:57-71](), Agentic and Reasoning AI (`ReasoningRunner`, `AgentRunner`) [rlinf/runners/agent_runner.py:42-55](), Supervised Fine-Tuning (`SFTRunner`), Offline RL (`OfflineRunner`) [rlinf/runners/offline_runner.py:34-43](), and evaluation protocols (`EmbodiedEvalRunner`, `ReasoningEvalRunner`, `AgentEvalRunner`) [rlinf/runners/embodied_eval_runner.py:32-40](), [rlinf/runners/reasoning_eval_runner.py:40-50](), [rlinf/runners/agent_eval_runner.py:40-52]().

Sources: [rlinf/runners/embodied_runner.py:57-71](), [rlinf/runners/offline_runner.py:34-43](), [rlinf/runners/embodied_eval_runner.py:32-40](), [rlinf/runners/agent_runner.py:42-55](), [rlinf/runners/reasoning_eval_runner.py:40-50](), [rlinf/runners/agent_eval_runner.py:40-52]()

## Runner Responsibilities

Runners act as the control plane for distributed training. Their core responsibilities include:

| Responsibility | Description | Code Entities |
|---------------|-------------|---|
| **Worker Group Orchestration** | Create and launch worker groups (`actor`, `rollout`, `env`, `critic`, `reward`, `tool`) with specified placement strategies. | `Worker.create_group()`, `ModelParallelComponentPlacement` [rlinf/workers/env/env_worker.py:71]() |
| **Channel Management** | Establish typed communication channels between worker groups for distributed data exchange. | `Channel.create()` [rlinf/runners/embodied_runner.py:99-114]() |
| **Weight Synchronization** | Coordinate periodic model weight broadcasts or updates from actor/trainer workers to rollout or inference engines. | `update_rollout_weights()` [rlinf/runners/offline_runner.py:133-140](), `WeightSyncer` [rlinf/workers/rollout/hf/huggingface_worker.py:130-138]() |
| **Training Loop Execution** | Drive interaction, data collection, advantage estimation, and gradient update steps. | `EmbodiedRunner`, `OfflineRunner`, `ReasoningRunner`, `AgentRunner` [rlinf/runners/embodied_runner.py:57](), [rlinf/runners/offline_runner.py:34](), [rlinf/runners/agent_runner.py:42]() |
| **Checkpointing & Auto-Resume** | Parse global steps from checkpoints, restore optimizer/model states, and handle periodic saves via stateful checkpointing. | `parse_global_step_from_checkpoint_path()` [rlinf/utils/checkpoint.py:19-40](), `Checkpoint` [rlinf/hybrid_engines/fsdp/strategy/checkpoint.py:34-128]() |
| **Metrics Collection** | Aggregate training and validation metrics and stream them to logging backends. | `MetricLogger`, `print_metrics_table_async()` [rlinf/runners/embodied_runner.py:129-174]() |

Sources: [rlinf/runners/embodied_runner.py:57-191](), [rlinf/runners/offline_runner.py:34-140](), [rlinf/utils/checkpoint.py:19-40](), [rlinf/workers/env/env_worker.py:71](), [rlinf/workers/rollout/hf/huggingface_worker.py:130-138](), [rlinf/runners/agent_runner.py:42](), [rlinf/hybrid_engines/fsdp/strategy/checkpoint.py:34-128]()

## Runner Class Hierarchy and Code Entity Space

The following diagram bridges high-level runner concepts to their precise implementation classes and the distributed worker entities they coordinate within the codebase, associating natural language domain terms with code identifiers.

Title: "RunnerAndWorkerAssociation"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Embodied["Embodied Training Runner"]
        NL_Reasoning["Reasoning/Agentic Training Runner"]
        NL_SFT["Supervised Fine-Tuning Runner"]
        NL_Offline["Offline RL Runner"]
        NL_EmbodiedEval["Embodied Evaluation Runner"]
        NL_ReasoningEval["Reasoning Evaluation Runner"]
        NL_AgentEval["Agentic Evaluation Runner"]
    end

    subgraph "CodeEntitySpace"
        EmbodiedRunner["EmbodiedRunner"]
        ReasoningRunner["ReasoningRunner"]
        AgentRunner["AgentRunner"]
        SFTRunner["SFTRunner"]
        OfflineRunner["OfflineRunner"]
        EmbodiedEvalRunner["EmbodiedEvalRunner"]
        ReasoningEvalRunner["ReasoningEvalRunner"]
        AgentEvalRunner["AgentEvalRunner"]
        
        MultiStepRolloutWorker["MultiStepRolloutWorker"]
        EnvWorker["EnvWorker"]
        EmbodiedFSDPActor["EmbodiedFSDPActor"]
        EmbodiedRewardWorker["EmbodiedRewardWorker"]
        MegatronActor["MegatronActor"]
        FSDPActor["FSDPActor"]
        SGLangWorker["SGLangWorker"]
        MegatronCritic["MegatronCritic"]
        AgentLoopWorker["AgentLoopWorker"]
        ToolWorker["ToolWorker"]
    end
    
    NL_Embodied --> EmbodiedRunner
    NL_Reasoning --> ReasoningRunner
    NL_Reasoning --> AgentRunner
    NL_SFT --> SFTRunner
    NL_Offline --> OfflineRunner
    NL_EmbodiedEval --> EmbodiedEvalRunner
    NL_ReasoningEval --> ReasoningEvalRunner
    NL_AgentEval --> AgentEvalRunner

    EmbodiedRunner -->|"manages"| MultiStepRolloutWorker
    EmbodiedRunner -->|"manages"| EnvWorker
    EmbodiedRunner -->|"manages"| EmbodiedFSDPActor
    EmbodiedRunner -->|"manages"| EmbodiedRewardWorker
    
    EmbodiedEvalRunner -->|"manages"| MultiStepRolloutWorker
    EmbodiedEvalRunner -->|"manages"| EnvWorker

    ReasoningRunner -->|"manages"| MegatronActor
    ReasoningRunner -->|"manages"| FSDPActor
    ReasoningRunner -->|"manages"| SGLangWorker
    ReasoningRunner -->|"manages"| MegatronCritic

    AgentRunner -->|"inherits from"| ReasoningRunner
    AgentRunner -->|"manages"| AgentLoopWorker
    AgentRunner -->|"manages"| ToolWorker

    ReasoningEvalRunner -->|"manages"| SGLangWorker
    ReasoningEvalRunner -->|"manages"| EmbodiedRewardWorker

    AgentEvalRunner -->|"inherits from"| ReasoningEvalRunner
    AgentEvalRunner -->|"manages"| AgentLoopWorker
    AgentEvalRunner -->|"manages"| ToolWorker
```
Sources: [rlinf/runners/embodied_runner.py:57-71](), [rlinf/runners/offline_runner.py:34-43](), [rlinf/runners/embodied_eval_runner.py:32-40](), [rlinf/runners/agent_runner.py:42-55](), [rlinf/runners/reasoning_eval_runner.py:40-50](), [rlinf/runners/agent_eval_runner.py:40-52](), [rlinf/workers/actor/fsdp_actor_worker.py:99-105](), [rlinf/workers/rollout/hf/huggingface_worker.py:48-52](), [rlinf/workers/env/env_worker.py:46-56](), [rlinf/workers/agent/agent_loop.py:89-95](), [rlinf/workers/agent/tool_worker.py:30-34]()

## Specialized Runner Types

### Embodied AI and Offline Runners
- **`EmbodiedRunner`**: Coordinates synchronous or pipeline-parallel embodied RL training across environment workers (`EnvWorker`), rollout workers (`MultiStepRolloutWorker`), policy actors (`EmbodiedFSDPActor`), and optional reward workers [rlinf/runners/embodied_runner.py:57-71]().
- **`OfflineRunner`**: Orchestrates offline RL datasets, reward labeling (e.g., RECAP, STEAM), and policy optimization without active online simulation [rlinf/runners/offline_runner.py:34-43]().
- **`EmbodiedEvalRunner`**: Standalone evaluation runner that coordinates `MultiStepRolloutWorker` and `EnvWorker` to execute evaluation rollouts and compute metrics [rlinf/runners/embodied_eval_runner.py:32-40]().

### Agentic and Reasoning Runners
- **`ReasoningRunner`**: Base class for reasoning tasks, managing actor, rollout, and optional reward workers. It handles data loading, model parallelism, and weight synchronization for LLM-based reasoning [rlinf/runners/reasoning_runner.py:40-52]().
- **`AgentRunner`**: Extends `ReasoningRunner` for agentic tasks, incorporating `AgentLoopWorker` and `ToolWorker` to manage multi-turn interactions and tool usage [rlinf/runners/agent_runner.py:42-55](). It also supports "solid rollouts" for calling other LLMs without training [rlinf/runners/agent_runner.py:54]().
- **`ReasoningEvalRunner`**: Provides evaluation capabilities for reasoning tasks, coordinating rollout and reward workers to process validation datasets and log metrics [rlinf/runners/reasoning_eval_runner.py:40-50]().
- **`AgentEvalRunner`**: Extends `ReasoningEvalRunner` for evaluating agentic tasks, integrating `AgentLoopWorker` and `ToolWorker` for evaluation scenarios involving tools and multi-turn interactions [rlinf/runners/agent_eval_runner.py:40-52]().

### Supervised Fine-Tuning (SFT) Runner
- **`SFTRunner`**: Manages supervised fine-tuning workflows, typically for large language models or vision-language models. It orchestrates data loading, model training, and evaluation for SFT tasks.

Sources: [rlinf/runners/embodied_runner.py:57-71](), [rlinf/runners/offline_runner.py:34-43](), [rlinf/runners/embodied_eval_runner.py:32-40](), [rlinf/runners/reasoning_runner.py:40-52](), [rlinf/runners/agent_runner.py:42-55](), [rlinf/runners/reasoning_eval_runner.py:40-50](), [rlinf/runners/agent_eval_runner.py:40-52]()

## Component Initialization and Worker Orchestration

Runners initialize distributed worker groups in a strict dependency order to bound peak cluster memory allocation and ensure proper synchronization before execution begins.

Title: "InitializationSequenceAndEntityMapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Init["Worker Group Initialization Pipeline"]
    end

    subgraph "CodeEntitySpace"
        CE_Rollout["MultiStepRolloutWorker"]
        CE_Env["EnvWorker"]
        CE_Actor["Actor/FSDPActor"]
        CE_Reward["EmbodiedRewardWorker"]
        CE_AgentLoop["AgentLoopWorker"]
        CE_ToolWorker["ToolWorker"]
        CE_Checkpointer["parse_global_step_from_checkpoint_path"]
    end

    subgraph "OrchestrationFlow"
        InitStart["Runner.init_workers()"]
        InitStart --> CallRollout["rollout.init_worker()"]
        CallRollout --> CallEnv["env.init_worker()"]
        CallEnv --> CallReward["reward.init_worker() (if present)"]
        CallReward --> CallActor["actor.init_worker()"]
        CallActor --> WaitHandles["Wait on Async Handles"]
        WaitHandles --> CheckpointResume["load_checkpoint()"]

        subgraph "AgentRunner Specific Initialization"
            AgentInitStart["AgentRunner.init_rollout_workers()"]
            AgentInitStart --> AgentCallRollout["rollout.init_worker()"]
            AgentCallRollout --> AgentCallSolidRollouts["solid_rollout.init_worker() (for each solid rollout)"]
            AgentCallSolidRollouts --> AgentCallToolWorkers["tool_worker.init_worker() (for each tool worker)"]
            AgentCallToolWorkers --> AgentWaitHandles["Wait on Async Handles"]
            AgentWaitHandles --> AgentCallAgentLoop["agent_loop.init_worker()"]
        end
    end

    NL_Init --> InitStart
    CE_Rollout --> CallRollout
    CE_Env --> CallEnv
    CE_Reward --> CallReward
    CE_Actor --> CallActor
    CE_Checkpointer --> CheckpointResume

    NL_Init --> AgentInitStart
    CE_Rollout --> AgentCallRollout
    CE_ToolWorker --> AgentCallToolWorkers
    CE_AgentLoop --> AgentCallAgentLoop
```
Sources: [rlinf/runners/offline_runner.py:107-132](), [rlinf/workers/env/env_worker.py:46-56](), [rlinf/workers/rollout/hf/huggingface_worker.py:48-52](), [rlinf/utils/checkpoint.py:19-40](), [rlinf/runners/embodied_runner.py:176-187](), [rlinf/runners/agent_runner.py:121-163]()

## Channel-Based Inter-Worker Communication

Runners establish typed communication channels (`Channel`) to pass data payloads between worker groups without routing large tensors through the runner driver process.

| Channel Identifier | Associated Runner | Role and Purpose |
|--------------------|-------------------|------------------|
| `env_channel` | `EmbodiedRunner` / `EmbodiedEvalRunner` / `OfflineRunner` | Transmits environment observations and reset states to rollout workers [rlinf/runners/embodied_runner.py:99](), [rlinf/runners/embodied_eval_runner.py:45](), [rlinf/runners/offline_runner.py:50]() |
| `rollout_channel` | `EmbodiedRunner` / `EmbodiedEvalRunner` / `OfflineRunner` | Passes generated policy actions back to environment workers [rlinf/runners/embodied_runner.py:100](), [rlinf/runners/embodied_eval_runner.py:46](), [rlinf/runners/offline_runner.py:51]() |
| `actor_channel` | `EmbodiedRunner` | Routes collected trajectory chunks to actor workers for training [rlinf/runners/embodied_runner.py:103-110]() |
| `reward_channel` | `EmbodiedRunner` / `ReasoningRunner` / `ReasoningEvalRunner` | Coordinates external reward calculations between environments/rollouts and reward models [rlinf/runners/embodied_runner.py:111-114](), [rlinf/runners/reasoning_runner.py:67-70](), [rlinf/runners/reasoning_eval_runner.py:65-68]() |
| `dataloader_channel` | `ReasoningRunner` / `ReasoningEvalRunner` | Dispatches prompt batches from dataset iterators to inference workers [rlinf/runners/reasoning_runner.py:60](), [rlinf/runners/reasoning_eval_runner.py:60]() |
| `inference_channel` | `ReasoningRunner` | Routes inference requests between workers, especially for recomputing logprobs [rlinf/runners/reasoning_runner.py:71-72]() |
| `generate_input_channel` | `AgentRunner` / `AgentEvalRunner` | Sends generation requests (prompts, sampling params) to rollout workers from the agent loop [rlinf/runners/agent_runner.py:89](), [rlinf/runners/agent_eval_runner.py:81]() |
| `generate_output_channel` | `AgentRunner` / `AgentEvalRunner` | Receives generation results (responses, logprobs) from rollout workers to the agent loop [rlinf/runners/agent_runner.py:90](), [rlinf/runners/agent_eval_runner.py:82]() |
| `solid_generate_input_channels` | `AgentRunner` / `AgentEvalRunner` | Channels for sending generation requests to "solid" (non-training) rollout workers [rlinf/runners/agent_runner.py:91-95](), [rlinf/runners/agent_eval_runner.py:83-87]() |
| `tool_channel_info_map` | `AgentRunner` / `AgentEvalRunner` | Maps tool worker names to their input channels for tool calls [rlinf/runners/agent_runner.py:96-107](), [rlinf/runners/agent_eval_runner.py:88-99]() |
| `tool_output_channel` | `AgentRunner` / `AgentEvalRunner` | Receives results from tool workers [rlinf/runners/agent_runner.py:109](), [rlinf/runners/agent_eval_runner.py:101]() |

Sources: [rlinf/runners/embodied_runner.py:99-114](), [rlinf/runners/embodied_eval_runner.py:45-46](), [rlinf/runners/offline_runner.py:50-51](), [rlinf/runners/reasoning_runner.py:60-72](), [rlinf/runners/agent_runner.py:89-109](), [rlinf/runners/reasoning_eval_runner.py:60-68](), [rlinf/runners/agent_eval_runner.py:81-101]()

## Checkpoint and Auto-Resume Architecture

Runners integrate checkpoint management and auto-resume utilities to support fault tolerance and long-running training jobs:

- **Global Step Parsing**: The utility function `parse_global_step_from_checkpoint_path()` extracts the training step integer from checkpoint directory structures [rlinf/utils/checkpoint.py:19-40]().
- **Stateful Checkpointing**: The `Checkpoint` class (inheriting from PyTorch's `Stateful`) constructs and parses state dictionaries containing model weights, optimizer states, learning rate schedulers, and RNG states across distributed ranks [rlinf/hybrid_engines/fsdp/strategy/checkpoint.py:34-128]().
- **Backend Checkpoint Layouts**:
  - **FSDP / FSDP2**: Uses PyTorch Distributed Checkpoint (DCP) or per-rank `local_shard` files (such as `checkpoint_rank_0.pt`), storing sharded weights, optimizer states, and RNG states [docs/source-en/rst_source/guides/resume.rst:68-116]().
  - **Megatron**: Saves sharded weights under `mp_rank_*` directories alongside `distrib_optim.pt` and `data.pt` for dataloader sampler resumption [docs/source-en/rst_source/guides/resume.rst:31-65]().
- **Resumption Flow**: During initialization, if `runner.resume_dir` is provided, runners automatically locate the snapshot, restore worker parameters, and resume step counting from the saved global step [docs/source-en/rst_source/guides/resume.rst:117-148]().

Sources: [rlinf/utils/checkpoint.py:19-40](), [rlinf/hybrid_engines/fsdp/strategy/checkpoint.py:34-128](), [docs/source-en/rst_source/guides/resume.rst:31-148]()

---

# Page: Synchronous vs Asynchronous Execution

# Synchronous vs Asynchronous Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/embodied-e2e-tests.yml](.github/workflows/embodied-e2e-tests.yml)
- [requirements/install.sh](requirements/install.sh)
- [rlinf/workers/rollout/hf/huggingface_worker.py](rlinf/workers/rollout/hf/huggingface_worker.py)
- [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-pipeline-mg-sgl.yaml](tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-pipeline-mg-sgl.yaml)
- [tests/unit_tests/test_utils.py](tests/unit_tests/test_utils.py)

</details>



## Purpose and Scope

This document details the execution modes available in RLinf for training embodied RL agents: **synchronous** and **asynchronous**. Synchronous execution maintains strict step-by-step coordination across environment interaction, rollout generation, and policy training [rlinf/runners/embodied_runner.py:52](). Asynchronous execution decouples these components into long-running background tasks coordinated via `Channel` primitives and managed by specialized runners such as `AsyncEmbodiedRunner` [rlinf/runners/async_embodied_runner.py:42]() and `AsyncPPOEmbodiedRunner` [rlinf/runners/async_ppo_embodied_runner.py:37]().

Sources: [rlinf/runners/embodied_runner.py:52](), [rlinf/runners/async_embodied_runner.py:42](), [rlinf/runners/async_ppo_embodied_runner.py:37]()

---

## Synchronous Execution Model

### Core Architecture

Synchronous execution uses sequential blocking loops where each training iteration must wait for rollout generation, reward computation, advantage estimation, and policy updates to complete sequentially [rlinf/runners/embodied_runner.py:52](). Managed primarily by `EmbodiedRunner`, this mode is robust and sample-efficient but can suffer from hardware underutilization when environment step times or model inference latencies vary across worker nodes.

Title: "Synchronous Training Loop Architecture and Code Mapping"
```mermaid
graph TB
    subgraph "Execution Controller"
        Runner["EmbodiedRunner.run()<br/>rlinf/runners/embodied_runner.py"]
    end

    subgraph "Synchronous Execution Stages"
        EnvInteract["EnvWorker.interact()<br/>rlinf/workers/env/env_worker.py"]
        RolloutGen["MultiStepRolloutWorker.generate()<br/>rlinf/workers/rollout/hf/huggingface_worker.py"]
        PolicyTrain["FSDPPolicyWorker.run_training()<br/>rlinf/workers/actor/fsdp_policy_worker.py"]
    end

    Runner -->|"1. Blocking Call"| EnvInteract
    EnvInteract -->|"2. Blocking Call"| RolloutGen
    RolloutGen -->|"3. Blocking Call"| PolicyTrain
    PolicyTrain -->|"4. Next Iteration"| Runner
```
Sources: [rlinf/runners/embodied_runner.py:52]()

---

## Asynchronous Execution Model

### Core Architecture and Code Entities

Asynchronous execution allows environment workers, rollout workers, and actor training loops to execute concurrently without waiting for synchronous barrier synchronization [rlinf/runners/async_embodied_runner.py:42](), [rlinf/runners/async_ppo_embodied_runner.py:37](). 

The infrastructure relies on the following key code entities:
- `AsyncEmbodiedRunner` [rlinf/runners/async_embodied_runner.py:42](): Coordinates off-policy asynchronous algorithms (e.g., SAC, DAgger).
- `AsyncPPOEmbodiedRunner` [rlinf/runners/async_ppo_embodied_runner.py:37](): Coordinates asynchronous PPO training loops with long-running env and rollout workers.
- `AsyncEnvWorker` [rlinf/workers/env/async_env_worker.py:23](): Wraps environment interaction in an asynchronous `asyncio.Task` [rlinf/workers/env/async_env_worker.py:31-54]().
- `AsyncMultiStepRolloutWorker` [rlinf/workers/rollout/hf/async_huggingface_worker.py:23](): Generates rollouts asynchronously and manages background weight polling [rlinf/workers/rollout/hf/async_huggingface_worker.py:61-87]().
- `AsyncEmbodiedSACFSDPPolicy`: Handles asynchronous SAC updates using a background replay buffer and incoming trajectory queues.
- `AsyncEmbodiedDAGGERFSDPPolicy`: Coordinates asynchronous DAgger training with background rollout and LeRobot dataset ingestion threads.

Title: "Asynchronous Component Data Flow and Code Mapping"
```mermaid
graph TB
    subgraph "Runner Layer"
        AsyncRunner["AsyncPPOEmbodiedRunner<br/>rlinf/runners/async_ppo_embodied_runner.py"]
        AsyncEmbRunner["AsyncEmbodiedRunner<br/>rlinf/runners/async_embodied_runner.py"]
    end

    subgraph "Worker Layer"
        EnvWorker["AsyncEnvWorker<br/>rlinf/workers/env/async_env_worker.py"]
        RolloutWorker["AsyncMultiStepRolloutWorker<br/>rlinf/workers/rollout/hf/async_huggingface_worker.py"]
        ActorWorkerSAC["AsyncEmbodiedSACFSDPPolicy"]
        ActorWorkerDAGGER["AsyncEmbodiedDAGGERFSDPPolicy"]
    end

    subgraph "Communication Channels"
        EnvMetricChannel["Channel: EnvMetric<br/>rlinf/runners/async_embodied_runner.py:55"]
        RolloutMetricChannel["Channel: RolloutMetric<br/>rlinf/runners/async_embodied_runner.py:56"]
        ActorChannel["Channel: Actor<br/>rlinf/runners/async_embodied_runner.py:146"]
        EnvChannel["Channel: Env<br/>rlinf/runners/async_embodied_runner.py:138"]
        RolloutChannel["Channel: Rollout<br/>rlinf/runners/async_embodied_runner.py:144"]
        RewardChannel["Channel: Reward<br/>rlinf/runners/async_embodied_runner.py:145"]
    end

    AsyncEmbRunner -- "init_weight_sync_state()" --> AsyncEmbRunner
    AsyncEmbRunner -- "update_rollout_weights()" --> RolloutWorker
    AsyncEmbRunner -- "env.interact()" --> EnvWorker
    AsyncEmbRunner -- "rollout.generate()" --> RolloutWorker
    AsyncEmbRunner -- "actor.recv_rollout_trajectories()" --> ActorWorkerSAC
    AsyncEmbRunner -- "actor.recv_rollout_trajectories()" --> ActorWorkerDAGGER

    EnvWorker -- "metric_channel.put(metrics, async_op=True)" --> EnvMetricChannel
    RolloutWorker -- "metric_channel.put(metrics, async_op=True)" --> RolloutMetricChannel

    EnvWorker -- "input_channel" --> EnvChannel
    EnvWorker -- "rollout_channel" --> RolloutChannel
    EnvWorker -- "reward_channel" --> RewardChannel

    RolloutWorker -- "input_channel" --> RolloutChannel
    RolloutWorker -- "output_channel" --> EnvChannel
    RolloutWorker -- "actor_channel" --> ActorChannel

    ActorWorkerSAC -- "input_channel" --> ActorChannel
    ActorWorkerDAGGER -- "input_channel" --> ActorChannel

    AsyncEmbRunner -- "get_env_metrics()" --> EnvMetricChannel
    AsyncEmbRunner -- "get_rollout_metrics()" --> RolloutMetricChannel
```
Sources: [rlinf/runners/async_embodied_runner.py:42](), [rlinf/runners/async_ppo_embodied_runner.py:37](), [rlinf/workers/env/async_env_worker.py:23](), [rlinf/workers/rollout/hf/async_huggingface_worker.py:23](), [rlinf/workers/env/async_env_worker.py:31-54](), [rlinf/workers/rollout/hf/async_huggingface_worker.py:61-87](), [rlinf/runners/async_embodied_runner.py:55-57](), [rlinf/runners/async_embodied_runner.py:138](), [rlinf/runners/async_embodied_runner.py:144-146]()

### Trajectory Storage and Staleness Control

Because rollout and environment workers run independently of the actor's training step, policies can evaluate older model versions. To mitigate sample staleness:
1. `AsyncMultiStepRolloutWorker` implements `wait_if_stale()` to throttle rollout generation if the worker version drifts too far ahead of the configured `staleness_threshold` [rlinf/workers/rollout/hf/async_huggingface_worker.py:28](), [rlinf/workers/rollout/hf/async_huggingface_worker.py:89-106]().
2. The asynchronous runners integrate with `AsyncWeightSyncMixin` to manage non-blocking parameter updates from the actor to rollout workers [rlinf/runners/async_weight_sync_mixin.py]().

Sources: [rlinf/workers/rollout/hf/async_huggingface_worker.py:28](), [rlinf/workers/rollout/hf/async_huggingface_worker.py:89-106](), [rlinf/runners/async_weight_sync_mixin.py]()

---

## Weight Synchronization Strategies

Asynchronous execution requires frequent weight synchronization between the training actor and inference rollout workers. RLinf provides `AsyncWeightSyncMixin` and `WeightSyncer` utilities to support non-blocking background weight updates [rlinf/runners/async_weight_sync_mixin.py]().

### Blocking vs Non-Blocking Weight Sync
- **Blocking Sync**: The runner invokes `update_rollout_weights()` and blocks until the parameter transfer completes [rlinf/runners/async_ppo_embodied_runner.py:113]().
- **Non-Blocking Background Sync (`no_wait=True`)**: Triggered when `sync_weight_no_wait=true` is enabled in configuration [rlinf/workers/rollout/hf/async_huggingface_worker.py:33-35](). The runner initiates the sync request without blocking the main training loop via `update_rollout_weights(no_wait=self.sync_weight_no_wait)` [rlinf/runners/async_ppo_embodied_runner.py:160](). If a previous sync is still in flight, incoming sync requests are coalesced.

Title: "Non-Blocking Weight Synchronization Architecture and Code Mapping"
```mermaid
sequenceDiagram
    participant Runner as "AsyncWeightSyncMixin<br/>rlinf/runners/async_weight_sync_mixin.py"
    participant Rollout as "AsyncMultiStepRolloutWorker<br/>rlinf/workers/rollout/hf/async_huggingface_worker.py"
    participant Actor as "FSDPActor"

    Runner->>Runner: "update_rollout_weights(no_wait=True)"
    Runner->>Rollout: "request_actor_sync_model()"
    Runner->>Actor: "sync_model_to_rollout()"
    Note over Runner: Returns immediately (non-blocking)
    
    loop "Background Poll Loop on Rollout"
        Rollout->>Rollout: "_poll_background_weight_sync()"
        Rollout->>Rollout: "_recv_and_apply_actor_sync()"
    end
```
Sources: [rlinf/runners/async_weight_sync_mixin.py](), [rlinf/runners/async_ppo_embodied_runner.py:113](), [rlinf/runners/async_ppo_embodied_runner.py:160](), [rlinf/workers/rollout/hf/async_huggingface_worker.py:33-35](), [rlinf/workers/rollout/hf/async_huggingface_worker.py:69-70]()

### Patch and Bucket Syncers

RLinf offers two primary strategies for weight synchronization, implemented within the `WeightSyncer` interface:

-   **`patch`**: Incremental synchronization. The sender maintains a snapshot and only transmits the changed parameters (patches) relative to that snapshot. This is particularly efficient for large models where only a small fraction of weights change per update, such as VLM-based policies that freeze most of the VLM. The `patch` mode requires the sender-side `state_dict` to be on GPU for optimized patch construction. It also supports an initial bootstrap sync to align sender and receiver before incremental updates.
-   **`bucket`**: Bucketized tensor synchronization. Selected tensors are sent in full, bucket by bucket. This mode typically transmits trainable parameters and persistent buffers. It has no special device requirements for the sender-side `state_dict`.

Configuration for these strategies is managed via Hydra, with `patch_syncer` being the recommended default for embodied VLA configurations.

Sources: [docs/source-en/rst_source/extending/weight_syncer.rst:30-41]()

---

## Performance and Throughput Trade-offs

| Execution Mode | Runner Class | Worker Architecture | Throughput vs Latency Trade-off |
| :--- | :--- | :--- | :--- |
| **Synchronous** | `EmbodiedRunner` [rlinf/runners/embodied_runner.py:42]() | Sequential execution blocks | Low throughput, zero staleness, straightforward debugging. |
| **Asynchronous** | `AsyncEmbodiedRunner` [rlinf/runners/async_embodied_runner.py:42](), `AsyncPPOEmbodiedRunner` [rlinf/runners/async_ppo_embodied_runner.py:37]() | Concurrent `asyncio.Task` loops [rlinf/workers/env/async_env_worker.py:31-54](), [rlinf/workers/rollout/hf/async_huggingface_worker.py:53-55]() | High throughput, hides inference and simulation bottlenecks, introduces bounded policy staleness. |

Sources: [rlinf/runners/embodied_runner.py:42](), [rlinf/runners/async_embodied_runner.py:42](), [rlinf/runners/async_ppo_embodied_runner.py:37](), [rlinf/workers/env/async_env_worker.py:31-54](), [rlinf/workers/rollout/hf/async_huggingface_worker.py:53-55]()

---

## Configuration Reference

Asynchronous execution parameters are controlled via Hydra configuration files (e.g., `staleness_threshold`, `sync_weight_no_wait`) [examples/embodiment/config/libero_spatial_async_ppo_openpi.yaml:44](). Typical experiment configurations define the worker placement and algorithm loss types to coordinate `AsyncMultiStepRolloutWorker`, `AsyncEnvWorker`, and actor policies.

For example, in `libero_spatial_async_ppo_openpi.yaml`, the `staleness_threshold` is set to `2`, meaning rollout workers can be up to 2 steps behind the actor's current version [examples/embodiment/config/libero_spatial_async_ppo_openpi.yaml:44](). The `sync_weight_no_wait` flag, when set to `True` in the actor configuration, enables non-blocking weight synchronization.

```yaml
# examples/embodiment/config/libero_spatial_async_ppo_openpi.yaml
algorithm:
  staleness_threshold: 2
  # ... other algorithm configs

actor:
  sync_weight_no_wait: True
  # ... other actor configs
```

Sources: [examples/embodiment/config/libero_spatial_async_ppo_openpi.yaml:44]()

---

# Page: Weight Synchronization Strategies

# Weight Synchronization Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/embodied/gr00t.rst](docs/source-en/rst_source/examples/embodied/gr00t.rst)
- [docs/source-zh/rst_source/examples/embodied/gr00t.rst](docs/source-zh/rst_source/examples/embodied/gr00t.rst)
- [rlinf/models/embodiment/gr00t/gr00t_n1d7/__init__.py](rlinf/models/embodiment/gr00t/gr00t_n1d7/__init__.py)
- [rlinf/models/embodiment/gr00t/gr00t_n1d7/gr00t_action_model.py](rlinf/models/embodiment/gr00t/gr00t_n1d7/gr00t_action_model.py)
- [tests/unit_tests/test_models.py](tests/unit_tests/test_models.py)

</details>



## Purpose and Scope

This page details the mechanisms and strategies used to synchronize model weights between actor training workers (such as `EmbodiedIQLFSDPPolicy` [rlinf/workers/actor/fsdp_iql_policy_worker.py:41-41]()) and rollout/inference workers (such as `AsyncMultiStepRolloutWorker` [tests/unit_tests/test_weight_syncer.py:56-58]()) in RLinf. Weight synchronization balances policy freshness and communication overhead across synchronous and asynchronous reinforcement learning regimes.

Sources: `[rlinf/workers/actor/fsdp_iql_policy_worker.py:41-41]`, `[tests/unit_tests/test_weight_syncer.py:56-58]`

---

## Weight Syncer Architecture and Core Interface

The abstract base class `WeightSyncer` ([rlinf/hybrid_engines/weight_syncer/base.py:30-55]()) defines the uniform protocol for parameter synchronization across worker groups. It decouples serialization and transport from runner orchestration via four core methods:
* `init_sender(...)`: One-time initialization on the sender (actor) side ([rlinf/hybrid_engines/weight_syncer/base.py:56-66]()).
* `init_receiver(...)`: One-time initialization on the receiver (rollout) side ([rlinf/hybrid_engines/weight_syncer/base.py:67-75]()).
* `sync(...)`: Serializes, transforms, and transmits the current weight state or sparse updates via a provided `SendFn` ([rlinf/hybrid_engines/weight_syncer/base.py:46-51]()).
* `apply(...)`: Receives and applies weights via a provided `RecvFn`, returning the applied version integer ([rlinf/hybrid_engines/weight_syncer/base.py:53-54]()).

Factory creation is handled by `WeightSyncer.create(config)` ([rlinf/hybrid_engines/weight_syncer/base.py:77-142]()), which instantiates either `BucketWeightSyncer` ([rlinf/hybrid_engines/weight_syncer/bucket_syncer.py:113-156]()) or `PatchWeightSyncer` based on the configuration group ([examples/embodiment/config/maniskill_async_ppo_openvlaoft.yaml:6]()).

### Diagram: Weight Syncer Initialization Flow (Natural Language to Code Entities)
```mermaid
graph TD
    HydraConfig["Hydra Configuration"] --> CheckType{"Weight Syncer Type?"}
    CheckType -- "type: bucket" --> BucketCreate["BucketWeightSyncer.create()"]
    CheckType -- "type: patch" --> PatchCreate["PatchWeightSyncer.create()"]
    BucketCreate --> BucketInstance["BucketWeightSyncer Instance"]
    PatchCreate --> PatchInstance["PatchWeightSyncer Instance"]
    BucketInstance --> Options["WeightSyncer._comm_options set"]
    PatchInstance --> Options
    Options --> Initialized["Initialized WeightSyncer"]

    subgraph Code Entities
        CheckType -.-> rlinf_hybrid_engines_weight_syncer_base_py_79_79["rlinf/hybrid_engines/weight_syncer/base.py:79"]
        BucketCreate -.-> rlinf_hybrid_engines_weight_syncer_base_py_82_97["rlinf/hybrid_engines/weight_syncer/base.py:82-97"]
        PatchCreate -.-> rlinf_hybrid_engines_weight_syncer_base_py_100_137["rlinf/hybrid_engines/weight_syncer/base.py:100-137"]
        Options -.-> rlinf_hybrid_engines_weight_syncer_base_py_141_141["rlinf/hybrid_engines/weight_syncer/base.py:141"]
    end
```
Sources: `[rlinf/hybrid_engines/weight_syncer/base.py:30-142]`, `[rlinf/hybrid_engines/weight_syncer/bucket_syncer.py:113-156]`, `[rlinf/hybrid_engines/weight_syncer/patch_syncer.py:35-163]`, `[examples/embodiment/config/maniskill_async_ppo_openvlaoft.yaml:6]`

---

## Blocking vs. Non-Blocking Weight Synchronization

RLinf supports both blocking and asynchronous synchronization workflows:

*   **Blocking Synchronization**: In synchronous runners, weight synchronization halts the training loop until weights are fully received and loaded by rollout workers.
*   **Non-Blocking Background Synchronization**: Managed via `AsyncWeightSyncMixin` ([rlinf/runners/async_weight_sync_mixin.py:20-108]()), allowing runners to issue asynchronous requests with `no_wait=True` ([rlinf/runners/async_weight_sync_mixin.py:81-105]()).
*   **Request Coalescing**: If a sync request arrives while a previous transfer is still in flight, `AsyncWeightSyncMixin._cleanup_pending_rollout_weight_sync` coalesces the request rather than queueing a backlog ([rlinf/runners/async_weight_sync_mixin.py:57-105]()).

Sources: `[rlinf/runners/async_weight_sync_mixin.py:20-109]`

---

## Bucket and Patch Syncers

RLinf provides two primary concrete synchronization strategies:

### Bucket Weight Syncer (`BucketWeightSyncer`)
The `BucketWeightSyncer` ([rlinf/hybrid_engines/weight_syncer/bucket_syncer.py:113-156]()) is designed for full tensor synchronization, where selected tensors are grouped into buckets for transfer.

*   **Bucket Creation**: `iter_named_tensor_buckets` ([rlinf/hybrid_engines/weight_syncer/bucket_syncer.py:34-111]()) packs selected state tensors into fixed-size byte buckets. It handles `DTensor` and `torch.Tensor` types, optionally casting floating-point tensors to a specified `bucket_dtype` for transport.
*   **Metadata**: The first bucket includes `_TOTAL_BUCKETS_KEY` and `_SYNCER_VERSION_KEY` for protocol coordination ([rlinf/hybrid_engines/weight_syncer/bucket_syncer.py:139-141]()).
*   **Device Handling**: There are no special device requirements for the sender-side `state_dict`. Parameters can reside on CPU or GPU, and the syncer stages them to `bucket_device` and `bucket_dtype` before sending.
*   **Receiver Application**: On the receiver side, `apply(...)` uses `model.load_state_dict(strict=False)` to apply the received buckets, allowing PyTorch to handle device and dtype conversions to the target model parameters.
*   **Agent-specific Key Rewriting**: The `_bucket_key` method ([rlinf/hybrid_engines/weight_syncer/bucket_syncer.py:157-172]()) handles special cases for parameter names, such as ignoring `_extra_state` and rewriting `model.language_model.` prefixes for agent models with visual components.

### Patch Weight Syncer (`PatchWeightSyncer`)
The `PatchWeightSyncer` is optimized for sparse incremental updates, sending only the changed parts of the model weights.

*   **Sparse Updates**: It computes differences against a local weight snapshot, which can be maintained on GPU (`GPUSnapshotPatchBuilder`) or CPU (`CPUSnapshotPatchBuilder`) ([tests/unit_tests/test_weight_syncer.py:40-42]()).
*   **Patch Encoding**: Changed values are encoded in COO-like structures, specifically `WeightPatch` ([rlinf/hybrid_engines/weight_syncer/patch_syncer.py:140-165]()) and `EmptyWeightPatch` ([rlinf/hybrid_engines/weight_syncer/patch_syncer.py:100-137]()). These dataclasses contain fields like `version`, `ordinals`, `nnz_per_tensor`, `rows`, `cols`, and `values`.
*   **Metadata Optimizations**:
    *   `downscale_nonnegative_indices` ([rlinf/hybrid_engines/weight_syncer/patch_syncer.py:37-59]()) casts nonnegative index tensors to the smallest supported integer dtype (e.g., `torch.uint8`, `torch.int32`, `torch.int64`) to reduce payload size.
    *   `as_coo_2d_view` ([rlinf/hybrid_engines/weight_syncer/patch_syncer.py:61-96]()) flattens tensors into a 2D view for COO row/column indexing, supporting scalars, vectors, matrices, and higher-rank tensors that can be flattened without copying.
*   **Device Requirements**: The sender-side `state_dict` passed to `init_sender(...)` and `sync(...)` is expected to be on GPU. Even with `snapshot_device: cpu`, difference comparison and value gathering still occur on GPU.
*   **Initial Synchronization (`init_sync`)**: Patch mode supports an optional one-time initial bootstrap via `patch.init_sync.enabled=true` ([docs/source-en/rst_source/extending/weight_syncer.rst:98-100]()). This sends a full `state_dict` subset (e.g., trainable parameters and persistent buffers) using a bucket-like mechanism during initialization, ensuring the receiver is aligned before incremental patches begin. `patch.init_sync.prefixes` can specify which keys to bootstrap, with `null` indicating the full `state_dict` ([docs/source-en/rst_source/extending/weight_syncer.rst:216-222]()).
*   **Compression**: The `compression_algorithm` parameter allows specifying compression methods like `nvcomp_lz4` for GPU-accelerated lossless compression or `none` for no compression ([rlinf/hybrid_engines/weight_syncer/base.py:113-118]()).
*   **Delta Encoding**: `delta_encoding` can be enabled to optimize COO coordinate storage ([rlinf/hybrid_engines/weight_syncer/base.py:109-111]()).

### Diagram: Weight Syncer Data Flow (Natural Language to Code Entities)
```mermaid
graph TD
    subgraph Sender["Sender (Actor)"]
        ModelState["Model State Dict"] --> SyncerSync{"WeightSyncer.sync()"}
        SyncerSync -- "type: bucket" --> BucketIter["iter_named_tensor_buckets"]
        SyncerSync -- "type: patch" --> SnapshotBuilder["SnapshotPatchBuilder"]
        BucketIter --> BucketPayload["Bucket Payload"]
        SnapshotBuilder --> PatchPayload["WeightPatch / EmptyWeightPatch"]
        BucketPayload --> SendFn["SendFn (e.g., NCCL broadcast)"]
        PatchPayload --> SendFn
    end

    subgraph Receiver["Receiver (Rollout)"]
        RecvFn["RecvFn (e.g., NCCL broadcast)"] --> SyncerApply{"WeightSyncer.apply()"}
        SyncerApply -- "from bucket" --> LoadState["Load state_dict"]
        SyncerApply -- "from patch" --> ApplySparse["Apply sparse updates"]
        LoadState --> UpdatedModel["Updated Model"]
        ApplySparse --> UpdatedModel
    end

    subgraph Code Entities
        BucketIter -.-> bucket_syncer_py_34_111["rlinf/hybrid_engines/weight_syncer/bucket_syncer.py:34-111"]
        SnapshotBuilder -.-> patch_syncer_py_35_163["rlinf/hybrid_engines/weight_syncer/patch_syncer.py:35-163"]
        PatchPayload -.-> patch_syncer_py_100_165["rlinf/hybrid_engines/weight_syncer/patch_syncer.py:100-165"]
        SendFn -.-> base_py_26_27["rlinf/hybrid_engines/weight_syncer/base.py:26-27"]
        RecvFn -.-> base_py_26_27_recv["rlinf/hybrid_engines/weight_syncer/base.py:26-27"]
    end
```
Sources: `[rlinf/hybrid_engines/weight_syncer/bucket_syncer.py:34-172]`, `[rlinf/hybrid_engines/weight_syncer/patch_syncer.py:37-165]`, `[tests/unit_tests/test_weight_syncer.py:40-42]`, `[docs/source-en/rst_source/extending/weight_syncer.rst:98-100]`, `[docs/source-en/rst_source/extending/weight_syncer.rst:216-222]`, `[rlinf/hybrid_engines/weight_syncer/base.py:113-118]`, `[rlinf/hybrid_engines/weight_syncer/base.py:109-111]`

---

## Background Sync Threads and Staleness Thresholds

In asynchronous execution settings, rollout workers may generate rollouts using older policy versions while weight synchronization is in flight.

*   **Polling & Staleness Control**: Asynchronous rollout workers poll for updates, while the algorithm configuration parameter `staleness_threshold` bounds how far rollout workers can drift from the current training iteration ([examples/embodiment/config/maniskill_async_ppo_openvlaoft.yaml:44](), [tests/e2e_tests/embodied/maniskill_async_ppo_openpi.yaml:39]()).
*   **Queue Limits**: Exceeding the staleness threshold pauses rollout generation to ensure policy updates remain stable.

Sources: `[examples/embodiment/config/maniskill_async_ppo_openvlaoft.yaml:44]`, `[tests/e2e_tests/embodied/maniskill_async_ppo_openpi.yaml:39]`

---

## NCCL-Based Weight Transfer and Collective Options

Weight transfer relies on underlying NCCL collective communication primitives wrapped by `CollectiveGroup` and configured via `CollectiveGroupOptions` ([rlinf/hybrid_engines/weight_syncer/base.py:24](), [rlinf/hybrid_engines/weight_syncer/base.py:144-170]()).

The `WeightSyncer._build_comm_options` helper parses top-level configurations to construct group options ([rlinf/hybrid_engines/weight_syncer/base.py:145-170]()):
*   `use_ring_sync`: When set to `true`, forces weight-sync broadcasts to use the ring broadcast path in `CollectiveGroupOptions.use_ring_broadcast` ([rlinf/hybrid_engines/weight_syncer/base.py:160](), [rlinf/hybrid_engines/weight_syncer/base.py:166]()).
*   `nccl_max_ctas` / `nccl_min_ctas`: These parameters are forwarded to `CollectiveGroupOptions.accel_max_ctas` and `accel_min_ctas` respectively ([rlinf/hybrid_engines/weight_syncer/base.py:156-159](), [rlinf/hybrid_engines/weight_syncer/base.py:167-168]()). They control the amount of GPU Streaming Multiprocessor (SM) resources NCCL consumes during weight synchronization, allowing for fine-tuning of performance and resource allocation.

These options are general to both `patch` and `bucket` syncers and are configured at the top level of the `weight_syncer` Hydra config group, not within the `patch` or `bucket` sub-sections ([docs/source-en/rst_source/extending/weight_syncer.rst:155-160]()). They only affect the collective communication parameters, not the format of the bucket or patch payloads.

Sources: `[rlinf/hybrid_engines/weight_syncer/base.py:24-170]`, `[docs/source-en/rst_source/extending/weight_syncer.rst:155-160]`

---

# Page: Training Backends

# Training Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py](rlinf/hybrid_engines/fsdp/fsdp_model_manager.py)
- [rlinf/hybrid_engines/fsdp/utils.py](rlinf/hybrid_engines/fsdp/utils.py)
- [rlinf/models/embodiment/openpi/pi0.py](rlinf/models/embodiment/openpi/pi0.py)
- [tests/unit_tests/test_fsdp.py](tests/unit_tests/test_fsdp.py)

</details>



This page provides a high-level overview of the training backends supported in RLinf—**FSDP** and **Megatron**—along with their integration with high-throughput inference engines. RLinf abstracts distributed training operations behind unified model managers to support diverse model scales and architectures, ranging from embodied Vision-Language-Action (VLA) policies to large-scale agentic reasoning models.

For deep technical details, configuration options, and advanced strategies, refer to the respective child pages:
- [FSDP Backend](#5.1) — Documenting `FSDPModelManager`, FSDP/FSDP2 sharding strategies, mixed precision, CPU offloading, and HuggingFace/VLA integrations [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-71]().
- [Megatron Backend](#5.2) — Explaining `MegatronModelManager`, model parallelism dimensions (TP/PP/EP/CP/DP), weight resharding, checkpoint conversion, and FUSCO MoE optimizations.
- [Inference Engine Integration](#5.3) — Documenting integration with SGLang, vLLM, and HuggingFace for high-throughput rollout generation.

---

## Backend Architecture Overview

RLinf abstracts distributed training operations behind unified model manager classes that wrap PyTorch models with distributed execution capabilities. The choice of backend dictates how parameters are sharded across accelerators and how gradients are synchronized during backward passes.

Diagram: FSDP and Megatron Model Manager Architecture
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Manager["ModelManagers"]
    end
    subgraph "CodeEntitySpace"
        FSDPMgr["FSDPModelManager"]
        MegatronMgr["MegatronModelManager"]
        FSDPStrat["FSDPStrategyBase"]
        FSDPv["create_device_mesh"]
    end
    Manager --> FSDPMgr
    Manager --> MegatronMgr
    FSDPMgr --> FSDPStrat
    FSDPMgr --> FSDPv
```
Sources: [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-71](), [rlinf/hybrid_engines/fsdp/utils.py:67-97]()

---

## FSDP Backend Overview

The FSDP backend leverages PyTorch's Fully Sharded Data Parallel (`FSDP` and `FSDP2`) infrastructure to shard model parameters, gradients, and optimizer states across data-parallel ranks. It natively supports HuggingFace transformer models and Vision-Language-Action (`VLA`) architectures, making it the primary choice for embodied AI tasks and rapid prototyping. The `FSDPModelManager` handles the initialization and management of FSDP-wrapped models, including automatic mixed precision (AMP) context creation and device mesh setup [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-116](), [rlinf/hybrid_engines/fsdp/utils.py:67-97](). 

For comprehensive documentation on `FSDPModelManager`, sharding strategies, mixed precision policies, CPU offloading, and distributed checkpointing (DCP), see [FSDP Backend](#5.1).

Sources: [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-116](), [rlinf/hybrid_engines/fsdp/utils.py:67-97]()

---

## Megatron Backend Overview

The Megatron backend integrates Megatron-Core to provide advanced multidimensional parallelism—including Tensor Parallelism (`TP`), Pipeline Parallelism (`PP`), Expert Parallelism (`EP`), Context Parallelism (`CP`), and Data Parallelism (`DP`). It is designed for massive agentic reasoning tasks and large language models requiring specialized MoE routing and weight resharding. The `MegatronModelManager` initializes Megatron's distributed environment and builds the transformer configuration. 

For detailed coverage of `MegatronModelManager`, parallelism dimensions, checkpoint conversion utilities, and FUSCO MoE optimizations, see [Megatron Backend](#5.2).

Sources: [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-71]()

---

## Inference Engine Integration Overview

To generate trajectories and rollouts efficiently, training actors synchronize their weights with high-throughput inference engines such as SGLang, vLLM, or native HuggingFace implementations. This integration is crucial for tasks like agentic reasoning, where efficient rollout generation directly impacts training throughput. Workers like `FSDPInference` manage weight synchronization and inference execution by receiving needed shards from actor ranks [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-71]().

Diagram: Inference Engine and Rollout Integration
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Rollout["RolloutAndInference"]
    end
    subgraph "CodeEntitySpace"
        FSDPInf["FSDPInference"]
        Actor["FSDPActorWorker"]
        SGLang["SGLangEngine"]
        vLLM["vLLMEngine"]
    end
    Rollout --> FSDPInf
    Rollout --> Actor
    FSDPInf --> SGLang
    FSDPInf --> vLLM
```
Sources: [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-71]()

For complete details on SGLang (in-process and server modes), vLLM, HTTP routers, and weight reloading protocols, see [Inference Engine Integration](#5.3).

Sources: [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-71]()

---

# Page: FSDP Backend

# FSDP Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/guides/resume.rst](docs/source-en/rst_source/guides/resume.rst)
- [docs/source-zh/rst_source/guides/resume.rst](docs/source-zh/rst_source/guides/resume.rst)
- [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py](rlinf/hybrid_engines/fsdp/fsdp_model_manager.py)
- [rlinf/hybrid_engines/fsdp/optim.py](rlinf/hybrid_engines/fsdp/optim.py)
- [rlinf/hybrid_engines/fsdp/strategy/base.py](rlinf/hybrid_engines/fsdp/strategy/base.py)
- [rlinf/hybrid_engines/fsdp/strategy/checkpoint.py](rlinf/hybrid_engines/fsdp/strategy/checkpoint.py)
- [rlinf/hybrid_engines/fsdp/strategy/fsdp.py](rlinf/hybrid_engines/fsdp/strategy/fsdp.py)
- [rlinf/hybrid_engines/fsdp/utils.py](rlinf/hybrid_engines/fsdp/utils.py)
- [rlinf/models/embodiment/openpi/pi0.py](rlinf/models/embodiment/openpi/pi0.py)
- [rlinf/utils/utils.py](rlinf/utils/utils.py)
- [tests/unit_tests/test_fsdp.py](tests/unit_tests/test_fsdp.py)

</details>



The purpose of this page is to detail the FSDP training backend infrastructure in RLinf. The scope covers the `FSDPModelManager` architecture, device mesh initialization (`create_device_mesh`), FSDP and FSDP2 strategy patterns, gradient reduction groups, mixed precision policies, custom optimizers like `FP32MasterAdamW`, CPU offloading, distributed checkpointing (`Checkpoint` and DCP), and HuggingFace model integrations. For production-scale training with advanced parallelism (TP/PP/EP), refer to **5.2 Megatron Backend**.

Sources: `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-121]()`, `[rlinf/hybrid_engines/fsdp/strategy/base.py:60-110]()`

---

## Architecture Overview

The FSDP backend follows a layered strategy pattern where `FSDPModelManager` acts as the coordinator for distributed model states, leveraging pluggable backend strategies (`FSDPStrategy` and `FSDP2Strategy`) instantiated through factory methods.

Title: "FSDP Backend Architecture Mapping"
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        EmbodiedActor["Embodied Actor Worker"]
        ModelManager["Model Manager"]
        StrategyPattern["Strategy Backend Selection"]
        MeshTopology["Device Mesh Topology"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        EmbodiedFSDPActor["rlinf.workers.actor.fsdp_actor_worker.FSDPActor"]
        FSDPModelManager["rlinf.hybrid_engines.fsdp.fsdp_model_manager.FSDPModelManager"]
        FSDPStrategyBase["rlinf.hybrid_engines.fsdp.strategy.base.FSDPStrategyBase"]
        FSDPStrategy["rlinf.hybrid_engines.fsdp.strategy.fsdp.FSDPStrategy"]
        FSDP2Strategy["rlinf.hybrid_engines.fsdp.strategy.fsdp2.FSDP2Strategy"]
        CreateDeviceMesh["rlinf.hybrid_engines.fsdp.utils.create_device_mesh"]
        GradReductionGroup["rlinf.hybrid_engines.fsdp.utils.gradient_reduction_group"]
    end

    EmbodiedActor --> EmbodiedFSDPActor
    ModelManager --> FSDPModelManager
    StrategyPattern --> FSDPStrategyBase
    FSDPStrategyBase --> FSDPStrategy
    FSDPStrategyBase --> FSDP2Strategy
    MeshTopology --> CreateDeviceMesh
    MeshTopology --> GradReductionGroup
```
Sources: `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-121]()`, `[rlinf/hybrid_engines/fsdp/strategy/base.py:60-110]()`, `[rlinf/hybrid_engines/fsdp/utils.py:67-114]()`

---

## FSDPModelManager and Device Mesh Initialization

The `FSDPModelManager` class orchestrates model initialization, optimizer setup, device mesh creation, and automatic mixed precision (AMP) context management `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-115]()`.

### Core Responsibilities
- **Device Mesh & Timeout Management**: Calls `create_device_mesh()` to partition data parallel processes over a 1D mesh named `fsdp` `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:110-110]`, `[rlinf/hybrid_engines/fsdp/utils.py:67-97]()`. If no default process group exists, it initializes one with `Cluster.get_collective_timeout()` to prevent default watchdog timeouts from prematurely aborting long-running RL jobs `[rlinf/hybrid_engines/fsdp/utils.py:85-94]()`.
- **Strategy Resolution**: Instantiates the correct execution backend strategy via `FSDPStrategyBase.create()` based on `cfg.fsdp_config.strategy` `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:113-115]()`.
- **AMP Configuration**: Configures automatic mixed precision casting through `_create_amp_context()` using `torch.amp.autocast` `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:116-116]`, `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:129-158]()`.
- **Gradient Reduction Group**: Establishes `gradient_reduction_group()` to ensure norm computations correctly span only the sharding dimension `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:111-111]`, `[rlinf/hybrid_engines/fsdp/utils.py:100-114]()`.

| Component / Function | Code Entity | Purpose |
|----------------------|-------------|---------|
| Device Mesh Builder | `create_device_mesh()` | Initializes 1D device mesh with custom process group timeout over `world_size` ranks `[rlinf/hybrid_engines/fsdp/utils.py:67-97]()` |
| Reduction Group | `gradient_reduction_group()` | Returns the process group behind the `fsdp` mesh dimension for correct gradient norm reduction `[rlinf/hybrid_engines/fsdp/utils.py:100-114]()` |
| AMP Context | `_create_amp_context()` | Sets up `torch.amp.autocast` context manager for accelerated operator execution `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:129-158]()` |
| Model Provider | `model_provider_func()` | Loads HuggingFace models (`AutoModelForCausalLM`, `AutoModelForVision2Seq`) with FlashAttention-2, GPTQ, or 8-bit quantization `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:160-185]()` |

Sources: `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-158]()`, `[rlinf/hybrid_engines/fsdp/utils.py:67-114]()`

---

## Strategy Pattern: FSDP v1 vs FSDP v2

The backend uses a strategy pattern to support both classic PyTorch FSDP (`torch.distributed.fsdp.FullyShardedDataParallel`) and PyTorch FSDP2 (`fully_shard` API). Strategy selection is handled dynamically by `FSDPStrategyBase.create()` `[rlinf/hybrid_engines/fsdp/strategy/base.py:60-110]()`.

### Strategy Selection Logic
- **`fsdp`**: Maps to `FSDPStrategy`, utilizing `torch.distributed.fsdp.FSDP` module wrapping, backward prefetch configurations, and custom flat parameter view rebinding `[rlinf/hybrid_engines/fsdp/strategy/base.py:87-96]`, `[rlinf/hybrid_engines/fsdp/strategy/fsdp.py:46-188]()`.
- **`fsdp2`**: Maps to `FSDP2Strategy`, utilizing the PyTorch 2.x `fully_shard` API and native `DTensor` operations `[rlinf/hybrid_engines/fsdp/strategy/base.py:97-105]()`.

Title: "FSDP Strategy Sharding and Execution Mapping"
```mermaid
graph TB
    subgraph NaturalLanguageSpace2["Natural Language Space"]
        StrategyConfig["FSDP Strategy Config Selection"]
        ExecutionBinding["Distributed Execution Binding"]
    end

    subgraph CodeEntitySpace2["Code Entity Space"]
        BaseCreate["rlinf.hybrid_engines.fsdp.strategy.base.FSDPStrategyBase.create"]
        FSDPImpl["rlinf.hybrid_engines.fsdp.strategy.fsdp.FSDPStrategy"]
        FSDP2Impl["rlinf.hybrid_engines.fsdp.strategy.fsdp2.FSDP2Strategy"]
        ClassicFSDP["torch.distributed.fsdp.FullyShardedDataParallel"]
        FullyShardAPI["torch.distributed.fsdp.fully_shard"]
    end

    StrategyConfig --> BaseCreate
    ExecutionBinding --> FSDPImpl
    ExecutionBinding --> FSDP2Impl
    BaseCreate -->|cfg.fsdp_config.strategy: fsdp| FSDPImpl
    BaseCreate -->|cfg.fsdp_config.strategy: fsdp2| FSDP2Impl
    FSDPImpl --> ClassicFSDP
    FSDP2Impl --> FullyShardAPI
```
Sources: `[rlinf/hybrid_engines/fsdp/strategy/base.py:60-110]`, `[rlinf/hybrid_engines/fsdp/strategy/fsdp.py:137-188]()`

### Model Wrapping and Sharding Policies
Model wrapping relies on auto-wrap policies resolved by `get_fsdp_wrap_policy()`. It inspects transformer layer classes via `_no_split_modules` on language or vision submodules, or honors explicit YAML overrides (`transformer_layer_cls_to_wrap`, `module_classes_to_wrap`) `[rlinf/hybrid_engines/fsdp/utils.py:151-210]()`. Additionally, `_collect_ignored_params_for_fsdp2()` supports ignoring specific submodules (such as frozen CLIP vision towers) so their parameters remain unsharded and replicated on every rank `[rlinf/hybrid_engines/fsdp/utils.py:178-185]()`.

Sources: `[rlinf/hybrid_engines/fsdp/strategy/base.py:60-110]`, `[rlinf/hybrid_engines/fsdp/strategy/fsdp.py:137-188]`, `[rlinf/hybrid_engines/fsdp/utils.py:151-210]()`

---

## Mixed Precision, Optimization, and CPU Offloading

### Mixed Precision & Custom Optimizer (`FP32MasterAdamW`)
Precision policies are configured via `fsdp_config.mixed_precision` parameters:
- `param_dtype`: Dtype for sharded model parameters (e.g., `bfloat16` or `float16`) `[rlinf/hybrid_engines/fsdp/strategy/fsdp.py:146-150]()`.
- `reduce_dtype`: Dtype for gradient reduction across ranks `[rlinf/hybrid_engines/fsdp/strategy/fsdp.py:148-150]()`.
- `buffer_dtype`: Dtype for persistent buffers `[rlinf/hybrid_engines/fsdp/strategy/fsdp.py:148-150]()`.

When `optim.use_fp32_master_params` is enabled, the backend deploys `FP32MasterAdamW` (`[rlinf/hybrid_engines/fsdp/optim.py:24-132]()`). This optimizer maintains model parameters in their original low-precision dtype during forward/backward passes while accumulating optimizer states (`exp_avg`, `exp_avg_sq`) and applying updates in full `float32` via an FP32 master weight copy.

### CPU Offloading
To accommodate large models exceeding physical GPU memory limits, CPU offloading can be enabled:
- **Parameter and Gradient Offload**: Managed via `CPUOffload` policies in FSDP strategies (`CPUOffload(offload_params=...)`) `[rlinf/hybrid_engines/fsdp/strategy/fsdp.py:180-180]()`.
- **Optimizer State Offload**: Handled in actor workers where optimizer states and parameters are offloaded to host memory when not actively participating in the training backward pass `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:121-122]()`.

Sources: `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:121-122]`, `[rlinf/hybrid_engines/fsdp/strategy/fsdp.py:146-186]`, `[rlinf/hybrid_engines/fsdp/optim.py:24-132]()`

---

## Distributed Checkpointing (DCP) and Inference Synchronization

The FSDP backend implements distributed checkpointing through the `Checkpoint` class (inheriting from `Stateful`) located in `[rlinf/hybrid_engines/fsdp/strategy/checkpoint.py:24-45]()`. It manages saving and loading state dicts across cluster ranks using either distributed checkpointing (`dcp`) or per-rank `local_shard` files.

- **Checkpoint Formats**:
  - `dcp`: Uses `torch.distributed.checkpoint` state dict APIs to persist sharded parameters, optimizer states, learning rate schedulers, and synchronized RNG states (`.distcp` files) `[rlinf/hybrid_engines/fsdp/strategy/checkpoint.py:82-128]()`.
  - `local_shard`: Saves separate per-rank checkpoint files (`checkpoint_rank_0.pt`, etc.) utilized by algorithms like SAC, DAgger, and IQL when `use_orig_params` is active `[docs/source-en/rst_source/guides/resume.rst:95-106]()`. Each file contains that rank's model shards, optimizer state, scheduler state, and RNG state. FSDP2 restores the saved local tensors into the current model's distributed parameters. When resuming from this format, it is crucial to maintain the same model, FSDP version, world size, sharding configuration, and rank-to-shard mapping `[docs/source-en/rst_source/guides/resume.rst:107-112]()`.

Sources: `[rlinf/hybrid_engines/fsdp/strategy/checkpoint.py:24-195]`, `[docs/source-en/rst_source/guides/resume.rst:71-114]`, `[docs/source-zh/rst_source/guides/resume.rst:60-92]()`

---

## Model Lifecycle and HuggingFace Integration

### Model Lifecycle Flow
Title: "FSDP Model Manager Lifecycle"
```mermaid
sequenceDiagram
    participant FSDPModelManager as "rlinf.hybrid_engines.fsdp.fsdp_model_manager.FSDPModelManager"
    participant FSDPStrategyBase as "rlinf.hybrid_engines.fsdp.strategy.base.FSDPStrategyBase"
    participant AutoModel as "transformers.AutoModelForCausalLM"
    
    FSDPModelManager->>FSDPModelManager: "__init__(cfg, world_size, rank)"
    FSDPModelManager->>FSDPModelManager: "create_device_mesh(world_size)"
    FSDPModelManager->>FSDPStrategyBase: "FSDPStrategyBase.create(cfg, world_size, dp_group)"
    FSDPModelManager->>AutoModel: "model_provider_func()"
    AutoModel-->>FSDPModelManager: "Unwrapped nn.Module"
    FSDPModelManager->>FSDPStrategyBase: "wrap_model(model, device_mesh)"
    Note over FSDPStrategyBase: "Applies Sharding, MixedPrecision, & WrapPolicy"
    FSDPStrategyBase-->>FSDPModelManager: "FSDP / FSDPModule Wrapped Model"
```
Sources: `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:73-115]`, `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:160-185]`, `[rlinf/hybrid_engines/fsdp/strategy/base.py:60-110]()`

### HuggingFace Integration Features
- **Dynamic Model Loading**: Automatically detects transformer vs. vision-language architectures, selecting between `AutoModelForCausalLM` and `AutoModelForVision2Seq` `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:26-36]()`.
- **Quantization Support**: Seamlessly loads quantized checkpoints when `gptq_model` or `load_in_8bit` flags are configured `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:168-170]()`.
- **Tokenizer Integration**: Initializes text and multi-modal tokenizers via `hf_tokenizer()` for embodied and reasoning tasks `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:52-52]`, `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:107-108]()`.

Sources: `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:26-56]`, `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:107-108]`, `[rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:160-185]()`

---

# Page: Megatron Backend

# Megatron Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/agent-e2e-tests.yml](.github/workflows/agent-e2e-tests.yml)
- [.github/workflows/ci-tests.yml](.github/workflows/ci-tests.yml)
- [docs/source-en/rst_source/extending/mbridge.rst](docs/source-en/rst_source/extending/mbridge.rst)
- [docs/source-zh/rst_source/extending/mbridge.rst](docs/source-zh/rst_source/extending/mbridge.rst)
- [examples/reward/preprocess_reward_dataset.py](examples/reward/preprocess_reward_dataset.py)
- [examples/sft/run_vlm_sft.sh](examples/sft/run_vlm_sft.sh)
- [pyproject.toml](pyproject.toml)
- [requirements/agentic/sglang_0.5.4_cu12.txt](requirements/agentic/sglang_0.5.4_cu12.txt)
- [rlinf/data/datasets/vlm/collate_fn.py](rlinf/data/datasets/vlm/collate_fn.py)
- [rlinf/hybrid_engines/megatron/megatron_model_manager.py](rlinf/hybrid_engines/megatron/megatron_model_manager.py)
- [rlinf/hybrid_engines/megatron/utils.py](rlinf/hybrid_engines/megatron/utils.py)
- [rlinf/utils/initialize.py](rlinf/utils/initialize.py)
- [rlinf/workers/reward/reward_worker.py](rlinf/workers/reward/reward_worker.py)
- [tests/e2e_tests/sft/robo2vlm_sft_train.yaml](tests/e2e_tests/sft/robo2vlm_sft_train.yaml)
- [tests/unit_tests/test_data.py](tests/unit_tests/test_data.py)

</details>



This leaf page provides technical documentation for the Megatron training backend in RLinf (`rlinf/hybrid_engines/megatron/` and associated modules). It details architecture initialization via `MegatronModelManager`, distributed parallelism dimensions, weight resharding, checkpoint conversion (including Megatron-Bridge), packed sequence management, and FUSCO Mixture-of-Experts (MoE) optimizations.

---

## 1. MegatronModelManager and Initialization

`MegatronModelManager` acts as the primary orchestrator for configuring and initializing Megatron-Core runtimes [rlinf/hybrid_engines/megatron/megatron_model_manager.py:195-202](). 

### Core Initialization Steps
1. **Tokenizer Construction**: Loads the HuggingFace tokenizer via `hf_tokenizer` [rlinf/hybrid_engines/megatron/megatron_model_manager.py:30-31]().
2. **Global Argument Setup**: Executes `initialize_megatron(cfg)` [rlinf/hybrid_engines/megatron/megatron_model_manager.py:158-188](), which parses and configures global Megatron arguments via `set_megatron_args(cfg)` [rlinf/utils/initialize.py:127-155]().
3. **Transformer Config Building**: Constructs transformer configuration objects via `build_transformer_config` [rlinf/hybrid_engines/megatron/megatron_model_manager.py:29-30]().
4. **Layer Specification Resolution**: Resolves layer specs (such as `te_gpt`, `local_gpt`, or `decoder_gpt`) using `get_specs` depending on configuration flags and Transformer Engine availability [rlinf/hybrid_engines/megatron/megatron_model_manager.py:116-134]().
5. **Non-Strict Checkpoint Loading**: Provides `patch_load_checkpoint_to_be_non_strict` to allow flexible state dictionary loading during resume operations [rlinf/hybrid_engines/megatron/megatron_model_manager.py:180-193]().

### Megatron-Bridge Support
RLinf integrates **Megatron-Bridge** (`actor.megatron.mbridge: True`) to instantiate Megatron-LM models directly from HuggingFace-format checkpoints [docs/source-en/rst_source/extending/mbridge.rst:1-114](). When enabled, MBridge reads the model path from `actor.megatron.ckpt_convertor.hf_model_path` (for reasoning tasks) or `actor.model.model_path` (for SFT tasks) [docs/source-en/rst_source/extending/mbridge.rst:98-173]().

### Sequence Parallelism Support
For tensor-parallel and sequence-parallel configurations, `LinearForLastLayer` wraps output linear projections to gather sequence-parallel shards before logits are calculated [rlinf/hybrid_engines/megatron/megatron_model_manager.py:138-178]().

### Diagram: Initialization and MBridge Integration

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ModelManager Initialization"]
        B["Argument Parsing"]
        C["Model Loader"]
    end

    subgraph "CodeEntitySpace"
        A --- MMM["MegatronModelManager"]
        B --- IM["initialize_megatron"]
        C --- MB["AutoBridge"]

        MMM -- "calls" --> IM
        MMM -- "uses" --> MB
    end
```
Sources: [rlinf/hybrid_engines/megatron/megatron_model_manager.py:116-202](), [rlinf/utils/initialize.py:127-155](), [docs/source-en/rst_source/extending/mbridge.rst:1-173]()

---

## 2. Parallelism Dimensions and Packed Sequences

The Megatron backend distributes training workloads across five core parallelism axes defined in `ModelParallelConfig`:
- **Tensor Parallelism (TP)**: Splits individual weight tensors across columns and rows.
- **Pipeline Parallelism (PP)**: Partitions sequential transformer blocks across pipeline stages, managing virtual pipeline stages.
- **Expert Parallelism (EP)**: Distributes MoE FFN expert weights across expert ranks.
- **Context Parallelism (CP)**: Splits sequence length across context-parallel ranks for long sequences.
- **Data Parallelism (DP)**: Replicates model weights across data-parallel groups.

### Packed Sequence Processing
To handle variable-length sequences efficiently, the backend preprocesses packed tokens using `preprocess_packed_seqs` [rlinf/hybrid_engines/megatron/utils.py:27-102]() and reconstructs them post-computation via `postprocess_packed_seqs` [rlinf/hybrid_engines/megatron/utils.py:105-171](). Context parallelism divides sequences into chunks to balance causal attention workloads [rlinf/hybrid_engines/megatron/utils.py:27-37]().

Sources: [rlinf/hybrid_engines/megatron/megatron_model_manager.py:48-52](), [rlinf/hybrid_engines/megatron/utils.py:27-171]()

---

## 3. Weight Resharding and Checkpoint Conversion

Because training topologies frequently differ from rollout engine topologies (e.g., actor TP=4 vs. rollout TP=1), RLinf performs dynamic weight resharding via `MegatronCoreWeightReshard` [rlinf/utils/resharding/mcore_weight_reshard.py:49-49]() and `ReshardConfig` [rlinf/utils/resharding/reshard_config.py:28-29](). Checkpoint format conversions rely on `BaseConvertor` and `TransformFunc` [rlinf/utils/convertor/utils.py:31-128]().

### Resharding Mechanisms
- **Bucket Management**: Divides model parameters into capacity-limited buckets via `divide_model_to_bucket` [rlinf/utils/resharding/mcore_weight_reshard.py:67-112]().
- **TP Gather Functions**: Gathers tensor-parallel parameters across process groups using model-specific functions (`get_tp_gather_fn`, `get_tpe_gather_fn`) [rlinf/utils/resharding/utils.py:23-54]() and tags them with narrow specs via `_gather_tp_param` and `_gather_fused_fc1` [rlinf/utils/resharding/utils.py:103-122]().
- **Pipeline Parallel Merging**: Merges parameter dictionaries across pipeline-parallel stages via `pp_merge_params`, applying `layer_offset` transformations to decoder layers [rlinf/utils/resharding/utils.py:138-170]().

### Diagram: Resharding Infrastructure to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Resharding Controller"]
        B["Configuration Manager"]
        C["Gather Operations"]
        D["Pipeline Merging"]
    end

    subgraph "CodeEntitySpace"
        A --- MCWR["MegatronCoreWeightReshard"]
        B --- RC["ReshardConfig"]
        C --- GTPF["get_tp_gather_fn"]
        C --- GTPEF["get_tpe_gather_fn"]
        D --- PPM["pp_merge_params"]

        RC --> MCWR
        MCWR -- "invokes" --> GTPF
        MCWR -- "invokes" --> GTPEF
        MCWR -- "invokes" --> PPM
    end
```
Sources: [rlinf/utils/resharding/mcore_weight_reshard.py:49-112](), [rlinf/utils/resharding/reshard_config.py:28-123](), [rlinf/utils/resharding/utils.py:23-170]()

---

## 4. FUSCO MoE Optimization

For Mixture-of-Experts models, RLinf integrates **FUSCO** (Fast Unified Sparse Communication) via `FUSCOLibrary` to accelerate all-to-all token dispatching [rlinf/hybrid_engines/megatron/megatron_model_manager.py:101-114]().

### Implementation Details
- **Dynamic Loading**: Dynamically loads `libfusco.so` and checks for `idxtools` availability [rlinf/hybrid_engines/megatron/megatron_model_manager.py:101-114]().
- **Autograd Integration**: Exposes custom C++ communication primitives as PyTorch autograd functions for expert routing and combination phases.

Sources: [rlinf/hybrid_engines/megatron/megatron_model_manager.py:101-114]()

---

# Page: Inference Engine Integration

# Inference Engine Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/embodied-e2e-tests.yml](.github/workflows/embodied-e2e-tests.yml)
- [docs/source-en/rst_source/examples/agentic/searchr1/glm4.7_flash.rst](docs/source-en/rst_source/examples/agentic/searchr1/glm4.7_flash.rst)
- [docs/source-en/rst_source/guides/apxinf.rst](docs/source-en/rst_source/guides/apxinf.rst)
- [docs/source-en/rst_source/guides/rollout-engines/index.rst](docs/source-en/rst_source/guides/rollout-engines/index.rst)
- [docs/source-en/rst_source/guides/sglang_server.rst](docs/source-en/rst_source/guides/sglang_server.rst)
- [docs/source-zh/rst_source/examples/agentic/searchr1/glm4.7_flash.rst](docs/source-zh/rst_source/examples/agentic/searchr1/glm4.7_flash.rst)
- [docs/source-zh/rst_source/guides/apxinf.rst](docs/source-zh/rst_source/guides/apxinf.rst)
- [docs/source-zh/rst_source/guides/rollout-engines/index.rst](docs/source-zh/rst_source/guides/rollout-engines/index.rst)
- [docs/source-zh/rst_source/guides/sglang_server.rst](docs/source-zh/rst_source/guides/sglang_server.rst)
- [examples/agent/rstar2/main_rstar2.py](examples/agent/rstar2/main_rstar2.py)
- [examples/agent/searchr1/config/train_glm4.7_flash_2node_server.yaml](examples/agent/searchr1/config/train_glm4.7_flash_2node_server.yaml)
- [examples/agent/searchr1/eval.py](examples/agent/searchr1/eval.py)
- [examples/agent/wideseek_r1/eval.py](examples/agent/wideseek_r1/eval.py)
- [examples/agent/wideseek_r1/train.py](examples/agent/wideseek_r1/train.py)
- [requirements/install.sh](requirements/install.sh)
- [rlinf/models/embodiment/openpi/apxinf_adapter.py](rlinf/models/embodiment/openpi/apxinf_adapter.py)
- [rlinf/workers/rollout/hf/huggingface_worker.py](rlinf/workers/rollout/hf/huggingface_worker.py)
- [tests/unit_tests/test_utils.py](tests/unit_tests/test_utils.py)

</details>



## Purpose and Scope

During reinforcement learning training and evaluation, policies must generate rollout trajectories by sampling actions or generating text responses. RLinf abstracts high-performance inference engines into specialized `Worker` classes that handle initialization, weight loading, and generation requests.

- **SGLang**: Optimized for low-latency and complex text sampling. RLinf supports SGLang via `SGLangWorker` [rlinf/workers/rollout/sglang/sglang_worker.py:48-55]() and a customized `Scheduler` [rlinf/hybrid_engines/sglang/common/sgl_scheduler.py:74-78](). It also supports standalone server and router modes via `launch_sglang_router_and_server` [rlinf/workers/rollout/sglang/__init__.py:77-80]().
- **vLLM**: High-throughput engine featuring PagedAttention and V1 execution. RLinf supports vLLM integration for reasoning and agentic tasks via `VLLMWorker` [rlinf/workers/rollout/vllm/vllm_worker.py:45-46]().
- **HuggingFace & ApxInf**: Standard rollout workers and specialized low-level model adapters (such as `_RLInfOpenPITransforms` and related helpers in `apxinf_adapter.py`) used primarily in embodied AI, supporting models like OpenVLA-OFT, pi0, and pi0.5 [rlinf/models/embodiment/openpi/apxinf_adapter.py:15-22](), [evaluations/eval_embodied_agent.py:45-90]().

Sources: [rlinf/workers/rollout/sglang/sglang_worker.py:48-55](), [rlinf/workers/rollout/vllm/vllm_worker.py:45-46](), [rlinf/hybrid_engines/sglang/common/sgl_scheduler.py:74-78](), [rlinf/models/embodiment/openpi/apxinf_adapter.py:15-22](), [evaluations/eval_embodied_agent.py:45-90]()

---

## 1. Architecture and Rank Mappers

The inference engine integration relies on explicit mappings between training ranks (Actors) and inference ranks (Rollouts). This is managed by `RankMapper` and specialized rank-mapping subclasses (`CollocateRankMapper` and `DisaggRankMapper`) depending on the `RolloutSyncMode` [rlinf/workers/rollout/utils.py:91-134]().

### Diagram: Rollout Backend and Rank Mapping Bridge
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    direction TB
    NL_Backend["Rollout Backend Config (sglang, vllm, apxinf, huggingface)"]
    NL_SyncMode["Rollout Sync Mode (COLLOCATED, DISAGGREGATED)"]
    end

    subgraph "CodeEntitySpace"
    direction TB
    NL_Backend -->|"sglang"| SGLWorker["rlinf.workers.rollout.sglang.sglang_worker.SGLangWorker"]
    NL_Backend -->|"vllm"| VLLMWorker["rlinf.workers.rollout.vllm.vllm_worker.VLLMWorker"]
    NL_Backend -->|"apxinf"| ApxWorker["rlinf.workers.rollout.apxinf.ApxInfRolloutWorker"]
    NL_Backend -->|"huggingface"| HFWorker["rlinf.workers.rollout.hf.huggingface_worker.MultiStepRolloutWorker"]
    
    NL_SyncMode -->|"COLLOCATED"| ColMapper["rlinf.workers.rollout.utils.CollocateRankMapper"]
    NL_SyncMode -->|"DISAGGREGATED"| DisMapper["rlinf.workers.rollout.utils.DisaggRankMapper"]
    
    ColMapper --> MapperBase["rlinf.workers.rollout.utils.RankMapper"]
    DisMapper --> MapperBase
    end
```
Sources: [rlinf/workers/rollout/sglang/sglang_worker.py:48-67](), [rlinf/hybrid_engines/sglang/common/sgl_scheduler.py:74-78](), [rlinf/workers/rollout/utils.py:91-134](), [evaluations/eval_embodied_agent.py:45-90]()

---

## 2. SGLang Integration: In-Process Mode, Servers, and Routers

RLinf integrates with SGLang in-process where the SGLang engine runs inside the Ray rollout worker process, managed by `SGLangWorker`. RLinf extends SGLang's internal task management scheduler to support weight reloading and memory occupation management.

- **In-Process Worker**: `SGLangWorker` initializes tokenizer, sampling parameters, and manages backend states [rlinf/workers/rollout/sglang/sglang_worker.py:53-115]().
- **Custom Scheduler**: `rlinf.hybrid_engines.sglang.common.sgl_scheduler.Scheduler` overrides SGLang's base scheduler (`_Scheduler`) to inject task methods such as `SyncHFWeightInput` and custom memory offloading hooks [rlinf/hybrid_engines/sglang/common/sgl_scheduler.py:74-105]().
- **SGLang Server and Router**: RLinf provides utilities to launch SGLang servers and a router as separate Ray actors. The `launch_sglang_router_and_server` function [rlinf/workers/rollout/sglang/__init__.py:77-80]() handles the orchestration. This allows for a unified OpenAI-compatible HTTP endpoint for `/generate` and `/v1/chat/completions` requests. Configuration for this setup involves `cluster.component_placement` to define where the engines run, and a parameter block (e.g., `router_server_args`) containing `ServerArgs` and `RouterArgs` fields [docs/source-zh/rst_source/guides/sglang_server.rst:11-48](). The `server_type` field within the configuration determines whether the SGLang server subprocess dispatches to `sglang.srt.entrypoints.http_server.launch_server` for language models or `sglang.multimodal_gen.runtime.launch_server.dispatch_launch` for embodied models (VLA/diffusion) [docs/source-zh/rst_source/guides/sglang_server.rst:115-121]().

| Feature | Implementation Code Entity |
| :--- | :--- |
| **Worker Wrapper** | `rlinf.workers.rollout.sglang.sglang_worker.SGLangWorker` [rlinf/workers/rollout/sglang/sglang_worker.py:53]() |
| **Custom Scheduler** | `rlinf.hybrid_engines.sglang.common.sgl_scheduler.Scheduler` [rlinf/hybrid_engines/sglang/common/sgl_scheduler.py:74]() |
| **Server & Router Launcher** | `rlinf.workers.rollout.sglang.launcher.launch_sglang_router_and_server` [rlinf/workers/rollout/sglang/__init__.py:77]() |
| **SGLang Version Check** | `rlinf.workers.rollout.sglang.__init__.py` performs a version check to ensure compatibility with supported SGLang versions (e.g., `>=0.4.4` and `<=0.5.19`) [rlinf/workers/rollout/sglang/__init__.py:35-42]().

Sources: [rlinf/workers/rollout/sglang/sglang_worker.py:48-185](), [rlinf/hybrid_engines/sglang/common/sgl_scheduler.py:74-114](), [rlinf/workers/rollout/sglang/__init__.py:35-92](), [docs/source-zh/rst_source/guides/sglang_server.rst:11-149]()

---

## 3. vLLM Integration Architecture

The `VLLMWorker` integrates the vLLM V1 engine into the RLinf distributed training framework [rlinf/workers/rollout/vllm/vllm_worker.py:45-46]().

- **Environment Setup**: Configures `VLLM_USE_V1`, attention backends, and multi-processing spawn method in `_prepare_vllm_environment` [rlinf/workers/rollout/vllm/vllm_worker.py:90-102]().
- **Async Execution**: Tracks running generate tasks in an asyncio dictionary (`_running_generate_tasks`) to correctly handle task abortions at the asyncio level [rlinf/workers/rollout/vllm/vllm_worker.py:74]().
- **Sampling Parameters**: Automatically builds vLLM `SamplingParams` objects from algorithm Hydra configuration via `_get_sampling_params_from_config` [rlinf/workers/rollout/vllm/vllm_worker.py:131-151]().

Sources: [rlinf/workers/rollout/vllm/vllm_worker.py:45-174]()

---

## 4. HuggingFace and ApxInf Rollout for Embodied AI

For embodied tasks, RLinf supports HuggingFace-based multi-step rollout workers as well as high-performance bare-model rollout backends like `ApxInf` [evaluations/eval_embodied_agent.py:45-90]().

- **Rollout Worker Classes**: `MultiStepRolloutWorker`, `RTCMultiStepRolloutWorker`, and `ApxInfRolloutWorker` coordinate with environment workers to execute trajectories [evaluations/eval_embodied_agent.py:52-88]().
- **ApxInf Backend**: The ApxInf integration is currently evaluation-only. It leverages `APXinf-robo` to wrap the L1 interface of `ApxInf`. This requires installing `apxinf_robo` and its `apxinf_py` CUDA binding. The `APXINF_PI05_MODEL_DIR` environment variable must point to a checkpoint directory containing `config.json`, `model.safetensors`, `tokenizer.model`, and `norm_stats.json` [docs/source-en/rst_source/evaluations/guides/libero.rst:126-132](). The `apxinf_robo.load_bare_model` function is used to load the model, selecting tuned GEMM tactics for numerical parity with ApxInf's policy path [docs/source-en/rst_source/evaluations/guides/libero.rst:143-146]().
- **OpenPI / ApxInf Adapters**: `_RLInfOpenPITransforms` manages input/output data transforms (such as image resizing, tokenization, and normalization statistics loading) for models like `pi0` and `pi0.5` without duplicating heavyweight PyTorch training weights [rlinf/models/embodiment/openpi/apxinf_adapter.py:15-164](). This adapter ensures that RLinf's native OpenPI transforms are applied, and ApxInf's `Model.infer_rgb` API only handles model inference and initial Gaussian noise sampling [rlinf/models/embodiment/openpi/apxinf_adapter.py:15-22]().

Sources: [evaluations/eval_embodied_agent.py:45-90](), [rlinf/models/embodiment/openpi/apxinf_adapter.py:15-164](), [docs/source-en/rst_source/evaluations/guides/libero.rst:126-149]()

---

## 5. Weight Synchronization, Resharding, and Routing

Synchronizing weights from the Actor (training layout) to the Rollout Engine (inference layout) requires handling resharding when Tensor Parallel (TP) or Pipeline Parallel (PP) sizes differ.

### Diagram: Weight Resharding and Synchronization Bridge
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    direction TB
    NL_Actor["Actor Training Layout (Megatron/FSDP)"]
    NL_Reshard["Weight Resharding & Layout Transformation"]
    NL_Engine["Inference Engine Rollout Ranks"]
    end

    subgraph "CodeEntitySpace"
    direction TB
    NL_Actor --> ActorWorker["rlinf.workers.actor.megatron_actor_worker.MegatronActor"]
    ActorWorker --> Resharder["rlinf.utils.resharding.mcore_weight_reshard.MegatronCoreWeightReshard"]
    NL_Reshard --> Resharder
    Resharder --> SGLSch["rlinf.hybrid_engines.sglang.common.sgl_scheduler.Scheduler"]
    NL_Engine --> SGLSch
    SGLSch --> WorkerClient["sglang.srt.managers.scheduler.Scheduler"]
    end
```
Sources: [rlinf/workers/actor/megatron_actor_worker.py:37-131](), [rlinf/hybrid_engines/sglang/common/sgl_scheduler.py:74-169](), [rlinf/workers/rollout/utils.py:91-134]()

- **Rank Mapping**: `RankMapper` maps between actor and rollout ranks across `COLLOCATED` and `DISAGGREGATED` synchronization modes [rlinf/workers/rollout/utils.py:91-134]().
- **Scheduler Interception**: The custom `Scheduler` processes `SyncHFWeightInput` messages to perform batch weight loads into the underlying SGLang execution engine [rlinf/hybrid_engines/sglang/common/sgl_scheduler.py:74-105]().

Sources: [rlinf/workers/rollout/utils.py:91-183](), [rlinf/workers/actor/megatron_actor_worker.py:37-131](), [rlinf/hybrid_engines/sglang/common/sgl_scheduler.py:74-169]()

---

# Page: Embodied RL

# Embodied RL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This page provides a high-level overview of the Embodied RL infrastructure within RLinf. It describes the primary components, their coordination, and the supported models and environments for robotic control and interactive physical tasks. Detailed technical specifications for each subsystem are available in the linked child pages.

Sources: [rlinf/runners/embodied_runner.py:53-66]()

---

## Domain Summary

The Embodied RL domain handles reinforcement learning for robotic control, scaling from simulated tabletop manipulation and navigation to real-world deployment. Key features include:

*   **On-Policy & Off-Policy Support**: Implementation of PPO, GRPO, SAC, RLPD, IQL, and DAgger tailored for continuous action spaces and high-dimensional observations [rlinf/runners/embodied_runner.py:52-66](), [rlinf/workers/actor/fsdp_actor_worker.py:96-135]().
*   **VLA Fine-Tuning**: Native support for Vision-Language-Action models like `OPENVLA`, `OPENPI`, `STARVLA`, `GR00T`, `DEXBOTIC`, and `LingBotVLA` [rlinf/config.py:81-156]().
*   **Action Chunking**: Support for multi-step action prediction to improve temporal consistency, managed via environment-specific preparation utilities [rlinf/envs/action_utils.py:1-63]().
*   **Real-World Integration**: Specialized support for Franka robots, XSquare Turtle2, GimArm, and DOS-W1 hardware [README.md:34]().
*   **World Model Training**: Capabilities to train policies within learned simulators such as `Cosmos3`, `SD3`, and `WAN22_TI2V_5B` [rlinf/config.py:104,118-119]().
*   **Asynchronous Orchestration**: Support for overlapping environment interaction with training to maximize throughput via `AsyncEmbodiedRunner` variants [rlinf/runners/embodied_runner.py:74-76]().

Sources: [rlinf/runners/embodied_runner.py:52-76](), [rlinf/config.py:81-156](), [README.md:34]()

---

## High-Level Component Map

The following diagrams illustrate the relationship between the orchestration runners, distributed workers, action preparation pipelines, and underlying code entities, bridging natural language concepts to exact code identifiers.

### Diagram: Embodied RL System Architecture

```mermaid
graph TD
    subgraph "Orchestration"
        ER["EmbodiedRunner rlinf/runners/embodied_runner.py"]
    end

    subgraph "Actor Workers (Training)"
        FA["EmbodiedFSDPActor rlinf/workers/actor/embodied_fsdp_actor_worker.py"]
        SAC_A["EmbodiedSACFSDPPolicy rlinf/workers/actor/fsdp_sac_policy_worker.py"]
        NFT_A["EmbodiedNFTFSDPPolicy rlinf/workers/actor/fsdp_nft_policy_worker.py"]
        RLTAC_A["RLTACFSDPPolicy rlinf/workers/actor/fsdp_rlt_ac_policy_worker.py"]
        RLTTD3_A["RLTTD3FSDPPolicy rlinf/workers/actor/fsdp_rlt_td3_policy_worker.py"]
        DAGGER_A["EmbodiedDAGGERFSDPPolicy rlinf/workers/actor/fsdp_dagger_policy_worker.py"]
        PIPE_FA["PipelineEmbodiedFSDPActor rlinf/workers/actor/fsdp_actor_worker_pipeline.py"]
    end

    subgraph "Rollout Workers (Inference)"
        RW["MultiStepRolloutWorker rlinf/workers/rollout/hf/huggingface_worker.py"]
        PHYAI_RW["PhyAIRolloutWorker rlinf/workers/rollout/phyai/phyai_rollout_worker.py"]
    end

    subgraph "Environment Workers"
        EW["EnvWorker rlinf/workers/env/env_worker.py"]
    end

    subgraph "Reward Workers"
        RW_MODEL["EmbodiedRewardWorker rlinf/workers/reward/reward_worker.py"]
        RW_API["EmbodiedAPIRewardWorker rlinf/workers/reward/reward_worker.py"]
    end

    subgraph "Physical and Simulated Envs"
        MS["MANISKILL rlinf/envs/sim/maniskill/maniskill_env.py"]
        LB["LIBERO rlinf/envs/sim/libero/libero_env.py"]
        GS["GENESIS rlinf/envs/sim/genesis/genesis_env.py"]
        RW_ENV["REALWORLD rlinf/envs/real/real_world_env.py"]
        WM["WorldModels rlinf/envs/sim/world_model/world_model_env.py"]
    end

    ER --> FA
    ER --> SAC_A
    ER --> NFT_A
    ER --> RLTAC_A
    ER --> RLTTD3_A
    ER --> DAGGER_A
    ER --> PIPE_FA
    ER --> RW
    ER --> PHYAI_RW
    ER --> EW
    ER --> RW_MODEL
    ER --> RW_API
    EW --> MS
    EW --> LB
    EW --> GS
    EW --> RW_ENV
    EW --> WM
```
Sources: [rlinf/runners/embodied_runner.py:52-72](), [rlinf/workers/rollout/hf/huggingface_worker.py:41-55](), [rlinf/workers/env/env_worker.py:61-102](), [rlinf/envs/__init__.py:76-189]()

---

## Worker Roles and Communication

RLinf decouples simulation, inference, and training into specialized worker groups to maximize throughput.

| Worker Class | Code Entity | Primary Responsibility |
|---|---|---|
| **EnvWorker** | `EnvWorker` | Manages environment lifecycle, observation processing, and auto-reset behavior [rlinf/workers/env/env_worker.py:61-140](). |
| **RolloutWorker** | `MultiStepRolloutWorker` | Performs model inference to generate action chunks using HuggingFace backends [rlinf/workers/rollout/hf/huggingface_worker.py:41-139](). |
| **FSDPActor** | `FSDPActor` / `EmbodiedFSDPActor` | Orchestrates distributed training using FSDP, handles policy updates and advantage computation [rlinf/workers/actor/fsdp_actor_worker.py:96-135](). |
| **RewardWorker** | `EmbodiedRewardWorker` / `EmbodiedAPIRewardWorker` | Computes rewards, potentially using external models or APIs [examples/embodiment/train_embodied_agent.py:169-173](). |

### Communication Channels
Workers communicate using asynchronous `Channel` primitives to ensure non-blocking execution [rlinf/runners/embodied_runner.py:94-100]():
*   **Env Channel**: Transfers environment observations to rollout workers [rlinf/runners/embodied_runner.py:95]().
*   **Rollout Channel**: Transfers generated actions back to environment workers [rlinf/runners/embodied_runner.py:96]().
*   **Actor Channel**: Transfers collected experience (trajectories) to training actors [rlinf/runners/embodied_runner.py:97]().
*   **Reward Channel**: Optional channel for standalone reward model computation [rlinf/runners/embodied_runner.py:99]().

Sources: [rlinf/runners/embodied_runner.py:94-100](), [rlinf/workers/env/env_worker.py:61-100](), [rlinf/workers/rollout/hf/huggingface_worker.py:133-138]()

---

## Supported Models and Environments

### VLA Models
RLinf supports a wide array of Vision-Language-Action architectures via the `SupportedModel` registry [rlinf/config.py:43-156]():
*   **OpenVLA / OpenVLA-OFT**: SOTA vision-language-action models with optimized fine-tuning [rlinf/config.py:86-87]().
*   **OpenPI / StarVLA / MolmoAct2**: High-performance embodied foundation models [rlinf/config.py:88-91]().
*   **GR00T / GR00T_N1D6 / GR00T_N1D7**: Specialized models for humanoid and general simulation [rlinf/config.py:97, 121, 123]().
*   **LingBotVLA / DexBotic**: Advanced models for dexterous manipulation [rlinf/config.py:98-99, 105]().
*   **DreamZero / ABot-M0 / Evo1**: Support for SFT and RL fine-tuning [rlinf/config.py:100, 106, 124]().

### Environments and Action Preparation
Different environments require specific action transformations (e.g., gripper normalization, dimension extraction). These are centralized in `action_utils.py`.

### Diagram: Action Preparation Flow

```mermaid
graph LR
    subgraph "Model Inference Output"
        RAW["PolicyOutput rlinf/data/schema/embodied_types.py"]
    end

    subgraph "Action Utilities rlinf/envs/action_utils.py"
        MS_P["prepare_actions_for_maniskill"]
        LB_P["prepare_actions_for_libero"]
        IL_P["prepare_actions_for_isaaclab"]
        RC_P["prepare_actions_for_robocasa"]
        GS_P["prepare_actions_for_genesis"]
        PL_P["prepare_actions_for_polaris"]
        CA_P["prepare_actions_for_calvin"]
        MW_P["prepare_actions_for_metaworld"]
    end

    RAW --> MS_P
    RAW --> LB_P
    RAW --> IL_P
    RAW --> RC_P
    RAW --> GS_P
    RAW --> PL_P
    RAW --> CA_P
    RAW --> MW_P
    MS_P --> MS_ENV["ManiskillEnv rlinf/envs/sim/maniskill/maniskill_env.py"]
    LB_P --> LB_ENV["LiberoEnv rlinf/envs/sim/libero/libero_env.py"]
    IL_P --> IL_ENV["IsaacLab rlinf/envs/sim/isaaclab/__init__.py"]
    RC_P --> RC_ENV["RobocasaEnv rlinf/envs/sim/robocasa/robocasa_env.py"]
    GS_P --> GS_ENV["GenesisEnv rlinf/envs/sim/genesis/genesis_env.py"]
    PL_P --> PL_ENV["PolarisEnv rlinf/envs/sim/polaris/polaris_env.py"]
    CA_P --> CA_ENV["CalvinEnv rlinf/envs/sim/calvin/calvin_gym_env.py"]
    MW_P --> MW_ENV["MetaWorldEnv rlinf/envs/sim/metaworld/metaworld_env.py"]
```
Sources: [rlinf/envs/action_utils.py:1-194](), [rlinf/data/schema/embodied_types.py:33-33](), [rlinf/envs/__init__.py:76-189]()

---

## Training Algorithms and Workflows

*   **On-Policy (PPO/GRPO)**: Standard for fine-tuning VLAs and continuous control policies via `EmbodiedRunner` [rlinf/runners/embodied_runner.py:53-66]().
*   **Off-Policy & Imitation (SAC, RLPD, IQL, DAgger)**: Preferred for sample efficiency and offline-to-online learning [rlinf/workers/actor/fsdp_actor_worker.py:96-135]() [rlinf/workers/env/env_worker.py:151-158]().
*   **World Models & Reward Modeling**: Advanced pipelines utilizing video generation models or external vision-language reward models [rlinf/config.py:104,118-119]().

Sources: [rlinf/runners/embodied_runner.py:53-66](), [rlinf/workers/actor/fsdp_actor_worker.py:96-135](), [rlinf/workers/env/env_worker.py:151-158]()

---

## Sub-Page Index

For detailed technical specifications, refer to the child pages:

- **6.1 Embodied Training Pipeline**: Explain the full embodied RL training loop: environment interaction, rollout generation, advantage computation, pipeline stages, and policy updates. For details, see [Embodied Training Pipeline](#6.1) ([rlinf/runners/embodied_runner.py]()).
- **6.2 Environment Workers**: Document `EnvWorker`, environment abstraction, observation processing, action preparation (`prepare_actions`), env wrappers, and auto-reset behavior. For details, see [Environment Workers](#6.2) ([rlinf/workers/env/env_worker.py]()).
- **6.3 Environment Integrations**: Detail supported environments (ManiSkill, LIBERO, BEHAVIOR, IsaacLab, Genesis, RoboCasa, MetaWorld, CALVIN, RoboTwin, EmbodiChain, Roboverse, D4RL), vectorized env infrastructure, and configs. For details, see [Environment Integrations](#6.3).
- **6.4 Rollout Workers**: Explain `MultiStepRolloutWorker`, action generation, model inference optimization, decoupled mode, and pipeline parallelism. For details, see [Rollout Workers](#6.4) ([rlinf/workers/rollout/hf/huggingface_worker.py]()).
- **6.5 VLA Models and Architectures**: Document OpenVLA, OpenVLA-OFT, OpenPI/pi0/pi0.5, GR00T, LingBotVLA, DexBotic, DreamZero, StarVLA, MolmoAct2, CNN/MLP policies, and RTC guidance. For details, see [VLA Models and Architectures](#6.5) ([rlinf/config.py]()).
- **6.6 PPO and GRPO for Embodied AI**: Explain PPO and GRPO implementation for embodied tasks, advantage estimation, clipped objectives, and entropy tuning. For details, see [PPO and GRPO for Embodied AI](#6.6) ([rlinf/workers/actor/fsdp_actor_worker.py]()).
- **6.7 SAC, RLPD, IQL and DAgger**: Document off-policy and imitation algorithms for embodied learning: SAC, RLPD, CrossQ, IQL, DSRL, RLT, and DAgger/HG-DAgger workers. For details, see [SAC, RLPD, IQL and DAgger](#6.7).
- **6.8 Replay Buffers and Data Collection**: Explain `TrajectoryReplayBuffer`, demo buffers, LeRobot dataset writers/toolkits, episode collection wrappers, async preloading, and sampling. For details, see [Replay Buffers and Data Collection](#6.8).
- **6.9 Real-World Robot Training**: Guide for training policies on physical robots (Franka, dual-Franka, Turtle2, GimArm, DOSW1, Piper, SO101), teleoperation, cameras, safety, and verification. For details, see [Real-World Robot Training](#6.9).
- **6.10 World Model Training**: Document training in learned world models (OpenSora, WAN, Cosmos3, DreamZero), dynamics model integration, datasets, and rollout generation. For details, see [World Model Training](#6.10).
- **6.11 Supervised Fine-Tuning (SFT)**: Document the SFT subsystem: `FSDPSftWorker`, VLA/VLM/CFG/value SFT workers, examples/sft configs, dataset transforms, and norm-stat toolkits. For details, see [Supervised Fine-Tuning (SFT)](#6.11).
- **6.12 Offline RL and Reward Models**: Explain offline RL workflows (RECAP advantage labeling, STEAM pair datasets, value-model SFT, policy optimization) and reward modeling (VLM trend reward, reward workers). For details, see [Offline RL and Reward Models](#6.12).
- **6.13 Diffusion Model Training**: Document diffusion/video model training and RL fine-tuning under `rlinf/models/diffusion` (SD3, WAN) and script examples; relation to world-model and DreamZero stacks. For details, see [Diffusion Model Training](#6.13).

Sources: [rlinf/runners/embodied_runner.py:53-115](), [rlinf/workers/env/env_worker.py:61-142](), [rlinf/config.py:43-156]()

---

# Page: Embodied Training Pipeline

# Embodied Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluations/eval_embodied_agent.py](evaluations/eval_embodied_agent.py)
- [examples/embodiment/train_embodied_agent.py](examples/embodiment/train_embodied_agent.py)
- [rlinf/algorithms/losses.py](rlinf/algorithms/losses.py)
- [rlinf/workers/actor/embodied_fsdp_actor_worker.py](rlinf/workers/actor/embodied_fsdp_actor_worker.py)
- [rlinf/workers/actor/fsdp_actor_worker.py](rlinf/workers/actor/fsdp_actor_worker.py)
- [rlinf/workers/actor/megatron_actor_worker.py](rlinf/workers/actor/megatron_actor_worker.py)

</details>



## Purpose and Scope
This page documents the end-to-end embodied reinforcement learning training pipeline in RLinf. It covers the orchestration layer coordinated by `EmbodiedRunner`, environment interaction and rollout generation via `EnvWorker` and `MultiStepRolloutWorker`, advantage computation, pipeline stages, and policy optimization under Fully Sharded Data Parallelism (FSDP) using `EmbodiedFSDPActor` and specialized policy workers.

For details on rollout-side workers, see [6.2 Environment Workers](); for VLA model architectures, see [6.5 VLA Models and Architectures](); for RL algorithms, see [8. RL Algorithms Reference]().

Sources: [examples/embodiment/train_embodied_agent.py:180-182](), [rlinf/workers/env/env_worker.py:1-35](), [rlinf/workers/rollout/hf/huggingface_worker.py:1-40]()

---

## 1. System Architecture & Component Mapping

The embodied training pipeline coordinates four primary worker groups managed by `EmbodiedRunner` [examples/embodiment/train_embodied_agent.py:180-182]():
- **Actor Group**: Executes model training, gradient accumulation, loss computation, and parameter updates via `EmbodiedFSDPActor` [rlinf/workers/actor/embodied_fsdp_actor_worker.py:82-105]() or specialized policy workers like `PipelineEmbodiedFSDPActor` [examples/embodiment/train_embodied_agent.py:94-98]().
- **Rollout Group**: Performs policy inference to generate action chunks using Vision-Language-Action (VLA) models via `MultiStepRolloutWorker` [examples/embodiment/train_embodied_agent.py:116-120]().
- **Environment Group**: Executes physics simulators and robotic environments and gathers step transitions via `EnvWorker` [examples/embodiment/train_embodied_agent.py:134-136]().
- **Reward Group**: Computes rewards via standalone real-world interfaces or external reward models [examples/embodiment/train_embodied_agent.py:138-178]().

### Code Entity Mapping Diagram

Title: "Embodied Training Pipeline Component Architecture"

```mermaid
graph TD
    Runner["EmbodiedRunner<br/>examples/embodiment/train_embodied_agent.py"] --> ActorGroup["Actor Worker Group"]
    Runner --> RolloutGroup["Rollout Worker Group"]
    Runner --> EnvGroup["Env Worker Group"]
    Runner --> RewardGroup["Reward Worker Group"]
    
    ActorGroup --> FSDPActor["EmbodiedFSDPActor<br/>rlinf/workers/actor/embodied_fsdp_actor_worker.py"]
    ActorGroup --> PipelineActor["PipelineEmbodiedFSDPActor<br/>rlinf/workers/actor/fsdp_actor_worker_pipeline.py"]
    RolloutGroup --> MultiStepRolloutWorker["MultiStepRolloutWorker<br/>rlinf/workers/rollout/hf/huggingface_worker.py"]
    EnvGroup --> EnvWorker["EnvWorker<br/>rlinf/workers/env/env_worker.py"]

    EnvWorker -- "EnvOutput" --> DataSchema["Trajectory & EnvOutput<br/>rlinf/data/schema/embodied_types.py"]
    MultiStepRolloutWorker -- "PolicyInput, PolicyOutput" --> DataSchema
```

Sources: [examples/embodiment/train_embodied_agent.py:100-178](), [rlinf/workers/actor/embodied_fsdp_actor_worker.py:82-105](), [rlinf/workers/rollout/hf/huggingface_worker.py:1-40](), [rlinf/workers/env/env_worker.py:1-35]()

---

## 2. Runner Orchestration & Training Loop Lifecycle

`EmbodiedRunner` serves as the central conductor orchestrating distributed worker interactions through typed communication channels across the training lifecycle [examples/embodiment/train_embodied_agent.py:180-182]().

### Lifecycle Phases
1. **Initialization (`init_workers`)**: Instantiates rollout, environment, reward, and actor groups in sequence to mitigate peak memory allocation, and resumes from checkpoints if configured [examples/embodiment/train_embodied_agent.py:104-178]().
2. **Weight Synchronization**: Pushes updated actor parameters to rollout workers via `sync_model_to_rollout` [rlinf/workers/actor/embodied_fsdp_actor_worker.py:157-179]().
3. **Rollout & Interaction**: Environments step through physics simulations using actions generated by rollout workers [examples/embodiment/train_embodied_agent.py:116-136]().
4. **Training**: Collected trajectories are sent to the actor worker to run policy gradient updates [rlinf/workers/actor/embodied_fsdp_actor_worker.py:82-105]().

### Synchronous Training Sequence

Title: "Embodied Synchronous Training Execution Flow"

```mermaid
sequenceDiagram
    participant Runner as "EmbodiedRunner<br/>examples/embodient/train_embodied_agent.py"
    participant Actor as "EmbodiedFSDPActor<br/>rlinf/workers/actor/embodied_fsdp_actor_worker.py"
    participant Rollout as "MultiStepRolloutWorker<br/>rlinf/workers/rollout/hf/huggingface_worker.py"
    participant Env as "EnvWorker<br/>rlinf/workers/env/env_worker.py"

    Runner->>Rollout: "sync_weights()"
    Runner->>Env: "interact()"
    Env->>Rollout: "EnvOutput (observations)"
    Rollout->>Env: "PolicyOutput (action chunks)"
    Env-->>Runner: "Trajectory collection"
    Runner->>Actor: "run_training(trajectories)"
    Actor-->>Runner: "training metrics"
```

Sources: [examples/embodiment/train_embodied_agent.py:104-182](), [rlinf/workers/actor/embodied_fsdp_actor_worker.py:157-179]()

---

## 3. Environment Interaction & Rollout Generation

The environment interaction loop links `EnvWorker` and `MultiStepRolloutWorker` [examples/embodiment/train_embodied_agent.py:116-136]().

### Key Mechanisms
- **Observation Compression**: Lossless image observation compression can be enabled via configuration to minimize cross-node communication overhead.
- **Action Preparation**: Actions are normalized, unnormalized, and chunked across rollout horizons matching action chunk configurations [rlinf/workers/actor/embodied_fsdp_actor_worker.py:77-79]().
- **Decoupled Mode**: When enabled, rollout workers and environment workers operate asynchronously, managed via internal lookups and queue abstractions [examples/embodiment/train_embodied_agent.py:116-130]().

Sources: [examples/embodiment/train_embodied_agent.py:116-136](), [rlinf/workers/actor/embodied_fsdp_actor_worker.py:77-79]()

---

## 4. Advantage Computation & Pipeline Stages

### Advantage Estimation and Code Entities
- Trajectories are processed to align rewards, dones, values, and loss masks across action chunks using helper functions in `rlinf.algorithms.registry` (`calculate_adv_and_returns`) [rlinf/workers/actor/embodied_fsdp_actor_worker.py:22-22]().
- Objective functions incorporate policy losses, entropy losses computed via `compute_entropy_loss` [rlinf/workers/actor/embodied_fsdp_actor_worker.py:23-23](), and nested dictionary preprocessing utils [rlinf/workers/actor/embodied_fsdp_actor_worker.py:45-52]().

### Pipeline Stages and Micro-Batching
- Controlled by `rollout.pipeline_stage_num`, environments and rollouts are partitioned across pipeline stages to overlap neural network inference with physical simulation [rlinf/workers/actor/embodied_fsdp_actor_worker.py:91-92]().
- Pipeline-enabled actors consume streaming micro-batches directly from environment workers, decoupling global batch completion from synchronous barrier waits [examples/embodiment/train_embodied_agent.py:93-98]().
- The `runner.use_training_pipeline` configuration enables this pipeline execution path, where environment workers process rollout trajectories into packed actor micro-batches [examples/embodiment/train_embodied_agent.py:48-49]().

### Natural Language to Code Mapping: Pipeline Execution

Title: "Embodied Pipeline Execution Dataflow"

```mermaid
graph TD
    Env["EnvWorker<br/>rlinf/workers/env/env_worker.py"] -->|"Streaming Packed Micro-Batch"| Channel["Channel<br/>rlinf/scheduler/channel.py"]
    Channel -->|"try_recv_micro_batch"| PipelineActor["PipelineEmbodiedFSDPActor<br/>rlinf/workers/actor/fsdp_actor_worker_pipeline.py"]
    PipelineActor -->|"unpack_batch"| TrainMicro["init_worker()<br/>rlinf/workers/actor/embodied_fsdp_actor_worker.py"]
    TrainMicro -->|"Gradient Accumulation"| GlobalBatch["EmbodiedFSDPActor<br/>rlinf/workers/actor/embodied_fsdp_actor_worker.py"]
```

Sources: [rlinf/workers/actor/embodied_fsdp_actor_worker.py:22-92](), [examples/embodiment/train_embodied_agent.py:48-98]()

---

## 5. Policy Updates, FSDP, and Off-Policy Variants

Model parameters are trained using Fully Sharded Data Parallelism (FSDP) through `EmbodiedFSDPActor` and specialized policy workers [examples/embodiment/train_embodied_agent.py:50-102]().

### Training Step Mechanics
1. **Data Preprocessing**: Nested trajectory dictionaries are flattened, processed, and dispatched to training ranks [rlinf/workers/actor/embodied_fsdp_actor_worker.py:45-52]().
2. **Loss Computation**: Objective functions combine policy loss (`policy_loss`), entropy bonuses, and custom loss aggregation functions (`loss_agg_func`) [rlinf/workers/actor/embodied_fsdp_actor_worker.py:22-98]().
3. **Gradient Accumulation**: Mini-batches iterate over micro-batch partitions constrained by `global_batch_size` and `micro_batch_size` [rlinf/workers/actor/embodied_fsdp_actor_worker.py:110-120]().

### Off-Policy Support
- Specialized policy workers manage offline/online trajectory replay buffers, target critic networks, and automatic entropy temperature tuning for off-policy algorithms like SAC, DSRL, DAgger, and RLT. The runner dynamically selects the appropriate actor worker class based on `cfg.algorithm.loss_type`, supporting `embodied_sac`, `rlt_ac`, `rlt_td3`, `embodied_dagger`, and `embodied_nft` [examples/embodiment/train_embodied_agent.py:50-91]().

Sources: [examples/embodiment/train_embodied_agent.py:50-91](), [rlinf/workers/actor/embodied_fsdp_actor_worker.py:22-120]()

---

## 6. Data Structures & Distributed Flow

Data exchange relies on standardized schemas defined in `rlinf.data.schema.embodied_types`.

| Data Class | Module Path | Primary Role |
|---|---|---|
| `Trajectory` | `rlinf.data.schema.embodied_types` | Holds episode-level observations, actions, rewards, and logprobs [rlinf/workers/actor/embodied_fsdp_actor_worker.py:25-25]() |
| `EnvOutput` | `rlinf.data.schema.embodied_types` | Encapsulates step-level environment feedback (observations, rewards, dones) |
| `PolicyInput` | `rlinf.data.schema.embodied_types` | Formats observations and prompts for policy forward passes |
| `PolicyOutput` | `rlinf.data.schema.embodied_types` | Encapsulates model predictions including generated action chunks and values |

Sources: [rlinf/workers/actor/embodied_fsdp_actor_worker.py:25-25]()

---

# Page: Environment Workers

# Environment Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/embodied/robodojo.rst](docs/source-en/rst_source/examples/embodied/robodojo.rst)
- [docs/source-en/rst_source/examples/simulators_index.rst](docs/source-en/rst_source/examples/simulators_index.rst)
- [docs/source-zh/rst_source/examples/embodied/robodojo.rst](docs/source-zh/rst_source/examples/embodied/robodojo.rst)
- [docs/source-zh/rst_source/examples/simulators_index.rst](docs/source-zh/rst_source/examples/simulators_index.rst)
- [evaluations/robodojo/robodojo_put_bottles_into_dustbin_pi05_eval.yaml](evaluations/robodojo/robodojo_put_bottles_into_dustbin_pi05_eval.yaml)
- [evaluations/run_eval.sh](evaluations/run_eval.sh)
- [examples/embodiment/config/env/robodojo_put_bottles_into_dustbin.yaml](examples/embodiment/config/env/robodojo_put_bottles_into_dustbin.yaml)
- [requirements/embodied/envs/robodojo-override.txt](requirements/embodied/envs/robodojo-override.txt)
- [rlinf/data/schema/embodied_types.py](rlinf/data/schema/embodied_types.py)
- [rlinf/envs/__init__.py](rlinf/envs/__init__.py)
- [rlinf/workers/env/env_worker.py](rlinf/workers/env/env_worker.py)

</details>



This page documents the environment workers and simulation infrastructure in RLinf, focusing on `EnvWorker`, environment abstraction, observation processing, action preparation (`prepare_actions`), environment wrappers (latency delay, video recording, telemetry collection, and smooth intervention), and auto-reset behavior. For actor training logic that consumes data produced by these workers, see [Embodied Training Pipeline](./6.1)(). For environment integrations (LiberoEnv, ManiskillEnv, etc.), see [Environment Integrations](./6.3)().

---

## 1. Overview and Component Architecture

The data collection subsystem relies on two primary distributed components: `MultiStepRolloutWorker` for policy model inference and `EnvWorker` for environment execution and simulation state management.

### Diagram: Worker Roles and Communication

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Training Actor"]
        B["Rollout Inference"]
        C["Environment Simulation"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        FA["FSDPActor\n(rlinf/workers/actor/fsdp_actor_worker.py)"]
        MR["MultiStepRolloutWorker\n(rlinf/workers/rollout/hf/huggingface_worker.py)"]
        EW["EnvWorker\n(rlinf/workers/env/env_worker.py)"]
    end

    FA -- "Weight Broadcast" --> MR
    MR -- "PolicyOutput Channel" --> EW
    EW -- "EnvOutput Channel" --> MR
    MR -- "Trajectory Channel" --> FA
```

Sources: [rlinf/workers/env/env_worker.py:46-163](), [rlinf/workers/rollout/hf/huggingface_worker.py:48-167](), [rlinf/workers/actor/fsdp_actor_worker.py:99-137]()

---

## 2. Environment Abstraction and `EnvWorker` Initialization

`EnvWorker` inherits from the base `Worker` class [rlinf/workers/env/env_worker.py:46]() and coordinates vectorized environment instances across distributed ranks. 

- **Environment Factory**: Environment classes are resolved dynamically via `get_env_cls` [rlinf/workers/env/env_worker.py:31](), which maps configuration strings (`SupportedEnvType`) to concrete simulation wrappers such as `ManiskillEnv`, `LiberoEnv`, `WorldModelEnv`, or offload-capable variants [rlinf/envs/__init__.py:79-191]().
- **Vectorization & Stages**: `EnvWorker` partitions total environments across world size and pipeline stages using configuration parameters like `cfg.env.train.total_num_envs` and `pipeline_stage_num` [rlinf/workers/env/env_worker.py:76-159]().

Sources: [rlinf/workers/env/env_worker.py:31](), [rlinf/workers/env/env_worker.py:46-163](), [rlinf/envs/__init__.py:79-191]()

---

## 3. Observation Processing and Compression

To optimize network bandwidth when sending observations from `EnvWorker` to `MultiStepRolloutWorker`, RLinf supports lossless and lossy observation compression and utility transformations.

- **Compression Configuration**: Controlled via `env.obs_compression`, which specifies compression parameters [rlinf/workers/env/env_worker.py:87-96]().
- **Split Function Hook**: When compression is enabled, `EnvWorker` overrides the channel observation split method (`_obs_split_fn = self._split_and_compress_obs`) so that compression occurs *after* the channel distributes data across ranks, preserving scheduler batch-size inference on plain tensors [rlinf/workers/env/env_worker.py:90-92]().
- **Tensor and Device Utilities**: Observation and state tensors are normalized, converted, or dispatched using helper utilities and history managers such as `HistoryManager` which tracks sliding windows of historical observations [rlinf/workers/env/env_worker.py:36]().

Sources: [rlinf/workers/env/env_worker.py:36](), [rlinf/workers/env/env_worker.py:87-96]()

---

## 4. Action Preparation (`prepare_actions`)

Before raw policy model outputs are applied to simulation environments, they pass through action preparation utilities.

- **`prepare_actions`**: Located in `rlinf/envs/action_utils.py`, functions like `prepare_actions_for_maniskill`, `prepare_actions_for_libero`, `prepare_actions_for_isaaclab`, `prepare_actions_for_polaris`, `prepare_actions_for_calvin`, `prepare_actions_for_metaworld`, and `prepare_actions_for_robocasa` [rlinf/envs/action_utils.py:29-194]() handle continuous action scaling, gripper action discretization/conversion, and coordinate frame alignment specific to each robotic platform or benchmark.
- **Chunking**: For models employing action chunking (`num_action_chunks`), actions are unpacked into sequential steps executed across multiple environment ticks [rlinf/workers/rollout/hf/huggingface_worker.py:112-123]().

Sources: [rlinf/envs/action_utils.py:29-194](), [rlinf/workers/rollout/hf/huggingface_worker.py:112-123]()

---

## 5. Environment Wrappers (Delay, Video, Collection, and Smooth Intervene)

`EnvWorker` wraps environment instances to handle timing perturbations, video logging, episode telemetry, and human interventions.

- **`InsertDelay`**: Simulates actuation latency or inference lag by buffering actions and returning delayed observations using `InsertDelay` [rlinf/workers/env/env_worker.py:34]() and related delay samplers.
- **`RecordVideo`**: Buffers rendering frames in memory during rollout evaluation or training epochs, flushing them to disk as MP4 video files when logging triggers occur [rlinf/workers/env/env_worker.py:34](), [rlinf/workers/env/env_worker.py:60-61]().
- **Episode Collection & Smooth Intervention**: Wrappers collect episode-level statistics (`success`, `episode`, `final_info`). For real-world robotics under `embodied_dagger`, `SmoothInterveneController` coordinates asynchronous human intervention flags and external action requests across action-chunk boundaries [rlinf/workers/env/env_worker.py:36]().

Sources: [rlinf/workers/env/env_worker.py:34-36](), [rlinf/workers/env/env_worker.py:60-61]()

---

## 6. Auto-Reset Behavior and Prefetching

`EnvWorker` manages environment lifecycle resets and pipeline overlap to maximize hardware utilization.

- **Auto-Reset**: When an environment terminates (`dones` or `truncations` become true), internal environment wrappers automatically reset the simulator state while preserving final observation metrics. For example, `RoboTwinEnv` uses `self.auto_reset` [rlinf/envs/sim/robotwin/robotwin_env.py:113]() to control this behavior.
- **Prefetched Training Bootstrap**: To overlap I/O and environment bootstrapping with network communication or training steps, `EnvWorker` supports preloading initial `EnvOutput` instances before the main rollout phase commences [rlinf/workers/env/env_worker.py:69]().

Sources: [rlinf/workers/env/env_worker.py:69](), [rlinf/envs/sim/robotwin/robotwin_env.py:113]()

---

## 7. Data Structures and Data Flow

### Diagram: Embodied Data Schema Flow

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        N1["Environment Observation"]
        N2["Model Inference Output"]
        N3["Rollout Trajectory"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C1["EnvOutput\n(rlinf/data/schema/embodied_types.py)"]
        C2["PolicyOutput\n(rlinf/data/schema/embodied_types.py)"]
        C3["Trajectory\n(rlinf/data/schema/embodied_trajectory.py)"]
    end

    N1 --> C1
    N2 --> C2
    C1 -- "Sent to Rollout" --> C2
    C2 -- "Executed in Env" --> C1
    C1 -- "Bundled into Batch" --> C3
```

- **`EnvOutput`**: Contains observations, rewards, dones, truncations, and termination info returned by environment steps [rlinf/data/schema/embodied_types.py:24]().
- **`PolicyOutput`**: Encapsulates model predictions including actions, forward inputs, version identifiers, and bootstrap values [rlinf/data/schema/embodied_types.py:36]().
- **`Trajectory`**: Packages multi-step rollouts into structured tensors ready for actor advantage computation and gradient updates.

Sources: [rlinf/data/schema/embodied_types.py:24-36]()

---

# Page: Environment Integrations

# Environment Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/_static/css/custom.css](docs/source-en/_static/css/custom.css)
- [docs/source-en/rst_source/evaluations/guides/behavior.rst](docs/source-en/rst_source/evaluations/guides/behavior.rst)
- [docs/source-en/rst_source/examples/embodied/behavior.rst](docs/source-en/rst_source/examples/embodied/behavior.rst)
- [docs/source-en/rst_source/examples/embodied/embodichain.rst](docs/source-en/rst_source/examples/embodied/embodichain.rst)
- [docs/source-en/rst_source/examples/embodied/geniesim.rst](docs/source-en/rst_source/examples/embodied/geniesim.rst)
- [docs/source-en/rst_source/examples/embodied/lingbotvla.rst](docs/source-en/rst_source/examples/embodied/lingbotvla.rst)
- [docs/source-en/rst_source/examples/embodied/robotwin.rst](docs/source-en/rst_source/examples/embodied/robotwin.rst)
- [docs/source-zh/_static/css/custom.css](docs/source-zh/_static/css/custom.css)
- [docs/source-zh/rst_source/evaluations/guides/behavior.rst](docs/source-zh/rst_source/evaluations/guides/behavior.rst)
- [docs/source-zh/rst_source/examples/embodied/behavior.rst](docs/source-zh/rst_source/examples/embodied/behavior.rst)
- [docs/source-zh/rst_source/examples/embodied/embodichain.rst](docs/source-zh/rst_source/examples/embodied/embodichain.rst)
- [docs/source-zh/rst_source/examples/embodied/geniesim.rst](docs/source-zh/rst_source/examples/embodied/geniesim.rst)
- [docs/source-zh/rst_source/examples/embodied/lingbotvla.rst](docs/source-zh/rst_source/examples/embodied/lingbotvla.rst)
- [docs/source-zh/rst_source/examples/embodied/robotwin.rst](docs/source-zh/rst_source/examples/embodied/robotwin.rst)
- [evaluations/geniesim/geniesim_pick_block_color_eval.yaml](evaluations/geniesim/geniesim_pick_block_color_eval.yaml)
- [examples/embodiment/config/env/behavior_r1pro.yaml](examples/embodiment/config/env/behavior_r1pro.yaml)
- [examples/embodiment/config/env/embodichain_cart_pole.yaml](examples/embodiment/config/env/embodichain_cart_pole.yaml)
- [examples/embodiment/config/env/geniesim.yaml](examples/embodiment/config/env/geniesim.yaml)
- [examples/embodiment/config/env/robotwin_adjust_bottle.yaml](examples/embodiment/config/env/robotwin_adjust_bottle.yaml)
- [examples/embodiment/config/env/robotwin_beat_block_hammer.yaml](examples/embodiment/config/env/robotwin_beat_block_hammer.yaml)
- [examples/embodiment/config/env/robotwin_click_bell.yaml](examples/embodiment/config/env/robotwin_click_bell.yaml)
- [examples/embodiment/config/env/robotwin_handover_block.yaml](examples/embodiment/config/env/robotwin_handover_block.yaml)
- [examples/embodiment/config/env/robotwin_lift_pot.yaml](examples/embodiment/config/env/robotwin_lift_pot.yaml)
- [examples/embodiment/config/robotwin_adjust_bottle_dagger_openpi.yaml](examples/embodiment/config/robotwin_adjust_bottle_dagger_openpi.yaml)
- [examples/embodiment/config/robotwin_click_bell_grpo_lingbotvla.yaml](examples/embodiment/config/robotwin_click_bell_grpo_lingbotvla.yaml)
- [examples/embodiment/config/robotwin_place_shoe_grpo_lingbotvla.yaml](examples/embodiment/config/robotwin_place_shoe_grpo_lingbotvla.yaml)
- [rlinf/data/schema/embodied_trajectory.py](rlinf/data/schema/embodied_trajectory.py)
- [rlinf/envs/sim/behavior/behavior_env.py](rlinf/envs/sim/behavior/behavior_env.py)
- [rlinf/envs/sim/libero/libero_env.py](rlinf/envs/sim/libero/libero_env.py)
- [rlinf/envs/sim/robotwin/robotwin_env.py](rlinf/envs/sim/robotwin/robotwin_env.py)
- [rlinf/envs/utils.py](rlinf/envs/utils.py)

</details>



## Purpose and Scope

This document details RLinf's support for diverse environment types in the embodied AI domain, covering simulation environments, real-world robotic platforms, and learned world models. It explains the environment abstraction layer, vectorization infrastructure (`EnvWorker`), installation procedures, action preparation utilities, and integration specifics for environments including ManiSkill, LIBERO, BEHAVIOR, IsaacLab, Genesis, RoboCasa, MetaWorld, CALVIN, RoboTwin, EmbodiChain, Roboverse, and D4RL.

Sources: [docs/source-en/rst_source/examples/embodied/behavior.rst:10-13](), [rlinf/envs/venv/venv.py:83-191]()

---

## Supported Environments Overview

RLinf integrates diverse environments through a unified abstraction layer and vectorized runner architecture. Supported environments are managed via centralized installation scripts or container images [docs/source-en/rst_source/examples/embodied/behavior.rst:91-124]().

| Category | Environment | Description | Action Space | Source File / Implementation |
|----------|-------------|-------------|--------------|------------------------------|
| **Simulation** | ManiSkill | GPU-accelerated manipulation | 7-DOF continuous | `rlinf/envs/maniskill/maniskill_env.py:20-30`() |
| | LIBERO | Language-conditioned benchmarks | 7-DOF continuous | `rlinf/envs/sim/libero/libero_env.py:129-158`() |
| | BEHAVIOR-1K | Household tasks (IsaacSim/OmniGibson) | 23-DOF continuous | [examples/embodiment/config/env/behavior_r1pro.yaml:57-65]() |
| | IsaacLab | Physics simulation with massive parallelism | 7-DOF continuous | `rlinf/envs/sim/isaaclab/isaaclab_env.py:25-29`() |
| | Genesis | Physics simulation and multi-robot control | Continuous / Discrete | `rlinf/envs/sim/genesis/genesis_env.py:1-50`() |
| | RoboCasa | Kitchen manipulation benchmark | Continuous | `rlinf/envs/sim/robocasa/robocasa_env.py:1-50`() |
| | MetaWorld | 50 meta-learning manipulation tasks | 4-DOF continuous | `rlinf/envs/metaworld/metaworld_env.py:40-41`() |
| | CALVIN | Long-horizon language-conditioned tasks | 7-DOF continuous | `rlinf/envs/calvin/calvin_gym_env.py:25-26`() |
| | RoboTwin | Multi-task dual-arm manipulation platform | VLA-dependent continuous action chunks | [docs/source-en/rst_source/examples/embodied/robotwin.rst:104-106]() |
| | EmbodiChain | CartPole and chain-based tasks | 2-dim continuous | [docs/source-en/rst_source/examples/embodied/embodichain.rst:68-69]() |
| | Roboverse | Immersive embodied environments | Continuous | `rlinf/envs/sim/rover/rover_env.py:1-50`() |
| **Offline** | D4RL | Offline reinforcement learning datasets | Varies | `rlinf/data/datasets/d4rl.py:47-108`() |

Sources: [docs/source-en/rst_source/examples/embodied/behavior.rst:10-13](), [examples/embodiment/config/env/behavior_r1pro.yaml:57-65](), [rlinf/envs/maniskill/maniskill_env.py:20-30](), [rlinf/envs/sim/libero/libero_env.py:129-158](), [rlinf/envs/sim/isaaclab/isaaclab_env.py:25-29](), [docs/source-en/rst_source/examples/embodied/robotwin.rst:104-106](), [docs/source-en/rst_source/examples/embodied/embodichain.rst:68-69](), [rlinf/data/datasets/d4rl.py:47-108]()

---

## Environment Abstraction Layer & Vectorization

RLinf abstracts all environment types through an object-oriented factory pattern, standardized worker interfaces (`EnvWorker`), and specialized wrappers handling observation formatting, action chunking, and auto-reset behavior [rlinf/envs/venv/venv.py:83-191]().

### Environment Process and Class Mapping

Title: Environment Mapping Architecture
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL_Behav["BEHAVIOR-1K Household Tasks"]
        NL_Libero["LIBERO Benchmarks"]
        NL_Isaac["IsaacLab Franka Stack-Cube"]
        NL_Robo["RoboTwin Dual-Arm Manipulation"]
        NL_Embo["EmbodiChain CartPole"]
        NL_D4RL["D4RL Offline Trajectories"]
    end

    subgraph "Code_Entity_Space"
        BaseWorker["EnvWorker"]
        BehavProc["BehaviorProcess"]
        LiberoEnv["LiberoEnv"]
        IsaacEnv["IsaaclabBaseEnv"]
        RoboEnv["RoboTwinEnv"]
        EmboEnv["EmbodiChainEnv"]
        D4RLDataset["D4RLDataset"]
    end

    NL_Behav --> BehavProc
    NL_Libero --> LiberoEnv
    NL_Isaac --> IsaacEnv
    NL_Robo --> RoboEnv
    NL_Embo --> EmboEnv
    NL_D4RL --> D4RLDataset

    BehavProc --> BaseWorker
    LiberoEnv --> BaseWorker
    IsaacEnv --> BaseWorker
    RoboEnv --> BaseWorker
    EmboEnv --> BaseWorker
    D4RLDataset --> BaseWorker
```
Sources: [rlinf/envs/venv/venv.py:83-191](), [rlinf/envs/sim/behavior/behavior_env.py:60-98](), [rlinf/envs/sim/libero/libero_env.py:33-122](), [rlinf/envs/sim/isaaclab/isaaclab_env.py:25-29](), [rlinf/envs/sim/robotwin/robotwin_env.py:32-92](), [rlinf/envs/sim/embodichain/embodichain_env.py:20-30](), [rlinf/data/datasets/d4rl.py:47-108]()

**Key Implementation Classes:**
- `EnvWorker`: Abstract base class defined in `rlinf/envs/venv/venv.py:83-191` that establishes asynchronous or synchronous `send()`, `recv()`, `step()`, and `reset()` contracts.
- `LiberoEnv`: Wraps LIBERO benchmarks using `ReconfigureSubprocEnv` [rlinf/envs/sim/libero/venv.py:19-20]() to handle task switching. Supports variant routing via `get_libero_type` [rlinf/envs/sim/libero/libero_env.py:33](), [rlinf/envs/sim/libero/libero_env.py:79-122]().
- `BehaviorProcess`: Interfaces with OmniGibson/IsaacSim via a `@ray.remote` process [rlinf/envs/sim/behavior/behavior_env.py:60-61]() to isolate simulator state and handles cyclic garbage collection [rlinf/envs/sim/behavior/behavior_env.py:94-98]().
- `RoboTwinEnv`: Integrates the RoboTwin platform using its internal `VectorEnv` [rlinf/envs/sim/robotwin/robotwin_env.py:84-92]() and partitioned success seeds [rlinf/envs/sim/robotwin/seed_utils.py:26-38]().
- `IsaaclabBaseEnv`: Base class for IsaacLab integration, handling CUDA-resident tensors directly [rlinf/envs/sim/isaaclab/isaaclab_env.py:25-29]().
- `EmbodiChainEnv`: Wraps EmbodiChain tasks, loading Gym configurations from JSON files [rlinf/envs/sim/embodichain/embodichain_env.py:20-30]().
- `D4RLDataset`: Provides a `torch.utils.data.Dataset` interface for D4RL offline datasets, loading transitions and applying reward post-processing [rlinf/data/datasets/d4rl.py:47-108]().

Sources: [rlinf/envs/venv/venv.py:83-191](), [rlinf/envs/sim/libero/venv.py:19-20](), [rlinf/envs/sim/libero/libero_env.py:33-122](), [rlinf/envs/sim/behavior/behavior_env.py:60-98](), [rlinf/envs/sim/robotwin/robotwin_env.py:84-92](), [rlinf/envs/sim/robotwin/seed_utils.py:26-38](), [rlinf/envs/sim/isaaclab/isaaclab_env.py:25-29](), [rlinf/envs/sim/embodichain/embodichain_env.py:20-30](), [rlinf/data/datasets/d4rl.py:47-108]()

---

## Action Preparation, Observation Processing, and Data Flow

RLinf maps VLA model outputs (action chunks) and natural language task specifications to simulator APIs through dedicated preprocessing steps.

### Natural Language to Code Entity Space Association

Title: Data Flow and Execution Pipeline
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        TaskDesc["Task Instructions and Prompts"]
    end

    subgraph "Code_Entity_Space"
        VLA["VLA Policy Model"]
        ChunkGen["generate_action_chunks"]
        PrepFunc["prepare_actions_for_env"]
        VEnv["VectorEnvironment step"]
        EnvTransition["EnvTransition Output"]
        TrajectoryCollector["TrajectoryCollector"]
    end

    TaskDesc --> VLA
    VLA --> ChunkGen
    ChunkGen --> PrepFunc
    PrepFunc --> VEnv
    VEnv --> EnvTransition
    EnvTransition --> TrajectoryCollector
```
Sources: [rlinf/envs/sim/libero/libero_env.py:129-178](), [rlinf/envs/maniskill/maniskill_env.py:47-77](), [rlinf/envs/sim/behavior/behavior_env.py:60-141](), [rlinf/envs/sim/robotwin/robotwin_env.py:32-92](), [rlinf/data/schema/embodied_types.py:137-160](), [rlinf/data/schema/embodied_trajectory.py:185-190]()

### Environment-Specific Observation Processing

- **ManiSkill**: Extracts RGB images from `sensor_data` and robot proprioception with `simple`, `raw`, and `default` wrapping options [rlinf/envs/maniskill/maniskill_env.py:149-193]().
- **LIBERO**: Handles wrist camera views (`robot0_eye_in_hand_image`) and BDDL language goal parsing [rlinf/envs/sim/libero/libero_env.py:63-76](), [rlinf/envs/sim/libero/venv.py:78]().
- **RoboTwin**: Performs center cropping on head and wrist images to match model input resolutions [rlinf/envs/sim/robotwin/robotwin_env.py:155-203]().
- **BEHAVIOR**: Uses specialized wrappers like `RGBWrapper` [rlinf/envs/sim/behavior/utils.py:118-121]() to process head and wrist camera RGB data [docs/source-en/rst_source/examples/embodied/behavior.rst:68-70]().
- **IsaacLab**: Observations include RGB from third-person and wrist cameras, plus robot proprioception [docs/source-en/rst_source/examples/embodied/isaaclab.rst:70-72]().
- **EmbodiChain**: Constructs state tensors from keys such as `["qpos", "qvel", "qf"]` defined in configuration [examples/embodiment/config/env/embodichain_cart_pole.yaml:8]().
- **D4RL**: Observations are directly loaded as `numpy.ndarray` and converted to `torch.Tensor` for dataset access [rlinf/data/datasets/d4rl.py:93-96](), [rlinf/data/datasets/d4rl.py:122-129]().

Sources: [rlinf/envs/maniskill/maniskill_env.py:149-193](), [rlinf/envs/sim/libero/libero_env.py:63-76](), [rlinf/envs/sim/libero/venv.py:78](), [rlinf/envs/sim/robotwin/robotwin_env.py:155-203](), [rlinf/envs/sim/behavior/utils.py:118-136](), [docs/source-en/rst_source/examples/embodied/behavior.rst:68-70](), [docs/source-en/rst_source/examples/embodied/isaaclab.rst:70-72](), [examples/embodiment/config/env/embodichain_cart_pole.yaml:8](), [rlinf/data/datasets/d4rl.py:93-96](), [rlinf/data/datasets/d4rl.py:122-129]()

---

## Installation and Environment-Specific Setup

RLinf uses modular installation scripts supporting custom environments and container bundles [docs/source-en/rst_source/examples/embodied/behavior.rst:91-124]().

### Setup Requirements and Environment Variables

| Environment | Primary Dependencies | Key Environment Variables / Setup |
|-------------|----------------------|-----------------------------------|
| **BEHAVIOR** | Isaac Sim 4.5, OmniGibson | `OMNIGIBSON_DATA_PATH`, `ISAAC_PATH` [docs/source-en/rst_source/examples/embodied/behavior.rst:132-146]() |
| **LIBERO** | `libero`, `robosuite` | `LIBERO_TYPE` (pro/plus/standard) [rlinf/envs/sim/libero/libero_env.py:79-84]() |
| **IsaacLab** | Isaac Sim 5.1.0, `isaaclab` | `AppLauncher(headless=True)` [rlinf/envs/sim/isaaclab/isaaclab_env.py:25-29](), `source ./setup_conda_env.sh` [docs/source-en/rst_source/examples/embodied/isaaclab.rst:137-141]() |
| **RoboTwin** | `robotwin` | `ROBOTWIN_PATH`, `ROBOT_PLATFORM=ALOHA` [docs/source-en/rst_source/evaluations/guides/robotwin.rst:43-44]() |
| **EmbodiChain** | `embodichain`, `dexsim` | `EMBODICHAIN_PATH`, `EMBODICHAIN_DATA_ROOT` [docs/source-en/rst_source/examples/embodied/embodichain.rst:121-128]() |
| **D4RL** | `d4rl`, `gym` | No specific environment variables; requires `d4rl` and `gym` Python packages [rlinf/data/datasets/d4rl.py:29-37]() |

**BEHAVIOR Integration Details:**
- **Renderer Settings**: RLinf overrides renderer settings via `apply_runtime_renderer_settings` to set texture streaming memory budgets [rlinf/envs/sim/behavior/utils.py:104-114]().
- **Cyclic GC**: Explicitly enables cyclic GC (`gc.enable()`) because Isaac Sim's startup disables it, preventing memory leaks in OmniGibson objects [rlinf/envs/sim/behavior/behavior_env.py:94-98]().
- **Wrapper Patching**: `patch_omnigibson_wrapper_reset_signature` ensures the `EnvironmentWrapper` handles modern `reset` keyword arguments [rlinf/envs/sim/behavior/utils.py:157-176]().

Sources: [docs/source-en/rst_source/examples/embodied/behavior.rst:132-152](), [rlinf/envs/sim/behavior/behavior_env.py:94-98](), [rlinf/envs/sim/behavior/utils.py:104-176](), [docs/source-en/rst_source/examples/embodied/isaaclab.rst:137-141](), [docs/source-en/rst_source/examples/embodied/embodichain.rst:121-128](), [rlinf/envs/sim/libero/libero_env.py:79-84](), [rlinf/data/datasets/d4rl.py:29-37]()

---

## Advanced Offloading and Performance Optimization

To handle memory-intensive environments, RLinf supports offloading environment states, shared memory arrays (`ShArray`), and intermediate observations.

### Environment Offloading (ManiSkill)
The `EnvOffloadMixin` and `_ManiskillEnvCore` implement `get_state()` and `load_state()` to serialize PhysX and simulator state into bytes [rlinf/envs/maniskill/maniskill_offload_env.py:31-70](). This includes:
- CUDA articulation link data (`qpos`, `qvel`, `target_qpos`) and rigid body states [rlinf/envs/maniskill/maniskill_offload_env.py:60-69]().
- RNG states for reproducibility across `_main_rng` and `_episode_rng` [rlinf/envs/maniskill/maniskill_offload_env.py:42-53]().

### Throughput Optimization (BEHAVIOR & RoboTwin)
- **Observation Skipping**: The `skip_intermediate_renders` configuration allows the simulator to skip rendering for all but the last step in an action chunk to accelerate rollout generation [examples/embodiment/config/env/behavior_r1pro.yaml:12-14](). For RoboTwin, `skip_intermediate_renders: False` is often required for online LeRobot data collection [examples/embodiment/config/env/robotwin_pick_dual_bottles.yaml:1-40]().
- **Shared Memory Communication**: Leverages `ShArray` wrapper over multiprocessing arrays (`multiprocessing.Array`) to eliminate overhead during tensor exchanges between vector subprocesses [rlinf/envs/venv/venv.py:192-209]().

Sources: [rlinf/envs/maniskill/maniskill_offload_env.py:31-91](), [examples/embodiment/config/env/behavior_r1pro.yaml:12-14](), [examples/embodiment/config/env/robotwin_pick_dual_bottles.yaml:1-40](), [rlinf/envs/venv/venv.py:192-209]()

---

## Configuration and Launching

Environments are configured using Hydra YAML files and searchpath resolutions.

### Key Configuration Parameters (`behavior_r1pro.yaml`)
- `auto_reset`: Controls automatic environment resetting upon episode termination [examples/embodiment/config/env/behavior_r1pro.yaml:3]().
- `num_env_subprocess`: Number of parallel environments running within each worker process [examples/embodiment/config/env/behavior_r1pro.yaml:14]().
- `video_cfg`: Specifies recording frequency, video base directory, and codec options [examples/embodiment/config/env/behavior_r1pro.yaml:16-20]().
- `omni_config`: BEHAVIOR-1K specific configurations for the OmniGibson environment, including robot type (`R1Pro`), action space (`continuous`), observation modalities (`rgb`, `proprio`), and task details (`BehaviorTask`, `activity_name`, `instance_resample_mode`) [examples/embodiment/config/env/behavior_r1pro.yaml:27-160]().

### Success Seed Partitioning
For distributed evaluations and training runs in RoboTwin, RLinf partitions success seeds across workers to ensure diverse data coverage and avoid overlapping evaluation trajectories [rlinf/envs/sim/robotwin/seed_utils.py:26-38]().

Sources: [examples/embodiment/config/env/behavior_r1pro.yaml:3-20](), [examples/embodiment/config/env/behavior_r1pro.yaml:27-160](), [rlinf/envs/sim/robotwin/seed_utils.py:26-38]()

---

# Page: Rollout Workers

# Rollout Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/embodied-e2e-tests.yml](.github/workflows/embodied-e2e-tests.yml)
- [docs/source-en/rst_source/examples/embodied/gr00t.rst](docs/source-en/rst_source/examples/embodied/gr00t.rst)
- [docs/source-zh/rst_source/examples/embodied/gr00t.rst](docs/source-zh/rst_source/examples/embodied/gr00t.rst)
- [requirements/install.sh](requirements/install.sh)
- [rlinf/models/embodiment/gr00t/gr00t_n1d7/__init__.py](rlinf/models/embodiment/gr00t/gr00t_n1d7/__init__.py)
- [rlinf/models/embodiment/gr00t/gr00t_n1d7/gr00t_action_model.py](rlinf/models/embodiment/gr00t/gr00t_n1d7/gr00t_action_model.py)
- [rlinf/workers/rollout/hf/huggingface_worker.py](rlinf/workers/rollout/hf/huggingface_worker.py)
- [tests/unit_tests/test_models.py](tests/unit_tests/test_models.py)
- [tests/unit_tests/test_utils.py](tests/unit_tests/test_utils.py)

</details>



Rollout workers handle policy inference during embodied and agentic reinforcement learning training loops. They accept observation outputs from environment workers, execute policy models to generate actions, and emit rollout trajectories containing transitions, logprobs, and values needed by training workers.

**Scope**: This page details the rollout worker architecture implemented via `MultiStepRolloutWorker` and `AsyncMultiStepRolloutWorker`, covering action generation, inference optimization, decoupled execution modes, pipeline parallelism, and weight synchronization.

---

## System Position and Data Flow

Rollout workers operate between environment simulation and policy optimization. The following diagram illustrates their interactions across distributed channels and runners.

### Rollout Data Flow and Code Mapping
```mermaid
graph LR
    EnvWorker["EnvWorker<br/>(rlinf/workers/env/env_worker.py)"]
    AsyncMultiStepRolloutWorker["AsyncMultiStepRolloutWorker<br/>(rlinf/workers/rollout/hf/async_huggingface_worker.py)"]
    AsyncEmbodiedRunner["AsyncEmbodiedRunner<br/>(rlinf/runners/async_embodied_runner.py)"]
    
    EnvWorker -->|"EnvOutput"| AsyncMultiStepRolloutWorker
    AsyncMultiStepRolloutWorker -->|"Actions"| EnvWorker
    AsyncMultiStepRolloutWorker -->|"RolloutResult"| AsyncEmbodiedRunner
    AsyncEmbodiedRunner -->|"Model Weights via WeightSyncer"| AsyncMultiStepRolloutWorker
```
Sources: [.github/workflows/embodied-e2e-tests.yml:38-53](), [rlinf/workers/rollout/hf/huggingface_worker.py:49-167]()

---

## Core Implementation Classes

The rollout worker implementation spans base multi-step trajectory collection and asynchronous task wrappers.

### Class Hierarchy and Code Entity Map
```mermaid
classDiagram
    class Worker {
        <<abstract>>
        +_rank: int
        +_world_size: int
        +init_worker()
    }
    
    class MultiStepRolloutWorker {
        +cfg: DictConfig
        +hf_model: BasePolicy
        +version: int
        +predict()
        +generate_one_epoch()
    }

    class AsyncMultiStepRolloutWorker {
        +_generate_task: asyncio.Task
        +_evaluate_task: asyncio.Task
        +staleness_threshold: int
        +generate()
        +wait_if_stale()
        +ensure_evaluate_service()
    }
    
    Worker <|-- MultiStepRolloutWorker
    MultiStepRolloutWorker <|-- AsyncMultiStepRolloutWorker
```
Sources: [rlinf/workers/rollout/hf/huggingface_worker.py:49-167]()

### Key Classes and Roles
- **`MultiStepRolloutWorker`**: Defined in [rlinf/workers/rollout/hf/huggingface_worker.py:49](), this class manages multi-step environment rollout epochs, policy initialization from `BasePolicy` [rlinf/workers/rollout/hf/huggingface_worker.py:162](), and chunked action prediction. It supports both training and evaluation modes [rlinf/workers/rollout/hf/huggingface_worker.py:56-80]().
- **`AsyncMultiStepRolloutWorker`**: Implements asynchronous event loops for generation, staleness checks, and persistent decoupled evaluation services as validated in asynchronous end-to-end test pipelines [.github/workflows/embodied-e2e-tests.yml:38-53]().

Sources: [rlinf/workers/rollout/hf/huggingface_worker.py:49-167](), [.github/workflows/embodied-e2e-tests.yml:38-53]()

---

## Asynchronous Execution and Decoupled Mode

`AsyncMultiStepRolloutWorker` enables decoupling between environment simulation and actor weight updates. Decoupled modes with real simulator delays are actively exercised in testing suites [.github/workflows/embodied-e2e-tests.yml:46-53]().

- **Staleness Management**: Controlled via `cfg.algorithm.staleness_threshold`. The worker evaluates finished episodes against allowed rollout capacity to prevent the rollout worker from generating data too far ahead of the actor's training progress.
- **Background Weight Synchronization**: When asynchronous weight synchronization is enabled in the actor configuration, parameter updates are polled and applied asynchronously without halting the inference loop. This allows for continuous data generation while the actor is training.
- **Decoupled Evaluation**: Manages background consumer tasks to process validation requests independently of training rollout steps [.github/workflows/embodied-e2e-tests.yml:54-61](). This ensures that evaluation can run without interfering with the main training loop.

Sources: [.github/workflows/embodied-e2e-tests.yml:38-61](), [rlinf/workers/rollout/hf/huggingface_worker.py:130-141]()

---

## Weight Synchronization Integration

Rollout workers refresh policy weights from actors using the `WeightSyncer` utility [rlinf/workers/rollout/hf/huggingface_worker.py:138](). This ensures that the rollout policy is always up-to-date with the latest trained weights from the actor.

### Weight Sync Lifecycle
```mermaid
sequenceDiagram
    participant Actor as FSDPActor
    participant Runner as AsyncEmbodiedRunner
    participant Rollout as AsyncMultiStepRolloutWorker
    
    Actor->>Runner: Training Step Complete
    Runner->>Rollout: Trigger Weight Sync (update_rollout_weights)
    Rollout->>Rollout: Receive and Apply Actor Weights
    Note over Rollout: WeightSyncer updates local weights
    Rollout->>Rollout: Increment version
```
Sources: [rlinf/workers/rollout/hf/huggingface_worker.py:127-140]()

---

## Inference Optimizations

Rollout workers incorporate multiple techniques to optimize generation throughput and memory utilization:
- **CUDA Graphs**: Enabled via `cfg.rollout.enable_cuda_graph` to capture execution graphs and eliminate kernel launch overhead during repeated action chunks [rlinf/workers/rollout/hf/huggingface_worker.py:111](). This is particularly beneficial for models with static graph structures.
- **Parameter Offloading**: Supported through `cfg.rollout.enable_offload` to transfer model weights to CPU memory during idle cycles, freeing device memory for high-density simulation [rlinf/workers/rollout/hf/huggingface_worker.py:67]().
- **Observation Compression**: Utilizes compression helpers over environment channels to reduce bandwidth saturation when transmitting multimodal observations [rlinf/workers/rollout/hf/huggingface_worker.py:44]().

Sources: [rlinf/workers/rollout/hf/huggingface_worker.py:44-112]()

---

# Page: VLA Models and Architectures

# VLA Models and Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/agentic/wideseek_r1/tools.rst](docs/source-en/rst_source/examples/agentic/wideseek_r1/tools.rst)
- [docs/source-en/rst_source/examples/embodied/gr00t.rst](docs/source-en/rst_source/examples/embodied/gr00t.rst)
- [docs/source-en/rst_source/examples/embodied/molmoact2.rst](docs/source-en/rst_source/examples/embodied/molmoact2.rst)
- [docs/source-en/rst_source/examples/embodied/sft_vlm.rst](docs/source-en/rst_source/examples/embodied/sft_vlm.rst)
- [docs/source-en/rst_source/examples/embodied/yam_index.rst](docs/source-en/rst_source/examples/embodied/yam_index.rst)
- [docs/source-en/rst_source/examples/embodied/yam_openpi.rst](docs/source-en/rst_source/examples/embodied/yam_openpi.rst)
- [docs/source-zh/rst_source/examples/agentic/wideseek_r1/tools.rst](docs/source-zh/rst_source/examples/agentic/wideseek_r1/tools.rst)
- [docs/source-zh/rst_source/examples/embodied/gr00t.rst](docs/source-zh/rst_source/examples/embodied/gr00t.rst)
- [docs/source-zh/rst_source/examples/embodied/molmoact2.rst](docs/source-zh/rst_source/examples/embodied/molmoact2.rst)
- [docs/source-zh/rst_source/examples/embodied/sft_vlm.rst](docs/source-zh/rst_source/examples/embodied/sft_vlm.rst)
- [docs/source-zh/rst_source/examples/embodied/yam_index.rst](docs/source-zh/rst_source/examples/embodied/yam_index.rst)
- [docs/source-zh/rst_source/examples/embodied/yam_openpi.rst](docs/source-zh/rst_source/examples/embodied/yam_openpi.rst)
- [evaluations/libero/libero_spatial_eval_pi05_RTC.yaml](evaluations/libero/libero_spatial_eval_pi05_RTC.yaml)
- [evaluations/realworld/realworld_dual_yam_openpi_pi05_eval.yaml](evaluations/realworld/realworld_dual_yam_openpi_pi05_eval.yaml)
- [evaluations/realworld/realworld_pnp_eval_pi05_sft_RTC.yaml](evaluations/realworld/realworld_pnp_eval_pi05_sft_RTC.yaml)
- [examples/sft/config/realworld_dual_yam_sft_openpi_pi05.yaml](examples/sft/config/realworld_dual_yam_sft_openpi_pi05.yaml)
- [rlinf/models/embodiment/gr00t/gr00t_n1d7/__init__.py](rlinf/models/embodiment/gr00t/gr00t_n1d7/__init__.py)
- [rlinf/models/embodiment/gr00t/gr00t_n1d7/gr00t_action_model.py](rlinf/models/embodiment/gr00t/gr00t_n1d7/gr00t_action_model.py)
- [rlinf/models/embodiment/openpi/dataconfig/__init__.py](rlinf/models/embodiment/openpi/dataconfig/__init__.py)
- [rlinf/models/embodiment/openpi/modules/model.py](rlinf/models/embodiment/openpi/modules/model.py)
- [rlinf/models/embodiment/openpi/policies/aloha_policy.py](rlinf/models/embodiment/openpi/policies/aloha_policy.py)
- [rlinf/workers/sft/fsdp_vla_sft_worker.py](rlinf/workers/sft/fsdp_vla_sft_worker.py)
- [tests/unit_tests/test_models.py](tests/unit_tests/test_models.py)

</details>



This page documents the Vision-Language-Action (VLA) model layer and policy architectures within the Embodied RL domain of RLinf. It covers the `BasePolicy` abstraction, model registry, and supported families including **OpenVLA(-OFT)**, **OpenPI (Pi0/Pi0.5)**, **GR00T (N1.5, N1.6, N1.7)**, **LingBotVLA**, **DexBotic**, **DreamZero**, **StarVLA**, **MolmoAct2**, **CNN/MLP policies**, and **Real-Time Correction (RTC)** guidance.

---

## Overview and Model Registry

All VLA and policy models in RLinf adhere to the `BasePolicy` abstract base class [rlinf/models/embodiment/base_policy.py:24-38](). Models are instantiated dynamically through factory methods that map the configuration's `model_type` string to concrete implementation classes.

During rollout, the rollout worker queries `predict_action_batch` to produce action chunks. During training, the model manager wraps the policy for distributed gradient updates and calls `model.forward` to compute log-probabilities, values, or policy losses [rlinf/models/embodiment/openpi/__init__.py:34-35]().

| `model_type` | Implementation Class | Primary File |
| :--- | :--- | :--- |
| `openpi` | `Pi0` (or `Pi0Eval`, `Pi0RL`) | [rlinf/models/embodiment/openpi/__init__.py:47]() |
| `gr00t` | `Gr00tN1d5ActionModel`, `Gr00tN1d6ActionModel`, `GR00T_N1_7_ForRLActionPrediction` | [rlinf/models/embodiment/gr00t/gr00t_n1d5/gr00t_action_model.py:47](), [rlinf/models/embodiment/gr00t/gr00t_n1d6/gr00t_action_model.py:56](), [rlinf/models/embodiment/gr00t/gr00t_n1d7/gr00t_action_model.py:194]() |
| `dexbotic` | `DexBoticPiPolicy` | [rlinf/models/embodiment/dexbotic_pi/dexbotic_pi_policy.py:35]() |
| `dreamzero` | `DreamZeroPolicy` | [rlinf/models/embodiment/cosmos3/cosmos3_policy.py:32]() |
| `lingbotvla` | `LingbotvlaActionModel` | [rlinf/models/embodiment/lingbotvla/lingbotvla_action_model.py:77]() |
| `starvla` | `StarVlaActionModel` | [rlinf/models/embodiment/starvla/starvla_action_model.py:35]() |
| `cnn_policy` | `CNNPolicy` | [rlinf/models/embodiment/cnn_policy/cnn_policy.py:80]() |
| `mlp_policy` | `MLPPolicy` | [rlinf/models/embodiment/mlp_policy/mlp_policy.py:35]() |

### Diagram: BasePolicy Hierarchy and Component Relationships

Title: BasePolicy Class Hierarchy

```mermaid
classDiagram
    class BasePolicy {
        <<abstract>>
        +"predict_action_batch(env_obs, **kwargs)"*
        +"forward(forward_type, **kwargs)"*
    }

    class Pi0 {
        +"Pi0Config config"
        +"ValueHead value_head"
        +"ExploreNoiseNet noise_head"
        +"sample_actions()"
        +"sac_forward()"
    }

    class GR00T_N1_7_ForRLActionPrediction {
        +"Gr00tN1d7Config config"
        +"ValueHead value_head"
        +"ExploreNoiseNet reinflow_explore_noise_net"
        +"sample_mean_var_val()"
    }

    class DexBoticPiPolicy {
        +"DexBoticPiConfig config"
        +"ValueHead value_head"
        +"ExploreNoiseNet noise_net"
        +"forward()"
    }

    class DreamZeroPolicy {
        +"DreamZeroConfig config"
        +"apply(batch)"
        +"unapply(batch)"
        +"gradient_checkpointing_enable()"
    }

    class LingbotvlaActionModel {
        +"LingbotVlaPolicy model"
        +"ValueHead value_head"
        +"ExploreNoiseNet noise_head"
        +"forward()"
    }

    class CNNPolicy {
        +"CNNConfig cfg"
        +"ResNetEncoder encoders"
        +"ValueHead value_head"
        +"MultiQHead q_head"
        +"forward()"
    }

    BasePolicy <|-- Pi0
    BasePolicy <|-- GR00T_N1_7_ForRLActionPrediction
    BasePolicy <|-- DexBoticPiPolicy
    BasePolicy <|-- DreamZeroPolicy
    BasePolicy <|-- LingbotvlaActionModel
    BasePolicy <|-- CNNPolicy
    
    Pi0 o-- ValueHead
    GR00T_N1_7_ForRLActionPrediction o-- ValueHead
    DexBoticPiPolicy o-- ValueHead
    LingbotvlaActionModel o-- ValueHead
    CNNPolicy o-- ValueHead
    CNNPolicy o-- MultiQHead
```

Sources: [rlinf/models/embodiment/base_policy.py:24-38](), [rlinf/models/embodiment/openpi/__init__.py:47](), [rlinf/models/embodiment/gr00t/gr00t_n1d7/gr00t_action_model.py:194](), [rlinf/models/embodiment/dexbotic_pi/dexbotic_pi_policy.py:35](), [rlinf/models/embodiment/cosmos3/cosmos3_policy.py:32](), [rlinf/models/embodiment/lingbotvla/lingbotvla_action_model.py:77](), [rlinf/models/embodiment/cnn_policy/cnn_policy.py:80]()

---

## OpenPI (Pi0 & Pi0.5) Architecture & DSRL

The Pi0 architecture is a flow-matching diffusion policy built on PaliGemma or Gemma text-vision backbones. RLinf extends it with RL heads for value estimation and noise exploration. **Pi0.5** introduces structural updates (such as the `pi05` flag [rlinf/models/embodiment/openpi/__init__.py:53]()) and variant-specific projection dimensions. The `get_model` function in `rlinf.models.embodiment.openpi` loads either `model.safetensors` or FSDP `full_weights.pt` checkpoints [rlinf/models/embodiment/openpi/__init__.py:34-42]().

### Configuration and DSRL
`Pi0Config` defines parameters for diffusion scheduling (`noise_method` supporting `flow_ode`, `flow_sde`, `flow_noise`, `flow_cps`), action chunking, and critic alignment [rlinf/models/embodiment/openpi/__init__.py:86-104](). When using DSRL (Diffusion-guided Soft RL), SAC-style off-policy critics integrate with the diffusion backbone using auxiliary encoders like `CompactStateEncoder` and `LightweightImageEncoder64`.

### Diagram: Natural Language Space to Code Entities (OpenPi DSRL)

Title: Natural Language and Observation Mapping to OpenPi Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageAndObservationSpace"
        IMG["env_obs_main_images"]
        STATE["env_obs_states"]
        PROMPT["env_obs_prompt"]
    end

    subgraph "CodeEntityEncoders"
        IE["LightweightImageEncoder64"]
        SE["CompactStateEncoder"]
    end

    subgraph "CodeEntityHeads"
        GP["GaussianPolicy"]
        MQH["CompactMultiQHead"]
    end

    IMG --> IE
    STATE --> SE
    IE --> GP
    SE --> GP
    IE --> MQH
    SE --> MQH
    GP -->|"noise_actions"| DIFF["Pi0"]
    DIFF -->|"real_actions"| ENV["Environment"]
    DIFF -->|"noise_actions"| MQH
```

Sources: [rlinf/models/embodiment/openpi/__init__.py:34-140]()

---

## OpenVLA and OpenVLA-OFT

OpenVLA models use Prismatic VLM backbones (Llama or Damba) for vision-language-action prediction. **OpenVLA-OFT** applies Orthogonal Fine-Tuning to allow parameter-efficient adaptation during online reinforcement learning and policy distillation workflows like **OPD** (Online Policy Distillation).

Sources: [docs/source-zh/rst_source/examples/methods_index.rst:80-88]()

---

## DreamZero Architecture

DreamZero integrates learned world models with VLA policies using the **WAN** video diffusion backbone. `DreamZeroPolicy` composes an `IdentityBackbone` with a `WANPolicyHead` [rlinf/models/embodiment/cosmos3/cosmos3_policy.py:32-33]().

### Modality Transformation Pipeline
1. **Observation Conversion**: Mappings parse environment dictionaries into standard keys (`video.image`, `state.state`) [rlinf/models/embodiment/cosmos3/cosmos3_policy.py:93-95]().
2. **DreamTransform**: Pads states and actions to fixed dimensions (`max_state_dim`, `max_action_dim`, typically 32) [rlinf/models/embodiment/cosmos3/cosmos3_policy.py:107-110]().
3. **Action Unnormalization**: Slices outputs back to the task's active degrees of freedom using `metadata.json` [rlinf/models/embodiment/cosmos3/cosmos3_policy.py:129-136]().

Sources: [rlinf/models/embodiment/cosmos3/cosmos3_policy.py:24-149]()

---

## LingBotVLA and GR00T Models

### LingBotVLA
LingBotVLA is a Qwen2.5-VL-based VLA model that autoregressively generates continuous action chunks. It integrates `ValueHead` for advantage estimation and `ExploreNoiseNet` for exploration noise [rlinf/models/embodiment/lingbotvla/lingbotvla_action_model.py:77-230]().

### GR00T Models
RLinf supports NVIDIA GR00T foundation models (N1.5, N1.6, N1.7). The `GR00T_N1_7_ForRLActionPrediction` class handles action velocity prediction, and can incorporate `ValueHead` and `ExploreNoiseNet` [rlinf/models/embodiment/gr00t/gr00t_n1d7/__init__.py:23-109](), [rlinf/models/embodiment/gr00t/gr00t_n1d7/gr00t_action_model.py:194-258](). For GR00T N1.7, `redirect_qwen3_backbone_to_local` redirects Qwen3VL backbone weights offline [rlinf/models/embodiment/gr00t/gr00t_n1d7/gr00t_action_model.py:48-86]().

GR00T models also define embodiment tags mapping specific robot types (`LIBERO_FRANKA`, `ISAACLAB_FRANKA`, etc.) to internal projector indices [rlinf/models/embodiment/gr00t/gr00t_n1d7/__init__.py:58-76](). Observation and action conversions are handled by `simulation_io.py`, which adapts environment observations to GR00T's expected format and converts GR00T's action outputs back to environment-compatible actions [rlinf/models/embodiment/gr00t/simulation_io.py:20-168]().

Sources: [rlinf/models/embodiment/lingbotvla/lingbotvla_action_model.py:77-230](), [rlinf/models/embodiment/gr00t/gr00t_n1d7/__init__.py:23-109](), [rlinf/models/embodiment/gr00t/gr00t_n1d7/gr00t_action_model.py:48-192]()

---

## StarVLA and DexBotic

### StarVLA
StarVLA (`StarVlaActionModel`) integrates orthogonal fine-tuning and action chunking over spatial manipulation tasks [docs/source-en/rst_source/examples/embodied/starvla.rst:8-13](). It processes `main_images`, `states`, and `task_descriptions` to output chunked action tensors `[B, T, D_action]` [docs/source-en/rst_source/examples/embodied/starvla.rst:88-106]().

### DexBotic
DexBotic (`DexBoticPiPolicy`) provides domain adapters for dexterous hand-arm tasks, supporting `add_value_head` and `noise_method` parameters for reinforcement learning [rlinf/models/embodiment/dexbotic_pi/dexbotic_pi_policy.py:35]().

Sources: [docs/source-en/rst_source/examples/embodied/starvla.rst:1-106](), [rlinf/models/embodiment/dexbotic_pi/dexbotic_pi_policy.py:35-50]()

---

## MolmoAct2 Evaluation

MolmoAct2 is an open vision-language-action model served through a LeRobot inference wrapper with a flow-matching action expert [docs/source-en/rst_source/examples/embodied/molmoact2.rst:4-7](). In RLinf, MolmoAct2 integration is strictly **evaluation-only** across LIBERO benchmark suites (`libero_spatial`, `libero_object`, `libero_goal`, `libero_10`) [docs/source-en/rst_source/examples/embodied/molmoact2.rst:8-72](). It processes multi-view camera inputs (`main_images`, `wrist_images`) and robot states to output 7-DoF continuous actions [docs/source-en/rst_source/examples/embodied/molmoact2.rst:83-88]().

Sources: [docs/source-en/rst_source/examples/embodied/molmoact2.rst:1-180]()

---

## CNN/MLP Policies and Other Variants

### CNNPolicy
`CNNPolicy` [rlinf/models/embodiment/cnn_policy/cnn_policy.py:80]() utilizes `ResNetEncoder` for low-dimensional image-based controls, supporting `ValueHead` and `MultiQHead` integration [rlinf/models/embodiment/cnn_policy/cnn_policy.py:98-152]().

### MLPPolicy
`MLPPolicy` [rlinf/models/embodiment/mlp_policy/mlp_policy.py:35]() provides a lightweight multi-layer perceptron policy for state-based reinforcement learning tasks.

Sources: [rlinf/models/embodiment/cnn_policy/cnn_policy.py:80-173](), [rlinf/models/embodiment/mlp_policy/mlp_policy.py:35-100]()

---

## Real-Time Correction (RTC) Guidance

Real-Time Correction (`rtc_enabled`) ensures temporal consistency between newly sampled action chunks and unexecuted tail actions during real-world replanning [evaluations/realworld/realworld_pnp_eval_pi05_sft_RTC.yaml:43-47](). `Pi0` and `Pi05` configure RTC through `rtc_enabled`, `rtc_guidance_mode`, and `rtc_guidance_clip` [evaluations/realworld/realworld_pnp_eval_pi05_sft_RTC.yaml:191-193](). Example configurations for RTC can be found in `evaluations/realworld/realworld_pnp_eval_pi05_sft_RTC.yaml` [evaluations/realworld/realworld_pnp_eval_pi05_sft_RTC.yaml:43-47]() and `evaluations/libero/libero_spatial_eval_pi05_RTC.yaml` [evaluations/libero/libero_spatial_eval_pi05_RTC.yaml:25-31]().

Sources: [evaluations/realworld/realworld_pnp_eval_pi05_sft_RTC.yaml:43-193](), [evaluations/libero/libero_spatial_eval_pi05_RTC.yaml:25-31]()

---

## OpenPi Data Configuration Pipeline

OpenPi uses modular configuration objects (`DataConfig`, `TrainConfig`) to handle modality transforms and normalization statistics across simulated environments like ManiSkill and LIBERO [rlinf/models/embodiment/openpi/dataconfig/__init__.py:25-29]().

### Diagram: Natural Language Space to Data Config Entities

Title: Natural Language and Task Prompt Mapping to OpenPi Dataconfig Entities

```mermaid
graph TD
    subgraph "NaturalLanguageAndObservationSpace"
        RAW_OBS["EnvOutput_obs"]
        RAW_TASK["EnvOutput_obs_task_descriptions"]
    end

    subgraph "CodeEntityDataConfig"
        LDC["LeRobotLiberoDataConfig"]
        MDC["LeRobotManiSkillDataConfig"]
        TC["TrainConfig"]
    end

    subgraph "CodeEntityTransforms"
        INJ["InjectDefaultPrompt"]
        NORM["Normalize_norm_stats"]
        UNNORM["Unnormalize_norm_stats"]
    end

    RAW_OBS --> LDC
    RAW_OBS --> MDC
    RAW_TASK --> INJ
    LDC --> TC
    MDC --> TC
    TC -->|"norm_stats"| NORM
    TC -->|"norm_stats"| UNNORM
    NORM -->|"normalized_input"| MODEL["Pi0"]
    MODEL -->|"raw_action"| UNNORM
```

Sources: [rlinf/models/embodiment/openpi/dataconfig/__init__.py:25-240](), [rlinf/models/embodiment/openpi/__init__.py:94-134]()

---

## SFT and Training Workers

Training workflows are coordinated by dedicated worker classes:
* **FSDPVlaSftWorker**: Wraps VLA models for distributed supervised fine-tuning across OpenPi, LingBotVLA, and DreamZero [rlinf/workers/sft/fsdp_vla_sft_worker.py:27-83]().
* **Loss Computation**: Executes `model(forward_type=ForwardType.SFT, data=batch)` to compute cross-entropy or regression losses [rlinf/workers/sft/fsdp_vla_sft_worker.py:88-107]().

Sources: [rlinf/workers/sft/fsdp_vla_sft_worker.py:27-107]()

---

# Page: PPO and GRPO for Embodied AI

# PPO and GRPO for Embodied AI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/reference/algorithms/ppo.rst](docs/source-en/rst_source/reference/algorithms/ppo.rst)
- [docs/source-en/rst_source/reference/algorithms/reinforce.rst](docs/source-en/rst_source/reference/algorithms/reinforce.rst)
- [docs/source-zh/rst_source/reference/algorithms/ppo.rst](docs/source-zh/rst_source/reference/algorithms/ppo.rst)
- [docs/source-zh/rst_source/reference/algorithms/reinforce.rst](docs/source-zh/rst_source/reference/algorithms/reinforce.rst)
- [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml](examples/agent/searchr1/config/train_qwen2.5_ppo.yaml)
- [examples/agent/searchr1/run_train.sh](examples/agent/searchr1/run_train.sh)
- [rlinf/algorithms/advantages.py](rlinf/algorithms/advantages.py)
- [rlinf/algorithms/utils.py](rlinf/algorithms/utils.py)

</details>



This page covers the implementation details of Proximal Policy Optimization (PPO) and Group Relative Policy Optimization (GRPO) for embodied AI tasks within RLinf. It explains advantage estimation mechanics, clipped policy objectives, entropy tuning, and their integration with Vision-Language-Action (VLA) models and Fully Sharded Data Parallel (FSDP) training backends.

Sources: `[examples/embodiment/config/libero_10_grpo_openpi.yaml:39-67]()`, `[rlinf/workers/actor/embodied_fsdp_actor_worker.py:63-63]()`

---

## 1. Algorithm Overview and Execution Pathways

PPO and GRPO serve as the primary policy gradient paradigms in RLinf for embodied workloads. PPO relies on an explicit critic network to estimate state-value baselines via Generalized Advantage Estimation (`adv_type: gae`), whereas GRPO computes group-relative advantages by normalizing rewards across multiple rollouts sampled from identical initial conditions (`adv_type: grpo`) `[examples/embodiment/config/libero_10_grpo_openpi.yaml:50-50]()`. Both execution pathways are managed by distributed runners and executed through actor worker classes such as `EmbodiedFSDPActor` and asynchronous variants like `AsyncPPOEmbodiedFSDPActor` `[rlinf/workers/actor/async_ppo_fsdp_worker.py:73-77]()`.

### Natural Language to Code Mapping for Algorithm Execution

The following diagram maps high-level algorithm specifications in YAML configurations to the underlying code entities handling rollout execution, advantage calculation, and policy FSDP updates.

**Algorithm Specification to Code Entities**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ConfigGAE["PPOConfig_adv_type_gae"]
        ConfigGRPO["GRPOConfig_adv_type_grpo"]
    end

    subgraph "CodeEntitySpace"
        EmbodiedRunner["EmbodiedRunner"]
        GAEFunc["compute_gae_advantages_and_returns"]
        GRPOFunc["compute_grpo_advantages"]
        EmbodiedFSDPActor["EmbodiedFSDPActor"]
        AsyncActor["AsyncPPOEmbodiedFSDPActor"]
        policy_loss["policy_loss"]
    end

    ConfigGAE --> EmbodiedRunner
    ConfigGRPO --> EmbodiedRunner
    EmbodiedRunner -->| "Delegates" | GAEFunc
    EmbodiedRunner -->| "Delegates" | GRPOFunc
    GAEFunc --> EmbodiedFSDPActor
    GRPOFunc --> EmbodiedFSDPActor
    EmbodiedFSDPActor --> policy_loss
    AsyncActor --> policy_loss

    style ConfigGAE fill:none
    style ConfigGRPO fill:none
    style EmbodiedRunner fill:none
    style GAEFunc fill:none
    style GRPOFunc fill:none
    style EmbodiedFSDPActor fill:none
    style AsyncActor fill:none
    style policy_loss fill:none
```

Sources: `[rlinf/workers/actor/embodied_fsdp_actor_worker.py:22-63]()`, `[rlinf/workers/actor/async_ppo_fsdp_worker.py:73-77]()`, `[examples/embodiment/config/libero_10_grpo_openpi.yaml:39-50]()`

### Comparative Configuration Properties

| Parameter / Aspect | PPO Configuration | GRPO Configuration |
|--------------------|-------------------|--------------------|
| **Advantage Type** | `adv_type: gae` | `adv_type: grpo` `[examples/embodiment/config/libero_10_grpo_openpi.yaml:50-50]()` |
| **Loss Type** | `actor_critic` | `loss_type: actor` `[examples/embodiment/config/libero_10_grpo_openpi.yaml:51-51]()` |
| **Value Head** | Required (`use_critic_model: True`) | Unused (`use_critic_model: False`) `[examples/embodiment/config/libero_10_grpo_openpi.yaml:145-146]()` |
| **Rollout Group Size** | `group_size: 1` | `group_size: 8` `[examples/embodiment/config/libero_10_grpo_openpi.yaml:42-42]()` |
| **Logprob Granularity** | `action_level` | `logprob_type: chunk_level` `[examples/embodiment/config/libero_10_grpo_openpi.yaml:46-46]()` |

Sources: `[examples/embodiment/config/libero_10_grpo_openpi.yaml:39-146]()`, `[examples/embodiment/config/libero_spatial_grpo_openpi.yaml:39-139]()`, `[examples/embodiment/config/libero_goal_grpo_openpi.yaml:39-137]()`, `[examples/embodiment/config/libero_object_grpo_openpi.yaml:39-138]()`

---

## 2. Advantage Computation: GAE vs. GRPO

Advantage estimation determines policy update weights. Inputs across heterogeneous time steps and action chunks are standardized via preprocessing utilities like `preprocess_embodied_advantages_inputs` `[rlinf/algorithms/utils.py:115-180]()`.

### GAE-Based Advantages (PPO)
PPO computes Generalized Advantage Estimation within functions registered in `rlinf.algorithms.registry` `[rlinf/algorithms/advantages.py:24-24]()`. Temporal difference errors are accumulated recursively based on `gae_lambda` `[examples/embodiment/config/libero_10_grpo_openpi.yaml:62-62]()` and `gamma` `[examples/embodiment/config/libero_10_grpo_openpi.yaml:61-61]()`. The `compute_gae_advantages_and_returns` function `[rlinf/algorithms/advantages.py:24-86]()` implements this.
- **Chunk-Level Processing**: Inputs and rewards from action chunks are flattened, transposed, and aligned via `preprocess_embodied_advantages_inputs` `[rlinf/algorithms/utils.py:115-180]()` before GAE computation, then post-processed via `postprocess_embodied_advantages_outputs` `[rlinf/algorithms/utils.py:202-203]()`.
- **Advantage Normalization**: Enabled via `normalize_advantages: True` `[examples/embodiment/config/libero_10_grpo_openpi.yaml:40-40]()`.

### Group-Relative Advantages (GRPO)
GRPO bypasses the critic network by sampling a group of size $N$ per rollout task (`group_size: 8`) `[examples/embodiment/config/libero_10_grpo_openpi.yaml:42-42]`, computing relative rewards directly via group normalization routines defined in `rlinf/algorithms/advantages.py`.
- **Filtering**: Outlier trajectory rewards can be filtered using lower and upper bounds (`filter_rewards: True`) `[examples/embodiment/config/libero_10_grpo_openpi.yaml:64-66]()`.

Sources: `[rlinf/algorithms/utils.py:115-180]()`, `[rlinf/algorithms/advantages.py:24-181]()`, `[examples/embodiment/config/libero_10_grpo_openpi.yaml:39-66]()`

---

## 3. Clipped Objectives and Entropy Tuning

Policy optimization combines clipped probability ratios, KL penalty regularization, and entropy bonuses to explore action spaces effectively.

### Clipped Ratio and Dual Clipping
- **Ratio Clipping**: The action probability ratio is restricted to $[1-\text{clip\_ratio\_low}, 1+\text{clip\_ratio\_high}]$ governed by `clip_ratio_low` and `clip_ratio_high` `[examples/embodiment/config/libero_10_grpo_openpi.yaml:55-56]()`.
- **Dual Clipping**: Controlled by `clip_ratio_c` `[examples/embodiment/config/libero_10_grpo_openpi.yaml:57-57]()`, preventing unstable updates when advantages are negative.
- **KL Divergence**: Estimated via `kl_penalty` `[rlinf/algorithms/utils.py:74-113]()` with scaling factor `kl_beta` `[examples/embodiment/config/libero_10_grpo_openpi.yaml:53-53]()` to maintain policy proximity.

### Entropy Bonus and Granularity
- **Entropy Type**: Entropy is calculated at token or action granularity (`entropy_type: token_level`) `[examples/embodiment/config/libero_10_grpo_openpi.yaml:47-47]()`.
- **Bonus Weight**: Weighted by `entropy_bonus` `[examples/embodiment/config/libero_10_grpo_openpi.yaml:54-54]()` to prevent premature convergence.

Sources: `[rlinf/algorithms/utils.py:74-113]()`, `[examples/embodiment/config/libero_10_grpo_openpi.yaml:39-67]()`

---

## 4. Configuration and Component Mapping

Hydra configuration hierarchies tie together training execution engines, algorithm functions, and model weights inside actor workers like `EmbodiedFSDPActor` and `AsyncPPOEmbodiedFSDPActor` `[rlinf/workers/actor/async_ppo_fsdp_worker.py:73-77]()`.

### Configuration File to Internal Code Components

**Configuration Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageConfig"
        YAMLConfigurationFile["YAMLConfigurationFile"]
    end

    subgraph "CodeModules"
        EmbodiedFSDPActor["EmbodiedFSDPActor"]
        AsyncActor["AsyncPPOEmbodiedFSDPActor"]
        policy_loss["policy_loss"]
        compute_gae_advantages_and_returns["compute_gae_advantages_and_returns"]
    end

    YAMLConfigurationFile -->| "training_backend: fsdp" | EmbodiedFSDPActor
    YAMLConfigurationFile -->| "async_ppo" | AsyncActor
    YAMLConfigurationFile -->| "loss_type: actor" | policy_loss
    YAMLConfigurationFile -->| "adv_type: gae" | compute_gae_advantages_and_returns
    EmbodiedFSDPActor -->| "Executes" | policy_loss
    AsyncActor -->| "Executes" | policy_loss

    style YAMLConfigurationFile fill:none
    style EmbodiedFSDPActor fill:none
    style AsyncActor fill:none
    style policy_loss fill:none
    style compute_gae_advantages_and_returns fill:none
```

Sources: `[examples/embodiment/config/libero_10_grpo_openpi.yaml:1-146]()`, `[rlinf/workers/actor/embodied_fsdp_actor_worker.py:22-66]()`, `[rlinf/workers/actor/async_ppo_fsdp_worker.py:73-77]()`

---

# Page: SAC, RLPD, IQL and DAgger

# SAC, RLPD, IQL and DAgger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/embodied/dual_franka_pico_dagger.rst](docs/source-en/rst_source/examples/embodied/dual_franka_pico_dagger.rst)
- [docs/source-en/rst_source/examples/embodied/iql_d4rl.rst](docs/source-en/rst_source/examples/embodied/iql_d4rl.rst)
- [docs/source-en/rst_source/reference/algorithms/sac.rst](docs/source-en/rst_source/reference/algorithms/sac.rst)
- [docs/source-zh/rst_source/examples/embodied/dual_franka_pico_dagger.rst](docs/source-zh/rst_source/examples/embodied/dual_franka_pico_dagger.rst)
- [docs/source-zh/rst_source/examples/embodied/iql_d4rl.rst](docs/source-zh/rst_source/examples/embodied/iql_d4rl.rst)
- [docs/source-zh/rst_source/reference/algorithms/sac.rst](docs/source-zh/rst_source/reference/algorithms/sac.rst)
- [examples/embodiment/config/realworld_dual_franka_collect_data_pico.yaml](examples/embodiment/config/realworld_dual_franka_collect_data_pico.yaml)
- [rlinf/data/datasets/d4rl.py](rlinf/data/datasets/d4rl.py)
- [rlinf/envs/wrappers/collect_episode.py](rlinf/envs/wrappers/collect_episode.py)
- [rlinf/robotics/parts/teleop/pico.py](rlinf/robotics/parts/teleop/pico.py)

</details>



This wiki page details the implementation, architecture, and data flow of off-policy reinforcement learning, offline RL, and imitation learning algorithms supported in RLinf for embodied AI and robotic control: Soft Actor-Critic (SAC), Reinforcement Learning with Prior Data (RLPD), CrossQ, Domain-Specific Reinforcement Learning (DSRL), Implicit Q-Learning (IQL), RL Token (RLT), and Dataset Aggregation (DAgger/HG-DAgger) workers.

---

## 1. SAC and RLPD Architecture

Soft Actor-Critic (SAC) is an off-policy maximum entropy reinforcement learning algorithm. RLPD extends SAC by injecting offline demonstration data into the training pool alongside online rollouts. In RLinf, SAC and RLPD policies are implemented via `EmbodiedSACFSDPPolicy` [rlinf/workers/actor/fsdp_sac_policy_worker.py:58-69]() and its asynchronous counterpart `AsyncEmbodiedSACFSDPPolicy` [rlinf/workers/actor/async_fsdp_sac_policy_worker.py:29-30]().

### System-to-Code Mapping: SAC Architecture

The following diagram maps the logical components of the SAC framework to their concrete classes and methods in the codebase, bridging natural language concepts to code entities.

Title: "SAC System-to-Code Entity Mapping"

```mermaid
graph TB
    subgraph "InitializationSpace"
        Init["EmbodiedSACFSDPPolicy.init_worker()"]
        ModelSetup["setup_model_and_optimizer()"]
        SACSetup["setup_sac_components()"]
    end

    subgraph "ModelEntitySpace"
        Policy["self.model (EmbodiedFSDPActor)"]
        Target["self.target_model (FSDP Wrapped)"]
        Temp["self.entropy_temp (EntropyTemperature)"]
    end

    subgraph "BufferManagementSpace"
        RB["self.replay_buffer (TrajectoryReplayBuffer)"]
        DB["self.demo_buffer (TrajectoryReplayBuffer)"]
        Dataset["ReplayBufferDataset"]
    end

    subgraph "OptimizerSpace"
        Opt["self.optimizer (Actor Optim)"]
        CritOpt["self.qf_optimizer (Critic Optim)"]
        AlphaOpt["self.alpha_optimizer"]
    end

    Init --> ModelSetup
    Init --> SACSetup
    ModelSetup --> Policy
    ModelSetup --> Target
    ModelSetup --> Temp
    ModelSetup --> Opt
    ModelSetup --> CritOpt
    ModelSetup --> AlphaOpt
    SACSetup --> RB
    SACSetup --> DB
    DB --> Dataset
    RB --> Dataset
```

Sources: [rlinf/workers/actor/fsdp_sac_policy_worker.py:50-170]()

### Training Loop and Asynchronous Execution

`EmbodiedSACFSDPPolicy` initializes SAC-specific components such as the replay buffer (`self.replay_buffer`), target model (`self.target_model`), and entropy temperature (`self.entropy_temp`) [rlinf/workers/actor/fsdp_sac_policy_worker.py:62-66](). The `init_worker` method orchestrates the setup of the model, optimizers, and SAC-specific components, including soft-updating the target model [rlinf/workers/actor/fsdp_sac_policy_worker.py:71-74]().

For asynchronous execution, `AsyncEmbodiedSACFSDPPolicy` manages a background rollout receiving thread (`_recv_rollout_thread_main`) that continuously drains trajectories from an input channel into a queue and populates the replay buffer via `_drain_received_trajectories` [rlinf/workers/actor/async_fsdp_sac_policy_worker.py:46-71](). The `run_training` method in `AsyncEmbodiedSACFSDPPolicy` waits for the replay buffer to be ready before starting training [rlinf/workers/actor/async_fsdp_sac_policy_worker.py:99-101]().

Sources: [rlinf/workers/actor/fsdp_sac_policy_worker.py:62-74](), [rlinf/workers/actor/async_fsdp_sac_policy_worker.py:29-71](), [rlinf/workers/actor/async_fsdp_sac_policy_worker.py:99-101]()

---

## 2. CrossQ and DSRL Extensions

RLinf supports architectural variants that improve sample efficiency and stability in off-policy training:

- **CrossQ**: CrossQ is configured via `q_head_type: "crossq"` and handled inside `EmbodiedSACFSDPPolicy`.
- **DSRL (Domain-Specific Reinforcement Learning)**: When `use_dsrl: True` is enabled in OpenPI-based models [rlinf/workers/actor/fsdp_sac_policy_worker.py:112-114](), the optimizer configuration separates actor and critic feature encoders (`critic_image_encoder`, `critic_state_encoder`, `q_head`) into distinct parameter groups [rlinf/workers/actor/fsdp_sac_policy_worker.py:124-128](). The `_openpi_is_dsrl` function determines if DSRL is enabled based on the configuration [rlinf/workers/actor/fsdp_sac_policy_worker.py:50-55]().

Sources: [rlinf/workers/actor/fsdp_sac_policy_worker.py:50-55](), [rlinf/workers/actor/fsdp_sac_policy_worker.py:112-128]()

---

## 3. Implicit Q-Learning (IQL) for Offline Embodied RL

For fully offline training datasets (e.g., D4RL format), RLinf implements Implicit Q-Learning via `EmbodiedIQLFSDPPolicy`. IQL avoids querying out-of-distribution actions during policy extraction by using expectile regression.

### Key Implementation Classes and Methods

- `build_offline_dataloader()`: Instantiates per-rank `DataLoader` paired with `DistributedSampler` over D4RL datasets (`D4RLDataset`) [rlinf/data/datasets/d4rl.py:47-52]().
- `iql_expectile_loss()`: Computes asymmetric expectile loss weighting for value function updates:
  $$\mathcal{L}_V(\psi) = \mathbb{E}_{(s,a)} \left[ |\tau - \mathbf{1}(y < 0)| (y)^2 \right]$$
  where $y = r(s,a) + \gamma V(s') - Q(s,a)$.
- **Multi-Optimizer Setup**: Manages separate optimizers for policy (`self.optimizer`), Q-functions (`self.qf_optimizer`), and value functions (`self.vf_optimizer`).
- **Configuration**: IQL training is configured with `runner.task_type: "offline"` and `algorithm.loss_type: "offline_iql"` [docs/source-zh/rst_source/examples/embodied/iql_d4rl.rst:116-121](). The `data` section specifies `dataset_type: "d4rl"` and `task_name` [docs/source-zh/rst_source/examples/embodied/iql_d4rl.rst:148-150]().

Sources: [rlinf/data/datasets/d4rl.py:47-52](), [docs/source-zh/rst_source/examples/embodied/iql_d4rl.rst:116-150]()

---

## 4. Reinforcement Learning with Tokens (RLT)

RL Token (RLT) training separates representation learning from online RL control by freezing a pretrained Vision-Language-Action (VLA) feature backbone and training a compact off-policy actor-critic on top of extracted latent tokens (`z_rl`).

### System-to-Code Mapping: RLT Workflow

The following diagram maps the RLT two-stage training and control pipeline to its software components, associating logical stages with concrete code structures.

Title: "RLT Stage-to-Code Entity Mapping"

```mermaid
graph TB
    subgraph "Stage1RepresentationSpace"
        S1Data["DemoDataloader (OpenPI)"]
        S1Model["OpenPI VLA + RLTTokenEncoder"]
        S1Loss["rlt_loss + rlt_alpha * vla_loss"]
    end

    subgraph "Stage2OnlineACControlSpace"
        FrozenModel["Frozen Feature Model (z_rl, proprio, ref_chunk)"]
        Actor["EmbodiedRLTACPolicy (MLP Actor-Critic)"]
        Switch["rlt_policy_switch (Env Wrapper / Gate)"]
        RB["TrajectoryReplayBuffer"]
    end

    S1Data --> S1Model
    S1Model --> S1Loss
    S1Model -.->|"Checkpoint Export"| FrozenModel
    FrozenModel --> Actor
    Switch -->|"Transition Stream"| RB
    RB --> Actor
```

Sources: [rlinf/models/embodiment/modules/rlt_token_transformer.py:107-188]()

### RLT Policy Switch and Objectives
- **Policy Switch**: Managed via environment wrappers (`rlt_policy_switch`), switching execution between the base VLA reference chunk (`ref_chunk`) and the RLT actor action based on task phases (e.g., reaching vs. insertion).
- **Actor Objective**: Combines Q-value maximization with behavior cloning regularization:
  $$\mathcal{L}_{\text{actor}} = -\text{q\_weight} \cdot Q(s, \pi(s)) + \text{bc\_weight} \cdot \mathcal{L}_{\text{BC}}$$
  with configurable scheduling (`actor_weight_schedule`).

Sources: [examples/embodiment/config/maniskill_rlt_stage2_ac_mlp.yaml:63-76](), [examples/embodiment/config/maniskill_rlt_stage2_ac_mlp.yaml:111-113]()

---

## 5. DAgger and HG-DAgger Workers

Dataset Aggregation (DAgger) and Human-Gated DAgger (HG-DAgger) are implemented via `EmbodiedDAGGERFSDPPolicy` [rlinf/workers/actor/fsdp_dagger_policy_worker.py:41]() and its asynchronous variants. They collect student rollout trajectories while querying an expert policy (or human teleoperator via PICO controllers [rlinf/robotics/parts/teleop/pico.py:53-55]()) to label visited states.

### Key Data Structures and Threading

- `RollingLeRobotDataset`: Manages rolling window chunking and online dataset streaming from disk directories (`online_lerobot.data_path`) [rlinf/workers/actor/fsdp_dagger_policy_worker.py:79-94](). This dataset is built in `_build_lerobot_dataset` [rlinf/workers/actor/fsdp_dagger_policy_worker.py:71]().
- **Background Resume**: `_resume_lerobot_dataset()` scans and loads archived resume shards asynchronously across actor ranks during worker initialization [rlinf/workers/actor/fsdp_dagger_policy_worker.py:141-172](). This process runs in a dedicated thread `_lerobot_resume_thread` [rlinf/workers/actor/fsdp_dagger_policy_worker.py:156-161]().
- **Async Trajectory Ingestion**: Dedicated background threads (e.g., `_recv_lerobot_thread_main` and `_recv_rollout_thread_main`) ingest distributed rollout batches without blocking backpropagation.

Sources: [rlinf/workers/actor/fsdp_dagger_policy_worker.py:41-172](), [rlinf/robotics/parts/teleop/pico.py:53-55]()

---

## 6. Replay Buffers and Data Collection

Off-policy algorithms rely heavily on robust replay storage and low-latency weight transfer between the training actor and inference rollout workers. Data collection for these algorithms can involve real-world robots.

### Replay Buffer Configuration Summary

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `enable_cache` | Keep recent trajectories in memory for fast sampling. | `True` |
| `cache_size` | Maximum number of trajectories cached in memory. | `200` (real-world) [examples/embodiment/config/realworld_peginsertion_rlpd_cnn_async.yaml:90](), `10000` (sim) |
| `min_buffer_size` | Minimum trajectories required before training triggers. | `2` (real-world) [examples/embodiment/config/realworld_peginsertion_rlpd_cnn_async.yaml:91](), `1000` (sim) |
| `sample_window_size` | Size of sliding window for sampling replay data. | `200` to `50000` |

Sources: [examples/embodiment/config/realworld_peginsertion_rlpd_cnn_async.yaml:88-92]()

### Real-World Data Collection

The `DataCollector` class [examples/embodiment/collect_real_data.py:58]() is used to collect real-robot demonstrations. It wraps a `RealWorldEnv` with `CollectEpisode` [examples/embodiment/collect_real_data.py:103]() (supporting resume features and export formats [rlinf/envs/wrappers/collect_episode.py:53-89]()) to save data in various formats:
- `replay_buffer`: Saves successful episodes as `TrajectoryReplayBuffer` `.pt` files [examples/embodiment/collect_real_data.py:22-24]().
- `lerobot_dataset`: Writes data in LeRobot format, used by OpenPI SFT and HG-DAgger [examples/embodiment/collect_real_data.py:25-28]().
- `pickle_episode`: Writes one `.pkl` per episode, used for reward model preprocessing [examples/embodiment/collect_real_data.py:31-33]().

The `CollectEpisode` wrapper [rlinf/envs/wrappers/collect_episode.py:127]() handles asynchronous saving of episodes to disk. It supports resuming collection for LeRobot datasets [rlinf/envs/wrappers/collect_episode.py:159-162]() and can save only successful episodes [rlinf/envs/wrappers/collect_episode.py:152](). Video recording during data collection is handled by the `RecordVideo` wrapper [rlinf/envs/wrappers/record_video.py:33]().

Sources: [examples/embodiment/collect_real_data.py:22-33](), [examples/embodiment/collect_real_data.py:58](), [examples/embodiment/collect_real_data.py:103](), [rlinf/envs/wrappers/collect_episode.py:53-89](), [rlinf/envs/wrappers/collect_episode.py:127](), [rlinf/envs/wrappers/collect_episode.py:152](), [rlinf/envs/wrappers/collect_episode.py:159-162](), [rlinf/envs/wrappers/record_video.py:33]()

---

# Page: Replay Buffers and Data Collection

# Replay Buffers and Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/concepts/replay_buffer.rst](docs/source-en/rst_source/concepts/replay_buffer.rst)
- [docs/source-en/rst_source/examples/embodied/so101.rst](docs/source-en/rst_source/examples/embodied/so101.rst)
- [docs/source-en/rst_source/reference/api/replay_buffer.rst](docs/source-en/rst_source/reference/api/replay_buffer.rst)
- [docs/source-zh/rst_source/concepts/replay_buffer.rst](docs/source-zh/rst_source/concepts/replay_buffer.rst)
- [docs/source-zh/rst_source/examples/embodied/so101.rst](docs/source-zh/rst_source/examples/embodied/so101.rst)
- [docs/source-zh/rst_source/reference/api/replay_buffer.rst](docs/source-zh/rst_source/reference/api/replay_buffer.rst)
- [examples/embodiment/config/model/so101_pi05.yaml](examples/embodiment/config/model/so101_pi05.yaml)
- [examples/embodiment/config/realworld_so101_collect_data_joint.yaml](examples/embodiment/config/realworld_so101_collect_data_joint.yaml)
- [examples/embodiment/config/realworld_so101_eval_openpi.yaml](examples/embodiment/config/realworld_so101_eval_openpi.yaml)
- [examples/sft/config/realworld_sft_openpi_so101.yaml](examples/sft/config/realworld_sft_openpi_so101.yaml)
- [requirements/embodied/envs/so101.txt](requirements/embodied/envs/so101.txt)
- [rlinf/data/storage/lerobot/writer.py](rlinf/data/storage/lerobot/writer.py)
- [rlinf/data/storage/replay/buffer.py](rlinf/data/storage/replay/buffer.py)
- [rlinf/data/storage/replay/dataset.py](rlinf/data/storage/replay/dataset.py)

</details>



This page documents RLinf's data collection mechanisms and replay buffer systems for embodied AI. Data collection supports two primary workflows: **episode-based collection** during training and evaluation for offline analysis, LeRobot formatting, and reward model training; and **trajectory replay buffers** with demo buffer integration for off-policy algorithms like SAC, RLPD, and DAgger.

---

## Data Collection Architecture

RLinf provides two complementary data collection systems targeting different use cases:

| System | Entry Point | Data Format | Primary Use Case |
|--------|------------|-------------|------------------|
| **Episode Collection** | `CollectEpisode` wrapper `[rlinf/envs/wrappers/collect_episode.py:127-167]()` | Pickle / LeRobot Parquet `[rlinf/envs/wrappers/collect_episode.py:38-41]()` | Offline RL datasets, reward model training, behavior analysis |
| **Real-robot Replay Buffer Collection** | `DataCollector` worker `[examples/embodiment/collect_real_data.py:58-76]()` | PyTorch `.pt` files `[examples/embodiment/collect_real_data.py:18-35]()` | Real-robot RLPD prior data / policy initialization |
| **LeRobot Toolkits** | Dataset toolkits `[docs/source-en/rst_source/guides/data_collection.rst:57-63]()`, `[docs/source-en/rst_source/guides/data_collection.rst:129-131]()` | LeRobot Dataset Shards | Dataset curation, multi-shard merging, and index realignment |

### Data Flow and Code Entity Mapping

The following diagram bridges natural language concepts to concrete code entities involved in environment interaction, episode recording, trajectory building, and dataset management.

Title: "DataFlowFromEnvironmentToStorage"
```mermaid
graph TB
    subgraph "EnvironmentLayer"
        BaseEnv["RealWorldEnv"]
        CollectWrap["CollectEpisode"]
    end
    
    subgraph "EpisodeCollectionPath"
        EpisodeBuf["PerEnvBuffer"]
        PickleWriter["PickleExport"]
        LeRobotWriter["LeRobotShardWriter"]
    end
    
    subgraph "TrajectoryCollectionPath"
        RolloutResult["TrajectoryStep"]
        TrajBuilder["TrajectoryAccumulator"]
        ReplayBuffer["TrajectoryReplayBuffer"]
    end
    
    subgraph "ConsumptionAndToolkits"
        OfflineRunner["DataCollector"]
        MergeToolkit["MergeLeRobotScript"]
        VisualizeToolkit["VisualizeLeRobotScript"]
    end
    
    BaseEnv -->|"step()"| CollectWrap
    CollectWrap -->|"auto-collect"| EpisodeBuf
    CollectWrap -->|"step()"| RolloutResult
    
    EpisodeBuf -->|"on_episode_done"| PickleWriter
    EpisodeBuf -->|"on_episode_done"| LeRobotWriter
    
    RolloutResult -->|"append_step_result"| TrajBuilder
    TrajBuilder -->|"add_trajectories"| ReplayBuffer
    
    PickleWriter --> OfflineRunner
    LeRobotWriter --> MergeToolkit
    LeRobotWriter --> VisualizeToolkit
```
Sources: `[rlinf/envs/wrappers/collect_episode.py:127-167]`, `[examples/embodiment/collect_real_data.py:58-165]`, `[docs/source-en/rst_source/guides/data_collection.rst:57-63]`, `[rlinf/data/storage/lerobot/writer.py:89-131]`

---

## CollectEpisode Wrapper and Shard Resume Logic

The `CollectEpisode` class wraps any `gymnasium.Env` to record episode data step by step, buffering observations, actions, rewards, and terminations, and flushing completed episodes asynchronously `[rlinf/envs/wrappers/collect_episode.py:127-138]`.

### Shard Scanning and Resume Handling
When `resume=True` and `export_format == "lerobot_dataset"`, the wrapper invokes `_scan_existing_lerobot_shards()` to inspect pre-existing shards under `save_dir/rank_{rank}` `[rlinf/envs/wrappers/collect_episode.py:92-124]`, `[rlinf/envs/wrappers/collect_episode.py:159-164]`. 
- It scans all subdirectories matching `id_<int>/` `[rlinf/envs/wrappers/collect_episode.py:50-51]`, `[rlinf/envs/wrappers/collect_episode.py:106-113]`.
- It calculates `next_shard_id = max(existing_id_numbers) + 1` so that crashed or interrupted sessions never overwrite finalized data shards `[rlinf/envs/wrappers/collect_episode.py:92-99]`, `[rlinf/envs/wrappers/collect_episode.py:123]`.
- It aggregates `total_episodes` from valid `meta/info.json` files `[rlinf/envs/wrappers/collect_episode.py:114-122]`.

### Asynchronous I/O Execution
To prevent disk writes from blocking environment stepping, background thread pool executors handle export tasks asynchronously `[rlinf/envs/wrappers/collect_episode.py:25-27]`, `[rlinf/envs/wrappers/collect_episode.py:45-47]`.

### Usage Examples
The `CollectEpisode` wrapper can be used directly in Python or configured via YAML for simulation training.

**Direct Python API:**
```python
from rlinf.envs.wrappers.collect_episode import CollectEpisode

env = CollectEpisode(
    env=base_env,
    save_dir="./collected_data",
    num_envs=8,
    export_format="lerobot_dataset",   # or "pickle_episode"
    robot_type="panda",
    fps=10,
    only_success=True,
)

obs, info = env.reset()
while not done:
    action = policy(obs)
    obs, reward, terminated, truncated, info = env.step(action)
env.close()   # triggers final flush and finalize
```
`[docs/source-en/rst_source/guides/data_collection.rst:217-227]()`

**Via YAML configuration (simulation training):**
```yaml
env:
  group_name: "EnvGroup"
  enable_offload: False

  eval:
    data_collection:
      enabled: True
      save_dir: ${runner.logger.log_path}/collected_data
      export_format: "lerobot_dataset"      # or "pickle_episode"
      only_success: True
      robot_type: "panda"
      fps: 10
```
`[docs/source-en/rst_source/guides/data_collection.rst:64-79]()`

Sources: `[rlinf/envs/wrappers/collect_episode.py:25-167]`, `[docs/source-en/rst_source/guides/data_collection.rst:64-79]`, `[docs/source-en/rst_source/guides/data_collection.rst:217-227]`

---

## Trajectory Replay Buffer, Demo Buffers, and Sampling Configurations

Off-policy algorithms in RLinf (such as SAC and RLPD) utilize dual buffering mechanisms: a live `TrajectoryReplayBuffer` for online collected trajectories and an optional demo buffer for pre-collected expert demonstrations `[rlinf/workers/actor/fsdp_sac_policy_worker.py:63-66]()`.

### `TrajectoryReplayBuffer` and `TrajectoryCache`
The `TrajectoryReplayBuffer` class manages the storage, retrieval, and persistence of `Trajectory` objects `[rlinf/data/storage/replay/buffer.py:29]()`. It supports:
- **Asynchronous Saving**: When `auto_save=True`, trajectories are saved to disk by a background thread `[docs/source-en/rst_source/concepts/replay_buffer.rst:49-50]()`.
- **Caching**: An in-memory `TrajectoryCache` `[rlinf/data/storage/replay/buffer.py:47-48]()` can be enabled (`enable_cache=True`) to improve sampling throughput by storing flattened trajectories `[docs/source-en/rst_source/concepts/replay_buffer.rst:157-158]()`. The cache dynamically grows its internal buffer to accommodate trajectories of varying lengths `[rlinf/data/storage/replay/buffer.py:152-182]()`.
- **Sampling Window**: `sample_window_size` allows sampling only from the most recent N trajectories, ensuring data freshness `[docs/source-en/rst_source/concepts/replay_buffer.rst:31]()`.
- **Checkpointing**: `save_checkpoint()` and `load_checkpoint()` methods allow persisting and restoring the buffer's state and trajectories `[docs/source-en/rst_source/concepts/replay_buffer.rst:91-103]()`.

### `ReplayBufferDataset` and `PreloadReplayBufferDataset`
For efficient sampling during training, RLinf provides dataset utilities `[rlinf/data/storage/replay/dataset.py:29-160]()`.
- `ReplayBufferDataset` is an `IterableDataset` that samples batches from the `replay_buffer` and optionally the `demo_buffer` `[rlinf/data/storage/replay/dataset.py:29-114]()`. It waits until both buffers meet their minimum size requirements before yielding batches `[rlinf/data/storage/replay/dataset.py:88-105]()`.
- `PreloadReplayBufferDataset` extends `ReplayBufferDataset` by prefetching batches in a background thread, overlapping sampling with training to improve throughput `[rlinf/data/storage/replay/dataset.py:116-160]()`. If sampling fails in the background thread, a `RuntimeError` is raised with the original exception as its cause `[docs/source-en/rst_source/concepts/replay_buffer.rst:62-68]()`.

### Configuration Parameters
As defined in training configuration templates like `examples/embodiment/config/realworld_collect_data.yaml`, replay buffers accept several hyperparameters:
- `enable_cache`: Boolean flag to maintain an in-memory cache of trajectories `[docs/source-en/rst_source/concepts/replay_buffer.rst:17]()`.
- `cache_size`: Maximum number of trajectories cached in memory `[docs/source-en/rst_source/concepts/replay_buffer.rst:18]()`.
- `sample_window_size`: Size of the sliding window over recent trajectories used for sampling; `0` means all `[docs/source-en/rst_source/concepts/replay_buffer.rst:19]()`.
- `auto_save`: Whether to persist trajectories as they arrive `[docs/source-en/rst_source/concepts/replay_buffer.rst:20]()`.
- `auto_save_path`: Directory for trajectory storage when `auto_save` is enabled `[docs/source-en/rst_source/concepts/replay_buffer.rst:21]()`.
- `trajectory_format`: `pt` (default) or `pkl` `[docs/source-en/rst_source/concepts/replay_buffer.rst:22]()`.

### Replay Buffer Code Entity Mapping

Title: "TrajectoryReplayBufferSystemComponents"
```mermaid
graph TB
    subgraph "DataCollectionScript"
        DataCollectorWorker["DataCollector"]
        RealEnv["RealWorldEnv"]
        TrajBuilder["TrajectoryAccumulator"]
    end
    
    subgraph "ReplayStorage"
        ReplayBuffer["TrajectoryReplayBuffer"]
        TrajectoryCache["TrajectoryCache"]
        DiskStorage["PersistentPyTorchFiles"]
    end

    subgraph "SamplingForTraining"
        ReplayDataset["ReplayBufferDataset"]
        PreloadDataset["PreloadReplayBufferDataset"]
        BackgroundThread["SamplingThread"]
        BatchQueue["PrefetchQueue"]
    end
    
    RealEnv -->|"step()"| DataCollectorWorker
    DataCollectorWorker -->|"append_step_result()"| TrajBuilder
    TrajBuilder -->|"add_trajectories()"| ReplayBuffer
    ReplayBuffer -->|"auto_save=True"| DiskStorage
    ReplayBuffer --> TrajectoryCache

    ReplayBuffer -- "samples from" --> ReplayDataset
    ReplayDataset -- "extends" --> PreloadDataset
    PreloadDataset -- "spawns" --> BackgroundThread
    BackgroundThread -- "fills" --> BatchQueue
    BatchQueue -- "yields batches to" --> TrainingLoop["TrainingLoop"]
```
Sources: `[examples/embodiment/collect_real_data.py:58-165]`, `[examples/embodiment/config/realworld_collect_data.yaml:54-60]`, `[rlinf/data/storage/replay/buffer.py:47-182]`, `[rlinf/data/storage/replay/dataset.py:29-160]`, `[rlinf/workers/actor/fsdp_sac_policy_worker.py:63-66]`, `[docs/source-en/rst_source/concepts/replay_buffer.rst:17-22]`, `[docs/source-en/rst_source/concepts/replay_buffer.rst:31]`, `[docs/source-en/rst_source/concepts/replay_buffer.rst:49-50]`, `[docs/source-en/rst_source/concepts/replay_buffer.rst:62-68]`, `[docs/source-en/rst_source/concepts/replay_buffer.rst:91-103]`, `[docs/source-en/rst_source/concepts/replay_buffer.rst:157-158]`

---

## LeRobot Dataset Toolkits and Writers

RLinf provides comprehensive toolkit scripts under `toolkits/dual_franka/` and `toolkits/lerobot/` alongside the `LeRobotDatasetWriter` class to manage, clean, and inspect collected LeRobot datasets `[rlinf/data/storage/lerobot/writer.py:89-131]`, `[docs/source-en/rst_source/guides/data_collection.rst:57-63]`.

### Dataset Toolkits and Storage Flow
- `LeRobotDatasetWriter`: Manages parquet table generation, uncompressed image writing (`_write_png`), and episode serialization (`_save_episode_table`) to comply with LeRobot dataset specs `[rlinf/data/storage/lerobot/writer.py:28-76]`, `[rlinf/data/storage/lerobot/writer.py:89-131]`.
- **Merging Shards**: Merging multi-id LeRobot dataset directories into a single continuous dataset using dataset merging scripts `[docs/source-en/rst_source/guides/data_collection.rst:57-63]()`. It performs validation, chunk verification, global parquet renaming, column re-indexing, and atomic metadata aggregation.
- **Deleting Episodes**: Deleting specified corrupt or unwanted episodes from LeRobot datasets and automatically renumbering remaining parquet files and jsonl logs to maintain sequence continuity.
- **Visualizing Datasets**: Unpacking LeRobot dataset parquets into per-episode folders containing `.jpg` frames, `.txt` step metadata, and optional multi-view merged `.mp4` videos `[docs/source-en/rst_source/guides/data_collection.rst:129-131]()`. Supports interactive mode for local machines with displays and headless modes for remote SSH viewing `[docs/source-en/rst_source/concepts/replay_buffer.rst:175-209]()`.

Sources: `[rlinf/data/storage/lerobot/writer.py:28-131]`, `[docs/source-en/rst_source/guides/data_collection.rst:57-63]`, `[docs/source-en/rst_source/guides/data_collection.rst:129-131]`, `[docs/source-en/rst_source/concepts/replay_buffer.rst:175-209]`

---

## Video Recording and Asynchronous I/O Wrappers

The `RecordVideo` wrapper centralizes frame collection and asynchronous MP4 video writing `[rlinf/envs/wrappers/record_video.py:33-40]()`.

### Key Features
- **Asynchronous Flushing**: Frames are buffered in memory and flushed via a background `ThreadPoolExecutor` to avoid blocking the environment step loop `[rlinf/envs/wrappers/record_video.py:37-40]`, `[rlinf/envs/wrappers/record_video.py:78-80]`.
- **Metadata Overlay**: Renders reward, termination flags, and nested environment info fields (accessed via dot notation like `["env_id", "episode.success_once"]`) onto video frames using `put_info_on_image()` `[rlinf/envs/wrappers/record_video.py:46-51]`.
- **Layout Handling**: Supports single frames, batched frames, and temporal batches across diverse image backends `[rlinf/envs/wrappers/record_video.py:41-42]`, `[rlinf/envs/wrappers/record_video.py:125-161]`.
- **FPS Resolution**: Automatically resolves FPS from `video_cfg.fps`, environment metadata (`env.metadata["render_fps"]`), or falls back to a default of 30 FPS `[rlinf/envs/wrappers/record_video.py:97-106]`.

Sources: `[rlinf/envs/wrappers/record_video.py:33-107]`

---

# Page: Real-World Robot Training

# Real-World Robot Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/concepts/robotics_architecture.rst](docs/source-en/rst_source/concepts/robotics_architecture.rst)
- [docs/source-en/rst_source/examples/embodied/franka_index.rst](docs/source-en/rst_source/examples/embodied/franka_index.rst)
- [docs/source-en/rst_source/examples/embodied/franka_orbbec.rst](docs/source-en/rst_source/examples/embodied/franka_orbbec.rst)
- [docs/source-en/rst_source/examples/embodied/lekiwi.rst](docs/source-en/rst_source/examples/embodied/lekiwi.rst)
- [docs/source-en/rst_source/examples/real_world_index.rst](docs/source-en/rst_source/examples/real_world_index.rst)
- [docs/source-en/rst_source/guides/realworld_robot.rst](docs/source-en/rst_source/guides/realworld_robot.rst)
- [docs/source-zh/rst_source/concepts/robotics_architecture.rst](docs/source-zh/rst_source/concepts/robotics_architecture.rst)
- [docs/source-zh/rst_source/examples/embodied/franka_index.rst](docs/source-zh/rst_source/examples/embodied/franka_index.rst)
- [docs/source-zh/rst_source/examples/embodied/franka_orbbec.rst](docs/source-zh/rst_source/examples/embodied/franka_orbbec.rst)
- [docs/source-zh/rst_source/examples/embodied/lekiwi.rst](docs/source-zh/rst_source/examples/embodied/lekiwi.rst)
- [docs/source-zh/rst_source/examples/real_world_index.rst](docs/source-zh/rst_source/examples/real_world_index.rst)
- [docs/source-zh/rst_source/guides/realworld_robot.rst](docs/source-zh/rst_source/guides/realworld_robot.rst)
- [rlinf/envs/real/__init__.py](rlinf/envs/real/__init__.py)
- [rlinf/envs/real/lekiwi/__init__.py](rlinf/envs/real/lekiwi/__init__.py)
- [rlinf/envs/real/lekiwi/base.py](rlinf/envs/real/lekiwi/base.py)
- [rlinf/envs/real/lekiwi/drive.py](rlinf/envs/real/lekiwi/drive.py)
- [rlinf/robotics/__init__.py](rlinf/robotics/__init__.py)
- [rlinf/robotics/parts/cameras/__init__.py](rlinf/robotics/parts/cameras/__init__.py)
- [rlinf/robotics/parts/cameras/orbbec.py](rlinf/robotics/parts/cameras/orbbec.py)
- [rlinf/robotics/robots/__init__.py](rlinf/robotics/robots/__init__.py)
- [rlinf/robotics/robots/dual_franka.py](rlinf/robotics/robots/dual_franka.py)
- [rlinf/robotics/robots/franka.py](rlinf/robotics/robots/franka.py)
- [rlinf/robotics/robots/so101.py](rlinf/robotics/robots/so101.py)
- [tests/robot_mocks/__init__.py](tests/robot_mocks/__init__.py)
- [tests/robot_mocks/arms.py](tests/robot_mocks/arms.py)
- [tests/robot_mocks/cameras.py](tests/robot_mocks/cameras.py)
- [tests/unit_tests/test_real_env.py](tests/unit_tests/test_real_env.py)
- [tests/unit_tests/test_robotics.py](tests/unit_tests/test_robotics.py)
- [toolkits/realworld_check/test_lekiwi_env.py](toolkits/realworld_check/test_lekiwi_env.py)

</details>



This page serves as a comprehensive technical guide for training reinforcement learning and imitation learning policies on physical robot hardware using RLinf. It details the distributed system architecture, hardware abstraction layers, sensor integration (cameras and grippers), teleoperation wrappers, environment configuration parameters, impedance compliance controllers, and verification toolkits for platforms including Franka Emika Panda, dual-Franka, XSquare Turtle2, GimArm, Dexmal DOS-W1, AgileX Piper, SO101, and LeKiwi [docs/source-en/rst_source/examples/real_world_index.rst:1-85](), [tests/unit_tests/test_real_env.py:47-64](), [rlinf/robotics/__init__.py:1-203]().

---

## 1. Supported Hardware Platforms & Specifications

RLinf unifies real-world robot control through modular driver abstractions. The codebase maps specific physical platforms to configuration classes and control drivers:

- **Single-Arm Franka**: 7-DOF Franka Emika Panda arm with ROS integration or `franky` bindings, supporting impedance control, native Franka hands, or Robotiq 2F-85/2F-140 grippers [docs/source-en/rst_source/examples/real_world_index.rst:1-21](), [rlinf/robotics/robots/franka.py:1-30](). The environment interface is provided through `FrankaEnv` [rlinf/envs/real/__init__.py:34-44]().
- **Dual-Arm Franka**: Coordinated multi-arm setups utilizing synchronization wrappers, joint-space intervention handlers, and TCP-rot6d representations [docs/source-en/rst_source/examples/real_world_index.rst:22-31](), [rlinf/robotics/robots/dual_franka.py:1-25](). `DualFrankaJointEnv` is an example of such a dual-arm environment [tests/unit_tests/test_real_env.py:51-53]().
- **XSquare Turtle2**: Dual-arm mobile manipulation platform driven by smooth velocity and trajectory controllers [docs/source-en/rst_source/examples/real_world_index.rst:43-51](), [rlinf/robotics/robots/turtle2.py:1-28](). The `Turtle2Env` class handles this platform [tests/unit_tests/test_real_env.py:65-65]().
- **GimArm**: 6-DOF robotic arm utilizing Damiao servo motors communicating over Linux SocketCAN with Pinocchio-based Forward Kinematics [docs/source-en/rst_source/examples/real_world_index.rst:33-41](), [rlinf/robotics/robots/gim_arm.py:1-28](). The `GimArmEnv` class provides its environment [tests/unit_tests/test_real_env.py:54-54]().
- **Dexmal DOS-W1**: Dual-arm robot supporting flow-matching and SAC pick tasks [docs/source-en/rst_source/examples/real_world_index.rst:52-61](), [rlinf/robotics/robots/dosw1.py:1-28](). The `DOSW1Env` class is implemented for this robot [tests/unit_tests/test_real_env.py:49-49]().
- **AgileX Piper**: Compact 6-DOF arm configured via CAN bus with joint and gripper test scripts [docs/source-en/rst_source/examples/real_world_index.rst:78-83](), [tests/unit_tests/test_robotics.py:39-63](). Configuration is handled by `PiperConfig` [rlinf/robotics/__init__.py:110-110]().
- **SO101**: Low-cost desktop arm requiring motor setup, calibration, and sanity checks [docs/source-en/rst_source/examples/real_world_index.rst:84-89](), [tests/unit_tests/test_robotics.py:39-63](). The `SO101Config` and `SO101Robot` compose the arm and its cameras [rlinf/robotics/robots/so101.py:27-135]().

Sources: [docs/source-en/rst_source/examples/real_world_index.rst:1-95](), [rlinf/robotics/__init__.py:1-203](), [tests/unit_tests/test_robotics.py:37-70](), [rlinf/envs/real/__init__.py:34-44](), [tests/unit_tests/test_real_env.py:47-65](), [rlinf/robotics/robots/so101.py:27-135]()

---

## 2. System Architecture & Code Entity Mapping

Real-world training decouples heavy policy updates on GPU training nodes from low-latency control loops executed on physical robot control nodes.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TrainingNode["TrainingNodeGPU"] --> RobotControlNode["RobotControlNode"]
        RobotControlNode --> TeleopDevice["TeleoperationDevice"]
    end

    subgraph "CodeEntitySpace"
        EmbodiedRunner["EmbodiedRunner"] --> EnvWorker["EnvWorker"]
        EnvWorker --> Robot["Robot"]
        Robot --> FrankaRobot["FrankaRobot"]
        FrankaRobot --> FrankyArm["FrankyArm"]
        Robot --> Camera["Camera"]
        TeleopDevice --> TeleopIntervention["TeleopIntervention"]
        TeleopIntervention --> TeleopDeviceConfig["TeleopDeviceConfig"]
    end

    TrainingNode -- "PolicyUpdates" --> EmbodiedRunner
    RobotControlNode -- "EnvironmentInteraction" --> EnvWorker
    EnvWorker -- "RobotControl" --> Robot
    TeleopDevice -- "HumanInput" --> TeleopIntervention

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Diagram: System-to-Code Mapping for Real-World Training Infrastructure**

Sources: [tests/unit_tests/test_robotics.py:37-68](), [rlinf/robotics/parts/cameras/base.py:31-85](), [tests/unit_tests/test_real_env.py:47-53](), [rlinf/robotics/robots/franka.py:1-30](), [tests/unit_tests/test_robotics.py:64-70](), [tests/unit_tests/test_real_env.py:59-63](), [rlinf/envs/real/wrappers/teleop/config.py:1-25]()

---

## 3. Camera, Gripper, and Teleoperation Integration

### Camera Subsystem
Cameras are managed via the `Camera` abstract base class and `BaseCamera`, which offloads frame capture to a dedicated background thread to prevent blocking the control loop [rlinf/robotics/parts/cameras/base.py:31-85](), [rlinf/robotics/parts/cameras/__init__.py:21-39]().
- **RealSense**: Default RGB/Depth capture via `pyrealsense2` using `RealSenseCamera` [rlinf/robotics/parts/cameras/__init__.py:24-28](), [tests/robot_mocks/cameras.py:73-135]().
- **ZED**: Stereolabs ZED cameras captured via the `pyzed` API using `ZEDCamera` [rlinf/robotics/parts/cameras/__init__.py:28-28]().
- **Orbbec**: Orbbec SDK integration with adjustable stream profiles and depth scale factors using `OrbbecCamera` [rlinf/robotics/parts/cameras/__init__.py:25-25](), [tests/robot_mocks/cameras.py:138-165]().
- **Key Methods**: `is_ready(timeout)` validates frame freshness, while `get_observation()` retrieves contiguous BGR arrays and optional depth maps scaled to meters [rlinf/robotics/parts/cameras/base.py:107-154]().

### Gripper Subsystem
- **Franka Hand**: Controlled natively through the `franky` or ROS driver interface [tests/robot_mocks/arms.py:49-76]().
- **SO101 / Feetech Servos**: Managed via lerobot integration drivers embedded in `SO101Arm` [rlinf/robotics/robots/so101.py:37-57]().

### Teleoperation Interfaces
- **SpaceMouse / GELLO / PICO (VR)**: Capture human demonstration trajectories or inject runtime overrides into the environment loop. The `TeleopIntervention` class handles the logic for resolving teleoperation devices using `resolve_teleop_device` and `resolve_teleop_devices` and applying interventions [tests/unit_tests/test_real_env.py:55-64](). `TeleopSample` stores the sampled teleoperation data [tests/unit_tests/test_real_env.py:60-64]().

Sources: [rlinf/robotics/parts/cameras/base.py:31-154](), [rlinf/robotics/parts/cameras/__init__.py:21-39](), [tests/robot_mocks/cameras.py:73-165](), [tests/robot_mocks/arms.py:49-76](), [rlinf/robotics/robots/so101.py:37-57](), [tests/unit_tests/test_real_env.py:55-64]()

---

## 4. Environment Configuration & Compliance Control

Real-world environments configure task parameters, safety thresholds, and impedance control gains via specific configuration classes like `FrankaConfig` [tests/unit_tests/test_real_env.py:152-155](), `DOSW1EnvConfig`, `GimArmEnvConfig`, and `Turtle2EnvConfig` [tests/unit_tests/test_real_env.py:49-65]().

The compliance configuration helper validates and merges custom stiffness and damping parameters against default thresholds. These configuration classes handle automatic vector casting for target poses, joint reset configurations, step limits, and reward scaling factors.

Sources: [tests/unit_tests/test_real_env.py:48-73](), [rlinf/robotics/robots/so101.py:96-134]()

---

## 5. Distributed Training Orchestration & Cluster Setup

Real-world training experiments are specified using Hydra configurations that partition cluster resources between GPU training nodes and robot control nodes [examples/embodiment/config/realworld_dual_franka_collect_data_pico.yaml]().

The `cluster` block maps Ray actor groups (`actor`, `env`, `rollout`) to physical node ranks, isolating hardware drivers (like `Franka`) to dedicated control nodes while allocating heavy deep learning workloads to accelerator nodes. For example, in a Human-Gated DAgger setup, the training/rollout node typically acts as the Ray head (`RLINF_NODE_RANK=0`), while the robot controller node is a worker (`RLINF_NODE_RANK=1`) [docs/source-en/rst_source/examples/real_world_index.rst:1-85]().

```mermaid
graph TD
    RayCluster["RayCluster"]
    GPU_Node["GPUTrainingNodeRank0"]
    Robot_Node_1["RobotControlNodeRank1"]
    Robot_Node_N["RobotControlNodeRankN"]

    RayCluster -- "HeadNode" --> GPU_Node
    RayCluster -- "WorkerNode" --> Robot_Node_1
    RayCluster -- "WorkerNode" --> Robot_Node_N

    GPU_Node -- "Runs" --> ActorComponent["ActorPolicyComponent"]
    GPU_Node -- "Runs" --> RolloutComponent["RolloutWorkersComponent"]
    Robot_Node_1 -- "Runs" --> EnvComponent1["EnvWorkerRobot1"]
    Robot_Node_N -- "Runs" --> EnvComponentN["EnvWorkerRobotN"]

    ActorComponent -- "SendsActionsTo" --> RolloutComponent
    RolloutComponent -- "InteractsWith" --> EnvComponent1
    RolloutComponent -- "InteractsWith" --> EnvComponentN

    subgraph "YAMLConfiguration"
        NodeGroups["node_groups:"]
        ComponentPlacement["component_placement:"]
        HardwareConfig["hardware:"]
    end

    NodeGroups -- "DefinesRanks" --> GPU_Node
    NodeGroups -- "DefinesRanks" --> Robot_Node_1
    NodeGroups -- "DefinesRanks" --> Robot_Node_N
    ComponentPlacement -- "MapsComponents" --> ActorComponent
    ComponentPlacement -- "MapsComponents" --> RolloutComponent
    ComponentPlacement -- "MapsComponents" --> EnvComponent1
    ComponentPlacement -- "MapsComponents" --> EnvComponentN
    HardwareConfig -- "SpecifiesRobotType" --> Robot_Node_1
    HardwareConfig -- "SpecifiesRobotType" --> Robot_Node_N

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
**Diagram: Distributed Real-World Training Cluster Topology**

Sources: [docs/source-en/rst_source/examples/real_world_index.rst:1-85](), [tests/unit_tests/test_real_env.py:47-75]()

---

## 6. Data Collection, Storage, and Hardware Verification Toolkits

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CheckScript["HardwareVerificationScript"] --> CheckTool["TestSO101Env"]
        DatasetBuild["DatasetCollection"] --> LeRobotDataset["LeRobotDataset"]
    end

    subgraph "CodeEntitySpace"
        TestModule["toolkits.realworld_check.test_so101_env"] --> SO101Env["SO101Env"]
        LeRobotWriter["LeRobotWriter"] --> TrajectoryReplayBuffer["TrajectoryReplayBuffer"]
        LeRobotWriter --> LeRobotDatasetFormat["LeRobotDatasetFormat"]
    end

    CheckScript ==> TestModule
    DatasetBuild ==> LeRobotWriter

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Diagram: Data Collection, Storage, and Verification Mapping**

Sources: [tests/unit_tests/test_robotics.py:37-62](), [tests/unit_tests/test_real_env.py:47-73](), [rlinf/envs/real/__init__.py:49-63]()

### Hardware Verification Toolkits
Before launching multi-node RL workflows, physical links and communication channels are verified using dedicated standalone scripts under `toolkits/realworld_check/` (e.g., `test_lekiwi_env.py` and SO101 check scripts) [tests/unit_tests/test_robotics.py:102-111](). These scripts allow interactive testing of joint movements, gripper commands, and camera feeds, ensuring the robot is correctly configured and operational.

### Data Storage & Replay Buffers
Collected demonstrations and online transitions are buffered via `TrajectoryReplayBuffer` and exported using LeRobot-compatible data writers for downstream SFT or offline-to-online RL fine-tuning. Environment loading and Gymnasium task registration are centrally coordinated via `load_tasks()` in `rlinf.envs.real` [rlinf/envs/real/__init__.py:49-63]().

Sources: [tests/unit_tests/test_robotics.py:102-111](), [tests/unit_tests/test_real_env.py:47-73](), [rlinf/envs/real/__init__.py:49-63]()

---

# Page: World Model Training

# World Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/embodied/bwm.rst](docs/source-en/rst_source/examples/embodied/bwm.rst)
- [docs/source-en/rst_source/examples/embodied/wan.rst](docs/source-en/rst_source/examples/embodied/wan.rst)
- [docs/source-en/rst_source/examples/world_model_index.rst](docs/source-en/rst_source/examples/world_model_index.rst)
- [docs/source-zh/rst_source/examples/embodied/bwm.rst](docs/source-zh/rst_source/examples/embodied/bwm.rst)
- [docs/source-zh/rst_source/examples/embodied/wan.rst](docs/source-zh/rst_source/examples/embodied/wan.rst)
- [docs/source-zh/rst_source/examples/world_model_index.rst](docs/source-zh/rst_source/examples/world_model_index.rst)
- [examples/embodiment/config/bwm_robotwin_adjust_bottle_ppo_openpi_pi05.yaml](examples/embodiment/config/bwm_robotwin_adjust_bottle_ppo_openpi_pi05.yaml)
- [examples/embodiment/config/env/bwm_robotwin_adjust_bottle.yaml](examples/embodiment/config/env/bwm_robotwin_adjust_bottle.yaml)
- [rlinf/envs/sim/world_model/backend/bwm.py](rlinf/envs/sim/world_model/backend/bwm.py)
- [rlinf/envs/sim/world_model/env.py](rlinf/envs/sim/world_model/env.py)
- [rlinf/envs/sim/world_model/registry.py](rlinf/envs/sim/world_model/registry.py)
- [tests/unit_tests/test_world_model_env.py](tests/unit_tests/test_world_model_env.py)

</details>



## Purpose and Scope

This document describes world model training and usage in RLinf—a framework for training Vision-Language-Action (VLA) policies using learned world models as simulators instead of traditional physics engines or real robots [docs/source-en/rst_source/examples/embodied/wan.rst:15-18](). World models generate video frames conditioned on actions, enabling closed-loop policy optimization through "imagined" rollouts using reinforcement learning algorithms like GRPO or PPO [docs/source-en/rst_source/examples/embodied/wan.rst:15-18](), as well as supervised fine-tuning (SFT) across multi-modal architectures such as **OpenSora**, **WAN**, **Cosmos3**, **DreamZero**, and **Boundless World Model (BWM)** [rlinf/models/embodiment/dreamzero/__init__.py:28-29](), [docs/source-en/rst_source/examples/embodied/bwm.rst:4-5]().

Sources: [docs/source-en/rst_source/examples/embodied/wan.rst:15-18](), [rlinf/models/embodiment/dreamzero/__init__.py:28-29](), [docs/source-en/rst_source/examples/embodied/bwm.rst:4-5]()

---

## World Model Architecture and System Mapping

World models in RLinf function as environment simulators and policy backbones, exposing a unified interface (`WorldModelEnv`) while internally leveraging video generation backends (e.g., `WanBackend`, `BwmBackend`) to predict future observations [rlinf/envs/sim/world_model/env.py:43-66](), [rlinf/envs/sim/world_model/backend/bwm.py:64-71]().

### System Components to Code Entity Mapping

The following diagram bridges conceptual world model components to their specific code implementations in the codebase.

**World Model System Mapping**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        ConceptEnv["World Model Environment"]
        ConceptInit["Initialization Data"]
        ConceptDynamics["Dynamics Pipeline"]
        ConceptSFT["Supervised Fine-Tuning Worker"]
        ConceptOpenSora["OpenSora World Model"]
        ConceptWan["WAN World Model"]
        ConceptBWM["Boundless World Model BWM"]
        ConceptDreamZero["DreamZero World Model"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        WorldModelEnv["WorldModelEnv"]
        WanBackend["WanBackend"]
        BwmBackend["BwmBackend"]
        OpenSoraBackend["OpenSoraBackend"]
        DreamZeroPolicy["DreamZeroPolicy"]
        FSDPVlaSftWorker["FSDPVlaSftWorker"]
        
        subgraph "ModelComponents" ["Model Components"]
            WanVideoPipeline["wan_video_action"]
            RobotwinActionBridge["RobotwinActionBridge"]
            RoboTwinT5RewardModel["RoboTwinT5RewardModel"]
            CausalWanModel["CausalWanModel"]
        end
    end

    ConceptEnv --> WorldModelEnv
    WorldModelEnv -- "uses" --> WanBackend
    WorldModelEnv -- "uses" --> BwmBackend
    WorldModelEnv -- "uses" --> OpenSoraBackend
    ConceptSFT --> FSDPVlaSftWorker
    ConceptDynamics --> DreamZeroPolicy
    
    ConceptWan --> WanBackend
    ConceptBWM --> BwmBackend
    ConceptOpenSora --> OpenSoraBackend

    WanBackend -- "uses" --> WanVideoPipeline
    BwmBackend -- "uses" --> WanVideoPipeline
    BwmBackend -- "uses" --> RobotwinActionBridge
    BwmBackend -- "uses" --> RoboTwinT5RewardModel
    DreamZeroPolicy -- "wraps" --> CausalWanModel
```
Sources: [rlinf/envs/sim/world_model/env.py:43-66](), [rlinf/envs/sim/world_model/backend/wan.py:34-36](), [rlinf/envs/sim/world_model/backend/bwm.py:64-105](), [rlinf/models/embodiment/dreamzero/__init__.py:85-121]()

---

## Backend Registry and Environment Implementation

The core execution environment for world model RL is `WorldModelEnv`, located in `rlinf/envs/sim/world_model/env.py` [rlinf/envs/sim/world_model/env.py:43-47](). It acts as a Gym-style environment whose dynamics are driven by a registered backend [rlinf/envs/sim/world_model/env.py:43-47]().

### Backend Registry Mechanism (`rlinf/envs/sim/world_model/registry.py`)
- Backends are registered dynamically via `register_backend` [rlinf/envs/sim/world_model/registry.py:71-84]().
- Built-in module mappings are stored in `_BUILTIN_MODULES` to defer heavy optional imports (such as `wan`, `opensora`, and `bwm`) until requested [rlinf/envs/sim/world_model/registry.py:40-44]().
- `get_backend` resolves case-insensitive strings and loads the corresponding module lazily [rlinf/envs/sim/world_model/registry.py:87-107]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        ConceptRegistry["Backend Lookup"]
        ConceptWanReg["Wan Module"]
        ConceptBwmReg["Bwm Module"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        GetBackend["get_backend"]
        RegistryDict["_REGISTRY"]
        BuiltinModules["_BUILTIN_MODULES"]
        WanModule["wan.py"]
        BwmModule["bwm.py"]
    end

    ConceptRegistry --> GetBackend
    GetBackend -- "checks" --> RegistryDict
    RegistryDict -- "miss" --> BuiltinModules
    BuiltinModules -- "imports" --> WanModule
    BuiltinModules -- "imports" --> BwmModule
    WanModule -- "registers" --> RegisterWan["register_backend('wan')"]
    BwmModule -- "registers" --> RegisterBwm["register_backend('bwm')"]
```
Sources: [rlinf/envs/sim/world_model/registry.py:36-107]()

### WorldModelEnv Configuration & Session Flow
- **Initialization**: `WorldModelEnv` reads `cfg.backend`, loads the reward model (`load_reward_model`), and builds the backend instance [rlinf/envs/sim/world_model/env.py:58-148]().
- **Reward Modes**: Supports `chunk` reward mode (per-frame scores) and `episode_window_max` (pays reward on the final step if peak score exceeds `success_reward_threshold`) [rlinf/envs/sim/world_model/env.py:92-98]().
- **Action Bridging**: Backends like `BwmBackend` integrate action bridges (`RobotwinActionBridge`) to translate policy joint commands into absolute end-effector poses or normalize formats required by the underlying diffusion DiT [rlinf/envs/sim/world_model/backend/bwm.py:64-94]().

Sources: [rlinf/envs/sim/world_model/env.py:43-149](), [rlinf/envs/sim/world_model/backend/bwm.py:64-105]()

---

## Policy Integration and Transformation

World model policies like `DreamZeroPolicy` and inference wrappers manage modality conversions between environment observations and model inputs [rlinf/models/embodiment/dreamzero/dreamzero_policy.py:32-118]().

### DreamZero Policy Transformation Flow
- **Modality Application (`apply`)**: Inputs (`batch.obs`) are mapped to model-specific keys (`video.image`, `state.state`, language key) and normalized via `ComposedModalityTransform` [rlinf/models/embodiment/dreamzero/dreamzero_policy.py:90-118]().
- **Padding & Chunking**: States and actions are padded to `max_state_dim` and `max_action_dim` so the underlying WAN action head processes uniform widths [rlinf/data/datasets/dreamzero/data_transforms/dream_transform.py:100-101]().
- **Unapplication (`unapply`)**: Model outputs are de-normalized, sliced back to environment DOF (e.g., 7 for LIBERO), and adjusted for relative/absolute action modes [rlinf/models/embodiment/dreamzero/dreamzero_policy.py:120-154]().

**DreamZero Training Flow**
```mermaid
sequenceDiagram
    participant P as "DreamZeroPolicy"
    participant T as "ComposedModalityTransform"
    participant M as "CausalWanModel"
    
    P->>T: "apply(batch.obs)"
    T-->>P: "normalized_input"
    P->>M: "forward(normalized_input)"
    M-->>P: "action_pred"
    P->>T: "unapply(action_pred)"
    T-->>P: "env_scale_actions"
```
Sources: [rlinf/models/embodiment/dreamzero/dreamzero_policy.py:32-168](), [rlinf/data/datasets/dreamzero/data_transforms/dream_transform.py:100-101]()

---

## SFT and Dataset Pipelines for World Models

Supervised fine-tuning (SFT) for embodied world models and VLA architectures is coordinated via `FSDPVlaSftWorker`, which dispatches data loading and model initialization based on the specified model type [docs/source-en/rst_source/examples/embodied/sft_dreamzero.rst:17-18]().

### SFT Worker and Dataset Integration Mapping

The following diagram bridges natural language concepts of world model data pipelines to code entities in `FSDPVlaSftWorker` and dataset builders.

**SFT and Dataset System Mapping**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        ConceptSFTWorker["VLA SFT Worker"]
        ConceptOpenPiData["OpenPI Dataloader Builder"]
        ConceptLingBotData["LingBotVLA Dataloader Builder"]
        ConceptDreamZeroData["DreamZero Dataloader Builder"]
        ConceptCosmosData["Cosmos3 Dataloader Builder"]
        ConceptEvo1Data["EVO1 Dataloader Builder"]
        ConceptFastWamData["FastWAM Dataloader Builder"]
        ConceptDatasetTransform["Composed Modality Transform"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        FSDPVlaSftWorker["FSDPVlaSftWorker"]
        BuildOpenPi["build_openpi_sft_dataloader"]
        BuildLingBot["build_lingbot_sft_dataloader"]
        BuildDreamZero["build_dreamzero_sft_dataloader"]
        BuildCosmos3["build_cosmos3_sft_dataloader"]
        BuildEvo1["build_evo1_sft_dataloader"]
        BuildFastWam["build_fastwam_sft_dataloader"]
        DreamZeroDataset["DreamZeroLeRobotDataset"]
        ComposedTransform["ComposedModalityTransform"]
    end

    ConceptSFTWorker --> FSDPVlaSftWorker
    ConceptOpenPiData --> BuildOpenPi
    ConceptLingBotData --> BuildLingBot
    ConceptDreamZeroData --> BuildDreamZero
    ConceptCosmosData --> BuildCosmos3
    ConceptEvo1Data --> BuildEvo1
    ConceptFastWamData --> BuildFastWam
    ConceptDatasetTransform --> ComposedTransform

    FSDPVlaSftWorker -- "builds for OPENPI" --> BuildOpenPi
    FSDPVlaSftWorker -- "builds for LINGBOTVLA" --> BuildLingBot
    FSDPVlaSftWorker -- "builds for DREAMZERO" --> BuildDreamZero
    FSDPVlaSftWorker -- "builds for COSMOS3" --> BuildCosmos3
    FSDPVlaSftWorker -- "builds for EVO1" --> BuildEvo1
    FSDPVlaSftWorker -- "builds for FASTWAM" --> BuildFastWam
    BuildDreamZero -- "uses" --> DreamZeroDataset
    DreamZeroDataset -- "applies" --> ComposedTransform
```
Sources: [rlinf/data/datasets/dreamzero/lerobot_dataset.py:60-65](), [rlinf/models/embodiment/dreamzero/__init__.py:155-156]()

### Dataset Sampling and Mixture Strategies
- **LeRobot Storage & Meta**: World model datasets (e.g., `LIBERO`, `DROID`, `Franka PnP`) follow LeRobot v2/v3 layouts and are parsed via `DreamZeroLeRobotDataset` [rlinf/data/datasets/dreamzero/lerobot_dataset.py:60-65]().
- **Metadata Generation**: Normalization stats are compiled using metadata loading utilities [rlinf/models/embodiment/dreamzero/__init__.py:152-154]().
- **Mixture SFT**: Supports multi-dataset sampling where configuration paths accept lists of dataset configurations with per-dataset embodiment tags and weights [docs/source-en/rst_source/examples/embodied/sft_dreamzero.rst:160-164]().

Sources: [rlinf/data/datasets/dreamzero/lerobot_dataset.py:60-65](), [rlinf/models/embodiment/dreamzero/__init__.py:152-154](), [docs/source-en/rst_source/examples/embodied/sft_dreamzero.rst:160-164]()

---

## Training Configuration and Deployment

World model training and reinforcement learning loops are configured via Hydra YAML configurations (`wan_libero_spatial.yaml`, `opensora_libero_spatial.yaml`, `bwm_robotwin_adjust_bottle.yaml`) [examples/embodiment/config/env/bwm_robotwin_adjust_bottle.yaml:1-65]().

### Key Configuration Parameters

| Parameter | Description | Citation |
| :--- | :--- | :--- |
| `wan_wm_hf_ckpt_path` | Path to the WAN world model HuggingFace checkpoint or local directory | [docs/source-en/rst_source/examples/embodied/wan.rst:201-203]() |
| `opensora_wm_hf_ckpt_path` | Path to the OpenSora world model HuggingFace checkpoint or local directory | [examples/embodiment/config/env/opensora_libero_spatial.yaml]() |
| `checkpoint_path` | Path to fine-tuned checkpoints (e.g., BWM weights `step-750.safetensors`) | [examples/embodiment/config/env/bwm_robotwin_adjust_bottle.yaml:48]() |
| `enable_offload` | Enables CPU offloading for diffusion/VLM components to prevent OOM | [rlinf/envs/sim/world_model/env.py:149]() |
| `num_inference_steps` | Number of denoising steps for the video generation world model (WAN/BWM) | [rlinf/envs/sim/world_model/backend/wan.py:100]() |
| `chunk` | Number of frames generated per step by the world model, should match VLA chunk size | [rlinf/envs/sim/world_model/env.py:124]() |
| `condition_frame_length` | Number of frames used as conditioning input for the world model | [rlinf/envs/sim/world_model/env.py:125]() |
| `image_size` | Output image resolution of the world model | [rlinf/envs/sim/world_model/env.py:126]() |
| `initial_image_path` | Path to the dataset containing initial frames for world model simulation | [rlinf/envs/sim/world_model/env.py:104]() |
| `reward_model` | Configuration for the reward model used with the world model | [rlinf/envs/sim/world_model/env.py:128]() |
| `VAE_path` | Path to VAE weights used by Wan and Bwm backends | [docs/source-en/rst_source/examples/embodied/wan.rst:195]() |

Sources: [docs/source-en/rst_source/examples/embodied/wan.rst:193-203](), [examples/embodiment/config/env/bwm_robotwin_adjust_bottle.yaml:41-65](), [rlinf/envs/sim/world_model/env.py:104-149]()

### Optimization and Hardware Execution
- **Torch Dynamo & Compiler**: PyTorch Dynamo limits (`cache_size_limit`, `recompile_limit`) are adjusted dynamically during DreamZero and Wan initialization to prevent recompilation halts during multistep flow scheduling [rlinf/models/embodiment/dreamzero/__init__.py:33-56]().
- **FSDP Parameter Promotion**: Scalar parameters are automatically promoted to 1-D tensors (`shape=[1]`) to comply with FSDP requirements [rlinf/models/embodiment/dreamzero/__init__.py:59-75]().
- **FSDP Configuration**: FSDP2 sharding strategies (`no_shard` for openpi architectures or `full_shard`), mixed-precision settings, and gradient checkpointing options are configured via `actor.fsdp_config` [examples/embodiment/config/bwm_robotwin_adjust_bottle_ppo_openpi_pi05.yaml:127-129]().
- **NPU Patches**: Specific patches are applied for Huawei Ascend NPU hardware when using the WAN backend to ensure compatibility and performance [rlinf/models/embodiment/dreamzero/patch/npu_patches.py](), [rlinf/envs/sim/world_model/backend/npu_patches.py]().

Sources: [rlinf/models/embodiment/dreamzero/__init__.py:33-75](), [examples/embodiment/config/bwm_robotwin_adjust_bottle_ppo_openpi_pi05.yaml:127-129](), [rlinf/models/embodiment/dreamzero/patch/npu_patches.py](), [rlinf/envs/sim/world_model/backend/npu_patches.py]()

---

# Page: Supervised Fine-Tuning (SFT)

# Supervised Fine-Tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/embodied/rlt.rst](docs/source-en/rst_source/examples/embodied/rlt.rst)
- [docs/source-en/rst_source/examples/embodied/sft_dreamzero.rst](docs/source-en/rst_source/examples/embodied/sft_dreamzero.rst)
- [docs/source-en/rst_source/examples/embodied/sft_openpi.rst](docs/source-en/rst_source/examples/embodied/sft_openpi.rst)
- [docs/source-zh/rst_source/examples/embodied/rlt.rst](docs/source-zh/rst_source/examples/embodied/rlt.rst)
- [docs/source-zh/rst_source/examples/embodied/sft_dreamzero.rst](docs/source-zh/rst_source/examples/embodied/sft_dreamzero.rst)
- [docs/source-zh/rst_source/examples/embodied/sft_openpi.rst](docs/source-zh/rst_source/examples/embodied/sft_openpi.rst)
- [examples/sft/config/behavior_sft_openpi_pi05.yaml](examples/sft/config/behavior_sft_openpi_pi05.yaml)
- [examples/sft/config/maniskill_rlt_stage1_sft_openpi_pi05.yaml](examples/sft/config/maniskill_rlt_stage1_sft_openpi_pi05.yaml)
- [examples/sft/config/realworld_rlt_stage1_sft_openpi_pi05.yaml](examples/sft/config/realworld_rlt_stage1_sft_openpi_pi05.yaml)
- [examples/sft/config/realworld_sft_openpi_dual_franka_tcp_rot6d.yaml](examples/sft/config/realworld_sft_openpi_dual_franka_tcp_rot6d.yaml)
- [rlinf/data/datasets/dreamzero/data_transforms/dream_transform.py](rlinf/data/datasets/dreamzero/data_transforms/dream_transform.py)
- [rlinf/models/embodiment/dreamzero/__init__.py](rlinf/models/embodiment/dreamzero/__init__.py)
- [rlinf/models/embodiment/dreamzero/dreamzero_policy.py](rlinf/models/embodiment/dreamzero/dreamzero_policy.py)
- [rlinf/models/embodiment/dreamzero/patch/npu_patches.py](rlinf/models/embodiment/dreamzero/patch/npu_patches.py)
- [rlinf/models/embodiment/dreamzero/patch/wan_video_vae.py](rlinf/models/embodiment/dreamzero/patch/wan_video_vae.py)
- [rlinf/models/embodiment/openpi/modules/model.py](rlinf/models/embodiment/openpi/modules/model.py)
- [rlinf/workers/sft/fsdp_vla_sft_worker.py](rlinf/workers/sft/fsdp_vla_sft_worker.py)

</details>



The Supervised Fine-Tuning (SFT) subsystem in RLinf provides distributed imitation learning infrastructure for pre-training and warm-starting vision-language-action (VLA) models, vision-language models (VLMs), and actor-critic value networks prior to reinforcement learning. This LEAF page details the implementation of SFT workers (`FSDPSftWorker`, `FSDPCfgWorker`, `FSDPVlaSftWorker`), execution data flows, Hydra-based configuration patterns in `examples/sft/config/`, dataset transforms, and normalization statistical toolkits.

---

## 1. SFT Worker Architecture

The SFT subsystem relies on distributed worker classes that inherit from both the Ray-based `Worker` abstraction and backend model managers like `FSDPModelManager`.

### Core Classes and Responsibilities

- **`FSDPSftWorker`**: Defined in [rlinf/workers/sft/fsdp_sft_worker.py:35](), this class acts as the base SFT worker. It configures batch parameters, manages gradient accumulation counts, initializes data loaders, and executes core training and evaluation iterations.
- **`FSDPCfgWorker`**: This class extends `FSDPSftWorker` to support Classifier-Free Guidance (CFG) training. It loads datasets with pre-computed advantages, utilizes mixture datasets for weighted sampling across multiple sources, and passes advantage labels into model forward passes.
- **`FSDPVlaSftWorker`**: Extends `FSDPSftWorker` to manage multimodal inputs for VLA models such as `OPENPI`, `LINGBOTVLA`, `DREAMZERO`, `COSMOS3`, `EVO1`, and `FASTWAM` [rlinf/workers/sft/fsdp_vla_sft_worker.py:27-82](). It also handles stateful dataloader checkpoint saving/loading (`data.pt` and `rng.pt`) [rlinf/workers/sft/fsdp_vla_sft_worker.py:113-151]().
- **`FSDPVlmSftWorker`**: Specialized worker for training and evaluating vision-language models on visual-QA datasets.

```mermaid
graph TD
    Worker["Worker"] --> FSDPSftWorker["rlinf.workers.sft.fsdp_sft_worker.FSDPSftWorker"]
    FSDPModelManager["FSDPModelManager"] --> FSDPSftWorker
    FSDPSftWorker --> FSDPCfgWorker["FSDPCfgWorker"]
    FSDPSftWorker --> FSDPVlaSftWorker["rlinf.workers.sft.fsdp_vla_sft_worker.FSDPVlaSftWorker"]
    FSDPSftWorker --> FSDPVlmSftWorker["FSDPVlmSftWorker"]
    FSDPVlaSftWorker --> ModelOPENPI["SupportedModel.OPENPI"]
    FSDPVlaSftWorker --> ModelLINGBOTVLA["SupportedModel.LINGBOTVLA"]
    FSDPVlaSftWorker --> ModelDREAMZERO["SupportedModel.DREAMZERO"]
    FSDPVlaSftWorker --> ModelCOSMOS3["SupportedModel.COSMOS3"]
    FSDPVlaSftWorker --> ModelEVO1["SupportedModel.EVO1"]
    FSDPVlaSftWorker --> ModelFASTWAM["SupportedModel.FASTWAM"]
```
*Figure 1: Worker inheritance hierarchy bridging natural language concepts to code entities (`FSDPSftWorker` [rlinf/workers/sft/fsdp_sft_worker.py:35](), `FSDPVlaSftWorker` [rlinf/workers/sft/fsdp_vla_sft_worker.py:27]()).*

Sources: [rlinf/workers/sft/fsdp_sft_worker.py:35-45](), [rlinf/workers/sft/fsdp_vla_sft_worker.py:27-82]()

---

## 2. Training Loop and Data Flow

The SFT execution lifecycle manages forward passes, gradient accumulation, metric reduction, and validation checks across distributed ranks.

### Execution Flow in `FSDPSftWorker` and Subclasses

1.  **Initialization (`__init__`)**: The worker sets the local PyTorch device using `os.environ["LOCAL_RANK"]`, validates global and micro-batch divisibility constraints for gradient accumulation, and builds training/validation data loaders.
2.  **Horizon Inference (`_infer_total_training_steps`)**: Automatically derives total training steps from epoch limits and dataloader size if not explicitly provided.
3.  **Model Setup (`init_worker`)**: Sets up model parameters and optimizers via `setup_model_and_optimizer()`, supporting optional parameter and gradient offloading.
4.  **Training Iteration (`run_training`)**: Loops through micro-batches up to `gradient_accumulation`, handling iterator exhaustion, epoch advancement, and model output extraction via `get_train_model_output` [rlinf/workers/sft/fsdp_vla_sft_worker.py:92-111]().

```mermaid
graph TD
    Init["FSDPSftWorker.init_worker"] --> Infer["_infer_total_training_steps"]
    Infer --> Setup["setup_model_and_optimizer"]
    Setup --> Train["FSDPSftWorker.run_training"]
    Train --> Before["before_micro_batch"]
    Before --> Next["next(self.data_iter)"]
    Next --> Output["FSDPVlaSftWorker.get_train_model_output"]
    Output --> Backward["BackwardAndOptimizerStep"]
```
*Figure 2: Execution data flow across initialization and micro-batch training steps (`FSDPSftWorker`, `FSDPVlaSftWorker.get_train_model_output` [rlinf/workers/sft/fsdp_vla_sft_worker.py:92-111]()).*

Sources: [rlinf/workers/sft/fsdp_sft_worker.py:35-180](), [rlinf/workers/sft/fsdp_vla_sft_worker.py:92-111]()

---

## 3. SFT Configurations and Examples

RLinf organizes SFT experiments using modular Hydra configurations located under `examples/sft/config/` and `tests/e2e_tests/sft/`. These configurations combine model definitions, FSDP sharding parameters, and dataset paths.

### Configuration Structure

A typical SFT configuration (such as `examples/sft/config/maniskill_rlt_stage1_sft_openpi_pi05.yaml` [examples/sft/config/maniskill_rlt_stage1_sft_openpi_pi05.yaml:1-123]() or `examples/sft/config/behavior_sft_openpi_pi05.yaml` [examples/sft/config/behavior_sft_openpi_pi05.yaml:1-114]()) uses Hydra defaults to import hardware and model templates:

```yaml
defaults:
  - model/pi0_5@actor.model
  - hybrid_engines/openpi_fsdp@actor.fsdp_config
  - override hydra/job_logging: stdout
```
Sources: [examples/sft/config/maniskill_rlt_stage1_sft_openpi_pi05.yaml:1-5](), [examples/sft/config/behavior_sft_openpi_pi05.yaml:1-5]()

### Key Hyperparameter Settings

-   **Batch Sizes**: Configured via `global_batch_size` and `micro_batch_size` at the actor level [examples/sft/config/maniskill_rlt_stage1_sft_openpi_pi05.yaml:36-41]().
-   **Mixed Precision Contract**: Separates master weights from computation dtypes in `fsdp_config` [docs/source-en/rst_source/examples/embodied/sft_openpi.rst:105-130]():
    ```yaml
    mixed_precision:
      param_dtype: bf16
      reduce_dtype: fp32
      buffer_dtype: fp32
    ```
    Sources: [examples/sft/config/maniskill_rlt_stage1_sft_openpi_pi05.yaml:114-118]()
-   **RLT Stage 1 Joint Training**: For methods utilizing RL Tokens (RLT), Stage 1 configurations such as `examples/sft/config/realworld_rlt_stage1_sft_openpi_pi05.yaml` [examples/sft/config/realworld_rlt_stage1_sft_openpi_pi05.yaml:1-116]() jointly optimize action prediction and RLT token transformers via a composite loss:
    $$\text{total\_loss} = \text{rlt\_loss} + \alpha \cdot \text{vla\_loss}$$
    Sources: [docs/source-en/rst_source/examples/embodied/rlt.rst:133-147]()

Sources: [examples/sft/config/maniskill_rlt_stage1_sft_openpi_pi05.yaml:1-123](), [examples/sft/config/behavior_sft_openpi_pi05.yaml:1-114](), [docs/source-en/rst_source/examples/embodied/sft_openpi.rst:105-130](), [examples/sft/config/realworld_rlt_stage1_sft_openpi_pi05.yaml:1-116](), [docs/source-en/rst_source/examples/embodied/rlt.rst:133-147]()

---

## 4. Dataset Transforms and Normalization Toolkit

Embodied SFT pipelines require precise scaling of continuous state and action vectors. RLinf integrates LeRobot dataset formats and specialized data pipelines and provides dedicated utilities for computing normalization statistics.

### Normalization Statistics Tool

The script `toolkits/lerobot/calculate_norm_stats.py` computes mean, standard deviation, min, max, and quantile ranges for observation states and target actions [docs/source-en/rst_source/examples/embodied/sft_openpi.rst:193-208]().

-   **Execution Syntax**:
    ```bash
    python toolkits/lerobot/calculate_norm_stats.py \
        --config-name pi0_realworld \
        --repo-id /path/to/realworld_franka_bin_relocation
    ```
    Sources: [docs/source-en/rst_source/examples/embodied/sft_openpi.rst:200-207]()
-   **Output**: Writes JSON files containing statistics to assets directories, which are loaded at runtime by OpenPI policy initializers [docs/source-en/rst_source/examples/embodied/sft_openpi.rst:84-87]().

### Dataset Compatibility and Transforms

LeRobot storage primitives and OpenPI data loaders manage episode indexing, frame mapping, and batch transformation for distributed training workers via specialized builders in `rlinf/data/datasets/openpi/` [rlinf/workers/sft/fsdp_vla_sft_worker.py:39-46]() and `rlinf/workers/sft/fsdp_sft_worker.py`. The `rlinf.models.embodiment.openpi.modules.model` module defines foundational observation containers like `Observation` [rlinf/models/embodiment/openpi/modules/model.py:100-112]() and image resizing/padding utilities (`resize_with_pad_torch`) [rlinf/models/embodiment/openpi/modules/model.py:42-47]() to handle multi-view camera inputs.

```mermaid
graph TD
    A["LeRobot Dataset"] --> B["rlinf.models.embodiment.openpi.modules.model.Observation"]
    B --> C["rlinf.models.embodiment.openpi.modules.model.resize_with_pad_torch"]
    C --> D["SFT DataLoader"]
    D --> E["rlinf.workers.sft.fsdp_vla_sft_worker.FSDPVlaSftWorker.build_dataloader"]
    E --> F["Model Forward / Loss Calculation"]

    subgraph toolkits/lerobot
        G["calculate_norm_stats.py"] --> A
    end
```
*Figure 3: Data flow from LeRobot datasets through `Observation` parsing and transformations to the SFT worker (`FSDPVlaSftWorker` [rlinf/workers/sft/fsdp_vla_sft_worker.py:27](), `Observation` [rlinf/models/embodiment/openpi/modules/model.py:100]()).*

Sources: [docs/source-en/rst_source/examples/embodied/sft_openpi.rst:134-208](), [rlinf/workers/sft/fsdp_vla_sft_worker.py:37-46](), [rlinf/models/embodiment/openpi/modules/model.py:42-112]()

---

# Page: Offline RL and Reward Models

# Offline RL and Reward Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/embodied/steam.rst](docs/source-en/rst_source/examples/embodied/steam.rst)
- [docs/source-en/rst_source/extending/reward_model.rst](docs/source-en/rst_source/extending/reward_model.rst)
- [docs/source-zh/rst_source/examples/embodied/steam.rst](docs/source-zh/rst_source/examples/embodied/steam.rst)
- [docs/source-zh/rst_source/extending/reward_model.rst](docs/source-zh/rst_source/extending/reward_model.rst)
- [examples/embodiment/config/maniskill_ppo_mlp_shaped_vlm.yaml](examples/embodiment/config/maniskill_ppo_mlp_shaped_vlm.yaml)
- [examples/embodiment/config/maniskill_ppo_mlp_vlm_trend_reward_sglang.yaml](examples/embodiment/config/maniskill_ppo_mlp_vlm_trend_reward_sglang.yaml)
- [examples/offline_rl/config/cfg_rl_openpi.yaml](examples/offline_rl/config/cfg_rl_openpi.yaml)
- [examples/offline_rl/config/steam_compute_advantages_ensemble.yaml](examples/offline_rl/config/steam_compute_advantages_ensemble.yaml)
- [examples/offline_rl/config/steam_value_model_sft.yaml](examples/offline_rl/config/steam_value_model_sft.yaml)
- [rlinf/models/embodiment/reward/__init__.py](rlinf/models/embodiment/reward/__init__.py)
- [rlinf/models/embodiment/reward/robotwin_t5_reward_model.py](rlinf/models/embodiment/reward/robotwin_t5_reward_model.py)

</details>



This page explains the offline reinforcement learning (RL) workflows and reward modeling infrastructure in `RLinf`. It covers offline policy optimization methodologies including RECAP (advantage-conditioned policy optimization) and STEAM (Sequence-based Training with Ensemble Advantage Models), value-model supervised fine-tuning via `FSDPValueSftWorker`, and reward workers spanning standard rule-based evaluation, online VLM trend rewards, and API-backed reward integrations.

---

## 1. Offline RL Workflows: RECAP and STEAM

`RLinf` provides robust offline RL training pipelines designed for scenarios where large-scale online data collection is costly or impractical, such as real-world robotic manipulation. The two primary offline paradigms implemented are **RECAP** (RL with Experience and Corrections via Advantage-conditioned Policies) and **STEAM** (Sequence-based Training with Ensemble Advantage Models).

### RECAP Workflow Structure
RECAP operates through a sequential 4-stage pipeline that eliminates online environment interaction during policy optimization:
1. **Compute Returns**: Inverse-calculates discounted returns $G_t = r_t + \gamma \cdot G_{t+1}$ for trajectories, writing sidecar parquet files without altering raw data [docs/source-en/rst_source/examples/embodied/recap.rst:64-66]().
2. **Value Model SFT (`FSDPValueSftWorker`)**: Trains a VLM-backed value model to predict normalized returns from multi-view observations and language prompts [docs/source-en/rst_source/examples/embodied/recap.rst:67-68]().
3. **Compute Advantages**: Evaluates N-step lookahead advantages $A_t = \text{normalize}(r_{t:t+N}) + \gamma^N \cdot V(o_{t+N}) - V(o_t)$ and tags samples as positive or negative based on quantile thresholds [docs/source-en/rst_source/examples/embodied/recap.rst:69-70]().
4. **Classifier-Free Guidance (CFG) Training**: Fine-tunes policy models (e.g., OpenPI `pi0.5`) by conditioning on high-advantage (positive) samples while treating low-advantage samples as unconditional inputs [docs/source-en/rst_source/examples/embodied/recap.rst:71-72]().

### STEAM Workflow Structure
STEAM extends offline learning by utilizing pairwise comparative datasets and ensemble advantage calculations, aggregating multiple value estimators to stabilize advantage targets before executing CFG or behavior-cloning policy updates [docs/source-en/rst_source/examples/embodied/steam.rst:4-8]().

Title: "RECAP Offline Training Stages to Code Mapping"
```mermaid
graph TD
    ComputeReturnsStage["ComputeReturnsStage"] -->|"returns_{tag}.parquet"| FSDPValueSftWorker["FSDPValueSftWorker"]
    FSDPValueSftWorker -->|"ValueModelCheckpoint"| ComputeAdvantagesStage["ComputeAdvantagesStage"]
    ComputeAdvantagesStage -->|"advantages_{tag}.parquet"| OpenPIPolicyTrainer["OpenPIPolicyTrainer"]
```

Sources: `docs/source-en/rst_source/examples/embodied/recap.rst`, `docs/source-en/rst_source/examples/embodied/steam.rst`, `rlinf/workers/sft/fsdp_value_sft_worker.py`

---

## 2. Value Model Supervised Fine-Tuning (`FSDPValueSftWorker`)

Value model training is encapsulated by `FSDPValueSftWorker`, which inherits from both `FSDPModelManager` and `Worker` to leverage Fully Sharded Data Parallelism [rlinf/workers/sft/fsdp_value_sft_worker.py:44-50]().

### Key Components and Methods
- **`__init__`**: Initializes the FSDP worker, configures device placement via `os.environ.get("LOCAL_RANK")`, and constructs multi-dataset loaders using `build_dataloader()` [rlinf/workers/sft/fsdp_value_sft_worker.py:51-63]().
- **`model_provider_func`**: Instantiates the value-critic backbone model via `get_model(self.cfg.actor.model)` [rlinf/workers/sft/fsdp_value_sft_worker.py:77-78]().
- **Evaluation & Correlation**: Computes Spearman rank correlations between predicted values and ground-truth returns across distributed ranks using `_compute_spearman` and `_gather_eval_array` [rlinf/workers/sft/fsdp_value_sft_worker.py:81-140]().
- **Dataset Integration**: Consumes datasets from `ValueDataLoaderImpl` and `ValueMixtureDataset` [rlinf/data/datasets/recap/value_dataset.py]() defined in RECAP data modules. The `build_dataloader` method [rlinf/workers/sft/fsdp_value_sft_worker.py:141-182]() handles tokenizer resolution and dataset loading.

Title: "FSDPValueSftWorker Architecture and Dependencies"
```mermaid
graph TD
    FSDPValueSftWorker["FSDPValueSftWorker"] -->|Inherits| FSDPModelManager["FSDPModelManager"]
    FSDPValueSftWorker -->|Inherits| Worker["Worker"]
    FSDPValueSftWorker -->|LoadsData| ValueMixtureDataset["ValueMixtureDataset"]
    FSDPValueSftWorker -->|ComputesCorrelation| _compute_spearman["_compute_spearman"]
```

Sources: `rlinf/workers/sft/fsdp_value_sft_worker.py`, `rlinf/data/datasets/recap/value_dataset.py`

---

## 3. Reward Worker Subsystem

`RLinf` partitions reward computation into modular workers depending on whether training is agentic reasoning or embodied robotic control, and whether inference uses local models or remote APIs.

### Reward Workers (`RewardWorker` & `EmbodiedRewardWorker`)
- **`RewardWorker`**: Designed for reasoning and agentic text/token rollouts [rlinf/workers/reward/reward_worker.py:46-48](). It pulls `RolloutResult` batches from an `input_channel`, applies rule-based reward functions (via `get_rule_based_reward_class` [rlinf/workers/reward/reward_worker.py:71-75]()) or reward models, optionally executes down-sampling (`down_sample_batch` [rlinf/workers/reward/reward_worker.py:122-124]()), and pushes processed results to an `output_channel` [rlinf/workers/reward/reward_worker.py:80-132]().
- **`EmbodiedRewardWorker`**: Manages online reward evaluation for embodied trajectories, supporting both local execution and real-world standalone setups [rlinf/workers/reward/reward_worker.py:160-170]().

### API Reward Worker (`EmbodiedAPIRewardWorker`)
`EmbodiedAPIRewardWorker` enables scalable reward inference by delegating VLM evaluation to OpenAI-compatible HTTP endpoints.

- **Initialization**: Asserts batch divisibility across the world size, validates `reward.api.api_base`, and configures an `InferenceHTTPClient`.
- **Image Payload Conversion**: Transforms raw tensors, PIL images, or NumPy observation frames into base64-encoded JPEG data URLs.
- **Input Building**: Relies on `BufferedVLMInputBuilder` and `get_reward_parser` to assemble multi-view history window prompts and parse model text completions into scalar reward tensors.

Title: "Reward Worker Pipeline and Data Flow"
```mermaid
graph TD
    RolloutChannel["input_channel"] --> RewardWorker["RewardWorker"]
    RewardWorker --> RuleBasedReward["_compute_rule_based_rewards"]
    EmbodiedAPIRewardWorker["EmbodiedAPIRewardWorker"] --> InferenceHTTPClient["InferenceHTTPClient"]
    InferenceHTTPClient -->|Base64DataURL| APIServer["APIServer"]
```

Sources: `rlinf/workers/reward/reward_worker.py`

---

## 4. VLM Trend Reward, Input Builders, and Parsing

For complex temporal robotic tasks, `RLinf` implements VLM trend reward mechanisms that evaluate short history windows (e.g., 5-frame multi-view sequences) [docs/source-en/rst_source/extending/reward_model.rst:111-115]().

### Reward Model Registry & Implementations
The reward model registry supports four primary variants [rlinf/models/embodiment/reward/__init__.py:31-36]():
- **`resnet` (`ResNetRewardModel`)**: Single-frame binary classifier outputting sigmoid probabilities for frame-level success detection [docs/source-en/rst_source/extending/reward_model.rst:166-166]().
- **`vlm` (`VLMRewardModel`)**: Evaluates current single-step observations via a Vision-Language Model [docs/source-en/rst_source/extending/reward_model.rst:167-167]().
- **`buffered_vlm` (`BufferedVLMRewardModel`)**: Evaluates temporal history windows maintained by environment workers, combined with VLM Trend reward plugins [docs/source-en/rst_source/extending/reward_model.rst:168-171]().
- **`shaped_vlm` (`ShapedVLMRewardModel`)**: Loads separate Potential and Success LoRA adapters, applies the scalar potential head, and maintains episode-local shaping state [docs/source-en/rst_source/extending/reward_model.rst:172-174]().

The `VLMRewardModel` class [rlinf/models/embodiment/reward/vlm_reward_model.py:47-50]() loads a VLM and its processor, optionally applying LoRA adapters [rlinf/models/embodiment/reward/vlm_reward_model.py:135-179](). It uses `_generate_and_parse_rewards` [rlinf/models/embodiment/reward/vlm_reward_model.py:104-115]() to generate text outputs and parse them into rewards.

### Input Builders & Parsing VLM Outputs
- **`BaseVLMInputBuilder` & `BufferedVLMInputBuilder`**: Located in `rlinf/models/embodiment/reward/vlm_reward_utils/input_builder.py` [rlinf/models/embodiment/reward/vlm_reward_utils/input_builder.py](), these classes extract frame observations (`extract_images` [rlinf/models/embodiment/reward/vlm_reward_utils/input_builder.py:46-70]()) and format prompt sequences for VLM evaluation. `BufferedVLMInputBuilder` [rlinf/models/embodiment/reward/vlm_reward_utils/input_builder.py:175-177]() specifically handles history buffers.
- **`VLMTrendRewardParser`**: Processes textual responses generated by VLM reward models using JSON extraction and regex fallback matching. It identifies labels like `positive`, `negative`, or `unclear` [docs/source-en/rst_source/extending/reward_model.rst:111-114]() and maps them to numeric rewards based on configured weights (`positive_reward`, `negative_reward`, `unclear_reward`, `invalid_reward`) [examples/embodiment/config/maniskill_ppo_mlp_vlm_trend_reward_sglang.yaml:217-220]().

### Preprocessing Pipelines
Raw episode pickles collected during training are preprocessed into structured datasets using `examples/reward/vlm_trend/preprocess_reward_dataset.py`, which slices episodes into synchronized dual-view frame windows and outputs JSONL training manifests [docs/source-en/rst_source/extending/reward_model.rst:111-137](). For ResNet reward models, `examples/reward/preprocess_reward_dataset.py` [examples/reward/preprocess_reward_dataset.py:15-21]() extracts `main_images` and builds binary labels from `info["success"]` [examples/reward/preprocess_reward_dataset.py:109-111](), saving them as `.pt` files following the `RewardDatasetPayload` schema [rlinf/data/datasets/reward_model.py]().

Title: "VLM Trend Reward Pipeline"
```mermaid
graph TD
    RawPickleEpisodes["RawPickleEpisodes"] --> PreprocessScript["examples/reward/vlm_trend/preprocess_reward_dataset.py"]
    PreprocessScript --> WindowSegments["WindowSegments (JSONL/PKL)"]
    WindowSegments --> BufferedVLMRewardModel["BufferedVLMRewardModel"]
    BufferedVLMRewardModel --> VLMTrendRewardParser["VLMTrendRewardParser"]
    VLMTrendRewardParser --> ScalarRewards["ScalarRewards"]
```

Sources: `rlinf/models/embodiment/reward/__init__.py`, `rlinf/models/embodiment/reward/vlm_reward_model.py`, `rlinf/models/embodiment/reward/vlm_reward_utils/input_builder.py`, `docs/source-en/rst_source/extending/reward_model.rst`, `examples/reward/preprocess_reward_dataset.py`, `examples/embodiment/config/maniskill_ppo_mlp_vlm_trend_reward_sglang.yaml`

---

# Page: Diffusion Model Training

# Diffusion Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/video_models.rst](docs/source-en/rst_source/examples/video_models.rst)
- [docs/source-zh/rst_source/examples/video_models.rst](docs/source-zh/rst_source/examples/video_models.rst)
- [requirements/embodied/models/diffusion.txt](requirements/embodied/models/diffusion.txt)
- [rlinf/envs/sim/diffusion/rewards/visual/ocr.py](rlinf/envs/sim/diffusion/rewards/visual/ocr.py)
- [rlinf/models/diffusion/sd3/stable_diffusion3.py](rlinf/models/diffusion/sd3/stable_diffusion3.py)
- [rlinf/models/diffusion/wan/base.py](rlinf/models/diffusion/wan/base.py)
- [rlinf/models/embodiment/base_policy.py](rlinf/models/embodiment/base_policy.py)
- [rlinf/utils/pinned_offload.py](rlinf/utils/pinned_offload.py)
- [rlinf/workers/actor/fsdp_nft_policy_worker.py](rlinf/workers/actor/fsdp_nft_policy_worker.py)
- [tests/e2e_tests/embodied/libero_object_nft_openpi.yaml](tests/e2e_tests/embodied/libero_object_nft_openpi.yaml)
- [tests/e2e_tests/embodied/libero_spatial_ppo_openpi.yaml](tests/e2e_tests/embodied/libero_spatial_ppo_openpi.yaml)

</details>



This wiki page details the implementation, architecture, and reinforcement learning fine-tuning orchestration for diffusion and video generation models within RLinf. It covers the generative policy classes under `rlinf/models/diffusion` (specifically Stable Diffusion 3 and Wan 2.2), the Diffusion-NFT (Noise Flow Tuning / Normalizing Flow Tuning) reinforcement learning framework, reward modeling with PaddleOCR (`rlinf/envs/sim/diffusion/rewards/visual/ocr.py()`), and distributed training execution via `EmbodiedNFTFSDPPolicy` (`rlinf/workers/actor/fsdp_nft_policy_worker.py()`).

---

## 1. Diffusion Policy Architectures (`rlinf/models/diffusion`)

RLinf implements diffusion-based generative models for image and video synthesis through dedicated policy classes conforming to `BasePolicy` (`rlinf/models/embodiment/base_policy.py()`). The primary architectures include Stable Diffusion 3 (`StableDiffusion3`) and Wan 2.2 (`Wan22Model`), which support both standard denoising rollouts and reinforcement learning updates via `ForwardType.NFT` [rlinf/models/diffusion/sd3/stable_diffusion3.py:84-118](), [rlinf/models/diffusion/wan/base.py:70-146]().

```mermaid
graph TD
    sub0["Input Prompt / Latents"] --> sub1["BasePolicy.forward(forward_type)"]
    sub1 --> sub2{"ForwardType"}
    sub2 -->|DEFAULT| sub3["default_forward() / Denoising Rollout"]
    sub2 -->|NFT| sub4["nft_forward() / Velocity Prediction"]
    sub3 --> sub5["Generated Latents / Media Tensor"]
    sub4 --> sub6["Velocity Prediction v_theta"]

    style sub0 fill:none,stroke:#000,stroke-width:1px
    style sub1 fill:none,stroke:#000,stroke-width:1px
    style sub2 fill:none,stroke:#000,stroke-width:1px
    style sub3 fill:none,stroke:#000,stroke-width:1px
    style sub4 fill:none,stroke:#000,stroke-width:1px
    style sub5 fill:none,stroke:#000,stroke-width:1px
    style sub6 fill:none,stroke:#000,stroke-width:1px
```

*Figure 1: Policy forward dispatch structure for diffusion models in RLinf.*

### Stable Diffusion 3 (`StableDiffusion3`)
* **Configuration (`StableDiffusion3Config`)**: Manages model paths, resolutions, step counts, guidance scales, and LoRA adaptation settings (`use_lora`, `lora_rank`, `target_modules`) [rlinf/models/diffusion/sd3/stable_diffusion3.py:37-71]().
* **Execution Modes**: `default_forward()` executes multi-step sampling and calculates log probabilities across denoising steps, while `nft_forward()` computes velocity predictions for explicitly provided noisy latents [rlinf/models/diffusion/sd3/stable_diffusion3.py:120-184]().

### Wan 2.2 Video Policy (`Wan22Model`)
* **Configuration (`Wan22Config`)**: Configures video generation dimensions (`resolution`, `num_frames`), conditioning modes (`t2v`, `ti2v`), weight formats (`diffusers`, `vidar`), and transformer compilation options [rlinf/models/diffusion/wan/base.py:28-68]().
* **Memory Management**: Offloads auxiliary modules (`vae`, `text_encoder`, `image_encoder`) when operating in reference-only mode (`prepare_nft_reference_model()`) to conserve VRAM during RL training [rlinf/models/diffusion/wan/base.py:97-104]().

Sources: `rlinf/models/diffusion/sd3/stable_diffusion3.py:37-184]`, `rlinf/models/diffusion/wan/base.py:28-146]`, `rlinf/models/embodiment/base_policy.py:19-30`

---

## 2. Diffusion-NFT and Policy Worker Execution

Fine-tuning diffusion models with reinforcement learning uses the Diffusion-NFT framework implemented via `EmbodiedNFTFSDPPolicy` (`rlinf/workers/actor/fsdp_nft_policy_worker.py()`). This worker manages both the main trainable actor model and a replicated rollout/reference model state (`rollout_model_state_dict`) to support off-policy updates and EMA weight synchronization [rlinf/workers/actor/fsdp_nft_policy_worker.py:36-109]().

```mermaid
graph TD
    nft0["EmbodiedNFTFSDPPolicy.init_worker()"] --> nft1["super().init_worker()"]
    nft1 --> nft2["init_rollout_model()"]
    nft2 --> nft3{"tau < 1.0?"}
    nft3 -->|Yes| nft4["Clone Full State Dict for Rollout / EMA"]
    nft3 -->|No| nft5["Skip Replicated Rollout State"]
    nft4 --> nft6["Save / Restore via nft_rollout_state.pt"]
    nft5 --> nft6

    style nft0 fill:none,stroke:#000,stroke-width:1px
    style nft1 fill:none,stroke:#000,stroke-width:1px
    style nft2 fill:none,stroke:#000,stroke-width:1px
    style nft3 fill:none,stroke:#000,stroke-width:1px
    style nft4 fill:none,stroke:#000,stroke-width:1px
    style nft5 fill:none,stroke:#000,stroke-width:1px
    style nft6 fill:none,stroke:#000,stroke-width:1px
```

*Figure 2: Initialization and rollout model state handling in `EmbodiedNFTFSDPPolicy`.*

### Key Methods and Lifecycles:
* **Offloading & Loading (`offload_param_and_grad`, `load_param_and_grad`)**: Piggybacks on FSDP parameter offloading to move `rollout_model_state_dict` between GPU and host pinned memory, avoiding out-of-memory errors during trajectory collection [rlinf/workers/actor/fsdp_nft_policy_worker.py:48-90]().
* **Checkpoint Persistence (`save_checkpoint`, `load_checkpoint`)**: Serializes and restores the replicated NFT EMA weights alongside standard training states via `nft_rollout_state.pt` [rlinf/workers/actor/fsdp_nft_policy_worker.py:110-149]().

Sources: `rlinf/workers/actor/fsdp_nft_policy_worker.py:36-149`

---

## 3. Diffusion Environments and OCR Reward Backends

RLinf adapts generative media tasks into single-step reinforcement learning environments under `rlinf/envs/sim/diffusion`. The environment samples a text prompt during `reset()`, generates an image or video via rollout workers, and evaluates the output using reward backends such as optical character recognition (`OCRRewardBackend`) [docs/source-en/rst_source/examples/video_models.rst:70-114]()

```mermaid
graph TD
    rew0["OCRRewardBackend.score(outputs, records)"] --> rew1["Extract task_description target text"]
    rew1 --> rew2["Convert tensor outputs to image batch"]
    rew2 --> rew3["OCRScorer.score_image(image, target)"]
    rew3 --> rew4["PaddleOCR text recognition"]
    rew4 --> rew5["Levenshtein Distance calculation"]
    rew5 --> rew6["Normalized Reward Tensor r_OCR"]

    style rew0 fill:none,stroke:#000,stroke-width:1px
    style rew1 fill:none,stroke:#000,stroke-width:1px
    style rew2 fill:none,stroke:#000,stroke-width:1px
    style rew3 fill:none,stroke:#000,stroke-width:1px
    style rew4 fill:none,stroke:#000,stroke-width:1px
    style rew5 fill:none,stroke:#000,stroke-width:1px
    style rew6 fill:none,stroke:#000,stroke-width:1px
```

*Figure 3: Execution pipeline for image and video OCR reward scoring.*

### OCR Scoring Mechanics (`OCRScorer`):
* **Thread-Safe Initialization**: Uses `_paddleocr_init_lock()` to serialize model downloads and initialization across concurrent processes sharing the `~/.paddleocr` cache [rlinf/envs/sim/diffusion/rewards/visual/ocr.py:31-42]().
* **Levenshtein Normalization**: Computes normalized reward scores based on edit distances between recognized text strings and target substrings extracted from prompts [rlinf/envs/sim/diffusion/rewards/visual/ocr.py:74-101]().

Sources: `rlinf/envs/sim/diffusion/rewards/visual/ocr.py:31-135]`, `docs/source-en/rst_source/examples/video_models.rst:70-148`

---

## 4. Memory Optimization and Pinned CPU Offloading

Training large diffusion models alongside environment rollouts requires strict memory management. RLinf provides a context manager for accelerator-agnostic pinned CPU memory offloading (`pinned_offload_context`) in `rlinf/utils/pinned_offload.py()` [rlinf/utils/pinned_offload.py:15-105]().

```mermaid
graph TD
    pin0["pinned_offload_context()"] --> pin1["Patch torch.Tensor.to() process-wide"]
    pin1 --> pin2["Intercept accelerator -> CPU Tensor.to()"]
    pin2 --> pin3{"Device is CPU?"}
    pin3 -->|Yes| pin4["Allocate pin_memory=True CPU buffer"]
    pin3 -->|No| pin5["Execute original Tensor.to()"]
    pin4 --> pin6["buffer.copy_(tensor) with high PCIe bandwidth"]

    style pin0 fill:none,stroke:#000,stroke-width:1px
    style pin1 fill:none,stroke:#000,stroke-width:1px
    style pin2 fill:none,stroke:#000,stroke-width:1px
    style pin3 fill:none,stroke:#000,stroke-width:1px
    style pin4 fill:none,stroke:#000,stroke-width:1px
    style pin5 fill:none,stroke:#000,stroke-width:1px
    style pin6 fill:none,stroke:#000,stroke-width:1px
```

*Figure 4: Pinned memory offload workflow during model state transfers.*

Sources: `rlinf/utils/pinned_offload.py:15-106`

---

# Page: Agentic and Reasoning RL

# Agentic and Reasoning RL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/agentic/searchr1/qwen2.5.rst](docs/source-en/rst_source/examples/agentic/searchr1/qwen2.5.rst)
- [docs/source-zh/rst_source/examples/agentic/searchr1/qwen2.5.rst](docs/source-zh/rst_source/examples/agentic/searchr1/qwen2.5.rst)
- [examples/agent/searchr1/train.py](examples/agent/searchr1/train.py)
- [rlinf/agents/searchr1/searchr1_agent_loop.py](rlinf/agents/searchr1/searchr1_agent_loop.py)
- [rlinf/runners/agent_runner.py](rlinf/runners/agent_runner.py)
- [rlinf/runners/reasoning_runner.py](rlinf/runners/reasoning_runner.py)
- [rlinf/workers/agent/agent_loop.py](rlinf/workers/agent/agent_loop.py)

</details>



This page provides a high-level overview of the agentic and reasoning reinforcement learning infrastructure in RLinf. It covers multi-turn agentic execution loops, complex reasoning benchmarks, tool-augmented workflows, multi-agent coordination architectures, and integrations with frameworks like AgentLightning.

As a parent page, this section introduces the core concepts and links to detailed child pages:
- [Agentic Training Pipeline](#7.1) — ReasoningRunner, AgentRunner, agent loops, critic-actor coordination, reward computation
- [Reasoning Tasks and Workflows](#7.2) — SearchR1, rStar2, math reasoning, VQA, online coding RL, AgentLightning Calc-X, tool servers, evaluation
- [Multi-Agent Systems](#7.3) — WideSeek-R1 multi-agent training, MA Megatron actor, coordination, AgentLightning integration

---

## 7.1. Agentic Training Pipeline

The agentic training pipeline manages multi-turn interaction loops, asynchronous trajectory rollout generation, and parameter synchronization between inference engines and distributed training actors. Specialized runners such as `ReasoningRunner` [rlinf/runners/reasoning_runner.py:54-56]() and `AgentRunner` [rlinf/runners/agent_runner.py:43-60]() coordinate trajectory collection, model updates, and multi-turn message handling. Within this architecture, the `AgentLoopWorker` processes sequential queries, handles multi-turn LLM generation, and executes stateful or stateless tool calls via communication channels [rlinf/workers/agent/agent_loop.py:82-88]().

For detailed technical specifications on runner architectures, worker initialization, and execution loops, see [Agentic Training Pipeline](#7.1).

**Diagram: Agentic Training Pipeline Component Mapping**

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        PromptDataset["PromptDataset"] --> AgentRunner["AgentRunner"]
        AgentRunner --> SGLangWorker["SGLangWorker"]
    end

    subgraph CodeEntitySpace
        SGLangWorker --> AgentLoopWorker["AgentLoopWorker"]
        AgentLoopWorker --> MegatronActor["MegatronActor"]
    end
```
Sources: `[rlinf/runners/agent_runner.py:43-60]()`, `[rlinf/runners/reasoning_runner.py:54-56]`, `[rlinf/workers/agent/agent_loop.py:82-88]()`

---

## 7.2. Reasoning Tasks and Workflows

RLinf supports a broad spectrum of reasoning and agentic tasks. These span advanced mathematical reasoning, vision-language question answering (VQA) on geometric problems, online code completion reinforcement learning, web-search tool invocation via Search-R1 [examples/agent/searchr1/train.py:38-147](), Python-tool assisted reasoning via rStar2, and AgentLightning Calc-X integrations. 

These workflows combine modular dataset definitions, specialized tool workers such as `SearchToolWorker` [examples/agent/searchr1/train.py:21-21](), and domain-specific validation checks implemented in agent loops like `Searchr1AgentLoopWorker` [rlinf/agents/searchr1/searchr1_agent_loop.py:32-35]() to optimize multi-turn reasoning traces and response correctness.

For comprehensive documentation on supported tasks, configuration files, and evaluation scripts, see [Reasoning Tasks and Workflows](#7.2).

**Diagram: Reasoning Task Execution Flow**

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        TaskPrompt["TaskPrompt"] --> ReasoningRunner["ReasoningRunner"]
        ReasoningRunner --> SGLangRolloutWorker["SGLangRolloutWorker"]
    end

    subgraph CodeEntitySpace
        SGLangRolloutWorker --> Searchr1AgentLoopWorker["Searchr1AgentLoopWorker"]
        Searchr1AgentLoopWorker --> MegatronActor["MegatronActor"]
        MegatronActor --> RewardModel["RewardWorker"]
    end
```
Sources: `[examples/agent/searchr1/train.py:21-147]()`, `[rlinf/agents/searchr1/searchr1_agent_loop.py:32-35]()`, `[rlinf/runners/reasoning_runner.py:54-56]()`

---

## 7.3. Multi-Agent Systems

Multi-agent training workflows in RLinf facilitate collaborative and competitive reasoning architectures such as WideSeek-R1 for broad information seeking and scalable document retrieval. The framework supplies specialized multi-agent actor workers such as `MAMegatronActor` [examples/agent/searchr1/train.py:32-32]() and `MAFSDPActor` [examples/agent/searchr1/train.py:31-31](), alongside decentralized communication mechanisms to scale across multi-node clusters using `AgentRunner` [rlinf/runners/agent_runner.py:43-60](). Furthermore, integration with the AgentLightning framework enables complex multi-agent execution graphs to be orchestrated natively alongside distributed reinforcement learning backends.

For comprehensive details on multi-agent training pipelines and cluster coordination, see [Multi-Agent Systems](#7.3).

**Diagram: Multi-Agent System Entity Mapping**

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        MultiAgentPrompt["MultiAgentPrompt"] --> WideSeekR1Agent["WideSeek-R1 Agent"]
        WideSeekR1Agent --> ToolWorker["ToolWorker"]
    end

    subgraph CodeEntitySpace
        ToolWorker --> AgentLoopWorker["AgentLoopWorker"]
        AgentLoopWorker --> MAMegatronActor["MAMegatronActor"]
        MAMegatronActor --> AgentRunner["AgentRunner"]
    end
```
Sources: `[examples/agent/searchr1/train.py:31-32]()`, `[rlinf/runners/agent_runner.py:43-60]()`, `[rlinf/workers/agent/agent_loop.py:82-88]()`

---

# Page: Agentic Training Pipeline

# Agentic Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/agent-e2e-tests.yml](.github/workflows/agent-e2e-tests.yml)
- [.github/workflows/ci-tests.yml](.github/workflows/ci-tests.yml)
- [docs/source-en/rst_source/examples/agentic/searchr1/qwen2.5.rst](docs/source-en/rst_source/examples/agentic/searchr1/qwen2.5.rst)
- [docs/source-zh/rst_source/examples/agentic/searchr1/qwen2.5.rst](docs/source-zh/rst_source/examples/agentic/searchr1/qwen2.5.rst)
- [examples/agent/searchr1/train.py](examples/agent/searchr1/train.py)
- [examples/reward/preprocess_reward_dataset.py](examples/reward/preprocess_reward_dataset.py)
- [pyproject.toml](pyproject.toml)
- [requirements/agentic/sglang_0.5.4_cu12.txt](requirements/agentic/sglang_0.5.4_cu12.txt)
- [rlinf/agents/searchr1/searchr1_agent_loop.py](rlinf/agents/searchr1/searchr1_agent_loop.py)
- [rlinf/hybrid_engines/megatron/megatron_model_manager.py](rlinf/hybrid_engines/megatron/megatron_model_manager.py)
- [rlinf/runners/agent_runner.py](rlinf/runners/agent_runner.py)
- [rlinf/runners/reasoning_runner.py](rlinf/runners/reasoning_runner.py)
- [rlinf/workers/agent/agent_loop.py](rlinf/workers/agent/agent_loop.py)
- [rlinf/workers/reward/reward_worker.py](rlinf/workers/reward/reward_worker.py)
- [tests/unit_tests/test_data.py](tests/unit_tests/test_data.py)

</details>



## Purpose and Scope

This page provides full technical documentation for the agentic and reasoning Reinforcement Learning (RL) training pipelines in RLinf. It covers the core runner architectures (`ReasoningRunner`, `AgentRunner`, `CodingOnlineRLRunner`, and `OfflineRunner`), multi-turn agent loops via `AgentLoopWorker`, critic-actor coordination, loss formulations, reward computation, and distributed weight synchronization across workers [rlinf/runners/reasoning_runner.py:54-73](), [rlinf/runners/agent_runner.py:42-58](), [rlinf/runners/coding_online_rl_runner.py:40-52](), [rlinf/runners/offline_runner.py:34-48]().

Sources: [rlinf/runners/reasoning_runner.py:54-73](), [rlinf/runners/agent_runner.py:42-58](), [rlinf/runners/coding_online_rl_runner.py:40-52](), [rlinf/runners/offline_runner.py:34-48]()

---

## Runner Architecture Comparison

RLinf implements specialized runners to handle different paradigms of LLM-based reasoning and agent tasks.

| Runner Class | Primary File | Scope and Key Responsibilities |
|---|---|---|
| `ReasoningRunner` | `rlinf/runners/reasoning_runner.py:54-73` | Orchestrates single-turn reasoning tasks (e.g., math problem solving) using rollout, inference, actor, and optional critic worker groups [rlinf/runners/reasoning_runner.py:54-73](). |
| `AgentRunner` | `rlinf/runners/agent_runner.py:42-58` | Extends reasoning pipelines for multi-turn agent workflows with interactive tool use via `AgentLoopWorker` and `ToolWorker` [rlinf/runners/agent_runner.py:42-58](), [rlinf/runners/agent_runner.py:85-87]() |
| `CodingOnlineRLRunner` | `rlinf/runners/coding_online_rl_runner.py:40-52` | Manages online coding model training with forced logprob recomputation and online router worker integration [rlinf/runners/coding_online_rl_runner.py:40-52]() |
| `OfflineRunner` | `rlinf/runners/offline_runner.py:34-48` | Handles offline RL workflows where the actor trains on static datasets while rollout/env groups handle evaluation [rlinf/runners/offline_runner.py:34-48]() |

### Architecture Overview

Title: "Agentic Training Pipeline Runners and Coordination"

```mermaid
flowchart TB
    subgraph ReasoningRunnerLoop["ReasoningRunner Pipeline"]
        direction TB
        RR["ReasoningRunner"]
        RD["DataLoader"]
        RWG["RolloutWorker (SGLangWorker/VLLMWorker)"]
        REW["RewardWorker"]
        RAW["ActorWorker (FSDPActor/MegatronActor)"]
        
        RR --> RD
        RD -->|"RolloutRequest"| RWG
        RWG -->|"RolloutResult"| REW
        REW -->|"Reward Data"| RAW
        RAW -->|"_sync_weights()"| RWG
    end
    
    subgraph AgentRunnerArchitecture["AgentRunner Extension"]
        direction TB
        AR["AgentRunner"]
        ARAL["AgentLoopWorker"]
        ARTW["ToolWorker"]
        ARSG["SGLangWorker"]
        
        AR --> ARAL
        ARAL <---|"generate_input_channel"| ARSG
        ARAL <---|"ToolChannelInfo"| ARTW
        ARAL -->|"Trajectories"| AR
    end
```

Sources: [rlinf/runners/reasoning_runner.py:54-133](), [rlinf/runners/agent_runner.py:42-112](), [rlinf/workers/agent/agent_loop.py:82-125]()

---

## Natural Language Space to Code Entity Space Mappings

To bridge high-level text prompts and environment interactions to the underlying distributed execution framework, RLinf maps textual tasks into concrete schema representations and communication channels.

### Reasoning Task Mapping

Title: "Natural Language to Code Entity Mapping for Reasoning Tasks"

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Prompt["Prompt: 'Solve 2x + 5 = 15'"]
        Response["Generated Response: 'x = 5'"]
        VerifierScore["Binary Verifier Score: 1.0"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Req["build_rollout_requests_from_batch (rlinf/data/schema/reasoning_requests.py)"]
        Runner["ReasoningRunner (rlinf/runners/reasoning_runner.py)"]
        Rollout["SGLangWorker / VLLMWorker (rlinf/workers/rollout/sglang/sglang_worker.py, rlinf/workers/rollout/vllm/vllm_worker.py)"]
        Actor["MegatronActor / FSDPActor (rlinf/workers/actor/megatron_actor_worker.py, rlinf/workers/actor/fsdp_actor_worker.py)"]
        
        Prompt --> Req
        Req --> Runner
        Runner -->|"Channel.put (RolloutRequest)"| Rollout
        Rollout --> Response
        Response --> VerifierScore
        VerifierScore --> Actor
    end
```

Sources: [rlinf/runners/reasoning_runner.py:54-133](), [rlinf/workers/actor/megatron_actor_worker.py:51-60](), [rlinf/data/schema/reasoning_requests.py](), [rlinf/workers/rollout/sglang/sglang_worker.py](), [rlinf/workers/rollout/vllm/vllm_worker.py]()

### Agent Tool Use Mapping

Title: "Agent Tool Execution Mapping"

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        AgentPrompt["Agent Input: 'What is the square root of 144?'"]
        ToolCallText["Tool Call: calculator.evaluate('sqrt(144)')"]
        ToolResultText["Tool Output: '12.0'"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        AgentLoop["AgentLoopWorker (rlinf/workers/agent/agent_loop.py)"]
        ToolChannel["ToolChannelInfo (rlinf/workers/agent/tool_worker.py)"]
        ToolWorkerInstance["ToolWorker (rlinf/workers/agent/tool_worker.py)"]
        
        AgentPrompt --> AgentLoop
        AgentLoop -->|"generate_output_channel (ToolChannelRequest)"| ToolChannel
        ToolChannel --> ToolWorkerInstance
        ToolWorkerInstance --> ToolResultText
        ToolResultText --> AgentLoop
    end
```

Sources: [rlinf/runners/agent_runner.py:42-112](), [rlinf/workers/agent/agent_loop.py:82-156](), [rlinf/workers/agent/tool_worker.py:31-43]()

---

## ReasoningRunner and Communication Channels

`ReasoningRunner` initializes data channels using `Channel.create()` to decouple worker execution [rlinf/runners/reasoning_runner.py:104-133](). 

### Channel Definitions

| Channel Attribute | Creation Function | Purpose in Training Loop |
|---|---|---|
| `self.dataloader_channel` | `Channel.create("DataLoader")` | Broadcasts batch iterations to rollout workers [rlinf/runners/reasoning_runner.py:105]() |
| `self.rollout_channel` | `Channel.create("Rollout")` | Transmits generated trajectories/rollout results [rlinf/runners/reasoning_runner.py:106]() |
| `self.actor_inference_channel` | `Channel.create("ActorInference")` | Handles logprob recomputation locally when inference is collocated [rlinf/runners/reasoning_runner.py:108-109]() |
| `self.reward_channel` | `Channel.create("Reward")` | Passes score-augmented trajectories to the actor/critic [rlinf/runners/reasoning_runner.py:110-113]() |
| `self.value_channel` | `Channel.create("Value")` (or split) | Transmits critic value estimations for PPO [rlinf/runners/reasoning_runner.py:122-130]() |

Sources: [rlinf/runners/reasoning_runner.py:104-133]()

---

## AgentRunner and Multi-Turn Tool Workflows

`AgentRunner` inherits from `ReasoningRunner` and coordinates multi-turn tool interactions via `AgentLoopWorker` [rlinf/runners/agent_runner.py:42-58](). 

### Tool Coordination Mechanics
- **Unique Tool Registration**: Ensures all tool names and worker group names are unique across the agent cluster [rlinf/runners/agent_runner.py:69-84]().
- **Channel Routing**: Maps each `ToolWorker` to a dedicated `ToolChannelInfo` object containing its input channel and supported tool names [rlinf/runners/agent_runner.py:100-108]().
- **Solid Rollouts**: Supports frozen reference models (`solid_rollouts`) for dual-policy or anchor-based agent updates, handling weight loading/offloading during synchronization [rlinf/runners/agent_runner.py:88](), [rlinf/runners/agent_runner.py:157-165](). The `AgentLoopWorker` uses these `solid_generate_input_channels` to interact with these reference models [rlinf/workers/agent/agent_loop.py:133-141]().

Sources: [rlinf/runners/agent_runner.py:42-165](), [rlinf/workers/agent/agent_loop.py:82-156]()

---

## Critic-Actor Coordination and Reward Computation

RLinf supports actor-critic algorithms (like PPO) and group-relative policy optimization (like GRPO) for LLMs.

### Reward Computation
The `RewardWorker` is responsible for computing rewards for reasoning/agentic rollout batches [rlinf/workers/reward/reward_worker.py:45-47](). It consumes `RolloutResult` objects from an input channel, fills in missing rewards using either a reward model (if configured) or rule-based rewards, and then sends the processed `RolloutResult` to an output channel [rlinf/workers/reward/reward_worker.py:81-129]().

Rule-based rewards are determined by the `get_rule_based_reward_class` function, which retrieves a specific reward class (e.g., `MathReward`, `CodeRewardOffline`, `SearchR1Reward`, `Rstar2Reward`, `VQAReward`) based on the configuration [rlinf/workers/reward/reward_worker.py:73-75](), [rlinf/algorithms/rewards/__init__.py:27-29](). For example, `CodeRewardOffline` uses `fim_llm_as_judge_verify_call` to compute rewards for coding tasks [rlinf/algorithms/rewards/code/__init__.py:22-33]().

### Loss Formulations
- **Decoupled PPO Actor Loss**: Implemented in actor loss modules, supporting proximal policy anchors, version-based weighting, clip ratio thresholds (`clip_ratio_low`, `clip_ratio_high`), and dual clipping (`clip_ratio_c`) [rlinf/algorithms/losses.py:27-112](). The `MegatronActor` worker configures these clip ratios and entropy calculation based on the algorithm configuration [rlinf/workers/actor/megatron_actor_worker.py:74-87]().
- **Critic Value Loss**: Computes Huber loss with value clipping and tracks metrics such as explained variance and value statistics [rlinf/algorithms/losses.py:20-24]().

### Metric Tracking
During training steps, metric utilities aggregate loss components, KL divergence (`proximal_approx_kl`, `behav_approx_kl`), and critic explained variance statistics across distributed ranks [rlinf/algorithms/losses.py:144-164]().

Sources: [rlinf/workers/reward/reward_worker.py:45-157](), [rlinf/algorithms/rewards/__init__.py:27-29](), [rlinf/algorithms/losses.py:27-164](), [rlinf/workers/actor/megatron_actor_worker.py:74-87]()

---

## Weight Synchronization and Resharding

Training large reasoning models with Megatron-LM or FSDP requires efficient weight transfer between training actors and rollout engines (vLLM/SGLang).

- **Resharding Configuration**: Weight reshard utilities bridge training tensor-parallel/pipeline-parallel layouts with rollout execution layouts [rlinf/workers/actor/megatron_actor_worker.py:100-116](). The `MegatronActor` initializes a `MegatronCoreWeightReshard` object with a `ReshardConfig` that specifies model type, model config, and various parallel sizes for both the actor and rollout components [rlinf/workers/actor/megatron_actor_worker.py:115-129]().
- **Multi-Agent Load Balancing**: Dynamic rollout batch sizes and DP load balancing are managed across worker groups during synchronization [rlinf/runners/agent_runner.py:157-165]().
- **Rollout Sync Mode**: The `RolloutSyncMode` enum defines how weights are synchronized, distinguishing between `COLLOCATED` (CUDA IPC) and `DISAGGREGATED` (NCCL) modes based on whether actor and rollout components share GPUs [rlinf/utils/placement.py:46-67](). The `RankMapper` utility uses this mode to determine how actor ranks map to rollout ranks for weight transmission [rlinf/workers/rollout/utils.py:91-134]().
- **SGLang Worker Weight Reload**: The `SGLangWorker` supports `weight_reload` modes (`sync`, `cpu`, `None`) to manage how it receives updated weights from the actor, including validation at first sync [rlinf/workers/rollout/sglang/sglang_worker.py:65-68](), [rlinf/workers/rollout/sglang/sglang_worker.py:169-176](). The `Scheduler` within SGLang also handles memory occupation release and resume for weights, KV cache, and CUDA graphs [rlinf/hybrid_engines/sglang/common/sgl_scheduler.py:139-169]().

### Weight Synchronization Flow

Title: "Distributed Weight Resharding and Synchronization"

```mermaid
graph TD
    subgraph TrainingEngine["Training State (Megatron / FSDP)"]
        ActorWorker["MegatronActor (rlinf/workers/actor/megatron_actor_worker.py)"]
    end

    subgraph ReshardingLayer["Resharding & Pipeline"]
        SyncFunc["_sync_weights (rlinf/runners/agent_runner.py)"]
        Resharder["MegatronCoreWeightReshard (rlinf/utils/resharding/mcore_weight_reshard.py)"]
        RankMapper["RankMapper (rlinf/workers/rollout/utils.py)"]
    end

    subgraph InferenceEngine["Inference State (vLLM / SGLang)"]
        RolloutWeights["Rollout Engine Weights"]
        SGLWorker["SGLangWorker (rlinf/workers/rollout/sglang/sglang_worker.py)"]
        VLLMWorker["VLLMWorker (rlinf/workers/rollout/vllm/vllm_worker.py)"]
    end

    ActorWorker -- "Model State Dict" --> SyncFunc
    SyncFunc -- "ReshardConfig" --> Resharder
    Resharder -- "Resharded Weights" --> RolloutWeights
    RolloutWeights -- "Load Weights" --> SGLWorker
    RolloutWeights -- "Load Weights" --> VLLMWorker
    ActorWorker -- "RolloutSyncMode" --> RankMapper
    RankMapper -- "Rank Mapping" --> Resharder
```

Sources: [rlinf/runners/agent_runner.py:157-165](), [rlinf/workers/actor/megatron_actor_worker.py:100-129](), [rlinf/utils/placement.py:46-67](), [rlinf/workers/rollout/utils.py:91-134](), [rlinf/workers/rollout/sglang/sglang_worker.py:65-68](), [rlinf/workers/rollout/sglang/sglang_worker.py:169-176](), [rlinf/hybrid_engines/sglang/common/sgl_scheduler.py:139-169]()

---

# Page: Reasoning Tasks and Workflows

# Reasoning Tasks and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/agentic/agentlightning_calc_x.rst](docs/source-en/rst_source/examples/agentic/agentlightning_calc_x.rst)
- [docs/source-en/rst_source/examples/agentic/searchr1/glm4.7_flash.rst](docs/source-en/rst_source/examples/agentic/searchr1/glm4.7_flash.rst)
- [docs/source-en/rst_source/guides/sglang_server.rst](docs/source-en/rst_source/guides/sglang_server.rst)
- [docs/source-zh/rst_source/examples/agentic/agentlightning_calc_x.rst](docs/source-zh/rst_source/examples/agentic/agentlightning_calc_x.rst)
- [docs/source-zh/rst_source/examples/agentic/searchr1/glm4.7_flash.rst](docs/source-zh/rst_source/examples/agentic/searchr1/glm4.7_flash.rst)
- [docs/source-zh/rst_source/guides/sglang_server.rst](docs/source-zh/rst_source/guides/sglang_server.rst)
- [examples/agent/rstar2/main_rstar2.py](examples/agent/rstar2/main_rstar2.py)
- [examples/agent/searchr1/config/train_glm4.7_flash_2node_server.yaml](examples/agent/searchr1/config/train_glm4.7_flash_2node_server.yaml)
- [examples/agent/searchr1/eval.py](examples/agent/searchr1/eval.py)
- [examples/agent/wideseek_r1/eval.py](examples/agent/wideseek_r1/eval.py)
- [examples/agent/wideseek_r1/train.py](examples/agent/wideseek_r1/train.py)
- [requirements/agentic/agentlightning_constraints.txt](requirements/agentic/agentlightning_constraints.txt)
- [tests/e2e_tests/agent/rstar2/qwen2.5-1.5b-megatron.yaml](tests/e2e_tests/agent/rstar2/qwen2.5-1.5b-megatron.yaml)
- [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-collocated-mg-sgl-rollout-logprobs.yaml](tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-collocated-mg-sgl-rollout-logprobs.yaml)

</details>



This page documents the reasoning tasks and workflows supported by RLinf for agentic AI training. It covers the architecture, data flow, task-specific implementations, tool servers, and evaluation protocols for training large language models on reasoning, search-augmented workflows, programmatic verification, and multi-turn agent interactions using reinforcement learning.

For information about the general training orchestration framework, see [4. Training Orchestration](). For details on the agentic training pipeline and runner architecture, see [7.1. Agentic Training Pipeline](). For multi-agent coordination, see [7.3. Multi-Agent Systems]().

Sources: [docs/source-en/rst_source/examples/agentic/agentlightning_calc_x.rst:1-11](), [examples/agent/agentlightning/calc_x/config/base_calc_x.yaml:1-25]()

## Overview of Supported Reasoning Tasks

RLinf supports a wide variety of reasoning task types for training language models with reinforcement learning (PPO, GRPO) and supervised fine-tuning. The infrastructure handles long-context reasoning, multi-turn tool-use trajectories, programmatic code verification, search retrieval, and multimodal reasoning across FSDP and Megatron training backends and vLLM or SGLang rollout engines.

| Task Type | Description | Primary Use Case & Code Reference |
|-----------|-------------|-----------------------------------|
| **Math Reasoning** | Standard mathematical problem solving | Training on math datasets using GRPO or PPO [examples/reasoning/config/math/qwen2.5-1.5b-grpo-fsdp.yaml:1-35](), [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-collocated-mg-sgl-rollout-logprobs.yaml:1-35]() |
| **SearchR1** | Search-based reasoning with external knowledge | Training LLMs (e.g., GLM-4.7-Flash) to invoke search tools via `SearchToolWorker` and `Searchr1AgentLoopWorker` [examples/agent/searchr1/train.py:115-121](), [docs/source-en/rst_source/examples/agentic/searchr1/glm4.7_flash.rst:1-15]() |
| **rStar2** | Tool-use and reflection reasoning | Enabling models to reason and reflect using down-sampling and agent loops [tests/e2e_tests/agent/rstar2/qwen2.5-1.5b-megatron.yaml:1-40]() |
| **Online Coding RL** | Programmatic execution and code verification | Executing generated code snippets in sandboxed environments for RL feedback [rlinf/runners/coding_online_rl_runner.py:40-66]() |
| **AgentLightning Calc-X** | Orchestrated agent workflows | Calc-X math-solving agent training using RLinf as a distributed backend via `AgentLightning` [docs/source-en/rst_source/examples/agentic/agentlightning_calc_x.rst:1-11]() |
| **WideSeek-R1 Multi-Agent** | Multi-agent collaborative reasoning | Multi-agent planning and sub-agent task distribution using `WideSeekR1AgentLoopWorker` [examples/agent/wideseek_r1/train.py:22-37]() |
| **VQA GRPO** | Visual Language Reasoning | Vision-language model RL for multimodal reasoning [examples/reasoning/config/vqa/qwen2.5-vl-3b-grpo-fsdp.yaml:1-15]() |

Sources: [docs/source-en/rst_source/examples/agentic/agentlightning_calc_x.rst:1-11](), [docs/source-en/rst_source/examples/agentic/searchr1/glm4.7_flash.rst:1-15](), [examples/reasoning/config/math/qwen2.5-1.5b-grpo-fsdp.yaml:1-35](), [examples/reasoning/config/vqa/qwen2.5-vl-3b-grpo-fsdp.yaml:1-15](), [examples/agent/searchr1/train.py:115-121](), [examples/agent/wideseek_r1/train.py:22-37](), [tests/e2e_tests/agent/rstar2/qwen2.5-1.5b-megatron.yaml:1-40](), [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-collocated-mg-sgl-rollout-logprobs.yaml:1-35](), [rlinf/runners/coding_online_rl_runner.py:40-66]()

## Reasoning Task Architecture and Component Mapping

The reasoning workflow is orchestrated by specialized runners (`CodingOnlineRLRunner`, `AgentRunner`) that coordinate distributed worker groups for rollout, tool execution, reward computation, and policy updates across heterogeneous hardware topologies.

### Diagram 1: Natural Language Space to Code Entity Space (Reasoning Tasks)

```mermaid
graph TB
    subgraph Natural_Language_Space["Natural Language Space"]
        NL_Search["Search-Augmented Reasoning SearchR1"]
        NL_Calc["Agentic Math & Tool-Use Calc-X"]
        NL_Code["Online Coding RL Verification"]
        NL_MultiAgent["Multi-Agent WideSeek-R1"]
    end

    subgraph Code_Entity_Space_Configs["Code Entity Space: Configurations"]
        CP_Calc["examples/agent/agentlightning/calc_x/config/base_calc_x.yaml"]
        CP_Search["examples/agent/searchr1/config/train_glm4.7_flash.yaml"]
        CP_MultiAgent["examples/agent/wideseek_r1/train.py"]
        CP_Code["rlinf/runners/coding_online_rl_runner.py"]
    end

    subgraph Code_Entity_Space_Runners["Code Entity Space: Workers & Runners"]
        RN_Agent["AgentRunner rlinf/runners/agent_runner.py"]
        RN_Coding["CodingOnlineRLRunner rlinf/runners/coding_online_rl_runner.py"]
        WK_Actor["MAMegatronActor rlinf/workers/actor/ma_megatron_actor_worker.py"]
        WK_Rollout["SGLangServerWorker rlinf/workers/rollout/sglang.py"]
        WK_Tool["WideSeekR1ToolWorker rlinf/agents/wideseek_r1/tools.py"]
        WK_AgentLoop["WideSeekR1AgentLoopWorker rlinf/agents/wideseek_r1/wideseek_r1.py"]
    end

    NL_Search --> CP_Search
    NL_Calc --> CP_Calc
    NL_Code --> CP_Code
    NL_MultiAgent --> CP_MultiAgent

    CP_Calc --> RN_Agent
    CP_Search --> RN_Agent
    CP_MultiAgent --> RN_Agent
    CP_Code --> RN_Coding

    RN_Agent --> WK_Actor
    RN_Agent --> WK_Rollout
    CP_MultiAgent --> WK_Tool
    CP_MultiAgent --> WK_AgentLoop
```

Sources: [examples/agent/agentlightning/calc_x/config/base_calc_x.yaml:1-25](), [examples/agent/searchr1/train.py:22-141](), [examples/agent/wideseek_r1/train.py:22-146](), [rlinf/runners/coding_online_rl_runner.py:33-80](), [rlinf/workers/actor/ma_megatron_actor_worker.py](), [rlinf/workers/rollout/sglang.py]()

### Diagram 2: Reasoning System Component Mapping

```mermaid
graph TB
    subgraph Natural_Language_Workflows["Natural Language Workflows"]
        Task_SearchR1["SearchR1 Task"]
        Task_CalcX["Calc-X Agent Task"]
        Task_WideSeek["WideSeek-R1 Collaboration"]
    end

    subgraph Config_Space["Configuration Space"]
        SearchR1_Config["train_glm4.7_flash_2node_server.yaml"]
        CalcX_Config["base_calc_x.yaml"]
        WideSeek_Script["examples/agent/wideseek_r1/train.py"]
    end

    subgraph Worker_Group_Space["Worker & Runner Space"]
        SGLangRouter["launch_sglang_router_and_server rlinf/workers/rollout/sglang.py"]
        AgentLoopGroup["WideSeekR1AgentLoopWorker examples/agent/wideseek_r1/train.py:99"]
        ToolWorkerGroup["WideSeekR1ToolWorker examples/agent/wideseek_r1/train.py:126"]
        ActorGroup["MAMegatronActor examples/agent/wideseek_r1/train.py:109"]
    end

    Task_SearchR1 --> SearchR1_Config
    Task_CalcX --> CalcX_Config
    Task_WideSeek --> WideSeek_Script

    SearchR1_Config --> SGLangRouter
    CalcX_Config --> SGLangRouter
    WideSeek_Script --> AgentLoopGroup
    WideSeek_Script --> ToolWorkerGroup
    WideSeek_Script --> ActorGroup
```

Sources: [docs/source-en/rst_source/guides/sglang_server.rst:1-11](), [examples/agent/searchr1/config/train_glm4.7_flash_2node_server.yaml:1-30](), [examples/agent/wideseek_r1/train.py:99-132]()

## Dataset Integration and Tool Servers

Reasoning tasks utilize specialized data pipelines, tool servers, and HTTP routers to manage asynchronous interactions between language models and external computational environments.

- **Dataset Configurations**: Reasoning datasets parse JSONL and Parquet formats to extract prompts, solutions, and tool metadata (`data.train_data_paths` and `data.prompt_key`) [tests/e2e_tests/agent/rstar2/qwen2.5-1.5b-megatron.yaml:99-114](). Multimodal inputs map image tensors via image keys (`data.image_keys`) [examples/reasoning/config/vqa/qwen2.5-vl-3b-grpo-fsdp.yaml:90-136]().
- **SGLang Server and Router**: Distributed inference engines use `launch_sglang_router_and_server` to spin up SGLang HTTP servers across cluster ranks, backed by an `InferenceHTTPClient` router that handles load balancing and cache-aware request dispatching [docs/source-en/rst_source/guides/sglang_server.rst:1-11]().
- **Tool Servers and MCP**: Agentic workflows integrate Model Context Protocol (MCP) calculator servers, Qdrant vector retrieval wiki servers, and custom tool workers (`WideSeekR1ToolWorker`, `SearchToolWorker`) that run concurrently alongside rollout workers [docs/source-en/rst_source/examples/agentic/agentlightning_calc_x.rst:26-30](), [docs/source-en/rst_source/examples/agentic/searchr1/glm4.7_flash.rst:100-116](), [examples/agent/wideseek_r1/train.py:117-133]().
- **AgentLightning Constraints**: AgentLightning 0.3.0 requires pinned OpenTelemetry dependencies (`opentelemetry-api==1.44.0`, `opentelemetry-sdk==1.44.0`) to match exporter implementations that route rollout spans to the Lightning Store [requirements/agentic/agentlightning_constraints.txt:1-8]().

Sources: [docs/source-en/rst_source/examples/agentic/agentlightning_calc_x.rst:26-30](), [docs/source-en/rst_source/examples/agentic/searchr1/glm4.7_flash.rst:100-116](), [docs/source-en/rst_source/guides/sglang_server.rst:1-11](), [requirements/agentic/agentlightning_constraints.txt:1-8](), [examples/agent/wideseek_r1/train.py:117-133](), [tests/e2e_tests/agent/rstar2/qwen2.5-1.5b-megatron.yaml:99-114]()

## Task-Specific Workflows

### 1. Math Reasoning (GRPO & PPO)
RLinf supports both **Group Relative Policy Optimization (GRPO)** and **Proximal Policy Optimization (PPO)** for mathematical problem solving.
- **GRPO Workflow**: Computes relative advantages across a group of sampled completions for a single prompt, eliminating the need for a separate value network (`algorithm.adv_type: grpo`) [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-collocated-mg-sgl-rollout-logprobs.yaml:37-70]().
- **Megatron & FSDP Backends**: Integrates with Megatron tensor parallelism, pipeline parallelism, and expert parallelism (EP) for MoE architectures, or FSDP for dense model scaling [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-collocated-mg-sgl-rollout-logprobs.yaml:141-190]().
- **Rollout Engines**: Utilizes SGLang or vLLM backends configured with dynamic batching, attention backends (`triton` or `flashinfer`), and log probability recomputation [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-collocated-mg-sgl-rollout-logprobs.yaml:80-120]().

Sources: [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-collocated-mg-sgl-rollout-logprobs.yaml:37-190]()

### 2. SearchR1 & rStar2 (Search and Reflection Workflows)
- **SearchR1 Multi-Node Training**: Runs multi-turn training on distributed clusters (e.g., GLM-4.7-Flash MoE on two 8-GPU nodes) using SGLang server backends with DP attention (`enable_dp_attention: true`) and expert parallelism [examples/agent/searchr1/config/train_glm4.7_flash_2node_server.yaml:1-165]().
- **Agentic Tokenizers and Parsers**: Employs model-specific tokenizers (`agentloop.agentic_tokenizer: glm47`) and tool call parsers to correctly truncate responses at the first closing search tag (`</search>`) rather than intermediate reasoning blocks [docs/source-en/rst_source/examples/agentic/searchr1/glm4.7_flash.rst:70-98]().
- **rStar2 Down-Sampling**: Incorporates down-sampling algorithms (`algorithm.down_sampling`) to filter and balance traces with equal rewards or error ratios before gradient updates [tests/e2e_tests/agent/rstar2/qwen2.5-1.5b-megatron.yaml:78-98]().

Sources: [docs/source-en/rst_source/examples/agentic/searchr1/glm4.7_flash.rst:70-98](), [examples/agent/searchr1/config/train_glm4.7_flash_2node_server.yaml:1-165](), [tests/e2e_tests/agent/rstar2/qwen2.5-1.5b-megatron.yaml:78-98]()

### 3. AgentLightning (Calc-X)
- **Integration**: Agent Lightning coordinates multi-turn agent chats (via AutoGen) and MCP calculators while RLinf acts as the distributed reinforcement learning trainer [docs/source-en/rst_source/examples/agentic/agentlightning_calc_x.rst:1-35]().
- **Advantage Modes**: Supports both turn-level and trajectory-level advantage estimation configured via Hydra configs and command-line overrides [docs/source-en/rst_source/examples/agentic/agentlightning_calc_x.rst:90-108]().

Sources: [docs/source-en/rst_source/examples/agentic/agentlightning_calc_x.rst:1-108]()

### 4. Online Coding RL
- **`CodingOnlineRLRunner`**: Managed via `rlinf/runners/coding_online_rl_runner.py`, this runner coordinates code generation rollouts, online sandbox execution, and reward verification [rlinf/runners/coding_online_rl_runner.py:33-80]().
- **Data Flow**: Coordinates asynchronous communication channels between data loaders, rollout workers, and actor worker groups to update policies based on test suite execution outcomes [rlinf/runners/coding_online_rl_runner.py:68-85]().

Sources: [rlinf/runners/coding_online_rl_runner.py:33-85]()

### 5. Multi-Agent WideSeek-R1
- **Multi-Agent Coordination**: Orchestrates main planners and sub-agents using `WideSeekR1AgentLoopWorker` and `WideSeekR1ToolWorker` groups [examples/agent/wideseek_r1/train.py:22-133]().
- **Collocated Placement**: Enforces collocated placement modes between rollout engines and agent loops across cluster nodes [examples/agent/wideseek_r1/train.py:48-53]().

Sources: [examples/agent/wideseek_r1/train.py:22-133]()

## Evaluation Protocols

Reasoning tasks are evaluated using specialized verification suites and standard reinforcement learning metrics:
- **Rollout and Turn Metrics**: Logs trajectory-level rewards, sequence lengths, average turns per trajectory, and execution times [docs/source-en/rst_source/examples/agentic/searchr1/glm4.7_flash.rst:137-165]().
- **Standalone Evaluation**: Evaluates checkpoints using evaluation runner scripts (`eval.py` for WideSeek-R1, and `*_eval.yaml` configs for Calc-X and SearchR1) to compute pass rates and accuracy on test datasets [docs/source-en/rst_source/examples/agentic/agentlightning_calc_x.rst:121-129](), [examples/agent/wideseek_r1/eval.py:1-40]().

Sources: [docs/source-en/rst_source/examples/agentic/agentlightning_calc_x.rst:121-129](), [docs/source-en/rst_source/examples/agentic/searchr1/glm4.7_flash.rst:137-165](), [examples/agent/wideseek_r1/eval.py:1-40]()

---

# Page: Multi-Agent Systems

# Multi-Agent Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/agentic/wideseek_r1/eval.rst](docs/source-en/rst_source/examples/agentic/wideseek_r1/eval.rst)
- [docs/source-zh/rst_source/examples/agentic/wideseek_r1/eval.rst](docs/source-zh/rst_source/examples/agentic/wideseek_r1/eval.rst)
- [tests/e2e_tests/agent/wideseek/qwen3-train.yaml](tests/e2e_tests/agent/wideseek/qwen3-train.yaml)
- [tests/e2e_tests/agentlightning/qwen2.5-1.5b-multiturn.yaml](tests/e2e_tests/agentlightning/qwen2.5-1.5b-multiturn.yaml)

</details>



## Purpose and Scope

This page documents the multi-agent training infrastructure in RLinf, specifically focusing on the **WideSeek-R1** framework and **AgentLightning** integration. WideSeek-R1 is a hierarchical lead-agent and subagent framework trained with Multi-Agent Reinforcement Learning (MARL) for broad information-seeking tasks [docs/source-en/rst_source/examples/agentic/wideseek_r1/index.rst:6-9](). Unlike single-agent systems that suffer from context pollution and sequential execution bottlenecks, WideSeek-R1 utilizes a width-scaling approach to synergize task decomposition (lead agent) with parallel execution (subagents) through isolated contexts and specialized tools [docs/source-en/rst_source/examples/agentic/wideseek_r1/index.rst:6-9]().

Key features include:
- **Hierarchical MARL**: Joint optimization of lead and subagents using a shared LLM with isolated contexts [docs/source-en/rst_source/examples/agentic/wideseek_r1/index.rst:6-9]().
- **Parallel Execution**: Subagents execute assigned subtasks in parallel using external tools (search and access) to gather information [docs/source-en/rst_source/examples/agentic/wideseek_r1/index.rst:43-45]().
- **Outcome-Based Rewards**: Integration of LLM-based judges (e.g., Qwen3-30B) to provide reliable feedback for complex reasoning and search tasks [docs/source-zh/rst_source/examples/agentic/wideseek_r1/tools.rst:241-242]().
- **Multi-Agent Advantage Assignment**: Reward shaping logic supports trajectory-level and turn-level filtering for policy updates [rlinf/agents/wideseek_r1/utils/reward.py:28-46]().
- **AgentLightning Integration**: Support for high-level agentic workflows integrated into RLinf for scalable RL training [rlinf/runners/agentlightning_runner.py:69-82]().

Sources: [docs/source-en/rst_source/examples/agentic/wideseek_r1/index.rst:6-45](), [docs/source-zh/rst_source/examples/agentic/wideseek_r1/tools.rst:241-242](), [rlinf/agents/wideseek_r1/utils/reward.py:28-46](), [rlinf/runners/agentlightning_runner.py:69-82]()

---

## Architecture and Components

The system architecture bridges high-level agent logic with distributed worker infrastructure. The `MAMegatronActor` class provides the training backend specifically optimized for multi-agent dynamic rollouts [rlinf/workers/actor/ma_megatron_actor_worker.py:66-74]().

Title: "WideSeek-R1 Component Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        direction TB
        LeadAgent["LeadAgentPlanner"]
        SubagentWorker["SubagentWorker"]
        LLMJudge["LLMJudgeModel"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        WideseekModule["rlinf/agents/wideseek_r1/wideseek_r1.py:WideSeekR1AgentLoopWorker"]
        RewardUtil["rlinf/agents/wideseek_r1/utils/reward.py:credit_assignment"]
        MAMgrActor["rlinf/workers/actor/ma_megatron_actor_worker.py:MAMegatronActor"]
    end

    LeadAgent --> WideseekModule
    SubagentWorker --> WideseekModule
    WideseekModule --> RewardUtil
    LLMJudge --> MAMgrActor
```

Sources: [rlinf/agents/wideseek_r1/utils/reward.py:28-46](), [rlinf/workers/actor/ma_megatron_actor_worker.py:66-87](), [rlinf/agents/wideseek_r1/wideseek_r1.py:58-66]()

### Key Classes
- `MAMegatronActor`: The multi-agent actor training class that extends `MegatronActor` to support dynamic rollout batches and data parallel load balancing [rlinf/workers/actor/ma_megatron_actor_worker.py:66-77](). It implements `get_batch` to handle `DynamicRolloutResult` objects [rlinf/workers/actor/ma_megatron_actor_worker.py:87-116]().
- `WideSeekR1AgentLoopWorker`: Implements multi-turn agent execution for multi-agent systems (MAS) and single-agent workflows, handling tool extraction and prompt generation [rlinf/agents/wideseek_r1/wideseek_r1.py:58-75]().
- `AgentLightningRLinfRunner`: Orchestrates training for AgentLightning-based agents, managing the `LightningStore` and coordinating between `MAMegatronActor` and `AgentLightningRolloutWorker` [rlinf/runners/agentlightning_runner.py:69-96]().
- `AgentLightningRolloutWorker`: A worker responsible for enqueuing and processing rollouts via the `LightningStore` [rlinf/workers/agent/agentlightning_rollout_worker.py:43-67]().
- `MegatronWorker`: The base class providing distributed primitives like `broadcast` and data configuration for multi-agent training [rlinf/workers/megatron_worker.py:91-108]().

Sources: [rlinf/workers/actor/ma_megatron_actor_worker.py:66-116](), [rlinf/agents/wideseek_r1/wideseek_r1.py:58-75](), [rlinf/runners/agentlightning_runner.py:69-96](), [rlinf/workers/agent/agentlightning_rollout_worker.py:43-67](), [rlinf/workers/megatron_worker.py:91-108]()

---

## Multi-Agent Reinforcement Learning (MARL)

WideSeek-R1 utilizes an extension of Group Relative Policy Optimization (GRPO) for multi-agent settings, where multiple agents share the same base model but operate in isolated contexts.

### Reward Shaping and Credit Assignment
The `credit_assignment` function determines which turns in a multi-agent trajectory are trainable and calculates the final reward score by combining:
- **LLM Reward**: Outcome-based score from the judge [rlinf/agents/wideseek_r1/utils/reward.py:99-100]().
- **Format Reward**: Bonus for following specific output structures defined in `agentloop_config` [rlinf/agents/wideseek_r1/utils/reward.py:51]().
- **Search Credit**: Encouragement for using information-gathering tools, specifically when `access` calls exist in the trajectory [rlinf/agents/wideseek_r1/utils/reward.py:62-64]().
- **Length Penalty**: Penalty applied if responses exceed `length_limit` to prevent verbosity [rlinf/agents/wideseek_r1/utils/reward.py:66-73]().

Sources: [rlinf/agents/wideseek_r1/utils/reward.py:28-131]()

### Distributed Multi-Agent Training
The actor backend `MAMegatronActor` handles dynamic multi-agent trajectories with several optimizations:
- **Trajectory Packing**: The `pack_traj` option packs multiple turns into a single training sequence [rlinf/workers/actor/ma_megatron_actor_worker.py:85-86]().
- **Dynamic Load Balancing**: Multi-agent training requires `enable_dp_load_balance: True` to handle variance in trajectory lengths between different agent roles [rlinf/workers/actor/ma_megatron_actor_worker.py:75-77]().
- **Collocated Placement**: Multi-agent actors require `PlacementMode.COLLOCATED` [rlinf/workers/actor/ma_megatron_actor_worker.py:80-82]().

Sources: [rlinf/workers/actor/ma_megatron_actor_worker.py:66-87]()

---

## AgentLightning Framework Integration

RLinf integrates with the **AgentLightning** framework to serve as a distributed training backend for high-level agent workflows, supporting multi-turn math reasoning and complex tool use.

### Workflow Orchestration
The `AgentLightningRLinfRunner` manages the training loop for AgentLightning agents [rlinf/runners/agentlightning_runner.py:172-186](). It initializes the `LightningStore` server and passes the endpoint to distributed workers [rlinf/runners/agentlightning_runner.py:48-66]().

Title: "AgentLightning Training Data Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        direction TB
        AgentOrch["AgentOrchestrator"]
        AgentStore["AgentStoreServer"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        ALRunner["rlinf/runners/agentlightning_runner.py:AgentLightningRLinfRunner"]
        LightningStoreCode["agentlightning.store.base.LightningStore"]
        ALRolloutWorker["rlinf/workers/agent/agentlightning_rollout_worker.py:AgentLightningRolloutWorker"]
        MAMActorCode["rlinf/workers/actor/ma_megatron_actor_worker.py:MAMegatronActor"]
    end

    AgentOrch --> ALRunner
    AgentStore --> LightningStoreCode
    ALRunner --> LightningStoreCode
    ALRolloutWorker --> LightningStoreCode
    ALRunner --> MAMActorCode
```

Sources: [rlinf/runners/agentlightning_runner.py:48-186](), [rlinf/workers/agent/agentlightning_rollout_worker.py:43-67](), [rlinf/workers/actor/ma_megatron_actor_worker.py:66-74]()

### Key Integration Points
- **LightningStore Endpoint**: The runner extracts the HTTP endpoint from the `LightningStore` to allow Ray actors to communicate with the store server [rlinf/runners/agentlightning_runner.py:48-66]().
- **Trace Adaptation**: The adapter converts agent interaction traces into training triplets [rlinf/runners/agentlightning_runner.py:95-96]().
- **Rollout Processing**: The `AgentLightningRolloutWorker` handles rollout requests and converts results to `DynamicRolloutResult` for the actor [rlinf/workers/agent/agentlightning_rollout_worker.py:43-87]().

Sources: [rlinf/runners/agentlightning_runner.py:48-96](), [rlinf/workers/agent/agentlightning_rollout_worker.py:43-87]()

---

## Configuration, Deployment, and Tool Backends

### Multi-Node Training
WideSeek-R1 supports multi-node execution to mitigate the computational and time overhead of multi-agent generation [docs/source-en/rst_source/examples/agentic/wideseek_r1/index.rst:48-50](). The documentation provides guidance on setting up multi-node environments for WideSeek-R1 training and evaluation [docs/source-en/rst_source/examples/agentic/wideseek_r1/tools.rst:7-8]().

Sources: [docs/source-en/rst_source/examples/agentic/wideseek_r1/index.rst:48-50](), [docs/source-en/rst_source/examples/agentic/wideseek_r1/tools.rst:7-8]()

### LLM Judge Integration
The framework supports judge deployment modes, including connecting to an external SGLang server via `llm_ip` and `llm_port` or running a local judge within the RLinf rollout engine [docs/source-zh/rst_source/examples/agentic/wideseek_r1/tools.rst:244-293]().
To use an external SGLang server, the `llm_ip` and `llm_port` fields in the YAML configuration under `agentloop` must be set [docs/source-zh/rst_source/examples/agentic/wideseek_r1/tools.rst:272-274](). For a local judge, `agentloop.use_local_judge` should be set to `true`, and the `rollout_judge` section configured with the model path [docs/source-zh/rst_source/examples/agentic/wideseek_r1/tools.rst:289-303]().

Sources: [docs/source-zh/rst_source/examples/agentic/wideseek_r1/tools.rst:244-303]()

### Tool Backends
WideSeek-R1 provides two search backends:
- **Online Mode**: Uses Serper for web search and Jina AI for web access [docs/source-zh/rst_source/examples/agentic/wideseek_r1/tools.rst:97-111](). API keys (`SERPER_API_KEY`, `JINA_API_KEY`) must be exported, and `tools.online` set to `True` in the configuration [docs/source-zh/rst_source/examples/agentic/wideseek_r1/tools.rst:108-123]().
- **Offline Mode**: Uses a local Qdrant knowledge base for retrieval [docs/source-zh/rst_source/examples/agentic/wideseek_r1/tools.rst:130-142](). This requires installing `qdrant-client`, downloading the `Wiki-2018-Corpus` and `intfloat/e5-base-v2` models, and launching a local Qdrant service [docs/source-zh/rst_source/examples/agentic/wideseek_r1/tools.rst:136-186](). Configuration involves setting `tools.online` to `False` and optionally `tools.search.server_addr` if the service is remote [docs/source-zh/rst_source/examples/agentic/wideseek_r1/tools.rst:203-213]().

Sources: [docs/source-zh/rst_source/examples/agentic/wideseek_r1/tools.rst:97-213]()

---

# Page: RL Algorithms Reference

# RL Algorithms Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/reference/algorithms/reinforce.rst](docs/source-en/rst_source/reference/algorithms/reinforce.rst)
- [docs/source-zh/rst_source/reference/algorithms/reinforce.rst](docs/source-zh/rst_source/reference/algorithms/reinforce.rst)
- [rlinf/algorithms/advantages.py](rlinf/algorithms/advantages.py)

</details>



This page provides a technical reference and high-level overview for the Reinforcement Learning (RL) algorithms implemented in RLinf. RLinf decouples algorithm logic into two orthogonal axes configured via Hydra: `adv_type` for reward-to-advantage transformation and `loss_type` for the policy gradient optimization objective [rlinf/algorithms/registry.py:30-74]().

For deep technical details, mathematical derivations, and hyperparameter guidance, please refer to the child pages:
- [Advantage Estimation Methods](#8.1)
- [Policy Loss Functions](#8.2)
- [Value and Q-Function Training](#8.3)

---

## Overview

Algorithm selection, advantage computation, and policy loss calculation are wired through a modular registry pattern located in `rlinf/algorithms/registry.py`. Workers such as actor and rollout components query the registry dynamically based on user configurations (`cfg.algorithm`) [rlinf/algorithms/registry.py:77-124]().

| Algorithm | `adv_type` | `loss_type` | Primary Domain |
|:---|:---|:---|:---|
| **PPO** | `gae` | `actor_critic` | Embodied AI & Single-Turn Reasoning |
| **GRPO** | `grpo` | `actor` | LLM Reasoning Tasks |
| **GRPO Video** | `grpo_video` | `actor` | Embodied Video/Chunk Rewards [rlinf/algorithms/advantages.py:124-164]() |
| **REINFORCE++** | `reinpp` | `reinforce` | Reasoning & Agentic Workflows |
| **SAC / RLPD** | `embodied_sac` | `embodied_sac` | Off-Policy Robotic Control |
| **Decoupled PPO** | `gae` | `decoupled_actor_critic` | Large-Scale Distributed Actors [rlinf/algorithms/registry.py:77-124]() |

### Algorithm Dispatch Architecture

The following diagram bridges the natural language configuration space to concrete code entities in the registry and advantage modules.

Registry Dispatch and Data Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AlgorithmConfig["AlgorithmConfig"] --> AdvRegistry["ADV_REGISTRY"]
        AlgorithmConfig --> LossRegistry["LOSS_REGISTRY"]
    end

    subgraph "CodeEntitySpace"
        AdvImpl["rlinf/algorithms/advantages.py"] --> GaeImpl["compute_gae_advantages_and_returns"]
        AdvImpl --> GrpoImpl["compute_grpo_advantages"]
        UtilsImpl["rlinf/algorithms/utils.py"] --> PreprocessImpl["preprocess_embodied_advantages_inputs"]
    end

    AdvRegistry --> GaeImpl
    AdvRegistry --> GrpoImpl

    GaeImpl -.-> AdvImpl
    GrpoImpl -.-> AdvImpl
    PreprocessImpl -.-> UtilsImpl
```
Sources: [rlinf/algorithms/registry.py:30-74](), [rlinf/algorithms/advantages.py:24-121](), [rlinf/algorithms/utils.py:115-179]()

---

## Advantage Estimation Methods (#8.1)

Advantage estimation converts raw trajectory rewards into credit assignment signals. RLinf supports generalized formulations for both temporal-difference-based embodied control and group-relative sequence comparison for reasoning models. Functions like `compute_gae_advantages_and_returns` [rlinf/algorithms/advantages.py:24-87]() and `compute_grpo_advantages` [rlinf/algorithms/advantages.py:89-121]() normalize and shape returns. The `ADV_REGISTRY` in `rlinf/algorithms/registry.py` manages the registration and retrieval of these advantage functions [rlinf/algorithms/registry.py:30-54](). The `preprocess_embodied_advantages_inputs` utility [rlinf/algorithms/utils.py:115-179]() handles input reshaping and type unification for embodied tasks before advantage computation.

For full documentation on Generalized Advantage Estimation (GAE), GRPO variants (including frame-level video and dynamic multi-turn advantage calculation), the algorithm registry, and hyperparameter tuning, see [Advantage Estimation Methods](#8.1).

Sources: [rlinf/algorithms/advantages.py:24-181](), [rlinf/algorithms/registry.py:30-54](), [rlinf/algorithms/utils.py:115-179]()

---

## Policy Loss Functions (#8.2)

Policy loss functions optimize the actor network using clipped surrogate objectives, entropy bonuses, and KL divergence constraints to prevent destructive policy updates. RLinf implements standard PPO objectives, decoupled PPO variants with proximal policy anchors, and specialized actor losses for off-policy and reasoning algorithms [rlinf/algorithms/registry.py:56-94](). The `LOSS_REGISTRY` in `rlinf/algorithms/registry.py` provides a unified entry point for policy loss computation via the `policy_loss` function [rlinf/algorithms/registry.py:77-94]().

The `compute_entropy_loss` utility function [rlinf/algorithms/utils.py:571]() handles various entropy aggregation strategies, such as `chunk_level`, `token_level`, and `action_level`, adapting to different model output shapes and masking requirements [tests/unit_tests/test_utils.py:130-189](). The `kl_penalty` function [rlinf/algorithms/utils.py:74-112]() provides different KL divergence formulations, including `kl` (k1), `abs`, `mse` (k2), and `low_var_kl` (k3).

For detailed mathematical formulations of clipped objectives, KL penalty types (`kl`, `abs`, `mse`, `low_var_kl`), and entropy regularization, see [Policy Loss Functions](#8.2).

### Algorithm Logic and Code Mapping

The following diagram maps high-level algorithm configurations to their respective code entities and loss helper functions.

Algorithm Logic and Code Entity Mapping
```mermaid
graph LR
    subgraph "SystemConfigSpace"
        ActorWorker["EmbodiedFSDPActor"] --> AlgoCfg["cfg.algorithm"]
        AlgoCfg --> AdvDispatch["ADV_REGISTRY"]
        AlgoCfg --> LossDispatch["LOSS_REGISTRY"]
    end

    subgraph "CodeEntitySpace"
        Utils["rlinf/algorithms/utils.py"] --> KlPenalty["kl_penalty"]
        Utils --> PreprocessAdv["preprocess_embodied_advantages_inputs"]
        Utils --> CalcScores["calculate_scores"]
        Adv["rlinf/algorithms/advantages.py"] --> Gae["compute_gae_advantages_and_returns"]
        Adv --> GrpoDynamic["compute_grpo_dynamic_advantages"]
        Registry["rlinf/algorithms/registry.py"] --> PolicyLossFn["policy_loss"]
        Registry --> CalcAdvReturns["calculate_adv_and_returns"]
        EntropyUtils["rlinf/algorithms/utils.py"] --> ComputeEntropy["compute_entropy_loss"]
    end

    AdvDispatch -- "calls" --> CalcAdvReturns
    CalcAdvReturns -- "uses" --> PreprocessAdv
    CalcAdvReturns -- "uses" --> Gae
    CalcAdvReturns -- "uses" --> GrpoDynamic
    CalcAdvReturns -- "uses" --> CalcScores

    LossDispatch -- "calls" --> PolicyLossFn
    PolicyLossFn -- "uses" --> KlPenalty
    PolicyLossFn -- "uses" --> ComputeEntropy

    ActorWorker -- "configures" --> AlgoCfg
    ActorWorker -- "calls" --> CalcAdvReturns[rlinf/workers/actor/embodied_fsdp_actor_worker.py:22]()
    ActorWorker -- "calls" --> PolicyLossFn[rlinf/workers/actor/embodied_fsdp_actor_worker.py:22]()
    ActorWorker -- "calls" --> ComputeEntropy[rlinf/workers/actor/embodied_fsdp_actor_worker.py:23]()
```
Sources: [rlinf/algorithms/utils.py:74-112](), [rlinf/algorithms/utils.py:115-179](), [rlinf/algorithms/utils.py:183-201](), [rlinf/algorithms/registry.py:77-94](), [rlinf/algorithms/registry.py:100-124](), [rlinf/algorithms/advantages.py:24-87](), [rlinf/algorithms/advantages.py:167-181](), [tests/unit_tests/test_utils.py:130-189](), [rlinf/workers/actor/embodied_fsdp_actor_worker.py:22-23]()

---

## Value and Q-Function Training (#8.3)

Value and Q-function networks provide baseline estimators for policy gradient algorithms and drive off-policy training loops. RLinf manages critic loss computation, Huber loss error handling [rlinf/algorithms/utils.py:68-71](), explained variance diagnostics, and soft updates for target networks. The `rlinf/utils/metric_utils.py` module defines keys like `CRITIC_EXPLAINED_VARIANCE_KEY` and related statistics for tracking critic performance [rlinf/utils/metric_utils.py:143-166](). These metrics help assess how well the value function explains the variance in observed returns.

For details on critic architectures, explained variance metrics, target network synchronization, and Q-head aggregation strategies, see [Value and Q-Function Training](#8.3).

Sources: [rlinf/utils/metric_utils.py:143-166](), [rlinf/algorithms/utils.py:68-71]()

---

# Page: Advantage Estimation Methods

# Advantage Estimation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/reference/algorithms/reinforce.rst](docs/source-en/rst_source/reference/algorithms/reinforce.rst)
- [docs/source-zh/rst_source/reference/algorithms/reinforce.rst](docs/source-zh/rst_source/reference/algorithms/reinforce.rst)
- [rlinf/algorithms/advantages.py](rlinf/algorithms/advantages.py)

</details>



## Purpose and Scope

This document describes the advantage estimation system in RLinf (`rlinf/algorithms/advantages.py`), which computes advantage values used to guide policy gradient updates in reinforcement learning algorithms for both embodied and agentic/reasoning domains. Advantages estimate how much better or worse an action is compared to the expected value, providing a variance-reduced signal for policy optimization.

This page covers:
- The advantage registry system (`ADV_REGISTRY`) and dispatch mechanism (`calculate_adv_and_returns`) defined in `rlinf/algorithms/registry.py` [rlinf/algorithms/registry.py:30-124]().
- Supported advantage algorithms: Generalized Advantage Estimation (GAE), Group Relative Policy Optimization (GRPO), REINFORCE++, and specialized variants for video and dynamic multi-turn tasks implemented in `rlinf/algorithms/advantages.py` [rlinf/algorithms/advantages.py:24-169]() and `rlinf/algorithms/registry.py` [rlinf/algorithms/registry.py:106-124]().
- Task-specific preprocessing and postprocessing utilities for Embodied and Agentic/Reasoning domains found in `rlinf/algorithms/registry.py` [rlinf/algorithms/registry.py:20-28]().
- Hyperparameter guidance and numerical stability handling (`safe_normalize`) [rlinf/algorithms/advantages.py:24-86]().

Sources: [rlinf/algorithms/registry.py:30-124](), [rlinf/algorithms/advantages.py:24-169](), [rlinf/algorithms/registry.py:20-28]()

---

## Advantage Registry and Dispatch System

RLinf implements a decorator-based registry pattern to decouple advantage computation logic from execution runners and training loops.

### Registry Components and Flow

| Component | Code Entity | Purpose |
|---|---|---|
| **Registry Dict** | `ADV_REGISTRY` | Global dictionary mapping string names to advantage functions [rlinf/algorithms/registry.py:30]() |
| **Decorator** | `register_advantage(name)` | Registers custom advantage calculation functions into `ADV_REGISTRY` [rlinf/algorithms/registry.py:33-44]() |
| **Lookup** | `get_adv_and_returns(name)` | Retrieves registered function by string key [rlinf/algorithms/registry.py:47-53]() |
| **Unified Dispatch** | `calculate_adv_and_returns(**kwargs)` | Entry point handling domain preprocessing, algorithm execution, and postprocessing [rlinf/algorithms/registry.py:95-124]() |

The following diagram bridges the high-level architecture to the specific code entities in the registry and dispatch modules (`rlinf/algorithms/registry.py` and `rlinf/algorithms/advantages.py`).

**Title: Advantage Registry and Dispatch Architecture**
```mermaid
graph TB
    subgraph RegistryModule["rlinf/algorithms/registry.py"]
        ADV_REGISTRY["ADV_REGISTRY"]
        register_advantage["register_advantage"]
        get_adv_and_returns["get_adv_and_returns"]
        calculate_adv_and_returns["calculate_adv_and_returns"]
        
        register_advantage -->|"Populates"| ADV_REGISTRY
        get_adv_and_returns -->|"Retrieves"| ADV_REGISTRY
        calculate_adv_and_returns -->|"Calls"| get_adv_and_returns
    end
    
    subgraph AdvantageModule["rlinf/algorithms/advantages.py"]
        compute_gae["compute_gae_advantages_and_returns"]
        compute_grpo["compute_grpo_advantages"]
        compute_grpo_dynamic["compute_grpo_dynamic_advantages"]
        compute_grpo_video["compute_grpo_video_advantages"]
        
        compute_gae -->|"@register_advantage('gae')"| register_advantage
        compute_grpo -->|"@register_advantage('grpo')"| register_advantage
        compute_grpo_dynamic -->|"@register_advantage('grpo_dynamic')"| register_advantage
        compute_grpo_video -->|"@register_advantage('grpo_video')"| register_advantage
    end
    
    calculate_adv_and_returns -->|"Dispatches to"| compute_gae
    calculate_adv_and_returns -->|"Dispatches to"| compute_grpo
    calculate_adv_and_returns -->|"Dispatches to"| compute_grpo_dynamic
    calculate_adv_and_returns -->|"Dispatches to"| compute_grpo_video
```
Sources: [rlinf/algorithms/registry.py:30-124](), [rlinf/algorithms/advantages.py:24-169]()

---

## Core Advantage Estimation Methods

### Generalized Advantage Estimation (GAE)

GAE computes exponentially-weighted temporal difference (TD) errors for PPO-style training. It is registered under `"gae"` [rlinf/algorithms/advantages.py:24-35]().

**Implementation Logic:**
1. **TD Error Computation**: `delta = rewards[step] + gamma * values[step + 1] * (~dones[step + 1]) - values[step]` [rlinf/algorithms/advantages.py:70-74]()
2. **Recursive Advantage Accumulation**: `gae = delta + gamma * gae_lambda * (~dones[step + 1]) * gae` [rlinf/algorithms/advantages.py:76]()
3. **Return and Advantage Derivation**: `returns[step] = gae if critic_free else gae + values[step]` and `advantages = returns - values[:-1] if not critic_free else returns` [rlinf/algorithms/advantages.py:77-79]()
4. **Critic-Free Mode**: If `values` is `None`, `gae_lambda` and `gamma` default to `1.0`, treating returns as Monte Carlo rollouts [rlinf/algorithms/advantages.py:61-64]()

Sources: [rlinf/algorithms/advantages.py:24-86]()

### Group Relative Policy Optimization (GRPO)

GRPO eliminates the critic network by normalizing rewards across a group of sampled trajectories for the same prompt. Registered as `"grpo"`.

**Implementation Logic:**
1. **Reshaping**: Rewards are reshaped to `[num_groups, group_size]` via `grouped_rewards = rewards.view(-1, group_size)`.
2. **Statistics**: Computes group mean and standard deviation along the group dimension.
3. **Normalization**: `advantages = (grouped_rewards - grouped_reward_mean) / (grouped_reward_std + 1e-6)`.

Sources: [rlinf/algorithms/advantages.py:89-121]()

### Video-Based GRPO

Specialized for embodied video frame or chunk rewards, registered as `"grpo_video"`.

**Modes (`advantage_mode`):**
- **`"frame"`**: Normalizes each frame or chunk independently across `group_size` samples (`dim=-1`).
- **`"video"`**: Normalizes all frame or chunk rewards within the prompt group together over dimensions `[num_steps, group_size]`.

Sources: [rlinf/algorithms/advantages.py:124-164]()

### Dynamic GRPO (Multi-Turn / Multi-Agent)

Designed for reasoning and multi-turn interactive tasks where trajectories have variable lengths. Registered as `"grpo_dynamic"` [rlinf/algorithms/advantages.py:133-145](). It maps indices via `idx_to_traj` to compute group statistics per question or turn group [rlinf/algorithms/advantages.py:165-169]().

Sources: [rlinf/algorithms/advantages.py:133-169]()

### REINFORCE++

REINFORCE++ is a lightweight method for RL post-training, combining elements of classical REINFORCE with per-token KL penalties and advantage normalization, while avoiding PPO's policy-clipping loss. It is registered under `"reinpp"`.

**Key Design Choices:**
- **Single-response training**: `group_size = 1` for one sampled answer per prompt [docs/source-en/rst_source/reference/algorithms/reinforce.rst:13]().
- **Per-token KL penalty**: KL divergence is subtracted from the scalar reward. The KL term is defined as:
  :math:`\operatorname{KL}(t) \;=\; \log\!\left( \frac{\pi^{\text{RL}}_{\theta_{\text{old}}}(o_t \mid q,\,o_{<t})} {\pi^{\text{SFT}}(o_t \mid q,\,o_{<t})} \right)`
  where :math:`\pi^{\text{SFT}}` is the frozen supervised-finetuned reference policy [docs/source-en/rst_source/reference/algorithms/reinforce.rst:33-40]().
- **Global advantage normalization**: Advantages are normalized across the entire batch for stability [docs/source-en/rst_source/reference/algorithms/reinforce.rst:42-52]().
- **REINFORCE++ baseline**: When `use_reinpp_baseline: True` and `group_size > 1`, the mean reward within each prompt group is used as a baseline before global normalization [docs/source-en/rst_source/reference/algorithms/reinforce.rst:16]().

**Objective Function:**
The per-token advantage at time step :math:`t` is given by:
:math:`A_{q,0,t} \;=\; r(o_{1:T}, q)\;-\;\beta \sum_{i=t}^{T} \operatorname{KL}(i)`
where :math:`\beta` controls the strength of the KL penalty [docs/source-en/rst_source/reference/algorithms/reinforce.rst:26-40]().
The normalized advantage :math:`A^{\text{norm}}_{q,o_t}` is computed by subtracting the global mean and dividing by the global standard deviation of advantages across the batch [docs/source-en/rst_source/reference/algorithms/reinforce.rst:46-52]().

**Configuration Example:**
```yaml
algorithm:
  adv_type:      "reinpp"       # use REINFORCE++
  reinpp_kl_beta: 0.001         # KL penalty coefficient in REINFORCE++
  use_reinpp_baseline: False    # no baseline
  group_size:    1              # one response per prompt
  kl_beta:       0.0001
data:
  rollout_batch_size: 8192
```
For using the REINFORCE++ baseline:
```yaml
algorithm:
  adv_type:      "reinpp"
  use_reinpp_baseline: True     # subtract the group-mean reward
  group_size:    16             # multiple responses per prompt
  kl_beta:       0.0001
data:
  rollout_batch_size: 512
```

Sources: [docs/source-en/rst_source/reference/algorithms/reinforce.rst:1-87](), [docs/source-zh/rst_source/reference/algorithms/reinforce.rst:1-85]()

---

## Task-Specific Preprocessing and Postprocessing

Advantage calculations require domain-specific tensor reshaping to bridge raw runner data formats with mathematical interface expectations.

### Preprocessing and Postprocessing Utilities

| Function | Domain | Description |
|---|---|---|
| `preprocess_embodied_advantages_inputs` | Embodied | Unifies chunk-level rewards, flattens `[num_chunk, bsz, chunk_size]` into `[n_steps, bsz]` [rlinf/algorithms/utils.py:115-179]() |
| `preprocess_reasoning_advantages_inputs` | Reasoning | Transposes loss masks and adjusts reward shapes based on `adv_type` (e.g., GAE vs GRPO) [rlinf/algorithms/registry.py:27]() |
| `calculate_scores` | Shared | Accumulates timestep rewards for group-based credit assignment [rlinf/algorithms/utils.py:182-201]() |
| `postprocess_embodied_advantages_outputs` | Embodied | Unflattens calculated advantages back into original chunked dimensions [rlinf/algorithms/utils.py:203]() |
| `postprocess_reasoning_advantages_outputs` | Reasoning | Handles post-processing for reasoning tasks [rlinf/algorithms/registry.py:26]() |

The data flow between preprocessing utilities and the registry dispatcher is illustrated below, mapping out the concrete code entities involved in `rlinf/algorithms/utils.py` and `rlinf/algorithms/registry.py`.

**Title: Preprocessing and Dispatch Data Flow**
```mermaid
graph TD
    subgraph UtilsModule["rlinf/algorithms/utils.py"]
        prep_emb["preprocess_embodied_advantages_inputs"]
        calc_scores["calculate_scores"]
        post_emb["postprocess_embodied_advantages_outputs"]
    end

    subgraph RegistryModule["rlinf/algorithms/registry.py"]
        prep_reas["preprocess_reasoning_advantages_inputs"]
        calc_adv["calculate_adv_and_returns"]
        post_reas["postprocess_reasoning_advantages_outputs"]
    end

    subgraph AdvantageModule["rlinf/algorithms/advantages.py"]
        compute_gae["compute_gae_advantages_and_returns"]
        compute_grpo["compute_grpo_advantages"]
        compute_grpo_video["compute_grpo_video_advantages"]
    end

    prep_emb --> calc_adv
    prep_reas --> calc_adv
    calc_scores -.->|"Scores aggregation"| calc_adv
    calc_adv --> compute_gae
    calc_adv --> compute_grpo
    calc_adv --> compute_grpo_video
    calc_adv --> post_emb
    calc_adv --> post_reas
```
Sources: [rlinf/algorithms/registry.py:21-27](), [rlinf/algorithms/registry.py:95-124](), [rlinf/algorithms/utils.py:115-203]()

---

## Integration in Training Loops

Advantage estimation is invoked within actor and policy worker training pipelines.

### Embodied Actor Integration
In `EmbodiedFSDPActor`, the `calculate_adv_and_returns` function is directly called to compute advantages and returns for the policy update [rlinf/workers/actor/embodied_fsdp_actor_worker.py:22](). Similarly, `AsyncPPOEmbodiedFSDPActor` also uses `calculate_adv_and_returns` [rlinf/workers/actor/async_ppo_fsdp_worker.py:24](). Rollout metrics are computed using `compute_rollout_metrics` over the tensor batches containing advantages and returns [tests/unit_tests/test_utils.py:96-104]().

Sources: [rlinf/workers/actor/embodied_fsdp_actor_worker.py:22](), [rlinf/workers/actor/async_ppo_fsdp_worker.py:24](), [tests/unit_tests/test_utils.py:96-104]()

---

## Hyperparameter Guidance

| Hyperparameter | Recommended (GAE) | Recommended (GRPO) | Recommended (REINFORCE++) | Description |
|---|---|---|---|---|
| `gamma` | `0.99 - 1.0` | N/A | N/A | Discount factor for future rewards [rlinf/algorithms/advantages.py:27]() |
| `gae_lambda` | `0.95 - 1.0` | N/A | N/A | GAE bias-variance tradeoff parameter [rlinf/algorithms/advantages.py:28]() |
| `group_size` | N/A | `16` | `1` (no baseline) or `16` (with baseline) | Number of samples per prompt for relative normalization [rlinf/algorithms/advantages.py:93]() |
| `normalize_advantages` | `True` | `True` | `True` | Scales advantages using `safe_normalize` for gradient stability [rlinf/algorithms/advantages.py:30](), [rlinf/algorithms/advantages.py:82]() |
| `kl_penalty` | `kl` | `low_var_kl` | `k1` | Divergence penalty formulation type [rlinf/algorithms/utils.py:89-107]() |
| `reinpp_kl_beta` | N/A | N/A | `0.001` | KL penalty coefficient for REINFORCE++ [docs/source-en/rst_source/reference/algorithms/reinforce.rst:66]() |
| `use_reinpp_baseline` | N/A | N/A | `False` or `True` | Whether to use a group-mean reward baseline for REINFORCE++ [docs/source-en/rst_source/reference/algorithms/reinforce.rst:67]() |

Sources: [rlinf/algorithms/advantages.py:25-52](), [rlinf/algorithms/utils.py:89-107](), [rlinf/algorithms/advantages.py:82-84](), [docs/source-en/rst_source/reference/algorithms/reinforce.rst:66-67]()

---

# Page: Policy Loss Functions

# Policy Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/video_models.rst](docs/source-en/rst_source/examples/video_models.rst)
- [docs/source-en/rst_source/reference/algorithms/ppo.rst](docs/source-en/rst_source/reference/algorithms/ppo.rst)
- [docs/source-zh/rst_source/examples/video_models.rst](docs/source-zh/rst_source/examples/video_models.rst)
- [docs/source-zh/rst_source/reference/algorithms/ppo.rst](docs/source-zh/rst_source/reference/algorithms/ppo.rst)
- [examples/agent/searchr1/config/train_qwen2.5_ppo.yaml](examples/agent/searchr1/config/train_qwen2.5_ppo.yaml)
- [examples/agent/searchr1/run_train.sh](examples/agent/searchr1/run_train.sh)
- [requirements/embodied/models/diffusion.txt](requirements/embodied/models/diffusion.txt)
- [rlinf/algorithms/losses.py](rlinf/algorithms/losses.py)
- [rlinf/algorithms/utils.py](rlinf/algorithms/utils.py)
- [rlinf/envs/sim/diffusion/rewards/visual/ocr.py](rlinf/envs/sim/diffusion/rewards/visual/ocr.py)
- [rlinf/models/diffusion/sd3/stable_diffusion3.py](rlinf/models/diffusion/sd3/stable_diffusion3.py)
- [rlinf/models/diffusion/wan/base.py](rlinf/models/diffusion/wan/base.py)
- [rlinf/models/embodiment/base_policy.py](rlinf/models/embodiment/base_policy.py)
- [rlinf/utils/pinned_offload.py](rlinf/utils/pinned_offload.py)
- [rlinf/workers/actor/embodied_fsdp_actor_worker.py](rlinf/workers/actor/embodied_fsdp_actor_worker.py)
- [rlinf/workers/actor/fsdp_nft_policy_worker.py](rlinf/workers/actor/fsdp_nft_policy_worker.py)

</details>



This technical reference page covers the mathematical formulations, loss functions, utility helpers, and policy loss registries used during reinforcement learning training in RLinf. It details the implementation of PPO, decoupled PPO, GRPO, SAC actor loss, OPD, and NFT losses, alongside entropy bonuses, KL penalties, loss masking, and aggregation strategies.

---

## 1. Policy Loss Registry and Dispatch

All policy loss functions are registered using the `@register_policy_loss` decorator in `rlinf/algorithms/registry.py` [rlinf/algorithms/registry.py:19-25](). During training execution, actor workers such as `MegatronActor` [rlinf/workers/actor/megatron_actor_worker.py:54-57]() dispatch to the appropriate loss routine via `policy_loss()` [rlinf/workers/actor/megatron_actor_worker.py:25-26]() based on the `algorithm.loss_type` configuration setting. Forward types across models are managed via `ForwardType` in `rlinf/models/embodiment/base_policy.py` [rlinf/models/embodiment/base_policy.py:19-30]().

### Policy Loss Dispatch Diagram

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ConfigName["Configuration Loss Type"]
        RegistrySystem["Policy Loss Registry"]
    end

    subgraph "CodeEntitySpace"
        Config["algorithm.loss_type (YAML)"]
        Registry["policy_loss() [rlinf/algorithms/registry.py:25-26]"]
        PPO["compute_ppo_actor_loss() [rlinf/algorithms/losses.py]"]
        Decoupled["compute_decoupled_ppo_actor_loss() [rlinf/algorithms/losses.py:27-44]"]
        GRPO["compute_grpo_actor_loss_fn() [rlinf/algorithms/losses.py]"]
        Fwd["ForwardType [rlinf/models/embodiment/base_policy.py:19-30]"]
    end

    ConfigName --> Config
    Config --> Registry
    RegistrySystem --> Registry
    Registry -->|"actor_critic"| PPO
    Registry -->|"decoupled_actor_critic"| Decoupled
    Registry -->|"actor"| GRPO
    Config --> Fwd
```

Sources: [rlinf/algorithms/registry.py:19-30](), [rlinf/workers/actor/megatron_actor_worker.py:25-26](), [rlinf/workers/actor/megatron_actor_worker.py:54-57](), [rlinf/models/embodiment/base_policy.py:19-30]()

---

## 2. PPO Actor Loss

Proximal Policy Optimization (PPO) standard clipped surrogate objective prevents overly large policy updates by bounding the probability ratio. The implementation strictly enforces `float32` tensors for `logprobs`, `old_logprobs`, and `advantages` to preserve numerical stability [rlinf/algorithms/losses.py:46-54]().

### Algorithm Logic & Implementation
1. Compute probability ratios: $\text{ratio} = \exp(\log\pi_\theta(a|s) - \log\pi_{\text{old}}(a|s))$.
2. Compute clipped surrogate objectives:
   - $\text{pg\_loss1} = -A \cdot \text{ratio}$
   - $\text{pg\_loss2} = -A \cdot \text{clamp}(\text{ratio}, 1 - \epsilon_{\text{low}}, 1 + \epsilon_{\text{high}})$
3. Take the maximum: $\text{pg\_loss} = \max(\text{pg\_loss1}, \text{pg\_loss2})$.
4. **Dual Clipping:** If `clip_ratio_c` ($c > 1.0$) is configured, apply a secondary threshold when advantages are negative to penalize severe policy degradation [rlinf/algorithms/losses.py:106-111]().

### Configuration Parameters
- `clip_ratio_low` / `clip_ratio_high`: Controlled by `algorithm.ratio_clip_eps` (default typically `0.2`) [rlinf/workers/actor/megatron_actor_worker.py:74-84]().
- `clip_ratio_c`: Dual clipping bound (e.g., `3.0`) [rlinf/workers/actor/megatron_actor_worker.py:86]().

Sources: [rlinf/algorithms/losses.py:27-167](), [rlinf/workers/actor/megatron_actor_worker.py:69-87]()

---

## 3. GRPO Actor Loss

Group Relative Policy Optimization (GRPO) eliminates the separate critic network, instead normalizing rewards across a sampled group of outputs for the same prompt. In `rlinf`, GRPO leverages the underlying `compute_ppo_actor_loss` mechanism while computing group-relative advantages upstream [rlinf/algorithms/utils.py:201-207](). This is used in agentic reasoning tasks, as demonstrated in training workflows like `examples/agent/wideseek_r1/train.py` [examples/agent/wideseek_r1/train.py:107-111]().

### Reasoning Data Flow Diagram

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NaturalWorker["Forward Step Execution"]
        NaturalAdv["Group Advantage Normalization"]
    end

    subgraph "CodeEntitySpace"
        Forward["MegatronActor.get_forward_step_func() [rlinf/workers/actor/megatron_actor_worker.py:135-135]"]
        LogitsProc["logits_processor() [rlinf/workers/actor/megatron_actor_worker.py:161-161]"]
        Adv["preprocess_reasoning_advantages_inputs() [rlinf/algorithms/utils.py:201-207]"]
        Reg["policy_loss() [rlinf/algorithms/registry.py:25-26]"]
        PPO["compute_ppo_actor_loss() [rlinf/algorithms/losses.py]"]
    end

    NaturalWorker --> Forward
    NaturalAdv --> Adv
    Forward --> LogitsProc
    LogitsProc -->|"log_probs, entropy"| Reg
    Adv -->|"advantages"| Reg
    Reg --> PPO
```

Sources: [rlinf/algorithms/losses.py:419-425](), [rlinf/workers/actor/megatron_actor_worker.py:135-164](), [rlinf/algorithms/utils.py:201-207](), [examples/agent/wideseek_r1/train.py:107-111]()

---

## 4. Decoupled PPO Actor Loss

Implemented via `compute_decoupled_ppo_actor_loss()` [rlinf/algorithms/losses.py:27-44](), decoupled PPO supports multi-epoch updates on off-policy rollouts by anchoring updates to a proximal reference policy.

### Key Mechanisms
- **Version Tracking & Interpolation:** Dynamically computes `proximal_logprobs` based on token versions and model iteration gaps (`versions`, `current_version`) [rlinf/algorithms/losses.py:68-90]().
- **Behavior Weighting:** Applies importance sampling behavior weights $\exp(\log\pi_{\text{prox}} - \log\pi_{\text{old}})$ with optional thresholding (`behave_weight_threshold`) [rlinf/algorithms/losses.py:114-121]().

Sources: [rlinf/algorithms/losses.py:27-167]()

---

## 5. SAC Actor Loss, OPD, and NFT Losses

### Soft Actor-Critic (SAC) Actor Loss
Embodied SAC maximizes expected Q-values while maintaining entropy regularization. SAC maintains separate actor and critic optimizer groups and updates target networks via soft updates. Policy forward types for SAC (`SAC`, `SAC_Q`, `CROSSQ`, `IQL_ACTOR`) are dispatched through `BasePolicy` subclasses [rlinf/models/embodiment/base_policy.py:19-30](). The policy loss for SAC is defined as:

$$
L(\theta, D) = \mathbb{E}_{s \sim D, a \sim \pi_{\theta}} \left[
   \alpha \log \pi_{\theta}(a|s) - \min_{i} Q_{\phi_i}(s, a)
\right].
$$

The temperature coefficient $\alpha$ is learnable, with its loss defined as:

$$
L(\alpha, D) = - \alpha (H_{\text{targ}} - H(\pi(\cdot, d))),
$$

where $H_{\text{targ}}$ is a hyperparameter representing target entropy.

Sources: [rlinf/models/embodiment/base_policy.py:19-30]()

### OPD and NFT Losses

#### NFT (Normalized Fine-Tuning)
The `EmbodiedNFTFSDPPolicy` [rlinf/workers/actor/fsdp_nft_policy_worker.py:36-37]() worker implements NFT for diffusion and embodied models with off-policy support. It manages a `rollout_model_state_dict` [rlinf/workers/actor/fsdp_nft_policy_worker.py:63-69]() for soft updates. The parameter `nft_tau` configures exponential moving average updates, and `init_rollout_model()` [rlinf/workers/actor/fsdp_nft_policy_worker.py:91-109]() initializes the rollout weights. Diffusion models such as `StableDiffusion3` [rlinf/models/diffusion/sd3/stable_diffusion3.py:84-86]() and `Wan22Model` [rlinf/models/diffusion/wan/base.py:70-71]() implement `nft_forward` for velocity-space fine-tuning with target spaces like $x_0$.

#### OPD (Online Policy Distillation)
OPD aligns student and teacher policy action distributions in interactive loops. The framework supports teacher-student policy distillation via specific worker configurations and model forwarding rules.

Sources: [rlinf/workers/actor/fsdp_nft_policy_worker.py:36-109](), [rlinf/models/diffusion/sd3/stable_diffusion3.py:84-118](), [rlinf/models/diffusion/wan/base.py:70-115]()

---

## 6. Entropy Bonuses and KL Penalties

### Entropy Bonus
Encourages exploration by rewarding policy stochasticity.
- Computed via `vocab_parallel_entropy_and_log_probs()` [rlinf/utils/distributed.py:28-29]() during Megatron forward evaluation [rlinf/workers/actor/megatron_actor_worker.py:28-30]() or standard entropy modules.
- Active when `algorithm.entropy_bonus > 0` [rlinf/workers/actor/megatron_actor_worker.py:71-73]().
- Handles different aggregation types based on model output shape and masking.

### KL Penalty
Constrains policy drift from a reference model (e.g., initial SFT checkpoint).
- Implemented via `kl_penalty()` [rlinf/algorithms/utils.py:74-112]() supporting modes: `kl`, `abs`, `mse`, and `low_var_kl`.
- Reference weights are offloaded to CPU memory during worker initialization [rlinf/workers/actor/megatron_actor_worker.py:39-39]() to conserve GPU memory.
- `MegatronActor` [rlinf/workers/actor/megatron_actor_worker.py:54-57]() initializes `self.ref_policy_state_dict` if `algorithm.kl_beta > 0` or `algorithm.reinpp_kl_beta > 0` and `actor.combine_reference_model` is true [rlinf/workers/actor/megatron_actor_worker.py:95-98]().

Sources: [rlinf/workers/actor/megatron_actor_worker.py:28-39](), [rlinf/workers/actor/megatron_actor_worker.py:54-57](), [rlinf/workers/actor/megatron_actor_worker.py:71-73](), [rlinf/workers/actor/megatron_actor_worker.py:95-98](), [rlinf/algorithms/utils.py:74-112]()

---

## 7. Loss Aggregation and Masking

The framework supports sequence-level and token-level masking to isolate valid response segments from padding tokens [rlinf/workers/actor/megatron_actor_worker.py:143-160]().

| Aggregation Function | Description | Source Reference |
|---|---|---|
| `masked_mean` | Computes mean over valid unmasked elements | [rlinf/utils/utils.py:32]() |
| `masked_mean_ratio` | Normalizes by valid counts for step-budget control | [rlinf/algorithms/losses.py:65-66]() |

Sources: [rlinf/algorithms/losses.py:65-66](), [rlinf/utils/utils.py:32](), [rlinf/workers/actor/megatron_actor_worker.py:143-160]()

---

# Page: Value and Q-Function Training

# Value and Q-Function Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/reference/algorithms/reinforce.rst](docs/source-en/rst_source/reference/algorithms/reinforce.rst)
- [docs/source-en/rst_source/reference/algorithms/sac.rst](docs/source-en/rst_source/reference/algorithms/sac.rst)
- [docs/source-zh/rst_source/reference/algorithms/reinforce.rst](docs/source-zh/rst_source/reference/algorithms/reinforce.rst)
- [docs/source-zh/rst_source/reference/algorithms/sac.rst](docs/source-zh/rst_source/reference/algorithms/sac.rst)
- [rlinf/algorithms/advantages.py](rlinf/algorithms/advantages.py)

</details>



## Purpose and Scope

The value and Q-function training subsystem provides robust state-value ($V(s)$) and action-value ($Q(s, a)$) estimators across RLinf's actor, critic, and value SFT workers for off-policy algorithms (e.g., SAC), on-policy algorithms (e.g., PPO via Megatron and FSDP), and offline value model fine-tuning (e.g., RECAP/STEAM value SFT). It manages loss computation (including Huber loss, clipped value regression, and value model fine-tuning), target network synchronization, soft updates, optimizer parameter filtering, explained variance metric tracking, and multi-head aggregation.

Sources: [rlinf/workers/critic/megatron_critic_worker.py:29-125](), [rlinf/workers/actor/fsdp_sac_policy_worker.py:58-174](), [rlinf/utils/metric_utils.py:36-44]()

---

## Q-Function and Critic Loss Computation

RLinf implements advanced critic regression and Q-learning architectures across training backends. For instance, `MegatronCritic` implements the critic loss calculation for PPO-based reasoning and actor-critic loops [rlinf/workers/critic/megatron_critic_worker.py:29-125](). Within its forward-backward step function, predictions from the critic model (`vpreds`) are compared against target returns using `compute_ppo_critic_loss`, incorporating value clipping and aggregation functions [rlinf/workers/critic/megatron_critic_worker.py:84-100]().

Additionally, for off-policy embodied control, `EmbodiedSACFSDPPolicy` maintains dual or multi-Q-head architectures and separate optimizer groups for critics and policy networks [rlinf/workers/actor/fsdp_sac_policy_worker.py:120-138]().

### Core Computation Flow

The following diagram bridges high-level reinforcement learning abstractions with concrete code entities in `MegatronCritic` and `EmbodiedSACFSDPPolicy`.

**Diagram: "Critic Loss and Optimization Pipeline"**

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLQFuncTrain["CriticLossComputation"]
        NLCriticOptim["DataParallelLossAveraging"]
        NLSACParamFilters["OptimizerParameterFiltering"]
    end

    subgraph "Code Entity Space"
        MegatronCritic["MegatronCritic"]
        ForwardStepFunc["MegatronCritic.get_forward_step_func"]
        ComputePPOCriticLoss["compute_ppo_critic_loss"]
        EmbodiedSACFSDPPolicy["EmbodiedSACFSDPPolicy"]
        SetupModelOptimizer["EmbodiedSACFSDPPolicy.setup_model_and_optimizer"]
    end

    NLQFuncTrain --> ForwardStepFunc
    ForwardStepFunc --> ComputePPOCriticLoss
    NLCriticOptim --> ForwardStepFunc
    NLSACParamFilters --> EmbodiedSACFSDPPolicy
    EmbodiedSACFSDPPolicy --> SetupModelOptimizer
```
Sources: [rlinf/workers/critic/megatron_critic_worker.py:29-125](), [rlinf/workers/actor/fsdp_sac_policy_worker.py:58-138](), [rlinf/utils/metric_utils.py:36-44]()

---

## Target Networks and Soft Updates

Target networks provide stable regression targets by tracking slowly-updated copies of online critic parameters in off-policy and actor-critic workflows. 

### Initialization and FSDP Wrapping

In off-policy workers like `EmbodiedSACFSDPPolicy`, target models are instantiated alongside online networks during worker initialization (`init_worker`) [rlinf/workers/actor/fsdp_sac_policy_worker.py:71-85](). Gradients for target networks are disabled via `requires_grad_(False)` to prevent backpropagation updates, and parameters are synchronized using soft updates controlled by a `tau` parameter or hard copies during setup [rlinf/workers/actor/fsdp_sac_policy_worker.py:71-85](), [rlinf/workers/actor/fsdp_sac_policy_worker.py:113-118]().

Sources: [rlinf/workers/actor/fsdp_sac_policy_worker.py:58-119]()

---

## Value Estimation and Explained Variance Metrics

For actor-critic and on-policy workflows, the critic estimates state-values $V(s)$. The metrics subsystem tracks the accuracy of these value estimates via explained variance statistics. Specifically, `CRITIC_EXPLAINED_VARIANCE_KEY` and related statistic keys in `rlinf/utils/metric_utils.py` aggregate these metrics across data-parallel ranks [rlinf/workers/critic/megatron_critic_worker.py:110-120]().

The `MegatronCritic` worker explicitly gathers and reduces explained variance statistics across the data parallel group using `torch.distributed.all_reduce`, while other scalar losses are averaged via `average_losses_across_data_parallel_group` [rlinf/workers/critic/megatron_critic_worker.py:110-120]().

**Diagram: "Explained Variance and Metric Reduction Flow"**

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLExplainedVariance["ExplainedVarianceCalculation"]
        NLMetricReduction["DistributedMetricReduction"]
    end

    subgraph "Code Entity Space"
        MegatronCriticLoss["MegatronCritic loss_func"]
        StatKeys["CRITIC_EXPLAINED_VARIANCE_STAT_KEYS"]
        AllReduce["torch.distributed.all_reduce"]
        AvgLosses["average_losses_across_data_parallel_group"]
    end

    NLExplainedVariance --> MegatronCriticLoss
    MegatronCriticLoss --> StatKeys
    StatKeys --> AllReduce
    NLMetricReduction --> AvgLosses
```
Sources: [rlinf/workers/critic/megatron_critic_worker.py:84-121](), [rlinf/utils/metric_utils.py:36-44]()

---

## Q-Head Aggregation and Optimizer Configuration

To mitigate overestimation bias in continuous control and off-policy algorithms, Q-functions often maintain twin structures or multiple Q-heads. Optimizers are structured to isolate actor and critic parameters or separate encoders into distinct optimizer groups. For example, `EmbodiedSACFSDPPolicy` builds separate optimizers for the main policy/actor and the critic/Q-head parameters using configured `param_filters` [rlinf/workers/actor/fsdp_sac_policy_worker.py:123-138](). Learning rate schedulers and parameter filters manage distinct optimization trajectories for policy and value functions [rlinf/workers/actor/fsdp_sac_policy_worker.py:167-174]().

Sources: [rlinf/workers/actor/fsdp_sac_policy_worker.py:58-174](), [rlinf/workers/critic/megatron_critic_worker.py:29-41]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/agent-e2e-tests.yml](.github/workflows/agent-e2e-tests.yml)
- [.github/workflows/ci-tests.yml](.github/workflows/ci-tests.yml)
- [examples/reward/preprocess_reward_dataset.py](examples/reward/preprocess_reward_dataset.py)
- [pyproject.toml](pyproject.toml)
- [requirements/agentic/sglang_0.5.4_cu12.txt](requirements/agentic/sglang_0.5.4_cu12.txt)
- [rlinf/hybrid_engines/megatron/megatron_model_manager.py](rlinf/hybrid_engines/megatron/megatron_model_manager.py)
- [rlinf/workers/reward/reward_worker.py](rlinf/workers/reward/reward_worker.py)
- [tests/unit_tests/test_data.py](tests/unit_tests/test_data.py)

</details>



This page covers advanced features and optimizations in RLinf designed for expert users who need fine-grained control over distributed training, memory management, and performance tuning. These techniques enable scaling to production workloads and achieving maximum hardware utilization.

For detailed deep-dives, refer to the child pages:
- [Model Parallelism Strategies](#9.1) — TP/PP/EP/CP/DP, resharding between train and rollout layouts, performance tuning
- [FUSCO MoE Optimization](#9.2) — FUSCO integration for optimized MoE all-to-all communication, 2D dispatch, configuration
- [Hybrid Execution and Dynamic Scheduling](#9.3) — Hybrid/dynamic scheduler and auto-placement autotuning in toolkits/auto_placement
- [Memory and Communication Optimization](#9.4) — Gradient checkpointing, CPU offloading, dynamic batching, DP load balancing, obs/tensor compression, profiling

---

## Model Parallelism Strategies

RLinf supports multiple dimensions of model parallelism that can be combined to train models at arbitrary scales. These strategies are managed through the Megatron and FSDP backends using sophisticated weight resharding between training and rollout layouts [rlinf/utils/resharding/mcore_weight_reshard.py:49-65](). The `MegatronCoreWeightReshard` class and `ReshardConfig` coordinate this process, handling parameter gathering, bucket allocation, and target-specific slicing [rlinf/utils/resharding/reshard_config.py:28-104](). The `tp_gather_fn` and `tpe_gather_fn` in `ReshardConfig` are crucial for gathering sharded parameters across tensor parallel and expert tensor parallel groups, respectively [rlinf/utils/resharding/reshard_config.py:59-67]().

### Parallelism Dimensions

| Dimension | Config Key | Purpose | Backend |
|-----------|-----------|---------|---------|
| Tensor Parallel (TP) | `tensor_model_parallel_size` | Splits weight matrices across GPUs | Megatron |
| Pipeline Parallel (PP) | `pipeline_model_parallel_size` | Model layers split into stages | Megatron |
| Expert Parallel (EP) | `expert_model_parallel_size` | Distributes MoE experts across GPUs | Megatron |
| Expert Tensor Parallel (TPE) | `expert_tensor_parallel_size` | TP within each expert | Megatron |
| Context Parallel (CP) | `context_parallel_size` | Splits sequence dimension | Megatron |
| Fully Sharded Data Parallel (FSDP) | `fsdp_config.sharding_strategy` | Shards parameters, grads, and optimizer states | FSDP |

For details, see [Model Parallelism Strategies](#9.1).

Sources: [rlinf/utils/resharding/mcore_weight_reshard.py:49-65](), [rlinf/utils/resharding/reshard_config.py:28-104](), [rlinf/utils/resharding/reshard_config.py:59-67]()

---

## FUSCO MoE Optimization

FUSCO (FUSed Communication and COmputation) is a high-performance library that optimizes Mixture-of-Experts (MoE) all-to-all communication. RLinf integrates FUSCO to minimize the communication overhead of token dispatching during large-scale MoE training loops [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:194](). The `moe_grouped_gemm` parameter in `ReshardConfig` and actor model configuration can be set to `"te"` to enable FUSCO's grouped GEMM optimizations [rlinf/utils/resharding/reshard_config.py:50-51](), [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:168]().

### 2D Dispatch and Token Routing
The system detects library availability and configures specialized routing paths [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:194](). FUSCO optimizes token routing by separating intra-node and cross-node communication channels, mitigating latency bottlenecks in massive distributed clusters. The `moe_token_dispatcher_type: alltoall` configuration in Megatron models indicates the use of all-to-all communication for MoE token dispatch [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:194]().

For details, see [FUSCO MoE Optimization](#9.2).

Sources: [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:194](), [rlinf/utils/resharding/reshard_config.py:50-51](), [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:168]()

---

## Hybrid Execution and Dynamic Scheduling

RLinf features a hybrid execution engine that dynamically allocates GPU resources between environment interaction and model training phases. This is crucial for efficiently managing resources in complex RL setups, especially when dealing with large models and diverse environments.

### Resource Allocation Flow
The architecture supports dynamic rollout batching and optimized load balancing via components like `AutoPlacementWorker` and `ScheduleResult`. This allows the system to adjust resource consumption based on the actual throughput of reasoning agents or embodied environments. Placement strategies such as `PackedPlacementStrategy` [rlinf/scheduler/placement/packed.py:22-23]() and `FlexiblePlacementStrategy` [rlinf/scheduler/placement/flexible.py:23-24]() provide fine-grained control over how processes are mapped to hardware resources. For example, `PackedPlacementStrategy` allows processes to be placed on hardware in a close-packed manner, with options for `num_hardware_per_process` and `stride` [rlinf/scheduler/placement/packed.py:96-97](). `FlexiblePlacementStrategy` allows specifying exact global hardware ranks for each process [rlinf/scheduler/placement/flexible.py:69-71]().

### System-to-Code Mapping: Hybrid Execution
The following diagram bridges natural language hybrid execution concepts to concrete code entities in the codebase.

Title: "Hybrid Execution Mapping Architecture"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        SCHEDULER["DynamicScheduler"]
        RESOURCE_ALLOC["ResourceAllocation"]
        MODEL_TRAIN["ModelTraining"]
        ENV_INTERACT["EnvironmentInteraction"]
        PLACEMENT_STRATEGY["PlacementStrategy"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        AUTO_WORKER["toolkits.auto_placement.auto_placement_worker.AutoPlacementWorker"]
        SCHEDULE_RES["toolkits.auto_placement.placement.ScheduleResult"]
        GLOBAL_CONFIG["toolkits.auto_placement.util.init_global_config"]
        COMPONENT_NODE["toolkits.auto_placement.node.ComponentNode"]
        PACKED_PLACEMENT["rlinf.scheduler.placement.packed.PackedPlacementStrategy"]
        FLEXIBLE_PLACEMENT["rlinf.scheduler.placement.flexible.FlexiblePlacementStrategy"]
    end

    SCHEDULER --> RESOURCE_ALLOC
    RESOURCE_ALLOC --> MODEL_TRAIN
    RESOURCE_ALLOC --> ENV_INTERACT
    RESOURCE_ALLOC --> PLACEMENT_STRATEGY

    AUTO_WORKER -->|Computes| SCHEDULE_RES
    AUTO_WORKER -->|Uses| GLOBAL_CONFIG
    GLOBAL_CONFIG -->|Initializes| COMPONENT_NODE
    PLACEMENT_STRATEGY --> PACKED_PLACEMENT
    PLACEMENT_STRATEGY --> FLEXIBLE_PLACEMENT
```

Sources: [rlinf/scheduler/placement/packed.py:22-23](), [rlinf/scheduler/placement/flexible.py:23-24](), [rlinf/scheduler/placement/packed.py:96-97](), [rlinf/scheduler/placement/flexible.py:69-71]()

For details, see [Hybrid Execution and Dynamic Scheduling](#9.3).

---

## Memory and Communication Optimization

Expert users can leverage several techniques to train large models on memory-constrained hardware. These optimizations are critical for scaling RLinf to very large models and complex environments.

### Gradient Checkpointing and CPU Offloading
RLinf backends support extensive offloading and memory reclamation through custom bucket allocation and resharding configurations (`ReshardConfig`) [rlinf/utils/resharding/reshard_config.py:28-55](). Activation checkpointing and weight sharding trade off compute for memory during massive runs. Configuration parameters like `recompute_method` and `recompute_granularity` in the actor model settings control gradient checkpointing [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:175-176](). CPU offloading for optimizer states, weights, and gradients can be enabled via `offload_optimizer`, `offload_weight`, and `offload_grad` settings [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:149-151]().

### Dynamic Batching and DP Load Balancing
For dynamic sequences, the system ensures that data parallel ranks receive balanced workloads via specialized tensor transformations and helper utilities (`BaseConvertor`, `TransformFunc`) [rlinf/utils/convertor/utils.py:31-118](). Dynamic batching can be enabled with `enable_dynamic_batch_size` [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:30](), and data parallel load balancing can be activated using `enable_dp_load_balance` [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:153]().

### Observation and Tensor Compression
RLinf employs compression techniques to reduce memory footprint and communication overhead during distributed data exchange across worker groups. The `pp_merge_params` function in `rlinf.utils.resharding.utils` handles merging parameters across pipeline-parallel ranks efficiently, which involves broadcasting and receiving flat buffers instead of individual tensors [rlinf/utils/resharding/utils.py:138-161]().

### System-to-Code Mapping: Memory Optimization
This diagram bridges memory optimization concepts to the underlying implementation classes in `rlinf`.

Title: "Memory Optimization Architecture"
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        GRAD_CHECKPOINT["GradientCheckpointing"]
        CPU_OFFLOAD["CPUOffloading"]
        DYNAMIC_BATCH["DynamicBatching"]
        OBS_COMPRESS["ObservationCompression"]
        DP_LOAD_BALANCE["DP Load Balancing"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RESHARD_CFG["rlinf.utils.resharding.reshard_config.ReshardConfig"]
        MCORE_RESHARD["rlinf.utils.resharding.mcore_weight_reshard.MegatronCoreWeightReshard"]
        CONVERT_FUNC["rlinf.utils.convertor.utils.TransformFunc"]
        RESHARD_UTILS["rlinf.utils.resharding.utils.pp_merge_params"]
        RECOMPUTE_METHOD["actor.model.recompute_method"]
        OFFLOAD_OPTIMIZER["actor.offload_optimizer"]
        ENABLE_DYNAMIC_BATCH_SIZE["runner.enable_dynamic_batch_size"]
        ENABLE_DP_LOAD_BALANCE["actor.enable_dp_load_balance"]
    end

    GRAD_CHECKPOINT --> RESHARD_CFG
    GRAD_CHECKPOINT --> RECOMPUTE_METHOD
    CPU_OFFLOAD --> MCORE_RESHARD
    CPU_OFFLOAD --> OFFLOAD_OPTIMIZER
    DYNAMIC_BATCH --> CONVERT_FUNC
    DYNAMIC_BATCH --> ENABLE_DYNAMIC_BATCH_SIZE
    OBS_COMPRESS --> RESHARD_UTILS
    DP_LOAD_BALANCE --> ENABLE_DP_LOAD_BALANCE
```

Sources: [rlinf/utils/resharding/reshard_config.py:28-55](), [rlinf/utils/resharding/mcore_weight_reshard.py:49-65](), [rlinf/utils/convertor/utils.py:31-118](), [rlinf/utils/resharding/utils.py:138-161](), [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:175-176](), [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:149-151](), [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:30](), [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:153]()

For details, see [Memory and Communication Optimization](#9.4).

---

# Page: Model Parallelism Strategies

# Model Parallelism Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/agent-e2e-tests.yml](.github/workflows/agent-e2e-tests.yml)
- [.github/workflows/ci-tests.yml](.github/workflows/ci-tests.yml)
- [examples/reward/preprocess_reward_dataset.py](examples/reward/preprocess_reward_dataset.py)
- [pyproject.toml](pyproject.toml)
- [requirements/agentic/sglang_0.5.4_cu12.txt](requirements/agentic/sglang_0.5.4_cu12.txt)
- [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py](rlinf/hybrid_engines/fsdp/fsdp_model_manager.py)
- [rlinf/hybrid_engines/fsdp/utils.py](rlinf/hybrid_engines/fsdp/utils.py)
- [rlinf/hybrid_engines/megatron/megatron_model_manager.py](rlinf/hybrid_engines/megatron/megatron_model_manager.py)
- [rlinf/models/embodiment/openpi/pi0.py](rlinf/models/embodiment/openpi/pi0.py)
- [rlinf/workers/reward/reward_worker.py](rlinf/workers/reward/reward_worker.py)
- [tests/unit_tests/test_data.py](tests/unit_tests/test_data.py)
- [tests/unit_tests/test_fsdp.py](tests/unit_tests/test_fsdp.py)

</details>



## Purpose and Scope
This page provides a comprehensive technical reference for model parallelism strategies implemented in RLinf. It covers the primary parallelism dimensions (Tensor, Pipeline, Expert, Context, and Data), their implementation in the Megatron and FSDP backends, weight resharding between heterogeneous training and rollout layouts (`MegatronCoreWeightReshard`), and FUSCO-optimized MoE communication.

---

## 1. Parallelism Dimensions Overview

RLinf's hybrid backends (`MegatronModelManager` and `FSDPModelManager`) support orthogonal parallelism dimensions that can be combined to scale model training across large clusters [rlinf/hybrid_engines/megatron/megatron_model_manager.py:181](). Each dimension partitions model weights or token sequences differently to optimize memory footprint, communication bandwidth, and hardware utilization.

### Parallelism Dimension Architecture

```mermaid
graph TB
    subgraph Natural_Language_Space
        Model[""Model(N_params,S_seq,E_experts)""]
    end

    subgraph Code_Entity_Space
        TP[""TensorParallelism[rlinf/utils/resharding/utils.py:22]""]
        PP[""PipelineParallelism[rlinf/utils/resharding/mcore_weight_reshard.py:154]""]
        EP[""ExpertParallelism[rlinf/utils/resharding/mcore_weight_reshard.py:158]""]
        CP[""ContextParallelism[rlinf/hybrid_engines/megatron/utils.py:42]""]
        DP[""DataParallelism[rlinf/hybrid_engines/megatron/megatron_model_manager.py:49]""]
        TPE[""ExpertTensorParallelism[rlinf/utils/resharding/mcore_weight_reshard.py:160]""]
    end

    Model --> TP
    Model --> PP
    Model --> EP
    Model --> CP
    Model --> DP
    EP --> TPE

    TP --> TotalGPUs[""TotalGPUs=TPxPPxEPxCPxDP""]
    PP --> TotalGPUs
    EP --> TotalGPUs
    CP --> TotalGPUs
    DP --> TotalGPUs
```

Sources: [rlinf/hybrid_engines/megatron/megatron_model_manager.py:49-51](), [rlinf/hybrid_engines/megatron/utils.py:42](), [rlinf/utils/resharding/utils.py:22-53](), [rlinf/utils/resharding/mcore_weight_reshard.py:153-161]()

---

## 2. Tensor Parallelism (TP) and Sequence Parallelism

Tensor Parallelism partitions individual weight matrices within attention blocks and multi-layer perceptrons across multiple accelerator devices. In self-attention layers, query, key, and value projection matrices (`linear_qkv`) are sharded along column or row dimensions [rlinf/utils/resharding/utils.py:91-112]().

### Implementation Mechanics
- **Gather Operations:** The function `all_gather_tensor` uses `torch.distributed.all_gather` across the tensor parallel group to reconstruct unfragmented weight tensors before shifting layouts [rlinf/utils/resharding/utils.py:60-69]().
- **Model-Specific Dispatch:** `get_tp_gather_fn` routes to model families like `QWEN2_5`, `QWEN3`, and `DEEPSEEK_V3` to handle column-parallel (`dim=0`) and row-parallel (`dim=1`) linear layers separately [rlinf/utils/resharding/utils.py:23-38]().
- **Fused FFN Handling:** `_gather_fused_fc1` splits fused gate and up projections (`fc1`) into separate contiguous halves for downstream compatibility [rlinf/utils/resharding/utils.py:110-123]().

Sources: [rlinf/utils/resharding/utils.py:23-123]()

---

## 3. Pipeline Parallelism (PP) and Virtual Pipeline

Pipeline Parallelism splits transformer layers vertically into sequential stages across distinct GPU ranks. RLinf supports standard pipeline parallelism alongside virtual pipeline parallelism (interleaved multi-chunk schedules) via Megatron core integrations [rlinf/utils/resharding/mcore_weight_reshard.py:72-82]().

### Implementation Details
- `MegatronCoreWeightReshard` queries `parallel_state.get_virtual_pipeline_model_parallel_world_size()` to correctly group and bucketize multi-chunk pipeline model parameters [rlinf/utils/resharding/mcore_weight_reshard.py:53-60]().
- Pipeline stages coordinate micro-batch scheduling and rank layer offsets (`pp_merge_params`) to ensure correct layer re-indexing across heterogeneous pipelines without relying on rigid global strides [rlinf/utils/resharding/utils.py:125-158]().

Sources: [rlinf/utils/resharding/utils.py:125-158](), [rlinf/utils/resharding/mcore_weight_reshard.py:53-112]()

---

## 4. Expert Parallelism (EP) and Expert Tensor Parallelism (TPE)

For Mixture-of-Experts (MoE) architectures such as Qwen3-MoE and DeepSeek-V3, Expert Parallelism distributes individual expert networks across an EP communication group [rlinf/utils/resharding/reshard_config.py:44-48](). Expert Tensor Parallelism (`mg_tpe_size`) further shards the weights within each expert [rlinf/utils/resharding/reshard_config.py:47-49]().

### Configuration and Management
- `ReshardConfig` defines specialized parameters like `mg_ep_size`, `mg_tpe_size`, and `rollout_ep_size` to manage MoE weights [rlinf/utils/resharding/reshard_config.py:44-71]().
- Specialized functions like `get_tpe_gather_fn` manage the extraction and merging of gate and up projections (`linear_fc1`) across expert dimensions [rlinf/utils/resharding/utils.py:41-53]().

Sources: [rlinf/utils/resharding/utils.py:41-53](), [rlinf/utils/resharding/reshard_config.py:44-71]()

---

## 5. Context Parallelism (CP)

Context Parallelism splits long sequence dimensions across multiple GPUs to reduce activation memory during self-attention computation. Within the Megatron integration framework, sequence-packed inputs utilize preprocessing helpers to determine padding offsets and segment boundaries prior to distributed attention operations [rlinf/hybrid_engines/megatron/utils.py:26-90]().

### Sequence Packing and Unpacking
- `preprocess_packed_seqs`: Splits sequences into chunks for context parallelism, ensuring load balancing with causal masking [rlinf/hybrid_engines/megatron/utils.py:26-90]().
- `postprocess_packed_seqs`: Gathers and reconstructs outputs across the context parallel group [rlinf/hybrid_engines/megatron/utils.py:105-170]().

Sources: [rlinf/hybrid_engines/megatron/utils.py:26-170]()

---

## 6. Weight Resharding Between Training and Rollout Layouts

RLinf permits training (actor/critic) and inference (rollout engines like SGLang or vLLM) to operate under different parallelism configurations. The `MegatronCoreWeightReshard` class and `BaseConvertor` orchestrate weight collection, bucketization, and re-sharding [rlinf/utils/resharding/mcore_weight_reshard.py:49-164](), [rlinf/utils/convertor/utils.py:128-174]().

### Resharding Pipeline Architecture

```mermaid
graph TB
    subgraph Natural_Language_Space
        ActorTraining[""ActorTrainingModelLayout""]
        ReshardPipeline[""HeterogeneousReshardingLayer""]
        RolloutInference[""RolloutEngineLayout""]
    end

    subgraph Code_Entity_Space
        MM[""MegatronModelManager[rlinf/hybrid_engines/megatron/megatron_model_manager.py:181]""]
        MCWR[""MegatronCoreWeightReshard[rlinf/utils/resharding/mcore_weight_reshard.py:49]""]
        RC[""ReshardConfig[rlinf/utils/resharding/reshard_config.py:29]""]
        BC[""BaseConvertor[rlinf/utils/convertor/utils.py:128]""]
        TF[""TransformFunc[rlinf/utils/convertor/utils.py:31]""]
        SGLW[""SGLangWorker[rlinf/workers/rollout/sglang/sglang_worker.py:48]""]
    end

    ActorTraining --> MM
    MM --> MCWR
    MCWR --> RC
    MCWR --> BC
    BC --> TF
    TF --> SGLW
    ReshardPipeline --> MCWR
    RolloutInference --> SGLW
```

Sources: [rlinf/hybrid_engines/megatron/megatron_model_manager.py:181](), [rlinf/utils/resharding/mcore_weight_reshard.py:49-164](), [rlinf/utils/convertor/utils.py:31-174](), [rlinf/utils/resharding/reshard_config.py:29]()

### Key Mechanisms
- **Bucketization:** `divide_model_to_bucket` groups model state dict parameters up to a specified `bucket_capacity` (default 128MB) to prevent out-of-memory errors during cross-rank communication [rlinf/utils/resharding/mcore_weight_reshard.py:67-112]().
- **Tensor Transforms:** `TransformFunc._split_gqa_tensor` and `TransformFunc.split_expert_fc1` unpack fused Grouped-Query Attention weights and MLP projections to match target rollout dimensions [rlinf/utils/convertor/utils.py:33-109]().
- **MegatronActor Integration:** The `MegatronActor` initializes `MegatronCoreWeightReshard` with a `ReshardConfig` specifying target rollout parallelism dimensions [rlinf/workers/actor/megatron_actor_worker.py:99-126]().

Sources: [rlinf/workers/actor/megatron_actor_worker.py:99-126](), [rlinf/utils/resharding/mcore_weight_reshard.py:49-164](), [rlinf/utils/convertor/utils.py:31-174]()

---

## 7. Performance Tuning

Effective performance tuning of model parallelism involves balancing communication overhead with computational load. Key configuration parameters in RLinf allow fine-grained control over parallelism strategies for both training and rollout.

### Configuration Examples

The following YAML snippets illustrate how parallelism is configured for actor (training) and rollout (inference) components.

#### Actor Configuration (Training)
The `actor` section defines the training backend, model parallelism sizes, and optimization settings.
```yaml
actor:
  group_name: "ActorGroup"
  training_backend: megatron
  mcore_gpt: True
  spec_name: decoder_gpt

  model:
    megatron_checkpoint: /workspace/dataset/DeepSeek-R1-Distill-Qwen-1.5B-tp2-pp1
    precision: fp16
    tensor_model_parallel_size: 2
    pipeline_model_parallel_size: 1
    # For MoE models
    # expert_model_parallel_size: 8
    # expert_tensor_parallel_size: 1
    # moe_grouped_gemm: te
    sequence_parallel: True
    recompute_method: block
    recompute_granularity: full
    recompute_num_layers: 20
```
- `tensor_model_parallel_size`: Configures the Tensor Parallelism degree for the actor. [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-pipeline-mg-sgl-rollout-logprobs.yaml:165]()
- `pipeline_model_parallel_size`: Configures the Pipeline Parallelism degree for the actor. [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-pipeline-mg-sgl-rollout-logprobs.yaml:166]()
- `expert_model_parallel_size`: For MoE models, specifies the number of devices across which experts are sharded. [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:166]()
- `expert_tensor_parallel_size`: For MoE models, specifies the tensor parallelism within each expert. [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:167]()
- `moe_grouped_gemm`: Enables optimized grouped GEMM operations for MoE layers, e.g., using Triton Engine (`te`). [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:168]()
- `sequence_parallel`: Enables sequence parallelism to reduce activation memory. [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-pipeline-mg-sgl-rollout-logprobs.yaml:169]()
- `recompute_method`, `recompute_granularity`, `recompute_num_layers`: Control gradient checkpointing to trade compute for memory. [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-pipeline-mg-sgl-rollout-logprobs.yaml:173-175]()

Sources: [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-pipeline-mg-sgl-rollout-logprobs.yaml:144-175](), [examples/reasoning/config/math/qwen3-30b-grpo-megatron.yaml:164-177]()

#### Rollout Configuration (Inference)
The `rollout` section configures the inference engine (SGLang or vLLM) and its parallelism settings.
```yaml
rollout:
  group_name: "RolloutGroup"
  gpu_memory_utilization: 0.55
  model:
    model_path: /workspace/dataset/DeepSeek-R1-Distill-Qwen-1.5B
    model_type: qwen2.5
    precision: fp16
  rollout_backend: sglang # [sglang, vllm]
  tensor_parallel_size: 1
  pipeline_parallel_size: 1
  # For SGLang/vLLM specific optimizations
  sglang:
    attention_backend: triton
    use_torch_compile: False
  vllm:
    attention_backend: FLASH_ATTN
    enable_chunked_prefill: True
```
- `tensor_parallel_size`: Configures the Tensor Parallelism degree for the rollout engine. [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-pipeline-mg-sgl-rollout-logprobs.yaml:118]()
- `pipeline_parallel_size`: Configures the Pipeline Parallelism degree for the rollout engine. [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-pipeline-mg-sgl-rollout-logprobs.yaml:119]()
- `gpu_memory_utilization`: Controls the fraction of GPU memory allocated to the rollout engine, impacting KV cache size and throughput. [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-pipeline-mg-sgl-rollout-logprobs.yaml:87]()
- `rollout_backend`: Specifies the inference engine to use (`sglang` or `vllm`). [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-pipeline-mg-sgl-rollout-logprobs.yaml:100]()
- `attention_backend`: For SGLang/vLLM, specifies the attention kernel (e.g., `triton`, `flashinfer`, `FLASH_ATTN`). [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-pipeline-mg-sgl-rollout-logprobs.yaml:103](), [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-pipeline-mg-sgl-rollout-logprobs.yaml:109]()
- `use_torch_compile`: Enables PyTorch 2.0 compilation for potential performance gains in SGLang. [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-pipeline-mg-sgl-rollout-logprobs.yaml:105]()
- `enable_chunked_prefill`, `enable_prefix_caching`: vLLM-specific optimizations for prefill and KV cache management. [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-pipeline-mg-sgl-rollout-logprobs.yaml:110-111]()

Sources: [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-pipeline-mg-sgl-rollout-logprobs.yaml:84-119](), [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-pipeline-mg-vllm-rollout-logprobs.yaml:84-119](), [tests/e2e_tests/reasoning/qwen2.5-1.5b-grpo-collocated-mg-sgl-rollout-logprobs.yaml:80-115]()

---

## 8. FUSCO MoE Optimization

FUSCO (Fast Unified Sparse COmmunication) provides optimized All-to-All communication primitives designed to accelerate token routing and dispatch in Mixture-of-Experts models.

### FUSCO Initialization and Integration

```mermaid
graph LR
    subgraph Initialization_Space
        IMM[""initialize_megatron[rlinf/utils/initialize.py:156]""]
        MMM[""MegatronModelManager[rlinf/hybrid_engines/megatron/megatron_model_manager.py:181]""]
    end

    subgraph Library_Space
        FL[""FUSCOLibrary[rlinf/hybrid_engines/megatron/megatron_model_manager.py:102]""]
        FLIB[""fusco_lib[rlinf/hybrid_engines/megatron/megatron_model_manager.py:108]""]
    end

    IMM --> MMM
    MMM --> HAVE_FUSCO[""HAVE_FUSCO[rlinf/hybrid_engines/megatron/megatron_model_manager.py:109]""]
    HAVE_FUSCO --> FL
    FL --> FLIB
```

### Implementation Details
- `MegatronModelManager` dynamically inspects the environment for `FUSCOLibrary` and the `FUSCO_SO_PATH` shared object (`libfusco.so`) [rlinf/hybrid_engines/megatron/megatron_model_manager.py:101-112]().
- When available, FUSCO overrides standard All-to-All communication kernels, optimizing 2D dispatch workflows where tokens are routed across nodes and then intra-node [rlinf/hybrid_engines/megatron/megatron_model_manager.py:101-112]().

Sources: [rlinf/hybrid_engines/megatron/megatron_model_manager.py:101-112](), [rlinf/utils/initialize.py:156-186]()

---

# Page: FUSCO MoE Optimization

# FUSCO MoE Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/agent-e2e-tests.yml](.github/workflows/agent-e2e-tests.yml)
- [.github/workflows/ci-tests.yml](.github/workflows/ci-tests.yml)
- [examples/reward/preprocess_reward_dataset.py](examples/reward/preprocess_reward_dataset.py)
- [pyproject.toml](pyproject.toml)
- [requirements/agentic/sglang_0.5.4_cu12.txt](requirements/agentic/sglang_0.5.4_cu12.txt)
- [rlinf/hybrid_engines/megatron/megatron_model_manager.py](rlinf/hybrid_engines/megatron/megatron_model_manager.py)
- [rlinf/workers/reward/reward_worker.py](rlinf/workers/reward/reward_worker.py)
- [tests/e2e_tests/reasoning/moonlight-16b-grpo-mbridge-sgl.yaml](tests/e2e_tests/reasoning/moonlight-16b-grpo-mbridge-sgl.yaml)
- [tests/unit_tests/test_data.py](tests/unit_tests/test_data.py)

</details>



This page details the integration of FUSCO (Fast Unified System for Communication Optimization) in RLinf for accelerated Mixture-of-Experts (MoE) token dispatching and communication under Expert Parallelism (EP).

Sources: `[rlinf/hybrid_engines/megatron/megatron_model_manager.py:100-114]()`

---

## 1. Overview and Scope

FUSCO provides highly optimized All-to-All communication primitives tailored for MoE model training and inference. By fusing index manipulation and inter-node/intra-node communications, FUSCO reduces synchronization overhead for distributed MoE layers.

RLinf integrates FUSCO directly into the Megatron hybrid engine backend via custom PyTorch autograd functions, supporting both 1D and hierarchical 2D dispatch topologies.

Sources: `[rlinf/hybrid_engines/megatron/megatron_model_manager.py:100-114]()`

---

## 2. System Integration and Architecture

The FUSCO integration layer relies on runtime detection (`HAVE_FUSCO`), configuration encapsulation, and custom autograd wrappers (`FuscoDispatch` and related combine functions). The `MegatronModelManager` checks for the availability of FUSCO during its initialization.

Title: "Code Entity Space for FUSCO Integration Architecture"
```mermaid
graph TB
    subgraph "rlinf/hybrid_engines/megatron"
        MegatronModelManager["MegatronModelManager"]
    end

    subgraph "Code Entities"
        HAVE_FUSCO["HAVE_FUSCO"]
        FUSCOLibrary["FUSCOLibrary"]
        fusco_lib["fusco_lib"]
        dispatch_raw["dispatch_raw"]
        combine_raw["combine_raw"]
        FuscoDispatch["FuscoDispatch"]
    end

    MegatronModelManager -->|"checks"| HAVE_FUSCO
    HAVE_FUSCO -- "True" --> FUSCOLibrary
    FUSCOLibrary --> fusco_lib
    fusco_lib --> dispatch_raw
    fusco_lib --> combine_raw
    FuscoDispatch -->|"uses"| dispatch_raw
    FuscoDispatch -->|"uses"| combine_raw
```

The `MegatronModelManager` class initializes the Megatron environment and builds the transformer configuration [rlinf/hybrid_engines/megatron/megatron_model_manager.py:195-197](). It attempts to import `fusco` and `idxtools` to determine `HAVE_FUSCO` [rlinf/hybrid_engines/megatron/megatron_model_manager.py:100-114](). If successful, it loads the FUSCO shared library (`libfusco.so`) via `FUSCOLibrary` [rlinf/hybrid_engines/megatron/megatron_model_manager.py:108-109]().

Sources:
- `[rlinf/hybrid_engines/megatron/megatron_model_manager.py:100-114]()`
- `[rlinf/hybrid_engines/megatron/megatron_model_manager.py:182-206]()`

---

## 3. 2D Dispatch Mechanism and Data Flow

FUSCO supports 1D and 2D (inter-node + intra-node) dispatch workflows. When intra-node FUSCO is configured, token routing executes a two-stage hierarchical All-to-All communication pass.

Title: "Code Entity Space for 2D Dispatch and Combine Data Flow"
```mermaid
graph LR
    subgraph "Forward Pass"
        Input["hidden_states"] --> DispatchFunc["FuscoDispatch"]
        DispatchFunc --> CheckMode["is_2d_mode"]
        CheckMode -- "False" --> GlobalOnly["global_fusco_all_to_all"]
        CheckMode -- "True" --> GlobalStage["global_fusco_all_to_all"]
        GlobalStage --> IntraStage["intra_fusco_all_to_all"]
    end

    subgraph "Backward Pass"
        GradInput["grad_output"] --> CombineFunc["FuscoCombine"]
        CombineFunc --> CombineCheck["is_2d_mode"]
        CombineCheck -- "True" --> IntraCombine["intra_fusco_all_to_all"]
        IntraCombine --> SegmentReduce["torch.segment_reduce"]
        SegmentReduce --> GlobalCombine["global_fusco_all_to_all"]
        CombineCheck -- "False" --> GlobalCombineOnly["global_fusco_all_to_all"]
    end
```

- **`dispatch_raw`**: Executes cross-node routing via global All-to-All primitives and optional intra-node routing.
- **`combine_raw`**: Reverses communication during the backward pass, employing `torch.segment_reduce` for token aggregation.
- **Autograd Wrappers**: `FuscoDispatch` wraps these routines into `torch.autograd.Function` implementations.

The `get_specs` function [rlinf/hybrid_engines/megatron/megatron_model_manager.py:116-135]() is responsible for returning the appropriate GPT layer specification, which can include MoE configurations like `num_experts` and `moe_grouped_gemm`. This influences how tokens are dispatched and combined.

Sources:
- `[rlinf/hybrid_engines/megatron/megatron_model_manager.py:100-114]()`
- `[rlinf/hybrid_engines/megatron/megatron_model_manager.py:116-135]()`

---

## 4. Configuration and Expert Parallelism

Configuring FUSCO MoE optimization requires setting appropriate parallel dimensions and dispatcher parameters in the actor model configuration. These configurations are typically defined in YAML files, such as those used for reasoning and MoE training [tests/e2e_tests/reasoning/moonlight-16b-grpo-mbridge-sgl.yaml:160-186](). The `MegatronModelManager` is responsible for setting up the Megatron environment, including the `transformer_config` which holds parameters like `num_moe_experts` and `moe_grouped_gemm` [rlinf/hybrid_engines/megatron/megatron_model_manager.py:197]().

| Parameter | Configuration Path | Description |
| :--- | :--- | :--- |
| `expert_model_parallel_size` | `actor.model.expert_model_parallel_size` | Number of expert shards distributed across the model parallel group. |
| `moe_token_dispatcher_type` | `actor.model.moe_token_dispatcher_type` | Set to enable dispatcher integration with FUSCO or All-to-All communication primitives. |
| `expert_tensor_parallel_size` | `actor.model.expert_tensor_parallel_size` | Tensor parallel size applied specifically to MoE expert layers. |
| `enable_ep_moe` | `rollout.sglang.enable_ep_moe` | Enables expert parallelism for MoE layers in SGLang rollout engine. |

Sources:
- `[rlinf/hybrid_engines/megatron/megatron_model_manager.py:116-135]()`
- `[rlinf/hybrid_engines/megatron/megatron_model_manager.py:182-206]()`
- `[rlinf/hybrid_engines/megatron/megatron_model_manager.py:197]()`
- `[tests/e2e_tests/reasoning/moonlight-16b-grpo-mbridge-sgl.yaml:160-186]()`

---

# Page: Hybrid Execution and Dynamic Scheduling

# Hybrid Execution and Dynamic Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/e2e_tests/auto_placement/qwen2.5-1.5b-grpo.yaml](tests/e2e_tests/auto_placement/qwen2.5-1.5b-grpo.yaml)
- [tests/e2e_tests/dynamic_scheduler/qwen2.5-1.5b-grpo-dynamic-mg-sgl.yaml](tests/e2e_tests/dynamic_scheduler/qwen2.5-1.5b-grpo-dynamic-mg-sgl.yaml)

</details>



## Purpose and Scope

This page documents the hybrid execution, dynamic scheduling, and auto-placement autotuning subsystems in RLinf located in `toolkits/auto_placement/` and `rlinf/scheduler/`. These subsystems dynamically allocate, map, and reallocate hardware resources between environment interaction (rollout/inference) and policy training (actor). By leveraging optimization passes over task execution graphs, RLinf determines optimal disaggregated or collocated cluster layouts, while dynamic schedulers coordinate runtime execution phases such as pre-processing and dynamic weight transfers.

Sources: [tests/unit_tests/test_placement.py:30-43](), [tests/e2e_tests/dynamic_scheduler/qwen2.5-1.5b-grpo-dynamic-mg-sgl.yaml:9-20]()

---

## Auto-Placement Engine and Workflow Optimization

Before runtime, the auto-placement toolkits analyze task execution graphs to determine the optimal layout across available accelerators. 

The `AutoPlacementWorker` class is responsible for initializing component placement configurations, constructing workflow graphs, and evaluating schedule options. It leverages `Workflow` to compress strongly connected components (SCCs) and traverse s-t cuts to find optimal placement boundaries.

- **`AutoPlacementWorker`**: Manages node lookup and runs recursive schedule searches [toolkits/auto_placement/auto_placement_worker.py:42-48]()
- **`Workflow`**: Compresses SCCs and encapsulates component dependencies [toolkits/auto_placement/auto_placement_worker.py:97-99]()
- **`ComponentNode`, `MegatronNode`, `RolloutNode`, `SccNode`**: Represent execution tasks and model components within the graph topology [toolkits/auto_placement/node.py:23-66](), [toolkits/auto_placement/node.py:67-98](), [toolkits/auto_placement/node.py:101-128]()
- **`ScheduleResult`**: Base class representing placement cost metrics, sub-modes, and GPU allocations [toolkits/auto_placement/placement.py:31-88]()

Title: "Auto-Placement System and Workflow Code Entity Mapping"
```mermaid
graph TD
    subgraph "Auto_Placement_Toolkits"
        APW["AutoPlacementWorker"]
        WF["Workflow"]
        NODE["ComponentNode / MegatronNode / RolloutNode / EnvNode / EnvRolloutNode"]
        SR["ScheduleResult"]
        SCC["SccNode"]
    end

    APW -->|"builds and traverses"| WF
    WF -->|"contains"| NODE
    WF -->|"compresses into"| SCC
    APW -->|"evaluates via search"| SR
```

Sources: [toolkits/auto_placement/auto_placement_worker.py:42-48](), [toolkits/auto_placement/auto_placement_worker.py:97-99](), [toolkits/auto_placement/node.py:23-66](), [toolkits/auto_placement/node.py:67-98](), [toolkits/auto_placement/node.py:101-128](), [toolkits/auto_placement/placement.py:31-88]()

---

## Placement Strategies and Hardware Abstraction

RLinf maps logical components to physical hardware using structured placement strategies, managing resource allocation across cluster nodes and accelerators.

- **`PackedPlacementStrategy`**: Allocates processes in a close-packed manner across cluster nodes, supporting `num_hardware_per_process` and `stride` parameters [rlinf/scheduler/placement/packed.py:22-148]()
- **`FlexiblePlacementStrategy`**: Enables explicit mapping by accepting a list of global hardware ranks for each worker process [rlinf/scheduler/placement/flexible.py:23-122]()
- **`Cluster` & `NodeInfo`**: Singleton cluster manager and node metadata descriptors used by placement resolvers [tests/unit_tests/test_placement.py:45-110]()

Title: "Placement Strategy Code Entity Map"
```mermaid
classDiagram
    class PlacementStrategy {
        +__init__()
        +resolve_placement()
    }
    class PackedPlacementStrategy {
        +start_hardware_rank: int
        +end_hardware_rank: int
        +num_hardware_per_process: int
        +stride: int
        +node_group: Optional[str | Sequence[str]]
    }
    class FlexiblePlacementStrategy {
        +hardware_ranks_list: list[list[int]]
        +node_group_label: Optional[str | Sequence[str]]
    }
    class Cluster {
        +get_node_group()
        +get_node_info()
        +num_accelerators: int
    }
    class NodeInfo {
        +node_rank: int
        +num_accelerators: int
        +hardware_resources: list[HardwareResource]
    }

    PlacementStrategy <|-- PackedPlacementStrategy
    PlacementStrategy <|-- FlexiblePlacementStrategy
    PackedPlacementStrategy ..> Cluster : "uses"
    FlexiblePlacementStrategy ..> Cluster : "uses"
    Cluster "1" -- "*" NodeInfo : "manages"
```

Sources: [rlinf/scheduler/placement/packed.py:22-148](), [rlinf/scheduler/placement/flexible.py:23-122](), [tests/unit_tests/test_placement.py:45-110]()

---

## Execution Modes and Schedule Results

The optimizer evaluates different execution boundaries through specialized schedule result classes and modes.

- **`ScheduleMode`**: Defines modes such as `SINGLE_NODE`, `COLLOCATED`, and `DISAGGREGATED` to categorize execution layouts [toolkits/auto_placement/placement.py:23-29]()
- **`SingleNodeScheduleResult`**: Encapsulates a single `ComponentNode` assigned across all requested GPUs [toolkits/auto_placement/placement.py:119-138]()
- **`CollocatedScheduleResult`**: Combines source and sink workflows collocated on the same set of GPUs [toolkits/auto_placement/placement.py:141-172]()
- **`DisaggregatedScheduleResult`**: Allocates disjoint GPU ranges between source and sink workflows, managing pipeline partitioning [toolkits/auto_placement/placement.py:175-193]()

Title: "Schedule Result Class Hierarchy"
```mermaid
classDiagram
    class ScheduleResult {
        +ScheduleMode mode
        +int total_gpu_num
        +dict placement
        +float cost_per_group_batch
        +float total_cost
        +get_cost_per_group_batch() float
        +is_hybrid() bool
        +placement_str() str
        +merger_schedule_results(total_gpu_num, source_res, sink_res, is_collocated, warmup_group_num) ScheduleResult
        +find_best_schedule(first, second) ScheduleResult
    }

    class SingleNodeScheduleResult {
        +SingleNodeScheduleResult(total_gpu_num, node, cost_per_group_batch, total_cost)
    }

    class CollocatedScheduleResult {
        +ScheduleResult source_res
        +ScheduleResult sink_res
        +CollocatedScheduleResult(total_gpu_num, source_res, sink_res)
        +get_cost_per_group_batch(is_source) float
    }

    class DisaggregatedScheduleResult {
        +ScheduleResult source_res
        +ScheduleResult sink_res
        +int warmup_group_num
        +DisaggregatedScheduleResult(total_gpu_num, source_res, sink_res, warmup_group_num)
        -_get_disaggregated_time() tuple
    }

    ScheduleResult <|-- SingleNodeScheduleResult
    ScheduleResult <|-- CollocatedScheduleResult
    ScheduleResult <|-- DisaggregatedScheduleResult
```

Sources: [toolkits/auto_placement/placement.py:23-29](), [toolkits/auto_placement/placement.py:31-88](), [toolkits/auto_placement/placement.py:119-138](), [toolkits/auto_placement/placement.py:141-172](), [toolkits/auto_placement/placement.py:175-193]()

---

## Global Configuration and Divisibility Constraints

The scheduler relies on global configuration utilities to resolve constraints like batch sizes, micro-batch counts, and model parallelism.

- **`init_global_config`**: Sets up global execution parameters based on task types (`reasoning` or `embodied`) [toolkits/auto_placement/util.py:20-24]()
- **`init_global_config_reasoning`**: Initializes global configuration specifically for reasoning tasks, including `total_gpus`, `group_size`, `n_minibatches`, `rollout_batch_size`, `seq_length`, `max_running_requests`, `gpu_memory_utilization`, and `components_config` [toolkits/auto_placement/util.py:27-70]()
- **`init_global_config_env`**: Initializes global configuration for embodied tasks, including `total_gpus`, `env_num`, `profile_data`, and `components_config` [toolkits/auto_placement/util.py:72-110]()
- **`get_global_config`**: Retrieves the globally set configuration [toolkits/auto_placement/util.py:112-115]()
- **`get_valid_gpu_num_list`**: Determines valid GPU numbers for a component based on batch and group size constraints, ensuring divisibility [toolkits/auto_placement/util.py:118-137]()
- **Divisibility checks**: Ensure data-parallel (DP) sizes and model-parallel configurations meet strict cluster hardware boundaries. For example, `global_step_batch_size` must be divisible by `n_minibatches` [toolkits/auto_placement/util.py:123-125]().

Sources: [toolkits/auto_placement/util.py:20-24](), [toolkits/auto_placement/util.py:27-70](), [toolkits/auto_placement/util.py:72-110](), [toolkits/auto_placement/util.py:112-115](), [toolkits/auto_placement/util.py:118-137](), [toolkits/auto_placement/util.py:123-125]()

---

## Component Node Profiling and Cost Estimation

Each `ComponentNode` (e.g., `MegatronNode`, `RolloutNode`, `EnvNode`, `EnvRolloutNode`) has a profiling mechanism to estimate its execution cost based on the number of GPUs allocated. This cost estimation is crucial for the auto-placement algorithm to find the optimal schedule.

- **`ComponentNode`**: Abstract base class for all component nodes. It stores `role`, `max_world_size`, `model_parallel_size`, `collocated_cost_total`, and `collocated_cost_per_group_batch`. It also manages a `_gpu_num_to_cost` dictionary to cache profiled costs [toolkits/auto_placement/node.py:23-66]().
- **`_init_profile_data`**: Abstract method to be implemented by subclasses for initializing their specific profiling data [toolkits/auto_placement/node.py:44]().
- **`profile(gpu_num)`**: Returns the estimated cost for a given number of GPUs. If the cost is not cached, it might be estimated using a performance model [toolkits/auto_placement/node.py:49-50]().
- **`MegatronNode`**: Represents Actor or Inference components using the Megatron backend. It estimates cost based on a scaling model that considers linear scaling and a `scale_ratio` to account for diminishing returns [toolkits/auto_placement/node.py:67-98]().
- **`RolloutNode`**: Represents the rollout component. Its cost estimation considers `max_running_requests` and `rollout_batch_size` to determine if the component can saturate the GPUs [toolkits/auto_placement/node.py:101-128]().
- **`EnvProfiler`**: A utility class used by `EnvNode` and `EnvRolloutNode` to fit performance data (e.g., environment step time vs. number of environments) using various curve fitting methods (power law, exponential, logarithmic, polynomial) [toolkits/auto_placement/node.py:131-154](), [toolkits/auto_placement/fitter.py:20-169]().
- **`EnvNode`**: Represents the environment component. It uses `EnvProfiler` to estimate the cost based on the number of environments per instance and the total number of environments [toolkits/auto_placement/node.py:157-170]().
- **`EnvRolloutNode`**: Represents the rollout node in embodied tasks. It also uses `EnvProfiler` to estimate costs, considering `model_parallel_size` [toolkits/auto_placement/node.py:173-193]().

Title: "Component Node Profiling and Cost Estimation"
```mermaid
graph TD
    A[ComponentNode] --> B{_init_profile_data()}
    A --> C{profile(gpu_num)}
    B --> D[MegatronNode]
    B --> E[RolloutNode]
    B --> F[EnvNode]
    B --> G[EnvRolloutNode]

    D --> H{_estimate_cost(gpu_num)}
    E --> I{_estimate_cost(gpu_num)}
    F --> J[EnvProfiler]
    G --> J

    J --> K[DataFitter]
    K --> L{_power_law()}
    K --> M{_exponential()}
    K --> N{_logarithmic()}
    K --> O{_polynomial()}
```

Sources: [toolkits/auto_placement/node.py:23-66](), [toolkits/auto_placement/node.py:44](), [toolkits/auto_placement/node.py:49-50](), [toolkits/auto_placement/node.py:67-98](), [toolkits/auto_placement/node.py:101-128](), [toolkits/auto_placement/node.py:131-154](), [toolkits/auto_placement/fitter.py:20-169](), [toolkits/auto_placement/node.py:157-170](), [toolkits/auto_placement/node.py:173-193]()

---

## Dynamic Scheduler Policies and Runtime Coordination

At runtime, RLinf supports automated dynamic scheduling policies (such as `cluster.auto_scheduler = True`) that configure component boundaries dynamically across execution phases [tests/e2e_tests/dynamic_scheduler/qwen2.5-1.5b-grpo-dynamic-mg-sgl.yaml:9-20](). 

- **`auto_scheduler`**: Enables dynamic runtime schedule determination and execution steering [tests/e2e_tests/dynamic_scheduler/qwen2.5-1.5b-grpo-dynamic-mg-sgl.yaml:11]()
- **`use_pre_process_policy`**: Coordinates preparation routines before initiating iteration steps [tests/e2e_tests/dynamic_scheduler/qwen2.5-1.5b-grpo-dynamic-mg-sgl.yaml:12]()
- **`recreate_nccl_groups`**: Controls whether communication groups are re-instantiated when shifting layouts between training and inference backends [tests/e2e_tests/dynamic_scheduler/qwen2.5-1.5b-grpo-dynamic-mg-sgl.yaml:14]()
- **Component Placement Mapping**: Granular per-GPU allocation settings allowing distinct assignments for actors, rollouts, inference engines, and reward workers [tests/e2e_tests/dynamic_scheduler/qwen2.5-1.5b-grpo-dynamic-mg-sgl.yaml:15-20]()

Sources: [tests/e2e_tests/dynamic_scheduler/qwen2.5-1.5b-grpo-dynamic-mg-sgl.yaml:9-20]()

---

## Auto-Placement Execution Examples

The auto-placement worker can be invoked via shell scripts for both reasoning and embodied tasks to find optimal configurations.

- **Reasoning Task Example**: The `run_placement_autotune.sh` script in `examples/reasoning/` demonstrates how to run the `auto_placement_worker.py` for a reasoning task, specifying a configuration name like `qwen2.5-1.5b-grpo-megatron` [examples/reasoning/run_placement_autotune.sh:17-19]().
- **Embodied Task Example**: Similarly, `examples/embodiment/run_placement_autotune.sh` shows how to execute the auto-placement worker for an embodied task, using a configuration such as `maniskill_ppo_openvla_quickstart` [examples/embodiment/run_placement_autotune.sh:14-16]().
- **E2E Test**: An end-to-end test `tests/e2e_tests/auto_placement/run.sh` verifies the output of the auto-placement worker, checking if the placement string contains expected component allocations like "actor, rollout : all" [tests/e2e_tests/auto_placement/run.sh:7-17]().

Sources: [examples/reasoning/run_placement_autotune.sh:17-19](), [examples/embodiment/run_placement_autotune.sh:14-16](), [tests/e2e_tests/auto_placement/run.sh:7-17]()

---

# Page: Memory and Communication Optimization

# Memory and Memory Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/video_models.rst](docs/source-en/rst_source/examples/video_models.rst)
- [docs/source-en/rst_source/resources/faq.rst](docs/source-en/rst_source/resources/faq.rst)
- [docs/source-zh/rst_source/examples/video_models.rst](docs/source-zh/rst_source/examples/video_models.rst)
- [docs/source-zh/rst_source/resources/faq.rst](docs/source-zh/rst_source/resources/faq.rst)
- [requirements/embodied/models/diffusion.txt](requirements/embodied/models/diffusion.txt)
- [rlinf/envs/sim/diffusion/rewards/visual/ocr.py](rlinf/envs/sim/diffusion/rewards/visual/ocr.py)
- [rlinf/models/diffusion/sd3/stable_diffusion3.py](rlinf/models/diffusion/sd3/stable_diffusion3.py)
- [rlinf/models/diffusion/wan/base.py](rlinf/models/diffusion/wan/base.py)
- [rlinf/models/embodiment/base_policy.py](rlinf/models/embodiment/base_policy.py)
- [rlinf/scheduler/collective/multi_channel_pg.py](rlinf/scheduler/collective/multi_channel_pg.py)
- [rlinf/utils/pinned_offload.py](rlinf/utils/pinned_offload.py)
- [rlinf/workers/actor/fsdp_nft_policy_worker.py](rlinf/workers/actor/fsdp_nft_policy_worker.py)
- [tests/unit_tests/test_comm.py](tests/unit_tests/test_comm.py)

</details>



This wiki page details memory and communication optimization strategies implemented in RLinf to train and evaluate large embodied and agentic models efficiently on GPU-constrained hardware. These mechanisms prevent out-of-memory (OOM) failures by offloading states to the CPU [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:121-122](), utilizing pinned memory via host offloading utilities [rlinf/utils/pinned_offload.py:80-91](), trading off compute for memory via gradient checkpointing, compressing observation payloads and tensors during cross-node transport, and managing stream lifetimes and memory reclamation [rlinf/utils/utils.py:35-40]().

---

## 1. Overview

Memory and communication optimization in RLinf addresses three fundamental constraints in large-scale distributed reinforcement learning:
1.  **Static Memory Footprint** (Model parameters and optimizer states) — Managed via FSDP sharding, mixed-precision policies, and CPU offloading [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-122](), along with pinned-memory offload contexts [rlinf/utils/pinned_offload.py:80-91]().
2.  **Dynamic Memory Footprint** (Activations and temporary buffers) — Controlled through gradient checkpointing and backward prefetching [rlinf/hybrid_engines/fsdp/strategy/fsdp.py:191-192]().
3.  **Communication Overhead** (Inter-worker tensor and observation exchange) — Minimized using bucket-based synchronization, multi-channel process groups [rlinf/scheduler/collective/multi_channel_pg.py:60](), sparse patch transfers, and lossless/lossy observation compression.

Title: "Memory Pressure Sources to Code Entity Space"
```mermaid
graph TB
    subgraph "Natural Language Space"
        Params["Model Parameters and Weights"]
        OptimStates["Optimizer States (Adam/AdamW)"]
        Activations["Forward Pass Activations"]
    end

    subgraph "Code Entity Space"
        FSDPM["FSDPModelManager"]
        Offload["CPUOffload"]
        PinnedContext["pinned_offload_context"]
        Strategy["FSDPStrategy.wrap_model"]
    end

    Params --> FSDPM
    OptimStates --> FSDPM
    FSDPM --> Offload
    Offload --> PinnedContext
    Activations --> Strategy
```
Sources: [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-122](), [rlinf/hybrid_engines/fsdp/strategy/fsdp.py:138-192](), [rlinf/utils/pinned_offload.py:80-91]()

---

## 2. CPU Offloading and Gradient Checkpointing

To scale to multi-billion parameter architectures without exceeding GPU capacity, RLinf incorporates selective host-memory offloading and operator-level checkpointing.

### CPU Offloading Mechanics
Managed primarily inside `FSDPModelManager` [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-122]() and executed via `CPUOffload` [rlinf/hybrid_engines/fsdp/strategy/fsdp.py:180](), model parameters and optimizer states can be offloaded to CPU RAM when inactive.
*   **Flags**: `is_weight_offloaded` and `is_optimizer_offloaded` track offloading states [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:121-122]().
*   **Pinned Memory Integration**: The `pinned_offload_context()` decorator/context manager in `rlinf/utils/pinned_offload.py` patches `torch.Tensor.to` to automatically allocate page-locked host memory (`pin_memory=True`) during GPU-to-CPU transfers, maximizing PCIe throughput for large state dicts such as NFT rollout weights [rlinf/utils/pinned_offload.py:52-74](), [rlinf/utils/pinned_offload.py:80-91]().
*   **State Retrieval**: The utility `retrieve_model_state_dict_in_cpu()` reconstructs model state dictionaries directly in host memory [rlinf/utils/utils.py:199-208]().

### Gradient Checkpointing and Activation Memory
Gradient checkpointing recomputes activations during the backward pass rather than caching every intermediate tensor.
*   **Configuration**: Configured via configuration options passed to `FSDPStrategy.wrap_model()` [rlinf/hybrid_engines/fsdp/strategy/fsdp.py:137-192]().
*   **Backward Prefetching**: Configured via `backward_prefetch` policies to overlap gradient communication with backward pass compute [rlinf/hybrid_engines/fsdp/strategy/fsdp.py:176-178]().

Sources: [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-122](), [rlinf/hybrid_engines/fsdp/strategy/fsdp.py:137-192](), [rlinf/utils/pinned_offload.py:52-91](), [rlinf/utils/utils.py:199-208]()

---

## 3. Observation Compression and Tensor Transmission

In distributed workflows where environment simulation workers run on separate nodes from inference and rollout workers, observation payloads (particularly multi-camera high-resolution imagery) can cause severe network congestion.

*   **Multi-Channel Communication**: `MultiChannelProcessGroup` manages multiple underlying process groups to multiplex point-to-point and collective transfers across separate communication channels [rlinf/scheduler/collective/multi_channel_pg.py:60]().
*   **Inter-Worker Transfer**: Inference workers utilize `FSDPInference.load_from_actors_by_intersection()` to receive required weight shards asynchronously from actor ranks via peer-to-peer communication channels.
*   **Bucket Capacity Management**: Weight synchronization utilizes configurable bucket capacities (`bucket_capacity` default set to 128MB) to batch tensor transfers and optimize bandwidth utilization [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:125]().
*   **Tensor Compression**: The `rlinf.scheduler.collective.tensor_compression` module provides utilities for compressing tensors before transmission, reducing network bandwidth usage. This is particularly useful for large model updates or observation data. The `TensorCompressionManager` [tests/unit_tests/test_comm.py:53]() and specific codecs like `LZ4TensorCodec` [tests/unit_tests/test_comm.py:62]() and `ZstdCompressionConfig` [tests/unit_tests/test_comm.py:66]() are used for this purpose.
*   **Observation Compression**: The `rlinf.utils.obs_compression` module implements strategies for compressing observation data. This is crucial for embodied AI tasks where high-resolution sensor data can be a bottleneck.

Sources: [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:125](), `rlinf/workers/inference/fsdp_inference_worker.py`(), `rlinf/scheduler/collective/tensor_compression`(), `rlinf/utils/obs_compression`(), [tests/unit_tests/test_comm.py:53](), [tests/unit_tests/test_comm.py:62](), [tests/unit_tests/test_comm.py:66](), [rlinf/scheduler/collective/multi_channel_pg.py:60]()

---

## 4. Dynamic Batching and Data Parallel Load Balancing

Distributed reinforcement learning experiences stragglers and memory imbalance due to variable episode lengths and dynamic sequence generation.

*   **Dynamic Metric Computation**: `compute_rollout_metrics_dynamic()` processes variable-length multi-turn trajectories, aggregating prompt lengths, decode lengths, and trajectory-level rewards across data-parallel groups [rlinf/utils/distributed.py:54-79]().
*   **Reductions**: Leverages `torch.distributed.all_gather_object` and `torch.distributed.all_reduce` to synchronize metrics across ranks without dropping tokens or padding static lengths unnecessarily [rlinf/utils/distributed.py:97-146]().

Title: "Dynamic Rollout Metric Computation to Code Entity Space"
```mermaid
graph TB
    subgraph "Natural Language Space"
        TrajData["Variable-Length Trajectories & Rewards"]
        GlobalMetrics["Synchronized DP Metrics"]
    end

    subgraph "Code Entity Space"
        ComputeFunc["compute_rollout_metrics_dynamic"]
        AllGather["torch.distributed.all_gather_object"]
        AllReduce["torch.distributed.all_reduce"]
    end

    TrajData --> ComputeFunc
    ComputeFunc --> AllGather
    AllGather --> AllReduce
    AllReduce --> GlobalMetrics
```
Sources: [rlinf/utils/distributed.py:54-146]()

---

## 5. Memory Cleanup, Stream Recording, and Stability

Long-running RL loops are susceptible to memory fragmentation and caching allocator retention during asynchronous cross-worker transfers.

*   **Memory Reclamation**: `clear_memory()` synchronizes the torch execution platform, invokes garbage collection (`gc.collect()`), clears IPC references, and empties the caching allocator via `empty_cache()` [rlinf/utils/utils.py:35-40]().
*   **Stream Safety**: `tensors_record_stream()` registers tensors against active accelerator streams to prevent PyTorch's caching allocator from prematurely recycling memory storage while asynchronous background communication kernels execute [rlinf/utils/utils.py:145-180]().

Sources: [rlinf/utils/utils.py:35-40](), [rlinf/utils/utils.py:145-180]()

---

## 6. Profiling Tools and Diagnostics

RLinf provides structural tracing and debugging facilities to analyze memory anomalies and communication delays.

*   **Cluster Environment Control**: The `Cluster` singleton manages execution environment variables, logging levels, timeouts, and network interfaces [rlinf/scheduler/cluster/cluster.py]() (see cluster config management).
*   **Diagnostics Config**: Configuration classes like `ClusterConfig` [tests/unit_tests/test_comm.py:48]() support specialized profiler integrations (e.g., Nsight and rocprof-sys) for hardware-level performance analysis [rlinf/scheduler/cluster/config.py]().
*   **Collective Timeout**: The `create_device_mesh` function in `rlinf/hybrid_engines/fsdp/utils.py` ensures that the default process group for FSDP collectives uses the `RLINF_TIMEOUT` environment variable, preventing premature timeouts during long-running distributed operations [rlinf/hybrid_engines/fsdp/utils.py:85-97](). This is further tested in `test_mesh_group_uses_the_configured_timeout` [tests/unit_tests/test_fsdp.py:126-135]() and `test_mesh_group_defaults_above_the_torch_watchdog` [tests/unit_tests/test_fsdp.py:137-144](). The `MultiChannelProcessGroup` [rlinf/scheduler/collective/multi_channel_pg.py:60]() also explicitly sets timeouts for its process groups based on `Cluster.get_collective_timeout()` [rlinf/scheduler/collective/multi_channel_pg.py:173](). Issues related to FSDP collective communication timeouts are also documented in the FAQs [docs/source-en/rst_source/resources/faq.rst:227-238](), [docs/source-zh/rst_source/resources/faq.rst:227-238]().

Sources: [rlinf/scheduler/cluster/config.py](), [rlinf/hybrid_engines/fsdp/utils.py:85-97](), [tests/unit_tests/test_fsdp.py:126-135](), [tests/unit_tests/test_fsdp.py:137-144](), [tests/unit_tests/test_comm.py:48](), [rlinf/scheduler/collective/multi_channel_pg.py:60](), [rlinf/scheduler/collective/multi_channel_pg.py:173](), [docs/source-en/rst_source/resources/faq.rst:227-238](), [docs/source-zh/rst_source/resources/faq.rst:227-238]()

---

# Page: Examples and Evaluation

# Examples and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/embodied/robodojo.rst](docs/source-en/rst_source/examples/embodied/robodojo.rst)
- [docs/source-en/rst_source/examples/simulators_index.rst](docs/source-en/rst_source/examples/simulators_index.rst)
- [docs/source-zh/rst_source/examples/embodied/robodojo.rst](docs/source-zh/rst_source/examples/embodied/robodojo.rst)
- [docs/source-zh/rst_source/examples/simulators_index.rst](docs/source-zh/rst_source/examples/simulators_index.rst)
- [evaluations/robodojo/robodojo_put_bottles_into_dustbin_pi05_eval.yaml](evaluations/robodojo/robodojo_put_bottles_into_dustbin_pi05_eval.yaml)
- [evaluations/run_eval.sh](evaluations/run_eval.sh)
- [examples/embodiment/config/env/robodojo_put_bottles_into_dustbin.yaml](examples/embodiment/config/env/robodojo_put_bottles_into_dustbin.yaml)
- [requirements/embodied/envs/robodojo-override.txt](requirements/embodied/envs/robodojo-override.txt)
- [rlinf/envs/__init__.py](rlinf/envs/__init__.py)

</details>



## Purpose and Scope

This page provides a high-level overview of concrete experiments, multi-domain benchmark evaluations, and validation toolkits supported by RLinf. As a parent page, it outlines the execution pipelines for both embodied robotic control and agentic reasoning workloads, linking to dedicated child pages for deep technical specifications.

For detailed guides, see the child pages:
- **[Embodied AI Examples](#10.1)** — LIBERO, ManiSkill, MetaWorld/CALVIN, RoboTwin, RoboDojo, sim-real co-training, real-world robot control, and world model training.
- **[Agentic AI Examples](#10.2)** — Math reasoning with GRPO, online coding RL, multi-agent collaboration, and AgentLightning integration.
- **[Evaluation and Metrics](#10.3)** — Evaluation protocols, metric logging, video recording, benchmark reproduction, `evaluations/` scripts, and LeRobot toolkits.

---

## 1. Experiment Overview and Execution Flow

RLinf organizes workloads into unified distributed execution graphs parsed via Hydra configurations and launched through shell entrypoints like `evaluations/run_eval.sh` [evaluations/run_eval.sh:61-82](). Environment selection and simulator registration are managed centrally through `SupportedEnvType` in `rlinf/envs/__init__.py` [rlinf/envs/__init__.py:25-49]().

### From Natural Language Specification to Code Entities (Embodied)

The following diagram bridges high-level user prompts and Hydra configuration defaults to the concrete runner, worker, and environment classes instantiated during embodied evaluations and rollouts.

**Embodied Task-to-Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        Task[""Evaluate Pi_05 on RoboDojo""]
        Config[""evaluations/run_eval.sh / Hydra YAML""]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        Runner[""EmbodiedEvalRunner / EmbodiedRunner""]
        EnvClass[""RoboDojoEnv / ManiskillEnv / LiberoEnv""]
        RolloutWorker[""MultiStepRolloutWorker""]
        ModelManager[""HuggingFace / ApxInf Rollout Backend""]
    end

    Task --> Config
    Config --> Runner
    Runner --> EnvClass
    Runner --> RolloutWorker
    RolloutWorker --> ModelManager
```
Sources: [evaluations/run_eval.sh:61-82](), [rlinf/envs/__init__.py:25-49](), [evaluations/robodojo/robodojo_put_bottles_into_dustbin_pi05_eval.yaml:1-25]()

---

## 2. Embodied AI Examples

Embodied AI workloads support a wide range of physics simulators and benchmark environments mapped in `SupportedEnvType` [rlinf/envs/__init__.py:25-49](), including ManiSkill, LIBERO, RoboTwin, RoboDojo, MetaWorld, CALVIN, and IsaacLab. Configurations such as `examples/embodiment/config/env/robodojo_put_bottles_into_dustbin.yaml` define task-specific horizons, action dimensions, and asset paths [examples/embodiment/config/env/robodojo_put_bottles_into_dustbin.yaml:1-49]().

Execution is coordinated via evaluation scripts that set up EGL rendering contexts and dispatch jobs according to target benchmarks [evaluations/run_eval.sh:13-59](). For comprehensive walkthroughs of simulator setups, VLA policy integration (`OpenVLA`, `π₀ / π₀.₅`, `GR00T`), and real-world control scripts, see **[Embodied AI Examples](#10.1)**.

Sources: [evaluations/run_eval.sh:13-59](), [rlinf/envs/__init__.py:25-49](), [examples/embodiment/config/env/robodojo_put_bottles_into_dustbin.yaml:1-49]()

---

## 3. Agentic AI Examples

Agentic workflows combine large language model reasoning runners with tool-use servers and reinforcement learning algorithms like GRPO. These experiments leverage specialized actor-critic coordination loops to optimize multi-step reasoning tasks and online coding benchmarks.

### From Natural Language Specification to Code Entities (Agentic)

The following diagram maps high-level agentic task specifications to the corresponding distributed reasoning runners and rollout worker classes.

**Agentic Task-to-Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        AgentTask[""Run GRPO Math Reasoning / AgentLightning""]
        AgentConfig[""Hydra Reasoning YAML / Prompt Config""]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        ReasonRunner[""ReasoningRunner / AgentRunner""]
        SglWorker[""SGLang / vLLM Rollout Worker""]
        AgentWorker[""AgentLightning Calc-X Integration""]
        ModelManager[""FSDPModelManager / MegatronModelManager""]
    end

    AgentTask --> AgentConfig
    AgentConfig --> ReasonRunner
    ReasonRunner --> SglWorker
    ReasonRunner --> AgentWorker
    ReasonRunner --> ModelManager
```
Sources: [README.md:54]()

For details on math reasoning pipelines, multi-agent frameworks, and AgentLightning integration, see **[Agentic AI Examples](#10.2)**.

Sources: [README.md:54]()

---

## 4. Evaluation, Parity Testing, and Metrics

RLinf provides structured evaluation protocols via configuration files like `evaluations/robodojo/robodojo_put_bottles_into_dustbin_pi05_eval.yaml` [evaluations/robodojo/robodojo_put_bottles_into_dustbin_pi05_eval.yaml:1-40](). The `evaluations/run_eval.sh` script infers benchmark requirements, initializes simulation backends using `setup_sim_env()`, and executes evaluations across test suites [evaluations/run_eval.sh:38-82]().

Metrics, success rates, and trajectory artifacts are logged systematically to support regression tracking and comparison against established baselines. For complete details on evaluation scripts, metric logging, and benchmark reproduction, see **[Evaluation and Metrics](#10.3)**.

Sources: [evaluations/run_eval.sh:38-82](), [evaluations/robodojo/robodojo_put_bottles_into_dustbin_pi05_eval.yaml:1-40]()

---

# Page: Embodied AI Examples

# Embodied AI Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/evaluations/guides/cosmos3_sglang.rst](docs/source-en/rst_source/evaluations/guides/cosmos3_sglang.rst)
- [docs/source-en/rst_source/evaluations/guides/dreamzero_sglang.rst](docs/source-en/rst_source/evaluations/guides/dreamzero_sglang.rst)
- [docs/source-en/rst_source/evaluations/guides/libero.rst](docs/source-en/rst_source/evaluations/guides/libero.rst)
- [docs/source-en/rst_source/evaluations/guides/maniskill_ood.rst](docs/source-en/rst_source/evaluations/guides/maniskill_ood.rst)
- [docs/source-en/rst_source/evaluations/guides/robotwin.rst](docs/source-en/rst_source/evaluations/guides/robotwin.rst)
- [docs/source-en/rst_source/evaluations/reference/models.rst](docs/source-en/rst_source/evaluations/reference/models.rst)
- [docs/source-en/rst_source/examples/embodied/pi0_fast.rst](docs/source-en/rst_source/examples/embodied/pi0_fast.rst)
- [docs/source-en/rst_source/examples/vla_wam_index.rst](docs/source-en/rst_source/examples/vla_wam_index.rst)
- [docs/source-zh/rst_source/evaluations/guides/cosmos3_sglang.rst](docs/source-zh/rst_source/evaluations/guides/cosmos3_sglang.rst)
- [docs/source-zh/rst_source/evaluations/guides/dreamzero_sglang.rst](docs/source-zh/rst_source/evaluations/guides/dreamzero_sglang.rst)
- [docs/source-zh/rst_source/evaluations/guides/libero.rst](docs/source-zh/rst_source/evaluations/guides/libero.rst)
- [docs/source-zh/rst_source/evaluations/guides/maniskill_ood.rst](docs/source-zh/rst_source/evaluations/guides/maniskill_ood.rst)
- [docs/source-zh/rst_source/evaluations/guides/robotwin.rst](docs/source-zh/rst_source/evaluations/guides/robotwin.rst)
- [docs/source-zh/rst_source/evaluations/reference/models.rst](docs/source-zh/rst_source/evaluations/reference/models.rst)
- [docs/source-zh/rst_source/examples/embodied/pi0_fast.rst](docs/source-zh/rst_source/examples/embodied/pi0_fast.rst)
- [docs/source-zh/rst_source/examples/vla_wam_index.rst](docs/source-zh/rst_source/examples/vla_wam_index.rst)
- [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml](examples/embodiment/config/libero_10_grpo_openvlaoft.yaml)

</details>



## Purpose and Scope
This page provides technical walkthroughs for training and evaluating Vision-Language-Action (VLA) models using RLinf across diverse simulation benchmarks and real-world setups. It details the implementation, configuration, and data flow for LIBERO, ManiSkill, MetaWorld/CALVIN, RoboTwin, sim-real co-training, real-world Franka control, world model and video-generation policy fine-tuning (DreamZero, Cosmos3), and standalone evaluation toolkits.

---

## 1. LIBERO and ManiSkill Manipulation Experiments
LIBERO and ManiSkill environments are integrated using multi-process rendering architectures and specialized data configurations to maximize throughput during distributed RL training [rlinf/envs/libero/libero_env.py:111-160]().

- **Environment Integration**: `LiberoEnv` manages the simulation lifecycle across standard, Pro, and Plus benchmark suites (`libero_spatial`, `libero_object`, `libero_goal`, `libero_10`) [rlinf/envs/libero/libero_env.py:111-160](). Path resolution logic in `_repoint_libero_config` dynamically patches absolute paths in cached assets to prevent environment loading mismatches [rlinf/envs/libero/libero_env.py:42-56]().
- **Data Mapping**: The `LeRobotLiberoDataConfig` and `LeRobotManiSkillDataConfig` map datasets directly into the OpenPI and OpenVLA training pipelines, supporting `pi0_libero`, `pi05_libero`, and `openvla-oft` configurations [rlinf/models/embodiment/openpi/dataconfig/__init__.py:78-130]().
- **Inference Backends**: Beyond native execution, evaluation pipelines support high-throughput serving via SGLang (e.g., `Cosmos3SGLangAdapter` and DreamZero SGLang backends) and the ApxInf low-level engine (`apxinf_robo.load_bare_model`) to accelerate rollout generation [docs/source-en/rst_source/evaluations/guides/cosmos3_sglang.rst:6-27](), [docs/source-en/rst_source/evaluations/guides/libero.rst:126-147]().
- **Configuration Layouts**: Training configurations like `examples/embodiment/config/libero_10_grpo_openvlaoft.yaml` specify actor FSDP training engines, GRPO advantage calculation (`adv_type: grpo`), and action-level or chunk-level reward models [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-68](). ManiSkill setups combine PPO (`adv_type: gae`) with LoRA-adapted OpenVLA-OFT models [examples/embodiment/config/maniskill_ppo_openvlaoft.yaml:1-147]().

Sources: [rlinf/envs/libero/libero_env.py:42-160](), [rlinf/models/embodiment/openpi/dataconfig/__init__.py:78-130](), [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:1-68](), [docs/source-en/rst_source/evaluations/guides/cosmos3_sglang.rst:6-27](), [docs/source-en/rst_source/evaluations/guides/libero.rst:126-147]()

---

## 2. RoboTwin Dual-Arm Manipulation
`RoboTwin` is a bimanual manipulation simulation platform supported in RLinf across 22+ benchmark tasks such as `place_empty_cup` and `adjust_bottle` [docs/source-en/rst_source/evaluations/guides/robotwin.rst:4-94]().

- **Algorithm Performance**: Combining VLA models with GRPO or PPO yields significant task success rate lifts over supervised fine-tuning baselines [docs/source-en/rst_source/evaluations/guides/robotwin.rst:4]().
- **Observation & Action Space**: Processes head-camera RGB images, optional wrist cameras, and proprioceptive states for bimanual robotic control [docs/source-en/rst_source/evaluations/guides/robotwin.rst:40-41](). RLinf overrides SAPIEN's near clipping plane to 0.01 m (`env.eval.camera_near`) to prevent wrist cameras from clipping gripper fingers [docs/source-en/rst_source/evaluations/guides/robotwin.rst:39]().
- **Evaluation Protocols**: Uses pre-filtered success seeds defined in `rlinf/envs/sim/robotwin/seeds/eval_seeds.json` to fix initial scenes and language instructions across workers [docs/source-en/rst_source/evaluations/guides/robotwin.rst:142-148]().

Sources: [docs/source-en/rst_source/evaluations/guides/robotwin.rst:4-148]()

---

## 3. MetaWorld and CALVIN Generalization Workflows
RLinf supports multi-task and long-horizon generalization benchmarks via MetaWorld and CALVIN.
- **MetaWorld**: Configures multi-task reinforcement learning workflows using PPO or GRPO with OpenVLA-OFT and OpenPI models [examples/embodiment/config/metaworld_50_grpo_openvlaoft.yaml:1-30]().
- **CALVIN**: Provides long-horizon instruction-following evaluation protocols where policies must execute continuous chains of manipulation tasks conditioned on natural language commands [docs/source-en/rst_source/examples/embodied/pi0.rst:77-79]().

Sources: [examples/embodiment/config/metaworld_50_grpo_openvlaoft.yaml:1-30](), [docs/source-en/rst_source/examples/embodied/pi0.rst:77-79]()

---

## 4. Sim-Real Co-Training and Real-World Robot Control (Franka)
Sim-real co-training bridges the reality gap by jointly optimizing reinforcement learning objectives in simulation with supervised fine-tuning on real-world trajectories [docs/source-en/rst_source/examples/embodied/co_training.rst:10-13]().

- **Co-Training Pipeline**: Combines PPO in a ManiSkill digital twin with real-world SFT loss by setting `enable_sft_co_train: True` and tuning `sft_loss_weight` [docs/source-en/rst_source/examples/embodied/co_training.rst:18-205]().
- **Real-World Franka Control**: Controls physical Franka Emika Panda arms using continuous Cartesian delta actions [docs/source-en/rst_source/examples/embodied/franka.rst:15-80](). Real-Time Correction (RTC) via `OpenPi0ForRLActionPrediction` ensures consistency between newly sampled action chunks and unexecuted tails of previous chunks [rlinf/models/embodiment/openpi/openpi_action_model.py:71-73]().

Sources: [docs/source-en/rst_source/examples/embodied/co_training.rst:10-205](), [docs/source-en/rst_source/examples/embodied/franka.rst:15-80](), [rlinf/models/embodiment/openpi/openpi_action_model.py:71-73]()

---

## 5. World Model Fine-Training and Training (DreamZero / Cosmos3 / IsaacLab / GR00T)
- **DreamZero & Cosmos3**: Fine-tunes video generation diffusion models (such as WAN-based backbones) into VLA policies using LeRobot datasets [docs/source-en/rst_source/examples/embodied/sft_dreamzero.rst:8-187](). Evaluation can be conducted natively or through SGLang embodied servers where `Cosmos3SGLangAdapter` batches prompts and de-normalizes generated rot6d action chunks [docs/source-en/rst_source/evaluations/guides/cosmos3_sglang.rst:9-24]().
- **IsaacLab**: Integrates NVIDIA IsaacLab for high-throughput GPU-accelerated simulation [docs/source-en/rst_source/examples/embodied/isaaclab.rst:15-60](). `IsaacLabPolicy` maps multi-view RGB observations and proprioception to continuous actions [rlinf/models/embodiment/openpi/policies/isaaclab_policy.py:20-45]().
- **GR00T**: Supports NVIDIA GR00T models with flow-matching action heads and FSDP-based training [docs/source-en/rst_source/examples/embodied/gr00t.rst:15-99](). The `EmbodimentTag` enum and `EMBODIMENT_TAG_MAPPING` map robot embodiments to projector indices in the Action Expert Module [rlinf/models/embodiment/gr00t/embodiment_tags.py:18-76]().

Sources: [docs/source-en/rst_source/evaluations/guides/cosmos3_sglang.rst:9-24](), [docs/source-en/rst_source/examples/embodied/sft_dreamzero.rst:8-187](), [docs/source-en/rst_source/examples/embodied/isaaclab.rst:15-60](), [rlinf/models/embodiment/openpi/policies/isaaclab_policy.py:20-45](), [docs/source-en/rst_source/examples/embodied/gr00t.rst:15-99](), [rlinf/models/embodiment/gr00t/embodiment_tags.py:18-76]()

---

## 6. Standalone Eval Script Toolkits & Evaluation Runner
RLinf provides unified evaluation entrypoints and dedicated runner abstractions to assess trained VLA checkpoints across simulators.
- **EmbodiedEvalRunner**: Coordinates evaluation loops, utilizing communication channels to pass observations and actions between rollout workers and simulation environments [rlinf/runners/embodied_eval_runner.py:32-66]().
- **Metrics Aggregation**: Aggregates episode outcomes to compute success rates (e.g., `eval/success_once`) [rlinf/runners/embodied_eval_runner.py:83-91]().
- **Video Recording**: Evaluation videos are saved by configuring `env.eval.video_cfg.save_video: True` and specifying `video_base_dir` in Hydra configurations [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:94-97]().

Sources: [rlinf/runners/embodied_eval_runner.py:32-91](), [examples/embodiment/config/libero_10_grpo_openvlaoft.yaml:94-97]()

---

## 7. System-to-Code Mappings

### Diagram: Embodied Evaluation and Runner Execution Flow
```mermaid
graph TD
    subgraph Natural_Language_Space
        NL1["Embodied Evaluation Runner"]
        NL2["LIBERO Environment Handler"]
        NL3["RoboTwin Bimanual Benchmark"]
    end

    subgraph Code_Entity_Space
        CE1["EmbodiedEvalRunner"]
        CE2["LiberoEnv"]
        CE3["RoboTwinEnv"]
        CE4["_repoint_libero_config"]

        NL1 --> CE1
        NL2 --> CE2
        NL3 --> CE3
        CE2 --> CE4
    end
```
Sources: [rlinf/runners/embodied_eval_runner.py:32-66](), [rlinf/envs/libero/libero_env.py:42-160](), [docs/source-en/rst_source/evaluations/guides/robotwin.rst:144-148]()

### Diagram: SGLang and Action Adapter Mapping
```mermaid
graph TD
    subgraph Natural_Language_Space
        NL1["Cosmos3 SGLang Serving"]
        NL2["DreamZero SGLang Integration"]
        NL3["OpenPI Action Prediction"]
    end

    subgraph Code_Entity_Space
        CE1["Cosmos3SGLangAdapter"]
        CE2["SGLangEmbodiedWorker"]
        CE3["OpenPi0ForRLActionPrediction"]
        CE4["EmbodimentTag"]

        NL1 --> CE1
        NL2 --> CE2
        NL3 --> CE3
        CE1 --> CE2
        CE3 --> CE4
    end
```
Sources: [docs/source-en/rst_source/evaluations/guides/cosmos3_sglang.rst:9-24](), [docs/source-en/rst_source/evaluations/guides/dreamzero_sglang.rst:75-83](), [rlinf/models/embodiment/openpi/openpi_action_model.py:71-73](), [rlinf/models/embodiment/gr00t/embodiment_tags.py:18-59]()

---

# Page: Agentic AI Examples

# Agentic AI Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/examples/agentic/agentlightning_calc_x.rst](docs/source-en/rst_source/examples/agentic/agentlightning_calc_x.rst)
- [docs/source-zh/rst_source/examples/agentic/agentlightning_calc_x.rst](docs/source-zh/rst_source/examples/agentic/agentlightning_calc_x.rst)
- [requirements/agentic/agentlightning_constraints.txt](requirements/agentic/agentlightning_constraints.txt)
- [tests/e2e_tests/agent/searchr1/qwen2.5-1.5b-fsdp.yaml](tests/e2e_tests/agent/searchr1/qwen2.5-1.5b-fsdp.yaml)
- [tests/e2e_tests/reasoning/qwen2.5-1.5b-ppo-collocated-mg-sgl.yaml](tests/e2e_tests/reasoning/qwen2.5-1.5b-ppo-collocated-mg-sgl.yaml)

</details>



This wiki page provides technical walkthroughs and architectural details for training agentic AI models using RLinf. It covers math reasoning with Group Relative Policy Optimization (GRPO), online coding and tool-augmented reasoning (such as Search-R1), multi-agent collaboration (such as WideSeek-R1), and AgentLightning integration (`calc_x`) [docs/source-en/rst_source/examples/agentic/index.rst:4-6]().

---

## 1. Overview of Agentic Training Pipeline

Agentic training in RLinf coordinates multi-turn interactions between language model policies, external execution environments (such as search engines, calculators, or coding terminals), reward verification functions, and distributed actors (`FSDP` or `Megatron`) [docs/source-en/rst_source/examples/agentic/index.rst:4-6](). This orchestration is managed by `AgentRunner` (`[rlinf/runners/agent_runner.py:42]()`) and `AgentLoopWorker` (`[rlinf/workers/agent/agent_loop.py:82]()`).

Title: Agentic Training Dataflow (Natural Language Space to Code Entity Space)
```mermaid
graph TB
    subgraph NaturalLanguageSpace
        Dataset["DatasetInitialization"]
        Prompt["PromptSampling"]
        Rollout["RolloutWorker"]
        AgentLoop["AgentLoopWorker"]
        Tools["ToolWorker"]
        Actor["MegatronActor"]
    end

    subgraph CodeEntitySpace
        DS[""rlinf/data/datasets/reasoning.py:create_reasoning_datasets""]
        RW[""rlinf/workers/rollout/utils:get_rollout_backend_worker""]
        AL[""rlinf/workers/agent/agent_loop.py:AgentLoopWorker""]
        TW[""rlinf/workers/agent/tool_worker.py:ToolWorker""]
        AC[""rlinf/workers/actor/megatron_actor_worker.py:MegatronActor""]
    end

    Dataset --> Prompt
    Prompt --> Rollout
    Rollout --> AgentLoop
    AgentLoop --> Tools
    Tools --> AgentLoop
    AgentLoop --> Actor
    Actor -.-> Rollout

    Dataset --- DS
    Rollout --- RW
    AgentLoop --- AL
    Tools --- TW
    Actor --- AC
```
Sources: `[docs/source-en/rst_source/examples/agentic/index.rst:4-6]`, `[rlinf/runners/agent_runner.py:42-157]`, `[rlinf/workers/agent/agent_loop.py:82-156]`

- **Dataset Initialization**: Configured via reasoning dataset builders [docs/source-en/rst_source/examples/agentic/index.rst:4-6]().
- **Agent Loop Workers**: Subclasses of `AgentLoopWorker` (`[rlinf/workers/agent/agent_loop.py:82-116]()`) manage multi-turn conversation states, asynchronous generation requests (`[rlinf/workers/agent/agent_loop.py:136-159]()`), and tool-call parsing (`[rlinf/workers/agent/agent_loop.py:113-116]()`).
- **Tool Workers**: Implemented via `ToolWorker` (`[rlinf/workers/agent/tool_worker.py]()`), handling stateless and session-based execution requests over dedicated communication channels (`[rlinf/runners/agent_runner.py:100-109]()`).
- **Actor Training**: Megatron and FSDP actor workers update policy weights and synchronize parameters with rollout engines (`[rlinf/runners/agent_runner.py:158-166]()`).

Sources: `[docs/source-en/rst_source/examples/agentic/index.rst:4-6]`, `[rlinf/runners/agent_runner.py:42-166]`, `[rlinf/workers/agent/agent_loop.py:82-183]`

---

## 2. Math Reasoning and GRPO Training

Math reasoning pipelines in RLinf leverage Group Relative Policy Optimization (GRPO) to train models like Qwen2.5 and Moonlight-16B on mathematical problem-solving tasks. The algorithm computes group-level relative advantages without requiring a separate critic network [docs/source-en/rst_source/examples/agentic/index.rst:4-6]().

- **GRPO Configuration**: Parameters such as `algorithm.adv_type: grpo_dynamic`, `algorithm.advantage_mode: turn`, and `algorithm.group_size` govern group rollout and advantage calculation [examples/agent/agentlightning/calc_x/config/base_calc_x.yaml:64-65]().
- **Dynamic Rollout Batching**: `agentloop.is_dynamic_rollout_batch: True` packs compatible multi-turn samples within trajectories to prevent redundant prefix recomputation during training updates (`[examples/agent/agentlightning/calc_x/config/base_calc_x.yaml:88]()`).
- **Model Integration**: Employs deep integration with Megatron-Bridge actor sharding and SGLang/vLLM rollout backends (`[examples/agent/agentlightning/calc_x/config/base_calc_x.yaml:104]()`).
- **Moonlight-16B GRPO Training**: For Moonlight-16B-A3B-Instruct, GRPO is applied with token-level loss and minibatch early-stopping. Rewards are +5 for correct final answers and -5 for incorrect ones [docs/source-en/rst_source/examples/agentic/math_reasoning/moonlight.rst:61-71](). The model uses a DeepSeek-V3 architecture with Multi-Latent Attention (MLA) and Mixture-of-Experts (MoE) [docs/source-en/rst_source/examples/agentic/math_reasoning/moonlight.rst:40-47]().

Sources: `[docs/source-en/rst_source/examples/agentic/index.rst:4-6]`, `[examples/agent/agentlightning/calc_x/config/base_calc_x.yaml:64-65]`, `[examples/agent/agentlightning/calc_x/config/base_calc_x.yaml:88]`, `[examples/agent/agentlightning/calc_x/config/base_calc_x.yaml:104]`, `[docs/source-en/rst_source/examples/agentic/math_reasoning/moonlight.rst:40-47]`, `[docs/source-en/rst_source/examples/agentic/math_reasoning/moonlight.rst:61-71]`

---

## 3. Tool-Augmented Reasoning (Search-R1) and Online Coding RL

Search-R1 and online coding recipes extend LLM reasoning to multi-turn interactions with retrieval tools (e.g., local FAISS or Qdrant wiki servers) and execution sandboxes [docs/source-en/rst_source/examples/agentic/index.rst:4-6]().

### Execution Flow in Training Script
The training script configures rollout workers, agent loops, singleton tool workers, and an `AgentRunner` instance (`[rlinf/runners/agent_runner.py:42-112]()`).

Title: Tool-Augmented Execution Flow
```mermaid
graph LR
    subgraph ExecutionSpace
        Runner[""rlinf/runners/agent_runner.py:AgentRunner""]
        Loop[""rlinf/workers/agent/agent_loop.py:AgentLoopWorker""]
        Tool[""rlinf/workers/agent/tool_worker.py:ToolWorker""]
    end
    
    Runner --> Loop
    Loop --> Tool
```
Sources: `[rlinf/runners/agent_runner.py:42-112]`, `[rlinf/workers/agent/agent_loop.py:82-183]`

- **Configuration Options**: Configurations set `agentloop.is_dynamic_rollout_batch: True` and specify multi-level loss scales (`group_level`, `agent_level`, `turn_level`) for precise credit assignment across multi-turn trajectories (`[examples/agent/agentlightning/calc_x/config/base_calc_x.yaml:88]()`).

Sources: `[docs/source-en/rst_source/examples/agentic/index.rst:4-6]`, `[rlinf/runners/agent_runner.py:42-112]`, `[rlinf/workers/agent/agent_loop.py:82-183]`, `[examples/agent/agentlightning/calc_x/config/base_calc_x.yaml:88]`

---

## 4. Multi-Agent Collaboration: WideSeek-R1

WideSeek-R1 applies multi-agent reinforcement learning (MARL) for broad information retrieval, utilizing a lead-agent and subagent architecture to scale information gathering across parallel execution threads [docs/source-en/rst_source/examples/agentic/index.rst:15-19]().

- **Online Mode**: Uses web search APIs and webpage access tools requiring specific environment keys [docs/source-en/rst_source/examples/agentic/index.rst:15-19]().
- **Offline Mode**: Leverages local vector retrieval services and corpus stores [docs/source-en/rst_source/examples/agentic/index.rst:15-19]().
- **Judge Model**: Uses an LLM judge for reliable feedback, configured via `agentloop.use_local_judge: true` (`[rlinf/runners/agent_runner.py:42-68]()`).
- **Agent Workers**: Implemented via multi-agent loop abstractions supporting dynamic rollout batching (`[examples/agent/agentlightning/calc_x/config/base_calc_x.yaml:88]()`).

Sources: `[docs/source-en/rst_source/examples/agentic/index.rst:15-19]`, `[rlinf/runners/agent_runner.py:42-68]`, `[examples/agent/agentlightning/calc_x/config/base_calc_x.yaml:88]`

---

## 5. AgentLightning Integration and Calc-X

RLinf integrates with `AgentLightning` to train agents that leverage tools (such as MCP calculator servers and AutoGen agent chat) for multi-step mathematical problem solving (`calc_x`) [docs/source-en/rst_source/examples/agentic/agentlightning_calc_x.rst:1-29]().

- **Installation**: Requires constrained OpenTelemetry versions (`[requirements/agentic/agentlightning_constraints.txt:1-8]()`) and `AgentLightning 0.3.0` (`[.github/workflows/agent-e2e-tests.yml:110-115]()`) to ensure compatibility with rollout telemetry spans.
- **Data Preparation**: The `calc_x` dataset needs to be downloaded and extracted [docs/source-en/rst_source/examples/agentic/agentlightning_calc_x.rst:58-62]().
- **Training Orchestration**: Managed by `AgentLightningRLinfRunner` (`[rlinf/runners/agentlightning_runner.py:69-92]()`), where AgentLightning handles high-level agent traces while RLinf's distributed actor (`MAMegatronActor`) and SGLang agent rollout server handle policy parameter updates (`[rlinf/runners/agentlightning_runner.py:133-168]()`).
- **Evaluation**: Standalone evaluation is supported via evaluation-specific configurations (`[docs/source-en/rst_source/examples/agentic/agentlightning_calc_x.rst:121-129]()`).

Sources: `[docs/source-en/rst_source/examples/agentic/agentlightning_calc_x.rst:1-129]`, `[rlinf/runners/agentlightning_runner.py:69-168]`, `[.github/workflows/agent-e2e-tests.yml:90-123]`, `[requirements/agentic/agentlightning_constraints.txt:1-8]`

---

## 6. Natural Language Space to Code Entity Space Mapping

The following diagrams map user-facing configuration options and agentic reasoning tasks to their underlying code implementations in the RLinf repository.

Title: Config to Code Mapping (Natural Language Space to Code Entity Space)
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        AgentLoopYAML["agentloop.is_dynamic_rollout_batch: true"]
        ToolYAML["tools.search.server_addr: 0.0.0.0:8000"]
        BackendYAML["actor.training_backend: megatron"]
        JudgeLocalYAML["agentloop.use_local_judge: true"]
    end

    subgraph CodeEntitySpace
        AgentLoopClass[""rlinf/workers/agent/agent_loop.py:AgentLoopWorker""]
        ToolClass[""rlinf/workers/agent/tool_worker.py:ToolWorker""]
        ActorClass[""rlinf/workers/actor/megatron_actor_worker.py:MegatronActor""]
        AgentRunner[""rlinf/runners/agent_runner.py:AgentRunner""]
    end

    AgentLoopYAML --> AgentLoopClass
    ToolYAML --> ToolClass
    BackendYAML --> ActorClass
    JudgeLocalYAML --> AgentRunner
```
Sources: `[rlinf/workers/agent/agent_loop.py:82-116]`, `[rlinf/workers/agent/tool_worker.py]()`, `[rlinf/runners/agent_runner.py:42-68]`

Title: Agentic Component Topology
```mermaid
graph LR
    subgraph ExecutionSpace
        Runner[""rlinf/runners/agent_runner.py:AgentRunner""]
        Loop[""rlinf/workers/agent/agent_loop.py:AgentLoopWorker""]
        Tool[""rlinf/workers/agent/tool_worker.py:ToolWorker""]
        Actor[""rlinf/workers/actor/megatron_actor_worker.py:MegatronActor""]
    end

    Runner --> Loop
    Loop --> Tool
    Loop --> Actor
```
Sources: `[rlinf/runners/agent_runner.py:42-166]`, `[rlinf/workers/agent/agent_loop.py:82-183]`

---

# Page: Evaluation and Metrics

# Evaluation and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/evaluations/guides/index.rst](docs/source-en/rst_source/evaluations/guides/index.rst)
- [docs/source-en/rst_source/evaluations/guides/simple.rst](docs/source-en/rst_source/evaluations/guides/simple.rst)
- [docs/source-en/rst_source/evaluations/index.rst](docs/source-en/rst_source/evaluations/index.rst)
- [docs/source-en/rst_source/evaluations/reference/cli.rst](docs/source-en/rst_source/evaluations/reference/cli.rst)
- [docs/source-en/rst_source/evaluations/reference/configuration.rst](docs/source-en/rst_source/evaluations/reference/configuration.rst)
- [docs/source-en/rst_source/examples/embodied/psi0.rst](docs/source-en/rst_source/examples/embodied/psi0.rst)
- [docs/source-en/rst_source/examples/embodied/robodojo.rst](docs/source-en/rst_source/examples/embodied/robodojo.rst)
- [docs/source-en/rst_source/examples/simulators_index.rst](docs/source-en/rst_source/examples/simulators_index.rst)
- [docs/source-zh/rst_source/evaluations/guides/index.rst](docs/source-zh/rst_source/evaluations/guides/index.rst)
- [docs/source-zh/rst_source/evaluations/guides/simple.rst](docs/source-zh/rst_source/evaluations/guides/simple.rst)
- [docs/source-zh/rst_source/evaluations/index.rst](docs/source-zh/rst_source/evaluations/index.rst)
- [docs/source-zh/rst_source/evaluations/reference/cli.rst](docs/source-zh/rst_source/evaluations/reference/cli.rst)
- [docs/source-zh/rst_source/evaluations/reference/configuration.rst](docs/source-zh/rst_source/evaluations/reference/configuration.rst)
- [docs/source-zh/rst_source/examples/embodied/robodojo.rst](docs/source-zh/rst_source/examples/embodied/robodojo.rst)
- [docs/source-zh/rst_source/examples/simulators_index.rst](docs/source-zh/rst_source/examples/simulators_index.rst)
- [evaluations/libero/libero_spatial_eval_pi05_RTC.yaml](evaluations/libero/libero_spatial_eval_pi05_RTC.yaml)
- [evaluations/realworld/realworld_pnp_eval_pi05_sft_RTC.yaml](evaluations/realworld/realworld_pnp_eval_pi05_sft_RTC.yaml)
- [evaluations/robodojo/robodojo_put_bottles_into_dustbin_pi05_eval.yaml](evaluations/robodojo/robodojo_put_bottles_into_dustbin_pi05_eval.yaml)
- [evaluations/run_eval.sh](evaluations/run_eval.sh)
- [examples/embodiment/config/env/robodojo_put_bottles_into_dustbin.yaml](examples/embodiment/config/env/robodojo_put_bottles_into_dustbin.yaml)
- [requirements/embodied/envs/robodojo-override.txt](requirements/embodied/envs/robodojo-override.txt)
- [rlinf/envs/__init__.py](rlinf/envs/__init__.py)

</details>



This page documents RLinf's evaluation protocols, metric collection architecture, metric logging infrastructure, evaluation runner orchestration, and benchmark reproduction tools. It covers how metrics are collected from distributed worker groups, aggregated across ranks, logged to backends (TensorBoard, WandB, SwanLab), and how evaluation, video recording, benchmark reproduction, and standalone scripts (such as LIBERO, ManiSkill, RoboTwin, RoboDojo, SGLang, and ApxInf backends) are executed [evaluations/run_eval.sh:61-82](), [evaluations/eval_embodied_agent.py:32-39]().

---

## 1. Metric Collection Architecture

RLinf collects metrics from multiple distributed worker groups (environment, rollout, actor, critic, and reward) and aggregates them into a unified view. The system relies on a modular architecture where specialized workers push results through communication channels.

### Data Flow and Aggregation

In embodied tasks, `EmbodiedEvalRunner` coordinates the interaction between `EnvWorker` and rollout worker groups (such as `MultiStepRolloutWorker` or `ApxInfRolloutWorker`) via channel communication [evaluations/eval_embodied_agent.py:48-88](). For evaluation-only paths like ApxInf or standard HuggingFace/SGLang setups, observations are received, predictions are computed, and actions are sent back to environment workers [evaluations/eval_embodied_agent.py:48-95]().

For evaluation metrics computation, result aggregation handles success rates, episode lengths, and returns across parallel environment results [docs/source-en/rst_source/evaluations/reference/configuration.rst:49-74]().

#### Metric Data Flow Diagram
```mermaid
graph TB
    subgraph "Worker_Entities"
        EnvWorker["EnvWorker"]
        RolloutWorker["MultiStepRolloutWorker"]
    end
    
    subgraph "Orchestration"
        EvalRunner["EmbodiedEvalRunner"]
        MetricLogger["MetricLogger"]
    end
    
    subgraph "Aggregation_Logic"
        ComputeEval["compute_evaluate_metrics"]
        PrintTable["print_metrics_table"]
    end
    
    subgraph "Logging_Backends"
        TensorBoard["TensorBoard"]
        WandB["WandB"]
        SwanLab["SwanLab"]
    end
    
    EnvWorker -- "EnvResults" --> EvalRunner
    RolloutWorker -- "RolloutResults" --> EvalRunner
    EvalRunner -- "List[Results]" --> ComputeEval
    ComputeEval -- "Aggregated Dict" --> MetricLogger
    MetricLogger -- "Log" --> TensorBoard
    MetricLogger -- "Log" --> WandB
    MetricLogger -- "Log" --> SwanLab
```

Sources: [evaluations/eval_embodied_agent.py:48-95]()

### Metric Categories

RLinf organizes metrics into namespaced categories for clear visualization across backends:

| Category | Prefix | Description | Example Metrics |
|----------|--------|-------------|-----------------|
| **Environment** | `eval/` | Episode-level statistics | `success_once`, `return`, `episode_len` [docs/source-en/rst_source/evaluations/reference/configuration.rst:49-74]() |
| **SFT Training** | `train/` | Supervised learning metrics | `loss`, `step_metrics` [docs/source-en/rst_source/evaluations/reference/configuration.rst:49-74]() |
| **Reasoning** | `reward/` | Agentic reward statistics | `reward_score`, `down_sample_rate` |
| **Replay** | `replay/` | Buffer and intervention stats | `actor_switch_rate`, `intervention_rate` |

Sources: [docs/source-en/rst_source/evaluations/reference/configuration.rst:49-74]()

---

## 2. Metric Logging Infrastructure

The `MetricLogger` class serves as the central interface for dispatching metrics to supported logging backends (`wandb`, `swanlab`, and `tensorboard`) [evaluations/realworld/realworld_pnp_eval_pi05_sft_RTC.yaml:48-52]().

*   **Initialization & Bundle Creation**: `MetricLogger` reads configuration parameters from `cfg.runner.logger`, setting up project names, experiment names, and optional per-worker logging directories [evaluations/libero/libero_spatial_eval_pi05_RTC.yaml:32-36]().
*   **Logging Execution**: The `log` method accepts step indices and dictionary payloads, broadcasting scalar metrics across all active monitoring backends [evaluations/libero/libero_spatial_eval_pi05_RTC.yaml:32-36]().

Sources: [evaluations/libero/libero_spatial_eval_pi05_RTC.yaml:32-36](), [evaluations/realworld/realworld_pnp_eval_pi05_sft_RTC.yaml:48-52]()

---

## 3. Benchmark Reproduction and Evaluation Protocols

RLinf supports standardized evaluation protocols for major embodied benchmarks such as LIBERO, ManiSkill, RoboTwin, RoboDojo, and Real-World setups [evaluations/run_eval.sh:38-59](), [docs/source-en/rst_source/examples/embodied/robodojo.rst:4-8]().

### LIBERO Evaluation Protocol
LIBERO evaluation runs one trajectory per `(task_id, trial_id)` pair in the suite and reports `eval/success_once` (fraction of trajectories with at least one success) [docs/source-en/rst_source/evaluations/reference/configuration.rst:49-74](). The protocol uses a fixed set of initial states per task [docs/source-en/rst_source/evaluations/reference/configuration.rst:69-74]().
*   **Task Identification**: Each eval trajectory is uniquely identified by task suite definitions [evaluations/libero/libero_spatial_eval_pi05_RTC.yaml:112-118]().
*   **Parallelism**: Evaluation can be configured for parallel environments via `env.eval.total_num_envs` and `env.eval.auto_reset` [docs/source-en/rst_source/evaluations/reference/configuration.rst:49-66]().
*   **Example Configurations**: Configurations are provided under `evaluations/libero/` and `examples/embodiment/config/` for models like OpenPI (`pi0_5`) with Real-Time Control (RTC) support [evaluations/libero/libero_spatial_eval_pi05_RTC.yaml:25-31]().

Sources: [evaluations/libero/libero_spatial_eval_pi05_RTC.yaml:25-173](), [docs/source-en/rst_source/evaluations/reference/configuration.rst:49-74]()

### RoboDojo Evaluation Protocol
RoboDojo provides Isaac Sim-based dual-arm benchmark evaluation (such as `put_bottles_into_dustbin`) using Gym-compatible environment wrappers [examples/embodiment/config/env/robodojo_put_bottles_into_dustbin.yaml:1-49]().
*   **State-Action Mapping**: Supports native or Aloha-compatible state-action orders for models like `pi0_5` [examples/embodiment/config/env/robodojo_put_bottles_into_dustbin.yaml:20-25]().
*   **Execution**: Evaluates visual observations (head and wrist cameras) and proprioceptive states against target instruction prompts [docs/source-en/rst_source/examples/embodied/robodojo.rst:78-90]().

Sources: [examples/embodiment/config/env/robodojo_put_bottles_into_dustbin.yaml:1-49](), [docs/source-en/rst_source/examples/embodied/robodojo.rst:78-90]()

### Real-World Robot Evaluation Protocol
Real-world deployments (such as Franka bin relocation) integrate physical robot nodes via `cluster.node_groups` and support RTC guidance configuration [evaluations/realworld/realworld_pnp_eval_pi05_sft_RTC.yaml:17-53]().
*   **Video Recording**: Automatically captures rollout evaluation videos when `env.eval.video_cfg.save_video` is enabled [evaluations/realworld/realworld_pnp_eval_pi05_sft_RTC.yaml:148-150]().

Sources: [evaluations/realworld/realworld_pnp_eval_pi05_sft_RTC.yaml:17-163]()

---

## 4. Evaluation Scripts and Orchestration

Evaluation runs are initiated via shell driver scripts and orchestrated through evaluation runners [evaluations/run_eval.sh:1-82](), [evaluations/eval_embodied_agent.py:32-126]().

*   **Shell Entrypoint (`run_eval.sh`)**: Automatically infers benchmarks from configuration names (e.g., `libero`, `robotwin`, `behavior`, `robodojo`, `realworld`), sets up rendering backends like EGL (`MUJOCO_GL=egl`), and invokes `eval_embodied_agent.py` with Hydra override arguments [evaluations/run_eval.sh:13-82]().
*   **Driver Script (`eval_embodied_agent.py`)**: Spawns Ray clusters (`Cluster`), instantiates hybrid component placement, initializes rollout backends, and configures evaluation runners [evaluations/eval_embodied_agent.py:42-122]().

#### Natural Language Space to Code Entity Space Mapping (Execution & Orchestration)
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        EvalScript["Evaluation Script"]
        AgentDriver["Agent Driver"]
        EvalRunner["Embodied Evaluation Runner"]
        SimEnvSetup["Simulator Environment Setup"]
    end

    subgraph "Code_Entity_Space"
        RunEvalSh["run_eval.sh<br/>(evaluations/run_eval.sh:61)"]
        EvalEmbodiedAgent["eval_embodied_agent.py<br/>(evaluations/eval_embodied_agent.py:32)"]
        EmbodiedEvalRunner["EmbodiedEvalRunner<br/>(evaluations/eval_embodied_agent.py:48)"]
        SetupSimEnv["setup_sim_env<br/>(evaluations/run_eval.sh:13)"]
    end

    EvalScript -- "Executes" --> RunEvalSh
    AgentDriver -- "Runs" --> EvalEmbodiedAgent
    EvalRunner -- "Coordinates" --> EmbodiedEvalRunner
    SimEnvSetup -- "Configures" --> SetupSimEnv
```

Sources: [evaluations/run_eval.sh:13-82](), [evaluations/eval_embodied_agent.py:32-88]()

---

## 5. Standalone Toolkits and Utilities

### Supported Environment Types and Dataset Toolkits
RLinf defines a comprehensive enumeration of supported environment types via `SupportedEnvType` in `rlinf/envs/__init__.py`, covering simulator backends (ManiSkill, LIBERO, RoboTwin, RoboDojo, IsaacLab, MetaWorld, Behavior, Calvin, RoboCasa, Genesis, EmbodiChain, RoboVerse, GenieSim, D4RL, Polaris) as well as real-world and world-model integrations [rlinf/envs/__init__.py:25-49]().

#### Natural Language Space to Code Entity Space Mapping (Environment Dispatch)
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        EnvTypeSelection["Environment Type Selection"]
        GetEnvClass["Get Environment Class"]
        DatasetToolkits["Dataset and LeRobot Toolkits"]
    end

    subgraph "Code_Entity_Space"
        SupportedEnvEnum["SupportedEnvType<br/>(rlinf/envs/__init__.py:25)"]
        GetEnvClsFunc["get_env_cls<br/>(rlinf/envs/__init__.py:79)"]
        SimEnvImports["Env Classes<br/>(LiberoEnv, RoboDojoEnv, RealWorldEnv)"]
    end

    EnvTypeSelection -- "Resolves to" --> SupportedEnvEnum
    GetEnvClass -- "Invokes" --> GetEnvClsFunc
    GetEnvClsFunc -- "Instantiates" --> SimEnvImports
```

Sources: [rlinf/envs/__init__.py:25-195]()

---

# Page: Troubleshooting and FAQ

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/_static/versions.json](docs/source-en/_static/versions.json)
- [docs/source-en/rst_source/resources/blog/index.rst](docs/source-en/rst_source/resources/blog/index.rst)
- [docs/source-en/rst_source/resources/blog/musa_wovr.rst](docs/source-en/rst_source/resources/blog/musa_wovr.rst)
- [docs/source-en/rst_source/resources/blog/worldloop_topreward.rst](docs/source-en/rst_source/resources/blog/worldloop_topreward.rst)
- [docs/source-en/rst_source/resources/faq.rst](docs/source-en/rst_source/resources/faq.rst)
- [docs/source-en/rst_source/resources/publications/index.rst](docs/source-en/rst_source/resources/publications/index.rst)
- [docs/source-en/rst_source/resources/publications/pi_rl.rst](docs/source-en/rst_source/resources/publications/pi_rl.rst)
- [docs/source-en/rst_source/resources/publications/rlinf_co.rst](docs/source-en/rst_source/resources/publications/rlinf_co.rst)
- [docs/source-en/rst_source/resources/publications/rlinf_user.rst](docs/source-en/rst_source/resources/publications/rlinf_user.rst)
- [docs/source-en/rst_source/resources/publications/rlinf_vla.rst](docs/source-en/rst_source/resources/publications/rlinf_vla.rst)
- [docs/source-en/rst_source/resources/publications/wovr.rst](docs/source-en/rst_source/resources/publications/wovr.rst)
- [docs/source-en/rst_source/resources/release_v0.3.rst](docs/source-en/rst_source/resources/release_v0.3.rst)
- [docs/source-en/rst_source/start/vla.rst](docs/source-en/rst_source/start/vla.rst)
- [docs/source-zh/_static/versions.json](docs/source-zh/_static/versions.json)
- [docs/source-zh/rst_source/resources/blog/index.rst](docs/source-zh/rst_source/resources/blog/index.rst)
- [docs/source-zh/rst_source/resources/blog/musa_wovr.rst](docs/source-zh/rst_source/resources/blog/musa_wovr.rst)
- [docs/source-zh/rst_source/resources/blog/worldloop_topreward.rst](docs/source-zh/rst_source/resources/blog/worldloop_topreward.rst)
- [docs/source-zh/rst_source/resources/faq.rst](docs/source-zh/rst_source/resources/faq.rst)
- [rlinf/scheduler/collective/multi_channel_pg.py](rlinf/scheduler/collective/multi_channel_pg.py)
- [tests/unit_tests/test_comm.py](tests/unit_tests/test_comm.py)

</details>



This page provides systematic guidance for resolving common issues encountered when installing, configuring, and running RLinf. It covers installation diagnostics, breakpoint debugging workflows, GPU and EGL rendering errors, distributed networking and CUDA failures, performance optimization strategies, and frequently asked questions. 

As a parent page, it introduces core troubleshooting domains and links to dedicated child pages for release governance and documentation contribution workflows.

```mermaid
graph TB
    subgraph Natural_Language_Space
        UserInquiry["User Troubleshooting / FAQ Inquiry"] --> IssueCategory["Issue Categorization"]
    end

    subgraph Code_Entity_Space
        IssueCategory --> DebuggingTools["Debugging & Breakpoints<br/>rlinf/scheduler/cluster.py"]
        IssueCategory --> HardwareRender["Rendering & Hardware Shim<br/>rlinf/scheduler/hardware/accelerators/nvidia_gpu.py<br/>rlinf/utils/robosuite_compat.py"]
        IssueCategory --> CommBackends["Distributed Communication<br/>rlinf/scheduler/collective/multi_channel_pg.py"]
        IssueCategory --> ReleaseDocs["Release History & Publications<br/>docs/source-en/_static/versions.json"]
    end

    DebuggingTools -.-> cluster_py["rlinf/scheduler/cluster.py:1-100"]
    HardwareRender -.-> nvidia_gpu_py["rlinf/scheduler/hardware/accelerators/nvidia_gpu.py:46-131"]
    CommBackends -.-> multi_channel_pg_py["rlinf/scheduler/collective/multi_channel_pg.py:56-165"]
    ReleaseDocs -.-> versions_json["docs/source-en/_static/versions.json:1-27"]
```
Sources: [rlinf/scheduler/cluster.py:1-100](), [rlinf/scheduler/hardware/accelerators/nvidia_gpu.py:46-131](), [rlinf/scheduler/collective/multi_channel_pg.py:56-165](), [docs/source-en/_static/versions.json:1-27]()

---

## 1. Breakpoint Debugging

RLinf supports debugging distributed Ray actors and tasks using two primary modes depending on development environment capabilities [docs/source-en/rst_source/resources/faq.rst:6-13]().

### 1.1 Ray Distributed Debugger (Recommended)
When developing in VSCode or Cursor, interactive debugging can be attached directly to distributed Ray workers [docs/source-en/rst_source/resources/faq.rst:9-13]().
1.  **Preparation**: Install `debugpy` in the active environment via `uv pip install debugpy` [docs/source-en/rst_source/resources/faq.rst:18-18]().
2.  **Extension Registration**: Install the "Ray Distributed Debugger" extension and register the active cluster endpoint (default `127.0.0.1:8265`) [docs/source-en/rst_source/resources/faq.rst:22-26]().
3.  **Breakpoints**: Insert standard `breakpoint()` calls in target execution paths (e.g., inside observation transforms or rollouts) [docs/source-en/rst_source/resources/faq.rst:30-38]().
4.  **Attachment**: When execution pauses, inspect the Ray extension sidebar under "Paused Tasks" and click attach to start an interactive debugging session [docs/source-en/rst_source/resources/faq.rst:50-54]().

### 1.2 Ray Legacy Debugger (Fallback)
If extension-based debugging is unavailable, use CLI-based legacy debugging [docs/source-en/rst_source/resources/faq.rst:62-65]().
1.  Launch scripts with the environment variable `RAY_DEBUG=legacy` [docs/source-en/rst_source/resources/faq.rst:81-85]().
2.  When the program halts with the prompt `use 'ray debug' to connect ...`, open a separate terminal and execute `ray debug` [docs/source-en/rst_source/resources/faq.rst:87-92]().

Sources: [docs/source-en/rst_source/resources/faq.rst:6-93]()

---

## 2. Rendering and GPU Issues

### 2.1 EGL Device Mapping and Namespace Disparity
RLinf assigns each environment worker a dedicated rendering device by querying the driver for the EGL index corresponding to the allocated CUDA ordinal [docs/source-en/rst_source/resources/faq.rst:98-103](). 

CUDA device IDs and EGL device indices belong to separate namespaces. In containerized environments possessing a subset of node GPUs, CUDA device `0` is frequently not EGL device `0` [rlinf/scheduler/hardware/accelerators/nvidia_gpu.py:48-53](). 

*   **Implementation**: `_query_egl_index_by_cuda_ordinal()` in `rlinf/scheduler/hardware/accelerators/nvidia_gpu.py` uses `ctypes` to invoke `eglQueryDevicesEXT` and query `_EGL_CUDA_DEVICE_NV` (`0x323A`), mapping CUDA ordinals to EGL enumeration indices [rlinf/scheduler/hardware/accelerators/nvidia_gpu.py:72-131]().
*   **Robosuite Compatibility Shim**: `robosuite` performs an import-time check assuming CUDA and EGL identifiers match [rlinf/utils/robosuite_compat.py:15-32](). RLinf uses `install_robosuite_egl_device_shim()` via `rlinf/utils/robosuite_compat.py` to temporarily intercept module loading (`_RobosuiteBindingsFinder`) and hide `MUJOCO_EGL_DEVICE_ID` during imports of `robosuite.utils.binding_utils` [rlinf/utils/robosuite_compat.py:56-109]().

### 2.2 Common Rendering Errors
*   **MUJOCO_EGL_DEVICE_ID Range Error**: Caused by missing host NVIDIA graphics capabilities or missing EGL vendor JSON files [docs/source-en/rst_source/resources/faq.rst:113-118]().
    *   *Fix*: Ensure `/usr/lib/x86_64-linux-gnu/libEGL_nvidia.so.0` and `/usr/share/glvnd/egl_vendor.d/10_nvidia.json` exist, and export `NVIDIA_DRIVER_CAPABILITIES="all"` [docs/source-en/rst_source/resources/faq.rst:120-138]().
*   **Vulkan Incompatible Driver**: Common in ManiSkill simulators [docs/source-en/rst_source/resources/faq.rst:145-148]().
    *   *Fix*: Validate driver versions via `nvidia-smi` (Ampere GPUs recommend driver 535; Hopper GPUs recommend driver 570) [docs/source-en/rst_source/resources/faq.rst:149-159]().

Sources: [rlinf/scheduler/hardware/accelerators/nvidia_gpu.py:46-167](), [rlinf/utils/robosuite_compat.py:1-109](), [docs/source-en/rst_source/resources/faq.rst:95-159](), [rlinf/scheduler/hardware/accelerators/accelerator.py:127-187]()

---

## 3. Training Backend, Distributed, and CUDA Issues

### 3.1 Accelerator and Collective Communication Timeouts
When training via distributed backends, `MultiChannelProcessGroup` manages multi-channel communications across `AcceleratorManager` bindings [rlinf/scheduler/collective/multi_channel_pg.py:56-115](), [rlinf/scheduler/hardware/accelerators/accelerator.py:127-187]().
*   **Watchdog Timeouts**: Default PyTorch process groups install backend watchdogs. RLinf integrates timeout configurations via `Cluster.get_collective_timeout()` to prevent premature collective watchdog termination [rlinf/scheduler/collective/multi_channel_pg.py:156-165]().
*   **Hardware Abstraction**: Cross-backend accelerator support (`NvidiaGPUManager`, `AMDGPUManager`, `IntelGPUManager`, `MUSAGPUManager`) ensures device capability detection and environment variable injection (`CUDA_VISIBLE_DEVICES`, `HIP_VISIBLE_DEVICES`, `ONEAPI_DEVICE_SELECTOR`, `MTHREADS_VISIBLE_DEVICES`) [rlinf/scheduler/hardware/accelerators/amd_gpu.py:128-166](), [rlinf/scheduler/hardware/accelerators/intel_gpu.py:36-72](), [rlinf/scheduler/hardware/accelerators/musa_gpu.py:1-100]().

### 3.2 CUDA and Networking Errors
*   **NCCL "cuda invalid argument"**: 
    *   *Task Migration*: If occurring during peer-to-peer weight transfers or state migration, restart the Ray cluster via `ray stop` [docs/source-en/rst_source/resources/faq.rst:183-187]().
    *   *SGLang Weight Loading*: Usually caused by placement mismatches where training and generation backends collide on identical GPU ordinals [docs/source-en/rst_source/resources/faq.rst:189-196]().
*   **SGLang Memory Errors (`CUresult error result=2`)**: Triggered in `torch_memory_saver.cpp` during cache restoration under low VRAM conditions [docs/source-en/rst_source/resources/faq.rst:198-204]().
    *   *Fix*: Lower `gpu_memory_utilization` or ensure prior inference weights are fully unloaded [docs/source-en/rst_source/resources/faq.rst:206-210]().
*   **Gloo / Distributed Timeouts**: Caused by upstream SGLang or worker crashes leaving collective groups hanging [docs/source-en/rst_source/resources/faq.rst:211-225]().

Sources: [rlinf/scheduler/collective/multi_channel_pg.py:56-165](), [rlinf/scheduler/hardware/accelerators/accelerator.py:127-187](), [rlinf/scheduler/hardware/accelerators/amd_gpu.py:128-166](), [rlinf/scheduler/hardware/accelerators/intel_gpu.py:36-72](), [rlinf/scheduler/hardware/accelerators/musa_gpu.py:1-100](), [docs/source-en/rst_source/resources/faq.rst:160-238]()

---

## 4. Performance Optimization Tips and FAQ

| Symptom / Error | Root Cause | Resolution / Tip |
| :--- | :--- | :--- |
| **Gloo Timeout / Unbound Buffer** | Upstream SGLang OOM or worker crash left peer hanging [docs/source-en/rst_source/resources/faq.rst:211-219]() | Resolve underlying SGLang memory error and restart Ray cluster [docs/source-en/rst_source/resources/faq.rst:220-225]() |
| **Extremely Slow Rollouts** | Simulator fallback to CPU rendering (`osmesa`) [docs/source-en/rst_source/resources/faq.rst:137-143]() | Ensure `MUJOCO_GL="egl"` and correct EGL driver libraries are installed [docs/source-en/rst_source/resources/faq.rst:114-138]() |
| **FSDP Watchdog Termination** | Collective operations exceeding default PyTorch timeout [tests/unit_tests/test_comm.py:1-3958]() | Configure timeout thresholds via `Cluster.get_collective_timeout()` in initialization [rlinf/scheduler/collective/multi_channel_pg.py:156-165]() |
| **Environment Unregistered** | Unknown string passed to supported env registry [rlinf/envs/__init__.py:25-47]() | Verify environment name and check initialization requirements in `get_env_cls` [rlinf/envs/__init__.py:65-182]() |
| **MUSA: MCCL Broadcast Hangs** | Communication compatibility issues on MUSA [docs/source-en/rst_source/resources/blog/musa_wovr.rst:92-93]() | Use CPU memory for weight synchronization (`transport_device: cpu`) [docs/source-en/rst_source/resources/blog/musa_wovr.rst:109-111]() |
| **MUSA: OpenVLA-OFT Attention Mismatch** | Causal attention used instead of bidirectional attention in Transformers 4.40.1 without OFT patches [docs/source-en/rst_source/resources/blog/musa_wovr.rst:140-144]() | Ensure `is_causal=False` and pure padding mask are applied to align attention behavior [docs/source-en/rst_source/resources/blog/musa_wovr.rst:140-144]() |
| **SGLang Evaluation Throughput** | Serial execution of CPU simulation and GPU inference [docs/source-en/rst_source/resources/blog/cosmos3_sft_and_sglang_evaluate.rst:129-134]() | Utilize RLinf's pipelined execution for parallel CPU simulation and GPU inference [docs/source-en/rst_source/resources/blog/cosmos3_sft_and_sglang_evaluate.rst:135-162]() |

Sources: [rlinf/envs/__init__.py:25-182](), [tests/unit_tests/test_comm.py:1-3958](), [rlinf/scheduler/collective/multi_channel_pg.py:156-165](), [docs/source-en/rst_source/resources/faq.rst:1-278](), [docs/source-en/rst_source/resources/blog/musa_wovr.rst:92-144](), [docs/source-en/rst_source/resources/blog/cosmos3_sft_and_sglang_evaluate.rst:129-162]()

---

## 5. Support Requests and Issue Reporting

When reporting issues or submitting support requests, ensure technical context is provided via GitHub issue templates [.github/ISSUE_TEMPLATE/troubleshooting.yml:1-13]().

```mermaid
graph LR
    subgraph Natural_Language_Space
        SupportRequest["Support Request & Bug Report"] --> TemplateValidation["Issue Template Validation"]
    end

    subgraph Code_Entity_Space
        TemplateValidation --> IssueYaml[".github/ISSUE_TEMPLATE/troubleshooting.yml"]
        TemplateValidation --> UnitTestCheck["tests/unit_tests/test_comm.py"]
        TemplateValidation --> FaqDocs["docs/source-en/rst_source/resources/faq.rst"]
    end

    IssueYaml -.-> troubleshooting_yml[".github/ISSUE_TEMPLATE/troubleshooting.yml:1-80"]
    UnitTestCheck -.-> test_comm_py["tests/unit_tests/test_comm.py:1-50"]
    FaqDocs -.-> faq_rst["docs/source-en/rst_source/resources/faq.rst:1-100"]
```
Sources: [.github/ISSUE_TEMPLATE/troubleshooting.yml:1-80](), [tests/unit_tests/test_comm.py:1-50](), [docs/source-en/rst_source/resources/faq.rst:1-100]()

**Required Support Checklist**:
1.  **Configuration YAML**: Provide the exact configuration file or overrides used [.github/ISSUE_TEMPLATE/troubleshooting.yml:16-25]().
2.  **Log File**: Attach full log output from `logs/` or experiment output directories [.github/ISSUE_TEMPLATE/troubleshooting.yml:30-41]().
3.  **Environment Details**: Output of `python -V`, `uv pip list`, and `nvidia-smi` [.github/ISSUE_TEMPLATE/troubleshooting.yml:46-62]().

Sources: [.github/ISSUE_TEMPLATE/troubleshooting.yml:1-80]()

---

## 6. Child Pages Overview

For detailed release histories, publication bibliographies, and documentation contribution procedures, refer to the child pages:

- **[Release Notes and Publications](#11.1)** — Detailed release history across v0.1 to v0.4, peer-reviewed publications (`STEAM`, `RLinf-USER`, `RLinf-VLA`, `WoVR`, `WideSeek-R1`), blog posts, and maintainer policies.
- **[Documentation Contribution Workflow](#11.2)** — Guidelines for maintaining the bilingual documentation tree, style guides, agent skills for PR reviews, and versioning configurations (`versions.json`).

---

# Page: Release Notes and Publications

# Release Notes and Publications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source-en/rst_source/resources/blog/index.rst](docs/source-en/rst_source/resources/blog/index.rst)
- [docs/source-en/rst_source/resources/blog/musa_wovr.rst](docs/source-en/rst_source/resources/blog/musa_wovr.rst)
- [docs/source-en/rst_source/resources/blog/worldloop_topreward.rst](docs/source-en/rst_source/resources/blog/worldloop_topreward.rst)
- [docs/source-en/rst_source/resources/index.rst](docs/source-en/rst_source/resources/index.rst)
- [docs/source-en/rst_source/resources/maintainer_policy.rst](docs/source-en/rst_source/resources/maintainer_policy.rst)
- [docs/source-en/rst_source/resources/publications/index.rst](docs/source-en/rst_source/resources/publications/index.rst)
- [docs/source-en/rst_source/resources/publications/pi_rl.rst](docs/source-en/rst_source/resources/publications/pi_rl.rst)
- [docs/source-en/rst_source/resources/publications/rlinf_co.rst](docs/source-en/rst_source/resources/publications/rlinf_co.rst)
- [docs/source-en/rst_source/resources/publications/rlinf_user.rst](docs/source-en/rst_source/resources/publications/rlinf_user.rst)
- [docs/source-en/rst_source/resources/publications/rlinf_vla.rst](docs/source-en/rst_source/resources/publications/rlinf_vla.rst)
- [docs/source-en/rst_source/resources/publications/wovr.rst](docs/source-en/rst_source/resources/publications/wovr.rst)
- [docs/source-en/rst_source/resources/release_v0.3.rst](docs/source-en/rst_source/resources/release_v0.3.rst)
- [docs/source-en/rst_source/resources/release_v0.4.rst](docs/source-en/rst_source/resources/release_v0.4.rst)
- [docs/source-en/rst_source/start/vla.rst](docs/source-en/rst_source/start/vla.rst)
- [docs/source-zh/rst_source/resources/blog/index.rst](docs/source-zh/rst_source/resources/blog/index.rst)
- [docs/source-zh/rst_source/resources/blog/musa_wovr.rst](docs/source-zh/rst_source/resources/blog/musa_wovr.rst)
- [docs/source-zh/rst_source/resources/blog/worldloop_topreward.rst](docs/source-zh/rst_source/resources/blog/worldloop_topreward.rst)
- [docs/source-zh/rst_source/resources/index.rst](docs/source-zh/rst_source/resources/index.rst)
- [docs/source-zh/rst_source/resources/maintainer_policy.rst](docs/source-zh/rst_source/resources/maintainer_policy.rst)
- [docs/source-zh/rst_source/resources/release_v0.4.rst](docs/source-zh/rst_source/resources/release_v0.4.rst)

</details>



## Purpose and Scope
This section provides a comprehensive historical record of RLinf's evolution from v0.1 to v0.4, details key academic publications, technical reports, and engineering blog posts, and outlines the project's maintainer governance policy. It serves as a reference for tracking feature milestones, understanding the literature and benchmarks underpinning the framework, and participating in RLinf's open-source community through structured contributor pathways.

---

## 1. Release History (v0.1–v0.4)

RLinf's development spans four major milestone releases, progressing from foundational distributed scheduling and simulation-based training to agile physical-world robotics and heterogeneous accelerator scaling [docs/source-en/rst_source/resources/index.rst:28-44](), [docs/source-en/rst_source/resources/release_v0.4.rst:7-15]():

- **v0.1 & v0.2**: Establishment of the core distributed infrastructure, Ray-based worker lifecycle management, synchronous/asynchronous execution runners, and initial integration with simulation environments (LIBERO, ManiSkill).
- **v0.3**: Expansion of simulation-to-real pipelines, advanced weight synchronization strategies, multi-channel communication primitives, and scaling benchmarks across large model backends (FSDP/Megatron).
- **v0.4**: Introduction of the modular real-robot system (`rlinf.robotics`), SOTA embodied post-training algorithms (RLT, STEAM, OPD, RTC), PyTorch-native OpenPI ($\pi_0 / \pi_{0.5}$) re-implementation, and hardware support for eight heterogeneous accelerator backends (Kunlunxin, Biren, MetaX, Intel XPU, Ascend CANN, and MUSA) [docs/source-en/rst_source/resources/release_v0.4.rst:11-14]().

### Diagram: Release Evolution and Component Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        V1["v0.1-v0.2 Core Infra"]
        V3["v0.3 Sim-to-Real"]
        V4["v0.4 Physical Scale"]
    end

    subgraph "CodeEntitySpace"
        Core["rlinf/core/scheduler.py & worker.py"]
        Robotics["rlinf/robotics/ (Modular Drivers)"]
        Models["rlinf/models/ (OpenPI & Cosmos3)"]
        Backends["rlinf/backends/ (FSDP / Megatron / MUSA)"]
    end

    V1 --> Core
    V3 --> Backends
    V4 --> Robotics
    V4 --> Models
```
*Sources: [docs/source-en/rst_source/resources/index.rst:28-44](), [docs/source-en/rst_source/resources/release_v0.4.rst:11-14]()*

---

## 2. Publications, Technical Reports, and Blog Posts

RLinf is backed by rigorous peer-reviewed research and practical engineering reports documenting performance optimizations, model integrations, and hardware adaptations [docs/source-en/rst_source/resources/index.rst:22-26](), [docs/source-en/rst_source/resources/blog/index.rst:4-44]():

### Key Academic Publications
- **WoVR (World Models as Reliable Simulators)**: Explores action-conditioned world models (Wan) combined with RL to train VLA policies without continuous physical simulator interaction [docs/source-en/rst_source/resources/blog/musa_wovr.rst:31-34](), [docs/source-en/rst_source/resources/blog/worldloop_topreward.rst:6-7]().
- **Pi-RL & VLA Post-Training**: Documents large-scale reinforcement learning and distillation techniques for Vision-Language-Action models.
- **FUSCO**: High-performance distributed data shuffling via transformation-communication fusion accepted at NSDI 2027 [docs/source-en/rst_source/resources/release_v0.4.rst:112]().

### Engineering Blog Posts
- **Comparison with VeRL**: Benchmarks configuration setups and throughput between RLinf and VeRL [docs/source-en/rst_source/resources/blog/index.rst:9-13]().
- **Online RL for Code Completion**: Integrates code execution feedback into online policy gradient loops [docs/source-en/rst_source/resources/blog/index.rst:15-19]().
- **BEHAVIOR System Optimization**: Accelerates household manipulation environments [docs/source-en/rst_source/resources/blog/index.rst:21-25]().
- **Cosmos3 with SGLang**: Fine-tunes NVIDIA Cosmos3 and evaluates via parallel inference backends [docs/source-en/rst_source/resources/blog/index.rst:27-31]().
- **WorldLoop & TOPReward**: Integrates training-free VLM reward models (Qwen3-VL token probabilities) for world-model reinforcement learning [docs/source-en/rst_source/resources/blog/index.rst:33-37](), [docs/source-en/rst_source/resources/blog/worldloop_topreward.rst:8-10]().
- **MUSA Adaptation on Moore Threads S5000**: Details device discovery, MCCL/Gloo multi-backend initialization, CPU-buffered weight synchronization, and tensor optimizations [docs/source-en/rst_source/resources/blog/musa_wovr.rst:4-15]().

### Table: Featured Blog Reports and Architectural Focus
| Title / Report | Primary Focus | Key Performance Metric / Outcome |
| :--- | :--- | :--- |
| **Comparison with VeRL** | End-to-end training throughput & memory efficiency | Parity and scaling advantages on multi-node setups |
| **Cosmos3 with SGLang** | VLM world-action model evaluation | 3.33× evaluation throughput increase via pipeline parallelism [docs/source-en/rst_source/resources/release_v0.4.rst:57]() |
| **WorldLoop (TOPReward)** | Training-free VLM reward integration | Success rate improvement on LIBERO-Spatial from 0.448 to 0.560 [docs/source-en/rst_source/resources/blog/worldloop_topreward.rst:10]() |
| **MUSA S5000 WoVR** | Moore Threads S5000 accelerator port | 0.976 trajectory correlation with A100; 15.3% reduction in step time [docs/source-en/rst_source/resources/blog/musa_wovr.rst:6-15]() |

*Sources: [docs/source-en/rst_source/resources/index.rst:22-26](), [docs/source-en/rst_source/resources/blog/index.rst:4-44](), [docs/source-en/rst_source/resources/blog/musa_wovr.rst:4-15](), [docs/source-en/rst_source/resources/blog/worldloop_topreward.rst:6-10]()*

---

## 3. Governance and Maintainer Policy

RLinf enforces a transparent, merit-based contributor policy designed to support external participation from industry, academia, and independent developers while safeguarding maintenance quality [docs/source-en/rst_source/resources/maintainer_policy.rst:3-8]().

### Contributor Growth Stages
Contributors progress through a defined path based on sustained, high-quality contributions, verified technical judgment, and peer review [docs/source-en/rst_source/resources/maintainer_policy.rst:18-28]():

1. **Contributor**: Submits at least one accepted contribution (code, tested documentation, bug reproduction report, or review) [docs/source-en/rst_source/resources/maintainer_policy.rst:79-82]().
2. **Recognized Contributor**: Participates for $\ge 8$ weeks with $\ge 3$ substantive outcomes [docs/source-en/rst_source/resources/maintainer_policy.rst:84]().
3. **Reviewer (Specified Domain)**: Completes $\ge 3$ months, $\ge 5$ substantive outcomes, and $\ge 8$ rigorous peer reviews [docs/source-en/rst_source/resources/maintainer_policy.rst:88]().
4. **Area Owner Candidate**: Enters a 60–90 day supervised maintenance observation period (`Supervised Maintenance Observation`) under an assigned mentor [docs/source-en/rst_source/resources/maintainer_policy.rst:92](), [docs/source-en/rst_source/resources/maintainer_policy.rst:107]().
5. **Area Owner**: Granted routine technical approval authority within an approved ownership scope defined in `.github/CODEOWNERS` [docs/source-en/rst_source/resources/maintainer_policy.rst:35](), [docs/source-en/rst_source/resources/maintainer_policy.rst:39](), [docs/source-en/rst_source/resources/maintainer_policy.rst:95-98]().

### Core Principles
- **Membership belongs to individuals**: Institutional affiliations cannot purchase, transfer, or inherit maintainer privileges [docs/source-en/rst_source/resources/maintainer_policy.rst:83-85]().
- **Evidence over volume**: Evaluation relies on code correctness, user value, and maintainability rather than commit counts or star prestige [docs/source-en/rst_source/resources/maintainer_policy.rst:56-57]().
- **Supervised assessment**: Candidates must prove review judgment, reproducibility, post-merge follow-up, and release-recovery decision-making [docs/source-en/rst_source/resources/maintainer_policy.rst:109-119]().

### Diagram: Governance Progression and Code Ownership Workflow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        C["Contributor"] --> RC["Recognized Contributor"]
        RC --> REV["Reviewer"]
        REV --> AOC["Area Owner Candidate"]
        AOC --> AO["Area Owner"]
    end

    subgraph "CodeEntitySpace"
        PR["GitHub PR Workflow (.github/workflows/ci-tests.yml)"]
        CO[".github/CODEOWNERS"]
        Label["run-ci Label & Review Assignment"]
    end

    AO --> CO
    REV --> PR
    AOC --> Label
```
*Sources: [docs/source-en/rst_source/resources/maintainer_policy.rst:35-42](), [docs/source-en/rst_source/resources/maintainer_policy.rst:79-98]*

---

# Page: Documentation Contribution Workflow

# Documentation Contribution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/review-pr/SKILL.md](.agents/skills/review-pr/SKILL.md)
- [.agents/skills/review-pr/lint_review.py](.agents/skills/review-pr/lint_review.py)
- [.agents/skills/review-pr/patterns.md](.agents/skills/review-pr/patterns.md)
- [.agents/skills/review-pr/reference.md](.agents/skills/review-pr/reference.md)
- [AGENTS.md](AGENTS.md)
- [docs/STYLE_GUIDE.md](docs/STYLE_GUIDE.md)
- [docs/source-en/_static/versions.json](docs/source-en/_static/versions.json)
- [docs/source-zh/_static/versions.json](docs/source-zh/_static/versions.json)

</details>



### Purpose and Scope

This page outlines the documentation contribution workflow for RLinf, covering the bilingual documentation tree structure (`docs/source-en/` and `docs/source-zh/`), the standing requirements defined in the documentation style guide (`docs/STYLE_GUIDE.md`), automated validation workflows via agent skills and review scripts (`.agents/skills/`), and ReadTheDocs version management (`versions.json`).

Sources: `docs/STYLE_GUIDE.md:1-12`, `docs/source-en/_static/versions.json:1-27`

---

## 1. Bilingual Documentation Tree and Structure

RLinf maintains a strict bilingual documentation structure using Sphinx, mirroring English sources (`docs/source-en/`) and Chinese sources (`docs/source-zh/`). Pages are classified into specific task categories—indices, recipes, concepts or guides, references, and extending pages—following progressive disclosure principles.

```mermaid
graph TD
    subgraph "Documentation Source Tree"
        A["docs/source-en/"] --> B["start/"]
        A --> C["concepts/"]
        A --> D["guides/"]
        A --> E["extending/"]
        A --> F["resources/faq.rst"]
        
        G["docs/source-zh/"] --> H["start/"]
        G --> I["concepts/"]
        G --> J["guides/"]
        G --> K["extending/"]
        G --> L["resources/faq.rst"]
    end
    subgraph "Build Engine"
        B & C & D & E & F --> M["sphinx-build (EN)"]
        H & I & J & K & L --> N["sphinx-build (ZH)"]
    end
    M --> O["docs/build/html-en"]
    N --> P["docs/build/html-zh"]

    style A fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style M fill:none,stroke:#000,stroke-width:1px
    style N fill:none,stroke:#000,stroke-width:1px
```

*Figure 1: Bilingual Sphinx Documentation Build Pipeline.*

Contributors must build and verify documentation outputs locally without generating Sphinx warnings using the build commands specified in `AGENTS.md`:

```bash
sphinx-build -b html docs/source-en docs/build/html-en
sphinx-build -b html docs/source-zh docs/build/html-zh
```

Sources: `AGENTS.md:46-52`, `docs/STYLE_GUIDE.md:1-12`

---

## 2. Documentation Style and Writing Rules

All documentation updates must conform to `docs/STYLE_GUIDE.md`. The guidelines enforce a task-first, scannable, and consistent voice modeled after modern infrastructure projects:

- **Voice and Tone:** Use second-person imperative ("Run the script", "Set `cluster.num_nodes`"). Never use marketing filler words or throat-clearing phrasing like *"This section provides a comprehensive guide..."* (`docs/STYLE_GUIDE.md:13-25`).
- **State Purpose First:** The opening sentence after a heading or leading figure must directly state what the page explains, enables, or lets the reader look up (`docs/STYLE_GUIDE.md:19-22`).
- **Write for First-Time Readers:** Explain features through observable behaviors, data flow, and settings rather than touring the internal repository structure (`docs/STYLE_GUIDE.md:42-47`).
- **Explain Before Names:** Introduce concepts in ordinary language, name the exact identifier (`BasePolicy`, `Cluster`, `WorkerGroup`), and show an example connecting the name back to the concept (`docs/STYLE_GUIDE.md:51-61`).

Sources: `docs/STYLE_GUIDE.md:13-100`

---

## 3. Agent Skills and Pull Request Review Workflow

Pull requests containing documentation or code changes are evaluated using specialized agent skills defined under `.agents/skills/review-pr/`. These skills perform comprehensive checks against the repository patterns and documentation style guide.

```mermaid
graph TD
    subgraph "Code Entity Space"
        SKILL["`.agents/skills/review-pr/SKILL.md`"]
        REF["`.agents/skills/review-pr/reference.md`"]
        LINT["`.agents/skills/review-pr/lint_review.py`"]
        PAT["`.agents/skills/review-pr/patterns.md`"]
    end
    
    subgraph "Execution Flow"
        SKILL -->|Reads checklist| REF
        SKILL -->|Measures against| PAT
        LINT -->|Validates JSON Payload & Comments| SKILL
    end

    style SKILL fill:none,stroke:#000,stroke-width:1px
    style REF fill:none,stroke:#000,stroke-width:1px
    style LINT fill:none,stroke:#000,stroke-width:1px
    style PAT fill:none,stroke:#000,stroke-width:1px
```

*Figure 2: PR Review and Documentation Validation Architecture.*

The review process checks documentation completeness, English/Chinese parity, README highlights, and style guide compliance (Question 8 in review payloads). The review script `lint_review.py` validates GitHub review payloads and checks Markdown formatting rules:

- `.agents/skills/review-pr/SKILL.md` defines the end-to-end PR review protocol, reproduction criteria, and review questions `[.agents/skills/review-pr/SKILL.md:1-80]()`.
- `.agents/skills/review-pr/reference.md` provides categorized audit checklists for correctness, design, reuse, tests, and docs `[.agents/skills/review-pr/reference.md:1-46]`.
- `.agents/skills/review-pr/lint_review.py` implements the subcommand parser (`template`, `lint`, `post`) ensuring comment structures and markdown line-wrapping constraints are met `[.agents/skills/review-pr/lint_review.py:31-86]()`.

Sources: `.agents/skills/review-pr/SKILL.md:1-80`, `.agents/skills/review-pr/reference.md:1-46`, `.agents/skills/review-pr/lint_review.py:31-86`

---

## 4. Version Management and `versions.json`

ReadTheDocs versioning is configured via static JSON files placed in the static assets directories of both documentation languages: `docs/source-en/_static/versions.json` and `docs/source-zh/_static/versions.json`. These files define the active documentation targets, linking current development (`latest`) and historical release versions (`v0.1` through `v0.4`).

```json
[
    {
        "name": "latest",
        "version": "latest",
        "url": "https://rlinf.readthedocs.io/en/latest/"
    },
    {
        "name": "v0.4",
        "version": "v0.4",
        "url": "https://rlinf.readthedocs.io/en/release-v0.4/"
    }
]
```

When publishing new releases, maintainers update `versions.json` in both `docs/source-en/_static/versions.json` and `docs/source-zh/_static/versions.json` to expose the corresponding ReadTheDocs release slugs.

Sources: `docs/source-en/_static/versions.json:1-27`, `docs/source-zh/_static/versions.json:1-27`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/source-en/rst_source/examples/embodied/gr00t.rst](docs/source-en/rst_source/examples/embodied/gr00t.rst)
- [docs/source-en/rst_source/resources/index.rst](docs/source-en/rst_source/resources/index.rst)
- [docs/source-en/rst_source/resources/maintainer_policy.rst](docs/source-en/rst_source/resources/maintainer_policy.rst)
- [docs/source-en/rst_source/resources/release_v0.4.rst](docs/source-en/rst_source/resources/release_v0.4.rst)
- [docs/source-zh/rst_source/examples/embodied/gr00t.rst](docs/source-zh/rst_source/examples/embodied/gr00t.rst)
- [docs/source-zh/rst_source/resources/index.rst](docs/source-zh/rst_source/resources/index.rst)
- [docs/source-zh/rst_source/resources/maintainer_policy.rst](docs/source-zh/rst_source/resources/maintainer_policy.rst)
- [docs/source-zh/rst_source/resources/release_v0.4.rst](docs/source-zh/rst_source/resources/release_v0.4.rst)
- [rlinf/models/embodiment/gr00t/gr00t_n1d7/__init__.py](rlinf/models/embodiment/gr00t/gr00t_n1d7/__init__.py)
- [rlinf/models/embodiment/gr00t/gr00t_n1d7/gr00t_action_model.py](rlinf/models/embodiment/gr00t/gr00t_n1d7/gr00t_action_model.py)
- [tests/unit_tests/test_models.py](tests/unit_tests/test_models.py)

</details>



## Purpose and Scope
This page defines codebase-specific terms, jargon, abbreviations, and domain concepts required by onboarding engineers working with RLinf. It covers core reinforcement learning algorithms, distributed training concepts, embodied AI terms, infrastructure abstractions, and system-specific names, complete with code pointers to relevant files, classes, and functions.

Sources: [README.md:21-26]()

## RL Algorithms
- **PPO (Proximal Policy Optimization)**: On-policy RL algorithm using a clipped surrogate objective. Supported across reasoning and embodied actors [rlinf/workers/actor/fsdp_actor_worker.py:96-128]().
- **GRPO (Group Relative Policy Optimization)**: Computes advantages relative to group sampled responses without a separate value function [README.md:46]().
- **SAC (Soft Actor-Critic)**: Off-policy actor-critic algorithm balancing reward maximization and policy entropy [rlinf/config.py:95-96]().
- **DAgger (Dataset Aggregation)**: Imitation learning method trained on states visited by the current agent queried against an expert [README.zh-CN.md:51]().
- **IQL (Implicit Q-Learning)**: Offline RL algorithm preventing out-of-distribution actions via expectile regression [README.zh-CN.md:51]().
- **NFT (Neural Flow Transformation)**: Used in flow-based policies and diffusion models [README.md:44]().
- **RLT (Reinforcement Learning for Token-level guidance)**: Supports online RL fine-tuning for VLA policies [README.zh-CN.md:55]().
- **RECAP**: RL with Experience and Corrections via Advantage-conditioned Policies [README.zh-CN.md:51]().
- **STEAM**: Offline advantage estimation and policy optimization method [README.zh-CN.md:60]().
- **OPD (Online Policy Distillation)**: Used for online policy distillation of VLA models [README.zh-CN.md:53]().

Sources: [README.md:44-46](), [README.zh-CN.md:51-60](), [rlinf/workers/actor/fsdp_actor_worker.py:96-128](), [rlinf/config.py:95-96]()

## Distributed Training Concepts
- **FSDP (Fully Sharded Data Parallel)**: Shards parameters, gradients, and optimizer states across data ranks, managed via `FSDPModelManager` [rlinf/workers/actor/fsdp_actor_worker.py:31]().
- **Megatron**: Large-scale model parallelism framework supporting multi-dimensional parallelism [rlinf/config.py:129-132]().
- **TP / PP / EP / CP / DP**: Tensor, Pipeline, Expert, Context, and Data Parallelism dimensions configuring distributed training topologies.

Sources: [rlinf/workers/actor/fsdp_actor_worker.py:31](), [rlinf/config.py:129-132]()

## Embodied AI Terminology
- **VLA (Vision-Language-Action)**: Multimodal models ingesting vision and text to output robotic control actions [README.md:47]().
- **Action Chunking**: Predicting multi-step sequences of future actions in a single forward pass [rlinf/workers/rollout/hf/huggingface_worker.py:114]().
- **LeRobot Format**: Standardized dataset format used for robotic data ingestion and serialization [README.zh-CN.md:54]().
- **Environment Workers**: `EnvWorker` instances managing simulation or physical robot loops [rlinf/workers/env/env_worker.py:46-60]().

Sources: [README.md:47](), [README.zh-CN.md:54](), [rlinf/workers/env/env_worker.py:46-60](), [rlinf/workers/rollout/hf/huggingface_worker.py:114]()

## Infrastructure Concepts
- **Worker**: Base class for remote processes and workers in the cluster [rlinf/scheduler/worker/worker.py:111-114]().
- **Cluster**: Singleton class managing node discovery, resources, and Ray actor lifecycles [rlinf/scheduler/cluster/cluster.py:118-121]().
- **MultiStepRolloutWorker**: Worker handling rollout generation across multiple steps [rlinf/workers/rollout/hf/huggingface_worker.py:48-52]().
- **EmbodiedRunner**: Runner coordinating training loops, worker interactions, checkpointing, and metrics [rlinf/runners/embodied_runner.py:57-73]().

Sources: [rlinf/scheduler/worker/worker.py:111-114](), [rlinf/scheduler/cluster/cluster.py:118-121](), [rlinf/workers/rollout/hf/huggingface_worker.py:48-52](), [rlinf/runners/embodied_runner.py:57-73]()

## System-Specific Terms
- **FUSCO**: System optimizing MoE All-to-All communication via transformation-communication fusion [README.zh-CN.md:58]().
- **RLinf-USER**: Unified real-world online policy learning system treating robots as first-class resources [README.zh-CN.md:57]().
- **AgentLightning**: Single-agent reinforcement learning workflow framework integration [docs/source-en/rst_source/examples/index.rst:68-72]().
- **CEL (Collective Experience Learning)**: A method where robot fleets improve a shared policy from their own deployment experience [README.md:42]().
- **DynaRL**: Dynamically reallocates compute, memory, and communication resources among heterogeneous RL components to improve end-to-end training throughput [README.zh-CN.md:56]().

Sources: [README.zh-CN.md:58](), [README.zh-CN.md:57](), [docs/source-en/rst_source/examples/index.rst:68-72](), [README.md:42](), [README.zh-CN.md:56]()

## Code-to-System Mapping

### 1. Worker Hierarchy and Communication
Mapping worker roles to execution classes and cluster infrastructure, bridging natural language concepts to explicit python code entities.

Title: "Worker and Cluster Mapping"
```mermaid
graph TD
    subgraph "Cluster_Space"
        CL["Cluster"]
        WG["WorkerGroup"]
    end

    subgraph "Worker_Entities"
        W["Worker"]
        FA["FSDPActor"]
        EW["EnvWorker"]
        MR["MultiStepRolloutWorker"]
    end

    CL -- "manages" --> WG
    WG -- "contains" --> W
    W -- "subclasses" --> FA
    W -- "subclasses" --> EW
    W -- "subclasses" --> MR
```
Sources: [rlinf/scheduler/worker/worker.py:111-114](), [rlinf/scheduler/cluster/cluster.py:118-121](), [rlinf/workers/actor/fsdp_actor_worker.py:96-100](), [rlinf/workers/env/env_worker.py:46-60](), [rlinf/workers/rollout/hf/huggingface_worker.py:48-52]()

### 2. Training Orchestration and Execution
Associating runners and workers to execution logic, connecting orchestration classes with distributed rollout and environment components.

Title: "Runner and Execution Flow"
```mermaid
graph LR
    subgraph "Orchestration_Space"
        ER["EmbodiedRunner"]
    end

    subgraph "Worker_Space"
        FA["FSDPActor"]
        MR["MultiStepRolloutWorker"]
        EW["EnvWorker"]
    end

    ER -- "coordinates" --> FA
    ER -- "coordinates" --> MR
    ER -- "coordinates" --> EW
    MR -- "generates_rollouts_for" --> EW
    FA -- "trains_on" --> MR
```
Sources: [rlinf/runners/embodied_runner.py:57-73](), [rlinf/workers/actor/fsdp_actor_worker.py:96-104](), [rlinf/workers/rollout/hf/huggingface_worker.py:48-52](), [rlinf/workers/env/env_worker.py:46-60]()

## Terminology Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Worker** | Base class for remote Ray processes | [rlinf/scheduler/worker/worker.py:111]() |
| **Cluster** | Singleton managing node resources and Ray lifecycle | [rlinf/scheduler/cluster/cluster.py:118]() |
| **FSDPActor** | Actor worker sharded via FSDP for policy training | [rlinf/workers/actor/fsdp_actor_worker.py:96]() |
| **EnvWorker** | Worker managing simulation or physical environments | [rlinf/workers/env/env_worker.py:46]() |
| **MultiStepRolloutWorker** | Worker generating rollout trajectories using policy models | [rlinf/workers/rollout/hf/huggingface_worker.py:48]() |
| **EmbodiedRunner** | Runner orchestrating embodied training loops and metrics | [rlinf/runners/embodied_runner.py:57]() |
| **SupportedModel** | Registry for supported model architectures | [rlinf/config.py:44]() |

Sources: [rlinf/scheduler/worker/worker.py:111](), [rlinf/scheduler/cluster/cluster.py:118](), [rlinf/workers/actor/fsdp_actor_worker.py:96](), [rlinf/workers/env/env_worker.py:46](), [rlinf/workers/rollout/hf/huggingface_worker.py:48](), [rlinf/runners/embodied_runner.py:57](), [rlinf/config.py:44]()