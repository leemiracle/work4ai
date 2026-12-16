<!-- source: DeepWiki mcp.deepwiki.com · repo aliyun/SimAI · page 4 Usage Scenarios · fetched 2026-11-19 -->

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

