# Page: Overview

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

# Page: System Architecture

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

# Page: System Layer

# System Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim/system/AstraSimDataAPI.hh](astra-sim/system/AstraSimDataAPI.hh)
- [astra-sim/system/BaseStream.cc](astra-sim/system/BaseStream.cc)
- [astra-sim/system/BaseStream.hh](astra-sim/system/BaseStream.hh)
- [astra-sim/system/BasicEventHandlerData.hh](astra-sim/system/BasicEventHandlerData.hh)
- [astra-sim/system/CallData.hh](astra-sim/system/CallData.hh)
- [astra-sim/system/Callable.hh](astra-sim/system/Callable.hh)
- [astra-sim/system/CollectivePhase.cc](astra-sim/system/CollectivePhase.cc)
- [astra-sim/system/CommunicatorGroup.cc](astra-sim/system/CommunicatorGroup.cc)
- [astra-sim/system/CommunicatorGroup.hh](astra-sim/system/CommunicatorGroup.hh)
- [astra-sim/system/DataSet.cc](astra-sim/system/DataSet.cc)
- [astra-sim/system/DataSet.hh](astra-sim/system/DataSet.hh)
- [astra-sim/system/IntData.hh](astra-sim/system/IntData.hh)
- [astra-sim/system/LogGP.cc](astra-sim/system/LogGP.cc)
- [astra-sim/system/LogGP.hh](astra-sim/system/LogGP.hh)
- [astra-sim/system/MemBus.cc](astra-sim/system/MemBus.cc)
- [astra-sim/system/MemBus.hh](astra-sim/system/MemBus.hh)
- [astra-sim/system/MyPacket.cc](astra-sim/system/MyPacket.cc)
- [astra-sim/system/PacketBundle.cc](astra-sim/system/PacketBundle.cc)
- [astra-sim/system/PacketBundle.hh](astra-sim/system/PacketBundle.hh)
- [astra-sim/system/QueueLevelHandler.cc](astra-sim/system/QueueLevelHandler.cc)
- [astra-sim/system/QueueLevelHandler.hh](astra-sim/system/QueueLevelHandler.hh)
- [astra-sim/system/QueueLevels.cc](astra-sim/system/QueueLevels.cc)
- [astra-sim/system/QueueLevels.hh](astra-sim/system/QueueLevels.hh)
- [astra-sim/system/RecvPacketEventHandlerData.cc](astra-sim/system/RecvPacketEventHandlerData.cc)
- [astra-sim/system/RecvPacketEventHandlerData.hh](astra-sim/system/RecvPacketEventHandlerData.hh)
- [astra-sim/system/RendezvousRecvData.cc](astra-sim/system/RendezvousRecvData.cc)
- [astra-sim/system/RendezvousSendData.cc](astra-sim/system/RendezvousSendData.cc)
- [astra-sim/system/Roofline.cc](astra-sim/system/Roofline.cc)
- [astra-sim/system/Roofline.hh](astra-sim/system/Roofline.hh)
- [astra-sim/system/SimRecvCaller.cc](astra-sim/system/SimRecvCaller.cc)
- [astra-sim/system/SimSendCaller.cc](astra-sim/system/SimSendCaller.cc)
- [astra-sim/system/StreamBaseline.cc](astra-sim/system/StreamBaseline.cc)
- [astra-sim/system/Sys.cc](astra-sim/system/Sys.cc)
- [astra-sim/system/Sys.hh](astra-sim/system/Sys.hh)
- [astra-sim/system/Usage.cc](astra-sim/system/Usage.cc)
- [astra-sim/system/Usage.hh](astra-sim/system/Usage.hh)
- [astra-sim/system/UsageTracker.cc](astra-sim/system/UsageTracker.cc)
- [astra-sim/system/UsageTracker.hh](astra-sim/system/UsageTracker.hh)
- [astra-sim/system/WorkloadLayerHandlerData.hh](astra-sim/system/WorkloadLayerHandlerData.hh)

</details>



The System Layer is the core orchestration component of ASTRA-sim, implemented primarily through the `Sys` class. It acts as the central simulation engine that manages the event queue, coordinates between the Workload Layer and backend APIs, handles stream scheduling, models the memory bus, and generates collective communication operations. Each NPU in the simulation has its own `Sys` instance that operates independently while coordinating through the network backend.

This page focuses on the `Sys` class architecture and its core responsibilities. For information about the Workload Layer, see page 2.2. For collective communication algorithm implementations, see page 2.3.

## Sys Class Architecture

The `Sys` class is the central simulation engine that coordinates all simulation activities for a single NPU. Each NPU in the distributed system has its own `Sys` instance, and all instances are tracked in the static `Sys::all_sys` vector [astra-sim/system/Sys.cc:42]().

### Core Components and Relationships

The diagram below shows the main components contained within a `Sys` instance and their relationships:

```mermaid
graph TB
    Sys["Sys<br/>(Central Engine)"]
    
    subgraph "Internal Components"
        Workload["Workload*<br/>workload"]
        SchedulerUnit["Sys::SchedulerUnit*<br/>scheduler_unit"]
        QueueLevels["QueueLevels*<br/>vLevels"]
        MemBus["MemBus*<br/>memBus"]
        OfflineGreedy["OfflineGreedy*<br/>offline_greedy"]
        CollectiveImplLookup["CollectiveImplLookup*<br/>collective_impl_lookup"]
        Roofline["Roofline*<br/>roofline"]
    end
    
    subgraph "Backend APIs"
        AstraNetworkAPI["AstraNetworkAPI*<br/>comm_NI"]
        AstraRemoteMemoryAPI["AstraRemoteMemoryAPI*<br/>remote_mem"]
    end
    
    subgraph "Data Structures"
        event_queue["map&lt;Tick, list&lt;tuple&gt;&gt;<br/>event_queue"]
        active_Streams["map&lt;int, list&lt;BaseStream*&gt;&gt;<br/>active_Streams"]
        logical_topologies["map&lt;string, LogicalTopology*&gt;<br/>logical_topologies"]
        ready_list["list&lt;BaseStream*&gt;<br/>ready_list"]
    end
    
    Sys --> Workload
    Sys --> SchedulerUnit
    Sys --> QueueLevels
    Sys --> MemBus
    Sys --> OfflineGreedy
    Sys --> CollectiveImplLookup
    Sys --> Roofline
    Sys --> AstraNetworkAPI
    Sys --> AstraRemoteMemoryAPI
    Sys --> event_queue
    Sys --> active_Streams
    Sys --> logical_topologies
    Sys --> ready_list
```

**Key Member Variables:**

| Member Variable | Type | Purpose |
|----------------|------|---------|
| `id` | `int` | Unique identifier for this NPU [astra-sim/system/Sys.hh:223]() |
| `workload` | `Workload*` | Pointer to workload manager for this NPU [astra-sim/system/Sys.hh:211]() |
| `comm_NI` | `AstraNetworkAPI*` | Network backend interface [astra-sim/system/Sys.hh:220]() |
| `remote_mem` | `AstraRemoteMemoryAPI*` | Remote memory backend interface [astra-sim/system/Sys.hh:218]() |
| `scheduler_unit` | `SchedulerUnit*` | Manages stream scheduling [astra-sim/system/Sys.hh:221]() |
| `memBus` | `MemBus*` | Models on-chip memory bus [astra-sim/system/Sys.hh:230]() |
| `event_queue` | `std::map<Tick, std::list<std::tuple<...>>>` | Event queue indexed by simulation tick [astra-sim/system/Sys.hh:328]() |
| `active_Streams` | `std::map<int, std::list<BaseStream*>>` | Active streams per queue/vnet [astra-sim/system/Sys.hh:253]() |
| `logical_topologies` | `std::map<std::string, LogicalTopology*>` | Logical topologies for collective operations [astra-sim/system/Sys.hh:241]() |

Sources: [astra-sim/system/Sys.hh:34-333](), [astra-sim/system/Sys.cc:140-264]()

### Constructor and Initialization

The `Sys` constructor initializes all components and establishes connections to backend APIs [astra-sim/system/Sys.cc:140-264]().

```mermaid
sequenceDiagram
    participant Main
    participant Sys
    participant Backends as "Backend APIs"
    participant Components as "Internal Components"
    
    Main->>Sys: new Sys(id, configs, backends, ...)
    Sys->>Backends: remote_mem->set_sys(id, this)
    Sys->>Sys: initialize_sys(system_config)
    Note over Sys: Parse JSON config:<br/>scheduling policy, chunk size,<br/>delays, roofline settings
    Sys->>Components: Create SchedulerUnit, QueueLevels
    Sys->>Components: Create logical topologies<br/>(AllReduce, AllGather, etc.)
    Sys->>Components: Create MemBus, CollectiveImplLookup
    Sys->>Components: Create Workload
    Sys->>Components: Create OfflineGreedy (if needed)
    Sys->>Sys: Add to all_sys vector
```

The initialization process reads a JSON configuration file that specifies parameters like `scheduling-policy`, `peak-perf`, and `local-mem-bw` [astra-sim/system/Sys.cc:312-431]().

Sources: [astra-sim/system/Sys.cc:140-264](), [astra-sim/system/Sys.cc:312-431]()

## Event-Driven Simulation

The `Sys` class implements a discrete-event simulation model where all activities are represented as events scheduled at specific simulation ticks. The event queue (`event_queue`) is the central data structure that drives simulation progress [astra-sim/system/Sys.hh:328]().

### Event Registration and Scheduling

Components register events through `register_event()`, which schedules a callback to be invoked at a future simulation tick [astra-sim/system/Sys.cc:478-509]().

```mermaid
sequenceDiagram
    participant Component as "Component<br/>(Workload, DataSet, etc.)"
    participant Sys as "Sys"
    participant EventQueue as "event_queue<br/>map&lt;Tick, list&lt;tuple&gt;&gt;"
    participant Backend as "comm_NI<br/>(AstraNetworkAPI)"
    
    Component->>Sys: register_event(callable, event, data, delta)
    Sys->>Sys: event_time = boostedTick() + delta
    Sys->>EventQueue: Check if event_time exists
    
    alt First event at this tick
        Sys->>EventQueue: Create new list at event_time
        Sys->>Backend: sim_schedule(delta, handleEvent, data)
        Note over Backend: Backend will call handleEvent<br/>after delta cycles
    end
    
    Sys->>EventQueue: Add (callable, event, data) to list
    Sys->>Sys: pending_events++
```

**Key Functions:**

- `register_event(Callable*, EventType, CallData*, Tick)` - Interface for event registration [astra-sim/system/Sys.cc:478-485]().
- `try_register_event(Callable*, EventType, CallData*, Tick&)` - Internal implementation that handles queue management [astra-sim/system/Sys.cc:487-509]().
- `boostedTick()` - Static method that returns current simulation time by querying the network backend [astra-sim/system/Sys.cc:433-446]().

Sources: [astra-sim/system/Sys.cc:478-509](), [astra-sim/system/Sys.cc:433-446]()

### Event Execution

When simulation time advances, the backend calls `Sys::handleEvent()`, which dispatches events based on their type [astra-sim/system/Sys.cc:461-476]().

```mermaid
flowchart TB
    handleEvent["Sys::handleEvent(void* arg)"]
    
    handleEvent --> CheckType{"EventType?"}
    
    CheckType -->|CallEvents| CallEvents["call_events()<br/>Execute all events at current tick"]
    CheckType -->|NPU_to_MA<br/>MA_to_NPU| MemBusEvent["Memory bus event<br/>call_events()"]
    CheckType -->|RendezvousSend| RendSend["RendezvousSendData*<br/>rsd->send.call()"]
    CheckType -->|RendezvousRecv| RendRecv["RendezvousRecvData*<br/>rrd->recv.call()"]
    CheckType -->|CompFinished<br/>MemLoadFinished<br/>MemStoreFinished| WorkloadNotify["MemEventHandlerData*<br/>workload->call(event, wlhd)"]
    CheckType -->|PacketReceived| PktRecv["RecvPacketEventHandlerData*<br/>Notify workload/owner/algorithm"]
    CheckType -->|PacketSent| PktSent["SendPacketEventHandlerData*<br/>callable->call(PacketSent, wlhd)"]
    
    CallEvents --> ProcessAll["for each (callable, event, data)<br/>in event_queue[tick]"]
    ProcessAll --> InvokeCallback["callable->call(event, data)"]
    ProcessAll --> Cleanup["pending_events--"]
```

The `call_events()` method processes all events scheduled for the current tick [astra-sim/system/Sys.cc:511-558]().

Sources: [astra-sim/system/Sys.cc:461-476](), [astra-sim/system/Sys.cc:511-558]()

## Collective Communication Generation

The `Sys` class provides methods to generate collective communication operations. When the workload encounters a collective communication node, it calls methods like `generate_all_reduce` [astra-sim/system/Sys.cc:575-594]().

### Collective Generation Entry Points

```mermaid
graph TB
    Workload["Workload::issue_coll_comm()"]
    
    Workload -->|"comm_type == ALL_REDUCE"| GenAR["Sys::generate_all_reduce(size, dims, comm_group, priority, node_id)"]
    Workload -->|"comm_type == ALL_GATHER"| GenAG["Sys::generate_all_gather(...)"]
    Workload -->|"comm_type == REDUCE_SCATTER"| GenRS["Sys::generate_reduce_scatter(...)"]
    Workload -->|"comm_type == ALL_TO_ALL"| GenA2A["Sys::generate_all_to_all(...)"]
    
    GenAR --> GenColl["Sys::generate_collective(size, topology, impls, dims, type, priority, comm_group)"]
    GenAG --> GenColl
    GenRS --> GenColl
    GenA2A --> GenColl
    
    GenColl --> DataSet["new DataSet(num_streams)"]
    DataSet --> Streams["StreamBaseline instances"]
```

Each `generate_*` method determines the topology and implementation before calling the central `generate_collective()` [astra-sim/system/Sys.cc:663-930]().

Sources: [astra-sim/system/Sys.cc:575-661](), [astra-sim/system/Sys.cc:663-930]()

### Collective Generation Process

The `generate_collective()` method creates a `DataSet` containing multiple streams for a collective operation [astra-sim/system/Sys.cc:663]().

```mermaid
sequenceDiagram
    participant Sys as "Sys"
    participant CollImplLookup as "collective_impl_lookup<br/>CollectiveImplLookup"
    participant DataSet as "DataSet"
    participant Stream as "StreamBaseline"
    
    Sys->>Sys: determine_chunk_size(size, type)
    Note over Sys: Calculate streams = ceil(size / chunk_size)
    Sys->>DataSet: new DataSet(num_streams)
    
    alt Custom Collective
        Sys->>Sys: generate_collective_phase(...)
        Sys->>Stream: new StreamBaseline(phases, priority)
        Sys->>Sys: insert_into_ready_list(stream)
    else Native Collective
        loop For each chunk
            loop For each dimension
                Sys->>Sys: vLevels->get_next_queue_at_level(dim)
                Sys->>Sys: generate_collective_phase(...)
            end
            Sys->>Stream: new StreamBaseline(phases, priority)
            Sys->>Sys: insert_into_ready_list(stream)
        end
    end
    
    Sys->>DataSet: Return dataset
```

Sources: [astra-sim/system/Sys.cc:663-930](), [astra-sim/system/Sys.cc:1277-1314]()

## SchedulerUnit: Stream Scheduling

The `Sys::SchedulerUnit` class manages the execution of communication streams across multiple network queues (vnets) [astra-sim/system/Sys.hh:38]().

### SchedulerUnit Architecture

```mermaid
graph TB
    SchedulerUnit["Sys::SchedulerUnit"]
    
    subgraph "Per-Queue State"
        running_streams["map&lt;int, int&gt;<br/>running_streams"]
        stream_pointer["map&lt;int, iterator&gt;<br/>stream_pointer"]
    end
    
    subgraph "Per-Dimension Metrics"
        queue_id_to_dimension["map&lt;int, int&gt;<br/>queue_id_to_dimension"]
        latency_per_dimension["vector&lt;Tick&gt;<br/>latency_per_dimension"]
        usage["vector&lt;UsageTracker&gt;<br/>usage"]
    end
    
    SchedulerUnit --> running_streams
    SchedulerUnit --> stream_pointer
    SchedulerUnit --> queue_id_to_dimension
    SchedulerUnit --> usage
```

**Key Responsibilities:**
1. **Admission Control**: Admission via `notify_stream_added(vnet)` [astra-sim/system/Sys.cc:74-87]().
2. **Completion Tracking**: Completion via `notify_stream_removed(vnet, running_time)` [astra-sim/system/Sys.cc:101-128]().
3. **Utilization Tracking**: Uses `UsageTracker` to record activity [astra-sim/system/UsageTracker.cc:18-34]().

Sources: [astra-sim/system/Sys.hh:38-61](), [astra-sim/system/Sys.cc:45-128](), [astra-sim/system/UsageTracker.cc:1-86]()

## MemBus: Memory Bus Modeling

The `MemBus` class models the on-chip memory bus between the NPU and memory adapter (MA) [astra-sim/system/MemBus.hh:15](). It is initialized in `Sys::initialize_sys` using parameters like `inp_L`, `inp_o`, `inp_g`, and `inp_G` [astra-sim/system/Sys.cc:354-379]().

`PacketBundle` objects use the `MemBus` to simulate data movement:
- `PacketBundle::send_to_MA()` calls `sys->memBus->send_from_NPU_to_MA()` [astra-sim/system/PacketBundle.cc:42-45]().
- `PacketBundle::send_to_NPU()` calls `sys->memBus->send_from_MA_to_NPU()` [astra-sim/system/PacketBundle.cc:47-50]().

Sources: [astra-sim/system/Sys.cc:251-252](), [astra-sim/system/PacketBundle.cc:1-73]()

## Backend Coordination

The `Sys` class coordinates with backend APIs for network and memory simulation.

### Network Backend Integration

The `comm_NI` member (type `AstraNetworkAPI*`) provides the interface to the network simulation backend [astra-sim/system/Sys.hh:220]().

**Key Network Operations:**
- `front_end_sim_send()`: High-level send handling [astra-sim/system/Sys.cc:932-981]().
- `sim_send()`: Direct backend send [astra-sim/system/Sys.cc:1028-1077]().
- `sim_schedule()`: Schedules events in the backend [astra-sim/common/AstraNetworkAPI.hh]().

Sources: [astra-sim/system/Sys.cc:932-1127]()

### Memory Backend Integration

The `remote_mem` member (type `AstraRemoteMemoryAPI*`) handles remote memory access simulation [astra-sim/system/Sys.hh:218](). It is linked back to the `Sys` instance via `set_sys(id, this)` [astra-sim/system/Sys.cc:166]().

Sources: [astra-sim/system/Sys.cc:165-166]()

## Key Classes and Methods

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Sys` | Central controller | `register_event()`, `handleEvent()`, `generate_collective()` |
| `Sys::SchedulerUnit` | Stream scheduling | `notify_stream_added()`, `notify_stream_removed()` |
| `DataSet` | Collective tracking | `notify_stream_finished()`, `is_finished()` [astra-sim/system/DataSet.cc:30-49]() |
| `PacketBundle` | Memory grouping | `send_to_MA()`, `send_to_NPU()`, `call()` [astra-sim/system/PacketBundle.cc:52-72]() |
| `UsageTracker` | Metric collection | `increase_usage()`, `decrease_usage()`, `report_percentage()` [astra-sim/system/UsageTracker.cc:55-85]() |

Sources: [astra-sim/system/Sys.hh:34-333](), [astra-sim/system/DataSet.cc:1-58](), [astra-sim/system/PacketBundle.cc:1-73](), [astra-sim/system/UsageTracker.cc:1-86]()

---

# Page: Workload Layer

# Workload Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim/workload/HardwareResource.cc](astra-sim/workload/HardwareResource.cc)
- [astra-sim/workload/HardwareResource.hh](astra-sim/workload/HardwareResource.hh)
- [astra-sim/workload/LocalMemUsageTracker.cc](astra-sim/workload/LocalMemUsageTracker.cc)
- [astra-sim/workload/LocalMemUsageTracker.hh](astra-sim/workload/LocalMemUsageTracker.hh)
- [astra-sim/workload/Statistics.cc](astra-sim/workload/Statistics.cc)
- [astra-sim/workload/Statistics.hh](astra-sim/workload/Statistics.hh)
- [astra-sim/workload/Workload.cc](astra-sim/workload/Workload.cc)
- [astra-sim/workload/Workload.hh](astra-sim/workload/Workload.hh)
- [examples/system/native_collectives/Ring_4chunks.json](examples/system/native_collectives/Ring_4chunks.json)

</details>



## Purpose and Scope

The Workload Layer is responsible for driving the simulation by parsing execution traces, managing operation dependencies, tracking hardware resource availability, and issuing operations to the System Layer. It serves as the primary interface between workload representations (Chakra execution traces) and the simulation engine.

For details on the Chakra trace format and parsing, see [Chakra Graph Frontend](#6.1). For information on how the System Layer processes operations issued by the Workload Layer, see [System Layer](#2.1). For comprehensive statistics collection mechanisms, see [Statistics and Observability](#5).

---

## Core Components

The Workload Layer consists of five primary components that work together to execute traced workloads:

### Workload Class

The `Workload` class is the central orchestrator that coordinates trace parsing, resource management, and operation issuance. It inherits from `Callable` to receive event callbacks from the simulation engine.

**Class Structure**

```mermaid
classDiagram
    class Workload {
        +Sys* sys
        +ETFeeder* et_feeder
        +HardwareResource* hw_resource
        +Statistics* stats
        +LocalMemUsageTracker* local_mem_usage_tracker
        +unordered_map~int,CommunicatorGroup*~ comm_groups
        +unordered_map~int,DataSet*~ collective_comm_wrapper_map
        +bool is_finished
        
        +Workload(sys, et_filename, comm_group_filename)
        +fire()
        +issue_dep_free_nodes()
        +issue(node)
        +call(event, data)
        +report()
    }
    
    class ETFeeder {
        +lookupNode(node_id)
        +getDependancyResolver()
    }
    
    class HardwareResource {
        +is_available(node)
        +occupy(node)
        +release(node)
        +num_in_flight_cpu_ops
        +num_in_flight_gpu_comp_ops
        +num_in_flight_gpu_comm_ops
    }
    
    class Statistics {
        +record_start(node, tick)
        +record_end(node, tick)
        +get_operator_statistics(node_id)
        +post_processing()
        +report()
    }
    
    class LocalMemUsageTracker {
        +recordStart(node, tick)
        +recordEnd(node, tick)
        +buildMemoryTrace()
        +buildMemoryTimeline()
        +getPeakMemUsage()
    }
    
    class Sys {
        +generate_all_reduce()
        +generate_all_gather()
        +register_event()
        +remote_mem
    }
    
    Workload --|> Callable
    Workload --> ETFeeder
    Workload --> HardwareResource
    Workload --> Statistics
    Workload --> LocalMemUsageTracker
    Workload --> Sys
```

Sources: [astra-sim/workload/Workload.hh:25-73](), [astra-sim/workload/Workload.cc:28-56]()

---

### ETFeeder - Chakra Trace Parser

The `ETFeeder` component (from the Chakra library) parses execution trace files and manages operation dependencies through its internal `DependancyResolver`.

**Key Responsibilities:**
- Load and parse `.et` (execution trace) files for each rank [astra-sim/workload/Workload.cc:29-46]()
- Provide node lookup by node ID [astra-sim/workload/Workload.cc:145]()
- Track and resolve node dependencies via `getDependancyResolver()` [astra-sim/workload/Workload.cc:137]()
- Identify dependency-free nodes ready for execution [astra-sim/workload/Workload.cc:138-139]()

The `ETFeeder` is created during Workload initialization and loads the trace file specific to the current rank using the suffix `.{sys->id}.et` [astra-sim/workload/Workload.cc:29-46]().

---

### HardwareResource Tracker

The `HardwareResource` class tracks the availability of compute and communication hardware resources on a per-NPU basis, preventing oversubscription.

**Resource Categories:**
| Resource Type | Counter | Description |
|---------------|---------|-------------|
| CPU operations | `num_in_flight_cpu_ops` | CPU compute operations [astra-sim/workload/HardwareResource.hh:53]() |
| GPU compute | `num_in_flight_gpu_comp_ops` | GPU compute operations [astra-sim/workload/HardwareResource.hh:54]() |
| GPU communication | `num_in_flight_gpu_comm_ops` | GPU communication operations [astra-sim/workload/HardwareResource.hh:55]() |

**Resource Management Flow:**

```mermaid
stateDiagram-v2
    [*] --> CheckAvailable: Node ready
    CheckAvailable --> Occupy: is_available(node) == true
    CheckAvailable --> Wait: is_available(node) == false
    Wait --> CheckAvailable: Previous node completes
    Occupy --> InFlight: occupy(node)
    InFlight --> Release: Operation completes
    Release --> [*]: release(node)
    
    note right of Occupy
        Increments appropriate counter
        (cpu_ops, gpu_comp_ops, gpu_comm_ops)
    end note
    
    note right of Release
        Decrements counter
        Allows new operations
    end note
```

Sources: [astra-sim/workload/HardwareResource.cc:36-61](), [astra-sim/workload/HardwareResource.cc:63-83](), [astra-sim/workload/HardwareResource.cc:85-114]()

---

### Statistics Collection

The `Statistics` class collects per-operation timing, roofline metrics, and bandwidth information. It stores data in `OperatorStatistics` objects indexed by `NodeId` [astra-sim/workload/Statistics.hh:108]().

**Tracked Metrics:**

```mermaid
graph TB
    subgraph "Per-Operation Statistics"
        NodeID["node_id"]
        StartTime["start_time"]
        EndTime["end_time"]
        OpType["type (CPU/GPU/COMM/REMOTE_MEM)"]
    end
    
    subgraph "Compute Metrics (Roofline)"
        CompUtil["compute_utilization"]
        MemUtil["memory_utilization"]
        OpIntensity["operation_intensity"]
        MemBound["is_memory_bound"]
    end
    
    subgraph "Communication Metrics"
        CommSize["comm_size (bytes)"]
        NetBW["network_bandwidth (bytes/ns)"]
    end
    
    subgraph "Aggregate Statistics"
        WallTime["wall_time"]
        TypeTime["type_time (per operation type)"]
        Overlap["comp_comm_overlap"]
        AvgUtil["average utilizations"]
    end
    
    NodeID --> OpType
    OpType --> CompUtil
    OpType --> CommSize
    StartTime --> TypeTime
    EndTime --> TypeTime
    TypeTime --> WallTime
    TypeTime --> Overlap
```

**Operation Type Classification:**
The system categorizes operations based on the `ChakraNodeType` defined in the trace [astra-sim/workload/Statistics.cc:44-75]():
- **CPU**: CPU compute nodes (`node->is_cpu_op()` returns true) [astra-sim/workload/Statistics.cc:56]()
- **GPU**: GPU compute nodes (non-CPU compute nodes) [astra-sim/workload/Statistics.cc:58]()
- **COMM**: Communication nodes (`COMM_COLL_NODE`, `COMM_SEND_NODE`, `COMM_RECV_NODE`) [astra-sim/workload/Statistics.cc:60-64]()
- **REMOTE_MEM**: Remote memory operations (`MEM_LOAD_NODE`, `MEM_STORE_NODE`) [astra-sim/workload/Statistics.cc:49-53]()

Sources: [astra-sim/workload/Statistics.hh:22-66](), [astra-sim/workload/Statistics.cc:44-75]()

---

### Local Memory Usage Tracker

The `LocalMemUsageTracker` monitors tensor lifetimes by parsing `inputs` and `outputs` attributes of Chakra nodes [astra-sim/workload/LocalMemUsageTracker.cc:50-57, 109-114]().

**Memory Tracking Components:**

| Component | Data Structure | Purpose |
|-----------|---------------|---------|
| Reads | `memReads` | Track all read accesses per tensor [astra-sim/workload/LocalMemUsageTracker.hh:48]() |
| Writes | `memWrites` | Track tensor creation (single write) [astra-sim/workload/LocalMemUsageTracker.hh:49]() |
| Sizes | `tensorSize` | Store tensor sizes in bytes [astra-sim/workload/LocalMemUsageTracker.hh:50]() |
| Timeline | `memoryUsage` | Total memory usage at each tick [astra-sim/workload/LocalMemUsageTracker.hh:54]() |

**Visualization Sequence:**

```mermaid
sequenceDiagram
    participant WL as Workload
    participant Tracker as LocalMemUsageTracker
    participant Node as ETFeederNode
    
    WL->>Tracker: recordStart(node, tick)
    Note over Tracker: Store activityStartTime[node_id]
    
    WL->>Node: Execute operation
    
    WL->>Tracker: recordEnd(node, tick)
    Tracker->>Tracker: recordReads(node, start, end)
    Tracker->>Tracker: recordWrites(node, start, end)
    
    Note over Tracker: After simulation completes
    WL->>Tracker: buildMemoryTrace()
    WL->>Tracker: buildMemoryTimeline()
    WL->>Tracker: dumpMemoryTrace(filename)
```

Sources: [astra-sim/workload/LocalMemUsageTracker.hh:28-56](), [astra-sim/workload/LocalMemUsageTracker.cc:152-175]()

---

## Execution Flow

### Initialization Sequence

The Workload is created during `Sys` construction. It initializes the `ETFeeder`, `HardwareResource`, `Statistics`, and `LocalMemUsageTracker` [astra-sim/workload/Workload.cc:28-56]().

```mermaid
sequenceDiagram
    participant Main as main()
    participant Sys
    participant WL as Workload
    participant ETF as ETFeeder
    participant HWR as HardwareResource
    participant Stats as Statistics
    participant Tracker as LocalMemUsageTracker
    
    Main->>Sys: new Sys(id, configs...)
    Sys->>WL: new Workload(sys, et_file, comm_group_file)
    
    WL->>WL: Construct et_filename with rank suffix
    Note over WL: filename = et_filename + "." + sys->id + ".et"
    
    WL->>ETF: new ETFeeder(workload_filename)
    Note over ETF: Parse .et file<br/>Build dependency graph
    
    WL->>HWR: new HardwareResource(1, sys->id)
    Note over HWR: Initialize resource counters
    
    WL->>Tracker: make_unique<LocalMemUsageTracker>(sys->id)
    WL->>Stats: new Statistics(this)
    
    WL->>WL: initialize_comm_groups(comm_group_filename)
    Note over WL: Parse communicator groups from JSON
    
    Sys-->>Main: Workload ready
```

Sources: [astra-sim/workload/Workload.cc:28-56](), [astra-sim/workload/Workload.hh:27-29]()

---

### Node Issuance and Dependency Resolution

The core execution loop is driven by `issue_dep_free_nodes()`, which queries the `DependancyResolver` for nodes whose parents have completed [astra-sim/workload/Workload.cc:136-150]().

```mermaid
flowchart TD
    Start["fire() called"] --> GetDepFree["issue_dep_free_nodes()"]
    GetDepFree --> QueryResolver["dependancy_resolver.get_dependancy_free_nodes()"]
    
    QueryResolver --> CheckNodes{"Any dep-free<br/>nodes?"}
    CheckNodes -->|No| Wait["Wait for callbacks"]
    CheckNodes -->|Yes| CheckHW["For each node:<br/>hw_resource->is_available(node)?"]
    
    CheckHW -->|Not available| Skip["Skip node for now"]
    CheckHW -->|Available| IssueNode["issue(node)"]
    
    IssueNode --> TakeNode["dependancy_resolver.take_node(node->id())"]
    TakeNode --> OccupyHW["hw_resource->occupy(node)"]
    OccupyHW --> RecordStats["stats->record_start(node, tick)"]
    RecordStats --> Dispatch["Dispatch by node type"]
    
    Dispatch --> CompNode["COMP_NODE"]
    Dispatch --> CommNode["COMM_COLL_NODE<br/>COMM_SEND_NODE<br/>COMM_RECV_NODE"]
    Dispatch --> MemNode["MEM_LOAD_NODE<br/>MEM_STORE_NODE"]
    
    CompNode --> IssueComp["issue_comp() or issue_replay()"]
    CommNode --> IssueComm["issue_comm()"]
    MemNode --> IssueMem["issue_remote_mem()"]
    
    IssueComp --> RegisterEvent["Register completion event"]
    IssueComm --> GenerateCollective["Generate collective via Sys"]
    IssueMem --> RemoteMemAPI["Call remote_mem->issue()"]
    
    WaitComplete["Wait for completion"] --> Callback["call(event, data)"]
    
    Callback --> FinishNode["dependancy_resolver.finish_node(node_id)"]
    FinishNode --> ReleaseHW["hw_resource->release(node)"]
    ReleaseHW --> RecordEnd["stats->record_end(node, tick)"]
    RecordEnd --> GetDepFree
```

Sources: [astra-sim/workload/Workload.cc:136-150](), [astra-sim/workload/Workload.cc:152-201](), [astra-sim/workload/Workload.cc:451-512]()

---

### Operation Type Dispatch

The `Workload::issue` function dispatches nodes based on their `ChakraNodeType` [astra-sim/workload/Workload.cc:171-197]().

**Compute Operations**
- **Replay Mode**: Uses the runtime value directly from the trace via `issue_replay()` [astra-sim/workload/Workload.cc:213-228]().
- **Roofline Mode**: Calculates runtime based on operational intensity and hardware peak performance via `issue_comp()` [astra-sim/workload/Workload.cc:239-286]().

**Communication Operations**
- **Collective**: Calls `issue_coll_comm()` which invokes `sys->generate_all_reduce`, `generate_all_gather`, etc. [astra-sim/workload/Workload.cc:304-391]().
- **Point-to-Point**: Calls `issue_send_comm()` or `issue_recv_comm()` which interact with `sys->front_end_sim_send/recv` [astra-sim/workload/Workload.cc:393-441]().

**Memory Operations**
Remote memory operations are handled by `issue_remote_mem()`, which issues the request to the `sys->remote_mem` backend [astra-sim/workload/Workload.cc:288-302]().

Sources: [astra-sim/workload/Workload.cc:171-197](), [astra-sim/workload/Workload.cc:239-286](), [astra-sim/workload/Workload.cc:304-391]()

---

## Communicator Groups

Communicator groups define subsets of NPUs that participate in collective operations. They are initialized from a JSON file [astra-sim/workload/Workload.cc:75-99]() or dynamically via PyTorch metadata nodes [astra-sim/workload/Workload.cc:101-134]().

```mermaid
graph TB
    Init["initialize_comm_groups(filename)"] --> Parse["Parse JSON file"]
    Parse --> Iterate["For each entry in JSON"]
    Iterate --> Create["new CommunicatorGroup(id, NPUs, sys)"]
    Create --> Store["comm_groups[id] = group"]
