<!-- source: DeepWiki mcp.deepwiki.com · repo jac3km4/redscript · page 4 Compiler Components · fetched 2026-11-16 -->

# Compiler Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/src/main.rs](crates/cli/src/main.rs)
- [crates/compiler/api/src/lib.rs](crates/compiler/api/src/lib.rs)
- [crates/compiler/backend/tests/bytecode.rs](crates/compiler/backend/tests/bytecode.rs)
- [crates/compiler/frontend/src/diagnostic/pass.rs](crates/compiler/frontend/src/diagnostic/pass.rs)
- [crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs](crates/compiler/frontend/src/diagnostic/pass/unused_locals.rs)
- [crates/compiler/frontend/src/lib.rs](crates/compiler/frontend/src/lib.rs)
- [crates/compiler/frontend/src/lower.rs](crates/compiler/frontend/src/lower.rs)
- [crates/compiler/frontend/src/stages/infer.rs](crates/compiler/frontend/src/stages/infer.rs)
- [crates/compiler/frontend/src/stages/resolution.rs](crates/compiler/frontend/src/stages/resolution.rs)
- [crates/compiler/frontend/src/visitor.rs](crates/compiler/frontend/src/visitor.rs)
- [crates/scc/shared/src/lib.rs](crates/scc/shared/src/lib.rs)
- [crates/scc/shared/src/settings.rs](crates/scc/shared/src/settings.rs)

</details>



This document provides an overview of the main compiler subsystems and their interactions within the REDscript toolchain. It covers the unified compiler API, frontend processing stages, backend code generation, and the data flow between these components.

