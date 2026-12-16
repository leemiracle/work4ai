<!-- source: DeepWiki mcp.deepwiki.com · repo aliyun/SimAI · page 10 External Integrations · fetched 2026-11-19 -->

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

