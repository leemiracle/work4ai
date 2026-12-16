<!-- source: DeepWiki mcp.deepwiki.com · repo aliyun/SimAI · page 1 SimAI Overview · fetched 2026-11-19 -->

# SimAI Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docs/images/simai_raw.png](docs/images/simai_raw.png)
- [docs/images/simai_topo.png](docs/images/simai_topo.png)
- [docs/images/simai_visual.png](docs/images/simai_visual.png)

</details>



## Purpose and Scope

This document provides a high-level introduction to SimAI, a full-stack simulator for large-scale AI training and inference workloads. It covers the system's purpose, major components, operation modes, and usage scenarios. For architectural details, see [System Architecture](#1.1). For specific component deep-dives, see [Key Components](#1.2). For terminology and concepts, see [Key Concepts and Terminology](#1.3).

Sources: [README.md:82-98]()

## What is SimAI

SimAI is the industry's first full-stack, high-precision simulator for AI large-scale **inference** and **training**. It provides detailed modeling and simulation of the entire LLM lifecycle, encompassing the framework layer, collective communication layer, and network layer. [README.md:84-86]().

The system enables researchers to:
- Analyze inference/training process details with cycle-accurate precision. [README.md:88-88]().
- Evaluate time consumption of AI tasks under specific hardware and software conditions. [README.md:89-89]().
- Evaluate end-to-end performance gains from algorithmic optimizations including:
    - Framework parameter settings (batch size, parallelism strategies). [README.md:91-91]().
    - Collective communication algorithms (Ring, Tree, NVLS). [README.md:92-92]().
    - NCCL environment variables. [README.md:93-93]().
    - Network protocols and congestion control (RDMA, DCQCN, HPCC). [README.md:94-95]().
    - Scale-up/out network topology modifications. [README.md:97-97]().

SimAI has been accepted by NSDI'25 Spring and is used for both academic research and industrial AI infrastructure optimization. [README.md:8-8]().

Sources: [README.md:84-98](), [README.md:8-8]()

## Component Architecture

SimAI consists of five major components that can be combined to achieve different functionalities.

```mermaid
graph TB
    subgraph "External Components (Git Submodules)"
        AICB["AICB<br/>(github.com/aliyun/aicb)"]
        SimCCL["SimCCL<br/>(github.com/aliyun/SimCCL)"]
        NS3["ns-3-alibabacloud<br/>(github.com/aliyun/ns-3-alibabacloud)"]
    end
    
    subgraph "Internal Components"
        AstraSim["astra-sim-alibabacloud<br/>(SimAI/astra-sim-alibabacloud)"]
        Vidur["vidur-alibabacloud<br/>(SimAI/vidur-alibabacloud)"]
    end
    
    subgraph "Input Artifacts"
        Workload["Workload Files<br/>(AICB Generated)"]
        Topology["Network Topology<br/>(gen_Topo_Template.py)"]
        BusBW["Bus Bandwidth<br/>(busbw.yaml)"]
    end
    
    AICB -->|generates| Workload
    SimCCL -->|decomposes| AstraSim
    Vidur -->|schedules| AstraSim
    AstraSim <-->|packet-level| NS3
    
    Workload --> AstraSim
    Topology --> AstraSim
    BusBW --> AstraSim
```

**Component Roles:**

| Component | Repository / Path | Primary Purpose |
|-----------|-------------------|-----------------|
| **AICB** | [github.com/aliyun/aicb]() | AI Communication Benchmark - models compute/communication patterns and generates workload files. [README.md:103-103]() |
| **SimCCL** | [github.com/aliyun/SimCCL]() | Simulated CCL - decomposes collective operations into point-to-point communication sets. [README.md:104-104]() |
| **astra-sim-alibabacloud** | [astra-sim-alibabacloud/]() | Core engine - coordinates workload execution and implements NCCL-style algorithms. [README.md:105-105]() |
| **ns-3-alibabacloud** | [github.com/aliyun/ns-3-alibabacloud]() | Network simulator - provides fine-grained packet-level network modeling. [README.md:106-106]() |
| **vidur-alibabacloud** | [vidur-alibabacloud/]() | Request scheduler - manages multi-request inference workloads (adapted from Microsoft Vidur). [README.md:23-23]() |