For detailed information about specific compilation stages, see [Compiler Frontend](#4.2) and [Compiler Backend](#4.3). For the programmatic interface to these components, see [Compiler API](#4.1).

## Architecture Overview

The REDscript compiler is organized into a layered architecture with clear separation between frontend analysis, backend code generation, and user-facing APIs. The system processes REDscript source code through multiple stages to produce executable bytecode.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["redscript-cli"]
        SCC["scc-cli / scc C API"]
    end
    
    subgraph "Compiler API Layer"
        CompAPI["Compilation struct"]
        Diagnostics["Diagnostics system"]
        SourceMap["SourceMap"]
    end
    
    subgraph "Frontend Components"
        Parser["parser::parse_modules"]
        NameRes["NameResolution"]
        TypeInf["TypeInference"]
        Lower["Lower"]
        Symbols["Symbols"]
    end
    
    subgraph "Backend Components"
        Mono["Monomorphizer"]
        Assemble["Bytecode Assembly"]
        Bundle["ScriptBundle"]
    end
    
    subgraph "Supporting Systems"
        TypeInt["TypeInterner"]
        Eval["Evaluator"]
        IR["IR (Intermediate Representation)"]
    end
    
    CLI --> CompAPI
    SCC --> CompAPI
    CompAPI --> Parser
    CompAPI --> NameRes
    CompAPI --> TypeInf
    CompAPI --> Mono
    
    Parser --> NameRes
    NameRes --> TypeInf
    TypeInf --> Lower
    Lower --> IR
    IR --> Mono
    Mono --> Assemble
    Assemble --> Bundle
    
    NameRes --> Symbols
    TypeInf --> Symbols
    Lower --> Symbols
    Symbols --> TypeInt
    NameRes --> Eval
```

Sources: [crates/compiler/api/src/lib.rs:24-109](), [crates/compiler/frontend/src/lib.rs:38-82](), [crates/cli/src/main.rs:231-250](), [crates/scc/shared/src/lib.rs:84-92]()

## Compilation Pipeline

The compilation process flows through distinct stages, each transforming the representation of the code while building up semantic information.

```mermaid
flowchart TD
    Source["REDscript Source Files"] --> Parse["parse_modules()"]
    Parse --> AST["ast::SourceModule"]
    
    AST --> NameResStage["NameResolution::new()"]
    NameResStage --> ResolutionScope["populate_globals()"]
    ResolutionScope --> InferStage["TypeInference::new()"]
    
    subgraph "Frontend Processing"
        InferStage --> Methods["Process Methods"]
        InferStage --> Fields["Process Fields"] 
        InferStage --> Functions["Process Functions"]
        Methods --> LowerFunc["Lower::function()"]
        Fields --> LowerConst["Lower::constant()"]
        Functions --> LowerFunc
        LowerFunc --> IRBlock["ir::Block"]
        LowerConst --> IRConst["ir::Const"]
    end
    
    subgraph "Backend Processing"
        IRBlock --> MonoStage["monomorphize()"]
        IRConst --> MonoStage
        MonoStage --> BytecodeGen["Bytecode Generation"]
        BytecodeGen --> FinalBundle["ScriptBundle output"]
    end
    
    subgraph "Symbol Management"
        SymbolTable["Symbols<'ctx>"]
        TypeDefs["TypeDef entries"]
        FuncDefs["Function entries"]
        SymbolTable --> TypeDefs
        SymbolTable --> FuncDefs
    end
    
    NameResStage --> SymbolTable
    InferStage --> SymbolTable
    LowerFunc --> SymbolTable
```

Sources: [crates/compiler/frontend/src/lib.rs:38-82](), [crates/compiler/frontend/src/stages/infer.rs:32-212](), [crates/compiler/frontend/src/lower.rs:68-88]()

## Core Data Structures

The compiler operates on several key data structures that represent different stages of the compilation process and maintain semantic information throughout.

| Component | Purpose | Key Types | Location |
|-----------|---------|-----------|----------|
| **Symbols** | Symbol table and type definitions | `Symbols<'ctx>`, `TypeDef`, `Aggregate` | [frontend/src/symbols/]() |
| **AST** | Source code representation | `ast::SourceModule`, `ast::SourceExpr` | [ast crate]() |
| **IR** | Intermediate representation | `ir::Block`, `ir::Expr`, `ir::Stmt` | [frontend/src/ir/]() |
| **Type System** | Type inference and checking | `PolyType`, `TypeApp`, `TypeInterner` | [frontend/src/types/]() |
| **Diagnostics** | Error and warning reporting | `Diagnostic`, `CompileErrorReporter` | [frontend/src/diagnostic/]() |

## Component Interactions

The following diagram shows the key interactions between compiler components during a typical compilation:

```mermaid
sequenceDiagram
    participant API as "Compilation API"
    participant Parser as "Parser"
    participant NameRes as "NameResolution"
    participant TypeInf as "TypeInference" 
    participant Lower as "Lower"
    participant Backend as "Backend"
    
    API->>Parser: parse_files(sources)
    Parser-->>API: Vec<ast::SourceModule>
    
    API->>NameRes: NameResolution::new(modules, symbols)
    NameRes->>NameRes: populate_globals()
    NameRes-->>API: TypeInference stage
    
    API->>TypeInf: progress().finish()
    TypeInf->>Lower: Lower::function() for each function
    Lower-->>TypeInf: LoweredFunction
    TypeInf-->>API: LoweredCompilationUnit
    
    API->>Backend: monomorphize(unit, symbols)
    Backend-->>API: Updated ScriptBundle
    
    API->>API: flush() to file
```

Sources: [crates/compiler/api/src/lib.rs:46-92](), [crates/compiler/frontend/src/stages/infer.rs:32-212](), [crates/compiler/frontend/src/stages/resolution.rs:287-385]()

## Frontend Stages

### Name Resolution
The `NameResolution` stage processes module imports, builds symbol tables, and resolves type and function references. It handles:

- Import processing and visibility rules
- Type definition registration (`TypeDef` creation)
- Method and field resolution within classes
- Free function registration

Key entry point: `NameResolution::new()` in [crates/compiler/frontend/src/stages/resolution.rs:54-74]()

### Type Inference
The `TypeInference` stage performs semantic analysis and type checking:

- Polymorphic type inference using `PolyType`
- Constraint solving for generic types
- Method signature validation
- Type compatibility checking

Key entry point: `TypeInference::finish()` in [crates/compiler/frontend/src/stages/infer.rs:32-212]()

### Lowering
The `Lower` component transforms AST into intermediate representation:

- Expression lowering with type coercion
- Control flow analysis
- Local variable management
- Closure capture analysis

Key entry point: `Lower::function()` in [crates/compiler/frontend/src/lower.rs:68-88]()

Sources: [crates/compiler/frontend/src/stages/resolution.rs:54-74](), [crates/compiler/frontend/src/stages/infer.rs:32-212](), [crates/compiler/frontend/src/lower.rs:68-88]()

## Backend Processing

The backend takes the lowered IR and generates final bytecode through:

### Monomorphization
Specializes generic types and functions for concrete usage:
- Resolves type parameters to concrete types
- Generates specialized function instances
- Eliminates polymorphic constructs

### Bytecode Assembly  
Translates IR to REDengine bytecode:
- Instruction generation
- Local variable allocation
- Control flow encoding
- Constant pool management

The backend is invoked through `PoolMappings::into_monomorphizer()` as shown in [crates/scc/shared/src/lib.rs:78-92]().

Sources: [crates/scc/shared/src/lib.rs:78-92](), [crates/compiler/backend/tests/bytecode.rs:44-48]()

## Error Handling and Diagnostics

The compiler uses a comprehensive diagnostic system for error reporting:

```mermaid
graph TB
    subgraph "Error Sources"
        ParseErr["Parse Errors"]
        NameErr["Name Resolution Errors"] 
        TypeErr["Type Errors"]
        LowerErr["Lowering Errors"]
        BackendErr["Backend Errors"]
    end
    
    subgraph "Diagnostic System"
        Reporter["CompileErrorReporter"]
        Diagnostic["Diagnostic<'ctx>"]
        Level["DiagnosticLevel"]
    end
    
    subgraph "Output"
        Display["Error Display"]
        Filtering["DiagnosticFilter"]
        Logging["log::error!/log::warn!"]
    end
    
    ParseErr --> Reporter
    NameErr --> Reporter
    TypeErr --> Reporter
    LowerErr --> Reporter
    BackendErr --> Reporter
    
    Reporter --> Diagnostic
    Diagnostic --> Level
    Level --> Filtering
    Filtering --> Display
    Display --> Logging
```

The diagnostic system supports different severity levels and filtering, with output formatting that includes source location information.

Sources: [crates/compiler/api/src/lib.rs:111-148](), [crates/compiler/frontend/src/diagnostic/](), [crates/cli/src/main.rs:244-246]()

---