```

Sources: [astra-sim/workload/Workload.cc:75-99](), [astra-sim/workload/Workload.hh:58]()

---

## Statistics and Observability

### Aggregate Statistics Calculation

After simulation completion, the `Statistics` class merges overlapping execution intervals to calculate the actual wall time and per-type utilization [astra-sim/workload/Statistics.cc:77-116]().

**Compute-Communication Overlap Calculation:**
```cpp
overlap = type_time[GPU] + type_time[COMM] - wall_time;
```
Sources: [astra-sim/workload/Statistics.cc:112-115]()

### Final Report Generation

The `Workload::report()` method triggers the statistics summary [astra-sim/workload/Workload.cc:568-587]().

**Console Output Example:**
```
sys[0], Wall time: 1500000
sys[0], GPU time: 1000000
sys[0], Comm time: 800000
sys[0], Total compute-communication overlap: 300000
```

Sources: [astra-sim/workload/Statistics.cc:144-216](), [astra-sim/workload/Workload.cc:568-587]()

---

## Configuration Options

| Parameter | Location | Effect |
|-----------|----------|--------|
| `roofline-enabled` | System JSON | Enables roofline modeling for compute [examples/system/native_collectives/Ring_4chunks.json:21]() |
| `peak-perf` | System JSON | Peak performance in TFLOPS [examples/system/native_collectives/Ring_4chunks.json:22]() |
| `local-mem-bw` | System JSON | Local memory bandwidth in GB/s [examples/system/native_collectives/Ring_4chunks.json:19]() |
| `track-local-mem` | System JSON | Enables `LocalMemUsageTracker` [astra-sim/workload/Workload.cc:165]() |

Sources: [examples/system/native_collectives/Ring_4chunks.json:1-23](), [astra-sim/workload/Workload.cc:165-167]()

---

# Page: Collective Communication

# Collective Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim/common/Common.hh](astra-sim/common/Common.hh)
- [astra-sim/system/CollectivePlan.hh](astra-sim/system/CollectivePlan.hh)
- [astra-sim/system/Common.hh](astra-sim/system/Common.hh)
- [astra-sim/system/astraccl/Algorithm.cc](astra-sim/system/astraccl/Algorithm.cc)
- [astra-sim/system/astraccl/Algorithm.hh](astra-sim/system/astraccl/Algorithm.hh)
- [astra-sim/system/astraccl/CollectiveImpl.hh](astra-sim/system/astraccl/CollectiveImpl.hh)
- [astra-sim/system/astraccl/CollectiveImplLookup.cc](astra-sim/system/astraccl/CollectiveImplLookup.cc)
- [astra-sim/system/astraccl/CollectiveImplLookup.hh](astra-sim/system/astraccl/CollectiveImplLookup.hh)
- [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc](astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc)
- [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.hh](astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.hh)
- [astra-sim/system/astraccl/native_collectives/collective_algorithm/DoubleBinaryTreeAllReduce.cc](astra-sim/system/astraccl/native_collectives/collective_algorithm/DoubleBinaryTreeAllReduce.cc)
- [astra-sim/system/astraccl/native_collectives/logical_topology/GeneralComplexTopology.cc](astra-sim/system/astraccl/native_collectives/logical_topology/GeneralComplexTopology.cc)
- [astra-sim/system/astraccl/native_collectives/logical_topology/LogicalTopology.hh](astra-sim/system/astraccl/native_collectives/logical_topology/LogicalTopology.hh)
- [examples/system/custom_collectives/custom_collective.json](examples/system/custom_collectives/custom_collective.json)

</details>



This document details the collective communication system in ASTRA-sim, which enables efficient distributed training across multiple processing units. It covers the implemented communication patterns, topology representations, and algorithms used to optimize data exchange during neural network training. For details on the Network Layer that provides the underlying communication infrastructure, see [Simulation Backends](#3).

## 1. Introduction to Collective Communication

Collective communication refers to communication patterns that involve multiple nodes exchanging data in specific structured ways. In distributed deep learning, these operations are critical for exchanging gradients and model updates across devices during training.

ASTRA-sim implements several collective communication algorithms and provides a flexible framework to support various communication patterns and network topologies. This enables accurate modeling of communication overhead in distributed training.

Sources: [astra-sim/system/astraccl/Algorithm.hh:13-35]()

## 2. Supported Collective Communication Types

ASTRA-sim supports the following collective communication operations:

| Type | Description | Use Case in Training |
|------|-------------|----------------------|
| All_Reduce | Combines data from all processes and distributes the result to all | Parameter synchronization after backward pass |
| Reduce_Scatter | Combines data from all processes and scatters the results | First phase of ring-based all-reduce |
| All_Gather | Each process collects data from all other processes | Second phase of ring-based all-reduce |
| All_to_All | Each process sends distinct data to each receiving process | Distributed batch normalization, embedding lookup |
| All_Reduce_All_to_All | Hybrid operation combining reduction and all-to-all | Specialized model-parallel communication |

These communication types are defined in the `ComType` enum.

Sources: [astra-sim/common/Common.hh:43-50]()

## 3. Collective Algorithm Implementations

ASTRA-sim provides several algorithm implementations for collective communication operations. Each algorithm is optimized for specific communication patterns and network topologies.

```mermaid
classDiagram
    class Algorithm {
        <<abstract>>
        +run(EventType, CallData*)
        +call(EventType, CallData*)
        +exit()
        +BaseStream* stream
        +LogicalTopology* logical_topo
        +uint64_t data_size
        +ComType comType
    }
    
    class Ring {
        +run(EventType, CallData*)
        +insert_packet(Callable*)
        +ready()
    }
    
    class HalvingDoubling {
        +run(EventType, CallData*)
        +reduce()
    }
    
    class DoubleBinaryTreeAllReduce {
        +run(EventType, CallData*)
        +int parent
        +int left_child
        +int right_child
    }
    
    class CustomAlgorithm {
        +run(EventType, CallData*)
        +call(EventType, CallData*)
        +issue(ETFeederNode)
        +issue_dep_free_nodes()
        +ETFeeder* et_feeder
    }
    
    Algorithm <|-- Ring
    Algorithm <|-- HalvingDoubling
    Algorithm <|-- DoubleBinaryTreeAllReduce
    Algorithm <|-- CustomAlgorithm
```

### 3.1 Native Algorithms

ASTRA-sim includes built-in implementations for standard collective patterns.

*   **Ring Algorithm**: Organizes nodes in a ring topology. Suitable for large message sizes as it maximizes bandwidth utilization. [astra-sim/system/astraccl/native_collectives/logical_topology/RingTopology.cc:15-30]()
*   **Halving-Doubling**: A recursive algorithm that reduces participating nodes by half in each step. Highly efficient for small messages and lower node counts due to logarithmic latency. [astra-sim/system/astraccl/CollectiveImpl.hh:25-26]()
*   **Double Binary Tree**: Uses two binary trees (one for reduction, one for broadcast) to implement `All_Reduce`. It exploits tree structures to minimize depth. [astra-sim/system/astraccl/native_collectives/collective_algorithm/DoubleBinaryTreeAllReduce.cc:13-29]()

Sources: [astra-sim/system/astraccl/CollectiveImpl.hh:15-28](), [astra-sim/system/astraccl/native_collectives/collective_algorithm/DoubleBinaryTreeAllReduce.cc:13-29]()

### 3.2 Custom Collectives via Chakra ET

The `CustomAlgorithm` class allows users to simulate arbitrary collective algorithms defined via Chakra Execution Traces (ET). This enables modeling novel communication patterns without modifying the simulator's C++ core.

*   **ET Feeder**: Uses `Chakra::FeederV3::ETFeeder` to parse the algorithm graph. [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:24-25]()
*   **Dependency Resolution**: Nodes (COMM_SEND, COMM_RECV, COMP) are issued only when their dependencies are met, managed by `et_feeder->getDependancyResolver()`. [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:98-100]()
*   **Rank Mapping**: The `convert_algo_rank_to_real_rank` function translates logical ranks in the ET file to physical NPU ranks within a `CommunicatorGroup`. [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:39-47]()

Sources: [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.hh:36-66](), [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:49-96]()

## 4. Algorithm Selection and Lookup

The `CollectiveImplLookup` class manages the priority of collective implementations based on the system configuration.

### 4.1 Selection Priority
1.  **Per-Node Custom**: Specific Chakra ET for a particular workload node ID. [astra-sim/system/astraccl/CollectiveImplLookup.hh:49-50]()
2.  **Global Custom**: A Chakra ET applied to all collectives of a specific type (e.g., all All-Reduces). [astra-sim/system/astraccl/CollectiveImplLookup.hh:52-55]()
3.  **Native**: Built-in algorithms (Ring, DoubleBinaryTree, etc.) specified per dimension. [astra-sim/system/astraccl/CollectiveImplLookup.hh:57-61]()

### 4.2 Implementation Types
The system uses `CollectiveImpl` and its subclasses to store implementation details:
*   `DirectCollectiveImpl`: Includes a `direct_collective_window` for direct communication patterns. [astra-sim/system/astraccl/CollectiveImpl.hh:49-57]()
*   `CustomCollectiveImpl`: Stores the `filename` of the Chakra ET. [astra-sim/system/astraccl/CollectiveImpl.hh:64-73]()

Sources: [astra-sim/system/astraccl/CollectiveImplLookup.hh:34-65](), [astra-sim/system/astraccl/CollectiveImplLookup.cc:20-51]()

## 5. Topology Support

Collective algorithms rely on `LogicalTopology` to define neighbor relationships.

```mermaid
classDiagram
    class LogicalTopology {
        <<interface>>
        +get_num_of_dimensions()
        +get_basic_topology_at_dimension(int, ComType)
    }
    
    class RingTopology {
        +get_receiver(int, Direction)
        +get_sender(int, Direction)
    }
    
    class DoubleBinaryTreeTopology {
        +BinaryTree* DBMAX
        +BinaryTree* DBMIN
    }
    
    class GeneralComplexTopology {
        +vector~BasicLogicalTopology*~ dimension_topology
    }
    
    LogicalTopology <|-- GeneralComplexTopology
    LogicalTopology <|-- DoubleBinaryTreeTopology
```

### 5.1 General Complex Topology
The `GeneralComplexTopology` maps multi-dimensional systems to specific collective implementations. It instantiates the correct topology (Ring, Tree, etc.) for each dimension based on the `CollectiveImplType`.

*   **Ring/Direct/HalvingDoubling**: Uses `RingTopology`. [astra-sim/system/astraccl/native_collectives/logical_topology/GeneralComplexTopology.cc:38-41]()
*   **DoubleBinaryTree**: Uses `DoubleBinaryTreeTopology`. [astra-sim/system/astraccl/native_collectives/logical_topology/GeneralComplexTopology.cc:57-61]()
*   **Custom**: Uses a dummy `RingTopology` to satisfy system layer requirements while the actual logic is driven by the ET. [astra-sim/system/astraccl/native_collectives/logical_topology/GeneralComplexTopology.cc:30-38]()

Sources: [astra-sim/system/astraccl/native_collectives/logical_topology/GeneralComplexTopology.cc:19-74](), [astra-sim/system/astraccl/native_collectives/logical_topology/LogicalTopology.hh:15-26]()

## 6. Collective Phase Execution

Collective communication is executed in phases within a `BaseStream`.

```mermaid
sequenceDiagram
    participant Sys as "Sys"
    participant Algo as "CustomAlgorithm/Native"
    participant ET as "ETFeeder"
    participant Net as "NetworkAPI"
    
    Sys->>Algo: run(EventType::StreamInit)
    Algo->>ET: issue_dep_free_nodes()
    ET-->>Algo: List of COMM nodes
    Algo->>Net: front_end_sim_send / recv
    Net-->>Sys: handleEvent(PacketReceived/Sent)
    Sys->>Algo: call(EventType, CallData)
    Algo->>ET: finish_node(node_id)
    Algo->>ET: issue_dep_free_nodes()
    Algo->>Sys: exit() (if ET empty)
```

1.  **Initialization**: The `Sys` layer triggers the algorithm via `run()`. [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:136-140]()
2.  **Node Issuance**: For custom collectives, `issue()` translates Chakra nodes into `front_end_sim_send` or `front_end_sim_recv` calls. [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:49-70]()
3.  **Event Handling**: When a packet is received, `Sys::handleEvent` calls the algorithm's `call()` method. [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:113-118]()
4.  **Dependency Progression**: The algorithm marks nodes as finished in the `ETFeeder`, which unlocks subsequent nodes in the graph. [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:123-125]()
5.  **Completion**: Once all nodes in the ET (or native phases) are exhausted, the algorithm calls `exit()`. [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:128-133]()

Sources: [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:49-134](), [astra-sim/system/astraccl/native_collectives/collective_algorithm/DoubleBinaryTreeAllReduce.cc:31-113]()

---

# Page: Common Definitions and Types

# Common Definitions and Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim/common/AstraComputeAPI.cc](astra-sim/common/AstraComputeAPI.cc)
- [astra-sim/common/AstraComputeAPI.hh](astra-sim/common/AstraComputeAPI.hh)
- [astra-sim/common/AstraRemoteMemoryAPI.hh](astra-sim/common/AstraRemoteMemoryAPI.hh)
- [astra-sim/common/AstraSimDataAPI.hh](astra-sim/common/AstraSimDataAPI.hh)
- [astra-sim/common/Common.hh](astra-sim/common/Common.hh)
- [astra-sim/system/BasicEventHandlerData.cc](astra-sim/system/BasicEventHandlerData.cc)
- [astra-sim/system/Common.hh](astra-sim/system/Common.hh)
- [astra-sim/system/NetworkStat.hh](astra-sim/system/NetworkStat.hh)
- [astra-sim/system/SharedBusStat.hh](astra-sim/system/SharedBusStat.hh)
- [astra-sim/system/StreamStat.hh](astra-sim/system/StreamStat.hh)
- [astra-sim/system/astraccl/CollectiveImpl.hh](astra-sim/system/astraccl/CollectiveImpl.hh)
- [astra-sim/system/astraccl/native_collectives/logical_topology/GeneralComplexTopology.cc](astra-sim/system/astraccl/native_collectives/logical_topology/GeneralComplexTopology.cc)
- [astra-sim/system/astraccl/native_collectives/logical_topology/LogicalTopology.hh](astra-sim/system/astraccl/native_collectives/logical_topology/LogicalTopology.hh)

</details>



This page documents the fundamental types, enumerations, and abstractions shared across ASTRA-sim's codebase. These definitions establish the basic vocabulary used by the System Layer, Workload Layer, and Collective Communication system. Most of these definitions reside in [astra-sim/system/Common.hh]() and [astra-sim/system/astraccl/CollectiveImpl.hh]().

## Time and Clock Definitions

ASTRA-sim uses a discrete-event simulation model with nanosecond precision timing. All time-related operations use the following base types:

| Type/Constant | Definition | Purpose |
|---------------|------------|---------|
| `Tick` | `typedef unsigned long long` | Fundamental time unit for simulation events [astra-sim/system/Common.hh:14]() |
| `CLOCK_PERIOD` | `1` (ns) | Minimum time resolution [astra-sim/system/Common.hh:16]() |
| `FREQ` | `1000 * 1000 * 1000` (1 GHz) | Reference clock frequency [astra-sim/system/Common.hh:17]() |

### Time Resolution Enumeration

The `time_type_e` enum defines supported time units for configuration and output:

| Enumeration Value | Meaning | Use Case |
|-------------------|---------|----------|
| `SE` | Seconds | Large-scale timing |
| `MS` | Milliseconds | High-level operation timing |
| `US` | Microseconds | Medium granularity |
| `NS` | Nanoseconds | Default simulation precision |
| `FS` | Femtoseconds | Fine-grained timing (analytical) |

The `timespec_t` struct ([astra-sim/system/Common.hh:23-26]()) pairs a time value with its resolution:

```cpp
struct timespec_t {
    time_type_e time_res;
    long double time_val;
};
```

**Sources:** [astra-sim/system/Common.hh:14-26](), [astra-sim/common/Common.hh:14-26]()

## Communication Type Enumeration

The `ComType` enum defines all collective communication patterns supported by ASTRA-sim:

```mermaid
graph LR
    subgraph "ComType Enum [astra-sim/system/Common.hh:43-50]"
        None["ComType::None"]
        RS["ComType::Reduce_Scatter"]
        AG["ComType::All_Gather"]
        AR["ComType::All_Reduce"]
        A2A["ComType::All_to_All"]
        ARAA["ComType::All_Reduce_All_to_All"]
    end
    
    subgraph "System Layer Usage"
        GenColl["Sys::generate_collective()"]
    end
    
    subgraph "Algorithm Selection"
        TopoLookup["GeneralComplexTopology::get_basic_topology_at_dimension"]
    end
    
    GenColl -->|"type parameter"| TopoLookup
    
    RS -.->|"used in"| GenColl
    AG -.->|"used in"| GenColl
    AR -.->|"used in"| GenColl
    A2A -.->|"used in"| GenColl
    ARAA -.->|"used in"| GenColl
```

### ComType Values

| Value | Meaning | Typical Usage |
|-------|---------|---------------|
| `None` (0) | No collective operation | Placeholder/initialization |
| `Reduce_Scatter` | Data reduction + scatter | Gradient aggregation first phase |
| `All_Gather` | Gather data to all ranks | Gradient aggregation second phase, weight broadcast |
| `All_Reduce` | Reduction + broadcast | Complete gradient synchronization |
| `All_to_All` | Permutation exchange | Tensor parallelism, MoE routing |
| `All_Reduce_All_to_All` | Combined operations | Fused communication patterns |

**Sources:** [astra-sim/system/Common.hh:43-50](), [astra-sim/system/astraccl/native_collectives/logical_topology/GeneralComplexTopology.cc:96-100]()

## Scheduling Policy Enumerations

ASTRA-sim employs a multi-level scheduling system. Three distinct enums control scheduling at different granularities:

### Stream-Level Scheduling

The `SchedulingPolicy` enum controls how concurrent communication streams are prioritized ([astra-sim/system/Common.hh:56]()):

| Value | Behavior | Use Case |
|-------|----------|----------|
| `LIFO` (0) | Last-in, first-out | Stack-based priority |
| `FIFO` | First-in, first-out | Queue-based priority |
| `EXPLICIT` | User-defined priorities | Manual control |
| `None` | No specific ordering | Default/undefined |

### Intra-Dimension Scheduling

The `IntraDimensionScheduling` enum determines ordering within a single network dimension ([astra-sim/system/Common.hh:58-63]):

| Value | Strategy | Description |
|-------|----------|-------------|
| `FIFO` (0) | First-in, first-out | Issue streams in arrival order |
| `RG` | Resource-guided | Prioritize based on resource availability |
| `SmallestFirst` | Size-based | Smaller messages first |
| `LessRemainingPhaseFirst` | Phase-based | Prioritize streams closer to completion |

### Inter-Dimension Scheduling

The `InterDimensionScheduling` enum controls how collective operations are distributed across network dimensions ([astra-sim/system/Common.hh:65-71]):

| Value | Algorithm | Description |
|-------|-----------|-------------|
| `Ascending` (0) | Static | Process dimensions in fixed order |
| `OnlineGreedy` | Dynamic | Choose dimension with most available bandwidth |
| `RoundRobin` | Static | Cycle through dimensions |
| `OfflineGreedy` | Static | Pre-compute optimal dimension ordering |
| `OfflineGreedyFlex` | Static | Flexible variant of OfflineGreedy |

**Sources:** [astra-sim/system/Common.hh:56-71]()

## Collective Implementation Types

The collective communication system supports both native algorithms and user-defined custom implementations. The type hierarchy is defined in [astra-sim/system/astraccl/CollectiveImpl.hh]().

### CollectiveImplType Enumeration

| Value | Algorithm | Description |
|-------|-----------|-------------|
| `Ring` (0) | Ring | Classic ring algorithm [astra-sim/system/astraccl/CollectiveImpl.hh:16]() |
| `OneRing` | Ring | Global ring across all NPUs [astra-sim/system/astraccl/CollectiveImpl.hh:17]() |
| `Direct` | Direct | Direct send/recv [astra-sim/system/astraccl/CollectiveImpl.hh:18]() |
| `DoubleBinaryTree` | Tree | Binary tree reduction/broadcast [astra-sim/system/astraccl/CollectiveImpl.hh:24]() |
| `HalvingDoubling` | Recursive halving | Optimal for power-of-2 ranks [astra-sim/system/astraccl/CollectiveImpl.hh:25]() |
| `CustomCollectiveImpl` | Custom | Chakra ET-based algorithm [astra-sim/system/astraccl/CollectiveImpl.hh:27]() |

### CollectiveImpl Class Hierarchy

```mermaid
classDiagram
    class CollectiveImpl {
        +CollectiveImplType type
        +CollectiveImpl(type)
    }
    
    class DirectCollectiveImpl {
        +int direct_collective_window
        +DirectCollectiveImpl(type, window)
    }
    
    class CustomCollectiveImpl {
        +string filename
        +CustomCollectiveImpl(type, filename)
    }
    
    CollectiveImpl <|-- DirectCollectiveImpl
    CollectiveImpl <|-- CustomCollectiveImpl
    
    note for CollectiveImpl "Base class for all collective algorithm specifications [astra-sim/system/astraccl/CollectiveImpl.hh:34]"
    note for DirectCollectiveImpl "Extends base with window size for pipelining [astra-sim/system/astraccl/CollectiveImpl.hh:49]"
    note for CustomCollectiveImpl "Extends base with Chakra ET filename [astra-sim/system/astraccl/CollectiveImpl.hh:64]"
```

**Sources:** [astra-sim/system/astraccl/CollectiveImpl.hh:1-76]()

## Logical Topology Abstraction

The `LogicalTopology` interface ([astra-sim/system/astraccl/native_collectives/logical_topology/LogicalTopology.hh:15-26]()) provides an abstract representation of network hierarchies.

### LogicalTopology Interface

```mermaid
classDiagram
    class LogicalTopology {
        <<interface>>
        +get_topology() LogicalTopology*
        +get_num_of_dimensions() int
        +get_num_of_nodes_in_dimension(dim) int
        +get_basic_topology_at_dimension(dim, type) BasicLogicalTopology*
    }
    
    class GeneralComplexTopology {
        -vector~LogicalTopology*~ dimension_topology
        +GeneralComplexTopology(id, sizes, impls)
        +get_num_of_dimensions() int
        +get_num_of_nodes_in_dimension(dim) int
        +get_basic_topology_at_dimension(dim, type) BasicLogicalTopology*
    }
    
    LogicalTopology <|.. GeneralComplexTopology
```

The `GeneralComplexTopology` constructs a multi-dimensional topology by composing per-dimension topologies (like `RingTopology` or `DoubleBinaryTreeTopology`) based on the `CollectiveImpl` array ([astra-sim/system/astraccl/native_collectives/logical_topology/GeneralComplexTopology.cc:19-74]()).

**Sources:** [astra-sim/system/astraccl/native_collectives/logical_topology/LogicalTopology.hh:15-26](), [astra-sim/system/astraccl/native_collectives/logical_topology/GeneralComplexTopology.cc:19-100]()

## Compute Kernel Definitions

The `AstraComputeAPI` defines abstractions for simulating computation kernels, particularly for LLM workloads.

### ComputeKernelType and Phase

| Enum | Values | Source |
|------|--------|--------|
| `ComputeKernelType` | `GEMM`, `Softmax`, `LLM_RMSNorm`, `Llama_Attn`, `Llama_MLP` | [astra-sim/common/AstraComputeAPI.hh:19]() |
| `ComputeKernelPhase` | `FWD`, `BCKWD`, `INFERENCE_TOKENGEN`, `INFERENCE_PREFILL` | [astra-sim/common/AstraComputeAPI.hh:20]() |

The `ComputeKernel` class ([astra-sim/common/AstraComputeAPI.hh:22-37]()) encapsulates the kernel type, phase, and a map of attributes (e.g., `batch`, `seq_len`, `n_embed`) used by compute backends to determine runtime.

**Sources:** [astra-sim/common/AstraComputeAPI.hh:19-37](), [astra-sim/common/AstraComputeAPI.cc:10-29]()

## Event and Stream States

### StreamState Enum
Tracks the lifecycle of communication streams ([astra-sim/system/Common.hh:85-92]()):
`Created`, `Transferring`, `Ready`, `Executing`, `Zombie`, `Dead`.

### EventType Enum
Defines all event categories in the simulation ([astra-sim/system/Common.hh:94-115]()):
- **Network**: `PacketReceived`, `PacketSent`, `RendezvousSend`, `RendezvousRecv`.
- **Completion**: `CommProcessingFinished`, `CollectiveCommunicationFinished`, `CompFinished`.
- **Memory**: `MemLoadFinished`, `MemStoreFinished`, `NPU_to_MA`, `MA_to_NPU`.

**Sources:** [astra-sim/system/Common.hh:85-115]()

## Statistics Structures

ASTRA-sim uses several classes to aggregate simulation metrics:

- `NetworkStat`: Tracks message latency and counts ([astra-sim/system/NetworkStat.hh:15-46]()).
- `SharedBusStat`: Tracks transfer and processing delays for shared/memory buses ([astra-sim/system/SharedBusStat.hh:13-146]()).
- `StreamStat`: Combines bus and network statistics for a communication stream ([astra-sim/system/StreamStat.hh:17-50]()).
- `LayerData`: Stores per-layer compute and communication metrics for reporting ([astra-sim/common/AstraSimDataAPI.hh:15-31]()).

**Sources:** [astra-sim/system/NetworkStat.hh:15-46](), [astra-sim/system/SharedBusStat.hh:13-146](), [astra-sim/system/StreamStat.hh:17-50](), [astra-sim/common/AstraSimDataAPI.hh:15-31]()

---

# Page: Simulation Backends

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

# Page: Backend API Interfaces

# Backend API Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim/common/AstraComputeAPI.cc](astra-sim/common/AstraComputeAPI.cc)
- [astra-sim/common/AstraComputeAPI.hh](astra-sim/common/AstraComputeAPI.hh)
- [astra-sim/common/AstraRemoteMemoryAPI.hh](astra-sim/common/AstraRemoteMemoryAPI.hh)
- [astra-sim/common/AstraSimDataAPI.hh](astra-sim/common/AstraSimDataAPI.hh)
- [astra-sim/common/Logging.cc](astra-sim/common/Logging.cc)
- [astra-sim/common/Logging.hh](astra-sim/common/Logging.hh)
- [astra-sim/network_frontend/analytical/common/CmdLineParser.cc](astra-sim/network_frontend/analytical/common/CmdLineParser.cc)

</details>



## Purpose and Scope

This page documents the abstract API interfaces that define the contract between ASTRA-sim's core simulation engine and pluggable backend implementations. These interfaces enable different network, compute, and memory simulators to be integrated with ASTRA-sim without modifying the core system logic.

For information about specific backend implementations, see:
- Analytical Network Backend ([#3.2]())
- NS-3 Network Backend ([#3.3]())
- Garnet/gem5 Network Backend ([#3.4]())
- Memory and Compute Backends ([#3.5]())

For information about how the System Layer uses these APIs, see System Layer ([#2.1]()).

---

## Overview of Backend API Architecture

ASTRA-sim defines three primary abstract interfaces that backend implementations must satisfy. This design follows the Strategy pattern, allowing runtime selection of simulation backends based on fidelity and performance requirements.

### Backend API Interface Hierarchy

Title: Backend API Interface Hierarchy
```mermaid
classDiagram
    class AstraNetworkAPI {
        <<interface>>
        +int rank
        +sim_send(buffer, count, type, dst, tag, request, msg_handler, fun_arg) int
        +sim_recv(buffer, count, type, src, tag, request, msg_handler, fun_arg) int
        +sim_schedule(delta, fun_ptr, fun_arg) void
        +sim_get_time() timespec_t
        +sim_notify_finished() void
        +get_backend_type() BackendType
        +sim_comm_get_rank() int
        +get_BW_at_dimension(dim) double
    }

    class AstraComputeAPI {
        <<interface>>
        +get_static_runtime(kernel) timespec_t
        +simulate(kernel, sys, msg_handler, fun_arg) void
    }

    class AstraRemoteMemoryAPI {
        <<interface>>
        +set_sys(id, sys) void
        +issue(tensor_size, wlhd) void
    }

    class CongestionAwareNetworkApi {
        +sim_send() int
        +sim_recv() int
        +sim_schedule() void
        +sim_get_time() timespec_t
    }

    class ASTRASimNetwork {
        +sim_send() int
        +sim_recv() int
        +sim_schedule() void
        +sim_get_time() timespec_t
        +sim_notify_finished() void
    }

    class GarnetNetworkAPI {
        +sim_send() int
        +sim_recv() int
        +sim_schedule() void
        +sim_get_time() timespec_t
    }

    class Sys {
        -AstraNetworkAPI* network_api
        -AstraRemoteMemoryAPI* memory_api
        -AstraComputeAPI* compute_api
    }

    AstraNetworkAPI <|.. CongestionAwareNetworkApi : implements
    AstraNetworkAPI <|.. ASTRASimNetwork : implements
    AstraNetworkAPI <|.. GarnetNetworkAPI : implements
    
    Sys --> AstraNetworkAPI : uses
    Sys --> AstraComputeAPI : uses
    Sys --> AstraRemoteMemoryAPI : uses
```
Sources: [astra-sim/common/AstraNetworkAPI.hh:13-77](), [astra-sim/common/AstraComputeAPI.hh:42-58](), [astra-sim/common/AstraRemoteMemoryAPI.hh:16-22]()

---

## AstraNetworkAPI Interface

The `AstraNetworkAPI` abstract class defines the interface for network communication simulation. All network backend implementations (Analytical, NS-3, Garnet) must inherit from this class and implement its pure virtual methods.

### Core Methods

| Method | Purpose | Parameters | Return Type |
|--------|---------|------------|-------------|
| `sim_send` | Initiate a non-blocking send operation | buffer, count, type, dst, tag, request, msg_handler, fun_arg | int |
| `sim_recv` | Initiate a non-blocking receive operation | buffer, count, type, src, tag, request, msg_handler, fun_arg | int |
| `sim_schedule` | Schedule a callback at future simulation time | delta, fun_ptr, fun_arg | void |
| `sim_get_time` | Query current simulation time | none | timespec_t |
| `sim_notify_finished` | Notify backend that workload has completed | none | void |
| `get_backend_type` | Identify backend type | none | BackendType |
| `get_BW_at_dimension` | Query bandwidth for specific dimension | dim | double |

Sources: [astra-sim/common/AstraNetworkAPI.hh:13-77]()

### Message Passing Interface

The send and receive operations follow an asynchronous, callback-based model similar to MPI non-blocking operations.

Title: Network API Communication Flow
```mermaid
sequenceDiagram
    participant Sys as "Sys Engine"
    participant API as "AstraNetworkAPI"
    participant Backend as "Backend Implementation"
    participant EventQueue as "Event Queue"

    Sys->>API: sim_send(buffer, count, dst, tag, handler, arg)
    API->>Backend: Schedule send operation
    Backend->>EventQueue: Register completion event
    Note over Backend: Simulate network transmission
    EventQueue->>Backend: Fire completion event
    Backend->>Sys: handler(arg)
    
    Sys->>API: sim_recv(buffer, count, src, tag, handler, arg)
    API->>Backend: Register receive expectation
    alt Message already arrived
        Backend->>Sys: handler(arg)
    else Message not yet arrived
        Note over Backend: Wait for message arrival
        Backend->>Sys: handler(arg) when complete
    end
```
Sources: [astra-sim/common/AstraNetworkAPI.hh:20-36]()

### Scheduling and Time Management

The `sim_schedule` method allows the core system to schedule events on the backend's simulation timeline. This is crucial for coordinating compute, communication, and memory operations.

Title: Event Scheduling Data Flow
```mermaid
graph LR
    A["Sys::proceed_to_next_vnet_baseline()"] --> B["AstraNetworkAPI::sim_schedule()"]
    B --> C["Backend Event Queue"]
    C --> D["Callback Execution"]
    D --> E["Sys::execute_event()"]
    
    F["Sys::compute_delay()"] --> B
    G["Sys::memory_access_delay()"] --> B
```
Sources: [astra-sim/common/AstraNetworkAPI.hh:38-42]()

---

## AstraComputeAPI Interface

The `AstraComputeAPI` abstract class defines the interface for compute kernel simulation. Backends can choose between synchronous (blocking) and asynchronous (callback-based) execution models.

### Compute Kernel Representation

The `ComputeKernel` class encapsulates compute operation metadata, including specific types for Large Language Model (LLM) operations.

Title: Compute API Entity Mapping
```mermaid
classDiagram
    class ComputeKernel {
        +ComputeKernelType type
        +ComputeKernelPhase phase
        +unordered_map~string,string~ attributes
        +create_llm_rmsnorm(batch, seq_len, n_embed, phase)$ ComputeKernel
        +create_llama_attn(...)$ ComputeKernel
        +create_llm_residual_addition(...)$ ComputeKernel
        +create_llama_mlp(...)$ ComputeKernel
    }

    class ComputeKernelType {
        <<enumeration>>
        GEMM
        Batch_GEMM
        Softmax
        LLM_RMSNorm
        LLM_Residual_Addition
        Llama_Attn
        Llama_MLP
    }

    class ComputeKernelPhase {
        <<enumeration>>
        FWD
        BCKWD
        INFERENCE_TOKENGEN
        INFERENCE_PREFILL
    }

    ComputeKernel --> ComputeKernelType : type
    ComputeKernel --> ComputeKernelPhase : phase
```
Sources: [astra-sim/common/AstraComputeAPI.hh:19-37](), [astra-sim/common/AstraComputeAPI.cc:10-29]()

### Kernel Types and Attributes

Each kernel type has specific attributes stored in the `attributes` map. Factory methods like `create_llm_rmsnorm` [astra-sim/common/AstraComputeAPI.cc:10-14]() and `create_llama_attn` [astra-sim/common/AstraComputeAPI.cc:20-24]() populate these attributes automatically.

| Kernel Type | Required Attributes |
|-------------|---------------------|
| `LLM_RMSNorm` | batch, seq_len, n_embed |
| `LLM_Residual_Addition` | batch, seq_len, n_embed |
| `Llama_Attn` | batch, seq_len, max_seq_len, n_embed, num_heads, tensor_parallelism |
| `Llama_MLP` | batch, seq_len, n_embed, num_heads, tensor_parallelism |

Sources: [astra-sim/common/AstraComputeAPI.cc:10-29]()

### Execution Models

The `AstraComputeAPI` [astra-sim/common/AstraComputeAPI.hh:42-58]() supports two execution models:

1.  **Synchronous (Blocking)**: `get_static_runtime(ComputeKernel &kernel)` [astra-sim/common/AstraComputeAPI.hh:46-48]() returns the compute delay immediately.
2.  **Asynchronous (Callback)**: `simulate(...)` [astra-sim/common/AstraComputeAPI.hh:51-55]() allows the backend to simulate execution asynchronously and invoke a `msg_handler` upon completion.

---

## AstraRemoteMemoryAPI Interface

The `AstraRemoteMemoryAPI` [astra-sim/common/AstraRemoteMemoryAPI.hh:16-22]() defines the contract for memory system backends.

### Core Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `set_sys` | Associates a `Sys` engine instance with a specific ID in the memory backend | `int id`, `Sys* sys` |
| `issue` | Issues a memory request for a specific tensor size | `uint64_t tensor_size`, `WorkloadLayerHandlerData* wlhd` |

Sources: [astra-sim/common/AstraRemoteMemoryAPI.hh:19-21]()

---

## Integration and Logging

ASTRA-sim utilizes a centralized logging system via `LoggerFactory` [astra-sim/common/Logging.hh:14-26]() to provide observability across backend implementations. Backends can retrieve loggers using `LoggerFactory::get_logger(logger_name)` [astra-sim/common/Logging.cc:8-28]().

Command line arguments for configuring these backends (e.g., `--network-configuration`, `--remote-memory-configuration`, `--compute-scale`) are managed by the `CmdLineParser` [astra-sim/network_frontend/analytical/common/CmdLineParser.cc:18-44]().

### Backend Initialization Data Flow

Title: System and Backend Initialization
```mermaid
graph TD
    A["CmdLineParser::parse()"] --> B["LoggerFactory::init()"]
    A --> C["Backend Selection"]
    C --> D["AstraNetworkAPI Instance"]
    C --> E["AstraRemoteMemoryAPI Instance"]
    C --> F["AstraComputeAPI Instance"]
    D & E & F --> G["Sys::Sys() Constructor"]
```
Sources: [astra-sim/network_frontend/analytical/common/CmdLineParser.cc:46-56](), [astra-sim/common/Logging.cc:30-36]()

---

# Page: Analytical Network Backend

# Analytical Network Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim/network_frontend/analytical/common/CallbackTracker.cc](astra-sim/network_frontend/analytical/common/CallbackTracker.cc)
- [astra-sim/network_frontend/analytical/common/CallbackTrackerEntry.cc](astra-sim/network_frontend/analytical/common/CallbackTrackerEntry.cc)
- [astra-sim/network_frontend/analytical/common/ChunkIdGenerator.cc](astra-sim/network_frontend/analytical/common/ChunkIdGenerator.cc)
- [astra-sim/network_frontend/analytical/common/ChunkIdGeneratorEntry.cc](astra-sim/network_frontend/analytical/common/ChunkIdGeneratorEntry.cc)
- [astra-sim/network_frontend/analytical/common/CommonNetworkApi.cc](astra-sim/network_frontend/analytical/common/CommonNetworkApi.cc)
- [astra-sim/network_frontend/analytical/congestion_aware/CongestionAwareNetworkApi.cc](astra-sim/network_frontend/analytical/congestion_aware/CongestionAwareNetworkApi.cc)
- [astra-sim/network_frontend/analytical/congestion_aware/main.cc](astra-sim/network_frontend/analytical/congestion_aware/main.cc)
- [astra-sim/network_frontend/analytical/congestion_unaware/CongestionUnawareNetworkApi.cc](astra-sim/network_frontend/analytical/congestion_unaware/CongestionUnawareNetworkApi.cc)
- [astra-sim/network_frontend/analytical/congestion_unaware/main.cc](astra-sim/network_frontend/analytical/congestion_unaware/main.cc)
- [astra-sim/network_frontend/analytical/include/common/CallbackTracker.hh](astra-sim/network_frontend/analytical/include/common/CallbackTracker.hh)
- [astra-sim/network_frontend/analytical/include/common/CallbackTrackerEntry.hh](astra-sim/network_frontend/analytical/include/common/CallbackTrackerEntry.hh)
- [astra-sim/network_frontend/analytical/include/common/ChunkIdGenerator.hh](astra-sim/network_frontend/analytical/include/common/ChunkIdGenerator.hh)
- [astra-sim/network_frontend/analytical/include/common/ChunkIdGeneratorEntry.hh](astra-sim/network_frontend/analytical/include/common/ChunkIdGeneratorEntry.hh)
- [astra-sim/network_frontend/analytical/include/common/CmdLineParser.hh](astra-sim/network_frontend/analytical/include/common/CmdLineParser.hh)
- [astra-sim/network_frontend/analytical/include/common/CommonNetworkApi.hh](astra-sim/network_frontend/analytical/include/common/CommonNetworkApi.hh)
- [astra-sim/network_frontend/analytical/include/congestion_aware/CongestionAwareNetworkApi.hh](astra-sim/network_frontend/analytical/include/congestion_aware/CongestionAwareNetworkApi.hh)
- [astra-sim/network_frontend/analytical/include/congestion_unaware/CongestionUnawareNetworkApi.hh](astra-sim/network_frontend/analytical/include/congestion_unaware/CongestionUnawareNetworkApi.hh)

</details>



## Purpose and Scope

The Analytical Network Backend provides a fast, lightweight network simulation capability for ASTRA-sim. It implements the `AstraNetworkAPI` interface using analytical models and discrete-event simulation to estimate network communication latencies without the overhead of cycle-accurate simulation. This backend is suitable for rapid design space exploration and understanding workload characteristics when detailed network modeling is not required.

The analytical backend comes in two variants: **Congestion-Aware** and **Congestion-Unaware**, each offering different trade-offs between simulation accuracy and speed. Both variants utilize a common infrastructure for event management, command-line parsing, and callback tracking.

**Sources:** [astra-sim/network_frontend/analytical/congestion_aware/main.cc:1-47](), [astra-sim/network_frontend/analytical/congestion_unaware/main.cc:1-46]()

## Architecture Overview

The analytical backend consists of two main executable variants that share common infrastructure but differ in their network modeling approach. Both variants integrate with ASTRA-sim core through the standard `AstraNetworkAPI` interface.

```mermaid
graph TB
    subgraph "ASTRA-sim Core"
        Sys["Sys Engine (system/Sys.hh)"]
        Workload["Workload Layer (workload/Workload.hh)"]
    end
    
    subgraph "Analytical Backend Common"
        CommonAPI["CommonNetworkApi<br/>common/CommonNetworkApi.hh"]
        Tracker["CallbackTracker<br/>common/CallbackTracker.hh"]
        IdGen["ChunkIdGenerator<br/>common/ChunkIdGenerator.hh"]
        CmdParser["CmdLineParser<br/>common/CmdLineParser.hh"]
        EventQueue["EventQueue<br/>astra-network-analytical"]
    end
    
    subgraph "Congestion Unaware Variant"
        UnMain["main.cc<br/>congestion_unaware/"]
        UnAPI["CongestionUnawareNetworkApi<br/>(Implements AstraNetworkAPI)"]
    end
    
    subgraph "Congestion Aware Variant"
        AMain["main.cc<br/>congestion_aware/"]
        AAPI["CongestionAwareNetworkApi<br/>(Implements AstraNetworkAPI)"]
    end
    
    UnMain --> CmdParser
    AMain --> CmdParser
    
    UnMain --> UnAPI
    AMain --> AAPI
    
    UnAPI --"inherits"--> CommonAPI
    AAPI --"inherits"--> CommonAPI
    
    CommonAPI --> Tracker
    CommonAPI --> IdGen
    CommonAPI --> EventQueue
    
    UnAPI -.implements.-> Sys
    AAPI -.implements.-> Sys
    
    Sys --> Workload
