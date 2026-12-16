<!-- source: DeepWiki mcp.deepwiki.com · repo google/bindiff · page 1 Overview · fetched 2026-11-16 -->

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

