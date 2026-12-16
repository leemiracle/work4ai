<!-- source: DeepWiki mcp.deepwiki.com · repo astra-sim/astra-sim · page 3 Simulation Backends · fetched 2026-11-22 -->

# Simulation Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [astra-sim/common/AstraComputeAPI.cc](astra-sim/common/AstraComputeAPI.cc)
- [astra-sim/common/AstraComputeAPI.hh](astra-sim/common/AstraComputeAPI.hh)
- [astra-sim/common/AstraRemoteMemoryAPI.hh](astra-sim/common/AstraRemoteMemoryAPI.hh)
- [astra-sim/common/AstraSimDataAPI.hh](astra-sim/common/AstraSimDataAPI.hh)

</details>



ASTRA-sim employs a pluggable backend architecture that separates the simulation of different system components (network, memory, compute) from the core simulation logic. This design allows users to swap between different simulation models for each component without modifying the core ASTRA-sim codebase, enabling trade-offs between simulation fidelity and performance.

The backend architecture consists of three primary categories:
- **Network Backends**: Simulate communication infrastructure between nodes.
- **Memory Backends**: Model remote memory access patterns and latency.
- **Compute Backends**: Abstract compute kernel execution and timing.

Each backend type implements a well-defined API interface that the ASTRA-sim core interacts with. The specific backend implementations are provided as external git submodules, making it straightforward to add new backend variants.