```

**Diagram: Analytical Backend Architecture**

The architecture leverages inheritance to minimize code duplication. `CommonNetworkApi` implements standard methods like `sim_get_time()`, `sim_schedule()`, and `sim_recv()`, while the specific variants implement `sim_send()` according to their congestion models.

**Sources:** [astra-sim/network_frontend/analytical/include/common/CommonNetworkApi.hh:26-101](), [astra-sim/network_frontend/analytical/include/congestion_aware/CongestionAwareNetworkApi.hh:18-49](), [astra-sim/network_frontend/analytical/include/congestion_unaware/CongestionUnawareNetworkApi.hh:24-55]()

## Common Network Infrastructure

### CommonNetworkApi
The `CommonNetworkApi` class serves as the base for both analytical variants. It provides the glue between ASTRA-sim's `timespec_t` time representation and the analytical backend's `EventQueue`.

- **Time Management**: `sim_get_time()` retrieves the current time from the `EventQueue` and converts it to ASTRA-sim format [astra-sim/network_frontend/analytical/common/CommonNetworkApi.cc:71-78]().
- **Event Scheduling**: `sim_schedule()` calculates absolute event times and places them into the `EventQueue` [astra-sim/network_frontend/analytical/common/CommonNetworkApi.cc:80-94]().
- **Message Reception**: `sim_recv()` handles the logic for matching incoming messages with their corresponding `sim_send()` calls using the `CallbackTracker` [astra-sim/network_frontend/analytical/common/CommonNetworkApi.cc:96-139]().

### Callback Tracking and Chunk ID Generation
Because ASTRA-sim is a distributed simulation where `sim_send()` and `sim_recv()` may be called in any order across different NPUs, the backend must track pending operations.

- **ChunkIdGenerator**: Generates unique IDs for message chunks based on `(tag, src, dest, chunk_size)` to distinguish between multiple transfers between the same endpoints [astra-sim/network_frontend/analytical/include/common/ChunkIdGenerator.hh:21-62]().
- **CallbackTracker**: Stores `CallbackTrackerEntry` objects. It allows the backend to find the appropriate callback to trigger when a message transfer completes [astra-sim/network_frontend/analytical/include/common/CallbackTracker.hh:18-78]().
- **CallbackTrackerEntry**: Manages the state of a single transfer, including whether the send and receive callbacks have both been registered and whether the physical transmission is finished [astra-sim/network_frontend/analytical/include/common/CallbackTrackerEntry.hh:20-84]().

**Sources:** [astra-sim/network_frontend/analytical/common/CommonNetworkApi.cc:34-64](), [astra-sim/network_frontend/analytical/common/CallbackTrackerEntry.cc:12-60]()

## Congestion-Aware vs Congestion-Unaware Variants

### Congestion-Unaware Implementation
The `CongestionUnawareNetworkApi` variant calculates message latencies independently. It uses a simple topology model where communication time is typically calculated as `latency + (size / bandwidth)`.

- **Initialization**: Sets the static `EventQueue` and `Topology` pointers [astra-sim/network_frontend/analytical/include/congestion_unaware/CongestionUnawareNetworkApi.hh:31-31]().
- **Message Sending**: In `sim_send()`, it calculates the expected arrival time based on the topology's analytical model and schedules a `process_chunk_arrival` event [astra-sim/network_frontend/analytical/congestion_unaware/main.cc:63-64]().

### Congestion-Aware Implementation
The `CongestionAwareNetworkApi` variant tracks resource utilization (links, switches) within the topology. 

- **Chunk-Based Simulation**: It creates `Chunk` objects and passes them to the topology's `send()` method [astra-sim/network_frontend/analytical/congestion_aware/CongestionAwareNetworkApi.cc:65-75]().
- **Dynamic Latency**: The actual time taken for a message to arrive depends on other concurrent traffic sharing the same physical links [astra-sim/network_frontend/analytical/congestion_aware/CongestionAwareNetworkApi.cc:36-79]().

```mermaid
sequenceDiagram
    participant Sys as Sys Engine
    participant API as CongestionAwareNetworkApi
    participant Tracker as CallbackTracker
    participant Topo as Topology
    participant EQ as EventQueue

    Sys->>API: sim_send(dest, count, tag, handler)
    API->>Tracker: create_new_entry(tag, src, dest, count)
    API->>Topo: route(src, dest)
    API->>Topo: send(Chunk)
    Topo->>EQ: schedule_event(arrival_time)
    
    Note over EQ: Simulation advances...
    
    EQ->>API: process_chunk_arrival(args)
    API->>Tracker: search_entry(tag, src, dest, count)
    Tracker->>API: entry.invoke_send_handler()
    Tracker->>API: entry.invoke_recv_handler()
    API->>Sys: msg_handler(fun_arg)
```

**Diagram: Congestion-Aware Message Flow**

**Sources:** [astra-sim/network_frontend/analytical/congestion_aware/CongestionAwareNetworkApi.cc:36-79](), [astra-sim/network_frontend/analytical/common/CommonNetworkApi.cc:34-64]()

## Simulation Execution Flow

The analytical backend follows a consistent execution pattern:

1.  **Parsing**: `CmdLineParser` reads all configurations (workload, system, network, memory) [astra-sim/network_frontend/analytical/congestion_aware/main.cc:23-46]().
2.  **Setup**: The `EventQueue` is instantiated and assigned to the `Topology` and `NetworkApi` classes [astra-sim/network_frontend/analytical/congestion_aware/main.cc:51-65]().
3.  **Topology Construction**: The `construct_topology()` helper creates the network model based on the YAML configuration [astra-sim/network_frontend/analytical/congestion_aware/main.cc:55-56]().
4.  **NPU Instantiation**: For each NPU, a `Sys` object and a `NetworkApi` object are created [astra-sim/network_frontend/analytical/congestion_aware/main.cc:79-91]().
5.  **Launch**: `workload->fire()` is called for all NPUs to begin trace processing [astra-sim/network_frontend/analytical/congestion_aware/main.cc:94-96]().
6.  **Event Loop**: The main loop calls `event_queue->proceed()` until no more events remain [astra-sim/network_frontend/analytical/congestion_aware/main.cc:99-101]().

**Sources:** [astra-sim/network_frontend/analytical/congestion_aware/main.cc:21-111](), [astra-sim/network_frontend/analytical/congestion_unaware/main.cc:21-110]()

## Configuration and Parameters

The analytical backend utilizes `cxxopts` to manage a wide array of simulation parameters.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `workload-configuration` | String | Path to the Chakra execution trace |
| `system-configuration` | String | Path to the system layer JSON |
| `network-configuration` | String | Path to the analytical network YAML |
| `num-queues-per-dim` | Int | Parallel queues per network dimension |
| `comm-scale` | Double | Multiplier for communication latencies |
| `injection-scale` | Double | Multiplier for network injection bandwidth |
| `rendezvous-protocol` | Bool | Whether to use rendezvous for large messages |

**Sources:** [astra-sim/network_frontend/analytical/common/CmdLineParser.cc:18-56](), [astra-sim/network_frontend/analytical/congestion_aware/main.cc:27-46]()

## Network Topology Modeling

The topology is constructed using a `NetworkParser` which interprets the YAML configuration. Key properties extracted include:
- **NPU Count**: Total number of simulated endpoints [astra-sim/network_frontend/analytical/congestion_aware/main.cc:59-59]().
- **Dimensions**: Number of hierarchy levels (e.g., intra-node vs inter-node) [astra-sim/network_frontend/analytical/congestion_aware/main.cc:61-61]().
- **Bandwidth**: Extracted per dimension and exposed to the system layer via `get_BW_at_dimension()` [astra-sim/network_frontend/analytical/common/CommonNetworkApi.cc:141-146]().

**Sources:** [astra-sim/network_frontend/analytical/congestion_aware/main.cc:55-61](), [astra-sim/network_frontend/analytical/include/common/CommonNetworkApi.hh:96-100]()

---

# Page: NS-3 Network Backend

# NS-3 Network Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim/common/AstraNetworkAPI.hh](astra-sim/common/AstraNetworkAPI.hh)
- [astra-sim/network_frontend/ns3/AstraSimNetwork.cc](astra-sim/network_frontend/ns3/AstraSimNetwork.cc)
- [astra-sim/network_frontend/ns3/README.md](astra-sim/network_frontend/ns3/README.md)
- [astra-sim/network_frontend/ns3/entry.h](astra-sim/network_frontend/ns3/entry.h)
- [astra-sim/network_frontend/ns3/ns3_log_monkey_patch.h](astra-sim/network_frontend/ns3/ns3_log_monkey_patch.h)

</details>



The NS-3 network backend integrates the NS-3 discrete-event simulator with ASTRA-sim to provide detailed network simulation. It models RDMA queue pairs, packet-level network behavior, congestion, and physical network topologies. The backend implements the `AstraNetworkAPI` interface and coordinates simulation completion across multiple ranks.

For an overview of all available network backends, see page 3.

## Architecture and Integration

The NS-3 backend implements `AstraNetworkAPI` through the `ASTRASimNetwork` class defined in [astra-sim/network_frontend/ns3/AstraSimNetwork.cc:74-195](). This class bridges ASTRA-sim's system layer with the NS-3 simulator's event-driven network simulation.

### NS-3 Backend Component Architecture

```mermaid
graph TB
    subgraph "ASTRA-sim Core"
        Sys["Sys (per NPU)"]
        Workload["Workload"]
    end
    
    subgraph "NS-3 Backend Implementation"
        ASTRASimNetwork["ASTRASimNetwork<br/>(implements AstraNetworkAPI)"]
        CompTracker["NS3BackendCompletionTracker"]
        EntryFuncs["entry.h functions:<br/>send_flow()<br/>qp_finish()<br/>notify_sender_sending_finished()<br/>notify_receiver_receive_data()"]
    end
    
    subgraph "NS-3 Simulator"
        NS3Sim["ns3::Simulator"]
        RdmaDriver["RdmaDriver"]
        RdmaQP["RdmaQueuePair"]
        RdmaClient["RdmaClient"]
    end
    
    Sys --> ASTRASimNetwork
    Workload --> Sys
    
    ASTRASimNetwork --> CompTracker
    ASTRASimNetwork --> EntryFuncs
    
    EntryFuncs --> RdmaClient
    RdmaClient --> RdmaDriver
    RdmaDriver --> RdmaQP
    RdmaQP --> NS3Sim
    
    NS3Sim -.qp_finish callback.-> EntryFuncs
```

**Key Components:**

| Component | File | Purpose |
|-----------|------|---------|
| `ASTRASimNetwork` | [astra-sim/network_frontend/ns3/AstraSimNetwork.cc:74-195]() | Implements `AstraNetworkAPI` interface, handles `sim_send()`, `sim_recv()`, `sim_schedule()` |
| `NS3BackendCompletionTracker` | [astra-sim/network_frontend/ns3/AstraSimNetwork.cc:47-72]() | Tracks completion status across all ranks, stops simulation when all finish |
| `MsgEvent` | [astra-sim/network_frontend/ns3/entry.h:42-74]() | Represents send/recv operations with callback handlers |
| `send_flow()` | [astra-sim/network_frontend/ns3/entry.h:125-150]() | Triggers NS-3 to schedule RDMA queue pair transmission |
| `qp_finish()` | [astra-sim/network_frontend/ns3/entry.h:259-282]() | Callback invoked when RDMA queue pair completes |

Sources: [astra-sim/network_frontend/ns3/AstraSimNetwork.cc:1-315](), [astra-sim/network_frontend/ns3/entry.h:1-296](), [astra-sim/common/AstraNetworkAPI.hh:13-81]()

## RDMA Queue Pair Modeling

The NS-3 backend models network communication using RDMA (Remote Direct Memory Access) queue pairs. Each `sim_send()` call creates an `RdmaClient` instance in NS-3, which establishes a queue pair for packet-level simulation.

### RDMA Queue Pair Lifecycle

```mermaid
sequenceDiagram
    participant Sys as "Sys::generate_collective()"
    participant ASN as "ASTRASimNetwork::sim_send()"
    participant SF as "send_flow()"
    participant RCH as "RdmaClientHelper"
    participant RC as "RdmaClient"
    participant QP as "RdmaQueuePair"
    participant NS3 as "ns3::Simulator"
    
    Sys->>ASN: sim_send(dst_id, message_size, tag, callback)
    ASN->>SF: send_flow(src_id, dst_id, size, callback, tag)
    
    Note over SF: Allocate port number<br/>portNumber[src][dst]++
    SF->>SF: Create MsgEvent<br/>Register in sim_send_waiting_hash
    
    SF->>RCH: RdmaClientHelper(pg, src_addr, dst_addr, port, size, ...)
    RCH->>RC: Install on n.Get(src_id)
    RC->>QP: Create RdmaQueuePair
    QP->>NS3: Schedule packet transmission events
    
    NS3->>NS3: Simulate packet-level network
    NS3->>QP: Packets transmitted
    QP-->>SF: qp_finish(callback)
    SF->>SF: notify_sender_sending_finished()
    SF->>SF: notify_receiver_receive_data()
    SF->>Sys: msg_handler(fun_arg)
```

**Queue Pair Parameters:**

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `src_id`, `dst_id` | `sim_send()` args | Source and destination NPU IDs |
| `port`, `dport` | Allocated by backend | Port numbers for QP identification |
| `maxPacketCount` | `message_size` arg | Total bytes to transmit |
| `pg` | Fixed at 3 | Priority group |
| `has_win`, `maxBdp`, `pairBdp` | Network config | Flow control window size |

Sources: [astra-sim/network_frontend/ns3/entry.h:125-150](), [astra-sim/network_frontend/ns3/entry.h:259-282](), [astra-sim/network_frontend/ns3/AstraSimNetwork.cc:122-135]()

## Message Handling and Event Coordination

The NS-3 backend uses a complex message tracking system to coordinate between ASTRA-sim's system layer and NS-3's asynchronous event model. Messages may be sent before the receiver calls `sim_recv()`, requiring careful state management.

### Message Tracking Data Structures

```mermaid
graph TB
    subgraph "Message Event Tracking Maps"
        SSW["sim_send_waiting_hash<br/>map&lt;pair&lt;MsgEventKey,port&gt;, MsgEvent&gt;"]
        SRW["sim_recv_waiting_hash<br/>map&lt;MsgEventKey, MsgEvent&gt;"]
        RMS["received_msg_standby_hash<br/>map&lt;MsgEventKey, int bytes&gt;"]
        SPM["sender_src_port_map<br/>map&lt;pair&lt;port, pair&lt;src,dst&gt;&gt;, tag&gt;"]
    end
    
    subgraph "MsgEventKey Structure"
        KEY["MsgEventKey = pair&lt;tag, pair&lt;src_id, dst_id&gt;&gt;"]
    end
    
    subgraph "MsgEvent Structure"
        ME["MsgEvent:<br/>src_id, dst_id, type<br/>remaining_msg_bytes<br/>fun_arg, msg_handler"]
    end
    
    KEY --> SSW
    KEY --> SRW
    KEY --> RMS
    ME --> SSW
    ME --> SRW
```

**Data Structure Usage:**

| Map | Definition | Purpose |
|-----|------------|---------|
| `sim_send_waiting_hash` | [astra-sim/network_frontend/ns3/entry.h:103]() | Tracks pending sends; entries added by `send_flow()`, removed by `notify_sender_sending_finished()` |
| `sim_recv_waiting_hash` | [astra-sim/network_frontend/ns3/entry.h:116]() | Tracks expected receives; entries added by `sim_recv()`, removed when data arrives |
| `received_msg_standby_hash` | [astra-sim/network_frontend/ns3/entry.h:121]() | Buffers messages received before `sim_recv()` called; bytes added by `notify_receiver_receive_data()` |
| `sender_src_port_map` | [astra-sim/network_frontend/ns3/entry.h:87]() | Maps port numbers to tags; used in `qp_finish()` to identify message |

Sources: [astra-sim/network_frontend/ns3/entry.h:76-121]()

### sim_recv() Processing Logic

The `sim_recv()` method handles multiple scenarios depending on whether NS-3 has already received the message:

```mermaid
flowchart TD
    Start["sim_recv(message_size, src_id, tag)"] --> CreateKey["Create recv_event_key<br/>= (tag, (src_id, dst_id))"]
    CreateKey --> CheckStandby{"Key in<br/>received_msg_standby_hash?"}
    
    CheckStandby -->|Yes| GetBytes["received_bytes =<br/>received_msg_standby_hash[key]"]
    GetBytes --> CompareBytes{"received_bytes<br/>vs message_size"}
    
    CompareBytes -->|Equal| ExactMatch["Erase from standby<br/>Call msg_handler<br/>DONE"]
    CompareBytes -->|Greater| ExcessData["Reduce standby bytes<br/>Call msg_handler<br/>DONE"]
    CompareBytes -->|Less| PartialData["Erase from standby<br/>Update remaining_msg_bytes<br/>Add to sim_recv_waiting_hash"]
    
    CheckStandby -->|No| CheckWaiting{"Key in<br/>sim_recv_waiting_hash?"}
    CheckWaiting -->|No| NewWait["Add new MsgEvent to<br/>sim_recv_waiting_hash"]
    CheckWaiting -->|Yes| UpdateWait["Increment remaining_msg_bytes<br/>in existing MsgEvent"]
```

Sources: [astra-sim/network_frontend/ns3/AstraSimNetwork.cc:137-191]()

### notify_receiver_receive_data() Processing

When NS-3 completes a transmission via `qp_finish()`, it calls `notify_receiver_receive_data()` to update the receiver:

```mermaid
flowchart TD
    Start["notify_receiver_receive_data(src, dst, size, tag)"] --> CreateKey["Create recv_expect_event_key"]
    CreateKey --> CheckWaiting{"Key in<br/>sim_recv_waiting_hash?"}
    
    CheckWaiting -->|Yes| GetEvent["recv_expect_event =<br/>sim_recv_waiting_hash[key]"]
    GetEvent --> CompareSize{"size vs<br/>remaining_msg_bytes"}
    
    CompareSize -->|Equal| ExactRecv["Erase from waiting<br/>Call msg_handler"]
    CompareSize -->|Greater| ExcessRecv["Move excess to standby<br/>Erase from waiting<br/>Call msg_handler"]
    CompareSize -->|Less| PartialRecv["Reduce remaining_msg_bytes<br/>Update in waiting hash<br/>Do NOT call handler"]
    
    CheckWaiting -->|No| CheckStandby{"Key in<br/>received_msg_standby_hash?"}
    CheckStandby -->|No| NewStandby["Add to standby with size"]
    CheckStandby -->|Yes| IncrStandby["Increment bytes in standby"]
```

Sources: [astra-sim/network_frontend/ns3/entry.h:158-203]()

## Multi-Rank Simulation Coordination

NS-3 backend simulations run all ranks in a single process. The `NS3BackendCompletionTracker` coordinates simulation termination across ranks, as each `ASTRASimNetwork` instance only knows about its own rank's completion.

### NS3BackendCompletionTracker Implementation

```mermaid
classDiagram
    class NS3BackendCompletionTracker {
        -int num_unfinished_ranks_
        -vector~int~ completion_tracker_
        +NS3BackendCompletionTracker(num_ranks)
        +mark_rank_as_finished(rank)
    }
    
    class ASTRASimNetwork {
        -int rank
        -NS3BackendCompletionTracker* completion_tracker_
        +sim_notify_finished()
    }
    
    ASTRASimNetwork --> NS3BackendCompletionTracker : uses
    
    note for NS3BackendCompletionTracker "Created once in main()<br/>Shared by all ASTRASimNetwork instances"
```

**Completion Flow:**

1. Each rank's `Workload` completes its execution trace
2. `Sys` calls `network->sim_notify_finished()` on its `ASTRASimNetwork` instance [astra-sim/network_frontend/ns3/AstraSimNetwork.cc:83-100]()
3. `ASTRASimNetwork::sim_notify_finished()` calls `completion_tracker_->mark_rank_as_finished(rank)` [astra-sim/network_frontend/ns3/AstraSimNetwork.cc:98]()
4. `NS3BackendCompletionTracker` decrements `num_unfinished_ranks_` and checks if all ranks finished [astra-sim/network_frontend/ns3/AstraSimNetwork.cc:54-59]()
5. When all ranks finish: calls `Simulator::Stop()` and `Simulator::Destroy()`, then `exit(0)` [astra-sim/network_frontend/ns3/AstraSimNetwork.cc:63-65]()

Sources: [astra-sim/network_frontend/ns3/AstraSimNetwork.cc:47-72](), [astra-sim/network_frontend/ns3/AstraSimNetwork.cc:83-100]()

### Main Simulation Setup and Execution

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Parse as "parse_args()"
    participant Topo as "read_logical_topo_config()"
    participant Setup as "setup_ns3_simulation()"
    participant NetArr as "networks[num_npus]"
    participant SysArr as "systems[num_npus]"
    participant Sim as "ns3::Simulator"
    
    Main->>Parse: Read command line args
    Main->>Topo: Parse logical_topology_configuration<br/>Extract logical_dims, compute num_npus
    
    Note over Main: Create shared completion tracker<br/>new NS3BackendCompletionTracker(num_npus)
    
    loop For each npu_id in [0, num_npus)
        Main->>NetArr: networks[npu_id] = new ASTRASimNetwork(npu_id, tracker)
        Main->>SysArr: systems[npu_id] = new Sys(npu_id, configs, network, ...)
    end
    
    Main->>Setup: setup_ns3_simulation(network_configuration)
    Setup->>Setup: ReadConf(), SetConfig(), SetupNetwork(qp_finish)
    
    loop For each NPU
        Main->>SysArr: systems[i]->workload->fire()
    end
    
    Main->>Sim: Simulator::Run()
    Note over Sim: Event-driven simulation runs<br/>until all ranks call sim_notify_finished()
```

Sources: [astra-sim/network_frontend/ns3/AstraSimNetwork.cc:274-314](), [astra-sim/network_frontend/ns3/AstraSimNetwork.cc:215-242](), [astra-sim/network_frontend/ns3/entry.h:284-296]()

## Build Configuration

The NS-3 backend build process is managed by scripts that integrate ASTRA-sim core with the NS-3 submodule.

### Build Process

```mermaid
flowchart LR
    subgraph "Setup Phase"
        Proto["protoc et_def.proto<br/>Generate C++ from Chakra protobuf"]
    end
    
    subgraph "NS-3 Build Phase"
        NS3Conf["./ns3 configure --enable-mpi"]
        NS3Build["./ns3 build AstraSimNetwork"]
    end
    
    subgraph "Output"
        Exec["ns3.42-AstraSimNetwork-default<br/>or ns3.42-AstraSimNetwork-debug"]
    end
    
    Proto --> NS3Conf
    NS3Conf --> NS3Build
    NS3Build --> Exec
```

The build process involves compiling Chakra protobuf schemas and then using the NS-3 `waf` or `ns3` build tool to compile the `AstraSimNetwork` target. The `AstraSimNetwork.cc` file contains the main implementation of the API [astra-sim/network_frontend/ns3/AstraSimNetwork.cc:1-3]().

Sources: [astra-sim/network_frontend/ns3/AstraSimNetwork.cc:1-11](), [astra-sim/network_frontend/ns3/README.md:1-6]()

## Configuration and Execution

### Configuration Files

| Configuration | Purpose |
|---------------|---------|
| `NETWORK` | Network input file (e.g., `mix/config.txt`) containing topology parameters [astra-sim/network_frontend/ns3/README.md:2]() |
| `TOPOLOGY_FILE` | Physical topology description (links, switches, nodes) [astra-sim/network_frontend/ns3/README.md:2]() |
| `LOGICAL_TOPOLOGY` | Describes NPU usage and dimensions (e.g., {8,8} for 2D) [astra-sim/network_frontend/ns3/README.md:3-4]() |

**Logical Topology Mapping:**
The logical topology file is the source for the `physical_dims` vector. If this value is `{64}`, it allocates the first 64 NPUs. If it is `{8,8}`, it allocates 64 NPUs in a 2D arrangement, even if the physical topology defined in `TOPOLOGY_FILE` contains more nodes [astra-sim/network_frontend/ns3/README.md:3-4]().

Sources: [astra-sim/network_frontend/ns3/README.md:1-6]()

## Conclusion

The NS-3 Backend provides ASTRA-sim with detailed network simulation capabilities, enabling the study of network behavior with high fidelity. By leveraging the NS-3 simulator, the backend can model complex network topologies, congestion, and RDMA queue pair dynamics. The backend integrates through the `AstraNetworkAPI` interface [astra-sim/common/AstraNetworkAPI.hh:13-77](), using a completion tracker to manage the lifecycle of multi-rank simulations [astra-sim/network_frontend/ns3/AstraSimNetwork.cc:47-72]().

---

# Page: Garnet/gem5 Network Backend

# Garnet/gem5 Network Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/astra_garnet/build.sh](build/astra_garnet/build.sh)

</details>



## Purpose and Scope

This document details the gem5/Garnet network-on-chip simulator integration as a network backend for ASTRA-sim. It covers the unique symbolic linking build approach, the compilation process, and the integration architecture that enables ASTRA-sim to use gem5's Garnet network model for detailed cycle-accurate network simulation.

For information about the abstract backend API that Garnet implements, see [3.1 Backend API Interfaces](). For alternative network backend implementations, see [3.2 Analytical Network Backend]() and [3.3 NS-3 Network Backend]().

## Overview

The Garnet/gem5 backend integrates ASTRA-sim with gem5's Garnet network-on-chip (NoC) simulator to provide cycle-accurate network simulation. Unlike the analytical backends that use simplified network models and the NS-3 backend that focuses on datacenter-scale networks, the Garnet backend is designed for on-chip interconnect modeling with detailed router and link microarchitecture.

The integration leverages the `gem5_astra` external dependency, which is a fork of gem5 configured to work with ASTRA-sim's network API. This backend provides the highest simulation fidelity among the network backends at the cost of slower simulation speed.

**Key Characteristics:**
- **Simulation Fidelity**: Cycle-accurate NoC simulation with detailed router pipeline modeling.
- **Scope**: Network-on-chip interconnects, suitable for GPU/accelerator chip internal networks.
- **Performance**: Slowest simulation speed but highest accuracy.
- **Implementation**: Uses gem5's Garnet standalone configuration.

Sources: [build/astra_garnet/build.sh:7-12](), [build/astra_garnet/build.sh:44-45]()

## Build Process Architecture

The Garnet backend uses a unique symbolic linking strategy to integrate ASTRA-sim source code with the gem5 build system. This approach differs significantly from the analytical and NS-3 backends, which link against pre-compiled ASTRA-sim libraries.

### Build System Overview

```mermaid
graph TB
    ["build.sh"] -- "orchestrates" --> ["setup"]
    ["build.sh"] -- "orchestrates" --> ["compile"]
    
    subgraph "Setup Phase"
        ["setup"] --> ["mkdir -p BUILD_DIR"]
        ["setup"] --> ["mkdir -p RESULT_DIR"]
    end
    
    subgraph "Symbolic Linking Phase"
        ["compile"] --> ["ln -s ../../astra-sim system/astra-sim"]
        ["compile"] --> ["ln -s ../../../astra-sim system/collective/astra-sim"]
        ["compile"] --> ["ln -s ../../../astra-sim system/topology/astra-sim"]
        ["compile"] --> ["ln -s ../../../astra-sim system/memory/astra-sim"]
        ["compile"] --> ["ln -s ../../../astra-sim system/scheduling/astra-sim"]
        ["compile"] --> ["ln -s ../../astra-sim workload/astra-sim"]
    end
    
    subgraph "gem5 Compilation"
        ["build_Garnet_standalone.sh"] --> ["Garnet_standalone build"]
        ["Garnet_standalone build"] --> ["gem5.opt"]
    end
    
    subgraph "Cleanup Phase"
        ["gem5.opt"] -- "cp" --> ["BINARY in BUILD_DIR"]
        ["BINARY in BUILD_DIR"] --> ["rm symbolic links"]
    end
    
    ["workload/astra-sim"] --> ["build_Garnet_standalone.sh"]
```

**Diagram: Garnet Backend Build Flow**

Sources: [build/astra_garnet/build.sh:15-54]()

### Symbolic Linking Strategy

The build process creates temporary symbolic links from various ASTRA-sim subdirectories to the root `astra-sim` directory. This allows gem5's build system to include ASTRA-sim headers and source files directly as if they were part of the gem5 source tree.

**Symbolic Link Map:**

| Source Directory | Symbolic Link Target | Purpose |
|-----------------|---------------------|---------|
| `astra-sim/system/` | `../../astra-sim` | System layer access |
| `astra-sim/system/collective/` | `../../../astra-sim` | Collective communication |
| `astra-sim/system/topology/` | `../../../astra-sim` | Topology definitions |
| `astra-sim/system/memory/` | `../../../astra-sim` | Memory subsystem |
| `astra-sim/system/scheduling/` | `../../../astra-sim` | Scheduling system |
| `astra-sim/workload/` | `../../astra-sim` | Workload layer |

This linking structure enables gem5 to resolve ASTRA-sim include directives from multiple directory contexts during compilation.

Sources: [build/astra_garnet/build.sh:31-42]()

### Build Script Operations

The `build.sh` script provides three main operations:

#### Setup Function
The `setup` function [build/astra_garnet/build.sh:15-18]() creates the `build/` and `result/` directories for storing compilation artifacts and simulation outputs.

#### Compile Function

The `compile` function [build/astra_garnet/build.sh:30-54]() follows these steps:

1. **Navigate to ASTRA-sim directories and create symbolic links**: Creates links from 6 different locations in the ASTRA-sim tree back to the root `astra-sim` directory [build/astra_garnet/build.sh:31-42]().
2. **Execute gem5 build script**: Invokes `./my_scripts/build_Garnet_standalone.sh` in the `GEM5_DIR` [build/astra_garnet/build.sh:43-44]().
3. **Copy the resulting binary**: Copies the generated `gem5.opt` to the local `BUILD_DIR` [build/astra_garnet/build.sh:45]().
4. **Clean up symbolic links**: Removes all symbolic links to restore the directory state [build/astra_garnet/build.sh:46-52]().

#### Cleanup Functions

The script provides two cleanup operations:
- `cleanup` [build/astra_garnet/build.sh:20-25](): Removes local `BUILD_DIR` and the gem5 build directory.
- `cleanup_result` [build/astra_garnet/build.sh:27-29](): Removes simulation results.

Sources: [build/astra_garnet/build.sh:15-54]()

### Directory Structure

```mermaid
graph TB
    subgraph "ASTRA-sim Repository Root"
        ["build/astra_garnet/build.sh"]
        ["astra-sim/"]
        
        subgraph "External Dependencies"
            ["extern/network_backend/garnet/gem5_astra/"]
            ["my_scripts/build_Garnet_standalone.sh"]
        end
        
        subgraph "Build Artifacts"
            ["build/astra_garnet/build/gem5.opt"]
            ["build/astra_garnet/result/"]
        end
    end
    
    ["build/astra_garnet/build.sh"] -- "references" --> ["astra-sim/"]
    ["build/astra_garnet/build.sh"] -- "references" --> ["extern/network_backend/garnet/gem5_astra/"]
    ["extern/network_backend/garnet/gem5_astra/"] -- "contains" --> ["my_scripts/build_Garnet_standalone.sh"]
    
    ["build/astra_garnet/build.sh"] -- "creates" --> ["build/astra_garnet/build/gem5.opt"]
    ["build/astra_garnet/build.sh"] -- "creates" --> ["build/astra_garnet/result/"]
```

**Diagram: Garnet Backend Directory Organization**

Sources: [build/astra_garnet/build.sh:4-12]()

## Integration Architecture

The Garnet backend must implement the `AstraNetworkAPI` interface to fulfill the contract expected by ASTRA-sim's System layer. 

```mermaid
graph TB
    subgraph "ASTRA-sim Core (System Layer)"
        ["Sys Class"]
        ["AstraNetworkAPI Interface"]
    end
    
    subgraph "Garnet Backend Implementation"
        ["GarnetNetworkAPI"] -- "implements" --> ["AstraNetworkAPI Interface"]
        ["GarnetNetworkAPI"] -- "wraps" --> ["gem5 Event Queue"]
    end
    
    subgraph "gem5 Garnet Simulator"
        ["Garnet_standalone"]
        ["Network Router Models"]
        ["Virtual Channels"]
    end
    
    ["Sys Class"] -- "calls" --> ["GarnetNetworkAPI::sim_send"]
    ["Sys Class"] -- "calls" --> ["GarnetNetworkAPI::sim_recv"]
    ["GarnetNetworkAPI"] -- "schedules" --> ["Garnet_standalone"]
    ["Garnet_standalone"] -- "updates" --> ["Network Router Models"]
```

**Diagram: Garnet Backend Integration Conceptual Architecture**

The integration architecture relies on the `Garnet_standalone` binary, which acts as the main entry point. During simulation:
1. ASTRA-sim's `Sys` class issues communication requests via the `AstraNetworkAPI`.
2. The Garnet implementation translates these into gem5 packets.
3. The gem5 discrete-event engine simulates the NoC traversal (routers, links, virtual channels).
4. Upon packet arrival at the destination, gem5 triggers a callback that ASTRA-sim uses to mark the communication as complete.

Sources: [build/astra_garnet/build.sh:9](), [build/astra_garnet/build.sh:44]()

## Comparison with Other Backends

The Garnet backend occupies a distinct niche compared to the analytical and NS-3 backends:

| Characteristic | Analytical | NS-3 | Garnet/gem5 |
|---------------|-----------|------|-------------|
| **Simulation Type** | Fast analytical model | Detailed discrete-event | Cycle-accurate |
| **Network Scope** | Abstract topology | Datacenter RDMA | Network-on-chip |
| **Build Approach** | Static library linking | Static library linking | Symbolic link + integrated build |
| **Simulation Speed** | Fastest | Medium | Slowest |
| **Fidelity** | Low | High | Highest |
| **Use Case** | Fast iteration, exploration | Datacenter network effects | On-chip interconnect design |

Sources: [build/astra_garnet/build.sh:1-70]()

## Build Commands

To build the Garnet backend:

```bash
cd build/astra_garnet
./build.sh --compile
```

To clean build artifacts:

```bash
./build.sh --clean
```

To clean both build artifacts and simulation results:

```bash
./build.sh --clean-result
```

The resulting `gem5.opt` binary will be placed in `build/astra_garnet/build/` and can be used to run ASTRA-sim simulations with the Garnet network model.

Sources: [build/astra_garnet/build.sh:58-69]()

---

# Page: Memory and Compute Backends

# Memory and Compute Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim/common/AstraComputeAPI.cc](astra-sim/common/AstraComputeAPI.cc)
- [astra-sim/common/AstraComputeAPI.hh](astra-sim/common/AstraComputeAPI.hh)
- [astra-sim/system/MemBus.cc](astra-sim/system/MemBus.cc)
- [astra-sim/system/MemMovRequest.cc](astra-sim/system/MemMovRequest.cc)
- [astra-sim/system/MemMovRequest.hh](astra-sim/system/MemMovRequest.hh)
- [astra-sim/system/Roofline.cc](astra-sim/system/Roofline.cc)
- [astra-sim/system/Roofline.hh](astra-sim/system/Roofline.hh)
- [examples/remote_memory/analytical/no_memory_expansion.json](examples/remote_memory/analytical/no_memory_expansion.json)

