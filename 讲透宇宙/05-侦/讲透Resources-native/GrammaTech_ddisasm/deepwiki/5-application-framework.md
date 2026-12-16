<!-- source: DeepWiki mcp.deepwiki.com · repo GrammaTech/ddisasm · page 5 Application Framework · fetched 2026-11-16 -->

# Application Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Main.cpp](src/Main.cpp)
- [src/passes/FunctionInferencePass.cpp](src/passes/FunctionInferencePass.cpp)
- [src/passes/FunctionInferencePass.h](src/passes/FunctionInferencePass.h)
- [src/passes/NoReturnPass.cpp](src/passes/NoReturnPass.cpp)
- [src/passes/NoReturnPass.h](src/passes/NoReturnPass.h)
- [src/passes/SccPass.cpp](src/passes/SccPass.cpp)
- [src/tests/NoReturnPass.Test.cpp](src/tests/NoReturnPass.Test.cpp)
- [src/tests/SccPass.Test.cpp](src/tests/SccPass.Test.cpp)

</details>



The Application Framework encompasses ddisasm's main application architecture, including the entry point execution flow, analysis pipeline coordination, and the pass-based analysis system. This framework orchestrates the entire disassembly process from binary input to final output generation.

For information about the specific analysis algorithms and Souffle Datalog implementation, see [Analysis Engine](#3). For details about binary format processing and GTIRB representation, see [Binary Processing Pipeline](#4).

## Main Application Architecture

The application follows a pipeline-based architecture where the main entry point coordinates binary parsing, analysis execution, and output generation through a series of configurable analysis passes.

```mermaid
flowchart TD
    CLI["Command Line Interface<br/>main()"] --> PARSE["Binary Parsing<br/>GtirbBuilder::read()"]
    PARSE --> PIPELINE["AnalysisPipeline<br/>Setup & Configuration"]
    
    PIPELINE --> PASSES["Analysis Passes<br/>DisassemblyPass<br/>SccPass<br/>NoReturnPass<br/>FunctionInferencePass"]
    
    PASSES --> TRANSFORM["GTIRB Transformation<br/>AuxData Updates"]
    TRANSFORM --> OUTPUT["Output Generation<br/>GTIRB/JSON/Assembly"]
    
    CONFIG["Configuration<br/>--debug-dir<br/>--interpreter<br/>--hints<br/>--threads"] --> PIPELINE
    
    subgraph "Pass Execution"
        LOAD["loadImpl()"]
        ANALYZE["analyzeImpl()"]  
        TRANS["transformImpl()"]
        LOAD --> ANALYZE --> TRANS
    end
    
    PASSES --> LOAD
```

*Application Framework Main Flow*

The main application in [`src/Main.cpp`](src/Main.cpp:126-456)() orchestrates the entire process through distinct phases: command-line processing, binary parsing via `GtirbBuilder`, pipeline configuration, pass execution, and output generation.

**Sources:** `src/Main.cpp:126-456`, `src/AnalysisPipeline.h:48-59`

## Analysis Pipeline Architecture

The `AnalysisPipeline` class provides a framework for executing analysis passes in sequence, with support for debugging, profiling, and interpreter-based execution.

```mermaid
classDiagram
    class AnalysisPipeline {
        +push~T~()
        +addListener()
        +run(Context, Module)
        +setDatalogThreadCount()
        +setDatalogProfileDir()
        +configureDebugDir()
        +configureSouffleInterpreter()
        +loadHints()
        +enableSouffleOutputs()
    }
    
    class AnalysisPass {
        <<abstract>>
        +getName() string
        +hasLoad() bool
        +hasTransform() bool
        +load()
        +analyze() 
        +transform()
        #loadImpl()
        #analyzeImpl()
        #transformImpl()
    }
    
    class DatalogAnalysisPass {
        <<abstract>>
        #Program SouffleProgram*
        +getSourceFilename() string
    }
    
    class DisassemblyPass {
        +getName() "disassembly"
        +getSourceFilename() "main.dl"
    }
    
    class FunctionInferencePass {
        +getName() "function inference" 
        +getSourceFilename() "function_inference.dl"
    }
    
    class NoReturnPass {
        +getName() "no return analysis"
        +getSourceFilename() "no_return_analysis.dl"
    }
    
    class SccPass {
        +getName() "scc analysis"
        -Sccs map~UUID, size_t~
    }
    
    AnalysisPipeline --> AnalysisPass : manages
    AnalysisPass <|-- DatalogAnalysisPass
    AnalysisPass <|-- SccPass
    DatalogAnalysisPass <|-- DisassemblyPass
    DatalogAnalysisPass <|-- FunctionInferencePass  
    DatalogAnalysisPass <|-- NoReturnPass
```

*Analysis Pass Class Hierarchy*

The pipeline executes passes in registration order, with each pass implementing a three-phase execution model: load data from GTIRB, analyze using Souffle or other algorithms, and transform the GTIRB representation with results.

**Sources:** `src/passes/FunctionInferencePass.h:30-61`, `src/passes/NoReturnPass.h:30-61`, `src/passes/SccPass.cpp:49-97`

## Pass Execution Model

Analysis passes follow a standardized execution pattern with three distinct phases, allowing for modular and composable analysis components.

| Phase | Method | Purpose | GTIRB Access |
|-------|--------|---------|--------------|
| Load | `loadImpl()` | Extract data from GTIRB into analysis format | Read-only |
| Analyze | `analyzeImpl()` | Perform analysis computations | No access |
| Transform | `transformImpl()` | Apply results back to GTIRB | Read-write |

```mermaid
sequenceDiagram
    participant Pipeline as "AnalysisPipeline"
    participant Pass as "AnalysisPass"
    participant Module as "gtirb::Module"
    participant Program as "SouffleProgram"
    
    Pipeline->>Pass: load(Context, Module)
    Pass->>Module: Read GTIRB data
    Pass->>Program: Load facts into Souffle
    
    Pipeline->>Pass: analyze(Module)  
    Pass->>Program: Execute Datalog rules
    Pass->>Pass: Process results
    
    Pipeline->>Pass: transform(Context, Module)
    Pass->>Module: Update AuxData tables
    Pass->>Module: Modify CFG/symbols
```

*Pass Execution Sequence*

This pattern ensures clean separation between data extraction, computation, and result integration, enabling passes to be developed and tested independently.

**Sources:** `src/passes/FunctionInferencePass.cpp:144-170`, `src/passes/NoReturnPass.cpp:57-70`, `src/passes/SccPass.cpp:49-97`

## Core Analysis Passes

The framework includes several built-in analysis passes that perform different aspects of binary analysis, from basic disassembly to high-level function boundary inference.

```mermaid
flowchart LR
    subgraph "Required Passes"
        DISASM["DisassemblyPass<br/>Code inference<br/>Symbolization<br/>CFG construction"]
    end
    
    subgraph "Optional Function Analysis"
        SCC["SccPass<br/>Strongly connected<br/>components"]
        NORET["NoReturnPass<br/>Remove fallthrough<br/>from no-return calls"]
        FUNC["FunctionInferencePass<br/>Refine function<br/>boundaries"]
        
        SCC --> NORET --> FUNC
    end
    
    DISASM --> SCC
    
    SKIP["--skip-function-analysis<br/>Command line flag"] -.-> SCC
    SKIP -.-> NORET  
    SKIP -.-> FUNC
```

*Analysis Pass Dependencies*

The `DisassemblyPass` is always executed and performs the core disassembly work. The function analysis passes are optional and can be skipped via the `--skip-function-analysis` flag in [`src/Main.cpp:281-286`](src/Main.cpp:281-286)().

**Sources:** `src/Main.cpp:276-286`, `src/passes/DisassemblyPass.h:55`, `src/passes/FunctionInferencePass.h:30-32`, `src/passes/NoReturnPass.h:30-33`

## Pass Implementation Details

### FunctionInferencePass

The `FunctionInferencePass` refines function boundaries by analyzing Souffle results and creating appropriate GTIRB function representations with proper symbol mappings.

Key operations in [`src/passes/FunctionInferencePass.cpp:35-142`](src/passes/FunctionInferencePass.cpp:35-142)():
- Processes `function_entry_final` relation to identify function entry points
- Creates UUID mappings between functions and entry blocks
- Generates synthetic labels for functions without existing symbols
- Updates `FunctionEntries`, `FunctionBlocks`, and `FunctionNames` AuxData tables

### NoReturnPass

The `NoReturnPass` refines the control flow graph by removing fallthrough edges from blocks that call functions that never return.

Implementation in [`src/passes/NoReturnPass.cpp:30-55`](src/passes/NoReturnPass.cpp:30-55)():
- Analyzes `block_call_no_return` relation results
- Removes `EdgeType::Fallthrough` edges from identified no-return blocks
- Uses `boost::remove_edge_if` to filter the GTIRB CFG

### SccPass

The `SccPass` computes strongly connected components in the control flow graph, focusing on intraprocedural analysis by filtering out call and return edges.

Implementation in [`src/passes/SccPass.cpp:54-91`](src/passes/SccPass.cpp:54-91)():
- Applies `KeepIntraProcedural` edge filter to exclude calls/returns
- Uses Boost Graph Library's `strong_components` algorithm
- Stores results in `Sccs` AuxData table mapping UUIDs to component IDs

**Sources:** `src/passes/FunctionInferencePass.cpp:35-142`, `src/passes/NoReturnPass.cpp:30-55`, `src/passes/SccPass.cpp:33-91`

## Configuration and Extensibility

The pipeline supports extensive configuration for debugging, profiling, and custom analysis scenarios.

| Configuration | Purpose | Implementation |
|---------------|---------|----------------|
| `--debug-dir` | CSV output for debugging | [`src/Main.cpp:295-298`](src/Main.cpp:295-298)() |
| `--interpreter` | Use Souffle interpreter | [`src/Main.cpp:300-305`](src/Main.cpp:300-305)() |
| `--threads` | Datalog parallelism | [`src/Main.cpp:288`](src/Main.cpp:288)() |
| `--profile` | Souffle profiling | [`src/Main.cpp:289-293`](src/Main.cpp:289-293)() |
| `--hints` | User-provided hints | [`src/Main.cpp:309-312`](src/Main.cpp:309-312)() |
| `--with-souffle-relations` | Export Datalog facts | [`src/Main.cpp:314-317`](src/Main.cpp:314-317)() |

The framework's modular design allows for easy addition of new analysis passes by inheriting from `AnalysisPass` or `DatalogAnalysisPass` and implementing the three-phase execution pattern.

**Sources:** `src/Main.cpp:132-166`, `src/Main.cpp:288-317`

---