For information about how these backends interact with the overall system architecture, see [System Architecture](#2). For details about collective communication patterns implemented using network backends, see [Collective Communication](#2.3).

## Backend Architecture Overview

**Diagram: Pluggable Backend Architecture**

```mermaid
graph TB
    subgraph "ASTRA-sim Core"
        Sys["Sys Engine"]
        Workload["Workload Layer"]
        CollComm["Collective Communication"]
    end
    
    subgraph "Backend API Interfaces"
        NetAPI["AstraNetworkAPI"]
        MemAPI["AstraRemoteMemoryAPI"]
        CompAPI["AstraComputeAPI"]
    end
    
    subgraph "Network Backend Implementations"
        AnalyticalNet["Analytical<br/>Congestion Aware/Unaware"]
        NS3["NS-3<br/>Discrete Event Simulation"]
        Garnet["Garnet/gem5<br/>Cycle-Accurate"]
        HTSim["HTSim<br/>Broadcom"]
    end
    
    subgraph "Memory Backend Implementations"
        AnalyticalMem["AnalyticalRemoteMemory"]
    end
    
    subgraph "Compute Backend Implementations"
        CompModels["AstraComputeAPI Implementation"]
    end
    
    Sys --> NetAPI
    Sys --> MemAPI
    Sys --> CompAPI
    
    NetAPI -.implements.- AnalyticalNet
    NetAPI -.implements.- NS3
    NetAPI -.implements.- Garnet
    NetAPI -.implements.- HTSim
    
    MemAPI -.implements.- AnalyticalMem
    CompAPI -.implements.- CompModels
```

Sources: [.gitmodules:1-22](), [astra-sim/common/AstraComputeAPI.hh:42-58](), [astra-sim/common/AstraRemoteMemoryAPI.hh:16-22]()

## Backend Comparison

The following table summarizes the available backend implementations and their characteristics:

| Backend Type | Implementation | Simulation Speed | Fidelity | Primary Use Case |
|--------------|---------------|------------------|----------|------------------|
| Network | Analytical (Congestion Unaware) | Very Fast | Low | Parameter sweeps, early exploration |
| Network | Analytical (Congestion Aware) | Fast | Medium | Moderate-scale studies with contention |
| Network | NS-3 | Medium | Medium-High | Realistic network protocols and behavior |
| Network | Garnet/gem5 | Slow | Very High | Cycle-accurate hardware design studies |
| Network | HTSim | Medium | Medium-High | High-speed transport simulation |
| Memory | Analytical | Fast | Medium | Remote memory access patterns |
| Compute | API-defined | Varies | Varies | Custom kernel timing models (e.g., LLM) |

Sources: [.gitmodules:4-6](), [.gitmodules:7-9](), [.gitmodules:16-18](), [.gitmodules:19-21]()

## Backend API Interfaces

Each backend category defines an abstract API interface that concrete implementations must satisfy. This abstraction enables the pluggable architecture.

**Diagram: Backend API Contract**

```mermaid
classDiagram
    class AstraNetworkAPI {
        <<interface>>
        +sim_send() int
        +sim_recv() int
        +sim_schedule() void
        +sim_get_time() timespec_t
    }
    
    class AstraRemoteMemoryAPI {
        <<interface>>
        +set_sys(int id, Sys* sys) void
        +issue(uint64_t tensor_size, WorkloadLayerHandlerData* wlhd) void
    }
    
    class AstraComputeAPI {
        <<interface>>
        +get_static_runtime(ComputeKernel &kernel) timespec_t
        +simulate(ComputeKernel &kernel, Sys *sys, void (*msg_handler)(void*), ComputeKernelSimulationMetaData* arg) void
    }
    
    class Sys {
        +AstraNetworkAPI* ni
        +AstraRemoteMemoryAPI* remote_mem
        +AstraComputeAPI* compute_api
    }
    
    Sys --> AstraNetworkAPI
    Sys --> AstraRemoteMemoryAPI
    Sys --> AstraComputeAPI
```

The `AstraComputeAPI` allows for both blocking timing queries via `get_static_runtime` and asynchronous simulation via `simulate` [astra-sim/common/AstraComputeAPI.hh:46-55](). The `AstraRemoteMemoryAPI` provides an `issue` method to model memory traffic [astra-sim/common/AstraRemoteMemoryAPI.hh:20-21]().

For details, see [Backend API Interfaces](#3.1).

Sources: [astra-sim/common/AstraComputeAPI.hh:42-58](), [astra-sim/common/AstraRemoteMemoryAPI.hh:16-22]()

## Network Backends

ASTRA-sim provides several network backend implementations with varying levels of simulation fidelity.

### Analytical Network Backends
The analytical network backends provide simplified models of network behavior without detailed packet-level simulation. They support both congestion-aware and congestion-unaware variants.
For details, see [Analytical Network Backend](#3.2).

Sources: [.gitmodules:4-6]()

### NS-3 Network Backend
The NS-3 backend integrates ASTRA-sim with the NS-3 discrete-event network simulator, providing detailed packet-level simulation and realistic protocol modeling.
For details, see [NS-3 Network Backend](#3.3).

Sources: [.gitmodules:16-18]()

### Garnet/gem5 Network Backend
The Garnet backend provides cycle-accurate network simulation by integrating with gem5's Garnet network-on-chip simulator.
For details, see [Garnet/gem5 Network Backend](#3.4).

Sources: [.gitmodules:1-2]()

## Memory and Compute Backends

### Remote Memory Backend
The `AstraRemoteMemoryAPI` interface allows modeling of remote memory accesses. The primary implementation is an analytical memory backend that models latency and bandwidth for memory operations [astra-sim/common/AstraRemoteMemoryAPI.hh:20-21]().

### Compute Backend
The `AstraComputeAPI` provides an abstraction for modeling compute kernel execution. It includes specialized support for LLM kernels such as RMSNorm, Attention, and MLP through the `ComputeKernel` class [astra-sim/common/AstraComputeAPI.cc:10-29](). These kernels can be simulated using different phases including prefill and token generation [astra-sim/common/AstraComputeAPI.hh:19-20]().

For details, see [Memory and Compute Backends](#3.5).

Sources: [astra-sim/common/AstraComputeAPI.hh:19-37](), [astra-sim/common/AstraComputeAPI.cc:10-29](), [astra-sim/common/AstraRemoteMemoryAPI.hh:16-22]()

## Backend Submodule Organization

ASTRA-sim uses git submodules to manage backend implementations, allowing independent development of each component.

**Diagram: Submodule Structure**

```mermaid
graph TB
    AstraSim["astra-sim<br/>(main repository)"]
    
    subgraph "extern/network_backend"
        Analytical["analytical/<br/>astra-network-analytical"]
        NS3Backend["ns-3/<br/>astra-network-ns3"]
        HTSim["csg-htsim/<br/>Broadcom HTSim"]
    end
    
    subgraph "extern/remote_memory_backend"
        AnalyticalMem["analytical/<br/>astra-memory-analytical"]
    end
    
    subgraph "extern/graph_frontend"
        Chakra["chakra/<br/>Execution Trace Parser"]
    end
    
    AstraSim --> Analytical
    AstraSim --> NS3Backend
    AstraSim --> HTSim
    AstraSim --> AnalyticalMem
    AstraSim --> Chakra
```

Sources: [.gitmodules:1-22]()

---

