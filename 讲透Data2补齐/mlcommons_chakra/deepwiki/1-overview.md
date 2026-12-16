<!-- source: DeepWiki mcp.deepwiki.com · repo mlcommons/chakra · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Chakra execution trace system, explaining its purpose, architecture, and main components. Chakra is a graph-based representation for AI/ML workloads that enables SW/HW co-design through an open, interoperable format. This overview covers the system's architecture, data flow, and key subsystems.

For installation and setup instructions, see [Getting Started](#2). For detailed architectural information, see [Architecture Overview](#3). For information about specific processing systems, see [Core Processing Systems](#4).

**Sources:** [README.md:1-22](), [pyproject.toml:1-95]()

## What is Chakra?

Chakra is an execution trace representation system that captures AI/ML workload characteristics in a standardized, graph-based format. The system represents key operations including:

- **Compute operations** (CPU and GPU kernels)
- **Communication operations** (collective operations, point-to-point transfers)
- **Memory operations** (allocations, deallocations, data movements)
- **Data and control dependencies** between operations
- **Timing information** (operator durations, timestamps)
- **Resource constraints** (device assignments, memory requirements)

The system serves as a bridge between real workload execution (captured via profiling tools like PyTorch Profiler and Kineto) and performance simulators (such as ASTRA-sim). It is actively developed as a [MLCommons](https://mlcommons.org/en) research project.

**Sources:** [README.md:1-9]()

## System Components and Organization

Chakra consists of three main layers implemented across Python and C++:

| Layer | Language | Primary Components | Purpose |
|-------|----------|-------------------|---------|
| **Collection & Conversion** | Python | `PyTorchConverter`, `TextConverter`, `Generator` | Ingest traces from various sources and convert to Chakra format |
| **Trace Linking** | Python | `TraceLinker`, `KinetoOperator`, loader classes | Merge host and device traces, resolve dependencies |
| **Simulation Feeding** | C++ | `ETFeeder`, `ETFeederNode`, `WrapperNode` | Feed execution traces to performance simulators |
| **Analysis & Visualization** | Python | Visualizer, JSONizer, timeline tools | Analyze and visualize execution traces |

The system uses **Protocol Buffers** (`et_def.proto`) as the central interchange format, enabling language-agnostic trace exchange between components.

### Command-Line Interface

Chakra provides six CLI tools defined in [pyproject.toml:43-49]():

```
chakra_converter           # Convert traces to protobuf format
chakra_generator          # Generate synthetic execution traces
chakra_jsonizer          # Export traces to JSON format
chakra_timeline_visualizer # Create Chrome tracing timelines
chakra_trace_link        # Link host and device traces
chakra_visualizer        # Generate graph visualizations
```

**Sources:** [pyproject.toml:30-49]()

## High-Level Architecture

The following diagram shows how the major subsystems interact, mapping system concepts to actual code entities:

**Diagram: Chakra System Architecture with Code Entities**

```mermaid
graph TB
    subgraph Input["Input Sources"]
        PyTorchJSON["PyTorch<br/>JSON Traces"]
        TextDesc["Text Model<br/>Descriptions"]
        ChakraHost["Chakra Host<br/>Traces (.json)"]
        KinetoDevice["Kineto Device<br/>Traces (.json)"]
    end
    
    subgraph Python["Python Layer (src/)"]
        subgraph Converters["converter/"]
            PTC["PyTorchConverter<br/>pytorch_converter.py"]
            TC["TextConverter<br/>text_converter.py"]
        end
        
        subgraph Linker["trace_link/"]
            TL["TraceLinker<br/>trace_linker.py"]
            CHL["ChakraHostTraceLoader"]
            CDL["ChakraDeviceTraceLoader"]
            KO["KinetoOperator<br/>kineto_operator.py"]
            UID["UniqueIdAssigner"]
        end
        
        subgraph Gen["generator/"]
            GEN["Generator<br/>generator.py"]
        end
        
        subgraph Vis["visualizer/<br/>jsonizer/<br/>timeline_visualizer/"]
            VIZ["Visualization Tools"]
        end
    end
    
    subgraph Proto["schema/protobuf/"]
        SCHEMA["et_def.proto"]
        ETFiles[".et files<br/>(Protobuf)"]
    end
    
    subgraph CPP["C++ Layer (src/feeder/)"]
        ETF["ETFeeder<br/>et_feeder.cpp"]
        ETFN["ETFeederNode<br/>et_feeder_node.cpp"]
        WN["WrapperNode<br/>wrapper_node.cpp"]
        JN["JSONNode<br/>json_node.cpp"]
    end
    
    subgraph External["External Systems"]
        HTA["HTA<br/>(Holistic Trace Analysis)"]
        PARAM["PARAM<br/>(et_replay)"]
        ASTRASIM["ASTRA-sim<br/>Simulator"]
    end
    
    PyTorchJSON --> PTC
    TextDesc --> TC
    ChakraHost --> TL
    KinetoDevice --> TL
    
    TL --> CHL
    TL --> CDL
    TL --> KO
    TL --> UID
    TL -.-> HTA
    CHL -.-> PARAM
    
    PTC --> SCHEMA
    TC --> SCHEMA
    TL --> SCHEMA
    GEN --> SCHEMA
    SCHEMA --> ETFiles
    
    ETFiles --> ETF
    ETFiles --> VIZ
    ETF --> ETFN
    ETF --> WN
    WN --> JN
    
    ETF --> ASTRASIM
```

**Sources:** [pyproject.toml:30-38](), [README.md:3-5]()

## Data Flow Through the System

The following diagram illustrates the typical data flow from workload execution to simulation:

**Diagram: End-to-End Data Flow with Code Entry Points**

```mermaid
graph LR
    subgraph Collection["1. Trace Collection"]
        WL["Deep Learning<br/>Workload"]
        PT["PyTorch<br/>Profiler"]
        K["Kineto<br/>Profiler"]
        WL --> PT
        WL --> K
    end
    
    subgraph Linking["2. Trace Linking"]
        CLI_LINK["chakra_trace_link<br/>CLI entry point"]
        LINK_FUNC["TraceLinker.link()"]
        ET_PLUS["ET+ Format<br/>(JSON)"]
        CLI_LINK --> LINK_FUNC
        LINK_FUNC --> ET_PLUS
    end
    
    subgraph Conversion["3. Format Conversion"]
        CLI_CONV["chakra_converter<br/>pytorch subcommand"]
        CONV_FUNC["PyTorchConverter.convert()"]
        PROTOBUF["ChakraProtoMsg::Node<br/>(.et files)"]
        CLI_CONV --> CONV_FUNC
        CONV_FUNC --> PROTOBUF
    end
    
    subgraph Simulation["4. Simulation"]
        SIM["ASTRA-sim"]
        FEEDER["ETFeeder::getNextIssuableNode()"]
        SIM --> FEEDER
        FEEDER --> PROTOBUF
    end
    
    subgraph Visualization["5. Analysis"]
        CLI_VIS["chakra_visualizer<br/>chakra_jsonizer<br/>chakra_timeline_visualizer"]
        VIS_OUT["GraphML/DOT/PDF<br/>JSON<br/>Chrome Trace"]
        CLI_VIS --> VIS_OUT
    end
    
    PT --> CLI_LINK
    K --> CLI_LINK
    ET_PLUS --> CLI_CONV
    PROTOBUF --> CLI_VIS
```

**Sources:** [pyproject.toml:43-49](), [README.md:3-5]()

## Core Processing Pipeline

Chakra's processing pipeline consists of three main stages:

### 1. Trace Linking Stage

**Code Entry Point:** [src/trace_link/trace_link.py:main()]()

The `TraceLinker` class merges separate host (CPU) and device (GPU) traces into a unified representation:

- **Input:** Chakra host trace JSON + Kineto device trace JSON
- **Processing:** 
  - Loads traces via `ChakraHostTraceLoader` and `ChakraDeviceTraceLoader`
  - Identifies GPU-CPU operation relationships using `KinetoOperator.find_parent_cpu_op()`
  - Enforces inter-thread ordering with `enforce_inter_thread_order()`
  - Resolves synchronization dependencies via `enforce_sync_dep()` with HTA integration
  - Assigns unique IDs using `UniqueIdAssigner`
- **Output:** ET+ format JSON with linked operations

**Implementation:** [src/trace_link/trace_linker.py]()

For detailed information, see [Trace Linking System](#4.1).

### 2. Format Conversion Stage

**Code Entry Point:** [src/converter/converter.py:main()]()

The `PyTorchConverter` class transforms linked traces into the Chakra protobuf format:

- **Input:** ET+ format JSON or PyTorch JSON traces
- **Processing:**
  - Parses JSON nodes into protobuf messages
  - Converts control dependencies to data dependencies via `convert_ctrl_dep_to_data_dep()`
  - Identifies and removes cyclic dependencies
  - Classifies node types (COMP_NODE, COLL_COMM_NODE, etc.)
  - Optionally validates through simulation
- **Output:** `.et` files containing `ChakraProtoMsg::Node` messages

**Implementation:** [src/converter/pytorch_converter.py]()

For detailed information, see [Format Conversion System](#4.2).

### 3. Execution Trace Feeding Stage

**Code Entry Point:** C++ API via `ETFeeder` class

The `ETFeeder` provides dependency-aware node streaming to simulators:

- **Input:** `.et` protobuf files
- **Processing:**
  - Loads protobuf nodes into `ETFeederNode` wrappers
  - Maintains dependency graph and issuable node queue
  - Resolves dependencies using windowed reading strategy
  - Provides `getNextIssuableNode()` API for simulators
- **Output:** Dependency-free nodes ready for execution

**Implementation:** [src/feeder/et_feeder.cpp](), [src/feeder/et_feeder_node.cpp]()

For detailed information, see [C++ Execution Trace Feeder](#4.3).

**Sources:** [pyproject.toml:30-38]()

## Protocol Buffer Schema

The central data format is defined in [schema/protobuf/et_def.proto](). Key message types include:

| Message Type | Purpose |
|--------------|---------|
| `ChakraProtoMsg::Node` | Represents a single operation (compute, communication, memory) |
| `ChakraProtoMsg::GlobalMetadata` | Contains trace-level metadata and schema version |
| `ChakraProtoMsg::AttributeProto` | Stores arbitrary key-value attributes for extensibility |

The protobuf schema is compiled during build via `setuptools-grpc` and `grpcio-tools` (see [pyproject.toml:2-5]() and [setup.py:4-18]()).

**Sources:** [pyproject.toml:2-5, 31, 41](), [setup.py:4-18]()

## External Dependencies

Chakra integrates with several external systems:

| Dependency | Purpose | Integration Point |
|------------|---------|-------------------|
| **HTA (Holistic Trace Analysis)** | Critical path analysis and synchronization dependency detection | `TraceLinker` uses HTA's trace analyzers |
| **PARAM** | Replay and validation of execution traces | `ChakraHostTraceLoader` uses `et_replay` utilities |
| **ASTRA-sim** | System architecture simulator | Consumes traces via `ETFeeder` C++ API |
| **Protocol Buffers** | Language-agnostic serialization | Core interchange format between all components |
| **NetworkX** | Graph analysis and manipulation | Used by visualization and conversion tools |

**Sources:** [pyproject.toml:17-23](), [README.md:3-5]()

## Package Structure

The Chakra package is organized into the following modules (defined in [pyproject.toml:30-38]()):

```
chakra/
├── schema/protobuf/          # Protocol Buffer definitions
│   └── et_def.proto
├── src/
│   ├── converter/            # Trace conversion to protobuf
│   │   ├── pytorch_converter.py
│   │   └── text_converter.py
│   ├── generator/            # Synthetic trace generation
│   ├── jsonizer/             # Protobuf to JSON conversion
│   ├── timeline_visualizer/  # Chrome tracing timeline generation
│   ├── trace_link/           # Host/device trace linking
│   │   ├── trace_linker.py
│   │   ├── kineto_operator.py
│   │   └── [loaders...]
│   ├── visualizer/           # Graph visualization (GraphML, DOT, PDF)
│   └── third_party/          # External utilities (protolib)
└── src/feeder/               # C++ execution trace feeder
    ├── et_feeder.cpp
    ├── et_feeder_node.cpp
    ├── wrapper_node.cpp
    └── json_node.cpp
```

**Sources:** [pyproject.toml:30-38]()

## Related Documentation

This overview provides a high-level introduction to Chakra. For more detailed information:

- **Installation and Setup:** See [Getting Started](#2) for dependencies, build instructions, and quick start examples
- **Detailed Architecture:** See [Architecture Overview](#3) for component interactions and design patterns
- **Trace Linking:** See [Trace Linking System](#4.1) for host/device merging and dependency resolution
- **Format Conversion:** See [Format Conversion System](#4.2) for JSON to protobuf transformation
- **C++ Feeder:** See [C++ Execution Trace Feeder](#4.3) for simulator integration details
- **Command-Line Tools:** See [Command Line Tools](#5) for CLI usage and examples
- **API Reference:** See [API Reference](#8) for detailed class and function documentation
- **Contributing:** See [Developer Guide](#7) for build system, testing, and contribution guidelines

**Sources:** [README.md:11-22]()

---