</details>



## Purpose and Scope

This document describes the memory and compute backend APIs in ASTRA-sim, which provide abstraction layers for simulating compute operations and remote memory accesses. These pluggable backends enable users to model hardware accelerator behavior and memory subsystems with varying levels of fidelity, including support for LLM-specific kernels and analytical roofline modeling.

## Overview

The memory and compute backends follow a pluggable architecture pattern, allowing ASTRA-sim core to remain independent of specific simulation implementations. The system defines abstract API interfaces that backend implementations must satisfy:

- **AstraComputeAPI**: Simulates compute operations (GEMM, attention, normalization, etc.).
- **AstraRemoteMemoryAPI**: Simulates remote memory accesses across the network.

```mermaid
graph TB
    subgraph "ASTRA-sim Core"
        Sys["[Sys] Engine"]
        Workload["[Workload] Manager"]
    end
    
    subgraph "Backend API Interfaces"
        ComputeAPI["[AstraComputeAPI]<br/>(abstract)"]
        MemAPI["AstraRemoteMemoryAPI<br/>(abstract)"]
    end
    
    subgraph "Compute Backend Implementations"
        StaticCompute["Static Runtime Model"]
        AsyncCompute["Asynchronous Simulation"]
        RooflineCompute["[Roofline] Model"]
    end
    
    subgraph "Memory Backend Implementations"
        AnalyticalMem["Analytical Memory Backend<br/>astra-memory-analytical"]
        MemBus["[MemBus] Modeling"]
    end
    
    Sys --> ComputeAPI
    Sys --> MemAPI
    Workload --> ComputeAPI
    
    ComputeAPI -.implements.- StaticCompute
    ComputeAPI -.implements.- AsyncCompute
    ComputeAPI -.implements.- RooflineCompute
    
    MemAPI -.implements.- AnalyticalMem
```

**Diagram: Memory and Compute Backend Architecture Overview**

Sources: [astra-sim/common/AstraComputeAPI.hh:42-58](), [astra-sim/system/MemBus.hh:1-35](), [astra-sim/system/Roofline.hh:11-21]()

## Compute Backend API

### AstraComputeAPI Interface

The `AstraComputeAPI` abstract class defines the contract for compute backend implementations. It provides two execution modes:

1. **Static Runtime**: Returns precomputed execution time synchronously via `get_static_runtime`.
2. **Asynchronous Simulation**: Simulates execution via `simulate` and invokes a callback upon completion.

```mermaid
classDiagram
    class AstraComputeAPI {
        <<abstract>>
        +get_static_runtime(ComputeKernel) timespec_t
        +simulate(ComputeKernel, Sys*, callback, metadata) void
    }
    
    class ComputeKernel {
        +ComputeKernelType type
        +ComputeKernelPhase phase
        +unordered_map~string,string~ attributes
        +create_llm_rmsnorm() ComputeKernel$
        +create_llama_attn() ComputeKernel$
        +create_llm_residual_addition() ComputeKernel$
        +create_llama_mlp() ComputeKernel$
    }
    
    class ComputeKernelSimulationMetaData {
        +timespec_t compute_delay
    }
    
    class Sys {
        <<core engine>>
    }
    
    AstraComputeAPI ..> ComputeKernel : uses
    AstraComputeAPI ..> ComputeKernelSimulationMetaData : uses
    AstraComputeAPI ..> Sys : calls back
```

**Diagram: AstraComputeAPI Class Structure**

The interface methods are defined at [astra-sim/common/AstraComputeAPI.hh:42-58]():

- `get_static_runtime(ComputeKernel &kernel)`: Returns a `timespec_t` representing the fixed execution time.
- `simulate(ComputeKernel &kernel, Sys *sys, void (*msg_handler)(void*), ComputeKernelSimulationMetaData* fun_arg)`: Schedules asynchronous execution. The backend is responsible for invoking `msg_handler` with the results stored in `fun_arg`.

Sources: [astra-sim/common/AstraComputeAPI.hh:38-58]()

### ComputeKernel Abstraction

The `ComputeKernel` class encapsulates compute operation metadata. It includes:

| Field | Type | Description |
|-------|------|-------------|
| `type` | `ComputeKernelType` | Kernel operation category (GEMM, Softmax, etc.) |
| `phase` | `ComputeKernelPhase` | Training/inference phase (FWD, BCKWD, PREFILL, etc.) |
| `attributes` | `std::unordered_map<string, string>` | Operation-specific parameters (batch size, seq length, etc.) |

**Kernel Types** (defined at [astra-sim/common/AstraComputeAPI.hh:19]()):
- `GEMM`, `Batch_GEMM`, `Softmax`
- `LLM_RMSNorm`, `LLM_Residual_Addition`
- `Llama_Attn`, `Llama_MLP`

**Kernel Phases** (defined at [astra-sim/common/AstraComputeAPI.hh:20]()):
- `FWD`, `BCKWD`
- `INFERENCE_TOKENGEN`, `INFERENCE_PREFILL`

Sources: [astra-sim/common/AstraComputeAPI.hh:19-32]()

### LLM Kernel Factory Methods

The `ComputeKernel` class provides static factory methods for creating specialized LLM operation kernels. These methods populate the `attributes` map with parameters required for modeling.

**RMSNorm Kernel** ([astra-sim/common/AstraComputeAPI.cc:10-14]()):
- Parameters: `batch`, `seq_len`, `n_embed`, `phase`.
- Implementation: Maps these to strings in the `attributes` map.

**Llama Attention Kernel** ([astra-sim/common/AstraComputeAPI.cc:20-24]()):
- Parameters: `batch`, `seq_len`, `max_seq_len`, `n_embed`, `num_heads`, `tensor_parallelism`, `phase`.

**Llama MLP Kernel** ([astra-sim/common/AstraComputeAPI.cc:25-29]()):
- Parameters: `batch`, `seq_len`, `n_embed`, `num_heads`, `tensor_parallelism`, `phase`.

Sources: [astra-sim/common/AstraComputeAPI.cc:10-29](), [astra-sim/common/AstraComputeAPI.hh:33-36]()

## Memory Backend Abstractions

### Memory Bus Modeling

ASTRA-sim models the local memory subsystem using the `MemBus` class. This class simulates the contention and latency of data movement between the NPU and the Memory Agent (MA).

- **LogGP Model**: Uses the `LogGP` class to model memory transfers with parameters $L$ (latency), $o$ (overhead), $g$ (gap), and $G$ (Gap per byte) [astra-sim/system/MemBus.cc:14-25]().
- **Shared Bus**: Can model a shared bus architecture where multiple requests contend for bandwidth if `model_shared_bus` is enabled [astra-sim/system/MemBus.cc:47-48]().
- **Transfer Directions**: Supports `send_from_NPU_to_MA` and `send_from_MA_to_NPU` [astra-sim/system/MemBus.cc:42-88]().

Sources: [astra-sim/system/MemBus.cc:14-88](), [astra-sim/system/MemBus.hh:1-35]()

### Memory Movement Requests

The `MemMovRequest` class tracks individual memory operations within the system.

- **Tracking**: It inherits from `Callable` and `SharedBusStat` to handle event callbacks and collect performance metrics like `total_transfer_queue_time` and `total_processing_time` [astra-sim/system/MemMovRequest.hh:17-52]().
- **Integration**: When a memory operation completes on the bus, `MemMovRequest::call` updates the statistics and notifies the associated `LogGP` instance [astra-sim/system/MemMovRequest.cc:40-56]().

Sources: [astra-sim/system/MemMovRequest.cc:14-56](), [astra-sim/system/MemMovRequest.hh:17-52]()

### Analytical Remote Memory Backend

The analytical remote memory backend models memory expansion or remote memory access (e.g., CXL-attached memory).

- **Configuration**: Managed via JSON files. For example, a configuration with no expansion is defined as `{"memory-type": "NO_MEMORY_EXPANSION"}` [examples/remote_memory/analytical/no_memory_expansion.json:1-3]().
- **Role**: It interfaces with the `Sys` layer to provide latency and bandwidth estimates for memory nodes encountered in Chakra execution traces.

## Roofline Modeling

ASTRA-sim includes a `Roofline` class to model the performance limits of compute units based on operational intensity.

- **Parameters**: Initialized with `bandwidth` and `peak_perf` [astra-sim/system/Roofline.cc:15-17]().
- **Performance Calculation**: The `get_perf` function calculates the achieved performance as $min(bandwidth \times operational\_intensity, peak\_perf)$ [astra-sim/system/Roofline.cc:23-25]().

```mermaid
graph LR
    subgraph "Roofline Model Logic"
        Input["Operational Intensity"]
        BW["[Roofline]::bandwidth"]
        Peak["[Roofline]::peak_perf"]
        Calc["min(BW * Input, Peak)"]
    end
    
    Input --> Calc
    BW --> Calc
    Peak --> Calc
    Calc --> Output["Achieved Performance (GFLOPS)"]
```

Sources: [astra-sim/system/Roofline.cc:13-26](), [astra-sim/system/Roofline.hh:11-21]()

## Integration and Data Flow

The following diagram illustrates how compute and memory operations flow from the Workload layer through the System layer to the respective backends.

```mermaid
sequenceDiagram
    participant W as [Workload]
    participant S as [Sys]
    participant C as [AstraComputeAPI]
    participant MB as [MemBus]
    participant R as [Roofline]
    
    W->>S: Issue COMP (Chakra Node)
    S->>C: simulate(ComputeKernel)
    C->>R: get_perf(intensity)
    R-->>C: performance_limit
    C-->>S: msg_handler(metadata)
    S-->>W: compute_complete
    
    W->>S: Issue MEM (Chakra Node)
    S->>MB: send_from_NPU_to_MA(bytes)
    MB->>MB: Model LogGP Contention
    MB-->>S: event_callback
    S-->>W: mem_complete
```

Sources: [astra-sim/common/AstraComputeAPI.hh:51-55](), [astra-sim/system/MemBus.cc:42-48](), [astra-sim/system/Roofline.cc:23-25]()

---

# Page: Scheduling System

# Scheduling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim/system/CSVWriter.cc](astra-sim/system/CSVWriter.cc)
- [astra-sim/system/QueueLevelHandler.cc](astra-sim/system/QueueLevelHandler.cc)
- [astra-sim/system/QueueLevelHandler.hh](astra-sim/system/QueueLevelHandler.hh)
- [astra-sim/system/QueueLevels.cc](astra-sim/system/QueueLevels.cc)
- [astra-sim/system/QueueLevels.hh](astra-sim/system/QueueLevels.hh)
- [astra-sim/system/Sys.cc](astra-sim/system/Sys.cc)
- [astra-sim/system/Sys.hh](astra-sim/system/Sys.hh)
- [astra-sim/system/Usage.cc](astra-sim/system/Usage.cc)
- [astra-sim/system/Usage.hh](astra-sim/system/Usage.hh)
- [astra-sim/system/UsageTracker.cc](astra-sim/system/UsageTracker.cc)
- [astra-sim/system/UsageTracker.hh](astra-sim/system/UsageTracker.hh)
- [astra-sim/system/WorkloadLayerHandlerData.hh](astra-sim/system/WorkloadLayerHandlerData.hh)
- [astra-sim/system/scheduling/OfflineGreedy.cc](astra-sim/system/scheduling/OfflineGreedy.cc)
- [astra-sim/system/scheduling/OfflineGreedy.hh](astra-sim/system/scheduling/OfflineGreedy.hh)

</details>



The ASTRA-sim Scheduling System implements a multi-level scheduling architecture that controls when and how collective communication operations execute. The system operates at three distinct levels:

1.  **Ready List Scheduling**: Determines when streams move from `ready_list` to `active_Streams` based on `SchedulingPolicy` (FIFO/LIFO/EXPLICIT).
2.  **Per-Queue Scheduling**: Controls concurrent stream execution within each network queue via `SchedulerUnit`.
3.  **Inter-Dimension Scheduling**: Determines the order in which network dimensions are traversed during multi-dimensional collectives (e.g., `OfflineGreedy`).

This hierarchical approach enables fine-grained control over resource utilization across multiple network dimensions while respecting system-wide and per-queue concurrency limits.

## System Architecture

The scheduling system's core components are distributed across `Sys`, `SchedulerUnit`, `QueueLevels`, and `OfflineGreedy`. Each component manages a different aspect of stream scheduling and execution.

### Scheduling Component Interaction
Title: Scheduling System Components and Data Flow
```mermaid
graph TB
    subgraph "Sys [astra-sim/system/Sys.hh]"
        READY["ready_list<br/>list&lt;BaseStream*&gt;"]
        ACTIVE["active_Streams<br/>map&lt;int, list&lt;BaseStream*&gt;&gt;"]
        PRIORITY["stream_priorities<br/>map&lt;int, list&lt;int&gt;&gt;"]
        SCHED_POL["scheduling_policy<br/>FIFO/LIFO/EXPLICIT"]
    end
    
    subgraph "SchedulerUnit [astra-sim/system/Sys.hh]"
        MAX_RUN["max_running_streams"]
        READY_THRESH["ready_list_threshold"]
        QUEUE_THRESH["queue_threshold"]
        RUNNING["running_streams<br/>map&lt;int, int&gt;"]
    end
    
    subgraph "OfflineGreedy [astra-sim/system/scheduling/OfflineGreedy.hh]"
        DIM_TIME["dim_elapsed_time<br/>vector&lt;DimElapsedTime&gt;"]
        CHUNK_MAP["chunk_schedule<br/>static map"]
    end
    
    subgraph "QueueLevels [astra-sim/system/QueueLevels.hh]"
        QUEUE_SEL["get_next_queue_at_level()"]
    end
    
    READY -->|"schedule()"| ACTIVE
    ACTIVE -->|"init()"| RUNNING
    SCHED_POL -->|"controls"| READY
    MAX_RUN -->|"limits"| READY
    READY_THRESH -->|"triggers"| READY
    QUEUE_THRESH -->|"limits"| RUNNING
    DIM_TIME -->|"orders"| CHUNK_MAP
```
Sources: [astra-sim/system/Sys.hh:288-318](), [astra-sim/system/Sys.hh:35-61](), [astra-sim/system/scheduling/OfflineGreedy.hh:16-46]()

## Scheduling Policies

ASTRA-sim implements scheduling policies at multiple levels, each controlling different aspects of stream execution.

### Level 1: Ready List Scheduling (`SchedulingPolicy`)

The `scheduling_policy` field in `Sys` controls how streams are selected from `ready_list` and moved to `active_Streams`:

| Policy | Description | Implementation in `Sys::schedule()` |
| :--- | :--- | :--- |
| `FIFO` | First-In-First-Out | Streams scheduled from `ready_list.begin()` |
| `LIFO` | Last-In-First-Out | Streams scheduled from `ready_list.end()` |
| `EXPLICIT` | Priority-based | Streams sorted by priority before scheduling |
| `None` | No specific policy | Default to FIFO behavior |

Configured via `"scheduling-policy"` field in system configuration JSON.

### Level 2: Intra-Dimension Scheduling

Controls stream ordering within a single network dimension. Currently, the primary mechanism is the `queue_threshold` parameter in `SchedulerUnit`, which limits concurrent streams per queue [astra-sim/system/Sys.cc:53-53](). Queue selection within a dimension is handled by `QueueLevels::get_next_queue_at_level()` [astra-sim/system/QueueLevels.cc:34-37]().

### Level 3: Inter-Dimension Scheduling (`InterDimensionScheduling`)

Determines the order in which network dimensions are traversed during multi-dimensional collective operations:

| Policy | Description | Use Case |
| :--- | :--- | :--- |
| `Ascending` | Traverse dimensions 0→N | Default for most collectives |
| `OnlineGreedy` | Dynamic per-stream selection | Adaptive load balancing |
| `RoundRobin` | Round-robin dimension rotation | Fair dimension access |
| `OfflineGreedy` | Pre-computed optimal order | Static load balancing with fixed chunks |
| `OfflineGreedyFlex` | Dynamic chunk size adjustment | Adaptive load balancing with variable chunks |

The `inter_dimension_scheduling` field in `Sys` is set during initialization and affects how `generate_collective()` creates collective phases [astra-sim/system/Sys.cc:746-752]().

Sources: [astra-sim/system/Sys.hh:292-294](), [astra-sim/system/Sys.cc:325-336](), [astra-sim/system/QueueLevels.cc:34-37](), [astra-sim/system/scheduling/OfflineGreedy.cc:87-93]()

## SchedulerUnit: Per-Queue Stream Management

The `SchedulerUnit` class manages concurrent stream execution within individual network queues. It enforces per-queue concurrency limits and tracks dimension-level performance metrics.

### SchedulerUnit Class Structure
Title: SchedulerUnit and Sys Relationship
```mermaid
classDiagram
    class SchedulerUnit {
        +Sys* sys
        +int max_running_streams
        +int ready_list_threshold
        +int queue_threshold
        +map~int,int~ running_streams
        +map~int,list~BaseStream*~::iterator~ stream_pointer
        +vector~Tick~ latency_per_dimension
        +vector~double~ total_chunks_per_dimension
        +vector~uint64_t~ total_active_chunks_per_dimension
        +map~int,int~ queue_id_to_dimension
        +vector~UsageTracker~ usage
        +notify_stream_added(int vnet)
        +notify_stream_added_into_ready_list()
        +notify_stream_removed(int vnet, Tick running_time)
        +get_average_latency_per_dimension()
    }
    
    class Sys {
        +list~BaseStream*~ ready_list
        +map~int,list~BaseStream*~~ active_Streams
        +int first_phase_streams
        +int total_running_streams
    }
    
    SchedulerUnit --> Sys : manages
```
Sources: [astra-sim/system/Sys.hh:38-61](), [astra-sim/system/Sys.cc:45-128]()

### Threshold Parameters

| Parameter | Type | Purpose | Configured in Constructor |
| :--- | :--- | :--- | :--- |
| `max_running_streams` | `int` | Global limit on concurrent streams across all queues | `max_running` [astra-sim/system/Sys.cc:51-51]() |
| `ready_list_threshold` | `int` | Maximum streams in `ready_list` before scheduling triggered | `active_first_phase` [astra-sim/system/Sys.cc:52-52]() |
| `queue_threshold` | `int` | Maximum concurrent streams per queue | `concurrent_streams` [astra-sim/system/Sys.cc:53-53]() |

The `SchedulerUnit` is constructed in `Sys::Sys()` [astra-sim/system/Sys.cc:234-235]().

### Stream Lifecycle Management

*   **`notify_stream_added(int vnet)`**: Called when a stream is added to `active_Streams[vnet]`. Initializes up to `queue_threshold` streams from the queue by calling `stream->init()` [astra-sim/system/Sys.cc:74-87]().
*   **`notify_stream_added_into_ready_list()`**: Called when a stream is added to `ready_list`. Triggers `Sys::schedule()` if thresholds allow [astra-sim/system/Sys.cc:89-99]().
*   **`notify_stream_removed(int vnet, Tick running_time)`**: Called when a stream completes. Updates statistics (`latency_per_dimension`, `total_chunks_per_dimension`), decrements `running_streams[vnet]`, and may schedule additional streams from the queue or ready list [astra-sim/system/Sys.cc:101-128]().

Sources: [astra-sim/system/Sys.hh:38-61](), [astra-sim/system/Sys.cc:45-128](), [astra-sim/system/Sys.cc:234-235]()

## OfflineGreedy: Inter-Dimension Load Balancing

The `OfflineGreedy` class implements dimension ordering and chunk sizing for multi-dimensional collectives to balance load across network dimensions.

### Architecture and Global Coordination
Title: OfflineGreedy Load Balancing Logic
```mermaid
graph TB
    subgraph "OfflineGreedy Instance [astra-sim/system/scheduling/OfflineGreedy.cc]"
        DIM_TIME["dim_elapsed_time<br/>vector&lt;DimElapsedTime&gt;<br/>(per-instance state)"]
        DIM_BW["dim_BW<br/>vector&lt;double&gt;<br/>(from AstraNetworkAPI)"]
        DIM_SIZE["dim_size<br/>vector&lt;int&gt;<br/>(from physical_dims)"]
    end
    
    subgraph "Global Static Maps (Rank 0 Only)"
        CHUNK_SCHED["chunk_schedule<br/>static map&lt;chunk_id, vector&lt;int&gt;&gt;"]
        SCHED_CONSUMER["schedule_consumer<br/>static map&lt;chunk_id, int&gt;"]
        GLOBAL_CHUNK["global_chunk_size<br/>static map&lt;chunk_id, uint64_t&gt;"]
    end
    
    DIM_TIME -->|"sorted by elapsed_time"| CHUNK_SCHED
    DIM_BW -->|"used in chunk size calc"| GLOBAL_CHUNK
    DIM_SIZE -->|"used in chunk size calc"| GLOBAL_CHUNK
    
    CHUNK_SCHED -->|"dimension order"| SCHED_CONSUMER
    SCHED_CONSUMER -->|"ref count across ranks"| CHUNK_SCHED
```
Sources: [astra-sim/system/scheduling/OfflineGreedy.hh:16-46](), [astra-sim/system/scheduling/OfflineGreedy.cc:17-19]()

The `OfflineGreedy` uses static maps to ensure all ranks use the same chunk schedule. Only rank 0 computes the schedule; other ranks retrieve it from the static maps [astra-sim/system/scheduling/OfflineGreedy.cc:94-112]().

### Load Balancing Algorithm

The `get_chunk_scheduling()` method implements the core scheduling logic [astra-sim/system/scheduling/OfflineGreedy.cc:87-332]():

1.  **Sort Dimensions by Load**: Dimensions are sorted by `elapsed_time` [astra-sim/system/scheduling/OfflineGreedy.cc:116-119]().
2.  **Calculate Chunk Size (OfflineGreedyFlex)**: Computes a chunk size that equalizes load between dimensions based on bandwidth and topology [astra-sim/system/scheduling/OfflineGreedy.cc:135-158]().
3.  **Update Load Tracking**: After determining the order, it updates `elapsed_time` for the chosen dimensions to reflect the added load.

### Chunk Size Calculation

The `get_chunk_size_from_elapsed_time()` method converts elapsed time difference to data size [astra-sim/system/scheduling/OfflineGreedy.cc:63-78]():

*   **For Reduce-Scatter**: `result = ((elapsed_time * (dim_BW[dim] / dim_BW[0])) / (((double)(dim_size[dim] - 1)) / (dim_size[dim]))) * 1048576` [astra-sim/system/scheduling/OfflineGreedy.cc:66-71]().
*   **For All-Gather**: `result = ((elapsed_time * (dim_BW[dim] / dim_BW[0])) / (((double)(dim_size[dim] - 1)) / (1))) * 1048576` [astra-sim/system/scheduling/OfflineGreedy.cc:72-77]().

Sources: [astra-sim/system/scheduling/OfflineGreedy.cc:63-78](), [astra-sim/system/scheduling/OfflineGreedy.cc:87-128](), [astra-sim/system/scheduling/OfflineGreedy.cc:17-19]()

## Queue Allocation and Management

The scheduling system partitions the network into queues based on physical dimensions. Each dimension has a set number of queues, and streams are assigned to these based on their collective phases.

### Queue Initialization

During `Sys` construction, queues are mapped to dimensions [astra-sim/system/Sys.cc:58-71](). The `SchedulerUnit` maintains this mapping in `queue_id_to_dimension`.

### Queue Selection via QueueLevels

The `QueueLevels` class manages multiple `QueueLevelHandler` instances to distribute streams across available virtual networks (VNETs) [astra-sim/system/QueueLevels.hh:17-32]().

| Method | Purpose | Implementation |
| :--- | :--- | :--- |
| `get_next_queue_id()` | Round-robin VNET selection | `allocator++ % queues.size()` [astra-sim/system/QueueLevelHandler.cc:24-40]() |
| `get_next_queue_id_first()` | Select from first half of queues | `first_allocator++` [astra-sim/system/QueueLevelHandler.cc:42-54]() |
| `get_next_queue_id_last()` | Select from second half of queues | `last_allocator++` [astra-sim/system/QueueLevelHandler.cc:56-68]() |

Sources: [astra-sim/system/QueueLevels.cc:34-47](), [astra-sim/system/QueueLevelHandler.cc:24-68](), [astra-sim/system/Sys.cc:58-71]()

## Performance Tracking and Usage

The system tracks resource utilization via the `UsageTracker` and `Usage` classes.

### Metric Updates

*   **Utilization**: When the first chunk becomes active in a dimension, `increase_usage()` is called [astra-sim/system/Sys.cc:74-78](). When the last chunk completes, `decrease_usage()` is called [astra-sim/system/Sys.cc:101-105]().
*   **Usage Tracking**: The `UsageTracker` records levels and timestamps [astra-sim/system/UsageTracker.cc:18-34]().
*   **Reporting**: Results can be reported as percentages over specific cycle intervals [astra-sim/system/UsageTracker.cc:55-85]().

Sources: [astra-sim/system/UsageTracker.cc:12-85](), [astra-sim/system/Usage.cc:10-14](), [astra-sim/system/Sys.cc:74-87](), [astra-sim/system/Sys.cc:101-128]()

---

# Page: Statistics and Observability

# Statistics and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim/system/CSVWriter.hh](astra-sim/system/CSVWriter.hh)
- [astra-sim/system/CollectivePlan.cc](astra-sim/system/CollectivePlan.cc)
- [astra-sim/system/NetworkStat.hh](astra-sim/system/NetworkStat.hh)
- [astra-sim/system/SharedBusStat.hh](astra-sim/system/SharedBusStat.hh)
- [astra-sim/system/StreamStat.hh](astra-sim/system/StreamStat.hh)
- [astra-sim/system/Usage.cc](astra-sim/system/Usage.cc)
- [astra-sim/system/Usage.hh](astra-sim/system/Usage.hh)
- [astra-sim/system/UsageTracker.cc](astra-sim/system/UsageTracker.cc)
- [astra-sim/system/UsageTracker.hh](astra-sim/system/UsageTracker.hh)
- [astra-sim/workload/LocalMemUsageTracker.cc](astra-sim/workload/LocalMemUsageTracker.cc)
- [astra-sim/workload/LocalMemUsageTracker.hh](astra-sim/workload/LocalMemUsageTracker.hh)
- [astra-sim/workload/Statistics.cc](astra-sim/workload/Statistics.cc)
- [astra-sim/workload/Statistics.hh](astra-sim/workload/Statistics.hh)
- [examples/system/native_collectives/Ring_4chunks.json](examples/system/native_collectives/Ring_4chunks.json)

</details>



## Purpose and Scope

This document describes ASTRA-sim's statistics collection and observability infrastructure, which captures execution metrics, performance characteristics, and memory usage patterns during simulation. The statistics system provides per-operation timing, roofline analysis, compute-communication overlap quantification, and memory usage tracking with visualization outputs.

For information about the workload execution model that generates these statistics, see [Workload Layer](). For scheduling metrics and policies, see [Scheduling System]().

---

## Statistics System Architecture

ASTRA-sim's observability infrastructure consists of two primary subsystems: the `Statistics` class for operation timing and performance metrics, and the `LocalMemUsageTracker` for memory usage monitoring. Both systems operate in parallel during simulation, collecting data that is post-processed and reported at completion.

```mermaid
graph TB
    subgraph "Workload Execution"
        Node["ETFeederNode<br/>COMP/COMM/MEM nodes"]
        Workload["Workload::fire()<br/>Workload::call()"]
    end
    
    subgraph "Statistics Collection"
        Stats["Statistics<br/>(Statistics.hh:20)"]
        RecordStart["record_start()<br/>(Statistics.cc:29-36)"]
        RecordEnd["record_end()<br/>(Statistics.cc:38-42)"]
        OpStats["OperatorStatistics<br/>per NodeId<br/>(Statistics.hh:22-66)"]
    end
    
    subgraph "Memory Tracking"
        MemTracker["LocalMemUsageTracker<br/>(LocalMemUsageTracker.hh:28)"]
        RecordMemStart["recordStart()<br/>(LocalMemUsageTracker.cc:152-159)"]
        RecordMemEnd["recordEnd()<br/>(LocalMemUsageTracker.cc:161-175)"]
        RecordReads["recordReads()<br/>(LocalMemUsageTracker.cc:42-99)"]
        RecordWrites["recordWrites()<br/>(LocalMemUsageTracker.cc:101-150)"]
    end
    
    subgraph "Post-Processing"
        PostProcess["post_processing()<br/>(Statistics.cc:268-291)"]
        ExtractType["extract_type_time()<br/>(Statistics.cc:77-89)"]
        ExtractOverlap["extract_comp_comm_overlap()<br/>(Statistics.cc:91-116)"]
        ExtractUtil["extract_utilizations()<br/>(Statistics.cc:222-266)"]
        BuildTimeline["buildMemoryTimeline()<br/>(LocalMemUsageTracker.cc:263-334)"]
    end
    
    subgraph "Output"
        Report["report()<br/>(Statistics.cc:144-220)"]
        DumpTrace["dumpMemoryTrace()<br/>(LocalMemUsageTracker.cc:248-261)"]
    end
    
    Node --> Workload
    Workload --> RecordStart
    Workload --> RecordEnd
    RecordStart --> OpStats
    RecordEnd --> OpStats
    OpStats --> Stats
    
    Workload --> RecordMemStart
    Workload --> RecordMemEnd
    RecordMemEnd --> RecordReads
    RecordMemEnd --> RecordWrites
    RecordReads --> MemTracker
    RecordWrites --> MemTracker
    
    Stats --> PostProcess
    PostProcess --> ExtractType
    PostProcess --> ExtractOverlap
    PostProcess --> ExtractUtil
    
    MemTracker --> BuildTimeline
    
    PostProcess --> Report
    BuildTimeline --> DumpTrace
```

**Sources:** [astra-sim/workload/Statistics.hh:20-110](), [astra-sim/workload/Statistics.cc:29-291](), [astra-sim/workload/LocalMemUsageTracker.hh:28-56](), [astra-sim/workload/LocalMemUsageTracker.cc:42-502]()

---

## Per-Operation Statistics Collection

### OperatorStatistics Structure

The `OperatorStatistics` class stores detailed metrics for individual operations in the execution trace. Each operation is classified by type and tracked from start to completion.

| Field | Type | Description |
|-------|------|-------------|
| `node_id` | `NodeId (uint64_t)` | Unique identifier from Chakra trace |
| `start_time` | `Tick` | Simulation tick when operation started |
| `end_time` | `Tick` | Simulation tick when operation completed |
| `type` | `OperatorType` | Classification: CPU, GPU, COMM, REMOTE_MEM, REPLAY, INVALID |
| `memory_utilization` | `optional<double>` | Memory subsystem utilization (roofline) |
| `compute_utilization` | `optional<double>` | Compute subsystem utilization (roofline) |
| `operation_intensity` | `optional<double>` | FLOPs per byte ratio (roofline) |
| `is_memory_bound` | `optional<bool>` | Whether operation is memory-bound (roofline) |
| `comm_size` | `optional<uint64_t>` | Communication data size in bytes |
| `network_bandwidth` | `optional<double>` | Achieved bandwidth in bytes/ns |

**Sources:** [astra-sim/workload/Statistics.hh:22-66]()

### Operation Type Classification

The system maps Chakra node types to internal statistics types during recording:

```mermaid
graph LR
    subgraph "Chakra Node Types"
        CompNode["COMP_NODE"]
        MemLoad["MEM_LOAD_NODE"]
        MemStore["MEM_STORE_NODE"]
        CommColl["COMM_COLL_NODE"]
        CommSend["COMM_SEND_NODE"]
        CommRecv["COMM_RECV_NODE"]
    end
    
    subgraph "OperatorStatistics::OperatorType"
        CPU["CPU"]
        GPU["GPU"]
        RemoteMem["REMOTE_MEM"]
        Comm["COMM"]
    end
    
    CompNode -->|"is_cpu_op() == true"| CPU
    CompNode -->|"is_cpu_op() == false"| GPU
    MemLoad --> RemoteMem
    MemStore --> RemoteMem
    CommColl --> Comm
    CommSend --> Comm
    CommRecv --> Comm
```

**Sources:** [astra-sim/workload/Statistics.cc:44-75]()

### Recording Mechanism

The `Statistics` class records operation lifecycles through two methods:

**`record_start(node, start_time)`** [astra-sim/workload/Statistics.cc:29-36]()
- Creates `OperatorStatistics` entry for the node ID
- Determines operator type via `get_operator_type()`
- Inserts into `start_times` multimap for temporal ordering

**`record_end(node, end_time)`** [astra-sim/workload/Statistics.cc:38-42]()
- Retrieves existing `OperatorStatistics` entry
- Updates `end_time` field
- Validates that start was previously recorded

**Sources:** [astra-sim/workload/Statistics.cc:29-42]()

---

## Time Aggregation and Interval Analysis

### Type-Based Time Extraction

The `extract_type_time()` method aggregates execution time by operator type, handling overlapping intervals correctly:

```mermaid
graph TB
    subgraph "Input: Per-Node Statistics"
        OpStats1["Node 1: GPU<br/>[100, 200]"]
        OpStats2["Node 2: GPU<br/>[150, 250]"]
        OpStats3["Node 3: COMM<br/>[120, 180]"]
    end
    
    subgraph "Grouping by Type"
        GPUIntervals["GPU intervals:<br/>[100,200], [150,250]"]
        COMMIntervals["COMM intervals:<br/>[120,180]"]
    end
    
    subgraph "Interval Merging"
        MergeFunc["_calculateTotalRuntimeFromIntervals()<br/>(Statistics.cc:118-142)"]
        SortedGPU["Sorted: [100,200], [150,250]"]
        MergedGPU["Merged: [100,250]<br/>Total: 150 ticks"]
    end
    
    subgraph "Output: type_time map"
        TypeTime["type_time[GPU] = 150<br/>type_time[COMM] = 60"]
    end
    
    OpStats1 --> GPUIntervals
    OpStats2 --> GPUIntervals
    OpStats3 --> COMMIntervals
    
    GPUIntervals --> MergeFunc
    COMMIntervals --> MergeFunc
    
    MergeFunc --> SortedGPU
    SortedGPU --> MergedGPU
    MergedGPU --> TypeTime
```

The interval merging algorithm [astra-sim/workload/Statistics.cc:118-142]():
1. Sorts intervals by start time
2. Iterates through sorted intervals
3. Merges overlapping intervals: if `start <= merged_end`, extend `merged_end`
4. Otherwise, adds completed interval to total and starts new interval
5. Returns total runtime excluding overlaps

**Sources:** [astra-sim/workload/Statistics.cc:77-142]()

### Compute-Communication Overlap Calculation

The `extract_comp_comm_overlap()` method quantifies parallelism between computation and communication:

```
overlap = type_time[GPU] + type_time[COMM] - wall_time
```

**Interpretation:**
- **overlap = 0**: No parallelism, operations are sequential
- **overlap > 0**: Operations overlapped in time
- Higher values indicate better parallelism

**Constraints:**
- Only calculated when both GPU and COMM operations exist [astra-sim/workload/Statistics.cc:107-110]()
- Requires merged intervals (type_time must be extracted first) [astra-sim/workload/Statistics.cc:111-115]()

**Sources:** [astra-sim/workload/Statistics.cc:91-116]()

---

## Roofline Modeling and Utilization Metrics

When `roofline-enabled` is set in the system configuration [examples/system/native_collectives/Ring_4chunks.json:21](), ASTRA-sim collects detailed utilization metrics for compute operations.

### Configuration

```json
{
    "roofline-enabled": 1,
    "peak-perf": 900
}
```

**Sources:** [examples/system/native_collectives/Ring_4chunks.json:21-22]()

### Metrics Collected

The `extract_utilizations()` method [astra-sim/workload/Statistics.cc:222-266]() computes weighted averages across all compute operations:

| Metric | Formula | Description |
|--------|---------|-------------|
| `compute_bound_percentage_` | `sum(duration where !is_memory_bound) / total_compute_time` | Fraction of compute time that is compute-bound |
| `average_compute_utilization_` | `sum(compute_utilization * duration) / total_compute_time` | Time-weighted average compute utilization |
| `average_memory_utilization_` | `sum(memory_utilization * duration) / total_compute_time` | Time-weighted average memory utilization |
| `average_operation_intensity_` | `sum(operation_intensity * duration) / total_compute_time` | Time-weighted average FLOPs/byte ratio |

The algorithm iterates through all CPU and GPU operations, accumulating weighted values and dividing by total compute time to produce averages that reflect the temporal distribution of workload characteristics.

**Sources:** [astra-sim/workload/Statistics.cc:222-266]()

---

## Memory Usage Tracking

The `LocalMemUsageTracker` class monitors tensor lifetimes and memory occupancy throughout simulation, providing detailed visibility into memory allocation patterns.

### Tensor Activity Recording

