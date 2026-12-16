# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [comment.h](comment.h)
- [docs/README.md](docs/README.md)
- [docs/concepts.md](docs/concepts.md)
- [docs/disassemblers.md](docs/disassemblers.md)
- [docs/version-history.md](docs/version-history.md)
- [java/ui/src/main/resources/com/google/security/zynamics/bindiff/config/bindiff.json](java/ui/src/main/resources/com/google/security/zynamics/bindiff/config/bindiff.json)
- [version.cc.in](version.cc.in)
- [version.h](version.h)

</details>



BinDiff is an open-source binary comparison tool designed to identify similarities and differences between compiled binaries. It helps security researchers analyze patches, track code changes across versions, and port analysis results between similar binaries. This page provides a high-level overview of BinDiff's architecture, core concepts, and main components.

For detailed installation instructions, see [Configuration System](#4). For information about the matching algorithms, see [Matching Algorithms](#2.4).

## What is BinDiff?

BinDiff is a diffing engine that works by analyzing the structural properties of binary files to identify corresponding functions and basic blocks even when code has been modified, optimized differently, or recompiled with different compilers. It enables users to:

- Compare binary files for x86, MIPS, ARM, PowerPC, and other architectures
- Identify identical and similar functions between different binaries
- Port function names, comments and local names from one disassembly to another
- Detect and highlight changes between two variants of the same function

BinDiff relies on a separate disassembler (such as IDA Pro, Binary Ninja, or Ghidra) to provide the initial binary analysis, which it then processes to perform its comparison.

Sources: [README.md:21-40](), [docs/disassemblers.md:1-4]()

## System Architecture

BinDiff consists of several interconnected components that work together to provide binary diffing capabilities:

```mermaid
graph TD
    subgraph "Core Components"
        DifferEngine["Differ Engine"]
        CallGraph["Call Graph Analysis"]
        FlowGraph["Flow Graph Analysis"]
        MatchingContext["Matching Context"]
        DatabaseWriter["Database Writer"]
    end
    
    subgraph "User Interfaces"
        IdaPlugin["IDA Plugin"]
        CommandLine["Command Line Interface"]
        JavaUI["Java UI"]
    end

    subgraph "Input/Output"
        BinExport["BinExport Format"]
        SQLiteDB["SQLite Database"]
    end
    
    BinExport --> DifferEngine
    DifferEngine --> CallGraph
    DifferEngine --> FlowGraph
    CallGraph --> MatchingContext
    FlowGraph --> MatchingContext
    MatchingContext --> DatabaseWriter
    DatabaseWriter --> SQLiteDB
    
    IdaPlugin --> BinExport
    IdaPlugin --> DifferEngine
    CommandLine --> DifferEngine
    SQLiteDB --> JavaUI
```

**Key Components:**

1. **Differ Engine**: The core component that orchestrates the diffing process
2. **Call Graph Analysis**: Analyzes the relationships between functions (who calls whom)
3. **Flow Graph Analysis**: Analyzes the control flow within functions
4. **Matching Context**: Manages the matching state and algorithms
5. **Database Writer**: Stores diff results for visualization and analysis
6. **User Interfaces**: IDA Plugin, Command Line, and Java UI for interacting with the system

Sources: [README.md:57-68]()

## Binary Diffing Process

The following diagram illustrates the high-level workflow of the BinDiff binary comparison process:

```mermaid
flowchart TD
    subgraph "Preparation Phase"
        ReadBinary1["Load Binary 1\n(BinExport format)"]
        ReadBinary2["Load Binary 2\n(BinExport format)"]
        CG1["Create Call Graph 1"]
        CG2["Create Call Graph 2"]
        FG1["Create Flow Graphs 1"]
        FG2["Create Flow Graphs 2"]
    end
    
    subgraph "Matching Phase"
        MatchSetup["Initialize Matching Context"]
        MatchAlgo["Apply Matching Algorithms"]
        FixedPoints["Generate Fixed Points\n(matched functions & basic blocks)"]
        CalcMetrics["Calculate Similarity & Confidence"]
    end
    
    subgraph "Result Phase"
        StoreResults["Write Results to Database"]
        Visualize["Visualize in UI"]
    end
    
    ReadBinary1 --> CG1
    ReadBinary1 --> FG1
    ReadBinary2 --> CG2
    ReadBinary2 --> FG2
    
    CG1 --> MatchSetup
    CG2 --> MatchSetup
    FG1 --> MatchSetup
    FG2 --> MatchSetup
    
    MatchSetup --> MatchAlgo
    MatchAlgo --> FixedPoints
    FixedPoints --> CalcMetrics
    
    CalcMetrics --> StoreResults
    StoreResults --> Visualize
```

**Process Steps:**
1. **Preparation**: Load the binary files in BinExport format and generate call graphs and flow graphs
2. **Matching**: Initialize the matching context and apply various matching algorithms to identify corresponding elements
3. **Results**: Calculate similarity scores and confidence values, store results, and visualize the differences

Sources: [docs/concepts.md:9-40]()

## Core Concepts

### Graph Representation

BinDiff represents binaries using two types of graphs:

1. **Call Graph**: Represents the relationships between functions (which functions call which other functions)
2. **Flow Graph**: Represents the control flow within a function (basic blocks and their connections)

Each function is assigned a signature based on:
- Number of basic blocks
- Number of edges between basic blocks
- Number of calls to sub-functions

### Matching Process

The matching process follows these general steps:

1. **Initial Matching**: Identify functions that share unique characteristics (like identical hash, name, or structure)
2. **Propagation**: Use known matches to identify additional matches in the call graph neighborhood
3. **Basic Block Matching**: For matched functions, identify corresponding basic blocks
4. **Metrics Calculation**: Calculate similarity scores and confidence values for each match

Sources: [docs/concepts.md:41-65]()

## Function and Basic Block Matching Algorithms

BinDiff uses a variety of algorithms to match functions and basic blocks between binaries:

| Algorithm Type | Examples | Confidence | Performance |
|----------------|----------|------------|-------------|
| Hash-based | Function hash matching, Name hash matching | Very high | Very good |
| Structure-based | MD index matching, Prime signature matching | High | Good |
| Reference-based | String references, Call references | Medium-High | Good |
| Position-based | Address sequence, Call sequence | Low | Good |

The algorithms are applied in sequence from highest to lowest confidence, with later algorithms only matching elements that weren't matched by earlier algorithms.

Sources: [docs/concepts.md:80-206](), [java/ui/src/main/resources/com/google/security/zynamics/bindiff/config/bindiff.json:25-93]()

## User Interfaces

BinDiff provides three main interfaces for user interaction:

```mermaid
graph TD
    subgraph "BinDiff Interfaces"
        IDA["IDA Plugin\n(ida/main_plugin.cc)"]
        CLI["Command Line Interface\n(main_portable.cc)"]
        GUI["Java UI\n(java/ui)"]
    end
    
    subgraph "Functionality"
        Export["Export Binaries\n(BinExport format)"]
        Diff["Perform Diffing"]
        Visualize["Visualize Results"]
        Port["Port Symbols & Comments"]
    end
    
    IDA --> Export
    IDA --> Diff
    IDA --> Visualize
    IDA --> Port
    
    CLI --> Diff
    
    GUI --> Visualize
    GUI --> Port
    
    Export -.-> Diff
    Diff -.-> Visualize
    Visualize -.-> Port
```

1. **IDA Pro Plugin**: Integrated directly into the IDA Pro disassembler, providing the most seamless experience
2. **Command Line Interface**: For batch processing and integration with other tools
3. **Java UI**: Standalone graphical interface for visualizing and navigating diff results

Sources: [README.md:63-68]()

## Supported Platforms and Disassemblers

BinDiff works across multiple platforms and integrates with several disassemblers:

**Platforms**:
- Windows
- Linux
- macOS

**Disassemblers**:
- IDA Pro/Home (Tier 1 support)
- IDA Freeware (Tier 2 support)
- Binary Ninja (Tier 4 support)
- Ghidra (Tier 4 support)

The integration level with each disassembler varies, with IDA Pro providing the most comprehensive experience.

Sources: [docs/disassemblers.md:8-27]()

## Version Information

BinDiff is currently maintained by Google, with the current version information defined in:

```
kBinDiffName            = "BinDiff"
kBinDiffRelease         = <major version>
kBinDiffBinExportRelease = <compatible BinExport version>
kBinDiffDetailedVersion = <detailed version info>
kBinDiffCopyright       = "(c)2004-2011 zynamics GmbH, (c)2011-2024 Google LLC."
```

Sources: [version.h:15-36](), [version.cc.in:15-39]()

## Further Reading

The original academic papers that outline the general ideas behind BinDiff:

1. Thomas Dullien and Rolf Rolles. *Graph-Based Comparison of Executable Objects* (2005)
2. Halvar Flake. *Structural Comparison of Executable Objects* (2004)

For more detailed information about specific components, see:
- [Core Components](#2) for details on the differ engine and analysis modules
- [User Interfaces](#3) for information on the different ways to interact with BinDiff
- [Matching Algorithms](#2.4) for in-depth coverage of the matching algorithms

Sources: [README.md:180-190]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [comment.h](comment.h)
- [database_writer.cc](database_writer.cc)
- [differ.cc](differ.cc)
- [differ.h](differ.h)
- [differ_test.cc](differ_test.cc)
- [docs/README.md](docs/README.md)
- [docs/concepts.md](docs/concepts.md)
- [docs/disassemblers.md](docs/disassemblers.md)
- [docs/version-history.md](docs/version-history.md)
- [flow_graph_test.cc](flow_graph_test.cc)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [ida/main_plugin.cc](ida/main_plugin.cc)
- [ida/results.cc](ida/results.cc)
- [ida/results.h](ida/results.h)
- [ida/visual_diff.cc](ida/visual_diff.cc)
- [instruction_test.cc](instruction_test.cc)
- [main_portable.cc](main_portable.cc)

</details>



This document provides a high-level overview of BinDiff's architecture, explaining the key components and how they interact. It focuses on the core engine, data flow, and integration points of the system. For information about specific components like the matching algorithms, see [Concepts and Terminology](#1.2).

## Core Architecture

BinDiff is structured as a modular system with clear separation between the core diffing engine, user interfaces, and data storage components. The architecture follows a layered approach, with the differ engine at its core, supported by specialized components for graph analysis and database operations.

### Component Overview

```mermaid
graph TD
    subgraph "Core Components"
        DifferEngine["Differ Engine"]
        CallGraph["Call Graph Analysis"]
        FlowGraph["Flow Graph Analysis"]
        MatchContext["Matching Context"]
        DatabaseWriter["Database Writer"]
    end
    
    subgraph "User Interfaces"
        IdaPlugin["IDA Plugin"]
        CommandLine["Command Line Interface"]
        JavaUI["Java UI"]
    end

    DifferEngine --> CallGraph
    DifferEngine --> FlowGraph
    DifferEngine --> MatchContext
    DifferEngine --> DatabaseWriter
    
    IdaPlugin --> DifferEngine
    CommandLine --> DifferEngine
    IdaPlugin --> JavaUI
    CommandLine --> JavaUI

    style DifferEngine fill:#f5f5f5,stroke:#333,stroke-width:2px
    style CallGraph fill:#f5f5f5,stroke:#333,stroke-width:2px
    style FlowGraph fill:#f5f5f5,stroke:#333,stroke-width:2px
    style IdaPlugin fill:#f5f5f5,stroke:#333,stroke-width:2px
    style JavaUI fill:#f5f5f5,stroke:#333,stroke-width:2px
    style DatabaseWriter fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources:
- [CMakeLists.txt:162-256]()
- [differ.cc:15-44]()
- [ida/main_plugin.cc:15-78]()
- [main_portable.cc:15-70]()

### Key Components

1. **Differ Engine**: The core component that orchestrates the binary comparison process. It manages the flow of data between different components and applies various matching algorithms to identify similarities and differences.

2. **Call Graph Analysis**: Represents and analyzes the call relationship between functions in binaries. Each vertex in the call graph represents a function, and edges represent function calls.

3. **Flow Graph Analysis**: Represents and analyzes the control flow within functions. Each vertex in a flow graph is a basic block (a sequence of instructions with a single entry and exit point), and edges represent control flow transitions.

4. **Matching Context**: Maintains the state during the diffing process, including call graphs, flow graphs, and fixed points (identified matches).

5. **Database Writer**: Handles storing the diff results in SQLite databases, which can later be used by the UI components.

Sources:
- [differ.cc:218-289]()
- [call_graph.h:15-40]()
- [flow_graph.h:15-40]()
- [match/context.h:15-40]()
- [database_writer.cc:38-100]()

## Binary Diffing Process

The core process of binary diffing in BinDiff involves several steps, from reading binary files to presenting the results to the user.

```mermaid
flowchart TD
    ReadBinaries["Read Binary Files\n(BinExport format)"] --> CreateGraphs["Create Call and\nFlow Graphs"]
    CreateGraphs --> SetupContext["Setup Matching Context"]
    SetupContext --> ApplyAlgorithms["Apply Matching Algorithms"]
    ApplyAlgorithms --> GenerateFixedPoints["Generate Fixed Points\n(matched functions & basic blocks)"]
    GenerateFixedPoints --> CalculateStatistics["Calculate Statistics\n(similarity, confidence)"]
    CalculateStatistics --> WriteResults["Write to Database"]
    WriteResults --> PresentResults["Present Results in UI"]

    style ReadBinaries fill:#f5f5f5,stroke:#333,stroke-width:2px
    style ApplyAlgorithms fill:#f5f5f5,stroke:#333,stroke-width:2px
    style GenerateFixedPoints fill:#f5f5f5,stroke:#333,stroke-width:2px
    style PresentResults fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources:
- [differ.cc:156-183]()
- [differ.cc:218-289]()
- [main_portable.cc:180-319]()
- [ida/results.cc:463-482]()

### Process Details

1. **Reading Binary Files**: BinDiff reads binary files in BinExport format, which contains disassembled code information.
   
2. **Creating Graphs**: Call graphs and flow graphs are created from the binary data, representing function call relationships and control flow within functions.

3. **Matching Algorithm Application**: A sequence of matching algorithms is applied to identify corresponding functions and basic blocks between the two binaries.

4. **Fixed Points Generation**: Matches identified by the algorithms become "fixed points" - pairs of functions or basic blocks that are considered equivalent.

5. **Statistics Calculation**: Similarity and confidence scores are calculated based on the matches found.

6. **Result Storage**: Results are written to a SQLite database for persistence and later analysis.

7. **UI Presentation**: Results can be viewed through the IDA Plugin interface or standalone Java UI.

Sources:
- [differ.cc:156-183]()
- [differ.cc:290-410]()
- [database_writer.cc:300-372]()
- [ida/main_plugin.cc:384-404]()

## Data Structures and Types

BinDiff uses several key data structures to represent binaries and their components during the diffing process.

```mermaid
classDiagram
    class CallGraph {
        +Graph graph_
        +Read(BinExport2, string)
        +GetVertex(Address)
        +GetMdIndex()
        +AttachFlowGraph(FlowGraph*)
    }
    
    class FlowGraph {
        +Graph graph_
        +CallGraph* call_graph_
        +Read(BinExport2)
        +GetVertex(Address)
        +GetMdIndex()
        +GetInstructions(Vertex)
    }
    
    class Instruction {
        +Address address_
        +uint32_t prime_
        +GetMnemonic(Cache*)
        +GetPrime()
    }
    
    class FixedPoint {
        +FlowGraph* primary
        +FlowGraph* secondary
        +GetSimilarity()
        +GetConfidence()
    }
    
    class MatchingContext {
        +CallGraph primary_call_graph_
        +CallGraph secondary_call_graph_
        +FlowGraphs primary_flow_graphs_
        +FlowGraphs secondary_flow_graphs_
        +FixedPoints fixed_points_
    }
    
    CallGraph "1" -- "*" FlowGraph : contains
    FlowGraph -- "*" Instruction : contains
    FixedPoint -- "2" FlowGraph : relates
    MatchingContext -- "2" CallGraph : contains
    MatchingContext -- "2..*" FlowGraph : contains
    MatchingContext -- "*" FixedPoint : tracks
```

Sources:
- [call_graph.h:15-40]()
- [flow_graph.h:15-40]()
- [instruction.h:15-40]()
- [fixed_points.h:15-40]()
- [match/context.h:15-40]()

### Key Data Types

1. **CallGraph**: Represents a graph where vertices are functions and edges are calls between functions.

2. **FlowGraph**: Represents a graph where vertices are basic blocks and edges are control flow transitions.

3. **Instruction**: Represents a single assembly instruction with address and mnemonic information.

4. **FixedPoint**: Represents a match between two functions or basic blocks in different binaries.

5. **MatchingContext**: Contains all the data needed during the diffing process, including call graphs, flow graphs, and fixed points.

Sources:
- [call_graph.h:15-40]()
- [flow_graph.h:15-40]()
- [instruction.cc:15-40]()
- [fixed_points.h:15-40]()
- [match/context.h:15-40]()

## User Interface Integration

BinDiff provides multiple user interfaces to accommodate different workflows, including an IDA Pro plugin, a command-line interface, and a standalone Java UI.

```mermaid
graph TD
    subgraph "Disassembler Integration"
        IDA["IDA Pro Plugin\n(bindiff_ida.so)"]
        BinaryNinja["Binary Ninja Plugin"]
        Ghidra["Ghidra Plugin"]
    end

    subgraph "Native Components"
        BinExport["BinExport\n(Format Conversion)"]
        DiffEngine["BinDiff Engine\n(differ.cc)"]
        SQLiteStorage["SQLite Storage\n(database_writer.cc)"]
    end

    subgraph "User Interface"
        JavaGUI["Java GUI\n(bindiff-ui-all.jar)"]
        CLI["Command Line\n(bindiff executable)"]
    end

    IDA --> BinExport
    BinaryNinja --> BinExport
    Ghidra --> BinExport
    
    BinExport --> DiffEngine
    DiffEngine --> SQLiteStorage
    
    IDA -- "Visual Diff" --> JavaGUI
    CLI -- "Launch UI" --> JavaGUI
    
    style DiffEngine fill:#f5f5f5,stroke:#333,stroke-width:2px
    style BinExport fill:#f5f5f5,stroke:#333,stroke-width:2px
    style IDA fill:#f5f5f5,stroke:#333,stroke-width:2px
    style JavaGUI fill:#f5f5f5,stroke:#333,stroke-width:2px
    style SQLiteStorage fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources:
- [ida/main_plugin.cc:94-146]()
- [ida/main_plugin.cc:278-309]()
- [main_portable.cc:121-167]()
- [main_portable.cc:564-572]()
- [ida/visual_diff.cc:121-150]()

### IDA Pro Plugin

The IDA Pro plugin integrates BinDiff functionality directly into the IDA Pro disassembler, allowing users to:
- Export binaries to BinExport format
- Perform diffs between binaries
- View diff results
- Port symbols and comments between binaries

The plugin communicates with the Java UI for visual diff viewing.

Sources:
- [ida/main_plugin.cc:278-309]()
- [ida/main_plugin.cc:384-404]()
- [ida/main_plugin.cc:534-637]()
- [ida/visual_diff.cc:121-150]()

### Command Line Interface

The command-line interface (`bindiff` executable) provides batch processing capabilities, allowing users to:
- Export multiple binaries
- Perform diffs between multiple binary pairs
- Generate diff reports
- Launch the Java UI

Sources:
- [main_portable.cc:506-568]()
- [main_portable.cc:169-319]()
- [main_portable.cc:346-430]()

### Java UI

The Java UI provides visualization and interactive exploration of diff results, including:
- Graph visualization of matched functions
- Side-by-side comparison of basic blocks
- Statistics and similarity metrics
- Navigation of matched and unmatched functions

Sources:
- [ida/visual_diff.cc:121-150]()
- [start_ui.cc:15-40]()

## Storage and Data Exchange

BinDiff uses several formats for data storage and exchange:

1. **BinExport**: A Protocol Buffer-based format that stores disassembled binary information, used as input to the differ.

2. **SQLite Database**: Used to store diff results, including matched functions, basic blocks, and instructions, along with similarity and confidence metrics.

3. **Results Log**: A text-based format for outputting diff results.

Sources:
- [database_writer.cc:204-293]()
- [database_writer.cc:300-372]()
- [sqlite.cc:15-40]()
- [ida/results.cc:656-700]()

### Database Schema

The SQLite database schema includes tables for:
- Metadata about the compared binaries
- File information
- Function matches
- Basic block matches
- Instruction matches
- Matching algorithms used

Sources:
- [database_writer.cc:204-293]()
- [sqlite.cc:15-40]()

## Integration and Extension Points

BinDiff is designed with several integration and extension points:

1. **Disassembler Integration**: BinDiff can integrate with different disassemblers through the BinExport format, with first-class support for IDA Pro and experimental support for Binary Ninja and Ghidra.

2. **Matching Algorithms**: The matching system is modular, allowing for the addition of new algorithms for function and basic block matching.

3. **Result Visualization**: The Java UI provides visualization of diff results, and can be launched from both the IDA plugin and command-line interface.

Sources:
- [differ.cc:15-44]()
- [match/call_graph.cc:15-40]()
- [match/flow_graph.cc:15-40]()
- [ida/visual_diff.cc:121-150]()
- [start_ui.cc:15-40]()

## Configuration System

BinDiff uses a JSON-based configuration system to control various aspects of its behavior, including:
- Algorithm selection and ordering
- Java UI settings
- Default paths and directories
- BinExport settings

Sources:
- [config.cc:15-40]()
- [config_defaults.h.in:1-40]()
- [main_portable.cc:550-562]()

## Summary

BinDiff's architecture is built around a core diffing engine that analyzes call graphs and flow graphs to identify similarities and differences between binaries. The system is modular, with clear separation between the core engine, user interfaces, and data storage components. The various integration points allow BinDiff to work with different disassemblers and provide multiple ways to view and analyze diff results.

The diffing process itself is based on a series of matching algorithms that identify corresponding functions and basic blocks, which are then used to calculate similarity and confidence metrics. Results are stored in SQLite databases and can be visualized through the Java UI or accessed through the IDA plugin.

---

# Page: Concepts and Terminology

# Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [call_graph.cc](call_graph.cc)
- [call_graph.h](call_graph.h)
- [call_graph_test.cc](call_graph_test.cc)
- [change_classifier_test.cc](change_classifier_test.cc)
- [comment.h](comment.h)
- [docs/README.md](docs/README.md)
- [docs/concepts.md](docs/concepts.md)
- [docs/disassemblers.md](docs/disassemblers.md)
- [docs/version-history.md](docs/version-history.md)
- [expression.h](expression.h)
- [flow_graph.cc](flow_graph.cc)
- [flow_graph.h](flow_graph.h)
- [graph_util.h](graph_util.h)
- [instruction.cc](instruction.cc)
- [instruction.h](instruction.h)
- [log_writer.cc](log_writer.cc)
- [prime_signature.cc](prime_signature.cc)
- [prime_signature.h](prime_signature.h)
- [prime_signature_test.cc](prime_signature_test.cc)
- [reader.cc](reader.cc)
- [reader.h](reader.h)

</details>



This document explains the key concepts and terminology used throughout BinDiff. Understanding these fundamental ideas will help you effectively use the tool for binary comparison tasks and provide context for more advanced topics discussed in other documentation. For information about the overall architecture of BinDiff, see [Architecture Overview](#1.1).

## Binary Diffing Fundamentals

Binary diffing is the process of comparing two binary files to identify similarities and differences. Unlike text diffing, which compares files line by line, binary diffing works with compiled code where the original structure has been transformed by the compilation process.

BinDiff approaches this challenge by:
1. Creating abstract representations of each binary
2. Applying graph-based algorithms to identify structural similarities 
3. Establishing matches between corresponding elements
4. Calculating similarity and confidence scores

This enables the identification of correlations even when code has been recompiled with different compilers, optimized differently, or partially modified.

Sources: [README.md:21-31](), [docs/concepts.md:17-36]()

## Core Graph Representations

BinDiff uses two primary graph structures to represent binaries:

```mermaid
graph TD
    subgraph "Binary Representations"
        Binary1["Binary 1<br>(BinExport format)"]
        Binary2["Binary 2<br>(BinExport format)"]
        
        Binary1 --> CallGraph1["Call Graph 1"]
        Binary1 --> FlowGraphs1["Flow Graphs 1"]
        Binary2 --> CallGraph2["Call Graph 2"]
        Binary2 --> FlowGraphs2["Flow Graphs 2"]
        
        CallGraph1 --> MatchingContext["MatchingContext"]
        CallGraph2 --> MatchingContext
        FlowGraphs1 --> MatchingContext
        FlowGraphs2 --> MatchingContext
        
        MatchingContext --> Matches["Matching Results<br>(Fixed Points)"]
    end
```

Diagram: Binary Diffing Process Overview

Sources: [call_graph.h:15-225](), [flow_graph.h:15-262](), [README.md:22-31]()

### Call Graph

A call graph represents the calling relationships between functions in a program. In BinDiff, call graphs are implemented as bidirectional graphs where:

- **Vertices** represent functions with properties like:
  - Function address
  - Name (original or auto-generated)
  - Demangled name (for C++ functions)
  - Library status (whether it's a library function)

- **Edges** represent function calls with properties like:
  - MD index (metric for structural similarity)
  - Flags (e.g., whether it's a duplicate call)

The call graph provides the highest-level view of a binary's structure and serves as the foundation for function matching.

Sources: [call_graph.h:33-225](), [call_graph.cc:15-543]()

### Flow Graph

A flow graph represents the control flow within a single function. In BinDiff:

- **Vertices** (basic blocks) contain:
  - Instructions
  - Prime signatures (for efficient comparison)
  - String references
  - Hash values

- **Edges** represent control flow transitions with properties like:
  - Edge type (unconditional, true/false branch, switch)
  - MD index values
  - Dominance relationship flags

Flow graphs enable detailed structural comparison of functions beyond simple call patterns.

Sources: [flow_graph.h:38-258](), [flow_graph.cc:48-715]()

```mermaid
classDiagram
    CallGraph "1" -- "*" FlowGraph : contains
    FlowGraph "1" -- "*" BasicBlock : contains
    BasicBlock -- "*" Instruction : contains
    
    class CallGraph {
        +Graph graph_
        +vertices: functions
        +edges: calls
        +Read(BinExport2, string)
        +GetVertex(Address)
        +GetMdIndex()
        +AttachFlowGraph(FlowGraph*)
    }
    
    class FlowGraph {
        +Graph graph_
        +CallGraph* call_graph_
        +vertices: basic blocks
        +edges: control flow
        +Read(BinExport2)
        +GetVertex(Address)
        +GetMdIndex()
        +GetInstructions(Vertex)
    }
    
    class BasicBlock {
        +Address address_
        +uint64_t prime_
        +instructions
        +GetHash()
    }
    
    class Instruction {
        +Address address_
        +uint32_t prime_
        +GetMnemonic(Cache*)
        +GetPrime()
    }
```

Diagram: Core Data Structure Relationships

Sources: [call_graph.h:33-225](), [flow_graph.h:38-258](), [instruction.h:27-41]()

## Key Concepts in Graph Analysis

### Basic Block

A basic block is a sequence of instructions with a single entry point and a single exit point. This means that if the first instruction in a basic block is executed, all other instructions in the block will also be executed in order (unless an exception occurs).

Basic blocks are the fundamental vertices in flow graphs and serve as the primary units for instruction-level comparison between binaries.

Sources: [flow_graph.h:38-90](), [flow_graph.cc:89-141]()

### Instruction Representation

Instructions in BinDiff are represented by:

- **Address**: The memory location of the instruction
- **Mnemonic**: The assembly operation (e.g., "mov", "add")
- **Prime Number**: A unique prime number assigned to each mnemonic type

The prime number representation allows for efficient comparison of instruction sequences and enables the creation of prime signatures for basic blocks and functions.

Sources: [instruction.h:27-41](), [instruction.cc:162-216](), [prime_signature.h:15-45]()

### MD Index (Metric Distance Index)

The MD Index is a numeric value that quantifies the structural similarity between graph elements. It considers properties such as:

- In-degree and out-degree of vertices
- Topological level (from breadth-first search)
- Connectivity patterns

MD indices are calculated for:
- Edges in both call graphs and flow graphs
- Vertices (functions and basic blocks)
- Complete graphs

The MD index is a key metric used in the matching algorithms to identify structurally similar elements between two binaries.

Sources: [graph_util.h:62-153](), [call_graph.cc:234-247](), [flow_graph.cc:510-546]()

## Matching Process

```mermaid
flowchart TD
    subgraph "Matching Process"
        InitialMatches["1. Initial Matches<br>(Names, Hash Matching)"]
        StructureMatches["2. Structure Matching<br>(MD Index, Call Graph)"]
        FlowMatches["3. Flow Graph Matching<br>(Basic Block Structure)"]
        InstructionMatches["4. Instruction Matching<br>(LCS Algorithm)"]
        
        InitialMatches --> StructureMatches
        StructureMatches --> FlowMatches
        FlowMatches --> InstructionMatches
        
        FixedPoints["Fixed Points<br>(Matched Functions)"] --> Similarity["Calculate Similarity"]
        FixedPoints --> Confidence["Calculate Confidence"]
        
        InitialMatches --> FixedPoints
        StructureMatches --> FixedPoints
        FlowMatches --> FixedPoints
        InstructionMatches --> FixedPoints
    end
```

Diagram: BinDiff Matching Process

Sources: [docs/concepts.md:40-204](), [change_classifier_test.cc:15-66]()

### Fixed Points

Fixed points are established matches between elements in the two binaries. They serve as anchor points for subsequent matching steps:

- **Function Fixed Points**: Matched pairs of functions
- **Basic Block Fixed Points**: Matched pairs of basic blocks within matched functions

BinDiff progressively builds up fixed points using various matching algorithms, with each algorithm potentially adding new fixed points based on previously established ones.

Sources: [flow_graph.h:150-157](), [reader.h:37-72]()

### Matching Algorithms

BinDiff employs multiple matching algorithms applied in sequence, from strongest to weakest:

1. **Hash Matching**: Matches functions with identical byte sequences
2. **Name Hash Matching**: Matches functions with the same names
3. **MD Index Matching**: Matches functions with similar graph structures
4. **Prime Signature Matching**: Matches functions with the same instruction sets
5. **String References**: Matches functions that reference the same strings
6. **Call Sequence Matching**: Matches functions based on call patterns

Each algorithm can be configured and prioritized in the BinDiff configuration.

Sources: [docs/concepts.md:78-203](), [docs/concepts.md:213-315]()

### Similarity and Confidence

For each match between functions or basic blocks, BinDiff calculates:

- **Similarity Score**: How structurally similar the matched elements are
- **Confidence Score**: How certain BinDiff is about the correctness of the match

These scores help users evaluate the reliability of matches and focus on the most significant differences between binaries.

Sources: [log_writer.cc:82-86](), [reader.h:90-95]()

## Change Classification

When functions are matched, BinDiff classifies the types of changes between them:

| Change Type | Symbol | Description |
|-------------|--------|-------------|
| Structural  | G      | Changes to the control flow graph structure |
| Instructions| I      | Added, removed, or modified instructions |
| Operands    | O      | Changes to instruction operands |
| Branch      | J      | Inverted branch conditions |
| Entry Point | E      | Changes to function entry points |
| Loops       | L      | Changes to loop structures |
| Calls       | C      | Changes to function calls |

These classifications help analysts quickly understand the nature and scope of changes between binary versions.

Sources: [change_classifier_test.cc:42-52]()

## Binary Analysis Integration

```mermaid
graph TD
    subgraph "Disassembler Integration"
        IDA["IDA Pro<br>Plugin"]
        BinaryNinja["Binary Ninja<br>Plugin"]
        Ghidra["Ghidra<br>Plugin"]
    end

    subgraph "BinDiff Workflow"
        BinExport["BinExport Format"]
        DiffEngine["BinDiff Engine"]
        Storage["SQLite Storage"]
    end

    subgraph "User Interfaces"
        JavaGUI["Java-based GUI"]
        CommandLine["Command Line"]
    end

    IDA --> BinExport
    BinaryNinja --> BinExport
    Ghidra --> BinExport
    
    BinExport --> DiffEngine
    DiffEngine --> Storage
    
    DiffEngine --> JavaGUI
    DiffEngine --> CommandLine
```

Diagram: BinDiff Integration with Disassemblers

Sources: [README.md:93-179](), [docs/disassemblers.md:1-29]()

### BinExport Format

BinExport is the interchange format that enables BinDiff to work with different disassemblers. It contains:

- Function and basic block information
- Control flow graphs
- Instruction data
- Names and comments

BinDiff operates on BinExport files rather than directly on the binaries themselves, providing flexibility in disassembler choice.

Sources: [flow_graph.cc:229-390](), [README.md:85-86]()

### Disassembler Integration

BinDiff integrates with various disassemblers at different support tiers:

- **Tier 1**: IDA Pro - Full integration with a plugin
- **Tier 2**: IDA Freeware - Most functionality available
- **Tier 4**: Binary Ninja and Ghidra - Basic support with manual steps required

This integration allows reverse engineers to use their preferred disassembly platform while leveraging BinDiff's comparison capabilities.

Sources: [docs/disassemblers.md:1-29](), [README.md:48-49]()

## Use Cases

BinDiff supports several key use cases in binary analysis:

1. **Vulnerability Research**: Identify security patches and understand what was fixed
2. **Malware Analysis**: Compare malware variants to understand evolution and identify common features
3. **Symbol/Comment Porting**: Transfer annotations from one version of a binary to another
4. **Change Tracking**: Track changes across binary versions, even when source code is unavailable

These capabilities make BinDiff an essential tool for reverse engineers and security researchers.

Sources: [README.md:21-41](), [README.md:184-201]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [database_writer.cc](database_writer.cc)
- [differ.cc](differ.cc)
- [differ.h](differ.h)
- [differ_test.cc](differ_test.cc)
- [flow_graph_test.cc](flow_graph_test.cc)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [ida/main_plugin.cc](ida/main_plugin.cc)
- [ida/results.cc](ida/results.cc)
- [ida/results.h](ida/results.h)
- [ida/visual_diff.cc](ida/visual_diff.cc)
- [instruction_test.cc](instruction_test.cc)
- [main_portable.cc](main_portable.cc)

</details>



This page provides an overview of the core components that make up the BinDiff engine. These components form the foundation of the binary diffing functionality and are responsible for representing, analyzing, and comparing binary code. For details about how to use the BinDiff interfaces, see [User Interfaces](#3).

## Architecture Overview

The BinDiff core functionality consists of several tightly integrated components that work together to perform binary comparison. At its heart, BinDiff uses a graph-based approach to represent binary code, applying sophisticated matching algorithms to find similarities between binaries.

```mermaid
flowchart TD
    subgraph "Core Components"
        direction TB
        Differ["Differ Engine"]
        CallGraph["Call Graph Analysis"]
        FlowGraph["Flow Graph Analysis"]
        MatchingContext["Matching Context"]
        Instructions["Instruction Representation"]
        Matching["Matching Algorithms"]
        Database["Database Writer"]
        FixedPoints["Fixed Points"]
    end
    
    Differ --> MatchingContext
    Differ --> CallGraph
    Differ --> FlowGraph
    Differ --> Database
    
    MatchingContext --> CallGraph
    MatchingContext --> FlowGraph
    MatchingContext --> FixedPoints
    
    FlowGraph --> Instructions
    
    Matching --> MatchingContext
    
    FixedPoints --> Database
```

Sources:
- [differ.h:42-44](differ.h:42-44)
- [CMakeLists.txt:162-254](CMakeLists.txt:162-254)

## Primary Components Description

### Differ Engine

The Differ Engine is the central coordinator that orchestrates the binary comparison process. It initializes the analysis structures, manages the matching process, and produces the final similarity results.

Key responsibilities:
- Coordinating the overall diffing process
- Managing the creation and application of matching algorithms
- Calculating similarity and confidence metrics

```mermaid
classDiagram
    class Differ {
        +Diff(MatchingContext*, MatchingSteps, MatchingStepsFlowGraph)
        +Read(string, CallGraph*, FlowGraphs*)
        +GetSimilarityScore()
        +GetConfidence()
    }
    
    class MatchingContext {
        +CallGraph primary_call_graph_
        +CallGraph secondary_call_graph_
        +FlowGraphs primary_flow_graphs_
        +FlowGraphs secondary_flow_graphs_
        +FixedPoints fixed_points_
        +FixedPoints new_fixed_points_
    }
    
    Differ --> MatchingContext : uses
```

Sources:
- [differ.cc:218-289](differ.cc:218-289)
- [differ.h:42-44](differ.h:42-44)

### Call Graph and Flow Graph Analysis

BinDiff represents binary code using two main graph structures:

1. **Call Graph**: A graph representation of function calls where:
   - Vertices represent functions
   - Edges represent calls between functions

2. **Flow Graph**: A graph representation of a function's internal control flow where:
   - Vertices represent basic blocks (linear sequences of instructions)
   - Edges represent control flow transitions between basic blocks

```mermaid
classDiagram
    class CallGraph {
        +Graph graph_
        +Read(BinExport2, string)
        +GetVertex(Address)
        +GetMdIndex()
        +AttachFlowGraph(FlowGraph*)
    }
    
    class FlowGraph {
        +Graph graph_
        +CallGraph* call_graph_
        +Read(BinExport2)
        +GetVertex(Address)
        +GetMdIndex()
        +GetInstructions(Vertex)
    }
    
    CallGraph "1" -- "*" FlowGraph : contains
```

Sources:
- [differ.cc:52-94](differ.cc:52-94)
- [flow_graph_test.cc:22-40](flow_graph_test.cc:22-40)

### Instruction Representation

Instructions are the atomic units of code analysis in BinDiff. The system represents instructions with:

- Address information
- Mnemonic (operation code)
- Prime number signatures for efficient comparison
- Caching mechanisms for performance

This representation allows for efficient comparison of instructions across binaries.

```mermaid
classDiagram
    class Instruction {
        +Address address_
        +uint32_t prime_
        +GetMnemonic(Cache*)
        +GetPrime()
    }
    
    class Instructions {
        +vector~Instruction~ instructions
        +ComputeLcs()
    }
    
    FlowGraph -- "*" Instruction : contains
    Instructions -- "*" Instruction : contains
```

Sources:
- [instruction_test.cc:22-100](instruction_test.cc:22-100)
- [CMakeLists.txt:177-182](CMakeLists.txt:177-182)

### Matching Algorithms

BinDiff employs a sophisticated set of matching algorithms applied in sequence to identify similarities between binaries. These algorithms operate at different levels:

1. **Function-level matching**: Identifies similar functions across binaries
2. **Basic block-level matching**: Matches individual basic blocks within matched functions
3. **Instruction-level matching**: Finds corresponding instructions within matched basic blocks

```mermaid
graph TD
    subgraph "Matching Process"
        direction TB
        FunctionMatching["Function Matching"] --> BasicBlockMatching["Basic Block Matching"]
        BasicBlockMatching --> InstructionMatching["Instruction Matching"]
    end
    
    subgraph "Function Matching Algorithms"
        FunctionHash["Function Hash Matching"]
        FunctionName["Function Name Matching"]
        CallGraphMd["Call Graph MD Index"]
        CallSequence["Call Sequence Matching"]
        FunctionInstructions["Instruction Count Matching"]
        FunctionPrime["Prime Signature Matching"]
        FunctionLoops["Loop Count Matching"]
        FunctionStrings["String References"]
    end
    
    subgraph "Basic Block Matching Algorithms"
        BBMdIndex["Basic Block MD Index"]
        BBHash["Basic Block Hash"]
        BBEdges["Edge Matching"]
        BBJumpSequence["Jump Sequence"]
        BBPrime["Prime Signature"]
        BBCallRefs["Call References"]
        BBStringRefs["String References"]
        BBSelfLoop["Self Loop Detection"]
    end
    
    FunctionMatching --> FunctionHash
    FunctionMatching --> FunctionName
    FunctionMatching --> CallGraphMd
    FunctionMatching --> CallSequence
    FunctionMatching --> FunctionInstructions
    FunctionMatching --> FunctionPrime
    FunctionMatching --> FunctionLoops
    FunctionMatching --> FunctionStrings
    
    BasicBlockMatching --> BBMdIndex
    BasicBlockMatching --> BBHash
    BasicBlockMatching --> BBEdges
    BasicBlockMatching --> BBJumpSequence
    BasicBlockMatching --> BBPrime
    BasicBlockMatching --> BBCallRefs
    BasicBlockMatching --> BBStringRefs
    BasicBlockMatching --> BBSelfLoop
```

Sources:
- [differ.cc:218-288](differ.cc:218-288)
- [CMakeLists.txt:182-240](CMakeLists.txt:182-240)

### Fixed Points

Fixed Points represent the matched elements between the two binaries being compared. They capture the mapping between:
- Functions in both binaries
- Basic blocks within matched functions
- Instructions within matched basic blocks

Fixed points form the basis for similarity calculation and are the primary output of the diffing process.

```mermaid
classDiagram
    class FixedPoint {
        +FlowGraph* primary
        +FlowGraph* secondary
        +GetSimilarity()
        +GetConfidence()
        +GetBasicBlockFixedPoints()
    }
    
    class BasicBlockFixedPoint {
        +FlowGraph::Vertex primary_vertex_
        +FlowGraph::Vertex secondary_vertex_
        +GetInstructionMatches()
    }
    
    class InstructionMatch {
        +Instruction* primary
        +Instruction* secondary
    }
    
    FixedPoint -- "*" BasicBlockFixedPoint : contains
    BasicBlockFixedPoint -- "*" InstructionMatch : contains
```

Sources:
- [CMakeLists.txt:172-175](CMakeLists.txt:172-175)
- [differ.cc:332-389](differ.cc:332-389)

### Database System

The Database Writer component is responsible for persisting diffing results to disk in a format that can be accessed by the UI components and IDA Pro plugin. The system uses SQLite as its storage backend.

```mermaid
classDiagram
    class DatabaseWriter {
        +Write(CallGraph, CallGraph, FlowGraphs, FlowGraphs, FixedPoints)
        +WriteMatches(FixedPoints)
        +WriteMetadata(CallGraph, CallGraph, FlowGraphs, FlowGraphs, FixedPoints)
        +Close()
    }
    
    class SqliteDatabase {
        +Connect(string)
        +Execute(string)
        +Statement(string)
    }
    
    DatabaseWriter -- SqliteDatabase : uses
```

Sources:
- [database_writer.cc:102-131](database_writer.cc:102-131)
- [database_writer.cc:204-293](database_writer.cc:204-293)

## Diffing Process

The core diffing process in BinDiff follows a systematic approach to identify similarities between binaries:

```mermaid
flowchart TD
    ReadBinary1["Read Primary Binary"] --> CreateCG1["Create Call Graph 1"]
    ReadBinary1 --> CreateFG1["Create Flow Graphs 1"]
    
    ReadBinary2["Read Secondary Binary"] --> CreateCG2["Create Call Graph 2"]
    ReadBinary2 --> CreateFG2["Create Flow Graphs 2"]
    
    CreateCG1 --> SetupContext["Setup Matching Context"]
    CreateCG2 --> SetupContext
    CreateFG1 --> SetupContext
    CreateFG2 --> SetupContext
    
    SetupContext --> ApplyMatching["Apply Matching Algorithms"]
    
    ApplyMatching --> IterativeMatching{"More matches found?"}
    IterativeMatching -- "Yes" --> PropagateMatches["Propagate Matches"] --> ApplyMatching
    IterativeMatching -- "No" --> CalculateStats["Calculate Statistics"]
    
    CalculateStats --> ComputeSimilarity["Compute Similarity"]
    CalculateStats --> ComputeConfidence["Compute Confidence"]
    
    ComputeSimilarity --> WriteResults["Write Results to Database"]
    ComputeConfidence --> WriteResults
```

Sources:
- [differ.cc:218-289](differ.cc:218-289)
- [main_portable.cc:169-319](main_portable.cc:169-319)

### Matching Process Detail

The matching process is a multi-stage pipeline that applies successively more detailed algorithms:

1. **Function matching phase**: Identifies candidate function matches using call graph properties
2. **Propagation phase**: Uses established matches to inform new matches through call references
3. **Basic block matching phase**: Matches basic blocks within matched functions
4. **Instruction matching phase**: Identifies matching instructions within matched basic blocks

Each step in the process increases the granularity of the comparison, ultimately building a comprehensive map of similarities between the binaries.

```mermaid
sequenceDiagram
    participant D as Differ
    participant MC as MatchingContext
    participant CG as CallGraph Matchers
    participant FG as FlowGraph Matchers
    participant FP as FixedPoints
    
    D ->> MC: Initialize Context
    loop For each Matching Step
        D ->> CG: FindFixedPoints()
        CG ->> FP: Add Initial Fixed Points
        
        loop While More Fixed Points Discovered
            D ->> CG: Find Child Matches
            D ->> CG: Find Parent Matches
        end
        
        loop For each New Fixed Point
            D ->> FG: FindCallReferenceFixedPoints()
        end
    end
    
    D ->> MC: ClassifyChanges()
    D ->> D: Calculate Statistics
```

Sources:
- [differ.cc:218-289](differ.cc:218-289)
- [ida/main_plugin.cc:483-504](ida/main_plugin.cc:483-504)

## Integration with Other Components

The core components integrate with other parts of the BinDiff system:

```mermaid
flowchart TD
    subgraph "Core Components"
        Differ["Differ Engine"]
        CallGraph["Call Graph Analysis"]
        FlowGraph["Flow Graph Analysis"]
        Database["Database System"]
    end
    
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        IDAPlugin["IDA Pro Plugin"]
        JavaUI["Java UI"]
    end
    
    subgraph "Input Processing"
        BinExport["BinExport Format"]
    end
    
    BinExport --> Differ
    
    Differ --> Database
    
    Database --> CLI
    Database --> IDAPlugin
    Database --> JavaUI
    
    CLI --> Differ
    IDAPlugin --> Differ
```

Sources:
- [ida/main_plugin.cc:483-504](ida/main_plugin.cc:483-504)
- [main_portable.cc:169-319](main_portable.cc:169-319)

## Core Data Structures

The main data structures used throughout the BinDiff core system:

| Data Structure | Purpose | Key Operations |
|----------------|---------|----------------|
| `CallGraph` | Represents function call relationships | `GetVertex()`, `GetMdIndex()`, `GetName()` |
| `FlowGraph` | Represents function control flow | `GetEntryPointAddress()`, `GetInstructions()`, `GetFixedPoint()` |
| `Instruction` | Represents a single machine instruction | `GetMnemonic()`, `GetPrime()`, `GetAddress()` |
| `FixedPoint` | Represents a match between two elements | `GetPrimary()`, `GetSecondary()`, `GetSimilarity()`, `GetConfidence()` |
| `MatchingContext` | Manages the diffing process state | Stores call graphs, flow graphs, and fixed points |
| `Counts` & `Histogram` | Track statistics about the comparison | Used to calculate similarity and confidence |

Sources:
- [CMakeLists.txt:162-254](CMakeLists.txt:162-254)
- [differ.h:36-38](differ.h:36-38)
- [ida/results.h:44-201](ida/results.h:44-201)

## Command-Line Diffing Process

This diagram shows how the core components are used in the command-line application:

```mermaid
sequenceDiagram
    participant CLI as Command Line
    participant Reader as Reader
    participant Differ as Differ Engine
    participant Matchers as Matching Algorithms
    participant Writer as Database Writer
    
    CLI ->> Reader: Read(file1, file2)
    Reader ->> CLI: Return call_graph1, flow_graphs1
    Reader ->> CLI: Return call_graph2, flow_graphs2
    
    CLI ->> Differ: Create MatchingContext
    CLI ->> Differ: Diff(&context, steps, basic_block_steps)
    
    Differ ->> Matchers: Apply Matching Algorithms
    Matchers ->> Differ: Return Fixed Points
    
    Differ ->> CLI: Return Matches
    
    CLI ->> Differ: GetCountsAndHistogram()
    Differ ->> CLI: Return statistics
    
    CLI ->> Writer: Write(call_graph1, call_graph2, flow_graphs1, flow_graphs2, fixed_points)
    Writer ->> CLI: Return Status
```

Sources:
- [main_portable.cc:169-319](main_portable.cc:169-319)
- [main_portable.cc:486-761](main_portable.cc:486-761)

## Performance Considerations

The core components of BinDiff implement several optimizations for performance:

1. **Instruction caching**: Instructions are cached to avoid redundant parsing
2. **MD index-based matching**: Facilitates quick initial matching
3. **Prime number signatures**: Enables efficient structural comparisons
4. **Iterative approach**: Applies more expensive algorithms only after cheaper ones have reduced the search space

These optimizations allow BinDiff to handle large binaries with reasonable performance.

Sources:
- [differ.cc:218-289](differ.cc:218-289)
- [instruction_test.cc:22-100](instruction_test.cc:22-100)

---

# Page: Differ Engine

# Differ Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [database_writer.cc](database_writer.cc)
- [differ.cc](differ.cc)
- [differ.h](differ.h)
- [differ_test.cc](differ_test.cc)
- [flow_graph_test.cc](flow_graph_test.cc)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [ida/main_plugin.cc](ida/main_plugin.cc)
- [ida/results.cc](ida/results.cc)
- [ida/results.h](ida/results.h)
- [ida/visual_diff.cc](ida/visual_diff.cc)
- [instruction_test.cc](instruction_test.cc)
- [main_portable.cc](main_portable.cc)
- [match/basic_block_instruction_count_test.cc](match/basic_block_instruction_count_test.cc)
- [match/basic_block_jump_sequence.cc](match/basic_block_jump_sequence.cc)
- [match/call_graph.h](match/call_graph.h)
- [match/context.h](match/context.h)
- [test_util.cc](test_util.cc)
- [test_util.h](test_util.h)

</details>



The Differ Engine is the core component of BinDiff, responsible for analyzing and matching elements between two binary files. It identifies similarities and differences between functions, basic blocks, and instructions. This page explains how the Differ Engine works, its architecture, and how it integrates with other BinDiff components. For detailed information about the graphs it operates on, see [Call Graph and Flow Graph Analysis](#2.2). For specifics on matching algorithms, see [Matching Algorithms](#2.4).

## Architecture Overview

The Differ Engine sits at the center of BinDiff's architecture, processing the call graphs and flow graphs generated from binary files and producing matches that can be stored in a database or displayed to users.

```mermaid
graph TD
    subgraph "Input Processing"
        BinExport["BinExport Files"]
        Reader["Reader\n(reader.cc)"]
    end
    
    subgraph "Core Diffing Components"
        CallGraph["CallGraph\n(call_graph.cc)"]
        FlowGraph["FlowGraphs\n(flow_graph.cc)"]
        MatchingContext["MatchingContext\n(match/context.cc)"]
        DifferEngine["Differ Engine\n(differ.cc)"]
    end
    
    subgraph "Results Processing"
        FixedPoints["FixedPoints\n(fixed_points.cc)"]
        Statistics["Statistics\n(statistics.h)"]
        Writer["Writer\n(writer.cc)"]
        DatabaseWriter["DatabaseWriter\n(database_writer.cc)"]
    end
    
    BinExport --> Reader
    Reader --> CallGraph
    Reader --> FlowGraph
    
    CallGraph --> MatchingContext
    FlowGraph --> MatchingContext
    MatchingContext --> DifferEngine
    
    DifferEngine --> FixedPoints
    FixedPoints --> Statistics
    Statistics --> Writer
    Writer --> DatabaseWriter
    
    style DifferEngine fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [differ.cc](), [differ.h](), [CMakeLists.txt:162-169]()

## Core Concepts

### Fixed Points

Fixed points are the fundamental outputs of the diffing process. A fixed point represents a match between elements in the primary and secondary binaries:

- **Function fixed points**: Matched pairs of functions
- **Basic block fixed points**: Matched pairs of basic blocks within matched functions
- **Instruction fixed points**: Matched pairs of instructions within matched basic blocks

Fixed points are hierarchical - function matches contain basic block matches, which contain instruction matches.

### Matching Process

The Differ Engine employs a hierarchical matching process:

1. **Function Matching**: Identifies corresponding functions between binaries
2. **Basic Block Matching**: For each matched function pair, matches their basic blocks 
3. **Instruction Matching**: For each matched basic block pair, matches their instructions

Each level uses specialized algorithms to identify matches based on structural properties, signatures, and other heuristics.

Sources: [differ.cc:218-289](), [match/context.h:40-123]()

## Diffing Process

The main diffing operation follows a carefully structured algorithm that combines top-down and iterative approaches to establish matches.

```mermaid
sequenceDiagram
    participant CG1 as "CallGraph 1"
    participant CG2 as "CallGraph 2"
    participant FG1 as "FlowGraphs 1" 
    participant FG2 as "FlowGraphs 2"
    participant MC as "MatchingContext"
    participant DE as "Differ Engine"
    participant FP as "FixedPoints"
    
    CG1->>MC: Initialize
    CG2->>MC: Initialize
    FG1->>MC: Initialize
    FG2->>MC: Initialize
    
    MC->>+DE: Diff(context, callgraph_steps, basicblock_steps)
    
    Note over DE: For each function matching step
    
    loop For each matching step
        DE->>DE: Apply initial matching step
        
        loop Propagate matches
            DE->>DE: Propagate to children
            DE->>DE: Propagate to parents
            DE->>DE: Check for new fixed points
        end
        
        DE->>FP: Store new function matches
        
        loop For each new function match
            DE->>DE: Find call reference fixed points
        end
    end
    
    DE->>DE: ClassifyChanges(context)
    DE-->>-MC: Return
```

Sources: [differ.cc:218-289](), [main_portable.cc:186-216]()

## Key Components

### Main Entry Point: Diff Function

The central function of the Differ Engine is `Diff()`, which orchestrates the entire matching process:

```
void Diff(MatchingContext* context,
          const MatchingSteps& call_graph_steps,
          const MatchingStepsFlowGraph& basic_block_steps)
```

This function iterates through the matching steps, applies them to find fixed points, and then propagates matches to related elements.

Sources: [differ.cc:218-289]()

### MatchingContext

The `MatchingContext` class serves as a container for all data involved in the diffing process:

- References to primary and secondary call graphs
- References to primary and secondary flow graphs
- Collection of fixed points discovered
- Cache for temporary data used during matching

Sources: [match/context.h:40-123](), [match/context.cc]()

### Matching Steps

The Differ Engine applies a series of matching algorithms in a specific order. Each matching step is represented by a class derived from `MatchingStep` for functions or `MatchingStepFlowGraph` for basic blocks.

#### Function Matching Steps

| Step Type | Purpose | Confidence |
|-----------|---------|------------|
| Hash Matching | Match functions with identical instruction hashes | 1.0 |
| MD Index Matching | Match functions based on graph structure metrics | 0.7-0.9 |
| Prime Signature | Match functions based on instruction signatures | 0.9 |
| String References | Match functions that reference the same strings | 0.7 |
| Call Sequence | Match functions with similar calling patterns | 0.0-0.1 |

#### Basic Block Matching Steps

| Step Type | Purpose | Confidence |
|-----------|---------|------------|
| Hash Matching | Match basic blocks with identical instruction hashes | 1.0 |
| Prime Matching | Match blocks with similar instruction signatures | 0.5-0.9 |
| Call References | Match blocks with calls to the same functions | 0.8 |
| MD Index Matching | Match blocks based on graph structure metrics | 0.6-0.7 |
| Entry/Exit Points | Match blocks at function entry/exit points | 0.1-0.2 |

Sources: [match/call_graph.h:42-52](), [test_util.cc:36-89]()

## Data Flow During Diffing

```mermaid
flowchart TD
    subgraph "Input"
        BinExport1["Primary BinExport"]
        BinExport2["Secondary BinExport"]
    end
    
    subgraph "Graph Creation"
        Read1["Read(filename1, call_graph1, flow_graphs1)"]
        Read2["Read(filename2, call_graph2, flow_graphs2)"]
    end
    
    subgraph "Matching Process"
        Context["Create MatchingContext"]
        DiffFunc["Diff(context, steps, basic_block_steps)"]
        PropMatches["Propagate Matches"]
        CallRefs["Find Call Reference Fixed Points"]
        Classify["Classify Changes"]
    end
    
    subgraph "Results"
        Counts["GetCountsAndHistogram()"]
        Similarity["GetSimilarityScore()"]
        Confidence["GetConfidence()"]
        Output["Write Results"]
    end
    
    BinExport1 --> Read1
    BinExport2 --> Read2
    
    Read1 --> Context
    Read2 --> Context
    
    Context --> DiffFunc
    DiffFunc --> PropMatches
    PropMatches --> CallRefs
    CallRefs --> Classify
    
    Classify --> Counts
    Counts --> Similarity
    Counts --> Confidence
    Similarity --> Output
    Confidence --> Output
```

Sources: [differ.cc:156-183](), [differ.cc:391-410](), [differ.cc:488-520]()

## Statistics and Metrics

The Differ Engine calculates various metrics to quantify the similarity between binaries:

### Similarity Score

The similarity score indicates how similar the two binaries are, based on:
- Number of matched functions, basic blocks, and instructions
- Relative importance of matches (library vs. non-library code)
- Match quality (confidence values of matching steps)

This score ranges from 0.0 (completely different) to 1.0 (identical).

### Confidence Score

The confidence score indicates how confident BinDiff is in the matches it has found:
- Based on the confidence values of the matching steps used
- Weighted by the number of matches each step produced
- Transformed using a sigmoid squashing function for better interpretability

A higher confidence score means the matches are more reliable.

Sources: [differ.cc:391-410](), [differ.cc:488-520]()

## Integration with Other Components

The Differ Engine integrates with other BinDiff components through well-defined interfaces:

- **Reader**: Provides call graphs and flow graphs from BinExport files
- **MatchingContext**: Stores the state of the matching process
- **DatabaseWriter**: Writes the fixed points to a SQLite database
- **IDA Plugin**: Uses the fixed points to visualize differences in IDA Pro

### CLI Integration

```mermaid
flowchart TD
    CLI["Command Line Interface\n(main_portable.cc)"]
    Config["Configuration\n(config.cc)"]
    Reader["Reader\n(reader.cc)"]
    Differ["Differ Engine\n(differ.cc)"]
    Writer["Writer\n(writer.cc)"]
    
    CLI -->|"Parses args"| Config
    CLI -->|"Reads binaries"| Reader
    Reader -->|"Creates graphs"| Differ
    Config -->|"Provides matching steps"| Differ
    Differ -->|"Generates fixed points"| Writer
    Writer -->|"Writes results"| CLI
```

Sources: [main_portable.cc:506-771]()

### IDA Plugin Integration

```mermaid
flowchart TD
    IDA["IDA Plugin\n(ida/main_plugin.cc)"]
    Exporter["BinExport\n(export functions)"]
    Reader["Reader\n(reader.cc)"]
    Differ["Differ Engine\n(differ.cc)"]
    Results["Results\n(ida/results.cc)"]
    UI["UI Components\n(ida/matched_functions_chooser.cc)"]
    
    IDA -->|"Exports binary"| Exporter
    Exporter -->|"Creates BinExport files"| Reader
    Reader -->|"Creates graphs"| Differ
    Differ -->|"Generates fixed points"| Results
    Results -->|"Displays matches"| UI
    UI -->|"User interaction"| IDA
```

Sources: [ida/main_plugin.cc:434-505](), [ida/results.cc:464-770]()

## Summary

The Differ Engine is the heart of BinDiff, responsible for finding matches between two binaries. It employs a hierarchical matching process that starts with functions, then moves to basic blocks, and finally to instructions. The engine applies multiple matching algorithms in sequence, with more rigorous ones first, and propagates matches to find additional ones. It calculates similarity and confidence scores to quantify the matching results.

Understanding the Differ Engine is essential for extending BinDiff with new matching algorithms or interpreting its results correctly.

---

# Page: Call Graph and Flow Graph Analysis

# Call Graph and Flow Graph Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [call_graph.cc](call_graph.cc)
- [call_graph.h](call_graph.h)
- [call_graph_test.cc](call_graph_test.cc)
- [change_classifier_test.cc](change_classifier_test.cc)
- [expression.h](expression.h)
- [flow_graph.cc](flow_graph.cc)
- [flow_graph.h](flow_graph.h)
- [graph_util.h](graph_util.h)
- [instruction.cc](instruction.cc)
- [instruction.h](instruction.h)
- [log_writer.cc](log_writer.cc)
- [match/basic_block_instruction_count_test.cc](match/basic_block_instruction_count_test.cc)
- [match/basic_block_jump_sequence.cc](match/basic_block_jump_sequence.cc)
- [match/call_graph.h](match/call_graph.h)
- [match/context.h](match/context.h)
- [prime_signature.cc](prime_signature.cc)
- [prime_signature.h](prime_signature.h)
- [prime_signature_test.cc](prime_signature_test.cc)
- [reader.cc](reader.cc)
- [reader.h](reader.h)
- [test_util.cc](test_util.cc)
- [test_util.h](test_util.h)

</details>



This page documents how BinDiff represents and analyzes binary code using call graphs and flow graphs. Call graphs model function-to-function relationships while flow graphs represent the internal control flow of each function, forming the core data structures that enable binary comparison.

For information about how BinDiff represents individual instructions, see [Instruction Representation](#2.3). For details on the algorithms that match functions and basic blocks, see [Matching Algorithms](#2.4).

## Core Concepts

Call graphs and flow graphs provide hierarchical representations of binary code at different levels of granularity:

```mermaid
graph TD
    subgraph "Binary Representation Hierarchy"
        Binary["Binary File"]
        CG["Call Graph<br>(function-level)"]
        FG["Flow Graphs<br>(basic block-level)"]
        Inst["Instructions<br>(assembly-level)"]
        
        Binary --> CG
        CG --> FG
        FG --> Inst
    end
```

Sources: [call_graph.h:31-34](), [flow_graph.h:31-39](), [instruction.h:15-28]()

## Call Graph Structure

The call graph represents the function call relationships within a binary. Each vertex in the graph represents a function, and each edge represents a call from one function to another.

```mermaid
classDiagram
    class CallGraph {
        +Graph graph_
        +double md_index_
        +std::string exe_filename_
        +std::string exe_hash_
        +CommentsByOperatorId comments_
        +Read(BinExport2, string)
        +GetVertex(Address)
        +GetMdIndex()
        +AttachFlowGraph(FlowGraph*)
    }
    
    class VertexInfo {
        +Address address_
        +std::string name_
        +std::string demangled_name_
        +uint32_t flags_
        +FlowGraph* flow_graph_
    }
    
    class EdgeInfo {
        +uint32_t flags_
        +double md_index_proximity_
        +double md_index_top_down_
        +double md_index_bottom_up_
    }
    
    CallGraph "1" *-- "*" VertexInfo : contains
    CallGraph "1" *-- "*" EdgeInfo : contains
```

Sources: [call_graph.h:34-225](), [call_graph.cc:15-543]()

### Key Components

- **Vertices**: Each vertex represents a function with properties:
  - `address_`: Function entry point address
  - `name_`: Function name (mangled)
  - `demangled_name_`: Demangled function name (for C++)
  - `flags_`: Bitflags indicating function properties (library function, stub, etc.)
  - `flow_graph_`: Pointer to the associated flow graph

- **Edges**: Each edge represents a function call with properties:
  - `flags_`: Bitflags indicating edge properties
  - `md_index_*`: MD index values (metrics for matching)

- **Graph Representation**: Uses Boost's compressed sparse row graph implementation

Sources: [call_graph.h:36-80](), [call_graph.cc:40-181]()

### Call Graph Construction

The call graph is constructed by reading a BinExport2 protocol buffer file:

1. Read function vertices with addresses and names
2. Read call edges between functions
3. Initialize internal structures
4. Calculate topology and MD indices

```mermaid
flowchart TD
    A["Read BinExport2 proto"] --> B["Parse function vertices"]
    B --> C["Parse call edges"]
    C --> D["Initialize graph"]
    D --> E["Calculate topology"]
    E --> F["Calculate MD indices"]
```

Sources: [call_graph.cc:84-162](), [call_graph.cc:174-203](), [call_graph.cc:307-310]()

## Flow Graph Structure

A flow graph represents the control flow within a single function. Each vertex is a basic block (a sequence of instructions with no branches except at entry and exit), and each edge represents a control flow transition.

```mermaid
classDiagram
    class FlowGraph {
        +Graph graph_
        +CallGraph* call_graph_
        +CallGraph::Vertex call_graph_vertex_
        +double md_index_
        +Address entry_point_address_
        +FixedPoint* fixed_point_
        +Instructions instructions_
        +Read(BinExport2, BinExport2::FlowGraph, CallGraph*, Instruction::Cache*)
        +GetVertex(Address)
        +GetMdIndex()
        +CalculateTopology()
        +MarkLoops()
    }
    
    class VertexInfo {
        +uint64_t prime_
        +uint32_t flags_
        +uint32_t basic_block_hash_
        +uint32_t instruction_start_
        +BasicBlockFixedPoint* fixed_point_
        +uint16_t bfs_top_down_
        +uint16_t bfs_bottom_up_
    }
    
    class EdgeInfo {
        +double md_index_top_down_
        +double md_index_bottom_up_
        +uint8_t flags_
    }
    
    class Instruction {
        +Address address_
        +uint32_t prime_
        +GetMnemonic(Cache*)
        +GetPrime()
    }
    
    FlowGraph "1" *-- "*" VertexInfo : contains
    FlowGraph "1" *-- "*" EdgeInfo : contains
    FlowGraph "1" *-- "*" Instruction : contains
```

Sources: [flow_graph.h:38-250](), [flow_graph.cc:15-715](), [instruction.h:15-54]()

### Key Components

- **Vertices (Basic Blocks)**: Each vertex represents a basic block with properties:
  - `prime_`: Prime signature derived from instructions
  - `flags_`: Bitflags indicating basic block properties
  - `basic_block_hash_`: Hash of the basic block's bytes
  - `instruction_start_`: Index into the instructions array
  - `fixed_point_`: Pointer to the associated fixed point (match)
  - `bfs_top_down_/bfs_bottom_up_`: Breadth-first search indices for topology

- **Edges (Control Flow)**: Each edge represents a control flow transition with properties:
  - `md_index_top_down_/md_index_bottom_up_`: MD index values for matching
  - `flags_`: Edge type (unconditional, true branch, false branch, switch)

- **Instructions**: Each flow graph contains a vector of instructions

Sources: [flow_graph.h:40-89](), [flow_graph.cc:229-340]()

### Basic Block Properties

Basic blocks in a flow graph have several important properties used for matching:

| Property | Description | Usage in Matching |
|----------|-------------|------------------|
| Prime signature | Product of instruction primes | Used for instruction-based matching |
| MD index | Metric based on graph connectivity | Used for structural matching |
| Hash | Hash of the basic block bytes | Used for exact matching |
| Topology level | Position in breadth-first ordering | Used for structural matching |
| Loop entry | Whether the block is a loop entry point | Used for feature matching |

Sources: [flow_graph.cc:450-467](), [flow_graph.cc:496-498](), [flow_graph.cc:561-567]()

### Flow Graph Construction

The flow graph is constructed from the BinExport2 protocol buffer:

1. Read basic blocks with their instructions
2. Read control flow edges between basic blocks
3. Initialize internal structures
4. Calculate topology, MD indices, and mark loops

```mermaid
flowchart TD
    A["Read BinExport2 proto"] --> B["Parse basic blocks"]
    B --> C["Parse instructions"]
    C --> D["Parse control flow edges"]
    D --> E["Initialize graph"]
    E --> F["Calculate topology"]
    F --> G["Calculate MD index"]
    G --> H["Mark loops"]
```

Sources: [flow_graph.cc:229-391](), [flow_graph.cc:393-413]()

## Graph Analysis Algorithms

Both call graphs and flow graphs use similar algorithms for structural analysis.

### MD Index Calculation

The MD index (Matching-Deciding index) is a numerical signature used to identify structurally similar graphs. It's calculated based on in/out-degree and topological position.

```mermaid
flowchart TD
    A["Calculate edge MD indices"] --> B["For each edge, compute value based on:"]
    B --> C1["Source vertex in-degree"]
    B --> C2["Source vertex out-degree"]
    B --> C3["Target vertex in-degree"]
    B --> C4["Target vertex out-degree"]
    B --> C5["Source vertex topological level"]
    B --> C6["Target vertex topological level"]
    C1 & C2 & C3 & C4 & C5 & C6 --> D["Combine weighted values"]
    D --> E["Sum all edge MD indices to get graph MD index"]
```

Sources: [graph_util.h:62-85](), [call_graph.cc:232-248](), [flow_graph.cc:507-545]()

### Topology Analysis

Topology analysis determines the hierarchical structure of the graph using breadth-first search:

1. Top-down: Starting from entry points (nodes with no incoming edges)
2. Bottom-up: Starting from exit points (nodes with no outgoing edges)

This creates indices for each node that represent its "level" in the graph hierarchy.

Sources: [graph_util.h:162-216](), [flow_graph.cc:495-498]()

### Loop Detection

Flow graphs include an algorithm to identify loops using dominator analysis:

```mermaid
flowchart TD
    A["Find dominator tree using<br>Lengauer-Tarjan algorithm"] -->
    B["For each edge (source→target)"]
    B --> C{"Does target dominate source?"}
    C -->|Yes| D["Mark edge as back edge<br>Mark target as loop entry"]
    C -->|No| E["Continue to next edge"]
```

Sources: [flow_graph.cc:435-461]()

## Relationship Between Call Graphs and Flow Graphs

Call graphs and flow graphs are tightly integrated, with each flow graph attached to a call graph vertex representing a function.

```mermaid
graph TD
    subgraph "Call Graph"
        F1["Function A"]
        F2["Function B"]
        F3["Function C"]
        F1 -->|"calls"| F2
        F2 -->|"calls"| F3
        F1 -->|"calls"| F3
    end
    
    subgraph "Flow Graph A"
        BB1_A["Basic Block A1"]
        BB2_A["Basic Block A2"]
        BB3_A["Basic Block A3"]
        BB1_A -->|"true"| BB2_A
        BB1_A -->|"false"| BB3_A
        BB2_A --> BB3_A
    end
    
    subgraph "Flow Graph B"
        BB1_B["Basic Block B1"]
        BB2_B["Basic Block B2"]
        BB1_B --> BB2_B
    end
    
    subgraph "Flow Graph C"
        BB1_C["Basic Block C1"]
        BB2_C["Basic Block C2"]
        BB3_C["Basic Block C3"]
        BB1_C --> BB2_C
        BB2_C --> BB3_C
        BB3_C --> BB1_C
    end
    
    F1 -.->|"attached to"| "Flow Graph A"
    F2 -.->|"attached to"| "Flow Graph B"
    F3 -.->|"attached to"| "Flow Graph C"
```

Sources: [call_graph.cc:164-186](), [flow_graph.cc:101-117](), [flow_graph.cc:686-700]()

### Key Aspects of the Relationship

- Each call graph vertex (function) has at most one flow graph attached
- Flow graphs reference their parent call graph and the specific vertex they belong to
- Call targets in a flow graph correspond to edges in the call graph
- Changes in the call graph can affect attached flow graphs

Sources: [call_graph.h:142-148](), [flow_graph.h:137-139](), [flow_graph.cc:575-584]()

## Usage in Binary Diffing

The call graph and flow graph structures form the foundation of BinDiff's binary comparison capabilities:

1. **Initial Loading**: Both binaries are loaded into separate call graphs and flow graphs
2. **Function Matching**: Call graphs are compared to match similar functions
3. **Basic Block Matching**: For matched functions, flow graphs are compared to match similar basic blocks
4. **Instruction Matching**: For matched basic blocks, instructions are compared
5. **Similarity Calculation**: Based on all matches, similarity scores are calculated

This hierarchical matching approach allows BinDiff to identify similarities even when code has been modified, optimized differently, or recompiled with different compilers.

Sources: [flow_graph.h:134-159](), [instruction.cc:162-183]()

## Performance Considerations

Call graphs and flow graphs include optimizations for performance:

- Compressed sparse row graph representation for memory efficiency
- Caching of MD indices and other frequently used values
- Limits on graph sizes to prevent excessive resource usage
- Special handling for large functions

```
// Maximum limits for function size
enum {
  kMaxFunctionBasicBlocks = 5000,
  kMaxFunctionEdges = 5000,
  kMaxFunctionInstructions = 10000
};
```

Sources: [flow_graph.cc:58-62](), [flow_graph.cc:370-378](), [call_graph.cc:400-423]()

---

# Page: Instruction Representation

# Instruction Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [differ_test.cc](differ_test.cc)
- [expression.h](expression.h)
- [flow_graph_test.cc](flow_graph_test.cc)
- [instruction.h](instruction.h)
- [instruction_test.cc](instruction_test.cc)
- [prime_signature.cc](prime_signature.cc)
- [prime_signature.h](prime_signature.h)
- [prime_signature_test.cc](prime_signature_test.cc)
- [reader.cc](reader.cc)
- [reader.h](reader.h)

</details>



This page documents how BinDiff models, stores, and compares individual instructions in binary code. Instruction representation is a core component that enables BinDiff's precise binary comparison capabilities. For information about the algorithms that use these instruction representations to match similar code, see [Matching Algorithms](#2.4).

## Core Instruction Model

BinDiff represents binary instructions using the `Instruction` class, which captures essential properties while abstracting away architecture-specific details. This allows BinDiff to efficiently compare instructions across different binary versions.

The `Instruction` class has three primary components:

1. **Address** - The memory address where the instruction is located
2. **Mnemonic** - The instruction operation code (e.g., "mov", "add", "call")
3. **Prime Signature** - A numeric encoding of the mnemonic for efficient comparison

```cpp
Instruction(Cache* cache, Address address, const std::string& mnemonic, uint32_t prime);
```

Instructions are typically collected into sequences (using the `Instructions` type alias) that represent basic blocks or entire functions.

Sources: [instruction.h:27-40](), [instruction_test.cc:22-28]()

## Mnemonic Encoding

A key innovation in BinDiff's instruction representation is the use of a numeric encoding for instruction mnemonics. Instead of comparing instruction strings directly, BinDiff converts each mnemonic to a unique number using the `GetPrime()` function.

```mermaid
flowchart TD
    subgraph "Mnemonic Encoding Process"
        A["Instruction Mnemonic<br>(e.g., 'mov', 'add')"] --> B["GetPrime() Function"]
        B --> C["Unique Numeric ID<br>(uint32_t value)"]
    end
    
    D["Instruction Object"] --> |"stores"| E["Address"]
    D --> |"stores"| F["Prime Value"]
    D --> |"references via cache"| G["Mnemonic String"]
```

This encoding serves several purposes:
- Makes instruction comparison more efficient (comparing numbers is faster than strings)
- Reduces memory usage via a shared string cache
- Facilitates advanced instruction matching algorithms

The `GetPrime()` function uses a modified Gödel encoding, ensuring different mnemonics generate different numeric values.

Sources: [prime_signature.h:30-40](), [prime_signature.cc:37-98](), [instruction.h:33-35]()

## Instruction Cache System

BinDiff employs a clever caching mechanism to reduce memory usage when dealing with millions of instructions. Instead of storing the mnemonic string in each `Instruction` object, it uses a shared cache:

```mermaid
flowchart TD
    subgraph "Instruction Cache System"
        A["Instruction::Cache<br>(flat_hash_map)"] --> |"maps"| B["uint32_t prime values"]
        B --> |"to"| C["std::string mnemonics"]
        
        D["Instruction 1"] --> |"prime_: 1234"| A
        E["Instruction 2"] --> |"prime_: 1235"| A
        F["Instruction 3"] --> |"prime_: 1234"| A
        
        G["GetMnemonic(cache)"] --> |"Looks up in"| A
        G --> |"Returns"| H["Instruction string"]
    end
```

When creating an instruction, the mnemonic string is stored in the cache indexed by its prime value. Multiple instructions with the same mnemonic share the same string reference, significantly reducing memory usage.

Sources: [instruction.h:29-35](), [instruction_test.cc:22-28]()

## Instruction Matching

A core operation in BinDiff is matching instructions between two binary versions. This is accomplished primarily through the Longest Common Subsequence (LCS) algorithm implemented in the `ComputeLcs()` function.

```mermaid
flowchart TD
    subgraph "Primary Binary"
        A1["Instruction 1<br>prime: 1234"] --> A2["Instruction 2<br>prime: 1235"] --> A3["Instruction 3<br>prime: 1236"]
    end
    
    subgraph "Secondary Binary"
        B1["Instruction X<br>prime: 1232"] --> B2["Instruction Y<br>prime: 1234"] --> B3["Instruction Z<br>prime: 1235"] --> B4["..."]
    end
    
    A1 --> |"match"| B2
    A2 --> |"match"| B3
    
    C["ComputeLcs<br>Function"] --> |"produces"| D["InstructionMatches<br>(pairs of matching instructions)"]
```

The LCS algorithm finds the longest sequence of instructions that match between two code segments. This is crucial for:
- Identifying equivalent code blocks despite modifications
- Calculating similarity metrics between functions
- Supporting more complex matching algorithms at the basic block and function levels

Instruction matching primarily uses the prime signature for comparison, making it efficient even with large binaries.

Sources: [instruction.h:46-50](), [instruction_test.cc:31-56]()

## Integration with Flow Graphs

Instructions don't exist in isolation but are organized within basic blocks, which are themselves part of flow graphs representing functions. The instruction representation is tightly integrated with BinDiff's graph-based analysis:

```mermaid
flowchart TD
    A["CallGraph"] --> |"contains"| B["FlowGraph (Function)"]
    B --> |"contains"| C["Basic Blocks"]
    C --> |"contains"| D["Instructions"]
    
    E["FlowGraph::GetInstructions()"] --> |"retrieves"| D
    
    F["FixedPoint<br>(matched functions)"] --> |"tracks"| G["instruction_count"]
```

Key interactions between instructions and the graph system:
- Each FlowGraph (function) contains a collection of basic blocks with instructions
- The `GetInstructions()` method retrieves instructions for a specific vertex (basic block)
- Matching statistics track the number of matched instructions
- Instruction similarity contributes to the overall similarity score between functions

Sources: [differ_test.cc:226-228](), [reader.h:27-35]()

## Instruction Representation in Matching Algorithms

The prime-based instruction representation is fundamental to several matching algorithms in BinDiff:

1. **Basic Block Matching** - Compares instruction sequences between basic blocks
2. **Instruction-level Matching** - Performs fine-grained matching between individual instructions
3. **Similarity Calculation** - Uses matched instruction counts to compute similarity metrics

When calculating function similarity, the number of matched instructions is one of the key metrics:

```
similarity = (matched_instructions / total_instructions) * weight_factor + other_metrics
```

This approach allows BinDiff to identify functionally equivalent code even when the compiler has made significant changes to the instruction sequence.

Sources: [differ_test.cc:219-231]()

## Limitations and Design Considerations

The instruction representation system has a few important limitations to be aware of:

1. **Architecture Dependence**: While the representation abstracts many details, some matching algorithms may still be architecture-specific
2. **Hash Collisions**: There is a theoretical possibility of different mnemonics mapping to the same prime value, though this is extremely rare in practice
3. **Memory Usage**: While efficient, large binaries with millions of instructions still require significant memory

The design prioritizes matching effectiveness and speed over perfect representation of all instruction semantics.

Sources: [prime_signature_test.cc:59-72]()

---

# Page: Matching Algorithms

# Matching Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [call_graph.cc](call_graph.cc)
- [call_graph.h](call_graph.h)
- [call_graph_test.cc](call_graph_test.cc)
- [change_classifier_test.cc](change_classifier_test.cc)
- [differ_test.cc](differ_test.cc)
- [flow_graph.cc](flow_graph.cc)
- [flow_graph.h](flow_graph.h)
- [flow_graph_test.cc](flow_graph_test.cc)
- [graph_util.h](graph_util.h)
- [instruction.cc](instruction.cc)
- [instruction_test.cc](instruction_test.cc)
- [log_writer.cc](log_writer.cc)
- [match/basic_block_instruction_count_test.cc](match/basic_block_instruction_count_test.cc)
- [match/basic_block_jump_sequence.cc](match/basic_block_jump_sequence.cc)
- [match/call_graph.h](match/call_graph.h)
- [match/context.h](match/context.h)
- [test_util.cc](test_util.cc)
- [test_util.h](test_util.h)

</details>



This page documents the algorithms used in BinDiff for matching functions and basic blocks between two binary files. These matching algorithms form the core capability of BinDiff, enabling it to identify corresponding code across different versions, compilations, or platforms. For information about the overall differ engine architecture, see [Differ Engine](#2.1), and for details on how binary code is represented internally, see [Call Graph and Flow Graph Analysis](#2.2).

## Matching Process Overview

BinDiff uses a multi-stage matching process that operates on two levels:

1. **Function-level matching**: Identifies corresponding functions across the two binaries
2. **Basic block-level matching**: Matches individual basic blocks within already-matched functions

The matching algorithms are applied in a specific order determined by confidence levels and dependency relationships. Each algorithm creates "fixed points" (confirmed matches) that can be used by subsequent algorithms.

### Matching Process Flow

```mermaid
flowchart TD
    subgraph "Step 1: Function-Level Matching"
        FM1["High-Confidence Matchers
        (Hash, Names, etc.)"]
        FM2["MD Index Matchers
        (Call Graph & Flow Graph)"]
        FM3["Structural Matchers
        (Call Sequence, Loops, etc.)"]
        FM4["Low-Confidence Matchers
        (Instruction Count, etc.)"]
        
        FM1 --> FM2 --> FM3 --> FM4
    end
    
    subgraph "Step 2: Basic Block-Level Matching"
        BM1["Hash Matching"]
        BM2["Prime & Structure Matching"]
        BM3["Call Reference Matching"]
        BM4["Edge-Based Matching"]
        BM5["Relaxed Matching"]
        
        BM1 --> BM2 --> BM3 --> BM4 --> BM5
    end
    
    Step1["Read Binary Files"] --> CG["Create Call Graphs"]
    CG --> FG["Create Flow Graphs"]
    FG --> Step1
    
    Step1 --> |"Primary & Secondary"| MC["Setup MatchingContext"]
    MC --> Step1
    
    MC --> |"Apply"| Step2["Step 1: Function-Level Matching"]
    Step2 --> |"Function\nMatches"| Step3["Step 2: Basic Block-Level Matching"]
    
    Step3 --> |"Basic Block\nMatches"| Step4["Calculate Similarity & Confidence"]
    
    Step4 --> Step5["Generate Results"]
```

Sources: [differ_test.cc:195-200](), [match/call_graph.h:28-142]()

## Matching Algorithm Hierarchy

The matching algorithms in BinDiff are organized hierarchically based on their confidence levels and scope of application:

```mermaid
graph TD
    subgraph "Matching Algorithms"
        FunctionMatching["Function-Level Matching"]
        BasicBlockMatching["Basic Block-Level Matching"]
    end
    
    subgraph "Function Matching Algorithms"
        FHash["Hash Matching"]
        FFlowGraph["Flow Graph MD Index"]
        FCallGraph["Call Graph MD Index"]
        FPrime["Prime Signature"]
        FRelaxed["Relaxed MD Index"]
        FInst["Instruction Count"]
        FAddr["Address Sequence"]
        FString["String References"]
        FLoop["Loop Count"]
        FCallSeq["Call Sequence"]
    end
    
    subgraph "Basic Block Matching Algorithms"
        BEdge["Edges Prime Product"]
        BHash["Hash Matching"]
        BPrime["Prime Matching"]
        BCall["Call Reference"]
        BString["String References"]
        BMdIndex["MD Index"]
        BRelaxed["Relaxed MD Index"]
        BLoop["Loop Entry"]
        BSelf["Self Loop"]
        BEntry["Entry Point"]
        BExit["Exit Point"]
        BInst["Instruction Count"]
        BJump["Jump Sequence"]
    end
    
    FunctionMatching --> FHash
    FunctionMatching --> FFlowGraph
    FunctionMatching --> FCallGraph
    FunctionMatching --> FPrime
    FunctionMatching --> FRelaxed
    FunctionMatching --> FInst
    FunctionMatching --> FAddr
    FunctionMatching --> FString
    FunctionMatching --> FLoop
    FunctionMatching --> FCallSeq
    
    BasicBlockMatching --> BEdge
    BasicBlockMatching --> BHash
    BasicBlockMatching --> BPrime
    BasicBlockMatching --> BCall
    BasicBlockMatching --> BString
    BasicBlockMatching --> BMdIndex
    BasicBlockMatching --> BRelaxed
    BasicBlockMatching --> BLoop
    BasicBlockMatching --> BSelf
    BasicBlockMatching --> BEntry
    BasicBlockMatching --> BExit
    BasicBlockMatching --> BInst
    BasicBlockMatching --> BJump
```

Sources: [test_util.cc:36-88]()

## MD Index: A Cornerstone Metric

Many matching algorithms rely on a special metric called the MD (Metric Distance) Index, which characterizes the structural properties of nodes and edges in both call graphs and flow graphs.

### MD Index Calculation

```mermaid
flowchart LR
    subgraph "Graph Properties"
        InSrc["In-degree of source"]
        OutSrc["Out-degree of source"]
        InTgt["In-degree of target"]
        OutTgt["Out-degree of target"]
        LvlSrc["Topological level of source"]
        LvlTgt["Topological level of target"]
    end
    
    subgraph "Weights"
        W1["sqrt(2)"]
        W2["sqrt(3)"]
        W3["sqrt(5)"]
        W4["sqrt(7)"]
        W5["sqrt(11)"]
        W6["sqrt(13)"]
    end
    
    InSrc --> |"*"| W1
    OutSrc --> |"*"| W2
    InTgt --> |"*"| W3
    OutTgt --> |"*"| W4
    LvlSrc --> |"*"| W5
    LvlTgt --> |"*"| W6
    
    W1 --> Sum
    W2 --> Sum
    W3 --> Sum
    W4 --> Sum
    W5 --> Sum
    W6 --> Sum
    
    Sum["Sum of weighted properties"] --> |"1.0 / sum"| MDI["MD Index"]
```

Sources: [call_graph.cc:234-247](), [graph_util.h:62-85]()

The MD index is calculated for both graph edges and vertices, providing a signature that helps identify structurally similar elements. BinDiff computes both top-down (starting from entry points) and bottom-up (starting from exit points) MD indices to increase the accuracy of matching.

## Function-Level Matching Algorithms

Function-level matching algorithms operate on the call graph and flow graph structures to identify corresponding functions between the two binaries.

### 1. Hash Matching

The highest confidence matcher compares function hashes (computed from the function's basic blocks and instructions) to find identical functions.

Sources: [flow_graph.cc:338-342]()

### 2. Flow Graph MD Index Matching

Matches functions with similar structural properties using the MD index of their flow graphs. There are several variants:

- **Top-down MD Index Matching**: Uses MD indices calculated from entry points
- **Bottom-up MD Index Matching**: Uses MD indices calculated from exit points
- **Relaxed MD Index Matching**: Uses a more permissive comparison of MD indices

Sources: [flow_graph.cc:409-410](), [flow_graph.cc:497-498](), [flow_graph.cc:545-546]()

### 3. Call Graph MD Index Matching

Similar to Flow Graph MD Index Matching, but operates on the call graph level, matching functions that have similar calling/called patterns.

Sources: [call_graph.cc:74-77](), [call_graph.cc:362-363](), [call_graph.cc:381-382]()

### 4. Prime Signature Matching

Matches functions based on "prime signatures" derived from the function's instructions. Each instruction mnemonic is assigned a prime number, and these are combined to create a unique signature.

```
Function Prime = Sum of Basic Block Primes
Basic Block Prime = Sum of Instruction Primes
```

Sources: [flow_graph.cc:302-303](), [flow_graph.cc:572-573](), [prime_signature.h]()

### 5. Call Sequence Matching

Matches functions based on the sequence of function calls they make, with multiple variants:

- **Exact Call Sequence**: The calls must match exactly
- **Topological Call Sequence**: The structure of calls must match
- **Sequential Call Sequence**: The order of calls must match

Sources: [flow_graph.cc:142-148](), [flow_graph.cc:471-494]()

### 6. Other Function Matchers

- **Instruction Count**: Matches functions with the same number of instructions
- **Address Sequence**: Matches based on relative addresses of functions
- **String References**: Matches functions that reference the same strings
- **Loop Count**: Matches functions with the same number of loops

Sources: [flow_graph.cc:133-137](), [flow_graph.cc:460-464](), [flow_graph.cc:711-714]()

## Basic Block-Level Matching Algorithms

Once functions are matched, basic block-level matching algorithms identify corresponding basic blocks within matched functions.

### 1. Edge Prime Product Matching

Matches basic blocks with similar edge connection patterns, using prime numbers to encode edge types (conditional, unconditional, etc.).

Sources: [flow_graph.cc:66-80](), [flow_graph.h:81-89]()

### 2. Hash Matching

Compares cryptographic hashes of basic blocks to find identical blocks.

Sources: [flow_graph.cc:338-339]()

### 3. Prime Matching

Similar to function-level prime matching, but at the basic block level. Comes in two variants:
- Requiring at least 4 instructions to match
- Allowing any number of instructions to match (less confident)

Sources: [flow_graph.cc:561-570]()

### 4. Call Reference Matching

Matches basic blocks that contain calls to the same functions.

Sources: [flow_graph.cc:574-584]()

### 5. MD Index Matching

Uses MD indices to match basic blocks with similar structural properties.

Sources: [flow_graph.cc:500-526](), [flow_graph.cc:528-546]()

### 6. Loop-Related Matching

- **Loop Entry Matching**: Matches basic blocks that are entry points to loops
- **Self Loop Matching**: Matches basic blocks that have edges to themselves

Sources: [flow_graph.cc:452-460](), [flow_graph.cc:549-550]()

### 7. Other Basic Block Matchers

- **Entry/Exit Point Matching**: Matches based on being the entry or exit point of a function
- **Instruction Count Matching**: Matches blocks with the same number of instructions
- **Jump Sequence Matching**: Matches based on the pattern of jumps from a basic block

Sources: [match/basic_block_jump_sequence.cc:24-50](), [match/basic_block_instruction_count_test.cc:46-58]()

## Fixed Point Propagation

Matches found by one algorithm are called "fixed points" and can help identify additional matches. For example, once two functions are matched, their basic blocks can be matched more confidently.

```mermaid
flowchart TD
    A1["Apply High-Confidence\nFunction Matcher"] --> FP1["Function Fixed Points"]
    FP1 --> A2["Apply Basic Block\nMatchers Within\nMatched Functions"]
    A2 --> FP2["Basic Block Fixed Points"]
    FP2 --> A3["Apply Additional\nFunction Matchers Using\nBasic Block Matches"]
    A3 --> FP3["Additional Function\nFixed Points"]
    FP3 --> A4["Apply Final\nBasic Block Matchers"]
    A4 --> FP4["Final Matches"]
```

Sources: [match/call_graph.h:140-211](), [match/context.h:71-90]()

## Instruction-Level Matching

Once basic blocks are matched, instructions within them are matched using a Longest Common Subsequence (LCS) algorithm that identifies the maximum number of instructions that can be matched in order.

Sources: [instruction.cc:36-182]()

## Confidence Calculation

Each matching algorithm has an associated confidence level. The overall confidence of a match is calculated based on the matching algorithms that contributed to it.

```mermaid
flowchart LR
    subgraph "Matching Algorithms"
        A1["High-Confidence Algorithms (1.0)"]
        A2["Medium-Confidence Algorithms (0.7-0.9)"]
        A3["Low-Confidence Algorithms (0.1-0.6)"]
        A4["Very Low-Confidence Algorithms (0.0)"]
    end
    
    F1["Match Discovery"]
    
    subgraph "Confidence Calculation"
        C1["Algorithm Confidence"]
        C2["Match Quality"]
        C3["Consistency Checks"]
    end
    
    A1 --> F1
    A2 --> F1
    A3 --> F1
    A4 --> F1
    
    F1 --> C1
    C1 --> C2
    C2 --> C3
    
    C3 --> FC["Final Confidence Score"]
```

Sources: [match/context.h:38-38](), [differ_test.cc:206-210]()

## Match Classification

After matches are determined, BinDiff classifies changes between matched items to help users understand how the code has evolved.

The classification identifies changes such as:
- Structural changes
- Instruction changes 
- Operand changes
- Branch inversion
- Entry point changes
- Loop changes
- Call changes

Sources: [change_classifier_test.cc:34-63]()

## Summary of Matching Algorithm Configuration

BinDiff uses a configuration system to determine which matching algorithms to use and their confidence levels. The default configuration is shown below:

| Function Matching Algorithm | Default Confidence |
|----------------------------|-------------------|
| Hash matching | 1.0 |
| Edges flowgraph MD index | 1.0 |
| Edges callgraph MD index | 0.9 |
| MD index matching (flowgraph, top down) | 0.9 |
| MD index matching (flowgraph, bottom up) | 0.9 |
| Prime signature matching | 0.9 |
| MD index matching (callGraph, top down) | 0.8 |
| MD index matching (callGraph, bottom up) | 0.8 |
| Relaxed MD index matching | 0.7 |
| String references | 0.7 |
| Loop count matching | 0.6 |
| Instruction count | 0.4 |
| Address sequence | 0.4 |
| Call sequence matching (exact) | 0.1 |
| Call sequence matching (topology) | 0.0 |
| Call sequence matching (sequence) | 0.0 |

| Basic Block Matching Algorithm | Default Confidence |
|--------------------------------|-------------------|
| Edges prime product | 1.0 |
| Hash matching (4 instructions minimum) | 1.0 |
| Prime matching (4 instructions minimum) | 0.9 |
| Call reference matching | 0.8 |
| String references matching | 0.8 |
| Edges MD index (top down) | 0.7 |
| MD index matching (top down) | 0.7 |
| Edges MD index (bottom up) | 0.7 |
| MD index matching (bottom up) | 0.7 |
| Relaxed MD index matching | 0.6 |
| Prime matching (0 instructions minimum) | 0.5 |
| Edges Lengauer Tarjan dominated | 0.4 |
| Loop entry matching | 0.4 |
| Self loop matching | 0.3 |
| Entry point matching | 0.2 |
| Exit point matching | 0.1 |
| Instruction count matching | 0.0 |
| Jump sequence matching | 0.0 |

Sources: [test_util.cc:36-88]()

This hierarchical approach to matching, with progressively lower confidence thresholds, allows BinDiff to first establish high-confidence matches and then use those to help inform more speculative matching attempts.

---

# Page: Database System

# Database System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/BinDiffOptions.cmake](cmake/BinDiffOptions.cmake)
- [database_writer.cc](database_writer.cc)
- [database_writer.h](database_writer.h)
- [database_writer_test.cc](database_writer_test.cc)
- [differ.cc](differ.cc)
- [differ.h](differ.h)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [ida/main_plugin.cc](ida/main_plugin.cc)
- [ida/results.cc](ida/results.cc)
- [ida/results.h](ida/results.h)
- [ida/visual_diff.cc](ida/visual_diff.cc)
- [log_writer_test.cc](log_writer_test.cc)
- [main_portable.cc](main_portable.cc)
- [sqlite.cc](sqlite.cc)
- [sqlite.h](sqlite.h)
- [sqlite_test.cc](sqlite_test.cc)
- [writer.cc](writer.cc)
- [writer.h](writer.h)
- [writer_test.cc](writer_test.cc)

</details>



The Database System in BinDiff is responsible for storing, retrieving, and managing binary diffing results. It provides a structured way to persist comparison data between binaries, including function matches, basic block matches, instruction-level matches, and associated metadata. This document explains the database architecture, schema, and how it integrates with the rest of BinDiff.

For information about how diffing works, see [Matching Algorithms](#2.4) and [Differ Engine](#2.1).

## Database Architecture Overview

The BinDiff Database System is built on SQLite and consists of several key components that work together to manage diffing results.

```mermaid
flowchart TD
    subgraph "Core Components"
        SqliteWrappers["SQLite Wrappers<br>(sqlite.h/cc)"]
        DBWriters["Database Writers<br>(database_writer.h/cc)"]
        DBReaders["Database Readers<br>(database_writer.h/cc)"]
    end
    
    subgraph "In-Memory Data"
        CallGraphs["Call Graphs"]
        FlowGraphs["Flow Graphs"]
        FixedPoints["Fixed Points<br>(Matches)"]
    end
    
    subgraph "Storage"
        DB[("BinDiff DB<br>(SQLite)")]
    end
    
    subgraph "User Interfaces"
        IDAPlugin["IDA Plugin"]
        CommandLine["Command Line"]
        JavaUI["Java UI"]
    end
    
    CallGraphs --> DBWriters
    FlowGraphs --> DBWriters
    FixedPoints --> DBWriters
    
    DBWriters --> SqliteWrappers
    DBReaders --> SqliteWrappers
    
    SqliteWrappers <--> DB
    
    DB --> DBReaders
    
    DBReaders --> IDAPlugin
    DBReaders --> CommandLine
    DBReaders --> JavaUI
```

Sources:
- [database_writer.h](database_writer.h)
- [database_writer.cc](database_writer.cc)
- [sqlite.h](sqlite.h)
- [sqlite.cc](sqlite.cc)
- [main_portable.cc](main_portable.cc)
- [ida/main_plugin.cc](ida/main_plugin.cc)

## Database Schema

The BinDiff database uses a carefully designed schema to efficiently store diffing results. Below is the schema diagram showing tables and their relationships:

```mermaid
erDiagram
    metadata ||--o{ file : references
    metadata {
        string version
        int file1
        int file2
        string description
        date created
        date modified
        double similarity
        double confidence
    }
    
    file {
        int id
        string filename
        string exefilename
        string hash
        int functions
        int libfunctions
        int calls
        int basicblocks
        int libbasicblocks
        int edges
        int libedges
        int instructions
        int libinstructions
    }
    
    function }o--|| functionalgorithm : uses
    function {
        int id
        int64 address1
        string name1
        int64 address2
        string name2
        double similarity
        double confidence
        int flags
        int algorithm
        bool evaluate
        bool commentsported
        int basicblocks
        int edges
        int instructions
    }
    
    basicblock }o--|| function : belongs_to
    basicblock }o--|| basicblockalgorithm : uses
    basicblock {
        int id
        int functionid
        int64 address1
        int64 address2
        int algorithm
        bool evaluate
    }
    
    instruction }o--|| basicblock : belongs_to
    instruction {
        int basicblockid
        int64 address1
        int64 address2
    }
    
    functionalgorithm {
        int id
        string name
    }
    
    basicblockalgorithm {
        int id
        string name
    }
    
    commentsported {
        int64 address
    }
```

Key tables in the schema:

| Table | Purpose |
|-------|---------|
| `metadata` | Stores overall diff information including version, files, similarity metrics |
| `file` | Contains information about each binary file in the comparison |
| `function` | Stores matched functions with similarity metrics |
| `basicblock` | Contains matched basic blocks between functions |
| `instruction` | Stores matched instructions between basic blocks |
| `functionalgorithm` | Lists function matching algorithms used |
| `basicblockalgorithm` | Lists basic block matching algorithms used |
| `commentsported` | Tracks functions that have had comments ported |

Sources:
- [database_writer.cc:204-293](database_writer.cc:204-293) - Schema definition in `PrepareDatabase()` method

## Core Database Classes

BinDiff's database system is composed of several key classes that handle database operations:

### SQLite Wrapper Classes

```mermaid
classDiagram
    class SqliteDatabase {
        -database_: sqlite3*
        +Connect(filename): StatusOr~SqliteDatabase~
        +Disconnect(): void
        +Statement(statement): StatusOr~SqliteStatement~
        +StatementOrThrow(statement): SqliteStatement
        +Execute(statement): Status
        +Begin(): Status
        +Commit(): Status
        +Rollback(): Status
    }
    
    class SqliteStatement {
        -database_: sqlite3*
        -statement_: sqlite3_stmt*
        -parameter_: int
        -column_: int
        -got_data_: bool
        +Prepare(database, statement): StatusOr~SqliteStatement~
        +BindInt(value): SqliteStatement&
        +BindInt64(value): SqliteStatement&
        +BindDouble(value): SqliteStatement&
        +BindText(value): SqliteStatement&
        +BindNull(): SqliteStatement&
        +Into(value, is_null): SqliteStatement&
        +Execute(): Status
        +ExecuteOrThrow(): SqliteStatement&
        +Reset(): SqliteStatement&
        +GotData(): bool
    }
    
    SqliteStatement --> SqliteDatabase : uses
```

These classes provide C++ wrappers around the SQLite C API:

- `SqliteDatabase`: Manages a connection to a SQLite database
- `SqliteStatement`: Represents a prepared SQL statement with parameter binding and result extraction

Sources:
- [sqlite.h:32-105](sqlite.h:32-105) - Class definitions
- [sqlite.cc:29-247](sqlite.cc:29-247) - Implementations

### Database Writer and Reader Classes

```mermaid
classDiagram
    class Writer {
        <<interface>>
        +Write(CallGraph, CallGraph, FlowGraphs, FlowGraphs, FixedPoints): Status
    }
    
    class DatabaseWriter {
        -database_: SqliteDatabase
        -filename_: string
        -options_: Options
        +Create(path, options): StatusOr~DatabaseWriter~
        +Write(...): Status
        +Close(): void
        +WriteToTempDatabase(FixedPoint): void
        +DeleteFromTempDatabase(Address, Address): void
        -PrepareDatabase(): Status
        -WriteMetadata(...): Status
        -WriteMatches(...): Status
        -WriteAlgorithms(): Status
    }
    
    class DatabaseTransmuter {
        -database_: SqliteDatabase&
        -fixed_points_: TempFixedPoints
        -fixed_point_infos_: FixedPointInfos&
        +Write(...): Status
        +MarkPortedComments(...): void
        +DeleteTempFile(): void
        -DeleteMatches(TempFixedPoints): Status
    }
    
    class DatabaseReader {
        -database_: SqliteDatabase&
        -input_filename_: string
        -path_: string
        -temporary_directory_: string
        +Read(...): Status
        +ReadFullMatches(...): void
        +GetInputFilename(): string
        +GetPrimaryFilename(): string
        +GetSecondaryFilename(): string
    }
    
    Writer <|-- DatabaseWriter
    Writer <|-- DatabaseTransmuter
    DatabaseWriter --> SqliteDatabase : owns
    DatabaseTransmuter --> SqliteDatabase : references
    DatabaseReader --> SqliteDatabase : references
```

These classes handle reading and writing diff results:

- `DatabaseWriter`: Writes diff results to a database file
- `DatabaseTransmuter`: Modifies existing diff results in a database
- `DatabaseReader`: Reads diff results from a database into memory structures

Sources:
- [database_writer.h:33-147](database_writer.h:33-147) - Class definitions
- [database_writer.cc:102-552](database_writer.cc:102-552) - Core implementation methods

## Database Operations

This section describes key operations performed with the database system.

### Creating a Database

When creating a new BinDiff database, the system:

1. Establishes a connection to the SQLite file
2. Creates the schema tables
3. Populates algorithm lookup tables

```cpp
// Example of creating a database in the command line interface
auto database_writer = DatabaseWriter::Create(
    filename,
    DatabaseWriter::Options().set_include_function_names(
        !config::Proto().binary_format().exclude_function_names()));
```

Sources:
- [database_writer.cc:102-131](database_writer.cc:102-131) - `DatabaseWriter::Create` methods
- [main_portable.cc:741-749](main_portable.cc:741-749) - Example usage in command line tool

### Writing Diff Results

The `DatabaseWriter::Write` method writes diffing results to the database:

1. Begins a transaction
2. Writes metadata about the diff
3. Writes information about each binary
4. Writes function matches with similarity/confidence scores
5. Writes basic block matches
6. Writes instruction matches
7. Commits the transaction

Sources:
- [database_writer.cc:504-552](database_writer.cc:504-552) - `Write` method implementation
- [database_writer.cc:375-486](database_writer.cc:375-486) - `WriteMatches` method implementation

### Reading Diff Results

The `DatabaseReader::Read` method reads diffing results from a database:

1. Reads metadata about the binaries
2. Extracts match information
3. Populates in-memory structures with matches

Sources:
- [database_writer.cc:864-903](database_writer.cc:864-903) - `DatabaseReader::Read` method
- [ida/results.cc:775-835](ida/results.cc:775-835) - Example of loading results in IDA plugin

## Integration with BinDiff Components

The database system is integrated with several components of BinDiff:

### Command Line Interface Integration

```mermaid
flowchart LR
    CommandLine["Command Line<br>(main_portable.cc)"] --> Differ["Differ Engine<br>(differ.cc)"]
    Differ --> FixedPoints["Fixed Points<br>(Matches)"]
    FixedPoints --> ChainWriter["ChainWriter<br>(writer.cc)"]
    ChainWriter --> DBWriter["DatabaseWriter<br>(database_writer.cc)"]
    ChainWriter --> LogWriter["ResultsLogWriter<br>(log_writer.cc)"]
    DBWriter --> SqliteDB[("SQLite DB")]
    LogWriter --> LogFile["Results Log File"]
```

The command line interface uses the database system to:
- Store diffing results between binaries
- Track similarity metrics and match information

Sources:
- [main_portable.cc:283-296](main_portable.cc:283-296) - Writer setup
- [main_portable.cc:741-750](main_portable.cc:741-750) - Database writing

### IDA Plugin Integration

```mermaid
flowchart TD
    IDAPlugin["IDA Plugin<br>(ida/main_plugin.cc)"] --> Results["Results Class<br>(ida/results.cc)"]
    
    Results --> DatabaseWriter["DatabaseWriter<br>(database_writer.cc)"]
    Results --> DatabaseReader["DatabaseReader<br>(database_writer.cc)"]
    
    DatabaseWriter <--> SqliteDB[("SQLite DB")]
    DatabaseReader <--> SqliteDB
    
    Results --> MatchedView["MatchedFunctionsChooser"]
    Results --> UnmatchedView["UnmatchedFunctionsChooser"]
    Results --> StatsView["StatisticsChooser"]
    Results --> VisualDiff["Visual Diff"]
```

The IDA plugin uses the database system to:
- Save diffing results
- Load previous results for review
- Update results with manual matches
- Track ported comments between binaries

Sources:
- [ida/main_plugin.cc:656-701](ida/main_plugin.cc:656-701) - `WriteResults` function
- [ida/main_plugin.cc:775-889](ida/main_plugin.cc:775-889) - `LoadResults` method

## Temporary Database Usage

BinDiff uses temporary databases for several operations:

1. **Incremental Diffing**: Storing intermediate results during incremental diffing
2. **Visual Diffing**: Preparing data for visual diff operations
3. **Comment Porting**: Tracking which comments have been ported between binaries

Sources:
- [ida/results.cc:574-602](ida/results.cc:574-602) - Incremental diffing with temporary database
- [ida/results.cc:112-131](ida/results.cc:112-131) - Reading temporary flow graph information

## Performance Considerations

The database system includes several optimizations:

1. **Transaction Batching**: Multiple operations are grouped in a single transaction
2. **Prepared Statements**: SQL statements are prepared once and executed multiple times
3. **Indexes**: Key tables have indexes for faster lookups
4. **Lazy Loading**: Some data is loaded only when needed

Sources:
- [database_writer.cc:505-551](database_writer.cc:505-551) - Transaction usage in `Write` method
- [sqlite.cc:45-247](sqlite.cc:45-247) - Prepared statement implementation

## Error Handling

The database system uses Abseil's Status and StatusOr types for error handling:

- Methods return a `Status` to indicate success or failure
- Factory methods return a `StatusOr<T>` to provide either a value or error status
- Errors from SQLite are converted to appropriate Status objects

Sources:
- [sqlite.cc:29-32](sqlite.cc:29-32) - SQLite error to Status conversion
- [database_writer.cc:102-131](database_writer.cc:102-131) - Error handling in factory methods

## Conclusion

The Database System in BinDiff provides a reliable and efficient way to store and retrieve binary diffing results. It uses SQLite as its storage backend and offers a set of C++ classes for interacting with the database. The system seamlessly integrates with other components of BinDiff, enabling features like saving/loading diff results, incremental diffing, and comment porting.

Understanding the database system is essential for working with BinDiff results programmatically or extending the tool's functionality.

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [database_writer.cc](database_writer.cc)
- [differ.cc](differ.cc)
- [differ.h](differ.h)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [ida/main_plugin.cc](ida/main_plugin.cc)
- [ida/main_plugin.h](ida/main_plugin.h)
- [ida/results.cc](ida/results.cc)
- [ida/results.h](ida/results.h)
- [ida/visual_diff.cc](ida/visual_diff.cc)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DestinationCellRenderer.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DestinationCellRenderer.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTable.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTable.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTableModel.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTableModel.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/mainsettings/panels/GeneralPanel.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/mainsettings/panels/GeneralPanel.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/HelpMenu.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/HelpMenu.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/menubar/WorkspaceMenu.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/menubar/WorkspaceMenu.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/LogFormatter.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/LogFormatter.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java)
- [main_portable.cc](main_portable.cc)

</details>



This page provides an overview of the different ways users can interact with BinDiff. BinDiff offers three distinct user interfaces, each designed for different workflows and usage scenarios. For information about the core diffing engine used by these interfaces, see [Core Components](#2).

## Overview of User Interfaces

BinDiff provides three primary user interfaces:

1. **IDA Pro Plugin**: An integrated plugin for IDA Pro that allows binary diffing directly within the IDA environment
2. **Standalone Java UI**: A rich graphical interface for visualizing and exploring diff results
3. **Command-line Interface**: A non-interactive interface for batch processing and automation

These interfaces work together to provide a comprehensive binary diffing solution for different use cases.

### Interface Architecture

```mermaid
flowchart TB
    subgraph "User Interfaces"
        IDA["IDA Pro Plugin<br>(ida/main_plugin.cc)"]
        CLI["Command Line Interface<br>(main_portable.cc)"]
        JavaUI["Java UI<br>(java/ui/src/main/java/com/google/security/zynamics/bindiff)"]
    end

    subgraph "Core Diffing Engine"
        Differ["BinDiff Engine<br>(differ.cc)"]
        Database["Database Writer<br>(database_writer.cc)"]
    end

    IDA -- "Invokes" --> Differ
    CLI -- "Invokes" --> Differ
    
    IDA -- "Sends results<br>via TCP socket" --> JavaUI
    CLI -- "Can launch" --> JavaUI
    
    Differ -- "Writes results to" --> Database
    JavaUI -- "Reads from" --> Database
```

Sources: 
- [ida/main_plugin.cc:262-309]()
- [main_portable.cc:566-572]()
- [ida/visual_diff.cc:122-150]()

## IDA Pro Plugin Interface

The IDA Pro plugin allows users to perform binary diffing directly within the IDA Pro disassembler environment. It provides a seamless integration with IDA's interface and workflows.

### Plugin Functionality

The IDA plugin provides the following key capabilities:

- Diff the currently loaded binary against another one
- Load and save diff results
- Port comments and symbols between binaries
- Visualize matches through the Java UI
- Manage function matches

### Plugin Structure

```mermaid
classDiagram
    class Plugin {
        +Results* results()
        +ShowResults(ResultFlags)
        +VisualDiff(index, call_graph_diff)
        +DiscardResults(DiscardResultsKind)
        +ClearResults()
        +LoadResults()
        +Init()
        +Run()
    }

    class Results {
        +StatisticDescription GetStatisticDescription()
        +MatchDescription GetMatchDescription()
        +UnmatchedDescription GetUnmatchedDescription()
        +PrepareVisualDiff()
        +PortComments()
        +IncrementalDiff()
    }

    class ChooserInterfaces {
        +MatchedFunctionsChooser
        +UnmatchedFunctionsChooserPrimary 
        +UnmatchedFunctionsChooserSecondary
        +StatisticsChooser
    }

    Plugin --> Results : owns
    Plugin --> ChooserInterfaces : displays
```

Sources:
- [ida/main_plugin.h:27-74]()
- [ida/main_plugin.cc:278-404]()
- [ida/results.h:44-201]()

### UI Components

The plugin adds multiple views to IDA Pro to display diff results:

| Component | Purpose |
|-----------|---------|
| Matched Functions View | Shows functions that match between the two binaries |
| Unmatched Functions View (Primary) | Shows functions in the primary binary without matches |
| Unmatched Functions View (Secondary) | Shows functions in the secondary binary without matches |
| Statistics View | Shows statistical information about the diff |

The plugin also integrates with IDA's menu system, adding entries under a "BinDiff" menu.

Sources:
- [ida/main_plugin.cc:385-404]()
- [ida/matched_functions_chooser.cc]()
- [ida/unmatched_functions_chooser.cc]()
- [ida/statistics_chooser.cc]()

### Visual Diffing

When performing a visual diff, the plugin communicates with the Java UI through a TCP socket:

1. The plugin prepares the diff data
2. It sends a message to the Java UI (or launches it if not running)
3. The Java UI loads the diff database and displays the visual diff

```mermaid
sequenceDiagram
    participant User
    participant IDAPlugin as "IDA Plugin<br>(ida/main_plugin.cc)"
    participant Socket as "Socket Communication<br>(ida/visual_diff.cc)"
    participant JavaUI as "Java UI<br>(BinDiff.java)"
    
    User->>IDAPlugin: Request Visual Diff
    IDAPlugin->>IDAPlugin: PrepareVisualDiff()
    IDAPlugin->>Socket: SendGuiMessage()
    
    alt Java UI running
        Socket->>JavaUI: Send diff request via TCP
    else Java UI not running
        Socket->>JavaUI: Launch Java UI
        Socket->>JavaUI: Send diff request via TCP
    end
    
    JavaUI->>JavaUI: Load and display diff
    JavaUI-->>User: Show visual diff view
```

Sources:
- [ida/main_plugin.cc:278-309]()
- [ida/visual_diff.cc:61-150]()

## Standalone Java UI

The Java UI provides rich visualization capabilities for exploring binary diffs. It can be launched independently or through the IDA plugin.

### UI Architecture

```mermaid
classDiagram
    class BinDiff {
        +main()
        +isDesktopIntegrationDone()
        +applyLoggingChanges()
    }
    
    class MainWindow {
        +Controller controller
        +updateTitle()
        +getController()
    }
    
    class SocketServer {
        +listenForConnections()
        +processRequest()
    }
    
    class WorkspaceTabPanel {
        +showDiffResults()
        +manageDiffs()
    }
    
    class ViewTabPanel {
        +displayGraphicalDiff()
        +navigateFunctions()
    }
    
    BinDiff --> MainWindow : creates
    MainWindow --> WorkspaceTabPanel : contains
    MainWindow --> ViewTabPanel : contains
    BinDiff --> SocketServer : initializes
    SocketServer --> WorkspaceTabPanel : sends requests to
```

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:61-91]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java:45-194]()

### Key Components

The Java UI consists of several key components:

1. **Main Window**: The primary application window
2. **Workspace Panel**: For managing diff workspaces and results
3. **View Panel**: For visualizing the differences between functions
4. **Socket Server**: For receiving requests from the IDA plugin

### Menu Structure

The UI includes several menus:

| Menu | Purpose |
|------|---------|
| File/Workspace | Managing workspaces and diff results |
| Edit | Copy, paste, and editing operations |
| View | Control view options and layouts |
| Help | Access documentation and support |

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/menubar/WorkspaceMenu.java:42-183]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/HelpMenu.java:30-91]()

### Configuration Options

The Java UI offers extensive configuration options, including:

- General settings (IDA directory, workspace directory)
- Theme settings (UI font, code font)
- Logging options (log to file, log to console)

```mermaid
flowchart TD
    subgraph "Java UI Configuration System"
        Config["Config Class<br>(loads/saves settings)"]
        BinDiffConfig["BinDiffConfig<br>(access to settings)"]
        Settings["Settings Dialog<br>(UI for changing settings)"]
    end
    
    subgraph "Configuration Categories"
        General["General Settings<br>(directories, UI behavior)"]
        Theme["Theme Settings<br>(fonts, colors)"]
        Logging["Logging Settings<br>(verbosity, destinations)"]
    end
    
    Config --> BinDiffConfig : provides
    BinDiffConfig --> General : contains
    BinDiffConfig --> Theme : contains
    BinDiffConfig --> Logging : contains
    Settings --> BinDiffConfig : modifies
    
    User --> Settings : interacts with
```

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/mainsettings/panels/GeneralPanel.java:36-152]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java:31-127]()

## Command-Line Interface

The command-line interface (CLI) provides a non-interactive way to use BinDiff, suitable for batch processing and automation.

### Usage and Options

The CLI accepts various options and arguments:

```
Usage: bindiff [OPTION] DIRECTORY
  or:  bindiff [OPTION] PRIMARY SECONDARY
  or:  bindiff [OPTION] --primary=PRIMARY [--secondary=SECONDARY]
  or:  bindiff --ui [UIOPTION...]
```

Key options include:

| Option | Description |
|--------|-------------|
| `--primary` | Primary input file or directory for batch mode |
| `--secondary` | Secondary input file (optional) |
| `--output_dir` | Output directory (defaults to current directory) |
| `--output_format` | Output format(s): log, bin[ary], or none |
| `--ui` | Launch the BinDiff UI |
| `--config` | Specify config file name |

Sources:
- [main_portable.cc:508-518]()
- [main_portable.cc:72-89]()

### Batch Processing

The CLI supports batch processing of multiple files:

```mermaid
flowchart TD
    Input["Input Directory<br>(--primary)"] --> FileCollection["Collect Input Files<br>(BinExport or IDB files)"]
    
    FileCollection --> ExportIDBs["Export IDB files<br>(if present)"]
    FileCollection --> CreatePairs["Create Diff Pairs"]
    
    ExportIDBs --> DiffThreads["Create Diff Threads<br>(parallel processing)"]
    CreatePairs --> DiffThreads
    
    DiffThreads --> WriteResults["Write Results<br>(based on output_format)"]
    
    WriteResults --> LogOutput["Log Output<br>(results.log)"]
    WriteResults --> BinaryOutput["Binary Output<br>(*.BinDiff)"]
```

Sources:
- [main_portable.cc:346-430]()
- [main_portable.cc:169-319]()

### Output Formats

The CLI supports multiple output formats:

1. **Binary format** (`bin`): Creates a BinDiff database file (default)
2. **Log format** (`log`): Creates a human-readable text log
3. **None**: Performs the diff without writing to disk

The binary format can be loaded by the IDA plugin or Java UI for further analysis.

Sources:
- [main_portable.cc:75-81]()
- [main_portable.cc:273-297]()

## Interface Integration

The three interfaces are designed to work together, forming an integrated system for binary diffing and analysis.

### Integration Workflow

```mermaid
flowchart LR
    subgraph "Starting Points"
        IDA["IDA Pro Plugin"]
        CLI["Command Line"]
        Java["Java UI Standalone"]
    end

    subgraph "Processing"
        CoreEngine["BinDiff Engine<br>(differ.cc)"]
        Database["BinDiff Database<br>(*.BinDiff file)"]
    end

    subgraph "Visualization"
        JavaUI["Java UI<br>(Visual Diff View)"]
    end

    IDA -- "Direct diffing" --> CoreEngine
    CLI -- "Batch diffing" --> CoreEngine
    
    CoreEngine -- "Writes results" --> Database
    
    IDA -- "Visual diff request" --> JavaUI
    CLI -- "Launch with --ui" --> JavaUI
    Java -- "Open diff file" --> JavaUI
    
    Database -- "Load diff" --> JavaUI
```

Sources:
- [ida/main_plugin.cc:278-309]()
- [main_portable.cc:566-572]()
- [ida/visual_diff.cc:122-150]()

### Communication Mechanisms

The interfaces communicate through several mechanisms:

1. **File-based communication**: Through the BinDiff database files
2. **Socket communication**: Between the IDA plugin and Java UI
3. **Process launch**: The CLI or IDA plugin can launch the Java UI

Sources:
- [ida/visual_diff.cc:61-150]()
- [main_portable.cc:566-572]()

### Typical Workflows

Common workflows include:

1. **IDA-centric**: Use the IDA plugin to diff binaries, then visualize in the Java UI
2. **Batch processing**: Use the CLI to process multiple binaries, then review in the Java UI
3. **Standalone analysis**: Use the Java UI to open previously created diff files

Each interface serves a specific purpose while integrating with the others to provide a complete binary diffing solution.

Sources:
- [ida/main_plugin.cc:142-877]()
- [main_portable.cc:506-777]()

---

# Page: IDA Pro Plugin

# IDA Pro Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [database_writer.cc](database_writer.cc)
- [differ.cc](differ.cc)
- [differ.h](differ.h)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [ida/main_plugin.cc](ida/main_plugin.cc)
- [ida/main_plugin.h](ida/main_plugin.h)
- [ida/results.cc](ida/results.cc)
- [ida/results.h](ida/results.h)
- [ida/visual_diff.cc](ida/visual_diff.cc)
- [main_portable.cc](main_portable.cc)

</details>



The BinDiff IDA Pro Plugin integrates BinDiff's binary comparison capabilities directly into IDA Pro, allowing analysts to compare binaries without leaving their disassembly environment. This page documents the IDA Pro Plugin's architecture, functionality, and usage patterns. For information on the standalone BinDiff command-line interface, see [Command Line Interface](#3.3).

## Plugin Architecture and Integration

The BinDiff IDA Pro Plugin provides a seamless bridge between IDA Pro and the BinDiff core components. It enables users to perform binary diffing, visualize results, and transfer annotations between binaries directly within the IDA Pro interface.

### Component Overview

```mermaid
graph TD
    subgraph "IDA Pro Environment"
        idaPlugin["Plugin<br>(main_plugin.cc)"] 
        results["Results<br>(results.cc)"]
        matchedChooser["MatchedFunctionsChooser"]
        unmatchedChooser["UnmatchedFunctionsChooser"]
        statsChooser["StatisticsChooser"]
        visualDiff["Visual Diff<br>(visual_diff.cc)"]
    end
    
    subgraph "BinDiff Core Components"
        differ["Differ Engine<br>(differ.cc)"]
        database["Database Writer<br>(database_writer.cc)"]
        callGraph["Call Graph Analysis"]
        flowGraph["Flow Graph Analysis"]
    end
    
    subgraph "External Components"
        javaUI["BinDiff UI<br>(Java)"]
        binExportPlugin["BinExport Plugin"]
    end
    
    idaPlugin --> results: manages
    idaPlugin --> matchedChooser: creates
    idaPlugin --> unmatchedChooser: creates
    idaPlugin --> statsChooser: creates
    
    results --> differ: uses for diffing
    results --> database: stores results
    
    idaPlugin --> binExportPlugin: depends on
    idaPlugin --> visualDiff: launches
    visualDiff --> javaUI: communicates with
    
    differ --> callGraph: uses
    differ --> flowGraph: uses
```

Sources:
- [ida/main_plugin.h:26-74]()
- [ida/main_plugin.cc:15-93]()
- [ida/results.h:16-204]()
- [ida/visual_diff.cc:15-152]()
- [CMakeLists.txt:95-160]()

### Data Flow in Binary Diffing Process

```mermaid
flowchart TD
    subgraph "Input"
        primaryIDB["Primary IDB<br>(Current IDA database)"]
        secondaryIDB["Secondary IDB<br>(Selected IDA database)"]
    end
    
    subgraph "Export Process"
        exportPrimary["Export Primary<br>to BinExport"]
        exportSecondary["Export Secondary<br>to BinExport"]
    end
    
    subgraph "Internal Representation"
        callGraph1["Primary Call Graph"]
        callGraph2["Secondary Call Graph"]
        flowGraphs1["Primary Flow Graphs"]
        flowGraphs2["Secondary Flow Graphs"]
        matchContext["MatchingContext"]
        fixedPoints["Fixed Points<br>(Function/BB matches)"]
    end
    
    subgraph "Output"
        resultsDB["BinDiff Database"]
        matchedView["Matched Functions View"]
        unmatchedView["Unmatched Functions View"]
        statsView["Statistics View"]
        visualDiffUI["Visual Comparison UI"]
    end
    
    primaryIDB --> exportPrimary
    secondaryIDB --> exportSecondary
    
    exportPrimary --> callGraph1
    exportPrimary --> flowGraphs1
    exportSecondary --> callGraph2
    exportSecondary --> flowGraphs2
    
    callGraph1 --> matchContext
    callGraph2 --> matchContext
    flowGraphs1 --> matchContext
    flowGraphs2 --> matchContext
    
    matchContext --> fixedPoints
    
    fixedPoints --> resultsDB
    fixedPoints --> matchedView
    fixedPoints --> unmatchedView
    fixedPoints --> statsView
    fixedPoints --> visualDiffUI
```

Sources:
- [ida/main_plugin.cc:434-505]()
- [differ.cc:218-289]()
- [ida/results.cc:464-486]()

## Key Functionality

The BinDiff IDA Pro Plugin provides several core features that facilitate binary comparison and analysis:

### Binary Diffing

The plugin enables diffing of the currently open IDA database against another binary. The diffing process involves:

1. Exporting both binaries to BinExport format
2. Reading and processing the exported files
3. Creating call graphs and flow graphs
4. Applying matching algorithms to identify similarities
5. Storing and displaying the results

The diffing can be performed on entire binaries or filtered to specific address ranges for more targeted analysis.

```mermaid
sequenceDiagram
    participant User
    participant Plugin as "IDA Plugin"
    participant Exporter as "BinExport"
    participant Differ as "BinDiff Engine"
    participant UI as "IDA UI"
    
    User->>Plugin: Initiate diffing
    Plugin->>Plugin: Check prerequisites
    Plugin->>Exporter: Export primary IDB
    Plugin->>Exporter: Export secondary IDB
    Exporter-->>Plugin: Return BinExport files
    Plugin->>Differ: Create call graphs & flow graphs
    Plugin->>Differ: Perform diffing
    Differ-->>Plugin: Return matching results
    Plugin->>UI: Display matched functions
    Plugin->>UI: Display unmatched functions
    Plugin->>UI: Display statistics
```

Sources:
- [ida/main_plugin.cc:530-569]()
- [ida/main_plugin.cc:434-505]()
- [differ.cc:218-289]()

### Results Management

The plugin provides comprehensive management of diffing results:

| Function | Description |
|----------|-------------|
| Save Results | Saves the current diffing results to a BinDiff file (.BinDiff) |
| Load Results | Loads previously saved diffing results |
| Discard Results | Discards the current results (with option to save first) |
| Display Results | Shows matched functions, unmatched functions, and statistics |

Results are stored in a database format that contains information about matched functions, basic blocks, instructions, along with similarity scores and confidence values.

Sources:
- [ida/main_plugin.cc:745-786]()
- [ida/main_plugin.cc:793-889]()
- [ida/main_plugin.cc:311-336]()
- [database_writer.cc:102-131]()

### Comment Porting

One of the most valuable features is the ability to port comments and names from one binary to another. This functionality helps propagate annotations between different versions of the same binary or between similar binaries.

The comment porting process:
1. Identifies matching functions based on the diff results
2. Transfers function names, comments, and other annotations from the secondary binary to the primary binary
3. Applies filters based on confidence and similarity thresholds
4. Updates the IDA database with the ported information

Sources:
- [ida/main_plugin.cc:571-637]()
- [ida/results.cc:357-418]()
- [ida/results.cc:191-355]()

### Visual Diffing

The plugin can launch the BinDiff UI for visual comparison of matched functions:

1. The user selects a function match in the IDA Pro interface
2. The plugin prepares the visual diff data
3. The plugin sends a message to the BinDiff UI
4. The BinDiff UI displays a side-by-side comparison of the functions

This visual comparison provides a graphical representation of the structural similarities and differences between matched functions.

Sources:
- [ida/main_plugin.cc:279-309]()
- [ida/visual_diff.cc:61-150]()

## User Interface Components

The plugin extends IDA Pro's interface with several custom views for analyzing diff results:

### Results Choosers

The plugin provides three main chooser windows:

1. **Matched Functions Chooser**: Displays all function matches with their similarity scores and confidence values
2. **Unmatched Functions Chooser**: Shows functions in each binary that have no match in the other binary
3. **Statistics Chooser**: Provides overall statistics about the diffing results

These choosers allow users to navigate through the diffing results, sort by various criteria, and perform operations on selected matches.

```mermaid
graph TD
    subgraph "User Interface Components"
        plugin["Plugin (main controller)"]
        matchedChooser["Matched Functions Chooser"]
        unmatchedPrimary["Unmatched Primary Functions"]
        unmatchedSecondary["Unmatched Secondary Functions"]
        statsChooser["Statistics Chooser"]
        contextMenus["Context Menus"]
    end
    
    subgraph "Actions"
        diffAction["Diff Database"]
        loadAction["Load Results"]
        saveAction["Save Results"]
        portAction["Port Comments"]
        visualDiffAction["Visual Diff"]
        rediffAction["Incremental Diff"]
    end
    
    plugin --> matchedChooser: creates
    plugin --> unmatchedPrimary: creates
    plugin --> unmatchedSecondary: creates
    plugin --> statsChooser: creates
    
    matchedChooser --> contextMenus
    unmatchedPrimary --> contextMenus
    unmatchedSecondary --> contextMenus
    
    contextMenus --> diffAction
    contextMenus --> loadAction
    contextMenus --> saveAction
    contextMenus --> portAction
    contextMenus --> visualDiffAction
    contextMenus --> rediffAction
```

Sources:
- [ida/main_plugin.cc:385-404]()
- [ida/main_plugin.cc:942-963]()
- [ida/main_plugin.cc:364-383]()

### Menus and Actions

The plugin adds several menu items and keyboard shortcuts to IDA Pro:

| Action | Description | Keyboard Shortcut |
|--------|-------------|-------------------|
| Diff Database | Perform diffing between two databases | CTRL-6 |
| Load Results | Load previously saved diffing results | - |
| Save Results | Save current diffing results | - |
| Show Matched Functions | Display the matched functions chooser | - |
| Show Unmatched Functions | Display the unmatched functions choosers | - |
| Show Statistics | Display the statistics chooser | - |
| Port Comments | Transfer comments from one binary to another | - |
| Visual Diff | Launch the BinDiff UI for visual comparison | - |

Sources:
- [ida/main_plugin.h:43-46]()
- [ida/main_plugin.cc:942-1006]()

## Plugin Workflow

### Typical Usage Flow

```mermaid
stateDiagram-v2
    [*] --> Init: Launch IDA Plugin
    Init --> ExportBinaries: Select "Diff Database"
    ExportBinaries --> PerformDiff: Export Completed
    PerformDiff --> ViewResults: Diffing Complete
    
    ViewResults --> MatchedFunctions: View Matched Functions
    ViewResults --> UnmatchedFunctions: View Unmatched Functions
    ViewResults --> Statistics: View Statistics
    
    MatchedFunctions --> PortComments: Select & Port Comments
    MatchedFunctions --> VisualDiff: Select & Visual Diff
    MatchedFunctions --> ConfirmMatch: Manually Confirm Match
    
    PortComments --> ViewResults
    VisualDiff --> ViewResults
    ConfirmMatch --> IncrementalDiff: Rediff with Confirmed Matches
    
    IncrementalDiff --> ViewResults
    
    ViewResults --> SaveResults: Save Diff Results
    SaveResults --> [*]
```

Sources:
- [ida/main_plugin.cc:530-569]()
- [ida/main_plugin.cc:571-637]()
- [ida/main_plugin.cc:279-309]()
- [ida/main_plugin.cc:745-786]()

### Incremental Diffing

The plugin supports incremental diffing, which preserves manually confirmed matches and recalculates all other matches. This is useful when you want to fix certain matches and have the algorithm recompute the rest.

The process:
1. User marks certain matches as "confirmed"
2. User initiates incremental diffing
3. The plugin preserves confirmed matches and recalculates all other matches
4. Results are updated and displayed

Sources:
- [ida/main_plugin.cc:507-528]()
- [ida/results.cc:573-667]()

## Technical Implementation Details

### Plugin Initialization

The plugin follows IDA's plugin architecture. On initialization, it:
1. Sets up logging
2. Registers UI hooks
3. Creates actions and menus
4. Initializes the results storage

Sources:
- [ida/main_plugin.cc:60-67]()
- [ida/main_plugin.h:60-68]()
- [ida/CMakeLists.txt:23-70]()

### IDA Integration Points

The plugin integrates with IDA Pro through several hooks:

1. **Processor Hook**: Handles processor-related events
2. **IDB Hook**: Handles database-related events
3. **UI Hook**: Handles user interface events

These hooks allow the plugin to respond to various events in IDA, such as closing a database or right-clicking in a view.

Sources:
- [ida/main_plugin.cc:338-383]()

### Communication with BinDiff UI

For visual diffing, the plugin communicates with the standalone BinDiff UI through a TCP socket:

1. The plugin prepares a message containing the necessary information
2. The plugin attempts to send the message to the BinDiff UI on a specified port
3. If the BinDiff UI is not running, the plugin launches it
4. The plugin retries sending the message until successful or until a timeout occurs

Sources:
- [ida/visual_diff.cc:61-150]()
- [ida/main_plugin.cc:279-309]()

## Conclusion

The BinDiff IDA Pro Plugin provides a powerful integration of BinDiff's binary comparison capabilities into IDA Pro. It offers a streamlined workflow for diffing binaries, analyzing the results, porting comments, and visually comparing functions. This tight integration enhances the reverse engineering process by making it easier to transfer knowledge between different versions of binaries or similar binaries.

Sources:
- [ida/main_plugin.cc:15-93]()
- [ida/main_plugin.h:26-74]()
- [ida/results.h:16-204]()

---

# Page: Plugin Structure

# Plugin Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida/main_plugin.h](ida/main_plugin.h)
- [ida/names.cc](ida/names.cc)
- [ida/names.h](ida/names.h)
- [start_ui.cc](start_ui.cc)
- [start_ui.h](start_ui.h)

</details>



This page describes the internal structure of the BinDiff IDA Pro plugin, detailing its components and their interactions. The plugin integrates BinDiff's binary diffing capabilities into IDA Pro, allowing users to perform binary comparisons directly from the IDA interface. For information about the UI components of the plugin, see [UI Components](#3.1.2).

## Overview

The BinDiff IDA Pro plugin consists of a main plugin class that handles initialization, user commands, and interaction with both IDA Pro and the Java-based UI. The plugin provides functionality to compare the currently loaded binary with another binary, visualize differences, and manage diffing results.

```mermaid
graph TD
    subgraph "IDA Pro Environment"
        IDA["IDA Pro"]
        IDAPlugins["IDA Plugin Interface"]
    end
    
    subgraph "BinDiff IDA Plugin"
        Plugin["Plugin Class<br>(main_plugin.h)"]
        Results["Results Class<br>(results.h)"]
        Names["Names Module<br>(names.h)"]
    end
    
    subgraph "External Components"
        JavaUI["Java UI<br>(bindiff.jar)"]
        BinExport["BinExport Format"]
        DiffEngine["BinDiff Core Engine"]
    end
    
    IDA --> IDAPlugins
    IDAPlugins --> Plugin
    Plugin --> Results
    Plugin --> Names
    Plugin --> JavaUI
    Plugin --> BinExport
    Plugin --> DiffEngine
```

Sources: [ida/main_plugin.h:27-74](), [ida/names.h:15-32]()

## Plugin Class Structure

The core of the IDA Pro plugin is the `Plugin` class, which inherits from `binexport::IdaPlugin<Plugin>` template class. This class encapsulates all the functionality needed to interact with IDA Pro and the BinDiff system.

```mermaid
classDiagram
    class IdaPlugin {
        +virtual bool Init()
        +virtual bool Run(size_t argument)
        +virtual void Terminate()
    }
    
    class Plugin {
        -bool init_done_
        -bool alsologtostderr_
        -std::string log_filename_
        -std::unique_ptr~Results~ results_
        
        +Results* results()
        +bool alsologtostderr()
        +const std::string& log_filename()
        
        +absl::Status ClearResults()
        +bool LoadResults()
        +void ShowResults(ResultFlags flags)
        +void VisualDiff(uint32_t index, bool call_graph_diff)
        +bool DiscardResults(DiscardResultsKind kind)
        
        +bool Init()
        +void InitActions()
        +void InitMenus()
        +bool Run(size_t argument)
        +void Terminate()
        +void TermMenus()
    }
    
    IdaPlugin <|-- Plugin
```

Sources: [ida/main_plugin.h:27-74]()

### Key Plugin Components

The Plugin class contains the following key components and methods:

1. **Results Management**:
   - `results_`: A member variable holding a pointer to the current diffing results
   - `ClearResults()`: Clears the current results 
   - `LoadResults()`: Loads diffing results from a file
   - `ShowResults()`: Displays diffing results in the UI
   - `DiscardResults()`: Handles discarding results with optional save prompt

2. **UI Interaction**:
   - `InitActions()`: Initializes plugin actions
   - `InitMenus()`: Initializes plugin menus
   - `TermMenus()`: Cleans up menus on termination

3. **Diffing Operations**:
   - `VisualDiff()`: Launches visual diffing for a specific function

4. **Plugin Lifecycle**:
   - `Init()`: Initializes the plugin
   - `Run()`: Executes the plugin with a given argument
   - `Terminate()`: Cleans up resources when the plugin terminates

Sources: [ida/main_plugin.h:27-74]()

## Plugin Initialization and Execution Flow

The plugin follows a standard IDA Pro plugin lifecycle with initialization, execution, and termination phases.

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Plugin as "Plugin Class"
    participant Menus as "IDA Menus"
    participant DiffEngine as "BinDiff Engine"
    participant JavaUI as "Java UI"
    
    IDA->>Plugin: Load Plugin
    Plugin->>Plugin: Init()
    Plugin->>Menus: InitMenus()
    Plugin->>Plugin: InitActions()
    
    IDA->>Plugin: User Action (Run)
    Plugin->>DiffEngine: Perform Diff
    DiffEngine-->>Plugin: Return Results
    Plugin->>Plugin: Store Results
    
    IDA->>Plugin: Show Results
    Plugin->>JavaUI: StartUiWithOptions()
    
    IDA->>Plugin: Unload Plugin
    Plugin->>Plugin: Terminate()
    Plugin->>Menus: TermMenus()
```

Sources: [ida/main_plugin.h:60-68](), [start_ui.h:54-58](), [start_ui.cc:85-174]()

## Integration with Java UI

The plugin communicates with the Java-based UI component of BinDiff through the `StartUiWithOptions` function, which launches the Java UI with specific parameters.

```mermaid
graph TD
    subgraph "IDA Plugin"
        Plugin["Plugin Class"]
        VisualDiff["VisualDiff Method"]
        ShowResults["ShowResults Method"]
    end
    
    subgraph "UI Launcher"
        StartUI["StartUiWithOptions"]
        JavaHome["GetJavaHomeDir"]
        MemSize["GetPhysicalMemSize"]
    end
    
    subgraph "Java UI"
        JavaBinary["Java Binary (java/javaw)"]
        BindiffJar["bindiff.jar"]
    end
    
    Plugin --> VisualDiff
    Plugin --> ShowResults
    VisualDiff --> StartUI
    ShowResults --> StartUI
    StartUI --> JavaHome
    StartUI --> MemSize
    StartUI --> JavaBinary
    JavaBinary --> BindiffJar
```

Sources: [start_ui.h:26-52](), [start_ui.cc:85-174]()

### UI Launch Configuration

The `StartUiOptions` structure allows configuration of several parameters for the Java UI:

| Parameter | Description |
|-----------|-------------|
| `java_binary` | Path to the Java executable |
| `java_vm_options` | Additional Java VM options |
| `max_heap_size_mb` | Maximum heap size in MB (defaults to 75% of physical memory) |
| `bindiff_dir` | Directory where BinDiff is installed |

Sources: [start_ui.h:26-52](), [start_ui.cc:85-174]()

## Name and Comment Handling

The plugin includes functionality for retrieving line comments from IDA Pro through the `names.h` and `names.cc` modules. This is used for transferring comments between binaries during diffing operations.

```mermaid
graph TD
    subgraph "Name Handling Module"
        GetLineComment["GetLineComment"]
        GetLineComments["GetLineComments"]
        LineComment["LineComment Enum<br>(kAnterior, kPosterior)"]
    end
    
    subgraph "IDA SDK"
        GetExtraCmt["get_extra_cmt"]
    end
    
    GetLineComments --> GetLineComment
    GetLineComment --> GetExtraCmt
```

Sources: [ida/names.h:24-28](), [ida/names.cc:32-59]()

## Plugin Results Handling

The plugin maintains a `Results` object that contains information about the current diffing session. This includes:

- Matched functions between the primary and secondary binaries
- Statistical information about the matching process
- References to unmatched functions in both binaries

The `ResultFlags` enum controls what elements are displayed when showing results:

```
kResultsShowMatched = 1 << 0
kResultsShowStatistics = 1 << 1
kResultsShowPrimaryUnmatched = 1 << 2
kResultsShowSecondaryUnmatched = 1 << 3
kResultsShowAll = 0xffffffff
```

Sources: [ida/main_plugin.h:29-35]()

## Plugin Lifecycle Integration with IDA Pro

The plugin integrates with IDA Pro through the standard plugin interface, implementing the required lifecycle methods:

1. **Init**: Called when IDA Pro loads the plugin. The plugin initializes its internal state, registers menus and actions.
2. **Run**: Called when the user activates the plugin. Handles the actual diffing operations.
3. **Terminate**: Called when IDA Pro unloads the plugin. Cleans up resources.

This standard interface is implemented through the `binexport::IdaPlugin<Plugin>` template class, which provides the base functionality for IDA Pro plugins.

Sources: [ida/main_plugin.h:60-68]()

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida/main_plugin.h](ida/main_plugin.h)
- [ida/matched_functions_chooser.cc](ida/matched_functions_chooser.cc)
- [ida/matched_functions_chooser.h](ida/matched_functions_chooser.h)
- [ida/statistics_chooser.cc](ida/statistics_chooser.cc)
- [ida/statistics_chooser.h](ida/statistics_chooser.h)
- [ida/unmatched_functions_chooser.cc](ida/unmatched_functions_chooser.cc)
- [ida/unmatched_functions_chooser.h](ida/unmatched_functions_chooser.h)
- [match_colors.cc](match_colors.cc)
- [start_ui.cc](start_ui.cc)
- [start_ui.h](start_ui.h)
- [statistics.h](statistics.h)

</details>



This document describes the user interface components of the BinDiff IDA Pro plugin. It covers the various UI elements that allow users to interact with BinDiff functionality from within IDA Pro, including the different chooser views, available actions, and visual elements. For information about the standalone Java UI, see [Java UI](#3.2).

## Overview of UI Components

The BinDiff IDA Pro plugin provides several UI components to visualize and interact with binary diffing results. These components are integrated into IDA Pro's interface and follow IDA's UI conventions.

```mermaid
graph TD
    subgraph "BinDiff IDA Plugin UI Components"
        Plugin["Plugin<br>(Main Controller)"]
        MatchedChooser["MatchedFunctionsChooser<br>(Display matched functions)"]
        UnmatchedPrimary["UnmatchedFunctionsChooserPrimary<br>(Functions only in primary)"]
        UnmatchedSecondary["UnmatchedFunctionsChooserSecondary<br>(Functions only in secondary)"]
        Statistics["StatisticsChooser<br>(Diff statistics)"]
        VisualDiff["Visual Diff<br>(Flow graph comparison)"]
    end

    Plugin --> MatchedChooser
    Plugin --> UnmatchedPrimary
    Plugin --> UnmatchedSecondary
    Plugin --> Statistics
    Plugin --> VisualDiff

    subgraph "Actions"
        Delete["DeleteMatchesAction"]
        ViewCall["ViewCallGraphAction"]
        ViewFlow["ViewFlowGraphsAction"]
        Import["ImportSymbolsCommentsAction"]
        ImportExt["ImportSymbolsCommentsExternalAction"]
        Confirm["ConfirmMatchesAction"]
        CopyPrimary["CopyPrimaryAddressAction"]
        CopySecondary["CopySecondaryAddressAction"]
    end

    MatchedChooser --> Delete
    MatchedChooser --> ViewCall
    MatchedChooser --> ViewFlow
    MatchedChooser --> Import
    MatchedChooser --> ImportExt
    MatchedChooser --> Confirm
    MatchedChooser --> CopyPrimary
    MatchedChooser --> CopySecondary
```

Sources: [ida/main_plugin.h:26-74](), [ida/matched_functions_chooser.h:31-90](), [ida/unmatched_functions_chooser.h:99-142](), [ida/statistics_chooser.h:27-42]()

## Core UI Choosers

The BinDiff IDA plugin primarily uses IDA's chooser interface (list views) to display diffing results. There are four main chooser types:

1. **Matched Functions Chooser**: Displays functions that match between the primary and secondary binaries
2. **Primary Unmatched Functions Chooser**: Shows functions in the primary binary without matches
3. **Secondary Unmatched Functions Chooser**: Shows functions in the secondary binary without matches
4. **Statistics Chooser**: Displays statistical information about the binary comparison

These choosers are instantiated when a BinDiff result is loaded and provide the main interface for users to explore diffing results.

```mermaid
classDiagram
    class Plugin {
        +results_: Results*
        +Init()
        +Run(size_t)
        +ClearResults()
        +LoadResults()
        +ShowResults(ResultFlags)
        +VisualDiff(uint32_t, bool)
    }
    
    class Results {
        +GetNumMatches()
        +GetMatchDescription(size_t)
        +GetNumUnmatchedPrimary()
        +GetNumUnmatchedSecondary()
        +GetNumStatistics()
        +GetStatisticDescription(size_t)
    }
    
    class MatchedFunctionsChooser {
        +get_count()
        +get_row()
        +get_ea(size_t)
        +Refresh()
        +Close()
    }
    
    class UnmatchedFunctionsChooserPrimary {
        +get_count()
        +get_row()
        +get_ea(size_t)
        +Refresh()
        +Close()
    }
    
    class UnmatchedFunctionsChooserSecondary {
        +get_count()
        +get_row()
        +Refresh()
        +Close()
    }
    
    class StatisticsChooser {
        +get_count()
        +get_row()
        +Refresh()
        +Close()
    }
    
    Plugin "1" -- "1" Results : contains
    Plugin "1" -- "1" MatchedFunctionsChooser : displays
    Plugin "1" -- "1" UnmatchedFunctionsChooserPrimary : displays
    Plugin "1" -- "1" UnmatchedFunctionsChooserSecondary : displays
    Plugin "1" -- "1" StatisticsChooser : displays
    Results -- MatchedFunctionsChooser : provides data
    Results -- UnmatchedFunctionsChooserPrimary : provides data
    Results -- UnmatchedFunctionsChooserSecondary : provides data
    Results -- StatisticsChooser : provides data
```

Sources: [ida/main_plugin.h:47-56](), [ida/matched_functions_chooser.cc:66-172](), [ida/unmatched_functions_chooser.cc:45-86](), [ida/statistics_chooser.cc:25-42]()

## Matched Functions Chooser

The Matched Functions Chooser displays functions that have been matched between the primary and secondary binaries. It is the main UI component where users can see similarities between two binaries.

### Columns and Data Display

The Matched Functions Chooser displays the following columns:

| Column | Description |
|--------|-------------|
| Similarity | The similarity score (0.0-1.0) between the matched functions |
| Confidence | The confidence level (0.0-1.0) of the match |
| Change | The type of change detected (IDENTICAL, CHANGED, etc.) |
| EA Primary | Address of the function in the primary binary |
| Name Primary | Name of the function in the primary binary |
| EA Secondary | Address of the function in the secondary binary |
| Name Secondary | Name of the function in the secondary binary |
| Comments Ported | Indicator if comments have been ported ("X" if yes) |
| Algorithm | The algorithm that determined the match |
| Matched Basic Blocks | Number of matched basic blocks |
| Basic Blocks Primary | Total basic blocks in primary function |
| Basic Blocks Secondary | Total basic blocks in secondary function |
| Matched Instructions | Number of matched instructions |
| Instructions Primary | Total instructions in primary function |
| Instructions Secondary | Total instructions in secondary function |
| Matched Edges | Number of matched control flow edges |
| Edges Primary | Total edges in primary function |
| Edges Secondary | Total edges in secondary function |

Each row represents one function match. Matched functions are color-coded based on their similarity score, making it easy to identify high-confidence matches at a glance.

Sources: [ida/matched_functions_chooser.h:49-76](), [ida/matched_functions_chooser.cc:120-147]()

### Color Coding

The Matched Functions Chooser uses color coding to visually represent match similarity:

- High similarity matches appear in green shades
- Medium similarity matches appear in yellow/orange shades
- Low similarity matches appear in red shades
- Manual matches have a distinct color (typically purple)

The color scheme comes from the configured theme and uses a color ramp to represent the similarity spectrum from 0.0 to 1.0.

```mermaid
flowchart LR
    subgraph "Similarity Color Coding"
        direction LR
        S0["0.0<br>Low Similarity"] --- S3["0.3"] --- S5["0.5"] --- S7["0.7"] --- S10["1.0<br>High Similarity"]
        M["Manual Match"]
    end
```

Sources: [match_colors.cc:57-90]()

### Available Actions

The Matched Functions Chooser provides several contextual actions through its popup menu:

| Action | Description |
|--------|-------------|
| Delete match(es) | Removes the selected match(es) |
| View context in call graphs | Shows the selected functions in their call graph context |
| View flow graphs | Opens the visual diff view to compare function flow graphs |
| Import symbols/comments | Imports symbols and comments from secondary to primary |
| Import symbols/comments as external library | Imports as external library references |
| Confirm match(es) | Marks selected matches as manually confirmed |
| Copy primary address | Copies the primary function address to clipboard |
| Copy secondary address | Copies the secondary function address to clipboard |

Double-clicking on a row navigates to the primary function's address in the IDA view.

Sources: [ida/matched_functions_chooser.h:91-186](), [ida/matched_functions_chooser.cc:91-108]()

## Unmatched Functions Choosers

BinDiff provides two separate choosers for displaying unmatched functions:

1. **Primary Unmatched Functions Chooser**: Shows functions in the primary binary that don't have matches in the secondary binary
2. **Secondary Unmatched Functions Chooser**: Shows functions in the secondary binary that don't have matches in the primary binary

### Columns and Data Display

Both unmatched functions choosers display the following columns:

| Column | Description |
|--------|-------------|
| EA | Address of the function |
| Name | Name of the function |
| Basic Blocks | Number of basic blocks in the function |
| Instructions | Number of instructions in the function |
| Edges | Number of control flow edges in the function |

Sources: [ida/unmatched_functions_chooser.h:29-38](), [ida/unmatched_functions_chooser.cc:33-41]()

### Available Actions

The unmatched functions choosers provide the following actions:

- **Copy address**: Copies the function address to clipboard
- **Add match**: Opens a dialog to manually create a match with a function from the other binary

There are also modal versions of these choosers (`UnmatchedFunctionsAddMatchChooserPrimary` and `UnmatchedFunctionsAddMatchChooserSecondary`) that appear when a user wants to create a manual match.

Sources: [ida/unmatched_functions_chooser.h:103-107](), [ida/unmatched_functions_chooser.h:127-130]()

## Statistics Chooser

The Statistics Chooser provides a simple two-column view displaying various metrics about the binary comparison:

| Column | Description |
|--------|-------------|
| Name | The name of the statistic |
| Value | The numerical value |

The statistics include metrics such as:
- Function match counts (library vs. non-library)
- Basic block match counts
- Instruction match counts
- Edge match counts
- Counts for primary and secondary binaries

Sources: [ida/statistics_chooser.h:40-45](), [ida/statistics_chooser.cc:30-42](), [statistics.h:27-162]()

## User Interaction Flow

The following diagram illustrates how users typically interact with the BinDiff IDA plugin UI components:

```mermaid
sequenceDiagram
    actor User
    participant Plugin as "Plugin<br>(Main Controller)"
    participant MatchedChooser as "MatchedFunctionsChooser"
    participant UnmatchedChooser as "UnmatchedFunctionsChooser"
    participant VisualDiff as "Visual Diff"
    participant Results as "Results"
    
    User->>Plugin: Start BinDiff (Ctrl+6)
    activate Plugin
    Plugin->>Results: Load BinDiff results
    activate Results
    Results-->>Plugin: Return results data
    deactivate Results
    
    Plugin->>MatchedChooser: Show matched functions
    Plugin->>UnmatchedChooser: Show unmatched functions
    Plugin->>Plugin: Show statistics
    deactivate Plugin
    
    User->>MatchedChooser: Select function(s)
    activate MatchedChooser
    User->>MatchedChooser: Right-click for context menu
    MatchedChooser-->>User: Show available actions
    User->>MatchedChooser: Choose "View flow graphs"
    MatchedChooser->>Plugin: Request visual diff
    deactivate MatchedChooser
    
    activate Plugin
    Plugin->>VisualDiff: Open visual diff for selected function(s)
    deactivate Plugin
    
    activate VisualDiff
    VisualDiff-->>User: Display flow graph comparison
    deactivate VisualDiff
    
    User->>MatchedChooser: Select function(s)
    activate MatchedChooser
    User->>MatchedChooser: Choose "Import symbols/comments"
    MatchedChooser->>Plugin: Request import
    deactivate MatchedChooser
    
    activate Plugin
    Plugin->>Results: Import symbols/comments
    Plugin->>MatchedChooser: Refresh display
    deactivate Plugin
```

Sources: [ida/main_plugin.h:52-56](), [ida/matched_functions_chooser.cc:91-108]()

## Visual Diff Interface

The Visual Diff interface is launched when a user selects the "View flow graphs" action from the Matched Functions Chooser. It provides a side-by-side comparison of the control flow graphs for matched functions, showing:

1. Matched basic blocks and their similarities
2. Control flow differences
3. Instruction-level differences

The Visual Diff can be launched in two modes:
- Function flow graph comparison
- Call graph context view

The interface is initiated through the `VisualDiff` method in the Plugin class, which communicates with the standalone Java UI to display the graphical comparison.

Sources: [ida/main_plugin.h:56]()

## Launching the Standalone UI

The BinDiff IDA plugin can launch the standalone Java UI for more advanced visualization and comparison features. This is handled by the `StartUiWithOptions` function, which:

1. Locates the Java runtime
2. Sets appropriate memory limits based on system resources
3. Launches the Java UI with the correct parameters for the current diff

```mermaid
flowchart TD
    subgraph "Java UI Launch Process"
        StartUI["StartUiWithOptions()"]
        JavaHome["GetJavaHomeDir()"]
        MemSize["GetPhysicalMemSize()"]
        Launcher["Create Java Process"]
        JavaUI["Java UI"]
        
        StartUI --> JavaHome
        StartUI --> MemSize
        StartUI --> Launcher
        Launcher --> JavaUI
    end
```

Sources: [start_ui.cc:85-174](), [start_ui.h:25-58]()

## Relationship to Other Components

The UI components of the IDA plugin interact closely with other parts of the BinDiff system:

```mermaid
flowchart TD
    subgraph "UI Components"
        Plugin["Plugin"]
        MatchedChooser["MatchedFunctionsChooser"]
        UnmatchedPrimaryChooser["UnmatchedFunctionsChooserPrimary"]
        UnmatchedSecondaryChooser["UnmatchedFunctionsChooserSecondary"]
        StatisticsChooser["StatisticsChooser"]
    end
    
    subgraph "Core Components"
        Results["Results"]
        Differ["Differ Engine"]
        Database["Database"]
    end
    
    subgraph "External Components"
        JavaUI["Java UI"]
        IDA["IDA Pro"]
    end
    
    Plugin --> Results
    Results --> Differ
    Results --> Database
    Results --> MatchedChooser
    Results --> UnmatchedPrimaryChooser
    Results --> UnmatchedSecondaryChooser
    Results --> StatisticsChooser
    Plugin --> JavaUI
    IDA --> Plugin
```

Sources: [ida/main_plugin.h:47-56](), [start_ui.h:56-58]()

---

# Page: Java UI

# Java UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/build.gradle](java/build.gradle)
- [java/settings.gradle](java/settings.gradle)
- [java/ui/build.gradle](java/ui/build.gradle)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/config/DebugConfigItem.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/config/DebugConfigItem.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DestinationCellRenderer.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DestinationCellRenderer.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTable.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTable.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTableModel.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTableModel.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/mainsettings/panels/GeneralPanel.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/mainsettings/panels/GeneralPanel.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/DebugMenu.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/DebugMenu.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/HelpMenu.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/HelpMenu.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/menubar/WorkspaceMenu.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/menubar/WorkspaceMenu.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/LogFormatter.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/LogFormatter.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java)
- [java/zylib/build.gradle](java/zylib/build.gradle)
- [packaging/dmg/Distribution.xml](packaging/dmg/Distribution.xml)

</details>



The Java UI is BinDiff's standalone graphical user interface that allows users to interact with the binary diffing engine without requiring IDA Pro. This document describes the architecture, components, and functionality of the Java UI. For information about the IDA Pro plugin interface, see [IDA Pro Plugin](#3.1).

## Overview

The Java UI provides a platform-independent graphical interface for BinDiff that allows users to:
- Create and manage workspaces
- View and analyze binary differences
- Navigate through matched and unmatched functions
- Explore flow graphs and call graphs visually

The UI is built using Java Swing and is compatible with Windows, Linux, and macOS.

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:60-386]()

## Architecture

The Java UI is structured according to an MVC (Model-View-Controller) pattern, with clear separation between data models, visual components, and control logic.

```mermaid
classDiagram
    class BinDiff {
        +main(String[])
        -initializeConfigFile()
        -initializeLogging()
        -initializeTheme()
        -initializeDesktop()
        -initializeSocketServer()
    }
    
    class MainWindow {
        -WindowFunctions controller
        -String titlePath
        +updateTitle()
        +setTitle()
    }
    
    class Workspace {
        +getWorkspaceFilePath()
        +isLoaded()
        +addListener()
        +removeListener()
    }
    
    class TabPanelManager {
        +getWorkspaceTabPanel()
        +getViewTabPanel()
    }
    
    class WorkspaceTabPanel {
        +getController()
        +getWorkspaceTree()
    }
    
    class WorkspaceTabPanelFunctions {
        +newWorkspace()
        +loadWorkspace()
        +closeWorkspace()
        +exitBinDiff()
    }
    
    class SocketServer {
        +startListening()
    }

    BinDiff --> MainWindow : creates
    BinDiff --> Workspace : creates
    BinDiff --> SocketServer : creates
    MainWindow --> WindowFunctions : uses
    WindowFunctions --> TabPanelManager : manages
    TabPanelManager --> WorkspaceTabPanel : contains
    WorkspaceTabPanel --> WorkspaceTabPanelFunctions : uses
    WorkspaceTabPanelFunctions --> Workspace : manages
```

The architecture follows these principles:
- **Main Entry Point**: `BinDiff` class initializes the application environment and creates the main components
- **UI Container**: `MainWindow` serves as the primary container for all UI components
- **Data Model**: `Workspace` manages the data representations and project state
- **Controllers**: Classes like `WorkspaceTabPanelFunctions` handle user interactions
- **Cross-Component Communication**: Event listeners and a socket server facilitate communication between components

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:60-386](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java:45-194]()

## Application Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant BinDiff as "BinDiff"
    participant Config as "Configuration"
    participant MainWindow as "MainWindow"
    participant Workspace as "Workspace"
    participant SocketServer as "SocketServer"
    
    User->>BinDiff: Launch application
    BinDiff->>Config: initializeConfigFile()
    BinDiff->>BinDiff: initializeLogging()
    BinDiff->>BinDiff: initializeTheme()
    BinDiff->>BinDiff: initializeDesktop()
    BinDiff->>Workspace: create
    BinDiff->>MainWindow: create(workspace)
    MainWindow->>MainWindow: initWindow()
    MainWindow->>MainWindow: setVisible(true)
    BinDiff->>SocketServer: startListening()
    
    User->>MainWindow: Interact with UI
    MainWindow->>Workspace: Update state
    
    User->>MainWindow: Close window
    MainWindow->>BinDiff: exitBinDiff()
    BinDiff->>Config: Save settings
    BinDiff->>BinDiff: Terminate
```

The application lifecycle involves:
1. Initialization of configuration, logging, and UI components
2. Creation of the workspace and main window
3. Setup of a socket server for communication with external components
4. User interaction with the UI
5. Graceful shutdown with state saving

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:350-386]()

## Key Components

### Main Window

The `MainWindow` class serves as the primary window for the Java UI application. It manages:
- Window state (size, position, maximized state)
- Title display with workspace information
- Tab management for different views
- Window events (closing, resizing)

```java
setTitle(workspace.getWorkspaceFilePath());
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java:45-194]()

### Workspace Management

The workspace functionality enables users to:
- Create new workspaces
- Load existing workspaces
- Close workspaces
- Track recently used workspaces

The `WorkspaceMenu` class provides the UI for these operations:

```java
loadWorkspaceMenuItem = GuiUtils.buildMenuItem(
    "Open Workspace...", 'O', KeyEvent.VK_O, ctrlDownMask, e -> controller.loadWorkspace());
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/menubar/WorkspaceMenu.java:42-183]()

### UI Theming and Appearance

The Java UI supports customizable themes with settings for:
- UI fonts
- Code fonts
- General appearance settings

The theme initialization happens in the `BinDiff` class:

```java
private static void initializeTheme() {
    ThemeConfigItem theme = BinDiffConfig.getInstance().getThemeSettings();
    
    Font uiFont = theme.getUiFont();
    if (Arrays.binarySearch(allFonts, uiFont.getFamily()) >= 0) {
        GuiHelper.setDefaultFont(uiFont);
    }
    
    final Font codeFont = theme.getCodeFont();
    if (Arrays.binarySearch(allFonts, codeFont.getFamily()) >= 0) {
        GuiHelper.setMonospacedFont(codeFont);
    }
    // ...
}
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:132-189]()

### Logging System

The Java UI includes a comprehensive logging system that:
- Supports both console and file logging
- Uses different log levels (debug, info, warning, error)
- Formats log messages with timestamps and source information

```java
public static void setLogLevel(final Level level) {
    consoleHandler.setLevel(level);
    if (fileHandler != null) {
        fileHandler.setLevel(level);
    }
    rootLogger.setLevel(level);
}
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java:31-127](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/LogFormatter.java:27-88]()

### Socket Server

The Java UI includes a socket server that:
- Listens for connections from external components (e.g., IDA plugin)
- Facilitates communication between the Java UI and other BinDiff components
- Enables remote control of the UI

```java
private static void initializeSocketServer(Component window, WorkspaceTabPanelFunctions controller) {
    SwingUtilities.invokeLater(() -> {
        int port = Constants.getSocketPort();
        try {
            new SocketServer(port, controller).startListening();
        } catch (IOException e) {
            CMessageBox.showError(window, 
                String.format("Could not listen on port %s. BinDiff exits.", port));
            System.exit(1);
        }
    });
}
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:287-303]()

## Platform Integration

```mermaid
flowchart TB
    subgraph "Java UI Platform Integration"
        JUI["Java UI Application"]
        
        subgraph "Desktop Integration"
            Mac["macOS Menu Bar"]
            Win["Windows Integration"]
            Linux["Linux Desktop"]
        end
        
        subgraph "External Communication"
            IDA["IDA Plugin Connection"]
            CMD["Command Line Interface"]
        end
        
        subgraph "File System"
            Config["Configuration Files"]
            Logs["Log Files"]
            Workspace["Workspace Files"]
        end
    end
    
    JUI --> Mac
    JUI --> Win
    JUI --> Linux
    
    IDA -->|Socket| JUI
    CMD -->|Arguments| JUI
    
    JUI -->|Read/Write| Config
    JUI -->|Write| Logs
    JUI -->|Read/Write| Workspace
```

The Java UI integrates with the host operating system through:

### Desktop Integration

The UI adapts to the host platform for a native look and feel:
- On macOS, it uses the system menu bar and follows Apple Human Interface Guidelines
- On Windows and Linux, it adjusts its appearance accordingly

```java
private static void initializeDesktop(Desktop desktop) {
    try {
        desktop.setAboutHandler(e -> {
            if (controller != null) {
                controller.showAboutDialog();
            }
        });
    } catch (UnsupportedOperationException e) {
        /* Ignore */
    }
    // ...
}
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:305-342]()

### Configuration Management

The UI uses a configuration system that:
- Stores user preferences
- Maintains workspace history
- Persists UI state between sessions

```java
private static void initializeConfigFile() {
    if (Config.getInstance().getVersion() < Constants.CONFIG_FILEVERSION) {
        int answer = CMessageBox.showYesNoWarning(
            null,
            "Your configuration file is obsolete. Do you want to overwrite it with a new " +
            "default configuration file?");
        // ...
    }
}
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:111-130]()

## Dependencies and Build System

The Java UI has several key dependencies:

| Dependency | Purpose |
|------------|---------|
| Swing/AWT | User interface components |
| Google Protobuf | Data serialization |
| gRPC | Remote procedure calls |
| SQLite JDBC | Database access |
| JFreeChart | Charting and visualization |
| Batik | SVG rendering |
| yFiles | Graph visualization (commercial) |

The build system uses Gradle to:
- Manage dependencies
- Compile Java sources
- Generate protobuf code
- Create an obfuscated JAR file
- Package for distribution

Sources: [java/ui/build.gradle:15-159](), [java/build.gradle:15-80]()

## Packaging and Distribution

The Java UI is distributed as part of the BinDiff package, with platform-specific installers:

- **Windows**: MSI installer
- **Linux**: Debian package
- **macOS**: DMG disk image

```xml
<installer-gui-script minSpecVersion="2">
  <title>BinDiff</title>
  <allowed-os-versions>
    <os-version min="10.13"/>
  </allowed-os-versions>
  <!-- ... -->
</installer-gui-script>
```

Sources: [packaging/dmg/Distribution.xml:17-40]()

## Debug Features

The Java UI includes debug features that can be enabled through command-line arguments or configuration settings:

```java
private static final Option DEBUG_MENU =
    Option.builder().longOpt("debug_menu").desc("Display the \"Debug\" menu").build();
```

When enabled, the debug menu provides additional options for developers and advanced users:

```java
public class DebugMenu extends JMenu {
  public DebugMenu(final TabPanelFunctions controller) {
    super("Debug");

    final JCheckBoxMenuItem showSuperGraphMenuItem = new JCheckBoxMenuItem("Show Super Graph");
    // ...
  }
}
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:70-71](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/DebugMenu.java:25-49]()

## Conclusion

The Java UI provides a comprehensive graphical interface for BinDiff that is platform-independent and feature-rich. It follows modern software design principles and integrates closely with the core diffing engine to provide a seamless user experience for binary diffing operations.

For more details on the UI architecture, see [UI Architecture](#3.2.1). For information on how the diffing process works in the UI, see [Diffing Process](#3.2.2).

---

# Page: UI Architecture

# UI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/build.gradle](java/build.gradle)
- [java/settings.gradle](java/settings.gradle)
- [java/ui/build.gradle](java/ui/build.gradle)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/config/DebugConfigItem.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/config/DebugConfigItem.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DestinationCellRenderer.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DestinationCellRenderer.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTable.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTable.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTableModel.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTableModel.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/mainsettings/panels/GeneralPanel.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/mainsettings/panels/GeneralPanel.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/DebugMenu.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/DebugMenu.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/HelpMenu.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/HelpMenu.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/menubar/WorkspaceMenu.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/menubar/WorkspaceMenu.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/LogFormatter.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/LogFormatter.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java)
- [java/zylib/build.gradle](java/zylib/build.gradle)
- [packaging/dmg/Distribution.xml](packaging/dmg/Distribution.xml)

</details>



This document describes the architecture of BinDiff's standalone Java user interface. The UI follows a Model-View-Controller (MVC) design pattern and is built using Java Swing. For information about the IDA Pro plugin interface, see [IDA Pro Plugin](#3.1).

## Overview

The BinDiff Java UI is a standalone application that provides a graphical interface for comparing binary files using the BinDiff engine. The UI allows users to manage workspaces, view and analyze binary differences, and navigate through matched and unmatched functions.

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:13-387]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java:13-194]()

## Component Architecture

```mermaid
graph TD
    subgraph "User Interface Layer"
        MainWindow["MainWindow<br>(MainWindow.java)"]
        WorkspaceTabPanel["WorkspaceTabPanel<br>(Workspace management)"]
        ViewTabPanel["ViewTabPanel<br>(Diff visualization)"]
        FunctionDiffViewTabPanel["FunctionDiffViewTabPanel<br>(Function-level diff)"]
        Menus["Menu System<br>(WorkspaceMenu, HelpMenu, etc.)"]
    end
    
    subgraph "Controller Layer"
        WindowFunctions["WindowFunctions<br>(Main window controller)"]
        WorkspaceTabPanelFunctions["WorkspaceTabPanelFunctions<br>(Workspace operations)"]
        TabPanelFunctions["TabPanelFunctions<br>(Base controller)"]
    end
    
    subgraph "Model Layer"
        Workspace["Workspace<br>(Project data)"]
        Config["Config<br>(Application settings)"]
    end
    
    subgraph "External Integration"
        SocketServer["SocketServer<br>(IPC with IDA/other tools)"]
        Logger["Logger<br>(Logging system)"]
    end
    
    BinDiffLauncher["BinDiff<br>(Main launcher)"]
    
    BinDiffLauncher --> MainWindow
    BinDiffLauncher --> SocketServer
    BinDiffLauncher --> Logger
    BinDiffLauncher --> Config
    
    MainWindow --> WindowFunctions
    MainWindow --> WorkspaceTabPanel
    MainWindow --> ViewTabPanel
    MainWindow --> FunctionDiffViewTabPanel
    MainWindow --> Menus
    
    WindowFunctions --> WorkspaceTabPanelFunctions
    WorkspaceTabPanelFunctions -.-> TabPanelFunctions
    
    WorkspaceTabPanel --> Workspace
    WorkspaceTabPanelFunctions --> Workspace
    
    SocketServer --> WorkspaceTabPanelFunctions
```

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:61-386]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java:45-194]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/WorkspaceTabPanelFunctions.java]()

## Initialization Process

The initialization process for the BinDiff UI includes several key steps that prepare the environment, set up visual components, and establish connections with external systems.

```mermaid
sequenceDiagram
    participant Main as "main() method"
    participant BinDiff as "BinDiff"
    participant Config as "Config"
    participant Logger as "Logger"
    participant Desktop as "Desktop Integration"
    participant Window as "MainWindow"
    participant Socket as "SocketServer"
    
    Main->>BinDiff: main(args)
    BinDiff->>BinDiff: invokeLater()
    BinDiff->>Config: initializeConfigFile()
    BinDiff->>Logger: initializeLogging()
    BinDiff->>BinDiff: initializeTheme()
    BinDiff->>Desktop: initializeDesktop() if supported
    BinDiff->>BinDiff: parseCommandLine(args)
    BinDiff->>BinDiff: initializeGlobalTooltipDelays()
    BinDiff->>BinDiff: initializeStandardHotKeys()
    BinDiff->>Window: new MainWindow(workspace)
    BinDiff->>Window: setVisible(true)
    BinDiff->>Socket: initializeSocketServer()
    BinDiff->>Window: loadWorkspace(path) if specified
```

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:350-386]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:107-219]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:287-303]()

## Core Classes and Responsibilities

### Application Launcher
`BinDiff` (in `BinDiff.java`) serves as the main entry point for the UI application. It:
- Initializes configuration, logging, and UI components
- Sets up platform integration (macOS, Windows, Linux)
- Creates and shows the main window
- Establishes IPC channels for communication with other tools

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:61-386]()

### Main Window and UI Components
`MainWindow` serves as the primary container for all UI components:
- Uses Java Swing JFrame as its base
- Manages tabbed panels for different views
- Maintains workspace state and updates window title accordingly
- Handles window events (resize, close, etc.)

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java:45-194]()

### Tab Panels
The UI uses a tabbed panel system to organize different views:

1. **WorkspaceTabPanel**: For managing workspaces and projects
2. **ViewTabPanel**: For viewing and analyzing diff results
3. **FunctionDiffViewTabPanel**: For examining function-level differences

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java:23-25]()

### Controllers
Controllers implement the application logic and handle user interactions:

1. **WindowFunctions**: Controls the main window behavior
2. **WorkspaceTabPanelFunctions**: Handles workspace operations (open, save, close)
3. **TabPanelFunctions**: Base controller class with common functionality

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java:47]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:74]()

### Menu System
The UI includes a menu system with various components:

```mermaid
classDiagram
    class JMenu {
        +String text
        +add(JMenuItem)
    }
    
    class WorkspaceMenu {
        +static final int MAX_RECENT
        -WorkspaceTabPanelFunctions controller
        +dispose()
        +closedWorkspace()
        +loadedWorkspace(Workspace)
    }
    
    class HelpMenu {
        -TabPanelFunctions controller
    }
    
    class DebugMenu {
        -TabPanelFunctions controller
    }
    
    JMenu <|-- WorkspaceMenu
    JMenu <|-- HelpMenu
    JMenu <|-- DebugMenu
    
    WorkspaceMenu *-- WorkspaceTabPanelFunctions : uses
    WorkspaceMenu ..|> WorkspaceListener : implements
    HelpMenu *-- TabPanelFunctions : uses
    DebugMenu *-- TabPanelFunctions : uses
```

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/WorkspaceMenu.java:42-183]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/HelpMenu.java:29-91]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/DebugMenu.java:25-49]()

## Configuration and Logging

The UI includes comprehensive configuration and logging systems:

### Configuration
- Managed through the `Config` class
- Settings stored in protobuf format
- Covers UI preferences, history, themes, and debug options

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:111-129]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/config/DebugConfigItem.java:18-46]()

### Logging
- Uses Java's built-in logging with custom formatters
- Supports console and file logging
- Configurable log levels for different components

```mermaid
classDiagram
    class Logger {
        -java.util.logging.Logger rootLogger
        -LogFormatter formatter
        -ConsoleHandler consoleHandler
        -FileHandler fileHandler
        +setFileHandler(FileHandler)
        +setConsoleLogging(boolean)
        +setFileLogging(boolean)
        +setLogLevel(Level)
        +getDefaultLoggingDirectoryPath()
        +getLoggingFilePath(String)
    }
    
    class LogFormatter {
        +format(LogRecord)
    }
    
    Logger *-- LogFormatter : uses
    LogFormatter --|> SimpleFormatter : extends
```

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java:31-127]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/LogFormatter.java:27-88]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:198-214]()

## Platform Integration

The UI integrates with the host platform to provide a native experience:

- **macOS**: Menu bar integration, about/preferences handlers
- **Windows**: Standard application behaviors
- **Linux**: Desktop integration where supported

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:77-97]()
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:305-341]()

## External Dependencies

The UI relies on several external libraries:

| Library | Purpose |
|---------|---------|
| yFiles | Graph visualization engine |
| gRPC | IPC communication |
| SQLite JDBC | Database access |
| Protobuf | Data serialization |
| JFreeChart | Chart visualization |
| Apache Batik | SVG rendering |

Sources:
- [java/ui/build.gradle:48-73]()
- [java/build.gradle:15-62]()

## Inter-Process Communication

The UI communicates with other components (like the IDA Pro plugin) through a socket server:

- Socket server initialized during application startup
- Listens for commands from external tools
- Delegates actions to the workspace controller

Sources:
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:287-303]()

## Building and Packaging

The UI is built using Gradle:

- `java/build.gradle`: Main build configuration
- `java/ui/build.gradle`: UI-specific build settings
- `java/settings.gradle`: Project structure definition

For macOS, the UI is packaged into a DMG for distribution:
- `packaging/dmg/Distribution.xml`: macOS package definition

Sources:
- [java/ui/build.gradle:15-159]()
- [java/build.gradle:15-79]()
- [java/settings.gradle:15-16]()
- [packaging/dmg/Distribution.xml:17-40]()

---

# Page: Diffing Process

# Diffing Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/config/ThemeConfigItem.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/config/ThemeConfigItem.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/graph/BinDiffGraph.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/graph/BinDiffGraph.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/graph/eventhandlers/GraphLayoutEventHandler.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/graph/eventhandlers/GraphLayoutEventHandler.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DestinationCellRenderer.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DestinationCellRenderer.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DirectoryDiffDialog.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DirectoryDiffDialog.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTable.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTable.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTableModel.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/IdbPairTableModel.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/mainsettings/panels/GeneralPanel.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/mainsettings/panels/GeneralPanel.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/HelpMenu.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/HelpMenu.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/WorkspaceTabPanelFunctions.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/WorkspaceTabPanelFunctions.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/DirectoryDiffImplementation.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/DirectoryDiffImplementation.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/NewDiffImplementation.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/NewDiffImplementation.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/menubar/WorkspaceMenu.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/menubar/WorkspaceMenu.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/viewtabpanel/ViewTabPanelFunctions.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/viewtabpanel/ViewTabPanelFunctions.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/window/MainWindow.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/LogFormatter.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/LogFormatter.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/logging/Logger.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/DiffProcess.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/DiffProcess.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/project/Workspace.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/project/Workspace.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/project/diff/DiffLoader.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/project/diff/DiffLoader.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/project/diff/FunctionDiffViewSaver.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/project/diff/FunctionDiffViewSaver.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/socketserver/SocketServer.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/socketserver/SocketServer.java)

</details>



This document explains how the BinDiff Java UI initiates and manages binary diffing operations. It covers the interaction between the UI components and the diffing engine, the flow of data through the system, and how results are processed and displayed. For information about the underlying matching algorithms, see [Matching Algorithms](#2.4).

## Overview

The diffing process in BinDiff is the core operation that compares two binary files to identify similarities and differences. The Java UI provides two methods for initiating diffs: single file diffing ("New Diff") and batch diffing ("Directory Diff").

```mermaid
flowchart TD
    subgraph "Diffing Process Overview"
        Start["User initiates diff"] --> Selection["File Selection"]
        Selection --> FilePrep["File Preparation\n(Export or Copy)"]
        FilePrep --> Engine["BinDiff Engine\nExecution"]
        Engine --> Results["Results Processing"]
        Results --> UI["Visualization in UI"]
    end
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/DiffProcess.java:104-160](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/NewDiffImplementation.java:166-248]()

## Single File Diffing Process

The single file diffing process allows users to compare two specific binary files.

```mermaid
sequenceDiagram
    participant User
    participant TabPanel as "WorkspaceTabPanelFunctions"
    participant NewDiff as "NewDiffImplementation"
    participant DiffProcess as "DiffProcess"
    participant Engine as "BinDiff Engine"
    
    User->>TabPanel: Call newDiff()
    TabPanel->>NewDiff: Create implementation
    
    alt IDA database files
        NewDiff->>NewDiff: exportSingleIdb()
    else BinExport files
        NewDiff->>NewDiff: copyBinExport()
    end
    
    NewDiff->>DiffProcess: startDiffProcess()
    DiffProcess->>Engine: Execute with parameters
    Engine-->>DiffProcess: Return exit code
    DiffProcess-->>NewDiff: Return .BinDiff file path
    NewDiff->>TabPanel: Add diff to workspace
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/WorkspaceTabPanelFunctions.java:684-716](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/NewDiffImplementation.java:166-276]()

### Implementation Details

1. **Initiation**
   - The process starts when the user selects "New Diff" in the UI
   - `WorkspaceTabPanelFunctions.newDiff()` creates a dialog for file selection
   - Upon user confirmation, a `NewDiffImplementation` is created and executed

2. **File Preparation**
   - If IDA database files are selected, they're exported to BinExport format:
     ```
     ExportProcess.startExportProcess(idaExe, destinationDirectory, idbFile, targetName);
     ```
   - If BinExport files are already available, they're copied to the destination:
     ```
     ByteStreams.copy(new FileInputStream(binexport), new FileOutputStream(targetBinExport));
     ```

3. **Diff Execution**
   - `DiffProcess.startDiffProcess()` runs the BinDiff engine with appropriate parameters:
     ```
     DiffProcess.startDiffProcess(
         ExternalAppUtils.getBinDiffEngine(),
         primaryBinExportPath,
         secondaryBinExportPath,
         destinationDirectory);
     ```
   - The output file path is generated using `getBinDiffFilename()`

4. **Result Processing**
   - The diff is preloaded using `DiffLoader.preloadDiffMatches()`
   - The diff is added to the workspace with `workspace.addDiff()`

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/NewDiffImplementation.java:104-248](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/DiffProcess.java:93-160]()

## Directory Diffing Process

The directory diffing process allows batch comparison of multiple file pairs from two directories.

```mermaid
flowchart TD
    subgraph "Directory Diffing Process"
        Start["directoryDiff()"] --> Dialog["DirectoryDiffDialog\nSelect directories & files"]
        Dialog --> Implementation["DirectoryDiffImplementation"]
        Implementation --> Loop["For each file pair"]
        
        Loop --> ExportPrimary["Export primary IDB"]
        ExportPrimary --> ExportSecondary["Export secondary IDB"]
        ExportSecondary --> RunDiff["startDiffProcess()"]
        RunDiff --> AddResult["Add diff to results list"]
        AddResult --> CheckMore{"More pairs?"}
        CheckMore -->|"Yes"| Loop
        CheckMore -->|"No"| PreloadDiffs["Preload diffs"]
        PreloadDiffs --> AddToWorkspace["Add diffs to workspace"]
    end
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/WorkspaceTabPanelFunctions.java:531-571](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/DirectoryDiffImplementation.java:106-270]()

### Implementation Details

1. **Initiation**
   - The process begins when `WorkspaceTabPanelFunctions.directoryDiff()` is called
   - A `DirectoryDiffDialog` is shown for directory and file selection
   - A `DirectoryDiffImplementation` is created and executed

2. **Batch Processing**
   - For each selected file pair:
     - Primary and secondary IDB files are exported to BinExport format
     - `DiffProcess.startDiffProcess()` is called
     - The path to the resulting .BinDiff file is stored

3. **Result Collection**
   - After all diffs are complete, each diff is preloaded:
     ```
     DiffMetadata preloadedMatches = DiffLoader.preloadDiffMatches(newMatchesDatabase);
     ```
   - Each diff is added to the workspace:
     ```
     workspace.addDiff(newMatchesDatabase, preloadedMatches, false);
     ```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/DirectoryDiffImplementation.java:106-308](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/dialogs/directorydiff/DirectoryDiffDialog.java:56-99]()

## Core Diffing Engine Execution

The heart of the diffing process is the execution of the BinDiff engine through the `DiffProcess.startDiffProcess()` method.

```mermaid
sequenceDiagram
    participant Caller
    participant DiffProcess
    participant ProcessBuilder
    participant Process
    participant Engine as "BinDiff Engine"
    
    Caller->>DiffProcess: startDiffProcess(differExe, primaryExport, secondaryExport, outputDir)
    DiffProcess->>ProcessBuilder: Create with arguments
    Note over ProcessBuilder: Configure arguments:<br>--nologo<br>--primary<br>--secondary<br>--output_dir<br>--output_format
    ProcessBuilder->>Process: start()
    Process->>Engine: Execute engine
    Engine-->>Process: Complete with exit code
    Process-->>DiffProcess: waitFor() returns exit code
    DiffProcess->>DiffProcess: handleExitCode(exitCode)
    DiffProcess-->>Caller: Return or throw DifferException
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/DiffProcess.java:104-160]()

### Engine Execution Details

1. **Process Setup**
   ```java
   final ProcessBuilder processBuilder =
       new ProcessBuilder(
           differExe.getPath(),
           "--nologo",
           "--primary=" + primaryExportedName,
           "--secondary=" + secondaryExportedName,
           "--output_dir=" + outputDir.getPath(),
           "--output_format=bin");
   ```

2. **Stream Handling**
   - Stream readers are created to avoid deadlocks:
   ```java
   s1 = new ProcessOutputStreamReader("BinDiff - stdout", diffProcess.getInputStream());
   s2 = new ProcessOutputStreamReader("BinDiff - stderr", diffProcess.getErrorStream());
   ```

3. **Execution and Result Handling**
   - The process is started and monitored:
   ```java
   exitCode = diffProcess.waitFor();
   handleExitCode(exitCode);
   ```
   - If the exit code is non-zero, a `DifferException` is thrown

4. **Path Generation**
   - The output .BinDiff path is generated using:
   ```java
   String diffBinaryPath = DiffProcess.getBinDiffFilename(primaryExportedName, secondaryExportedName);
   ```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/DiffProcess.java:104-160](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/DiffProcess.java:33-92]()

## Loading and Visualizing Diff Results

After the diffing process completes, the results must be loaded and visualized.

```mermaid
flowchart TB
    subgraph "Diff Loading Process"
        Start["loadDiff()"] --> Metadata["Load diff metadata"]
        Metadata --> Matches["Load function matches"]
        Matches --> CallGraphs["Load call graphs"]
        CallGraphs --> FunctionMatches["Set function matches"]
        FunctionMatches --> CallMatches["Set call matches"]
        CallMatches --> UI["Update UI"]
    end
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/project/diff/DiffLoader.java:174-215]()

### Loading and Visualization Details

1. **Diff Preloading**
   - Basic metadata is loaded from the .BinDiff file:
   ```java
   DiffMetadata preloadedMatches = DiffLoader.preloadDiffMatches(newMatchesDatabase);
   ```

2. **Diff Loading**
   - When a diff is selected, `DiffLoader.loadDiff()` loads the full content:
     - Function matches are loaded from the database
     - Call graphs are loaded from BinExport files
     - Function and call matches are set

3. **Visualization**
   - Call Graph View: Displays function-level matches through `CallGraphViewLoader`
   - Flow Graph View: Shows basic block and instruction matches via `FlowGraphViewLoader`
   - Views are updated to reflect the match information

4. **User Interaction**
   - Users can navigate matches, explore differences, and perform actions like:
     - Manually adding matches
     - Removing matches
     - Saving changes

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/project/diff/DiffLoader.java:174-599](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/WorkspaceTabPanelFunctions.java:797-846]()

## Key Components and Their Relationships

The following diagram shows the main components involved in the diffing process and their relationships:

```mermaid
classDiagram
    class WorkspaceTabPanelFunctions {
        +newDiff()
        +directoryDiff()
        +openFlowGraphView()
        +openCallGraphView()
    }
    
    class DiffProcess {
        +startDiffProcess()
        +getBinDiffFilename()
        -handleExitCode()
    }
    
    class NewDiffImplementation {
        -createNewDiff()
        -exportSingleIdb()
        -copyBinExport()
    }
    
    class DirectoryDiffImplementation {
        -directoryDiff()
        -runExpensiveCommand()
    }
    
    class DiffLoader {
        +loadDiff()
        +loadDiffMatches()
        +loadRawCallGraphs()
    }
    
    class Workspace {
        +addDiff()
        +getDiffList()
        +saveWorkspace()
    }
    
    class Diff {
        +isLoaded()
        +getDiffName()
        +getMatchesDatabase()
    }
    
    WorkspaceTabPanelFunctions --> NewDiffImplementation: creates
    WorkspaceTabPanelFunctions --> DirectoryDiffImplementation: creates
    NewDiffImplementation --> DiffProcess: uses
    DirectoryDiffImplementation --> DiffProcess: uses
    WorkspaceTabPanelFunctions --> DiffLoader: uses
    DiffLoader --> Diff: loads
    WorkspaceTabPanelFunctions --> Workspace: manages
    Workspace --> Diff: contains
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/WorkspaceTabPanelFunctions.java:90-906](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/project/Workspace.java:33-259]()

## Socket Server Integration

The BinDiff Java UI also supports receiving diffing requests via a socket server, allowing integration with external tools like IDA Pro.

```mermaid
sequenceDiagram
    participant External as "External Tool (e.g. IDA Pro)"
    participant Socket as "SocketServer"
    participant Controller as "WorkspaceTabPanelFunctions"
    participant ViewLoader as "CallGraph/FlowGraphViewLoader"
    
    External->>Socket: Send XML diff request
    Socket->>Socket: Parse request XML
    
    alt Flow Graph Request
        Socket->>Controller: openFunctionDiffView()
    else Call Graph Request
        Socket->>Controller: openCallGraphDiffView()
    end
    
    Controller->>ViewLoader: Create and load view
    ViewLoader-->>Controller: Return loaded view
    Controller-->>Socket: View displayed
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/socketserver/SocketServer.java:43-146](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/BinDiff.java:287-303]()

## Summary

The diffing process in BinDiff's Java UI coordinates several components:

1. **User Interface**: Provides dialogs for file selection and diff initiation
2. **Implementation Classes**: Handle the details of file preparation and diff execution
3. **Diffing Engine**: Performs the actual binary comparison
4. **Loading System**: Processes the diff results into model objects
5. **Visualization Components**: Present the results to the user

This process enables users to efficiently compare binaries, identify similarities and differences, and analyze changes between versions of software.

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/DiffProcess.java:15-161](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/NewDiffImplementation.java:47-277](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/projecttabpanel/implementations/DirectoryDiffImplementation.java:46-308]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [config.cc](config.cc)
- [config.h](config.h)
- [database_writer.cc](database_writer.cc)
- [differ.cc](differ.cc)
- [differ.h](differ.h)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [ida/main_plugin.cc](ida/main_plugin.cc)
- [ida/results.cc](ida/results.cc)
- [ida/results.h](ida/results.h)
- [ida/visual_diff.cc](ida/visual_diff.cc)
- [ida/visual_diff.h](ida/visual_diff.h)
- [main_portable.cc](main_portable.cc)

</details>



This page documents the command-line interface (CLI) of BinDiff, which allows users to perform binary diffing operations without a graphical user interface. The CLI is useful for batch operations, automation, and integration with other tools. For information about the graphical user interface, see [Java UI](#3.2).

## Overview

BinDiff's command-line interface provides capabilities for:
- Comparing two binary files
- Batch diffing multiple files
- Exporting IDA Pro databases to BinExport format
- Managing diffing results
- Launching the BinDiff GUI with specific parameters

The CLI is implemented in the `bindiff` executable (or `bindiff.exe` on Windows).

Sources: [main_portable.cc:15-16](), [main_portable.cc:506-515]()

## Command-Line Options

BinDiff offers the following command-line options:

| Option | Description |
|--------|-------------|
| `--logo` | Display version/copyright information (default: true) |
| `--ui` | Launch the BinDiff UI |
| `--primary=<file>` | Primary input file or path in batch mode |
| `--secondary=<file>` | Secondary input file (optional) |
| `--output_dir=<path>` | Output path, defaults to current directory |
| `--output_format=<formats>` | Comma-separated list of output formats: log, bin[ary], or none |
| `--md_index` | Dump MD indices (will not diff anything) |
| `--export` | Batch export .idb files from input directory to BinExport format |
| `--ls` | List hash/filenames for all .BinExport files in input directory |
| `--config=<file>` | Specify config file name |
| `--print_config` | Print parsed configuration to stdout and exit |

Sources: [main_portable.cc:72-89]()

## Usage Patterns

The CLI supports four main usage patterns:

```
bindiff [OPTION] DIRECTORY
bindiff [OPTION] PRIMARY SECONDARY
bindiff [OPTION] --primary=PRIMARY [--secondary=SECONDARY]
bindiff --ui [UIOPTION...]
```

- The first form diffs all files in a directory against each other. If the directory contains IDA Pro databases, these will be exported first.
- The second and third forms diff two previously exported binaries.
- The fourth form launches the BinDiff UI.

Sources: [main_portable.cc:508-518]()

## Command-Line Interface Architecture

The diagram below illustrates the high-level architecture of the command-line interface:

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        BinDiffMain["BinDiffMain (main_portable.cc)"]
        ParseArgs["Parse Arguments (absl::ParseCommandLine)"]
        ProcessFlags["Process Flags"]
    end

    subgraph "Operations"
        DiffBinaries["Diff Two Binaries"]
        BatchDiff["Batch Diff (BatchDiff)"]
        ExportIDBs["Export IDB Files (IdbExporter)"]
        ListFiles["List Files (ListFiles)"]
        DumpIndices["Dump MD Indices (BatchDumpMdIndices)"]
        LaunchUI["Launch UI (StartUiWithOptions)"]
    end

    subgraph "Core Components"
        DifferEngine["Differ Engine (Diff)"]
        Reader["Binary Reader (Read)"]
        Writer["Results Writer (ChainWriter)"]
    end

    subgraph "Output"
        BinaryFormat["Binary Format (.BinDiff)"]
        LogFormat["Log Format (.results)"]
    end

    BinDiffMain --> ParseArgs
    ParseArgs --> ProcessFlags
    
    ProcessFlags -->|--primary & --secondary| DiffBinaries
    ProcessFlags -->|directory path| BatchDiff
    ProcessFlags -->|--export| ExportIDBs
    ProcessFlags -->|--ls| ListFiles
    ProcessFlags -->|--md_index| DumpIndices
    ProcessFlags -->|--ui| LaunchUI
    
    DiffBinaries --> Reader
    DiffBinaries --> DifferEngine
    DiffBinaries --> Writer
    
    BatchDiff --> ExportIDBs
    BatchDiff --> DifferEngine
    BatchDiff --> Writer
    
    Writer -->|--output_format=bin| BinaryFormat
    Writer -->|--output_format=log| LogFormat
```

Sources: [main_portable.cc:506-526](), [main_portable.cc:346-429](), [main_portable.cc:186-319]()

## Input Processing Workflow

The following diagram shows how BinDiff processes input files:

```mermaid
flowchart LR
    subgraph "Input Sources"
        IDBFiles["IDA Pro Databases (.idb/.i64)"]
        BinExportFiles["BinExport Files (.BinExport)"]
    end

    subgraph "Processing"
        ReadBinary["Read Binary (Read)"]
        CreateCallGraph["Create Call Graph (CallGraph)"]
        CreateFlowGraphs["Create Flow Graphs (FlowGraphs)"]
        PerformDiff["Perform Diff (Diff)"]
        CalculateMetrics["Calculate Metrics"]
    end

    subgraph "Output"
        WriteResults["Write Results (DatabaseWriter/ResultsLogWriter)"]
        DisplaySummary["Display Summary"]
    end

    IDBFiles -->|Export| BinExportFiles
    BinExportFiles --> ReadBinary
    ReadBinary --> CreateCallGraph
    ReadBinary --> CreateFlowGraphs
    CreateCallGraph --> PerformDiff
    CreateFlowGraphs --> PerformDiff
    PerformDiff --> CalculateMetrics
    CalculateMetrics --> WriteResults
    CalculateMetrics --> DisplaySummary
```

Sources: [main_portable.cc:186-319](), [differ.cc:121-183]()

## Batch Mode Operation

BinDiff can process multiple files in batch mode. The batch operation flow is shown below:

```mermaid
flowchart TD
    subgraph "Batch Input"
        InputDir["Input Directory"]
        CollectFiles["Collect Files (GetDirectoryEntries)"]
        FilterFiles["Filter BinExport Files"]
    end

    subgraph "Processing"
        CreatePairs["Create File Pairs"]
        ThreadPool["Thread Pool (DifferThread)"]
        DifferWorker["Differ Worker (DifferThread::operator())"]
    end

    subgraph "Per-Pair Processing"
        ReadFiles["Read Files (Read)"]
        CreateContexts["Create Matching Context"]
        RunDiff["Run Diff Algorithm (Diff)"]
        WriteOutput["Write Output Files"]
    end

    InputDir --> CollectFiles
    CollectFiles --> FilterFiles
    FilterFiles --> CreatePairs
    CreatePairs --> ThreadPool
    ThreadPool --> DifferWorker
    
    DifferWorker --> ReadFiles
    ReadFiles --> CreateContexts
    CreateContexts --> RunDiff
    RunDiff --> WriteOutput
```

Sources: [main_portable.cc:346-429](), [main_portable.cc:169-319]()

## Output Formats

BinDiff supports two main output formats:

1. **Binary Format (.BinDiff)**: A SQLite database containing all matching information, suitable for loading into the BinDiff GUI or IDA Pro plugin.

2. **Log Format (.results)**: A text-based format showing detailed results of the diffing operation, suitable for processing with text-based tools.

The output format is controlled using the `--output_format` flag:

```
--output_format=bin         # Output only binary format
--output_format=log         # Output only log format
--output_format=bin,log     # Output both formats
--output_format=none        # Don't write any output files
```

Sources: [main_portable.cc:78-81](), [main_portable.cc:267-302](), [main_portable.cc:731-750]()

## Configuration

BinDiff's command-line interface uses a configuration system that allows customizing various aspects of its operation. The configuration is stored in JSON format.

You can specify a custom configuration file using the `--config` flag:

```
bindiff --config=my_config.json --primary=binary1.BinExport --secondary=binary2.BinExport
```

To see the current configuration, use the `--print_config` flag:

```
bindiff --print_config
```

The configuration system searches for configuration files in these locations (in order):
1. Common application data directory
2. User application data directory
3. Custom location specified with `--config`

Sources: [config.cc:85-112](), [main_portable.cc:545-562]()

## Example Commands

Here are some common example commands:

### Diffing Two Binaries

```
bindiff --primary=binary1.BinExport --secondary=binary2.BinExport --output_dir=/path/to/output
```

### Batch Diffing All Files in a Directory

```
bindiff /path/to/binaries --output_dir=/path/to/output
```

### Exporting IDA Pro Databases to BinExport Format

```
bindiff --export /path/to/idbs --output_dir=/path/to/output
```

### Listing All BinExport Files in a Directory

```
bindiff --ls /path/to/binexports
```

### Launching the BinDiff UI

```
bindiff --ui
```

Sources: [main_portable.cc:508-518](), [main_portable.cc:574-766]()

## Integration with Other Components

The command-line interface integrates with other components of the BinDiff system as shown in the diagram below:

```mermaid
classDiagram
    class BinDiffMain {
        +main_portable.cc
        +Process arguments
        +Dispatch operations
    }

    class DifferThread {
        +operator()
        +ScopedCleanup
    }

    class Differ {
        +Diff()
        +Read()
        +GetSimilarityScore()
        +GetConfidence()
    }

    class CallGraph {
        +Read()
        +GetVertex()
        +GetMdIndex()
    }

    class FlowGraph {
        +Read()
        +GetEntryPointAddress()
        +GetAddress()
    }

    class MatchingContext {
        +primary_call_graph_
        +secondary_call_graph_
        +fixed_points_
    }

    class DatabaseWriter {
        +Write()
        +Options
    }

    class ResultsLogWriter {
        +Write()
    }

    class ChainWriter {
        +Add()
        +Write()
    }

    BinDiffMain --> DifferThread : creates
    DifferThread --> Differ : uses
    Differ --> CallGraph : uses
    Differ --> FlowGraph : uses
    Differ --> MatchingContext : uses
    DifferThread --> ChainWriter : uses
    ChainWriter --> DatabaseWriter : contains
    ChainWriter --> ResultsLogWriter : contains
```

Sources: [main_portable.cc:169-319](), [differ.cc:218-290](), [main_portable.cc:730-757]()

## Performance Considerations

The command-line interface includes several features to optimize performance:

1. **Multithreading**: When doing batch diffing, BinDiff creates a thread pool to process multiple file pairs in parallel. The number of threads is configurable through the configuration file.

2. **Caching**: The instruction cache is maintained between comparisons when one file remains the same to avoid redundant parsing.

3. **Incremental Processing**: The tool can process files incrementally, which is useful for batch operations.

Sources: [main_portable.cc:416-425](), [main_portable.cc:225-242]()

## Error Handling

The command-line interface handles errors in several ways:

1. **Return Codes**: Returns non-zero exit codes when errors occur
2. **Error Messages**: Displays detailed error messages to stderr
3. **Signal Handling**: Handles interruption signals (Ctrl+C) gracefully to allow clean shutdown

The tool also implements a signal handler for SIGINT (Ctrl+C) that allows the user to:
- Shutdown gracefully after current operations finish (first press)
- Force termination (third press)

Sources: [main_portable.cc:470-486](), [main_portable.cc:201-210]()

## Limitations

The command-line interface has some limitations to be aware of:

1. It cannot perform interactive operations that require user input during the diffing process.
2. It does not support all the features available in the GUI, such as visual side-by-side comparison.
3. File name length constraints may apply in some operations (see the `GetTruncatedFilename` function).

Sources: [main_portable.cc:123-167]()

## Summary

The BinDiff command-line interface provides a powerful way to perform binary diffing operations from the command line. It supports all the core functionality of BinDiff, including:

- Comparing individual binaries
- Batch processing multiple files
- Exporting IDA Pro databases
- Generating different output formats

This makes it ideal for integration into automated workflows, batch processing, and scripting scenarios.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindiff.json](bindiff.json)
- [bindiff_config.proto](bindiff_config.proto)
- [config.cc](config.cc)
- [config.h](config.h)
- [ida/visual_diff.h](ida/visual_diff.h)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/ExportProcess.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/ExportProcess.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/utils/ExternalAppUtils.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/utils/ExternalAppUtils.java)
- [java/ui/src/main/proto/bindiff_config.proto](java/ui/src/main/proto/bindiff_config.proto)
- [java/zylib/src/main/java/com/google/security/zynamics/zylib/system/IdaHelpers.java](java/zylib/src/main/java/com/google/security/zynamics/zylib/system/IdaHelpers.java)
- [tools/config_setup.cc](tools/config_setup.cc)

</details>



The BinDiff Configuration System manages all user preferences, application settings, matching algorithm parameters, and integration options across BinDiff components. This document describes how configuration works in BinDiff, including its format, loading process, key settings, and the configuration utility.

For details on building BinDiff, see [Build System](#5).

## Configuration Format and Architecture

BinDiff uses a protocol buffer schema for configuration, with files stored in human-readable JSON format. The configuration definition is in `bindiff_config.proto` and includes settings for UI behavior, IDA Pro integration, matching algorithms, logging, and visual themes.

```mermaid
graph TD
    subgraph "Configuration Files"
        DefaultConfig["Default Configuration<br>(Embedded in binary)"]
        CommonConfig["System-wide Configuration<br>(Common AppData)"]
        UserConfig["User Configuration<br>(User AppData)"]
    end
    
    subgraph "Configuration Access"
        ConfigProto["Config::Proto()<br>(config.cc)"]
        ConfigDefaults["Config::Defaults()<br>(config.cc)"]
        LoadFromFile["LoadFromFile()<br>(config.cc)"]
        SaveUserConfig["SaveUserConfig()<br>(config.cc)"]
    end
    
    subgraph "Consumers"
        BinDiffCLI["Command Line Interface<br>(main_portable.cc)"]
        IDAPlugin["IDA Plugin<br>(ida/main_plugin.cc)"]
        JavaUI["Java UI<br>(ui/src/main/java)"]
    end

    DefaultConfig --> ConfigDefaults
    CommonConfig --> ConfigProto
    UserConfig --> ConfigProto
    
    ConfigDefaults --> ConfigProto
    ConfigProto --> BinDiffCLI
    ConfigProto --> IDAPlugin
    ConfigProto --> JavaUI
    
    LoadFromFile --> ConfigProto
    ConfigProto --> SaveUserConfig
```

Sources: [config.h:29-58](), [config.cc:56-87](), [bindiff_config.proto:17-306]()

### Configuration Definition

The configuration schema is defined using Protocol Buffers in `bindiff_config.proto`. The main message is `Config` which contains nested messages for different configuration sections:

```mermaid
classDiagram
    class Config {
        +int32 version
        +string directory
        +UiLaunchOptions ui
        +IdaProOptions ida
        +int32 num_threads
        +LogOptions log
        +BinaryFormatOptions binary_format
        +repeated MatchingStep function_matching
        +repeated MatchingStep basic_block_matching
        +map~string, UiTheme~ themes
        +UiPreferences preferences
    }
    
    class UiLaunchOptions {
        +string java_binary
        +repeated string java_vm_option
        +int32 max_heap_size_mb
        +string server
        +int32 port
        +int32 retries
    }
    
    class IdaProOptions {
        +string directory
        +bool binexport_x86_noreturn_heuristic
    }
    
    class LogOptions {
        +LogLevel level
        +bool to_file
        +string directory
        +bool to_stderr
    }
    
    class MatchingStep {
        +string name
        +double confidence
    }
    
    Config *-- UiLaunchOptions
    Config *-- IdaProOptions
    Config *-- LogOptions
    Config *-- "many" MatchingStep
```

Sources: [bindiff_config.proto:22-306]()

## Configuration Loading Process

BinDiff implements a layered configuration approach, where settings are loaded from multiple sources and merged according to priority. The `Proto()` function in `config.cc` manages this process:

1. Load default configuration embedded in the binary
2. Load system-wide configuration from common app data directory (if exists)
3. Load user-specific configuration from user's app data directory (if exists)
4. Merge all configurations with user settings taking highest priority

```mermaid
flowchart TD
    Start["Start Configuration Loading"]
    LoadDefaults["Load Default Settings<br>from embedded defaults"]
    CheckCommon["Check for Common<br>AppData Configuration"]
    LoadCommon["Load & Merge<br>Common Configuration"]
    CheckUser["Check for User<br>Configuration"]
    LoadUser["Load & Merge<br>User Configuration"]
    Return["Return Final<br>Configuration"]
    
    Start --> LoadDefaults
    LoadDefaults --> CheckCommon
    CheckCommon -->|Found| LoadCommon
    CheckCommon -->|Not Found| CheckUser
    LoadCommon --> CheckUser
    CheckUser -->|Found| LoadUser
    CheckUser -->|Not Found| Return
    LoadUser --> Return
```

Sources: [config.cc:85-112](), [config.cc:162-187]()

### File Locations

Configuration files are stored in platform-specific locations:

| Platform | System-wide Configuration | User Configuration |
|----------|---------------------------|-------------------|
| Windows  | `%ProgramData%\BinDiff\bindiff.json` | `%APPDATA%\BinDiff\bindiff.json` |
| macOS    | `/Library/Application Support/BinDiff/bindiff.json` | `~/Library/Application Support/BinDiff/bindiff.json` |
| Linux    | `/usr/share/bindiff/bindiff.json` | `~/.bindiff/bindiff.json` |

Sources: [config.cc:85-112]()

## Configuration Utility

BinDiff includes a configuration setup utility (`bindiff_config_setup`) that allows viewing and modifying configuration settings. This utility is used both for manual configuration and during installation.

### Command-line Options

```
Usage: bindiff_config_setup --config=FILE [KEY=VALUE]...
  or:  bindiff_config_setup --per_user
```

Key options:
- `--config=FILE`: Specify configuration file to edit
- `--per_user`: Set up user-specific links to disassembler plugins
- `--print_only`: Display current configuration without modifying it
- `--help_settings`: Show available configuration settings

Sources: [tools/config_setup.cc:210-281]()

### Configuration Settings

The configuration utility lets you modify these key settings:

| Setting | Description |
|---------|-------------|
| `directory` | BinDiff installation directory |
| `ida.directory` | IDA Pro installation directory |
| `log.directory` | Directory for log files |
| `preferences.default_workspace` | Default workspace file |
| `ui.java_binary` | Path to Java executable |
| `ui.server` | IP address for UI server |

Sources: [tools/config_setup.cc:232-240]()

## Key Configuration Sections

### Matching Algorithms Configuration

BinDiff's core functionality relies on function and basic block matching algorithms. The configuration defines the sequence and confidence values for each algorithm.

```
function_matching: [
  {
    name: "function: name hash matching",
    confidence: 1
  },
  {
    name: "function: hash matching",
    confidence: 1
  },
  // Additional algorithms...
]

basic_block_matching: [
  {
    name: "basicBlock: edges prime product",
    confidence: 1
  },
  // Additional algorithms...
]
```

The order of algorithms in these lists is significant, as they are applied sequentially, and later algorithms build on matches established by earlier ones.

Sources: [bindiff.json:25-168]()

### UI Themes and Preferences

The configuration includes comprehensive UI themes and preferences, defining colors, fonts, and layout settings for the BinDiff UI.

```
themes: {
  "Google Material": {
    similarity_ramp: [ /* Colors for similarity visualization */ ],
    text: "#000000",
    background: [ "#ffffff" ],
    // Additional theme settings...
  }
}

preferences: {
  use_theme: "Google Material",
  call_graph_options: {
    layout: "HIERARCHICAL",
    auto_layout: true,
    // Additional layout options...
  },
  flow_graph_options: {
    // Flow graph layout options...
  }
}
```

Sources: [bindiff_config.proto:131-304](), [bindiff.json:169-542]()

## Programmatic Configuration Access

### Accessing Configuration

BinDiff components access configuration through the `config::Proto()` function, which returns a reference to the current configuration:

```cpp
// Get current configuration
Config& config = config::Proto();

// Access a specific setting
const std::string& bindiff_dir = config.directory();
```

Sources: [config.h:35](), [config.cc:85-112]()

### Saving Configuration

Modified configuration can be saved to the user's configuration file:

```cpp
// Modify configuration
Config& config = config::Proto();
config.mutable_ui()->set_server("127.0.0.1");
config.mutable_ui()->set_port(2000);

// Save configuration
absl::Status status = config::SaveUserConfig(config);
```

Sources: [config.cc:141-160](), [config.h:49]()

### Java Configuration Access

In the Java UI, configuration is accessed through the `Config` class:

```java
// Get configuration instance
BinDiffProtos.Config.Builder config = Config.getInstance();

// Access settings
IdaProOptions ida = config.getIda();
String idaDirectory = ida.getDirectory();
```

Sources: [java/ui/src/main/java/com/google/security/zynamics/bindiff/utils/ExternalAppUtils.java:33-35](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/ExportProcess.java:42-54]()

## Integration with Disassemblers

The configuration system also manages integration with disassemblers, particularly IDA Pro:

```mermaid
graph TD
    subgraph "Configuration"
        IdaConfig["IDA Pro Configuration<br>(BinDiffProtos.Config.IdaProOptions)"]
    end
    
    subgraph "IDA Pro Integration"
        PluginSetup["Per-User Plugin Setup<br>(PerUserSetup)"]
        IdaProcess["IDA Process Creation<br>(IdaHelpers.createIdaProcess)"]
        ExportProcess["Binary Export Process<br>(ExportProcess)"]
    end
    
    subgraph "BinDiff Components"
        VisualDiff["Visual Diff<br>(SendGuiMessage)"]
        ConfigSetup["Configuration Setup Utility<br>(ConfigSetupMain)"]
    end
    
    IdaConfig --> PluginSetup
    IdaConfig --> IdaProcess
    IdaConfig --> ExportProcess
    
    PluginSetup --> ConfigSetup
    IdaProcess --> ExportProcess
    ExportProcess --> VisualDiff
```

Sources: [tools/config_setup.cc:74-160](), [java/zylib/src/main/java/com/google/security/zynamics/zylib/system/IdaHelpers.java:53-95](), [ida/visual_diff.h:16-36]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindiff.json](bindiff.json)
- [bindiff_config.proto](bindiff_config.proto)
- [config.cc](config.cc)
- [config.h](config.h)
- [ida/visual_diff.h](ida/visual_diff.h)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/ExportProcess.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/ExportProcess.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/utils/ExternalAppUtils.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/utils/ExternalAppUtils.java)
- [java/ui/src/main/proto/bindiff_config.proto](java/ui/src/main/proto/bindiff_config.proto)
- [java/ui/src/main/resources/com/google/security/zynamics/bindiff/config/bindiff.json](java/ui/src/main/resources/com/google/security/zynamics/bindiff/config/bindiff.json)
- [java/zylib/src/main/java/com/google/security/zynamics/zylib/system/IdaHelpers.java](java/zylib/src/main/java/com/google/security/zynamics/zylib/system/IdaHelpers.java)
- [tools/config_setup.cc](tools/config_setup.cc)
- [version.cc.in](version.cc.in)
- [version.h](version.h)

</details>



This page documents BinDiff's configuration system and describes the available configuration options. The configuration determines how BinDiff operates, from UI appearance to core diffing algorithms. For information about the utility for setting up and managing configuration, see [Configuration Setup Utility](#4.2).

## Configuration Overview

BinDiff uses a hierarchical configuration system based on Protocol Buffers with JSON serialization. Configurations are stored in JSON files named `bindiff.json` and can exist at both system-wide and per-user levels. When BinDiff starts, it loads and merges multiple configuration layers, with user settings taking precedence over system defaults.

### Configuration File Locations

BinDiff loads configuration from the following locations, in order of increasing precedence:

1. Built-in defaults (embedded in the application)
2. System-wide configuration (common app data directory)
3. User-specific configuration (user app data directory)

```mermaid
flowchart TD
    A["Default Configuration<br>(Built-in)"] --> D[("Config::Proto()")]
    B["System-wide Configuration<br>(Common App Data)"] --> D
    C["User Configuration<br>(User App Data)"] --> D
    D --> E["Active Configuration"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [config.cc:79-112](), [config.h:30-40]()

### Configuration Structure

The configuration is organized into logical sections that control different aspects of BinDiff's functionality:

```mermaid
classDiagram
    class Config {
        +int32 version
        +string directory
        +UiLaunchOptions ui
        +IdaProOptions ida
        +int32 num_threads
        +LogOptions log
        +BinaryFormatOptions binary_format
        +MatchingStep[] function_matching
        +MatchingStep[] basic_block_matching
        +Map~string,UiTheme~ themes
        +UiPreferences preferences
    }
    
    class UiLaunchOptions {
        +string java_binary
        +string[] java_vm_option
        +int32 max_heap_size_mb
        +string server
        +int32 port
        +int32 retries
    }
    
    class IdaProOptions {
        +string directory
        +bool binexport_x86_noreturn_heuristic
    }
    
    class LogOptions {
        +LogLevel level
        +bool to_file
        +string directory
        +bool to_stderr
    }
    
    class MatchingStep {
        +string name
        +double confidence
    }
    
    class UiTheme {
        +string[] similarity_ramp
        +string manual_match
        +string text
        +string address
        +string mnemonic
        +ThemeFont ui
        +ThemeFont code
    }
    
    class UiPreferences {
        +string default_workspace
        +HistoryOptions history
        +LayoutOptions layout
        +string use_theme
        +GraphLayoutOptions call_graph_options
        +GraphLayoutOptions flow_graph_options
    }
    
    Config *-- UiLaunchOptions
    Config *-- IdaProOptions
    Config *-- LogOptions
    Config *-- MatchingStep
    Config *-- UiTheme
    Config *-- UiPreferences
```

Sources: [bindiff_config.proto:22-306](), [java/ui/src/main/proto/bindiff_config.proto:22-306]()

## Core Configuration Options

### General Options

These options control the basic behavior of BinDiff.

| Option | Description | Default |
|--------|-------------|---------|
| `version` | Configuration file version | 7 |
| `directory` | BinDiff installation directory | *Platform-specific* |
| `num_threads` | Number of threads for batch diffing (0 = auto-detect) | 0 |

Sources: [bindiff_config.proto:27-42](), [bindiff_config.proto:82-84](), [config.cc:189-202]()

### UI Launch Options

These options control how the Java-based UI is launched.

| Option | Description | Default |
|--------|-------------|---------|
| `ui.java_binary` | Path to Java executable | Auto-detected |
| `ui.java_vm_option` | Additional JVM arguments | [] |
| `ui.max_heap_size_mb` | Maximum heap size (0 = 75% of RAM) | 0 |
| `ui.server` | IP address for UI to listen on | "127.0.0.1" |
| `ui.port` | Port for UI to listen on | 2000 |
| `ui.retries` | Number of UI launch attempts | 20 |

Sources: [bindiff_config.proto:44-65](), [bindiff.json:4-11]()

### IDA Pro Options

These options control integration with IDA Pro.

| Option | Description | Default |
|--------|-------------|---------|
| `ida.directory` | IDA Pro installation directory | Auto-detected |
| `ida.binexport_x86_noreturn_heuristic` | Use x86-specific function return heuristic | false |

Sources: [bindiff_config.proto:67-78](), [bindiff.json:12-15](), [java/zylib/src/main/java/com/google/security/zynamics/zylib/system/IdaHelpers.java:53-70]()

### Logging Options

These options control BinDiff's logging behavior.

| Option | Description | Default |
|--------|-------------|---------|
| `log.level` | Minimum log level (DEBUG, INFO, WARNING, ERROR, OFF) | INFO |
| `log.to_file` | Whether to write logs to a file | false |
| `log.directory` | Directory for log files | User BinDiff directory |
| `log.to_stderr` | Whether to log to standard error | false |

Sources: [bindiff_config.proto:86-108](), [bindiff.json:17-21]()

### Binary Format Options

These options control how binary data is processed.

| Option | Description | Default |
|--------|-------------|---------|
| `binary_format.exclude_function_names` | Whether to exclude demangled function names | false |

Sources: [bindiff_config.proto:111-115](), [bindiff.json:22-24]()

## Matching Algorithms Configuration

BinDiff's core functionality relies on various algorithms for matching functions and basic blocks between binaries. These algorithms are configured through the `function_matching` and `basic_block_matching` arrays, where each entry specifies an algorithm name and a confidence threshold.

### Function Matching Algorithms

The table below lists the function matching algorithms in their default order with confidence values:

| Algorithm | Default Confidence |
|-----------|-------------------|
| "function: name hash matching" | 1.0 |
| "function: hash matching" | 1.0 |
| "function: edges flowgraph MD index" | 1.0 |
| "function: edges callgraph MD index" | 0.9 |
| "function: MD index matching (flowgraph MD index, top down)" | 0.9 |
| "function: MD index matching (flowgraph MD index, bottom up)" | 0.9 |
| "function: prime signature matching" | 0.9 |
| "function: MD index matching (callGraph MD index, top down)" | 0.8 |
| "function: MD index matching (callGraph MD index, bottom up)" | 0.8 |
| "function: relaxed MD index matching" | 0.7 |
| "function: instruction count" | 0.4 |
| "function: address sequence" | 0.4 |
| "function: string references" | 0.7 |
| "function: loop count matching" | 0.6 |
| "function: call sequence matching(exact)" | 0.1 |
| "function: call sequence matching(topology)" | 0.0 |
| "function: call sequence matching(sequence)" | 0.0 |

Sources: [bindiff.json:25-94](), [bindiff_config.proto:118-126]()

### Basic Block Matching Algorithms

The table below lists the basic block matching algorithms in their default order with confidence values:

| Algorithm | Default Confidence |
|-----------|-------------------|
| "basicBlock: edges prime product" | 1.0 |
| "basicBlock: hash matching (4 instructions minimum)" | 1.0 |
| "basicBlock: prime matching (4 instructions minimum)" | 0.9 |
| "basicBlock: call reference matching" | 0.8 |
| "basicBlock: string references matching" | 0.8 |
| "basicBlock: edges MD index (top down)" | 0.7 |
| "basicBlock: MD index matching (top down)" | 0.7 |
| "basicBlock: edges MD index (bottom up)" | 0.7 |
| "basicBlock: MD index matching (bottom up)" | 0.7 |
| "basicBlock: relaxed MD index matching" | 0.6 |
| "basicBlock: prime matching (0 instructions minimum)" | 0.5 |
| "basicBlock: edges Lengauer Tarjan dominated" | 0.4 |
| "basicBlock: loop entry matching" | 0.4 |
| "basicBlock: self loop matching" | 0.3 |
| "basicBlock: entry point matching" | 0.2 |
| "basicBlock: exit point matching" | 0.1 |
| "basicBlock: instruction count matching" | 0.0 |
| "basicBlock: jump sequence matching" | 0.0 |

Sources: [bindiff.json:95-168](), [bindiff_config.proto:127-129]()

### Matching Algorithm Order and Precedence

The order of matching algorithms is significant. Each algorithm is applied in sequence, with earlier matches establishing "fixed points" that later algorithms build upon. Algorithms with a confidence value of 0.0 are still active but have the lowest priority.

```mermaid
flowchart TD
    A["Input Binaries"] --> B["Initial Matching Context"]
    B --> C["Apply Matching Algorithms in Order"]
    
    subgraph "Function Matching"
        C --> D["High Confidence Matchers<br>(1.0-0.9)"]
        D --> E["Medium Confidence Matchers<br>(0.8-0.6)"]
        E --> F["Low Confidence Matchers<br>(0.5-0.0)"]
    end
    
    F --> G["Function Match Results"]
    
    G --> H["Basic Block Matching Context"]
    
    subgraph "Basic Block Matching"
        H --> I["High Confidence Matchers<br>(1.0-0.9)"]
        I --> J["Medium Confidence Matchers<br>(0.8-0.6)"]
        J --> K["Low Confidence Matchers<br>(0.5-0.0)"]
    end
    
    K --> L["Final Match Results"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
    style K fill:white,stroke:black
    style L fill:white,stroke:black
```

Sources: [bindiff_config.proto:122-129](), [config.cc:162-187]()

## UI and Theme Configuration

BinDiff includes theme configuration for the Java UI, controlling colors, fonts, and layout preferences.

### Theme Options

Each theme defined in the configuration includes:

| Option Category | Description |
|-----------------|-------------|
| `similarity_ramp` | 256-color gradient for visualizing similarity |
| Text colors | Colors for various syntax elements (text, address, mnemonic, etc.) |
| Background colors | Background colors for the UI and graphs |
| Fonts | Font families and sizes for UI and code |

Sources: [bindiff_config.proto:131-175](), [bindiff.json:169-462]()

### UI Preferences

The UI preferences section controls various aspects of the user interface:

| Option Category | Description |
|-----------------|-------------|
| `default_workspace` | Default workspace file to load |
| `history` | Recently used files and folders |
| `layout` | Window position, size, and division |
| `use_theme` | Active theme name |
| `call_graph_options` | Call graph visualization settings |
| `flow_graph_options` | Flow graph visualization settings |

These settings control layout styles (hierarchical, orthogonal, circular), animation speeds, scrolling behavior, and many other visualization parameters.

Sources: [bindiff_config.proto:177-304](), [bindiff.json:464-542]()

## Configuration Management Process

BinDiff provides programmatic APIs and a command-line utility for managing configuration.

```mermaid
flowchart LR
    A["Default Config<br>(Defaults())"] --> B{"Load System Config<br>(if exists)"}
    B -->|"Merge"| C{"Load User Config<br>(if exists)"}
    C -->|"Merge"| D["Final Config<br>(Proto())"]
    
    E["SaveUserConfig()"] --> F["User Config File"]
    F --> C
    
    G["LoadFromFile()"] --> H["Custom Config"]
    H --> I["MergeInto()"]
    I --> J["Modified Config"]
    
    K["config_setup<br>utility"] --> L["Config File Operations"]
    L --> M["Load/Save"]
    L --> N["Modify Settings"]
    L --> O["Setup Plugins"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
    style K fill:white,stroke:black
    style L fill:white,stroke:black
    style M fill:white,stroke:black
    style N fill:white,stroke:black
    style O fill:white,stroke:black
```

Sources: [config.cc:85-112](), [config.cc:141-160](), [config.cc:162-187](), [tools/config_setup.cc:210-281]()

### Configuration Loading and Merging

BinDiff loads configuration in layers using the following process:

1. Start with built-in defaults via `Defaults()` function
2. Load system-wide configuration from common app data directory (if exists)
3. Load user-specific configuration from user app data directory (if exists)
4. Merge configurations, with later sources taking precedence for most settings

When merging configurations, special care is taken with the matching algorithm lists to preserve their order and prevent duplicates.

Sources: [config.cc:79-112](), [config.cc:162-187]()

### Configuration API

The main configuration API functions are:

| Function | Description |
|----------|-------------|
| `Proto()` | Returns the current global configuration |
| `Defaults()` | Returns the default configuration |
| `LoadFromJson()` | Loads configuration from a JSON string |
| `LoadFromFile()` | Loads configuration from a file |
| `AsJsonString()` | Serializes configuration to JSON |
| `SaveUserConfig()` | Saves configuration to the user config file |
| `MergeInto()` | Merges one configuration into another |

Sources: [config.h:35-57](), [config.cc:79-187]()

## Configuration Utility

BinDiff includes a command-line utility for managing configuration (`bindiff_config_setup`), which can:

1. Display and modify configuration settings
2. Perform per-user setup of plugin links for disassemblers
3. Load, modify, and save configuration files

Example usage:
```
bindiff_config_setup --config=my_bindiff.json directory=/path/to/bindiff
bindiff_config_setup --per_user
bindiff_config_setup --print_only
bindiff_config_setup --help_settings
```

Sources: [tools/config_setup.cc:210-281]()

---

# Page: Configuration Setup Utility

# Configuration Setup Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindiff.json](bindiff.json)
- [bindiff_config.proto](bindiff_config.proto)
- [config.cc](config.cc)
- [config.h](config.h)
- [ida/visual_diff.h](ida/visual_diff.h)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/ExportProcess.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/processes/ExportProcess.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/utils/ExternalAppUtils.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/utils/ExternalAppUtils.java)
- [java/ui/src/main/proto/bindiff_config.proto](java/ui/src/main/proto/bindiff_config.proto)
- [java/zylib/src/main/java/com/google/security/zynamics/zylib/system/IdaHelpers.java](java/zylib/src/main/java/com/google/security/zynamics/zylib/system/IdaHelpers.java)
- [tools/config_setup.cc](tools/config_setup.cc)

</details>



The Configuration Setup Utility is a command-line tool that manages BinDiff configuration settings and helps set up plugin integration with disassemblers like IDA Pro and Binary Ninja. It allows viewing and modifying configuration values and performs per-user configuration tasks.

For information about available configuration options and their meanings, see [Configuration Options](#4.1).

## Overview

The Configuration Setup Utility serves two primary purposes:

1. **Configuration Management**: View, modify, and save BinDiff configuration settings
2. **Plugin Integration**: Set up per-user links to disassembler plugins

The utility interacts with BinDiff's configuration system, which uses a hierarchical structure where settings can be defined at multiple levels (default, system-wide, and user-specific).

```mermaid
flowchart TD
    subgraph "Configuration Setup Utility"
        CLI["Command Line Interface"]
        ConfigEditor["Configuration Editor"]
        PerUserSetup["Per-User Setup"]
    end
    
    subgraph "Configuration System"
        DefaultConfig["Default Configuration"]
        SystemConfig["System-wide Configuration"]
        UserConfig["User-specific Configuration"]
        MergedConfig["Merged Configuration"]
    end
    
    subgraph "Disassembler Integration"
        IDAPlugins["IDA Pro Plugins"]
        BNPlugins["Binary Ninja Plugins"]
    end
    
    CLI --> ConfigEditor
    CLI --> PerUserSetup
    
    ConfigEditor --> UserConfig
    PerUserSetup --> IDAPlugins
    PerUserSetup --> BNPlugins
    
    DefaultConfig --> MergedConfig
    SystemConfig --> MergedConfig
    UserConfig --> MergedConfig
    
    MergedConfig --> BinDiff["BinDiff Engine"]
```

Sources: [tools/config_setup.cc:209-281](), [config.cc:56-112]()

## Command Line Interface

The Configuration Setup Utility is invoked from the command line. It supports several operation modes:

| Mode | Command | Description |
|------|---------|-------------|
| Modify settings | `--config=FILE [KEY=VALUE]...` | Loads, modifies, and saves configuration |
| Per-user setup | `--per_user` | Sets up links to disassembler plugins |
| Print config | `--print_only` | Prints current configuration to stdout |
| List settings | `--help_settings` | Lists available configuration keys |

```mermaid
flowchart LR
    subgraph "Input"
        CMD["Command Line Arguments"]
        CFG["Configuration File"]
    end
    
    subgraph "Configuration Setup Utility"
        Parse["Parse Arguments"]
        LoadConfig["Load Configuration"]
        ModifyConfig["Modify Configuration"]
        SaveConfig["Save Configuration"]
        PluginSetup["Set up Plugin Links"]
        PrintConfig["Print Configuration"]
    end
    
    subgraph "Output"
        SavedCfg["Modified Configuration File"]
        PluginLinks["Plugin Symlinks"]
        ConfigOutput["Config JSON to stdout"]
    end
    
    CMD --> Parse
    Parse --> LoadConfig
    Parse --> PluginSetup
    Parse --> PrintConfig
    
    CFG --> LoadConfig
    LoadConfig --> ModifyConfig
    ModifyConfig --> SaveConfig
    
    SaveConfig --> SavedCfg
    PluginSetup --> PluginLinks
    PrintConfig --> ConfigOutput
```

Sources: [tools/config_setup.cc:210-281]()

## Configuration Structure

BinDiff configuration is defined in Protocol Buffers format and stored as JSON. The configuration contains various sections for different aspects of BinDiff's functionality.

```mermaid
classDiagram
    class Config {
        +int32 version
        +string directory
        +UiLaunchOptions ui
        +IdaProOptions ida
        +int32 num_threads
        +LogOptions log
        +BinaryFormatOptions binary_format
        +MatchingStep[] function_matching
        +MatchingStep[] basic_block_matching
        +Map~string,UiTheme~ themes
        +UiPreferences preferences
    }
    
    class UiLaunchOptions {
        +string java_binary
        +string[] java_vm_option
        +int32 max_heap_size_mb
        +string server
        +int32 port
        +int32 retries
    }
    
    class IdaProOptions {
        +string directory
        +bool binexport_x86_noreturn_heuristic
    }
    
    class LogOptions {
        +LogLevel level
        +bool to_file
        +string directory
        +bool to_stderr
    }
    
    class MatchingStep {
        +string name
        +double confidence
    }
    
    Config *-- UiLaunchOptions
    Config *-- IdaProOptions
    Config *-- LogOptions
    Config *-- "many" MatchingStep
```

Sources: [bindiff_config.proto:22-306]()

## Usage Examples

### Viewing Available Settings

To see what settings can be modified:

```
bindiff_config_setup --help_settings
```

This lists all available configuration keys:

```
Available settings:
  directory
  ida.directory
  log.directory
  preferences.default_workspace
  ui.java_binary
  ui.server
```

Sources: [tools/config_setup.cc:164-175](), [tools/config_setup.cc:242-245]()

### Modifying Configuration

To change specific configuration values:

```
bindiff_config_setup --config=/path/to/bindiff.json directory=/opt/bindiff
```

Multiple settings can be modified at once:

```
bindiff_config_setup --config=/path/to/bindiff.json directory=/opt/bindiff ui.java_binary=/usr/bin/java
```

Sources: [tools/config_setup.cc:247-257](), [tools/config_setup.cc:177-190]()

### Setting Up Per-User Configuration

To set up per-user integration with disassemblers:

```
bindiff_config_setup --per_user
```

This creates symbolic links (or hard links/copies on Windows if symbolic links can't be created) to the BinDiff and BinExport plugins in the user's IDA Pro and Binary Ninja plugin directories.

Sources: [tools/config_setup.cc:74-160](), [tools/config_setup.cc:221-226]()

## Configuration Hierarchy

BinDiff loads configuration from multiple sources in a specific order, with each subsequent level overriding previous ones when there are conflicts:

1. **Default Configuration**: Built-in defaults
2. **System-wide Configuration**: Common settings for all users
3. **User Configuration**: User-specific settings

```mermaid
flowchart TD
    subgraph "Loading Process"
        DefaultCfg["Default Configuration\n(Built-in)"]
        CommonCfg["Common Configuration\n(System-wide)"]
        UserCfg["User Configuration\n(Per-user)"]
        MergedCfg["Final Merged Configuration"]
    end
    
    subgraph "File Locations"
        B["Embedded Defaults\nkDefaultJson"]
        SC["/etc/bindiff/bindiff.json\nor Common AppData Location"]
        UC["~/.bindiff/bindiff.json\nor User AppData Location"]
    end
    
    B --> DefaultCfg
    SC --> CommonCfg
    UC --> UserCfg
    
    DefaultCfg --> MergedCfg
    CommonCfg --> MergedCfg
    UserCfg --> MergedCfg
```

Sources: [config.cc:85-112](), [config.cc:162-187]()

## Per-User Plugin Setup

The Configuration Setup Utility can create links to BinDiff and BinExport plugins in the user's disassembler plugin directories. This is particularly useful after installing or upgrading BinDiff.

```mermaid
flowchart LR
    subgraph "BinDiff Installation"
        BD["BinDiff Directory"]
        subgraph "Plugins"
            IDA["IDA Pro Plugins"]
            BN["Binary Ninja Plugins"]
        end
    end
    
    subgraph "User Directories"
        subgraph "IDA Pro"
            IDAUserPlugins["~/.idapro/plugins\nor %APPDATA%\\Hex-Rays\\IDA Pro\\plugins"]
        end
        
        subgraph "Binary Ninja"
            BNUserPlugins["~/.binaryninja/plugins\nor %APPDATA%\\Binary Ninja\\plugins"]
        end
    end
    
    BD --> PlugSetup["PerUserSetup()\nCreates symlinks/hardlinks"]
    
    PlugSetup --> IDAUserPlugins
    PlugSetup --> BNUserPlugins
    
    IDA --> PlugSetup
    BN --> PlugSetup
```

Sources: [tools/config_setup.cc:49-72](), [tools/config_setup.cc:118-158]()

## Implementation Details

### Configuration Loading and Saving

The Configuration Setup Utility uses the BinDiff configuration system to load, modify, and save configuration settings. Configuration files are JSON-formatted representations of Protocol Buffer messages.

Key functions:
- `LoadFromFile`: Loads configuration from a file
- `LoadFromJson`: Parses configuration from JSON data
- `AsJsonString`: Serializes configuration to JSON
- `SaveUserConfig`: Saves configuration to the user-specific location
- `MergeInto`: Merges two configurations, handling special fields like matching algorithms

Sources: [config.cc:113-160](), [config.cc:162-187]()

### Per-User Setup Process

The per-user setup process (`PerUserSetup`) performs the following tasks:

1. Determines paths to BinDiff's plugin directories
2. Finds user plugin directories for installed disassemblers
3. Creates plugin directory if it doesn't exist
4. Creates symbolic links (or hard links/copies on Windows) from BinDiff plugins to user plugin directories

This ensures that the disassemblers can find and load the BinDiff and BinExport plugins.

Sources: [tools/config_setup.cc:49-72](), [tools/config_setup.cc:74-160]()

## Cross-Platform Considerations

The Configuration Setup Utility handles platform-specific differences in file paths and plugin naming:

| Platform | Plugin Suffix | IDA Pro User Plugin Path | 
|----------|---------------|--------------------------|
| Windows | .dll | %APPDATA%\Hex-Rays\IDA Pro\plugins |
| macOS | .dylib | ~/.idapro/plugins |
| Linux | .so | ~/.idapro/plugins |

Similarly, it handles platform-specific differences for Binary Ninja plugin locations.

Sources: [tools/config_setup.cc:85-111](), [tools/config_setup.cc:49-72]()

## Relationship with Other Components

The Configuration Setup Utility is part of BinDiff's configuration system, which provides configuration information to all BinDiff components, including the IDA Pro plugin, the Java UI, and the diffing engine.

```mermaid
flowchart TD
    subgraph "Configuration System"
        Config["Config Class"]
        ConfigSetup["Configuration Setup Utility"]
        ConfigFile["bindiff.json"]
    end
    
    subgraph "BinDiff Components"
        IDAPlugin["IDA Pro Plugin"]
        JavaUI["Java UI"]
        DiffEngine["Differ Engine"]
    end
    
    ConfigSetup --> ConfigFile
    ConfigFile --> Config
    Config --> IDAPlugin
    Config --> JavaUI
    Config --> DiffEngine
```

Sources: [config.h:25-60](), [ida/visual_diff.h:15-36](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/utils/ExternalAppUtils.java:15-72]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/BinDiffDeps.cmake](cmake/BinDiffDeps.cmake)
- [database_writer.cc](database_writer.cc)
- [differ.cc](differ.cc)
- [differ.h](differ.h)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [ida/main_plugin.cc](ida/main_plugin.cc)
- [ida/results.cc](ida/results.cc)
- [ida/results.h](ida/results.h)
- [ida/visual_diff.cc](ida/visual_diff.cc)
- [kokoro/macos/build.sh](kokoro/macos/build.sh)
- [kokoro/ubuntu/build.sh](kokoro/ubuntu/build.sh)
- [kokoro/ubuntu/dockerized_build.sh](kokoro/ubuntu/dockerized_build.sh)
- [kokoro/windows/build.bat](kokoro/windows/build.bat)
- [main_portable.cc](main_portable.cc)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)

</details>



This page documents the build system used by BinDiff, explaining how it is configured, the key components, dependencies, and how to build the project on different platforms. The build system is based on CMake and supports multiple platforms including Windows, macOS, and Linux.

## Overview

BinDiff uses CMake as its build system, with a minimum required version of 3.20. The project relies on several external dependencies, most notably BinExport, which is used extensively throughout the codebase. The build system is designed to create the following primary artifacts:

1. The BinDiff command-line tool
2. IDA Pro plugins for both 32-bit and 64-bit platforms
3. Configuration utility tools
4. Supporting libraries

The build system also handles code generation, dependency management, testing, and platform-specific configurations.

Sources: [CMakeLists.txt:15-18]()

## Architecture

The build system follows a modular structure with the main CMakeLists.txt file at the root of the project and additional CMake configuration files in the `cmake` directory and subdirectories.

```mermaid
flowchart TD
    subgraph "Main Configuration"
        CM["CMakeLists.txt"]
    end

    subgraph "Module Includes"
        CO["CompileOptions.cmake"]
        BO["BinDiffOptions.cmake"]
        BD["BinDiffDeps.cmake"]
    end

    subgraph "Subdirectory Builds"
        IDA["ida/CMakeLists.txt"]
        TOOLS["tools/CMakeLists.txt"]
    end

    subgraph "Platform Scripts"
        WIN["kokoro/windows/build.bat"]
        MAC["kokoro/macos/build.sh"]
        LIN["kokoro/ubuntu/build.sh"]
    end

    CM --> CO
    CM --> BO
    CM --> BD
    CM --> IDA
    CM --> TOOLS
    
    WIN --> CM
    MAC --> CM
    LIN --> CM
```

The main CMakeLists.txt file orchestrates the build process by:
1. Setting the project version and configuring the environment
2. Including build modules for options and dependencies
3. Defining the main libraries and executables
4. Adding subdirectories for IDA plugins and tools

Sources: [CMakeLists.txt:17-46](), [CMakeLists.txt:384-389]()

## Key Components

The build system is organized into several components, each responsible for different aspects of the build process:

| Component | File | Purpose |
|-----------|------|---------|
| Main Configuration | CMakeLists.txt | Defines project, includes modules, sets build targets |
| Dependency Management | cmake/BinDiffDeps.cmake | Handles external dependencies like SQLite |
| Compile Options | cmake/CompileOptions.cmake | Sets compiler flags and options |
| BinDiff Options | cmake/BinDiffOptions.cmake | Project-specific build options |
| IDA Plugin Build | ida/CMakeLists.txt | Builds the IDA Pro plugin |
| Utility Tools | tools/CMakeLists.txt | Builds configuration utilities |
| Platform Scripts | kokoro/* | Platform-specific build scripts |

Sources: [CMakeLists.txt:46-51](), [cmake/BinDiffDeps.cmake:15-35]()

## Build Targets and Libraries

The build system creates several libraries and executables:

```mermaid
flowchart TD
    subgraph "Main Executable"
        EXEC["bindiff\n(main_portable.cc)"]
    end

    subgraph "Core Libraries"
        BASE["bindiff_base\n(interface library)"]
        VERSION["bindiff_version\n(version info)"]
        CONFIG["bindiff_config\n(configuration)"]
        SHARED["bindiff_shared\n(core functionality)"]
    end

    subgraph "IDA Plugin"
        IDA["bindiff_ida_plugin"]
    end

    subgraph "Utility Tools"
        CFGSET["bindiff_config_setup"]
        MACOS["bindiff_launcher_macos\n(macOS only)"]
    end

    BASE --> SHARED
    VERSION --> SHARED
    CONFIG --> SHARED
    
    SHARED --> EXEC
    SHARED --> IDA
    
    CONFIG --> CFGSET
    BASE --> CFGSET
    
    BASE --> MACOS
```

### Main Libraries

1. **bindiff_base**: Interface library with include paths used by all BinDiff components
2. **bindiff_version**: Contains version information
3. **bindiff_config**: Handles configuration parsing and management
4. **bindiff_shared**: Core functionality shared between the main executable and the IDA plugin

### Executables and Plugins

1. **bindiff**: Main command-line executable
2. **bindiff_ida_plugin**: IDA Pro integration plugin
3. **bindiff_config_setup**: Configuration utility
4. **bindiff_launcher_macos**: macOS-specific launcher (macOS only)

Sources: [CMakeLists.txt:98-131](), [CMakeLists.txt:142-160](), [CMakeLists.txt:162-254](), [CMakeLists.txt:366-380](), [tools/CMakeLists.txt:15-36](), [ida/CMakeLists.txt:23-70]()

## Dependencies

BinDiff relies on several external dependencies that are managed through the build system:

```mermaid
flowchart TD
    BINDIFF["BinDiff"]

    subgraph "Primary Dependencies"
        BINEXP["BinExport\n(Binary export library)"]
        ABSL["Abseil\n(Google C++ library)"]
        SQLITE["SQLite\n(Embedded database)"]
        BOOST["Boost\n(C++ utility library)"]
        PROTO["Protobuf\n(Serialization)"]
    end

    subgraph "Build Dependencies"
        GTEST["GoogleTest\n(Testing framework)"]
        CMAKE["CMake\n(Build system)"]
    end

    subgraph "Plugin Dependencies"
        IDASDK["IDA SDK\n(For IDA plugin)"]
    end

    BINDIFF --> BINEXP
    BINDIFF --> ABSL
    BINDIFF --> SQLITE
    BINDIFF --> BOOST
    BINDIFF --> PROTO
    
    BINDIFF -.-> GTEST
    BINDIFF -.-> CMAKE
    
    BINDIFF -.-> IDASDK
```

### Key Dependencies Management

1. **BinExport**: The BinDiff build system expects BinExport to be in a sibling directory, which is added as a subdirectory to the CMake configuration.

2. **SQLite**: Downloaded and built automatically using CMake's FetchContent mechanism.

3. **Boost, Abseil, Protobuf**: Expected to be provided externally or through the build environment.

4. **IDA SDK**: Optional dependency required only for building the IDA plugin. The path can be specified through the `IdaSdk_ROOT_DIR` variable.

Sources: [CMakeLists.txt:34-40](), [cmake/BinDiffDeps.cmake:16-29](), [cmake/BinDiffDeps.cmake:31-34]()

## Build Configuration Options

The build system provides several configuration options to customize the build:

| Option | Default | Description |
|--------|---------|-------------|
| BINDIFF_ENABLE_IPO | Enabled for non-debug builds | Enable interprocedural optimization |
| BINDIFF_BUILD_TESTING | ON if BUILD_TESTING is ON | Enable building and running tests |
| BINDIFF_BUILD_BENCHMARK | OFF | Enable building benchmarks |
| CMAKE_BUILD_TYPE | Not set | Build type (Debug, Release, etc.) |
| CMAKE_INSTALL_PREFIX | System-specific | Installation directory |

Sources: [CMakeLists.txt:54-62](), [CMakeLists.txt:64-68]()

## Building on Different Platforms

The build system supports all major platforms (Windows, macOS, and Linux) with platform-specific build scripts located in the `kokoro` directory.

### Common Build Process

Regardless of the platform, the general build process follows these steps:

1. Configure the build environment
2. Specify dependency paths
3. Run CMake to generate build files
4. Build the project
5. Run tests
6. Install the built artifacts

### Platform-Specific Considerations

#### Windows

The Windows build uses Ninja as the generator and Visual Studio's compiler. The build script sets up the Visual Studio environment before calling CMake.

```bash
cmake -G "Ninja" \
  -DCMAKE_BUILD_TYPE=Release \
  -DIdaSdk_ROOT_DIR=<path-to-ida-sdk> \
  -DBOOST_ROOT=<path-to-boost> \
  <path-to-source>
```

Sources: [kokoro/windows/build.bat:26-43]()

#### macOS

The macOS build supports universal binaries (both x86_64 and arm64 architectures) and includes code signing for release builds.

```bash
cmake \
  -DCMAKE_OSX_ARCHITECTURES="arm64;x86_64" \
  -DCMAKE_BUILD_TYPE=Release \
  -DIdaSdk_ROOT_DIR=<path-to-ida-sdk> \
  -DBOOST_ROOT=<path-to-boost> \
  <path-to-source>
```

Sources: [kokoro/macos/build.sh:41-56](), [kokoro/macos/build.sh:62-72]()

#### Linux

The Linux build uses Docker to create a consistent build environment.

```bash
cmake \
  -G "Ninja" \
  -DCMAKE_BUILD_TYPE=Release \
  -DIdaSdk_ROOT_DIR=<path-to-ida-sdk> \
  -DBOOST_ROOT=<path-to-boost> \
  <path-to-source>
```

Sources: [kokoro/ubuntu/build.sh:21-37](), [kokoro/ubuntu/dockerized_build.sh:13-22]()

## Testing Framework

The build system integrates with CTest for running tests. Tests are enabled when both `BUILD_TESTING` and `BINDIFF_BUILD_TESTING` are ON.

The main test targets include:
- `call_graph_test`
- `change_classifier_test`
- `database_writer_test`
- `match_tests`
- `prime_signature_test` 
- `sqlite_test`
- `writer_test`

Each test is registered with CTest using `gtest_discover_tests()` to automatically discover test cases.

Sources: [CMakeLists.txt:274-347]()

## Build Process Flow

The following diagram illustrates the overall build process flow:

```mermaid
flowchart TD
    subgraph "1. Configuration"
        INIT["Initialize CMake"]
        DEPS["Resolve Dependencies"]
        OPT["Apply Build Options"]
    end

    subgraph "2. Library Builds"
        BVER["Build bindiff_version"]
        BCFG["Build bindiff_config"]
        BSHR["Build bindiff_shared"]
    end

    subgraph "3. Executable Builds"
        MAIN["Build bindiff executable"]
        TOOL["Build utility tools"]
    end

    subgraph "4. Plugin Build (Optional)"
        IDA["Build IDA plugin\n(if IdaSdk found)"]
    end

    subgraph "5. Testing (Optional)"
        TEST["Run tests\n(if testing enabled)"]
    end

    subgraph "6. Installation"
        INST["Install artifacts"]
    end

    INIT --> DEPS --> OPT
    OPT --> BVER --> BCFG --> BSHR
    BSHR --> MAIN
    BSHR --> TOOL
    BSHR --> IDA
    MAIN --> TEST
    TOOL --> TEST
    IDA --> TEST
    TEST --> INST
```

Sources: [CMakeLists.txt:15-389]()

## Installation and Packaging

The build system installs the built artifacts to the directory specified by `CMAKE_INSTALL_PREFIX`, with all BinDiff components placed in the `bindiff-prefix` subdirectory. 

For release builds on macOS, there's additional code signing performed after the build process.

Sources: [CMakeLists.txt:380](), [tools/CMakeLists.txt:27-36](), [ida/CMakeLists.txt:67-70](), [kokoro/macos/build.sh:62-72]()

## Troubleshooting Common Issues

### Missing Dependencies

If CMake fails to find dependencies, ensure you've specified the correct paths:

```bash
cmake \
  -DBOOST_ROOT=<path-to-boost> \
  -DIdaSdk_ROOT_DIR=<path-to-ida-sdk> \
  -DBINDIFF_BINEXPORT_DIR=<path-to-binexport> \
  <path-to-source>
```

### IDA Plugin Not Building

The IDA plugin is only built if the IDA SDK is found. Make sure to specify the correct path:

```bash
cmake -DIdaSdk_ROOT_DIR=<path-to-ida-sdk> <path-to-source>
```

Sources: [CMakeLists.txt:384-385]()

### Platform-Specific Issues

For platform-specific issues, refer to the build scripts in the `kokoro` directory for the expected build environment setup.

Sources: [kokoro/windows/build.bat](), [kokoro/macos/build.sh](), [kokoro/ubuntu/build.sh]()

---

# Page: CMake Build System

# CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/BinDiffDeps.cmake](cmake/BinDiffDeps.cmake)
- [database_writer.cc](database_writer.cc)
- [differ.cc](differ.cc)
- [differ.h](differ.h)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [ida/main_plugin.cc](ida/main_plugin.cc)
- [ida/results.cc](ida/results.cc)
- [ida/results.h](ida/results.h)
- [ida/visual_diff.cc](ida/visual_diff.cc)
- [main_portable.cc](main_portable.cc)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)

</details>



This document details the CMake-based build system for BinDiff, explaining the configuration, build targets, dependencies, and overall structure. For information about specific dependencies required to build BinDiff, see [Dependencies](#5.2).

## Overview of the Build System

The BinDiff build system uses CMake to configure, build, and package the project across multiple platforms (Windows, Linux, macOS). It is structured to support both the standalone command-line BinDiff tool and the IDA Pro plugin integration.

```mermaid
graph TD
    subgraph "Main Configuration"
        A["Project Definition<br>bindiff VERSION 8"] --> B["Configure BinExport<br>as dependency"]
        A --> C["Load CMake Modules<br>CompileOptions<br>BinDiffOptions<br>BinDiffDeps"]
        A --> D["Configure IPO<br>Interprocedural Optimization"]
        A --> E["Setup Testing<br>GoogleTest"]
    end
    
    subgraph "Core Components"
        F["Core Libraries<br>bindiff_base<br>bindiff_version<br>bindiff_config<br>bindiff_shared"]
        G["Main Executable<br>bindiff"]
        H["IDA Plugin<br>bindiff_ida_plugin_name"]
        I["Utility Tools<br>bindiff_config_setup"]
    end
    
    A --> F
    F --> G
    F --> H
    A --> I
    
    subgraph "Conditional Components"
        J["Build IDA Plugin<br>(if IdaSdk_FOUND)"]
        K["Build Tests<br>(if BUILD_TESTING)"]
    end
    
    A --> J
    A --> K
    
    style A fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
```

Sources: [CMakeLists.txt:17-32](). [CMakeLists.txt:47-50](). [CMakeLists.txt:59-67]().

## Key CMake Variables and Options

The build system defines several important variables and options that control the build process:

| Variable/Option | Description | Default Value |
|----------------|------------|--------------|
| `BINDIFF_BINARY_DIR` | Output directory for build artifacts | `${PROJECT_BINARY_DIR}` |
| `BINDIFF_SOURCE_DIR` | Source code root directory | `${PROJECT_SOURCE_DIR}` |
| `BINDIFF_BINEXPORT_DIR` | Path to BinExport dependency | `${PROJECT_SOURCE_DIR}/../binexport` |
| `BINDIFF_ENABLE_IPO` | Enable interprocedural optimization | Based on build type |
| `BINDIFF_BUILD_TESTING` | Enable test builds | Inherits from `BUILD_TESTING` |
| `bindiff_ida_plugin_name` | IDA plugin target name | `bindiff${bindiff_VERSION_MAJOR}_ida` |

Sources: [CMakeLists.txt:33-37](). [CMakeLists.txt:54-62](). [CMakeLists.txt:96]().

## Build System Structure

The BinDiff build system is organized into several key components:

```mermaid
flowchart TB
    subgraph "Build System Files"
        CMake["CMakeLists.txt<br>(Root)"]
        IDA["ida/CMakeLists.txt<br>(IDA Plugin)"]
        Tools["tools/CMakeLists.txt<br>(Utilities)"]
        Deps["cmake/BinDiffDeps.cmake<br>(Dependencies)"]
        Options["cmake/BinDiffOptions.cmake<br>(Build Options)"]
        Compile["cmake/CompileOptions.cmake<br>(Compiler Settings)"]
    end
    
    CMake --> IDA
    CMake --> Tools
    CMake --> Deps
    CMake --> Options
    CMake --> Compile
    
    subgraph "Generated Files"
        Version["version.cc<br>(from version.cc.in)"]
        Config["config_defaults.h<br>(from config_defaults.h.in)"]
        Proto["Protocol Buffers<br>(from .proto files)"]
    end
    
    CMake --> Version
    CMake --> Config
    CMake --> Proto
```

Sources: [CMakeLists.txt:47-50](). [CMakeLists.txt:121-122](). [CMakeLists.txt:137-138](). [CMakeLists.txt:140-142]().

## Core Libraries and Components

The build system defines several core libraries that encapsulate different parts of BinDiff functionality:

### Interface Libraries

* **bindiff_base**: Provides common include paths and dependencies
  ```cpp
  add_library(bindiff_base INTERFACE)
  target_include_directories(bindiff_base INTERFACE ...)
  target_link_libraries(bindiff_base INTERFACE protobuf::libprotobuf)
  ```

* **bindiff_test_base**: Base library for tests (when testing is enabled)
  ```cpp
  add_library(bindiff_test_base INTERFACE)
  target_link_libraries(bindiff_test_base INTERFACE bindiff_base gtest_main gmock)
  ```

Sources: [CMakeLists.txt:99-108](). [CMakeLists.txt:110-118]().

### Static Libraries

* **bindiff_version**: Version information and handling
* **bindiff_config**: Configuration management
* **bindiff_shared**: Core diffing engine, shared between CLI and IDA plugin

Sources: [CMakeLists.txt:123-134](). [CMakeLists.txt:144-159](). [CMakeLists.txt:162-266]().

## Main Executables and Plugins

The build system creates several executable targets:

### Command-Line Tool

```cpp
add_executable(bindiff main_portable.cc)
target_link_libraries(bindiff
  bindiff_shared
  absl::flags_parse
  absl::flat_hash_set
  absl::log_globals
  absl::time
)
```

Sources: [CMakeLists.txt:366-379]().

### IDA Pro Plugin

```cpp
add_ida_plugin(${bindiff_ida_plugin_name}
  bindiff_icon.cc
  bindiff_icon.h
  main_plugin.cc
  # ... additional files
)
ida_target_link_libraries(${bindiff_ida_plugin_name}
  binexport_core
  binexport_plugin_shared
  bindiff_base
  bindiff_shared
  # ... Abseil libraries
)
```

Sources: [CMakeLists.txt:384-385](). [ida/CMakeLists.txt:23-40](). [ida/CMakeLists.txt:41-52]().

### Utility Tools

The tools directory contains additional utility programs:

```cpp
add_executable(bindiff_config_setup config_setup.cc)
target_link_libraries(bindiff_config_setup ...)
```

On macOS, an additional launcher is built:

```cpp
add_executable(bindiff_launcher_macos launcher_macos.cc)
target_link_libraries(bindiff_launcher_macos ...)
```

Sources: [tools/CMakeLists.txt:15-27](). [tools/CMakeLists.txt:29-36]().

## External Dependency Management

BinDiff's build system handles external dependencies through FetchContent (for SQLite) and Find modules:

```mermaid
graph LR
    subgraph "External Dependencies"
        A["SQLite<br>(FetchContent)"] --- sqlite_source["sqlite-amalgamation-3450100.zip"]
        B["IDA SDK<br>(FindIdaSdk.cmake)"] --- ida_dir["User-specified IDA installation"]
        C["Protobuf 3.14+<br>(find_package)"] --- proto_install["System Protobuf"]
        D["BinExport<br>(add_subdirectory)"] --- binexport_dir["BINDIFF_BINEXPORT_DIR"]
    end
    
    subgraph "BinDiff Components"
        DB["Database Handling<br>(sqlite.cc)"]
        Plugin["IDA Plugin<br>(main_plugin.cc)"]
        Proto["Serialization<br>(bindiff_config.proto)"]
        Core["Core Functionality<br>(differ.cc, etc.)"]
    end
    
    A --> DB
    B --> Plugin
    C --> Proto
    D --> Core
```

Sources: [cmake/BinDiffDeps.cmake:16-29](). [cmake/BinDiffDeps.cmake:32-34](). [CMakeLists.txt:39-40]().

## Test Configuration

When testing is enabled, the build system sets up GoogleTest and creates several test targets:

```cpp
add_executable(call_graph_test call_graph_test.cc)
target_link_libraries(call_graph_test bindiff_test_util bindiff_test_base bindiff_shared)
gtest_discover_tests(call_graph_test)

# ... additional test targets
```

Sources: [CMakeLists.txt:64-68](). [CMakeLists.txt:286-347]().

## Building BinDiff

To build BinDiff from source:

1. Ensure all dependencies are installed
2. Configure with CMake:
   ```
   cmake -B build -S . -DBINDIFF_BINEXPORT_DIR=/path/to/binexport
   ```
3. Build:
   ```
   cmake --build build
   ```
4. Install (optional):
   ```
   cmake --install build
   ```

## Installation Configuration

The build system configures installation of the built targets to the `bindiff-prefix` directory:

```cpp
install(TARGETS bindiff RUNTIME DESTINATION bindiff-prefix)
```

```cpp
ida_install(TARGETS ${bindiff_ida_plugin_name}
            ARCHIVE DESTINATION bindiff-prefix
            RUNTIME DESTINATION bindiff-prefix
            LIBRARY DESTINATION bindiff-prefix)
```

Sources: [CMakeLists.txt:380](). [ida/CMakeLists.txt:67-70](). [tools/CMakeLists.txt:27]().

## Platform-Specific Handling

The build system includes special handling for different platforms:

### Windows
- Special handling for MSVC compiler and IPO
- Additional link libraries (delayimp.lib, ws2_32.lib)
- Special delay-load flags for dbghelp.dll

### macOS
- Defines GOOGLE_PROTOBUF_NO_RDTSC to fix Protobuf build issues
- Builds additional launcher executable (bindiff_launcher_macos)

### Linux
- Links against libdl when needed (${CMAKE_DL_LIBS})

Sources: [CMakeLists.txt:374-379](). [ida/CMakeLists.txt:17-19](). [ida/CMakeLists.txt:53-66](). [cmake/BinDiffDeps.cmake:26-28]().

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/BinDiffDeps.cmake](cmake/BinDiffDeps.cmake)
- [database_writer.cc](database_writer.cc)
- [differ.cc](differ.cc)
- [differ.h](differ.h)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [ida/main_plugin.cc](ida/main_plugin.cc)
- [ida/results.cc](ida/results.cc)
- [ida/results.h](ida/results.h)
- [ida/visual_diff.cc](ida/visual_diff.cc)
- [java/build.gradle](java/build.gradle)
- [java/settings.gradle](java/settings.gradle)
- [java/ui/build.gradle](java/ui/build.gradle)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/config/DebugConfigItem.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/config/DebugConfigItem.java)
- [java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/DebugMenu.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/gui/tabpanels/menubar/DebugMenu.java)
- [java/zylib/build.gradle](java/zylib/build.gradle)
- [main_portable.cc](main_portable.cc)
- [packaging/dmg/Distribution.xml](packaging/dmg/Distribution.xml)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)

</details>



This page documents the external libraries and tools required to build and run BinDiff. It covers both the native components (C++) and the Java-based user interface dependencies, as well as how they are managed through the build systems.

## Overview of Dependency Management

BinDiff uses different mechanisms to manage dependencies for its various components:

1. **C++ Core Components**: Managed through CMake with FetchContent for automatic dependency resolution
2. **IDA Pro Plugin**: Requires the IDA SDK 
3. **Java UI**: Managed through Gradle with both Maven repositories and local dependencies

```mermaid
flowchart TD
    subgraph "Dependency Management"
        CMake["CMake Build System\nfor C++ Components"]
        Gradle["Gradle Build System\nfor Java UI"]
        Manual["Manual SDK Installation\n(IDA SDK, yFiles)"]
    end
    
    subgraph "Core Dependencies"
        BinExport["BinExport Library"]
        Abseil["Abseil C++ Libraries"]
        SQLite["SQLite Embedded DB"]
        Protobuf["Protocol Buffers"]
    end
    
    subgraph "UI Dependencies"
        yFiles["yFiles Graph Library"]
        JavaLibs["Java Libraries\n(Guava, JFreeChart, etc.)"]
        gRPC["gRPC Communication"]
    end
    
    subgraph "Integration Dependencies"
        IDA["IDA SDK"]
    end
    
    CMake --> BinExport
    CMake --> Abseil
    CMake --> SQLite
    CMake --> Protobuf
    CMake --> IDA
    
    Gradle --> JavaLibs
    Gradle --> Protobuf
    Gradle --> gRPC
    
    Manual --> IDA
    Manual --> yFiles
```

Sources: [CMakeLists.txt:16-45](), [cmake/BinDiffDeps.cmake:15-35](), [java/build.gradle:15-80](), [java/ui/build.gradle:15-73]()

## C++ Core Dependencies

The core BinDiff functionality is implemented in C++ and requires several external libraries:

### Required Libraries

| Dependency | Minimum Version | Purpose | Management Method |
|------------|----------------|---------|-------------------|
| BinExport | 12 | Binary export and analysis | External project |
| Abseil | Recent | Modern C++ utilities | Transitive dependency |
| Protobuf | 3.14 | Serialization | CMake find_package |
| SQLite | 3.45.1 | Database storage | FetchContent |
| Boost | Recent | Graph algorithms, utilities | Transitive dependency |

### BinExport Dependency

BinDiff heavily relies on BinExport for binary analysis functionality. The BinExport directory location can be specified during configuration:

```cmake
set(BINDIFF_BINEXPORT_DIR "${PROJECT_SOURCE_DIR}/../binexport" CACHE
    PATH "Path to a BinExport source tree")
```

BinExport is included in the build:

```cmake
add_subdirectory("${BINDIFF_BINEXPORT_DIR}" "_deps/binexport-build" EXCLUDE_FROM_ALL)
```

Sources: [CMakeLists.txt:36-40]()

### SQLite Dependency

BinDiff uses SQLite for its database format. The dependency is automatically fetched and built using CMake's FetchContent:

```mermaid
flowchart LR
    SQLite["SQLite 3.45.1"]
    BinDiff["BinDiff Core"]
    DB[".BinDiff Files\n(SQLite Database)"]
    
    SQLite --> BinDiff
    BinDiff --> DB
```

The SQLite library is declared in BinDiffDeps.cmake:

```cmake
FetchContent_Declare(sqlite
  URL      https://sqlite.org/2024/sqlite-amalgamation-3450100.zip
  URL_HASH SHA3_256=e311198775d5d5b2889d5fabe1d9a490567a14e605591d6a9e4c833804a8b4cb
)
```

Sources: [cmake/BinDiffDeps.cmake:16-29](), [database_writer.cc:15-102]()

### Protobuf Dependency

Protocol Buffers are used for serialization:

```cmake
find_package(Protobuf 3.14 REQUIRED) # Make protobuf_generate_cpp available
```

The BinDiff configuration is defined in a protobuf schema:

```cmake
protobuf_generate_cpp(bd_config_proto bd_config_proto_h
  bindiff_config.proto
)
```

Sources: [cmake/BinDiffDeps.cmake:34](), [CMakeLists.txt:140-142]()

## IDA Pro Integration

BinDiff includes a plugin for IDA Pro which requires the IDA SDK:

```mermaid
flowchart TD
    IDA_SDK["IDA SDK\n(External Dependency)"]
    IDA_Plugin["BinDiff IDA Plugin\n(bindiffX_ida)"]
    BinDiff_Core["BinDiff Core Library"]
    
    IDA_SDK --> IDA_Plugin
    BinDiff_Core --> IDA_Plugin
```

The plugin is conditionally built based on the availability of the IDA SDK:

```cmake
# IDA Pro plugins
if(IdaSdk_FOUND)
  add_subdirectory(ida)
endif(IdaSdk_FOUND)
```

The IDA SDK is located using the FindIdaSdk.cmake module from BinExport.

Sources: [CMakeLists.txt:383-385](), [cmake/BinDiffDeps.cmake:31-32](), [ida/CMakeLists.txt:23-40]()

## Java UI Dependencies

The BinDiff GUI is implemented in Java and has numerous dependencies managed through Gradle:

### Core Java Dependencies

| Dependency | Purpose |
|------------|---------|
| yFiles | Graph visualization library |
| Guava | Google core libraries for Java |
| Protobuf Java | Serialization |
| gRPC | Remote procedure calls |
| JFreeChart | Chart visualization |
| SQLite JDBC | Database access |
| Batik | SVG handling |

The Java UI is built with Java 11:

```gradle
java {
    sourceCompatibility = JavaVersion.VERSION_11
}
```

Sources: [java/build.gradle:19-21](), [java/ui/build.gradle:48-73]()

### yFiles Dependency

The graphical interface heavily depends on yFiles for graph visualization. This is a commercial dependency that must be manually provided:

```gradle
def yFilesDir
if (System.env.YFILES_DIR) {
    yFilesDir = System.env.YFILES_DIR
} else if (project.hasProperty("YFILES_DIR")) {
    yFilesDir = project.getProperty("YFILES_DIR")
} else {
    // Note: This path is relative to the sub-project
    yFilesDir = '../../../../java/yfiles/v2_17'
}
```

Sources: [java/build.gradle:45-53]()

### Protobuf and gRPC

The Java UI uses Protobuf and gRPC for communication with the BinDiff core:

```gradle
protobuf {
    // Configure the protoc executable
    protoc {
        artifact = 'com.google.protobuf:protoc:3.25.1'
    }
    plugins {
        grpc {
            artifact = 'io.grpc:protoc-gen-grpc-java:1.60.1'
        }
    }
}
```

The UI includes several gRPC dependencies:

```gradle
implementation 'io.grpc:grpc-netty-shaded:1.60.1'
implementation 'io.grpc:grpc-protobuf:1.60.1'
implementation 'io.grpc:grpc-stub:1.60.1'
```

Sources: [java/ui/build.gradle:29-46](), [java/ui/build.gradle:60-62]()

## Dependency Flow in BinDiff

This diagram shows how data flows through BinDiff's main dependencies:

```mermaid
flowchart TD
    subgraph "Input"
        IDA["IDA Pro\n(with BinExport Plugin)"]
        BinExport_Files[".BinExport Files"]
    end
    
    subgraph "Processing"
        Differ["BinDiff Differ Engine\n(differ.cc)"]
        CallGraph["Call Graph Analysis\n(call_graph.cc)"]
        FlowGraph["Flow Graph Analysis\n(flow_graph.cc)"]
    end
    
    subgraph "Storage"
        SQLiteDB["SQLite Database\n(sqlite.cc)"]
        DBWriter["Database Writer\n(database_writer.cc)"]
    end
    
    subgraph "User Interfaces"
        IDA_Plugin["IDA Plugin\n(ida/main_plugin.cc)"]
        JavaUI["Java UI\n(com.google.security.zynamics.bindiff)"]
        CommandLine["Command Line Interface\n(main_portable.cc)"]
    end
    
    IDA --> BinExport_Files
    BinExport_Files --> Differ
    
    Differ --> CallGraph
    Differ --> FlowGraph
    
    Differ --> DBWriter
    DBWriter --> SQLiteDB
    
    SQLiteDB --> IDA_Plugin
    SQLiteDB --> JavaUI
    SQLiteDB --> CommandLine
```

Sources: [differ.cc:15-45](), [database_writer.cc:15-40](), [ida/main_plugin.cc:15-90](), [main_portable.cc:15-70]()

## Building with Dependencies

### C++ Build System (CMake)

The C++ components are built using CMake, which automatically fetches required dependencies:

```bash
cmake -B build -S .
cmake --build build
```

Dependencies can be customized through CMake cache variables, such as:

- `BINDIFF_BINEXPORT_DIR`: Path to the BinExport source tree
- `IDA_SDK_DIR`: Path to the IDA SDK (for building the IDA plugin)

Sources: [CMakeLists.txt:35-45]()

### Java Build System (Gradle)

The Java UI is built using Gradle:

```bash
cd java
./gradlew build
```

For the yFiles dependency, you need to set the `YFILES_DIR` environment variable or Gradle property to point to your yFiles installation.

Sources: [java/build.gradle:45-53](), [java/ui/build.gradle:15-45]()

## Platform-Specific Dependencies

BinDiff supports multiple platforms, and some dependencies may vary by platform:

### Windows-Specific Dependencies

The Windows IDA plugin has additional dependencies:

```cmake
if(WIN32)
  ida_target_link_libraries(${bindiff_ida_plugin_name}
    delayimp.lib  # Helper for /DELAYLOAD
    ws2_32.lib
  )
  # See b/206656063 for context
  set_ida_target_properties(${bindiff_ida_plugin_name} PROPERTIES
    LINK_FLAGS /DELAYLOAD:dbghelp.dll
  )
endif()
```

Sources: [ida/CMakeLists.txt:53-62]()

### Unix-Specific Dependencies

On Linux, the SQLite library requires additional linking:

```cmake
if(UNIX AND (NOT APPLE))
  target_link_libraries(sqlite ${CMAKE_DL_LIBS})
endif()
```

Sources: [cmake/BinDiffDeps.cmake:26-28]()

## Testing Dependencies

When building with tests enabled, additional dependencies are required:

- GoogleTest (gtest, gmock)
- Google Benchmark (optional)

```cmake
if(BUILD_TESTING AND BINDIFF_BUILD_TESTING)
  # Interface library for tests
  add_library(bindiff_test_base INTERFACE)
  target_link_libraries(bindiff_test_base INTERFACE
    bindiff_base
    gtest_main
    gmock
  )
endif()
```

Sources: [CMakeLists.txt:110-118]()

---

# Page: Packaging and Distribution

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/ui/src/main/java/com/google/security/zynamics/bindiff/resources/Constants.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/resources/Constants.java)
- [kokoro/deb/build.sh](kokoro/deb/build.sh)
- [kokoro/dmg/build.sh](kokoro/dmg/build.sh)
- [kokoro/docker/debian10_java11/Dockerfile](kokoro/docker/debian10_java11/Dockerfile)
- [kokoro/java/build.sh](kokoro/java/build.sh)
- [kokoro/java/dockerized_build.sh](kokoro/java/dockerized_build.sh)
- [kokoro/msi/build.bat](kokoro/msi/build.bat)
- [packaging/deb/bindiff/debian/README](packaging/deb/bindiff/debian/README)
- [packaging/deb/bindiff/debian/bindiff.install](packaging/deb/bindiff/debian/bindiff.install)
- [packaging/deb/bindiff/debian/bindiff.lintian-overrides](packaging/deb/bindiff/debian/bindiff.lintian-overrides)
- [packaging/deb/bindiff/debian/bindiff.postinst](packaging/deb/bindiff/debian/bindiff.postinst)
- [packaging/deb/bindiff/debian/bindiff.postrm](packaging/deb/bindiff/debian/bindiff.postrm)
- [packaging/deb/bindiff/debian/changelog](packaging/deb/bindiff/debian/changelog)
- [packaging/deb/bindiff/debian/compat](packaging/deb/bindiff/debian/compat)
- [packaging/deb/bindiff/debian/control](packaging/deb/bindiff/debian/control)
- [packaging/deb/bindiff/debian/copyright](packaging/deb/bindiff/debian/copyright)
- [packaging/deb/bindiff/debian/rules](packaging/deb/bindiff/debian/rules)
- [packaging/deb/bindiff/debian/source/format](packaging/deb/bindiff/debian/source/format)
- [packaging/deb/bindiff/files/usr/share/applications/com-google-security-zynamics-bindiff-Launcher.desktop](packaging/deb/bindiff/files/usr/share/applications/com-google-security-zynamics-bindiff-Launcher.desktop)
- [packaging/dmg/Scripts/postinstall](packaging/dmg/Scripts/postinstall)
- [packaging/msi/Jre.wxs](packaging/msi/Jre.wxs)
- [packaging/msi/Setup.wxs](packaging/msi/Setup.wxs)
- [packaging/msi/bindiff-windows-installer.sln](packaging/msi/bindiff-windows-installer.sln)
- [packaging/msi/bindiff-windows-installer.wixproj](packaging/msi/bindiff-windows-installer.wixproj)

</details>



This page documents the cross-platform packaging and distribution system for BinDiff. It covers how BinDiff is packaged for Windows, Linux, and macOS platforms, including the specific build processes, package formats, and distribution mechanisms. For information about the build system itself, see [Build System](#5).

## Overview

BinDiff is distributed across three major platforms (Windows, Linux, macOS) using platform-specific packaging formats. Each package format follows the platform's conventions while maintaining a consistent user experience and feature set.

```mermaid
flowchart TD
    subgraph "Source Code"
        SourceCode["BinDiff Source Repository"]
    end

    subgraph "Build System"
        BuildProcess["Build Process"]
        CMake["CMake Build"]
    end

    subgraph "Platform Packaging"
        WindowsMSI["Windows MSI Installer"]
        DebianPackage["Debian Package (.deb)"]
        MacOSPackage["macOS Package (.pkg/.dmg)"]
    end

    subgraph "Distribution"
        Release["Release Distribution"]
        CodeSigning["Code Signing"]
        Notarization["Notarization (macOS)"]
    end

    SourceCode --> BuildProcess
    BuildProcess --> CMake
    CMake --> WindowsMSI
    CMake --> DebianPackage
    CMake --> MacOSPackage
    WindowsMSI --> CodeSigning
    DebianPackage --> Release
    MacOSPackage --> CodeSigning
    CodeSigning --> Release
    CodeSigning --> Notarization
    Notarization --> Release
```

Sources: [packaging/msi/Setup.wxs:17-32](), [packaging/deb/bindiff/debian/control:1-22](), [kokoro/dmg/build.sh:1-221]()

## Package Formats and Contents

BinDiff is distributed in the following formats:

| Platform | Package Format | Build Tool | Key Files |
|----------|---------------|------------|-----------|
| Windows  | MSI Installer | WiX Toolset | `bindiff8.msi` |
| Linux    | Debian Package | debuild | `bindiff_8_amd64.deb` |
| macOS    | DMG/PKG | pkgbuild/productbuild | `BinDiff8.dmg`, `bindiff.pkg` |

### Common Package Components

All platform packages contain the following core components:

```mermaid
flowchart TD
    BinDiff["BinDiff Package"]
    
    subgraph "Executables"
        BindiffCLI["bindiff\n(Command-line Tool)"]
        BindiffConfigSetup["bindiff_config_setup\n(Configuration Utility)"]
        Binexport2dump["binexport2dump\n(BinExport Format Tool)"]
    end
    
    subgraph "UI Components"
        BindiffJAR["bindiff.jar\n(Java UI)"]
        BundledJRE["Bundled JRE"]
    end
    
    subgraph "Plugins"
        IDAPlugins["IDA Pro Plugins\n(bindiff8_ida*.dll/so/dylib\nbinexport12_ida*.dll/so/dylib)"]
        BinaryNinjaPlugins["Binary Ninja Plugins\n(binexport12_binaryninja.dll/so/dylib)"]
        GhidraPlugins["Ghidra Extension"]
    end
    
    subgraph "Configuration"
        BindiffJSON["bindiff.json\n(Configuration File)"]
        BindiffConfigProto["bindiff_config.proto\n(Config Schema)"]
    end
    
    BinDiff --> Executables
    BinDiff --> UIComponents
    BinDiff --> Plugins
    BinDiff --> Configuration
```

Sources: [packaging/msi/Setup.wxs:154-194](), [packaging/deb/bindiff/debian/bindiff.install:1-29](), [kokoro/dmg/build.sh:85-104]()

## Windows MSI Installer

The Windows installer is built using the Windows Installer XML (WiX) toolset. It creates a `.msi` package that handles installation, upgrade, and removal of BinDiff.

### Windows Installer Structure

```mermaid
flowchart TD
    subgraph "Windows MSI Package"
        MSIPackage["BinDiff8.msi"]
    end
    
    subgraph "Directory Structure"
        ProgramFiles["C:\\Program Files\\BinDiff"]
        Bin["bin/"]
        Plugins["Plugins/"]
        ExtraDir["Extra/"]
        JRE["jre/"]
        CommonAppData["C:\\ProgramData\\BinDiff"]
    end
    
    subgraph "Installation Steps"
        Upgrade["Major Upgrade Check"]
        OSCheck["Windows Version Check"]
        InstallFiles["Install Files"]
        SetupConfig["Configure bindiff.json"]
        SetupPlugins["Setup Disassembler Plugins"]
        AddToPath["Add to System PATH"]
    end
    
    MSIPackage --> Upgrade
    Upgrade --> OSCheck
    OSCheck --> InstallFiles
    InstallFiles --> SetupConfig
    SetupConfig --> SetupPlugins
    
    InstallFiles --> ProgramFiles
    ProgramFiles --> Bin
    ProgramFiles --> Plugins
    ProgramFiles --> ExtraDir
    ProgramFiles --> JRE
    InstallFiles --> CommonAppData
    SetupPlugins --> AddToPath
```

Sources: [packaging/msi/Setup.wxs:17-57](), [packaging/msi/Setup.wxs:95-147](), [packaging/msi/Setup.wxs:154-348](), [packaging/msi/bindiff-windows-installer.wixproj:1-62]()

### Windows Installer Features

The Windows MSI installer provides several configurable features during installation:

1. Core Components (required)
2. Bundled Java Runtime Environment
3. Standalone Command-line BinDiff
4. System PATH environment variable integration
5. Roboto Font installation

The installer also handles:
- Automatic upgrades from previous versions
- User-specific plugin configuration
- System vs. user-level installation options
- Start menu shortcuts and documentation links

Sources: [packaging/msi/Setup.wxs:404-464](), [packaging/msi/Setup.wxs:123-146](), [packaging/msi/Setup.wxs:180-229]()

## Debian Package for Linux

BinDiff is packaged for Linux using the Debian packaging format (.deb). This package follows Debian packaging conventions while adapting to BinDiff's specific requirements.

### Debian Package Structure

```mermaid
flowchart TD
    subgraph "Debian Package"
        DebPackage["bindiff_8_amd64.deb"]
    end
    
    subgraph "Directory Structure"
        OptBindiff["/opt/bindiff/"]
        Bin["bin/"]
        Libexec["libexec/"]
        Plugins["plugins/"]
        Extra["extra/"]
        JRE["jre/"]
        EtcBindiff["/etc/opt/bindiff/"]
        ConfigFile["bindiff.json"]
        SystemdService["systemd User Service"]
    end
    
    subgraph "Installation Scripts"
        Preinst["preinst"]
        Postinst["postinst"]
        Prerm["prerm"]
        Postrm["postrm"]
    end
    
    DebPackage --> OptBindiff
    OptBindiff --> Bin
    OptBindiff --> Libexec
    OptBindiff --> Plugins
    OptBindiff --> Extra
    OptBindiff --> JRE
    DebPackage --> EtcBindiff
    EtcBindiff --> ConfigFile
    DebPackage --> SystemdService
    
    DebPackage --> Postinst
    Postinst --> ConfigFile
    Postinst --> SystemdService
    DebPackage --> Postrm
```

Sources: [packaging/deb/bindiff/debian/bindiff.install:1-29](), [packaging/deb/bindiff/debian/bindiff.postinst:1-81](), [packaging/deb/bindiff/debian/bindiff.postrm:1-45](), [packaging/deb/bindiff/debian/control:1-22]()

### Debian Package Specifics

The Debian package for BinDiff has several notable characteristics:

1. Uses `/opt/bindiff` as the installation directory (non-standard Debian location)
2. Stores configuration in `/etc/opt/bindiff`
3. Installs a systemd user service (`bindiff-plugins.service`) for plugin setup
4. Includes desktop file integration for application menus
5. Provides hooks for per-user plugin setup

The postinstall script (`postinst`) handles:
- Setting up the correct paths in the configuration file
- Creating user-specific plugin links for currently logged-in users
- Enabling the systemd service for plugin management
- Displaying helpful information about plugin setup

Sources: [packaging/deb/bindiff/debian/bindiff.postinst:19-67](), [packaging/deb/bindiff/files/usr/share/applications/com-google-security-zynamics-bindiff-Launcher.desktop:1-12](), [packaging/deb/bindiff/debian/bindiff.install:16-16]()

## macOS Package

BinDiff for macOS is distributed as both a PKG installer package and a DMG disk image containing the installer. The packaging process includes code signing and notarization for release builds.

### macOS Package Structure

```mermaid
flowchart TD
    subgraph "macOS Distribution"
        DMGFile["BinDiff8.dmg"]
        PKGFile["bindiff.pkg"]
    end
    
    subgraph "Directory Structure"
        Applications["/Applications/BinDiff/"]
        AppBundle["BinDiff.app"]
        Plugins["Plugins/"]
        Extra["Extra/"]
        LibrarySupport["/Library/Application Support/BinDiff/"]
        ConfigFile["bindiff.json"]
        LaunchAgent["LaunchAgent"]
    end
    
    subgraph "Installation Steps"
        InstallFiles["Install Files"]
        CreateSymlinks["Create Command-line Symlinks"]
        ConfigureBindiff["Configure bindiff.json"]
        DetectIDA["Auto-detect IDA Pro"]
        SetupLaunchAgent["Setup Launch Agent"]
    end
    
    DMGFile --> PKGFile
    PKGFile --> InstallFiles
    InstallFiles --> Applications
    Applications --> AppBundle
    Applications --> Plugins
    Applications --> Extra
    InstallFiles --> LibrarySupport
    LibrarySupport --> ConfigFile
    InstallFiles --> LaunchAgent
    
    InstallFiles --> CreateSymlinks
    CreateSymlinks --> ConfigureBindiff
    ConfigureBindiff --> DetectIDA
    DetectIDA --> SetupLaunchAgent
```

Sources: [kokoro/dmg/build.sh:90-114](), [packaging/dmg/Scripts/postinstall:1-80]()

### macOS Package Specifics

The macOS packaging has several unique features:

1. Creates a Universal application bundle (Apple Silicon + Intel)
2. Uses a post-install script to set up symlinks and configuration
3. Automatically detects installed IDA Pro installations
4. Installs a LaunchAgent for per-user plugin setup on login
5. Code signing and notarization for security

The post-install script handles:
- Creating symlinks in `/usr/local/bin` for command-line tools
- Setting the installation location in the configuration file
- Auto-detecting IDA Pro and configuring the path
- Setting up the launch agent for plugin configuration

Sources: [packaging/dmg/Scripts/postinstall:28-77](), [kokoro/dmg/build.sh:113-157](), [kokoro/dmg/build.sh:174-190]()

## Build Systems

BinDiff uses a series of specialized build scripts for each platform to create the distribution packages.

### Build Process Flow

```mermaid
flowchart TD
    subgraph "Source and Dependencies"
        Source["BinDiff Source Code"]
        BundledJRE["JRE for Bundling"]
        BuildTools["Platform-specific Build Tools"]
    end
    
    subgraph "Build Scripts"
        WindowsBuild["Windows MSI Build\n(kokoro/msi/build.bat)"]
        LinuxBuild["Linux DEB Build\n(kokoro/deb/build.sh)"]
        MacOSBuild["macOS DMG/PKG Build\n(kokoro/dmg/build.sh)"]
    end
    
    subgraph "Artifacts"
        MSI["bindiff8.msi"]
        DEB["bindiff_8_amd64.deb"]
        DMG["BinDiff8.dmg"]
        PKG["bindiff.pkg"]
    end
    
    subgraph "Release Processing"
        CodeSign["Code Signing"]
        Notarize["Notarization (macOS only)"]
        Distribute["Distribution"]
    end
    
    Source --> WindowsBuild
    Source --> LinuxBuild
    Source --> MacOSBuild
    BundledJRE --> WindowsBuild
    BundledJRE --> LinuxBuild
    BundledJRE --> MacOSBuild
    BuildTools --> WindowsBuild
    BuildTools --> LinuxBuild
    BuildTools --> MacOSBuild
    
    WindowsBuild --> MSI
    LinuxBuild --> DEB
    MacOSBuild --> DMG
    MacOSBuild --> PKG
    
    MSI --> CodeSign
    DMG --> CodeSign
    PKG --> CodeSign
    DEB --> Distribute
    
    CodeSign --> Distribute
    CodeSign --> Notarize
    Notarize --> Distribute
```

Sources: [kokoro/msi/build.bat:1-128](), [kokoro/deb/build.sh:1-107](), [kokoro/dmg/build.sh:1-221]()

### Platform-Specific Build Details

#### Windows MSI Build

The Windows build process:
1. Uses the WiX toolset to generate an MSI installer
2. Builds a bundled JRE using `jlink` for minimal footprint
3. Automatically generates components for the JRE and Ghidra plugins
4. Supports code signing for release builds

Sources: [kokoro/msi/build.bat:69-79](), [kokoro/msi/build.bat:80-86](), [kokoro/msi/build.bat:87-109](), [kokoro/msi/build.bat:111-127]()

#### Linux Debian Build

The Linux build process:
1. Uses `debuild` to create a Debian package
2. Builds a bundled JRE using `jlink`
3. Automatically generates installation manifests
4. Strips and removes RPATH from binaries
5. Supports GPG signing for release builds

Sources: [kokoro/deb/build.sh:33-41](), [kokoro/deb/build.sh:42-49](), [kokoro/deb/build.sh:91-97](), [packaging/deb/bindiff/debian/rules:1-32]()

#### macOS DMG/PKG Build

The macOS build process:
1. Uses `jpackage` to create the initial application bundle
2. Modifies the bundle to support Universal Binaries (Intel/ARM)
3. Uses `pkgbuild` and `productbuild` to create the installer package
4. Creates a DMG disk image containing the installer
5. Handles code signing and notarization for release builds

Sources: [kokoro/dmg/build.sh:38-54](), [kokoro/dmg/build.sh:55-84](), [kokoro/dmg/build.sh:160-172](), [kokoro/dmg/build.sh:173-190](), [kokoro/dmg/build.sh:192-221]()

## Version Management

BinDiff uses version numbers across all packaging systems. The current version information is maintained in several files:

- Windows MSI: `packaging/msi/Setup.wxs` (lines 24-25)
- Debian: `packaging/deb/bindiff/debian/changelog` (line 1)
- Java UI: `java/ui/src/main/java/com/google/security/zynamics/bindiff/resources/Constants.java` (lines 23-25)
- Build scripts: `kokoro/*/build.*` (variable `bindiff_release`)

```mermaid
flowchart TD
    subgraph "Version Information Sources"
        MSIVersion["Windows MSI\nSetup.wxs"]
        DebianVersion["Debian Package\nchangelog"]
        JavaVersion["Java UI\nConstants.java"]
        BuildScripts["Build Scripts\nbindiff_release var"]
    end
    
    subgraph "Package Versioning"
        WindowsMSI["Windows MSI\nProduct/Package Version"]
        DebianPkg["Debian Package\nVersion"]
        MacOSPkg["macOS PKG/DMG\nVersion"]
        UIVersion["UI Version Display"]
    end
    
    MSIVersion --> WindowsMSI
    DebianVersion --> DebianPkg
    JavaVersion --> UIVersion
    BuildScripts --> WindowsMSI
    BuildScripts --> DebianPkg
    BuildScripts --> MacOSPkg
```

Sources: [packaging/msi/Setup.wxs:24-25](), [packaging/deb/bindiff/debian/changelog:1-7](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/resources/Constants.java:23-25](), [kokoro/dmg/build.sh:12-13](), [kokoro/deb/build.sh:12-13](), [kokoro/msi/build.bat:9-10]()

## Release vs. CI Builds

The packaging system distinguishes between release builds and continuous integration (CI) builds:

| Feature | Release Build | CI Build |
|---------|--------------|----------|
| Code Signing | Yes | No |
| Notarization (macOS) | Yes | No |
| Version Number | Official release version | Development version |
| Distribution | Public release | Internal testing |

The build scripts detect whether they are running in release mode and conditionally apply the appropriate steps. For example, in the macOS build script:

```bash
if [[ $1 == release ]]; then
  # Release build, code sign and notarize the artifacts
  echo "Code signing bundle artifacts..."
  # ... code signing commands ...
fi
```

Sources: [kokoro/dmg/build.sh:115-157](), [kokoro/msi/build.bat:39-41](), [kokoro/deb/build.sh:98-106]()

## Conclusion

BinDiff's packaging and distribution system provides platform-specific packages that follow each operating system's conventions while maintaining consistent functionality. The system handles platform-specific requirements like code signing, installation paths, and integration with system services. The build scripts automate the creation of these packages, supporting both development builds for testing and signed release builds for distribution.

---

# Page: Windows MSI Installer

# Windows MSI Installer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/ui/src/main/java/com/google/security/zynamics/bindiff/resources/Constants.java](java/ui/src/main/java/com/google/security/zynamics/bindiff/resources/Constants.java)
- [kokoro/macos/build.sh](kokoro/macos/build.sh)
- [kokoro/ubuntu/build.sh](kokoro/ubuntu/build.sh)
- [kokoro/ubuntu/dockerized_build.sh](kokoro/ubuntu/dockerized_build.sh)
- [kokoro/windows/build.bat](kokoro/windows/build.bat)
- [packaging/dmg/Scripts/postinstall](packaging/dmg/Scripts/postinstall)
- [packaging/msi/Jre.wxs](packaging/msi/Jre.wxs)
- [packaging/msi/Setup.wxs](packaging/msi/Setup.wxs)
- [packaging/msi/bindiff-windows-installer.sln](packaging/msi/bindiff-windows-installer.sln)
- [packaging/msi/bindiff-windows-installer.wixproj](packaging/msi/bindiff-windows-installer.wixproj)

</details>



## 1. Introduction

This document describes the Windows MSI installer for BinDiff, which is responsible for packaging and deploying the BinDiff application on Windows systems. It covers the structure, components, features, and behavior of the installer package.

For information about building BinDiff from source, see [Build System](#5) and [CMake Build System](#5.1). For information about other platform packages, see [Debian Package](#6.2) and [macOS DMG](#6.3).

## 2. Overview

The BinDiff Windows installer is built using the Windows Installer XML (WiX) toolset, which creates standard Microsoft Installer (MSI) packages. The installer provides a complete installation experience, including component selection, configuration setup, and integration with disassemblers like IDA Pro and Binary Ninja.

### 2.1 Architecture Overview

```mermaid
flowchart TD
    subgraph "WiX Project Elements"
        WixProject["bindiff-windows-installer.wixproj"]
        SetupWxs["Setup.wxs"]
        JreWxs["Jre.wxs"]
        ExtraGhidraWxs["Extra_Ghidra.wxs"]
    end

    subgraph "Build Process"
        BuildScript["Windows Build Script"]
        CMake["CMake Build"]
        WixCompile["WiX Compile/Link"]
        MSI["Final MSI Package<br>bindiff8.msi"]
    end

    subgraph "Installation Components"
        CoreComponents["Core Components<br>(bindiff.exe, plugins)"]
        JRE["Java Runtime<br>Environment"]
        Config["Configuration Files"]
        Plugins["Disassembler Plugins"]
        StartMenu["Start Menu Entries"]
        Fonts["Roboto Fonts"]
    end

    WixProject --> SetupWxs
    WixProject --> JreWxs
    WixProject --> ExtraGhidraWxs

    BuildScript --> CMake
    CMake --> WixCompile
    SetupWxs --> WixCompile
    JreWxs --> WixCompile
    ExtraGhidraWxs --> WixCompile
    WixCompile --> MSI

    MSI --> CoreComponents
    MSI --> JRE
    MSI --> Config
    MSI --> Plugins
    MSI --> StartMenu
    MSI --> Fonts
```

Sources: [packaging/msi/Setup.wxs:1-556](), [packaging/msi/bindiff-windows-installer.wixproj:1-61](), [packaging/msi/Jre.wxs:1-31]()

## 3. Installer Structure and Components

The Windows MSI installer is defined primarily in the `Setup.wxs` file, which specifies all components, features, directory structure, and installation behavior.

### 3.1 Product Information

The installer defines BinDiff as a product with specific metadata:

| Property | Value |
|----------|-------|
| Product Name | BinDiff |
| Version | 8.0.0 |
| Manufacturer | Google LLC |
| Platform | x64 |
| UpgradeCode | DFAC8553-6E4B-48b9-8D9D-8CC97D67F726 |

The UpgradeCode is a critical element that remains consistent across versions to enable automatic upgrades from previous installations.

Sources: [packaging/msi/Setup.wxs:19-33](), [java/ui/src/main/java/com/google/security/zynamics/bindiff/resources/Constants.java:23-25]()

### 3.2 Directory Structure

```mermaid
flowchart TD
    TARGETDIR["TARGETDIR<br>(SourceDir)"] --> ProgramFiles["ProgramFiles64Folder"]
    TARGETDIR --> ProgramMenu["ProgramMenuFolder"]
    TARGETDIR --> CommonAppData["CommonAppDataFolder"]
    TARGETDIR --> Fonts["FontsFolder"]
    
    ProgramFiles --> INSTALLDIR["INSTALLDIR<br>(BinDiff)"]
    
    INSTALLDIR --> BinDir["bin"]
    INSTALLDIR --> ExtraDir["Extra"]
    INSTALLDIR --> PluginsDir["Plugins"]
    INSTALLDIR --> JreDir["jre"]
    
    BinDir --> Executables["Executables<br>(bindiff.exe, etc.)"]
    
    ExtraDir --> ConfigDir["Config"]
    
    PluginsDir --> BinaryNinja["Binary Ninja"]
    PluginsDir --> IdaPro["IDA Pro"]
    
    ProgramMenu --> BinDiffMenu["BinDiff"]
    
    CommonAppData --> BinDiffData["BinDiff"]
    BinDiffData --> ConfigFile["bindiff.json"]
    
    Fonts --> RobotoFonts["Roboto & Roboto Mono Fonts"]
```

Sources: [packaging/msi/Setup.wxs:154-383]()

### 3.3 Components and Features

The installer organizes files into components that are grouped into features. Features can be selected or deselected during installation.

#### 3.3.1 Main Components

| Component ID | Description | Files |
|--------------|-------------|-------|
| BinDiff_License | License files | license.rtf |
| BinDiff_FontLicense | Font license | font-license.txt |
| BinDiff_Bin_BindiffEXE | Main executable | bindiff.exe |
| BinDiff_Bin_Bindiff_config_setupEXE | Configuration utility | bindiff_config_setup.exe |
| BinDiff_Bin_BindiffJAR | Java UI package | bindiff.jar |
| BinDiff_Bin_AddToSystemPath | Path environment variable | (Registry entry) |
| Ida_Plugins | IDA Pro plugins | bindiff8_ida.dll, bindiff8_ida64.dll, etc. |
| BinaryNinja_Plugins | Binary Ninja plugins | binexport12_binaryninja.dll |
| CommonAppData_BinDiff_Config | Global config file | bindiff.json |
| Fonts_Roboto & Fonts_RobotoMono | Font files | Various TTF files |

Sources: [packaging/msi/Setup.wxs:158-382]()

#### 3.3.2 Installer Features

```mermaid
flowchart TD
    AppRootFeature["AppRootFeature<br>(BinDiff)"] --> BinDiffJre["BinDiffJre<br>(Java Runtime)"]
    AppRootFeature --> BinDiffCmdLine["BinDiffCmdLine<br>(Command Line Tools)"]
    AppRootFeature --> AddToSystemPath["AddToSystemPath<br>(Environment Variable)"]
    AppRootFeature --> Roboto["Roboto<br>(Fonts)"]
    
    BinDiffJre --> JreComponents["Java Runtime Components"]
    BinDiffCmdLine --> CommandLineTools["bindiff.exe & binexport2dump.exe"]
    Roboto --> FontFiles["Roboto & RobotoMono TTF Files"]
```

Sources: [packaging/msi/Setup.wxs:404-463]()

## 4. Installation Behavior

### 4.1 Launch Conditions

The installer enforces several conditions before installation:

1. Requires a 64-bit Windows system
2. Requires administrative privileges
3. Shows a warning for Windows versions older than Windows 10 (build 18362)

Sources: [packaging/msi/Setup.wxs:46-85]()

### 4.2 Custom Actions

The installer performs several custom actions during installation:

| Custom Action | Purpose | Execution Timing |
|---------------|---------|------------------|
| RemoveCommonAppData | Removes existing empty directory or junction at %ProgramData%\BinDiff | After InitializeInstall |
| SetupConfigFile | Sets up the per-machine config file with correct paths | After InstallFiles |
| SetupPerUser | Installs disassembler plugins for the current user | After SetupConfigFile |

Additionally, the installer sets up a registry entry to run the per-user setup when users log in.

Sources: [packaging/msi/Setup.wxs:94-146]()

### 4.3 UI Flow and Dialogs

```mermaid
flowchart TD
    WelcomeDlg["Welcome Dialog"] --> CheckOS{Is OS<br>Supported?}
    
    CheckOS -->|Yes| LicenseDlg["License Agreement Dialog"]
    CheckOS -->|No| WarnDialog["Warn About Obsolete OS Dialog"]
    
    WarnDialog --> LicenseDlg
    
    LicenseDlg -->|Accept| CustomizeDlg["Customize Dialog<br>(Feature Selection)"]
    CustomizeDlg --> VerifyReadyDlg["Verify Ready Dialog"]
    
    VerifyReadyDlg -->|Install| ProgressDlg["Progress Dialog"]
    ProgressDlg --> ExitDlg["Exit Dialog"]
```

The installer includes a custom warning dialog for unsupported Windows versions that allows the user to proceed with installation despite the warning.

Sources: [packaging/msi/Setup.wxs:480-552]()

## 5. Configuration Setup

During installation, the installer performs configuration setup to ensure BinDiff works correctly:

1. Sets the correct installation directory in the configuration file
2. Configures the path to the Java binary for the UI
3. Sets up a system-wide PATH environment variable entry (if selected)
4. Installs disassembler plugins for the current user
5. Creates a registry entry to run the per-user setup on each user login

Sources: [packaging/msi/Setup.wxs:106-132](), [packaging/msi/Setup.wxs:219-228]()

## 6. Build Process

The Windows MSI installer is built as part of the BinDiff build process using the WiX toolset. The build process is coordinated by CMake and executed in the Windows build environment.

```mermaid
flowchart TD
    CMakeBuild["CMake Build System"] --> BinDiffBuild["Build BinDiff Components"]
    BinDiffBuild --> CreateSourceDir["Create SourceDir Structure"]
    CreateSourceDir --> WixBuild["WiX Build Process"]
    WixBuild --> CompileWxs["Compile WXS Files"]
    CompileWxs --> LinkMsi["Link and Create MSI"]
    LinkMsi --> FinalMsi["Final bindiff8.msi Package"]
```

### 6.1 WiX Project Structure

The WiX project consists of several files:

| File | Purpose |
|------|---------|
| bindiff-windows-installer.wixproj | MSBuild project file for the installer |
| bindiff-windows-installer.sln | Visual Studio solution file |
| Setup.wxs | Main WiX source file defining the installer |
| Jre.wxs | Defines Java Runtime components |
| Extra_Ghidra.wxs | Defines Ghidra plugin components |

Sources: [packaging/msi/bindiff-windows-installer.wixproj:1-61](), [packaging/msi/bindiff-windows-installer.sln:1-25](), [packaging/msi/Setup.wxs:1-557](), [packaging/msi/Jre.wxs:1-31]()

## 7. Integration with Build System

The Windows MSI installer build is integrated with the overall BinDiff build system. The build process is handled by the kokoro build scripts for Windows.

The build process:
1. Compiles all BinDiff components
2. Installs them to a temporary directory
3. Creates the directory structure required by the WiX installer
4. Builds the MSI package using the WiX toolset

Sources: [kokoro/windows/build.bat:1-44]()

## 8. Special Features and Handling

### 8.1 System Version Verification

The installer checks the Windows version to ensure compatibility:

1. Reads the CurrentMajorVersionNumber and CurrentBuildNumber from the registry
2. Sets a property (ObsoleteOSDetected) if an older, unsupported version is detected
3. Displays a warning dialog but allows installation to proceed

Sources: [packaging/msi/Setup.wxs:60-85](), [packaging/msi/Setup.wxs:514-518](), [packaging/msi/Setup.wxs:537-552]()

### 8.2 Visual Studio Runtime Merge Modules

The installer includes Visual Studio Runtime merge modules to ensure all required runtime libraries are installed:

```
<Merge Id="CRTx64" Language="0" SourceFile="$(var.ProjectDir)SourceDir\MergeModules\Microsoft_VC141_CRT_x64.msm" />
```

Sources: [packaging/msi/Setup.wxs:386-392]()

### 8.3 Startup Configuration

The installer sets up a registry entry to run the configuration utility for each user when they log in:

```
<RegistryValue Root="HKLM" Key="SOFTWARE\Microsoft\Windows\CurrentVersion\Run" Name="BinDiffPerUserSetup" Type="string" Value='"[#bindiff_config_setup.exe]" --per_user' KeyPath="yes" />
```

This ensures that each user gets their own customized setup for disassembler plugins.

Sources: [packaging/msi/Setup.wxs:200-205]()

---

# Page: Debian Package

# Debian Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kokoro/macos/build.sh](kokoro/macos/build.sh)
- [kokoro/ubuntu/build.sh](kokoro/ubuntu/build.sh)
- [kokoro/ubuntu/dockerized_build.sh](kokoro/ubuntu/dockerized_build.sh)
- [kokoro/windows/build.bat](kokoro/windows/build.bat)
- [packaging/deb/bindiff/debian/README](packaging/deb/bindiff/debian/README)
- [packaging/deb/bindiff/debian/bindiff.install](packaging/deb/bindiff/debian/bindiff.install)
- [packaging/deb/bindiff/debian/bindiff.lintian-overrides](packaging/deb/bindiff/debian/bindiff.lintian-overrides)
- [packaging/deb/bindiff/debian/bindiff.postinst](packaging/deb/bindiff/debian/bindiff.postinst)
- [packaging/deb/bindiff/debian/bindiff.postrm](packaging/deb/bindiff/debian/bindiff.postrm)
- [packaging/deb/bindiff/debian/changelog](packaging/deb/bindiff/debian/changelog)
- [packaging/deb/bindiff/debian/compat](packaging/deb/bindiff/debian/compat)
- [packaging/deb/bindiff/debian/control](packaging/deb/bindiff/debian/control)
- [packaging/deb/bindiff/debian/copyright](packaging/deb/bindiff/debian/copyright)
- [packaging/deb/bindiff/debian/rules](packaging/deb/bindiff/debian/rules)
- [packaging/deb/bindiff/debian/source/format](packaging/deb/bindiff/debian/source/format)
- [packaging/deb/bindiff/files/usr/share/applications/com-google-security-zynamics-bindiff-Launcher.desktop](packaging/deb/bindiff/files/usr/share/applications/com-google-security-zynamics-bindiff-Launcher.desktop)

</details>



This document describes the Debian package system for BinDiff, which provides the mechanism for distributing and installing BinDiff on Debian-based Linux systems (such as Ubuntu, Debian, and their derivatives). For information about other packaging systems, see [Windows MSI Installer](#6.1) and [macOS DMG](#6.3).

## Overview

The Debian package provides a standardized way to install, update, and remove BinDiff on Linux systems. It handles the installation of all required components, including the BinDiff engine, plugins for various disassemblers, configuration files, and desktop integration.

```mermaid
flowchart TB
    subgraph "BinDiff Debian Package"
        CONTROL["Package Metadata"]
        FILES["Files Structure"]
        SCRIPTS["Maintainer Scripts"]
        BUILD["Build Rules"]
    end

    subgraph "Package Metadata"
        CONTROL --> CONTROL_FILE["control"]
        CONTROL --> CHANGELOG["changelog"]
        CONTROL --> COPYRIGHT["copyright"]
        CONTROL --> COMPAT["compat"]
    end

    subgraph "Files Structure"
        FILES --> INSTALL["bindiff.install"]
        FILES --> OVERRIDES["lintian-overrides"]
    end

    subgraph "Maintainer Scripts"
        SCRIPTS --> POSTINST["postinst"]
        SCRIPTS --> POSTRM["postrm"]
    end

    subgraph "Build Rules"
        BUILD --> RULES["rules"]
        BUILD --> FORMAT["source/format"]
    end
```

Sources: [packaging/deb/bindiff/debian/control](), [packaging/deb/bindiff/debian/changelog](), [packaging/deb/bindiff/debian/copyright](), [packaging/deb/bindiff/debian/compat](), [packaging/deb/bindiff/debian/bindiff.install](), [packaging/deb/bindiff/debian/bindiff.lintian-overrides](), [packaging/deb/bindiff/debian/bindiff.postinst](), [packaging/deb/bindiff/debian/bindiff.postrm](), [packaging/deb/bindiff/debian/rules](), [packaging/deb/bindiff/debian/source/format]()

## Package Structure

The Debian package follows a standard structure with the following key components:

1. **Package Metadata**: Files that describe the package, its dependencies, and changelog
2. **Installation Rules**: Files that define what gets installed and where
3. **Maintainer Scripts**: Scripts that run during installation and removal
4. **Build Rules**: Instructions for building the package

### File Destinations and Structure

The package installs files into several locations in the filesystem:

```mermaid
flowchart LR
    DEB["BinDiff .deb Package"] --> OPT["/opt/bindiff/"]
    DEB --> ETC["/etc/opt/bindiff/"]
    DEB --> USR["/usr/"]

    subgraph "Core Components"
        OPT --> BIN["/bin/\n- bindiff\n- bindiff.jar\n- binexport2dump"]
        OPT --> LIBEXEC["/libexec/\n- bindiff_config_setup"]
        OPT --> PLUGINS["/plugins/\n- idapro/\n- binaryninja/"]
        OPT --> EXTRA["/extra/\n- config/\n- ghidra/"]
        OPT --> LICENSE["/LICENSE"]
    end

    subgraph "Configuration"
        ETC --> CONFIG["bindiff.json"]
    end

    subgraph "System Integration"
        USR --> DESKTOP["/share/applications/\n.desktop file"]
        USR --> ICONS["/share/icons/"]
        USR --> FONTS["/share/fonts/\ntruetype/robotomono/"]
        USR --> SYSTEMD["/lib/systemd/user/\nbindiff-plugins.service"]
    end
```

Sources: [packaging/deb/bindiff/debian/bindiff.install]()

### Package Files

The table below summarizes the key files in the Debian package source:

| File | Purpose |
|------|---------|
| `control` | Package metadata, dependencies, description |
| `changelog` | Version history and release notes |
| `copyright` | Copyright information |
| `bindiff.install` | File installation mapping |
| `bindiff.postinst` | Post-installation script |
| `bindiff.postrm` | Post-removal script |
| `rules` | Build rules for the package |
| `compat` | Debhelper compatibility level |
| `lintian-overrides` | Overrides for package linting warnings |

Sources: [packaging/deb/bindiff/debian/control](), [packaging/deb/bindiff/debian/changelog](), [packaging/deb/bindiff/debian/copyright](), [packaging/deb/bindiff/debian/bindiff.install](), [packaging/deb/bindiff/debian/bindiff.postinst](), [packaging/deb/bindiff/debian/bindiff.postrm](), [packaging/deb/bindiff/debian/rules](), [packaging/deb/bindiff/debian/compat](), [packaging/deb/bindiff/debian/bindiff.lintian-overrides]()

## Installation Process

The installation process is managed by the Debian package manager and a post-installation script that performs additional setup. The diagram below illustrates the installation workflow:

```mermaid
sequenceDiagram
    participant PM as "Package Manager"
    participant POSTINST as "postinst Script"
    participant XDG as "XDG System"
    participant SYSTEMD as "Systemd"
    participant CONFIG as "bindiff_config_setup"
    
    PM->>PM: Extract package files
    PM->>POSTINST: Run postinst script
    POSTINST->>XDG: Update desktop menu (xdg-desktop-menu)
    POSTINST->>CONFIG: Configure bindiff.json
    Note over CONFIG: Set installation directory
    Note over CONFIG: Set Java binary path
    POSTINST->>SYSTEMD: Enable bindiff-plugins.service
    POSTINST->>CONFIG: Run per-user setup for active users
    Note over CONFIG: Create symlinks to plugins
```

The post-installation script performs the following key actions:

1. Updates the desktop menu system with the BinDiff desktop entry
2. Configures the `bindiff.json` file with the installation location and Java binary path
3. Performs per-user setup for currently logged-in users
4. Enables the systemd service for plugin integration

Sources: [packaging/deb/bindiff/debian/bindiff.postinst:20-63]()

## Package Dependencies

The BinDiff Debian package has the following dependencies:

- `fonts-roboto`: Required for the UI
- `xdg-utils`: Required for desktop integration
- Additional dependencies determined by the binary requirements

These dependencies are specified in the `control` file:

```
Pre-Depends: debconf
Depends: fonts-roboto, xdg-utils, ${shlibs:Depends}, ${misc:Depends}
```

Sources: [packaging/deb/bindiff/debian/control:10-11]()

## Uninstallation Process

When the package is removed, the post-removal script cleans up the system:

```mermaid
sequenceDiagram
    participant PM as "Package Manager"
    participant POSTRM as "postrm Script"
    participant XDG as "XDG System"
    participant SYSTEMD as "Systemd"
    
    PM->>POSTRM: Run postrm script
    POSTRM->>XDG: Update desktop menu (xdg-desktop-menu)
    POSTRM->>SYSTEMD: Disable bindiff-plugins.service
    POSTRM->>SYSTEMD: Reload systemd daemon
    PM->>PM: Remove package files
```

The post-removal script handles:

1. Updating the desktop menu to remove BinDiff entries
2. Disabling the systemd service for plugins
3. Reloading the systemd daemon

Sources: [packaging/deb/bindiff/debian/bindiff.postrm:22-30]()

## Build Process

The build process for the Debian package involves building the BinDiff binaries and then packaging them:

```mermaid
flowchart TB
    BUILD["Build Process"] --> CMAKE["CMake Build"]
    CMAKE --> INSTALL["Install Artifacts"]
    INSTALL --> PACKAGE["Create Debian Package"]
    
    subgraph "CMake Build"
        CMAKE_CONFIG["Configure CMake"] --> CMAKE_BUILD["Build BinDiff"]
        CMAKE_BUILD --> CMAKE_TEST["Run Tests"]
    end
    
    subgraph "Install Artifacts"
        INSTALL_BIN["Install Binaries"] --> INSTALL_STRIP["Strip Binaries"]
    end
    
    subgraph "Debian Package"
        DEB_PREP["Prepare Package Files"] --> DEB_BUILD["Build Package"]
        DEB_BUILD --> DEB_LINT["Lintian Check"]
    end
```

The build process involves several steps:

1. **CMake Build**: Building the BinDiff binaries using CMake
2. **Testing**: Running tests to ensure correctness
3. **Installation**: Installing binaries and stripping debug symbols
4. **Packaging**: Creating the Debian package

For Ubuntu/Debian builds, the process is executed inside a Docker container to ensure a consistent build environment.

Sources: [kokoro/ubuntu/build.sh](), [kokoro/ubuntu/dockerized_build.sh]()

## Package Components

The Debian package includes the following key components:

### Executables and Libraries

- `bindiff`: The main BinDiff command-line tool
- `bindiff.jar`: The Java-based BinDiff UI
- `binexport2dump`: Tool for inspecting BinExport files
- `bindiff_config_setup`: Configuration utility
- Plugin libraries for various disassemblers

### Disassembler Plugins

The package includes plugins for different disassemblers:

| Disassembler | Plugin Files |
|--------------|--------------|
| IDA Pro | `bindiff8_ida.so`, `bindiff8_ida64.so`, `binexport12_ida.so`, `binexport12_ida64.so` |
| Binary Ninja | `binexport12_binaryninja.so` |
| Ghidra | Documentation in `README` |

Sources: [packaging/deb/bindiff/debian/bindiff.install:9-14]()

### Desktop Integration

The package provides integration with the desktop environment:

- Desktop entry file for launching BinDiff
- Icon for the application
- Roboto Mono fonts for the UI

Sources: [packaging/deb/bindiff/files/usr/share/applications/com-google-security-zynamics-bindiff-Launcher.desktop]()

### Systemd Integration

A systemd user service is included to manage BinDiff plugins:

- `bindiff-plugins.service`: Ensures plugins are correctly configured for the user

This service is enabled during installation and disabled during removal.

Sources: [packaging/deb/bindiff/debian/bindiff.install:16](), [packaging/deb/bindiff/debian/bindiff.postinst:49-52](), [packaging/deb/bindiff/debian/bindiff.postrm:26-30]()

## Lintian Overrides

The package includes several Lintian overrides to suppress warnings that are intentional in the BinDiff package design:

- Using `/opt` hierarchy for commercial package
- Static linking for compatibility across distributions
- License agreement handling
- Documentation provided via website instead of man pages

Sources: [packaging/deb/bindiff/debian/bindiff.lintian-overrides]()

## Version History

The package changelog provides a history of BinDiff versions and their changes:

| Version | Release Date | Key Changes |
|---------|--------------|-------------|
| 8 | Jul 14, 2023 | Open source release |
| 7 | Apr 12, 2021 | Various improvements |
| 6 | Dec 06, 2019 | Bug fixes, Ghidra exporter, unified configuration |
| 5 | Jan 11, 2019 | Port to IDA Pro 7, 64-bit builds |
| 4.3.0 | Jul 11, 2017 | Speed improvements, BinExport2 format, macOS support |

Sources: [packaging/deb/bindiff/debian/changelog]()

---

# Page: macOS DMG

# macOS DMG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kokoro/deb/build.sh](kokoro/deb/build.sh)
- [kokoro/dmg/build.sh](kokoro/dmg/build.sh)
- [kokoro/docker/debian10_java11/Dockerfile](kokoro/docker/debian10_java11/Dockerfile)
- [kokoro/java/build.sh](kokoro/java/build.sh)
- [kokoro/java/dockerized_build.sh](kokoro/java/dockerized_build.sh)
- [kokoro/macos/build.sh](kokoro/macos/build.sh)
- [kokoro/msi/build.bat](kokoro/msi/build.bat)
- [kokoro/ubuntu/build.sh](kokoro/ubuntu/build.sh)
- [kokoro/ubuntu/dockerized_build.sh](kokoro/ubuntu/dockerized_build.sh)
- [kokoro/windows/build.bat](kokoro/windows/build.bat)

</details>



This page documents the macOS DMG (Disk Image) packaging process for BinDiff. It covers how BinDiff is built, packaged, and distributed for macOS systems, including both Intel (x86_64) and Apple Silicon (arm64) architectures.

For information about Windows packaging, see [Windows MSI Installer](#6.1). For Linux packaging, see [Debian Package](#6.2).

## Overview of the macOS Packaging Process

The BinDiff macOS packaging process creates a signed and notarized disk image (.dmg) file containing an installer package (.pkg) that deploys BinDiff and related components to macOS systems. The DMG package supports both Intel-based Macs and Apple Silicon Macs through a universal binary approach.

```mermaid
flowchart TD
    subgraph "macOS Build Process"
        direction TB
        Build["Build BinDiff<br>(kokoro/macos/build.sh)"] --> Sign["Code Sign Binaries"]
        Sign --> Package["Create Package<br>(kokoro/dmg/build.sh)"]
        Package --> Notarize["Notarize App Bundle"]
        Notarize --> CreatePKG["Create PKG Installer"]
        CreatePKG --> SignPKG["Sign Installer"]
        SignPKG --> NotarizePKG["Notarize Installer"]
        NotarizePKG --> CreateDMG["Create DMG Image"]
        CreateDMG --> SignDMG["Sign DMG"]
    end
```

Sources: [kokoro/macos/build.sh:60-72](), [kokoro/dmg/build.sh:114-157](), [kokoro/dmg/build.sh:159-190](), [kokoro/dmg/build.sh:192-220]()

## Build Configuration

The macOS build system creates a universal binary that runs natively on both Intel (x86_64) and Apple Silicon (arm64) Macs. This is accomplished through specific CMake configuration options.

```mermaid
flowchart LR
    subgraph "macOS Build Configuration"
        CMake["CMake Build Configuration"] --> UniversalBinary["Universal Binary<br>(-DCMAKE_OSX_ARCHITECTURES=arm64;x86_64)"]
        CMake --> Dependencies["External Dependencies<br>(FETCHCONTENT_SOURCE_DIR_*)"]
        CMake --> BuildType["Release Build<br>(-DCMAKE_BUILD_TYPE=Release)"]
    end
```

Sources: [kokoro/macos/build.sh:41-53]()

The build process uses CMake with specific configuration parameters to create universal binaries:

- The `-DCMAKE_OSX_ARCHITECTURES=arm64;x86_64` flag specifies that binaries should be built for both architectures.
- Dependencies are sourced from specified directories rather than being downloaded during the build process.

## DMG Package Structure

The macOS DMG contains an installer package and is structured to follow Apple's packaging guidelines. Here's the overall structure of the DMG package and the installed components:

```mermaid
flowchart TD
    subgraph "DMG Structure"
        DMGImage["BinDiff{version}.dmg"] --> InstallerPKG["Install BinDiff.pkg"]
        InstallerPKG --> AppDir["Applications/BinDiff/"]
    end

    subgraph "Application Structure"
        AppDir --> BinDiffApp["BinDiff.app<br>(Java UI Bundle)"]
        AppDir --> ExtraDirs["Extra/<br>(Configuration & Ghidra)"]
        AppDir --> PluginDirs["Plugins/<br>(IDA Pro & Binary Ninja)"]
        
        BinDiffApp --> UniversalLauncher["MacOS/BinDiff<br>(Universal Launcher)"]
        UniversalLauncher --> ARM64Launcher["MacOS/BinDiff-arm64"]
        UniversalLauncher --> X64Launcher["MacOS/BinDiff-x86_64"]
        
        BinDiffApp --> Runtimes["Contents/"]
        Runtimes --> ARM64Runtime["runtime-arm64"]
        Runtimes --> X64Runtime["runtime-x86_64"]
        
        BinDiffApp --> BinDir["MacOS/bin/"]
        BinDir --> CLITools["bindiff<br>bindiff_config_setup<br>binexport2dump"]
    end
```

Sources: [kokoro/dmg/build.sh:16-18](), [kokoro/dmg/build.sh:38-85](), [kokoro/dmg/build.sh:86-113]()

## Universal App Bundle Creation

BinDiff supports both Intel and Apple Silicon Macs through a universal application bundle. This section describes how the universal app is created.

### Initial App Bundle Generation

The Java UI app bundle is initially created using `jpackage` for x86_64 architecture:

```mermaid
flowchart TD
    subgraph "Universal App Bundle Creation"
        JPackage["jpackage<br>(Create x86_64 app bundle)"] --> RenameComponents["Rename x86_64 components"]
        RenameComponents --> InstallFirstStage["Install universal launcher"]
        InstallFirstStage --> AddARM64["Add arm64 components"]
        AddARM64 --> ArchSpecificConfigs["Add architecture-specific configs"]
    end
```

Sources: [kokoro/dmg/build.sh:38-54](), [kokoro/dmg/build.sh:55-83]()

The Java app bundle is created with specific configurations:
- Version information
- Copyright notices
- Module inclusion for Java runtime
- App icon and metadata

After creating the initial x86_64 bundle, the process:
1. Renames the original x86_64 launcher and runtime directory
2. Installs a universal first-stage launcher that detects the architecture
3. Adds ARM64-specific components
4. Copies architecture-specific configuration files

## Code Signing and Notarization

For release builds, BinDiff components are code signed and notarized to meet Apple's security requirements.

```mermaid
flowchart TD
    subgraph "Code Signing & Notarization Process"
        SignNativeLibs["Code Sign Native Libraries<br>(codesign)"] --> SignBundle["Code Sign App Bundle<br>(codesign --deep)"]
        SignBundle --> NotarizeBundle["Notarize App Bundle<br>(notarize tool)"]
        NotarizeBundle --> StapleBundle["Staple App Bundle<br>(stapler)"]
        StapleBundle --> SignPKG["Sign Installer Package<br>(productsign)"]
        SignPKG --> NotarizePKG["Notarize Installer<br>(notarize tool)"]
        NotarizePKG --> StaplePKG["Staple Installer<br>(stapler)"]
        StaplePKG --> SignDMG["Sign DMG Image<br>(codesign)"]
    end
```

Sources: [kokoro/dmg/build.sh:115-156](), [kokoro/dmg/build.sh:174-189](), [kokoro/dmg/build.sh:213-220]()

The code signing and notarization process includes:

1. Signing native libraries within the bundle/JAR
2. Signing the application bundle with a deep signature
3. Notarizing the app bundle with Apple's service
4. Creating and signing the installer package
5. Notarizing the installer package
6. Creating and signing the DMG disk image

All signing is done with a "Developer ID Application" certificate from Apple.

## Installer Package Creation

The installer package (.pkg) is created using Apple's packaging tools and distributed within the DMG.

```mermaid
flowchart TD
    subgraph "Installer Package Creation"
        PrepareComponents["Prepare Package Components"] --> BuildPKG["Build Component Package<br>(pkgbuild)"]
        BuildPKG --> BuildProductPKG["Build Product Package<br>(productbuild)"]
        BuildProductPKG --> SignPKG["Sign Package<br>(productsign)"]
    end
```

Sources: [kokoro/dmg/build.sh:160-172](), [kokoro/dmg/build.sh:174-183]()

The installer package is created in two stages:
1. Component package building with `pkgbuild`
2. Product package building with `productbuild`

The installer includes scripts for installation and configuration, and properly installs BinDiff components into the macOS file system.

## DMG Creation Process

The final DMG (disk image) is created using a template and Apple's disk image tools.

```mermaid
flowchart TD
    subgraph "DMG Creation Process"
        ExtractTemplate["Extract DMG Template"] --> AttachDMG["Attach DMG Image<br>(hdiutil attach)"]
        AttachDMG --> CopyFiles["Copy Files to Image"]
        CopyFiles --> SetIcon["Set Volume Icon"]
        SetIcon --> DetachDMG["Detach DMG<br>(hdiutil detach)"]
        DetachDMG --> ConvertDMG["Convert DMG<br>(hdiutil convert)"]
        ConvertDMG --> SignDMG["Sign DMG<br>(codesign)"]
    end
```

Sources: [kokoro/dmg/build.sh:192-220]()

The DMG creation process uses a pre-existing template DMG file that is extracted and modified. The PKG installer and other files are copied into the mounted disk image, and then the image is detached, compressed, and signed.

## Key Files and Components

| Component | Description | Path |
|-----------|-------------|------|
| Build Script | Builds BinDiff binaries for macOS | kokoro/macos/build.sh |
| DMG Packaging Script | Creates the DMG package | kokoro/dmg/build.sh |
| Universal Launcher | Detects architecture and launches appropriate executable | bindiff_launcher_macos |
| App Bundle | Java UI application bundle | BinDiff.app |
| Installer Package | macOS installer package | bindiff.pkg |
| Final Disk Image | Distributable disk image | BinDiff{version}.dmg |

Sources: [kokoro/macos/build.sh](), [kokoro/dmg/build.sh]()

## Relationship to Other Build Systems

The macOS DMG packaging is part of BinDiff's comprehensive build and packaging system, which also includes packages for Windows and Linux platforms.

```mermaid
flowchart LR
    subgraph "BinDiff Packaging Systems"
        CMakeBuild["CMake Build System"] --> MacBuild["macOS Build<br>(kokoro/macos/build.sh)"]
        CMakeBuild --> WinBuild["Windows Build<br>(kokoro/windows/build.bat)"]
        CMakeBuild --> LinuxBuild["Linux Build<br>(kokoro/ubuntu/build.sh)"]
        
        MacBuild --> DMGPackage["macOS DMG<br>(kokoro/dmg/build.sh)"]
        WinBuild --> MSIPackage["Windows MSI<br>(kokoro/msi/build.bat)"]
        LinuxBuild --> DEBPackage["Debian Package<br>(kokoro/deb/build.sh)"]
    end
```

Sources: [kokoro/macos/build.sh](), [kokoro/windows/build.bat](), [kokoro/ubuntu/build.sh](), [kokoro/dmg/build.sh](), [kokoro/msi/build.bat](), [kokoro/deb/build.sh]()

The packaging systems share common approaches but are tailored to each platform's specific requirements. All packaging systems start with the same CMake-based build system.