<!-- source: DeepWiki mcp.deepwiki.com · repo aliyun/SimAI · page 5 Core Simulation Engine · fetched 2026-11-19 -->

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

