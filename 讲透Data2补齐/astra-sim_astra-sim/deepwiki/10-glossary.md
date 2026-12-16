<!-- source: DeepWiki mcp.deepwiki.com · repo astra-sim/astra-sim · page 10 Glossary · fetched 2026-11-22 -->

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