```mermaid
graph TB
    subgraph "Recording Phase"
        NodeStart["recordStart(node, tick)<br/>(LocalMemUsageTracker.cc:152-159)"]
        NodeEnd["recordEnd(node, tick)<br/>(LocalMemUsageTracker.cc:161-175)"]
        StartMap["activityStartTime[node_id] = tick"]
    end
    
    subgraph "Attribute Parsing"
        ParseInputs["Parse 'inputs' attribute<br/>(LocalMemUsageTracker.cc:42-99)"]
        ParseOutputs["Parse 'outputs' attribute<br/>(LocalMemUsageTracker.cc:101-150)"]
        ParseIOInfos["parseIOInfos()<br/>Extract tensor_name, size pairs<br/>(LocalMemUsageTracker.cc:25-40)"]
    end
    
    subgraph "Activity Storage"
        MemReads["memReads[tensor_name]<br/>vector of MemActivity"]
        MemWrites["memWrites[tensor_name]<br/>MemActivity (single write)"]
        TensorSize["tensorSize[tensor_name]<br/>uint64_t bytes"]
    end
    
    NodeStart --> StartMap
    NodeEnd --> ParseInputs
    NodeEnd --> ParseOutputs
    
    ParseInputs --> ParseIOInfos
    ParseOutputs --> ParseIOInfos
    
    ParseIOInfos --> MemReads
    ParseIOInfos --> MemWrites
    ParseIOInfos --> TensorSize
```

**Key Data Structures:**

| Structure | Type | Purpose |
|-----------|------|---------|
| `memReads` | `unordered_map<TensorId, vector<MemActivity>>` | All read accesses per tensor |
| `memWrites` | `unordered_map<TensorId, MemActivity>` | Single write per tensor (creation) |
| `tensorSize` | `unordered_map<TensorId, uint64_t>` | Size in bytes per tensor |
| `activityStartTime` | `unordered_map<uint64_t, Tick>` | Node start times for duration calculation |

**Sources:** [astra-sim/workload/LocalMemUsageTracker.hh:48-55](), [astra-sim/workload/LocalMemUsageTracker.cc:25-175]()

### Memory Timeline Construction

The `buildMemoryTimeline()` method [astra-sim/workload/LocalMemUsageTracker.cc:263-334]() constructs a timeline showing memory occupancy over simulation time:

**Algorithm:**
1. Collect all tensor write start times and last read end times [astra-sim/workload/LocalMemUsageTracker.cc:270-290]()
2. Create tick-ordered timeline of memory state changes [astra-sim/workload/LocalMemUsageTracker.cc:292-298]()
3. For each tick, compute memory contents as set of live tensors [astra-sim/workload/LocalMemUsageTracker.cc:300-310]()
4. Calculate total memory usage in bytes [astra-sim/workload/LocalMemUsageTracker.cc:312-320]()
5. Generate JSON counter events for Perfetto visualization [astra-sim/workload/LocalMemUsageTracker.cc:322-332]()

**Memory Lifetime Definition:**
- **Start:** Tensor write start time (creation)
- **End:** Last read end time (final usage)
- **Live Tensors:** Set of tensors between their start and end times

**Output:** `memoryUsage` map from `Tick` to `uint64_t` (bytes occupied) [astra-sim/workload/LocalMemUsageTracker.hh:54]()

**Sources:** [astra-sim/workload/LocalMemUsageTracker.cc:263-334]()

### Tensor Lifetime Heatmap

The `buildTensorLifetimeHeatmap()` method [astra-sim/workload/LocalMemUsageTracker.cc:336-467]() generates a visualization showing tensor lifetimes ordered by duration:

**Visualization Strategy:**
- Tensors sorted by lifetime duration (longest first) [astra-sim/workload/LocalMemUsageTracker.cc:342-355]()
- Y-axis position determined by relative lifetime length [astra-sim/workload/LocalMemUsageTracker.cc:357-365]()
- Color intensity indicates tensor size [astra-sim/workload/LocalMemUsageTracker.cc:367-375]()
- Each tensor displayed as duration slice with metadata [astra-sim/workload/LocalMemUsageTracker.cc:377-400]()

**Perfetto JSON Structure:**
```json
{
  "name": "tensor_name (size MB)",
  "cat": "tensorHeatmap",
  "ph": "X",
  "ts": 0.001 * start_tick,
  "dur": 0.001 * duration,
  "pid": sysId + 3000000,
  "tid": heap_position,
  "args": {
    "tensor_name": "...",
    "size_bytes": 123456
  }
}
```

**Sources:** [astra-sim/workload/LocalMemUsageTracker.cc:336-467]()

---

## Post-Processing and Reporting

### Post-Processing Pipeline

The `post_processing()` method [astra-sim/workload/Statistics.cc:268-291]() orchestrates all analysis after simulation completes:

```mermaid
graph LR
    Start["post_processing()"] --> CalcWall["Calculate wall_time<br/>max of all end_times"]
    CalcWall --> ExtractType["extract_type_time()"]
    ExtractType --> CheckRoof{"roofline_enabled?"}
    CheckRoof -->|Yes| ExtractUtil["extract_utilizations()"]
    CheckRoof -->|No| ExtractOverlap["extract_comp_comm_overlap()"]
    ExtractUtil --> ExtractOverlap
    ExtractOverlap --> Done["Processing complete"]
```

**Validation:** The method verifies all nodes completed by checking for `INVALID_TICK` end times, exiting with error if any operation did not finish [astra-sim/workload/Statistics.cc:275-278]().

**Sources:** [astra-sim/workload/Statistics.cc:268-291]()

### Console Reporting

The `report()` method [astra-sim/workload/Statistics.cc:144-220]() outputs statistics to the logger with structured formatting:

**Standard Output:**
```
sys[0], Wall time: 1500000
sys[0], CPU time: 200000
sys[0], GPU time: 1200000
sys[0], Comm time: 800000
sys[0], Remote mem time: 50000
sys[0], Total compute-communication overlap: 500000
```

**Roofline Output (when enabled):**
```
sys[0], Compute bound percentage: 65.432%
sys[0], Average compute utilization: 78.543%
sys[0], Average memory utilization: 45.678%
sys[0], Average operation intensity: 12.345
```

**Sources:** [astra-sim/workload/Statistics.cc:144-220]()

### JSON Trace Generation

The `dumpMemoryTrace()` method [astra-sim/workload/LocalMemUsageTracker.cc:248-261]() outputs Perfetto-compatible JSON traces:

**Trace Types Generated:**

| Category | Event Type | Purpose |
|----------|------------|---------|
| `tensorRead` | Duration (`B`/`E` phases) | Individual tensor read operations [astra-sim/workload/LocalMemUsageTracker.cc:194-211]() |
| `tensorWrite` | Duration (`B`/`E` phases) | Tensor creation/write operations [astra-sim/workload/LocalMemUsageTracker.cc:213-230]() |
| `tensorLifetime` | Duration (`B`/`E` phases) | Full tensor lifetime span [astra-sim/workload/LocalMemUsageTracker.cc:232-246]() |
| `GPU Memory` | Counter (`C` phase) | Memory usage timeline in MB [astra-sim/workload/LocalMemUsageTracker.cc:322-332]() |
| `tensorHeatmap` | Duration (`X` phase) | Sorted tensor lifetime visualization [astra-sim/workload/LocalMemUsageTracker.cc:377-400]() |

**File Output:** `{filename}.{sysId}.json` per system instance [astra-sim/workload/LocalMemUsageTracker.cc:250-255]()

**Perfetto Integration:** Traces can be opened directly in https://ui.perfetto.dev for interactive visualization with timelines, counters, and heatmaps.

**Sources:** [astra-sim/workload/LocalMemUsageTracker.cc:248-261](), [astra-sim/workload/LocalMemUsageTracker.cc:177-246](), [astra-sim/workload/LocalMemUsageTracker.cc:263-334](), [astra-sim/workload/LocalMemUsageTracker.cc:336-467]()

---

## Integration with System Components

Statistics collection also interacts with lower-level system components like the memory bus and network backends.

### Usage Tracking

The `UsageTracker` class [astra-sim/system/UsageTracker.hh:18-31]() monitors the utilization of hardware resources (e.g., memory bus levels) over time.

- `increase_usage()` / `decrease_usage()`: Track transitions between utilization levels [astra-sim/system/UsageTracker.cc:18-34]().
- `report_percentage(cycles)`: Calculates the percentage of activity over a given cycle period [astra-sim/system/UsageTracker.cc:55-85]().
- `report(writer, offset)`: Writes raw usage transitions to a `CSVWriter` [astra-sim/system/UsageTracker.cc:45-53]().

### Bus and Network Stats

- `SharedBusStat`: Tracks delays (transfer and processing) for shared and memory buses [astra-sim/system/SharedBusStat.hh:13-48]().
- `NetworkStat`: Aggregates message latencies across network operations [astra-sim/system/NetworkStat.hh:15-46]().

**Sources:** [astra-sim/system/UsageTracker.cc:12-85](), [astra-sim/system/SharedBusStat.hh:13-146](), [astra-sim/system/NetworkStat.hh:15-46]()

---

## Peak Memory Calculation

The `LocalMemUsageTracker` provides methods to query peak memory usage:

**`getPeakMemUsage()`** [astra-sim/workload/LocalMemUsageTracker.cc:469-474]()
- Returns peak memory usage in bytes (uint64_t)
- Iterates through `memoryUsage` map to find maximum value

**`getPeakMemUsageFormatted()`** [astra-sim/workload/LocalMemUsageTracker.cc:476-502]()
- Returns tuple of `(value, unit)` for human-readable output
- Automatically selects appropriate unit: B, KB, MB, GB, TB
- Example: `(2.5, "GB")` for 2.5 gigabytes

**Sources:** [astra-sim/workload/LocalMemUsageTracker.cc:469-502]()

---

## Key Classes and Methods Reference

### Statistics Class

| Method | Location | Purpose |
|--------|----------|---------|
| `Statistics(Workload*)` | [astra-sim/workload/Statistics.cc:12]() | Constructor, initializes with workload reference |
| `record_start(node, tick)` | [astra-sim/workload/Statistics.cc:29-36]() | Begin tracking operation |
| `record_end(node, tick)` | [astra-sim/workload/Statistics.cc:38-42]() | Complete operation tracking |
| `post_processing()` | [astra-sim/workload/Statistics.cc:268-291]() | Execute all analysis after simulation |
| `extract_type_time()` | [astra-sim/workload/Statistics.cc:77-89]() | Aggregate time by operator type |
| `extract_comp_comm_overlap()` | [astra-sim/workload/Statistics.cc:91-116]() | Calculate overlap metric |
| `extract_utilizations()` | [astra-sim/workload/Statistics.cc:222-266]() | Compute roofline metrics |
| `report()` | [astra-sim/workload/Statistics.cc:144-220]() | Output statistics to logger |

**Sources:** [astra-sim/workload/Statistics.hh:20-110](), [astra-sim/workload/Statistics.cc:1-292]()

### LocalMemUsageTracker Class

| Method | Location | Purpose |
|--------|----------|---------|
| `LocalMemUsageTracker(sysId)` | [astra-sim/workload/LocalMemUsageTracker.hh:30]() | Constructor with system ID |
| `recordStart(node, tick)` | [astra-sim/workload/LocalMemUsageTracker.cc:152-159]() | Begin tracking node execution |
| `recordEnd(node, tick)` | [astra-sim/workload/LocalMemUsageTracker.cc:161-175]() | Record tensor I/O activity |
| `recordReads(node, start, end)` | [astra-sim/workload/LocalMemUsageTracker.cc:42-99]() | Parse and record tensor reads |
| `recordWrites(node, start, end)` | [astra-sim/workload/LocalMemUsageTracker.cc:101-150]() | Parse and record tensor writes |
| `buildMemoryTimeline()` | [astra-sim/workload/LocalMemUsageTracker.cc:263-334]() | Construct memory usage timeline |
| `buildTensorLifetimeHeatmap()` | [astra-sim/workload/LocalMemUsageTracker.cc:336-467]() | Generate heatmap visualization |
| `dumpMemoryTrace(filename)` | [astra-sim/workload/LocalMemUsageTracker.cc:248-261]() | Write JSON to file |

**Sources:** [astra-sim/workload/LocalMemUsageTracker.hh:28-56](), [astra-sim/workload/LocalMemUsageTracker.cc:1-513]()

---

# Page: Workload Representation

# Workload Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim/workload/Workload.cc](astra-sim/workload/Workload.cc)
- [astra-sim/workload/Workload.hh](astra-sim/workload/Workload.hh)
- [utils/install_chakra.sh](utils/install_chakra.sh)

</details>



ASTRA-sim represents distributed deep learning workloads using **execution traces** in the Chakra graph format. This page provides an overview of how workloads are represented and consumed by the simulator. The `Workload` class drives simulation execution by parsing Chakra execution traces, resolving node dependencies, and issuing operations to the system layer.

