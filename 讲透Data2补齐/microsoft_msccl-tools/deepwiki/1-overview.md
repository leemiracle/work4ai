<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/msccl-tools · page 1 Overview · fetched 2026-11-22 -->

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

