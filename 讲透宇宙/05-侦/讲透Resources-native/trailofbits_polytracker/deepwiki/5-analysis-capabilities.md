<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/polytracker · page 5 Analysis Capabilities · fetched 2026-11-16 -->

# Analysis Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [polytracker/cache.py](polytracker/cache.py)
- [polytracker/cfg.py](polytracker/cfg.py)
- [polytracker/datalog.py](polytracker/datalog.py)
- [polytracker/diffing.py](polytracker/diffing.py)
- [polytracker/grammars.py](polytracker/grammars.py)
- [polytracker/graphs.py](polytracker/graphs.py)
- [polytracker/parsing.py](polytracker/parsing.py)
- [polytracker/polytracker.py](polytracker/polytracker.py)
- [polytracker/taint_forest.py](polytracker/taint_forest.py)
- [polytracker/tracing.py](polytracker/tracing.py)
- [polytracker/visualizations.py](polytracker/visualizations.py)
- [tests/test_cache.py](tests/test_cache.py)

</details>



This document provides a comprehensive overview of PolyTracker's analysis features and capabilities. It covers the core analysis workflow, key data structures, and the types of analysis results that can be generated from instrumented program traces.

For specific implementation details of each analysis type, see: [Grammar Extraction](#5.1), [Taint Forest Analysis](#5.2), [Input/Output Mapping](#5.3), [Cavity Detection](#5.4), and [Visualizations and Reports](#5.5).

## Analysis Workflow Overview

PolyTracker's analysis capabilities operate on TDAG (Taint Directed Acyclic Graph) files produced during instrumented program execution. The analysis pipeline transforms low-level trace data into high-level insights about program behavior and input processing.

**Core Analysis Pipeline**
```mermaid
graph TB
    subgraph "Input Data"
        TDAG["TDAG File"]
        INPUT["Input Files"]
    end
    
    subgraph "Core Data Structures"
        TRACE["ProgramTrace"]
        FUNCTIONS["Function Objects"]
        EVENTS["TraceEvent Objects"]
        TAINTS["Taints Collection"]
    end
    
    subgraph "Analysis Engines"
        GRAMMAR["Grammar Extraction"]
        FOREST["TaintForest Analysis"] 
        PARSING["Parse Tree Generation"]
        DIFF["Trace Diffing"]
        VIZ["Visualizations"]
    end
    
    subgraph "Analysis Results"
        PRODUCTIONS["Grammar Productions"]
        TREES["Parse Trees"]
        GRAPHS["Taint Graphs"]
        MAPPINGS["Input/Output Mappings"]
        REPORTS["Analysis Reports"]
    end
    
    TDAG --> TRACE
    INPUT --> TRACE
    TRACE --> FUNCTIONS
    TRACE --> EVENTS
    TRACE --> TAINTS
    
    FUNCTIONS --> GRAMMAR
    EVENTS --> GRAMMAR
    TAINTS --> FOREST
    TRACE --> PARSING
    TRACE --> DIFF
    TRACE --> VIZ
    
    GRAMMAR --> PRODUCTIONS
    PARSING --> TREES
    FOREST --> GRAPHS
    TAINTS --> MAPPINGS
    DIFF --> REPORTS
    VIZ --> REPORTS
```

Sources: [polytracker/tracing.py:1-1000](), [polytracker/grammars.py:1-100](), [polytracker/taint_forest.py:1-100]()

## Key Data Structures

PolyTracker's analysis capabilities are built around several core data structures that represent different aspects of program execution and taint propagation.

**Core Analysis Data Structures**
```mermaid
graph TB
    subgraph "Trace Representation"
        ProgramTrace["ProgramTrace"]
        Function["Function"]
        BasicBlock["BasicBlock"]
        TraceEvent["TraceEvent"]
    end
    
    subgraph "Taint Analysis"
        Taints["Taints"]
        TaintedRegion["TaintedRegion"]
        ByteOffset["ByteOffset"]
        TaintForest["TaintForest"]
        TaintForestNode["TaintForestNode"]
    end
    
    subgraph "Grammar Analysis"
        Grammar["Grammar"]
        Production["Production"]
        Rule["Rule"]
        Terminal["Terminal"]
    end
    
    subgraph "Parse Trees"
        ParseTree["ParseTree"]
        ImmutableParseTree["ImmutableParseTree"]
        MutableParseTree["MutableParseTree"]
    end
    
    ProgramTrace --> Function
    Function --> BasicBlock
    BasicBlock --> TraceEvent
    TraceEvent --> Taints
    
    Taints --> TaintedRegion
    TaintedRegion --> ByteOffset
    
    TaintForest --> TaintForestNode
    
    Grammar --> Production
    Production --> Rule
    Rule --> Terminal
    
    ParseTree --> ImmutableParseTree
    ImmutableParseTree --> MutableParseTree
    
    ProgramTrace -.-> Grammar
    TraceEvent -.-> TaintForest
    Grammar -.-> ParseTree
```

Sources: [polytracker/tracing.py:371-610](), [polytracker/grammars.py:54-390](), [polytracker/parsing.py:29-181](), [polytracker/taint_forest.py:11-85]()

## Core Analysis Capabilities

### Grammar Extraction

The `Grammar` class in [polytracker/grammars.py:982-1100]() provides the core grammar extraction functionality. The `trace_to_grammar` function analyzes program traces to automatically extract context-free grammars that describe input structure.

Key components:
- `Production`: Represents grammar productions with rules
- `Rule`: Represents individual grammar rules 
- `Terminal`: Represents terminal symbols from input
- `EarleyParser`: Implements Earley parsing algorithm for extracted grammars

The grammar extraction process analyzes function call patterns and taint propagation to infer how input bytes are structured and parsed by the target program.

### Taint Forest Analysis

The `TaintForest` and `TaintForestNode` classes in [polytracker/taint_forest.py:51-85]() provide analysis of taint label propagation through program execution. This reveals how input bytes flow through computations and influence program state.

Key capabilities:
- Track parent-child relationships between taint labels
- Identify canonical vs. derived taint labels
- Generate directed acyclic graphs of taint dependencies
- Export taint forests to GraphViz format

### Input/Output Mapping

The `Taints` and `TaintedRegion` classes in [polytracker/tracing.py:215-370]() enable mapping between input byte ranges and their effects on program execution. This analysis reveals which input bytes influence which parts of program behavior.

Features include:
- Contiguous region identification from individual byte offsets
- Source-aware taint tracking for multiple input files
- Diff operations between different taint sets
- Search capabilities for specific byte sequences

### Parse Tree Generation

The parsing module in [polytracker/parsing.py:255-606]() provides functionality to convert program traces into parse trees that represent the hierarchical structure of input processing.

Key functions:
- `trace_to_tree`: Converts traces to parse trees
- `trace_to_non_generalized_tree`: Generates specialized parse trees with byte range information
- Tree verification and simplification algorithms

## Analysis Result Types

| Analysis Type | Primary Classes | Key Outputs |
|---------------|----------------|-------------|
| Grammar Extraction | `Grammar`, `Production`, `Rule` | Context-free grammars, production rules |
| Taint Forests | `TaintForest`, `TaintForestNode` | Taint dependency graphs, DOT files |
| Parse Trees | `ParseTree`, `NonGeneralizedParseTree` | Hierarchical input structure |
| Input/Output Mapping | `Taints`, `TaintedRegion` | Byte range mappings, provenance info |
| Trace Diffing | `TraceDiff`, `ControlFlowDiff` | Differential analysis reports |
| Visualizations | Image objects | Timeline animations, diff visualizations |

### Datalog Export

The datalog module in [polytracker/datalog.py:179-239]() provides functionality to export extracted grammars in Datalog format for use with logic programming tools and formal analysis frameworks.

### Control Flow Analysis

The CFG module in [polytracker/cfg.py:120-141]() provides control flow graph analysis capabilities, including dominator analysis and function call relationship tracking.

Sources: [polytracker/grammars.py:982-1100](), [polytracker/tracing.py:215-610](), [polytracker/parsing.py:255-606](), [polytracker/taint_forest.py:51-106](), [polytracker/diffing.py:121-459](), [polytracker/visualizations.py:10-70](), [polytracker/datalog.py:179-300](), [polytracker/cfg.py:120-141]()

---