Sources: [README.md:102-114](), [README.md:23-23]()

## Operation Modes

SimAI provides three primary operation modes with varying fidelity and speed trade-offs:

```mermaid
graph LR
    subgraph "Analytical Mode"
        A_Input["Workload + busbw.yaml"] --> A_Bin["SimAI_analytical"]
        A_Bin --> A_Res["Fast Estimates<br/>(Seconds)"]
    end
    
    subgraph "Simulation Mode"
        S_Input["Workload + Topology"] --> S_Bin["SimAI_simulator"]
        S_Bin <--> S_NS3["ns-3-alibabacloud"]
        S_NS3 --> S_Res["High Fidelity<br/>(Minutes/Hours)"]
    end
    
    subgraph "Physical Mode"
        P_Input["Workload + RDMA Cluster"] --> P_Bin["SimAI_phynet"]
        P_Bin --> P_Res["Real Traffic<br/>(Beta)"]
    end
```

### Mode Comparison

| Mode | Fidelity | Speed | Use Case | Network Modeling |
|------|----------|-------|----------|------------------|
| **Analytical** | Low-Medium | Fast | Rapid parameter sweeps | Bus bandwidth abstraction via `busbw.yaml`. [README.md:121-121]() |
| **Simulation** | High | Slow | Detailed bottleneck analysis | Full-stack packet-level modeling via NS-3. [README.md:123-123]() |
| **Physical** (Beta) | Real Hardware | Real-time | NIC behavior study | Actual RDMA traffic generation on CPU clusters. [README.md:125-125]() |

Sources: [README.md:121-125]()

## Usage Scenarios

SimAI supports seven distinct usage scenarios that combine components in different ways:

| Scenario | Description | Component Combination |
|----------|-------------|------------------------|
| **1. AICB Test Suite** | Run communication patterns on actual GPU clusters | [AICB]() |
| **2. AICB Workload** | Model compute/comm patterns to generate workloads | [AICB]() |
| **3. Collective Analysis** | Decompose collectives into P2P primitives | [SimCCL]() |
| **4. GPU-less Comm** | Run RDMA collective traffic on non-GPU clusters | AICB + SimCCL + astra-sim (physical) |
| **5. SimAI-Analytical** | Fast analysis ignoring underlying network details | AICB + astra-sim (analytical) |
| **6. SimAI-Simulation** | Full-stack simulation on any server | AICB + SimCCL + astra-sim (simulation) + NS-3 |
| **7. Multi-Request Inference** | Production-like serving simulation | AICB + SimCCL + Vidur + astra-sim |

Sources: [README.md:127-134]()

## Latest Capabilities (SimAI 1.5 & 1.6)

Recent updates have significantly expanded SimAI's capabilities in the inference domain:

- **Multi-Request Inference (v1.5):** End-to-end simulation for multi-request workloads using `vidur-alibabacloud` for request scheduling. [README.md:19-23]().
- **Advanced Memory Modeling (v1.6):** GPU memory modeling for inference including parameter counting and KV cache management. [README.md:14-15]().
- **Prefill-Decode Disaggregation:** Independent memory budgets and planning for prefill and decode phases. [README.md:17-17]().
- **Modern Model Support:** Native support for generating workloads for DeepSeek, Qwen3-MoE, and Qwen3-Next. [README.md:25-25]().

Sources: [README.md:12-25]()

## Getting Started

To begin using SimAI:

1.  **Setup:** Clone the repository and initialize submodules. See [Installation and Building](#2.1).
2.  **Generate Workload:** Use AICB to profile your model or use existing templates. See [Workload Specification](#8).
3.  **Configure Network:** For simulation mode, generate a topology using `gen_Topo_Template.py`. See [Network Topologies](#7).
4.  **Run:** Execute the `SimAI_analytical` or `SimAI_simulator` binaries. See [Quick Start Guide](#2.2).

Sources: [README.md:76-80]()

---

