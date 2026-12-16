<!-- source: DeepWiki mcp.deepwiki.com · repo GaloisInc/grease · page 4 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/dev/glossary.md](doc/dev/glossary.md)
- [doc/dev/haskell-idioms.md](doc/dev/haskell-idioms.md)
- [doc/dev/on-boarding.md](doc/dev/on-boarding.md)
- [doc/ghidra-plugin.md](doc/ghidra-plugin.md)
- [grease-cli/src/Grease/Cli.hs](grease-cli/src/Grease/Cli.hs)
- [grease-cli/src/Grease/Main.hs](grease-cli/src/Grease/Main.hs)
- [grease/src/Grease/Macaw.hs](grease/src/Grease/Macaw.hs)
- [grease/src/Grease/Macaw/Overrides.hs](grease/src/Grease/Macaw/Overrides.hs)
- [grease/src/Grease/Macaw/ResolveCall.hs](grease/src/Grease/Macaw/ResolveCall.hs)
- [grease/src/Grease/Macaw/SetupHook.hs](grease/src/Grease/Macaw/SetupHook.hs)
- [grease/src/Grease/Options.hs](grease/src/Grease/Options.hs)
- [grease/src/Grease/Refine.hs](grease/src/Grease/Refine.hs)

</details>



This document provides a technical deep-dive into GREASE's internal architecture, covering the symbolic execution engine, binary analysis pipeline, and key algorithms. For basic usage information, see [Getting Started](#2). For development environment setup, see [Development](#5).

## High-Level Architecture Overview

GREASE is built as a layered architecture that orchestrates multiple external frameworks to perform under-constrained symbolic execution on binaries and LLVM bitcode.

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["grease-cli<br/>Grease.Main"]
        GHIDRA["Ghidra Plugin<br/>grease.py"]
    end
    
    subgraph "Core Orchestration Layer" 
        MAIN["Main Analysis Engine<br/>simulateFile"]
        REFINE["Refinement Loop<br/>refinementLoop"]
        SETUP["Symbolic Setup<br/>Grease.Setup"]
    end
    
    subgraph "Binary Analysis Layer"
        MACAW_LOAD["Binary Loading<br/>Grease.Macaw.Load"]
        MACAW_DISC["Code Discovery<br/>discoverFunction"]
        MACAW_CFG["Macaw CFGs<br/>MC.ParsedBlock"]
    end
    
    subgraph "Symbolic Execution Layer"
        CRUCIBLE["Crucible Simulator<br/>C.executeCrucible"]
        WHAT4["What4 SMT Interface<br/>W4.ExprBuilder"]
        SOLVER["SMT Solvers<br/>Yices/Z3/CVC4"]
    end
    
    subgraph "Memory Modeling Layer"
        SHAPES["Shape System<br/>ArgShapes"]
        MEMORY["Memory Model<br/>Mem.MemImpl"]
        OVERRIDES["Function Overrides<br/>MacawSExpOverride"]
    end
    
    CLI --> MAIN
    GHIDRA --> CLI
    MAIN --> REFINE
    MAIN --> MACAW_LOAD
    REFINE --> SETUP
    REFINE --> CRUCIBLE
    MACAW_LOAD --> MACAW_DISC
    MACAW_DISC --> MACAW_CFG
    MACAW_CFG --> CRUCIBLE
    CRUCIBLE --> WHAT4
    WHAT4 --> SOLVER
    SETUP --> SHAPES
    SETUP --> MEMORY
    CRUCIBLE --> OVERRIDES
```

**Sources:** [grease-cli/src/Grease/Main.hs:13-28](), [grease/src/Grease/Refine.hs:67-75]()

## Core Data Flow Pipeline

The following diagram shows how data flows through GREASE's core analysis pipeline, from binary input to final results.

```mermaid
flowchart TD
    INPUT["Binary/LLVM Input<br/>FilePath"]
    
    subgraph "Format Detection"
        DETECT{"File Format<br/>Detection"}
    end
    
    subgraph "Macaw Pipeline"
        ELF_LOAD["ELF Loading<br/>Grease.Macaw.Load.load"]
        CODE_DISC["Code Discovery<br/>Discovery.analyzeFunction"]
        MACAW_TO_CRUC["macaw-symbolic<br/>Symbolic.mkCrucCFG"]
    end
    
    subgraph "LLVM Pipeline" 
        LLVM_PARSE["LLVM Parsing<br/>parseBitCodeFromFile"]
        LLVM_TO_CRUC["crucible-llvm<br/>Trans.translateModule"]
    end
    
    subgraph "Shared Execution"
        INIT_SHAPES["Initial Shapes<br/>minimalArgShapes"]
        REFINE_LOOP["Refinement Loop<br/>execAndRefine"]
        SYMBOLIC_EXEC["Symbolic Execution<br/>C.executeCrucible"]
        HEURISTICS["Heuristic Application<br/>macawHeuristics"]
    end
    
    RESULTS["Analysis Results<br/>BatchStatus"]
    
    INPUT --> DETECT
    DETECT -->|"ELF Binary"| ELF_LOAD
    DETECT -->|"LLVM Bitcode"| LLVM_PARSE
    
    ELF_LOAD --> CODE_DISC
    CODE_DISC --> MACAW_TO_CRUC
    
    LLVM_PARSE --> LLVM_TO_CRUC
    
    MACAW_TO_CRUC --> INIT_SHAPES
    LLVM_TO_CRUC --> INIT_SHAPES
    
    INIT_SHAPES --> REFINE_LOOP
    REFINE_LOOP --> SYMBOLIC_EXEC
    SYMBOLIC_EXEC -->|"Memory Errors"| HEURISTICS
    HEURISTICS --> REFINE_LOOP
    SYMBOLIC_EXEC -->|"Success"| RESULTS
