<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dex-lang · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dex.cabal](dex.cabal)
- [lib/prelude.dx](lib/prelude.dx)
- [makefile](makefile)
- [src/dex.hs](src/dex.hs)
- [src/lib/Imp.hs](src/lib/Imp.hs)
- [src/lib/Inference.hs](src/lib/Inference.hs)
- [src/lib/PPrint.hs](src/lib/PPrint.hs)
- [src/lib/Simplify.hs](src/lib/Simplify.hs)
- [src/lib/TopLevel.hs](src/lib/TopLevel.hs)
- [tests/adt-tests.dx](tests/adt-tests.dx)
- [tests/eval-tests.dx](tests/eval-tests.dx)
- [tests/type-tests.dx](tests/type-tests.dx)
- [tests/uexpr-tests.dx](tests/uexpr-tests.dx)

</details>



Dex (named for "index") is a research language for typed, functional array processing. This page provides a high-level introduction to the Dex compiler and runtime system, explaining its architecture, core components, and compilation pipeline. For specific details about the compiler pipeline, see [Compiler Pipeline](#2), and for information about the intermediate representations used throughout compilation, see [Intermediate Representations](#3).

## Purpose and Design Philosophy

Dex is designed to explore:
1. Type systems for array programming
2. Mathematical program transformations (differentiation, integration)
3. User-directed compilation to parallel hardware
4. Interactive numerical programming and visualization

The language prioritizes expressiveness for numerical algorithms while maintaining strong type safety and performance. Dex's design combines functional programming with array processing capabilities, making it well-suited for scientific computing, machine learning, and data analysis.

## High-Level Architecture

Dex consists of several major subsystems that work together to transform source code into executable programs.

### Compiler Pipeline Overview

```mermaid
flowchart TB
    subgraph Frontend
        Source["Source Code (.dx)"]
        Parser["Parser/Lexer
        (ConcreteSyntax.hs, Lexing.hs)"]
        AbstractSyntax["Abstract Syntax
        (AbstractSyntax.hs)"]
        SourceRename["Source Renamer
        (SourceRename.hs)"]
        
        Source --> Parser
        Parser --> AbstractSyntax
        AbstractSyntax --> SourceRename
    end
    
    subgraph MiddleEnd
        InferenceEngine["Type Inference
        (Inference.hs)"]
        CoreIR["CoreIR"]
        Simplify["Simplification
        (Simplify.hs)"]
        SimpIR["SimpIR"]
        Lower["Lowering
        (Lower.hs)"]
        Optimize["Optimization
        (Optimize.hs)"]
        Vectorize["Vectorization
        (Vectorize.hs)"]
    end
    
    subgraph Backend
        ImpIR["ImpIR
        (Imp.hs)"]
        LLVM["LLVM IR
        (ImpToLLVM.hs)"]
        Execution["Execution
        (Runtime.hs)"]
    end
    
    SourceRename --> InferenceEngine
    InferenceEngine --> CoreIR
    CoreIR --> Simplify
    Simplify --> SimpIR
    SimpIR --> Lower
    Lower --> Optimize
    Optimize --> Vectorize
    Vectorize --> ImpIR
    ImpIR --> LLVM
    LLVM --> Execution
    
    TopLevel["Top-Level System
    (TopLevel.hs)"] --> InferenceEngine
    TopLevel --> Execution
```

Sources: [src/lib/Inference.hs](), [src/lib/Simplify.hs](), [src/lib/TopLevel.hs](), [src/lib/Imp.hs](), [src/dex.hs]()

### Intermediate Representations

```mermaid
flowchart TB
    subgraph "Core IR System"
        direction TB
        
        UExpr["Untyped Expression
        (UExpr)"]
        
        CExpr["Core Expression
        (CExpr)"]
        CType["Core Type
        (CType)"]
        CAtom["Core Atom
        (CAtom)"]
        
        SExpr["Simplified Expression
        (SExpr)"]
        SType["Simplified Type
        (SType)"]
        SAtom["Simplified Atom
        (SAtom)"]
        
        IExpr["Imperative Expression
        (IExpr)"]
        IType["Imperative Type
        (IType)"]
        
        UExpr --> |"Inference.hs"| CExpr
        CExpr --> |"Simplify.hs"| SExpr
        SExpr --> |"Imp.hs"| IExpr
        
        CExpr --- CType
        CExpr --- CAtom
        SExpr --- SType
        SExpr --- SAtom
        IExpr --- IType
    end
```

Sources: [src/lib/Inference.hs](), [src/lib/Simplify.hs](), [src/lib/Imp.hs]()

## Key Subsystems

### Top-Level System

The Top-Level system, implemented in `TopLevel.hs`, serves as the main coordinator for the compilation and execution process. It handles:

- Evaluating code in various contexts (REPL, scripts, web interface)
- Managing module loading and caching
- Running the compilation pipeline
- Executing compiled code
- Managing the runtime environment

This system connects user interaction with the internal compiler subsystems.

```mermaid
flowchart TB
    subgraph "Top-Level System"
        TopLevel["TopLevel.hs"]
        
        TopStateEx["TopStateEx
        (Environment & Cache)"]
        
        ModuleSystem["Module System"]
        ModuleCache["Module Cache"]
        
        EvalConfig["EvalConfig
        (Backend, OptLevel)"]
        
        TopperM["TopperM Monad"]
        
        TopLevel -- "manages" --> TopStateEx
        TopLevel -- "contains" --> ModuleSystem
        ModuleSystem -- "uses" --> ModuleCache
        TopLevel -- "configures" --> EvalConfig
        TopLevel -- "runs in" --> TopperM
    end
    
    subgraph "External Interfaces"
        REPL["REPL Mode"]
        ScriptMode["Script Mode"]
        WebMode["Web UI Mode"]
        
        REPL -- "uses" --> TopLevel
        ScriptMode -- "uses" --> TopLevel
        WebMode -- "uses" --> TopLevel
    end
```

Sources: [src/lib/TopLevel.hs](), [src/dex.hs]()

### Type Inference Engine

The type inference engine, implemented in `Inference.hs`, is responsible for:

- Type checking expressions and declarations
- Inferring types for expressions without annotations
- Resolving polymorphic functions and type classes
- Generating appropriate error messages for type mismatches
- Building typed ASTs for further compilation stages

```mermaid
flowchart TB
    subgraph "Type Inference System"
        InfererM["InfererM Monad"]
        SolverM["SolverM Monad"]
        
        UnifyVars["Unification Variables"]
        DictVars["Dictionary Variables"]
        Constraints["Type Constraints"]
        
        SolverSubst["Solver Substitution"]
        
        InferTopUExpr["inferTopUExpr"]
        InferTopUDecl["inferTopUDecl"]
        
        InfererM -- "uses" --> SolverM
        SolverM -- "manages" --> UnifyVars
        SolverM -- "manages" --> DictVars
        SolverM -- "solves" --> Constraints
        SolverM -- "applies" --> SolverSubst
        
        InferTopUExpr -- "uses" --> InfererM
        InferTopUDecl -- "uses" --> InfererM
    end
```

Sources: [src/lib/Inference.hs:10-123](), [src/lib/Inference.hs:146-202]()

### Simplification System

The simplification system, implemented in `Simplify.hs`, transforms CoreIR into SimpIR by:

- Eliminating first-class functions
- Implementing automatic differentiation 
- Discharging effects
- Performing peephole optimizations
- Preparing for lowering to imperative code

```mermaid
flowchart TB
    subgraph "Simplification System"
        SimplifiedTopLam["SimplifiedTopLam"]
        SimplifyM["SimplifyM Monad"]
        
        SimplifyTopBlock["simplifyTopBlock"]
        SimplifyExpr["simplifyExpr"]
        SimplifyApp["simplifyApp"]
        
        CoreIR["CoreIR"] --> |"simplifyTopBlock"| SimpIR["SimpIR"]
        
        SimplifyTopBlock -- "uses" --> SimplifyM
        SimplifyM -- "calls" --> SimplifyExpr
        SimplifyExpr -- "calls" --> SimplifyApp
    end
```

Sources: [src/lib/Simplify.hs:38-61](), [src/lib/Simplify.hs:313-325]()

### Imperative Code Generation

The imperative code generation system, implemented in `Imp.hs`, converts SimpIR to ImpIR by:

- Translating functional code to imperative operations
- Managing memory allocation and deallocation
- Implementing primitive operations
- Preparing for LLVM code generation

```mermaid
flowchart TB
    subgraph "Imperative Code Generation"
        ImpM["ImpM Monad"]
        
        ToImpFunction["toImpFunction"]
        TranslateExpr["translateExpr"]
        
        SimpIR["SimpIR"] --> |"toImpFunction"| ImpIR["ImpIR"]
        
        ToImpFunction -- "uses" --> ImpM
        ImpM -- "calls" --> TranslateExpr
    end
```

Sources: [src/lib/Imp.hs:49-76](), [src/lib/Imp.hs:271-316]()

## Operation Modes

Dex supports several operation modes, each designed for different use cases:

1. **REPL Mode**: Interactive command-line interface for experimentation
2. **Script Mode**: Batch execution of Dex files
3. **Web Mode**: Browser-based notebook interface with visualization support

Each mode uses the same compilation pipeline but with different input/output handling.

```mermaid
flowchart TB
    subgraph "Dex Operation Modes"
        EvalMode["EvalMode"]
        
        ReplMode["ReplMode"]
        ScriptMode["ScriptMode"]
        WebMode["WebMode"]
        
        EvalMode --> ReplMode
        EvalMode --> ScriptMode
        EvalMode --> WebMode
    end
    
    subgraph "Compiler Pipeline"
        Parse["Parse Source"]
        Rename["Rename"]
        TypeCheck["Type Check"]
        Compile["Compile"]
        Execute["Execute"]
        
        Parse --> Rename
        Rename --> TypeCheck
        TypeCheck --> Compile
        Compile --> Execute
    end
    
    ReplMode --> Parse
    ScriptMode --> Parse
    WebMode --> Parse
    
    Execute --> ReplMode
    Execute --> ScriptMode
    Execute --> WebMode
```

Sources: [src/dex.hs:34-42](), [src/dex.hs:45-70]()

## Build System and Configuration

Dex's build system supports multiple configurations for different development needs:

| Build Type | Purpose | Command |
|------------|---------|---------|
| Development | Fast feedback during development | `make build` |
| Optimized | Better performance for Dex programs | `make build-opt` |
| Debug | Better error messages and debugging | `make build-dbg` |
| Profiling | Performance profiling | `make build-prof` |

The build system also handles platform-specific requirements and optional features like CUDA support.

Sources: [makefile:18-42](), [makefile:54-86](), [makefile:142-196]()

## Type System Overview

Dex features a sophisticated type system that supports:

- Parametric polymorphism
- Type classes and interfaces
- Array types with index sets
- Sum and product types
- First-class functions

The type system provides static guarantees about program correctness while enabling powerful abstractions for numerical computing and array processing.

```mermaid
flowchart TB
    subgraph "Core Type System"
        Type["Type = %TyKind()"]
        
        BaseTypes["Base Types
        (Int, Float, etc.)"]
        
        ArrayTypes["Array Types
        (n=>a)"]
        
        FunctionTypes["Function Types
        (a->b)"]
        
        ADTs["Algebraic Data Types"]
        
        Interfaces["Interfaces
        (Add, Mul, etc.)"]
        
        Type --> BaseTypes
        Type --> ArrayTypes
        Type --> FunctionTypes
        Type --> ADTs
        Type --> Interfaces
    end
```

Sources: [lib/prelude.dx:7-23](), [lib/prelude.dx:30-32](), [tests/type-tests.dx](), [tests/adt-tests.dx]()

## Standard Library

Dex comes with a standard library (`prelude.dx`) that provides:

- Basic type definitions
- Arithmetic operations
- Common interfaces (Add, Mul, Sub, etc.)
- Array operations
- Utility functions

The prelude is automatically imported into every Dex program unless specified otherwise.

Sources: [lib/prelude.dx](), [makefile:155-159]()

## User Interaction Flow

```mermaid
flowchart TB
    UserCode["User Code (.dx)"] --> EntryPoint["dex.hs (Entry Point)"]
    
    EntryPoint --> RunMode["Run Mode"]
    
    RunMode --> REPL["REPL Mode"]
    RunMode --> Script["Script Mode"]
    RunMode --> Web["Web Mode"]
    
    REPL --> ReadSourceBlock["Read Source Block"]
    Script --> ParseSourceBlocks["Parse Source Blocks"]
    Web --> ServeWebInterface["Serve Web Interface"]
    
    ReadSourceBlock --> EvalBlock["Evaluate Block"]
    ParseSourceBlocks --> EvalBlock
    ServeWebInterface --> EvalBlock
    
    EvalBlock --> TopLevel["TopLevel.hs"]
    
    TopLevel --> Pipeline["Compiler Pipeline"]
    
    Pipeline --> Results["Results"]
    
    Results --> Display["Display Output"]
    
    Display --> REPL
    Display --> Script
    Display --> Web
```

Sources: [src/dex.hs:45-70](), [src/dex.hs:77-109](), [src/lib/TopLevel.hs:174-208]()

## Summary

Dex is built around a multi-stage compiler pipeline that transforms high-level, functional array code into efficient executable code. The system's modularity allows for experimentation with different language features, optimizations, and compilation strategies.

The language's key strengths lie in its expressive type system, first-class support for array operations, and mathematical program transformations like automatic differentiation. These features make Dex particularly well-suited for numerical computing applications that benefit from both high-level abstractions and efficient execution.

Sources: [README.md:1-26](), [dex.cabal:1-16]()

---

