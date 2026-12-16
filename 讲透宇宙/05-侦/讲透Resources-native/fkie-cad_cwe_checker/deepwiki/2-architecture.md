<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/cwe_checker · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.md](CHANGES.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [src/caller/Cargo.toml](src/caller/Cargo.toml)
- [src/caller/src/cfg_stats.rs](src/caller/src/cfg_stats.rs)
- [src/caller/src/main.rs](src/caller/src/main.rs)
- [src/config.json](src/config.json)
- [src/cwe_checker_lib/Cargo.toml](src/cwe_checker_lib/Cargo.toml)
- [src/cwe_checker_lib/src/analysis/interprocedural_fixpoint_generic.rs](src/cwe_checker_lib/src/analysis/interprocedural_fixpoint_generic.rs)
- [src/cwe_checker_lib/src/checkers.rs](src/cwe_checker_lib/src/checkers.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/mod.rs](src/cwe_checker_lib/src/checkers/cwe_119/mod.rs)
- [src/cwe_checker_lib/src/checkers/cwe_332.rs](src/cwe_checker_lib/src/checkers/cwe_332.rs)
- [src/cwe_checker_lib/src/checkers/cwe_337.rs](src/cwe_checker_lib/src/checkers/cwe_337.rs)
- [src/cwe_checker_lib/src/checkers/cwe_476.rs](src/cwe_checker_lib/src/checkers/cwe_476.rs)
- [src/cwe_checker_lib/src/checkers/cwe_78.rs](src/cwe_checker_lib/src/checkers/cwe_78.rs)
- [src/cwe_checker_lib/src/checkers/cwe_782.rs](src/cwe_checker_lib/src/checkers/cwe_782.rs)
- [src/cwe_checker_lib/src/ghidra_pcode/ir_passes/fn_start_blocks.rs](src/cwe_checker_lib/src/ghidra_pcode/ir_passes/fn_start_blocks.rs)
- [src/cwe_checker_lib/src/lib.rs](src/cwe_checker_lib/src/lib.rs)
- [src/cwe_checker_lib/src/pipeline/mod.rs](src/cwe_checker_lib/src/pipeline/mod.rs)
- [src/cwe_checker_lib/src/utils/debug.rs](src/cwe_checker_lib/src/utils/debug.rs)
- [src/cwe_checker_lib/src/utils/ghidra.rs](src/cwe_checker_lib/src/utils/ghidra.rs)
- [src/cwe_checker_lib/src/utils/mod.rs](src/cwe_checker_lib/src/utils/mod.rs)
- [src/installer/Cargo.toml](src/installer/Cargo.toml)
- [test/Cargo.toml](test/Cargo.toml)

</details>



This page describes the high-level architecture and analysis pipeline of the cwe_checker tool. It explains how the tool processes binary files, performs static analysis, and identifies potential vulnerabilities. For information about specific CWE checks, see [CWE Checkers](#3).

## Overview

The cwe_checker is a static analysis tool designed to detect Common Weakness Enumeration (CWE) vulnerabilities in binary executables without requiring source code. It follows a multi-stage pipeline architecture that processes binaries through disassembly, transformation, analysis, and vulnerability detection stages.

```mermaid
flowchart TD
    subgraph "Input"
        Binary["Binary File"]
    end
    
    subgraph "Disassembly Phase"
        Ghidra["Ghidra Disassembler"]
        PcodeExtract["P-Code Extraction"]
    end
    
    subgraph "IR Phase"
        IRGen["IR Generation"]
        IROptimize["IR Optimization"]
    end
    
    subgraph "Analysis Phase"
        CFG["Control Flow Graph"]
        CallGraph["Call Graph"]
        PI["Pointer Inference"]
        FuncSig["Function Signatures"]
        StringAbs["String Abstraction"]
    end
    
    subgraph "Check Phase"
        CWECheckers["CWE-specific Checkers"]
    end
    
    subgraph "Output Phase"
        CLI["CLI Output"]
        JSON["JSON Output"]
        Plugins["Tool Integrations"]
    end
    
    Binary --> Ghidra
    Ghidra --> PcodeExtract
    PcodeExtract --> IRGen
    IRGen --> IROptimize
    IROptimize --> CFG
    IROptimize --> CallGraph
    CFG --> PI
    CallGraph --> FuncSig
    PI --> StringAbs
    PI --> CWECheckers
    FuncSig --> CWECheckers
    StringAbs --> CWECheckers
    CWECheckers --> CLI
    CWECheckers --> JSON
    CWECheckers --> Plugins
```

Sources: [README.md:11-21](), [README.md:142-146](), [src/cwe_checker_lib/src/lib.rs:1-16]()

## Execution Pipeline

The cwe_checker processes binaries through several key stages, transforming the input from machine code to a custom intermediate representation, then performing analyses and vulnerability checks.

```mermaid
flowchart LR
    Binary["Binary Input"] --> Ghidra["Ghidra Analysis"]
    Ghidra --> PCode["P-Code Extraction"]
    PCode --> IRTerm["IR Term Construction"]
    IRTerm --> OptimizationPasses
    
    subgraph OptimizationPasses["IR Optimization Passes"]
        DeadBlock["Dead Block Elimination"]
        ExprProp["Expression Propagation"]
        TrivialExpr["Trivial Expression Substitution"]
        DeadVar["Dead Variable Elimination"]
        ControlFlow["Control Flow Propagation"]
        StackAlign["Stack Pointer Alignment"]
    end
    
    OptimizationPasses --> CoreAnalyses
    
    subgraph CoreAnalyses["Core Analyses"]
        PointerInf["Pointer Inference"]
        FunctionSig["Function Signatures"]
        StringAbstraction["String Abstraction"]
    end
    
    CoreAnalyses --> Checkers
    
    subgraph Checkers["CWE Checkers"]
        BufferOverflow["CWE-119: Buffer Overflow"]
        UseAfterFree["CWE-416: Use After Free"]
        NullPointer["CWE-476: NULL Pointer"]
        CommandInj["CWE-78: Command Injection"]
        OtherChecks["Other CWE Checks"]
    end
    
    Checkers --> Results["Results Collection"]
    Results --> Output["Output (CLI/JSON)"]
```

Sources: [src/caller/src/main.rs:207-235](), [src/caller/src/main.rs:246-285](), [src/cwe_checker_lib/src/pipeline/mod.rs:18-57]()

## System Components

### Command-Line Interface

The entry point of cwe_checker is a CLI application that parses command-line arguments, configures the analysis pipeline, and orchestrates the execution of various components.

```mermaid
classDiagram
    class CmdlineArgs {
        +String binary
        +String config
        +String out
        +String partial
        +bool json
        +bool quiet
        +bool verbose
        +bool statistics
        +parse()
    }
    
    class DebugSettings {
        +Stage stage
        +Verbosity verbosity
        +TerminationPolicy termination_policy
        +print()
        +should_debug()
    }
    
    CmdlineArgs --> DebugSettings : creates
```

Sources: [src/caller/src/main.rs:115-178](), [src/cwe_checker_lib/src/utils/debug.rs:113-147]()

### Disassembly and IR Generation

The first major phase converts the binary into an intermediate representation (IR) by using Ghidra's disassembly capabilities.

```mermaid
flowchart TD
    Binary["Binary File"] --> GhidraPlugin["Ghidra P-Code Extractor Plugin"]
    GhidraPlugin --> PcodeJSON["P-Code JSON"]
    PcodeJSON --> IRGen["IR Generator"]
    IRGen --> Project["Project IR"]
    
    subgraph ProjectStructure["Project Structure"]
        Program["Program"]
        Program --> Sub["Functions (Subs)"]
        Sub --> Block["Basic Blocks (Blk)"]
        Block --> Def["Definitions (Def)"]
        Block --> Jmp["Control Flow (Jmp)"]
    end
    
    Project -.- ProjectStructure
```

Sources: [src/cwe_checker_lib/src/utils/ghidra.rs:22-69](), [src/cwe_checker_lib/src/pipeline/mod.rs:18-57]()

### Intermediate Representation

The cwe_checker uses a custom intermediate representation that enables architecture-independent analysis.

```mermaid
classDiagram
    class Project {
        +Program program
        +String cpu_architecture
        +Map~String, CallingConvention~ calling_conventions
        +RuntimeMemoryImage runtime_memory_image
        +optimize()
    }
    
    class Program {
        +Map~Tid, Term~Sub~~ subs
        +Map~Tid, ExternSymbol~ extern_symbols
        +Set~Tid~ entry_points
    }
    
    class Sub {
        +String name
        +Vec~Term~Blk~~ blocks
        +Option~String~ calling_convention
    }
    
    class Blk {
        +Vec~Term~Def~~ defs
        +Vec~Term~Jmp~~ jmps
    }
    
    class Def {
        +Load~var, address~
        +Store~address, value~
        +Assign~var, value~
    }
    
    class Jmp {
        +Branch(Tid)
        +BranchInd(Expression)
        +CBranch~target, condition~
        +Call~target, return_~
        +CallInd~target, return_~
        +Return(Expression)
    }
    
    Project o-- Program
    Program o-- Sub
    Sub o-- Blk
    Blk o-- Def
    Blk o-- Jmp
```

Sources: [CHANGES.md:3-10](), [src/ghidra_pcode/ir_passes/fn_start_blocks.rs:1-87]()

### IR Optimization

Before analysis, several optimization passes improve the IR quality, which enhances analysis precision and performance.

```mermaid
flowchart TD
    Raw["Raw IR"] --> DeadBlocks["Dead Block Elimination"]
    DeadBlocks --> TrivialExpr["Trivial Expression Substitution"]
    TrivialExpr --> ExprProp["Expression Propagation"]
    ExprProp --> DeadVar["Dead Variable Elimination"]
    DeadVar --> CtrlFlow["Control Flow Propagation"]
    CtrlFlow --> StackAlign["Stack Pointer Alignment"]
    StackAlign --> Optimized["Optimized IR"]
```

Sources: [src/caller/src/main.rs:27-75](), [CHANGES.md:19-21]()

### Analysis Framework

The core analyses provide information used by the CWE checkers.

```mermaid
flowchart TD
    IR["Optimized IR"] --> CFG["Control Flow Graph"]
    IR --> CallGraph["Call Graph"]
    
    CFG --> PointerInference["Pointer Inference Analysis"]
    CallGraph --> FunctionSignatures["Function Signature Analysis"]
    PointerInference --> StringAbstraction["String Abstraction"]
    
    subgraph AbstractDomains["Abstract Domains"]
        IntervalDomain["Interval Domain"]
        BitvectorDomain["Bitvector Domain"]
        DataDomain["Data Domain"]
        CharInclusion["Character Inclusion Domain"]
        BricksDomain["Bricks Domain"]
    end
    
    PointerInference -.-> IntervalDomain
    PointerInference -.-> BitvectorDomain
    PointerInference -.-> DataDomain
    StringAbstraction -.-> CharInclusion
    StringAbstraction -.-> BricksDomain
```

Sources: [src/caller/src/main.rs:284-332](), [src/cwe_checker_lib/src/checkers/cwe_78.rs:11-19](), [src/cwe_checker_lib/src/checkers/cwe_119/mod.rs:16-22]()

### Fixpoint Computations

Many analyses in cwe_checker use fixpoint algorithms to compute results over the program's control flow graph.

```mermaid
flowchart TD
    subgraph ForwardAnalysis["Forward Interprocedural Analysis"]
        FP_Init["Initialize Entry Nodes"]
        FP_Propagate["Propagate Values Through CFG"]
        FP_Merge["Merge Values at Join Points"]
        FP_Fixpoint["Check for Fixpoint"]
        
        FP_Init --> FP_Propagate
        FP_Propagate --> FP_Merge
        FP_Merge --> FP_Fixpoint
        FP_Fixpoint -->|"Not reached"| FP_Propagate
        FP_Fixpoint -->|"Reached"| FP_Results["Return Results"]
    end
```

Sources: [src/cwe_checker_lib/src/analysis/interprocedural_fixpoint_generic.rs:1-54](), [src/cwe_checker_lib/src/checkers/cwe_476.rs:69-123]()

### CWE Checker Modules

Each CWE checker is implemented as a module with a standard interface. Checkers can be enabled/disabled and configured via the configuration file.

```mermaid
classDiagram
    class CweModule {
        +String name
        +String version
        +CweModuleFn run
    }
    
    class CweModuleFn {
        <<function>>
        +WithLogs~Vec~CweWarning~~ function(AnalysisResults, serde_json::Value, debug::Settings)
    }
    
    class CweWarning {
        +String name
        +String version
        +String description
        +Vec~String~ addresses
        +Vec~String~ tids
        +Vec~String~ symbols
        +Vec~Vec~String~~ other
    }
    
    CweModule --> CweModuleFn : contains
    CweModuleFn --> CweWarning : produces
```

Sources: [src/cwe_checker_lib/src/checkers.rs:41-98]()

## Analysis Results

The analysis results structure aggregates outputs from different analyses and makes them available to checkers.

```mermaid
classDiagram
    class AnalysisResults {
        +binary : Vec~u8~
        +project : Project
        +control_flow_graph : Graph
        +function_signatures : Option~FunctionSignatures~
        +pointer_inference : Option~PointerInference~
        +string_abstraction : Option~StringAbstraction~
        +compute_function_signatures()
        +compute_pointer_inference()
        +compute_string_abstraction()
    }
    
    class Project {
        +Program program
        +RuntimeMemoryImage runtime_memory_image
    }
    
    class Graph {
        +get_entry_nodes_of_subs()
        +get_node_value()
    }
    
    AnalysisResults o-- Project
    AnalysisResults o-- Graph
```

Sources: [src/caller/src/main.rs:288-332](), [src/cwe_checker_lib/src/pipeline/mod.rs:4-5]()

## Example Checker: CWE-78 (OS Command Injection)

As an example of how checkers use the analysis results, the CWE-78 checker uses string abstraction to detect potential OS command injection vulnerabilities.

```mermaid
flowchart TD
    StringAbs["String Abstraction Analysis"] --> CWE78["CWE-78 Checker"]
    PIState["Pointer Inference State"] --> CWE78
    Config["Configured System Symbols"] --> CWE78
    
    subgraph CWE78Process["CWE-78 Check Process"]
        FindSystem["Find System Call Functions"]
        AnalyzeParams["Analyze String Parameters"]
        CheckDomain["Check Brick Domain for Taint"]
        GenerateWarning["Generate Warning if Vulnerable"]
    end
    
    CWE78 --> CWE78Process
    CWE78Process --> Warnings["CWE Warnings"]
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_78.rs:1-62](), [src/cwe_checker_lib/src/checkers/cwe_78.rs:73-146]()

## Configuration System

The cwe_checker uses JSON configuration files to customize the behavior of checkers and analyses.

| Component | Configuration |
|-----------|---------------|
| CWE-78    | System command symbols (`system`, etc.) |
| CWE-119   | Buffer overflow detection thresholds |
| CWE-476   | NULL pointer return symbols |
| Memory    | Allocation symbols for pointer tracking |
| StringAbstraction | String manipulation functions |

Sources: [src/config.json:1-435](), [src/caller/src/main.rs:274-282]()

## Extension Points

The cwe_checker is designed to be extensible in several ways:

1. **Adding New Checkers**: Implement a new module that conforms to the `CweModule` interface and register it in the `get_modules()` function.

2. **Supporting New Architectures**: The use of Ghidra for disassembly and a common IR allows support for any architecture that Ghidra can disassemble.

3. **Custom Analyses**: New analyses can be implemented and made available to checkers through the `AnalysisResults` structure.

4. **Integration Options**: Results can be output in various formats (CLI, JSON) or integrated with tools like Ghidra and FACT.

Sources: [README.md:131-140](), [src/cwe_checker_lib/src/checkers.rs:100-123]()

## Summary

The cwe_checker architecture follows a clear pipeline pattern:

1. **Binary Input**: Takes a binary executable file as input
2. **Disassembly**: Uses Ghidra to disassemble the binary into P-code
3. **IR Generation**: Converts P-code to a custom intermediate representation
4. **IR Optimization**: Applies optimization passes to improve analysis quality
5. **Core Analyses**: Performs abstract interpretation and other analyses
6. **CWE Checks**: Applies specific vulnerability detectors
7. **Results Output**: Provides findings in user-friendly formats

This architecture enables the tool to find vulnerabilities across different CPU architectures without requiring source code, making it particularly valuable for analyzing firmware and binary applications where source code is unavailable.

Sources: [README.md:11-21](), [src/cwe_checker_lib/src/lib.rs:1-16]()

---

