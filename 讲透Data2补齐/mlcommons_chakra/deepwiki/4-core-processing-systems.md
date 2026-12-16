<!-- source: DeepWiki mcp.deepwiki.com · repo mlcommons/chakra · page 4 Core Processing Systems · fetched 2026-11-22 -->

# Core Processing Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/converter/pytorch_converter.py](src/converter/pytorch_converter.py)
- [src/converter/pytorch_node.py](src/converter/pytorch_node.py)
- [src/feeder/et_feeder_node.cpp](src/feeder/et_feeder_node.cpp)
- [src/feeder/et_feeder_node.h](src/feeder/et_feeder_node.h)
- [src/trace_link/trace_linker.py](src/trace_link/trace_linker.py)
- [tests/converter/test_pytorch_converter.py](tests/converter/test_pytorch_converter.py)
- [tests/trace_link/test_trace_linker.py](tests/trace_link/test_trace_linker.py)

</details>



## Purpose and Scope

This document provides an overview of the three core processing systems that form the backbone of Chakra's execution trace pipeline. These systems transform raw execution traces from PyTorch and device profilers into simulator-ready formats and feed them to performance simulators.

For detailed information about trace collection and input formats, see [Getting Started](#2). For command-line tool usage, see [Command Line Tools](#5). For simulation and external integrations, see [External Dependencies](#7.2).

## System Overview

The three core processing systems are:

1. **Trace Linking System** - Merges Chakra host execution traces with device traces to create unified execution traces
2. **Format Conversion System** - Transforms linked JSON traces into Chakra protobuf format with proper data dependencies
3. **C++ Execution Trace Feeder** - Provides high-performance node streaming to simulators like ASTRA-sim

```mermaid
graph TB
    subgraph INPUT["Input Layer"]
        HOST["Chakra Host Traces<br/>(CPU operations)"]
        DEVICE["Kineto Device Traces<br/>(GPU kernels)"]
    end
    
    subgraph LINKING["1. Trace Linking System<br/>trace_linker.py"]
        TL["TraceLinker"]
        CHL["ChakraHostTraceLoader"]
        CDL["ChakraDeviceTraceLoader"]
        KO["KinetoOperator"]
        
        TL --> CHL
        TL --> CDL
        CDL --> KO
    end
    
    subgraph CONVERSION["2. Format Conversion System<br/>pytorch_converter.py"]
        PTC["PyTorchConverter"]
        PTN["PyTorchNode"]
        
        PTC --> PTN
    end
    
    subgraph FEEDER["3. C++ Execution Trace Feeder<br/>et_feeder.cpp"]
        ETF["ETFeeder"]
        ETFN["ETFeederNode"]
        
        ETF --> ETFN
    end
    
    HOST --> LINKING
    DEVICE --> LINKING
    
    LINKING -->|"Linked JSON<br/>(ET+)"| CONVERSION
    CONVERSION -->|"Protobuf<br/>(.et files)"| FEEDER
    FEEDER -->|"Dependency-Free<br/>Nodes"| SIM["ASTRA-sim<br/>Simulators"]
    
    style LINKING fill:#f9f9f9
    style CONVERSION fill:#f9f9f9
    style FEEDER fill:#f9f9f9
```

**System Data Flow**

Sources: [Architecture Overview Diagrams](#3), [src/trace_link/trace_linker.py:1-1000](), [src/converter/pytorch_converter.py:1-700]()

## System 1: Trace Linking System

**Primary Class**: `TraceLinker` in [src/trace_link/trace_linker.py:23-1001]()

**Importance**: 56.41% (highest in codebase)

**Responsibility**: Merges Chakra host execution traces with Kineto device traces to produce unified execution traces (ET+). Links CPU operators with their corresponding GPU kernels and establishes inter-thread dependencies.

### Key Components

| Component | File | Purpose |
|-----------|------|---------|
| `TraceLinker` | [trace_linker.py:23-1001]() | Main orchestrator for trace linking |
| `ChakraHostTraceLoader` | [trace_linker.py:17]() | Loads Chakra host execution traces |
| `ChakraDeviceTraceLoader` | [trace_linker.py:18]() | Loads and categorizes Kineto device traces |
| `KinetoOperator` | [kineto_operator.py]() | Represents device trace events |
| `UniqueIdAssigner` | [trace_linker.py:20]() | Manages unique node identifiers |

### Primary Operations

The `TraceLinker.link()` method [src/trace_link/trace_linker.py:39-94]() performs:

1. **Load Traces**: Loads host and device traces via loaders
2. **Inter-Thread Ordering**: Enforces dependencies between thread groups via `enforce_inter_thread_order()` [159-195]()
3. **Synchronization Dependencies**: Loads and enforces GPU-CPU sync points using HTA via `load_sync_dependencies()` [96-157]()
4. **Trace Correlation**: Maps host operators to device operators via `link_traces()` [383-459]()
5. **Output Generation**: Produces JSON ET+ format via `construct_et_plus_data()`

Sources: [src/trace_link/trace_linker.py:23-1001](), [tests/trace_link/test_trace_linker.py:1-712]()

## System 2: Format Conversion System

**Primary Class**: `PyTorchConverter` in [src/converter/pytorch_converter.py:24-900]()

**Importance**: 51.70% (second highest in codebase)

**Responsibility**: Transforms Chakra host + device execution traces from JSON ET+ format to Chakra protobuf format. Converts control dependencies (caller-callee relationships) to data dependencies (execution order) required by simulators.

### Key Components

| Component | File | Purpose |
|-----------|------|---------|
| `PyTorchConverter` | [pytorch_converter.py:24-900]() | Main converter orchestrator |
| `PyTorchNode` | [pytorch_node.py:25-282]() | Represents nodes in JSON traces |
| `PyTorchNodeType` | [pytorch_node.py:8-22]() | Enum for node type classification |
| `ChakraNode` | [et_def.proto]() | Protobuf message for output nodes |

### Primary Operations

The `PyTorchConverter.convert()` method [src/converter/pytorch_converter.py:34-62]() performs:

1. **JSON Parsing**: Loads and parses JSON traces via `load_json_execution_traces()` [64-76]()
2. **Node Instantiation**: Creates `PyTorchNode` objects via `parse_json_trace()` [78-109]()
3. **Protobuf Conversion**: Converts nodes to protobuf via `convert_json_to_protobuf_nodes()` [215-268]()
4. **Dependency Transformation**: Converts control deps to data deps via `convert_ctrl_dep_to_data_dep()` [405-491]()
5. **Cycle Detection**: Validates DAG structure via `identify_cyclic_dependencies()` [538-600]()
6. **Output Writing**: Writes protobuf traces via `write_protobuf_execution_trace()` [602-623]()

### Dependency Conversion Algorithm

```mermaid
graph TB
    START["Start at Root Node"]
    STACK["Push to DFS Stack"]
    POP["Pop Current Node"]
    CHECK_VISITED{"Already<br/>Visited?"}
    GET_TYPE["Get Node Op Type"]
    
    IS_GPU{"Is GPU Op?"}
    ADD_GPU_DEP["Add data_dep to<br/>last_visited_any"]
    UPDATE_GPU["last_visited_any =<br/>last_visited_non_gpu"]
    
    IS_CPU["CPU/Label/Metadata Op"]
    CHECK_INTER{"Has inter_thread_dep?"}
    ADD_INTER["Add inter_thread_dep<br/>to data_deps"]
    ADD_CPU_DEP["Add data_dep to<br/>last_visited_non_gpu"]
    UPDATE_CPU["Update last_visited_non_gpu<br/>and last_visited_any"]
    
    CHECK_SYNC{"Has sync_dep?"}
    ADD_SYNC["Add sync_dep<br/>to data_deps"]
    
    PUSH_CHILDREN["Push Children<br/>to Stack"]
    MORE{"Stack<br/>Empty?"}
    END["End"]
    
    START --> STACK
    STACK --> POP
    POP --> CHECK_VISITED
    CHECK_VISITED -->|Yes| POP
    CHECK_VISITED -->|No| GET_TYPE
    
    GET_TYPE --> IS_GPU
    IS_GPU -->|Yes| ADD_GPU_DEP
    ADD_GPU_DEP --> UPDATE_GPU
    UPDATE_GPU --> CHECK_SYNC
    
    IS_GPU -->|No| IS_CPU
    IS_CPU --> CHECK_INTER
    CHECK_INTER -->|Yes| ADD_INTER
    CHECK_INTER -->|No| ADD_CPU_DEP
    ADD_INTER --> ADD_CPU_DEP
    ADD_CPU_DEP --> UPDATE_CPU
    UPDATE_CPU --> CHECK_SYNC
    
    CHECK_SYNC -->|Yes| ADD_SYNC
    CHECK_SYNC -->|No| PUSH_CHILDREN
    ADD_SYNC --> PUSH_CHILDREN
    
    PUSH_CHILDREN --> MORE
    MORE -->|No| POP
    MORE -->|Yes| END
```

**DFS Traversal for Dependency Conversion**

Sources: [src/converter/pytorch_converter.py:405-491](), [tests/converter/test_pytorch_converter.py:146-155]()

## System 3: C++ Execution Trace Feeder

**Primary Classes**: `ETFeeder` and `ETFeederNode` in [src/feeder/et_feeder.cpp]() and [src/feeder/et_feeder_node.cpp:1-202]()

**Importance**: 31.65%

**Responsibility**: Provides high-performance C++ interface for feeding protobuf execution traces to simulators. Manages dependency resolution and streams dependency-free nodes to simulators on demand.

### Key Components

| Component | File | Purpose |
|-----------|------|---------|
| `ETFeeder` | [et_feeder.cpp]() | Main feeder controller with windowing |
| `ETFeederNode` | [et_feeder_node.cpp:6-201]() | Wraps protobuf nodes with runtime state |
| `WrapperNode` | [wrapper_node.cpp]() | Unified interface for protobuf/JSON |
| `JSONNode` | [json_node.cpp]() | JSON format support |

### ETFeederNode Structure

The `ETFeederNode` class [src/feeder/et_feeder_node.cpp:6-54]() wraps `ChakraProtoMsg::Node` and provides:

**Core Attributes**:
- `id_`, `name_`, `runtime_`: Basic node identification and timing
- `is_cpu_op_`, `type_`: Node classification
- `children_vec_`, `children_set_`: Child node management
- `dep_unresolved_parent_ids_`: Dependency tracking

**Communication Attributes** (for collective and point-to-point operations):
- `comm_type_`, `comm_size_`, `comm_priority_`: Communication characteristics
- `comm_src_`, `comm_dst_`, `comm_tag_`: Point-to-point parameters
- `pg_name_`: Process group identifier

**Tensor Attributes**:
- `inputs_values_`, `inputs_shapes_`, `inputs_types_`: Input tensor metadata
- `outputs_values_`, `outputs_shapes_`, `outputs_types_`: Output tensor metadata

Sources: [src/feeder/et_feeder_node.h:12-84](), [src/feeder/et_feeder_node.cpp:6-201]()

## Data Flow Through Core Systems

```mermaid
sequenceDiagram
    participant User
    participant TraceLinker
    participant HTA
    participant PyTorchConverter
    participant ETFile as Protobuf<br/>.et File
    participant ETFeeder
    participant Simulator as ASTRA-sim
    
    User->>TraceLinker: link(host_trace, device_trace)
    TraceLinker->>TraceLinker: load host/device traces
    TraceLinker->>TraceLinker: enforce_inter_thread_order()
    TraceLinker->>HTA: load_sync_dependencies()
    HTA-->>TraceLinker: sync_deps dict
    TraceLinker->>TraceLinker: enforce_sync_dep()
    TraceLinker->>TraceLinker: link_traces()<br/>map_host_to_device_ops()
    TraceLinker->>TraceLinker: construct_et_plus_data()
    TraceLinker-->>User: linked_trace.json (ET+)
    
    User->>PyTorchConverter: convert(linked_trace.json)
    PyTorchConverter->>PyTorchConverter: parse_json_trace()
    PyTorchConverter->>PyTorchConverter: convert_json_to_protobuf_nodes()
    PyTorchConverter->>PyTorchConverter: convert_ctrl_dep_to_data_dep()
    PyTorchConverter->>PyTorchConverter: identify_cyclic_dependencies()
    PyTorchConverter->>ETFile: write_protobuf_execution_trace()
    PyTorchConverter-->>User: trace.et
    
    User->>Simulator: run_simulation(trace.et)
    Simulator->>ETFeeder: getNextIssuableNode()
    ETFeeder->>ETFile: read windowed nodes
    ETFeeder->>ETFeeder: resolve dependencies
    ETFeeder-->>Simulator: ETFeederNode*
    Simulator->>Simulator: execute node
    Simulator->>ETFeeder: freeChildrenNodes(node_id)
    ETFeeder->>ETFeeder: update dependency graph
```

**End-to-End Processing Sequence**

Sources: [src/trace_link/trace_linker.py:39-94](), [src/converter/pytorch_converter.py:34-62]()

## Processing Pipeline Details

The three systems form a sequential pipeline where each system's output becomes the next system's input:

### Stage 1: Trace Linking

**Input**: 
- Chakra Host Trace (JSON with CPU operators)
- Kineto Device Trace (JSON with GPU kernels)

**Processing**:
1. Load traces via `ChakraHostTraceLoader` and `ChakraDeviceTraceLoader`
2. Enforce inter-thread dependencies via `enforce_inter_thread_order()` [trace_linker.py:159-195]()
3. Load synchronization dependencies from HTA via `load_sync_dependencies()` [96-157]()
4. Link CPU launchers to GPU kernels via `find_parent_cpu_op()` [642-699]()
5. Group GPU operations by CPU launchers via `group_gpu_ops_by_cpu_launchers()` [592-640]()

**Output**: Linked JSON (ET+) with `inter_thread_dep` and `sync_dep` fields populated

### Stage 2: Format Conversion

**Input**: Linked JSON (ET+)

**Processing**:
1. Parse JSON into `PyTorchNode` objects [pytorch_converter.py:78-109]()
2. Establish parent-child relationships [111-160]()
3. Convert to `ChakraNode` protobuf messages [215-268]()
4. Transform control dependencies to data dependencies via DFS [405-491]()
5. Remove dangling nodes [493-522]()
6. Validate DAG structure [538-600]()

**Output**: Chakra protobuf (.et file) with data dependencies

### Stage 3: Execution Trace Feeding

**Input**: Chakra protobuf (.et file)

**Processing**:
1. Read protobuf nodes in windows (memory-efficient streaming)
2. Wrap nodes in `ETFeederNode` objects [et_feeder_node.cpp:6-54]()
3. Build dependency graph with children relationships [60-68]()
4. Track unresolved parent dependencies [74-85]()
5. Issue dependency-free nodes to simulator on demand

**Output**: Stream of `ETFeederNode*` to simulator

Sources: [src/trace_link/trace_linker.py:383-459](), [src/converter/pytorch_converter.py:405-491](), [src/feeder/et_feeder_node.cpp:6-85]()

## System Integration Points

```mermaid
graph LR
    subgraph SYSTEM1["System 1:<br/>TraceLinker"]
        L_IN["load()"]
        L_LINK["link_traces()"]
        L_OUT["dump_chakra_execution_trace_plus()"]
    end
    
    subgraph SYSTEM2["System 2:<br/>PyTorchConverter"]
        C_IN["load_json_execution_traces()"]
        C_CONV["convert()"]
        C_OUT["write_protobuf_execution_trace()"]
    end
    
    subgraph SYSTEM3["System 3:<br/>ETFeeder"]
        F_IN["ETFeeder constructor"]
        F_GET["getNextIssuableNode()"]
        F_FREE["freeChildrenNodes()"]
    end
    
    HOST_IN["Chakra Host<br/>Trace"] --> L_IN
    DEVICE_IN["Kineto Device<br/>Trace"] --> L_IN
    L_IN --> L_LINK
    L_LINK --> L_OUT
    L_OUT -->|"JSON ET+"| C_IN
    
    C_IN --> C_CONV
    C_CONV --> C_OUT
    C_OUT -->|".et file"| F_IN
    
    F_IN --> F_GET
    F_GET -->|"ETFeederNode*"| SIM["Simulator<br/>Issue Node"]
    SIM -->|"node_id"| F_FREE
    F_FREE --> F_GET
```

**System Boundaries and Integration Methods**

| Integration Point | Input Format | Output Format | Interface |
|-------------------|--------------|---------------|-----------|
| System 1 → 2 | JSON ET+ | JSON ET+ | File I/O via `dump_chakra_execution_trace_plus()` |
| System 2 → 3 | JSON ET+ | Protobuf .et | File I/O via `write_protobuf_execution_trace()` |
| System 3 → Simulator | Protobuf .et | `ETFeederNode*` | C++ method calls via `getNextIssuableNode()` |

Sources: [src/trace_link/trace_linker.py:39-94](), [src/converter/pytorch_converter.py:34-62]()

## Key Responsibilities Summary

| System | Primary Responsibility | Key Challenge | Solution Approach |
|--------|------------------------|---------------|-------------------|
| **Trace Linking** | Correlate CPU and GPU operations across threads | Temporal matching of asynchronous operations | Binary search on sorted timestamps + correlation IDs |
| **Format Conversion** | Transform caller-callee to execution order dependencies | Control flow ≠ data flow in async execution | DFS traversal with GPU-specific sequencing rules |
| **Execution Trace Feeder** | Stream nodes to simulator efficiently | Memory-bounded reading of large traces | Windowed reading with dependency-aware node issuance |

Sources: [src/trace_link/trace_linker.py:23-1001](), [src/converter/pytorch_converter.py:24-900](), [src/feeder/et_feeder_node.cpp:1-202]()

## System Design Principles

The three core systems follow these design principles:

1. **Separation of Concerns**: Each system has a single, well-defined responsibility in the pipeline
2. **Language-Appropriate Implementation**: Python for complex trace analysis, C++ for performance-critical simulation feeding
3. **Clean Interfaces**: File-based boundaries (JSON, protobuf) enable independent system development and testing
4. **Dependency Resolution**: Progressive refinement from raw traces → linked traces → dependency graphs → issuable nodes
5. **External Integration**: Leverage HTA for critical path analysis, PARAM for replay validation

The modular design allows:
- Independent testing of each system (see [tests/trace_link/](), [tests/converter/]())
- Flexible deployment (systems can run on different machines)
- Easy extension (new trace formats can be added to System 1, new simulators can consume System 3 output)

Sources: [Architecture Overview Diagrams](#3), [src/trace_link/trace_linker.py:1-50](), [src/converter/pytorch_converter.py:1-35](), [src/feeder/et_feeder_node.h:1-84]()

---