For detailed information on the Chakra format, see [Chakra Graph Frontend](#6.1). For execution trace format specifications, see [Execution Trace Format](#6.2).

## Overview

In ASTRA-sim, a workload is represented as a directed acyclic graph (DAG) of operations, where:

1.  **Nodes** represent compute, communication, or memory operations.
2.  **Edges** represent data dependencies between operations.
3.  **Attributes** capture operation-specific parameters (sizes, types, runtime hints).
4.  **Execution order** is determined by dependency resolution.

The Chakra execution trace format (`.et` files) provides a standardized representation that captures these elements. ASTRA-sim loads these traces and executes them using an event-driven simulation model.

### Workload Representation Flow

```mermaid
flowchart LR
    subgraph "Trace Generation"
        Source["PyTorch/TensorFlow<br/>Training Workload"]
        Profiler["Execution Trace<br/>Profiler/Converter"]
        Source --> Profiler
    end
    
    subgraph "Trace Files"
        ETFiles["Chakra ET Files<br/>workload.0.et<br/>workload.1.et<br/>...workload.N.et"]
        Profiler --> ETFiles
    end
    
    subgraph "ASTRA-sim Workload Layer"
        ETFeeder["ETFeeder<br/>(Chakra Frontend)"]
        DepResolver["DependencyResolver"]
        Workload["Workload Class"]
        ETFiles --> ETFeeder
        ETFeeder --> DepResolver
        DepResolver --> Workload
    end
    
    subgraph "System Layer"
        Sys["Sys Engine"]
        Workload --> Sys
    end
```

Sources: [astra-sim/workload/Workload.cc:28-56](), [astra-sim/workload/Workload.hh:25-30]()

## Workload Class Architecture

The `Workload` class is the primary interface between execution traces and the simulation engine. It manages trace parsing, dependency resolution, hardware resource tracking, and operation dispatch.

### Workload Class Structure

```mermaid
classDiagram
    class Workload {
        +Sys* sys
        +ETFeeder* et_feeder
        +HardwareResource* hw_resource
        +Statistics* stats
        +LocalMemUsageTracker* local_mem_usage_tracker
        +unordered_map comm_groups
        +fire()
        +call(EventType, CallData*)
        +issue_dep_free_nodes()
        +issue(ETFeederNode)
        +issue_comp(ETFeederNode)
        +issue_comm(ETFeederNode)
        +issue_remote_mem(ETFeederNode)
        +report()
    }
    
    class ETFeeder {
        +lookupNode(node_id)
        +getDependencyResolver()
    }
    
    class DependencyResolver {
        +get_dependency_free_nodes()
        +finish_node(node_id)
        +take_node(node_id)
        +get_ongoing_nodes()
    }
    
    class HardwareResource {
        +is_available(node)
        +occupy(node)
        +release(node)
        +num_in_flight_cpu_ops
        +num_in_flight_gpu_comp_ops
        +num_in_flight_gpu_comm_ops
    }
    
    class Sys {
        +generate_all_reduce()
        +generate_all_gather()
        +generate_reduce_scatter()
        +generate_all_to_all()
        +register_event()
        +remote_mem
    }
    
    Workload --> ETFeeder : uses
    ETFeeder --> DependencyResolver : contains
    Workload --> HardwareResource : manages
    Workload --> Sys : issues operations
```

Sources: [astra-sim/workload/Workload.hh:25-73](), [astra-sim/workload/Workload.cc:28-73]()

### Workload Initialization

When a `Workload` object is constructed, it performs the following initialization steps:

1.  **Load execution trace**: Opens the Chakra ET file for the current rank (`workload.{rank_id}.et`) [astra-sim/workload/Workload.cc:29-45]().
2.  **Initialize ETFeeder**: Creates an `ETFeeder` instance to parse the trace file [astra-sim/workload/Workload.cc:46]().
3.  **Setup hardware resources**: Initializes `HardwareResource` tracker for compute/comm resource management [astra-sim/workload/Workload.cc:49]().
4.  **Initialize communicator groups**: Parses communicator group configuration or PyTorch process group metadata [astra-sim/workload/Workload.cc:53](), [astra-sim/workload/Workload.cc:75-134]().
5.  **Setup statistics**: Creates `Statistics` and optional `LocalMemUsageTracker` objects [astra-sim/workload/Workload.cc:50-54]().

| Component | Purpose | File Reference |
| :--- | :--- | :--- |
| `ETFeeder` | Parse Chakra trace and provide node lookup | [astra-sim/workload/Workload.cc:46]() |
| `HardwareResource` | Track CPU/GPU compute and communication resource availability | [astra-sim/workload/Workload.cc:49]() |
| `LocalMemUsageTracker` | Track tensor memory usage over time (optional) | [astra-sim/workload/Workload.cc:50-51]() |
| `Statistics` | Collect per-operation timing and utilization metrics | [astra-sim/workload/Workload.cc:54]() |
| `comm_groups` | Map communicator group IDs to `CommunicatorGroup` objects | [astra-sim/workload/Workload.cc:47]() |

Sources: [astra-sim/workload/Workload.cc:28-56]()

## Execution-Driven Simulation Model

ASTRA-sim uses an **event-driven execution model** where the `Workload` drives simulation by issuing dependency-free operations to the system layer. The simulation proceeds as operations complete and new operations become ready.

### Execution Flow

```mermaid
sequenceDiagram
    participant Main
    participant Workload
    participant ETFeeder
    participant DepResolver as "DependencyResolver"
    participant HWResource as "HardwareResource"
    participant Sys
    
    Main->>Workload: fire()
    Workload->>DepResolver: get_dependency_free_nodes()
    DepResolver-->>Workload: List of ready nodes
    
    loop For each ready node
        Workload->>HWResource: is_available(node)?
        HWResource-->>Workload: true/false
        
        alt Resource available
            Workload->>DepResolver: take_node(node_id)
            Workload->>HWResource: occupy(node)
            
            alt COMP_NODE
                Workload->>Sys: register_event(compute_delay)
            else COMM_COLL_NODE
                Workload->>Sys: generate_all_reduce/gather/etc()
            else MEM_LOAD/STORE_NODE
                Workload->>Sys: remote_mem->issue()
            end
        end
    end
    
    Note over Sys: Operation completes
    Sys->>Workload: call(EventType, CallData)
    Workload->>HWResource: release(node)
    Workload->>DepResolver: finish_node(node_id)
    Workload->>DepResolver: get_dependency_free_nodes()
```

Sources: [astra-sim/workload/Workload.cc:136-201](), [astra-sim/workload/Workload.cc:458-562]()

### Node Type Dispatch

The `Workload::issue()` method dispatches operations based on the `ChakraNodeType` defined in the trace:

| Node Type | Handler Method | System Layer API | Description |
| :--- | :--- | :--- | :--- |
| `COMP_NODE` | `issue_comp()` | `Sys::register_event()` | Compute operations (GPU kernels) |
| `MEM_LOAD_NODE` | `issue_remote_mem()` | `AstraRemoteMemoryAPI::issue()` | Remote memory loads |
| `MEM_STORE_NODE` | `issue_remote_mem()` | `AstraRemoteMemoryAPI::issue()` | Remote memory stores |
| `COMM_COLL_NODE` | `issue_coll_comm()` | `Sys::generate_all_reduce()`, etc. | Collective communications |
| `COMM_SEND_NODE` | `issue_send_comm()` | `Sys::front_end_sim_send()` | Point-to-point send |
| `COMM_RECV_NODE` | `issue_recv_comm()` | `Sys::front_end_sim_recv()` | Point-to-point receive |
| `METADATA_NODE` | `issue_metadata()` | N/A | Metadata (e.g., process group info) |
| `INVALID_NODE` | `skip_invalid()` | N/A | Skip and mark complete |

Sources: [astra-sim/workload/Workload.cc:152-201](), [astra-sim/workload/Workload.cc:25]()

### Dependency Resolution

The `DependencyResolver` (part of Chakra's `ETFeeder`) manages node dependencies:

1.  **Initialization**: Parses the execution trace DAG and builds the dependency graph.
2.  **Ready nodes**: Maintains a list of nodes with all dependencies satisfied [astra-sim/workload/Workload.cc:138-139]().
3.  **Node completion**: When a node finishes, updates dependents and checks for newly ready nodes [astra-sim/workload/Workload.cc:555-556]().
4.  **Ongoing tracking**: Tracks in-flight operations to detect simulation completion.

The workload is considered complete when all dependency-free nodes are empty and no ongoing nodes remain in the `DependencyResolver` [astra-sim/workload/Workload.cc:552-561]().

Sources: [astra-sim/workload/Workload.cc:136-150](), [astra-sim/workload/Workload.cc:552-561]()

## Complete Workload Processing Flow

The complete flow for defining and processing a workload in ASTRA-sim involves the following steps:

1.  Create a text-based workload description file or profile a real workload (e.g., using `param/et_replay`).
2.  Convert the workload to Chakra format using the Chakra installation and tools [utils/install_chakra.sh:37]().
3.  Define system, network, and memory configurations.
4.  Run ASTRA-sim with the generated Chakra format workload (`.et` files) and configuration files.

```mermaid
sequenceDiagram
    participant User
    participant TextWorkload as "Text Workload File"
    participant ChakraConverter as "chakra_converter"
    participant ChakraWorkload as "Chakra Workload (.et)"
    participant Config as "Configuration Files"
    participant AstraSim as "ASTRA-sim"
    
    User->>TextWorkload: Create workload description
    User->>Config: Define system, network, and memory configs
    TextWorkload->>ChakraConverter: Input for conversion
    ChakraConverter->>ChakraWorkload: Generate Chakra format
    ChakraWorkload->>AstraSim: Input workload description
    Config->>AstraSim: Input configurations
    AstraSim->>User: Return simulation results
```

Sources: [utils/install_chakra.sh:21-37](), [astra-sim/workload/Workload.cc:28-46]()

---

# Page: Chakra Graph Frontend

# Chakra Graph Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim/system/astraccl/CollectiveImplLookup.cc](astra-sim/system/astraccl/CollectiveImplLookup.cc)
- [astra-sim/system/astraccl/CollectiveImplLookup.hh](astra-sim/system/astraccl/CollectiveImplLookup.hh)
- [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc](astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc)
- [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.hh](astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.hh)
- [astra-sim/workload/Workload.cc](astra-sim/workload/Workload.cc)
- [astra-sim/workload/Workload.hh](astra-sim/workload/Workload.hh)
- [examples/system/custom_collectives/custom_collective.json](examples/system/custom_collectives/custom_collective.json)
- [utils/install_chakra.sh](utils/install_chakra.sh)

</details>



## Purpose and Scope

The Chakra Graph Frontend provides the workload representation layer for ASTRA-sim. It defines execution traces (ET) as directed acyclic graphs (DAGs) where nodes represent operations (compute, communication, memory) and edges represent dependencies. ASTRA-sim's `Workload` class consumes these traces through the `ETFeeder` interface, issuing operations as dependencies are satisfied.

## Overview

Chakra is integrated as a git submodule at `extern/graph_frontend/chakra`. The execution trace format serializes workload graphs using Protocol Buffers, with each NPU receiving a separate `.et` file. The `ETFeeder` class parses these files and manages dependency resolution during simulation.

### Chakra Integration Architecture

```mermaid
graph TB
    subgraph "Trace Files"
        ET0["chakra_trace.0.et"]
        ET1["chakra_trace.1.et"]
        ETN["chakra_trace.N.et"]
    end
    
    subgraph "Chakra Components"
        ETFeeder["ETFeeder<br/>(from chakra submodule)"]
        DepResolver["DependencyResolver"]
        ETFeederNode["ETFeederNode"]
    end
    
    subgraph "ASTRA-sim Workload Layer"
        Workload["Workload"]
        HWResource["HardwareResource"]
        Stats["Statistics"]
    end
    
    subgraph "ASTRA-sim System Layer"
        Sys["Sys"]
        CollGen["generate_all_reduce()<br/>generate_all_to_all()<br/>etc."]
        NetAPI["AstraNetworkAPI"]
    end
    
    ET0 --> ETFeeder
    ET1 --> ETFeeder
    ETN --> ETFeeder
    
    ETFeeder --> DepResolver
    ETFeeder --> ETFeederNode
    
    Workload --> ETFeeder
    Workload --> HWResource
    Workload --> Stats
    
    Workload --> Sys
    Sys --> CollGen
    Sys --> NetAPI
    
    DepResolver -.provides.- ETFeederNode
```

**Diagram: Chakra Frontend Integration**

Sources: [astra-sim/workload/Workload.hh:18](), [astra-sim/workload/Workload.cc:28-56](), [astra-sim/workload/Workload.hh:57]()

## Core Components

### Workload Class

The `Workload` class drives simulation execution by consuming Chakra execution traces. It maintains the `ETFeeder` instance and coordinates with the `Sys` layer to execute operations.

```mermaid
classDiagram
    class Workload {
        +Workload(Sys* sys, string et_filename, string comm_group_filename)
        +fire() void
        +call(EventType event, CallData* data) void
        -issue_dep_free_nodes() void
        -issue(shared_ptr~ETFeederNode~ node) void
        -issue_comm(shared_ptr~ETFeederNode~ node) void
        -issue_comp(shared_ptr~ETFeederNode~ node) void
        -issue_remote_mem(shared_ptr~ETFeederNode~ node) void
        -issue_replay(shared_ptr~ETFeederNode~ node) void
        -et_feeder: ETFeeder*
        -hw_resource: HardwareResource*
        -sys: Sys*
        -stats: Statistics*
    }
    
    class ETFeeder {
        +lookupNode(node_id) shared_ptr~ETFeederNode~
        +getDependancyResolver() DependencyResolver&
    }
    
    class DependencyResolver {
        +get_dependancy_free_nodes() vector~uint64_t~
        +get_ongoing_nodes() set~uint64_t~
        +take_node(node_id) void
        +finish_node(node_id) void
    }
    
    class ETFeederNode {
        +id() uint64_t
        +type() NodeType
        +name() string
        +runtime() uint64_t
        +comm_type() T
        +comm_size() T
        +comm_src() T
        +comm_dst() T
        +comm_tag() T
        +comm_priority() T
        +tensor_size() T
        +num_ops() T
        +is_cpu_op() T
        +has_attr(name) bool
        +get_attr_msg(name) AttributeProto
    }
    
    class HardwareResource {
        +is_available(node) bool
        +occupy(node) void
        +release(node) void
        +num_in_flight_cpu_ops: uint32_t
        +num_in_flight_gpu_comp_ops: uint32_t
        +num_in_flight_gpu_comm_ops: uint32_t
    }
    
    Workload --> ETFeeder
    Workload --> HardwareResource
    ETFeeder --> DependencyResolver
    ETFeeder --> ETFeederNode
```

**Diagram: Workload and ETFeeder Class Structure**

Sources: [astra-sim/workload/Workload.hh:25-73](), [astra-sim/workload/Workload.cc:28-56](), [astra-sim/workload/Workload.hh:57-61]()

### ETFeeder and Dependency Resolution

The `ETFeeder` class is provided by the Chakra submodule. It loads execution trace files and provides access to the `DependencyResolver`, which tracks node dependencies and determines when nodes become ready for execution.

When a node completes, `finish_node()` is called on the dependency resolver, which updates child node dependencies and makes them available through `get_dependancy_free_nodes()`.

Sources: [astra-sim/workload/Workload.cc:136-150](), [astra-sim/workload/Workload.cc:161](), [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:99-108]()

## Node Types and Handling

Chakra execution traces contain different node types, each representing a specific operation. The `Workload::issue()` method dispatches nodes to type-specific handlers.

### Node Type Enumeration

| Node Type | Purpose | Handler Method | System Layer Integration |
|-----------|---------|----------------|--------------------------|
| `COMP_NODE` | Computation operation | `issue_comp()` or `issue_replay()` | `register_event()` with computed delay |
| `COMM_COLL_NODE` | Collective communication | `issue_comm()` -> `issue_coll_comm()` | `generate_all_reduce()`, `generate_all_to_all()`, etc. |
| `COMM_SEND_NODE` | Point-to-point send | `issue_comm()` -> `issue_send_comm()` | `front_end_sim_send()` |
| `COMM_RECV_NODE` | Point-to-point receive | `issue_comm()` -> `issue_recv_comm()` | `front_end_sim_recv()` |
| `MEM_LOAD_NODE` | Memory load operation | `issue_remote_mem()` | `remote_mem->issue()` |
| `MEM_STORE_NODE` | Memory store operation | `issue_remote_mem()` | `remote_mem->issue()` |
| `METADATA_NODE` | Metadata (e.g., process groups) | `issue_metadata()` | Process group configuration |
| `INVALID_NODE` | Placeholder/skip node | `skip_invalid()` | Dependency resolution only |

Sources: [astra-sim/workload/Workload.cc:171-196](), [astra-sim/workload/Workload.hh:44-50]()

### Node Type Dispatch Flow

```mermaid
graph TB
    issue["Workload::issue(node)"]
    
    replay_check{"replay_only?"}
    
    type_check{"node->type()"}
    
    mem["MEM_LOAD_NODE<br/>MEM_STORE_NODE"]
    comp["COMP_NODE"]
    comm["COMM_COLL_NODE<br/>COMM_SEND_NODE<br/>COMM_RECV_NODE"]
    invalid["INVALID_NODE"]
    metadata["METADATA_NODE"]
    
    issue_remote_mem["issue_remote_mem()"]
    issue_replay["issue_replay()"]
    issue_comp["issue_comp()"]
    issue_comm["issue_comm()"]
    skip_invalid["skip_invalid()"]
    issue_metadata["issue_metadata()"]
    
    roofline_check{"roofline_enabled?"}
    cpu_check{"is_cpu_op()?"}
    
    issue --> replay_check
    replay_check -->|Yes| issue_replay
    replay_check -->|No| type_check
    
    type_check --> mem
    type_check --> comp
    type_check --> comm
    type_check --> invalid
    type_check --> metadata
    
    mem --> issue_remote_mem
    comp --> roofline_check
    roofline_check -->|No| issue_replay
    roofline_check -->|Yes| cpu_check
    cpu_check -->|Yes| issue_replay
    cpu_check -->|No| issue_comp
    comm --> issue_comm
    invalid --> skip_invalid
    metadata --> issue_metadata
```

**Diagram: Node Type Dispatching in Workload::issue()**

Sources: [astra-sim/workload/Workload.cc:168-200]()

## Custom Collective Implementation via Chakra

ASTRA-sim supports defining custom collective algorithms using Chakra ETs. The `CustomAlgorithm` class implements the `Algorithm` interface and uses its own `ETFeeder` to traverse an implementation-specific graph.

### Custom Collective Architecture

```mermaid
graph TB
    subgraph "System Layer"
        Lookup["CollectiveImplLookup"]
        CImpl["CustomCollectiveImpl"]
        CAlgo["CustomAlgorithm"]
    end

    subgraph "Chakra Frontend"
        ETF["ETFeeder"]
        DR["DependencyResolver"]
    end

    Lookup -->|instantiates| CImpl
    CImpl -->|creates| CAlgo
    CAlgo -->|owns| ETF
    ETF --> DR
```

**Diagram: Custom Collective Component Relationship**

Sources: [astra-sim/system/astraccl/CollectiveImplLookup.cc:53-58](), [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.hh:36-65](), [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:21-37]()

### Implementation Detail: CustomAlgorithm

The `CustomAlgorithm` class parses a separate `.et` file for the specific rank's role in a collective. It maps algorithm-specific ranks to real system ranks using `convert_algo_rank_to_real_rank`.

- **COMM_SEND_NODE**: Triggers `front_end_sim_send` [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:52-70]().
- **COMM_RECV_NODE**: Triggers `front_end_sim_recv` [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:71-82]().
- **COMP_NODE**: Modeled as a trivial reduction or compute delay [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:83-95]().

## Node Execution Cycle

The simulation proceeds by repeatedly issuing dependency-free nodes, waiting for completion events, and updating dependencies.

```mermaid
sequenceDiagram
    participant Workload
    participant DepResolver as DependencyResolver
    participant HWResource as HardwareResource
    participant Sys
    participant EventQueue
    
    Workload->>DepResolver: get_dependancy_free_nodes()
    DepResolver-->>Workload: [node_id1, node_id2, ...]
    
    loop For each dependency-free node
        Workload->>Workload: node = et_feeder->lookupNode(node_id)
        Workload->>HWResource: is_available(node)?
        
        alt Resources available
            HWResource-->>Workload: true
            Workload->>DepResolver: take_node(node_id)
            Workload->>HWResource: occupy(node)
            Workload->>Workload: issue(node)
        else Resources unavailable
            HWResource-->>Workload: false
        end
    end
    
    Note over EventQueue: Simulation time advances
    EventQueue->>Workload: call(EventType, data)
    Workload->>DepResolver: finish_node(node_id)
    Workload->>Workload: issue_dep_free_nodes()
```

**Diagram: Node Execution and Completion Cycle**

Sources: [astra-sim/workload/Workload.cc:136-150](), [astra-sim/workload/Workload.cc:161-162](), [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:113-134]()

## Communicator Groups and Metadata

Chakra traces can define process groups dynamically. The `Workload` layer handles these via `issue_pytorch_pg_metadata`, which parses JSON strings embedded in nodes to create `CommunicatorGroup` objects.

- **Manual Initialization**: `initialize_comm_groups` parses a JSON file at startup [astra-sim/workload/Workload.cc:75-99]().
- **Dynamic Initialization**: `issue_pytorch_pg_metadata` handles `METADATA_NODE` to define ranks for specific `pg_name` [astra-sim/workload/Workload.cc:101-134]().

Sources: [astra-sim/workload/Workload.cc:101-134](), [astra-sim/workload/Workload.cc:75-99]()

---

# Page: Execution Trace Format

# Execution Trace Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [tests/rt_template/inputs/workload/gen_chakra_traces.py](tests/rt_template/inputs/workload/gen_chakra_traces.py)
- [utils/install_chakra.sh](utils/install_chakra.sh)

</details>



## Overview

Chakra Execution Traces (`.et` files) are the primary workload representation format used by ASTRA-sim. These files encode distributed machine learning workloads as directed acyclic graphs (DAGs) where nodes represent operations (compute, communication, memory) and edges represent dependencies between operations.

The `.et` format uses Protocol Buffers (protobuf) for efficient binary serialization, enabling compact storage and fast parsing of large-scale workload traces. Each NPU in a simulation receives its own trace file, allowing accurate modeling of distributed execution patterns.

**Key Characteristics:**
- Binary protobuf format for efficiency [tests/rt_template/inputs/workload/gen_chakra_traces.py:20-22]()
- One trace file per NPU/rank [tests/rt_template/inputs/workload/gen_chakra_traces.py:18-19]()
- Graph-based representation with explicit dependencies [tests/rt_template/inputs/workload/gen_chakra_traces.py:25-36]()
- Support for compute, communication, and memory operations [tests/rt_template/inputs/workload/gen_chakra_traces.py:28]()
- Extensible attribute system for operation-specific metadata [tests/rt_template/inputs/workload/gen_chakra_traces.py:31-33]()

### Trace Generation Workflow

```mermaid
graph TB
    subgraph "Workload Generation"
        A["DNN Training/Inference<br/>Workload"] --> B["STG (Symbolic Tensor Graph)"]
        B --> C["Chakra ET Files<br/>(.et format)"]
        D["Real System Profiling"] --> E["Chakra Converter"]
        E --> C
    end
    
    subgraph "ASTRA-sim Parsing"
        C --> F["ETFeeder"]
        F --> G["DependencyResolver"]
        G --> H["Workload::issue()"]
    end
    
    subgraph "Simulation Execution"
        H --> I1["COMP_NODE → Sys::register_event"]
        H --> I2["COMM_COLL_NODE → Sys::generate_collective"]
        H --> I3["COMM_SEND_NODE → Sys::front_end_sim_send"]
        H --> I4["COMM_RECV_NODE → Sys::front_end_sim_recv"]
        H --> I5["MEM_LOAD_NODE → remote_mem->issue"]
    end
```
Sources: [examples/README.md:11](), [tests/rt_template/inputs/workload/gen_chakra_traces.py:1-40]()

## File Structure and Naming Convention

### File Naming Pattern

Chakra ET files follow a specific naming convention to support multi-NPU simulations. Each NPU (rank) in the topology requires its own trace file:

```
<basename>.<npu_id>.et
```

For example, if the simulation has 8 NPUs and the basename is `chakra_trace`:
- `chakra_trace.0.et` - Trace for NPU 0
- `chakra_trace.1.et` - Trace for NPU 1
- ...
- `chakra_trace.7.et` - Trace for NPU 7

Sources: [tests/rt_template/inputs/workload/gen_chakra_traces.py:18-19]()

### Binary Protobuf Encoding

ET files use Protocol Buffers for binary serialization. Each message is length-delimited and written sequentially using the `encodeMessage` utility.

**File Message Sequence:**

```mermaid
graph TD
    A["ET File (.et)"] --> B["GlobalMetadata Message"]
    A --> C["Node Message 1"]
    A --> D["Node Message 2"]
    A --> E["..."]
    A --> F["Node Message N"]
    
    B --> B1["version: string (e.g. '0.0.4')"]
    
    C --> C1["id: uint64"]
    C --> C2["name: string"]
    C --> C3["type: NodeType enum"]
    C --> C4["attr: repeated AttributeProto"]
    C --> C5["data_deps: repeated uint64"]
```

1.  **GlobalMetadata Header**: Required at the start of the file. It defines the schema version for compatibility.
2.  **Node Messages**: Variable count. Each represents a single operation in the execution graph.

Sources: [tests/rt_template/inputs/workload/gen_chakra_traces.py:3-11](), [tests/rt_template/inputs/workload/gen_chakra_traces.py:22-36]()

## Node Types and Attributes

Chakra nodes contain attributes that provide operation-specific metadata. Attributes are stored as key-value pairs in the protobuf `AttributeProto` message.

### Node Type Reference

| Node Type | Constant | Purpose |
|-----------|----------|---------|
| Computation | `COMP_NODE` | GPU/CPU compute operations (GEMM, Conv, etc.) |
| Collective Communication | `COMM_COLL_NODE` | Collective operations (All-Reduce, All-Gather, etc.) |
| Point-to-Point Send | `COMM_SEND_NODE` | Send data to specific destination rank |
| Point-to-Point Receive | `COMM_RECV_NODE` | Receive data from specific source rank |
| Memory Load/Store | `MEM_LOAD_NODE` | Data movement between memory hierarchies |

Sources: [tests/rt_template/inputs/workload/gen_chakra_traces.py:4-11]()

### Common Attributes

| Attribute Name | Type | Description |
|----------------|------|-------------|
| `is_cpu_op` | bool | Whether operation executes on CPU vs Accelerator |
| `runtime` | uint64 | Execution duration in microseconds (for replay mode) |

Sources: [tests/rt_template/inputs/workload/gen_chakra_traces.py:31]()

### Collective Communication Attributes (COMM_COLL_NODE)

| Attribute Name | Type | Description |
|----------------|------|-------------|
| `comm_type` | int64 | Type of collective (e.g., `ALL_REDUCE`, `ALL_GATHER`) |
| `comm_size` | int64 | Data size in bytes |

Sources: [tests/rt_template/inputs/workload/gen_chakra_traces.py:32-33]()

## Trace Generation Example

The following Python script demonstrates how to programmatically generate a Chakra ET file for a simple All-Reduce microbenchmark. This script uses the `chakra` python package, which is installed via `utils/install_chakra.sh`.

```python
import os
from chakra.src.third_party.utils.protolib import encodeMessage as encode_message
from chakra.schema.protobuf.et_def_pb2 import (
    Node as ChakraNode,
    GlobalMetadata,
    AttributeProto as ChakraAttr,
    COMM_COLL_NODE,
    ALL_REDUCE,
)

def main() -> None:
    npus_count = 8  
    coll_size = 1_048_576  # 1 MB

    for npu_id in range(npus_count):
        output_filename = f"chakra_trace.{npu_id}.et"
        with open(output_filename, "wb") as et:
            # 1. Write Global Metadata
            encode_message(et, GlobalMetadata(version="0.0.4"))

            # 2. Create and Configure Node
            node = ChakraNode()
            node.id = 1
            node.name = "All-Reduce"
            node.type = COMM_COLL_NODE

            # 3. Assign Attributes
            node.attr.append(ChakraAttr(name="is_cpu_op", bool_val=False))
            node.attr.append(ChakraAttr(name="comm_type", int64_val=ALL_REDUCE))
            node.attr.append(ChakraAttr(name="comm_size", int64_val=coll_size))

            # 4. Store Node in ET file
            encode_message(et, node)

if __name__ == "__main__":
    main()
```

Sources: [tests/rt_template/inputs/workload/gen_chakra_traces.py:1-40](), [utils/install_chakra.sh:37]()

## Installation and Dependencies

Generating and manipulating Chakra traces requires the `chakra` and `param` packages. These can be installed using the provided utility script:

1.  **PARAM (et_replay)**: A dependency required for real-system trace conversion.
2.  **Chakra**: The core schema and utility library for ET files.

```bash
# To install Chakra and its dependencies:
./utils/install_chakra.sh
```

Sources: [utils/install_chakra.sh:20-37]()

## Microbenchmarks

ASTRA-sim provides pre-generated Chakra ET files for standard collective communication microbenchmarks in the `examples/microbenchmarks` directory. These include:
- All-Reduce
- All-Gather
- Reduce-Scatter
- All-to-All

These examples cover 4, 8, and 16 NPU configurations for 1MB message sizes.

Sources: [examples/README.md:4-10]()

---

# Page: Build and Installation

# Build and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [astra-sim/network_frontend/analytical/CMakeLists.txt](astra-sim/network_frontend/analytical/CMakeLists.txt)
- [build/astra_analytical/CMakeLists.txt](build/astra_analytical/CMakeLists.txt)
- [build/astra_analytical/build.sh](build/astra_analytical/build.sh)
- [build/astra_ns3/build.sh](build/astra_ns3/build.sh)

</details>



This page provides a comprehensive guide to building and installing ASTRA-sim. It covers the core CMake build system, backend-specific compilation scripts, Docker-based environments, and dependency management.

## Build System Overview

ASTRA-sim uses a modular build system based on **CMake 3.22+** [CMakeLists.txt:9](). The architecture is designed to compile a core static library (`AstraSim`) and then link it against various simulation backends (Analytical, NS-3, Garnet, HTSim).

### Relationship between Build Entities

The following diagram maps the logical build components to their corresponding code entities and file locations.

**Build System Entity Map**
```mermaid
graph TD
    subgraph "Core Library Space"
        CoreLib["AstraSim (Static Library)"]
        CoreSrc["astra-sim/system/*.cc"]
        CoreWorkload["astra-sim/workload/*.cc"]
        CoreCommon["astra-sim/common/*.cc"]
    end

    subgraph "Backend Executable Space"
        AnalyticalBin["AstraSim_Analytical_Congestion_Aware"]
        NS3Bin["AstraSimNetwork"]
    end

    subgraph "Build Configuration"
        RootCMake["/CMakeLists.txt"]
        AnalyticalCMake["/build/astra_analytical/CMakeLists.txt"]
        NS3Script["/build/astra_ns3/build.sh"]
    end

    RootCMake -- "defines" --> CoreLib
    CoreLib -- "includes" --> CoreSrc
    CoreLib -- "includes" --> CoreWorkload
    CoreLib -- "includes" --> CoreCommon

    AnalyticalCMake -- "links" --> CoreLib
    AnalyticalCMake -- "produces" --> AnalyticalBin

    NS3Script -- "invokes" --> NS3Bin
```
Sources: [CMakeLists.txt:21-68](), [build/astra_analytical/CMakeLists.txt:25-30](), [build/astra_ns3/build.sh:15-18]()

---

## [Building with CMake](#7.1)

The core ASTRA-sim library requires **C++17** [CMakeLists.txt:12-13](). It manages several internal and external dependencies:
*   **Internal Helpers**: `fmt` and `spdlog` are included via subdirectories [CMakeLists.txt:26-28]().
*   **External Fetching**: `yaml-cpp` is fetched automatically during the CMake configuration phase [CMakeLists.txt:29-34]().
*   **Protobuf**: The system searches for Protocol Buffers, with special handling for Docker-based builds where Protobuf is compiled from source [CMakeLists.txt:44-48]().

For detailed configuration flags and include directory structures, see **[Building with CMake](#7.1)**.

Sources: [CMakeLists.txt:1-104]()

---

## [Building Backend Variants](#7.2)

Each simulation backend has a dedicated directory within `build/` containing specialized build scripts or CMake configurations.

| Backend | Build Tool | Key Output |
| :--- | :--- | :--- |
| **Analytical** | `build.sh` / CMake | `AstraSim_Analytical_Congestion_Aware` [astra-sim/network_frontend/analytical/CMakeLists.txt:59]() |
| **NS-3** | `build.sh` / `ns3` | `AstraSimNetwork` [build/astra_ns3/build.sh:18]() |
| **Garnet** | `build.sh` | Integrated with gem5 |

The Analytical backend supports a `BUILDTARGET` option to compile either `congestion_aware`, `congestion_unaware`, or `all` variants [build/astra_analytical/CMakeLists.txt:22]().

For specific compilation commands for each backend, see **[Building Backend Variants](#7.2)**.

Sources: [build/astra_analytical/build.sh:100-128](), [build/astra_ns3/build.sh:10-34](), [astra-sim/network_frontend/analytical/CMakeLists.txt:33-80]()

---

## [Docker Containers](#7.3)

ASTRA-sim provides a Docker-based development environment to ensure reproducible builds. This environment is particularly useful for managing complex dependencies like **Protobuf** and **Abseil**.

The build system detects if it is running inside the Docker container by checking the `PROTOBUF_FROM_SOURCE` environment variable [CMakeLists.txt:44](). If set to `True`, CMake uses `find_package(protobuf CONFIG REQUIRED)` to locate the manually compiled version [CMakeLists.txt:45]().

For Dockerfile details and container usage, see **[Docker Containers](#7.3)**.

Sources: [CMakeLists.txt:44-49](), [CMakeLists.txt:76-80]()

---

## [Continuous Integration](#7.4)

The codebase includes a CI/CD pipeline (typically via GitHub Actions) that automates the build and test process. This ensures that changes to the core `AstraSim` library do not break the various backend implementations.

For details on the CI workflow and test phases, see **[Continuous Integration](#7.4)**.

---

## [External Dependencies](#7.5)

ASTRA-sim relies on several git submodules and external libraries:
*   **Chakra**: Provides the execution trace frontend. The build scripts include steps to compile `et_def.proto` into C++ and Python headers [build/astra_analytical/build.sh:10-23]().
*   **Network Backends**: Located in `extern/network_backend/`, including NS-3 and Analytical implementations [build/astra_ns3/build.sh:7](), [build/astra_analytical/CMakeLists.txt:29]().
*   **Remote Memory**: The analytical remote memory backend is compiled as part of the core library [CMakeLists.txt:65]().

**Dependency Integration Flow**
```mermaid
flowchart LR
    subgraph "External Dependencies"
        Chakra["Chakra (Git Submodule)"]
        Fmt["fmt"]
        Spdlog["spdlog"]
        Yaml["yaml-cpp"]
    end

    subgraph "Protobuf Generation"
        ProtoSrc["et_def.proto"]
        Protoc["protoc compiler"]
        ProtoOut["et_def.pb.cc / .h"]
    end

    Chakra -- "contains" --> ProtoSrc
    ProtoSrc --> Protoc
    Protoc --> ProtoOut
    ProtoOut -- "linked into" --> AstraSimLib["libAstraSim.a"]
    Fmt & Spdlog & Yaml -- "linked into" --> AstraSimLib
```
Sources: [CMakeLists.txt:26-34](), [CMakeLists.txt:62-65](), [build/astra_analytical/build.sh:10-23]()

For a full list of submodules and their roles, see **[External Dependencies](#7.5)**.

---

# Page: Building with CMake

# Building with CMake

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [extern/helper/cxxopts/cxxopts.hpp](extern/helper/cxxopts/cxxopts.hpp)
- [extern/helper/json/json.hpp](extern/helper/json/json.hpp)
- [extern/helper/spdlog_setup/conf.h](extern/helper/spdlog_setup/conf.h)
- [extern/helper/spdlog_setup/details/conf_impl.h](extern/helper/spdlog_setup/details/conf_impl.h)
- [extern/helper/spdlog_setup/details/setup_error.h](extern/helper/spdlog_setup/details/setup_error.h)
- [extern/helper/spdlog_setup/details/template_impl.h](extern/helper/spdlog_setup/details/template_impl.h)
- [extern/helper/spdlog_setup/details/third_party/cpptoml.h](extern/helper/spdlog_setup/details/third_party/cpptoml.h)

</details>



This page describes how to build ASTRA-sim using the CMake build system. It covers the library compilation, dependency linking, include directory configuration, and the hierarchical structure of the build system.

## Overview

ASTRA-sim utilizes CMake (minimum version 3.22) to manage its build process, requiring the C++17 standard [CMakeLists.txt:9-13](). The build system is designed to be modular, compiling core components into a static library that can be linked by various network backend wrappers (Analytical, NS-3, Garnet, etc.).

## Core CMake Configuration

The root `CMakeLists.txt` defines the primary `AstraSim` static library. It handles the inclusion of helper libraries, external dependencies, and the core source files.

### 1. Dependency Management

ASTRA-sim integrates several key dependencies through a mix of `add_subdirectory`, `FetchContent`, and `find_package`:

*   **fmt & spdlog**: Included via subdirectories. The `SPDLOG_FMT_EXTERNAL` option is set to `ON` to ensure `spdlog` uses the external `fmt` library [CMakeLists.txt:26-28]().
*   **yaml-cpp**: Downloaded and configured at build time using `FetchContent` [CMakeLists.txt:29-34]().
*   **Protobuf**: The system supports two discovery methods based on the environment. If `PROTOBUF_FROM_SOURCE` is set to "True" (typically in Docker environments), it uses `CONFIG` mode; otherwise, it defaults to standard `find_package` [CMakeLists.txt:44-48]().

### 2. Library Compilation

The `AstraSim` static library is composed of source files from across the repository, including the system layer, workload layer, and external frontends [CMakeLists.txt:68]().

**Entity Association Diagram: Source to Library Mapping**
```mermaid
graph TD
    subgraph "Source Groups (Code Entity Space)"
        S1["system/*.cc"]
        S2["workload/*.cc"]
        S3["astraccl/*.cc"]
        S4["common/*.cc"]
        S5["chakra/src/feeder_v3/*.cpp"]
        S6["analytical/remote_memory/*.cc"]
    end

    subgraph "CMake Target"
        LIB["add_library(AstraSim STATIC)"]
    end

    S1 & S2 & S3 & S4 & S5 & S6 --> LIB
    
    LIB -->|"target_link_libraries"| D1["fmt::fmt"]
    LIB -->|"target_link_libraries"| D2["spdlog::spdlog"]
    LIB -->|"target_link_libraries"| D3["yaml-cpp"]
    LIB -->|"target_link_libraries"| D4["protobuf::libprotobuf"]
```
Sources: [CMakeLists.txt:51-68](), [CMakeLists.txt:71-80]()

### 3. Include Directory Configuration

Include paths are managed to allow seamless access to headers across different modules. The system distinguishes between `PUBLIC` (propagated to consumers) and `PRIVATE` (internal to the library) headers.

| Path | Visibility | Purpose |
| :--- | :--- | :--- |
| `${CMAKE_CURRENT_SOURCE_DIR}` | PUBLIC | Root access for system/workload headers |
| `extern/graph_frontend/chakra/` | PUBLIC | Chakra ETFeeder and Protobuf schemas |
| `extern/helper/` | PRIVATE | Internal helper utilities (json, cxxopts) |
| `${Protobuf_INCLUDE_DIRS}` | PUBLIC | Protobuf header access |

Sources: [CMakeLists.txt:84-94]()

## Data Flow and Build Logic

The following diagram illustrates how CMake processes the environment variables and dependencies to configure the final build target.

**Build Logic Flow: Protobuf and Dependency Resolution**
```mermaid
flowchart TD
    ENV{"$ENV{PROTOBUF_FROM_SOURCE} == 'True'?"}
    
    ENV -- "Yes" --> FIND_CONFIG["find_package(protobuf CONFIG REQUIRED)"]
    ENV -- "No" --> FIND_STD["find_package(Protobuf REQUIRED)"]
    
    FIND_CONFIG --> LINK_CONFIG["target_link_libraries(AstraSim PUBLIC protobuf::libprotobuf)"]
    FIND_STD --> LINK_STD["target_link_libraries(AstraSim PUBLIC ${Protobuf_LIBRARIES})"]
    
    FETCH["FetchContent(yaml-cpp)"] --> MAKE_AVAIL["FetchContent_MakeAvailable"]
    
    MAKE_AVAIL --> TARGET["add_library(AstraSim STATIC)"]
    LINK_CONFIG --> TARGET
    LINK_STD --> TARGET
```
Sources: [CMakeLists.txt:29-34](), [CMakeLists.txt:44-48](), [CMakeLists.txt:76-80]()

## Output Configuration

The build system defines specific directories for the generated artifacts to ensure a consistent structure across different backend builds [CMakeLists.txt:98-103]():

*   **Runtime Output**: `${CMAKE_CURRENT_BINARY_DIR}/../bin/`
*   **Library Output**: `${CMAKE_CURRENT_BINARY_DIR}/../lib/`
*   **Archive Output**: `${CMAKE_CURRENT_BINARY_DIR}/../lib/`

## Helper Libraries

The `extern/helper` directory contains header-only or small utility libraries that are used by ASTRA-sim but managed outside the core logic:

*   **spdlog_setup**: Provides TOML-based configuration for the `spdlog` library [extern/helper/spdlog_setup/conf.h:13-24]().
*   **cxxopts**: A lightweight C++ option parser library used for command-line arguments [extern/helper/cxxopts/cxxopts.hpp:82-91]().
*   **nlohmann/json**: A JSON for Modern C++ library used for parsing system and memory configurations [extern/helper/json/json.hpp:97-141]().

Sources: [extern/helper/spdlog_setup/conf.h:1-24](), [extern/helper/cxxopts/cxxopts.hpp:1-91](), [extern/helper/json/json.hpp:1-141]()

---

# Page: Building Backend Variants

# Building Backend Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [astra-sim/network_frontend/analytical/CMakeLists.txt](astra-sim/network_frontend/analytical/CMakeLists.txt)
- [build/astra_analytical/CMakeLists.txt](build/astra_analytical/CMakeLists.txt)
- [build/astra_analytical/build.sh](build/astra_analytical/build.sh)
- [build/astra_garnet/build.sh](build/astra_garnet/build.sh)
- [build/astra_htsim/CMakeLists.txt](build/astra_htsim/CMakeLists.txt)
- [build/astra_htsim/build.sh](build/astra_htsim/build.sh)
- [build/astra_htsim/htsim_astrasim.patch](build/astra_htsim/htsim_astrasim.patch)
- [build/astra_ns3/build_3.17.sh](build/astra_ns3/build_3.17.sh)

</details>



## Purpose and Scope

This document details the build process for each ASTRA-sim backend variant: Analytical (congestion-aware and congestion-unaware), NS-3, Garnet, and HTSim. Each backend has its own build script and configuration that produces a standalone executable integrated with the ASTRA-sim core library.

For information about building the core ASTRA-sim library, see [Building with CMake](7.1). For details on backend API interfaces, see [Backend API Interfaces](3.1). For Docker-based builds, see [Docker Containers](7.3).

## Backend Build Architecture

ASTRA-sim uses a two-stage build approach:

1.  **Core Library Compilation**: The `libAstraSim.a` static library is built via CMake from the project root.
2.  **Backend-Specific Linking**: Each backend's build script links the core library with backend-specific network simulation code to produce an executable.

This separation allows the core simulation logic to remain independent of the network backend implementation.

**Sources**: [build/astra_analytical/CMakeLists.txt:24-30](), [build/astra_ns3/build_3.17.sh:26-34](), [build/astra_garnet/build.sh:30-54](), [build/astra_htsim/CMakeLists.txt:25-31]()

## Build System Overview

```mermaid
graph TB
    subgraph "Build Scripts"
        AnalyticalScript["build/astra_analytical/build.sh"]
        NS3Script["build/astra_ns3/build_3.17.sh"]
        GarnetScript["build/astra_garnet/build.sh"]
        HTSimScript["build/astra_htsim/build.sh"]
    end
    
    subgraph "Core Library Build"
        CoreCMake["CMakeLists.txt Root"]
        AstraSimLib["libAstraSim.a"]
    end
    
    subgraph "Backend Libraries"
        AnalyticalLib["Analytical Network Backend"]
        NS3Lib["NS-3 Simulator"]
        GarnetLib["gem5/Garnet"]
        HTSimLib["HTSim Backend"]
    end
    
    subgraph "Executables"
        ExecUnaware["AstraSim_Analytical_Congestion_Unaware"]
        ExecAware["AstraSim_Analytical_Congestion_Aware"]
        ExecNS3["AstraSimNetwork"]
        ExecGarnet["gem5.opt"]
        ExecHTSim["AstraSim_HTSim"]
    end
    
    AnalyticalScript --> CoreCMake
    NS3Script --> CoreCMake
    GarnetScript --> CoreCMake
    HTSimScript --> CoreCMake
    
    CoreCMake --> AstraSimLib
    
    AnalyticalScript --> AnalyticalLib
    NS3Script --> NS3Lib
    GarnetScript --> GarnetLib
    HTSimScript --> HTSimLib
    
    AstraSimLib --> ExecUnaware
    AstraSimLib --> ExecAware
    AstraSimLib --> ExecNS3
    AstraSimLib --> ExecGarnet
    AstraSimLib --> ExecHTSim
    
    AnalyticalLib --> ExecUnaware
    AnalyticalLib --> ExecAware
    NS3Lib --> ExecNS3
    GarnetLib --> ExecGarnet
    HTSimLib --> ExecHTSim
```

**Sources**: [build/astra_analytical/build.sh:1-155](), [build/astra_ns3/build_3.17.sh:1-92](), [build/astra_garnet/build.sh:1-70](), [build/astra_htsim/build.sh:1-110]()

## Analytical Backend

The analytical backend provides fast simulation with two variants for different fidelity levels.

### Build Script Location

The build script is located at [build/astra_analytical/build.sh:1-155]().

### Build Targets

| Target | Description | Executable Name |
|--------|-------------|-----------------|
| `congestion_unaware` | Fast simulation without congestion modeling | `AstraSim_Analytical_Congestion_Unaware` |
| `congestion_aware` | Detailed simulation with congestion modeling | `AstraSim_Analytical_Congestion_Aware` |
| `all` (default) | Both variants | Both executables |

[build/astra_analytical/CMakeLists.txt:22]()

### Build Commands

| Command | Action |
|---------|--------|
| `./build.sh` | Build all targets (default) |
| `./build.sh -t congestion_unaware` | Build congestion unaware only |
| `./build.sh -t congestion_aware` | Build congestion aware only |
| `./build.sh -d` | Build in debug mode with sanitizers |
| `./build.sh -l` | Clean all build artifacts |

[build/astra_analytical/build.sh:105-120]()

### Build Process Flow

```mermaid
sequenceDiagram
    participant User
    participant BuildScript["build.sh"]
    participant Protoc["protoc"]
    participant CMake
    participant Make["cmake --build"]
    participant Output["build/bin/"]
    
    User->>BuildScript: ./build.sh -t target
    BuildScript->>BuildScript: Validate target (all/congestion_unaware/congestion_aware)
    BuildScript->>BuildScript: Setup build directory
    
    BuildScript->>Protoc: Compile et_def.proto
    Note over Protoc: Generates et_def.pb.h, et_def.pb.cc
    
    BuildScript->>CMake: cmake .. -DBUILDTARGET=target
    CMake->>CMake: Configure AstraSim core library
    CMake->>CMake: Configure analytical backend library
    CMake->>CMake: Configure frontend executables
    
    BuildScript->>Make: cmake --build . -j threads
    Make->>Output: Generate executable(s)
    
    BuildScript->>BuildScript: Create backward compatibility symlinks
    Output-->>User: Build complete
```

**Sources**: [build/astra_analytical/build.sh:130-154]()

### Protobuf Compilation

Before building, the script compiles Chakra Execution Trace protobuf definitions:

```bash
protoc et_def.proto \
  --proto_path="${CHAKRA_ET_DIR}" \
  --cpp_out="${CHAKRA_ET_DIR}"
```

This generates `et_def.pb.h` and `et_def.pb.cc` used by the Chakra graph frontend.

[build/astra_analytical/build.sh:10-23]()

### CMake Configuration

The analytical backend uses two CMakeLists.txt files:

#### Top-Level Configuration
[build/astra_analytical/CMakeLists.txt:1-31]() defines:
- C++17 standard requirement.
- Build type (Release/Debug) with appropriate flags.
- `BUILDTARGET` cache variable for target selection.
- Subdirectory inclusions for core library (`AstraSim`) and backend (`Analytical`).

#### Frontend Configuration
[astra-sim/network_frontend/analytical/CMakeLists.txt:1-81]() defines:
- Source file collection for common, congestion_unaware, and congestion_aware components.
- Executable targets `AstraSim_Analytical_Congestion_Unaware` and `AstraSim_Analytical_Congestion_Aware`.
- Library linking: `AstraSim` core + `Analytical_Congestion_Unaware` or `Analytical_Congestion_Aware`.

### Build Output Structure

The script creates symlinks for backward compatibility:
- `AnalyticalAstra/bin/AnalyticalAstra` -> `bin/AstraSim_Analytical_Congestion_Unaware`
- `AstraCongestion/bin/AstraCongestion` -> `bin/AstraSim_Analytical_Congestion_Aware`

[build/astra_analytical/build.sh:71-93]()

## NS-3 Backend

The NS-3 backend integrates ASTRA-sim with the NS-3 discrete-event network simulator.

### Build Script Location

The build script is located at [build/astra_ns3/build_3.17.sh:1-92]().

### Build Commands

| Command | Action |
|---------|--------|
| `./build_3.17.sh -c` | Build NS-3 backend |
| `./build_3.17.sh -d` | Build in debug mode with GDB |
| `./build_3.17.sh -r` | Compile and run sample simulation |
| `./build_3.17.sh -l` | Run NS-3 distclean |

[build/astra_ns3/build_3.17.sh:73-91]()

### Build Process

The NS-3 build process copies the network frontend files into the NS-3 `scratch` directory for compilation using the NS-3 `waf` build system.

```bash
cp "${ASTRA_SIM_DIR}"/network_frontend/ns3/AstraSimNetwork.cc "${NS3_DIR}"/simulation/scratch/
cp "${ASTRA_SIM_DIR}"/network_frontend/ns3/*.h "${NS3_DIR}"/simulation/scratch/
cd "${NS3_DIR}/simulation"
CC='gcc-5' CXX='g++-5' ./waf configure 
CC='gcc-5' CXX='g++-5' ./waf build 
```

[build/astra_ns3/build_3.17.sh:26-34]()

### Run and Debug

The script includes a `run` function that executes the simulation using `waf --run`, passing necessary configuration files (workload, system, network, memory).

[build/astra_ns3/build_3.17.sh:36-45]()

## Garnet Backend

The Garnet backend integrates ASTRA-sim with gem5's Garnet network-on-chip simulator.

### Build Script Location

The build script is located at [build/astra_garnet/build.sh:1-70]().

### Build Commands

| Command | Action |
|---------|--------|
| `./build.sh -c` | Build Garnet backend |
| `./build.sh -l` | Clean build artifacts |
| `./build.sh -lr` | Clean build and result directories |

[build/astra_garnet/build.sh:58-69]()

### Symbolic Link Integration

The Garnet build uses a unique approach where it creates symbolic links of the ASTRA-sim core into its own directory structure before invoking the gem5 build system.

```bash
cd "${ASTRA_SIM_DIR}"/system
ln -s ../../astra-sim
# ... repeats for collective, topology, memory, scheduling, workload ...
cd "${GEM5_DIR}"
./my_scripts/build_Garnet_standalone.sh
```

[build/astra_garnet/build.sh:31-44]()

### Build Output

The build produces a `gem5.opt` binary which is then copied to the `build/astra_garnet/build/` directory.

[build/astra_garnet/build.sh:45]()

## HTSim Backend

HTSim provides a high-fidelity network simulation backend, often used for detailed congestion and protocol analysis.

### Build Script Location

The build script is located at [build/astra_htsim/build.sh:1-110]().

### HTSim Patching

A critical step in the HTSim build is applying a patch to the `csg-htsim` submodule to enable ASTRA-sim callbacks for flow completion.

```bash
patch -p1 -d "${SCRIPT_DIR:?}"/../../extern/network_backend/csg-htsim \
  --forward --reject-file=- -i "${SCRIPT_DIR:?}"/htsim_astrasim.patch
```

[build/astra_htsim/build.sh:40-52]()

The patch inserts entry points into `sim/tcp.cpp` to call `astrasim_flow_finish_send_cb` and `astrasim_flow_finish_recv_cb`.

[build/astra_htsim/htsim_astrasim.patch:1-38]()

### Build Commands

| Command | Action |
|---------|--------|
| `./build.sh` | Standard release build |
| `./build.sh -d` | Debug build |
| `./build.sh -l` | Cleanup build and generated protobufs |

[build/astra_htsim/build.sh:80-92]()

## Summary of Executables and Backends

| Backend | Build System | Primary Executable |
|---------|--------------|--------------------|
| Analytical | CMake | `AstraSim_Analytical_Congestion_Aware` |
| NS-3 | Waf | `scratch/AstraSimNetwork` |
| Garnet | SCons (gem5) | `gem5.opt` |
| HTSim | CMake | `AstraSim_HTSim` |

**Sources**: [build/astra_analytical/CMakeLists.txt:30](), [build/astra_ns3/build_3.17.sh:38](), [build/astra_garnet/build.sh:9](), [build/astra_htsim/CMakeLists.txt:31]()

---

# Page: Docker Containers

# Docker Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [utils/build_docker_image.sh](utils/build_docker_image.sh)
- [utils/start_docker_container.sh](utils/start_docker_container.sh)

</details>



## Purpose and Scope

This document explains the Docker-based development environment for ASTRA-sim, including the Dockerfile structure, dependency installation (Abseil and Protobuf), and container usage patterns. Docker containers provide a reproducible build environment that ensures consistent compilation across different host systems by isolating the toolchain and library dependencies from the host OS.

For information on the core CMake build system, see [Building with CMake](#7.1). For details on building specific backend variants, see [Building Backend Variants](#7.2).

---

## Docker Image Architecture

The ASTRA-sim Docker image is based on Ubuntu 22.04 and includes all dependencies required to build and run simulations. The image setup follows a layered approach, installing system packages first, then building external dependencies from source, and finally configuring the Python environment.

### Code Entity Mapping: Docker Layers
```mermaid
graph TB
    Base["ubuntu:22.04<br/>Base Image"]
    System["System Dependencies<br/>gcc, g++, cmake, MPI<br/>Python 3.11"]
    Venv["Python Virtual Environment<br/>/opt/venv/astra-sim"]
    Abseil["Abseil C++ Library<br/>Version 20240722.0<br/>/opt/abseil-cpp-*"]
    Protobuf["Protobuf Library<br/>Version 29.0<br/>/opt/protobuf-*"]
    Env["Environment Configuration<br/>PATH, PYTHONPATH<br/>absl_DIR, protobuf_DIR"]
    Workdir["Working Directory<br/>/app/astra-sim"]
    
    Base --> System
    System --> Venv
    Venv --> Abseil
    Abseil --> Protobuf
    Protobuf --> Env
    Env --> Workdir
```

**Sources:** [Dockerfile:1-95]()

---

## Base Image and System Dependencies

The Docker image starts with Ubuntu 22.04 and installs essential development tools and libraries. The system dependencies include compilers, build tools, MPI libraries for distributed simulation, and Python for workload generation and analysis tools.

### System Packages

| Package Category | Packages | Purpose |
|-----------------|----------|---------|
| Core Tools | `coreutils`, `wget`, `vim`, `git` | Basic utilities and version control |
| Compilers | `gcc`, `g++`, `clang-format` | C++ compilation and code formatting |
| Build Systems | `make`, `cmake` | Build orchestration |
| Libraries | `libboost-dev`, `libboost-program-options-dev` | Boost library support |
| MPI | `openmpi-bin`, `openmpi-doc`, `libopenmpi-dev` | Multi-process communication |
| Python | `python3.11`, `python3-pip`, `python3-venv` | Python runtime and package management |
| Visualization | `graphviz` | Graph visualization for trace analysis |

The Dockerfile configures `DEBIAN_FRONTEND=noninteractive` to prevent interactive prompts during package installation [Dockerfile:16-16]().

**Sources:** [Dockerfile:14-26]()

---

## Python Virtual Environment

ASTRA-sim uses Python 3.11 with a dedicated virtual environment to isolate Python dependencies. This approach ensures compatibility with newer Python features while avoiding conflicts with system Python packages.

```mermaid
graph LR
    Python["Python 3.11<br/>System Installation"]
    Venv["Virtual Environment<br/>/opt/venv/astra-sim"]
    Path["PATH Variable<br/>Venv binaries first"]
    PythonPath["PYTHONPATH<br/>/app/astra-sim"]
    Packages["Python Packages<br/>numpy, sympy, graphviz,<br/>pandas, protobuf"]
    
    Python --> Venv
    Venv --> Path
    Venv --> PythonPath
    Venv --> Packages
```

The virtual environment is created at `/opt/venv/astra-sim` [Dockerfile:28-28]() and activated by prepending its `bin` directory to the `PATH` environment variable [Dockerfile:29-29](). The ASTRA-sim project directory is added to `PYTHONPATH` to enable Python scripts to import ASTRA-sim modules [Dockerfile:33-33]().

**Key Configuration:**
- Virtual environment path: `/opt/venv/astra-sim` [Dockerfile:28-28]()
- PATH modification: `/opt/venv/astra-sim/bin:$PATH` [Dockerfile:29-29]()
- PYTHONPATH: `/app/astra-sim` [Dockerfile:33-33]()
- Python packages: `numpy`, `sympy`, `graphviz`, `pandas` (for STG dependencies) [Dockerfile:36-36]()

**Sources:** [Dockerfile:27-37]()

---

## Abseil C++ Library Installation

Abseil is installed from source as a required dependency for Protobuf. The installation uses CMake with specific configuration options to ensure compatibility with ASTRA-sim's build system.

### Abseil Build Configuration

```mermaid
graph TB
    Download["Download Abseil 20240722.0<br/>Latest LTS as of 10/31/2024"]
    Extract["Extract to<br/>/opt/abseil-cpp-20240722.0"]
    Configure["CMake Configuration<br/>-DCMAKE_CXX_STANDARD=14<br/>-DCMAKE_BUILD_TYPE=Release<br/>-DCMAKE_INSTALL_PREFIX=install"]
    Build["Parallel Build<br/>cmake --build . --target install<br/>--parallel $(nproc)"]
    EnvVar["Set Environment Variable<br/>absl_DIR=/opt/abseil-cpp-*/install"]
    
    Download --> Extract
    Extract --> Configure
    Configure --> Build
    Build --> EnvVar
```

The Abseil version is parameterized using the `ABSL_VER` build argument (default: `20240722.0`) [Dockerfile:42-42](). The library is built with C++14 standard and Release configuration for optimal performance [Dockerfile:52-55]().

**Installation Details:**
- Version: `20240722.0` (LTS release) [Dockerfile:42-42]()
- Source location: `/opt/abseil-cpp-20240722.0` [Dockerfile:45-47]()
- Install prefix: `/opt/abseil-cpp-20240722.0/install` [Dockerfile:55-55]()
- Environment variable: `absl_DIR` [Dockerfile:57-57]()
- Build type: Release with C++14 standard [Dockerfile:53-54]()

**Sources:** [Dockerfile:40-58]()

---

## Protobuf Library Installation

Protobuf is built from source with specific configuration to use the previously installed Abseil library. ASTRA-sim uses Protobuf for parsing Chakra execution trace files (`.et` format).

### Protobuf Build Process

| Build Stage | Configuration | Details |
|-------------|---------------|---------|
| Download | Version 29.0 (v5.29.0) | Latest stable as of Feb 2025 [Dockerfile:63-67]() |
| Extract | `/opt/protobuf-29.0` | Source directory [Dockerfile:68-68]() |
| CMake Configure | C++14, Release, Abseil provider | Uses installed Abseil [Dockerfile:73-78]() |
| Build | Parallel with `$(nproc)` | Multi-threaded compilation [Dockerfile:79-79]() |
| Install | `/opt/protobuf-29.0/install` | Installation prefix [Dockerfile:78-78]() |
| Python Package | `protobuf==5.29` | Matching version for Python [Dockerfile:84-84]() |

**Key CMake Options:**
- `-DCMAKE_CXX_STANDARD=14`: C++14 compatibility [Dockerfile:74-74]()
- `-DCMAKE_BUILD_TYPE=Release`: Optimized build [Dockerfile:75-75]()
- `-Dprotobuf_BUILD_TESTS=OFF`: Skip test compilation [Dockerfile:76-76]()
- `-Dprotobuf_ABSL_PROVIDER=package`: Use system-installed Abseil [Dockerfile:77-77]()
- `-DCMAKE_INSTALL_PREFIX`: Custom installation location [Dockerfile:78-78]()

**Environment Configuration:**
```bash
PATH="/opt/protobuf-29.0/install/bin:$PATH"
protobuf_DIR="/opt/protobuf-29.0/install"
PROTOBUF_FROM_SOURCE=True
```
**Sources:** [Dockerfile:61-88]()

---

## Build and Usage Scripts

The repository provides utility scripts to manage the Docker lifecycle, from building the image to starting the interactive container.

### Code Entity Mapping: Utility Scripts
```mermaid
graph LR
    User["User"]
    BuildScript["utils/build_docker_image.sh"]
    StartScript["utils/start_docker_container.sh"]
    DockerEng["Docker Engine"]
    Image["astrasim/astra-sim:latest"]
    Container["Running Container"]

    User -- "1. Executes" --> BuildScript
    BuildScript -- "docker build" --> DockerEng
    DockerEng -- "Creates" --> Image
    User -- "2. Executes" --> StartScript
    StartScript -- "docker run -v" --> DockerEng
    DockerEng -- "Spawns" --> Container
    Container -- "Mounts" --> ProjectDir["$PROJECT_DIR"]
```

### Building the Docker Image
The `build_docker_image.sh` script automates the image creation process. It identifies the project root and executes `docker build` with the tag `astrasim/astra-sim:latest` [utils/build_docker_image.sh:12-20]().

### Using the Docker Container
The `start_docker_container.sh` script launches the container with a volume mount, allowing the host's source code to be synchronized with the container's `/app/astra-sim` directory [utils/start_docker_container.sh:19-22]().

**Command Breakdown:**
- `-v "${PROJECT_DIR}:/app/astra-sim"`: Mounts the local repository into the container [utils/start_docker_container.sh:20-20]().
- `astrasim/astra-sim:latest`: Uses the image built by the build script [utils/start_docker_container.sh:21-21]().
- `/bin/bash`: Starts an interactive shell [utils/start_docker_container.sh:22-22]().

**Sources:** [utils/build_docker_image.sh:1-26](), [utils/start_docker_container.sh:1-23]()

---

## Environment Variables Reference

The Docker image configures several environment variables that affect build and runtime behavior:

| Variable | Value | Purpose |
|----------|-------|---------|
| `DEBIAN_FRONTEND` | `noninteractive` | Prevent interactive apt prompts [Dockerfile:16-16]() |
| `PATH` | `/opt/venv/astra-sim/bin:...` | Python venv binaries priority [Dockerfile:29-29]() |
| `PATH` | `/opt/protobuf-29.0/install/bin:...` | Protobuf compiler (`protoc`) [Dockerfile:80-80]() |
| `PYTHONPATH` | `/app/astra-sim` | ASTRA-sim Python module imports [Dockerfile:33-33]() |
| `absl_DIR` | `/opt/abseil-cpp-20240722.0/install` | Abseil CMake package location [Dockerfile:57-57]() |
| `protobuf_DIR` | `/opt/protobuf-29.0/install` | Protobuf CMake package location [Dockerfile:81-81]() |
| `PROTOBUF_FROM_SOURCE` | `True` | Signal source-built Protobuf [Dockerfile:87-87]() |

**Sources:** [Dockerfile:16-87]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/general_question.md](.github/ISSUE_TEMPLATE/general_question.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/build-analytical.yml](.github/workflows/build-analytical.yml)
- [.github/workflows/build.sh](.github/workflows/build.sh)
- [.github/workflows/setup.sh](.github/workflows/setup.sh)
- [.github/workflows/test.sh](.github/workflows/test.sh)
- [.github/workflows/workflow_main.yml](.github/workflows/workflow_main.yml)

</details>



This page documents the Continuous Integration (CI) setup for ASTRA-sim, explaining how automated building and testing are configured to ensure code quality and functionality across the codebase. For information about building ASTRA-sim manually, see section 7.1, and for containerized development environments, see section 7.3.

## CI Pipeline Overview

ASTRA-sim employs GitHub Actions for continuous integration, automatically testing code changes to maintain stability and functionality. The CI pipeline is defined in `workflow_main.yml` and runs on every push to the `master` branch and on all pull requests targeting `master`. The workflow executes on an `ubuntu-22.04` runner with `BUILD_TYPE` set to `Release`.

```mermaid
flowchart TD
    subgraph "workflow_main.yml"
        PR["Push to master\nor Pull Request"]
        Checkout["actions/checkout@v3\nwith submodules: recursive"]
        Setup["setup.sh\nInstall system dependencies"]
        Build["build.sh\nCompile backends"]
        Test["test.sh\nRun regression tests"]
        
        PR --> Checkout
        Checkout --> Setup
        Setup --> Build
        Build --> Test
    end
```

Sources: [.github/workflows/workflow_main.yml:1-29]()

## Workflow Configuration

The CI workflow is defined in `workflow_main.yml` and orchestrates three main shell scripts located in `.github/workflows/`. Each script is invoked as a separate step in the GitHub Actions job.

### Workflow Structure

| Step | Script | Purpose | Key Options |
|------|--------|---------|-------------|
| Setup | `setup.sh` | Install system and Python dependencies, configure Chakra | Runs with `sudo` |
| Build | `build.sh` | Compile analytical and NS-3 backends | NS-3 built with `-c` flag |
| Test | `test.sh` | Execute regression test suite | Calls `tests/run_all.sh` |

```mermaid
flowchart LR
    Main["workflow_main.yml"]
    Setup["setup.sh"]
    Build["build.sh"]
    Test["test.sh"]
    RunAll["tests/run_all.sh"]
    
    Main -->|"sudo call"| Setup
    Main -->|"call"| Build
    Main -->|"call"| Test
    Test -->|"executes"| RunAll
    
    subgraph ".github/workflows/"
        Setup
        Build
        Test
    end
    
    subgraph "tests/"
        RunAll
    end
```

Sources: [.github/workflows/workflow_main.yml:16-28](), [.github/workflows/setup.sh:1-31](), [.github/workflows/build.sh:1-13](), [.github/workflows/test.sh:1-10]()

### Environment Setup

The `setup.sh` script installs all dependencies required for building and testing ASTRA-sim. It performs system package installation via `apt`, Python package installation via `pip3`, and configures the Chakra graph frontend.

#### Installed Components

| Category | Components | Installation Method |
|----------|------------|---------------------|
| Core Utilities | `coreutils`, `wget`, `vim`, `git` | `apt install` |
| Compilers & Build Tools | `gcc-11`, `g++-11`, `make`, `cmake` | `apt install` |
| Code Quality Tools | `clang-format` | `apt install` |
| Libraries | `libboost-dev`, `libboost-program-options-dev`, `libprotobuf-dev`, `protobuf-compiler` | `apt install` |
| Python | `python3.11`, `python3-pip` | `apt install` |
| MPI | `openmpi-bin`, `openmpi-doc`, `libopenmpi-dev` | `apt install` |
| Python Packages | `protobuf==5.29.0` (then upgraded) | `pip3 install` |
| Graph Frontend | Chakra from `extern/graph_frontend/chakra` | `pip3 install .` |

#### Chakra Installation Process

The script installs Chakra from the git submodule located at `extern/graph_frontend/chakra` and applies a protobuf version upgrade as a workaround for version mismatches:

```bash
cd ${PROJ_DIR}/extern/graph_frontend/chakra
pip3 install .
pip3 install --upgrade protobuf
```

Sources: [.github/workflows/setup.sh:8-29]()

### Build Process

The `build.sh` script compiles ASTRA-sim with two network backends. The script executes backend-specific build scripts located in the `build/` directory:

```bash
${PROJ_DIR}/build/astra_analytical/build.sh
${PROJ_DIR}/build/astra_ns3/build.sh -c
```

#### Backend Build Configuration

| Backend | Build Script | Flags | Output Binary |
|---------|--------------|-------|---------------|
| Analytical | `build/astra_analytical/build.sh` | None | Congestion-aware and congestion-unaware variants |
| NS-3 | `build/astra_ns3/build.sh` | `-c` (clean build) | `ns3.42-AstraSimNetwork` executable |

```mermaid
flowchart TD
    BuildSh["build.sh"]
    AnalyticalBuild["build/astra_analytical/build.sh"]
    NS3Build["build/astra_ns3/build.sh -c"]
    
    LibAstra["libAstraSim.a\nCore Library"]
    AnalyticalExec["AstraSim_Analytical_*\nExecutables"]
    NS3Exec["ns3.42-AstraSimNetwork"]
    
    BuildSh -->|"executes"| AnalyticalBuild
    BuildSh -->|"executes"| NS3Build
    
    LibAstra -.->|"links to"| AnalyticalBuild
    LibAstra -.->|"links to"| NS3Build
    
    AnalyticalBuild -->|"produces"| AnalyticalExec
    NS3Build -->|"produces"| NS3Exec
```

The Garnet backend is not built in CI as it requires gem5 integration (see section 3.4).

Sources: [.github/workflows/build.sh:7-11]()

### Test Execution

The `test.sh` script invokes the centralized test runner `tests/run_all.sh`, which executes all regression tests. The test runner compares simulation outputs against reference files to verify correct behavior.

```mermaid
flowchart TD
    TestSh["test.sh"]
    RunAll["tests/run_all.sh"]
    Template["tests/rt_template/"]
    Inputs["inputs/\nworkload/"]
    Refs["refs/\nstdout.txt"]
    
    TestSh -->|"executes"| RunAll
    RunAll -->|"runs tests in"| Template
    Template -->|"reads"| Inputs
    Template -->|"compares against"| Refs
    
    subgraph "Test Structure"
        Inputs
        Refs
    end
```

Sources: [.github/workflows/test.sh:7-8]()

## CI Execution Flow

The complete CI process follows this execution flow, from triggering the workflow to reporting results:

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions"
    participant Workflow as "workflow_main.yml"
    participant Setup as "setup.sh"
    participant Build as "build.sh"
    participant Test as "test.sh"
    participant RunAll as "tests/run_all.sh"
    
    GH->>Workflow: "Push to master or PR"
    Workflow->>Workflow: "actions/checkout@v3\nsubmodules: recursive"
    
    Workflow->>Setup: "sudo setup.sh"
    Setup->>Setup: "apt update && apt upgrade"
    Setup->>Setup: "Install gcc-11, cmake, boost, protobuf, openmpi"
    Setup->>Setup: "pip3 install protobuf==5.29.0"
    Setup->>Setup: "cd extern/graph_frontend/chakra\npip3 install ."
    Setup->>Setup: "pip3 install --upgrade protobuf"
    Setup-->>Workflow: "Setup complete"
    
    Workflow->>Build: "build.sh"
    Build->>Build: "build/astra_analytical/build.sh"
    Build->>Build: "build/astra_ns3/build.sh -c"
    Build-->>Workflow: "Build complete"
    
    Workflow->>Test: "test.sh"
    Test->>RunAll: "tests/run_all.sh"
    RunAll->>RunAll: "Execute ASTRA-sim simulation"
    RunAll->>RunAll: "Compare output to reference files"
    RunAll-->>Test: "Tests complete"
    Test-->>Workflow: "Test results"
    
    Workflow-->>GH: "Report pass/fail"
```

Sources: [.github/workflows/workflow_main.yml:16-28](), [.github/workflows/setup.sh:9-29](), [.github/workflows/build.sh:7-11](), [.github/workflows/test.sh:7-8]()

## Code Ownership and Contributions

The CI process is supported by a defined code ownership structure in `.github/CODEOWNERS`, ensuring that changes to specific layers are reviewed by relevant experts.

### Domain Experts

| Component | Owners |
|-----------|--------|
| **General Chair** | `@tushar-krishna` |
| **Workload Layer** | `@JoongunPark` |
| **System Layer** | `@changhai0109` |
| **Analytical Network** | `@willjwon` |
| **NS-3 Network** | `@jinsun-yoo` |

For Pull Requests, the final review authority is assigned to a core group of maintainers: `@tushar-krishna`, `@jinsun-yoo`, `@changhai0109`, `@willjwon`, and `@feris-amd`.

Sources: [.github/CODEOWNERS:13-47]()

### Contribution Workflow

To maintain code quality, contributors are encouraged to use the provided templates:
- **Bug Reports**: Describe the bug, steps to reproduce, and expected behavior.
- **Feature Requests**: Describe the problem and proposed solution.
- **Pull Requests**: Provide a concise summary, a detailed test plan (environment, steps, commands, and results), and additional notes.

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:9-20](), [.github/ISSUE_TEMPLATE/feature_request.md:9-14](), [.github/PULL_REQUEST_TEMPLATE.md:1-14]()

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [extern/helper/spdlog_setup/conf.h](extern/helper/spdlog_setup/conf.h)
- [extern/helper/spdlog_setup/details/conf_impl.h](extern/helper/spdlog_setup/details/conf_impl.h)
- [extern/helper/spdlog_setup/details/setup_error.h](extern/helper/spdlog_setup/details/setup_error.h)
- [extern/helper/spdlog_setup/details/template_impl.h](extern/helper/spdlog_setup/details/template_impl.h)
- [extern/helper/spdlog_setup/details/third_party/cpptoml.h](extern/helper/spdlog_setup/details/third_party/cpptoml.h)
- [utils/install_chakra.sh](utils/install_chakra.sh)

</details>



## Purpose and Scope

This document catalogs all external dependencies required by ASTRA-sim, including git submodules, system packages, and third-party libraries. It explains the role of each dependency, how they are integrated into the build system, and where they are used in the codebase.

For information about the build process itself, see [Building with CMake](#7.1) and [Building Backend Variants](#7.2). For Docker environment setup, see [7.3 Docker Containers]().

---

## Dependency Categories Overview

ASTRA-sim's external dependencies are organized into primary categories based on their role in the distributed AI simulation pipeline:

| Category | Integration Method | Examples |
|----------|-------------------|----------|
| **Graph Frontend** | Git Submodule | Chakra execution trace parser |
| **Network Backends** | Git Submodules | Analytical, NS-3, CSG-HTSim |
| **Memory Backends** | Git Submodules | Analytical remote memory |
| **Helper Libraries** | Git Submodules | fmt, spdlog, spdlog_setup |
| **System Dependencies** | Package Manager | Protobuf, Abseil, Boost, OpenMPI |

Sources: [.gitmodules:1-21]()

---

## Git Submodule Dependencies

ASTRA-sim uses git submodules to manage most of its external dependencies. These are automatically cloned and linked during the build process.

### Submodule Architecture

```mermaid
graph TB
    subgraph "ASTRA-sim Core"
        Core["astra-sim/"]
    end
    
    subgraph "extern/graph_frontend/"
        Chakra["chakra/<br/>MLCommons Chakra<br/>Execution Trace Parser"]
    end
    
    subgraph "extern/network_backend/"
        NetAna["analytical/<br/>astra-network-analytical<br/>Event Queue Simulation"]
        NetNS3["ns-3/<br/>astra-network-ns3<br/>Discrete-Event Network"]
        NetHtSim["csg-htsim/<br/>CSG-HTSim<br/>Broadcom Network Model"]
    end
    
    subgraph "extern/remote_memory_backend/"
        MemAna["analytical/<br/>astra-memory-analytical<br/>Remote Memory Model"]
    end
    
    subgraph "extern/helper/"
        Fmt["fmt/<br/>fmtlib/fmt<br/>String Formatting"]
        Spdlog["spdlog/<br/>gabime/spdlog<br/>Logging Framework"]
        SpdlogSetup["spdlog_setup/<br/>TOML-based<br/>Logger Config"]
    end
    
    Core -->|"ETFeeder"| Chakra
    Core -->|"AstraNetworkAPI"| NetAna
    Core -->|"AstraNetworkAPI"| NetNS3
    Core -->|"AstraNetworkAPI"| NetHtSim
    Core -->|"AstraRemoteMemoryAPI"| MemAna
    Core -->|"Logger"| Spdlog
    Core -->|"Format Strings"| Fmt
    
    SpdlogSetup -->|"configures"| Spdlog
    Spdlog -.depends on.- Fmt
```

**Diagram: Git Submodule Organization and Dependencies**

Sources: [.gitmodules:1-21](), [extern/helper/spdlog_setup/conf.h:9-11]()

### Submodule Configuration

The `.gitmodules` file defines the primary external repositories:

```mermaid
graph LR
    subgraph "Git Submodules in .gitmodules"
        SM1["extern/graph_frontend/chakra<br/>github.com/astra-sim/chakra"]
        SM2["extern/network_backend/analytical<br/>github.com/astra-sim/astra-network-analytical"]
        SM3["extern/network_backend/ns-3<br/>github.com/astra-sim/astra-network-ns3"]
        SM4["extern/network_backend/csg-htsim<br/>github.com/Broadcom/csg-htsim"]
        SM5["extern/remote_memory_backend/analytical<br/>github.com/astra-sim/astra-memory-analytical"]
        SM6["extern/helper/fmt<br/>github.com/fmtlib/fmt"]
        SM7["extern/helper/spdlog<br/>github.com/gabime/spdlog"]
    end
    
    SM1 -->|"Required for"| WL["Workload Parsing"]
    SM2 -->|"Required for"| NET["Analytical Backend"]
    SM3 -->|"Required for"| NS3["NS-3 Backend"]
    SM4 -->|"Required for"| HTSIM["HTSim Backend"]
    SM5 -->|"Required for"| MEM["Memory Simulation"]
    SM6 -->|"Required for"| LOG["Logging System"]
    SM7 -->|"Required for"| LOG
```

**Diagram: Submodule Paths and Their Purposes**

Sources: [.gitmodules:1-21]()

---

## Graph Frontend: Chakra

**Repository**: `https://github.com/astra-sim/chakra.git`  
**Submodule Path**: `extern/graph_frontend/chakra`  
**Purpose**: Parse MLCommons Chakra execution trace files

### Role in System

The Chakra submodule provides the schema and feeder mechanism for `.et` files (Chakra execution traces). ASTRA-sim's `Workload` class uses the `ETFeeder` to drive simulation by resolving dependencies between compute, communication, and memory nodes.

### Installation and Dependencies

Chakra requires the `param` library for real system trace conversion. The installation is handled by `utils/install_chakra.sh`:
1. Clones `facebookresearch/param` into `extern/graph_frontend/param` [utils/install_chakra.sh:23-31]().
2. Checks out a specific commit (`7b19f586`) for compatibility [utils/install_chakra.sh:28]().
3. Installs the Chakra package via pip [utils/install_chakra.sh:37]().

Sources: [.gitmodules:1-3](), [utils/install_chakra.sh:11-42]()

---

## Network Backends

ASTRA-sim supports multiple network simulation backends through the `AstraNetworkAPI` interface. Each backend is maintained as a separate git submodule.

### Analytical Network Backend
**Repository**: `https://github.com/astra-sim/astra-network-analytical.git`  
**Submodule Path**: `extern/network_backend/analytical`  
Provides fast, event-queue based simulation with both congestion-aware and congestion-unaware modes.

Sources: [.gitmodules:4-6]()

### NS-3 Network Backend
**Repository**: `https://github.com/astra-sim/astra-network-ns3.git`  
**Submodule Path**: `extern/network_backend/ns-3`  
Integrates the ns-3 discrete-event simulator for high-fidelity packet-level modeling, including RDMA queue pair logic.

Sources: [.gitmodules:16-18]()

### CSG-HTSim Backend
**Repository**: `https://github.com/Broadcom/csg-htsim.git`  
**Submodule Path**: `extern/network_backend/csg-htsim`  
A high-throughput network simulator provided by Broadcom for alternative interconnect modeling.

Sources: [.gitmodules:19-21]()

---

## Helper Libraries

### spdlog and spdlog_setup

**Submodule Paths**: `extern/helper/spdlog`, `extern/helper/spdlog_setup`

ASTRA-sim uses `spdlog` for asynchronous, thread-safe logging. To manage complex logging configurations (sinks, patterns, levels) via TOML files, it utilizes `spdlog_setup`.

**Key Entities in spdlog_setup**:
- `spdlog_setup::from_file(toml_path)`: Configures the logging system from a TOML file [extern/helper/spdlog_setup/conf.h:47]().
- `spdlog_setup::details::sink_type`: Enum defining supported sinks like `StdoutSinkMt`, `BasicFileSinkMt`, and `RotatingFileSinkMt` [extern/helper/spdlog_setup/details/conf_impl.h:74-146]().
- `cpptoml`: An internal third-party dependency used by `spdlog_setup` to parse configuration files [extern/helper/spdlog_setup/details/third_party/cpptoml.h:40-52]().

```mermaid
classDiagram
    class spdlog_setup {
        +from_file(string toml_path)
        +from_file_with_tag_replacement()
    }
    class conf_impl {
        <<namespace>>
        +sink_type enum
        +sync_type enum
        +setup(config)
    }
    class cpptoml {
        +parse_file(string path)
        +parser
    }
    spdlog_setup ..> conf_impl : uses
    conf_impl ..> cpptoml : uses for TOML
```

**Diagram: Logging Configuration Infrastructure**

Sources: [extern/helper/spdlog_setup/conf.h:13-61](), [extern/helper/spdlog_setup/details/conf_impl.h:74-158](), [extern/helper/spdlog_setup/details/third_party/cpptoml.h:40-52]()

### fmt Library

**Repository**: `https://github.com/fmtlib/fmt.git`  
**Submodule Path**: `extern/helper/fmt`  
Provides the core string formatting engine used by both the ASTRA-sim core and the `spdlog` library [extern/helper/spdlog_setup/details/conf_impl.h:9-11]().

Sources: [.gitmodules:10-12](), [extern/helper/spdlog_setup/details/template_impl.h:11]()

---

## Summary of Key Dependencies

| Dependency | Source | Role |
|------------|--------|------|
| **Chakra** | Submodule | Execution trace (ET) parsing and graph resolution |
| **Analytical Net** | Submodule | Default network backend for fast simulation |
| **NS-3** | Submodule | High-fidelity network simulation backend |
| **Analytical Mem** | Submodule | Remote memory bandwidth and latency modeling |
| **spdlog** | Submodule | Core logging framework |
| **spdlog_setup** | Helper | TOML-based configuration for loggers |
| **fmt** | Submodule | Modern C++ string formatting |
| **param** | Git Clone | Dependency for Chakra trace conversion |

Sources: [.gitmodules:1-21](), [utils/install_chakra.sh:23-31](), [extern/helper/spdlog_setup/conf.h:1-12]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/remote_memory/analytical/no_memory_expansion.json](examples/remote_memory/analytical/no_memory_expansion.json)
- [inputs/network/dgx_v100_4gpu.yml](inputs/network/dgx_v100_4gpu.yml)
- [inputs/network/dgx_v100_8gpu.yml](inputs/network/dgx_v100_8gpu.yml)
- [inputs/network/hgx_h100_16gpu.yml](inputs/network/hgx_h100_16gpu.yml)
- [inputs/network/hgx_h100_8gpu.yml](inputs/network/hgx_h100_8gpu.yml)
- [inputs/network/tpu_v3_32_2dtorus.yml](inputs/network/tpu_v3_32_2dtorus.yml)
- [inputs/network/tpu_v3_32_ring.yml](inputs/network/tpu_v3_32_ring.yml)
- [inputs/network/tpu_v3_8.yml](inputs/network/tpu_v3_8.yml)
- [inputs/system/analytical/dgx_v100_8gpu.json](inputs/system/analytical/dgx_v100_8gpu.json)
- [inputs/system/analytical/hgx_h100_8gpu.json](inputs/system/analytical/hgx_h100_8gpu.json)
- [inputs/system/analytical/tpu_v3_32_2dtorus.json](inputs/system/analytical/tpu_v3_32_2dtorus.json)

</details>



ASTRA-sim utilizes a multi-file configuration approach to define the hardware environment, communication strategies, and memory characteristics of a distributed system. These configurations decouple the logical workload from the physical hardware implementation, allowing researchers to explore various architectural trade-offs.

### Configuration Hierarchy

The simulation behavior is governed by three primary configuration files:
1.  **System Configuration (JSON)**: Defines NPU-level behaviors, scheduling policies, and collective communication algorithms.
2.  **Network Configuration (YAML)**: Specifies the physical topology, link bandwidths, and latencies.
3.  **Remote Memory Configuration (JSON)**: Defines the memory expansion model and remote memory access characteristics.

### Configuration-to-Code Mapping

The following diagram illustrates how configuration parameters are consumed by the core ASTRA-sim classes.

**Configuration Entity Mapping**
```mermaid
graph TD
    subgraph "Configuration Files"
        SYS_JSON["system.json"]
        NET_YAML["network.yml"]
        MEM_JSON["memory.json"]
    end

    subgraph "Code Entities"
        SysClass["Sys Class (astra-sim/system/Sys.h)"]
        AnalyticalNet["AnalyticalNetwork (astra-sim/network_backend/analytical/...)"]
        RemoteMem["RemoteMemory (astra-sim/remote_memory/...)"]
    end

    SYS_JSON -- "scheduling-policy" --> SysClass
    SYS_JSON -- "all-reduce-implementation" --> SysClass
    NET_YAML -- "topology / npus_count" --> AnalyticalNet
    NET_YAML -- "bandwidth / latency" --> AnalyticalNet
    MEM_JSON -- "memory-type" --> RemoteMem
```
Sources: [astra-sim/system/Sys.h:1-100](), [inputs/system/analytical/dgx_v100_8gpu.json:1-14](), [inputs/network/dgx_v100_8gpu.yml:1-16]()

---

### [System Configuration](#8.1)

The system configuration file (typically `.json`) controls the internal logic of the NPUs and how they coordinate. It defines the `SchedulingPolicy` for managing concurrent streams and maps specific collective operations (e.g., `AllReduce`, `AllGather`) to physical algorithms like `ring` or `direct` across different network dimensions.

Key parameters include:
*   **scheduling-policy**: Determines the order of operation execution (e.g., `LIFO`, `FIFO`).
*   **collective-implementation**: A per-dimension array specifying the algorithm used for collectives [inputs/system/analytical/dgx_v100_8gpu.json:6-9]().
*   **roofline-enabled**: Toggles compute modeling based on peak performance and operational intensity [inputs/system/analytical/hgx_h100_8gpu.json:14-15]().

For detailed field definitions and hardware-specific examples (DGX, HGX), see **[System Configuration](#8.1)**.

---

### [Network Configuration](#8.2)

The network configuration (typically `.yml`) defines the interconnect topology for the `AnalyticalNetwork` backend. It uses a multi-dimensional approach where each entry in the configuration arrays represents a level in the network hierarchy (e.g., intra-node vs. inter-node).

**Network Topology Abstraction**
```mermaid
graph LR
    subgraph "Logical View"
        Config["YAML Config"]
    end

    subgraph "Code Implementation"
        Topology["LogicalTopology Class"]
        AstraNet["AstraNetworkAPI"]
    end

    Config -- "topology: [Ring, Switch]" --> Topology
    Config -- "bandwidth: [400, 50]" --> AstraNet
    Config -- "latency: [936, 1000]" --> AstraNet
```
Sources: [inputs/network/hgx_h100_16gpu.yml:4-18](), [inputs/network/tpu_v3_32_2dtorus.yml:8-17]()

Commonly modeled topologies include:
*   **Ring**: Used in TPU v3 and DGX V100 configurations [inputs/network/tpu_v3_8.yml:8-17]().
*   **Switch**: Used for NVLink-based HGX H100 systems [inputs/network/hgx_h100_8gpu.yml:4-18]().
*   **FullyConnected**: For direct peer-to-peer topologies.

For details on calculating link latencies and bandwidths for various hardware targets, see **[Network Configuration](#8.2)**.

---

### Remote Memory Configuration

The remote memory configuration defines how the simulator handles memory requests that exceed local NPU capacity. Currently, ASTRA-sim supports basic memory expansion models.

Example of a null-memory expansion configuration:
```json
{
    "memory-type": "NO_MEMORY_EXPANSION"
}
```
Sources: [examples/remote_memory/analytical/no_memory_expansion.json:1-3]()

### Reference Hardware Profiles

ASTRA-sim provides pre-configured profiles for industry-standard hardware. These serve as the baseline for performance validation.

| Hardware | Network Topology | BW (GB/s) | System Policy |
| :--- | :--- | :--- | :--- |
| **DGX V100** | 3D Ring [inputs/network/dgx_v100_8gpu.yml:4]() | TBD | LIFO [inputs/system/analytical/dgx_v100_8gpu.json:2]() |
| **HGX H100** | Switch/Ring [inputs/network/hgx_h100_16gpu.yml:4]() | 400 / 50 | LIFO [inputs/system/analytical/hgx_h100_8gpu.json:2]() |
| **TPU v3** | 2D Torus (Ring) [inputs/network/tpu_v3_32_2dtorus.yml:8]() | 80.0 | LIFO [inputs/system/analytical/tpu_v3_32_2dtorus.json:2]() |

Sources: [inputs/network/dgx_v100_8gpu.yml:1-16](), [inputs/network/hgx_h100_16gpu.yml:1-19](), [inputs/network/tpu_v3_32_2dtorus.yml:1-18]()

---

# Page: System Configuration

# System Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim/system/Sys.cc](astra-sim/system/Sys.cc)
- [astra-sim/system/Sys.hh](astra-sim/system/Sys.hh)
- [inputs/system/analytical/dgx_v100_4gpu.json](inputs/system/analytical/dgx_v100_4gpu.json)
- [inputs/system/analytical/dgx_v100_8gpu.json](inputs/system/analytical/dgx_v100_8gpu.json)
- [inputs/system/analytical/hgx_h100_16gpu.json](inputs/system/analytical/hgx_h100_16gpu.json)
- [inputs/system/analytical/hgx_h100_32gpu.json](inputs/system/analytical/hgx_h100_32gpu.json)
- [inputs/system/analytical/hgx_h100_8gpu.json](inputs/system/analytical/hgx_h100_8gpu.json)
- [inputs/system/analytical/tpu_v3_32_2dtorus.json](inputs/system/analytical/tpu_v3_32_2dtorus.json)
- [inputs/system/analytical/tpu_v3_32_ring.json](inputs/system/analytical/tpu_v3_32_ring.json)
- [inputs/system/analytical/tpu_v3_8.json](inputs/system/analytical/tpu_v3_8.json)

</details>



The System Configuration in ASTRA-sim defines the hardware-specific parameters and policies that govern how a node behaves during simulation. This configuration is provided via a JSON file and controls critical aspects such as scheduling policies for communication streams, collective algorithm selections per dimension, memory bandwidth, and compute performance modeling (roofline).

The `Sys` class [astra-sim/system/Sys.hh:34-34]() is the central engine that parses these configurations and instantiates the necessary sub-components like the `SchedulerUnit`, `MemBus`, and `CollectiveImpl`.

### System Configuration Parameters

The following table details the fields available in the system JSON configuration file.

| Field | Type | Description |
| :--- | :--- | :--- |
| `scheduling-policy` | String | Defines the stream scheduling order. Options: `FIFO`, `LIFO`, `EXPLICIT`. |
| `active-chunks-per-dimension` | Integer | Maximum number of concurrent chunks (streams) allowed per network dimension. |
| `preferred-dataset-splits` | Integer | Number of chunks to split a large collective message into for pipelining. |
| `all-reduce-implementation` | Array | List of collective algorithms to use for All-Reduce per dimension (e.g., `["ring", "direct"]`). |
| `all-gather-implementation` | Array | List of collective algorithms to use for All-Gather per dimension. |
| `reduce-scatter-implementation` | Array | List of collective algorithms to use for Reduce-Scatter per dimension. |
| `all-to-all-implementation` | Array | List of collective algorithms to use for All-to-All per dimension. |
| `local-mem-bw` | Double | Local memory bandwidth in GB/s. |
| `roofline-enabled` | Integer | Boolean (0/1) to enable roofline-based compute modeling. |
| `peak-perf` | Double | Peak compute performance (e.g., TFLOPS) used if roofline is enabled. |
| `boost-mode` | Integer | Boolean (0/1) to enable accelerated simulation time for specific phases. |
| `endpoint-delay` | Integer | Fixed latency overhead (in cycles) for communication endpoints. |

**Sources:** [astra-sim/system/Sys.cc:140-200](), [inputs/system/analytical/hgx_h100_8gpu.json:1-17]()

---

### Data Flow: Configuration to Code Entities

When the `Sys` object is initialized, it reads the JSON configuration and populates internal structures. The diagram below illustrates how JSON fields map to the internal classes and variables within the `Sys` engine.

**Configuration Mapping Diagram**
```mermaid
graph TD
    subgraph "JSON Configuration File"
        JSON_Sched["scheduling-policy"]
        JSON_Coll["all-reduce-implementation"]
        JSON_Mem["local-mem-bw"]
        JSON_Roof["roofline-enabled"]
    end

    subgraph "Sys Class (astra-sim/system/Sys.hh)"
        Sys_Obj["Sys Instance"]
        Sys_Obj --> Sched_Unit["SchedulerUnit (scheduler_unit)"]
        Sys_Obj --> Coll_Lookup["CollectiveImplLookup"]
        Sys_Obj --> Mem_Bus["MemBus (memBus)"]
        Sys_Obj --> Roof_Model["Roofline (roofline)"]
    end

    JSON_Sched -- "Sets intra_dimension_scheduling" --> Sched_Unit
    JSON_Coll -- "Populates implementation_per_dimension" --> Coll_Lookup
    JSON_Mem -- "Sets local_mem_bw" --> Mem_Bus
    JSON_Roof -- "Instantiates" --> Roof_Model
```
**Sources:** [astra-sim/system/Sys.cc:140-190](), [astra-sim/system/Sys.hh:38-61]()

---

### Scheduling and Resource Management

The `SchedulerUnit` [astra-sim/system/Sys.hh:38-61]() is responsible for managing the execution of communication streams. It tracks `running_streams` per virtual network (vnet) and ensures that the `active-chunks-per-dimension` (mapped to `queue_threshold`) is not exceeded.

#### Key Functions
- `notify_stream_added(int vnet)`: Called when a new communication chunk is ready. It checks if the `running_streams[vnet]` is below the `queue_threshold` before initializing the stream [astra-sim/system/Sys.cc:74-87]().
- `notify_stream_removed(int vnet, Tick running_time)`: Called upon stream completion. It updates latency statistics and triggers the scheduling of the next waiting stream [astra-sim/system/Sys.cc:101-128]().

**Sources:** [astra-sim/system/Sys.cc:45-72](), [astra-sim/system/Sys.hh:38-61]()

---

### Collective Implementation Selection

ASTRA-sim allows defining different algorithms for each dimension of the network topology. For example, in a 2D Torus, one might use `ring` for Dimension 0 and `direct` for Dimension 1.

**Collective Algorithm Dispatch Flow**
```mermaid
sequenceDiagram
    participant W as Workload (Chakra Node)
    participant S as Sys::generate_all_reduce
    participant L as CollectiveImplLookup
    participant P as CollectivePlan

    W->>S: Request All-Reduce (size, dimensions)
    S->>L: get_collective_implementation(ALL_REDUCE)
    L-->>S: List of CollectiveImpl (e.g., Ring, DoubleBinaryTree)
    S->>P: Construct Plan with algorithm per dimension
    P-->>S: CollectivePlan Object
    S-->>W: DataSet (Simulation Handle)
```
**Sources:** [astra-sim/system/Sys.hh:126-145](), [astra-sim/system/Sys.cc:25-30]()

---

### Reference Hardware Profiles

#### NVIDIA HGX H100 (8-GPU)
This profile enables the roofline model and high-speed local memory tracking.
```json
{
  "scheduling-policy": "LIFO",
  "active-chunks-per-dimension": 2,
  "preferred-dataset-splits": 4,
  "all-reduce-implementation": ["ring"],
  "local-mem-bw": 3350,
  "roofline-enabled": 1,
  "peak-perf": 700
}
```
**Sources:** [inputs/system/analytical/hgx_h100_8gpu.json:1-17]()

#### Google TPU v3 (32-node 2D Torus)
This profile demonstrates multi-dimensional collective configuration.
```json
{
  "scheduling-policy": "LIFO",
  "active-chunks-per-dimension": 1,
  "all-reduce-implementation": ["ring", "ring"],
  "local-mem-bw": 50,
  "boost-mode": 0
}
```
**Sources:** [inputs/system/analytical/tpu_v3_32_2dtorus.json:1-13]()

### Implementation Details: Boost Mode
The `boost-mode` field [inputs/system/analytical/dgx_v100_4gpu.json:12-12]() toggles the `boostedTick()` logic [astra-sim/system/Sys.hh:87-87](). When enabled, the simulator can skip idle cycles or accelerate specific deterministic phases to reduce the wall-clock time of the simulation itself without losing timing accuracy for the simulated hardware.

**Sources:** [astra-sim/system/Sys.cc:181-181](), [astra-sim/system/Sys.hh:87-87]()

---

# Page: Network Configuration

# Network Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/network/analytical/HGX-H100-validated.yml](examples/network/analytical/HGX-H100-validated.yml)
- [examples/network/analytical/Ring_16npus.yml](examples/network/analytical/Ring_16npus.yml)
- [examples/network/analytical/Ring_8npus.yml](examples/network/analytical/Ring_8npus.yml)
- [examples/network/htsim/8nodes.topo](examples/network/htsim/8nodes.topo)
- [examples/network/ns3/sample_4nodes_1D.json](examples/network/ns3/sample_4nodes_1D.json)
- [examples/network/ns3/sample_8nodes_1D.json](examples/network/ns3/sample_8nodes_1D.json)
- [inputs/network/dgx_v100_4gpu.yml](inputs/network/dgx_v100_4gpu.yml)
- [inputs/network/dgx_v100_8gpu.yml](inputs/network/dgx_v100_8gpu.yml)
- [inputs/network/hgx_h100_16gpu.yml](inputs/network/hgx_h100_16gpu.yml)
- [inputs/network/hgx_h100_2gpu.yml](inputs/network/hgx_h100_2gpu.yml)
- [inputs/network/hgx_h100_32gpu.yml](inputs/network/hgx_h100_32gpu.yml)
- [inputs/network/hgx_h100_4gpu.yml](inputs/network/hgx_h100_4gpu.yml)
- [inputs/network/hgx_h100_8gpu.yml](inputs/network/hgx_h100_8gpu.yml)
- [inputs/network/tpu_v3_32_2dtorus.yml](inputs/network/tpu_v3_32_2dtorus.yml)
- [inputs/network/tpu_v3_32_ring.yml](inputs/network/tpu_v3_32_ring.yml)
- [inputs/network/tpu_v3_8.yml](inputs/network/tpu_v3_8.yml)

</details>



This page documents the configuration format for the ASTRA-sim analytical network backend. The analytical network model uses a YAML-based configuration to define hierarchical network topologies, link performance characteristics, and NPU counts across multiple dimensions.

## 1. Configuration Overview

The analytical network configuration is defined in a YAML file that describes a multi-dimensional topology. Each dimension in the configuration corresponds to a level in the network hierarchy (e.g., intra-node, inter-node, inter-rack).

### Key Configuration Fields

| Field | Type | Description |
| :--- | :--- | :--- |
| `topology` | List of Strings | Defines the connectivity pattern for each dimension. Supported values: `Ring`, `Switch`, `FullyConnected`. |
| `npus_count` | List of Integers | Defines the number of NPUs or groups at each dimension. |
| `bandwidth` | List of Floats | Defines the bandwidth per link (per direction) in GB/s for each dimension. |
| `latency` | List of Floats | Defines the latency per link in nanoseconds (ns) for each dimension. |

### Configuration Mapping to Code Entities

The following diagram illustrates how the YAML configuration fields map to the internal representation within the simulator.

**Configuration to Backend Mapping**
```mermaid
graph TD
    subgraph "YAML Configuration File"
        YAML_TOP["topology: [Switch, Ring]"]
        YAML_NPU["npus_count: [8, 4]"]
        YAML_BW["bandwidth: [400, 50]"]
        YAML_LAT["latency: [936.25, 1000]"]
    end

    subgraph "ASTRA-sim Analytical Backend"
        direction LR
        Analytical_Net["AnalyticalNetwork"]
        Topo_Dim["Topology Dimension"]
        
        Analytical_Net --> Topo_Dim
        Topo_Dim --> BW["Link Bandwidth (GB/s)"]
        Topo_Dim --> LAT["Link Latency (ns)"]
        Topo_Dim --> TYPE["Topology Type (Ring/Switch/FC)"]
    end

    YAML_TOP -.-> TYPE
    YAML_NPU -.-> Topo_Dim
    YAML_BW -.-> BW
    YAML_LAT -.-> LAT
```
Sources: [inputs/network/hgx_h100_32gpu.yml:4-18](), [inputs/network/dgx_v100_8gpu.yml:4-15]()

---

## 2. Topology Types

The `topology` field determines how NPUs within a specific dimension are interconnected.

### Ring
NPUs are connected in a closed loop. Each NPU has two neighbors in this dimension. This is often used for modeling NVLink rings or simple torus dimensions.
*   **Example:** `topology: [ Ring ]` [inputs/network/tpu_v3_8.yml:8]()

### Switch
NPUs are connected via a central switch (crossbar). The analytical model typically treats this as a constant-time hop between any two NPUs in the dimension.
*   **Note on Latency:** For `Switch` topologies, the simulator may double the provided latency to account for the round-trip or switch traversal. Users often provide half the measured link latency in the YAML to compensate [inputs/network/hgx_h100_8gpu.yml:15-18]().

### FullyConnected
Every NPU in the dimension has a direct point-to-point link to every other NPU.
*   **Example:** `topology: [ FullyConnected ]` [inputs/network/dgx_v100_8gpu.yml:4]()

---

## 3. Hardware Examples

### NVIDIA DGX V100 (8 GPUs)
The DGX V100 configuration can be modeled as a 3D ring or a simplified 1D/2D structure depending on the simulation fidelity required.

```yaml
# inputs/network/dgx_v100_8gpu.yml
topology: [ Ring, Ring, Ring ]
npus_count: [ 2, 2, 2 ]
bandwidth: [ 25.0, 25.0, 25.0 ]  # Example BW
latency: [ 500, 500, 500 ]       # Example Latency
```
Sources: [inputs/network/dgx_v100_8gpu.yml:4-15]()

### NVIDIA HGX H100 (Validated)
The H100 HGX baseboard utilizes a high-bandwidth NVSwitch. For an 8-GPU node, this is modeled as a single-dimension `Switch` topology.

```yaml
# examples/network/analytical/HGX-H100-validated.yml
topology: [ Switch ]
npus_count: [ 8 ]
bandwidth: [ 400.0 ]  # GB/s
latency: [ 936.25 ]   # ns
```
Sources: [examples/network/analytical/HGX-H100-validated.yml:1-4](), [inputs/network/hgx_h100_8gpu.yml:4-18]()

### Google TPU v3 (32 NPUs, 2D Torus)
TPU v3 pods are often configured as a 2D Torus. In ASTRA-sim, this is represented by two `Ring` dimensions.

```yaml
# inputs/network/tpu_v3_32_2dtorus.yml
topology: [ Ring, Ring ]
npus_count: [ 4, 8 ]    # 4x8 grid = 32 NPUs
bandwidth: [ 80.0, 80.0 ]
latency: [ 1000.0, 1000.0 ]
```
Sources: [inputs/network/tpu_v3_32_2dtorus.yml:8-17]()

---

## 4. Multi-Dimension Data Flow

When multiple dimensions are defined, ASTRA-sim maps the logical NPU IDs to the hierarchical structure. The first entry in the list typically represents the "lowest" dimension (closest to the NPU).

**Hierarchical Topology Resolution**
```mermaid
graph TD
    subgraph "Logical View"
        NPU_ID["NPU ID (0-31)"]
    end

    subgraph "Hierarchical Mapping"
        Dim0["Dimension 0 (Intra-node)"]
        Dim1["Dimension 1 (Inter-node)"]
    end

    subgraph "Code Implementation"
        Sys_Class["Sys Class"]
        Logical_Topo["LogicalTopology"]
        Analytical_Backend["AnalyticalNetwork Backend"]
    end

    NPU_ID --> Dim0
    Dim0 --> Dim1
    Dim1 --> Analytical_Backend
    Sys_Class --> Logical_Topo
    Logical_Topo --> Analytical_Backend
```
Sources: [examples/network/ns3/sample_4nodes_1D.json:1-3](), [inputs/network/hgx_h100_32gpu.yml:4-7]()

### Implementation Details
*   **NPU Indexing:** If `npus_count` is `[8, 4]`, the total NPU count is 32. NPU 0-7 are in the same Dimension 0 group. NPU 0, 8, 16, and 24 belong to the same Dimension 1 group.
*   **Bandwidth:** The `bandwidth` value represents the injection rate into that specific dimension's link. For bi-directional rings, the simulator accounts for the two directions.
*   **Latency:** This is the static wire latency. Total communication time is calculated as `Latency + (Message_Size / Bandwidth)`.

Sources: [inputs/network/tpu_v3_32_ring.yml:3-17](), [inputs/network/hgx_h100_16gpu.yml:15-18]()

---

# Page: Testing and Examples

# Testing and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [tests/rt_template/refs/stdout.txt](tests/rt_template/refs/stdout.txt)
- [tests/rt_template/run.sh](tests/rt_template/run.sh)
- [tests/run_all.sh](tests/run_all.sh)

</details>



ASTRA-sim provides a robust infrastructure for verifying simulator correctness and demonstrating system capabilities through a combination of regression tests and comprehensive examples. The testing framework ensures that changes to the core logic do not break existing collective communication behaviors or timing models, while the example suite serves as a starting point for users to configure their own simulations across different network backends.

## Regression Test Framework

The regression test framework is designed to automate the validation of simulation results against known-good references. It utilizes a template-based approach to define test cases, covering various workload, system, and network configurations.

### Test Infrastructure Overview
The core of the testing system resides in the `tests/` directory. Each test case follows a standardized structure, typically based on the `rt_template` pattern [tests/rt_template/run.sh:1-41](). Tests are executed by a top-level runner script that iterates through all defined regression test cases [tests/run_all.sh:1-12]().

### Verification Mechanism
The framework validates correctness by comparing the standard output of a simulation run against a reference log. This process involves:
1.  **Input Generation**: Dynamically generating Chakra traces or configuration files [tests/rt_template/run.sh:13-17]().
2.  **Simulation Execution**: Running the `AstraSim_Analytical_Congestion_Aware` binary (or other variants) with specific configuration flags [tests/rt_template/run.sh:22-28]().
3.  **Log Sanitization**: Cleaning timestamps and non-deterministic prefixes from the output using `sed` to ensure stable comparisons [tests/rt_template/run.sh:30-32]().
4.  **Diffing**: Performing a `diff` between the cleaned output and the stored reference file (`refs/stdout.txt`) [tests/rt_template/run.sh:34-39]().

### Regression Test Workflow
The following diagram illustrates the lifecycle of a regression test from invocation to validation.

**Regression Test Execution Flow**
```mermaid
graph TD
    subgraph "Test Management"
        RUN_ALL["tests/run_all.sh"] --> RT_TEMPLATE["tests/rt_template/run.sh"]
    end

    subgraph "Execution Phase"
        RT_TEMPLATE --> GEN["inputs/workload/gen.sh"]
        GEN --> BIN["AstraSim_Analytical_Congestion_Aware"]
        RT_TEMPLATE --> BIN
    end

    subgraph "Validation Phase"
        BIN --> STDOUT["outputs/stdout.txt"]
        STDOUT --> CLEAN["clean_log (sed)"]
        CLEAN --> DIFF["diff"]
        REF["refs/stdout.txt"] --> DIFF
        DIFF -->|Match| SUCCESS["Status: Ok"]
        DIFF -->|Mismatch| FAIL["Status: Failed"]
    end
```
**Sources:** [tests/run_all.sh:7-12](), [tests/rt_template/run.sh:5-39]()

For details on adding new tests or customizing the comparison logic, see [Regression Test Framework](#9.1).

## Example Simulations

The `examples/` directory contains a curated set of workloads and configurations designed to demonstrate ASTRA-sim's versatility across different network backends and collective communication strategies.

### Available Example Components
*   **Workloads**: Includes microbenchmarks for common collectives like All-Reduce, All-Gather, and Reduce-Scatter using Chakra Execution Traces (ET) [examples/README.md:4-9]().
*   **System Configurations**: Provides examples for both native ASTRA-sim collective implementations and custom collectives defined via the CollectiveAPI [examples/README.md:13-15]().
*   **Network Backends**: Configurations and run scripts for Analytical (congestion-aware/unaware), NS-3, and HTSim backends [examples/README.md:17-29]().

### Example Execution Structure
Examples are organized by their network backend, with shell scripts provided to automate the execution of specific scenarios.

| Backend | Variation | Description |
| :--- | :--- | :--- |
| **Analytical** | Congestion Unaware | Fast simulation using constant latency models. |
| **Analytical** | Congestion Aware | Models link contention and queuing delays. |
| **NS-3** | Standard | Discrete-event simulation using the NS-3 network stack. |
| **HTSim** | Standard | High-fidelity simulation using the HTSim backend. |

**System Input to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Input Space"
        W_CFG["workload-configuration"]
        S_CFG["system-configuration"]
        N_CFG["network-configuration"]
        M_CFG["remote-memory-configuration"]
    end

    subgraph "Code Execution"
        BIN_EXE["AstraSim_Analytical_Congestion_Aware"]
        STDOUT_LOG["stdout.txt"]
    end

    W_CFG --> BIN_EXE
    S_CFG --> BIN_EXE
    N_CFG --> BIN_EXE
    M_CFG --> BIN_EXE
    BIN_EXE --> STDOUT_LOG
```
**Sources:** [tests/rt_template/run.sh:22-27](), [examples/README.md:22-29]()

For a detailed walkthrough of running these examples and interpreting the `stdout` statistics (such as Wall time and Comm time), see [Example Simulations](#9.2).

**Sources:**
- [tests/rt_template/run.sh:1-41]()
- [tests/run_all.sh:1-12]()
- [examples/README.md:1-29]()
- [tests/rt_template/refs/stdout.txt:5-45]()

---

# Page: Regression Test Framework

# Regression Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/readme.txt](tests/readme.txt)
- [tests/rt_template/inputs/network_cfg.yml](tests/rt_template/inputs/network_cfg.yml)
- [tests/rt_template/inputs/remote_memory_cfg.json](tests/rt_template/inputs/remote_memory_cfg.json)
- [tests/rt_template/inputs/system_cfg.json](tests/rt_template/inputs/system_cfg.json)
- [tests/rt_template/inputs/workload/.gitkeep](tests/rt_template/inputs/workload/.gitkeep)
- [tests/rt_template/inputs/workload/gen.sh](tests/rt_template/inputs/workload/gen.sh)
- [tests/rt_template/inputs/workload/gen_chakra_traces.py](tests/rt_template/inputs/workload/gen_chakra_traces.py)
- [tests/rt_template/outputs/.gitkeep](tests/rt_template/outputs/.gitkeep)
- [tests/rt_template/readme.txt](tests/rt_template/readme.txt)
- [tests/rt_template/refs/stdout.txt](tests/rt_template/refs/stdout.txt)
- [tests/rt_template/run.sh](tests/rt_template/run.sh)
- [tests/run_all.sh](tests/run_all.sh)

</details>



The ASTRA-sim regression test framework provides a standardized infrastructure for validating simulator behavior against known references. It ensures that changes to the core simulation engine, backends, or scheduling logic do not introduce functional regressions. The framework relies on shell-scripted execution of specific simulator binaries, input generation via Python scripts, and automated comparison of standard output against reference logs.

## 1. Framework Structure and Templates

The regression test system is organized into individual test directories, typically prefixed with `rt_`. Each test directory follows a specific structure defined by the `rt_template` directory.

### rt_template Directory Structure
The `rt_template` serves as the blueprint for creating new tests.

| Directory/File | Purpose |
| :--- | :--- |
| `inputs/` | Contains configuration files for system, network, and memory. |
| `inputs/workload/` | Contains Chakra trace generation scripts and metadata. |
| `outputs/` | Temporary storage for files generated during a test run. |
| `refs/` | Contains the "Golden" reference files (e.g., `stdout.txt`) used for comparison. |
| `run.sh` | The main execution script that orchestrates the test. |
| `readme.txt` | Documentation of the binary, inputs, and validation method under test. |

Sources: [tests/rt_template/readme.txt:1-16](), [tests/readme.txt:11-15]()

### Data Flow and Execution Logic
The following diagram illustrates the data flow during a regression test execution, mapping the script logic to the file system entities.

**Test Execution Data Flow**
```mermaid
graph TD
    subgraph "Initialization Phase"
        RUN_SH["run.sh"] -- "calls" --> GEN_SH["inputs/workload/gen.sh"]
        GEN_SH -- "executes" --> GEN_PY["gen_chakra_traces.py"]
        GEN_PY -- "outputs" --> ET_FILES["chakra_trace.*.et"]
    end

    subgraph "Execution Phase"
        RUN_SH -- "invokes" --> BIN["AstraSim_Analytical_Congestion_Aware"]
        ET_FILES -- "input to" --> BIN
        SYS_CFG["system_cfg.json"] -- "input to" --> BIN
        NET_CFG["network_cfg.yml"] -- "input to" --> BIN
        MEM_CFG["remote_memory_cfg.json"] -- "input to" --> BIN
        BIN -- "redirects stdout" --> STDOUT_RAW["outputs/stdout.txt"]
    end

    subgraph "Validation Phase"
        STDOUT_RAW -- "piped to" --> CLEAN_LOG["clean_log() function"]
        CLEAN_LOG -- "generates" --> STDOUT_CLEAN["outputs/stdout_clean.txt"]
        STDOUT_CLEAN -- "diff with" --> REF_OUT["refs/stdout.txt"]
        REF_OUT -- "determines" --> RESULT["Pass/Fail"]
    end
```
Sources: [tests/rt_template/run.sh:1-41](), [tests/rt_template/inputs/workload/gen.sh:1-10](), [tests/rt_template/inputs/workload/gen_chakra_traces.py:13-37]()

## 2. Input Generation and Workload Modeling

Regression tests often generate Chakra execution traces dynamically to ensure they are compatible with the current protobuf schema.

### Chakra Trace Generation
The `gen_chakra_traces.py` script uses the Chakra protobuf API to create synthetic workloads. For example, in the template, it creates an `ALL_REDUCE` operation with a specific message size for a defined number of NPUs.

*   **Node Creation**: A `ChakraNode` is instantiated with type `COMM_COLL_NODE` [tests/rt_template/inputs/workload/gen_chakra_traces.py:25-28]().
*   **Attributes**: Specific attributes like `is_cpu_op`, `comm_type` (e.g., `ALL_REDUCE`), and `comm_size` are appended to the node [tests/rt_template/inputs/workload/gen_chakra_traces.py:31-33]().
*   **Serialization**: The metadata and nodes are encoded into `.et` files using `encode_message` [tests/rt_template/inputs/workload/gen_chakra_traces.py:22-36]().

### Configuration Files
The framework provides a standard set of configurations to the ASTRA-sim binary:
*   **Network**: Defines topology (e.g., `Ring`), NPU count, bandwidth, and latency [tests/rt_template/inputs/network_cfg.yml:1-5]().
*   **System**: Defines scheduling policies (e.g., `LIFO`), collective implementations (e.g., `ring`), and local memory bandwidth [tests/rt_template/inputs/system_cfg.json:1-13]().
*   **Memory**: Defines the remote memory expansion type (e.g., `NO_MEMORY_EXPANSION`) [tests/rt_template/inputs/remote_memory_cfg.json:1-4]().

## 3. Comparison Mechanism

The validation mechanism relies on string comparison of the simulator's standard output.

### Log Cleaning
The `run.sh` script defines a `clean_log` function using `sed` to remove non-deterministic prefixes (such as timestamps or process IDs) from the output before comparison [tests/rt_template/run.sh:30-32]().

### Reference Matching
The cleaned output (`stdout_clean.txt`) is compared against the reference file (`refs/stdout.txt`) using the `diff` utility. The reference file contains expected cycle counts and completion messages for each NPU (Sys) in the simulation [tests/rt_template/refs/stdout.txt:1-45]().

**Code Entity Association: Comparison Logic**
```mermaid
graph LR
    subgraph "Code Entities"
        SIM_EXEC["AstraSim_Analytical_Congestion_Aware"]
        BASH_DIFF["diff command"]
        SED_PROC["sed -E 's/\[[^]]+\] //;...'"]
    end

    subgraph "Filesystem"
        OUT_TXT["outputs/stdout.txt"]
        CLEAN_TXT["outputs/stdout_clean.txt"]
        REF_TXT["refs/stdout.txt"]
    end

    SIM_EXEC -- "writes" --> OUT_TXT
    OUT_TXT -- "processed by" --> SED_PROC
    SED_PROC -- "outputs" --> CLEAN_TXT
    CLEAN_TXT -- "compared by" --> BASH_DIFF
    REF_TXT -- "baseline for" --> BASH_DIFF
```
Sources: [tests/rt_template/run.sh:22-38](), [tests/rt_template/refs/stdout.txt:5-45]()

## 4. Running and Adding Tests

### Running Tests
*   **Individual Test**: Navigate to the specific test directory and execute the local `run.sh` script [tests/readme.txt:5-6]().
*   **All Tests**: Run the `run_all.sh` script located in the `tests/` root directory. This script sequentially invokes the `run.sh` scripts of all registered tests and exits with an error if any test fails [tests/run_all.sh:1-12]().

### Adding a New Test
To add a new regression test to the suite:
1.  Create a new directory (e.g., `rt_my_feature`) [tests/readme.txt:12]().
2.  Copy the contents of `rt_template` into the new directory [tests/readme.txt:13]().
3.  Modify the input configurations and workload generation scripts to target the specific feature [tests/readme.txt:13]().
4.  Run the test once to generate the output, verify it manually, and then copy the cleaned output to `refs/stdout.txt` to serve as the new baseline.
5.  Update `tests/run_all.sh` to include the new test's `run.sh` path [tests/readme.txt:14]().

Sources: [tests/readme.txt:1-15](), [tests/run_all.sh:9-10]()

---

# Page: Example Simulations

# Example Simulations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim/network_frontend/analytical/congestion_aware/main.cc](astra-sim/network_frontend/analytical/congestion_aware/main.cc)
- [astra-sim/network_frontend/analytical/congestion_unaware/main.cc](astra-sim/network_frontend/analytical/congestion_unaware/main.cc)
- [astra-sim/system/astraccl/CollectiveImplLookup.cc](astra-sim/system/astraccl/CollectiveImplLookup.cc)
- [astra-sim/system/astraccl/CollectiveImplLookup.hh](astra-sim/system/astraccl/CollectiveImplLookup.hh)
- [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc](astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc)
- [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.hh](astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.hh)
- [examples/README.md](examples/README.md)
- [examples/network/analytical/Ring_16npus.yml](examples/network/analytical/Ring_16npus.yml)
- [examples/network/htsim/8nodes.topo](examples/network/htsim/8nodes.topo)
- [examples/network/ns3/sample_4nodes_1D.json](examples/network/ns3/sample_4nodes_1D.json)
- [examples/run_scripts/ns3/Ring_allgather_16npus.sh](examples/run_scripts/ns3/Ring_allgather_16npus.sh)
- [examples/run_scripts/ns3/debug_ns3.sh](examples/run_scripts/ns3/debug_ns3.sh)
- [examples/run_scripts/ns3/run_ns3_with_custom_collective.sh](examples/run_scripts/ns3/run_ns3_with_custom_collective.sh)
- [examples/system/custom_collectives/custom_collective.json](examples/system/custom_collectives/custom_collective.json)

</details>



This page provides a technical walkthrough of the example simulations provided in the ASTRA-sim codebase. These examples demonstrate how to integrate different network backends (Analytical, NS-3, HTSim) and how to utilize both native and custom collective communication algorithms.

## Overview of Simulation Structure

All simulations follow a standard execution flow where a network-specific frontend initializes the ASTRA-sim core components. The simulation is driven by the `Sys` class, which coordinates the `Workload` layer (parsing Chakra ET traces) and the `AstraNetworkAPI` (interfacing with the network backend) [astra-sim/network_frontend/analytical/congestion_aware/main.cc:82-86]().

### Common Execution Flow
1. **Configuration Parsing**: Command-line arguments define paths to workload, system, network, and memory configurations [astra-sim/network_frontend/analytical/congestion_aware/main.cc:23-46]().
2. **Resource Instantiation**: Creation of the global `EventQueue`, `Topology`, and `AstraNetworkAPI` [astra-sim/network_frontend/analytical/congestion_aware/main.cc:51-65]().
3. **System Initialization**: A `Sys` object is instantiated for every NPU in the topology [astra-sim/network_frontend/analytical/congestion_aware/main.cc:79-91]().
4. **Simulation Trigger**: The `workload->fire()` method is called for each system to start processing the Chakra ET [astra-sim/network_frontend/analytical/congestion_aware/main.cc:94-96]().
5. **Event Loop**: The simulation runs until the `EventQueue` is empty [astra-sim/network_frontend/analytical/congestion_aware/main.cc:99-101]().

## Analytical Backend Simulations

The analytical backend provides two variants: **Congestion-Unaware** (simple latency/bandwidth calculation) and **Congestion-Aware** (modeling link contention).

### Implementation Comparison

| Feature | Congestion-Unaware | Congestion-Aware |
| :--- | :--- | :--- |
| **Main File** | [astra-sim/network_frontend/analytical/congestion_unaware/main.cc]() | [astra-sim/network_frontend/analytical/congestion_aware/main.cc]() |
| **Network API** | `CongestionUnawareNetworkApi` | `CongestionAwareNetworkApi` |
| **Topology** | `NetworkAnalytical::Topology` | `NetworkAnalyticalCongestionAware::Topology` |
| **Event Queue** | `NetworkAnalytical::EventQueue` | `NetworkAnalyticalCongestionAware::EventQueue` |

### Data Flow Diagram: Analytical Simulation
This diagram maps the simulation initialization logic in `main.cc` to the core ASTRA-sim classes.

```mermaid
graph TD
    subgraph "Initialization Space (main.cc)"
        A["CmdLineParser"] --> B["NetworkParser"]
        B --> C["construct_topology()"]
        C --> D["EventQueue"]
    end

    subgraph "Core Simulation Space"
        D --> E["Sys (NPU 0..N)"]
        E --> F["Workload"]
        E --> G["CongestionAwareNetworkApi"]
        E --> H["AnalyticalRemoteMemory"]
    end

    subgraph "Execution Loop"
        F -- "fire()" --> I["Event Queue Loop"]
        I -- "proceed()" --> J["Handle Event"]
        J -- "Callback" --> E
    end
```
Sources: [astra-sim/network_frontend/analytical/congestion_aware/main.cc:21-111](), [astra-sim/network_frontend/analytical/congestion_unaware/main.cc:21-110]()

## NS-3 Backend Simulations

The NS-3 backend integrates ASTRA-sim with the NS-3 discrete-event simulator for high-fidelity network modeling.

### Run Scripts
The example scripts for NS-3 are located in `examples/run_scripts/ns3/`. A typical execution script like `Ring_allgather_16npus.sh` performs the following:
1. Sets paths for the Chakra workload trace (e.g., `all_gather/16npus_1MB/all_gather`) [examples/run_scripts/ns3/Ring_allgather_16npus.sh:10]().
2. Specifies the system configuration (e.g., `Ring_4chunks.json`) [examples/run_scripts/ns3/Ring_allgather_16npus.sh:11]().
3. Defines the logical topology and physical NS-3 network configuration [examples/run_scripts/ns3/Ring_allgather_16npus.sh:12-13]().
4. Executes the NS-3 binary `ns3.42-AstraSimNetwork-default` with these parameters [examples/run_scripts/ns3/Ring_allgather_16npus.sh:22-28]().

### Debugging NS-3
A dedicated script `debug_ns3.sh` is provided to run the simulation under `gdb` using the debug build of the NS-3 backend [examples/run_scripts/ns3/debug_ns3.sh:21-28]().

Sources: [examples/run_scripts/ns3/Ring_allgather_16npus.sh:1-31](), [examples/run_scripts/ns3/debug_ns3.sh:1-31]()

## Custom Collective Examples

ASTRA-sim allows users to define their own collective communication algorithms using Chakra Execution Traces (ET).

### Collective Implementation Lookup
The `CollectiveImplLookup` class manages the priority of algorithm selection [astra-sim/system/astraccl/CollectiveImplLookup.hh:34]():
1. **Per-node custom**: Specified via YAML mapping for specific Chakra nodes [astra-sim/system/astraccl/CollectiveImplLookup.hh:50]().
2. **Global custom**: A single Chakra ET applied to all instances of a collective type (e.g., All-Reduce) [astra-sim/system/astraccl/CollectiveImplLookup.hh:54]().
3. **Native**: Built-in implementations like `Ring`, `DoubleBinaryTree`, or `HalvingDoubling` [astra-sim/system/astraccl/CollectiveImplLookup.hh:57-61]().

### CustomAlgorithm Implementation
The `CustomAlgorithm` class implements the `Algorithm` interface by traversing a separate Chakra ET that describes the communication steps (SEND, RECV, COMP) [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.hh:36]().

- **Initialization**: Loads a rank-specific ET file (e.g., `custom_allreduce.0.et`) [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:23-24]().
- **Dependency Resolution**: Uses an `ETFeeder` to track dependencies between communication steps within the collective [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:98-108]().
- **Execution**: When a node is ready, it calls `front_end_sim_send` or `front_end_sim_recv` on the `Sys` object [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:63-82]().

### Example Logic: Custom Collective Traversal
This diagram illustrates how `CustomAlgorithm` interacts with the `ETFeeder` and the system layer.

```mermaid
graph TD
    subgraph "CustomAlgorithm (Algorithm.hh)"
        CA_RUN["run()"] --> CA_IF["issue_dep_free_nodes()"]
        CA_IF --> CA_LOOKUP["et_feeder->lookupNode()"]
        CA_LOOKUP --> CA_ISSUE["issue(node)"]
    end

    subgraph "System Layer Interface"
        CA_ISSUE -- "COMM_SEND" --> FE_SND["Sys::front_end_sim_send()"]
        CA_ISSUE -- "COMM_RECV" --> FE_RCV["Sys::front_end_sim_recv()"]
        CA_ISSUE -- "COMP" --> REG_EV["Sys::register_event()"]
    end

    subgraph "Event Completion"
        FE_SND -- "Callback" --> CA_CALL["call()"]
        FE_RCV -- "Callback" --> CA_CALL
        REG_EV -- "Callback" --> CA_CALL
        CA_CALL --> FINISH["dep_resolver.finish_node()"]
        FINISH --> CA_IF
    end
```
Sources: [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:49-140](), [astra-sim/system/astraccl/CollectiveImplLookup.cc:20-51]()

## Provided Microbenchmarks

The `examples/workload/microbenchmarks` directory contains simple Chakra ET files for validating collective performance [examples/README.md:5-10]().

| Workload | NPUs Supported | Size |
| :--- | :--- | :--- |
| **All-Reduce** | 4, 8, 16 | 1MB |
| **All-Gather** | 4, 8, 16 | 1MB |
| **Reduce-Scatter** | 4, 8, 16 | 1MB |
| **All-to-All** | 4, 8, 16 | 1MB |

### System Configuration for Custom Collectives
To run a custom collective, the system JSON must point to the Chakra ET prefix:
```json
{
  "scheduling-policy": "FIFO",
  "all-reduce-implementation-custom": ["examples/system/custom_collectives/custom_ring_allreduce_8npus_1MB/custom_allreduce"],
  "local-mem-bw": 50
}
```
Sources: [examples/system/custom_collectives/custom_collective.json:1-6](), [examples/README.md:1-29]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [astra-sim/common/Common.hh](astra-sim/common/Common.hh)
- [astra-sim/system/Common.hh](astra-sim/system/Common.hh)
- [astra-sim/system/Sys.cc](astra-sim/system/Sys.cc)
- [astra-sim/system/Sys.hh](astra-sim/system/Sys.hh)
- [astra-sim/system/astraccl/CollectiveImpl.hh](astra-sim/system/astraccl/CollectiveImpl.hh)
- [astra-sim/system/astraccl/CollectiveImplLookup.cc](astra-sim/system/astraccl/CollectiveImplLookup.cc)
- [astra-sim/system/astraccl/CollectiveImplLookup.hh](astra-sim/system/astraccl/CollectiveImplLookup.hh)
- [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc](astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc)
- [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.hh](astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.hh)
- [astra-sim/system/astraccl/native_collectives/logical_topology/GeneralComplexTopology.cc](astra-sim/system/astraccl/native_collectives/logical_topology/GeneralComplexTopology.cc)
- [astra-sim/system/astraccl/native_collectives/logical_topology/LogicalTopology.hh](astra-sim/system/astraccl/native_collectives/logical_topology/LogicalTopology.hh)
- [astra-sim/workload/Workload.cc](astra-sim/workload/Workload.cc)
- [astra-sim/workload/Workload.hh](astra-sim/workload/Workload.hh)
- [build/astra_ns3/build.sh](build/astra_ns3/build.sh)
- [examples/system/custom_collectives/custom_collective.json](examples/system/custom_collectives/custom_collective.json)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within ASTRA-sim. It provides a bridge between high-level architectural concepts and their specific implementations in the C++ source code.

## Core Simulation Entities

### Sys (System Layer)
The central simulation engine and coordinator. Every NPU in the simulation is represented by an instance of the `Sys` class. It manages the event queue, coordinates between the workload and network backends, and handles the lifecycle of collective communications.
*   **Implementation**: `class Sys` in [astra-sim/system/Sys.hh:34-34]()
*   **Key Function**: `handleEvent` is the entry point for the discrete event simulation loop [astra-sim/system/Sys.cc:108-108]().

### Workload
The layer responsible for driving the simulation by consuming execution traces. It manages hardware resource contention (e.g., compute units) and issues operations to the `Sys` layer.
*   **Implementation**: `class Workload` in [astra-sim/workload/Workload.hh:25-25]()
*   **Data Flow**: It uses an `ETFeeder` to parse Chakra traces and calls `issue()` to initiate operations [astra-sim/workload/Workload.cc:152-152]().

### Chakra (Execution Trace)
An open-source graph-based representation for AI workloads. ASTRA-sim consumes Chakra nodes (COMP, COMM, MEM) to simulate the execution of models.
*   **Source**: Integrated via submodules in `extern/graph_frontend/chakra` [.gitmodules:1-3]().
*   **Feeder**: `ETFeeder` is the class used to navigate the dependency graph [astra-sim/workload/Workload.cc:46-46]().

---

## Communication Jargon

### Collective Communication (Coll)
Operations where multiple NPUs participate in a coordinated data exchange. Supported types include `All_Reduce`, `All_Gather`, `Reduce_Scatter`, and `All_to_All`.
*   **Definitions**: `enum class ComType` in [astra-sim/common/Common.hh:43-50]().

### Logical Topology
An abstraction that defines how NPUs are organized for a collective operation (e.g., a Ring or a Hierarchy), regardless of the physical network wiring.
*   **Base Class**: `LogicalTopology` in [astra-sim/system/Sys.hh:30-30]().
*   **Examples**: `RingTopology` [astra-sim/system/Sys.hh:20-20](), `GeneralComplexTopology` [astra-sim/system/Sys.cc:33-33]().

### Custom Collective
A feature allowing users to define a collective algorithm using a Chakra trace file instead of using hardcoded native implementations like `Ring`.
*   **Implementation**: `CustomAlgorithm` in [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.hh:36-36]().
*   **Configuration**: Specified in the system JSON under keys like `all-reduce-implementation-custom` [astra-sim/system/astraccl/CollectiveImplLookup.cc:157-157]().

---

## Scheduling and Resource Management

### SchedulerUnit
A component within `Sys` that manages the execution of "streams" (units of communication). It tracks active chunks and enforces limits on the number of concurrent streams.
*   **Implementation**: `class SchedulerUnit` in [astra-sim/system/Sys.hh:38-61]().
*   **Logic**: It calculates average latency per dimension and notifies the system when streams are added or removed [astra-sim/system/Sys.cc:45-137]().

### OfflineGreedy
An inter-dimension scheduling policy that pre-calculates the optimal order of communication across different network dimensions to minimize total execution time.
*   **Reference**: `class OfflineGreedy` in [astra-sim/system/Sys.hh:32-32]().
*   **Policy Enum**: `InterDimensionScheduling::OfflineGreedy` in [astra-sim/common/Common.hh:69-69]().

### Tick
The fundamental unit of time in the simulator, typically representing 1 nanosecond.
*   **Type**: `typedef unsigned long long Tick` in [astra-sim/common/Common.hh:14-14]().

---

## Architectural Mapping

The following diagram maps high-level simulation concepts to their corresponding classes and file locations.

### Concept to Code Mapping
Title: ASTRA-sim Component Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        W[Workload Driver]
        S[Simulation Engine]
        C[Collective Logic]
        B[Backend Interface]
    end

    subgraph "Code Entity Space"
        W_Code["Workload (Workload.hh)"]
        S_Code["Sys (Sys.hh)"]
        C_Code["CollectiveImpl (CollectiveImpl.hh)"]
        N_API["AstraNetworkAPI (AstraNetworkAPI.hh)"]
        M_API["AstraRemoteMemoryAPI (AstraRemoteMemoryAPI.hh)"]
    end

    W --> W_Code
    S --> S_Code
    C --> C_Code
    B --> N_API
    B --> M_API

    W_Code -- "issues nodes" --> S_Code
    S_Code -- "executes phases" --> C_Code
    S_Code -- "calls" --> N_API
```
Sources: [astra-sim/workload/Workload.hh:25-25](), [astra-sim/system/Sys.hh:34-34](), [astra-sim/system/astraccl/CollectiveImpl.hh:1-1](), [astra-sim/common/AstraNetworkAPI.hh:1-1]().

### Data Flow: Workload to Network
Title: Operation Issue Flow
```mermaid
sequenceDiagram
    participant W as "Workload::issue()"
    participant S as "Sys::generate_collective()"
    participant C as "CustomAlgorithm::run()"
    participant NI as "AstraNetworkAPI::sim_send()"

    W->>S: Calls generate_all_reduce()
    S->>C: Creates CustomAlgorithm instance
    C->>C: Parses Chakra Node (COMM_SEND)
    C->>S: front_end_sim_send()
    S->>NI: sim_send() to Backend
```
Sources: [astra-sim/workload/Workload.cc:152-188](), [astra-sim/system/Sys.cc:126-130](), [astra-sim/system/astraccl/custom_collectives/CustomAlgorithm.cc:49-70](), [astra-sim/system/Sys.cc:179-179]().

---

## Technical Abbreviations Table

| Abbreviation | Full Term | Context / Code Pointer |
| :--- | :--- | :--- |
| **NPU** | Neural Processing Unit | The basic simulated hardware node (`sys->id`). |
| **ET** | Execution Trace | Usually refers to Chakra `.et` files [astra-sim/workload/Workload.cc:29-29](). |
| **VNet** | Virtual Network | Used in `sim_request` to isolate traffic [astra-sim/common/Common.hh:34-34](). |
| **CCL** | Collective Comm. Library | Refers to the internal `astraccl` namespace and logic. |
| **PG** | Process Group | Metadata for grouping NPUs, often from PyTorch [astra-sim/workload/Workload.cc:101-104](). |
| **vnet** | Virtual Network ID | Used by `SchedulerUnit` to track dimension-specific queues [astra-sim/system/Sys.cc:74-74](). |

Sources: [astra-sim/common/Common.hh:1-120](), [astra-sim/workload/Workload.cc:1-150](), [astra-sim/system/Sys.cc:1-100]().