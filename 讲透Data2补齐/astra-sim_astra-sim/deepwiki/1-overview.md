<!-- source: DeepWiki mcp.deepwiki.com · repo astra-sim/astra-sim · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [build/astra_ns3/build.sh](build/astra_ns3/build.sh)
- [docs/images/astrasim_overview_codesign.png](docs/images/astrasim_overview_codesign.png)

</details>



## Purpose and Scope

ASTRA-sim is a distributed AI system simulator that models the end-to-end execution of distributed machine learning workloads across compute, memory, and network resources [README.md:1-3](). It provides a multi-fidelity simulation environment to aid in the design and deployment of next-generation distributed AI systems by enabling plug-and-play of external components for different parts of the stack [README.md:2-2]().

ASTRA-sim simulates:
- **Workload execution**: Processing computation and communication operations from MLCommons Chakra execution traces [README.md:13-13]().
- **Collective communication**: Modeling distributed communication patterns (AllReduce, AllGather, etc.) across various topologies.
- **Network simulation**: Pluggable network backends including analytical models, NS-3, and Garnet [README.md:6-7]().
- **Memory and compute modeling**: Local and remote memory access patterns and roofline performance modeling.

**Sources**: [README.md:1-31](), [build/astra_ns3/build.sh:6-18]()

---

## System Architecture

ASTRA-sim is organized into three primary layers that interact through well-defined interfaces. The core simulation logic resides in the `Sys` class, while the `Workload` class drives the execution based on input traces.

**Title**: ASTRA-sim Layered Architecture and Core Classes

```mermaid
graph TB
    subgraph "Configuration & Input"
        WorkloadConfig["Workload Configuration<br/>(Chakra .et files)"]
        SystemConfig["System Configuration<br/>(JSON files)"]
        NetworkConfig["Network Configuration<br/>(Backend-specific)"]
    end
    
    subgraph "Workload Layer"
        Workload["Workload class<br/>astra-sim/workload/Workload"]
        ETFeeder["ETFeeder<br/>extern/graph_frontend/chakra"]
        HWResource["HardwareResource<br/>Track CPU/GPU/Comm ops"]
        Statistics["Statistics<br/>Timing & utilization"]
    end
    
    subgraph "System Layer"
        Sys["Sys class<br/>astra-sim/system/Sys"]
        SchedulerUnit["SchedulerUnit<br/>Stream scheduling"]
        MemBus["MemBus<br/>Memory bus modeling"]
        QueueLevels["QueueLevels<br/>Queue management"]
    end
    
    subgraph "Collective Communication Layer"
        DataSet["DataSet<br/>Collection of streams"]
        StreamBaseline["StreamBaseline<br/>Execution unit"]
        CollectivePhase["CollectivePhase<br/>Per-dimension phase"]
        LogicalTopology["LogicalTopology<br/>Network topology"]
        CollectiveImpl["CollectiveImpl<br/>Ring/Tree/Custom"]
    end
    
    subgraph "Backend Interfaces"
        AstraNetAPI["AstraNetworkAPI"]
        AstraMemAPI["AstraRemoteMemoryAPI"]
        AstraCompAPI["AstraComputeAPI"]
    end
    
    subgraph "Backend Implementations"
        AnalyticalNet["Analytical Backend<br/>extern/network_backend/analytical"]
        NS3Net["NS-3 Backend<br/>extern/network_backend/ns-3"]
        HTSimNet["HTSim Backend<br/>extern/network_backend/csg-htsim"]
    end
    
    WorkloadConfig --> Workload
    SystemConfig --> Sys
    NetworkConfig --> AstraNetAPI
    
    Workload --> ETFeeder
    Workload --> Sys
    
    Sys --> SchedulerUnit
    Sys --> MemBus
    Sys --> AstraNetAPI
    Sys --> AstraMemAPI
    
    Sys --> DataSet
    DataSet --> StreamBaseline
    StreamBaseline --> CollectivePhase
    CollectivePhase --> CollectiveImpl
    
    AstraNetAPI -.implements.- AnalyticalNet
    AstraNetAPI -.implements.- NS3Net
    AstraNetAPI -.implements.- HTSimNet
```

**Sources**: [README.md:5-13](), [.gitmodules:1-22](), [build/astra_ns3/build.sh:11-13]()

---

## Core Simulation Layers

### Workload Layer
The workload layer drives simulation execution by parsing Chakra execution traces and issuing operations to the system layer. The `Workload` class manages dependency resolution and hardware resource tracking.

| Component | Purpose |
|-----------|---------|
| `Workload` | Main workload driver, issues operations to the System layer. |
| `ETFeeder` | Parses Chakra execution traces (protobuf format). |
| `HardwareResource` | Tracks available compute and communication resources on the NPU. |
| `Statistics` | Collects per-operation metrics and overall simulation timing. |

