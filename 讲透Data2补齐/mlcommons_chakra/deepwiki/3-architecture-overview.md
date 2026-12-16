<!-- source: DeepWiki mcp.deepwiki.com · repo mlcommons/chakra · page 3 Architecture Overview · fetched 2026-11-22 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [src/trace_link/trace_linker.py](src/trace_link/trace_linker.py)
- [tests/trace_link/test_trace_linker.py](tests/trace_link/test_trace_linker.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of the Chakra system, explaining how components interact and how data flows from trace collection through conversion to simulation. It covers the major subsystems, their responsibilities, and the architectural boundaries that enable extensibility.

For detailed information about specific subsystems, see:
- Trace Linking System: [Section 4.1](#4.1)
- Format Conversion System: [Section 4.2](#4.2)
- C++ Execution Trace Feeder: [Section 4.3](#4.3)

For information about using the command-line tools, see [Section 5](#5).

## System Overview

Chakra follows a three-tier architecture that separates concerns and enables modular extension:

```mermaid
graph TB
    subgraph Tier1["Tier 1: Input & Conversion"]
        PT["PyTorch JSON Traces"]
        TXT["Text Descriptions"]
        PTC["PyTorchConverter<br/>src/converter/pytorch_converter.py"]
        TXTC["TextConverter<br/>src/converter/text_converter.py"]
        GEN["Generator<br/>src/generator/generator.py"]
        
        PT --> PTC
        TXT --> TXTC
    end
    
    subgraph Tier2["Tier 2: Trace Linking & Enrichment"]
        HOST["Chakra Host Traces"]
        DEV["Kineto Device Traces"]
        TL["TraceLinker<br/>src/trace_link/trace_linker.py"]
        CHL["ChakraHostTraceLoader<br/>src/trace_link/chakra_host_trace_loader.py"]
        CDL["ChakraDeviceTraceLoader<br/>src/trace_link/chakra_device_trace_loader.py"]
        
        HOST --> TL
        DEV --> TL
        TL --> CHL
        TL --> CDL
    end
    
    subgraph Tier3["Tier 3: Unified Format"]
        PROTO["Chakra Protobuf<br/>schema/protobuf/et_def.proto<br/>.et files"]
    end
    
    subgraph Consumers["Consumers"]
        ETF["ETFeeder<br/>src/feeder/et_feeder.cpp"]
        VIS["Visualizers<br/>src/visualizer/<br/>src/jsonizer/<br/>src/timeline_visualizer/"]
        SIM["ASTRA-sim<br/>External Simulator"]
    end
    
    PTC --> PROTO
    TXTC --> PROTO
    GEN --> PROTO
    TL --> PROTO
    
    PROTO --> ETF
    PROTO --> VIS
    ETF --> SIM
```

**Tier 1: Input & Conversion** handles ingestion from multiple trace formats. The `PyTorchConverter` class ([src/converter/pytorch_converter.py]()) and `TextConverter` class ([src/converter/text_converter.py]()) convert format-specific traces into Chakra protobuf format. The `Generator` class ([src/generator/generator.py]()) creates synthetic traces for testing.

**Tier 2: Trace Linking & Enrichment** merges host and device execution traces. The `TraceLinker` class ([src/trace_link/trace_linker.py:23-32]()) coordinates the linking process using specialized loaders for host and device traces.

**Tier 3: Unified Format** serves as the central interchange format. All converters write to the protobuf schema defined in [schema/protobuf/et_def.proto](), producing `.et` files that can be consumed by various downstream tools.

**Sources:** [src/trace_link/trace_linker.py:23-38](), [pyproject.toml:30-38](), [README.md:1-5]()

## Major Subsystems

The repository is organized into five major subsystems, each with distinct responsibilities:

| Subsystem | Primary Components | Importance | Responsibility |
|-----------|-------------------|------------|----------------|
| Trace Collection & Conversion | `PyTorchConverter`, `TextConverter`, `Generator` | ~52% | Ingest traces from various sources and convert to protobuf |
| Trace Linking & Integration | `TraceLinker`, `KinetoOperator`, `UniqueIdAssigner` | ~56% | Merge host and device traces, resolve dependencies |
| C++ Execution Trace Feeder | `ETFeeder`, `ETFeederNode`, `WrapperNode` | ~32% | Feed traces to C++ simulators with dependency management |
| Visualization & Output | `Visualizer`, `JSONizer`, `TimelineVisualizer` | Variable | Convert traces to human-readable formats |
| Build & CI/CD | `setup.py`, GitHub Actions workflows | ~29% | Package distribution, testing, quality gates |

```mermaid
graph LR
    subgraph Collection["Trace Collection & Conversion"]
        PC["PyTorchConverter<br/>pytorch_converter.py"]
        TC["TextConverter<br/>text_converter.py"]
        G["Generator<br/>generator.py"]
    end
    
    subgraph Linking["Trace Linking & Integration"]
        TL["TraceLinker<br/>trace_linker.py<br/>link()"]
        KO["KinetoOperator<br/>kineto_operator.py"]
        UID["UniqueIdAssigner<br/>unique_id_assigner.py"]
    end
    
    subgraph Feeder["C++ Execution Trace Feeder"]
        ETF["ETFeeder<br/>et_feeder.cpp<br/>getNextIssuableNode()"]
        ETFN["ETFeederNode<br/>et_feeder_node.cpp"]
    end
    
    subgraph Vis["Visualization & Output"]
        V["Visualizer<br/>visualizer.py"]
        J["JSONizer<br/>jsonizer.py"]
        TV["TimelineVisualizer<br/>timeline_visualizer.py"]
    end
    
    Collection -->|"Protobuf .et"| Linking
    Linking -->|"Enriched .et"| Feeder
    Linking -->|".et files"| Vis
    
    TL -->|"Uses"| KO
    TL -->|"Uses"| UID
    ETF -->|"Uses"| ETFN
```

The `TraceLinker` class is the most important component (56.41% importance), responsible for merging Chakra host traces with Kineto device traces. It invokes the `link()` method ([src/trace_link/trace_linker.py:39-94]()) to orchestrate the entire linking process, including inter-thread ordering ([src/trace_link/trace_linker.py:159-195]()) and synchronization dependency enforcement ([src/trace_link/trace_linker.py:266-306]()).

**Sources:** [src/trace_link/trace_linker.py:23-38](), [pyproject.toml:30-49](), [tests/trace_link/test_trace_linker.py:15-22]()

## Data Flow Pipeline

The following diagram illustrates how data flows through the system from collection to consumption:

```mermaid
graph TB
    subgraph Input["Input Phase"]
        PT_JSON["PyTorch JSON<br/>Execution Trace"]
        HOST_TRACE["Chakra Host Trace<br/>.json"]
        DEV_TRACE["Kineto Device Trace<br/>.json"]
    end
    
    subgraph Conversion["Conversion Phase"]
        CONV["PyTorchConverter.convert()<br/>pytorch_converter.py:convert()"]
        CTRL_TO_DATA["convert_ctrl_dep_to_data_dep()<br/>pytorch_converter.py"]
    end
    
    subgraph Linking["Linking Phase"]
        LINK["TraceLinker.link()<br/>trace_linker.py:39-94"]
        LOAD_HOST["ChakraHostTraceLoader.load()<br/>chakra_host_trace_loader.py"]
        LOAD_DEV["ChakraDeviceTraceLoader.load()<br/>chakra_device_trace_loader.py"]
        ENFORCE_ORDER["enforce_inter_thread_order()<br/>trace_linker.py:159-195"]
        ENFORCE_SYNC["enforce_sync_dep()<br/>trace_linker.py:266-306"]
        LINK_TRACES["link_traces()<br/>trace_linker.py:383-459"]
    end
    
    subgraph Output["Output Phase"]
        PROTO["Chakra Protobuf<br/>et_def.proto<br/>.et files"]
    end
    
    subgraph Consumption["Consumption Phase"]
        ETF_READ["ETFeeder.getNextIssuableNode()<br/>et_feeder.cpp"]
        VIS_READ["Visualizer.run()<br/>visualizer.py"]
        JSON_READ["JSONizer.run()<br/>jsonizer.py"]
    end
    
    PT_JSON --> CONV
    CONV --> CTRL_TO_DATA
    CTRL_TO_DATA --> PROTO
    
    HOST_TRACE --> LINK
    DEV_TRACE --> LINK
    LINK --> LOAD_HOST
    LINK --> LOAD_DEV
    LINK --> ENFORCE_ORDER
    LINK --> ENFORCE_SYNC
    LINK --> LINK_TRACES
    LINK_TRACES --> PROTO
    
    PROTO --> ETF_READ
    PROTO --> VIS_READ
    PROTO --> JSON_READ
```

### Conversion Path

When converting PyTorch JSON traces, the `PyTorchConverter` class:
1. Parses JSON nodes from the input file
2. Converts control dependencies (caller-callee relationships) to data dependencies (execution order)
3. Identifies and removes cyclic dependencies
4. Writes nodes to protobuf format

The critical transformation is `convert_ctrl_dep_to_data_dep()` ([src/converter/pytorch_converter.py]()), which performs a depth-first search to establish execution order based on control flow.

### Linking Path

When linking host and device traces, the `TraceLinker` class:
1. Loads Chakra host operators using `ChakraHostTraceLoader.load()` ([src/trace_link/chakra_host_trace_loader.py]())
2. Loads Kineto device operators using `ChakraDeviceTraceLoader.load()` ([src/trace_link/chakra_device_trace_loader.py]())
3. Enforces inter-thread ordering using `enforce_inter_thread_order()` ([src/trace_link/trace_linker.py:159-195]())
4. Loads synchronization dependencies from HTA using `load_sync_dependencies()` ([src/trace_link/trace_linker.py:96-157]())
5. Enforces sync dependencies using `enforce_sync_dep()` ([src/trace_link/trace_linker.py:266-306]())
6. Links host and device operators using `link_traces()` ([src/trace_link/trace_linker.py:383-459]())
7. Outputs enriched JSON (ET+) format

**Sources:** [src/trace_link/trace_linker.py:39-94](), [src/trace_link/trace_linker.py:159-195](), [src/trace_link/trace_linker.py:266-306]()

## Language Boundary and Protobuf Interface

Chakra maintains a clean separation between Python and C++ components using Protocol Buffers as the interface:

```mermaid
graph TB
    subgraph Python["Python Components (Language: Python)"]
        direction TB
        
        subgraph PY_CONV["Converters"]
            PC["PyTorchConverter<br/>src/converter/pytorch_converter.py"]
            TC["TextConverter<br/>src/converter/text_converter.py"]
        end
        
        subgraph PY_LINK["Trace Linkers"]
            TL["TraceLinker<br/>src/trace_link/trace_linker.py"]
            CHL["ChakraHostTraceLoader<br/>src/trace_link/chakra_host_trace_loader.py"]
            CDL["ChakraDeviceTraceLoader<br/>src/trace_link/chakra_device_trace_loader.py"]
            KO["KinetoOperator<br/>src/trace_link/kineto_operator.py"]
        end
        
        subgraph PY_CLI["CLI Entry Points"]
            CLI_CONV["chakra_converter<br/>pyproject.toml:44"]
            CLI_LINK["chakra_trace_link<br/>pyproject.toml:48"]
            CLI_VIS["chakra_visualizer<br/>pyproject.toml:49"]
        end
    end
    
    subgraph Interface["Language Boundary"]
        PROTO_SCHEMA["et_def.proto<br/>schema/protobuf/et_def.proto<br/><br/>Messages:<br/>- ChakraNode<br/>- GlobalMetadata<br/>- AttributeProto"]
        PROTO_FILES[".et Files<br/>Serialized Protobuf<br/>Binary Format"]
    end
    
    subgraph CPP["C++ Components (Language: C++)"]
        direction TB
        
        subgraph CPP_FEEDER["Feeder System"]
            ETF["ETFeeder<br/>src/feeder/et_feeder.cpp<br/>getNextIssuableNode()"]
            ETFN["ETFeederNode<br/>src/feeder/et_feeder_node.cpp"]
        end
        
        subgraph CPP_WRAPPER["Format Adapters"]
            WN["WrapperNode<br/>src/feeder/wrapper_node.cpp"]
            JN["JSONNode<br/>src/feeder/json_node.cpp"]
        end
    end
    
    PC -->|"Writes"| PROTO_FILES
    TC -->|"Writes"| PROTO_FILES
    TL -->|"Writes"| PROTO_FILES
    
    PROTO_FILES -.->|"Conforms to"| PROTO_SCHEMA
    
    PROTO_FILES -->|"Reads"| ETF
    PROTO_FILES -->|"Reads"| WN
    
    CLI_CONV -->|"Invokes"| PC
    CLI_LINK -->|"Invokes"| TL
```

### Protocol Buffer Schema

The central schema is defined in [schema/protobuf/et_def.proto]() and includes:

- `ChakraNode`: Represents individual operators with attributes like node type, duration, dependencies
- `GlobalMetadata`: Stores metadata about the execution trace
- `AttributeProto`: Flexible key-value attributes for extensibility

The protobuf schema is compiled into both Python and C++ during the build process. The build system ([setup.py:4-18]()) defines a custom `build_grpc` command that generates language bindings using `grpcio-tools` (Python) and `protoc` (C++).

### Why Protocol Buffers?

This architectural choice provides several benefits:

1. **Language Independence**: Python tools can generate traces that C++ simulators consume without tight coupling
2. **Schema Evolution**: New fields can be added to the protobuf schema without breaking existing consumers
3. **Efficiency**: Binary serialization is more compact and faster than JSON for large traces
4. **Tooling**: Protocol Buffers provide built-in validation and code generation

**Sources:** [schema/protobuf/et_def.proto](), [setup.py:4-18](), [pyproject.toml:1-6]()

## Component Interactions

The following diagram shows how key components interact during trace processing:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Tool<br/>(chakra_trace_link)"
    participant TL as "TraceLinker<br/>trace_linker.py"
    participant CHL as "ChakraHostTraceLoader<br/>chakra_host_trace_loader.py"
    participant CDL as "ChakraDeviceTraceLoader<br/>chakra_device_trace_loader.py"
    participant HTA as "HTA<br/>External Dependency"
    participant UID as "UniqueIdAssigner<br/>unique_id_assigner.py"
    participant File as "Output File<br/>.json (ET+)"
    
    User->>CLI: "chakra_trace_link --chakra-host-trace host.json --chakra-device-trace device.json"
    CLI->>TL: "link(rank, chakra_host_trace, chakra_device_trace, output_file)"
    
    TL->>CHL: "load(chakra_host_trace)"
    CHL-->>TL: "List[PyTorchOperator]"
    
    TL->>CDL: "load(chakra_device_trace)"
    CDL-->>TL: "kineto_cpu_ops, kineto_gpu_ops, mappings"
    
    TL->>TL: "enforce_inter_thread_order(kineto_tid_cpu_ops_map)"
    Note over TL: "Establishes dependencies<br/>between operator groups<br/>across threads"
    
    TL->>HTA: "load_sync_dependencies(rank, chakra_device_trace)"
    HTA-->>TL: "Dict[int, List[int]] sync_deps"
    
    TL->>TL: "enforce_sync_dep(..., sync_deps)"
    Note over TL: "Adds synchronization<br/>dependencies identified<br/>by HTA critical path analysis"
    
    TL->>TL: "link_traces(chakra_host_trace, host_ops, kineto_cpu_ops, ...)"
    
    loop For each host_op
        TL->>TL: "map_host_to_device_ops(...)"
        TL->>TL: "link_ops(host_op, kineto_op, ...)"
        Note over TL: "Associates CPU launchers<br/>with GPU kernels"
    end
    
    TL->>UID: "generate_new_id()"
    UID-->>TL: "unique_id"
    
    TL->>TL: "construct_et_plus_data(...)"
    Note over TL: "Builds enriched JSON<br/>with linked operators"
    
    TL->>File: "dump_chakra_execution_trace_plus(chakra_execution_trace_plus_data, output_file)"
    File-->>User: "Linked trace written"
```

### Key Interaction Patterns

1. **Loader Pattern**: The `TraceLinker` delegates trace loading to specialized loaders (`ChakraHostTraceLoader`, `ChakraDeviceTraceLoader`) that understand format-specific details.

2. **External Integration**: The `TraceLinker` integrates with Holistic Trace Analysis (HTA) to identify synchronization dependencies using `load_sync_dependencies()` ([src/trace_link/trace_linker.py:96-157]()). HTA performs critical path analysis and returns edges of type `CPEdgeType.SYNC_DEPENDENCY`.

3. **ID Assignment**: The `UniqueIdAssigner` class ([src/trace_link/unique_id_assigner.py]()) maintains unique identifiers across the linking process, ensuring no ID collisions between host and device operators.

4. **Multi-threaded Processing**: Both `enforce_inter_thread_order()` ([src/trace_link/trace_linker.py:159-195]()) and `enforce_sync_dep()` ([src/trace_link/trace_linker.py:266-306]()) use `ThreadPoolExecutor` to process threads in parallel, improving performance for large traces.

**Sources:** [src/trace_link/trace_linker.py:39-94](), [src/trace_link/trace_linker.py:96-157](), [src/trace_link/trace_linker.py:159-195](), [tests/trace_link/test_trace_linker.py:24-61]()

## Dependency Management

The system has explicit dependencies on external tools and libraries:

```mermaid
graph LR
    subgraph Chakra["Chakra Core"]
        TL["TraceLinker"]
        PC["PyTorchConverter"]
        ETF["ETFeeder"]
    end
    
    subgraph External["External Dependencies"]
        HTA["HolisticTraceAnalysis<br/>Critical Path Analysis"]
        PARAM["PARAM<br/>et_replay.execution_trace"]
        PROTOBUF["Protocol Buffers<br/>protobuf, grpcio-tools"]
        GRAPH["Graph Libraries<br/>graphviz, networkx, pydot"]
    end
    
    subgraph Build["Build Tools"]
        SETUPTOOLS["setuptools>=61<br/>setuptools-grpc"]
    end
    
    TL -->|"Uses for sync deps"| HTA
    TL -->|"Uses PyTorchOperator"| PARAM
    PC -->|"Writes to"| PROTOBUF
    ETF -->|"Reads from"| PROTOBUF
    
    Chakra -->|"Visualizes with"| GRAPH
    Chakra -->|"Built by"| BUILD
```

Dependencies are specified in [pyproject.toml:17-23]():

- `HolisticTraceAnalysis`: Used by `TraceLinker` for critical path analysis ([src/trace_link/trace_linker.py:96-157]())
- `PARAM` (via `et_replay`): Provides the `PyTorchOperator` class used to represent host operators
- `protobuf` and `grpcio-tools`: Core serialization and code generation
- `graphviz`, `networkx`, `pydot`: Graph visualization libraries

The build process ([setup.py:4-18]()) extends the standard `setuptools.command.build` with a custom `build_grpc` command that generates Protocol Buffer bindings before building the Python package.

**Sources:** [pyproject.toml:17-23](), [setup.py:4-18](), [src/trace_link/trace_linker.py:1-20]()

---

