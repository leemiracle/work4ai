# Page: SimAI Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [docs/images/simai_raw.png](docs/images/simai_raw.png)
- [docs/images/simai_topo.png](docs/images/simai_topo.png)
- [docs/images/simai_visual.png](docs/images/simai_visual.png)

</details>



This document describes the architectural design of SimAI, focusing on the five core components and their interactions. It explains how these components combine to create different simulation modes and provides mappings to the actual code implementation.

For details on individual component functionality, see **1.2 Key Components**. For information on how to use different simulation modes, see **3. Simulation Modes**.

---

## Overview

SimAI employs a modular architecture consisting of five independently functional components that can be combined in various configurations to achieve different simulation objectives. The system is designed around the principle of component separation, where each module serves a distinct purpose and can operate both standalone and in combination with others.

The five core components are:

| Component | Repository / Path | Primary Function |
|-----------|-----------|------------------|
| **AICB** | [github.com/aliyun/aicb](https://github.com/aliyun/aicb) | Workload generation and GPU benchmarking |
| **SimCCL** | [github.com/aliyun/SimCCL](https://github.com/aliyun/SimCCL) | Collective communication decomposition |
| **astra-sim-alibabacloud** | `astra-sim-alibabacloud/` | Core simulation engine and execution runtime |
| **ns-3-alibabacloud** | [github.com/aliyun/ns-3-alibabacloud](https://github.com/aliyun/ns-3-alibabacloud) | Packet-level network simulation |
| **vidur-alibabacloud** | `vidur-alibabacloud/` | Multi-request inference scheduling (SimAI 1.5+) |

**Sources:** [README.md:100-110](), [README.md:19-23]()

---

## Component Architecture and Dependencies

The following diagram illustrates how the five components interact and their dependency relationships:

### SimAI Component Interaction Diagram
```mermaid
graph TB
    subgraph External["External Components (Git Submodules)"]
        AICB["AICB<br/>aicb/<br/>Workload Generation<br/>GPU Benchmarking"]
        SimCCL["SimCCL<br/>SimCCL/<br/>Collective Decomposition<br/>Ring/Tree/NVLS Algorithms"]
        NS3["ns-3-alibabacloud<br/>ns-3-alibabacloud/<br/>Packet Simulation<br/>Network Modeling"]
    end
    
    subgraph Core["Core Engine (astra-sim-alibabacloud/)"]
        Sys["Sys.cc<br/>System Coordinator<br/>Event Scheduling"]
        Workload["Workload.cc<br/>Training Loop<br/>Layer Management"]
        MockNccl["MockNcclGroup.cc<br/>Collective Implementation<br/>Communication Patterns"]
    end
    
    subgraph Frontends["Frontend Implementations"]
        AnalyticalFE["AnalyticalAstra.cc<br/>SimAI_analytical binary<br/>Bus Bandwidth Model"]
        NS3FE["AstraSimNetwork.cc<br/>SimAI_simulator binary<br/>NS-3 Integration"]
        PhysicalFE["SimAI_phynet binary<br/>Physical Mode<br/>RDMA Traffic"]
    end
    
    subgraph Inference["Inference Subsystem (SimAI 1.5+)"]
        Vidur["vidur-alibabacloud/<br/>Request Scheduler<br/>Prefill/Decode"]
    end
    
    AICB -->|"generates<br/>workload.txt"| Workload
    SimCCL -->|"decomposes to P2P"| MockNccl
    
    Vidur -->|"schedules requests"| Workload
    AICB -->|"profiles compute time"| Vidur
    
    AnalyticalFE --> Sys
    NS3FE --> Sys
    PhysicalFE --> Sys
    
    Sys --> Workload
    Workload --> MockNccl
    
    NS3FE <-->|"sim_send/sim_recv<br/>AstraNetworkAPI"| NS3
```

**Component Integration Points:**

- **AICB → Workload**: AICB generates workload files that specify compute and communication patterns [README.md:103](). These files are parsed to initialize the simulation [README.md:159-165]().
- **SimCCL → MockNccl**: SimCCL provides collective communication decomposition algorithms that are utilized by the simulation engine [README.md:29](), [README.md:104]().
- **Vidur → Workload**: The `vidur-alibabacloud` scheduler manages multiple concurrent inference requests, feeding them into the workload execution engine [README.md:23]().
- **NS-3 ↔ Network Frontend**: The `AstraSimNetwork.cc` frontend communicates with `ns-3-alibabacloud` for detailed packet-level simulation [README.md:106]().

**Sources:** [README.md:100-110](), [README.md:19-23](), [.gitmodules:1-12]()

---

## Core Engine Architecture

The `astra-sim-alibabacloud` component serves as the central simulation engine. Its internal architecture follows an event-driven design:

### Simulation Engine Class Interaction
```mermaid
graph TB
    subgraph Configuration["Configuration Layer"]
        CLI["AstraParamParse.hh<br/>Command-line parsing"]
        Common["Common.hh<br/>EventType, ComType<br/>ParallelismPolicy"]
    end
    
    subgraph Frontend["Frontend Layer"]
        AnalyticalFE["AnalyticalAstra.cc<br/>main()"]
        NS3FE["AstraSimNetwork.cc<br/>AstraNetworkAPI"]
    end
    
    subgraph Core["Core Simulation Engine"]
        Sys["Sys.cc<br/>proceed_to_next_vnet_baseline()<br/>schedule_event()"]
        Workload["Workload.cc<br/>call_events()<br/>fire()"]
        Layer["Layer.cc<br/>issue_forward_pass_comm()"]
        Stream["SchedulerUnit.hh<br/>StreamBaseline<br/>Event queue"]
    end
    
    subgraph Communication["Communication Layer"]
        MockNcclGroup["MockNcclGroup.cc<br/>ncclCommSplit()"]
        MockNcclComm["MockNcclComm.cc<br/>ncclAllReduce()"]
        FlowModel["FlowModelGen.cc<br/>Flow generation"]
    end
    
    CLI --> AnalyticalFE
    CLI --> NS3FE
    
    AnalyticalFE --> Sys
    NS3FE --> Sys
    
    Sys --> Stream
    Sys --> Workload
    Stream --> Workload
    
    Workload --> Layer
    Layer --> MockNcclComm
    MockNcclComm --> FlowModel
    MockNcclGroup --> MockNcclComm
    
    FlowModel -.->|"generates flows"| Sys
    Sys -.->|"callbacks"| Layer
```

**Key Classes and Their Roles:**

| Class/File | Responsibility |
|------------|---------------|
| `Sys` | System coordinator, event scheduler, resource manager. |
| `Workload` | Training/inference loop orchestration, layer management. |
| `Layer` | Per-layer compute and communication logic. |
| `MockNcclGroup` | NCCL-style communicator group management. |
| `MockNcclComm` | Collective operation implementations (AllReduce, AllGather, etc.). |
| `SchedulerUnit` | Event queue and stream scheduling. |

**Sources:** [README.md:84-98](), [README.md:105]()

---

## Frontend Implementations

SimAI supports three distinct frontend implementations, each corresponding to an operation mode. All frontends share the same core engine but differ in their network communication backend.

### Frontend Comparison Table

| Frontend | Binary | Network Model | Primary Use Case |
|----------|--------|---------------|------------------|
| **Analytical** | `SimAI_analytical` | Bus bandwidth abstraction | Fast parameter exploration |
| **NS-3 Simulation** | `SimAI_simulator` | Packet-level simulation | High-fidelity network analysis |
| **Physical** | `SimAI_phynet` | Real RDMA hardware | Hardware validation (Beta) |

### Analytical Frontend
The analytical frontend implements a simplified network model where collective operations are estimated using bus bandwidth values specified in `busbw.yaml` [README.md:167-169](). Communication time is calculated based on message size and provided bandwidth.

### NS-3 Simulation Frontend
The NS-3 frontend provides full-stack simulation with detailed packet-level network modeling. It uses the `AstraNetworkAPI` interface to communicate between the simulation engine and the `ns-3-alibabacloud` network simulator [README.md:106]().

### Physical Frontend
The physical frontend generates real RDMA traffic on CPU clusters without requiring GPUs [README.md:110](). It is used for validating network configurations on physical hardware.

**Sources:** [README.md:78-80](), [README.md:100-110](), [README.md:167-169]()

---

## Data Flow Pipeline

The following diagram illustrates the end-to-end data flow from input specification to simulation results:

### SimAI Data Flow Pipeline
```mermaid
graph TB
    subgraph Input["Input Specification"]
        Model["Model Definition<br/>LLaMA, DeepSeek, etc."]
        Parallel["Parallelism Config<br/>TP, DP, EP, PP"]
    end
    
    subgraph Generation["Workload Generation (AICB)"]
        WorkloadGen["Workload Generator<br/>Layer specs<br/>Comm patterns"]
        WorkloadFile["workload.txt<br/>Layer entries"]
    end
    
    subgraph Config["Configuration Files"]
        BusBW["busbw.yaml<br/>TP/DP/EP bandwidth"]
        Topo["Topology file<br/>Network structure"]
    end
    
    subgraph Execution["Simulation Execution"]
        CoreEngine["Core Engine<br/>Sys → Workload → Layer"]
        Backend["Network Backend<br/>Analytical / NS-3"]
    end
    
    subgraph Output["Results"]
        CSV["CSV files<br/>Per-layer timing"]
        Metrics["Performance metrics<br/>Iteration time"]
    end
    
    Model --> WorkloadGen
    Parallel --> WorkloadGen
    WorkloadGen --> WorkloadFile
    
    WorkloadFile --> CoreEngine
    BusBW --> CoreEngine
    Topo --> CoreEngine
    
    CoreEngine --> Backend
    Backend --> CSV
    CSV --> Metrics
```

**Sources:** [README.md:159-169](), [README.md:25-27]()

---

## Multi-Request Inference Architecture (SimAI 1.5+)

SimAI 1.5 introduced a subsystem for simulating multi-request inference workloads, adding the `vidur-alibabacloud` component and GPU memory modeling [README.md:14-17]().

### Inference Architecture Diagram
```mermaid
graph TB
    subgraph RequestGen["Request Generation"]
        ReqDist["Request Distribution<br/>Arrival patterns"]
        ModelCfg["Model Configuration<br/>DeepSeek, Qwen3-MoE"]
    end
    
    subgraph Scheduling["vidur-alibabacloud/"]
        Scheduler["Request Scheduler<br/>Prefill/Decode Separation"]
        MemoryPlan["Memory Planning<br/>KV Cache budgets"]
    end
    
    subgraph Simulation["Core Simulation Engine"]
        WorkloadExec["Workload.cc<br/>Multi-request handling"]
        CommSim["Communication<br/>TP/EP collectives"]
    end
    
    ReqDist --> Scheduler
    ModelCfg --> Scheduler
    Scheduler --> MemoryPlan
    MemoryPlan --> WorkloadExec
    WorkloadExec --> CommSim
```

**Key Inference Features:**
- **Prefill/Decode Separation:** Independent modeling of prefill and decode phases [README.md:21]().
- **Memory Modeling:** Parameter counting and KV cache budget planning [README.md:15-17]().
- **Request Scheduling:** Managed by the Vidur adaptation [README.md:23]().

**Sources:** [README.md:14-23]()

---

# Page: Key Components

# Key Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



This page provides detailed documentation of SimAI's five major components: their purposes, repository locations, key capabilities, and how they work together. For information about how these components interact in the overall architecture, see [System Architecture](#1.1). For specific usage scenarios combining these components, see [Usage Scenarios](#4).

## Component Overview

SimAI is composed of five modular components, four of which are maintained as separate Git submodules and one internal component. Each serves a distinct purpose in the simulation pipeline:

```mermaid
graph TB
    subgraph "External Submodules"
        [AICB_repo]("aicb<br/>(github.com/aliyun/aicb)")
        [SimCCL_repo]("SimCCL<br/>(github.com/aliyun/SimCCL)")
        [NS3_repo]("ns-3-alibabacloud<br/>(github.com/aliyun/ns-3-alibabacloud)")
    end
    
    subgraph "Internal Components"
        [Astra_internal]("astra-sim-alibabacloud<br/>(./astra-sim-alibabacloud)")
        [Vidur_internal]("vidur-alibabacloud<br/>(./vidur-alibabacloud)")
    end
    
    [AICB_repo] -->|"Generates workload files"| [Astra_internal]
    [SimCCL_repo] -->|"Provides collective decomposition"| [Astra_internal]
    [NS3_repo] -->|"Network simulation backend"| [Astra_internal]
    [Vidur_internal] -->|"Multi-request scheduling"| [Astra_internal]
    
    [AICB_repo] -->|"Can run standalone<br/>on GPU clusters"| [GPU_Cluster]("GPU Cluster<br/>Physical Hardware")
    
    [Astra_internal] -->|"Coordinates all components"| [Output_Results]("Simulation Results")
```

**Component Dependency Diagram**

Sources: [README.md:100-108](), [.gitmodules:1-13]()

---

## Component Details

### AICB (AI Communication Benchmark)

**Repository**: `https://github.com/aliyun/aicb`  
**Location**: `./aicb/` (Git submodule)  
**Primary Purpose**: Workload generation and physical benchmarking

AICB serves dual purposes in the SimAI ecosystem:

1. **Workload Generation**: Models the compute and communication patterns of AI training and inference processes, generating workload files that describe layer-by-layer execution characteristics [README.md:84-86]().
2. **Physical Test Suite**: Can run directly on GPU clusters to execute communication patterns and collect real hardware performance data [README.md:110]().

#### Key Capabilities

| Capability | Description | Usage Mode |
|------------|-------------|------------|
| Training Workload Generation | Generates workload files for transformer models, MoE architectures | Offline generation |
| Inference Workload Generation | Generates prefill/decode workloads for DeepSeek, Qwen3-MoE, Qwen3-Next | Requires Hopper/Blackwell GPUs |
| Communication Benchmarking | Executes collective operations on GPU clusters | Physical execution |
| Performance Profiling | Collects compute times for different operations | Used with vidur-alibabacloud |

#### Supported Models

AICB supports workload generation for:
- **Training**: Transformers, DeepSeek [README.md:27](), various MoE architectures.
- **Inference**: DeepSeek, Qwen3-MoE, Qwen3-Next (prefill/decode separation) [README.md:25]().

#### Integration Points

AICB workload files are consumed by `astra-sim-alibabacloud` as input. The workload format specifies layer-by-layer compute times and communication operations (AllReduce, AllGather, etc.) [README.md:84-86]().

Sources: [README.md:21-27](), [README.md:103](), [.gitmodules:5-8]()

---

### SimCCL (Collective Communication Breakdown)

**Repository**: `https://github.com/aliyun/SimCCL`  
**Location**: `./SimCCL/` (Git submodule)  
**Primary Purpose**: Collective operation decomposition into point-to-point primitives

SimCCL decomposes high-level collective communication operations into low-level point-to-point send/recv primitives [README.md:104](). This decomposition is essential for accurate simulation of network behavior in complex topologies.

#### Key Capabilities

| Feature | Description |
|---------|-------------|
| Algorithm Modeling | Implements Ring, Tree, NVLS collective algorithms |
| P2P Decomposition | Breaks collectives into individual send/recv operations |
| Flow Generation | Generates network flow patterns for simulation |
| Algorithm Comparison | Enables comparing different collective implementations |

#### Usage in SimAI

SimCCL is integrated to provide the logical breakdown of collectives for the `astra-sim-alibabacloud` engine when running in simulation mode [README.md:29]().

Sources: [README.md:29](), [README.md:104](), [.gitmodules:1-4]()

---

### astra-sim-alibabacloud

**Repository**: Internal to SimAI (extended from `github.com/astra-sim/astra-sim`)  
**Location**: `./astra-sim-alibabacloud/`  
**Primary Purpose**: Core simulation engine and system coordinator

`astra-sim-alibabacloud` is the central simulation engine that coordinates all other components [README.md:114](). It is an extended version of the open-source astra-sim project with NCCL algorithm integration and specialized networking backends.

#### Architecture

```mermaid
graph TB
    subgraph "Frontend Implementations"
        [Analytical_bin]("SimAI_analytical<br/>(Analytical Mode)")
        [NS3Front_bin]("SimAI_simulator<br/>(NS3 Mode)")
        [Physical_bin]("SimAI_phynet<br/>(Physical Mode)")
    end
    
    subgraph "Core Engine"
        [Sys_cc]("Sys.cc<br/>System Coordinator")
        [Workload_cc]("Workload.cc<br/>Layer Manager")
        [Layer_cc]("Layer.cc<br/>Compute + Comm")
        [MockNccl_cc]("MockNcclGroup.cc<br/>Collective Manager")
    end
    
    subgraph "Configuration"
        [Params_hh]("AstraParamParse.hh<br/>CLI Arguments")
        [Common_hh]("Common.hh<br/>Types/Enums")
    end
    
    [Analytical_bin] -->|"Uses"| [Sys_cc]
    [NS3Front_bin] -->|"Uses"| [Sys_cc]
    [Physical_bin] -->|"Uses"| [Sys_cc]
    
    [Sys_cc] --> [Workload_cc]
    [Workload_cc] --> [Layer_cc]
    [Sys_cc] --> [MockNccl_cc]
    
    [Params_hh] --> [Analytical_bin]
    [Params_hh] --> [NS3Front_bin]
    [Params_hh] --> [Physical_bin]
    
    [Common_hh] --> [Sys_cc]
    [Common_hh] --> [Workload_cc]
```

**astra-sim-alibabacloud Internal Architecture**

#### Key Components

| Component | File/Module | Purpose |
|-----------|------|---------|
| System Coordinator | `Sys` class | Event scheduling, resource management, and overall simulation clock coordination. |
| Workload Manager | `Workload` class | Manages the execution flow of the AI model layers defined in the workload file. |
| Layer Executor | `Layer` class | Handles the timing and dependency of per-layer compute and communication tasks. |
| NCCL Mock | `MockNcclGroup` | Implements the logic for collective algorithms (Ring, Tree, etc.). |

#### Operation Modes

astra-sim-alibabacloud supports three execution modes [README.md:78-80]():

1. **Analytical Mode** (`SimAI_analytical`): Fast simulation using bus bandwidth abstractions.
2. **Simulation Mode** (`SimAI_simulator`): Full-stack simulation with ns-3 network modeling.
3. **Physical Mode** (`SimAI_phynet`): Physical RDMA traffic generation (beta).

Sources: [README.md:105](), [README.md:114]()

---

### ns-3-alibabacloud

**Repository**: `https://github.com/aliyun/ns-3-alibabacloud`  
**Location**: `./ns-3-alibabacloud/` (Git submodule)  
**Primary Purpose**: Detailed packet-level network simulation

ns-3-alibabacloud is an extended version of the ns-3 network simulator tailored for AI cluster simulation [README.md:106](). It provides high-fidelity modeling of network behavior.

#### Key Features

| Feature | Description |
|---------|-------------|
| Packet-level Simulation | Simulates individual packet transmission and queuing. |
| Congestion Control | Models protocols like TCP and DCQCN. |
| Routing Algorithms | Supports ECMP and adaptive routing. |
| Network Topologies | Models Spectrum-X, AlibabaHPN, and DCN+ architectures. |

#### Integration with astra-sim-alibabacloud

When SimAI-Simulation mode is used, `astra-sim-alibabacloud` communicates with ns-3 through a specialized network API. Point-to-point communication operations generated by SimCCL are translated into ns-3 network flows for packet-level timing [README.md:106]().

Sources: [README.md:106](), [.gitmodules:9-12]()

---

### vidur-alibabacloud

**Repository**: Internal to SimAI (adapted from Microsoft Vidur)  
**Location**: `./vidur-alibabacloud/`  
**Primary Purpose**: Multi-request inference scheduling (New in SimAI 1.5)

vidur-alibabacloud is a request scheduler component adapted from Microsoft's Vidur project, enabling simulation of multi-request inference workloads with realistic serving patterns [README.md:19-23]().

#### Key Capabilities

| Capability | Description |
|------------|-------------|
| Request Scheduling | Handles complex scenarios with Prefill/Decode separation [README.md:21](). |
| Memory Modeling | GPU memory modeling for parameter counting and KV cache (SimAI 1.6) [README.md:15](). |
| Memory Planning | Prefill-Decode Disaggregation memory planning [README.md:17](). |
| Time Estimation | Linear interpolation for decode time estimation [README.md:16](). |

#### Hardware Requirements for Profiling

To generate the profiles used by Vidur, specific GPU architectures are required:
- **NVIDIA Hopper (SM90)**
- **NVIDIA Blackwell (SM100)**

#### Integration Flow

```mermaid
sequenceDiagram
    participant User
    participant [Vidur_Shed]("vidur-alibabacloud<br/>Request Scheduler")
    participant [AICB_Prof]("AICB<br/>Profiler")
    participant [Astra_Sim]("astra-sim-alibabacloud<br/>Simulator")
    
    User->>[Vidur_Shed]: Configure request distribution
    User->>[AICB_Prof]: Specify models (DeepSeek/Qwen3)
    [AICB_Prof]->>[AICB_Prof]: Profile prefill/decode on GPU
    [AICB_Prof]->>[Vidur_Shed]: Return compute times
    [Vidur_Shed]->>[Vidur_Shed]: Schedule requests (Prefill/Decode)
    [Vidur_Shed]->>[Astra_Sim]: Submit batched workload
    [Astra_Sim]->>[Astra_Sim]: Simulate compute + communication
    [Astra_Sim]->>User: Return E2E performance data
```

**Multi-Request Inference Simulation Flow**

Sources: [README.md:14-23](), [README.md:107]()

---

## Component Repository Structure

The following table summarizes the repository locations and initialization:

| Component | Type | Repository | Initialization Command |
|-----------|------|------------|------------------------|
| AICB | Git submodule | `https://github.com/aliyun/aicb` | `git submodule update --init` |
| SimCCL | Git submodule | `https://github.com/aliyun/SimCCL` | `git submodule update --init` |
| ns-3-alibabacloud | Git submodule | `https://github.com/aliyun/ns-3-alibabacloud` | `git submodule update --init` |
| astra-sim-alibabacloud | Internal | `./astra-sim-alibabacloud/` | N/A |
| vidur-alibabacloud | Internal | `./vidur-alibabacloud/` | N/A |

Sources: [.gitmodules:1-13](), [README.md:103-107]()

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/system/Common.hh](astra-sim-alibabacloud/astra-sim/system/Common.hh)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h](astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h)
- [astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc](astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc)
- [astra-sim-alibabacloud/astra-sim/workload/Layer.cc](astra-sim-alibabacloud/astra-sim/workload/Layer.cc)
- [astra-sim-alibabacloud/astra-sim/workload/Workload.cc](astra-sim-alibabacloud/astra-sim/workload/Workload.cc)

</details>



This page defines the core types, enumerations, and constants used throughout SimAI. These definitions are primarily located in [astra-sim-alibabacloud/astra-sim/system/Common.hh:1-148]() and form the foundation for workload specification, event simulation, and performance modeling.

For system architecture, see page 1.1. For operational modes, see page 3.

## Core Type Definitions

### Tick - Simulation Time Unit

```cpp
typedef unsigned long long Tick;
```

The `Tick` type represents discrete simulation time in nanoseconds. All timing calculations and event scheduling use this 64-bit unsigned integer type.

**Key Constants:**

| Constant | Value | Purpose |
|----------|-------|---------|
| `CLOCK_PERIOD` | 1 | Base clock period in nanoseconds |
| `FREQ` | 1000.0 / CLOCK_PERIOD | Frequency calculation for time conversions |
| `GBps` | 1.0 / (1024³) | Gigabytes per second conversion factor |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:17-20]()

### GPUType Enumeration

The `GPUType` enumeration specifies GPU architectures for hardware-specific modeling. This affects NVLink bandwidth, memory characteristics, and compute capabilities.

| GPUType Value | Architecture | Use Case |
|---------------|--------------|----------|
| `GPUType::A100` | NVIDIA Ampere | Production clusters |
| `GPUType::A800` | NVIDIA Ampere (China) | Restricted export variant |
| `GPUType::H100` | NVIDIA Hopper | Latest generation |
| `GPUType::H800` | NVIDIA Hopper (China) | Restricted export variant |
| `GPUType::H20` | NVIDIA Hopper (China) | Specialized variant |
| `GPUType::NONE` | Generic | Custom or unspecified hardware |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:14]()

## ComType - Collective Communication Operations

The `ComType` enumeration defines collective communication patterns used in distributed training:

```cpp
enum class ComType {
  None,
  Reduce_Scatter,
  All_Gather,
  All_Reduce,
  All_to_All,
  All_Reduce_All_to_All,
  All_Reduce_NVLS
};
```

### ComType to Parallelism Mapping

```mermaid
graph TD
    subgraph ParallelismDimensions["Parallelism Dimensions"]
        TP["Tensor Parallel (TP)<br/>Intra-layer sharding"]
        DP["Data Parallel (DP)<br/>Gradient synchronization"]
        EP["Expert Parallel (EP)<br/>MoE routing"]
        PP["Pipeline Parallel (PP)<br/>Stage-to-stage"]
    end
    
    subgraph ComTypeOps["ComType Operations"]
        AllReduce["ComType::All_Reduce"]
        ReduceScatter["ComType::Reduce_Scatter"]
        AllGather["ComType::All_Gather"]
        AllToAll["ComType::All_to_All"]
        NVLS["ComType::All_Reduce_NVLS"]
    end
    
    TP --> AllReduce
    TP --> AllGather
    DP --> AllReduce
    DP --> ReduceScatter
    DP --> AllGather
    EP --> AllToAll
    EP --> ReduceScatter
    EP --> AllGather
    PP -.->|"P2P not ComType"| PP
    NVLS -.->|"NVSwitch optimization"| TP
```

| ComType Value | Operation | Use Case |
|---------------|-----------|----------|
| `ComType::None` | No communication | Computation-only operations |
| `ComType::All_Reduce` | Sum across ranks, broadcast result | DP weight gradients, TP activations |
| `ComType::Reduce_Scatter` | Sum across ranks, distribute chunks | DP gradient aggregation |
| `ComType::All_Gather` | Gather distributed data, broadcast | DP parameter gathering, EP expert outputs |
| `ComType::All_to_All` | Personalized all-to-all exchange | EP expert routing, sequence parallelism |
| `ComType::All_Reduce_All_to_All` | Combined operation | Hybrid parallelism patterns |
| `ComType::All_Reduce_NVLS` | AllReduce via NVLink Switch | Single-node TP with NVSwitch |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:21-29]()

## CollectiveImplementationType - Communication Algorithms

The `CollectiveImplementationType` enumeration specifies the algorithm used to execute collective operations:

```cpp
enum class CollectiveImplementationType {
  Ring, 
  OneRing,
  Direct, 
  OneDirect,
  AllToAll,
  DoubleBinaryTreeLocalAllToAll,
  LocalRingNodeA2AGlobalDBT,
  HierarchicalRing,
  DoubleBinaryTree,
  HalvingDoubling,  
  OneHalvingDoubling,
  NcclFlowModel,
  NcclTreeFlowModel,
};
```

### Algorithm Characteristics

| Implementation Type | Description | Optimization Goal |
|---------------------|-------------|-------------------|
| `Ring` | Standard Ring algorithm | Optimal Bandwidth |
| `DoubleBinaryTree` | Tree-based reduction/broadcast | Optimal Latency |
| `HalvingDoubling` | Recursive halving/doubling | Logarithmic steps |
| `NcclFlowModel` | Simulation of NCCL Ring flows | Fidelity to NCCL |
| `NcclTreeFlowModel` | Simulation of NCCL Tree flows | Fidelity to NCCL |

### Algorithm to Collective Mapping

```mermaid
graph LR
    subgraph Algorithms["CollectiveImplementationType"]
        Ring["Ring"]
        Tree["DoubleBinaryTree"]
        Direct["Direct"]
        AllToAll["AllToAll"]
        NcclFlow["NcclFlowModel"]
        NcclTree["NcclTreeFlowModel"]
    end
    
    subgraph Operations["ComType Operations"]
        AllReduce["All_Reduce"]
        ReduceScatter["Reduce_Scatter"]
        AllGather["All_Gather"]
        A2A["All_to_All"]
    end
    
    AllReduce --> Ring
    AllReduce --> Tree
    AllReduce --> NcclFlow
    AllReduce --> NcclTree
    ReduceScatter --> Ring
    AllGather --> Direct
    AllGather --> Ring
    A2A --> AllToAll
```

**MockNcclGroup Implementation:**
The `MockNcclGroup` class generates detailed flow models for these algorithms, decomposing collectives into point-to-point operations. It maintains `RingChannels`, `TreeChannels`, and `NVLStreechannels` to map logical topologies to physical flows.

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:31-45](), [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:128-131]()

## EventType - Discrete Event Simulation

SimAI uses discrete event simulation managed through the `EventType` enumeration. Events are scheduled at specific `Tick` values and processed by the `Sys` class event loop.

```cpp
enum class EventType {
  NONE, RendezvousSend, RendezvousRecv, CallEvents,
  PacketReceived, PacketSent, PacketSentFinshed,
  WaitForVnetTurn, NCCL_General, General,
  TX_DMA, RX_DMA,
  Wight_Grad_Comm_Finished, Input_Grad_Comm_Finished, Fwd_Comm_Finished,
  Wight_Grad_Comm_Finished_After_Delay, Input_Grad_Comm_Finished_After_Delay, Fwd_Comm_Finished_After_Delay,
  Workload_Wait, Reduction_Ready, Rec_Finished, Send_Finished,
  Processing_Finished, Delivered,
  NPU_to_MA, MA_to_NPU, Read_Port_Free, Write_Port_Free,
  Apply_Boost, Stream_Transfer_Started, Stream_Ready,
  Consider_Process, Consider_Retire, Consider_Send_Back,
  StreamInit, StreamsFinishedIncrease, CommProcessingFinished,
  NotInitialized
};
```

### Event Categories and Code Entity Association

```mermaid
graph TB
    subgraph CommEvents["Communication Events"]
        NCCLGeneral["EventType::NCCL_General<br/>MockNcclGroup::getFlowModels"]
        WightGrad["EventType::Wight_Grad_Comm_Finished<br/>Layer::call"]
        InputGrad["EventType::Input_Grad_Comm_Finished<br/>Layer::call"]
        FwdComm["EventType::Fwd_Comm_Finished<br/>Layer::call"]
    end
    
    subgraph WorkloadEvents["Workload Execution"]
        WorkloadWait["EventType::Workload_Wait<br/>Workload::call"]
        General["EventType::General<br/>Workload::call"]
    end
    
    subgraph StreamEvents["Stream Management"]
        StreamInit["EventType::StreamInit<br/>Sys::register_event"]
        StreamReady["EventType::Stream_Ready<br/>SchedulerUnit"]
    end
    
    subgraph HardwareEvents["Hardware Abstraction"]
        TXDMA["EventType::TX_DMA"]
        RXDMA["EventType::RX_DMA"]
        NPUtoMA["EventType::NPU_to_MA"]
    end
```

### Key Event Types by Simulation Phase

| Event Type | Triggered By | Handled By | Purpose |
|------------|--------------|------------|---------|
| `NCCL_General` | `MockNcclGroup` | `Sys` | Start collective communication flow |
| `Wight_Grad_Comm_Finished` | Network API | `Layer` | Weight gradient sync complete |
| `Input_Grad_Comm_Finished` | Network API | `Layer` | Input gradient sync complete |
| `Fwd_Comm_Finished` | Network API | `Layer` | Forward pass activation sync complete |
| `Workload_Wait` | `Workload` logic | `Workload` | Stall execution for dependencies |
| `StreamInit` | `Sys` initialization | `Sys` | Register a new stream for tracking |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:78-117](), [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:92-114](), [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:87-119]()

## Parallelism Concepts

### ParallelismPolicy

The `ParallelismPolicy` determines how the workload is distributed across the simulated NPU cluster.

- **Data**: Standard Data Parallelism.
- **Model**: Tensor Parallelism or Pipeline Parallelism.
- **Transformer**: Hybrid TP/DP/PP optimized for Transformer architectures.
- **DistributedInference**: Specialized policy for multi-request serving.

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:94-118]()

### MockNccl::GroupType

Defines the logical grouping of NPUs for specific parallelism strategies:

```cpp
enum GroupType {
  TP, // Tensor Parallel
  DP, // Data Parallel
  PP, // Pipeline Parallel
  EP, // Expert Parallel
  DP_EP, // Hybrid Data/Expert Parallel
  NONE
};
```

**Sources:** [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:42-49]()

## Scheduling Policies

SimAI provides three levels of scheduling control for managing concurrent communication operations.

### IntraDimensionScheduling
Controls operation ordering within a single parallelism dimension (e.g., among multiple TP operations).
- `FIFO`: First-in-first-out.
- `SmallestFirst`: Prioritize small messages to reduce latency.
- `LessRemainingPhaseFirst`: Prioritize operations nearing completion.

### InterDimensionScheduling
Controls scheduling between different parallelism dimensions (e.g., TP vs DP operations).
- `Ascending`: Fixed dimension order.
- `OnlineGreedy`: Dynamic resource optimization.
- `OfflineGreedy`: Pre-computed schedule for deterministic performance.

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:48-60]()

## Execution Lifecycle

### StreamState

Tracks the state of a communication or computation stream:
- `Created`: Initialized but not yet ready.
- `Transferring`: Actively moving data across the network.
- `Ready`: Dependencies met, waiting for execution.
- `Executing`: Currently occupying a compute or communication resource.
- `Zombie/Dead`: Completed and awaiting cleanup.

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:70-77]()

### CollectiveBarrier
- `Blocking`: The layer execution stalls until the communication is finished.
- `Non_Blocking`: Communication overlaps with subsequent computation.

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:46](), [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:128-138]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/build.sh](scripts/build.sh)

</details>



This page guides new users through the initial setup and execution of their first SimAI simulation. It covers the prerequisites, installation workflow, and provides an overview of the primary simulation modes. For detailed installation instructions, see [Installation and Building](#2.1). For step-by-step examples, see [Quick Start Guide](#2.2).

For information about the overall system architecture and components, see [System Architecture](#1.1). For detailed usage scenarios and mode selection, see [Simulation Modes](#3).

## Prerequisites and System Requirements

SimAI can be built and run on different platforms depending on your simulation needs:

**Minimum Requirements for Analytical/Simulation Modes:**
- Operating System: Ubuntu 20.04 or compatible Linux distribution
- Compiler: GCC/G++ 9.4.0 or later
- Python: 3.8.10 or later
- Git with submodule support
- Standard build tools (make, cmake)

**Additional Requirements for Multi-Request Inference (SimAI 1.5+):**
- Docker with GPU support (`--gpus all`)
- NVIDIA GPU: Hopper architecture (SM90) or Blackwell architecture (SM100)
- Hardware-accelerated libraries: DeepGEMM, FlashMLA [README.md:19-23]()

**Recommended Environment:**
The SimAI full-stack toolkit is best executed within the latest NVIDIA NGC container image, which provides a pre-configured environment with all necessary dependencies for workload generation and profiling.

**Important Note:** When building SimAI-Simulation mode, you must remove ninja if it is pre-installed (common in NGC images):
```bash
apt remove ninja-build && pip uninstall ninja
```

Sources: [README.md:134-157](), [README.md:182-192]()

## Installation Workflow

```mermaid
flowchart TD
    Start(["User begins installation"]) --> Clone["git clone<br/>https://github.com/aliyun/SimAI.git"]
    Clone --> CDDir["cd ./SimAI/"]
    CDDir --> InitSub["git submodule update<br/>--init --recursive"]
    InitSub --> UpdateSub["git submodule update<br/>--remote"]
    
    UpdateSub --> ModeChoice{"Choose build mode"}
    
    ModeChoice -->|"Fast simulation"| BuildAnalytical["./scripts/build.sh -c analytical<br/>Creates: ./bin/SimAI_analytical"]
    ModeChoice -->|"Detailed simulation"| BuildNS3["./scripts/build.sh -c ns3<br/>Creates: ./bin/SimAI_simulator"]
    ModeChoice -->|"Multi-request inference"| BuildDocker["docker build -t image:latest .<br/>Requires: Hopper/Blackwell GPU"]
    ModeChoice -->|"Physical traffic"| BuildPhysical["./scripts/build.sh -c phy<br/>Creates: ./bin/SimAI_phynet"]
    
    BuildAnalytical --> Ready["Ready to simulate"]
    BuildNS3 --> Ready
    BuildDocker --> Ready
    BuildPhysical --> Ready
    
    Ready --> NextSteps["See Quick Start Guide"]
    
    style ModeChoice fill:#f9f9f9
    style Ready fill:#e8f5e9
```

**Key Build Artifacts:**

| Build Mode | Script Command | Output Executable | Dependencies |
|------------|----------------|-------------------|--------------|
| Analytical | `./scripts/build.sh -c analytical` | `./bin/SimAI_analytical` | Standard C++ toolchain |
| Simulation | `./scripts/build.sh -c ns3` | `./bin/SimAI_simulator` | ns-3-alibabacloud (submodule) |
| Physical | `./scripts/build.sh -c phy` | `./bin/SimAI_phynet` | libverbs, MPI, openmpi-devel |
| Inference | `docker build` | Docker image | NVIDIA GPU with SM90/SM100 |

Sources: [scripts/build.sh:12-47](), [README.md:142-157]()

## Understanding the Simulation Modes

SimAI provides distinct execution modes, each backed by different code paths and configuration requirements. SimAI 1.5 and 1.6 have specifically expanded capabilities for multi-request inference [README.md:14-23]().

```mermaid
graph TB
    subgraph Analytical["SimAI-Analytical Mode"]
        direction TB
        A_Exec["./bin/SimAI_analytical"]
        A_Input1["Workload file<br/>(-w workload.txt)"]
        A_Input2["busbw.yaml<br/>(-busbw config)"]
        A_Params["-g GPUs<br/>-g_p_s GPUs per server<br/>-r result prefix"]
        
        A_Input1 --> A_Exec
        A_Input2 --> A_Exec
        A_Params --> A_Exec
        A_Exec --> A_Out["CSV results + optional visualization"]
    end
    
    subgraph Simulation["SimAI-Simulation Mode"]
        direction TB
        S_Exec["./bin/SimAI_simulator"]
        S_Input1["Workload file<br/>(-w workload.txt)"]
        S_Input2["Topology file<br/>(-n topology_dir)"]
        S_Input3["SimAI.conf<br/>(-c config)"]
        S_TopoGen["gen_Topo_Template.py<br/>Generates topology"]
        S_Env["Environment variables:<br/>AS_SEND_LAT<br/>AS_NVLS_ENABLE<br/>AS_PXN_ENABLE"]
        
        S_TopoGen --> S_Input2
        S_Input1 --> S_Exec
        S_Input2 --> S_Exec
        S_Input3 --> S_Exec
        S_Env --> S_Exec
        S_Exec --> S_Out["Detailed packet-level results"]
    end
    
    subgraph Physical["SimAI-Physical Mode"]
        direction TB
        P_Exec["./bin/SimAI_phynet"]
        P_MPI["mpirun wrapper"]
        P_Input1["Workload file<br/>(-w workload.txt)"]
        P_Input2["hostlist file<br/>(IP addresses)"]
        P_Params["-g GPUs<br/>-i gid_index"]
        
        P_MPI --> P_Exec
        P_Input1 --> P_Exec
        P_Input2 --> P_Exec
        P_Params --> P_Exec
        P_Exec --> P_Out["Physical RDMA traffic"]
    end
    
    User["User selects mode"] --> Analytical
    User --> Simulation
    User --> Physical
    
    Analytical -.->|"Speed: ~seconds"| Perf1["Trade-off:<br/>Fast but abstract"]
    Simulation -.->|"Speed: ~minutes/hours"| Perf2["Trade-off:<br/>Slow but accurate"]
    Physical -.->|"Speed: Real-time"| Perf3["Trade-off:<br/>Hardware required"]
```

**Mode Selection Guide:**

| Mode | When to Use | Key Code Entity | Configuration Required |
|------|-------------|-----------------|------------------------|
| **Analytical** | Parameter sweeps, quick design space exploration | `SimAI_analytical` | Workload + `busbw.yaml` |
| **Simulation** | Network protocol research, topology design, timing | `SimAI_simulator` | Workload + Topology + `SimAI.conf` |
| **Physical** | Hardware validation, NIC behavior study | `SimAI_phynet` | Workload + hostlist |
| **Inference** | Multi-request serving simulation, scheduling research | `vidur-alibabacloud` | Request config + AICB profiles |

Sources: [README.md:14-23](), [README.md:100-108](), [scripts/build.sh:7-9]()

## Core Input Artifacts

All SimAI modes require specific input files. Understanding these artifacts is essential before running your first simulation:

```mermaid
graph LR
    subgraph Workload["Workload Generation"]
        AICB["AICB tool<br/>(github.com/aliyun/aicb)"]
        Profile["Profile compute<br/>kernels on GPU"]
        WF["workload.txt<br/>Format: Layer specs<br/>with compute/comm"]
        
        AICB --> Profile
        Profile --> WF
    end
    
    subgraph ConfigAnalytical["Analytical Config"]
        BusBW["busbw.yaml<br/>Defines bandwidth per<br/>parallelism type:<br/>TP/DP/EP/PP"]
        BusBW --> Params1["Example:<br/>TP allreduce: 300GB/s<br/>DP allgather: 380GB/s"]
    end
    
    subgraph ConfigSimulation["Simulation Config"]
        TopoScript["gen_Topo_Template.py<br/>-topo Spectrum-X<br/>-g 128 -bw 400Gbps"]
        TopoDir["Topology directory<br/>Contains switch/link<br/>definitions"]
        ConfFile["SimAI.conf<br/>astra-sim-alibabacloud/<br/>inputs/config/SimAI.conf"]
        
        TopoScript --> TopoDir
    end
    
    WF --> Analytical["./bin/SimAI_analytical"]
    BusBW --> Analytical
    
    WF --> Simulation["./bin/SimAI_simulator"]
    TopoDir --> Simulation
    ConfFile --> Simulation
```

**Workload File Structure:**
A workload file contains header lines specifying parallelism (TP, DP, PP, EP) and per-layer specifications including compute time and communication operations (ALLREDUCE, ALLGATHER, etc.).

**Bus Bandwidth Configuration (`busbw.yaml`):**
Used in analytical mode to define the effective bandwidth for different collective operations under specific parallelism strategies [README.md:162-169]().

Sources: [README.md:159-169](), [README.md:171-179]()

## Common Command Patterns

### Analytical Mode Example
```bash
./bin/SimAI_analytical \
  -w example/workload_analytical.txt \
  -g 9216 \
  -g_p_s 8 \
  -r test- \
  -busbw example/busbw.yaml
```
Sources: [README.md:159-169]()

### Simulation Mode Example
```bash
# Generate topology
python3 ./astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py \
  -topo Spectrum-X -g 128 -gt A100 -bw 100Gbps -nvbw 2400Gbps

# Run simulation
AS_SEND_LAT=3 AS_NVLS_ENABLE=1 ./bin/SimAI_simulator \
  -t 16 \
  -w ./example/microAllReduce.txt \
  -n ./Spectrum-X_128g_8gps_100Gbps_A100 \
  -c astra-sim-alibabacloud/inputs/config/SimAI.conf
```
Sources: [README.md:171-179]()

## Initial Setup Checklist

| Step | Artifact | How to Obtain |
|------|----------|---------------|
| 1 | SimAI repository | `git clone https://github.com/aliyun/SimAI.git` |
| 2 | Submodules | `git submodule update --init --recursive` |
| 3 | Build artifacts | `./scripts/build.sh -c <mode>` |
| 4 | Workload file | Generate with [AICB](https://github.com/aliyun/aicb) or use examples |
| 5 | Mode-specific config | `busbw.yaml` (analytical) or topology (simulation) |

Sources: [README.md:142-157](), [scripts/build.sh:75-85]()

## Next Steps

1. **For detailed build instructions**, see [Installation and Building](#2.1)
2. **For hands-on step-by-step examples**, see [Quick Start Guide](#2.2)
3. **To understand mode selection trade-offs**, see [Simulation Modes](#3)
4. **To learn about workload creation**, see [Workload Specification](#8) and [AICB Integration](#10.1)
5. **For advanced multi-request inference**, see [Multi-Request Inference (SimAI 1.5)](#3.4)

---

# Page: Installation and Building

# Installation and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [astra-sim-alibabacloud/build/astra_ns3/build.sh](astra-sim-alibabacloud/build/astra_ns3/build.sh)
- [astra-sim-alibabacloud/build/simai_analytical/build.sh](astra-sim-alibabacloud/build/simai_analytical/build.sh)
- [astra-sim-alibabacloud/build/simai_phy/build.sh](astra-sim-alibabacloud/build/simai_phy/build.sh)
- [scripts/build.sh](scripts/build.sh)

</details>



This document covers the installation, configuration, and build procedures for SimAI. It explains how to clone the repository, initialize submodules, and compile the three primary operation modes: SimAI-Analytical, SimAI-Simulation (NS-3), and SimAI-Physical.

## Prerequisites

SimAI requires specific software dependencies depending on which simulation modes you intend to build.

### Base Requirements (All Modes)

| Requirement | Version | Notes |
|------------|---------|-------|
| **Operating System** | Ubuntu 20.04 | Successfully tested; other Linux distributions may work |
| **Compiler** | GCC/G++ 9.4.0 | Required for C++ compilation |
| **Python** | 3.8.10+ | Required for topology generation scripts |
| **Git** | Any recent version | Required for submodule management |

### Mode-Specific Requirements

| Mode | Additional Requirements | Purpose |
|------|------------------------|---------|
| **SimAI-Analytical** | None beyond base | Lightweight analytical simulation |
| **SimAI-Simulation (NS-3)** | Must **remove** ninja build system | NS-3 compilation conflicts with ninja |
| **SimAI-Physical** | `openmpi`, `openmpi-devel`, `libverbs` | RDMA traffic generation and MPI coordination |
| **Multi-Request Inference** | Docker, NVIDIA GPU (Hopper or Blackwell) | Hardware-accelerated libraries (DeepGEMM, FlashMLA) |

## Build System Overview

The SimAI build system uses a unified shell script `scripts/build.sh` that coordinates compilation across submodules. It provides three primary modes: `ns3`, `phy`, and `analytical` [scripts/build.sh:12-47]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        BuildCmd["Build Command"]
        SimMode["Simulation Mode"]
    end

    subgraph "Code Entity Space"
        BScript["scripts/build.sh"]
        AstraBuild["astra-sim-alibabacloud/build.sh"]
        AnaBuild["astra-sim-alibabacloud/build/simai_analytical/build.sh"]
        NS3Build["astra-sim-alibabacloud/build/astra_ns3/build.sh"]
        PhyBuild["astra-sim-alibabacloud/build/simai_phy/build.sh"]
    end

    BuildCmd -- "-c analytical" --> BScript
    BuildCmd -- "-c ns3" --> BScript
    BuildCmd -- "-c phy" --> BScript

    BScript -- "calls" --> AstraBuild
    
    AstraBuild -- "mode: analytical" --> AnaBuild
    AstraBuild -- "mode: ns3" --> NS3Build
    AstraBuild -- "mode: phy" --> PhyBuild
```
**Build Script Orchestration Diagram**
**Sources:** [scripts/build.sh:12-47](), [astra-sim-alibabacloud/build/simai_analytical/build.sh:26-30](), [astra-sim-alibabacloud/build/astra_ns3/build.sh:44-60]()

## Step-by-Step Installation

### Step 1: Clone Repository and Submodules

SimAI relies on several critical submodules defined in `.gitmodules`, including `SimCCL`, `aicb`, and `ns-3-alibabacloud` [.gitmodules:1-13]().

```bash
git clone https://github.com/aliyun/SimAI.git
cd ./SimAI/
git submodule update --init --recursive
git submodule update --remote
```

### Step 2: Build Desired Mode

The main build entry point is `scripts/build.sh`. It handles binary linking and directory setup [scripts/build.sh:74-85]().

#### Building SimAI-Analytical
Analytical mode uses bus bandwidth abstractions for fast estimation [astra-sim-alibabacloud/build/simai_analytical/build.sh:28]().

```bash
./scripts/build.sh -c analytical
```
This script performs the following:
1. Navigates to the core simulator directory [scripts/build.sh:42]().
2. Invokes the analytical build configuration [scripts/build.sh:43-44]().
3. Creates a symbolic link from the internal build path `SOURCE_ANA_BIN_DIR` to `bin/SimAI_analytical` [scripts/build.sh:8-45]().

#### Building SimAI-Simulation (NS-3)
This mode integrates the NS-3 network backend for packet-level accuracy.

```bash
./scripts/build.sh -c ns3
```
The build process for NS-3 is more complex:
1. It synchronizes the NS-3 source into the core simulator's backend interface directory [scripts/build.sh:21-22]().
2. It copies the `AstraSimNetwork.cc` frontend to the NS-3 scratch space [astra-sim-alibabacloud/build/astra_ns3/build.sh:50]().
3. It triggers the NS-3 build system (`./ns3 build`) [astra-sim-alibabacloud/build/astra_ns3/build.sh:57]().
4. It links the resulting binary to `bin/SimAI_simulator` [scripts/build.sh:26]().

#### Building SimAI-Physical
Physical mode is used for generating real RDMA traffic on clusters [astra-sim-alibabacloud/build/simai_phy/build.sh:30]().

```bash
./scripts/build.sh -c phy
```

## Directory Structure and Build Artifacts

After a successful build, the `bin/` directory contains the executable binaries, while the simulation core maintains internal build structures.

```mermaid
graph LR
    subgraph "Root Directory"
        BinDir["bin/"]
        ScriptDir["scripts/"]
        CoreDir["astra-sim-alibabacloud/"]
    end

    subgraph "Binaries (Code Entities)"
        AnaBin["SimAI_analytical"]
        SimBin["SimAI_simulator"]
        PhyBin["SimAI_phynet"]
    end

    subgraph "Internal Build Paths"
        AnaSrc["build/simai_analytical/build/simai_analytical/SimAI_analytical"]
        SimSrc["extern/network_backend/ns3-interface/simulation/build/scratch/ns3.36.1-AstraSimNetwork-debug"]
        PhySrc["build/simai_phy/build/simai_phynet/SimAI_phynet"]
    end

    AnaBin -- "symlink to" --> AnaSrc
    SimBin -- "symlink to" --> SimSrc
    PhyBin -- "symlink to" --> PhySrc
    
    BinDir --> AnaBin
    BinDir --> SimBin
    BinDir --> PhyBin
```
**Binary Mapping Diagram**
**Sources:** [scripts/build.sh:7-11](), [scripts/build.sh:26](), [scripts/build.sh:35](), [scripts/build.sh:45]()

## Build Configuration Options

The `scripts/build.sh` script supports several management flags [scripts/build.sh:75-85]():

| Flag | Argument | Function |
|------|----------|----------|
| `-c`, `--compile` | `ns3/phy/analytical` | Compiles the specified mode and creates symlinks |
| `-l`, `--clean` | `ns3/phy/analytical` | Removes build artifacts and symlinks [scripts/build.sh:49-72]|
| `-lr`, `--clean-result`| `ns3/phy/analytical` | Cleans build artifacts and previous simulation results |

### Internal Cleanup Functions
The build system implements granular cleanup via `cleanup_build` in `scripts/build.sh` [scripts/build.sh:49-72]() and `cleanup` in the component-specific scripts [astra-sim-alibabacloud/build/astra_ns3/build.sh:25-32]().

**Sources:** [scripts/build.sh:49-72](), [astra-sim-alibabacloud/build/astra_ns3/build.sh:25-32](), [astra-sim-alibabacloud/build/simai_analytical/build.sh:13-19]()

## Multi-Request Inference (SimAI 1.5)
Building for the inference mode (Vidur integration) typically involves Docker to manage the complex dependencies of the Blackwell/Hopper GPU kernels. The `vidur-alibabacloud` submodule must be initialized via the standard `git submodule` commands described above [.gitmodules:1-13]().

**Sources:** [.gitmodules:1-13](), [scripts/build.sh:1-11]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/workload/Workload.hh](astra-sim-alibabacloud/astra-sim/workload/Workload.hh)
- [docs/Tutorial.md](docs/Tutorial.md)
- [docs/images/Sim-phynet_finished.png](docs/images/Sim-phynet_finished.png)
- [docs/images/SimAI_Arc.png](docs/images/SimAI_Arc.png)
- [example/busbw.yaml](example/busbw.yaml)
- [example/microAllReduce.txt](example/microAllReduce.txt)
- [example/workload_analytical.txt](example/workload_analytical.txt)

</details>



This guide provides minimal working examples to run SimAI in its three primary operation modes: **SimAI-Analytical**, **SimAI-Simulation**, and **Multi-Request Inference**. Each example uses pre-configured files from the `example/` directory to demonstrate core functionality with minimal setup.

For installation and build instructions, see [Installation and Building](#2.1). For detailed explanations of each mode's capabilities and trade-offs, see [Simulation Modes](#3). For comprehensive parameter documentation, see [Configuration](#9).

## Prerequisites

Before running these examples, ensure you have:

1. Successfully built SimAI using the instructions in [Installation and Building](#2.1) [docs/Tutorial.md:40-57]().
2. Verified the following executables exist:
   - `./bin/SimAI_analytical` for analytical mode [docs/Tutorial.md:53]().
   - `./bin/SimAI_simulator` for simulation mode [docs/Tutorial.md:56]().
3. Confirmed the `example/` directory contains the required input files such as `workload_analytical.txt` and `busbw.yaml` [docs/Tutorial.md:62-73]().

**Sources:** [docs/Tutorial.md:31-57](), [docs/Tutorial.md:62-73]()

## Quick Start: SimAI-Analytical Mode

SimAI-Analytical provides the fastest simulation by abstracting network details using bus bandwidth specifications [docs/Tutorial.md:5-15](). This mode is ideal for rapid parameter exploration and initial performance estimates.

### Analytical Mode Workflow

The following diagram illustrates the data flow from configuration files to the simulation binary.

**Analytical Mode Data Flow**
```mermaid
flowchart LR
    Workload["example/workload_analytical.txt<br/>Layer specifications<br/>Parallelism config"]
    BusBW["example/busbw.yaml<br/>TP: 300GB/s<br/>DP: 380GB/s<br/>EP: 45GB/s"]
    Exec["./bin/SimAI_analytical"]
    Results["results/test-*<br/>CSV performance data<br/>Per-layer timing"]
    
    Workload --> Exec
    BusBW --> Exec
    Exec --> Results
    
    subgraph "CLI Parameters"
        G["-g 9216<br/>Total GPUs"]
        GPS["-g_p_s 8<br/>GPUs per server"]
        R["-r test-<br/>Output prefix"]
    end
    
    G --> Exec
    GPS --> Exec
    R --> Exec
```
**Sources:** [docs/Tutorial.md:73-101](), [docs/Tutorial.md:105-112]()

### Basic Analytical Simulation Command

```bash
./bin/SimAI_analytical \
  -w example/workload_analytical.txt \
  -g 9216 \
  -g_p_s 8 \
  -r test- \
  -busbw example/busbw.yaml
```
[docs/Tutorial.md:99-101]()

**Parameter Breakdown:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `-w` | `example/workload_analytical.txt` | Specifies the path to the Workload File [docs/Tutorial.md:107](). |
| `-g` | `9216` | Specifies the simulation GPU scale [docs/Tutorial.md:108](). |
| `-g_p_s` | `8` | Specifies the Scale-up size (GPUs per server) [docs/Tutorial.md:109](). |
| `-r` | `test-` | Specifies the output file path and prefix [docs/Tutorial.md:110](). |
| `-busbw` | `example/busbw.yaml` | Specifies the path to the busbw file [docs/Tutorial.md:111](). |

### Understanding Workload Files

The workload file [example/workload_analytical.txt:1-10]() defines the model structure and parallelism:
- **Header line:** Specifies `model_parallel_NPU_group` (TP), `ep`, `pp`, `vpp`, and `all_gpus` [example/workload_analytical.txt:1]().
- **Layer count:** The second line indicates the total number of layers (e.g., 1789) [example/workload_analytical.txt:2]().
- **Layer entries:** Detailed entries for computation and communication (e.g., `ALLGATHER`, `REDUCESCATTER`) with associated data sizes [example/workload_analytical.txt:3-10]().

### Understanding Bus Bandwidth Files

The [example/busbw.yaml:1-18]() file defines effective bandwidth (GB/s) for collective operations in different parallelism domains:

```yaml
TP:
  allreduce,: 300      # AllReduce busbw 300GB/s in TP
  allgather,: 280
DP:
  allgather,: 380      # AllGather busbw 380GB/s in DP
EP:
  alltoall,: 80        # AlltoAll busbw 80GB/s in EP
PP:
  busbw: 47.5          # Pipeline Parallelism bandwidth
```
**Sources:** [example/busbw.yaml:1-18](), [docs/Tutorial.md:73-92]()

---

## Quick Start: SimAI-Simulation Mode (NS-3)

SimAI-Simulation provides high-fidelity network modeling using the ns-3 backend [docs/Tutorial.md:17-23](). It captures fine-grained communication behaviors during training.

### Simulation Mode Workflow

The diagram below maps the interaction between the topology generator, workload files, and the simulation engine.

**Simulation Mode Entity Mapping**
```mermaid
flowchart TB
    TopoGen["gen_Topo_Template.py<br/>(Topology Generator)"]
    TopoParams["-topo Spectrum-X<br/>-g 128<br/>-bw 100Gbps"]
    
    TopoGen --> TopoFile["Spectrum-X_128g_8gps_100Gbps_A100/<br/>(Topology Directory)"]
    TopoParams --> TopoGen
    
    Workload["example/microAllReduce.txt<br/>(Workload Class)"]
    Config["SimAI.conf<br/>(Simulation Config)"]
    
    TopoFile --> Simulator["./bin/SimAI_simulator"]
    Workload --> Simulator
    Config --> Simulator
    
    subgraph "Environment Variables"
        SendLat["AS_SEND_LAT=3<br/>(AstraNetworkAPI)"]
        NVLS["AS_NVLS_ENABLE=1<br/>(MockNcclGroup)"]
    end
    
    SendLat --> Simulator
    NVLS --> Simulator
    
    Simulator --> Output["results/*.csv<br/>(CSVWriter)"]
```
**Sources:** [docs/Tutorial.md:150-263](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:50-123]()

### Step 1: Generate Network Topology

Generate a topology directory defining the network structure:

```bash
python3 ./astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py \
  -topo Spectrum-X \
  -g 128 \
  -gt A100 \
  -bw 100Gbps \
  -nvbw 2400Gbps
```
[docs/Tutorial.md:150-160]()

### Step 2: Run Simulation

Execute the simulator with environment variables for packet latency and algorithm selection:

```bash
AS_SEND_LAT=3 AS_NVLS_ENABLE=1 ./bin/SimAI_simulator \
  -t 16 \
  -w ./example/microAllReduce.txt \
  -n ./Spectrum-X_128g_8gps_100Gbps_A100 \
  -c astra-sim-alibabacloud/inputs/config/SimAI.conf
```
[docs/Tutorial.md:171-179]()

### Understanding microAllReduce Workload

The [example/microAllReduce.txt:1-4]() file is a micro-benchmark for collective performance:
- It defines a `HYBRID_TRANSFORMER_FWD_IN_BCKWD` policy with 8 GPUs [example/microAllReduce.txt:1]().
- It contains two `ALLREDUCE` operations with message sizes of 16MB and 64MB [example/microAllReduce.txt:3-4]().

**Sources:** [example/microAllReduce.txt:1-4](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:34-48]()

---

## Quick Start: Multi-Request Inference Simulation

SimAI 1.5 introduces multi-request inference simulation, integrating request scheduling (Vidur) and compute profiling (AICB).

### Inference Mode Architecture

This diagram shows the relationship between the hardware-dependent profiling and the hardware-independent simulation engine.

**Inference System Architecture**
```mermaid
flowchart TB
    subgraph "Hardware (SM90/SM100)"
        AICB["AICB Profiler<br/>(Compute Kernels)"]
    end
    
    subgraph "Simulation Engine"
        Vidur["vidur-alibabacloud<br/>(Request Scheduler)"]
        AstraSim["astra-sim-alibabacloud<br/>(Sys Class)"]
    end
    
    ModelConfig["Model Parameters<br/>(DeepSeek/Qwen3)"] --> AICB
    ReqTrace["Request Distribution<br/>(Poisson/Trace)"] --> Vidur
    
    AICB --> |"Compute Latency"| AstraSim
    Vidur --> |"Batching Schedule"| AstraSim
    
    AstraSim --> Results["Per-request Latency<br/>System Throughput"]
```
**Sources:** [docs/Tutorial.md:31-33](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:105]()

### Step 1: Build Docker Image

Inference simulation requires specific GPU environments for kernel profiling:

```bash
docker build -t simai-inference:latest .
```
[docs/Tutorial.md:31-33]()

### Step 2: Run Inference Simulation

Launch the simulation with GPU access to allow AICB to profile kernels like DeepGEMM or FlashMLA:

```bash
docker run --gpus all -it --rm simai-inference:latest
```

### Hardware Requirements

- **GPU Architecture:** Requires NVIDIA Hopper (SM90) or Blackwell (SM100) for profiling [docs/Tutorial.md:33]().
- **Kernel Support:** Supports DeepSeek and Qwen3-MoE architectures using hardware-accelerated attention [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:105]().

---

## Command Comparison Table

| Aspect | Analytical | Simulation (NS-3) | Multi-Request Inference |
|--------|-----------|-------------------|-------------------------|
| **Executable** | `SimAI_analytical` | `SimAI_simulator` | Docker-based |
| **Network Model** | Bus Bandwidth [docs/Tutorial.md:5]() | NS-3 (Packet-level) [docs/Tutorial.md:17]() | Analytical/NS-3 |
| **Primary Goal** | Fast Scaling Analysis | Protocol/Topology Research | Serving Throughput |
| **Input File** | `busbw.yaml` | Topology Directory | Request Trace |

**Sources:** [docs/Tutorial.md:1-27](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:34-48]()

---

# Page: Simulation Modes

# Simulation Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Tutorial.md](docs/Tutorial.md)
- [docs/images/Sim-phynet_finished.png](docs/images/Sim-phynet_finished.png)

</details>



## Purpose and Scope

This page provides an overview of SimAI's primary operational modes: **SimAI-Analytical**, **SimAI-Simulation**, **SimAI-Physical**, and the recently introduced **Multi-Request Inference**. Each mode represents a different trade-off between simulation speed, accuracy, and resource requirements. This page explains the conceptual differences between modes, their use cases, and how they map to the underlying system architecture.

For detailed setup instructions, configuration parameters, and usage examples for each mode, see:
- [SimAI-Analytical Mode](#3.1) for rapid workload analysis with bus bandwidth abstraction.
- [SimAI-Simulation Mode (NS-3)](#3.2) for high-fidelity packet-level network simulation.
- [SimAI-Physical Mode](#3.3) for physical RDMA traffic generation on real hardware.
- [Multi-Request Inference (SimAI 1.5)](#3.4) for complex serving scenarios with request scheduling and GPU memory modeling.

**Sources**: [README.md:86-100](), [docs/Tutorial.md:1-29]()

## Overview

SimAI provides distinct operational modes that enable researchers to analyze distributed AI training and inference at different levels of fidelity. The modes share common components but differ in how they model network communication and compute tasks:

*   **SimAI-Analytical**: Abstracts network communication details using `busbw` (bus bandwidth) parameters to estimate collective operation latency. It is designed for rapid design space exploration and parameter tuning [docs/Tutorial.md:5-15]().
*   **SimAI-Simulation (NS-3)**: Provides full-stack, packet-level network simulation using `ns-3-alibabacloud` as the backend. It models detailed network behavior including topology, congestion, and protocols [docs/Tutorial.md:17-25]().
*   **SimAI-Physical**: Generates real RDMA traffic on physical CPU clusters. This mode produces ground-truth measurements of network behavior under NCCL-like communication patterns [docs/Tutorial.md:27-28]().
*   **Multi-Request Inference**: A specialized mode introduced in SimAI 1.5 that integrates `vidur-alibabacloud` for request scheduling and models prefill/decode separation [README.md:19-25]().

**Sources**: [README.md:86-108](), [docs/Tutorial.md:1-29]()

## Mode Comparison

The following table summarizes the key characteristics of the primary simulation modes:

| Characteristic | SimAI-Analytical | SimAI-Simulation | SimAI-Physical |
| :--- | :--- | :--- | :--- |
| **Execution Time** | Minutes | Hours | Real-time |
| **Network Modeling** | Abstract (busbw) | Packet-level (NS-3) | Physical hardware |
| **Primary Use Case** | Design space exploration | Protocol/topology research | Validation/ground truth |
| **Hardware Requirements** | Any server | Any server | CPU cluster with RDMA |
| **Configuration Input** | `busbw.yaml` | Network topology file | `hostlist` (IP addresses) |
| **Binary Executable** | `./bin/SimAI_analytical` | `./bin/SimAI_simulator` | `./bin/SimAI_phynet` |
| **Build Command** | `-c analytical` | `-c ns3` | `-c phy` |

**Sources**: [README.md:78-80](), [docs/Tutorial.md:52-57](), [docs/Tutorial.md:99-112]()

## Architecture Mapping

The operational modes map to different implementations of the network abstraction layer. The core simulation engine remains consistent while the network backend is swapped.

### Mode to Code Entity Association

The following diagram bridges the high-level modes to the specific code entities and binaries that implement them.

Title: Mode to Code Mapping
```mermaid
graph TB
    subgraph "Execution Binaries"
        BinA["./bin/SimAI_analytical"]
        BinS["./bin/SimAI_simulator"]
        BinP["./bin/SimAI_phynet"]
    end

    subgraph "astra-sim-alibabacloud Backend Classes"
        NetA["AnalyticalNetwork"]
        NetS["ASTRASimNetwork"]
        NetP["PhysicalNetwork"]
    end

    subgraph "External Components"
        NS3["ns-3-alibabacloud"]
        Vidur["vidur-alibabacloud"]
        RDMA["libverbs / MPI"]
    end

    BinA --> NetA
    BinS --> NetS
    BinP --> NetP

    NetS --- NS3
    NetP --- RDMA
    
    %% Inference mode integration
    BinS -.-> Vidur
```

**Key Code Entities**:
*   **Analytical Mode**: Compiled via `./scripts/build.sh -c analytical` [docs/Tutorial.md:53](). It uses the `busbw.yaml` file to estimate communication time [docs/Tutorial.md:71-75]().
*   **Simulation Mode**: Compiled via `./scripts/build.sh -c ns3` [docs/Tutorial.md:56](). It links with the `ns-3-alibabacloud` repository for packet-level detail [README.md:106]().
*   **Physical Mode**: Uses the `SimAI_phynet` binary and requires an MPI environment [docs/Tutorial.md:333-356]().

**Sources**: [README.md:103-108](), [docs/Tutorial.md:52-57](), [docs/Tutorial.md:333-356]()

## Mode Selection Decision Tree

Title: Simulation Mode Selection
```mermaid
graph TD
    Start["Select Simulation Mode"]
    
    Q1{"Need ground truth<br/>on real NICs?"}
    Q2{"Simulating serving<br/>with multiple requests?"}
    Q3{"Need packet-level<br/>congestion analysis?"}
    
    Physical["SimAI-Physical<br/>(Physical Mode)"]
    Inference["Multi-Request Inference<br/>(SimAI 1.5+)"]
    Simulation["SimAI-Simulation<br/>(NS-3 Mode)"]
    Analytical["SimAI-Analytical<br/>(Analytical Mode)"]
    
    Start --> Q1
    Q1 -- "Yes" --> Physical
    Q1 -- "No" --> Q2
    Q2 -- "Yes" --> Inference
    Q2 -- "No" --> Q3
    Q3 -- "Yes" --> Simulation
    Q3 -- "No" --> Analytical
```

**Decision Criteria**:
*   **SimAI-Analytical**: Use for optimizing TP/EP/PP parameters and scale-up/out bandwidth selection where speed is critical [docs/Tutorial.md:5-13]().
*   **SimAI-Simulation**: Use for collective communication algorithm research and novel network architecture design [docs/Tutorial.md:17-23]().
*   **Multi-Request Inference**: Use for modeling modern LLMs (DeepSeek, Qwen3) with prefill/decode separation and KV cache modeling [README.md:14-25]().

**Sources**: [README.md:14-25](), [docs/Tutorial.md:5-23]()

## Build System and Mode Selection

The compilation process determines which network backend is linked into the final executable. The build script `scripts/build.sh` uses the `-c` flag to select the mode.

**Build Commands**:
```bash
# Analytical mode
./scripts/build.sh -c analytical

# Simulation mode (NS-3)
./scripts/build.sh -c ns3

# Physical mode (Requires MPI environment)
./scripts/build.sh -c phy
```

For Physical mode, users must also export environment variables such as `MPI_INCLUDE_PATH` and `MPI_BIN_PATH` before building [docs/Tutorial.md:333-356]().

**Sources**: [docs/Tutorial.md:52-57](), [docs/Tutorial.md:333-356]()

## Runtime Configuration

Each mode requires specific input files and environment variables to control its behavior.

| Mode | Key Input File | Primary CLI Argument | Environment Variables |
| :--- | :--- | :--- | :--- |
| **Analytical** | `busbw.yaml` | `-busbw` | `AS_LOG_LEVEL` |
| **Simulation** | Network Topology | `-n` (topology dir) | `AS_SEND_LAT`, `AS_NVLS_ENABLE` |
| **Physical** | `hostlist` | `hostlist` (positional) | `AS_LOG_LEVEL` |
| **Inference** | `vidur_config.yaml` | `-vidur_config` | GPU specific flags |

**Sources**: [docs/Tutorial.md:99-112](), [docs/Tutorial.md:250-256](), [docs/Tutorial.md:347-356]()

---

# Page: SimAI-Analytical Mode

# SimAI-Analytical Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/network_frontend/analytical/AnaSim.h](astra-sim-alibabacloud/astra-sim/network_frontend/analytical/AnaSim.h)
- [astra-sim-alibabacloud/astra-sim/network_frontend/analytical/AnalyticalAstra.cc](astra-sim-alibabacloud/astra-sim/network_frontend/analytical/AnalyticalAstra.cc)
- [astra-sim-alibabacloud/astra-sim/system/calbusbw.cc](astra-sim-alibabacloud/astra-sim/system/calbusbw.cc)
- [astra-sim-alibabacloud/astra-sim/system/calbusbw.h](astra-sim-alibabacloud/astra-sim/system/calbusbw.h)
- [astra-sim-alibabacloud/inputs/ratio/ata_ratio.csv](astra-sim-alibabacloud/inputs/ratio/ata_ratio.csv)
- [docs/Tutorial.md](docs/Tutorial.md)
- [docs/images/Sim-phynet_finished.png](docs/images/Sim-phynet_finished.png)

</details>



## Purpose and Scope

SimAI-Analytical Mode provides fast, low-fidelity simulation of AI training and inference workloads by abstracting network communication details using bus bandwidth parameters. This mode sacrifices detailed network modeling for execution speed, enabling rapid exploration of parallelism strategies, model architectures, and bandwidth requirements without requiring detailed network topology specifications.

This page covers the operational aspects of Analytical Mode, including its architecture, configuration, execution, and output analysis. It also describes the automated bus bandwidth calculation features.

Sources: [docs/Tutorial.md:5-15](), [astra-sim-alibabacloud/astra-sim/network_frontend/analytical/AnalyticalAstra.cc:1-142]()

---

## Overview

### What is Analytical Mode?

Analytical Mode estimates end-to-end training or inference iteration time by modeling:
- **Compute time**: Direct timing from workload specification.
- **Communication time**: Estimated using bus bandwidth abstraction instead of detailed packet-level network simulation.

This approach enables simulation execution in seconds, making it suitable for parameter sweeps and design space exploration.

### When to Use Analytical Mode

| Use Case | Description |
|----------|-------------|
| **Performance Analysis** | Compare completion times across different models (e.g., studying the impact of Expert numbers on MoE model training performance). |
| **Parallel Parameter Optimization** | Balance and optimize TP/EP/PP parameters to analyze end-to-end timing effects. |
| **Scale-up Exploration** | Investigate parallel parameter performance across different scale-up domains. |
| **Scale-out Bandwidth Selection** | Research cost-effective bandwidth configurations for various GPU performances. |

Sources: [docs/Tutorial.md:5-15](), [docs/Tutorial.md:59-60]()

---

## Architecture and Components

### Analytical Mode System Architecture

```mermaid
graph TB
    subgraph Input["Input Layer"]
        Workload["Workload File<br/>(from AICB)"]
        BusBW["busbw.yaml<br/>Bus Bandwidth Config"]
        CLI["Command-Line Parameters"]
    end
    
    subgraph Entry["Entry Point"]
        Main["AnalyticalAstra.cc::main()"]
        Parse["UserParam::parse()"]
    end
    
    subgraph Core["Core Components"]
        UserParam["UserParam (Singleton)"]
        AnaNet["AnalyticalNetWork"]
        Sys["AstraSim::Sys"]
        AnaSim["AnaSim"]
    end
    
    subgraph Execution["Execution Flow"]
        Fire["Workload::fire()"]
        Run["AnaSim::Run()"]
        Stop["AnaSim::Stop()"]
    end
    
    subgraph Output["Output Layer"]
        CSV["CSV Results"]
        Visual["Visualization Files"]
    end
    
    Workload --> Main
    BusBW --> Main
    CLI --> Parse
    Parse --> UserParam
    
    Main --> UserParam
    Main --> AnaNet
    Main --> Sys
    Main --> AnaSim
    
    Sys --> Fire
    Fire --> Run
    Run --> Stop
    Stop --> CSV
    Stop --> Visual
```

**Diagram: Analytical Mode Component Flow**

Sources: [astra-sim-alibabacloud/astra-sim/network_frontend/analytical/AnalyticalAstra.cc:68-141](), [astra-sim-alibabacloud/astra-sim/network_frontend/analytical/AnaSim.h:34-48]()

### Key Code Entities

| Code Entity | File Path | Role |
|-------------|-----------|------|
| `main()` | [astra-sim-alibabacloud/astra-sim/network_frontend/analytical/AnalyticalAstra.cc:68-141]() | Entry point for SimAI_analytical binary. |
| `AnaSim` | [astra-sim-alibabacloud/astra-sim/network_frontend/analytical/AnaSim.h:34-48]() | Static simulation engine for analytical mode, manages `tick` and `call_list`. |
| `AnalyticalNetWork` | [astra-sim-alibabacloud/astra-sim/network_frontend/analytical/AnalyticalAstra.cc:105]() | Minimal network implementation for analytical abstraction. |
| `UserParam` | [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:66-98]() | Singleton class for parsing and storing all CLI parameters. |
| `cal_busbw` | [astra-sim-alibabacloud/astra-sim/system/calbusbw.h:46]() | Function to calculate bus bandwidth based on hardware specs. |

Sources: [astra-sim-alibabacloud/astra-sim/network_frontend/analytical/AnalyticalAstra.cc:1-142](), [astra-sim-alibabacloud/astra-sim/system/calbusbw.h:1-50]()

---

## Configuration

### Command-Line Parameters

The `SimAI_analytical` binary accepts the following parameters:

#### Required Parameters

| Parameter | Long Form | Description |
|-----------|-----------|-------------|
| `-w` | `--workload` | Specifies the path to the Workload File. |
| `-g` | `--gpus` | Specifies the simulation GPU scale. |
| `-g_p_s` | `--gpus-per-server` | Specifies the Scale-up size (GPUs per node). |
| `-r` | `--result` | Specifies the output file path and prefix. |
| `-busbw` | `--bus-bandwidth` | Specifies the path to the busbw file. |

#### Optional Parameters

| Parameter | Long Form | Description | Default |
|-----------|-----------|-------------|---------|
| `-v` | `--visual` | Specifies whether to generate visualization files. | 0 |
| `-dp_o` | `--dp-overlap-ratio` | Data Parallel overlap ratio [0.0-1.0]. | 0.0 |
| `-tp_o` | `--tp-overlap-ratio` | Tensor Parallel overlap ratio [0.0-1.0]. | 0.0 |
| `-ep_o` | `--ep-overlap-ratio` | Expert Parallel overlap ratio [0.0-1.0]. | 0.0 |
| `-pp_o` | `--pp-overlap-ratio` | Pipeline Parallel overlap ratio [0.0-1.0]. | 0.0 |

Sources: [docs/Tutorial.md:103-131](), [astra-sim-alibabacloud/astra-sim/network_frontend/analytical/AnalyticalAstra.cc:68-141]()

### Bus Bandwidth Configuration (busbw.yaml)

Users can manually specify bus bandwidth for collective operations across different parallelism groups.

```yaml
test
TP:
  allreduce,: 300      # AllReduce busbw 300GB/s in TP
  allgather,: 280
  reducescatter,: 280
  alltoall,: 230
DP:
  allreduce,: null
  allgather,: 380      # AllGather busbw 380GB/s in DP
  reducescatter,: 380
  alltoall,: null
EP:
  allreduce,: null
  allgather,: 45       # AllGather busbw 45GB/s in DP_EP
  reducescatter,: 45
  alltoall,: 80        # AlltoAll busbw 80GB/s in EP
```

Sources: [docs/Tutorial.md:73-92]()

---

## Automated Bus Bandwidth Calculation

SimAI includes a logic engine to calculate effective bus bandwidth based on GPU and NIC hardware specifications.

### Hardware Constants

The system uses predefined bandwidth constants for various hardware generations:

| Hardware | Constant | Value |
|----------|----------|-------|
| SM80 (A100) NVLink | `SM80_NVLINK_BW` | 20.0 GB/s per lane |
| SM90 (H100) NVLink | `SM90_NVLINK_BW` | 20.6 GB/s per lane |
| CX6 NIC | `CX6_BW` | 23.5 GB/s |
| CX7 NIC | `CX7_BW` | 48.5 GB/s |
| H100 NVLS | `H100_NVLS_BW` | 475.0 GB/s |

Sources: [astra-sim-alibabacloud/astra-sim/system/calbusbw.h:4-21]()

### Calculation Logic

The `calculateBusBw` function determines the effective bandwidth by comparing intra-node (NVLink) and inter-node (NIC) capabilities.

```mermaid
graph TD
    Start["calculateBusBw()"] --> GetNV["getNvlinkBw(GPUType)"]
    Start --> GetNIC["getNicBw(NicType)"]
    
    GetNV --> Comp["Compare Intra vs Inter"]
    GetNIC --> Comp
    
    Comp --> Ring["calcRingBusBw()"]
    Comp --> Tree["calcTreeBusBw()"]
    Comp --> NVLS["calcNVLSBusBw()"]
    
    Ring --> Result["BusBwResult"]
    Tree --> Result
    NVLS --> Result
```

**Diagram: Bus Bandwidth Calculation Logic**

Key functions in this process include:
- `getNvlinkBw(GPUType node_type)`: Returns aggregate NVLink bandwidth based on GPU model [astra-sim-alibabacloud/astra-sim/system/calbusbw.cc:15-31]().
- `calcTreeBusBw(...)`: Calculates bandwidth for tree-based collective algorithms [astra-sim-alibabacloud/astra-sim/system/calbusbw.cc:49-67]().
- `calcNVLSBusBw(...)`: Calculates bandwidth for NVIDIA Link Steering (NVLS) hardware [astra-sim-alibabacloud/astra-sim/system/calbusbw.cc:69-89]().

Sources: [astra-sim-alibabacloud/astra-sim/system/calbusbw.cc:11-160]()

---

## Execution Flow

The `AnaSim` class provides the execution loop for the analytical mode. Unlike the NS-3 simulation, this loop advances time based on `CallTask` objects scheduled in a queue.

### Simulation Loop

1. **Fire Workload**: The `Sys` instance triggers the `Workload::fire()` method [astra-sim-alibabacloud/astra-sim/network_frontend/analytical/AnalyticalAstra.cc:134]().
2. **Schedule Events**: Events (compute completion, communication completion) are scheduled via `AnaSim::Schedule` [astra-sim-alibabacloud/astra-sim/network_frontend/analytical/AnaSim.h:42-45]().
3. **Run Loop**: `AnaSim::Run()` processes the `call_list` queue, updating the simulation `tick` to the time of each task [astra-sim-alibabacloud/astra-sim/network_frontend/analytical/AnaSim.h:34-48]().

### Result Output

The simulation generates a CSV file with two primary sections:
- **Summary Row**: Contains total exposure time and absolute communication times/percentages for TP, DP, EP, and PP groups [docs/Tutorial.md:137-142]().
- **Layer Details**: Provides per-layer compute time, communication time, and overlap status [docs/Tutorial.md:143-149]().

Sources: [astra-sim-alibabacloud/astra-sim/network_frontend/analytical/AnalyticalAstra.cc:134-141](), [docs/Tutorial.md:133-149]()

---

# Page: SimAI-Simulation Mode (NS-3)

# SimAI-Simulation Mode (NS-3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h](astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc](astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc)
- [docs/Tutorial.md](docs/Tutorial.md)
- [docs/images/Sim-phynet_finished.png](docs/images/Sim-phynet_finished.png)

</details>



## Purpose and Scope

SimAI-Simulation Mode provides full-stack, high-fidelity simulation of AI training workloads using packet-level network modeling through the ns-3 discrete event simulator. This mode enables detailed analysis of network behaviors, protocols, and collective communication algorithms during large-scale LLM training. [docs/Tutorial.md:17-26]()

Unlike SimAI-Analytical mode which abstracts network details using bus bandwidth, this mode simulates every packet transmission, achieving high accuracy at the cost of longer simulation time. [docs/Tutorial.md:5-25]()

## Architecture Overview

SimAI-Simulation Mode couples the `astra-sim-alibabacloud` simulation engine with the `ns-3-alibabacloud` network simulator through a well-defined frontend interface. The system translates high-level collective operations into point-to-point flows that ns-3 simulates at the packet level. [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:63-133]()

### System Components and Data Flow

```mermaid
graph TB
    subgraph User["User Input"]
        Workload["Workload File<br/>(from AICB)"]
        Topo["Network Topology<br/>(gen_Topo_Template.py)"]
        Config["SimAI.conf<br/>(protocol params)"]
    end
    
    subgraph AstraSim["astra-sim-alibabacloud"]
        Sys["Sys.cc<br/>System Coordinator"]
        MockNccl["MockNcclGroup.cc<br/>Flow Model Generator"]
        Layer["Layer.cc<br/>Compute + Comm"]
    end
    
    subgraph Frontend["NS-3 Frontend"]
        AstraNet["ASTRASimNetwork<br/>(AstraSimNetwork.cc)"]
        Entry["entry.h<br/>NS-3 Integration"]
    end
    
    subgraph NS3["ns-3-alibabacloud"]
        RdmaDriver["RdmaDriver<br/>RDMA Protocol"]
        Switch["SwitchNode<br/>Packet Routing"]
        QueuePair["RdmaQueuePair<br/>Connection Mgmt"]
    end
    
    subgraph Callbacks["Callback Handlers"]
        SendFinish["is_sending_finished()<br/>Sender notification"]
        RecvFinish["is_receive_finished()<br/>Receiver notification"]
    end
    
    Workload --> Sys
    Topo --> Entry
    Config --> Entry
    
    Sys --> Layer
    Layer --> MockNccl
    MockNccl --> AstraNet
    
    AstraNet -->|"sim_send()<br/>sim_recv()"| Entry
    Entry -->|"SendFlow()"| RdmaDriver
    
    RdmaDriver --> Switch
    Switch --> QueuePair
    
    QueuePair -->|"Flow complete"| RecvFinish
    RdmaDriver -->|"Send complete"| SendFinish
    
    SendFinish --> AstraNet
    RecvFinish --> AstraNet
    
    AstraNet -->|"Callbacks"| Layer
```

**Sources:** [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:107-211](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:75-105](), [docs/Tutorial.md:17-25]()

### Key Code Entities

| Component | Code Entity | Purpose |
|-----------|-----------|---------|
| Frontend Interface | `ASTRASimNetwork` | Implements `AstraNetworkAPI` for NS-3 backend [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:63-71]() |
| Send Operation | `sim_send()` | Issues send request, invokes `SendFlow` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:107-133]() |
| Receive Operation | `sim_recv()` | Registers receive handler, matches with incoming packets [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:134-211]() |
| Flow Initiation | `SendFlow()` | Creates RDMA queue pairs in NS-3 using `RdmaClientHelper` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:107-164]() |
| Send Completion | `is_sending_finished()` | Tracks when all chunks of a flow have been sent [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:75-87]() |
| Receive Completion | `is_receive_finished()` | Tracks when all chunks of a flow have been received [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:89-105]() |

**Sources:** [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:63-211](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:75-164]()

## NS-3 Network Backend Integration

The integration between astra-sim and ns-3 operates through the `ASTRASimNetwork` class. This frontend translates simulation-level communication operations into NS-3 packet-level events.

### Communication Flow Lifecycle

```mermaid
sequenceDiagram
    participant Layer as "Layer.cc"
    participant AstraNet as "ASTRASimNetwork"
    participant Entry as "entry.h"
    participant NS3 as "NS-3 RdmaDriver"
    
    Note over Layer,NS3: Send Operation
    Layer->>AstraNet: sim_send(dst, count, tag)
    AstraNet->>AstraNet: Store in sentHash
    AstraNet->>Entry: SendFlow(src, dst, count)
    Entry->>NS3: RdmaClientHelper.Install()
    
    Note over Layer,NS3: Receive Registration
    Layer->>AstraNet: sim_recv(src, count, tag)
    AstraNet->>AstraNet: Store in expeRecvHash
    
    Note over Layer,NS3: Completion
    NS3->>Entry: qp_finish() / send_finish()
    Entry->>Entry: is_receive_finished()
    Entry->>AstraNet: Match with expeRecvHash
    AstraNet->>Layer: msg_handler callback
```

**Sources:** [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:107-211](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:107-164]()

### Flow Tracking and Synchronization

SimAI-Simulation uses hash maps to track flow state across the simulation boundary:

| Data Structure | Purpose | Key Format |
|----------------|---------|-----------|
| `sentHash` | Track pending send operations | `(tag, (src, dst))` → `task1` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:69]() |
| `expeRecvHash` | Track expected receives | `(tag, (src, dst))` → `task1` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:67]() |
| `recvHash` | Track early-arrived data counts | `(tag, (src, dst))` → `uint64_t` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:68]() |
| `sender_src_port_map` | Map NS-3 port to flow metadata | `(port, (src, dst))` → `ncclFlowTag` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:57]() |
| `waiting_to_sent_callback` | Count outstanding send chunks | `(tag_id, (src, dst))` → `int` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:71]() |
| `waiting_to_notify_receiver` | Count outstanding receive chunks | `(tag_id, (src, dst))` → `int` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:72]() |

**Sources:** [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:54-74]()

## Advanced Features: NVLS and Collective Algorithms

SimAI-Simulation provides detailed modeling of hardware-accelerated collectives like NVLS (NVLink Switch). [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:104-158]()

### NVLS Implementation

The NVLS algorithm is implemented in `MockNcclGroup.cc` and enabled via environment variables. It leverages a tree-based reduction through the NVSwitch. [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:26-45]()

```mermaid
graph TB
    subgraph NVLS_Logic["MockNcclGroup::generatenvlschannels"]
        GPU0["GPU 0"]
        GPU1["GPU 1"]
        GPU7["GPU 7"]
        NVS["NVSwitch (Logical Aggregator)"]
        
        GPU0 --"Upload"--> NVS
        GPU1 --"Upload"--> NVS
        GPU7 --"Upload"--> NVS
        
        NVS --"Broadcast"--> GPU0
        NVS --"Broadcast"--> GPU1
        NVS --"Broadcast"--> GPU7
    end
```

**Sources:** [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:132-158](), [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:110-111]()

## Configuration and Execution

### Running the Simulator

The simulation is executed via the compiled binary, requiring a workload and a network topology. [docs/Tutorial.md:53-56]()

```bash
# Example execution command
./bin/SimAI_simulator -w example/workload.txt -n topology_file -c SimAI.conf
```

### Key Environment Variables

| Variable | Description |
|----------|-------------|
| `AS_SEND_LAT` | Packet sending latency in nanoseconds (default 6000ns) [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:128-138]() |
| `NS3_MTP` | Enables Multi-Threaded Parallel simulation in NS-3 [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:123-125]() |

**Sources:** [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:128-138](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:123-125]()

## Multithreading and Performance

SimAI-Simulation supports multithreaded acceleration via `MtpInterface`. Explicit critical sections are used to ensure thread safety when accessing shared maps like `sender_src_port_map`. [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:117-124]()

```cpp
#ifdef NS3_MTP
MtpInterface::explicitCriticalSection cs;
#endif
sender_src_port_map[make_pair(port, make_pair(src, dst))] = request->flowTag;
#ifdef NS3_MTP
cs.ExitSection();
#endif
```

**Sources:** [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:117-124](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:137-139]()

---

# Page: SimAI-Physical Mode

# SimAI-Physical Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/network_frontend/phynet/SimAiMain.cc](astra-sim-alibabacloud/astra-sim/network_frontend/phynet/SimAiMain.cc)
- [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh](astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh)
- [astra-sim-alibabacloud/astra-sim/system/SimAiPhyCommon.hh](astra-sim-alibabacloud/astra-sim/system/SimAiPhyCommon.hh)
- [docs/Tutorial.md](docs/Tutorial.md)
- [docs/images/Sim-phynet_finished.png](docs/images/Sim-phynet_finished.png)

</details>



## Purpose and Scope

SimAI-Physical is the third operational mode in SimAI that generates actual RDMA network traffic on physical hardware to provide ground truth measurements for distributed training communication patterns. Unlike SimAI-Analytical which uses abstract bandwidth models, or SimAI-Simulation which provides packet-level simulation, Physical mode executes real network communication on actual hardware using MPI and RDMA protocols.

This mode is currently in beta (marked as TODO/Physical in some documentation) but provides the necessary backend for validating simulation results against real-world performance.

**Sources:** [docs/Tutorial.md:27-29](), [docs/Tutorial.md:330-331]()

---

## Overview

SimAI-Physical enables validation of simulation results against real hardware behavior by injecting actual network traffic patterns into physical clusters. This mode is particularly valuable for:

- **Ground Truth Validation**: Measuring actual communication performance to validate analytical and simulation mode predictions.
- **GPU-less Testing**: Running collective communication patterns on non-GPU clusters to test network infrastructure using CPU-driven RDMA.
- **Protocol Verification**: Verifying RDMA protocol behavior and congestion control mechanisms.
- **Hardware Characterization**: Measuring real bandwidth and latency characteristics for different network configurations.

Physical mode uses the same workload format as other SimAI modes, ensuring consistent experimental methodology across all three operational approaches.

**Sources:** [docs/Tutorial.md:330-331](), [docs/Tutorial.md:358-359]()

---

## Architecture and System Integration

The Physical mode integrates the core Astra-Sim simulation logic with a specialized network frontend that communicates with physical RDMA verbs.

```mermaid
graph TB
    subgraph WorkloadInput["Workload Input Layer"]
        AICB["AICB Generator"]
        WLFile["workload.txt<br/>Layer specifications"]
    end
    
    subgraph SimulationEngine["Simulation Engine (astra-sim-alibabacloud)"]
        Sys["Sys (Class)<br/>astra-sim/system/Sys.hh"]
        Workload["Workload (Class)<br/>astra-sim/system/Workload.hh"]
        MockNccl["MockNcclGroup (Class)<br/>Flow generation"]
    end
    
    subgraph PhysicalBackend["Physical Network Backend"]
        PhyNetwork["SimAiPhyNetWork (Class)<br/>network_frontend/phynet/SimAiPhyNetwork.h"]
        PhySimAi["PhyNetSim (Namespace)<br/>network_frontend/phynet/PhySimAi.h"]
        RDMALayer["FlowPhyRdma (Class)<br/>astra-sim/system/SimAiFlowModelRdma.hh"]
        Hardware["Physical NICs<br/>RoCEv2 Traffic"]
    end
    
    AICB --> WLFile
    WLFile --> Sys
    Sys --> Workload
    Sys --> MockNccl
    
    MockNccl --> PhyNetwork
    PhyNetwork --> RDMALayer
    RDMALayer --> Hardware
    
    subgraph EntryPoint["Execution Entry"]
        Main["SimAiMain.cc<br/>network_frontend/phynet/SimAiMain.cc"]
    end
    
    Main --> BootStrapNet["BootStrapNet()"]
    Main --> Sys
    Main --> PhySimAi
```

**Diagram: SimAI-Physical System Architecture**

The physical mode architecture consists of:
1. **SimAiMain.cc**: The entry point that initializes the environment, parses parameters, and triggers the simulation. [astra-sim-alibabacloud/astra-sim/network_frontend/phynet/SimAiMain.cc:112-174]()
2. **SimAiPhyNetWork**: The implementation of `AstraNetworkAPI` that bridges the simulation engine to the physical network. [astra-sim-alibabacloud/astra-sim/network_frontend/phynet/SimAiMain.cc:140-140]()
3. **FlowPhyRdma**: The low-level class handling `ibv_init` and RDMA verbs. [astra-sim-alibabacloud/astra-sim/network_frontend/phynet/SimAiMain.cc:123-124]()

**Sources:** [astra-sim-alibabacloud/astra-sim/network_frontend/phynet/SimAiMain.cc:1-174](), [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:94-151]()

---

## Network Backend Implementation

### AstraNetworkAPI Interface

SimAI-Physical implements the `AstraNetworkAPI` abstract interface. This interface provides a consistent abstraction layer for all network backends:

| Method | Purpose |
|--------|---------|
| `sim_init()` | Initialize the network backend. |
| `sim_send()` | Send a message with specified tag and callback. |
| `sim_recv()` | Receive a message with specified tag and callback. |
| `sim_comm_size()` | Get the communicator size. |
| `sim_comm_get_rank()` | Get the current rank. |
| `sim_finish()` | Finalize the simulation. |

The physical backend `SimAiPhyNetWork` implements these methods using RDMA operations.

**Sources:** [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:94-151](), [astra-sim-alibabacloud/astra-sim/network_frontend/phynet/SimAiMain.cc:140-140]()

---

## RDMA and MPI Integration

### Communication Protocol Stack

```mermaid
graph TB
    subgraph AppLayer["Application Layer"]
        CollectiveOp["Collective Operation"]
        ncclFlowTag["ncclFlowTag (Struct)<br/>AstraNetworkAPI.hh"]
    end
    
    subgraph TransportLayer["Transport Layer"]
        TransportData["TransportData (Struct)<br/>SimAiPhyCommon.hh"]
        sim_request["sim_request (Struct)<br/>AstraNetworkAPI.hh"]
    end
    
    subgraph RDMALayer["RDMA Layer (libverbs)"]
        ibv_init["ibv_init()<br/>SimAiMain.cc"]
        mr_info["mr_info (Struct)<br/>SimAiPhyCommon.hh"]
        FlowPhyRdma["FlowPhyRdma (Class)<br/>SimAiMain.cc"]
    end
    
    CollectiveOp --> ncclFlowTag
    ncclFlowTag --> TransportData
    TransportData --> sim_request
    
    sim_request --> FlowPhyRdma
    FlowPhyRdma --> ibv_init
    ibv_init --> mr_info
```

**Diagram: RDMA Protocol Stack and Code Entities**

### Key Data Structures

#### TransportData Structure
The `TransportData` structure encapsulates flow metadata for physical transmission. It maps simulation-level flow tags to physical RDMA parameters. [astra-sim-alibabacloud/astra-sim/system/SimAiPhyCommon.hh:55-90]()

```cpp
struct TransportData {
  int channel_id;           // NCCL channel identifier
  int chunk_id;             // Chunk within collective
  int sender_node;          // Source rank
  int receiver_node;        // Destination rank
  uint64_t flow_size;       // Bytes to transfer
  void* pQps;               // Pointer to Queue Pair
  int tag_id;               // MPI/Network tag
  bool nvls_on;             // NVLink-Switch status
};
```

#### Memory Region Information
The `mr_info` structure manages RDMA memory registration, providing the necessary keys for remote direct memory access. [astra-sim-alibabacloud/astra-sim/system/SimAiPhyCommon.hh:48-53]()

**Sources:** [astra-sim-alibabacloud/astra-sim/system/SimAiPhyCommon.hh:48-90](), [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:29-86]()

---

## Configuration and Constants

### RDMA Communication Constants
Physical mode defines several constants for RDMA operations in `SimAiPhyCommon.hh`:

| Constant | Value | Description |
|----------|-------|-------------|
| `TEST_IO_DEPTH` | 16 | Outstanding I/O operations depth. |
| `MAX_CHILD_FLOW_SIZE` | 20 | Maximum child flows per operation. |
| `NCCL_QPS_PER_PEER` | 1 | Queue pairs per peer connection. |
| `SEND_CHUNK_SIZE` | 1MB | Size of each send chunk (1024*1024). |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/SimAiPhyCommon.hh:41-46]()

### Hostlist and MPI Parameters
Physical mode uses MPI for bootstrapping. The number of ranks must match the number of physical NICs.

Example launch using `mpirun`:
```bash
mpirun -np 2 -host 33.255.199.130,33.255.199.129 ./bin/SimAI_phynet -g 2 -w ./workload.txt
```

**Sources:** [docs/Tutorial.md:383-385](), [astra-sim-alibabacloud/astra-sim/network_frontend/phynet/SimAiMain.cc:70-76]()

---

## Running Physical Mode Experiments

### SimAI_phynet CLI Parameters
The `SimAiMain.cc` file parses several key arguments:

| Parameter | Long Form | Description | Default |
|-----------|-----------|-------------|---------|
| `-w` | `--workloads` | Path to workload file | `microAllReduce.txt` |
| `-g` | `--gpus` | Number of GPUs/NICs | `8` |
| `-s` | `--comm_scale` | Communication scale factor | `1` |
| `-i` | `--gid_index` | RDMA GID index | `0` |

**Sources:** [astra-sim-alibabacloud/astra-sim/network_frontend/phynet/SimAiMain.cc:50-110]()

### Execution Flow
1. **BootStrapNet**: Initializes the MPI environment. [astra-sim-alibabacloud/astra-sim/network_frontend/phynet/SimAiMain.cc:113-113]()
2. **ibv_init**: Initializes RDMA verbs and GID index. [astra-sim-alibabacloud/astra-sim/network_frontend/phynet/SimAiMain.cc:124-124]()
3. **Sys Initialization**: Creates the core simulation engine instance. [astra-sim-alibabacloud/astra-sim/network_frontend/phynet/SimAiMain.cc:141-164]()
4. **PhyNetSim::Run**: Starts the physical traffic generation loop. [astra-sim-alibabacloud/astra-sim/network_frontend/phynet/SimAiMain.cc:168-168]()

**Sources:** [astra-sim-alibabacloud/astra-sim/network_frontend/phynet/SimAiMain.cc:112-174]()

---

## Limitations and Considerations

- **Hardware Dependency**: Requires RDMA-capable NICs and the `libverbs` library.
- **Scale**: Limited by the physical size of the available cluster.
- **Root Privileges**: Often requires `--allow-run-as-root` for MPI depending on the RDMA configuration.
- **Beta Status**: Some features like advanced overlap ratios or specific topology templates may still be under development for the physical backend.

**Sources:** [docs/Tutorial.md:333-334](), [docs/Tutorial.md:383-385]()

---

# Page: Multi-Request Inference (SimAI 1.5)

# Multi-Request Inference (SimAI 1.5)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vidur-alibabacloud/README.md](vidur-alibabacloud/README.md)
- [vidur-alibabacloud/README_CN.md](vidur-alibabacloud/README_CN.md)
- [vidur-alibabacloud/tests/test_tutorial_report_cn.md](vidur-alibabacloud/tests/test_tutorial_report_cn.md)

</details>



## Purpose and Scope

This document describes SimAI 1.5's multi-request inference simulation capability, which enables end-to-end simulation of production-like LLM serving workloads. This feature simulates multiple concurrent inference requests with realistic scheduling, batching, and resource contention, providing detailed performance metrics for serving system analysis.

**Scope**: This page covers the `vidur-alibabacloud` integration, request scheduling mechanisms, prefill/decode workload profiling, hardware requirements, and configuration for multi-request inference simulations. 

---

## Overview

SimAI 1.5 introduces the most complex usage pattern (Scenario 7) that combines all SimAI components to simulate realistic inference serving environments. Unlike training simulations that model a single fixed workload, multi-request inference must handle:

- **Concurrent Request Arrival**: Multiple requests arrive dynamically over time following realistic distributions (Poisson, uniform, or trace-based). [vidur-alibabacloud/tests/test_tutorial_report_cn.md:97-102]()
- **Request Scheduling**: Decisions about which requests to process and in what order. [vidur-alibabacloud/README.md:105-106]()
- **Dynamic Batching**: Grouping requests to maximize throughput while meeting latency constraints. [vidur-alibabacloud/README.md:48-55]()
- **Prefill–Decode (PD) Disaggregation**: Running the prefill and decode stages on different nodes to allow elastic resource allocation and performance isolation. [vidur-alibabacloud/README.md:33-35]()
- **Resource Contention**: Competition between requests for compute, memory (KV Cache), and network resources. [vidur-alibabacloud/README.md:59-75]()

This capability enables evaluation of:
- **TTFT**: Time to First Token. [vidur-alibabacloud/README.md:50]()
- **TBT / TPOT**: Time Between Tokens / Time Per Output Token. [vidur-alibabacloud/README.md:51]()
- **End-to-end latency** and **Communication cost**. [vidur-alibabacloud/README.md:52-53]()

Sources: [vidur-alibabacloud/README.md:10-55](), [vidur-alibabacloud/tests/test_tutorial_report_cn.md:97-106]()

---

## Architecture and Component Roles

Multi-request inference simulation orchestrates four major components in a coordinated pipeline:

```mermaid
graph TB
    subgraph Input["Input Configuration"]
        ReqConfig["Request Configuration<br/>- QPS<br/>- Num Requests<br/>- Trace files"]
        ModelConfig["Model Configuration<br/>- DeepSeek-671B<br/>- Qwen3-MoE-235B<br/>- Llama-3-8B"]
        SimConfig["Parallelism Config<br/>- TP / PP / DP / EP<br/>- PD Node Ratio"]
    end
    
    subgraph Vidur["vidur-alibabacloud<br/>(Scheduler Component)"]
        ReqGen["Request Generator<br/>vidur/request_generator"]
        GlobalSched["Global Scheduler<br/>SplitWise / LOR"]
        ReplicaSched["Replica Scheduler<br/>Sarathi / SplitWise"]
    end
    
    subgraph AICB["AICB/AIOB<br/>(Profiling Component)"]
        Predictor["Execution Time Predictor<br/>vidur/execution_time_predictor"]
        WorkloadGen["Workload Generator<br/>data/aicb_workload"]
    end
    
    subgraph AstraSim["astra-sim-alibabacloud<br/>(Simulation Engine)"]
        CompSim["Compute Simulation<br/>Layer execution"]
        CommSim["Collective Comm<br/>NVLink / RDMA / P2P"]
    end
    
    subgraph Hardware["Hardware Modeling"]
        MemPlan["MemoryPlanner.py<br/>KV Cache Capacity"]
        ParamCount["ParamCounter.py<br/>FP8/FP16 Memory"]
    end
    
    ReqConfig --> ReqGen
    ModelConfig --> ParamCount
    SimConfig --> GlobalSched
    
    ReqGen --> GlobalSched
    GlobalSched --> ReplicaSched
    ReplicaSched --> Predictor
    
    Predictor --> CompSim
    Predictor --> CommSim
    
    ParamCount --> MemPlan
    MemPlan --> ReplicaSched
    
    CommSim --> Output["Output Metrics<br/>request_metrics.csv<br/>batch_metrics.csv"]
```

**Component Responsibilities**:

| Component | Role | Key File/Class |
|-----------|------|---------------|
| `vidur-alibabacloud` | Request lifecycle & PD management | `vidur/main.py` [vidur-alibabacloud/tests/test_tutorial_report_cn.md:92]() |
| `ParamCounter` | GPU memory & weight estimation | `vidur/utils/param_counter.py` [vidur-alibabacloud/README.md:73]() |
| `MemoryPlanner` | KV cache capacity & OOM detection | `vidur/scheduler/utils/memory_planner.py` [vidur-alibabacloud/README.md:74]() |
| `Execution Predictor` | Time estimation backend (AICB/Native) | `vidur/execution_time_predictor` [vidur-alibabacloud/README.md:43-47]() |
| `Replica` | Per-request KV cache tracking | `vidur/entities/replica.py` [vidur-alibabacloud/README.md:75]() |

Sources: [vidur-alibabacloud/README.md:32-75](), [vidur-alibabacloud/tests/test_tutorial_report_cn.md:121]()

---

## Prefill–Decode (PD) Disaggregation

A key feature of SimAI 1.5 is the ability to simulate PD disaggregation, which separates the resource-heavy prefill phase from the latency-sensitive decode phase.

### Configuration Parameters
- `--replica_config_pd_node_ratio`: Sets the ratio of prefill nodes to total nodes (e.g., 0.5 means 50% prefill, 50% decode). [vidur-alibabacloud/tests/test_tutorial_report_cn.md:104]()
- `--replica_config_pd_p2p_comm_bandwidth`: Bandwidth for transferring KV cache between prefill and decode replicas. [vidur-alibabacloud/tests/test_tutorial_report_cn.md:93]()
- `--global_scheduler_config_type split_wise`: Enables the `split_wise` global scheduling policy for PD disaggregation. [vidur-alibabacloud/tests/test_tutorial_report_cn.md:105]()

### PD Simulation Logic
The simulation tracks separate world sizes for each phase:
- `prefill_world_size`: Derived from total replicas and PD ratio. [vidur-alibabacloud/tests/test_tutorial_report_cn.md:73]()
- `decode_world_size`: Derived from remaining nodes. [vidur-alibabacloud/tests/test_tutorial_report_cn.md:73]()
- **Parameter Fallback**: The system ensures model weights are correctly partitioned based on these phase-specific world sizes. [vidur-alibabacloud/tests/test_tutorial_report_cn.md:74-75]()

Sources: [vidur-alibabacloud/README.md:33-35](), [vidur-alibabacloud/tests/test_tutorial_report_cn.md:68-80]()

---

## GPU Memory and Model Support

SimAI 1.5 provides high-fidelity memory modeling for SOTA models, particularly those using advanced attention mechanisms.

### Supported Attention Architectures
| Architecture | Key Model | Memory Optimization |
|--------------|-----------|---------------------|
| **MLA** | DeepSeek-V3-671B | LoRA-compressed KV cache (`kv_lora_rank`). [vidur-alibabacloud/README.md:67]() |
| **MHA / GQA** | Qwen3-MoE-235B | Standard KV heads per layer. [vidur-alibabacloud/README.md:68]() |
| **Hybrid** | Qwen3-Next-80B | Alternating Full + Linear (GDN) attention. [vidur-alibabacloud/README.md:69]() |

### Memory Calculation Flow
1. **Parameter Counting**: `ParamCounter` calculates weights for MLA, MoE experts, and linear layers, supporting **FP8 quantization**. [vidur-alibabacloud/README.md:73]()
2. **Budgeting**: `MemoryPlanner` subtracts parameter memory from total GPU memory (e.g., H20 141GB) to find available KV cache space. [vidur-alibabacloud/README.md:74]()
3. **OOM Check**: For large models like DeepSeek-671B, the system validates if the configuration (e.g., TP=8 + FP8) fits within hardware limits. [vidur-alibabacloud/tests/test_tutorial_report_cn.md:172-178]()

Sources: [vidur-alibabacloud/README.md:59-75](), [vidur-alibabacloud/tests/test_tutorial_report_cn.md:170-180]()

---

## Execution Backends

SimAI 1.5 supports multiple backends for predicting the execution time of requests:

```mermaid
graph LR
    subgraph Backends["Execution Backends"]
        AICB["AICB / AIOB<br/>(DeepSeek/Qwen MoE)"]
        SimAnalytical["SimAI Analytical<br/>(Bus Bandwidth)"]
        SimNS3["SimAI Simulation<br/>(NS-3 Network)"]
        Native["Native Vidur<br/>(Profiling Traces)"]
    end
    
    AICB -->|"Supports"| MoE["MoE & MLA Support"]
    SimAnalytical -->|"Supports"| TP["TP Modeling"]
    SimNS3 -->|"Supports"| Net["Full Stack Network"]
    Native -->|"Supports"| Profile["Original Profiling"]
```

- **AICB Backend**: Uses empirical linear formulas or profiling data for DeepSeek-V3 and Qwen3 models. [vidur-alibabacloud/README.md:44]()
- **SimAI Simulation**: Leverages NS-3 for packet-level network contention modeling during TP operations. [vidur-alibabacloud/README.md:45]()
- **SimAI Analytical**: Fast performance modeling based on configured bus bandwidths. [vidur-alibabacloud/README.md:46]()

Sources: [vidur-alibabacloud/README.md:43-47](), [vidur-alibabacloud/tests/test_tutorial_report_cn.md:155]()

---

## Running a Multi-Request Simulation

### Scenario Example: DeepSeek-671B with PD Disaggregation
To run a simulation for DeepSeek-671B using the AICB backend and 4 replicas (2 Prefill, 2 Decode):

```bash
python -m vidur.main \
  --replica_config_model_name deepseek-671B \
  --replica_config_device h20 \
  --replica_config_tensor_parallel_size 8 \
  --replica_config_pd_node_ratio 0.5 \
  --cluster_config_num_replicas 4 \
  --random_forrest_execution_time_predictor_config_backend aicb \
  --poisson_request_interval_generator_config_qps 100 \
  --synthetic_request_generator_config_num_requests 5
```

### Key Parameters Reference
| Parameter | Description |
|-----------|-------------|
| `--replica_config_device` | Hardware target (e.g., `h20`, `a100`). [vidur-alibabacloud/tests/test_tutorial_report_cn.md:156]() |
| `--replica_config_tensor_parallel_size` | Degree of tensor parallelism. [vidur-alibabacloud/tests/test_tutorial_report_cn.md:153]() |
| `--replica_config_nvlink_bandwidth` | Intra-node bandwidth (MB/s). [vidur-alibabacloud/tests/test_tutorial_report_cn.md:94]() |
| `--replica_config_rdma_bandwidth` | Inter-node bandwidth (MB/s). [vidur-alibabacloud/tests/test_tutorial_report_cn.md:95]() |
| `--interval_generator_config_type` | Request arrival pattern (`poisson` or `fixed`). [vidur-alibabacloud/tests/test_tutorial_report_cn.md:102]() |

Sources: [vidur-alibabacloud/tests/test_tutorial_report_cn.md:89-111](), [vidur-alibabacloud/tests/test_tutorial_report_cn.md:138-157]()

---

## Metrics and Outputs

The simulation produces fine-grained CSV files and plots:

1. **`request_metrics.csv`**: Contains TTFT, TPOT, and end-to-end latency for every request. [vidur-alibabacloud/tests/test_tutorial_report_cn.md:121]()
2. **`batch_metrics.csv`**: Records batch sizes and execution times at each iteration. [vidur-alibabacloud/tests/test_tutorial_report_cn.md:121]()
3. **Plots**: Visualizations of latency distributions and resource utilization (requires Chrome/Kaleido). [vidur-alibabacloud/tests/test_tutorial_report_cn.md:122]()

Sources: [vidur-alibabacloud/README.md:49-55](), [vidur-alibabacloud/tests/test_tutorial_report_cn.md:118-123]()

---

# Page: Usage Scenarios

# Usage Scenarios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Tutorial.md](docs/Tutorial.md)
- [docs/images/Sim-phynet_finished.png](docs/images/Sim-phynet_finished.png)

</details>



## Purpose and Scope

This document describes the seven distinct usage scenarios supported by SimAI, demonstrating how the five core components ([AICB](https://github.com/aliyun/aicb), [SimCCL](https://github.com/aliyun/SimCCL), `astra-sim-alibabacloud`, [ns-3-alibabacloud](https://github.com/aliyun/ns-3-alibabacloud), and `vidur-alibabacloud`) can be combined in different ways to achieve various simulation and analysis goals. Each scenario represents a progressively more complex use case, from single-component operations to full-stack multi-request inference simulation.

For information about the three primary operation modes (Analytical, Simulation, Physical), see [Simulation Modes](#3). For detailed component architecture, see [System Architecture](#1.1). For configuration and execution details, see [Configuration](#9).

## Overview of Scenarios

SimAI provides seven scenarios organized by increasing complexity and component integration. The table below summarizes each scenario:

| Scenario | Name | Component Combination | Primary Use Case |
|----------|------|----------------------|------------------|
| 1 | AICB Test Suite | [AICB](https://github.com/aliyun/aicb) | Run communication benchmarks on real GPU clusters |
| 2 | AICB/AIOB Workload Generation | [AICB](https://github.com/aliyun/aicb) | Generate workload files for simulation |
| 3 | Collective Communication Analysis | [SimCCL](https://github.com/aliyun/SimCCL) | Decompose collective operations into point-to-point flows |
| 4 | Collective Comm w/o GPU | AICB + SimCCL + astra-sim (physical) | Generate RDMA traffic on CPU clusters |
| 5 | SimAI-Analytical | AICB + astra-sim (analytical) | Fast simulation with bus bandwidth abstraction |
| 6 | SimAI-Simulation | AICB + SimCCL + astra-sim (simulation) + ns-3 | High-fidelity full-stack network simulation |
| 7 | Multi-Request Inference | AICB + SimCCL + vidur + astra-sim | Production-like LLM serving simulation |

**Sources:** [README.md:102-110](), [docs/Tutorial.md:3-29]()

### Scenario Complexity Progression

```mermaid
graph TB
    subgraph Single["Single-Component Scenarios (1-3)"]
        S1["Scenario 1:<br/>AICB Test Suite<br/>Real GPU Execution"]
        S2["Scenario 2:<br/>AICB Workload Gen<br/>File Creation"]
        S3["Scenario 3:<br/>SimCCL Analysis<br/>Comm Decomposition"]
    end
    
    subgraph Multi["Multi-Component Scenarios (4-6)"]
        S4["Scenario 4:<br/>Physical RDMA<br/>CPU Cluster Traffic"]
        S5["Scenario 5:<br/>SimAI-Analytical<br/>Fast Simulation"]
        S6["Scenario 6:<br/>SimAI-Simulation<br/>NS-3 Integration"]
    end
    
    subgraph Advanced["Advanced Scenario (7)"]
        S7["Scenario 7:<br/>Multi-Request Inference<br/>vidur-alibabacloud"]
    end
    
    Single -->|"Increasing Component Integration"| Multi
    Multi -->|"Production Workloads"| Advanced
    
    S1 -.->|"Generates profiles for"| S2
    S2 -.->|"Provides workloads to"| S5
    S2 -.->|"Provides workloads to"| S6
    S3 -.->|"Feeds algorithms into"| S6
    S5 -.->|"Quick validation before"| S6
    S6 -.->|"Detailed insights for"| S7
```

**Sources:** [README.md:82-110](), [docs/Tutorial.md:1-29]()

## Scenarios 1-3: Single Component Uses

These scenarios utilize individual components independently, serving as building blocks for more complex simulations. For details, see [Scenarios 1-3: Single Component Uses](#4.1).

### Scenario 1: AICB Test Suite
**Purpose:** Execute communication benchmarks directly on GPU clusters to measure real hardware performance.
**Component:** [AICB](https://github.com/aliyun/aicb) test suite.

### Scenario 2: AICB/AIOB Workload Generation
**Purpose:** Model the compute and communication patterns of training or inference processes to generate workload files.
**Component:** [AICB](https://github.com/aliyun/aicb) workload generator.
**Models Supported:** DeepSeek, Qwen3-MoE, Qwen3-Next, and others [README.md:25-27]().

### Scenario 3: Collective Communication Analysis
**Purpose:** Decompose high-level collective operations into point-to-point communication flows for detailed analysis.
**Component:** [SimCCL](https://github.com/aliyun/SimCCL) [README.md:29]().

**Sources:** [README.md:103-104](), [docs/Tutorial.md:60-70]()

### Single-Component Workflow Diagram

```mermaid
flowchart LR
    subgraph S1["Scenario 1: AICB Test Suite"]
        GPU["GPU Cluster"]
        AICB_Test["AICB Test Suite"]
        Perf["Performance Metrics<br/>Latency, BW"]
        
        GPU --> AICB_Test
        AICB_Test --> Perf
    end
    
    subgraph S2["Scenario 2: Workload Generation"]
        Model["Model Config<br/>DeepSeek/Qwen3"]
        AICB_Gen["AICB Generator"]
        Workload["workload.txt"]
        
        Model --> AICB_Gen
        AICB_Gen --> Workload
    end
    
    subgraph S3["Scenario 3: SimCCL Analysis"]
        Collective["Collective Op<br/>AllReduce/AllGather"]
        SimCCL["SimCCL Decomposer"]
        P2P["Point-to-Point Flows<br/>Send/Recv Pairs"]
        
        Collective --> SimCCL
        SimCCL --> P2P
    end
    
    Perf -.->|"Informs"| AICB_Gen
    Workload -.->|"Input to Scenarios 4-7"| Next["..."]
    P2P -.->|"Algorithm models for"| Next2["Scenario 6"]
```

**Sources:** [README.md:103-104](), [docs/Tutorial.md:60-70]()

## Scenarios 4-6: Multi-Component Simulations

These scenarios combine multiple components to perform integrated simulations with varying levels of fidelity and complexity. For details, see [Scenarios 4-6: Multi-Component Simulations](#4.2).

### Scenario 4: Collective Communication without GPU
**Purpose:** Generate RDMA collective communication traffic on CPU clusters to study NIC behavior and network performance without requiring GPUs.
**Binary:** `SimAI_phynet` [docs/Tutorial.md:330-405]().

### Scenario 5: SimAI-Analytical
**Purpose:** Perform fast simulation by abstracting network details using bus bandwidth parameters (`busbw.yaml`) [docs/Tutorial.md:73-92]().
**Binary:** `SimAI_analytical` [docs/Tutorial.md:99-101]().

### Scenario 6: SimAI-Simulation
**Purpose:** Perform high-fidelity full-stack simulation with packet-level network modeling using NS-3 [docs/Tutorial.md:17-25]().
**Binary:** `SimAI_simulator` [docs/Tutorial.md:257]().

**Sources:** [README.md:110-113](), [docs/Tutorial.md:5-25]()

### Multi-Component Workflow Diagram

```mermaid
flowchart TB
    Workload["Workload File<br/>(AICB-generated)"]
    
    subgraph S4["Scenario 4: Physical RDMA"]
        Hostlist["hostlist<br/>IP addresses"]
        SimAI_phynet["./bin/SimAI_phynet"]
        CPUCluster["CPU RDMA Cluster"]
        
        Workload --> SimAI_phynet
        Hostlist --> SimAI_phynet
        SimAI_phynet --> CPUCluster
    end
    
    subgraph S5["Scenario 5: Analytical"]
        BusBW["busbw.yaml<br/>Bus Bandwidth Config"]
        SimAI_analytical["./bin/SimAI_analytical"]
        AnalyticalOut["CSV Results<br/>Fast (~seconds)"]
        
        Workload --> SimAI_analytical
        BusBW --> SimAI_analytical
        SimAI_analytical --> AnalyticalOut
    end
    
    subgraph S6["Scenario 6: Simulation"]
        TopoGen["gen_Topo_Template.py"]
        Topology["Network Topology<br/>Spectrum-X/HPN/DCN+"]
        SimCCL_Algo["SimCCL Algorithms<br/>Ring/Tree/NVLS"]
        SimAI_simulator["./bin/SimAI_simulator"]
        NS3["ns-3-alibabacloud<br/>Network Simulator"]
        SimOut["Detailed Results<br/>Accurate (~minutes-hours)"]
        
        TopoGen --> Topology
        Workload --> SimAI_simulator
        Topology --> SimAI_simulator
        SimCCL_Algo --> SimAI_simulator
        SimAI_simulator <--> NS3
        NS3 --> SimOut
    end
    
    AnalyticalOut -.->|"Validate promising configs"| S6
```

**Sources:** [README.md:111-113](), [docs/Tutorial.md:5-25]()

## Scenario 7: Multi-Request Inference

**Purpose:** Simulate production-like LLM serving workloads with concurrent requests, realistic scheduling, and prefill/decode separation. For details, see [Scenario 7: Multi-Request Inference](#4.3).

**Components:** AICB + SimCCL + `vidur-alibabacloud` + `astra-sim-alibabacloud`.

**Release:** SimAI 1.5/1.6 (2025/2026) [README.md:14-23]().

### Architecture

```mermaid
graph TB
    subgraph Input["Input Configuration"]
        ReqDist["Request Distribution<br/>Poisson/Uniform/Trace"]
        ModelCfg["Model Configuration<br/>DeepSeek/Qwen3-MoE"]
        BatchCfg["Batch Configuration<br/>Max batch size, latency"]
    end
    
    subgraph Vidur["vidur-alibabacloud (Scheduler)"]
        ReqGen["Request Generator"]
        Scheduler["Request Scheduler<br/>FCFS/Priority"]
        Batcher["Dynamic Batcher"]
        
        ReqGen --> Scheduler
        Scheduler --> Batcher
    end
    
    subgraph AICB_Profile["AICB Profiler"]
        PrefillProf["Prefill Phase<br/>Profiling"]
        DecodeProf["Decode Phase<br/>Profiling"]
        DeepGEMM["DeepGEMM Library<br/>(Hopper/Blackwell)"]
        FlashMLA["FlashMLA Library<br/>(Hopper/Blackwell)"]
        
        DeepGEMM --> PrefillProf
        FlashMLA --> DecodeProf
    end
    
    subgraph AstraSim["astra-sim-alibabacloud"]
        CompSim["Compute Simulation"]
        CommSim["Collective Comm<br/>Simulation"]
        
        CompSim --> CommSim
    end
    
    subgraph Backend["Network Backend"]
        AnalyticalNet["Analytical Mode<br/>busbw.yaml"]
        NS3Net["NS-3 Mode<br/>Packet-level"]
    end
    
    ReqDist --> ReqGen
    ModelCfg --> PrefillProf
    ModelCfg --> DecodeProf
    BatchCfg --> Batcher
    
    Batcher --> CompSim
    PrefillProf --> CompSim
    DecodeProf --> CompSim
    
    CommSim --> AnalyticalNet
    CommSim --> NS3Net
    
    AnalyticalNet --> Metrics["Output Metrics:<br/>Per-request latency<br/>System throughput<br/>Bottleneck analysis"]
    NS3Net --> Metrics
```

**Sources:** [README.md:14-23](), [README.md:113-114]()

## Scenario Selection Decision Tree

```mermaid
flowchart TD
    Start["Select Usage Scenario"]
    
    Start --> Q1{"Need real<br/>hardware validation?"}
    Q1 -->|"Yes, have GPUs"| S1["Scenario 1:<br/>AICB Test Suite"]
    Q1 -->|"Yes, have CPU RDMA"| S4["Scenario 4:<br/>Physical RDMA"]
    Q1 -->|"No"| Q2{"Need workload<br/>file only?"}
    
    Q2 -->|"Yes"| S2["Scenario 2:<br/>Workload Generation"]
    Q2 -->|"No"| Q3{"Need algorithm<br/>decomposition?"}
    
    Q3 -->|"Yes"| S3["Scenario 3:<br/>SimCCL Analysis"]
    Q3 -->|"No"| Q4{"Simulation<br/>goal?"}
    
    Q4 -->|"Fast parameter sweep"| S5["Scenario 5:<br/>SimAI-Analytical"]
    Q4 -->|"Network accuracy"| S6["Scenario 6:<br/>SimAI-Simulation"]
    Q4 -->|"Serving workloads"| Q5{"Have Hopper/<br/>Blackwell GPU?"}
    
    Q5 -->|"Yes"| S7["Scenario 7:<br/>Multi-Request Inference"]
    Q5 -->|"No"| NoGPU["Cannot run Scenario 7<br/>Use Scenario 5 or 6"]
    
    S1 -.-> S2
    S2 -.-> S5
    S2 -.-> S6
    S2 -.-> S7
    S3 -.-> S6
    S5 -.-> S6
    S6 -.-> S7
```

**Sources:** [README.md:102-114](), [docs/Tutorial.md:1-29]()

## Comparison Table

| Feature | Scenario 5 (Analytical) | Scenario 6 (Simulation) | Scenario 7 (Inference) |
|---------|-------------------------|-------------------------|------------------------|
| **Speed** | Fastest (~seconds) | Slower (~minutes-hours) | Medium (~minutes) |
| **Accuracy** | Low-medium (bus abstraction) | High (packet-level) | Medium-high (hybrid) |
| **Network Detail** | Abstracted (busbw) | Full (ns-3) | Configurable |
| **Primary Use Case** | Parameter exploration | Protocol research | Serving optimization |
| **GPU Required** | No | No | Yes (Hopper/Blackwell) |
| **Workload Type** | Training | Training | Inference (Prefill/Decode) |

**Sources:** [README.md:14-23](), [README.md:102-114](), [docs/Tutorial.md:1-29]()

---

# Page: Scenarios 1-3: Single Component Uses

# Scenarios 1-3: Single Component Uses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



This page documents the three foundational scenarios where individual SimAI components are used independently, without integration with the full simulation stack. These scenarios serve as building blocks for more complex multi-component simulations.

Each single-component scenario addresses a distinct use case:
- **Scenario 1**: Running AICB as a communication benchmark test suite on real GPU clusters.
- **Scenario 2**: Using AICB to generate workload files for simulation.
- **Scenario 3**: Using SimCCL to analyze and decompose collective communication operations.

These scenarios can be used for preliminary analysis, workload preparation, or standalone research without requiring the full SimAI simulation environment.

---

## Overview of Single Component Scenarios

The three single-component scenarios represent independent uses of SimAI's external tools. Each component can operate standalone to produce specific outputs that may later feed into full-stack simulations.

**Single Component Scenario Flow**

```mermaid
graph LR
    subgraph Scenario1["Scenario 1: AICB Test Suite"]
        GPU["GPU Cluster<br/>Real Hardware"]
        AICB1["AICB Test Suite<br/>github.com/aliyun/aicb"]
        Metrics1["Performance Metrics<br/>Bandwidth/Latency"]
        
        GPU --> AICB1
        AICB1 --> Metrics1
    end
    
    subgraph Scenario2["Scenario 2: AICB Workload Generation"]
        Model["Model Definition<br/>LLaMA/GPT/MoE"]
        AICB2["AICB WorkloadGen<br/>AIOB Profiler"]
        Workload["workload.txt<br/>Compute+Comm Patterns"]
        
        Model --> AICB2
        AICB2 --> Workload
    end
    
    subgraph Scenario3["Scenario 3: SimCCL Analysis"]
        Collective["Collective Operation<br/>AllReduce/AllGather"]
        SimCCL["SimCCL<br/>github.com/aliyun/SimCCL"]
        P2P["P2P Flow Set<br/>Send/Recv Pairs"]
        
        Collective --> SimCCL
        SimCCL --> P2P
    end
    
    Metrics1 -.->|inform| Model
    Workload -.->|input to| FullSim["Full Simulation<br/>Scenarios 4-7"]
    P2P -.->|input to| FullSim
```

**Sources:** [README.md:103-114](), [.gitmodules:1-13]()

---

## Scenario 1: AICB Test Suite on GPU Clusters

### Purpose

Scenario 1 uses AICB as a standalone communication benchmark suite to measure actual performance characteristics on real GPU hardware. This scenario is useful for:
- Profiling collective communication performance on existing GPU clusters.
- Validating theoretical bandwidth calculations against real measurements.
- Characterizing network behavior under different parallelism strategies.
- Collecting data to inform `busbw.yaml` configuration for analytical simulations.

### Component Architecture

AICB (AI Communication Benchmark) is an external submodule located at `./aicb/` that can execute communication patterns directly on GPU clusters using NCCL or similar communication libraries.

**AICB Test Suite Execution Flow**

```mermaid
graph TB
    User["User Configuration"]
    
    subgraph AICB["AICB Test Suite Component"]
        TestConfig["Test Configuration<br/>aicb/config"]
        CommPatterns["Communication Patterns<br/>AllReduce/AllGather/etc"]
        NCCLWrapper["NCCL/RCCL Wrapper"]
    end
    
    subgraph Hardware["GPU Cluster Hardware"]
        GPUs["GPU Devices<br/>H100/A100/etc"]
        NIC["Network Interfaces<br/>InfiniBand/RoCE"]
        Interconnect["Scale-up Network<br/>NVLink/NVSwitch"]
    end
    
    subgraph Output["Performance Measurements"]
        BW["Bandwidth Metrics"]
        Latency["Latency Metrics"]
        Timeline["Execution Timeline"]
    end
    
    User --> TestConfig
    TestConfig --> CommPatterns
    CommPatterns --> NCCLWrapper
    
    NCCLWrapper --> GPUs
    NCCLWrapper --> NIC
    NCCLWrapper --> Interconnect
    
    GPUs --> BW
    NIC --> Latency
    Interconnect --> Timeline
```

**Sources:** [README.md:103](), [README.md:86-98]()

### Usage Pattern

AICB test suite execution requires a GPU cluster environment. While the specific AICB invocation is documented in the AICB repository, typical usage involves:

1. **Cluster Setup**: Multi-GPU nodes with NCCL-compatible communication libraries.
2. **Test Selection**: Choose collective operations and message sizes to benchmark.
3. **Execution**: Run AICB test suite across GPU ranks.
4. **Result Collection**: Gather bandwidth and latency measurements.

The output metrics from Scenario 1 can inform the `busbw.yaml` configuration file used in SimAI-Analytical mode.

**Key Files:**
- `aicb/` - AICB submodule directory [README.md:103]()
- `busbw.yaml` - Bus bandwidth configuration file (informed by test results).

---

## Scenario 2: AICB Workload Generation

### Purpose

Scenario 2 uses AICB to generate workload files that describe the computational and communication patterns of AI model training or inference. These workload files serve as inputs to all SimAI simulation modes. This scenario is essential for:
- Creating simulation inputs from model architectures.
- Profiling compute kernel execution times using AIOB.
- Capturing parallelism strategies (TP, DP, PP, EP).
- Generating both training and inference workloads.

### Workload Generation Pipeline

AICB's workload generation consists of two sub-components:
1. **Model Definition**: Specify model architecture parameters.
2. **AIOB Profiler**: Profile actual compute times on GPU hardware.

**Workload Generation Data Flow**

```mermaid
graph TB
    subgraph Input["Input Specification"]
        ModelArch["Model Architecture<br/>Layers/Dimensions"]
        ParallelConfig["Parallelism Configuration<br/>TP/DP/PP/EP"]
        GPUType["Target GPU Type<br/>H100/A100/etc"]
    end
    
    subgraph AICB_Gen["AICB Workload Generator"]
        Parser["Model Parser"]
        AIOB["AIOB Profiler<br/>Kernel Timing"]
        LayerGen["Layer Generator"]
        CommGen["Communication Generator"]
    end
    
    subgraph Output["Workload File"]
        Header["Header Line<br/>HYBRID_TRANSFORMER_*"]
        Params["Parallelism Parameters<br/>model_parallel_NPU_group/ep/pp"]
        Layers["Layer Specifications<br/>compute_time/collective_ops"]
    end
    
    ModelArch --> Parser
    ParallelConfig --> Parser
    GPUType --> AIOB
    
    Parser --> LayerGen
    AIOB --> LayerGen
    
    LayerGen --> Header
    LayerGen --> Params
    LayerGen --> Layers
    
    CommGen --> Layers
```

**Sources:** [README.md:25-27](), [README.md:103]()

### Workload File Format

The generated workload file follows a specific format that SimAI components understand.

**Parallelism Parameters:**
| Parameter | Description |
|-----------|-------------|
| `model_parallel_NPU_group` | Tensor Parallelism (TP) degree |
| `ep` | Expert Parallelism (EP) degree (for MoE) |
| `pp` | Pipeline Parallelism (PP) degree |
| `vpp` | Virtual Pipeline Parallelism stages |
| `ga` | Gradient Accumulation steps |
| `all_gpus` | Total GPU count |

**Sources:** [README.md:15-17](), [README.md:25-27]()

### Inference vs Training Workloads

AICB supports generating both training and inference workloads. Recent updates include:

**Training Workloads:**
- Standard forward/backward passes.
- Support for DeepSeek training [README.md:27]().

**Inference Workloads (SimAI 1.5+):**
- Prefill phase profiling.
- Decode phase profiling.
- Support for DeepSeek, Qwen3-MoE, and Qwen3-Next models [README.md:25]().
- GPU memory modeling including parameter counting and KV cache (SimAI 1.6) [README.md:15]().

**Sources:** [README.md:14-27]()

---

## Scenario 3: SimCCL Collective Communication Analysis

### Purpose

Scenario 3 uses SimCCL (Simulation Collective Communication Library) to decompose high-level collective operations into point-to-point (P2P) communication primitives. This analysis is critical for:
- Understanding collective algorithm implementations.
- Decomposing AllReduce, AllGather, ReduceScatter into Send/Recv pairs.
- Analyzing communication patterns for different algorithms (Ring, Tree, NVLS).
- Preparing detailed flow models for full-stack simulation.

### SimCCL Architecture

SimCCL operates independently to analyze collective communication structure without requiring simulation execution. It translates collective operations into concrete flow models.

**SimCCL Analysis Pipeline**

```mermaid
graph TB
    subgraph Input["Input Specification"]
        CollectiveOp["Collective Operation<br/>AllReduce/AllGather/ReduceScatter"]
        Topology["Communication Topology<br/>Ring/Tree/Mesh"]
        NPUs["NPU Group Size<br/>Ranks participating"]
        MsgSize["Message Size<br/>Bytes"]
    end
    
    subgraph SimCCL_Analyzer["SimCCL Analyzer"]
        AlgoSelect["Algorithm Selection<br/>Ring/Tree/NVLS/etc"]
        Decompose["Decomposition Logic"]
        FlowModel["Flow Model Generator"]
    end
    
    subgraph Output["P2P Flow Set"]
        SendRecv["Send/Recv Pairs<br/>Source/Dest/Size"]
        Sequence["Execution Sequence<br/>Steps/Dependencies"]
        Bandwidth["Bandwidth Requirements"]
    end
    
    CollectiveOp --> AlgoSelect
    Topology --> AlgoSelect
    NPUs --> Decompose
    MsgSize --> Decompose
    
    AlgoSelect --> Decompose
    Decompose --> FlowModel
    
    FlowModel --> SendRecv
    FlowModel --> Sequence
    FlowModel --> Bandwidth
```

**Sources:** [README.md:29](), [README.md:104]()

### Collective Algorithm Decomposition

SimCCL decomposes collective operations based on different algorithmic implementations. This allows SimAI to model the exact traffic pattern generated by NCCL or other communication libraries.

| Collective Operation | Algorithm Options |
|---------------------|-------------------|
| `AllReduce` | Ring, Tree, NVLS |
| `AllGather` | Ring, Hierarchical |
| `ReduceScatter` | Ring, Recursive |
| `AlltoAll` | Pairwise, Bruck |

### Integration with Full Simulation

SimCCL's output is automatically integrated when using SimAI-Simulation mode. The decomposed flow models enable:
- Packet-level network simulation via ns-3.
- Accurate congestion and contention modeling.
- Algorithm-specific performance analysis.

**Key Code Locations:**
- `SimCCL/` - SimCCL submodule directory [README.md:104]().
- `astra-sim-alibabacloud/` - Integration point for collective decomposition [README.md:105]().

**Sources:** [README.md:104-106]()

---

## Relationship to Multi-Component Scenarios

These three single-component scenarios serve as prerequisites for the more complex multi-component scenarios.

**Scenario Dependencies**

```mermaid
graph TB
    subgraph Single["Single Component<br/>Scenarios 1-3"]
        S1["Scenario 1<br/>AICB Test Suite<br/>Performance Data"]
        S2["Scenario 2<br/>AICB Workload Gen<br/>workload.txt"]
        S3["Scenario 3<br/>SimCCL Analysis<br/>P2P Flows"]
    end
    
    subgraph Multi["Multi-Component<br/>Scenarios 4-6"]
        S4["Scenario 4<br/>RDMA w/o GPU"]
        S5["Scenario 5<br/>SimAI-Analytical"]
        S6["Scenario 6<br/>SimAI-Simulation"]
    end
    
    subgraph Advanced["Advanced<br/>Scenario 7"]
        S7["Multi-Request<br/>Inference"]
    end
    
    S1 -.->|informs busbw| S5
    S2 -->|required input| S5
    S2 -->|required input| S6
    S2 -->|required input| S7
    
    S2 -->|workload| S4
    S3 -->|decomposition| S4
    S3 -->|decomposition| S6
```

**Sources:** [README.md:103-110](), [README.md:19-27]()

---

# Page: Scenarios 4-6: Multi-Component Simulations

# Scenarios 4-6: Multi-Component Simulations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/workload/Workload.hh](astra-sim-alibabacloud/astra-sim/workload/Workload.hh)
- [docs/Tutorial.md](docs/Tutorial.md)
- [docs/images/Sim-phynet_finished.png](docs/images/Sim-phynet_finished.png)
- [docs/images/SimAI_Arc.png](docs/images/SimAI_Arc.png)
- [example/busbw.yaml](example/busbw.yaml)
- [example/microAllReduce.txt](example/microAllReduce.txt)
- [example/workload_analytical.txt](example/workload_analytical.txt)

</details>



## Purpose and Scope

This document describes the three multi-component simulation scenarios in SimAI, representing progressively more sophisticated uses of the toolkit. These scenarios combine multiple components (AICB, SimCCL, astra-sim-alibabacloud, ns-3-alibabacloud) to achieve different simulation goals with varying trade-offs between speed, accuracy, and resource requirements.

For single-component uses of AICB, SimCCL, or standalone tools, see Scenario 1-3. For the most advanced multi-request inference simulation, see Scenario 7. For detailed configuration of each operation mode, see Section 3.

**Sources:** [README.md:96-115](), [docs/Tutorial.md:1-28]()

---

## Overview of Multi-Component Scenarios

The three multi-component scenarios represent different points on the simulation fidelity vs execution speed spectrum:

| Scenario | Components | Execution Environment | Speed | Network Fidelity | Primary Use Case |
|----------|-----------|----------------------|-------|------------------|------------------|
| 4: Physical | AICB + SimCCL + astra-sim(physical) | CPU RDMA cluster | Real-time | Actual hardware | Hardware validation |
| 5: Analytical | AICB + astra-sim(analytical) | Any server | Seconds | Bus bandwidth abstraction | Parameter sweeps, rapid prototyping |
| 6: Simulation | AICB + SimCCL + astra-sim(simulation) + ns-3 | Any server | Minutes to hours | Packet-level modeling | Protocol research, architecture design |

### System Data Flow and Code Entity Mapping

The following diagram bridges the conceptual simulation flow with the specific code entities responsible for execution.

```mermaid
graph TB
    subgraph "Scenario 4: Physical"
        [AICB_Generator] -- "workload.txt" --> [SimAI_phynet]
        [SimAI_phynet] -- "calls" --> [MockNcclGroup_cc]
        [MockNcclGroup_cc] -- "RDMA verbs" --> [Physical_NIC]
    end
    
    subgraph "Scenario 5: Analytical"
        [AICB_Generator] -- "workload_analytical_txt" --> [SimAI_analytical]
        [busbw_yaml] -- "config" --> [AnalyticalAstra_cc]
        [AnalyticalAstra_cc] -- "orchestrates" --> [Sys_cc]
        [Sys_cc] -- "executes" --> [Workload_cc]
        [Workload_cc] -- "calculates" --> [Analytical_Time]
    end
    
    subgraph "Scenario 6: Simulation"
        [AICB_Generator] -- "workload.txt" --> [SimAI_simulator]
        [gen_Topo_Template_py] -- "topo_file" --> [NS3_Backend]
        [SimAI_simulator] -- "AstraNetworkAPI" --> [NS3_Backend]
        [NS3_Backend] -- "packet_sim" --> [ns_3_alibabacloud]
    end

    [Analytical_Time] -.-> [CSV_Results]
    [ns_3_alibabacloud] -.-> [Detailed_Traces]
```

**Sources:** [README.md:106-115](), [docs/Tutorial.md:3-28](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:34-48]()

---

## Scenario 4: Physical Network Traffic Generation (Beta)

### Overview

Scenario 4 enables physical RDMA traffic generation on CPU clusters without GPUs. This mode uses `SimAI_phynet` to generate NCCL-like collective communication patterns on physical network interfaces, allowing researchers to study NIC behaviors, congestion control, and network protocols under realistic AI training traffic patterns.

**Status:** This feature is currently in beta and internal testing phase.

### Physical Execution Architecture

```mermaid
graph LR
    subgraph "Input Preparation"
        [Workload_txt]
        [Hostlist_file]
    end
    
    subgraph "SimAI_phynet_Process"
        [AstraParamParse_hh] -- "CLI" --> [Sys_cc]
        [Sys_cc] -- "Init" --> [SimAI_phynet_cc]
        [SimAI_phynet_cc] -- "Comm" --> [MockNcclGroup_cc]
        [MockNcclGroup_cc] -- "RDMA" --> [libverbs]
    end
    
    subgraph "MPI_Execution"
        [mpirun] -- "spawn" --> [Rank_0]
        [mpirun] -- "spawn" --> [Rank_N]
    end
    
    [Workload_txt] --> [AstraParamParse_hh]
    [Hostlist_file] --> [mpirun]
    [Rank_0] --> [NIC_0]
    [Rank_N] --> [NIC_N]
```

**Sources:** [docs/Tutorial.md:330-405](), [README.md:104]()

### Execution Details

The physical mode requires MPI for multi-process coordination and links against `libverbs`.

**Execution Command:**
```bash
/usr/lib64/openmpi/bin/mpirun \
    -np 2 \
    -host 33.255.199.130,33.255.199.129 \
    --allow-run-as-root \
    -x AS_LOG_LEVEL=0 \
    ./bin/SimAI_phynet ./hostlist \
    -g 2 \
    -w ./example/microAllReduce.txt
```

**Sources:** [docs/Tutorial.md:381-405]()

---

## Scenario 5: SimAI-Analytical Mode

### Overview

SimAI-Analytical provides rapid simulation by abstracting network communication details using bus bandwidth estimates. It uses the `AnalyticalAstra` frontend to drive the `Sys` engine.

### Workload and Bandwidth Mapping

The analytical mode maps collective operations in the workload to bandwidth values in `busbw.yaml`.

**Example Workload Mapping:**
- **Workload:** `attention_column -1 1750840 ALLGATHER 50331648 ...` [example/workload_analytical.txt:10]()
- **Config:** `TP: allgather,: 280` [example/busbw.yaml:4]()
- **Result:** Communication time = 50331648 bytes / 280 GB/s.

### Command-Line Interface

```bash
./bin/SimAI_analytical \
    -w example/workload_analytical.txt \
    -g 9216 \
    -g_p_s 8 \
    -r test- \
    -busbw example/busbw.yaml
```

**Key Parameters:**
- `-w` (`--workload`): Path to workload file [docs/Tutorial.md:107]()
- `-g` (`--gpus`): Total GPU scale [docs/Tutorial.md:108]()
- `-busbw` (`--bus-bandwidth`): Path to YAML bandwidth config [docs/Tutorial.md:111]()
- `-tp_o`, `-dp_o`: Overlap ratios for TP/DP [docs/Tutorial.md:125-127]()

**Sources:** [docs/Tutorial.md:59-149](), [example/workload_analytical.txt:1-10](), [example/busbw.yaml:1-18]()

---

## Scenario 6: SimAI-Simulation (Full Stack)

### Overview

SimAI-Simulation integrates `astra-sim-alibabacloud` with `ns-3-alibabacloud`. It supports high-fidelity packet-level simulation and advanced collective algorithms like NVLS and PXN.

### Topology and Network Modeling

Users generate topology files using `gen_Topo_Template.py`, which supports templates like `Spectrum-X` and `AlibabaHPN`.

**Topology Generation Example:**
```bash
python3 ./astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py \
    -topo Spectrum-X \
    -g 128 \
    -gt A100 \
    -bw 100Gbps \
    -nvbw 2400Gbps
```
**Sources:** [docs/Tutorial.md:173-181](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py]()

### Collective Algorithms and Environment Variables

The simulation behavior is heavily influenced by environment variables that toggle specific `MockNcclGroup` behaviors.

| Variable | Code Impact | Use Case |
|----------|-------------|----------|
| `AS_NVLS_ENABLE` | Enables NVLink Sharp algorithms | H100/Blackwell intra-node |
| `AS_PXN_ENABLE` | Enables PCIe-assisted transfers | Cross-NIC optimizations |
| `AS_SEND_LAT` | Sets `AstraSimNetwork` packet latency | Fine-tuning network delay |

**Execution with NVLS:**
```bash
AS_SEND_LAT=12 AS_NVLS_ENABLE=1 \
./bin/SimAI_simulator \
    -t 8 \
    -w ./example/microAllReduce.txt \
    -n ./Rail_Opti_SingleToR_32g_8gps_400Gbps_H100 \
    -c ./astra-sim-alibabacloud/inputs/config/SimAI.conf
```

**Sources:** [docs/Tutorial.md:244-275](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:76-83]()

### Performance Analysis: NVLS vs Ring

Simulation results for 32-GPU AllReduce (Bandwidth in GB/s):

| Message Size | NVLS (AS_NVLS_ENABLE=1) | Ring (AS_PXN_ENABLE=1) |
|--------------|-------------------------|------------------------|
| 128M | 208.70 | 163.85 |
| 512M | 218.09 | 166.68 |

**Sources:** [docs/Tutorial.md:280-298]()

---

## Scenario Selection Guide

### Capability Matrix

| Capability | Scenario 4 (Physical) | Scenario 5 (Analytical) | Scenario 6 (Simulation) |
|------------|----------------------|------------------------|------------------------|
| **Code Entry** | `SimAI_phynet.cc` | `AnalyticalAstra.cc` | `AstraSimNetwork.cc` |
| **Network Engine** | Physical NICs | BusBW Logic | ns-3-alibabacloud |
| **Workload Type** | `ParallelismPolicy::All` | `ParallelismPolicy::Transformer` | `ParallelismPolicy::HybridDataModel` |
| **Reproducibility** | Low (Hardware noise) | High | High |

**Sources:** [README.md:98-115](), [docs/Tutorial.md:1-28](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:34-48]()

---

# Page: Scenario 7: Multi-Request Inference

# Scenario 7: Multi-Request Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vidur-alibabacloud/README.md](vidur-alibabacloud/README.md)
- [vidur-alibabacloud/examples/vidur-ali-scenarios/run_scenarios.sh](vidur-alibabacloud/examples/vidur-ali-scenarios/run_scenarios.sh)
- [vidur-alibabacloud/tests/test_tutorial_report_cn.md](vidur-alibabacloud/tests/test_tutorial_report_cn.md)

</details>



## Purpose and Scope

Scenario 7 is the most complex simulation configuration in SimAI, designed to model production-grade Large Language Model (LLM) serving environments. It integrates the **vidur-alibabacloud** scheduling framework with the **astra-sim-alibabacloud** execution engine and **AICB** profiling data. This scenario enables the simulation of concurrent request streams, dynamic batching, and sophisticated scheduling policies like Prefill-Decode (PD) disaggregation.

**Sources:** [vidur-alibabacloud/README.md:10-12](), [vidur-alibabacloud/README.md:32-56]()

---

## Overview

Unlike single-workload simulations, Scenario 7 accounts for the stochastic nature of real-world inference. It models the full lifecycle of multiple requests arriving over time, being queued, batched, and executed across a cluster of GPUs. This scenario specifically supports state-of-the-art architectures including **DeepSeek-V3-671B**, **Qwen3-MoE-235B**, and **Qwen3-Next-80B**.

### Key Features
- **Prefill-Decode (PD) Disaggregation**: Allows running the prefill and decode stages on different nodes to isolate performance and optimize resource allocation.
- **Flexible Parallelism**: Supports Tensor Parallel (TP), Pipeline Parallel (PP), Data Parallel (DP), and Expert Parallel (EP).
- **Multiple Execution Backends**: Uses AICB-based profiling, analytical models, or NS-3 network simulation for execution time prediction.
- **Advanced Memory Management**: Accurate GPU memory estimation for MLA (Multi-head Latent Attention) and MoE models, including KV cache tracking.

**Sources:** [vidur-alibabacloud/README.md:32-56](), [vidur-alibabacloud/README.md:59-76](), [vidur-alibabacloud/README.md:89-98]()

---

## Architecture and Data Flow

Scenario 7 bridges high-level request scheduling with low-level hardware execution. The following diagram illustrates how system components map to specific code entities.

### System Orchestration Diagram
Title: Request Lifecycle from vidur.main to Hardware Execution

```mermaid
graph TD
    subgraph Scheduling_Layer["vidur-alibabacloud (Scheduling Layer)"]
        Main["vidur.main"]
        ReqGen["RequestGenerator"]
        GlobalSched["GlobalScheduler (split_wise/lor)"]
        ReplicaSched["ReplicaScheduler (sarathi)"]
    end

    subgraph Execution_Layer["Simulation & Profiling"]
        Predictor["ExecutionTimePredictor (aicb/vidur/simai)"]
        Memory["MemoryPlanner"]
        Replica["Replica (KV Cache Tracking)"]
    end

    subgraph Hardware_Abstractions["Hardware Space"]
        AICB_CSV["AICB Profiling Data (CSV)"]
        AstraSim["astra-sim-alibabacloud"]
    end

    Main --> ReqGen
    ReqGen -->|"Request Stream"| GlobalSched
    GlobalSched -->|"Dispatch"| ReplicaSched
    ReplicaSched -->|"Batch Formation"| Predictor
    Predictor -->|"Lookup/Estimate"| AICB_CSV
    ReplicaSched -->|"Memory Check"| Memory
    Memory -->|"Allocate"| Replica
    Predictor -->|"Execution Signal"| AstraSim
```

**Data Flow Details:**
1. **Request Generation**: Requests are generated via `RequestGenerator` using Poisson or fixed distributions [vidur-alibabacloud/examples/vidur-ali-scenarios/run_scenarios.sh:127-133]().
2. **Global Scheduling**: The `GlobalScheduler` (e.g., `split_wise`) decides which replica receives the request [vidur-alibabacloud/tests/test_tutorial_report_cn.md:105]().
3. **Execution Prediction**: The `ExecutionTimePredictor` calculates compute/comm time. In Scenario 7, the `aicb` backend is typically used [vidur-alibabacloud/tests/test_tutorial_report_cn.md:155]().
4. **Memory Planning**: `MemoryPlanner` (`vidur/scheduler/utils/memory_planner.py`) ensures the batch fits in GPU memory after accounting for model parameters and KV cache [vidur-alibabacloud/README.md:74]().

**Sources:** [vidur-alibabacloud/README.md:71-76](), [vidur-alibabacloud/examples/vidur-ali-scenarios/run_scenarios.sh:118-140](), [vidur-alibabacloud/tests/test_tutorial_report_cn.md:92-111]()

---

## Prefill-Decode (PD) Disaggregation

A core component of Scenario 7 is the separation of Prefill and Decode phases. This is controlled by the `replica_config_pd_node_ratio` parameter.

### PD Cluster Mapping
Title: PD Disaggregation Entity Mapping

```mermaid
graph LR
    subgraph Config["Configuration Space"]
        Ratio["replica_config_pd_node_ratio"]
        P_Replica["Prefill Replicas"]
        D_Replica["Decode Replicas"]
    end

    subgraph Code_Entities["Code Entity Space"]
        PCounter["ParamCounter (param_counter.py)"]
        MPlanner["MemoryPlanner (memory_planner.py)"]
        ReplicaEntity["Replica (entities/replica.py)"]
    end

    Ratio -->|"Calculates Ratio"| PCounter
    PCounter -->|"prefill_params / decode_params"| MPlanner
    MPlanner -->|"KV Cache Capacity"| ReplicaEntity
    
    subgraph Phase_Execution["Execution Phases"]
        P_Exec["Prefill (Compute + AllReduce)"]
        D_Exec["Decode (Iterative Token Gen)"]
    end

    P_Replica --> P_Exec
    D_Replica --> D_Exec
```

**Implementation Details:**
- **`ParamCounter`**: Computes separate parameter counts for prefill and decode nodes based on their respective world sizes [vidur-alibabacloud/README.md:73]().
- **`MemoryPlanner`**: Plans memory budget: `available = GPU_mem * (1 - margin) - param_mem` [vidur-alibabacloud/README.md:74]().
- **Phase Separation**: Prefill replicas handle initial token processing, while Decode replicas handle autoregressive generation [vidur-alibabacloud/README.md:34-35]().

**Sources:** [vidur-alibabacloud/README.md:34-35](), [vidur-alibabacloud/README.md:71-76](), [vidur-alibabacloud/tests/test_tutorial_report_cn.md:68-79]()

---

## Hardware and Model Support

Scenario 7 is optimized for Alibaba Cloud H20 and NVIDIA Hopper/Blackwell architectures.

### GPU Memory Requirements (DeepSeek-671B Example)
Due to the massive parameter count, high parallelism is required to avoid Out-of-Memory (OOM) errors.

| Configuration | Precision | Status | Reason |
|---------------|-----------|--------|--------|
| TP=2, EP=8    | FP16      | OOM    | Prefill params (320.97 GB) > Available (72 GB) |
| TP=4, EP=8    | FP16      | OOM    | Prefill params (162.86 GB) > Available (126.9 GB) |
| TP=8, EP=8    | FP8       | **PASSED** | Params (~81 GB) < Available (126.9 GB) |

**Sources:** [vidur-alibabacloud/tests/test_tutorial_report_cn.md:170-178]()

### Supported Attention Architectures
- **MLA (Multi-head Latent Attention)**: Used in DeepSeek-V3-671B to reduce KV cache footprint [vidur-alibabacloud/README.md:67]().
- **MHA/GQA**: Standard attention for Qwen3-MoE-235B [vidur-alibabacloud/README.md:68]().
- **Hybrid Full + Linear**: Used in Qwen3-Next-80B [vidur-alibabacloud/README.md:69]().

**Sources:** [vidur-alibabacloud/README.md:63-70]()

---

## Running Scenario 7

The `run_scenarios.sh` script provides a one-click execution for four predefined Scenario 7 configurations.

### Standard Execution Command
```bash
python -m vidur.main \
  --replica_config_pd_p2p_comm_bandwidth 800 \
  --replica_config_nvlink_bandwidth 1600 \
  --replica_config_rdma_bandwidth 800 \
  --replica_config_pd_p2p_comm_dtype fp8 \
  --cluster_config_num_replicas 8 \
  --replica_config_pd_node_ratio 0.5 \
  --replica_config_model_name deepseek-671B \
  --replica_config_tensor_parallel_size 8 \
  --random_forrest_execution_time_predictor_config_backend aicb \
  --replica_config_device h20
```

### Predefined Scenarios in `run_scenarios.sh`

| Scenario | Model | PD Separation | Parallelism | Scheduler |
| :---: | --- | --- | --- | --- |
| 1 | Qwen3-Next-80B | No (ratio=1) | TP=1, PP=1, EP=32 | lor + sarathi |
| 2 | Qwen3-Next-80B | Yes (P=2, D=6) | TP=1, PP=1, EP=auto | split_wise |
| 3 | DeepSeek-671B | Yes (P=2, D=6) | TP=8, PP=1, EP=auto | split_wise |
| 4 | Qwen3-MoE-235B | Yes (P=2, D=6) | TP=4, PP=1, EP=auto | split_wise |

**Sources:** [vidur-alibabacloud/examples/vidur-ali-scenarios/run_scenarios.sh:18-22](), [vidur-alibabacloud/examples/vidur-ali-scenarios/run_scenarios.sh:116-140](), [vidur-alibabacloud/tests/test_tutorial_report_cn.md:184-194]()

---

## Metrics and Output

The simulation generates fine-grained performance metrics saved in the `metrics_config_output_dir`.

### Key Performance Indicators (KPIs)
- **TTFT (Time to First Token)**: Latency of the prefill phase.
- **TBT / TPOT (Time Between Tokens)**: Latency of the decode phase iterations.
- **End-to-End Latency**: Total time from request arrival to final token generation.
- **Scheduling Delay**: Time requests spend in the queue before processing.

**Output Files:**
- `request_metrics.csv`: Detailed per-request timing.
- `batch_metrics.csv`: Statistics on dynamic batching efficiency.
- `chrome_trace.json`: Timeline visualization of the simulation.

**Sources:** [vidur-alibabacloud/README.md:49-55](), [vidur-alibabacloud/examples/vidur-ali-scenarios/run_scenarios.sh:108-113](), [vidur-alibabacloud/tests/test_tutorial_report_cn.md:121]()

---

# Page: Core Simulation Engine

# Core Simulation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/system/Sys.cc](astra-sim-alibabacloud/astra-sim/system/Sys.cc)
- [astra-sim-alibabacloud/astra-sim/system/Sys.hh](astra-sim-alibabacloud/astra-sim/system/Sys.hh)

</details>



## Purpose and Scope

The **astra-sim-alibabacloud** component serves as SimAI's central simulation engine. This discrete-event simulation engine coordinates all aspects of workload execution, from parsing layer configurations to scheduling collective communications and managing interactions with network/memory backends.

The engine's architecture consists of four primary subsystems:

| Subsystem | Primary Classes | Responsibility | Documentation |
|-----------|----------------|----------------|---------------|
| **System Orchestration** | `Sys`, `SchedulerUnit` | Event scheduling, resource coordination, global state management | See [System Orchestration (Sys)](#5.1) |
| **Workload Management** | `Workload`, `Layer` | Parse workload files, execute training loops, manage layer lifecycle | See [Workload and Layer Management](#5.2) |
| **Event & Scheduling** | Event queue, stream lists, `QueueLevels` | Discrete-event simulation, stream scheduling, queue management | See [Event System and Scheduling](#5.3) |
| **Network Abstraction** | `AstraNetworkAPI`, backend implementations | Abstract send/recv operations across Analytical/NS-3/Physical modes | See [Network Abstraction Layer](#5.4) |

This page provides an architectural overview showing how these subsystems interact. Detailed documentation for each subsystem is available in the child pages listed above.

**Key Files**: 
- [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1-2116]()
- [astra-sim-alibabacloud/astra-sim/system/Sys.hh:1-408]()

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1-117](), [astra-sim-alibabacloud/astra-sim/system/Sys.hh:57-408]()

## High-Level Architecture

The simulation engine implements a layered architecture with clear separation of concerns. The `AstraSim::Sys` class acts as the central coordinator, orchestrating interactions between workload execution, event scheduling, stream management, and backend communication.

**Core Engine Component Relationships**

```mermaid
graph TB
    subgraph External["External Inputs"]
        WorkloadFile["Workload File<br/>Layer specifications<br/>Parallelism config"]
        SystemConfig["System Config<br/>Topology<br/>Collective algorithms"]
    end
    
    subgraph SysCore["Sys (Central Orchestrator)"]
        SysInstance["Sys instance<br/>id, npu_offset<br/>physical_dims<br/>queues_per_dim"]
    end
    
    subgraph Workload["Workload Subsystem (Page 5.2)"]
        WorkloadObj["Workload*<br/>workload"]
        Layers["vector&lt;Layer*&gt;<br/>layers"]
        CurrentState["LoopState<br/>current_state"]
    end
    
    subgraph EventSched["Event & Scheduling (Page 5.3)"]
        EventQueue["event_queue<br/>map&lt;Tick, list&lt;tuple&gt;&gt;"]
        SchedulerUnit["SchedulerUnit*<br/>scheduler_unit"]
        ReadyList["ready_list<br/>list&lt;BaseStream*&gt;"]
        ActiveStreams["active_Streams<br/>map&lt;int, list&lt;BaseStream*&gt;&gt;"]
    end
    
    subgraph NetworkAbstract["Network Abstraction (Page 5.4)"]
        NI["AstraNetworkAPI* NI"]
        AnalyticalBackend["AnalyticalNetwork"]
        NS3Backend["ASTRASimNetwork"]
        PhysicalBackend["PhysicalNetwork"]
    end
    
    subgraph CollectiveGen["Collective Generation"]
        LogicalTopo["logical_topologies<br/>AllReduce/AllGather/etc"]
        CollectiveImpl["CollectiveImplementation<br/>Ring/Tree/NcclFlowModel"]
        MockNccl["MockNcclComm<br/>Flow model generation"]
    end
    
    WorkloadFile --> WorkloadObj
    SystemConfig --> SysInstance
    
    SysInstance --> WorkloadObj
    SysInstance --> EventQueue
    SysInstance --> SchedulerUnit
    SysInstance --> NI
    SysInstance --> LogicalTopo
    
    WorkloadObj --> Layers
    WorkloadObj --> CurrentState
    
    Layers -->|"issue_collective()"| LogicalTopo
    LogicalTopo -->|"generate_collective()"| EventQueue
    CollectiveImpl --> LogicalTopo
    MockNccl --> CollectiveImpl
    
    EventQueue --> SchedulerUnit
    SchedulerUnit --> ReadyList
    SchedulerUnit --> ActiveStreams
    
    ActiveStreams -->|"sim_send()/sim_recv()"| NI
    
    NI -.->|"Mode: Analytical"| AnalyticalBackend
    NI -.->|"Mode: Simulation"| NS3Backend
    NI -.->|"Mode: Physical"| PhysicalBackend
```

**Key Design Principles**:
1. **Mode-Agnostic Core**: The `Sys` class logic remains identical across Analytical/Simulation/Physical modes; only the `AstraNetworkAPI` backend changes.
2. **Event-Driven Execution**: All simulation progress occurs through the `event_queue`, enabling precise timing control.
3. **Stream-Based Parallelism**: Communication operations are decomposed into `BaseStream` objects managed through multi-queue scheduling.
4. **Hierarchical Collective Generation**: Layer operations → DataSet → StreamBaseline → CollectivePhase → Algorithm-specific implementations.

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.hh:57-406](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:119-316]()

## Sys Class: Central Orchestrator

The `Sys` class serves as the simulation engine's primary coordinator. Each simulated NPU/GPU instantiates one `Sys` object, which manages local state and coordinates with other nodes through network communication.

**Sys Class Key Member Variables**

| Category | Member Variables | Type | Purpose |
|----------|-----------------|------|---------|
| **Identity** | `id`, `npu_offset`, `total_nodes` | `int` | Node identification and global topology |
| **Backend APIs** | `NI`, `MEM` | `AstraNetworkAPI*`, `AstraMemoryAPI*` | Communication and memory operation backends |
| **Workload Execution** | `workload`, `memBus` | `Workload*`, `MemBus*` | Layer execution and memory bus modeling |
| **Event Management** | `event_queue`, `pending_events` | `map<Tick, list<tuple>>`, `uint64_t` | Discrete-event simulation state |
| **Stream Scheduling** | `scheduler_unit`, `ready_list`, `active_Streams` | `SchedulerUnit*`, `list<BaseStream*>`, `map<int, list<>>` | Stream admission control and queue management |
| **Collective Framework** | `logical_topologies` | `map<string, LogicalTopology*>` | Collective algorithm selection and flow generation |
| **Configuration** | `physical_dims`, `queues_per_dim`, `scheduling_policy` | `vector<int>`, `vector<int>`, `SchedulingPolicy` | System topology and scheduling parameters |

**Sys Constructor Signature** ([astra-sim-alibabacloud/astra-sim/system/Sys.cc:119-141]()):
The constructor initializes all subsystems in sequence. Key initialization steps include:
1. Parse configuration parameters and set defaults ([astra-sim-alibabacloud/astra-sim/system/Sys.cc:142-196]()).
2. Create `SchedulerUnit` and `QueueLevels` for stream management ([astra-sim-alibabacloud/astra-sim/system/Sys.cc:247-253]()).
3. Initialize `logical_topologies` for each collective type ([astra-sim-alibabacloud/astra-sim/system/Sys.cc:255-262]()).
4. Call `NI->sim_init()` and create `MemBus` ([astra-sim-alibabacloud/astra-sim/system/Sys.cc:273-284]()).
5. Create `Workload` object to parse workload file ([astra-sim-alibabacloud/astra-sim/system/Sys.cc:285-293]()).
6. Initialize MockNccl groups and communicators for NS-3/Physical modes ([astra-sim-alibabacloud/astra-sim/system/Sys.cc:299-309]()).

For details, see [System Orchestration (Sys)](#5.1).

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.hh:57-228](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:119-316]()

## Workload and Layer Management

The workload subsystem manages the execution of training or inference workloads. The `Workload` class parses workload files and coordinates layer-by-layer execution through a training loop state machine.

**Workload Execution Flow**

```mermaid
graph LR
    subgraph WorkloadParsing["Workload Initialization"]
        WorkloadFile["Workload file<br/>text format"]
        WorkloadConstructor["Workload::Workload()<br/>Parse file"]
        LayerObjects["vector&lt;Layer*&gt; layers<br/>One per layer"]
    end
    
    subgraph LayerExecution["Layer Execution Loop"]
        FireWorkload["Workload::fire()<br/>Start execution"]
        LoopState["current_state<br/>Forward_Pass<br/>Input_Gradient<br/>Weight_Gradient"]
        CurrentIndex["index<br/>Current layer"]
        LayerFire["layers[index]-&gt;fire()<br/>Execute layer"]
    end
    
    subgraph LayerOperations["Layer Class Operations"]
        ComputeForward["Forward pass compute<br/>register_event()"]
        CollectiveCall["issue_collective()<br/>generate_all_reduce()<br/>generate_reduce_scatter()"]
        ComputeBackward["Backward pass compute<br/>weight updates"]
    end
    
    WorkloadFile --> WorkloadConstructor
    WorkloadConstructor --> LayerObjects
    FireWorkload --> LoopState
    LoopState --> CurrentIndex
    CurrentIndex --> LayerFire
    LayerFire --> ComputeForward
    LayerFire --> CollectiveCall
    LayerFire --> ComputeBackward
```

The workload subsystem integrates with `Sys` through `sys->register_event()` for compute operations and collective generation calls like `sys->generate_all_reduce()`.

For details, see [Workload and Layer Management](#5.2).

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:285-298](), [astra-sim-alibabacloud/astra-sim/system/Sys.hh:139-140]()

## Event System and Scheduling

The engine implements a discrete-event simulation architecture where simulation progress is driven by an `event_queue`. Communication operations are managed as `BaseStream` objects that are admitted and scheduled by the `SchedulerUnit`.

**Event and Stream Scheduling Architecture**

```mermaid
graph TB
    subgraph EventQueue["Event Queue (Sys.hh:156)"]
        Map["map&lt;Tick, list&lt;tuple&gt;&gt; event_queue"]
        CallEvents["Sys::call_events()<br/>Process current Tick"]
    end
    
    subgraph Scheduler["SchedulerUnit (Sys.hh:59)"]
        ReadyList["list&lt;BaseStream*&gt; ready_list"]
        ActiveStreams["map&lt;int, list&lt;BaseStream*&gt;&gt; active_Streams"]
        ScheduleFunc["Sys::schedule(num)<br/>Admit streams to queues"]
    end
    
    subgraph Dispatcher["Event Dispatcher (Sys.cc:2018)"]
        HandleEvent["Sys::handleEvent()<br/>Static callback"]
        TypeSwitch["switch(EventType)"]
    end
    
    CallEvents --> Map
    Map --> Dispatcher
    Dispatcher --> TypeSwitch
    TypeSwitch -->|"PacketReceived"| ActiveStreams
    ScheduleFunc --> ReadyList
    ReadyList --> ActiveStreams
```

Key features include:
- **`try_register_event()`**: Schedules future callbacks at specific simulation ticks ([astra-sim-alibabacloud/astra-sim/system/Sys.cc:1948-1980]()).
- **`SchedulerUnit`**: Manages admission control and queue thresholds for communication streams ([astra-sim-alibabacloud/astra-sim/system/Sys.cc:902-985]()).

For details, see [Event System and Scheduling](#5.3).

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1669-1694](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:902-985](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1988-2017]()

## Network Abstraction Layer

The `AstraNetworkAPI` provides a mode-agnostic interface for communication. The engine supports different backends (Analytical, NS-3, Physical) by delegating `sim_send` and `sim_recv` calls to specific implementations.

**Network Wrapper Logic**:
- **`sim_send()`**: Manages a `pending_sends` queue to prevent concurrent sends to the same destination/tag pair ([astra-sim-alibabacloud/astra-sim/system/Sys.cc:473-534]()).
- **Rendezvous Protocol**: Supports a two-phase handshake for large message transfers to ensure receiver readiness ([astra-sim-alibabacloud/astra-sim/system/Sys.cc:442-472]()).

For details, see [Network Abstraction Layer](#5.4).

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:473-632](), [astra-sim-alibabacloud/astra-sim/system/Sys.hh:225-226]()

---

# Page: System Orchestration (Sys)

# System Orchestration (Sys)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/system/Common.hh](astra-sim-alibabacloud/astra-sim/system/Common.hh)
- [astra-sim-alibabacloud/astra-sim/system/Sys.cc](astra-sim-alibabacloud/astra-sim/system/Sys.cc)
- [astra-sim-alibabacloud/astra-sim/system/Sys.hh](astra-sim-alibabacloud/astra-sim/system/Sys.hh)

</details>



The `Sys` class is the central orchestrator and coordinator for the entire astra-sim-alibabacloud simulation engine. It manages the event-driven simulation lifecycle, coordinates resource access across network and memory interfaces, schedules workload execution through streams, and integrates collective communication via MockNccl. 

For information about workload execution and layer management, see [Workload and Layer Management](5.2). For details on the event scheduling internals, see [Event System and Scheduling](5.3). For network communication abstractions, see [Network Abstraction Layer](5.4).

---

## Core Responsibilities

The `Sys` class serves as the central hub that orchestrates five primary responsibilities:

| Responsibility | Description | Key Methods |
|---|---|---|
| **Event Management** | Maintains time-ordered event queue and drives simulation forward | `try_register_event()`, `call_events()`, `handleEvent()` |
| **Resource Coordination** | Integrates Network (NI), Memory (MEM), Workload, MemBus | Constructor, `iterate()` |
| **Stream Scheduling** | Manages stream lifecycle from ready_list to active execution | `schedule()`, `proceed_to_next_vnet_baseline()` |
| **Communication Interface** | Provides sim_send/sim_recv APIs with rendezvous support | `sim_send()`, `sim_recv()`, `front_end_sim_send()` |
| **Collective Generation** | Generates multi-phase collective communication patterns | `generate_all_reduce()`, `generate_collective()`, `generate_collective_phase()` |

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.hh:57-406](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:119-317]()

---

## System Architecture Overview

```mermaid
graph TB
    subgraph External["External Interfaces"]
        NI["AstraNetworkAPI (NI)<br/>Network Backend"]
        MEM["AstraMemoryAPI (MEM)<br/>Memory Backend"]
    end
    
    subgraph SysCore["Sys Class (Central Orchestrator)"]
        EventQ["event_queue<br/>Map:Tick, EventList"]
        ReadyList["ready_list<br/>List:BaseStream*"]
        ActiveStreams["active_Streams<br/>Map:int, List:BaseStream*"]
        PendingSends["pending_sends<br/>Map:pair:dst,tag, List"]
    end
    
    subgraph Components["Managed Components"]
        Workload["Workload<br/>Layer Execution"]
        MemBus["MemBus<br/>Bus Bandwidth Model"]
        SchedUnit["SchedulerUnit<br/>Stream Scheduler"]
        QueueLvl["QueueLevels<br/>Queue Selection"]
    end
    
    subgraph MockNcclIntegration["MockNccl Integration"]
        GlobalGroup["GlobalGroup<br/>MockNcclGroup"]
        MockComms["mock_nccl_comms<br/>Map:ParallelStrategy, MockNcclComm"]
    end
    
    subgraph Topology["Logical Topologies"]
        TopoMap["logical_topologies<br/>Map:string, LogicalTopology"]
        ImplPerDim["*_implementation_per_dimension<br/>CollectiveImplementation vectors"]
    end
    
    NI --> SysCore
    MEM --> SysCore
    
    SysCore --> Workload
    SysCore --> MemBus
    SysCore --> SchedUnit
    SysCore --> QueueLvl
    
    SysCore --> MockComms
    MockComms --> GlobalGroup
    
    SysCore --> TopoMap
    SysCore --> ImplPerDim
    
    EventQ -.->|"drives"| ReadyList
    ReadyList -.->|"scheduled to"| ActiveStreams
    ActiveStreams -.->|"execute via"| NI
```

**Diagram: Sys Class as Central Orchestrator**

The `Sys` class sits at the center, integrating network and memory backends while managing internal components like Workload, SchedulerUnit, and logical topologies. The event queue drives the simulation forward, moving streams from `ready_list` to active execution.

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.hh:86-155](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:119-185]()

---

## Initialization Sequence

```mermaid
sequenceDiagram
    participant Client
    participant Sys
    participant NI as "AstraNetworkAPI"
    participant Components as "Workload/MemBus/Scheduler"
    participant MockNccl as "MockNccl System"
    
    Client->>Sys: "Sys(NI, MEM, id, ...)"
    
    Sys->>Sys: "post_process_inputs()"
    Note over Sys: Parse collective implementations<br/>from string inputs
    
    Sys->>Sys: "Create queues & dimensions"
    Note over Sys: Initialize active_Streams map<br/>stream_priorities map
    
    Sys->>Components: "new SchedulerUnit(...)"
    Sys->>Components: "new QueueLevels(...)"
    Sys->>Components: "new MemBus(...)"
    
    Sys->>Sys: "Create logical_topologies"
    Note over Sys: AllReduce, ReduceScatter<br/>AllGather, AllToAll
    
    Sys->>NI: "sim_init(MEM)"
    
    Sys->>Components: "new Workload(...)"
    
    alt NS3_MTP or PHY_MTP
        Sys->>MockNccl: "mock_nccl_grobal_group_init()"
        MockNccl-->>Sys: GlobalGroup created
        Sys->>MockNccl: "mock_nccl_comms_init()"
        MockNccl-->>Sys: Comms for TP/DP/EP created
    end
    
    Sys->>Sys: "initialized = true"
    Sys-->>Client: "Sys object ready"
```

**Diagram: Sys Initialization Sequence**

The constructor follows a specific initialization order: first processing configuration inputs, then creating internal data structures, followed by component instantiation (`SchedulerUnit`, `QueueLevels`, `MemBus`, `Workload`), and finally `MockNccl` integration for multi-node simulations.

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:119-317](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1355-1398]()

---

## Key Data Structures

### Static Members and Global State

```cpp
// Global coordination across all Sys instances
static Tick offset                           // Time offset for synchronized ticks
static std::vector<Sys*> all_generators      // All Sys instances (one per NPU)
static uint8_t* dummy_data                   // Shared dummy buffer
static std::atomic<bool> g_sys_inCriticalSection  // For thread-safe critical sections
```
[astra-sim-alibabacloud/astra-sim/system/Sys.cc:40-43]()

### Event Management

```cpp
std::map<Tick, std::list<std::tuple<Callable*, EventType, CallData*>>> event_queue
uint64_t pending_events                      // Count of pending events
```
The `event_queue` maps simulation ticks to lists of events scheduled for that time. Each event contains a callable object, event type, and optional call data. [astra-sim-alibabacloud/astra-sim/system/Sys.hh:156-157]()

### Stream Management

```cpp
std::list<BaseStream*> ready_list                          // Streams ready to be scheduled
std::map<int, std::list<BaseStream*>> active_Streams       // Active streams per queue
std::map<int, std::list<int>> stream_priorities            // Priority tracking per queue
int first_phase_streams                                     // Streams in first phase
int total_running_streams                                   // Currently running streams
```
[astra-sim-alibabacloud/astra-sim/system/Sys.hh:142-150]()

### Communication State

```cpp
std::map<std::pair<int, int>, std::list<SimSendCaller*>> pending_sends
std::map<std::pair<int, int>, bool> is_there_pending_sends
```
The `pending_sends` map tracks queued send operations indexed by `(destination, tag)` pairs, implementing flow control to prevent overwhelming the network interface. [astra-sim-alibabacloud/astra-sim/system/Sys.hh:225-226]()

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.hh:156-227](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:40-43]()

---

## SchedulerUnit: Stream Scheduling Controller

The `SchedulerUnit` inner class manages the lifecycle of streams across multiple queues and dimensions.

```mermaid
graph LR
    subgraph SchedulerUnit["SchedulerUnit State"]
        RunningStreams["running_streams<br/>Map: queue_id -> count"]
        StreamPointer["stream_pointer<br/>Map: queue_id -> iterator"]
        QueueToDim["queue_id_to_dimension<br/>Map: queue_id -> dimension"]
        LatencyPerDim["latency_per_dimension<br/>Vector: accumulated latency"]
        Usage["usage<br/>Vector: UsageTracker per dim"]
    end
    
    NotifyAdded["notify_stream_added(vnet)"]
    NotifyRemoved["notify_stream_removed(vnet)"]
    NotifyReady["notify_stream_added_into_ready_list()"]
    
    NotifyAdded --> RunningStreams
    NotifyAdded --> StreamPointer
    NotifyAdded -.->|"init() streams up to<br/>queue_threshold"| ActiveStreams["active_Streams"]
    
    NotifyRemoved --> RunningStreams
    NotifyRemoved --> LatencyPerDim
    NotifyRemoved -.->|"trigger schedule()"| Schedule["Sys::schedule()"]
    
    NotifyReady -.->|"if capacity available"| Schedule
```

**Diagram: SchedulerUnit State Management**

### Key Methods

| Method | Purpose | Behavior |
|---|---|---|
| `notify_stream_added(vnet)` | Stream added to a queue | Initializes streams up to `queue_threshold`, updates `running_streams` counter |
| `notify_stream_removed(vnet, running_time)` | Stream removed from queue | Decrements counter, accumulates latency, triggers scheduling if capacity available |
| `notify_stream_added_into_ready_list()` | New stream in ready_list | Triggers `schedule()` if below `ready_list_threshold` |
| `get_average_latency_per_dimension()` | Query performance | Returns average latency per dimension |

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.hh:59-84](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:902-994]()

---

## Event-Driven Simulation Flow

```mermaid
sequenceDiagram
    participant Client
    participant Sys
    participant EventQ as "event_queue"
    participant NI as "AstraNetworkAPI"
    
    Client->>Sys: "register_event(callable, event, data, cycles)"
    Sys->>Sys: "try_register_event()"
    
    alt event_queue[tick] doesn't exist
        Sys->>EventQ: "Create new list at tick"
        Sys->>NI: "sim_schedule(time, handleEvent, data)"
    end
    
    Sys->>EventQ: "Add (callable, event, data) tuple"
    Sys->>Sys: "pending_events++"
    
    Note over NI: Time advances to scheduled tick
    
    NI->>Sys: "handleEvent(arg)"
    Sys->>Sys: "Check EventType"
    
    alt EventType::CallEvents
        Sys->>Sys: "call_events()"
        Sys->>EventQ: "Get events at boostedTick()"
        loop For each (callable, event, data)
            Sys->>Sys: "callable->call(event, data)"
            Sys->>Sys: "pending_events--"
        end
        Sys->>EventQ: "Clear and erase entry"
    else EventType::PacketReceived
        Sys->>Sys: "owner->consume(data)"
    else EventType::PacketSent
        Sys->>Sys: "Process pending_sends queue"
    end
```

**Diagram: Event Scheduling and Processing Flow**

### Event Registration

Events are registered via `try_register_event()` which:
1. Converts `cycles` to a future tick using `boostedTick() + cycles` [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1942-1944]()
2. Adds the event tuple to `event_queue[tick]` [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1969]()
3. If this is the first event at that tick, schedules via `NI->sim_schedule()` [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1966]()
4. Increments `pending_events` counter [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1972]()

### Event Processing

The static method `handleEvent()` dispatches events based on `EventType`:

| EventType | Handler | Purpose |
|---|---|---|
| `CallEvents` | `call_events()` | Process all callable events at current tick |
| `PacketReceived` | `owner->consume()` | Deliver received packet to owning stream |
| `PacketSent` | Pending sends processing | Handle send completion, trigger queued sends |
| `RendezvousSend` | Complete rendezvous | Finalize two-phase rendezvous send |
| `RendezvousRecv` | Complete rendezvous | Finalize two-phase rendezvous receive |

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1934-1981](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:2018-2108](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1669-1695]()

---

## Stream Lifecycle Management

```mermaid
stateDiagram-v2
    [*] --> Created: "generate_collective() creates StreamBaseline"
    Created --> ReadyList: "insert_into_ready_list()"
    ReadyList --> Scheduled: "schedule() called"
    Scheduled --> Active: "proceed_to_next_vnet_baseline()"
    Active --> Active: "stream->init() on phases"
    Active --> NextPhase: "phase completes"
    NextPhase --> Active: "more phases_to_go"
    NextPhase --> Finished: "phases_to_go.empty()"
    Finished --> [*]: "delete stream"
    
    note right of ReadyList
        notify_stream_added_into_ready_list()
        triggers scheduling
    end note
    
    note right of Active
        Stream inserted into
        active_Streams[queue_id]
    end note
```

**Diagram: Stream State Transitions**

### Stream Insertion and Scheduling

The `schedule(num)` method moves up to `num` streams from `ready_list` to active execution: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1992-2017]()

### Phase Transitions

The `proceed_to_next_vnet_baseline()` method handles stream phase transitions:

1. **Cleanup Previous Phase**: Remove stream from `active_Streams[previous_queue_id]` [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1730-1731]()
2. **Check Completion**: If `phases_to_go.empty()`, notify dataset and delete stream [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1733-1763]()
3. **Setup Next Phase**: Pop next phase, set `current_queue_id`, initialize state [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1765-1778]()
4. **Insert to Active**: Add to `active_Streams[current_queue_id]` [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1785]()
5. **Notify Scheduler**: Call `notify_stream_removed()` then `notify_stream_added()` [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1728-1798]()

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1992-2017](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1717-1800](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1802-1878]()

---

## Communication Interface

### Send/Receive APIs

```mermaid
graph TB
    FrontEndSend["front_end_sim_send()"]
    FrontEndRecv["front_end_sim_recv()"]
    
    RendezvousSend["rendezvous_sim_send()"]
    RendezvousRecv["rendezvous_sim_recv()"]
    
    SimSend["sim_send()"]
    SimRecv["sim_recv()"]
    
    NI_Send["NI->sim_send()"]
    NI_Recv["NI->sim_recv()"]
    
    FrontEndSend -->|"if rendezvous_enabled"| RendezvousSend
    FrontEndSend -->|"else"| SimSend
    
    FrontEndRecv -->|"if rendezvous_enabled"| RendezvousRecv
    FrontEndRecv -->|"else"| SimRecv
    
    SimSend -->|"delay == 0"| NI_Send
    SimSend -->|"delay > 0"| EventSchedule["register_event(SimSendCaller)"]
    
    SimRecv -->|"delay == 0"| NI_Recv
    SimRecv -->|"delay > 0"| EventSchedule2["register_event(SimRecvCaller)"]
    
    RendezvousSend --> RendezvousHandshake["sim_recv(rendezvous_size)<br/>with new tag"]
    RendezvousRecv --> RendezvousHandshake2["sim_send(rendezvous_size)<br/>with new tag"]
```

**Diagram: Communication API Hierarchy**

### Send Flow Control

The `sim_send()` method implements flow control to prevent overwhelming the network: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:485-502]()

### Rendezvous Protocol

For large messages, rendezvous protocol splits communication into two phases:

1. **Receiver posts receive** with `rendezvous_sim_recv()`, which internally posts a **send** of `rendezvous_size` bytes (8192) with `tag + 500000000` [astra-sim-alibabacloud/astra-sim/system/Sys.cc:596-601]()
2. **Sender posts send** with `rendezvous_sim_send()`, which internally posts a **receive** for the handshake [astra-sim-alibabacloud/astra-sim/system/Sys.cc:562-566]()
3. After handshake completes, actual data transfer proceeds.

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:442-553](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:554-632](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:2063-2101]()

---

## Collective Communication Generation

```mermaid
graph TB
    Layer["Layer calls<br/>issue_comm_all_reduce()"]
    
    Layer --> GenerateAR["Sys::generate_all_reduce()"]
    GenerateAR --> GenerateColl["generate_collective()"]
    
    GenerateColl --> ChunkLoop["Loop: chunk data into streams"]
    
    ChunkLoop --> DimLoop["Loop: dimensions involved"]
    
    DimLoop --> GenPhase["generate_collective_phase()"]
    
    GenPhase --> CheckImpl{"Check collective_implementation->type"}
    
    CheckImpl -->|"Ring"| RingAlgo["new Ring(...)"]
    CheckImpl -->|"DoubleBinaryTree"| DBTAlgo["new DoubleBinaryTreeAllReduce(...)"]
    CheckImpl -->|"HalvingDoubling"| HDAlgo["new HalvingDoubling(...)"]
    CheckImpl -->|"NcclFlowModel"| NcclFlow["NcclTreeFlowModel with<br/>flow models from MockNccl"]
    
    NcclFlow --> GetNcclInfo["get_nccl_Info()<br/>determine algorithm"]
    GetNcclInfo --> GenFlowModel["generate_flow_model()<br/>from MockNcclComm"]
    
    GenPhase --> CollectivePhase["CollectivePhase object"]
    CollectivePhase --> PhaseList["Add to phases_to_go list"]
    
    PhaseList --> CreateStream["new StreamBaseline()"]
    CreateStream --> AddDataSet["Add to DataSet"]
    
    AddDataSet --> ReadyList["insert_into_ready_list()"]
```

**Diagram: Collective Communication Generation Flow**

### Multi-Dimensional Collective Decomposition

The `generate_collective()` method decomposes a collective operation into phases across multiple dimensions: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1421-1668]()

### CollectivePhase Creation

The `generate_collective_phase()` method creates algorithm-specific implementations, including `NcclTreeFlowModel` which uses flow patterns derived from `MockNccl`. [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1171-1313]()

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1421-1668](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1099-1321](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1027-1098]()

---

## MockNccl Integration

```mermaid
graph TB
    subgraph GlobalInit["Global Initialization"]
        GlobalGroup["GlobalGroup<br/>(MockNcclGroup)<br/>One per simulation"]
    end
    
    subgraph PerSysInit["Per-Sys Initialization"]
        InitComms["mock_nccl_comms_init()"]
        InitComms --> CreateTP["Create TP comm if TP_size > 1"]
        InitComms --> CreateDP["Create DP comm if DP_size > 1"]
        InitComms --> CreateEP["Create EP comm if EP_size > 1"]
    end
    
    subgraph CommUsage["Per-Collective Usage"]
        GenCollective["generate_collective_phase()"]
        GenCollective --> GetInfo["get_nccl_Info(comm_ps, size, type)"]
        GenCollective --> GenFlow["generate_flow_model(comm_ps, size, type)"]
        
        GetInfo --> MockNcclComm1["mock_nccl_comms[comm_ps]<br/>->get_algo_proto_info()"]
        GenFlow --> MockNcclComm2["mock_nccl_comms[comm_ps]<br/>->get_flow_model()"]
    end
    
    GlobalInit --> PerSysInit
    PerSysInit --> CommUsage
```

**Diagram: MockNccl Integration Layers**

### Initialization Sequence

**Global Group Initialization** (`mock_nccl_grobal_group_init()`): [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1355-1398]()

**Per-Communicator Initialization** (`mock_nccl_comms_init()`): [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1400-1419]()

### Flow Model Generation

During collective generation, `generate_flow_model()` queries the appropriate communicator for `SingleFlow` structures defining the send/recv patterns. [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1171-1313]()

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1355-1398](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1400-1419](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1171-1313]()

---

## Critical Sections and Thread Safety

The `sysCriticalSection` inner class provides RAII-based mutual exclusion for multi-threaded simulations (NS3_MTP, PHY_MTP builds): [astra-sim-alibabacloud/astra-sim/system/Sys.hh:378-395]()

The atomic boolean `g_sys_inCriticalSection` ensures only one thread modifies shared state at a time. [astra-sim-alibabacloud/astra-sim/system/Sys.cc:40]()

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.hh:378-395](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1184-1189](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1959-1970]()

---

## Simulation Termination

```mermaid
stateDiagram-v2
    [*] --> Running: "Sys initialized"
    Running --> CheckTermination: "call_events() completes"
    
    CheckTermination --> Running: "More events pending"
    CheckTermination --> Cleanup: "finished_workloads==1 &&<br/>event_queue.empty() &&<br/>pending_sends.empty()"
    
    Cleanup --> DeleteComponents: "Delete workload, scheduler,<br/>topologies, etc."
    Cleanup --> ClearAllGenerators: "all_generators[id] = nullptr"
    
    ClearAllGenerators --> CheckAllNull: "Check all_generators"
    CheckAllNull --> ExitSimLoop: "All instances deleted"
    
    ExitSimLoop --> [*]: "NI->sim_finish()"
```

**Diagram: Simulation Termination Flow**

### Destructor Cleanup

The `~Sys()` destructor performs ordered cleanup of internal components and checks if the global simulation loop should exit. [astra-sim-alibabacloud/astra-sim/system/Sys.cc:45-117]()

### Exit Conditions

The simulation terminates when:
- `finished_workloads == 1` (workload completed)
- `event_queue.size() == 0` (no pending events)
- `pending_sends.size() == 0` (no pending communications)

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:45-117](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1690-1693](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:2073-2077](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1696-1702]()

---

## Configuration and Parsing

The `Sys` class supports configuration via system input files parsed by `post_process_inputs()` and `parse_var()`: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:709-813]()

### Algorithm String Parsing

The `generate_collective_implementation_from_input()` method parses underscore-separated algorithm strings to allow per-dimension algorithm specification. [astra-sim-alibabacloud/astra-sim/system/Sys.cc:661-708]()

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:867-901](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:709-813](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:661-708]()

---

## Memory Access Interface

The `Sys` class provides memory read/write interfaces that delegate to `AstraMemoryAPI`: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:633-648]()

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:633-648]()

---

## Static Utility Methods

### Time Coordination

The `boostedTick()` method provides a global simulation time that all `Sys` instances use for event scheduling by querying the network interface. [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1703-1716]()

Sources: [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1703-1716](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:995-1008](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1012-1022]()

---

# Page: Workload and Layer Management

# Workload and Layer Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h](astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h)
- [astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc](astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc)
- [astra-sim-alibabacloud/astra-sim/workload/CSVWriter.cc](astra-sim-alibabacloud/astra-sim/workload/CSVWriter.cc)
- [astra-sim-alibabacloud/astra-sim/workload/Layer.cc](astra-sim-alibabacloud/astra-sim/workload/Layer.cc)
- [astra-sim-alibabacloud/astra-sim/workload/Layer.hh](astra-sim-alibabacloud/astra-sim/workload/Layer.hh)
- [astra-sim-alibabacloud/astra-sim/workload/Workload.cc](astra-sim-alibabacloud/astra-sim/workload/Workload.cc)

</details>



The Workload and Layer classes form the core workload execution subsystem within astra-sim-alibabacloud. The `Workload` class orchestrates neural network training execution across multiple layers, managing training passes and coordinating with the system scheduler. The `Layer` class encapsulates individual layer operations, including compute timing, communication patterns, and performance tracking.

This page describes the architecture, lifecycle, and execution mechanisms of these classes. For system-level orchestration, see page 5.1. For event scheduling details, see page 5.3. For network communication APIs, see page 5.4.

## Workload Class Architecture

The `Workload` class [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:28-143]() manages the execution of neural network training or inference workloads. It maintains an array of `Layer` objects, tracks execution state through a finite state machine, and coordinates with the `Sys` class for event scheduling and resource management.

```mermaid
graph TB
    WorkloadClass["Workload"]
    
    subgraph "Core Data Members"
        LayersArray["Layer** layers<br/>Dynamic array of Layer pointers"]
        GeneratorPtr["Sys* generator<br/>Reference to system orchestrator"]
        CSVWriters["CSVWriter* detailed<br/>CSVWriter* end_to_end<br/>CSVWriter* dimension_utilization"]
        Size["int SIZE<br/>Number of layers"]
    end
    
    subgraph "Execution State Variables"
        CurrentState["LoopState current_state<br/>Forward_Pass | Weight_Gradient | Input_Gradient | Forward_In_BackPass"]
        Counter["int counter<br/>Computation delay counter"]
        Index["int index<br/>Current layer index"]
        PassCounter["int pass_counter<br/>Training pass counter"]
        TotalPass["int TOTAL_PASS<br/>Total training passes"]
        CollectiveIssued["bool collective_issued<br/>Communication state flag"]
    end
    
    subgraph "Parallelism Configuration"
        ParallelismPolicy["ParallelismPolicy parallelismPolicy<br/>Execution strategy enum"]
        ModelParallelNPU["int model_parallel_npu_group<br/>Tensor parallel size"]
        ExpertParallelNPU["int expert_parallel_npu_group<br/>Expert parallel size"]
        PipelineModelParallel["int pipeline_model_parallelism<br/>Pipeline parallel size"]
        VPP["int vpp<br/>Virtual pipeline parallel"]
        GA["int GA<br/>Gradient accumulation"]
        AllGPUs["int all_gpus<br/>Total GPU count"]
    end
    
    subgraph "Core Methods"
        CallMethod["call(EventType event, CallData* data)<br/>Main execution loop"]
        InitializeWorkload["initialize_workload(string name)<br/>Parse workload configuration"]
        IterateMethods["iterate_hybrid_parallel_Transformer()<br/>iterate_hybrid_parallel_Transformer_fwd_in_bckwd()<br/>iterate_hybrid_parallel_DLRM()<br/>iterate_data_parallel()"]
        ReportMethod["report()<br/>Generate performance statistics"]
        CheckForSimEnd["check_for_sim_end()<br/>Check simulation completion"]
    end
    
    WorkloadClass --> LayersArray
    WorkloadClass --> GeneratorPtr
    WorkloadClass --> CSVWriters
    WorkloadClass --> Size
    WorkloadClass --> CurrentState
    WorkloadClass --> Counter
    WorkloadClass --> Index
    WorkloadClass --> PassCounter
    WorkloadClass --> TotalPass
    WorkloadClass --> CollectiveIssued
    WorkloadClass --> ParallelismPolicy
    WorkloadClass --> ModelParallelNPU
    WorkloadClass --> ExpertParallelNPU
    WorkloadClass --> PipelineModelParallel
    WorkloadClass --> VPP
    WorkloadClass --> GA
    WorkloadClass --> AllGPUs
    WorkloadClass --> CallMethod
    WorkloadClass --> InitializeWorkload
    WorkloadClass --> IterateMethods
    WorkloadClass --> ReportMethod
    WorkloadClass --> CheckForSimEnd
```

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:12-77](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:28-143]()

### Initialization and Configuration

The workload initialization process parses configuration files to extract parallelism strategy and layer specifications:

| Configuration Parameter | Description | Code Reference |
|------------------------|-------------|----------------|
| `parallelismPolicy` | Execution strategy (Transformer, DLRM, etc.) | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1168]() |
| `model_parallel_npu_group` | Tensor parallelism size | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1175]() |
| `expert_parallel_npu_group` | Expert parallelism size | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1180]() |
| `pipeline_model_parallelism` | Pipeline parallelism size | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1182]() |
| `SIZE` | Number of layers in the model | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1279]() |

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1134-1280]()

## Layer Class Architecture

The `Layer` class [astra-sim-alibabacloud/astra-sim/workload/Layer.hh:28-170]() represents individual neural network layers. Each layer encapsulates three phases of computation (forward pass, input gradient, weight gradient) and their associated collective communication operations. Layers track performance metrics and manage `DataSet` objects for in-flight communications.

```mermaid
graph TB
    LayerClass["Layer"]
    
    subgraph "Identity and References"
        Id["string id<br/>Layer identifier"]
        LayerNum["int layer_num<br/>Layer sequence number"]
        GeneratorRef["Sys* generator<br/>System reference"]
        WorkloadRef["Workload* workload<br/>Parent workload reference"]
    end
    
    subgraph "Compute Timing"
        FwdPassComputeTime["Tick fwd_pass_compute_time"]
        InputGradComputeTime["Tick input_grad_compute_time"]
        WeightGradComputeTime["Tick weight_grad_compute_time"]
        UpdateTimes["Tick fwd_update_time<br/>Tick input_grad_update_time<br/>Tick weight_grad_update_time"]
    end
    
    subgraph "Communication Configuration"
        FwdPassCommType["ComType fwd_pass_comm_type<br/>All_Reduce | All_Gather | All_to_All"]
        InputGradCommType["ComType input_grad_comm_type<br/>All_Reduce | All_Gather | All_to_All"]
        WeightGradCommType["ComType weight_grad_comm_type<br/>All_Reduce | All_Gather | All_to_All"]
        GroupTypes["MockNccl::GroupType fwd_pass_group_type<br/>MockNccl::GroupType input_grad_group_type<br/>MockNccl::GroupType weight_grad_group_type<br/>TP | EP | DP | DP_EP"]
        CommSizes["uint64_t fwd_pass_comm_size<br/>uint64_t input_grad_comm_size<br/>uint64_t weight_grad_comm_size"]
        InvolvedDimensions["vector<bool> fwd_pass_comm_involved_dimensions<br/>vector<bool> input_grad_comm_involved_dimensions<br/>vector<bool> weight_grad_comm_involved_dimensions"]
    end
    
    subgraph "Performance Tracking"
        TotalComputeMetrics["Tick total_forward_pass_compute<br/>Tick total_input_grad_compute<br/>Tick total_weight_grad_compute"]
        TotalCommMetrics["Tick total_fwd_comm<br/>Tick total_input_grad_comm<br/>Tick total_weight_grad_comm"]
        TotalWaitingMetrics["Tick total_waiting_for_fwd_comm<br/>Tick total_waiting_for_ig_comm<br/>Tick total_waiting_for_wg_comm"]
        DatasetMaps["map<int, DataSet*> fwd_pass_datasets<br/>map<int, DataSet*> input_grad_datasets<br/>map<int, DataSet*> weight_grad_datasets"]
    end
    
    subgraph "Core Methods"
        CallMethod["call(EventType event, CallData* mdata)<br/>Event callback handler"]
        IssueCommMethods["issue_forward_pass_comm()<br/>issue_input_grad_comm()<br/>issue_weight_grad_comm()"]
        GetComputeMethods["get_fwd_pass_compute()<br/>get_input_grad_compute()<br/>get_weight_grad_compute()"]
        IsFinishedMethods["is_fwd_pass_comm_finished()<br/>is_input_grad_comm_finished()<br/>is_weight_grad_comm_finished()"]
        ComputeTimeMethods["compute_time()<br/>compute_busbw()<br/>cal_ratio()"]
        ReportMethod["report()<br/>Performance statistics generation"]
    end
    
    LayerClass --> Id
    LayerClass --> LayerNum
    LayerClass --> GeneratorRef
    LayerClass --> WorkloadRef
    LayerClass --> FwdPassComputeTime
    LayerClass --> InputGradComputeTime
    LayerClass --> WeightGradComputeTime
    LayerClass --> UpdateTimes
    LayerClass --> FwdPassCommType
    LayerClass --> InputGradCommType
    LayerClass --> WeightGradCommType
    LayerClass --> GroupTypes
    LayerClass --> CommSizes
    LayerClass --> InvolvedDimensions
    LayerClass --> TotalComputeMetrics
    LayerClass --> TotalCommMetrics
    LayerClass --> TotalWaitingMetrics
    LayerClass --> DatasetMaps
    LayerClass --> CallMethod
    LayerClass --> IssueCommMethods
    LayerClass --> GetComputeMethods
    LayerClass --> IsFinishedMethods
    LayerClass --> ComputeTimeMethods
    LayerClass --> ReportMethod
```

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:25-90](), [astra-sim-alibabacloud/astra-sim/workload/Layer.hh:28-170]()

Each layer supports different communication types and group configurations:

| Communication Type | Description | Group Types | Code Reference |
|-------------------|-------------|-------------|----------------|
| `All_Reduce` | Gradient synchronization | TP, DP, EP, DP_EP | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1318-1328]() |
| `All_Gather` | Parameter collection | TP, EP, DP | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1351-1361]() |
| `All_to_All` | Expert routing | TP, EP, DP | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1329-1339]() |
| `Reduce_Scatter` | Gradient distribution | TP, EP, DP | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1362-1372]() |

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1318-1372]()

## Parallelism Policy Management

The workload system supports multiple parallelism strategies, each with distinct execution patterns:

```mermaid
graph TB
    DecodeParallelsim["decode_parallelsim(string parallelism)"]
    
    subgraph "ParallelismPolicy Enum Values"
        DataPolicy["ParallelismPolicy::Data<br/>DATA"]
        TransformerPolicy["ParallelismPolicy::Transformer<br/>HYBRID_TRANSFORMER"]
        TransformerFwdPolicy["ParallelismPolicy::TransformerFwdInBckwd<br/>HYBRID_TRANSFORMER_FWD_IN_BCKWD"]
        DLRMPolicy["ParallelismPolicy::DLRM<br/>HYBRID_DLRM"]
        DLRMEnhancedPolicy["ParallelismPolicy::DLRMEnhanced<br/>HYBRID_DLRM_ENHANCED"]
        ModelPolicy["ParallelismPolicy::Model<br/>MODEL"]
        HybridDataModelPolicy["ParallelismPolicy::HybridDataModel<br/>HYBRID_DATA_MODEL"]
        HybridModelDataPolicy["ParallelismPolicy::HybridModelData<br/>HYBRID_MODEL_DATA"]
        HybridCustomizedPolicy["ParallelismPolicy::HybridCustomized<br/>HYBRID_CUSTOMIZED"]
        MicroBenchmarkPolicy["ParallelismPolicy::MicroBenchmark<br/>MICRO"]
        DistributedInferencePolicy["ParallelismPolicy::DistributedInference<br/>DISTRIBUTED_INFERENCE"]
    end
    
    subgraph "Iteration Methods"
        IterateDataParallel["iterate_data_parallel()"]
        IterateHybridParallelTransformer["iterate_hybrid_parallel_Transformer()"]
        IterateHybridParallelTransformerFwd["iterate_hybrid_parallel_Transformer_fwd_in_bckwd()"]
        IterateHybridParallelDLRM["iterate_hybrid_parallel_DLRM()"]
        IterateModelParallel["iterate_model_parallel()"]
        IterateHybridParallelDataModel["iterate_hybrid_parallel_data_model()"]
        IterateHybridParallelModelData["iterate_hybrid_parallel_model_data()"]
        IterateHybridParallelCustomized["iterate_hybrid_parallel_customized()"]
        IterateMicroBenchmark["iterate_micro_benchmark()"]
        IterateDistributedInference["iterate_distributed_inference()"]
    end
    
    DecodeParallelsim --> DataPolicy
    DecodeParallelsim --> TransformerPolicy
    DecodeParallelsim --> TransformerFwdPolicy
    DecodeParallelsim --> DLRMPolicy
    DecodeParallelsim --> DLRMEnhancedPolicy
    DecodeParallelsim --> ModelPolicy
    DecodeParallelsim --> HybridDataModelPolicy
    DecodeParallelsim --> HybridModelDataPolicy
    DecodeParallelsim --> HybridCustomizedPolicy
    DecodeParallelsim --> MicroBenchmarkPolicy
    DecodeParallelsim --> DistributedInferencePolicy
    
    DataPolicy --> IterateDataParallel
    TransformerPolicy --> IterateHybridParallelTransformer
    TransformerFwdPolicy --> IterateHybridParallelTransformerFwd
    DLRMPolicy --> IterateHybridParallelDLRM
    DLRMEnhancedPolicy --> IterateHybridParallelDLRM
    ModelPolicy --> IterateModelParallel
    HybridDataModelPolicy --> IterateHybridParallelDataModel
    HybridModelDataPolicy --> IterateHybridParallelModelData
    HybridCustomizedPolicy --> IterateHybridParallelCustomized
    MicroBenchmarkPolicy --> IterateMicroBenchmark
    DistributedInferencePolicy --> IterateDistributedInference
```

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1046-1071](), [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:94-118]()

The `TransformerFwdInBckwd` policy implements gradient checkpointing with forward-in-backward recomputation:

| Checkpoint Configuration | Description | Code Reference |
|-------------------------|-------------|----------------|
| `chekpoints` | Layers marked as checkpoints | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1192-1208]() |
| `checkpoint_initiates` | Layers triggering recomputation | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1209-1228]() |
| `needs_fwd_in_bckwd_initiation` | Layer flag for recomputation | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:865-879]() |

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:791-929]()

## Execution Flow and State Management

The workload execution follows a state machine pattern with three primary states:

```mermaid
stateDiagram-v2
    [*] --> LoopStateForwardPass
    
    LoopStateForwardPass --> LoopStateForwardPass : index < SIZE
    LoopStateForwardPass --> LoopStateInputGradient : index >= SIZE
    LoopStateForwardPass --> LoopStateWaitForSimFinish : pass_counter == TOTAL_PASS
    
    LoopStateWeightGradient --> LoopStateInputGradient : index > 0
    LoopStateWeightGradient --> LoopStateForwardPass : index == 0, pass_counter++
    LoopStateWeightGradient --> LoopStateForwardInBackPass : checkpoint_initiated
    
    LoopStateInputGradient --> LoopStateWeightGradient : compute complete
    LoopStateInputGradient --> LoopStateForwardInBackPass : needs_fwd_in_bckwd_initiation
    
    LoopStateForwardInBackPass --> LoopStateInputGradient : recomputation complete
    LoopStateForwardInBackPass --> LoopStateForwardInBackPass : index++
    
    LoopStateWaitForSimFinish --> [*] : streams_finished == streams_injected
    
    state LoopStateForwardPass {
        [*] --> IsWeightGradCommFinishedBlocking
        IsWeightGradCommFinishedBlocking --> DelayLoadedCheck : comm finished
        DelayLoadedCheck --> GetFwdPassCompute : delay_loaded == false
        GetFwdPassCompute --> CounterCheck : counter set
        CounterCheck --> RegisterEventWorkloadWait : counter > 0
        CounterCheck --> CollectiveIssuedCheck : counter == 0
        CollectiveIssuedCheck --> IssueForwardPassComm : !collective_issued
        IssueForwardPassComm --> IndexIncrement : collective_issued = true
        IndexIncrement --> RegisterEventGeneral : index++
        RegisterEventGeneral --> [*]
    }
    
    state LoopStateWeightGradient {
        [*] --> DelayLoadedCheckWG
        DelayLoadedCheckWG --> GetWeightGradCompute : delay_loaded == false
        GetWeightGradCompute --> CounterCheckWG : counter set
        CounterCheckWG --> RegisterEventWorkloadWaitWG : counter > 0
        CounterCheckWG --> CollectiveIssuedCheckWG : counter == 0
        CollectiveIssuedCheckWG --> IssueWeightGradComm : !collective_issued
        IssueWeightGradComm --> IsInputGradCommFinishedBlocking : collective_issued = true
        IsInputGradCommFinishedBlocking --> IndexDecrement : comm finished
        IndexDecrement --> RegisterEventGeneralWG : index--
        RegisterEventGeneralWG --> [*]
    }
    
    state LoopStateInputGradient {
        [*] --> CheckpointInitiationCheck
        CheckpointInitiationCheck --> FindCheckpointLayer : needs_fwd_in_bckwd_initiation && !checkpoint_initiated
        FindCheckpointLayer --> SetForwardInBackPassState : checkpoint layer found
        CheckpointInitiationCheck --> DelayLoadedCheckIG : normal flow
        DelayLoadedCheckIG --> GetInputGradCompute : delay_loaded == false
        GetInputGradCompute --> CounterCheckIG : counter set
        CounterCheckIG --> RegisterEventWorkloadWaitIG : counter > 0
        CounterCheckIG --> CollectiveIssuedCheckIG : counter == 0
        CollectiveIssuedCheckIG --> IssueInputGradComm : !collective_issued
        IssueInputGradComm --> SetWeightGradientState : collective_issued = true
        SetWeightGradientState --> RegisterEventGeneralIG : current_state = Weight_Gradient
        RegisterEventGeneralIG --> [*]
    }
    
    state LoopStateForwardInBackPass {
        [*] --> IsWeightGradCommFinishedBlockingFIB
        IsWeightGradCommFinishedBlockingFIB --> DelayLoadedCheckFIB : comm finished
        DelayLoadedCheckFIB --> GetFwdPassComputeFIB : delay_loaded == false
        GetFwdPassComputeFIB --> CounterCheckFIB : counter set
        CounterCheckFIB --> RegisterEventWorkloadWaitFIB : counter > 0
        CounterCheckFIB --> CollectiveIssuedCheckFIB : counter == 0
        CollectiveIssuedCheckFIB --> IssueForwardPassCommFIB : !collective_issued
        IssueForwardPassCommFIB --> IndexIncrementFIB : collective_issued = true
        IndexIncrementFIB --> CheckNeedsFwdInBckwd : index++
        CheckNeedsFwdInBckwd --> SetInputGradientState : needs_fwd_in_bckwd_initiation
        SetInputGradientState --> RegisterEventGeneralFIB : current_state = Input_Gradient
        RegisterEventGeneralFIB --> [*]
    }
```

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:791-929]()

### Compute and Communication Timing

The execution flow integrates compute delays and communication operations:

| Delay Type | Purpose | Code Reference |
|-----------|---------|----------------|
| `counter` | Compute delay simulation | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:251-257]() |
| `delay_loaded` | Delay initialization flag | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:250-261]() |
| `collective_issued` | Communication state flag | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:326-334]() |

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:242-307]()

## Lifecycle Management

The lifecycle of Workload and Layer objects follows a specific creation, execution, and cleanup sequence coordinated by the `Sys` class:

### Object Creation and Initialization Flow

```mermaid
sequenceDiagram
    participant Sys as "Sys"
    participant Workload as "Workload"
    participant Layer as "Layer (array)"
    participant CSVWriter as "CSVWriter"
    
    Note over Sys: System initialization
    Sys->>Workload: Workload(run_name, generator, name, TOTAL_PASS, ...)
    Note over Workload: Constructor called
    Workload->>Workload: initialize_workload(name)
    Note over Workload: Parse workload file
    Workload->>Workload: decode_parallelsim()
    Note over Workload: Determine parallelism policy
    Workload->>Workload: decode_involved_dimensions()
    Note over Workload: Configure communication dimensions
    
    loop For each layer i in SIZE
        Workload->>Layer: new Layer(id, layer_num, generator, workload, ...)
        Note over Layer: Initialize compute times,<br/>comm types, group types
        Workload->>Workload: layers[i] = l
    end
    
    alt generator->id == 0
        Workload->>CSVWriter: new CSVWriter(path, "detailed_*.csv")
        Workload->>CSVWriter: new CSVWriter(path, "EndToEnd.csv")
        Workload->>CSVWriter: new CSVWriter(path, "*_dimension_utilization_*.csv")
    end
    
    Note over Workload: initialized = true
    Workload-->>Sys: Return workload object
```

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:29-77](), [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1134-1549]()

### Execution Lifecycle

```mermaid
sequenceDiagram
    participant Sys as "Sys"
    participant Workload as "Workload"
    participant Layer as "Layer[index]"
    participant DataSet as "DataSet"
    
    Note over Sys: Start simulation
    Sys->>Workload: fire()
    Workload->>Workload: call(EventType::General, NULL)
    
    loop For each training pass (pass_counter < TOTAL_PASS)
        Note over Workload: current_state = Forward_Pass
        
        loop For each layer (index 0 to SIZE-1)
            Workload->>Layer: is_weight_grad_comm_finished_blocking()
            Layer-->>Workload: true
            Workload->>Layer: get_fwd_pass_compute()
            Layer-->>Workload: fwd_pass_compute_time
            
            alt counter > 0
                Workload->>Sys: try_register_event(Workload_Wait, counter)
                Note over Sys,Workload: Wait for compute delay
            end
            
            Workload->>Layer: issue_forward_pass_comm(policy, barrier)
            Layer->>Sys: generate_all_reduce/all_gather/...
            Sys->>DataSet: Create DataSet
            DataSet->>Layer: set_notifier(this, Fwd_Comm_Finished)
            
            alt barrier == Blocking
                Workload->>Workload: Wait for communication
            end
            
            Workload->>Workload: index++
        end
        
        Note over Workload: current_state = Input_Gradient
        Note over Workload: index = SIZE - 1
        
        loop For each layer backward (SIZE-1 to 0)
            Workload->>Layer: get_input_grad_compute()
            Workload->>Layer: issue_input_grad_comm(policy, barrier)
            Workload->>Workload: current_state = Weight_Gradient
            Workload->>Layer: get_weight_grad_compute()
            Workload->>Layer: issue_weight_grad_comm(policy, barrier)
            Workload->>Workload: index--
        end
        
        Workload->>Workload: pass_counter++
    end
    
    Workload->>Workload: check_for_sim_end()
    alt streams_finished == streams_injected
        Workload->>Workload: report()
        Workload->>Sys: workload_finished()
    end
```

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1550-1552](), [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:87-119](), [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:700-789]()

### Cleanup and Destruction

The destructor ensures proper resource cleanup:

| Resource | Cleanup Action | Code Reference |
|----------|---------------|----------------|
| `end_to_end` CSVWriter | `delete end_to_end` | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:13-15]() |
| `detailed` CSVWriter | `delete detailed` | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:16-18]() |
| `dimension_utilization` CSVWriter | `delete dimension_utilization` | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:19-21]() |
| `layers` array | Delete each Layer, then delete array | [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:22-27]() |

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:12-28]()

## Communication Management and Performance Tracking

The layer management system provides comprehensive performance tracking and analytical time computation:

```mermaid
graph TB
    LayerCommunication["Layer Communication Management"]
    
    subgraph "Communication Issuance Methods"
        IssueForwardPassComm["issue_forward_pass_comm(SchedulingPolicy, CollectiveBarrier)"]
        IssueWeightGradComm["issue_weight_grad_comm(SchedulingPolicy, CollectiveBarrier)"]
        IssueInputGradComm["issue_input_grad_comm(SchedulingPolicy, CollectiveBarrier)"]
    end
    
    subgraph "System Generator Communication Methods"
        GenerateAllReduce["generator->generate_all_reduce(size, dimensions, scheduling, layer_num)"]
        GenerateAllGather["generator->generate_all_gather(size, dimensions, scheduling, layer_num)"]
        GenerateAllToAll["generator->generate_all_to_all(size, dimensions, scheduling, layer_num)"]
        GenerateReduceScatter["generator->generate_reduce_scatter(size, dimensions, scheduling, layer_num)"]
    end
    
    subgraph "DataSet Management"
        FwdPassDatasets["map<int, DataSet*> fwd_pass_datasets"]
        InputGradDatasets["map<int, DataSet*> input_grad_datasets"]
        WeightGradDatasets["map<int, DataSet*> weight_grad_datasets"]
        StartedWaitingQueues["list<Tick> started_waiting_for_fwd_pass<br/>list<Tick> started_waiting_for_input_grad<br/>list<Tick> started_waiting_for_weight_grad"]
    end
    
    subgraph "Event Handling"
        CallMethod["call(EventType event, CallData* mdata)"]
        EventTypes["EventType::Fwd_Comm_Finished<br/>EventType::Input_Grad_Comm_Finished<br/>EventType::Wight_Grad_Comm_Finished"]
        EventTypesAfterDelay["EventType::Fwd_Comm_Finished_After_Delay<br/>EventType::Input_Grad_Comm_Finished_After_Delay<br/>EventType::Wight_Grad_Comm_Finished_After_Delay"]
    end
    
    subgraph "Performance Calculation"
        ComputeTimeMethod["compute_time(ComType, tp_size, nranks, data_size, group_type, all_gpus, ep_size)"]
        ComputeBusbwMethod["compute_busbw(ComType, nranks, data_size, total_comm)"]
        CalRatioMethod["cal_ratio(data_size, nranks, tp_size, gpus_per_server, group_type, coll_type, is_nvlink)"]
        ReportMethod["report(run_name, layer_num, total_rows, stat_row, ...)"]
    end
    
    subgraph "Timing Tracking"
        TotalForwardPassCompute["total_forward_pass_compute"]
        TotalInputGradCompute["total_input_grad_compute"]
        TotalWeightGradCompute["total_weight_grad_compute"]
        TotalFwdComm["total_fwd_comm"]
        TotalInputGradComm["total_input_grad_comm"]
        TotalWeightGradComm["total_weight_grad_comm"]
        TotalWaitingForFwdComm["total_waiting_for_fwd_comm"]
        TotalWaitingForIgComm["total_waiting_for_ig_comm"]
        TotalWaitingForWgComm["total_waiting_for_wg_comm"]
    end
    
    LayerCommunication --> IssueForwardPassComm
    LayerCommunication --> IssueWeightGradComm
    LayerCommunication --> IssueInputGradComm
    
    IssueForwardPassComm --> GenerateAllReduce
    IssueForwardPassComm --> GenerateAllGather
    IssueForwardPassComm --> GenerateAllToAll
    IssueForwardPassComm --> GenerateReduceScatter
    
    IssueWeightGradComm --> GenerateAllReduce
    IssueWeightGradComm --> GenerateAllGather
    IssueWeightGradComm --> GenerateAllToAll
    IssueWeightGradComm --> GenerateReduceScatter
    
    IssueInputGradComm --> GenerateAllReduce
    IssueInputGradComm --> GenerateAllGather
    IssueInputGradComm --> GenerateAllToAll
    IssueInputGradComm --> GenerateReduceScatter
    
    GenerateAllReduce --> FwdPassDatasets
    GenerateAllGather --> InputGradDatasets
    GenerateAllToAll --> WeightGradDatasets
    GenerateReduceScatter --> StartedWaitingQueues
    
    FwdPassDatasets --> CallMethod
    InputGradDatasets --> CallMethod
    WeightGradDatasets --> CallMethod
    
    CallMethod --> EventTypes
    CallMethod --> EventTypesAfterDelay
    
    LayerCommunication --> ComputeTimeMethod
    LayerCommunication --> ComputeBusbwMethod
    LayerCommunication --> CalRatioMethod
    LayerCommunication --> ReportMethod
    
    ReportMethod --> TotalForwardPassCompute
    ReportMethod --> TotalInputGradCompute
    ReportMethod --> TotalWeightGradCompute
    ReportMethod --> TotalFwdComm
    ReportMethod --> TotalInputGradComm
    ReportMethod --> TotalWeightGradComm
    ReportMethod --> TotalWaitingForFwdComm
    ReportMethod --> TotalWaitingForIgComm
    ReportMethod --> TotalWaitingForWgComm
```

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:1030-1162](), [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:918-1013](), [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:92-254]()

The analytical time computation supports different communication patterns and group configurations:

| Group Type | Communication Pattern | Bandwidth Calculation | Code Reference |
|-----------|----------------------|---------------------|----------------|
| `MockNccl::GroupType::TP` | Tensor parallel within/across servers | `cal_busbw()` with tp_size groups | [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:955-962]() |
| `MockNccl::GroupType::DP` | Data parallel across servers | `cal_busbw()` with DP group size | [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:975-983]() |
| `MockNccl::GroupType::EP` | Expert parallel routing | `cal_busbw()` with EP group size | [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:963-974]() |
| `MockNccl::GroupType::DP_EP` | Combined data and expert parallel | `cal_busbw()` with DP/EP group size | [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:984-994]() |

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:918-1013]()

The performance reporting system generates detailed statistics including compute times, communication times, bandwidth utilization, and overlap analysis. The system supports both simulation-based timing (for NS-3 mode) and analytical timing calculations (for analytical mode).

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:335-831]()

---

# Page: Event System and Scheduling

# Event System and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/system/Common.hh](astra-sim-alibabacloud/astra-sim/system/Common.hh)
- [astra-sim-alibabacloud/astra-sim/system/Sys.cc](astra-sim-alibabacloud/astra-sim/system/Sys.cc)
- [astra-sim-alibabacloud/astra-sim/system/scheduling/OfflineGreedy.cc](astra-sim-alibabacloud/astra-sim/system/scheduling/OfflineGreedy.cc)

</details>



## Purpose and Scope

This page documents the event-driven simulation engine at the core of `astra-sim-alibabacloud`. It covers the event queue management, event types, event scheduling mechanisms, and stream scheduling policies. The event system controls how the simulation progresses through discrete time steps and coordinates communication operations across multiple streams.

For information about the `Sys` class itself and overall system coordination, see [System Orchestration (Sys)](#5.1). For details about stream lifecycle and layer management, see [Workload and Layer Management](#5.2). For network communication interfaces, see [Network Abstraction Layer](#5.4).

---

## Event-Driven Architecture Overview

The simulation operates as a discrete-event system where all actions are triggered by events scheduled at specific simulation times. The core event loop processes events from a priority queue ordered by simulation time (measured in `Tick` units).

### Core Event Loop

```mermaid
graph TB
    Entry["Simulation Entry Point"]
    
    subgraph EventLoop["Event Loop Core"]
        GetTime["Sys::boostedTick()<br/>Get Current Simulation Time"]
        CheckQueue["Check event_queue<br/>for events at current tick"]
        HasEvents{"Events<br/>Exist?"}
        CallEvents["Sys::call_events()<br/>Process all events at tick"]
        ExecuteCallbacks["Execute Callable->call()<br/>for each event"]
        AdvanceTime["Network Backend<br/>Advances Simulation Time"]
    end
    
    subgraph Backend["Backend Scheduling"]
        NS3["NS3 Backend:<br/>ns3::Simulator::Schedule()"]
        Analytical["Analytical Backend:<br/>Direct Execution"]
        Physical["Physical Backend:<br/>Real-time Execution"]
    end
    
    CheckExit{"All Workloads<br/>Finished?"}
    Exit["exitSimLoop()"]
    
    Entry --> GetTime
    GetTime --> CheckQueue
    CheckQueue --> HasEvents
    HasEvents -->|Yes| CallEvents
    CallEvents --> ExecuteCallbacks
    ExecuteCallbacks --> AdvanceTime
    HasEvents -->|No| AdvanceTime
    AdvanceTime --> NS3
    AdvanceTime --> Analytical
    AdvanceTime --> Physical
    NS3 --> GetTime
    Analytical --> GetTime
    Physical --> GetTime
    AdvanceTime --> CheckExit
    CheckExit -->|No| GetTime
    CheckExit -->|Yes| Exit
```

**Event Loop Architecture: Shows how events are processed at each simulation tick**

The event loop is coordinated by the network backend (NS-3, Analytical, or Physical mode) which schedules the next invocation of `Sys::handleEvent()` with `EventType::CallEvents`.

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1009-1011](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1669-1701]()

---

## Time Management

### Tick Type and Clock Period

The simulation uses `Tick` as the fundamental time unit, which represents simulation cycles. The clock period is defined as 1 nanosecond:

| Constant | Value | Definition Location |
|----------|-------|---------------------|
| `CLOCK_PERIOD` | 1 ns | [astra-sim-alibabacloud/astra-sim/system/Common.hh:17]() |
| `Tick` | `unsigned long long` | [astra-sim-alibabacloud/astra-sim/system/Common.hh:20]() |
| `Sys::offset` | Static offset for all nodes | [astra-sim-alibabacloud/astra-sim/system/Sys.cc:41]() |

### Tick Management Functions

```mermaid
graph LR
    subgraph TimeManagement["Time Management Functions"]
        BoostedTick["Sys::boostedTick()<br/>Returns current tick<br/>+ offset"]
        GenerateTime["Sys::generate_time(cycles)<br/>Converts ticks to timespec_t"]
        SimGetTime["NI->sim_get_time()<br/>Backend time query"]
    end
    
    Backend["Network Backend<br/>(NS-3/Analytical/Physical)"]
    
    SimGetTime --> Backend
    BoostedTick --> SimGetTime
    GenerateTime --> SimGetTime
    
    BoostedTick -.->|"Used by"| EventQueue["event_queue indexing"]
    GenerateTime -.->|"Used by"| Scheduling["NI->sim_schedule()"]
```

**Time Management Functions and Their Relationships**

The `boostedTick()` function [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1703-1716]() provides a consistent view of simulation time across all nodes by querying the network backend and adding a static offset.

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1703-1716](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:2110-2115](), [astra-sim-alibabacloud/astra-sim/system/Common.hh:17-20]()

---

## Event Types

The simulation defines numerous event types to represent different actions. All event types are defined in the `EventType` enum.

### Event Type Categories

| Category | Event Types | Purpose |
|----------|-------------|---------|
| **Core Events** | `CallEvents`, `General`, `NONE` | Basic event loop control |
| **Communication** | `PacketSent`, `PacketReceived`, `PacketSentFinshed` | Network packet lifecycle |
| **Rendezvous** | `RendezvousSend`, `RendezvousRecv` | Two-phase send/recv protocol |
| **Stream Management** | `StreamInit`, `Stream_Transfer_Started`, `Stream_Ready`, `StreamsFinishedIncrease` | Stream lifecycle |
| **Memory Transfer** | `TX_DMA`, `RX_DMA`, `NPU_to_MA`, `MA_to_NPU` | Memory bus operations |
| **Communication Phases** | `Fwd_Comm_Finished`, `Input_Grad_Comm_Finished`, `Wight_Grad_Comm_Finished` | Training phase completion |
| **Delayed Events** | `Fwd_Comm_Finished_After_Delay`, `Input_Grad_Comm_Finished_After_Delay`, `Wight_Grad_Comm_Finished_After_Delay` | Delayed completions |
| **Workload Control** | `Workload_Wait`, `Processing_Finished`, `CommProcessingFinished` | Computation and wait states |
| **Port Management** | `Read_Port_Free`, `Write_Port_Free` | Bus port arbitration |
| **Other** | `WaitForVnetTurn`, `Reduction_Ready`, `Delivered`, `Consider_Process`, `Consider_Retire`, `Consider_Send_Back` | Various coordination events |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:78-117]()

### Event Type Usage in Core Handlers

```mermaid
graph TB
    HandleEvent["Sys::handleEvent(void* arg)<br/>Main Event Dispatcher"]
    
    CallEventsH["EventType::CallEvents<br/>→ node->iterate()<br/>→ call_events()"]
    RendezSendH["EventType::RendezvousSend<br/>→ rsd->send->call()"]
    RendezRecvH["EventType::RendezvousRecv<br/>→ rrd->recv->call()"]
    PacketRecvH["EventType::PacketReceived<br/>→ owner->consume()"]
    PacketSentH["EventType::PacketSent<br/>→ Process pending_sends"]
    PacketSentFinH["EventType::PacketSentFinshed<br/>→ owner->sendcallback()"]
    
    HandleEvent --> CallEventsH
    HandleEvent --> RendezSendH
    HandleEvent --> RendezRecvH
    HandleEvent --> PacketRecvH
    HandleEvent --> PacketSentH
    HandleEvent --> PacketSentFinH
    
    CallEventsH --> ProcessQueue["Process event_queue<br/>at current tick"]
    PacketSentH --> CheckPending{"pending_sends<br/>not empty?"}
    CheckPending -->|Yes| PopNext["Pop next SimSendCaller<br/>and execute"]
    CheckPending -->|No| ClearFlag["Clear is_there_pending_sends"]
```

**Event Type Dispatch in handleEvent(): Maps event types to handler actions**

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Sys.cc:2018-2108]()

---

## Event Queue Structure

### Event Queue Data Structure

The event queue is implemented as a map from `Tick` to lists of events scheduled at that tick:

```cpp
// From Sys.hh (implied structure from Sys.cc usage)
std::map<Tick, std::list<std::tuple<Callable*, EventType, CallData*>>> event_queue;
```

Each entry in the queue contains:
- **Callable\***: Object with a `call()` method to execute the event
- **EventType**: The type of event (from enum)
- **CallData\***: Optional data passed to the callable

The queue is indexed by absolute simulation time (`Sys::boostedTick() + delay`).

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1669-1694]()

### Event Queue Processing

```mermaid
graph TB
    Start["call_events() invoked<br/>at current tick"]
    
    CheckExists{"event_queue[tick]<br/>exists?"}
    GetEvents["Get all events<br/>at current tick"]
    
    LoopEvents["For each tuple<br/>(Callable, EventType, CallData)"]
    DecrementPending["pending_events--"]
    CallCallable["callable->call(event, data)"]
    
    ClearList["event_queue[tick].clear()"]
    EraseEntry["event_queue.erase(tick)"]
    
    CheckFinish{"finished_workloads == 1<br/>AND event_queue.empty()<br/>AND pending_sends.empty()?"}
    DeleteSys["delete this<br/>(Sys destructor)"]
    Continue["Continue simulation"]
    
    Start --> CheckExists
    CheckExists -->|No| CheckFinish
    CheckExists -->|Yes| GetEvents
    GetEvents --> LoopEvents
    LoopEvents --> DecrementPending
    DecrementPending --> CallCallable
    CallCallable --> LoopEvents
    LoopEvents -->|Done| ClearList
    ClearList --> EraseEntry
    EraseEntry --> CheckFinish
    CheckFinish -->|Yes| DeleteSys
    CheckFinish -->|No| Continue
```

**Event Queue Processing Flow: Shows how events are executed and the queue is cleaned up**

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1669-1694]()

---

## Event Registration and Scheduling

### Event Registration Methods

Three methods are available for registering events with different timing requirements:

| Method | Delay Handling | Thread Safety | Use Case |
|--------|----------------|---------------|----------|
| `register_event()` | Converts cycles to ticks | None | General event scheduling |
| `try_register_event()` | Schedules via backend | NS3_MTP: Critical section | Main registration method |
| `zero_latecy_register_event()` | Immediate execution | NS3/PHY_MTP: Critical section | Zero-delay events |

### Event Registration Flow

```mermaid
graph TB
    Register["register_event()<br/>or try_register_event()<br/>or zero_latecy_register_event()"]
    
    CalcTick["Calculate target tick:<br/>Sys::boostedTick() + cycles"]
    
    CritSection["Enter Critical Section<br/>(NS3_MTP/PHY_MTP)"]
    
    CheckQueue{"event_queue[tick]<br/>exists?"}
    CreateList["Create new list<br/>at event_queue[tick]"]
    AddToList["Add tuple to<br/>event_queue[tick]"]
    
    ShouldSchedule{"First event<br/>at this tick?"}
    
    ExitCrit["Exit Critical Section"]
    
    Schedule["NI->sim_schedule(time,<br/>Sys::handleEvent, data)"]
    
    IncrPending["pending_events++"]
    
    Done["Return"]
    
    Register --> CalcTick
    CalcTick --> CritSection
    CritSection --> CheckQueue
    CheckQueue -->|No| CreateList
    CheckQueue -->|Yes| AddToList
    CreateList --> AddToList
    AddToList --> ShouldSchedule
    ShouldSchedule -->|Yes| ExitCrit
    ShouldSchedule -->|No| ExitCrit
    ExitCrit --> IncrPending
    IncrPending --> Schedule
    Schedule --> Done
    ExitCrit -.->|No Schedule| Done
```

**Event Registration Process: Shows how events are added to the queue and scheduled with the backend**

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1897-1932](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1934-1981]()

### Example: Scheduling a Send Event

When a stream needs to send a packet with a delay:

```cpp
// From Sys::sim_send() at line 519-532
try_register_event(
    new SimSendCaller(
        this, buffer, count, type, dst, tag, 
        *request, msg_handler, fun_arg
    ),
    EventType::General,
    nullptr,
    delay  // cycles to delay
);
```

This creates a `SimSendCaller` object that will invoke `NI->sim_send()` when the event fires.

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Sys.cc:519-533]()

---

## Stream Scheduling System

### SchedulerUnit Class

The `SchedulerUnit` manages stream scheduling within each queue (dimension). It tracks running streams per queue and enforces concurrency limits.

```mermaid
graph TB
    subgraph SchedulerUnit["SchedulerUnit Structure"]
        ReadyThresh["ready_list_threshold<br/>Max streams in ready state"]
        QueueThresh["queue_threshold<br/>Max running streams per queue"]
        MaxRunning["max_running_streams<br/>Global running stream limit"]
        
        RunningStreams["running_streams[queue_id]<br/>Count per queue"]
        StreamPointer["stream_pointer[queue_id]<br/>Iterator for each queue"]
        QueueToDim["queue_id_to_dimension[queue_id]<br/>Maps queue to dimension"]
        
        LatencyTrack["latency_per_dimension[]<br/>Accumulated latency"]
        ChunkTrack["total_chunks_per_dimension[]<br/>Chunk counters"]
        Usage["usage[]<br/>UsageTracker per dimension"]
    end
    
    Methods["Key Methods:<br/>notify_stream_added()<br/>notify_stream_removed()<br/>notify_stream_added_into_ready_list()"]
    
    SchedulerUnit --> Methods
```

**SchedulerUnit Internal Structure**

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Sys.cc:902-931]()

### Stream State Machine

Streams progress through several states during their lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Created: new StreamBaseline()
    
    Created --> Ready: insert_into_ready_list()
    
    Ready --> Executing: schedule()<br/>→ proceed_to_next_vnet_baseline()
    
    Executing --> Ready: Phase complete,<br/>more phases remain
    
    Executing --> Dead: All phases complete
    
    Dead --> [*]: Stream deleted
    
    note right of Ready
        Waiting in ready_list
        Not yet initialized
    end note
    
    note right of Executing
        In active_Streams[queue_id]
        Running on network
    end note
```

**Stream State Transitions**

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:70-77](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1717-1800]()

### Stream Scheduling Flow

```mermaid
graph TB
    InsertReady["insert_into_ready_list()<br/>Add stream to ready_list"]
    
    Notify1["scheduler_unit-><br/>notify_stream_added_into_ready_list()"]
    
    CheckThresh{"first_phase_streams < threshold<br/>AND<br/>total_running < max?"}
    
    CallSchedule["schedule(max)<br/>Process ready streams"]
    
    LoopReady["For each stream<br/>in ready_list"]
    
    ProceedVnet["proceed_to_next_vnet_baseline()<br/>Move stream to next phase"]
    
    StreamInit["stream->init()<br/>Initialize communication"]
    
    UpdateCounters["first_phase_streams++<br/>total_running_streams++<br/>running_streams[queue_id]++"]
    
    Notify2["scheduler_unit-><br/>notify_stream_added(queue_id)"]
    
    InsertReady --> Notify1
    Notify1 --> CheckThresh
    CheckThresh -->|Yes| CallSchedule
    CheckThresh -->|No| Wait["Wait for slot"]
    CallSchedule --> LoopReady
    LoopReady --> ProceedVnet
    ProceedVnet --> UpdateCounters
    UpdateCounters --> Notify2
    Notify2 --> StreamInit
    StreamInit --> LoopReady
```

**Stream Scheduling Workflow: From ready list to execution**

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Sys.cc:932-942](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:943-958](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1988-1991](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1992-2017]()

### Notification Handlers

The `SchedulerUnit` provides three key notification methods:

1. **`notify_stream_added_into_ready_list()`** [astra-sim-alibabacloud/astra-sim/system/Sys.cc:932-942]()
   - Called when a stream enters the ready list.
   - Checks if conditions allow scheduling more streams.
   - Calls `sys->schedule(max)` if capacity available.

2. **`notify_stream_added(int vnet)`** [astra-sim-alibabacloud/astra-sim/system/Sys.cc:943-958]()
   - Called when a stream is added to a specific queue (vnet).
   - Initializes up to `queue_threshold` streams in that queue.
   - Uses `stream_pointer[vnet]` to track position.

3. **`notify_stream_removed(int vnet, Tick running_time)`** [astra-sim-alibabacloud/astra-sim/system/Sys.cc:959-986]()
   - Called when a stream finishes a phase.
   - Updates latency and chunk counters.
   - Attempts to initialize more streams in the queue.

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Sys.cc:932-986]()

---

## Scheduling Policies

### SchedulingPolicy Enum

Controls the priority assignment for streams:

| Policy | Value Assignment | Usage |
|--------|------------------|-------|
| `LIFO` | `priority_counter++` | Last-in-first-out (default) |
| `FIFO` | `priority_counter--` | First-in-first-out |
| `HIGHEST` | `100000000` | Highest priority |
| `None` | Follows global policy | Use system default |

The policy is applied in `Sys::get_priority()` [astra-sim-alibabacloud/astra-sim/system/Sys.cc:425-441]().

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:47](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:425-441]()

### IntraDimensionScheduling

Controls how streams are ordered within a single dimension/queue:

| Policy | Ordering Criteria | Implementation Location |
|--------|-------------------|-------------------------|
| `FIFO` | Priority-based FIFO | [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1804-1818]() |
| `RG` | Reduce-Gather aware | [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1819-1846]() |
| `SmallestFirst` | Smallest data size first | [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1847-1861]() |
| `LessRemainingPhaseFirst` | Fewest remaining phases | [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1862-1876]() |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:48-53](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1802-1878]()

### InterDimensionScheduling

Controls the order in which dimensions are traversed during collective operations:

```mermaid
graph TB
    InterSched["InterDimensionScheduling Policy"]
    
    Ascending["Ascending<br/>Process dimensions 0→N<br/>Default order"]
    
    RoundRobin["RoundRobin<br/>Rotate starting dimension<br/>round_robin_inter_dimension_scheduler"]
    
    OfflineGreedy["OfflineGreedy<br/>Use offline_greedy->get_chunk_scheduling()<br/>Optimizes load balance"]
    
    OfflineGreedyFlex["OfflineGreedyFlex<br/>Flexible offline greedy<br/>Allows variable chunk sizes"]
    
    OnlineGreedy["OnlineGreedy<br/>Similar to Offline<br/>Runtime optimization"]
    
    InterSched --> Ascending
    InterSched --> RoundRobin
    InterSched --> OfflineGreedy
    InterSched --> OfflineGreedyFlex
    InterSched --> OnlineGreedy
    
    OfflineGreedy --> OfflineGreedyImpl["OfflineGreedy class<br/>reset_loads()<br/>get_chunk_scheduling()"]
    OfflineGreedyFlex --> OfflineGreedyImpl
```

**InterDimensionScheduling Policies: Control collective operation dimension ordering**

The scheduling policy affects how `dim_mapper` is constructed in `Sys::generate_collective()` [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1462-1487](). The `OfflineGreedy` class implements the logic for calculating chunk schedules based on dimension bandwidth and elapsed time [astra-sim-alibabacloud/astra-sim/system/scheduling/OfflineGreedy.cc:80-182]().

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:54-60](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1448-1452](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1462-1487](), [astra-sim-alibabacloud/astra-sim/system/scheduling/OfflineGreedy.cc:80-182]()

---

## Thread Safety and Critical Sections

### Critical Section Implementation

For multi-threaded backends (NS3_MTP, PHY_MTP), critical sections protect shared data structures:

```mermaid
graph TB
    subgraph CriticalSection["sysCriticalSection Class"]
        Constructor["sysCriticalSection()<br/>Spin-wait on g_sys_inCriticalSection"]
        ExitMethod["ExitSection()<br/>Release g_sys_inCriticalSection"]
    end
    
    Usage1["Event Registration:<br/>try_register_event()"]
    Usage2["Event Processing:<br/>call_events()"]
    Usage3["Send Handling:<br/>sim_send()"]
    Usage4["Packet Sent Handler:<br/>handleEvent(PacketSent)"]
    Usage5["Flow Model Generation:<br/>generate_collective_phase()"]
    
    Usage1 -.->|Protected| EventQueue["event_queue modification"]
    Usage2 -.->|Protected| EventQueue
    Usage3 -.->|Protected| PendingSends["pending_sends<br/>is_there_pending_sends"]
    Usage4 -.->|Protected| PendingSends
    Usage5 -.->|Protected| NCCLComms["mock_nccl_comms access"]
    
    CriticalSection --> Usage1
    CriticalSection --> Usage2
    CriticalSection --> Usage3
    CriticalSection --> Usage4
    CriticalSection --> Usage5
```

**Critical Section Usage: Protects shared state in multi-threaded simulations**

### Atomic Variable

```cpp
// From Sys.cc line 40
std::atomic<bool> Sys::g_sys_inCriticalSection(false);
```

This atomic boolean provides a simple spin-lock mechanism for critical sections. The `sysCriticalSection` class (defined in `Sys.hh`) uses this to implement RAII-style locking.

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Sys.cc:40](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:484-514](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1683-1688](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1905-1923](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:2048-2083]()

---

## Pending Events Management

### Pending Send Queue

To avoid race conditions when multiple sends target the same destination/tag pair, pending sends are queued:

```mermaid
graph TB
    SimSend["sim_send(delay, ..., dst, tag, ...)"]
    
    CheckDelay{"delay == 0 AND<br/>fun_arg == nullptr?"}
    
    EnterCS["Enter Critical Section"]
    
    CheckPending{"is_there_pending_sends<br/>[dst, tag]<br/>== true?"}
    
    SetFlag["is_there_pending_sends<br/>[dst, tag] = true"]
    ExitCS1["Exit Critical Section<br/>Proceed to send"]
    
    AddToPending["Add SimSendCaller to<br/>pending_sends[dst, tag]"]
    ExitCS2["Exit Critical Section<br/>Return"]
    
    DirectSend["NI->sim_send() directly"]
    ScheduleSend["try_register_event()<br/>Schedule delayed send"]
    
    SimSend --> CheckDelay
    CheckDelay -->|Yes| EnterCS
    CheckDelay -->|No| ScheduleSend
    
    EnterCS --> CheckPending
    CheckPending -->|No| SetFlag
    CheckPending -->|Yes| AddToPending
    
    SetFlag --> ExitCS1
    ExitCS1 --> DirectSend
    
    AddToPending --> ExitCS2
```

**Pending Send Queue Management: Ensures serialization of sends to same destination/tag**

When a `PacketSent` event is received [astra-sim-alibabacloud/astra-sim/system/Sys.cc:2045-2102](), the handler checks `pending_sends[dst, tag]` and pops the next send if available.

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Sys.cc:483-534](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:2045-2102]()

### Pending Events Counter

The `pending_events` counter tracks how many events are scheduled but not yet executed:

- Incremented in `try_register_event()` [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1979]()
- Decremented in `call_events()` [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1675]()
- Used to determine when simulation can exit.

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Sys.cc:204](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1675](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1979]()

---

## Stream Management Integration

### Ready List and Active Streams

Two key data structures manage streams:

| Data Structure | Type | Purpose | Key Operations |
|----------------|------|---------|----------------|
| `ready_list` | `std::list<BaseStream*>` | Streams waiting to be scheduled | `insert_into_ready_list()`, `pop_front()` |
| `active_Streams[queue_id]` | `std::list<BaseStream*>` | Streams running in each queue | `insert_stream()`, iteration for init |

### Stream Insertion Logic

The `insert_stream()` function [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1802-1878]() inserts streams into queues based on `IntraDimensionScheduling` policy:

```mermaid
graph TB
    InsertStream["insert_stream(queue, baseStream)"]
    
    CheckPolicy{"intra_dimension_<br/>scheduling<br/>policy?"}
    
    FIFO["FIFO:<br/>Insert by priority<br/>Skip initialized streams"]
    
    RG["RG (Reduce-Gather):<br/>Maintain RG pairs together<br/>Check last two comm types"]
    
    SmallestFirst["SmallestFirst:<br/>Order by<br/>initial_data_size"]
    
    LessRemaining["LessRemainingPhaseFirst:<br/>Order by<br/>phases_to_go.size()"]
    
    FindPosition["Iterate through queue<br/>Find insertion point"]
    
    Insert["queue->insert(it, baseStream)"]
    
    InsertStream --> CheckPolicy
    CheckPolicy --> FIFO
    CheckPolicy --> RG
    CheckPolicy --> SmallestFirst
    CheckPolicy --> LessRemaining
    
    FIFO --> FindPosition
    RG --> FindPosition
    SmallestFirst --> FindPosition
    LessRemaining --> FindPosition
    
    FindPosition --> Insert
```

**Stream Insertion Algorithm: Different policies determine insertion point**

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1802-1878]()

---

## Example: Complete Event Flow for Collective Communication

This example traces a complete event flow from collective initiation to completion:

```mermaid
sequenceDiagram
    participant Layer
    participant Sys
    participant Scheduler
    participant EventQueue
    participant Backend
    participant Stream
    
    Layer->>Sys: generate_all_reduce(size, ...)
    Sys->>Sys: generate_collective()<br/>Create DataSet and Streams
    Sys->>Sys: insert_into_ready_list(stream)
    Sys->>Scheduler: notify_stream_added_into_ready_list()
    
    Scheduler->>Sys: schedule(max)
    Sys->>Sys: proceed_to_next_vnet_baseline()
    Sys->>Stream: stream->init()
    
    Stream->>Sys: sim_send(delay, ..., dst, tag, ...)
    Sys->>Sys: try_register_event(SimSendCaller, ...)
    Sys->>EventQueue: Add to event_queue[tick + delay]
    Sys->>Backend: NI->sim_schedule(time, handleEvent, ...)
    
    Backend-->>Sys: Time advances to tick + delay
    Backend->>Sys: handleEvent(CallEvents)
    Sys->>EventQueue: call_events()
    EventQueue->>Sys: Execute SimSendCaller->call()
    Sys->>Backend: NI->sim_send()
    
    Backend-->>Sys: Packet sent callback
    Backend->>Sys: handleEvent(PacketSent)
    Sys->>Sys: Check pending_sends
    
    Backend-->>Sys: Packet received callback  
    Backend->>Sys: handleEvent(PacketReceived)
    Sys->>Stream: stream->consume(packet)
    
    Stream->>Stream: Check if phase complete
    Stream->>Sys: Call event callback
    Sys->>Layer: Notify completion
```

**Complete Event Flow for Collective Communication**

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Sys.cc:483-534](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1669-1701](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1934-1981](), [astra-sim-alibabacloud/astra-sim/system/Sys.cc:2018-2108]()

---

## Summary

The event system and scheduling infrastructure provides:

1. **Event-Driven Simulation**: Discrete events processed at specific ticks via `event_queue`.
2. **Time Management**: `Tick`-based time using `boostedTick()` for consistent cross-node views.
3. **Multiple Event Types**: Enum covering communication, memory, and control flow [astra-sim-alibabacloud/astra-sim/system/Common.hh:78-117]().
4. **Registration Methods**: `register_event()`, `try_register_event()`, and `zero_latecy_register_event()`.
5. **Stream Scheduling**: `SchedulerUnit` manages stream concurrency with configurable policies [astra-sim-alibabacloud/astra-sim/system/Sys.cc:902-931]().
6. **Scheduling Policies**: Three levels - `SchedulingPolicy`, `IntraDimensionScheduling`, and `InterDimensionScheduling`.
7. **Thread Safety**: Critical sections protect shared state in multi-threaded backends [astra-sim-alibabacloud/astra-sim/system/Sys.cc:40]().
8. **Pending Management**: Queues for pending sends and counters for pending events.

The event system integrates with the network backend (NS-3, Analytical, or Physical) which drives time progression and schedules `CallEvents` to trigger event processing.

---

# Page: Network Abstraction Layer

# Network Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h)
- [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh](astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh)
- [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh](astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h](astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc](astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc)
- [astra-sim-alibabacloud/astra-sim/system/SimAiPhyCommon.hh](astra-sim-alibabacloud/astra-sim/system/SimAiPhyCommon.hh)

</details>



## Purpose and Scope

The Network Abstraction Layer provides a unified API that decouples the `astra-sim-alibabacloud` simulation engine from specific network backend implementations. This abstraction allows the simulation to operate in three distinct modes—Analytical, Simulation (NS-3), and Physical—without changing core simulation logic. The layer defines communication primitives (`sim_send`/`sim_recv`), time management, and flow metadata structures that enable consistent workload execution across different network modeling approaches.

For information about the three operational modes, see [Simulation Modes](). For details on how collective operations generate flows that use this API, see [Collective Communication Models](). For the overall system orchestration, see [System Orchestration (Sys)]().

---

## Architecture Overview

The Network Abstraction Layer sits between the simulation engine (`Sys`, `Workload`, `Layer`) and the three network backend implementations. It defines contracts through the `AstraNetworkAPI` abstract base class, ensuring that simulation logic remains independent of network modeling details.

```mermaid
graph TB
    subgraph "Simulation Engine Layer"
        Sys["Sys<br/>System Orchestrator"]
        Workload["Workload<br/>Training Orchestration"]
        Layer["Layer<br/>Per-Layer Execution"]
        MockNccl["MockNcclGroup<br/>Flow Generation"]
    end
    
    subgraph "Network Abstraction Layer"
        API["AstraNetworkAPI<br/>(Abstract Interface)<br/>---<br/>• sim_send/sim_recv<br/>• sim_schedule<br/>• sim_get_time<br/>• Backend type enum"]
        
        FlowMeta["Flow Metadata<br/>---<br/>• ncclFlowTag<br/>• sim_request<br/>• timespec_t"]
    end
    
    subgraph "Backend Implementations"
        Analytical["AnalyticalNetwork<br/>BackendType::Analytical<br/>busbw calculations"]
        
        NS3Backend["ASTRASimNetwork<br/>BackendType::NS3<br/>Packet-level simulation"]
        
        Physical["PhysicalNetwork<br/>BackendType::NotSpecified<br/>MPI + RDMA"]
    end
    
    Sys -->|"Creates & uses"| API
    Workload -->|"Issues send/recv"| API
    Layer -->|"Communication ops"| API
    MockNccl -->|"Generates flows with"| FlowMeta
    
    API -.->|"Implemented by"| Analytical
    API -.->|"Implemented by"| NS3Backend
    API -.->|"Implemented by"| Physical
    
    FlowMeta -->|"Passed through"| API
    
    style API stroke-width:3px
```

**Sources**: [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:94-152](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:63-211]()

---

## Core Interface: AstraNetworkAPI

The `AstraNetworkAPI` class defines the abstract interface that all network backends must implement. Located at [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:94-152](), it provides a minimal set of methods for communication, scheduling, and time management.

### Backend Type Enumeration

```mermaid
graph LR
    BackendType["BackendType Enum<br/>(line 96)"]
    
    BackendType --> NotSpecified["NotSpecified<br/>Physical mode"]
    BackendType --> Garnet["Garnet<br/>(Legacy)"]
    BackendType --> NS3["NS3<br/>Simulation mode"]
    BackendType --> Analytical["Analytical<br/>Analytical mode"]
```

Each backend returns its type through `get_backend_type()` [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:99-101](), enabling the simulation engine to adapt behavior based on the underlying network model.

**Sources**: [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:96-101]()

### Essential Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `sim_send` | Initiate point-to-point send operation | `int` |
| `sim_recv` | Register receive operation expectation | `int` |
| `sim_schedule` | Schedule event at future time | `void` |
| `sim_get_time` | Query current simulation time | `timespec_t` |
| `sim_time_resolution` | Get time resolution | `double` |
| `sim_comm_size` | Get communicator size | `int` |
| `sim_init` | Initialize backend | `int` |
| `sim_finish` | Cleanup and finalize | `int` |

**Sources**: [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:102-142]()

---

## Communication Primitives

### sim_send Operation

The `sim_send` method [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:118-126]() initiates a point-to-point send. It is **non-blocking** in the simulation sense—the method returns immediately, and the provided callback (`msg_handler`) is invoked when the send operation completes (either when data leaves the NIC in simulation mode, or when the analytical model computes completion time).

**Signature**:
```cpp
virtual int sim_send(
    void* buffer,           // Data buffer (unused in simulation)
    uint64_t count,         // Message size in bytes
    int type,               // Data type (unused)
    int dst,                // Destination rank
    int tag,                // Message tag
    sim_request* request,   // Contains ncclFlowTag metadata
    void (*msg_handler)(void* fun_arg),  // Completion callback
    void* fun_arg           // Callback argument
) = 0;
```

The `request` parameter carries `ncclFlowTag` metadata that identifies the flow's channel, chunk, parent/child relationships, and routing information.

**Sources**: [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:118-126]()

### sim_recv Operation

The `sim_recv` method [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:127-135]() registers an expected receive. In NS-3 mode, it records the expectation in `expeRecvHash` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:67](), which is matched against incoming packets. The callback is invoked when the full message arrives.

**Signature**:
```cpp
virtual int sim_recv(
    void* buffer,           // Data buffer (unused)
    uint64_t count,         // Expected message size
    int type,               // Data type (unused)
    int src,                // Source rank
    int tag,                // Message tag
    sim_request* request,   // Contains ncclFlowTag metadata
    void (*msg_handler)(void* fun_arg),  // Completion callback
    void* fun_arg           // Callback argument
) = 0;
```

**Sources**: [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:127-135](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:134-208]()

---

## Flow Metadata Structures

### ncclFlowTag Structure

The `ncclFlowTag` structure [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:29-74]() encodes detailed metadata about each communication flow, enabling the network backend to make routing and prioritization decisions. It is essential for multi-channel NCCL algorithms and parent-child flow dependencies.

```mermaid
graph TB
    subgraph "ncclFlowTag Structure"
        Fields["Fields<br/>---<br/>channel_id: int<br/>chunk_id: int<br/>current_flow_id: int<br/>child_flow_id: int<br/>sender_node: int<br/>receiver_node: int<br/>flow_size: uint64_t<br/>pQps: void*<br/>tag_id: int<br/>tree_flow_list: vector&lt;int&gt;<br/>nvls_on: bool"]
    end
    
    subgraph "Usage Context"
        Channel["Channel Management<br/>Multi-channel NCCL"]
        Chunk["Chunk Pipelining<br/>Ring algorithm steps"]
        FlowID["Flow Identification<br/>Dependency tracking"]
        NVLS["NVLS Optimization<br/>NVSwitch routing"]
    end
    
    Fields -->|"channel_id"| Channel
    Fields -->|"chunk_id"| Chunk
    Fields -->|"current_flow_id<br/>child_flow_id"| FlowID
    Fields -->|"nvls_on"| NVLS
```

**Key Fields**:
- `channel_id`: Identifies which NCCL channel this flow belongs to [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:30]().
- `chunk_id`: Step number in pipelined algorithms (0 to N-1 for Ring) [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:31]().
- `current_flow_id` / `child_flow_id`: Parent-child flow dependencies for Tree algorithms [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:32-33]().
- `tag_id`: Unique message tag for matching sends/receives [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:38]().
- `nvls_on`: Enables NVLink-Switch optimization for intra-node communication [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:40]().

**Sources**: [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:29-74]()

### sim_request Structure

The `sim_request` structure [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:77-86]() wraps `ncclFlowTag` along with additional communication parameters:

| Field | Type | Purpose |
|-------|------|---------|
| `srcRank` | `uint32_t` | Source GPU rank |
| `dstRank` | `uint32_t` | Destination GPU rank |
| `tag` | `uint32_t` | Message tag |
| `reqType` | `req_type_e` | Data type (UINT8, BFLOAT16, FP32) |
| `reqCount` | `uint64_t` | Number of elements |
| `vnet` | `uint32_t` | Virtual network ID |
| `layerNum` | `uint32_t` | Neural network layer number |
| `flowTag` | `ncclFlowTag` | Detailed flow metadata |

**Sources**: [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:77-86]()

---

## Backend Implementations

### NS-3 Backend (ASTRASimNetwork)

The `ASTRASimNetwork` class [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:63-211]() integrates NS-3 packet-level simulation. It maintains hash maps to track pending sends/receives and coordinates with NS-3's RDMA protocol stack.

**Key Data Structures**:

```mermaid
graph TB
    subgraph "NS-3 Integration Data Structures"
        SentHash["sentHash<br/>map&lt;pair&lt;tag, pair&lt;src, dst&gt;&gt;, task1&gt;<br/>Tracks in-flight sends"]
        
        RecvHash["recvHash<br/>map&lt;pair&lt;tag, pair&lt;src, dst&gt;&gt;, uint64_t&gt;<br/>Early-arrived packets"]
        
        ExpeRecvHash["expeRecvHash<br/>map&lt;pair&lt;tag, pair&lt;src, dst&gt;&gt;, task1&gt;<br/>Expected receives"]
        
        SrcPortMap["sender_src_port_map<br/>map&lt;pair&lt;port, pair&lt;src, dst&gt;&gt;, ncclFlowTag&gt;<br/>Port to flow mapping"]
    end
    
    subgraph "Operations"
        Send["sim_send()<br/>Creates NS-3 RDMA connection<br/>Stores in sentHash"]
        
        Recv["sim_recv()<br/>Checks recvHash for early arrival<br/>Else stores in expeRecvHash"]
        
        QpFinish["qp_finish()<br/>Called by NS-3 on receive<br/>Matches against expeRecvHash"]
        
        SendFinish["send_finish()<br/>Called by NS-3 on send complete<br/>Notifies simulation engine"]
    end
    
    Send --> SentHash
    Send --> SrcPortMap
    Recv --> ExpeRecvHash
    Recv --> RecvHash
    QpFinish --> ExpeRecvHash
    QpFinish --> RecvHash
    SendFinish --> SentHash
```

**Send Flow** [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:107-133]():
1. `sim_send` called with `ncclFlowTag`.
2. Store metadata in `sentHash` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:69]() and `sender_src_port_map` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:57]().
3. Call `SendFlow()` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:107-164]() to create NS-3 RDMA connection.
4. NS-3 simulates packet transmission via `RdmaClientHelper` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:144-148]().
5. `is_sending_finished()` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:75-87]() is used to track completion.
6. Invoke original `msg_handler` to notify simulation engine.

**Receive Flow** [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:134-208]():
1. `sim_recv` called to register expected receive.
2. Check `recvHash` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:68]() for early-arrived data.
3. If found, invoke `msg_handler` immediately.
4. Else, store expectation in `expeRecvHash` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:67]().
5. `is_receive_finished()` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:89-105]() tracks when the full message arrives.

**Sources**: [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:63-211](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:54-389]()

### Physical Backend

The Physical backend uses MPI and libverbs (RDMA) to generate real network traffic on physical hardware. Structures like `TransportData` [astra-sim-alibabacloud/astra-sim/system/SimAiPhyCommon.hh:55-90]() carry flow metadata through RDMA immediate data fields.

**Characteristics**:
- **Accuracy**: Ground truth measurements.
- **Speed**: Real-time execution on actual hardware.
- **Metadata**: Uses `tag_id`, `current_flow_id`, and `child_flow_list` to maintain NCCL semantics [astra-sim-alibabacloud/astra-sim/system/SimAiPhyCommon.hh:58-66]().

**Sources**: [astra-sim-alibabacloud/astra-sim/system/SimAiPhyCommon.hh:1-92]()

---

## Integration with MockNcclGroup

The `MockNcclGroup` class generates complex communication patterns (Ring, Tree, NVLS algorithms) and translates them into `sim_send`/`sim_recv` calls on the network abstraction. It creates `ncclFlowTag` instances with proper dependency chains.

**Example: Ring AllReduce Flow Generation**

```mermaid
graph LR
    MockNccl["MockNcclGroup::genAllReduceRingFlowModels()"]
    
    FlowModel["FlowModels map<br/>channel_id -> flow_id -> SingleFlow"]
    
    Tags["ncclFlowTag objects<br/>With channel_id, chunk_id,<br/>parent/child flow_ids"]
    
    SimRequest["sim_request<br/>Wraps ncclFlowTag"]
    
    API["AstraNetworkAPI::sim_send/recv<br/>Backend receives flow metadata"]
    
    MockNccl -->|"Generates"| FlowModel
    FlowModel -->|"Contains"| Tags
    Tags -->|"Packaged in"| SimRequest
    SimRequest -->|"Passed to"| API
```

The `MockNcclComm` [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:100-119]() manages communicator-specific rings and trees. When a collective is triggered via `get_flow_model()` [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:117](), it generates `SingleFlow` objects [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:25-62]() which contain all necessary IDs to populate `ncclFlowTag`.

**Sources**: [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:162-186](), [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:25-119]()

---

## Time Management

The abstraction provides two time-related methods:

**sim_get_time()** [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:113]() - Returns current simulation time as `timespec_t`. In NS-3 mode, implemented as:
```cpp
AstraSim::timespec_t sim_get_time() {
    AstraSim::timespec_t timeSpec;
    timeSpec.time_val = Simulator::Now().GetNanoSeconds();
    return timeSpec;
}
```
[astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:92-96]()

**sim_schedule()** [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:114-117]() - Schedules event at `current_time + delta`. In NS-3 mode:
```cpp
virtual void sim_schedule(AstraSim::timespec_t delta,
                          void (*fun_ptr)(void *fun_arg), void *fun_arg) {
    Simulator::Schedule(NanoSeconds(delta.time_val), fun_ptr, fun_arg);
}
```
[astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:97-106]()

**Sources**: [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:113-117](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:92-106]()

---

## Rank Management

The abstraction maintains a `rank` member variable representing the current node/GPU ID [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:150]().

- `sim_comm_get_rank()` [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:103-105]() - Returns the rank.
- `sim_comm_set_rank(int rank)` [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:106-109]() - Sets the rank.

Each `AstraNetworkAPI` instance is associated with one simulation entity (GPU or NVSwitch), enabling correct routing and matching of send/receive operations.

**Sources**: [astra-sim-alibabacloud/astra-sim/system/AstraNetworkAPI.hh:103-109, 150]()

---

# Page: Communication and Parallelism

# Communication and Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h](astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc](astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h](astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h)
- [astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc](astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc)
- [astra-sim-alibabacloud/astra-sim/workload/Workload.cc](astra-sim-alibabacloud/astra-sim/workload/Workload.cc)

</details>



This document explains how SimAI implements distributed training and inference through parallel execution strategies and collective communication operations. It covers the parallelism policies (Tensor Parallel, Data Parallel, Pipeline Parallel, Expert Parallel), the collective communication primitives (AllReduce, AllGather, ReduceScatter, AlltoAll), and the underlying implementation using flow models that simulate NCCL-style communication patterns.

For details on the core simulation engine that coordinates these communication operations, see [Core Simulation Engine](#5). For network topology configuration that impacts communication performance, see [Network Topologies](#7). For workload specification that defines when communication occurs, see [Workload Specification](#8).

---

## Parallelism Strategy Overview

SimAI supports multiple parallelism strategies that can be combined to scale distributed training and inference across thousands of GPUs. Each strategy partitions the model, data, or computation in different ways, requiring different communication patterns.

### Supported Parallelism Types

The system defines parallelism types through the `GroupType` enumeration and manages them via `ParallelismPolicy` in the workload generator:

| Parallelism Type | Abbreviation | Purpose | Communication Pattern |
|------------------|--------------|---------|----------------------|
| Tensor Parallel | TP | Partitions individual tensor operations across GPUs | High-frequency, small messages within nodes |
| Data Parallel | DP | Replicates model, partitions data batches | Gradient synchronization (AllReduce) |
| Pipeline Parallel | PP | Partitions model layers across GPUs | Point-to-point activation/gradient passing |
| Expert Parallel | EP | Partitions MoE experts across GPUs | AlltoAll for expert routing |
| Data-Expert Parallel | DP_EP | Combines DP and EP for MoE models | Hybrid communication patterns |

Sources: [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:42-49](), [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:94-119]()

### Group Formation

The `MockNcclGroup` class manages the formation of communication groups for each parallelism type. During initialization, it partitions the global set of GPUs into non-overlapping groups based on the provided topology dimensions:

```mermaid
graph TB
    subgraph Init["MockNcclGroup Initialization"]
        Input["Input Parameters:<br/>ngpus, gpus_per_node<br/>TP_size, DP_size<br/>PP_size, EP_size, DP_EP_size"]
        
        Validate["Validate Configuration:<br/>ngpus % gpus_per_node == 0<br/>TP × DP × PP == ngpus<br/>EP × DP_EP == DP"]
        
        FormTP["Form TP Groups<br/>AllGroups[idx] = GroupInfo"]
        FormDP["Form DP Groups<br/>AllGroups[idx] = GroupInfo"]
        FormEP["Form EP Groups<br/>AllGroups[idx] = GroupInfo"]
        FormDPEP["Form DP_EP Groups<br/>AllGroups[idx] = GroupInfo"]
        
        Index["GroupIndex map:<br/>(rank, type) → group_idx"]
    end
    
    Input --> Validate
    Validate --> FormTP
    FormTP --> FormDP
    FormDP --> FormEP
    FormEP --> FormDPEP
    FormDPEP --> Index
    
    style Init fill:#f9f9f9
```

**Group Formation in MockNcclGroup**

Sources: [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:26-160]()

For details on specific strategy logic, see [Parallelism Policies](#6.1).

---

## Collective Communication Operations

SimAI implements the standard collective communication operations used in distributed deep learning. Each operation is defined by the `ComType` enumeration and can be implemented using different algorithms.

### Communication Type Enumeration

The `ComType` enum defines the supported collective operations within the MockNccl namespace:

```cpp
enum class ComType {
  None,
  Reduce_Scatter,    // Reduce and distribute chunks
  All_Gather,        // Gather data from all ranks
  All_Reduce,        // Reduce and broadcast result
  All_to_All,        // Personalized all-to-all exchange
  All_Reduce_All_to_All  // Compound operation
};
```

Sources: [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:70-77]()

### Collective Operation Characteristics

```mermaid
graph LR
    subgraph Operations["Collective Operations"]
        AR["AllReduce<br/>ComType::All_Reduce"]
        AG["AllGather<br/>ComType::All_Gather"]
        RS["ReduceScatter<br/>ComType::Reduce_Scatter"]
        A2A["AlltoAll<br/>ComType::All_to_All"]
    end
    
    subgraph Patterns["Communication Patterns"]
        AR --> ARPat["All ranks send/recv<br/>Result: reduced data on all"]
        AG --> AGPat["All ranks send chunks<br/>Result: full data on all"]
        RS --> RSPat["All ranks send/recv<br/>Result: reduced chunks distributed"]
        A2A --> A2APat["Personalized exchange<br/>Each rank sends unique data"]
    end
    
    subgraph Algorithms["Implementation Algorithms"]
        ARPat --> RingAlgo["Ring<br/>Tree<br/>NVLS"]
        AGPat --> RingAlgo
        RSPat --> RingAlgo
        A2APat --> DirectAlgo["Direct P2P"]
    end
```

**Collective Operations and Implementation Algorithms**

Sources: [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:70-77](), [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:138-158]()

For details on the mathematical models of these operations, see [Collective Communication Models](#6.2).

---

## Communication Implementation Architecture

SimAI's communication system is built on a flow model abstraction that decomposes high-level collective operations into sequences of point-to-point message flows. This approach mirrors how real NCCL implementations work, allowing accurate simulation of communication patterns and network contention.

### Core Components

```mermaid
graph TB
    subgraph Application["Application Layer"]
        Workload["Workload/Layer<br/>Requests collective operation"]
    end
    
    subgraph MockNccl["Mock NCCL Layer"]
        Group["MockNcclGroup<br/>Group management<br/>genFlowModels()"]
        Channels["Channel Structures<br/>RingChannels<br/>TreeChannels<br/>NVLStreechannels"]
        FlowGen["Flow Generators<br/>genAllReduceFlowModels()<br/>genAllGatherFlowModels()<br/>genReduceScatterFlowModels()<br/>genAlltoAllFlowModels()"]
    end
    
    subgraph FlowModel["Flow Model Layer"]
        FlowModels["FlowModels<br/>Map of SingleFlow objects"]
        SingleFlow["SingleFlow<br/>src, dest, size<br/>prev_ranks, parent_flows<br/>child_flows"]
    end
    
    subgraph Network["Network Backend"]
        NetAPI["AstraNetworkAPI<br/>sim_send()<br/>sim_recv()"]
        NS3["NS-3 Backend<br/>Packet-level simulation"]
        Analytical["Analytical Backend<br/>Bus bandwidth model"]
    end
    
    Workload --> Group
    Group --> Channels
    Group --> FlowGen
    FlowGen --> FlowModels
    FlowModels --> SingleFlow
    SingleFlow --> NetAPI
    NetAPI --> NS3
    NetAPI --> Analytical
```

**Communication Implementation Architecture**

Sources: [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:113-138](), [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:25-62](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:63-71]()

### CollectiveImplementationType

The system supports multiple implementation algorithms for each collective operation, selected during topology construction:

| Implementation Type | Description | Use Case |
|---------------------|-------------|----------|
| `Ring` | Ring-based algorithm with N-1 steps | Default for most collectives |
| `NcclFlowModel` | NCCL-style flow model simulation | Accurate NCCL behavior |
| `NcclTreeFlowModel` | NCCL tree implementation | NCCL tree collectives |
| `DoubleBinaryTree` | Dual tree structure | High bandwidth utilization |

Sources: [astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc:40-90]()

---

## Flow Model Generation

The flow model system allows SimAI to accurately simulate collective communication by decomposing operations into a directed acyclic graph (DAG) of point-to-point flows.

### SingleFlow Structure

A `SingleFlow` represents one point-to-point message transfer with dependency information:

```cpp
struct SingleFlow {
  int flow_id;              // Unique identifier
  int src;                  // Source rank
  int dest;                 // Destination rank
  uint64_t flow_size;       // Message size in bytes
  vector<int> prev;         // Ranks this flow depends on
  vector<int> parent_flow_id; // Parent flow IDs (dependencies)
  vector<int> child_flow_id;  // Child flow IDs (dependents)
  int channel_id;           // Channel identifier
  int chunk_id;             // Chunk index
  int chunk_count;          // Total chunks
  string conn_type;         // Connection type (RING/TREE/NVLS)
};
```

Sources: [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:25-62]()

### Flow Generation Process

```mermaid
graph TB
    Request["Collective Request<br/>ComType, data_size, rank, GroupType"]
    
    Lookup["getFlowModels()<br/>Check cache by flow_model_name"]
    
    Cache{{"Flow Model<br/>Cached?"}}
    
    Generate["genFlowModels()<br/>Route to specific generator"]
    
    subgraph Generators["Operation-Specific Generators"]
        GenAR["genAllReduceFlowModels()"]
        GenAG["genAllGatherFlowModels()"]
        GenRS["genReduceScatterFlowModels()"]
        GenA2A["genAlltoAllFlowModels()"]
    end
    
    FlowMap["FlowModels map<br/>channel_id, flow_id → SingleFlow"]
    
    Return["Return shared_ptr to<br/>FlowModels"]
    
    Request --> Lookup
    Lookup --> Cache
    Cache -->|"Yes"| Return
    Cache -->|"No"| Generate
    
    Generate --> GenAR
    Generate --> GenAG
    Generate --> GenRS
    Generate --> GenA2A
    
    GenAR --> FlowMap
    GenAG --> FlowMap
    GenRS --> FlowMap
    GenA2A --> FlowMap
    
    FlowMap --> Return
```

**Flow Model Generation Pipeline**

Sources: [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:138-158](), [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:138-158]()

For a deep dive into the Mock NCCL implementation and its algorithms, see [Mock NCCL Implementation](#6.3).

---

## Network Integration and Flow Execution

Once flow models are generated, they are executed through the `AstraNetworkAPI`. The NS-3 backend provides packet-level simulation of these flows.

### Network API Methods

The `ASTRASimNetwork` class implements the communication interface:

| Method | Purpose | Implementation Detail |
|--------|---------|----------------------|
| `sim_send()` | Initiate send operation | Calls `SendFlow()` to create NS-3 RdmaClient |
| `sim_recv()` | Register receive operation | Manages `recvHash` and `expeRecvHash` for matching |
| `sim_get_time()` | Get simulation time | Returns `Simulator::Now()` in nanoseconds |

Sources: [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:92-153]()

### NS-3 Integration Flow

The NS-3 backend provides packet-level network simulation by mapping flows to RDMA applications:

```mermaid
graph TB
    subgraph SimAISys["SimAI System Layer"]
        SendReq["Send Request<br/>with FlowModels"]
        RecvReg["Receive Registration<br/>with FlowModels"]
    end
    
    subgraph NS3Frontend["NS-3 Frontend (ASTRASimNetwork)"]
        SimSend["sim_send()<br/>Create task1 struct<br/>sentHash[tag, src, dst]"]
        SimRecv["sim_recv()<br/>Create task1 struct<br/>expeRecvHash[tag, src, dst]"]
        SendFlow["SendFlow()<br/>Create RdmaClientHelper"]
    end
    
    subgraph NS3Core["NS-3 Core"]
        RdmaClient["RdmaClient Application"]
        Network["Network Topology<br/>Switches, Links"]
    end
    
    SendReq --> SimSend
    RecvReg --> SimRecv
    
    SimSend --> SendFlow
    SendFlow --> RdmaClient
    RdmaClient --> Network
```

**NS-3 Integration Flow**

Sources: [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:107-133](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:107-164]()

### Flow Tag System

Communication flows carry metadata through the `ncclFlowTag` structure, which is essential for matching sends and receives in the simulator:

```cpp
struct ncclFlowTag {
  int sender_node;           
  int receiver_node;         
  int tag_id;                
  int channel_id;            
  int current_flow_id;       
  int child_flow_id;         
  bool nvls_on;              
};
```

Sources: [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:54-74](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:141-153]()

---

## Summary

SimAI's communication and parallelism system provides:

1. **Flexible Parallelism**: Support for TP, DP, PP, EP, and hybrid strategies with automatic group formation in `MockNcclGroup`.
2. **Standard Collectives**: Implementation of AllReduce, AllGather, ReduceScatter, and AlltoAll via flow models.
3. **Accurate Modeling**: Flow-based decomposition captures dependencies and network contention accurately.
4. **Network Integration**: Seamless mapping of communication flows to NS-3 RDMA simulations via `AstraNetworkAPI`.

For implementation details of specific parallelism policies, see [Parallelism Policies](#6.1). For details on collective communication algorithms, see [Collective Communication Models](#6.2). For the MockNccl implementation architecture, see [Mock NCCL Implementation](#6.3).

---

# Page: Parallelism Policies

# Parallelism Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h](astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h)
- [astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc](astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc)
- [astra-sim-alibabacloud/astra-sim/workload/Layer.cc](astra-sim-alibabacloud/astra-sim/workload/Layer.cc)
- [astra-sim-alibabacloud/astra-sim/workload/Layer.hh](astra-sim-alibabacloud/astra-sim/workload/Layer.hh)
- [astra-sim-alibabacloud/astra-sim/workload/Workload.cc](astra-sim-alibabacloud/astra-sim/workload/Workload.cc)

</details>



This document explains the parallelism policies system in SimAI, which defines different strategies for distributing AI training workloads across multiple compute devices. Parallelism policies determine how neural network layers are partitioned, how communication operations are scheduled, and how compute and communication are overlapped during training simulation.

For information about collective communication operations used by these policies, see [Collective Communication Models](#6.2). For details about network topology configurations that support these policies, see [Topology Templates](#7.1).

## Overview

Parallelism policies in SimAI define how the `Workload` class orchestrates distributed training simulation. Each policy is implemented as an enum value in `ParallelismPolicy` (defined in [astra-sim-alibabacloud/astra-sim/system/Common.hh:223-236]()) and maps to a specific iteration function in `Workload.cc` that controls compute-communication scheduling and overlap behavior.

The system supports both traditional parallelism strategies (data parallel, model parallel) and modern hybrid approaches used in large-scale transformer training (tensor parallel, pipeline parallel, expert parallel). Each policy determines:
- Which communication collectives are issued during forward/backward passes.
- Whether communications block or overlap with compute.
- Which parallelism dimensions are involved in each training phase.
- The scheduling policy (FIFO, LIFO, None) for communication operations.

**ParallelismPolicy Enum to Implementation Mapping**
```mermaid
graph TD
    WorkloadCall["Workload::call()<br/>[Workload.cc:87]"]
    
    WorkloadCall --> PolicySwitch{"parallelismPolicy"}
    
    PolicySwitch -->|"ParallelismPolicy::Data"| Data["iterate_data_parallel()<br/>[Workload.cc:242]"]
    PolicySwitch -->|"ParallelismPolicy::Transformer"| Trans["iterate_hybrid_parallel_Transformer()<br/>[Workload.cc:700]"]
    PolicySwitch -->|"ParallelismPolicy::TransformerFwdInBckwd"| TransFwd["iterate_hybrid_parallel_Transformer_fwd_in_bckwd()<br/>[Workload.cc:791]"]
    PolicySwitch -->|"ParallelismPolicy::DLRM"| DLRM["iterate_hybrid_parallel_DLRM()<br/>[Workload.cc:930]"]
    PolicySwitch -->|"ParallelismPolicy::Model"| Model["iterate_model_parallel()<br/>[Workload.cc:613]"]
    PolicySwitch -->|"ParallelismPolicy::HybridDataModel"| HDM["iterate_hybrid_parallel_data_model()<br/>[Workload.cc:399]"]
    PolicySwitch -->|"ParallelismPolicy::HybridModelData"| HMD["iterate_hybrid_parallel_model_data()<br/>[Workload.cc:489]"]
    PolicySwitch -->|"ParallelismPolicy::DistributedInference"| Infer["iterate_distributed_inference()<br/>[Workload.cc:579]"]
    PolicySwitch -->|"ParallelismPolicy::HybridCustomized"| Custom["iterate_hybrid_parallel_customized()<br/>[Workload.cc:309]"]
    
    Data --> StateLoop["State Machine Loop:<br/>LoopState::{Forward_Pass,<br/>Weight_Gradient,<br/>Input_Gradient}"]
    Trans --> StateLoop
    TransFwd --> StateLoopCheckpoint["State Machine Loop<br/>+ Forward_In_BackPass"]
```

The policy is decoded from the workload file header using `decode_parallelsim()` [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1046-1071](), which maps string identifiers (e.g., "HYBRID_TRANSFORMER_FWD_IN_BCKWD") to `ParallelismPolicy` enum values.

Sources: [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:87-119](), [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1046-1071]()

## Core Parallelism Dimensions

SimAI models four primary parallelism dimensions that can be combined in hybrid policies. These are managed via `MockNccl::GroupType` and logical topology dimensions.

### Tensor Parallelism (TP)
Tensor parallelism splits individual tensor operations across a group of devices, typically within a node.
- **Configuration:** `model_parallel_npu_group` parameter.
- **Group Type:** `MockNccl::GroupType::TP` [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:43]().
- **Implementation:** Often involves `AllGather` and `ReduceScatter` or `AllReduce`.

### Data Parallelism (DP)
Data parallelism replicates the model and partitions training data.
- **Configuration:** Derived from total GPUs divided by other parallel factors.
- **Group Type:** `MockNccl::GroupType::DP` [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:44]().
- **Implementation:** Typically uses `AllReduce` for weight gradient synchronization.

### Expert Parallelism (EP)
Used in Mixture-of-Experts (MoE) models to distribute expert layers.
- **Configuration:** `expert_parallel_npu_group` (or `ep:`) parameter.
- **Group Type:** `MockNccl::GroupType::EP` [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:46]().
- **Implementation:** Heavily relies on `AlltoAll` communication.

### Pipeline Parallelism (PP)
Partitions the model into stages across different devices.
- **Configuration:** `pipeline_model_parallelism` (or `pp:`) parameter.
- **Group Type:** `MockNccl::GroupType::PP` [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:45]().
- **Implementation:** Uses point-to-point send/recv between stages.

**Parallelism Dimensions and Code Entities**
```mermaid
graph LR
    subgraph "Parallelism Parameters [Workload.hh]"
        TP_Size["model_parallel_npu_group<br/>[line 76]"]
        EP_Size["expert_parallel_npu_group<br/>[line 77]"]
        PP_Size["pipeline_model_parallelism<br/>[line 78]"]
    end

    subgraph "Group Management [MockNcclGroup.h]"
        GInfo["GroupInfo Class<br/>[line 100]"]
        GType["GroupType Enum<br/>[line 42]"]
    end

    TP_Size --> GInfo
    EP_Size --> GInfo
    PP_Size --> GInfo
    GType --> GInfo
```

Sources: [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:76-82](), [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:42-49](), [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:100-112]()

## Workload Configuration Format

Parallelism policies are configured through the workload file header. The first line specifies the policy name and all configuration parameters.

| Parameter | Field Name | Description | Type |
|-----------|-----------|-------------|------|
| Policy identifier | - | String name of parallelism policy | String |
| `model_parallel_NPU_group:` | `model_parallel_npu_group` | Tensor parallel size (TP) | int |
| `ep:` | `expert_parallel_npu_group` | Expert parallel size (EP) | int |
| `pp:` | `pipeline_model_parallelism` | Pipeline parallel size (PP) | int |
| `vpp:` | `vpp` | Virtual pipeline parallel size | int |
| `ga:` | `GA` | Gradient accumulation steps | int |
| `all_gpus:` | `all_gpus` | Total number of GPUs | int |
| `pp_comm:` | `pp_commsize` | Pipeline communication size (bytes) | uint32_t |

**Workload Header Parsing Flow**
```mermaid
graph TB
    WLFile["workload.txt"]
    
    WLFile --> ReadFirstLine["Read first line<br/>[Workload.cc:1152]"]
    
    ReadFirstLine --> TokenizeHeader["Tokenize string stream<br/>[Workload.cc:1165]"]
    
    TokenizeHeader --> DecodePolicy["decode_parallelsim()<br/>[Workload.cc:1046]"]
    
    DecodePolicy --> ParallelismEnum["Set parallelismPolicy<br/>[Workload.cc:1168]"]
    
    TokenizeHeader --> ParseParams["Parse parameters in loop<br/>[Workload.cc:1173-1190]"]
    
    ParseParams --> TPField["if 'model_parallel_NPU_group:'<br/>model_parallel_npu_group = stoi()"]
    ParseParams --> EPField["if 'ep:'<br/>expert_parallel_npu_group = stoi()"]
    ParseParams --> PPField["if 'pp:'<br/>pipeline_model_parallelism = stoi()"]
    
    ParallelismEnum --> DecodeInvolvedDims["decode_involved_dimensions()<br/>[Workload.cc:1253]"]
```

Sources: [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1152-1269]()

## Example Policy: Hybrid Transformer

The `iterate_hybrid_parallel_Transformer()` function [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:700-789]() implements a common strategy for transformer models.

**Execution Flow and Barrier Logic:**
1.  **Forward Pass:** Issues forward communication with `CollectiveBarrier::Blocking` [Workload.cc:721](). This ensures the next compute layer doesn't start until the current communication finishes.
2.  **Input Gradient:** Also uses `CollectiveBarrier::Blocking` [Workload.cc:782]().
3.  **Weight Gradient:** Uses `CollectiveBarrier::Non_Blocking` [Workload.cc:745](). This allows weight gradient synchronization to overlap with the input gradient computation of the previous layer (since it is a backward pass).

**Hybrid Transformer State Transitions**
```mermaid
stateDiagram-v2
    [*] --> Forward_Pass
    
    Forward_Pass --> Forward_Pass : "index++ < SIZE"
    Forward_Pass --> Input_Gradient : "index >= SIZE<br/>[Workload.cc:727]"
    
    Input_Gradient --> Weight_Gradient : "issue_input_grad_comm()<br/>[Workload.cc:782]"
    
    Weight_Gradient --> Input_Gradient : "index > 0<br/>[Workload.cc:763]"
    Weight_Gradient --> Forward_Pass : "index == -1<br/>pass_counter++<br/>[Workload.cc:755]"
    
    Weight_Gradient --> Wait_For_Sim_Finish : "pass_counter == TOTAL_PASS"
```

Sources: [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:700-789]()

## Dimension Involvement Per Policy

The `decode_involved_dimensions()` function [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1072-1133]() maps policies to logical dimensions. This determines which dimensions are used for each phase (fwd, ig, wg).

For `Transformer` policies:
- **Boundary Calculation:** It uses `generator->break_dimension(model_parallel_npu_group)` [Workload.cc:1116]() to find the split point in the topology.
- **Forward/Input Gradient:** Involved dimensions are those *below* or equal to the boundary (TP dimensions) [Workload.cc:1121-1123]().
- **Weight Gradient:** Involved dimensions are those *above* the boundary (DP dimensions) [Workload.cc:1124-1126]().

**Dimension Logic Diagram**
```mermaid
graph TB
    Policy["Transformer Policy"] --> BreakDim["Sys::break_dimension()<br/>[Workload.cc:1116]"]
    
    BreakDim --> Boundary["model_parallel_boundary"]
    
    Boundary --> FwdDims["Dimensions [0...Boundary]<br/>Assigned to FWD/IG<br/>(Tensor Parallel)"]
    Boundary --> WGDims["Dimensions [Boundary+1...N]<br/>Assigned to WG<br/>(Data Parallel)"]
    
    FwdDims --> LayerIssue["Layer::issue_forward_pass_comm()<br/>uses fwd_pass_comm_involved_dimensions"]
```

Sources: [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1072-1133](), [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:157-165]()

## Bus Bandwidth Configuration

In SimAI-Analytical mode, policies rely on the `busbw.yaml` file to determine the effective bandwidth for different parallelism dimensions.

| Dimension in YAML | Mapping in Code | Purpose |
|-------------------|-----------------|---------|
| `TP` | `GroupType::TP` | NVLink-level intra-node communication |
| `DP` | `GroupType::DP` | Inter-node NIC communication for gradients |
| `EP` | `GroupType::EP` | All-to-all expert routing |
| `PP` | `GroupType::PP` | Pipeline stage transfers |

The function `Layer::compute_time` [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:1609-1662]() uses these bandwidths to calculate the `Tick` duration of a collective operation based on the data size and the number of ranks involved in that specific parallelism group.

Sources: [example/busbw.yaml:1-18](), [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:1609-1662]()

---

# Page: Collective Communication Models

# Collective Communication Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/system/calbusbw.cc](astra-sim-alibabacloud/astra-sim/system/calbusbw.cc)
- [astra-sim-alibabacloud/astra-sim/system/calbusbw.h](astra-sim-alibabacloud/astra-sim/system/calbusbw.h)
- [astra-sim-alibabacloud/astra-sim/system/collective/HalvingDoubling.cc](astra-sim-alibabacloud/astra-sim/system/collective/HalvingDoubling.cc)
- [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.cc](astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.cc)
- [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.hh](astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.hh)
- [astra-sim-alibabacloud/astra-sim/system/collective/Ring.cc](astra-sim-alibabacloud/astra-sim/system/collective/Ring.cc)
- [astra-sim-alibabacloud/inputs/ratio/ata_ratio.csv](astra-sim-alibabacloud/inputs/ratio/ata_ratio.csv)

</details>



This page documents the collective communication models implemented in SimAI, including AllReduce, AllGather, ReduceScatter, and AlltoAll operations. These models break down high-level collective operations into detailed point-to-point communication flows using various algorithms such as Ring, Tree, NVLS (NVLink Sharp), and Halving-Doubling.

---

## Overview

SimAI models collective communication operations by decomposing them into sets of point-to-point message flows. This decomposition enables accurate simulation of network congestion, bandwidth utilization, and timing characteristics for distributed training and inference workloads.

The system supports two simulation approaches:
- **Analytical Mode**: Uses bus bandwidth abstractions and ratios for fast estimation.
- **Simulation Mode**: Generates detailed flow models executed through ns-3 or RDMA backends for packet-level accuracy.

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:21-45](), [astra-sim-alibabacloud/astra-sim/system/calbusbw.cc:106-160]()

---

## Collective Operation Types

SimAI models four primary collective communication patterns defined in the `ComType` enum:

| ComType | Description | Primary Use Case |
|---------|-------------|------------------|
| `All_Reduce` | Reduce data across all ranks, then broadcast result | Data-parallel gradient synchronization |
| `Reduce_Scatter` | Reduce and scatter result chunks to all ranks | First phase of AllReduce decomposition |
| `All_Gather` | Gather data from all ranks to all ranks | Second phase of AllReduce decomposition |
| `All_to_All` | Each rank sends unique data to every other rank | Expert-parallel routing (MoE models) |

```mermaid
graph TB
    subgraph CollectiveTypes["Collective Operation Types (ComType)"]
        AR["All_Reduce<br/>Complete reduction<br/>and broadcast"]
        RS["Reduce_Scatter<br/>Reduce + scatter<br/>result chunks"]
        AG["All_Gather<br/>Gather all chunks<br/>to all ranks"]
        A2A["All_to_All<br/>Permutation exchange<br/>across ranks"]
    end
    
    subgraph Decomposition["Common Decomposition"]
        AR --> RS
        AR --> AG
        Note1["AllReduce = ReduceScatter + AllGather"]
    end
    
    subgraph UseCases["Usage in Training"]
        DP["Data Parallel:<br/>AllReduce gradients"]
        TP["Tensor Parallel:<br/>AllReduce activations"]
        EP["Expert Parallel:<br/>AllToAll routing"]
        
        AR --> DP
        AR --> TP
        A2A --> EP
    end
```

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:21-29]()

---

## Implementation Algorithms

Collective operations are implemented using different algorithms, specified by the `CollectiveImplementationType` enum. The choice of algorithm affects communication patterns, bandwidth utilization, and latency characteristics.

### Supported Algorithm Types

| Algorithm | Class Name | Characteristics |
|-----------|------------|-----------------|
| `Ring` | `Ring` | Sequential data passing in a ring topology. Optimal for large messages. |
| `Tree` | `NcclTreeFlowModel` | Hierarchical reduction/broadcast. Better for multi-node latency. |
| `HalvingDoubling` | `HalvingDoubling` | Recursive halving/doubling. Low latency for power-of-2 ranks. |
| `NVLS` | `MockNcclGroup` | Hardware-accelerated reduction via NVSwitch. |
| `NcclFlowModel` | `MockNcclGroup` | General NCCL-compatible flow model generation. |

### Bus Bandwidth Calculation (Analytical Mode)
In Analytical mode, the system calculates the effective bandwidth based on the algorithm and hardware type (e.g., H100, A100, CX7 NICs).

- **Tree Bus Bandwidth**: Calculated using `calcTreeBusBw` based on NVLink and NIC bandwidth [astra-sim-alibabacloud/astra-sim/system/calbusbw.cc:49-67]().
- **NVLS Bus Bandwidth**: Calculated using `calcNVLSBusBw` for H100/H800/H20 architectures [astra-sim-alibabacloud/astra-sim/system/calbusbw.cc:69-89]().
- **Ratios**: The system uses CSV lookup tables (e.g., `ata_ratio.csv`) to apply efficiency ratios based on data size and rank count [astra-sim-alibabacloud/astra-sim/system/calbusbw.cc:47](), [astra-sim-alibabacloud/inputs/ratio/ata_ratio.csv:1-12]().

**Sources:** [astra-sim-alibabacloud/astra-sim/system/calbusbw.cc:11-104](), [astra-sim-alibabacloud/astra-sim/system/calbusbw.h:25-50]()

---

## Ring Algorithm Implementation

The `Ring` class implements the standard ring algorithm. It calculates `stream_count` based on the collective type (e.g., `2 * (nodes_in_ring - 1)` for `All_Reduce`) [astra-sim-alibabacloud/astra-sim/system/collective/Ring.cc:47-49]().

### Ring Execution Flow
1. **Initialization**: Sets up `current_sender` and `current_receiver` based on the topology [astra-sim-alibabacloud/astra-sim/system/collective/Ring.cc:26-27]().
2. **Packet Insertion**: `insert_packet` creates `MyPacket` objects for zero-latency (local) and non-zero-latency (network) transfers [astra-sim-alibabacloud/astra-sim/system/collective/Ring.cc:180-227]().
3. **Data Flow**:
    - `Reduce_Scatter`: Sets `processed = true` for network packets to indicate a reduction operation [astra-sim-alibabacloud/astra-sim/system/collective/Ring.cc:211-213]().
    - `All_Reduce`: Alternates `processed` state across ring phases [astra-sim-alibabacloud/astra-sim/system/collective/Ring.cc:212]().

**Sources:** [astra-sim-alibabacloud/astra-sim/system/collective/Ring.cc:10-93](), [astra-sim-alibabacloud/astra-sim/system/collective/Ring.cc:180-230]()

---

## Tree Algorithm Implementation

The `NcclTreeFlowModel` class handles tree-based collectives, often used in multi-node NCCL simulations.

### Tree Flow Logic
The model uses an in-degree mapping to track dependencies between flows in the tree [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.cc:122-128]().

```mermaid
graph TD
    subgraph TreeCode["NcclTreeFlowModel Entities"]
        Model["NcclTreeFlowModel<br/>NcclTreeFlowModel.cc"]
        Map["indegree_mapping<br/>(Flow Dependencies)"]
        Flows["_flow_models<br/>(SingleFlow Map)"]
    end

    subgraph Events["Event Handling"]
        Recv["EventType::PacketReceived<br/>run()"]
        Ready["ready(channel, flow)<br/>Check in-degree"]
        PhyReady["phy_ready()<br/>(Physical Mode)"]
    end

    Recv -->|Decrements| Map
    Map -->|If 0| Ready
    Ready -->|Triggers| SimSend["sim_send()<br/>AstraNetworkAPI"]
```

**Key Functions:**
- `init_indegree_mapping()`: Initializes the number of parent flows each flow must wait for [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.cc:122]().
- `run()`: Processes `EventType::PacketReceived`. It identifies the `next_flow_list` from the packet tag and decrements their in-degrees [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.cc:145-190]().
- `FlowCriticalSection`: A spin-lock mechanism to ensure atomic updates to shared flow states [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.hh:102-121]().

**Sources:** [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.cc:34-120](), [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.cc:145-200](), [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.hh:41-70]()

---

## Halving-Doubling Algorithm

The `HalvingDoubling` class implements recursive halving (for reduction) and recursive doubling (for broadcast/gather).

### Implementation Logic
- **Stream Count**: Set to `2 * log2(nodes_in_ring)` for `All_Reduce` [astra-sim-alibabacloud/astra-sim/system/collective/HalvingDoubling.cc:44-47]().
- **Phase Transitions**: `process_max_count()` manages the doubling/halving of `rank_offset` and `msg_size` as the algorithm progresses through the log-N steps [astra-sim-alibabacloud/astra-sim/system/collective/HalvingDoubling.cc:164-186]().
- **Direction**: `specify_direction()` determines whether a rank communicates clockwise or anticlockwise in a given step based on its index and the current `rank_offset` [astra-sim-alibabacloud/astra-sim/system/collective/HalvingDoubling.cc:94-105]().

**Sources:** [astra-sim-alibabacloud/astra-sim/system/collective/HalvingDoubling.cc:14-90](), [astra-sim-alibabacloud/astra-sim/system/collective/HalvingDoubling.cc:164-186]()

---

## Collective Data Flow and Packet Bundling

Collectives interact with the `PacketBundle` class to move data between the Memory Agent (MA) and the Network Processing Unit (NPU).

```mermaid
graph LR
    subgraph CollectiveAlgorithm["Algorithm Subclasses"]
        Ring["Ring.cc"]
        Tree["NcclTreeFlowModel.cc"]
        HD["HalvingDoubling.cc"]
    end

    subgraph Bundling["Packet Processing"]
        PB["PacketBundle<br/>PacketBundle.cc"]
        MA["Memory Agent<br/>(Local Mem)"]
        NPU["NPU<br/>(Network)"]
    end

    Ring -->|release_packets| PB
    HD -->|release_packets| PB
    PB -->|send_to_MA| MA
    PB -->|send_to_NPU| NPU
```

**Implementation Details:**
- `release_packets()`: Gathers `locked_packets` and creates a `PacketBundle` to initiate transmission [astra-sim-alibabacloud/astra-sim/system/collective/Ring.cc:111-137](), [astra-sim-alibabacloud/astra-sim/system/collective/HalvingDoubling.cc:120-146]().
- `NPU_to_MA` flag: Determines if the data is being received from the network to local memory (`true`) or sent from local memory to the network (`false`) [astra-sim-alibabacloud/astra-sim/system/collective/Ring.cc:115-135]().

**Sources:** [astra-sim-alibabacloud/astra-sim/system/collective/Ring.cc:111-137](), [astra-sim-alibabacloud/astra-sim/system/collective/HalvingDoubling.cc:120-146]()

---

## Summary of Analytical Bandwidth Selection

The file `calbusbw.cc` contains the logic for selecting the "Bus Bandwidth" used in fast analytical simulations.

| Algorithm Requested | Logic |
|---------------------|-------|
| `ring` | Returns `all_gather_bus_bw` (min of NVLink and NIC aggregate) [astra-sim-alibabacloud/astra-sim/system/calbusbw.cc:162-164](). |
| `tree` | Returns `tree_bus_bw` (calculated via `calcTreeBusBw`) [astra-sim-alibabacloud/astra-sim/system/calbusbw.cc:164-165](). |
| `nvls` / `nvlstree` | Returns `nvls_bus_bw` (requires H-series GPUs and 8 GPUs/node) [astra-sim-alibabacloud/astra-sim/system/calbusbw.cc:166-175](). |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/calbusbw.cc:161-185](), [astra-sim-alibabacloud/astra-sim/system/calbusbw.h:46]()

---

# Page: Mock NCCL Implementation

# Mock NCCL Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h](astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc](astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h](astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h)
- [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.cc](astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.cc)
- [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.hh](astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.hh)
- [astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc](astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc)
- [astra-sim-alibabacloud/astra-sim/workload/Workload.cc](astra-sim-alibabacloud/astra-sim/workload/Workload.cc)

</details>



## Purpose and Scope

The Mock NCCL implementation provides a software abstraction layer that emulates NCCL (NVIDIA Collective Communications Library) collective communication operations by decomposing them into point-to-point message flows. Rather than executing actual NCCL operations, this system generates detailed flow models that represent the underlying communication patterns, enabling SimAI to simulate collective operations with algorithm-level accuracy.

This page covers the internal mechanics of `MockNcclGroup` and `MockNcclComm`, flow model generation, and channel topology construction. For information about how collective operations are invoked at the system level, see [Communication and Parallelism](#6). For details on how flow models are executed in the network layer, see [Network Abstraction Layer](#5.4).

**Sources:** [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:1-100]()

## Architecture Overview

```mermaid
graph TB
    subgraph "System Layer"
        Workload["Workload.cc<br/>Issue Collectives"]
        Sys["Sys.hh<br/>System Coordinator"]
    end
    
    subgraph "Mock NCCL Core"
        GlobalGroup["MockNcclGroup.h<br/>GlobalGroup"]
        MockComm["MockNcclComm<br/>Per-rank Comm Handler"]
        GroupInfo["GroupInfo<br/>Per-group metadata"]
    end
    
    subgraph "Channel Generation"
        RingGen["generateringchannels()<br/>Ring topology"]
        TreeGen["genInterDouBinTree()<br/>Tree topology"]
    end
    
    subgraph "Flow Model Generation"
        FlowGen["getFlowModels()<br/>Entry point"]
        AllReduce["genAllReduceFlowModels()"]
        AllGather["genAllGatherFlowModels()"]
        ReduceScatter["genReduceScatterFlowModels()"]
        AlltoAll["genAlltoAllFlowModels()"]
    end
    
    subgraph "Collective Execution"
        NcclFlowModel["NcclTreeFlowModel.cc<br/>Execute flows"]
        AstraNet["ASTRASimNetwork<br/>sim_send / sim_recv"]
    end
    
    Workload --> Sys
    Sys --> GlobalGroup
    GlobalGroup --> MockComm
    MockComm --> GroupInfo
    
    GroupInfo --> RingGen
    GroupInfo --> TreeGen
    
    Sys --> FlowGen
    FlowGen --> AllReduce
    FlowGen --> AllGather
    FlowGen --> ReduceScatter
    FlowGen --> AlltoAll
    
    AllReduce --> NcclFlowModel
    AllGather --> NcclFlowModel
    
    NcclFlowModel --> AstraNet
```

**Diagram: Mock NCCL Architecture and Data Flow**

The Mock NCCL system operates in three phases:

1. **Group Initialization**: `MockNcclGroup` creates parallel strategy groups (TP, DP, EP, etc.) and generates channel topologies based on the GPU count and parallelism policy [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:26-160]().
2. **Flow Model Generation**: Collective operations are decomposed into `SingleFlow` objects representing point-to-point transfers [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:25-62]().
3. **Flow Execution**: `NcclTreeFlowModel` issues actual `sim_send`/`sim_recv` calls to the network backend based on flow dependencies [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.cc:134-210]().

**Sources:** [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:26-160](), [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.cc:134-210](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:107-136]()

## Core Data Structures

### MockNcclGroup

The `MockNcclGroup` class manages all parallelism strategy groups within a simulation.

| Field | Type | Purpose |
|-------|------|---------|
| `AllGroups` | `map<int, GroupInfo>` | Maps group index to group metadata [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:126-126]() |
| `GroupIndex` | `map<pair<int, GroupType>, int>` | Maps (rank, type) to group index [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:125-125]() |
| `Allringchannels` | `map<int, RingChannels>` | Ring topologies per group [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:128-128]() |
| `Alltreechannels` | `map<int, TreeChannels>` | Tree topologies per group [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:130-130]() |
| `flow_models` | `map<string, map<int, shared_ptr<FlowModels>>>` | Cached flow models [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:136-136]() |
| `g_flow_id` | `int` | Global flow ID counter [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:133-133]() |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:120-138]()

### GroupInfo

```mermaid
classDiagram
    class GroupInfo {
        +int group_index
        +GroupType type
        +int nNodes
        +int nRanks
        +vector~int~ Ranks
        +vector~int~ NVSwitchs
    }
    
    class GroupType {
        <<enumeration>>
        TP
        DP
        PP
        EP
        DP_EP
    }
    
    GroupInfo --> GroupType
```

**Diagram: GroupInfo Structure**

`GroupInfo` stores metadata for a single parallelism group:
- `group_index`: Unique identifier [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:102-102]().
- `type`: Parallelism strategy (TP, DP, EP, DP_EP, PP) [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:103-103]().
- `nNodes`: Number of physical nodes spanned [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:104-104]().
- `nRanks`: Total ranks in group [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:105-105]().
- `Ranks`: List of rank IDs [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:106-106]().

**Sources:** [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:100-112]()

### FlowModels and SingleFlow

```mermaid
classDiagram
    class SingleFlow {
        +int flow_id
        +int src
        +int dest
        +uint64_t flow_size
        +vector~int~ parent_flow_id
        +vector~int~ child_flow_id
        +int channel_id
        +int chunk_id
    }
    
    class FlowModels {
        <<map>>
        key: pair~int, int~
        value: SingleFlow
    }
    
    FlowModels --> SingleFlow : contains
```

**Diagram: Flow Model Data Structures**

- **`SingleFlow`**: Represents one point-to-point transfer in a collective operation [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:25-62]().
  - `parent_flow_id`: Flow dependencies that must complete before this flow [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:31-31]().
  - `child_flow_id`: Flows that depend on this one [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:32-32]().
  
- **`FlowModels`**: Map from `(channel_id, flow_id)` to `SingleFlow` objects [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:38-38]().

**Sources:** [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:25-62](), [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:38-38]()

## Group Initialization

### Group Creation Algorithm

The `MockNcclGroup` constructor initializes groups for different parallelism strategies:

1. **TP Groups**: Created by partitioning ranks into contiguous blocks of `_TP_size` [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:50-70]().
2. **DP Groups**: Created by selecting ranks with a stride of `DP_nums` [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:72-92]().
3. **EP Groups**: Sub-divided from TP groups to support Expert Parallelism [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:104-130]().
4. **DP_EP Groups**: Hybrid groups combining DP and EP logic [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:132-158]().

**Sources:** [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:26-160]()

## Channel Generation

### Ring Channel Generation

Ring channels define circular communication topologies. The `generateringchannels` function builds these by:
1. Identifying local rings within nodes [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:162-170]().
2. Linking local rings across nodes using a calculated delta offset [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:171-185]().
3. Storing `prev` and `next` pointers for each rank in the ring [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:186-200]().

**Sources:** [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:162-210]()

### Tree Channel Generation

Tree channels support hierarchical collectives like binary tree AllReduce.
- `genInterDouBinTree`: Generates a Double Binary Tree topology across nodes [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:156-156]().
- `ncclTree` structure: Tracks parent (`up`) and children (`down`) for each rank [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:79-88]().

**Sources:** [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:79-88](), [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:156-156]()

## Flow Model Generation

### AllReduce Flow Model Generation

AllReduce can be implemented via Ring, Tree, or NVLS algorithms.
- **Ring AllReduce**: Decomposed into Reduce-Scatter and All-Gather phases [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:144-144]().
- **Tree AllReduce**: Decomposed into Up-Tree Reduce and Down-Tree Broadcast [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:153-154]().
- **NVLS AllReduce**: Utilizes NVSwitch hardware acceleration features [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:145-148]().

**Sources:** [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:143-154]()

## Execution Logic: NcclTreeFlowModel

The `NcclTreeFlowModel` class manages the execution of generated flows.

### Dependency Management
- **`indegree_mapping`**: Tracks how many parent flows a specific flow is waiting for [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.hh:59-59]().
- **`run()`**: Entry point for handling events like `General` (initial trigger) or `PacketReceived` (completion of a dependency) [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.cc:134-151]().

### Packet Handling
When a packet is received:
1. The `free_packets` counter for the specific channel/sender is decremented [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.cc:169-169]().
2. The `indegree_mapping` for dependent child flows is updated [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.cc:187-187]().
3. If a child flow's in-degree reaches zero, it is marked as `ready` and executed [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.cc:188-188]().

**Sources:** [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.cc:134-200](), [astra-sim-alibabacloud/astra-sim/system/collective/NcclTreeFlowModel.hh:41-70]()

## Integration with Network Backend

The Mock NCCL implementation bridges to the NS-3 backend via `ASTRASimNetwork`:

- **`sim_send`**: Initiates a flow by calling `SendFlow` which installs an NS-3 `RdmaClientHelper` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:107-132]().
- **`sim_recv`**: Registers a receiver. If the packet has already arrived (found in `recvHash`), the callback is executed immediately [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:134-170]().
- **`ncclFlowTag`**: A metadata structure passed through the network stack to identify flows, channels, and dependencies [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:141-153]().

**Sources:** [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:107-170](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:107-164]()

---

# Page: Network Topologies

# Network Topologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py](astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py)
- [docs/images/DCN+.jpg](docs/images/DCN+.jpg)
- [docs/images/simai_raw.png](docs/images/simai_raw.png)
- [docs/images/simai_topo.png](docs/images/simai_topo.png)
- [docs/images/simai_visual.png](docs/images/simai_visual.png)

</details>



This page documents the network topology modeling and generation system in SimAI. The system provides tools to create detailed network configurations for large-scale AI clusters, supporting three major datacenter architectures: Spectrum-X, AlibabaHPN, and DCN+. These topologies are used primarily by the NS-3 simulation backend to model realistic contention, latency, and throughput for distributed AI training and inference workloads.

For details on specific architecture configurations, see [Topology Templates](#7.1). For information on using the generation tools, see [Topology Generation Script](#7.2).

## Supported Network Architectures

SimAI supports three production-scale datacenter network architectures, each optimized for different deployment scales and performance characteristics.

### Architecture Modeling Space

The following diagram bridges the high-level architecture concepts to the generation logic within the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
        SX["Spectrum-X"]
        HPN["AlibabaHPN"]
        DCN["DCN+"]
    end

    subgraph "Code Entity Space (gen_Topo_Template.py)"
        F1["Rail_Opti_SingleToR()"]
        F2["Rail_Opti_DualToR_SinglePlane()"]
        F3["Rail_Opti_DualToR_DualPlane()"]
        F4["No_Rail_Opti_SingleToR()"]
        F5["No_Rail_Opti_DualToR()"]
    end

    SX --- F1
    HPN --- F2
    HPN --- F3
    DCN --- F4
    DCN --- F5
```
**Sources:** [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:531-586]()

### Architecture Characteristics

| Architecture | Primary Template Logic | Rail Optimization | Typical Scale |
|--------------|------------------------|-------------------|---------------|
| **Spectrum-X** | `Rail_Opti_SingleToR` | Enabled by default | Up to 4096 GPUs |
| **AlibabaHPN** | `Rail_Opti_DualToR_SinglePlane` | Enabled by default | Up to 15360 GPUs |
| **DCN+** | `No_Rail_Opti_SingleToR` | Disabled by default | Up to 512 GPUs |

**Sources:** [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:531-586]()

## Topology Generation Workflow

The topology generation process is handled by `gen_Topo_Template.py`. It translates user-defined parameters (GPU count, bandwidth, latency) into a structural representation of nodes and links.

### From Parameters to Topology File

```mermaid
flowchart TD
    subgraph "Input Parameters (argparse)"
        GPU["-g (Total GPUs)"]
        GPS["-gps (GPUs per Server)"]
        TOPO["-topo (Architecture)"]
    end

    subgraph "Generation Logic"
        Check["analysis_template()"]
        Gen["Rail_Opti / No_Rail_Opti Functions"]
    end

    subgraph "Output File Format"
        Header["Header: nodes, gpus_per_server, switch_nodes, links"]
        SwitchIDs["Switch Node ID List"]
        LinkEntries["Link: src, dst, bw, lat, error_rate"]
    end

    GPU --> Check
    GPS --> Check
    TOPO --> Check
    Check --> Gen
    Gen --> Header
    Header --> SwitchIDs
    SwitchIDs --> LinkEntries
```
**Sources:** [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:469-514](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:40-42]()

## Network Hierarchy and Components

The system models a multi-tier hierarchy consisting of internal server connections and external fabric switches.

- **Intra-Server**: Modeled using `nv_switch` entities and `nvlink_bw` bandwidth [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:28-33]().
- **Access Layer**: Modeled as `asw_switch` (Access Switches), typically connecting servers within a rack [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:44-54]().
- **Aggregation Layer**: Modeled as `psw_switch` (Pod Switches) for inter-rack communication [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:55-56]().
- **Core Layer**: Modeled as `dsw_switch` (DataCenter Switches) for cross-pod traffic [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:57-58]().

## Integration with Simulation

The generated topology files are essential for the `SimAI-Simulation` mode. The NS-3 backend parses these files to build the network graph used for packet-level simulation.

- **NS-3 Parsing**: The `AstraSimNetwork` class in the NS-3 frontend reads the generated topology to initialize the simulation environment [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:272-284]().
- **Communication Groups**: Topology information informs the `MockNcclGroup` how to map logical ranks to physical node IDs for collective algorithms like Ring or Tree [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:26-160]().

---

## Child Pages
- [Topology Templates](#7.1) — Document predefined templates: Spectrum-X, AlibabaHPN, DCN+, with their characteristics.
- [Topology Generation Script](#7.2) — Explain `gen_Topo_Template.py` usage, parameters, and output format.

---

# Page: Topology Templates

# Topology Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py](astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py)
- [docs/images/DCN+.jpg](docs/images/DCN+.jpg)
- [docs/images/DCN+DualToR.jpg](docs/images/DCN+DualToR.jpg)
- [docs/images/DCN+SingleToR.jpg](docs/images/DCN+SingleToR.jpg)
- [docs/images/HPNDualPlane.jpg](docs/images/HPNDualPlane.jpg)
- [docs/images/HPNSinglePlane.jpg](docs/images/HPNSinglePlane.jpg)
- [docs/images/Spectrum-X.jpg](docs/images/Spectrum-X.jpg)

</details>



This document describes the predefined network topology templates available in SimAI for simulation mode. These templates represent common datacenter network architectures used in AI training clusters, including Spectrum-X, Alibaba HPN, and DCN+. Each template encodes specific connectivity patterns, switch hierarchies, and default bandwidth configurations.

For information on how to generate topology files using these templates, see [Topology Generation Script](#7.2). For broader context on network simulation, see [SimAI-Simulation Mode (NS-3)](#3.2).

## Available Templates

SimAI provides three primary topology templates, each representing a different datacenter network architecture. These templates are defined in `astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py` [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:1-4]() and selected via the `analysis_template()` function [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:469-515]().

```mermaid
graph TB
    Templates["Topology Templates"]
    
    SpectrumX["Spectrum-X<br/>Rail-Optimized<br/>Single-ToR<br/>Single-Plane"]
    
    AlibabaHPN["AlibabaHPN<br/>Rail-Optimized<br/>Dual-ToR"]
    HPN_Single["Single Plane<br/>Rail_Opti_DualToR_SinglePlane()"]
    HPN_Dual["Dual Plane<br/>Rail_Opti_DualToR_DualPlane()"]
    
    DCN["DCN+<br/>Single-Plane"]
    DCN_Single["Single-ToR<br/>No_Rail_Opti_SingleToR()"]
    DCN_Dual["Dual-ToR<br/>No_Rail_Opti_DualToR()"]
    
    Templates --> SpectrumX
    Templates --> AlibabaHPN
    Templates --> DCN
    
    AlibabaHPN --> HPN_Single
    AlibabaHPN --> HPN_Dual
    
    DCN --> DCN_Single
    DCN --> DCN_Dual
```

**Sources:** [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:473-515](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:517-597]()

## Template Characteristics

Each template is characterized by three architectural features:

| Feature | Description | Applicable Templates |
|---------|-------------|---------------------|
| **Rail-Optimized** | Each GPU connects to a dedicated ASW switch, providing isolated communication paths | Spectrum-X, AlibabaHPN |
| **Dual-ToR** | Each server connects to two Top-of-Rack switches for redundancy | AlibabaHPN, DCN+ (optional) |
| **Dual-Plane** | Network split into two independent planes at the PSW layer | AlibabaHPN (optional) |

The templates are implemented by specific generator functions in the codebase:

```mermaid
graph LR
    subgraph "Generator Functions"
        RailSingle["Rail_Opti_SingleToR()"]
        RailDualSingle["Rail_Opti_DualToR_SinglePlane()"]
        RailDualDual["Rail_Opti_DualToR_DualPlane()"]
        NoRailSingle["No_Rail_Opti_SingleToR()"]
        NoRailDual["No_Rail_Opti_DualToR()"]
    end
    
    subgraph "Template Mappings"
        SpecX["Spectrum-X"] --> RailSingle
        HPN_SP["AlibabaHPN<br/>(--dp not set)"] --> RailDualSingle
        HPN_DP["AlibabaHPN<br/>(--dp set)"] --> RailDualDual
        DCN_ST["DCN+<br/>(--dt not set)"] --> NoRailSingle
        DCN_DT["DCN+<br/>(--dt set)"] --> NoRailDual
    end
```

**Sources:** [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:9-93](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:94-191](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:192-291](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:293-373](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:375-466]()

## Spectrum-X Template

Spectrum-X represents NVIDIA's rail-optimized network architecture with a single ToR configuration. This template is designed for high-performance GPU clusters with full bisection bandwidth.

### Architecture

In this template, each GPU is connected to an NVLink switch network intra-node and an ASW (Access Switch) inter-node.

```mermaid
graph TB
    subgraph "Server (8 GPUs)"
        GPU0["GPU 0"]
        GPU1["GPU 1"]
        GPU7["GPU 7"]
        NVSwitch["nv_switch<br/>(ind_nv in code)"]
        
        GPU0 --- NVSwitch
        GPU1 --- NVSwitch
        GPU7 --- NVSwitch
    end
    
    subgraph "Access Layer (ASW)"
        ASW0["asw_switch[0]<br/>(Rail 0)"]
        ASW1["asw_switch[1]<br/>(Rail 1)"]
        ASW7["asw_switch[7]<br/>(Rail 7)"]
    end
    
    subgraph "Aggregation Layer (PSW)"
        PSW0["psw_switch[0]"]
        PSW1["psw_switch[1]"]
    end
    
    GPU0 -.->|"bandwidth"| ASW0
    GPU1 -.->|"bandwidth"| ASW1
    GPU7 -.->|"bandwidth"| ASW7
    
    ASW0 -->|"ap_bandwidth"| PSW0
    ASW0 -->|"ap_bandwidth"| PSW1
```

### Default Parameters

| Parameter Level | Parameter | Default Value | Description |
|----------------|-----------|---------------|-------------|
| **Whole Structure** | `-topo` | `Spectrum-X` | Template identifier |
| | `-g` | 4096 | Default GPU count |
| | `--ro` | true | Rail-optimized |
| | `--dt` | false | Single-ToR |
| | `--dp` | false | Single-plane |
| **Intra-Host** | `-gps` | 8 | GPUs per server |
| | `-nvbw` | 2880Gbps | NVLink bandwidth [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:537]() |
| **Intra-Segment** | `-bw` | 400Gbps | NIC to ASW bandwidth [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:536]() |
| | `-asn` | 64 | Number of ASW switches |
| **Intra-Pod** | `-psn` | 64 | Number of PSW switches |
| | `-apbw` | 400Gbps | ASW to PSW bandwidth |

**Sources:** [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:531-539](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:9-33]()

## AlibabaHPN Template

Alibaba HPN (High-Performance Network) implements a rail-optimized dual-ToR architecture with optional dual-plane support.

### Architecture Variants

#### Dual-ToR Single-Plane (`Rail_Opti_DualToR_SinglePlane`)

Implemented in `Rail_Opti_DualToR_SinglePlane()` [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:94-191](), where `asw_switch_num_per_segment` is set to `gpu_per_server * 2` [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:96]().

```mermaid
graph TB
    subgraph "Server"
        GPU["8 GPUs"]
        NIC1["NIC 1"]
        NIC2["NIC 2"]
        GPU --- NIC1
        GPU --- NIC2
    end
    
    subgraph "ToR Layer"
        ToR1["asw_switch[i]<br/>(Plane 1)"]
        ToR2["asw_switch[i+1]<br/>(Plane 2)"]
    end
    
    subgraph "Aggregation Layer"
        PSW["psw_switch[]<br/>Single Plane"]
    end
    
    NIC1 --> ToR1
    NIC2 --> ToR2
    
    ToR1 --> PSW
    ToR2 --> PSW
```

### Default Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `-g` | 15360 | Default GPU count [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:541]() |
| `--ro` | true | Rail-optimized |
| `--dt` | true | Dual-ToR |
| `-bw` | 200Gbps | NIC to ASW bandwidth [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:557]() |
| `-apbw` | 400Gbps | ASW to PSW bandwidth [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:558]() |

**Sources:** [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:541-563](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:94-191]()

## DCN+ Template

DCN+ represents a traditional Clos topology without rail optimization. It supports both single-ToR (`No_Rail_Opti_SingleToR`) and dual-ToR (`No_Rail_Opti_DualToR`) configurations.

### Architecture (Single-ToR)

In `No_Rail_Opti_SingleToR()` [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:293-373](), `asw_switch_num_per_segment` is fixed at 1 [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:295](), meaning all GPUs in a segment share the same ToR.

```mermaid
graph TB
    subgraph "Server Group"
        S1["Server 1"]
        S2["Server 2"]
    end
    
    subgraph "ToR Layer"
        ToR["asw_switch[0]"]
    end
    
    subgraph "Aggregation"
        PSW["psw_switch[]"]
    end
    
    S1 --> ToR
    S2 --> ToR
    ToR --> PSW
```

### Default Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `-g` | 512 | Default GPU count [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:564]() |
| `--ro` | false | No rail-optimization |
| `-asn` | 2 | Number of ASW switches [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:575]() |
| `-psn` | 8 | Number of PSW switches [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:576]() |

**Sources:** [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:564-585](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:293-373]()

## Topology File Format

The templates generate text files parsed by the simulator. The header line [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:40-41]() contains:
`nodes` `gpu_per_server` `nv_switch_num` `network_switch_num` `links` `gpu_type`.

The file contains:
1. **Header Line**: Summary of counts.
2. **Switch ID Line**: List of node IDs that are switches [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:49-50]().
3. **Link Definitions**: `source dest bandwidth latency error_rate` [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:73-74]().

### Filename Convention
- **Spectrum-X**: `Spectrum-X_<gpu>g_<gps>gps_<bw>_<type>` [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:35]()
- **AlibabaHPN**: `AlibabaHPN_<gpu>g_<gps>gps_DualToR_...` [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:120]()

**Sources:** [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:34-80]()

## Implementation Constraints

The `analysis_template()` function enforces logic to prevent invalid configurations:

1. **Rail-Optimized Single-ToR**: Does not support Dual Plane [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:513-514]().
2. **Non-Rail-Optimized**: Does not support Dual Plane [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:500-501]().
3. **GPU Capacity**: Functions like `Rail_Opti_SingleToR` check if the requested GPU count exceeds the capacity of the switch configuration (e.g., `segment_num` vs `asw_per_psw`) [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:22-23]().

**Sources:** [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:498-515](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:22-26]()

---

# Page: Topology Generation Script

# Topology Generation Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py](astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py)
- [docs/Tutorial.md](docs/Tutorial.md)
- [docs/images/DCN+.jpg](docs/images/DCN+.jpg)
- [docs/images/Sim-phynet_finished.png](docs/images/Sim-phynet_finished.png)

</details>



The topology generation script (`gen_Topo_Template.py`) is a Python utility that creates network topology files for SimAI-Simulation mode. These topology files define the physical network structure, including GPU nodes, NVSwitches, aggregation switches (ASW), and pod switches (PSW), along with their interconnections and bandwidth specifications. The script supports both template-based generation (for Spectrum-X, AlibabaHPN, DCN+ architectures) and custom topology creation with user-specified parameters.

For information about the predefined topology templates and their characteristics, see [Topology Templates](#7.1). For details on using these topologies in simulation, see [SimAI-Simulation Mode (NS-3)](#3.2).

## Script Location and Purpose

The topology generation script is located at [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:1-601](). It generates text-based topology files that are consumed by the ns-3-alibabacloud network simulator backend during SimAI-Simulation mode execution.

**Primary Functions:**
- Generate topology files for predefined templates (Spectrum-X, AlibabaHPN, DCN+) [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:1-4]().
- Create custom topologies with user-specified network parameters [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:470-494]().
- Support various network architectures: rail-optimized vs non-rail-optimized, single-ToR vs dual-ToR, single-plane vs dual-plane [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:503-514]().
- Calculate and validate switch counts, link counts, and network capacity [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:12-33]().

Sources: [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:1-601]()

## Command-Line Interface

### Basic Usage

```bash
python3 ./astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py [options]
```

### Template-Based Generation

```bash
# Generate Spectrum-X topology with 8 GPUs
python3 ./astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py -topo Spectrum-X -g 8 -psn 1

# Generate dual-plane AlibabaHPN with 64 GPUs
python3 ./astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py -topo AlibabaHPN --dp -g 64 -asn 16 -psn 16

# Generate dual-ToR DCN+ with 128 GPUs
python3 ./astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py -topo DCN+ --dt -g 128 -asn 2 -psn 8
```

### Custom Topology Generation

```bash
# Rail-optimized single ToR with custom parameters
python3 ./astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py -g 32 -bw 200Gbps -gt A100 -psn 8 --ro
```

Sources: [docs/Tutorial.md:176-242]()

## Parameter Hierarchy

The script organizes parameters into four hierarchical levels that correspond to different network layers:

### "Topology Generation Parameters Hierarchy"
```mermaid
graph TB
    subgraph WholeStructure["Whole Structure Parameters"]
        Topo["-topo<br/>Template Name"]
        GPU["-g<br/>Total GPUs"]
        DP["--dp<br/>Dual Plane"]
        DT["--dt<br/>Dual ToR"]
        RO["--ro<br/>Rail Optimized"]
        ER["-er<br/>Error Rate"]
    end
    
    subgraph IntraHost["Intra-Host Parameters<br/>(Within Server)"]
        GPS["-gps<br/>GPUs per Server"]
        GT["-gt<br/>GPU Type"]
        NSPS["-nsps<br/>NVSwitch per Server"]
        NVBW["-nvbw<br/>NVLink Bandwidth"]
        NL["-nl<br/>NVLink Latency"]
        NicLat["-l<br/>NIC Latency"]
    end
    
    subgraph IntraSegment["Intra-Segment Parameters<br/>(NIC to ASW)"]
        BW["-bw<br/>NIC-ASW Bandwidth"]
        ASN["-asn<br/>ASW Switch Count"]
        NPA["-npa<br/>NICs per ASW"]
    end
    
    subgraph IntraPod["Intra-Pod Parameters<br/>(ASW to PSW)"]
        PSN["-psn<br/>PSW Switch Count"]
        APBW["-apbw<br/>ASW-PSW Bandwidth"]
        APP["-app<br/>ASWs per PSW"]
    end
    
    WholeStructure --> IntraHost
    IntraHost --> IntraSegment
    IntraSegment --> IntraPod
```

Sources: [docs/Tutorial.md:185-226](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:470-494]()

### Parameter Reference Table

| Level | Parameter | Short | Description | Default |
|-------|-----------|-------|-------------|---------|
| **Whole Structure** |
| | `--topology` | `-topo` | Template name: `Spectrum-X`, `AlibabaHPN`, `DCN+` | None |
| | `--gpu` | `-g` | Total number of GPUs | 32 |
| | `--rail-optimized` | `--ro` | Enable rail-optimized structure | `false` |
| | `--dual-tor` | `--dt` | Enable dual ToR (two ASWs per segment) | `false` |
| | `--dual-plane` | `--dp` | Enable dual plane (two PSW planes) | `false` |
| | `--error-rate` | `-er` | Link error rate | `0` |
| **Intra-Host** |
| | `--gpu-per-server` | `-gps` | GPUs per server node | `8` |
| | `--gpu-type` | `-gt` | GPU type: `H100`, `A100`, etc. | `H100` |
| | `--nv-switch-per-server` | `-nsps` | NVSwitches per server | `1` |
| | `--nvlink-bw` | `-nvbw` | NVLink bandwidth | `2880Gbps` |
| | `--nv-latency` | `-nl` | NVSwitch latency | `0.000025ms` |
| | `--latency` | `-l` | NIC latency | `0.0005ms` |
| **Intra-Segment** |
| | `--bandwidth` | `-bw` | NIC to ASW bandwidth | `400Gbps` |
| | `--asw-switch-num` | `-asn` | Number of ASW switches | `8` |
| | `--nics-per-aswitch` | `-npa` | NICs connected per ASW | `64` |
| **Intra-Pod** |
| | `--psw-switch-num` | `-psn` | Number of PSW switches | `64` |
| | `--ap-bandwidth` | `-apbw` | ASW to PSW bandwidth | `400Gbps` |
| | `--asw-per-psw` | `-app` | ASWs connected per PSW | `64` |

Sources: [docs/Tutorial.md:185-205](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:472-493]()

## Script Execution Flow

### "Topology Generation Logic Flow"
```mermaid
flowchart TD
    Start["main()"] --> ParseArgs["argparse.ArgumentParser<br/>Parse command-line arguments"]
    ParseArgs --> AnalyzeTemplate["analysis_template()<br/>Merge args with defaults"]
    
    AnalyzeTemplate --> CheckTemplate{"Template<br/>Specified?"}
    CheckTemplate -->|Spectrum-X| SpectrumDefaults["Set Spectrum-X defaults<br/>gpu=4096, ro=True, dt=False, dp=False"]
    CheckTemplate -->|AlibabaHPN| HPNDefaults["Set AlibabaHPN defaults<br/>gpu=15360, bw=200Gbps, ro=True, dt=True"]
    CheckTemplate -->|DCN+| DCNDefaults["Set DCN+ defaults<br/>gpu=512, ro=False, dt=False"]
    CheckTemplate -->|None| CustomDefaults["Use base defaults<br/>gpu=32, ro=True, dt=False"]
    
    SpectrumDefaults --> MergeParams["Merge user args<br/>with template defaults"]
    HPNDefaults --> MergeParams
    DCNDefaults --> MergeParams
    CustomDefaults --> MergeParams
    
    MergeParams --> SelectArch{"Architecture<br/>Selection"}
    
    SelectArch -->|ro=False, dt=False| NoRailSingle["No_Rail_Opti_SingleToR()"]
    SelectArch -->|ro=False, dt=True| NoRailDual["No_Rail_Opti_DualToR()"]
    SelectArch -->|ro=True, dt=False| RailSingle["Rail_Opti_SingleToR()"]
    SelectArch -->|ro=True, dt=True, dp=False| RailDualSingle["Rail_Opti_DualToR_SinglePlane()"]
    SelectArch -->|ro=True, dt=True, dp=True| RailDualDual["Rail_Opti_DualToR_DualPlane()"]
    
    NoRailSingle --> CalcNodes["Calculate nodes, switches, links"]
    NoRailDual --> CalcNodes
    RailSingle --> CalcNodes
    RailDualSingle --> CalcNodes
    RailDualDual --> CalcNodes
    
    CalcNodes --> Validate["Validate configuration<br/>Check capacity limits"]
    Validate --> WriteHeader["Write header line<br/>nodes gps nvs switches links gpu_type"]
    WriteHeader --> WriteSwitches["Write switch IDs<br/>NVSwitch, ASW, PSW"]
    WriteSwitches --> WriteGPULinks["Write GPU-NVSwitch<br/>GPU-ASW links"]
    WriteGPULinks --> WriteASWPSW["Write ASW-PSW links"]
    WriteASWPSW --> OutputFile["Generate output file<br/>topology_name.txt"]
```

Sources: [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:469-515](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:517-597]()

## Topology Generation Functions

The script implements five core topology generation functions that handle different network architectures:

### "Mapping Topology Logic to Code Functions"
```mermaid
graph TB
    subgraph Functions["Topology Generation Functions"]
        RailSingle["Rail_Opti_SingleToR()<br/>Lines 9-93<br/>Rail-optimized, Single ToR<br/>Used by: Spectrum-X"]
        RailDualSingle["Rail_Opti_DualToR_SinglePlane()<br/>Lines 94-191<br/>Rail-optimized, Dual ToR, Single Plane<br/>Used by: AlibabaHPN (single plane)"]
        RailDualDual["Rail_Opti_DualToR_DualPlane()<br/>Lines 192-292<br/>Rail-optimized, Dual ToR, Dual Plane<br/>Used by: AlibabaHPN (dual plane)"]
        NoRailSingle["No_Rail_Opti_SingleToR()<br/>Lines 293-374<br/>Non-rail-optimized, Single ToR<br/>Used by: DCN+ (single ToR)"]
        NoRailDual["No_Rail_Opti_DualToR()<br/>Lines 375-467<br/>Non-rail-optimized, Dual ToR<br/>Used by: DCN+ (dual ToR)"]
    end
    
    subgraph Characteristics["Key Characteristics"]
        RO["Rail-Optimized:<br/>Each GPU connects to<br/>gpu_per_server ASWs<br/>(dedicated uplink rails)"]
        NoRO["Non-Rail-Optimized:<br/>All GPUs share<br/>one ASW<br/>(traditional fat-tree)"]
        ST["Single ToR:<br/>One ASW tier<br/>per segment"]
        DT["Dual ToR:<br/>Two ASWs per segment<br/>(redundancy)"]
        SP["Single Plane:<br/>One PSW layer<br/>All ASWs connect to all PSWs"]
        DP["Dual Plane:<br/>Two PSW layers<br/>ASWs split between planes"]
    end
    
    RailSingle -.-> RO
    RailSingle -.-> ST
    
    RailDualSingle -.-> RO
    RailDualSingle -.-> DT
    RailDualSingle -.-> SP
    
    RailDualDual -.-> RO
    RailDualDual -.-> DT
    RailDualDual -.-> DP
    
    NoRailSingle -.-> NoRO
    NoRailSingle -.-> ST
    
    NoRailDual -.-> NoRO
    NoRailDual -.-> DT
```

Sources: [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:9-467]()

### Rail-Optimized vs Non-Rail-Optimized

**Rail-Optimized** ([astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:9-292]()):
- Each GPU has dedicated uplink to a specific ASW (lines 76-86 in `Rail_Opti_SingleToR` [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:76-86]()).
- Number of ASWs per segment = `gpu_per_server` (typically 8) [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:11]().
- Provides better load balancing and reduces contention.
- Used in Spectrum-X and AlibabaHPN.

**Non-Rail-Optimized** ([astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:293-467]()):
- All GPUs in a segment share one ASW (line 360 in `No_Rail_Opti_SingleToR` [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:360-360]()).
- Number of ASWs per segment = 1 (or 2 for dual-ToR) [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:295]().
- Traditional fat-tree architecture.
- Used in DCN+.

Sources: [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:9-467]()

## Output File Format

The generated topology files use a custom text format that ns-3-alibabacloud parses to construct the network graph.

### File Structure

```
Line 1: <total_nodes> <gpus_per_server> <nv_switches> <network_switches> <total_links> <gpu_type>
Line 2: <switch_id_1> <switch_id_2> ... <switch_id_N>
Line 3+: <node_a> <node_b> <bandwidth> <latency> <error_rate>
```

### Example Output

```
40 8 4 4 80 H100
32 33 34 35 36 37 38 39
0 32 2880Gbps 0.000025ms 0
1 32 2880Gbps 0.000025ms 0
...
0 36 400Gbps 0.0005ms 0
36 38 400Gbps 0.0005ms 0
```

**Line 1 Explanation:**
- `total_nodes` - Total nodes including GPUs, NVSwitches, and Network switches [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:40-40]().
- `gpus_per_server` - GPUs per server node [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:40-40]().
- `nv_switches` - Number of NVSwitch nodes [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:40-40]().
- `network_switches` - Number of network switches (ASW + PSW) [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:40-40]().
- `total_links` - Total bidirectional links [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:40-40]().
- `gpu_type` - GPU type string [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:40-40]().

**Line 2 Explanation:**
- Lists IDs of all switch nodes (NVSwitches first, then ASWs, then PSWs) [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:49-60]().

**Line 3+ Explanation:**
- Each line defines a bidirectional link [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:73-78]().
- `<node_a> <node_b>` - Connected nodes.
- Bandwidth supports units: `Gbps`, `Mbps`.
- Latency supports units: `ms`, `us`.

Sources: [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:38-92](), [docs/Tutorial.md:176-180]()

## File Naming Convention

The script automatically generates descriptive filenames based on the topology configuration:

### "Topology Filename Generation Rules"
```mermaid
graph LR
    Config["Configuration"] --> NameGen["File Name Generator"]
    
    subgraph Templates["Template-Based Names"]
        SpectrumName["Spectrum-X_<gpus>g_<gps>gps_<bw>_<gpu_type>"]
        HPNSingleName["AlibabaHPN_<gpus>g_<gps>gps_DualToR_SinglePlane_<bw>_<gpu_type>"]
        HPNDualName["AlibabaHPN_<gpus>g_<gps>gps_DualToR_DualPlane_<bw>_<gpu_type>"]
        DCNSingleName["DCN+SingleToR_<gpus>g_<gps>gps_<bw>_<gpu_type>"]
        DCNDualName["DCN+DualToR_<gpus>g_<gps>gps_<bw>_<gpu_type>"]
    end
    
    subgraph Custom["Custom Names"]
        RailSingleCustom["Rail_Opti_SingleToR_<gpus>g_<gps>gps_<bw>_<gpu_type>"]
        RailDualCustom["Rail_Opti_<gpus>g_<gps>gps_DualToR_<plane>_<bw>_<gpu_type>"]
        NoRailCustom["No_Rail_Opti_<gpus>g_<gps>gps_<tor>_<bw>_<gpu_type>"]
    end
    
    NameGen --> Templates
    NameGen --> Custom
```

**Examples:**
- `Spectrum-X_256g_8gps_400Gbps_H100` [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:34-35]().
- `AlibabaHPN_15360g_8gps_DualToR_DualPlane_200Gbps_H100` [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:217-218]().
- `DCN+DualToR_128g_8gps_200Gbps_H100` [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:399-400]().
- `Rail_Opti_SingleToR_32g_8gps_200Gbps_A100` [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:36-37]().

Sources: [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:34-38](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:119-122](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:217-220](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:318-321](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:399-402]()

## Template-Specific Defaults

When using `-topo` parameter, the script applies template-specific defaults that override the base defaults:

### Spectrum-X Defaults
```python
# Lines 531-539
'gpu': 4096
'rail_optimized': True
'dual_ToR': False
'dual_plane': False
```

### AlibabaHPN Defaults
```python
# Lines 541-563
'gpu': 15360
'bandwidth': '200Gbps'
'asw_switch_num': 240 # (single plane) or 120 (dual plane)
'nics_per_aswitch': 128
'psw_switch_num': 120
'asw_per_psw': 240 # (single plane) or 120 (dual plane)
'rail_optimized': True
'dual_ToR': True
'dual_plane': False # (default, True if --dp specified)
```

### DCN+ Defaults
```python
# Lines 564-585
'gpu': 512
'asw_switch_num': 8
'asw_per_psw': 8
'psw_switch_num': 8
'rail_optimized': False
'dual_ToR': False # (default, True if --dt specified)
'dual_plane': False
```

Sources: [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:531-585]()

## Validation and Error Handling

The script performs several validation checks during topology generation:

### ASW Count Validation

```python
# Lines 17-20 (Rail_Opti_SingleToR example)
if segment_num != parameters['asw_switch_num'] / asw_switch_num_per_segment:
    warnings.warn("Error relations between total GPU Nums and total aws_switch_num.\n \
                     The correct asw_switch_num is set to "+str(segment_num * asw_switch_num_per_segment))
    parameters['asw_switch_num'] = segment_num * asw_switch_num_per_segment
```
[astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:17-21]()

### Capacity Validation

```python
# Lines 22-23 (Rail_Opti_SingleToR example)
if segment_num > int(parameters['asw_per_psw'] / asw_switch_num_per_segment):
    raise ValueError("Number of GPU exceeds the capacity of Rail_Optimized_SingleToR(One Pod)")
```
[astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:22-23]()

### Architecture Compatibility

```python
# Lines 499-500 (main function)
if not parameters['rail_optimized']:
    if parameters['dual_plane']:
        raise ValueError("Sorry, None Rail-Optimized Structure doesn't support Dual Plane")
```
[astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:499-501]()

Sources: [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:17-23](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:498-514]()

## Integration with SimAI-Simulation

The generated topology files are consumed by SimAI-Simulation mode via the `-n` parameter:

```bash
AS_SEND_LAT=3 AS_NVLS_ENABLE=1 ./bin/SimAI_simulator \
    -t 16 \
    -w ./example/workload.txt \
    -n ./Spectrum-X_8g_8gps_400Gbps_H100 \
    -c astra-sim-alibabacloud/inputs/config/SimAI.conf
```

The topology file defines:
- Physical network structure (nodes, switches, links).
- Bandwidth and latency parameters for each link.
- GPU types and NVSwitch configuration.

The ns-3-alibabacloud backend parses this file to construct a detailed packet-level network simulation model.

Sources: [docs/Tutorial.md:244-248](), [docs/Tutorial.md:262-263]()

---

# Page: Workload Specification

# Workload Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/workload/Workload.hh](astra-sim-alibabacloud/astra-sim/workload/Workload.hh)
- [docs/images/SimAI_Arc.png](docs/images/SimAI_Arc.png)
- [example/busbw.yaml](example/busbw.yaml)
- [example/microAllReduce.txt](example/microAllReduce.txt)
- [example/workload_analytical.txt](example/workload_analytical.txt)

</details>



This document describes the workload file format used to configure training and inference simulations in SimAI. Workload files define the sequence of computational layers, their compute times, and communication operations that the simulator executes.

For information about running simulations with workloads, see [Quick Start Guide](#2.2). For details on generating workloads using AICB, see [AICB Integration](#10.1). For layer execution internals, see [Workload and Layer Management](#5.2).

## Overview

Workload files are text-based configuration files that specify:
- **Parallelism strategy**: The distributed training approach (data parallel, model parallel, hybrid, etc.)
- **System topology parameters**: GPU counts, parallelism degrees (TP, DP, EP, PP)
- **Layer definitions**: Compute times and communication operations for each layer
- **Training loop structure**: Forward pass, weight gradient, and input gradient phases

The workload is parsed by the `Workload::initialize_workload()` function in [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1134-1497]() and executed according to the specified `ParallelismPolicy` enumeration in [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:34-48]().

Sources: [astra-sim-alibabacloud/astra-sim/workload/Workload.cc](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh]()

## File Format Structure

A workload file consists of three main sections:

```mermaid
graph TB
    WorkloadFile["Workload File"]
    Header["Header Line<br/>Parallelism + Parameters"]
    LayerCount["Layer Count Line<br/>Number of Layers"]
    LayerDefs["Layer Definitions<br/>One Line Per Layer"]
    
    WorkloadFile --> Header
    WorkloadFile --> LayerCount
    WorkloadFile --> LayerDefs
    
    Header --> Policy["ParallelismPolicy"]
    Header --> Params["model_parallel_NPU_group<br/>ep, pp, vpp, ga, all_gpus"]
    Header --> Optional["Optional: checkpoints,<br/>pp_comm size"]
    
    LayerDefs --> LayerLine["layer_id dependency<br/>fwd_compute fwd_comm_type fwd_comm_size<br/>ig_compute ig_comm_type ig_comm_size<br/>wg_compute wg_comm_type wg_comm_size<br/>wg_update_time"]
```

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1152-1277](), [example/workload_analytical.txt:1-2]()

## Header Line Specification

The header line defines the parallelism strategy and system configuration. It is parsed in [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1152-1269]().

### Basic Format

```
<PARALLELISM_POLICY> model_parallel_NPU_group: <TP> ep: <EP> pp: <PP> vpp: <VPP> ga: <GA> all_gpus: <TOTAL_GPUS>
```

### Header Parameters

| Parameter | Variable Name | Description | Code Reference |
|-----------|--------------|-------------|----------------|
| `PARALLELISM_POLICY` | `parallelismPolicy` | Training/inference execution strategy | [Workload.hh:83]() |
| `model_parallel_NPU_group` | `model_parallel_npu_group` | Tensor parallelism degree | [Workload.hh:76]() |
| `ep` | `expert_parallel_npu_group` | Expert parallelism degree (for MoE) | [Workload.hh:77]() |
| `pp` | `pipeline_model_parallelism` | Pipeline parallelism stages | [Workload.hh:78]() |
| `vpp` | `vpp` | Virtual pipeline parallelism degree | [Workload.hh:81]() |
| `ga` | `GA` | Gradient accumulation steps | [Workload.hh:79]() |
| `all_gpus` | `all_gpus` | Total GPU count in system | [Workload.hh:80]() |

### Optional Parameters

| Parameter | Description | Usage |
|-----------|-------------|-------|
| `checkpoints: <N> <layer_ids...>` | Activation checkpointing layers | For `HYBRID_TRANSFORMER_FWD_IN_BCKWD` |
| `checkpoint_initiates: <N> <layer_ids...>` | Layers initiating recomputation | For `HYBRID_TRANSFORMER_FWD_IN_BCKWD` |
| `pp_comm: <SIZE>` | Pipeline communication size (bytes) | Required when `pp > 1` |
| `DLRM_LAST_BOTTOM_LAYER: <N>` | Last bottom MLP layer index | For `HYBRID_DLRM` |

### Example Header

```
HYBRID_TRANSFORMER_FWD_IN_BCKWD model_parallel_NPU_group: 2 ep: 16 pp: 12 vpp: 8 ga: 24 all_gpus: 9216 checkpoints: 0 checkpoint_initiates: 0 pp_comm 50331648
```

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1152-1269](), [example/workload_analytical.txt:1](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:76-83]()

## Parallelism Policies

The `ParallelismPolicy` enum determines how the workload executes. Each policy corresponds to a specific iteration function.

```mermaid
graph LR
    subgraph "ParallelismPolicy Enum"
        DATA["Data"]
        TRANSFORMER["Transformer"]
        TRANS_FWD["TransformerFwdInBckwd"]
        DLRM["DLRM / DLRMEnhanced"]
        MODEL["Model"]
        HYBRID_DM["HybridDataModel"]
        HYBRID_MD["HybridModelData"]
        CUSTOM["HybridCustomized"]
        DIST_INF["DistributedInference"]
        MICRO["MicroBenchmark"]
    end
    
    subgraph "Iteration Functions"
        IterData["iterate_data_parallel()"]
        IterTrans["iterate_hybrid_parallel_Transformer()"]
        IterTransFwd["iterate_hybrid_parallel_Transformer_fwd_in_bckwd()"]
        IterDLRM["iterate_hybrid_parallel_DLRM()"]
        IterModel["iterate_model_parallel()"]
        IterHybDM["iterate_hybrid_parallel_data_model()"]
        IterHybMD["iterate_hybrid_parallel_model_data()"]
        IterCustom["iterate_hybrid_parallel_customized()"]
        IterDistInf["iterate_distributed_inference()"]
        IterMicro["iterate_micro_benchmark()"]
    end
    
    DATA --> IterData
    TRANSFORMER --> IterTrans
    TRANS_FWD --> IterTransFwd
    DLRM --> IterDLRM
    MODEL --> IterModel
    HYBRID_DM --> IterHybDM
    HYBRID_MD --> IterHybMD
    CUSTOM --> IterCustom
    DIST_INF --> IterDistInf
    MICRO --> IterMicro
```

### Policy String Mappings

The `decode_parallelsim()` function maps strings to enum values:

| String | ParallelismPolicy | Iteration Function |
|--------|------------------|-------------------|
| `DATA` | `ParallelismPolicy::Data` | [Workload.cc:242-308]() |
| `HYBRID_TRANSFORMER` | `ParallelismPolicy::Transformer` | [Workload.cc:700-790]() |
| `HYBRID_TRANSFORMER_FWD_IN_BCKWD` | `ParallelismPolicy::TransformerFwdInBckwd` | [Workload.cc:791-929]() |
| `HYBRID_DLRM` | `ParallelismPolicy::DLRM` | [Workload.cc:930-1027]() |
| `HYBRID_DLRM_ENHANCED` | `ParallelismPolicy::DLRMEnhanced` | [Workload.cc:930-1027]() |
| `MODEL` | `ParallelismPolicy::Model` | [Workload.cc:613-699]() |
| `HYBRID_DATA_MODEL` | `ParallelismPolicy::HybridDataModel` | [Workload.cc:399-488]() |
| `HYBRID_MODEL_DATA` | `ParallelismPolicy::HybridModelData` | [Workload.cc:489-578]() |
| `HYBRID_CUSTOMIZED` | `ParallelismPolicy::HybridCustomized` | [Workload.cc:309-398]() |
| `DISTRIBUTED_INFERENCE` | `ParallelismPolicy::DistributedInference` | [Workload.cc:579-612]() |
| `MICRO` | `ParallelismPolicy::MicroBenchmark` | [Workload.cc:231-241]() |

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1046-1071](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:34-48]()

## Layer Count Line

The second line specifies the total number of layers. This value is read into `Workload::SIZE` and used to allocate the `layers` array:

```cpp
// Example from Workload.cc:1274-1280
lines = std::stoi(secondline);
SIZE = lines;
layers = new Layer*[SIZE];
```

**Example:**
```
1789
```

This indicates 1789 layers will follow in the workload file.

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1274-1280](), [example/workload_analytical.txt:2]()

## Layer Specification Format

Each subsequent line defines a single layer with compute times and communication operations. The format has 12 fields:

### Field Structure

```
<layer_id> <dependency> <fwd_compute> <fwd_comm_type> <fwd_comm_size> <ig_compute> <ig_comm_type> <ig_comm_size> <wg_compute> <wg_comm_type> <wg_comm_size> <wg_update_time>
```

### Field Definitions

| Field Position | Variable | Type | Description |
|----------------|----------|------|-------------|
| 1 | `id` | string | Layer identifier (descriptive name) |
| 2 | `depen` | int | Dependency count (unused, typically -1) |
| 3 | `fp_compute_time` | Tick | Forward pass compute time in ticks |
| 4 | `fp_comm_type_s` | string | Forward pass collective type |
| 5 | `fp_comm_size` | uint64_t | Forward pass communication size (bytes) |
| 6 | `ig_compute_time` | Tick | Input gradient compute time in ticks |
| 7 | `ig_comm_type_s` | string | Input gradient collective type |
| 8 | `ig_comm_size` | uint64_t | Input gradient communication size (bytes) |
| 9 | `wg_compute_time` | Tick | Weight gradient compute time in ticks |
| 10 | `wg_comm_type_s` | string | Weight gradient collective type |
| 11 | `wg_comm_size` | uint64_t | Weight gradient communication size (bytes) |
| 12 | `wg_update_time` | Tick | Weight update time in ticks |

### Parsing Implementation

The fields are parsed in [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1281-1308]():

```cpp
std::string id;
inFile >> id;
int depen;
inFile >> depen;

Tick fp_compute_time;
inFile >> fp_compute_time;
std::string fp_comm_type_s;
inFile >> fp_comm_type_s;
uint64_t fp_comm_size;
inFile >> fp_comm_size;
// ... similar for ig and wg
```

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1281-1308](), [example/workload_analytical.txt:3-1789]()

## Communication Types

Communication types specify collective operations. The string format and optional group suffixes determine the `ComType` and `MockNccl::GroupType`.

```mermaid
graph TB
    subgraph "Communication Type Parsing"
        CommStr["Communication String"]
        BaseType["Base Collective Type"]
        Suffix["Optional Group Suffix"]
        
        CommStr --> BaseType
        CommStr --> Suffix
        
        BaseType --> ComType["ComType enum"]
        Suffix --> GroupType["MockNccl::GroupType"]
    end
    
    subgraph "Base Types"
        ALLREDUCE["ALLREDUCE"]
        ALLGATHER["ALLGATHER"]
        REDUCESCATTER["REDUCESCATTER"]
        ALLTOALL["ALLTOALL"]
        ALLREDUCEALLTOALL["ALLREDUCEALLTOALL"]
        NONE["NONE"]
    end
    
    subgraph "Group Suffixes"
        NoSuffix["(no suffix) → DP"]
        EP_Suffix["_EP → EP"]
        DP_EP_Suffix["_DP_EP → DP_EP"]
    end
    
    ComType --> ALLREDUCE
    ComType --> ALLGATHER
    ComType --> REDUCESCATTER
    ComType --> ALLTOALL
    ComType --> ALLREDUCEALLTOALL
    ComType --> NONE
    
    GroupType --> NoSuffix
    GroupType --> EP_Suffix
    GroupType --> DP_EP_Suffix
```

### Communication Type Mappings

| String Format | ComType | GroupType | Example |
|---------------|---------|-----------|---------|
| `ALLREDUCE` | `All_Reduce` | `DP` | Standard data parallel all-reduce |
| `ALLREDUCE_EP` | `All_Reduce` | `EP` | Expert parallel all-reduce |
| `ALLREDUCE_DP_EP` | `All_Reduce` | `DP_EP` | Combined DP+EP all-reduce |
| `ALLGATHER` | `All_Gather` | `DP` | Data parallel all-gather |
| `ALLGATHER_EP` | `All_Gather` | `EP` | Expert parallel all-gather |
| `REDUCESCATTER` | `Reduce_Scatter` | `DP` | Data parallel reduce-scatter |
| `REDUCESCATTER_EP` | `Reduce_Scatter` | `EP` | Expert parallel reduce-scatter |
| `ALLTOALL` | `All_to_All` | `DP` | All-to-all communication |
| `ALLTOALL_EP` | `All_to_All` | `EP` | Expert parallel all-to-all |
| `ALLREDUCEALLTOALL` | `All_Reduce_All_to_All` | `DP` | Fused all-reduce + all-to-all |
| `NONE` | `None` | `NONE` | No communication |

### Parsing Logic

The communication type parsing is implemented in [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1318-1434]() using substring matching:

```cpp
if (wg_comm_type_s.substr(0,9) == "ALLREDUCE") {
  wg_type = ComType::All_Reduce;
  if(wg_comm_type_s == "ALLREDUCE"){
    wg_group_type = MockNccl::GroupType::DP;
  } else if(wg_comm_type_s == "ALLREDUCE_EP"){
    wg_group_type = MockNccl::GroupType::EP;
  } // ... etc
}
```

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1318-1434](), [example/workload_analytical.txt:3-20]()

## Example Workload Layers

### Embedding Layer Example

```
embedding_layer	-1	622731	ALLREDUCE	50331648	1	NONE	0	15091072	NONE	0	100
```

| Field | Value | Meaning |
|-------|-------|---------|
| `layer_id` | `embedding_layer` | Embedding layer |
| `dependency` | `-1` | No dependency |
| `fwd_compute` | `622731` | Forward compute: 622,731 ticks |
| `fwd_comm_type` | `ALLREDUCE` | DP all-reduce for forward |
| `fwd_comm_size` | `50331648` | 48 MB communication |
| `ig_compute` | `1` | Minimal input gradient compute |
| `ig_comm_type` | `NONE` | No input gradient communication |
| `ig_comm_size` | `0` | 0 bytes |
| `wg_compute` | `15091072` | Weight gradient: 15M ticks |
| `wg_comm_type` | `NONE` | No weight gradient comm |
| `wg_comm_size` | `0` | 0 bytes |
| `wg_update_time` | `100` | Weight update: 100 ticks |

### MoE Layer Examples

```
mlp_moelayer	-1	7956367	ALLGATHER	1572864	7956367	ALLGATHER	1572864	1	NONE	0	100
mlp_moelayer	-1	1	ALLTOALL_EP	100663296	1	ALLTOALL_EP	100663296	1	NONE	0	100
```

MoE layers demonstrate:
- Regular tensor parallel all-gather operations.
- Expert routing with `ALLTOALL_EP` (EP group).

**Sources:** [example/workload_analytical.txt:9-14]()

## Integration with Simulation

The workload specification integrates with the simulation engine through several key components:

```mermaid
graph TB
    subgraph "Workload File Processing"
        WF["Workload File<br/>(text format)"]
        InitWL["Workload::initialize_workload()"]
        LayerArray["Layer** layers<br/>Array of Layer objects"]
    end
    
    subgraph "Execution Flow"
        Call["Workload::call()"]
        Policy["ParallelismPolicy<br/>determines iteration"]
        IterFunc["iterate_*_parallel()"]
        LayerExec["Layer execution<br/>compute + comm"]
    end
    
    subgraph "System Integration"
        Sys["Sys (system coordinator)"]
        EventQueue["Event scheduling"]
        Network["Network backend<br/>(Analytical/NS3/Physical)"]
    end
    
    WF --> InitWL
    InitWL --> LayerArray
    
    LayerArray --> Call
    Call --> Policy
    Policy --> IterFunc
    IterFunc --> LayerExec
    
    LayerExec --> Sys
    Sys --> EventQueue
    EventQueue --> Network
```

### Key Integration Points

| Component | Function | File Reference |
|-----------|----------|----------------|
| Workload initialization | `Workload::initialize_workload()` | [Workload.cc:1134-1497]() |
| Execution dispatch | `Workload::call()` | [Workload.cc:87-119]() |
| Policy decoding | `Workload::decode_parallelsim()` | [Workload.cc:1046-1071]() |
| Layer creation | `Layer` constructor | Called from [Workload.cc:1435-1497]() |

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:87-119, 1134-1497](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:50-123]()

## Bus Bandwidth Configuration

When running in analytical mode, workload files are paired with a bus bandwidth configuration file (`busbw.yaml`) that specifies communication bandwidths for different parallelism types.

**Example busbw.yaml:**
```yaml
TP:
  allreduce,: 300
  allgather,: 280
DP:
  allgather,: 380
EP:
  alltoall,: 80
```

For more details, see [Bus Bandwidth Configuration](#9.2).

**Sources:** [example/busbw.yaml]()

## Child Pages
- [Workload File Format](#8.1) — Explain the workload file syntax, parallelism parameters, and layer specifications
- [Layer Configuration](#8.2) — Detail how to specify individual layers with compute times and communication operations
- [Example Workloads](#8.3) — Provide annotated examples of workload files for common models like Transformers and MoE

---

# Page: Workload File Format

# Workload File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h](astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h)
- [astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc](astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc)
- [astra-sim-alibabacloud/astra-sim/workload/Workload.cc](astra-sim-alibabacloud/astra-sim/workload/Workload.cc)
- [astra-sim-alibabacloud/astra-sim/workload/Workload.hh](astra-sim-alibabacloud/astra-sim/workload/Workload.hh)
- [example/busbw.yaml](example/busbw.yaml)
- [example/workload_analytical.txt](example/workload_analytical.txt)

</details>



The workload file format defines the compute and communication patterns for AI training and inference workloads in SimAI. These files specify layer-by-layer execution characteristics including compute times, collective communication operations, and parallelism configurations. Workload files are typically generated by AICB (see [AICB Integration](#10.1)) but can also be manually created for custom simulation scenarios.

For information about how workload files are executed by the simulation engine, see [Workload and Layer Management](#5.2). For details on individual layer specifications, see [Layer Configuration](#8.2).

## File Structure Overview

A workload file consists of three main sections:

1. **Header Line**: Parallelism policy and global parameters.
2. **Layer Count**: Total number of layers.
3. **Layer Definitions**: One line per layer with compute and communication specifications.

The following diagram maps the file structure to the internal C++ representation in `Workload.cc` and `Workload.hh`.

### Workload Data Structure Mapping
```mermaid
graph TD
    subgraph "Workload File (e.g. workload_analytical.txt)"
        WF["Workload File"]
        H["Header Line"]
        LC["Layer Count (SIZE)"]
        L1["Layer 1 Definition"]
        L2["Layer 2 Definition"]
    end

    subgraph "Code Entity Space (Workload.hh / Workload.cc)"
        WClass["class Workload"]
        PPolicy["ParallelismPolicy parallelismPolicy"]
        WSize["int SIZE"]
        LArray["Layer** layers"]
        
        WClass --- PPolicy
        WClass --- WSize
        WClass --- LArray
    end

    H -- "Workload::decode_parallelsim()" --> PPolicy
    LC -- "Read into" --> WSize
    L1 -- "new Layer()" --> LArray
    L2 -- "new Layer()" --> LArray

    style WClass stroke-width:2px
    style LArray stroke-width:2px
```
Sources: [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1152-1270](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:50-83](), [example/workload_analytical.txt:1-3]()

## Header Line Format

The first line of the workload file specifies the parallelism strategy and global configuration parameters.

### Parallelism Policy

The header line begins with a parallelism policy string that determines how layers are executed during training or inference. The policy is parsed by `Workload::decode_parallelsim()`.

| Policy String | ParallelismPolicy Enum | Description |
|---------------|------------------------|-------------|
| `DATA` | `ParallelismPolicy::Data` | Pure data parallelism |
| `HYBRID_TRANSFORMER` | `ParallelismPolicy::Transformer` | Hybrid parallelism for Transformers |
| `HYBRID_TRANSFORMER_FWD_IN_BCKWD` | `ParallelismPolicy::TransformerFwdInBckwd` | Transformer with forward recomputation |
| `HYBRID_DLRM` | `ParallelismPolicy::DLRM` | DLRM model parallelism |
| `HYBRID_DLRM_ENHANCED` | `ParallelismPolicy::DLRMEnhanced` | Enhanced DLRM parallelism |
| `MODEL` | `ParallelismPolicy::Model` | Pure model parallelism |
| `HYBRID_DATA_MODEL` | `ParallelismPolicy::HybridDataModel` | Data-first hybrid parallelism |
| `HYBRID_MODEL_DATA` | `ParallelismPolicy::HybridModelData` | Model-first hybrid parallelism |
| `HYBRID_CUSTOMIZED` | `ParallelismPolicy::HybridCustomized` | Custom hybrid strategy |
| `MICRO` | `ParallelismPolicy::MicroBenchmark` | Microbenchmark mode |
| `DISTRIBUTED_INFERENCE` | `ParallelismPolicy::DistributedInference` | Inference-only mode |

Sources: [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1046-1071](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:34-48]()

### Global Parameters

Following the parallelism policy, the header line contains key-value pairs specifying parallelism dimensions and configuration. These are parsed in the `Workload` constructor.

| Parameter | Format | Description | Field in `Workload` |
|-----------|--------|-------------|-------------------|
| `model_parallel_NPU_group:` | `model_parallel_NPU_group: <int>` | Tensor parallelism (TP) size | `model_parallel_npu_group` |
| `ep:` | `ep: <int>` | Expert parallelism (EP) size | `expert_parallel_npu_group` |
| `pp:` | `pp: <int>` | Pipeline parallelism (PP) size | `pipeline_model_parallelism` |
| `vpp:` | `vpp: <int>` | Virtual pipeline parallelism stages | `vpp` |
| `ga:` | `ga: <int>` | Gradient accumulation steps | `GA` |
| `all_gpus:` | `all_gpus: <int>` | Total GPU count in simulation | `all_gpus` |
| `pp_comm` or `pp_comm:` | `pp_comm: <int>` | Pipeline communication size (bytes) | `pp_commsize` |

**Example Header Line:**
```
HYBRID_TRANSFORMER_FWD_IN_BCKWD model_parallel_NPU_group: 2 ep: 16 pp: 12 vpp: 8 ga: 24 all_gpus: 9216 checkpoints: 0 checkpoint_initiates: 0 pp_comm 50331648
```

Sources: [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1173-1190](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:76-82](), [example/workload_analytical.txt:1]()

## Layer Specification Format

Each subsequent line defines one layer with 12 tab-separated fields. These fields are mapped to the `Layer` class attributes during parsing.

### Field Descriptions

| Position | Field Name | Type | Description |
|----------|-----------|------|-------------|
| 1 | `layer_id` | string | Layer identifier (e.g., "attention_column") |
| 2 | `dependency` | int | Layer dependency (-1 for sequential) |
| 3 | `fp_compute_time` | Tick | Forward pass compute time |
| 4 | `fp_comm_type` | string | Forward pass communication type |
| 5 | `fp_comm_size` | uint64_t | Forward pass communication size (bytes) |
| 6 | `ig_compute_time` | Tick | Input gradient compute time |
| 7 | `ig_comm_type` | string | Input gradient communication type |
| 8 | `ig_comm_size` | uint64_t | Input gradient communication size (bytes) |
| 9 | `wg_compute_time` | Tick | Weight gradient compute time |
| 10 | `wg_comm_type` | string | Weight gradient communication type |
| 11 | `wg_comm_size` | uint64_t | Weight gradient communication size (bytes) |
| 12 | `wg_update_time` | Tick | Weight update time |

Sources: [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1281-1308](), [example/workload_analytical.txt:3-15]()

## Communication Type and Group Suffixes

Communication strings in the workload file (e.g., `ALLREDUCE_DP_EP`) are decomposed into a `ComType` (operation) and a `GroupType` (parallelism dimension).

### Logic Flow: String to Communication Model
```mermaid
graph LR
    subgraph "Workload Parser (Workload.cc)"
        String["'ALLREDUCE_DP_EP'"]
        Split["Split String by '_'"]
        MatchOp["Match Prefix to ComType"]
        MatchGrp["Match Suffix to GroupType"]
    end

    subgraph "Communication Entities"
        CType["AstraSim::ComType::All_Reduce"]
        GType["MockNccl::GroupType::DP_EP"]
        MNG["MockNcclGroup::getFlowModels()"]
    end

    String --> Split
    Split --> MatchOp --> CType
    Split --> MatchGrp --> GType
    CType --> MNG
    GType --> MNG
```

### Mapping Table

| String Prefix | ComType Enum | Group Suffix | MockNccl::GroupType |
|--------------|--------------|--------------|---------------------|
| `ALLREDUCE` | `All_Reduce` | (none) | `GroupType::DP` |
| `ALLGATHER` | `All_Gather` | `_EP` | `GroupType::EP` |
| `REDUCESCATTER` | `Reduce_Scatter` | `_DP_EP` | `GroupType::DP_EP` |
| `ALLTOALL` | `All_to_All` | `_TP` | `GroupType::TP` |
| `NONE` | `None` | - | `GroupType::NONE` |

Sources: [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1318-1455](), [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:42-49](), [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:138]()

## Workload Initialization Flow

The `Workload::initialize_workload()` function is responsible for opening the file and populating the `layers` array.

```mermaid
graph TD
    A["Workload Constructor"] --> B["initialize_workload(name)"]
    B --> C["Open File (inFile)"]
    C --> D["Read Header (Parallelism + Params)"]
    D --> E["Read SIZE (Total Layers)"]
    E --> F["Allocate layers = new Layer*[SIZE]"]
    F --> G["Loop i = 0 to SIZE-1"]
    G --> H["Read 12 fields per line"]
    H --> I["new Layer(fields...)"]
    I --> J["Store in layers[i]"]
    J --> G
    G --> K["Finish Parsing"]
```

Sources: [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1134-1455](), [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:57]()

## Validation and Error Handling

The parser performs validation during initialization to ensure simulation stability:

1.  **File Access**: Checks if the workload file exists and is readable [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1139-1142]().
2.  **Parallelism Policy**: Validates that the policy string matches a known `ParallelismPolicy` enum value [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1145-1148]().
3.  **Parameter Consistency**: Issues a warning if parallelism parameters (TP, EP, PP, etc.) are zero or inconsistent with the policy [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1242-1269]().

## Integration with Bus Bandwidth

When using `SimAI-Analytical` mode, the communication operations defined in the workload file interact with the `busbw.yaml` configuration. The `ComType` and `GroupType` parsed from the workload file are used to look up the available bandwidth in the configuration file.

**Example `busbw.yaml` mapping:**
- Workload: `ALLREDUCE` (Default DP) -> `DP: allreduce,: 300`
- Workload: `ALLGATHER_EP` -> `EP: allgather,: 45`

Sources: [example/busbw.yaml:1-18](), [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:1318-1350]()

---

# Page: Layer Configuration

# Layer Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/workload/Layer.cc](astra-sim-alibabacloud/astra-sim/workload/Layer.cc)
- [astra-sim-alibabacloud/astra-sim/workload/Layer.hh](astra-sim-alibabacloud/astra-sim/workload/Layer.hh)
- [astra-sim-alibabacloud/astra-sim/workload/Workload.hh](astra-sim-alibabacloud/astra-sim/workload/Workload.hh)
- [example/busbw.yaml](example/busbw.yaml)
- [example/workload_analytical.txt](example/workload_analytical.txt)

</details>



## Purpose and Scope

This page documents how to configure individual layers within SimAI workloads. A layer represents a single computational unit in a neural network model, containing specifications for compute operations and communication collectives during training or inference. 

For information about workload file structure and global parallelism settings, see **8.1 Workload File Format**. For examples of complete workload configurations, see **8.3 Example Workloads**.

---

## Layer Overview

Each layer in SimAI models three distinct execution phases that occur during a training iteration:

```mermaid
graph LR
    FWD["Forward Pass<br/>(Compute + Comm)"]
    IG["Input Gradient<br/>(Compute + Comm)"]
    WG["Weight Gradient<br/>(Compute + Comm)"]
    
    FWD --> IG
    IG --> WG
    
    FWD -.-> |"fwd_pass_compute_time<br/>fwd_pass_comm_type<br/>fwd_pass_comm_size"| FWD
    IG -.-> |"input_grad_compute_time<br/>input_grad_comm_type<br/>input_grad_comm_size"| IG
    WG -.-> |"weight_grad_compute_time<br/>weight_grad_comm_type<br/>weight_grad_comm_size"| WG
```

**Layer Execution Flow During Training**

Sources: [astra-sim-alibabacloud/astra-sim/workload/Layer.hh:35-54](), [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:25-90]()

---

## Layer Class Structure

The `Layer` class defined in `Layer.hh` contains all configuration parameters and inherits from `Callable` and `StreamStat` to handle event-driven simulation and statistics collection.

```mermaid
classDiagram
    class Layer {
        +string id
        +int layer_num
        +Sys* generator
        +Workload* workload
        
        +Tick fwd_pass_compute_time
        +ComType fwd_pass_comm_type
        +GroupType fwd_pass_group_type
        +uint64_t fwd_pass_comm_size
        +vector~bool~ fwd_pass_comm_involved_dimensions
        
        +Tick input_grad_compute_time
        +ComType input_grad_comm_type
        +GroupType input_grad_group_type
        +uint64_t input_grad_comm_size
        +vector~bool~ input_grad_comm_involved_dimensions
        
        +Tick weight_grad_compute_time
        +ComType weight_grad_comm_type
        +GroupType weight_grad_group_type
        +uint64_t weight_grad_comm_size
        +vector~bool~ weight_grad_comm_involved_dimensions
        
        +CollectiveBarrier fwd_barrier
        +CollectiveBarrier wg_barrier
        +CollectiveBarrier ig_barrier
        
        +get_fwd_pass_compute() Tick
        +get_input_grad_compute() Tick
        +get_weight_grad_compute() Tick
        +call(EventType, CallData*)
    }
    
    class Workload {
        +Layer** layers
        +int SIZE
        +fire()
        +iterate_*()
    }
    
    Workload "1" --> "*" Layer : contains
```

**Layer Class Relationship**

Sources: [astra-sim-alibabacloud/astra-sim/workload/Layer.hh:28-88](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:50-123]()

---

## Layer Configuration Parameters

### Core Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `id` | `std::string` | Unique identifier for the layer (e.g., "attention_column", "mlp_moelayer") |
| `layer_num` | `int` | Sequential index of the layer within the workload |
| `specific_parallellism` | `ParallelismPolicy` | Layer-specific parallelism override (optional) |

### Forward Pass Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `fwd_pass_compute_time` | `Tick` | Compute duration in ticks for forward propagation |
| `fwd_pass_comm_type` | `ComType` | Collective type: `ALLREDUCE`, `ALLGATHER`, `REDUCESCATTER`, `ALLTOALL`, `ALLTOALL_EP`, `NONE` |
| `fwd_pass_group_type` | `MockNccl::GroupType` | Group participating in collective: `TP`, `DP`, `EP`, `DP_EP` |
| `fwd_pass_comm_size` | `uint64_t` | Data size in bytes for the collective operation |
| `fwd_pass_comm_involved_dimensions` | `std::vector<bool>` | Parallelism dimensions involved in communication |
| `fwd_update_time` | `Tick` | Delay after communication completion before next operation |

### Input Gradient Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `input_grad_compute_time` | `Tick` | Compute duration for input gradient calculation |
| `input_grad_comm_type` | `ComType` | Collective type for input gradient synchronization |
| `input_grad_group_type` | `MockNccl::GroupType` | Group type for input gradient collective |
| `input_grad_comm_size` | `uint64_t` | Data size for input gradient collective |
| `input_grad_comm_involved_dimensions` | `std::vector<bool>` | Dimensions involved in input gradient communication |
| `input_grad_update_time` | `Tick` | Delay after input gradient communication |

### Weight Gradient Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `weight_grad_compute_time` | `Tick` | Compute duration for weight gradient calculation |
| `weight_grad_comm_type` | `ComType` | Collective type for weight gradient synchronization |
| `weight_grad_group_type` | `MockNccl::GroupType` | Group type for weight gradient collective |
| `weight_grad_comm_size` | `uint64_t` | Data size for weight gradient collective |
| `weight_grad_comm_involved_dimensions` | `std::vector<bool>` | Dimensions involved in weight gradient communication |
| `weight_grad_update_time` | `Tick` | Delay after weight gradient communication |

Sources: [astra-sim-alibabacloud/astra-sim/workload/Layer.hh:30-88](), [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:25-90]()

---

## Workload File Format for Layers

Layers are specified in workload text files with a tab-separated format. Each layer occupies one line after the header lines.

### File Structure

```
<HEADER_LINE_1: Parallelism metadata (e.g., TP, EP, PP sizes)>
<HEADER_LINE_2: Number of layers>
<LAYER_1>
<LAYER_2>
...
<LAYER_N>
```

### Layer Line Format

The parser expects fields in a specific order corresponding to the compute and communication attributes of the three phases.

```
layer_name \t checkpoint_flag \t fwd_compute \t fwd_comm_type \t fwd_comm_size \t ig_compute \t ig_comm_type \t ig_comm_size \t wg_compute \t wg_comm_type \t wg_comm_size \t parallelism_policy
```

### Field Specifications

| Position | Field | Type | Description |
|----------|-------|------|-------------|
| 1 | `layer_name` | string | Layer identifier |
| 2 | `checkpoint_flag` | int | `-1` for normal layer, positive for checkpoint layer |
| 3 | `fwd_compute` | int | Forward pass compute time in nanoseconds |
| 4 | `fwd_comm_type` | string | Forward communication: `ALLREDUCE`, `ALLGATHER`, `REDUCESCATTER`, `ALLTOALL`, `ALLTOALL_EP`, `NONE` |
| 5 | `fwd_comm_size` | int | Forward communication data size in bytes |
| 6 | `ig_compute` | int | Input gradient compute time in nanoseconds |
| 7 | `ig_comm_type` | string | Input gradient communication type |
| 8 | `ig_comm_size` | int | Input gradient communication size in bytes |
| 9 | `wg_compute` | int | Weight gradient compute time in nanoseconds |
| 10 | `wg_comm_type` | string | Weight gradient communication type |
| 11 | `wg_comm_size` | int | Weight gradient communication size in bytes |
| 12 | `parallelism_policy` | int | Layer-specific policy: `100` for default, other values for override |

Sources: [example/workload_analytical.txt:1-10](), [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:25-90]()

---

## Communication Type Mapping

### ComType Enumeration

```mermaid
graph TD
    ComType["ComType Enum"]
    
    ComType --> ALLREDUCE["ALLREDUCE<br/>Sum reduction across all ranks"]
    ComType --> ALLGATHER["ALLGATHER<br/>Gather data from all ranks"]
    ComType --> REDUCESCATTER["REDUCESCATTER<br/>Reduce then scatter result"]
    ComType --> ALLTOALL["ALLTOALL<br/>All-to-all exchange"]
    ComType --> ALLTOALL_EP["ALLTOALL_EP<br/>Expert parallelism all-to-all"]
    ComType --> NONE["NONE<br/>No communication"]
    
    ALLREDUCE --> DP_Sync["Typically used for<br/>Data Parallel sync"]
    ALLGATHER --> TP_Fwd["Typically used for<br/>Tensor Parallel forward"]
    REDUCESCATTER --> TP_Bwd["Typically used for<br/>Tensor Parallel backward"]
    ALLTOALL_EP --> MoE["Used for<br/>MoE expert routing"]
```

**Communication Type Usage Patterns**

### Group Type Enumeration

Communication operations target specific parallelism groups defined in `MockNcclGroup.h`:

| GroupType | Description | Typical Use Case |
|-----------|-------------|------------------|
| `TP` | Tensor Parallel group | Intra-layer model parallelism |
| `DP` | Data Parallel group | Gradient synchronization |
| `EP` | Expert Parallel group | MoE expert distribution |
| `DP_EP` | Data-Expert combined group | MoE gradient aggregation |

Sources: [astra-sim-alibabacloud/astra-sim/workload/Layer.hh:36-54](), [example/workload_analytical.txt:3-18](), [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h:1-20]()

---

## Layer Lifecycle and Event Handling

### Layer State Machine

The layer transitions through phases triggered by the `Workload` and handled via the `Sys` event system.

```mermaid
stateDiagram-v2
    [*] --> FwdCompute : Layer initialized
    
    FwdCompute --> FwdComm : Compute complete
    FwdComm --> FwdComm_Finished : Collective issued
    FwdComm_Finished --> FwdComm_Finished_Delay : EventType::Fwd_Comm_Finished
    FwdComm_Finished_Delay --> IGCompute : EventType::Fwd_Comm_Finished_After_Delay
    
    IGCompute --> IGComm : Compute complete
    IGComm --> IGComm_Finished : Collective issued
    IGComm_Finished --> IGComm_Finished_Delay : EventType::Input_Grad_Comm_Finished
    IGComm_Finished_Delay --> WGCompute : EventType::Input_Grad_Comm_Finished_After_Delay
    
    WGCompute --> WGComm : Compute complete
    WGComm --> WGComm_Finished : Collective issued
    WGComm_Finished --> WGComm_Finished_Delay : EventType::Wight_Grad_Comm_Finished
    WGComm_Finished_Delay --> [*] : EventType::Wight_Grad_Comm_Finished_After_Delay
```

**Layer Execution State Transitions**

### Event Handling Implementation

The `Layer::call()` method processes completion events and manages delays for weight updates.

```mermaid
graph TD
    Call["Layer::call(EventType, CallData*)"]
    
    Call --> CheckEvent{"event type?"}
    
    CheckEvent --> |"Wight_Grad_Comm_Finished"| RecordWG["Record last_wg_finished<br/>Schedule delayed event"]
    CheckEvent --> |"Input_Grad_Comm_Finished"| RecordIG["Record last_ig_finished<br/>Schedule delayed event"]
    CheckEvent --> |"Fwd_Comm_Finished"| RecordFwd["Record last_fwd_finished<br/>Schedule delayed event"]
    
    CheckEvent --> |"*_After_Delay"| ProcessDelay["Process delayed completion"]
    
    ProcessDelay --> UpdateStats["Update total_*_comm<br/>Update total_waiting_for_*_comm"]
    UpdateStats --> CheckBlocking{"Blocking?"}
    
    CheckBlocking --> |"Yes (size==1)"| BlockingPath["Add to total_waiting<br/>Call workload->call()<br/>Increase finished streams"]
    CheckBlocking --> |"No"| NonBlockingPath["Delete dataset<br/>Increase finished streams"]
    
    RecordWG --> RegisterEvent["generator->register_event()<br/>with update_time delay"]
    RecordIG --> RegisterEvent
    RecordFwd --> RegisterEvent
```

**Layer Event Processing Flow**

Sources: [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:92-162]()

---

## Compute Time and Bandwidth Specification

### Time Units

All compute times in SimAI are specified in **nanoseconds** in workload files. Internally, they are stored as `Tick` values.

### Bus Bandwidth Integration

Layers interact with the bus bandwidth configuration to determine communication performance in analytical mode.

```mermaid
graph LR
    Layer["Layer Configuration"]
    BusBW["busbw.yaml"]
    
    Layer --> CommType["Communication Type<br/>Group Type<br/>Data Size"]
    BusBW --> BWSpec["Bandwidth per<br/>Collective & Group"]
    
    CommType --> Lookup["compute_time()"]
    BWSpec --> Lookup
    
    Lookup --> CommTime["Communication Time<br/>= size / bandwidth"]
```

**Bus Bandwidth Lookup Flow**

The `compute_time()` function calculates communication time based on the `busbw.yaml` specifications. For example, TP `allreduce` might have 300 GB/s while EP `alltoall` might have 80 GB/s.

Sources: [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:583-614](), [example/busbw.yaml:1-18](), [astra-sim-alibabacloud/astra-sim/workload/Layer.hh:168-169]()

---

## Checkpointing Support

Layers can be marked as checkpoints using the checkpoint flag in workload files. When a layer has a checkpoint flag >= 0, it indicates activation checkpointing is used, requiring recomputation during the backward pass.

```mermaid
sequenceDiagram
    participant WL as Workload
    participant L as Layer
    participant Sys as System
    
    Note over WL,Sys: Forward Pass
    WL->>L: Execute forward compute
    L->>Sys: Issue forward collective
    Note over L: Mark as checkpoint (is_checkpoint=true)
    
    Note over WL,Sys: Backward Pass
    WL->>L: Check is_checkpoint flag
    alt Checkpoint enabled
        WL->>L: Re-execute forward compute
        L->>Sys: Re-issue forward collective
        Note over L: needs_fwd_in_bckwd_initiation = true
    end
    WL->>L: Execute input gradient
    WL->>L: Execute weight gradient
```

**Checkpoint Execution Flow**

Sources: [astra-sim-alibabacloud/astra-sim/workload/Layer.hh:56-57](), [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:86-87]()

---

## Performance Tracking and Reporting

The `Layer` class tracks detailed performance metrics via `Layer::report()`.

| Category | Metrics |
|----------|---------|
| **Compute** | `total_forward_pass_compute`, `total_input_grad_compute`, `total_weight_grad_compute` |
| **Communication** | `total_fwd_comm`, `total_input_grad_comm`, `total_weight_grad_comm` |
| **Waiting** | `total_waiting_for_fwd_comm`, `total_waiting_for_ig_comm`, `total_waiting_for_wg_comm` |
| **Bandwidth** | `algbw` (Algorithm BW), `busbw` (Bus BW) |

The report generates CSV output for both detailed per-layer analysis and end-to-end workload summaries.

Sources: [astra-sim-alibabacloud/astra-sim/workload/Layer.hh:70-83](), [astra-sim-alibabacloud/astra-sim/workload/Layer.cc:337-539]()

---

# Page: Example Workloads

# Example Workloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/workload/Workload.hh](astra-sim-alibabacloud/astra-sim/workload/Workload.hh)
- [docs/Tutorial.md](docs/Tutorial.md)
- [docs/images/Sim-phynet_finished.png](docs/images/Sim-phynet_finished.png)
- [docs/images/SimAI_Arc.png](docs/images/SimAI_Arc.png)
- [example/busbw.yaml](example/busbw.yaml)
- [example/microAllReduce.txt](example/microAllReduce.txt)
- [example/workload_analytical.txt](example/workload_analytical.txt)

</details>



This page provides annotated examples of workload files for SimAI simulations. These examples demonstrate common model architectures and parallelism configurations that can serve as templates for creating custom workloads.

For detailed information about workload file syntax and structure, see [Workload File Format](#8.1). For comprehensive documentation on layer configuration parameters, see [Layer Configuration](#8.2).

---

## Overview of Example Files

SimAI provides several example workload files in the `example/` directory to help users get started with common model architectures:

| File | Description | Model Type | Parallelism |
|------|-------------|------------|-------------|
| `workload_analytical.txt` | Large-scale Hybrid Transformer with MoE | Training (Forward + Backward) | TP=2, EP=16, PP=12, VPP=8, GA=24 |
| `microAllReduce.txt` | Micro-benchmark for AllReduce operations | Synthetic | TP=8, PP=1, GA=1 |
| `busbw.yaml` | Bus bandwidth configuration | N/A | Bandwidth specs for TP/DP/EP/PP |

**Sources:** [example/workload_analytical.txt:1-2](), [example/microAllReduce.txt:1-4](), [example/busbw.yaml:1-18]()

---

## Hybrid Transformer MoE Example Structure

The [example/workload_analytical.txt]() file demonstrates a production-scale Mixture-of-Experts (MoE) Transformer model. This workload represents a 1789-layer training iteration across 9216 GPUs.

### Workload Header Structure

```mermaid
graph LR
    Header["HYBRID_TRANSFORMER_FWD_IN_BCKWD<br/>Header Line"] --> ModelParallel["model_parallel_NPU_group: 2<br/>(TP Size)"]
    Header --> EP["ep: 16<br/>(Expert Parallelism)"]
    Header --> PP["pp: 12<br/>(Pipeline Parallelism)"]
    Header --> VPP["vpp: 8<br/>(Virtual Pipeline Parallel)"]
    Header --> GA["ga: 24<br/>(Gradient Accumulation)"]
    Header --> AllGPUs["all_gpus: 9216<br/>(Total GPU Count)"]
    Header --> PPComm["pp_comm: 50331648<br/>(PP Communication Size)"]
    
    ModelParallel --> Policy["ParallelismPolicy::<br/>TransformerFwdInBckwd"]
    EP --> Policy
    PP --> Policy
    
    style Header fill:#f9f9f9
    style Policy fill:#e8e8e8
```

**Header Format:**
```
HYBRID_TRANSFORMER_FWD_IN_BCKWD model_parallel_NPU_group: 2 ep: 16 pp: 12 vpp: 8 ga: 24 all_gpus: 9216 checkpoints: 0 checkpoint_initiates: 0 pp_comm 50331648
```

This header is parsed by the `Workload` class to determine the parallelism configuration. The policy `HYBRID_TRANSFORMER_FWD_IN_BCKWD` corresponds to `ParallelismPolicy::TransformerFwdInBckwd` defined in `Workload.hh`.

**Sources:** [example/workload_analytical.txt:1](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:34-48](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:76-82]()

---

## Layer Types and Communication Patterns

The example workload uses several layer types, each with distinct communication patterns:

```mermaid
graph TB
    subgraph GradientLayers["Gradient Synchronization Layers"]
        GradGather["grad_gather<br/>ALLGATHER<br/>2.8GB<br/>TP dimension"]
        GradParam["grad_param_comm<br/>REDUCESCATTER<br/>5.6GB<br/>TP dimension"]
        GradCompute["grad_param_compute<br/>Computation Only<br/>29.7M cycles"]
        EmbedGrad["embedding_grads<br/>ALLREDUCE<br/>50MB<br/>DP dimension"]
    end
    
    subgraph MoEGradLayers["MoE Gradient Normalization"]
        MoENorm1["moe_grad_norm1<br/>ALLGATHER_DP_EP<br/>19.3GB<br/>DP+EP dimensions"]
        MoENorm2["moe_grad_norm2<br/>REDUCESCATTER_DP_EP<br/>38.6GB<br/>DP+EP dimensions"]
    end
    
    subgraph TransformerLayers["Transformer Block Layers"]
        EmbedLayer["embedding_layer<br/>ALLREDUCE<br/>TP dimension<br/>622K cycles compute"]
        AttCol["attention_column<br/>ALLGATHER + REDUCESCATTER<br/>TP dimension"]
        AttRow["attention_row<br/>REDUCESCATTER + ALLGATHER<br/>TP dimension"]
    end
    
    subgraph MoELayers["MoE Layer Operations"]
        MoEGather["mlp_moelayer<br/>ALLGATHER×2<br/>Expert routing"]
        MoEAlltoAll1["mlp_moelayer<br/>ALLTOALL<br/>25MB<br/>Token distribution"]
        MoEAlltoAllEP["mlp_moelayer<br/>ALLTOALL_EP<br/>100MB<br/>Expert distribution"]
        MoEComm["mlp_moelayer<br/>ALLGATHER + REDUCESCATTER<br/>201MB each"]
    end
    
    style GradientLayers fill:#f0f0f0
    style MoEGradLayers fill:#f0f0f0
    style TransformerLayers fill:#f5f5f5
    style MoELayers fill:#fafafa
```

**Sources:** [example/workload_analytical.txt:3-18]()

---

## Detailed Layer Specifications

### Gradient Synchronization Layers

These layers appear at the beginning of each training pass to synchronize gradients across the cluster:

| Layer Name | Compute (cycles) | Forward Comm | Forward Size (bytes) | Backward Comm | Backward Size (bytes) |
|------------|------------------|--------------|----------------------|---------------|-----------------------|
| `grad_gather` | -1 | NONE | 0 | ALLGATHER | 2,807,758,848 |
| `grad_param_comm` | -1 | NONE | 0 | REDUCESCATTER | 5,615,517,696 |
| `grad_param_compute` | -1 | NONE | 0 | (compute only) | 29,700,224 cycles |
| `embedding_grads` | -1 | NONE | 0 | ALLREDUCE | 50,331,648 |
| `moe_grad_norm1` | -1 | NONE | 0 | ALLGATHER_DP_EP | 19,327,352,832 |
| `moe_grad_norm2` | -1 | NONE | 0 | REDUCESCATTER_DP_EP | 38,654,705,664 |

**Key Observations:**
- Compute field is `-1` indicating communication-only layers or special handling.
- All communication occurs in backward pass (gradient synchronization).
- `ALLGATHER_DP_EP` and `REDUCESCATTER_DP_EP` are special collectives that operate across both DP and EP dimensions simultaneously.

**Sources:** [example/workload_analytical.txt:3-8]()

### Micro-Benchmark Example

The [example/microAllReduce.txt]() provides a simplified example for testing specific collective performance:

```
HYBRID_TRANSFORMER_FWD_IN_BCKWD model_parallel_NPU_group: 8 ep: 1 pp: 1 vpp: 8 ga: 1 all_gpus: 8 checkpoints: 0 checkpoint_initiates: 0
2
embedding_layer     -1 556000  ALLREDUCE   16777216      1       NONE 0        1      NONE   0      1 
embedding_layer     -1 556000  ALLREDUCE   67108864      1       NONE 0        1      NONE   0      1 
```

This workload focuses purely on `ALLREDUCE` operations with a TP size of 8, allowing for isolated performance measurement of the TP communication group.

**Sources:** [example/microAllReduce.txt:1-4]()

### Attention Layer Pattern

Attention layers use a column-then-row pattern for tensor parallelism:

```
attention_column  -1  1750840  ALLGATHER  50331648  875420  REDUCESCATTER  0  875420  NONE  0  100
attention_row     -1  1750840  REDUCESCATTER  50331648  875420  ALLGATHER  50331648  875420  NONE  0  100
```

**Pattern Explanation:**

```mermaid
graph LR
    subgraph AttentionColumn["attention_column Layer"]
        AC_FwdComp["Forward Compute<br/>1,750,840 cycles"]
        AC_FwdComm["Forward Comm<br/>ALLGATHER 50MB<br/>(TP dimension)"]
        AC_BwdComp["Backward Compute<br/>875,420 cycles"]
        AC_BwdComm["Backward Comm<br/>REDUCESCATTER<br/>(TP dimension)"]
        
        AC_FwdComp --> AC_FwdComm
        AC_FwdComm --> AC_BwdComp
        AC_BwdComp --> AC_BwdComm
    end
    
    subgraph AttentionRow["attention_row Layer"]
        AR_FwdComp["Forward Compute<br/>1,750,840 cycles"]
        AR_FwdComm["Forward Comm<br/>REDUCESCATTER 50MB<br/>(TP dimension)"]
        AR_BwdComp["Backward Compute<br/>875,420 cycles"]
        AR_BwdComm["Backward Comm<br/>ALLGATHER 50MB<br/>(TP dimension)"]
        
        AR_FwdComp --> AR_FwdComm
        AR_FwdComm --> AR_BwdComp
        AR_BwdComp --> AR_BwdComm
    end
    
    AC_BwdComm --> AR_FwdComp
```

The column layer performs `ALLGATHER` in forward (gathering weights across TP) and `REDUCESCATTER` in backward (scattering gradients). The row layer does the inverse.

**Sources:** [example/workload_analytical.txt:10-11]()

---

## MoE Layer Communication Sequence

MoE (Mixture-of-Experts) layers have complex communication patterns involving both local expert routing and global expert distribution:

```mermaid
graph TD
    Start["mlp_moelayer Start"] --> LocalGather1["ALLGATHER 1.5MB<br/>Local expert gathering<br/>7,956,367 cycles"]
    LocalGather1 --> LocalGather2["ALLGATHER 1.5MB<br/>Backward gathering<br/>7,956,367 cycles"]
    
    LocalGather2 --> TokenDist1["ALLTOALL 25MB<br/>Token distribution<br/>within node"]
    TokenDist1 --> ExpertDist1["ALLTOALL_EP 100MB<br/>Expert distribution<br/>across EP dimension"]
    
    ExpertDist1 --> ExpertComm1["ALLGATHER 201MB<br/>Expert computation"]
    ExpertComm1 --> ExpertComm2["REDUCESCATTER 201MB<br/>Expert gradients"]
    
    ExpertComm2 --> ExpertDist2["ALLTOALL_EP 100MB<br/>Expert redistribution"]
    ExpertDist2 --> TokenDist2["ALLTOALL 25MB<br/>Token redistribution"]
    
    TokenDist2 --> End["Layer Complete"]
    
    style Start fill:#f9f9f9
    style End fill:#f9f9f9
```

**MoE Layer Sequence (from workload):**
1. Two `ALLGATHER` operations (1.5MB each) for local expert routing.
2. `ALLTOALL` (25MB) for token distribution within node.
3. `ALLTOALL_EP` (100MB) for cross-expert-group distribution.
4. `ALLGATHER` (201MB) and `REDUCESCATTER` (201MB) for expert computation.
5. Reverse `ALLTOALL_EP` and `ALLTOALL` for backward pass.

**Sources:** [example/workload_analytical.txt:12-18]()

---

## Layer Field Mapping to Code

The workload file format maps directly to the `Layer` class construction and the `Workload` parsing logic:

```mermaid
graph TB
    subgraph WorkloadLine["Workload File Line Structure"]
        Name["Layer Name"]
        FComp["Forward Compute"]
        FComm["Forward Comm Type"]
        FSize["Forward Comm Size"]
        BComp1["Backward Compute 1"]
        BComm1["Backward Comm Type 1"]
        BSize1["Backward Comm Size 1"]
        BComp2["Backward Compute 2"]
        BComm2["Backward Comm Type 2"]
        BSize2["Backward Comm Size 2"]
        Reps["Repetitions"]
    end
    
    subgraph CodeEntities["Code Entity Mapping"]
        LayerClass["class Layer<br/>(astra-sim/workload/Layer.hh)"]
        WorkloadClass["class Workload<br/>(astra-sim/workload/Workload.hh)"]
        ComTypeEnum["enum class ComType<br/>(AstraSimDataAPI.hh)"]
    end
    
    Name --> WorkloadClass
    FComp --> LayerClass
    FComm --> ComTypeEnum
    FSize --> LayerClass
    Reps --> WorkloadClass
    
    style WorkloadLine fill:#f0f0f0
    style CodeEntities fill:#e8e8e8
```

**Sources:** [example/workload_analytical.txt:3-18](), [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:50-60]()

---

## Bus Bandwidth Configuration

The companion [example/busbw.yaml]() file specifies bandwidth values for analytical mode simulation:

```yaml
TP:
  allreduce,: 300      # GB/s
  allgather,: 280      # GB/s
  reducescatter,: 280  # GB/s
  alltoall,: 230       # GB/s
DP:
  allgather,: 380      # GB/s (NVLS optimized)
  reducescatter,: 380  # GB/s (NVLS optimized)
EP:
  allgather,: 45       # GB/s (inter-node)
  reducescatter,: 45   # GB/s (inter-node)
  alltoall,: 80        # GB/s (inter-node)
PP:
  busbw: 47.5          # GB/s (pipeline communication)
```

**Bandwidth Characteristics:**
- **TP operations** typically use high-speed intra-node interconnects (e.g., NVLink).
- **DP operations** often leverage hardware-optimized collectives like NVLS.
- **EP operations** usually involve inter-node RDMA traffic, resulting in lower busbw.
- **PP operations** are modeled with a specific `busbw` parameter for point-to-point pipeline transfers.

**Sources:** [example/busbw.yaml:1-18](), [docs/Tutorial.md:73-92]()

---

## Summary Table: Example Layer Types

| Layer Type | Primary Purpose | Key Communication | Typical Size Range |
|------------|-----------------|-------------------|-------------------|
| `grad_gather` | Gradient collection | ALLGATHER | 1-10 GB |
| `grad_param_comm` | Gradient reduction | REDUCESCATTER | 1-10 GB |
| `embedding_grads` | Embedding sync | ALLREDUCE | 10-100 MB |
| `embedding_layer` | Token embedding | ALLREDUCE (PP) | 10-100 MB |
| `attention_column` | Attention computation | ALLGATHER → REDUCESCATTER | 10-100 MB |
| `attention_row` | Attention output | REDUCESCATTER → ALLGATHER | 10-100 MB |
| `mlp_moelayer` | MoE expert layer | ALLTOALL + ALLTOALL_EP | 1-200 MB |
| `final_column` | Output projection | ALLGATHER → REDUCESCATTER | 10-100 MB |

**Sources:** [example/workload_analytical.txt:3-1789]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh](astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh)

</details>



This document covers the configuration system for SimAI, including command-line parameters, workload files, bandwidth configurations, and network topology settings. The configuration system enables users to customize simulation behavior across all operational modes, including training and the recently added multi-request inference mode.

For details on execution parameters, see [Command-Line Parameters](#9.1). For details on bandwidth specification, see [Bus Bandwidth Configuration](#9.2). For details on file-based settings, see [Configuration Files](#9.3).

## Configuration Architecture

The SimAI configuration system consists of multiple interconnected components that handle different aspects of system setup and parameter management. The central hub is the `UserParam` singleton.

### Configuration Data Flow
Title: Configuration System Architecture
```mermaid
graph TB
    subgraph "Configuration Components"
        UserParam["UserParam [AstraParamParse.hh]<br/>Singleton Parameter Store"]
        AstraParamParse["AstraParamParse.hh<br/>Command-line Parser"]
        NetWorkParam["NetWorkParam [AstraParamParse.hh]<br/>Network Configuration"]
        WorkloadFile["workload_analytical.txt<br/>Layer Definitions"]
        BusBWFile["busbw.yaml<br/>Bandwidth Configuration"]
    end
    
    subgraph "Command Line Arguments"
        WorkloadArg["-w/--workload<br/>Workload File Path"]
        GPUArg["-g/--gpus<br/>GPU Count"]
        ResultArg["-r/--result<br/>Output Path"]
        NVLinkArg["-nv/--nvlink<br/>NVLink Bandwidth"]
        NICArg["-nic/--nic_busbw<br/>NIC Bandwidth"]
        OverlapArgs["Overlap Ratios<br/>-dp_o, -tp_o, -ep_o, -pp_o"]
    end
    
    subgraph "Execution Context"
        ParsedParams["Parsed Parameters<br/>Stored in UserParam"]
        SimulationMode["ModeType<br/>ANALYTICAL/MOCKNCCL/ASTRA_SIM"]
        NetworkSetup["Network Setup<br/>Topology Generation"]
    end
    
    WorkloadArg --> AstraParamParse
    GPUArg --> AstraParamParse
    ResultArg --> AstraParamParse
    NVLinkArg --> AstraParamParse
    NICArg --> AstraParamParse
    OverlapArgs --> AstraParamParse
    
    AstraParamParse --> UserParam
    UserParam --> NetWorkParam
    WorkloadFile --> ParsedParams
    BusBWFile --> ParsedParams
    
    ParsedParams --> SimulationMode
    ParsedParams --> NetworkSetup
```
**Sources:** [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:66-98](), [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:45-64]()

## Command-Line Configuration

The `UserParam` class implements a singleton pattern for managing command-line arguments and system-wide configuration parameters [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:66-98]().

### Core Parameters
| Parameter | Short | Description | Default |
|-----------|--------|-------------|---------|
| `--workload` | `-w` | Path to workload configuration file [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:120-121]() | None |
| `--gpus` | `-g` | Number of GPUs for simulation [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:122-123]() | 1 |
| `--result` | `-r` | Output file path for results [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:124-125]() | Auto-generated |
| `--gpus-per-server` | `-g_p_s` | GPUs per server node [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:128-129]() | Required |
| `--nvlink` | `-nv` | NVLink bandwidth (GB/s) [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:130-131]() | -1.0 |
| `--nic_busbw` | `-nic` | NIC bandwidth (GB/s) [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:132-133]() | -1.0 |
| `--gpu_type` | `-g_type` | GPU type (A100, H100, H800, etc.) [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:138-147]() | NONE |

### Overlap Configuration
The system supports configuring overlap ratios for different parallelism dimensions [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:150-157]():
- **Data Parallelism (`-dp_o`)**: Default 0.
- **Tensor Parallelism (`-tp_o`)**: Default 0.
- **Expert Parallelism (`-ep_o`)**: Default 0.
- **Pipeline Parallelism (`-pp_o`)**: Default 1.

**Sources:** [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:100-172](), [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:45-64]()

## Workload and Operational Modes

SimAI supports multiple operational modes defined by the `ModeType` enum [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:36]().

### Operational Modes
- `ANALYTICAL`: Fast simulation using bus bandwidth abstractions.
- `MOCKNCCL`: High-fidelity collective communication modeling (Default) [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:76]().
- `ASTRA_SIM`: Standard Astra-Sim execution.

### Workload Processing
Workload files define the layer-by-layer execution of models. The system uses regex to extract parameters like `tp`, `pp`, and `ep` from workload filenames to automatically configure the simulation environment [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:185-211]().

Title: Parameter Parsing Logic
```mermaid
graph LR
    subgraph "AstraParamParse::parse"
        Input["argc, argv"]
        Loop["Argument Loop"]
        Switch["Parameter Match"]
    end
    
    subgraph "UserParam Singleton"
        W["workload: string"]
        G["gpus: vector<int>"]
        M["mode: ModeType"]
        NW["net_work_param: NetWorkParam"]
    end
    
    subgraph "Network Defaults"
        GP["gpu_type: GPUType"]
        NT["nic_type: char*"]
        OR["Overlap Ratios"]
    end
    
    Input --> Loop
    Loop --> Switch
    Switch --> W
    Switch --> G
    Switch --> M
    Switch --> NW
    NW --> GP
    NW --> NT
    NW --> OR
```
**Sources:** [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:36-172]()

## External Configuration Files

Beyond CLI parameters, SimAI relies on specific file formats for complex configurations.

### Bus Bandwidth Configuration (`busbw.yaml`)
Used primarily in `ANALYTICAL` mode, this file specifies the effective bandwidth for different collective operations (AllReduce, AllGather, etc.) across various parallelism dimensions (TP, DP, EP, PP). For details, see [Bus Bandwidth Configuration](#9.2).

### Multi-Request Inference Configuration
With the release of SimAI 1.5 and 1.6, new configuration mechanisms are introduced for inference:
- **GPU Memory Modeling**: Modeling KV cache and parameter counts [README.md:14-17]().
- **Request Scheduling**: Integration with `vidur-alibabacloud` for complex scheduling scenarios [README.md:23]().
- **Memory Planning**: Independent budgets for Prefill and Decode phases [README.md:17]().

**Sources:** [README.md:14-25](), [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:33]()

---

# Page: Command-Line Parameters

# Command-Line Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh](astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh)
- [docs/Tutorial.md](docs/Tutorial.md)
- [docs/images/Sim-phynet_finished.png](docs/images/Sim-phynet_finished.png)

</details>



## Purpose and Scope

This page documents all command-line parameters and environment variables used across the three SimAI operation modes: Analytical, Simulation (NS-3), and Physical. Each mode has distinct parameter requirements and optional configurations that control simulation behavior, network modeling, and output generation.

For information about configuration files (e.g., `busbw.yaml`, `SimAI.conf`), see [Configuration Files](). For details on specific operation modes, see [Simulation Modes]().

## Parameter Categories Overview

SimAI provides three distinct executables, each with its own parameter set. The parsing logic is centralized in the `UserParam` class within the `astra-sim-alibabacloud` component.

Title: SimAI Parameter Parsing Architecture
```mermaid
graph TB
    subgraph Executables["SimAI Executables"]
        Analytical["SimAI_analytical<br/>(Analytical Mode)"]
        Simulator["SimAI_simulator<br/>(Simulation Mode)"]
        Physical["SimAI_phynet<br/>(Physical Mode)"]
    end
    
    subgraph ParserCode["Parameter Parsing Code"]
        UserParam["UserParam::parse()<br/>AstraParamParse.hh"]
    end
    
    subgraph ParamTypes["Parameter Types"]
        Required["Required Parameters<br/>-w workload<br/>-g gpus"]
        Optional["Optional Parameters<br/>-r result<br/>-v visual"]
        NetworkParams["Network Parameters<br/>-nv nvlink<br/>-nic nic_busbw<br/>-g_p_s gpus-per-server"]
        OverlapParams["Overlap Ratios<br/>-dp_o -tp_o<br/>-ep_o -pp_o"]
        EnvVars["Environment Variables<br/>AS_SEND_LAT<br/>AS_NVLS_ENABLE"]
    end
    
    Analytical --> UserParam
    Simulator --> UserParam
    Physical --> UserParam
    
    UserParam --> Required
    UserParam --> Optional
    UserParam --> NetworkParams
    UserParam --> OverlapParams
    
    Simulator -.-> EnvVars
```
Sources: [README.md:159-179](), [docs/Tutorial.md:96-131](), [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:100-254]()

## SimAI-Analytical Parameters

The `SimAI_analytical` executable requires a workload file and GPU configuration, with optional parameters for network modeling and visualization.

### Command Structure

```bash
./bin/SimAI_analytical -w <workload> -g <gpus> -g_p_s <gpus-per-server> [options]
```

### Required Parameters

| Parameter | Long Form | Type | Description |
|:---------:|:----------|:-----|:------------|
| `-w` | `--workload` | string | Path to workload file (e.g., `example/workload_analytical.txt`) |
| `-g` | `--gpus` | int | Total number of GPUs in the simulation |
| `-g_p_s` | `--gpus-per-server` | int | Scale-up size (GPUs per server/node) |
| `-busbw` | `--bus-bandwidth` | string | Path to bus bandwidth YAML file (e.g., `example/busbw.yaml`) |

Sources: [docs/Tutorial.md:105-111](), [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:120-129]()

### Optional Parameters

| Parameter | Long Form | Type | Default | Description |
|:---------:|:----------|:-----|:--------|:------------|
| `-r` | `--result` | string | auto-generated | Output file path/prefix. Default generates name based on model parameters |
| `-r_f` | `--result_folder` | string | None | Output folder for results (appended to `-r` prefix) |
| `-v` | `--visual` | int | 0 | Enable visualization output (0=disabled, 1=enabled) |
| `-l` | `--lang` | string | en | Report language: `en` (English) or `ja` (Japanese) |

Sources: [docs/Tutorial.md:113-118](), [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:124-168]()

### Network Configuration Parameters

These parameters allow automatic bus bandwidth calculation when `-busbw` is not specified:

| Parameter | Long Form | Type | Description |
|:---------:|:----------|:-----|:------------|
| `-nv` | `--nvlink` | float | NVLink bandwidth in GB/s (e.g., 360 for NVSwitch aggregated bandwidth) |
| `-nic` | `--nic_busbw` | float | NIC bus bandwidth in GB/s (e.g., 48.5 for 400Gbps NIC) |
| `-n_p_s` | `--nic_per_server` | int | Number of NICs per server |
| `-nic_t` | `--nic_type` | string | NIC type: `cx7` or `bf3` (used when `-nic` not specified) |
| `-g_type` | `--gpu_type` | string | GPU type: `A100`, `A800`, `H100`, `H800`, `H20` (used when `-nv` not specified) |

Sources: [README.md:167-169](), [docs/Tutorial.md:108-112](), [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:130-147]()

### Communication Overlap Parameters

These parameters specify the overlap ratio for different parallelism communication groups. They are parsed into the `NetWorkParam` structure within `UserParam`.

| Parameter | Long Form | Type | Range | Default | Description |
|:---------:|:----------|:-----|:------|:--------|:------------|
| `-dp_o` | `--dp_overlap` | float | [0.0-1.0] | 0.0 | Data Parallelism overlap ratio |
| `-tp_o` | `--tp_overlap` | float | [0.0-1.0] | 0.0 | Tensor Parallelism overlap ratio |
| `-ep_o` | `--ep_overlap` | float | [0.0-1.0] | 0.0 | Expert Parallelism overlap ratio |
| `-pp_o` | `--pp_overlap` | float | [0.0-1.0] | 1.0 | Pipeline Parallelism overlap ratio |

**Note:** A value of 0.0 indicates no overlap (sequential execution), while 1.0 indicates full overlap (complete parallelization).

Sources: [docs/Tutorial.md:119-130](), [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:57-60](), [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:150-157]()

## SimAI-Simulation Parameters

The `SimAI_simulator` executable integrates with NS-3 for detailed network simulation and supports multi-threaded execution.

### Command Structure

```bash
[AS_ENV_VARS] ./bin/SimAI_simulator -t <threads> -w <workload> -n <network-topo> -c <config>
```

### Required Parameters

| Parameter | Long Form | Type | Description |
|:---------:|:----------|:-----|:------------|
| `-t` | `--thread` | int | Number of threads for multi-threaded acceleration (recommended: 8-16) |
| `-w` | `--workload` | string | Path to workload file |
| `-n` | `--network-topo` | string | Path to network topology directory (generated by `gen_Topo_Template.py`) |
| `-c` | `--config` | string | Path to SimAI configuration file (e.g., `SimAI.conf`) |

Sources: [docs/Tutorial.md:258-262](), [README.md:178]()

### Environment Variables

SimAI-Simulation behavior is controlled through several environment variables:

| Variable | Type | Values | Default | Description |
|:---------|:-----|:-------|:--------|:------------|
| `AS_LOG_LEVEL` | string | `DEBUG`, `INFO`, `WARNING`, `ERROR`, `UNKNOWN` | `INFO` | Logging verbosity level |
| `AS_SEND_LAT` | int | microseconds | 6 | Packet sending latency in microseconds |
| `AS_PXN_ENABLE` | int | 0/1 | 0 | Enable PXN (Packet-based eXecution Network) |
| `AS_NVLS_ENABLE` | int | 0/1 | 0 | Enable NVLS (NVLink Switch) collective algorithm |
| `AS_NVLSTREE_ENABLE` | int | 0/1 | 0 | Enable NVLS Tree algorithm variant |

Sources: [docs/Tutorial.md:250-256](), [README.md:178]()

## SimAI-Physical Parameters

The `SimAI_phynet` executable generates physical RDMA traffic on CPU clusters using MPI for process coordination.

### MPI Command Structure

```bash
mpirun -np <processes> -host <hostlist> [MPI_OPTIONS] ./bin/SimAI_phynet <hostfile> [OPTIONS]
```

### SimAI-Physical Specific Parameters

| Parameter | Long Form | Type | Default | Description |
|:----------|:----------|:-----|:--------|:------------|
| `hostfile` | N/A | string | required | Path to file containing list of host IPs (one per line) |
| `-w` | `--workload` | string | `./microAllReduce.txt` | Path to workload file |
| `-i` | `--gid_index` | int | 0 | GID (Global ID) index for RDMA device |
| `-g` | `--gpus` | int | 8 | Number of GPUs (must match number of IPs in hostfile) |

Sources: [docs/Tutorial.md:383-387](), [docs/Tutorial.md:399-404]()

## Parameter Parsing Implementation

The `UserParam` class implements a Singleton pattern to provide global access to simulation parameters.

Title: Parameter Flow to Code Entities
```mermaid
graph TB
    subgraph UserInput["User Input"]
        CLI["Command Line<br/>argc, argv[]"]
    end
    
    subgraph ParsingLayer["Parameter Parsing Layer"]
        Parse["UserParam::parse()<br/>AstraParamParse.hh:100-254"]
        Instance["UserParam::getInstance()<br/>Singleton Pattern"]
    end
    
    subgraph StorageStructs["Storage Structures"]
        UserParamStruct["UserParam class<br/>thread, gpus, workload<br/>res, lang, mode"]
        NetWorkParam["NetWorkParam struct<br/>node_num, gpus_per_server<br/>nvlink_bw, bw_per_nic<br/>overlap_ratios"]
    end
    
    subgraph Validation["Validation & Defaults"]
        AutoResult["Auto-generate result name<br/>from workload parameters<br/>lines 180-243"]
        CalcNodes["Calculate node_num<br/>nvswitch_num, switch_num<br/>lines 174-178"]
    end
    
    subgraph Usage["Usage Sites"]
        AnalyticalMain["SimAI_analytical main()"]
        SimulatorMain["SimAI_simulator main()"]
        PhysicalMain["SimAI_phynet main()"]
    end
    
    CLI --> Parse
    Parse --> Instance
    Instance --> UserParamStruct
    UserParamStruct --> NetWorkParam
    
    Parse --> AutoResult
    Parse --> CalcNodes
    
    AutoResult --> UserParamStruct
    CalcNodes --> NetWorkParam
    
    UserParamStruct --> AnalyticalMain
    UserParamStruct --> SimulatorMain
    UserParamStruct --> PhysicalMain
```
Sources: [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:66-256]()

### Automatic Result Naming

When `-r` is not specified, the system auto-generates a result name based on workload parameters extracted from the workload file name.

Title: Result Name Generation Logic
```mermaid
graph LR
    Workload["Workload Filename"] --> Parse["Extract Parameters<br/>world_size, tp, pp, ep<br/>gbs, mbs, seq"]
    Parse --> Calculate["Calculate Derived<br/>dp = world_size/(tp*pp)<br/>ga = gbs/(dp*mbs)"]
    Calculate --> Format["Format Result Name<br/>model-tpX-ppX-dpX-gaX-epX-NVLX-BW-DPX"]
    Format --> ResultPath["Final Result Path"]
```
The naming convention follows this pattern:
`<model>-tp<N>-pp<N>-dp<N>-ga<N>-ep<N>-NVL<N>-<BW>G-DP<ratio>-`

Sources: [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:180-243]()

### GPU Type Mapping

The `-g_type` parameter maps string values to the `GPUType` enum used for internal bandwidth lookups.

| Input String | Enum Value | Internal Representation |
|:-------------|:-----------|:------------------------|
| `A100`, `a100` | `GPUType::A100` | [AstraParamParse.hh:141]() |
| `A800`, `a800` | `GPUType::A800` | [AstraParamParse.hh:142]() |
| `H100`, `h100` | `GPUType::H100` | [AstraParamParse.hh:143]() |
| `H800`, `h800` | `GPUType::H800` | [AstraParamParse.hh:144]() |
| `H20`, `h20` | `GPUType::H20` | [AstraParamParse.hh:145]() |

Sources: [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:138-147]()

## Parameter Storage Structure

The `UserParam` singleton stores parsed parameters in the following structure, which is utilized by the simulation engine during initialization.

```cpp
// From AstraParamParse.hh:45-64
struct NetWorkParam{
  uint32_t node_num;
  uint32_t switch_num;
  uint32_t link_num;
  uint32_t trace_num;
  uint32_t nvswitch_num;
  uint32_t gpus_per_server;
  uint32_t nics_per_server;
  float nvlink_bw = -1.0;
  float bw_per_nic = -1.0;
  char* nic_type = "cx7";
  bool visual = 0;
  float dp_overlap_ratio = 0;
  float tp_overlap_ratio = 0;
  float ep_overlap_ratio = 0;
  float pp_overlap_ratio = 1;
  GPUType gpu_type;
  std::vector<int>NVswitchs;
  std::vector<std::vector<int>>all_gpus;
};
```
Sources: [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:45-64](), [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:66-98]()

---

# Page: Bus Bandwidth Configuration

# Bus Bandwidth Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/system/calbusbw.cc](astra-sim-alibabacloud/astra-sim/system/calbusbw.cc)
- [astra-sim-alibabacloud/astra-sim/system/calbusbw.h](astra-sim-alibabacloud/astra-sim/system/calbusbw.h)
- [astra-sim-alibabacloud/astra-sim/workload/Workload.hh](astra-sim-alibabacloud/astra-sim/workload/Workload.hh)
- [astra-sim-alibabacloud/inputs/ratio/ata_ratio.csv](astra-sim-alibabacloud/inputs/ratio/ata_ratio.csv)
- [astra-sim-alibabacloud/inputs/ratio/nic_ratio.csv](astra-sim-alibabacloud/inputs/ratio/nic_ratio.csv)
- [astra-sim-alibabacloud/inputs/ratio/nvlink_ratio.csv](astra-sim-alibabacloud/inputs/ratio/nvlink_ratio.csv)
- [example/busbw.yaml](example/busbw.yaml)
- [example/workload_analytical.txt](example/workload_analytical.txt)

</details>



## Purpose and Scope

This document describes the bus bandwidth configuration file (`busbw.yaml`) used by SimAI-Analytical mode to abstract network communication details. The bus bandwidth abstraction enables rapid performance estimation by specifying aggregate bandwidth values for collective operations across different parallelism dimensions, eliminating the need for detailed network topology modeling.

For information about other configuration mechanisms, see [Command-Line Parameters](#9.1) and [Configuration Files](#9.3). For details on how to run SimAI-Analytical mode, see [SimAI-Analytical Mode](#3.1).

**Sources:** [example/busbw.yaml:1-18](), [astra-sim-alibabacloud/astra-sim/system/calbusbw.h:1-46]()

## Overview

SimAI-Analytical mode simplifies network modeling by using a bus bandwidth abstraction. Instead of simulating packet-level network behavior, it estimates collective communication time using aggregate bandwidth values. This approach trades network fidelity for simulation speed, making it ideal for parameter sweeps and rapid design space exploration.

### Natural Language to Code Entity Space: Bandwidth Resolution
The following diagram illustrates how high-level bandwidth requirements are resolved into code-level calculations within the `calbusbw` module.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserConfig["User busbw.yaml Config"]
        HardwareSpec["Hardware Specs (H100, CX7, etc.)"]
    end

    subgraph "Code Entity Space"
        CalculationParameters["struct CalculationParameters"]
        cal_busbw["function cal_busbw()"]
        getNvlinkBw["function getNvlinkBw()"]
        getNicBw["function getNicBw()"]
        BusBwResult["struct BusBwResult"]
    end

    UserConfig -->|"defines"| CalculationParameters
    HardwareSpec -->|"defines"| CalculationParameters
    CalculationParameters --> cal_busbw
    cal_busbw --> getNvlinkBw
    cal_busbw --> getNicBw
    getNvlinkBw -->|"returns float"| BusBwResult
    getNicBw -->|"returns float"| BusBwResult
```

**Sources:** [astra-sim-alibabacloud/astra-sim/system/calbusbw.h:25-46](), [astra-sim-alibabacloud/astra-sim/system/calbusbw.cc:15-47]()

## File Format Structure

The `busbw.yaml` file uses YAML format with a hierarchical structure organizing bandwidth values by parallelism type and collective operation.

### Basic Structure

```yaml
<configuration_name>
<ParallelismType1>:
  <collective_operation1>,: <bandwidth_value_in_GB/s>
  <collective_operation2>,: <bandwidth_value_in_GB/s>
  ...
<ParallelismType2>:
  <collective_operation1>,: <bandwidth_value_in_GB/s>
  ...
```

```mermaid
graph LR
    Root["Configuration Name<br/>(e.g., 'test')"]
    
    Root --> TP["TP Section"]
    Root --> DP["DP Section"]
    Root --> EP["EP Section"]
    Root --> PP["PP Section"]
    
    TP --> TP_AR["allreduce,: value"]
    TP --> TP_AG["allgather,: value"]
    TP --> TP_RS["reducescatter,: value"]
    TP --> TP_A2A["alltoall,: value"]
    
    DP --> DP_AR["allreduce,: null"]
    DP --> DP_AG["allgather,: value"]
    DP --> DP_RS["reducescatter,: value"]
    DP --> DP_A2A["alltoall,: null"]
    
    EP --> EP_Ops["collective ops..."]
    
    PP --> PP_BW["busbw: value"]
```

**Key Format Requirements:**
- Configuration name appears on the first line (e.g., `test`) [example/busbw.yaml:1]()
- Parallelism types are top-level keys: `TP`, `DP`, `EP`, `PP` [example/busbw.yaml:2-17]()
- Collective operations are indented under parallelism types [example/busbw.yaml:3-6]()
- **Important:** Collective operation names must include a trailing comma (`,`) [example/busbw.yaml:3]()
- Bandwidth values are in **GB/s** (gigabytes per second)
- Use `null` for operations that are not used in a given parallelism type [example/busbw.yaml:8]()
- PP section uses a simple `busbw` field instead of per-operation values [example/busbw.yaml:18]()

**Sources:** [example/busbw.yaml:1-18]()

## Parallelism Types

SimAI supports several parallelism dimensions, which are decoded by the `Workload` class.

| Parallelism Type | Abbreviation | Description | Typical Collective Operations |
|------------------|--------------|-------------|-------------------------------|
| Tensor Parallel | `TP` | Splits model layers across GPUs | AllReduce, AllGather, ReduceScatter, AlltoAll |
| Data Parallel | `DP` | Replicates model across GPUs, splits data | AllGather, ReduceScatter |
| Expert Parallel | `EP` | Distributes MoE experts across GPUs | AllGather, ReduceScatter, AlltoAll |
| Pipeline Parallel | `PP` | Splits model layers sequentially | Point-to-point (P2P) |

In the code, these correspond to specific fields in the `Workload` class:
- `model_parallel_npu_group` (TP Size) [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:76]()
- `expert_parallel_npu_group` (EP Size) [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:77]()
- `pipeline_model_parallelism` (PP Size) [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:78]()

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:76-83](), [example/workload_analytical.txt:1]()

## Collective Operations

Each parallelism type supports specific collective operations. The bandwidth configuration specifies the effective bus bandwidth for each operation.

### Supported Collective Operations

| Operation | Syntax in YAML | Description | Common Usage |
|-----------|----------------|-------------|--------------|
| AllReduce | `allreduce,` | Reduce and broadcast result to all ranks | TP weight gradients |
| AllGather | `allgather,` | Gather data from all ranks to all ranks | DP/EP gathering activations |
| ReduceScatter | `reducescatter,` | Reduce and scatter result across ranks | DP/EP gradient aggregation |
| AlltoAll | `alltoall,` | All-to-all exchange | EP expert routing, TP sequence parallel |

**Note:** The trailing comma in operation names is required by the parser. [example/busbw.yaml:3]()

```mermaid
graph TB
    subgraph "TP Collective Operations"
        TP_OPS["TP typically uses:<br/>• AllReduce (weight gradients)<br/>• AllGather (forward activations)<br/>• ReduceScatter (gradients)<br/>• AlltoAll (sequence parallel)"]
    end
    
    subgraph "DP Collective Operations"
        DP_OPS["DP typically uses:<br/>• AllGather (gathering weights/grads)<br/>• ReduceScatter (gradient aggregation)<br/>• AllReduce: usually null"]
    end
    
    subgraph "EP Collective Operations"
        EP_OPS["EP typically uses:<br/>• AllGather (expert weights)<br/>• ReduceScatter (expert gradients)<br/>• AlltoAll (routing tokens)"]
    end
    
    subgraph "PP Communication"
        PP_OPS["PP uses P2P:<br/>• busbw (point-to-point bandwidth)"]
    end
```

**Sources:** [example/busbw.yaml:2-18](), [example/workload_analytical.txt:3-18]()

## Configuration Example

Here is the complete example from [example/busbw.yaml]():

```yaml
test
TP:
  allreduce,: 300      # AllReduce bandwidth: 300 GB/s in TP
  allgather,: 280      # AllGather bandwidth: 280 GB/s in TP
  reducescatter,: 280  # ReduceScatter bandwidth: 280 GB/s in TP
  alltoall,: 230       # AlltoAll bandwidth: 230 GB/s in TP
DP:
  allreduce,: null     # DP does not use AllReduce
  allgather,: 380      # AllGather bandwidth: 380 GB/s in DP
  reducescatter,: 380  # ReduceScatter bandwidth: 380 GB/s in DP
  alltoall,: null      # DP does not use AlltoAll
EP:
  allreduce,: null     # EP does not use AllReduce
  allgather,: 45       # AllGather bandwidth: 45 GB/s in DP_EP
  reducescatter,: 45   # ReduceScatter bandwidth: 45 GB/s in DP_EP
  alltoall,: 80        # AlltoAll bandwidth: 80 GB/s in EP
PP:
  busbw: 47.5          # Pipeline parallel P2P bandwidth: 47.5 GB/s
```

### Bandwidth Value Interpretation

The bandwidth values represent the **effective bus bandwidth** achieved for collective operations within each parallelism group. For users not providing a manual YAML, SimAI uses internal logic in `calbusbw.cc` to estimate these values based on hardware constants:

- **NVLink Bandwidth**: `SM90_NVLINK_BW` (20.6 GB/s) for H100 [astra-sim-alibabacloud/astra-sim/system/calbusbw.h:5]()
- **NIC Bandwidth**: `CX7_BW` (48.5 GB/s) [astra-sim-alibabacloud/astra-sim/system/calbusbw.h:12]()
- **NVLS Bandwidth**: `H100_NVLS_BW` (475.0 GB/s) [astra-sim-alibabacloud/astra-sim/system/calbusbw.h:15]()

**Sources:** [example/busbw.yaml:1-18](), [astra-sim-alibabacloud/astra-sim/system/calbusbw.h:4-21]()

## Dynamic Bandwidth Scaling (Ratio Files)

SimAI supports scaling bus bandwidth based on data size and node count using CSV ratio files. This allows the simulator to account for protocol overhead and network efficiency at different scales.

### Ratio File Types
1. **NIC Ratio**: Efficiency for inter-node communication [astra-sim-alibabacloud/inputs/ratio/nic_ratio.csv:1]()
2. **NVLink Ratio**: Efficiency for intra-node communication [astra-sim-alibabacloud/inputs/ratio/nvlink_ratio.csv:1]()
3. **ATA Ratio**: Efficiency for All-to-All operations [astra-sim-alibabacloud/inputs/ratio/ata_ratio.csv:1]()

The function `cal_ratio` in `calbusbw.cc` performs a lookup in these files based on `data_size` and `nranks` [astra-sim-alibabacloud/astra-sim/system/calbusbw.h:47]().

```mermaid
graph LR
    subgraph "Lookup Logic"
        Input["Data Size & Rank Count"]
        CSV["readCSV()"]
        GetValue["getValue()"]
    end

    subgraph "Files"
        NIC_CSV["nic_ratio.csv"]
        NV_CSV["nvlink_ratio.csv"]
        ATA_CSV["ata_ratio.csv"]
    end

    Input --> GetValue
    NIC_CSV --> CSV
    NV_CSV --> CSV
    ATA_CSV --> CSV
    CSV --> GetValue
    GetValue -->|"Result Ratio (0.0 - 1.0)"| FinalBW["Effective Bandwidth"]
```

**Sources:** [astra-sim-alibabacloud/astra-sim/system/calbusbw.h:47-49](), [astra-sim-alibabacloud/inputs/ratio/nic_ratio.csv:1-12]()

## Relationship to Workload File

The bus bandwidth configuration works in conjunction with the workload file, which specifies the parallelism policy and message sizes.

### Parallelism Decoding
The `Workload::decode_parallelsim` function maps strings from the workload file to `ParallelismPolicy` enums [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:94](). Supported policies include:
- `TransformerFwdInBckwd` [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:38]()
- `HybridCustomized` [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:44]()
- `DistributedInference` [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:45]()

**Example workload line:**
```
embedding_layer  -1  622731  ALLREDUCE  50331648  1  NONE  0  15091072  NONE  0  100
```
[example/workload_analytical.txt:9]()

For this line, the simulator identifies the `ALLREDUCE` operation with a message size of 50,331,648 bytes. It then retrieves the bandwidth from `busbw.yaml` (e.g., 300 GB/s for TP) and applies any relevant ratio from `nvlink_ratio.csv` to calculate the final communication time.

**Sources:** [astra-sim-alibabacloud/astra-sim/workload/Workload.hh:34-48](), [example/workload_analytical.txt:1-10](), [astra-sim-alibabacloud/astra-sim/system/calbusbw.cc:106-185]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh](astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh)
- [docs/Tutorial.md](docs/Tutorial.md)
- [docs/images/Sim-phynet_finished.png](docs/images/Sim-phynet_finished.png)

</details>



This page documents the configuration mechanisms used by SimAI, primarily focusing on `SimAI.conf`, environment variables, and the `busbw.yaml` format that control simulation behavior across different modes.

## Overview

SimAI utilizes a multi-tiered configuration architecture. Settings are aggregated from command-line arguments, environment variables, and configuration files.

- **SimAI.conf**: Primary configuration file for **SimAI-Simulation (NS-3)** mode, defining network and system-level parameters.
- **Environment Variables**: Runtime toggles for experimental features (NVLS, PXN) and logging verbosity.
- **busbw.yaml**: Bandwidth abstraction file used exclusively by **SimAI-Analytical** mode.
- **Workload Files**: Specification of the AI model layers and parallelism strategies (documented in [8. Workload Specification]()).

Sources: [docs/Tutorial.md:73-92](), [docs/Tutorial.md:244-256](), [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:100-172]()

---

## Configuration Architecture and Data Flow

The `UserParam` class serves as the central singleton for managing simulation parameters. It handles command-line parsing via the `parse()` function and coordinates with the simulation engine.

### Logic Flow: From Config to Engine

```mermaid
graph TD
    subgraph "Input Sources"
        CLI["CLI Arguments<br/>(AstraParamParse.hh)"]
        ENV["Env Variables<br/>(AS_SEND_LAT, etc.)"]
        CONF["SimAI.conf<br/>(Simulation Mode)"]
        YAML["busbw.yaml<br/>(Analytical Mode)"]
    end

    subgraph "Core Entity Space"
        UP["UserParam Class<br/>(Singleton)"]
        NP["NetWorkParam Struct"]
        SYS["Sys Class<br/>(System.cc)"]
    end

    subgraph "Simulation Engines"
        AN["AnalyticalAstra<br/>(Analytical Mode)"]
        NS3["AstraSimNetwork<br/>(NS-3 Backend)"]
    end

    CLI --> UP
    ENV --> UP
    CONF --> NS3
    YAML --> AN
    
    UP --> NP
    UP --> SYS
    SYS --> AN
    SYS --> NS3
```

**Data Flow**: The `UserParam` class [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:66-77]() captures CLI inputs. These are then accessed by the `Sys` class [astra-sim-alibabacloud/astra-sim/system/Sys.cc:1-10]() to initialize the appropriate backend.

Sources: [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:66-172](), [docs/Tutorial.md:5-27]()

---

## SimAI-Analytical: busbw.yaml

In Analytical mode, SimAI bypasses detailed network simulation by using a bus bandwidth abstraction. This is configured via a YAML file specified by the `-busbw` flag.

### Format and Parameters

The `busbw.yaml` file defines the effective bandwidth (GB/s) for different collective operations within specific parallelism groups (TP, DP, EP).

| Parameter | Description | Typical Values |
|:---|:---|:---|
| `allreduce` | Bandwidth for All-Reduce operations | 300 (NVLink), 45 (NIC) |
| `allgather` | Bandwidth for All-Gather operations | 280-380 |
| `reducescatter` | Bandwidth for Reduce-Scatter operations | 280-380 |
| `alltoall` | Bandwidth for All-to-All (often used in EP) | 80-230 |

### Example Configuration
```yaml
test
TP:
  allreduce,: 300      # AllReduce busbw 300GB/s in TP (NVLink)
  allgather,: 280
DP:
  allgather,: 380      # AllGather busbw 380GB/s in DP (Scale-out)
EP:
  alltoall,: 80        # AlltoAll busbw 80GB/s in EP
```

Sources: [docs/Tutorial.md:73-92](), [docs/Tutorial.md:100-101]()

---

## SimAI-Simulation: SimAI.conf and Env Vars

SimAI-Simulation (NS-3 mode) requires more granular control over the network stack.

### SimAI.conf
This file is typically located at `astra-sim-alibabacloud/inputs/config/SimAI.conf`. It configures:
- **Scheduling Policies**: How events are prioritized in the `SchedulerUnit`.
- **Memory Limits**: NPU memory constraints for simulation.
- **Backend Latencies**: Fixed overheads for the network abstraction layer.

### Environment Variables
Environment variables allow for rapid experimentation without modifying configuration files.

| Variable | Default | Purpose |
|:---|:---|:---|
| `AS_LOG_LEVEL` | `INFO` | Controls output verbosity (`DEBUG`, `INFO`, `ERROR`) |
| `AS_SEND_LAT` | `6` | Packet injection latency in microseconds |
| `AS_NVLS_ENABLE` | `0` | Enables NVLink Sharp (NVLS) for intra-node traffic |
| `AS_PXN_ENABLE` | `0` | Enables PXN (PCIe eXpanded Network) optimizations |
| `AS_NVLSTREE_ENABLE` | `0` | Enables Tree-based NVLS algorithms |

Sources: [docs/Tutorial.md:250-256](), [docs/Tutorial.md:282-287]()

---

## Configuration Priority Hierarchy

The system resolves conflicts between configuration sources using the following precedence (from highest to lowest):

1.  **Command-Line Parameters**: Arguments like `-tp_o` (TP overlap ratio) or `-g` (GPU count) override all other settings [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:100-168]().
2.  **Environment Variables**: Runtime settings like `AS_SEND_LAT`.
3.  **Configuration Files**: `SimAI.conf` or `busbw.yaml`.
4.  **Hardcoded Defaults**: Defined in class constructors (e.g., `NetWorkParam` defaults [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:45-64]()).

### Overlap Ratio Configuration
A key set of parameters often configured via CLI or `NetWorkParam` are the overlap ratios, which simulate the ability of the hardware to perform computation and communication simultaneously:

| Parameter | CLI Flag | Default | Description |
|:---|:---|:---|:---|
| `dp_overlap_ratio` | `-dp_o` | `0` | Data Parallelism overlap [0.0-1.0] |
| `tp_overlap_ratio` | `-tp_o` | `0` | Tensor Parallelism overlap [0.0-1.0] |
| `ep_overlap_ratio` | `-ep_o` | `0` | Expert Parallelism overlap [0.0-1.0] |
| `pp_overlap_ratio` | `-pp_o` | `1` | Pipeline Parallelism overlap [0.0-1.0] |

Sources: [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:57-60](), [docs/Tutorial.md:123-127]()

---

## Implementation Details: AstraParamParse

The `NetWorkParam` struct and `UserParam` class are the primary code entities responsible for holding these configurations.

```mermaid
classDiagram
    class UserParam {
        +int thread
        +vector~int~ gpus
        +string workload
        +ModeType mode
        +NetWorkParam net_work_param
        +getInstance() UserParam*
        +parse(int argc, char* argv[]) int
    }
    class NetWorkParam {
        +uint32_t gpus_per_server
        +float nvlink_bw
        +float bw_per_nic
        +float dp_overlap_ratio
        +float tp_overlap_ratio
        +GPUType gpu_type
    }
    UserParam *-- NetWorkParam
```

The `parse` method in `AstraParamParse.hh` [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:100-172]() implements the logic for translating CLI strings into these internal data structures. For example, it maps GPU type strings ("A100", "H100") to the `GPUType` enum [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:141-146]().

Sources: [astra-sim-alibabacloud/astra-sim/system/AstraParamParse.hh:45-172]()

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the external repositories integrated into SimAI and their specific roles within the simulation framework. These integrations provide core functionality for AI workload generation, collective communication modeling, detailed network simulation, and multi-request inference scheduling.

For details on how these components are orchestrated, see [System Architecture](#1.1).

## Overview

SimAI has evolved from a simulation engine into a full-stack toolkit by integrating specialized components. These components can be combined in various ways to support scenarios ranging from simple analytical modeling to complex multi-request inference serving [README.md:110-113]().

### Integration Architecture

```mermaid
graph TB
    subgraph "SimAI_Ecosystem"
        Core["astra-sim-alibabacloud"]
        AICB["aicb"]
        SimCCL["SimCCL"] 
        NS3["ns-3-alibabacloud"]
        Vidur["vidur-alibabacloud"]
    end
    
    subgraph "Functionality_Mapping"
        WorkloadGen["Workload Generation"]
        CommBreakdown["Collective Decomposition"]
        NetSim["Packet-level Network"]
        InfSched["Inference Scheduling"]
    end
    
    AICB --> WorkloadGen
    SimCCL --> CommBreakdown  
    NS3 --> NetSim
    Vidur --> InfSched
    
    WorkloadGen --> Core
    CommBreakdown --> Core
    NetSim --> Core
    InfSched --> Core
```

**Integration Architecture Overview**
Sources: [README.md:100-108](), [README.md:112-113]()

## AICB (AI Communication Benchmark)

AICB is used for workload generation and communication benchmarking. It supports generating training and inference workloads for modern models like DeepSeek, Qwen3-MoE, and Qwen3-Next [README.md:21-27]().

### Integration Role
AICB provides the front-end workload specification that `astra-sim-alibabacloud` consumes. It defines the compute times and communication requirements (e.g., Prefill/Decode separation for inference) [README.md:21-25]().

For details, see [AICB Integration](#10.1).

## SimCCL (Collective Communication Library)

SimCCL is responsible for breaking down high-level collective operations (like AllReduce or AllGather) into discrete message flows [README.md:29-30]().

### Integration Role
While `astra-sim-alibabacloud` manages the simulation timeline, SimCCL provides the logic for how collectives are implemented (e.g., Ring, Tree, or NVLS algorithms). This is crucial for accurate congestion modeling in network-heavy simulations.

For details, see [SimCCL Integration](#10.2).

## ns-3-alibabacloud (Network Simulation)

This component is a customized version of the ns-3 network simulator, optimized for large-scale AI clusters [README.md:106-110]().

### Integration Role
It serves as the backend for "SimAI-Simulation" mode. It models:
- RDMA protocol stacks and congestion control (DCQCN).
- Specific network topologies like Spectrum-X and AlibabaHPN.
- Packet-level contention and latency [README.md:86-98]().

For details, see [NS-3 Integration](#10.3).

## Vidur-Alibabacloud (Inference Scheduling)

Integrated in SimAI 1.5, this component is adapted from Microsoft's Vidur to handle multi-request scheduling for LLM inference [README.md:19-23]().

### Integration Role
Vidur manages the request queue and scheduling logic (e.g., continuous batching), while `astra-sim-alibabacloud` simulates the execution of those scheduled requests on the hardware [README.md:23-24]().

For details, see [Vidur Integration](#10.4).

## Summary of External Components

| Component | Primary Role | Code Entity / Repository |
| :--- | :--- | :--- |
| **AICB** | Workload & Benchmark Generation | `https://github.com/aliyun/aicb` |
| **SimCCL** | Collective Algorithm Decomposition | `https://github.com/aliyun/SimCCL` |
| **NS-3** | Packet-level Network Simulation | `https://github.com/aliyun/ns-3-alibabacloud` |
| **Vidur** | Multi-request Inference Scheduling | `vidur-alibabacloud` |

Sources: [README.md:100-108](), [README.md:19-23]()

---

# Page: AICB Integration

# AICB Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Tutorial.md](docs/Tutorial.md)
- [docs/images/Sim-phynet_finished.png](docs/images/Sim-phynet_finished.png)

</details>



## Purpose and Scope

This document explains how **AICB** (AI Communication Benchmark) integrates with SimAI to generate workload specifications for simulation and testing. AICB serves as the workload generation frontend for SimAI, translating model architectures and training/inference configurations into machine-readable workload files.

AICB is essential for modeling modern large-scale AI tasks, providing detailed compute and communication patterns for architectures like DeepSeek and Qwen.

**Sources**: [README.md:84-104](), [docs/Tutorial.md:60-69]()

---

## AICB Component Overview

AICB is one of the core components in the SimAI full-stack toolkit [README.md:100-110](). It provides high-precision modeling for both training and inference workloads.

| Mode | Function | Output | Use Case |
|------|----------|--------|----------|
| **Test Suite** | Executes patterns on physical GPU clusters | Runtime metrics | Benchmarking real hardware performance |
| **Workload Generation** | Models compute/communication patterns | `workload.txt` | Input for SimAI-Analytical and SimAI-Simulation |
| **Inference Modeling** | Generates Prefill/Decode patterns | `workload.txt` | Input for multi-request inference simulation |

**Sources**: [README.md:19-27](), [README.md:100-110](), [docs/Tutorial.md:60-69]()

---

## Architecture and Data Flow

The following diagram maps the natural language concepts of workload generation to the specific code entities and data flow used in the SimAI ecosystem.

### Logic to Code Entity Mapping
```mermaid
graph TB
    subgraph "AICB_Logic_Space"
        direction TB
        ModelConfig["Model Configuration<br/>(DeepSeek/Qwen3)"]
        WorkloadGen["SimAI-WorkloadGenerator"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        TxtFile["workload_analytical.txt"]
        AnalyticalBin["SimAI_analytical"]
        SimulatorBin["SimAI_simulator"]
        ConfFile["SimAI.conf"]
    end

    ModelConfig -->|"Processed by"| WorkloadGen
    WorkloadGen -->|"Generates"| TxtFile
    
    TxtFile -->|"Parsed via -w flag"| AnalyticalBin
    TxtFile -->|"Parsed via -w flag"| SimulatorBin
    ConfFile -->|"Configures"| SimulatorBin

    style TxtFile fill:none,stroke-dasharray: 5 5
    style WorkloadGen fill:none,stroke-width:2px
```
**Diagram: AICB to SimAI Code Entity Flow**

**Sources**: [docs/Tutorial.md:60-69](), [docs/Tutorial.md:99-101](), [docs/Tutorial.md:164-169]()

---

## Supported Models and Features

AICB has evolved to support complex modern architectures and multi-phase execution patterns.

### Training and Inference Support
- **DeepSeek**: Support for both training [README.md:27]() and prefill/decode inference workloads [README.md:25]().
- **Qwen Series**: Support for **Qwen3-MoE** and **Qwen3-Next** [README.md:22-25]().
- **Inference Phases**: Explicit modeling of **Prefill** and **Decode** separation for advanced inference simulation [README.md:21]().

### Parallelism Metadata
AICB generates metadata consumed by the simulation engine to define the parallel strategy:
- `model_parallel_NPU_group`: Tensor Parallelism (TP) size [docs/Tutorial.md:64]().
- `ep`: Expert Parallelism (EP) size [docs/Tutorial.md:65]().
- `pp`: Pipeline Parallelism (PP) size [docs/Tutorial.md:66]().
- `vpp`: Virtual Pipeline Parallelism [docs/Tutorial.md:67]().

**Sources**: [README.md:19-27](), [docs/Tutorial.md:60-70]()

---

## Workload Generation Process

To create a precise workload, users typically utilize the **AIOB** feature within AICB to determine the timing of various computational kernels, which requires a GPU environment (recommended via NGC images) [docs/Tutorial.md:31-34]().

### Workload Structure
The generated workload file defines a sequence of compute and communication events:

```mermaid
graph LR
    subgraph "Workload_Keywords"
        COMP["COMP: Compute Phase"]
        TP["COMMS_TP: Tensor Parallel"]
        DP["COMMS_DP: Data Parallel"]
        EP["COMMS_EP: Expert Parallel"]
    end

    subgraph "SimAI_Engine_Entities"
        WorkloadClass["Workload Class"]
        LayerClass["Layer Class"]
    end

    COMP --> WorkloadClass
    TP --> LayerClass
    DP --> LayerClass
    EP --> LayerClass
```
**Diagram: Workload Keywords to Engine Classes**

**Sources**: [docs/Tutorial.md:60-70](), [README.md:154-169]()

---

## Integration Scenarios

AICB is a prerequisite for most SimAI usage scenarios.

### Scenario 5: SimAI-Analytical Integration
In this scenario, AICB provides the `workload.txt`, while the user provides a `busbw.yaml` to abstract network details.

```bash
# Example execution using AICB output
./bin/SimAI_analytical \
    -w example/workload_analytical.txt \
    -g 9216 \
    -g_p_s 8 \
    -r test- \
    -busbw example/busbw.yaml
```
**Sources**: [docs/Tutorial.md:99-101]()

### Scenario 6: SimAI-Simulation (NS-3) Integration
This scenario uses AICB workloads for high-fidelity packet-level simulation. It requires a topology generated by `gen_Topo_Template.py`.

```bash
# Running simulation with AICB workload and NS-3 backend
./bin/SimAI_simulator \
    -t 16 \
    -w ./example/microAllReduce.txt \
    -n ./Spectrum-X_128g_8gps_100Gbps_A100 \
    -c astra-sim-alibabacloud/inputs/config/SimAI.conf
```
**Sources**: [docs/Tutorial.md:164-169]()

### Scenario 7: Multi-Request Inference
SimAI 1.5+ integrates AICB workloads with **Vidur-Alibabacloud** for request scheduling. AICB provides the prefill/decode compute and communication profiles, while Vidur manages the request arrival and scheduling logic [README.md:19-23]().

---

## Summary of Recent AICB Updates

| Date | Feature | Impact |
|------|---------|--------|
| 2025/09 | DeepSeek Training | Enables E2E training simulation for DeepSeek |
| 2025/11 | Prefill/Decode Support | Enables DeepSeek/Qwen3 inference simulation |
| 2025/12 | Multi-request Support | Integration with Vidur for serving simulation |

**Sources**: [README.md:19-27]()

---

# Page: SimCCL Integration

# SimCCL Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h](astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc](astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc)

</details>



## Purpose and Scope

This page documents how SimCCL (Simulation Collective Communication Library) integrates with SimAI to decompose high-level collective communication operations into point-to-point (P2P) communication primitives. SimCCL acts as a translation layer that breaks down NCCL-style collective operations (AllReduce, AllGather, ReduceScatter, AlltoAll) into individual send/recv operations that can be simulated or executed on physical networks.

SimCCL is used in simulation modes that require detailed network modeling but is **not used** in SimAI-Analytical mode, which abstracts communication using bus bandwidth. For information about analytical mode without SimCCL, see [SimAI-Analytical Mode](#3.1). For details on the collective algorithms themselves, see [Mock NCCL Implementation](#6.3).

**Sources:** [README.md:82-114](), [README.md:29-31]()

---

## SimCCL in the SimAI Architecture

SimCCL sits between the workload specification layer and the network simulation layer. It translates abstract collective operations specified in workload files into concrete point-to-point flows that ns-3 or physical networks can execute.

```mermaid
graph TB
    subgraph WorkloadLayer["Workload Specification Layer"]
        AICB["AICB Workload Generator<br/>(aicb/)"]
        WorkloadFile["Workload File<br/>ALLREDUCE, ALLGATHER, etc."]
    end
    
    subgraph DecompositionLayer["SimCCL Decomposition Layer"]
        SimCCL["SimCCL Component<br/>(SimCCL submodule)"]
        MockNcclComm["MockNcclComm.cc<br/>get_flow_model()"]
    end
    
    subgraph SimulationLayer["astra-sim-alibabacloud Core"]
        MockNcclGroup["MockNcclGroup.cc<br/>Group division & Management"]
        FlowGen["MockNcclChannel.h<br/>SingleFlow structure"]
        SimCore["Sys.cc<br/>Event Scheduler"]
    end
    
    subgraph NetworkLayer["Network Backend"]
        NS3["AstraSimNetwork.cc<br/>ns-3-alibabacloud backend"]
        Physical["Physical RDMA<br/>Real network traffic"]
    end
    
    AICB --> WorkloadFile
    WorkloadFile --> SimCCL
    SimCCL --> MockNcclComm
    MockNcclComm --> MockNcclGroup
    MockNcclGroup --> FlowGen
    FlowGen --> SimCore
    SimCore --> NS3
    SimCore --> Physical
```

**Diagram: SimCCL Position in the SimAI Stack**

SimCCL is only active when detailed P2P modeling is required. In SimAI-Analytical mode, the system bypasses SimCCL and uses bus bandwidth abstractions directly.

**Sources:** [README.md:100-108](), [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:100-119](), [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:26-45]()

---

## When SimCCL is Required

SimCCL integration is scenario-dependent. The following table shows which usage scenarios require SimCCL:

| Scenario | Description | SimCCL Required? | Reason |
|:--------:|:------------|:----------------:|:-------|
| 1 | AICB Test Suite | ❌ No | Direct GPU execution |
| 2 | AICB Workload Generation | ❌ No | Only generates files |
| 3 | Collective Comm Analyze | ✅ Yes | Standalone decomposition analysis |
| 4 | Collective Comm w/o GPU | ✅ Yes | Physical RDMA needs P2P flows |
| 5 | SimAI-Analytical | ❌ No | Uses bus bandwidth abstraction |
| 6 | SimAI-Simulation (ns-3) | ✅ Yes | ns-3 simulates P2P packets |
| 7 | Multi-Request Inference | ✅ Yes | Required for detailed network mode |

**Table: SimCCL Usage Across Scenarios**

**Key Distinction:**
- **Analytical Mode (Scenario 5):** Estimates collective time using `busbw.yaml` bandwidth values. No P2P decomposition needed.
- **Simulation Mode (Scenario 6):** Models every packet transmission through ns-3 via `ASTRASimNetwork`. Requires SimCCL to decompose collectives into `SingleFlow` P2P flows.

**Sources:** [README.md:100-114](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:63-133]()

---

## Collective Operation Decomposition

SimCCL performs algorithmic decomposition of collective operations based on the selected communication pattern. The decomposition process transforms a single high-level collective into multiple point-to-point operations that can be scheduled and executed.

```mermaid
graph LR
    subgraph Input["MockNcclComm::get_flow_model"]
        CollectiveOp["ComType::All_Reduce<br/>data_size"]
    end
    
    subgraph SimCCL_Process["SimCCL Decomposition Logic"]
        AlgoSelect["Select Algorithm<br/>Ring, Tree, or NVLS"]
        ChunkCalc["Calculate Chunk Size<br/>chunk_count"]
        PhaseGen["Generate SingleFlow<br/>(flow_id, src, dest)"]
    end
    
    subgraph Output["MockNccl::SingleFlow"]
        P2P_1["SingleFlow(flow_id, src, dest, size)"]
        P2P_N["... N total operations"]
    end
    
    CollectiveOp --> AlgoSelect
    AlgoSelect --> ChunkCalc
    ChunkCalc --> PhaseGen
    PhaseGen --> P2P_1
    PhaseGen --> P2P_N
```

**Diagram: Collective Decomposition Pipeline**

### Supported Collective Operations

SimCCL and the MockNccl layer support the following primitives defined in `MockNccl::ComType`:

| Collective Type | Description | Code Symbol |
|:----------------|:------------|:------------|
| `ALLREDUCE` | Reduce-scatter + AllGather | `ComType::All_Reduce` |
| `ALLGATHER` | Gather data from all ranks | `ComType::All_Gather` |
| `REDUCESCATTER` | Reduce and distribute chunks | `ComType::Reduce_Scatter` |
| `ALLTOALL` | All-to-all exchange | `ComType::All_to_All` |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:70-77](), [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:25-62]()

---

## Integration with astra-sim-alibabacloud

SimCCL decomposition is consumed by the `MockNcclGroup` and `MockNcclComm` classes in astra-sim-alibabacloud, which generate flow models for execution.

### Key Integration Points

1.  **MockNcclGroup** manages the division of GPUs into parallelism groups (TP, DP, EP, PP) and initializes their communicators [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:26-160]().
2.  **MockNcclComm** provides the `get_flow_model` interface to retrieve the decomposed `SingleFlow` list for a specific collective operation [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:100-119]().
3.  **SingleFlow** structure stores the P2P metadata, including `src`, `dest`, `flow_size`, and dependency information like `parent_flow_id` and `child_flow_id` [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:25-62]().
4.  **ASTRASimNetwork** implements the `sim_send` and `sim_recv` interfaces to pass these flows to the ns-3 backend [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:107-189]().

### Algorithm Selection via Environment Variables

The behavior of the decomposition can be tuned via environment variables that affect algorithm selection:

| Environment Variable | Purpose | Code Reference |
|:--------------------|:--------|:---------------|
| `AS_SEND_LAT` | Sets the base sending latency for flows in ns-3 | [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:129-138]() |
| `NVLS_enable` | Enables NVLink Sharp (NVLS) hardware acceleration in decomposition | [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:149]() |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:26-45](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:107-164]()

---

## Build Configuration

SimCCL is integrated as a git submodule and must be initialized before building simulation modes.

### Submodule Initialization

```bash
# Initialize SimCCL submodule
git submodule update --init SimCCL
```

**Sources:** [.gitmodules:1-4]()

### Build Commands

SimCCL integration is compiled when choosing the `ns3` or `phy` build targets:

```bash
# SimCCL is included in ns-3 simulation build
./scripts/build.sh -c ns3

# SimCCL is included in physical network build
./scripts/build.sh -c phy
```

**Sources:** [README.md:110-114]()

---

## Data Flow in Simulation Mode (Scenario 6)

In full simulation mode, SimCCL's decomposition is passed through the network frontend to the ns-3 engine.

```mermaid
sequenceDiagram
    participant S as Sys.cc
    participant M as MockNcclComm
    participant N as ASTRASimNetwork
    participant E as entry.h (SendFlow)

    S->>M: get_flow_model(collective_type, size)
    M-->>S: List<SingleFlow>
    S->>N: sim_send(dest, flow_size, tag, request)
    N->>E: SendFlow(src, dst, count, tag, request)
    Note over E: RdmaClientHelper::Install
    E-->>N: msg_handler (Callback)
    N-->>S: Task Completion
```

**Diagram: Sequence of Collective Execution via SimCCL**

1.  **Sys** requests a flow model from **MockNcclComm** for a collective operation [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:117]().
2.  **MockNcclComm** returns a list of **SingleFlow** objects representing the P2P decomposition.
3.  **Sys** iterates through the flows and calls **sim_send** on the **ASTRASimNetwork** interface [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:107-133]().
4.  **ASTRASimNetwork** invokes **SendFlow** in `entry.h`, which creates an ns-3 `RdmaClient` to simulate the traffic [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:107-164]().
5.  Callbacks notify the system when each P2P flow completes, allowing the next phase of the collective to proceed.

**Sources:** [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:107-133](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:107-164](), [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:117-119]()

---

# Page: NS-3 Integration

# NS-3 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h](astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc](astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc)
- [docs/Tutorial.md](docs/Tutorial.md)
- [docs/images/Sim-phynet_finished.png](docs/images/Sim-phynet_finished.png)

</details>



## Purpose and Scope

This page describes how **ns-3-alibabacloud** integrates with **astra-sim-alibabacloud** to provide packet-level network simulation for SimAI-Simulation mode. The integration enables high-fidelity modeling of network behavior including congestion, topology effects, RDMA protocol details, and timing accuracy at the nanosecond scale.

For information about the overall SimAI-Simulation operational mode, see [SimAI-Simulation (NS-3)](./3.2). For collective communication modeling that generates the flows sent to NS-3, see [Collective Communication Models](./6.2). For network topology generation, see [Network Topologies](./7.2).

---

## Integration Architecture

The NS-3 integration provides a network backend that implements the `AstraNetworkAPI` interface, translating high-level communication operations into detailed packet-level simulations.

### System to Code Entity Mapping

```mermaid
graph TB
    subgraph Simulation_Engine["astra-sim Core Simulation Engine"]
        Sys["Sys (Sys.hh)<br/>Event orchestration"]
        Workload["Workload (Workload.hh)<br/>Training iteration management"]
        MockNccl["MockNcclGroup (MockNcclGroup.cc)<br/>Flow model generation"]
    end
    
    subgraph Integration_Layer["NS-3 Integration Layer (AstraSimNetwork.cc)"]
        ASTRASimNetwork["ASTRASimNetwork<br/>Implements AstraNetworkAPI<br/>sim_send() sim_recv() sim_schedule()"]
        
        SendFlow["SendFlow() (entry.h)<br/>Creates RDMA clients<br/>Manages port mapping"]
        
        Callbacks["Callback Handlers (entry.h)<br/>qp_finish()<br/>send_finish()<br/>notify_receiver_receive_data()<br/>notify_sender_sending_finished()"]
    end
    
    subgraph NS3_Core["ns-3-alibabacloud Network Simulator"]
        RdmaClient["RdmaClient (rdma-client.h)<br/>RDMA application"]
        RdmaDriver["RdmaDriver (rdma-driver.h)<br/>NIC simulation"]
        QueuePair["RdmaQueuePair (rdma.h)<br/>Connection state"]
        Network["Network Topology<br/>Switches, links, routing"]
    end
    
    subgraph Sync_State["Synchronization State (entry.h)"]
        HashTables["Hash Tables<br/>expeRecvHash<br/>recvHash<br/>sentHash<br/>sender_src_port_map<br/>receiver_pending_queue"]
    end
    
    Sys -->|"Calls sim_send/recv"| ASTRASimNetwork
    MockNccl -->|"Provides FlowModels"| Sys
    
    ASTRASimNetwork -->|"Invokes"| SendFlow
    SendFlow -->|"Creates"| RdmaClient
    RdmaClient -->|"Uses"| RdmaDriver
    RdmaDriver -->|"Manages"| QueuePair
    QueuePair -->|"Transmits over"| Network
    
    Network -->|"Completion events"| Callbacks
    Callbacks -->|"Updates"| HashTables
    Callbacks -->|"Invokes user handlers"| ASTRASimNetwork
    
    HashTables -.->|"State tracking"| SendFlow
    HashTables -.->|"State tracking"| Callbacks
```

**Sources**: [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:16-106](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:16-105]()

---

## ASTRASimNetwork Class

The `ASTRASimNetwork` class serves as the primary integration point, implementing the `AstraNetworkAPI` interface to bridge astra-sim's simulation engine with NS-3's packet-level network simulation.

### Class Structure

| Method | Purpose | NS-3 Interaction |
|--------|---------|------------------|
| `sim_send()` | Initiates data transmission | Calls `SendFlow()` to create `RdmaClient` |
| `sim_recv()` | Registers receive handler | Stores handler in `expeRecvHash` or matches `recvHash` |
| `sim_schedule()` | Schedules future events | Uses `Simulator::Schedule()` |
| `sim_get_time()` | Returns current simulation time | Queries `Simulator::Now()` |
| `sim_finish()` | Finalizes simulation | Prints statistics and exits |

### Send Operation Flow

```mermaid
sequenceDiagram
    participant Sys as "Sys"
    participant ASTRASimNetwork as "ASTRASimNetwork"
    participant SendFlow as "SendFlow()"
    participant RdmaClient as "RdmaClient"
    participant NS3 as "NS-3 Simulator"
    participant Callback as "send_finish()"
    
    Sys->>ASTRASimNetwork: sim_send(dst, size, tag, request)
    Note over ASTRASimNetwork: Adjusts dst with npu_offset<br/>Stores in sentHash [entry.h:69]
    ASTRASimNetwork->>SendFlow: SendFlow(src, dst, count, handler, tag)
    Note over SendFlow: Creates port mapping<br/>Stores flowTag in sender_src_port_map [entry.h:120]
    SendFlow->>RdmaClient: RdmaClientHelper.Install() [entry.h:154]
    SendFlow->>NS3: appCon.Start(send_lat) [entry.h:155]
    Note over SendFlow: Increments waiting_to_sent_callback [entry.h:156]
    
    NS3-->>Callback: send_finish() on NIC completion
    Note over Callback: Checks if all sub-flows complete<br/>via is_sending_finished() [entry.h:75]
    Callback->>Callback: notify_sender_sending_finished()
    Note over Callback: Looks up task in sentHash<br/>Updates nodeHash statistics
    Callback->>ASTRASimNetwork: msg_handler(fun_arg)
    ASTRASimNetwork->>Sys: Callback returns
```

**Sources**: [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:107-133](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:107-164](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:58-70]()

---

## Flow Model to Packet Translation

NS-3 integration translates abstract `FlowModels` generated by `MockNcclGroup` into concrete RDMA packet transmissions.

### Translation Logic

```mermaid
graph LR
    subgraph FlowModel_Generation["Flow Model Generation (MockNcclGroup.cc)"]
        MockNccl["MockNcclGroup"]
        SingleFlow["SingleFlow (MockNcclChannel.h)<br/>src, dest, flow_size<br/>channel_id, chunk_id"]
    end
    
    subgraph Translation["Translation Layer (AstraSimNetwork.cc)"]
        sim_send["sim_send()<br/>Extracts: dst, count, tag"]
        SendFlow_Func["SendFlow() (entry.h)<br/>Splits into _QPS_PER_CONNECTION_"]
        FlowTag["ncclFlowTag (Common.hh)<br/>current_flow_id<br/>parent_flow_id<br/>channel_id (tag_id)"]
    end
    
    subgraph NS3_Packets["NS-3 Packet Transmission"]
        RdmaClientHelper["RdmaClientHelper (entry.h:144)"]
        PacketCount["PacketCount calculation<br/>(size + QPS-1) / QPS"]
        RdmaQueuePair["RdmaQueuePair (rdma.h)"]
    end
    
    MockNccl -->|"Generates"| SingleFlow
    SingleFlow -->|"Used by"| sim_send
    sim_send -->|"Calls"| SendFlow_Func
    sim_send -->|"Passes request->flowTag"| FlowTag
    
    SendFlow_Func -->|"Creates per-QP"| RdmaClientHelper
    SendFlow_Func -->|"Computes"| PacketCount
    FlowTag -->|"Stored in sender_src_port_map"| SendFlow_Func
    
    RdmaClientHelper -->|"Installs"| RdmaQueuePair
```

### Port and Tag Mapping

Each flow is assigned a unique port and mapped to its `ncclFlowTag` structure for tracking:

| Data Structure | Key | Value | Purpose |
|----------------|-----|-------|---------|
| `sender_src_port_map` | `(port, (src, dst))` | `ncclFlowTag` | Maps NS-3 port to flow metadata [entry.h:57]() |
| `sentHash` | `(tag, (src, dst))` | `task1` | Maps tag to send task with callback [entry.h:69]() |
| `expeRecvHash` | `(tag, (src, dst))` | `task1` | Maps tag to expected receive task [entry.h:67]() |
| `recvHash` | `(tag, (src, dst))` | `uint64_t` | Tracks already-received data size [entry.h:68]() |

**Sources**: [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:54-74](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:107-164](), [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h:25-62]()

---

## Event Callbacks and Synchronization

NS-3 uses callback functions to notify the simulation engine when network operations complete. The integration manages complex dependencies between parent and child flows through hash table state.

### Callback Mechanism

```mermaid
graph TB
    subgraph NS3_Events["NS-3 Event Completion"]
        QP_Finish["qp_finish()<br/>Called when packet received"]
        Send_Finish["send_finish()<br/>Called when NIC transmission complete"]
    end
    
    subgraph Completion_Tracking["Multi-Flow Completion Tracking"]
        Check_Send["is_sending_finished() (entry.h:75)<br/>Decrements waiting_to_sent_callback"]
        Check_Recv["is_receive_finished() (entry.h:89)<br/>Decrements waiting_to_notify_receiver"]
    end
    
    subgraph Notification["Notification Handlers"]
        Notify_Sender["notify_sender_sending_finished()<br/>Looks up in sentHash"]
        Notify_Receiver["notify_receiver_receive_data() (entry.h:166)<br/>Matches with expeRecvHash"]
    end
    
    subgraph User_Callbacks["User Callback Invocation"]
        Sender_Handler["msg_handler(fun_arg)<br/>Triggers next send operations"]
        Receiver_Handler["msg_handler(fun_arg)<br/>Marks receive complete"]
    end
    
    Send_Finish --> Check_Send
    Check_Send -->|"All QPs complete?"| Notify_Sender
    Notify_Sender --> Sender_Handler
    
    QP_Finish --> Check_Recv
    Check_Recv -->|"All QPs complete?"| Notify_Receiver
    Notify_Receiver --> Receiver_Handler
```

### Receive Matching Logic

The receive side must handle packets arriving before or after `sim_recv()` is called:

1. **Packet arrives first**: Data size stored in `recvHash` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:155](), `ncclFlowTag` stored in `receiver_pending_queue` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:54]().
2. **`sim_recv()` called first**: Handler stored in `expeRecvHash` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:192]().
3. **Matching occurs**: Handler retrieved, flowTag updated, callback invoked [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:169]().

**Sources**: [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:75-105](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:134-208]()

---

## RDMA Traffic Simulation

NS-3 models RDMA protocol behavior including queue pairs, connection management, and flow control.

### SendFlow Implementation

The `SendFlow()` function splits data into multiple queue pairs and configures RDMA parameters:

```mermaid
graph TB
    subgraph Input["SendFlow Parameters (entry.h:107)"]
        Src["src"]
        Dst["dst"]
        MaxPacketCount["maxPacketCount"]
        Tag["tag"]
        Request["request->flowTag"]
    end
    
    subgraph QP_Distribution["Queue Pair Distribution"]
        QPS["_QPS_PER_CONNECTION_ (entry.h:21)"]
        PacketCalc["PacketCount = (maxPacketCount + QPS-1) / QPS"]
    end
    
    subgraph Per_QP_Setup["Per-QP Configuration"]
        PortAlloc["portNumber[src][dst]++"]
        FlowTagMap["sender_src_port_map[port] = flowTag"]
        ClientHelper["RdmaClientHelper (entry.h:144)"]
        Attributes["NVLS_enable if flowTag.nvls_on (entry.h:149)"]
    end
    
    subgraph Installation["NS-3 Installation"]
        InstallApp["clientHelper.Install(n.Get(src))"]
        Schedule["appCon.Start(Time(send_lat))"]
    end
    
    Input --> QP_Distribution
    QP_Distribution --> Per_QP_Setup
    Per_QP_Setup --> Installation
```

### RDMA Parameters

| Parameter | Default/Source | Purpose |
|-----------|---------------|---------|
| `_QPS_PER_CONNECTION_` | 1 [entry.h:21]() | Parallel connections per flow |
| `send_lat` | 6000ns (configurable via `AS_SEND_LAT`) [entry.h:128]() | Delay before transmission starts |
| `NVLS_enable` | From `flowTag.nvls_on` [entry.h:149]() | Enable NVLink-Switch optimizations |
| `maxBdp` | Calculated from topology [common.h:116]() | Bandwidth-delay product for window sizing |

**Sources**: [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:107-164](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h:116-136]()

---

## Multi-Threading and Parallel Support

NS-3 integration supports parallel execution through conditional compilation flags.

### Threading Models

* **MTP (Multi-Threaded Parallel)**: Enabled via `#ifdef NS3_MTP` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:36]().
* **Critical Sections**: Thread-safe access to shared maps is protected using `MtpInterface::explicitCriticalSection` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:124]().
* **MPI (Distributed)**: Support for large-scale distributed simulation via `#ifdef NS3_MPI` [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:39]().

### Synchronization Points

| Protected Operation | File:Line |
|---------------------|-----------|
| Sent task registration | [AstraSimNetwork.cc:124-129]() |
| Receive task registration | [AstraSimNetwork.cc:138-181]() |
| Port mapping storage | [entry.h:118-123]() |
| Application installation | [entry.h:152-159]() |

**Sources**: [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:36-42](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h:44-46](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:122-130]()

---

# Page: Vidur Integration

# Vidur Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vidur-alibabacloud/.gitignore](vidur-alibabacloud/.gitignore)
- [vidur-alibabacloud/README.md](vidur-alibabacloud/README.md)
- [vidur-alibabacloud/README_CN.md](vidur-alibabacloud/README_CN.md)
- [vidur-alibabacloud/vidur/entities/execution_time.py](vidur-alibabacloud/vidur/entities/execution_time.py)
- [vidur-alibabacloud/vidur/events/global_schedule_event.py](vidur-alibabacloud/vidur/events/global_schedule_event.py)
- [vidur-alibabacloud/vidur/execution_time_predictor/sklearn_execution_time_predictor.py](vidur-alibabacloud/vidur/execution_time_predictor/sklearn_execution_time_predictor.py)
- [vidur-alibabacloud/vidur/scheduler/utils/memory_planner.py](vidur-alibabacloud/vidur/scheduler/utils/memory_planner.py)
- [vidur-alibabacloud/vidur/simulator.py](vidur-alibabacloud/vidur/simulator.py)
- [vidur-alibabacloud/vidur/types/device_sku_type.py](vidur-alibabacloud/vidur/types/device_sku_type.py)
- [vidur-alibabacloud/vidur/utils/mfu_calculator.py](vidur-alibabacloud/vidur/utils/mfu_calculator.py)

</details>



## Purpose and Scope

This document describes the integration of `vidur-alibabacloud` into SimAI, which enables multi-request inference simulation capabilities. Vidur handles request scheduling, batching, and orchestration for simulating realistic LLM serving workloads with multiple concurrent requests. It is a customized version of the original Vidur framework, optimized for Alibaba Cloud SimAI scenarios, including support for **Prefill–Decode (PD) disaggregation** and SOTA models like **DeepSeek-V3-671B**, **Qwen3-MoE-235B**, and **Qwen3-Next-80B**.

**Sources:** [vidur-alibabacloud/README.md:10-11](), [vidur-alibabacloud/README.md:32-34]()

---

## Overview

The `vidur-alibabacloud` component serves as the request scheduler for multi-request inference simulation. It bridges the gap between single-request training simulation and production-like serving scenarios where multiple requests arrive concurrently and must be efficiently batched and scheduled.

### Key Capabilities

| Capability | Description |
|------------|-------------|
| **PD Disaggregation** | Enables running prefill and decode stages on different nodes for performance isolation. |
| **Flexible Parallelism** | Supports DP, TP, PP, and Expert Parallel (EP). |
| **Execution Backends** | Supports AICB/AIOB, SimAI Simulation (NS-3), SimAI Analytical, and native Vidur. |
| **Workload Replay** | Replay real-world traces or generate synthetic requests (Fixed or Poisson). |
| **Fine-Grained Metrics** | Records TTFT, TBT/TPOT, E2E latency, and breakdown of compute/comm/scheduling costs. |

**Sources:** [vidur-alibabacloud/README.md:32-55]()

---

## Architecture and Integration Points

### High-Level Integration Architecture

```mermaid
graph TB
    subgraph UserInput["User Input Layer"]
        ReqConfig["Request Configuration<br/>(arrival rate, distribution)"]
        ModelConfig["Model Configuration<br/>(DeepSeek-V3, Qwen3)"]
    end
    
    subgraph VidurCore["vidur-alibabacloud Core"]
        direction TB
        Simulator["Simulator Class<br/>(vidur/simulator.py)"]
        ReqGen["Request Generator Registry<br/>(vidur/request_generator)"]
        GlobalSched["Global Scheduler<br/>(vidur/scheduler)"]
    end
    
    subgraph ResourceMgmt["Resource & Memory"]
        MemPlanner["MemoryPlanner<br/>(vidur/scheduler/utils/memory_planner.py)"]
        ParamCounter["ParamCounter<br/>(vidur/utils/param_counter.py)"]
        Replica["Replica Entity<br/>(vidur/entities/replica.py)"]
    end
    
    subgraph ExecutionPredictor["Execution Time Predictor"]
        Predictor["SklearnExecutionTimePredictor<br/>(vidur/execution_time_predictor)"]
        AICBCache["AICBGlobalCache<br/>(vidur/entities/execution_time.py)"]
    end
    
    ReqConfig --> ReqGen
    ModelConfig --> ParamCounter
    ReqGen --> Simulator
    Simulator --> GlobalSched
    GlobalSched --> MemPlanner
    MemPlanner --> Replica
    
    Predictor --> AICBCache
    AICBCache -->|"subprocess"| AICB["AICB Tooling"]
```

**Diagram: Vidur Integration Code Entity Mapping**

This diagram illustrates how `vidur-alibabacloud` code entities interact to orchestrate the simulation. The `Simulator` class [vidur-alibabacloud/vidur/simulator.py:17-48]() initializes the cluster and request generators, while the `MemoryPlanner` [vidur-alibabacloud/vidur/scheduler/utils/memory_planner.py:9-24]() calculates capacity using `ParamCounter`.

**Sources:** [vidur-alibabacloud/vidur/simulator.py:17-56](), [vidur-alibabacloud/vidur/scheduler/utils/memory_planner.py:9-24](), [vidur-alibabacloud/vidur/entities/execution_time.py:50-64]()

---

## GPU Memory Calculation and Planning

A critical part of the integration is accurate memory estimation for MoE models under PD disaggregation.

### Memory Planning Logic
The `MemoryPlanner` [vidur-alibabacloud/vidur/scheduler/utils/memory_planner.py:9-24]() calculates the maximum batch size based on the GPU memory budget:
1.  **Available Memory**: `total_GPU_memory * (1 - margin)`.
2.  **KV Cache Budget**: `available_memory - parameter_memory`.
3.  **Batch Capacity**: `KV_cache_budget // kv_cache_per_request`.

### Supported Attention Architectures
| Architecture | Model | Code Reference |
|--------------|-------|----------------|
| **MLA** | DeepSeek-V3 | `get_mla_kvcache_size` [vidur-alibabacloud/vidur/scheduler/utils/memory_planner.py:51-72]() |
| **MHA / GQA** | Qwen3-MoE | `get_mha_kvcache_size` [vidur-alibabacloud/vidur/scheduler/utils/memory_planner.py:26-46]() |

**Sources:** [vidur-alibabacloud/vidur/scheduler/utils/memory_planner.py:26-152](), [vidur-alibabacloud/README.md:59-75]()

---

## AICB Integration and Optimization

When using the `aicb` backend, Vidur calls external AICB processes to predict execution times. To handle the high volume of requests in serving simulations, an optimization layer is implemented.

### AICB Global Cache
The `AICBGlobalCache` [vidur-alibabacloud/vidur/entities/execution_time.py:50-64]() implements two primary optimization plans:
-   **Plan C (Global Lookup)**: Caches loaded AICB data to avoid repeated CSV reads and subprocess calls [vidur-alibabacloud/vidur/entities/execution_time.py:133-140]().
-   **Plan B (Linear Interpolation)**: Uses head-tail token linear interpolation for intermediate sequence values that do not have an exact match in the cache [vidur-alibabacloud/vidur/entities/execution_time.py:141-154]().

### Cache Key Structure
The cache key is composed of: `(model_name, world_size, tp, pp, ep, batch_size, sequence_length, phase)` [vidur-alibabacloud/vidur/entities/execution_time.py:39-41]().

**Sources:** [vidur-alibabacloud/vidur/entities/execution_time.py:30-159](), [vidur-alibabacloud/vidur/execution_time_predictor/sklearn_execution_time_predictor.py:93-96]()

---

## Event-Driven Simulation Loop

The simulation core in `vidur-alibabacloud` uses a priority-queue-based event loop.

```mermaid
sequenceDiagram
    participant S as Simulator (simulator.py)
    participant Q as Event Queue (Heap)
    participant G as Global Scheduler
    participant R as Replica Scheduler
    
    S->>Q: Push RequestArrivalEvent
    loop While Queue not Empty
        Q-->>S: Pop highest priority event
        S->>S: Set simulation time
        S->>G: handle_event(scheduler, metrics)
        G->>G: scheduler.schedule()
        G->>R: add_request(request)
        G-->>S: Return new events (ReplicaScheduleEvent)
        S->>Q: Push new events
    end
```

**Diagram: Vidur Event Loop Sequence**

The `Simulator.run()` method [vidur-alibabacloud/vidur/simulator.py:67-110]() processes events from the `_event_queue`. A `GlobalScheduleEvent` [vidur-alibabacloud/vidur/events/global_schedule_event.py:12-21]() triggers the scheduling logic, which maps requests to replicas and generates subsequent `ReplicaScheduleEvent` instances [vidur-alibabacloud/vidur/events/global_schedule_event.py:30-42]().

**Sources:** [vidur-alibabacloud/vidur/simulator.py:67-110](), [vidur-alibabacloud/vidur/events/global_schedule_event.py:19-42]()

---

## Hardware Requirements and Configuration

### Device Support
The system supports multiple GPU SKUs via the `DeviceSKUType` enum [vidur-alibabacloud/vidur/types/device_sku_type.py:4-9](), including:
-   A40, A100
-   H100, H800, H20

### Example Execution Command
To run a DeepSeek-671B simulation with the AICB backend and PD separation:

```bash
python -m vidur.main \
  --replica_config_model_name deepseek-671B \
  --replica_config_pd_node_ratio 0.5 \
  --global_scheduler_config_type split_wise \
  --replica_scheduler_config_type split_wise \
  --random_forrest_execution_time_predictor_config_backend aicb
```

**Sources:** [vidur-alibabacloud/vidur/types/device_sku_type.py:4-13](), [vidur-alibabacloud/README_CN.md:172-190]()

---

## Performance Metrics: MFU Calculation

The `MFUCalculator` [vidur-alibabacloud/vidur/utils/mfu_calculator.py:15-22]() calculates Model FLOPs Utilization. For MoE models, it differentiates between prefill and decode parameter counts to ensure accuracy in PD-separated environments [vidur-alibabacloud/vidur/utils/mfu_calculator.py:36-54]().

**Sources:** [vidur-alibabacloud/vidur/utils/mfu_calculator.py:15-144]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/common.h)
- [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h](astra-sim-alibabacloud/astra-sim/network_frontend/ns3/entry.h)
- [astra-sim-alibabacloud/astra-sim/system/Common.hh](astra-sim-alibabacloud/astra-sim/system/Common.hh)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h](astra-sim-alibabacloud/astra-sim/system/MockNcclChannel.h)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc](astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc)
- [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h](astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.h)
- [astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc](astra-sim-alibabacloud/astra-sim/system/topology/GeneralComplexTopology.cc)
- [astra-sim-alibabacloud/astra-sim/workload/Workload.cc](astra-sim-alibabacloud/astra-sim/workload/Workload.cc)
- [docs/Tutorial.md](docs/Tutorial.md)
- [docs/images/Sim-phynet_finished.png](docs/images/Sim-phynet_finished.png)
- [vidur-alibabacloud/README.md](vidur-alibabacloud/README.md)

</details>



This page defines the core types, enumerations, and constants used throughout SimAI. These definitions are primarily located in [astra-sim-alibabacloud/astra-sim/system/Common.hh:1-148]() and form the foundation for workload specification, event simulation, and performance modeling.

## Core Type Definitions

### Tick - Simulation Time Unit

```cpp
typedef unsigned long long Tick;
```

The `Tick` type represents discrete simulation time in nanoseconds. All timing calculations and event scheduling use this 64-bit unsigned integer type.

**Key Constants:**

| Constant | Value | Purpose |
|----------|-------|---------|
| `CLOCK_PERIOD` | 1 | Base clock period in nanoseconds |
| `FREQ` | 1000.0 / CLOCK_PERIOD | Frequency calculation for time conversions |
| `GBps` | 1.0 / (1024³) | Gigabytes per second conversion factor |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:17-20]()

### Simulation Modes

SimAI operates in three modes with different backend implementations:

| Mode | Backend Class | Speed | Fidelity |
|------|---------------|-------|----------|
| **SimAI-Analytical** | `AnalyticalNetwork` | Minutes | Bus bandwidth abstraction |
| **SimAI-Simulation** | `ASTRASimNetwork` | Hours | Packet-level with NS-3 |
| **SimAI-Physical** | `PhysicalNetwork` | Real-time | Actual RDMA hardware |

**Sources:** [README.md:84-98](), [docs/Tutorial.md:3-29]()

### GPUType Enumeration

```cpp
enum class GPUType { A100, A800, H100, H800, NONE, H20 };
```

The `GPUType` enumeration specifies GPU architectures for hardware-specific modeling. This affects NVLink bandwidth, memory characteristics, and compute capabilities.

| GPUType Value | Architecture | Use Case |
|---------------|--------------|----------|
| `GPUType::A100` | NVIDIA Ampere | Production clusters |
| `GPUType::A800` | NVIDIA Ampere (China) | Restricted export variant |
| `GPUType::H100` | NVIDIA Hopper | Latest generation |
| `GPUType::H800` | NVIDIA Hopper (China) | Restricted export variant |
| `GPUType::H20` | NVIDIA Hopper (China) | Specialized variant |
| `GPUType::NONE` | Generic | Custom or unspecified hardware |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:14]()

## ComType - Collective Communication Operations

The `ComType` enumeration defines collective communication patterns used in distributed training and inference:

```cpp
enum class ComType {
  None,
  Reduce_Scatter,
  All_Gather,
  All_Reduce,
  All_to_All,
  All_Reduce_All_to_All,
  All_Reduce_NVLS
};
```

### ComType to Parallelism Mapping

The following diagram bridges the natural language concepts of parallelism to the code entities in `ComType` and `ParallelismPolicy`.

**Natural Language to Code Entity: Parallelism Mapping**

```mermaid
graph TD
    subgraph "Parallelism Space (ParallelismPolicy)"
        TP["ParallelismPolicy::Model (TP)"]
        DP["ParallelismPolicy::Data (DP)"]
        EP["ParallelismPolicy::Transformer (EP)"]
        PP["ParallelismPolicy::Transformer (PP)"]
    end
    
    subgraph "Communication Space (ComType)"
        AllReduce["ComType::All_Reduce"]
        ReduceScatter["ComType::Reduce_Scatter"]
        AllGather["ComType::All_Gather"]
        AllToAll["ComType::All_to_All"]
        NVLS["ComType::All_Reduce_NVLS"]
    end
    
    TP --> AllReduce
    TP --> AllGather
    DP --> AllReduce
    DP --> ReduceScatter
    DP --> AllGather
    EP --> AllToAll
    EP --> ReduceScatter
    EP --> AllGather
    NVLS -.->|"NVSwitch optimization"| TP
```

| ComType Value | Operation | Use Case |
|---------------|-----------|----------|
| `ComType::None` | No communication | Computation-only operations |
| `ComType::All_Reduce` | Sum across ranks, broadcast result | DP weight gradients, TP activations |
| `ComType::Reduce_Scatter` | Sum across ranks, distribute chunks | DP gradient aggregation |
| `ComType::All_Gather` | Gather distributed data, broadcast | DP parameter gathering, EP expert outputs |
| `ComType::All_to_All` | Personalized all-to-all exchange | EP expert routing, sequence parallelism |
| `ComType::All_Reduce_NVLS` | AllReduce via NVLink Switch | Single-node TP with NVSwitch |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:21-29](), [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:94-118]()

## CollectiveImplementationType - Communication Algorithms

The `CollectiveImplementationType` enumeration specifies the algorithm used to execute collective operations:

```cpp
enum class CollectiveImplementationType {
  Ring, 
  OneRing,
  Direct, 
  OneDirect,
  AllToAll,
  DoubleBinaryTreeLocalAllToAll,
  LocalRingNodeA2AGlobalDBT,
  HierarchicalRing,
  DoubleBinaryTree,
  HalvingDoubling,  
  OneHalvingDoubling,
  NcclFlowModel,
  NcclTreeFlowModel,
};
```

### Algorithm Characteristics

| Implementation Type | Strategy | Efficiency |
|---------------------|----------|------------|
| `Ring` | N-1 steps | Optimal bandwidth, poor latency |
| `DoubleBinaryTree` | 2·log₂(N) steps | Sub-optimal bandwidth, good latency |
| `HalvingDoubling` | log₂(N) steps | Good bandwidth, optimal latency |
| `NcclFlowModel` | NCCL Ring model | Matches production NCCL behavior |
| `NcclTreeFlowModel` | NCCL Tree model | Matches production NCCL behavior |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:31-45](), [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:26-160]()

## EventType - Discrete Event Simulation

SimAI uses discrete event simulation managed through the `EventType` enumeration. Events are scheduled at specific `Tick` values and processed by the `Sys` class event loop.

```cpp
enum class EventType {
  NONE, RendezvousSend, RendezvousRecv, CallEvents,
  PacketReceived, PacketSent, PacketSentFinshed,
  TX_DMA, RX_DMA,
  Wight_Grad_Comm_Finished, Input_Grad_Comm_Finished, Fwd_Comm_Finished,
  Workload_Wait, Reduction_Ready, Rec_Finished, Send_Finished,
  Processing_Finished, Delivered,
  Stream_Transfer_Started, Stream_Ready,
  StreamInit, StreamsFinishedIncrease, CommProcessingFinished
  // ... (truncated)
};
```

### Event Categories and Code Usage

The following diagram maps simulation events to the classes and methods that handle or trigger them.

**Code Entity Space: Event Orchestration**

```mermaid
graph TB
    subgraph "System Core (Sys.cc)"
        SysCall["Sys::register_event()"]
        SysProcess["Sys::handle_event()"]
    end
    
    subgraph "Workload Layer (Layer.cc / Workload.cc)"
        WWait["EventType::Workload_Wait"]
        WFinished["EventType::Processing_Finished"]
        CommFwd["EventType::Fwd_Comm_Finished"]
        CommWG["EventType::Wight_Grad_Comm_Finished"]
    end
    
    subgraph "Network Backend (ASTRASimNetwork.cc)"
        PktRecv["EventType::PacketReceived"]
        SendDone["EventType::Send_Finished"]
        RecDone["EventType::Rec_Finished"]
    end
    
    SysCall --> WWait
    SysProcess --> WFinished
    PktRecv --> RecDone
    SendDone --> CommFwd
    SendDone --> CommWG
```

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:78-117](), [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:107-193](), [astra-sim-alibabacloud/astra-sim/workload/Workload.cc:87-119]()

## Inference Specific Terminology (Vidur-AlibabaCloud)

With SimAI 1.5+, new terms related to multi-request inference were introduced via the `vidur-alibabacloud` component.

| Term | Definition | Code Pointer |
|------|------------|--------------|
| **PD Disaggregation** | Prefill-Decode Disaggregation; running stages on separate nodes. | [vidur-alibabacloud/README.md:34-35]() |
| **TTFT** | Time to First Token; latency of the prefill stage. | [vidur-alibabacloud/README.md:50]() |
| **TBT / TPOT** | Time Between Tokens / Time Per Output Token; latency of decode steps. | [vidur-alibabacloud/README.md:51]() |
| **MLA** | Multi-head Latent Attention; used in DeepSeek models to reduce KV cache. | [vidur-alibabacloud/README.md:67]() |
| **ParamCounter** | Utility for computing per-layer and per-device parameter counts. | [vidur-alibabacloud/vidur/utils/param_counter.py:1-100]() |
| **MemoryPlanner** | Component that plans GPU memory budget for KV cache and weights. | [vidur-alibabacloud/vidur/scheduler/utils/memory_planner.py:1-100]() |

**Sources:** [vidur-alibabacloud/README.md:10-76]()

## StreamState - Execution Lifecycle

The `StreamState` enumeration tracks the lifecycle of computation and communication streams:

```cpp
enum class StreamState {
  Created,
  Transferring,
  Ready,
  Executing,
  Zombie,
  Dead
};
```

| State | Description |
|-------|-------------|
| `Created` | Instantiated, awaiting dependencies. |
| `Transferring` | Data movement in progress (DMA/RDMA). |
| `Ready` | Dependencies met, awaiting scheduling. |
| `Executing` | Active computation or communication. |
| `Zombie` | Completed, awaiting resource cleanup. |

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:70-77]()

## Scheduling Policies

SimAI provides multi-level scheduling control:

### SchedulingPolicy (Basic)
- `FIFO`: First-In-First-Out.
- `LIFO`: Last-In-First-Out.
- `HIGHEST`: Priority-based.

### IntraDimensionScheduling
Controls ordering within a parallelism dimension (e.g., `SmallestFirst` or `LessRemainingPhaseFirst`).

### InterDimensionScheduling
Controls ordering across dimensions (e.g., `RoundRobin` or `OnlineGreedy`).

**Sources:** [astra-sim-alibabacloud/astra-sim/system/Common.hh:47-60]()