**Sources**: [README.md:13-13](), [build/astra_ns3/build.sh:11-13]()

### System Layer
The system layer serves as the central orchestration engine. The `Sys` class manages event scheduling, collective communication generation, and coordination with backend APIs.

| Component | Purpose |
|-----------|---------|
| `Sys` | Central simulation engine coordinating all sub-components. |
| `SchedulerUnit` | Manages stream scheduling policies (FIFO, LIFO, etc.). |
| `MemBus` | Models memory bus contention and local memory access. |
| `QueueLevels` | Manages multi-level queues for communication and computation. |

**Sources**: [README.md:2-2](), [README.md:7-7]()

### Collective Communication Layer
The collective communication layer handles distributed communication patterns. Collectives are decomposed into phases executed across network dimensions.

| Component | Purpose |
|-----------|---------|
| `DataSet` | A collection of communication streams representing a single collective. |
| `StreamBaseline` | The basic execution unit for a communication phase. |
| `CollectiveImpl` | Algorithm implementations (e.g., Ring, DoubleBinaryTree). |
| `LogicalTopology` | Abstraction for mapping ranks to physical or logical network layouts. |

**Sources**: [README.md:2-2]()

---

## Event-Driven Execution Model

ASTRA-sim uses a discrete-event simulation model where operations are scheduled as events in a priority queue. The simulation advances by processing events in chronological order.

**Title**: Event-Driven Simulation Flow with Code Entities

```mermaid
sequenceDiagram
    participant main["main()<br/>(Backend Executable)"]
    participant Sys["Sys::Sys()"]
    participant Workload["Workload::fire()"]
    participant ETF["ETFeeder::get_dependency_free_nodes()"]
    participant NetAPI["AstraNetworkAPI::sim_send()"]
    participant EventQ["event_queue<br/>(std::map)"]
    
    main->>Sys: Create Sys instances (per NPU)
    Sys->>Workload: Initialize Workload
    main->>Workload: fire() - Start simulation
    
    loop Simulation Loop
        Workload->>ETF: get_dependency_free_nodes()
        ETF-->>Workload: List of ready Chakra nodes
        
        alt COMP_NODE
            Workload->>Sys: register_event(EventType::General)
            Sys->>EventQ: Schedule at tick + compute_delay
        else COMM_COLL_NODE
            Workload->>Sys: generate_collective()
            Sys->>NetAPI: sim_send/sim_recv
            NetAPI->>EventQ: Schedule completion callback
        end
        
        EventQ->>EventQ: Advance simulation time
        EventQ->>Workload: handleEvent(callback)
        Workload->>ETF: finish_node(node_id)
    end
    
    Workload->>main: sim_notify_finished()
```

**Sources**: [README.md:13-13](), [build/astra_ns3/build.sh:15-18]()

---

## Key Abstractions and Interfaces

### Backend API Interfaces
ASTRA-sim defines abstract interfaces that allow pluggable implementations for different simulation backends. This modularity allows researchers to swap network models (e.g., switching from an analytical model to NS-3) without changing the workload or system logic.

| Interface | Purpose |
|-----------|---------|
| `AstraNetworkAPI` | Interface for network simulation (send, receive, and timing). |
| `AstraRemoteMemoryAPI` | Interface for modeling remote memory access latencies. |
| `AstraComputeAPI` | Interface for modeling compute kernel execution time. |

**Sources**: [README.md:2-2](), [.gitmodules:4-21]()

### External Submodules
ASTRA-sim relies on several external repositories for its backends and frontend:
- **Chakra**: Used for parsing execution traces [build/astra_ns3/build.sh:12-13]().
- **Analytical Backend**: Fast, formula-based network modeling [.gitmodules:4-6]().
- **NS-3 Backend**: High-fidelity discrete-event network simulation [.gitmodules:16-18]().
- **Remote Memory Analytical**: Models remote memory bandwidth and latency [.gitmodules:7-9]().

**Sources**: [.gitmodules:1-22](), [build/astra_ns3/build.sh:7-7]()

---

## Configuration and Workload Input

ASTRA-sim requires three primary categories of configuration:

1.  **Workload Input**: Chakra Execution Traces (`.et` files) representing the ML model's data flow graph [README.md:13-13]().
2.  **System Configuration**: JSON files defining NPU parameters such as peak performance, memory bandwidth, and scheduling policies.
3.  **Network Configuration**: Backend-specific files (e.g., YAML for analytical, custom formats for NS-3) describing the network topology and link characteristics.

**Sources**: [README.md:2-13](), [build/astra_ns3/build.sh:11-13]()

---

