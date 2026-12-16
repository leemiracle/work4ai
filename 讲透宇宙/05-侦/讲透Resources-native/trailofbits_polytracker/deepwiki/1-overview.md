<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/polytracker · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/tdag.png](docs/img/tdag.png)
- [docs/img/tdagtree.png](docs/img/tdagtree.png)
- [docs/tdag.md](docs/tdag.md)

</details>



## Purpose and Scope

PolyTracker is a dynamic information flow tracking framework that instruments programs to trace how input data propagates through execution. This document provides a comprehensive overview of PolyTracker's architecture, core components, and capabilities.

PolyTracker enables researchers and developers to:
- Track the provenance of every input byte through program execution
- Generate context-free grammars from parser behavior
- Perform input-output mapping analysis 
- Detect program "cavities" (input regions that don't affect output)
- Visualize control flow and data flow relationships

For specific usage instructions, see [Quick Start Guide](#2.2). For detailed analysis techniques, see [Analysis Capabilities](#5). For implementation details, see [Architecture Deep Dive](#7).

## System Architecture

PolyTracker operates as a three-stage pipeline: instrumentation at build time, data collection at runtime, and offline analysis of collected traces.

```mermaid
graph TB
    subgraph "Build-Time Instrumentation"
        SRC["Source Code"] --> GCLANG["gclang/gclang++"]
        BC["Build Configuration"] --> POLYBUILD["polytracker build"]
        GCLANG --> POLYBUILD
        POLYBUILD --> BLIGHT["blight_journal.jsonl"]
        POLYBUILD --> CLEAN["Clean Binary"]
        CLEAN --> EXTRACT["polytracker extract-bc"]
        EXTRACT --> BITCODE["LLVM Bitcode"]
        BITCODE --> INSTRUMENT["polytracker instrument-bc"]
        INSTRUMENT --> PASSES["PolyTracker LLVM Passes"]
        PASSES --> DFSAN["DataFlowSanitizer"]
        DFSAN --> INSTRUMENTED["Instrumented Binary"]
    end
    
    subgraph "Runtime Data Collection"
        INSTRUMENTED --> EXEC["Program Execution"]
        INPUT["Input Files"] --> EXEC
        EXEC --> TDAG["polytracker.tdag"]
        EXEC --> SHADOW["Shadow Memory"]
        SHADOW --> TDAG
    end
    
    subgraph "Offline Analysis (Python)"
        TDAG --> TDFILE["TDFile"]
        TDFILE --> TRACE["PolyTrackerTrace"]
        TRACE --> FOREST["TaintForest"]
        TRACE --> GRAMMAR["Grammar Extraction"]
        TRACE --> MAPPING["InputOutputMapping"]
        TRACE --> CAVITIES["Cavity Detection"]
        FOREST --> VISUALIZATIONS["Control Flow Graphs"]
    end
    
    style TDAG fill:#f9f,stroke:#333,stroke-width:3px
    style PASSES fill:#e1f5fe,stroke:#333,stroke-width:2px
    style FOREST fill:#f3e5f5,stroke:#333,stroke-width:2px
```

**System Architecture Overview**
This diagram shows PolyTracker's three-layer architecture with specific code entities and file formats.

Sources: [README.md:95-137](), [polytracker/include/polytracker/passes](), [polytracker/taint_dag.py]()

## Core Components

### Instrumentation Infrastructure

PolyTracker's instrumentation system is built on LLVM infrastructure and uses several key components:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| `gclang`/`gclang++` | Compiler wrappers that embed LLVM bitcode | [polytracker/src/compiler-rt]() |
| LLVM Passes | Static instrumentation insertion | [polytracker/include/polytracker/passes]() |
| DataFlowSanitizer | Shadow memory and taint propagation | [polytracker/src/dfsan_rt]() |
| Runtime Library | Taint tracking and TDAG generation | [polytracker/src/taintdag]() |

```mermaid
graph LR
    subgraph "LLVM Pass Pipeline"
        FUNC_ENTRY["FunctionEntryPass"] --> TAINT_CREATION["TaintCreationPass"]
        TAINT_CREATION --> DFSAN_PASS["DFSanPass"]
        DFSAN_PASS --> CONTROL_FLOW["ControlFlowPass"]
    end
    
    subgraph "Runtime Components"
        DFSAN_RUNTIME["dfsan_runtime"] --> TDAG_WRITER["TDAGWriter"]
        TAINT_SOURCES["TaintSources"] --> DFSAN_RUNTIME
        TAINT_SINKS["TaintSinks"] --> DFSAN_RUNTIME
        TDAG_WRITER --> OUTPUT_FILE["outputfile.h"]
    end
    
    CONTROL_FLOW --> DFSAN_RUNTIME
```

**LLVM Instrumentation Pipeline**
Shows the specific LLVM passes and runtime components used for instrumentation.

Sources: [polytracker/include/polytracker/passes](), [polytracker/src/dfsan_rt](), [polytracker/include/taintdag/outputfile.h]()

### TDAG File Format

The Tainted Directed Acyclic Graph (TDAG) file format stores all runtime information collected during execution:

```mermaid
graph TB
    subgraph "TDAG File Structure"
        HEADER["FileHeader"] --> SOURCES_SEC["Sources Section"]
        HEADER --> LABELS_SEC["Labels Section"] 
        HEADER --> SINKS_SEC["Sinks Section"]
        HEADER --> STRINGS_SEC["String Table"]
        HEADER --> FUNCTIONS_SEC["Functions Section"]
        HEADER --> EVENTS_SEC["Events Section"]
        HEADER --> CONTROL_FLOW_SEC["Control Flow Log"]
        
        SOURCES_SEC --> SOURCE_INDEX["Source Label Index (Bitmap)"]
        LABELS_SEC --> TAINT_LABELS["taint_t storage_t"]
        CONTROL_FLOW_SEC --> FUNC_ENTRIES["Function Entry Records"]
        CONTROL_FLOW_SEC --> FUNC_EXITS["Function Exit Records"]
    end
    
    subgraph "Python Analysis Classes"
        TDFILE_CLASS["TDFile"] --> TDAG_NODES["TDRangeNode, TDUnionNode"]
        TDFILE_CLASS --> SOURCES_CLASS["TaintSource"]
        TDFILE_CLASS --> SINKS_CLASS["TaintSink"]
        TDAG_NODES --> FOREST_CLASS["TaintForest"]
    end
    
    HEADER -.-> TDFILE_CLASS
    LABELS_SEC -.-> TDAG_NODES
    SOURCES_SEC -.-> SOURCES_CLASS
```

**TDAG File Format and Python Classes**
Maps TDAG file sections to their corresponding Python analysis classes.

Sources: [docs/tdag.md:21-44](), [polytracker/taint_dag.py](), [polytracker/include/taintdag]()

## Data Flow Pipeline

PolyTracker traces data from input sources through program execution to output sinks:

```mermaid
flowchart TD
    subgraph "Input Sources"
        FILE_INPUT["File Input"] --> SOURCE_LABELS["Source Labels (uint32_t)"]
        STDIN["stdin (POLYTRACKER_STDIN_SOURCE)"] --> SOURCE_LABELS
        ARGV["argv (POLYTRACKER_TAINT_ARGV)"] --> SOURCE_LABELS
    end
    
    subgraph "Shadow Memory Operations"
        SOURCE_LABELS --> SHADOW_MEM["Shadow Memory"]
        SHADOW_MEM --> UNION_OPS["Union Operations"]
        SHADOW_MEM --> RANGE_OPS["Range Operations"]
        UNION_OPS --> INTERMEDIATE_LABELS["Intermediate Labels"]
        RANGE_OPS --> INTERMEDIATE_LABELS
    end
    
    subgraph "Control Flow Tracking"
        INTERMEDIATE_LABELS --> BRANCH_CHECK{"Affects Control Flow?"}
        BRANCH_CHECK -->|Yes| CONTROL_FLOW_FLAG["affects_control_flow = true"]
        BRANCH_CHECK -->|No| CONTINUE["Continue Propagation"]
        CONTROL_FLOW_FLAG --> CONTINUE
    end
    
    subgraph "Output Sinks"
        CONTINUE --> STDOUT_SINK["stdout (POLYTRACKER_STDOUT_SINK)"]
        CONTINUE --> STDERR_SINK["stderr (POLYTRACKER_STDERR_SINK)"]
        CONTINUE --> FILE_OUTPUT["File Output"]
    end
    
    INTERMEDIATE_LABELS --> TDAG_WRITE["Write to TDAG"]
    CONTROL_FLOW_FLAG --> TDAG_WRITE
```

**Data Flow Through PolyTracker**
Shows how taint labels flow from sources through program execution to sinks.

Sources: [docs/tdag.md:66-87](), [README.md:194-217](), [polytracker/include/taintdag/taint.h]()

## Key Data Structures

### Taint Labels

PolyTracker uses a sophisticated labeling system to track data provenance:

| Label Type | Description | Storage | Code Reference |
|------------|-------------|---------|----------------|
| Source Labels | Initial input byte labels | `uint32_t` | [polytracker/include/taintdag/taint.h]() |
| Union Labels | Combination of multiple labels | `uint64_t storage_t` | [polytracker/include/taintdag/encoding.h]() |
| Range Labels | Consecutive source bytes | Optimized storage | [polytracker/src/taintdag/encoding.cpp]() |

### Analysis Classes

The Python analysis framework provides several key classes:

```mermaid
classDiagram
    class PolyTrackerTrace {
        +load(path) PolyTrackerTrace
        +tdfile TDFile
        +taint_forest TaintForest
    }
    
    class TDFile {
        +nodes Iterator[TaintDAGNode]
        +sources List[TaintSource]
        +sinks List[TaintSink]
        +functions List[Function]
    }
    
    class TaintForest {
        +get_node(label) ForestNode
        +get_parents(node) List[ForestNode]
        +affects_control_flow Boolean
    }
    
    class TaintDAGNode {
        <<abstract>>
        +affects_control_flow Boolean
    }
    
    class TDRangeNode {
        +first uint32_t
        +last uint32_t
    }
    
    class TDUnionNode {
        +left_child TaintDAGNode
        +right_child TaintDAGNode
    }
    
    PolyTrackerTrace --> TDFile
    PolyTrackerTrace --> TaintForest
    TDFile --> TaintDAGNode
    TaintDAGNode <|-- TDRangeNode
    TaintDAGNode <|-- TDUnionNode
```

**Python Analysis Class Hierarchy**
Core classes for analyzing TDAG files and extracting taint information.

Sources: [polytracker/taint_dag.py](), [README.md:145-167]()

## Analysis Capabilities

PolyTracker provides several analysis modes through its Python API:

### Grammar Extraction
Automatically generates context-free grammars from parser execution traces by analyzing control flow patterns and function call sequences.

### Input-Output Mapping  
Maps specific input byte ranges to their corresponding output locations, enabling precise understanding of data transformations.

### Cavity Detection
Identifies "dead" regions in input files that don't affect program output, useful for understanding parser robustness and optimization opportunities.

### Visualization
Generates control flow graphs, taint flow diagrams, and other visual representations of program behavior.

Sources: [README.md:22-26](), [README.md:355-367]()

## Environment Configuration

PolyTracker accepts several environment variables for runtime configuration:

| Variable | Purpose | Default |
|----------|---------|---------|
| `POLYDB` | Output TDAG file path | `polytracker.tdag` |
| `WLLVM_ARTIFACT_STORE` | Build artifact storage | None |
| `POLYTRACKER_TAINT_ARGV` | Use argv as taint source | Disabled |
| `POLYTRACKER_STDIN_SOURCE` | Use stdin as taint source | Disabled |
| `POLYTRACKER_STDOUT_SINK` | Use stdout as taint sink | Disabled |
| `POLYTRACKER_STDERR_SINK` | Use stderr as taint sink | Disabled |

Sources: [README.md:194-217]()

This overview provides the foundation for understanding PolyTracker's architecture and capabilities. For specific implementation details, consult the referenced sections and source files.

---

