<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/msccl-tools · page 3 Core Systems · fetched 2026-11-22 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/send.py](examples/send.py)
- [msccl/__main__.py](msccl/__main__.py)
- [msccl/autosynth/__init__.py](msccl/autosynth/__init__.py)
- [msccl/cli/__init__.py](msccl/cli/__init__.py)
- [msccl/cli/compose.py](msccl/cli/compose.py)
- [msccl/composers.py](msccl/composers.py)
- [msccl/topologies/nvidia.py](msccl/topologies/nvidia.py)

</details>



This document provides an overview of the main architectural components that make up MSCCL-tools. These systems work together to enable the creation, registration, selection, and execution of collective communication algorithms for GPU clusters.

For detailed information about algorithm development workflows, see [Algorithm Development](#4). For specific usage examples and patterns, see [Examples and Use Cases](#5).

## Architecture Overview

MSCCL-tools is built around four core systems that handle different aspects of the collective communication algorithm lifecycle:

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["msccl CLI Tool<br/>__main__.py"]
        INIT["msccl.init()<br/>Runtime Interface"]
        NOTEBOOKS["Jupyter Notebooks<br/>Development Environment"]
    end
    
    subgraph "Algorithm Creation"
        MSCCLANG["MSCCLang DSL<br/>MSCCLProgram Context"]
        MANUAL["Manual Functions<br/>@register_msccl_program"]
        SYNTHESIS["Automated Synthesis<br/>@register_synthesis_plan"]
    end
    
    subgraph "Central Registry"
        REGISTRY["synthesis_plans<br/>defaultdict(list)"]
        AUTOSYNTH["AutoSynth Engine<br/>_select_plans()"]
    end
    
    subgraph "Output Generation"
        XML["XML Generation<br/>MSCCL-IR Format"]
        ENV["Environment Setup<br/>MSCCL_CONFIG"]
        NCCL["NCCL Runtime<br/>GPU Execution"]
    end
    
    CLI --> AUTOSYNTH
    INIT --> AUTOSYNTH
    NOTEBOOKS --> MSCCLANG
    
    MSCCLANG --> REGISTRY
    MANUAL --> REGISTRY
    SYNTHESIS --> REGISTRY
    
    AUTOSYNTH --> REGISTRY
    REGISTRY --> XML
    XML --> ENV
    ENV --> NCCL
```

**Sources:** [msccl/autosynth/__init__.py:1-285](), [msccl/__main__.py:1-39](), [README.md:20-36]()

## Runtime Interface System

The `msccl.init()` function serves as the primary runtime interface, providing automatic algorithm selection and environment configuration. This system detects hardware topology, selects appropriate algorithms from the registry, and configures the NCCL runtime environment.

```mermaid
graph LR
    subgraph "msccl.init() Flow"
        DETECT["nvlink_only()<br/>Topology Detection"]
        SELECT["_select_plans()<br/>Algorithm Selection"]
        EXECUTE["plan.function()<br/>XML Generation"]
        CONFIG["MSCCL_CONFIG<br/>Environment Setup"]
    end
    
    subgraph "Core Functions"
        INIT["init(machine_type, num_machines, *collectives)"]
        AUTO["machine_type == 'auto'"]
        PLANS["synthesis_plans[(name, machine_type)]"]
    end
    
    INIT --> DETECT
    DETECT --> AUTO
    AUTO --> SELECT
    SELECT --> PLANS
    PLANS --> EXECUTE
    EXECUTE --> CONFIG
```

Key components include the `Collective` enum for operation types, automatic SKU detection through `nvlink_only()`, and the `_select_plans()` algorithm for choosing optimal implementations based on data size ranges and machine configurations.

**Sources:** [msccl/autosynth/__init__.py:36-117](), [msccl/autosynth/__init__.py:126-176]()

## MSCCLang Programming System

MSCCLang provides a Python-integrated DSL for defining collective communication algorithms using an intuitive chunk-oriented programming model. The system centers around the `MSCCLProgram` context manager which provides topology-aware algorithm development.

```mermaid
graph TB
    subgraph "MSCCLang Components"
        PROGRAM["MSCCLProgram<br/>Context Manager"]
        CHUNK["chunk()<br/>Memory References"]
        COPY["copy()<br/>Data Movement"]
        REDUCE["reduce()<br/>Data Aggregation"]
    end
    
    subgraph "Program Compilation"
        DAG["InstructionDAG<br/>Dependency Graph"]
        LOWER["Program Lowering<br/>Optimization Pass"]
        XMLOUT["XML Output<br/>NCCL Compatible"]
    end
    
    subgraph "Algorithm Types"
        ALLREDUCE["AllReduce Patterns"]
        ALLGATHER["AllGather Patterns"]
        ALLTOALL["AllToAll Patterns"]
    end
    
    PROGRAM --> CHUNK
    CHUNK --> COPY
    CHUNK --> REDUCE
    COPY --> DAG
    REDUCE --> DAG
    DAG --> LOWER
    LOWER --> XMLOUT
    
    ALLREDUCE --> PROGRAM
    ALLGATHER --> PROGRAM
    ALLTOALL --> PROGRAM
```

**Sources:** [README.md:62-70](), [examples/mscclang/]()

## Synthesis Plans Registry

The registry system serves as the central database for all available algorithms and synthesis plans. It uses a decorator-based registration system with metadata-driven algorithm selection.

| Component | Description | Location |
|-----------|-------------|----------|
| `synthesis_plans` | Central registry dictionary | [msccl/autosynth/registry.py]() |
| `@register_synthesis_plan` | Plan registration decorator | Algorithm definition files |
| `@register_msccl_program` | Program registration decorator | Algorithm definition files |
| Plan metadata | Size ranges, protocols, priorities | Plan definitions |

```mermaid
graph TD
    subgraph "Registration Methods"
        DECORATOR1["@register_synthesis_plan<br/>Automated Plans"]
        DECORATOR2["@register_msccl_program<br/>Manual Plans"]
        EXTERNAL["External Libraries<br/>msccl_presynth"]
    end
    
    subgraph "Registry Structure"
        DICT["synthesis_plans<br/>defaultdict(list)"]
        KEY["(collective, machine_type)<br/>Lookup Key"]
        METADATA["Plan Metadata<br/>sizes, protocol, priority"]
    end
    
    subgraph "Hardware Plans"
        NDV2["register_ndv2_plans()"]
        NDV4["register_ndv4_plans()"]
    end
    
    DECORATOR1 --> DICT
    DECORATOR2 --> DICT
    EXTERNAL --> DICT
    DICT --> KEY
    KEY --> METADATA
    
    NDV2 --> DICT
    NDV4 --> DICT
```

The registry supports lazy evaluation through wrapped functions, metadata-based filtering, and hardware-specific plan registration.

**Sources:** [msccl/autosynth/__init__.py:18-21](), [msccl/autosynth/__init__.py:265-285]()

## Command Line Interface System

The CLI system provides development tools for algorithm creation, analysis, and management through a modular command dispatcher architecture.

```mermaid
graph LR
    subgraph "CLI Architecture"
        MAIN["__main__.py<br/>Entry Point"]
        PARSER["argparse<br/>Command Parser"]
        DISPATCH["Command Dispatch<br/>Handler Functions"]
    end
    
    subgraph "Command Categories"
        SOLVE["solve<br/>Algorithm Generation"]
        COMPOSE["compose<br/>Algorithm Combination"]
        ANALYZE["analyze<br/>Performance Analysis"]
        NCCLIZE["ncclize<br/>NCCL Conversion"]
        PLANS["plans<br/>Registry Management"]
    end
    
    subgraph "Handler Functions"
        HANDLERS["handlers[]<br/>Command Handlers"]
        SOLVERS["make_solvers()"]
        COMPOSERS["make_composers()"]
        ANALYSES["make_analyses()"]
    end
    
    MAIN --> PARSER
    PARSER --> DISPATCH
    DISPATCH --> HANDLERS
    
    HANDLERS --> SOLVERS
    HANDLERS --> COMPOSERS
    HANDLERS --> ANALYSES
    
    SOLVE --> SOLVERS
    COMPOSE --> COMPOSERS
    ANALYZE --> ANALYSES
    NCCLIZE --> HANDLERS
    PLANS --> HANDLERS
```

The CLI supports bash completion through `argcomplete`, modular command organization, and extensible handler registration.

**Sources:** [msccl/__main__.py:16-36](), [msccl/cli/__init__.py:1-10](), [msccl/cli/compose.py:7-31]()

## System Integration Flow

The four core systems integrate through well-defined interfaces and data flows:

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant Init as "msccl.init()"
    participant Registry as "synthesis_plans"
    participant AutoSynth as "AutoSynth Engine"
    participant XML as "XML Generator"
    participant NCCL as "NCCL Runtime"
    
    User->>Init: "msccl.init('ndv4', 8, ('alltoall', '1MB'))"
    Init->>Registry: "synthesis_plans[('alltoall', 'ndv4')]"
    Registry->>AutoSynth: "plan candidates"
    AutoSynth->>AutoSynth: "_select_plans(machines, sizes)"
    AutoSynth->>XML: "plan.function(num_machines)"
    XML->>Init: "algorithm XML path"
    Init->>NCCL: "MSCCL_CONFIG environment"
    NCCL->>User: "ready for collective operations"
```

This integration enables seamless algorithm selection, automatic environment configuration, and runtime optimization based on hardware topology and data characteristics.

**Sources:** [msccl/autosynth/__init__.py:36-117](), [msccl/autosynth/__init__.py:74-116]()

---

