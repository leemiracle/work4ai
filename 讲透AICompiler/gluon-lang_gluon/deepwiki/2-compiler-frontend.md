<!-- source: DeepWiki mcp.deepwiki.com · repo gluon-lang/gluon · page 2 Compiler Frontend · fetched 2026-11-17 -->

# Compiler Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/src/ast.rs](base/src/ast.rs)
- [parser/src/grammar.lalrpop](parser/src/grammar.lalrpop)
- [parser/src/lib.rs](parser/src/lib.rs)
- [parser/tests/basic.rs](parser/tests/basic.rs)
- [src/compiler_pipeline.rs](src/compiler_pipeline.rs)
- [src/import.rs](src/import.rs)
- [src/lib.rs](src/lib.rs)
- [src/query.rs](src/query.rs)
- [vm/src/macros.rs](vm/src/macros.rs)

</details>



The compiler frontend in Gluon is responsible for transforming source code into a format suitable for optimization and execution by the virtual machine. It encompasses parsing, macro expansion, name resolution, type checking, and desugaring of the initial source code. For information about the virtual machine and bytecode execution, see [Virtual Machine](#4).

## Overview of the Compilation Pipeline

The Gluon compiler processes source code through a series of well-defined stages. Each stage transforms the program representation into a form that is progressively closer to execution.

```mermaid
flowchart TD
    SourceCode[/"Gluon Source Code (.glu)"/] --> Parse

    subgraph "Compiler Frontend"
        Parse["Parser
        Converts text to AST"] --> MacroExpand
        
        MacroExpand["Macro Expansion
        Processes macros like import!"] --> Rename
        
        Rename["Symbol Renaming
        Resolves identifier scopes"] --> MetadataExtract
        
        MetadataExtract["Metadata Extraction
        Collects comments, attributes"] --> InfixReparse
        
        InfixReparse["Infix Reparse
        Resolves custom operators"] --> TypeCheck
        
        TypeCheck["Type Checking
        Infers and verifies types"] --> CoreExpr
        
        CoreExpr["Core Expressions
        Simplifies AST to core forms"]
    end
    
    CoreExpr --> Optimize["Core Optimization"]
    Optimize --> BytecodeCompile["Bytecode Compilation"]
    BytecodeCompile --> Execution["VM Execution"]
    
    classDef frontend fill:#f9f9f9,stroke:#333,stroke-width:2px
    class Parse,MacroExpand,Rename,MetadataExtract,InfixReparse,TypeCheck,CoreExpr frontend
```

Sources: [src/compiler_pipeline.rs:95-633](), [src/lib.rs:479-555]()

## Core Components

The frontend consists of several key components that work together to process source code:

```mermaid
classDiagram
    class "ModuleCompiler" {
        +database: OwnedDb~dyn Compilation~
        +symbols: Symbols
        +include_implicit_prelude()
        +mut_symbols()
    }
    
    class "ThreadExt" {
        <<trait>>
        +parse_expr()
        +typecheck_expr()
        +load_script()
        +run_expr()
    }
    
    class "Typecheckable" {
        <<trait>>
        +typecheck()
        +typecheck_expected()
    }
    
    class "MacroExpandable" {
        <<trait>>
        +expand_macro()
    }
    
    class "Error" {
        +Parse(InFile~parser::Error~)
        +Typecheck(InFile~check::typecheck::HelpError~)
        +IO(IoError)
        +VM(vm::Error)
        +merge()
    }
    
    class "CompilerDatabase" {
        +storage: salsa::Storage
        +state: Arc~Mutex~State~~
        +thread: Option~RootedThread~
        +snapshot()
        +fork()
    }
    
    ModuleCompiler --> CompilerDatabase: uses
    ThreadExt --> ModuleCompiler: creates
    Typecheckable ..> ThreadExt: implemented by pipeline stages
    MacroExpandable ..> ThreadExt: implemented by pipeline stages
```

Sources: [src/lib.rs:332-342](), [src/lib.rs:430-760](), [src/compiler_pipeline.rs:142-253](), [src/compiler_pipeline.rs:470-517](), [src/query.rs:135-296]()

## Front-End Entry Points

The `ThreadExt` trait provides the main entry points for using the Gluon compiler frontend. It's implemented on the `Thread` type, allowing code evaluation from strings or files.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Thread as "Thread (with ThreadExt)"
    participant Frontend as "Compiler Frontend"
    participant VM as "Virtual Machine"
    
    App->>Thread: run_expr("let x = 1 + 2", ...)
    Thread->>Frontend: parse_expr(...)
    Frontend->>Frontend: expand_macro(...)
    Frontend->>Frontend: rename(...)
    Frontend->>Frontend: typecheck(...)
    Frontend->>VM: compile_script(...)
    VM->>VM: execute compiled code
    VM->>Thread: return result
    Thread->>App: return typed value
```

Key methods for interacting with the compiler:

| Method | Purpose |
|--------|---------|
| `parse_expr` | Parses source code to AST only |
| `typecheck_expr` | Parses and typechecks an expression |
| `typecheck_str` | Parses and typechecks a source string |
| `load_script` | Compiles and loads a script, storing it in the VM |
| `load_file` | Loads and compiles a file from disk |
| `run_expr` | Compiles and executes an expression, returning its value |
| `load_script_async` | Async version of load_script |
| `run_expr_async` | Async version of run_expr |

Sources: [src/lib.rs:446-760]()

## Parser and AST

The parser converts Gluon source code into an Abstract Syntax Tree (AST) representation. The parser is implemented using LALRPOP, a Rust parser generator.

```mermaid
flowchart LR
    SourceCode[/"Source Code"/] --> Tokenizer
    Tokenizer --> Layout["Layout Processor"]
    Layout --> Parser
    Parser --> AST[/"Abstract Syntax Tree"/]
    
    subgraph "Parser Components"
        Tokenizer["Tokenizer
        (token.rs)"]
        Layout
        Parser["LALRPOP Grammar
        (grammar.lalrpop)"]
    end
    
    subgraph "AST Structures"
        Expr["Expr
        - App
        - Lambda
        - LetBindings
        - etc."]
        
        Pattern["Pattern
        - Constructor
        - Record
        - Tuple
        - etc."]
        
        Type["AstType
        - Forall
        - Function
        - Record
        - etc."]
    end
    
    AST --> Expr
    AST --> Pattern
    AST --> Type
```

The AST is defined in `base/src/ast.rs` and represents all language constructs in Gluon.

### Key Parser Functions

| Function | Purpose |
|----------|---------|
| `parse_expr` | Parses a string into an AST expression |
| `parse_partial_expr` | Parses while preserving error information |
| `reparse_infix` | Reparses infix expressions with proper precedence |

Sources: [parser/src/lib.rs:388-435](), [parser/src/lib.rs:519-648](), [base/src/ast.rs:427-566]()

## Macro Expansion and Imports

Gluon supports compile-time macros that transform code during compilation. The most important built-in macro is `import!` which loads external modules.

```mermaid
flowchart TD
    MacroExpr[/"Expression with Macros"/] --> MacroVisitor
    
    subgraph "Macro Expansion"
        MacroVisitor["MacroVisitor
        Identifies macro invocations"] --> MacroExpander
        
        MacroExpander["MacroExpander
        Calls appropriate macro implementation"] --> Macro
        
        Macro["Macro Implementation
        (e.g., Import, LiftIo)"] --> ExpandedExpr
    end
    
    subgraph "Import Macro"
        ModuleName["Module Name"] --> ImportMacro
        
        ImportMacro["Import Macro"] --> LookupStdLib["Check Standard Library"]
        ImportMacro --> LookupExtern["Check Extern Modules"]
        ImportMacro --> LookupFiles["Search Filesystem"]
        
        LookupStdLib --> ModuleContent
        LookupExtern --> ModuleContent
        LookupFiles --> ModuleContent
        
        ModuleContent --> ParseModule["Parse Module"]
        ParseModule --> TypecheckModule["Typecheck Module"]
    end
    
    ExpandedExpr[/"AST with Expanded Macros"/] --> NextStage
```

The import system supports:
- Built-in standard library modules
- Externally registered modules (from Rust code)
- Modules loaded from the filesystem

Sources: [vm/src/macros.rs:447-517](), [src/import.rs:308-352](), [src/import.rs:456-611]()

## Type Checking Process

Type checking in Gluon involves inferring types for expressions and verifying type correctness. The type system supports Hindley-Milner type inference with extensions.

```mermaid
flowchart TD
    AST[/"AST after Macro Expansion"/] --> Typecheck
    
    subgraph "Type Checking"
        Typecheck["Typecheck
        (check/src/typecheck.rs)"] --> Unification["Type Unification"]
        
        Unification --> TypeInference["Type Inference"]
        
        TypeInference --> Substitution["Type Substitution
        Applies inferred types"]
        
        TypeInference --> ImplicitResolver["Implicit Parameter Resolution"]
        
        Substitution --> TypedAST
    end
    
    TypedAST[/"AST with Type Information"/] --> CoreGen["Core Expression Generation"]
```

The type checking process:
1. Assigns type variables to expressions without explicit types
2. Generates constraints based on how expressions are used
3. Unifies constraints to find concrete types
4. Applies the resulting substitution to the AST

Sources: [src/compiler_pipeline.rs:544-633](), [src/lib.rs:501-523]()

## Integration with the Query System

The compiler frontend uses a Salsa-based query system to cache intermediate compilation artifacts and avoid redundant work.

```mermaid
classDiagram
    class "CompilerDatabase" {
        +state: Arc~Mutex~State~~
        +thread: Option~RootedThread~
        +snapshot()
        +fork()
    }
    
    class "Compilation" {
        <<trait>>
        +module_text()
        +typechecked_source_module()
        +module_type()
        +core_expr()
        +compiled_module()
        +import()
    }
    
    class "State" {
        +code_map: CodeMap
        +inline_modules: FnvMap~String, Arc~Cow~str~~~
        +index_map: FnvMap~String, BytePos~
        +add_filemap()
        +get_filemap()
    }
    
    CompilerDatabase --|> Compilation: implements
    CompilerDatabase o-- State: contains
```

The query system provides:
- Caching of parsed modules
- Dependency tracking between modules
- Incremental recompilation of changed modules
- Detection of cyclic dependencies

Sources: [src/query.rs:134-184](), [src/query.rs:357-443](), [src/query.rs:546-569]()

## Frontend Public API

The frontend provides a high-level API through the `ThreadExt` trait. This example demonstrates the basic usage of the frontend to evaluate code:

```rust
// Parse and evaluate an expression
let (result, typ) = thread.run_expr::<i32>("example", "1 + 2 * 3");
assert_eq!(result, 7);

// Load and execute a file
thread.load_file("my_module.glu");

// Import and use a module
let (result, _) = thread.run_expr::<String>(
    "example",
    "let string = import! \"std/string.glu\" in string.trim \"  Hello  \""
);
assert_eq!(result, "Hello");
```

The API can be used synchronously or asynchronously, depending on the application's needs. The asynchronous API is particularly useful for integrating Gluon into applications that use async/await patterns.

Sources: [src/lib.rs:685-760](), [src/lib.rs:640-664]()

## Error Handling

The frontend uses a comprehensive error handling system that can report precise source locations for errors.

```mermaid
classDiagram
    class "Error" {
        +Parse(InFile~parser::Error~)
        +Typecheck(InFile~check::typecheck::HelpError~)
        +IO(IoError)
        +VM(vm::Error)
        +Macro(InFile~macros::Error~)
        +Multiple(Errors~Error~)
        +merge()
        +emit()
    }
    
    class "Salvage~T, E~" {
        +value: Option~T~
        +error: E
    }
    
    class "SalvageResult~T, E~" {
        <<type>>
        Result~T, Salvage~T, E~~
    }
    
    Error -- Salvage: used in
    Salvage -- SalvageResult: used in
```

The `Salvage` type allows for partial error recovery, preserving as much information as possible from a failed compilation to provide better error messages and partial completion.

Sources: [src/lib.rs:93-279](), [src/compiler_pipeline.rs:46-54]()

## Summary

The Gluon compiler frontend is a comprehensive system for transforming source code into an executable form. It follows a well-defined pipeline that progressively transforms the program through various stages, checking for errors and optimizing the code along the way. The frontend provides both synchronous and asynchronous APIs for integrating Gluon into applications, with support for file loading, module imports, and direct expression evaluation.

---

