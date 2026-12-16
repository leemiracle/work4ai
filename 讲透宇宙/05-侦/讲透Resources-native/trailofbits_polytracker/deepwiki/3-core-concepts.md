<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/polytracker · page 3 Core Concepts · fetched 2026-11-16 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/tdag.png](docs/img/tdag.png)
- [docs/img/tdagtree.png](docs/img/tdagtree.png)
- [docs/tdag.md](docs/tdag.md)
- [polytracker/include/polytracker/polytracker.h](polytracker/include/polytracker/polytracker.h)
- [polytracker/src/polytracker/main.cpp](polytracker/src/polytracker/main.cpp)
- [polytracker/src/polytracker/polytracker.cpp](polytracker/src/polytracker/polytracker.cpp)

</details>



This document explains the fundamental concepts and architecture of PolyTracker's taint tracking system. It covers the instrumentation process, data collection mechanisms, and analysis workflow that enable comprehensive program analysis. For specific usage instructions, see [Using PolyTracker](#4). For detailed analysis capabilities, see [Analysis Capabilities](#5).

## Taint Tracking Fundamentals

PolyTracker implements dynamic taint analysis by tracking the flow of data through a program during execution. The system assigns unique labels to input data and propagates these labels through program operations to understand data provenance and influence.

### Key Concepts

**Taint Sources**: Input data that is marked for tracking. By default, file input is tainted byte-by-byte. Environment variables `POLYTRACKER_STDIN_SOURCE` and `POLYTRACKER_TAINT_ARGV` enable additional sources.

**Taint Labels**: Unique identifiers assigned to data. Each label represents either a source byte or a derived value from operations on other labeled data.

**Taint Propagation**: The process of creating new labels when operations combine existing labeled data. PolyTracker handles both union operations (combining multiple labels) and range operations (consecutive source bytes).

**Control Flow Influence**: Detection when tainted data affects program control flow decisions, marked with the `affects_control_flow` property.

Sources: [README.md:12-38](), [docs/tdag.md:67-75](), [polytracker/src/polytracker/main.cpp:25-29]()

## Instrumentation Architecture

PolyTracker uses LLVM passes to statically instrument programs with taint tracking capabilities. The instrumentation is built on DataFlowSanitizer (DFSan) and adds PolyTracker-specific functionality.

### Instrumentation Pipeline

```mermaid
graph TB
    subgraph "Build Process"
        gclang["gclang/gclang++"]
        bitcode["LLVM Bitcode Generation"]
        extract["polytracker extract-bc"]
        opt["polytracker opt-bc"]
        instrument["polytracker instrument-bc"]
        lower["polytracker lower-bc"]
    end
    
    subgraph "LLVM Passes"
        dfsan["DataFlowSanitizer Pass"]
        polypass["PolyTracker Passes"]
        funclog["Function Logging Pass"]
        ctrlflow["Control Flow Pass"]
    end
    
    subgraph "Runtime Hooks"
        union_table["__polytracker_union_table"]
        func_entry["__polytracker_log_func_entry"]
        func_exit["__polytracker_log_func_exit"]
        branch_log["__polytracker_log_conditional_branch"]
    end
    
    gclang --> bitcode
    bitcode --> extract
    extract --> opt
    opt --> instrument
    instrument --> dfsan
    instrument --> polypass
    dfsan --> lower
    polypass --> funclog
    polypass --> ctrlflow
    funclog --> func_entry
    funclog --> func_exit
    ctrlflow --> branch_log
    polypass --> union_table
    lower --> "Instrumented Binary"
```

**DataFlowSanitizer Integration**: PolyTracker extends DFSan's shadow memory system to track label provenance beyond DFSan's limitations.

**Function Instrumentation**: The `__polytracker_log_func_entry` and `__polytracker_log_func_exit` hooks capture function call boundaries for control flow reconstruction.

**Union Operations**: The `__polytracker_union_table` function handles label combination when operations merge multiple tainted values.

Sources: [polytracker/src/polytracker/polytracker.cpp:24-46](), [polytracker/src/polytracker/main.cpp:98-159](), [README.md:95-137]()

## TDAG Data Format

The Tainted Directed Acyclic Graph (TDAG) file format stores execution traces as structured binary data. Each TDAG contains multiple sections that capture different aspects of program execution.

### TDAG Structure

```mermaid
graph TB
    subgraph "TDAG File Sections"
        header["File Header"]
        labels["Labels Section"]
        sources["Sources Section"]
        sourceidx["Source Label Index"]
        sinks["Sinks Section"]
        strings["String Table"]
        functions["Functions Section"]
        events["Events Section"]
        ctrllog["Control Flow Log"]
    end
    
    subgraph "Python Access Classes"
        tdfile["TDFile"]
        tdnodes["TDNode Types"]
        tdsource["TDSourceNode"]
        tdunion["TDUnionNode"]
        tdrange["TDRangeNode"]
    end
    
    header --> labels
    labels --> sources
    sources --> sourceidx
    sourceidx --> sinks
    sinks --> strings
    strings --> functions
    functions --> events
    events --> ctrllog
    
    tdfile --> tdnodes
    tdnodes --> tdsource
    tdnodes --> tdunion
    tdnodes --> tdrange
```

