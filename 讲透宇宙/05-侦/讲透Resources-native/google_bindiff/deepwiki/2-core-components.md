<!-- source: DeepWiki mcp.deepwiki.com · repo google/bindiff · page 2 Core Components · fetched 2026-11-16 -->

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

