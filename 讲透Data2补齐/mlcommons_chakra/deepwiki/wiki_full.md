# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/end_to_end_tests.yml](.github/workflows/end_to_end_tests.yml)
- [README.md](README.md)
- [USER_GUIDE.md](USER_GUIDE.md)
- [setup.py](setup.py)
- [src/trace_link/chakra_host_trace_loader.py](src/trace_link/chakra_host_trace_loader.py)
- [tests/trace_link/test_chakra_device_trace_loader.py](tests/trace_link/test_chakra_device_trace_loader.py)
- [tests/trace_link/test_chakra_host_trace_loader.py](tests/trace_link/test_chakra_host_trace_loader.py)

</details>



This page provides installation instructions, system requirements, and basic usage workflows for new users of Chakra. It covers the essential steps to install Chakra and its dependencies, and demonstrates the core workflow for processing execution traces. For detailed documentation of specific components, see [Core Processing Components](#3). For comprehensive command-line tool references, see [Command Line Tools](#4).

## Purpose and Scope

Chakra is an execution trace processing framework that converts AI/ML workload traces from various sources into a unified protobuf format for analysis and simulation. This page covers:

- System requirements and dependencies
- Installation procedures for Chakra and required external libraries
- Basic workflow from raw traces to processed outputs
- Quick start examples using command-line tools

## System Requirements

Chakra requires Python 3.10+ and depends on several external research projects and standard libraries. The framework integrates with Facebook Research projects and provides interfaces to simulators like ASTRA-sim.

### Dependency Overview

```mermaid
graph TD
    subgraph "Core Dependencies"
        A["Python 3.10+"]
        B["pip package manager"]
    end
    
    subgraph "External Research Projects"
        C["PARAM<br/>facebookresearch/param<br/>et_replay module"]
        D["HolisticTraceAnalysis<br/>facebookresearch/HTA<br/>trace analysis"]
    end
    
    subgraph "Chakra Package"
        E["chakra<br/>main package"]
        F["protobuf support<br/>gRPC components"]
    end
    
    subgraph "Command Line Tools"
        G["chakra_trace_link"]
        H["chakra_converter"] 
        I["chakra_visualizer"]
        J["chakra_jsonizer"]
        K["chakra_timeline_visualizer"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
    F --> J
    F --> K
```

Sources: [USER_GUIDE.md:1-56](), [.github/workflows/end_to_end_tests.yml:16-36](), [setup.py:1-21]()

## Installation Process

### Step 1: Create Virtual Environment

Create and activate a Python virtual environment to isolate Chakra dependencies:

```bash
# Create virtual environment
python3 -m venv chakra_env

# Activate virtual environment
source chakra_env/bin/activate
```

### Step 2: Install Chakra Package

Install Chakra using pip from source or GitHub:

```bash
# Install from source (if in repository directory)
pip install .

# Install latest from GitHub
pip install https://github.com/mlcommons/chakra/archive/refs/heads/main.zip

# Install specific revision
pip install https://github.com/mlcommons/chakra/archive/ae7c671db702eb1384015bb2618dc753eed787f2.zip
```

### Step 3: Install PARAM Dependency

PARAM provides essential execution trace replay components that Chakra imports:

```bash
git clone git@github.com:facebookresearch/param.git
cd param/et_replay
git checkout 7b19f586dd8b267333114992833a0d7e0d601630
pip install .
```

### Step 4: Install Holistic Trace Analysis

HTA is required for the trace linking functionality:

```bash
git clone https://github.com/facebookresearch/HolisticTraceAnalysis.git
cd HolisticTraceAnalysis
git checkout d731cc2e2249976c97129d409a83bd53d93051f6
git submodule update --init
pip install -r requirements.txt
pip install -e .
```

### Installation Verification

Verify installation by testing command availability:

```bash
# Test commands (should show help/usage messages)
chakra_trace_link
chakra_converter
chakra_visualizer
chakra_jsonizer
chakra_timeline_visualizer
```

Sources: [USER_GUIDE.md:3-56](), [.github/workflows/end_to_end_tests.yml:18-36]()

## Basic Workflow Overview

Chakra processes execution traces through a standardized pipeline that converts various input formats into a unified protobuf representation.

### Core Processing Pipeline

```mermaid
flowchart LR
    subgraph "Input_Traces"
        A["PyTorch Host Trace<br/>CPU operations<br/>.json format"]
        B["Kineto Device Trace<br/>GPU operations<br/>.json format"]
    end
    
    subgraph "Processing_Commands"
        C["chakra_trace_link<br/>ChakraHostTraceLoader<br/>ChakraDeviceTraceLoader"]
        D["chakra_converter<br/>PyTorchConverter<br/>dependency analysis"]
    end
    
    subgraph "Output_Formats"
        E["Linked Trace<br/>merged JSON<br/>host + device"]
        F["Chakra Protobuf<br/>et_def.proto<br/>simulation ready"]
    end
    
    subgraph "Analysis_Tools"
        G["chakra_visualizer<br/>graph visualization"]
        H["chakra_jsonizer<br/>readable JSON"]
        I["chakra_timeline_visualizer<br/>chrome tracing"]
    end
    
    A --> C
    B --> C
    C --> E
    E --> D
    D --> F
    F --> G
    F --> H
    F --> I
```

Sources: [USER_GUIDE.md:58-136](), [src/trace_link/chakra_host_trace_loader.py:12-57]()

## Quick Start Example

This example demonstrates the complete workflow from raw traces to analysis outputs.

### Step 1: Link Host and Device Traces

Merge CPU and GPU execution traces using `chakra_trace_link`:

```bash
chakra_trace_link \
    --chakra-host-trace /path/to/host_trace.json \
    --chakra-device-trace /path/to/device_trace.json \
    --rank 0 \
    --output-file /path/to/linked_trace.json
```

### Step 2: Convert to Protobuf Format

Convert the linked trace to Chakra's protobuf format using `chakra_converter`:

```bash
chakra_converter PyTorch \
    --input /path/to/linked_trace.json \
    --output /path/to/chakra_trace.protobuf
```

### Step 3: Generate Analysis Outputs

Create various analysis and visualization outputs:

```bash
# Generate readable JSON
chakra_jsonizer \
    --input_filename /path/to/chakra_trace.protobuf \
    --output_filename /path/to/readable_trace.json

# Generate graph visualization
chakra_visualizer \
    --input_filename /path/to/chakra_trace.protobuf \
    --output_filename /path/to/trace_graph.pdf

# Generate timeline visualization
chakra_timeline_visualizer \
    --input_filename /path/to/simulation_output.csv \
    --output_filename /path/to/timeline.json \
    --num_npus 4 \
    --npu_frequency 1.5GHz
```

### File Format Flow

| Stage | Input Format | Output Format | Purpose |
|-------|--------------|---------------|---------|
| Raw Traces | PyTorch JSON + Kineto JSON | - | Separate CPU/GPU traces |
| Trace Linking | PyTorch JSON + Kineto JSON | Merged JSON | Combined execution trace |
| Conversion | Merged JSON | Protobuf | Standardized simulation format |
| Analysis | Protobuf | JSON/PDF/DOT/GraphML | Human-readable outputs |

Sources: [USER_GUIDE.md:61-78](), [USER_GUIDE.md:100-133]()

## Command-Line Tools Overview

Chakra provides six primary command-line tools for different stages of trace processing:

### Core Processing Tools

- **`chakra_trace_link`**: Merges host and device execution traces
- **`chakra_converter`**: Converts merged traces to protobuf format

### Analysis and Visualization Tools

- **`chakra_visualizer`**: Generates graph visualizations (PDF, DOT, GraphML)
- **`chakra_jsonizer`**: Converts protobuf traces to readable JSON
- **`chakra_timeline_visualizer`**: Creates timeline visualizations for Chrome Tracing
- **`chakra_generator`**: Generates synthetic execution traces

For detailed usage of each tool, see [Command Line Tools](#4).

Sources: [USER_GUIDE.md:57-136](), [.github/workflows/end_to_end_tests.yml:38-56]()

## Next Steps

After completing the installation and basic workflow:

1. **Explore Core Components**: Learn about the underlying systems in [Core Processing Components](#3)
2. **Master Command-Line Tools**: Reference detailed usage in [Command Line Tools](#4)
3. **Understand Data Structures**: Study key classes in [Data Structures and Models](#5)
4. **Development Setup**: For contributing, see [Developer Guide](#6)
5. **API Integration**: For programmatic usage, see [API Reference](#7)

## Troubleshooting

### Common Installation Issues

- **Virtual Environment**: Always use a Python 3.10+ virtual environment to avoid dependency conflicts
- **Git Submodules**: Ensure HTA submodules are properly initialized with `git submodule update --init`
- **Specific Revisions**: Use the exact commit hashes specified in the installation steps for compatibility

### Verification Commands

Test individual components after installation:

```bash
# Test Python imports
python -c "from chakra.src.trace_link.chakra_host_trace_loader import ChakraHostTraceLoader"
python -c "from et_replay.execution_trace import Node"
python -c "import hta"

# Test command availability
which chakra_trace_link
which chakra_converter
```

Sources: [USER_GUIDE.md:50-55](), [tests/trace_link/test_chakra_host_trace_loader.py:1-6]()

---

# Page: Architecture Overview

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

# Page: Core Processing Systems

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

# Page: Trace Linking System

# Trace Linking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/trace_link/kineto_operator.py](src/trace_link/kineto_operator.py)
- [src/trace_link/trace_linker.py](src/trace_link/trace_linker.py)
- [src/trace_link/unique_id_assigner.py](src/trace_link/unique_id_assigner.py)
- [tests/trace_link/test_kineto_operator.py](tests/trace_link/test_kineto_operator.py)
- [tests/trace_link/test_trace_linker.py](tests/trace_link/test_trace_linker.py)

</details>



## Purpose and Scope

The Trace Linking System merges Chakra host execution traces (CPU operators) with Chakra device traces (GPU operators) to produce an enriched execution trace format called ET+ (Execution Trace Plus). This system is the most critical component in the Chakra repository (56.41% importance score) and serves as the bridge between raw profiling data and simulation-ready traces.

This document covers:
- The `TraceLinker` class and its workflow
- Integration with external tools (HTA, PARAM)
- Dependency resolution mechanisms (inter-thread and synchronization)
- GPU-CPU operation correlation

For details on the individual loader components, see [Host and Device Trace Loading](#4.1.1). For dependency resolution algorithms, see [Dependency Resolution](#4.1.2). For GPU-CPU linking specifics, see [GPU-CPU Operation Linking](#4.1.3).

**Sources:** [src/trace_link/trace_linker.py:23-31]()

## System Overview

The `TraceLinker` class coordinates the merging of two types of execution traces:

1. **Chakra Host Trace** - Represents CPU-side operators extracted from PyTorch execution traces via PARAM's et_replay
2. **Chakra Device Trace** - Represents GPU-side operators captured by Kineto profiler

The system performs four main operations:
- Loads host and device traces using specialized loaders
- Enforces ordering constraints between operators in different threads
- Identifies synchronization dependencies using Holistic Trace Analysis (HTA)
- Links CPU launcher operations to their corresponding GPU kernels

The output is a JSON file in the ET+ format, which contains both host and device operators with resolved dependencies.

**Sources:** [src/trace_link/trace_linker.py:23-95]()

## Architecture and Data Flow

### Component Architecture

```mermaid
graph TB
    subgraph Input["Input Files"]
        HOST_TRACE["Chakra Host Trace<br/>(PyTorch operators)"]
        DEVICE_TRACE["Kineto Device Trace<br/>(GPU profiling)"]
    end
    
    subgraph TraceLinker["TraceLinker Class"]
        direction TB
        MAIN["link()"]
        
        subgraph Loaders["Trace Loaders"]
            CHL["ChakraHostTraceLoader"]
            CDL["ChakraDeviceTraceLoader"]
        end
        
        subgraph DependencyEnforcement["Dependency Enforcement"]
            INTER["enforce_inter_thread_order()"]
            SYNC["enforce_sync_dep()"]
        end
        
        subgraph Linking["Operation Linking"]
            LINK_TRACES["link_traces()"]
            MAP_OPS["map_host_to_device_ops()"]
            GROUP_GPU["group_gpu_ops_by_cpu_launchers()"]
            FIND_PARENT["find_parent_cpu_op()"]
        end
        
        subgraph Construction["Trace Construction"]
            ADD_ANNOT["add_thread_and_process_annotations()"]
            CONSTRUCT["construct_et_plus_data()"]
        end
        
        MAIN --> CHL
        MAIN --> CDL
        MAIN --> INTER
        MAIN --> SYNC
        MAIN --> LINK_TRACES
        LINK_TRACES --> ADD_ANNOT
        LINK_TRACES --> MAP_OPS
        LINK_TRACES --> CONSTRUCT
        MAP_OPS --> GROUP_GPU
        GROUP_GPU --> FIND_PARENT
    end
    
    subgraph ExternalDeps["External Dependencies"]
        HTA["HTA<br/>TraceAnalysis"]
        PARAM["PARAM<br/>et_replay"]
    end
    
    subgraph Support["Supporting Classes"]
        KINETO["KinetoOperator"]
        UNIQUE_ID["UniqueIdAssigner"]
    end
    
    HOST_TRACE --> CHL
    DEVICE_TRACE --> CDL
    CHL --> PARAM
    SYNC --> HTA
    CDL --> KINETO
    CONSTRUCT --> UNIQUE_ID
    
    subgraph Output["Output"]
        ET_PLUS["ET+ JSON<br/>(Linked Trace)"]
    end
    
    CONSTRUCT --> ET_PLUS
```

**Sources:** [src/trace_link/trace_linker.py:33-95]()

### Main Workflow Sequence

```mermaid
sequenceDiagram
    participant User
    participant TraceLinker
    participant CHL as ChakraHostTraceLoader
    participant CDL as ChakraDeviceTraceLoader
    participant HTA as HTA TraceAnalysis
    
    User->>TraceLinker: link(rank, host_trace, device_trace, output)
    
    Note over TraceLinker: Step 1: Load Traces
    TraceLinker->>CHL: load(chakra_host_trace)
    CHL-->>TraceLinker: host_ops: List[PyTorchOperator]
    
    TraceLinker->>CDL: load(chakra_device_trace)
    CDL-->>TraceLinker: kineto_cpu_ops, kineto_gpu_ops, mappings
    
    Note over TraceLinker: Step 2: Enforce Inter-Thread Order
    TraceLinker->>TraceLinker: enforce_inter_thread_order(kineto_tid_cpu_ops_map)
    
    Note over TraceLinker: Step 3: Load Sync Dependencies
    TraceLinker->>HTA: critical_path_analysis(rank, annotation, instance_id)
    HTA-->>TraceLinker: sync_deps: Dict[int, List[int]]
    
    Note over TraceLinker: Step 4: Enforce Sync Dependencies
    TraceLinker->>TraceLinker: enforce_sync_dep(..., sync_deps)
    
    Note over TraceLinker: Step 5: Link Traces
    TraceLinker->>TraceLinker: link_traces(host_ops, kineto_ops, ...)
    Note over TraceLinker: - Add annotations<br/>- Map host to device ops<br/>- Construct ET+ data
    
    Note over TraceLinker: Step 6: Dump Output
    TraceLinker->>TraceLinker: dump_chakra_execution_trace_plus(data, output_file)
    TraceLinker-->>User: ET+ JSON file written
```

**Sources:** [src/trace_link/trace_linker.py:39-95]()

## Core Components

### TraceLinker Class

The `TraceLinker` class ([src/trace_link/trace_linker.py:23-31]()) is initialized with three key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `chakra_host_trace_loader` | `ChakraHostTraceLoader` | Loads PyTorch operators from host traces |
| `chakra_device_trace_loader` | `ChakraDeviceTraceLoader` | Loads Kineto operators from device traces |
| `id_assigner` | `UniqueIdAssigner` | Assigns unique IDs to operators during linking |

**Sources:** [src/trace_link/trace_linker.py:33-37]()

### KinetoOperator Class

The `KinetoOperator` class ([src/trace_link/kineto_operator.py:6-74]()) represents individual operators from Kineto device traces:

```mermaid
classDiagram
    class KinetoOperator {
        +int id
        +str category
        +str name
        +str phase
        +int inclusive_dur
        +int exclusive_dur
        +int timestamp
        +int external_id
        +int ev_idx
        +int tid
        +PyTorchOperator host_op
        +int parent_host_op_id
        +int inter_thread_dep
        +List~KinetoOperator~ sync_dep
        +int stream
        +int rf_id
        +int correlation
        +str pg_name
        
        +is_cpu_op() bool
        +is_cuda_runtime_op() bool
        +is_cuda_driver_op() bool
        +is_kernel_launch_op() bool
        +is_gpu_op() bool
        +is_inter_gpu_comms_op() bool
    }
```

Key attributes:
- **category**: Operator type (`"cpu_op"`, `"cuda_runtime"`, `"kernel"`, `"gpu_memcpy"`, `"user_annotation"`)
- **external_id**: Links operators across CPU and GPU events
- **correlation**: Correlates CUDA runtime ops with GPU kernel launches
- **rf_id**: Record function ID from PyTorch profiling
- **inter_thread_dep**: ID of dependency from another thread
- **sync_dep**: List of operators that depend on synchronization with this operator

**Sources:** [src/trace_link/kineto_operator.py:6-74]()

### UniqueIdAssigner Class

The `UniqueIdAssigner` class ([src/trace_link/unique_id_assigner.py:4-66]()) maintains unique ID mappings:

| Method | Purpose |
|--------|---------|
| `assign_or_retrieve_id(original_id)` | Maps original ID to unique ID, creating if needed |
| `generate_new_id()` | Creates new unique ID without original reference |
| `lookup_new_id(original_id)` | Retrieves previously assigned unique ID |

**Sources:** [src/trace_link/unique_id_assigner.py:4-66]()

## Main Workflow: link() Method

The `link()` method ([src/trace_link/trace_linker.py:39-95]()) orchestrates the entire linking process:

```mermaid
graph TB
    START["link(rank, chakra_host_trace, chakra_device_trace, output_file)"]
    
    LOAD_HOST["Load Host Trace<br/>host_ops = chakra_host_trace_loader.load()"]
    LOAD_DEVICE["Load Device Trace<br/>kineto_cpu_ops, kineto_gpu_ops, mappings = chakra_device_trace_loader.load()"]
    
    INTER_THREAD["Enforce Inter-Thread Order<br/>enforce_inter_thread_order()"]
    
    SYNC_DEPS["Load Sync Dependencies<br/>sync_deps = load_sync_dependencies()"]
    
    ENFORCE_SYNC["Enforce Sync Dependencies<br/>enforce_sync_dep()"]
    
    LINK_TRACES["Link Traces<br/>chakra_execution_trace_plus_data = link_traces()"]
    
    DUMP["Dump ET+ Output<br/>dump_chakra_execution_trace_plus()"]
    
    START --> LOAD_HOST
    LOAD_HOST --> LOAD_DEVICE
    LOAD_DEVICE --> INTER_THREAD
    INTER_THREAD --> SYNC_DEPS
    SYNC_DEPS --> ENFORCE_SYNC
    ENFORCE_SYNC --> LINK_TRACES
    LINK_TRACES --> DUMP
```

**Sources:** [src/trace_link/trace_linker.py:39-95]()

### Step 1: Load Traces

The system loads both host and device traces:

**Host Trace Loading** ([src/trace_link/trace_linker.py:49]()):
```python
host_ops = self.chakra_host_trace_loader.load(chakra_host_trace)
```
Returns a list of `PyTorchOperator` objects representing CPU-side operations.

**Device Trace Loading** ([src/trace_link/trace_linker.py:51-66]()):
```python
(
    kineto_cpu_ops,
    kineto_tid_ops_map,
    kineto_tid_cpu_ops_map,
    kineto_correlation_cuda_runtime_map,
    kineto_gpu_ops,
    kineto_id_arrow_op_map,
    kineto_id_cuda_launch_op_map,
    kineto_process_start_time,
    kineto_process_end_time,
    kineto_thread_debug,
    kineto_rf_id_to_device_op_map,
    sorted_kineto_cpu_ops,
    sorted_kineto_cpu_op_ts,
    kineto_external_id_to_kineto_op_map,
) = self.chakra_device_trace_loader.load(chakra_device_trace)
```

Key return values:
- `kineto_cpu_ops`: CPU-side operators from device trace
- `kineto_gpu_ops`: GPU kernel operators
- `kineto_tid_cpu_ops_map`: CPU ops grouped by thread ID
- `kineto_correlation_cuda_runtime_map`: Maps correlation IDs to CUDA runtime ops
- `kineto_rf_id_to_device_op_map`: Maps record function IDs to operators

**Sources:** [src/trace_link/trace_linker.py:49-66]()

### Step 2: Enforce Inter-Thread Order

The `enforce_inter_thread_order()` method ([src/trace_link/trace_linker.py:159-195]()) establishes dependencies between operator groups in different threads.

**Algorithm:**
1. For each thread, identify execution gaps larger than threshold (default 1000μs)
2. When a gap is detected, create an inter-thread dependency to the last CPU operator in other threads
3. This ensures realistic ordering when traces have multiple interleaved threads

```mermaid
graph LR
    subgraph Thread1["Thread 1"]
        T1_G1["Group 1<br/>ops 1-5"]
        T1_GAP1["Gap > 1000μs"]
        T1_G2["Group 2<br/>ops 6-10"]
    end
    
    subgraph Thread2["Thread 2"]
        T2_G1["Group 1<br/>ops 11-15"]
        T2_GAP1["Gap > 1000μs"]
        T2_G2["Group 2<br/>ops 16-20"]
    end
    
    T1_G1 -.->|"inter_thread_dep"| T1_G2
    T2_G1 -.->|"inter_thread_dep"| T2_G2
    T1_G2 -.->|"depends on last<br/>CPU op from Thread 2"| T2_G1
    T2_G2 -.->|"depends on last<br/>CPU op from Thread 1"| T1_G2
```

The method uses parallel processing with `ThreadPoolExecutor` to handle each thread independently ([src/trace_link/trace_linker.py:182-194]()).

**Sources:** [src/trace_link/trace_linker.py:159-227]()

### Step 3: Load Synchronization Dependencies

The `load_sync_dependencies()` method ([src/trace_link/trace_linker.py:96-157]()) integrates with HTA (Holistic Trace Analysis) to identify synchronization points:

**HTA Integration:**
1. Creates `TraceAnalysis` object pointing to the Kineto trace directory
2. Runs `critical_path_analysis()` to identify critical path edges
3. Filters edges with type `CPEdgeType.SYNC_DEPENDENCY`
4. Returns mapping: `{end_event_external_id: [start_event_external_ids]}`

Example sync dependency:
```
Event 456 (end) depends on completion of events [123, 234] (start)
```

**Sources:** [src/trace_link/trace_linker.py:96-157]()

### Step 4: Enforce Sync Dependencies

The `enforce_sync_dep()` method ([src/trace_link/trace_linker.py:266-306]()) applies synchronization dependencies:

**Process:**
1. For each thread (in parallel), process operators with external IDs in `sync_deps`
2. For each sync dependency, find the closest Kineto CPU operator starting after the current operator
3. Add the synchronization relationship to the operator's `sync_dep` list

This is implemented via `process_thread_sync_dep()` ([src/trace_link/trace_linker.py:307-357]()) which uses `find_closest_start_kineto_op()` ([src/trace_link/trace_linker.py:358-381]()) for temporal lookups.

**Sources:** [src/trace_link/trace_linker.py:266-381]()

### Step 5: Link Traces

The `link_traces()` method ([src/trace_link/trace_linker.py:383-459]()) performs the core linking operation:

```mermaid
graph TB
    LINK_START["link_traces()"]
    
    ADD_ANNOT["add_thread_and_process_annotations()<br/>Insert process/thread markers"]
    
    MAP_OPS["map_host_to_device_ops()<br/>Correlate PyTorch ops with Kineto ops"]
    
    GROUP_GPU["group_gpu_ops_by_cpu_launchers()<br/>Group GPU kernels by CPU launcher"]
    
    FIND_PARENT["find_parent_cpu_op()<br/>Match GPU ops to CPU launchers"]
    
    CONSTRUCT["construct_et_plus_data()<br/>Build final ET+ JSON structure"]
    
    LINK_START --> ADD_ANNOT
    ADD_ANNOT --> MAP_OPS
    MAP_OPS --> GROUP_GPU
    GROUP_GPU --> FIND_PARENT
    FIND_PARENT --> CONSTRUCT
```

**Sources:** [src/trace_link/trace_linker.py:383-459]()

#### Thread and Process Annotations

The `add_thread_and_process_annotations()` method ([src/trace_link/trace_linker.py:461-529]()) inserts special annotation operators:

1. **Process Annotation** - Spans entire trace duration
   - Name: `EXECUTION_TRACE_PROCESS_ANNOTATION`
   - Timestamp: `kineto_process_start_time`
   - Duration: `kineto_process_end_time - kineto_process_start_time`

2. **Thread Annotations** - One per thread
   - Name: `EXECUTION_TRACE_THREAD_ANNOTATION`
   - Timestamp: thread start time
   - Duration: thread end time - thread start time
   - Exclusive duration set to 0 to avoid schedule constraints

**Sources:** [src/trace_link/trace_linker.py:461-529]()

#### Host to Device Mapping

The `map_host_to_device_ops()` method ([src/trace_link/trace_linker.py:531-590]()) creates mappings between host and device operators:

**Key Steps:**
1. Group GPU ops by their CPU launcher using `group_gpu_ops_by_cpu_launchers()`
2. For each host op with a valid `rf_id`, find corresponding Kineto op
3. Call `link_ops()` to establish relationships and extract timing information

**Return Values:**
| Mapping | Type | Description |
|---------|------|-------------|
| `host_op_id_to_kineto_ops_map` | `Dict[int, List[KinetoOperator]]` | Host op ID → linked GPU ops |
| `host_op_id_to_inclusive_dur_map` | `Dict[int, int]` | Host op ID → inclusive duration |
| `host_op_id_to_exclusive_dur_map` | `Dict[int, int]` | Host op ID → exclusive duration |
| `host_op_id_to_timestamp_map` | `Dict[int, int]` | Host op ID → timestamp |
| `host_op_id_to_inter_thread_dep_map` | `Dict[int, int]` | Host op ID → inter-thread dep |

**Sources:** [src/trace_link/trace_linker.py:531-590]()

#### GPU Operation Grouping

The `group_gpu_ops_by_cpu_launchers()` method ([src/trace_link/trace_linker.py:592-640]()) associates GPU kernels with CPU launchers:

**Algorithm:**
1. For each GPU operator, find parent CPU op using `find_parent_cpu_op()`
2. Use the parent's `external_id` as grouping key
3. Return: `Dict[int, List[KinetoOperator]]` mapping CPU external ID → GPU ops

**Sources:** [src/trace_link/trace_linker.py:592-640]()

#### Parent CPU Op Identification

The `find_parent_cpu_op()` method ([src/trace_link/trace_linker.py:642-699]()) identifies which CPU operator launched a GPU kernel:

**Correlation Process:**
1. Look up CUDA runtime op using GPU op's `correlation` ID
2. Find closest CPU op before the CUDA runtime timestamp
3. Match by thread ID (`tid`) and external ID
4. Handle special case: skip `"nccl:coalesced"` for NCCL operations

**Sources:** [src/trace_link/trace_linker.py:642-742]()

### Step 6: Construct ET+ Data

The `construct_et_plus_data()` method ([src/trace_link/trace_linker.py:803-874]()) builds the final JSON output:

**Process:**
1. Load original host trace JSON
2. For each node, call `process_op_and_dependents()`
3. Recursively process children and dependencies
4. Add linked GPU operators with new unique IDs
5. Include timing, dependency, and metadata fields

**ET+ Node Structure:**
```json
{
  "id": 123,
  "name": "aten::linear",
  "ctrl_deps": [100, 101],
  "inputs": ["input_tensor"],
  "outputs": ["output_tensor"],
  "cat": "cpu_op",
  "ts": 1000000,
  "inclusive_dur": 500,
  "exclusive_dur": 100,
  "inter_thread_dep": 99
}
```

For GPU operators added to ET+:
```json
{
  "id": 124,
  "name": "volta_sgemm_kernel",
  "ctrl_deps": [123],
  "inputs": ["input_tensor"],
  "outputs": ["output_tensor"],
  "cat": "kernel",
  "ts": 1000100,
  "inclusive_dur": 400,
  "exclusive_dur": 400,
  "stream": 7
}
```

**Sources:** [src/trace_link/trace_linker.py:803-874]()

## Data Structures and Mappings

### Key Internal Mappings

The `ChakraDeviceTraceLoader` produces several critical mappings:

| Mapping | Type | Purpose |
|---------|------|---------|
| `kineto_tid_ops_map` | `Dict[int, List[KinetoOperator]]` | All ops grouped by thread ID |
| `kineto_tid_cpu_ops_map` | `Dict[int, List[KinetoOperator]]` | CPU ops grouped by thread ID |
| `kineto_correlation_cuda_runtime_map` | `Dict[int, KinetoOperator]` | Correlation ID → CUDA runtime op |
| `kineto_rf_id_to_device_op_map` | `Dict[int, KinetoOperator]` | Record function ID → device op |
| `kineto_external_id_to_kineto_op_map` | `Dict[int, KinetoOperator]` | External ID → Kineto op |
| `sorted_kineto_cpu_ops` | `List[KinetoOperator]` | CPU ops sorted by timestamp |
| `sorted_kineto_cpu_op_ts` | `List[int]` | Timestamps for binary search |

**Sources:** [src/trace_link/trace_linker.py:51-66]()

### KinetoOperator Categories

The `KinetoOperator` class provides classification methods:

| Method | Category Values | Purpose |
|--------|----------------|---------|
| `is_cpu_op()` | `"cpu_op"`, `"user_annotation"` | Identifies CPU-side operators |
| `is_cuda_runtime_op()` | `"cuda_runtime"` | CUDA runtime API calls |
| `is_cuda_driver_op()` | `"cuda_driver"` | CUDA driver API calls |
| `is_kernel_launch_op()` | Names: `"cudaLaunchKernel"`, `"cuLaunchKernel"`, etc. | Identifies kernel launches |
| `is_gpu_op()` | `"kernel"`, `"gpu_memcpy"` | GPU-side operations |
| `is_inter_gpu_comms_op()` | Names containing `"ncclDevKernel"` | NCCL collective operations |

**Sources:** [src/trace_link/kineto_operator.py:76-181]()

## Output Format: ET+ JSON

The Execution Trace Plus (ET+) format extends the Chakra host trace with device operation information:

**File Structure:**
```json
{
  "schema": "1.0.3-chakra.0.0.4",
  "pid": 12345,
  "time": "2024-01-01",
  "nodes": [
    {
      "id": 0,
      "name": "EXECUTION_TRACE_PROCESS_ANNOTATION",
      "ctrl_deps": null,
      "ts": 1000000,
      "inclusive_dur": 50000,
      "exclusive_dur": 0
    },
    {
      "id": 1,
      "name": "EXECUTION_TRACE_THREAD_ANNOTATION",
      "ctrl_deps": 0,
      "ts": 1000000,
      "inclusive_dur": 50000,
      "exclusive_dur": 0
    },
    {
      "id": 2,
      "name": "aten::linear",
      "ctrl_deps": 1,
      "inputs": ["input1"],
      "outputs": ["output1"],
      "cat": "cpu_op",
      "ts": 1000100,
      "inclusive_dur": 500,
      "exclusive_dur": 100,
      "inter_thread_dep": null
    },
    {
      "id": 3,
      "name": "volta_sgemm_kernel",
      "ctrl_deps": 2,
      "inputs": ["input1"],
      "outputs": ["output1"],
      "cat": "kernel",
      "ts": 1000200,
      "inclusive_dur": 400,
      "exclusive_dur": 400,
      "stream": 7
    }
  ]
}
```

**Key Differences from Input:**
- Includes GPU operators (kernels, memcpy) as nodes
- Contains `inter_thread_dep` fields for cross-thread dependencies
- Has process and thread annotation nodes
- GPU operators inherit inputs/outputs from their CPU launcher
- All timestamps and durations from actual profiling data

**Sources:** [src/trace_link/trace_linker.py:876-907]()

## Integration with External Tools

### HTA (Holistic Trace Analysis)

TraceLinker integrates with HTA for critical path analysis:

**Integration Point:** `load_sync_dependencies()` ([src/trace_link/trace_linker.py:96-157]())

**Usage:**
```python
trace_analysis = TraceAnalysis(trace_dir=trace_dir, trace_files={rank: kineto_file})
cp_graph, success = trace_analysis.critical_path_analysis(
    rank=rank, annotation=annotation, instance_id=instance_id
)
```

HTA identifies `CPEdgeType.SYNC_DEPENDENCY` edges in the critical path, which represent synchronization points between GPU and CPU operations.

**Sources:** [src/trace_link/trace_linker.py:96-157]()

### PARAM (et_replay)

TraceLinker uses PARAM's execution trace format:

**Integration Point:** `ChakraHostTraceLoader` uses PARAM's `Node` class

**Import:**
```python
from et_replay.execution_trace import Node as PyTorchOperator
from et_replay.execution_trace import (
    EXECUTION_TRACE_PROCESS_ANNOTATION,
    EXECUTION_TRACE_THREAD_ANNOTATION,
)
```

The host trace loader reads PARAM's JSON format and returns `PyTorchOperator` objects.

**Sources:** [src/trace_link/trace_linker.py:9-13]()

## Performance Optimizations

### Parallel Processing

TraceLinker uses `ThreadPoolExecutor` for parallel processing in two methods:

1. **Inter-Thread Order Enforcement** ([src/trace_link/trace_linker.py:182-194]()):
   - Each thread's operators processed in parallel
   - Uses `process_thread_inter_thread_order()` worker function

2. **Sync Dependency Enforcement** ([src/trace_link/trace_linker.py:288-305]()):
   - Each thread's sync dependencies resolved in parallel
   - Uses `process_thread_sync_dep()` worker function

**Sources:** [src/trace_link/trace_linker.py:182-305]()

### Binary Search Optimization

Temporal queries use binary search on pre-sorted timestamp lists:

**Methods:**
- `find_closest_start_kineto_op()` ([src/trace_link/trace_linker.py:358-381]()): Uses `bisect.bisect_right()`
- `find_closest_op()` ([src/trace_link/trace_linker.py:701-742]()): Uses `bisect.bisect_left()`

These methods search `sorted_kineto_cpu_op_ts` for O(log n) time complexity instead of O(n) linear search.

**Sources:** [src/trace_link/trace_linker.py:358-381](), [src/trace_link/trace_linker.py:701-742]()

## Error Handling

### Missing Correlations

When a GPU operator's correlation ID has no matching CUDA runtime operator ([src/trace_link/trace_linker.py:669-680]()):
```python
if kineto_gpu_op.correlation not in kineto_correlation_cuda_runtime_map:
    logging.warning(
        f"No CUDA runtime operator found for correlation ID {kineto_gpu_op.correlation}. "
        "This is not a common case..."
    )
    return None
```

### Orphaned GPU Operators

When a GPU kernel has no parent CPU operator ([src/trace_link/trace_linker.py:623-626]()):
```python
if not parent_cpu_op:
    warning_msg = f"Missing parent CPU operator for GPU op '{gpu_op.name}'. Orphaned GPU operator."
    logging.warning(warning_msg)
    continue
```

### HTA Critical Path Failure

When HTA's critical path analysis fails ([src/trace_link/trace_linker.py:125-132]()):
```python
if not success:
    logging.error("Critical path analysis completed but failed to load Critical Path Graph.")
    return sync_dependencies

except ValueError as e:
    logging.error("Critical path analysis encountered an invalid graph structure: %s", e)
    return sync_dependencies
```

**Sources:** [src/trace_link/trace_linker.py:96-157](), [src/trace_link/trace_linker.py:623-680]()

---

# Page: Host and Device Trace Loading

# Host and Device Trace Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/end_to_end_tests.yml](.github/workflows/end_to_end_tests.yml)
- [.github/workflows/python_tests.yml](.github/workflows/python_tests.yml)
- [USER_GUIDE.md](USER_GUIDE.md)
- [src/trace_link/chakra_device_trace_loader.py](src/trace_link/chakra_device_trace_loader.py)
- [src/trace_link/chakra_host_trace_loader.py](src/trace_link/chakra_host_trace_loader.py)
- [src/trace_link/trace_linker.py](src/trace_link/trace_linker.py)
- [tests/trace_link/test_chakra_device_trace_loader.py](tests/trace_link/test_chakra_device_trace_loader.py)
- [tests/trace_link/test_chakra_host_trace_loader.py](tests/trace_link/test_chakra_host_trace_loader.py)
- [tests/trace_link/test_trace_linker.py](tests/trace_link/test_trace_linker.py)

</details>



## Overview

Host and Device Trace Loading is the first stage of the Trace Linking System, responsible for reading and preparing trace data from two distinct sources: Chakra host execution traces and Chakra device execution traces (Kineto format). This preparation phase is critical for the subsequent linking process that correlates CPU and GPU operations.

The loading system consists of two specialized components:
- `ChakraHostTraceLoader`: Parses Chakra host execution traces containing CPU operator trees
- `ChakraDeviceTraceLoader`: Parses Kineto device traces containing CPU launcher and GPU kernel events

For information about how these loaded traces are subsequently linked, see [Dependency Resolution](#4.1.2) and [GPU-CPU Operation Linking](#4.1.3). For the overall trace linking workflow, see [Trace Linking System](#4.1).

**Sources:** [src/trace_link/chakra_host_trace_loader.py:1-58](), [src/trace_link/chakra_device_trace_loader.py:1-265](), [src/trace_link/trace_linker.py:23-95]()

---

## ChakraHostTraceLoader

The `ChakraHostTraceLoader` class loads Chakra host execution traces, which are hierarchical representations of CPU-side operations generated by PyTorch. These traces are stored in a format compatible with PARAM's `execution_trace` module and contain the logical structure of operations as they were executed on the host.

### Loading Process

```mermaid
graph TB
    InputFile["Chakra Host Trace File<br/>(PARAM format)"]
    LoadFunc["load_execution_trace_file()<br/>(from et_replay)"]
    RootNode["Root Node<br/>(PyTorchOperator)"]
    Extract["extract_chakra_host_ops()"]
    FlatList["Flat List of<br/>PyTorchOperators<br/>(sorted by ID)"]
    
    InputFile --> LoadFunc
    LoadFunc --> RootNode
    RootNode --> Extract
    Extract --> FlatList
    
    Extract -.->|"Recursive traversal"| Extract
```

**Sources:** [src/trace_link/chakra_host_trace_loader.py:15-34]()

### Key Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `load(chakra_host_trace_file)` | Entry point for loading host traces | `List[PyTorchOperator]` |
| `extract_chakra_host_ops(node)` | Recursively traverses operator tree | Sorted list of operators |

The loader performs the following operations:

1. **File Loading**: Uses PARAM's `load_execution_trace_file()` function to read the trace file [src/trace_link/chakra_host_trace_loader.py:26]()
2. **Root Extraction**: Retrieves the root node at index 1 (execution traces use 1-based indexing) [src/trace_link/chakra_host_trace_loader.py:28]()
3. **Recursive Traversal**: Walks the operator tree depth-first, collecting all nodes [src/trace_link/chakra_host_trace_loader.py:50-54]()
4. **Sorting**: Returns operators sorted by their ID for deterministic processing [src/trace_link/chakra_host_trace_loader.py:57]()

The recursion limit is increased to handle deep trace hierarchies [src/trace_link/chakra_host_trace_loader.py:9]().

**Sources:** [src/trace_link/chakra_host_trace_loader.py:15-58](), [tests/trace_link/test_chakra_host_trace_loader.py:36-45]()

---

## ChakraDeviceTraceLoader

The `ChakraDeviceTraceLoader` class processes Kineto device traces, which contain detailed timing information about both CPU-side operations (including kernel launch operations) and GPU kernel executions. This loader is substantially more complex than the host loader due to the heterogeneous nature of device traces and the need to categorize and correlate multiple types of operations.

### Input Format

Device traces are JSON files following the Kineto trace format (Chrome tracing format), containing `traceEvents` with fields like:
- `name`: Operation name
- `ts`: Timestamp in microseconds
- `dur` / `inclusive_dur`: Duration information
- `tid`: Thread ID
- `correlation`: Correlation ID linking CPU launchers to GPU kernels
- `external_id`: External identifier for synchronization
- `rf_id`: Record function ID from PyTorch

**Sources:** [src/trace_link/chakra_device_trace_loader.py:41-47]()

### Loading and Categorization Process

```mermaid
graph TB
    InputFile["Kineto Trace JSON File"]
    ReadJSON["read_dictionary_from_json_file()"]
    CreateOps["Create KinetoOperator<br/>objects for all events"]
    SortOps["Sort by timestamp"]
    Construct["construct_dev_data_structures()"]
    
    Categorize["Categorize Operators"]
    CPUOps["CPU Operators<br/>(is_cpu_op)"]
    GPUOps["GPU Operators<br/>(is_gpu_op)"]
    LaunchOps["Kernel Launch Ops<br/>(is_kernel_launch_op)"]
    ArrowOps["Arrow Operators<br/>(is_ac2g_op)"]
    
    BuildMaps["Build Mapping<br/>Data Structures"]
    CalcExclusive["calculate_exclusive_dur()"]
    
    OutputStructures["Return 14 Data Structures"]
    
    InputFile --> ReadJSON
    ReadJSON --> CreateOps
    CreateOps --> SortOps
    SortOps --> Construct
    Construct --> Categorize
    
    Categorize --> CPUOps
    Categorize --> GPUOps
    Categorize --> LaunchOps
    Categorize --> ArrowOps
    
    CPUOps --> BuildMaps
    GPUOps --> BuildMaps
    LaunchOps --> BuildMaps
    ArrowOps --> BuildMaps
    
    BuildMaps --> CalcExclusive
    CalcExclusive --> OutputStructures
```

**Sources:** [src/trace_link/chakra_device_trace_loader.py:14-75](), [src/trace_link/chakra_device_trace_loader.py:77-175]()

### Operator Classification

The loader categorizes operators using classification methods defined in `KinetoOperator`:

```mermaid
graph LR
    KinetoOp["KinetoOperator"]
    
    CPUCheck{"is_cpu_op()?"}
    GPUCheck{"is_gpu_op()?"}
    LaunchCheck{"is_kernel_launch_op()?"}
    ArrowCheck{"is_ac2g_op()?"}
    
    CPUCat["CPU Category<br/>cpu_op, user_annotation"]
    GPUCat["GPU Category<br/>kernel, gpu_memcpy, etc."]
    LaunchCat["CUDA Runtime<br/>cudaLaunchKernel, etc."]
    ArrowCat["Arrow Category<br/>ac2g phase s/f"]
    
    KinetoOp --> CPUCheck
    KinetoOp --> GPUCheck
    KinetoOp --> LaunchCheck
    KinetoOp --> ArrowCheck
    
    CPUCheck -->|"category in<br/>[cpu_op, user_annotation]"| CPUCat
    GPUCheck -->|"category in<br/>[kernel, gpu_memcpy,<br/>gpu_memset]"| GPUCat
    LaunchCheck -->|"name in<br/>cuda_launch_operations"| LaunchCat
    ArrowCheck -->|"category == ac2g"| ArrowCat
```

| Category | Purpose | Storage |
|----------|---------|---------|
| CPU Operators | CPU-side operations and user annotations | `kineto_cpu_ops`, `kineto_tid_cpu_ops_map` |
| GPU Operators | Actual GPU kernel executions | `kineto_gpu_ops` |
| Kernel Launch Operators | CUDA runtime calls that launch kernels | `kineto_id_cuda_launch_op_map`, `kineto_correlation_cuda_runtime_map` |
| Arrow Operators | CPU-to-GPU dependency arrows | `kineto_id_arrow_op_map` |

**Sources:** [src/trace_link/chakra_device_trace_loader.py:105-146](), [src/trace_link/kineto_operator.py:72-100]()

### Data Structures Produced

The `load()` method returns 14 distinct data structures used by `TraceLinker`:

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `kineto_cpu_ops` | `List[KinetoOperator]` | All CPU operators in order |
| `kineto_tid_ops_map` | `Dict[int, List[KinetoOperator]]` | All operators grouped by thread ID |
| `kineto_tid_cpu_ops_map` | `Dict[int, List[KinetoOperator]]` | CPU operators grouped by thread ID |
| `kineto_correlation_cuda_runtime_map` | `Dict[int, KinetoOperator]` | Correlation ID → CUDA runtime operator |
| `kineto_gpu_ops` | `List[KinetoOperator]` | All GPU operators |
| `kineto_id_arrow_op_map` | `Dict[int, KinetoOperator]` | Arrow operator ID → operator |
| `kineto_id_cuda_launch_op_map` | `Dict[int, KinetoOperator]` | External ID → kernel launch operator |
| `kineto_process_start_time` | `int` | Earliest timestamp in trace |
| `kineto_process_end_time` | `int` | Latest timestamp in trace |
| `kineto_thread_info` | `Dict[int, Tuple[int, int]]` | Thread ID → (start_time, end_time) |
| `kineto_rf_id_to_kineto_op_map` | `Dict[int, KinetoOperator]` | Record function ID → operator |
| `sorted_kineto_cpu_ops` | `List[KinetoOperator]` | CPU operators sorted by timestamp |
| `sorted_kineto_cpu_op_ts` | `List[int]` | Timestamps for sorted CPU operators |
| `kineto_external_id_to_kineto_op_map` | `Dict[int, KinetoOperator]` | External ID → operator |

**Sources:** [src/trace_link/chakra_device_trace_loader.py:14-31](), [src/trace_link/chakra_device_trace_loader.py:60-75]()

### Exclusive Duration Calculation

Exclusive duration represents the time spent in an operator minus time spent in its children. This is computed in parallel across threads using `ThreadPoolExecutor`.

```mermaid
graph TB
    TidMap["kineto_tid_cpu_ops_map<br/>(operators by thread)"]
    ThreadPool["ThreadPoolExecutor"]
    
    T1["Thread 1:<br/>process_ops_for_thread()"]
    T2["Thread 2:<br/>process_ops_for_thread()"]
    T3["Thread N:<br/>process_ops_for_thread()"]
    
    Sort["Sort ops by<br/>(timestamp, inclusive_dur)"]
    FindOverlap["For each op,<br/>find overlapping children"]
    Merge["merge_overlapping_intervals()"]
    CalcExclusive["exclusive_dur =<br/>inclusive_dur - merged_overlap"]
    
    TidMap --> ThreadPool
    ThreadPool --> T1
    ThreadPool --> T2
    ThreadPool --> T3
    
    T1 --> Sort
    Sort --> FindOverlap
    FindOverlap --> Merge
    Merge --> CalcExclusive
```

The algorithm for each thread:

1. **Sort operators** by timestamp and duration [src/trace_link/chakra_device_trace_loader.py:192]()
2. **Identify overlapping children**: For each operator, find child operators whose time ranges fall within the parent's range [src/trace_link/chakra_device_trace_loader.py:198-206]()
3. **Merge overlapping intervals**: Combine overlapping child time ranges to avoid double-counting [src/trace_link/chakra_device_trace_loader.py:209]()
4. **Calculate exclusive duration**: Subtract merged overlap time from inclusive duration [src/trace_link/chakra_device_trace_loader.py:210-211]()
5. **Validate**: Ensure exclusive duration is not negative [src/trace_link/chakra_device_trace_loader.py:214-221]()

The `merge_overlapping_intervals()` static method sorts intervals and merges adjacent or overlapping ones [src/trace_link/chakra_device_trace_loader.py:237-264]().

**Sources:** [src/trace_link/chakra_device_trace_loader.py:177-235](), [tests/trace_link/test_chakra_device_trace_loader.py:11-38](), [tests/trace_link/test_chakra_device_trace_loader.py:40-52]()

---

## Integration with TraceLinker

The `TraceLinker` class instantiates both loaders in its constructor and uses them in the `link()` method to prepare data for the linking process.

```mermaid
sequenceDiagram
    participant TL as TraceLinker
    participant CHL as ChakraHostTraceLoader
    participant CDL as ChakraDeviceTraceLoader
    participant Link as Linking Logic
    
    TL->>TL: __init__()
    TL->>CHL: Instantiate chakra_host_trace_loader
    TL->>CDL: Instantiate chakra_device_trace_loader
    
    Note over TL: link() method called
    
    TL->>CHL: load(chakra_host_trace)
    CHL-->>TL: List[PyTorchOperator] host_ops
    
    TL->>CDL: load(chakra_device_trace)
    CDL-->>TL: 14 device data structures
    
    TL->>Link: enforce_inter_thread_order()
    TL->>Link: load_sync_dependencies()
    TL->>Link: enforce_sync_dep()
    TL->>Link: link_traces()
    
    Note over TL,Link: Linking process uses<br/>loaded data structures
```

The `TraceLinker.link()` method orchestrates the loading:

1. **Load host trace** [src/trace_link/trace_linker.py:49]():
   ```python
   host_ops = self.chakra_host_trace_loader.load(chakra_host_trace)
   ```

2. **Load device trace** [src/trace_link/trace_linker.py:51-66]():
   ```python
   (kineto_cpu_ops, kineto_tid_ops_map, ...) = \
       self.chakra_device_trace_loader.load(chakra_device_trace)
   ```

3. **Pass loaded data** to subsequent linking stages like `enforce_inter_thread_order()` [src/trace_link/trace_linker.py:68](), `load_sync_dependencies()` [src/trace_link/trace_linker.py:70](), and `link_traces()` [src/trace_link/trace_linker.py:79-92]().

**Sources:** [src/trace_link/trace_linker.py:33-95](), [tests/trace_link/test_trace_linker.py:20-21]()

---

## Error Handling and Validation

Both loaders implement validation logic to detect malformed traces:

### ChakraHostTraceLoader
- Increases recursion limit to handle deep trace hierarchies [src/trace_link/chakra_host_trace_loader.py:9]()
- Relies on PARAM's validation in `load_execution_trace_file()`

### ChakraDeviceTraceLoader
- **Duplicate correlation validation**: Ensures each kernel launch operator has a unique correlation ID [src/trace_link/chakra_device_trace_loader.py:115-126]()
- **Missing ID validation**: Verifies arrow operators have valid ID fields [src/trace_link/chakra_device_trace_loader.py:136-143]()
- **Negative duration validation**: Checks that calculated exclusive durations are non-negative [src/trace_link/chakra_device_trace_loader.py:214-221]()

All errors are logged with detailed context and raise appropriate exceptions (`ValueError`, `KeyError`) to halt processing.

**Sources:** [src/trace_link/chakra_device_trace_loader.py:115-143](), [src/trace_link/chakra_device_trace_loader.py:214-221]()

---

## Performance Considerations

The device trace loader employs parallel processing to improve performance:

- **Exclusive duration calculation**: Uses `ThreadPoolExecutor` to process operators in different threads concurrently [src/trace_link/chakra_device_trace_loader.py:229-233]()
- **Sorted structures**: Pre-sorts operators by timestamp to enable efficient binary search in subsequent linking stages [src/trace_link/chakra_device_trace_loader.py:51-52]()

The host trace loader's recursive traversal is inherently sequential but benefits from the increased recursion limit for handling large traces.

**Sources:** [src/trace_link/chakra_device_trace_loader.py:177-235]()

---

# Page: Dependency Resolution

# Dependency Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/trace_link/trace_linker.py](src/trace_link/trace_linker.py)
- [tests/trace_link/test_trace_linker.py](tests/trace_link/test_trace_linker.py)

</details>



## Purpose and Scope

This document details the dependency resolution mechanisms within the Trace Linking System, specifically covering how inter-thread ordering and synchronization dependencies are established when merging Chakra host and device traces. For information about loading host and device traces, see [Host and Device Trace Loading](#4.1.1). For details on GPU-CPU operation linking, see [GPU-CPU Operation Linking](#4.1.3).

The dependency resolution system addresses two critical challenges:
1. **Inter-Thread Ordering**: Establishing execution order between operator groups across different threads to reflect realistic multi-threaded execution patterns
2. **Synchronization Dependencies**: Identifying true synchronization points between CPU and GPU operations using critical path analysis

## Overview of Dependency Types

The TraceLinker resolves two distinct types of dependencies during the linking process:

| Dependency Type | Purpose | Detection Method | Scope |
|----------------|---------|------------------|-------|
| Inter-Thread Dependencies | Enforce ordering between operator groups in different threads | Gap-based group detection with threshold | Thread-to-thread within Kineto trace |
| Synchronization Dependencies | Capture true sync points (e.g., GPU kernel waits) | HTA Critical Path Analysis | CPU-GPU cross-device |

**Sources:** [src/trace_link/trace_linker.py:159-227](), [src/trace_link/trace_linker.py:266-381]()

## Dependency Resolution Workflow

```mermaid
graph TB
    subgraph "Input Data"
        KTID["kineto_tid_cpu_ops_map<br/>(CPU ops by thread)"]
        KDEV["chakra_device_trace<br/>(Kineto trace file)"]
    end
    
    subgraph "Inter-Thread Ordering"
        EIT["enforce_inter_thread_order()<br/>Line 159"]
        PTI["process_thread_inter_thread_order()<br/>Line 197"]
        FLC["find_last_cpu_node_before_timestamp()<br/>Line 228"]
        
        EIT --> PTI
        PTI --> FLC
    end
    
    subgraph "Synchronization Dependencies"
        LSD["load_sync_dependencies()<br/>Line 96"]
        ESD["enforce_sync_dep()<br/>Line 266"]
        PTS["process_thread_sync_dep()<br/>Line 307"]
        FCS["find_closest_start_kineto_op()<br/>Line 358"]
        
        LSD --> ESD
        ESD --> PTS
        PTS --> FCS
    end
    
    subgraph "External Integration"
        HTA["HTA TraceAnalysis<br/>critical_path_analysis()"]
        CPG["CPGraph<br/>critical_path_edges_set"]
        
        HTA --> CPG
    end
    
    KTID --> EIT
    KDEV --> LSD
    LSD --> HTA
    CPG --> ESD
    
    EIT --> KTID_OUT["Updated kineto_tid_cpu_ops_map<br/>with inter_thread_dep"]
    ESD --> KOPS_OUT["KinetoOperators<br/>with sync_dep list"]
    
    style EIT fill:#FFE4E1
    style ESD fill:#E6E6FA
    style HTA fill:#90EE90
```

**Diagram: Dependency Resolution Components and Data Flow**

The workflow executes in two phases: first establishing inter-thread ordering within Kineto traces, then enriching operators with synchronization dependencies identified through HTA analysis.

**Sources:** [src/trace_link/trace_linker.py:68-77](), [src/trace_link/trace_linker.py:39-94]()

## Inter-Thread Ordering

### Group Detection with Gaps

Multi-threaded Kineto traces exhibit execution patterns where threads operate in turns, creating temporal gaps. The `enforce_inter_thread_order` method identifies these gaps and establishes dependencies between operator groups across threads.

```mermaid
graph TB
    subgraph "Thread 1 Timeline"
        T1G1["Group 1<br/>ops[0-5]<br/>ts: 100-200"]
        T1GAP1["Gap > threshold<br/>(1000us)"]
        T1G2["Group 2<br/>ops[6-10]<br/>ts: 2000-2100"]
    end
    
    subgraph "Thread 2 Timeline"
        T2G1["Group 1<br/>ops[0-3]<br/>ts: 300-500"]
        T2GAP1["Gap > threshold"]
        T2G2["Group 2<br/>ops[4-7]<br/>ts: 2200-2300"]
    end
    
    T1G1 --> T1GAP1
    T1GAP1 --> T1G2
    T2G1 --> T2GAP1
    T2GAP1 --> T2G2
    
    T1G1 -->|"last_cpu_node_rf_id"| T2G2
    T2G1 -->|"last_cpu_node_rf_id"| T1G2
    
    style T1GAP1 fill:#FFE4E1
    style T2GAP1 fill:#FFE4E1
```

**Diagram: Inter-Thread Group Detection and Dependency Linking**

**Algorithm:**

1. **Gap Detection**: For each thread, operators are sorted by timestamp and examined sequentially
2. **Group Boundary Identification**: A new group starts when the gap between consecutive operators exceeds the threshold (default 1000μs)
3. **Dependency Establishment**: Each new group depends on the last CPU operator from other threads before the group's start time

**Sources:** [src/trace_link/trace_linker.py:159-195](), [src/trace_link/trace_linker.py:197-227]()

### Implementation: enforce_inter_thread_order

```mermaid
sequenceDiagram
    participant Main as enforce_inter_thread_order
    participant Exec as ThreadPoolExecutor
    participant Worker as process_thread_inter_thread_order
    participant Helper as find_last_cpu_node_before_timestamp
    
    Main->>Exec: Submit tasks for each thread
    loop For each tid, ops in kineto_tid_cpu_ops_map
        Exec->>Worker: process_thread_inter_thread_order(tid, ops)
        Worker->>Worker: Sort ops by timestamp
        loop For each op in sorted_ops
            Worker->>Worker: Check gap: current.ts - prev.ts - prev.dur > threshold?
            alt Gap detected (new group)
                Worker->>Helper: find_last_cpu_node_before_timestamp(ops_by_tid, tid, op.ts)
                Helper-->>Worker: last_cpu_node_rf_id
                Worker->>Worker: Set op.inter_thread_dep = last_cpu_node_rf_id
            else No gap (same group)
                Worker->>Worker: Keep previous last_cpu_node_rf_id
                Worker->>Worker: Set op.inter_thread_dep = last_cpu_node_rf_id
            end
        end
        Worker-->>Exec: Complete
    end
    Exec-->>Main: All threads processed
    Main-->>Main: Return updated kineto_tid_cpu_ops_map
```

**Diagram: Inter-Thread Ordering Execution Sequence**

The method uses parallel processing via `ThreadPoolExecutor` to handle multiple threads concurrently. Each thread is processed independently to identify gaps and establish dependencies.

**Key Parameters:**
- `threshold` (default: 1000μs): Gap duration that defines group boundaries
- `kineto_tid_cpu_ops_map`: Dictionary mapping thread IDs to lists of `KinetoOperator` objects

**Sources:** [src/trace_link/trace_linker.py:159-195](), [src/trace_link/trace_linker.py:197-227](), [src/trace_link/trace_linker.py:228-264]()

### Gap Detection Logic

The gap detection in `process_thread_inter_thread_order` uses the following condition:

```
gap = sorted_ops[i].timestamp - sorted_ops[i-1].timestamp - sorted_ops[i-1].inclusive_dur
if (i == 0) or (gap > threshold):
    # New group detected
    find_last_cpu_node_before_timestamp(...)
```

This calculation accounts for:
- The timestamp of the current operator
- The timestamp of the previous operator
- The execution duration of the previous operator

**Sources:** [src/trace_link/trace_linker.py:214-223]()

### Last CPU Node Lookup

```mermaid
graph LR
    subgraph "find_last_cpu_node_before_timestamp"
        Input["Parameters:<br/>ops_by_tid<br/>exclude_tid<br/>timestamp"]
        
        Loop["For each tid != exclude_tid"]
        Filter["Filter ops where:<br/>category in [cpu_op, user_annotation]<br/>op.timestamp < timestamp"]
        Select["Select op with<br/>max timestamp"]
        
        Output["Return:<br/>last_cpu_node_rf_id"]
        
        Input --> Loop
        Loop --> Filter
        Filter --> Select
        Select --> Output
    end
```

**Diagram: Last CPU Node Lookup Algorithm**

The `find_last_cpu_node_before_timestamp` method scans all threads (excluding the current thread) to find the most recent CPU operation that occurred before the specified timestamp. This establishes the cross-thread dependency.

**Sources:** [src/trace_link/trace_linker.py:228-264]()

## Synchronization Dependencies

### HTA Integration for Critical Path Analysis

The TraceLinker leverages Holistic Trace Analysis (HTA) to identify true synchronization dependencies between CPU and GPU operations. This analysis captures critical synchronization points such as GPU kernel launch dependencies and CPU-GPU coordination.

```mermaid
graph TB
    subgraph "HTA Analysis Pipeline"
        KINETO["Kineto Trace File<br/>(chakra_device_trace)"]
        TA["TraceAnalysis<br/>trace_dir, trace_files"]
        CPA["critical_path_analysis()<br/>rank, annotation, instance_id"]
        CPG["CPGraph<br/>critical_path_edges_set"]
        EVENTS["raw_events<br/>traceEvents"]
    end
    
    subgraph "Sync Dependency Extraction"
        FILTER["Filter edges:<br/>CPEdgeType.SYNC_DEPENDENCY"]
        EXTRACT["Extract start/end event IDs<br/>get_events_for_edge()"]
        MAP["Build sync_dependencies<br/>Dict[end_ext_id, List[start_ext_id]]"]
    end
    
    KINETO --> TA
    TA --> CPA
    CPA --> CPG
    TA --> EVENTS
    CPG --> FILTER
    FILTER --> EXTRACT
    EVENTS --> EXTRACT
    EXTRACT --> MAP
    
    MAP --> OUTPUT["sync_dependencies<br/>returned to caller"]
```

**Diagram: HTA Critical Path Analysis Integration**

**Sources:** [src/trace_link/trace_linker.py:96-157]()

### load_sync_dependencies Method

The `load_sync_dependencies` method orchestrates the HTA analysis:

**Parameters:**
- `rank` (int): Rank for the input Kineto trace
- `kineto_file` (str): Path to the Kineto trace file
- `annotation` (str): Annotation to use for analysis (default: "ProfilerStep")
- `instance_id` (int): Instance ID for analysis (default: 0)

**Returns:**
- `Dict[int, List[int]]`: Maps end event's external ID to list of start event's external IDs with synchronization dependencies

**Algorithm:**

1. Initialize `TraceAnalysis` with trace directory and files
2. Execute `critical_path_analysis` to obtain the critical path graph
3. Extract raw trace events
4. Filter edges with type `CPEdgeType.SYNC_DEPENDENCY`
5. For each sync dependency edge:
   - Get start and end event IDs
   - Verify both events have "External id" in args
   - Map `end_event_external_id → [start_event_external_ids]`

**Sources:** [src/trace_link/trace_linker.py:96-157]()

### Sync Dependency Edge Processing

```mermaid
graph TB
    subgraph "Edge Processing Loop"
        EDGE["For edge in<br/>critical_path_edges_set"]
        CHECK_TYPE["Check:<br/>edge.type == SYNC_DEPENDENCY?"]
        GET_EVENTS["cp_graph.get_events_for_edge(edge)<br/>→ (start_event_id, end_event_id)"]
        LOOKUP["raw_events[start_event_id]<br/>raw_events[end_event_id]"]
        
        CHECK_EXT["Verify:<br/>'External id' in both events?"]
        EXTRACT_IDS["start_event_external_id<br/>end_event_external_id"]
        CHECK_DIFF["Check:<br/>start_ext_id != end_ext_id?"]
        
        APPEND["sync_dependencies<br/>[end_ext_id].append(start_ext_id)"]
        
        EDGE --> CHECK_TYPE
        CHECK_TYPE -->|Yes| GET_EVENTS
        CHECK_TYPE -->|No| SKIP
        GET_EVENTS --> LOOKUP
        LOOKUP --> CHECK_EXT
        CHECK_EXT -->|Yes| EXTRACT_IDS
        CHECK_EXT -->|No| WARN["Log warning:<br/>missing external IDs"]
        EXTRACT_IDS --> CHECK_DIFF
        CHECK_DIFF -->|Yes| APPEND
        CHECK_DIFF -->|No| SKIP["Skip edge"]
    end
```

**Diagram: Synchronization Dependency Edge Processing Logic**

**Sources:** [src/trace_link/trace_linker.py:135-155]()

### enforce_sync_dep Method

The `enforce_sync_dep` method applies the sync dependencies identified by HTA to the Kineto operators:

**Process:**

1. Parallelize processing across threads using `ThreadPoolExecutor`
2. For each thread, call `process_thread_sync_dep`
3. Update `KinetoOperator.sync_dep` lists with dependent operators

**Sources:** [src/trace_link/trace_linker.py:266-306]()

### process_thread_sync_dep Implementation

```mermaid
sequenceDiagram
    participant PTSD as process_thread_sync_dep
    participant OP as Current Operator
    participant MAP as kineto_external_id_to_kineto_op_map
    participant HELPER as find_closest_start_kineto_op
    
    loop For each op in thread ops
        PTSD->>PTSD: Check if op.external_id in sync_deps
        alt Has sync dependencies
            PTSD->>PTSD: Get sync_start_external_ids from sync_deps[op.external_id]
            loop For each start_external_id
                PTSD->>MAP: Lookup start_sync_op by external_id
                MAP-->>PTSD: start_sync_op (KinetoOperator)
                PTSD->>HELPER: find_closest_start_kineto_op(op, sorted_cpu_ops, timestamps)
                HELPER-->>PTSD: closest_start_kineto_op
                alt closest_start_kineto_op exists
                    PTSD->>OP: Add start_sync_op to closest_start_kineto_op.sync_dep
                end
            end
        end
    end
```

**Diagram: Synchronization Dependency Processing Sequence**

**Key Logic:**

The method identifies the "closest start Kineto operator" that occurs after the current operator's timestamp. This operator becomes the one that must wait for the synchronization dependency to complete.

**Sources:** [src/trace_link/trace_linker.py:307-357]()

### find_closest_start_kineto_op Algorithm

The `find_closest_start_kineto_op` method locates the next operator that should wait for a synchronization dependency:

**Algorithm:**

1. Use `bisect.bisect_right` to find the insertion point in sorted timestamps
2. Starting from that index, scan forward through operators
3. Return the first operator with `timestamp > op.timestamp`

**Implementation Detail:**

```
index = bisect.bisect_right(sorted_kineto_cpu_op_ts, op.timestamp)
for i in range(index, len(sorted_kineto_cpu_op_ts)):
    potential_sync_op = sorted_kineto_cpu_ops[i]
    if potential_sync_op.timestamp > op.timestamp:
        return potential_sync_op
```

**Sources:** [src/trace_link/trace_linker.py:358-381]()

## Data Structures and Attributes

### KinetoOperator Dependency Attributes

The `KinetoOperator` class is enhanced with dependency-related attributes during resolution:

| Attribute | Type | Purpose | Set By |
|-----------|------|---------|--------|
| `inter_thread_dep` | `Optional[int]` | RF ID of last CPU node from other thread | `enforce_inter_thread_order` |
| `sync_dep` | `List[KinetoOperator]` | List of operators with sync dependencies | `enforce_sync_dep` |
| `external_id` | `int` | External ID from Kineto trace for correlation | Loaded from trace |
| `rf_id` | `int` | Unique identifier for operator lookup | Loaded from trace |

**Sources:** [src/trace_link/trace_linker.py:226](), [src/trace_link/trace_linker.py:350]()

### Sync Dependencies Dictionary Structure

The sync dependencies dictionary returned by `load_sync_dependencies` has the following structure:

```
sync_dependencies: Dict[int, List[int]]
Key: End event's external ID (the event that must wait)
Value: List of start event external IDs (events that must complete first)

Example:
{
    1234: [1100, 1150],  # Event 1234 depends on events 1100 and 1150
    1235: [1200],        # Event 1235 depends on event 1200
}
```

**Sources:** [src/trace_link/trace_linker.py:96-157]()

## Parallel Processing Strategy

Both dependency resolution phases leverage `ThreadPoolExecutor` for parallel processing:

```mermaid
graph TB
    subgraph "Main Thread"
        MAIN["TraceLinker.link()"]
    end
    
    subgraph "Phase 1: Inter-Thread Ordering"
        EIT["enforce_inter_thread_order()"]
        EX1["ThreadPoolExecutor"]
        W1["Worker: process_thread_inter_thread_order<br/>Thread 1"]
        W2["Worker: process_thread_inter_thread_order<br/>Thread 2"]
        W3["Worker: process_thread_inter_thread_order<br/>Thread N"]
    end
    
    subgraph "Phase 2: Sync Dependencies"
        ESD["enforce_sync_dep()"]
        EX2["ThreadPoolExecutor"]
        S1["Worker: process_thread_sync_dep<br/>Thread 1"]
        S2["Worker: process_thread_sync_dep<br/>Thread 2"]
        S3["Worker: process_thread_sync_dep<br/>Thread N"]
    end
    
    MAIN --> EIT
    EIT --> EX1
    EX1 --> W1
    EX1 --> W2
    EX1 --> W3
    
    W1 --> SYNC1["Synchronization Point"]
    W2 --> SYNC1
    W3 --> SYNC1
    
    SYNC1 --> ESD
    ESD --> EX2
    EX2 --> S1
    EX2 --> S2
    EX2 --> S3
    
    S1 --> SYNC2["Synchronization Point"]
    S2 --> SYNC2
    S3 --> SYNC2
    
    SYNC2 --> MAIN
```

**Diagram: Parallel Processing Architecture**

Each thread's operators are processed independently within a phase, allowing for efficient utilization of multi-core systems. The `as_completed` pattern ensures results are collected as workers finish.

**Sources:** [src/trace_link/trace_linker.py:182-193](), [src/trace_link/trace_linker.py:288-305]()

## Error Handling and Edge Cases

### Missing External IDs

When synchronization dependencies are detected but events lack external IDs, the system logs warnings and skips those dependencies:

```
"Synchronization dependency from event {start_event_id} to event {end_event_id} 
will not be considered due to missing external IDs."
```

**Sources:** [src/trace_link/trace_linker.py:152-155]()

### Critical Path Analysis Failures

If HTA's critical path analysis fails to load the graph, the method returns an empty dictionary and logs an error:

```python
if not success:
    logging.error("Critical path analysis completed but failed to load Critical Path Graph.")
    return sync_dependencies
```

**Sources:** [src/trace_link/trace_linker.py:125-127]()

### Invalid Graph Structure

The system catches `ValueError` exceptions from HTA analysis:

```python
except ValueError as e:
    logging.error("Critical path analysis encountered an invalid graph structure: %s", e)
    return sync_dependencies
```

**Sources:** [src/trace_link/trace_linker.py:129-132]()

## Integration with Trace Linking Pipeline

The dependency resolution methods are invoked within the main `link()` method:

```mermaid
graph LR
    LOAD["Load Host & Device Traces"]
    INTER["enforce_inter_thread_order()<br/>kineto_tid_cpu_ops_map"]
    SYNC_LOAD["load_sync_dependencies()<br/>HTA analysis"]
    SYNC_ENF["enforce_sync_dep()<br/>Apply to operators"]
    LINK["link_traces()<br/>Merge traces"]
    
    LOAD --> INTER
    INTER --> SYNC_LOAD
    SYNC_LOAD --> SYNC_ENF
    SYNC_ENF --> LINK
```

**Diagram: Dependency Resolution in Linking Pipeline**

**Execution Order:**
1. Load traces (host and device)
2. Enforce inter-thread ordering
3. Load synchronization dependencies via HTA
4. Enforce synchronization dependencies
5. Link traces (merge host and device)

**Sources:** [src/trace_link/trace_linker.py:68-77]()

## Testing and Validation

The test suite validates dependency resolution through parameterized tests:

**Inter-Thread Ordering Tests:**
- `test_enforce_inter_thread_order_exception`: Verifies exception handling
- `test_process_thread_inter_thread_order`: Tests gap detection and dependency linking
- `test_find_last_cpu_node_before_timestamp`: Validates cross-thread lookups

**Synchronization Dependency Tests:**
- `test_load_sync_dependencies_success`: Tests HTA integration with various edge patterns
- `test_load_sync_dependencies_failure`: Verifies failure handling
- `test_load_sync_dependencies_missing_external_id`: Tests edge case handling
- `test_process_thread_sync_dep`: Validates sync dependency application
- `test_find_closest_start_kineto_op`: Tests temporal operator lookup

**Sources:** [tests/trace_link/test_trace_linker.py:64-94](), [tests/trace_link/test_trace_linker.py:96-181](), [tests/trace_link/test_trace_linker.py:183-277]()

---

# Page: GPU-CPU Operation Linking

# GPU-CPU Operation Linking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/trace_link/kineto_operator.py](src/trace_link/kineto_operator.py)
- [src/trace_link/trace_linker.py](src/trace_link/trace_linker.py)
- [src/trace_link/unique_id_assigner.py](src/trace_link/unique_id_assigner.py)
- [tests/trace_link/test_kineto_operator.py](tests/trace_link/test_kineto_operator.py)
- [tests/trace_link/test_trace_linker.py](tests/trace_link/test_trace_linker.py)

</details>



## Purpose and Scope

This document explains the correlation mechanism between CPU launchers and GPU kernels in the Chakra trace linking system. GPU operations are executed asynchronously after being launched by CPU code, and this subsystem establishes the linkage between GPU kernel executions and their originating CPU operations. 

For information about overall dependency resolution and inter-thread ordering, see [Dependency Resolution](#4.1.2). For the broader trace linking workflow, see [Trace Linking System](#4.1).

**Sources:** [src/trace_link/trace_linker.py:592-742]()

## Overview

GPU operations in Kineto traces do not directly reference their CPU launchers. Instead, they use an indirect correlation mechanism through CUDA runtime operators. The linking process establishes parent-child relationships between CPU operators and GPU kernels using correlation IDs, timestamps, thread IDs, and external IDs.

### Key Concepts

| Concept | Description | Attribute |
|---------|-------------|-----------|
| Correlation ID | Links GPU kernel to CUDA runtime operation | `correlation` |
| External ID | Unique identifier for CPU operations | `external_id` |
| Thread ID | Thread where operation executed | `tid` |
| Timestamp | Start time in microseconds | `timestamp` |
| Record Function ID | PyTorch execution trace identifier | `rf_id` |

**Sources:** [src/trace_link/kineto_operator.py:1-181]()

## Correlation Flow Architecture

```mermaid
graph TB
    subgraph "CPU Space"
        CPU_OP["CPU Operator<br/>(KinetoOperator)<br/>category='cpu_op'"]
        CUDA_RT["CUDA Runtime Op<br/>(KinetoOperator)<br/>category='cuda_runtime'<br/>name='cudaLaunchKernel'"]
    end
    
    subgraph "Correlation Layer"
        CORR_ID["Correlation ID<br/>(int)"]
    end
    
    subgraph "GPU Space"
        GPU_OP["GPU Kernel<br/>(KinetoOperator)<br/>category='kernel'"]
    end
    
    CPU_OP -->|"launches"| CUDA_RT
    CUDA_RT -->|"correlation ID"| CORR_ID
    GPU_OP -->|"correlation ID"| CORR_ID
    CORR_ID -->|"find_parent_cpu_op"| CPU_OP
    
    CPU_OP -->|"external_id<br/>timestamp<br/>tid"| MATCH["Matching<br/>Attributes"]
    GPU_OP -->|"external_id<br/>timestamp<br/>tid"| MATCH
```

**Diagram: GPU-CPU Correlation Architecture**

The correlation flow involves three key components:
1. **CPU Operator**: The high-level PyTorch operation (e.g., `aten::matmul`)
2. **CUDA Runtime Operator**: The CUDA API call that launches the kernel (e.g., `cudaLaunchKernel`)
3. **GPU Kernel**: The actual GPU execution (e.g., `volta_sgemm_128x64_tn`)

**Sources:** [src/trace_link/trace_linker.py:642-699](), [src/trace_link/kineto_operator.py:131-159]()

## The find_parent_cpu_op Algorithm

The `find_parent_cpu_op` method is the core algorithm that links GPU operators to their parent CPU operations. It operates in two phases:

### Phase 1: CUDA Runtime Lookup

```mermaid
graph LR
    GPU["GPU Operator"] -->|"correlation"| MAP["kineto_correlation_cuda_runtime_map"]
    MAP -->|"lookup"| RUNTIME["CUDA Runtime Operator"]
    RUNTIME -->|"timestamp, tid"| SEARCH["Search for CPU Parent"]
```

**Diagram: Phase 1 - CUDA Runtime Correlation**

The method first looks up the CUDA runtime operator using the GPU operator's correlation ID from `kineto_correlation_cuda_runtime_map`. This map is populated during device trace loading with kernel-launching operations like `cudaLaunchKernel`, `cudaMemcpyAsync`, etc.

**Sources:** [src/trace_link/trace_linker.py:642-686](), [src/trace_link/kineto_operator.py:131-159]()

### Phase 2: CPU Parent Discovery

```mermaid
graph TB
    START["find_parent_cpu_op"] --> CHECK_CORR{"correlation in<br/>correlation_map?"}
    CHECK_CORR -->|"No"| WARN["Log Warning:<br/>Missing CUDA runtime"]
    CHECK_CORR -->|"Yes"| GET_RT["Get CUDA Runtime Op"]
    
    GET_RT --> COPY_TID["Copy tid from<br/>runtime to GPU op"]
    COPY_TID --> FIND["find_closest_op<br/>(GPU op, sorted_cpu_ops,<br/>sorted_cpu_op_ts,<br/>runtime.timestamp)"]
    
    FIND --> RESULT{"Parent found?"}
    RESULT -->|"Yes"| RETURN["Return parent CPU op"]
    RESULT -->|"No"| WARN2["Log Warning:<br/>No parent found"]
    
    WARN --> END["Return None"]
    WARN2 --> END
    RETURN --> END
```

**Diagram: Phase 2 Algorithm Flow**

**Sources:** [src/trace_link/trace_linker.py:642-699]()

### Implementation Details

The `find_parent_cpu_op` implementation at [src/trace_link/trace_linker.py:642-699]():

```python
def find_parent_cpu_op(
    self,
    kineto_gpu_op: KinetoOperator,
    kineto_correlation_cuda_runtime_map: Dict[int, KinetoOperator],
    sorted_kineto_cpu_ops: List[KinetoOperator],
    sorted_kineto_cpu_op_ts: List[int],
) -> Optional[KinetoOperator]
```

Key steps:
1. **Validate correlation**: Check if GPU operator's correlation ID exists in the runtime map (lines 669-680)
2. **Retrieve CUDA runtime operator**: Get the runtime operator that launched the kernel (line 682)
3. **Copy thread ID**: Transfer thread ID from runtime to GPU operator for matching (line 683)
4. **Find closest CPU operator**: Use `find_closest_op` with runtime's timestamp (lines 689-691)
5. **Log result**: Warn if no parent found (lines 692-697)

**Sources:** [src/trace_link/trace_linker.py:642-699]()

## The find_closest_op Algorithm

The `find_closest_op` method performs a temporal and thread-aware search to find the CPU operator that launched a GPU kernel.

### Search Strategy

```mermaid
graph TB
    START["find_closest_op<br/>(gpu_op, sorted_cpu_ops,<br/>sorted_cpu_op_ts, timestamp)"]
    
    START --> BISECT["bisect_left(sorted_cpu_op_ts, timestamp)"]
    BISECT --> CHECK_IDX{"index == 0?"}
    CHECK_IDX -->|"Yes"| NONE["Return None<br/>(no earlier ops)"]
    
    CHECK_IDX -->|"No"| ITER["Iterate backwards<br/>from index-1 to 0"]
    
    ITER --> CHECK_NCCL{"GPU op is NCCL<br/>and op name is<br/>'nccl:coalesced'?"}
    CHECK_NCCL -->|"Yes"| SKIP["Skip this op"]
    
    CHECK_NCCL -->|"No"| CHECK_FULL{"op.tid == gpu_op.tid<br/>AND<br/>op.external_id == gpu_op.external_id?"}
    
    CHECK_FULL -->|"Yes"| RETURN_FULL["Return op<br/>(full match)"]
    
    CHECK_FULL -->|"No"| CHECK_TID{"tid_only_match == None<br/>AND<br/>op.tid == gpu_op.tid?"}
    
    CHECK_TID -->|"Yes"| SAVE["tid_only_match = op"]
    CHECK_TID -->|"No"| CONTINUE["Continue iteration"]
    
    SAVE --> CONTINUE
    SKIP --> CONTINUE
    CONTINUE --> MORE{"More ops<br/>to check?"}
    MORE -->|"Yes"| CHECK_NCCL
    MORE -->|"No"| RETURN_TID["Return tid_only_match<br/>(or None)"]
```

**Diagram: find_closest_op Search Algorithm**

**Sources:** [src/trace_link/trace_linker.py:701-742]()

### Matching Priority

The algorithm uses a two-tier matching strategy:

| Priority | Match Criteria | Return Condition |
|----------|---------------|------------------|
| 1 (Highest) | `tid` **and** `external_id` match | Return immediately |
| 2 (Fallback) | `tid` match only | Return if no full match found |
| 3 (None) | No match | Return `None` |

This prioritization ensures accurate linkage while providing fallback for edge cases where external IDs may not be synchronized.

**Sources:** [src/trace_link/trace_linker.py:720-742]()

### Binary Search Optimization

The method uses `bisect_left` on `sorted_kineto_cpu_op_ts` (line 721) to efficiently locate the insertion point for the given timestamp. This reduces the search space from O(n) to O(log n) for the initial positioning.

```python
index = bisect.bisect_left(sorted_kineto_cpu_op_ts, ts)
```

From this index, it searches backwards to find the most recent CPU operator before the timestamp that matches the thread ID and (ideally) external ID.

**Sources:** [src/trace_link/trace_linker.py:721]()

### Special Case: NCCL Operations

For NCCL collective communication operations, the algorithm explicitly skips operators named `"nccl:coalesced"` (lines 731-733):

```python
if "nccl" in kineto_gpu_op.name.lower() and op.name == "nccl:coalesced":
    continue
```

This prevents linking NCCL GPU kernels to the generic coalesced wrapper, instead linking them to the specific collective operation (e.g., `nccl:all_reduce`).

**Sources:** [src/trace_link/trace_linker.py:731-733]()

## Grouping GPU Operations by CPU Launchers

After identifying parent CPU operators, GPU operations are grouped by their CPU launcher's external ID using `group_gpu_ops_by_cpu_launchers`.

### Grouping Algorithm

```mermaid
graph TB
    START["group_gpu_ops_by_cpu_launchers<br/>(gpu_ops, correlation_map,<br/>sorted_cpu_ops, sorted_cpu_op_ts)"]
    
    START --> INIT["cpu_external_id_to_gpu_ops_map = {}"]
    
    INIT --> LOOP["For each gpu_op in gpu_ops"]
    
    LOOP --> FIND["parent_cpu_op = find_parent_cpu_op(gpu_op)"]
    
    FIND --> CHECK_PARENT{"parent_cpu_op<br/>exists?"}
    
    CHECK_PARENT -->|"No"| WARN1["Log Warning:<br/>Orphaned GPU operator"]
    CHECK_PARENT -->|"Yes"| CHECK_EXT{"parent_cpu_op.external_id<br/>!= ''?"}
    
    CHECK_EXT -->|"No"| WARN2["Log Warning:<br/>Missing external_id"]
    CHECK_EXT -->|"Yes"| ADD["cpu_external_id_to_gpu_ops_map<br/>[parent_cpu_op.external_id]<br/>.append(gpu_op)"]
    
    ADD --> NEXT["Next gpu_op"]
    WARN1 --> NEXT
    WARN2 --> NEXT
    NEXT --> MORE{"More gpu_ops?"}
    MORE -->|"Yes"| LOOP
    MORE -->|"No"| RETURN["Return<br/>cpu_external_id_to_gpu_ops_map"]
```

**Diagram: GPU Operations Grouping Flow**

**Sources:** [src/trace_link/trace_linker.py:592-640]()

### Data Structure

The resulting `cpu_external_id_to_gpu_ops_map` has the structure:

```
{
    external_id_1: [gpu_op_1, gpu_op_2, ...],
    external_id_2: [gpu_op_3, gpu_op_4, ...],
    ...
}
```

This map is used by `link_ops` method at [src/trace_link/trace_linker.py:744-782]() to associate all GPU kernels launched by a specific CPU operation with the corresponding Chakra host operator.

**Sources:** [src/trace_link/trace_linker.py:592-640](), [src/trace_link/trace_linker.py:744-782]()

## Integration with Trace Linking

The GPU-CPU linking integrates into the broader trace linking workflow through `map_host_to_device_ops`:

```mermaid
sequenceDiagram
    participant TraceLinker
    participant group_gpu_ops
    participant map_host_to_device
    participant link_ops
    
    TraceLinker->>group_gpu_ops: group_gpu_ops_by_cpu_launchers<br/>(gpu_ops, correlation_map, ...)
    group_gpu_ops->>group_gpu_ops: For each gpu_op:<br/>find_parent_cpu_op
    group_gpu_ops-->>TraceLinker: cpu_external_id_to_gpu_ops_map
    
    TraceLinker->>map_host_to_device: map_host_to_device_ops<br/>(host_ops, ...)
    
    loop For each host_op
        map_host_to_device->>link_ops: link_ops(host_op, kineto_op, ...)
        link_ops->>link_ops: Get gpu_ops from<br/>cpu_external_id_to_gpu_ops_map
        link_ops->>link_ops: link_gpu_ops(host_op, gpu_ops)
        link_ops-->>map_host_to_device: (gpu_ops, durations, timestamp, deps)
    end
    
    map_host_to_device-->>TraceLinker: host_op_id_to_kineto_ops_map
```

**Diagram: Integration Sequence**

**Sources:** [src/trace_link/trace_linker.py:531-590](), [src/trace_link/trace_linker.py:744-782]()

## Kernel Launch Operations

The system identifies kernel-launching CUDA operations through `KinetoOperator.is_kernel_launch_op()`:

### CUDA Launch Operations

| Operation Category | Example Operations |
|-------------------|-------------------|
| CUDA Kernel Launch | `cudaLaunchKernel`, `cudaLaunchKernelExC`, `cudaLaunchCooperativeKernel` |
| CUDA Driver Launch | `cuLaunchKernel`, `cuLaunchKernelEx` |
| Memory Operations | `cudaMemcpy`, `cudaMemcpyAsync`, `cudaMemcpyFromSymbol`, `cudaMemcpyToSymbol` |
| HIP Launch | `hipLaunchKernel`, `hipExtLaunchKernel`, `hipModuleLaunchKernel` |
| HIP Memory | `hipMemcpyWithStream`, `hipMemcpyAsync` |

The complete list is defined at [src/trace_link/kineto_operator.py:131-159]().

**Sources:** [src/trace_link/kineto_operator.py:131-159]()

## Error Handling and Edge Cases

### Missing Correlation

When a GPU operator's correlation ID is not found in the CUDA runtime map:

```
Warning: No CUDA runtime operator found for correlation ID {correlation}. 
This is not a common case, and there should be a corresponding CUDA runtime 
operator for a given GPU kernel operator.
```

This typically indicates:
- Incomplete map in `is_kernel_launch_op` (missing CUDA operation types)
- Trace collection issues where CUDA runtime events were dropped
- Mismatched trace boundaries

**Sources:** [src/trace_link/trace_linker.py:669-680]()

### Missing Parent CPU Operator

When no CPU operator is found before a CUDA runtime timestamp:

```
Warning: No parent CPU operator found for GPU operator '{gpu_op.name}' 
linked to CUDA runtime operation '{runtime_op.name}' (ts: {runtime_op.timestamp}).
```

This indicates the GPU kernel launched outside the profiling window or timing misalignment.

**Sources:** [src/trace_link/trace_linker.py:692-697]()

### Missing External ID

When a parent CPU operator lacks an external ID:

```
Warning: Missing 'external_id' for CPU operator {parent_cpu_op.name}. 
Cannot link GPU op {gpu_op.name} to {parent_cpu_op.name}.
```

This prevents proper grouping and indicates incomplete operator metadata.

**Sources:** [src/trace_link/trace_linker.py:628-634]()

## Test Coverage

The linking mechanism is validated through comprehensive tests:

### find_parent_cpu_op Tests

[tests/trace_link/test_trace_linker.py:412-437]() validates:
- Successful parent lookup via correlation map
- Correct invocation of `find_closest_op` with runtime timestamp
- Thread ID copying from runtime to GPU operator

### find_closest_op Tests

[tests/trace_link/test_trace_linker.py:440-516]() covers:
- Matching with both `tid` and `external_id` (full match priority)
- Fallback to `tid`-only matching
- Edge cases: no GPU ops, empty maps, orphaned operators

### group_gpu_ops_by_cpu_launchers Tests

[tests/trace_link/test_trace_linker.py:370-409]() verifies:
- Correct grouping by CPU launcher's external ID
- Multiple GPU ops per CPU launcher
- Parent finding for multiple GPU operators

**Sources:** [tests/trace_link/test_trace_linker.py:370-437](), [tests/trace_link/test_trace_linker.py:440-516]()

---

# Page: Format Conversion System

# Format Conversion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/converter/converter.py](src/converter/converter.py)
- [src/converter/pytorch_converter.py](src/converter/pytorch_converter.py)
- [src/converter/pytorch_node.py](src/converter/pytorch_node.py)
- [src/converter/pytorch_tensor.py](src/converter/pytorch_tensor.py)
- [tests/converter/test_pytorch_converter.py](tests/converter/test_pytorch_converter.py)

</details>



## Purpose and Scope

The Format Conversion System transforms execution traces and model descriptions from various input formats into Chakra's unified protobuf format. This system serves as the primary entry point for converting PyTorch JSON traces, Kineto device traces, and text-based model descriptions into a standardized representation that can be consumed by simulators and analysis tools.

For information about trace linking (merging host and device traces), see [Trace Linking System](#3.1). For details about the C++ simulation interface, see [C++ Feeder System](#3.3).

## System Architecture

The Format Conversion System consists of two main conversion pipelines: PyTorch conversion and Text conversion, both producing Chakra protobuf traces.

```mermaid
graph TD
    subgraph "Input_Sources"
        A["JSON Traces<br/>PyTorch Host + Device"]
        B["Text Model Descriptions<br/>ASTRA-sim Format"]
    end
    
    subgraph "Format_Conversion_System"
        C["PyTorchConverter"]
        D["TextConverter"] 
        E["converter.py<br/>CLI Entry Point"]
    end
    
    subgraph "Core_Data_Structures"
        F["PyTorchNode"]
        G["PyTorchTensor"]
        H["ChakraNode"]
    end
    
    subgraph "Output_Format"
        I["Chakra Protobuf Traces<br/>et_def.proto"]
    end
    
    A --> C
    B --> D
    E --> C
    E --> D
    
    C --> F
    C --> G
    F --> H
    G --> H
    
    C --> I
    D --> I
    
    style I fill:#e1f5fe,stroke:#333,stroke-width:3px
```

**Sources:** [src/converter/converter.py:1-121](), [src/converter/pytorch_converter.py:24-33](), [src/converter/pytorch_node.py:25-49]()

## Core Conversion Process

The conversion system follows a multi-stage pipeline that transforms input traces through validation, dependency analysis, and format standardization.

```mermaid
flowchart TD
    subgraph "PyTorch_Conversion_Pipeline"
        A["load_json_execution_traces()"]
        B["parse_json_trace()"]
        C["establish_parent_child_relationships()"]
        D["convert_json_to_protobuf_nodes()"]
        E["convert_ctrl_dep_to_data_dep()"]
        F["remove_dangling_nodes()"]
        G["identify_cyclic_dependencies()"]
        H["write_protobuf_execution_trace()"]
    end
    
    subgraph "Core_Data_Transformations"
        I["JSON Node Data"]
        J["PyTorchNode Objects"]
        K["ChakraNode Protobuf"]
        L["Dependency Graph"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    
    I --> J
    J --> K
    K --> L
    
    style A fill:#fff3e0,stroke:#333,stroke-width:2px
    style H fill:#fff3e0,stroke:#333,stroke-width:2px
```

**Sources:** [src/converter/pytorch_converter.py:34-63](), [src/converter/pytorch_converter.py:78-109]()

## PyTorch Conversion Pipeline

### Node Processing and Type Classification

The `PyTorchConverter` class handles the transformation of JSON-based execution traces into protobuf format through several key stages:

```mermaid
graph TD
    subgraph "Node_Type_Classification"
        A["PyTorchNodeType.CPU_OP"]
        B["PyTorchNodeType.GPU_OP"] 
        C["PyTorchNodeType.LABEL"]
        D["PyTorchNodeType.METADATA"]
    end
    
    subgraph "Protobuf_Node_Types"
        E["COMP_NODE"]
        F["COMM_COLL_NODE"]
        G["COMM_SEND_NODE"]
        H["COMM_RECV_NODE"]
        I["METADATA_NODE"]
    end
    
    subgraph "Node_Processing_Methods"
        J["get_protobuf_node_type_from_json_node()"]
        K["get_collective_comm_type()"]
        L["convert_json_to_protobuf_node()"]
    end
    
    A --> E
    B --> F
    B --> G
    B --> H
    C --> E
    D --> I
    
    J --> E
    J --> F
    J --> G
    J --> H
    J --> I
    
    K --> F
    L --> E
    L --> F
    L --> G
    L --> H
    L --> I
```

**Sources:** [src/converter/pytorch_node.py:8-23](), [src/converter/pytorch_converter.py:329-365](), [src/converter/pytorch_converter.py:367-403]()

### Dependency Conversion Process

The system converts control dependencies from PyTorch traces into data dependencies required by simulators:

| Conversion Stage | Input | Output | Key Method |
|------------------|-------|--------|------------|
| Control Dependencies | `ctrl_deps` field from JSON | Initial protobuf nodes | `convert_json_to_protobuf_nodes()` |
| Data Dependencies | Control flow relationships | `data_deps` field in protobuf | `convert_ctrl_dep_to_data_dep()` |
| Inter-thread Dependencies | `inter_thread_dep` field | Cross-thread data dependencies | Handled in dependency conversion |
| Synchronization Dependencies | `sync_dep` field | Temporal ordering constraints | Validated with timestamp comparison |

**Sources:** [src/converter/pytorch_converter.py:405-492](), [src/converter/pytorch_converter.py:457-485]()

### Communication Node Handling

The converter handles various communication patterns and NCCL operations:

```mermaid
graph TD
    subgraph "Communication_Detection"
        A["ncclKernel"]
        B["ncclDevKernel"]
        C["ncclDevKernel_SendRecv"]
        D["record_param_comms"]
    end
    
    subgraph "Collective_Operations"
        E["ALL_REDUCE"]
        F["ALL_GATHER"]
        G["ALL_TO_ALL"]
        H["REDUCE_SCATTER"]
        I["BROADCAST"]
    end
    
    subgraph "Point_to_Point"
        J["COMM_SEND_NODE"]
        K["COMM_RECV_NODE"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
    
    C --> J
    C --> K
    C --> G
    
    D --> A
    D --> B
    D --> C
```

**Sources:** [src/converter/pytorch_converter.py:242-268](), [src/converter/pytorch_converter.py:342-364](), [src/converter/pytorch_converter.py:380-403]()

## Text Conversion Pipeline

The `TextConverter` handles ASTRA-sim compatible text format model descriptions. This converter creates synthetic execution traces based on model specifications.

**Sources:** [src/converter/converter.py:27-31](), [src/converter/converter.py:77-107]()

## Data Structures

### PyTorchNode Structure

The `PyTorchNode` class represents individual operations in the execution trace with comprehensive metadata:

| Field | Type | Purpose |
|-------|------|---------|
| `id` | int | Unique node identifier |
| `name` | str | Operation name |
| `parent` | int | Control dependency parent |
| `children` | List[PyTorchNode] | Child node references |
| `gpu_children` | List[PyTorchNode] | GPU-specific children |
| `exclusive_dur` | float | Operation duration |
| `inputs`/`outputs` | Dict | Tensor metadata |
| `stream` | int | CUDA stream identifier |
| `comm_size` | int | Communication data size |

**Sources:** [src/converter/pytorch_node.py:25-66](), [src/converter/pytorch_node.py:103-123]()

### PyTorchTensor Representation

The `PyTorchTensor` class encapsulates tensor metadata for communication size calculations:

```mermaid
graph LR
    subgraph "PyTorchTensor_Properties"
        A["tensor_id"]
        B["storage_id"]
        C["offset"]
        D["num_elem"]
        E["elem_bytes"]
    end
    
    subgraph "Computed_Values"
        F["comm_size = num_elem * elem_bytes"]
        G["is_valid()"]
        H["has_valid_storage_id()"]
    end
    
    D --> F
    E --> F
    B --> H
    A --> G
    B --> G
    C --> G
    D --> G
    E --> G
```

**Sources:** [src/converter/pytorch_tensor.py:4-16](), [src/converter/pytorch_tensor.py:71-89]()

## Key Algorithms

### Cycle Detection

The system implements depth-first search to ensure the resulting dependency graph is acyclic:

```mermaid
graph TD
    subgraph "Cycle_Detection_Algorithm"
        A["identify_cyclic_dependencies()"]
        B["DFS Traversal"]
        C["visited Set"]
        D["stack Set"]
        E["path List"]
    end
    
    subgraph "Validation_Results"
        F["DAG Validated"]
        G["Cycle Detected - Exception"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    
    C --> F
    D --> G
    E --> G
```

**Sources:** [src/converter/pytorch_converter.py:538-600](), [src/converter/pytorch_converter.py:555-588]()

### Dangling Node Removal

The converter removes nodes that have no dependencies or dependents to optimize simulation:

**Sources:** [src/converter/pytorch_converter.py:493-522](), [src/converter/pytorch_converter.py:507-515]()

### Simulation Validation

An optional simulation mode validates the converted traces by modeling execution timing and dependency resolution:

**Sources:** [src/converter/pytorch_converter.py:677-776](), [src/converter/pytorch_converter.py:695-714]()

---

# Page: Control to Data Dependency Conversion

# Control to Data Dependency Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/converter/pytorch_converter.py](src/converter/pytorch_converter.py)
- [src/converter/pytorch_node.py](src/converter/pytorch_node.py)
- [tests/converter/test_pytorch_converter.py](tests/converter/test_pytorch_converter.py)

</details>



## Purpose and Scope

This page documents the critical transformation performed by the `convert_ctrl_dep_to_data_dep` method in the PyTorchConverter, which converts control dependencies to data dependencies. This conversion is essential for preparing execution traces for simulation.

**Control dependencies** represent the caller-callee relationship in the execution trace (which function called which other functions), while **data dependencies** represent the actual execution order required by simulators. For information about the overall conversion workflow, see [Format Conversion System](#4.2). For details on how nodes are classified during this process, see [Node Type Classification](#4.2.2).

Sources: [src/converter/pytorch_converter.py:405-492]()

## Control vs Data Dependencies

In Chakra host execution traces collected from PyTorch, control dependencies reflect the call stack structure where a caller function becomes the parent and called functions become children. However, simulators require data dependencies that represent the actual execution sequence.

```mermaid
graph TB
    subgraph "Control Dependencies (Input)"
        direction TB
        A["Function A<br/>calls B and C"]
        B["Function B"]
        C["Function C"]
        A -->|ctrl_dep| B
        A -->|ctrl_dep| C
        
        Note1["Both B and C are children of A<br/>Order not specified"]
    end
    
    subgraph "Data Dependencies (Output)"
        direction TB
        D["Function A<br/>executes first"]
        E["Function B<br/>executes second"]
        F["Function C<br/>executes third"]
        D -->|data_dep| E
        E -->|data_dep| F
        
        Note2["Sequential execution order<br/>B must complete before C starts"]
    end
```

**Control Dependencies Characteristics:**
- Represent hierarchical caller-callee relationships
- Found in the `ctrl_deps` field (or `parent` field in older schemas)
- Multiple children at the same level have no inherent ordering
- Encoded based on function call structure

**Data Dependencies Characteristics:**
- Represent execution order constraints
- Stored in the `data_deps` field of ChakraNode protobuf messages
- Define which nodes must complete before others can execute
- Required by simulators to determine node readiness

Sources: [src/converter/pytorch_converter.py:411-431]()

## Conversion Algorithm Overview

The conversion uses a Depth-First Search (DFS) traversal starting from root nodes. The algorithm maintains state to track the last visited CPU and GPU nodes, ensuring proper execution ordering.

### High-Level Algorithm Flow

```mermaid
graph TD
    Start["Start from root node"] --> InitStack["Initialize:<br/>visited set<br/>stack with root<br/>tracking variables"]
    InitStack --> CheckStack{"Stack<br/>empty?"}
    CheckStack -->|No| PopNode["Pop current_node<br/>from stack"]
    CheckStack -->|Yes| End["End"]
    
    PopNode --> CheckVisited{"Node already<br/>visited?"}
    CheckVisited -->|Yes| CheckStack
    CheckVisited -->|No| MarkVisited["Mark node as visited<br/>Get corresponding PyTorchNode"]
    
    MarkVisited --> CheckType{"Node<br/>type?"}
    CheckType -->|GPU_OP| GPULogic["Add data_dep to last_visited_any<br/>Update last_visited_any = last_visited_non_gpu"]
    CheckType -->|CPU/Other| CPULogic["Add inter_thread_dep if present<br/>Add data_dep to last_visited_non_gpu<br/>Update both tracking variables"]
    
    GPULogic --> CheckSync{"Has<br/>sync_dep?"}
    CPULogic --> CheckSync
    
    CheckSync -->|Yes| AddSync["Validate timestamp<br/>Add sync dependencies"]
    CheckSync -->|No| PushChildren
    AddSync --> PushChildren["Push children to stack<br/>in reverse sorted order"]
    PushChildren --> CheckStack
```

### Key Data Structures

| Variable | Type | Purpose |
|----------|------|---------|
| `visited` | `Set[int]` | Track which node IDs have been processed |
| `stack` | `List[ChakraNode]` | DFS traversal stack |
| `last_visited_non_gpu` | `Optional[ChakraNode]` | Last CPU node processed |
| `last_visited_any` | `Optional[ChakraNode]` | Last node processed (CPU or GPU) |

Sources: [src/converter/pytorch_converter.py:432-492]()

## Node Processing Logic

The conversion handles CPU and GPU nodes differently to maintain correct execution semantics. CPU nodes form the backbone of execution order, while GPU nodes depend on their launching CPU operations.

### Node Type Handling

```mermaid
flowchart TD
    CurrentNode["Process current_node"] --> GetType["Get node_op_type<br/>from PyTorchNode"]
    
    GetType --> IsGPU{"node_op_type ==<br/>GPU_OP?"}
    
    IsGPU -->|Yes| CheckLastAny{"last_visited_any<br/>exists?"}
    CheckLastAny -->|Yes| AddGPUDep["Add data dependency:<br/>current_node.data_deps.append(last_visited_any.id)"]
    CheckLastAny -->|No| UpdateGPU["Update:<br/>last_visited_any = last_visited_non_gpu"]
    AddGPUDep --> UpdateGPU
    
    IsGPU -->|No| CheckInterThread{"Has<br/>inter_thread_dep?"}
    CheckInterThread -->|Yes| AddInterThread["Add data dependency:<br/>current_node.data_deps.append(inter_thread_dep)"]
    CheckInterThread -->|No| CheckLastNonGPU
    AddInterThread --> CheckLastNonGPU{"last_visited_non_gpu<br/>exists?"}
    
    CheckLastNonGPU -->|Yes| AddCPUDep["Add data dependency:<br/>current_node.data_deps.append(last_visited_non_gpu.id)"]
    CheckLastNonGPU -->|No| UpdateCPU["Update:<br/>last_visited_non_gpu = current_node<br/>last_visited_any = current_node"]
    AddCPUDep --> UpdateCPU
    
    UpdateGPU --> ProcessSync["Process sync_dep<br/>and children"]
    UpdateCPU --> ProcessSync
```

### GPU Node Handling

GPU nodes represent device operations (kernels) that are launched from CPU code. They depend on the last visited node (either CPU or GPU) to maintain sequential execution order:

```python
if node_op_type == PyTorchNodeType.GPU_OP:
    if last_visited_any and last_visited_any.id not in current_node.data_deps:
        current_node.data_deps.append(last_visited_any.id)
    last_visited_any = last_visited_non_gpu
```

This ensures:
- GPU operations depend on their CPU launcher (indirectly through `last_visited_any`)
- Sequential GPU operations on the same stream are properly ordered
- The next CPU operation will depend on the last CPU operation (not the GPU operation)

### CPU Node Handling

CPU nodes form the primary execution sequence. Each CPU node depends on:
1. The previous CPU node (`last_visited_non_gpu`)
2. Any inter-thread dependencies (`inter_thread_dep`)
3. Any synchronization dependencies (`sync_dep`)

```python
else:  # CPU or other node type
    if json_node.inter_thread_dep:
        dep_id = json_node.inter_thread_dep
        if dep_id not in current_node.data_deps:
            current_node.data_deps.append(dep_id)
    
    if last_visited_non_gpu and last_visited_non_gpu.id not in current_node.data_deps:
        current_node.data_deps.append(last_visited_non_gpu.id)
    
    last_visited_non_gpu = current_node
    last_visited_any = current_node
```

Sources: [src/converter/pytorch_converter.py:447-472]()

## Inter-Thread and Synchronization Dependencies

Beyond the basic sequential dependencies, the converter also handles cross-thread and synchronization dependencies to capture the full execution constraints.

### Inter-Thread Dependencies

Inter-thread dependencies represent data flow between different execution threads. These are captured during trace collection and encoded in the `inter_thread_dep` field of PyTorchNode objects:

```mermaid
graph LR
    subgraph "Thread 1"
        T1N1["Node A<br/>(Thread 1)"]
        T1N2["Node B<br/>(Thread 1)"]
    end
    
    subgraph "Thread 2"
        T2N1["Node C<br/>(Thread 2)"]
        T2N2["Node D<br/>(Thread 2)"]
    end
    
    T1N1 --> T1N2
    T2N1 --> T2N2
    T1N1 -.->|inter_thread_dep| T2N2
    
    Note["Node D depends on Node A<br/>across thread boundary"]
```

The conversion adds these dependencies to ensure proper cross-thread ordering:

```python
if json_node.inter_thread_dep:
    dep_id = json_node.inter_thread_dep
    if dep_id not in current_node.data_deps:
        current_node.data_deps.append(dep_id)
```

### Synchronization Dependencies

Synchronization dependencies are derived from GPU synchronization operations (e.g., `cudaStreamSynchronize`, `cudaDeviceSynchronize`) and are identified by the HTA (Holistic Trace Analysis) library during trace linking (see [Dependency Resolution](#4.1.2)).

The converter validates and adds these dependencies with timestamp checking to eliminate false positives:

```python
if json_node.sync_dep:
    for sync_dep in json_node.sync_dep:
        if sync_dep not in current_node.data_deps:
            # Validate: prior node must start before current node
            prior_node = protobuf_node_map.get(sync_dep)
            if prior_node is not None and prior_node.start_time_micros < current_node.start_time_micros:
                current_node.data_deps.append(sync_dep)
```

The timestamp validation (`prior_node.start_time_micros < current_node.start_time_micros`) prevents adding synchronization dependencies that would violate causality, which can occur due to bugs in HTA's dependency detection.

Sources: [src/converter/pytorch_converter.py:457-485]()

## Traversal Order and Child Processing

The DFS traversal processes children in a specific order to ensure deterministic conversion results and maintain the semantics of the original execution trace.

### Child Node Processing

After processing a node and adding its dependencies, the converter pushes its children onto the stack for future processing:

```python
# Add children to the stack
children_chakra_ids = [child.id for child in json_node.children]
for child_chakra_id in sorted(children_chakra_ids, reverse=True):
    child_chakra_node = protobuf_node_map.get(child_chakra_id)
    if child_chakra_node and child_chakra_node.id not in visited:
        stack.append(child_chakra_node)
```

**Key aspects:**
- Children are sorted by ID in **reverse order** before being pushed onto the stack
- This ensures that when popping from the stack, children are processed in ascending ID order
- Node IDs are assigned sequentially during trace collection, so lower IDs indicate earlier execution
- The reverse sort ensures LIFO (Last In, First Out) stack behavior produces FIFO (First In, First Out) processing

### Traversal Example

```mermaid
graph TD
    Start["Root Node<br/>ID: 1"] --> Child1["Child A<br/>ID: 2"]
    Start --> Child2["Child B<br/>ID: 5"]
    Child1 --> GrandChild1["Child C<br/>ID: 3"]
    Child1 --> GrandChild2["Child D<br/>ID: 4"]
    Child2 --> GrandChild3["Child E<br/>ID: 6"]
    
    Note["Visit order: 1, 2, 3, 4, 5, 6<br/>Stack operations:<br/>1. Push [5, 2] (reverse sorted)<br/>2. Pop 2, Push [4, 3]<br/>3. Pop 3<br/>4. Pop 4<br/>5. Pop 5, Push [6]<br/>6. Pop 6"]
```

This traversal order ensures:
- Nodes are processed in execution order (ascending ID)
- Dependencies are added before dependent nodes are processed
- The resulting DAG (Directed Acyclic Graph) maintains execution semantics

Sources: [src/converter/pytorch_converter.py:486-491](), [src/converter/pytorch_converter.py:417-419]()

## Method Signature and Entry Point

The `convert_ctrl_dep_to_data_dep` method is invoked from the main `convert` method for each root node in the execution trace:

```python
def convert_ctrl_dep_to_data_dep(
    self,
    json_node_map: Dict[int, PyTorchNode],
    protobuf_node_map: Dict[int, ChakraNode],
    chakra_node: ChakraNode,
) -> None:
```

**Parameters:**
- `json_node_map`: Dictionary mapping node IDs to PyTorchNode objects (contains original trace data including children, inter-thread dependencies)
- `protobuf_node_map`: Dictionary mapping node IDs to ChakraNode protobuf objects (output format where data dependencies are added)
- `chakra_node`: The root ChakraNode to start the DFS traversal from

**Invocation in main conversion flow:**

```python
root_node_list = [node for node in protobuf_node_map.values() if self.is_root_node(node.name)]
for root_node in root_node_list:
    self.convert_ctrl_dep_to_data_dep(json_node_map, protobuf_node_map, root_node)
```

Root nodes are identified by name patterns:
- `[pytorch|profiler|execution_graph|thread]`
- `[pytorch|profiler|execution_trace|thread]`

Multiple root nodes may exist in a trace, representing different execution threads. The conversion is performed independently for each root's subgraph.

Sources: [src/converter/pytorch_converter.py:405-410](), [src/converter/pytorch_converter.py:49-51](), [src/converter/pytorch_converter.py:162-184]()

## Integration with Overall Conversion Pipeline

The control-to-data dependency conversion is one step in the larger PyTorchConverter pipeline:

```mermaid
graph TD
    Load["load_json_execution_traces<br/>Read input JSON file"] --> Parse["parse_json_trace<br/>Create PyTorchNode objects"]
    Parse --> Convert["convert_json_to_protobuf_nodes<br/>Create ChakraNode objects<br/>Copy attributes"]
    Convert --> FindRoots["Identify root nodes<br/>is_root_node check"]
    FindRoots --> CtrlToDep["convert_ctrl_dep_to_data_dep<br/>FOR EACH root node<br/>(THIS MODULE)"]
    CtrlToDep --> RemoveDangling["remove_dangling_nodes<br/>Remove isolated nodes"]
    RemoveDangling --> UpdateMap["update_parent_to_children_map<br/>Build reverse dependency map"]
    UpdateMap --> CheckCycles["identify_cyclic_dependencies<br/>Validate DAG property"]
    CheckCycles --> Write["write_protobuf_execution_trace<br/>Output .et file"]
    Write --> OptSimulate["simulate_execution<br/>(optional validation)"]
```

**Position in pipeline:**
1. **Before**: Protobuf nodes are created with basic attributes but only have control dependencies
2. **During**: This method adds data dependencies based on execution order
3. **After**: The graph is validated (cycles check) and optionally simulated to verify correctness

The conversion must complete successfully for the trace to be usable by simulators. Any cyclic dependencies introduced during conversion would cause the subsequent validation to fail.

Sources: [src/converter/pytorch_converter.py:34-62]()

---

# Page: Node Type Classification

# Node Type Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/converter/pytorch_converter.py](src/converter/pytorch_converter.py)
- [src/converter/pytorch_node.py](src/converter/pytorch_node.py)
- [tests/converter/test_pytorch_converter.py](tests/converter/test_pytorch_converter.py)

</details>



This document describes how the PyTorchConverter classifies nodes from PyTorch execution traces into appropriate Chakra protobuf node types. The classification process determines whether a node represents computation, collective communication, point-to-point communication, or metadata based on node names and attributes.

For information about the overall conversion process, see [Format Conversion System](#4.2). For details on dependency transformation, see [Control to Data Dependency Conversion](#4.2.1).

## Overview

Node type classification is a critical step in the conversion pipeline that maps PyTorch nodes to one of five protobuf node types defined in the Chakra schema. This classification directly impacts how simulators interpret and execute the nodes.

| Protobuf Node Type | Purpose | Example Operations |
|-------------------|---------|-------------------|
| `COMP_NODE` | General computation operations | MatMul, Convolution, Activation functions |
| `COMM_COLL_NODE` | Collective communication | AllReduce, AllGather, ReduceScatter |
| `COMM_SEND_NODE` | Point-to-point send | NCCL Send |
| `COMM_RECV_NODE` | Point-to-point receive | NCCL Recv |
| `METADATA_NODE` | Process group initialization | process_group:init |

Sources: [src/converter/pytorch_converter.py:5-17](), [schema/protobuf/et_def.proto]()

## Classification Flow

The classification process follows a decision tree based on node characteristics:

```mermaid
graph TD
    Start["PyTorchNode from JSON trace"]
    
    CheckMetadata{"is_metadata_op()"}
    ReturnMetadata["Return METADATA_NODE"]
    
    CheckGPU{"is_gpu_op()"}
    
    CheckSendRecv{"name contains<br/>'ncclDevKernel_SendRecv'"}
    
    CheckParent["Get parent node"]
    DetermineKeyword["Determine keyword from<br/>parent or grandparent"]
    
    CheckSend{"keyword contains<br/>'send'"}
    ReturnSend["Return COMM_SEND_NODE"]
    
    CheckRecv{"keyword contains<br/>'recv'"}
    ReturnRecv["Return COMM_RECV_NODE"]
    
    CheckAllToAll{"keyword contains<br/>'nccl:all_to_all'"}
    ReturnCollSR["Return COMM_COLL_NODE<br/>(all_to_all special case)"]
    
    CheckNCCL{"name contains<br/>'ncclKernel' or<br/>'ncclDevKernel'"}
    ReturnColl["Return COMM_COLL_NODE"]
    
    ReturnComp["Return COMP_NODE"]
    
    Start --> CheckMetadata
    CheckMetadata -->|Yes| ReturnMetadata
    CheckMetadata -->|No| CheckGPU
    
    CheckGPU -->|Yes| CheckSendRecv
    CheckGPU -->|No| ReturnComp
    
    CheckSendRecv -->|Yes| CheckParent
    CheckSendRecv -->|No| CheckNCCL
    
    CheckParent --> DetermineKeyword
    DetermineKeyword --> CheckSend
    
    CheckSend -->|Yes| ReturnSend
    CheckSend -->|No| CheckRecv
    
    CheckRecv -->|Yes| ReturnRecv
    CheckRecv -->|No| CheckAllToAll
    
    CheckAllToAll -->|Yes| ReturnCollSR
    CheckAllToAll -->|No| ReturnComp
    
    CheckNCCL -->|Yes| ReturnColl
    CheckNCCL -->|No| ReturnComp
```

Sources: [src/converter/pytorch_converter.py:329-365]()

## Primary Classification Logic

The `get_protobuf_node_type_from_json_node()` method implements the classification logic:

### Metadata Node Detection

Metadata nodes represent initialization operations like process group setup. These are identified by checking the node name:

```python
if json_node.is_metadata_op():
    return METADATA_NODE
```

The `is_metadata_op()` method in `PyTorchNode` checks for the presence of `"process_group:init"` in the node name.

Sources: [src/converter/pytorch_converter.py:342-343](), [src/converter/pytorch_node.py:140-147]()

### GPU Operation Classification

GPU operations require more complex classification to distinguish between computation and communication:

```mermaid
graph TB
    GPUNode["GPU Node"]
    
    CheckSendRecv{"name ==<br/>'ncclDevKernel_SendRecv'"}
    
    ParentAnalysis["Analyze Parent Node"]
    
    CheckRecordParam{"parent.name ==<br/>'record_param_comms'"}
    
    UseParent["keyword = parent.name"]
    UseGrandparent["keyword = grandparent.name"]
    
    CopyPGName["Copy pg_name from<br/>record_param_comms parent"]
    
    KeywordCheck{"Keyword Analysis"}
    
    SendNode["COMM_SEND_NODE"]
    RecvNode["COMM_RECV_NODE"]
    AllToAllNode["COMM_COLL_NODE<br/>(all_to_all)"]
    
    CheckNCCL{"name contains<br/>'ncclKernel' or<br/>'ncclDevKernel'"}
    
    CollNode["COMM_COLL_NODE"]
    CompNode["COMP_NODE"]
    
    GPUNode --> CheckSendRecv
    CheckSendRecv -->|Yes| ParentAnalysis
    CheckSendRecv -->|No| CheckNCCL
    
    ParentAnalysis --> CheckRecordParam
    
    CheckRecordParam -->|Yes| UseGrandparent
    CheckRecordParam -->|No| UseParent
    
    UseGrandparent --> CopyPGName
    CopyPGName --> KeywordCheck
    UseParent --> KeywordCheck
    
    KeywordCheck -->|"'send' in keyword"| SendNode
    KeywordCheck -->|"'recv' in keyword"| RecvNode
    KeywordCheck -->|"'nccl:all_to_all' in keyword"| AllToAllNode
    
    CheckNCCL -->|Yes| CollNode
    CheckNCCL -->|No| CompNode
```

Sources: [src/converter/pytorch_converter.py:344-365]()

### SendRecv Special Case

NCCL's point-to-point operations use the kernel name `ncclDevKernel_SendRecv` for both send and receive. The converter distinguishes between them by examining the parent node hierarchy:

1. **Direct Parent Check**: If the parent node's name is not `record_param_comms`, use the parent's name as the keyword
2. **Grandparent Check**: If the parent is `record_param_comms`, use the grandparent's name as the keyword
3. **Keyword Matching**: Look for `"send"` or `"recv"` in the keyword
4. **Process Group Propagation**: Copy `pg_name` from `record_param_comms` parent if available

This logic handles the PyTorch tracing structure where communication operators have intermediate metadata nodes.

Sources: [src/converter/pytorch_converter.py:345-357]()

### NCCL All-to-All Handling

NCCL implements all-to-all collective communication using point-to-point communications internally. The converter detects this pattern:

```python
if "nccl:all_to_all" in keyword:
    return COMM_COLL_NODE
```

This ensures that all-to-all operations are classified as collective communication nodes despite using SendRecv kernels.

Sources: [src/converter/pytorch_converter.py:358-362](), [src/converter/pytorch_converter.py:392-394]()

## Collective Communication Type Mapping

For nodes classified as `COMM_COLL_NODE`, the converter determines the specific collective type using `get_collective_comm_type()`:

```mermaid
graph LR
    NodeName["Node Name String"]
    
    Normalize["Normalize:<br/>remove underscores,<br/>hyphens, lowercase"]
    
    CheckAllReduce{"'allreduce' in<br/>normalized"}
    CheckAllToAll{"'alltoall' in<br/>normalized"}
    CheckAllGather{"'allgather' in<br/>normalized"}
    CheckReduceScatter{"'reducescatter' in<br/>normalized"}
    CheckBroadcast{"'broadcast' in<br/>normalized"}
    CheckSendRecv{"'ncclDevKernel_SendRecv'<br/>in original"}
    
    AllReduce["ALL_REDUCE"]
    AllToAll["ALL_TO_ALL"]
    AllGather["ALL_GATHER"]
    ReduceScatter["REDUCE_SCATTER"]
    Broadcast["BROADCAST"]
    AllToAllSR["ALL_TO_ALL<br/>(SendRecv variant)"]
    
    Error["ValueError:<br/>Unrecognized type"]
    
    NodeName --> Normalize
    Normalize --> CheckAllReduce
    
    CheckAllReduce -->|Yes| AllReduce
    CheckAllReduce -->|No| CheckAllToAll
    
    CheckAllToAll -->|Yes| AllToAll
    CheckAllToAll -->|No| CheckAllGather
    
    CheckAllGather -->|Yes| AllGather
    CheckAllGather -->|No| CheckReduceScatter
    
    CheckReduceScatter -->|Yes| ReduceScatter
    CheckReduceScatter -->|No| CheckBroadcast
    
    CheckBroadcast -->|Yes| Broadcast
    CheckBroadcast -->|No| CheckSendRecv
    
    CheckSendRecv -->|Yes| AllToAllSR
    CheckSendRecv -->|No| Error
```

### Supported Collective Types

The mapping table used by the converter:

| Normalized Keyword | Protobuf Enum | Description |
|-------------------|---------------|-------------|
| `allreduce` | `ALL_REDUCE` | Reduction operation across all ranks |
| `alltoall` | `ALL_TO_ALL` | Each rank sends unique data to every rank |
| `allgather` | `ALL_GATHER` | Gather data from all ranks to all ranks |
| `reducescatter` | `REDUCE_SCATTER` | Reduce and scatter results across ranks |
| `broadcast` | `BROADCAST` | Broadcast data from one rank to all |

Sources: [src/converter/pytorch_converter.py:367-403]()

### Name Normalization

The converter normalizes node names before matching by:
1. Removing underscores (`_`)
2. Removing hyphens (`-`)
3. Converting to lowercase

This allows matching variations like `"all_reduce"`, `"all-reduce"`, and `"AllReduce"` to the same type.

Sources: [src/converter/pytorch_converter.py:388-391]()

## Attribute Assignment by Type

After classification, the converter adds type-specific attributes to the protobuf node:

### Collective Communication Attributes

For `COMM_COLL_NODE`, three attributes are added:

```python
ChakraAttr(name="comm_type", int64_val=collective_comm_type)
ChakraAttr(name="comm_size", int64_val=pytorch_gpu_node.comm_size)
ChakraAttr(name="pg_name", string_val=pytorch_gpu_node.pg_name)  # if present
```

The `comm_size` is calculated by the `PyTorchNode.comm_size` property, which iterates through input tensors and sums their byte sizes.

Sources: [src/converter/pytorch_converter.py:242-254](), [src/converter/pytorch_node.py:212-232]()

### Point-to-Point Communication Attributes

For `COMM_SEND_NODE` and `COMM_RECV_NODE`, two attributes are added:

```python
ChakraAttr(name="comm_size", int64_val=pytorch_gpu_node.comm_size)
ChakraAttr(name="pg_name", string_val=pytorch_gpu_node.pg_name)  # if present
```

Sources: [src/converter/pytorch_converter.py:256-266]()

### Common Attributes

All node types receive a standard set of attributes regardless of classification:

| Attribute | Type | Source | Purpose |
|-----------|------|--------|---------|
| `rf_id` | int64 | JSON node | Runtime framework ID |
| `fw_parent` | int64 | JSON node | Framework parent ID |
| `seq_id` | int64 | JSON node | Sequence ID |
| `scope` | int64 | JSON node | Scope identifier |
| `tid` | int64 | JSON node | Thread ID |
| `fw_tid` | int64 | JSON node | Framework thread ID |
| `op_schema` | string | JSON node | Operator schema |
| `is_cpu_op` | bool | Derived | Whether node is CPU operation |
| `stream` | int64 | JSON node (optional) | GPU stream ID |

Sources: [src/converter/pytorch_converter.py:312-326]()

## Classification in Context

The classification process integrates with the broader conversion pipeline:

```mermaid
sequenceDiagram
    participant JNM as "json_node_map<br/>(PyTorchNode)"
    participant Converter as "PyTorchConverter"
    participant PNM as "protobuf_node_map<br/>(ChakraNode)"
    
    Note over JNM,PNM: For each JSON node
    
    JNM->>Converter: convert_json_to_protobuf_node()
    
    Converter->>Converter: get_protobuf_node_type_from_json_node()
    Note over Converter: Apply classification logic
    
    alt Metadata Node
        Converter->>Converter: type = METADATA_NODE
    else GPU Communication
        Converter->>Converter: Analyze parent hierarchy
        Converter->>Converter: type = COMM_COLL_NODE/SEND/RECV
    else GPU Computation
        Converter->>Converter: type = COMP_NODE
    else CPU Operation
        Converter->>Converter: type = COMP_NODE
    end
    
    Converter->>Converter: Create ChakraNode with type
    
    alt type == COMM_COLL_NODE
        Converter->>Converter: get_collective_comm_type()
        Converter->>Converter: Add comm_type, comm_size, pg_name
    else type in [COMM_SEND_NODE, COMM_RECV_NODE]
        Converter->>Converter: Add comm_size, pg_name
    end
    
    Converter->>Converter: Add common attributes
    
    Converter->>PNM: Store ChakraNode
```

Sources: [src/converter/pytorch_converter.py:215-268](), [src/converter/pytorch_converter.py:270-327]()

## Special Considerations

### Record Param Comms Nodes

The `record_param_comms` operator is a metadata operator inserted by PyTorch profiling that sits between CPU launcher operators and actual GPU communication operators. The converter handles this by:

1. Skipping over `record_param_comms` when determining the operation type
2. Using the grandparent node's name for classification
3. Propagating process group names through the hierarchy

Sources: [src/converter/pytorch_converter.py:347-353](), [src/converter/pytorch_node.py:194-207]()

### NCCL Node Registration

During parent-child relationship establishment, NCCL nodes are registered with their parent CPU operators:

```python
if json_node.is_nccl_op():
    parent_node.nccl_node = json_node
```

This allows the converter to easily locate the actual GPU communication operator when processing the CPU launcher.

Sources: [src/converter/pytorch_node.py:203-213](), [src/converter/pytorch_converter.py:209-213]()

### Error Handling

If a node name doesn't match any known collective communication pattern, the converter raises a descriptive `ValueError` with suggestions for updating the mapping:

```python
raise ValueError(
    f"The name '{name}' does not correspond to a recognized collective communication type. "
    "The converter determines collective communication types based on the node name of a GPU operator. "
    f"However, it failed to identify the type for '{name}'. "
    "If this is a valid collective communication type, please update the converter code to include "
    "the appropriate mapping in comm_type_mapping."
)
```

Sources: [src/converter/pytorch_converter.py:396-403]()

## Testing

The classification logic is tested through parametrized unit tests that verify correct type assignment:

```python
@pytest.mark.parametrize(
    "pytorch_node_data, expected_type",
    [
        ({"name": "process_group:init", "is_gpu_op": False, "is_metadata_op": True}, METADATA_NODE),
        ({"name": "ncclKernel", "is_gpu_op": True, "is_metadata_op": False}, COMM_COLL_NODE),
        ({"name": "ncclDevKernel", "is_gpu_op": True, "is_metadata_op": False}, COMM_COLL_NODE),
        ({"name": "c10d::all_reduce", "is_gpu_op": True, "is_metadata_op": False}, COMP_NODE),
        ({"name": "other_op", "is_gpu_op": False, "is_metadata_op": False}, COMP_NODE),
    ],
)
def test_get_protobuf_node_type_from_json_node(pytorch_node_data, expected_type):
    ...
```

Sources: [tests/converter/test_pytorch_converter.py:168-200](), [tests/converter/test_pytorch_converter.py:203-216]()

---

# Page: Simulation and Validation

# Simulation and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/converter/pytorch_converter.py](src/converter/pytorch_converter.py)
- [src/converter/pytorch_node.py](src/converter/pytorch_node.py)
- [tests/converter/test_pytorch_converter.py](tests/converter/test_pytorch_converter.py)

</details>



This page explains the optional simulation mode in the PyTorch Converter that validates converted execution traces by simulating their execution in dependency order. This validation ensures that the dependency conversion process (see [4.2.1](#4.2.1)) produces correct, executable traces before they are fed to actual simulators.

For information about the broader conversion process, see [Format Conversion System](#4.2). For details on how the converted traces are consumed by simulators, see [C++ Execution Trace Feeder](#4.3).

---

## Overview and Purpose

The simulation mode is an optional validation step invoked via the `simulate` flag in the `PyTorchConverter.convert()` method. When enabled, it performs a simplified execution simulation to verify that:

1. All data dependencies are correctly resolved
2. Nodes can execute in a valid topological order
3. No deadlocks or impossible execution sequences exist
4. CPU and GPU node scheduling follows expected patterns

This validation catches errors introduced during control-to-data dependency conversion before the traces reach production simulators like ASTRA-sim.

**Sources:** [src/converter/pytorch_converter.py:34-62]()

---

## Simulation Architecture

The simulation uses a discrete event simulation model with a global clock measured in microseconds. It maintains separate execution contexts for CPU and GPU operations, with GPU operations further separated by stream IDs.

```mermaid
graph TB
    subgraph "Input Data Structures"
        JNM["json_node_map<br/>Dict[int, PyTorchNode]"]
        PNM["protobuf_node_map<br/>Dict[int, ChakraNode]"]
        PCM["parent_to_children_map<br/>Dict[int, List[int]]"]
    end
    
    subgraph "Simulation State"
        Clock["current_time: int<br/>(microseconds)"]
        ReadyCPU["ready_cpu_nodes<br/>List[Tuple[int, ChakraNode]]"]
        ReadyGPU["ready_gpu_nodes<br/>List[Tuple[int, ChakraNode]]"]
        CurrentCPU["current_cpu_node<br/>Optional[Tuple[int, int]]"]
        CurrentGPU["current_gpu_nodes<br/>Dict[stream_id, Tuple[int, int]]"]
        Issued["issued_nodes<br/>Set[int]"]
    end
    
    subgraph "Execution Loop"
        CheckReady["Check Ready Nodes"]
        IssueCPU["Issue CPU Node"]
        IssueGPU["Issue GPU Node(s)"]
        AdvanceClock["Advance Clock"]
        CheckComplete["Check Completions"]
        UpdateDeps["Update Dependencies"]
    end
    
    JNM --> CheckReady
    PNM --> CheckReady
    PCM --> UpdateDeps
    
    CheckReady --> IssueCPU
    CheckReady --> IssueGPU
    IssueCPU --> AdvanceClock
    IssueGPU --> AdvanceClock
    AdvanceClock --> CheckComplete
    CheckComplete --> UpdateDeps
    UpdateDeps --> CheckReady
    
    ReadyCPU -.-> IssueCPU
    ReadyGPU -.-> IssueGPU
    IssueCPU --> CurrentCPU
    IssueGPU --> CurrentGPU
    CheckComplete --> CurrentCPU
    CheckComplete --> CurrentGPU
    UpdateDeps --> Issued
```

**Simulation State Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `current_time` | `int` | Global simulation clock in microseconds |
| `ready_cpu_nodes` | `List[Tuple[int, ChakraNode]]` | CPU nodes with all dependencies satisfied |
| `ready_gpu_nodes` | `List[Tuple[int, ChakraNode]]` | GPU nodes with all dependencies satisfied |
| `current_cpu_node` | `Optional[Tuple[int, int]]` | Currently executing CPU node (ID, start time) |
| `current_gpu_nodes` | `Dict[int, Tuple[int, int]]` | Currently executing GPU nodes per stream |
| `issued_nodes` | `Set[int]` | Nodes issued in current time step |

**Sources:** [src/converter/pytorch_converter.py:677-714]()

---

## Node Initialization and Queuing

At simulation start, the system identifies all root nodes (nodes with no data dependencies) and separates them into CPU and GPU queues based on their operation type.

```mermaid
flowchart TD
    Start["simulate_execution()<br/>Line 677"]
    
    InitQueues["Initialize Queues<br/>Lines 696-707"]
    
    FindReady["Find Root Nodes<br/>protobuf_node.data_deps == []"]
    
    CheckType{"is_gpu_op()?"}
    
    AddCPU["Add to ready_cpu_nodes"]
    AddGPU["Add to ready_gpu_nodes"]
    
    SortQueues["Sort by Node ID<br/>Lines 706-707"]
    
    MainLoop["Enter Main Loop<br/>Line 715"]
    
    Start --> InitQueues
    InitQueues --> FindReady
    FindReady --> CheckType
    CheckType -->|False| AddCPU
    CheckType -->|True| AddGPU
    AddCPU --> SortQueues
    AddGPU --> SortQueues
    SortQueues --> MainLoop
```

The initialization logic creates two separate queues:

```python
# Lines 696-705
ready_cpu_nodes = [
    (node_id, protobuf_node_map[node_id])
    for node_id in protobuf_node_map
    if not protobuf_node_map[node_id].data_deps and not json_node_map[node_id].is_gpu_op()
]
ready_gpu_nodes = [
    (node_id, protobuf_node_map[node_id])
    for node_id in protobuf_node_map
    if not protobuf_node_map[node_id].data_deps and json_node_map[node_id].is_gpu_op()
]
```

Nodes are sorted by ID to ensure deterministic execution order when multiple nodes become ready simultaneously.

**Sources:** [src/converter/pytorch_converter.py:696-707]()

---

## Execution Model

### CPU Node Execution

The simulator models a single-threaded CPU execution context. Only one CPU node can execute at a time. When the CPU is idle and ready CPU nodes are available, the next node is issued.

```mermaid
sequenceDiagram
    participant Loop as Main Loop
    participant ReadyQueue as ready_cpu_nodes
    participant Current as current_cpu_node
    participant Clock as current_time
    
    Loop->>Current: Check if idle
    alt CPU is idle
        Current-->>Loop: None (idle)
        Loop->>ReadyQueue: Pop first node
        ReadyQueue-->>Loop: (node_id, node)
        Loop->>Current: Set (node_id, current_time)
        Loop->>Loop: Add to issued_nodes
        Note over Loop: Log: "Issuing CPU Node ID X at Tus"
    end
    
    Loop->>Clock: Increment time
    Clock-->>Loop: current_time + 1
    
    Loop->>Current: Check completion
    alt Duration elapsed
        Note over Loop: current_time - start_time >= duration
        Loop->>Current: Set to None
        Note over Loop: Log: "CPU Node ID X completed"
    end
```

**CPU Issuance Logic:**

| Condition | Action |
|-----------|--------|
| `ready_cpu_nodes` not empty AND `current_cpu_node` is `None` | Pop node, record start time, add to `issued_nodes` |
| Node duration elapsed | Set `current_cpu_node` to `None` |

**Sources:** [src/converter/pytorch_converter.py:716-749]()

### GPU Node Execution

GPU nodes execute on separate streams, allowing multiple GPU operations to run concurrently. Each stream can execute one node at a time, modeling the behavior of CUDA streams.

```mermaid
graph TB
    subgraph "GPU Stream Model"
        ReadyGPU["ready_gpu_nodes<br/>Global Queue"]
        
        subgraph "Stream 0"
            S0Node["Current Node<br/>(node_id, start_time)"]
        end
        
        subgraph "Stream 1"
            S1Node["Current Node<br/>(node_id, start_time)"]
        end
        
        subgraph "Stream N"
            SNNode["Current Node<br/>(node_id, start_time)"]
        end
    end
    
    subgraph "Stream Assignment"
        GetStream["json_node.stream<br/>from Kineto trace"]
        CheckAvail["Stream Available?"]
    end
    
    ReadyGPU --> GetStream
    GetStream --> CheckAvail
    CheckAvail -->|"Yes"| S0Node
    CheckAvail -->|"Yes"| S1Node
    CheckAvail -->|"Yes"| SNNode
```

The GPU execution logic iterates through all ready GPU nodes and issues any node whose stream is currently idle:

```python
# Lines 726-738
if ready_gpu_nodes:
    for gpu_node_id, gpu_node in ready_gpu_nodes[:]:
        json_node = json_node_map[gpu_node_id]
        stream_id = json_node.stream
        if stream_id not in current_gpu_nodes:
            ready_gpu_nodes.remove((gpu_node_id, gpu_node))
            current_gpu_nodes[stream_id] = (gpu_node_id, current_time)
            issued_nodes.add(gpu_node_id)
            # Log issuance
```

**Sources:** [src/converter/pytorch_converter.py:726-761]()

---

## Dependency Resolution and Node Readiness

After each time step, the simulator checks completed nodes and updates their children's dependency lists. When a node's dependency list becomes empty, it moves to the ready queue.

```mermaid
flowchart TD
    Start["For each issued_node"]
    
    GetChildren["Get children from<br/>parent_to_children_map"]
    
    ForEachChild["For each child_id"]
    
    GetChild["Get child_node from<br/>protobuf_node_map"]
    
    RemoveDep["Remove node_id from<br/>child_node.data_deps"]
    
    CheckEmpty{"data_deps<br/>empty?"}
    
    CheckType{"is_gpu_op()?"}
    
    AddCPU["Append to<br/>ready_cpu_nodes"]
    
    AddGPU["Append to<br/>ready_gpu_nodes"]
    
    ClearIssued["Clear issued_nodes set"]
    
    Start --> GetChildren
    GetChildren --> ForEachChild
    ForEachChild --> GetChild
    GetChild --> RemoveDep
    RemoveDep --> CheckEmpty
    CheckEmpty -->|Yes| CheckType
    CheckEmpty -->|No| ForEachChild
    CheckType -->|False| AddCPU
    CheckType -->|True| AddGPU
    AddCPU --> ForEachChild
    AddGPU --> ForEachChild
    ForEachChild --> ClearIssued
```

The dependency update logic is crucial for simulation correctness:

```python
# Lines 763-773
for node_id in list(issued_nodes):
    children_ids = parent_to_children_map.get(node_id, [])
    for child_id in children_ids:
        child_node = protobuf_node_map[child_id]
        child_node.data_deps.remove(node_id)  # Remove completed dependency
        if not child_node.data_deps:  # All dependencies satisfied
            if not json_node_map[child_id].is_gpu_op():
                ready_cpu_nodes.append((child_id, child_node))
            else:
                ready_gpu_nodes.append((child_id, child_node))
```

**Important Note:** The simulation modifies `data_deps` in place. This is acceptable because simulation is the final step after trace writing.

**Sources:** [src/converter/pytorch_converter.py:763-774]()

---

## Timing and Duration Model

The simulation uses a simplified timing model where:

1. Time advances in 1-microsecond increments
2. Node durations are specified in `duration_micros` field
3. Completion is checked by comparing elapsed time against duration

```mermaid
stateDiagram-v2
    [*] --> Issued: Issue Node at T_start
    Issued --> Executing: duration_micros > 0
    Executing --> Executing: T_current - T_start < duration_micros
    Executing --> Completed: T_current - T_start >= duration_micros
    Completed --> [*]
    
    note right of Issued
        Record (node_id, T_start)
    end note
    
    note right of Executing
        Check every time step:
        current_time - start_time
    end note
    
    note right of Completed
        Remove from current_*_node(s)
        Update children dependencies
    end note
```

**Completion Check Examples:**

| Node Type | Start Time | Duration | Current Time | Status |
|-----------|-----------|----------|--------------|--------|
| CPU Node | 1000 | 50 | 1049 | Executing |
| CPU Node | 1000 | 50 | 1050 | Completed |
| GPU Stream 0 | 2000 | 100 | 2099 | Executing |
| GPU Stream 1 | 2000 | 80 | 2080 | Completed |

**Sources:** [src/converter/pytorch_converter.py:742-761]()

---

## Main Simulation Loop

The simulation continues until all queues are empty and no nodes are executing. The loop structure ensures that:

1. All ready nodes get a chance to be issued
2. Time advances consistently
3. Completions are processed before new issuances
4. Dependencies are updated correctly

```mermaid
flowchart TB
    LoopStart["while any queues/nodes active"]
    
    CheckCPUIdle{"ready_cpu_nodes<br/>AND !current_cpu_node"}
    IssueCPU["Issue CPU Node<br/>Lines 716-724"]
    
    CheckGPU{"ready_gpu_nodes"}
    IssueGPU["Issue GPU Nodes<br/>Lines 726-738"]
    
    AdvanceTime["current_time += 1<br/>Line 740"]
    
    CheckCPUComplete{"CPU node<br/>completed?"}
    CompleteCPU["Set current_cpu_node = None<br/>Lines 742-749"]
    
    CheckGPUComplete["Check all GPU streams"]
    CompleteGPU["Remove completed<br/>from current_gpu_nodes<br/>Lines 751-761"]
    
    UpdateDeps["Update Dependencies<br/>Lines 763-774"]
    
    ClearIssued["issued_nodes.clear()<br/>Line 774"]
    
    LoopStart --> CheckCPUIdle
    CheckCPUIdle -->|True| IssueCPU
    CheckCPUIdle -->|False| CheckGPU
    IssueCPU --> CheckGPU
    
    CheckGPU -->|True| IssueGPU
    CheckGPU -->|False| AdvanceTime
    IssueGPU --> AdvanceTime
    
    AdvanceTime --> CheckCPUComplete
    CheckCPUComplete -->|Yes| CompleteCPU
    CheckCPUComplete -->|No| CheckGPUComplete
    CompleteCPU --> CheckGPUComplete
    
    CheckGPUComplete --> CompleteGPU
    CompleteGPU --> UpdateDeps
    UpdateDeps --> ClearIssued
    ClearIssued --> LoopStart
```

**Loop Termination Condition:**

```python
# Line 715
while any([ready_cpu_nodes, ready_gpu_nodes, current_cpu_node, current_gpu_nodes]):
```

The simulation terminates when:
- Both ready queues are empty
- No CPU node is executing
- No GPU nodes are executing on any stream

**Sources:** [src/converter/pytorch_converter.py:715-776]()

---

## Logging and Debugging

The simulation generates detailed debug logs for each significant event:

```mermaid
graph LR
    subgraph "Log Events"
        IssueLog["Issuing Node<br/>Lines 721-724, 735-738"]
        CompleteLog["Node Completed<br/>Lines 748, 754-757"]
    end
    
    subgraph "Log Information"
        NodeInfo["Node ID, Name"]
        TimeInfo["Timestamp"]
        DurationInfo["Duration"]
        ThreadInfo["TID or Stream ID"]
    end
    
    IssueLog --> NodeInfo
    IssueLog --> TimeInfo
    IssueLog --> DurationInfo
    IssueLog --> ThreadInfo
    
    CompleteLog --> NodeInfo
    CompleteLog --> TimeInfo
    CompleteLog --> ThreadInfo
```

**Log Message Examples:**

| Event | Message Format | Example |
|-------|----------------|---------|
| CPU Issue | `"Issuing CPU Node ID {id} ({name}) at {time}us with duration {dur}us, tid: {tid}"` | `"Issuing CPU Node ID 42 (aten::add) at 1000us with duration 50us, tid: 1"` |
| GPU Issue | `"Issuing GPU Node ID {id} ({name}) at {time}us on stream {stream} with duration {dur}us, tid: stream {stream}"` | `"Issuing GPU Node ID 100 (ncclKernel_AllReduce) at 2000us on stream 7 with duration 100us, tid: stream 7"` |
| CPU Complete | `"CPU Node ID {id} completed at {time}us, tid: {tid}"` | `"CPU Node ID 42 completed at 1050us, tid: 1"` |
| GPU Complete | `"GPU Node ID {id} on stream {stream} completed at {time}us, tid: stream {stream}"` | `"GPU Node ID 100 on stream 7 completed at 2100us, tid: stream 7"` |

These logs enable developers to trace the simulated execution step-by-step for debugging dependency issues.

**Sources:** [src/converter/pytorch_converter.py:721-757]()

---

## Integration with Conversion Pipeline

The simulation mode is invoked at the end of the conversion pipeline, after all trace writing is complete:

```mermaid
sequenceDiagram
    participant CLI as chakra_converter CLI
    participant Conv as PyTorchConverter
    participant Write as write_protobuf_execution_trace
    participant Sim as simulate_execution
    
    CLI->>Conv: convert(input, output, simulate=True)
    Note over Conv: Load & Parse JSON<br/>Lines 44-45
    Note over Conv: Convert to Protobuf<br/>Lines 47-51
    Note over Conv: Remove Dangling Nodes<br/>Line 53
    Note over Conv: Update Parent Map<br/>Line 55
    Note over Conv: Check for Cycles<br/>Line 57
    Conv->>Write: Write protobuf file
    Write-->>Conv: Done
    
    alt simulate flag is True
        Conv->>Sim: simulate_execution()
        Note over Sim: Validate execution order<br/>Log simulation events
        Sim-->>Conv: Validation complete
    end
    
    Conv-->>CLI: Conversion complete
```

The `simulate` flag is controlled via the CLI:

```bash
# With simulation validation
chakra_converter pytorch --input trace.json --output trace.et --simulate

# Without simulation (default)
chakra_converter pytorch --input trace.json --output trace.et
```

**Pipeline Integration Points:**

1. **Input:** Uses `json_node_map`, `protobuf_node_map`, and `parent_to_children_map` from conversion
2. **Timing:** Executes after file write to avoid interfering with trace generation
3. **Output:** Debug logs only; does not modify output files
4. **Purpose:** Catches dependency errors before simulator consumption

**Sources:** [src/converter/pytorch_converter.py:61-62]()

---

## Testing and Validation

The simulation functionality is tested as part of the converter test suite:

```mermaid
graph TB
    subgraph "Test Coverage"
        TestConvert["test_convert<br/>Full conversion test"]
        TestEstablish["test_establish_parent_child_relationships<br/>Dependency setup"]
        TestCtrlToDep["test_convert_ctrl_dep_to_data_dep<br/>Dependency conversion"]
    end
    
    subgraph "Validation Checks"
        NodeOrder["Nodes execute in<br/>topological order"]
        NoDeadlock["No execution<br/>deadlocks"]
        DepResolution["Dependencies<br/>resolve correctly"]
        StreamModel["GPU streams<br/>execute independently"]
    end
    
    TestConvert --> NodeOrder
    TestConvert --> NoDeadlock
    TestEstablish --> DepResolution
    TestCtrlToDep --> DepResolution
    
    NodeOrder -.-> StreamModel
```

While there is no dedicated unit test specifically for `simulate_execution()`, the method is implicitly validated through integration tests that verify the correctness of dependency conversion.

**Sources:** [tests/converter/test_pytorch_converter.py:146-154]()

---

## Limitations and Assumptions

The simulation mode makes several simplifying assumptions:

| Assumption | Limitation | Rationale |
|-----------|------------|-----------|
| Single CPU thread | Does not model CPU parallelism | Simplifies validation; traces represent serialized execution |
| Global clock | No realistic timing model | Focus is on correctness, not performance accuracy |
| Stream independence | Ignores synchronization overhead | GPU execution traces already capture actual timing |
| Linear time | 1μs increments | Sufficient granularity for validation purposes |
| In-place modification | Modifies `data_deps` during simulation | Acceptable as simulation is the final step |

**Not Simulated:**

- Memory operations and bandwidth constraints
- Network latency for distributed operations
- GPU kernel launch overhead
- Inter-device communication delays
- Cache effects or memory hierarchy

**What Is Validated:**

- Topological ordering correctness
- Absence of circular dependencies
- Proper parent-child relationships
- Stream-based GPU execution model
- Node reachability from roots

**Sources:** [src/converter/pytorch_converter.py:677-693]()

---

## Summary

The simulation and validation system provides a lightweight execution model that:

1. **Validates** converted traces before simulator consumption
2. **Models** both CPU and GPU execution contexts
3. **Resolves** dependencies in topological order
4. **Logs** detailed execution traces for debugging
5. **Ensures** correctness of the control-to-data dependency conversion

This validation step is optional but recommended for debugging conversion issues, especially when working with new trace formats or complex execution patterns. The simulation catches dependency errors early, preventing failures in production simulators like ASTRA-sim.

**Sources:** [src/converter/pytorch_converter.py:677-776]()

---

# Page: C++ Execution Trace Feeder

# C++ Execution Trace Feeder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [src/feeder/et_feeder.cpp](src/feeder/et_feeder.cpp)
- [src/feeder/et_feeder.h](src/feeder/et_feeder.h)
- [src/feeder/et_feeder_node.cpp](src/feeder/et_feeder_node.cpp)
- [src/feeder/et_feeder_node.h](src/feeder/et_feeder_node.h)
- [tests/feeder/tests.cpp](tests/feeder/tests.cpp)

</details>



## Purpose and Scope

The C++ Execution Trace Feeder provides a high-performance interface for external simulators like ASTRA-sim to consume Chakra execution traces. The system's primary responsibility is to provide dependency-free nodes that are ready for immediate execution, managing the dependency graph and streaming trace data efficiently to minimize memory usage while maintaining correct execution ordering.

The feeder system handles both protobuf `.et` files and JSON trace formats through a unified API. It implements a windowed reading strategy that processes large trace files in manageable chunks while resolving forward dependencies.

For information about trace format conversion that generates the protobuf files consumed by this system, see page 4.2. For command-line tools that produce traces, see page 5.

This page provides an overview of the ETFeeder system architecture. Detailed information can be found in:
- **Page 4.3.1**: ETFeederNode structure and attributes
- **Page 4.3.2**: Windowed reading strategy and dependency graph management
- **Page 4.3.3**: Multi-format support via WrapperNode and JSONNode

## System Architecture Overview

The ETFeeder system implements a streaming dependency graph manager that processes execution traces in windows to minimize memory usage while maintaining correct dependency resolution. The system provides dependency-free nodes to simulators by tracking data dependencies and issuing nodes only when all their parent nodes have been processed.

```mermaid
graph TD
    subgraph Simulator["External Simulator (e.g., ASTRA-sim)"]
        SIM["Simulator Main Loop"]
    end
    
    subgraph FeederAPI["Feeder API Layer"]
        WN["WrapperNode"]
        API["getNextIssuableNode()<br/>freeChildrenNodes()<br/>removeNode()"]
    end
    
    subgraph ETFeederCore["ETFeeder Core"]
        ETF["ETFeeder"]
        ETFN["ETFeederNode"]
    end
    
    subgraph DataStructures["Internal Data Structures"]
        DG["dep_graph_<br/>unordered_map<uint64_t, shared_ptr<ETFeederNode>>"]
        DFQ["dep_free_node_queue_<br/>priority_queue<ETFeederNode>"]
        DFIS["dep_free_node_id_set_<br/>unordered_set<uint64_t>"]
        DUNS["dep_unresolved_node_set_<br/>unordered_set<ETFeederNode>"]
    end
    
    subgraph InputFiles["Trace Files"]
        PB["Protobuf .et files<br/>(via ProtoInputStream)"]
        JS["JSON trace files<br/>(via JSONNode)"]
    end
    
    SIM --> API
    API --> WN
    WN --> ETF
    ETF --> ETFN
    ETF --> DG
    ETF --> DFQ
    ETF --> DFIS
    ETF --> DUNS
    PB --> ETF
    JS --> WN
```

**ETFeeder System Architecture with Key Data Structures**

Sources: [src/feeder/et_feeder.h:24-54](), [src/feeder/et_feeder.h:13-22](), [src/feeder/et_feeder_node.h:12-84]()

## Core Components

The ETFeeder system consists of three primary components that work together to provide dependency-free nodes to simulators:

| Component | Purpose | Detailed Documentation |
|-----------|---------|----------------------|
| `ETFeeder` | Manages dependency graph, windowed reading, and node issuance | Page 4.3.2 |
| `ETFeederNode` | Wraps `ChakraProtoMsg::Node`, caches attributes, tracks relationships | Page 4.3.1 |
| `WrapperNode` | Provides unified interface for protobuf and JSON formats | Page 4.3.3 |

### Component Overview

```mermaid
classDiagram
    class ETFeeder {
        -ProtoInputStream trace_
        -uint32_t window_size_
        -bool et_complete_
        -unordered_map~uint64_t, shared_ptr~ETFeederNode~~ dep_graph_
        -priority_queue dep_free_node_queue_
        -unordered_set dep_unresolved_node_set_
        +ETFeeder(string filename)
        +getNextIssuableNode() shared_ptr~ETFeederNode~
        +removeNode(uint64_t node_id)
        +freeChildrenNodes(uint64_t node_id)
        +hasNodesToIssue() bool
    }
    
    class ETFeederNode {
        -shared_ptr~ChakraProtoMsg::Node~ node_
        -vector~shared_ptr~ETFeederNode~~ children_vec_
        -vector~uint64_t~ dep_unresolved_parent_ids_
        -uint64_t id_
        -string name_
        -uint64_t runtime_
        -ChakraProtoMsg::CollectiveCommType comm_type_
        +id() uint64_t
        +runtime() uint64_t
        +type() NodeType
        +getChildren() vector
        +addChild(shared_ptr~ETFeederNode~)
    }
    
    class WrapperNode {
        -format_type_ enum
        -ETFeeder* et_feeder_
        -JSONNode json_node_
        +getNextNode() shared_ptr~WrapperNode~
        +freeChildrenNodes(uint64_t)
        +isNodeTypeComm() bool
    }
    
    class CompareNodes {
        +operator()(lhs, rhs) bool
    }
    
    ETFeeder --> ETFeederNode : manages
    ETFeeder --> CompareNodes : uses for priority queue
    WrapperNode --> ETFeeder : delegates to (protobuf)
    WrapperNode --> JSONNode : delegates to (json)
```

**Core Component Class Relationships**

The `ETFeeder` constructor initializes the system with a default window size of `4096 * 256` nodes and immediately begins reading the first window:

Sources: [src/feeder/et_feeder.h:24-54](), [src/feeder/et_feeder.cpp:8-21](), [src/feeder/et_feeder_node.h:12-84]()

## Key Operational Concepts

### Dependency-Free Node Provision

The ETFeeder's primary function is to provide dependency-free nodes to simulators. A node is dependency-free when all nodes it depends on (listed in its `data_deps` field) have been processed. The system maintains this invariant through several mechanisms:

| Data Structure | Purpose | Type |
|----------------|---------|------|
| `dep_graph_` | Stores all nodes currently in memory | `unordered_map<uint64_t, shared_ptr<ETFeederNode>>` |
| `dep_free_node_queue_` | Priority queue of nodes ready for execution | `priority_queue<ETFeederNode, vector, CompareNodes>` |
| `dep_free_node_id_set_` | Fast lookup of nodes already in queue | `unordered_set<uint64_t>` |
| `dep_unresolved_node_set_` | Nodes with forward references not yet loaded | `unordered_set<shared_ptr<ETFeederNode>>` |

The `CompareNodes` functor ensures nodes are issued in ID order (smallest ID first) for deterministic replay:

[src/feeder/et_feeder.h:13-22]()

Sources: [src/feeder/et_feeder.h:24-54](), [src/feeder/et_feeder.h:13-22]()

### Dependency Resolution with Forward References

The feeder handles trace files where a node may reference dependencies that haven't been read yet. The `resolveDep()` method continuously attempts to resolve these forward references as new nodes are loaded:

```mermaid
flowchart LR
    RN["readNode()"]
    CDP["Check data_deps<br/>for each parent_id"]
    PF{"Parent in<br/>dep_graph_?"}
    AC["parent->addChild(node)"]
    AUR["node->addDepUnresolvedParentID()"]
    DUNS["Add to<br/>dep_unresolved_node_set_"]
    RD["resolveDep()"]
    
    RN --> CDP
    CDP --> PF
    PF -->|Yes| AC
    PF -->|No| AUR
    AUR --> DUNS
    AC --> RD
    DUNS --> RD
```

**Forward Reference Resolution Flow**

The `resolveDep()` method iterates through `dep_unresolved_node_set_` and checks if previously unresolved parent IDs are now available in `dep_graph_`. See page 4.3.2 for detailed windowed reading algorithm.

Sources: [src/feeder/et_feeder.cpp:97-121](), [src/feeder/et_feeder.cpp:123-146]()

### Window-Based Memory Management

The feeder uses a sliding window approach to process large traces without loading the entire file into memory. The default window size is `4096 * 256` nodes. When the `dep_free_node_queue_` size drops below the window size and nodes remain to be read, the system automatically loads the next window. See page 4.3.2 for detailed memory management strategy.

Sources: [src/feeder/et_feeder.cpp:8-9](), [src/feeder/et_feeder.cpp:148-176]()

## Usage Patterns

### Basic Simulator Integration

External simulators typically follow this pattern when integrating with the feeder system:

```mermaid
sequenceDiagram
    participant SIM as Simulator
    participant ETF as ETFeeder
    
    SIM->>ETF: new ETFeeder("trace.et")
    loop While nodes available
        SIM->>ETF: hasNodesToIssue()
        ETF->>SIM: true
        SIM->>ETF: getNextIssuableNode()
        ETF->>SIM: ETFeederNode
        SIM->>SIM: Execute/simulate node
        SIM->>ETF: freeChildrenNodes(node_id)
        SIM->>ETF: removeNode(node_id)
    end
```

**Typical Simulator Integration Pattern**

### Format-Agnostic Usage

The `WrapperNode` class enables simulators to work with both protobuf and JSON traces transparently:

Sources: [src/feeder/wrapper_node.cpp:365-386](), [tests/feeder/wrapper_tests.cpp:20-31]()

## Error Handling and Validation

The feeder system includes comprehensive error handling for trace file corruption, dependency cycles, and resource exhaustion:

```mermaid
graph TD
    CON["Constructor"]
    VTF{"Trace file valid?"}
    TRE["throw runtime_error"]
    RGM["readGlobalMetadata()"]
    RNW["readNextWindow()"]
    
    CON --> VTF
    VTF -->|"No"| TRE
    VTF -->|"Yes"| RGM
    RGM --> RNW
```

**Error Handling Flow**

Sources: [src/feeder/et_feeder.cpp:14-20](), [src/feeder/et_feeder.cpp:87-95]()

The system validates node lookups and provides detailed error messages for debugging simulator integration issues:

Sources: [src/feeder/et_feeder.cpp:58-66]()

---

# Page: ETFeederNode Structure

# ETFeederNode Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/feeder/et_feeder_node.cpp](src/feeder/et_feeder_node.cpp)
- [src/feeder/et_feeder_node.h](src/feeder/et_feeder_node.h)

</details>



## Purpose and Scope

The `ETFeederNode` class is a C++ wrapper around the protobuf `ChakraProtoMsg::Node` that provides efficient access to node attributes and manages dependency relationships during trace execution. This class serves as the fundamental data structure used by the ETFeeder system to stream nodes to simulators like ASTRA-sim.

This page documents the internal structure of `ETFeederNode`, its attributes, and methods for managing node relationships. For information about how ETFeeder uses these nodes to manage windowed reading and dependency resolution, see [Windowed Node Reading](#4.3.2). For details on format abstraction, see [Multi-Format Support (WrapperNode)](#4.3.3).

---

## Class Overview

The `ETFeederNode` class wraps a protobuf node and provides:
1. **Fast attribute access** - Extracts and caches frequently-accessed attributes from protobuf
2. **Dependency graph management** - Tracks parent-child relationships between nodes
3. **Custom attribute storage** - Handles arbitrary attributes not part of the core schema

```mermaid
graph TB
    subgraph "Protobuf Layer"
        ProtoNode["ChakraProtoMsg::Node<br/>(protobuf message)"]
    end
    
    subgraph "ETFeederNode Wrapper"
        ETFNode["ETFeederNode"]
        CoreAttrs["Core Attributes<br/>id_, name_, runtime_<br/>is_cpu_op_, num_ops_"]
        CommAttrs["Communication Attributes<br/>comm_type_, comm_size_<br/>comm_src_, comm_dst_<br/>comm_tag_, comm_priority_"]
        TensorAttrs["Tensor Attributes<br/>tensor_size_, tensor_loc_<br/>inputs_*, outputs_*"]
        DepGraph["Dependency Graph<br/>children_set_<br/>children_vec_<br/>dep_unresolved_parent_ids_"]
        OtherAttrs["other_attrs_<br/>(unordered_map)"]
        
        ETFNode --> CoreAttrs
        ETFNode --> CommAttrs
        ETFNode --> TensorAttrs
        ETFNode --> DepGraph
        ETFNode --> OtherAttrs
    end
    
    ProtoNode -->|"wrapped by<br/>node_ member"| ETFNode
    
    subgraph "ETFeeder Usage"
        Feeder["ETFeeder"]
        DepGraph["Dependency Resolution"]
        NodeQueue["Node Issuance Queue"]
    end
    
    ETFNode -->|"used by"| Feeder
    ETFNode -->|"builds"| DepGraph
    ETFNode -->|"enqueued in"| NodeQueue
```

**Sources:** [src/feeder/et_feeder_node.h:12-84](), [src/feeder/et_feeder_node.cpp:6-54]()

---

## Constructor and Initialization

The `ETFeederNode` constructor takes a shared pointer to a protobuf node and extracts its attributes into member variables for efficient access during simulation.

```mermaid
graph LR
    ProtoNode["ChakraProtoMsg::Node<br/>(shared_ptr)"]
    
    subgraph "Constructor Initialization"
        Init1["Extract Core Attributes<br/>id, name, duration_micros"]
        Init2["Parse Input Tensors<br/>values, shapes, types"]
        Init3["Parse Output Tensors<br/>values, shapes, types"]
        Init4["Parse Node Attributes<br/>is_cpu_op, num_ops,<br/>tensor_size, comm_*"]
        Init5["Store Other Attributes<br/>other_attrs_ map"]
    end
    
    ETFNodeObj["ETFeederNode object<br/>with cached attributes"]
    
    ProtoNode --> Init1
    Init1 --> Init2
    Init2 --> Init3
    Init3 --> Init4
    Init4 --> Init5
    Init5 --> ETFNodeObj
```

**Initialization Process:**

| Step | Lines | Description |
|------|-------|-------------|
| 1. Wrap protobuf node | [src/feeder/et_feeder_node.cpp:6-7]() | Store shared pointer to underlying protobuf node |
| 2. Extract core fields | [src/feeder/et_feeder_node.cpp:8-12]() | Cache `id`, `name`, `duration_micros` into member variables |
| 3. Parse input tensors | [src/feeder/et_feeder_node.cpp:14-18]() | Extract input `values`, `shapes`, `types` if present |
| 4. Parse output tensors | [src/feeder/et_feeder_node.cpp:20-24]() | Extract output `values`, `shapes`, `types` if present |
| 5. Parse attributes | [src/feeder/et_feeder_node.cpp:26-53]() | Extract known attributes and store others in map |

**Attribute Parsing Logic:**

The constructor iterates through all protobuf attributes and extracts recognized ones into typed member variables. Known attributes include:

- **`is_cpu_op`** - Boolean flag indicating CPU vs GPU operation
- **`num_ops`** - Number of operations (for FLOPs calculation)
- **`tensor_size`** - Size of tensor in bytes
- **`comm_type`** - Type of collective communication (AllReduce, AllGather, etc.)
- **`comm_priority`** - Priority level for communication scheduling
- **`comm_size`** - Size of communication in bytes
- **`comm_src`** - Source rank for point-to-point operations
- **`comm_dst`** - Destination rank for point-to-point operations
- **`comm_tag`** - Message tag for point-to-point operations
- **`pg_name`** - Process group name

Unrecognized attributes are stored in the `other_attrs_` map [src/feeder/et_feeder_node.cpp:51]().

**Sources:** [src/feeder/et_feeder_node.cpp:6-54]()

---

## Core Attributes and Accessor Methods

`ETFeederNode` provides getter methods for all cached attributes, enabling efficient attribute access without repeated protobuf parsing.

### Basic Node Properties

| Attribute | Type | Accessor Method | Description |
|-----------|------|-----------------|-------------|
| `id_` | `uint64_t` | `id()` | Unique node identifier |
| `name_` | `std::string` | `name()` | Node name (operator type) |
| `runtime_` | `uint64_t` | `runtime()` | Execution time in microseconds |
| `is_cpu_op_` | `bool` | `is_cpu_op()` | True if CPU operation, false if GPU |
| `num_ops_` | `uint64_t` | `num_ops()` | Number of operations (FLOPs) |

**Sources:** [src/feeder/et_feeder_node.h:62-66](), [src/feeder/et_feeder_node.cpp:101-123]()

### Communication Operation Attributes

Communication nodes (collective or point-to-point) contain additional attributes:

| Attribute | Type | Accessor Method | Description |
|-----------|------|-----------------|-------------|
| `tensor_loc_` | `uint32_t` | `tensor_loc()` | Tensor location identifier |
| `tensor_size_` | `uint64_t` | `tensor_size()` | Tensor size in bytes |
| `comm_type_` | `ChakraProtoMsg::CollectiveCommType` | `comm_type()` | Collective type (AllReduce, etc.) |
| `comm_priority_` | `uint32_t` | `comm_priority()` | Communication priority |
| `comm_size_` | `uint64_t` | `comm_size()` | Communication size in bytes |
| `comm_src_` | `uint32_t` | `comm_src()` | Source rank (Send/Recv) |
| `comm_dst_` | `uint32_t` | `comm_dst()` | Destination rank (Send/Recv) |
| `comm_tag_` | `uint32_t` | `comm_tag()` | Message tag (Send/Recv) |
| `pg_name_` | `std::string` | `pg_name()` | Process group name |

**Sources:** [src/feeder/et_feeder_node.h:67-75](), [src/feeder/et_feeder_node.cpp:125-159]()

### Tensor Metadata

Input and output tensor information is stored as strings encoding the tensor values, shapes, and types:

| Attribute | Accessor Method | Description |
|-----------|-----------------|-------------|
| `inputs_values_` | `get_inputs_values()` | Input tensor values (serialized) |
| `inputs_shapes_` | `get_inputs_shapes()` | Input tensor shapes (serialized) |
| `inputs_types_` | `get_inputs_types()` | Input tensor data types (serialized) |
| `outputs_values_` | `get_outputs_values()` | Output tensor values (serialized) |
| `outputs_shapes_` | `get_outputs_shapes()` | Output tensor shapes (serialized) |
| `outputs_types_` | `get_outputs_types()` | Output tensor data types (serialized) |

These accessors check if the underlying protobuf node has inputs/outputs before returning the cached string values [src/feeder/et_feeder_node.cpp:161-201]().

**Sources:** [src/feeder/et_feeder_node.h:76-81](), [src/feeder/et_feeder_node.cpp:161-201]()

---

## Dependency Graph Management

`ETFeederNode` maintains bidirectional dependency relationships to support efficient graph traversal during simulation.

```mermaid
graph TB
    subgraph "Parent Nodes"
        P1["Parent Node 1"]
        P2["Parent Node 2"]
        P3["Parent Node 3<br/>(unresolved)"]
    end
    
    subgraph "Current ETFeederNode"
        Node["ETFeederNode<br/>id: 42"]
        Children["children_vec_<br/>vector<shared_ptr>"]
        ChildSet["children_set_<br/>unordered_set"]
        UnresolvedParents["dep_unresolved_parent_ids_<br/>vector<uint64_t>"]
        
        Node --> Children
        Node --> ChildSet
        Node --> UnresolvedParents
    end
    
    subgraph "Child Nodes"
        C1["Child Node 1"]
        C2["Child Node 2"]
    end
    
    P1 -.->|"dependency"| Node
    P2 -.->|"dependency"| Node
    P3 -.->|"not yet loaded"| Node
    
    Node -->|"addChild()"| C1
    Node -->|"addChild()"| C2
    
    UnresolvedParents -.->|"stores ID of"| P3
    Children -->|"maintains order"| C1
    Children -->|"maintains order"| C2
    ChildSet -->|"deduplication"| C1
    ChildSet -->|"deduplication"| C2
```

### Child Node Management

The class maintains two data structures for child nodes to support both fast lookups and ordered iteration:

- **`children_set_`** (`std::unordered_set`) - Enables O(1) duplicate detection [src/feeder/et_feeder_node.h:56]()
- **`children_vec_`** (`std::vector`) - Preserves insertion order for traversal [src/feeder/et_feeder_node.h:57]()

The `addChild()` method uses the set to avoid adding duplicate children, which can occur when resolving complex dependency graphs:

```cpp
void addChild(shared_ptr<ETFeederNode> node) {
  // Avoid adding the same child node multiple times
  if (children_set_.find(node) != children_set_.end()) {
    return;
  }
  children_vec_.emplace_back(node);
  children_set_.emplace(node);
}
```

**Sources:** [src/feeder/et_feeder_node.cpp:60-68]()

### Unresolved Parent Dependencies

The `dep_unresolved_parent_ids_` vector tracks parent node IDs that haven't been loaded yet during windowed reading:

| Method | Purpose |
|--------|---------|
| `addDepUnresolvedParentID(uint64_t)` | Add a parent ID to unresolved list |
| `getDepUnresolvedParentIDs()` | Retrieve all unresolved parent IDs |
| `setDepUnresolvedParentIDs(vector<uint64_t>)` | Replace entire unresolved parent list |

This mechanism enables ETFeeder to track when a node's dependencies are satisfied and it becomes ready for execution. As parent nodes are loaded in subsequent windows, the unresolved ID list shrinks until the node becomes dependency-free.

**Sources:** [src/feeder/et_feeder_node.h:58](), [src/feeder/et_feeder_node.cpp:74-85]()

---

## Custom Attribute Access

For attributes not part of the core schema, `ETFeederNode` provides generic attribute access via the `other_attrs_` map:

```mermaid
graph LR
    ProtoAttrs["Protobuf Attributes"]
    
    subgraph "Attribute Classification"
        Known["Known Attributes<br/>is_cpu_op, comm_type, etc."]
        Unknown["Unknown Attributes"]
    end
    
    ProtoAttrs --> Known
    ProtoAttrs --> Unknown
    
    Known --> TypedMembers["Typed Member Variables<br/>is_cpu_op_, comm_type_, etc."]
    Unknown --> OtherMap["other_attrs_<br/>unordered_map<string, AttributeProto>"]
    
    OtherMap --> HasAttr["has_other_attr(name)<br/>returns bool"]
    OtherMap --> GetAttr["get_other_attr(name)<br/>returns AttributeProto&"]
```

### Custom Attribute Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `has_other_attr(const string&)` | `bool` | Check if custom attribute exists |
| `get_other_attr(const string&)` | `const AttributeProto&` | Retrieve custom attribute (throws if missing) |

The `get_other_attr()` method throws a `std::runtime_error` if the requested attribute doesn't exist, ensuring failures are caught immediately rather than returning default values [src/feeder/et_feeder_node.cpp:87-94]().

**Example Usage Pattern:**

```cpp
if (node->has_other_attr("custom_field")) {
  const auto& attr = node->get_other_attr("custom_field");
  // Process custom attribute
}
```

**Sources:** [src/feeder/et_feeder_node.h:23-25](), [src/feeder/et_feeder_node.h:59-60](), [src/feeder/et_feeder_node.cpp:87-99]()

---

## Protobuf Node Access

The underlying protobuf node remains accessible via `getChakraNode()` for scenarios requiring direct protobuf access:

```cpp
shared_ptr<ChakraProtoMsg::Node> getChakraNode() {
  return node_;
}
```

This is useful for:
- Accessing protobuf-specific methods
- Serializing nodes back to protobuf format
- Interfacing with code that expects protobuf nodes directly

The `type()` method also delegates directly to the protobuf node [src/feeder/et_feeder_node.cpp:113-115](), returning a `ChakraProtoMsg::NodeType` enum value.

**Sources:** [src/feeder/et_feeder_node.cpp:56-58](), [src/feeder/et_feeder_node.cpp:113-115]()

---

## Memory Management

`ETFeederNode` uses `std::shared_ptr` throughout for safe memory management:

```mermaid
graph TB
    subgraph "Shared Ownership"
        ProtoNode["ChakraProtoMsg::Node<br/>(shared_ptr)"]
        ETFNode1["ETFeederNode<br/>wrapper 1"]
        ETFNode2["ETFeederNode<br/>wrapper 2"]
    end
    
    subgraph "Dependency Graph"
        Parent["Parent Node<br/>(shared_ptr<ETFeederNode>)"]
        Child1["Child Node 1<br/>(shared_ptr<ETFeederNode>)"]
        Child2["Child Node 2<br/>(shared_ptr<ETFeederNode>)"]
    end
    
    ProtoNode -->|"shared by"| ETFNode1
    ProtoNode -->|"shared by"| ETFNode2
    
    Parent -->|"children_vec_"| Child1
    Parent -->|"children_vec_"| Child2
    Child1 -.->|"may reference"| Parent
    Child2 -.->|"may reference"| Parent
```

**Key Design Decisions:**

1. **Protobuf nodes use `shared_ptr`** - Multiple `ETFeederNode` wrappers can reference the same protobuf node
2. **Child relationships use `shared_ptr`** - Enables shared ownership in complex dependency graphs
3. **Unresolved parents use IDs only** - Avoids circular references by storing IDs rather than pointers

This design prevents memory leaks while allowing flexible graph structures needed for dependency resolution.

**Sources:** [src/feeder/et_feeder_node.h:14-15](), [src/feeder/et_feeder_node.h:55-58]()

---

## Integration with ETFeeder

`ETFeederNode` instances are created and managed by the `ETFeeder` class during trace loading. The relationship is:

```mermaid
graph TB
    ETFile[".et file<br/>(protobuf trace)"]
    
    subgraph "ETFeeder Operations"
        Reader["Read Protobuf Nodes<br/>in windows"]
        Wrapper["Wrap in ETFeederNode"]
        DepResolve["Resolve Dependencies<br/>addChild() calls"]
        Queue["Enqueue Ready Nodes"]
    end
    
    subgraph "ETFeederNode Usage"
        CheckDeps["Check dep_unresolved_parent_ids_"]
        UpdateGraph["Update children_vec_"]
        ExtractAttrs["Access cached attributes"]
    end
    
    Simulator["ASTRA-sim<br/>or other simulator"]
    
    ETFile --> Reader
    Reader --> Wrapper
    Wrapper --> DepResolve
    DepResolve --> Queue
    
    Queue --> CheckDeps
    DepResolve --> UpdateGraph
    Queue --> ExtractAttrs
    
    ExtractAttrs --> Simulator
```

The ETFeeder creates `ETFeederNode` wrappers as it loads protobuf nodes, builds the dependency graph using `addChild()`, and uses the `dep_unresolved_parent_ids_` tracking to determine when nodes are ready for execution. For detailed information on this process, see [Windowed Node Reading](#4.3.2).

**Sources:** [src/feeder/et_feeder_node.h:12-84](), [src/feeder/et_feeder_node.cpp:1-202]()

---

# Page: Windowed Node Reading

# Windowed Node Reading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [src/feeder/et_feeder.cpp](src/feeder/et_feeder.cpp)
- [src/feeder/et_feeder.h](src/feeder/et_feeder.h)

</details>



## Purpose and Scope

This document explains the windowed reading strategy implemented by the `ETFeeder` class to efficiently load and manage execution trace nodes from protobuf files. The windowed approach enables processing of large trace files without loading the entire trace into memory, while maintaining dependency relationships between nodes.

For information about the `ETFeederNode` structure that represents individual nodes, see [4.3.1](#4.3.1). For details on multi-format support through `WrapperNode`, see [4.3.3](#4.3.3).

## Overview

The `ETFeeder` uses a sliding window mechanism to read nodes from a trace file in batches. As nodes are issued to the simulator and completed, the window advances to load new nodes. This strategy balances memory usage with the need to maintain dependency information for nodes that have not yet been issued.

**Key Design Goals:**
- Limit memory usage by loading nodes in windows rather than all at once
- Maintain dependency graph integrity across window boundaries
- Provide dependency-free nodes to the simulator in correct order
- Handle forward dependencies (child nodes loaded before parent nodes)

**Sources:** [src/feeder/et_feeder.cpp:8-21](), [src/feeder/et_feeder.h:24-54]()

## Core Data Structures

The `ETFeeder` maintains four primary data structures to manage windowed reading and dependency tracking:

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `dep_graph_` | `unordered_map<uint64_t, shared_ptr<ETFeederNode>>` | Stores all nodes currently in memory, indexed by node ID |
| `dep_free_node_queue_` | `priority_queue<shared_ptr<ETFeederNode>, ..., CompareNodes>` | Priority queue of nodes with all dependencies satisfied, ordered by node ID |
| `dep_free_node_id_set_` | `unordered_set<uint64_t>` | Set of node IDs currently in the dependency-free queue |
| `dep_unresolved_node_set_` | `unordered_set<shared_ptr<ETFeederNode>>` | Nodes with parent dependencies not yet loaded |

### Dependency Graph Data Structure Relationships

```mermaid
graph TB
    ETFeeder["ETFeeder"]
    
    DepGraph["dep_graph_<br/>(map: node_id → ETFeederNode)"]
    DepFreeQueue["dep_free_node_queue_<br/>(priority_queue)"]
    DepFreeSet["dep_free_node_id_set_<br/>(unordered_set)"]
    UnresolvedSet["dep_unresolved_node_set_<br/>(unordered_set)"]
    
    ETFeeder --> DepGraph
    ETFeeder --> DepFreeQueue
    ETFeeder --> DepFreeSet
    ETFeeder --> UnresolvedSet
    
    DepGraph -.->|"contains nodes in"| DepFreeQueue
    DepFreeSet -.->|"tracks IDs of nodes in"| DepFreeQueue
    UnresolvedSet -.->|"subset of nodes in"| DepGraph
    
    Node1["ETFeederNode<br/>(no dependencies)"]
    Node2["ETFeederNode<br/>(unresolved deps)"]
    Node3["ETFeederNode<br/>(pending deps)"]
    
    DepGraph -->|"stores"| Node1
    DepGraph -->|"stores"| Node2
    DepGraph -->|"stores"| Node3
    
    DepFreeQueue -->|"contains"| Node1
    UnresolvedSet -->|"contains"| Node2
```

**Sources:** [src/feeder/et_feeder.h:46-53]()

## Window Reading Process

The windowed reading process is initiated in the constructor and continues throughout the feeder's lifetime as nodes are consumed by the simulator.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Constructor
    participant readGlobalMetadata
    participant readNextWindow
    participant readNode
    participant resolveDep
    
    Constructor->>readGlobalMetadata: Read trace header
    readGlobalMetadata->>trace_: Read GlobalMetadata protobuf
    Constructor->>readNextWindow: Load initial window
    
    loop Until window_size_ nodes read OR no unresolved deps
        readNextWindow->>readNode: Read next node from file
        readNode->>trace_: Read Node protobuf
        readNode->>readNextWindow: Return ETFeederNode
        readNextWindow->>resolveDep: Resolve forward dependencies
    end
    
    readNextWindow->>readNextWindow: Populate dep_free_node_queue_
```

**Sources:** [src/feeder/et_feeder.cpp:8-21](), [src/feeder/et_feeder.cpp:148-176]()

### Window Size and Completion Tracking

The window size is set to `4096 * 256 = 1,048,576` nodes [src/feeder/et_feeder.cpp:9](). This value balances memory usage with the need to maintain sufficient nodes for dependency resolution.

```cpp
// From et_feeder.cpp
ETFeeder::ETFeeder(string filename)
    : trace_(filename), window_size_(4096 * 256), et_complete_(false)
```

The `et_complete_` flag [src/feeder/et_feeder.cpp:9]() tracks whether the end of the trace file has been reached. Once set to `true`, no further window reads are attempted.

**Sources:** [src/feeder/et_feeder.cpp:8-9](), [src/feeder/et_feeder.h:43-44]()

## Dependency Resolution Mechanism

The dependency resolution mechanism handles two scenarios:
1. **Normal Case:** Parent nodes are already loaded when a child node is read
2. **Forward Reference:** A child node is read before its parent nodes

### Node Reading with Dependency Checking

```mermaid
graph TB
    Start["readNode()"]
    ReadProto["Read Node protobuf<br/>from trace_"]
    CheckDeps["Iterate through<br/>node->data_deps()"]
    
    Start --> ReadProto
    ReadProto --> CheckDeps
    
    CheckDeps --> CheckParent{"Parent in<br/>dep_graph_?"}
    
    CheckParent -->|Yes| AddChild["parent->addChild(node)"]
    CheckParent -->|No| MarkUnresolved["node->addDepUnresolvedParentID()<br/>dep_unresolved = true"]
    
    AddChild --> MoreDeps{"More<br/>dependencies?"}
    MarkUnresolved --> MoreDeps
    
    MoreDeps -->|Yes| CheckDeps
    MoreDeps -->|No| CheckUnresolved{"dep_unresolved?"}
    
    CheckUnresolved -->|Yes| AddToUnresolved["dep_unresolved_node_set_<br/>.emplace(node)"]
    CheckUnresolved -->|No| Return["Return node"]
    AddToUnresolved --> Return
```

**Sources:** [src/feeder/et_feeder.cpp:97-121]()

### Dependency Resolution Algorithm

The `resolveDep()` method [src/feeder/et_feeder.cpp:123-146]() is called after each node is read to resolve forward references:

```mermaid
graph TB
    Start["resolveDep()"]
    Iterate["For each node in<br/>dep_unresolved_node_set_"]
    
    Start --> Iterate
    
    Iterate --> GetUnresolved["Get node's<br/>dep_unresolved_parent_ids"]
    GetUnresolved --> CheckEach["For each unresolved parent ID"]
    
    CheckEach --> FindParent{"Parent now in<br/>dep_graph_?"}
    
    FindParent -->|Yes| LinkParent["parent->addChild(node)<br/>Remove from unresolved list"]
    FindParent -->|No| KeepUnresolved["Keep in unresolved list"]
    
    LinkParent --> MoreParents{"More unresolved<br/>parents?"}
    KeepUnresolved --> MoreParents
    
    MoreParents -->|Yes| CheckEach
    MoreParents -->|No| AllResolved{"All parents<br/>resolved?"}
    
    AllResolved -->|Yes| RemoveFromSet["Remove node from<br/>dep_unresolved_node_set_"]
    AllResolved -->|No| UpdateNode["Update node's<br/>unresolved parent list"]
    
    RemoveFromSet --> MoreNodes{"More nodes in<br/>unresolved set?"}
    UpdateNode --> MoreNodes
    
    MoreNodes -->|Yes| Iterate
    MoreNodes -->|No| End["End"]
```

**Sources:** [src/feeder/et_feeder.cpp:123-146]()

## Node Issuance Queue

The dependency-free node queue (`dep_free_node_queue_`) provides nodes to the simulator in a deterministic order. Nodes are prioritized by their ID (lower IDs first) using the `CompareNodes` comparator.

### CompareNodes Comparator

```cpp
// From et_feeder.h
struct CompareNodes : public std::binary_function<
                          std::shared_ptr<ETFeederNode>,
                          std::shared_ptr<ETFeederNode>,
                          bool> {
  bool operator()(
      const std::shared_ptr<ETFeederNode> lhs,
      const std::shared_ptr<ETFeederNode> rhs) const {
    return lhs->getChakraNode()->id() > rhs->getChakraNode()->id();
  }
};
```

The greater-than comparison creates a min-heap, ensuring nodes with lower IDs have higher priority.

**Sources:** [src/feeder/et_feeder.h:13-22]()

### Node Issuance Flow

```mermaid
sequenceDiagram
    participant Simulator
    participant ETFeeder
    participant Queue as dep_free_node_queue_
    participant Graph as dep_graph_
    
    Simulator->>ETFeeder: getNextIssuableNode()
    ETFeeder->>Queue: top() and pop()
    ETFeeder->>ETFeeder: Remove from dep_free_node_id_set_
    ETFeeder-->>Simulator: Return node
    
    Simulator->>Simulator: Execute node
    
    Simulator->>ETFeeder: freeChildrenNodes(node_id)
    ETFeeder->>Graph: Lookup node
    
    loop For each child
        ETFeeder->>ETFeeder: Remove node_id from child's data_deps
        alt child->data_deps().size() == 0
            ETFeeder->>Queue: emplace(child)
            ETFeeder->>ETFeeder: Add to dep_free_node_id_set_
        end
    end
    
    Simulator->>ETFeeder: removeNode(node_id)
    ETFeeder->>Graph: erase(node_id)
    
    alt dep_free_node_queue_.size() < window_size_
        ETFeeder->>ETFeeder: readNextWindow()
    end
```

**Sources:** [src/feeder/et_feeder.cpp:41-50](), [src/feeder/et_feeder.cpp:68-85](), [src/feeder/et_feeder.cpp:29-35]()

## Memory Management and Window Advancement

The window advances when nodes are removed from the dependency graph. The `removeNode()` method [src/feeder/et_feeder.cpp:29-35]() checks if the dependency-free queue size has fallen below the window size and triggers a new window read if needed.

### Window Read Termination Conditions

The `readNextWindow()` method [src/feeder/et_feeder.cpp:148-176]() continues reading until one of two conditions is met:

1. **Window Size Reached:** `num_read >= window_size_`
2. **All Dependencies Resolved:** `dep_unresolved_node_set_.size() == 0`

The second condition is critical: even if the window size quota is reached, reading continues until all forward dependencies are resolved. This ensures that the dependency graph remains consistent.

```cpp
// From et_feeder.cpp:154-165
do {
    shared_ptr<ETFeederNode> new_node = readNode();
    if (new_node == nullptr) {
        et_complete_ = true;
        break;
    }
    
    addNode(new_node);
    ++num_read;
    
    resolveDep();
} while ((num_read < window_size_) || (dep_unresolved_node_set_.size() != 0));
```

**Sources:** [src/feeder/et_feeder.cpp:148-176]()

### Final Queue Population

After reading the window, the feeder scans the entire dependency graph to identify any newly dependency-free nodes and adds them to the issuance queue:

```cpp
// From et_feeder.cpp:167-175
for (auto node_id_node : dep_graph_) {
    uint64_t node_id = node_id_node.first;
    shared_ptr<ETFeederNode> node = node_id_node.second;
    if ((dep_free_node_id_set_.count(node_id) == 0) &&
        (node->getChakraNode()->data_deps().size() == 0)) {
        dep_free_node_id_set_.emplace(node_id);
        dep_free_node_queue_.emplace(node);
    }
}
```

This ensures that nodes which had their dependencies satisfied during the window read are immediately available for issuance.

**Sources:** [src/feeder/et_feeder.cpp:167-175]()

## ETFeeder API Methods

The following table summarizes the key methods involved in windowed node reading:

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `readGlobalMetadata()` | Read trace file header | Reads `GlobalMetadata` protobuf message [src/feeder/et_feeder.cpp:87-95]() |
| `readNode()` | Read single node from file | Reads `Node` protobuf, checks dependencies, handles forward references [src/feeder/et_feeder.cpp:97-121]() |
| `readNextWindow()` | Load batch of nodes | Reads up to `window_size_` nodes, resolves dependencies, populates queue [src/feeder/et_feeder.cpp:148-176]() |
| `resolveDep()` | Resolve forward dependencies | Links children to parents as parents are loaded [src/feeder/et_feeder.cpp:123-146]() |
| `addNode()` | Add node to dependency graph | Inserts node into `dep_graph_` [src/feeder/et_feeder.cpp:25-27]() |
| `removeNode()` | Remove completed node | Erases from `dep_graph_`, triggers window advance if needed [src/feeder/et_feeder.cpp:29-35]() |
| `getNextIssuableNode()` | Get next node to execute | Pops from `dep_free_node_queue_` [src/feeder/et_feeder.cpp:41-50]() |
| `freeChildrenNodes()` | Update children after parent completes | Removes parent from children's dependencies, adds to queue if ready [src/feeder/et_feeder.cpp:68-85]() |
| `hasNodesToIssue()` | Check if nodes available | Returns true if `dep_graph_` or `dep_free_node_queue_` not empty [src/feeder/et_feeder.cpp:37-39]() |
| `lookupNode()` | Find node by ID | Returns node from `dep_graph_`, throws if not found [src/feeder/et_feeder.cpp:58-66]() |
| `pushBackIssuableNode()` | Return node to queue | Re-adds node to `dep_free_node_queue_` [src/feeder/et_feeder.cpp:52-56]() |

**Sources:** [src/feeder/et_feeder.cpp:1-176](), [src/feeder/et_feeder.h:24-54]()

## Error Handling

The `ETFeeder` includes error handling for common failure scenarios:

- **File Open Failure:** Constructor throws `runtime_error` if trace file cannot be opened [src/feeder/et_feeder.cpp:10-11]()
- **Unexpected File Closure:** `readGlobalMetadata()` and `readNextWindow()` check file state [src/feeder/et_feeder.cpp:88-91](), [src/feeder/et_feeder.cpp:149-152]()
- **Node Lookup Failure:** `lookupNode()` catches `out_of_range` exception and provides diagnostic message [src/feeder/et_feeder.cpp:58-66]()

**Sources:** [src/feeder/et_feeder.cpp:10-11](), [src/feeder/et_feeder.cpp:58-66](), [src/feeder/et_feeder.cpp:88-91](), [src/feeder/et_feeder.cpp:149-152]()

---

# Page: Multi-Format Support (WrapperNode)

# Multi-Format Support (WrapperNode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/feeder/json_node.cpp](src/feeder/json_node.cpp)
- [src/feeder/json_node.h](src/feeder/json_node.h)
- [src/feeder/wrapper_node.cpp](src/feeder/wrapper_node.cpp)
- [src/feeder/wrapper_node.h](src/feeder/wrapper_node.h)
- [tests/data/json_trace.tar.gz](tests/data/json_trace.tar.gz)
- [tests/feeder/tests.cpp](tests/feeder/tests.cpp)
- [tests/feeder/wrapper_tests.cpp](tests/feeder/wrapper_tests.cpp)

</details>



This document describes the multi-format support system in the C++ Execution Trace Feeder, which enables simulators to consume execution traces in both Protocol Buffer (.et) and JSON formats through a unified interface. The `WrapperNode` class acts as an adapter that abstracts format differences, while `JSONNode` provides a native C++ representation for JSON-based traces.

For information about the core ETFeeder system and protobuf trace handling, see [Windowed Node Reading](#4.3.2). For ETFeederNode structure details, see [ETFeederNode Structure](#4.3.1).

## Purpose and Motivation

The multi-format support system was designed to:

1. **Enable backward compatibility**: Support legacy JSON traces alongside the newer protobuf format
2. **Provide a unified API**: Allow simulator code to consume traces without format-specific logic
3. **Maintain performance**: Minimize overhead when switching between formats
4. **Simplify integration**: Present identical interfaces regardless of underlying format

The system automatically detects trace format from file extensions and handles all format-specific operations internally.

**Sources**: [src/feeder/wrapper_node.cpp:25-44](), [src/feeder/wrapper_node.h:1-77]()

## Architecture Overview

### Class Relationships

```mermaid
classDiagram
    class WrapperNode {
        -format_type_ : enum format
        -et_feeder_ : ETFeeder*
        -node_ : shared_ptr~ETFeederNode~
        -json_node_ : JSONNode
        -dep_graph_json : unordered_map
        +createWrapper(filename)
        +getNextIssuableNode()
        +removeNode(node_id)
        +getNodeID()
        +getNodeType()
        +isCPUOp()
    }
    
    class JSONNode {
        -node_id : uint64_t
        -node_name : string
        -node_type : int
        -is_cpu_op : bool
        -runtime : uint64_t
        -data_deps : vector~uint64_t~
        -children_vec_json : vector~JSONNode~
        +id()
        +name()
        +type()
        +isCPUOp()
        +addChild(JSONNode)
    }
    
    class ETFeeder {
        +getNextIssuableNode()
        +removeNode(node_id)
        +lookupNode(node_id)
        +hasNodesToIssue()
    }
    
    class ETFeederNode {
        +id()
        +name()
        +type()
        +is_cpu_op()
        +runtime()
        +getChildren()
    }
    
    class Simulator {
        +consumeTrace()
    }
    
    WrapperNode --> ETFeeder : delegates to (Protobuf)
    WrapperNode --> JSONNode : manages (JSON)
    ETFeeder --> ETFeederNode : provides
    WrapperNode ..> ETFeederNode : wraps
    Simulator --> WrapperNode : uses
```

**Diagram**: Class structure showing WrapperNode as the central adapter between format-specific implementations and simulator clients

The `WrapperNode` class serves as the primary interface for trace consumption, internally delegating to either `ETFeeder` (for protobuf) or its own JSON handling logic.

**Sources**: [src/feeder/wrapper_node.h:11-77](), [src/feeder/json_node.h:24-75]()

## Format Detection and Initialization

### Automatic Format Detection

```mermaid
flowchart TD
    Start["createWrapper(filename)"] --> ExtractExt["Extract file extension"]
    ExtractExt --> CheckExt{"Extension?"}
    CheckExt -->|".et"| SetProto["format_type_ = Protobuf"]
    CheckExt -->|".json"| SetJSON["format_type_ = JSON"]
    CheckExt -->|"other"| Error["Exit with error"]
    
    SetProto --> InitETFeeder["et_feeder_ = new ETFeeder(filename)"]
    SetJSON --> OpenJSON["jsonfile_.open(filename)"]
    OpenJSON --> ParseJSON["data_ = json::parse(jsonfile_)"]
    ParseJSON --> GetSize["window_size_json = data_['workload_graph'].size()"]
    GetSize --> ReadWindow["readNextWindow()"]
    
    InitETFeeder --> Done["Ready"]
    ReadWindow --> Done
```

**Diagram**: Format detection and initialization flow based on file extension

The initialization process occurs in `createWrapper()`:

```cpp
// From wrapper_node.cpp:25-44
void WrapperNode::createWrapper(std::string filename) {
  std::string ext = filename.substr(filename.find_last_of(".") + 1);
  if (ext == "et") {
    format_type_ = Protobuf;
    et_feeder_ = new Chakra::ETFeeder(filename);
  } else if (ext == "json") {
    format_type_ = JSON;
    json_et_complete_ = false;
    jsonfile_.open(filename);
    data_ = json::parse(jsonfile_);
    window_size_json = data_["workload_graph"].size();
    readNextWindow();
  }
}
```

**Sources**: [src/feeder/wrapper_node.cpp:25-44]()

### Format Enumeration

| Format Type | File Extension | Handler | Notes |
|-------------|---------------|---------|-------|
| `Protobuf` | `.et` | `Chakra::ETFeeder` | Binary protobuf format, windowed reading |
| `JSON` | `.json` | Internal JSON logic | Text format, full graph in memory |

**Sources**: [src/feeder/wrapper_node.h:9]()

## JSONNode Structure

### Core Fields

The `JSONNode` class mirrors the structure of protobuf nodes but operates on parsed JSON data:

```mermaid
classDiagram
    class JSONNode {
        <<JSON Format Handler>>
        +uint64_t node_id
        +string node_name
        +int node_type
        +bool is_cpu_op
        +uint64_t runtime
        +uint64_t num_ops
        +vector~uint64_t~ data_deps
        
        +uint64_t tensor_size
        +int64_t comm_type
        +uint32_t comm_priority
        +uint64_t comm_size
        +uint32_t comm_src
        +uint32_t comm_dst
        +uint32_t comm_tag
        
        +vector~JSONNode~ children_vec_json
        +set~JSONNode~ children_set_json
        +vector~uint64_t~ dep_unresolved_parent_ids_json
    }
    
    class NodeType {
        <<enumeration>>
        INVALID_NODE = 0
        METADATA_NODE = 1
        MEM_LOAD_NODE = 2
        MEM_STORE_NODE = 3
        COMP_NODE = 4
        COMM_SEND_NODE = 5
        COMM_RECV_NODE = 6
        COMM_COLL_NODE = 7
    }
    
    JSONNode --> NodeType : uses
```

**Diagram**: JSONNode class structure with fields categorized by purpose

### Constructor and Parsing

The JSONNode constructor parses fields from nlohmann::json objects:

| Field Category | Fields | JSON Path | Required |
|----------------|--------|-----------|----------|
| **Core Identity** | `node_id`, `node_name`, `node_type`, `is_cpu_op` | `workload_graph[id][field]` | Yes |
| **Execution** | `runtime`, `data_deps` | `workload_graph[id][field]` | Yes |
| **Communication** | `tensor_size`, `comm_type`, `comm_priority`, `comm_size`, `comm_src`, `comm_dst`, `comm_tag` | `workload_graph[id][field]` | For COMM nodes only |
| **Dependencies** | `children_vec_json`, `children_set_json`, `dep_unresolved_parent_ids_json` | Computed | No (internal) |

Communication fields are only parsed for `COMM_SEND_NODE`, `COMM_RECV_NODE`, and `COMM_COLL_NODE` types.

**Sources**: [src/feeder/json_node.cpp:32-97](), [src/feeder/json_node.h:13-22]()

### Child Management

JSONNode maintains two representations of children:
- `children_vec_json`: Vector for ordered iteration
- `children_set_json`: Set for duplicate prevention

The `addChild()` method ensures no duplicates are added:

```cpp
// From json_node.cpp:181-189
void JSONNode::addChild(JSONNode node) {
  if (children_set_json.find(node) != children_set_json.end()) {
    return;  // Already exists
  }
  children_vec_json.emplace_back(node);
  children_set_json.emplace(node);
}
```

**Sources**: [src/feeder/json_node.cpp:181-189](), [src/feeder/json_node.h:43-51]()

## JSON Dependency Management

### Data Structures

WrapperNode maintains four key data structures for managing JSON trace dependencies:

```mermaid
graph TB
    subgraph "Dependency Tracking"
        A["dep_graph_json<br/>unordered_map&lt;uint64_t, JSONNode&gt;<br/>All loaded nodes"]
        B["dep_unresolved_node_set_json<br/>unordered_set&lt;JSONNode&gt;<br/>Nodes waiting for parents"]
        C["dep_free_node_id_set_json<br/>unordered_set&lt;uint64_t&gt;<br/>Node IDs with no deps"]
        D["dep_free_node_queue_json<br/>priority_queue&lt;JSONNode&gt;<br/>Ready to issue (min-heap by ID)"]
    end
    
    A -->|"Check dependencies"| B
    B -->|"All deps resolved"| C
    C -->|"Enqueue for issue"| D
    D -->|"getNextIssuableNode()"| E["Return to simulator"]
```

**Diagram**: JSON dependency management data structures and flow

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `dep_graph_json` | `unordered_map<uint64_t, JSONNode>` | Master index of all loaded nodes by ID |
| `dep_unresolved_node_set_json` | `unordered_set<JSONNode>` | Nodes with unresolved parent dependencies |
| `dep_free_node_id_set_json` | `unordered_set<uint64_t>` | IDs of nodes with zero dependencies |
| `dep_free_node_queue_json` | `priority_queue<JSONNode>` | Priority queue of issuable nodes (min-heap) |

**Sources**: [src/feeder/wrapper_node.h:23-29]()

### Dependency Resolution Algorithm

```mermaid
flowchart TD
    Start["readNode(node_idx)"] --> Parse["Parse JSONNode from data_"]
    Parse --> CheckDeps{"Has<br/>data_deps?"}
    CheckDeps -->|"Yes"| IterDeps["For each dep in data_deps"]
    CheckDeps -->|"No"| AddGraph["addNode(node)"]
    
    IterDeps --> LookupParent{"Parent exists<br/>in dep_graph?"}
    LookupParent -->|"Yes"| LinkChild["parent.addChild(node)"]
    LookupParent -->|"No"| MarkUnresolved["node.addDepUnresolvedParentID(dep)<br/>dep_unresolved = true"]
    
    LinkChild --> NextDep{"More deps?"}
    MarkUnresolved --> NextDep
    NextDep -->|"Yes"| IterDeps
    NextDep -->|"No"| CheckUnresolved{"dep_unresolved?"}
    
    CheckUnresolved -->|"Yes"| AddUnresolved["dep_unresolved_node_set_json.emplace(node)"]
    CheckUnresolved -->|"No"| AddGraph
    AddUnresolved --> AddGraph
    AddGraph --> CallResolve["resolveDep()"]
    CallResolve --> End["Return node"]
```

**Diagram**: Dependency resolution algorithm during node reading

The `resolveDep()` method processes unresolved nodes:

1. Iterate over `dep_unresolved_node_set_json`
2. For each unresolved node, check if its parent dependencies now exist in `dep_graph_json`
3. If parent exists, link the node as a child and remove from unresolved parent list
4. If all parent dependencies are resolved, remove node from `dep_unresolved_node_set_json`
5. Continue until no more dependencies can be resolved

**Sources**: [src/feeder/wrapper_node.cpp:128-147](), [src/feeder/wrapper_node.cpp:180-219]()

### Window Reading Strategy

Unlike the protobuf format which uses windowed reading, JSON traces are read entirely in a single operation:

```cpp
// From wrapper_node.cpp:151-177
void WrapperNode::readNextWindow() {
  uint64_t num_read = 0;
  do {
    if (num_read >= window_size_json) {
      json_et_complete_ = true;
      break;
    }
    JSONNode new_node = readNode(num_read);
    addNode(new_node);
    ++num_read;
    resolveDep();
  } while ((num_read < 256 * window_size_json) ||
           (dep_unresolved_node_set_json.size() != 0));
  
  // Populate dependency-free queue
  for (auto node_id_node : dep_graph_json) {
    uint64_t node_id = node_id_node.first;
    JSONNode node(node_id_node.second);
    if ((dep_free_node_id_set_json.count(node_id) == 0) &&
        (node.data_deps.size() == 0)) {
      dep_free_node_id_set_json.emplace(node_id);
      dep_free_node_queue_json.emplace(node);
    }
  }
}
```

The entire JSON `workload_graph` is loaded into memory at initialization.

**Sources**: [src/feeder/wrapper_node.cpp:151-177]()

## Method Delegation Pattern

All public methods in `WrapperNode` use a consistent switch-based delegation pattern:

```mermaid
flowchart LR
    A["WrapperNode::method()"] --> B{"format_type_"}
    B -->|"Protobuf"| C["Delegate to<br/>et_feeder_->method()"]
    B -->|"JSON"| D["Execute JSON-specific<br/>implementation"]
    B -->|"default"| E["Error: invalid format"]
    C --> F["Return result"]
    D --> F
```

**Diagram**: Method delegation pattern based on format type

### Method Delegation Table

| Method | Protobuf Delegation | JSON Implementation |
|--------|---------------------|---------------------|
| `getNextIssuableNode()` | `et_feeder_->getNextIssuableNode()` | Pop from `dep_free_node_queue_json` |
| `removeNode(node_id)` | `et_feeder_->removeNode(node_id)` | Erase from `dep_graph_json`, call `readNextWindow()` if needed |
| `freeChildrenNodes(node_id)` | `et_feeder_->freeChildrenNodes(node_id)` | Update children's `data_deps`, enqueue if dependency-free |
| `lookupNode(node_id)` | `et_feeder_->lookupNode(node_id)` | `dep_graph_json.at(node_id)` |
| `hasNodesToIssue()` | `et_feeder_->hasNodesToIssue()` | `!dep_graph_json.empty() && !dep_free_node_queue_json.empty()` |
| `addNode()` | `et_feeder_->addNode(node)` | `dep_graph_json[node.id()] = node` |
| `resolveDep()` | `et_feeder_->resolveDep()` | Custom resolution loop over unresolved nodes |

**Sources**: [src/feeder/wrapper_node.cpp:104-645]()

### Getter Methods

All node attribute getters follow the same pattern:

```cpp
// Example: getNodeID() from wrapper_node.cpp:389-402
uint64_t WrapperNode::getNodeID() {
  switch (format_type_) {
    case Protobuf: {
      return node_->id();
    }
    case JSON: {
      return json_node_.id();
    }
    default: {
      std::cerr << "Error in getNodeID()" << std::endl;
      exit(-1);
    }
  }
}
```

Available getters:
- `getNodeID()`, `getNodeName()`, `getNodeType()`
- `isCPUOp()`, `getRuntime()`, `getNumOps()`
- `getTensorSize()`, `getCommType()`, `getCommPriority()`
- `getCommSize()`, `getCommSrc()`, `getCommDst()`, `getCommTag()`

**Sources**: [src/feeder/wrapper_node.cpp:389-594]()

## Key API Methods

### Construction and Initialization

| Method | Description |
|--------|-------------|
| `WrapperNode()` | Default constructor |
| `WrapperNode(std::string filename)` | Constructor with automatic format detection |
| `createWrapper(std::string filename)` | Initialize wrapper with trace file |
| `releaseMemory()` | Clean up format-specific resources |

### Node Access

| Method | Description |
|--------|-------------|
| `getNextIssuableNode()` | Retrieve next dependency-free node |
| `lookupNode(uint64_t node_id)` | Find node by ID in dependency graph |
| `hasNodesToIssue()` | Check if more nodes are available |
| `getProtobufNode()` | Get current protobuf node (Protobuf format only) |
| `getJSONNode()` | Get current JSON node (JSON format only) |

### Dependency Management

| Method | Description |
|--------|-------------|
| `removeNode(uint64_t node_id)` | Remove node from dependency graph |
| `freeChildrenNodes(uint64_t node_id)` | Update children when parent is removed |
| `addNode(JSONNode node)` | Add JSON node to dependency graph |
| `addNode(shared_ptr<ETFeederNode> node)` | Add protobuf node to dependency graph |
| `resolveDep()` | Resolve pending dependencies |

### Child Access

| Method | Description |
|--------|-------------|
| `getChildren(vector<shared_ptr<ETFeederNode>>& children)` | Get protobuf children |
| `getChildren(vector<JSONNode>& children)` | Get JSON children |

**Sources**: [src/feeder/wrapper_node.h:35-76]()

## Usage Example

From the test suite, demonstrating format-agnostic usage:

```cpp
// From wrapper_tests.cpp:20-31
TEST_F(WrapperNodeTest, ConstructorNodeIDTest) {
  // Works with both .json and .et files
  SetUp("tests/data/small_chakra.0.json");
  node.getNextIssuableNode();
  uint64_t firstNodeID = node.getNodeID();
  ASSERT_EQ(firstNodeID, 216);

  node.getNextIssuableNode();
  uint64_t secondNodeID = node.getNodeID();
  ASSERT_EQ(secondNodeID, 432);
}
```

The test works identically with `.json` or `.et` files, demonstrating the unified interface:

```cpp
// From wrapper_tests.cpp:46-64
TEST_F(WrapperNodeTest, ConstructorWrapperNodeTest) {
  std::string filename = "tests/data/small_chakra.0.json";
  std::string ext = filename.substr(filename.find_last_of(".") + 1);
  SetUp(filename);
  node.getNextIssuableNode();
  
  if (ext == "et") {
    std::vector<std::shared_ptr<Chakra::ETFeederNode>> children;
    node.getChildren(children);
    ASSERT_EQ(children[0]->id(), 217);
  } else if (ext == "json") {
    std::vector<JSONNode> children;
    node.getChildren(children);
    ASSERT_EQ(children[0].id(), 217);
  }
}
```

**Sources**: [tests/feeder/wrapper_tests.cpp:20-64]()

## Implementation Differences

### Memory Management

| Aspect | Protobuf Format | JSON Format |
|--------|-----------------|-------------|
| **Loading Strategy** | Windowed, streaming from disk | Full graph loaded into memory |
| **Memory Footprint** | Bounded by window size | Proportional to trace size |
| **Node Storage** | `shared_ptr<ETFeederNode>` | `JSONNode` value objects |
| **Dependency Graph** | Maintained by ETFeeder | Maintained by WrapperNode |

### Dependency Resolution

| Operation | Protobuf | JSON |
|-----------|----------|------|
| **Parent-Child Linking** | Automatic during protobuf parsing | Manual via `addChild()` |
| **Unresolved Dependencies** | Handled by ETFeeder windowing | Tracked in `dep_unresolved_node_set_json` |
| **Free Node Detection** | Managed by ETFeeder | Explicit checks during `readNextWindow()` |

### Performance Characteristics

```mermaid
graph LR
    subgraph "Protobuf (.et)"
        A["Streaming I/O"] --> B["Bounded Memory"]
        B --> C["Incremental Parsing"]
        C --> D["Suitable for Large Traces"]
    end
    
    subgraph "JSON (.json)"
        E["Full File Load"] --> F["Higher Memory"]
        F --> G["One-time Parsing"]
        G --> H["Fast Random Access"]
    end
```

**Diagram**: Performance trade-offs between formats

The protobuf format is designed for production use with large traces, while JSON format provides easier debugging and legacy compatibility at the cost of higher memory usage.

**Sources**: [src/feeder/wrapper_node.cpp:25-645]()

---

# Page: Command Line Tools

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/end_to_end_tests.yml](.github/workflows/end_to_end_tests.yml)
- [USER_GUIDE.md](USER_GUIDE.md)
- [pyproject.toml](pyproject.toml)
- [src/trace_link/chakra_host_trace_loader.py](src/trace_link/chakra_host_trace_loader.py)
- [tests/trace_link/test_chakra_device_trace_loader.py](tests/trace_link/test_chakra_device_trace_loader.py)
- [tests/trace_link/test_chakra_host_trace_loader.py](tests/trace_link/test_chakra_host_trace_loader.py)

</details>



This page provides an overview of Chakra's command-line interface tools that form the primary user interface for trace processing, analysis, and visualization. These tools implement the core workflows for converting, linking, generating, and visualizing execution traces from AI/ML workloads.

For detailed usage instructions for specific tools, see [chakra_trace_link](#4.1), [chakra_converter](#4.2), [chakra_generator](#4.3), and [Visualization Tools](#4.4). For information about the underlying processing components these tools utilize, see [Core Processing Components](#3).

## Available Command Line Tools

Chakra provides six main command-line tools that cover the complete trace processing pipeline:

| Tool | Purpose | Input Format | Output Format |
|------|---------|--------------|---------------|
| `chakra_trace_link` | Links host CPU traces with device GPU traces | Chakra host trace + Kineto device trace | Enhanced JSON trace |
| `chakra_converter` | Converts traces to standard protobuf format | JSON traces or text descriptions | Chakra protobuf trace |
| `chakra_generator` | Generates synthetic execution traces | Configuration parameters | Synthetic protobuf trace |
| `chakra_jsonizer` | Converts protobuf traces to human-readable JSON | Chakra protobuf trace | JSON representation |
| `chakra_timeline_visualizer` | Creates timeline visualizations | Chakra protobuf trace | Chrome Tracing JSON |
| `chakra_visualizer` | Generates execution graph visualizations | Chakra protobuf trace | PDF/DOT/GraphML files |

**Source:** [pyproject.toml:40-46]()

## Command Line Tool Architecture

The following diagram shows how the command-line tools map to their underlying implementation modules:

```mermaid
graph TD
    subgraph "CLI Entry Points"
        A["chakra_trace_link"]
        B["chakra_converter"] 
        C["chakra_generator"]
        D["chakra_jsonizer"]
        E["chakra_timeline_visualizer"]
        F["chakra_visualizer"]
    end
    
    subgraph "Implementation Modules"
        A1["chakra.src.trace_link.trace_link:main"]
        B1["chakra.src.converter.converter:main"]
        C1["chakra.src.generator.generator:main"]
        D1["chakra.src.jsonizer.jsonizer:main"]
        E1["chakra.src.timeline_visualizer.timeline_visualizer:main"]
        F1["chakra.src.visualizer.visualizer:main"]
    end
    
    subgraph "Core Processing Classes"
        A2["TraceLinker"]
        B2["PyTorchConverter"]
        B3["TextConverter"]
        C2["SyntheticGenerator"]
        D2["JsonConverter"]
        E2["TimelineVisualizer"]
        F2["GraphVisualizer"]
    end
    
    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
    F --> F1
    
    A1 --> A2
    B1 --> B2
    B1 --> B3
    C1 --> C2
    D1 --> D2
    E1 --> E2
    F1 --> F2
```

**Sources:** [pyproject.toml:40-46]()

## Typical Processing Workflow

The command-line tools are typically used in sequence to process execution traces through the complete Chakra pipeline:

```mermaid
flowchart LR
    subgraph "Input Sources"
        A["PyTorch Host Traces<br/>(CPU operations)"]
        B["Kineto Device Traces<br/>(GPU timeline)"]
        C["Text Model Descriptions<br/>(ASTRA-sim format)"]
    end
    
    subgraph "Stage 1: Linking"
        D["chakra_trace_link<br/>--chakra-host-trace<br/>--chakra-device-trace<br/>--output-file"]
    end
    
    subgraph "Stage 2: Conversion"  
        E["chakra_converter<br/>--input-file<br/>--output-file<br/>--input-type"]
    end
    
    subgraph "Stage 3: Analysis & Visualization"
        F["chakra_jsonizer<br/>(Human readable)"]
        G["chakra_timeline_visualizer<br/>(Chrome Tracing)"]
        H["chakra_visualizer<br/>(Graph diagrams)"]
    end
    
    subgraph "Alternative: Synthetic Generation"
        I["chakra_generator<br/>--output-file<br/>--num-dims<br/>--num-passes"]
    end
    
    A --> D
    B --> D
    C --> E
    D --> E
    E --> F
    E --> G
    E --> H
    I --> F
    I --> G
    I --> H
```

**Sources:** [src/trace_link/trace_link.py:8-19](), [pyproject.toml:40-46]()

## Tool Implementation Structure

The following diagram shows the package structure and how command-line tools are organized within the codebase:

```mermaid
graph TD
    subgraph "chakra.src Package Structure"
        A["chakra.src.trace_link"]
        B["chakra.src.converter"]
        C["chakra.src.generator"]
        D["chakra.src.jsonizer"]
        E["chakra.src.timeline_visualizer"]
        F["chakra.src.visualizer"]
    end
    
    subgraph "Setup Configuration"
        G["pyproject.toml<br/>[project.scripts]"]
        H["setuptools.package-dir"]
    end
    
    subgraph "External Dependencies"
        I["protobuf==5.*"]
        J["graphviz"]
        K["networkx"]
        L["pydot"]
        M["HolisticTraceAnalysis"]
    end
    
    G --> A
    G --> B
    G --> C
    G --> D
    G --> E
    G --> F
    
    H --> A
    H --> B
    H --> C
    H --> D
    H --> E
    H --> F
    
    I --> B
    I --> C
    I --> D
    J --> F
    K --> F
    L --> F
    M --> A
```

**Sources:** [pyproject.toml:27-35](), [pyproject.toml:14-20]()

## Tool Categories and Use Cases

### Trace Processing Tools

- **`chakra_trace_link`**: Merges CPU execution traces with GPU timeline traces to create complete execution views
- **`chakra_converter`**: Standardizes various trace formats into the unified Chakra protobuf format

### Generation Tools  

- **`chakra_generator`**: Creates synthetic execution traces for testing and simulation purposes

### Analysis and Visualization Tools

- **`chakra_jsonizer`**: Converts binary protobuf traces to human-readable JSON format for inspection
- **`chakra_timeline_visualizer`**: Generates timeline visualizations compatible with Chrome Tracing viewer
- **`chakra_visualizer`**: Creates execution graph diagrams in multiple formats (PDF, DOT, GraphML)

## Common Arguments and Patterns

All command-line tools follow consistent argument patterns:

- **Input specification**: `--input-file`, `--chakra-host-trace`, `--chakra-device-trace`
- **Output specification**: `--output-file`, `--output-format` 
- **Processing options**: `--rank`, `--input-type`, `--log-level`
- **Visualization options**: `--num-nodes`, `--num-dims`

The tools use `argparse.ArgumentParser` for command-line interface implementation and support standard logging configuration through `--log-level` arguments.

**Sources:** [src/trace_link/trace_link.py:8-44]()

---

# Page: chakra_trace_link

# chakra_trace_link

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/end_to_end_tests.yml](.github/workflows/end_to_end_tests.yml)
- [USER_GUIDE.md](USER_GUIDE.md)
- [src/trace_link/chakra_host_trace_loader.py](src/trace_link/chakra_host_trace_loader.py)
- [src/trace_link/trace_link.py](src/trace_link/trace_link.py)
- [tests/trace_link/test_chakra_device_trace_loader.py](tests/trace_link/test_chakra_device_trace_loader.py)
- [tests/trace_link/test_chakra_host_trace_loader.py](tests/trace_link/test_chakra_host_trace_loader.py)

</details>



## Purpose and Scope

The `chakra_trace_link` command-line tool merges Chakra host execution traces with Chakra device execution traces to create a unified trace containing both CPU and GPU operators with timing information and dependencies. This tool serves as the first step in the Chakra trace processing pipeline, taking separate host and device traces and producing a merged JSON trace that can be subsequently converted to protobuf format.

Host traces contain CPU operators with dependency information but lack timing data, while device traces contain GPU operators with timing information but no explicit dependencies. The trace linker combines these complementary sources to create a complete execution trace.

For detailed information about the underlying trace linking system implementation, see [Trace Linking System](#3.1). For converting the output to protobuf format, see [chakra_converter](#4.2).

## Command-Line Interface

The `chakra_trace_link` tool accepts the following required and optional arguments:

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `--rank` | int | Yes | Rank identifier for the input traces |
| `--chakra-host-trace` | str | Yes | Path to the Chakra host execution trace file |
| `--chakra-device-trace` | str | Yes | Path to the Chakra device execution trace (Kineto trace) |
| `--output-file` | str | Yes | Path for the output merged trace in JSON format |
| `--log-level` | str | No | Log output verbosity level (default: INFO) |

### Command Structure

```mermaid
graph LR
    A["chakra_trace_link"] --> B["--rank"]
    A --> C["--chakra-host-trace"]
    A --> D["--chakra-device-trace"]
    A --> E["--output-file"]
    A --> F["--log-level"]
    
    B --> G["Rank ID"]
    C --> H["Host Trace Path"]
    D --> I["Device Trace Path"]
    E --> J["Output JSON Path"]
    F --> K["Logging Level"]
```

**Command-line Tool Entry Point**
Sources: [src/trace_link/trace_link.py:1-55]()

## Input Requirements

### Host Trace Format

Host traces are Chakra host execution traces that contain:
- CPU operators with dependency relationships
- Execution graph structure
- Missing timing and duration information
- Thread-level operator organization

The tool uses `ChakraHostTraceLoader` to process these traces, which loads execution traces using the PARAM library's `load_execution_trace_file` function.

### Device Trace Format

Device traces are Kineto traces containing:
- GPU operators with timing information
- Timeline-based operator data
- Duration and timestamp information
- Missing explicit dependency relationships

### Trace Linking Data Flow

```mermaid
graph TD
    A["Host Trace<br/>(CPU Ops + Dependencies)"] --> C["TraceLinker.link()"]
    B["Device Trace<br/>(GPU Ops + Timing)"] --> C
    D["Rank Parameter"] --> C
    
    C --> E["ChakraHostTraceLoader"]
    C --> F["ChakraDeviceTraceLoader"]
    
    E --> G["Extracted Host Ops"]
    F --> H["Processed Device Ops"]
    
    G --> I["Merge Process"]
    H --> I
    
    I --> J["Unified JSON Trace<br/>(CPU + GPU + Dependencies + Timing)"]
    
    style C fill:#f9f9f9
    style I fill:#f9f9f9
```

**Trace Processing Components**
Sources: [src/trace_link/trace_link.py:46-47](), [src/trace_link/chakra_host_trace_loader.py:15-33]()

## Output Format

The tool produces a merged trace in JSON format containing:
- Enhanced host operators with timing information
- Device operators integrated into the execution graph
- Preserved dependency relationships
- Inter-thread and synchronization dependencies
- Complete timing and duration data

This output serves as input to `chakra_converter` for protobuf conversion and further processing.

## Usage Workflow

### Basic Usage Pattern

```bash
chakra_trace_link \
    --chakra-host-trace /path/to/host_trace \
    --chakra-device-trace /path/to/device_trace \
    --rank 0 \
    --output-file /path/to/merged_trace.json
```

### Multi-Step Workflow Integration

```mermaid
sequenceDiagram
    participant U as "User"
    participant TL as "chakra_trace_link"
    participant TC as "chakra_converter"
    participant V as "Visualization Tools"
    
    U->>TL: "Host + Device Traces"
    TL->>TL: "TraceLinker.link()"
    TL->>U: "Merged JSON Trace"
    
    U->>TC: "Merged JSON Trace"
    TC->>U: "Protobuf Trace"
    
    U->>V: "Protobuf Trace"
    V->>U: "Analysis/Visualization"
```

**Workflow Integration**
Sources: [src/trace_link/trace_link.py:49-50](), [USER_GUIDE.md:58-79]()

## Implementation Overview

### Core Components

The `chakra_trace_link` command creates a `TraceLinker` instance and delegates the actual linking process to its `link` method:

```python
linker = TraceLinker()
linker.link(args.rank, args.chakra_host_trace, args.chakra_device_trace, args.output_file)
```

### Error Handling and Logging

The tool includes:
- Configurable logging levels via `--log-level` parameter
- Success confirmation messages
- Guidance for next steps in the processing pipeline

### Host Trace Loading

The `ChakraHostTraceLoader` component:
- Loads execution traces using PARAM library functions
- Extracts operators recursively from the trace tree
- Sorts operators by identifier for consistent processing
- Handles deep trace structures with increased recursion limits

```mermaid
graph TD
    A["load_execution_trace_file()"] --> B["get_nodes()[1]"]
    B --> C["extract_chakra_host_ops()"]
    C --> D["traverse() recursively"]
    D --> E["Sort by operator ID"]
    E --> F["Return PyTorchOperator list"]
    
    style C fill:#f9f9f9
    style D fill:#f9f9f9
```

**Host Trace Processing Pipeline**
Sources: [src/trace_link/chakra_host_trace_loader.py:15-57]()

## Examples

### Basic Trace Linking

```bash
chakra_trace_link \
    --rank 0 \
    --chakra-host-trace ./traces/host_trace.json \
    --chakra-device-trace ./traces/device_trace.json \
    --output-file ./output/merged_trace.json \
    --log-level DEBUG
```

### Multi-Rank Processing

For distributed training scenarios with multiple ranks:

```bash
# Process rank 0
chakra_trace_link \
    --rank 0 \
    --chakra-host-trace ./traces/rank0_host.json \
    --chakra-device-trace ./traces/rank0_device.json \
    --output-file ./output/rank0_merged.json

# Process rank 1
chakra_trace_link \
    --rank 1 \
    --chakra-host-trace ./traces/rank1_host.json \
    --chakra-device-trace ./traces/rank1_device.json \
    --output-file ./output/rank1_merged.json
```

### CI/CD Testing

The tool is tested in the continuous integration pipeline to ensure it properly handles missing arguments and exits with the expected error code:

```bash
chakra_trace_link || [ $? -eq 2 ]
```

Sources: [USER_GUIDE.md:60-66](), [.github/workflows/end_to_end_tests.yml:38-40]()

---

# Page: chakra_converter

# chakra_converter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/end_to_end_tests.yml](.github/workflows/end_to_end_tests.yml)
- [USER_GUIDE.md](USER_GUIDE.md)
- [src/converter/converter.py](src/converter/converter.py)
- [src/converter/pytorch_tensor.py](src/converter/pytorch_tensor.py)
- [src/trace_link/chakra_host_trace_loader.py](src/trace_link/chakra_host_trace_loader.py)
- [tests/trace_link/test_chakra_device_trace_loader.py](tests/trace_link/test_chakra_device_trace_loader.py)
- [tests/trace_link/test_chakra_host_trace_loader.py](tests/trace_link/test_chakra_host_trace_loader.py)

</details>



## Purpose and Scope

The `chakra_converter` command-line tool converts execution traces from various input formats into the standardized Chakra execution trace protobuf format for downstream simulators. This tool supports two primary conversion modes: PyTorch mode for converting JSON-formatted traces (typically from `chakra_trace_link` output) and Text mode for converting ASTRA-sim compatible text-based model descriptions. For information about trace linking that typically precedes conversion, see [chakra_trace_link](#4.1). For details about visualization tools that consume converter output, see [Visualization Tools](#4.4).

## Overview

The `chakra_converter` serves as the standardization layer in Chakra's trace processing pipeline. It transforms execution traces from different source formats into a unified protobuf representation that preserves timing information, operator dependencies, and execution metadata required by simulators like ASTRA-sim.

### Conversion Flow

```mermaid
flowchart TD
    subgraph "Input Formats"
        A[JSON_traces]
        B[text_model]
    end
    
    subgraph "chakra_converter_CLI"
        C[main]
        D[pytorch_parser]
        E[text_parser]
    end
    
    subgraph "Converter_Implementation"
        F[convert_pytorch]
        G[convert_text]
        H[PyTorchConverter]
        I[TextConverter]
    end
    
    subgraph "Output"
        J[protobuf_traces]
    end
    
    A --> D
    B --> E
    C --> D
    C --> E
    D --> F
    E --> G
    F --> H
    G --> I
    H --> J
    I --> J
    
    style C fill:#f9f9f9
    style J fill:#e8f5e8
```

Sources: [src/converter/converter.py:39-120]()

## Command Syntax and Usage

### Basic Command Structure

The `chakra_converter` command uses subcommands to handle different input formats:

```bash
chakra_converter [--log-filename LOG_FILE] {PyTorch,Text} [mode-specific-options]
```

### Global Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--log-filename` | string | `debug.log` | Specifies the output log file for debugging information |

Sources: [src/converter/converter.py:49]()

## PyTorch Conversion Mode

### Command Syntax

```bash
chakra_converter PyTorch --input INPUT_FILE --output OUTPUT_FILE [--simulate]
```

### PyTorch Mode Options

| Option | Required | Description |
|--------|----------|-------------|
| `--input` | Yes | Input Chakra host + device traces in JSON format |
| `--output` | Yes | Output Chakra traces in protobuf format |
| `--simulate` | No | Enable post-conversion simulation for validation |

### PyTorch Conversion Flow

```mermaid
flowchart TD
    subgraph "PyTorch_Mode_Processing"
        A[args_input]
        B[args_output] 
        C[args_simulate]
        D[convert_pytorch]
        E[PyTorchConverter]
        F[converter_convert]
    end
    
    subgraph "Validation_Optional"
        G[simulation_validation]
        H[chrome_tracing_comparison]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    
    style D fill:#fff3e0
    style E fill:#fff3e0
```

The `--simulate` option enables trace validation by running a simulation after conversion, allowing comparison with actual measured values using Chrome tracing tools.

Sources: [src/converter/converter.py:33-36](), [src/converter/converter.py:53-75]()

## Text Conversion Mode

### Command Syntax

```bash
chakra_converter Text --input INPUT_FILE --output OUTPUT_FILE --num-npus NUM_NPUS --num-passes NUM_PASSES
```

### Text Mode Options

| Option | Required | Description |
|--------|----------|-------------|
| `--input` | Yes | Input file in ASTRA-sim text format describing a model |
| `--output` | Yes | Output Chakra execution trace filename in protobuf format |
| `--num-npus` | Yes | Number of NPUs in the system (determines trace count) |
| `--num-passes` | Yes | Number of training iteration loops to generate |

### Text Conversion Architecture

```mermaid
flowchart TD
    subgraph "Text_Mode_Parameters"
        A[input_file]
        B[num_npus]
        C[num_passes]
        D[output_file]
    end
    
    subgraph "TextConverter_Processing"
        E[convert_text]
        F[TextConverter]
        G[converter_convert]
    end
    
    subgraph "Generation_Logic"
        H[multi_npu_traces]
        I[training_iterations]
        J[astra_sim_format]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    
    style F fill:#e8f5e8
```

The Text mode generates multiple trace files based on `num-npus` parameter and repeats the model description `num-passes` times to simulate multiple training iterations.

Sources: [src/converter/converter.py:27-30](), [src/converter/converter.py:77-107]()

## Internal Architecture

### Logging System

The converter implements structured logging with dual output streams:

```mermaid
flowchart TD
    subgraph "setup_logging_Function"
        A[log_filename]
        B[formatter]
        C[file_handler] 
        D[stream_handler]
    end
    
    subgraph "Log_Levels"
        E[DEBUG_to_file]
        F[WARNING_to_stream]
        G[INFO_to_stream]
    end
    
    subgraph "Output_Destinations"
        H[debug_log_file]
        I[console_output]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> F
    D --> G
    E --> H
    F --> I
    G --> I
    
    style B fill:#f9f9f9
```

Sources: [src/converter/converter.py:8-25]()

### Main Processing Flow

```mermaid
flowchart TD
    subgraph "main_Function_Flow"
        A[parse_args]
        B[check_func_exists]
        C[setup_logging]
        D[execute_conversion]
        E[log_success]
    end
    
    subgraph "Argument_Processing"
        F[ArgumentParser]
        G[subparsers]
        H[pytorch_parser]
        I[text_parser]
    end
    
    subgraph "Conversion_Dispatch"
        J[args_func]
        K[convert_pytorch]
        L[convert_text]
    end
    
    A --> F
    F --> G
    G --> H
    G --> I
    B --> C
    C --> D
    D --> J
    J --> K
    J --> L
    D --> E
    
    style A fill:#fff3e0
    style D fill:#fff3e0
```

Sources: [src/converter/converter.py:39-120]()

## Integration with Chakra Pipeline

### Position in Workflow

The `chakra_converter` typically operates as the second step in the standard Chakra workflow:

```mermaid
flowchart LR
    subgraph "Typical_Usage_Flow"
        A[chakra_trace_link]
        B[chakra_converter]
        C[simulation_tools]
        D[visualization_tools]
    end
    
    subgraph "Data_Flow"
        E[host_device_json]
        F[protobuf_traces]
        G[simulation_results]
        H[visual_outputs]
    end
    
    A --> E
    E --> B
    B --> F
    F --> C
    F --> D
    C --> G
    D --> H
    
    style B fill:#ffeb3b
    style F fill:#e8f5e8
```

### Output Compatibility

The protobuf format generated by `chakra_converter` serves as input for:
- ETFeeder C++ library for simulators (see [C++ Feeder System](#3.3))
- Visualization tools (see [Visualization Tools](#4.4))
- Analysis utilities like `chakra_jsonizer`

Sources: [USER_GUIDE.md:68-78](), [.github/workflows/end_to_end_tests.yml:42-44]()

---

# Page: chakra_generator

# chakra_generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/end_to_end_tests.yml](.github/workflows/end_to_end_tests.yml)
- [USER_GUIDE.md](USER_GUIDE.md)
- [src/converter/text_converter.py](src/converter/text_converter.py)
- [src/generator/generator.py](src/generator/generator.py)
- [src/trace_link/chakra_host_trace_loader.py](src/trace_link/chakra_host_trace_loader.py)
- [tests/trace_link/test_chakra_device_trace_loader.py](tests/trace_link/test_chakra_device_trace_loader.py)
- [tests/trace_link/test_chakra_host_trace_loader.py](tests/trace_link/test_chakra_host_trace_loader.py)

</details>



## Purpose and Scope

`chakra_generator` is a command-line tool for creating synthetic execution traces in Chakra protobuf format. These synthetic traces are used for testing simulators, benchmarking performance, and validating the Chakra ecosystem without requiring real workload execution or profiling. For information about converting real traces from PyTorch or other formats, see [chakra_converter](#5.2). For linking host and device traces from real workloads, see [chakra_trace_link](#5.1).

Sources: [src/generator/generator.py:254-281](), [USER_GUIDE.md:93-98]()

## Overview

The generator creates a predefined set of synthetic trace patterns, each designed to test specific aspects of distributed training workloads. Each generated trace pattern is written in Chakra protobuf format (.et files), with one file per NPU/rank. The tool is particularly useful for:

- Testing execution trace feeders (ETFeeder) without collecting real traces
- Benchmarking simulator performance with controlled workloads
- Validating communication collective implementations
- Creating minimal reproducible test cases for debugging

Unlike trace converters that transform existing execution data, the generator synthesizes traces from scratch based on parameterized templates.

Sources: [src/generator/generator.py:1-44](), [USER_GUIDE.md:93-98]()

## Command-Line Interface

```mermaid
graph LR
    CLI["chakra_generator"]
    CLI --> NUM_NPUS["--num_npus<br/>(default: 64)"]
    CLI --> RUNTIME["--default_runtime<br/>(default: 5 μs)"]
    CLI --> TENSOR["--default_tensor_size<br/>(default: 1024 bytes)"]
    CLI --> COMM["--default_comm_size<br/>(default: 65536 bytes)"]
    
    NUM_NPUS --> OUTPUT["Generated .et files<br/>pattern_name.{0..N-1}.et"]
    RUNTIME --> OUTPUT
    TENSOR --> OUTPUT
    COMM --> OUTPUT
```

### Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--num_npus` | int | 64 | Number of NPU/GPU devices to generate traces for |
| `--default_runtime` | int | 5 | Default execution time for computation nodes (microseconds) |
| `--default_tensor_size` | int | 1024 | Default tensor size for memory and send/recv operations (bytes) |
| `--default_comm_size` | int | 65536 | Default communication size for collective operations (bytes) |

### Usage Example

```bash
$ chakra_generator \
    --num_npus 8 \
    --default_runtime 10 \
    --default_tensor_size 2048 \
    --default_comm_size 131072
```

This command generates multiple trace pattern files, each with 8 variants (one per NPU):
- `one_comp_node.0.et`, `one_comp_node.1.et`, ..., `one_comp_node.7.et`
- `two_comp_nodes_independent.0.et`, `two_comp_nodes_independent.1.et`, ...
- And so on for each pattern

Sources: [src/generator/generator.py:254-262]()

## Generated Trace Patterns

The generator creates 14 distinct trace patterns, each testing different execution scenarios. These patterns are hardcoded and executed sequentially when the generator runs.

```mermaid
graph TB
    MAIN["main()"]
    
    MAIN --> META["one_metadata_node_all_types()"]
    MAIN --> MEM_LOAD["one_remote_mem_load_node()"]
    MAIN --> MEM_STORE["one_remote_mem_store_node()"]
    MAIN --> COMP1["one_comp_node()"]
    MAIN --> COMP2["two_comp_nodes_independent()"]
    MAIN --> COMP3["two_comp_nodes_dependent()"]
    MAIN --> COLL1["one_comm_coll_node_allreduce()"]
    MAIN --> COLL2["one_comm_coll_node_alltoall()"]
    MAIN --> COLL3["one_comm_coll_node_allgather()"]
    MAIN --> COLL4["one_comm_coll_node_reducescatter()"]
    MAIN --> COLL5["one_comm_coll_node_broadcast()"]
    MAIN --> COLL6["one_comm_coll_node_barrier()"]
    MAIN --> P2P1["one_comm_send_node()"]
    MAIN --> P2P2["one_comm_recv_node()"]
    
    META --> FILES["Pattern Files<br/>.et per NPU"]
    MEM_LOAD --> FILES
    MEM_STORE --> FILES
    COMP1 --> FILES
    COMP2 --> FILES
    COMP3 --> FILES
    COLL1 --> FILES
    COLL2 --> FILES
    COLL3 --> FILES
    COLL4 --> FILES
    COLL5 --> FILES
    COLL6 --> FILES
    P2P1 --> FILES
    P2P2 --> FILES
```

### Pattern Categories

#### 1. Metadata Node Pattern

**Function**: `one_metadata_node_all_types(num_npus)`

Creates a single `METADATA_NODE` containing all possible attribute types defined in the protobuf schema. This pattern validates attribute serialization and deserialization.

**Generated Attributes**:
- Numeric types: `double`, `float`, `int32`, `int64`, `uint32`, `uint64`, `sint32`, `sint64`, `fixed32`, `fixed64`, `sfixed32`, `sfixed64`
- List types: `double_list`, `float_list`, `int32_list`, etc.
- Other types: `bool`, `bool_list`, `string`, `string_list`, `bytes`, `bytes_list`

**Output**: `one_metadata_node_all_types.{npu_id}.et`

Sources: [src/generator/generator.py:64-110]()

#### 2. Memory Operation Patterns

**Function**: `one_remote_mem_load_node(num_npus, tensor_size)`

Creates a single `MEM_LOAD_NODE` representing remote memory load operations (e.g., PCIe transfers from host to device).

**Attributes**:
- `is_cpu_op`: `False` (device operation)
- `tensor_size`: Configurable via `--default_tensor_size`

**Output**: `one_remote_mem_load_node.{npu_id}.et`

**Function**: `one_remote_mem_store_node(num_npus, tensor_size)`

Creates a single `MEM_STORE_NODE` representing remote memory store operations.

**Attributes**:
- `is_cpu_op`: `False` (device operation)
- `tensor_size`: Configurable via `--default_tensor_size`

**Output**: `one_remote_mem_store_node.{npu_id}.et`

Sources: [src/generator/generator.py:113-136]()

#### 3. Computation Node Patterns

**Function**: `one_comp_node(num_npus, runtime)`

Creates a single independent computation node with specified runtime.

```mermaid
graph LR
    COMP["COMP_NODE<br/>duration_micros=runtime<br/>is_cpu_op=False"]
```

**Output**: `one_comp_node.{npu_id}.et`

**Function**: `two_comp_nodes_independent(num_npus, runtime)`

Creates two independent computation nodes that can execute in parallel (no dependencies).

```mermaid
graph TB
    COMP1["COMP_NODE_1<br/>duration_micros=runtime"]
    COMP2["COMP_NODE_2<br/>duration_micros=runtime"]
```

**Output**: `two_comp_nodes_independent.{npu_id}.et`

**Function**: `two_comp_nodes_dependent(num_npus, runtime)`

Creates two computation nodes with a data dependency, forcing sequential execution.

```mermaid
graph TB
    PARENT["COMP_NODE_1<br/>duration_micros=runtime<br/>id=X"]
    CHILD["COMP_NODE_2<br/>duration_micros=runtime<br/>data_deps=[X]"]
    PARENT --> CHILD
```

**Output**: `two_comp_nodes_dependent.{npu_id}.et`

Sources: [src/generator/generator.py:139-183]()

#### 4. Communication Collective Patterns

**Function**: `generate_comm_coll_node(num_npus, comm_size, comm_type, node_name)`

Generic generator for communication collective operations. This is a helper function called by specific collective generators.

**Attributes**:
- `is_cpu_op`: `False` (device operation)
- `comm_type`: One of `ALL_REDUCE`, `ALL_TO_ALL`, `ALL_GATHER`, `REDUCE_SCATTER`, `BROADCAST`, `BARRIER`
- `comm_size`: Communication size in bytes

**Specific Collective Generators**:

| Function | Collective Type | Output Filename |
|----------|----------------|-----------------|
| `one_comm_coll_node_allreduce()` | `ALL_REDUCE` | `ALL_REDUCE.{npu_id}.et` |
| `one_comm_coll_node_alltoall()` | `ALL_TO_ALL` | `ALL_TO_ALL.{npu_id}.et` |
| `one_comm_coll_node_allgather()` | `ALL_GATHER` | `ALL_GATHER.{npu_id}.et` |
| `one_comm_coll_node_reducescatter()` | `REDUCE_SCATTER` | `REDUCE_SCATTER.{npu_id}.et` |
| `one_comm_coll_node_broadcast()` | `BROADCAST` | `BROADCAST.{npu_id}.et` |
| `one_comm_coll_node_barrier()` | `BARRIER` | `BARRIER.{npu_id}.et` |

Sources: [src/generator/generator.py:185-226]()

#### 5. Point-to-Point Communication Patterns

**Function**: `one_comm_send_node(num_npus, tensor_size)`

Creates a single `COMM_SEND_NODE` representing a send operation in point-to-point communication.

**Attributes**:
- `is_cpu_op`: `False` (device operation)
- `tensor_size`: Size of data to send

**Output**: `one_comm_send_node.{npu_id}.et`

**Function**: `one_comm_recv_node(num_npus, tensor_size)`

Creates a single `COMM_RECV_NODE` representing a receive operation in point-to-point communication.

**Attributes**:
- `is_cpu_op`: `False` (device operation)
- `tensor_size`: Size of data to receive

**Output**: `one_comm_recv_node.{npu_id}.et`

Sources: [src/generator/generator.py:228-251]()

## Implementation Details

### Node Creation Workflow

```mermaid
sequenceDiagram
    participant Pattern as "Pattern Generator<br/>Function"
    participant Helper as "get_node()<br/>get_comm_type_attr()"
    participant Node as "ChakraNode<br/>Protobuf Message"
    participant File as ".et Output File"
    
    Pattern->>Helper: get_node(name, type)
    Helper->>Helper: Increment NODE_ID
    Helper->>Node: Create ChakraNode<br/>with unique ID
    Helper-->>Pattern: Return node
    
    Pattern->>Node: Set attributes<br/>(duration, comm_type, etc.)
    Pattern->>Node: Set dependencies<br/>(data_deps)
    
    Pattern->>File: encode_message(GlobalMetadata)
    Pattern->>File: encode_message(ChakraNode)
```

### Helper Functions

**`get_node(node_name, node_type)`** [src/generator/generator.py:48-56]()

Creates a new `ChakraNode` with a unique ID. The global `NODE_ID` counter is incremented for each node created.

**Returns**: `ChakraNode` with:
- `id`: Auto-incremented unique identifier
- `name`: Human-readable node name
- `type`: Node type from `ChakraNodeType` enum

**`get_comm_type_attr(comm_type)`** [src/generator/generator.py:59-61]()

Creates a `ChakraAttr` representing a communication collective type.

**Returns**: `ChakraAttr` with `name="comm_type"` and `int64_val=comm_type`

Sources: [src/generator/generator.py:45-61]()

### Node Type Mapping

The generator uses node types defined in the protobuf schema [schema/protobuf/et_def.proto]():

| Python Constant | Protobuf Value | Description |
|----------------|----------------|-------------|
| `METADATA_NODE` | 0 | Metadata containing trace information |
| `COMP_NODE` | 1 | Computation operation (kernel) |
| `COMM_COLL_NODE` | 2 | Communication collective operation |
| `COMM_SEND_NODE` | 3 | Point-to-point send operation |
| `COMM_RECV_NODE` | 4 | Point-to-point receive operation |
| `MEM_LOAD_NODE` | 5 | Memory load operation |
| `MEM_STORE_NODE` | 6 | Memory store operation |

Sources: [src/generator/generator.py:3-16](), [schema/protobuf/et_def.proto]()

### File Structure

Each generated trace file follows this structure:

1. **GlobalMetadata Message**: Written once at the beginning
   - Contains version information (`"0.0.4"`)
   - Written using `encode_message(et, GlobalMetadata(version="0.0.4"))`

2. **Node Messages**: Written sequentially
   - Each node is a separate protobuf message
   - Written using `encode_message(et, node)`
   - Nodes reference dependencies by ID in `data_deps` field

```mermaid
graph TB
    FILE["pattern.npu_id.et"]
    
    FILE --> META["GlobalMetadata<br/>version='0.0.4'"]
    FILE --> NODE1["Node Message 1<br/>id=0"]
    FILE --> NODE2["Node Message 2<br/>id=1<br/>data_deps=[0]"]
    FILE --> NODEN["Node Message N<br/>id=N-1"]
```

Sources: [src/generator/generator.py:68-110]()

### Protobuf Encoding

The generator uses the `encodeMessage` function from [src/third_party/utils/protolib.py]() to write protobuf messages in length-delimited format. This allows multiple messages to be stored sequentially in a single file, which is the standard Chakra trace format consumed by ETFeeder and visualization tools.

Sources: [src/generator/generator.py:43]()

## Dependency Management

### Independent vs. Dependent Nodes

The generator demonstrates two fundamental dependency patterns:

**Independent Nodes** [src/generator/generator.py:152-163]():
- Multiple nodes with empty `data_deps` lists
- Can be executed in parallel by simulators
- Used to test concurrent execution capabilities

**Dependent Nodes** [src/generator/generator.py:166-182]():
- Child nodes include parent node IDs in `data_deps` list
- Example: `child_node.data_deps.append(parent_node.id)`
- Enforces sequential execution order
- Tests dependency resolution in ETFeeder

```mermaid
graph TB
    subgraph Independent["Independent Pattern"]
        I1["Node 1<br/>id=0<br/>data_deps=[]"]
        I2["Node 2<br/>id=1<br/>data_deps=[]"]
    end
    
    subgraph Dependent["Dependent Pattern"]
        D1["Node 1<br/>id=2<br/>data_deps=[]"]
        D2["Node 2<br/>id=3<br/>data_deps=[2]"]
        D1 --> D2
    end
```

Sources: [src/generator/generator.py:152-182]()

## Use Cases

### 1. Testing ASTRA-sim Integration

The generator is referenced in the USER_GUIDE as part of the ASTRA-sim testing workflow:

```bash
$ cd extern/graph_frontend/chakra/
$ python -m chakra.et_generator.et_generator --num_npus <num_npus>
```

This generates synthetic traces that ASTRA-sim can consume via ETFeeder without requiring real workload profiling.

Sources: [USER_GUIDE.md:93-98]()

### 2. Feeder Testing

The generated traces are used to test the C++ ETFeeder implementation [src/feeder/et_feeder.cpp](). Simple patterns like `one_comp_node` validate basic functionality, while complex patterns with dependencies test the dependency resolution logic.

Sources: [src/generator/generator.py:1-281]()

### 3. Protobuf Schema Validation

The `one_metadata_node_all_types` pattern validates that all attribute types defined in [schema/protobuf/et_def.proto]() can be correctly serialized and deserialized. This is important for ensuring compatibility across different language bindings (Python, C++).

Sources: [src/generator/generator.py:64-110]()

### 4. Benchmarking

By controlling parameters like `default_runtime` and `default_comm_size`, developers can create synthetic workloads with known characteristics to benchmark simulator performance and scalability.

Sources: [src/generator/generator.py:254-262]()

## Integration with Chakra Ecosystem

```mermaid
graph LR
    GEN["chakra_generator<br/>generator.py"]
    ET_FILES[".et Files<br/>(Protobuf)"]
    FEEDER["ETFeeder<br/>et_feeder.cpp"]
    SIM["ASTRA-sim"]
    VIS["chakra_visualizer<br/>chakra_jsonizer"]
    
    GEN -->|"Generates"| ET_FILES
    ET_FILES -->|"Feeds to"| FEEDER
    ET_FILES -->|"Visualizes"| VIS
    FEEDER -->|"Provides nodes"| SIM
```

**Upstream**: Standalone tool with no dependencies on trace collection or linking

**Downstream Consumers**:
- **ETFeeder** [src/feeder/et_feeder.cpp](): Reads generated .et files and provides nodes to simulators
- **chakra_visualizer** [src/visualizer/](): Can visualize generated traces for debugging
- **chakra_jsonizer**: Converts generated traces to JSON for inspection

**Not Used By**:
- chakra_converter (operates on real traces)
- chakra_trace_link (operates on host/device traces)

Sources: [src/generator/generator.py:1-281](), [USER_GUIDE.md:93-98]()

## Limitations and Considerations

1. **Fixed Patterns**: The generator creates a predefined set of patterns. Custom trace generation requires modifying the generator code or using Text/PyTorch converters with custom inputs.

2. **No Dynamic Behavior**: Generated traces have static dependencies and timings. They don't reflect dynamic runtime behavior like conditional branches or data-dependent execution.

3. **Simplified Communication**: Communication collectives are generated without detailed attributes like participating ranks, communication tags, or synchronization semantics that would be present in real traces.

4. **Global Node ID**: The `NODE_ID` global variable is shared across all generator functions in a single execution. This is reset only when the process restarts.

5. **File Output**: All generated files are written to the current working directory. The generator does not support custom output directories.

Sources: [src/generator/generator.py:45-281]()

---

# Page: Visualization and Analysis Tools

# Visualization and Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/end_to_end_tests.yml](.github/workflows/end_to_end_tests.yml)
- [USER_GUIDE.md](USER_GUIDE.md)
- [src/jsonizer/jsonizer.py](src/jsonizer/jsonizer.py)
- [src/timeline_visualizer/timeline_visualizer.py](src/timeline_visualizer/timeline_visualizer.py)
- [src/trace_link/chakra_host_trace_loader.py](src/trace_link/chakra_host_trace_loader.py)
- [src/visualizer/visualizer.py](src/visualizer/visualizer.py)
- [tests/trace_link/test_chakra_device_trace_loader.py](tests/trace_link/test_chakra_device_trace_loader.py)
- [tests/trace_link/test_chakra_host_trace_loader.py](tests/trace_link/test_chakra_host_trace_loader.py)

</details>



This page documents the three visualization and analysis CLI tools provided by Chakra: `chakra_visualizer`, `chakra_jsonizer`, and `chakra_timeline_visualizer`. These tools enable inspection, debugging, and analysis of Chakra execution traces and simulation results. For information about generating traces, see [chakra_converter](#5.2). For trace linking, see [chakra_trace_link](#5.1).

**Sources:** [USER_GUIDE.md:100-136]()

---

## Overview

Chakra provides three complementary tools for trace analysis:

| Tool | Purpose | Input Format | Output Format |
|------|---------|--------------|---------------|
| `chakra_visualizer` | Graph structure visualization | Protobuf (.et) | GraphML, PDF, DOT |
| `chakra_jsonizer` | Human-readable conversion | Protobuf (.et) | JSON |
| `chakra_timeline_visualizer` | Simulation timeline visualization | CSV (simulation results) | Chrome Tracing JSON |

The first two tools operate directly on Chakra protobuf traces, while the timeline visualizer processes simulation output to create execution timelines.

**Sources:** [USER_GUIDE.md:100-136](), [src/visualizer/visualizer.py:1-90](), [src/jsonizer/jsonizer.py:1-38](), [src/timeline_visualizer/timeline_visualizer.py:1-164]()

---

## Tool Data Flow

```mermaid
graph TB
    ET["Chakra Protobuf<br/>(.et file)"]
    SIM_CSV["Simulation Results<br/>(CSV)"]
    
    VIS["chakra_visualizer<br/>visualizer.py"]
    JSON["chakra_jsonizer<br/>jsonizer.py"]
    TIMELINE["chakra_timeline_visualizer<br/>timeline_visualizer.py"]
    
    GRAPHML["GraphML Output"]
    PDF["PDF Output"]
    DOT["DOT Output"]
    JSON_OUT["JSON Output"]
    CHROME["Chrome Tracing JSON"]
    
    ET --> VIS
    ET --> JSON
    SIM_CSV --> TIMELINE
    
    VIS --> GRAPHML
    VIS --> PDF
    VIS --> DOT
    JSON --> JSON_OUT
    TIMELINE --> CHROME
    
    subgraph "Graph Visualization"
        VIS
        GRAPHML
        PDF
        DOT
    end
    
    subgraph "Format Conversion"
        JSON
        JSON_OUT
    end
    
    subgraph "Timeline Analysis"
        SIM_CSV
        TIMELINE
        CHROME
    end
```

This diagram shows the three independent visualization paths. `chakra_visualizer` and `chakra_jsonizer` operate on protobuf traces, while `chakra_timeline_visualizer` processes simulation results.

**Sources:** [USER_GUIDE.md:100-136](), [src/visualizer/visualizer.py:28-86](), [src/jsonizer/jsonizer.py:15-34](), [src/timeline_visualizer/timeline_visualizer.py:142-160]()

---

## chakra_visualizer

### Purpose

The `chakra_visualizer` tool creates graph representations of execution traces, showing nodes and their dependencies. It supports three output formats optimized for different use cases.

**Command Syntax:**
```bash
chakra_visualizer \
    --input_filename /path/to/chakra_et \
    --output_filename /path/to/output.[graphml|pdf|dot]
```

**Sources:** [USER_GUIDE.md:100-107](), [src/visualizer/visualizer.py:28-41]()

---

### Output Formats

| Format | Rendering Backend | Recommended For | Key Feature |
|--------|-------------------|-----------------|-------------|
| GraphML | NetworkX | Large graphs | Fast rendering, portable |
| PDF | Graphviz | Small graphs | Publication-ready visualization |
| DOT | Graphviz | Custom rendering | Intermediate format for processing |

**Sources:** [USER_GUIDE.md:100-107](), [src/visualizer/visualizer.py:48-82]()

---

### Implementation Architecture

```mermaid
graph TB
    INPUT["Input .et File"]
    READER["openFileRd<br/>third_party/utils/protolib"]
    DECODER["decodeMessage<br/>third_party/utils/protolib"]
    
    GM["GlobalMetadata<br/>et_def_pb2"]
    NODE["Node<br/>et_def_pb2"]
    
    FORMAT_DETECT["Format Detection<br/>visualizer.py:48"]
    
    GRAPHVIZ_PATH["Graphviz Path<br/>visualizer.py:49-66"]
    NETWORKX_PATH["NetworkX Path<br/>visualizer.py:67-81"]
    
    ESCAPE["escape_label()<br/>visualizer.py:12-25"]
    
    PDF["PDF Output"]
    DOT["DOT Output"]
    GRAPHML["GraphML Output"]
    
    INPUT --> READER
    READER --> DECODER
    DECODER --> GM
    DECODER --> NODE
    
    GM --> FORMAT_DETECT
    NODE --> FORMAT_DETECT
    
    FORMAT_DETECT --> GRAPHVIZ_PATH
    FORMAT_DETECT --> NETWORKX_PATH
    
    NODE --> ESCAPE
    ESCAPE --> GRAPHVIZ_PATH
    
    GRAPHVIZ_PATH --> PDF
    GRAPHVIZ_PATH --> DOT
    NETWORKX_PATH --> GRAPHML
```

The visualizer uses different rendering backends based on output format. The `escape_label()` function at [src/visualizer/visualizer.py:12-25]() handles special characters that could break rendering.

**Sources:** [src/visualizer/visualizer.py:1-90]()

---

### Dependency Visualization

The visualizer distinguishes between data and control dependencies using different edge styles:

```mermaid
graph LR
    N1["Node 1"]
    N2["Node 2"]
    N3["Node 3"]
    
    N1 -->|"data dependency<br/>(normal arrow)"| N2
    N1 -.->|"control dependency<br/>(tee arrow)"| N3
```

**Implementation Details:**
- **Data dependencies** (line 56-57, 74-75): Rendered with normal arrows, represent execution order constraints
- **Control dependencies** (line 60-61, 78-79): Rendered with tee arrows, represent caller-callee relationships
- **Node labels** (line 52-53, 71): Display the node name with special character escaping

**Sources:** [src/visualizer/visualizer.py:51-81]()

---

### Format-Specific Processing

#### Graphviz Path (PDF/DOT)

At [src/visualizer/visualizer.py:49-66](), the visualizer uses `graphviz.Digraph()` to construct the graph:

1. Creates nodes with escaped labels and record shape
2. Adds edges for data dependencies (normal arrowhead)
3. Adds edges for control dependencies (tee arrowhead)
4. Renders to PDF or DOT format with cleanup

#### NetworkX Path (GraphML)

At [src/visualizer/visualizer.py:67-81](), the visualizer uses `nx.DiGraph()` for GraphML output:

1. Creates nodes with label attributes
2. Adds edges with dependency type metadata
3. Writes GraphML using `nx.write_graphml()`

The NetworkX path is recommended for large graphs due to superior rendering performance.

**Sources:** [src/visualizer/visualizer.py:48-82]()

---

## chakra_jsonizer

### Purpose

The `chakra_jsonizer` tool converts binary protobuf traces to human-readable JSON format for debugging and manual inspection.

**Command Syntax:**
```bash
chakra_jsonizer \
    --input_filename /path/to/chakra_et \
    --output_filename /path/to/output.json
```

**Sources:** [USER_GUIDE.md:109-116](), [src/jsonizer/jsonizer.py:15-23]()

---

### Conversion Architecture

```mermaid
graph TB
    INPUT["Protobuf .et File"]
    READER["openFileRd<br/>third_party/utils/protolib"]
    
    GM["GlobalMetadata<br/>et_def_pb2.GlobalMetadata"]
    NODE["Node<br/>et_def_pb2.Node"]
    
    DECODER["decodeMessage<br/>third_party/utils/protolib"]
    
    MSG2JSON["MessageToJson<br/>google.protobuf.json_format"]
    
    JSON_FILE["JSON Output File"]
    
    INPUT --> READER
    READER --> DECODER
    
    DECODER --> GM
    DECODER --> NODE
    
    GM --> MSG2JSON
    NODE --> MSG2JSON
    
    MSG2JSON --> JSON_FILE
```

The jsonizer uses Google's protobuf JSON formatter to perform the conversion, ensuring standard JSON representation of all protobuf fields.

**Sources:** [src/jsonizer/jsonizer.py:1-38]()

---

### Implementation Details

The `main()` function at [src/jsonizer/jsonizer.py:15-37]() implements a straightforward conversion pipeline:

1. **Open trace file** (line 25): Uses `open_file_rd()` to read the binary protobuf file
2. **Decode metadata** (line 29-30): Reads and converts `GlobalMetadata` to JSON
3. **Stream nodes** (line 31-32): Iteratively decodes each `Node` and converts to JSON
4. **Write output** (line 27-33): Writes JSON strings to output file

The tool processes nodes sequentially without loading the entire trace into memory, enabling efficient handling of large traces.

**Sources:** [src/jsonizer/jsonizer.py:15-37]()

---

### Output Format

The JSON output consists of:
- One `GlobalMetadata` JSON object at the beginning
- Multiple `Node` JSON objects, one per line or concatenated

Each node includes all protobuf fields such as `id`, `name`, `type`, `data_deps`, `ctrl_deps`, `duration_micros`, and type-specific attributes.

**Sources:** [src/jsonizer/jsonizer.py:28-33](), [USER_GUIDE.md:109-116]()

---

## chakra_timeline_visualizer

### Purpose

The `chakra_timeline_visualizer` tool creates Chrome Tracing format visualizations from simulator output, showing when operators execute on different NPUs. This serves as a reference implementation for visualizing Chakra trace simulations.

**Command Syntax:**
```bash
chakra_timeline_visualizer \
    --input_filename /path/to/input.csv \
    --output_filename /path/to/output.json \
    --num_npus 4 \
    --npu_frequency 1.5GHz
```

The output can be viewed in Chrome at `chrome://tracing`.

**Sources:** [USER_GUIDE.md:118-136](), [src/timeline_visualizer/timeline_visualizer.py:142-149]()

---

### Input CSV Format

The simulator must produce CSV output in this format:

```csv
issue,npu_id=0,curr_cycle=1000,node_id=1,node_name=COMP_NODE_1
callback,npu_id=0,curr_cycle=1050,node_id=1,node_name=COMP_NODE_1
issue,npu_id=1,curr_cycle=1020,node_id=2,node_name=COMM_SEND_NODE_2
callback,npu_id=1,curr_cycle=1080,node_id=2,node_name=COMM_SEND_NODE_2
```

Each row represents either:
- **issue**: When an operator starts execution
- **callback**: When an operator completes execution

**Sources:** [USER_GUIDE.md:120-124](), [src/timeline_visualizer/timeline_visualizer.py:85-96]()

---

### Timeline Processing Architecture

```mermaid
graph TB
    CSV["CSV Input<br/>Simulation Results"]
    
    PARSER["parse_event()<br/>timeline_visualizer.py:85-96"]
    
    TRACE_DICT["trace_dict<br/>{npu_id: {node_id: [name, cycle]}}"]
    
    ISSUE["Issue Event<br/>Store start time"]
    CALLBACK["Callback Event<br/>Calculate duration"]
    
    TID_ASSIGN["get_tid()<br/>timeline_visualizer.py:72-82"]
    
    TID_ENUM["TID Enum<br/>LOCAL_MEMORY=1<br/>REMOTE_MEMORY=2<br/>COMP=3<br/>COMM=4"]
    
    TRACE_EVENT["Trace Event<br/>{pid, tid, ts, dur, ph, name}"]
    
    CHROME_JSON["Chrome Tracing JSON"]
    
    CSV --> PARSER
    PARSER --> ISSUE
    PARSER --> CALLBACK
    
    ISSUE --> TRACE_DICT
    TRACE_DICT --> CALLBACK
    
    CALLBACK --> TID_ASSIGN
    TID_ASSIGN --> TID_ENUM
    
    TID_ENUM --> TRACE_EVENT
    TRACE_EVENT --> CHROME_JSON
```

The visualizer processes events in chronological order, matching issue/callback pairs to compute operator durations.

**Sources:** [src/timeline_visualizer/timeline_visualizer.py:85-133]()

---

### Node Classification

The `TID` enum at [src/timeline_visualizer/timeline_visualizer.py:10-24]() defines thread IDs for categorizing nodes:

```python
class TID(IntEnum):
    LOCAL_MEMORY = 1    # MEM_LOAD_NODE/MEM_STORE_NODE (LOCAL_MEMORY)
    REMOTE_MEMORY = 2   # MEM_LOAD_NODE/MEM_STORE_NODE (REMOTE_MEMORY)
    COMP = 3            # COMP_NODE
    COMM = 4            # COMM_SEND_NODE/COMM_RECV_NODE/COMM_COLL_NODE
```

Classification functions at [src/timeline_visualizer/timeline_visualizer.py:46-82]():
- `is_local_mem_node()`: Checks for local memory operations
- `is_remote_mem_node()`: Checks for remote memory operations
- `is_comp_node()`: Checks for compute operations
- `is_comm_node()`: Checks for communication operations
- `get_tid()`: Returns appropriate TID based on node name

**Sources:** [src/timeline_visualizer/timeline_visualizer.py:10-82]()

---

### Time Conversion

The `get_trace_events()` function at [src/timeline_visualizer/timeline_visualizer.py:98-133]() converts cycles to time:

1. **Issue cycle** (line 108): Stored when operator starts
2. **Duration calculation** (line 114): `callback_cycle - issue_cycle`
3. **Cycle to time** (line 113-115):
   - `issued_ms = (issued_cycle / npu_frequency) / 1_000`
   - `duration_in_ms = duration_in_cycles / (npu_frequency * 1_000)`

The `npu_frequency` parameter is specified in MHz, requiring division by 1,000 to convert to milliseconds.

**Sources:** [src/timeline_visualizer/timeline_visualizer.py:98-133]()

---

### Chrome Tracing Output Format

The `write_trace_events()` function at [src/timeline_visualizer/timeline_visualizer.py:136-139]() creates the Chrome Tracing JSON structure:

```json
{
  "meta_user": "aras",
  "traceEvents": [
    {
      "pid": 0,           // NPU ID
      "tid": 3,           // Thread ID (COMP)
      "ts": 666.67,       // Start time in ms
      "dur": 33.33,       // Duration in ms
      "ph": "X",          // Phase (complete event)
      "name": "COMP_NODE_1",
      "args": {"ms": 33.33}
    }
  ],
  "meta_cpu_count": 4
}
```

Each trace event uses:
- **pid** (process ID): NPU identifier
- **tid** (thread ID): Node type category
- **ts** (timestamp): Start time in microseconds
- **dur** (duration): Execution duration in microseconds
- **ph** (phase): "X" for complete events
- **name**: Operator name
- **args**: Additional metadata

**Sources:** [src/timeline_visualizer/timeline_visualizer.py:136-139](), [USER_GUIDE.md:135-136]()

---

## Testing

All three tools are tested in the end-to-end CI workflow at [.github/workflows/end_to_end_tests.yml:38-56]():

```yaml
- name: Test chakra_visualizer Without Arguments
  run: chakra_visualizer || [ $? -eq 2 ]

- name: Test chakra_jsonizer Without Arguments
  run: chakra_jsonizer || [ $? -eq 2 ]

- name: Test chakra_timeline_visualizer Without Arguments
  run: chakra_timeline_visualizer || [ $? -eq 2 ]
```

These tests verify that the CLI tools are properly installed and return the expected exit code (2) when invoked without required arguments.

**Sources:** [.github/workflows/end_to_end_tests.yml:38-56]()

---

## Common Usage Patterns

### Debugging Trace Structure
```bash
# Convert to human-readable JSON for inspection
chakra_jsonizer \
    --input_filename trace.et \
    --output_filename trace.json

# Visualize as graph for dependency analysis
chakra_visualizer \
    --input_filename trace.et \
    --output_filename trace.graphml
```

### Validating Simulation Results
```bash
# Create timeline visualization
chakra_timeline_visualizer \
    --input_filename simulation.csv \
    --output_filename timeline.json \
    --num_npus 4 \
    --npu_frequency 1500

# Open in Chrome at chrome://tracing to verify execution timeline
```

### Publication Figures
```bash
# Generate PDF for small traces
chakra_visualizer \
    --input_filename trace.et \
    --output_filename figure.pdf

# For large traces, use GraphML and render with specialized tools
chakra_visualizer \
    --input_filename large_trace.et \
    --output_filename large_trace.graphml
```

**Sources:** [USER_GUIDE.md:100-136]()

---

# Page: Data Structures and Models

# Data Structures and Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/converter/pytorch_converter.py](src/converter/pytorch_converter.py)
- [src/converter/pytorch_node.py](src/converter/pytorch_node.py)
- [src/trace_link/kineto_operator.py](src/trace_link/kineto_operator.py)
- [src/trace_link/unique_id_assigner.py](src/trace_link/unique_id_assigner.py)
- [tests/converter/test_pytorch_converter.py](tests/converter/test_pytorch_converter.py)
- [tests/trace_link/test_kineto_operator.py](tests/trace_link/test_kineto_operator.py)

</details>



This page provides reference documentation for the key data structures and models used throughout the Chakra trace processing framework. These structures serve as intermediate representations that enable trace ingestion, processing, and transformation from various sources into a unified format.

## Overview

Chakra employs four categories of data structures:

1. **Protobuf Schema Structures** - `ChakraNode`, `GlobalMetadata`, `AttributeProto` defined in `et_def.proto`
2. **PyTorch Trace Structures** - `PyTorchNode`, `PyTorchNodeType`, `PyTorchTensor` for host trace representation
3. **Kineto Device Structures** - `KinetoOperator` for device trace events
4. **Processing Utilities** - `UniqueIdAssigner` for ID management during trace linking

These structures enable Chakra's core functionality of merging heterogeneous trace data into coherent execution graphs suitable for simulation.

## Complete Data Structure Reference

| Structure | Module | Purpose | Detailed Documentation |
|-----------|--------|---------|----------------------|
| `ChakraNode` | `et_def_pb2` | Protobuf node message for execution trace | Section 6.3 |
| `GlobalMetadata` | `et_def_pb2` | Protobuf metadata message for trace files | Section 6.3 |
| `AttributeProto` | `et_def_pb2` | Protobuf attribute container (aliased as `ChakraAttr`) | Section 6.3 |
| `PyTorchNode` | `pytorch_node.py` | Host execution trace node representation | Section 6.2 |
| `PyTorchNodeType` | `pytorch_node.py` | Enum for node type classification | Section 6.2 |
| `PyTorchTensor` | `pytorch_tensor.py` | Tensor metadata structure | Section 6.2 |
| `KinetoOperator` | `kineto_operator.py` | Device trace event representation | Section 6.1 |
| `UniqueIdAssigner` | `unique_id_assigner.py` | ID assignment and mapping utility | Section 6.4 |

**Sources:** [src/converter/pytorch_converter.py:5-21](), [src/converter/pytorch_node.py:1-282](), [src/trace_link/kineto_operator.py:1-181](), [src/trace_link/unique_id_assigner.py:1-66]()

## Data Structure Relationships and Data Flow

### Trace Processing Pipeline with Actual Classes

```mermaid
graph TB
    subgraph "Input_Representations"
        KO["KinetoOperator<br/>(kineto_operator.py)"]
        PTN["PyTorchNode<br/>(pytorch_node.py)"]
        PTT["PyTorchTensor<br/>(pytorch_tensor.py)"]
    end
    
    subgraph "Processing_Layer"
        TL["TraceLinker.link()<br/>(trace_linker.py)"]
        PTC["PyTorchConverter.convert()<br/>(pytorch_converter.py)"]
        UIA["UniqueIdAssigner<br/>(unique_id_assigner.py)"]
    end
    
    subgraph "Output_Format"
        CN["ChakraNode<br/>(et_def.proto)"]
        GM["GlobalMetadata<br/>(et_def.proto)"]
        AP["AttributeProto<br/>(et_def.proto)"]
    end
    
    KO --> TL
    PTN --> TL
    PTT --> PTC
    UIA --> TL
    UIA --> PTC
    TL --> PTC
    PTC --> CN
    PTC --> GM
    CN --> AP
```

**Sources:** [src/trace_link/kineto_operator.py:1-181](), [src/converter/pytorch_node.py:1-282](), [src/converter/pytorch_converter.py:1-777](), [src/trace_link/unique_id_assigner.py:1-66]()

## Protobuf Schema Structures

The Chakra protobuf schema defines the unified execution trace format. All traces are ultimately converted to these structures before serialization to `.et` files.

### Protobuf Message Types

| Message Type | Purpose | Key Fields | Defined In |
|--------------|---------|------------|------------|
| `GlobalMetadata` | Trace file header | `attr` (list of AttributeProto) | `et_def.proto` |
| `Node` (ChakraNode) | Execution graph node | `id`, `name`, `type`, `data_deps`, `duration_micros`, `inputs`, `outputs`, `attr` | `et_def.proto` |
| `AttributeProto` | Generic attribute container | `name`, typed value fields (`int64_val`, `uint64_val`, `string_val`, `bool_val`) | `et_def.proto` |

### ChakraNode Types

The `Node.type` field uses these enum constants defined in `et_def_pb2`:

| Constant | Value | Description | Usage |
|----------|-------|-------------|-------|
| `COMP_NODE` | 0 | Computation operation | Default for CPU/GPU compute operations |
| `COMM_SEND_NODE` | 1 | Point-to-point send | NCCL send operations |
| `COMM_RECV_NODE` | 2 | Point-to-point receive | NCCL recv operations |
| `COMM_COLL_NODE` | 3 | Collective communication | All-reduce, all-gather, broadcast, etc. |
| `METADATA_NODE` | 4 | Metadata operation | Process group initialization |

### Collective Communication Types

For `COMM_COLL_NODE` nodes, the `comm_type` attribute specifies the collective operation:

| Constant | Value | Operation | Pattern |
|----------|-------|-----------|---------|
| `ALL_REDUCE` | 0 | All-reduce | All ranks contribute and receive result |
| `ALL_TO_ALL` | 1 | All-to-all | Full data exchange between ranks |
| `ALL_GATHER` | 2 | All-gather | Gather from all ranks to all ranks |
| `REDUCE_SCATTER` | 3 | Reduce-scatter | Reduce then scatter result chunks |
| `BROADCAST` | 4 | Broadcast | One rank sends to all |

**Sources:** [src/converter/pytorch_converter.py:5-21](), [src/converter/pytorch_converter.py:367-403]()

### ChakraNode Structure Diagram

```mermaid
classDiagram
    class ChakraNode {
        +int64 id
        +string name
        +NodeType type
        +repeated int64 ctrl_deps
        +repeated int64 data_deps
        +uint64 duration_micros
        +TensorProto inputs
        +TensorProto outputs
        +repeated AttributeProto attr
        +uint64 start_time_micros
    }
    
    class GlobalMetadata {
        +repeated AttributeProto attr
    }
    
    class AttributeProto {
        +string name
        +int64 int64_val
        +uint64 uint64_val
        +string string_val
        +bool bool_val
    }
    
    class TensorProto {
        +string values
        +string shapes
        +string types
    }
    
    ChakraNode --> AttributeProto : "attr"
    ChakraNode --> TensorProto : "inputs/outputs"
    GlobalMetadata --> AttributeProto : "attr"
```

**Sources:** [src/converter/pytorch_converter.py:294-327]()

## PyTorch Trace Structures

### PyTorchNode Class

The `PyTorchNode` class represents nodes in PyTorch execution traces before conversion to protobuf format. It supports multiple schema versions for backward compatibility.

#### PyTorchNode Attributes

| Attribute | Type | Description | Populated By |
|-----------|------|-------------|--------------|
| `id` | `int` | Unique node identifier | JSON trace data |
| `name` | `str` | Operation name | JSON trace data |
| `parent` | `int` | Parent node ID (control dependency) | `ctrl_deps` field |
| `inputs` | `Dict` | Input tensor metadata (`values`, `shapes`, `types`) | JSON trace data |
| `outputs` | `Dict` | Output tensor metadata | JSON trace data |
| `inclusive_dur` | `Optional[float]` | Total duration including children | JSON trace data |
| `exclusive_dur` | `float` | Duration of operation alone | JSON trace data |
| `ts` | `Optional[float]` | Start timestamp | JSON trace data |
| `inter_thread_dep` | `Any` | Inter-thread dependency ID | JSON trace data |
| `sync_dep` | `List` | Synchronization dependencies | Added by `TraceLinker` |
| `cat` | `Any` | Category (GPU ops only) | JSON trace data |
| `stream` | `int` | CUDA stream ID | JSON trace data |
| `pg_name` | `str` | Process group name for collectives | JSON trace data |
| `children` | `List[PyTorchNode]` | Child nodes in control flow | Constructed by converter |
| `gpu_children` | `List[PyTorchNode]` | GPU child nodes specifically | Constructed by converter |
| `record_param_comms_node` | `Optional[PyTorchNode]` | Associated metadata node | Constructed by converter |
| `nccl_node` | `Optional[PyTorchNode]` | Associated NCCL kernel node | Constructed by converter |

**Sources:** [src/converter/pytorch_node.py:25-282]()

### PyTorchNodeType Enum

The `PyTorchNodeType` enum classifies nodes for processing decisions:

```python
class PyTorchNodeType(Enum):
    CPU_OP = 1      # CPU operation
    GPU_OP = 2      # GPU operation  
    LABEL = 3       # Non-operator node (labels)
    METADATA = 4    # Metadata node (e.g., process group init)
```

Classification logic in `PyTorchNode.get_op_type()`:
1. If name contains `"process_group:init"` → `METADATA`
2. If `is_gpu_op()` returns True (has `cat` attribute) → `GPU_OP`
3. If has `op_schema` or `outputs` attributes → `CPU_OP`
4. Otherwise → `LABEL`

**Sources:** [src/converter/pytorch_node.py:8-23](), [src/converter/pytorch_node.py:124-139]()

### PyTorchNode Relationship Management

```mermaid
graph TD
    PTN["PyTorchNode"]
    PTN --> |"parent (int)"| ParentNode["Parent PyTorchNode"]
    PTN --> |"children: List"| ChildNodes["Child PyTorchNodes"]
    PTN --> |"gpu_children: List"| GPUChildren["GPU Child PyTorchNodes"]
    PTN --> |"record_param_comms_node"| RecordNode["Metadata Node"]
    PTN --> |"nccl_node"| NCCLNode["NCCL Kernel Node"]
    
    Methods["Methods"]
    Methods --> AddChild["add_child(child_node)"]
    Methods --> AddGPUChild["add_gpu_child(gpu_child_node)"]
    Methods --> IsGPUOp["is_gpu_op()"]
    Methods --> IsNCCLOp["is_nccl_op()"]
    Methods --> IsRecordParamComms["is_record_param_comms_op()"]
```

**Sources:** [src/converter/pytorch_node.py:176-214]()

### PyTorchTensor Structure

The `PyTorchTensor` class represents tensor metadata with a 6-element tuple structure:

| Index | Property | Type | Description |
|-------|----------|------|-------------|
| 0 | `tensor_id` | `int` | Unique tensor identifier |
| 1 | `storage_id` | `int` | Storage location identifier |
| 2 | `offset` | `int` | Offset within storage |
| 3 | `num_elem` | `int` | Number of elements in tensor |
| 4 | `elem_bytes` | `int` | Bytes per element (data type size) |
| 5 | *(reserved)* | `int` | Additional metadata |

The `PyTorchNode.comm_size` property uses `PyTorchTensor` to calculate communication sizes by multiplying `num_elem * elem_bytes` for all tensor inputs.

**Sources:** [src/converter/pytorch_node.py:212-233](), [tests/converter/test_pytorch_tensor.py:4-60]()

## Kineto Device Trace Structures

The `KinetoOperator` class represents individual events from Kineto device traces. For detailed documentation, see [KinetoOperator and Device Traces](6.1).

### KinetoOperator Key Attributes

| Attribute | Type | Description | Source Field |
|-----------|------|-------------|--------------|
| `id` | `Optional[int]` | Operator identifier | `id` |
| `category` | `str` | Event category | `cat` |
| `name` | `str` | Event name | `name` |
| `timestamp` | `int` | Start time in microseconds | `ts` |
| `inclusive_dur` | `int` | Total duration including children | `dur` |
| `exclusive_dur` | `int` | Duration excluding children | `dur` |
| `correlation` | `int` | Correlation ID for CPU-GPU linking | `args.correlation` |
| `stream` | `Optional[int]` | CUDA stream ID | `args.stream` |
| `rf_id` | `Optional[int]` | Record function ID | `args.Record function id` |
| `external_id` | `int` | External ID for linking | `args.External id` |
| `host_op` | `Optional[PyTorchOperator]` | Linked host operation | Set by `TraceLinker` |
| `parent_host_op_id` | `Optional[int]` | Parent host operation ID | Set by `TraceLinker` |
| `sync_dep` | `List[KinetoOperator]` | Synchronization dependencies | Set by `TraceLinker` |

**Sources:** [src/trace_link/kineto_operator.py:6-58]()

### KinetoOperator Classification Methods

```mermaid
graph TB
    KO["KinetoOperator"]
    
    KO --> IsCPU["is_cpu_op()<br/>category in {cpu_op, user_annotation}"]
    KO --> IsCUDARuntime["is_cuda_runtime_op()<br/>category == cuda_runtime"]
    KO --> IsCUDADriver["is_cuda_driver_op()<br/>category == cuda_driver"]
    KO --> IsAC2G["is_ac2g_op()<br/>category == ac2g"]
    KO --> IsKernelLaunch["is_kernel_launch_op()<br/>cudaLaunchKernel, cuLaunchKernel, etc."]
    KO --> IsGPUOp["is_gpu_op()<br/>category in {kernel, gpu_memcpy}"]
    KO --> IsInterGPUComms["is_inter_gpu_comms_op()<br/>ncclDevKernel in name"]
```

**Sources:** [src/trace_link/kineto_operator.py:76-181]()

## Processing Utilities

### UniqueIdAssigner

The `UniqueIdAssigner` class provides consistent ID management during trace linking and conversion. For detailed documentation, see [UniqueIdAssigner](6.4).

#### UniqueIdAssigner Methods

| Method | Signature | Purpose | Returns |
|--------|-----------|---------|---------|
| `assign_or_retrieve_id()` | `(original_id: int) -> int` | Get or create unique ID for original ID | New unique ID |
| `generate_new_id()` | `() -> int` | Generate new ID without original ID | New unique ID |
| `lookup_new_id()` | `(original_id: int) -> int` | Lookup existing mapping | Unique ID or original if not found |

#### Internal State

- `next_id: int` - Counter for next available unique ID (starts at 0)
- `original_to_new_ids: Dict[int, int]` - Mapping from original to unique IDs

**Sources:** [src/trace_link/unique_id_assigner.py:4-66]()

### UniqueIdAssigner Usage Pattern

```mermaid
stateDiagram-v2
    [*] --> Init: "UniqueIdAssigner()"
    Init --> Ready: "next_id = 0<br/>original_to_new_ids = {}"
    
    Ready --> CheckMapping: "assign_or_retrieve_id(original_id)"
    CheckMapping --> ReturnExisting: "ID in mapping"
    CheckMapping --> CreateNew: "ID not in mapping"
    
    CreateNew --> StoreMapping: "original_to_new_ids[original_id] = next_id"
    StoreMapping --> IncrementCounter: "next_id += 1"
    IncrementCounter --> ReturnNewID
    
    Ready --> GenerateID: "generate_new_id()"
    GenerateID --> IncrementCounter2: "next_id += 1"
    IncrementCounter2 --> ReturnGeneratedID
    
    ReturnExisting --> Ready
    ReturnNewID --> Ready
    ReturnGeneratedID --> Ready
```

**Sources:** [src/trace_link/unique_id_assigner.py:19-66]()

## Data Type Mappings

### PyTorchNode Data Type Size Mapping

The `PyTorchNode.get_data_type_size()` static method maps tensor data type strings to byte sizes:

| Data Type String | Size (bytes) | Description |
|------------------|--------------|-------------|
| `Tensor(float32)`, `Tensor(float)` | 4 | 32-bit floating point |
| `Tensor(float64)`, `Tensor(double)` | 8 | 64-bit floating point |
| `Tensor(float16)`, `Tensor(half)` | 2 | 16-bit floating point |
| `Tensor(bfloat16)`, `Tensor(c10::BFloat16)` | 2 | Brain floating point |
| `Tensor(complex64)` | 8 | 64-bit complex number |
| `Tensor(complex128)` | 16 | 128-bit complex number |
| `Tensor(int8)` | 1 | 8-bit signed integer |
| `Tensor(uint8)`, `Tensor(unsigned char)` | 1 | 8-bit unsigned integer |
| `Tensor(int16)`, `Tensor(short)` | 2 | 16-bit signed integer |
| `Tensor(int32)`, `Tensor(int)` | 4 | 32-bit signed integer |
| `Tensor(int64)`, `Tensor(long)`, `Tensor(long int)` | 8 | 64-bit signed integer |
| `Tensor(c10::Half)` | 2 | C10 half precision |

**Sources:** [src/converter/pytorch_node.py:234-282]()

## Data Validation and Integrity

### PyTorchTensor Validation

Based on the test structure, `PyTorchTensor` implements validation for its 6-element data format:

| Element Index | Property | Purpose |
|---------------|----------|---------|
| 0 | `tensor_id` | Unique tensor identifier |
| 1 | `storage_id` | Storage location identifier |
| 2 | `offset` | Offset within storage |
| 3 | `num_elem` | Number of elements |
| 4 | `elem_bytes` | Bytes per element |
| 5 | *(reserved)* | Additional metadata |

The validation ensures:
- Exactly 6 elements in the tensor data
- All elements are integers
- Valid storage IDs (non-zero)

**Sources:** [tests/converter/test_pytorch_tensor.py:4-60]()

### KinetoOperator Initialization and Defaults

The `KinetoOperator` constructor handles missing or optional fields gracefully:

| Field | Default Value | Source |
|-------|---------------|--------|
| `id` | `None` | Optional field |
| `category` | `""` | Empty string if missing |
| `name` | `""` | Empty string if missing |
| `inclusive_dur` | `0` | Zero duration if missing |
| `external_id` | `-1` | Invalid marker if missing |
| `correlation` | `-1` | Invalid marker if missing |

**Sources:** [src/trace_link/kineto_operator.py:32-57]()

---

# Page: KinetoOperator and Device Traces

# KinetoOperator and Device Traces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/trace_link/kineto_operator.py](src/trace_link/kineto_operator.py)
- [src/trace_link/unique_id_assigner.py](src/trace_link/unique_id_assigner.py)
- [tests/trace_link/test_kineto_operator.py](tests/trace_link/test_kineto_operator.py)

</details>



This document covers the `KinetoOperator` class and device trace processing components within Chakra's trace linking system. The `KinetoOperator` class serves as the fundamental data structure for representing individual operations captured in Kineto device traces, while `ChakraDeviceTraceLoader` handles the loading and processing of these traces for integration with host execution traces.

For information about host trace processing and PyTorch data structures, see [PyTorch Data Structures](#5.2). For details on the complete trace linking workflow, see [Trace Linking System](#3.1).

## KinetoOperator Class Overview

The `KinetoOperator` class represents a single operator captured in a Kineto trace, which contains detailed timing and metadata information about operations executed on both CPU and GPU devices. This class serves as the bridge between raw Kineto trace data and Chakra's unified trace representation.

### KinetoOperator Data Structure

```mermaid
classDiagram
    class KinetoOperator {
        +Optional[int] id
        +str category
        +str name
        +Optional[str] phase
        +int inclusive_dur
        +int exclusive_dur
        +int timestamp
        +int external_id
        +int ev_idx
        +int tid
        +Optional[PyTorchOperator] host_op
        +Optional[int] parent_host_op_id
        +Optional[int] inter_thread_dep
        +List[KinetoOperator] sync_dep
        +Optional[int] stream
        +Optional[int] rf_id
        +int correlation
        +Optional[str] pg_name
        
        +__init__(kineto_op: Dict[str, Any])
        +__repr__() str
        +is_cpu_op() bool
        +is_cuda_runtime_op() bool
        +is_cuda_driver_op() bool
        +is_ac2g_op() bool
        +is_kernel_launch_op() bool
        +is_gpu_op() bool
        +is_inter_gpu_comms_op() bool
    }
    
    class PyTorchOperator {
        <<external>>
    }
    
    KinetoOperator --> PyTorchOperator : host_op
    KinetoOperator --> KinetoOperator : sync_dep
```

Sources: [src/trace_link/kineto_operator.py:6-181]()

The `KinetoOperator` class contains comprehensive metadata about each traced operation:

| Attribute | Type | Description |
|-----------|------|-------------|
| `id` | `Optional[int]` | Unique identifier of the operator |
| `category` | `str` | Operation category (e.g., "cpu_op", "kernel", "cuda_runtime") |
| `name` | `str` | Operation name (e.g., "cudaLaunchKernel", "aten::add") |
| `inclusive_dur` | `int` | Total duration including child operations |
| `exclusive_dur` | `int` | Duration excluding child operations |
| `timestamp` | `int` | Start time in microseconds |
| `correlation` | `int` | Identifier linking CPU launcher and GPU operations |
| `stream` | `Optional[int]` | CUDA stream identifier |
| `tid` | `int` | Thread identifier |

Sources: [src/trace_link/kineto_operator.py:10-30](), [src/trace_link/kineto_operator.py:40-57]()

## Operator Classification Methods

The `KinetoOperator` class provides several classification methods to categorize operations based on their execution context and hardware target:

### Operation Category Classification

```mermaid
flowchart TD
    A["KinetoOperator"] --> B["is_cpu_op()"]
    A --> C["is_cuda_runtime_op()"]
    A --> D["is_cuda_driver_op()"]
    A --> E["is_gpu_op()"]
    A --> F["is_kernel_launch_op()"]
    A --> G["is_ac2g_op()"]
    A --> H["is_inter_gpu_comms_op()"]
    
    B --> B1["category: 'cpu_op', 'user_annotation'<br/>excludes: 'ProfilerStep'"]
    C --> C1["category: 'cuda_runtime'"]
    D --> D1["category: 'cuda_driver'"]
    E --> E1["category: 'kernel', 'gpu_memcpy'"]
    F --> F1["CUDA/HIP launch operations<br/>cuLaunchKernel, cudaMemcpy, etc."]
    G --> G1["category: 'ac2g'<br/>(arrows CPU to GPU)"]
    H --> H1["name contains: 'ncclDevKernel'"]
```

Sources: [src/trace_link/kineto_operator.py:76-181]()

### Key Classification Logic

The classification methods implement specific rules for categorizing operations:

- **CPU Operations**: Categories `cpu_op` and `user_annotation`, excluding operations named `ProfilerStep`
- **CUDA Runtime/Driver**: Direct category matching for `cuda_runtime` and `cuda_driver`
- **Kernel Launch Operations**: CUDA/HIP launch functions like `cuLaunchKernel`, `cudaLaunchKernel`, `cudaMemcpy`, and their async variants
- **GPU Operations**: Categories `kernel` and `gpu_memcpy` for device-side execution
- **Inter-GPU Communications**: Operations containing `ncclDevKernel` in their name

Sources: [src/trace_link/kineto_operator.py:88-93](), [src/trace_link/kineto_operator.py:138-159](), [src/trace_link/kineto_operator.py:168-180]()

## Device Trace Loading Process

The `ChakraDeviceTraceLoader` class orchestrates the loading and processing of Kineto device traces, transforming raw JSON trace data into structured `KinetoOperator` objects and organizing them for trace linking.

### Device Trace Processing Pipeline

```mermaid
flowchart LR
    A["JSON Trace File"] --> B["read_dictionary_from_json_file()"]
    B --> C["Create KinetoOperator objects"]
    C --> D["construct_dev_data_structures()"]
    D --> E["calculate_exclusive_dur()"]
    E --> F["Return organized data structures"]
    
    D --> G["kineto_cpu_ops"]
    D --> H["kineto_gpu_ops"]
    D --> I["kineto_correlation_cuda_runtime_map"]
    D --> J["kineto_tid_ops_map"]
    D --> K["kineto_rf_id_to_kineto_op_map"]
```

Sources: [src/trace_link/chakra_device_trace_loader.py:13-75]()

### Data Structure Organization

The loader creates multiple data structures to support efficient trace linking:

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `kineto_cpu_ops` | `List[KinetoOperator]` | All CPU operations |
| `kineto_gpu_ops` | `List[KinetoOperator]` | All GPU operations |
| `kineto_tid_ops_map` | `Dict[int, List[KinetoOperator]]` | Operations grouped by thread ID |
| `kineto_correlation_cuda_runtime_map` | `Dict[int, KinetoOperator]` | Correlation ID to runtime operation mapping |
| `kineto_rf_id_to_kineto_op_map` | `Dict[int, KinetoOperator]` | Record function ID to operation mapping |

Sources: [src/trace_link/chakra_device_trace_loader.py:96-103](), [src/trace_link/chakra_device_trace_loader.py:160-175]()

### Exclusive Duration Calculation

The loader calculates exclusive durations for CPU operations using parallel processing to determine the time spent exclusively in each operation, excluding child operation overhead:

```mermaid
sequenceDiagram
    participant L as ChakraDeviceTraceLoader
    participant T as ThreadPoolExecutor
    participant W as Worker Thread
    
    L->>+T: Submit process_ops_for_thread tasks
    T->>+W: Process operations for thread
    W->>W: Sort ops by timestamp and duration
    W->>W: Identify overlapping child operations
    W->>W: Merge overlapping intervals
    W->>W: Calculate exclusive_dur = inclusive_dur - overlaps
    W->>-T: Return processed operations
    T->>-L: All threads complete
    L->>L: Update exclusive_dur for all operations
```

Sources: [src/trace_link/chakra_device_trace_loader.py:177-235](), [src/trace_link/chakra_device_trace_loader.py:190-228]()

## Integration with Trace Linking

The `KinetoOperator` objects and organized data structures are consumed by the trace linking system to correlate device operations with host execution traces. Key integration points include:

### Correlation Mechanisms

- **External ID Mapping**: Links device operations to host operations via `external_id` field
- **Record Function ID**: Maps operations using PyTorch's record function identifiers  
- **Correlation ID**: Links CUDA runtime operations to their corresponding GPU kernels
- **Thread ID Organization**: Groups operations by execution thread for dependency analysis

Sources: [src/trace_link/chakra_device_trace_loader.py:114-128](), [src/trace_link/chakra_device_trace_loader.py:155-158]()

### Timing Boundary Calculation

The loader calculates process and thread timing boundaries to establish execution context:

```mermaid
graph TB
    A["Process Operations"] --> B["Update process_start_time = min(timestamps)"]
    A --> C["Update process_end_time = max(timestamp + duration)"]
    A --> D["Update thread timing boundaries"]
    
    D --> E["thread_start_time = min(thread_timestamps)"]
    D --> F["thread_end_time = max(thread_timestamp + duration)"]
    
    B --> G["kineto_process_start_time"]
    C --> H["kineto_process_end_time"]
    E --> I["kineto_thread_info[tid][0]"]
    F --> J["kineto_thread_info[tid][1]"]
```

Sources: [src/trace_link/chakra_device_trace_loader.py:147-153]()

The processed device trace data provides the foundation for correlating GPU operations with their CPU launchers and establishing complete execution dependencies across the host-device boundary in Chakra's unified trace representation.

---

# Page: PyTorch Data Structures

# PyTorch Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cpp_lint.yml](.github/workflows/cpp_lint.yml)
- [.github/workflows/python_lint.yml](.github/workflows/python_lint.yml)
- [requirements-dev.txt](requirements-dev.txt)
- [src/converter/pytorch_converter.py](src/converter/pytorch_converter.py)
- [src/converter/pytorch_node.py](src/converter/pytorch_node.py)
- [tests/converter/test_pytorch_converter.py](tests/converter/test_pytorch_converter.py)
- [tests/converter/test_pytorch_tensor.py](tests/converter/test_pytorch_tensor.py)

</details>



This document covers the core data structures used to represent PyTorch execution trace elements during the conversion process from JSON format to Chakra protobuf format. These structures serve as intermediate representations that capture the essential properties of PyTorch operations, tensors, and their relationships.

For information about the conversion process that uses these data structures, see [Format Conversion System](#3.2). For details about the protobuf output format, see [API Reference](#7).

## Overview

The PyTorch data structures in Chakra form the backbone of the trace conversion pipeline. They provide a structured way to represent execution trace nodes, classify operation types, and manage tensor metadata during the transformation from raw JSON traces to the standardized Chakra format.

```mermaid
graph TD
    subgraph "JSON Input"
        A["Raw JSON Trace Data"]
    end
    
    subgraph "PyTorch Data Structures"
        B["PyTorchNode"]
        C["PyTorchNodeType"]
        D["PyTorchTensor"]
    end
    
    subgraph "Protobuf Output"
        E["ChakraNode"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
```

**PyTorch Data Structure Architecture**

Sources: [src/converter/pytorch_node.py:1-282](), [src/converter/pytorch_converter.py:21-21]()

## PyTorchNode Class

The `PyTorchNode` class is the primary data structure representing individual operations in a PyTorch execution trace. It encapsulates both the operation metadata and the relationships between operations.

### Core Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `id` | int | Unique identifier for the node |
| `name` | str | Operation name (e.g., "aten::add", "ncclKernel") |
| `parent` | int | Parent node ID for control dependencies |
| `inputs` | Dict | Input tensor values, shapes, and types |
| `outputs` | Dict | Output tensor values, shapes, and types |
| `exclusive_dur` | float | Exclusive execution duration in microseconds |
| `ts` | float | Timestamp of operation start |
| `stream` | int | CUDA stream identifier for GPU operations |

### Relationship Management

```mermaid
graph TD
    subgraph "PyTorchNode Relationships"
        A["PyTorchNode"]
        B["children: List[PyTorchNode]"]
        C["gpu_children: List[PyTorchNode]"]
        D["data_deps: List[PyTorchNode]"]
        E["record_param_comms_node: PyTorchNode"]
        F["nccl_node: PyTorchNode"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    B --> G["General child operations"]
    C --> H["GPU-specific child operations"]
    D --> I["Data dependency relationships"]
    E --> J["Communication metadata node"]
    F --> K["NCCL communication node"]
```

**PyTorchNode Relationship Structure**

Sources: [src/converter/pytorch_node.py:61-65](), [src/converter/pytorch_node.py:176-192]()

### Schema Version Support

The `PyTorchNode` class supports multiple schema versions to handle different PyTorch trace formats:

```python
SUPPORTED_VERSIONS = ["1.0.2-chakra.0.0.4", "1.0.3-chakra.0.0.4", "1.1.0-chakra.0.0.4", "1.1.1-chakra.0.0.4"]
```

Version-specific parsing is handled in `_parse_data_1_0_3_chakra_0_0_4()` method, which extracts attributes based on the trace schema.

Sources: [src/converter/pytorch_node.py:50-50](), [src/converter/pytorch_node.py:88-101](), [src/converter/pytorch_node.py:103-123]()

## PyTorchNodeType Classification

The `PyTorchNodeType` enum defines the fundamental operation categories used throughout the conversion process:

```mermaid
graph TD
    subgraph "Node Type Classification"
        A["PyTorchNodeType"]
        B["CPU_OP = 1"]
        C["GPU_OP = 2"] 
        D["LABEL = 3"]
        E["METADATA = 4"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F["Standard CPU operations<br/>with op_schema/outputs"]
    C --> G["GPU operations<br/>with cat attribute"]
    D --> H["Non-operator nodes<br/>labels and markers"]
    E --> I["Process group initialization<br/>metadata operations"]
```

**PyTorchNodeType Classification Logic**

### Type Detection Logic

The node type is determined by the `get_op_type()` method using the following hierarchy:

1. **METADATA**: Contains "process_group:init" in name
2. **GPU_OP**: Has `cat` attribute (indicating GPU category)
3. **CPU_OP**: Has `op_schema` or `outputs` attributes
4. **LABEL**: Default for nodes that don't match other criteria

Sources: [src/converter/pytorch_node.py:8-23](), [src/converter/pytorch_node.py:124-138](), [src/converter/pytorch_node.py:158-165]()

### Specialized Operation Detection

The class provides specific methods to identify communication and specialized operations:

| Method | Purpose | Detection Logic |
|--------|---------|-----------------|
| `is_record_param_comms_op()` | Communication metadata | Name contains "record_param_comms" |
| `is_nccl_op()` | NCCL communication | Name contains "nccl:" |
| `is_metadata_op()` | Process group setup | Node type is METADATA |

Sources: [src/converter/pytorch_node.py:194-210](), [src/converter/pytorch_node.py:140-147]()

## PyTorchTensor Structure

The `PyTorchTensor` class represents tensor metadata extracted from PyTorch operations, particularly important for communication size calculations.

### Tensor Properties

Based on the test file, `PyTorchTensor` expects a 6-element list with the following structure:

| Index | Property | Description |
|-------|----------|-------------|
| 0 | `tensor_id` | Unique tensor identifier |
| 1 | `storage_id` | Storage backend identifier |
| 2 | `offset` | Offset within storage |
| 3 | `num_elem` | Number of elements |
| 4 | `elem_bytes` | Bytes per element |
| 5 | (Reserved) | Additional metadata |

### Communication Size Calculation

The `comm_size` property in `PyTorchNode` uses `PyTorchTensor` objects to calculate data transfer sizes for communication operations:

```python
# From PyTorchNode.comm_size property
for input_value, input_type in zip(self.inputs["values"], self.inputs["types"]):
    if "Tensor" in input_type:
        tensor = PyTorchTensor(input_value)
        input_size = tensor.num_elem * tensor.elem_bytes
        comm_size += input_size
```

Sources: [tests/converter/test_pytorch_tensor.py:29-39](), [src/converter/pytorch_node.py:220-232]()

## Data Type Support

The `PyTorchNode` class includes extensive data type mapping for tensor size calculations:

```mermaid
graph LR
    subgraph "Data Type Categories"
        A["Float Types"]
        B["Integer Types"]
        C["Complex Types"]
    end
    
    A --> D["float32: 4 bytes<br/>float64: 8 bytes<br/>float16: 2 bytes<br/>bfloat16: 2 bytes"]
    B --> E["int8: 1 byte<br/>int16: 2 bytes<br/>int32: 4 bytes<br/>int64: 8 bytes"]
    C --> F["complex64: 8 bytes<br/>complex128: 16 bytes"]
```

**Supported Tensor Data Types**

The `get_data_type_size()` method provides byte size mapping for accurate communication size calculations across different tensor types.

Sources: [src/converter/pytorch_node.py:234-281]()

## Integration with Conversion Pipeline

These data structures integrate seamlessly with the broader conversion system:

```mermaid
flowchart TD
    subgraph "Conversion Flow"
        A["JSON Trace Input"]
        B["PyTorchNode Creation"]
        C["Relationship Establishment"]
        D["Type Classification"]
        E["Protobuf Conversion"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    subgraph "Key Operations"
        F["parse_json_trace()"]
        G["establish_parent_child_relationships()"]
        H["convert_json_to_protobuf_nodes()"]
    end
    
    B --> F
    C --> G
    E --> H
```

**PyTorch Data Structures in Conversion Pipeline**

The conversion process creates `PyTorchNode` objects from JSON data, establishes their relationships, and uses their classification methods to generate appropriate protobuf nodes for simulation.

Sources: [src/converter/pytorch_converter.py:78-109](), [src/converter/pytorch_converter.py:111-160](), [src/converter/pytorch_converter.py:215-268]()

---

# Page: Protobuf Schema (et_def.proto)

# Protobuf Schema (et_def.proto)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the Protocol Buffer schema defined in `et_def.proto`, which serves as the central data interchange format for the Chakra execution trace system. The schema defines the structure of Chakra execution traces (`.et` files) that represent AI/ML workloads as directed acyclic graphs of operations.

The protobuf schema acts as the **language boundary** between Python trace processing components and C++ simulation components, enabling language-agnostic trace storage and exchange. All trace converters write to this format, and all trace consumers read from it.

For information about converting traces to this format, see [Format Conversion System](#4.2). For information about consuming traces in this format, see [C++ Execution Trace Feeder](#4.3). For visualization tools that read this format, see [Visualization and Analysis Tools](#5.4).

## Schema Location and Build Integration

The protobuf schema is located at [schema/protobuf/et_def.proto]() and is packaged as part of the `chakra.schema.protobuf` Python module. During the build process, the schema is compiled into both Python and C++ bindings:

- **Python bindings**: Generated via `grpcio-tools` and used by converters, linkers, and visualization tools
- **C++ bindings**: Generated via `protoc` compiler and used by `ETFeeder` and simulator integrations

The build system configuration in [pyproject.toml:1-6]() specifies the required build dependencies:

```
requires = ["setuptools>=61", "wheel", "setuptools-grpc", "grpcio-tools"]
```

The schema is explicitly included in package data at [pyproject.toml:40-41]():

```
[tool.setuptools.package-data]
"chakra.schema.protobuf" = ["et_def.proto"]
```

Sources: [pyproject.toml:1-41](), [setup.py:1-18]()

## Role in System Architecture

The protobuf schema serves as the central interchange format in the Chakra architecture, bridging multiple input sources to multiple output consumers:

```mermaid
graph TB
    subgraph Input["Python Writers"]
        PTC["PyTorchConverter"]
        TC["TextConverter"]
        TL["TraceLinker"]
        GEN["Generator"]
    end
    
    subgraph Schema["Protobuf Schema Boundary"]
        PROTO["et_def.proto"]
        PY_BINDINGS["Python Generated Code<br/>et_def_pb2.py"]
        CPP_BINDINGS["C++ Generated Code<br/>et_def.pb.h/.cc"]
        
        PROTO -->|protoc + grpcio-tools| PY_BINDINGS
        PROTO -->|protoc| CPP_BINDINGS
    end
    
    subgraph Output["Consumers"]
        ETF["ETFeeder (C++)"]
        VIS["chakra_visualizer"]
        JSON["chakra_jsonizer"]
        TIMELINE["chakra_timeline_visualizer"]
    end
    
    PTC -->|writes| PY_BINDINGS
    TC -->|writes| PY_BINDINGS
    TL -->|writes| PY_BINDINGS
    GEN -->|writes| PY_BINDINGS
    
    PY_BINDINGS -->|.et files| CPP_BINDINGS
    PY_BINDINGS -->|.et files| PY_BINDINGS
    
    CPP_BINDINGS -->|reads| ETF
    PY_BINDINGS -->|reads| VIS
    PY_BINDINGS -->|reads| JSON
    PY_BINDINGS -->|reads| TIMELINE
```

**Diagram: Protobuf Schema as Language Boundary**

The schema ensures that:
- All trace formats (PyTorch JSON, text descriptions, host/device traces) converge to a single representation
- Python and C++ components can interoperate without direct language bindings
- The trace format is version-controlled and can evolve independently of implementation
- External tools can integrate by implementing the protobuf schema

Sources: [pyproject.toml:30-49](), High-level architecture diagrams

## Core Message Types

The protobuf schema defines several key message types that represent different aspects of an execution trace:

```mermaid
graph TB
    subgraph Trace["Execution Trace File (.et)"]
        GM["GlobalMetadata<br/>(trace-level info)"]
        NODES["ChakraNode[]<br/>(sequence of nodes)"]
    end
    
    subgraph NodeStructure["ChakraNode Message"]
        ID["id: uint64<br/>(unique node identifier)"]
        NAME["name: string<br/>(operation name)"]
        TYPE["type: NodeType<br/>(COMP_NODE/COMM_COLL_NODE/etc)"]
        
        subgraph Dependencies["Dependency Fields"]
            DATA_DEPS["data_deps[]<br/>(parent node IDs)"]
            CTRL_DEPS["ctrl_deps[]<br/>(unused in converted traces)"]
        end
        
        subgraph Timing["Timing Information"]
            DURATION["duration_micros: uint64"]
            SIM_TS["simulated_run_time: uint64"]
        end
        
        subgraph Attributes["Operation-Specific Attributes"]
            ATTR["attr: AttributeProto[]"]
            TENSOR_SIZE["tensor_size: uint64"]
            COMM_TYPE["comm_type: CollectiveCommType"]
            COMM_SIZE["comm_size: uint64"]
        end
    end
    
    subgraph Metadata["GlobalMetadata Message"]
        SCHEMA_VER["schema: string<br/>(version identifier)"]
        ATTR_META["attr: AttributeProto[]<br/>(trace-level metadata)"]
    end
    
    GM -.->|"defines"| Metadata
    NODES -.->|"contains"| NodeStructure
    
    TYPE -->|"determines usage of"| Attributes
```

**Diagram: Protobuf Message Type Structure**

Sources: [schema/protobuf/et_def.proto](), High-level architecture diagrams

### GlobalMetadata

The `GlobalMetadata` message contains trace-level information that applies to the entire execution trace. This message appears once at the beginning of the trace file.

**Key Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `schema` | `string` | Schema version identifier (e.g., "1.0.0-chakra") |
| `attr` | `AttributeProto[]` | Array of trace-level attributes such as framework version, device info |

**Purpose**: Provides context about the entire trace, enabling version detection, framework identification, and validation by consumers.

Sources: [schema/protobuf/et_def.proto]()

### ChakraNode

The `ChakraNode` message represents a single operation in the execution trace. Each node corresponds to a compute operation, communication operation, or other workload activity.

**Identity and Classification Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `uint64` | Unique identifier within the trace |
| `name` | `string` | Human-readable operation name (e.g., "Linear_123", "NCCL_AllReduce") |
| `type` | `NodeType` | Operation type classification (see NodeType enumeration) |

**Dependency Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `data_deps` | `uint64[]` | Array of parent node IDs that must complete before this node can execute |
| `ctrl_deps` | `uint64[]` | Control dependencies (deprecated, converted to data_deps by PyTorchConverter) |

**Timing Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `duration_micros` | `uint64` | Execution duration in microseconds (from profiling or estimation) |
| `simulated_run_time` | `uint64` | Simulated execution time (populated during simulation) |

**Computation-Specific Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `tensor_size` | `uint64` | Size of output tensor in bytes |
| `attr` | `AttributeProto[]` | Operation-specific attributes (dimensions, kernel parameters, etc.) |

**Communication-Specific Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `comm_type` | `CollectiveCommType` | Type of collective communication (ALL_REDUCE, ALL_GATHER, etc.) |
| `comm_size` | `uint64` | Communication volume in bytes |
| `comm_src` | `uint64` | Source rank for point-to-point communication |
| `comm_dst` | `uint64` | Destination rank for point-to-point communication |
| `comm_tag` | `uint64` | Message tag for point-to-point communication |

Sources: [schema/protobuf/et_def.proto]()

### NodeType Enumeration

The `NodeType` enumeration classifies operations into distinct categories that determine how simulators and analyzers process each node:

```mermaid
graph LR
    subgraph Computation["Computation Nodes"]
        COMP["COMP_NODE<br/>(CPU/GPU kernels)"]
        MEM["MEM_LOAD_NODE<br/>MEM_STORE_NODE<br/>(memory operations)"]
    end
    
    subgraph Communication["Communication Nodes"]
        COLL["COMM_COLL_NODE<br/>(collectives)"]
        SEND["COMM_SEND_NODE<br/>(point-to-point send)"]
        RECV["COMM_RECV_NODE<br/>(point-to-point recv)"]
    end
    
    subgraph Metadata["Metadata Nodes"]
        INVALID["INVALID_NODE<br/>(error/placeholder)"]
    end
    
    COMP -.->|"uses"| TENSOR["tensor_size<br/>attr[]"]
    COLL -.->|"uses"| COMM_ATTR["comm_type<br/>comm_size"]
    SEND -.->|"uses"| P2P["comm_src<br/>comm_dst<br/>comm_tag"]
    RECV -.->|"uses"| P2P
```

**Diagram: NodeType Classification and Associated Fields**

**Node Type Categories**:

| Type | Description | Key Fields Used |
|------|-------------|-----------------|
| `COMP_NODE` | Compute operation (matrix multiply, convolution, activation) | `tensor_size`, `attr` |
| `COMM_COLL_NODE` | Collective communication (AllReduce, AllGather, ReduceScatter) | `comm_type`, `comm_size` |
| `COMM_SEND_NODE` | Point-to-point send operation | `comm_dst`, `comm_tag`, `comm_size` |
| `COMM_RECV_NODE` | Point-to-point receive operation | `comm_src`, `comm_tag`, `comm_size` |
| `MEM_LOAD_NODE` | Memory load operation | `tensor_size` |
| `MEM_STORE_NODE` | Memory store operation | `tensor_size` |
| `INVALID_NODE` | Invalid or unclassified node (error handling) | N/A |

Sources: [schema/protobuf/et_def.proto]()

### CollectiveCommType Enumeration

For `COMM_COLL_NODE` nodes, the `comm_type` field specifies the collective communication pattern:

| Type | Description | Communication Pattern |
|------|-------------|----------------------|
| `ALL_REDUCE` | All-to-all reduction with broadcast | All ranks contribute, all ranks receive result |
| `ALL_TO_ALL` | Personalized all-to-all exchange | Each rank sends unique data to every other rank |
| `ALL_GATHER` | Gather from all ranks to all ranks | All ranks receive concatenated data from all ranks |
| `REDUCE_SCATTER` | Reduction followed by scatter | Reduced data is distributed across ranks |
| `BROADCAST` | One-to-all communication | Single root rank sends to all other ranks |
| `REDUCE` | All-to-one reduction | Multiple ranks reduce to single root rank |

Sources: [schema/protobuf/et_def.proto]()

### AttributeProto

The `AttributeProto` message provides a flexible key-value structure for storing operation-specific attributes and metadata:

**Structure**:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `string` | Attribute name (e.g., "input_shape", "weight_dims") |
| `type` | `AttributeType` | Value type indicator |
| `int64_val` | `int64` | Integer value (if type is INT64) |
| `float_val` | `float` | Float value (if type is FLOAT) |
| `string_val` | `string` | String value (if type is STRING) |
| `bool_val` | `bool` | Boolean value (if type is BOOL) |
| `int64_list` | `int64[]` | List of integers (if type is INT64_LIST) |

**Common Attributes**:

- **Computation nodes**: `input_shape`, `weight_shape`, `output_shape`, `kernel_size`, `stride`, `padding`
- **Communication nodes**: `comm_priority`, `involved_dim`
- **Global metadata**: `framework_version`, `device_type`, `num_ranks`

Sources: [schema/protobuf/et_def.proto]()

## Trace File Structure

A Chakra execution trace (`.et` file) follows this structure:

```mermaid
graph TB
    subgraph File[".et File (Binary Protobuf)"]
        direction TB
        
        META["GlobalMetadata Message<br/>schema: '1.0.0-chakra'<br/>attr: [framework_version, num_ranks, ...]"]
        
        subgraph Nodes["ChakraNode Messages (sequence)"]
            direction TB
            N1["ChakraNode id=1<br/>type=COMP_NODE<br/>name='Linear_0'<br/>data_deps=[]"]
            N2["ChakraNode id=2<br/>type=COMP_NODE<br/>name='ReLU_0'<br/>data_deps=[1]"]
            N3["ChakraNode id=3<br/>type=COMM_COLL_NODE<br/>name='AllReduce_0'<br/>data_deps=[2]<br/>comm_type=ALL_REDUCE"]
            N4["ChakraNode id=4<br/>type=COMP_NODE<br/>name='Linear_1'<br/>data_deps=[3]"]
            
            N1 --> N2
            N2 --> N3
            N3 --> N4
        end
        
        META -.->|"followed by"| Nodes
    end
    
    subgraph Writers["Written By"]
        W1["PyTorchConverter.convert_json_to_protobuf_nodes()"]
        W2["TextConverter.convert()"]
        W3["Generator.generate_trace()"]
    end
    
    subgraph Readers["Read By"]
        R1["ETFeeder.getNextIssuableNode()"]
        R2["chakra_visualizer"]
        R3["chakra_jsonizer"]
    end
    
    Writers -->|"writes"| File
    File -->|"reads"| Readers
```

**Diagram: Trace File Structure and Usage**

**Serialization Format**:
- Binary Protocol Buffer format (more compact than JSON)
- `GlobalMetadata` message appears first
- `ChakraNode` messages follow in dependency-respecting order (parents before children when possible)
- File can be read sequentially or with random access via node IDs

Sources: [schema/protobuf/et_def.proto](), [src/converter/pytorch_converter.py](), [src/feeder/et_feeder.cpp]()

## Schema Usage Patterns

### Writing Traces (Python)

Python converters and generators write traces using the generated `et_def_pb2` module:

```mermaid
graph TB
    subgraph Writer["Trace Writer (e.g., PyTorchConverter)"]
        direction TB
        
        IMPORT["Import et_def_pb2"]
        CREATE_META["Create GlobalMetadata<br/>metadata = et_def_pb2.GlobalMetadata()<br/>metadata.schema = '1.0.0-chakra'"]
        CREATE_NODE["Create ChakraNode<br/>node = et_def_pb2.ChakraNode()<br/>node.id = unique_id<br/>node.name = op_name<br/>node.type = et_def_pb2.COMP_NODE"]
        SET_DEPS["Set Dependencies<br/>node.data_deps.extend(parent_ids)"]
        SET_ATTRS["Set Attributes<br/>attr = node.attr.add()<br/>attr.name = 'input_shape'<br/>attr.int64_list.extend(shape)"]
        WRITE["Write to File<br/>file.write(metadata.SerializeToString())<br/>file.write(node.SerializeToString())"]
        
        IMPORT --> CREATE_META
        CREATE_META --> CREATE_NODE
        CREATE_NODE --> SET_DEPS
        SET_DEPS --> SET_ATTRS
        SET_ATTRS --> WRITE
    end
    
    subgraph Files["Implementation Examples"]
        F1["pytorch_converter.py<br/>convert_json_to_protobuf_nodes()"]
        F2["text_converter.py<br/>convert()"]
        F3["generator.py<br/>generate_trace()"]
    end
    
    Writer -.->|"implemented in"| Files
```

**Diagram: Protobuf Writing Pattern**

**Key Implementation Files**:
- [src/converter/pytorch_converter.py](): Converts PyTorch execution traces to protobuf
- [src/converter/text_converter.py](): Converts text descriptions to protobuf
- [src/generator/generator.py](): Generates synthetic protobuf traces

Sources: [src/converter/pytorch_converter.py](), [src/converter/text_converter.py](), [src/generator/generator.py]()

### Reading Traces (C++)

The C++ `ETFeeder` reads traces using the generated protobuf C++ bindings:

```mermaid
graph TB
    subgraph Reader["ETFeeder (C++)"]
        direction TB
        
        INCLUDE["#include 'et_def.pb.h'"]
        OPEN["Open .et file<br/>std::ifstream trace_file"]
        READ_META["Read GlobalMetadata<br/>ChakraProtoMsg::GlobalMetadata metadata<br/>metadata.ParseFromIstream(&file)"]
        READ_NODE["Read ChakraNode<br/>ChakraProtoMsg::Node node<br/>node.ParseFromIstream(&file)"]
        WRAP["Wrap in ETFeederNode<br/>ETFeederNode* feeder_node<br/>= new ETFeederNode(&node)"]
        PROCESS["Process Dependencies<br/>updateDependencies(feeder_node)<br/>enqueueIssuableNode(feeder_node)"]
        
        INCLUDE --> OPEN
        OPEN --> READ_META
        READ_META --> READ_NODE
        READ_NODE --> WRAP
        WRAP --> PROCESS
    end
    
    subgraph Files["C++ Implementation"]
        F1["et_feeder.cpp<br/>ETFeeder::readNextWindow()"]
        F2["et_feeder_node.cpp<br/>ETFeederNode constructor"]
        F3["wrapper_node.cpp<br/>WrapperNode adapter"]
    end
    
    Reader -.->|"implemented in"| Files
```

**Diagram: Protobuf Reading Pattern in C++**

**Key Implementation Files**:
- [src/feeder/et_feeder.cpp](): Main feeder logic for reading and issuing nodes
- [src/feeder/et_feeder_node.cpp](): Wrapper class for protobuf nodes
- [src/feeder/wrapper_node.cpp](): Unified interface for protobuf and JSON formats

Sources: [src/feeder/et_feeder.cpp](), [src/feeder/et_feeder_node.cpp](), [src/feeder/wrapper_node.cpp]()

## Dependency Graph Representation

The protobuf schema encodes execution traces as directed acyclic graphs (DAGs) using the `data_deps` field:

```mermaid
graph TB
    subgraph Example["Example Dependency Graph"]
        N1["ChakraNode id=1<br/>type=COMP_NODE<br/>name='MatMul'<br/>data_deps=[]"]
        N2["ChakraNode id=2<br/>type=COMP_NODE<br/>name='BiasAdd'<br/>data_deps=[1]"]
        N3["ChakraNode id=3<br/>type=COMP_NODE<br/>name='ReLU'<br/>data_deps=[2]"]
        N4["ChakraNode id=4<br/>type=COMM_COLL_NODE<br/>name='AllReduce'<br/>data_deps=[3]<br/>comm_type=ALL_REDUCE"]
        N5["ChakraNode id=5<br/>type=COMP_NODE<br/>name='Dropout'<br/>data_deps=[4]"]
        
        N1 -->|"data_deps"| N2
        N2 -->|"data_deps"| N3
        N3 -->|"data_deps"| N4
        N4 -->|"data_deps"| N5
    end
    
    subgraph Properties["Graph Properties"]
        P1["Acyclic: No node depends on its descendants"]
        P2["Topological Order: Parents listed before children"]
        P3["Multiple Parents: A node can have multiple data_deps"]
        P4["Transitive Reduction: Only direct dependencies stored"]
    end
    
    Example -.->|"guarantees"| Properties
```

**Diagram: Dependency Graph Encoding**

**Key Properties**:

1. **Acyclicity**: PyTorchConverter validates and removes cyclic dependencies during conversion
2. **Data Dependencies Only**: Control dependencies (ctrl_deps) are converted to data dependencies
3. **Direct Dependencies**: Only immediate parent nodes are listed, not transitive dependencies
4. **Multiple Parents**: Fork-join patterns are supported (node can depend on multiple parents)

**Validation**: The [PyTorchConverter.identify_cyclic_dependencies()]() method detects and reports cycles before writing the protobuf trace, ensuring consumers can safely process nodes in topological order.

Sources: [src/converter/pytorch_converter.py](), [schema/protobuf/et_def.proto]()

## Version Management and Schema Evolution

The `GlobalMetadata.schema` field enables version detection and backward compatibility:

| Version | Schema Identifier | Key Features |
|---------|------------------|--------------|
| 1.0.0-chakra | `"1.0.0-chakra"` | Initial schema with NodeType enumeration, data_deps, timing fields |
| Future | TBD | May extend with additional node types, attributes, or metadata |

**Compatibility Strategy**:
- Consumers should check `schema` field to determine expected fields
- New fields added as optional (backward compatible)
- Breaking changes require new schema version identifier
- Old traces remain valid and readable

Sources: [schema/protobuf/et_def.proto]()

## Integration with Build System

The protobuf compilation is integrated into the Python package build process:

```mermaid
graph LR
    subgraph BuildInputs["Build Inputs"]
        PROTO["schema/protobuf/<br/>et_def.proto"]
        SETUP["setup.py<br/>build_grpc command"]
        PYPROJECT["pyproject.toml<br/>build dependencies"]
    end
    
    subgraph BuildProcess["Build Process"]
        GRPC_TOOLS["grpcio-tools<br/>protoc compiler"]
        SETUP_GRPC["setuptools-grpc<br/>build integration"]
    end
    
    subgraph Outputs["Build Outputs"]
        PY_GEN["et_def_pb2.py<br/>(Python bindings)"]
        PKG["chakra package<br/>(installed module)"]
    end
    
    PROTO --> GRPC_TOOLS
    SETUP --> SETUP_GRPC
    PYPROJECT -.->|"specifies"| GRPC_TOOLS
    PYPROJECT -.->|"specifies"| SETUP_GRPC
    
    SETUP_GRPC --> GRPC_TOOLS
    GRPC_TOOLS --> PY_GEN
    PY_GEN --> PKG
```

**Diagram: Protobuf Build Integration**

**Build Commands**:

1. **Setup Dependencies**: [pyproject.toml:2-5]() specifies `setuptools-grpc` and `grpcio-tools`
2. **Custom Build Command**: [setup.py:4-15]() defines `build_grpc` class that extends standard build
3. **Compilation**: During `pip install`, protobuf schema is automatically compiled to Python bindings
4. **Package Data**: [pyproject.toml:40-41]() includes the `.proto` file in the installed package

**Manual Compilation** (for development):
```bash
python -m grpc_tools.protoc -I=schema/protobuf --python_out=. schema/protobuf/et_def.proto
```

Sources: [setup.py:1-18](), [pyproject.toml:1-41]()

## Comparison with Alternative Formats

The protobuf schema offers several advantages over alternative trace formats:

| Feature | Protobuf (.et) | JSON | CSV |
|---------|----------------|------|-----|
| **Compactness** | Binary encoding, 50-70% smaller | Text-based, larger | Text-based, largest |
| **Language Support** | Python, C++, Java, Go, etc. | Universal | Universal |
| **Schema Validation** | Built-in via .proto definition | External (JSON Schema) | None |
| **Random Access** | Supported with indexing | Supported | Limited |
| **Backward Compatibility** | Optional fields, version detection | Manual handling | No schema |
| **Performance** | Fast binary parsing | Slower text parsing | Slowest |
| **Human Readability** | Low (binary) | High | Medium |

**When to Use**:
- **Protobuf**: Production traces, simulator integration, large-scale workloads
- **JSON**: Debugging, human inspection, external tool integration (via `chakra_jsonizer`)
- **CSV**: Simple analysis, spreadsheet tools, timeline visualization

The system supports both protobuf and JSON through [WrapperNode](#4.3.3), allowing flexibility based on use case.

Sources: [src/feeder/wrapper_node.cpp](), [src/jsonizer/jsonizer.py]()

## Example: Complete Node Encoding

Here is how a typical convolution operation is encoded in the protobuf schema:

**Conceptual Representation**:
```
Convolution operation:
- Input: [1, 64, 56, 56] tensor (batch, channels, height, width)
- Kernel: [128, 64, 3, 3] (out_channels, in_channels, kernel_h, kernel_w)
- Output: [1, 128, 54, 54]
- Execution time: 2500 microseconds
- Depends on previous layer (node_id=42)
```

**Protobuf Encoding** (pseudo-code representation of binary message):

```
ChakraNode {
  id: 43
  name: "Conv2d_layer3"
  type: COMP_NODE
  
  data_deps: [42]
  
  duration_micros: 2500
  
  tensor_size: 1548288  // 1 * 128 * 54 * 54 * 4 bytes (float32)
  
  attr: [
    { name: "input_shape", int64_list: [1, 64, 56, 56] },
    { name: "weight_shape", int64_list: [128, 64, 3, 3] },
    { name: "output_shape", int64_list: [1, 128, 54, 54] },
    { name: "kernel_size", int64_list: [3, 3] },
    { name: "stride", int64_list: [1, 1] },
    { name: "padding", int64_list: [0, 0] }
  ]
}
```

This encoding enables:
- **Simulator**: Read node, respect dependency on node 42, simulate 2500µs execution
- **Visualizer**: Display "Conv2d_layer3" with shape information
- **Analyzer**: Calculate total memory footprint, identify computation bottlenecks

Sources: [schema/protobuf/et_def.proto](), [src/converter/pytorch_converter.py]()

## Related Components

The protobuf schema is central to the Chakra system and interacts with:

- **[TraceLinker](#4.1)**: Produces intermediate JSON format that is converted to protobuf
- **[PyTorchConverter](#4.2)**: Primary writer of protobuf traces from PyTorch execution graphs
- **[ETFeeder](#4.3)**: Primary reader of protobuf traces in C++ simulators
- **[Visualization Tools](#5.4)**: Read protobuf for graph visualization and timeline generation
- **[Build System](#7.1)**: Compiles protobuf schema during package installation

For schema versioning and evolution, see future extensions in the [Contributing Guidelines](#7.5).

Sources: [schema/protobuf/et_def.proto](), [pyproject.toml:1-49]()

---

# Page: UniqueIdAssigner

# UniqueIdAssigner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/trace_link/kineto_operator.py](src/trace_link/kineto_operator.py)
- [src/trace_link/unique_id_assigner.py](src/trace_link/unique_id_assigner.py)
- [tests/trace_link/test_kineto_operator.py](tests/trace_link/test_kineto_operator.py)

</details>



## Purpose and Scope

The `UniqueIdAssigner` is a utility class that manages unique identifier assignment during trace linking and conversion operations. It ensures that every entity in the merged execution trace receives a distinct identifier, preventing ID collisions between host and device operations.

This page documents the `UniqueIdAssigner` class implementation, its methods, and usage patterns. For information about the broader trace linking process that uses this utility, see [Trace Linking System](#4.1). For details about how identifiers are used in the protobuf schema, see [Protobuf Schema (et_def.proto)](#6.3).

**Sources:** [src/trace_link/unique_id_assigner.py:1-66]()

## Overview

The `UniqueIdAssigner` addresses a fundamental problem in trace linking: when merging Chakra host traces with Kineto device traces, both sources may have operators with overlapping ID ranges. The assigner provides a centralized mechanism to map original IDs to new unique IDs, maintaining consistency across the entire trace.

```mermaid
graph TB
    subgraph "ID Assignment Problem"
        HOST["Host Trace<br/>IDs: 0,1,2,..."]
        DEV["Device Trace<br/>IDs: 0,1,2,..."]
    end
    
    subgraph "UniqueIdAssigner Solution"
        ASSIGNER["UniqueIdAssigner"]
        MAP["original_to_new_ids<br/>mapping dict"]
        COUNTER["next_id counter"]
        
        ASSIGNER --> MAP
        ASSIGNER --> COUNTER
    end
    
    subgraph "Merged Trace"
        MERGED["Unified ID Space<br/>IDs: 0,1,2,3,4,..."]
    end
    
    HOST --> ASSIGNER
    DEV --> ASSIGNER
    ASSIGNER --> MERGED
```

**Diagram: ID Assignment Problem and Solution**

The assigner maintains two key pieces of state:
- A monotonically increasing counter (`next_id`)
- A mapping dictionary (`original_to_new_ids`) that caches ID assignments

**Sources:** [src/trace_link/unique_id_assigner.py:4-22]()

## Class Structure

### Attributes

The `UniqueIdAssigner` class maintains minimal state to support efficient ID assignment:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `next_id` | `int` | The next available unique ID, starting from 0 |
| `original_to_new_ids` | `Dict[int, int]` | Mapping from original IDs to assigned unique IDs |

```mermaid
classDiagram
    class UniqueIdAssigner {
        -int next_id
        -Dict[int, int] original_to_new_ids
        +__init__()
        +assign_or_retrieve_id(original_id: int) int
        +generate_new_id() int
        +lookup_new_id(original_id: int) int
    }
```

**Diagram: UniqueIdAssigner Class Structure**

**Sources:** [src/trace_link/unique_id_assigner.py:12-22]()

### Methods

#### Initialization

```python
def __init__(self) -> None:
```

The constructor initializes both the counter and mapping dictionary to their default states. The counter starts at 0, ensuring that the first assigned ID is 0.

**Sources:** [src/trace_link/unique_id_assigner.py:19-22]()

#### assign_or_retrieve_id

```python
def assign_or_retrieve_id(self, original_id: int) -> int:
```

This method implements idempotent ID assignment. When called with an `original_id`:
1. If the original ID has been seen before, return its cached unique ID
2. If the original ID is new, assign the next available unique ID and cache the mapping

This ensures that the same original ID always maps to the same unique ID across multiple calls.

**Sources:** [src/trace_link/unique_id_assigner.py:24-38]()

#### generate_new_id

```python
def generate_new_id(self) -> int:
```

This method generates a new unique ID without requiring an original ID. It is used for creating entirely new entities that don't correspond to any existing identifier. The method simply returns the current `next_id` value and increments the counter.

**Sources:** [src/trace_link/unique_id_assigner.py:40-51]()

#### lookup_new_id

```python
def lookup_new_id(self, original_id: int) -> int:
```

This method retrieves a previously assigned unique ID without modifying state. If no unique ID has been assigned for the given original ID, it returns the original ID unchanged. This is useful for checking whether an ID has been processed.

**Sources:** [src/trace_link/unique_id_assigner.py:53-65]()

## ID Assignment Strategies

The `UniqueIdAssigner` supports two distinct ID assignment strategies, each serving different use cases in the trace linking process:

```mermaid
graph LR
    subgraph "Strategy 1: Mapped Assignment"
        ORIG1["Original ID"]
        ASSIGN["assign_or_retrieve_id()"]
        CHECK{"ID in cache?"}
        CACHED["Return cached ID"]
        NEW1["Assign new ID<br/>Cache mapping"]
        
        ORIG1 --> ASSIGN
        ASSIGN --> CHECK
        CHECK -->|Yes| CACHED
        CHECK -->|No| NEW1
    end
    
    subgraph "Strategy 2: Direct Generation"
        GEN["generate_new_id()"]
        NEW2["Return next_id<br/>Increment counter"]
        
        GEN --> NEW2
    end
```

**Diagram: Two ID Assignment Strategies**

### Strategy 1: Mapped Assignment (assign_or_retrieve_id)

Used when linking existing operators from source traces. This strategy ensures that:
- The same source operator always receives the same unique ID
- Multiple references to the same operator use a consistent identifier
- The mapping is cached for efficient lookups

**Typical Use Case:** Assigning IDs to operators loaded from Chakra host traces or Kineto device traces where the original ID must be preserved in the mapping.

### Strategy 2: Direct Generation (generate_new_id)

Used when creating new synthetic operators that don't correspond to any source trace entity. This strategy:
- Generates a fresh unique ID without caching
- Does not maintain a mapping relationship
- Ensures the ID doesn't conflict with mapped IDs

**Typical Use Case:** Creating dependency edges, synchronization nodes, or other synthetic constructs during trace linking.

**Sources:** [src/trace_link/unique_id_assigner.py:24-51]()

## Integration with Trace Linking

The `UniqueIdAssigner` is instantiated and used within the `TraceLinker` class during the trace linking process. It ensures ID uniqueness across the following operations:

```mermaid
graph TB
    subgraph "TraceLinker Operations"
        LOAD_HOST["Load Host Trace<br/>ChakraHostTraceLoader"]
        LOAD_DEV["Load Device Trace<br/>ChakraDeviceTraceLoader"]
        LINK["Link Operations<br/>link_traces()"]
        ENFORCE["Enforce Dependencies<br/>enforce_sync_dep()"]
        OUTPUT["Write Output<br/>construct_et_plus_data()"]
    end
    
    ASSIGNER["UniqueIdAssigner"]
    
    LOAD_HOST -->|"assign IDs to<br/>host operators"| ASSIGNER
    LOAD_DEV -->|"assign IDs to<br/>device operators"| ASSIGNER
    LINK -->|"assign IDs to<br/>merged operators"| ASSIGNER
    ENFORCE -->|"assign IDs to<br/>dependency edges"| ASSIGNER
    
    ASSIGNER -->|"unique IDs"| OUTPUT
```

**Diagram: UniqueIdAssigner Integration with TraceLinker**

The assigner is typically used in the following sequence:

1. **Host Trace Loading**: Assign unique IDs to operators from the Chakra host trace
2. **Device Trace Loading**: Assign unique IDs to operators from Kineto device traces
3. **Operation Linking**: Assign IDs to synthetic or merged operators
4. **Dependency Enforcement**: Assign IDs to dependency relationships

Each of these phases uses `assign_or_retrieve_id()` for operators with original IDs and `generate_new_id()` for newly created entities.

**Sources:** [src/trace_link/unique_id_assigner.py:1-66]()

## Thread Safety and Limitations

The `UniqueIdAssigner` implementation is **not thread-safe**. The class assumes single-threaded access during trace linking operations. Concurrent calls to `assign_or_retrieve_id()` or `generate_new_id()` from multiple threads could result in:
- ID collisions (same unique ID assigned to different entities)
- Race conditions in the mapping dictionary
- Lost ID assignments

The current implementation is appropriate for the sequential trace linking workflow, where a single `TraceLinker` instance processes one trace at a time.

**Sources:** [src/trace_link/unique_id_assigner.py:19-51]()

## Implementation Example

The following table illustrates the behavior of `UniqueIdAssigner` methods through a sequence of operations:

| Operation | Input | Output | next_id State | original_to_new_ids State |
|-----------|-------|--------|---------------|---------------------------|
| `__init__()` | - | - | 0 | {} |
| `assign_or_retrieve_id(100)` | 100 | 0 | 1 | {100: 0} |
| `assign_or_retrieve_id(200)` | 200 | 1 | 2 | {100: 0, 200: 1} |
| `assign_or_retrieve_id(100)` | 100 | 0 | 2 | {100: 0, 200: 1} |
| `generate_new_id()` | - | 2 | 3 | {100: 0, 200: 1} |
| `lookup_new_id(100)` | 100 | 0 | 3 | {100: 0, 200: 1} |
| `lookup_new_id(300)` | 300 | 300 | 3 | {100: 0, 200: 1} |

**Table: UniqueIdAssigner Operation Sequence**

Note that:
- `assign_or_retrieve_id(100)` returns 0 on both first and third calls (idempotent)
- `generate_new_id()` doesn't create a mapping entry
- `lookup_new_id(300)` returns the original ID 300 since no mapping exists

**Sources:** [src/trace_link/unique_id_assigner.py:24-65]()

## Usage Context in Repository

The `UniqueIdAssigner` is a supporting component (28.58% importance in the codebase) within the Trace Linking & Integration subsystem. While it has lower individual importance compared to `TraceLinker` (56.41%) or `PyTorchConverter` (51.70%), it plays a critical role in ensuring data integrity during trace merging.

The class is instantiated by `TraceLinker` and potentially other components that need to maintain unique identifier spaces. Its simple interface and focused responsibility make it a reusable utility throughout the trace processing pipeline.

For more information about how the assigned IDs are used in the final output format, see [Protobuf Schema (et_def.proto)](#6.3). For details about the overall trace linking workflow, see [Trace Linking System](#4.1).

**Sources:** [src/trace_link/unique_id_assigner.py:1-66]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cpp_lint.yml](.github/workflows/cpp_lint.yml)
- [.github/workflows/python_lint.yml](.github/workflows/python_lint.yml)
- [README.md](README.md)
- [requirements-dev.txt](requirements-dev.txt)
- [setup.py](setup.py)
- [tests/converter/test_pytorch_tensor.py](tests/converter/test_pytorch_tensor.py)

</details>



This document provides an overview of the development environment, tooling, and processes for contributing to the Chakra framework. It covers the build system, testing infrastructure, continuous integration pipelines, and development workflows. 

For detailed information about specific components, see [Build System and Dependencies](#6.1), [Testing Framework](#6.2), and [Continuous Integration](#6.3). For API documentation of core classes, see [API Reference](#7).

## Development Architecture Overview

Chakra is implemented as a hybrid Python/C++ project with a sophisticated build and testing infrastructure. The codebase is organized into distinct layers with different tooling requirements.

### Codebase Structure

```mermaid
graph TD
    subgraph "Python Layer"
        A["src/trace_link/"]
        B["src/converter/"]  
        C["src/visualizer/"]
        D["src/generator/"]
        E["src/timeline_visualizer/"]
    end
    
    subgraph "C++ Layer"
        F["c++/ETFeeder/"]
        G["c++/tests/"]
    end
    
    subgraph "Protocol Buffers"
        H["src/trace_link/et_def.proto"]
        I["proto.lock"]
    end
    
    subgraph "Build & Config"
        J["pyproject.toml"]
        K[".clang-format"]
        L["requirements-dev.txt"]
        M["CMakeLists.txt"]
    end
    
    subgraph "CI/CD Workflows"
        N[".github/workflows/python_lint.yml"]
        O[".github/workflows/cpp_lint.yml"]
        P[".github/workflows/cla.yml"]
    end
    
    A --> H
    B --> H
    F --> H
    G --> F
    N --> A
    N --> B
    N --> C
    N --> D
    N --> E
    O --> F
    O --> G
    J --> A
    K --> F
    L --> N
```

The development environment requires coordination between Python packaging tools, C++ build systems, and protocol buffer compilation.

**Sources:** [.github/workflows/python_lint.yml:1-33](), [.github/workflows/cpp_lint.yml:1-20](), [proto.lock:1]()

## Development Workflows

### Code Quality Pipeline

Chakra enforces code quality through automated CI/CD pipelines that run on every pull request. The system uses different toolchains for Python and C++ components.

```mermaid
graph LR
    subgraph "Pull Request Triggers"
        A["pull_request event"]
    end
    
    subgraph "Python Quality Checks"
        B["python-lint job"]
        C["ruff format"]
        D["ruff check"]  
        E["pyright"]
        F["vulture"]
    end
    
    subgraph "C++ Quality Checks"
        G["cpp-lint job"]
        H["clang-format-lint-action"]
        I["DoozyX/clang-format-lint-action@v0.18.1"]
    end
    
    subgraph "Legal Compliance"
        J["cla-check job"]
        K["mlcommons/cla-bot@master"]
    end
    
    A --> B
    A --> G  
    A --> J
    B --> C
    C --> D
    D --> E
    E --> F
    G --> H
    H --> I
    J --> K
```

The workflows use Ubuntu-latest runners and specific tool versions to ensure consistent results across all contributors.

**Sources:** [.github/workflows/python_lint.yml:6-32](), [.github/workflows/cpp_lint.yml:6-19](), [.github/workflows/cla.yml:9-26]()

### Python Development Environment

The Python development environment is standardized on Python 3.10.14 with specific linting and type checking tools:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `ruff` | Code formatting and linting | Applied to entire codebase |
| `pyright` | Static type checking | Validates type annotations |
| `vulture` | Dead code detection | Scans `src/` and `tests/` directories |

The development dependencies are managed through `requirements-dev.txt` and installed automatically in CI environments.

**Sources:** [.github/workflows/python_lint.yml:18-32]()

### C++ Development Environment

C++ code follows clang-format standards with version 16 formatting rules:

- **Extensions:** `.cc`, `.cpp`, `.h`, `.hh` files are automatically formatted
- **Style:** Uses project-specific `.clang-format` configuration file
- **Enforcement:** Automated through `DoozyX/clang-format-lint-action@v0.18.1`

The C++ components primarily consist of the ETFeeder library and associated test suites for simulator integration.

**Sources:** [.github/workflows/cpp_lint.yml:14-19]()

## Contributor Legal Framework

All contributions require compliance with the MLCommons Contributor License Agreement (CLA). The automated CLA bot:

- Monitors all pull requests for signature compliance
- Stores signatures in the `mlcommons/systems` repository
- Supports recheck commands via issue comments
- Maintains signature records in `cla-bot/v1/cla.json`

Contributors must sign the CLA before their pull requests can be merged.

**Sources:** [.github/workflows/cla.yml:12-26]()

## Build System Integration

The project uses multiple build systems depending on the component:

- **Python components:** Managed through `pyproject.toml` with modern Python packaging standards
- **C++ components:** Built using CMake with `CMakeLists.txt` configuration
- **Protocol Buffers:** Compiled as part of both Python and C++ build processes

The build process generates the unified protobuf format that serves as the interface between Python trace processing and C++ simulation components.

**Sources:** [proto.lock:1]()

## Getting Started with Development

1. **Environment Setup:** Install Python 3.10.14 and development dependencies from `requirements-dev.txt`
2. **Code Style:** Configure your editor to use the project's `.clang-format` and `ruff` settings
3. **Pre-commit:** Run local linting with `ruff format .` and `ruff check .` before committing
4. **Testing:** Execute both Python and C++ test suites as documented in [Testing Framework](#6.2)
5. **CLA:** Sign the MLCommons CLA when submitting your first pull request

For detailed instructions on each of these steps, see the corresponding subsections of this Developer Guide.

---

# Page: Build System and Package Structure

# Build System and Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document explains the build system architecture, package organization, and build configuration for the Chakra framework. It covers the setuptools build process, the custom gRPC build command, pyproject.toml configuration, and how the package is structured and distributed.

For information about external dependencies (PARAM, HTA, ASTRA-sim), see [External Dependencies](7.2). For testing infrastructure, see [Testing Framework](7.3). For CI/CD pipeline details, see [Continuous Integration](7.4).

## Build Configuration Files

Chakra uses modern Python packaging standards with two primary configuration files:

| File | Purpose | Key Responsibilities |
|------|---------|---------------------|
| `pyproject.toml` | Primary build configuration | Package metadata, dependencies, build requirements, tool configuration |
| `setup.py` | Custom build commands | gRPC/protobuf compilation extensions |

**Modern PEP 517 Build System**

The build system follows PEP 517/518 standards, using `pyproject.toml` as the primary configuration file with `setuptools` as the build backend:

```mermaid
graph TB
    subgraph "Build Configuration"
        PYPROJECT["pyproject.toml"]
        SETUP["setup.py"]
    end
    
    subgraph "Build Backend"
        SETUPTOOLS["setuptools.build_meta"]
        BUILD_GRPC["build_grpc custom command"]
    end
    
    subgraph "Build Requirements"
        SETUPTOOLS_PKG["setuptools>=61"]
        WHEEL["wheel"]
        SETUPTOOLS_GRPC["setuptools-grpc"]
        GRPCIO["grpcio-tools"]
    end
    
    subgraph "Build Products"
        PROTO_PY["et_def_pb2.py"]
        WHEEL_FILE[".whl package"]
        CLI_SCRIPTS["CLI entry points"]
    end
    
    PYPROJECT -->|"Declares"| BUILD_REQUIREMENTS
    PYPROJECT -->|"Specifies"| SETUPTOOLS
    SETUP -->|"Extends"| BUILD_GRPC
    BUILD_GRPC -->|"Generates"| PROTO_PY
    SETUPTOOLS -->|"Creates"| WHEEL_FILE
    SETUPTOOLS -->|"Installs"| CLI_SCRIPTS
    
    BUILD_REQUIREMENTS --> SETUPTOOLS_PKG
    BUILD_REQUIREMENTS --> WHEEL
    BUILD_REQUIREMENTS --> SETUPTOOLS_GRPC
    BUILD_REQUIREMENTS --> GRPCIO
```

Sources: [pyproject.toml:1-6](), [setup.py:1-18]()

## Custom Build Commands

### build_grpc Command

The `build_grpc` class extends the standard setuptools build process to include Protocol Buffer compilation as a build-time step:

```mermaid
sequenceDiagram
    participant PIP as "pip install"
    participant SETUPTOOLS as "setuptools"
    participant BUILD_GRPC as "build_grpc"
    participant GRPC_TOOLS as "setuptools-grpc"
    participant PROTO as "et_def.proto"
    participant BUILD_STD as "Standard Build"
    
    PIP->>SETUPTOOLS: "Install chakra package"
    SETUPTOOLS->>BUILD_GRPC: "Execute build command"
    BUILD_GRPC->>GRPC_TOOLS: "build_grpc sub-command"
    GRPC_TOOLS->>PROTO: "Compile .proto files"
    PROTO-->>GRPC_TOOLS: "Generate Python stubs"
    GRPC_TOOLS-->>BUILD_GRPC: "et_def_pb2.py created"
    BUILD_GRPC->>BUILD_STD: "Continue with standard sub-commands"
    BUILD_STD-->>SETUPTOOLS: "Build complete"
    SETUPTOOLS-->>PIP: "Package installed"
```

**Implementation Details**

The `build_grpc` class in [setup.py:4-15]() modifies the build command's sub-command list to inject protobuf compilation:

```python
sub_commands = [("build_grpc", None)] + build.sub_commands
```

This ensures that:
1. `build_grpc` executes first, compiling [schema/protobuf/et_def.proto]() to Python
2. Standard build sub-commands follow (build_py, build_ext, etc.)
3. Generated protobuf files are included in the package before installation

The `setuptools-grpc` package (specified in [pyproject.toml:4]()) provides the actual protobuf compilation logic, while `grpcio-tools` ([pyproject.toml:5]()) supplies the Protocol Buffer compiler.

Sources: [setup.py:4-18](), [pyproject.toml:1-6]()

## Package Structure and Organization

### Directory Mapping

Chakra uses custom package directory mappings to organize source code into namespaced subpackages:

```mermaid
graph TB
    subgraph "Repository Layout"
        SCHEMA["schema/protobuf/"]
        SRC["src/"]
    end
    
    subgraph "Installed Package Structure"
        CHAKRA["chakra/"]
        CHAKRA_SCHEMA["chakra.schema.protobuf"]
        CHAKRA_CONVERTER["chakra.src.converter"]
        CHAKRA_GENERATOR["chakra.src.generator"]
        CHAKRA_JSONIZER["chakra.src.jsonizer"]
        CHAKRA_THIRD_PARTY["chakra.src.third_party"]
        CHAKRA_TIMELINE["chakra.src.timeline_visualizer"]
        CHAKRA_TRACE_LINK["chakra.src.trace_link"]
        CHAKRA_VISUALIZER["chakra.src.visualizer"]
    end
    
    SCHEMA -->|"Mapped to"| CHAKRA_SCHEMA
    SRC -->|"Contains"| CHAKRA_CONVERTER
    SRC -->|"Contains"| CHAKRA_GENERATOR
    SRC -->|"Contains"| CHAKRA_JSONIZER
    SRC -->|"Contains"| CHAKRA_THIRD_PARTY
    SRC -->|"Contains"| CHAKRA_TIMELINE
    SRC -->|"Contains"| CHAKRA_TRACE_LINK
    SRC -->|"Contains"| CHAKRA_VISUALIZER
```

**Package Directory Configuration**

The directory mappings are defined in [pyproject.toml:30-38]():

| Source Directory | Installed Package | Contents |
|-----------------|-------------------|----------|
| `schema/protobuf/` | `chakra.schema.protobuf` | Protocol Buffer schema and generated code |
| `src/converter/` | `chakra.src.converter` | PyTorchConverter, TextConverter |
| `src/generator/` | `chakra.src.generator` | Synthetic trace generation |
| `src/jsonizer/` | `chakra.src.jsonizer` | Protobuf to JSON conversion |
| `src/third_party/` | `chakra.src.third_party` | Third-party utilities (protolib) |
| `src/timeline_visualizer/` | `chakra.src.timeline_visualizer` | Chrome tracing timeline output |
| `src/trace_link/` | `chakra.src.trace_link` | TraceLinker and related components |
| `src/visualizer/` | `chakra.src.visualizer` | Graph visualization (GraphML, DOT, PDF) |

**Package Data Inclusion**

The protobuf schema file is included as package data ([pyproject.toml:40-41]()):

```toml
[tool.setuptools.package-data]
"chakra.schema.protobuf" = ["et_def.proto"]
```

This ensures the `.proto` file is distributed with the package for reference and potential recompilation.

Sources: [pyproject.toml:30-41]()

## CLI Entry Points

Chakra provides six command-line tools installed as console scripts:

```mermaid
graph LR
    subgraph "CLI Commands"
        CMD1["chakra_converter"]
        CMD2["chakra_generator"]
        CMD3["chakra_jsonizer"]
        CMD4["chakra_timeline_visualizer"]
        CMD5["chakra_trace_link"]
        CMD6["chakra_visualizer"]
    end
    
    subgraph "Entry Point Functions"
        MAIN1["chakra.src.converter.converter:main"]
        MAIN2["chakra.src.generator.generator:main"]
        MAIN3["chakra.src.jsonizer.jsonizer:main"]
        MAIN4["chakra.src.timeline_visualizer.timeline_visualizer:main"]
        MAIN5["chakra.src.trace_link.trace_link:main"]
        MAIN6["chakra.src.visualizer.visualizer:main"]
    end
    
    CMD1 --> MAIN1
    CMD2 --> MAIN2
    CMD3 --> MAIN3
    CMD4 --> MAIN4
    CMD5 --> MAIN5
    CMD6 --> MAIN6
```

**Entry Point Configuration**

The CLI commands are defined in [pyproject.toml:43-49]():

| Command | Module | Purpose |
|---------|--------|---------|
| `chakra_converter` | `converter.converter:main` | Convert PyTorch/text traces to protobuf |
| `chakra_generator` | `generator.generator:main` | Generate synthetic execution traces |
| `chakra_jsonizer` | `jsonizer.jsonizer:main` | Convert protobuf traces to JSON |
| `chakra_timeline_visualizer` | `timeline_visualizer.timeline_visualizer:main` | Generate Chrome tracing timelines |
| `chakra_trace_link` | `trace_link.trace_link:main` | Link Chakra host and device traces |
| `chakra_visualizer` | `visualizer.visualizer:main` | Generate graph visualizations |

Each entry point maps to a `main()` function in the corresponding module, following Python packaging conventions for console scripts.

Sources: [pyproject.toml:43-49]()

## Dependencies

### Build-Time Dependencies

Build dependencies are specified in the `[build-system]` section of [pyproject.toml:1-6]():

```mermaid
graph TB
    subgraph "Build System Requirements"
        SETUPTOOLS["setuptools>=61"]
        WHEEL["wheel"]
        SETUPTOOLS_GRPC["setuptools-grpc"]
        GRPCIO_TOOLS["grpcio-tools"]
    end
    
    subgraph "Build Process"
        COMPILE["Protobuf Compilation"]
        PACKAGE["Package Building"]
        WHEEL_GEN["Wheel Generation"]
    end
    
    SETUPTOOLS_GRPC -->|"Enables"| COMPILE
    GRPCIO_TOOLS -->|"Provides"| COMPILE
    SETUPTOOLS -->|"Manages"| PACKAGE
    WHEEL -->|"Creates"| WHEEL_GEN
    
    COMPILE --> PACKAGE
    PACKAGE --> WHEEL_GEN
```

**Build Requirement Details**

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| `setuptools` | ≥61 | Modern setuptools with PEP 517 support |
| `wheel` | (latest) | Binary distribution format |
| `setuptools-grpc` | (latest) | gRPC build command integration |
| `grpcio-tools` | (latest) | Protocol Buffer compiler and gRPC tools |

These dependencies are automatically installed by pip when building from source, as specified by PEP 517.

Sources: [pyproject.toml:1-6]()

### Runtime Dependencies

Runtime dependencies are specified in the `[project]` section of [pyproject.toml:17-23]():

```mermaid
graph TB
    subgraph "Core Runtime Dependencies"
        PROTOBUF["protobuf"]
        HTA["HolisticTraceAnalysis"]
    end
    
    subgraph "Visualization Dependencies"
        GRAPHVIZ["graphviz"]
        NETWORKX["networkx"]
        PYDOT["pydot"]
    end
    
    subgraph "Chakra Components"
        SCHEMA["chakra.schema.protobuf"]
        TRACE_LINK["chakra.src.trace_link"]
        VISUALIZER["chakra.src.visualizer"]
    end
    
    PROTOBUF -->|"Used by"| SCHEMA
    HTA -->|"Used by"| TRACE_LINK
    GRAPHVIZ -->|"Used by"| VISUALIZER
    NETWORKX -->|"Used by"| VISUALIZER
    PYDOT -->|"Used by"| VISUALIZER
```

**Runtime Dependency Details**

| Dependency | Type | Purpose |
|------------|------|---------|
| `protobuf` | PyPI | Protocol Buffer serialization/deserialization |
| `graphviz` | PyPI | Graph rendering engine |
| `networkx` | PyPI | Graph analysis and manipulation |
| `pydot` | PyPI | Python interface to Graphviz DOT language |
| `HolisticTraceAnalysis` | Git | Trace analysis for dependency resolution (pinned to commit `d731cc2`) |

**HTA Git Dependency**

Holistic Trace Analysis (HTA) is installed directly from GitHub with a pinned commit hash:

```toml
"HolisticTraceAnalysis @ git+https://github.com/facebookresearch/HolisticTraceAnalysis.git@d731cc2e2249976c97129d409a83bd53d93051f6"
```

This ensures reproducible builds by locking to a specific tested version. For more details on HTA integration, see [External Dependencies](7.2).

Sources: [pyproject.toml:17-23]()

## Development Environment Setup

### CI/CD Environment Configuration

The development environment setup follows the patterns established in the CI/CD pipeline:

```mermaid
flowchart TD
    A["Development Setup"] --> B["Python Environment"]
    A --> C["External Dependencies"]
    A --> D["Development Tools"]
    
    B --> E["Python 3.10.14"]
    B --> F["pip install ."]
    
    C --> G["Clone PARAM"]
    C --> H["Clone HTA"]
    C --> I["Specific commit checkout"]
    
    G --> J["param/et_replay installation"]
    H --> K["HTA submodule update"]
    H --> L["HTA requirements installation"]
    
    D --> M["requirements-dev.txt"]
    D --> N["pytest testing"]
    D --> O["Code quality tools"]
```

**Environment Setup Process**

1. **Python Environment**: Python 3.10.14 as specified in [.github/workflows/python_tests.yml:16]()
2. **Chakra Installation**: Direct pip installation from source
3. **PARAM Setup**: Clone and checkout specific commit, install et_replay module
4. **HTA Setup**: Clone, checkout commit, update submodules, install requirements
5. **Development Dependencies**: Install from `requirements-dev.txt`

**External Repository Setup**

The setup process requires cloning and configuring external repositories with specific commit hashes to ensure reproducible builds:

```bash
# PARAM setup
git clone https://github.com/facebookresearch/param.git
cd param/et_replay
git checkout 7b19f586dd8b267333114992833a0d7e0d601630

# HTA setup  
git clone https://github.com/facebookresearch/HolisticTraceAnalysis.git
cd HolisticTraceAnalysis
git checkout d731cc2e2249976c97129d409a83bd53d93051f6
git submodule update --init
```

Sources: [.github/workflows/python_tests.yml:18-44]()

### Build Process Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Setup as "setup.py"
    participant BuildGRPC as "build_grpc class"
    participant PARAM as "PARAM Repository"
    participant HTA as "HTA Repository"
    participant Pip as "pip installer"
    
    Dev->>Setup: pip install .
    Setup->>BuildGRPC: Execute custom build
    BuildGRPC->>BuildGRPC: build_grpc sub-command
    BuildGRPC->>Setup: Standard build sub-commands
    
    Dev->>PARAM: Clone and checkout
    PARAM->>Pip: Install et_replay module
    
    Dev->>HTA: Clone and checkout
    HTA->>HTA: Update submodules
    HTA->>Pip: Install requirements and package
    
    Pip->>Dev: Complete installation
```

**Build Dependencies Resolution**

The build process handles dependencies in a specific order to ensure proper integration:

1. **Core Package Build**: Custom `build_grpc` command processes Protocol Buffer definitions
2. **External Research Dependencies**: PARAM and HTA installed with specific commit hashes
3. **Development Dependencies**: Testing and code quality tools from `requirements-dev.txt`

This approach ensures that all gRPC stubs are generated before the main package installation and that external dependencies are locked to tested versions.

Sources: [setup.py:6-20](), [.github/workflows/python_tests.yml:18-44]()

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/end_to_end_tests.yml](.github/workflows/end_to_end_tests.yml)
- [.github/workflows/python_tests.yml](.github/workflows/python_tests.yml)
- [USER_GUIDE.md](USER_GUIDE.md)
- [src/trace_link/chakra_device_trace_loader.py](src/trace_link/chakra_device_trace_loader.py)
- [src/trace_link/chakra_host_trace_loader.py](src/trace_link/chakra_host_trace_loader.py)
- [tests/trace_link/test_chakra_device_trace_loader.py](tests/trace_link/test_chakra_device_trace_loader.py)
- [tests/trace_link/test_chakra_host_trace_loader.py](tests/trace_link/test_chakra_host_trace_loader.py)

</details>



## Purpose and Scope

This document describes the external libraries and tools that Chakra depends on for its core functionality. These dependencies enable Chakra to parse execution traces, perform dependency analysis, and integrate with simulation frameworks. This page covers installation requirements, integration points in the codebase, and version specifications.

For information about building and packaging Chakra itself, see [Build System and Package Structure](#7.1). For details on how the trace linking system uses these dependencies, see [Trace Linking System](#4.1).

## Overview

Chakra integrates with three primary external dependencies:

| Dependency | Purpose | Usage Context | Integration Layer |
|------------|---------|---------------|-------------------|
| **PARAM (et_replay)** | Execution trace data structures and utilities | Host trace loading and parsing | Python |
| **Holistic Trace Analysis (HTA)** | Trace analysis and synchronization dependency detection | Trace linking for multi-threaded workloads | Python |
| **ASTRA-sim** | Performance simulation framework | Consumption of Chakra execution traces | C++ |

**Sources:** [USER_GUIDE.md:1-137]()

```mermaid
graph TB
    subgraph "External Dependencies"
        PARAM["PARAM<br/>(et_replay)"]
        HTA["Holistic Trace Analysis<br/>(HTA)"]
        ASTRASIM["ASTRA-sim<br/>Simulator"]
    end
    
    subgraph "Chakra Components"
        CHL["ChakraHostTraceLoader"]
        TL["TraceLinker"]
        ETF["ETFeeder"]
    end
    
    subgraph "Data Structures from PARAM"
        PTO["PyTorchOperator<br/>(et_replay.execution_trace.Node)"]
        UTILS["load_execution_trace_file<br/>read_dictionary_from_json_file"]
    end
    
    PARAM -->|"Provides"| PTO
    PARAM -->|"Provides"| UTILS
    
    PTO -->|"Used by"| CHL
    UTILS -->|"Used by"| CHL
    UTILS -->|"Used by"| CDL["ChakraDeviceTraceLoader"]
    
    HTA -->|"Sync analysis"| TL
    
    TL -->|"Generates .et"| PROTO["Chakra Protobuf<br/>Traces"]
    PROTO -->|"Fed to"| ETF
    ETF -->|"Provides nodes"| ASTRASIM
    
    style PARAM fill:#f9f9f9
    style HTA fill:#f9f9f9
    style ASTRASIM fill:#f9f9f9
```

**Diagram: External Dependency Integration Points**

**Sources:** [USER_GUIDE.md:28-48](), [src/trace_link/chakra_host_trace_loader.py:1-58](), [src/trace_link/chakra_device_trace_loader.py:1-265]()

## PARAM (et_replay)

### Purpose

PARAM (Performance Analysis and Recommendation of ML Training) is a Meta Research project that provides the `et_replay` package. Chakra uses PARAM's data structures and utilities for loading and parsing PyTorch execution traces. The `et_replay` module defines the fundamental trace representation that Chakra host traces are built upon.

### Integration Points

PARAM integration occurs primarily in the trace loading components:

#### ChakraHostTraceLoader

[src/trace_link/chakra_host_trace_loader.py:1-58]() imports and uses:

```python
from et_replay.execution_trace import Node as PyTorchOperator
from et_replay.utils import load_execution_trace_file
```

- **`Node` (aliased as `PyTorchOperator`)**: Represents individual operators in the execution trace with attributes for operator type, timing, dependencies, and metadata
- **`load_execution_trace_file()`**: Deserializes PARAM trace files into the execution trace object hierarchy

The `ChakraHostTraceLoader.load()` method at [src/trace_link/chakra_host_trace_loader.py:15-33]() uses `load_execution_trace_file()` to read trace files and traverses the resulting node tree.

#### ChakraDeviceTraceLoader

[src/trace_link/chakra_device_trace_loader.py:6]() imports:

```python
from et_replay.utils import read_dictionary_from_json_file
```

The `ChakraDeviceTraceLoader.load()` method at [src/trace_link/chakra_device_trace_loader.py:14-75]() uses `read_dictionary_from_json_file()` to parse Kineto device traces stored in JSON format.

**Sources:** [src/trace_link/chakra_host_trace_loader.py:1-58](), [src/trace_link/chakra_device_trace_loader.py:1-265]()

### Installation and Version Requirements

PARAM must be installed from the specific commit to ensure compatibility:

```bash
git clone git@github.com:facebookresearch/param.git
cd param/et_replay
git checkout 7b19f586dd8b267333114992833a0d7e0d601630
pip install .
```

**Pinned Commit:** `7b19f586dd8b267333114992833a0d7e0d601630`

This version is enforced in the CI/CD pipelines to maintain compatibility:
- [.github/workflows/python_tests.yml:22-27]()
- [.github/workflows/end_to_end_tests.yml:22-27]()

**Sources:** [USER_GUIDE.md:28-36](), [.github/workflows/python_tests.yml:22-27](), [.github/workflows/end_to_end_tests.yml:22-27]()

## Holistic Trace Analysis (HTA)

### Purpose

Holistic Trace Analysis (HTA) is a Meta Research tool for analyzing PyTorch profiling traces. Chakra uses HTA to perform advanced synchronization dependency analysis during trace linking. HTA's capabilities include identifying temporal overlaps, analyzing critical paths, and detecting inter-thread dependencies in distributed training workloads.

### Integration Points

HTA integration is central to the `TraceLinker` component, specifically for resolving synchronization dependencies between CPU and GPU operations across multiple threads. While the provided file excerpts don't show the exact import statements, the high-level diagrams indicate that:

1. **Synchronization Dependency Analysis**: HTA analyzes the temporal relationships between operations to identify where CPU threads synchronize with GPU kernel launches
2. **Critical Path Detection**: HTA helps identify the critical execution path through multi-threaded traces
3. **Inter-Thread Ordering**: HTA provides insights for enforcing correct ordering of operations across threads

The `TraceLinker` component (referenced in architecture diagrams) uses HTA to construct the dependency graph that merges host and device traces.

**Sources:** [USER_GUIDE.md:38-48]()

```mermaid
graph LR
    subgraph "Input Traces"
        HOST["Chakra Host Trace<br/>(CPU Operators)"]
        DEVICE["Chakra Device Trace<br/>(Kineto GPU Kernels)"]
    end
    
    subgraph "TraceLinker Processing"
        TL["TraceLinker"]
        
        subgraph "HTA Integration"
            SYNC["enforce_sync_dep()"]
            INTER["enforce_inter_thread_order()"]
        end
        
        TL --> SYNC
        TL --> INTER
    end
    
    HOST --> TL
    DEVICE --> TL
    
    HTA_LIB["HTA Library<br/>Sync Analysis"] -.->|"Used by"| SYNC
    HTA_LIB -.->|"Used by"| INTER
    
    TL --> OUTPUT["Linked JSON ET+<br/>(Host + Device)"]
```

**Diagram: HTA Integration in TraceLinker**

**Sources:** [USER_GUIDE.md:38-48]()

### Installation and Version Requirements

HTA must be installed from the specific commit with submodules:

```bash
git clone https://github.com/facebookresearch/HolisticTraceAnalysis.git
cd HolisticTraceAnalysis
git checkout d731cc2e2249976c97129d409a83bd53d93051f6
git submodule update --init
pip install -r requirements.txt
pip install -e .
```

**Pinned Commit:** `d731cc2e2249976c97129d409a83bd53d93051f6`

This version is enforced in CI/CD pipelines:
- [.github/workflows/python_tests.yml:29-36]()
- [.github/workflows/end_to_end_tests.yml:29-36]()

**Note:** HTA requires its submodules to be initialized (`git submodule update --init`) and has its own set of Python dependencies specified in `requirements.txt`.

**Sources:** [USER_GUIDE.md:38-48](), [.github/workflows/python_tests.yml:29-36](), [.github/workflows/end_to_end_tests.yml:29-36]()

## ASTRA-sim

### Purpose

ASTRA-sim (Analytical Simulation Tool for Research on Artificial Intelligence Systems) is a distributed deep learning training simulator developed to model network, compute, and memory interactions. ASTRA-sim consumes Chakra execution traces via the `ETFeeder` C++ library to simulate distributed training workloads.

Unlike PARAM and HTA which are build-time dependencies, ASTRA-sim is a runtime consumer of Chakra's output traces.

### Integration Architecture

```mermaid
graph TB
    subgraph "Chakra Output"
        PROTO["Chakra Protobuf Traces<br/>(.et files)"]
    end
    
    subgraph "C++ ETFeeder Library"
        ETF["ETFeeder"]
        ETFN["ETFeederNode"]
        WN["WrapperNode"]
    end
    
    subgraph "ASTRA-sim"
        SIM["ASTRA-sim<br/>Network Simulator"]
        COMP["Compute Layer"]
        NET["Network Layer"]
        MEM["Memory Layer"]
    end
    
    PROTO -->|"Read"| ETF
    ETF -->|"Wraps as"| ETFN
    ETFN -->|"Via"| WN
    WN -->|"Dependency-free nodes"| SIM
    
    SIM --> COMP
    SIM --> NET
    SIM --> MEM
```

**Diagram: ASTRA-sim Consumption of Chakra Traces**

**Sources:** [USER_GUIDE.md:80-98]()

### Usage Workflow

ASTRA-sim integrates Chakra as a submodule in its repository structure. The typical workflow is:

1. **Clone ASTRA-sim with Chakra submodule**:
   ```bash
   git clone --recurse-submodules git@github.com:astra-sim/astra-sim.git
   cd astra-sim
   git checkout Chakra
   git submodule update --init --recursive
   ```

2. **Update Chakra submodule** (if needed):
   ```bash
   cd extern/graph_frontend/chakra/
   git checkout main
   cd -
   ```

3. **Build ASTRA-sim**:
   ```bash
   ./build/astra_analytical/build.sh -c
   ```

4. **Generate or provide Chakra traces** and run simulation:
   ```bash
   ./run.sh
   ```

ASTRA-sim reads Chakra `.et` (execution trace) files through the `ETFeeder` interface, which provides dependency-resolved nodes in execution order. The simulator then models the execution of these operators on its virtual hardware topology.

**Sources:** [USER_GUIDE.md:80-98]()

### ETFeeder Interface

The `ETFeeder` C++ library serves as the interface between Chakra traces and ASTRA-sim. Key classes include:

- **`ETFeeder`**: Main controller that reads protobuf traces, manages dependency graphs, and provides ready-to-execute nodes
- **`ETFeederNode`**: Wrapper around `ChakraProtoMsg::Node` protobuf messages with additional runtime state
- **`WrapperNode`**: Unified interface supporting both protobuf and JSON trace formats
- **`JSONNode`**: Specialized adapter for legacy JSON trace format support

For detailed API documentation, see [ETFeeder C++ API](#8.3).

**Sources:** [USER_GUIDE.md:80-98]()

## Dependency Version Summary

The following table summarizes the required versions for all external dependencies:

| Dependency | Repository | Required Commit | Installation Method |
|------------|-----------|-----------------|---------------------|
| PARAM (et_replay) | `github.com/facebookresearch/param` | `7b19f586dd8b267333114992833a0d7e0d601630` | `pip install .` from et_replay subdirectory |
| HTA | `github.com/facebookresearch/HolisticTraceAnalysis` | `d731cc2e2249976c97129d409a83bd53d93051f6` | `pip install -e .` with submodules |
| ASTRA-sim | `github.com/astra-sim/astra-sim` | `Chakra` branch | Git submodule, compiled with build script |

**Critical Notes:**

1. **Version Pinning**: The specific commits for PARAM and HTA are pinned to ensure API compatibility. These versions are tested in CI/CD and should not be changed without verifying compatibility.

2. **Installation Order**: PARAM and HTA must be installed **before** running Chakra commands that use trace linking or conversion functionality.

3. **CI/CD Enforcement**: The CI/CD pipelines ([.github/workflows/python_tests.yml:22-36]() and [.github/workflows/end_to_end_tests.yml:22-36]()) automatically install these dependencies at the specified commits, ensuring all tests run with validated versions.

**Sources:** [USER_GUIDE.md:28-48](), [.github/workflows/python_tests.yml:1-45](), [.github/workflows/end_to_end_tests.yml:1-57]()

## Dependency Flow Diagram

```mermaid
graph TB
    subgraph "Development/CI Environment"
        INSTALL["pip install chakra"]
    end
    
    subgraph "Runtime Dependencies"
        PARAM_PKG["PARAM<br/>(et_replay)<br/>7b19f58"]
        HTA_PKG["HTA<br/>d731cc2"]
    end
    
    subgraph "Chakra Components"
        subgraph "Trace Loading"
            CHL["ChakraHostTraceLoader"]
            CDL["ChakraDeviceTraceLoader"]
        end
        
        subgraph "Trace Linking"
            TL["TraceLinker"]
        end
        
        subgraph "Format Conversion"
            PTC["PyTorchConverter"]
        end
        
        subgraph "C++ Feeder"
            ETF["ETFeeder"]
        end
    end
    
    subgraph "Downstream Consumer"
        ASTRASIM["ASTRA-sim<br/>Simulation"]
    end
    
    INSTALL -.->|"Requires"| PARAM_PKG
    INSTALL -.->|"Requires"| HTA_PKG
    
    PARAM_PKG -->|"Node, load_execution_trace_file"| CHL
    PARAM_PKG -->|"read_dictionary_from_json_file"| CDL
    
    HTA_PKG -->|"Sync dependency analysis"| TL
    
    CHL --> TL
    CDL --> TL
    
    TL -->|"Linked JSON"| PTC
    PTC -->|"Protobuf .et"| ETF
    ETF -->|"Dependency-free nodes"| ASTRASIM
```

**Diagram: Complete Dependency Flow from Installation to Simulation**

**Sources:** [USER_GUIDE.md:1-137](), [src/trace_link/chakra_host_trace_loader.py:1-58](), [src/trace_link/chakra_device_trace_loader.py:1-265]()

## Testing with Dependencies

Chakra's test suite validates integration with external dependencies:

### Unit Tests

The Python unit test workflow ([.github/workflows/python_tests.yml:1-45]()) installs PARAM and HTA before running tests:

```yaml
- name: Install PARAM
  # Installs et_replay from specific commit

- name: Install HTA
  # Installs HTA with submodules from specific commit

- name: Run Unit Tests
  run: python -m pytest -vv tests
```

Tests that validate integration with PARAM include:
- [tests/trace_link/test_chakra_host_trace_loader.py:1-46](): Validates `ChakraHostTraceLoader` correctly uses PARAM's `PyTorchOperator` structure
- [tests/trace_link/test_chakra_device_trace_loader.py:1-53](): Tests device trace loading with PARAM utilities

### End-to-End Tests

The end-to-end test workflow ([.github/workflows/end_to_end_tests.yml:1-57]()) verifies that all CLI tools function correctly with dependencies installed:

```yaml
- name: Test chakra_trace_link Without Arguments
  run: chakra_trace_link || [ $? -eq 2 ]

- name: Test chakra_converter Without Arguments
  run: chakra_converter || [ $? -eq 2 ]
```

These tests ensure that the integration points remain functional across code changes.

**Sources:** [.github/workflows/python_tests.yml:1-45](), [.github/workflows/end_to_end_tests.yml:1-57](), [tests/trace_link/test_chakra_host_trace_loader.py:1-46](), [tests/trace_link/test_chakra_device_trace_loader.py:1-53]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cpp_lint.yml](.github/workflows/cpp_lint.yml)
- [.github/workflows/feeder_tests.yml](.github/workflows/feeder_tests.yml)
- [.github/workflows/python_lint.yml](.github/workflows/python_lint.yml)
- [.github/workflows/python_tests.yml](.github/workflows/python_tests.yml)
- [requirements-dev.txt](requirements-dev.txt)
- [src/trace_link/chakra_device_trace_loader.py](src/trace_link/chakra_device_trace_loader.py)
- [tests/converter/test_pytorch_tensor.py](tests/converter/test_pytorch_tensor.py)
- [tests/data/feeder_tests_trace.tar.gz](tests/data/feeder_tests_trace.tar.gz)
- [tests/feeder/tests.cpp](tests/feeder/tests.cpp)

</details>



The Chakra testing framework ensures code quality and correctness through a multi-layered approach that includes Python unit tests, C++ feeder tests, and automated continuous integration. This document explains the test structure, how to execute tests, and the CI/CD integration that validates code changes before merging.

For information about the CI/CD workflows and quality gates, see [Continuous Integration](#7.4). For information about the build system configuration, see [Build System and Package Structure](#7.1).

## Testing Architecture Overview

The testing framework is organized into three primary layers: Python unit tests for trace processing components, C++ tests for the ETFeeder system, and automated CI/CD workflows that enforce quality standards.

```mermaid
graph TB
    subgraph PythonTests["Python Testing Layer"]
        pytest["pytest Framework"]
        unit_tests["Unit Tests"]
        converter_tests["tests/converter/"]
        trace_link_tests["tests/trace_link/"]
        
        pytest --> unit_tests
        unit_tests --> converter_tests
        unit_tests --> trace_link_tests
    end
    
    subgraph CppTests["C++ Testing Layer"]
        gtest["Google Test Framework"]
        feeder_tests["tests/feeder/tests.cpp"]
        test_data["tests/data/chakra.0.et"]
        
        gtest --> feeder_tests
        feeder_tests --> test_data
    end
    
    subgraph CI["CI/CD Integration"]
        python_tests_wf[".github/workflows/python_tests.yml"]
        feeder_tests_wf[".github/workflows/feeder_tests.yml"]
        python_lint_wf[".github/workflows/python_lint.yml"]
        cpp_lint_wf[".github/workflows/cpp_lint.yml"]
        
        python_tests_wf --> pytest
        feeder_tests_wf --> gtest
    end
    
    subgraph Dependencies["Test Dependencies"]
        pytest_pkg["pytest==8.1.1"]
        pyright["pyright==1.1.359"]
        ruff["ruff==0.3.7"]
        vulture["vulture==2.11"]
        gtest_lib["libgtest-dev"]
        protobuf["libprotobuf-dev"]
    end
    
    pytest --> pytest_pkg
    python_lint_wf --> pyright
    python_lint_wf --> ruff
    python_lint_wf --> vulture
    gtest --> gtest_lib
    feeder_tests --> protobuf
```

**Sources:** [.github/workflows/python_tests.yml:1-45](), [.github/workflows/feeder_tests.yml:1-37](), [.github/workflows/python_lint.yml:1-33](), [.github/workflows/cpp_lint.yml:1-20](), [requirements-dev.txt:1-5]()

## Test Directory Structure

The test suite is organized into specialized directories based on the component being tested:

| Directory | Purpose | Test Framework | Key Files |
|-----------|---------|----------------|-----------|
| `tests/converter/` | Tests for format converters (PyTorch, Text) | pytest | `test_pytorch_tensor.py` |
| `tests/trace_link/` | Tests for trace linking functionality | pytest | Various trace linking tests |
| `tests/feeder/` | Tests for C++ ETFeeder system | Google Test | `tests.cpp` |
| `tests/data/` | Test data files (traces, protobuf files) | N/A | `chakra.0.et`, `feeder_tests_trace.tar.gz` |

**Sources:** [tests/feeder/tests.cpp:1-139](), [tests/converter/test_pytorch_tensor.py:1-60]()

## Python Unit Testing

### pytest Configuration and Execution

The Python test suite uses `pytest` as the testing framework. Tests are executed through the GitHub Actions workflow, which first installs Chakra along with external dependencies (PARAM and HTA) before running the test suite.

```mermaid
graph LR
    subgraph Setup["Test Setup"]
        install_chakra["pip install ."]
        install_param["Install PARAM<br/>from facebookresearch"]
        install_hta["Install HTA<br/>from facebookresearch"]
        install_deps["pip install -r<br/>requirements-dev.txt"]
    end
    
    subgraph Execution["Test Execution"]
        pytest_cmd["python -m pytest -vv tests"]
    end
    
    install_chakra --> install_param
    install_param --> install_hta
    install_hta --> install_deps
    install_deps --> pytest_cmd
```

**Sources:** [.github/workflows/python_tests.yml:18-44]()

### Running Python Tests Locally

To execute Python tests locally:

```bash
# Install Chakra
pip install .

# Install external dependencies
git clone https://github.com/facebookresearch/param.git
cd param/et_replay
git checkout 7b19f586dd8b267333114992833a0d7e0d601630
pip install .
cd ../..

git clone https://github.com/facebookresearch/HolisticTraceAnalysis.git
cd HolisticTraceAnalysis
git checkout d731cc2e2249976c97129d409a83bd53d93051f6
git submodule update --init
pip install -r requirements.txt
pip install -e .
cd ..

# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
python -m pytest -vv tests
```

**Sources:** [.github/workflows/python_tests.yml:18-44]()

### Example: PyTorchTensor Test Cases

The test suite includes comprehensive unit tests for data structures. The `test_pytorch_tensor.py` file demonstrates the testing pattern used throughout the codebase:

```mermaid
graph TB
    subgraph TestCases["test_pytorch_tensor.py Test Cases"]
        test_init["test_pytorch_tensor_initialization()"]
        test_valid["test_pytorch_tensor_is_valid()"]
        test_props["test_pytorch_tensor_properties()"]
        test_storage["test_pytorch_tensor_has_valid_storage_id()"]
        test_convert["test_list_to_pytorch_tensor()"]
    end
    
    subgraph TargetClass["Target: PyTorchTensor"]
        constructor["__init__(tensor_data)"]
        is_valid["is_valid()"]
        properties["tensor_id, storage_id,<br/>offset, num_elem, elem_bytes"]
        has_storage["has_valid_storage_id()"]
        factory["list_to_pytorch_tensor()"]
    end
    
    test_init --> constructor
    test_valid --> is_valid
    test_props --> properties
    test_storage --> has_storage
    test_convert --> factory
```

**Sources:** [tests/converter/test_pytorch_tensor.py:1-60]()

Key testing patterns observed in [tests/converter/test_pytorch_tensor.py:4-60]():
- **Initialization tests**: Verify object creation with valid data
- **Validation tests**: Check `is_valid()` method with both valid and invalid inputs
- **Property tests**: Verify computed properties return correct values
- **Edge case tests**: Test boundary conditions like invalid storage IDs
- **Factory function tests**: Verify helper functions produce correct objects

## C++ Feeder Testing

### Google Test Framework Integration

The C++ feeder tests use the Google Test framework to validate the `ETFeeder` and `ETFeederNode` classes. The test suite is defined in [tests/feeder/tests.cpp:1-139]().

```mermaid
graph TB
    subgraph TestFixture["ETFeederTest Fixture"]
        setup["SetUp(filename)<br/>Creates ETFeeder instance"]
        teardown["TearDown()<br/>Deletes ETFeeder instance"]
        trace_member["ETFeeder* trace"]
    end
    
    subgraph TestCases["Test Cases"]
        test_node_id["ConstructorNodeIDTest<br/>Validates node IDs 216, 432"]
        test_node_vals["ConstructorNodeValuesTest<br/>Checks node types & attributes"]
        test_children["ConstructorETFeederTest<br/>Verifies children [217, 430, 435]"]
        test_remove["RemoveTest<br/>Tests removeNode(216)"]
        test_remove_get["RemoveAndGetNextTest<br/>Remove then get same node"]
        test_free["FreeChildrenTest<br/>Tests freeChildrenNodes(216)"]
        test_has_nodes["HasNodesToIssueTest<br/>Checks hasNodesToIssue()"]
        test_push["PushBackIssuableNodeTest<br/>Tests pushBackIssuableNode(217)"]
        test_add["AddNodeTest<br/>Tests addNode()"]
        test_get_children["NodeGetChildrenTest<br/>Tests node->getChildren()"]
    end
    
    subgraph TargetClasses["Target Classes"]
        ETFeeder["ETFeeder<br/>et_feeder.cpp"]
        ETFeederNode["ETFeederNode<br/>et_feeder_node.cpp"]
    end
    
    setup --> trace_member
    teardown --> trace_member
    
    test_node_id --> ETFeeder
    test_node_vals --> ETFeederNode
    test_children --> ETFeederNode
    test_remove --> ETFeeder
    test_remove_get --> ETFeeder
    test_free --> ETFeeder
    test_has_nodes --> ETFeeder
    test_push --> ETFeeder
    test_add --> ETFeeder
    test_get_children --> ETFeederNode
```

**Sources:** [tests/feeder/tests.cpp:4-139]()

### Test Fixture Structure

The `ETFeederTest` class inherits from `::testing::Test` and provides setup/teardown methods:

- **SetUp**: [tests/feeder/tests.cpp:9-11]() creates an `ETFeeder` instance with the specified trace file
- **TearDown**: [tests/feeder/tests.cpp:13-15]() deletes the `ETFeeder` instance to prevent memory leaks
- **trace member**: [tests/feeder/tests.cpp:17]() holds the `ETFeeder` pointer used across test cases

### Key Test Categories

#### Node Identity and Attributes Tests

Tests that verify node ID assignment and attribute reading:
- `ConstructorNodeIDTest` [tests/feeder/tests.cpp:20-29](): Validates that first node has ID 216 and second has ID 432
- `ConstructorNodeValuesTest` [tests/feeder/tests.cpp:31-49](): Checks node types (COMP_NODE, COMM_COLL_NODE), CPU operation status, and custom attributes like `rf_id`

#### Dependency Graph Tests

Tests that verify parent-child relationships:
- `ConstructorETFeederTest` [tests/feeder/tests.cpp:51-59](): Verifies node 216 has children with IDs [217, 430, 435]
- `NodeGetChildrenTest` [tests/feeder/tests.cpp:126-134](): Tests the `getChildren()` method returns correct child nodes

#### Node Management Tests

Tests for adding, removing, and querying nodes:
- `RemoveTest` [tests/feeder/tests.cpp:61-74](): Tests `removeNode(216)` and verifies lookup fails after removal
- `AddNodeTest` [tests/feeder/tests.cpp:115-124](): Tests removing then re-adding the same node
- `HasNodesToIssueTest` [tests/feeder/tests.cpp:96-103](): Validates `hasNodesToIssue()` returns correct status

#### Issuance Queue Tests

Tests for the node issuance mechanism:
- `PushBackIssuableNodeTest` [tests/feeder/tests.cpp:105-113](): Tests `pushBackIssuableNode(217)` adds node to back of queue
- `FreeChildrenTest` [tests/feeder/tests.cpp:85-94](): Tests `freeChildrenNodes(216)` makes children issuable
- `RemoveAndGetNextTest` [tests/feeder/tests.cpp:76-83](): Verifies that removed nodes can still be retrieved via `getNextIssuableNode()`

### Building and Running C++ Tests

The feeder tests are built and executed through a custom GitHub Actions workflow [.github/workflows/feeder_tests.yml:1-37]():

```mermaid
graph TB
    install_protoc["Install protoc & libprotobuf-dev"]
    install_gtest["Install libgtest-dev"]
    extract_trace["Extract tests/data/feeder_tests_trace.tar.gz"]
    compile_proto["Compile et_def.proto<br/>to et_def.pb.cc"]
    compile_pb["Compile et_def.pb.o"]
    compile_feeder["Compile et_feeder.o"]
    compile_node["Compile et_feeder_node.o"]
    compile_protoio["Compile protoio.o"]
    compile_tests["Compile tests.o"]
    link_exe["Link feeder_tests executable"]
    run_tests["./feeder_tests"]
    
    install_protoc --> compile_proto
    install_gtest --> compile_tests
    extract_trace --> compile_tests
    compile_proto --> compile_pb
    compile_pb --> link_exe
    compile_feeder --> link_exe
    compile_node --> link_exe
    compile_protoio --> link_exe
    compile_tests --> link_exe
    link_exe --> run_tests
```

**Sources:** [.github/workflows/feeder_tests.yml:12-37]()

To build and run C++ tests locally:

```bash
# Install dependencies
sudo apt update
sudo apt install protobuf-compiler libprotobuf-dev libgtest-dev

# Extract test data
tar -xvf tests/data/feeder_tests_trace.tar.gz

# Build protobuf definitions
protoc et_def.proto \
  --proto_path=schema/protobuf \
  --cpp_out=schema/protobuf

# Compile components
g++ -Wall -I src/third_party/utils -I schema/protobuf -I src/feeder \
  -c schema/protobuf/et_def.pb.cc -o schema/protobuf/et_def.pb.o

g++ -Wall -I src/third_party/utils -I schema/protobuf -I src/feeder \
  -c src/feeder/et_feeder.cpp -o src/feeder/et_feeder.o

g++ -Wall -I src/third_party/utils -I schema/protobuf -I src/feeder \
  -c src/feeder/et_feeder_node.cpp -o src/feeder/et_feeder_node.o

g++ -Wall -I src/third_party/utils -I schema/protobuf -I src/feeder \
  -c src/third_party/utils/protoio.cc -o src/third_party/utils/protoio.o

g++ -Wall -I src/third_party/utils -I schema/protobuf -I src/feeder \
  -c tests/feeder/tests.cpp -o tests/feeder/tests.o

# Link executable
g++ -Wall -I src/third_party/utils -I schema/protobuf -I src/feeder \
  -o feeder_tests schema/protobuf/et_def.pb.o src/feeder/et_feeder.o \
  src/feeder/et_feeder_node.o src/third_party/utils/protoio.o \
  tests/feeder/tests.o -lgtest -lgtest_main -lprotobuf -lpthread

# Run tests
./feeder_tests
```

**Sources:** [.github/workflows/feeder_tests.yml:23-37]()

## Test Data Management

### Trace Files for Testing

The test suite uses pre-generated trace files stored in `tests/data/`:

| File | Purpose | Used By |
|------|---------|---------|
| `chakra.0.et` | Protobuf trace with nodes 216, 432, etc. | C++ feeder tests |
| `feeder_tests_trace.tar.gz` | Compressed test traces | CI/CD workflow |

The C++ tests consistently reference node ID 216 as the first issuable node and verify its children (217, 430, 435), indicating this is a well-defined test fixture.

**Sources:** [tests/feeder/tests.cpp:21-58](), [.github/workflows/feeder_tests.yml:20-21]()

### Test Data Generation

While specific test data generation utilities are not detailed in the provided files, the system includes a `chakra_generator` tool (see [chakra_generator](#5.3)) that can create synthetic execution traces for testing purposes.

## Development Dependencies

The test suite requires several development dependencies managed through [requirements-dev.txt:1-5]():

| Package | Version | Purpose |
|---------|---------|---------|
| `pyright` | 1.1.359 | Static type checking for Python code |
| `pytest` | 8.1.1 | Python unit test framework |
| `ruff` | 0.3.7 | Fast Python linter and formatter |
| `vulture` | 2.11 | Dead code detection |

**Sources:** [requirements-dev.txt:1-5]()

## Linting and Code Quality

The testing framework integrates with linting workflows that enforce code quality standards:

### Python Linting Workflow

The Python linting workflow [.github/workflows/python_lint.yml:1-33]() executes on every pull request:

```mermaid
graph LR
    checkout["Checkout Code"]
    setup_python["Setup Python 3.10.14"]
    install_deps["Install requirements-dev.txt"]
    ruff_format["ruff format ."]
    ruff_check["ruff check ."]
    pyright_check["pyright"]
    vulture_check["vulture src/ tests/"]
    
    checkout --> setup_python
    setup_python --> install_deps
    install_deps --> ruff_format
    ruff_format --> ruff_check
    ruff_check --> pyright_check
    pyright_check --> vulture_check
```

**Sources:** [.github/workflows/python_lint.yml:9-32]()

### C++ Linting Workflow

The C++ linting workflow [.github/workflows/cpp_lint.yml:1-20]() uses `clang-format` version 16:

- **Source patterns**: All `.cc`, `.cpp`, `.h`, `.hh` files
- **Style**: Defined in project `.clang-format` file
- **Action**: `DoozyX/clang-format-lint-action@v0.18.1`

**Sources:** [.github/workflows/cpp_lint.yml:10-19]()

## Integration with CI/CD

All test workflows are triggered automatically:

| Workflow | Trigger | Duration Estimate |
|----------|---------|-------------------|
| Python Tests | `pull_request` | ~2-3 minutes (includes PARAM & HTA installation) |
| Feeder Tests | `push`, `pull_request` | ~1-2 minutes |
| Python Lint | `pull_request` | ~30 seconds |
| C++ Lint | `pull_request` | ~20 seconds |

The comprehensive testing and linting ensure that:
1. Python trace processing components function correctly
2. C++ feeder system maintains correct dependency graph semantics
3. Code follows project style guidelines
4. No dead code accumulates in the repository
5. Static type checking prevents type-related bugs

**Sources:** [.github/workflows/python_tests.yml:3](), [.github/workflows/feeder_tests.yml:3](), [.github/workflows/python_lint.yml:3](), [.github/workflows/cpp_lint.yml:3]()

## Best Practices for Writing Tests

Based on the existing test structure:

1. **Test Fixtures**: Use setup/teardown patterns to initialize test resources [tests/feeder/tests.cpp:4-18]()
2. **Assertion Specificity**: Use specific assertions like `ASSERT_EQ(value, expected)` rather than generic boolean checks [tests/feeder/tests.cpp:24-28]()
3. **Test Data**: Store test data files in `tests/data/` directory with descriptive names
4. **Test Naming**: Use descriptive test names that indicate what is being tested (e.g., `test_pytorch_tensor_is_valid`) [tests/converter/test_pytorch_tensor.py:11]()
5. **Edge Cases**: Include tests for invalid inputs and boundary conditions [tests/converter/test_pytorch_tensor.py:14-26]()
6. **Isolation**: Each test should be independent and not rely on execution order [tests/feeder/tests.cpp:20-134]()

**Sources:** [tests/feeder/tests.cpp:1-139](), [tests/converter/test_pytorch_tensor.py:1-60]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/cpp_lint.yml](.github/workflows/cpp_lint.yml)
- [.github/workflows/feeder_tests.yml](.github/workflows/feeder_tests.yml)
- [.github/workflows/python_lint.yml](.github/workflows/python_lint.yml)
- [.github/workflows/python_tests.yml](.github/workflows/python_tests.yml)
- [requirements-dev.txt](requirements-dev.txt)
- [src/feeder/et_feeder.cpp](src/feeder/et_feeder.cpp)
- [src/feeder/et_feeder.h](src/feeder/et_feeder.h)
- [src/trace_link/chakra_device_trace_loader.py](src/trace_link/chakra_device_trace_loader.py)
- [tests/converter/test_pytorch_tensor.py](tests/converter/test_pytorch_tensor.py)
- [tests/data/feeder_tests_trace.tar.gz](tests/data/feeder_tests_trace.tar.gz)

</details>



This page documents the continuous integration (CI) system for the Chakra project, including automated workflows for code quality checks, testing, and validation. The CI system ensures code consistency, prevents regressions, and maintains high quality standards across Python and C++ components.

For information about the testing framework itself, see [Testing Framework](#6.2). For build system details, see [Build System and Dependencies](#6.1).

## CI Pipeline Overview

The Chakra CI system uses GitHub Actions to implement three main automated workflows that execute on every pull request. These workflows provide comprehensive validation of code changes before they are merged.

**CI Pipeline Architecture**

```mermaid
graph TD
    A["Pull Request Created"] --> B["Trigger CI Workflows"]
    
    B --> C["cpp_lint.yml"]
    B --> D["python_lint.yml"] 
    B --> E["python_tests.yml"]
    
    C --> F["clang-format-lint-action"]
    F --> G["C++ Code Quality Check"]
    
    D --> H["Setup Python 3.10.14"]
    H --> I["Install requirements-dev.txt"]
    I --> J["ruff format & check"]
    J --> K["pyright Type Check"]
    K --> L["vulture Dead Code Check"]
    
    E --> M["Setup Python 3.10.14"]
    M --> N["Install Chakra Package"]
    N --> O["Install PARAM Dependency"]
    O --> P["Install HTA Dependency"]
    P --> Q["Install Dev Dependencies"]
    Q --> R["pytest Execution"]
    
    G --> S["CI Status Report"]
    L --> S
    R --> S
    
    S --> T["Merge Ready / Needs Fixes"]
```

**Sources:** [.github/workflows/cpp_lint.yml:1-20](), [.github/workflows/python_lint.yml:1-33](), [.github/workflows/python_tests.yml:1-45]()

## Code Quality Workflows

### C++ Code Formatting and Linting

The `cpp_lint.yml` workflow ensures consistent C++ code formatting across the codebase using clang-format.

| Component | Configuration |
|-----------|---------------|
| Trigger | `on: pull_request` |
| Runner | `ubuntu-latest` |
| Action | `DoozyX/clang-format-lint-action@v0.18.1` |
| File Extensions | `cc,cpp,h,hh` |
| clang-format Version | `16` |
| Style Configuration | `file` (uses local .clang-format config) |

**C++ Lint Workflow Details**

```mermaid
graph LR
    A["PR Trigger"] --> B["actions/checkout@v2"]
    B --> C["DoozyX/clang-format-lint-action@v0.18.1"]
    C --> D["Source: '.'"]
    C --> E["Extensions: 'cc,cpp,h,hh'"]
    C --> F["clangFormatVersion: 16"]
    C --> G["Style: file"]
    
    D --> H["Format Check Result"]
    E --> H
    F --> H
    G --> H
```

**Sources:** [.github/workflows/cpp_lint.yml:6-20]()

### Python Code Quality Pipeline

The `python_lint.yml` workflow implements multiple layers of Python code quality checks using modern tooling.

**Python Quality Tools Pipeline**

```mermaid
graph TD
    A["python_lint.yml"] --> B["actions/setup-python@v2"]
    B --> C["Python 3.10.14"]
    C --> D["pip install -r requirements-dev.txt"]
    
    D --> E["ruff format ."]
    D --> F["ruff check ."]
    D --> G["pyright"]
    D --> H["vulture src/ tests/"]
    
    E --> I["Code Formatting"]
    F --> J["Linting Rules"]
    G --> K["Type Checking"]
    H --> L["Dead Code Detection"]
    
    I --> M["Quality Report"]
    J --> M
    K --> M
    L --> M
```

The workflow executes four distinct quality checks:

1. **ruff format**: Automatic code formatting
2. **ruff check**: Linting and style violations
3. **pyright**: Static type checking
4. **vulture**: Detection of unused code

**Sources:** [.github/workflows/python_lint.yml:18-32]()

## Testing Pipeline

### Python Unit Testing Workflow

The `python_tests.yml` workflow provides comprehensive testing of the Python components, including integration with external dependencies.

**Test Environment Setup**

```mermaid
graph TD
    A["python_tests.yml"] --> B["Setup Python 3.10.14"]
    B --> C["pip install ."]
    C --> D["Clone PARAM Repository"]
    D --> E["git checkout 7b19f586dd8b267333114992833a0d7e0d601630"]
    E --> F["pip install . (PARAM)"]
    F --> G["Clone HolisticTraceAnalysis"]
    G --> H["git checkout d731cc2e2249976c97129d409a83bd53d93051f6"]
    H --> I["git submodule update --init"]
    I --> J["pip install -r requirements.txt (HTA)"]
    J --> K["pip install -e . (HTA)"]
    K --> L["pip install -r requirements-dev.txt"]
    L --> M["python -m pytest -vv tests"]
```

**Sources:** [.github/workflows/python_tests.yml:18-44]()

## Dependencies and External Integrations

### Required External Libraries

The CI system integrates with two critical external research projects that Chakra depends on:

| Dependency | Repository | Commit Hash | Purpose |
|------------|------------|-------------|---------|
| PARAM | `facebookresearch/param` | `7b19f586dd8b267333114992833a0d7e0d601630` | Trace replay functionality |
| HTA | `facebookresearch/HolisticTraceAnalysis` | `d731cc2e2249976c97129d409a83bd53d93051f6` | Holistic trace analysis |

**External Dependency Integration**

```mermaid
graph LR
    A["CI Test Workflow"] --> B["facebookresearch/param"]
    A --> C["facebookresearch/HolisticTraceAnalysis"]
    
    B --> D["et_replay Module"]
    C --> E["HTA Analysis Tools"]
    
    D --> F["Chakra Integration Tests"]
    E --> F
    
    F --> G["pytest Execution"]
```

The workflow pins specific commit hashes to ensure reproducible builds and prevent upstream changes from breaking the CI pipeline.

**Sources:** [.github/workflows/python_tests.yml:22-36]()

## Workflow Triggers and Execution

### Trigger Configuration

All three CI workflows use identical trigger configuration:

```yaml
on: pull_request
```

This ensures that every pull request undergoes complete validation before merge consideration.

### Execution Environment

| Workflow | Runner | Python Version | Key Dependencies |
|----------|--------|----------------|------------------|
| `cpp_lint` | `ubuntu-latest` | N/A | clang-format 16 |
| `python_lint` | `ubuntu-latest` | 3.10.14 | ruff, pyright, vulture |
| `python_tests` | `ubuntu-latest` | 3.10.14 | PARAM, HTA, pytest |

**CI Execution Flow**

```mermaid
graph TD
    A["Pull Request Event"] --> B["GitHub Actions Trigger"]
    B --> C["Parallel Workflow Execution"]
    
    C --> D["cpp_lint Job"]
    C --> E["python_lint Job"] 
    C --> F["python_tests Job"]
    
    D --> G["ubuntu-latest Runner"]
    E --> H["ubuntu-latest Runner"]
    F --> I["ubuntu-latest Runner"]
    
    G --> J["C++ Quality Check"]
    H --> K["Python Quality Checks"]
    I --> L["Python Test Suite"]
    
    J --> M["CI Status Badge"]
    K --> M
    L --> M
    
    M --> N["Pass/Fail Result"]
```

**Sources:** [.github/workflows/cpp_lint.yml:3](), [.github/workflows/python_lint.yml:3](), [.github/workflows/python_tests.yml:3]()

The CI system provides automated quality assurance and prevents regression through comprehensive validation of both code quality and functionality across all supported components of the Chakra framework.

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [README.md](README.md)
- [proto.lock](proto.lock)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document explains the process for contributing code, documentation, and other improvements to the Chakra project. It covers the Contributor License Agreement (CLA) requirements, pull request workflow, code quality standards, and community participation guidelines.

For information about the build system and package structure, see [Build System and Package Structure](#7.1). For details about the testing framework, see [Testing Framework](#7.3). For information about CI/CD workflows, see [Continuous Integration](#7.4).

---

## MLCommons Contributor License Agreement

As a MLCommons project, all contributors must sign the MLCommons Contributor License Agreement (CLA) before their contributions can be merged. The CLA process is automated through the CLA bot.

### CLA Bot Workflow

```mermaid
flowchart TD
    PR["Pull Request Opened<br/>(pull_request_target event)"] --> CLABot["CLA Bot Check<br/>(mlcommons/cla-bot)"]
    CLABot --> CheckSignature{"Contributor<br/>Signed CLA?"}
    
    CheckSignature -->|"Yes"| AllSigned["Post Comment:<br/>All Contributors Signed"]
    CheckSignature -->|"No"| NotSigned["Post Comment:<br/>Request CLA Signature"]
    
    NotSigned --> ContribSign["Contributor Posts:<br/>Custom Sign Comment"]
    ContribSign --> CommitSig["Bot Commits Signature<br/>to mlcommons/systems<br/>cla-bot/v1/cla.json"]
    CommitSig --> Recheck["Recheck Triggered"]
    
    Recheck --> CLABot
    
    AllSigned --> PRReady["PR Ready for Review"]
    
    IssueComment["Issue Comment: 'recheck'"] --> CLABot
    
    style CLABot fill:#f9f9f9
    style CommitSig fill:#f9f9f9
```

**CLA Bot Workflow**: Shows the automated CLA verification process that runs on every pull request.

The CLA bot is configured in [.github/workflows/cla.yml:1-36]() and performs the following operations:

| Trigger Event | Action |
|---------------|--------|
| `pull_request_target` (opened, closed, synchronize) | Check all contributors against CLA signatures |
| `issue_comment` with body "recheck" | Re-validate CLA status |

**Configuration Details**:
- **Signature Storage**: `mlcommons/systems` repository at `cla-bot/v1/cla.json` [.github/workflows/cla.yml:21-26]()
- **Target Branch**: `main` [.github/workflows/cla.yml:23]()
- **Allowlist**: Special users/bots that bypass CLA requirement [.github/workflows/cla.yml:24]()
- **Required Tokens**: 
  - `GITHUB_TOKEN` for PR operations [.github/workflows/cla.yml:17]()
  - `MLCOMMONS_BOT_CLA_TOKEN` for signature commits [.github/workflows/cla.yml:19]()

If you have not signed the CLA, the bot will post a comment with instructions. Follow the instructions in the comment to complete the signing process.

Sources: [.github/workflows/cla.yml:1-36]()

---

## Pull Request Workflow

### Fork and Branch Strategy

```mermaid
flowchart LR
    subgraph "Upstream Repository"
        main["mlcommons/chakra<br/>main branch"]
    end
    
    subgraph "Contributor Fork"
        forkmain["contributor/chakra<br/>main branch"]
        feature["contributor/chakra<br/>feature-branch"]
    end
    
    subgraph "Local Development"
        local["Local Clone"]
        changes["Code Changes"]
    end
    
    main -->|"Fork"| forkmain
    forkmain -->|"Clone"| local
    local -->|"Create Branch"| changes
    changes -->|"Push"| feature
    feature -->|"Pull Request"| main
    
    main -.->|"Sync Regularly"| forkmain
```

**Fork and Branch Strategy**: Standard GitHub fork-based contribution workflow.

### Contribution Steps

1. **Fork the Repository**: Create a fork of `mlcommons/chakra` to your GitHub account

2. **Clone and Setup**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/chakra.git
   cd chakra
   git remote add upstream https://github.com/mlcommons/chakra.git
   ```

3. **Create Feature Branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

4. **Make Changes**: Implement your changes following the code quality requirements below

5. **Sync with Upstream**:
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

6. **Push and Create PR**:
   ```bash
   git push origin feature/your-feature-name
   ```
   Then create a pull request from your fork to `mlcommons/chakra:main`

7. **CLA Verification**: The CLA bot will automatically check your CLA status

8. **CI Validation**: All CI workflows must pass before merge

Sources: [README.md:19-21]()

---

## Code Quality Requirements

### Quality Gates and CI Integration

```mermaid
flowchart TB
    PR["Pull Request"] --> CLA["CLA Bot Check<br/>.github/workflows/cla.yml"]
    PR --> PyLint["Python Linting<br/>.github/workflows/lint-python.yml"]
    PR --> CppLint["C++ Linting<br/>.github/workflows/lint-cpp.yml"]
    PR --> PyTests["Python Tests<br/>.github/workflows/test-python.yml"]
    PR --> CppTests["C++ Feeder Tests<br/>.github/workflows/test-cpp-feeder.yml"]
    PR --> E2ETests["End-to-End Tests<br/>.github/workflows/test-end-to-end.yml"]
    PR --> CodeQL["CodeQL Analysis<br/>.github/workflows/codeql.yml"]
    
    CLA --> AllChecks{"All Checks<br/>Passed?"}
    PyLint --> AllChecks
    CppLint --> AllChecks
    PyTests --> AllChecks
    CppTests --> AllChecks
    E2ETests --> AllChecks
    CodeQL --> AllChecks
    
    AllChecks -->|"Yes"| ReviewReady["Ready for<br/>Code Review"]
    AllChecks -->|"No"| FixRequired["Fix Issues"]
    
    ReviewReady --> Approved["Review Approved"]
    Approved --> Merge["Merge to main"]
    
    FixRequired --> PR
    
    style AllChecks fill:#f9f9f9
    style Merge fill:#f9f9f9
```

**Quality Gates**: All automated checks that must pass before a pull request can be merged.

### Linting Standards

All code must pass automated linting checks before merge. The project uses language-specific linting tools:

| Language | Tools | Workflow File |
|----------|-------|---------------|
| Python | `flake8`, `black`, `isort`, `mypy` | `.github/workflows/lint-python.yml` |
| C++ | `clang-format`, `cpplint` | `.github/workflows/lint-cpp.yml` |

**Python Linting Requirements**:
- Code formatting with `black`
- Import sorting with `isort`
- Style checking with `flake8`
- Type checking with `mypy`

**C++ Linting Requirements**:
- Code formatting with `clang-format`
- Style checking with `cpplint`

Run linting locally before pushing:
```bash
# Python linting
black .
isort .
flake8 .
mypy .

# C++ linting (if modifying C++ code)
clang-format -i src/**/*.cpp src/**/*.h
cpplint src/**/*.cpp src/**/*.h
```

Sources: [README.md:19-21]() (references to CI workflows)

### Testing Requirements

All contributions must include appropriate tests. For detailed information about the testing framework, see [Testing Framework](#7.3).

**Test Categories**:
- **Python Unit Tests**: Test individual Python modules and functions
- **C++ Feeder Tests**: Test the C++ execution trace feeder components
- **End-to-End Tests**: Validate complete workflows from trace collection to simulation

**Running Tests Locally**:
```bash
# Python tests
pytest tests/

# C++ feeder tests
cd build && ctest

# End-to-end tests (requires full installation)
bash tests/test-end-to-end.sh
```

### Documentation Requirements

All code contributions should include appropriate documentation:

1. **Code Documentation**:
   - Python: Docstrings for all classes and public methods
   - C++: Doxygen-style comments for public APIs

2. **API Changes**: Update relevant API reference pages (see [API Reference](#8))

3. **Feature Additions**: Update user-facing documentation in `USER_GUIDE.md`

4. **Schema Changes**: Update protocol buffer documentation if modifying [proto/et_def.proto]()

Sources: [README.md:13]() (references USER_GUIDE.md)

---

## Development Workflow Details

### Build System Integration

The project uses a custom build system based on `setuptools` with gRPC code generation. Understanding the build process is essential for contributing:

```mermaid
flowchart LR
    setup["setup.py<br/>setuptools entry point"] --> buildgrpc["build_grpc Command<br/>Custom build class"]
    buildgrpc --> grpctools["grpcio-tools<br/>Protobuf compiler"]
    buildgrpc --> defaultbuild["Default build<br/>sub-commands"]
    
    grpctools --> protopy["Python protobuf<br/>et_def_pb2.py"]
    grpctools --> protocpp["C++ protobuf<br/>et_def.pb.h/.cc"]
    
    pyproject["pyproject.toml<br/>Package metadata"] -.->|"Configuration"| setup
    
    protopy --> pypackage["Python Package<br/>chakra"]
    protocpp --> cpplib["C++ Library<br/>et_feeder"]
    
    style buildgrpc fill:#f9f9f9
```

**Build System Integration**: Shows how the custom `build_grpc` command integrates protobuf compilation.

The `build_grpc` class in [setup.py:4-15]() extends the standard build process to include gRPC code generation before package assembly. This ensures that protobuf definitions are compiled for both Python and C++ components.

**Key Build Components**:
- `setup.py`: Main build configuration with custom `build_grpc` command [setup.py:1-19]()
- `pyproject.toml`: Package metadata and dependencies (referenced but not shown)
- `proto/et_def.proto`: Protocol buffer schema definition

Sources: [setup.py:1-19]()

### Making Changes to Core Components

When contributing to core components, be aware of their importance and dependencies:

| Component | Importance | Key Considerations |
|-----------|------------|-------------------|
| `TraceLinker` | 56.41% | Most critical component; changes require extensive testing |
| `PyTorchConverter` | 51.70% | Second most important; changes affect all downstream consumers |
| `ETFeeder` | 31.65% | C++ component; requires C++ testing |
| Protocol Buffer Schema | High Impact | Changes affect language boundary; requires version management |

**When Modifying Protocol Buffers**:
1. Ensure backward compatibility when possible
2. Update schema version in `GlobalMetadata`
3. Update both Python and C++ code that uses the schema
4. Test with existing trace files to ensure compatibility

**When Modifying Core Converters/Linkers**:
1. Add unit tests for new functionality
2. Run end-to-end tests with real traces
3. Validate against simulation results
4. Update visualization tools if output format changes

---

## Community Participation

### MLCommons Working Group

Chakra is developed as part of the MLCommons Chakra Working Group. To participate in design decisions and roadmap planning:

1. **Join the Working Group**: Visit [MLCommons Chakra Working Group](https://mlcommons.org/en/groups/research-chakratracebench/)
2. **Attend Meetings**: Regular working group meetings discuss future directions
3. **Mailing List**: Subscribe to the MLCommons mailing list for announcements

### Communication Channels

| Channel | Purpose |
|---------|---------|
| GitHub Issues | Bug reports, feature requests, questions |
| Pull Requests | Code contributions, documentation updates |
| MLCommons Working Group | Design discussions, roadmap planning |
| GitHub Discussions | General questions and community support |

### Types of Contributions

The project welcomes various types of contributions:

**Code Contributions**:
- Bug fixes in existing components
- New trace converters for additional frameworks
- Performance improvements
- New visualization capabilities

**Documentation Contributions**:
- Improvements to user guide
- API documentation updates
- Example workflows and tutorials
- Wiki page enhancements

**Testing Contributions**:
- Additional test cases
- New test traces from real workloads
- CI/CD improvements
- Performance benchmarks

**Schema Contributions**:
- Extensions to protocol buffer schema
- Support for new operation types
- Metadata enhancements

Sources: [README.md:7]() (MLCommons reference), [README.md:19-21]() (contributing reference)

---

## Contribution Checklist

Before submitting a pull request, ensure:

- [ ] CLA signed (will be checked automatically by bot)
- [ ] Code follows linting standards (Python: `black`, `isort`, `flake8`, `mypy`; C++: `clang-format`, `cpplint`)
- [ ] All tests pass locally
- [ ] New functionality includes tests
- [ ] Documentation updated (docstrings, user guide, API reference)
- [ ] Commit messages are clear and descriptive
- [ ] Branch is up-to-date with `upstream/main`
- [ ] Pull request description explains changes and rationale
- [ ] Breaking changes are clearly documented

### Review Process

1. **Automated Checks**: All CI workflows must pass
2. **Code Review**: At least one maintainer approval required
3. **Testing**: Additional testing for high-impact changes
4. **Documentation Review**: Verify documentation is complete and accurate
5. **Final Approval**: Maintainer merges the PR

Sources: [README.md:19-21](), [.github/workflows/cla.yml:1-36]()

---

## Getting Help

If you encounter issues or have questions during the contribution process:

1. **Check Existing Documentation**: Review the [User Guide](USER_GUIDE.md) and wiki pages
2. **Search Issues**: Look for similar issues or questions
3. **Create an Issue**: Open a new issue with detailed information
4. **Ask in Working Group**: Bring complex questions to the MLCommons working group meetings

The maintainers and community are committed to making Chakra an open and welcoming project for all contributors.

Sources: [README.md:7](), [README.md:13](), [README.md:19-21]()

---

# Page: API Reference

# API Reference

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



This page provides a comprehensive reference for the Chakra API, documenting the core classes, methods, and data structures used throughout the codebase. The API is organized into three main layers: Python trace processing (trace linking), Python format conversion, and C++ execution trace feeding.

For architectural context and high-level design patterns, see [Architecture Overview](#3). For information about command-line tools that use these APIs, see [Command Line Tools](#5). For developer guidance on extending the APIs, see [Developer Guide](#7).

## API Architecture Overview

The Chakra API is structured in three primary layers that correspond to the main data processing pipeline. Each layer exposes a distinct set of classes and methods optimized for its specific role in the trace processing workflow.

```mermaid
graph TB
    subgraph "Python Trace Processing API"
        TL["TraceLinker<br/>src/trace_link/trace_linker.py"]
        CHL["ChakraHostTraceLoader<br/>src/trace_link/chakra_host_trace_loader.py"]
        CDL["ChakraDeviceTraceLoader<br/>src/trace_link/chakra_device_trace_loader.py"]
        KO["KinetoOperator<br/>src/trace_link/kineto_operator.py"]
        UID["UniqueIdAssigner<br/>src/trace_link/unique_id_assigner.py"]
        
        TL --> CHL
        TL --> CDL
        TL --> KO
        TL --> UID
    end
    
    subgraph "Python Conversion API"
        PTC["PyTorchConverter<br/>src/converter/pytorch_converter.py"]
        PTN["PyTorchNode<br/>src/converter/pytorch_node.py"]
        PTT["PyTorchTensor<br/>src/converter/pytorch_tensor.py"]
        
        PTC --> PTN
        PTN --> PTT
    end
    
    subgraph "C++ Feeder API"
        ETF["ETFeeder<br/>src/feeder/et_feeder.cpp"]
        ETFN["ETFeederNode<br/>src/feeder/et_feeder_node.cpp"]
        WN["WrapperNode<br/>src/feeder/wrapper_node.cpp"]
        JN["JSONNode<br/>src/feeder/json_node.cpp"]
        
        ETF --> ETFN
        ETF --> WN
        WN --> JN
    end
    
    subgraph "Protobuf Schema"
        PROTO["et_def.proto<br/>schema/protobuf/et_def.proto"]
    end
    
    TL -->|"produces"| JSON["Linked JSON ET+"]
    JSON -->|"consumed by"| PTC
    PTC -->|"produces"| PROTO
    PROTO -->|"consumed by"| ETF
    
    style TL fill:#f9f9f9
    style PTC fill:#f9f9f9
    style ETF fill:#f9f9f9
```

**Sources:** [src/trace_link/trace_linker.py:23-37](), [src/converter/pytorch_converter.py:24-33](), [src/feeder/et_feeder_node.cpp:6-54]()

## Core API Components

The Chakra API exposes four primary interfaces, each documented in detail in dedicated sub-pages:

| API Component | Primary Class | Purpose | Detailed Reference |
|---------------|---------------|---------|-------------------|
| Trace Linking | `TraceLinker` | Merges Chakra host and device traces, resolves dependencies | [TraceLinker API](#8.1) |
| Format Conversion | `PyTorchConverter` | Converts JSON traces to protobuf format with proper dependencies | [PyTorchConverter API](#8.2) |
| C++ Feeding | `ETFeeder`, `ETFeederNode` | Provides dependency-aware node streaming to simulators | [ETFeeder C++ API](#8.3) |
| Device Traces | `KinetoOperator` | Represents and classifies device trace events | [KinetoOperator API](#8.4) |

**Sources:** [src/trace_link/trace_linker.py:23-31](), [src/converter/pytorch_converter.py:24-32](), [src/feeder/et_feeder_node.h:12-48]()

## Python Trace Processing API

The trace processing API centers on the `TraceLinker` class, which orchestrates the merging of Chakra host execution traces with Kineto device traces. This is the most complex component in the codebase (56.41% importance score).

### TraceLinker Class Overview

```mermaid
classDiagram
    class TraceLinker {
        +ChakraHostTraceLoader chakra_host_trace_loader
        +ChakraDeviceTraceLoader chakra_device_trace_loader
        +UniqueIdAssigner id_assigner
        +__init__()
        +link(rank, chakra_host_trace, chakra_device_trace, output_file)
        +load_sync_dependencies(rank, kineto_file, annotation, instance_id)
        +enforce_inter_thread_order(kineto_tid_cpu_ops_map, threshold)
        +enforce_sync_dep(...)
        +link_traces(...)
        +map_host_to_device_ops(...)
        +group_gpu_ops_by_cpu_launchers(...)
        +find_parent_cpu_op(...)
        +link_ops(...)
    }
    
    class ChakraHostTraceLoader {
        +load(chakra_host_trace)
    }
    
    class ChakraDeviceTraceLoader {
        +load(chakra_device_trace)
    }
    
    class KinetoOperator {
        +int timestamp
        +int inclusive_dur
        +int exclusive_dur
        +str name
        +str category
        +int external_id
        +int rf_id
        +int tid
        +int correlation
        +int inter_thread_dep
        +List sync_dep
        +is_cpu_op()
        +is_gpu_op()
        +is_kernel_launch_op()
    }
    
    class UniqueIdAssigner {
        +generate_new_id()
    }
    
    TraceLinker --> ChakraHostTraceLoader
    TraceLinker --> ChakraDeviceTraceLoader
    TraceLinker --> UniqueIdAssigner
    TraceLinker ..> KinetoOperator
```

**Sources:** [src/trace_link/trace_linker.py:23-95]()

### Key TraceLinker Methods

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `link()` | `rank: int`<br/>`chakra_host_trace: str`<br/>`chakra_device_trace: str`<br/>`output_file: str` | `None` | Main entry point for linking traces |
| `load_sync_dependencies()` | `rank: int`<br/>`kineto_file: str`<br/>`annotation: str`<br/>`instance_id: int` | `Dict[int, List[int]]` | Uses HTA to identify synchronization dependencies |
| `enforce_inter_thread_order()` | `kineto_tid_cpu_ops_map: Dict[int, List[KinetoOperator]]`<br/>`threshold: int` | `Dict[int, List[KinetoOperator]]` | Establishes dependencies between thread groups |
| `link_traces()` | Multiple trace data structures | `Dict` | Links host and device operators to produce ET+ |
| `map_host_to_device_ops()` | Host and device operators | `Tuple[Dict, ...]` | Maps host operators to corresponding device operators |

**Sources:** [src/trace_link/trace_linker.py:39-94](), [src/trace_link/trace_linker.py:96-157](), [src/trace_link/trace_linker.py:159-195](), [src/trace_link/trace_linker.py:383-459]()

For complete method signatures, parameter details, and usage examples, see [TraceLinker API](#8.1).

## Python Conversion API

The conversion API is centered on the `PyTorchConverter` class, which transforms JSON execution traces into the Chakra protobuf format. This component handles the critical conversion from control dependencies (caller-callee relationships) to data dependencies (execution order).

### PyTorchConverter Class Overview

```mermaid
classDiagram
    class PyTorchConverter {
        +convert(input_filename, output_filename, simulate)
        +load_json_execution_traces(input_filename)
        +parse_json_trace(json_trace)
        +convert_json_to_protobuf_nodes(json_node_map, protobuf_node_map)
        +convert_ctrl_dep_to_data_dep(json_node_map, protobuf_node_map, chakra_node)
        +remove_dangling_nodes(protobuf_node_map)
        +identify_cyclic_dependencies(protobuf_node_map)
        +write_protobuf_execution_trace(output_filename, json_metadata, protobuf_node_map)
        +simulate_execution(json_node_map, protobuf_node_map, parent_to_children_map)
    }
    
    class PyTorchNode {
        +int id
        +str name
        +int parent
        +Dict inputs
        +Dict outputs
        +float inclusive_dur
        +float exclusive_dur
        +float ts
        +List~PyTorchNode~ children
        +List~PyTorchNode~ gpu_children
        +get_op_type()
        +is_cpu_op()
        +is_gpu_op()
        +is_metadata_op()
        +is_nccl_op()
    }
    
    class ChakraNode {
        +uint64 id
        +string name
        +NodeType type
        +repeated uint64 data_deps
        +repeated uint64 ctrl_deps
        +uint64 duration_micros
        +TensorProto inputs
        +TensorProto outputs
        +repeated AttributeProto attr
    }
    
    PyTorchConverter ..> PyTorchNode : "reads"
    PyTorchConverter ..> ChakraNode : "produces"
```

**Sources:** [src/converter/pytorch_converter.py:24-62](), [src/converter/pytorch_node.py:25-48]()

### Key PyTorchConverter Methods

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `convert()` | `input_filename: str`<br/>`output_filename: str`<br/>`simulate: bool` | `None` | Main entry point for conversion |
| `parse_json_trace()` | `json_trace: Dict` | `Tuple[Dict, Dict[int, PyTorchNode]]` | Parses JSON and creates PyTorchNode objects |
| `convert_json_to_protobuf_nodes()` | `json_node_map: Dict[int, PyTorchNode]`<br/>`protobuf_node_map: Dict[int, ChakraNode]` | `None` | Converts JSON nodes to protobuf nodes |
| `convert_ctrl_dep_to_data_dep()` | `json_node_map: Dict[int, PyTorchNode]`<br/>`protobuf_node_map: Dict[int, ChakraNode]`<br/>`chakra_node: ChakraNode` | `None` | Converts control deps to data deps via DFS |
| `identify_cyclic_dependencies()` | `protobuf_node_map: Dict[int, ChakraNode]` | `None` | Validates DAG structure, raises on cycles |

**Sources:** [src/converter/pytorch_converter.py:34-62](), [src/converter/pytorch_converter.py:78-109](), [src/converter/pytorch_converter.py:215-268](), [src/converter/pytorch_converter.py:405-492](), [src/converter/pytorch_converter.py:538-600]()

For complete method signatures, parameter details, and usage examples, see [PyTorchConverter API](#8.2).

## C++ Feeder API

The C++ feeder API provides high-performance trace feeding to simulators. The `ETFeeder` class reads protobuf traces and provides dependency-free nodes to simulators like ASTRA-sim, while `ETFeederNode` wraps individual protobuf nodes with dependency tracking.

### ETFeederNode Class Overview

```mermaid
classDiagram
    class ETFeederNode {
        -shared_ptr~Node~ node_
        -unordered_set~shared_ptr~ETFeederNode~~ children_set_
        -vector~shared_ptr~ETFeederNode~~ children_vec_
        -vector~uint64_t~ dep_unresolved_parent_ids_
        -unordered_map~string,AttributeProto~ other_attrs_
        -uint64_t id_
        -string name_
        -bool is_cpu_op_
        -uint64_t runtime_
        -uint64_t comm_size_
        -CollectiveCommType comm_type_
        -string pg_name_
        +ETFeederNode(shared_ptr~Node~ node)
        +shared_ptr~Node~ getChakraNode()
        +void addChild(shared_ptr~ETFeederNode~ node)
        +vector~shared_ptr~ETFeederNode~~ getChildren()
        +void addDepUnresolvedParentID(uint64_t node_id)
        +vector~uint64_t~ getDepUnresolvedParentIDs()
        +uint64_t id()
        +string name()
        +bool is_cpu_op()
        +NodeType type()
        +uint64_t runtime()
        +uint64_t comm_size()
        +CollectiveCommType comm_type()
        +string pg_name()
        +string get_inputs_values()
        +string get_inputs_shapes()
    }
    
    class ChakraProtoMsg_Node {
        <<protobuf>>
        +uint64 id
        +string name
        +NodeType type
        +uint64 duration_micros
        +TensorProto inputs
        +TensorProto outputs
        +repeated AttributeProto attr
        +repeated uint64 data_deps
    }
    
    ETFeederNode --> ChakraProtoMsg_Node : wraps
```

**Sources:** [src/feeder/et_feeder_node.h:12-84](), [src/feeder/et_feeder_node.cpp:6-54]()

### Key ETFeederNode Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `ETFeederNode(shared_ptr<Node>)` | Constructor | Wraps a protobuf node, parsing attributes |
| `getChakraNode()` | `shared_ptr<Node>` | Returns wrapped protobuf node |
| `addChild(shared_ptr<ETFeederNode>)` | `void` | Adds child node for dependency tracking |
| `getChildren()` | `vector<shared_ptr<ETFeederNode>>` | Returns all child nodes |
| `addDepUnresolvedParentID(uint64_t)` | `void` | Tracks unresolved parent dependencies |
| `getDepUnresolvedParentIDs()` | `vector<uint64_t>` | Returns list of unresolved dependencies |
| `id()` | `uint64_t` | Returns node ID |
| `name()` | `string` | Returns node name |
| `type()` | `NodeType` | Returns node type (COMP, COMM_COLL, etc.) |
| `runtime()` | `uint64_t` | Returns duration in microseconds |
| `comm_size()` | `uint64_t` | Returns communication size for comm nodes |
| `comm_type()` | `CollectiveCommType` | Returns collective type (ALL_REDUCE, etc.) |

**Sources:** [src/feeder/et_feeder_node.h:14-47](), [src/feeder/et_feeder_node.cpp:6-54](), [src/feeder/et_feeder_node.cpp:56-201]()

For complete API documentation including `ETFeeder` class methods and usage patterns, see [ETFeeder C++ API](#8.3).

## Data Structure APIs

Several supporting data structures are used throughout the Chakra APIs. These classes represent intermediate trace formats and provide utility methods.

### PyTorchNode

The `PyTorchNode` class represents a node in the JSON execution trace format, providing methods to query node types and manage relationships.

| Property/Method | Type | Description |
|-----------------|------|-------------|
| `id` | `int` | Unique node identifier |
| `name` | `str` | Operator name |
| `parent` | `Any` | Parent node ID (control dependency) |
| `children` | `List[PyTorchNode]` | Child nodes |
| `gpu_children` | `List[PyTorchNode]` | GPU-specific children |
| `inclusive_dur` | `float` | Inclusive duration (microseconds) |
| `exclusive_dur` | `float` | Exclusive duration (microseconds) |
| `ts` | `float` | Timestamp |
| `get_op_type()` | `PyTorchNodeType` | Returns CPU_OP, GPU_OP, LABEL, or METADATA |
| `is_cpu_op()` | `bool` | True if CPU operator |
| `is_gpu_op()` | `bool` | True if GPU operator |
| `is_nccl_op()` | `bool` | True if NCCL collective |
| `comm_size` | `int` (property) | Calculates communication size from tensors |

**Sources:** [src/converter/pytorch_node.py:25-123](), [src/converter/pytorch_node.py:124-233]()

### KinetoOperator

The `KinetoOperator` class represents device trace events from Kineto profiler, with methods to classify operator types.

| Property/Method | Type | Description |
|-----------------|------|-------------|
| `timestamp` | `int` | Event timestamp |
| `inclusive_dur` | `int` | Inclusive duration |
| `exclusive_dur` | `int` | Exclusive duration |
| `name` | `str` | Operator name |
| `category` | `str` | Event category (cpu_op, gpu_op, etc.) |
| `external_id` | `int` | External correlation ID |
| `rf_id` | `int` | Runtime function ID |
| `tid` | `int` | Thread ID |
| `correlation` | `int` | Correlation ID for GPU kernels |
| `inter_thread_dep` | `Optional[int]` | Inter-thread dependency |
| `sync_dep` | `List[int]` | Synchronization dependencies |
| `is_cpu_op()` | `bool` | True if CPU-side operator |
| `is_gpu_op()` | `bool` | True if GPU kernel |
| `is_kernel_launch_op()` | `bool` | True if CUDA kernel launch |

For complete documentation, see [KinetoOperator API](#8.4).

## Common Usage Patterns

### Pattern 1: Linking Traces

```python
from chakra.src.trace_link.trace_linker import TraceLinker

linker = TraceLinker()
linker.link(
    rank=0,
    chakra_host_trace="host_trace.json",
    chakra_device_trace="device_trace.json.gz",
    output_file="linked_trace.json"
)
```

**Sources:** [src/trace_link/trace_linker.py:39-94]()

### Pattern 2: Converting to Protobuf

```python
from chakra.src.converter.pytorch_converter import PyTorchConverter

converter = PyTorchConverter()
converter.convert(
    input_filename="linked_trace.json",
    output_filename="trace.et",
    simulate=False
)
```

**Sources:** [src/converter/pytorch_converter.py:34-62]()

### Pattern 3: Feeding Traces to Simulators

```cpp
#include "et_feeder.h"

ETFeeder feeder("trace.et");
std::shared_ptr<ETFeederNode> node;
while ((node = feeder.getNextIssuableNode()) != nullptr) {
    // Process node
    feeder.freeChildrenNodes(node->id());
}
```

**Sources:** [src/feeder/et_feeder_node.h:1-9]()

## API Versioning and Compatibility

The Chakra API supports multiple schema versions for backward compatibility:

| Schema Version | PyTorch Version | Support Status |
|----------------|-----------------|----------------|
| `1.0.2-chakra.0.0.4` | PyTorch 1.x | Supported |
| `1.0.3-chakra.0.0.4` | PyTorch 1.x | Supported |
| `1.1.0-chakra.0.0.4` | PyTorch 2.x | Supported |
| `1.1.1-chakra.0.0.4` | PyTorch 2.x | Supported |

**Sources:** [src/converter/pytorch_node.py:50]()

The protobuf schema version is defined in [schema/protobuf/et_def.proto]() and follows semantic versioning. Breaking changes to the schema require updating all consuming components.

For detailed API documentation of specific components:
- [TraceLinker API](#8.1) - Complete reference for trace linking methods
- [PyTorchConverter API](#8.2) - Complete reference for conversion methods
- [ETFeeder C++ API](#8.3) - Complete reference for C++ feeder classes
- [KinetoOperator API](#8.4) - Complete reference for device trace operators

---

# Page: TraceLinker API

# TraceLinker API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/trace_link/trace_linker.py](src/trace_link/trace_linker.py)
- [tests/trace_link/test_trace_linker.py](tests/trace_link/test_trace_linker.py)

</details>



The TraceLinker API provides the core functionality for merging Chakra host execution traces with Chakra device execution traces to produce enhanced execution traces that contain both CPU and GPU operation information. This unified representation enables downstream analysis and simulation tools to work with complete execution workflows.

For information about the command-line interface to trace linking, see [chakra_trace_link](#4.1). For details about the data structures used in trace linking, see [KinetoOperator and Device Traces](#5.1).

## Overview

The `TraceLinker` class serves as the central orchestrator for trace linking operations. It combines host-side PyTorch execution traces with device-side Kineto traces, establishing dependencies and synchronization relationships between CPU and GPU operations.

```mermaid
graph TD
    subgraph "Input Processing"
        A["ChakraHostTraceLoader"] --> B["PyTorchOperator[]"]
        C["ChakraDeviceTraceLoader"] --> D["KinetoOperator[]"]
    end
    
    subgraph "TraceLinker Core"
        E["TraceLinker.link()"]
        F["load_sync_dependencies()"]
        G["enforce_inter_thread_order()"]
        H["link_traces()"]
        I["map_host_to_device_ops()"]
    end
    
    subgraph "Output Generation"
        J["Enhanced JSON Trace"]
        K["Timing Information"]
        L["Dependency Relationships"]
    end
    
    B --> E
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    I --> K
    I --> L
```

Sources: [src/trace_link/trace_linker.py:23-38](), [src/trace_link/trace_linker.py:39-95]()

## Core Components

### TraceLinker Class

The main `TraceLinker` class coordinates the entire trace linking process through its component loaders and processors.

| Attribute | Type | Description |
|-----------|------|-------------|
| `chakra_host_trace_loader` | `ChakraHostTraceLoader` | Loads and processes host execution traces |
| `chakra_device_trace_loader` | `ChakraDeviceTraceLoader` | Loads and processes device execution traces |
| `id_assigner` | `UniqueIdAssigner` | Assigns unique IDs to linked operations |

Sources: [src/trace_link/trace_linker.py:27-31](), [src/trace_link/trace_linker.py:33-37]()

### Initialization

```python
def __init__(self) -> None:
    """Initialize the TraceLinker with a log level."""
    self.chakra_host_trace_loader = ChakraHostTraceLoader()
    self.chakra_device_trace_loader = ChakraDeviceTraceLoader()
    self.id_assigner = UniqueIdAssigner()
```

Sources: [src/trace_link/trace_linker.py:33-37]()

## Primary Methods

### link()

The main entry point for trace linking operations that orchestrates the entire process.

```python
def link(self, rank: int, chakra_host_trace: str, chakra_device_trace: str, output_file: str) -> None
```

**Parameters:**
- `rank (int)`: Rank identifier for the input traces
- `chakra_host_trace (str)`: Path to the Chakra host execution trace file
- `chakra_device_trace (str)`: Path to the Kineto trace file  
- `output_file (str)`: Path for the output enhanced trace file

**Process Flow:**
1. Load host operations using `ChakraHostTraceLoader`
2. Load device operations using `ChakraDeviceTraceLoader`
3. Enforce inter-thread ordering constraints
4. Load synchronization dependencies via HTA
5. Link traces and generate enhanced output

Sources: [src/trace_link/trace_linker.py:39-95]()

### load_sync_dependencies()

Leverages Holistic Trace Analysis (HTA) to identify synchronization dependencies between GPU and CPU operators.

```python
def load_sync_dependencies(
    self, rank: int, kineto_file: str, annotation: str = "ProfilerStep", instance_id: int = 0
) -> Dict[int, List[int]]
```

**Parameters:**
- `rank (int)`: Rank for the input Kineto trace
- `kineto_file (str)`: Path to the Kineto trace file
- `annotation (str)`: Annotation for analysis (default: "ProfilerStep")
- `instance_id (int)`: Instance ID for analysis (default: 0)

**Returns:**
- `Dict[int, List[int]]`: Mapping from end event external ID to list of start event external IDs with sync dependencies

The method uses HTA's critical path analysis to detect `CPEdgeType.SYNC_DEPENDENCY` edges between operations.

Sources: [src/trace_link/trace_linker.py:96-157]()

### enforce_inter_thread_order()

Establishes dependencies between operator groups across different threads by detecting execution gaps and linking isolated groups.

```python
def enforce_inter_thread_order(
    self, kineto_tid_cpu_ops_map: Dict[int, List[KinetoOperator]], threshold: int = 1000
) -> Dict[int, List[KinetoOperator]]
```

**Parameters:**
- `kineto_tid_cpu_ops_map`: Kineto CPU operators grouped by thread ID
- `threshold (int)`: Gap threshold in microseconds for group boundary detection (default: 1000)

**Returns:**
- Updated operator map with enforced inter-thread dependencies

Uses `ThreadPoolExecutor` for parallel processing of thread dependencies.

Sources: [src/trace_link/trace_linker.py:159-195]()

## Trace Linking Process

### map_host_to_device_ops()

Maps Chakra host operators to their corresponding device operators, establishing the connection between CPU and GPU operations.

```mermaid
graph LR
    subgraph "Host Operations"
        A["PyTorchOperator"]
        B["rf_id"]
    end
    
    subgraph "Device Operations"
        C["KinetoOperator"]
        D["external_id"]
        E["correlation"]
    end
    
    subgraph "GPU Operations"
        F["GPU KinetoOperator[]"]
        G["correlation mapping"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> F
    E --> G
    G --> F
```

**Returns:**
- `host_op_id_to_kineto_ops_map`: Mapping from host operation IDs to Kineto operators
- `host_op_id_to_inclusive_dur_map`: Inclusive duration mappings
- `host_op_id_to_exclusive_dur_map`: Exclusive duration mappings  
- `host_op_id_to_timestamp_map`: Timestamp mappings
- `host_op_id_to_inter_thread_dep_map`: Inter-thread dependency mappings

Sources: [src/trace_link/trace_linker.py:531-590]()

### link_ops()

Links individual host and device operators, associating GPU operations with their launching CPU operations.

```python
def link_ops(
    self,
    host_op: PyTorchOperator,
    kineto_op: KinetoOperator,
    cpu_external_id_to_gpu_ops_map: Dict[int, List[KinetoOperator]],
    kineto_rf_id_to_device_op_map: Dict[int, KinetoOperator],
    kineto_external_id_to_kineto_op_map: Dict[int, KinetoOperator],
) -> Tuple[List[KinetoOperator], int, int, int, Optional[int]]
```

**Returns:**
- List of linked GPU operators
- Inclusive duration
- Exclusive duration  
- Timestamp
- Inter-thread dependency ID (if present)

Sources: [src/trace_link/trace_linker.py:744-782]()

## Helper Methods

### find_closest_op()

Locates the Kineto operator closest in start time to a given timestamp, considering thread ID and external ID matching criteria.

```python
def find_closest_op(
    self,
    kineto_gpu_op: KinetoOperator,
    sorted_kineto_cpu_ops: List[KinetoOperator],
    sorted_kineto_cpu_op_ts: List[int],
    ts: int,
) -> Optional[KinetoOperator]
```

Uses binary search via `bisect.bisect_left()` for efficient temporal queries, with special handling for NCCL operations.

Sources: [src/trace_link/trace_linker.py:701-742]()

### find_parent_cpu_op()

Identifies the parent CPU operator for GPU operations by traversing correlation mappings to CUDA runtime operators.

```python
def find_parent_cpu_op(
    self,
    kineto_gpu_op: KinetoOperator,
    kineto_correlation_cuda_runtime_map: Dict[int, KinetoOperator],
    sorted_kineto_cpu_ops: List[KinetoOperator],
    sorted_kineto_cpu_op_ts: List[int],
) -> Optional[KinetoOperator]
```

Links GPU kernels to their launching CPU operations through correlation IDs and runtime operator mappings.

Sources: [src/trace_link/trace_linker.py:642-699]()

## Threading and Parallelization

The TraceLinker uses `ThreadPoolExecutor` for parallel processing of thread-specific operations:

```mermaid
graph TD
    subgraph "Main Thread"
        A["TraceLinker.enforce_inter_thread_order()"]
        B["TraceLinker.enforce_sync_dep()"]
    end
    
    subgraph "Worker Threads"
        C["process_thread_inter_thread_order()"]
        D["process_thread_sync_dep()"]
        E["Thread 1 Processing"]
        F["Thread 2 Processing"]
        G["Thread N Processing"]
    end
    
    A --> C
    B --> D
    C --> E
    C --> F
    C --> G
    D --> E
    D --> F
    D --> G
```

Each thread processes its operator dependencies independently, with results synchronized through futures.

Sources: [src/trace_link/trace_linker.py:182-194](), [src/trace_link/trace_linker.py:288-305]()

## Integration with External Tools

### Holistic Trace Analysis (HTA)

The TraceLinker integrates with HTA for critical path analysis and synchronization dependency detection:

```python
from hta.analyzers.critical_path_analysis import CPEdgeType
from hta.trace_analysis import TraceAnalysis
```

Uses `TraceAnalysis.critical_path_analysis()` to identify `SYNC_DEPENDENCY` edges between operations.

Sources: [src/trace_link/trace_linker.py:14-15](), [src/trace_link/trace_linker.py:120-136]()

### PARAM Integration

Leverages PARAM's execution trace infrastructure for host trace processing:

```python
from et_replay.execution_trace import Node as PyTorchOperator
from et_replay.execution_trace import (
    EXECUTION_TRACE_PROCESS_ANNOTATION,
    EXECUTION_TRACE_THREAD_ANNOTATION,
)
```

Sources: [src/trace_link/trace_linker.py:9-12]()

## Error Handling and Validation

The TraceLinker includes comprehensive error handling for:

- Missing correlation mappings between GPU and CPU operations
- Invalid graph structures in critical path analysis
- Missing external IDs in synchronization dependencies
- Orphaned GPU operators without parent CPU operations

Key validation points include checks for `external_id` presence and correlation mapping completeness.

Sources: [src/trace_link/trace_linker.py:125-132](), [src/trace_link/trace_linker.py:669-680](), [src/trace_link/trace_linker.py:623-634]()

---

# Page: PyTorchConverter API

# PyTorchConverter API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/converter/pytorch_converter.py](src/converter/pytorch_converter.py)
- [src/converter/pytorch_node.py](src/converter/pytorch_node.py)
- [tests/converter/test_pytorch_converter.py](tests/converter/test_pytorch_converter.py)

</details>



## Purpose and Scope

This page provides complete API reference documentation for the `PyTorchConverter` class, which transforms Chakra host + device execution traces from JSON format into the Chakra protobuf format. This converter is the second most critical component in the Chakra system (51.70% importance), responsible for converting linked execution traces into a format suitable for simulation.

For information about using the converter from the command line, see [chakra_converter](#5.2). For details about the trace linking that precedes conversion, see [TraceLinker API](#8.1). For information about the protobuf schema, see [Protobuf Schema (et_def.proto)](#6.3).

**Sources:** [src/converter/pytorch_converter.py:24-32]()

---

## Class Overview

The `PyTorchConverter` class is defined in [src/converter/pytorch_converter.py:24]() and handles the complete conversion pipeline from JSON execution traces to protobuf format. The converter performs several critical transformations:

1. **Control to Data Dependency Conversion**: Transforms caller-callee relationships into execution order dependencies
2. **Node Type Classification**: Identifies computation, communication collective, and point-to-point communication nodes
3. **Dependency Validation**: Ensures the output forms a Directed Acyclic Graph (DAG)
4. **Optional Simulation**: Validates the converted trace by simulating execution

```python
class PyTorchConverter:
    """
    Converter for transforming Chakra host + device execution traces 
    in JSON format into the Chakra protobuf format.
    """
```

**Sources:** [src/converter/pytorch_converter.py:24-32]()

---

## Conversion Workflow

The following diagram shows the complete method invocation flow during conversion:

```mermaid
graph TB
    convert["convert()"]
    load["load_json_execution_traces()"]
    parse["parse_json_trace()"]
    establish["establish_parent_child_relationships()"]
    convert_nodes["convert_json_to_protobuf_nodes()"]
    convert_node["convert_json_to_protobuf_node()"]
    get_type["get_protobuf_node_type_from_json_node()"]
    get_comm["get_collective_comm_type()"]
    is_root["is_root_node()"]
    convert_deps["convert_ctrl_dep_to_data_dep()"]
    remove_dangle["remove_dangling_nodes()"]
    update_map["update_parent_to_children_map()"]
    identify_cycles["identify_cyclic_dependencies()"]
    write_trace["write_protobuf_execution_trace()"]
    write_meta["write_global_metadata()"]
    encode_nodes["encode_and_write_nodes()"]
    simulate["simulate_execution()"]
    
    convert --> load
    convert --> parse
    parse --> establish
    convert --> convert_nodes
    convert_nodes --> convert_node
    convert_node --> get_type
    get_type --> get_comm
    convert --> is_root
    convert --> convert_deps
    convert --> remove_dangle
    convert --> update_map
    convert --> identify_cycles
    convert --> write_trace
    write_trace --> write_meta
    write_trace --> encode_nodes
    convert --> simulate
    
    style convert fill:#f9f9f9
    style convert_deps fill:#f9f9f9
    style identify_cycles fill:#f9f9f9
```

**Conversion Pipeline Stages**

| Stage | Key Methods | Purpose |
|-------|-------------|---------|
| Input Loading | `load_json_execution_traces()`, `parse_json_trace()` | Load and parse JSON traces into PyTorchNode objects |
| Relationship Building | `establish_parent_child_relationships()` | Build parent-child control dependency graph |
| Node Conversion | `convert_json_to_protobuf_nodes()`, `convert_json_to_protobuf_node()` | Convert individual nodes to protobuf format |
| Dependency Transformation | `convert_ctrl_dep_to_data_dep()` | Transform control dependencies to data dependencies |
| Graph Cleanup | `remove_dangling_nodes()`, `identify_cyclic_dependencies()` | Validate and clean the dependency graph |
| Output | `write_protobuf_execution_trace()` | Write protobuf trace to file |
| Validation | `simulate_execution()` | Optional execution simulation |

**Sources:** [src/converter/pytorch_converter.py:34-63](), [src/converter/pytorch_converter.py:405-492]()

---

## Main API Methods

### convert()

Main entry point for converting execution traces from JSON to protobuf format.

**Signature:**
```python
def convert(self, input_filename: str, output_filename: str, simulate: bool) -> None
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `input_filename` | `str` | Path to input Chakra host + device execution trace in JSON format (typically output from trace_link) |
| `output_filename` | `str` | Path for output Chakra execution trace in protobuf format (.et file) |
| `simulate` | `bool` | If True, simulates execution after conversion to validate dependencies |

**Workflow:**

```mermaid
graph LR
    A["Load JSON"] --> B["Parse Trace"]
    B --> C["Convert to Protobuf Nodes"]
    C --> D["Transform Dependencies<br/>convert_ctrl_dep_to_data_dep"]
    D --> E["Remove Dangling Nodes"]
    E --> F["Identify Cycles"]
    F --> G["Write Protobuf File"]
    G --> H{"simulate flag?"}
    H -->|true| I["Run Simulation"]
    H -->|false| J["Complete"]
    I --> J
```

**Sources:** [src/converter/pytorch_converter.py:34-63]()

---

### load_json_execution_traces()

Loads JSON execution traces from a file.

**Signature:**
```python
def load_json_execution_traces(self, input_filename: str) -> Dict
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `input_filename` | `str` | Path to input JSON file |

**Returns:** `Dict` containing the complete JSON trace data with schema, pid, time, start_ts, finish_ts, and nodes.

**Sources:** [src/converter/pytorch_converter.py:64-76]()

---

### parse_json_trace()

Parses JSON trace data and instantiates `PyTorchNode` objects.

**Signature:**
```python
def parse_json_trace(self, json_trace: Dict) -> Tuple[Dict, Dict[int, PyTorchNode]]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `json_trace` | `Dict` | Complete JSON trace dictionary |

**Returns:** 
- `Tuple[Dict, Dict[int, PyTorchNode]]` containing:
  - Metadata dictionary (schema, pid, time, start_ts, finish_ts)
  - Dictionary mapping node IDs to `PyTorchNode` objects

**Processing Steps:**
1. Extracts metadata from JSON trace
2. Creates `PyTorchNode` objects for each node in the trace
3. Calls `establish_parent_child_relationships()` to build control dependency graph

**Sources:** [src/converter/pytorch_converter.py:78-109]()

---

### establish_parent_child_relationships()

Establishes parent-child relationships among JSON nodes based on control dependencies.

**Signature:**
```python
def establish_parent_child_relationships(
    self, 
    json_node_map: Dict[int, PyTorchNode], 
    json_node_root_nids: List[int]
) -> Dict[int, PyTorchNode]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `json_node_map` | `Dict[int, PyTorchNode]` | Dictionary of PyTorchNode objects keyed by node ID |
| `json_node_root_nids` | `List[int]` | List to be populated with root node IDs |

**Returns:** Updated `Dict[int, PyTorchNode]` with established relationships.

**Node Type Tracking:**

The method counts and logs the following node types:

| Node Type | Description |
|-----------|-------------|
| `total_op` | Total number of operations |
| `cpu_op` | CPU operations |
| `gpu_op` | GPU operations (identified by `cat` field) |
| `record_param_comms_op` | Communication metadata operators |
| `nccl_op` | NCCL communication operators |
| `root_op` | Root nodes (entry points) |

**Sources:** [src/converter/pytorch_converter.py:111-160](), [src/converter/pytorch_converter.py:186-214]()

---

### is_root_node()

Identifies whether a node is a root node in the execution trace.

**Signature:**
```python
def is_root_node(self, node_name: str) -> bool
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `node_name` | `str` | Name of the node to check |

**Returns:** `bool` - True if the node is a root node, False otherwise.

**Root Node Identifiers:**

Root nodes are identified by these exact names:
- `[pytorch|profiler|execution_graph|thread]`
- `[pytorch|profiler|execution_trace|thread]`

**Sources:** [src/converter/pytorch_converter.py:162-184]()

---

## Node Conversion Methods

### convert_json_to_protobuf_nodes()

Converts all JSON nodes to protobuf nodes without establishing data dependencies.

**Signature:**
```python
def convert_json_to_protobuf_nodes(
    self, 
    json_node_map: Dict[int, PyTorchNode], 
    protobuf_node_map: Dict[int, ChakraNode]
) -> None
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `json_node_map` | `Dict[int, PyTorchNode]` | Source JSON nodes |
| `protobuf_node_map` | `Dict[int, ChakraNode]` | Destination protobuf nodes (modified in place) |

**Node Type Processing:**

```mermaid
graph TB
    iterate["Iterate JSON Nodes"]
    check_type{"Node Type?"}
    cpu["CPU_OP"]
    label["LABEL"]
    metadata["METADATA"]
    convert["convert_json_to_protobuf_node()"]
    check_gpu{"Has GPU<br/>Children?"}
    convert_gpu["Convert GPU Children"]
    check_comm{"Node Type?"}
    coll["COMM_COLL_NODE"]
    send_recv["COMM_SEND_NODE<br/>COMM_RECV_NODE"]
    add_coll_attrs["Add comm_type,<br/>comm_size,<br/>pg_name"]
    add_sr_attrs["Add comm_size,<br/>pg_name"]
    store["Store in protobuf_node_map"]
    
    iterate --> check_type
    check_type -->|CPU_OP| cpu
    check_type -->|LABEL| label
    check_type -->|METADATA| metadata
    cpu --> convert
    label --> convert
    metadata --> convert
    convert --> check_gpu
    check_gpu -->|Yes| convert_gpu
    check_gpu -->|No| store
    convert_gpu --> check_comm
    check_comm -->|COMM_COLL_NODE| coll
    check_comm -->|SEND/RECV| send_recv
    check_comm -->|Other| store
    coll --> add_coll_attrs
    send_recv --> add_sr_attrs
    add_coll_attrs --> store
    add_sr_attrs --> store
```

**Communication Attributes:**

For collective communication nodes (`COMM_COLL_NODE`):
- `comm_type`: Collective operation type (ALL_REDUCE, ALL_GATHER, etc.)
- `comm_size`: Size of communication in bytes
- `pg_name`: Process group name (optional)

For point-to-point communication nodes (`COMM_SEND_NODE`, `COMM_RECV_NODE`):
- `comm_size`: Size of communication in bytes
- `pg_name`: Process group name (optional)

**Sources:** [src/converter/pytorch_converter.py:215-268]()

---

### convert_json_to_protobuf_node()

Converts a single JSON node (PyTorchNode) to a protobuf node (ChakraNode).

**Signature:**
```python
def convert_json_to_protobuf_node(
    self,
    json_node_map: Dict[int, PyTorchNode],
    protobuf_node_map: Dict[int, ChakraNode],
    json_node: PyTorchNode,
) -> ChakraNode
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `json_node_map` | `Dict[int, PyTorchNode]` | All JSON nodes (for reference) |
| `protobuf_node_map` | `Dict[int, ChakraNode]` | All protobuf nodes (for reference) |
| `json_node` | `PyTorchNode` | The JSON node to convert |

**Returns:** `ChakraNode` - The converted protobuf node.

**Converted Attributes:**

| Protobuf Field | Source | Notes |
|----------------|--------|-------|
| `id` | `json_node.id` | Node identifier |
| `name` | `json_node.name` | Node name |
| `type` | Determined by `get_protobuf_node_type_from_json_node()` | COMP_NODE, COMM_COLL_NODE, etc. |
| `ctrl_deps` | `json_node.parent` | Control dependency (if parent exists in protobuf_node_map) |
| `duration_micros` | `json_node.exclusive_dur` | Execution duration (set to 0 for "Optimizer.step") |
| `inputs` | `json_node.inputs` | Input values, shapes, types |
| `outputs` | `json_node.outputs` | Output values, shapes, types |
| `attr` | Various | rf_id, fw_parent, seq_id, scope, tid, fw_tid, op_schema, is_cpu_op, stream |

**Sources:** [src/converter/pytorch_converter.py:270-327]()

---

### get_protobuf_node_type_from_json_node()

Determines the protobuf node type from a JSON node.

**Signature:**
```python
def get_protobuf_node_type_from_json_node(
    self, 
    json_node_map: Dict[int, PyTorchNode], 
    json_node: PyTorchNode
) -> int
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `json_node_map` | `Dict[int, PyTorchNode]` | All JSON nodes for context |
| `json_node` | `PyTorchNode` | Node to classify |

**Returns:** `int` - Protobuf node type constant.

**Node Type Classification Logic:**

```mermaid
graph TB
    start["Check Node"] --> metadata{"is_metadata_op()?"}
    metadata -->|Yes| ret_metadata["METADATA_NODE"]
    metadata -->|No| gpu{"is_gpu_op()?"}
    gpu -->|No| ret_comp["COMP_NODE"]
    gpu -->|Yes| sendrecv{"'ncclDevKernel_SendRecv'<br/>in name?"}
    sendrecv -->|No| nccl{"'ncclKernel' or<br/>'ncclDevKernel'<br/>in name?"}
    sendrecv -->|Yes| check_parent["Check parent<br/>for keyword"]
    nccl -->|Yes| ret_coll["COMM_COLL_NODE"]
    nccl -->|No| ret_comp2["COMP_NODE"]
    check_parent --> send{"'send' in<br/>keyword?"}
    check_parent --> recv{"'recv' in<br/>keyword?"}
    check_parent --> a2a{"'nccl:all_to_all'<br/>in keyword?"}
    send -->|Yes| ret_send["COMM_SEND_NODE"]
    recv -->|Yes| ret_recv["COMM_RECV_NODE"]
    a2a -->|Yes| ret_coll2["COMM_COLL_NODE"]
```

**Node Type Constants:**

| Constant | Value | Description |
|----------|-------|-------------|
| `METADATA_NODE` | 0 | Metadata operations (e.g., process group initialization) |
| `COMP_NODE` | 1 | Computation operations |
| `COMM_COLL_NODE` | 2 | Collective communication operations |
| `COMM_SEND_NODE` | 3 | Point-to-point send operations |
| `COMM_RECV_NODE` | 4 | Point-to-point receive operations |

**Sources:** [src/converter/pytorch_converter.py:329-365](), [schema/protobuf/et_def.proto]()

---

### get_collective_comm_type()

Returns the collective communication type for a communication node.

**Signature:**
```python
def get_collective_comm_type(self, name: str) -> int
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Name of the communication node |

**Returns:** `int` - Collective communication type constant.

**Raises:** `ValueError` if the communication type cannot be determined.

**Collective Communication Type Mapping:**

| Pattern in Name | Constant | Value |
|-----------------|----------|-------|
| `allreduce` | `ALL_REDUCE` | 0 |
| `alltoall` | `ALL_TO_ALL` | 1 |
| `allgather` | `ALL_GATHER` | 2 |
| `reducescatter` | `REDUCE_SCATTER` | 3 |
| `broadcast` | `BROADCAST` | 4 |
| `ncclDevKernel_SendRecv` | `ALL_TO_ALL` | 1 (special case for NCCL all-to-all implementation) |

**Note:** The method normalizes the name by removing underscores, hyphens, and converting to lowercase before matching.

**Sources:** [src/converter/pytorch_converter.py:367-403]()

---

## Dependency Transformation

### convert_ctrl_dep_to_data_dep()

Converts control dependencies (caller-callee relationships) to data dependencies (execution order dependencies).

**Signature:**
```python
def convert_ctrl_dep_to_data_dep(
    self,
    json_node_map: Dict[int, PyTorchNode],
    protobuf_node_map: Dict[int, ChakraNode],
    chakra_node: ChakraNode,
) -> None
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `json_node_map` | `Dict[int, PyTorchNode]` | JSON nodes for reference |
| `protobuf_node_map` | `Dict[int, ChakraNode]` | Protobuf nodes to modify |
| `chakra_node` | `ChakraNode` | Root node to start traversal |

**Dependency Encoding Algorithm:**

```mermaid
graph TB
    start["Start DFS Traversal<br/>from root_node"] --> init["Initialize:<br/>visited = set()<br/>stack = [root]<br/>last_visited_non_gpu = None<br/>last_visited_any = None"]
    init --> loop{"stack not empty?"}
    loop -->|No| end["Complete"]
    loop -->|Yes| pop["pop current_node"]
    pop --> visited_check{"current_node.id<br/>in visited?"}
    visited_check -->|Yes| loop
    visited_check -->|No| mark["visited.add(current_node.id)"]
    mark --> type_check{"Node Type?"}
    
    type_check -->|GPU_OP| gpu_logic["Add data_dep to<br/>last_visited_any<br/>Set last_visited_any<br/>= last_visited_non_gpu"]
    type_check -->|CPU_OP/Other| cpu_logic["Check inter_thread_dep<br/>Add data_dep to<br/>last_visited_non_gpu<br/>Update both last_visited"]
    
    gpu_logic --> sync["Check sync_dep"]
    cpu_logic --> sync
    sync --> add_sync["Add sync dependencies<br/>with timestamp validation"]
    add_sync --> children["Add children to stack<br/>in sorted order"]
    children --> loop
```

**Dependency Types Added:**

1. **Sequential Dependencies**: Each non-GPU node depends on the previous non-GPU node
2. **GPU Launch Dependencies**: Each GPU node depends on its CPU launcher
3. **Inter-thread Dependencies**: Encoded from `json_node.inter_thread_dep`
4. **Synchronization Dependencies**: Encoded from `json_node.sync_dep` with timestamp validation

**Timestamp Validation:**

The method includes a bug fix to eliminate false synchronization dependencies by comparing `start_time_micros`:
```python
if prior_node.start_time_micros < current_node.start_time_micros:
    current_node.data_deps.append(sync_dep)
```

**Sources:** [src/converter/pytorch_converter.py:405-492]()

---

## Graph Processing Methods

### remove_dangling_nodes()

Removes nodes that have neither parents nor children from the graph.

**Signature:**
```python
def remove_dangling_nodes(
    self, 
    protobuf_node_map: Dict[int, ChakraNode]
) -> Dict[int, ChakraNode]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `protobuf_node_map` | `Dict[int, ChakraNode]` | Dictionary of protobuf nodes |

**Returns:** Updated `Dict[int, ChakraNode]` with dangling nodes removed.

**Dangling Node Criteria:**
- Node ID is not in any other node's `data_deps` (no children)
- Node has empty `data_deps` list (no parents)

**Sources:** [src/converter/pytorch_converter.py:493-522]()

---

### update_parent_to_children_map()

Creates a mapping from parent node IDs to their child node IDs based on data dependencies.

**Signature:**
```python
def update_parent_to_children_map(
    self, 
    protobuf_node_map: Dict[int, ChakraNode]
) -> Dict[int, List[int]]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `protobuf_node_map` | `Dict[int, ChakraNode]` | Dictionary of protobuf nodes |

**Returns:** `Dict[int, List[int]]` mapping parent node IDs to lists of child node IDs.

**Purpose:** This map is used during simulation to efficiently identify which nodes become ready after a parent node completes.

**Sources:** [src/converter/pytorch_converter.py:524-536]()

---

### identify_cyclic_dependencies()

Validates that the dependency graph forms a Directed Acyclic Graph (DAG) by detecting cycles.

**Signature:**
```python
def identify_cyclic_dependencies(
    self, 
    protobuf_node_map: Dict[int, ChakraNode]
) -> None
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `protobuf_node_map` | `Dict[int, ChakraNode]` | Dictionary of protobuf nodes to validate |

**Raises:** `Exception` if a cyclic dependency is detected.

**Cycle Detection Algorithm:**

The method uses depth-first search (DFS) with a recursion stack:

```mermaid
graph TB
    start["For each node in map"] --> dfs["dfs(node_id, path)"]
    dfs --> in_stack{"node_id in stack?"}
    in_stack -->|Yes| cycle["Log cycle path<br/>Raise Exception"]
    in_stack -->|No| in_visited{"node_id in visited?"}
    in_visited -->|Yes| ret_false["return False"]
    in_visited -->|No| mark["Add to visited and stack<br/>Append to path"]
    mark --> recurse["For each child:<br/>dfs(child_id, path.copy())"]
    recurse --> check_cycle{"Cycle detected?"}
    check_cycle -->|Yes| ret_true["return True"]
    check_cycle -->|No| cleanup["Remove from stack<br/>Pop from path"]
    cleanup --> ret_false2["return False"]
```

**Why DAG is Required:**

Simulators need to resolve dependency-free nodes to execute next. Cycles would cause simulators to hang as no node would ever become dependency-free.

**Sources:** [src/converter/pytorch_converter.py:538-600]()

---

## Output Methods

### write_protobuf_execution_trace()

Writes the complete Chakra execution trace to a protobuf file.

**Signature:**
```python
def write_protobuf_execution_trace(
    self,
    output_filename: str,
    json_metadata: Dict,
    protobuf_node_map: Dict[int, ChakraNode],
) -> None
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `output_filename` | `str` | Path for output .et file |
| `json_metadata` | `Dict` | Metadata dictionary |
| `protobuf_node_map` | `Dict[int, ChakraNode]` | Protobuf nodes to write |

**File Format:**

```mermaid
graph LR
    A["Open .et file<br/>(binary mode)"] --> B["write_global_metadata()"]
    B --> C["encode_and_write_nodes()"]
    C --> D["Close file"]
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
```

**Sources:** [src/converter/pytorch_converter.py:602-623]()

---

### write_global_metadata()

Encodes and writes global metadata for the execution trace.

**Signature:**
```python
def write_global_metadata(
    self,
    protobuf_et: IO[bytes],
    metadata: Dict,
) -> None
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `protobuf_et` | `IO[bytes]` | Output file handle |
| `metadata` | `Dict` | Metadata dictionary |

**Metadata Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `schema` | `string` | Schema version (e.g., "1.0.2-chakra.0.0.4") |
| `pid` | `uint64` | Process ID |
| `time` | `string` | Timestamp of trace collection |
| `start_ts` | `uint64` | Start timestamp in microseconds |
| `finish_ts` | `uint64` | Finish timestamp in microseconds |

**Sources:** [src/converter/pytorch_converter.py:625-647]()

---

### encode_and_write_nodes()

Encodes and writes all nodes to the protobuf file in sorted order.

**Signature:**
```python
def encode_and_write_nodes(
    self, 
    protobuf_et: IO[bytes], 
    protobuf_node_map: Dict[int, ChakraNode]
) -> None
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `protobuf_et` | `IO[bytes]` | Output file handle |
| `protobuf_node_map` | `Dict[int, ChakraNode]` | Nodes to encode and write |

**Raises:** `ValueError` if duplicate node IDs are detected.

**Processing:**
1. Sorts nodes by ID
2. Validates uniqueness of node IDs
3. Encodes each node using `encode_message()` from protolib
4. Writes encoded messages sequentially to file

**Sources:** [src/converter/pytorch_converter.py:649-674]()

---

## Validation and Simulation

### simulate_execution()

Simulates the execution of Chakra nodes to validate the converted trace.

**Signature:**
```python
def simulate_execution(
    self,
    json_node_map: Dict[int, PyTorchNode],
    protobuf_node_map: Dict[int, ChakraNode],
    parent_to_children_map: Dict[int, List[int]],
) -> None
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `json_node_map` | `Dict[int, PyTorchNode]` | JSON nodes for reference |
| `protobuf_node_map` | `Dict[int, ChakraNode]` | Protobuf nodes to simulate |
| `parent_to_children_map` | `Dict[int, List[int]]` | Parent-to-children mapping |

**Simulation Model:**

```mermaid
graph TB
    init["Initialize:<br/>ready_cpu_nodes<br/>ready_gpu_nodes<br/>current_cpu_node<br/>current_gpu_nodes<br/>current_time = 0"]
    loop{"Any nodes<br/>remaining?"}
    issue_cpu["Issue CPU node<br/>(if ready and slot free)"]
    issue_gpu["Issue GPU nodes<br/>(one per stream)"]
    advance["current_time += 1"]
    check_complete["Check completed nodes"]
    update_ready["Update ready queues<br/>based on dependencies"]
    
    init --> loop
    loop -->|Yes| issue_cpu
    issue_cpu --> issue_gpu
    issue_gpu --> advance
    advance --> check_complete
    check_complete --> update_ready
    update_ready --> loop
    loop -->|No| end["Simulation Complete"]
```

**Execution Constraints:**

1. **CPU Execution**: Single-threaded, only one CPU node executes at a time
2. **GPU Execution**: One node per stream, multiple streams execute concurrently
3. **Dependency Resolution**: Nodes execute only when all `data_deps` are satisfied
4. **Duration**: Each node executes for `duration_micros` time units

**Logging:**

The method logs detailed information about:
- Node issuance with timestamps
- Node completion with timestamps
- Thread IDs (tid) or stream IDs for context

**Sources:** [src/converter/pytorch_converter.py:676-776]()

---

## Usage Example

```python
from chakra.src.converter.pytorch_converter import PyTorchConverter

# Create converter instance
converter = PyTorchConverter()

# Convert trace without simulation
converter.convert(
    input_filename="linked_trace.json",
    output_filename="trace.et",
    simulate=False
)

# Convert trace with validation simulation
converter.convert(
    input_filename="linked_trace.json",
    output_filename="trace.et",
    simulate=True
)
```

**Sources:** [src/converter/pytorch_converter.py:34-63](), [tests/converter/test_pytorch_converter.py:77-217]()

---

# Page: ETFeeder C++ API

# ETFeeder C++ API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [src/feeder/et_feeder.cpp](src/feeder/et_feeder.cpp)
- [src/feeder/et_feeder.h](src/feeder/et_feeder.h)
- [src/feeder/et_feeder_node.cpp](src/feeder/et_feeder_node.cpp)
- [src/feeder/et_feeder_node.h](src/feeder/et_feeder_node.h)
- [src/feeder/json_node.cpp](src/feeder/json_node.cpp)
- [src/feeder/json_node.h](src/feeder/json_node.h)
- [src/feeder/wrapper_node.cpp](src/feeder/wrapper_node.cpp)
- [src/feeder/wrapper_node.h](src/feeder/wrapper_node.h)
- [tests/data/json_trace.tar.gz](tests/data/json_trace.tar.gz)
- [tests/feeder/wrapper_tests.cpp](tests/feeder/wrapper_tests.cpp)

</details>



## Purpose and Scope

This document provides a complete API reference for the C++ Execution Trace Feeder system, which reads Chakra execution traces and provides nodes to simulators in dependency order. The ETFeeder is the primary integration point between Chakra traces and C++ simulators like ASTRA-sim.

For information about trace conversion and linking, see [Format Conversion System](#4.2) and [Trace Linking System](#4.1). For Python APIs, see [TraceLinker API](#8.1) and [PyTorchConverter API](#8.2).

**Key Components:**
- **ETFeeder**: Main controller for reading protobuf traces with windowed streaming
- **ETFeederNode**: Wrapper for protobuf nodes with dependency management
- **WrapperNode**: Unified interface supporting both protobuf (.et) and JSON formats
- **JSONNode**: JSON format support for legacy compatibility

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Simulator Integration"
        SIM["ASTRA-sim<br/>or other C++ simulator"]
    end
    
    subgraph "Wrapper Layer"
        WN["WrapperNode"]
    end
    
    subgraph "Protobuf Path"
        ETF["ETFeeder"]
        ETFN["ETFeederNode"]
        PROTO["ProtoInputStream<br/>(.et file)"]
    end
    
    subgraph "JSON Path"
        JN["JSONNode"]
        JFILE["JSON file<br/>(.json)"]
    end
    
    SIM -->|"getNextIssuableNode()"| WN
    SIM -->|"freeChildrenNodes()"| WN
    SIM -->|"removeNode()"| WN
    
    WN -->|"format_type_ == Protobuf"| ETF
    WN -->|"format_type_ == JSON"| JN
    
    ETF -->|"readNode()"| PROTO
    ETF -->|"creates"| ETFN
    ETFN -->|"wraps"| CHAKRA["ChakraProtoMsg::Node"]
    
    JN -->|"parses"| JFILE
    
    style WN fill:#e1f5ff
    style ETF fill:#ffe1e1
    style ETFN fill:#ffe1e1
```

**Sources:** [src/feeder/wrapper_node.h:1-77](), [src/feeder/et_feeder.h:1-54](), [src/feeder/et_feeder_node.h:1-84]()

---

## Core Class Relationships

```mermaid
classDiagram
    class ETFeeder {
        -ProtoInputStream trace_
        -uint32_t window_size_
        -bool et_complete_
        -unordered_map~uint64_t, shared_ptr~ETFeederNode~~ dep_graph_
        -priority_queue~shared_ptr~ETFeederNode~~ dep_free_node_queue_
        +ETFeeder(string filename)
        +getNextIssuableNode() shared_ptr~ETFeederNode~
        +removeNode(uint64_t node_id)
        +freeChildrenNodes(uint64_t node_id)
        +hasNodesToIssue() bool
        +readNextWindow()
    }
    
    class ETFeederNode {
        -shared_ptr~ChakraProtoMsg::Node~ node_
        -uint64_t id_
        -string name_
        -uint64_t runtime_
        -vector~shared_ptr~ETFeederNode~~ children_vec_
        -vector~uint64_t~ dep_unresolved_parent_ids_
        +ETFeederNode(shared_ptr~ChakraProtoMsg::Node~ node)
        +id() uint64_t
        +name() string
        +type() NodeType
        +runtime() uint64_t
        +addChild(shared_ptr~ETFeederNode~ node)
        +getChildren() vector~shared_ptr~ETFeederNode~~
    }
    
    class WrapperNode {
        -enum format format_type_
        -ETFeeder* et_feeder_
        -shared_ptr~ETFeederNode~ node_
        -JSONNode json_node_
        +WrapperNode(string filename)
        +getNextIssuableNode()
        +removeNode(uint64_t node_id)
        +getNodeID() uint64_t
        +getNodeType() int
        +hasNodesToIssue() bool
    }
    
    class JSONNode {
        -uint64_t node_id
        -string node_name
        -int node_type
        -uint64_t runtime
        -vector~uint64_t~ data_deps
        +JSONNode(json data, uint64_t id)
        +id() uint64_t
        +name() string
        +type() int
        +getRuntime() uint64_t
    }
    
    ETFeeder "1" --> "*" ETFeederNode : manages
    ETFeederNode --> "1" ChakraProtoMsg_Node : wraps
    WrapperNode --> "0..1" ETFeeder : delegates to
    WrapperNode --> "0..1" JSONNode : or uses
```

**Sources:** [src/feeder/et_feeder.h:24-54](), [src/feeder/et_feeder_node.h:12-82](), [src/feeder/wrapper_node.h:12-77](), [src/feeder/json_node.h:24-75]()

---

## ETFeeder Class

The `ETFeeder` class provides the main interface for reading protobuf execution traces with dependency management and windowed streaming.

### Constructor

```cpp
ETFeeder(std::string filename)
```

**Parameters:**
- `filename`: Path to the protobuf execution trace file (.et)

**Behavior:**
- Opens the trace file using `ProtoInputStream`
- Reads global metadata from the trace header
- Initializes window size to 4096 * 256 nodes
- Reads the first window of nodes
- Throws `std::runtime_error` if file cannot be opened

**Sources:** [src/feeder/et_feeder.cpp:8-21]()

---

### Node Management Methods

#### getNextIssuableNode()

```cpp
std::shared_ptr<ETFeederNode> getNextIssuableNode()
```

Returns the next node that has all dependencies satisfied (dependency-free). Nodes are returned in ID order via a priority queue.

**Returns:** 
- `shared_ptr<ETFeederNode>`: Pointer to the next issuable node
- `nullptr`: If no nodes are currently issuable

**Sources:** [src/feeder/et_feeder.cpp:41-50]()

---

#### removeNode()

```cpp
void removeNode(uint64_t node_id)
```

Removes a node from the dependency graph after it has been processed. Triggers window refill if needed.

**Parameters:**
- `node_id`: ID of the node to remove

**Behavior:**
- Erases node from `dep_graph_`
- If not at end of trace and queue size is below window size, calls `readNextWindow()`

**Sources:** [src/feeder/et_feeder.cpp:29-35]()

---

#### freeChildrenNodes()

```cpp
void freeChildrenNodes(uint64_t node_id)
```

Marks node as complete and updates children by removing this node from their dependency lists. Children that become dependency-free are added to the issuable queue.

**Parameters:**
- `node_id`: ID of the completed node

**Behavior:**
- Iterates through node's children
- Removes `node_id` from each child's `data_deps`
- If child has zero remaining dependencies, adds to `dep_free_node_queue_`

**Sources:** [src/feeder/et_feeder.cpp:68-85]()

---

#### hasNodesToIssue()

```cpp
bool hasNodesToIssue()
```

Checks if there are any nodes remaining to process.

**Returns:** `true` if either `dep_graph_` or `dep_free_node_queue_` is non-empty

**Sources:** [src/feeder/et_feeder.cpp:37-39]()

---

#### lookupNode()

```cpp
std::shared_ptr<ETFeederNode> lookupNode(uint64_t node_id)
```

Retrieves a node from the dependency graph by ID.

**Parameters:**
- `node_id`: ID of the node to lookup

**Returns:** Shared pointer to the node

**Throws:** `std::out_of_range` if node is not in the dependency graph

**Sources:** [src/feeder/et_feeder.cpp:58-66]()

---

#### pushBackIssuableNode()

```cpp
void pushBackIssuableNode(uint64_t node_id)
```

Manually adds a node to the issuable queue (for re-issuing nodes).

**Parameters:**
- `node_id`: ID of the node to make issuable

**Sources:** [src/feeder/et_feeder.cpp:52-56]()

---

### Internal Methods

#### readNextWindow()

```cpp
void readNextWindow()
```

Reads the next window of nodes from the trace file. Continues reading until:
- Window size reached, OR
- All dependencies resolved

**Behavior:**
1. Reads up to `window_size_` nodes via `readNode()`
2. Calls `resolveDep()` after each node
3. Continues if unresolved dependencies remain
4. Identifies dependency-free nodes and adds to queue
5. Sets `et_complete_` when end of trace reached

**Sources:** [src/feeder/et_feeder.cpp:148-176]()

---

#### readNode()

```cpp
std::shared_ptr<ETFeederNode> readNode()
```

Reads a single node from the protobuf stream.

**Returns:**
- `shared_ptr<ETFeederNode>`: Newly created node
- `nullptr`: If end of trace reached

**Behavior:**
- Reads `ChakraProtoMsg::Node` from stream
- Creates `ETFeederNode` wrapper
- Links to parent nodes if they exist in `dep_graph_`
- Tracks unresolved dependencies in `dep_unresolved_node_set_`

**Sources:** [src/feeder/et_feeder.cpp:97-121]()

---

#### resolveDep()

```cpp
void resolveDep()
```

Resolves previously unresolved dependencies as new nodes are loaded.

**Behavior:**
- Iterates through `dep_unresolved_node_set_`
- For each unresolved parent ID, checks if now loaded
- Links child to parent via `addChild()`
- Removes resolved dependencies

**Sources:** [src/feeder/et_feeder.cpp:123-146]()

---

### Data Structures

| Member | Type | Purpose |
|--------|------|---------|
| `trace_` | `ProtoInputStream` | Input stream for reading protobuf trace |
| `window_size_` | `const uint32_t` | Number of nodes to read per window (4096 * 256) |
| `et_complete_` | `bool` | Flag indicating end of trace reached |
| `dep_graph_` | `unordered_map<uint64_t, shared_ptr<ETFeederNode>>` | All currently loaded nodes indexed by ID |
| `dep_free_node_id_set_` | `unordered_set<uint64_t>` | IDs of nodes with no dependencies |
| `dep_free_node_queue_` | `priority_queue<shared_ptr<ETFeederNode>>` | Min-heap of issuable nodes ordered by ID |
| `dep_unresolved_node_set_` | `unordered_set<shared_ptr<ETFeederNode>>` | Nodes with unresolved parent dependencies |

**Sources:** [src/feeder/et_feeder.h:41-53]()

---

## ETFeederNode Class

The `ETFeederNode` class wraps a protobuf `ChakraProtoMsg::Node` and provides convenient accessors and dependency tracking.

### Constructor

```cpp
ETFeederNode(std::shared_ptr<ChakraProtoMsg::Node> node)
```

Creates a node wrapper and extracts attributes from the protobuf message.

**Parameters:**
- `node`: Shared pointer to the protobuf node

**Behavior:**
- Stores pointer to protobuf node
- Extracts common attributes (`id`, `name`, `runtime`, etc.)
- Parses specialized attributes from `node->attr()`:
  - `is_cpu_op`, `num_ops`, `tensor_size`
  - Communication attributes: `comm_type`, `comm_size`, `comm_src`, `comm_dst`, `comm_tag`, `comm_priority`
  - Process group: `pg_name`
- Stores input/output tensor information

**Sources:** [src/feeder/et_feeder_node.cpp:6-54]()

---

### Accessor Methods

#### Node Identification

| Method | Return Type | Description |
|--------|-------------|-------------|
| `id()` | `uint64_t` | Unique node identifier |
| `name()` | `std::string` | Node name (operator name) |
| `type()` | `ChakraProtoMsg::NodeType` | Node type enum value |

**Sources:** [src/feeder/et_feeder_node.cpp:101-115]()

---

#### Execution Properties

| Method | Return Type | Description |
|--------|-------------|-------------|
| `runtime()` | `uint64_t` | Execution duration in microseconds |
| `is_cpu_op()` | `bool` | Whether operation executes on CPU |
| `num_ops()` | `uint64_t` | Number of operations (for COMP nodes) |

**Sources:** [src/feeder/et_feeder_node.cpp:109-123]()

---

#### Communication Properties

| Method | Return Type | Description |
|--------|-------------|-------------|
| `tensor_size()` | `uint64_t` | Size of tensor in bytes |
| `comm_type()` | `ChakraProtoMsg::CollectiveCommType` | Type of collective operation |
| `comm_priority()` | `uint32_t` | Communication priority level |
| `comm_size()` | `uint64_t` | Communication size in bytes |
| `comm_src()` | `uint32_t` | Source rank for point-to-point |
| `comm_dst()` | `uint32_t` | Destination rank for point-to-point |
| `comm_tag()` | `uint32_t` | Message tag for point-to-point |
| `pg_name()` | `std::string` | Process group name |

**Sources:** [src/feeder/et_feeder_node.cpp:125-159]()

---

#### Tensor Input/Output Information

| Method | Return Type | Description |
|--------|-------------|-------------|
| `get_inputs_values()` | `std::string` | Input tensor values (serialized) |
| `get_inputs_shapes()` | `std::string` | Input tensor shapes |
| `get_inputs_types()` | `std::string` | Input tensor data types |
| `get_outputs_values()` | `std::string` | Output tensor values (serialized) |
| `get_outputs_shapes()` | `std::string` | Output tensor shapes |
| `get_outputs_types()` | `std::string` | Output tensor data types |

**Sources:** [src/feeder/et_feeder_node.cpp:161-201]()

---

### Dependency Management

#### addChild()

```cpp
void addChild(std::shared_ptr<ETFeederNode> node)
```

Adds a child node (dependent node). Duplicates are automatically prevented.

**Parameters:**
- `node`: Child node that depends on this node

**Behavior:**
- Checks `children_set_` to avoid duplicates
- Adds to both `children_vec_` and `children_set_`

**Sources:** [src/feeder/et_feeder_node.cpp:60-68]()

---

#### getChildren()

```cpp
std::vector<std::shared_ptr<ETFeederNode>> getChildren()
```

Returns all child nodes.

**Returns:** Vector of pointers to child nodes

**Sources:** [src/feeder/et_feeder_node.cpp:70-72]()

---

#### Unresolved Dependencies

| Method | Description |
|--------|-------------|
| `addDepUnresolvedParentID(uint64_t node_id)` | Adds a parent ID that hasn't been loaded yet |
| `getDepUnresolvedParentIDs()` | Returns vector of unresolved parent IDs |
| `setDepUnresolvedParentIDs(const vector<uint64_t>&)` | Updates the list of unresolved parents |

**Sources:** [src/feeder/et_feeder_node.cpp:74-85]()

---

### Other Attributes

#### get_other_attr() / has_other_attr()

```cpp
const ChakraProtoMsg::AttributeProto& get_other_attr(const std::string& attr_name) const
bool has_other_attr(const std::string& attr_name) const
```

Access custom attributes not in the standard set.

**Parameters:**
- `attr_name`: Name of the attribute

**Returns:** 
- `get_other_attr()`: Reference to the attribute proto
- `has_other_attr()`: `true` if attribute exists

**Throws:** `std::runtime_error` if attribute doesn't exist

**Sources:** [src/feeder/et_feeder_node.cpp:87-99]()

---

### Internal Data Members

| Member | Type | Purpose |
|--------|------|---------|
| `node_` | `shared_ptr<ChakraProtoMsg::Node>` | Underlying protobuf node |
| `children_set_` | `unordered_set<shared_ptr<ETFeederNode>>` | Fast duplicate detection for children |
| `children_vec_` | `vector<shared_ptr<ETFeederNode>>` | Ordered list of children |
| `dep_unresolved_parent_ids_` | `vector<uint64_t>` | Parent IDs not yet loaded |
| `other_attrs_` | `unordered_map<string, AttributeProto&>` | Non-standard attributes |

**Sources:** [src/feeder/et_feeder_node.h:49-82]()

---

## WrapperNode Class

The `WrapperNode` class provides a unified interface for both protobuf (.et) and JSON trace formats, allowing simulators to work with either format transparently.

### Constructor

```cpp
WrapperNode(std::string filename)
```

Creates a wrapper that automatically detects format from file extension.

**Parameters:**
- `filename`: Path to trace file (.et or .json)

**Behavior:**
- Extracts file extension
- For `.et`: Creates `ETFeeder` instance, sets `format_type_` to `Protobuf`
- For `.json`: Opens file, parses JSON, sets `format_type_` to `JSON`
- For other extensions: Prints error and exits

**Sources:** [src/feeder/wrapper_node.cpp:23-44]()

---

### Format Detection

```mermaid
graph LR
    START["WrapperNode(filename)"] --> CHECK{"File extension?"}
    CHECK -->|".et"| PROTO["format_type_ = Protobuf<br/>Create ETFeeder"]
    CHECK -->|".json"| JSON["format_type_ = JSON<br/>Parse JSON file"]
    CHECK -->|"other"| ERROR["Print error<br/>exit(-1)"]
    
    PROTO --> READY["Ready for use"]
    JSON --> READY
```

**Sources:** [src/feeder/wrapper_node.cpp:25-43]()

---

### Unified Node Access Methods

All methods dispatch to the appropriate implementation based on `format_type_`.

#### getNextIssuableNode()

```cpp
void getNextIssuableNode()
```

Retrieves the next dependency-free node. Updates internal state (`node_` for protobuf, `json_node_` for JSON).

**Protobuf behavior:** Delegates to `et_feeder_->getNextIssuableNode()`

**JSON behavior:** Pops from `dep_free_node_queue_json`, finds node index

**Sources:** [src/feeder/wrapper_node.cpp:365-386]()

---

#### Node Property Accessors

All accessor methods follow the same dispatch pattern:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getNodeID()` | `uint64_t` | Node unique identifier |
| `getNodeName()` | `std::string` | Node name |
| `getNodeType()` | `int` | Node type enumeration |
| `isCPUOp()` | `bool` | CPU operation flag |
| `getRuntime()` | `uint64_t` | Execution time in microseconds |
| `getNumOps()` | `uint64_t` | Operation count |
| `getTensorSize()` | `uint64_t` | Tensor size in bytes |
| `getCommType()` | `int64_t` | Collective communication type |
| `getCommPriority()` | `uint32_t` | Communication priority |
| `getCommSize()` | `uint64_t` | Communication size |
| `getCommSrc()` | `uint32_t` | Source rank |
| `getCommDst()` | `uint32_t` | Destination rank |
| `getCommTag()` | `uint32_t` | Communication tag |

**Implementation pattern (example from getNodeID):**
```cpp
switch (format_type_) {
  case Protobuf: return node_->id();
  case JSON: return json_node_.id();
  default: std::cerr << "Error"; exit(-1);
}
```

**Sources:** [src/feeder/wrapper_node.cpp:389-594]()

---

### Dependency Management Methods

#### removeNode()

```cpp
void removeNode(uint64_t node_id)
```

Removes a processed node from the dependency graph.

**Sources:** [src/feeder/wrapper_node.cpp:104-123]()

---

#### freeChildrenNodes()

```cpp
void freeChildrenNodes(uint64_t node_id)
```

Updates children by removing completed parent from their dependency lists.

**Sources:** [src/feeder/wrapper_node.cpp:242-270]()

---

#### lookupNode()

```cpp
void lookupNode(uint64_t node_id)
```

Finds and sets the current node to the specified ID. Throws exception if not found.

**Sources:** [src/feeder/wrapper_node.cpp:613-634]()

---

#### hasNodesToIssue()

```cpp
bool hasNodesToIssue()
```

Checks if any nodes remain for processing.

**Returns:** `true` if dependency graph or issuable queue is non-empty

**Sources:** [src/feeder/wrapper_node.cpp:597-610]()

---

### Format-Specific Node Retrieval

#### getProtobufNode()

```cpp
std::shared_ptr<Chakra::ETFeederNode> getProtobufNode()
```

Returns the current protobuf node (only valid when `format_type_ == Protobuf`).

**Sources:** [src/feeder/wrapper_node.cpp:72-74]()

---

#### getJSONNode()

```cpp
JSONNode getJSONNode()
```

Returns the current JSON node (only valid when `format_type_ == JSON`).

**Sources:** [src/feeder/wrapper_node.cpp:77-79]()

---

#### getChildren() (overloaded)

```cpp
void getChildren(std::vector<std::shared_ptr<Chakra::ETFeederNode>>& childrenNodes)
void getChildren(std::vector<JSONNode>& childrenNodes)
```

Returns child nodes in format-appropriate container.

**Sources:** [src/feeder/wrapper_node.cpp:637-645]()

---

### Internal Data Members

| Member | Type | Purpose |
|--------|------|---------|
| `format_type_` | `enum format` | Current format (Protobuf or JSON) |
| `et_feeder_` | `Chakra::ETFeeder*` | Protobuf feeder instance |
| `node_` | `shared_ptr<Chakra::ETFeederNode>` | Current protobuf node |
| `jsonfile_` | `std::ifstream` | JSON file stream |
| `data_` | `json` | Parsed JSON data |
| `json_node_` | `JSONNode` | Current JSON node |
| `node_idx_` | `int64_t` | Index in JSON array (-1 if invalid) |
| `dep_graph_json` | `unordered_map<uint64_t, JSONNode>` | JSON dependency graph |
| `dep_free_node_queue_json` | `priority_queue<JSONNode>` | JSON issuable nodes |

**Sources:** [src/feeder/wrapper_node.h:13-33]()

---

## JSONNode Class

The `JSONNode` class provides a node representation for JSON-formatted traces, with an interface similar to `ETFeederNode`.

### Constructor

```cpp
JSONNode(json data, uint64_t id)
```

Parses a node from JSON data at the specified index.

**Parameters:**
- `data`: Parsed JSON object (entire trace)
- `id`: Index in the `workload_graph` array

**Behavior:**
- Extracts standard fields: `Id`, `Name`, `NodeType`, `is_cpu_op`, `runtime`, `data_deps`
- For communication nodes, extracts: `tensor_size`, `comm_type`, `comm_priority`, `comm_size`, `comm_src`, `comm_dst`, `comm_tag`
- Uses try-catch for optional fields

**Sources:** [src/feeder/json_node.cpp:32-97]()

---

### Node Type Enumeration

```cpp
enum NodeType : int {
  INVALID_NODE = 0,
  METADATA_NODE = 1,
  MEM_LOAD_NODE = 2,
  MEM_STORE_NODE = 3,
  COMP_NODE = 4,
  COMM_SEND_NODE = 5,
  COMM_RECV_NODE = 6,
  COMM_COLL_NODE = 7
};
```

**Sources:** [src/feeder/json_node.h:13-22]()

---

### Accessor Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `id()` | `uint64_t` | Node identifier |
| `name()` | `std::string` | Node name |
| `type()` | `int` | Node type (uses enum) |
| `isCPUOp()` | `bool` | CPU operation flag |
| `getRuntime()` | `uint64_t` | Execution time |
| `getNumOps()` | `uint64_t` | Operation count |
| `getTensorSize()` | `uint64_t` | Tensor size |
| `getCommType()` | `int64_t` | Communication type |
| `getCommPriority()` | `uint32_t` | Priority level |
| `getCommSize()` | `uint64_t` | Communication size |
| `getCommSrc()` | `uint32_t` | Source rank |
| `getCommDst()` | `uint32_t` | Destination rank |
| `getCommTag()` | `uint32_t` | Message tag |

**Sources:** [src/feeder/json_node.cpp:100-162]()

---

### Dependency Management

#### addChild()

```cpp
void addChild(JSONNode node)
```

Adds a child node. Uses `children_set_json` to prevent duplicates.

**Sources:** [src/feeder/json_node.cpp:181-189]()

---

#### getChildren()

```cpp
std::vector<JSONNode> getChildren()
```

Returns vector of child nodes.

**Sources:** [src/feeder/json_node.cpp:192-194]()

---

#### Unresolved Parent Management

| Method | Description |
|--------|-------------|
| `addDepUnresolvedParentID(uint64_t)` | Adds unresolved parent ID |
| `getDepUnresolvedParentIDs()` | Returns vector of unresolved IDs |
| `setDepUnresolvedParentIDs(const vector<uint64_t>&)` | Sets the list |

**Sources:** [src/feeder/json_node.cpp:165-178]()

---

### Public Data Members

| Member | Type | Purpose |
|--------|------|---------|
| `data_deps` | `vector<uint64_t>` | List of parent node IDs |
| `dep_unresolved_parent_ids_json` | `vector<uint64_t>` | Unresolved parent IDs |
| `children_vec_json` | `vector<JSONNode>` | Ordered children |
| `children_set_json` | `set<JSONNode, CompareJSONNodesLT>` | Children set for deduplication |

**Sources:** [src/feeder/json_node.h:41-51]()

---

## Usage Patterns

### Basic Protobuf Trace Reading

```mermaid
sequenceDiagram
    participant Sim as "Simulator"
    participant ETF as "ETFeeder"
    participant Node as "ETFeederNode"
    
    Sim->>ETF: ETFeeder("trace.et")
    activate ETF
    ETF->>ETF: readGlobalMetadata()
    ETF->>ETF: readNextWindow()
    deactivate ETF
    
    loop Until hasNodesToIssue() == false
        Sim->>ETF: getNextIssuableNode()
        ETF-->>Sim: shared_ptr<ETFeederNode>
        
        Sim->>Node: id(), type(), runtime()
        Node-->>Sim: node properties
        
        Sim->>Sim: Execute/simulate node
        
        Sim->>ETF: freeChildrenNodes(node_id)
        ETF->>ETF: Update children dependencies
        
        Sim->>ETF: removeNode(node_id)
        ETF->>ETF: readNextWindow() if needed
    end
```

**Example code pattern:**
```cpp
// Create feeder
Chakra::ETFeeder feeder("trace.et");

// Process all nodes
while (feeder.hasNodesToIssue()) {
    auto node = feeder.getNextIssuableNode();
    if (node == nullptr) break;
    
    // Access node properties
    uint64_t node_id = node->id();
    std::string name = node->name();
    uint64_t runtime = node->runtime();
    
    // Simulate execution
    simulate_node(node);
    
    // Mark complete and update dependencies
    feeder.freeChildrenNodes(node_id);
    feeder.removeNode(node_id);
}
```

**Sources:** [src/feeder/et_feeder.cpp:8-176](), [tests/feeder/wrapper_tests.cpp:20-31]()

---

### Using WrapperNode for Format-Agnostic Code

```mermaid
graph TB
    START["Simulator starts"] --> CREATE["WrapperNode wrapper(filename)"]
    CREATE --> AUTO{"Automatic<br/>format detection"}
    
    AUTO -->|".et"| PROTO["Uses ETFeeder internally"]
    AUTO -->|".json"| JSON["Uses JSON parsing internally"]
    
    PROTO --> LOOP["while (wrapper.hasNodesToIssue())"]
    JSON --> LOOP
    
    LOOP --> GET["wrapper.getNextIssuableNode()"]
    GET --> ACCESS["wrapper.getNodeID()<br/>wrapper.getRuntime()<br/>etc."]
    ACCESS --> SIM["Simulate node"]
    SIM --> FREE["wrapper.freeChildrenNodes(id)"]
    FREE --> REMOVE["wrapper.removeNode(id)"]
    REMOVE --> LOOP
    
    LOOP -->|"No more nodes"| END["Complete"]
```

**Example code:**
```cpp
// Automatically handles both .et and .json formats
WrapperNode wrapper("trace.et");  // or "trace.json"

while (wrapper.hasNodesToIssue()) {
    wrapper.getNextIssuableNode();
    
    // Same API regardless of format
    uint64_t id = wrapper.getNodeID();
    int type = wrapper.getNodeType();
    uint64_t runtime = wrapper.getRuntime();
    
    simulate_node(id, type, runtime);
    
    wrapper.freeChildrenNodes(id);
    wrapper.removeNode(id);
}
```

**Sources:** [src/feeder/wrapper_node.cpp:23-645](), [tests/feeder/wrapper_tests.cpp:20-117]()

---

### Dependency Resolution Flow

```mermaid
graph TB
    READ["readNode()"] --> CHECK{"Parent in<br/>dep_graph_?"}
    
    CHECK -->|"Yes"| LINK["addChild(node)<br/>to parent"]
    CHECK -->|"No"| UNRES["Add to<br/>dep_unresolved_node_set_"]
    
    LINK --> DONE["Node added to dep_graph_"]
    UNRES --> DONE
    
    DONE --> RESOLVE["resolveDep()"]
    RESOLVE --> ITER["Iterate dep_unresolved_node_set_"]
    
    ITER --> CHECKP{"For each unresolved<br/>parent, now in<br/>dep_graph_?"}
    CHECKP -->|"Yes"| LINKP["Link child to parent<br/>Remove from unresolved list"]
    CHECKP -->|"No"| KEEP["Keep in unresolved set"]
    
    LINKP --> COMPLETE{"All parents<br/>resolved?"}
    KEEP --> COMPLETE
    
    COMPLETE -->|"Yes"| REMSET["Remove from<br/>dep_unresolved_node_set_"]
    COMPLETE -->|"No"| ITER
    
    REMSET --> NEXT["Next unresolved node"]
    NEXT --> ITER
```

**Sources:** [src/feeder/et_feeder.cpp:97-146](), [src/feeder/wrapper_node.cpp:180-219]()

---

## Integration with ASTRA-sim

The ETFeeder is designed to integrate seamlessly with the ASTRA-sim network simulator.

### Integration Architecture

```mermaid
graph TB
    subgraph "ASTRA-sim Workload Layer"
        WL["Workload Class"]
        API["call() method"]
    end
    
    subgraph "ETFeeder Layer"
        WN["WrapperNode<br/>or ETFeeder"]
        NODE["ETFeederNode"]
    end
    
    subgraph "Simulation Loop"
        SIM["Simulator Core"]
        NET["Network Simulator"]
        COMP["Compute Model"]
    end
    
    WL -->|"Uses"| WN
    API -->|"getNextIssuableNode()"| WN
    WN -->|"Returns"| NODE
    
    NODE -->|"type() == COMP_NODE"| COMP
    NODE -->|"type() == COMM_*"| NET
    
    COMP -->|"Complete"| API
    NET -->|"Complete"| API
    
    API -->|"freeChildrenNodes()<br/>removeNode()"| WN
```

**Typical integration points:**

1. **Initialization**: Create `WrapperNode` or `ETFeeder` with trace file path
2. **Node retrieval**: Call `getNextIssuableNode()` when ready for next operation
3. **Property access**: Extract node type, runtime, communication parameters
4. **Dispatch**: Route to appropriate simulator (compute, collective, point-to-point)
5. **Completion**: Call `freeChildrenNodes()` and `removeNode()` when simulation completes

**Sources:** [src/feeder/wrapper_node.h:1-77](), Architecture diagrams

---

## Thread Safety

**Important:** The ETFeeder classes are **not thread-safe**. Each instance should be accessed from a single thread only.

For multi-rank simulations:
- Create one `ETFeeder` or `WrapperNode` instance per rank
- Each rank's feeder operates independently
- No synchronization is required between feeders

**Sources:** [src/feeder/et_feeder.h:1-54]()

---

## Memory Management

### Windowed Reading

The ETFeeder uses windowed reading to handle large traces efficiently:

- **Window size**: 4096 * 256 nodes (configurable via `window_size_`)
- **Automatic refill**: When `removeNode()` is called and queue size drops below threshold
- **Memory bounds**: Only `window_size_` nodes kept in memory at once

**Memory lifecycle:**
1. Nodes loaded in windows via `readNextWindow()`
2. Stored in `dep_graph_` until processed
3. Removed via `removeNode()` to free memory
4. New window loaded automatically

**Sources:** [src/feeder/et_feeder.cpp:9-176]()

---

### Resource Cleanup

```cpp
// ETFeeder destructor
~ETFeeder() {}  // ProtoInputStream handles cleanup

// WrapperNode cleanup
wrapper.releaseMemory();  // Explicitly releases resources
```

For `WrapperNode`:
- Protobuf path: Deletes `ETFeeder` instance
- JSON path: Closes file stream

**Sources:** [src/feeder/et_feeder.cpp:23](), [src/feeder/wrapper_node.cpp:52-67]()

---

## Node Priority and Ordering

Nodes are issued in ascending ID order via a min-heap priority queue:

```cpp
struct CompareNodes : public std::binary_function<
                          std::shared_ptr<ETFeederNode>,
                          std::shared_ptr<ETFeederNode>,
                          bool> {
  bool operator()(
      const std::shared_ptr<ETFeederNode> lhs,
      const std::shared_ptr<ETFeederNode> rhs) const {
    return lhs->getChakraNode()->id() > rhs->getChakraNode()->id();
  }
};
```

This ensures deterministic execution order for simulation reproducibility.

**Sources:** [src/feeder/et_feeder.h:13-22]()

---

## Error Handling

### Common Exceptions

| Exception | When Thrown | Handling |
|-----------|-------------|----------|
| `std::runtime_error` | File cannot be opened | Check file path and permissions |
| `std::runtime_error` | Trace file closes unexpectedly | Verify trace file integrity |
| `std::out_of_range` | Node lookup fails | Ensure node is in current window |
| `std::runtime_error` | Attribute not found | Use `has_other_attr()` before `get_other_attr()` |

### Error Patterns

```cpp
// Safe node lookup
try {
    auto node = feeder.lookupNode(node_id);
} catch (const std::out_of_range& e) {
    std::cerr << "Node not loaded yet: " << node_id << std::endl;
}

// Safe attribute access
if (node->has_other_attr("custom_attr")) {
    const auto& attr = node->get_other_attr("custom_attr");
}
```

**Sources:** [src/feeder/et_feeder.cpp:17-19,59-65,89-91](), [src/feeder/et_feeder_node.cpp:91-94]()

---

## Performance Considerations

### Windowed Reading Benefits

1. **Memory efficiency**: Large traces don't require loading entire graph into memory
2. **Streaming**: Nodes processed as they're read, reducing startup latency
3. **Bounded memory**: Maximum memory usage is predictable (`window_size_` * node size)

### Optimization Tips

- **Batch operations**: Process multiple nodes before calling `removeNode()` to reduce window refills
- **Pre-loading**: First window loaded during construction to hide I/O latency
- **Priority queue**: O(log n) node retrieval for efficient dependency-free node selection

**Sources:** [src/feeder/et_feeder.cpp:8-176]()

---

## Summary

| Class | Primary Purpose | Key Methods |
|-------|----------------|-------------|
| `ETFeeder` | Read protobuf traces, manage dependencies | `getNextIssuableNode()`, `freeChildrenNodes()`, `removeNode()` |
| `ETFeederNode` | Wrap protobuf nodes, provide accessors | `id()`, `type()`, `runtime()`, `addChild()`, `getChildren()` |
| `WrapperNode` | Unified interface for protobuf/JSON | All methods from `ETFeeder` and `ETFeederNode`, format-agnostic |
| `JSONNode` | JSON format support | Same interface as `ETFeederNode` for JSON data |

**Key design patterns:**
- **Windowed streaming**: Efficient memory usage for large traces
- **Dependency resolution**: Automatic handling of forward/backward dependencies
- **Format abstraction**: Single API for multiple trace formats
- **Priority-based issuance**: Deterministic node ordering for reproducibility

**Sources:** All source files in [src/feeder/]()

---

# Page: KinetoOperator API

# KinetoOperator API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/trace_link/kineto_operator.py](src/trace_link/kineto_operator.py)
- [src/trace_link/unique_id_assigner.py](src/trace_link/unique_id_assigner.py)
- [tests/trace_link/test_kineto_operator.py](tests/trace_link/test_kineto_operator.py)

</details>



This document provides a complete API reference for the `KinetoOperator` class, which represents individual operators from Kineto device traces during the trace linking process. This class is used by the TraceLinker to process GPU execution traces and correlate them with CPU operations.

For conceptual information about KinetoOperator and device traces, see [KinetoOperator and Device Traces](#6.1). For information about the trace linking process that uses this class, see [Trace Linking System](#4.1).

**Scope**: This page covers the complete API surface of the `KinetoOperator` class including initialization, attributes, and classification methods.

---

## Class Overview

The `KinetoOperator` class encapsulates a single operator from a Kineto trace, which is generated by PyTorch's profiler. It provides methods for classifying operators by type (CPU, GPU, CUDA runtime, etc.) and maintains metadata needed for trace linking operations.

```mermaid
graph TB
    subgraph "KinetoOperator Lifecycle"
        JSON["Kineto JSON Trace<br/>Dictionary"]
        INIT["KinetoOperator.__init__()"]
        INSTANCE["KinetoOperator Instance"]
        CLASSIFY["Classification Methods<br/>is_cpu_op()<br/>is_gpu_op()<br/>is_kernel_launch_op()"]
        LINK["Used in TraceLinker<br/>linking operations"]
        
        JSON -->|Dict[str, Any]| INIT
        INIT --> INSTANCE
        INSTANCE --> CLASSIFY
        INSTANCE --> LINK
    end
    
    subgraph "Key Attributes Set"
        BASIC["Basic Attributes<br/>id, name, category<br/>timestamp, duration"]
        EXEC["Execution Context<br/>tid, stream, correlation<br/>external_id, ev_idx"]
        LINKING["Linking Metadata<br/>host_op, parent_host_op_id<br/>inter_thread_dep, sync_dep"]
        
        INSTANCE --> BASIC
        INSTANCE --> EXEC
        INSTANCE --> LINKING
    end
```

**Sources**: [src/trace_link/kineto_operator.py:6-58]()

---

## Constructor

### `__init__(kineto_op: Dict[str, Any]) -> None`

Initializes a KinetoOperator instance from a dictionary representation of a Kineto trace event.

**Parameters**:
- `kineto_op` (Dict[str, Any]): Dictionary containing operator data from the Kineto trace JSON format

**Extracted Fields**:

| Field Path | Attribute | Type | Default | Description |
|------------|-----------|------|---------|-------------|
| `"id"` | `id` | Optional[int] | None | Operator identifier |
| `"cat"` | `category` | str | `""` | Operator category (e.g., "cpu_op", "kernel") |
| `"name"` | `name` | str | `""` | Operator name |
| `"ph"` | `phase` | Optional[str] | None | Execution phase indicator |
| `"dur"` | `inclusive_dur` | int | 0 | Total duration including children (µs) |
| `"dur"` | `exclusive_dur` | int | 0 | Self duration only (µs) |
| `"ts"` | `timestamp` | int | 0 | Start timestamp (µs) |
| `"tid"` | `tid` | int | 0 | Thread identifier |
| `"args"["External id"]` | `external_id` | int | -1 | External correlation ID |
| `"args"["Ev Idx"]` | `ev_idx` | int | -1 | Event index |
| `"args"["stream"]` | `stream` | Optional[int] | None | CUDA stream ID |
| `"args"["Record function id"]` | `rf_id` | Optional[int] | None | Record function ID |
| `"args"["correlation"]` | `correlation` | int | -1 | CUDA correlation ID |
| `"args"["Process Group Name"]` | `pg_name` | Optional[str] | None | Process group for collectives |

**Linking Attributes** (initialized but not set by constructor):
- `host_op`: Optional[PyTorchOperator] = None - Reference to corresponding CPU operator
- `parent_host_op_id`: Optional[int] = None - ID of parent CPU operator
- `inter_thread_dep`: Optional[int] = None - Inter-thread dependency identifier
- `sync_dep`: List[KinetoOperator] = [] - List of dependent operators

**Example**:
```python
kineto_data = {
    "id": 42,
    "cat": "kernel",
    "name": "void at::native::vectorized_elementwise_kernel",
    "ph": "X",
    "dur": 1500,
    "ts": 1590000000,
    "tid": 1234,
    "args": {
        "External id": "123",
        "Ev Idx": "456",
        "stream": 7,
        "correlation": 99
    }
}
operator = KinetoOperator(kineto_data)
```

**Sources**: [src/trace_link/kineto_operator.py:32-58](), [tests/trace_link/test_kineto_operator.py:20-38]()

---

## Attributes Reference

### Core Identification

| Attribute | Type | Description |
|-----------|------|-------------|
| `id` | Optional[int] | Unique identifier for the operator in the trace |
| `category` | str | Operator category determining its type (see Classification section) |
| `name` | str | Human-readable name of the operator |
| `phase` | Optional[str] | Execution phase indicator (typically "X" for complete events) |

### Timing Information

| Attribute | Type | Description |
|-----------|------|-------------|
| `timestamp` | int | Start time in microseconds |
| `inclusive_dur` | int | Total duration including child operations (microseconds) |
| `exclusive_dur` | int | Self execution time only (microseconds) |

### Execution Context

| Attribute | Type | Description |
|-----------|------|-------------|
| `tid` | int | Thread ID where operator executed |
| `stream` | Optional[int] | CUDA stream identifier |
| `external_id` | int | External correlation identifier |
| `ev_idx` | int | Event index in the trace |
| `rf_id` | Optional[int] | Record function identifier |
| `correlation` | int | Correlation ID for linking CPU and GPU operations |

### Communication Metadata

| Attribute | Type | Description |
|-----------|------|-------------|
| `pg_name` | Optional[str] | Process Group name for collective communication operations |

### Linking Metadata

These attributes are populated during trace linking operations:

| Attribute | Type | Description |
|-----------|------|-------------|
| `host_op` | Optional[PyTorchOperator] | Reference to corresponding CPU operator from PARAM trace |
| `parent_host_op_id` | Optional[int] | ID of the parent CPU operator that launched this operation |
| `inter_thread_dep` | Optional[int] | Identifier for inter-thread dependency relationships |
| `sync_dep` | List[KinetoOperator] | List of operators that have synchronization dependencies on this operator |

**Sources**: [src/trace_link/kineto_operator.py:10-30](), [src/trace_link/kineto_operator.py:40-57]()

---

## Classification Methods

The `KinetoOperator` class provides several classification methods that determine the operator's role in the execution trace. These methods are used throughout the trace linking process to make decisions about how to process operators.

```mermaid
graph LR
    subgraph "Operator Categories"
        CPU["CPU Operations<br/>is_cpu_op()"]
        RUNTIME["CUDA Runtime<br/>is_cuda_runtime_op()"]
        DRIVER["CUDA Driver<br/>is_cuda_driver_op()"]
        AC2G["CPU-GPU Flow<br/>is_ac2g_op()"]
        LAUNCH["Kernel Launch<br/>is_kernel_launch_op()"]
        GPU["GPU Execution<br/>is_gpu_op()"]
        COMMS["Inter-GPU Comms<br/>is_inter_gpu_comms_op()"]
    end
    
    OP["KinetoOperator<br/>Instance"]
    
    OP --> CPU
    OP --> RUNTIME
    OP --> DRIVER
    OP --> AC2G
    OP --> LAUNCH
    OP --> GPU
    OP --> COMMS
    
    RUNTIME -.->|contributes to| LAUNCH
    DRIVER -.->|contributes to| LAUNCH
```

**Sources**: [src/trace_link/kineto_operator.py:76-181]()

### `is_cpu_op() -> bool`

Determines if the operator represents a CPU-side operation that should be included in simulation.

**Returns**: `True` if the operator is a simulatable CPU operation, `False` otherwise.

**Logic**:
- Returns `True` for operators with category `"cpu_op"` or `"user_annotation"`
- Excludes operators with `"ProfilerStep"` in their name (these are profiler metadata)

**Rationale**: The `user_annotation` category often includes CPU operator launch times, which are important for accurate simulation. Excluding these would lead to timing inaccuracies.

**Example Categories**:
```python
operator.category = "cpu_op"           # True
operator.category = "user_annotation"  # True (unless name contains "ProfilerStep")
operator.category = "cuda_runtime"     # False
```

**Sources**: [src/trace_link/kineto_operator.py:76-93](), [tests/trace_link/test_kineto_operator.py:52-74]()

---

### `is_cuda_runtime_op() -> bool`

Checks if the operator is a CUDA runtime API call.

**Returns**: `True` if `category == "cuda_runtime"`, `False` otherwise.

**Usage**: Used to identify CUDA runtime operations that may launch GPU kernels.

**Sources**: [src/trace_link/kineto_operator.py:95-102](), [tests/trace_link/test_kineto_operator.py:77-98]()

---

### `is_cuda_driver_op() -> bool`

Checks if the operator is a CUDA driver API call.

**Returns**: `True` if `category == "cuda_driver"`, `False` otherwise.

**Usage**: Used to identify CUDA driver-level operations.

**Sources**: [src/trace_link/kineto_operator.py:104-111](), [tests/trace_link/test_kineto_operator.py:101-122]()

---

### `is_ac2g_op() -> bool`

Checks if the operator represents a CPU-to-GPU flow connection.

**Returns**: `True` if `category == "ac2g"`, `False` otherwise.

**Background**: The "ac2g" (arrows from CPU to GPU) category represents flow connections showing which CPU event launched which GPU kernel. These are drawn by PyTorch's profiler to visualize asynchronous kernel launches.

**Reference**: [PyTorch Compiler Profiling Documentation](https://pytorch.org/docs/stable/torch.compiler_profiling_torch_compile.html)

**Sources**: [src/trace_link/kineto_operator.py:113-129](), [tests/trace_link/test_kineto_operator.py:125-146]()

---

### `is_kernel_launch_op() -> bool`

Determines if the operator is a kernel-launching CUDA runtime or driver operation.

**Returns**: `True` if the operator launches GPU kernels or performs memory operations, `False` otherwise.

**Requirements**:
1. Category must be `"cuda_runtime"` OR `"cuda_driver"`
2. Name must be in one of the recognized launch operation sets

**Recognized CUDA Operations**:
- `cuLaunchKernel`, `cuLaunchKernelEx`
- `cudaLaunchKernel`, `cudaLaunchKernelExC`
- `cudaMemcpy`, `cudaMemcpyAsync`
- `cudaMemcpyFromSymbol`, `cudaMemcpyToSymbol`
- `cudaLaunchCooperativeKernel`

**Recognized HIP Operations** (AMD GPU support):
- `hipLaunchKernel`, `hipExtLaunchKernel`
- `hipExtModuleLaunchKernel`, `hipModuleLaunchKernel`
- `hipMemcpyWithStream`, `hipMemcpyAsync`

**Example**:
```python
# CUDA kernel launch
op.category = "cuda_runtime"
op.name = "cudaLaunchKernel"
op.is_kernel_launch_op()  # True

# Not a launch operation
op.category = "cuda_runtime"
op.name = "cudaDeviceSynchronize"
op.is_kernel_launch_op()  # False
```

**Sources**: [src/trace_link/kineto_operator.py:131-159](), [tests/trace_link/test_kineto_operator.py:149-183]()

---

### `is_gpu_op() -> bool`

Checks if the operator represents GPU-side execution (kernel or memory copy).

**Returns**: `True` if the operator executes on GPU hardware, `False` otherwise.

**GPU Categories**:
- `"kernel"` - GPU compute kernels
- `"gpu_memcpy"` - GPU memory copy operations

**Usage**: Used to identify operators that represent actual GPU execution as opposed to CPU-side API calls.

**Sources**: [src/trace_link/kineto_operator.py:161-169](), [tests/trace_link/test_kineto_operator.py:186-207]()

---

### `is_inter_gpu_comms_op() -> bool`

Checks if the operator is an inter-GPU communication operation.

**Returns**: `True` if the operator performs inter-GPU communication, `False` otherwise.

**Detection Logic**: Checks if `"ncclDevKernel"` appears in the operator name.

**Covered Operations**:
- Point-to-point send/receive primitives
- Collective communication operations (AllReduce, Broadcast, etc.)

**Example Names**:
- `ncclDevKernel_AllReduce_RING_LL`
- `ncclDevKernel_SendRecv`
- `ncclDevKernel_Broadcast_TREE_LL`

**Sources**: [src/trace_link/kineto_operator.py:171-181]()

---

## String Representation

### `__repr__() -> str`

Returns a detailed string representation of the KinetoOperator for debugging and logging.

**Format**:
```
KinetoOperator(id={id}, category={category}, name={name}, phase={phase}, 
               inclusive_dur={inclusive_dur}, exclusive_dur={exclusive_dur}, 
               timestamp={timestamp}, external_id={external_id}, ev_idx={ev_idx}, 
               tid={tid}, parent_host_op_id={parent_host_op_id}, 
               inter_thread_dep={inter_thread_dep}, sync_dep=[...], 
               stream={stream}, rf_id={rf_id}, correlation={correlation})
```

**Note**: The `sync_dep` list is converted to a list of IDs for readability.

**Example Output**:
```python
KinetoOperator(id=None, category=Kernel, name=cudaLaunchKernel, phase=X, 
               inclusive_dur=100, exclusive_dur=100, timestamp=1590000000, 
               external_id=123, ev_idx=456, tid=1234, parent_host_op_id=None, 
               inter_thread_dep=None, sync_dep=[], stream=7, rf_id=12, 
               correlation=99)
```

**Sources**: [src/trace_link/kineto_operator.py:59-74](), [tests/trace_link/test_kineto_operator.py:40-49]()

---

## Usage Patterns

### Basic Initialization and Classification

```mermaid
sequenceDiagram
    participant Loader as ChakraDeviceTraceLoader
    participant KO as KinetoOperator
    participant TL as TraceLinker
    
    Loader->>Loader: Read Kineto JSON
    Loader->>KO: __init__(kineto_dict)
    KO->>KO: Parse attributes
    KO-->>Loader: operator instance
    
    Loader->>TL: Pass operator
    TL->>KO: is_cpu_op()?
    KO-->>TL: False
    TL->>KO: is_gpu_op()?
    KO-->>TL: True
    TL->>TL: Process as GPU op
    
    TL->>KO: is_kernel_launch_op()?
    Note over TL,KO: Find matching launch op
    TL->>KO: Set parent_host_op_id
    TL->>KO: Append to sync_dep
```

**Sources**: [src/trace_link/kineto_operator.py:1-181]()

### Integration with TraceLinker

The `KinetoOperator` class is primarily used within the `TraceLinker` workflow:

1. **Loading**: `ChakraDeviceTraceLoader` creates `KinetoOperator` instances from Kineto JSON
2. **Classification**: TraceLinker uses classification methods to determine operator handling
3. **Linking**: TraceLinker populates linking metadata (`host_op`, `parent_host_op_id`, `sync_dep`)
4. **Dependency Resolution**: TraceLinker uses `sync_dep` to establish execution order constraints

**Key Relationships**:

| TraceLinker Operation | KinetoOperator Usage |
|-----------------------|---------------------|
| `load_chakra_device_trace()` | Creates KinetoOperator instances |
| `link_traces()` | Uses `is_gpu_op()` to identify GPU operators |
| `find_parent_cpu_op()` | Uses `correlation` and `is_kernel_launch_op()` |
| `enforce_sync_dep()` | Populates `sync_dep` lists |
| `construct_et_plus_data()` | Reads timing and dependency information |

**Sources**: [src/trace_link/kineto_operator.py:1-181]()

---

## Type Dependencies

The `KinetoOperator` class has minimal external dependencies:

```mermaid
graph TB
    KO["KinetoOperator"]
    DICT["Dict[str, Any]<br/>Standard Library"]
    LIST["List<br/>Standard Library"]
    OPT["Optional<br/>Standard Library"]
    PYTORCH["PyTorchOperator<br/>et_replay.execution_trace"]
    
    KO -->|uses| DICT
    KO -->|uses| LIST
    KO -->|uses| OPT
    KO -->|references| PYTORCH
    
    PYTORCH -.->|from PARAM library| EXTERNAL["External Dependency"]
```

**Import Statement**:
```python
from et_replay.execution_trace import Node as PyTorchOperator
```

**Note**: `PyTorchOperator` (aliased from `Node`) comes from the PARAM library's `et_replay` module. This is used for the `host_op` attribute to link GPU operators back to their CPU counterparts.

**Sources**: [src/trace_link/kineto_operator.py:1-3]()

---

## Testing Coverage

The `KinetoOperator` class has comprehensive test coverage across all classification methods:

| Method | Test File | Test Cases |
|--------|-----------|------------|
| `__init__()` | test_kineto_operator.py | Attribute initialization |
| `__repr__()` | test_kineto_operator.py | String formatting |
| `is_cpu_op()` | test_kineto_operator.py | 5 category variations |
| `is_cuda_runtime_op()` | test_kineto_operator.py | 4 category variations |
| `is_cuda_driver_op()` | test_kineto_operator.py | 4 category variations |
| `is_ac2g_op()` | test_kineto_operator.py | 4 category variations |
| `is_kernel_launch_op()` | test_kineto_operator.py | 17 name/category combinations |
| `is_gpu_op()` | test_kineto_operator.py | 4 category variations |

**Test Strategy**: Uses `pytest.mark.parametrize` to test multiple scenarios for each classification method, ensuring correct behavior across various operator categories and names.

**Sources**: [tests/trace_link/test_kineto_operator.py:1-208]()

---

## Common Pitfalls and Best Practices

### Pitfall: Ignoring user_annotation Category

**Problem**: Excluding `user_annotation` operators from CPU simulation can lead to inaccurate timing because these often capture CPU launch overhead.

**Solution**: The `is_cpu_op()` method correctly includes `user_annotation` operators while filtering out profiler metadata like `ProfilerStep`.

### Pitfall: Assuming All cuda_runtime Ops Launch Kernels

**Problem**: Not all CUDA runtime operations launch kernels (e.g., `cudaDeviceSynchronize`).

**Solution**: Use `is_kernel_launch_op()` which checks both category and specific operation names.

### Best Practice: Check Correlation for Linking

When linking GPU operators to CPU operators, use the `correlation` attribute which is populated by the CUDA profiler to match runtime API calls with kernel launches.

```python
# Correct linking approach
if gpu_op.is_gpu_op() and launch_op.is_kernel_launch_op():
    if gpu_op.correlation == launch_op.correlation:
        gpu_op.parent_host_op_id = launch_op.parent_host_op_id
```

### Best Practice: Handle Missing Attributes Gracefully

Many attributes are Optional and may be None. Always check before dereferencing:

```python
# Correct
if operator.stream is not None:
    process_stream(operator.stream)

# Incorrect (may raise AttributeError)
stream_id = operator.stream + 1  # Fails if stream is None
```

**Sources**: [src/trace_link/kineto_operator.py:76-181]()