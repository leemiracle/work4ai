# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/send.py](examples/send.py)
- [msccl/autosynth/__init__.py](msccl/autosynth/__init__.py)
- [msccl/topologies/nvidia.py](msccl/topologies/nvidia.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

MSCCL-tools is a comprehensive developer tool stack for creating, managing, and deploying collective communication algorithms for GPU clusters. It serves as the programming interface and algorithm registry for the Microsoft Collective Communication Library (MSCCL), which is API-compatible with NVIDIA's NCCL but provides programmable collective operations optimized for specific hardware topologies and data sizes.

This documentation covers the core systems within MSCCL-tools that enable developers to either write custom collective algorithms using the MSCCLang domain-specific language or leverage automated synthesis to generate optimal algorithms. For information about the underlying MSCCL runtime that executes these algorithms, refer to the [MSCCL runtime repository](https://github.com/microsoft/msccl).

## High-Level Architecture

MSCCL-tools consists of several interconnected systems that work together to provide a complete collective communication development stack:

### System Architecture Overview

```mermaid
graph TB
    subgraph "User Interfaces"
        init["msccl.init()"]
        cli["msccl CLI"]
        mscclang["MSCCLang DSL"]
    end
    
    subgraph "Core Engine"
        autosynth["AutoSynth Engine"]
        registry["synthesis_plans Registry"]
        topo["Topology Detection"]
    end
    
    subgraph "Algorithm Sources"
        manual["Manual Algorithms"]
        synthesis["Automated Synthesis"]
        presynth["External Plans"]
    end
    
    subgraph "Hardware Targets"
        ndv2["NDv2 Plans"]
        ndv4["NDv4 Plans"]
        custom["Custom Hardware"]
    end
    
    subgraph "Runtime Integration"
        xml["XML Generation"]
        nccl["NCCL Runtime"]
        pytorch["PyTorch Integration"]
    end
    
    init --> autosynth
    cli --> autosynth
    mscclang --> registry
    
    autosynth --> registry
    autosynth --> topo
    
    manual --> registry
    synthesis --> registry
    presynth --> registry
    
    registry --> ndv2
    registry --> ndv4
    registry --> custom
    
    autosynth --> xml
    xml --> nccl
    init --> pytorch
```

Sources: [README.md:1-141](), [msccl/autosynth/__init__.py:1-285]()

## Core Components

### Runtime Interface (`msccl.init`)

The primary entry point for applications is the `msccl.init()` function, which automatically selects and configures collective communication algorithms based on hardware topology and performance requirements. This function must be called before initializing NCCL communicators in applications like PyTorch.

```mermaid
sequenceDiagram
    participant app as "User Application"
    participant init as "msccl.init()"
    participant autosynth as "AutoSynth Engine"
    participant registry as "synthesis_plans"
    participant xml as "XML Generator"
    participant env as "Environment Variables"
    
    app->>init: "msccl.init('ndv4', 8, ('alltoall', '1MB'))"
    init->>autosynth: "select algorithms"
    autosynth->>registry: "query plans by (collective, machine_type)"
    registry->>autosynth: "return matching candidates"
    autosynth->>xml: "execute plan functions"
    xml->>env: "set MSCCL_CONFIG, NCCL_ALGO"
    env->>app: "ready for collective operations"
```

Sources: [msccl/autosynth/__init__.py:36-117](), [README.md:20-36]()

### Algorithm Creation Methods

MSCCL-tools provides two primary approaches for creating collective communication algorithms:

**MSCCLang DSL**: A high-level programming language that allows developers to express collective algorithms in an intuitive chunk-oriented form. Algorithms are defined using context managers and operations like `copy()` and `reduce()`.

**Automated Synthesis**: Uses constraint solving (Z3 SMT solver) to automatically generate optimal algorithms for specific hardware topologies and collective operations.

### Synthesis Plans Registry

The `synthesis_plans` registry serves as the central database for all available algorithms. Plans are registered using decorators and include metadata about supported machine types, data size ranges, and protocols.

```mermaid
graph LR
    subgraph "Registration Methods"
        decorator1["@register_synthesis_plan"]
        decorator2["@register_msccl_program"] 
        import_external["External Imports"]
    end
    
    subgraph "Registry Structure"
        registry["synthesis_plans<br/>defaultdict(list)"]
        metadata["Plan Metadata<br/>(desc, machines, sizes, protocol, priority)"]
    end
    
    subgraph "Algorithm Execution"
        wrapper["Wrapped Function"]
        xmlgen["XML Generation"]
        nccl_config["NCCL Configuration"]
    end
    
    decorator1 --> registry
    decorator2 --> registry  
    import_external --> registry
    
    registry --> metadata
    registry --> wrapper
    wrapper --> xmlgen
    xmlgen --> nccl_config
```

Sources: [msccl/autosynth/__init__.py:265-285](), [msccl/autosynth/ndv2_plans.py](), [msccl/autosynth/ndv4_plans.py]()

## Hardware Support and Topology Detection

MSCCL-tools includes sophisticated hardware topology detection capabilities that automatically identify GPU interconnect patterns and select appropriate algorithms:

### Topology Detection System

```mermaid
graph TB
    subgraph "Detection Methods"
        auto["machine_type='auto'"]
        nvidia_smi["nvidia-smi topo -m"]
        manual["Explicit SKU"]
    end
    
    subgraph "Topology Analysis"
        nvlink_only["nvlink_only()"]
        isomorphisms["find_isomorphisms()"]
        dgx1_ref["dgx1() reference"]
        dgx_a100_ref["dgx_a100() reference"]
    end
    
    subgraph "Machine Types"
        ndv2["NDv2 (DGX-1 topology)"]
        ndv4["NDv4 (DGX-A100 topology)"]
        custom_hw["Custom Hardware"]
    end
    
    auto --> nvidia_smi
    nvidia_smi --> nvlink_only
    nvlink_only --> isomorphisms
    isomorphisms --> dgx1_ref
    isomorphisms --> dgx_a100_ref
    
    dgx1_ref --> ndv2
    dgx_a100_ref --> ndv4
    manual --> custom_hw
```

Sources: [msccl/autosynth/__init__.py:37-49](), [msccl/topologies/nvidia.py:9-82]()

## Integration with NCCL Runtime

MSCCL-tools generates algorithms in XML format that are consumed by the MSCCL runtime, which is API-compatible with NCCL. The integration is achieved through environment variables and temporary configuration files:

### Runtime Integration Flow

```mermaid
graph LR
    subgraph "Algorithm Selection"
        plans["Selected Plans"]
        xml_gen["XML Generation<br/>ET.Element('msccl_algos')"]
        temp_file["Temporary XML File"]
    end
    
    subgraph "Environment Configuration"
        msccl_config["MSCCL_CONFIG<br/>path to XML"]
        nccl_algo["NCCL_ALGO<br/>'MSCCL,RING,TREE'"]
        other_env["Hardware-specific<br/>Environment Variables"]
    end
    
    subgraph "Runtime Execution"
        nccl_runtime["NCCL/MSCCL Runtime"]
        gpu_execution["GPU Kernel Execution"]
    end
    
    plans --> xml_gen
    xml_gen --> temp_file
    temp_file --> msccl_config
    msccl_config --> nccl_runtime
    nccl_algo --> nccl_runtime
    other_env --> nccl_runtime
    nccl_runtime --> gpu_execution
```

Sources: [msccl/autosynth/__init__.py:74-117](), [README.md:91-109]()

## Package Structure and Dependencies

MSCCL-tools is distributed as a Python package with several key dependencies that enable its functionality:

| Component | Dependencies | Purpose |
|-----------|-------------|---------|
| Automated Synthesis | `z3-solver` | Constraint solving for algorithm generation |
| Graph Analysis | `igraph` | Topology analysis and graph operations |
| XML Processing | `lxml` | Algorithm serialization and configuration |
| CLI Interface | `argcomplete` | Command-line argument completion |
| Size Parsing | `humanfriendly` | Human-readable size format support |

The package provides both a Python API through `msccl.init()` and a command-line interface through the `msccl` command, making it accessible for both programmatic integration and interactive development.

Sources: [setup.py:1-29](), [README.md:76-89]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/requirements_sccl_init.txt](examples/requirements_sccl_init.txt)
- [examples/sccl_init.py](examples/sccl_init.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides installation instructions, dependency setup, and basic usage examples for MSCCL-tools. It covers the essential steps to begin using the `msccl.init()` interface for automatic algorithm synthesis and basic collective communication operations.

For detailed algorithm development using MSCCLang, see [MSCCLang Programming Language](#3.2). For registering custom synthesis plans, see [Registering Custom Synthesis Plans](#4.2). For command-line tool usage, see [Command Line Interface](#3.4).

## Installation

MSCCL-tools is distributed as a Python package that can be installed via pip or from source. The package provides both the `msccl` Python library and the `msccl` command-line tool.

### Package Installation

Install the package directly from the repository:

```bash
pip install git+https://github.com/microsoft/msccl-tools
```

Or install from a local clone:

```bash
git clone https://github.com/microsoft/msccl-tools
cd msccl-tools
pip install -e .
```

The package configuration in [setup.py:6-28]() defines the core installation requirements and entry points. The installation creates:
- The `msccl` Python package for programmatic access
- The `msccl` command-line tool via console script entry point
- Additional shell scripts for specific launchers

Sources: [setup.py:1-29]()

## Dependencies

### Core Dependencies

MSCCL-tools requires several key dependencies that are automatically installed:

| Dependency | Purpose | Version Requirement |
|------------|---------|-------------------|
| `z3-solver` | SMT solving for synthesis algorithms | Latest |
| `argcomplete` | Command-line argument completion | Latest |
| `lxml` | XML processing for MSCCL-IR output | Latest |
| `humanfriendly` | User-friendly output formatting | Latest |
| `tabulate` | Table formatting for reports | Latest |
| `igraph` | Graph analysis for topologies | Latest |

For Python versions prior to 3.7, the `dataclasses` backport is automatically included.

### Development Dependencies

Additional dependencies for development and testing are specified in [requirements.txt:1-11]():

- `pytest` - Testing framework
- `pytest-cov` - Coverage reporting  
- `pytest-xdist` - Parallel test execution

### Optional Dependencies

For extended functionality, additional packages may be installed:

```bash
pip install git+https://github.com/parasailteam/msccl-presynth
```

This provides pre-synthesized algorithm libraries for common collective operations.

Sources: [setup.py:18-26](), [requirements.txt:1-11](), [examples/requirements_sccl_init.txt:1]()

## Basic Usage with msccl.init()

The primary interface for using MSCCL-tools is the `msccl.init()` function, which automatically selects and configures collective communication algorithms based on your requirements.

### Basic Initialization Flow

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant Init as "msccl.init()"
    participant AutoSynth as "AutoSynth Engine"
    participant Registry as "synthesis_plans Registry"
    participant Env as "Environment"
    
    User->>Init: "msccl.init('ndv4', 8, ('alltoall', '1MB'))"
    Init->>AutoSynth: "select_plans(machine_type, machines, requirements)"
    AutoSynth->>Registry: "query registered plans"
    Registry->>AutoSynth: "matching synthesis plans"
    AutoSynth->>AutoSynth: "execute plan.function()"
    AutoSynth->>Env: "set MSCCL_CONFIG environment variable"
    AutoSynth->>Env: "update NCCL_ALGO settings"
    AutoSynth->>Init: "configuration complete"
    Init->>User: "ready for collective operations"
```

### Simple Example

The most basic usage pattern selects algorithms for a specific machine type and collective operation:

```python
import msccl
msccl.init('ndv4', 9, (msccl.Collective.alltoall, '1GB'))
```

This call:
1. Targets NDv4 hardware architecture
2. Configures for 9 machines
3. Optimizes for AllToAll collective operations with 1GB message sizes

### Multiple Collective Requirements

You can specify requirements for multiple collective operations simultaneously:

```python
msccl.init('ndv2', 3,
    (msccl.Collective.alltoall, '1GB'),
    (msccl.Collective.allgather, (128, '1KB')))
```

This configures algorithms for both AllToAll operations at 1GB and AllGather operations in the range 128 bytes to 1KB.

### Size Range Specifications

Message sizes can be specified in several formats:

| Format | Description | Example |
|--------|-------------|---------|
| Single size | Exact size optimization | `'1MB'` |
| Range tuple | Size range (min, max) | `('1KB', '1MB')` |
| Open range | From size to infinity | `('2KB', None)` |
| Byte count | Raw byte specification | `(128, '1KB')` |

Sources: [examples/sccl_init.py:16-31](), [examples/sccl_init.py:49-56]()

## Environment Configuration

When `msccl.init()` successfully selects algorithms, it configures the environment for NCCL integration:

### Environment Variables Set

```mermaid
graph TD
    subgraph "msccl.init() Output"
        TEMP["Temporary XML Files<br/>Algorithm Definitions"]
        CONFIG["MSCCL_CONFIG<br/>Path to XML Algorithm"]
        NCCL["NCCL_ALGO<br/>Algorithm Selection"]
    end
    
    subgraph "NCCL Runtime Integration"
        NCCL_LIB["NCCL Library"]
        GPU_EXEC["GPU Execution"]
    end
    
    CONFIG --> NCCL_LIB
    NCCL --> NCCL_LIB
    TEMP --> NCCL_LIB
    NCCL_LIB --> GPU_EXEC
```

The environment variables can be inspected after initialization:

```python
import os
print(f"MSCCL_CONFIG = {os.environ['MSCCL_CONFIG']}")
```

### XML Algorithm Output

The selected algorithms are written as XML files in MSCCL-IR format. These files contain the complete algorithm specification including:
- Chunk operations and dependencies
- Channel assignments
- Threadblock policies
- Protocol specifications

Sources: [examples/sccl_init.py:6-14]()

## Registering Custom Plans

For advanced usage, custom synthesis plans can be registered before calling `msccl.init()`:

```python
from msccl.autosynth.registry import register_synthesis_plan

@register_synthesis_plan(msccl.Collective.alltoall, 'ndv9000', 
                        lambda m: m == 1, ('1MB', None))
def custom_alltoall(machines):
    return """<algo name="custom" nchunksperloop="2" nchannels="1">
    <!-- Custom algorithm XML -->
    </algo>"""

msccl.init('ndv9000', 1, (msccl.Collective.alltoall, '2MB'))
```

This pattern allows extending MSCCL-tools with hardware-specific or application-specific optimizations.

Sources: [examples/sccl_init.py:34-46]()

## External Library Integration

MSCCL-tools supports loading additional synthesis plans from external libraries:

```python
import msccl_presynth  # Load additional pre-synthesized algorithms
msccl.init('ndv2', 3, (msccl.Collective.alltoall, '1GB'))
```

This extends the available algorithm library with community-contributed or vendor-specific optimizations.

Sources: [examples/sccl_init.py:24-31]()

## Next Steps

After completing basic setup:

- For algorithm development using MSCCLang, see [Writing Algorithms with MSCCLang](#4.1)
- For understanding the underlying synthesis system, see [msccl.init() and AutoSynth Engine](#3.1)
- For command-line tool usage, see [Command Line Interface](#3.4)
- For working examples of collective communication patterns, see [Collective Communication Patterns](#5.1)

Sources: [examples/sccl_init.py:1-88]()

---

# Page: Core Systems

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

# Page: msccl.init() and AutoSynth Engine

# msccl.init() and AutoSynth Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/requirements_sccl_init.txt](examples/requirements_sccl_init.txt)
- [examples/sccl_init.py](examples/sccl_init.py)
- [examples/send.py](examples/send.py)
- [msccl/autosynth/__init__.py](msccl/autosynth/__init__.py)
- [msccl/topologies/nvidia.py](msccl/topologies/nvidia.py)
- [tests/test_autosynth.py](tests/test_autosynth.py)

</details>



This document covers the runtime interface provided by `msccl.init()` and the underlying AutoSynth Engine that automatically selects and configures collective communication algorithms. This includes machine type detection, synthesis plan selection, XML generation, and NCCL environment configuration.

For information about creating algorithms using MSCCLang, see [MSCCLang Programming Language](#3.2). For details on registering custom synthesis plans, see [Registering Custom Synthesis Plans](#4.2).

## Overview

The `msccl.init()` function serves as the primary runtime interface for MSCCL-tools, automatically selecting and configuring collective communication algorithms based on hardware topology and data sizes. It must be called before NCCL communicator creation in applications like PyTorch.

**High-Level AutoSynth Flow**

```mermaid
flowchart TD
    User["User Application"] --> Init["msccl.init(machine_type, num_machines, collectives)"]
    Init --> Detection["Machine Type Detection"]
    Detection --> Auto{"machine_type == 'auto'?"}
    Auto -->|Yes| Topology["nvlink_only() + topology analysis"]
    Auto -->|No| Registry["synthesis_plans Registry Lookup"]
    Topology --> Registry
    Registry --> Selection["Plan Selection Algorithm"]
    Selection --> Execute["Execute Selected Plans"]
    Execute --> XML["Generate XML Configuration"]
    XML --> Env["Set Environment Variables"]
    Env --> Ready["Ready for NCCL Operations"]
    
    subgraph "AutoSynth Engine"
        Registry
        Selection
        Execute
    end
```

Sources: [msccl/autosynth/__init__.py:36-117](), [README.md:22-36]()

## Function Signature and Parameters

The `msccl.init()` function accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `machine_type` | `str` | Hardware platform identifier (`'ndv2'`, `'ndv4'`, `'auto'`) |
| `num_machines` | `int` | Number of machines in the cluster |
| `*collectives` | `tuple` | Variable number of collective specifications |

Each collective specification is a tuple containing:
- Collective name: `str` or `Collective` enum value
- Size specification: `str`, `int`, or `tuple` for size ranges

Sources: [msccl/autosynth/__init__.py:36](), [tests/test_autosynth.py:10-36]()

## Machine Type Detection

When `machine_type='auto'` is specified, the AutoSynth engine performs automatic hardware detection using NVLink topology analysis.

**Topology Detection Process**

```mermaid
sequenceDiagram
    participant Init as "msccl.init()"
    participant NVLink as "nvlink_only()"
    participant Topo as "Topology Analysis"
    participant ISO as "Isomorphism Detection"
    
    Init->>NVLink: "nvidia-smi topo -m"
    NVLink->>Init: "NVLink matrix"
    Init->>Topo: "find_isomorphisms(dgx1(), matrix)"
    Topo->>ISO: "Compare topologies"
    ISO->>Init: "4 isomorphisms → 'ndv2'"
    Init->>Topo: "matrix.links == dgx_a100().links"
    Topo->>Init: "Match → 'ndv4'"
```

The detection logic uses topology comparison:

```python
# Auto-detection algorithm
if len(isomorphisms) == 4:
    machine_type = "ndv2"
elif nvlink_matrix.links == dgx_a100().links:
    machine_type = "ndv4"
```

Sources: [msccl/autosynth/__init__.py:38-48](), [msccl/topologies/nvidia.py:50-82]()

## AutoSynth Engine and Plan Selection

The AutoSynth engine implements a sophisticated plan selection algorithm that matches synthesis plans to user requirements based on collective type, machine configuration, and data sizes.

**Plan Selection Algorithm Flow**

```mermaid
flowchart TD
    Start["Start Plan Selection"] --> Lookup["synthesis_plans[(name, machine_type)]"]
    Lookup --> Candidates["Filter Valid Candidates"]
    Candidates --> Intervals["Build Candidate Intervals"]
    Intervals --> Overlap["Check Size Overlap"]
    Overlap --> Sort["Sort by Priority"]
    Sort --> Select["Select Best Plan"]
    Select --> Merge["Merge Adjacent Intervals"]
    Merge --> Result["Return Selected Plans"]
    
    subgraph "Interval Processing"
        Intervals
        Overlap
        Sort
    end
```

The plan selection process involves several key steps:

1. **Candidate Filtering**: Filter plans that support the requested number of machines
2. **Interval Splitting**: Create non-overlapping size intervals for plan coverage
3. **Priority Sorting**: Order candidates by priority within each interval
4. **Plan Merging**: Combine adjacent intervals with identical plans

Sources: [msccl/autosynth/__init__.py:126-176]()

## Registry System Integration

The AutoSynth engine relies on the `synthesis_plans` registry, which is populated by built-in and external plan registrations.

**Registry Structure and Access Pattern**

```mermaid
graph TB
    subgraph "Registry Population"
        NDV2["register_ndv2_plans()"] --> Registry["synthesis_plans"]
        NDV4["register_ndv4_plans()"] --> Registry
        External["External Libraries"] --> Registry
        Custom["@register_synthesis_plan"] --> Registry
    end
    
    subgraph "Registry Structure"
        Registry --> Keys["(collective_name, machine_type)"]
        Keys --> Plans["List[SynthesisPlan]"]
        Plans --> Metadata["(desc, function, machines, sizes, protocol, priority)"]
    end
    
    subgraph "AutoSynth Access"
        Init["msccl.init()"] --> Lookup["synthesis_plans[(name, machine_type)]"]
        Lookup --> Select["_select_plans()"]
        Select --> Execute["plan.function(num_machines)"]
    end
```

The registry uses a `defaultdict(list)` structure where:
- Keys are `(collective_name, machine_type)` tuples
- Values are lists of synthesis plan metadata tuples

Sources: [msccl/autosynth/__init__.py:18-21](), [msccl/autosynth/__init__.py:69](), [msccl/autosynth/registry.py]()

## XML Generation and Environment Configuration

Once plans are selected, the AutoSynth engine generates XML configuration and sets appropriate environment variables for NCCL integration.

**Configuration Generation Process**

```mermaid
sequenceDiagram
    participant Selection as "Plan Selection"
    participant Execute as "Plan Execution"
    participant XML as "XML Generation"
    participant TempFile as "Temporary File"
    participant Env as "Environment Setup"
    
    Selection->>Execute: "Selected plans with parameters"
    Execute->>Execute: "plan(num_machines) → algorithm_path"
    Execute->>XML: "Create <msccl_algos> element"
    XML->>XML: "Add <load> elements with size/protocol constraints"
    XML->>TempFile: "Write XML to temporary file"
    TempFile->>Env: "Set MSCCL_CONFIG=temp_file_path"
    Env->>Env: "Update NCCL_ALGO environment variable"
    Env->>Env: "Set hardware-specific variables (NDv4)"
```

### Environment Variables Set

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `MSCCL_CONFIG` | Path to XML algorithm configuration | `/tmp/tmpXXXXXX` |
| `NCCL_ALGO` | NCCL algorithm precedence | `'MSCCL,RING,TREE'` |
| `NCCL_IB_AR_THRESHOLD` | InfiniBand threshold (NDv4) | `'0'` |
| `NCCL_IB_PCI_RELAXED_ORDERING` | PCI optimization (NDv4) | `'1'` |
| `NCCL_TOPO_FILE` | Topology file path (NDv4) | `'/opt/msft/topo.xml'` |
| `CUDA_VISIBLE_DEVICES` | GPU device ordering (NDv4) | `'0,1,2,3,4,5,6,7'` |

Sources: [msccl/autosynth/__init__.py:74-117]()

## Code Entity Relationships

**Key Classes and Functions in AutoSynth System**

```mermaid
graph TB
    subgraph "msccl/autosynth/__init__.py"
        InitFunc["init(machine_type, num_machines, *collectives)"]
        SelectPlans["_select_plans(name, candidates, num_machines, sizes)"]
        FormatSize["_format_size(size)"]
        CandidateSort["_candidate_sort_key(candidate)"]
    end
    
    subgraph "Registry System"
        SynthPlans["synthesis_plans: defaultdict(list)"]
        RegisterNDV2["register_ndv2_plans()"]
        RegisterNDV4["register_ndv4_plans()"]
    end
    
    subgraph "Topology Detection"
        NVLinkOnly["nvlink_only()"]
        DGX1["dgx1()"]
        DGXA100["dgx_a100()"]
        FindIso["find_isomorphisms()"]
    end
    
    subgraph "Enums and Constants"
        CollectiveEnum["Collective(Enum)"]
        MaxMachines["_max_described_machines = 2048"]
    end
    
    InitFunc --> SelectPlans
    InitFunc --> SynthPlans
    InitFunc --> NVLinkOnly
    SelectPlans --> CandidateSort
    SelectPlans --> FormatSize
    RegisterNDV2 --> SynthPlans
    RegisterNDV4 --> SynthPlans
    NVLinkOnly --> FindIso
```

Sources: [msccl/autosynth/__init__.py:36-285](), [msccl/topologies/nvidia.py:9-82]()

## Usage Examples and Integration Patterns

### Basic Usage Pattern

```python
import msccl

# Specify explicit machine type and single collective
msccl.init('ndv4', 8, (msccl.Collective.alltoall, '1MB'))

# Auto-detect machine type with size range
msccl.init('auto', 16, (msccl.Collective.allreduce, ('256KB', '20MB')))

# Multiple collectives with different size specifications
msccl.init('ndv2', 2, 
    (msccl.Collective.alltoall, '1MB'),
    (msccl.Collective.allgather, ('128B', '1KB')))
```

### Size Specification Formats

The AutoSynth engine supports multiple size specification formats:

| Format | Example | Interpretation |
|--------|---------|----------------|
| Single size | `'1MB'` | Exact size match |
| Size range tuple | `('256KB', '20MB')` | Range from 256KB to 20MB |
| Open-ended range | `(0, None)` | From 0 to infinity |
| Numeric values | `1048576` | Byte value (1MB) |

Sources: [msccl/autosynth/__init__.py:52-68](), [examples/sccl_init.py:16-56](), [tests/test_autosynth.py:10-36]()

## Error Handling and Fallback Behavior

When no suitable algorithms are found, the AutoSynth engine provides graceful fallback:

- **No Plan Found**: Prints warning message and falls back to NCCL baseline
- **Auto-Detection Failure**: Falls back to NCCL with informative error message
- **Environment Preservation**: Existing `NCCL_ALGO` values are preserved and extended

The system ensures that applications continue to function even when MSCCL algorithms are unavailable.

Sources: [msccl/autosynth/__init__.py:46-47](), [msccl/autosynth/__init__.py:115-117](), [msccl/autosynth/__init__.py:167-168]()

---

# Page: MSCCLang Programming Language

# MSCCLang Programming Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mscclang/allgather_a100_pcie.py](examples/mscclang/allgather_a100_pcie.py)
- [examples/mscclang/allgather_allpairs.py](examples/mscclang/allgather_allpairs.py)
- [examples/mscclang/allgather_recursive_doubling.py](examples/mscclang/allgather_recursive_doubling.py)
- [examples/mscclang/allreduce_a100_ncv4.py](examples/mscclang/allreduce_a100_ncv4.py)
- [examples/mscclang/allreduce_a100_pcie_hierarchical.py](examples/mscclang/allreduce_a100_pcie_hierarchical.py)
- [msccl/language/__init__.py](msccl/language/__init__.py)
- [tests/test_language.py](tests/test_language.py)

</details>



MSCCLang is a domain-specific language (DSL) for expressing collective communication algorithms in MSCCL-tools. It provides a high-level programming interface that allows developers to define data movement and reduction operations across multiple GPUs, which are then compiled into optimized XML representations for execution by NCCL.

This page covers the MSCCLang language syntax, programming model, data abstractions, and compilation pipeline. For information about registering algorithms written in MSCCLang as synthesis plans, see [Registering Custom Synthesis Plans](#4.2). For step-by-step tutorials on writing specific algorithms, see [Writing Algorithms with MSCCLang](#4.1).

## Programming Model

MSCCLang uses a context manager approach where algorithms are defined within an `MSCCLProgram` block. The language provides chunk-based data abstractions and fluent operation chaining to express communication patterns.

```mermaid
graph TB
    USER["User Algorithm Definition"]
    CONTEXT["MSCCLProgram Context Manager"]
    CHUNKS["chunk() References"]
    OPS["copy() / reduce() Operations"]
    DAG["InstructionDAG"]
    XML["XML Output"]
    
    USER --> CONTEXT
    CONTEXT --> CHUNKS
    CHUNKS --> OPS
    OPS --> DAG
    DAG --> XML
    
    CONTEXT --> |"Manages"| TOPOLOGY["Topology"]
    CONTEXT --> |"Manages"| COLLECTIVE["Collective Type"]
    CONTEXT --> |"Manages"| BUFFERS["Buffer State"]
    
    OPS --> |"Tracks dependencies"| DAG
    DAG --> |"Optimizes"| FUSION["Instruction Fusion"]
    DAG --> |"Assigns"| THREADBLOCKS["Threadblock Assignment"]
```

**MSCCLProgram Context Manager Flow**

Sources: [msccl/language/__init__.py:23-62](), [tests/test_language.py:78-80]()

## Core Language Constructs

### MSCCLProgram Context Manager

The `MSCCLProgram` class serves as the main entry point and context manager for algorithm definitions. It coordinates topology, collective type, buffer management, and compilation settings.

```mermaid
graph LR
    subgraph "MSCCLProgram Initialization"
        NAME["name: str"]
        TOPO["topo: Topology"]
        COLLECTIVE["collective: Collective"]
        INSTANCES["instances: int"]
        PROTOCOL["protocol: 'Simple'|'LL'|'LL128'"]
    end
    
    subgraph "Internal State"
        BUFFERS["buffers: dict"]
        INSTRDAG["instr_dag: InstructionDAG"]
        NUMRANKS["num_ranks: int"]
    end
    
    subgraph "Compilation Options"
        TBPOLICY["threadblock_policy: ThreadblockPolicy"]
        FUSION["instr_fusion: bool"]
        INTERLEAVED["interleaved_replication: bool"]
        CHECKXML["check_xml: bool"]
    end
    
    NAME --> BUFFERS
    TOPO --> BUFFERS
    COLLECTIVE --> BUFFERS
    INSTANCES --> INSTRDAG
    PROTOCOL --> INSTRDAG
    
    TBPOLICY --> INSTRDAG
    FUSION --> INSTRDAG
    INTERLEAVED --> INSTRDAG
```

**MSCCLProgram Class Structure**

Sources: [msccl/language/__init__.py:23-50]()

### Chunk References and Operations

The `chunk()` function creates `Ref` objects that represent data segments. These references support fluent operation chaining for `copy()` and `reduce()` operations.

```mermaid
graph TB
    CHUNKFUNC["chunk(rank, buffer, index, size=1)"]
    REF["Ref Object"]
    COPY["copy(dst, buffer, index, ...)"]
    REDUCE["reduce(other_ref, ...)"]
    NEWREF["New Ref Object"]
    
    CHUNKFUNC --> REF
    REF --> COPY
    REF --> REDUCE
    COPY --> NEWREF
    REDUCE --> REF
    
    subgraph "Buffer Types"
        INPUTBUF["Buffer.input"]
        OUTPUTBUF["Buffer.output"] 
        SCRATCHBUF["'scratch'"]
    end
    
    subgraph "Operation Parameters"
        SENDTB["sendtb: int"]
        RECVTB["recvtb: int"]
        CHANNEL["ch: int"]
    end
    
    COPY --> SENDTB
    COPY --> RECVTB
    COPY --> CHANNEL
    REDUCE --> SENDTB
    REDUCE --> RECVTB
    REDUCE --> CHANNEL
```

**Chunk Reference and Operation Model**

Sources: [msccl/language/__init__.py:144-147](), [msccl/language/__init__.py:158-270]()

## Data Model

### Buffer Management

MSCCLang maintains buffer state across all ranks, tracking data movement and transformations through `copy()` and `reduce()` operations.

| Buffer Type | Purpose | Initialization | Usage |
|-------------|---------|----------------|-------|
| `Buffer.input` | Initial data | Collective-specific | Source for operations |
| `Buffer.output` | Final results | Empty | Destination for results |
| `'scratch'` | Temporary storage | Auto-allocated | Intermediate computations |

### Chunk Abstractions

Chunks represent contiguous data segments with metadata about their origin and transformations. The `Ref` class provides the programming interface to these chunks.

```mermaid
graph LR
    subgraph "Ref Class"
        RANK["rank: int"]
        BUFFER["buffer: Buffer|str"]
        INDEX["index: int"]
        SIZE["size: int"]
        PROG["prog: MSCCLProgram"]
    end
    
    subgraph "Operations"
        COPY_OP["copy(dst, buffer, index, ...)"]
        REDUCE_OP["reduce(other_ref, ...)"]
        SPLIT_OP["split(num)"]
        GROUP_OP["group(other)"]
    end
    
    subgraph "Metadata Access"
        ORIGIN_RANK["get_origin_rank()"]
        ORIGIN_INDEX["get_origin_index()"]
        DST_RANK["get_dst_rank()"]
        DST_INDEX["get_dst_index()"]
    end
    
    RANK --> COPY_OP
    BUFFER --> COPY_OP
    INDEX --> COPY_OP
    SIZE --> COPY_OP
    PROG --> COPY_OP
    
    COPY_OP --> ORIGIN_RANK
    REDUCE_OP --> ORIGIN_INDEX
```

**Ref Class Interface**

Sources: [msccl/language/__init__.py:158-270]()

## Compilation Pipeline

MSCCLang compiles high-level operations into an instruction DAG, applies optimizations, and generates XML output compatible with NCCL.

```mermaid
graph TB
    subgraph "Frontend"
        USEROPS["User Operations<br/>copy(), reduce()"]
        INSTRDAG_BUILD["InstructionDAG Building"]
        DEPS["Dependency Tracking"]
    end
    
    subgraph "Middle-end"
        CONVERT["convert_set_list()"]
        OPTIMIZE["optimize()<br/>Instruction Fusion"]
        METADATA["_complete_metadata()"]
    end
    
    subgraph "Backend"
        TB_ASSIGN["Threadblock Assignment<br/>manual_assign_tbs()<br/>auto_assign_tbs()"]
        LOWER_PT1["lower_pt1()<br/>Instance Replication"]
        LOWER_PT2["lower_pt2()<br/>GPU Programs"]
    end
    
    subgraph "Output"
        PROGRAM["Program Object"]
        XML_GEN["ir_to_xml()"]
        XML_OUT["XML Output"]
    end
    
    USEROPS --> INSTRDAG_BUILD
    INSTRDAG_BUILD --> DEPS
    DEPS --> CONVERT
    CONVERT --> OPTIMIZE
    OPTIMIZE --> METADATA
    METADATA --> TB_ASSIGN
    TB_ASSIGN --> LOWER_PT1
    LOWER_PT1 --> LOWER_PT2
    LOWER_PT2 --> PROGRAM
    PROGRAM --> XML_GEN
    XML_GEN --> XML_OUT
```

**MSCCLang Compilation Pipeline**

Sources: [msccl/language/__init__.py:107-129]()

### Instruction DAG Construction

During program execution, operations are captured in an `InstructionDAG` that tracks dependencies and communication patterns.

```mermaid
graph LR
    subgraph "Operation Types"
        START["START<br/>Initial chunks"]
        SEND["SEND<br/>Data movement"]
        RECV["RECV<br/>Data reception"]
        REDUCE["REDUCE<br/>Local reduction"]
        COPY["COPY<br/>Local copy"]
        RECV_REDUCE["RECV_REDUCE_COPY<br/>Fused operation"]
    end
    
    subgraph "DAG Properties"
        DEPS["Dependencies"]
        MATCHING["Send/Recv Matching"]
        CHANNELS["Channel Assignment"]
        THREADBLOCKS["Threadblock Assignment"]
    end
    
    START --> SEND
    SEND --> RECV
    RECV --> REDUCE
    REDUCE --> COPY
    
    SEND --> MATCHING
    RECV --> MATCHING
    RECV_REDUCE --> FUSION["Instruction Fusion"]
    
    DEPS --> CHANNELS
    CHANNELS --> THREADBLOCKS
```

**Instruction DAG Structure**

Sources: [msccl/language/__init__.py:224-229](), [msccl/language/__init__.py:248-253]()

## Collective Types and Topology Integration

MSCCLang integrates with collective communication patterns and network topologies to provide algorithm-specific optimizations.

```mermaid
graph TB
    subgraph "Collective Types"
        ALLREDUCE["AllReduce"]
        ALLGATHER["AllGather"] 
        ALLTOALL["AllToAll"]
        REDUCESCATTER["ReduceScatter"]
        CUSTOM["Custom Collective"]
    end
    
    subgraph "Topology Types"
        FULLY_CONNECTED["fully_connected()"]
        LINE["line()"]
        DGX1["dgx1()"]
        CUSTOM_TOPO["Custom Topology"]
    end
    
    subgraph "MSCCLProgram Integration"
        INIT_BUFFERS["init_buffers()"]
        BUFFER_INDEX["get_buffer_index()"]
        CHECK["check()"]
        LINK_VALIDATION["topo.link() validation"]
    end
    
    ALLREDUCE --> INIT_BUFFERS
    ALLGATHER --> INIT_BUFFERS
    ALLTOALL --> INIT_BUFFERS
    REDUCESCATTER --> INIT_BUFFERS
    
    FULLY_CONNECTED --> LINK_VALIDATION
    LINE --> LINK_VALIDATION
    DGX1 --> LINK_VALIDATION
    
    INIT_BUFFERS --> BUFFER_INDEX
    BUFFER_INDEX --> CHECK
```

**Collective and Topology Integration**

Sources: [tests/test_language.py:12-40](), [tests/test_language.py:153-186]()

## Advanced Features

### Threadblock Management

MSCCLang supports both automatic and manual threadblock assignment for fine-grained GPU resource control.

| Policy | Description | Usage |
|--------|-------------|-------|
| `ThreadblockPolicy.auto` | Automatic assignment | Default, handles most cases |
| `ThreadblockPolicy.manual` | Manual specification | Performance-critical algorithms |

### Instruction Fusion

The compiler can fuse related operations like `recv_reduce_copy` to optimize GPU kernel execution.

```mermaid
graph LR
    SEPARATE["recv() + reduce() + copy()"]
    FUSED["recv_reduce_copy()"]
    
    SEPARATE --> |"Instruction Fusion"| FUSED
    
    subgraph "Benefits"
        KERNEL_REDUCTION["Fewer GPU kernels"]
        BANDWIDTH["Better memory bandwidth"]
        LATENCY["Lower latency"]
    end
    
    FUSED --> KERNEL_REDUCTION
    FUSED --> BANDWIDTH
    FUSED --> LATENCY
```

**Instruction Fusion Optimization**

Sources: [tests/test_language.py:188-203](), [msccl/language/__init__.py:112-113]()

### Replication and Instances

MSCCLang supports algorithm replication for handling multiple concurrent collective operations.

Sources: [tests/test_language.py:204-227](), [msccl/language/__init__.py:31](), [msccl/language/__init__.py:119-120]()

---

# Page: Synthesis Plans Registry

# Synthesis Plans Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [msccl/autosynth/ndv4_plans.py](msccl/autosynth/ndv4_plans.py)
- [msccl/autosynth/registry.py](msccl/autosynth/registry.py)
- [tests/test_autosynth.py](tests/test_autosynth.py)

</details>



## Purpose and Scope

The Synthesis Plans Registry is a centralized database system that stores and manages collective communication algorithms for different hardware platforms and message sizes. It serves as the algorithmic knowledge base that powers the AutoSynth engine's automatic plan selection capabilities.

This document covers the registry's data structures, registration decorators, metadata management, and lookup mechanisms. For information about how the registry integrates with runtime algorithm selection, see [msccl.init() and AutoSynth Engine](#3.1). For details on creating algorithms to register, see [Writing Algorithms with MSCCLang](#4.1) and [Registering Custom Synthesis Plans](#4.2).

## Registry Data Structure

The registry is implemented as a global dictionary that maps collective operation and machine type combinations to lists of available synthesis plans.

```mermaid
graph TB
    subgraph "synthesis_plans Registry"
        DICT["synthesis_plans<br/>defaultdict(list)"]
        KEY1["('allreduce', 'ndv4')"]
        KEY2["('alltoall', 'ndv2')"] 
        KEY3["('allgather', 'ndv4')"]
        
        DICT --> KEY1
        DICT --> KEY2
        DICT --> KEY3
        
        KEY1 --> ENTRY1["('ndv4_allpairs_allreduce_config1',<br/>wrapped_function,<br/>lambda x: x == 1,<br/>(512, 82944),<br/>'LL',<br/>0)"]
        KEY1 --> ENTRY2["('ndv4_ring_allreduce_config1',<br/>wrapped_function,<br/>lambda x: x == 1,<br/>(458752, 2129920),<br/>'LL',<br/>0)"]
        
        KEY2 --> ENTRY3["('synthesize_ndv2_relay_alltoall',<br/>wrapped_function,<br/>lambda x: True,<br/>(0, inf),<br/>'Simple',<br/>0)"]
    end
    
    subgraph "Entry Structure"
        TUPLE["(desc, function, machines, sizes, protocol, priority)"]
        DESC["desc: str<br/>Human-readable name"]
        FUNC["function: callable<br/>Returns XML path"]
        MACHINES["machines: callable<br/>Machine count predicate"]
        SIZES["sizes: tuple<br/>(lower_bound, upper_bound)"]
        PROTOCOL["protocol: str<br/>'Simple', 'LL', 'LL128'"]
        PRIORITY["priority: int<br/>Selection priority"]
        
        TUPLE --> DESC
        TUPLE --> FUNC
        TUPLE --> MACHINES
        TUPLE --> SIZES
        TUPLE --> PROTOCOL
        TUPLE --> PRIORITY
    end
```

**Sources:** [msccl/autosynth/registry.py:16-18](), [msccl/autosynth/registry.py:34]()

## Plan Registration System

The registry provides two main decorator functions for registering synthesis plans: `@register_synthesis_plan` for custom plan functions and `@register_msccl_program` for MSCCLang-based algorithms.

```mermaid
graph TD
    subgraph "Registration Decorators"
        REG_SYNTH["@register_synthesis_plan"]
        REG_PROG["@register_msccl_program"]
    end
    
    subgraph "Plan Definition Methods"
        CUSTOM_FUNC["Custom Plan Function<br/>def my_plan(machines):<br/>    return xml_content"]
        MSCCL_FUNC["MSCCLang Function<br/>def ndv4_allreduce(prog, nodes):<br/>    allreduce_ring(size=8)"]
    end
    
    subgraph "Internal Processing"
        WRAP_SYNTH["Wrapper Function<br/>Creates temp file<br/>Returns path"]
        WRAP_PROG["Wrapper Function<br/>Creates MSCCLProgram<br/>Generates XML<br/>Returns path"]
        REGISTER["_register_ef_provider<br/>Adds to synthesis_plans"]
    end
    
    REG_SYNTH --> CUSTOM_FUNC
    REG_PROG --> MSCCL_FUNC
    
    CUSTOM_FUNC --> WRAP_SYNTH
    MSCCL_FUNC --> WRAP_PROG
    
    WRAP_SYNTH --> REGISTER
    WRAP_PROG --> REGISTER
    
    REGISTER --> DICT["synthesis_plans[(collective, machine_type)]"]
```

**Sources:** [msccl/autosynth/registry.py:49-62](), [msccl/autosynth/registry.py:65-99]()

### Decorator Parameters

Both registration decorators accept common metadata parameters that control when and how plans are selected:

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `collective` | str | Collective operation type | `'allreduce'`, `'alltoall'` |
| `machine_type` | str/list | Target hardware platform(s) | `'ndv4'`, `['ndv2', 'ndv4']` |
| `machines` | callable | Machine count predicate | `lambda x: x == 8` |
| `sizes` | tuple | Size range (lower, upper) | `('1MB', '32MB')` |
| `protocol` | str | NCCL protocol | `'Simple'`, `'LL'`, `'LL128'` |
| `priority` | int | Selection priority | `0` (default) |

**Sources:** [msccl/autosynth/registry.py:49](), [msccl/autosynth/registry.py:65-67]()

## Plan Metadata Processing

The registry normalizes and validates plan metadata during registration to ensure consistent lookups and comparisons.

```mermaid
graph LR
    subgraph "Size Normalization"
        INPUT_SIZE["Input Sizes<br/>('1MB', '32MB')<br/>(0, None)<br/>None"]
        PARSE["humanfriendly.parse_size<br/>String to bytes conversion"]
        NORMALIZE["Size Range Tuple<br/>(lower_bytes, upper_bytes)<br/>None → math.inf"]
        
        INPUT_SIZE --> PARSE
        PARSE --> NORMALIZE
    end
    
    subgraph "Machine Type Expansion"
        INPUT_MTYPE["machine_type<br/>str or list"]
        EXPAND["Multiple Registry Keys<br/>if list provided"]
        KEYS["synthesis_plans keys<br/>[(collective, mtype1),<br/>(collective, mtype2)]"]
        
        INPUT_MTYPE --> EXPAND
        EXPAND --> KEYS
    end
    
    subgraph "Entry Creation"
        ENTRY_TUPLE["(desc, wrapped_function,<br/>machines_predicate,<br/>normalized_sizes,<br/>protocol, priority)"]
    end
    
    NORMALIZE --> ENTRY_TUPLE
    KEYS --> ENTRY_TUPLE
```

**Sources:** [msccl/autosynth/registry.py:21-40](), [msccl/autosynth/registry.py:26-32]()

## MSCCLProgram Registration Workflow

The `@register_msccl_program` decorator provides additional MSCCLang-specific functionality for creating and compiling programs.

```mermaid
sequenceDiagram
    participant Decorator as "@register_msccl_program"
    participant Function as "Algorithm Function"
    participant Topology as "distributed_fully_connected"
    participant Collective as "lang_collectives"
    participant Program as "MSCCLProgram"
    participant XML as "XML Generation"
    participant Registry as "synthesis_plans"
    
    Decorator->>Function: Wrap algorithm function
    Function->>Topology: Create distributed topology
    Function->>Collective: Create collective object
    Function->>Program: MSCCLProgram(name, topology, collective)
    Program->>Function: Execute algorithm logic
    Function->>Program: prog.check()
    Program->>XML: prog.generate_xml()
    XML->>Function: XML string
    Function->>Registry: Register wrapped function
```

**Sources:** [msccl/autosynth/registry.py:70-94]()

### MSCCLProgram Parameters

The `@register_msccl_program` decorator accepts additional parameters specific to MSCCLang compilation:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `local_topology` | Topology | Required | GPU interconnect topology |
| `chunk_factor` | int | 1 | Data chunking factor |
| `instances` | int | 1 | Parallel instances |
| `inplace` | bool | False | In-place operation |
| `threadblock_policy` | ThreadblockPolicy | auto | GPU resource allocation |
| `interleaved_replication` | bool | True | Memory optimization |
| `dependence_nop` | bool | False | Dependency handling |

**Sources:** [msccl/autosynth/registry.py:65-67]()

## Real-World Registration Examples

The NDv4 plans module demonstrates how hardware-specific algorithms are registered with different configurations for various message sizes and machine counts.

```mermaid
graph TB
    subgraph "NDv4 AllReduce Plans"
        CONFIG1["ndv4_allpairs_allreduce_config1<br/>Protocol: LL<br/>Sizes: 512B - 82944B<br/>Instances: 2<br/>Machines: x == 1"]
        CONFIG2["ndv4_allpairs_allreduce_config2<br/>Protocol: LL<br/>Sizes: 82944B - 458752B<br/>Instances: 4<br/>Machines: x == 1"]
        RING1["ndv4_ring_allreduce_config1<br/>Protocol: LL<br/>Sizes: 458752B - 2129920B<br/>Instances: 8<br/>Machines: x == 1"]
        RING2["ndv4_ring_allreduce_config2<br/>Protocol: LL128<br/>Sizes: 2129920B - 22806528B<br/>Instances: 8<br/>Machines: x == 1"]
    end
    
    subgraph "NDv4 AllToAll Plans"
        HIER1["ndv4_alltoall_hierarchical_config1<br/>Protocol: LL128<br/>Sizes: 1MB - 32MB<br/>Machines: 8,16,32,64"]
        HIER2["ndv4_alltoall_hierarchical_config2<br/>Protocol: Simple<br/>Sizes: 32MB+<br/>Machines: 8,16,32"]
        THREE_STEP["ndv4_alltoall_three_step<br/>Protocol: Simple<br/>Sizes: 32MB+<br/>Machines: 64"]
    end
    
    REGISTRY["synthesis_plans[('allreduce', 'ndv4')]"]
    REGISTRY2["synthesis_plans[('alltoall', 'ndv4')]"]
    
    CONFIG1 --> REGISTRY
    CONFIG2 --> REGISTRY
    RING1 --> REGISTRY
    RING2 --> REGISTRY
    
    HIER1 --> REGISTRY2
    HIER2 --> REGISTRY2
    THREE_STEP --> REGISTRY2
```

**Sources:** [msccl/autosynth/ndv4_plans.py:14-49]()

## Integration with AutoSynth Engine

The registry serves as the algorithmic database that the AutoSynth engine queries to find suitable plans for specific collective operations, machine configurations, and message sizes.

```mermaid
graph LR
    subgraph "AutoSynth Query Process"
        QUERY["AutoSynth Query<br/>(collective, machine_type,<br/>num_machines, message_size)"]
        LOOKUP["Registry Lookup<br/>synthesis_plans[(collective, machine_type)]"]
        FILTER["Plan Filtering<br/>machines(num_machines)<br/>size in range"]
        SELECT["Plan Selection<br/>Priority-based<br/>First match"]
        EXECUTE["Plan Execution<br/>function(num_machines)<br/>Returns XML path"]
    end
    
    QUERY --> LOOKUP
    LOOKUP --> FILTER
    FILTER --> SELECT
    SELECT --> EXECUTE
```

The AutoSynth engine accesses the registry through the global `synthesis_plans` dictionary and applies filtering logic to select the most appropriate plan based on the runtime requirements.

**Sources:** [msccl/autosynth/registry.py:16-18](), [tests/test_autosynth.py:7]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [msccl/__main__.py](msccl/__main__.py)
- [msccl/cli/__init__.py](msccl/cli/__init__.py)
- [msccl/cli/compose.py](msccl/cli/compose.py)
- [msccl/composers.py](msccl/composers.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



The Command Line Interface (CLI) provides a unified command-line tool called `msccl` that serves as the primary interface for algorithm development, analysis, and conversion operations in MSCCL-tools. The CLI offers a comprehensive set of commands for solving collective communication problems, composing algorithms, analyzing performance characteristics, and converting algorithms to NCCL-compatible formats.

For information about the runtime interface used within applications, see [msccl.init() and AutoSynth Engine](#3.1). For details about algorithm development workflows, see [Algorithm Development](#4).

## Architecture and Command Dispatch

The CLI is built around a modular command dispatch system that organizes functionality into distinct command categories. The main entry point handles argument parsing and routes commands to appropriate handlers.

### Command Dispatch Flow

```mermaid
graph TB
    subgraph "Entry Points"
        MAIN["__main__.py"]
        MODULE["python -m msccl"]
        SCRIPT["msccl script"]
    end
    
    subgraph "Command Parser"
        PARSER["argparse.ArgumentParser"]
        AUTOCOMPLETE["argcomplete.autocomplete"]
        SUBPARSERS["cmd_parsers.add_subparsers"]
    end
    
    subgraph "Command Categories"
        SOLVE["make_solvers()"]
        COMPOSE["make_composers()"]
        DISTRIBUTE["make_distributors()"] 
        ANALYZE["make_analyses()"]
        NCCLIZE["make_handle_ncclize()"]
        PLANS["make_plans()"]
    end
    
    subgraph "Handler Functions"
        SOLVEHANDLERS["solve handlers"]
        COMPOSEHANDLERS["compose handlers"]
        DISTHANDLERS["distribute handlers"]
        ANALYZEHANDLERS["analyze handlers"]
        NCCLIZEHANDLER["ncclize handler"]
        PLANSHANDLER["plans handler"]
    end
    
    MAIN --> PARSER
    MODULE --> PARSER
    SCRIPT --> PARSER
    
    PARSER --> AUTOCOMPLETE
    PARSER --> SUBPARSERS
    
    SUBPARSERS --> SOLVE
    SUBPARSERS --> COMPOSE
    SUBPARSERS --> DISTRIBUTE
    SUBPARSERS --> ANALYZE
    SUBPARSERS --> NCCLIZE
    SUBPARSERS --> PLANS
    
    SOLVE --> SOLVEHANDLERS
    COMPOSE --> COMPOSEHANDLERS
    DISTRIBUTE --> DISTHANDLERS
    ANALYZE --> ANALYZEHANDLERS
    NCCLIZE --> NCCLIZEHANDLER
    PLANS --> PLANSHANDLER
```

Sources: [msccl/__main__.py:16-38](), [msccl/cli/__init__.py:1-10]()

### Module Structure

The CLI system is organized into separate modules for each command category, following a consistent pattern for command registration and handling.

| Module | Purpose | Key Commands |
|--------|---------|--------------|
| `solve` | Algorithm generation and solving | `instance`, `least-steps`, `pareto-optimal` |
| `compose` | Algorithm composition operations | `allreduce` |
| `distribute` | Algorithm distribution strategies | `alltoall-greedy`, `alltoall-gather-scatter` |
| `analyze` | Performance and structural analysis | `rounds`, `isomorphisms` |
| `ncclize` | NCCL XML format conversion | Single command converter |
| `plans` | Plan registry inspection | Plan listing and querying |

## Command Categories

### Solve Commands

The `solve` command category provides algorithms for generating collective communication algorithms through various solving strategies.

#### Instance Solving
Generates specific algorithm instances with defined parameters:

```bash
msccl solve instance Ring Allgather --nodes 4 --steps 1 -o algo.json
msccl solve instance Star Alltoall --nodes 4 --steps 2 --rounds 4 -o algo.json
```

Key parameters:
- `--nodes/-n`: Number of nodes in the topology
- `--steps/-s`: Number of algorithm steps
- `--rounds/-r`: Number of communication rounds
- `--extra-memory`: Additional memory allocation
- `--output/-o`: Output file path
- `--force`: Overwrite existing output files

#### Optimization Solving
Finds optimal algorithms under different constraints:

```bash
msccl solve least-steps Ring Allgather --nodes 2
msccl solve pareto-optimal Ring Allgather --nodes 4 -d output_dir
```

Sources: [tests/test_cli.py:36-63]()

### Compose Commands

Algorithm composition combines multiple algorithms to create more complex collective operations.

#### AllReduce Composition
Combines ReduceScatter and AllGather algorithms to create AllReduce:

```bash
msccl compose allreduce reducescatter.json allgather.json -o allreduce.json
```

The composition process validates algorithm compatibility and combines their execution steps.

```mermaid
graph LR
    subgraph "Input Algorithms"
        RS["ReduceScatter Algorithm"]
        AG["AllGather Algorithm"]
    end
    
    subgraph "Validation"
        CHUNKS["Check chunks match"]
        TOPO["Check topology match"]
        PIPELINE["Check no pipelining"]
    end
    
    subgraph "Composition Process"
        COMBINE["Combine steps"]
        INSTANCE["Create new instance"]
        OUTPUT["Generate AllReduce"]
    end
    
    RS --> CHUNKS
    AG --> CHUNKS
    RS --> TOPO
    AG --> TOPO
    RS --> PIPELINE
    AG --> PIPELINE
    
    CHUNKS --> COMBINE
    TOPO --> COMBINE
    PIPELINE --> COMBINE
    
    COMBINE --> INSTANCE
    INSTANCE --> OUTPUT
```

Sources: [msccl/cli/compose.py:1-31](), [msccl/composers.py:8-26](), [tests/test_cli.py:130-136]()

### Distribute Commands

Distribution commands create algorithms for distributed topologies and multi-node scenarios.

#### AllToAll Distribution Strategies

**Greedy Distribution:**
```bash
msccl distribute alltoall-greedy local.json DistributedFullyConnected --copies 3 -o dist.json
```

**Gather-Scatter Distribution:**
```bash
msccl distribute alltoall-gather-scatter gather.json scatter.json --copies 2 -o alltoall.json
```

**Subproblem Creation and Stitching:**
```bash
msccl distribute alltoall-create-subproblem Line -n 2 --copies 2
msccl distribute alltoall-stitch-subproblem subalgo.json --copies 2 -o stitched.json
```

Sources: [tests/test_cli.py:91-128]()

### Analyze Commands

Analysis commands provide insights into algorithm performance and structural properties.

#### Performance Analysis
```bash
msccl analyze rounds DGX1 Allgather
msccl analyze isomorphisms DGX1 DGX1
```

The analysis system evaluates theoretical bounds and identifies structural relationships between topologies.

Sources: [tests/test_cli.py:85-90]()

### Ncclize Command

The `ncclize` command converts MSCCL algorithm files to NCCL-compatible XML format for runtime execution.

```bash
msccl ncclize algo.json -o ncclized.msccl.xml
msccl ncclize algo.json -f --channel-policy One
msccl ncclize algo.json -f --no-merge-contiguous
```

#### Conversion Options

| Option | Purpose |
|--------|---------|
| `--channel-policy` | Channel assignment strategy (`One`, `MatchTopology`) |
| `--remap-scratch` | Remap scratch memory usage |
| `--greedy-scratch-sorting` | Optimize scratch memory allocation |
| `--no-merge-contiguous` | Disable contiguous operation merging |
| `--force/-f` | Overwrite existing output files |

Sources: [tests/test_cli.py:64-76]()

## Common Patterns and Utilities

### Input/Output Handling

The CLI system uses consistent patterns for handling algorithm input and output across all commands.

```mermaid
graph TB
    subgraph "Input Sources"
        JSON["Algorithm JSON files"]
        CUSTOM["Custom topology/collective files"]
        BUILTIN["Built-in topologies/collectives"]
    end
    
    subgraph "Common Utilities"
        READ["add_input_algorithm()"]
        VALIDATE["validate_output_args()"]
        OUTPUT["add_output_algorithm()"]
    end
    
    subgraph "Output Formats"
        JSONOUT["Algorithm JSON"]
        XML["NCCL XML"]
        REPORTS["Analysis Reports"]
    end
    
    JSON --> READ
    CUSTOM --> READ
    BUILTIN --> READ
    
    READ --> VALIDATE
    VALIDATE --> OUTPUT
    
    OUTPUT --> JSONOUT
    OUTPUT --> XML
    OUTPUT --> REPORTS
```

### Custom Topology and Collective Support

The CLI supports custom topologies and collectives through file-based input:

```bash
msccl solve instance custom custom --topology-file topo.json --collective-file coll.json -s 1
```

Sources: [tests/test_cli.py:77-84]()

## Integration with Core Systems

The CLI serves as the primary interface between users and the underlying MSCCL-tools systems, providing access to solving engines, synthesis capabilities, and analysis tools.

```mermaid
graph TB
    subgraph "CLI Commands"
        SOLVE_CMD["solve commands"]
        COMPOSE_CMD["compose commands"]
        DIST_CMD["distribute commands"]
        ANALYZE_CMD["analyze commands"]
        NCCLIZE_CMD["ncclize command"]
    end
    
    subgraph "Core Systems"
        SOLVERS["Solving Engines"]
        COMPOSERS["Algorithm Composers"]
        DISTRIBUTORS["Distribution Strategies"]
        ANALYZERS["Analysis Tools"]
        XMLGEN["XML Generators"]
    end
    
    subgraph "External Dependencies"
        Z3["Z3 Solver"]
        IGRAPH["igraph"]
        LXML["lxml"]
    end
    
    SOLVE_CMD --> SOLVERS
    COMPOSE_CMD --> COMPOSERS
    DIST_CMD --> DISTRIBUTORS
    ANALYZE_CMD --> ANALYZERS
    NCCLIZE_CMD --> XMLGEN
    
    SOLVERS --> Z3
    ANALYZERS --> IGRAPH
    XMLGEN --> LXML
```

### Error Handling and Validation

The CLI system includes comprehensive validation for:
- Algorithm compatibility in composition operations
- Topology and collective parameter validation
- Output file management and conflict resolution
- Resource constraints and feasibility checking

Sources: [msccl/__main__.py:1-39](), [msccl/cli/compose.py:1-31](), [tests/test_cli.py:1-136]()

---

# Page: Algorithm Development

# Algorithm Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mscclang/allgather_a100_pcie.py](examples/mscclang/allgather_a100_pcie.py)
- [examples/mscclang/allgather_allpairs.py](examples/mscclang/allgather_allpairs.py)
- [examples/mscclang/allreduce_a100_ncv4.py](examples/mscclang/allreduce_a100_ncv4.py)
- [examples/mscclang/allreduce_a100_pcie_hierarchical.py](examples/mscclang/allreduce_a100_pcie_hierarchical.py)
- [msccl/autosynth/ndv4_plans.py](msccl/autosynth/ndv4_plans.py)
- [msccl/autosynth/registry.py](msccl/autosynth/registry.py)

</details>



This document covers the process of creating new collective communication algorithms using MSCCL-tools. It explains the two primary development approaches: writing algorithms directly with MSCCLang and registering synthesis plans for automated algorithm generation. For detailed tutorials on MSCCLang programming, see [Writing Algorithms with MSCCLang](#4.1). For information about registering custom synthesis plans, see [Registering Custom Synthesis Plans](#4.2). For hardware-specific optimization techniques, see [Hardware-Specific Implementations](#4.3).

## Development Approaches

MSCCL-tools provides two complementary methods for algorithm development, each serving different use cases and developer preferences.

### Algorithm Development Methods

```mermaid
graph TB
    subgraph "Developer Input"
        MANUAL["Manual Algorithm<br/>MSCCLang Code"]
        AUTO["Automated Synthesis<br/>Plan Registration"]
    end
    
    subgraph "MSCCLang Programming"
        MSCCLPROG["MSCCLProgram Context"]
        COLLECTIVE["Collective Types<br/>AllReduce, AllGather, AllToAll"]
        TOPOLOGY["Topology Definition<br/>fully_connected, custom"]
        OPERATIONS["Data Operations<br/>chunk(), copy(), reduce()"]
    end
    
    subgraph "Registration System"
        REG_MSCCL["@register_msccl_program"]
        REG_SYNTH["@register_synthesis_plan"]
        REGISTRY["synthesis_plans Registry"]
        METADATA["Plan Metadata<br/>machines, sizes, protocol"]
    end
    
    subgraph "Code Generation"
        XML_GEN["XML Generation<br/>NCCL-compatible output"]
        TEMP_FILES["Temporary Files<br/>Algorithm storage"]
        ENV_CONFIG["Environment Setup<br/>MSCCL_CONFIG"]
    end
    
    MANUAL --> MSCCLPROG
    MSCCLPROG --> COLLECTIVE
    MSCCLPROG --> TOPOLOGY
    MSCCLPROG --> OPERATIONS
    
    MANUAL --> REG_MSCCL
    AUTO --> REG_SYNTH
    
    REG_MSCCL --> REGISTRY
    REG_SYNTH --> REGISTRY
    REGISTRY --> METADATA
    
    OPERATIONS --> XML_GEN
    REGISTRY --> XML_GEN
    XML_GEN --> TEMP_FILES
    TEMP_FILES --> ENV_CONFIG
```

**Sources:** [msccl/autosynth/registry.py:65-99](), [examples/mscclang/allgather_allpairs.py:15-26](), [examples/mscclang/allreduce_a100_ncv4.py:14-38]()

### Direct MSCCLang Programming

Direct programming involves writing algorithms using the MSCCLang domain-specific language within a `MSCCLProgram` context manager. This approach provides full control over algorithm implementation details.

| Aspect | Description | Code Entity |
|--------|-------------|-------------|
| Context Manager | Program definition wrapper | `MSCCLProgram` |
| Data References | Memory chunk manipulation | `chunk()` function |
| Operations | Data movement and reduction | `copy()`, `reduce()` methods |
| Output Generation | Algorithm compilation | `XML()`, `Check()` functions |

### Synthesis Plan Registration

Synthesis plans enable automated algorithm generation by registering functions that can produce algorithms for different machine configurations and data sizes.

| Decorator | Purpose | Target Function |
|-----------|---------|-----------------|
| `@register_msccl_program` | Register complete MSCCLang implementations | Algorithm functions |
| `@register_synthesis_plan` | Register automated synthesis functions | Generation functions |

**Sources:** [msccl/autosynth/registry.py:49-62](), [msccl/autosynth/registry.py:65-99]()

## Development Workflow

The typical algorithm development workflow follows a structured pattern from initial implementation to integration with the AutoSynth system.

### Development Process Flow

```mermaid
flowchart TD
    subgraph "Development Phase"
        IDENTIFY["Identify Algorithm<br/>Requirements"]
        CHOOSE["Choose Development<br/>Method"]
        IMPLEMENT["Implement Algorithm<br/>MSCCLang or Synthesis"]
    end
    
    subgraph "Implementation Details"
        TOPOLOGY_DEF["Define Topology<br/>fully_connected(), custom"]
        COLLECTIVE_DEF["Define Collective<br/>AllReduce, AllGather, etc."]
        ALGORITHM_LOGIC["Implement Logic<br/>chunk(), copy(), reduce()"]
        PARAMETERS["Set Parameters<br/>instances, protocol, chunk_factor"]
    end
    
    subgraph "Registration Process"
        DECORATOR["Apply Decorator<br/>@register_msccl_program"]
        METADATA_SET["Set Metadata<br/>machines, sizes, protocol"]
        PRIORITY["Set Priority<br/>Algorithm selection order"]
    end
    
    subgraph "Integration"
        REGISTRY_ADD["Add to Registry<br/>synthesis_plans"]
        AUTOSYNTH["AutoSynth Selection<br/>Automatic algorithm choice"]
        NCCL_DEPLOY["NCCL Deployment<br/>XML generation"]
    end
    
    IDENTIFY --> CHOOSE
    CHOOSE --> IMPLEMENT
    
    IMPLEMENT --> TOPOLOGY_DEF
    TOPOLOGY_DEF --> COLLECTIVE_DEF
    COLLECTIVE_DEF --> ALGORITHM_LOGIC
    ALGORITHM_LOGIC --> PARAMETERS
    
    PARAMETERS --> DECORATOR
    DECORATOR --> METADATA_SET
    METADATA_SET --> PRIORITY
    
    PRIORITY --> REGISTRY_ADD
    REGISTRY_ADD --> AUTOSYNTH
    AUTOSYNTH --> NCCL_DEPLOY
```

**Sources:** [msccl/autosynth/ndv4_plans.py:12-51](), [examples/mscclang/allgather_allpairs.py:10-27]()

## Registration Mechanisms

The registration system provides a unified interface for integrating algorithms into the MSCCL-tools ecosystem, enabling automatic algorithm selection based on runtime requirements.

### Registry Architecture

```mermaid
graph TB
    subgraph "Decorator Functions"
        REG_MSCCL["register_msccl_program()<br/>Complete algorithm registration"]
        REG_SYNTH["register_synthesis_plan()<br/>Synthesis function registration"]
        REG_EF["register_ef_file()<br/>External file registration"]
    end
    
    subgraph "Registry Storage"
        SYNTHESIS_PLANS["synthesis_plans<br/>defaultdict(list)"]
        ENTRY_TUPLE["Entry Tuple<br/>(desc, fun, machines, sizes, protocol, priority)"]
        KEY_STRUCTURE["Key Structure<br/>(collective, machine_type)"]
    end
    
    subgraph "Metadata Processing"
        SIZE_PARSING["Size Parsing<br/>humanfriendly.parse_size()"]
        MACHINE_FILTER["Machine Filter<br/>lambda functions"]
        PROTOCOL_SPEC["Protocol Specification<br/>Simple, LL, LL128"]
        PRIORITY_ORDER["Priority Ordering<br/>Selection precedence"]
    end
    
    subgraph "Runtime Integration"
        TEMP_FILE_GEN["Temporary File Generation<br/>tempfile.mkstemp()"]
        XML_OUTPUT["XML Output<br/>NCCL-compatible format"]
        CLEANUP["Cleanup Registration<br/>atexit.register()"]
    end
    
    REG_MSCCL --> SYNTHESIS_PLANS
    REG_SYNTH --> SYNTHESIS_PLANS
    REG_EF --> SYNTHESIS_PLANS
    
    SYNTHESIS_PLANS --> ENTRY_TUPLE
    SYNTHESIS_PLANS --> KEY_STRUCTURE
    
    ENTRY_TUPLE --> SIZE_PARSING
    ENTRY_TUPLE --> MACHINE_FILTER
    ENTRY_TUPLE --> PROTOCOL_SPEC
    ENTRY_TUPLE --> PRIORITY_ORDER
    
    REG_MSCCL --> TEMP_FILE_GEN
    TEMP_FILE_GEN --> XML_OUTPUT
    XML_OUTPUT --> CLEANUP
```

**Sources:** [msccl/autosynth/registry.py:18-40](), [msccl/autosynth/registry.py:65-99]()

### Parameter Specifications

Algorithm registration requires specific metadata to enable proper selection by the AutoSynth engine:

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `collective` | string | Operation type | `'allreduce'`, `'allgather'` |
| `machine_type` | string/list | Hardware target | `'ndv4'`, `['ndv2', 'ndv4']` |
| `machines` | lambda | Node count filter | `lambda x: x == 8` |
| `sizes` | tuple | Data size range | `('1MB', '32MB')` |
| `protocol` | string | NCCL protocol | `'Simple'`, `'LL'`, `'LL128'` |
| `priority` | int | Selection precedence | `0` (default), higher values = higher priority |

### Size Range Processing

The registry system automatically processes size specifications using `humanfriendly.parse_size()` to convert human-readable formats into byte values for comparison:

- String formats: `'1KB'`, `'1MB'`, `'1GB'`
- Numeric values: Direct byte counts
- Open ranges: `None` for upper bound means infinity
- Default range: `(0, math.inf)` when `sizes=None`

**Sources:** [msccl/autosynth/registry.py:22-32]()

## Integration Points

Algorithm development connects with multiple system components to provide seamless integration with the broader MSCCL-tools ecosystem.

### System Integration Flow

```mermaid
sequenceDiagram
    participant DEV as "Algorithm Developer"
    participant REG as "Registry System"
    participant AUTOSYNTH as "AutoSynth Engine"
    participant TEMP as "Temporary Files"
    participant NCCL as "NCCL Runtime"
    
    DEV->>REG: "@register_msccl_program decorator"
    REG->>REG: "_register_ef_provider()"
    REG->>REG: "synthesis_plans[(collective, machine_type)].append()"
    
    Note over AUTOSYNTH: Runtime algorithm selection
    AUTOSYNTH->>REG: "Query plans for requirements"
    REG->>AUTOSYNTH: "Return matching plan functions"
    AUTOSYNTH->>REG: "Execute selected plan.function()"
    
    REG->>TEMP: "Create temporary XML file"
    REG->>TEMP: "tempfile.mkstemp()"
    REG->>TEMP: "Write algorithm XML content"
    TEMP->>AUTOSYNTH: "Return XML file path"
    
    AUTOSYNTH->>NCCL: "Set MSCCL_CONFIG environment"
    AUTOSYNTH->>NCCL: "Configure NCCL_ALGO settings"
```

**Sources:** [msccl/autosynth/registry.py:84-94](), [msccl/autosynth/registry.py:34-39]()

The algorithm development process seamlessly integrates with the AutoSynth engine through the registry system, enabling automatic algorithm selection and deployment without requiring manual intervention from end users. This design separates algorithm implementation concerns from deployment logistics, allowing developers to focus on optimization while the system handles integration complexities.

---

# Page: Writing Algorithms with MSCCLang

# Writing Algorithms with MSCCLang

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mscclang/allgather_a100_pcie.py](examples/mscclang/allgather_a100_pcie.py)
- [examples/mscclang/allgather_allpairs.py](examples/mscclang/allgather_allpairs.py)
- [examples/mscclang/allgather_recursive_doubling.py](examples/mscclang/allgather_recursive_doubling.py)
- [examples/mscclang/allreduce_a100_ncv4.py](examples/mscclang/allreduce_a100_ncv4.py)
- [examples/mscclang/allreduce_a100_ncv4_v2.py](examples/mscclang/allreduce_a100_ncv4_v2.py)
- [examples/mscclang/allreduce_a100_pcie_hierarchical.py](examples/mscclang/allreduce_a100_pcie_hierarchical.py)
- [msccl/language/__init__.py](msccl/language/__init__.py)

</details>



This page provides a step-by-step tutorial for creating collective communication algorithms using the MSCCLang domain-specific language. MSCCLang allows developers to express high-level collective operations that are automatically compiled to optimized GPU implementations.

For information about registering these algorithms with the synthesis system, see [Registering Custom Synthesis Plans](#4.2). For hardware-specific optimizations and machine type considerations, see [Hardware-Specific Implementations](#4.3).

## Overview of MSCCLang Programming Model

MSCCLang is built around the `MSCCLProgram` context manager, which provides a structured environment for defining collective communication patterns. The language operates on chunks of data that can be copied between ranks or reduced together.

### MSCCLProgram Architecture

```mermaid
graph TB
    subgraph "User Algorithm Definition"
        USER["Algorithm Function<br/>def allgather_example(...)"]
        CONTEXT["MSCCLProgram Context<br/>with MSCCLProgram(...)"]
    end
    
    subgraph "Core MSCCLang API"
        CHUNK["chunk(rank, buffer, index)<br/>Creates Ref objects"]
        REF["Ref.copy(dst, buffer, index)<br/>Data movement operations"]
        REDUCE["Ref.reduce(other_ref)<br/>Data aggregation operations"]
    end
    
    subgraph "Program Components"
        TOPO["Topology<br/>fully_connected(), dgx1()"]
        COLLECTIVE["Collective Type<br/>AllReduce(), AllGather()"]
        BUFFERS["Buffer Types<br/>Buffer.input, Buffer.output, 'scratch'"]
    end
    
    subgraph "Compilation Pipeline"
        INSTRDAG["InstructionDAG<br/>Internal representation"]
        XML_OUT["XML()<br/>Generate MSCCL-IR"]
        CHECK_OUT["Check()<br/>Validate algorithm"]
    end
    
    USER --> CONTEXT
    CONTEXT --> CHUNK
    CHUNK --> REF
    REF --> REDUCE
    
    CONTEXT --> TOPO
    CONTEXT --> COLLECTIVE
    CONTEXT --> BUFFERS
    
    CONTEXT --> INSTRDAG
    INSTRDAG --> XML_OUT
    INSTRDAG --> CHECK_OUT
```

Sources: [msccl/language/__init__.py:23-129](), [examples/mscclang/allgather_allpairs.py:15-26]()

## Basic Algorithm Structure

Every MSCCLang algorithm follows this fundamental pattern:

```python
def algorithm_name(gpus, instances, protocol):
    # Define topology and collective
    topology = fully_connected(gpus)
    collective = AllGather(gpus, chunks_per_loop, inplace)
    
    # Create MSCCLProgram context
    with MSCCLProgram(name, topology, collective, instances, protocol=protocol):
        # Algorithm implementation goes here
        # Use chunk(), copy(), reduce() operations
        
        XML()    # Generate output
        Check()  # Validate correctness
```

### MSCCLProgram Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `name` | Algorithm identifier | `"allgather_allpairs"` |
| `topology` | Network connectivity | `fully_connected(8)` |
| `collective` | Operation type | `AllGather(8, 1, True)` |
| `instances` | Parallel instances | `1`, `2` |
| `protocol` | NCCL protocol | `'Simple'`, `'LL'`, `'LL128'` |
| `threadblock_policy` | GPU resource management | `ThreadblockPolicy.auto`, `ThreadblockPolicy.manual` |

Sources: [msccl/language/__init__.py:24-40](), [examples/mscclang/allgather_allpairs.py:10-16]()

## Working with Chunks and References

### Chunk Reference System

```mermaid
graph LR
    subgraph "Data Organization"
        INPUT["Buffer.input<br/>Initial data"]
        OUTPUT["Buffer.output<br/>Final results"]
        SCRATCH["'scratch'<br/>Temporary storage"]
    end
    
    subgraph "Chunk Operations"
        CHUNK_FUNC["chunk(rank, buffer, index, size)<br/>Creates Ref object"]
        REF_OBJ["Ref Object<br/>rank, buffer, index, size"]
    end
    
    subgraph "Data Movement"
        COPY_OP["ref.copy(dst, buffer, index)<br/>Send data to destination"]
        REDUCE_OP["ref.reduce(other_ref)<br/>Combine with other data"]
    end
    
    INPUT --> CHUNK_FUNC
    OUTPUT --> CHUNK_FUNC
    SCRATCH --> CHUNK_FUNC
    
    CHUNK_FUNC --> REF_OBJ
    REF_OBJ --> COPY_OP
    REF_OBJ --> REDUCE_OP
```

Sources: [msccl/language/__init__.py:144-147](), [msccl/language/__init__.py:159-270]()

The `chunk()` function creates `Ref` objects that represent data segments:

```python
# Create reference to data chunk
c = chunk(rank=0, buffer=Buffer.input, index=0, size=1)

# Copy to another rank's buffer
c.copy(dst=1, buffer=Buffer.output, index=0)

# Reduce with another chunk
c.reduce(chunk(rank=1, Buffer.input, 0))
```

### Buffer Types and Usage

- **`Buffer.input`**: Source data for collective operations
- **`Buffer.output`**: Destination for final results  
- **`'scratch'`**: Temporary storage for intermediate values

## Copy and Reduce Operations

### Copy Operation Details

The `copy()` method moves data between ranks with optional threading and channel control:

```python
ref.copy(dst, buffer=None, index=-1, sendtb=-1, recvtb=-1, ch=-1)
```

| Parameter | Purpose | Default Behavior |
|-----------|---------|------------------|
| `dst` | Destination rank | Required |
| `buffer` | Target buffer | Same as source if None |
| `index` | Target index | Same as source if -1 |
| `sendtb` | Send threadblock ID | Auto-assigned |
| `recvtb` | Receive threadblock ID | Auto-assigned |
| `ch` | Communication channel | Auto-assigned |

### Reduce Operation Details

The `reduce()` method combines data from two sources:

```python
dst_ref.reduce(src_ref, sendtb=-1, recvtb=-1, ch=-1)
```

The result is stored in the destination reference (`dst_ref`).

Sources: [msccl/language/__init__.py:194-230](), [msccl/language/__init__.py:233-254]()

## Complete AllGather Example

Here's a step-by-step breakdown of the allpairs AllGather algorithm:

```python
def allgather_allpairs(gpus, instances, protocol):
    size = gpus
    topology = fully_connected(gpus)
    collective = AllGather(size, 1, True)

    with MSCCLProgram("allgather_allpairs", topology, collective, instances,
         protocol=protocol, threadblock_policy=ThreadblockPolicy.manual):
        
        # Each rank sends its chunk to all other ranks
        for r1 in range(gpus):
            for r2 in range(gpus):
                if r1 != r2:
                    c = chunk(r1, Buffer.input, 0, 1)
                    c.copy(r2, Buffer.input, 0, sendtb=r2, recvtb=r1)
        
        XML()
        Check()
```

### Algorithm Flow Visualization

```mermaid
sequenceDiagram
    participant R0 as "Rank 0"
    participant R1 as "Rank 1" 
    participant R2 as "Rank 2"
    participant R3 as "Rank 3"
    
    Note over R0,R3: "AllGather Allpairs Pattern"
    
    R0->>R1: "chunk(0, input, 0).copy(1, input, 0)"
    R0->>R2: "chunk(0, input, 0).copy(2, input, 0)"
    R0->>R3: "chunk(0, input, 0).copy(3, input, 0)"
    
    R1->>R0: "chunk(1, input, 0).copy(0, input, 0)"
    R1->>R2: "chunk(1, input, 0).copy(2, input, 0)"
    R1->>R3: "chunk(1, input, 0).copy(3, input, 0)"
    
    R2->>R0: "chunk(2, input, 0).copy(0, input, 0)"
    R2->>R1: "chunk(2, input, 0).copy(1, input, 0)"
    R2->>R3: "chunk(2, input, 0).copy(3, input, 0)"
    
    R3->>R0: "chunk(3, input, 0).copy(0, input, 0)"
    R3->>R1: "chunk(3, input, 0).copy(1, input, 0)"
    R3->>R2: "chunk(3, input, 0).copy(2, input, 0)"
```

Sources: [examples/mscclang/allgather_allpairs.py:18-24]()

## Complete AllReduce Example

AllReduce requires both reduction and broadcast phases:

```python
def allreduce_ncv4(gpus, instances, protocol):
    size = gpus
    chunksperloop = 2
    topology = fully_connected(size)
    collective = AllReduce(size, chunksperloop, True)
    
    with MSCCLProgram("allreduce_ncv4", topology, collective, instances, 
        protocol=protocol, threadblock_policy=ThreadblockPolicy.manual):
        
        for chnk in range(chunksperloop):
            # Reduction phase - reduce across pairs
            for r in range(size):
                if ((r % 2) == chnk):
                    c = chunk(r, Buffer.input, chnk)
                    c.reduce(chunk(r + 1 - 2 * chnk, Buffer.input, chnk))
            
            # Exchange with distant ranks
            for r in range(size):
                if ((r % 2) == chnk):
                    c = chunk(r, Buffer.input, chnk)
                    c.copy((r+2) % size, 'scratch', chnk)
            
            # Reduce with distant data
            for r in range(size):
                if ((r % 2) == chnk):
                    c = chunk(r, Buffer.input, chnk)
                    c.reduce(chunk(r, 'scratch', chnk))
            
            # Broadcast back to pairs
            for r in range(size):
                if ((r % 2) == chnk):
                    c = chunk(r, Buffer.input, chnk)
                    c.copy(r + 1 - 2 * chnk, Buffer.input, chnk)

        XML()
        Check()
```

Sources: [examples/mscclang/allreduce_a100_ncv4.py:16-35]()

## Advanced Patterns

### Hierarchical Algorithms

For complex topologies, algorithms can be structured hierarchically:

```python
# Reduce-scatter within groups
for group in groups:
    allpairs_reduce_scatter(group, chunk_size, offset)

# All-gather across groups  
for group in groups:
    allpairs_all_gather(group, chunk_size, offset)
```

### Recursive Patterns

Recursive doubling provides logarithmic complexity:

```python
count = 1
while count < size:
    for rank in range(size):
        peer = rank ^ count  # XOR for recursive pairing
        chunk(rank, Buffer.output, index, count).copy(peer, Buffer.output, index)
    count *= 2
```

### Manual Threading Control

For performance optimization, threadblocks can be manually assigned:

```python
c.copy(dst, buffer, index, sendtb=thread_id, recvtb=thread_id, ch=channel_id)
```

Sources: [examples/mscclang/allreduce_a100_pcie_hierarchical.py:6-35](), [examples/mscclang/allgather_recursive_doubling.py:14-21](), [examples/mscclang/allreduce_a100_ncv4.py:20-35]()

## Validation and Output

Every algorithm must call `XML()` and `Check()`:

- **`XML()`**: Generates MSCCL-IR representation for runtime execution
- **`Check()`**: Validates algorithm correctness and completeness

The validation system ensures all expected data is present in output buffers and that the collective semantics are preserved.

Sources: [msccl/language/__init__.py:152-156](), [msccl/language/__init__.py:103-104]()

---

# Page: Registering Custom Synthesis Plans

# Registering Custom Synthesis Plans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/requirements_sccl_init.txt](examples/requirements_sccl_init.txt)
- [examples/sccl_init.py](examples/sccl_init.py)
- [msccl/autosynth/ndv4_plans.py](msccl/autosynth/ndv4_plans.py)
- [msccl/autosynth/registry.py](msccl/autosynth/registry.py)

</details>



This document explains how to register custom synthesis plans with the MSCCL-tools registry system. Synthesis plans define collective communication algorithms that can be automatically selected and executed by the AutoSynth engine based on hardware configuration, problem size, and other parameters.

This page covers the registration mechanisms and metadata specification for synthesis plans. For information about writing MSCCLang algorithms that can be registered as synthesis plans, see [Writing Algorithms with MSCCLang](#4.1). For details about how the AutoSynth engine selects and executes registered plans, see [msccl.init() and AutoSynth Engine](#3.1).

## Registry System Overview

The synthesis plans registry is implemented as a centralized lookup system that maps collective operation requirements to algorithm implementations. The registry uses a `defaultdict(list)` structure keyed by `(collective, machine_type)` tuples, where each entry contains plan metadata and execution functions.

### Registry Data Structure

```mermaid
graph TD
    subgraph "synthesis_plans Registry"
        REGISTRY["synthesis_plans: defaultdict(list)"]
        KEY1["('allreduce', 'ndv4')"]
        KEY2["('alltoall', 'ndv4')"]
        KEY3["('allgather', 'custom')"]
    end
    
    subgraph "Plan Entries"
        ENTRY1["(desc, function, machines, sizes, protocol, priority)"]
        ENTRY2["(desc, function, machines, sizes, protocol, priority)"]
        ENTRY3["(desc, function, machines, sizes, protocol, priority)"]
    end
    
    subgraph "Plan Functions"
        FUNC1["wrapped_synthesis_function()"]
        FUNC2["wrapped_msccl_program()"]
        FUNC3["xml_file_provider()"]
    end
    
    REGISTRY --> KEY1
    REGISTRY --> KEY2
    REGISTRY --> KEY3
    
    KEY1 --> ENTRY1
    KEY1 --> ENTRY2
    KEY2 --> ENTRY3
    
    ENTRY1 --> FUNC1
    ENTRY2 --> FUNC2
    ENTRY3 --> FUNC3
```

Sources: [msccl/autosynth/registry.py:16-18]()

## Registration Decorators

MSCCL-tools provides two primary decorators for registering synthesis plans, each serving different use cases and algorithm implementation approaches.

### @register_synthesis_plan

The `@register_synthesis_plan` decorator is used to register functions that directly return algorithm XML content as strings. This approach is suitable for pre-computed algorithms or algorithms generated by external tools.

```mermaid
sequenceDiagram
    participant USER as "User Function"
    participant DECORATOR as "@register_synthesis_plan"
    participant REGISTRY as "synthesis_plans Registry"
    participant WRAPPER as "Wrapped Function"
    participant TEMPFILE as "Temporary File"
    
    USER->>DECORATOR: "Apply decorator with metadata"
    DECORATOR->>WRAPPER: "Create wrapped function"
    DECORATOR->>REGISTRY: "_register_ef_provider(desc, wrapped, ...)"
    
    note over WRAPPER: "Function is stored, not executed"
    
    WRAPPER->>USER: "Call original function(machines)"
    USER->>WRAPPER: "Return XML string"
    WRAPPER->>TEMPFILE: "Write XML to temporary file"
    WRAPPER->>WRAPPER: "Register cleanup with atexit"
    WRAPPER->>DECORATOR: "Return file path"
```

#### Usage Example

Here's how to register a custom synthesis plan that returns XML directly:

```python
@register_synthesis_plan(msccl.Collective.alltoall, 'ndv9000', 
                        lambda m: m == 1, ('1MB', None))
def alltoall_9000(machines):
    return """<algo name="a2andv9000" nchunksperloop="2" nchannels="1" inplace="0" ngpus="2" proto="Simple">
    ...
    </algo>"""
```

Sources: [examples/sccl_init.py:36-42](), [msccl/autosynth/registry.py:49-62]()

### @register_msccl_program

The `@register_msccl_program` decorator is used to register MSCCLang programs that are compiled to XML at runtime. This approach provides more flexibility and allows for parameterized algorithm generation.

```mermaid
graph TD
    subgraph "MSCCLProgram Registration Flow"
        DECORATOR["@register_msccl_program"]
        METADATA["Plan Metadata<br/>topology, collective, machine_type<br/>sizes, protocol, priority"]
        WRAPPER["Wrapped Function"]
    end
    
    subgraph "Runtime Execution"
        TOPOLOGY["Create distributed_topology(local_topology, machines)"]
        COLLECTIVE["Create Collective Object<br/>AllReduce, AllGather, AllToAll"]
        PROGRAM["MSCCLProgram(name, topology, collective_obj, ...)"]
        CONTEXT["Execute with prog context"]
        CHECK["prog.check()"]
        XML["prog.generate_xml()"]
        TEMPFILE["Write to temporary file"]
    end
    
    DECORATOR --> METADATA
    DECORATOR --> WRAPPER
    WRAPPER --> TOPOLOGY
    TOPOLOGY --> COLLECTIVE
    COLLECTIVE --> PROGRAM
    PROGRAM --> CONTEXT
    CONTEXT --> CHECK
    CHECK --> XML
    XML --> TEMPFILE
```

#### NDv4 Plans Example

The NDv4 plans demonstrate comprehensive usage of `@register_msccl_program` with different configurations:

| Plan Function | Collective | Size Range | Protocol | Instances | Description |
|---------------|------------|------------|----------|-----------|-------------|
| `ndv4_allpairs_allreduce_config1` | allreduce | 512B-82944B | LL | 2 | Small message allpairs |
| `ndv4_ring_allreduce_config1` | allreduce | 458752B-2129920B | LL | 8 | Medium message ring |
| `ndv4_alltoall_hierarchical_config1` | alltoall | 1MB-32MB | LL128 | default | Multi-node hierarchical |

Sources: [msccl/autosynth/ndv4_plans.py:14-48](), [msccl/autosynth/registry.py:65-99]()

## Plan Metadata Specification

Each synthesis plan registration includes metadata that determines when and how the plan should be selected by the AutoSynth engine.

### Core Parameters

```mermaid
graph LR
    subgraph "Required Parameters"
        COLLECTIVE["collective<br/>'allreduce', 'allgather', 'alltoall'"]
        MACHINE_TYPE["machine_type<br/>'ndv4', 'ndv2', 'custom'"]
    end
    
    subgraph "Filtering Parameters"
        MACHINES["machines: function<br/>lambda x: x == 1<br/>lambda x: x in [8,16,32]"]
        SIZES["sizes: tuple<br/>('1MB', '32MB')<br/>(0, None)"]
        PROTOCOL["protocol<br/>'Simple', 'LL', 'LL128'"]
    end
    
    subgraph "Execution Parameters"
        PRIORITY["priority: int<br/>Higher values preferred"]
        CHUNK_FACTOR["chunk_factor: int<br/>Memory chunking"]
        INSTANCES["instances: int<br/>Parallel execution"]
    end
    
    COLLECTIVE --> MACHINES
    MACHINE_TYPE --> MACHINES
    MACHINES --> SIZES
    SIZES --> PROTOCOL
    PROTOCOL --> PRIORITY
    PRIORITY --> CHUNK_FACTOR
    CHUNK_FACTOR --> INSTANCES
```

### Size Range Processing

Size ranges are processed through the `_register_ef_provider` function which normalizes string representations to byte values:

- String sizes like `'1MB'`, `'512B'` are parsed using `humanfriendly.parse_size()`
- `None` upper bounds are converted to `math.inf`
- Tuples are normalized to `(lower_bytes, upper_bytes)` format

Sources: [msccl/autosynth/registry.py:21-39]()

### Machine Count Filtering

The `machines` parameter accepts a lambda function that determines which machine counts this plan supports:

- `lambda x: x == 1` - Single machine only
- `lambda x: x == 8 or x == 16 or x == 32 or x == 64` - Specific machine counts
- `lambda x: True` - All machine counts (default)

Sources: [msccl/autosynth/ndv4_plans.py:15,20,34,38]()

## Advanced Registration Patterns

### Multiple Size Ranges

Plans can be registered multiple times with different size ranges and protocols to provide optimal algorithms for different problem sizes:

```python
register_synthesis_plan(msccl.Collective.alltoall, 'ndv9000', 
                        lambda m: m == 1, (0, '1KB'), protocol='LL')(alltoall_9000)
register_synthesis_plan(msccl.Collective.alltoall, 'ndv9000', 
                        lambda m: m == 1, ('1KB', '1MB'), protocol='LL128')(alltoall_9000)
```

Sources: [examples/sccl_init.py:51-52]()

### Hardware-Specific Plan Libraries

Complex hardware configurations can organize plans into dedicated modules with registration functions:

```mermaid
graph TD
    subgraph "Plan Organization"
        MODULE["ndv4_plans.py"]
        REGISTER_FUNC["register_ndv4_plans()"]
        PLANS["Multiple @register_msccl_program decorators"]
    end
    
    subgraph "Plan Categories"
        ALLREDUCE["AllReduce Plans<br/>allpairs, ring algorithms"]
        ALLTOALL["AllToAll Plans<br/>hierarchical, three_step"]
    end
    
    subgraph "Configuration Matrix"
        SIZE_CONFIGS["Size-specific configurations"]
        PROTOCOL_CONFIGS["Protocol-specific optimizations"]
        INSTANCE_CONFIGS["Instance count tuning"]
    end
    
    MODULE --> REGISTER_FUNC
    REGISTER_FUNC --> PLANS
    PLANS --> ALLREDUCE
    PLANS --> ALLTOALL
    ALLREDUCE --> SIZE_CONFIGS
    ALLTOALL --> PROTOCOL_CONFIGS
    SIZE_CONFIGS --> INSTANCE_CONFIGS
```

Sources: [msccl/autosynth/ndv4_plans.py:12-50]()

## Integration with AutoSynth Engine

Registered synthesis plans are automatically available to the AutoSynth engine through the registry lookup mechanism. The engine queries plans by `(collective, machine_type)` keys and applies metadata filters to select appropriate algorithms.

The registration system supports:

- **Lazy execution**: Plan functions are stored but not executed until needed
- **Temporary file management**: Generated XML files are automatically cleaned up via `atexit` handlers
- **Priority-based selection**: Higher priority plans are preferred when multiple plans match
- **Protocol compatibility**: Plans can specify required NCCL protocols

Sources: [msccl/autosynth/registry.py:53-57,90-94]()

---

# Page: Hardware-Specific Implementations

# Hardware-Specific Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/send.py](examples/send.py)
- [msccl/autosynth/__init__.py](msccl/autosynth/__init__.py)
- [msccl/autosynth/ndv4_plans.py](msccl/autosynth/ndv4_plans.py)
- [msccl/autosynth/registry.py](msccl/autosynth/registry.py)
- [msccl/topologies/nvidia.py](msccl/topologies/nvidia.py)

</details>



This document covers how MSCCL-tools provides hardware-specific optimizations for different GPU cluster configurations, primarily focusing on Azure NDv2 and NDv4 instances. The system automatically detects hardware topology and selects appropriate collective communication algorithms optimized for specific machine types and interconnect patterns.

For general algorithm development concepts, see [Algorithm Development](#4). For the overall synthesis registry system, see [Synthesis Plans Registry](#3.3).

## Machine Type Detection and Auto-Discovery

MSCCL-tools includes an automatic hardware detection system that analyzes the NVLink topology to determine the machine type. This enables users to specify `'auto'` as the machine type in `msccl.init()` calls.

### Detection Flow

```mermaid
flowchart TD
    A["msccl.init(machine_type='auto')"] --> B["nvlink_only()"]
    B --> C["nvidia-smi topo -m"]
    C --> D["_parse_nvidia_smi_topo()"]
    D --> E["find_isomorphisms()"]
    E --> F{Check isomorphisms}
    F -->|4 isomorphisms| G["machine_type = 'ndv2'"]
    F -->|DGX A100 pattern| H["machine_type = 'ndv4'"]
    F -->|Unknown pattern| I["Fall back to NCCL"]
    G --> J["Select NDv2 plans"]
    H --> K["Select NDv4 plans"]
```

**Diagram: Hardware Detection Flow**

The detection process analyzes the NVLink connectivity matrix obtained from `nvidia-smi topo -m` and compares it against known topology patterns. For NDv2 instances, the system looks for exactly 4 isomorphisms to the DGX1 topology pattern, while NDv4 instances match the DGX A100 topology.

Sources: [msccl/autosynth/__init__.py:36-48](), [msccl/topologies/nvidia.py:50-82]()

### Topology Analysis

The `nvlink_only()` function parses the output of `nvidia-smi topo -m` to extract NVLink connectivity information:

```mermaid
graph LR
    A["nvidia-smi topo -m"] --> B["_get_nvidia_smi_topo()"]
    B --> C["_parse_nvidia_smi_topo()"]
    C --> D["Extract NVLink matrix"]
    D --> E["Topology('NVLinkOnly', links)"]
    E --> F["find_isomorphisms()"]
```

**Diagram: NVLink Topology Parsing**

The parser extracts numerical NVLink connection counts between GPUs, ignoring other connection types like PCIe and network interfaces.

Sources: [msccl/topologies/nvidia.py:50-82]()

## Hardware-Specific Plan Registration

Each hardware type has its own plan registration module that defines optimized collective communication algorithms. Plans are registered using decorators that specify machine types, collective operations, size ranges, and protocols.

### Plan Registration Architecture

```mermaid
graph TB
    subgraph "Plan Registration System"
        A["register_ndv2_plans()"] --> B["synthesis_plans registry"]
        C["register_ndv4_plans()"] --> B
        D["Custom plans"] --> B
    end
    
    subgraph "Registry Structure"
        B --> E["(collective, machine_type) keys"]
        E --> F["List of plan tuples"]
        F --> G["(desc, function, machines, sizes, protocol, priority)"]
    end
    
    subgraph "Plan Execution"
        H["_select_plans()"] --> I["Filter by machine count"]
        I --> J["Filter by size range"]
        J --> K["Sort by priority"]
        K --> L["Execute highest priority plan"]
    end
    
    B --> H
```

**Diagram: Plan Registration and Selection Architecture**

Plans are stored in the `synthesis_plans` defaultdict with keys of `(collective, machine_type)` tuples. Each entry contains metadata including size ranges, protocols, and priority levels for conflict resolution.

Sources: [msccl/autosynth/registry.py:16-40](), [msccl/autosynth/__init__.py:18-21]()

### Decorator-Based Registration

The system provides two main decorators for registering hardware-specific plans:

| Decorator | Purpose | Usage |
|-----------|---------|-------|
| `@register_synthesis_plan` | Auto-synthesis algorithms | Dynamic algorithm generation |
| `@register_msccl_program` | Pre-defined MSCCLang programs | Hand-optimized algorithms |

Sources: [msccl/autosynth/registry.py:49-99]()

## NDv4 Implementation Details

NDv4 plans target Azure NDv4 instances with DGX A100 topology. The implementation includes multiple algorithm variants optimized for different data sizes and machine counts.

### NDv4 Algorithm Variants

```mermaid
graph TD
    subgraph "NDv4 AllReduce Plans"
        A["ndv4_allpairs_allreduce"] --> B["Small sizes: 512B-458KB"]
        A --> C["Different instance counts: 2,4,8"]
        A --> D["LL protocol optimization"]
    end
    
    subgraph "NDv4 Ring AllReduce Plans"  
        E["ndv4_ring_allreduce"] --> F["Medium sizes: 458KB-22MB"]
        E --> G["4 channels, chunk_factor=8"]
        E --> H["LL/LL128 protocols"]
    end
    
    subgraph "NDv4 AllToAll Plans"
        I["ndv4_alltoall_hierarchical"] --> J["8-64 machines, 1MB-32MB"]
        I --> K["LL128 protocol"]
        L["ndv4_alltoall_three_step"] --> M["64 machines, 32MB+"]
        L --> N["Simple protocol"]
    end
```

**Diagram: NDv4 Algorithm Portfolio**

The NDv4 implementation provides optimized algorithms for different scenarios:
- **AllPairs AllReduce**: Optimized for single-node, small data sizes
- **Ring AllReduce**: Scalable for larger data sizes with configurable channels
- **Hierarchical AllToAll**: Multi-node optimization for medium data sizes
- **Three-Step AllToAll**: Specialized for large-scale (64 nodes) deployments

Sources: [msccl/autosynth/ndv4_plans.py:12-51]()

### NDv4 Environment Configuration

NDv4 instances require specific environment variable configuration for optimal performance:

```mermaid
graph LR
    A["NDv4 Detection"] --> B["NCCL_IB_PCI_RELAXED_ORDERING=1"]
    A --> C["NCCL_TOPO_FILE=/opt/msft/topo.xml"]
    A --> D["CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7"]
    A --> E["NCCL_IB_AR_THRESHOLD=0"]
    
    E --> F["Only for AllToAll + 8+ machines"]
```

**Diagram: NDv4 Environment Setup**

These settings optimize InfiniBand performance and ensure consistent GPU ordering across the cluster.

Sources: [msccl/autosynth/__init__.py:106-114]()

## NDv2 Implementation and Special Considerations

NDv2 instances present unique challenges due to inconsistent PCIe device ordering and the need for topology automorphism resolution.

### NDv2 Device Ordering Problem

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Init as "msccl.init()"
    participant Perm as "ndv2_perm()"
    participant Inspector as "inspector-topo"
    participant Lock as "Lock File"
    
    App->>Init: machine_type='ndv2'
    Init->>Perm: Get device permutation
    Perm->>Lock: Check existing permutation
    alt No existing permutation
        Perm->>Inspector: Run topology detection
        Inspector->>Perm: GPU-NIC placement info
        Perm->>Perm: Select isomorphism
        Perm->>Lock: Write permutation
    end
    Lock->>Perm: Return device order
    Perm->>Init: Device permutation
```

**Diagram: NDv2 Device Ordering Resolution**

NDv2 machines require special handling because Azure doesn't expose the true PCIe topology, and device assignment is inconsistent across VMs. The system uses `inspector-topo` to detect the actual GPU-NIC placement and selects an appropriate topology isomorphism.

Sources: [msccl/autosynth/__init__.py:184-240](), [README.md:111-118]()

### NDv2 Launcher Script

The `msccl_ndv2_launcher.sh` script provides a wrapper that ensures consistent device ordering before running applications. It relies on the lock file mechanism created by `ndv2_perm()` to maintain device ordering consistency across processes.

Sources: [README.md:115-118]()

## Plan Selection and Execution

The plan selection algorithm processes multiple overlapping plans and selects the best option for each data size range.

### Selection Algorithm

```mermaid
graph TD
    A["User requests (collective, sizes)"] --> B["Query synthesis_plans[(collective, machine_type)]"]
    B --> C["Filter by machine count"]
    C --> D["Create size intervals"]
    D --> E["For each interval"]
    E --> F["Sort candidates by priority"]
    F --> G["Select highest priority plan"]
    G --> H["Execute plan function"]
    H --> I["Generate XML algorithm"]
    I --> J["Configure MSCCL_CONFIG"]
```

**Diagram: Plan Selection and Execution Flow**

The selection process handles overlapping size ranges by creating non-overlapping intervals and selecting the highest priority plan for each interval. Plans are executed lazily when needed, generating XML algorithm files that are passed to the MSCCL runtime.

Sources: [msccl/autosynth/__init__.py:126-176]()

### Size Range Processing

The `_select_plans()` function implements a sophisticated interval merging algorithm that:

1. Creates initial intervals covering the entire size range
2. Splits intervals where plan boundaries overlap
3. Assigns candidate plans to appropriate intervals
4. Selects the highest priority plan for each interval
5. Merges adjacent intervals with the same plan and protocol

Sources: [msccl/autosynth/__init__.py:126-176]()

## Integration with Runtime Environment

Hardware-specific implementations integrate with the NCCL runtime through environment variables and XML configuration files.

### Runtime Integration

```mermaid
graph LR
    subgraph "MSCCL-tools"
        A["Selected plans"] --> B["XML generation"]
        B --> C["Temporary file"]
    end
    
    subgraph "Environment"
        C --> D["MSCCL_CONFIG"]
        E["NCCL_ALGO=MSCCL,RING,TREE"] --> F["Algorithm priority"]
        G["Hardware-specific vars"] --> H["Performance tuning"]
    end
    
    subgraph "NCCL Runtime"
        D --> I["Load algorithms"]
        F --> I
        H --> I
        I --> J["GPU execution"]
    end
```

**Diagram: Runtime Integration Architecture**

The system generates XML algorithm files and configures environment variables that the NCCL runtime uses to load and execute the optimized algorithms.

Sources: [msccl/autosynth/__init__.py:74-116]()

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mscclang/allgather_a100_pcie.py](examples/mscclang/allgather_a100_pcie.py)
- [examples/mscclang/allgather_allpairs.py](examples/mscclang/allgather_allpairs.py)
- [examples/mscclang/allreduce_a100_ncv4.py](examples/mscclang/allreduce_a100_ncv4.py)
- [examples/mscclang/allreduce_a100_pcie_hierarchical.py](examples/mscclang/allreduce_a100_pcie_hierarchical.py)
- [msccl/programs/allreduce_a100_ring.py](msccl/programs/allreduce_a100_ring.py)
- [msccl/programs/allreduce_allpairs.py](msccl/programs/allreduce_allpairs.py)
- [msccl/programs/alltoall_a100_8kp1.py](msccl/programs/alltoall_a100_8kp1.py)
- [msccl/programs/alltoall_a100_yifan.py](msccl/programs/alltoall_a100_yifan.py)

</details>



This page demonstrates real-world examples and patterns for implementing collective communication algorithms using MSCCL-tools. It covers practical implementations of core collective operations (AllReduce, AllGather, AllToAll) using different algorithmic approaches and hardware-specific optimizations.

For algorithm development guidance, see [Algorithm Development](#4). For MSCCLang language details, see [MSCCLang Programming Language](#3.2).

## Collective Communication Patterns

MSCCL-tools provides implementations for the three fundamental collective communication patterns, each with multiple algorithmic approaches optimized for different hardware configurations and data sizes.

### AllReduce Implementations

AllReduce operations combine data from all ranks and distribute the result to all ranks. The codebase includes several algorithmic approaches:

```mermaid
graph TB
    subgraph "AllReduce Algorithm Patterns"
        RING["Ring AllReduce<br/>allreduce_ring()"]
        ALLPAIRS["Allpairs AllReduce<br/>allreduce_allpairs()"]
        HIERARCHICAL["Hierarchical AllReduce<br/>hierarchical_allreduce()"]
    end
    
    subgraph "MSCCLang Constructs"
        CHUNK["chunk() References"]
        REDUCE["reduce() Operations"]
        COPY["copy() Operations"]
        BUFFER["Buffer Types<br/>input, output, scratch"]
    end
    
    subgraph "Hardware Optimizations"
        NVLINK["NVLINK Channels<br/>ch parameter"]
        THREADBLOCK["ThreadBlock Policy<br/>sendtb, recvtb"]
        PROTOCOL["NCCL Protocols<br/>LL, LL128, Simple"]
    end
    
    RING --> CHUNK
    ALLPAIRS --> CHUNK
    HIERARCHICAL --> CHUNK
    
    CHUNK --> REDUCE
    CHUNK --> COPY
    CHUNK --> BUFFER
    
    REDUCE --> NVLINK
    COPY --> THREADBLOCK
    BUFFER --> PROTOCOL
```

**Ring AllReduce Pattern**

The ring algorithm processes data in a circular fashion, reducing bandwidth requirements by only communicating with adjacent neighbors:

| Step | Operation | Code Pattern |
|------|-----------|--------------|
| Reduce Phase | `chunk().reduce()` | Each rank reduces with next rank in ring |
| Propagate Phase | `chunk().copy()` | Broadcast reduced chunks around ring |

**Allpairs AllReduce Pattern**

The allpairs approach uses direct communication between all rank pairs, optimized for small numbers of GPUs with high bandwidth interconnects:

| Phase | Operation | Data Movement |
|-------|-----------|---------------|
| Scatter | `copy()` to scratch | Send chunks to designated reducers |
| Reduce | `reduce()` with scratch | Local reduction at each rank |
| Gather | `copy()` from input | Broadcast reduced results |

Sources: [msccl/programs/allreduce_a100_ring.py:10-26](), [msccl/programs/allreduce_allpairs.py:6-29](), [examples/mscclang/allreduce_a100_ncv4.py:9-38]()

### AllGather Implementations

AllGather operations collect data from all ranks and distribute the complete dataset to all ranks:

```mermaid
graph LR
    subgraph "AllGather Patterns"
        ALLPAIRS_AG["Allpairs AllGather<br/>allgather_allpairs()"]
        HIER_AG["Hierarchical AllGather<br/>allgather_hier()"]
    end
    
    subgraph "Implementation Details"
        DIRECT["Direct Copy<br/>chunk().copy()"]
        STAGED["Staged Copy<br/>Multi-phase transfers"]
        REPLICATION["Interleaved Replication<br/>interleaved_replication=True"]
    end
    
    subgraph "Buffer Management"
        INPUT_BUF["Buffer.input"]
        OUTPUT_BUF["Buffer.output"]
        INDEX_CALC["Index Calculation<br/>get_dst_index()"]
    end
    
    ALLPAIRS_AG --> DIRECT
    HIER_AG --> STAGED
    
    DIRECT --> INPUT_BUF
    STAGED --> OUTPUT_BUF
    STAGED --> REPLICATION
    
    INPUT_BUF --> INDEX_CALC
    OUTPUT_BUF --> INDEX_CALC
```

**Allpairs AllGather**

Each rank directly sends its data chunk to all other ranks:

```python
# Pattern from allgather_allpairs.py
for r1 in range(gpus):
    for r2 in range(gpus):
        if r1 != r2:
            c = chunk(r1, Buffer.input, index, 1)
            c.copy(r2, Buffer.input, index, sendtb=r2, recvtb=r1)
```

**Hierarchical AllGather**

Uses staged transfers optimized for heterogeneous network topologies:

```python
# Pattern from allgather_a100_pcie.py
for chnk in range(2):
    for r in range(size):
        if ((r % 2) == chnk):
            c = chunk(r, Buffer.input, 0)
            c.copy(r + 1 - 2 * chnk, Buffer.output, r)
```

Sources: [examples/mscclang/allgather_allpairs.py:18-25](), [examples/mscclang/allgather_a100_pcie.py:18-31]()

### AllToAll Implementations

AllToAll operations exchange unique data between every pair of ranks, requiring sophisticated routing strategies:

```mermaid
graph TB
    subgraph "AllToAll Strategies"
        THREE_STEP["Three-Step AllToAll<br/>alltoall_three_step()"]
        HIERARCHICAL_AT["Hierarchical AllToAll<br/>alltoall_hierarchical()"]
    end
    
    subgraph "Multi-Node Optimization"
        LOCAL_GATHER["Local Gather Phase<br/>NVLINK transfers"]
        IB_TRANSFER["IB Transfer Phase<br/>Cross-node communication"]
        LOCAL_SCATTER["Local Scatter Phase<br/>Final distribution"]
    end
    
    subgraph "Routing Functions"
        RANK_CALC["RankFromNodeGpuPair()"]
        CROSS_NODE["CrossNodeGpus()"]
        BUFFER_KEY["Buffer Key Management"]
    end
    
    THREE_STEP --> LOCAL_GATHER
    THREE_STEP --> IB_TRANSFER  
    THREE_STEP --> LOCAL_SCATTER
    
    HIERARCHICAL_AT --> LOCAL_GATHER
    HIERARCHICAL_AT --> IB_TRANSFER
    
    LOCAL_GATHER --> RANK_CALC
    IB_TRANSFER --> CROSS_NODE
    LOCAL_SCATTER --> BUFFER_KEY
```

**Three-Step AllToAll Pattern**

Optimizes multi-node communication by minimizing expensive cross-node transfers:

| Phase | Communication | Optimization |
|-------|---------------|--------------|
| Local Gather | NVLINK | Collect node-destined data |
| Cross-Node Transfer | InfiniBand | Bulk transfer between nodes |
| Local Scatter | NVLINK | Distribute to final destinations |

**Key Routing Functions**

The implementation uses helper functions to manage complex multi-node topologies:

- `RankFromNodeGpuPair(n, g)`: Maps `(node, gpu)` pairs to global rank IDs
- `CrossNodeGpus(n1, n2)`: Determines which GPUs handle inter-node communication
- `AddChunk(ib_chunks, key, c)`: Groups chunks for efficient IB transfers

Sources: [msccl/programs/alltoall_a100_8kp1.py:6-79](), [msccl/programs/alltoall_a100_yifan.py:6-40]()

## Algorithmic Approaches and Optimization Patterns

Different algorithmic approaches offer trade-offs between bandwidth efficiency, latency, and hardware utilization:

### Ring vs Allpairs Trade-offs

| Algorithm | Bandwidth | Latency | Best For |
|-----------|-----------|---------|----------|
| Ring | O(1) per link | O(n) steps | Large n, limited bandwidth |
| Allpairs | O(n) per link | O(1) steps | Small n, high bandwidth |

### Hardware-Specific Optimizations

**ThreadBlock and Channel Management**

MSCCLang provides fine-grained control over GPU resources:

```python
# Manual threadblock assignment
ThreadblockPolicy.manual
sendtb=r2, recvtb=r1, ch=channel
```

**Protocol Selection**

Different NCCL protocols optimize for various data sizes and network characteristics:

- `Simple`: Basic protocol for large messages
- `LL`: Low-latency protocol for small messages  
- `LL128`: Optimized 128-byte protocol

**Interleaved Replication**

Enables overlapping communication and computation:

```python
with MSCCLProgram("algorithm", topology, collective, instances,
                  interleaved_replication=True, dependence_nop=True):
```

Sources: [examples/mscclang/allreduce_a100_ncv4.py:14-15](), [examples/mscclang/allgather_a100_pcie.py:16-17](), [msccl/programs/allreduce_a100_ring.py:7-9]()

## MSCCLang Usage Patterns

### Program Structure Template

All MSCCLang algorithms follow a consistent structure:

```mermaid
flowchart TD
    IMPORTS["Import Statements<br/>from msccl.language import *"]
    TOPOLOGY["Topology Definition<br/>fully_connected(gpus)"]
    COLLECTIVE["Collective Definition<br/>AllReduce(size, chunks, inplace)"]
    CONTEXT["MSCCLProgram Context<br/>with MSCCLProgram(...)"]
    ALGORITHM["Algorithm Implementation<br/>chunk(), copy(), reduce()"]
    OUTPUT["XML Generation<br/>XML(), Check()"]
    
    IMPORTS --> TOPOLOGY
    TOPOLOGY --> COLLECTIVE
    COLLECTIVE --> CONTEXT
    CONTEXT --> ALGORITHM
    ALGORITHM --> OUTPUT
    
    style CONTEXT fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ALGORITHM fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Common Code Patterns

**Chunk Operations**

- `chunk(rank, buffer, index, size)`: Create chunk reference
- `c.copy(dst_rank, dst_buffer, dst_index)`: Copy chunk between ranks
- `c.reduce(other_chunk)`: Perform reduction operation
- `c.split(n)`: Split chunk into n sub-chunks
- `c.group(other_chunk)`: Group chunks for bulk operations

**Buffer Management**

- `Buffer.input`: Source data buffer
- `Buffer.output`: Destination data buffer  
- `'scratch'`: Temporary scratch space
- Custom buffer names for routing: `f'copy_{node_id}'`

**Hardware Parameters**

- `sendtb`/`recvtb`: ThreadBlock assignment
- `ch`: Communication channel selection
- `protocol`: NCCL protocol choice

Sources: [examples/mscclang/allgather_allpairs.py:1-35](), [examples/mscclang/allreduce_a100_pcie_hierarchical.py:1-106](), [msccl/programs/alltoall_a100_8kp1.py:23-79]()

---

# Page: Collective Communication Patterns

# Collective Communication Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mscclang/allgather_a100_pcie.py](examples/mscclang/allgather_a100_pcie.py)
- [examples/mscclang/allgather_allpairs.py](examples/mscclang/allgather_allpairs.py)
- [examples/mscclang/allgather_ring.py](examples/mscclang/allgather_ring.py)
- [examples/mscclang/allreduce_a100_allpairs.py](examples/mscclang/allreduce_a100_allpairs.py)
- [examples/mscclang/allreduce_a100_ncv4.py](examples/mscclang/allreduce_a100_ncv4.py)
- [examples/mscclang/allreduce_a100_pcie_hierarchical.py](examples/mscclang/allreduce_a100_pcie_hierarchical.py)
- [examples/mscclang/allreduce_a100_recursive_doubling_halving.py](examples/mscclang/allreduce_a100_recursive_doubling_halving.py)
- [examples/mscclang/allreduce_a100_ring.py](examples/mscclang/allreduce_a100_ring.py)
- [msccl/programs/allreduce_a100_ring.py](msccl/programs/allreduce_a100_ring.py)
- [msccl/programs/allreduce_allpairs.py](msccl/programs/allreduce_allpairs.py)
- [msccl/programs/alltoall_a100_8kp1.py](msccl/programs/alltoall_a100_8kp1.py)
- [msccl/programs/alltoall_a100_yifan.py](msccl/programs/alltoall_a100_yifan.py)

</details>



This page provides concrete examples of collective communication algorithms implemented using MSCCLang. It demonstrates the core collective patterns (AllReduce, AllGather, AllToAll) with different algorithmic approaches including ring, all-pairs, recursive doubling, and hierarchical strategies. Each pattern showcases how to structure algorithms using MSCCLang constructs such as `MSCCLProgram`, `chunk()`, `copy()`, and `reduce()` operations.

For information about the MSCCLang programming language itself, see [MSCCLang Programming Language](#3.2). For details on writing custom algorithms, see [Writing Algorithms with MSCCLang](#4.1).

## AllReduce Communication Patterns

AllReduce is a fundamental collective operation that performs a reduction across all ranks and distributes the result to every participant. MSCCL-tools provides several algorithmic approaches for implementing AllReduce operations.

### Ring AllReduce

The ring algorithm organizes GPUs in a logical ring topology and performs reduction in two phases: reduce-scatter followed by all-gather.

```mermaid
graph TB
    subgraph "Ring AllReduce Implementation"
        RINGINIT["allreduce_ring()"]
        TOPOLOGY["fully_connected(size)"]
        COLLECTIVE["AllReduce(size, size, True)"]
        PROGRAM["MSCCLProgram()"]
        
        subgraph "Reduce Phase"
            REDUCESTEP["for step in range(size-1)"]
            REDUCERANK["rank = (index + step) % size"]
            REDUCECHUNK["chunk(next_rank, Buffer.input, index)"]
            REDUCEOP["c.reduce(chunk(rank, Buffer.input, index))"]
        end
        
        subgraph "Propagate Phase"
            PROPSTEP["for step in range(-1, size-2)"]
            PROPRANK["rank = (index + step) % size"]
            PROPCHUNK["chunk(rank, Buffer.input, index)"]
            PROPOP["c.copy(next_rank, Buffer.input, index)"]
        end
    end
    
    RINGINIT --> TOPOLOGY
    TOPOLOGY --> COLLECTIVE
    COLLECTIVE --> PROGRAM
    PROGRAM --> REDUCESTEP
    REDUCESTEP --> REDUCERANK
    REDUCERANK --> REDUCECHUNK
    REDUCECHUNK --> REDUCEOP
    REDUCEOP --> PROPSTEP
    PROPSTEP --> PROPRANK
    PROPRANK --> PROPCHUNK
    PROPCHUNK --> PROPOP
```

The ring implementation uses channel-based parallelism to divide the ring computation across multiple threadblocks. Each chunk is assigned to a specific channel using `index % channels`.

Sources: [examples/mscclang/allreduce_a100_ring.py:1-46](), [msccl/programs/allreduce_a100_ring.py:1-26]()

### All-Pairs AllReduce

The all-pairs approach uses a three-phase algorithm: scatter to scratch space, local reduction, and broadcast back to all ranks.

```mermaid
graph TB
    subgraph "All-Pairs AllReduce Pattern"
        ALLPAIRSINIT["allreduce_allpairs()"]
        CHUNKS["chunksperloop = gpus * gpus"]
        
        subgraph "Phase 1: Scatter to Scratch"
            SCATTER["for r1, r2 in range(size)"]
            SCATTERCHUNK["chunk(r1, Buffer.input, r2*size, size)"]
            SCATTEROP["c.copy(r2, 'scratch')"]
        end
        
        subgraph "Phase 2: Local Reduction"
            REDUCE["for r in range(size)"]
            REDUCECHUNK["chunk(r, Buffer.input, r*size + index)"]
            LOCALREDUCE["c.reduce(chunk(r, 'scratch', index))"]
        end
        
        subgraph "Phase 3: Broadcast Result"
            BCAST["for r1, r2 in range(size)"]
            BCASTCHUNK["chunk(r1, Buffer.input, r1*size, size)"]
            BCASTOP["c.copy(r2, Buffer.input, r1*size)"]
        end
    end
    
    ALLPAIRSINIT --> CHUNKS
    CHUNKS --> SCATTER
    SCATTER --> SCATTERCHUNK
    SCATTERCHUNK --> SCATTEROP
    SCATTEROP --> REDUCE
    REDUCE --> REDUCECHUNK
    REDUCECHUNK --> LOCALREDUCE
    LOCALREDUCE --> BCAST
    BCAST --> BCASTCHUNK
    BCASTCHUNK --> BCASTOP
```

This pattern provides high bandwidth utilization by enabling all ranks to communicate simultaneously, with threadblock allocation using `sendtb=r2, recvtb=r1` for optimal resource usage.

Sources: [examples/mscclang/allreduce_a100_allpairs.py:1-50](), [msccl/programs/allreduce_allpairs.py:1-30]()

### Recursive Doubling-Halving AllReduce

This pattern implements a logarithmic algorithm with recursive doubling for reduction followed by recursive halving for distribution.

```mermaid
graph TB
    subgraph "Recursive Doubling-Halving AllReduce"
        RECURSINIT["allreduce()"]
        LOGCHUNK["logical_chunk = 8 * ways"]
        
        subgraph "Recursive Doubling Phase"
            DOUBFUNC["recursive_doubling(pairs, count, next_index)"]
            DOUBPAIRS["pairs: 1, 2, 4"]
            DOUBCOUNT["count: 4, 2, 1"]
            DOUBXOR["next = r ^ pairs"]
            DOUBRED["c.reduce(c1, sendtb=sendtb, recvtb=recvtb)"]
        end
        
        subgraph "Recursive Halving Phase"
            HALVFUNC["recursive_halving(pairs, count, next_index)"]
            HALVPAIRS["pairs: 4, 2, 1"]
            HALVCOUNT["count: 1, 2, 4"]
            HALVXOR["next = r ^ pairs"]
            HALVCOPY["c.copy(next, Buffer.input, index)"]
        end
    end
    
    RECURSINIT --> LOGCHUNK
    LOGCHUNK --> DOUBFUNC
    DOUBFUNC --> DOUBPAIRS
    DOUBPAIRS --> DOUBCOUNT
    DOUBCOUNT --> DOUBXOR
    DOUBXOR --> DOUBRED
    DOUBRED --> HALVFUNC
    HALVFUNC --> HALVPAIRS
    HALVPAIRS --> HALVCOUNT
    HALVCOUNT --> HALVXOR
    HALVXOR --> HALVCOPY
```

The algorithm supports multiple parallel trees through the `ways` parameter, enabling better bandwidth utilization on systems with multiple communication channels.

Sources: [examples/mscclang/allreduce_a100_recursive_doubling_halving.py:1-89]()

### Hierarchical AllReduce

Hierarchical AllReduce optimizes for multi-level network topologies by performing separate collective operations within and across node boundaries.

```mermaid
graph TB
    subgraph "Hierarchical AllReduce Pattern"
        HIERINIT["hierarchical_allreduce()"]
        LAYOUT["ncols x nrows GPU arrangement"]
        
        subgraph "Column-wise Reduce-Scatter"
            COLRS["allpairs_reduce_scatter(gpuIds)"]
            COLGPU["gpuIds = [n*nrows + m for m in range(nrows)]"]
            COLSIZE["size = chunkperloop // nrows"]
        end
        
        subgraph "Row-wise Reduce-Scatter"
            ROWRS["allpairs_reduce_scatter(gpuIds)"]
            ROWGPU["gpuIds = [n + m*nrows for m in range(ncols)]"]
            ROWSIZE["size = chunkperloop // (nrows * ncols)"]
        end
        
        subgraph "Row-wise All-Gather"
            ROWAG["allpairs_all_gather(gpuIds)"]
        end
        
        subgraph "Column-wise All-Gather"
            COLAG["allpairs_all_gather(gpuIds)"]
        end
    end
    
    HIERINIT --> LAYOUT
    LAYOUT --> COLRS
    COLRS --> COLGPU
    COLGPU --> COLSIZE
    COLSIZE --> ROWRS
    ROWRS --> ROWGPU
    ROWGPU --> ROWSIZE
    ROWSIZE --> ROWAG
    ROWAG --> COLAG
```

This pattern leverages different interconnect types (NVLink within columns, PCIe across rows) by organizing GPUs in a 2D grid and performing separate collective operations for each dimension.

Sources: [examples/mscclang/allreduce_a100_pcie_hierarchical.py:1-106]()

## AllGather Communication Patterns

AllGather operations collect data from all ranks and make the complete dataset available to every participant. Different algorithmic approaches optimize for various network topologies and data sizes.

### Ring AllGather

Ring AllGather implements a simple propagation pattern where each rank forwards its data around the ring.

```mermaid
graph TB
    subgraph "Ring AllGather Implementation"
        AGINIT["allgather_ring()"]
        AGTOPO["fully_connected(size)"]
        AGCOLL["AllGather(size, 1, True)"]
        
        subgraph "Ring Propagation"
            AGSTEP["for step in range(size-1)"]
            AGRANK["rank = (index + step) % size"]
            AGCHUNK["chunk(rank, Buffer.output, index)"]
            AGCOPY["c.copy(next_rank, Buffer.output, index)"]
            AGCHAN["channel = index % channels"]
        end
    end
    
    AGINIT --> AGTOPO
    AGTOPO --> AGCOLL
    AGCOLL --> AGSTEP
    AGSTEP --> AGRANK
    AGRANK --> AGCHUNK
    AGCHUNK --> AGCOPY
    AGCOPY --> AGCHAN
```

The ring pattern provides optimal bandwidth utilization for large messages by pipelining data transmission around the ring topology.

Sources: [examples/mscclang/allgather_ring.py:1-37]()

### All-Pairs AllGather

All-pairs AllGather enables simultaneous point-to-point communication between all rank pairs.

```mermaid
graph TB
    subgraph "All-Pairs AllGather Pattern"
        AGPINIT["allgather_allpairs()"]
        AGPTOPO["fully_connected(gpus)"]
        
        subgraph "Direct All-to-All Copy"
            AGPLOOP["for r1, r2 in range(gpus)"]
            AGPCOND["if r1 != r2"]
            AGPCHUNK["chunk(r1, Buffer.input, index, 1)"]
            AGPCOPY["c.copy(r2, Buffer.input, index)"]
            AGPTB["sendtb=r2, recvtb=r1"]
        end
    end
    
    AGPINIT --> AGPTOPO
    AGPTOPO --> AGPLOOP
    AGPLOOP --> AGPCOND
    AGPCOND --> AGPCHUNK
    AGPCHUNK --> AGPCOPY
    AGPCOPY --> AGPTB
```

This approach maximizes parallelism by having all ranks send their data to all other ranks simultaneously, with careful threadblock assignment for optimal performance.

Sources: [examples/mscclang/allgather_allpairs.py:1-35]()

### Hierarchical AllGather

Hierarchical AllGather optimizes for heterogeneous interconnects by staging data movement through intermediate ranks.

```mermaid
graph TB
    subgraph "Hierarchical AllGather Pattern"
        AGHIER["allgather_hier()"]
        AGPAIRED["for chnk in range(2)"]
        
        subgraph "Paired GPU Communication"
            AGPAIR["if (r % 2) == chnk"]
            AGPCHUNK["chunk(r, Buffer.input, 0)"]
            AGPFIRST["c.copy(r + 1 - 2*chnk, Buffer.output, r)"]
            AGPSEC["c.copy((r+2) % size, Buffer.output, r)"]
        end
        
        subgraph "Cross-Pair Propagation"
            AGCROSS["chunk(r, Buffer.output, (r+2) % size)"]
            AGPROPAGATE["c.copy(r + 1 - 2*chnk, Buffer.output)"]
        end
    end
    
    AGHIER --> AGPAIRED
    AGPAIRED --> AGPAIR
    AGPAIR --> AGPCHUNK
    AGPCHUNK --> AGPFIRST
    AGPFIRST --> AGPSEC
    AGPSEC --> AGCROSS
    AGCROSS --> AGPROPAGATE
```

This pattern uses `interleaved_replication=True` and `dependence_nop=True` to optimize scheduling for PCIe-connected GPU systems.

Sources: [examples/mscclang/allgather_a100_pcie.py:1-42]()

## AllToAll Communication Patterns

AllToAll operations implement personalized communication where each rank sends different data to every other rank. These patterns are particularly important for distributed matrix operations and data redistribution.

### Three-Step AllToAll

The three-step approach separates intra-node and inter-node communication for optimal performance on hierarchical systems.

```mermaid
graph TB
    subgraph "Three-Step AllToAll Pattern"
        A2AINIT["alltoall_three_step()"]
        A2ARANK["RankFromNodeGpuPair(n, g)"]
        A2ACROSS["CrossNodeGpus(n1, n2)"]
        
        subgraph "Step 1: Intra-Node Gather"
            A2AGATHER["for n1, g1, n2 in ranges"]
            A2ACHUNK["chunk(r1, Buffer.input, n2*gpus_per_node*instances)"]
            A2ACOPY["c.copy(gather_rank, buffer=buffer_key)"]
            A2AGROUP["AddChunk(ib_chunks, buffer_key, c)"]
        end
        
        subgraph "Step 2: Inter-Node Transfer"
            A2AIB["for buffer_key, ib_chunk in ib_chunks.items()"]
            A2ASPLIT["chunks = ib_chunk.split(ib_connections)"]
            A2AIBCOPY["c.copy(scatter_rank, buffer=buffer_key)"]
        end
        
        subgraph "Step 3: Local Scatter"
            A2ASCATTER["cs = c.split(gpus_per_node * gpus_per_node)"]
            A2AFINAL["c.copy(final_rank, Buffer.output, index)"]
        end
    end
    
    A2AINIT --> A2ARANK
    A2ARANK --> A2ACROSS
    A2ACROSS --> A2AGATHER
    A2AGATHER --> A2ACHUNK
    A2ACHUNK --> A2ACOPY
    A2ACOPY --> A2AGROUP
    A2AGROUP --> A2AIB
    A2AIB --> A2ASPLIT
    A2ASPLIT --> A2AIBCOPY
    A2AIBCOPY --> A2ASCATTER
    A2ASCATTER --> A2AFINAL
```

This pattern uses `get_dst_rank()` and `get_dst_index()` methods to route chunks to their final destinations after inter-node transfer.

Sources: [msccl/programs/alltoall_a100_8kp1.py:1-79]()

### Hierarchical AllToAll

Hierarchical AllToAll performs local gathering followed by inter-node exchange for each destination node.

```mermaid
graph TB
    subgraph "Hierarchical AllToAll Pattern"
        A2AHIER["alltoall_hierarchical()"]
        A2ALOCAL["num_ranks = num_nodes * gpus_per_node"]
        
        subgraph "Local Gather Phase"
            A2ALGATHER["for n1, r, g1, g2 in nested ranges"]
            A2ALCHUNK["chunk(rank1, Buffer.input, index)"]
            A2ALCOPY["c.copy(rank2, f'copy_{n2}')"]
        end
        
        subgraph "Inter-Node Transfer"
            A2ATRANSFER["for r, g1 in ranges"]
            A2ATCHUNK["chunk(rank, f'copy_{n2}', 0, 8)"]
            A2ATCOPY["c.copy(ib_peer, Buffer.output)"]
            A2ATCH["ch=((n1+n2) % 8)*2+(rank%2)+2"]
        end
        
        subgraph "Local Distribution"
            A2ALOCALDIST["for rank, g in ranges"]
            A2ALDCHUNK["chunk(rank, Buffer.input, index)"]
            A2ALDCOPY["c.copy(c.get_dst_rank(), Buffer.output)"]
        end
    end
    
    A2AHIER --> A2ALOCAL
    A2ALOCAL --> A2ALGATHER
    A2ALGATHER --> A2ALCHUNK
    A2ALCHUNK --> A2ALCOPY
    A2ALCOPY --> A2ATRANSFER
    A2ATRANSFER --> A2ATCHUNK
    A2ATCHUNK --> A2ATCOPY
    A2ATCOPY --> A2ATCH
    A2ATCH --> A2ALOCALDIST
    A2ALOCALDIST --> A2ALDCHUNK
    A2ALDCHUNK --> A2ALDCOPY
```

This pattern uses custom buffer names like `f'copy_{n2}'` to organize intermediate data and channel assignment based on node pairs for load balancing.

Sources: [msccl/programs/alltoall_a100_yifan.py:1-40]()

## Common Implementation Patterns

### MSCCLang Program Structure

All collective algorithms follow a consistent structure using MSCCLang constructs:

| Component | Purpose | Common Parameters |
|-----------|---------|-------------------|
| `MSCCLProgram` | Context manager for algorithm definition | `topology`, `collective`, `instances`, `protocol` |
| `chunk()` | Reference to data segments | `rank`, `buffer`, `index`, `size` |
| `copy()` | Data movement operations | `dst_rank`, `dst_buffer`, `sendtb`, `recvtb`, `ch` |
| `reduce()` | Data reduction operations | `other_chunk`, `sendtb`, `recvtb` |
| `XML()` | Generate NCCL-compatible XML | - |
| `Check()` | Validate algorithm correctness | - |

### Threadblock and Channel Management

Efficient algorithms leverage MSCCLang's threadblock and channel assignment capabilities:

- **Manual threadblock policy**: `ThreadblockPolicy.manual` enables explicit control over GPU resource allocation
- **Channel assignment**: `ch` parameter distributes communication across multiple hardware channels
- **Sendtb/Recvtb**: Explicit threadblock assignment for send and receive operations
- **Interleaved replication**: `interleaved_replication=True` optimizes for specific hardware configurations

### Buffer Management Patterns

Different buffer types serve specific purposes in collective algorithms:

- **`Buffer.input`**: Source data for collective operations
- **`Buffer.output`**: Final results after collective completion  
- **`'scratch'`**: Intermediate storage for multi-phase algorithms
- **Custom buffers**: Named buffers like `f'copy_{n2}'` for algorithm-specific staging

These patterns demonstrate how MSCCLang provides both high-level abstractions for common collective operations and low-level control for hardware-specific optimizations.

Sources: [examples/mscclang/allgather_allpairs.py:15-26](), [examples/mscclang/allreduce_a100_ring.py:16-17](), [msccl/programs/alltoall_a100_8kp1.py:44-45]()

---

# Page: Advanced Examples

# Advanced Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mscclang/alltoall_a100_three_step.py](examples/mscclang/alltoall_a100_three_step.py)
- [examples/mscclang/alltoall_a100_two_step.py](examples/mscclang/alltoall_a100_two_step.py)
- [examples/mscclang/pipeline_a100_allpairs.py](examples/mscclang/pipeline_a100_allpairs.py)
- [examples/mscclang/pipeline_a100_ring.py](examples/mscclang/pipeline_a100_ring.py)

</details>



This page demonstrates sophisticated collective communication algorithms that showcase advanced features of MSCCLang and MSCCL-tools. These examples go beyond basic collective patterns to illustrate complex optimization techniques including hierarchical multi-node algorithms, manual threadblock management, pipeline optimization, and advanced buffer management strategies.

For basic collective communication patterns and introductory examples, see [Collective Communication Patterns](#5.1). For fundamental algorithm development concepts, see [Writing Algorithms with MSCCLang](#4.1).

## Hierarchical Multi-Node Algorithms

Multi-node collective operations require careful orchestration of both intra-node (NVLink) and inter-node (InfiniBand) communication to achieve optimal performance. The hierarchical approach decomposes operations into distinct phases that minimize cross-node traffic while maximizing local bandwidth utilization.

### Three-Step Hierarchical AllToAll

The most sophisticated example demonstrates a three-step hierarchical AllToAll algorithm optimized for large-scale multi-node deployments:

```mermaid
graph TD
    subgraph "Step 1: Local Gather"
        N1G1["Node1_GPU1<br/>RankFromNodeGpuPair()"] --> G1["gather_rank<br/>CrossNodeGpus()"]
        N1G2["Node1_GPU2"] --> G1
        N1G3["Node1_GPU3"] --> G1
        N1G4["Node1_GPU4"] --> G1
    end
    
    subgraph "Step 2: IB Transfer"
        G1 --> IB["ib_chunks[buffer_key]<br/>split(ib_connections)"]
        IB --> S2["scatter_rank"]
    end
    
    subgraph "Step 3: Local Scatter"
        S2 --> N2G1["Node2_GPU1<br/>get_dst_rank()"]
        S2 --> N2G2["Node2_GPU2"]
        S2 --> N2G3["Node2_GPU3"]
        S2 --> N2G4["Node2_GPU4"]
    end
    
    style G1 fill:#f9f9f9
    style S2 fill:#f9f9f9
    style IB fill:#e1e1e1
```

**Three-Step Algorithm Data Flow**

The algorithm uses several key functions for node-GPU mapping and cross-node communication:

- `RankFromNodeGpuPair(n, g)` maps `(node, local_gpu)` pairs to global ranks [alltoall_a100_three_step.py:20-21]()
- `CrossNodeGpus(n1, n2)` determines which GPUs handle inter-node traffic [alltoall_a100_three_step.py:25-30]()
- `AddChunk(ib_chunks, key, c)` groups chunks for efficient IB transfers [alltoall_a100_three_step.py:34-38]()

The core algorithm phases are implemented as follows:

**Phase 1: Local Gather** [alltoall_a100_three_step.py:73-96]()
```python
# Gather chunks destined for cross-node ranks
c = chunk(r1, Buffer.input, n2 * gpus_per_node * instances + ch * gpus_per_node, gpus_per_node)
gather_rank, _ = CrossNodeGpus(n1, n2)
c = c.copy(gather_rank, buffer=buffer_key, ch=ch*2)
AddChunk(ib_chunks, buffer_key, c)
```

**Phase 2: IB Transfer with Parallel Connections** [alltoall_a100_three_step.py:100-113]()
```python
chunks = ib_chunk.split(ib_connections)
for ch, c in enumerate(chunks):
    ib_channel = c.rank % 2 if ib_connections == 1 else ch
    c = c.copy(scatter_rank, buffer=buffer_key, ch=ib_channel)
```

**Phase 3: Local Scatter to Final Destinations** [alltoall_a100_three_step.py:114-120]()
```python
cs = c.split(gpus_per_node * gpus_per_node)
for i, c in enumerate(cs):
    final_rank = c.get_dst_rank()
    index = c.get_dst_index()
    c.copy(final_rank, buffer=Buffer.output, index=index, ch=ch*2 + 1)
```

Sources: [examples/mscclang/alltoall_a100_three_step.py:15-123]()

### Two-Step Hierarchical AllToAll

A simpler variant implements a two-step approach that directly combines gather and IB transfer phases:

```mermaid
sequenceDiagram
    participant L1 as "Local GPUs<br/>n1*gpus_per_node+g1"
    participant IB as "IB Transfer<br/>copy_{n2} buffer"
    participant L2 as "Remote GPUs<br/>n2*gpus_per_node+g1"
    
    Note over L1,L2: For each node pair (n1,n2)
    
    loop "Gather Phase"
        L1->>L1: "chunk(rank1, Buffer.input, index)"
        L1->>IB: "copy(rank2, 'copy_{n2}')"
    end
    
    loop "IB Transfer Phase"
        IB->>L2: "copy(ib_peer, Buffer.output)<br/>ch=((n1+n2)%gpus_per_node)*2+(rank%2)+2"
    end
    
    Note over L1,L2: Local chunks handled separately
```

**Two-Step Algorithm Channel Management**

The algorithm uses sophisticated channel assignment for IB transfers [alltoall_a100_two_step.py:37]():
```python
ch=((n1+n2) % gpus_per_node)*2+(rank%2)+2
```

This formula ensures:
- Different node pairs use different base channels
- Even/odd ranks within a pair use different sub-channels
- Offset by 2 to avoid conflicts with local operations

Sources: [examples/mscclang/alltoall_a100_two_step.py:8-48]()

## Manual Threadblock and Channel Management

Advanced algorithms often require precise control over GPU resources to achieve optimal performance. MSCCLang provides manual threadblock policies and channel management for fine-grained optimization.

### Multi-Channel Ring AllReduce

The ring AllReduce example demonstrates how to distribute algorithm execution across multiple channels and threadblocks:

```mermaid
graph LR
    subgraph "Channel Distribution"
        TB0["ThreadBlock 0<br/>channel=index%channels"] 
        TB1["ThreadBlock 1<br/>channel=index%channels"]
        TB2["ThreadBlock 2<br/>channel=index%channels"]
        TBN["ThreadBlock N<br/>channel=index%channels"]
    end
    
    subgraph "Ring Operations"
        R1["Reduce Ring<br/>size-1 steps"]
        R2["Propagate Ring<br/>size-1 steps"]
    end
    
    subgraph "Channel Assignment"
        CH0["Channel 0<br/>chunks 0,N,2N..."]
        CH1["Channel 1<br/>chunks 1,N+1,2N+1..."]
        CHK["Channel K<br/>chunks K,N+K,2N+K..."]
    end
    
    TB0 --> CH0
    TB1 --> CH1
    TBN --> CHK
    
    CH0 --> R1
    CH1 --> R1
    CHK --> R1
    
    R1 --> R2
```

**Multi-Channel Ring Algorithm Structure**

The algorithm uses `ThreadblockPolicy.manual` to explicitly control resource allocation [pipeline_a100_ring.py:17]():

```python
with MSCCLProgram(f"allreduce_ring_{channels}channelsperring", topology, collective, instances,
     protocol=protocol, threadblock_policy=ThreadblockPolicy.manual):
```

**Reduce Ring Phase with Channel Distribution** [pipeline_a100_ring.py:18-25]()
```python
for step in range(0, size-1):
    for index in range(0, size):
        rank = (index + step) % size
        next_rank = (index + step + 1) % size
        channel = index%channels  # Distribute chunks across channels
        c = chunk(next_rank, Buffer.input, index)
        c.reduce(chunk(rank, Buffer.input, index), ch=channel, recvtb=channel, sendtb=channel)
```

**Propagate Ring Phase with Alternating Channels** [pipeline_a100_ring.py:26-37]()
```python
# Initial copy to second half of topology
c = chunk(rank, Buffer.input, index)
c.copy(rank+size, Buffer.input, index, ch=rank%2)

# Propagate through ring
for step in range(-1, size-2):
    for index in range(0, size):
        channel = index%channels
        c = c.copy(next_rank+size, Buffer.input, index, ch=channel, recvtb=channel, sendtb=channel)
```

The channel distribution strategy ensures:
- `channels=1`: Standard ring with all chunks on same threadblock/channel
- `channels=8`: Each chunk gets dedicated threadblock/channel for maximum parallelism

Sources: [examples/mscclang/pipeline_a100_ring.py:9-40]()

## Pipeline Optimization Patterns

Advanced algorithms often employ pipelining techniques to overlap computation and communication phases, maximizing hardware utilization.

### AllPairs AllReduce with Manual Pipeline Control

The allpairs algorithm demonstrates sophisticated pipeline optimization using manual threadblock assignment and dependency control:

```mermaid
graph TD
    subgraph "Phase 1: All-to-All Send"
        R1["Rank r1"] --> S1["scratch[r2*size+index]<br/>sendtb=r2, recvtb=r1"]
        R2["Rank r2"] --> S2["scratch[r1*size+index]<br/>sendtb=r1, recvtb=r2"]
    end
    
    subgraph "Phase 2: Local Reduction"
        S1 --> RED["reduce()<br/>sendtb=(index%size)"]
        S2 --> RED
        RED --> INPUT["Buffer.input[r*size]"]
    end
    
    subgraph "Phase 3: Copy to Second Half"
        INPUT --> COPY["copy(r+size, Buffer.input)<br/>ch=r%2"]
    end
    
    subgraph "Phase 4: All-to-All Broadcast"
        COPY --> FINAL["Final Distribution<br/>sendtb=r2, recvtb=r1"]
    end
    
    style RED fill:#f9f9f9
    style COPY fill:#e1e1e1
```

**AllPairs Pipeline Configuration**

The algorithm uses advanced MSCCLProgram configuration for optimal pipeline control [pipeline_a100_allpairs.py:14-15]():

```python
with MSCCLProgram("allreduce_pairs", topology, collective, instances, protocol=protocol, 
    interleaved_replication=False, threadblock_policy=ThreadblockPolicy.manual, dependence_nop=True):
```

Key configuration parameters:
- `interleaved_replication=False`: Disables automatic replication for manual control
- `ThreadblockPolicy.manual`: Enables explicit threadblock assignment
- `dependence_nop=True`: Adds dependency NOPs for precise synchronization

**Phase 1: Parallel All-to-All Send** [pipeline_a100_allpairs.py:17-23]()
```python
for r1 in range(size):
    for r2 in range(size):
        if r1 != r2:
            index = r2 * size
            c = chunk(r1, Buffer.input, index, size=size)
            c.copy(r2, 'scratch', sendtb=r2, recvtb=r1)
```

**Phase 2: Optimized Local Reduction** [pipeline_a100_allpairs.py:25-32]()
```python
# Utilize 8 threadblocks for better parallelism
for r in range(size):
    for index in range(0, size * (size-1)):
        c = chunk(r, Buffer.input, r*size + (index % size))
        c.reduce(chunk(r, 'scratch', index), sendtb=(index % size))
```

The reduction phase distributes work across multiple threadblocks using `sendtb=(index % size)` for maximum parallelism.

**Phase 3: Topology Transition** [pipeline_a100_allpairs.py:31-32]()
```python
c = chunk(r, Buffer.input, r*size, size=size)
c.copy(r+size, Buffer.input, r*size, ch=r%2)
```

This phase copies reduced data to the second half of the topology using alternating channels (`ch=r%2`).

Sources: [examples/mscclang/pipeline_a100_allpairs.py:9-43]()

## Advanced Buffer and Chunk Management

Sophisticated algorithms require careful management of memory buffers and chunk references to optimize data movement and minimize memory pressure.

### Dynamic Buffer Allocation and Chunk Grouping

The hierarchical AllToAll algorithm demonstrates advanced buffer management techniques:

```mermaid
graph LR
    subgraph "Buffer Types"
        INPUT["Buffer.input<br/>Original data"]
        SCRATCH["Named buffers<br/>'copy_{n2}', buffer_key"]
        OUTPUT["Buffer.output<br/>Final destination"]
    end
    
    subgraph "Chunk Operations"
        BASIC["chunk(rank, buffer, index, size)"]
        GROUP["chunk.group(other_chunk)"]
        SPLIT["chunk.split(num_parts)"]
        COPY["chunk.copy(dest, buffer, index)"]
    end
    
    subgraph "Metadata Access"
        DST_RANK["chunk.get_dst_rank()"]
        DST_INDEX["chunk.get_dst_index()"]
    end
    
    INPUT --> BASIC
    BASIC --> GROUP
    BASIC --> SPLIT
    BASIC --> COPY
    
    COPY --> SCRATCH
    COPY --> OUTPUT
    
    COPY --> DST_RANK
    COPY --> DST_INDEX
    
    style GROUP fill:#f9f9f9
    style SPLIT fill:#f9f9f9
```

**Advanced Chunk Operations in Practice**

**Dynamic Chunk Grouping** [alltoall_a100_three_step.py:34-38]()
```python
def AddChunk(ib_chunks, key, c):
    if key in ib_chunks: 
        ib_chunks[key] = ib_chunks[key].group(c)  # Group for efficient IB transfer
    else:
        ib_chunks[key] = c
```

**Multi-Level Chunk Splitting** [alltoall_a100_three_step.py:105-115]()
```python
# Split IB chunk across multiple connections
chunks = ib_chunk.split(ib_connections)
for ch, c in enumerate(chunks):
    c = c.copy(scatter_rank, buffer=buffer_key, ch=ib_channel)
    # Further split for local distribution
    cs = c.split(gpus_per_node * gpus_per_node)
```

**Automatic Destination Resolution** [alltoall_a100_three_step.py:116-120]()
```python
for i, c in enumerate(cs):
    final_rank = c.get_dst_rank()    # MSCCLang automatically tracks destinations
    index = c.get_dst_index()        # Preserves original index relationships
    c.copy(final_rank, buffer=Buffer.output, index=index, ch=ch*2 + 1)
```

**Large Block Operations** [alltoall_a100_three_step.py:80]()
```python
# Create large chunk spanning multiple elements
c = chunk(r1, Buffer.input, n2 * gpus_per_node * instances + ch * gpus_per_node, gpus_per_node)
```

This creates a chunk reference spanning `gpus_per_node` consecutive elements, enabling efficient bulk operations.

### Buffer Naming and Channel Strategies

The algorithms demonstrate sophisticated buffer naming and channel assignment strategies:

**Named Buffer Management** [alltoall_a100_two_step.py:28]()
```python
c = c.copy(rank2, f'copy_{n2}')  # Dynamic buffer naming based on destination node
```

**Channel Assignment Formulas** [alltoall_a100_two_step.py:37]()
```python
ch=((n1+n2) % gpus_per_node)*2+(rank%2)+2  # Sophisticated channel distribution
```

**Buffer Key Mapping** [alltoall_a100_three_step.py:82-83]()
```python
buffer_key = (n1, n2)  # Tuple keys for cross-node buffer tracking
c = c.copy(gather_rank, buffer=buffer_key, ch=ch*2)
```

Sources: [examples/mscclang/alltoall_a100_three_step.py:32-120](), [examples/mscclang/alltoall_a100_two_step.py:27-37]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dockerfiles/Dockerfile](dockerfiles/Dockerfile)
- [examples/dgx1_allgather.ipynb](examples/dgx1_allgather.ipynb)
- [tests/test_language.py](tests/test_language.py)

</details>



This section provides guidance for developers contributing to MSCCL-tools, covering development environment setup, testing framework, and development workflows. It focuses on the infrastructure and processes for maintaining and extending the codebase.

For information about creating algorithms using MSCCL-tools, see [Algorithm Development](#4). For examples of using the system, see [Examples and Use Cases](#5).

## Development Environment Setup

MSCCL-tools requires a complex stack of dependencies including PyTorch, MSCCL runtime, Z3 solver, and various system libraries. The project provides a Docker-based development environment for consistent setup across different platforms.

### Docker Environment

The primary development environment uses a PyTorch-based Docker container with MSCCL runtime integration. The container setup process involves multiple stages:

```mermaid
graph TD
    BASE["pytorch/pytorch:1.9.0-cuda11.1-cudnn8-devel"] --> UTILS["System Utilities<br/>build-essential, cmake, git"]
    UTILS --> MPI["OpenMPI 4.0.1<br/>Message Passing Interface"]
    MPI --> PYTORCH_UNINSTALL["Remove Default PyTorch<br/>pip uninstall torch"]
    PYTORCH_UNINSTALL --> DEPS["Python Dependencies<br/>numpy, ninja, pyyaml, z3-solver"]
    DEPS --> MAGMA["MAGMA CUDA Support<br/>conda install magma-cuda111"]
    MAGMA --> PYTORCH_MSCCL["Custom PyTorch Build<br/>with MSCCL Runtime"]
    PYTORCH_MSCCL --> MSCCL_INSTALL["MSCCL Installation<br/>github.com/microsoft/msccl"]
    MSCCL_INSTALL --> INSPECTOR["inspector-topo<br/>Topology Detection"]
    INSPECTOR --> READY["Development Environment Ready"]
```

The Docker container replaces the standard NCCL backend with MSCCL runtime by modifying PyTorch's git submodules and applying patches during the build process.

Sources: [dockerfiles/Dockerfile:1-97]()

### Key Dependencies

| Component | Version | Purpose |
|-----------|---------|---------|
| PyTorch | 1.9.0 | Deep learning framework integration |
| CUDA | 11.1 | GPU computing support |
| OpenMPI | 4.0.1 | Multi-node communication |
| Z3 Solver | Latest | Algorithm synthesis constraint solving |
| MSCCL Runtime | Latest | Custom collective communication library |
| inspector-topo | Latest | Hardware topology detection |

The development stack integrates multiple external systems through specific version requirements and custom patches.

Sources: [dockerfiles/Dockerfile:32-97]()

## Testing Framework

The testing framework validates both the MSCCLang language constructs and the algorithm synthesis capabilities. Tests are organized around core functionality areas and use pytest as the test runner.

### Test Architecture

```mermaid
graph TB
    subgraph "Test Categories"
        LANG_TESTS["Language Tests<br/>test_language.py"]
        COLLECTIVE_TESTS["Collective Tests<br/>Send, Reduce, AllGather"]
        ROUTINE_TESTS["Routine Tests<br/>allgather_ring_inplace"]
        INSTRUCTION_TESTS["Instruction Tests<br/>test_instruction_fusion"]
    end
    
    subgraph "Test Infrastructure"
        PYTEST["pytest Framework"]
        CUSTOM_COLLECTIVES["Custom Test Collectives<br/>Send, Reduce classes"]
        ASSERTIONS["Check() Assertions<br/>Buffer validation"]
    end
    
    subgraph "Core Components Under Test"
        MSCCL_PROGRAM["MSCCLProgram Context"]
        TOPOLOGIES["Topology Objects<br/>line(), fully_connected()"]
        BUFFERS["Buffer Management<br/>input, output, scratch"]
        OPERATIONS["Operations<br/>copy(), reduce()"]
    end
    
    LANG_TESTS --> PYTEST
    COLLECTIVE_TESTS --> CUSTOM_COLLECTIVES
    ROUTINE_TESTS --> ASSERTIONS
    INSTRUCTION_TESTS --> MSCCL_PROGRAM
    
    PYTEST --> MSCCL_PROGRAM
    CUSTOM_COLLECTIVES --> TOPOLOGIES
    ASSERTIONS --> BUFFERS
    MSCCL_PROGRAM --> OPERATIONS
```

### Custom Test Collectives

The test suite defines specialized collective classes that inherit from the base `Collective` class to test specific behaviors:

**Send Collective**: Tests basic data movement from rank 0 to rank 2, validating that chunks are correctly transferred between buffers.

**Reduce Collective**: Tests reduction operations where multiple ranks contribute data that gets aggregated on a target rank.

These test collectives implement two key methods:
- `init_buffers()`: Sets up initial data distribution
- `check()`: Validates final state correctness

Sources: [tests/test_language.py:12-69]()

### Test Function Categories

| Test Category | Functions | Purpose |
|---------------|-----------|---------|
| Basic Operations | `test_send()`, `test_reduce()` | Core copy and reduce functionality |
| Local Operations | `test_local_copy()`, `test_local_reduce()` | Same-rank operations |
| Collectives | `test_allgather()`, `test_allreduce()`, `test_alltoall()` | Standard collective patterns |
| Advanced Features | `test_instruction_fusion()`, `test_replication()` | Optimization features |
| Error Handling | `test_illegal_tb_assignment()` | Validation and error cases |

### Running Tests

The test framework uses pytest with custom assertions through the `Check()` function, which validates that the collective postconditions are satisfied:

```python
with MSCCLProgram("test_name", topology, collective, instances):
    # Define algorithm operations
    chunk(0, Buffer.input, 0).copy(1, Buffer.output, 0)
    assert Check()  # Validates correctness
```

Sources: [tests/test_language.py:71-92]()

## Test Execution Flow

```mermaid
sequenceDiagram
    participant TEST as "Test Function"
    participant COLLECTIVE as "Custom Collective"
    participant PROGRAM as "MSCCLProgram"
    participant CHECK as "Check() Function"
    
    TEST->>COLLECTIVE: init_buffers()
    COLLECTIVE->>TEST: Initial buffer state
    TEST->>PROGRAM: Create MSCCLProgram context
    TEST->>PROGRAM: Define operations (copy, reduce)
    TEST->>CHECK: assert Check()
    CHECK->>COLLECTIVE: call check(prog)
    COLLECTIVE->>CHECK: validation result
    CHECK->>TEST: assertion pass/fail
```

The test execution validates both the operational semantics and the final correctness of algorithms defined using MSCCLang.

Sources: [tests/test_language.py:78-80](), [tests/test_language.py:89-92]()

## Development Workflows

### Interactive Development

The project supports interactive development through Jupyter notebooks, enabling algorithm exploration and performance analysis:

```mermaid
graph LR
    subgraph "Development Tools"
        JUPYTER["Jupyter Notebooks<br/>*.ipynb files"]
        CLI["msccl CLI<br/>Command-line tools"]
        PYTHON["Python Scripts<br/>Direct API usage"]
    end
    
    subgraph "Development Activities"
        ALGO_DEV["Algorithm Development<br/>MSCCLang programming"]
        PERF_ANALYSIS["Performance Analysis<br/>solve_all_latency_bandwidth_tradeoffs"]
        SYNTHESIS["Algorithm Synthesis<br/>Z3 solver integration"]
    end
    
    subgraph "Validation"
        TESTING["Test Execution<br/>pytest test_language.py"]
        CORRECTNESS["Correctness Checking<br/>Check() assertions"]
        XML_GEN["XML Generation<br/>NCCL compatibility"]
    end
    
    JUPYTER --> ALGO_DEV
    CLI --> SYNTHESIS
    PYTHON --> PERF_ANALYSIS
    
    ALGO_DEV --> TESTING
    PERF_ANALYSIS --> CORRECTNESS
    SYNTHESIS --> XML_GEN
```

### Algorithm Development Cycle

The typical development workflow involves:

1. **Algorithm Definition**: Using MSCCLProgram context manager to define collective operations
2. **Topology Setup**: Configuring network topology (DGX1, fully connected, custom)
3. **Validation**: Running correctness checks and performance analysis
4. **Optimization**: Tuning parameters like chunk size, steps, and rounds

Sources: [examples/dgx1_allgather.ipynb:30-51](), [examples/dgx1_allgather.ipynb:125-164]()

### Performance Analysis Tools

The development environment includes sophisticated performance analysis capabilities:

- **Algorithm Synthesis**: Automated generation using Z3 constraint solver
- **Pareto Optimization**: Filtering non-optimal algorithms
- **Trade-off Analysis**: Balancing latency vs bandwidth efficiency

Performance analysis functions like `solve_all_latency_bandwidth_tradeoffs()` systematically explore the algorithm design space to find optimal solutions for different input sizes.

Sources: [examples/dgx1_allgather.ipynb:274-276](), [examples/dgx1_allgather.ipynb:297-299]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dockerfiles/Dockerfile](dockerfiles/Dockerfile)
- [examples/dgx1_allgather.ipynb](examples/dgx1_allgather.ipynb)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document covers the development environment setup for MSCCL-tools, including dependencies, Docker containerization, local development configuration, and integration with external systems. For information about using the development tools to create algorithms, see [Algorithm Development](#4). For details about the testing framework and CI/CD processes, see [Testing Framework](#6.2) and [Continuous Integration](#6.3).

## Dependencies and Package Structure

MSCCL-tools is packaged as a Python library with specific external dependencies required for algorithm synthesis, graph analysis, and XML processing. The package structure supports both command-line usage and programmatic integration.

### Core Dependencies Architecture

```mermaid
graph TD
    subgraph "MSCCL Package"
        SETUP["setup.py<br/>Package Definition"]
        MAIN["msccl.__main__<br/>CLI Entry Point"]
        LAUNCHER["msccl_ndv2_launcher.sh<br/>NDv2 Script"]
    end
    
    subgraph "Core Dependencies"
        Z3["z3-solver<br/>SMT Constraint Solving"]
        ARGCOMPLETE["argcomplete<br/>CLI Auto-completion"]
        LXML["lxml<br/>XML Processing"]
        HUMANFRIENDLY["humanfriendly<br/>Output Formatting"]
        TABULATE["tabulate<br/>Table Display"]
        IGRAPH["igraph<br/>Graph Analysis"]
    end
    
    subgraph "Development Dependencies"
        PYTEST["pytest<br/>Test Framework"]
        PYTESTCOV["pytest-cov<br/>Coverage Analysis"]
        PYTESTXDIST["pytest-xdist<br/>Parallel Testing"]
        DATACLASSES["dataclasses<br/>Python < 3.7 Support"]
    end
    
    subgraph "External Integration"
        PYTORCH["PyTorch Framework<br/>ML Integration"]
        NCCL["NCCL/MSCCL Runtime<br/>GPU Communication"]
        MPI["OpenMPI<br/>Multi-node Communication"]
    end
    
    SETUP --> Z3
    SETUP --> ARGCOMPLETE
    SETUP --> LXML
    SETUP --> HUMANFRIENDLY
    SETUP --> TABULATE
    SETUP --> IGRAPH
    
    MAIN --> Z3
    MAIN --> ARGCOMPLETE
    
    PYTEST --> PYTESTCOV
    PYTEST --> PYTESTXDIST
    
    SETUP -.-> PYTORCH
    PYTORCH -.-> NCCL
    NCCL -.-> MPI
```

Sources: [setup.py:18-26](), [requirements.txt:1-10]()

The package defines console script entry points that enable the `msccl` command-line interface. The `setup.py` configuration establishes version `2.3.0` and requires Python `>=3.6` with conditional `dataclasses` support for older Python versions.

| Dependency | Purpose | Used By |
|------------|---------|---------|
| `z3-solver` | SMT constraint solving for algorithm synthesis | Synthesis engine, optimization |
| `argcomplete` | Command-line auto-completion | CLI interface |
| `lxml` | XML parsing and generation | MSCCL-IR output, NCCL integration |
| `humanfriendly` | Human-readable output formatting | CLI reporting |
| `tabulate` | Table formatting for results | Performance analysis display |
| `igraph` | Graph algorithms and analysis | Topology analysis, routing |

Sources: [setup.py:18-26](), [requirements.txt:1-6]()

## Docker Development Environment

The Docker environment provides a complete development stack with PyTorch, MSCCL runtime, and all required dependencies pre-configured. This containerized approach ensures consistent development environments across different host systems.

### Docker Container Architecture

```mermaid
graph TD
    subgraph "Base Image"
        PYTORCH_BASE["pytorch/pytorch:1.9.0-cuda11.1-cudnn8-devel<br/>CUDA-enabled PyTorch"]
    end
    
    subgraph "System Dependencies"
        BUILD_TOOLS["build-essential, cmake, g++<br/>Compilation Tools"]
        SSH_TOOLS["openssh-client, openssh-server<br/>Remote Access"]
        NET_TOOLS["net-tools, pdsh, curl<br/>Networking Utilities"]
        DEV_TOOLS["vim, wget, perl, unzip<br/>Development Tools"]
    end
    
    subgraph "MPI Installation"
        OPENMPI_DOWNLOAD["OpenMPI 4.0.1<br/>Source Download"]
        OPENMPI_BUILD["./configure --enable-orterun-prefix-by-default<br/>make -j install"]
    end
    
    subgraph "MSCCL Integration"
        PYTORCH_CLONE["PyTorch v1.9.0 Clone<br/>Git Checkout"]
        NCCL_REPLACEMENT["Replace NCCL with MSCCL<br/>Submodule Update"]
        PYTORCH_BUILD["PyTorch Compilation<br/>MSCCL Runtime"]
        MSCCL_INSTALL["MSCCL Library<br/>python setup.py install"]
    end
    
    subgraph "Additional Tools"
        INSPECTOR_TOPO["inspector-topo<br/>Topology Detection"]
        IBVERBS["libibverbs-dev, libnuma-dev<br/>InfiniBand Support"]
    end
    
    PYTORCH_BASE --> BUILD_TOOLS
    BUILD_TOOLS --> SSH_TOOLS
    SSH_TOOLS --> NET_TOOLS
    NET_TOOLS --> DEV_TOOLS
    
    DEV_TOOLS --> OPENMPI_DOWNLOAD
    OPENMPI_DOWNLOAD --> OPENMPI_BUILD
    
    OPENMPI_BUILD --> PYTORCH_CLONE
    PYTORCH_CLONE --> NCCL_REPLACEMENT
    NCCL_REPLACEMENT --> PYTORCH_BUILD
    PYTORCH_BUILD --> MSCCL_INSTALL
    
    MSCCL_INSTALL --> INSPECTOR_TOPO
    INSPECTOR_TOPO --> IBVERBS
```

Sources: [dockerfiles/Dockerfile:1-97]()

The Docker build process performs several critical integration steps:

1. **PyTorch Uninstall and Rebuild**: The container removes the pre-installed PyTorch and rebuilds it with MSCCL integration [dockerfiles/Dockerfile:57-80]()
2. **NCCL to MSCCL Substitution**: Git submodule configuration is modified to replace NVIDIA NCCL with Microsoft MSCCL [dockerfiles/Dockerfile:70-73]()
3. **MSCCL Runtime Integration**: PyTorch is patched and recompiled to include MSCCL communication backend [dockerfiles/Dockerfile:77-78]()

The environment variables and build configuration ensure compatibility:
- `CMAKE_PREFIX_PATH=/opt/conda` for conda environment integration [dockerfiles/Dockerfile:63]()
- `PIP_VERSION=20.1.1` for compatibility with azureml dependencies [dockerfiles/Dockerfile:35-36]()

Sources: [dockerfiles/Dockerfile:63](), [dockerfiles/Dockerfile:35-36]()

## Local Development Setup

For local development without Docker, the package can be installed in editable mode using the requirements specification. The development workflow supports both algorithm development and framework contribution.

### Installation and Configuration

The package supports editable installation for development:

```bash
pip install -e .
```

This configuration is specified in [requirements.txt:10]() and enables live code changes without reinstallation.

### Development Dependencies

Development-specific dependencies extend the core package requirements:

| Package | Purpose | Configuration |
|---------|---------|---------------|
| `pytest` | Test execution framework | Supports test discovery and execution |
| `pytest-cov` | Code coverage analysis | Generates coverage reports |
| `pytest-xdist` | Parallel test execution | Enables distributed testing |

Sources: [requirements.txt:7-9]()

### Integration Components

The development environment integrates with several external systems that must be configured for full functionality:

1. **Z3 SMT Solver**: Required for constraint-based algorithm synthesis
2. **igraph**: Used for graph-theoretic analysis of network topologies
3. **PyTorch Integration**: Optional but recommended for ML framework compatibility

## Jupyter Notebook Development

The examples directory contains Jupyter notebooks that demonstrate algorithm development workflows. These notebooks serve as both documentation and interactive development environments.

### Example Notebook Structure

```mermaid
graph LR
    subgraph "Notebook Components"
        TOPOLOGY["Topology Definition<br/>dgx1() topology"]
        COLLECTIVE["Collective Specification<br/>allgather() collective"]
        SYNTHESIS["Algorithm Synthesis<br/>solve_instance()"]
        ANALYSIS["Performance Analysis<br/>solve_all_latency_bandwidth_tradeoffs()"]
        OPTIMIZATION["Pareto Optimization<br/>prune_pareto_optimal()"]
    end
    
    subgraph "MSCCL Imports"
        MSCCL_TOPO["msccl.topologies<br/>Network Definitions"]
        MSCCL_COLL["msccl.collectives<br/>Communication Patterns"]
        MSCCL_STRAT["msccl.strategies<br/>Synthesis Algorithms"]
        MSCCL_INST["msccl.instance<br/>Problem Instances"]
    end
    
    TOPOLOGY --> MSCCL_TOPO
    COLLECTIVE --> MSCCL_COLL
    SYNTHESIS --> MSCCL_STRAT
    SYNTHESIS --> MSCCL_INST
    ANALYSIS --> MSCCL_STRAT
    OPTIMIZATION --> MSCCL_STRAT
```

Sources: [examples/dgx1_allgather.ipynb:31-34](), [examples/dgx1_allgather.ipynb:50-51](), [examples/dgx1_allgather.ipynb:137-139]()

The notebook demonstrates the complete algorithm development workflow:
- Topology instantiation using `dgx1()` function [examples/dgx1_allgather.ipynb:33]()
- Collective definition with `allgather(topology.num_nodes())` [examples/dgx1_allgather.ipynb:51]()
- Synthesis using `solve_instance(topology, collective, Instance())` [examples/dgx1_allgather.ipynb:139]()
- Performance analysis with latency-bandwidth tradeoff exploration [examples/dgx1_allgather.ipynb:274-275]()

Sources: [examples/dgx1_allgather.ipynb:33](), [examples/dgx1_allgather.ipynb:51](), [examples/dgx1_allgather.ipynb:139](), [examples/dgx1_allgather.ipynb:274-275]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_autosynth.py](tests/test_autosynth.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_language.py](tests/test_language.py)

</details>



This document covers the testing infrastructure for MSCCL-tools, including the test suite organization, testing utilities, and guidelines for running and writing tests. The testing framework validates the core functionality of MSCCLang programs, AutoSynth engine, and command-line tools.

For information about setting up the development environment, see [Development Environment](#6.1). For details about the CI/CD pipeline, see [Continuous Integration](#6.3).

## Test Organization and Structure

The MSCCL-tools test suite is organized into three main categories, each targeting different system components:

### Test File Structure

```mermaid
graph TB
    subgraph "Test Categories"
        AUTO["test_autosynth.py<br/>AutoSynth & Registry Tests"]
        LANG["test_language.py<br/>MSCCLang & Program Tests"]
        CLI["test_cli.py<br/>Command Line Interface Tests"]
    end
    
    subgraph "Core Systems Under Test"
        INIT["msccl.init()"]
        REGISTRY["synthesis_plans Registry"]
        MSCCLPROG["MSCCLProgram"]
        COLLECTIVES["Collective Operations"]
        CMDLINE["CLI Commands"]
    end
    
    subgraph "Test Infrastructure"
        PYTEST["pytest Framework"]
        FIXTURES["Custom Fixtures"]
        UTILITIES["Test Utilities"]
    end
    
    AUTO --> INIT
    AUTO --> REGISTRY
    LANG --> MSCCLPROG
    LANG --> COLLECTIVES
    CLI --> CMDLINE
    
    AUTO --> PYTEST
    LANG --> PYTEST
    CLI --> PYTEST
    
    PYTEST --> FIXTURES
    PYTEST --> UTILITIES
```

**Sources:** [tests/test_autosynth.py:1-46](), [tests/test_language.py:1-290](), [tests/test_cli.py:1-136]()

### Test Categories

| Test File | Primary Focus | Key Test Functions |
|-----------|---------------|-------------------|
| `test_autosynth.py` | AutoSynth engine, plan registration | `test_msccl_init()`, `test_register_plan()` |
| `test_language.py` | MSCCLang DSL, program compilation | `test_send()`, `test_allreduce()`, `test_instruction_fusion()` |
| `test_cli.py` | Command-line interface, file I/O | `test_solve_instance()`, `test_ncclize()`, `test_distribute_alltoall_greedy()` |

## AutoSynth and Registry Testing

The AutoSynth testing validates the automatic algorithm selection engine and synthesis plan registration system.

### AutoSynth Test Flow

```mermaid
sequenceDiagram
    participant Test as "test_msccl_init()"
    participant Init as "msccl.init()"
    participant AutoSynth as "AutoSynth Engine"
    participant Env as "Environment Variables"
    participant Capsys as "pytest capsys fixture"
    
    Test->>Init: "msccl.init('not_a_machine_type', 4, ('alltoall', 0))"
    Init->>AutoSynth: "select plans for invalid machine type"
    AutoSynth->>Test: "No plan found"
    Test->>Capsys: "capsys.readouterr()"
    Capsys->>Test: "captured output contains 'No plan found'"
    
    Test->>Init: "msccl.init('ndv2', 2, ('alltoall', '1MB'))"
    Init->>AutoSynth: "select plans for ndv2 machine"
    AutoSynth->>Env: "set MSCCL_CONFIG, NCCL_ALGO"
    AutoSynth->>Test: "synthesize_ndv2_relay_alltoall selected"
    Test->>Env: "assert environment variables set correctly"
```

**Sources:** [tests/test_autosynth.py:10-36]()

### Registry Testing

The `test_register_plan()` function validates the synthesis plan registration decorator:

```mermaid
graph TD
    subgraph "Plan Registration Test"
        DECORATOR["@register_synthesis_plan"]
        METADATA["Plan Metadata"]
        FUNCTION["dummy_plan(m, s)"]
    end
    
    subgraph "Test Scenarios"
        SINGLE["Single Machine Type<br/>'fancy_machine'"]
        MULTI["Multiple Machine Types<br/>['m1', 'm2']"]
        SIZES["Size Ranges<br/>(0, '4MB'), ('1GiB', None)"]
    end
    
    DECORATOR --> METADATA
    METADATA --> FUNCTION
    
    DECORATOR --> SINGLE
    DECORATOR --> MULTI
    DECORATOR --> SIZES
```

**Sources:** [tests/test_autosynth.py:38-45]()

## MSCCLang and Program Testing

The language testing suite validates MSCCLang DSL functionality, program compilation, and collective operation correctness.

### Custom Collective Classes

The test suite defines custom collective classes for testing specific scenarios:

```mermaid
classDiagram
    class Collective {
        +init_buffers()
        +check(prog)
    }
    
    class Send {
        +init_buffers() Buffer[]
        +check(prog) bool
    }
    
    class Reduce {
        +init_buffers() Buffer[]
        +check(prog) bool
    }
    
    class AllReduce {
        <<built-in>>
    }
    
    class AllGather {
        <<built-in>>
    }
    
    Collective <|-- Send
    Collective <|-- Reduce
    Collective <|-- AllReduce
    Collective <|-- AllGather
    
    note for Send "Tests data movement:\nchunk(0, input, 0) → rank 2 output"
    note for Reduce "Tests reduction:\nReduce chunks from all ranks"
```

**Sources:** [tests/test_language.py:12-69]()

### MSCCLProgram Testing Flow

```mermaid
graph TD
    subgraph "Program Creation"
        CONTEXT["MSCCLProgram context manager"]
        TOPOLOGY["Topology (line, fully_connected)"]
        COLLECTIVE["Collective instance"]
    end
    
    subgraph "Program Operations"
        CHUNK["chunk() references"]
        COPY["copy() operations"]
        REDUCE["reduce() operations"]
    end
    
    subgraph "Validation"
        CHECK["Check() function"]
        XML["XML() generation"]
        LOWER["prgm.lower()"]
    end
    
    CONTEXT --> TOPOLOGY
    CONTEXT --> COLLECTIVE
    TOPOLOGY --> CHUNK
    COLLECTIVE --> CHUNK
    
    CHUNK --> COPY
    CHUNK --> REDUCE
    
    COPY --> CHECK
    REDUCE --> CHECK
    CHECK --> XML
    XML --> LOWER
```

**Sources:** [tests/test_language.py:71-117](), [tests/test_language.py:134-151]()

### Advanced Feature Testing

The test suite covers advanced MSCCLang features:

| Feature | Test Function | Key Validation |
|---------|---------------|----------------|
| Instruction Fusion | `test_instruction_fusion()` | `recv_reduce_send`, `recv_copy_send` instructions |
| Threadblock Policy | `test_illegal_tb_assignment()` | Manual threadblock assignment validation |
| Program Replication | `test_replication()` | Multiple instances scaling |
| Scratch Buffers | `test_scratch_buffers()` | Buffer index management |

**Sources:** [tests/test_language.py:188-238]()

## Command Line Interface Testing

The CLI testing validates all command-line tools and their file I/O operations using a temporary directory pattern.

### CLI Test Infrastructure

```mermaid
graph TD
    subgraph "Test Utilities"
        TEMPDIR["in_tempdir context manager"]
        SYSTEM["os.system() calls"]
        EXISTS["os.path.exists() validation"]
    end
    
    subgraph "CLI Commands Tested"
        SOLVE["msccl solve"]
        NCCLIZE["msccl ncclize"]
        ANALYZE["msccl analyze"]
        DISTRIBUTE["msccl distribute"]
        COMPOSE["msccl compose"]
    end
    
    subgraph "Output Validation"
        JSON["Algorithm JSON files"]
        XML["MSCCL XML files"]
        REPORTS["Analysis reports"]
    end
    
    TEMPDIR --> SYSTEM
    SYSTEM --> SOLVE
    SYSTEM --> NCCLIZE
    SYSTEM --> ANALYZE
    SYSTEM --> DISTRIBUTE
    SYSTEM --> COMPOSE
    
    SOLVE --> JSON
    NCCLIZE --> XML
    ANALYZE --> REPORTS
    
    EXISTS --> JSON
    EXISTS --> XML
    EXISTS --> REPORTS
```

**Sources:** [tests/test_cli.py:13-24](), [tests/test_cli.py:26-28]()

### CLI Test Coverage

The CLI tests cover comprehensive scenarios:

```mermaid
graph LR
    subgraph "Solve Commands"
        INSTANCE["solve instance"]
        LEAST["solve least-steps"]
        PARETO["solve pareto-optimal"]
    end
    
    subgraph "Processing Commands"
        NCCLIZE["ncclize"]
        ANALYZE["analyze rounds/isomorphisms"]
        DISTRIBUTE["distribute alltoall-*"]
        COMPOSE["compose allreduce"]
    end
    
    subgraph "File Formats"
        CUSTOM_TOPO["Custom topology files"]
        CUSTOM_COLL["Custom collective files"]
        OUTPUT_JSON["Output JSON algorithms"]
        OUTPUT_XML["Output MSCCL XML"]
    end
    
    INSTANCE --> NCCLIZE
    LEAST --> ANALYZE
    PARETO --> DISTRIBUTE
    
    NCCLIZE --> OUTPUT_XML
    DISTRIBUTE --> OUTPUT_JSON
    COMPOSE --> OUTPUT_JSON
    
    CUSTOM_TOPO --> INSTANCE
    CUSTOM_COLL --> INSTANCE
```

**Sources:** [tests/test_cli.py:36-136]()

## Test Utilities and Fixtures

### Core Testing Utilities

| Utility | Purpose | Usage |
|---------|---------|-------|
| `capsys` | Capture stdout/stderr | Validate `msccl.init()` output messages |
| `in_tempdir` | Temporary directory context | Isolate file I/O for CLI tests |
| `_check_ncclizes()` | Validate XML conversion | Ensure algorithm files convert to MSCCL XML |
| `Check()` | Validate program correctness | Verify collective operation semantics |
| `XML()` | Generate XML output | Test program compilation pipeline |

**Sources:** [tests/test_autosynth.py:10-15](), [tests/test_cli.py:13-28](), [tests/test_language.py:80-92]()

### Custom Assertions and Validation

The test framework includes specialized validation functions:

```mermaid
graph TD
    subgraph "Validation Functions"
        CHECK["Check() - MSCCLang programs"]
        BUFFER["Buffer state validation"]
        CHUNK["Chunk correctness"]
        XML["XML generation"]
    end
    
    subgraph "Environment Validation"
        ENV_VARS["Environment variable checks"]
        FILE_EXISTS["File existence validation"]
        OUTPUT_CONTENT["Output content verification"]
    end
    
    subgraph "Program Structure"
        INSTRUCTION["Instruction sequence validation"]
        THREADBLOCK["Threadblock assignment"]
        FUSION["Instruction fusion verification"]
    end
    
    CHECK --> BUFFER
    CHECK --> CHUNK
    BUFFER --> XML
    
    ENV_VARS --> FILE_EXISTS
    FILE_EXISTS --> OUTPUT_CONTENT
    
    INSTRUCTION --> THREADBLOCK
    THREADBLOCK --> FUSION
```

**Sources:** [tests/test_language.py:30-39](), [tests/test_language.py:58-69](), [tests/test_autosynth.py:11-22]()

## Running Tests

### Basic Test Execution

Tests use the pytest framework and can be run with standard pytest commands:

```bash
# Run all tests
pytest tests/

# Run specific test categories
pytest tests/test_autosynth.py
pytest tests/test_language.py  
pytest tests/test_cli.py

# Run with verbose output
pytest -v tests/

# Run specific test functions
pytest tests/test_autosynth.py::test_msccl_init
```

### Test Dependencies

The testing framework requires:

- `pytest` for test execution and fixtures
- `tempfile` and `shutil` for temporary directory management
- Environment variable manipulation capabilities
- Access to `msccl` CLI tools and Python modules

**Sources:** [tests/test_autosynth.py:4-7](), [tests/test_cli.py:8-11](), [tests/test_language.py:4-10]()

## Writing New Tests

### Adding AutoSynth Tests

When adding new AutoSynth functionality:

1. Use the `capsys` fixture to capture output
2. Test both success and failure scenarios
3. Validate environment variable configuration
4. Test synthesis plan registration with various metadata configurations

### Adding Language Tests

For new MSCCLang features:

1. Create custom collective classes if needed with `init_buffers()` and `check()` methods
2. Use `MSCCLProgram` context manager for program definition
3. Validate with `Check()` and optionally `XML()` for compilation testing
4. Test both functional correctness and edge cases

### Adding CLI Tests

For new CLI commands:

1. Use `in_tempdir` context manager for file isolation
2. Test command success/failure with `os.system()` return codes
3. Validate output file existence and format
4. Use `_check_ncclizes()` for XML conversion validation

**Sources:** [tests/test_autosynth.py:38-45](), [tests/test_language.py:71-81](), [tests/test_cli.py:36-44]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.gitignore](.gitignore)

</details>



This document covers the continuous integration (CI) and continuous deployment (CD) pipeline for the MSCCL-tools project. It explains the GitHub Actions workflows, testing procedures, coverage requirements, and contribution guidelines that ensure code quality and reliability.

For information about the test framework itself and how to write tests, see [Testing Framework](#6.2). For setting up the development environment, see [Development Environment](#6.1).

## GitHub Actions Workflow

The MSCCL-tools project uses GitHub Actions for continuous integration, configured through a single workflow file that handles all automated testing and validation.

### Workflow Configuration

The primary CI workflow is defined in [`.github/workflows/tests.yaml:1-31`]() and provides comprehensive testing across multiple Python versions.

```mermaid
graph TB
    subgraph "GitHub Events"
        PUSH["push event<br/>Any branch"]
        PR["pull_request event<br/>Target: main branch"]
    end
    
    subgraph "Workflow: Tests"
        TRIGGER["Workflow Trigger<br/>name: Tests"]
        STRATEGY["Strategy Matrix<br/>python-version: [3.6, 3.7, 3.8, 3.9]"]
        RUNNER["Runner<br/>runs-on: ubuntu-latest"]
    end
    
    subgraph "Job Execution"
        CHECKOUT["actions/checkout@v2<br/>Repository Code"]
        PYTHON_SETUP["actions/setup-python@v2<br/>Python Environment"]
        INSTALL["pip install<br/>requirements.txt"]
        PYTEST["pytest execution<br/>90% coverage requirement"]
    end
    
    PUSH --> TRIGGER
    PR --> TRIGGER
    TRIGGER --> STRATEGY
    STRATEGY --> RUNNER
    RUNNER --> CHECKOUT
    CHECKOUT --> PYTHON_SETUP
    PYTHON_SETUP --> INSTALL
    INSTALL --> PYTEST
```

**Sources:** [`.github/workflows/tests.yaml:1-31`]()

### Matrix Testing Strategy

The CI system employs a matrix strategy to ensure compatibility across multiple Python versions:

| Python Version | Runner OS | Purpose |
|----------------|-----------|---------|
| 3.6 | ubuntu-latest | Legacy compatibility |
| 3.7 | ubuntu-latest | Stable release support |
| 3.8 | ubuntu-latest | Current stable |
| 3.9 | ubuntu-latest | Latest supported |

This matrix configuration is defined in [`.github/workflows/tests.yaml:12-14`]() and ensures that MSCCL-tools works correctly across the supported Python ecosystem.

**Sources:** [`.github/workflows/tests.yaml:12-16`]()

## Test Execution Pipeline

The CI pipeline follows a standardized sequence of steps for each matrix configuration, ensuring consistent and reliable testing.

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions"
    participant Runner as "ubuntu-latest Runner"
    participant Setup as "Environment Setup"
    participant Deps as "Dependency Manager"
    participant Tests as "Test Runner"
    
    GH->>Runner: "Allocate matrix job"
    Runner->>Setup: "actions/setup-python@v2"
    Setup->>Setup: "Configure Python ${{ matrix.python-version }}"
    
    Runner->>Deps: "pip install --upgrade pip"
    Deps->>Deps: "pip install -r requirements.txt"
    
    Runner->>Tests: "pytest execution"
    Tests->>Tests: "Run test suite"
    Tests->>Tests: "Check coverage >= 90%"
    Tests->>GH: "Report results"
```

**Sources:** [`.github/workflows/tests.yaml:18-31`]()

### Dependency Installation

The workflow installs dependencies using the standard Python package management approach:

1. **pip upgrade**: [`.github/workflows/tests.yaml:26`]() - Ensures latest pip version
2. **requirements.txt**: [`.github/workflows/tests.yaml:27`]() - Installs all project dependencies

This two-step process ensures that all necessary dependencies for testing are available, including development tools like `pytest` and coverage analysis tools.

**Sources:** [`.github/workflows/tests.yaml:24-27`]()

## Coverage Requirements

The CI system enforces a minimum code coverage threshold to maintain code quality standards.

### Coverage Threshold

The workflow configuration in [`.github/workflows/tests.yaml:28-30`]() requires at least 90% code coverage for all tests to pass. This high threshold ensures that:

- New features include comprehensive tests
- Existing functionality remains well-tested
- Regressions are caught early in the development cycle

### Coverage Artifacts

Coverage reports and related artifacts are excluded from version control through [`.gitignore:44-56`](), including:

- `htmlcov/` - HTML coverage reports
- `.coverage` - Coverage data files
- `coverage.xml` - XML coverage reports
- `.pytest_cache/` - Pytest cache files

**Sources:** [`.github/workflows/tests.yaml:28-30`](), [`.gitignore:44-56`]()

## Contribution Workflow

The CI system supports a standard GitHub contribution workflow with automated validation.

```mermaid
graph LR
    subgraph "Developer Workflow"
        FORK["Fork Repository"]
        BRANCH["Create Feature Branch"]
        COMMIT["Make Changes"]
        PUSH["Push to Fork"]
    end
    
    subgraph "GitHub Integration"
        PR["Create Pull Request<br/>Target: main"]
        CI_TRIGGER["CI Workflow Triggered<br/>pull_request event"]
    end
    
    subgraph "Automated Validation"
        MATRIX["Matrix Test Execution<br/>Python 3.6-3.9"]
        COVERAGE["Coverage Validation<br/>>= 90% required"]
        STATUS["Status Check<br/>Pass/Fail"]
    end
    
    subgraph "Review Process"
        REVIEW["Code Review"]
        MERGE["Merge to main"]
        DEPLOY["Post-merge CI<br/>push event"]
    end
    
    FORK --> BRANCH
    BRANCH --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    PR --> CI_TRIGGER
    CI_TRIGGER --> MATRIX
    MATRIX --> COVERAGE
    COVERAGE --> STATUS
    STATUS --> REVIEW
    REVIEW --> MERGE
    MERGE --> DEPLOY
```

**Sources:** [`.github/workflows/tests.yaml:3-6`]()

### Branch Protection

Pull requests targeting the `main` branch automatically trigger the CI workflow as specified in [`.github/workflows/tests.yaml:5-6`](). This ensures that:

- All changes are validated before merging
- The main branch remains stable
- Contributors receive immediate feedback on test failures

**Sources:** [`.github/workflows/tests.yaml:5-6`]()

## Build Artifacts and Version Control

The project maintains clean version control by excluding generated files and build artifacts.

### Excluded Artifacts

The `.gitignore` configuration excludes several categories of files from version control:

| Category | Files | Purpose |
|----------|-------|---------|
| MSCCL-specific | `*.msccl.json`, `*.msccl.xml` | Generated algorithm files |
| Python artifacts | `__pycache__/`, `*.pyc` | Compiled Python bytecode |
| Distribution | `build/`, `dist/`, `*.egg-info/` | Package build artifacts |
| Testing | `.coverage`, `htmlcov/`, `.pytest_cache/` | Test and coverage data |
| Development | `.venv/`, `.env` | Local environment files |

### MSCCL-Specific Artifacts

The configuration in [`.gitignore:1-3`]() specifically excludes MSCCL algorithm files:
- `*.msccl.json` - Algorithm definitions in JSON format
- `*.msccl.xml` - NCCL-compatible XML algorithm files

These files are typically generated during testing or development and should not be committed to the repository.

**Sources:** [`.gitignore:1-3`](), [`.gitignore:5-56`]()

## Workflow Triggers and Events

The CI system responds to specific GitHub events to provide appropriate validation coverage.

### Event Configuration

The workflow triggers are configured in [`.github/workflows/tests.yaml:3-6`]():

- **Push events**: Any push to any branch triggers testing
- **Pull request events**: PRs targeting the `main` branch trigger testing

This configuration ensures that:
- Developers get feedback on feature branches
- All changes to main are validated
- The CI system doesn't waste resources on irrelevant events

### Job Naming and Identification

Each CI job is clearly identified with the Python version being tested, as defined in [`.github/workflows/tests.yaml:16`](). This naming convention makes it easy to:
- Identify which Python version caused a failure
- Track testing progress across the matrix
- Debug version-specific issues

**Sources:** [`.github/workflows/tests.yaml:3-6`](), [`.github/workflows/tests.yaml:16`]()