**Labels Section**: Contains the taint labels with their provenance relationships. Each label stores parent relationships and control flow influence flags.

**Sources Section**: Maps input byte offsets to their initial taint labels, enabling reconstruction of data provenance.

**Control Flow Log**: Records function entry/exit events with timestamps, allowing reconstruction of the call stack during taint propagation.

**Node Types**: Python analysis uses `TDSourceNode`, `TDUnionNode`, and `TDRangeNode` classes to represent different label types from the Labels section.

Sources: [docs/tdag.md:21-44](), [docs/tdag.md:66-87](), [polytracker/taint_dag.py:451]()

## Runtime Data Collection

During execution, the instrumented program captures taint information through the PolyTracker runtime system. The `taintdag::PolyTracker` class coordinates data collection.

### Runtime Components

```mermaid
graph LR
    subgraph "Runtime System"
        polytracker_tdag["polytracker_tdag instance"]
        shadow_memory["Shadow Memory"]
        label_storage["Label Storage"]
        file_tracking["File Tracking"]
    end
    
    subgraph "Data Collection Points"
        taint_start["taint_start()"]
        union_labels["union_labels()"]
        function_entry["function_entry()"]
        function_exit["function_exit()"]
        affects_control["affects_control_flow()"]
    end
    
    subgraph "Environment Configuration"
        polydb["POLYDB"]
        stdout_sink["POLYTRACKER_STDOUT_SINK"]
        stderr_sink["POLYTRACKER_STDERR_SINK"]
        stdin_source["POLYTRACKER_STDIN_SOURCE"]
        argv_taint["POLYTRACKER_TAINT_ARGV"]
    end
    
    taint_start --> polytracker_tdag
    union_labels --> shadow_memory
    function_entry --> label_storage
    function_exit --> label_storage
    affects_control --> label_storage
    polydb --> file_tracking
    stdout_sink --> file_tracking
    stderr_sink --> file_tracking
    stdin_source --> file_tracking
    argv_taint --> file_tracking
```

**Initialization**: The `taint_start()` function initializes the runtime system and sets up file tracking based on environment variables.

**Label Management**: The `union_labels()` method creates new labels when operations combine existing tainted data, implementing both union and range optimizations.

**Function Tracking**: The `function_entry()` and `function_exit()` methods record the call stack structure needed for analysis.

Sources: [polytracker/src/polytracker/main.cpp:150-159](), [polytracker/src/polytracker/polytracker.cpp:40-46](), [polytracker/src/polytracker/main.cpp:59-96]()

## Analysis Workflow

After execution, Python tools process the TDAG file to extract insights about program behavior. The analysis workflow connects runtime traces to high-level program understanding.

### Analysis Components

```mermaid
graph TB
    subgraph "TDAG Loading"
        tdag_file["polytracker.tdag"]
        polytrace["PolyTrackerTrace.load()"]
        tdfile_obj["TDFile object"]
    end
    
    subgraph "Core Analysis Classes"
        taint_forest["TaintForest"]
        forest_node["ForestNode"]
        input_output["InputOutputMapping"]
        cavities["CavityDetection"]
    end
    
    subgraph "Advanced Analysis"
        grammar_extract["Grammar Extraction"]
        control_flow["Control Flow Graphs"]
        visualizations["GraphViz Output"]
        datalog_rules["Datalog Rules"]
    end
    
    tdag_file --> polytrace
    polytrace --> tdfile_obj
    tdfile_obj --> taint_forest
    taint_forest --> forest_node
    tdfile_obj --> input_output
    input_output --> cavities
    
    taint_forest --> grammar_extract
    forest_node --> control_flow
    control_flow --> visualizations
    grammar_extract --> datalog_rules
```

**Trace Loading**: The `PolyTrackerTrace.load()` method memory-maps the TDAG file and provides access through the `TDFile` interface.

**Taint Forest Analysis**: The `TaintForest` class reconstructs the complete provenance tree for tainted data, with `ForestNode` objects representing individual labels.

**Input/Output Mapping**: The `InputOutputMapping` class determines which input bytes influence which output bytes, enabling precise dependency analysis.

**Advanced Capabilities**: Grammar extraction, cavity detection, and control flow analysis build on the foundational taint tracking data.

Sources: [README.md:145-167](), [README.md:175-177](), [docs/tdag.md:61-65]()

---

