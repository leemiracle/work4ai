<!-- source: DeepWiki mcp.deepwiki.com · repo astra-sim/astra-sim · page 6 Workload Representation · fetched 2026-11-22 -->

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

