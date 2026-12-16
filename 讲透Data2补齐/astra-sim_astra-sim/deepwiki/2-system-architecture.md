<!-- source: DeepWiki mcp.deepwiki.com · repo astra-sim/astra-sim · page 2 System Architecture · fetched 2026-11-22 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [astra-sim/common/Common.hh](astra-sim/common/Common.hh)
- [astra-sim/system/Common.hh](astra-sim/system/Common.hh)
- [astra-sim/system/Sys.cc](astra-sim/system/Sys.cc)
- [astra-sim/system/Sys.hh](astra-sim/system/Sys.hh)
- [astra-sim/system/astraccl/CollectiveImpl.hh](astra-sim/system/astraccl/CollectiveImpl.hh)
- [astra-sim/system/astraccl/native_collectives/logical_topology/GeneralComplexTopology.cc](astra-sim/system/astraccl/native_collectives/logical_topology/GeneralComplexTopology.cc)
- [astra-sim/system/astraccl/native_collectives/logical_topology/LogicalTopology.hh](astra-sim/system/astraccl/native_collectives/logical_topology/LogicalTopology.hh)

</details>



## Purpose and Scope

This document provides an overview of the ASTRA-sim system architecture, detailing the core components and their interactions. It describes the high-level design of the simulator focusing on the primary layers, their responsibilities, and communication mechanisms. For detailed information about specific network backends, see [Simulation Backends](#3), and for the workload representation system, see [Workload Representation](#6).

## Overview

ASTRA-sim is a distributed deep learning training simulator organized into three primary layers with clear separation of concerns. The architecture enables independent exploration of workload characteristics, system configurations, and network simulation approaches.

### Three-Layer Architecture

```mermaid
graph TB
    subgraph WorkloadLayer["Workload Layer"]
        Workload["Workload"]
        ETFeeder["ETFeeder"]
        HardwareResource["HardwareResource"]
        Statistics["Statistics"]
        LocalMemUsageTracker["LocalMemUsageTracker"]
        
        Workload --> ETFeeder
        Workload --> HardwareResource
        Workload --> Statistics
        Workload --> LocalMemUsageTracker
    end
    
    subgraph SystemLayer["System Layer (Sys)"]
        Sys["Sys<br/>(Simulation Engine)"]
        SchedulerUnit["SchedulerUnit"]
        QueueLevels["QueueLevels"]
        MemBus["MemBus"]
        CollectiveImplLookup["CollectiveImplLookup"]
        LogicalTopology["LogicalTopology"]
        OfflineGreedy["OfflineGreedy"]
        
        Sys --> SchedulerUnit
        Sys --> QueueLevels
        Sys --> MemBus
        Sys --> CollectiveImplLookup
        Sys --> LogicalTopology
        Sys --> OfflineGreedy
    end
    
    subgraph BackendLayer["Backend Layer (Pluggable)"]
        AstraNetworkAPI["AstraNetworkAPI"]
        AstraRemoteMemoryAPI["AstraRemoteMemoryAPI"]
        AstraComputeAPI["AstraComputeAPI"]
    end
    
    Workload --> Sys
    Sys --> AstraNetworkAPI
    Sys --> AstraRemoteMemoryAPI
    Sys --> AstraComputeAPI
```

**Workload Layer** ([astra-sim/workload/Workload.hh:29-114]()): Parses Chakra execution traces and drives simulation by issuing compute, communication, and memory operations. Manages hardware resource allocation and tracks statistics. For details, see [Workload Layer](#2.2).

**System Layer** ([astra-sim/system/Sys.hh:34-333]()): Central simulation engine coordinating event management, collective communication, stream scheduling, and memory bus modeling. Each NPU in the simulated cluster has one `Sys` instance. For details, see [System Layer](#2.1).

**Backend Layer** ([astra-sim/common/AstraNetworkAPI.hh:11-37](), [astra-sim/common/AstraRemoteMemoryAPI.hh:11-28]()): Pluggable interfaces allowing different network simulation backends (analytical, NS-3, Garnet) and memory models without modifying core logic. For details, see [Simulation Backends](#3).

Sources: [astra-sim/system/Sys.hh:34-333](), [astra-sim/workload/Workload.hh:29-114](), [astra-sim/system/Sys.cc:140-264]()

## System Layer (Sys)

The `Sys` class ([astra-sim/system/Sys.hh:34-333]()) is the central simulation engine coordinating all simulation activities. Each NPU in the distributed training cluster has its own `Sys` instance stored in `Sys::all_sys` ([astra-sim/system/Sys.cc:42]()).

### Core Components and Responsibilities

```mermaid
classDiagram
    class Sys {
        +int id
        +Workload* workload
        +AstraNetworkAPI* comm_NI
        +AstraRemoteMemoryAPI* remote_mem
        +SchedulerUnit* scheduler_unit
        +QueueLevels* vLevels
        +OfflineGreedy* offline_greedy
        +MemBus* memBus
        +CollectiveImplLookup* collective_impl_lookup
        +map~string,LogicalTopology*~ logical_topologies
        +map~Tick,list~tuple~~ event_queue
        +vector~int~ physical_dims
        +vector~int~ queues_per_dim
        
        +register_event(callable, event, callData, delta_cycles)
        +call_events()
        +handleEvent(arg)
        +generate_all_reduce(size, involved_dims, comm_group, priority, node_id)
        +generate_all_to_all(size, involved_dims, comm_group, priority, node_id)
        +generate_all_gather(size, involved_dims, comm_group, priority, node_id)
        +generate_reduce_scatter(size, involved_dims, comm_group, priority, node_id)
        +generate_collective(size, topology, implementation, dims, type, priority, comm_group)
        +front_end_sim_send(delay, buffer, count, type, dst, tag, request, send_type, handler, arg)
        +front_end_sim_recv(delay, buffer, count, type, src, tag, request, recv_type, handler, arg)
    }
    
    class SchedulerUnit {
        +Sys* sys
        +int max_running_streams
        +int ready_list_threshold
        +int queue_threshold
        +map~int,int~ running_streams
        +map~int,list~BaseStream*~::iterator~ stream_pointer
        +vector~Tick~ latency_per_dimension
        +vector~double~ total_chunks_per_dimension
        
        +notify_stream_added(vnet)
        +notify_stream_removed(vnet, running_time)
        +notify_stream_added_into_ready_list()
    }
    
    Sys --> SchedulerUnit
    Sys --> Workload
    Sys --> QueueLevels
    Sys --> MemBus
    Sys --> CollectiveImplLookup
    Sys --> LogicalTopology
```

**Sys Component Mapping** ([astra-sim/system/Sys.cc:140-264]()):

| Component | Type | Purpose |
|-----------|------|---------|
| `workload` | `Workload*` | Drives simulation by issuing operations from execution trace |
| `comm_NI` | `AstraNetworkAPI*` | Interface to network simulation backend |
| `remote_mem` | `AstraRemoteMemoryAPI*` | Interface to remote memory simulation |
| `scheduler_unit` | `SchedulerUnit*` | Manages stream scheduling and queue allocation |
| `vLevels` | `QueueLevels*` | Tracks available queues per dimension |
| `memBus` | `MemBus*` | Models memory bus contention |
| `collective_impl_lookup` | `CollectiveImplLookup*` | Selects collective algorithms |
| `logical_topologies` | `map<string, LogicalTopology*>` | Network topology per collective type |
| `event_queue` | `map<Tick, list<tuple<...>>>` | Discrete event queue |
| `offline_greedy` | `OfflineGreedy*` | Inter-dimension scheduling optimizer |

For details, see [System Layer](#2.1).

Sources: [astra-sim/system/Sys.hh:34-333](), [astra-sim/system/Sys.cc:140-264](), [astra-sim/system/Sys.cc:45-72]()

### Event-Driven Simulation Model

ASTRA-sim implements discrete event simulation through `Sys::event_queue` ([astra-sim/system/Sys.hh:288]()). Events are scheduled at future ticks and processed when simulation time advances.

**Event Types** ([astra-sim/system/Common.hh:94-115]()):

| EventType | Purpose |
|-----------|---------|
| `CallEvents` | Process all events at current tick |
| `CompFinished` | Computation operation completed |
| `MemLoadFinished` / `MemStoreFinished` | Memory operation completed |
| `PacketReceived` | Network packet arrived |
| `CollectiveCommunicationFinished` | Collective operation completed |

For details, see [System Layer](#2.1).

Sources: [astra-sim/system/Sys.cc:461-509](), [astra-sim/system/Sys.cc:511-558](), [astra-sim/system/Common.hh:94-115]()

## Collective Communication

The System Layer generates collective communication operations by decomposing them into streams, phases, and network primitives. It supports native algorithms like Ring and Double Binary Tree, as well as custom collectives defined via Chakra execution traces.

### Algorithm Selection and Topologies

The selection of a collective algorithm is managed by `CollectiveImplLookup` ([astra-sim/system/astraccl/CollectiveImplLookup.hh]()), which chooses between native implementations or custom ET-based algorithms. Topologies are managed through the `LogicalTopology` abstraction ([astra-sim/system/astraccl/native_collectives/logical_topology/LogicalTopology.hh:15-26]()).

**Collective Types** ([astra-sim/system/Common.hh:43-50]()):
- `Reduce_Scatter`
- `All_Gather`
- `All_Reduce`
- `All_to_All`

**Algorithm Implementations** ([astra-sim/system/astraccl/CollectiveImpl.hh:15-28]()):
- `Ring`, `DoubleBinaryTree`, `HalvingDoubling`, `Direct`, `CustomCollectiveImpl`.

For details, see [Collective Communication](#2.3).

Sources: [astra-sim/system/Sys.cc:575-661](), [astra-sim/system/astraccl/CollectiveImpl.hh:15-28](), [astra-sim/system/astraccl/native_collectives/logical_topology/GeneralComplexTopology.cc:19-74]()

## Workload Layer

The `Workload` class drives simulation by parsing Chakra execution traces and issuing operations to the System Layer. It manages hardware resources, tracks statistics, and handles operation completion callbacks.

**Key Components**:
- `ETFeeder`: Interface to Chakra traces.
- `HardwareResource`: Tracks CPU/GPU/Comm resource availability.
- `Statistics`: Records performance metrics.

For details, see [Workload Layer](#2.2).

Sources: [astra-sim/workload/Workload.hh:29-114](), [astra-sim/workload/Workload.cc:28-99]()

## Common Definitions and Types

ASTRA-sim uses a set of shared enumerations and types to maintain consistency across the Workload, System, and Backend layers. These include `ComType` for collective operations, `SchedulingPolicy` for stream management, and `EventType` for the simulation engine.

For details, see [Common Definitions and Types](#2.4).

Sources: [astra-sim/system/Common.hh:1-120]()

## Summary

ASTRA-sim's architecture is structured around three main layers:

1. **Workload Layer**: Handles workload representation and execution via Chakra traces.
2. **System Layer**: Core coordinator managing events, collectives, and scheduling.
3. **Backend Layer**: Pluggable interfaces for network and memory simulation.

This modular design allows researchers to explore different aspects of distributed deep learning systems independently.

Sources: [astra-sim/system/Sys.hh:34-333](), [astra-sim/workload/Workload.hh:29-114](), [astra-sim/system/Common.hh:1-120]()

---

