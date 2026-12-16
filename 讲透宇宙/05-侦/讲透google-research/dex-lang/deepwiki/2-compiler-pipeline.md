<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dex-lang · page 2 Compiler Pipeline · fetched 2026-11-24 -->

# Compiler Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dex.cabal](dex.cabal)
- [makefile](makefile)
- [src/dex.hs](src/dex.hs)
- [src/lib/Imp.hs](src/lib/Imp.hs)
- [src/lib/Inference.hs](src/lib/Inference.hs)
- [src/lib/Lower.hs](src/lib/Lower.hs)
- [src/lib/Optimize.hs](src/lib/Optimize.hs)
- [src/lib/PPrint.hs](src/lib/PPrint.hs)
- [src/lib/Simplify.hs](src/lib/Simplify.hs)
- [src/lib/TopLevel.hs](src/lib/TopLevel.hs)

</details>



This document provides a detailed overview of the Dex compiler pipeline, explaining the transformation of Dex source code from parsing through to executable code generation. It covers the major compilation phases, intermediate representations, and optimization passes that transform high-level functional array code into efficient low-level code.

For information about automatic differentiation, see [Automatic Differentiation](#4). For specific IR details, see [Intermediate Representations](#3).

## High-Level Overview

The Dex compiler follows a multi-stage pipeline architecture to transform source code into executable machine code:

```mermaid
flowchart TB
    subgraph "Source Code"
        Source[".dx file"]
    end
    
    subgraph "Frontend"
        Parser["Parser/Lexer"]
        AST["Abstract Syntax"]
        Renamer["Source Renamer"]
    end
    
    subgraph "Middle-End"
        TypeInference["Type Inference"]
        CoreIR["CoreIR"]
        Simplifier["Simplification"]
        SimpIR["SimpIR"]
        Lowering["Lowering"]
        Optimizer["Optimization"]
        Vectorizer["Vectorization"]
    end
    
    subgraph "Backend"
        ImpIR["ImpIR"]
        LLVM["LLVM IR"]
        Runtime["Runtime"]
    end
    
    Source --> Parser
    Parser --> AST
    AST --> Renamer
    
    Renamer --> TypeInference
    TypeInference --> CoreIR
    CoreIR --> Simplifier
    Simplifier --> SimpIR
    SimpIR --> Lowering
    Lowering --> Optimizer
    Optimizer --> Vectorizer
    Vectorizer --> ImpIR
    ImpIR --> LLVM
    LLVM --> Runtime
```

**Diagram: Dex Compiler Pipeline Overview**

The pipeline consists of three major stages:
1. **Frontend**: Processes source code into a typed, renamed abstract syntax representation
2. **Middle-End**: Performs type inference, simplification of high-level constructs, and optimization
3. **Backend**: Generates executable code via LLVM

Sources: [src/lib/TopLevel.hs:50-220](), [src/lib/Inference.hs:10-60](), [src/lib/Simplify.hs:10-60](), [src/lib/Imp.hs:10-60]()

## Frontend

The frontend processes Dex source files (`.dx`) and prepares them for the type inference phase.

```mermaid
flowchart LR
    Source[".dx Source"] --> Lexer["Lexing.hs"]
    Lexer --> Parser["ConcreteSyntax.hs"]
    Parser --> AST["AbstractSyntax.hs"]
    AST --> Renamer["SourceRename.hs"]
    Renamer --> UExpr["UExpr (Untyped Expression)"]
```

**Diagram: Frontend Processing**

### Parsing and Lexing

The lexer and parser convert source text into concrete syntax trees, which are then transformed into abstract syntax trees (AST). The parser handles Dex-specific syntax elements like function definitions, type declarations, and expressions.

### Name Resolution

The source renamer (`SourceRename.hs`) translates source names to internal names, handling scope and disambiguation. This phase produces untyped expressions (`UExpr`) that serve as input to the type inference engine.

Sources: [src/lib/TopLevel.hs:192-220](), [src/dex.hs:77-108]()

## Type Inference

Type inference is a central component of the Dex compiler, transforming untyped expressions (`UExpr`) into typed `CoreIR` expressions.

```mermaid
flowchart TB
    UExpr["UExpr"] --> InferenceEngine["Inference.hs"]
    InferenceEngine --> CoreExpr["CExpr (Typed Expression)"]
    
    subgraph "Type Inference Internals"
        direction TB
        Constraints["Type Constraints"]
        Unification["Constraint Solving"]
        Synthesis["Instance Synthesis"]
        Generalization["Generalization"]
        
        Constraints --> Unification
        Unification --> Synthesis
        Synthesis --> Generalization
    end
    
    InferenceEngine --- Constraints
```

**Diagram: Type Inference System**

The inference engine (`Inference.hs`) implements a constraint-based type system that:

1. Infers types for expressions without explicit annotations
2. Verifies explicit type annotations
3. Synthesizes type class instances
4. Handles polymorphic functions and type generalization

The inference monad (`InfererM`) maintains and solves type constraints through unification, maintaining a solver substitution that maps inference variables to concrete types.

Sources: [src/lib/Inference.hs:50-170](), [src/lib/Inference.hs:300-400](), [src/lib/TopLevel.hs:455-469]()

## IR Transformations

After type inference, the code undergoes several IR (Intermediate Representation) transformations:

```mermaid
flowchart LR
    CoreIR["CoreIR
    (Typed, Higher-order)"] --> Simplifier["Simplify.hs"]
    Simplifier --> SimpIR["SimpIR
    (First-order)"]
    SimpIR --> Lowering["Lower.hs"]
    Lowering --> SimpIRDest["SimpIR
    (Destination-passing)"]
    SimpIRDest --> Optimizer["Optimize.hs"]
    Optimizer --> Vectorizer["Vectorize.hs"]
    Vectorizer --> ImpIR["ImpIR
    (Imperative)"]
```

**Diagram: IR Transformation Pipeline**

### CoreIR to SimpIR (Simplification)

The `Simplify.hs` module performs a crucial transformation from `CoreIR` to `SimpIR`:

1. Eliminates first-class functions through inlining and specialization
2. Discharges automatic differentiation operations (`Linearize` and `Transpose`)
3. Performs peephole optimizations (e.g., constant folding, case-of-known-constructor)

```
CoreIR (with higher-order functions) → SimpIR (first-order only)
```

The `SimplifyTopBlock` function is the main entry point for this transformation.

### SimpIR to Destination-Passing SimpIR (Lowering)

The `Lower.hs` module transforms SimpIR to use destination-passing style, where:

1. Arrays are explicitly allocated as destinations
2. `for` loops are transformed into `seq` loops
3. Results are written into pre-allocated memory when possible

This transformation helps eliminate unnecessary memory allocations and copies.

Sources: [src/lib/Simplify.hs:38-60](), [src/lib/Simplify.hs:313-335](), [src/lib/Lower.hs:34-65]()

## Optimization Phases

Dex applies several optimization passes to the lowered code:

```mermaid
flowchart TB
    subgraph "Optimization Passes"
        direction LR
        DCE["Dead Code Elimination"]
        LoopOpt["Loop Optimizations"]
        LICM["Loop Invariant Code Motion"]
        Unrolling["Loop Unrolling"]
        Vectorization["SIMD Vectorization"]
        
        DCE --> LoopOpt
        LoopOpt --> LICM
        LICM --> Unrolling
        Unrolling --> Vectorization
    end
    
    Input["Lowered SimpIR"] --> DCE
    Vectorization --> Output["Optimized SimpIR"]
```

**Diagram: Optimization Passes**

### Key Optimization Passes

1. **Dead Code Elimination (DCE)**: Removes unused bindings and computations
2. **Loop Optimizations**: 
   - Loop invariant code motion (hoists computations out of loops)
   - Loop unrolling (for small fixed-size iterations)
3. **Vectorization**: Converts scalar operations to SIMD vector operations

The `optimize` function in `Optimize.hs` orchestrates these optimizations:

```
optimize = dceTop >=> unrollLoops >=> dceTop >=> hoistLoopInvariant
```

Sources: [src/lib/Optimize.hs:30-35](), [src/lib/Optimize.hs:108-132](), [src/lib/TopLevel.hs:494-516]()

## Backend

The backend transforms optimized SimpIR into executable code:

```mermaid
flowchart TB
    SimpIR["Optimized SimpIR"] --> ImpGen["toImpFunction()"]
    ImpGen --> ImpIR["ImpIR (Imperative IR)"]
    ImpIR --> LLVMGen["ImpToLLVM.hs"]
    LLVMGen --> LLVMIR["LLVM IR"]
    LLVMIR --> Compiler["LLVM Compiler"]
    Compiler --> Native["Native Machine Code"]
    Native --> Runtime["Runtime Execution"]
    
    subgraph "Runtime System"
        MemMgmt["Memory Management"]
        FFI["Foreign Function Interface"]
        Execution["Execution Context"]
    end
    
    Runtime --- MemMgmt
    Runtime --- FFI
    Runtime --- Execution
```

**Diagram: Backend Compilation Pipeline**

### SimpIR to ImpIR Transformation

The `toImpFunction` function in `Imp.hs` translates SimpIR to ImpIR (Imperative IR), which:

1. Eliminates functional constructs completely
2. Represents computation as imperative operations on memory
3. Makes memory management explicit
4. Implements array operations as loops over memory regions

### LLVM Code Generation

The `ImpToLLVM.hs` module converts ImpIR to LLVM IR, which:

1. Maps ImpIR operations to LLVM instructions
2. Handles memory allocation and pointer operations
3. Supports different calling conventions
4. Interfaces with the runtime system

The `compilePipeline` function in `TopLevel.hs` orchestrates the entire process from SimpIR to executable code.

Sources: [src/lib/Imp.hs:49-76](), [src/lib/TopLevel.hs:485-491]()

## Execution Model

The compiled code is executed through the Dex runtime system:

```mermaid
flowchart LR
    Program["Dex Program"]
    LLVM["LLVM JIT"]
    Runtime["Runtime System"]
    Results["Results"]
    
    Program --> LLVM
    LLVM --> Runtime
    Runtime --> Results
    
    subgraph "Runtime Environment"
        MemoryManager["Memory Management"]
        DynamicVars["Dynamic Variables"]
        FFIBindings["FFI Bindings"]
    end
    
    Runtime --- MemoryManager
    Runtime --- DynamicVars
    Runtime --- FFIBindings
```

**Diagram: Execution Environment**

### Just-In-Time Compilation

Dex uses LLVM's JIT capabilities to compile and execute code on-the-fly, facilitating interactive use in the REPL and notebook environments.

### Runtime System

The runtime system (`Runtime.hs`) provides:

1. Memory management for arrays and other data structures
2. Dynamic variable handling (e.g., for I/O operations)
3. Interface with host system and foreign functions
4. Support for different execution backends (CPU, potentially GPU)

Sources: [src/lib/TopLevel.hs:143-177](), [src/dex.hs:45-70]()

## Table of Compilation Phases

| Phase | Input | Output | Key Files | Main Functions |
|-------|-------|--------|-----------|---------------|
| Parsing | Source Text | UExpr | ConcreteSyntax.hs, Lexing.hs | parseSourceBlocks |
| Type Inference | UExpr | CoreIR | Inference.hs | inferTopUExpr, checkTopUType |
| Simplification | CoreIR | SimpIR | Simplify.hs | simplifyTopBlock, simplifyTopFunction |
| Lowering | SimpIR | SimpIR (dest-passing) | Lower.hs | lowerFullySequential |
| Optimization | SimpIR | SimpIR (optimized) | Optimize.hs | optimize, dceTop, hoistLoopInvariant |
| Vectorization | SimpIR | SimpIR (vectorized) | Vectorize.hs | vectorizeLoops |
| ImpIR Generation | SimpIR | ImpIR | Imp.hs | toImpFunction |
| LLVM Generation | ImpIR | LLVM IR | ImpToLLVM.hs | impToLLVM |
| Execution | LLVM IR | Results | Runtime.hs | callEntryFun |

Sources: [src/lib/TopLevel.hs:310-469](), [makefile:143-170]()

## Configuration and Optimization Levels

The compiler pipeline can be configured with different optimization levels:

| OptLevel | Description | Effect on Pipeline |
|----------|-------------|-------------------|
| NoOptimize | No optimization | Skips optimization passes |
| Optimize | Standard optimization | Enables all optimization passes |

The optimization level can be set via command line (`-O` flag) or in the `EvalConfig`:

```
dex -O script examples/pi.dx  # Run with optimizations
```

These settings affect which passes are run and how aggressively they optimize the code.

Sources: [src/dex.hs:145-162](), [makefile:171-177]()

---