```

**Sources:** [grease-cli/src/Grease/Main.hs:1023-1070](), [grease/src/Grease/Refine.hs:554-600]()

## Core Components Integration

GREASE integrates several major frameworks and components. The following table shows the key relationships:

| Component | Purpose | Key Types | Integration Point |
|-----------|---------|-----------|-------------------|
| **Macaw** | Binary disassembly and CFG recovery | `MC.ParsedBlock`, `MC.ArchSegmentOff` | [grease/src/Grease/Macaw.hs:11-19]() |
| **Crucible** | Symbolic execution engine | `C.CFG`, `C.ExecState` | [grease-cli/src/Grease/Main.hs:157-181]() |
| **What4** | SMT term representation | `W4.ExprBuilder`, `W4.SymExpr` | [grease-cli/src/Grease/Main.hs:191-195]() |
| **macaw-symbolic** | Macaw-to-Crucible translation | `Symbolic.MacawExt`, `Symbolic.MemModelConfig` | [grease/src/Grease/Macaw.hs:35-38]() |
| **crucible-llvm** | LLVM-to-Crucible translation | `Mem.MemImpl`, `Trans.ModuleTranslation` | [grease-cli/src/Grease/Main.hs:165-175]() |

## Architecture-Specific Components

GREASE supports multiple CPU architectures through a common interface defined in `ArchContext`:

```mermaid
graph LR
    subgraph "Architecture Abstraction"
        ARCH_CTX["ArchContext arch<br/>archVals, archInfo"]
    end
    
    subgraph "Supported Architectures"
        X86["x86-64<br/>Grease.Macaw.Arch.X86<br/>x86Ctx"]
        ARM["AArch32<br/>Grease.Macaw.Arch.AArch32<br/>armCtx"] 
        PPC32["PowerPC 32<br/>Grease.Macaw.Arch.PPC32<br/>ppc32Ctx"]
        PPC64["PowerPC 64<br/>Grease.Macaw.Arch.PPC64<br/>ppc64Ctx"]
    end
    
    subgraph "Architecture Services"
        REG_NAMES["Register Names<br/>RegNames"]
        STACK_PTR["Stack Pointer Shape<br/>archStackPtrShape"]
        INT_ARGS["Integer Arguments<br/>archIntegerArguments"]
        RELOCS["Relocation Support<br/>archRelocSupported"]
    end
    
    ARCH_CTX --> X86
    ARCH_CTX --> ARM
    ARCH_CTX --> PPC32
    ARCH_CTX --> PPC64
    
    X86 --> REG_NAMES
    ARM --> REG_NAMES
    X86 --> STACK_PTR
    ARM --> STACK_PTR
    X86 --> INT_ARGS
    ARM --> INT_ARGS
    X86 --> RELOCS
    ARM --> RELOCS
