# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dex.cabal](dex.cabal)
- [makefile](makefile)
- [src/dex.hs](src/dex.hs)
- [src/lib/AbstractSyntax.hs](src/lib/AbstractSyntax.hs)
- [src/lib/Builder.hs](src/lib/Builder.hs)
- [src/lib/CheapReduction.hs](src/lib/CheapReduction.hs)
- [src/lib/CheckType.hs](src/lib/CheckType.hs)
- [src/lib/ConcreteSyntax.hs](src/lib/ConcreteSyntax.hs)
- [src/lib/Core.hs](src/lib/Core.hs)
- [src/lib/Imp.hs](src/lib/Imp.hs)
- [src/lib/Inference.hs](src/lib/Inference.hs)
- [src/lib/Lexing.hs](src/lib/Lexing.hs)
- [src/lib/Linearize.hs](src/lib/Linearize.hs)
- [src/lib/Name.hs](src/lib/Name.hs)
- [src/lib/PPrint.hs](src/lib/PPrint.hs)
- [src/lib/QueryType.hs](src/lib/QueryType.hs)
- [src/lib/Simplify.hs](src/lib/Simplify.hs)
- [src/lib/SourceRename.hs](src/lib/SourceRename.hs)
- [src/lib/TopLevel.hs](src/lib/TopLevel.hs)
- [src/lib/Transpose.hs](src/lib/Transpose.hs)
- [src/lib/Types/Core.hs](src/lib/Types/Core.hs)
- [src/lib/Types/Source.hs](src/lib/Types/Source.hs)

</details>



This document describes the high-level architecture of the Dex language, explaining the major system components, their interactions, and the overall compilation pipeline. It provides a technical overview for developers who want to understand or contribute to the Dex codebase.

For information about using Dex as a programmer, see the [Getting Started](#1.2) page. For details on specific compiler components, refer to the [Compiler Pipeline](#2) and [Intermediate Representations](#3) sections.

## Compilation Pipeline Overview

Dex follows a multi-stage compilation pipeline that transforms source code through several intermediate representations before producing executable code.

```mermaid
flowchart TD
    subgraph "Frontend (Source to CoreIR)"
        Source["Source Code (.dx)"]
        Parser["Parser/Lexer
        (ConcreteSyntax, Lexing)"]
        AST["Abstract Syntax
        (AbstractSyntax)"]
        Rename["Source Renamer
        (SourceRename)"]
        TypeInf["Type Inference
        (Inference)"]
        CoreIR["CoreIR
        (Typed Lambda Calculus)"]
        
        Source --> Parser
        Parser --> AST
        AST --> Rename
        Rename --> TypeInf
        TypeInf --> CoreIR
    end
    
    subgraph "Middle End (CoreIR to ImpIR)"
        Simplify["Simplification
        (Simplify)"]
        SimpIR["SimpIR
        (First-Order Representation)"]
        Lower["Lowering
        (Lower)"]
        Optimize["Optimization
        (Optimize)"]
        Vectorize["Vectorization
        (Vectorize)"]
        
        CoreIR --> Simplify
        Simplify --> SimpIR
        SimpIR --> Lower
        Lower --> Optimize
        Optimize --> Vectorize
    end
    
    subgraph "Backend (ImpIR to Execution)"
        ImpIR["ImpIR
        (Imperative Representation)"]
        LLVM["LLVM IR
        (ImpToLLVM)"]
        NativeCode["Native Code"]
        Execution["Execution
        (Runtime)"]
        
        Vectorize --> ImpIR
        ImpIR --> LLVM
        LLVM --> NativeCode
        NativeCode --> Execution
    end
    
    TopLevel["Top-Level System (TopLevel)"] --- TypeInf
    TopLevel --- Execution
    
    subgraph "Cross-Cutting Systems"
        Builder["Builder System (Builder)"]
        Error["Error Handling (Err)"]
        ModuleSystem["Module System"]
        AD["Automatic Differentiation
        (Linearize, Transpose)"]
    end
    
    Builder --- CoreIR
    Builder --- SimpIR
    AD --- SimpIR
    Error -.-> Frontend
    Error -.-> "Middle End"
    Error -.-> Backend
    ModuleSystem -.-> TopLevel
```

Sources: [src/lib/Inference.hs:1-133](). [src/lib/Imp.hs:1-76](). [src/lib/TopLevel.hs:1-146](). [src/lib/Simplify.hs:1-137](). [src/lib/Builder.hs:1-112]().

## Intermediate Representations (IRs)

Dex uses a sequence of intermediate representations, each designed for specific compiler phases. The transformation between these IRs enables progressive lowering from high-level functional code to low-level imperative code.

```mermaid
flowchart TD
    subgraph "Core IRs"
        CoreIR["CoreIR
        (Typed Lambda Calculus)"]
        SimpIR["SimpIR
        (First-Order, No Higher-Order Functions)"]
        ImpIR["ImpIR
        (Imperative Code with Explicit Memory)"]
        LLVMIR["LLVM IR
        (Low-level representation)"]
    end
    
    subgraph "IR Components"
        CAtom["CAtom (CoreIR)"]
        CExpr["CExpr (CoreIR)"]
        CType["CType (CoreIR)"]
        
        SAtom["SAtom (SimpIR)"]
        SExpr["SExpr (SimpIR)"]
        SType["SType (SimpIR)"]
        
        IExpr["IExpr (ImpIR)"]
        ImpDecl["ImpDecl (ImpIR)"]
        BufferType["BufferType (ImpIR)"]
    end
    
    CoreIR --> |"Simplify.hs"| SimpIR
    SimpIR --> |"Lower.hs"| SimpIR
    SimpIR --> |"Imp.hs"| ImpIR
    ImpIR --> |"ImpToLLVM.hs"| LLVMIR
    
    CAtom --- CExpr
    CExpr --- CType
    
    SAtom --- SExpr
    SExpr --- SType
    
    IExpr --- ImpDecl
    ImpDecl --- BufferType
    
    subgraph "Type Transformations"
        TypeKind["TypeKind (Type of types)"]
        PiType["Pi Types (Function types)"]
        TabPiType["TabPi Types (Table/array types)"]
        RefType["Ref Types (Mutable references)"]
        DepPairType["Dependent Pair Types"]
    end
    
    CoreIR --- TypeKind
    CoreIR --- PiType
    SimpIR --- TabPiType
    SimpIR --- RefType
    SimpIR --- DepPairType
```

Sources: [src/lib/Types/Core.hs:38-91](). [src/lib/Simplify.hs:64-111](). [src/lib/Imp.hs:583-705]().

### CoreIR

CoreIR is a typed lambda calculus that serves as the initial typed representation after inference. It supports:

- Higher-order functions (via `Lam` constructor)
- Dependent types
- Effect tracking
- Type-level computation

### SimpIR

SimpIR is a first-order representation where:

- All higher-order functions have been eliminated through defunctionalization
- Functions are top-level only
- Code is still in functional form but without closures
- Automatic differentiation operates at this level

### ImpIR

ImpIR is an imperative representation with:

- Explicit memory management
- Mutable variables and references
- Loops instead of recursion
- Flat control flow

Sources: [src/lib/Types/Core.hs:112-158](). [src/lib/Imp.hs:48-76](). [src/lib/IRVariants.hs]().

## Type System

Dex has a sophisticated type system supporting dependent types, effect tracking, and specialized array types.

```mermaid
flowchart TD
    Type["Type System (Types.Core)"]
    
    subgraph "Basic Types"
        BaseType["BaseTypes (Scalar types)"]
        ProdType["Product Types (Tuples)"]
        SumType["Sum Types (Variants)"]
    end
    
    subgraph "Function Types"
        Pi["Pi Types
        (Dependent function types)"]
        EffRow["Effect Rows
        (Effect tracking)"]
    end
    
    subgraph "Array Types"
        TabPi["TabPi
        (Array types)"]
        IxDict["Index Dictionaries
        (Array shape information)"]
    end
    
    subgraph "Other Types"
        DepPair["Dependent Pairs"]
        RefType["Reference Types"]
        DictType["Dictionary Types
        (For type classes)"]
    end
    
    subgraph "Type Inference"
        Inference["Inference Engine
        (Inference.hs)"]
        Unification["Unification Variables"]
        Constraints["Type Constraints"]
        SubtypeRel["Subtyping Relations"]
    end
    
    Type --- BaseType
    Type --- ProdType
    Type --- SumType
    Type --- Pi
    Type --- TabPi
    Type --- DepPair
    Type --- RefType
    Type --- DictType
    
    Pi --- EffRow
    TabPi --- IxDict
    
    Inference --- Unification
    Inference --- Constraints
    Inference --- SubtypeRel
    
    Inference --> Type
```

Sources: [src/lib/Types/Core.hs:38-91](). [src/lib/Inference.hs:159-237](). [src/lib/CheckType.hs:87-132]().

### Type Inference

The type inference system in Dex is based on bidirectional type checking and constraint solving:

1. **Inference Engine**: Implemented primarily in `Inference.hs`, orchestrates the overall inference process
2. **Constraint Collection**: Gathers type constraints during traversal of the AST
3. **Constraint Solving**: Uses unification to solve constraints
4. **Implicit Arguments**: Infers implicit arguments based on type constraints
5. **Effect Tracking**: Infers and checks effect compatibility

The type inference algorithm uses a mixture of:
- Hindley-Milner style inference with unification
- Bidirectional typing for propagating type information
- Local type inference for dependent types

Sources: [src/lib/Inference.hs:376-487](). [src/lib/CheckType.hs:10-36]().

## Builder System

The Builder system is a key abstraction used throughout the compiler to construct well-typed IR terms:

```mermaid
flowchart TD
    subgraph "Builder Hierarchy"
        Builder["Builder
        (Generic builder interface)"]
        ScopableBuilder["ScopableBuilder
        (With lexical scope)"]
        HoistingTopBuilder["HoistingTopBuilder
        (With top-level hoisting)"]
        TopBuilder["TopBuilder
        (For top-level definitions)"]
    end
    
    subgraph "Builder Implementations"
        BuilderT["BuilderT
        (Core implementation)"]
        DoubleBuilderT["DoubleBuilderT
        (With hoisting support)"]
        TopBuilderT["TopBuilderT
        (Top-level implementation)"]
        SimplifyM["SimplifyM
        (Used in simplification)"]
        InfererM["InfererM
        (Used in inference)"]
        ImpM["ImpM
        (Used in imperative lowering)"]
    end
    
    Builder --> ScopableBuilder
    ScopableBuilder --> HoistingTopBuilder
    HoistingTopBuilder --> TopBuilder
    
    Builder --- BuilderT
    ScopableBuilder --- BuilderT
    HoistingTopBuilder --- DoubleBuilderT
    TopBuilder --- TopBuilderT
    
    BuilderT --- SimplifyM
    BuilderT --- InfererM
    BuilderT --- ImpM
    
    subgraph "Common Operations"
        emit["emit
        (Emit expression)"]
        emitDecl["emitDecl
        (Emit declaration)"]
        buildScoped["buildScoped
        (Build with scope)"]
        liftBuilder["liftBuilder
        (Convert between builders)"]
    end
    
    Builder --- emit
    Builder --- emitDecl
    ScopableBuilder --- buildScoped
    HoistingTopBuilder --- liftBuilder
```

Sources: [src/lib/Builder.hs:41-78](). [src/lib/Builder.hs:112-162](). [src/lib/Builder.hs:241-279]().

The Builder system provides a monadic interface for constructing and manipulating IR terms with guarantees about scoping and typing. It handles:

1. **Name generation**: Creating fresh variable names
2. **Scoping**: Managing lexical scope for variables
3. **Declaration emission**: Adding let-bindings to the IR
4. **Hoisting**: Moving expressions to the top level when possible
5. **Environment manipulation**: Extending the environment with new bindings

This abstraction simplifies the implementation of transformations between different IRs and enables a compositional approach to code generation.

Sources: [src/lib/Builder.hs:57-104](). [src/lib/Inference.hs:157-197]().

## Top-Level System and Module Management

The Top-Level system manages the evaluation of Dex programs, module loading, and caching:

```mermaid
flowchart TD
    subgraph "Top-Level Components"
        TopLevel["TopLevel
        (Top-level orchestration)"]
        TopperM["TopperM
        (Top-level monad)"]
        EvalConfig["EvalConfig
        (Configuration options)"]
        TopStateEx["TopStateEx
        (Top-level state)"]
    end
    
    subgraph "Module System"
        LoadedModules["Loaded Modules Map"]
        ModuleEnv["Module Environment"]
        ImportStatus["Import Status"]
        SourceMap["Source Map
        (Name resolution)"]
    end
    
    subgraph "Caching System"
        ModuleCache["Module Evaluation Cache"]
        SpecCache["Specialization Cache"]
        TransCache["Transposition Cache"]
        ObjCodeCache["Object Code Cache"]
    end
    
    subgraph "Execution Modes"
        REPL["REPL Mode"]
        Script["Script Mode"]
        WebUI["Web UI Mode"]
    end
    
    TopLevel --- TopperM
    TopperM --- EvalConfig
    TopperM --- TopStateEx
    
    TopStateEx --- LoadedModules
    TopStateEx --- ModuleCache
    
    ModuleEnv --- ImportStatus
    ModuleEnv --- SourceMap
    
    TopLevel --- REPL
    TopLevel --- Script
    TopLevel --- WebUI
    
    TopLevel --> Inference["Inference Engine"]
    TopLevel --> Simplify["Simplifier"]
    TopLevel --> Lower["Lowering"]
    TopLevel --> Imp["Imperative Compiler"]
    TopLevel --> LLVM["LLVM Generator"]
```

Sources: [src/lib/TopLevel.hs:82-144](). [src/lib/TopLevel.hs:353-418](). [src/dex.hs:45-107]().

### Module System

The module system manages the loading, compilation, and caching of modules:

1. **Module Loading**:
   - Finds module files based on name and library paths
   - Parses module dependencies to determine load order
   - Loads modules transitively

2. **Module Caching**:
   - Caches compiled modules to avoid recompilation
   - Uses content hashing to detect changes
   - Maintains cache across sessions

3. **Module Import**:
   - Brings module definitions into scope
   - Handles transitive imports

Sources: [src/lib/TopLevel.hs:175-217](). [src/lib/TopLevel.hs:374-417]().

## Automatic Differentiation

Dex provides built-in automatic differentiation (AD) through two key systems:

```mermaid
flowchart LR
    subgraph "AD Systems"
        Linearize["Linearize.hs
        (Forward-mode AD)"]
        Transpose["Transpose.hs
        (Reverse-mode AD)"]
    end
    
    subgraph "SimpIR Level AD"
        Jvp["JVP
        (Jacobian-vector product)"]
        Vjp["VJP
        (Vector-Jacobian product)"]
        Grad["Gradient"]
    end
    
    subgraph "AD Implementation"
        LinearizeM["LinearizeM
        (Linearization monad)"]
        TransposeM["TransposeM
        (Transposition monad)"]
        WithTangent["WithTangent
        (Primal+tangent representation)"]
        TangentBuilding["Tangent Building"]
    end
    
    Linearize --> Jvp
    Transpose --> Vjp
    Jvp --> Grad
    Vjp --> Grad
    
    Linearize --- LinearizeM
    Linearize --- WithTangent
    Transpose --- TransposeM
    Transpose --- TangentBuilding
```

Sources: [src/lib/Linearize.hs:7-114](). [src/lib/Transpose.hs:7-37]().

The AD system operates at the SimpIR level after simplification has eliminated higher-order functions. The key components are:

1. **Linearize**: Implements forward-mode AD (computing Jacobian-vector products)
2. **Transpose**: Implements reverse-mode AD (computing vector-Jacobian products)
3. **Tangent Representations**: Manages computing and tracking tangent values
4. **AD Monads**: Special monads for computing derivatives

AD is implemented as a source-to-source transformation, with special handling for:
- Array operations
- Control flow
- Mutable state
- Custom linearization rules

Sources: [src/lib/Linearize.hs:35-113](). [src/lib/Simplify.hs:1-56]().

## Memory Management and Runtime System

```mermaid
flowchart TD
    subgraph "Runtime System"
        Runtime["Runtime.hs
        (Runtime management)"]
        NativeCode["Native Compiled Code"]
        FFI["Foreign Function Interface"]
    end
    
    subgraph "Memory Management"
        RefPtr["Reference Pointers"]
        Heap["Heap Management"]
        TableMem["Array Memory"]
        BufferType["Buffer Types
        (Memory layout)"]
    end
    
    subgraph "Runtime Representations"
        RepVal["RepVal
        (Runtime representation)"]
        Dest["Dest
        (Destination passing)"]
        IndexStructure["Index Structure
        (Array shape)"]
    end
    
    Runtime --> NativeCode
    NativeCode --> RefPtr
    NativeCode --> Heap
    NativeCode --> TableMem
    
    RefPtr --- RepVal
    Heap --- RepVal
    TableMem --- RepVal
    
    RepVal --- Dest
    Dest --- BufferType
    BufferType --- IndexStructure
    
    dexrt["dexrt.cpp
    (Runtime support)"] --- Runtime
    FFI --- Runtime
```

Sources: [src/lib/Imp.hs:583-705](). [src/lib/Runtime.hs]().

### Runtime Representation

Dex uses a specialized runtime representation system that bridges the gap between high-level types and low-level memory:

1. **RepVal**: Represents runtime values with their type and raw storage
2. **Dest**: Represents destinations for values (using destination-passing style)
3. **Buffer Types**: Describes memory layout for arrays and other data structures
4. **Index Structures**: Represents array shapes and access patterns

The memory management system supports:
- Arrays of arbitrary rank
- Nested data structures
- Mutable references
- Region-based memory management

Sources: [src/lib/Imp.hs:134-264](). [src/lib/Imp.hs:584-687]().

## Error Handling System

Dex provides a sophisticated error handling system that powers compiler diagnostics:

```mermaid
flowchart TD
    subgraph "Error Types"
        Err["Err.hs
        (Error definitions)"]
        ParseErr["Parse Errors"]
        SyntaxErr["Syntax Errors"]
        NameErr["Name Resolution Errors"]
        TypeErr["Type Errors"]
        LinErr["Linearization Errors"]
        RuntimeErr["Runtime Errors"]
    end
    
    subgraph "Error Reporting"
        SrcId["Source Identifiers
        (Location tracking)"]
        Fallible["Fallible
        (Error handling typeclass)"]
        Catchable["Catchable
        (Error recovery typeclass)"]
    end
    
    subgraph "Diagnostics"
        TypingInfo["Typing Information"]
        ErrorOutput["Error Message Formatting"]
        SourceInfo["Source Code Information"]
    end
    
    Err --> ParseErr
    Err --> SyntaxErr
    Err --> NameErr
    Err --> TypeErr
    Err --> LinErr
    Err --> RuntimeErr
    
    Err --- SrcId
    Err --- Fallible
    Err --- Catchable
    
    TypeErr --- TypingInfo
    ErrorOutput --- SourceInfo
    SourceInfo --- SrcId
```

Sources: [src/lib/Err.hs]().

The error system provides:
1. **Source tracking**: All errors include source location information
2. **Error categorization**: Errors are categorized by phase (parsing, typing, etc.)
3. **Error recovery**: Some errors can be recovered from to continue compilation
4. **Rich diagnostics**: Type errors include inferred type information

This system is used throughout the compiler to provide informative error messages to users.

Sources: [src/lib/Inference.hs:350-374](). [src/lib/TopLevel.hs:209-232]().

## Compiler Pipeline in Detail

The following table provides more details on the major compilation phases:

| Phase | Input | Output | Key Files | Purpose |
|-------|-------|--------|-----------|---------|
| Parsing | Source Text | UExpr | ConcreteSyntax.hs, AbstractSyntax.hs | Parse source into untyped AST |
| Name Resolution | UExpr | Renamed UExpr | SourceRename.hs | Resolve source names to internal names |
| Type Inference | Renamed UExpr | CoreIR | Inference.hs | Infer types and build typed AST |
| Simplification | CoreIR | SimpIR | Simplify.hs | Eliminate higher-order functions |
| Linearization | SimpIR | SimpIR | Linearize.hs, Transpose.hs | Process AD primitives |
| Lowering | SimpIR | Optimized SimpIR | Lower.hs, Optimize.hs | Lower to more imperative form |
| Vectorization | Optimized SimpIR | Vectorized SimpIR | Vectorize.hs | Vectorize loops |
| Imperative Translation | SimpIR | ImpIR | Imp.hs | Convert to imperative form |
| LLVM Generation | ImpIR | LLVM IR | ImpToLLVM.hs | Generate LLVM code |
| Compilation | LLVM IR | Native Code | LLVM/Compile.hs | Compile to native code |
| Execution | Native Code | Results | Runtime.hs | Execute the compiled code |

Sources: [src/lib/TopLevel.hs:482-516](). [makefile:42-198]().

## System Entry Points

Dex provides several entry points for users:

1. **Command-line Interface** (`dex.hs`):
   - REPL mode for interactive development
   - Script mode for running Dex files
   - Web mode for browser-based development

2. **Foreign Function Interface**:
   - Python bindings for using Dex from Python
   - C API for embedding Dex in other applications

3. **Library Interface**:
   - Haskell API for embedding Dex in Haskell applications

Sources: [src/dex.hs:34-72](). [dex.cabal:261-325]().

## Configuration and Build System

Dex uses Stack or Cabal for building and configuration:

```mermaid
flowchart TD
    subgraph "Build Configuration"
        Stack["Stack
        (Build tool)"]
        Cabal["Cabal
        (Package description)"]
        Makefile["Makefile
        (Build recipes)"]
    end
    
    subgraph "Build Variants"
        Default["Default Build
        (Fast compiler)"]
        Opt["Optimized Build
        (Fast compiled code)"]
        Debug["Debug Build
        (Better error messages)"]
        Prof["Profile Build
        (For profiling)"]
    end
    
    subgraph "Runtime Components"
        LLVM["LLVM
        (Code generation)"]
        dexrt["dexrt.bc
        (Runtime library)"]
        CUDA["CUDA
        (Optional GPU support)"]
    end
    
    Stack --> Default
    Stack --> Opt
    Stack --> Debug
    Stack --> Prof
    
    Cabal --- Stack
    Makefile --- Stack
    
    Default --- LLVM
    Opt --- LLVM
    Debug --- LLVM
    Prof --- LLVM
    
    LLVM --- dexrt
    LLVM --- CUDA
```

Sources: [makefile:42-198](). [dex.cabal:1-149]().

The build system supports several configurations:
- **Default**: Fastest compile time for development
- **Optimized**: Slower compile time but faster Dex execution
- **Debug**: Better error messages and runtime checks
- **Profile**: For profiling the Dex compiler performance

Optional components include:
- CUDA support for GPU execution
- Foreign function interfaces
- Web interface

Sources: [makefile:42-97](). [dex.cabal:150-260]().

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dex.cabal](dex.cabal)
- [lib/prelude.dx](lib/prelude.dx)
- [makefile](makefile)
- [src/dex.hs](src/dex.hs)
- [src/lib/Actor.hs](src/lib/Actor.hs)
- [src/lib/IncState.hs](src/lib/IncState.hs)
- [src/lib/Live/Eval.hs](src/lib/Live/Eval.hs)
- [src/lib/Live/Web.hs](src/lib/Live/Web.hs)
- [src/lib/RenderHtml.hs](src/lib/RenderHtml.hs)
- [src/lib/SourceIdTraversal.hs](src/lib/SourceIdTraversal.hs)
- [src/lib/TopLevel.hs](src/lib/TopLevel.hs)
- [static/dynamic.html](static/dynamic.html)
- [static/index.ts](static/index.ts)
- [static/style.css](static/style.css)
- [tests/adt-tests.dx](tests/adt-tests.dx)
- [tests/eval-tests.dx](tests/eval-tests.dx)
- [tests/type-tests.dx](tests/type-tests.dx)
- [tests/uexpr-tests.dx](tests/uexpr-tests.dx)

</details>



This page provides instructions for installing, building, and running Dex, along with essential information to help you write your first Dex programs. For advanced usage and API details, see the [Compiler Pipeline](#2) and [Module System](#5) documentation.

## Installation

### Dependencies

Before building Dex, you'll need to install the following dependencies:

- [Stack](https://www.haskellstack.org) (Haskell build tool)
- LLVM 12 and Clang 12
- libpng (optional, for graphics support)

#### Platform-specific instructions

**Ubuntu/Debian:**
```bash
apt-get install llvm-12-dev clang-12 libpng-dev
```

**macOS:**
```bash
brew install llvm@12 libpng
# Add LLVM to your PATH
export PATH="$(brew --prefix llvm@12)/bin:$PATH"
```

Sources: [README.md:36-49]()

### Building Dex

Dex offers several build options depending on your needs:

| Build Target | Command | Purpose |
|--------------|---------|---------|
| Development | `make build` | Fast compile time (default for development) |
| Optimized | `make build-opt` | Slower build, faster Dex execution |
| Debug | `make build-dbg` | Includes stack traces and extra checks |
| Profiling | `make build-prof` | For profiling the Dex compiler |

For day-to-day development, the standard development build is recommended:

```bash
make build
```

This will build Dex in development mode and precompile the prelude.

Sources: [makefile:8-46](), [README.md:50-84]()

### Setting Up Path

For convenience, set up an alias for running Dex:

```bash
# Linux
alias dex="stack exec dex -- --lib-path lib"

# macOS
alias dex="stack exec --stack-yaml=stack-macos.yaml dex -- --lib-path lib"
```

Alternatively, you can install Dex to your PATH:

```bash
make install  # Installs to $HOME/.local/bin by default
# Or to specify an installation directory:
PREFIX=$HOME make install  # Installs to $HOME/bin
```

Sources: [README.md:66-73](), [makefile:153-196]()

## Dex Execution Flow

Here's how the Dex system flows from user commands to execution:

```mermaid
flowchart TD
    CLI["Command Line Interface"]
    REPL["REPL Mode\n(Interactive)"]
    Script["Script Mode\n(File Execution)"]
    Web["Web Mode\n(Interactive Notebook)"]
    HTML["HTML Generation"]
    Cache["Cache Management"]
    
    CLI --> REPL
    CLI --> Script
    CLI --> Web
    CLI --> HTML
    CLI --> Cache
    
    REPL --> TopLevel["TopLevel Evaluation"]
    Script --> TopLevel
    Web --> TopLevel
    HTML --> TopLevel
    
    TopLevel --> Parse["Parse Source"]
    Parse --> Rename["Rename Source"]
    Rename --> TypeCheck["Type Check/Infer"]
    TypeCheck --> Simplify["Simplify"]
    Simplify --> Lower["Lower to IR"]
    Lower --> Optimize["Optimize"]
    Optimize --> CodeGen["Generate LLVM"]
    CodeGen --> Execute["Execute"]
    
    subgraph "Runtime"
        Execute
    end
    
    Cache <--> TopLevel
```

Sources: [src/dex.hs:35-193](), [src/lib/TopLevel.hs:9-193]()

## Running Dex

Dex provides multiple execution modes for different use cases:

### REPL Mode

Interactive read-eval-print loop for experimentation:

```bash
dex repl
```

In the REPL, you can:
- Define functions and values with `def` or direct assignment
- Evaluate expressions with `:p expression`
- Check types with `:t expression`
- Generate HTML with `:html expression`
- Import modules with `import module_name`

Sources: [src/dex.hs:57-64](), [src/lib/TopLevel.hs:169-203]()

### Script Mode

Execute Dex files:

```bash
dex script path/to/file.dx
```

Options:
- `-O`: Enable optimization
- `--outfmt result-only`: Only show results, not the full literate output

Sources: [src/dex.hs:47-56](), [makefile:142-144]()

### Web Mode

Interactive notebook interface with automatic updates:

```bash
dex web path/to/file.dx
```

This starts a web server at http://localhost:8000 that displays your code with interactive visualizations and automatic reloading when the file changes.

Sources: [src/dex.hs:65-66](), [src/lib/Live/Web.hs:27-32]()

### HTML Generation

Generate static HTML pages from Dex files:

```bash
dex generate-html path/to/file.dx output_path
```

Sources: [src/dex.hs:67-69](), [src/lib/Live/Web.hs:36-41](), [src/lib/RenderHtml.hs:269-296]()

## Module System and Project Organization

### Dex Module Structure

Dex uses a modular system with library paths and caching for efficient development:

```mermaid
flowchart TD
    subgraph "User Code"
        MainFile["User .dx File"]
        UserModules["User Modules"]
    end
    
    subgraph "Library System"
        Prelude["prelude.dx\n(Always Loaded)"]
        CoreLibs["Core Libraries\n(linalg.dx, plot.dx, etc.)"]
    end
    
    subgraph "Module Resolution"
        LibPath["Library Path Resolution"]
        ModuleCache["Module Cache"]
    end
    
    MainFile --> Import["import statements"]
    Import --> LibPath
    LibPath --> CoreLibs
    LibPath --> UserModules
    LibPath --> Prelude
    
    CoreLibs --> ModuleCache
    UserModules --> ModuleCache
    Prelude --> ModuleCache
    
    ModuleCache --> Compilation["Compilation"]
```

Sources: [src/lib/TopLevel.hs:195-204](), [src/lib/TopLevel.hs:386-417](), [src/lib/TopLevel.hs:692-745]()

### Library Path

Dex searches for modules in specified library paths, which can be set via:

```bash
dex --lib-path path1:path2:BUILTIN_LIBRARIES ...
```

The special path `BUILTIN_LIBRARIES` refers to the built-in library directory, which contains the prelude and standard libraries.

Sources: [src/dex.hs:147-151](), [src/dex.hs:180-192]()

### File Structure

A typical Dex project might have this structure:

```
my-project/
├── lib/           # Custom modules
│   ├── module1.dx
│   └── module2.dx
├── examples/      # Example programs
│   └── example1.dx
└── main.dx        # Main program
```

To run with custom modules:

```bash
dex --lib-path lib script main.dx
```

Sources: [makefile:413-457]()

## Your First Dex Program

Let's create and run a simple Dex program to calculate π using a Monte Carlo method:

1. Create a file named `pi.dx` with the following content:

```
'# Estimating π using Monte Carlo

def estimatePi(n: Nat) -> Float =
  -- Generate n random points in the unit square
  k = new_key 0
  points = for i:(Fin n).
    (x, y) = rand_pair $ ixkey k i
    (x, y)
  
  -- Count points in the unit circle
  circlePoints = sum $ for i.
    p = points[i]
    (x, y) = p
    if sq x + sq y <= 1.0
      then 1.0
      else 0.0
  
  -- Estimate π as 4 * (points in circle / total points)
  4.0 * circlePoints / n_to_f n

:p estimatePi 10000
```

2. Run the program:

```bash
dex script pi.dx
```

The output should show an approximation of π, along with the original code.

Sources: [tests/eval-tests.dx:37-41](), [README.md:127-133]()

## Caching and Performance

Dex uses a caching system to avoid recompiling unchanged code:

- Modules are cached after compilation
- The cache can be cleared with `dex clean`
- The cache is stored in `~/.cache/dex/dex.cache`

For optimized execution, use the `-O` flag:

```bash
dex -O script my_program.dx
```

Sources: [src/lib/TopLevel.hs:725-787](), [makefile:155-159]()

## Available Commands and Options

Here's a summary of Dex's key commands and options:

| Command | Description |
|---------|-------------|
| `dex repl` | Start interactive REPL |
| `dex script <file>` | Execute a Dex script |
| `dex web <file>` | Start web interface for a file |
| `dex generate-html <file> <out>` | Generate HTML from a Dex file |
| `dex clean` | Clear the compilation cache |

| Option | Description |
|--------|-------------|
| `-O` | Enable optimization |
| `--lib-path PATH` | Set library path (colon-separated) |
| `--prelude FILE` | Specify alternative prelude file |
| `--backend BACKEND` | Choose backend (llvm, llvm-mc) |
| `--loglevel LEVEL` | Set log level (normal, debug) |

Sources: [src/dex.hs:110-154](), [makefile:142-144]()

## Next Steps

After getting your first Dex programs running, you might want to explore:

1. [Type System](#2.2) - Understanding Dex's powerful type system
2. [Module System](#5) - Working with modules and imports
3. [Standard Library](#9) - Leveraging Dex's built-in functions
4. [Example Applications](#10) - Learning from more complex examples

Check out the examples in the `examples/` directory for inspiration:
- Ray tracing
- Neural networks
- Molecular dynamics simulations
- And more!

Sources: [README.md:10-29]()

---

# Page: Compiler Pipeline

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

# Page: Frontend: Parsing and Name Resolution

# Frontend: Parsing and Name Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/AbstractSyntax.hs](src/lib/AbstractSyntax.hs)
- [src/lib/ConcreteSyntax.hs](src/lib/ConcreteSyntax.hs)
- [src/lib/Err.hs](src/lib/Err.hs)
- [src/lib/Lexing.hs](src/lib/Lexing.hs)
- [src/lib/SourceRename.hs](src/lib/SourceRename.hs)
- [src/lib/Subst.hs](src/lib/Subst.hs)
- [src/lib/Types/Source.hs](src/lib/Types/Source.hs)

</details>



This page documents the frontend components of the Dex compiler pipeline, which transform source code into a name-resolved abstract syntax tree. The frontend consists of several distinct stages: lexical analysis, concrete syntax parsing, abstract syntax transformation, and name resolution. For information about what happens next in the pipeline, see [Type Inference](#2.2).

## Overview of the Frontend Pipeline

The Dex frontend processes source code through a series of well-defined transformations:

```mermaid
flowchart LR
    Source["Source Code (.dx)"]
    Tokens["Lexed Tokens"]
    CST["Concrete Syntax Tree (Group)"]
    AST["Abstract Syntax Tree (UExpr/UTopDecl)"]
    RenamedAST["Renamed AST (with internal names)"]
    
    Source --> |"Lexing.hs"| Tokens
    Tokens --> |"ConcreteSyntax.hs"| CST
    CST --> |"AbstractSyntax.hs"| AST
    AST --> |"SourceRename.hs"| RenamedAST
    RenamedAST --> |"To type inference"| NextPhase
```

Sources: [src/lib/Lexing.hs:43-54](), [src/lib/ConcreteSyntax.hs:7-13](), [src/lib/AbstractSyntax.hs:7-47](), [src/lib/SourceRename.hs:9-13]()

The pipeline is deliberately structured to separate concerns:
- **Lexing and concrete syntax parsing** handle grouping and operator precedence
- **Abstract syntax transformation** validates the semantic structure
- **Name resolution** connects name occurrences to their definitions

## Lexical Analysis

The lexer in `Lexing.hs` converts raw source text into tokens with source position information.

### Lexer Components

```mermaid
classDiagram
    class ParseCtx {
        curIndent: Int
        canBreak: Bool
        prevWhitespace: Bool
        sourceIdCounter: Int
        curAtomicLexemes: [SrcId]
        curLexemeInfo: LexemeInfo
    }
    
    class LexemeInfo {
        lexemeList: SnocList SrcId
        lexemeInfo: Map SrcId (LexemeType, Span)
    }
    
    class LexemeType {
        <<enumeration>>
        Keyword
        Symbol
        TypeName
        LowerName
        UpperName
        LiteralLexeme
        StringLiteralLexeme
        MiscLexeme
    }
    
    class Parser {
        StateT ParseCtx (Parsec Void Text)
    }
    
    Parser --> ParseCtx
    ParseCtx --> LexemeInfo
    LexemeInfo --> LexemeType
```

Sources: [src/lib/Lexing.hs:32-39](), [src/lib/Types/Source.hs:67-75](), [src/lib/Types/Source.hs:80-82]()

The lexer recognizes several categories of tokens:

| Lexeme Type | Examples | Parser Function |
|-------------|----------|----------------|
| Keywords | `def`, `for`, `if`, `enum` | `keyWord` |
| Symbols | `+`, `-`, `:`, `->`, `=` | `sym`, `anySym` |
| Identifiers | Variable/type names | `anyCaseName`, `anyName` |
| Literals | Numbers, strings, characters | `natLit`, `strLit`, `charLit` |

Sources: [src/lib/Lexing.hs:89-130](), [src/lib/Lexing.hs:146-165]()

### Source Tracking

Each lexeme is assigned a unique `SrcId` that is used for error reporting and source position tracking:

```mermaid
flowchart LR
    Source["Source Text"] --> Lexer["Lexer"]
    Lexer --> Tokens["Tokens with SrcIds"]
    Lexer --> LexemeInfo["LexemeInfo mapping SrcIds to positions"]
    
    subgraph "Error Reporting"
        Error["Error with SrcId"]
        LexemeInfo --> SourcePosition["Source Position (line, column)"]
        Error --> SourcePosition
    end
```

Sources: [src/lib/Lexing.hs:332-337](), [src/lib/Err.hs:41-45](), [src/lib/Types/Source.hs:78-82]()

## Concrete Syntax Parsing

The parser in `ConcreteSyntax.hs` builds a concrete syntax tree (CST) focused on correct grouping and operator precedence.

### Key Data Structures

```mermaid
classDiagram
    class Group {
        CLeaf CLeaf
        CPrim PrimName [GroupW]
        CParens [GroupW]
        CBrackets [GroupW]
        CBin Bin GroupW GroupW
        CJuxtapose Bool GroupW GroupW
        CPrefix SourceNameW GroupW
        CLambda [GroupW] CSBlock
        CFor ForKind [GroupW] CSBlock
        CCase GroupW [CaseAlt]
        CIf GroupW CSBlock (Maybe CSBlock)
        CDo CSBlock
        CArrow GroupW (Maybe CEffs) GroupW
        CWith GroupW WithClause
    }
    
    class CTopDecl {
        CSDecl LetAnn CSDecl
        CData SourceNameW (Maybe ExplicitParams) (Maybe GivenClause) [(SourceNameW, Maybe ExplicitParams)]
        CStruct SourceNameW (Maybe ExplicitParams) (Maybe GivenClause) [(SourceNameW, GroupW)] [(LetAnn, CDef)]
        CInterface SourceNameW ExplicitParams [(SourceNameW, GroupW)]
        CInstanceDecl CInstanceDef
    }
    
    class CSBlock {
        IndentedBlock SrcId [CSDeclW]
        ExprBlock GroupW
    }
    
    CTopDecl --> CSDecl
    Group --> CLeaf
    Group --> CParens
```

Sources: [src/lib/Types/Source.hs:221-238](), [src/lib/Types/Source.hs:172-192](), [src/lib/Types/Source.hs:276-279]()

### Operator Precedence

Operator precedence is defined as a table of operator groups, with higher precedence operators appearing earlier in the list:

```mermaid
flowchart TD
    HighPrecedence["High Precedence (Prefix Ops)"] --> app["Function Application (space)"]
    app --> unary["Unary Operators (-, +)"]
    unary --> mul["Multiplicative (*, /)"]
    mul --> add["Additive (+, -)"]
    add --> cmp["Comparisons (<, <=, etc.)"]
    cmp --> eq["Equality (==, !=)"]
    eq --> and["Logical AND (&&)"]
    and --> or["Logical OR (||)"]
    or --> arrows["Arrows (->>, =>, ->)"]
    arrows --> dollar["Function Application ($)"]
    dollar --> LowPrecedence["Low Precedence (=, :)"]
```

Sources: [src/lib/ConcreteSyntax.hs:590-624]()

### Parsing Process

1. The `sourceBlock` function parses a top-level source block
2. Within blocks, the parser handles declarations and expressions
3. Expressions are parsed using a precedence climbing algorithm through `makeExprParser`

Sources: [src/lib/ConcreteSyntax.hs:93-101](), [src/lib/ConcreteSyntax.hs:583-587]()

## Abstract Syntax Transformation

The module `AbstractSyntax.hs` converts the concrete syntax tree into a typed abstract syntax tree (AST).

### Purpose

While concrete syntax focuses on grouping and precedence, abstract syntax ensures semantic validity:
- Verifies that constructs are used in appropriate contexts
- Distinguishes between different uses of the same syntax (e.g., `[]` for tables vs. patterns)
- Creates a properly typed AST ready for name resolution

### Key Data Structures

```mermaid
classDiagram
    class UExpr {
        UVar SourceNameOr UVar
        ULit LitVal
        ULam ULamExpr
        UPi UPiExpr
        UApp UExpr [UExpr] [UNamedArg]
        UTabPi UTabPiExpr
        UDepPairTy UDepPairType
        UDepPair UExpr UExpr
        UTabApp UExpr [UExpr]
        UFor Direction UForExpr
        UCase UExpr [UAlt]
        UDo UBlock
        UHole
        UTypeAnn UExpr UExpr
        UTabCon [UExpr]
        UPrim PrimName [UExpr]
        UFieldAccess UExpr FieldName
    }
    
    class UTopDecl {
        ULocalDecl UDecl
        UDataDefDecl UDataDef UBinder [UBinder]
        UStructDecl UBinder UStructDef
        UInterface [UAnnBinder] [UType] UBinder [UBinder]
        UInstance SourceNameOr [UAnnBinder] [UExpr] [UMethodDef] UBinder AppExplicitness
    }
```

Sources: [src/lib/Types/Source.hs:330-351](), [src/lib/Types/Source.hs:398-424]()

### Transformation Process

The transformation occurs through a series of functions that validate and convert each kind of syntax construct:

1. `expr`: Converts concrete expressions to abstract expressions
2. `topDecl`: Transforms top-level declarations
3. `block`: Processes code blocks
4. `pat`: Processes patterns for binding variables

Sources: [src/lib/AbstractSyntax.hs:69-77](), [src/lib/AbstractSyntax.hs:106-135](), [src/lib/AbstractSyntax.hs:419-534](), [src/lib/AbstractSyntax.hs:286-316]()

## Name Resolution

Name resolution, implemented in `SourceRename.hs`, connects name occurrences to their definitions and transforms source names into internal names.

### Name Representation Evolution

```mermaid
flowchart LR
    SourceName["SourceName
    (string in source code)"]
    
    SourceNameOr["SourceNameOr
    (during renaming)"]
    
    InternalName["InternalName
    (after renaming)"]
    
    SourceName --> |"before renaming"| SourceNameOr
    SourceNameOr --> |"after renaming"| InternalName
    
    subgraph "SourceNameOr UVar"
        SourceName_["SourceName SrcId SourceName"]
        InternalName_["InternalName SrcId SourceName (UVar)"]
    end
```

Sources: [src/lib/Types/Source.hs:49-57](), [src/lib/SourceRename.hs:108-126]()

### Name Resolution Process

```mermaid
flowchart TD
    AST["Abstract Syntax Tree
    (with SourceNames)"]
    
    SourceMap["SourceMap
    (Name lookup table)"]
    
    RenamedAST["Renamed AST
    (with InternalNames)"]
    
    AST --> |"renameSourceNamesTopUDecl"| RenamedAST
    AST --> |"builds"| SourceMap
    SourceMap --> |"lookupSourceName"| RenamedAST
    
    subgraph "Error Detection"
        CheckUnbound["Check unbound variables"]
        CheckAmbiguous["Check ambiguous names"]
        CheckShadowing["Check illegal shadowing"]
        
        SourceMap --> CheckUnbound
        SourceMap --> CheckAmbiguous
        SourceMap --> CheckShadowing
    end
```

Sources: [src/lib/SourceRename.hs:30-39](), [src/lib/SourceRename.hs:114-126]()

### Source Map

The `SourceMap` maps source names to their definitions and is used for both name resolution and error reporting:

```mermaid
classDiagram
    class SourceMap {
        fromSourceMap: Map SourceName [SourceNameDef]
    }
    
    class SourceNameDef {
        LocalVar SrcId UVar
        ModuleVar TopNameDescription (Maybe UVar)
    }
    
    class UVar {
        UAtomVar Name
        UTyConVar Name
        UDataConVar Name
        UClassVar Name
        UMethodVar Name
        UPunVar Name
    }
    
    SourceMap --> SourceNameDef
    SourceNameDef --> UVar
```

Sources: [src/lib/Types/Source.hs:564-566](), [src/lib/Types/Source.hs:558-562](), [src/lib/Types/Source.hs:298-306]()

### Renaming Process

1. For each declaration, the renamer processes patterns and bindings first
2. For each name occurrence, it looks up the name in the `SourceMap`
3. If found, it converts the `SourceName` to an `InternalName`
4. If not found, it reports an appropriate error

Sources: [src/lib/SourceRename.hs:114-126](), [src/lib/SourceRename.hs:282-316]()

## Error Handling

Error handling throughout the frontend pipeline produces user-friendly errors with source locations.

### Error Types

Three main error types are relevant to the frontend:

| Error Type | Description | Examples |
|------------|-------------|----------|
| `ParseErr` | Low-level parsing errors | Unclosed parentheses, invalid tokens |
| `SyntaxErr` | Higher-level syntax errors | Bad patterns, unexpected constraints |
| `NameErr` | Name resolution errors | Unbound variables, ambiguous names |

Sources: [src/lib/Err.hs:77-79](), [src/lib/Err.hs:81-99](), [src/lib/Err.hs:102-114]()

### Source Tracking for Errors

Each error includes a `SrcId` that can be mapped back to the original source position:

```mermaid
flowchart LR
    Error["Error with SrcId"] --> LexemeInfo["LexemeInfo"]
    LexemeInfo --> SourcePos["Source Position (line, column)"]
    SourcePos --> Highlight["Highlighted code in error message"]
```

Sources: [src/lib/Err.hs:49-59](), [src/lib/Types/Source.hs:80-82]()

## Summary

The Dex frontend pipeline transforms source code into a well-formed, name-resolved abstract syntax tree through these key steps:

1. **Lexing**: Tokenizing source code with position information
2. **Concrete Syntax Parsing**: Building a syntax tree focused on grouping and precedence
3. **Abstract Syntax Transformation**: Validating semantics and creating a typed AST
4. **Name Resolution**: Connecting names to their definitions

This modular design makes the compiler more maintainable and improves error reporting by separating syntactic concerns from semantic ones.

---

# Page: Type Inference

# Type Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/Builder.hs](src/lib/Builder.hs)
- [src/lib/CheapReduction.hs](src/lib/CheapReduction.hs)
- [src/lib/CheckType.hs](src/lib/CheckType.hs)
- [src/lib/Core.hs](src/lib/Core.hs)
- [src/lib/Err.hs](src/lib/Err.hs)
- [src/lib/Imp.hs](src/lib/Imp.hs)
- [src/lib/Inference.hs](src/lib/Inference.hs)
- [src/lib/Linearize.hs](src/lib/Linearize.hs)
- [src/lib/Name.hs](src/lib/Name.hs)
- [src/lib/PPrint.hs](src/lib/PPrint.hs)
- [src/lib/QueryType.hs](src/lib/QueryType.hs)
- [src/lib/Simplify.hs](src/lib/Simplify.hs)
- [src/lib/Transpose.hs](src/lib/Transpose.hs)
- [src/lib/Types/Core.hs](src/lib/Types/Core.hs)

</details>



This page documents the type inference system of Dex, which is responsible for determining the types of expressions in a program even when type annotations aren't explicitly provided. Type inference bridges the gap between the syntactic representation of a program and its semantic meaning by ensuring type safety and enabling features like polymorphism and higher-order functions.

For details on how types are represented in the IR after type inference, see [CoreIR and Type System](#3.1). For information about type checking and type validation, see [Simplification and Optimization](#2.3).

## Overview of Type Inference in Dex

Dex employs a sophisticated constraint-based bidirectional type inference system. The type inference process:

1. Takes input from the renamed abstract syntax tree
2. Infers types for expressions and resolves type variables
3. Checks validity of inferred types
4. Produces fully-typed Core IR for further compilation

The inference engine handles several advanced features:
- Dependent types
- Type classes and dictionaries
- Implicit arguments
- Effect tracking
- Partial application

```mermaid
flowchart TB
    subgraph TypeInference["Type Inference System"]
        direction TB
        AST["Renamed Abstract Syntax"] --> BiDir["Bidirectional Type Checker"]
        BiDir --> Infer["Bottom-up Inference"]
        BiDir --> Check["Top-down Checking"]
        
        Infer --> Solver["Constraint Solver"]
        Check --> Solver
        
        Solver --> Unification["Unification"]
        Solver --> InstInf["Instance Inference"]
        
        Unification --> CoreIR["Typed CoreIR"]
        InstInf --> CoreIR
    end
    
    AST --- |"Input"| TypeInference
    TypeInference --- |"Output"| CoreIR
```

Sources: [src/lib/Inference.hs:50-137](). This diagram shows the high-level flow of type inference in Dex.

## Key Components

### The InfererM Monad

The type inference system is built around the `InfererM` monad, which combines:
- Substitution management for type variables
- Effect tracking
- Error reporting with source locations
- Constraint generation and solving

```mermaid
flowchart TB
    subgraph "InfererM Monad Structure"
        direction TB
        SubstReader["Substitution Reader\n(for type variables)"]
        EffState["Effect State\n(tracks allowed effects)"]
        BuilderT["Builder\n(for CoreIR)"]
        ExceptT["Exception Handling"]
        TypeInfo["Type Info\n(for error messages)"]
        
        SubstReader --> EffState
        EffState --> BuilderT
        BuilderT --> ExceptT
        ExceptT --> TypeInfo
    end
```

Sources: [src/lib/Inference.hs:147-161]()

### The SolverM Monad

Built on top of `InfererM`, the `SolverM` monad is responsible for:
- Generating and solving type constraints
- Managing type unification variables
- Handling dictionary synthesis
- Implementing zonking (applying substitutions to eliminate type variables)

```mermaid
flowchart LR
    subgraph "Type Inference Monads"
        direction TB
        InfererM["InfererM\n(Main type inference)"]
        SolverM["SolverM\n(Constraint solving)"]
        
        SolverM --> InfererM
    end
    
    subgraph "Solver Operations"
        direction TB
        Zonk["zonk\n(Apply substitutions)"]
        Subst["applySolverSubst\n(Type variable substitution)"]
        Unify["addConstraint\n(Type unification)"]
        Dict["withFreshDictVar\n(Dictionary synthesis)"]
        
        Zonk --> Subst
        Unify --> Subst
        Dict --> Subst
    end
    
    SolverM --> Solver
```

Sources: [src/lib/Inference.hs:184-247](), [src/lib/Inference.hs:277-323]()

### Type Variables and Constraints

The type inference system uses several kinds of type variables:

| Variable Type | Purpose | Creation Function |
|---------------|---------|-------------------|
| Unification Variables | Type inference | `withFreshUnificationVar` |
| Dictionary Variables | Type class instances | `withFreshDictVar` |
| Skolem Variables | Universal quantification | `withFreshBinderInf` |

Constraints in the system include:
- Type equality constraints
- Effect constraints (for effect typing)
- Instance constraints (for typeclass resolution)

Sources: [src/lib/Inference.hs:248-337]()

## The Bidirectional Type Inference Algorithm

Dex uses a bidirectional type inference algorithm that combines:
1. **Bottom-up** mode (`Infer`): Synthesize types from expressions without type annotations
2. **Top-down** mode (`Check`): Verify that expressions conform to expected types

```mermaid
flowchart TB
    subgraph "Bidirectional Algorithm"
        direction TB
        Expr["Source Expression"]
        
        Expr --> CheckOrInfer["checkOrInfer"]
        CheckOrInfer -->|"Check mode"| TopDown["topDown\n(Type checking)"]
        CheckOrInfer -->|"Infer mode"| BottomUp["bottomUp\n(Type synthesis)"]
        
        TopDown --> TopDownExplicit["topDownExplicit\n(Explicit args)"]
        TopDown --> TopDownPartial["topDownPartial\n(Partial application)"]
        
        BottomUp --> BottomUpExplicit["bottomUpExplicit\n(No implicit instantiation)"]
        BottomUpExplicit --> InstSigma["instantiateSigma\n(Implicit args)"]
    end
```

Sources: [src/lib/Inference.hs:394-486]()

### Bottom-Up Inference

Bottom-up inference synthesizes types from expressions without an expected type:

1. For variables, look up their type in the environment
2. For literals, infer their most general type
3. For applications, infer the function type and argument types, then check compatibility
4. For lambdas, introduce inference variables for parameter types and infer the body

The function `bottomUp` handles this mode, and it's implemented in [src/lib/Inference.hs:485-576]().

### Top-Down Checking

Top-down checking verifies that an expression conforms to an expected type:

1. For lambdas, use the expected function type to check the body
2. For applications, check the function and arguments against the expected type
3. For literals, check that they can be coerced to the expected type
4. For other expressions, infer their type and check compatibility

The function `topDown` handles this mode, and it's implemented in [src/lib/Inference.hs:399-484]().

### Handling Special Cases

#### Lambda Expressions

Lambda expressions require special handling in bidirectional typing:
- In checking mode, the expected type guides parameter typing
- In inference mode, fresh inference variables are created for parameters

```mermaid
flowchart LR
    subgraph "Lambda Inference"
        direction TB
        Lambda["Lambda Expression"]
        
        Lambda -->|"Check mode"| CheckLam["checkULam\n(Use expected type)"]
        Lambda -->|"Infer mode"| InferLam["inferULam\n(Create type variables)"]
        
        CheckLam --> EtaExpand["etaExpandPartialPi\n(Handle partial application)"]
        InferLam --> ImplicitParams["Handle implicit parameters"]
    end
```

Sources: [src/lib/Inference.hs:1470-1562]()

#### Application Expressions

Application expressions involve:
- Inferring the function type
- Checking argument compatibility 
- Handling named and positional arguments
- Resolving implicit arguments

The main function for this is `checkOrInferApp` in [src/lib/Inference.hs:769-786]().

#### Dictionary Synthesis

For type classes, Dex automatically synthesizes dictionaries through:
1. Looking up matching instances
2. Constructing superclass dictionaries
3. Resolving instance constraints

The synthesis process is implemented in [src/lib/Inference.hs:1979-2118]().

## Top-Level Interface

The top-level interface to the type inference system consists of three main functions:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `checkTopUType` | Check a user-provided type | [src/lib/Inference.hs:52-54]() |
| `inferTopUExpr` | Infer the type of an expression | [src/lib/Inference.hs:56-58]() |
| `inferTopUDecl` | Infer the type of a declaration | [src/lib/Inference.hs:65-131]() |

These functions utilize the `InfererM` monad internally but expose a simpler interface to the rest of the compiler.

```mermaid
flowchart TB
    subgraph "Type Inference API"
        direction TB
        Source["Source Code"]
        
        Source -->|"Type expression"| checkTopUType["checkTopUType"]
        Source -->|"Expression"| inferTopUExpr["inferTopUExpr"]
        Source -->|"Declaration"| inferTopUDecl["inferTopUDecl"]
        
        checkTopUType --> liftInfererM["liftInfererM"]
        inferTopUExpr --> liftInfererM
        inferTopUDecl --> liftInfererM
        
        liftInfererM --> InfererM["InfererM Monad"]
        
        InfererM --> CoreIR["Typed CoreIR"]
    end
```

Sources: [src/lib/Inference.hs:50-138]()

## Integration with the Compiler Pipeline

Type inference fits into Dex's compiler pipeline as follows:

```mermaid
flowchart TB
    subgraph "Compiler Pipeline"
        direction TB
        Source["Source Code (.dx)"]
        Parser["Parser/Lexer"]
        AbstractSyntax["Abstract Syntax"]
        SourceRename["Source Renamer"]
        
        TypeInference["Type Inference\n(Inference.hs)"]
        CoreIR["CoreIR"]
        Simplify["Simplification"]
        SimpIR["SimpIR"]
        Lower["Lowering"]
        
        Source --> Parser
        Parser --> AbstractSyntax
        AbstractSyntax --> SourceRename
        SourceRename --> TypeInference
        TypeInference --> CoreIR
        CoreIR --> Simplify
        Simplify --> SimpIR
        SimpIR --> Lower
    end
```

Sources: Based on the high-level architecture diagram provided earlier.

## Type Systems and Representations

Dex's type system encompasses several layers:

| Type Representation | Phase | Purpose |
|---------------------|-------|---------|
| UType | Source | Untyped representation from parser |
| CType | CoreIR | Fully typed core representation |
| SType | SimpIR | Simplified representation |
| IType | ImpIR | Low-level imperative representation |

The `Type` data structure in CoreIR is defined in [src/lib/Types/Core.hs:43-46]() and includes:
- Base types (scalars, etc.)
- Product types (tuples)
- Sum types (variants)
- Function types
- Reference types
- Higher-kinded types

Sources: [src/lib/Types/Core.hs:43-93]()

## Error Handling in Type Inference

Type inference errors are reported with source locations for better diagnostics:

```mermaid
flowchart TB
    subgraph "Error Handling"
        direction TB
        TypeErr["Type Errors"]
        
        TypeErr --> UnificationFailure["UnificationFailure\n(Type mismatch)"]
        TypeErr --> OccursCheck["OccursCheckFailure\n(Recursive types)"]
        TypeErr --> AmbiguousInfVar["AmbiguousInferenceVar\n(Insufficient constraints)"]
        TypeErr --> DisallowedEffects["DisallowedEffects\n(Effect violations)"]
        
        UnificationFailure --> emitTypeInfo["emitTypeInfo\n(Source tracking)"]
        OccursCheck --> emitTypeInfo
        AmbiguousInfVar --> emitTypeInfo
        DisallowedEffects --> emitTypeInfo
    end
```

Sources: [src/lib/Inference.hs:353-361](), [src/lib/Err.hs:116-155]()

## Implementation Challenges

Several advanced features make Dex's type inference particularly sophisticated:

1. **Dependent types** require evaluating expressions during type checking
2. **Effect tracking** ensures effects are handled appropriately
3. **Dictionary passing** for type classes is implicit in the source but explicit in CoreIR
4. **Polymorphism** with implicit instantiation requires careful handling
5. **Bidirectional typing** requires coordinating synthesis and checking modes

The constraint-based approach helps manage this complexity by separating constraint generation from constraint solving.

Sources: Analysis of [src/lib/Inference.hs]()

---

# Page: Simplification and Optimization

# Simplification and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/Imp.hs](src/lib/Imp.hs)
- [src/lib/Inference.hs](src/lib/Inference.hs)
- [src/lib/Lower.hs](src/lib/Lower.hs)
- [src/lib/Optimize.hs](src/lib/Optimize.hs)
- [src/lib/PPrint.hs](src/lib/PPrint.hs)
- [src/lib/Simplify.hs](src/lib/Simplify.hs)
- [src/lib/Vectorize.hs](src/lib/Vectorize.hs)
- [tests/opt-tests.dx](tests/opt-tests.dx)

</details>



This page explains the transformation processes that convert high-level Dex code with rich features into efficient, executable code. These processes include simplification (which removes high-level constructs), optimization (which improves performance), lowering (which prepares for execution), and vectorization (which exploits SIMD operations).

For information about type inference prior to simplification, see [Type Inference](#2.2). For details about the backend code generation that follows optimization, see [Backend and Code Generation](#2.4).

## Simplification Pipeline Overview

The simplification phase transforms CoreIR (which contains first-class functions and other high-level constructs) into SimpIR (which is first-order and closer to machine code).

```mermaid
flowchart TB
    subgraph "Simplification Process"
        direction TB
        CoreIR["CoreIR (with first-class functions)"] --> Simplify["Simplify.hs"]
        Simplify --> SimpIR["SimpIR (first-order code)"]
        
        subgraph "Actions"
            direction TB
            Inlining["Function Inlining"]
            AD["Automatic Differentiation"]
            Exceptions["Exception Handling"]
            Peephole["Peephole Optimizations"]
        end
        
        Simplify --- Inlining
        Simplify --- AD
        Simplify --- Exceptions
        Simplify --- Peephole
    end
```

Sources: [src/lib/Simplify.hs:38-60]()

### Function Elimination

The primary purpose of simplification is to eliminate first-class functions by inlining them at their use sites. This is necessary because the Dex surface language supports first-class functions, but the code generation backend doesn't handle them directly.

```mermaid
flowchart LR
    CoreExpr["CoreIR Expression\nf(x) where f = λy.y+1"] --> Simplify["simplifyExpr"]
    Simplify --> SimplifiedExpr["SimpIR Expression\nx+1"]
```

The simplification process handles functions differently based on their annotations:

- Regular functions are fully inlined
- Functions explicitly tagged `@noinline` remain at toplevel but get specialized until they are first-order
- Builtin and foreign functions receive special handling

Sources: [src/lib/Simplify.hs:385-417](), [src/lib/Simplify.hs:514-546]()

### Automatic Differentiation Handling

During simplification, the `Linearize` and `Transpose` operations for automatic differentiation are discharged by:

1. For `Linearize`: The code is transformed according to linearization rules
2. For `Transpose`: Appropriate transposition rules are applied

This process allows Dex to support automatic differentiation while generating efficient code without runtime differentiation overhead.

Sources: [src/lib/Simplify.hs:50-52]()

### Peephole Optimizations

The simplifier also performs various simple local optimizations:
- Constant folding
- Case-of-known-constructor simplification
- Projecting known elements from products
- Unwrapping newtypes

While not guaranteed to find all optimization opportunities, these transformations help produce more efficient code during simplification.

Sources: [src/lib/Simplify.hs:57-60](), [src/lib/Simplify.hs:123-151]()

## Optimization Passes

After simplification, the code goes through several optimization passes managed by the `optimize` function:

```mermaid
flowchart TB
    SimpIR["SimpIR (simplified)"] --> DCE1["dceTop (Dead Code Elimination)"]
    DCE1 --> Unroll["unrollLoops"]
    Unroll --> DCE2["dceTop (Cleanup)"]
    DCE2 --> LICM["hoistLoopInvariant"]
    LICM --> OptimizedIR["Optimized SimpIR"]
```

Sources: [src/lib/Optimize.hs:30-34]()

### Dead Code Elimination

Dead code elimination (DCE) removes unused declarations and expressions. The `dceTop` function is applied twice in the optimization pipeline:

1. Initially to clean up user code
2. After loop unrolling to clean up transformed code

DCE works by tracking free variables in expressions to determine which declarations are actually used and removing those that aren't.

```mermaid
flowchart LR
    BeforeDCE["x = 1 + 2\ny = 3 + 4\nreturn x"] --> DCE["dceTop"]
    DCE --> AfterDCE["x = 1 + 2\nreturn x"]
```

Sources: [src/lib/Optimize.hs:214-303]()

### Loop Unrolling

Loop unrolling replaces small loops with known iteration counts with their expanded bodies, eliminating loop overhead. The `unrollLoops` function uses a cost model to determine when unrolling is beneficial:

```
(bodyCost + 1) * iterationCount <= unrollBlowupThreshold
```

Where `unrollBlowupThreshold` is set to 12.

For example, this transformation:

```
for i:(Fin 3). i + 1
```

Becomes:

```
[0+1, 1+1, 2+1]  -- Which simplifies to [1, 2, 3]
```

Sources: [src/lib/Optimize.hs:38-106](), [tests/opt-tests.dx:44-73]()

### Loop-Invariant Code Motion

Loop-invariant code motion (LICM) hoists computations that don't change within a loop to outside the loop. This optimization is especially important for memory allocations.

For example, this code:

```
for i:(Fin 10).
  n = ordinal i + 2
  for j:(Fin 4).
    xs = for k:(Fin n). ordinal j
    sum xs
```

Is transformed to move the allocation for the inner array out of the j loop:

```
for i:(Fin 10).
  n = ordinal i + 2
  dest = alloc n
  for j:(Fin 4).
    xs = for k:(Fin n) using dest. ordinal j
    sum xs
```

Sources: [src/lib/Optimize.hs:108-190](), [tests/opt-tests.dx:86-101]()

## Lowering for Execution

After optimization, the code is "lowered" to prepare it for execution through the `lowerFullySequential` function.

```mermaid
flowchart TB
    OptimizedIR["Optimized SimpIR"] --> Lower["Lower.hs"]
    Lower --> LoweredIR["Lowered SimpIR"]
    
    subgraph "Transformations"
        DPS["Destination-Passing Style"]
        ForToSeq["For Loop to Seq Conversion"]
    end
    
    Lower --- DPS
    Lower --- ForToSeq
```

Sources: [src/lib/Lower.hs:64-78]()

### Destination-Passing Style

To reduce unnecessary memory copies, code is transformed to destination-passing style. In this approach:

1. Destinations for results are explicitly allocated
2. Operations write directly to these destinations rather than creating intermediate values
3. This creates a more imperative style where values are placed into memory locations

The `wantDestStyle` parameter of `lowerFullySequential` controls whether destination-passing style is used.

Sources: [src/lib/Lower.hs:60-62](), [src/lib/Lower.hs:64-78]()

### For-Loop Resolution

High-level `for` loops are converted to sequential `seq` loops which are closer to the imperative loops used in backends:

- The `For` constructor in `PrimHof` is eliminated
- New constructors appear: `Seq`, `AllocDest`, `Place`, `RememberDest`, and `Freeze`
- All `Place` operations are non-conflicting (no element is written to more than once)

```mermaid
flowchart LR
    ForLoop["for i:(Fin n). body(i)"] --> LowerFor["lowerFor"]
    LowerFor --> SeqLoop["seq (Fin n) dest λi. place(dest[i], body(i))"]
```

Sources: [src/lib/Lower.hs:98-124]()

## Vectorization

The final optimization phase is vectorization, which transforms sequential operations into SIMD (Single Instruction, Multiple Data) vector operations:

```mermaid
flowchart TB
    LoweredIR["Lowered SimpIR"] --> Vectorize["Vectorize.hs"]
    Vectorize --> VectorizedIR["Vectorized SimpIR"]
    
    subgraph "Vectorization Steps"
        LoopScan["vectorizeLoops - find vectorizable loops"]
        Safety["vectorSafeEffect - ensure safety"]
        VectorOps["vectorize - transform operations"]
    end
    
    Vectorize --- LoopScan
    Vectorize --- Safety
    Vectorize --- VectorOps
```

Sources: [src/lib/Vectorize.hs:34-50]()

### Loop Vectorization

The `vectorizeLoops` function scans code for vectorizable loops. For a loop to be vectorizable:

1. Its iteration count must be divisible by the vector width
2. Operations inside must be vectorizable
3. The loop must have appropriate effects (safe to vectorize)

When a loop is vectorized, scalar operations are converted to vector operations:

```
for i:(Fin 256). x[i] + 1
```

Becomes (with vector width 16):

```
seq (Fin 16) dest λi.
  idx = i * 16
  x_slice = vslice(x, idx, 16)
  ones = vbroadcast(1, 16)
  result = vadd(x_slice, ones)
  vstore(dest, idx, result)
```

Sources: [src/lib/Vectorize.hs:95-179](), [tests/opt-tests.dx:122-176]()

### Safety and Commutativity

Not all loops can be safely vectorized. The `vectorSafeEffect` function checks whether effects permit vectorization:

- `Init` effect is safe (writes are non-aliasing)
- `Reader` effect is safe
- References accessed in non-aliasing pattern are safe
- Writer effects with commutative monoids are safe
- IO effects are generally unsafe

For writer monoids, commutativity is determined by `monoidCommutativity`, which currently recognizes addition as commutative.

Sources: [src/lib/Vectorize.hs:217-301](), [src/lib/Vectorize.hs:288-300]()

### Stability and Type Handling

Vectorization tracks the "stability" of values across loop iterations:

| Stability | Meaning | Representation |
|-----------|---------|----------------|
| Uniform | Constant across iterations | Scalar |
| Varying | Different for each iteration | Vector |
| Contiguous | Values form a contiguous sequence | Special handling |

The vectorizer properly handles type conversions between scalar and vector types using functions like `getVectorType` and `ensureVarying`.

Sources: [src/lib/Vectorize.hs:52-77](), [src/lib/Vectorize.hs:548-584]()

## IR Transformation Example

The following diagram illustrates how a simple array operation progresses through the optimization pipeline:

```mermaid
flowchart TB
    Original["CoreIR\nfor i:(Fin 256). x[i] + 1"] --> Simplified["SimpIR\nfor i:(Fin 256). x[i] + 1"]
    Simplified --> DCE["DCE\nfor i:(Fin 256). x[i] + 1"]
    DCE --> Unrolled["Unrolling (not applicable)"]
    Unrolled --> LICM["LICM (no invariants)"]
    LICM --> Lowered["Lowered\nseq (Fin 256) dest λi. dest[i] := x[i] + 1"]
    Lowered --> Vectorized["Vectorized\nseq (Fin 16) dest λi.\n  xvec = vslice(x, i*16)\n  ones = vbroadcast(1)\n  result = vadd(xvec, ones)\n  vstore(dest, i*16, result)"]
```

Sources: [tests/opt-tests.dx:126-146]()

## Performance Impact

The combined simplification and optimization pipeline provides significant performance benefits:

| Optimization | Impact |
|--------------|--------|
| Function inlining | Eliminates function call overhead |
| Dead code elimination | Reduces code size and memory usage |
| Loop unrolling | Eliminates loop overhead for small loops |
| Loop-invariant code motion | Avoids redundant computations |
| Destination-passing | Reduces memory copies |
| Vectorization | Exploits SIMD for up to 16x speedup |

These optimizations collectively transform high-level, functional Dex code into efficient machine code suitable for numerical and data-intensive applications.

---

# Page: Backend and Code Generation

# Backend and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/Imp.hs](src/lib/Imp.hs)
- [src/lib/ImpToLLVM.hs](src/lib/ImpToLLVM.hs)
- [src/lib/Inference.hs](src/lib/Inference.hs)
- [src/lib/LLVM/Compile.hs](src/lib/LLVM/Compile.hs)
- [src/lib/Lower.hs](src/lib/Lower.hs)
- [src/lib/Optimize.hs](src/lib/Optimize.hs)
- [src/lib/PPrint.hs](src/lib/PPrint.hs)
- [src/lib/Runtime.hs](src/lib/Runtime.hs)
- [src/lib/Simplify.hs](src/lib/Simplify.hs)

</details>



This document explains the final stages of Dex's compilation pipeline, focusing on how optimized SimpIR code is lowered to imperative code, translated to LLVM IR, and then compiled to executable machine code. For information about earlier compilation stages, see [Compiler Pipeline](#2), [Type Inference](#2.2), and [Simplification and Optimization](#2.3).

## Overview of the Backend Pipeline

The backend consists of several key transformations that progressively lower the code to more imperative forms until it can be executed:

```mermaid
flowchart TD
    subgraph "Backend Pipeline"
        direction LR
        SimpIR["Optimized SimpIR"]
        LoweredSimpIR["Lower to\nDestination-passing Style"]
        ImpIR["Imperative IR\n(ImpIR)"]
        LLVMIR["LLVM IR"]
        NativeCode["Machine Code"]
        
        SimpIR --> LoweredSimpIR
        LoweredSimpIR --> ImpIR
        ImpIR --> LLVMIR
        LLVMIR --> NativeCode
    end
    
    subgraph "Runtime"
        JIT["JIT Execution"]
        FFI["Foreign Function\nInterface (Python/JAX)"]
    end
    
    NativeCode --> JIT
    NativeCode --> FFI
```

Sources: [src/lib/Lower.hs:1-62](), [src/lib/Imp.hs:1-19](), [src/lib/ImpToLLVM.hs:1-14](), [src/lib/LLVM/Compile.hs:1-10]()

## Lowering to Destination-Passing Style

The first phase of the backend converts SimpIR to a lower-level form using destination-passing style, which explicitly manages where results are stored in memory.

### Purpose and Benefits

Destination-passing style (DPS) offers several advantages:
- Reduces memory allocations by reusing memory where possible
- Makes memory management explicit
- Facilitates the translation to imperative code by making side effects clearer
- Provides opportunities for further optimizations

### Key Transformations

```mermaid
flowchart TD
    subgraph "Original SimpIR"
        For["for i:(Fin n).
            f i"]
        TabCon["[x, y, z]"]
        Case["case scrut of
            pat -> body"]
    end
    
    subgraph "Lowered SimpIR"
        Seq["seq Fwd n carry fn
            where fn i dest = 
              place (dest[i]) (f i)"]
        TabPlace["alloc dest
            place dest[0] x
            place dest[1] y
            place dest[2] z
            freeze dest"]
        CasePlace["alloc dest
            remember dest \\d ->
              case scrut of
                pat -> place d body
            freeze dest"]
    end
    
    For --> Seq
    TabCon --> TabPlace
    Case --> CasePlace
```

Sources: [src/lib/Lower.hs:64-77](), [src/lib/Lower.hs:98-124](), [src/lib/Lower.hs:126-150](), [src/lib/Lower.hs:152-170]()

### Implementation

The `lowerFullySequential` function is the entry point for this transformation:

- Takes a `STopLam` (simplified top-level lambda) as input
- Creates explicit memory allocations with `AllocDest`
- Replaces `for` loops with `seq` operations via `lowerFor`
- Converts table constructors to explicit element placements via `lowerTabCon`
- Transforms pattern matching to write results to explicit destinations via `lowerCase`
- Uses destination-passing to minimize allocations by passing destination references

Sources: [src/lib/Lower.hs:64-77](), [src/lib/Lower.hs:228-307]()

## Conversion to Imperative IR (ImpIR)

After lowering, the code is converted to ImpIR, a fully imperative representation with explicit memory operations.

### ImpIR Structure

```mermaid
flowchart TD
    subgraph "ImpIR Components"
        ImpFun["ImpFunction
        - CallingConvention
        - Arguments
        - Body"]
        
        ImpInstr["ImpInstr
        - Control flow (IFor, IWhile, ICond)
        - Memory ops (Alloc, Free, Store)
        - Arithmetic (IBinOp, IUnOp)
        - Vector ops"]
        
        IExpr["IExpr
        - Variables
        - Constants
        - Memory addresses"]
        
        BufferType["BufferType
        - Structure info
        - Element type"]
        
        Dest["Dest
        - SType (stored value type)
        - Tree of IExpr (memory locations)"]
    end
    
    ImpFun --> ImpInstr
    ImpInstr --> IExpr
    ImpInstr --> Dest
    Dest --> BufferType
```

Sources: [src/lib/Imp.hs:49-76](), [src/lib/Imp.hs:585-596](), [src/lib/Imp.hs:614-618](), [src/lib/Imp.hs:615-618]()

### Key Transformations

The `toImpFunction` function converts a SimpIR function to an ImpIR function:

1. Processes function arguments based on calling convention
2. Allocates destination memory for results
3. Translates SimpIR expressions to ImpIR using:
   - `translateExpr` for expressions
   - `translateDeclNest` for declaration nests
   - `toImpOp` for primitive operations
   - `toImpHof` for higher-order functions
   - `toImpMemOp` for memory operations

Sources: [src/lib/Imp.hs:49-76](), [src/lib/Imp.hs:271-277](), [src/lib/Imp.hs:279-327](), [src/lib/Imp.hs:373-435]()

### Memory Representation

ImpIR has a detailed memory model represented through:

- `Dest`: Represents memory destinations for values
- `RepVal`: Represents runtime values
- `BufferType`: Describes buffer structures and element types
- Various utility functions to load/store values to memory

Sources: [src/lib/Imp.hs:585-596](), [src/lib/Imp.hs:603-682]()

## LLVM Code Generation

The next stage converts ImpIR to LLVM IR, which can then be compiled to machine code.

### LLVM IR Generation Process

```mermaid
flowchart TD
    subgraph "ImpToLLVM Components"
        impToLLVM["impToLLVM
        - Entry point"]
        
        compileFunction["compileFunction
        - Creates function definition
        - Handles calling conventions"]
        
        CompileM["CompileM monad
        - Tracks instructions
        - Manages names
        - Builds blocks"]
        
        compileInstr["compileInstr
        - Translates ImpInstr to LLVM"]
        
        compileExpr["compileExpr
        - Translates IExpr to LLVM"]
    end
    
    impToLLVM --> compileFunction
    compileFunction --> CompileM
    CompileM --> compileInstr
    compileInstr --> compileExpr
```

Sources: [src/lib/ImpToLLVM.hs:110-182](), [src/lib/ImpToLLVM.hs:89-106](), [src/lib/ImpToLLVM.hs:300-441](), [src/lib/ImpToLLVM.hs:183-298]()

### Key Components

1. **`impToLLVM`**: Main entry point that:
   - Takes a `ClosedImpFunction` and produces LLVM module
   - Sets up function declarations and environments
   - Handles linking of external dependencies

2. **`compileFunction`**: Compiles an ImpIR function to LLVM:
   - Handles different calling conventions (Standard, XLA, Entry, CUDA Kernel)
   - Sets up parameter passing
   - Manages memory for arguments and results

3. **`compileInstr`**: Translates ImpIR instructions to LLVM:
   - Control flow (loops, conditionals)
   - Memory operations (allocation, freeing, copying)
   - Arithmetic and vector operations

4. **Type Mapping**: Maps Dex types to LLVM types:
   - Scalar types to appropriate LLVM primitive types
   - Pointer types with address spaces
   - Complex structures to LLVM structure types

Sources: [src/lib/ImpToLLVM.hs:110-182](), [src/lib/ImpToLLVM.hs:183-298](), [src/lib/ImpToLLVM.hs:300-441]()

## LLVM Compilation and Optimization

Once LLVM IR is generated, it's compiled to machine code using LLVM's optimization pipeline.

### Compilation Pipeline

```mermaid
flowchart TD
    Module["LLVM Module"]
    LinkDexrt["Link Dexrt Runtime Library"]
    Internalize["Internalize (hide internal functions)"]
    Verify["Verify Module"]
    RunPasses["Run Optimization Passes"]
    ObjectCode["Generate Object Code"]
    
    Module --> LinkDexrt
    LinkDexrt --> Internalize
    Internalize --> Verify
    Verify --> RunPasses
    RunPasses --> ObjectCode
```

Sources: [src/lib/LLVM/Compile.hs:43-52](), [src/lib/LLVM/Compile.hs:93-113]()

### Key Components

1. **`compileLLVM`**: Main compilation function that:
   - Takes LLVM Module and produces compiled object code
   - Sets up target machine for the host platform
   - Applies the standard compilation pipeline

2. **`standardCompilationPipeline`**: Applies standard compiler passes:
   - Links in the Dex runtime library
   - Internalizes functions not meant for external use
   - Verifies the module for correctness
   - Applies LLVM optimization passes
   - Generates final assembly or object code

3. **Optimization Levels**:
   - `OptALittle`: Basic optimizations (equivalent to `-O1`)
   - `OptAggressively`: Aggressive optimizations with auto-vectorization (equivalent to `-O3`)

Sources: [src/lib/LLVM/Compile.hs:43-52](), [src/lib/LLVM/Compile.hs:56-78](), [src/lib/LLVM/Compile.hs:93-113]()

## Runtime Execution

The final component is the runtime system that loads and executes compiled code.

### Runtime System

```mermaid
flowchart TD
    subgraph "Runtime Components"
        LLVMCallable["LLVMCallable
        - Function pointer
        - Result types
        - Logger"]
        
        callEntryFun["callEntryFun
        - Executes compiled function
        - Marshals arguments/results"]
        
        callDtor["callDtor
        - Calls destructors (free resources)"]
        
        withPipeToLogger["withPipeToLogger
        - Captures function output"]
        
        loadLitVal["loadLitVal/storeLitVal
        - Converts between Dex and C values"]
    end
    
    LLVMCallable --> callEntryFun
    callEntryFun --> withPipeToLogger
    callEntryFun --> loadLitVal
    LLVMCallable --> callDtor
```

Sources: [src/lib/Runtime.hs:53-57](), [src/lib/Runtime.hs:59-69](), [src/lib/Runtime.hs:41-42](), [src/lib/Runtime.hs:77-84](), [src/lib/Runtime.hs:88-123]()

### Key Functions

1. **`callEntryFun`**: Executes a compiled function:
   - Allocates memory for arguments and results
   - Marshals Dex values to C representation
   - Calls the native function pointer
   - Retrieves and unmarshals results

2. **`callDtor`**: Calls destructors to free resources:
   - Used for CUDA resources and other dynamically allocated memory
   - Important for preventing memory leaks

3. **Value Marshaling**:
   - `loadLitVal`: Loads a Dex literal from memory
   - `storeLitVal`: Stores a Dex literal to memory
   - Handles different scalar types and pointers

Sources: [src/lib/Runtime.hs:59-69](), [src/lib/Runtime.hs:41-42](), [src/lib/Runtime.hs:88-123]()

## Special Backend Features

### CUDA Integration

The backend includes support for CUDA GPU execution:

1. **CUDA Kernel Generation**:
   - Special calling convention (`CUDAKernelLaunch`)
   - Generates PTX assembly for NVIDIA GPUs
   - Handles kernel loading and launching

2. **Memory Management**:
   - Provides explicit GPU memory allocation (`cuMemAlloc`)
   - Handles memory transfers between host and device (`cuMemcpyDToH`, `cuMemcpyHToD`)

3. **Synchronization**:
   - Supports workgroup barriers (`ISyncWorkgroup`)
   - Manages concurrent execution on GPU

Sources: [src/lib/ImpToLLVM.hs:212-262](), [src/lib/ImpToLLVM.hs:331-353]()

### Multi-Core CPU Support

Support for multi-threaded CPU execution:

1. **Thread Management**:
   - Special calling convention (`MCThreadLaunch`)
   - Thread ID and count parameters
   - Unpacks arguments for each thread

2. **Thread Local Storage**:
   - Support for thread-local variables
   - Used for managing per-thread state

Sources: [src/lib/ImpToLLVM.hs:272-289](), [src/lib/Runtime.hs:188-195]()

## Debugging Features

The backend includes features for debugging and diagnostics:

1. **Logging**:
   - Captures output from compiled functions
   - Provides detailed error messages
   - Logs intermediate representations for debugging

2. **LLVM IR Verification**:
   - Verifies correctness of generated LLVM IR
   - Catches mistakes in the ImpToLLVM translation
   - Only enabled in debug builds

3. **Assembly Output**:
   - Can output assembly code for inspection
   - Useful for performance analysis and debugging

Sources: [src/lib/LLVM/Compile.hs:93-113](), [src/lib/Runtime.hs:77-84]()

## Summary

The backend and code generation system in Dex transforms high-level SimpIR into executable machine code through a series of lowering steps:

1. **Lower to destination-passing style** - Makes memory operations explicit
2. **Convert to ImpIR** - Creates a fully imperative representation
3. **Generate LLVM IR** - Maps ImpIR constructs to LLVM
4. **Compile with LLVM** - Applies optimizations and generates machine code
5. **Execute via runtime** - Provides facilities to call and manage compiled code

This pipeline supports various execution targets (CPU, GPU) and calling conventions, enabling Dex to efficiently execute code on different hardware platforms.

---

# Page: Intermediate Representations

# Intermediate Representations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/Builder.hs](src/lib/Builder.hs)
- [src/lib/CheapReduction.hs](src/lib/CheapReduction.hs)
- [src/lib/CheckType.hs](src/lib/CheckType.hs)
- [src/lib/Core.hs](src/lib/Core.hs)
- [src/lib/Imp.hs](src/lib/Imp.hs)
- [src/lib/Inference.hs](src/lib/Inference.hs)
- [src/lib/Linearize.hs](src/lib/Linearize.hs)
- [src/lib/Name.hs](src/lib/Name.hs)
- [src/lib/PPrint.hs](src/lib/PPrint.hs)
- [src/lib/QueryType.hs](src/lib/QueryType.hs)
- [src/lib/Simplify.hs](src/lib/Simplify.hs)
- [src/lib/Transpose.hs](src/lib/Transpose.hs)
- [src/lib/Types/Core.hs](src/lib/Types/Core.hs)

</details>



This document provides an overview of Dex's intermediate representations (IRs), which are the different forms that code takes as it progresses through the compilation pipeline. These IRs serve as the backbone of the compiler's architecture, enabling type checking, optimization, automatic differentiation, and code generation. For details about specific transformations between IRs, see [Compiler Pipeline](#2).

## Overview of Dex's IR System

Dex uses three main intermediate representations that progressively lower the level of abstraction from a high-level functional language to low-level imperative code:

1. **CoreIR**: The high-level typed representation produced after type inference, supporting first-class functions and effects
2. **SimpIR**: A simplified representation that eliminates first-class functions and prepares for lower-level operations 
3. **ImpIR**: An imperative representation focused on memory operations and control flow, used for code generation

```mermaid
flowchart TB
    subgraph "Compilation Pipeline"
        direction TB
        Source["Source Code (.dx)"] --> Parser["Parser"]
        Parser --> TypeInference["Type Inference (Inference.hs)"]
        TypeInference --> CoreIR["CoreIR"]
        CoreIR --> Simplification["Simplification (Simplify.hs)"]
        Simplification --> SimpIR["SimpIR"]
        SimpIR --> Lowering["Lowering (Imp.hs)"]
        Lowering --> ImpIR["ImpIR"]
        ImpIR --> CodeGen["Code Generation (ImpToLLVM.hs)"]
        CodeGen --> LLVM["LLVM IR"]
    end
    
    subgraph "Automatic Differentiation"
        SimpIR -- "Linearize.hs" --> SimpIR
        SimpIR -- "Transpose.hs" --> SimpIR
    end
    
    style CoreIR fill:#f9f9f9,stroke:#333,stroke-width:1px
    style SimpIR fill:#f9f9f9,stroke:#333,stroke-width:1px
    style ImpIR fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [src/lib/Inference.hs:1-587](). [src/lib/Simplify.hs:1-60](). [src/lib/Imp.hs:1-75]().

## CoreIR

CoreIR is the first IR in the compilation pipeline, produced by the type inference phase. It provides a typed representation of the program that maintains high-level language features.

### Key Characteristics

- **First-class functions**: Supports lambda expressions and function application
- **Rich type system**: Includes dependent types, sum types, product types
- **Effect tracking**: Tracks computational effects (State, IO, Exception)
- **Dictionary passing**: Handles type classes through dictionary passing

### Core Data Structures

```mermaid
classDiagram
    class "Atom CoreIR" {
        Con(Con CoreIR)
        Stuck(Type CoreIR, Stuck CoreIR)
    }
    
    class "Type CoreIR" {
        TyCon(TyCon CoreIR)
        StuckTy(CType, CStuck)
    }
    
    class "Expr CoreIR" {
        Block(EffTy CoreIR, Block CoreIR)
        App(EffTy CoreIR, CAtom, [CAtom])
        Case(Atom CoreIR, [Alt CoreIR], EffTy CoreIR)
        Atom(Atom CoreIR)
        PrimOp(PrimOp CoreIR)
        ...
    }
    
    class "EffTy CoreIR" {
        EffTy(EffectRow CoreIR, Type CoreIR)
    }
    
    "Atom CoreIR" --> "Type CoreIR" : has type
    "Expr CoreIR" --> "Atom CoreIR" : contains
    "Expr CoreIR" --> "EffTy CoreIR" : contains
```

Sources: [src/lib/Types/Core.hs:37-78](). [src/lib/Types/Core.hs:112-138]().

### Key Components

1. **Atoms**: Core values (literals, functions, products, etc.)
2. **Types**: Type representations including base types, functions, etc.
3. **Expressions**: Program operations (application, case analysis, etc.)
4. **Effect Types**: Types decorated with effect information

CoreIR is designed to be a faithful representation of the source program with all type information preserved, making it suitable for type checking and high-level optimizations.

Sources: [src/lib/Types/Core.hs:38-78](). [src/lib/Types/Core.hs:112-138](). [src/lib/CheckType.hs:87-95]().

## SimpIR

SimpIR (Simplified IR) eliminates first-class functions and other high-level constructs, moving the program representation closer to imperative code.

### Key Characteristics

- **No first-class functions**: Functions are specialized and defunctionalized
- **Simplified effect handling**: Effects are made explicit
- **Linearized operations**: Support for automatic differentiation
- **Explicit memory operations**: References and memory access are made explicit

### Transformation from CoreIR

The transformation from CoreIR to SimpIR primarily involves:

1. **Function inlining**: First-class functions are inlined at their use sites
2. **Function specialization**: Non-inlined functions are specialized to first-order
3. **Effect elaboration**: Effects are transformed into explicit operations
4. **Peephole optimizations**: Local optimizations like constant folding

```mermaid
flowchart LR
    subgraph "CoreIR"
        CExpr["λx. λy. x + y"]
        CApp["f 3 4"]
    end
    
    subgraph "SimpIR"
        SExpr["Specialized or Inlined Functions"]
        SOps["Explicit Operations"]
    end
    
    CExpr --> SExpr
    CApp --> SOps
    
    style SExpr fill:#f9f9f9,stroke:#333,stroke-width:1px
    style SOps fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [src/lib/Simplify.hs:38-60](). [src/lib/Simplify.hs:363-401]().

### Automatic Differentiation

SimpIR is the level at which automatic differentiation is implemented:

1. **Forward-mode AD (Linearize)**: Implemented as a transformation on SimpIR
2. **Reverse-mode AD (Transpose)**: Implemented as a transformation on SimpIR

These transformations produce new SimpIR expressions that compute derivatives.

Sources: [src/lib/Linearize.hs:46-111](). [src/lib/Transpose.hs:27-56]().

## ImpIR

ImpIR (Imperative IR) is the lowest-level IR, providing an imperative representation focused on memory operations and control flow.

### Key Characteristics

- **Explicit memory management**: Buffer allocation, deallocation, addressing
- **Imperative control flow**: Loops, conditionals, and sequential operations
- **Low-level operations**: Arithmetic, buffer manipulation, etc.
- **Direct correspondence to machine operations**: Maps closely to hardware capabilities

### Data Structures

```mermaid
classDiagram
    class "IExpr" {
        IBinOp(BinOp, IExpr, IExpr)
        IUnOp(UnOp, IExpr)
        ILitVal(LitVal)
        IRef(IExpr)
        ...
    }
    
    class "IType" {
        Scalar(ScalarBaseType)
        PtrType(AddrSpace, IType)
        ...
    }
    
    class "ImpDecl" {
        ImpLet(Nest IBinder, ImpInstr)
        ...
    }
    
    class "Buffer Abstraction" {
        BufferType
        BufferElementType
        IndexStructure
    }
    
    "IExpr" --> "IType" : has type
    "ImpDecl" --> "IExpr" : contains
    "IExpr" --> "Buffer Abstraction" : uses
```

Sources: [src/lib/Imp.hs:165-224](). [src/lib/Imp.hs:583-685]().

### Memory Model

A key aspect of ImpIR is its explicit memory model:

1. **Destinations (Dest)**: Locations where values are stored
2. **References**: Pointers to memory locations
3. **Buffers**: Contiguous memory regions
4. **Indexing**: Explicit addressing into buffers

```mermaid
flowchart TB
    subgraph "Memory Abstraction in ImpIR"
        Dest["Dest
        - Location for storing values
        - Has type and memory tree"]
        
        BufferType["BufferType
        - Index structure
        - Element type"]
        
        IExpr["IExpr
        - Concrete values
        - References to memory"]
        
        Dest --- BufferType
        Dest --- IExpr
    end
```

Sources: [src/lib/Imp.hs:583-685](). [src/lib/Types/Imp.hs]().

### Transformation from SimpIR to ImpIR

The lowering process from SimpIR to ImpIR involves:

1. **Memory allocation**: Explicit buffer allocation for data structures
2. **Control flow translation**: Converting functional constructs to imperative ones
3. **Effect realization**: Making effects concrete as operations
4. **Reference handling**: Explicit management of references and pointers

Sources: [src/lib/Imp.hs:49-76](). [src/lib/Imp.hs:270-325]().

## IR Design for Automatic Differentiation

Dex's IRs are specifically designed to support automatic differentiation (AD) as a first-class compiler feature. This is implemented through two key transformations on SimpIR:

### Linearize (Forward-mode AD)

The `linearize` function transforms a SimpIR lambda expression into a new SimpIR expression that computes both the original function and its derivative:

```mermaid
flowchart LR
    LamExpr["LamExpr SimpIR"] --> Linearize["linearize
    (src/lib/Linearize.hs)"]
    Linearize --> PairResult["Pair of:
    - Original result
    - Derivative"]
```

The transformation tracks "active" variables (those that contribute to derivatives) and builds tangent expressions for them.

Sources: [src/lib/Linearize.hs:57-86](). [src/lib/Linearize.hs:163-174]().

### Transpose (Reverse-mode AD)

The `transpose` function transforms a SimpIR lambda expression into its adjoint, which computes the reverse-mode derivative:

```mermaid
flowchart LR
    LamExpr["LamExpr SimpIR"] --> CT["Cotangent"] --> Transpose["transpose
    (src/lib/Transpose.hs)"]
    Transpose --> Result["Adjoint function"]
```

The transformation uses a monadic approach with accumulators to build the adjoint function that propagates derivatives backward.

Sources: [src/lib/Transpose.hs:27-35](). [src/lib/Transpose.hs:89-113]().

## IR Representation Equivalence

Each IR has equivalence relationships with the others, allowing for transformation between them:

| Transformation | Purpose | Implementation |
|----------------|---------|----------------|
| CoreIR → SimpIR | Eliminate first-class functions | `simplifyTopFunction`, `simplifyTopBlock` in Simplify.hs |
| SimpIR → ImpIR | Convert to imperative form | `toImpFunction` in Imp.hs |
| SimpIR ↔ CoreIR | Allow interoperability | `liftSimpAtom`, `repValAtom` |
| CoreIR/SimpIR ⟲ | Automatic differentiation | `linearize`, `transpose` |

Sources: [src/lib/Simplify.hs:326-335](). [src/lib/Imp.hs:49-76](). [src/lib/CheapReduction.hs:212-241]().

## Memory Representation Across IRs

The representation of memory and values changes significantly across the IRs:

```mermaid
flowchart TB
    subgraph "CoreIR"
        CVal["Values
        - First-class functions
        - Dependent pairs
        - Sum/product types"]
        
        CRef["References
        - Abstract references
        - Effect-tracked access"]
    end
    
    subgraph "SimpIR"
        SVal["Values
        - No first-class functions
        - Explicit data structures"]
        
        SRef["References
        - Explicit reference types
        - Region-based allocation"]
    end
    
    subgraph "ImpIR"
        IVal["Values
        - Raw scalar values
        - Trees of scalars"]
        
        IBuf["Buffers
        - Explicit allocation
        - Pointer arithmetic
        - Buffer types with indices"]
    end
    
    CVal --> SVal --> IVal
    CRef --> SRef --> IBuf
```

Sources: [src/lib/Types/Core.hs:37-91](). [src/lib/Imp.hs:583-685]().

## Conclusion

Dex's intermediate representations form a carefully designed progression from high-level functional code to low-level imperative code. The three main IRs—CoreIR, SimpIR, and ImpIR—each serve distinct purposes in the compilation pipeline, enabling type checking, optimization, automatic differentiation, and efficient code generation.

The IR system is a key component of Dex's architecture, allowing it to combine the expressiveness of a high-level functional language with the performance of low-level compiled code. For more details on how these IRs are processed through the compilation pipeline, see [Compiler Pipeline](#2).

---

# Page: CoreIR and Type System

# CoreIR and Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/Builder.hs](src/lib/Builder.hs)
- [src/lib/CheapReduction.hs](src/lib/CheapReduction.hs)
- [src/lib/CheckType.hs](src/lib/CheckType.hs)
- [src/lib/Core.hs](src/lib/Core.hs)
- [src/lib/Imp.hs](src/lib/Imp.hs)
- [src/lib/Inference.hs](src/lib/Inference.hs)
- [src/lib/Linearize.hs](src/lib/Linearize.hs)
- [src/lib/Name.hs](src/lib/Name.hs)
- [src/lib/PPrint.hs](src/lib/PPrint.hs)
- [src/lib/QueryType.hs](src/lib/QueryType.hs)
- [src/lib/Simplify.hs](src/lib/Simplify.hs)
- [src/lib/Transpose.hs](src/lib/Transpose.hs)
- [src/lib/Types/Core.hs](src/lib/Types/Core.hs)

</details>



This page documents the CoreIR intermediate representation and type system in Dex. CoreIR is a key IR in the Dex compiler pipeline, situated between frontend parsing/type inference and backend simplification phases. It represents programs with full type information, first-class functions, and sophisticated type system features. For information about other IRs in the pipeline, see [Intermediate Representations](#3), and for simplification that transforms CoreIR to SimpIR, see [SimpIR](#3.2).

## Overview of CoreIR

CoreIR serves as the primary typed intermediate representation in Dex, embodying the language's rich type system including polymorphism, typeclasses, effects tracking, and dependent types. It is created after type inference and serves as the foundation for subsequent transformations like simplification, linearization, and transposition.

```mermaid
flowchart LR
    subgraph "Dex Compiler Pipeline"
        Source["Source Code (.dx)"]
        Parser["Parser/Lexer"]
        AbstractSyntax["Abstract Syntax"]
        Inference["Type Inference"]
        CoreIR["CoreIR"]
        Simplify["Simplification"]
        SimpIR["SimpIR"]
        Lower["Lowering"]
        ImpIR["ImpIR"]
        LLVM["LLVM IR"]
        Execution["Execution"]
        
        Source --> Parser
        Parser --> AbstractSyntax
        AbstractSyntax --> Inference
        Inference --> CoreIR
        CoreIR --> Simplify
        Simplify --> SimpIR
        SimpIR --> Lower
        Lower --> ImpIR
        ImpIR --> LLVM
        LLVM --> Execution
    end
```

Sources: [src/lib/Inference.hs:50-67](). The top-level interface of the inference module shows how UExpr is transformed into CoreIR.

## CoreIR Data Model

CoreIR is built around a few key data structures that represent both terms and types in a unified framework. The core components include atoms, types, expressions, and a rich set of constructors.

```mermaid
classDiagram
    class "Atom CoreIR" {
        Con: Con CoreIR
        Stuck: Type CoreIR -> Stuck CoreIR
    }
    
    class "Type CoreIR" {
        TyCon: TyCon CoreIR
        StuckTy: CType -> CStuck
    }
    
    class "Expr CoreIR" {
        Block: EffTy -> WithDecls
        App: EffTy -> CAtom -> [CAtom]
        TabApp: Type -> Atom -> Atom
        Case: Atom -> [Alt] -> EffTy
        Atom: Atom
        PrimOp: PrimOp
        Project: Type -> Int -> Atom
        Unwrap: CType -> CAtom
        ApplyMethod: EffTy -> CAtom -> Int -> [CAtom]
    }
    
    class "TyCon CoreIR" {
        BaseType: BaseType
        ProdType: [Type]
        SumType: [Type]
        RefType: Atom -> Type
        HeapType
        TabPi: TabPiType
        DepPairTy: DepPairType
        TypeKind
        DictTy: DictType
        Pi: CorePiType
        NewtypeTyCon: NewtypeTyCon
    }
    
    class "Con CoreIR" {
        Lit: LitVal
        ProdCon: [Atom]
        SumCon: [Type] -> Int -> Atom
        HeapVal
        DepPair: Atom -> Atom -> DepPairType
        Lam: CoreLamExpr
        Eff: EffectRow
        NewtypeCon: NewtypeCon -> Atom
        DictConAtom: DictCon
        TyConAtom: TyCon
    }
    
    "Atom CoreIR" --> "Con CoreIR"
    "Atom CoreIR" --> "Type CoreIR"
    "Type CoreIR" --> "TyCon CoreIR"
    "Expr CoreIR" --> "Atom CoreIR"
    "Con CoreIR" --> "CoreLamExpr"
```

Sources: [src/lib/Types/Core.hs:38-112](), [src/lib/Types/Core.hs:112-179]()

### Key Type System Entities

CoreIR represents Dex's rich type system through several specialized structures:

| Entity | Description | Implementation |
|--------|-------------|----------------|
| `CorePiType` | Function type with explicit/implicit parameters and effects | [Types/Core.hs:222-223]() |
| `TabPiType` | Table/array type with index and element types | [Types/Core.hs:215-216]() |
| `DepPairType` | Dependent pair/record type | [Types/Core.hs:224-225]() |
| `EffTy` | Type with effect annotations | [src/lib/Types/Core.hs]() |
| `Dict` | Dictionary for typeclasses | [Types/Core.hs:47-50]() |

Sources: [src/lib/Types/Core.hs:203-225]()

## Type Inference and Checking

The type system in Dex is built on a constraint-based inference algorithm that handles sophisticated features like higher-rank polymorphism, implicit arguments, typeclasses, and effects.

```mermaid
flowchart TB
    subgraph "Type Inference Process"
        UExpr["Untyped Expression (UExpr)"]
        
        subgraph "InfererM Monad"
            Inference["Inference Logic"]
            Constraints["Constraint Collection"]
            Unification["Constraint Solving"]
            Zonking["Solution Application"]
        end
        
        CExpr["Typed Core Expression (CExpr)"]
        
        UExpr --> Inference
        Inference --> Constraints
        Constraints --> Unification
        Unification --> Zonking
        Zonking --> CExpr
    end
```

Sources: [src/lib/Inference.hs:147-163](), [src/lib/Inference.hs:274-323](), [src/lib/Inference.hs:334-523]()

### Core Inference Algorithm

The inference system uses a combination of techniques:

1. **Bottom-up inference**: Infers types of expressions without context
2. **Top-down checking**: Checks expressions against expected types
3. **Bidirectional typing**: Combines both approaches for better inference

```mermaid
flowchart LR
    subgraph "Inference Approach"
        direction TB
        
        bottomUp["bottomUp: Expression -> InfererM (CAtom)"]
        topDown["topDown: Type -> Expression -> InfererM (CAtom)"]
        
        subgraph "Expression Types"
            variable["Variables"]
            lambda["Lambda Expressions"]
            application["Function Application"]
            caseExpr["Case Expressions"]
            literalExpr["Literals"]
        end
        
        expression --> topDown
        expression --> bottomUp
        
        expectedType --> topDown
        
        bottomUp --> inferredType
        topDown --> checkedExpr
    end
```

Sources: [src/lib/Inference.hs:485-576](), [src/lib/Inference.hs:429-484]()

#### Unification Variables and Constraints

At the heart of type inference is a constraint solver that works with unification variables:

```mermaid
flowchart TB
    subgraph "Constraint Solving"
        inferVar["withInferenceVar: Create inference variable"]
        unificationVar["withFreshUnificationVar: Create unification variable"]
        dictVar["withFreshDictVar: Create dict variable"]
        
        constraint["addConstraint: Add solution"]
        solver["Solver state: SolverSubst"]
        
        zonk["zonk: Apply solutions to type"]
        
        inferVar --> constraint
        unificationVar --> constraint
        dictVar --> constraint
        
        constraint --> solver
        solver --> zonk
    end
```

Sources: [src/lib/Inference.hs:249-273](), [src/lib/Inference.hs:274-337]()

## Static Type Checking

After inference, CoreIR expressions can be verified using the type checking system:

```mermaid
flowchart LR
    subgraph "Type Checking"
        checkE["checkE: Check expression"]
        checkB["checkB: Check binder"]
        checkTypesEq["checkTypesEq: Check type equality"]
        
        expr --> checkE
        binder --> checkB
        
        checkE --> typedExpr
        checkB --> typedBinder
        
        type1 --> checkTypesEq
        type2 --> checkTypesEq
    end
```

Sources: [src/lib/CheckType.hs:87-94](), [src/lib/CheckType.hs:96-102]()

## CoreIR Reduction and Evaluation

CoreIR includes mechanisms for compile-time evaluation and reduction:

```mermaid
flowchart LR
    subgraph "Reduction Mechanisms"
        reduceExpr["reduceExpr: Reduce expression"]
        reduceWithDecls["reduceWithDecls: Reduce with declarations"]
        reduceProj["reduceProj: Reduce projection"]
        reduceUnwrap["reduceUnwrap: Reduce unwrap"]
        
        expr --> reduceExpr
        decls --> reduceWithDecls
        projection --> reduceProj
        unwrap --> reduceUnwrap
    end
```

Sources: [src/lib/CheapReduction.hs:46-85]()

## Automatic Differentiation Support

CoreIR includes direct support for automatic differentiation through linearization and transposition:

```mermaid
flowchart TB
    subgraph "AD Operations"
        linearize["linearize: Forward-mode AD"]
        transpose["transpose: Reverse-mode AD"]
        
        function --> linearize
        function --> transpose
        
        linearize --> |"(value, derivative function)"| result1
        transpose --> |"Transposed function"| result2
    end
```

Sources: [src/lib/Linearize.hs:33-96](), [src/lib/Transpose.hs:27-56]()

## Simplification to SimpIR

CoreIR is transformed to SimpIR through a simplification process that primarily eliminates first-class functions:

```mermaid
flowchart LR
    subgraph "Simplification Process"
        simplifyTopBlock["simplifyTopBlock: Top-level simplification"]
        simplifyExpr["simplifyExpr: Expression simplification"]
        simplifyApp["simplifyApp: Application simplification"]
        
        CoreIRExpr --> simplifyExpr
        CoreIRBlock --> simplifyTopBlock
        
        simplifyExpr --> SimpIRExpr
        simplifyTopBlock --> SimpIRTopLam
    end
```

Sources: [src/lib/Simplify.hs:317-334](), [src/lib/Simplify.hs:380-416](), [src/lib/Simplify.hs:514-547]()

## CoreIR in the Builder System

CoreIR is constructed and manipulated using the Builder system, which provides a monadic interface for building expressions:

```mermaid
flowchart TB
    subgraph "Builder Interface"
        builder["Builder CoreIR"]
        scopableBuilder["ScopableBuilder CoreIR"]
        
        emit["emit: Emit expression"]
        emitDecl["emitDecl: Emit declaration"]
        buildScoped["buildScoped: Build with scope"]
        
        builder --> emit
        builder --> emitDecl
        scopableBuilder --> buildScoped
    end
```

Sources: [src/lib/Builder.hs:43-78](), [src/lib/Builder.hs:412-445]()

## Core Type Operations

CoreIR defines a rich set of type operations, including:

| Operation | Description |
|-----------|-------------|
| `getType` | Get the type of an expression or atom |
| `typeOfApp` | Calculate the type of a function application |
| `typeOfTabApp` | Calculate the type of a table application |
| `appEffTy` | Apply a pi type to arguments |
| `instantiate` | Instantiate a polymorphic type with arguments |

Sources: [src/lib/QueryType.hs:33-98]()

## Conclusion

CoreIR is a crucial intermediate representation in the Dex compiler pipeline that preserves rich type information while enabling various optimizations and transformations. It serves as the foundation for automatic differentiation, typeclasses, and effects handling, while its simplification to SimpIR enables efficient code generation.

---

# Page: SimpIR

# SimpIR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/Builder.hs](src/lib/Builder.hs)
- [src/lib/CheapReduction.hs](src/lib/CheapReduction.hs)
- [src/lib/CheckType.hs](src/lib/CheckType.hs)
- [src/lib/Core.hs](src/lib/Core.hs)
- [src/lib/Imp.hs](src/lib/Imp.hs)
- [src/lib/Inference.hs](src/lib/Inference.hs)
- [src/lib/Linearize.hs](src/lib/Linearize.hs)
- [src/lib/Name.hs](src/lib/Name.hs)
- [src/lib/PPrint.hs](src/lib/PPrint.hs)
- [src/lib/QueryType.hs](src/lib/QueryType.hs)
- [src/lib/Simplify.hs](src/lib/Simplify.hs)
- [src/lib/Transpose.hs](src/lib/Transpose.hs)
- [src/lib/Types/Core.hs](src/lib/Types/Core.hs)

</details>



SimpIR (Simplified Intermediate Representation) is a critical intermediate stage in the Dex compiler pipeline that serves as a bridge between the higher-level CoreIR and the lower-level imperative ImpIR. Its primary purpose is to eliminate first-class functions through a process of defunctionalization, making subsequent code generation more straightforward. SimpIR represents a crucial simplification step that prepares code for efficient execution.

For information about CoreIR and type system, see [CoreIR and Type System](#3.1). For details about the imperative IR that follows SimpIR, see [ImpIR](#3.3).

## Position in the Compiler Pipeline

```mermaid
flowchart TB
    CoreIR["CoreIR
    (First-class functions)"] --> Simplify["Simplify.hs
    (Defunctionalization)"]
    Simplify --> SimpIR["SimpIR
    (First-order only)"]
    SimpIR --> Lower["Lower.hs
    (Lowering)"]
    Lower --> ImpIR["ImpIR
    (Imperative code)"]
    
    classDef current fill:#f5f5f5,stroke:#333,stroke-width:2px;
    class SimpIR current;
```

Sources: [src/lib/Simplify.hs:9-11](), [src/lib/Simplify.hs:39-60]()

## Purpose and Key Characteristics

SimpIR serves several important functions in the Dex compiler pipeline:

1. **Elimination of First-Class Functions**: The primary purpose of SimpIR is to transform code with first-class functions (which are allowed in the surface language) into a simpler form that doesn't need to deal with them during code generation.

2. **Function Specialization and Inlining**: SimpIR inlines almost all functions where they appear, with exceptions for functions explicitly marked with `@noinline`. These are specialized until they are first-order.

3. **Automatic Differentiation Support**: SimpIR is responsible for discharging the `Linearize` and `Transpose` constructors from PrimHof as part of its support for automatic differentiation.

4. **Exception Handling**: SimpIR elaborates expressions into a Maybe-style monad to handle exceptions.

5. **Peephole Optimizations**: SimpIR performs opportunistic peephole optimizations such as constant folding, case-of-known-constructor, and projection of known elements from products.

```mermaid
flowchart TD
    subgraph "SimpIR Simplification Process"
        CoreExpr["CoreIR Expression"] --> SimplifyExpr["simplifyExpr"]
        SimplifyExpr --> InlineFunc["Inline Functions"]
        SimplifyExpr --> SpecializeFunc["Specialize @noinline Functions"]
        SimplifyExpr --> DischargeAD["Discharge AD Operations"]
        SimplifyExpr --> PeepOpt["Peephole Optimizations"]
        
        InlineFunc --> SimpExpr["SimpIR Expression"]
        SpecializeFunc --> SimpExpr
        DischargeAD --> SimpExpr
        PeepOpt --> SimpExpr
    end
```

Sources: [src/lib/Simplify.hs:39-60](), [src/lib/Simplify.hs:380-416]()

## SimpIR Structure and Types

SimpIR shares its core data structures with CoreIR, but with specific restrictions that reflect its purpose of eliminating higher-order functions and focusing on runtime-representable data.

### Key SimpIR Types and Expressions

SimpIR uses variants of the core types defined in the `Types.Core` module:

- **SAtom**: Simplified atoms (values) that can be produced in SimpIR
- **SType**: Simplified types that have runtime representation
- **SExpr**: Simplified expressions without higher-order functions
- **SBinder**: Simplified variable binders

```mermaid
classDiagram
    class SAtom {
        Con(Con SimpIR n)
        Stuck(SType n, Stuck SimpIR n)
    }
    
    class SType {
        TyCon(TyCon SimpIR n)
    }
    
    class SExpr {
        Block(EffTy SimpIR n, Block SimpIR n)
        TopApp(EffTy SimpIR n, TopFunName n, [SAtom n])
        TabApp(SType n, SAtom n, SAtom n)
        Case(SAtom n, [Alt SimpIR n], EffTy SimpIR n)
        Atom(SAtom n)
        PrimOp(PrimOp SimpIR n)
        Project(SType n, Int, SAtom n)
    }
    
    class PrimOp {
        Hof(TypedHof SimpIR n)
        RefOp(SAtom n, RefOp SimpIR n)
        DAMOp(DAMOp SimpIR n)
        BinOp|UnOp|MemOp|MiscOp|VectorOp
    }
    
    SExpr --> SAtom : contains
    SExpr --> SType : uses
    SExpr --> PrimOp : contains
    SAtom --> SType : has type
```

Sources: [src/lib/Types/Core.hs:38-109](), [src/lib/Simplify.hs:62-87]()

## Transformation Process: CoreIR to SimpIR

The transformation from CoreIR to SimpIR is performed by functions in the `Simplify` module:

### Main Entry Points

- `simplifyTopBlock`: Entry point for simplifying a top-level block
- `simplifyTopFunction`: Entry point for simplifying a top-level function
- `simplifyExpr`: Core function that transforms CoreIR expressions to SimpIR
- `simplifyAtom`: Function that handles atomic values

```mermaid
flowchart TD
    coreIR["CoreIR Program"] --> simplifyTopFunction["simplifyTopFunction/simplifyTopBlock"]
    simplifyTopFunction --> buildBlock["Build Block"]
    buildBlock --> simplifyExpr["simplifyExpr"]
    simplifyExpr --> handleBlock["Handle Block"]
    simplifyExpr --> handleApp["Handle App"]
    simplifyExpr --> handleCase["Handle Case"]
    simplifyExpr --> handlePrimOp["Handle PrimOp"]
    
    handleBlock --> simplifyDecls["simplifyDecls"]
    simplifyDecls --> simpDeclsSubst["simpDeclsSubst"]
    
    handleApp --> simplifyApp["simplifyApp"]
    simplifyApp --> specialization["Function Specialization"]
    
    subgraph "Key Functions"
        simplifyExpr
        simplifyAtom["simplifyAtom"]
        simplifyApp
        simplifyDecls
    end
```

Sources: [src/lib/Simplify.hs:317-330](), [src/lib/Simplify.hs:380-416](), [src/lib/Simplify.hs:514-546]()

### Function Inlining and Specialization

SimpIR handles functions in two main ways:

1. **Inlining**: Most functions are inlined at their call sites during simplification.

2. **Specialization**: Functions marked with `@noinline` are specialized until they are first-order. This happens through a process of:
   - Creating specialized versions for each combination of static arguments
   - Emitting the specialized functions at the top level
   - Replacing function calls with calls to the specialized versions

```mermaid
flowchart TB
    subgraph "Function Handling in SimpIR"
        simplifyApp["simplifyApp"] --> checkFunction["Check function type"]
        checkFunction --> isLam{Is Lambda?}
        isLam -->|Yes| inlineFunction["Inline function body"]
        isLam -->|No| isNoInline{Is @noinline?}
        
        isNoInline -->|Yes| simplifyTopFunApp["simplifyTopFunApp"]
        simplifyTopFunApp --> generalizeArgs["Generalize static arguments"]
        generalizeArgs --> getSpecialized["Get/create specialized function"]
        getSpecialized --> emitSpecialization["Emit specialization"]
        emitSpecialization --> callSpecialized["Call specialized function"]
        
        isNoInline -->|No| fallbackToInlining["Fallback to inlining"]
    end
```

Sources: [src/lib/Simplify.hs:514-546](), [src/lib/Simplify.hs:532-546](), [src/lib/Builder.hs:297-303]()

## Automatic Differentiation in SimpIR

SimpIR plays a crucial role in automatic differentiation (AD) by discharging the `Linearize` and `Transpose` operations during simplification.

### Linearization

When a `Linearize` operation is encountered during simplification, SimpIR calls into the `Linearize` module to produce linearized versions of functions:

1. The `linearizeTopFun` function in `Simplify.hs` delegates to the `linearize` function in `Linearize.hs`
2. This creates both a primal function and its linear derivative
3. The result is a pair containing the original function result and its linearized version

### Transposition

Similarly, for `Transpose` operations:

1. The `transposeTopFun` function is called from `Simplify.hs`
2. This delegates to the `transpose` function in `Transpose.hs`
3. The transposed function is generated and registered in the transposition cache

```mermaid
flowchart LR
    subgraph "Automatic Differentiation"
        direction LR
        simplifyOp["simplifyOp"] --> isLinearize{Is Linearize?}
        isLinearize -->|Yes| linearize["linearize/linearizeTopFun"]
        isLinearize -->|No| isTranspose{Is Transpose?}
        isTranspose -->|Yes| transpose["transpose/transposeTopFun"]
        
        linearize --> cacheLin["Cache linearized function"]
        transpose --> cacheTrans["Cache transposed function"]
        
        cacheLin --> emitPair["Emit (result, linearized function) pair"]
        cacheTrans --> emitTransposed["Emit transposed function"]
    end
```

Sources: [src/lib/Linearize.hs:27-35](), [src/lib/Transpose.hs:27-55](), [src/lib/Simplify.hs:944-967]()

## Handling Reference Types and Effects

SimpIR maintains the effect system from CoreIR, tracking effects like IO, state, and exceptions. However, it transforms some effects to make them more amenable to code generation:

1. **Reference Types**: SimpIR supports reference types for mutable state, which are later translated to imperative operations in ImpIR.

2. **Effect Handlers**: SimpIR implements effect handlers (like `RunReader`, `RunWriter`, `RunState`) that discharge effects during simplification.

3. **Exception Handling**: The `CatchException` construct is elaborated into a Maybe-style monad.

```mermaid
flowchart TB
    subgraph "Effects in SimpIR"
        direction LR
        
        simplifyTypedHof["simplifyTypedHof"] --> isRunReader{is RunReader?}
        isRunReader -->|Yes| runReader["Handle RunReader"]
        isRunReader -->|No| isRunWriter{is RunWriter?}
        
        isRunWriter -->|Yes| runWriter["Handle RunWriter"]
        isRunWriter -->|No| isRunState{is RunState?}
        
        isRunState -->|Yes| runState["Handle RunState"]
        isRunState -->|No| isException{is CatchException?}
        
        isException -->|Yes| handleException["Elaborate to Maybe monad"]
        isException -->|No| handleOtherHof["Handle other HOF"]
    end
```

Sources: [src/lib/Simplify.hs:944-967]()

## From SimpIR to ImpIR

After simplification, SimpIR is transformed into ImpIR (Imperative IR) through the `Lower` module. The key transition function is `toImpFunction` in `Imp.hs`, which converts a SimpIR function to an ImpIR function:

```mermaid
flowchart LR
    simpIR["SimpIR Program"] --> lower["Lower.hs"]
    lower --> toImpFunction["toImpFunction"]
    toImpFunction --> impIR["ImpIR Program"]
    
    subgraph "Key Transformations"
        direction TB
        simpirExpr["SimpIR Expression"] --> translateExpr["translateExpr"]
        translateExpr --> impirExpr["ImpIR Expression"]
        
        simpirPrimOp["SimpIR PrimOp"] --> toImpOp["toImpOp"]
        toImpOp --> impirOp["ImpIR Operation"]
    end
```

Sources: [src/lib/Imp.hs:49-75](), [src/lib/Imp.hs:272-324](), [src/lib/Imp.hs:373-435]()

## Key Data Structures and Implementation Details

### RepVal: Runtime Representation of Values

One of the key concepts in SimpIR is the `RepVal` structure, which represents the runtime value of a SimpIR expression:

```haskell
data RepVal (n::S) = RepVal (SType n) (Tree (IExpr n))
```

This structure pairs a SimpIR type with a tree of imperative expressions that represent the value at runtime. This representation is crucial for transitioning from the functional world of SimpIR to the imperative world of ImpIR.

### Simplification Process

The simplification process occurs in several key steps:

1. **Entry points**: `simplifyTopBlock` and `simplifyTopFunction` in `Simplify.hs`
2. **Core transformations**: `simplifyExpr`, `simplifyAtom`, and related functions
3. **Optimization**: Peephole optimizations applied during simplification
4. **Special handling**: AD operations and effects are specially processed

### Optimizations

SimpIR performs various optimizations during simplification:

- Constant folding
- Case-of-known-constructor simplification
- Projection of known product elements
- Function inlining
- Dead code elimination (via non-emission)

Sources: [src/lib/Simplify.hs:39-60](), [src/lib/Simplify.hs:380-416](), [src/lib/Imp.hs:132-143]()

## Performance Considerations

The simplification from CoreIR to SimpIR is a crucial step for performance:

1. **Elimination of Higher-Order Overhead**: By eliminating first-class functions, SimpIR removes the overhead associated with closures and higher-order function calls.

2. **Specialization Benefits**: Function specialization allows for more aggressive optimizations as more information is available at compile time.

3. **Preparation for Imperative Execution**: SimpIR's transformations prepare the code for efficient imperative execution by making control flow and data manipulation explicit.

Sources: [src/lib/Simplify.hs:39-60](), [src/lib/Builder.hs:297-303]()

## Summary

SimpIR is a crucial intermediate representation in the Dex compiler pipeline that bridges the gap between the functional world of CoreIR and the imperative world of ImpIR. Its primary purpose is to eliminate first-class functions through inlining and specialization, making code generation more straightforward. SimpIR also handles automatic differentiation, effects, and performs peephole optimizations. The transformation to SimpIR is a key step in preparing Dex programs for efficient execution.

---

# Page: ImpIR

# ImpIR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/Imp.hs](src/lib/Imp.hs)
- [src/lib/ImpToLLVM.hs](src/lib/ImpToLLVM.hs)
- [src/lib/Inference.hs](src/lib/Inference.hs)
- [src/lib/LLVM/Compile.hs](src/lib/LLVM/Compile.hs)
- [src/lib/PPrint.hs](src/lib/PPrint.hs)
- [src/lib/Runtime.hs](src/lib/Runtime.hs)
- [src/lib/Simplify.hs](src/lib/Simplify.hs)

</details>



## Introduction

ImpIR is the imperative intermediate representation in the Dex compiler pipeline. It serves as the bridge between the functional SimpIR and the lower-level LLVM IR. While SimpIR still contains some functional programming constructs, ImpIR is fully imperative, with explicit control flow, memory operations, and side effects. This representation is specifically designed for efficient code generation and provides a platform for implementing imperative optimizations before generating LLVM code.

For information about SimpIR, which precedes ImpIR in the pipeline, see [SimpIR](#3.2).

For information about the backend and code generation process, see [Backend and Code Generation](#2.4).

```mermaid
flowchart TD
    subgraph "Compilation Pipeline"
        direction LR
        SimpIR["SimpIR"] --> ImpIR["ImpIR"]
        ImpIR --> LLVM["LLVM IR"]
        LLVM --> Native["Native Code"]
    end

    subgraph "Operations"
        IFor["IFor (loops)"]
        IWhile["IWhile"]
        ICond["ICond (conditionals)"]
        MemOps["Memory Operations"]
        CallOps["Call Operations"]
    end

    subgraph "Memory Model"
        RepVal["RepVal"]
        Dest["Dest (destinations)"]
        BufferType["BufferType"]
    end

    ImpIR --> IFor
    ImpIR --> IWhile
    ImpIR --> ICond
    ImpIR --> MemOps
    ImpIR --> CallOps
    ImpIR --> RepVal
    ImpIR --> Dest
    ImpIR --> BufferType
```

Sources: [src/lib/Imp.hs:1-19](). [src/lib/ImpToLLVM.hs:1-16]().

## ImpIR Core Components

ImpIR consists of several key components that together form a complete imperative intermediate representation:

### ImpFunction

The `ImpFunction` is the main unit of computation in ImpIR. It represents a function with arguments, a body of instructions, and a calling convention. A SimpIR top-level lambda is converted to an ImpFunction through the `toImpFunction` function.

```mermaid
flowchart TD
    subgraph "ImpFunction Structure"
        ImpFun["ImpFunction"] --> |"consists of"| IFunType["IFunType"]
        ImpFun --> |"contains"| FunBody["Function Body"]
        
        IFunType --> |"specifies"| CC["CallingConvention"]
        IFunType --> |"defines"| ArgTypes["Argument Types"]
        IFunType --> |"defines"| ReturnTypes["Return Types"]
        
        FunBody --> |"contains"| Instrs["ImpInstr sequence"]
    end
```

Sources: [src/lib/Imp.hs:49-75]().

### Instructions and Expressions

ImpIR uses two main constructs to represent computation:

1. **ImpInstr (Instructions)**: These represent imperative operations with side effects like control flow, memory operations, and function calls.
2. **IExpr (Expressions)**: These represent pure computations that result in a value.

Key instruction types include:

- `IFor` and `IWhile`: Loop constructs
- `ICond`: Conditional execution
- `Alloc`, `Free`, `Store`: Memory operations
- `ICall`: Function calls
- `ILaunch`: Parallel execution

```mermaid
flowchart TD
    subgraph "ImpIR Instructions"
        ImpInstr["ImpInstr"] --> ControlFlow["Control Flow"]
        ImpInstr --> MemoryOps["Memory Operations"]
        ImpInstr --> FunctionOps["Function Operations"]

        ControlFlow --> IFor["IFor (loop)"]
        ControlFlow --> IWhile["IWhile"]
        ControlFlow --> ICond["ICond (if/else)"]
        
        MemoryOps --> Alloc["Alloc"]
        MemoryOps --> Free["Free"]
        MemoryOps --> Store["Store"]
        MemoryOps --> Load["IPtrLoad"]
        
        FunctionOps --> ICall["ICall"]
        FunctionOps --> ILaunch["ILaunch (parallel)"]
    end

    subgraph "Expression Hierarchy"
        IExpr["IExpr"] --> IIdxRepVal["IIdxRepVal (index)"]
        IExpr --> IBinOp["IBinOp (binary op)"]
        IExpr --> IUnOp["IUnOp (unary op)"]
        IExpr --> ILit["ILit (literal)"]
        IExpr --> IVar["IVar (variable)"]
    end
```

Sources: [src/lib/Imp.hs:300-517](). [src/lib/ImpToLLVM.hs:300-516]().

## Memory Model

ImpIR uses a sophisticated memory model to represent and manipulate data. It bridges the gap between SimpIR's high-level data types and the low-level memory operations of LLVM.

### RepVal (Representation Value)

The `RepVal` type represents a runtime value with its type and a tree of scalar values. This is how complex data structures are represented in ImpIR.

### Dest (Destination)

A `Dest` represents a location in memory where a value can be stored. It consists of a type and a tree of `IExpr` values pointing to memory locations.

```mermaid
flowchart TD
    subgraph "Memory Representation"
        RepVal["RepVal"] --> RepType["SType (Type)"]
        RepVal --> ValTree["Tree (Values)"]
        
        Dest["Dest"] --> DestType["SType (Type)"]
        Dest --> DestTree["Tree (IExpr pointers)"]
        
        BufferType["BufferType"] --> IndexStructure["IndexStructure"]
        BufferType --> ElementType["BufferElementType"]
        
        ElementType --> UnboxedValue["UnboxedValue"]
        ElementType --> BoxedBuffer["BoxedBuffer"]
    end
```

Sources: [src/lib/Imp.hs:585-629](). [src/lib/Imp.hs:583-681]().

### Type Representation

Types in ImpIR are represented as trees that correspond to the memory layout. Complex types like products and sums are represented as trees of simpler types.

| Type | Memory Representation |
|------|----------------------|
| Base Types | Direct scalar values |
| Product Types | Tree of component values |
| Sum Types | Tag + variant values |
| Reference Types | Pointer to value |
| Table Types | Pointer to buffer |

Sources: [src/lib/Imp.hs:683-705]().

## Memory Operations

ImpIR provides a comprehensive set of memory operations for allocating, accessing, and manipulating memory:

1. **Allocation**: 
   - `Alloc`: Allocates memory on CPU or GPU
   - `StackAlloc`: Allocates memory on the stack
   - `Free`: Deallocates memory

2. **Memory Access**:
   - `storeAtom`: Stores a value at a destination
   - `loadAtom`: Loads a value from a destination
   - `storeRepVal`: Stores a representation value

3. **Memory Manipulation**:
   - `MemCopy`: Copies memory between locations
   - `InitializeZeros`: Initializes memory to zeros
   - `indexDest`: Indexes into a destination
   - `projectDest`: Projects a field from a destination

```mermaid
flowchart TD
    subgraph "Memory Operations"
        direction TB
        
        Allocation["Allocation Operations"] --> Alloc["Alloc (heap)"]
        Allocation --> StackAlloc["StackAlloc (stack)"]
        Allocation --> Free["Free"]
        
        Access["Access Operations"] --> Store["storeAtom"]
        Access --> Load["loadAtom"]
        Access --> StoreRep["storeRepVal"]
        
        Manipulation["Memory Manipulation"] --> MemCopy["MemCopy"]
        Manipulation --> InitZeros["InitializeZeros"]
        Manipulation --> IndexOp["indexDest"]
        Manipulation --> ProjOp["projectDest"]
    end
```

Sources: [src/lib/Imp.hs:362-401](). [src/lib/ImpToLLVM.hs:362-396]().

## Control Flow

ImpIR provides imperative control flow structures, enabling precise control over execution:

### Loops

- `IFor`: A counted loop that executes a body for a fixed number of iterations
- `IWhile`: A conditional loop that executes while a condition is true

### Conditionals

- `ICond`: Conditional execution of one of two code blocks based on a predicate

### Function Calls

- `ICall`: Direct function call
- `ILaunch`: Launches a parallel computation (CPU threads or GPU kernels)

```mermaid
flowchart LR
    subgraph "Control Flow Implementation"
        direction TB
        
        IFor["IFor"] --> CompileLoop["compileLoop"]
        CompileLoop --> LLVMLoop["LLVM Loop Blocks"]
        
        IWhile["IWhile"] --> CompileWhile["compileWhile"]
        CompileWhile --> LLVMWhile["LLVM While Blocks"]
        
        ICond["ICond"] --> CompileIf["compileIf"]
        CompileIf --> LLVMIf["LLVM Conditional Blocks"]
        
        ICall["ICall"] --> CompileCall["emitCallInstr"]
        ICall --> CheckExitCode["Check Exit Code"]
    end
```

Sources: [src/lib/ImpToLLVM.hs:556-617]().

## Translation to LLVM

ImpIR is translated to LLVM IR through a series of compilation steps:

### The `impToLLVM` Function

The core of the translation is the `impToLLVM` function, which converts a closed ImpFunction to an LLVM module.

```mermaid
flowchart TD
    subgraph "ImpIR to LLVM Translation"
        direction TB
        
        ImpFun["ClosedImpFunction"] --> ImpToLLVM["impToLLVM"]
        ImpToLLVM --> CompileFunction["compileFunction"]
        
        CompileFunction --> StandardCC["StandardCC Path"]
        CompileFunction --> EntryFunCC["EntryFunCC Path"]
        CompileFunction --> CUDAKernelLaunch["CUDA Kernel Path"]
        
        StandardCC --> EmitParams["Emit Parameters"]
        StandardCC --> CompileBody["Compile Function Body"]
        StandardCC --> MakeFunction["Make LLVM Function"]
        
        CompileBody --> CompileInstr["compileInstr"]
        CompileInstr --> CompileExpr["compileExpr"]
        
        CompileInstr --> BinOp["compileBinOp"]
        CompileInstr --> UnOp["compileUnOp"]
        CompileInstr --> ControlFlow["Control Flow"]
        
        LLVM["LLVM Module"] --> RunPasses["runPasses"]
        RunPasses --> OptimizedLLVM["Optimized LLVM"]
    end
```

Sources: [src/lib/ImpToLLVM.hs:110-170](). [src/lib/ImpToLLVM.hs:185-297]().

### Instruction Compilation

Each ImpIR instruction is compiled to one or more LLVM instructions:

- Control flow instructions generate LLVM basic blocks and branch instructions
- Memory operations generate LLVM load, store, and memory management instructions
- Function calls generate LLVM call instructions

The compilation process handles different calling conventions:

- `StandardCC`: Standard function calls
- `EntryFunCC`: Entry points that can be called from outside
- `XLACC`: XLA-compatible calling convention
- `CUDAKernelLaunch`: CUDA kernel launches
- `MCThreadLaunch`: Multi-core thread launches

Sources: [src/lib/ImpToLLVM.hs:300-535]().

## Runtime Integration

ImpIR integrates with the runtime system to support execution of compiled code:

### Calling Compiled Functions

The runtime provides functions to call compiled ImpIR functions:

- `callEntryFun`: Calls a compiled entry function with arguments
- `loadLitVal`: Loads literal values from memory
- `storeLitVal`: Stores literal values to memory

```mermaid
flowchart TD
    subgraph "Runtime Integration"
        direction TB
        
        CompFun["Compiled Function"] --> CallEntryFun["callEntryFun"]
        
        CallEntryFun --> SetupArgs["Set Up Arguments"]
        CallEntryFun --> CallFunPtr["callFunPtr"]
        CallEntryFun --> LoadResults["Load Results"]
        
        SetupArgs --> StoreLitVals["storeLitVals"]
        LoadResults --> LoadLitVals["loadLitVals"]
        
        CallFunPtr --> NativeFunction["Native Function Execution"]
    end
```

Sources: [src/lib/Runtime.hs:59-69](). [src/lib/Runtime.hs:88-124]().

### Memory Management

The runtime provides functions for managing memory used by ImpIR code:

- Allocation and deallocation of memory
- Platform-specific memory operations (CPU vs. GPU)
- Special handling for vectors and complex data structures

Sources: [src/lib/Runtime.hs:126-143]().

## Summary

ImpIR serves as a crucial intermediate representation in the Dex compiler pipeline, bridging the gap between the high-level functional SimpIR and the low-level LLVM IR. It provides a platform for imperative optimizations and efficient code generation, with explicit control flow, memory operations, and support for different execution targets (CPU and GPU).

The transformation from SimpIR to ImpIR makes the code increasingly concrete and closer to the actual execution model of the target hardware, while still maintaining enough abstraction to support cross-platform code generation and optimizations.

---

# Page: Automatic Differentiation

# Automatic Differentiation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/brownian_motion.dx](examples/brownian_motion.dx)
- [examples/mandelbrot.dx](examples/mandelbrot.dx)
- [examples/pi.dx](examples/pi.dx)
- [examples/regression.dx](examples/regression.dx)
- [examples/rejection-sampler.dx](examples/rejection-sampler.dx)
- [examples/sierpinski.dx](examples/sierpinski.dx)
- [src/lib/Builder.hs](src/lib/Builder.hs)
- [src/lib/CheapReduction.hs](src/lib/CheapReduction.hs)
- [src/lib/CheckType.hs](src/lib/CheckType.hs)
- [src/lib/Core.hs](src/lib/Core.hs)
- [src/lib/Linearize.hs](src/lib/Linearize.hs)
- [src/lib/Name.hs](src/lib/Name.hs)
- [src/lib/QueryType.hs](src/lib/QueryType.hs)
- [src/lib/Serialize.hs](src/lib/Serialize.hs)
- [src/lib/Transpose.hs](src/lib/Transpose.hs)
- [src/lib/Types/Core.hs](src/lib/Types/Core.hs)

</details>



Automatic Differentiation (AD) is a core feature of Dex, enabling the computation of derivatives of arbitrary functions. This page explains how Dex implements automatic differentiation through linearization (forward mode) and transposition (reverse mode). For specific applications of AD in neural networks, see [Neural Networks](#10.1).

## Core Concepts

Automatic differentiation in Dex consists of two complementary approaches:

1. **Forward-mode AD** (linearization): Computes derivatives alongside values, efficient for functions with few inputs and many outputs
2. **Reverse-mode AD** (transposition): Computes derivatives backward, efficient for functions with many inputs and few outputs

```mermaid
graph TD
    subgraph "Automatic Differentiation"
        Forward["Forward Mode (Linearize)"]
        Reverse["Reverse Mode (Transpose)"]
        
        Forward -->|"Useful for"| FewParams["Functions with Few Parameters"]
        Reverse -->|"Useful for"| ManyParams["Functions with Many Parameters"]
    end
    
    subgraph "Implementation"
        LinearizeHS["Linearize.hs"]
        TransposeHS["Transpose.hs"]
        
        LinearizeHS --- Forward
        TransposeHS --- Reverse
    end
    
    subgraph "Applications"
        Grad["Gradients for Optimization"]
        ML["Machine Learning Models"]
        Sensitivity["Sensitivity Analysis"]
    end
    
    Forward --> Grad
    Reverse --> ML
    Forward --> Sensitivity
    Reverse --> Sensitivity
```

Sources: [src/lib/Linearize.hs:7-13](), [src/lib/Transpose.hs:7-13]()

## Architecture

The automatic differentiation system integrates tightly with Dex's IR (Intermediate Representation) and type system:

```mermaid
flowchart TD
    subgraph "AD System"
        Linearize["Linearize System"]
        Transpose["Transpose System"]
    end
    
    subgraph "IR System"
        SimpIR["Simplified IR (SimpIR)"]
        SAtom["SAtom (Simplified Atom)"]
        SExpr["SExpr (Simplified Expression)"]
    end
    
    subgraph "Helper Systems"
        Builder["Builder System"]
        QueryType["QueryType System"]
        TangentType["Tangent Type Computation"]
    end
    
    CoreIR["Core IR"] --> SimpIR
    
    Linearize -->|"transforms"| SimpIR
    Transpose -->|"transforms"| SimpIR
    
    Builder <-->|"used by"| Linearize
    Builder <-->|"used by"| Transpose
    
    QueryType <-->|"used by"| Linearize 
    QueryType <-->|"used by"| Transpose
    
    TangentType -->|"computes"| SAtom
    
    Transpose -->|"consulted by"| Linearize
    
    User["User Code"] -->|"applies"| Linearize
    User -->|"applies"| Transpose
```

Sources: [src/lib/Linearize.hs:25-43](), [src/lib/Transpose.hs:25-38](), [src/lib/Builder.hs:825-875]()

## Forward Mode (Linearization)

Forward mode AD, implemented in `Linearize.hs`, computes derivatives by tracking changes through each operation.

### Key Components

1. **PrimalM Monad**: Tracks primal computations with active variables
2. **TangentM Monad**: Computes tangent (derivative) values
3. **WithTangent**: Pairs primal values with tangent computations

```mermaid
flowchart TD
    subgraph "Linearization Process"
        linearize["linearize function"] -->|"calls"| linearizeLambdaApp
        linearizeLambdaApp -->|"processes"| linearizeExpr
        linearizeExpr -->|"calls"| linearizeAtom
        linearizeExpr -->|"calls"| linearizeOp
        linearizeExpr -->|"calls"| linearizeWithDecls
    end
    
    subgraph "Monads and Types"
        PrimalM["PrimalM (Primal computation)"]
        TangentM["TangentM (Tangent computation)"]
        WithTangent["WithTangent (Result type)"]
        
        PrimalM --->|"produces"| WithTangent
        WithTangent --->|"contains"| TangentM
    end
    
    subgraph "Data Structures"
        ActivePrimals["ActivePrimals (Tracked variables)"]
        TangentArgs["TangentArgs (Tangent variables)"]
        
        PrimalM -->|"uses"| ActivePrimals
        TangentM -->|"uses"| TangentArgs
    end
    
    linearize -->|"uses"| PrimalM
    linearize -->|"uses"| TangentM
```

Sources: [src/lib/Linearize.hs:35-97](), [src/lib/Linearize.hs:269-319]()

### Linearization Process

The linearization process walks through the program's IR, transforming each operation to also compute its derivative:

1. **Entry point**: The `linearize` function takes a lambda and an input value
2. **Transformation**: Each operation is transformed to compute both its value and its derivative
3. **Result**: Returns the original result and a function computing the derivative

```
linearize f x → (f(x), f'(x))
```

Sources: [src/lib/Linearize.hs:279-281](), [src/lib/Linearize.hs:310-317]()

### Tangent Type System

Dex computes appropriate tangent types for each value type in the program:

- **Scalar types**: Same type (e.g., Float → Float)
- **Products**: Products of tangent types
- **Tables**: Tables of tangent types
- **Functions**: Specially handled through linearization

The system includes zero elements and addition operations for each tangent space.

Sources: [src/lib/Builder.hs:834-854](), [src/lib/Builder.hs:883-894]()

## Reverse Mode (Transposition)

Reverse mode AD, implemented in `Transpose.hs`, computes derivatives by propagating gradients backward through the computation.

### Key Components

1. **TransposeM Monad**: Tracks and accumulates gradients
2. **TransposeSubstVal**: Represents linear variables and accumulators
3. **Accumulator management**: Central to the transpose algorithm

```mermaid
flowchart TD
    subgraph "Transposition Process"
        transpose["transpose function"] -->|"calls"| runTransposeM
        runTransposeM -->|"processes"| transposeExpr
        transposeExpr -->|"calls"| transposeAtom
        transposeExpr -->|"calls"| transposeOp
        transposeExpr -->|"calls"| transposeWithDecls
    end
    
    subgraph "Monad and Types"
        TransposeM["TransposeM (Transpose computation)"]
        TransposeSubstVal["TransposeSubstVal (Variable representation)"]
        
        TransposeM -->|"uses"| TransposeSubstVal
    end
    
    subgraph "Key Operations"
        withAccumulator["withAccumulator (Create gradient accumulator)"]
        emitCTToRef["emitCTToRef (Add to accumulator)"]
        
        transposeExpr -->|"uses"| withAccumulator
        transposeExpr -->|"uses"| emitCTToRef
    end
    
    transpose -->|"uses"| TransposeM
```

Sources: [src/lib/Transpose.hs:27-80](), [src/lib/Transpose.hs:89-114]()

### Transposition Process

The transposition process walks backward through the program's IR, computing contributions to the gradient:

1. **Entry point**: The `transpose` function takes a lambda and a cotangent (output gradient)
2. **Accumulation**: Gradients are accumulated in reverse order of the original computation
3. **Result**: Returns the gradient with respect to the input

```
transpose f ct → ∇x(ct • f(x))
```

Where `•` represents the dot product and `∇x` is the gradient with respect to x.

Sources: [src/lib/Transpose.hs:27-35](), [src/lib/Transpose.hs:115-146]()

## Integration with the Dex Compiler

Automatic differentiation is integrated into Dex's compiler pipeline:

```mermaid
flowchart LR
    subgraph "Frontend"
        DexSource["Dex Source Code"]
        Parser["Parser"]
        CoreIR["CoreIR"]
    end
    
    subgraph "Middle"
        Simplify["Simplification"]
        SimpIR["SimpIR"]
        Linearize["Linearize.hs"]
        Transpose["Transpose.hs"]
    end
    
    subgraph "Backend"
        Lower["Lowering"]
        ImpIR["ImpIR"]
        LLVM["LLVM Code Generation"]
        Execute["Execution"]
    end
    
    DexSource --> Parser
    Parser --> CoreIR
    CoreIR --> Simplify
    Simplify --> SimpIR
    
    SimpIR --> Linearize
    SimpIR --> Transpose
    Linearize --> SimpIR
    Transpose --> SimpIR
    
    SimpIR --> Lower
    Lower --> ImpIR
    ImpIR --> LLVM
    LLVM --> Execute
```

### Core Components

1. **Linearize.hs**: Implements forward-mode AD
2. **Transpose.hs**: Implements reverse-mode AD
3. **Builder.hs**: Provides utilities for constructing IR during differentiation
4. **QueryType.hs**: Used to query types during differentiation

### Compiler Hooks

AD is integrated into the compiler pipeline at the SimpIR level, allowing differentiation to happen after simplification but before lowering to imperative code.

Sources: [src/lib/Linearize.hs:25-34](), [src/lib/Transpose.hs:25-38]()

## Usage Examples

### Example 1: Basic Differentiation

In this example from regression.dx, we compute the gradient of a function using automatic differentiation:

```
def regress(featurize: (Float) -> d=>Float, xRaw:n=>Float, y:n=>Float) -> d=>Float given (d|Ix, n|Ix) =
  x = map featurize xRaw
  xT = transpose x
  solve (xT ** x) (xT **. y)
```

Here, the `transpose` operation uses AD to compute the transpose of the matrix.

Sources: [examples/regression.dx:45-48]()

### Example 2: Optimization

In the Mandelbrot set example, automatic differentiation is used implicitly to compute derivatives for the update function:

```
def update(c:Complex, z:Complex) -> Complex = c + (z * z)
```

AD enables the computation of derivatives of complex-valued functions without manual implementation.

Sources: [examples/mandelbrot.dx:8-8]()

### Example 3: Monte Carlo Methods

In the Monte Carlo Pi estimation example, differentiation is used to compute sensitivities:

```
def estimatePiAvgVal(key:Key) -> Float =
  x = rand key
  4.0 * sqrt (1.0 - sq x)
```

Sources: [examples/pi.dx:22-24]()

## Advanced Features

### Symbolic Tangents

Dex supports symbolic tangents for types that require custom linearization:

```
symbolicTangentTy :: (EnvReader m, Fallible1 m) => CType n -> m n (CType n)
symbolicTangentZero :: EnvReader m => SType n -> m n (SAtom n)
symbolicTangentNonZero :: EnvReader m => SAtom n -> m n (SAtom n)
```

Sources: [src/lib/Builder.hs:897-913]()

### Caching and Memoization

The transposition system uses caching to avoid recomputing transposed functions:

```
queryTranspositionCache :: EnvReader m => TopFunName n -> m n (Maybe (TopFunName n))
extendTranspositionCache :: (Mut n, TopBuilder m) => TopFunName n -> TopFunName n -> m n ()
```

This is particularly important for efficient AD in larger programs.

Sources: [src/lib/Transpose.hs:150-153](), [src/lib/Builder.hs:280-282]()

---

# Page: Forward-Mode AD

# Forward-Mode AD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/prelude.dx](lib/prelude.dx)
- [src/lib/Builder.hs](src/lib/Builder.hs)
- [src/lib/CheapReduction.hs](src/lib/CheapReduction.hs)
- [src/lib/CheckType.hs](src/lib/CheckType.hs)
- [src/lib/Core.hs](src/lib/Core.hs)
- [src/lib/Linearize.hs](src/lib/Linearize.hs)
- [src/lib/Name.hs](src/lib/Name.hs)
- [src/lib/QueryType.hs](src/lib/QueryType.hs)
- [src/lib/Transpose.hs](src/lib/Transpose.hs)
- [src/lib/Types/Core.hs](src/lib/Types/Core.hs)
- [tests/adt-tests.dx](tests/adt-tests.dx)
- [tests/eval-tests.dx](tests/eval-tests.dx)
- [tests/type-tests.dx](tests/type-tests.dx)
- [tests/uexpr-tests.dx](tests/uexpr-tests.dx)

</details>



This page explains Dex's implementation of forward-mode automatic differentiation (AD). Forward-mode AD calculates derivatives by propagating tangent values alongside primals in the same direction as the original computation. It provides an efficient way to calculate derivatives when the number of input variables is small. For reverse-mode AD, which is more efficient for functions with many inputs and few outputs, see [Reverse-Mode AD](#4.2).

## Key Concepts

### Primals and Tangents

In forward-mode AD, computation happens in two parallel tracks:

1. **Primal computation**: The original function evaluation
2. **Tangent computation**: Tracking how changes in inputs affect outputs

```mermaid
flowchart LR
    subgraph "Forward-Mode AD"
        direction LR
        Input["Input value\n(x)"] --> PrimalComp["Primal Computation\nf(x)"]
        TangentIn["Tangent value\n(ẋ)"] --> TangentComp["Tangent Computation\nJf(x)·ẋ"]
        PrimalComp --> Output["Output value\nf(x)"]
        TangentComp --> TangentOut["Output tangent\nJf(x)·ẋ"]
    end
```

Sources: [src/lib/Linearize.hs:279-281](). This is the main entry point for the forward-mode AD mechanism.

### Tangent Types

Every type in Dex that can be differentiated has a corresponding tangent type. For simple types like `Float`, the tangent type is the same as the original type. For compound types (pairs, tables, etc.), the tangent type follows the structure of the original type.

```mermaid
flowchart TD
    subgraph "Tangent Types"
        direction TB
        Float["Float"] --> FloatT["Float"]
        Pair["(a, b)"] --> PairT["(tangent a, tangent b)"]
        Table["n=>a"] --> TableT["n=>tangent a"]
        CustomType["Custom Type"] --> SymbolicTangent["SymbolicTangent"]
    end
```

Sources: [src/lib/Builder.hs:853-875](), [src/lib/QueryType.hs:853-872]()

## Implementation Details

### Linearization Process

Linearization is the process of transforming a function into a new function that computes both the original result and its derivative. The `linearize` function is the main entry point for this process.

```mermaid
flowchart TD
    subgraph "Linearization Process"
        direction TB
        linearize["linearize"] --> runPrimalM["runPrimalMInit"]
        runPrimalM --> linearizeLambda["linearizeLambdaApp"]
        linearizeLambda --> linearizeExpr["linearizeExpr"]
        linearizeExpr --> emitBoth["emitBoth"]
        linearizeExpr --> emitZeroT["emitZeroT"]
        linearizeLambda --> tangentFunAsLambda["tangentFunAsLambda"]
    end
```

Sources: [src/lib/Linearize.hs:278-283](), [src/lib/Linearize.hs:164-174]()

### Monadic Structure

Forward-mode AD in Dex is implemented using a monadic structure that tracks active variables (those being differentiated) and manages tangent computation:

```mermaid
flowchart TD
    subgraph "Monadic Structure"
        direction TB
        PrimalM["PrimalM Monad\n(Tracks active variables)"] --> ActivePrimals["ActivePrimals\n{activeVars, activeEffs}"]
        TangentM["TangentM Monad\n(Computes tangents)"] --> TangentArgs["TangentArgs\n[tangent values]"]
        WithTangent["WithTangent\n(Pairs primal with tangent)"]
        PrimalM --> WithTangent
        TangentM --> WithTangent
    end
```

Sources: [src/lib/Linearize.hs:35-51](), [src/lib/Linearize.hs:46-49]()

### Expression Linearization

Different expression types are linearized according to calculus rules. Here are the main expression types and how they're handled:

| Expression Type | Linearization Approach |
|-----------------|------------------------|
| Primitive Operations | Apply calculus rules (e.g., product rule, chain rule) |
| Function Application | Linearize the function and apply to linearized arguments |
| Control Flow | Track both branches and ensure tangent consistency |
| Table Operations | Linearize element-wise operations |
| References | Track mutations and their derivatives |

Sources: [src/lib/Linearize.hs:464-605](), [src/lib/Linearize.hs:607-739]()

## Using Forward-Mode AD

### Basic Usage

In Dex, you can use forward-mode AD by applying the `linearize` primitive to a function:

```
-- Computing the derivative of f(x) = x^2 at x = 3.0
result, derivative = linearize (\x. x * x) 3.0
```

The `linearize` function returns both the original function result and its derivative at the given point.

Sources: [src/lib/Linearize.hs:278-283]()

### Custom Linearization

For custom types, Dex allows you to define how linearization should be performed by implementing the `VSpace` interface, which defines how scalar multiplication works on your type.

```mermaid
flowchart LR
    subgraph "VSpace Interface"
        direction LR
        CustomType["Your Type"] --- VSpace["VSpace Interface"]
        VSpace --- ScalarMul["Scalar Multiplication\n(.*) : (Float, a) -> a"]
        VSpace --- DefaultOps["Default Operations\n*.  /  neg"]
    end
```

Sources: [lib/prelude.dx:459-464]()

## Integration with Dex

Forward-mode AD is tightly integrated with Dex's type system and compiler pipeline:

```mermaid
flowchart TD
    subgraph "AD in Compiler Pipeline"
        direction TB
        Source["Source Code (.dx)"] --> Parser["Parser"]
        Parser --> TypeChecker["Type Checker"]
        TypeChecker --> Inference["Type Inference"]
        Inference --> CoreIR["CoreIR"]
        CoreIR --> ADTransform["AD Transformation"]
        ADTransform --> ForwardAD["Forward-Mode AD\n(Linearize.hs)"]
        ADTransform --> ReverseAD["Reverse-Mode AD\n(Transpose.hs)"]
        ForwardAD --> SimpIR["SimpIR"]
        ReverseAD --> SimpIR
        SimpIR --> Lower["Lowering"]
        Lower --> LLVM["LLVM IR"]
        LLVM --> Execution["Execution"]
    end
```

Sources: [src/lib/Linearize.hs:7-33]()

## Advanced Features

### Tangent Zeros

Dex optimizes computation by not creating references for types with trivial vector spaces (those with only one possible value). This minimizes unnecessary work.

Sources: [src/lib/Linearize.hs:96-106]()

### Symbolic Tangents

For custom types where automatic differentiation might be complex, Dex supports symbolic tangents through the `SymbolicTangent` type.

Sources: [src/lib/Builder.hs:897-914]()

### Forward-Mode for Top-Level Functions

The `linearizeTopLam` function allows linearizing top-level functions, which can be more efficient because it avoids unnecessary closure creations.

Sources: [src/lib/Linearize.hs:283-463]()

## Relation to Other Systems

Forward-mode AD relates to several other systems in Dex:

1. **Type System**: Tangent types are derived from primal types
2. **Reverse-Mode AD**: For functions with many inputs and few outputs, reverse-mode AD (implemented in `Transpose.hs`) is more efficient
3. **Builder System**: The AD implementation uses Dex's builder system to construct transformed expressions

Sources: [src/lib/Linearize.hs:7-27](), [src/lib/Transpose.hs:1-28]()

---

# Page: Reverse-Mode AD

# Reverse-Mode AD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/prelude.dx](lib/prelude.dx)
- [src/lib/Builder.hs](src/lib/Builder.hs)
- [src/lib/CheapReduction.hs](src/lib/CheapReduction.hs)
- [src/lib/CheckType.hs](src/lib/CheckType.hs)
- [src/lib/Core.hs](src/lib/Core.hs)
- [src/lib/Linearize.hs](src/lib/Linearize.hs)
- [src/lib/Name.hs](src/lib/Name.hs)
- [src/lib/QueryType.hs](src/lib/QueryType.hs)
- [src/lib/Transpose.hs](src/lib/Transpose.hs)
- [src/lib/Types/Core.hs](src/lib/Types/Core.hs)
- [tests/adt-tests.dx](tests/adt-tests.dx)
- [tests/eval-tests.dx](tests/eval-tests.dx)
- [tests/type-tests.dx](tests/type-tests.dx)
- [tests/uexpr-tests.dx](tests/uexpr-tests.dx)

</details>



This page documents the reverse-mode automatic differentiation (AD) system in Dex. Reverse-mode AD allows efficient computation of gradients for functions with many inputs and few outputs, making it especially valuable for optimization problems like training neural networks. For forward-mode AD, see [Forward-Mode AD](#4.1).

## Overview

Reverse-mode AD in Dex is implemented as a two-phase process: first linearization, followed by transposition. The linearization phase converts a function into its linear approximation (similar to forward-mode AD), while the transposition phase allows us to efficiently compute gradients by running the linearized function "in reverse."

```mermaid
flowchart TB
    subgraph "Reverse-Mode AD Pipeline"
        direction LR
        Input["Original Function\nf: X → Y"]
        Lin["Linearization\nlinearize"]
        Transpose["Transposition\ntranspose"]
        LinFun["Linear Function\ndf: X → Y"]
        TransFun["Transposed Function\ndft: Y → X"]
        Output["Gradient\n∇f: X → X"]

        Input --> Lin
        Lin --> LinFun
        LinFun --> Transpose
        Transpose --> TransFun
        TransFun --> Output
    end
```

Sources: [src/lib/Linearize.hs:1-35](), [src/lib/Transpose.hs:1-35]()

## Core Components

The reverse-mode AD system consists of two main components:

1. **Linearization** (in `Linearize.hs`): Transforms a function into its linear approximation
2. **Transposition** (in `Transpose.hs`): Reverses the dataflow of the linearized function

```mermaid
flowchart LR
    subgraph "Core Components"
        direction TB
        
        PrimalM["PrimalM Monad\nTracking active variables"]
        TangentM["TangentM Monad\nConstructing tangent computations"]
        linearize["linearize(f, x)"]
        linearizeTopFun["linearizeTopFun\nFor top-level functions"]
        
        TransposeM["TransposeM Monad\nAccumulation of gradients"]
        transpose["transpose(f, ct)"]
        withAccumulator["withAccumulator\nGradient accumulation"]
        
        linearize --> PrimalM
        linearize --> TangentM
        linearizeTopFun --> PrimalM
        
        transpose --> TransposeM
        TransposeM --> withAccumulator
    end
```

Sources: [src/lib/Linearize.hs:40-100](). [src/lib/Transpose.hs:30-96]()

## Linearization

Linearization transforms a function into its linear approximation at a specific point. This is the first step of reverse-mode AD.

### Core Data Structures

```mermaid
classDiagram
    class ActivePrimals {
        activeVars: [AtomVar SimpIR n]
        activeEffs: EffectRow SimpIR n
    }
    
    class TangentArgs {
        [SAtomVar n]
    }
    
    class WithTangent {
        primal: e1 n
        tangent: TangentM l (e2 l)
    }
    
    ActivePrimals -- PrimalM: used by
    TangentArgs -- TangentM: used by
    WithTangent -- LinM: returned by
```

Sources: [src/lib/Linearize.hs:35-51]()

### Monads for Linearization

The linearization phase is implemented using two key monads:

1. **PrimalM**: Tracks "active" variables (those that contribute to gradients)
2. **TangentM**: Constructs the tangent computations for these active variables

```mermaid
flowchart TB
    subgraph "Linearization Monads"
        PrimalM["PrimalM (tracking active variables)"]
        TangentM["TangentM (computing tangents)"]
        
        SubstReader["SubstReaderT Name"]
        ReaderT["ReaderT1 ActivePrimals"]
        DoubleBuilder["DoubleBuilder SimpIR"]
        
        ReaderT1["ReaderT1 TangentArgs"]
        
        SubstReader --> ReaderT
        ReaderT --> DoubleBuilder
        PrimalM --- SubstReader
        
        ReaderT1 --> DoubleBuilder
        TangentM --- ReaderT1
    end
```

Sources: [src/lib/Linearize.hs:44-46]()

### Main Functions

The key functions in the linearization process are:

- **linearize**: The main entry point, linearizes a function at a specific point
- **linearizeTopLam**: Specializes linearization for top-level functions
- **linearizeExpr**: Linearizes individual expressions recursively
- **pureLin**: Handles purely linear computations
- **emitZeroT**: Generates zero tangents for non-active variables

Sources: [src/lib/Linearize.hs:275-286](), [src/lib/Linearize.hs:283-302]()

## Transposition

Transposition reverses the dataflow of a linearized function, allowing efficient gradient computation. This is the second phase of reverse-mode AD.

### Core Concepts

The transposition system uses a special pattern of monadic accumulation to efficiently implement reverse-mode AD:

1. It uses references and a writer effect to accumulate gradients
2. It tracks linear variables through a custom substitution mechanism
3. It handles different operations by generating appropriate "reverse" versions

```mermaid
flowchart TB
    subgraph "Transposition Components"
        TransposeM["TransposeM Monad"]
        withAccumulator["withAccumulator\nKey accumulation primitive"]
        transposeExpr["transposeExpr\nGenerate reverse expressions"]
        transposeTopFun["transposeTopFun\nFor top-level functions"]
        
        SubstVal["TransposeSubstVal\nVariable tracking"]
        
        withAccumulator --> emitRunWriter["emitRunWriter\nFor accumulation"]
        transposeExpr --> emitCTToRef["emitCTToRef\nEmit cotangent accumulation"]
        
        TransposeM --> withAccumulator
        TransposeM --> transposeExpr
        TransposeM --> transposeTopFun
        TransposeM --> SubstVal
    end
```

Sources: [src/lib/Transpose.hs:70-97](), [src/lib/Transpose.hs:99-135]()

### Main Functions

The key functions in the transposition process are:

- **transpose**: The main entry point, transposes a linearized function
- **transposeTopFun**: Specializes transposition for top-level functions
- **transposeExpr**: Transposes individual expressions recursively
- **withAccumulator**: Manages gradient accumulation
- **emitCTToRef**: Accumulates cotangents into references

Sources: [src/lib/Transpose.hs:27-35](), [src/lib/Transpose.hs:40-55]()

## Vector Space Operations

Reverse-mode AD relies on vector space operations to handle gradient computation correctly. The system provides several key operations:

- **tangentType**: Computes the tangent space type for a given type
- **zeroAt**: Creates a zero element in the tangent space
- **addTangent**: Implements addition in the tangent space
- **tangentBaseMonoidFor**: Creates a monoid for accumulating tangents

```mermaid
flowchart TB
    subgraph "Vector Space Operations"
        tangentType["tangentType: Type → Type"]
        zeroAt["zeroAt: Type → Value"]
        addTangent["addTangent: Value → Value → Value"]
        tangentBaseMonoidFor["tangentBaseMonoidFor: Type → BaseMonoid"]
        
        tangentType --> dataType["Base, Product, Table types"]
        zeroAt --> tangentType
        addTangent --> cases["Different handling for\nscalars, products, tables"]
        tangentBaseMonoidFor --> zeroAt
        tangentBaseMonoidFor --> addTangent
    end
```

Sources: [src/lib/Builder.hs:834-896]()

## Integration with Builder System

The reverse-mode AD system integrates with Dex's Builder system for code generation:

- **emitLin**: Marks expressions as linear (for linearization)
- **emitHofLin**: Similar, but for higher-order functions
- **buildFor**: Builds loops that respect AD constraints
- **emitRunWriter**: Used for accumulation in reverse-mode

```mermaid
flowchart TB
    subgraph "Builder Integration"
        emitLin["emitLin: Mark linear computations"]
        emitHofLin["emitHofLin: For higher-order functions"]
        buildFor["buildFor: AD-aware loops"]
        emitRunWriter["emitRunWriter: For accumulation"]
        
        Builder["Builder Typeclass"]
        ScopableBuilder["ScopableBuilder Typeclass"]
        
        Builder --> emitLin
        Builder --> emitHofLin
        ScopableBuilder --> buildFor
        ScopableBuilder --> emitRunWriter
    end
```

Sources: [src/lib/Builder.hs:824-832](), [src/lib/Builder.hs:754-778]()

## Usage Example

A typical usage of reverse-mode AD in Dex looks like:

```
def grad(f: a -> Float) -> (a -> a) given (a | VSpace) =
  \x. snd $ linearize f x
```

This creates a gradient function that, when applied to a point `x`, returns the gradient of `f` at that point.

## End-to-End Process

The complete reverse-mode AD process flows through several stages:

```mermaid
flowchart TB
    subgraph "Reverse-Mode AD Process"
        direction TB
        
        Function["Original function f"]
        Point["Input point x"]
        
        linearize["linearize(f, x)"]
        
        PrimalResult["Primal result f(x)"]
        LinLam["Linearized function df_x"]
        
        transpose["transpose(df_x, y*)"]
        
        Cotangent["Cotangent y*"]
        Gradient["Gradient ∇f(x)"]
        
        Function --> linearize
        Point --> linearize
        
        linearize --> PrimalResult
        linearize --> LinLam
        
        LinLam --> transpose
        Cotangent --> transpose
        
        transpose --> Gradient
    end
```

Sources: [src/lib/Linearize.hs:275-286](), [src/lib/Transpose.hs:27-35]()

## Implementation Notes

1. **Tangent types**: For each type, the system determines an appropriate tangent space type (e.g., Float for Float, product for product types)

2. **Accumulation pattern**: Reverse-mode AD uses a writer effect to accumulate gradients during the reverse pass

3. **Handling of effects**: Special care is taken to ensure that effects are properly handled during differentiation

4. **Optimizations**: The system includes optimizations for singleton types and non-active variables

5. **Custom linearization**: The system supports custom linearization rules for primitives and complex operations

Sources: [src/lib/Linearize.hs:200-245](), [src/lib/Transpose.hs:89-110]()

## Symbolic Tangents

The system includes support for symbolic tangents, allowing more flexible differentiation:

```mermaid
flowchart TB
    subgraph "Symbolic Tangents"
        SymbolicTangent["SymbolicTangent type"]
        symbolicTangentZero["symbolicTangentZero"]
        symbolicTangentNonZero["symbolicTangentNonZero"]
        
        SymbolicTangent --> SumType["SumType [UnitTy, argTy]"]
        symbolicTangentZero --> Zero["SumCon 0 UnitVal"]
        symbolicTangentNonZero --> NonZero["SumCon 1 val"]
    end
```

Sources: [src/lib/Builder.hs:897-914]()

## Relation to Other Systems

Reverse-mode AD in Dex is closely related to other compiler components:

1. **Type system**: Interacts with the type system to determine tangent types
2. **Builder system**: Uses the builder for code generation
3. **Core IR**: Operates on the simplified IR (SimpIR)
4. **Forward-mode AD**: Shares linearization with forward-mode AD

Sources: [src/lib/Linearize.hs:1-10](), [src/lib/Builder.hs:824-832]()

---

# Page: Module System

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dex.cabal](dex.cabal)
- [makefile](makefile)
- [src/dex.hs](src/dex.hs)
- [src/lib/Serialize.hs](src/lib/Serialize.hs)
- [src/lib/TopLevel.hs](src/lib/TopLevel.hs)

</details>



## Purpose and Scope

This document describes the module system in Dex, which provides mechanisms for organizing code into reusable units, importing functionality between files, and efficiently caching compiled modules. It covers how modules are loaded, resolved, evaluated, and cached. For information about evaluating individual expressions or declarations within modules, see the Compiler Pipeline [2]().

## Overview

The Dex module system allows developers to organize code across multiple files and leverage code reuse through imports. The system handles:

1. Module discovery and loading
2. Transitive dependency resolution
3. Import management
4. Efficient caching of compiled modules

### Module System Architecture

```mermaid
flowchart TB
    subgraph "Module Loader"
        findDepsTransitively["findDepsTransitively"]
        loadModuleSource["loadModuleSource"]
        parseUModuleDepsCached["parseUModuleDepsCached"]
    end

    subgraph "Module Evaluator"
        evalPartiallyParsedUModuleCached["evalPartiallyParsedUModuleCached"]
        evalPartiallyParsedUModule["evalPartiallyParsedUModule"] 
        evalUModule["evalUModule"]
    end

    subgraph "Import System"
        ensureModuleLoaded["ensureModuleLoaded"]
        importModule["importModule"]
    end

    subgraph "Caching System"
        loadCache["loadCache"]
        storeCache["storeCache"]
        clearCache["clearCache"]
    end

    DexSource["Source Files (.dx)"] --> findDepsTransitively
    findDepsTransitively --> loadModuleSource
    loadModuleSource --> parseUModuleDepsCached
    parseUModuleDepsCached --> evalPartiallyParsedUModuleCached
    
    evalPartiallyParsedUModuleCached --> evalPartiallyParsedUModule
    evalPartiallyParsedUModule --> evalUModule
    
    REPL["REPL/Script Session"] --> ensureModuleLoaded
    ensureModuleLoaded --> findDepsTransitively
    ensureModuleLoaded --> evalPartiallyParsedUModuleCached
    importModule --> ensureModuleLoaded
    
    evalPartiallyParsedUModuleCached --> Caching{{"Check Cache"}}
    Caching -- "Cache Hit" --> CachedResult["Cached Result"]
    Caching -- "Cache Miss" --> evalPartiallyParsedUModule
    
    TopStateEx["TopStateEx Environment"] <--> loadCache
    TopStateEx <--> storeCache
    clearCache --> Cache[("Cache File")]
```

Sources: [src/lib/TopLevel.hs:198-206](), [src/lib/TopLevel.hs:347-368](), [src/lib/TopLevel.hs:724-745]()

## Module Structure and Names

In Dex, modules are represented as source files with a `.dx` extension. Each module has a source name that identifies it. There are three types of module names:

```mermaid
classDiagram
    class ModuleSourceName {
        <<enum>>
    }
    ModuleSourceName <|-- OrdinaryModule
    ModuleSourceName <|-- Prelude
    ModuleSourceName <|-- Main
    
    class OrdinaryModule {
        +String name
    }
    
    class Prelude {
        "Special module loaded by default"
    }
    
    class Main {
        "Entry point module"
    }
```

Sources: [src/lib/TopLevel.hs:697-702]()

### Module Loading Process

When Dex needs to load a module, it follows this process:

1. The module file is located using the configured library paths
2. The module's dependencies are identified by parsing its imports
3. Dependencies are loaded recursively in dependency order
4. Each module's contents are parsed, evaluated, and cached

This is implemented primarily in the `ensureModuleLoaded` and `findDepsTransitively` functions.

```mermaid
flowchart TB
    Start["Load Module Request"] --> LocateModule["Locate Module File"]
    LocateModule --> ParseImports["Parse Module Imports"]
    ParseImports --> FindDeps["Find Transitive Dependencies"]
    FindDeps --> SortDeps["Topologically Sort Dependencies"]
    SortDeps --> LoadDeps["Load Dependencies First"]
    LoadDeps --> EvalModule["Evaluate Module"]
    EvalModule --> CacheModule["Cache Module Evaluation"]
    CacheModule --> FinishLoad["Module Loaded"]
```

Sources: [src/lib/TopLevel.hs:198-206](), [src/lib/TopLevel.hs:347-368]()

## Module Evaluation

When a module is evaluated, it goes through several phases:

1. **Parsing**: The module's source code is parsed into an abstract syntax tree
2. **Type Checking**: The module's declarations are type-checked
3. **Evaluation**: The module's declarations are evaluated
4. **Caching**: The results are cached for future use

These phases are handled by the `evalPartiallyParsedUModule` and `evalUModule` functions.

```mermaid
flowchart TB
    subgraph "Module Evaluation Process"
        Source["Source Code"] --> Parse["Parse"]
        Parse --> UModule["Untyped Module (UModule)"]
        UModule --> TypeCheck["Type Check"]
        TypeCheck --> Module["Typed Module (Module)"]
        Module --> Emit["Emit Module Binding"]
    end
    
    subgraph "Module Structure"
        Module2["Module"] --> Name["Module Name"]
        Module2 --> DirectDeps["Direct Dependencies"]
        Module2 --> TransDeps["Transitive Dependencies"]
        Module2 --> SourceMap["Source Map"]
        Module2 --> SynthCandidates["Synthetic Candidates"]
    end
```

Sources: [src/lib/TopLevel.hs:413-431]()

### Cached Evaluation

To improve performance, Dex caches the results of module evaluation. The caching system tracks:

- File hashes to detect changes to module source code
- Module dependencies to detect changes to imported modules
- Evaluation results to avoid redundant computation

This is implemented in the `evalPartiallyParsedUModuleCached` function.

```mermaid
flowchart TB
    ModuleRequest["Module Request"] --> CheckCache{"Check Cache Entry"}
    CheckCache -- "Cache Miss" --> LoadDeps["Load Dependencies"]
    CheckCache -- "Cache Hit" --> ValidateHash{"Validate File Hash & Deps"}
    ValidateHash -- "Invalid" --> LoadDeps
    ValidateHash -- "Valid" --> CachedResult["Return Cached Result"]
    
    LoadDeps --> EvalModule["Evaluate Module"]
    EvalModule --> UpdateCache["Update Cache"]
    UpdateCache --> ReturnResult["Return Result"]
```

Sources: [src/lib/TopLevel.hs:387-411]()

## Caching System

The module system uses a persistent cache stored on disk to avoid recompiling unchanged modules between Dex sessions. This cache contains:

1. Compiled module evaluation results
2. Module dependencies information
3. Serialized representations of runtime values

The cache is loaded at startup and saved when Dex exits.

### Cache Structure

```mermaid
flowchart TB
    subgraph "TopStateEx"
        Env["Environment"]
        RuntimeEnv["Runtime Environment"]
    end
    
    subgraph "Cached Data"
        ModuleEvaluations["Module Evaluations"]
        ParsedDeps["Parsed Dependencies"]
        SpecializedCode["Specialized Code"]
    end
    
    Env --> Cache["Cache"]
    Cache --> ModuleEvaluations
    Cache --> ParsedDeps
    Cache --> SpecializedCode
    
    ModuleEvaluations --> CacheEntry["(FileHash, Dependencies) → Module"]
    ParsedDeps --> DepEntry["Name → (FileHash, [Dependencies])"]
```

Sources: [src/lib/TopLevel.hs:724-788](), [src/lib/Serialize.hs:1-88]()

### Pointer Snapshots

The caching system uses pointer snapshots to serialize and deserialize data with pointers. This allows compiled code with memory references to be properly cached and restored between sessions.

```mermaid
flowchart TB
    subgraph "Pointer Handling"
        takePtrSnapshot["takePtrSnapshot"]
        restorePtrSnapshot["restorePtrSnapshot"]
    end
    
    subgraph "Snapshot Types"
        PtrLitVal["PtrLitVal"] --> NullPtr["NullPtr"]
        PtrLitVal --> ActualPtr["PtrLitVal (Raw Pointer)"]
        PtrLitVal --> SnapShot["PtrSnapshot"]
        
        SnapShot --> ByteArray["ByteArray"]
        SnapShot --> PtrArray["PtrArray"]
    end
    
    ActualPtr -- "Serialize" --> takePtrSnapshot
    takePtrSnapshot --> SnapShot
    SnapShot -- "Deserialize" --> restorePtrSnapshot
    restorePtrSnapshot --> ActualPtr
```

Sources: [src/lib/Serialize.hs:31-68]()

## Library Paths and Import Resolution

Dex looks for modules in specified library paths. These paths can be:

1. Built-in library path (included with Dex)
2. User-specified directories

The library paths are configured through command-line arguments or environment variables.

### Library Path Configuration

```mermaid
flowchart TB
    subgraph "LibPath Types"
        LibPath["LibPath"]
        LibDirectory["LibDirectory FilePath"]
        LibBuiltinPath["LibBuiltinPath"]
        
        LibPath --> LibDirectory
        LibPath --> LibBuiltinPath
    end
    
    subgraph "EvalConfig"
        Config["EvalConfig"] --> BackendName["backendName"]
        Config --> LibPaths["libPaths: [LibPath]"]
        Config --> PreludeFile["preludeFile: Maybe FilePath"]
        Config --> OptLevel["optLevel"]
    end
    
    CommandLine["Command Line Arguments"] --> Config
    Config --> ModuleLoader["Module Loading System"]
    ModuleLoader --> findFullPath["findFullPath"]
    findFullPath --> resolveBuiltinPath["resolveBuiltinPath"]
```

The built-in library path is resolved to the installation directory of Dex, while user-specified directories are used as-is.

Sources: [src/lib/TopLevel.hs:84-92](), [src/lib/TopLevel.hs:694-710](), [src/dex.hs:147-154]()

## Prelude and Standard Library

Dex includes a standard prelude that is automatically imported in every module unless explicitly disabled. The prelude provides basic functionality like:

- Type definitions and type classes
- Common functions and operators
- Standard data structures

The prelude is treated as a special module named `Prelude`.

```mermaid
flowchart TB
    UserModule["User Module"] --> ImportPrelude["Import Prelude"]
    ImportPrelude --> PreludeModule["Prelude Module"]
    PreludeModule --> StdLib["Standard Library Modules"]
    
    EvalConfig["EvalConfig"] --> PreludePath["preludeFile"]
    PreludePath -- "Default" --> BuiltinPrelude["Built-in Prelude"]
    PreludePath -- "Custom" --> CustomPrelude["Custom Prelude"]
    
    BuiltinPrelude --> PreludeModule
    CustomPrelude --> PreludeModule
```

Sources: [src/lib/TopLevel.hs:60-69](), [src/dex.hs:147-154]()

## Module-Related Commands

Dex provides several commands for working with modules:

| Command | Description |
|---------|-------------|
| `dex script <file.dx>` | Execute a Dex script file |
| `dex repl` | Start an interactive REPL session |
| `dex clean` | Clear the module cache |

Sources: [src/dex.hs:121-130](), [makefile:390-398]()

## Performance Considerations

Module loading and evaluation can be a significant performance bottleneck, especially for large projects. The caching system helps mitigate this by:

1. Avoiding re-parsing unchanged modules
2. Skipping re-evaluation of unchanged modules and their dependencies
3. Persisting compiled code between sessions

This is particularly important for interactive use cases like the REPL and web interface.

Sources: [src/lib/TopLevel.hs:387-411](), [src/lib/TopLevel.hs:724-745]()

---

# Page: Module Evaluation

# Module Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dex.cabal](dex.cabal)
- [makefile](makefile)
- [src/dex.hs](src/dex.hs)
- [src/lib/TopLevel.hs](src/lib/TopLevel.hs)

</details>



This document explains how the Dex language loads, compiles, and caches modules. We'll cover the entire module evaluation pipeline, from locating module source files to producing compiled, cached modules that can be imported and used. For information about the caching system that supports this process, see [Caching System](#5.2).

## Module System Overview

The Dex module system manages the loading, parsing, evaluation, and caching of modules. A module in Dex is a compilation unit containing definitions that can be imported by other modules. Each module has a name, dependencies, and contains source blocks with definitions, commands, and other directives.

The module evaluation system is responsible for:
1. Finding and loading module source files
2. Parsing modules and identifying their dependencies
3. Ensuring dependencies are loaded (recursively) before evaluating a module
4. Evaluating module contents (typechecking, compiling)
5. Caching modules to avoid redundant work
6. Managing the scope of imported names

**Module Evaluation Diagram**

```mermaid
flowchart TD
    subgraph "Module Evaluation Process"
        direction TB

        sourceFile["Source File (.dx)"]
        loadSource["loadModuleSource
        Find module file in lib paths"]
        parseModule["parseUModule
        Parse into UModule"]
        findDeps["findDepsTransitively
        Discover dependencies"]
        ensureLoaded["ensureModuleLoaded
        Load all dependencies first"]
        evalModule["evalPartiallyParsedUModuleCached
        Cached module evaluation"]
        cacheModule["Extend Cache
        Store evaluated module"]
        importModule["importModule
        Import into current scope"]

        sourceFile --> loadSource
        loadSource --> parseModule
        parseModule --> findDeps
        findDeps --> ensureLoaded
        ensureLoaded --> evalModule
        evalModule --> cacheModule
        evalModule --> importModule
    end
```

Sources: [src/lib/TopLevel.hs:195-206](), [src/lib/TopLevel.hs:350-369](), [src/lib/TopLevel.hs:387-411]()

## Module Structure and Resolution

### Module Types and Names

In Dex, modules are identified using `ModuleSourceName`, which can be:
- `Main` - the current file being executed 
- `Prelude` - the standard library prelude
- `OrdinaryModule` - named modules (e.g., "linalg", "parser")

When a module is imported, Dex searches for its source file in the library paths provided in the configuration.

**Module Name Resolution**

```mermaid
flowchart LR
    subgraph "Module Name Resolution"
        direction LR
        
        modName["ModuleSourceName"]
        
        mainMod["Main
        Current file"]
        
        preludeMod["Prelude
        Standard library"]
        
        ordinaryMod["OrdinaryModule
        Named modules"]
        
        libPaths["Library Paths
        - LibBuiltinPath (default)
        - LibDirectory (custom)"]
        
        modName -->|"type of"| mainMod
        modName -->|"type of"| preludeMod
        modName -->|"type of"| ordinaryMod
        
        ordinaryMod -->|"resolved using"| libPaths
        preludeMod -->|"resolved using"| libPaths
    end
```

Sources: [src/lib/TopLevel.hs:84-84](), [src/lib/TopLevel.hs:692-710]()

### Module Source Resolution

To find a module's source file, Dex uses the `loadModuleSource` function, which searches through library paths configured via command line options:

```
dex --lib-path path1:path2:BUILTIN_LIBRARIES
```

The `LibPath` type represents either a built-in library path (`LibBuiltinPath`) or a custom directory (`LibDirectory`). The function searches for `.dx` files through these paths.

Sources: [src/lib/TopLevel.hs:692-710](), [src/dex.hs:180-191]()

## Module Loading Process

### Dependency Resolution

Before a module can be evaluated, all its dependencies must be loaded first. Dex uses `findDepsTransitively` to discover a topologically sorted list of all required modules:

1. Parse the module to find its direct dependencies
2. For each dependency, recursively find its dependencies
3. Return a list of all dependencies in an order where dependencies come before modules that depend on them

This ensures that when evaluation begins, all required modules are available.

**Dependency Resolution Process**

```mermaid
flowchart TD
    subgraph "Dependency Resolution"
        direction TB
        
        findDeps["findDepsTransitively
        Start with initial module"]
        
        parseModuleDeps["parseUModuleDeps
        Parse module and extract imports"]
        
        alreadyLoaded["Check already loaded modules
        Skip modules already in environment"]
        
        visitDeps["Recursively visit dependencies
        in depth-first order"]
        
        toposortedList["Return toposorted list
        Dependencies before dependents"]
        
        findDeps --> alreadyLoaded
        alreadyLoaded -->|"if not loaded"| parseModuleDeps
        parseModuleDeps --> visitDeps
        visitDeps --> toposortedList
    end
```

Sources: [src/lib/TopLevel.hs:350-369](), [src/lib/TopLevel.hs:374-386]()

### Module Parsing

Modules are initially parsed into an `UModule` (untyped module), which contains:
- Module name
- Source blocks (declarations, commands, imports, etc.)

Parsing is done in two phases:
1. First, just enough to extract dependencies (`parseUModuleDeps`)
2. Later, a full parse to evaluate the module contents (`finishUModuleParse`)

This two-phase approach allows Dex to resolve the dependency graph without fully parsing each module.

Sources: [src/lib/TopLevel.hs:374-386](), [src/lib/TopLevel.hs:414-422]()

## Module Evaluation Pipeline

### Cached Evaluation

The `evalPartiallyParsedUModuleCached` function is the main entry point for module evaluation. It:

1. Checks if the module is already in the cache
2. If cached and still valid (based on file hash and dependency versions), returns the cached result
3. Otherwise, evaluates the module and updates the cache

This drastically improves compilation times for complex programs with many modules.

**Cached Module Evaluation**

```mermaid
flowchart TD
    subgraph "Cached Module Evaluation"
        direction TB
        
        evalCached["evalPartiallyParsedUModuleCached
        Attempt to use cache"]
        
        isMain{"Is Main module?"}
        
        loadDeps["Load all direct dependencies
        Ensure they're available"]
        
        checkCache{"Check module cache
        File hash + dependencies"}
        
        evalFresh["evalPartiallyParsedUModule
        Evaluate module from scratch"]
        
        updateCache["Update cache with
        new evaluation result"]
        
        returnCached["Return cached result"]
        
        evalCached --> isMain
        isMain -->|"Yes"| evalFresh
        isMain -->|"No"| loadDeps
        loadDeps --> checkCache
        checkCache -->|"Cache hit"| returnCached
        checkCache -->|"Cache miss"| evalFresh
        evalFresh --> updateCache
        updateCache --> returnCached
    end
```

Sources: [src/lib/TopLevel.hs:387-411]()

### Module Evaluation Process

When a module is evaluated from scratch, the following steps occur:

1. Parse the module completely 
2. Evaluate each source block in the module
3. Capture definitions, source mappings, and synthetic candidates from evaluation
4. Create a `Module` object with the module name, direct dependencies, transitive dependencies, source map, and synthetic candidates
5. Emit the module into the environment

This process happens in the `TopperM` monad, which provides access to the compiler environment and captures outputs from the evaluation.

Sources: [src/lib/TopLevel.hs:414-432]()

## Source Block Evaluation

Each module consists of multiple source blocks (declarations, commands, imports, etc.), which are evaluated sequentially:

**Source Block Types**
- `TopDecl` - Function and type definitions
- `Command` - Special commands like evaluation, type queries
- `DeclareForeign` - FFI declarations
- `Misc` - Imports, environment queries, prose blocks, comments

The evaluation of a source block can have different effects:
- Adding definitions to the environment
- Executing code
- Importing another module
- Producing output

Sources: [src/lib/TopLevel.hs:210-321]()

## Module Import Mechanism

When a module is imported with `import mod`, the `importModule` function:

1. Looks up the loaded module
2. Accesses its transitive imports
3. Creates a new `ImportStatus` that includes both the direct import and all transitive imports
4. Emits this import status to the local module environment

This allows the importing module to access all definitions from the imported module and its dependencies.

**Import Status Structure**

```mermaid
flowchart LR
    subgraph "Import Status"
        direction LR
        
        importStatus["ImportStatus"]
        
        directImports["Direct Imports
        Set of immediately imported modules"]
        
        transitiveImports["Transitive Imports
        Set of all modules imported directly or indirectly"]
        
        importStatus --- directImports
        importStatus --- transitiveImports
    end
```

Sources: [src/lib/TopLevel.hs:444-453]()

## Module Caching System

### Cache Structure

The module cache consists of:
- Parsed dependencies cache - Maps module names to (file hash, dependencies)
- Module evaluations cache - Maps module names to (file hash + dependencies, evaluated module)

The cache is stored in the `TopStateEx` object, which contains the environment and runtime configuration.

### Cache Storage

Dex saves the cache to disk after each successful execution to avoid redundant work in subsequent runs. The cache is stored as a serialized environment at a location determined by `getCachePath`:

```
$XDG_CACHE_HOME/dex/dex.cache
```

(Typically `~/.cache/dex/dex.cache` on Linux systems)

The cache is automatically loaded at startup and saved at exit, providing persistent compilation across sessions.

Sources: [src/lib/TopLevel.hs:725-744](), [src/lib/TopLevel.hs:784-787]()

## Module Evaluation Environment

### TopperM Monad

Module evaluation occurs within the `TopperM` monad, which provides:
- Access to the evaluation configuration 
- Logging capabilities
- Error handling
- The runtime environment
- The module environment

```mermaid
flowchart TD
    subgraph "TopperM Environment"
        direction TB
        
        topperM["TopperM Monad"]
        
        topBuilderT["TopBuilderT
        Manages top-level bindings"]
        
        readerT["ReaderT TopperReaderData
        Configuration and runtime"]
        
        ioM["IO Monad
        Side effects"]
        
        evalConfig["EvalConfig
        - Backend
        - Library paths
        - Optimization level"]
        
        runtimeEnv["RuntimeEnv
        Dynamic variable pointers"]
        
        logger["LogAction
        Output handling"]
        
        topperM --- topBuilderT
        topBuilderT --- readerT
        readerT --- ioM
        
        readerT --- evalConfig
        readerT --- runtimeEnv
        readerT --- logger
    end
```

Sources: [src/lib/TopLevel.hs:82-117](), [src/lib/TopLevel.hs:119-148]()

### TopStateEx

The `TopStateEx` type encapsulates the entire state of the Dex session:
- Environment (`Env`) - Contains definitions, rules, cache
- Runtime environment (`RuntimeEnv`) - Contains dynamic variable pointers

This state is serialized to disk for caching and restored when Dex starts.

Sources: [src/lib/TopLevel.hs:126-128]()

## Practical Module Usage

### Prelude Loading

By default, Dex automatically loads the prelude module at startup:
- In REPL mode, it evaluates `preludeImportBlock` before handling user input
- In script mode, the prelude is loaded before evaluating the script
- A custom prelude can be specified with `--prelude filepath` option

### Module Cache Considerations

A few important aspects of the caching system to be aware of:
- The cache is automatically cleared when building Dex (`make build`)
- The cache can be manually cleared with `dex clean`
- Modules are invalidated in the cache when their source file changes or when any of their dependencies change

Sources: [src/dex.hs:45-70](), [makefile:158-159]()

## Integration with Other Subsystems

The module evaluation system interfaces with several other Dex subsystems:

1. **Compiler Pipeline** - After loading modules, their contents flow through the compiler pipeline (parser, type checker, optimizer, code generator)

2. **Error Handling** - Errors during module loading and evaluation are reported through the error handling system

3. **Runtime System** - Compiled modules are executed by the runtime system

4. **Foreign Function Interface** - Modules can contain FFI declarations that interface with external code

Sources: [src/lib/TopLevel.hs:573-578](), [src/lib/TopLevel.hs:185-206]()

## Command Line Interface

Users can control module loading through command line options:

| Option | Description |
|--------|-------------|
| `--lib-path PATH` | Sets library search paths (colon-separated) |
| `--prelude FILE` | Specifies a custom prelude file |
| `script FILE` | Executes a script file as a module |
| `clean` | Clears the module cache |

The `BUILTIN_LIBRARIES` special path resolves to the built-in library directory installed with Dex.

Sources: [src/dex.hs:147-154](), [src/dex.hs:180-191]()

---

# Page: Caching System

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dex.cabal](dex.cabal)
- [makefile](makefile)
- [src/dex.hs](src/dex.hs)
- [src/lib/Serialize.hs](src/lib/Serialize.hs)
- [src/lib/TopLevel.hs](src/lib/TopLevel.hs)

</details>



This document describes the caching system in Dex, which improves performance by avoiding redundant computations when compiling and executing Dex code. It covers how the system caches module parsing, dependency resolution, and evaluation results, making compilation faster when working with previously processed modules.

For information about how modules are loaded and evaluated, see [Module Evaluation](#5.1).

## Architecture Overview

The caching system in Dex revolves around the `TopStateEx` data structure, which contains the environment and runtime state of a Dex program. This state is serialized to disk between program runs to avoid recomputing previously evaluated modules.

```mermaid
flowchart TB
    subgraph "Caching System Architecture"
        TopStateEx["TopStateEx
        (Environment & Runtime)"]
        
        Env["Env
        (Bindings, Types, Cache)"]
        
        RuntimeEnv["RuntimeEnv
        (Dynamic Variables)"]
        
        Cache["Cache
        (parsedDeps, moduleEvaluations)"]
        
        CacheFile["Cache File
        (.cache/dex/dex.cache)"]
        
        LoadFn["loadCache()"]
        StoreFn["storeCache()"]
        ClearFn["clearCache()"]
        
        TopStateEx --> Env
        TopStateEx --> RuntimeEnv
        Env --> Cache
        
        LoadFn --> TopStateEx
        TopStateEx --> StoreFn
        StoreFn --> CacheFile
        ClearFn -.- CacheFile
    end
```

Sources: [src/lib/TopLevel.hs:126-128](), [src/lib/TopLevel.hs:725-787]()

## Cache Content and Structure

The cache stores three primary types of data:

1. **Module Dependencies**: The result of parsing a module's dependencies
2. **Module Evaluations**: The result of evaluating a module
3. **Pointer Values**: Snapshots of memory for values containing pointers

```mermaid
flowchart TB
    subgraph "Cache Structure"
        Cache["Cache"]
        
        ParsedDeps["parsedDeps
        Map ModuleSourceName (ContentHash, [ModuleSourceName])"]
        
        ModuleEvals["moduleEvaluations
        Map ModuleSourceName (CacheKey, ModuleName)"]
        
        Cache --> ParsedDeps
        Cache --> ModuleEvals
    end
    
    subgraph "Cache Keys"
        ContentHash["ContentHash
        (Source File Hash)"]
        
        CacheKey["CacheKey
        (ContentHash, [ModuleName])"]
    end
    
    ContentHash --> ParsedDeps
    CacheKey --> ModuleEvals
```

The cache is invalidated automatically when:
- A module's source file changes (detected by a change in its hash)
- Any of a module's direct dependencies change

Sources: [src/lib/TopLevel.hs:374-386](), [src/lib/TopLevel.hs:387-411]()

## Module Caching Mechanism

When a module is requested to be loaded, Dex checks if it's already in the cache before evaluating it:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant ModuleLoader as "ensureModuleLoaded"
    participant Cache as "Cache"
    participant Evaluator as "evalPartiallyParsedUModule"
    
    Client->>ModuleLoader: Load module
    ModuleLoader->>Cache: Check if module is in cache
    alt Module in cache (hash and deps match)
        Cache->>ModuleLoader: Return cached result
        ModuleLoader->>Client: Return module
    else Module not in cache
        ModuleLoader->>Evaluator: Evaluate module
        note over Evaluator: Prints "Compiling [module name]"
        Evaluator->>ModuleLoader: Return evaluated module
        ModuleLoader->>Cache: Store result in cache
        ModuleLoader->>Client: Return module
    end
```

The caching mechanism is implemented in two main functions:
- `parseUModuleDepsCached`: Caches parsed module dependencies
- `evalPartiallyParsedUModuleCached`: Caches evaluated modules

Sources: [src/lib/TopLevel.hs:199-206](), [src/lib/TopLevel.hs:387-411](), [src/lib/TopLevel.hs:374-386]()

## Serialization Process

For caching between program runs, Dex needs to serialize its state to disk:

```mermaid
flowchart TB
    subgraph "Serialization Flow"
        TopStateEx["TopStateEx
        (Env, RuntimeEnv)"]
        
        SerializedEnv["SerializedEnv
        (RecSubst, CustomRules, Cache)"]
        
        BinaryData["Binary Data"]
        
        toSerFn["toSerializedEnv()"]
        encFn["encode()"]
        
        TopStateEx -- "toSerializedEnv" --> SerializedEnv
        SerializedEnv -- "encode" --> BinaryData
    end
    
    subgraph "Pointer Handling"
        PtrLitVal["PtrLitVal
        (Pointer to Memory)"]
        
        PtrSnapshot["PtrSnapshot
        (ByteArray or PtrArray)"]
        
        snapFn["takePtrSnapshot()"]
        
        PtrLitVal -- "takePtrSnapshot" --> PtrSnapshot
    end
    
    TopStateEx --> PtrLitVal
```

The memory management system includes special handling for pointers, which can't be directly serialized:

1. Pointer values are converted to snapshots using `takePtrSnapshot`
2. When loading, snapshots are converted back to pointers with `restorePtrSnapshot`

Sources: [src/lib/TopLevel.hs:738-743](), [src/lib/TopLevel.hs:745-757](), [src/lib/Serialize.hs:31-67]()

## Cache Lifecycle

The cache is managed throughout the Dex execution lifecycle:

```mermaid
flowchart TB
    subgraph "Cache Lifecycle"
        Start["Program Start"]
        LoadCache["Load Cache
        loadCache()"]
        
        UseCache["Use Cache
        ensureModuleLoaded()
        parseUModuleDepsCached()
        evalPartiallyParsedUModuleCached()"]
        
        UpdateCache["Update Cache
        updateTopEnv(ExtendCache...)"]
        
        StoreCache["Store Cache
        storeCache()"]
        
        End["Program End"]
        
        Start --> LoadCache
        LoadCache --> UseCache
        UseCache --> UpdateCache
        UpdateCache --> UseCache
        UpdateCache -- "Program Exit" --> StoreCache
        StoreCache --> End
    end
```

During Dex execution:
1. **Loading**: Cache is loaded at program start using `loadCache`
2. **Using**: Cache is consulted when modules are loaded
3. **Updating**: Cache is updated when new modules are evaluated
4. **Storing**: Cache is persisted at program end using `storeCache`

Sources: [src/dex.hs:47-56](), [src/lib/TopLevel.hs:725-736](), [src/lib/TopLevel.hs:738-743]()

## User Cache Management

Users can manage the cache through:

| Command | Description |
|---------|-------------|
| `dex clean` | Clears the cache by removing the cache file |
| `dex script /dev/null` | Precompiles the prelude and stores it in the cache |

The makefile includes these commands in the build process to ensure a clean environment:

```
build: dexrt-llvm static/index.js
	$(STACK) build $(STACK_FLAGS) --fast
	$(dex) clean             # clear cache
	$(dex) script /dev/null  # precompile the prelude
```

Sources: [src/dex.hs:120-122](), [makefile:156-159]()

## Interaction with Other Systems

```mermaid
flowchart TB
    subgraph "Caching System"
        TopStateEx["TopStateEx"]
        Cache["Cache"]
        Serialization["Serialization"]
    end
    
    subgraph "Module System"
        ModuleLoader["ensureModuleLoaded()"]
        ModuleImporter["importModule()"]
    end
    
    subgraph "Evaluation System"
        Evaluator["evalSourceBlock()"]
        Compiler["compileTopLevelFun()"]
    end
    
    subgraph "Command Line Interface"
        REPL["dex repl"]
        Script["dex script"]
        Clean["dex clean"]
    end
    
    ModuleLoader -- "Uses" --> Cache
    ModuleImporter -- "Uses" --> Cache
    Evaluator -- "Updates" --> Cache
    Compiler -- "Updates" --> Cache
    
    REPL -- "Loads/Stores" --> Cache
    Script -- "Loads/Stores" --> Cache
    Clean -- "Clears" --> Cache
```

Sources: [src/dex.hs:47-69](), [src/lib/TopLevel.hs:190-206](), [src/lib/TopLevel.hs:387-411]()

## Implementation Details

### Cache File Location

The cache is stored in the user's XDG cache directory:

```haskell
getCacheDir :: MonadIO m => m FilePath
getCacheDir = liftIO $ getXdgDirectory XdgCache "dex"

getCachePath :: MonadIO m => m FilePath
getCachePath = liftIO do
  cacheDir <- getCacheDir
  return $ cacheDir </> "dex.cache"
```

Sources: [src/lib/TopLevel.hs:776-782]()

### Pointer Serialization

The `HasPtrs` typeclass enables traversal of pointer values for serialization:

```haskell
class HasPtrs a where
  traversePtrs :: Applicative f => (PtrType -> RawPtr -> f RawPtr) -> a -> f a
```

Pointer snapshots can be:
- `ByteArray`: A raw byte array for scalar types
- `PtrArray`: An array of pointer values for pointer types

Sources: [src/lib/Serialize.hs:28-30](), [src/lib/Serialize.hs:31-40](), [src/lib/Serialize.hs:56-67]()

## Conclusion

The caching system is an integral part of Dex that significantly improves performance by:

1. Avoiding redundant module parsing and evaluation
2. Persisting state between program runs
3. Automatically invalidating cache entries when dependencies change

This system works transparently for users while providing substantial performance benefits, especially during incremental development and when working with large codebases that import common modules.

---

# Page: Error Handling System

# Error Handling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/Err.hs](src/lib/Err.hs)
- [src/lib/Imp.hs](src/lib/Imp.hs)
- [src/lib/Inference.hs](src/lib/Inference.hs)
- [src/lib/PPrint.hs](src/lib/PPrint.hs)
- [src/lib/Simplify.hs](src/lib/Simplify.hs)

</details>



## Purpose and Scope

This document describes Dex's error handling system, which provides mechanisms for detecting, representing, reporting, and recovering from errors throughout the compilation pipeline and runtime. The error handling system is designed to provide precise, context-aware error messages that help users diagnose and fix issues in their Dex programs.

This document focuses on the core error handling mechanisms themselves. For information about specific error detection logic within type inference, see [Type Inference](#2.2).

## Error Type Hierarchy

Dex uses a hierarchical error type system where different kinds of errors are organized into categories based on which compilation phase they originate from.

```mermaid
classDiagram
    class "Err" {
        +SearchFailure String
        +InternalErr String
        +ParseErr ParseErr
        +SyntaxErr SrcId SyntaxErr
        +NameErr SrcId NameErr
        +TypeErr SrcId TypeErr
        +RuntimeErr
        +MiscErr MiscErr
    }
    
    class "ParseErr" {
        +MiscParseErr String
    }
    
    class "SyntaxErr" {
        +MiscSyntaxErr String
        +TopLevelArrowBinder
        +IllegalPattern
        +UnexpectedBinder
        ...
    }
    
    class "NameErr" {
        +MiscNameErr String
        +UnboundVarErr String
        +RepeatedVarErr String
        +NotADataCon String
        ...
    }
    
    class "TypeErr" {
        +MiscTypeErr String
        +TypeMismatch String String
        +ArityErr Int Int
        +CantSynthDict String
        ...
    }
    
    class "MiscErr" {
        +MiscMiscErr String
        +ModuleImportErr String
        +CantFindModuleSource String
    }
    
    "Err" --> "ParseErr"
    "Err" --> "SyntaxErr"
    "Err" --> "NameErr"
    "Err" --> "TypeErr"
    "Err" --> "MiscErr"
```

Sources: [src/lib/Err.hs:62-71](), [src/lib/Err.hs:77-80](), [src/lib/Err.hs:81-100](), [src/lib/Err.hs:102-115](), [src/lib/Err.hs:117-155](), [src/lib/Err.hs:157-162]()

## Core Components

### Error Type and Variants

The central type in the error handling system is `Err`, which serves as the universal error type across the entire Dex codebase. It encapsulates various categories of errors that can occur during different phases of compilation and execution:

| Error Category | Description | Has Source Location | Common Examples |
|----------------|-------------|---------------------|-----------------|
| `SearchFailure` | Used for backtracking in alternatives | No | Failed pattern matches |
| `InternalErr` | Compiler bugs | No | Unexpected conditions |
| `ParseErr` | Lexing and parsing failures | No | Invalid syntax, unexpected tokens |
| `SyntaxErr` | Valid syntax but incorrect structure | Yes | Bad pattern, unexpected constraint |
| `NameErr` | Name resolution issues | Yes | Unbound variable, ambiguous reference |
| `TypeErr` | Type checking failures | Yes | Type mismatch, arity error |
| `RuntimeErr` | Errors during program execution | No | Division by zero |
| `MiscErr` | Miscellaneous errors | No | Module import failures |

Sources: [src/lib/Err.hs:62-71]()

### Source Location Tracking

Errors are associated with source locations to help users pinpoint where issues occur in their code. This is implemented using the `SrcId` type:

```mermaid
classDiagram
    class "SrcId" {
        +SrcId Int
    }
    
    class "HasSrcId" {
        +getSrcId(a): SrcId
    }
    
    class "Err" {
        +getErrSrcId(Err): Maybe SrcId
    }
    
    "HasSrcId" <|.. "Various AST nodes"
    "Err" --> "SrcId": references
```

- `SrcId` is a newtype wrapper around an `Int` that represents a location in the source code
- `rootSrcId` (SrcId 0) is reserved for errors without a specific location
- `HasSrcId` typeclass is implemented by AST nodes that have a source location
- `getErrSrcId` extracts the source ID from an error when available

Sources: [src/lib/Err.hs:39-44](), [src/lib/Err.hs:46-48](), [src/lib/Err.hs:49-58]()

### Error Handling Monads

Dex uses monadic error handling to propagate errors through the compilation pipeline. The core abstractions are:

```mermaid
flowchart TD
    subgraph "Error Handling Monads"
        Except["Except a"] --> |Success case| SuccessValue["Success a"]
        Except --> |Failure case| FailureValue["Failure Err"]
        
        ExceptT["ExceptT m a"] --> |runExceptT| MonadResult["m (Except a)"]
        
        HardFailM["HardFailM"] --> |throwErr| Error[Error with message]
    end
    
    subgraph "Type Classes"
        Fallible["Fallible"] --> |throwErr| ErrValue["Err → m a"]
        Catchable["Catchable"] --> |catchErr| Handler["m a → (Err → m a) → m a"]
    end
    
    HelperFunctions --> throw["throw :: SrcId → e → m a"]
    HelperFunctions --> liftExcept["liftExcept :: Except a → m a"]
    HelperFunctions --> catchErrExcept["catchErrExcept :: m a → m (Except a)"]
```

The key components are:

1. `Except a` - A simple sum type representing either success (`Success a`) or failure (`Failure Err`)
2. `ExceptT m a` - A monad transformer that adds error handling capabilities to an underlying monad `m`
3. `Fallible` - A typeclass for monads that can throw errors
4. `Catchable` - A typeclass for monads that can catch and handle errors
5. `HardFailM` - A monad that fails hard (crashes) when an error is thrown, used for trusted code paths

Sources: [src/lib/Err.hs:317-323](), [src/lib/Err.hs:343-395](), [src/lib/Err.hs:402-435](), [src/lib/Err.hs:441-475]()

### Error Reporting

Errors are converted to human-readable messages via the `PrintableErr` typeclass:

```mermaid
classDiagram
    class "PrintableErr" {
        +printErr(a): String
    }
    
    class "Err" {
        +printErr(Err): String
    }
    
    class "ParseErr" {
        +printErr(ParseErr): String
    }
    
    class "SyntaxErr" {
        +printErr(SyntaxErr): String
    }
    
    class "NameErr" {
        +printErr(NameErr): String
    }
    
    class "TypeErr" {
        +printErr(TypeErr): String
    }
    
    class "MiscErr" {
        +printErr(MiscErr): String
    }
    
    "PrintableErr" <|.. "Err"
    "PrintableErr" <|.. "ParseErr"
    "PrintableErr" <|.. "SyntaxErr"
    "PrintableErr" <|.. "NameErr"
    "PrintableErr" <|.. "TypeErr"
    "PrintableErr" <|.. "MiscErr"
```

- Error messages include context-specific information to help users understand what went wrong
- Type errors often include information about expected vs. actual types
- Name errors provide information about unbound or ambiguous variables

Sources: [src/lib/Err.hs:183-185](), [src/lib/Err.hs:186-196](), [src/lib/Err.hs:198-200](), [src/lib/Err.hs:202-226](), [src/lib/Err.hs:228-245](), [src/lib/Err.hs:247-305](), [src/lib/Err.hs:307-313]()

## Error Flow Through Compilation

The error handling system permeates all phases of compilation, with different error types corresponding to different compilation phases:

```mermaid
flowchart TB
    subgraph "Source"
        Parsing["Parser/Lexer"] --ParseErr--> AbstractSyntax["Abstract Syntax"]
        AbstractSyntax --SyntaxErr--> SourceRename["Source Renaming"]
    end
    
    subgraph "Type Checking"
        SourceRename --NameErr--> InferenceEngine["Type Inference"]
        InferenceEngine --TypeErr--> CoreIR["CoreIR"]
    end
    
    subgraph "IR Transformations"
        CoreIR --Errors--> Simplify["Simplification"]
        Simplify --Errors--> SimpIR["SimpIR"]
        SimpIR --Errors--> Lower["Lowering"]
    end
    
    subgraph "Backend"
        Lower --Errors--> ImpIR["ImpIR"]
        ImpIR --Errors--> LLVM["LLVM IR"]
        LLVM --RuntimeErr--> Execution["Execution"]
    end
    
    Error["Error Handling System"] -.-> Source
    Error -.-> TypeChecking
    Error -.-> IRTransformations
    Error -.-> Backend
```

Sources: [src/lib/Err.hs:62-71]()

### Type Inference Errors

Type inference is one of the most error-prone phases of compilation, with numerous opportunities for users to make mistakes. The `InfererM` monad is used to thread error handling through the inference process:

```mermaid
flowchart TD
    subgraph "InfererM"
        SubstReaderT["SubstReaderT Name"] --> ReaderT1["ReaderT1 InfState"]
        ReaderT1 --> BuilderT["BuilderT CoreIR"]
        BuilderT --> ExceptT["ExceptT"]
        ExceptT --> State["State TypingInfo"]
    end
    
    subgraph "Error Handling"
        TypeInfo["TypingInfo"] --> SrcId["SrcId"]
        SrcId --> TypeInfo["TypeInfo"]
        ExceptT --> throw["throw :: SrcId → TypeErr → InfererM i o a"]
        ExceptT --> emitTypeInfo["emitTypeInfo :: SrcId → TypeInfo → InfererM i o ()"]
    end
    
    subgraph "Common Type Errors"
        TypeMismatch["TypeMismatch expected actual"]
        OccursCheck["OccursCheckFailure var type"]
        ArityErr["ArityErr expected actual"]
        UnificationFailure["UnificationFailure expected actual vars"]
        AmbiguousInferenceVar["AmbiguousInferenceVar var ty desc"]
    end
```

The inference engine collects typing information as it goes, and reports errors with precise source locations and contextual information.

Sources: [src/lib/Inference.hs:147-161](), [src/lib/Inference.hs:354-362](), [src/lib/Inference.hs:578-581]()

### Runtime Error Handling

Runtime errors are handled differently, often using the runtime's exception mechanism. For example, in the Imp IR, errors may be thrown using the `IThrowError` operation:

```mermaid
flowchart LR
    subgraph "Simplify"
        SimplifyHof["simplifyHof"] --> CatchException["CatchException body"]
        CatchException --> exceptToMaybeExpr["exceptToMaybeExpr body"]
        exceptToMaybeExpr --> MaybeType["Maybe type result"]
    end
    
    subgraph "Imp"
        ThrowError["ThrowError resultTy"] --> emitStatement["emitStatement IThrowError"]
        emitStatement --> buildGarbageVal["buildGarbageVal resultTy"]
    end
```

The error handling system provides translation from Dex's exception handling into lower-level constructs, such as converting exceptions to `Maybe` types during the simplification pass.

Sources: [src/lib/Simplify.hs:847-856](), [src/lib/Simplify.hs:1026-1097](), [src/lib/Imp.hs:436-441]()

## Integration with Other Compiler Phases

The error handling system integrates with different parts of the compiler, each with their own specific error handling needs:

### Type Inference Integration

Type inference uses a specialized error handling pattern for variables that can't be inferred:

```mermaid
flowchart TD
    subgraph "Inference Error Handling"
        withFreshUnificationVar["withFreshUnificationVar"] --> AmbiguousInferenceVar["AmbiguousInferenceVar"]
        InfVarDesc["InfVarDesc"] --> ImplicitArgInfVar["ImplicitArgInfVar"]
        InfVarDesc --> AnnotationInfVar["AnnotationInfVar"]
        InfVarDesc --> TypeInstantiationInfVar["TypeInstantiationInfVar"]
        InfVarDesc --> MiscInfVar["MiscInfVar"]
    end
```

The inference engine uses detailed information about inference variables to provide helpful error messages when type inference fails.

Sources: [src/lib/Inference.hs:275-285](), [src/lib/Err.hs:164-170](), [src/lib/Err.hs:297-305]()

### Pattern Matching Errors

The `SearchFailure` error type is used to implement backtracking for alternatives, particularly in pattern matching:

```mermaid
flowchart TD
    subgraph "Alternative Implementation"
        empty["empty = throwErr $ SearchFailure \"\""]
        alt["m1 <|> m2"]
        alt --> catchSearchFailure["catchSearchFailure m1"]
        catchSearchFailure --> m2["Just x or m2"]
    end
```

This pattern allows failed pattern matches or other alternatives to be backtracked automatically, without treating them as hard errors.

Sources: [src/lib/Err.hs:372-378](), [src/lib/Err.hs:423-434](), [src/lib/Err.hs:326-330]()

## Error Reporting System

The error reporting system converts errors into human-readable messages with context:

| Error Type | Example Message |
|------------|----------------|
| `TypeMismatch` | "Expected: T1\nActual: T2" |
| `ArityErr` | "wrong number of positional arguments provided. Expected 3 but got 2" |
| `UnboundVarErr` | "variable not in scope: x" |
| `AmbiguousVarErr` | "ambiguous occurrence: x is defined: [in module A, in module B]" |
| `CantSynthDict` | "can't synthesize a class dictionary for: Ix (n+m)" |

The error messages are designed to help users understand what went wrong and how to fix it, including contextual information specific to each error type.

Sources: [src/lib/Err.hs:247-305]()

## Best Practices for Error Handling

When implementing new compiler phases or features, follow these guidelines for error handling:

1. **Use appropriate error types**: Choose the most specific error type for the situation
2. **Include source locations**: Always associate errors with source locations where possible
3. **Provide contextual information**: Include expected vs. actual values, names of variables, etc.
4. **Use `catchErr` judiciously**: Only catch errors when you can meaningfully recover
5. **Leverage the `Fallible` and `Catchable` typeclasses**: Use them instead of explicit pattern matching on `Except` values

Sources: [src/lib/Err.hs:183-313](), [src/lib/Err.hs:317-323]()

## Available Error Handling Functions

The error handling system provides a rich set of utility functions:

| Function | Type | Purpose |
|----------|------|---------|
| `throw` | `(ToErr e, Fallible m) => SrcId -> e -> m a` | Throw a typed error with source location |
| `throwErr` | `Fallible m => Err -> m a` | Throw a raw error |
| `catchErr` | `Catchable m => m a -> (Err -> m a) -> m a` | Catch and handle errors |
| `catchErrExcept` | `Catchable m => m a -> m (Except a)` | Convert a computation to `Except` |
| `liftExcept` | `Fallible m => Except a -> m a` | Convert `Except` to the monad |
| `assertEq` | `(Fallible m, Show a, Eq a) => a -> a -> String -> m ()` | Assert equality or throw |

These functions provide a convenient API for working with the error handling system throughout the codebase.

Sources: [src/lib/Err.hs:478-480](), [src/lib/Err.hs:324-325](), [src/lib/Err.hs:509-511](), [src/lib/Err.hs:524-528]()

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/dex/__init__.py](python/dex/__init__.py)
- [python/dex/api.py](python/dex/api.py)
- [src/Dex/Foreign/API.hs](src/Dex/Foreign/API.hs)
- [src/Dex/Foreign/Context.hs](src/Dex/Foreign/Context.hs)
- [src/Dex/Foreign/JIT.hs](src/Dex/Foreign/JIT.hs)
- [src/Dex/Foreign/Serialize.hs](src/Dex/Foreign/Serialize.hs)
- [src/lib/ImpToLLVM.hs](src/lib/ImpToLLVM.hs)
- [src/lib/LLVM/Compile.hs](src/lib/LLVM/Compile.hs)
- [src/lib/Runtime.hs](src/lib/Runtime.hs)
- [src/lib/Serialize.hs](src/lib/Serialize.hs)

</details>



The Runtime System in Dex is responsible for executing compiled code, managing memory, and providing interfaces to external environments. This page documents the core components that enable Dex programs to run after they've been compiled through the [Compiler Pipeline](#2) and lowered to executable code.

For information about memory management specifically, including Dex's pointer handling system, see [Memory Management](#7.1).

## Architecture Overview

The Dex Runtime System bridges the gap between compiled Dex code and the underlying execution environment, facilitating native code execution, memory management, and foreign function interfacing.

```mermaid
flowchart TB
    subgraph "Dex Runtime System"
        direction TB
        MemoryMgmt["Memory Management"]
        FunctionExec["Function Execution"]
        FFI["Foreign Function Interface"]
        LLVMInteg["LLVM Integration"]
    end
    
    subgraph "Memory Components" 
        Allocation["Memory Allocation"]
        PtrHandling["Pointer Handling"]
        Serialization["Value Serialization"]
    end
    
    subgraph "Execution Components"
        CallConv["Calling Conventions"]
        NativeExec["Native Execution"]
        GPUExec["GPU Execution"]
    end
    
    subgraph "External Interfaces"
        PythonAPI["Python API"]
        Context["Context System"]
    end
    
    MemoryMgmt --> Allocation
    MemoryMgmt --> PtrHandling
    MemoryMgmt --> Serialization
    
    FunctionExec --> CallConv
    FunctionExec --> NativeExec
    FunctionExec --> GPUExec
    
    FFI --> PythonAPI
    FFI --> Context
    
    LLVMInteg --> CompileSystem["LLVM Compilation"]
    LLVMInteg --> RuntimeLib["Runtime Library"]
```

Sources: [src/lib/Runtime.hs](), [src/Dex/Foreign/Context.hs](), [src/lib/ImpToLLVM.hs]()

## Memory Management

The runtime system manages memory allocation, deallocation, and tracking of resources across both CPU and GPU devices.

### Memory Allocation

Dex provides functions for allocation and deallocation on different memory devices:

```mermaid
flowchart LR
    subgraph "Memory Operations"
        direction TB
        Alloc["dexMalloc (CPU)"]
        GPUAlloc["cuMemAlloc (GPU)"]
        Free["free_cpu"]
        GPUFree["free_gpu"]
    end
    
    Alloc --> Free
    GPUAlloc --> GPUFree
```

Memory operations implemented in the runtime are exposed to the Dex language through ImpIR instructions that get compiled to appropriate LLVM code:

| Operation | CPU Implementation | GPU Implementation |
|-----------|-------------------|-------------------|
| Allocation | `dexMalloc` | `cuMemAlloc` |
| Deallocation | `free_cpu` | `free_gpu` |
| Copy | `memcpy` | `cuMemcpyDToH`/`cuMemcpyHToD` |
| Zero | `memset` | (via CPU copy) |

Sources: [src/lib/Runtime.hs:125-133](), [src/lib/ImpToLLVM.hs:362-396]()

### Value Serialization

The runtime provides functions for serializing and deserializing Dex values between memory representations:

```mermaid
flowchart LR
    subgraph "Value Serialization"
        direction TB
        Load["loadLitVal"]
        Store["storeLitVal"]
        Snapshot["takePtrSnapshot"]
        Restore["restorePtrSnapshot"]
    end
    
    LitVal["Dex LitVal"] --> Store
    Store --> Memory["Native Memory"]
    Memory --> Load
    Load --> LitVal
    
    Memory --> Snapshot
    Snapshot --> PtrSnapshot["PtrSnapshot"]
    PtrSnapshot --> Restore
    Restore --> Memory
```

The `loadLitVal` and `storeLitVal` functions convert between Dex literals and their native memory representations, supporting all scalar types and pointers.

Sources: [src/lib/Runtime.hs:88-124](), [src/lib/Serialize.hs:7-87]()

## Function Execution

Dex compiles functions to native code via LLVM and provides mechanisms to execute these functions with different calling conventions.

### Entry Function Calling

The `callEntryFun` function is the primary interface for executing compiled Dex functions:

```mermaid
flowchart TB
    subgraph "Function Execution Flow"
        direction TB
        Args["Dex Arguments"]
        Allocate["allocaCells"]
        Store["storeLitVals"]
        Call["callFunPtr"]
        Load["loadLitVals"]
        Result["Dex Results"]
        
        Args --> Allocate
        Allocate --> Store
        Store --> Call
        Call --> Load
        Load --> Result
    end
```

When executing a compiled function:
1. Memory is allocated for arguments and results
2. Arguments are serialized into the allocated memory
3. The native function pointer is called
4. Results are deserialized from memory
5. Error status is checked and propagated

Sources: [src/lib/Runtime.hs:59-76]()

### Calling Conventions

Dex supports multiple calling conventions to interface with different execution environments:

| Calling Convention | Purpose | Description |
|--------------------|---------|-------------|
| `StandardCC` | Default | Standard function call |
| `XLACC` | XLA integration | Used with TensorFlow's accelerated linear algebra |
| `EntryFunCC` | External entry points | Used for functions called from FFI |
| `CUDAKernelLaunch` | GPU execution | Used for launching CUDA kernels |
| `MCThreadLaunch` | Multi-threading | Used for CPU parallel execution |
| `FFICC` | External function calls | Used to call functions in other languages |

These calling conventions determine how arguments are passed, how results are returned, and what execution environment is targeted.

Sources: [src/lib/ImpToLLVM.hs:189-297]()

### GPU Execution

For GPU execution, the runtime system:

```mermaid
flowchart TB
    subgraph "GPU Execution Pipeline"
        direction TB
        Compile["impKernelToLLVMGPU"]
        PTX["PTX Code"]
        Load["Load CUDA Module"]
        Launch["Launch Kernel"]
        
        Compile --> PTX
        PTX --> Load
        Load --> Launch
    end
    
    subgraph "Memory Transfers"
        direction LR
        CPUtoGPU["cuMemcpyHToD"]
        GPUtoCPU["cuMemcpyDToH"]
    end
    
    Launch --> Results["Execution Results"]
    CPUtoGPU --> Launch
    Launch --> GPUtoCPU
```

The runtime handles compilation of Dex functions to CUDA PTX code, loading of kernels, GPU memory management, and synchronization between CPU and GPU memory.

Sources: [src/lib/ImpToLLVM.hs:212-270](), [src/lib/ImpToLLVM.hs:386-390]()

## Foreign Function Interface

The Foreign Function Interface (FFI) allows Dex to interact with code written in other languages, particularly C and Python.

### Context System

The Dex FFI uses a `Context` abstraction to encapsulate all state needed for external code execution:

```mermaid
flowchart TB
    subgraph "Context Structure"
        direction TB
        Context["Context"]
        EvalConfig["EvalConfig"]
        TopStateEx["TopStateEx (MVar)"]
        NativeFunctionTable["NativeFunctionTable (MVar)"]
        
        Context --> EvalConfig
        Context --> TopStateEx
        Context --> NativeFunctionTable
    end
    
    subgraph "Context Operations"
        Create["dexCreateContext"]
        Destroy["dexDestroyContext"]
        Fork["dexForkContext"]
        Eval["dexEval"]
        
        Create --> Context
        Context --> Destroy
        Context --> Fork
        Context --> Eval
    end
```

The `Context` manages:
- Evaluation configuration (backend, optimization level)
- Environment state (via TopStateEx MVar)
- Native function table for tracking compiled functions

This system allows foreign code to create Dex environments, evaluate expressions, and manage compiled functions.

Sources: [src/Dex/Foreign/Context.hs:48-66](), [src/Dex/Foreign/Context.hs:58-87]()

### Python Integration

Dex provides Python bindings through a combination of a C API and Python wrapper code:

```mermaid
flowchart TB
    subgraph "Python Classes"
        PyModule["dex.Module"]
        PyAtom["dex.Atom"]
        PyNativeFunction["dex.NativeFunction"]
    end
    
    subgraph "C API Functions"
        CreateContext["dexCreateContext"]
        Eval["dexEval"]
        Compile["dexCompile"]
        Lookup["dexLookup"]
    end
    
    PyModule --> CreateContext
    PyModule --> Eval
    PyAtom --> Lookup
    PyNativeFunction --> Compile
```

The Python integration allows Python code to:
- Create and manage Dex modules
- Evaluate Dex expressions
- Compile and call Dex functions
- Convert between Python and Dex types

Sources: [python/dex/__init__.py:20-146](), [python/dex/api.py:13-117]()

## LLVM Integration

Dex uses LLVM for native code generation, optimization, and execution.

### Compilation Pipeline

The LLVM compilation pipeline transforms LLVM IR to optimized native code:

```mermaid
flowchart TB
    subgraph "LLVM Compilation Pipeline"
        direction TB
        LLVMIR["LLVM IR"]
        LinkDexrt["linkDexrt"]
        Internalize["internalize"]
        Verify["verify"]
        Optimize["runDefaultPasses"]
        GenCode["moduleObject"]
        
        LLVMIR --> LinkDexrt
        LinkDexrt --> Internalize
        Internalize --> Verify
        Verify --> Optimize
        Optimize --> GenCode
    end
    
    subgraph "Optimization Levels"
        OptALittle["OptALittle (-O1)"]
        OptAggressively["OptAggressively (-O3)"]
    end
    
    Optimize --> OptALittle
    Optimize --> OptAggressively
```

The pipeline includes:
1. Linking with runtime library (dexrt.bc)
2. Internalizing functions (except exports)
3. Verifying the correctness of the IR
4. Running optimization passes
5. Generating native machine code

The optimization level can be configured as either `OptALittle` (O1) or `OptAggressively` (O3 with vectorization).

Sources: [src/lib/LLVM/Compile.hs:43-52](), [src/lib/LLVM/Compile.hs:93-113]()

### Runtime Library

Dex links compiled functions with a runtime library (`dexrt.bc`) that provides essential functions:

- Memory allocation and management
- Error handling and reporting
- Thread-local storage
- Foreign function interface utilities

The runtime library is linked with each compiled function to provide necessary runtime services.

Sources: [src/lib/LLVM/Compile.hs:120-148]()

## Thread-Local Storage

The runtime system uses thread-local storage (TLS) for implementing dynamically scoped variables:

```mermaid
flowchart LR
    subgraph "Thread-Local Storage"
        CreateKey["createTLSKey"]
        PThreadKey["PThreadKey"]
        SetSpecific["pthread_setspecific"]
        GetSpecific["pthread_getspecific"]
        
        CreateKey --> PThreadKey
        PThreadKey --> SetSpecific
        PThreadKey --> GetSpecific
    end
```

TLS is used to implement features like output stream redirection, where the file descriptor for the current output stream is stored in thread-local storage and accessed by output functions.

Sources: [src/lib/Runtime.hs:189-195]()

## Error Handling

The runtime propagates errors through exit codes and specialized error reporting functions:

- Function execution returns a `DexExitCode`
- Non-zero exit codes trigger error propagation
- FFI functions set error messages retrievable via `dexGetError`
- Python integration converts errors to Python exceptions

This mechanism ensures that errors are properly reported and propagated across language boundaries.

Sources: [src/lib/Runtime.hs:71-76](), [python/dex/api.py:116-117]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/Serialize.hs](src/lib/Serialize.hs)

</details>



This document describes Dex's memory management system, which handles native memory allocation, pointer manipulation, and memory state preservation through snapshots. For information about the Foreign Function Interface that leverages this memory management system, see [Foreign Function Interface](#7.2).

## Overview

Dex's memory management system provides mechanisms for handling native memory in a safe and efficient manner. The system supports:

1. Memory allocation and pointer management
2. Taking snapshots of memory for later restoration
3. Traversing and manipulating structures containing pointers
4. Serialization and deserialization of memory structures

```mermaid
flowchart TB
    subgraph "Memory Management System"
        HasPtrs["HasPtrs Typeclass"]
        PtrSnapshot["Pointer Snapshots"]
        MemoryAlloc["Memory Allocation"]
        Serialization["Serialization"]
        
        HasPtrs --> PtrSnapshot
        HasPtrs --> Serialization
        MemoryAlloc --> PtrSnapshot
        MemoryAlloc --> Serialization
    end
    
    subgraph "Memory Types"
        CPUMem["CPU Memory"]
        GPUMem["GPU Memory (Limited Support)"]
        ByteArray["ByteArray (Raw Memory)"]
        PtrArray["PtrArray (Pointers to Other Objects)"]
        
        CPUMem --- ByteArray
        CPUMem --- PtrArray
        GPUMem -.- ByteArray
        GPUMem -.- PtrArray
    end
    
    subgraph "External Interfaces"
        FFI["Foreign Function Interface"]
        Runtime["Runtime System"]
    end
    
    MemoryAlloc --> CPUMem
    MemoryAlloc --> GPUMem
    HasPtrs --> FFI
    PtrSnapshot --> Runtime
```

Sources: [src/lib/Serialize.hs:7-39]()

## Core Abstractions

### The HasPtrs Typeclass

The `HasPtrs` typeclass is the foundation of Dex's memory management system. It provides an abstraction for types that contain pointers, allowing for traversal and manipulation of those pointers.

```haskell
class HasPtrs a where
  traversePtrs :: Applicative f => (PtrType -> RawPtr -> f RawPtr) -> a -> f a
```

This typeclass defines a single method `traversePtrs` that enables traversing and potentially modifying all pointers within a data structure in a generic way.

Sources: [src/lib/Serialize.hs:28-29]()

### Pointer Types and Representations

Dex uses several types to represent pointers and pointer data:

1. `RawPtr`: A type alias for `Ptr ()`, representing a raw pointer in memory
2. `PtrLitVal`: Can be one of:
   - `NullPtr`: Null pointer
   - `PtrLitVal`: Actual pointer to memory
   - `PtrSnapshot`: A snapshot of memory

3. Memory storage formats:
   - `ByteArray`: Raw byte storage for primitive types
   - `PtrArray`: Storage for arrays of pointers

```mermaid
classDiagram
    class PtrLitVal {
        NullPtr
        PtrLitVal RawPtr
        PtrSnapshot PtrSnapshotData
    }
    
    class PtrSnapshotData {
        ByteArray ByteString
        PtrArray [PtrLitVal]
    }
    
    class PtrType {
        (DeviceType, BaseType)
    }
    
    class DeviceType {
        CPU
        GPU
    }
    
    class BaseType {
        PtrType Type
        Other type...
    }
    
    PtrLitVal --> PtrSnapshotData
    PtrType --> DeviceType
    PtrType --> BaseType
```

Sources: [src/lib/Serialize.hs:25-27]()

## Memory Snapshots

Dex provides functionality to create snapshots of memory and restore them later. This is particularly useful for saving and restoring computational state.

### Taking Snapshots

The `takePtrSnapshot` function recursively traverses pointer structures and creates an immutable snapshot:

```haskell
takePtrSnapshot :: PtrType -> PtrLitVal -> IO PtrLitVal
```

It handles different cases:
- Null pointers remain null
- CPU pointers with primitive data are stored as byte arrays
- CPU pointers to other pointers are recursively snapshotted
- GPU memory snapshots are not yet implemented

Sources: [src/lib/Serialize.hs:31-40]()

### Restoring Snapshots

The `restorePtrSnapshot` function recreates the original memory structure from a snapshot:

```haskell
restorePtrSnapshot :: PtrLitVal -> IO PtrLitVal
```

This function allocates new memory and populates it with the data from the snapshot.

Sources: [src/lib/Serialize.hs:56-68]()

### Snapshot Workflow

The snapshot system provides a way to preserve memory state that can be restored later.

```mermaid
flowchart LR
    subgraph "Taking Snapshot"
        direction TB
        Original["Original Memory Structure"]
        TakeSnapshot["takePtrSnapshot"]
        Snapshot["Memory Snapshot"]
        
        Original --> TakeSnapshot
        TakeSnapshot --> Snapshot
    end
    
    subgraph "Restoring Snapshot"
        direction TB
        StoredSnapshot["Memory Snapshot"]
        RestoreSnapshot["restorePtrSnapshot"]
        Restored["Restored Memory Structure"]
        
        StoredSnapshot --> RestoreSnapshot
        RestoreSnapshot --> Restored
    end
    
    Snapshot --> StoredSnapshot
```

Sources: [src/lib/Serialize.hs:31-68]()

## Memory Loading and Storage

### Loading Memory Content

Dex provides two key functions for reading memory contents:

1. `loadPtrBytes`: Loads raw bytes from memory
   ```haskell
   loadPtrBytes :: RawPtr -> IO BS.ByteString
   ```

2. `loadPtrPtrs`: Loads pointers from memory
   ```haskell
   loadPtrPtrs :: RawPtr -> IO [PtrLitVal]
   ```

Sources: [src/lib/Serialize.hs:42-54]()

### Storing Memory Content

Corresponding to the loading functions, Dex provides functions to store content to memory:

1. `storePtrBytes`: Allocates memory and stores bytes
   ```haskell
   storePtrBytes :: BS.ByteString -> IO RawPtr
   ```

2. `storePtrPtrs`: Allocates memory and stores pointers
   ```haskell
   storePtrPtrs :: [RawPtr] -> IO RawPtr
   ```

Sources: [src/lib/Serialize.hs:70-83]()

## Memory Allocation

Dex uses foreign functions to interact with the underlying memory system:

```haskell
foreign import ccall "malloc_dex"          dexMalloc    :: Int64  -> IO (Ptr ())
foreign import ccall "dex_allocation_size" dexAllocSize :: Ptr () -> IO Int64
```

- `dexMalloc`: Allocates memory of the specified size
- `dexAllocSize`: Returns the size of an allocated memory block

These functions provide the foundation for the memory management system, allowing for allocation of memory blocks that can be manipulated by the higher-level functions.

```mermaid
flowchart TB
    subgraph "Memory Allocation Flow"
        Request["Memory Request"]
        DexMalloc["dexMalloc"]
        RawMemory["Raw Memory Pointer"]
        HighLevel["High-Level Data Structure"]
        
        Request --> DexMalloc
        DexMalloc --> RawMemory
        RawMemory --> HighLevel
    end
    
    subgraph "Memory Size Checking"
        Pointer["Memory Pointer"]
        DexAllocSize["dexAllocSize"]
        Size["Memory Size"]
        
        Pointer --> DexAllocSize
        DexAllocSize --> Size
    end
```

Sources: [src/lib/Serialize.hs:22-23]()

## CPU vs GPU Memory

Dex's memory management system recognizes a distinction between CPU and GPU memory, though the current implementation has limitations:

1. CPU memory is fully supported with functions for taking snapshots, loading/storing bytes, and loading/storing pointers.

2. GPU memory has limited support, as indicated by this error message in `takePtrSnapshot`:
   ```haskell
   takePtrSnapshot (GPU, _) _ = error "Snapshots of GPU memory not implemented"
   ```

This distinction is important for computational workloads that may run on different devices, and the memory management system is designed to accommodate both types, even though GPU support is currently incomplete.

Sources: [src/lib/Serialize.hs:38]()

## Integration with Serialization

The memory management system integrates with serialization through the `Store` typeclass:

```haskell
instance Store a => Store (WithSnapshot a)
```

This allows snapshots containing arbitrary serializable data to be serialized and deserialized, enabling the saving and loading of memory states to persistent storage.

Sources: [src/lib/Serialize.hs:87]()

## Best Practices

When working with Dex's memory management system:

1. Use the `HasPtrs` typeclass for types that contain pointers to ensure proper traversal and memory management.

2. Use pointer snapshots to preserve memory state that needs to be restored later.

3. Be aware of the CPU/GPU memory distinction when working with accelerators.

4. Remember that memory management is generally handled automatically by the Dex runtime, but understanding the underlying mechanisms can help with performance optimization and debugging.

---

# Page: Foreign Function Interface

# Foreign Function Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/dex/__init__.py](python/dex/__init__.py)
- [python/dex/api.py](python/dex/api.py)
- [python/dex/interop/jax/__init__.py](python/dex/interop/jax/__init__.py)
- [python/dex/interop/jax/apply.py](python/dex/interop/jax/apply.py)
- [python/dex/interop/jax/jax2dex.py](python/dex/interop/jax/jax2dex.py)
- [python/dex/interop/jax/jaxpr_json.py](python/dex/interop/jax/jaxpr_json.py)
- [python/dex/native_function.py](python/dex/native_function.py)
- [python/tests/api_test.py](python/tests/api_test.py)
- [python/tests/jax_test.py](python/tests/jax_test.py)
- [python/tests/jaxpr_json_test.py](python/tests/jaxpr_json_test.py)
- [python/tests/jit_test.py](python/tests/jit_test.py)
- [src/Dex/Foreign/API.hs](src/Dex/Foreign/API.hs)
- [src/Dex/Foreign/Context.hs](src/Dex/Foreign/Context.hs)
- [src/Dex/Foreign/JAX.hs](src/Dex/Foreign/JAX.hs)
- [src/Dex/Foreign/JIT.hs](src/Dex/Foreign/JIT.hs)
- [src/Dex/Foreign/Serialize.hs](src/Dex/Foreign/Serialize.hs)
- [src/Dex/Foreign/Util.hs](src/Dex/Foreign/Util.hs)
- [src/lib/JAX/Concrete.hs](src/lib/JAX/Concrete.hs)
- [src/lib/JAX/Rename.hs](src/lib/JAX/Rename.hs)
- [src/lib/JAX/ToSimp.hs](src/lib/JAX/ToSimp.hs)
- [tests/unit/JaxADTSpec.hs](tests/unit/JaxADTSpec.hs)

</details>



## Purpose and Scope

This document describes Dex's Foreign Function Interface (FFI), which enables interaction between Dex and other programming languages. The primary focus is on the Python interface and the specific integration with JAX (a Python library for machine learning and numerical computing). The FFI allows users to:

1. Call Dex functions from Python
2. Convert between Dex and Python/C data types
3. Integrate Dex functions with JAX's transformation system
4. Compile Dex functions to native code for efficient execution

For information about the runtime memory management system that enables these foreign interfaces, see [Memory Management](#7.1).

Sources: [src/Dex/Foreign/Context.hs:1-162](), [python/dex/interop/jax/apply.py:1-26]()

## Architecture Overview

### High-Level FFI Architecture

```mermaid
flowchart TB
    subgraph "Host Languages"
        Python["Python Interface"]
        JAX["JAX Integration"]
        OtherLangs["Other Languages"]
    end

    subgraph "Dex FFI System"
        direction LR
        Context["Context Management
        (Context.hs)"]
        JIT["JIT Compilation
        (JIT.hs)"]
        Serialize["Serialization
        (Serialize.hs)"]
        NativeFunc["Native Function
        (native_function.py)"]
    end

    subgraph "Dex Core"
        TopLevel["TopLevel System"]
        Core["Core IR"]
        Runtime["Runtime"]
    end

    Python --> Context
    JAX --> Context
    JAX --> NativeFunc
    OtherLangs --> Context
    
    Context --> TopLevel
    JIT --> Runtime
    Serialize --> Core
    NativeFunc --> JIT

    classDef main fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class "Dex FFI System" main;
```

Sources: [src/Dex/Foreign/API.hs:1-47](), [src/Dex/Foreign/Context.hs:1-162](), [src/Dex/Foreign/JIT.hs:1-64]()

### Core Components

The FFI system consists of several key components:

1. **Context Management**: Manages execution contexts and environments for Dex code
2. **JIT Compilation**: Compiles Dex functions to native code for efficient execution
3. **Serialization**: Converts between Dex values and foreign representations
4. **Python Bindings**: Provides Python classes for interacting with Dex
5. **JAX Integration**: Enables bidirectional interoperation between Dex and JAX

```mermaid
classDiagram
    class Context {
        EvalConfig config
        MVar TopStateEx env
        MVar NativeFunctionTable functionTable
        +dexCreateContext()
        +dexDestroyContext()
        +dexForkContext()
        +dexEval()
        +dexLookup()
    }
    
    class AtomEx {
        Atom CoreIR n
    }
    
    class NativeFunction {
        FunPtr()
        CallingConvention
        argument_signature
        result_signature
        +compile()
        +call()
    }
    
    class Module {
        Context _as_parameter_
        +eval()
        +copy()
    }
    
    class Atom {
        HsAtomPtr _as_parameter_
        Module module
        String name
        +compile()
    }
    
    Module --> Context : contains
    Atom --> AtomEx : wraps
    NativeFunction --> Context : references
```

Sources: [src/Dex/Foreign/Context.hs:48-56](), [python/dex/__init__.py:20-145](), [python/dex/native_function.py:143-223]()

## Context Management

The `Context` type is the core of the FFI system, managing the execution environment for Dex code.

```mermaid
flowchart LR
    subgraph "Context"
        direction TB
        Config["EvalConfig"]
        EnvMVar["MVar TopStateEx"]
        FunTableMVar["MVar NativeFunctionTable"]
    end
    
    dexCreateContext["dexCreateContext()"] --> Context
    dexForkContext["dexForkContext()"] --> Context
    Context --> dexDestroyContext["dexDestroyContext()"]
    
    dexEval["dexEval()"] --> EnvMVar
    dexLookup["dexLookup()"] --> EnvMVar
    dexInsert["dexInsert()"] --> EnvMVar
    
    dexCompile["dexCompile()"] --> FunTableMVar
    dexUnload["dexUnload()"] --> FunTableMVar
```

### Key Functions

- **dexCreateContext**: Creates a new context with a default configuration and loads the prelude
- **dexDestroyContext**: Frees a context
- **dexForkContext**: Creates a copy of a context (for independent environments)
- **dexEval**: Evaluates Dex source code within a context
- **dexLookup**: Looks up a name in a context
- **dexInsert**: Binds a name to a value in a context
- **runTopperMFromContext**: Runs a `TopperM` monad within a context

Sources: [src/Dex/Foreign/Context.hs:58-87](), [src/Dex/Foreign/Context.hs:90-101](), [src/Dex/Foreign/Context.hs:102-120]()

## Python Interface

The Python interface consists of several classes that wrap Dex concepts:

| Python Class | Description | Key Methods |
|--------------|-------------|-------------|
| `Module` | Represents a Dex context/module | `eval()`, `copy()` |
| `Atom` | Represents a Dex value | `compile()`, `__int__()`, `__float__()` |
| `NativeFunction` | Represents a compiled Dex function | `__call__()` |

### Module Class

The `Module` class wraps a Dex context and provides methods to evaluate expressions and access named values:

```python
module = dex.Module("x = 2.5")  # Create a new module
result = module.eval("x + 1.0")  # Evaluate an expression
value = module.x  # Access a named value
```

### Atom Class

The `Atom` class wraps a Dex value and provides methods to convert it to Python types:

```python
atom = dex.eval("2.5")  # Get a Dex atom
float_value = float(atom)  # Convert to Python float
compiled = atom.compile()  # Compile to a native function
```

### NativeFunction Class

The `NativeFunction` class wraps a compiled Dex function and allows it to be called from Python:

```python
func = dex.eval("\\x:Float. x + 1.0").compile()  # Compile a function
result = func(2.5)  # Call the function
```

Sources: [python/dex/__init__.py:20-68](), [python/dex/__init__.py:76-145](), [python/dex/native_function.py:143-223]()

## Type Conversion

The FFI system automatically converts between Dex and Python/C types:

| Dex Type | Python/C Type |
|----------|---------------|
| Float32 | np.float32, ctypes.c_float |
| Float64 | np.float64, ctypes.c_double |
| Int32 | np.int32, ctypes.c_int32 |
| Int64 | np.int64, ctypes.c_int64 |
| Word32 | np.uint32, ctypes.c_uint32 |
| Word64 | np.uint64, ctypes.c_uint64 |
| (Fin n)=>T | np.ndarray with shape (n,) and dtype matching T |

### Array Handling

For array types, the FFI system supports:

- Static shapes: `(Fin 10)=>Float` maps to a numpy array of shape (10,)
- Dynamic shapes: `(Fin n)=>Float` maps to a numpy array of any shape (the value of `n` is determined at runtime)
- Multi-dimensional arrays: `(Fin n)=>(Fin m)=>Float` maps to a numpy array of shape (n, m)

Sources: [python/dex/native_function.py:22-131](), [src/Dex/Foreign/Serialize.hs:37-101]()

## JAX Integration

Dex's JAX integration enables bidirectional interoperation between Dex and JAX:

```mermaid
flowchart LR
    subgraph "JAX to Dex"
        direction TB
        JAXFunc["JAX Function"] --> Jaxpr["Jaxpr"]
        Jaxpr --> DexExpr["Dex Expression"]
        DexExpr --> DexFunc["Dex Function"]
    end
    
    subgraph "Dex to JAX"
        direction TB
        DexAtom["Dex Atom"] --> Primitive["JAX Primitive"]
        Primitive --> JAXTransform["JAX Transformations"]
    end
    
    dexjit["dexjit()"] --> "JAX to Dex"
    primitive["primitive()"] --> "Dex to JAX"
    
    JAXTransform --> |"jit, vmap, grad, jvp"| Execution["Execution"]
```

### primitive Function

The `primitive` function wraps a Dex function as a JAX primitive, allowing it to be used in JAX computations:

```python
import dex
import jax
from dex.interop.jax import primitive

dex_func = dex.eval(r'\x:Float. x * x')
jax_func = primitive(dex_func)

# Use with JAX transformations
jitted = jax.jit(jax_func)
grad = jax.grad(jax_func)
vmapped = jax.vmap(jax_func)
```

### JAX Transformation Support

The integration supports JAX transformations:

| JAX Transformation | Implementation |
|-------------------|----------------|
| jit | Compiles the Dex function for efficient execution |
| vmap | Vectorizes the Dex function across a batch dimension |
| grad | Computes gradients using automatic differentiation |
| jvp | Computes Jacobian-vector products |

### dexjit Function

The `dexjit` function compiles a JAX function to Dex (experimental):

```python
from dex.interop.jax import dexjit

@dexjit
def func(x):
    return x * x + 2.0
```

Sources: [python/dex/interop/jax/apply.py:22-228](), [python/dex/interop/jax/jax2dex.py:1-145](), [python/tests/jax_test.py:1-374]()

## Serialization and JIT Compilation

### Serialization

The serialization system converts between Dex values and C representations:

```mermaid
flowchart TB
    DexAtom["Dex Atom (CoreIR)"]
    CAtom["C Atom (CAtom)"]
    
    DexAtom --> |"dexToCAtom"| CAtom
    CAtom --> |"dexFromCAtom"| DexAtom
    
    DexAtom --> |"dexPrint"| String["String Representation"]
```

### JIT Compilation

The JIT compilation system compiles Dex functions to native code:

```mermaid
flowchart LR
    DexAtom["Dex Atom"] --> |"dexCompile"| NativeFunc["Native Function"]
    NativeFunc --> |"dexUnload"| Unloaded["Unloaded"]
    
    NativeFunc --> |"call"| Result["Execution Result"]
    
    dexGetFunctionSignature["dexGetFunctionSignature"] --> NativeFunc
```

#### Calling Conventions

The FFI supports two calling conventions:

1. **FlatCC**: A flat calling convention where arguments are passed directly
2. **XLACC**: A calling convention designed for XLA integration, where arguments are passed as pointers

Sources: [src/Dex/Foreign/JIT.hs:35-63](), [src/Dex/Foreign/Serialize.hs:30-101](), [python/dex/native_function.py:143-223]()

## Advanced Feature: Jaxpr Compilation

Dex can directly compile JAX's internal Jaxpr representation to native code:

```mermaid
flowchart TB
    Jaxpr["JAX Jaxpr"] --> |"JSON Serialization"| JSON["JSON String"]
    JSON --> |"dexCompileJaxpr"| NativeFunc["Native Function"]
    
    subgraph "Jaxpr Compilation Pipeline"
        direction TB
        JaxprDecode["JSON Decode"] --> JaxprRename["Rename Variables"]
        JaxprRename --> JaxprSimplify["Simplify to SimpIR"]
        JaxprSimplify --> JaxprCompile["Compile"]
    end
    
    JSON --> JaxprDecode
    JaxprCompile --> NativeFunc
```

This feature enables direct compilation of JAX functions without going through the JAX-to-Dex translation process, potentially offering better performance and compatibility.

Sources: [src/Dex/Foreign/JAX.hs:1-46](), [src/lib/JAX/Concrete.hs:1-306](), [python/tests/jaxpr_json_test.py:1-76]()

## Usage Examples

### Basic Python Interface

```python
import dex

# Create a module with a function
module = dex.Module("""
def add(x:Float, y:Float) -> Float = x + y
""")

# Compile and call the function
add_func = module.add.compile()
result = add_func(2.5, 3.5)  # Returns 6.0
```

### JAX Integration

```python
import dex
import jax
import jax.numpy as jnp
from dex.interop.jax import primitive

# Create a Dex function and expose it to JAX
dex_func = dex.eval(r'\x:((Fin 10)=>Float). for i. x[i] * x[i]')
jax_func = primitive(dex_func)

# Apply JAX transformations
x = jnp.arange(10, dtype=jnp.float32)
result = jax.jit(jax_func)(x)  # Compiled execution
grad = jax.grad(lambda x: jnp.sum(jax_func(x)))(x)  # Gradient
batched = jax.vmap(jax_func)(jnp.ones((5, 10), dtype=jnp.float32))  # Vectorized
```

Sources: [python/tests/jax_test.py:20-288](), [python/tests/jit_test.py:18-96]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dex.cabal](dex.cabal)
- [makefile](makefile)
- [src/dex.hs](src/dex.hs)
- [src/lib/Actor.hs](src/lib/Actor.hs)
- [src/lib/IncState.hs](src/lib/IncState.hs)
- [src/lib/Live/Eval.hs](src/lib/Live/Eval.hs)
- [src/lib/Live/Web.hs](src/lib/Live/Web.hs)
- [src/lib/RenderHtml.hs](src/lib/RenderHtml.hs)
- [src/lib/SourceIdTraversal.hs](src/lib/SourceIdTraversal.hs)
- [src/lib/TopLevel.hs](src/lib/TopLevel.hs)
- [static/dynamic.html](static/dynamic.html)
- [static/index.ts](static/index.ts)
- [static/style.css](static/style.css)

</details>



## Purpose and Scope

This document describes the development tools available in Dex for interacting with the language system. These tools provide different interfaces and workflows for developing Dex code, including command-line interactions, script execution, browser-based development, and documentation generation. For information about the language itself, see the other wiki pages covering the compiler pipeline, intermediate representations, and standard library.

## Overview

Dex provides four main development interfaces:

1. **REPL Mode**: Interactive command-line interface for exploring Dex expressions
2. **Script Mode**: Execute Dex script files (.dx) as complete programs
3. **Web Mode**: Browser-based interactive development environment with live code updates
4. **HTML Generation**: Create static HTML documentation from Dex source files

These tools share the same core evaluation infrastructure but provide different user experiences suited to various development workflows.

```mermaid
flowchart TB
    subgraph "User Interfaces"
        CLI["Command Line Interface (dex)"]
        CLI --> REPL["REPL Mode"]
        CLI --> Script["Script Mode"]
        CLI --> Web["Web Interface"]
        CLI --> HTML["HTML Generation"]
    end
    
    subgraph "Core Infrastructure"
        TopLevel["TopLevel.hs
        Evaluation Engine"]
        
        REPL --> TopLevel
        Script --> TopLevel
        Web --> TopLevel
        HTML --> TopLevel
    end
    
    subgraph "Rendering"
        RenderHtml["RenderHtml.hs"]
        HTML --> RenderHtml
        Web --> RenderHtml
    end
    
    subgraph "Live Environment"
        LiveEval["Live/Eval.hs"]
        IncState["IncState.hs"]
        Actor["Actor.hs"]
        
        Web --> LiveEval
        LiveEval --> TopLevel
        LiveEval --> IncState
        LiveEval --> Actor
    end
```

Sources: [src/dex.hs:42-70](), [src/lib/TopLevel.hs:1-16](), [src/lib/RenderHtml.hs:1-11](), [src/lib/Live/Web.hs:1-7]()

## Command Line Interface

The command-line interface is implemented in `dex.hs` and provides access to all development tools. The following table shows the main commands and their purposes:

| Command | Description | Main Options |
|---------|-------------|--------------|
| `repl` | Interactive REPL mode | `--lib-path`, `--prelude` |
| `script FILE` | Run a Dex script file | `--outfmt`, `-O` (optimize) |
| `web FILE` | Launch web server for a file | `--backend`, `--lib-path` |
| `generate-html FILE DEST` | Generate HTML documentation | `--lib-path` |
| `clean` | Clear cached results | None |

Common options across all commands include:

- `--backend`: Select execution backend (LLVM, LLVM-MC, LLVM-CUDA)
- `--lib-path`: Path to Dex libraries
- `--prelude`: Custom prelude file
- `-O`: Enable optimization
- `--print`: Select print backend (haskell/dex)
- `--loglevel`: Set log level (normal/debug)

Sources: [src/dex.hs:42-70](), [src/dex.hs:110-154](), [dex.cabal:224-259]()

## REPL Mode

The REPL (Read-Eval-Print Loop) provides an interactive command-line interface for exploratory programming and experimentation.

### Features

- Incremental code entry and evaluation
- Command history navigation
- Tab completion for variable names and keywords
- Multi-line input support
- Error reporting with source location information

### Implementation

The REPL is implemented in `dex.hs` and uses Haskeline for terminal interaction:

```mermaid
flowchart TB
    User["User Input"] --> ReadLine["readMultiline
    (Haskeline)"]
    
    ReadLine --> Parse["parseTopDeclRepl"]
    Parse --> SourceBlock["SourceBlock"]
    
    SourceBlock --> Eval["evalSourceBlockRepl"]
    Eval --> TopLevel["TopLevel.evalSourceBlockIO"]
    
    TopLevel --> Result["Evaluation Result"]
    Result --> StdOut["Standard Output"]
    
    subgraph "Completion"
        TabKey["Tab Key"] --> CompletionFn["dexCompletions"]
        CompletionFn --> Keywords["Keywords"]
        CompletionFn --> VarNames["Variable Names"]
    end
```

The REPL processes user input through a loop that:
1. Reads a block of code using `readSourceBlock`
2. Evaluates it using `evalSourceBlockRepl`
3. Outputs the results
4. Returns to step 1

Sources: [src/dex.hs:77-108](), [src/dex.hs:59-66](), [src/TopLevel.hs:169-193]()

## Script Mode

Script mode executes Dex source files as complete programs, supporting different output formats.

### Features

- Execution of standalone .dx script files
- Multiple output formats:
  - `literate`: Default format showing both code and results
  - `result-only`: Shows only evaluation results
- Optimization support for better performance

### Implementation

Script mode execution flow:

```mermaid
flowchart TB
    Script["Dex Script (.dx)"] --> ReadFile["readFileText"]
    ReadFile --> Parse["parseSourceBlocks"]
    Parse --> Blocks["[SourceBlock]"]
    
    Blocks --> ForEachBlock["For each block"]
    ForEachBlock --> Eval["evalSourceBlockRepl"]
    Eval --> TopLevel["TopLevel.evalSourceBlockIO"]
    
    TopLevel --> Output["Output (based on format)"]
    Output --> Format{"Output Format"}
    Format -->|"literate"| TextDoc["Show Code & Results"]
    Format -->|"result-only"| ResultOnly["Show Only Results"]
```

Sources: [src/dex.hs:46-56](), [src/TopLevel.hs:169-193]()

## Web Mode

Web mode provides a browser-based interactive development environment with live updates as code changes.

### Features

- Live updates as source files are modified
- Syntax highlighting with hoverable code elements
- Visual status indicators for execution state
- Rich output display (text, HTML, visualizations)
- Code structure visualization
- Error highlighting with source location

### Architecture

The web interface consists of server and client components:

```mermaid
flowchart TB
    Source["Source File"] --> FileWatcher["FileWatcher
    (Actor.hs)"]
    
    FileWatcher --> CellParser["CellParser
    (Live/Eval.hs)"]
    
    CellParser --> DagEvaluator["DagEvaluator
    (Live/Eval.hs)"]
    
    DagEvaluator --> TopLevel["TopLevel.evalSourceBlockIO"]
    TopLevel --> DagEvaluator
    
    DagEvaluator --> RenderResults["renderResults
    (RenderHtml.hs)"]
    
    RenderResults --> WebServer["HTTP Server
    (Live/Web.hs)"]
    
    WebServer --> SSE["Server-Sent Events
    (/getnext)"]
    
    WebServer --> StaticAssets["Static Assets
    (index.js, style.css)"]
    
    SSE --> Browser["Web Browser"]
    StaticAssets --> Browser
    
    Browser --> DOM["DOM Manipulation
    (index.ts)"]
```

This architecture uses:

- **Actor Model**: Concurrent components that communicate via messages
- **Incremental Computation**: Efficient updates by tracking what has changed
- **Server-Sent Events**: Pushing updates to the browser in real-time

The web interface visually displays:
- Source code with syntax highlighting
- Execution status (waiting, running, complete, error)
- Output results (text, HTML, errors)
- Hover information for code elements

Sources: [src/lib/Live/Web.hs:1-75](), [src/lib/Live/Eval.hs:1-386](), [src/lib/Actor.hs:1-226](), [src/lib/IncState.hs:1-280](), [static/index.ts:1-416](), [static/dynamic.html:1-15]()

## HTML Generation

HTML generation creates static HTML documentation from Dex source files, useful for tutorials, examples, and documentation.

### Features

- Syntax highlighting
- Rich output display (text, HTML, visualizations)
- Code structure visualization
- Error reporting with source location
- Markdown rendering for prose blocks

### Implementation

HTML generation process:

```mermaid
flowchart TB
    Source["Source File"] --> EvalFile["evalFileNonInteractive"]
    EvalFile --> CellsState["CellsState"]
    
    CellsState --> RenderResults["renderResults"]
    RenderResults --> RenderUpdate["RenderingUpdate"]
    
    RenderUpdate --> RenderHTML["renderStandaloneHTML"]
    RenderHTML --> HTMLFile["HTML File"]
    RenderHTML --> JSONFile["JSON File (data)"]
    
    subgraph "Rendering Pipeline"
        RenderCell["renderCell"]
        RenderSourceBlock["renderSourceBlock"]
        RenderOutputs["renderOutputs"]
        
        RenderCell --> RenderSourceBlock
        RenderCell --> RenderOutputs
    end
```

The HTML output includes:
- Syntax-highlighted source code
- Evaluation results (text, HTML, errors)
- CSS styling for visual presentation
- JavaScript for interactive features

Sources: [src/lib/Live/Web.hs:36-42](), [src/lib/RenderHtml.hs:269-298](), [src/lib/Live/Eval.hs:50-66]()

## Incremental Computation and Live Updates

The web interface and HTML generation rely on an incremental computation system that efficiently updates only what has changed.

### Core Components

1. **IncState**: Type class for state that can be updated incrementally
   - Defines the `Delta` type family for change representations
   - Provides `applyDiff` method to apply changes to state

2. **Actor System**: Concurrent components that communicate via messages
   - `Mailbox`: Message-passing interface
   - `StateServer`: Shared state with subscription model

3. **Live Evaluation**: Real-time evaluation engine
   - `FileWatcher`: Monitors source files for changes
   - `CellParser`: Parses source into blocks
   - `DagEvaluator`: Manages evaluation dependencies

```mermaid
flowchart TB
    subgraph "Incremental State Model"
        IncState["IncState Type Class"]
        Delta["Delta Type Family"]
        ApplyDiff["applyDiff Method"]
        
        IncState --> Delta
        IncState --> ApplyDiff
    end
    
    subgraph "Actor Model"
        Actor["Actor Type Class"]
        Mailbox["Mailbox"]
        StateServer["StateServer"]
        
        Actor --> Mailbox
        Mailbox --> StateServer
    end
    
    subgraph "Live Evaluation"
        FileWatcher["FileWatcher"]
        CellParser["CellParser"]
        DagEvaluator["DagEvaluator"]
        
        FileWatcher --> CellParser
        CellParser --> DagEvaluator
        DagEvaluator --> StateServer
    end
    
    IncState --> FileWatcher
    IncState --> CellParser
    IncState --> DagEvaluator
    
    Actor --> FileWatcher
    Actor --> CellParser
    Actor --> DagEvaluator
```

This incremental computation system is crucial for maintaining responsiveness in the web interface, as it allows for efficient updates when code changes.

Sources: [src/lib/IncState.hs:1-280](), [src/lib/Actor.hs:1-226](), [src/lib/Live/Eval.hs:83-193]()

## Cache System

Dex includes a caching system that improves performance across multiple runs by storing:

1. **Module Evaluations**: Compiled modules with their dependencies
2. **Parsed Dependencies**: Module import relationships
3. **Object Code**: Compiled native code

The cache is managed through:
- `loadCache`: Load cached state at startup
- `storeCache`: Store state to disk
- `clearCache`: Remove the cache file

Sources: [src/lib/TopLevel.hs:720-788](), [src/dex.hs:70]()

## Conclusion

Dex's development tools provide a comprehensive set of interfaces for different workflows, from interactive exploration in the REPL to rich visualization in the web interface. All tools share the same core evaluation infrastructure, ensuring consistent behavior across different interfaces.

The incremental computation model and actor system enable efficient updates and a responsive development experience in the web interface, while the HTML generation capability makes it easy to create rich documentation and tutorials.

These tools, together with the core language features, form a complete environment for developing array programs in Dex.

---

# Page: Standard Library

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/diagram.dx](lib/diagram.dx)
- [lib/fft.dx](lib/fft.dx)
- [lib/linalg.dx](lib/linalg.dx)
- [lib/netpbm.dx](lib/netpbm.dx)
- [lib/parser.dx](lib/parser.dx)
- [lib/plot.dx](lib/plot.dx)
- [lib/png.dx](lib/png.dx)
- [lib/prelude.dx](lib/prelude.dx)
- [lib/set.dx](lib/set.dx)
- [tests/adt-tests.dx](tests/adt-tests.dx)
- [tests/eval-tests.dx](tests/eval-tests.dx)
- [tests/linalg-tests.dx](tests/linalg-tests.dx)
- [tests/parser-combinator-tests.dx](tests/parser-combinator-tests.dx)
- [tests/trig-tests.dx](tests/trig-tests.dx)
- [tests/type-tests.dx](tests/type-tests.dx)
- [tests/uexpr-tests.dx](tests/uexpr-tests.dx)

</details>



The Dex Standard Library provides the fundamental building blocks and utilities for programming in Dex. It consists of the Prelude, which is automatically loaded with every Dex program, and a collection of domain-specific libraries for tasks like linear algebra, visualization, parsing, and more. This document provides an overview of these libraries and their capabilities.

For implementation details of the compiler, see [Compiler Pipeline](#2). For the type system, see [CoreIR and Type System](#3.1).

## Prelude

The Prelude is automatically loaded before every Dex program runs (unless explicitly overridden with `--prelude`). It defines the basic types, operations, interfaces, and utility functions that form the foundation of all Dex programs.

```mermaid
graph LR
    subgraph "Prelude Core Components"
        direction TB
        
        Types["Basic Types"]
        Interfaces["Type Classes/Interfaces"]
        Tables["Tables/Arrays"]
        Effects["Effects System"]
        Functions["Utility Functions"]
        
        Types --- Interfaces
        Types --- Tables
        Interfaces --- Functions
        Effects --- Functions
    end
    
    subgraph "Basic Types"
        PrimTypes["Primitive Types
        Int32, Float32, Word8, etc."]
        
        CompoundTypes["Compound Types
        Tuples, Maybe, Either"]
        
        SpecialTypes["Special Types
        Type, Heap, Effects"]
    end
    
    subgraph "Type Classes"
        Arithmetic["Arithmetic
        Add, Sub, Mul, 
        Integral, Fractional"]
        
        Comparison["Comparison
        Eq, Ord"]
        
        Container["Containers
        Ix, NonEmpty, Subset"]
        
        Algebra["Abstract Algebra
        Monoid, VSpace"]
        
        Math["Mathematics
        Floating"]
    end
```

Sources: [lib/prelude.dx:1-130](), [lib/prelude.dx:160-215](), [lib/prelude.dx:724-813]()

### Basic Types

The Prelude defines primitive types along with type aliases for convenience:

```mermaid
graph TB
    subgraph "Type Hierarchy"
        direction LR
        
        NumericTypes["Numeric Types"]
        OtherTypes["Other Types"]
        
        NumericTypes --> IntTypes["Integer Types"]
        NumericTypes --> FloatTypes["Floating Point"]
        
        IntTypes --> Int32["Int32 (alias: Int)"]
        IntTypes --> Int64["Int64"]
        IntTypes --> Word8["Word8 (alias: Byte, Char)"]
        IntTypes --> Word32["Word32"]
        IntTypes --> Word64["Word64"]
        IntTypes --> Nat["Nat (natural numbers)"]
        
        FloatTypes --> Float32["Float32 (alias: Float)"]
        FloatTypes --> Float64["Float64"]
        
        OtherTypes --> Bool["Bool (True/False)"]
        OtherTypes --> Unit["Unit (())"]
        OtherTypes --> RawPtr["RawPtr"]
        OtherTypes --> Meta["Meta Types
        Type, Heap, Effects"]
    end
```

Sources: [lib/prelude.dx:8-26](), [lib/prelude.dx:59-67](), [lib/prelude.dx:494-496]()

Key primitive types and aliases include:

| Type | Description | Alias |
|------|-------------|-------|
| Int32 | 32-bit signed integer | Int |
| Int64 | 64-bit signed integer | |
| Float32 | 32-bit floating point | Float |
| Float64 | 64-bit floating point | |
| Word8 | 8-bit unsigned integer | Byte, Char |
| Word32 | 32-bit unsigned integer | |
| Word64 | 64-bit unsigned integer | |
| Nat | Natural numbers | |
| Bool | Boolean values (True/False) | |
| () | Unit type (empty tuple) | |
| RawPtr | Raw memory pointer | |

Sources: [lib/prelude.dx:8-26](), [lib/prelude.dx:494-496]()

### Type Classes and Interfaces

Dex uses interfaces (similar to type classes in Haskell) to implement polymorphism. These interfaces define operations that types can implement:

#### Arithmetic Interfaces

```mermaid
graph TB
    Add["Add
    (+), zero"] --> Sub["Sub
    (-)"]
    
    Mul["Mul
    (*), one"]
    
    Add --> VSpace["VSpace
    (.*), (*.),
    neg, (/)"]
    
    Integral["Integral
    idiv, rem"]
    
    Fractional["Fractional
    divide"]
    
    Bits["Bits
    .<<., .>>., .|., .&., .^."]
```

Sources: [lib/prelude.dx:160-179](), [lib/prelude.dx:229-267](), [lib/prelude.dx:271-298](), [lib/prelude.dx:300-311](), [lib/prelude.dx:457-490](), [lib/prelude.dx:127-156]()

#### Comparison Interfaces

```mermaid
graph TB
    Eq["Eq
    (==), (/=)"] --> Ord["Ord
    (>), (<), (<=), (>=)"]
```

Sources: [lib/prelude.dx:724-742]()

#### Container and Indexing Interfaces

```mermaid
graph TB
    Ix["Ix
    size', ordinal,
    unsafe_from_ordinal"] --> NonEmpty["NonEmpty
    first_ix"]
    
    Subset["Subset
    inject', project',
    unsafe_project'"]
```

Sources: [lib/prelude.dx:315-324](), [lib/prelude.dx:874-891](), [lib/prelude.dx:953-1026]()

#### Mathematical and Functional Interfaces

```mermaid
graph TB
    Monoid["Monoid
    mempty, (<>)"]
    
    Floating["Floating
    exp, log, sin, cos,
    sqrt, etc."]
    
    Storable["Storable
    store, load,
    storage_size"]
```

Sources: [lib/prelude.dx:596-624](), [lib/prelude.dx:1032-1111](), [lib/prelude.dx:1120-1148]()

### Tables and Indexing

Tables (arrays) are central to Dex's programming model. They are indexed by values of types that implement the `Ix` interface:

```mermaid
graph TB
    subgraph "Index Sets (Ix)"
        Fin["Fin n
        (finite set of size n)"]
        
        Unit["Unit
        (singleton)"]
        
        Pair["(a, b)
        (Cartesian product)"]
        
        Range["Range... 
        (RangeFrom, RangeTo,
        RangeFromExc, RangeToExc)"]
        
        Bool["Bool
        (two values)"]
        
        Maybe["Maybe a
        (optional value)"]
        
        Either["Either a b
        (sum type)"]
    end
    
    subgraph "Table Types"
        TableSingle["n => a
        (single dimension)"]
        
        TableNested["n => m => a
        (multi-dimensional)"]
        
        TableDependent["(i:n) => (..i) => a
        (dependent/triangular)"]
    end
    
    Ix["Ix Interface
    size', ordinal,
    unsafe_from_ordinal"] --> Fin
    Ix --> Unit
    Ix --> Pair
    Ix --> Range
    Ix --> Bool
    Ix --> Maybe
    Ix --> Either
```

Sources: [lib/prelude.dx:315-373](), [lib/prelude.dx:430-455](), [lib/prelude.dx:857-893](), [lib/prelude.dx:940-949]()

Key indexing types and functions:

- **Fin n**: Finite set of size n, with elements 0, 1, ..., n-1
- **RangeFrom i**: Index set starting from i to the end
- **RangeTo i**: Index set from the beginning up to i (inclusive)
- **Range iteration syntax**: `..i` (up to i), `i..` (from i), `..<i` (up to i exclusive), `i<..` (from i exclusive)

Sources: [lib/prelude.dx:337-361](), [tests/eval-tests.dx:438-451]()

### Effects and State

Dex provides a pure functional interface to stateful operations through an effect system:

```mermaid
graph LR
    subgraph "Effect Types"
        State["State
        get, (:=)"]
        
        Read["Read
        ask"]
        
        Accum["Accum
        (+=)"]
        
        IO["IO"]
    end
    
    subgraph "Effect Handlers"
        run_state["run_state
        with_state
        yield_state"]
        
        run_reader["run_reader
        with_reader"]
        
        run_accum["run_accum
        yield_accum"]
        
        unsafe_io["unsafe_io"]
    end
    
    State --> run_state
    Read --> run_reader
    Accum --> run_accum
    IO --> unsafe_io
    
    run_state --> pure["Pure Result"]
    run_reader --> pure
    run_accum --> pure
    unsafe_io --> pure
```

Sources: [lib/prelude.dx:627-714]()

The effect system allows for:
- Mutable references (Ref) with get and set operations
- State threading for local mutable state
- Accumulation of values
- Reading from shared resources
- IO operations

Sources: [lib/prelude.dx:627-714]()

### Sum Types and Pattern Matching

The prelude defines standard sum types and utilities for working with them:

```mermaid
graph TB
    subgraph "Sum Types"
        Maybe["Maybe a
        Nothing | Just a"]
        
        Either["Either a b
        Left a | Right b"]
    end
    
    subgraph "Operations"
        MaybeOps["Maybe Operations
        is_nothing, is_just, maybe"]
        
        PatternMatch["Pattern Matching
        case ... of"]
    end
    
    Maybe --> MaybeOps
    Maybe --> PatternMatch
    Either --> PatternMatch
```

Sources: [lib/prelude.dx:545-592]()

### Utility Functions

The prelude provides numerous utility functions for common operations:

- **Conversions**: Functions like `f64_to_f`, `i_to_f`, `n_to_w8` for type conversion
- **Math**: Functions like `exp`, `log`, `sin`, `cos`, `sqrt` for mathematical operations
- **Control Flow**: `select` (conditional choice), `id` (identity)
- **Collections**: `fold`, `scan`, `filter`, `each`, `zip`, `unzip` for working with tables
- **Memory Management**: `malloc`, `free`, `with_alloc` for manual memory operations

Sources: [lib/prelude.dx:33-108](), [lib/prelude.dx:1032-1111](), [lib/prelude.dx:1149-1199]()

## Domain-Specific Libraries

Beyond the prelude, Dex provides specialized libraries for various domains:

```mermaid
flowchart LR
    subgraph "Dex Standard Library"
        Prelude["Prelude
        Core types & functions"]
        
        subgraph "Domain Libraries"
            linalg["Linear Algebra
            (linalg.dx)"]
            
            viz["Visualization
            (plot.dx, diagram.dx)"]
            
            parsing["Parsing
            (parser.dx)"]
            
            dataStructs["Data Structures
            (set.dx)"]
            
            signal["Signal Processing
            (fft.dx, complex.dx)"]
            
            imaging["Image Processing
            (png.dx, netpbm.dx)"]
        end
        
        Prelude --> linalg
        Prelude --> viz
        Prelude --> parsing
        Prelude --> dataStructs
        Prelude --> signal
        Prelude --> imaging
    end
```

### Linear Algebra

The linear algebra library provides operations for matrix and vector computations:

```mermaid
graph TD
    subgraph "linalg.dx"
        direction LR
        
        MatrixOps["Matrix Operations
        **. (matmul)
        invert
        trace
        determinant
        matrix_power"]
        
        Decomp["Matrix Decompositions
        chol (Cholesky)
        lu (LU Decomposition)"]
        
        TriMatrix["Triangular Matrices
        LowerTriMat
        UpperTriMat
        forward_substitute
        backward_substitute"]
        
        Solve["Linear System Solving
        solve"]
    end
```

Sources: [lib/linalg.dx:1-101](), [lib/linalg.dx:214-353]()

Key features include:
- Matrix multiplication and inversion
- LU and Cholesky decompositions
- Solving linear systems
- Working with triangular matrices
- Computing determinants and matrix powers

Sources: [lib/linalg.dx:322-347](), [tests/linalg-tests.dx:1-45]()

### Visualization and Plotting

Dex provides libraries for plotting data and creating diagrams:

```mermaid
graph TB
    subgraph "Visualization Libraries"
        Plot["plot.dx
        Data visualization"]
        
        Diagram["diagram.dx
        Vector graphics"]
        
        PNG["png.dx
        Image encoding"]
    end
    
    subgraph "Plot Types"
        xy_plot["xy_plot
        2D scatter plots"]
        
        xyc_plot["xyc_plot
        Colored scatter plots"]
        
        y_plot["y_plot
        1D plots"]
        
        matshow["matshow
        Heatmap visualization"]
    end
    
    subgraph "Diagram Elements"
        point["point_diagram"]
        circle["circle"]
        rect["rect"]
        line["line"]
        text["text"]
    end
    
    Plot --> xy_plot
    Plot --> xyc_plot
    Plot --> y_plot
    Plot --> matshow
    
    Diagram --> point
    Diagram --> circle
    Diagram --> rect
    Diagram --> line
    Diagram --> text
    
    PNG --> Plot
    PNG --> Diagram
```

Sources: [lib/plot.dx:1-117](), [lib/diagram.dx:1-276](), [lib/png.dx:1-144]()

Key features:
- Creating 2D plots with customizable scales
- Scatter plots with color mapping
- Vector graphics for creating diagrams
- Heatmap visualization
- PNG image generation

Sources: [lib/plot.dx:103-116](), [lib/diagram.dx:88-92](), [lib/diagram.dx:122-244]()

### Parsing and Text Processing

Dex includes a parser combinator library for text processing:

```mermaid
graph TB
    subgraph "Parser Combinators"
        Parser["Parser Type
        MkParser"]
        
        Primitives["Primitive Parsers
        p_char, parse_any,
        p_eof"]
        
        Combinators["Combinator Functions
        <|> (alternative)
        try, optional,
        parse_many, parse_some"]
        
        Derived["Derived Parsers
        parse_digit
        parse_int
        bracketed, parens"]
    end
    
    Primitives --> Combinators
    Combinators --> Derived
    Parser --> Primitives
```

Sources: [lib/parser.dx:22-42](), [lib/parser.dx:44-90](), [lib/parser.dx:93-151]()

Features:
- Primitive parsers for characters and tokens
- Parser combinators to build complex parsers
- Functions for parsing common structures like numbers
- Text splitting and manipulation

Sources: [lib/parser.dx:93-139](), [tests/parser-combinator-tests.dx:1-57]()

### Data Structures

Additional data structures beyond the prelude include sets and specialized collections:

```mermaid
graph LR
    subgraph "Data Structures"
        Set["Set
        Ordered collection with
        unique elements"]
        
        List["List
        Variable-length sequence"]
    end
    
    subgraph "Set Operations"
        to_set["to_set
        Create set from table"]
        
        set_union["set_union
        Union of two sets"]
        
        set_intersect["set_intersect
        Intersection of two sets"]
    end
    
    Set --> to_set
    Set --> set_union
    Set --> set_intersect
    
    List --> Set
```

Sources: [lib/set.dx:46-121](), [lib/prelude.dx:183-206](), [lib/parser.dx:11-21]()

### Signal Processing

Libraries for signal processing include complex numbers and Fast Fourier Transform (FFT):

```mermaid
graph TB
    subgraph "Signal Processing"
        complex["Complex
        Complex number type"]
        
        fft["fft
        Fast Fourier Transform"]
        
        ifft["ifft
        Inverse Fast Fourier Transform"]
        
        convolve["convolve
        Signal convolution"]
    end
    
    complex --> fft
    complex --> ifft
    fft --> convolve
```

Sources: [lib/fft.dx:1-133]()

The FFT library provides:
- Complex number arithmetic
- Fast Fourier Transform implementation
- Inverse FFT
- Signal convolution
- Power-of-2 and general-size FFT algorithms (Bluestein's algorithm)

Sources: [lib/fft.dx:43-127]()

### Image Processing

Support for working with images:

```mermaid
graph TB
    subgraph "Image Processing"
        png["png.dx
        PNG encoding/decoding"]
        
        netpbm["netpbm.dx
        PPM format support"]
        
        make_png["make_png
        Create PNG images"]
        
        imshow["imshow
        Display images in HTML"]
        
        base64["base64_encode
        Image data encoding"]
    end
    
    png --> make_png
    png --> imshow
    png --> base64
    
    netpbm --> parse_p6["parse_p6
    Load PPM images"]
```

Sources: [lib/png.dx:99-143](), [lib/netpbm.dx:1-34]()

## Using the Standard Library

The prelude is automatically loaded with every Dex program, so its functions and types are always available. Other libraries need to be explicitly imported:

```dex
import linalg
import plot
import parser
```

You can then use the functions and types provided by these libraries:

```dex
-- Linear algebra example
matrix = [[1.0, 2.0], [3.0, 4.0]]
inv_matrix = invert matrix

-- Plotting example
xs = for i:(Fin 100). n_to_f $ ordinal i / 100.0
ys = for i:(Fin 100). sin $ xs[i] * 2.0 * pi
plot = xy_plot xs ys
```

Sources: [tests/linalg-tests.dx:9-36](), [lib/plot.dx:103-116]()

---

# Page: Prelude

# Prelude

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/prelude.dx](lib/prelude.dx)
- [tests/adt-tests.dx](tests/adt-tests.dx)
- [tests/eval-tests.dx](tests/eval-tests.dx)
- [tests/type-tests.dx](tests/type-tests.dx)
- [tests/uexpr-tests.dx](tests/uexpr-tests.dx)

</details>



The Prelude is the core standard library of Dex, automatically loaded before every program (unless explicitly overridden with the `--prelude` flag). It defines the fundamental types, interfaces, and functions that form the foundation of the Dex programming language.

This document provides a comprehensive overview of the Prelude's contents, including its primitive types, interfaces, data structures, type conversions, arithmetic operations, effects system, and utility functions.

## Overview of Prelude Structure

The Dex Prelude forms the foundation of the language's standard library ecosystem, providing essential functionality that other libraries build upon.

```mermaid
flowchart TB
    subgraph "Prelude Foundation"
        PrimitiveTypes["Primitive Types
        Int, Float, Bool, etc."]
        CoreInterfaces["Core Interfaces
        Add, Eq, Ord, Ix, etc."]
        TypeConversions["Type Conversions
        i_to_f, f_to_i, etc."]
        Effects["Effects System
        State, Reader, Accum"]
    end
    
    subgraph "Higher Libraries"
        LinearAlgebra["Linear Algebra
        linalg.dx"]
        Plotting["Plotting
        plot.dx"]
        Parsers["Parser Combinators
        parser.dx"]
        Statistics["Statistics
        stats.dx"]
    end
    
    PrimitiveTypes --> LinearAlgebra
    CoreInterfaces --> LinearAlgebra
    PrimitiveTypes --> Plotting
    CoreInterfaces --> Plotting
    CoreInterfaces --> Parsers
    PrimitiveTypes --> Statistics
    
    LinearAlgebra --> NeuralNetworks["Neural Networks (nn.dx)"]
    LinearAlgebra --> MolecularDynamics["Molecular Dynamics (md.dx)"]
    Plotting --> RayTracing["Ray Tracing (raytrace.dx)"]
    Statistics --> MCMC["MCMC (mcmc.dx)"]
```

Sources: [lib/prelude.dx:1-27]()

## Primitive Types

The Prelude defines the fundamental types in Dex, serving as building blocks for more complex data structures.

```mermaid
flowchart TD
    subgraph "Meta Types"
        Type["Type = %TyKind()"]
        Heap["Heap = %HeapType()"]
        Effects["Effects = %EffKind()"]
    end
    
    subgraph "Integer Types"
        Int64["Int64 = %Int64()"]
        Int32["Int32 = %Int32()"]
        Int["Int = Int32"]
        
        Word8["Word8 = %Word8()"]
        Word32["Word32 = %Word32()"]
        Word64["Word64 = %Word64()"]
        
        Byte["Byte = Word8"]
        Char["Char = Byte"]
        
        Nat["Nat = %Nat()"]
    end
    
    subgraph "Floating-Point Types"
        Float64["Float64 = %Float64()"]
        Float32["Float32 = %Float32()"]
        Float["Float = Float32"]
    end
    
    subgraph "Other Types"
        RawPtr["RawPtr = %Word8Ptr()"]
    end
```

Sources: [lib/prelude.dx:8-26](), [lib/prelude.dx:59-60]()

## Core Interfaces

Interfaces (type classes) form the foundation of Dex's type system, enabling polymorphism and operator overloading.

### Arithmetic Interfaces

```mermaid
flowchart TD
    Data["interface Data(a:Type)
    Line 30-32"]
    
    Add["interface Add(a|Data)
    (+) : (a, a) -> a
    zero : a
    Line 165-167"]
    
    Sub["interface Sub(a|Add)
    (-) : (a, a) -> a
    Line 169-170"]
    
    Mul["interface Mul(a|Data)
    (*) : (a, a) -> a
    one : a
    Line 229-232"]
    
    Integral["interface Integral(a:Type)
    idiv : (a,a)->a
    rem : (a,a)->a
    Line 272-275"]
    
    Fractional["interface Fractional(a:Type)
    divide : (a, a) -> a
    Line 304-306"]
    
    VSpace["interface VSpace(a|Add|Sub)
    (.*) : (Float, a) -> a
    Line 459-460"]
    
    Data --> Add
    Add --> Sub
    Data --> Mul
    Add --> VSpace
    Sub --> VSpace
```

Sources: [lib/prelude.dx:30-32](), [lib/prelude.dx:165-171](), [lib/prelude.dx:229-232](), [lib/prelude.dx:272-275](), [lib/prelude.dx:304-306](), [lib/prelude.dx:459-464]()

### Comparison Interfaces

```mermaid
flowchart LR
    Data["interface Data(a:Type)"]
    
    Eq["interface Eq(a|Data)
    (==) : (a, a) -> Bool
    Line 724-725"]
    
    Ord["interface Ord(a|Eq)
    (>) : (a, a) -> Bool
    (<) : (a, a) -> Bool
    Line 736-738"]
    
    Ops["Derived Operations
    (/=) : not equal
    (<=) : less than or equal
    (>=) : greater than or equal
    compare : to Ordering"]
    
    Data --> Eq
    Eq --> Ord
    Ord --> Ops
```

Sources: [lib/prelude.dx:724-742](), [lib/prelude.dx:931-936]()

### Collection Interfaces

```mermaid
flowchart TD
    Ix["interface Ix(n|Data)
    size' : () -> Nat
    ordinal : (n) -> Nat
    unsafe_from_ordinal : (Nat) -> n
    Line 315-319"]
    
    NonEmpty["interface NonEmpty(n|Ix)
    first_ix : n
    Line 874-875"]
    
    Subset["interface Subset(subset:Type, superset:Type)
    inject' : (subset) -> superset
    project' : (superset) -> Maybe subset
    unsafe_project' : (superset) -> subset
    Line 953-957"]
    
    Monoid["interface Monoid(a|Data)
    mempty : a
    (<>) : (a, a) -> a
    Line 601-603"]
    
    Ix --> NonEmpty
```

Sources: [lib/prelude.dx:315-320](), [lib/prelude.dx:874-875](), [lib/prelude.dx:953-957](), [lib/prelude.dx:601-603]()

### Other Interfaces

```mermaid
flowchart LR
    Floating["interface Floating(a:Type)
    exp, log, sin, cos, etc.
    Line 1032-1053"]
    
    Bits["interface Bits(a:Type)
    (.<<.), (.>>.), (.|.), (.&.), (.^.)
    Line 129-134"]
    
    FromInteger["interface FromInteger(a:Type)
    from_integer : (Int64) -> a
    Line 112-113"]
    
    FromUnsignedInteger["interface FromUnsignedInteger(a:Type)
    from_unsigned_integer : (Word64) -> a
    Line 85-86"]
    
    Storable["interface Storable(a|Data)
    store, load, storage_size
    Line 1120-1123"]
```

Sources: [lib/prelude.dx:1032-1053](), [lib/prelude.dx:129-134](), [lib/prelude.dx:112-113](), [lib/prelude.dx:85-86](), [lib/prelude.dx:1120-1123]()

## Core Data Structures

### Sum Types

```mermaid
flowchart TD
    Bool["enum Bool =
    False | True
    Line 494-496"]
    
    Ordering["enum Ordering =
    LT | EQ | GT
    Line 533-536"]
    
    Maybe["enum Maybe(a:Type) =
    Nothing | Just(a)
    Line 545-547"]
    
    Either["enum Either(a:Type, b:Type) =
    Left(a) | Right(b)
    Line 561-563"]
```

Sources: [lib/prelude.dx:494-496](), [lib/prelude.dx:533-536](), [lib/prelude.dx:545-547](), [lib/prelude.dx:561-563]()

### Range Types

These structures define subranges of index sets, facilitating operations on portions of tables.

```mermaid
flowchart TD
    RangeFrom["struct RangeFrom(i:q) given (q:Type) = val : Nat
    Line 337"]
    
    RangeFromExc["struct RangeFromExc(i:q) given (q:Type) = val : Nat
    Line 339"]
    
    RangeTo["struct RangeTo(i:q) given (q:Type) = val : Nat
    Line 341"]
    
    RangeToExc["struct RangeToExc(i:q) given (q:Type) = val : Nat
    Line 343"]
    
    Post["struct Post(segment:Type) = val : Nat
    Line 899-900"]
```

Sources: [lib/prelude.dx:337-343](), [lib/prelude.dx:899-900]()

## Type Conversions

The Prelude provides numerous conversion functions between different numeric types:

| Type Conversion Category | Functions |
|--------------------------|-----------|
| Float <-> Float | `f64_to_f`, `f32_to_f`, `f_to_f64`, `f_to_f32` |
| Int <-> Int | `i64_to_i`, `i32_to_i`, `i_to_i64`, `i_to_i32` |
| Int <-> Word | `i_to_w8`, `i_to_w32`, `i_to_w64` |
| Nat <-> Word | `n_to_w8`, `n_to_w32`, `n_to_w64` |
| Nat <-> Int | `n_to_i32`, `n_to_i64`, `i32_to_n` |
| Nat <-> Float | `n_to_f32`, `n_to_f64`, `n_to_f` |
| Int <-> Float | `i_to_f`, `f_to_i` |
| Bool <-> Int/Float | `b_to_i`, `b_to_f`, `b_to_n` |

Sources: [lib/prelude.dx:36-83](), [lib/prelude.dx:526-528]()

Core conversion functions include:
- `internal_cast`: Used internally for primitive type conversions
- `unsafe_coerce`: Unsafe type conversion between Data types
- `uninitialized_value`: Create an uninitialized value of any Data type

Sources: [lib/prelude.dx:36-40]()

## Effects System

Dex's effects system, defined in the Prelude, enables stateful computation with referential transparency:

```mermaid
flowchart TB
    Ref["Ref(r:Heap, a:Type|Data)
    Reference to mutable state
    Line 627"]
    
    subgraph "State Effect"
        get["get(ref) -> s
        Read from state
        Line 628"]
        
        assign[":=(ref, x)
        Write to state
        Line 629"]
        
        runState["run_state(init, action)
        Run stateful computation
        Lines 689-694"]
    end
    
    subgraph "Reader Effect"
        ask["ask(ref) -> r
        Read immutable value
        Line 631"]
        
        runReader["run_reader(init, action)
        Run reader computation
        Lines 653-658"]
    end
    
    subgraph "Accum Effect"
        plusEquals["(+=)(ref, x)
        Accumulate values
        Lines 643-647"]
        
        runAccum["run_accum(monoid, action)
        Run accumulator computation
        Lines 672-681"]
    end
    
    subgraph "IO Effect"
        unsafeIO["unsafe_io(f)
        Perform I/O operations
        Lines 708-712"]
    end
    
    Ref --> get
    Ref --> assign
    Ref --> ask
    Ref --> plusEquals
```

Sources: [lib/prelude.dx:627-712]()

## Index Sets and Tables

The Prelude supports Dex's powerful array/table functionality through the `Ix` interface:

```mermaid
flowchart TD
    Ix["interface Ix(n|Data)
    - size': Get size of index set
    - ordinal: Convert index to number
    - unsafe_from_ordinal: Number to index
    Line 315-319"]
    
    size["size(n) -> Nat
    Get size of index set
    Line 320"]
    
    FinType["Fin(n:Nat) -> Type
    Finite index set with n elements
    Line 322"]
    
    RangeFunctions["Range Functions:
    - (-|): Subtraction clamped at zero
    - unsafe_nat_diff: Unchecked subtraction
    Lines 325-334"]
    
    Instances["Ix Instances for:
    - Unit type: ()
    - Tuples: (a,b), (a,b,c), (a,b,c,d)
    - Bool, Maybe a, Either(a,b)
    - Range types"]
    
    TableOps["Table Operations:
    - iota(n): Create table of indices
    - each, zip, unzip: Collection operations
    - flatten2D, flatten3D: Reshape tables"]
    
    Ix --> size
    Ix --> FinType
    Ix --> RangeFunctions
    Ix --> Instances
    Ix --> TableOps
```

Sources: [lib/prelude.dx:315-370](), [lib/prelude.dx:430-455](), [lib/prelude.dx:856-872](), [lib/prelude.dx:1206-1227]()

## Arithmetic Operations

The Prelude implements basic arithmetic operations through type classes and their instances.

| Type | Add/Sub | Mul | Integral | Fractional | VSpace |
|------|---------|-----|----------|------------|--------|
| Float64, Float32 | ✓ | ✓ | | ✓ | ✓ |
| Int64, Int32 | ✓ | ✓ | ✓ | | |
| Word8, Word32, Word64 | ✓ | ✓ | ✓ | | |
| Nat | ✓ | ✓ | ✓ | | |
| Unit () | ✓ | ✓ | | | ✓ |
| Tables (n=>a) | ✓ | ✓ | | | ✓ |
| Pairs (a,b) | ✓ | | | | ✓ |

Sources: [lib/prelude.dx:172-490]()

## Mathematical Functions

```mermaid
flowchart TB
    subgraph "Floating Interface"
        ElementaryFunctions["Elementary Functions
        - exp, exp2: Exponential functions
        - log, log2, log10, log1p: Logarithm functions
        - sin, cos, tan: Trigonometric functions
        - sinh, cosh, tanh: Hyperbolic functions"]
        
        SpecialFunctions["Special Functions
        - sqrt: Square root
        - pow: Power function
        - lgamma: Log gamma function
        - erf, erfc: Error functions"]
        
        RoundingFunctions["Rounding Functions
        - floor: Round down
        - ceil: Round up
        - round: Round to nearest"]
    end
    
    Instances["Implementations for:
    - Float64, Float32 (direct implementation)
    - Tables (element-wise application)"]
    
    AdditionalFunctions["Additional Functions:
    - lbeta: Log beta function
    - pi: Mathematical constant π"]
```

Sources: [lib/prelude.dx:1032-1111](), [lib/prelude.dx:1231-1252](), [lib/prelude.dx:1054](), [lib/prelude.dx:1201]()

## Memory Management

The Prelude provides low-level memory management functions:

```mermaid
flowchart TB
    PtrType["struct Ptr(a:Type)
    Safe wrapper around RawPtr
    Line 1115-1116"]
    
    StorableInterface["interface Storable(a|Data)
    - store: Write value to memory
    - load: Read value from memory
    - storage_size: Memory requirements
    Line 1120-1123"]
    
    PtrOperations["Pointer Operations:
    - (+>>): Pointer arithmetic
    - cast_ptr: Type casting
    Lines 1118, 1163-1166"]
    
    Memory["Memory Functions:
    - malloc: Allocate memory
    - free: Release memory
    - memcpy: Copy memory blocks
    Lines 1157-1174"]
    
    TableOps["Table Operations:
    - store_table: Write table to memory
    - table_from_ptr: Read table from memory
    Lines 1168-1197"]
    
    MemoryBlocks["Memory Blocks:
    - with_alloc: Scoped allocation
    - with_table_ptr: Table to pointer conversion
    Lines 1177-1194"]
    
    Instances["Storable Instances:
    - Word8, Int32, Word32
    - Float32, Nat, Ptr a
    Lines 1125-1153"]
    
    PtrType --> StorableInterface
    StorableInterface --> PtrOperations
    StorableInterface --> Memory
    StorableInterface --> TableOps
    StorableInterface --> MemoryBlocks
    StorableInterface --> Instances
```

Sources: [lib/prelude.dx:1115-1197]()

## Utility Functions

The Prelude provides numerous utility functions for common operations:

| Category | Functions |
|----------|-----------|
| Tuple Operations | `fst`, `snd`, `swap` |
| Function Utilities | `id`, `dup`, `(>>>)`, `(<<<)` |
| Math Utilities | `pi`, `sq`, `abs`, `mod` |
| Boolean Operations | `(&&)`, `(||)`, `not`, `select` |
| Collection Operations | `each`, `zip`, `unzip`, `fanout` |
| Table Reshaping | `flatten2D`, `flatten3D` |

Sources: [lib/prelude.dx:410-415](), [lib/prelude.dx:1201-1217](), [lib/prelude.dx:502-524](), [lib/prelude.dx:1206-1227]()

## Prelude in Dex's Ecosystem

The Prelude forms the foundation of Dex's standard library ecosystem:

```mermaid
flowchart LR
    subgraph "Prelude Functions by Domain"
        TypeSystem["Type System
        - Primitive types
        - Interfaces
        - Type conversions"]
        
        Arithmetic["Arithmetic
        - Basic operations
        - Mathematical functions
        - Vector space operations"]
        
        DataStructures["Data Structures
        - Bool, Maybe, Either
        - Range types
        - Tables"]
        
        EffectsSystem["Effects System
        - State, Reader
        - Accum, IO
        - Reference handling"]
        
        MemoryManagement["Memory Management
        - Pointer operations
        - Memory allocation
        - Table storage"]
        
        Utilities["Utilities
        - Tuple operations
        - Function composition
        - Collection operations"]
    end
    
    TypeSystem --> OtherLibraries["Other Libraries
    - Linear Algebra (linalg.dx)
    - Plotting (plot.dx)
    - Parser Combinators (parser.dx)
    - Statistics (stats.dx)"]
    
    Arithmetic --> OtherLibraries
    DataStructures --> OtherLibraries
    EffectsSystem --> OtherLibraries
    MemoryManagement --> OtherLibraries
    Utilities --> OtherLibraries
    
    OtherLibraries --> Applications["Example Applications
    - Neural Networks
    - Molecular Dynamics
    - Ray Tracing
    - MCMC"]
```

Sources: [lib/prelude.dx:1-1255](), [tests/eval-tests.dx:1-1110]()

---

# Page: Linear Algebra

# Linear Algebra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/fft.dx](lib/fft.dx)
- [lib/linalg.dx](lib/linalg.dx)
- [lib/netpbm.dx](lib/netpbm.dx)
- [lib/parser.dx](lib/parser.dx)
- [lib/set.dx](lib/set.dx)
- [tests/linalg-tests.dx](tests/linalg-tests.dx)
- [tests/parser-combinator-tests.dx](tests/parser-combinator-tests.dx)
- [tests/trig-tests.dx](tests/trig-tests.dx)

</details>



This document describes Dex's linear algebra library, which provides fundamental matrix operations, decompositions, and solvers for numerical computation. The library focuses on efficient implementations of essential linear algebra operations that serve as building blocks for more complex numerical algorithms.

## Overview

The Dex linear algebra library (`linalg.dx`) provides implementations for:
- Matrix representation and manipulation
- Matrix decompositions (Cholesky, LU)
- Linear system solvers
- Matrix inversion
- Determinant calculation

Sources: [lib/linalg.dx:1-6]()

## Matrix Types and Representations

### Triangular Matrices

Dex provides specialized types for representing triangular matrices, which are more efficient for certain algorithms:

```mermaid
graph TD
    subgraph "Matrix Types"
        RM["Regular Matrix\nn=>m=>Float"]
        LTM["LowerTriMat\n(i:n)=>(..i)=>v"]
        UTM["UpperTriMat\n(i:n)=>(i..)=>v"]
    end
    
    subgraph "Operations"
        LTD["lower_tri_diag\nExtracts diagonal elements"]
        UTD["upper_tri_diag\nExtracts diagonal elements"]
        LTI["lower_tri_identity\nCreates identity matrix"]
        TL2U["transpose_lower_to_upper\nConvert between representations"]
        TU2L["transpose_upper_to_lower\nConvert between representations"]
    end
    
    LTM --> LTD
    UTM --> UTD
    LTM --> TL2U --> UTM
    UTM --> TU2L --> LTM
    LTI --> LTM
```

Sources: [lib/linalg.dx:7-17](), [lib/linalg.dx:54-62]()

Triangular matrices are represented using dependent types where indices enforce the triangular structure:
- `LowerTriMat n v` represents lower triangular matrices with rows `i` and columns `j` where `j <= i`
- `UpperTriMat n v` represents upper triangular matrices with rows `i` and columns `j` where `i <= j`

These specialized representations enable more efficient storage and computation for algorithms that involve triangular matrices.

Sources: [lib/linalg.dx:9-10]()

### Index Representation for Inequalities

The library defines specialized types to represent the relationships between matrix indices:

```mermaid
graph TD
    subgraph "Index Types"
        LTI["LowerTriIx(n)\ni:n, j:(..i)"]
        UTI["UpperTriIx(n)\ni:n, j:(i..)"]
        LTIE["LowerTriIxExc(n)\ni:n, j:(..<i)"]
        UTIE["UpperTriIxExc(n)\ni:n, j:(i<..)"]
    end
    
    subgraph "Conversions"
        TUI["transpose_upper_ix\nConvert between\ninequality representations"]
        TLI["transpose_lower_ix\nConvert between\ninequality representations"]
        TUIE["transpose_upper_ix_exc\nExclusive variant"]
        TLIE["transpose_lower_ix_exc\nExclusive variant"]
    end
    
    UTI -- "transpose_upper_ix" --> LTI
    LTI -- "transpose_lower_ix" --> UTI
    UTIE -- "transpose_upper_ix_exc" --> LTIE
    LTIE -- "transpose_lower_ix_exc" --> UTIE
```

Sources: [lib/linalg.dx:23-29](), [lib/linalg.dx:33-52]()

These index types encode the constraints for triangular matrices at the type level, ensuring safety when accessing elements. The library also provides functions to convert between these different index representations.

## Matrix Operations

### Substitution Solvers

The library includes specialized solvers for triangular systems:

```mermaid
flowchart TB
    subgraph "Triangular System Solvers"
        FS["forward_substitute\nSolves Lx = b"]
        BS["backward_substitute\nSolves Ux = b"]
    end
    
    subgraph "Inputs"
        L["LowerTriMat n Float"]
        U["UpperTriMat n Float"]
        b["n=>v where v is a VSpace"]
    end
    
    subgraph "Output"
        x["n=>v\nSolution vector"]
    end
    
    L --> FS
    b --> FS
    FS --> x
    
    U --> BS
    b --> BS
    BS --> x
```

Sources: [lib/linalg.dx:188-202]()

These substitution algorithms are fundamental building blocks used in more complex solvers like LU decomposition.

### Linear System Solver and Matrix Inversion

The general linear system solver combines LU decomposition with forward and backward substitution:

```mermaid
flowchart TB
    subgraph "Linear System Solver"
        solve["solve\nSolves Ax = b"]
    end
    
    subgraph "Matrix Inversion"
        invert["invert\nComputes A⁻¹"]
    end
    
    subgraph "Implementation"
        lu["LU Decomposition\nA = PLU"]
        fs["Forward Substitution\nLy = Pb"]
        bs["Backward Substitution\nUx = y"]
    end
    
    solve --> lu
    lu --> fs
    fs --> bs
    bs --> solve
    
    invert --> solve
```

Sources: [lib/linalg.dx:322-333]()

The matrix inversion function `invert` is implemented by solving the system `AX = I` where `I` is the identity matrix.

### Determinant Calculation

The library provides two ways to calculate determinants:

```mermaid
flowchart TB
    subgraph "Determinant Functions"
        det["determinant\nComputes |A|"]
        sld["sign_and_log_determinant\nComputes sign(|A|) and log(|A|)"]
    end
    
    subgraph "Implementation"
        lu["LU Decomposition\nA = PLU"]
        prod["Product of diagonal elements\n× permutation sign"]
    end
    
    det --> lu
    lu --> prod
    prod --> det
    
    sld --> lu
    lu --> prod
    prod --> sld
```

Sources: [lib/linalg.dx:335-344]()

The `sign_and_log_determinant` function is particularly useful for numerical stability when working with matrices that have very large or very small determinants.

## Matrix Decompositions

### Cholesky Decomposition

The Cholesky decomposition factorizes a symmetric positive-definite matrix `A` into `LL^T`:

```mermaid
flowchart TB
    subgraph "Cholesky Decomposition"
        chol["chol\nA = LL^T"]
    end
    
    subgraph "Input"
        A["Symmetric Positive-Definite Matrix\nn=>n=>Float"]
    end
    
    subgraph "Output"
        L["Lower Triangular Matrix\nLowerTriMat n Float"]
    end
    
    A --> chol
    chol --> L
```

Sources: [lib/linalg.dx:215-230]()

The implementation uses a standard algorithm that computes the elements of `L` row by row.

### LU Decomposition

The LU decomposition factorizes a matrix `A` into `PLU` where `P` is a permutation matrix, `L` is lower triangular, and `U` is upper triangular:

```mermaid
flowchart TB
    subgraph "LU Decomposition"
        lu["lu\nA = PLU"]
    end
    
    subgraph "Input"
        A["Square Matrix\nn=>n=>Float"]
    end
    
    subgraph "Implementation"
        pivotize["pivotize\nComputes row permutation P"]
        factorize["Factorization\nComputes L and U"]
    end
    
    subgraph "Output"
        L["Lower Triangular Matrix\nLowerTriMat n Float"]
        U["Upper Triangular Matrix\nUpperTriMat n Float"]
        P["Permutation Matrix\nPermutation n"]
    end
    
    A --> lu
    lu --> pivotize
    pivotize --> factorize
    factorize --> L
    factorize --> U
    pivotize --> P
```

Sources: [lib/linalg.dx:263-318]()

The implementation first computes a pivot permutation to improve numerical stability, then performs the factorization to obtain `L` and `U`.

## Permutations

The library includes a representation for permutations along with operations to apply them:

```mermaid
flowchart TB
    subgraph "Permutation Type"
        P["Permutation(n|Ix)\np: n=>n\nsign: PermutationSign"]
    end
    
    subgraph "Permutation Operations"
        AP["apply_permutation\nApplies permutation to a vector"]
        IP["identity_permutation\nCreates identity permutation"]
        SP["swap_in_place\nSwaps two elements"]
    end
    
    subgraph "Usage in Algorithms"
        pivotize["pivotize\nComputes optimal permutation\nfor numerical stability"]
    end
    
    P --> AP
    IP --> P
    SP --> P
    P --> pivotize
```

Sources: [lib/linalg.dx:232-262]()

Permutations are represented as a struct containing both the mapping and the sign of the determinant, which is useful for determinant calculations.

## Additional Linear Algebra Operations

The library also provides:

- `matrix_power`: Efficiently computes integer powers of matrices
- `trace`: Calculates the sum of diagonal elements of a matrix
- `skew_symmetric_prod`: Specialized product for skew-symmetric matrices

Sources: [lib/linalg.dx:346-350](), [lib/linalg.dx:179-186]()

## Example Usage

The linear algebra library can be used for various numerical computations. Here are some example use cases demonstrated in the tests:

```
# Compute matrix inverse
mat = [[11.,9.,24.,2.],[1.,5.,2.,6.],[3.,17.,18.,1.],[2.,5.,7.,1.]]
inverted_mat = invert mat

# Solve linear system
v = [1., 2., 3., 4.]
x = solve mat v

# Calculate determinant
det_value = determinant mat
(sign, log_det) = sign_and_log_determinant mat

# Compute matrix powers
mat_squared = matrix_power mat 2
```

Sources: [tests/linalg-tests.dx:10-35]()

The library also supports automatic differentiation through these operations, as demonstrated by the gradient tests for determinant calculation.

Sources: [tests/linalg-tests.dx:42-48]()

## Integration with Other Libraries

The linear algebra library serves as a foundation for other numerical algorithms in Dex:

- It's used in the FFT implementation for certain matrix operations
- Neural network libraries rely on these operations for operations like matrix multiplication
- Statistical methods use linear algebra operations for covariance matrices and multivariate distributions

The interface is designed to work with Dex's type system, particularly taking advantage of dependent types to enforce constraints at compile time.

---

# Page: Visualization and Plotting

# Visualization and Plotting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/diagram.dx](lib/diagram.dx)
- [lib/plot.dx](lib/plot.dx)
- [lib/png.dx](lib/png.dx)
- [src/lib/Actor.hs](src/lib/Actor.hs)
- [src/lib/IncState.hs](src/lib/IncState.hs)
- [src/lib/Live/Eval.hs](src/lib/Live/Eval.hs)
- [src/lib/Live/Web.hs](src/lib/Live/Web.hs)
- [src/lib/RenderHtml.hs](src/lib/RenderHtml.hs)
- [src/lib/SourceIdTraversal.hs](src/lib/SourceIdTraversal.hs)
- [static/dynamic.html](static/dynamic.html)
- [static/index.ts](static/index.ts)
- [static/style.css](static/style.css)

</details>



This document describes Dex's visualization and plotting capabilities, which enable users to create various types of graphics and plots directly within Dex programs. The system provides both low-level vector graphics primitives and higher-level plotting abstractions, with support for interactive display in notebooks and web interfaces.

## Overview

Dex's visualization system is organized in multiple layers, from low-level vector graphics to high-level plotting functions:

```mermaid
flowchart TB
    subgraph "Visualization Architecture"
        direction TB
        
        PNG["PNG Module
        (png.dx)"]
        
        Diagram["Diagram Module
        (diagram.dx)"]
        
        Plot["Plot Module
        (plot.dx)"]
        
        RenderHTML["Render HTML
        (RenderHtml.hs)"]
        
        WebInterface["Web Interface
        (Live/Web.hs)"]
        
        Diagram --> Plot
        PNG --> Plot
        Plot --> RenderHTML
        PNG --> RenderHTML
        RenderHTML --> WebInterface
    end
```

Sources: [lib/diagram.dx:1-118](), [lib/plot.dx:1-10](), [lib/png.dx:1-20](), [src/lib/RenderHtml.hs:10-30](), [src/lib/Live/Web.hs:7-30]()

## Vector Graphics Foundation

The core of Dex's visualization system is built on vector graphics primitives defined in the `diagram.dx` library.

### Core Data Types

```mermaid
classDiagram
    class Point {
        x: Float
        y: Float
    }
    
    class Geom {
        <<enum>>
        PointGeom
        Circle(Float)
        Rectangle(Float, Float)
        Line(Point)
        Text(String)
    }
    
    class GeomStyle {
        fillColor: Maybe HtmlColor
        strokeColor: Maybe HtmlColor
        strokeWidth: Int
    }
    
    class Diagram {
        val: List Object
    }
    
    class Object {
        <<tuple>>
        GeomStyle
        Point
        Geom
    }
    
    Diagram "1" *-- "*" Object: contains
    Object *-- "1" GeomStyle: has
    Object *-- "1" Point: has
    Object *-- "1" Geom: has
```

Sources: [lib/diagram.dx:5-45]()

### Basic Shapes and Operations

The diagram library provides functions to create basic shapes:

- `point_diagram`: Creates a point at the origin
- `circle`: Creates a circle with given radius
- `rect`: Creates a rectangle with specified width and height
- `line`: Creates a line from origin to specified point
- `text`: Creates text at the origin

These shapes can be transformed and styled using:

- Transformations: `scale`, `flip_y`, `move_xy`
- Styling: `set_fill_color`, `set_stroke_color`, `set_stroke_width`
- Composition: `<>` (Monoid instance to combine diagrams)

Sources: [lib/diagram.dx:46-115]()

### SVG Rendering

Diagrams can be rendered to SVG strings for display in HTML:

```mermaid
flowchart LR
    Diagram --> BoundingBox["compute_bounds()"]
    BoundingBox --> SVG["render_svg()"]
    Diagram --> GeomRender["render_geom()"]
    GeomRender --> SVG
```

Sources: [lib/diagram.dx:117-276]()

## Plotting Library

Built on top of the diagram library, `plot.dx` provides higher-level plotting capabilities.

### Plotting Architecture

```mermaid
classDiagram
    class Scale~a~ {
        mapping: (a) -> Maybe Float
        range: List(CompactSet Float)
    }
    
    class ScaledData~n a~ {
        scale: Scale a
        dat: n => a
    }
    
    class Plot~n a b c~ {
        xs: ScaledData n a
        ys: ScaledData n b
        cs: ScaledData n c
    }
    
    class CompactSet~a~ {
        <<enum>>
        Interval(a, a)
        Singleton(a)
    }
    
    Plot *-- "1" ScaledData: xs
    Plot *-- "1" ScaledData: ys
    Plot *-- "1" ScaledData: cs
    ScaledData *-- "1" Scale: scale
    Scale *-- "*" CompactSet: range
```

Sources: [lib/plot.dx:6-22]()

### Scales and Data Mapping

Scales map data values to plot coordinates:

- `unit_interval_scale`: Maps values in the range [0,1]
- `float_scale`: Maps values in a specific range to [0,1]
- `auto_scale`: Automatically creates a scale based on data min/max

Sources: [lib/plot.dx:26-42](), [lib/plot.dx:85-91]()

### Plot Types

The library supports several plot types:

- `xy_plot`: Plots data on x and y axes
- `xyc_plot`: Same as xy_plot with color data
- `y_plot`: Plots y values against their indices

For heatmaps:
- `matshow`: Displays a matrix as a heatmap image

Sources: [lib/plot.dx:103-132]()

## Image Rendering

The `png.dx` library provides functionality for rendering images as PNG data.

### PNG Encoding

```mermaid
flowchart LR
    ImageData["n=>m=>(Fin 3)=>Word8"] --> MakePNG["make_png()"]
    MakePNG --> EncodePNG["encodePNG (FFI)"]
    EncodePNG --> Base64["base64_encode()"]
    Base64 --> HTMLImg["img_to_html()"]
```

Sources: [lib/png.dx:107-141]()

### Key Functions

- `make_png`: Converts array of RGB values to PNG data
- `float_to_8bit`: Converts float values [0,1] to 8-bit integers [0,255]
- `imshow`: Renders a 3D array as an image in HTML
- `imseqshow`: Renders a sequence of images as an animated GIF

Sources: [lib/png.dx:131-143]()

## HTML Rendering and Web Interface

Dex provides a web interface for interactive visualization rendering.

### Rendering Pipeline

```mermaid
flowchart TB
    subgraph "Evaluation and Rendering"
        direction TB
        
        EvalFileNI["evalFileNonInteractive()"]
        RenderResults["renderResults()"]
        RenderHTML["renderStandaloneHTML()"]
        
        EvalFileNI --> RenderResults
        RenderResults --> RenderHTML
    end
    
    subgraph "Web Server"
        direction TB
        
        WatchEval["watchAndEvalFile()"]
        ServeResults["serveResults()"]
        ResultStream["resultStream()"]
        
        WatchEval --> ServeResults
        ServeResults --> ResultStream
    end
    
    subgraph "Client-Side"
        direction TB
        
        JsRender["render() (JavaScript)"]
        ProcessUpdates["processUpdates()"]
        AddHTMLResult["addHTMLResult()"]
        
        JsRender --> ProcessUpdates
        ProcessUpdates --> AddHTMLResult
    end
    
    ResultStream --> JsRender
    RenderHTML --> WebOutput["Web Output"]
```

Sources: [src/lib/RenderHtml.hs:59-300](), [src/lib/Live/Web.hs:27-75](), [static/index.ts:234-242]()

### Server Components

- `runWeb`: Starts a web server to display Dex visualizations
- `generateHTML`: Generates standalone HTML files with embedded visualizations
- `serveResults`: Serves visualization results over HTTP

Sources: [src/lib/Live/Web.hs:27-46]()

### Client-Side Rendering

The client-side JavaScript:
- Receives streaming updates from the server
- Processes HTML and SVG content
- Displays the visualizations with interactive features

Sources: [static/index.ts:346-367]()

## Examples of Use

### Basic Vector Graphics

In `diagram.dx`, diagrams can be composed using the monoid instance:

```
mydiagram : Diagram = (
   (circle 7.0 | move_xy(20.0, 20.0) | set_fill_color blue | set_stroke_color red)
<> (circle 5.0 | move_xy(40.0, 41.0))
<> (rect  10.0 20.0 | move_xy(5.0, 10.0) | set_stroke_color red)
<> (text "types are good" | move_xy(30.0, 10.0) | set_stroke_color green)
<> (point_diagram | move_xy(15.0, 5.0) | set_stroke_color red)
)
```

Sources: [lib/diagram.dx:254-263]()

### Plotting Example

In `plot.dx`, users can create plots from data arrays:

```
xs = linspace (Fin 100) 0. 1.0
:html showPlot $ xycPlot xs xs xs
```

Sources: [lib/plot.dx:118-119]()

### Image Display

In `png.dx`, images can be displayed directly:

```
imshow(img) # For a single image
imseqshow(imgs) # For an animated sequence
```

Sources: [lib/png.dx:139-143]()

## Integration with Web Interface

The integration between plotting and the web interface enables interactive visualization:

### HTML Generation

```mermaid
flowchart TD
    ModuleEval["Module Evaluation"] --> Outputs["Render Outputs"]
    Outputs --> RenderedOutput["RenderedOutput"]
    RenderedOutput --> RenderedHTMLOut["RenderedHtmlOut"]
    RenderedHTMLOut --> HTML["HTML Display"]
    
    RenderedOutput --> RenderedTextOut["RenderedTextOut"]
    RenderedOutput --> RenderedError["RenderedError"]
    
    Plotting["Plotting Functions 
    (plot.dx)"] --> RenderedHTMLOut
    SVG["SVG Rendering 
    (diagram.dx)"] --> RenderedHTMLOut
    PNG["PNG Rendering 
    (png.dx)"] --> RenderedHTMLOut
```

Sources: [src/lib/RenderHtml.hs:134-136](), [src/lib/Live/Eval.hs:234-242](), [src/lib/Live/Web.hs:62-75]()

### Web UI Component

The web UI displays visualization results in an HTML container:

- `main-output`: The main container for output
- `cell`: A block of Dex code and its outputs
- `contents`: Contains both source code and results
- `html-result`: Contains HTML visualizations

Sources: [static/style.css:15-17](), [static/style.css:47-63](), [static/index.ts:130-146]()

## Summary

Dex's visualization system provides a comprehensive set of tools for creating vector graphics, plots, and images, with seamless integration into a web-based development environment. The layered architecture allows users to work at different abstraction levels, from low-level vector primitives to high-level plotting functions, all with a consistent interface.

---

# Page: Parsers and Text Processing

# Parsers and Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/fft.dx](lib/fft.dx)
- [lib/linalg.dx](lib/linalg.dx)
- [lib/netpbm.dx](lib/netpbm.dx)
- [lib/parser.dx](lib/parser.dx)
- [lib/set.dx](lib/set.dx)
- [tests/linalg-tests.dx](tests/linalg-tests.dx)
- [tests/parser-combinator-tests.dx](tests/parser-combinator-tests.dx)
- [tests/trig-tests.dx](tests/trig-tests.dx)

</details>



This document provides a comprehensive overview of Dex's parser combinator library and text processing utilities. The parser combinators in Dex allow for building complex parsers from simple building blocks, enabling parsing of structured text, configuration files, data formats, and domain-specific languages.

## Parser Combinator Library Architecture

The Dex parser library follows a combinator-based approach to parsing, where simple parsers are composed to create more complex ones. This design offers modularity, composability, and a declarative style for handling text input.

```mermaid
flowchart TD
    subgraph "Core Parser Type"
        ParserType["Parser a
        (Enum wrapping a function)"] 
        ParserHandle["ParserHandle
        (Input, Position)"]
    end

    subgraph "Primitive Parsers"
        pChar["p_char
        (Match specific char)"]
        pEOF["p_eof
        (Match end of input)"]
        parseAny["parse_any
        (Consume any char)"]
    end

    subgraph "Combinators"
        alt["Alternative (<|>)
        (Try first, then second)"]
        try["try
        (Attempt with backtracking)"]
        optional["optional
        (Match zero or one)"]
    end

    subgraph "Derived Parsers"
        parseMany["parse_many
        (Zero or more matches)"]
        parseSome["parse_some
        (One or more matches)"]
        parseInt["parse_int
        (Parse integer)"]
        bracketed["bracketed
        (Between delimiters)"]
    end

    subgraph "Execution"
        runParser["run_parser
        (Run with EOF check)"]
        runParserPartial["run_parser_partial
        (Run without EOF check)"]
    end

    ParserType --> pChar
    ParserType --> pEOF
    ParserType --> parseAny
    
    pChar --> alt
    pEOF --> alt
    parseAny --> alt
    
    alt --> try
    try --> optional
    
    optional --> parseMany
    optional --> parseSome
    parseMany --> parseInt
    parseMany --> bracketed
    
    ParserHandle --> runParser
    ParserHandle --> runParserPartial
    ParserType --> runParser
    ParserType --> runParserPartial
```

Sources: [lib/parser.dx:22-30](), [lib/parser.dx:40-61](), [lib/parser.dx:68-90](), [lib/parser.dx:93-139](), [lib/parser.dx:31-39](), [lib/parser.dx:62-67]()

### Core Parser Type and Execution Model

The parser library is built around a core `Parser` type which encapsulates the parsing logic:

```mermaid
flowchart LR
    subgraph "Parser Execution Flow"
        input["Input String"] --> ParserHandle
        ParserHandle --> Parser["Parser a"]
        Parser --> execParser["parse
        (Execute parser)"]
        execParser --> res["Result: {Except, State} a"]
        res --> Success["Success: a"]
        res --> Failure["Failure: Exception"]
    end
```

The core of the parser library is the `Parser` enum that wraps a function taking a `ParserHandle` and returning a result of type `a`:

```
enum Parser(a:Type) =
  MkParser((given(h:Heap), ParserHandle h )-> {Except, State h} a)
```

The `ParserHandle` struct contains the input string and a reference to the current position:

```
struct ParserHandle(h:Heap) =
  input: String
  offset: Ref h Nat
```

Parsers are executed using the `parse` function, which applies a parser to a `ParserHandle`:

```
def parse(handle:ParserHandle h, parser:Parser a) -> {Except, State h} a
```

Sources: [lib/parser.dx:24-30](), [lib/parser.dx:31-39]()

### Primitive Parsers

The library provides several primitive parsers that form the foundation of more complex parsing logic:

| Parser | Description | Function Signature |
|--------|-------------|-------------------|
| `p_char` | Matches a specific character | `def p_char(c:Char) -> Parser ()` |
| `p_eof` | Matches the end of input | `def p_eof() ->> Parser ()` |
| `parse_any` | Consumes and returns any character | `def parse_any() ->> Parser Char` |
| `parse_anything_but` | Matches any character except a specified one | `def parse_anything_but(c:Char) -> Parser Char` |

Sources: [lib/parser.dx:43-81]()

### Parser Combinators

Combinators allow parsers to be composed into more complex parsers:

| Combinator | Description | Function Signature |
|------------|-------------|-------------------|
| `<\|>` | Alternative: tries first parser, then second if first fails | `def (<\|>)(p1:Parser a, p2:Parser a) -> Parser a` |
| `returnP` | Creates a parser that always succeeds with a value | `def returnP(x:a) -> Parser a` |
| `try` | Attempts a parser with backtracking on failure | `def try(parser:Parser a) -> Parser a` |

Sources: [lib/parser.dx:52-61](), [lib/parser.dx:82-90]()

### Derived Parsers

The library includes several higher-level parsers built from the primitives and combinators:

| Parser | Description | Function Signature |
|--------|-------------|-------------------|
| `parse_digit` | Parses a digit (0-9) | `def parse_digit() ->> Parser Int` |
| `optional` | Parses zero or one occurrence of a parser | `def optional(p:Parser a) -> Parser (Maybe a)` |
| `parse_many` | Parses zero or more occurrences of a parser | `def parse_many(parser:Parser a) -> Parser (List a)` |
| `parse_some` | Parses one or more occurrences of a parser | `def parse_some(parser:Parser a) -> Parser (List a)` |
| `parse_unsigned_int` | Parses an unsigned integer | `def parse_unsigned_int() ->> Parser Int` |
| `parse_int` | Parses a signed integer | `def parse_int() ->> Parser Int` |
| `bracketed` | Parses content between two delimiters | `def bracketed(l:Parser (), r:Parser (), body:Parser a) -> Parser a` |
| `parens` | Parses content within parentheses | `def parens(parser:Parser a) -> Parser a` |

Sources: [lib/parser.dx:93-139]()

## Using the Parser Library

### Basic Parsing Examples

Here's how to use the parser library for basic text parsing:

1. **Parse a specific character sequence**:
   ```
   parseABC : Parser () = MkParser \h.
     parse h $ p_char 'A'
     parse h $ p_char 'B'
     parse h $ p_char 'C'
   ```

2. **Parse alternative values**:
   ```
   def parseTF() ->> Parser Bool =
     parseT <|> parseF
   ```

3. **Parse integers**:
   ```
   run_parser "1389" $ parse_int
   ```

Sources: [tests/parser-combinator-tests.dx:4-19](), [tests/parser-combinator-tests.dx:21-31](), [tests/parser-combinator-tests.dx:47-54]()

### Building Complex Parsers

Complex parsers can be created by combining simpler ones:

1. **Parse sequences of values**:
   ```
   def parserTFTriple() ->> Parser (Fin 3=>Bool) = MkParser \h.
     for i. parse h parseTF
   ```

2. **Parse repeated patterns**:
   ```
   run_parser "TTFFTT" $ parse_many parseTF
   ```

3. **Parse delimited content**:
   ```
   parens(parse_int)  # Parses an integer inside parentheses
   ```

Sources: [tests/parser-combinator-tests.dx:32-42](), [lib/parser.dx:137-139]()

### Error Handling and Backtracking

The parser library provides mechanisms for error handling and backtracking:

1. **Attempting parsers with `try`**:
   The `try` combinator attempts to apply a parser and resets the input position if parsing fails.

2. **Alternative parsers with `<|>`**:
   The alternative operator tries the first parser, and if it fails, tries the second parser.

3. **Error propagation**:
   Parsing errors are propagated through the `Except` effect.

Sources: [lib/parser.dx:82-90](), [lib/parser.dx:52-58]()

## Text Processing Utilities

### String Splitting

The parser library includes a utility for splitting strings by a delimiter:

```
def split(space:Char, s:String) -> List String
```

This function splits a string by a specified character, removing any surrounding spaces:

```
split ' ' "   This is   a sentence.   "
> (AsList 4 ["This", "is", "a", "sentence."])
```

Sources: [lib/parser.dx:140-152](), [tests/parser-combinator-tests.dx:56-57]()

## Real-World Applications

### Image Format Parsing

The parser library is used to implement a loader for the PPM P6 image format:

```mermaid
flowchart TD
    subgraph "PPM P6 Parser Flow"
        inputFile["PPM File"] --> loadImage["load_image_p6"]
        loadImage --> readFile["read_file"]
        readFile --> runParser["run_parser_partial"]
        runParser --> parseP6["parse_p6"]
        
        subgraph "parse_p6 steps"
            header["Parse Header:
            - P6 magic number
            - Width, Height
            - Color depth"] 
            pixelData["Parse Pixel Data:
            - RGB values as Word8"]
            createImage["Create Image:
            MkImage(rows, cols, pixels)"]
        end
        
        parseP6 --> header
        header --> pixelData
        pixelData --> createImage
        createImage --> result["Result: Image"]
    end
```

The `netpbm.dx` library defines an `Image` type and a parser for the P6 format:

```
enum Image =
  MkImage(rows:Nat, cols:Nat, pixels:(Fin rows => Fin cols => Fin 3 => Word8))
```

The `parse_p6` parser reads the PPM header and pixel data:
1. Parse the P6 magic number
2. Parse width and height
3. Parse the color depth
4. Parse the pixel data as a 3D array of `Word8` values

The `load_image_p6` function reads a file and applies the parser:
```
def load_image_p6(filename:String) -> Maybe Image
```

Sources: [lib/netpbm.dx:7-34]()

## Performance Considerations

When using the parser library, consider the following performance aspects:

1. **Backtracking overhead**: Excessive use of `try` can lead to performance issues due to repeated parsing attempts.

2. **Input position handling**: The parser advances the input position as it consumes characters, which can be efficient for linear parsing but requires careful management for complex grammars.

3. **Memory usage**: Building complex parsers with many combinators can lead to increased memory usage due to parser composition overhead.

4. **Error recovery**: The current implementation uses exceptions for error handling, which can impact performance in error-prone parsing scenarios.

Sources: [lib/parser.dx:52-58](), [lib/parser.dx:82-90]()

## Summary

Dex's parser combinator library provides a powerful, flexible approach to text parsing and processing. By composing simple parsers into more complex ones, developers can create parsers for a wide range of formats and languages. The library's design follows functional programming principles, emphasizing composition, purity, and declarative style.

The library supports basic character parsing, alternatives, repetition, and specialized parsers for common patterns like numbers and delimited content. It also provides utilities for text processing like string splitting.

Real-world applications demonstrate the library's capabilities, such as parsing image formats and structured text.

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/brownian_motion.dx](examples/brownian_motion.dx)
- [examples/ctc.dx](examples/ctc.dx)
- [examples/latex.dx](examples/latex.dx)
- [examples/linear-maps.dx](examples/linear-maps.dx)
- [examples/mandelbrot.dx](examples/mandelbrot.dx)
- [examples/manifold-gradients.dx](examples/manifold-gradients.dx)
- [examples/mcmc.dx](examples/mcmc.dx)
- [examples/mcts.dx](examples/mcts.dx)
- [examples/md.dx](examples/md.dx)
- [examples/nn.dx](examples/nn.dx)
- [examples/ode-integrator.dx](examples/ode-integrator.dx)
- [examples/particle-swarm-optimizer.dx](examples/particle-swarm-optimizer.dx)
- [examples/pi.dx](examples/pi.dx)
- [examples/quaternions.dx](examples/quaternions.dx)
- [examples/raytrace.dx](examples/raytrace.dx)
- [examples/regression.dx](examples/regression.dx)
- [examples/rejection-sampler.dx](examples/rejection-sampler.dx)
- [examples/sierpinski.dx](examples/sierpinski.dx)
- [lib/sort.dx](lib/sort.dx)
- [lib/stats.dx](lib/stats.dx)
- [tests/serialize-tests.dx](tests/serialize-tests.dx)
- [tests/set-tests.dx](tests/set-tests.dx)
- [tests/show-tests.dx](tests/show-tests.dx)
- [tests/sort-tests.dx](tests/sort-tests.dx)
- [tests/stats-tests.dx](tests/stats-tests.dx)

</details>



This page provides an overview of the example applications available in the Dex codebase. These examples demonstrate the capabilities of Dex across various domains, from machine learning and simulation to optimization and mathematical modeling. Each example highlights different aspects of Dex's functionality, including automatic differentiation, array programming, type system features, and more.

## Overview of Example Applications

Dex includes a diverse set of example applications that showcase its strengths in numerical and scientific computing:

| Category | Applications |
| --- | --- |
| **Machine Learning** | Neural Networks, Connectionist Temporal Classification, Monte Carlo Tree Search |
| **Optimization** | Particle Swarm Optimizer, Regression |
| **Physics Simulations** | Molecular Dynamics, Ray Tracing |
| **Statistical Methods** | MCMC, Rejection Sampling, Monte Carlo Pi Estimation |
| **Visualization** | Mandelbrot Set, Sierpinski Triangle |
| **Differential Equations** | ODE Integrator |
| **Linear Algebra & Geometry** | Linear Maps, Quaternions, Manifold Gradients |

## Domain-Specific Applications Diagram

```mermaid
flowchart TB
    subgraph "Machine Learning"
        NN["Neural Networks (nn.dx)"]
        CTC["Connectionist Temporal\nClassification (ctc.dx)"]
        MCTS["Monte Carlo Tree Search\n(mcts.dx)"]
    end
    
    subgraph "Optimization"
        PSO["Particle Swarm Optimizer\n(particle-swarm-optimizer.dx)"]
        REG["Regression (regression.dx)"]
    end
    
    subgraph "Physics Simulations"
        MD["Molecular Dynamics\n(md.dx)"]
        RT["Ray Tracing\n(raytrace.dx)"]
    end
    
    subgraph "Statistical Methods"
        MCMC["Markov Chain Monte Carlo\n(mcmc.dx)"]
        RS["Rejection Sampling\n(rejection-sampler.dx)"]
        MCP["Monte Carlo Pi\n(pi.dx)"]
    end
    
    subgraph "Visualization"
        MANDEL["Mandelbrot Set\n(mandelbrot.dx)"]
        SIERP["Sierpinski Triangle\n(sierpinski.dx)"]
    end
    
    subgraph "Differential Equations"
        ODE["ODE Integrator\n(ode-integrator.dx)"]
        BM["Brownian Motion\n(brownian_motion.dx)"]
    end
    
    subgraph "Linear Algebra & Geometry"
        QUAT["Quaternions\n(quaternions.dx)"]
        MG["Manifold Gradients\n(manifold-gradients.dx)"]
        LM["Linear Maps\n(linear-maps.dx)"]
    end
```

Sources: [examples/nn.dx](), [examples/ctc.dx](), [examples/mcts.dx](), [examples/particle-swarm-optimizer.dx](), [examples/regression.dx](), [examples/md.dx](), [examples/raytrace.dx](), [examples/mcmc.dx](), [examples/rejection-sampler.dx](), [examples/pi.dx](), [examples/mandelbrot.dx](), [examples/sierpinski.dx](), [examples/ode-integrator.dx](), [examples/brownian_motion.dx](), [examples/quaternions.dx](), [examples/manifold-gradients.dx](), [examples/linear-maps.dx]()

## Machine Learning Applications

### Neural Networks

The neural network example demonstrates implementing neural network architectures in Dex, including:

- Basic layer abstractions (`Layer` struct)
- Dense and convolutional layers
- A simple point classifier
- A LeNet architecture for image classification
- Training with minibatch SGD

The implementation leverages Dex's automatic differentiation for computing gradients during training.

```mermaid
flowchart TB
    subgraph "Neural Network Components (nn.dx)"
        Layer["struct Layer\n(Line 11-14)"]
        DenseLayer["struct DenseParams\n(Line 19-22)"]
        CNNLayer["struct CNNParams\n(Line 48-51)"]
        SimpleModel["def simple\n(Line 109-121)"]
        LeNet["def lenet\n(Line 178-199)"]
        TrainClass["def trainClass\n(Line 135-156)"]
    end
    
    Layer --> DenseLayer
    Layer --> CNNLayer
    DenseLayer --> SimpleModel
    CNNLayer --> LeNet
    SimpleModel --> TrainClass
    LeNet --> TrainClass
```

Sources: [examples/nn.dx:6-199]()

### Connectionist Temporal Classification (CTC)

The CTC implementation showcases:

- Custom index sets with `FenceAndPosts` and `AllButFirst` to handle sequence alignment
- Dynamic programming for computing sequence probabilities
- Log-space probability calculations to prevent numerical issues

CTC is used for training sequence models (like speech recognition) on unaligned data by marginalizing over all possible alignments.

Sources: [examples/ctc.dx:1-195]()

### Monte Carlo Tree Search

The MCTS implementation demonstrates:

- Tree representation and traversal for game-playing algorithms
- UCT (Upper Confidence bound for Trees) for balancing exploration and exploitation
- Application to the "Count21" game as a demonstration

This algorithm forms the basis of modern game-playing AI systems like AlphaGo.

Sources: [examples/mcts.dx:1-313]()

## Optimization Applications

### Particle Swarm Optimizer

The particle swarm optimizer provides:

- A nature-inspired optimization algorithm that simulates a swarm of particles
- Configurable hyperparameters for exploration vs. exploitation balance
- Application to the Rosenbrock function as a test case

This example shows how Dex can implement vector-based optimization algorithms concisely.

```mermaid
flowchart TB
    subgraph "Particle Swarm Optimizer Implementation"
        Optimize["def optimize\n(Line 56-97)"]
        OptStep["optimStep function\n(Line 67-86)"]
        RandInit["Random initialization\n(Line 87-94)"]
        MinByFst["def minbyfst\n(Line 32)"]
    end
    
    subgraph "Rosenbrock Test Function"
        Rosenbrock["def rosenbrock\n(Line 5-6)"]
        Rosenbrock2["def rosenbrock2\n(Line 10-13)"]
    end
    
    subgraph "Helper Functions"
        RandBounded["def randBounded\n(Line 39-40)"]
    end
    
    Rosenbrock --> Rosenbrock2
    Rosenbrock2 --> Optimize
    RandBounded --> RandInit
    MinByFst --> OptStep
    RandInit --> Optimize
    OptStep --> Optimize
```

Sources: [examples/particle-swarm-optimizer.dx:5-114]()

### Regression

The regression example demonstrates:

- Basis function regression for curve fitting
- A conjugate gradient solver for linear systems
- Synthetic data generation and model evaluation

The example shows how Dex can implement fundamental machine learning algorithms with clean, mathematical code.

Sources: [examples/regression.dx:1-86]()

## Physics Simulations

### Molecular Dynamics

The molecular dynamics simulation showcases:

- Physical spaces (free, periodic boundary conditions)
- Energy functions for particle interactions
- FIRE (Fast Inertial Relaxation Engine) descent for energy minimization
- Neighbor list optimization for efficient computation
- Visualization of 2D particle systems

```mermaid
flowchart TB
    subgraph "Molecular Dynamics Concepts vs. Code Entities"
        ForceField["Force Field"] ---|"implemented as"| SoftSphere["def soft_sphere\n(Line 67-70)"]
        Energy["Potential Energy"] ---|"implemented as"| PairEnergy["def pair_energy\n(Line 80-86)"]
        Minimization["Energy Minimization"] ---|"implemented as"| FireDescent["struct FireDescentState\n(Line 92-98)"]
        Minimization ---|"implemented as"| FireInit["def fire_descent_init\n(Line 100-111)"]
        Minimization ---|"implemented as"| FireStep["def fire_descent_step\n(Line 112-161)"]
        Neighbors["Neighbor Lists"] ---|"implemented as"| CellTable["def cell_table\n(Line 331-338)"]
        Neighbors ---|"implemented as"| NeighborList["def neighbor_list\n(Line 422-432)"]
        Periodic["Periodic Boundaries"] ---|"implemented as"| PeriodicDisp["def periodic_displacement\n(Line 55-56)"]
        Simulation["Simulation"] ---|"implemented as"| SimulateFunc["def simulate\n(Line 545-571)"]
    end
```

Sources: [examples/md.dx:9-685]()

### Ray Tracing

The ray tracer implements:

- A physically-based rendering system for 3D scenes
- Ray-object intersection calculations
- Material and light modeling with reflections
- Monte Carlo sampling for global illumination
- Scene description with various object types

```mermaid
flowchart TB
    subgraph "Ray Tracing Components"
        Ray["struct Ray\n(Line 113-116)"]
        Objects["enum ObjectGeom\n(Line 95-98)"]
        Surface["enum Surface\n(Line 100-102)"]
        Scene["struct Scene\n(Line 125-126)"]
        Camera["struct Camera\n(Line 256-261)"]
    end
    
    subgraph "Core Algorithms"
        RayMarch["def raymarch\n(Line 172-204)"]
        Trace["def trace\n(Line 236-253)"]
        TakePicture["def takePicture\n(Line 275-286)"]
    end
    
    Ray --> RayMarch
    Objects --> RayMarch
    Surface --> Trace
    RayMarch --> Trace
    Scene --> TakePicture
    Camera --> TakePicture
    Trace --> TakePicture
```

Sources: [examples/raytrace.dx:1-332]()

## Statistical Methods

### Markov Chain Monte Carlo (MCMC)

The MCMC implementation provides:

- A general framework for MCMC sampling
- Metropolis-Hastings algorithm
- Hamiltonian Monte Carlo (HMC)
- Application to multivariate normal distributions

This example highlights Dex's capabilities for statistical algorithms and gradient-based sampling methods.

Sources: [examples/mcmc.dx:1-123]()

### Rejection Sampling

The rejection sampler shows:

- Implementation of the rejection sampling algorithm
- Application to sampling from a Binomial distribution
- Comparison with alternative sampling methods (inversion sampling)

This example demonstrates probabilistic sampling techniques in Dex.

Sources: [examples/rejection-sampler.dx:1-87]()

### Monte Carlo Pi Estimation

This example demonstrates:

- Area-based Monte Carlo estimation of π
- Average value estimation approach
- Analysis of estimation variance

The implementation shows how simple Monte Carlo methods can be expressed in Dex.

Sources: [examples/pi.dx:1-36]()

## Visualization Applications

### Mandelbrot Set

The Mandelbrot set visualization shows:

- Complex number operations in Dex
- The escape time algorithm for determining if a point is in the set
- Grid-based evaluation for visualization

This example demonstrates how mathematical visualizations can be implemented concisely.

Sources: [examples/mandelbrot.dx:1-30]()

### Sierpinski Triangle

The Sierpinski triangle example:

- Implements the "Chaos Game" algorithm for generating the fractal
- Demonstrates iterative function systems
- Shows how to create visualizations of mathematical objects

Sources: [examples/sierpinski.dx:1-25]()

## Dex Features Utilized Across Examples

The following diagram shows how different Dex language features are utilized across the example applications:

```mermaid
flowchart TB
    subgraph "Dex Features"
        AD["Automatic\nDifferentiation"]
        AP["Array\nProgramming"]
        TS["Type System"]
        LA["Linear Algebra"]
        ST["State Monad"]
        PC["Parallel\nCapabilities"]
        VIS["Visualization"]
    end
    
    NN["Neural Networks\n(nn.dx)"] --> AD
    NN --> AP
    NN --> TS
    
    MCMC["MCMC\n(mcmc.dx)"] --> AD
    MCMC --> ST
    
    MD["Molecular Dynamics\n(md.dx)"] --> PC
    MD --> ST
    MD --> AP
    
    RT["Ray Tracing\n(raytrace.dx)"] --> PC
    RT --> AP
    RT --> VIS
    
    ODE["ODE Integrator\n(ode-integrator.dx)"] --> AD
    ODE --> AP
    
    PSO["Particle Swarm\n(particle-swarm-optimizer.dx)"] --> AP
    PSO --> PC
    
    LM["Linear Maps\n(linear-maps.dx)"] --> TS
    LM --> LA
    
    QUAT["Quaternions\n(quaternions.dx)"] --> LA
    QUAT --> VIS
    
    MG["Manifold Gradients\n(manifold-gradients.dx)"] --> AD
    MG --> LA
```

Sources: [examples/nn.dx](), [examples/mcmc.dx](), [examples/md.dx](), [examples/raytrace.dx](), [examples/ode-integrator.dx](), [examples/particle-swarm-optimizer.dx](), [examples/linear-maps.dx](), [examples/quaternions.dx](), [examples/manifold-gradients.dx]()

## Differential Equations

### ODE Integrator

The ODE integrator provides:

- Implementation of the Dormand-Prince method with adaptive step size
- Runge-Kutta integration step
- Error estimation and step size adjustment
- Application to linear dynamics as an example

This implementation demonstrates how Dex can express numerical algorithms for differential equations concisely.

Sources: [examples/ode-integrator.dx:1-193]()

### Brownian Motion

The Brownian motion example demonstrates:

- Stateless, constant-memory sampling of Brownian paths
- Extension to multidimensional Brownian sheets
- Use of type classes to generalize across output dimensions
- Visualization of sample paths

This example showcases advanced type-level programming in Dex for stochastic processes.

Sources: [examples/brownian_motion.dx:1-182]()

## Linear Algebra and Geometry

### Linear Maps

The linear maps example demonstrates:

- Polymorphic operations on different types of linear maps
- Implementations for scalar, diagonal, triangular, and skew-symmetric maps
- Type classes for linear map operations
- Applications to Gaussian distributions and SDEs

This example shows how Dex's type system can be used to create generic algorithms over different mathematical structures.

Sources: [examples/linear-maps.dx:1-380]()

### Quaternions

The quaternions example provides:

- Implementation of quaternion algebra for 3D rotations
- Conversion between Euler angles and quaternions
- Visualization of 3D rotations using three.js integration
- Operations such as multiplication, conjugation, and inversion

Sources: [examples/quaternions.dx:1-288]()

### Manifold Gradients

This example shows:

- Generalization of Dex's differentiation to manifolds
- Definition of tangent spaces and exponential/logarithm maps
- Examples on the circle (S¹) and sphere (S²)
- Comparison with standard differentiation on Euclidean spaces

Sources: [examples/manifold-gradients.dx:1-302]()

## Conclusion

These example applications showcase the breadth and depth of what can be implemented in Dex. The language's combination of automatic differentiation, array programming, and expressive type system make it well-suited for scientific computing, machine learning, and mathematical modeling.

Each example demonstrates different aspects of Dex's capabilities, from its ability to represent complex mathematical structures to its support for high-performance numerical algorithms. These examples serve as both a learning resource for Dex programmers and a demonstration of the language's potential for real-world applications.

---

# Page: Neural Networks

# Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/latex.dx](examples/latex.dx)
- [examples/manifold-gradients.dx](examples/manifold-gradients.dx)
- [examples/mcts.dx](examples/mcts.dx)
- [examples/nn.dx](examples/nn.dx)
- [examples/quaternions.dx](examples/quaternions.dx)

</details>



This document provides an overview of the neural network functionality in Dex, focusing on the implementation patterns, layer abstractions, and training utilities. For information about the underlying automatic differentiation system that powers backpropagation in these networks, see [Automatic Differentiation](#4).

## Core Abstractions

At the heart of Dex's neural network implementation is the `Layer` abstraction, which provides a generic interface for all types of neural network layers:

```mermaid
classDiagram
    class "Layer" {
        +forward: (params, inp) -> out
        +init: (Key) -> params
    }
    note for "Layer" "Generic layer interface with\ntypes for input, output, and parameters"
```

The `Layer` struct is defined as:

```mermaid
flowchart LR
    subgraph "Layer Interface"
        direction TB
        L["struct Layer(inp:Type, out:Type, params:Type)"]
        F["forward : (params, inp) -> out"]
        I["init : (Key) -> params"]
        L --> F
        L --> I
    end
```

This abstraction allows layers to be composed together to form complete neural networks, with each layer responsible for:
1. Forward computation (`forward` function)
2. Parameter initialization (`init` function)

Sources: [examples/nn.dx:11-14]()

## Layer Implementations

### Dense Layer

The dense (fully connected) layer is implemented using the `DenseParams` struct and the `dense` function:

```mermaid
flowchart TD
    subgraph "Dense Layer"
        direction TB
        DP["DenseParams(a|Ix, b|Ix)"]
        W["weights : a=>b=>Float"]
        B["biases : b=>Float"]
        D["dense(a|Ix, b|Ix)"]
        F["forward: matrix multiply + bias"]
        I["init: random initialization"]
        
        DP --> W
        DP --> B
        D --> F
        D --> I
        F -.-> |"uses"| W
        F -.-> |"uses"| B
    end
```

The dense layer performs a matrix multiplication between the input and weights, followed by adding the bias vector:

```
forward(p:DenseParams a b, x:a=>Float) = p.biases + x .** p.weights
```

Dex provides mathematical instances for `DenseParams` including `Add`, `Sub`, `Arbitrary`, and `VSpace`, which enables operations like parameter updates during training.

Sources: [examples/nn.dx:19-44]()

### Convolutional Layer

Convolutional neural network (CNN) layers are implemented using the `CNNParams` struct and the `cnn` function, with the actual convolution performed by the `conv2d` function:

```mermaid
flowchart TD
    subgraph "CNN Implementation"
        direction TB
        CP["CNNParams(inc|Ix, outc|Ix, kw:Nat, kh:Nat)"]
        W["weights: outc=>inc=>Fin kh=>Fin kw=>Float"]
        B["biases: outc=>Float"]
        
        C2D["conv2d function"]
        CNN["cnn function"]
        
        CP --> W
        CP --> B
        CNN --> |"uses"| C2D
        C2D --> |"implements"| CO["2D convolution operation"]
    end
```

The `conv2d` function implements a standard 2D convolution, which slides a kernel over the input feature map and computes dot products. The `cnn` function wraps this operation in the `Layer` interface.

Sources: [examples/nn.dx:48-77]()

### Pooling Operations

Pooling layers reduce the spatial dimensions of feature maps. Dex provides functions for pooling operations:

```mermaid
flowchart LR
    subgraph "Pooling Operations"
        direction TB
        S["split: Reshape array"]
        IT["imtile: Tile images"]
        MP["meanpool: Average pooling"]
        
        S --> IT
        IT --> MP
    end
```

The `meanpool` function implements average pooling over rectangular regions of the input, which helps reduce dimensionality and provide translation invariance.

Sources: [examples/nn.dx:81-94]()

## Network Architectures

### Simple Point Classifier

Dex includes an example of a simple point classifier with a two-layer architecture:

```mermaid
flowchart LR
    subgraph "simple(h1|Ix) function"
        I["Input: Fin 2 => Float"]
        H["Hidden: h1 => Float"]
        O["Output: Fin 2 => Float"]
        
        I --> |"dense + relu"| H
        H --> |"dense + logsoftmax"| O
    end
```

This network demonstrates how to compose layers to create a complete neural network:

1. First dense layer followed by ReLU activation
2. Second dense layer followed by logsoftmax for classification

The `simple` function creates this network and returns a `Layer` object that can be trained.

Sources: [examples/nn.dx:109-121]()

### LeNet for Image Classification

A more complex example is the LeNet architecture for image classification:

```mermaid
flowchart LR
    subgraph "lenet(h1|Ix, h2|Ix, h3|Ix) function"
        I["Input: 1×28×28 Image"]
        C1["Conv Layer 1: h1 filters"]
        C2["Conv Layer 2: h2 filters"]
        P["Pooling Layer"]
        FC1["Dense Layer 1: h3 units"]
        FC2["Dense Layer 2: 10 units"]
        
        I --> |"cnn + relu"| C1
        C1 --> |"cnn + relu"| C2
        C2 --> |"meanpool"| P
        P --> |"dense + relu"| FC1
        FC1 --> |"dense + logsoftmax"| FC2
    end
```

The LeNet implementation demonstrates a classic CNN architecture for image classification:

1. Two convolutional layers, each followed by ReLU activation
2. Mean pooling to reduce dimensionality
3. Two dense layers with the final layer producing class probabilities

This network is suited for tasks like MNIST digit classification.

Sources: [examples/nn.dx:177-214]()

## Training

Dex provides a `trainClass` function for training neural network classifiers using mini-batch stochastic gradient descent:

```mermaid
flowchart TD
    subgraph "trainClass function"
        direction TB
        I["Model initialization"]
        S["Split data into minibatches"]
        L["Loss computation"]
        G["Gradient computation (vjp)"]
        U["Parameter update"]
        R["Return parameters and losses"]
        
        I --> S
        S --> L
        L --> G
        G --> U
        U --> |"Next epoch"| S
        U --> R
    end
```

The training function:

1. Takes a model, data, labels, and hyperparameters
2. Splits the data into mini-batches
3. Computes the loss for each mini-batch
4. Uses vector-Jacobian products (`vjp`) to compute gradients
5. Updates parameters using gradient descent
6. Returns the trained parameters and loss history

The implementation leverages Dex's automatic differentiation capabilities for efficient backpropagation.

Sources: [examples/nn.dx:135-156]()

## Activation Functions

Neural networks in Dex use standard activation functions:

```mermaid
flowchart LR
    subgraph "Activation Functions"
        R["relu: Rectified Linear Unit"]
        LS["logsoftmax: Log Softmax"]
        
        I["Input"] --> R
        R --> |"used in hidden layers"| H["Hidden Layer"]
        H --> LS
        LS --> |"used in output layer"| O["Output (classification)"]
    end
```

The `relu` function is defined simply as:

```
def relu(input : Float) -> Float =
  select (input > 0.0) input 0.0
```

This activation function introduces non-linearity into the network, which is essential for modeling complex patterns.

Sources: [examples/nn.dx:8-9]()

## Example Usage

Using the neural network framework in Dex typically involves:

1. Defining a model architecture using the `Layer` abstraction
2. Preparing input data and labels
3. Using `trainClass` to train the model
4. Evaluating the model on test data

A minimal example from the codebase demonstrates training a simple classifier:

```
simple_model = simple (Fin 10)
(all_params, losses) = trainClass simple_model xs ys (Fin 500) (Fin 100) (Fin 1)
```

This trains a simple classifier with 10 hidden units for 500 epochs, using mini-batches of size 100.

Sources: [examples/nn.dx:159-160]()

## Data Handling

Dex provides utilities for loading and preprocessing image data for neural network training. The `nn.dx` file includes commented code for loading MNIST data from binary files and converting it to the appropriate format for the LeNet model.

Sources: [examples/nn.dx:219-249]()

## Practical Applications

Neural networks in Dex can be applied to various tasks, as demonstrated by the examples:

1. Binary classification (simple point classifier)
2. Image classification (LeNet)

For more complex applications, the modular nature of the `Layer` abstraction allows users to design custom architectures by combining different layer types.

Sources: [examples/nn.dx:96-170](), [examples/nn.dx:171-214]()

---

# Page: Molecular Dynamics

# Molecular Dynamics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/linear-maps.dx](examples/linear-maps.dx)
- [examples/md.dx](examples/md.dx)
- [lib/sort.dx](lib/sort.dx)
- [lib/stats.dx](lib/stats.dx)
- [tests/serialize-tests.dx](tests/serialize-tests.dx)
- [tests/set-tests.dx](tests/set-tests.dx)
- [tests/show-tests.dx](tests/show-tests.dx)
- [tests/sort-tests.dx](tests/sort-tests.dx)
- [tests/stats-tests.dx](tests/stats-tests.dx)

</details>



This document describes Dex's implementation of molecular dynamics (MD) simulations, which enables efficient particle-based physics simulations. The implementation is primarily a port of JAX MD into Dex, offering similar functionality with Dex's unique programming model. This page focuses on the core algorithms, optimizations, and implementation details of molecular dynamics in Dex.

## Overview of Molecular Dynamics in Dex

Molecular dynamics simulations model the physical movements of atoms and molecules by numerically solving Newton's equations of motion. The Dex implementation provides:

1. Vector operations for particle positions and forces
2. Spatial operations with different boundary conditions
3. Energy functions for particle interactions
4. Energy minimization algorithms
5. Optimization techniques for efficient computation
6. Visualization tools for 2D systems

```mermaid
flowchart TD
    subgraph "Molecular Dynamics System"
        Init["System Initialization
        (Particle Positions)"]
        Energy["Energy Functions
        (soft_sphere, pair_energy)"]
        Forces["Force Calculation
        (negative gradient of energy)"]
        Minimization["Energy Minimization
        (FIRE Descent algorithm)"]
        Visualization["System Visualization"]
        
        Init --> Energy
        Energy --> Forces
        Forces --> Minimization
        Minimization --> Visualization
        Minimization --> |"Updated Positions"| Energy
    end
    
    subgraph "Optimization Techniques"
        Naive["Naive O(n²) Computation"]
        CellList["Cell-based Partitioning"]
        NeighborList["Neighbor List"]
        
        Naive --> CellList
        CellList --> NeighborList
    end
    
    Energy --- Optimization
    NeighborList --> |"Optimized Energy Calculation"| Energy
```

Sources: [examples/md.dx:3-8](), [examples/md.dx:86-161](), [examples/md.dx:173-176](), [examples/md.dx:422-448]()

## Mathematical Foundations

### Vector Operations

The MD implementation begins with basic vector operations needed for physical simulations:

```mermaid
classDiagram
    class "Vec dim" {
        Type: dim=>Float
        sq_norm(r: Vec dim) -> Float
        norm(r: Vec dim) -> Float
    }
    
    class "Displacement dim" {
        Type: (Vec dim, Vec dim) -> Vec dim
        free_displacement()
        periodic_displacement(box: Float)
    }
    
    class "Shift dim" {
        Type: (Vec dim, Vec dim) -> Vec dim
        free_shift()
        periodic_shift(box: Float)
    }
```

Sources: [examples/md.dx:24-30](), [examples/md.dx:43-59]()

The implementation defines the following key types:

- `Vec dim`: A vector of dimension `dim` containing floats
- `Displacement dim`: A function type that computes displacement between two vectors
- `Shift dim`: A function type that computes the result of moving a vector by a displacement

### Boundary Conditions

Two boundary condition types are supported:

1. **Free boundary conditions**: Particles move in an unbounded space
   - `free_displacement()`: Simple vector subtraction
   - `free_shift()`: Simple vector addition

2. **Periodic boundary conditions**: Particles move on a torus (with "wrapping")
   - `periodic_displacement(box)`: Computes minimum-distance displacement with wrapping
   - `periodic_shift(box)`: Applies displacement with wrapping

Sources: [examples/md.dx:46-59]()

## Energy Functions

Energy functions define the potential energy landscape that drives particle movements:

```mermaid
flowchart LR
    Energy["Energy(n, dim)
    Type: (n=>Vec dim) -> Float"]
    
    SoftSphere["soft_sphere(ε, α, σ, r)
    Short-range repulsive potential"]
    
    PairEnergy["pair_energy(energy, displacement, r)
    Computes energy between all pairs"]
    
    EnergyNL["energy_nl(L, neighbors)
    Uses neighbor list for efficiency"]
    
    SoftSphere -->|"Used as"| PairEnergy
    PairEnergy -->|"Naive implementation"| Energy
    EnergyNL -->|"Optimized implementation"| Energy
```

Sources: [examples/md.dx:63-86](), [examples/md.dx:473-490]()

### Soft Sphere Potential

The implementation uses a "soft sphere" potential for particle interactions:

```
soft_sphere(ε, α, σ, r) = ε/α × (1 - r/σ)^α  if r < σ
                         = 0                 if r ≥ σ
```

Where:
- `ε`: Energy scale
- `α`: Exponent that controls potential shape
- `σ`: Interaction distance (sphere size)
- `r`: Distance between particles

Sources: [examples/md.dx:67-73]()

### Pairwise Energy

The `pair_energy` function computes the total energy by summing the potential between all pairs of particles:

- For `n` particles, evaluates energy for all `n(n-1)/2` distinct pairs
- Uses the provided `displacement` function to handle boundary conditions
- Computational complexity is O(n²), which becomes inefficient for large systems

Sources: [examples/md.dx:80-86]()

## Energy Minimization with FIRE Descent

The implementation uses the Fast Inertial Relaxation Engine (FIRE) algorithm for energy minimization:

```mermaid
classDiagram
    class "FireDescentState" {
        R: n=>Vec dim (Positions)
        V: n=>Vec dim (Velocities)
        F: n=>Vec dim (Forces)
        dt: Float (Time step)
        alpha: Float (Mixing parameter)
        n_pos: Int (Positive steps counter)
    }
    
    class "fire_descent_init" {
        Creates initial state with:
        - Given positions
        - Zero velocities
        - Forces computed from energy
    }
    
    class "fire_descent_step" {
        1. Performs velocity-verlet update
        2. Adjusts velocity direction
        3. Modifies time step and alpha
        4. Returns updated state
    }
    
    "fire_descent_init" --> "FireDescentState": creates
    "FireDescentState" --> "fire_descent_step": updates
    "fire_descent_step" --> "FireDescentState": returns
```

Sources: [examples/md.dx:92-161]()

The FIRE algorithm operates by:
1. Computing forces as the negative gradient of energy
2. Using velocity-Verlet integration to update positions
3. Adjusting velocities to flow towards the force direction
4. Dynamically adapting the time step based on the alignment of velocity and force
5. Iteratively moving the system toward a local energy minimum

This approach efficiently minimizes the energy of the system, bringing particles to equilibrium positions.

Sources: [examples/md.dx:112-161]()

## Optimization Techniques for Efficient Computation

For large systems, the naive O(n²) energy computation becomes prohibitively expensive. The implementation provides optimizations through spatial partitioning:

```mermaid
flowchart TD
    subgraph "Cell List Approach"
        direction LR
        Particles["Particle Positions"] --> CellTable["Cell Table
        Maps grid cells to contained particles"]
        
        CellTable --> NeighborList["Neighbor List
        Pairs of particles within cutoff distance"]
        
        NeighborList --> EnergyCalculation["Optimized Energy Calculation
        Only considers neighbor pairs"]
    end
    
    subgraph "Data Structures"
        direction TB
        BoundedList["BoundedList
        Growable list with bounded size"]
        
        CellTable2["CellTable
        GridIx dim grid_size => BoundedList"]
        
        BoundedList --> CellTable2
    end
```

Sources: [examples/md.dx:253-267](), [examples/md.dx:276-300](), [examples/md.dx:303-352](), [examples/md.dx:422-448](), [examples/md.dx:473-490]()

### Cell-based Partitioning

The implementation divides the simulation space into a grid of cells:

1. Each cell has the size of the interaction cutoff distance
2. Particles are assigned to cells based on their positions
3. Energy calculations only consider particles in adjacent cells

This reduces the computational complexity from O(n²) to O(n) by limiting interaction checks to nearby particles.

Sources: [examples/md.dx:303-352]()

### Neighbor List Optimization

The neighbor list optimization further improves efficiency:

1. Precomputes pairs of particles within interaction distance
2. Only updates the list when particles move significantly
3. Uses a "halo" to avoid frequent neighbor list rebuilding

The implementation includes a robust approach to maintain and update the neighbor list efficiently, even when particles move during simulation.

Sources: [examples/md.dx:422-448](), [examples/md.dx:529-571]()

## Simulation Implementation

The `simulate` function encapsulates the complete MD simulation:

```mermaid
flowchart TD
    Init["Initialize:
    - Positions
    - Energy function
    - Neighbor list
    - Parameters"]
    
    Step["For each time step:
    1. Check if neighbor list needs updating
    2. Compute energy and forces
    3. Update positions with FIRE descent
    4. Record energy"]
    
    Result["Results:
    - Final particle positions
    - Energy trajectory"]
    
    Init --> Step
    Step --> Result
```

Sources: [examples/md.dx:545-571]()

The simulation function handles:
1. Initial setup with position state and neighbor lists
2. Detecting when the neighbor list needs to be rebuilt
3. Energy minimization using FIRE descent
4. Recording the energy trajectory during simulation

The key feature is the adaptive neighbor list update strategy, which rebuilds the list only when particles have moved sufficiently to invalidate the current list.

Sources: [examples/md.dx:545-571]()

## Visualization

The implementation includes visualization tools for 2D systems:

- The `draw_system` function renders particles as disks in a 2D space
- Uses Dex's diagram and SVG rendering capabilities
- Supports viewing initial, intermediate, and final states of the simulation

Sources: [examples/md.dx:173-176](), [examples/md.dx:247-252](), [examples/md.dx:680-684]()

## Example Usage

The file demonstrates using the MD implementation with examples of:

1. Initializing a random system of particles
2. Computing initial energy
3. Running energy minimization
4. Visualizing the system before and after minimization
5. Demonstrating the efficiency improvement from neighbor list optimization
6. Scaling to larger systems (with conditional compilation for tests)

The examples show both a small test system (500 particles) and a larger system (50,000 particles), demonstrating the scalability of the optimized approach.

Sources: [examples/md.dx:181-191](), [examples/md.dx:216-251](), [examples/md.dx:577-684]()

## Performance Considerations

The implementation addresses several performance aspects:

| Technique | Purpose | Implementation |
|-----------|---------|----------------|
| Cell Lists | Spatial partitioning | Divides space into grid cells of interaction range size |
| Neighbor Lists | Limit pair computations | Precomputes interacting particle pairs |
| Halo Buffer | Reduce neighbor list updates | Adds buffer distance to avoid frequent rebuilds |
| BoundedList | Efficient data structure | O(1) append for building cell and neighbor lists |
| Adaptive Time Step | Convergence acceleration | FIRE algorithm adjusts time step dynamically |

These optimizations transform the MD simulation from an O(n²) computation to an effectively linear-time algorithm for large systems with short-range interactions.

Sources: [examples/md.dx:112-161](), [examples/md.dx:253-267](), [examples/md.dx:276-300](), [examples/md.dx:529-571]()

---

# Page: Ray Tracing

# Ray Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ctc.dx](examples/ctc.dx)
- [examples/mcmc.dx](examples/mcmc.dx)
- [examples/ode-integrator.dx](examples/ode-integrator.dx)
- [examples/particle-swarm-optimizer.dx](examples/particle-swarm-optimizer.dx)
- [examples/raytrace.dx](examples/raytrace.dx)

</details>



## Purpose and Scope

This document covers the ray tracing implementation in Dex, which serves as an example application demonstrating how the language can be used for graphics rendering. The implementation uses sphere tracing (a form of ray marching) with signed distance functions to render 3D scenes containing various geometric primitives, surface materials, and lighting effects.

Sources: [examples/raytrace.dx:1-6]()

## Overview

The ray tracer is a multi-step renderer based on Eric Jang's JAX implementation. It supports:

- Geometric primitives: walls (planes), blocks (boxes), and spheres
- Surface types: matte (diffuse) and mirror (perfect specular)
- Light sources with area sampling
- Multiple light bounces for global illumination

Ray Tracing Pipeline
```mermaid
flowchart TB
    Camera["Camera setup (Camera)"] --> RayGeneration["Ray generation (cameraRays)"]
    RayGeneration --> RayMarching["Ray marching (raymarch)"]
    RayMarching --> ObjectIntersection["Object intersection (sdScene)"]
    ObjectIntersection --> SurfaceInteraction["Surface interaction (calcNormal)"]
    SurfaceInteraction --> LightSampling["Light sampling (sampleLightRadiance)"]
    SurfaceInteraction --> Reflection["Reflection (sampleReflection)"]
    Reflection --> |"Recursive ray"| RayMarching
    LightSampling --> |"Direct illumination"| ColorComputation["Color computation (applyFilter)"]
    Reflection --> |"Indirect illumination"| ColorComputation
    ColorComputation --> FinalImage["Final image (MkImage)"]
```

Sources: [examples/raytrace.dx:84-254]()

## Core Data Types and Structures

The ray tracer defines several data types to represent the scene, geometry, and materials.

Core Data Type Hierarchy
```mermaid
classDiagram
    class Ray {
        "origin : Position"
        "dir : Direction"
    }
    class Object {
        "PassiveObject(ObjectGeom, Surface)"
        "Light(Position, Float, Radiance)"
    }
    class ObjectGeom {
        "Wall(Direction, Distance)"
        "Block(Position, BlockHalfWidths, Angle)"
        "Sphere(Position, Radius)"
    }
    class Surface {
        "Matte(Color)"
        "Mirror"
    }
    class OrientedSurface {
        "normal : Direction"
        "surface : Surface"
    }
    class Scene {
        "objects : n=>Object"
    }
    class Camera {
        "numPix : Nat"
        "pos : Position"
        "halfWidth : Float"
        "sensorDist : Float"
    }
    class Params {
        "numSamples : Nat"
        "maxBounces : Nat"
        "shareSeed : Bool"
    }
    
    Object *-- ObjectGeom
    Object *-- Surface
    OrientedSurface *-- Surface
    Scene *-- Object
```

### Key Type Definitions

| Type | Definition | Purpose |
|------|------------|---------|
| `Position` | `Vec 3` | 3D point in space |
| `Direction` | `Vec 3` | Normalized 3D vector |
| `Distance` | `Float` | Scalar distance value |
| `Ray` | `struct Ray` | Represents a light ray with origin and direction |
| `ObjectGeom` | `enum ObjectGeom` | Defines the geometry of objects |
| `Surface` | `enum Surface` | Defines material properties |
| `Object` | `enum Object` | Combines geometry and surface properties |
| `RayMarchResult` | `enum RayMarchResult` | Result of the ray marching algorithm |
| `Scene` | `struct Scene` | Collection of objects in the 3D scene |
| `Camera` | `struct Camera` | Parameters for viewing and rendering |
| `Params` | `struct Params` | Controls rendering quality settings |

Sources: [examples/raytrace.dx:86-127](), [examples/raytrace.dx:256-261](), [examples/raytrace.dx:118-123]()

## Ray Marching Algorithm

The ray tracer uses ray marching to find intersections between rays and objects. This technique iteratively steps along a ray using signed distance functions (SDFs) to efficiently find intersections with implicit surfaces.

Ray Marching Process
```mermaid
flowchart TB
    Start["Start ray at ray.origin"] --> SDScene["sdScene: Find minimum distance to objects"]
    SDScene --> MarchRay["March ray by distance * 0.9"]
    MarchRay --> CheckTolerance{"Distance < tol?"}
    CheckTolerance -->|"No"| SDScene
    CheckTolerance -->|"Yes"| CalcNormal["calcNormal: Compute surface normal"]
    CalcNormal --> CheckSurface{"Surface check"}
    CheckSurface --> |"HitObj"| ReturnHitObj["Return HitObj(Ray, OrientedSurface)"]
    CheckSurface --> |"HitLight"| ReturnLight["Return HitLight(Radiance)"]
    CheckSurface --> |"HitNothing"| ReturnNothing["Return HitNothing"]
```

The key functions for ray marching are:

| Function | Purpose |
|----------|---------|
| `sdObject` | Calculates the signed distance from a point to an object |
| `sdScene` | Finds the minimum distance to any object in the scene |
| `calcNormal` | Computes the surface normal using automatic differentiation |
| `raymarch` | Performs ray marching to find intersections |

Sources: [examples/raytrace.dx:150-204](), [examples/raytrace.dx:168-170]()

## Surface Interaction and Reflection

When a ray hits a surface, it interacts based on the surface's material properties. The implementation supports:

1. **Matte surfaces**: Diffuse reflection using cosine-weighted hemisphere sampling
2. **Mirror surfaces**: Perfect specular reflection

Surface Interaction Process
```mermaid
flowchart TB
    IntersectionPoint["Hit at incidentRay.origin"] --> SurfaceType{"surf.surface?"}
    SurfaceType -->|"Matte"| CosineWeighted["sampleCosineWeightedHemisphere"]
    SurfaceType -->|"Mirror"| ReflectDirection["Compute mirror reflection"]
    CosineWeighted --> GenerateRay["Create new Ray"]
    ReflectDirection --> GenerateRay
    GenerateRay --> UpdateFilter["surfaceFilter: Apply material color"]
```

The key functions for surface interaction are:

| Function | Purpose |
|----------|---------|
| `sampleReflection` | Generates a reflection ray based on surface type |
| `probReflection` | Calculates the probability of a reflection direction |
| `sampleCosineWeightedHemisphere` | Generates a random direction in hemisphere |
| `surfaceFilter` | Applies the surface color as a filter to light |

Sources: [examples/raytrace.dx:128-148](), [examples/raytrace.dx:71-82]()

## Lighting and Global Illumination

The ray tracer simulates global illumination through:

1. **Direct lighting**: Explicitly sampling area lights
2. **Indirect lighting**: Recursively tracing reflection rays

Light Sampling Process
```mermaid
flowchart TB
    Hit["Hit point (inRay.origin)"] --> ForEachLight["For each Light in scene"]
    ForEachLight --> SampleLight["sampleSquare: Sample point on light"]
    SampleLight --> ComputeDirection["directionAndLength: Get direction to light"]
    ComputeDirection --> CheckVisibility{"positiveProjection: Light visible?"}
    CheckVisibility -->|"Yes"| ComputeContribution["Calculate solid angle contribution"]
    CheckVisibility -->|"No"| Skip["Skip this light"]
    ComputeContribution --> CreateRay["Create Ray to light"]
    CreateRay --> CheckDirectVis["rayDirectRadiance: Check direct visibility"]
    CheckDirectVis --> ContributeColor["Add contribution * filter"]
```

Key functions for lighting:

| Function | Purpose |
|----------|---------|
| `sampleLightRadiance` | Samples direct illumination from all lights |
| `sampleSquare` | Samples a point on a square light |
| `rayDirectRadiance` | Traces ray directly to light |
| `applyFilter` | Applies material color filter to incoming light |

Sources: [examples/raytrace.dx:218-234](), [examples/raytrace.dx:206-210](), [examples/raytrace.dx:142-148]()

## Rendering Pipeline

The complete rendering process involves generating camera rays, tracing them through the scene, and accumulating light contributions through multiple bounces.

Rendering Pipeline
```mermaid
flowchart TB
    Setup["Camera & scene setup"] --> TakePicture["takePicture: Main rendering function"]
    TakePicture --> CameraRays["cameraRays: Generate rays for all pixels"]
    CameraRays --> ForEachPixel["Process each pixel (i,j)"]
    ForEachPixel --> SampleRayColor["sampleRayColor: For each sample"]
    SampleRayColor --> Trace["trace: Main ray tracing function"]
    Trace --> Raymarch["raymarch: Find intersection"]
    Raymarch --> HandleIntersection{"RayMarchResult?"}
    HandleIntersection -->|"HitNothing"| ReturnZero["Return zero color"]
    HandleIntersection -->|"HitLight"| ReturnLight["Return light color"]
    HandleIntersection -->|"HitObj"| SampleLightRadiance["sampleLightRadiance: Sample direct light"]
    SampleLightRadiance --> SampleReflection["sampleReflection: Generate bounce ray"]
    SampleReflection --> SurfaceFilter["surfaceFilter: Update color filter"]
    SurfaceFilter --> RecursiveTrace["bounded_iter: Recursive bounces"]
    RecursiveTrace --> SampleAveraged["sampleAveraged: Average samples"]
    SampleAveraged --> NormalizeImage["Normalize final image"]
```

Key rendering functions:

| Function | Purpose |
|----------|---------|
| `takePicture` | Main function orchestrating the rendering process |
| `cameraRays` | Generates rays from camera for each pixel |
| `trace` | Traces a ray through the scene with multiple bounces |
| `sampleAveraged` | Averages multiple samples for anti-aliasing |

Sources: [examples/raytrace.dx:263-286](), [examples/raytrace.dx:236-254](), [examples/raytrace.dx:29-33]()

## Implementation Highlights

Several features of Dex are showcased in the ray tracer implementation:

1. **Automatic differentiation** for computing surface normals using `grad` to differentiate signed distance functions
2. **Higher-order functions** for Monte Carlo sampling and integration
3. **Bounded recursion** using `bounded_iter` for controlling ray bounce depth
4. **Functional programming patterns** with immutable data structures
5. **Random sampling** for stochastic rendering techniques

Sources: [examples/raytrace.dx:169-170](), [examples/raytrace.dx:239-253]()

## Usage Example

To use the ray tracer, define a scene, configure rendering parameters, set up a camera, and render the image:

### Scene Definition

```
theScene = Scene $
  [ Light (1.9 .* yHat) 0.5 lightColor                              # Area light source
  , PassiveObject (Wall xHat 2.0) (Matte leftWallColor)             # Red wall
  , PassiveObject (Wall (neg xHat) 2.0) (Matte rightWallColor)      # Green wall
  , PassiveObject (Block [1.0, -1.6, 1.2] [0.6, 0.8, 0.6] 0.5)     # Blue block
    (Matte blockColor)
  , PassiveObject (Sphere [-1.0, -1.2, 0.2] 0.8)                    # White sphere
    (Matte (0.7.* whiteWallColor))
  , PassiveObject (Sphere [2.0, 2.0, -2.0] 1.5) (Mirror)            # Mirror sphere
  ]
```

### Rendering Configuration

```
defaultParams = Params 50 10 True     # 50 samples per pixel, 10 max bounces, shared seed
defaultCamera = Camera 250 (10.0 .* zHat) 0.3 1.0     # 250×250 pixels, position, size, focal length
```

### Rendering Process

```
MkImage(_, _, image) = takePicture params theScene camera
```

The rendering quality depends on the number of samples, maximum bounce depth, and scene complexity.

Sources: [examples/raytrace.dx:296-306](), [examples/raytrace.dx:308-318](), [examples/raytrace.dx:321-322]()

## Performance Considerations

The ray tracer is computationally intensive, with performance determined by:

1. Image resolution (controlled by `Camera.numPix`)
2. Number of samples per pixel (controlled by `Params.numSamples`)
3. Maximum ray bounce depth (controlled by `Params.maxBounces`)
4. Scene complexity (number and types of objects)

For testing purposes, a reduced-resolution version can be used:

```
testCamera = Camera 10 (10.0 .* zHat) 0.3 1.0  # Only 10×10 pixels
```

Sources: [examples/raytrace.dx:312-318]()

## Conclusion

The ray tracer example demonstrates Dex's capabilities for numerical computing and graphics, showcasing automatic differentiation, functional programming patterns, and type safety. It provides a practical example of how Dex can be used for implementing complex rendering algorithms with concise, readable code.

Sources: [examples/raytrace.dx:1-6]()

---

# Page: Statistical Methods

# Statistical Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/brownian_motion.dx](examples/brownian_motion.dx)
- [examples/ctc.dx](examples/ctc.dx)
- [examples/mandelbrot.dx](examples/mandelbrot.dx)
- [examples/mcmc.dx](examples/mcmc.dx)
- [examples/ode-integrator.dx](examples/ode-integrator.dx)
- [examples/particle-swarm-optimizer.dx](examples/particle-swarm-optimizer.dx)
- [examples/pi.dx](examples/pi.dx)
- [examples/raytrace.dx](examples/raytrace.dx)
- [examples/regression.dx](examples/regression.dx)
- [examples/rejection-sampler.dx](examples/rejection-sampler.dx)
- [examples/sierpinski.dx](examples/sierpinski.dx)

</details>



## Purpose and Scope

This document provides an overview of statistical methods implemented in Dex. These methods include probability distributions, sampling techniques, optimization algorithms, regression, and stochastic processes. The implementations leverage Dex's functional programming approach with an emphasis on reproducible randomness, type safety, and automatic differentiation capabilities.

For information about automatic differentiation used by several methods here, see [Automatic Differentiation](#4). For neural network implementations that build on these statistical foundations, see [Neural Networks](#10.1).

Sources: [examples/mcmc.dx](), [examples/particle-swarm-optimizer.dx](), [examples/rejection-sampler.dx]()

## Random Number Generation System

At the foundation of Dex's statistical methods is a controlled randomness system built on explicit key management:

```mermaid
flowchart TD
    RootKey["new_key(seed)"] --> SplitKey["split_key(k, n)"]
    SplitKey --> Key1["k1"]
    SplitKey --> Key2["k2"]
    SplitKey --> KeyN["kn"]
    Key1 --> Rand1["rand/randn"]
    Key2 --> Rand2["rand/randn"]
    KeyN --> RandN["rand/randn"]
    Rand1 --> Sample1["Uniform/Normal Samples"]
    Rand2 --> Sample2["Uniform/Normal Samples"]
    RandN --> SampleN["Uniform/Normal Samples"]
    
    IxKey["ixkey(k, i)"] --> KeyI["Derived Key"]
    KeyI --> RandI["rand/randn"]
    RandI --> SampleI["Independent Stream"]
```

Key functions in this system:
- `new_key`: Creates a root random key from a seed
- `split_key`: Deterministically derives multiple independent keys from one
- `ixkey`: Creates a key for a specific index (useful for parallelization)
- `rand`: Samples from uniform distribution [0,1]
- `randn`: Samples from standard normal distribution
- `rand_vec`: Generates a vector of random samples

This explicit key management ensures reproducibility and facilitates parallel random processes.

Sources: [examples/mcmc.dx:9-20](), [examples/pi.dx:15-21]()

## Sampling Techniques

### Monte Carlo Methods

Monte Carlo methods use random sampling to obtain numerical results. A classic example is the estimation of π:

```mermaid
flowchart LR
    RandomPoints["Generate Random Points"] --> CheckBounds["Check if Points in Circle"]
    CheckBounds --> CountPoints["Count Points in Circle/Total"]
    CountPoints --> Multiply["Multiply Ratio by 4"]
    Multiply --> PiEstimate["π Estimate"]
```

The implementation:
1. Generates random points in a unit square
2. Counts the fraction that fall within a unit circle
3. Multiplies by 4 to estimate π

```
def estimatePiArea(key:Key) -> Float =
  [k1, k2] = split_key(n=2, key)
  x = rand k1
  y = rand k2
  inBounds = (sq x + sq y) < 1.0
  4.0 * b_to_f inBounds
```

Sources: [examples/pi.dx:15-36]()

### Markov Chain Monte Carlo (MCMC)

MCMC techniques generate samples from a probability distribution by constructing a Markov chain:

```mermaid
flowchart TD
    subgraph "runChain Function"
        Initial["initialize(key)"] --> Loop["for i in numSamples"]
        Loop --> Proposal["step(key_i, current_state)"]
        Proposal --> Update["state := new_state"]
        Update --> Output["Output Sample"]
        Output --> |"Loop"| Proposal
    end
    
    subgraph "Metropolis-Hastings"
        MHCurrent["Current State"] --> MHPropose["Propose New State"]
        MHPropose --> MHEvaluate["Calculate Acceptance Ratio"]
        MHEvaluate --> MHAccept["Accept with Probability min(1,ratio)"]
        MHAccept --> |"Accept"| MHNew["New State"]
        MHAccept --> |"Reject"| MHCurrent
    end
    
    subgraph "Hamiltonian MC"
        HMCCurrent["Current Position"] --> HMCMomentum["Sample Momentum"]
        HMCMomentum --> HMCLeapfrog["Leapfrog Integration"]
        HMCLeapfrog --> HMCEvaluate["Evaluate Hamiltonian"]
        HMCEvaluate --> HMCAccept["Accept/Reject"]
        HMCAccept --> |"Accept"| HMCNew["New Position"]
        HMCAccept --> |"Reject"| HMCCurrent
    end
```

Dex implements two main MCMC algorithms:

1. **Metropolis-Hastings Algorithm**:
   - Proposes new states using a normal distribution
   - Accepts or rejects based on posterior ratio

2. **Hamiltonian Monte Carlo (HMC)**:
   - Uses Hamiltonian dynamics to propose states
   - Employs leapfrog integration for trajectory simulation
   - More efficient in high dimensions

The `runChain` function provides a general framework for running MCMC algorithms:

```
def runChain(
    initialize: (Key) -> a,
    step:       (Key, a) -> a,
    numSamples: Nat,
    k:Key
    ) -> Fin numSamples => a
```

Sources: [examples/mcmc.dx:9-87]()

### Rejection Sampling

Rejection sampling draws from a complex target distribution using a simpler proposal distribution:

```mermaid
flowchart TD
    Propose["Generate Proposal Sample"] --> Evaluate["Evaluate Acceptance Ratio"]
    Evaluate --> Decision{"Random Accept?"}
    Decision --> |"Yes"| Accept["Accept Sample"]
    Decision --> |"No"| Reject["Reject Sample"]
    Reject --> |"Try Again"| Propose
    Accept --> Output["Output Sample"]
```

The implementation:
1. Generates a candidate sample from the proposal distribution
2. Accepts with probability proportional to target/proposal density ratio
3. Repeats until a sample is accepted

For example, sampling from a binomial distribution:

```
def trySampleBinomial(n:Nat, p:Prob, k:Key) -> Maybe Nat =
  [k1, k2] = split_key k
  proposal = f_to_n $ floor $ rand k1 * n_to_f (n + 1)
  if proposal > n
    then Nothing
    else
      acceptance = log (rand k2) < logBinomialProb n p proposal
      if acceptance
        then Just proposal
        else Nothing
```

Sources: [examples/rejection-sampler.dx:5-32]()

### Brownian Motion and Stochastic Processes

Dex provides tools for sampling from continuous-time stochastic processes:

```mermaid
flowchart LR
    subgraph "Brownian Bridge"
        Tolerance["tolerance"] --> BridgeSample["sample_unit_brownian_bridge"]
        BridgeSample --> InterpolateAndScale["scale_brownian_bridge"]
    end
    
    subgraph "Brownian Motion"
        BMotionQuery["Query Time t"] --> BMotionSample["sample_brownian_motion"]
        BMotionSample --> Bracketing["Find Bracketing Points"]
        Bracketing --> BridgeInvoke["Call Brownian Bridge"]
    end
    
    subgraph "Brownian Sheet"
        SheetQuery["Query Point (x,y)"] --> SheetSample["sample_brownian_sheet"]
        SheetSample --> Recursive["Recursive Sampling"]
        Recursive --> BMotionInvoke["Call Brownian Motion"]
    end
```

Key features:
- **Virtual Brownian Tree**: Lazily evaluates Brownian motion at requested times
- **Constant Memory**: Uses a recursive algorithm that doesn't store the entire path
- **Multi-dimensional**: Extends to Brownian sheets through recursive application
- **Type-Generic**: Uses typeclasses to generalize across output types

Sources: [examples/brownian_motion.dx:22-168]()

## Optimization Methods

### Particle Swarm Optimization

Particle Swarm Optimization (PSO) is a population-based stochastic optimization technique:

```mermaid
flowchart TD
    Initialize["Initialize Particles"] --> Evaluate["Evaluate Fitness"]
    Evaluate --> UpdatePBest["Update Personal Best"]
    UpdatePBest --> UpdateGBest["Update Global Best"]
    UpdateGBest --> UpdateVelocity["Update Velocities"]
    UpdateVelocity --> UpdatePosition["Update Positions"]
    UpdatePosition --> |"Iterate"| Evaluate
    UpdateGBest --> |"Convergence"| FinalSolution["Final Solution"]
```

The PSO implementation:
1. Initializes particles with random positions and velocities
2. Evaluates the fitness of each particle
3. Updates personal and global best positions
4. Updates velocities based on personal and global attractions
5. Updates positions and repeats until convergence

The core optimization function:

```
def optimize(
    np':Nat,                      # number of particles
    niter:Nat,                    # number of iteration
    key:Key,                      # random seed
    f:(d=>Float)->Float,          # function to optimize
    bounds:(d=>Float, d=>Float),  # bounds
    params:(Float, Float, Float)  # momentum/pRate/gRate
    ) -> d=>Float
```

Sources: [examples/particle-swarm-optimizer.dx:56-97]()

## Statistical Modeling

### Regression

Dex implements basis function regression methods:

```mermaid
flowchart LR
    Data["Raw Data (x,y)"] --> FeatureMap["Apply Feature Map"]
    FeatureMap --> DesignMatrix["Create Design Matrix"]
    DesignMatrix --> LinearSolve["Solve Linear System"]
    LinearSolve --> Parameters["Model Parameters"]
    Parameters --> Prediction["Make Predictions"]
    Prediction --> Evaluation["Evaluate Error"]
```

The implementation supports:
- Feature engineering through basis functions
- Linear system solving using conjugate gradients
- Model evaluation with RMS error

The core regression function:

```
def regress(featurize: (Float) -> d=>Float, xRaw:n=>Float, y:n=>Float) -> d=>Float = 
  x = map featurize xRaw
  xT = transpose x
  solve (xT ** x) (xT **. y)
```

This approach allows for flexible modeling through different feature maps, such as polynomial features:

```
def poly(x:Float) -> d=>Float = 
  for i. pow x (n_to_f (ordinal i))
```

Sources: [examples/regression.dx:45-69]()

### Probability Distributions

Dex implements various probability distributions and related functions:

```mermaid
flowchart TD
    subgraph "Distribution Types"
        Categorical["categorical"]
        Binomial["binomial"]
        Normal["normal"]
        Uniform["uniform"]
        LogSpace["LogSpace Float"]
    end
    
    subgraph "Probability Functions"
        LogBinom["logBinomialProb"]
        LogLikelihood["log_likelihood"]
        Normalize["normalize"]
    end
    
    subgraph "Usage Patterns"
        Sample["Sampling"]
        Inference["Statistical Inference"]
        LogProb["Log Probability"]
    end
    
    Distribution["Distribution Functions"] --> Categorical
    Distribution --> Binomial
    Distribution --> Normal
    Distribution --> Uniform
    
    LogBinom --> LogProb
    LogLikelihood --> Inference
    Normalize --> Categorical
```

Key components:
- **Distribution Sampling**: Functions to sample from various distributions
- **Log-Space**: Numerical stability for probability calculations using logarithms
- **Probability Metrics**: Functions to compute likelihoods and probabilities

The `LogSpace` type is used for numerical stability in probability calculations:

```
import stats  # for log-space representation of probabilities.

LogProb : Type = Float
```

Sources: [examples/rejection-sampler.dx:10-21](), [examples/ctc.dx:16-113]()

## Connectionist Temporal Classification

Dex implements Connectionist Temporal Classification (CTC), an algorithm for computing the probability of a sequence of labels given another sequence of label probabilities:

```mermaid
flowchart LR
    subgraph "CTC Algorithm"
        Inputs["Label Probabilities"] --> Interleave["Interleave Blanks"]
        Interleave --> DynamicProgramming["Dynamic Programming"]
        DynamicProgramming --> MarginalProb["Marginal Probability"]
    end
    
    subgraph "Key Components"
        FenceAndPosts["FenceAndPosts IndexSet"]
        AllButFirst["AllButFirst IndexSet"]
        LogSpace["LogSpace Float"]
    end
    
    FenceAndPosts --> Interleave
    AllButFirst --> DynamicProgramming
    LogSpace --> MarginalProb
```

The CTC implementation in Dex:
- Uses custom index sets (`FenceAndPosts`, `AllButFirst`) to handle the interleaving of blanks
- Implements the forward algorithm using dynamic programming
- Computes log probabilities for numerical stability

Core function:

```
def ctc(
    blank: vocab,
    logits: time=>vocab=>LogSpace Float,
    labels: position=>vocab
    ) -> LogSpace Float
```

Sources: [examples/ctc.dx:121-195]()

## Integration with Dex Ecosystem

Statistical methods in Dex integrate with the broader ecosystem:

```mermaid
flowchart TD
    StatMethods["Statistical Methods"] --> AutoDiff["Automatic Differentiation"]
    StatMethods --> Plot["Visualization"]
    StatMethods --> Linear["Linear Algebra"]
    StatMethods --> ODE["ODE Integration"]
    
    AutoDiff --> Optimization["Optimization Methods"]
    AutoDiff --> HMC["Hamiltonian MC"]
    
    Plot --> Analysis["Statistical Analysis"]
    
    Linear --> Regression["Regression Methods"]
    Linear --> PCA["Dimensionality Reduction"]
    
    ODE --> StochDE["Stochastic Differential Equations"]
```

Key connections:
- **Automatic Differentiation**: Enables gradient-based methods for optimization and HMC
- **Visualization**: Tools for analyzing statistical results via the `plot` module
- **Linear Algebra**: Efficient matrix operations for statistical computations
- **ODE Integration**: Foundation for stochastic differential equations

Sources: [examples/mcmc.dx:76-87](), [examples/regression.dx:45-53]()

## Performance Considerations

When implementing statistical methods in Dex, consider these performance aspects:

| Technique | Performance Considerations |
|-----------|----------------------------|
| Monte Carlo | Use vectorization for parallel sampling |
| MCMC | Balance step size with acceptance rate |
| Rejection Sampling | Choose proposal close to target distribution |
| PSO | Tune momentum/rates for convergence speed |
| Regression | Use conjugate gradients for large systems |

For iterative methods, Dex provides efficient looping constructs like `fold`, `iter`, and `apply_n` that enable optimized execution.

Sources: [examples/mcmc.dx:95-123](), [examples/particle-swarm-optimizer.dx:95-114]()