<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRLHF/OpenRLHF · page 2 Installation and Setup · fetched 2026-11-13 -->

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