```

**Sources:** [grease-cli/src/Grease/Main.hs:122-125](), [grease/src/Grease/Macaw/Arch.hs:1-20]()

## Function Override System

GREASE provides a sophisticated function override system that supports multiple sources and types of function implementations:

```mermaid
graph TB
    subgraph "Override Sources"
        BUILTIN["Built-in Overrides<br/>builtinStubsOverrides"]
        USER_SEXP["S-Expression Overrides<br/>loadOverrides"]
        YAML_ADDR["YAML Address Overrides<br/>resolveOverridesYaml"]
    end
    
    subgraph "Override Processing"
        SEXP_PARSE["S-Expression Parser<br/>parseProgram"]
        OVERRIDE_MAP["Override Map Builder<br/>mkMacawOverrideMapWithBuiltins"]
        MACAW_OVERRIDE["Macaw Override Wrapper<br/>MacawSExpOverride"]
    end
    
    subgraph "Runtime Resolution"
        LOOKUP_FN["Function Lookup<br/>lookupFunctionHandle"]
        RESOLVE_CALL["Call Resolution<br/>lookupFunctionHandleResult"]
        PLT_STUBS["PLT Stub Resolution<br/>pltStubs"]
    end
    
    subgraph "Execution Integration"
        FN_BINDING["Function Binding<br/>C.bindFnHandle"]
        OVERRIDE_SIM["Override Simulation<br/>C.UseOverride"]
        CRUCIBLE_CALL["Crucible Call<br/>C.callOverride"]
    end
    
    BUILTIN --> OVERRIDE_MAP
    USER_SEXP --> SEXP_PARSE
    SEXP_PARSE --> OVERRIDE_MAP
    YAML_ADDR --> RESOLVE_CALL
    
    OVERRIDE_MAP --> MACAW_OVERRIDE
    MACAW_OVERRIDE --> LOOKUP_FN
    LOOKUP_FN --> RESOLVE_CALL
    RESOLVE_CALL --> PLT_STUBS
    
    PLT_STUBS --> FN_BINDING
    FN_BINDING --> OVERRIDE_SIM
    OVERRIDE_SIM --> CRUCIBLE_CALL
```

**Sources:** [grease/src/Grease/Macaw/Overrides.hs:11-21](), [grease/src/Grease/Macaw/ResolveCall.hs:11-25]()

## Memory Model Architecture

GREASE uses a layered memory model that combines Macaw's memory layout with Crucible-LLVM's symbolic memory:

```mermaid
graph TB
    subgraph "Binary Memory Layout"
        ELF_MEM["ELF Memory<br/>EL.Memory"]
        SEGMENTS["Memory Segments<br/>MM.MemSegment"]
        RELOCS["Relocations<br/>MM.Relocation"]
    end
    
    subgraph "Macaw Memory Model"
        MACAW_MEM["Macaw Memory<br/>emptyMacawMem"]
        PTR_TABLE["Pointer Table<br/>Symbolic.MemPtrTable"]
        GLOBAL_HOOKS["Global Memory Hooks<br/>globalMemoryHooks"]
    end
    
    subgraph "Crucible Memory Model"
        LLVM_MEM["LLVM Memory<br/>Mem.MemImpl"]
        MEM_CONFIG["Memory Config<br/>Symbolic.MemModelConfig"]
        MEM_OPS["Memory Operations<br/>Mem.doLoad, Mem.doStore"]
    end
    
    subgraph "GREASE Shape System"
        INITIAL_MEM["Initial Memory<br/>InitialMem"]
        SETUP_MEM["Setup Memory<br/>SetupMem"]
        ANNOTATIONS["Memory Annotations<br/>Anns.Annotations"]
    end
    
    ELF_MEM --> MACAW_MEM
    SEGMENTS --> PTR_TABLE
    RELOCS --> GLOBAL_HOOKS
    
    MACAW_MEM --> LLVM_MEM
    PTR_TABLE --> MEM_CONFIG
    GLOBAL_HOOKS --> MEM_CONFIG
    
    LLVM_MEM --> INITIAL_MEM
    MEM_CONFIG --> MEM_OPS
    
    INITIAL_MEM --> SETUP_MEM
    SETUP_MEM --> ANNOTATIONS
```

**Sources:** [grease/src/Grease/Macaw.hs:85-103](), [grease/src/Grease/Setup.hs:1-20]()

## Control Flow and State Management

The following diagram shows how GREASE manages execution state and control flow during symbolic execution:

```mermaid
stateDiagram-v2
    [*] --> ParseInput: "Binary/LLVM Input"
    
    ParseInput --> SetupInitial: "Format Detection"
    SetupInitial --> MinimalShapes: "Create ArchContext"
    MinimalShapes --> RefinementLoop: "Initial ArgShapes"
    
    state RefinementLoop {
        [*] --> SetupMemory: "Current ArgShapes"
        SetupMemory --> SymbolicExec: "InitialMem + Annotations"
        SymbolicExec --> CheckResults: "ExecResult + ProofObligations"
        
        CheckResults --> Success: "All goals proved"
        CheckResults --> ApplyHeuristics: "Memory errors found"
        CheckResults --> NoHeuristic: "Errors but no applicable heuristics"
        
        ApplyHeuristics --> RefineShapes: "Heuristic suggests refinement"
        ApplyHeuristics --> ReportBug: "Heuristic identifies bug"
        
        RefineShapes --> SetupMemory: "Updated ArgShapes"
        
        Success --> [*]: "RefinementSuccess"
        NoHeuristic --> [*]: "RefinementNoHeuristic" 
        ReportBug --> [*]: "RefinementBug"
    }
    
    RefinementLoop --> OutputResults: "RefinementSummary"
    OutputResults --> [*]: "BatchStatus"
```

**Sources:** [grease/src/Grease/Refine.hs:546-600](), [grease-cli/src/Grease/Main.hs:860-890]()

---

