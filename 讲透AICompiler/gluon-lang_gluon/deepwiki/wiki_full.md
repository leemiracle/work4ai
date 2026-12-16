# Page: Gluon Overview

# Gluon Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [base/Cargo.toml](base/Cargo.toml)
- [build.rs](build.rs)
- [c-api/Cargo.toml](c-api/Cargo.toml)
- [check/Cargo.toml](check/Cargo.toml)
- [parser/Cargo.toml](parser/Cargo.toml)
- [repl/Cargo.toml](repl/Cargo.toml)
- [scripts/before_deploy.sh](scripts/before_deploy.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install_cross.sh](scripts/install_cross.sh)
- [scripts/install_mdbook.sh](scripts/install_mdbook.sh)
- [scripts/install_sccache.sh](scripts/install_sccache.sh)
- [tests/api.rs](tests/api.rs)
- [tests/io.rs](tests/io.rs)
- [tests/main.rs](tests/main.rs)
- [tests/parallel.rs](tests/parallel.rs)
- [tests/support/mod.rs](tests/support/mod.rs)
- [tests/tutorial.rs](tests/tutorial.rs)
- [tests/vm.rs](tests/vm.rs)
- [vm/Cargo.toml](vm/Cargo.toml)

</details>



Gluon is a statically-typed, functional programming language designed for application embedding. This page provides an overview of the language, its architecture, and key features. For detailed information about specific components, refer to the linked pages throughout this document.

## Purpose and Design Goals

Gluon was created to serve as an embeddable scripting language with strong type safety guarantees. According to the project documentation, it has several key design goals:

- **Embeddable**: Like Lua, Gluon is meant to be included in other programs to extend their functionality
- **Statically typed**: Uses a Hindley-Milner based type system with extensions
- **Tiny**: Small implementation footprint and easy to learn
- **Strict**: Uses strict evaluation (not lazy) for more predictable behavior
- **Modular**: Split into parser, type checker, virtual machine, and compiler components

Sources: [README.md:320-336](), [Cargo.toml:11-12]()

## Key Features

Gluon offers several features that make it particularly suitable for embedding in applications:

| Feature | Description |
|---------|-------------|
| Static typing | Makes interfaces between Gluon and host applications safer and more efficient |
| Type inference | Minimizes the need for explicit type annotations while maintaining type safety |
| Simple embedding | Minimal boilerplate for marshalling values between Gluon and host applications |
| UTF-8 by default | Built-in support for Unicode with UTF-8 encoded strings |
| Separate heaps | Each Gluon thread uses a separate heap, reducing garbage collection overhead |
| Thread safety | Multiple Gluon programs can run in parallel safely |

Sources: [README.md:7-24](), [tests/parallel.rs:16-90]()

## Architecture Overview

Gluon's architecture consists of several core components that work together to parse, check, compile, and execute code.

```mermaid
graph TB
    Parser["Parser (parser/src/lib.rs)"] --> TypeChecker["Type Checker (check/src/typecheck.rs)"]
    TypeChecker --> Compiler["Compiler (vm/src/compiler.rs)"]
    Compiler --> VM["Virtual Machine (vm/src/vm.rs)"]
    
    AST["AST (base/src/ast.rs)"] --> Parser
    AST --> TypeChecker
    
    TypeSystem["Type System (base/src/types/mod.rs)"] --> TypeChecker
    TypeChecker --> ImplicitResolver["Implicit Resolution (check/src/implicits.rs)"]
    
    VM --> ThreadSystem["Thread System (vm/src/thread.rs)"]
    VM --> GC["Garbage Collector (vm/src/gc.rs)"]
    VM --> ValueSystem["Value System (vm/src/value.rs)"]
    
    API["VM API (vm/src/api/mod.rs)"] --> VM
    
    Frontend["Compiler Frontend (src/lib.rs)"] --> Parser
    Frontend --> TypeChecker
    Frontend --> Compiler
    Frontend --> VM
    
    REPL["REPL (repl/src/repl.rs)"] --> Frontend
    CApi["C API (c-api/src/lib.rs)"] --> API
```

Sources: [parser/Cargo.toml:1-16](), [check/Cargo.toml:1-15](), [vm/Cargo.toml:1-16](), [base/Cargo.toml:1-15](), [c-api/Cargo.toml:1-14](), [repl/Cargo.toml:1-14]()

### Compilation and Execution Pipeline

The following diagram illustrates how Gluon code flows through the system from source to execution:

```mermaid
flowchart LR
    SourceCode["Source Code (.glu)"] --> Parser["Parser"]
    
    subgraph "Frontend Phases"
        Parser --> Rename["Symbol Renaming"]
        Rename --> Metadata["Metadata Extraction"]
        Metadata --> InfixReparse["Infix Reparse"]
        InfixReparse --> TypeCheck["Type Checking"]
        TypeCheck --> CoreExpr["Core Expression"]
    end
    
    CoreExpr --> Optimize["Optimization"]
    Optimize --> Compiler["Bytecode Compilation"]
    Compiler --> CompiledModule["Compiled Module"]
    
    subgraph "Execution"
        CompiledModule --> Thread["Thread Creation"]
        Thread --> Execution["Bytecode Execution"]
        Execution --> Result["Execution Result"]
    end
```

Sources: [vm/src/compiler.rs](), [check/src/typecheck.rs](), [vm/src/thread.rs]()

## Core Components

### Parser

The parser transforms Gluon source code into an Abstract Syntax Tree (AST). It handles syntax parsing, operator precedence, and initial validation of the code structure.

Sources: [parser/Cargo.toml:1-16](), [parser/src/lib.rs]()

### Type Checker

The type checker performs Hindley-Milner type inference with extensions. It validates that the program is well-typed, infers types where not explicitly specified, and handles:

- Type unification
- Generics
- Implicit parameters
- Kind checking
- Type alias resolution

Sources: [check/Cargo.toml:1-15](), [check/src/typecheck.rs](), [check/src/implicits.rs]()

### Virtual Machine

The VM executes compiled Gluon bytecode. Key components include:

```mermaid
graph TD
    GlobalVmState["GlobalVmState (vm/src/vm.rs)"] --> Thread["Thread (vm/src/thread.rs)"]
    Thread --> Context["Context (vm/src/thread.rs)"]
    Context --> Stack["Stack (vm/src/stack.rs)"]
    Context --> GC["Garbage Collector (vm/src/gc.rs)"]
    
    Stack --> Value["Value (vm/src/value.rs)"]
    Value --> GCPtr["GCPtr (vm/src/gc.rs)"]
    GC --> GCPtr
```

The VM handles:
- Thread creation and management
- Garbage collection
- Value representation and manipulation
- Function application
- Module loading and caching

Sources: [vm/Cargo.toml:16-49](), [vm/src/vm.rs](), [vm/src/thread.rs](), [vm/src/gc.rs]()

## Type System

Gluon's type system is based on Hindley-Milner with extensions:

```mermaid
classDiagram
    class Type {
        <<enum>>
        +Hole
        +Opaque
        +Error
        +Builtin(BuiltinType)
        +Forall(Generics, Type)
        +App(Type, Types)
        +Function(ArgType, Type, Type)
        +Record(Type)
        +Variant(Type)
        +Effect(Type)
        +Alias(AliasRef, Type)
    }
    
    class ArcType {
        +Arc~Type~ typ
        +Flags flags
    }
    
    class TypeInfo {
        +alias : Option~Alias~
        +typ : ArcType
    }
    
    class Substitution {
        +new_var()
        +union()
        +real()
    }
    
    Type --* ArcType : "contained in"
    ArcType --> TypeInfo : "defines"
    Substitution --> Type : "substitutes"
```

Sources: [base/src/types/mod.rs](), [check/src/substitution.rs](), [check/src/typecheck.rs]()

## Integration with Host Applications

### Embedding in Rust

Gluon can be embedded in Rust applications with minimal code:

```rust
// Simple example of embedding Gluon in Rust
use gluon::{new_vm, ThreadExt};

let vm = new_vm();
let (result, _) = vm.run_expr::<i32>("example", "1 + 2").unwrap();
assert_eq!(result, 3);
```

Calling Gluon functions from Rust:

```rust
// Get a function from Gluon
let mut add: FunctionRef<fn(i32, i32) -> i32> = vm.get_global("add").unwrap();

// Call the function
let result = add.call(1, 2).unwrap();
assert_eq!(result, 3);
```

Sources: [tests/tutorial.rs:20-32](), [tests/api.rs:51-72]()

### Calling Rust from Gluon

Rust functions can be exposed to Gluon through the VM API:

```rust
fn factorial(x: i32) -> i32 {
    if x <= 1 { 1 } else { x * factorial(x - 1) }
}

// Register the function with Gluon
add_extern_module(&vm, "factorial", |thread| {
    ExternModule::new(thread, primitive!(1, factorial))
});

// Now it can be called from Gluon code
let expr = "let factorial = import! factorial; factorial 5";
let (result, _) = vm.run_expr::<i32>("example", expr).unwrap();
assert_eq!(result, 120);
```

Sources: [tests/tutorial.rs:34-63](), [tests/api.rs:74-121]()

### C API

For non-Rust applications, Gluon provides a C API that allows for integration with other programming languages.

Sources: [c-api/Cargo.toml:1-14](), [README.md:309-312]()

## Usage Examples

### Basic Syntax

```
// Hello world
let io = import! std.io
io.print "Hello world!"

// Factorial function
let factorial n : Int -> Int =
    if n < 2
    then 1
    else n * factorial (n - 1)

factorial 10
```

Sources: [README.md:28-44](), [tests/vm.rs:150-159]()

### Working with Records

```
// Create and use a record
let record = { x = 1, y = 2.0, z = "hello" }
record.x + 10
```

Sources: [tests/vm.rs:71-89](), [tests/vm.rs:92-108]()

### Algebraic Data Types

```
// Define an Option type
type Option a = | None | Some a

// Use the Option type
let maybe_value = Some 42
match maybe_value with
| None -> 0
| Some x -> x
```

Sources: [tests/vm.rs:136-148](), [tests/vm.rs:420-467]()

## Development Tools

### REPL

Gluon includes a Read-Eval-Print Loop (REPL) for interactive development with features like:
- Evaluating expressions
- Binding variables
- Checking types with `:t expression`
- Loading files with `:l path_to_file`
- Tab completion for identifiers and record fields

Sources: [README.md:229-254](), [repl/Cargo.toml:1-14](), [repl/src/main.rs]()

### Editor Integration

- **Visual Studio Code Extension**: Provides syntax highlighting and completion
- **Vim Plugin**: Offers syntax highlighting and indentation
- **Language Server**: Supports code completion and formatting

Sources: [README.md:258-287]()

## Conclusion

Gluon is a functional, statically-typed language designed specifically for application embedding. It provides powerful type safety features while maintaining ease of integration, particularly for Rust applications. Its modular architecture allows applications to use only the components they need, making it flexible for different use cases.

For more detailed information on specific components, refer to the [Compiler Frontend](#2), [Type System](#3), [Virtual Machine](#4), or [API and Integration](#5) pages.

Sources: [README.md:320-336](), [Cargo.toml:1-16]()

---

# Page: Compiler Frontend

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

# Page: Parser and AST

# Parser and AST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/src/ast.rs](base/src/ast.rs)
- [parser/src/grammar.lalrpop](parser/src/grammar.lalrpop)
- [parser/src/lib.rs](parser/src/lib.rs)
- [parser/tests/basic.rs](parser/tests/basic.rs)

</details>



This document covers Gluon's parser implementation, grammar definition, and Abstract Syntax Tree (AST) representation. The parser converts source code into an AST that can be processed by later compiler stages. For information about what happens after parsing, see [Compilation Pipeline](#2.2).

## Parser Architecture

The Gluon parser leverages LALRPOP (a Rust parser generator) with custom components for tokenization, whitespace-sensitive layout handling, and operator precedence.

### Parser Components Diagram

```mermaid
graph TB
    SourceCode["Source Code (.glu)"] --> Tokenizer["Tokenizer"]
    Tokenizer --> LayoutHandler["Layout Handler"]
    LayoutHandler --> LALRPOPParser["LALRPOP Parser"]
    LALRPOPParser --> RawAST["Raw AST"]
    RawAST --> InfixReparser["Infix Reparser"]
    InfixReparser --> FinalAST["Final AST"]
```

Sources: [parser/src/lib.rs:1-49](), [parser/src/token.rs](), [parser/src/layout.rs](), [parser/src/grammar.lalrpop](), [parser/src/infix.rs]()

The parser consists of:

1. **Tokenizer**: Converts source text into tokens (identifiers, literals, operators, etc.)
   - Implemented in [parser/src/token.rs]()

2. **Layout Handler**: Manages whitespace-sensitive parsing by translating indentation into explicit block markers
   - Implemented in [parser/src/layout.rs]()

3. **LALRPOP Parser**: Generated from the grammar definition in [parser/src/grammar.lalrpop]()

4. **Infix Reparser**: Post-processes the AST to handle operator precedence correctly
   - Implemented in [parser/src/infix.rs]()
   - Called in [parser/src/lib.rs:519-648]()

## Parsing Process

The main parsing functions are `parse_partial_expr` and `parse_partial_root_expr` in [parser/src/lib.rs:388-407](). These functions orchestrate the conversion of source code to an AST.

### Parsing Pipeline Diagram

```mermaid
sequenceDiagram
    participant SC as "Source Code"
    participant TK as "Tokenizer"
    participant LH as "Layout Handler"
    participant GP as "Grammar Parser"
    participant IR as "Infix Reparser"
    participant AST as "AST"
    
    SC->>TK: Raw text
    TK->>LH: Token stream
    LH->>GP: Layout-processed tokens
    GP->>IR: Raw AST
    IR->>AST: Final AST
    
    Note over GP,IR: Error recovery throughout
```

Sources: [parser/src/lib.rs:474-517]()

The parsing process includes:

1. **Tokenization**: Converting source text into tokens
2. **Layout Processing**: Handling whitespace-sensitive syntax
3. **Grammar Parsing**: Building the initial AST
4. **Error Recovery**: Attempting to continue parsing despite errors
5. **Infix Reparsing**: Adjusting the AST for correct operator precedence

## Grammar Definition

Gluon's grammar is defined in [parser/src/grammar.lalrpop]() using LALRPOP's grammar format. This defines the syntax for:

- Expressions (literals, identifiers, function applications, etc.)
- Patterns (for match expressions and bindings)
- Types (primitives, functions, records, variants)
- Value and type bindings

Example grammar rules:

```
// Application expressions
AppExpr = {
    AtomicExpr,
    <expr: SpAtomicExpr> <implicit_args: Many1<ImplicitArg>> =>
        Expr::App { func: arena.alloc(expr), implicit_args, args: &mut [] },
    <expr: SpAtomicExpr> <implicit_args: Many<ImplicitArg>> <args: Many1<SpAtomicExpr>> =>
        Expr::App { func: arena.alloc(expr), implicit_args, args },
};

// Infix expressions and lambdas
InfixExpr = {
    AppExpr,
    "\\" <args: Many1<LambdaArgument>> "->" <body: SpExpr> =>
        Expr::Lambda(Lambda {
            id: new_ident(type_cache, env.from_str("")),
            args,
            body: arena.alloc(body),
        }),
    <lhs: Sp<AppExpr>> <op: Sp<Operator>> <rhs: Sp<InfixExpr>> =>
        Expr::Infix { lhs: arena.alloc(lhs), op, rhs: arena.alloc(rhs), implicit_args: &mut [], },
};
```

Sources: [parser/src/grammar.lalrpop:804-857]()

## AST Representation

The Abstract Syntax Tree is defined in [base/src/ast.rs]() and represents the structured form of Gluon programs.

### AST Structure Diagram

```mermaid
classDiagram
    class Expr {
        <<enum>>
        +Ident(TypedIdent)
        +Literal(Literal)
        +App{func, args}
        +Lambda(Lambda)
        +IfElse(Expr, Expr, Expr)
        +Match(Expr, [Alternative])
        +Infix{lhs, op, rhs}
        +Projection(Expr, Id, Type)
        +Record{typ, fields}
        +LetBindings(ValueBindings, Expr)
        +TypeBindings([TypeBinding], Expr)
        +Block([Expr])
    }
    
    class Pattern {
        <<enum>>
        +Ident(TypedIdent)
        +Constructor(TypedIdent, [Pattern])
        +Record{typ, fields}
        +Tuple{typ, elems}
        +Literal(Literal)
    }
    
    class ValueBinding {
        +metadata: BaseMetadata
        +name: SpannedPattern
        +typ: Option~AstType~
        +resolved_type: ArcType
        +args: [Argument]
        +expr: SpannedExpr
    }
    
    class TypeBinding {
        +metadata: BaseMetadata
        +name: Spanned~Id~
        +alias: SpannedAlias
        +finalized_alias: Option~Alias~
    }
    
    class RootExpr {
        +arena: Arc~Arena~
        +expr: *mut SpannedExpr
    }
    
    Expr --> Pattern: "uses in Match"
    Expr --> ValueBinding: "uses in LetBindings"
    Expr --> TypeBinding: "uses in TypeBindings"
    RootExpr --> "1" Expr: "contains"
```

Sources: [base/src/ast.rs:428-496](), [base/src/ast.rs:284-325](), [base/src/ast.rs:699-728](), [base/src/ast.rs:610-621](), [base/src/ast.rs:1342-1402]()

Key AST types:

1. **Expr**: The main expression type that represents all possible expressions in Gluon
   - Defined in [base/src/ast.rs:428-496]()
   - Variants include literals, identifiers, function applications, lambda expressions, etc.

2. **Pattern**: Used for pattern matching in `match` expressions and binding variables
   - Defined in [base/src/ast.rs:284-325]()
   - Variants include identifiers, constructors, records, tuples, and literals

3. **ValueBinding**: Represents value declarations (`let` bindings)
   - Defined in [base/src/ast.rs:699-728]()
   - Contains metadata, name pattern, type annotation, arguments, and expression

4. **TypeBinding**: Represents type declarations and type aliases
   - Defined in [base/src/ast.rs:610-621]()
   - Contains metadata, name, and type alias information

5. **RootExpr**: Top-level container for a complete AST
   - Defined in [base/src/ast.rs:1342-1402]()
   - Owns the arena allocator and the root expression

## Memory Management

The AST uses an arena allocator for efficient memory management of the many small, interlinked AST nodes.

### Arena Allocation Diagram

```mermaid
graph TD
    RootExpr["RootExpr"] --> Arena["Arena Allocator"]
    Arena --> Expr1["Expr Node 1"]
    Arena --> Expr2["Expr Node 2"]
    Arena --> Pattern1["Pattern Node 1"]
    Arena --> ValueBinding1["ValueBinding Node"]
    Expr1 --> Expr2
    Expr2 --> Pattern1
    ValueBinding1 --> Expr1
```

Sources: [base/src/ast.rs:1201-1240](), [base/src/ast.rs:1336-1402]()

The arena allocation system consists of:

1. **Arena**: Collection of typed arenas for different node types
   - Defined in [base/src/ast.rs:1242-1291]()

2. **mk_ast_arena! macro**: Creates a new arena with the appropriate lifetime
   - Defined in [base/src/ast.rs:1319-1334]()

3. **RootExpr**: Holds the arena and root expression pointer
   - Defined in [base/src/ast.rs:1342-1402]()
   - Ensures proper lifetime management of AST nodes

## AST Traversal

The AST can be traversed using the visitor pattern implemented with the `Visitor` and `MutVisitor` traits.

### Visitor Pattern Diagram

```mermaid
graph TD
    Visitor["Visitor/MutVisitor"] --> visit_expr["visit_expr()"]
    Visitor --> visit_pattern["visit_pattern()"]
    Visitor --> visit_typ["visit_typ()"]
    visit_expr --> walk_expr["walk_expr()"]
    visit_pattern --> walk_pattern["walk_pattern()"]
    
    walk_expr --> visit_expr_child["visit_expr() for children"]
    walk_expr --> visit_pattern_child["visit_pattern() for children"]
    walk_pattern --> visit_pattern_child2["visit_pattern() for children"]
```

Sources: [base/src/ast.rs:731-1021]()

The visitor pattern consists of:

1. **Visitor trait**: For read-only traversal of the AST
   - Defined in [base/src/ast.rs:736-763]()

2. **MutVisitor trait**: For traversal with modifications
   - Defined in [base/src/ast.rs:1026]()

3. **walk_* functions**: Helper functions to traverse child nodes
   - Defined in [base/src/ast.rs:765-1020]()

This pattern allows operations like type checking, optimization, and code generation to be implemented cleanly by focusing on relevant node types.

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler_pipeline.rs](src/compiler_pipeline.rs)
- [src/import.rs](src/import.rs)
- [src/lib.rs](src/lib.rs)
- [src/query.rs](src/query.rs)
- [vm/src/compiler.rs](vm/src/compiler.rs)
- [vm/src/macros.rs](vm/src/macros.rs)
- [vm/src/types.rs](vm/src/types.rs)

</details>



## Purpose and Scope

This document describes the step-by-step process of how Gluon transforms source code into executable bytecode. It covers the entire compilation pipeline from parsing source text to bytecode generation. For information about the parser's internal workings, see [Parser and AST](#2.1). For details about the VM execution, see [VM Core](#4.1).

The Gluon compilation pipeline is designed as a series of discrete, composable stages. This architecture allows for both full compilation (from source to execution) and partial compilation (stopping at any intermediate stage, such as type checking).

## Compilation Pipeline Overview

```mermaid
flowchart TD
    SourceCode["Source Code (.glu)"] --> Parsing
    
    subgraph Pipeline["Compilation Pipeline Stages"]
        direction TB
        Parsing["Parsing"] --> MacroExpansion["Macro Expansion"]
        MacroExpansion --> Renaming["Symbol Renaming"]
        Renaming --> MetadataExtraction["Metadata Extraction"]
        MetadataExtraction --> InfixReparsing["Infix Operator Reparsing"]
        InfixReparsing --> TypeChecking["Type Checking"]
        TypeChecking --> CoreExprGen["Core Expression Generation"]
        CoreExprGen --> Optimization["Optimization"]
        Optimization --> BytecodeCompilation["Bytecode Compilation"]
    end
    
    BytecodeCompilation --> CompiledModule["Compiled Module"]
    CompiledModule --> VMExecution["VM Execution"]
    
    style Pipeline fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [src/compiler_pipeline.rs:95-134](), [vm/src/compiler.rs:583-601]()

## Pipeline Components and Traits

Gluon's compiler pipeline is organized around a set of traits defining transformations between compilation stages. Each stage produces a value that can be passed to the next stage. This design ensures a proper sequence of compilation steps and allows for salvaging partial results on failure.

```mermaid
classDiagram
    class MacroExpandable {
        +expand_macro(): MacroValue
    }
    
    class Renameable {
        +rename(): Renamed
    }
    
    class MetadataExtractable {
        +extract_metadata(): WithMetadata
    }
    
    class InfixReparseable {
        +reparse_infix(): InfixReparsed
    }
    
    class Typecheckable {
        +typecheck(): TypecheckValue
        +typecheck_expected(): TypecheckValue
    }
    
    class Compileable {
        +compile(): CompileValue
    }
    
    class Executable {
        +run_expr(): ExecuteValue
        +load_script(): ()
    }
    
    MacroExpandable <|-- Renameable
    Renameable <|-- MetadataExtractable
    MetadataExtractable <|-- InfixReparseable
    InfixReparseable <|-- Typecheckable
    Typecheckable <|-- Compileable
    Compileable <|-- Executable
```

Sources: [src/compiler_pipeline.rs:143-153](), [src/compiler_pipeline.rs:260-270](), [src/compiler_pipeline.rs:318-336](), [src/compiler_pipeline.rs:384-403](), [src/compiler_pipeline.rs:495-517](), [src/compiler_pipeline.rs:664-678](), [src/compiler_pipeline.rs:836-866]()

## Pipeline Stages in Detail

### 1. Parsing

The parsing stage transforms the source code text into an Abstract Syntax Tree (AST) representation.

- **Input**: Source code as a string
- **Output**: `OwnedExpr<Symbol>` (AST representation)
- **Implementation**: `parse_expr` in `src/compiler_pipeline.rs`

```mermaid
flowchart LR
    SourceText["Source Text"] --> Parser["parser::parse_expr"]
    Parser --> AST["OwnedExpr\<Symbol\>"]
```

Sources: [src/compiler_pipeline.rs:95-134]()

### 2. Macro Expansion

The macro expansion stage processes and expands any macros in the code.

- **Input**: `OwnedExpr<Symbol>` (AST)
- **Output**: `MacroValue<OwnedExpr<Symbol>>` (AST with expanded macros)
- **Implementation**: `expand_macro` method on the `MacroExpandable` trait

During macro expansion, the compiler uses a `MacroExpander` to find and expand macro invocations in the code. Macros are functions executed at compile time rather than runtime.

Sources: [src/compiler_pipeline.rs:142-253](), [vm/src/macros.rs:427-462]()

### 3. Symbol Renaming

The renaming stage resolves and renames symbols to handle scoping rules correctly.

- **Input**: `MacroValue<OwnedExpr<Symbol>>`
- **Output**: `Renamed<OwnedExpr<Symbol>>`
- **Implementation**: `rename` method on the `Renameable` trait

Sources: [src/compiler_pipeline.rs:259-316]()

### 4. Metadata Extraction

This stage extracts metadata from the AST, such as documentation comments and type information.

- **Input**: `Renamed<OwnedExpr<Symbol>>`
- **Output**: `WithMetadata<OwnedExpr<Symbol>>`
- **Implementation**: `extract_metadata` method on the `MetadataExtractable` trait

Sources: [src/compiler_pipeline.rs:317-384]()

### 5. Infix Reparsing

The infix reparsing stage handles infix operators, transforming them into function calls.

- **Input**: `WithMetadata<OwnedExpr<Symbol>>`
- **Output**: `InfixReparsed<OwnedExpr<Symbol>>`
- **Implementation**: `reparse_infix` method on the `InfixReparseable` trait

Sources: [src/compiler_pipeline.rs:385-468]()

### 6. Type Checking

The type checking stage analyzes the AST to ensure type correctness and infers types where needed.

- **Input**: `InfixReparsed<OwnedExpr<Symbol>>`
- **Output**: `TypecheckValue<OwnedExpr<Symbol>>` (typed AST)
- **Implementation**: `typecheck_expected` method on the `Typecheckable` trait

```mermaid
flowchart LR
    AST["InfixReparsed AST"] --> TypeChecker["typecheck_expr"]
    TypeChecker --> TypedAST["TypecheckValue\<AST\>"]
```

Sources: [src/compiler_pipeline.rs:469-633](), [src/compiler_pipeline.rs:544-566]()

### 7. Core Expression Generation

This stage converts the typed AST to core expressions, a simpler representation closer to the virtual machine.

- **Input**: `TypecheckValue<OwnedExpr<Symbol>>`
- **Output**: `CoreExpr` (included in `CompileValue`)
- **Implementation**: Core expression generation is part of the `compile` method on the `Compileable` trait

Sources: [src/compiler_pipeline.rs:645-823](), [src/compiler_pipeline.rs:769-787]()

### 8. Optimization

The optimization stage applies various optimizations to the core expressions.

- **Input**: `CoreExpr`
- **Output**: Optimized `CoreExpr` (included in `CompileValue`)
- **Implementation**: `core::optimize::optimize` function called during the compilation

Sources: [src/compiler_pipeline.rs:776-786]()

### 9. Bytecode Compilation

The bytecode compilation stage translates core expressions into VM bytecode instructions.

- **Input**: Optimized `CoreExpr`
- **Output**: `CompiledModule` containing VM instructions
- **Implementation**: `compile_expr` method in `vm/src/compiler.rs`

```mermaid
flowchart LR
    CoreExpr["Optimized CoreExpr"] --> BytecodeCompiler["vm::compiler::Compiler::compile_expr"]
    BytecodeCompiler --> CompiledModule["CompiledModule"]
```

Sources: [vm/src/compiler.rs:583-601](), [src/compiler_pipeline.rs:802-816]()

## Instruction Set

The Gluon VM uses a stack-based instruction set. These instructions are defined in the `Instruction` enum in `vm/src/types.rs`. Here's a summary of the main instruction categories:

### Stack Manipulation Instructions
- `Push` - Push a value onto the stack from a stack slot
- `PushInt`, `PushByte`, `PushFloat`, `PushString` - Push literals
- `PushUpVar` - Push an upvalue (closure variable)
- `Pop` - Pop values from the stack
- `Slide` - Remove values while preserving the top value

### Control Flow Instructions
- `Jump` - Unconditional jump
- `CJump` - Conditional jump
- `Call` - Call a function
- `TailCall` - Tail-call a function
- `Return` - Return from a function

### Data Structure Instructions
- `ConstructVariant` - Construct a tagged variant
- `ConstructRecord` - Construct a record
- `GetOffset` - Access a field by index
- `GetField` - Access a field by name
- `Split` - Split a data structure onto the stack

### Arithmetic Instructions
- `AddInt`, `SubtractInt`, `MultiplyInt`, `DivideInt`
- `AddFloat`, `SubtractFloat`, `MultiplyFloat`, `DivideFloat`
- `IntEQ`, `FloatEQ`, `ByteEQ` - Equality comparison

Sources: [vm/src/types.rs:54-219]()

## Incremental Compilation with Salsa

Gluon uses the Salsa framework for incremental compilation, which allows it to avoid recomputing unchanged parts of the code.

```mermaid
flowchart TD
    Module["Module"] --> ModuleText["module_text()"]
    ModuleText --> TypecheckedModule["typechecked_source_module()"]
    TypecheckedModule --> ModuleType["module_type()"]
    TypecheckedModule --> ModuleMetadata["module_metadata()"]
    TypecheckedModule --> CoreExpr["core_expr()"]
    CoreExpr --> CompiledModule["compiled_module()"]
    CompiledModule --> Global["global()"]
    
    ExternLoader["extern_loader()"] --> ExternModule["extern_module()"]
    ExternModule --> ModuleType
    ExternModule --> ModuleMetadata
    ExternModule --> Global
```

The query system is implemented in `src/query.rs` and provides the following key queries:

| Query Function | Purpose |
|----------------|---------|
| `module_text` | Retrieves the source text for a module |
| `typechecked_source_module` | Typechecks a module and returns the typed AST |
| `module_type` | Returns the type of a module |
| `module_metadata` | Returns the metadata for a module |
| `core_expr` | Generates core expressions for a module |
| `compiled_module` | Compiles a module to bytecode |
| `import` | Imports a module and its dependencies |
| `global` | Retrieves a compiled global value |

Sources: [src/query.rs:376-443](), [src/query.rs:546-569](), [src/query.rs:633-637]()

## ModuleCompiler and ThreadExt

The `ModuleCompiler` struct in `src/lib.rs` is the main driver of the compilation process. It holds the compilation state and provides methods to initiate compilation.

The `ThreadExt` trait provides high-level methods for compiling and running Gluon code:

| Method | Purpose |
|--------|---------|
| `parse_expr` | Parse source into an AST |
| `typecheck_expr` | Typecheck an expression |
| `compile_script` | Compile an expression to bytecode |
| `load_script` | Compile and load a script into the VM |
| `run_expr` | Compile and execute an expression |

```mermaid
flowchart LR
    ThreadExt["ThreadExt trait methods"] --> ModuleCompiler["ModuleCompiler"]
    ModuleCompiler --> CompilationTraits["Compilation Pipeline Traits"]
    CompilationTraits --> SalsaDatabase["CompilerDatabase (Salsa)"]
```

Sources: [src/lib.rs:331-344](), [src/lib.rs:430-796]()

## Import System Integration

The import system is tightly integrated with the compilation pipeline. When an import is encountered:

1. The module name is resolved to a file path
2. The source code is loaded
3. The module is compiled through the regular pipeline
4. The compiled module is stored in the VM's global environment

The `Import` macro handles this process, calling into the compilation pipeline as needed.

```mermaid
flowchart TD
    ImportMacro["Import Macro"] --> GetModuleSource["get_module_source()"]
    GetModuleSource --> CompilePipeline["Compilation Pipeline"]
    CompilePipeline --> StoreCompiledModule["Store in Global Environment"]
```

Sources: [src/import.rs:456-602](), [src/query.rs:523-543]()

## Error Handling and Recovery

The compilation pipeline is designed to handle errors gracefully and recover partial results where possible. The `SalvageResult` type is used throughout the pipeline to allow for partial results on failure.

```rust
pub type SalvageResult<T, E = Error> = crate::base::error::SalvageResult<T, E>;
```

This allows, for example, returning a type error but still providing the inferred type for editor tooling or subsequent compilation stages.

Sources: [src/compiler_pipeline.rs:46-48](), [src/compiler_pipeline.rs:90-93]()

## Summary

The Gluon compilation pipeline is a modular and composable system that transforms source code through multiple stages into executable bytecode. Each stage is represented by a trait, ensuring a proper sequence of compilation steps and allowing for recovery of partial results on failure.

The pipeline is integrated with an incremental compilation system based on Salsa, which tracks dependencies between compilation artifacts and avoids recomputing unchanged parts of the code. This architecture balances flexibility, error resilience, and compilation efficiency.

---

# Page: Module System and Imports

# Module System and Imports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler_pipeline.rs](src/compiler_pipeline.rs)
- [src/import.rs](src/import.rs)
- [src/lib.rs](src/lib.rs)
- [src/query.rs](src/query.rs)
- [vm/src/macros.rs](vm/src/macros.rs)

</details>



This document covers Gluon's module system and import mechanism, explaining how modules are organized, loaded, and used in the language. It describes the import resolution process, the prelude system, and how to integrate Rust functions as Gluon modules.

For information about the broader compilation pipeline, see [Compilation Pipeline](#2.2).

## Module Organization and File Structure

In Gluon, modules are files with the `.glu` extension. Module names in code use dot notation, which maps directly to file paths by replacing dots with directory separators.

```
module.name.example → module/name/example.glu
```

When a module is imported, it's identified within the VM by a symbol in the format `@module.name`, which is created by prepending `@` to the module name.

Sources:
- [src/import.rs:324-353]()
- [src/lib.rs:670-671]()

## Import System Architecture

```mermaid
graph TD
    subgraph "Import Mechanism"
        ImportMacro["import! macro\n(src/import.rs)"]
        ImportPaths["Import Paths\n(GLUON_PATH, ./paths)"]
        Importer["Importer Trait\n(import.rs)"]
        DefaultImporter["DefaultImporter\n(import.rs)"]
        StdLib["Standard Library\n(STD_LIBS array)"]
        ExternModules["External Modules\n(add_extern_module)"]
    end
    
    subgraph "Module Loading Flow"
        ModuleText["1. Module Text\nLoading"]
        Parse["2. Parsing"]
        MacroExpand["3. Macro Expansion"]
        Typecheck["4. Typechecking"]
        Compile["5. Compilation"]
        Execute["6. Execution"]
        Global["7. Global Environment\nStorage"]
    end
    
    ImportMacro --> ModuleText
    ModuleText --> Parse --> MacroExpand --> Typecheck --> Compile --> Execute --> Global
    
    ImportPaths --> ModuleText
    Importer --> ModuleText
    DefaultImporter --> Importer
    StdLib --> ModuleText
    ExternModules --> Global
```

Sources:
- [src/import.rs:203-212]()
- [src/compiler_pipeline.rs:545-632]()

### The `import!` Macro

The core of Gluon's module system is the `import!` macro, which handles module importing. This macro is expanded at compile time to:

1. Resolve the module name to source code
2. Load and compile the module if not already loaded
3. Store the compiled module in the VM's global environment
4. Replace the import expression with a reference to the loaded module

```gluon
// This expression
let string = import! "std.string"

// Gets expanded to something like
let string = @std.string
```

Sources:
- [src/import.rs:456-602]()
- [vm/src/macros.rs:490-517]()

### Import Resolution Process

```mermaid
flowchart TD
    ImportExpr["import! \"module.name\""]
    
    subgraph "1. Import Resolution"
        CheckStdLib["Check in Standard Library"]
        CheckPaths["Search in Import Paths"]
        CheckInline["Check inline modules"]
    end
    
    subgraph "2. Module Compilation"
        Parse["Parse source"]
        MacroExpand["Expand macros"]
        Rename["Rename symbols"]
        ExtractMeta["Extract metadata"]
        Typecheck["Typecheck module"]
        CoreExpr["Generate core expressions"]
        Compile["Compile to bytecode"]
        Execute["Execute module"]
        Store["Store in global environment"]
    end
    
    ImportExpr --> CheckStdLib
    
    CheckStdLib --> |"found"| Parse
    CheckStdLib --> |"not found"| CheckInline
    CheckInline --> |"found"| Parse
    CheckInline --> |"not found"| CheckPaths
    CheckPaths --> |"found"| Parse
    CheckPaths --> |"not found"| Error["Error: module not found"]
    
    Parse --> MacroExpand --> Rename --> ExtractMeta --> Typecheck --> CoreExpr --> Compile --> Execute --> Store
    
    Store --> GlobalRef["Reference: @module.name"]
```

When resolving an import, Gluon searches for modules in the following order:

1. Built-in standard library modules (in `STD_LIBS`)
2. Inline modules added with `add_module()`
3. Files on the filesystem in the configured import paths

Sources:
- [src/import.rs:307-353]()
- [src/query.rs:524-544]()

### Import Paths Configuration

Gluon searches for modules in these locations:

- Current directory (`./`) by default
- Paths specified in the `GLUON_PATH` environment variable
- Custom paths added with `Import::add_path()` or `Import::set_paths()`

```rust
// Add a custom import path
import.add_path("/path/to/modules");

// Set all import paths
import.set_paths(vec![PathBuf::from("/path/to/modules")]);
```

Sources:
- [src/import.rs:254-260]()
- [src/lib.rs:946-960]()

## The Prelude System

Gluon provides an implicit prelude that is automatically imported into every module, bringing common types and functions into scope.

```mermaid
graph TD
    subgraph "Prelude System"
        Module["Gluon Module"]
        ImplicitPrelude["Implicit Prelude (PRELUDE)"]
        StdPrelude["std.prelude"]
        CoreTypes["Core Types (Bool, IO, etc)"]
        CoreFunctions["Core Functions (+, -, show, etc)"]
    end
    
    Module --> ImplicitPrelude
    ImplicitPrelude --> StdPrelude
    StdPrelude --> CoreTypes
    StdPrelude --> CoreFunctions
```

The prelude in Gluon is defined in `src/lib.rs` as a constant string that imports common modules and functions. You can disable the implicit prelude by:

1. Adding `//@NO-IMPLICIT-PRELUDE` at the beginning of your file
2. Setting the `implicit_prelude` option to `false` in the compiler settings

Sources:
- [src/lib.rs:871-895]()
- [src/compiler_pipeline.rs:183-196]()

## External Modules (FFI)

Gluon allows exposing Rust functions and values as Gluon modules that can be imported with the `import!` macro.

```mermaid
flowchart TD
    RustFunc["Rust Function\nmy_module(thread: &Thread)"]
    AddExtern["add_extern_module(&thread, \"my_module\", my_module)"]
    ExternStorage["ExternLoader Registry"]
    GluonCode["import! \"my_module\""]
    
    RustFunc --> AddExtern --> ExternStorage
    GluonCode --> ImportMacro["import! Macro"]
    ImportMacro --> |"resolve"| ExternStorage
    ExternStorage --> |"load"| ModuleVal["Loaded Module"]
    ModuleVal --> |"reference"| GlobalRef["@my_module"]
```

### Defining an External Module

```rust
// Define an external module
fn my_module(thread: &Thread) -> vm::Result<ExternModule> {
    ExternModule::new(
        thread,
        record! {
            message => "Hello World!",
            greet => primitive!(1, greet)
        }
    )
}

// Register the module with the VM
add_extern_module(&thread, "my_module", my_module);
```

This can then be imported in Gluon code:

```gluon
let module = import! "my_module"
module.greet module.message  // "Hello, Hello World!"
```

Sources:
- [src/import.rs:358-389]()
- [src/import.rs:390-419]()

### External Module Dependencies

External modules can specify dependencies that should be loaded before the module itself:

```rust
add_extern_module_with_deps(
    &thread,
    "std.path.prim",
    load_path_primitives,
    vec!["std.path.types".into()]  // Dependency
);
```

This ensures that the required modules are loaded in the correct order.

Sources:
- [src/import.rs:404-419]()
- [src/lib.rs:996-1011]()

## Module Caching and Database System

Gluon uses a salsa-based database system to manage modules, enabling incremental compilation and caching.

```mermaid
classDiagram
    class CompilerDatabase {
        +storage: salsa::Storage
        +state: Arc~Mutex~State~
        +thread: Option~RootedThread~
        +module_text(module: String)
        +typechecked_source_module(module: String)
        +module_type(module: String)
        +module_metadata(module: String)
        +core_expr(module: String)
        +compiled_module(module: String)
        +global(name: String)
    }
    
    class DatabaseGlobal {
        +id: Symbol (@module.name)
        +typ: ArcType
        +metadata: Arc~Metadata~
        +value: RootedValue
    }
    
    class State {
        +code_map: CodeMap
        +inline_modules: FnvMap~String, Cow~str~~
        +extern_globals: FnvSet~String~
    }
    
    CompilerDatabase --> "1" State: contains
    CompilerDatabase --> "*" DatabaseGlobal: stores
```

The database stores modules at different compilation stages, allowing for efficient reuse:

1. Source text (`module_text`)
2. Typechecked AST (`typechecked_source_module`)
3. Type information (`module_type`)
4. Metadata (`module_metadata`)
5. Core expressions (`core_expr`)
6. Compiled bytecode (`compiled_module`)
7. Executed values (`global`)

Sources:
- [src/query.rs:133-294]()
- [src/query.rs:376-442]()

### Cyclic Dependencies

Gluon handles cyclic module dependencies by detecting cycles during import resolution and reporting clear error messages:

```
Error: Module 'b' occurs in a cyclic dependency: `a -> b -> a`
```

Sources:
- [src/import.rs:48-69]()
- [src/query.rs:445-507]()

## Module Loading API

The `ThreadExt` trait provides several methods for loading Gluon modules:

| Method | Description |
|--------|-------------|
| `load_script(filename, input)` | Compiles and runs a string of Gluon code |
| `load_file(filename)` | Loads and runs a Gluon file from the filesystem |
| `run_expr<T>(name, expr_str)` | Compiles and runs an expression, returning a value of type `T` |
| `typecheck_str(file, expr_str, expected_type)` | Parses and typechecks a string without running it |

Example usage:

```rust
// Load a file
thread.load_file("my_module.glu")?;

// Load a string as a module
thread.load_script("example", "let x = 42\nlet y = x * 2")?;

// Run an expression and get the result
let (result, _type) = thread.run_expr::<i32>("example", "1 + 2 * 3")?;
assert_eq!(result, 7);
```

Sources:
- [src/lib.rs:640-698]()
- [src/lib.rs:705-756]()

## Module System Usage in Applications

To use Gluon modules in a Rust application:

1. Create a VM with `new_vm()` or `VmBuilder`
2. Configure import paths if needed
3. Load modules with `load_file()` or `load_script()`
4. Execute Gluon code with `run_expr()`
5. Add custom Rust functionality with `add_extern_module()`

```rust
// Create a VM with custom import paths
let vm = VmBuilder::new()
    .import_paths(Some(vec![PathBuf::from("/path/to/modules")]))
    .build();

// Load a module
vm.load_file("my_module.glu")?;

// Run an expression using the loaded module
let result = vm.run_expr::<String>(
    "example",
    "let module = import! \"my_module\" in module.greet(\"World\")"
)?;
```

Sources:
- [src/lib.rs:897-936]()
- [src/lib.rs:1070-1077]()

## Summary

Gluon's module system provides a flexible way to organize code and reuse functionality across multiple files. The import system, with its ability to handle both Gluon modules and Rust-defined external modules, allows for great extensibility while maintaining a consistent interface. The database-backed caching system ensures efficient compilation and execution of modules.

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/src/lib.rs](base/src/lib.rs)
- [base/src/resolve.rs](base/src/resolve.rs)
- [base/src/types/mod.rs](base/src/types/mod.rs)
- [base/tests/types.rs](base/tests/types.rs)
- [c-api/src/lib.rs](c-api/src/lib.rs)
- [check/src/kindcheck.rs](check/src/kindcheck.rs)
- [check/src/lib.rs](check/src/lib.rs)
- [check/src/substitution.rs](check/src/substitution.rs)
- [check/src/typecheck.rs](check/src/typecheck.rs)
- [check/src/unify.rs](check/src/unify.rs)
- [check/src/unify_type.rs](check/src/unify_type.rs)

</details>



The Gluon Type System provides static type checking with full type inference based on the Hindley-Milner type system with several modern extensions. This page explains the internal representation and implementation of Gluon's type system, how typechecking works, and how the various components interact to provide a powerful and expressive type system with minimal type annotations.

For information about using the type system in Gluon programs, see [Gluon Overview](#1).

## Core Type Representation

Types in Gluon are represented by the `Type` enum defined in `base/src/types/mod.rs`. The type system uses reference-counted pointers (`ArcType` and `RcType`) to efficiently share types without deep copying during typechecking.

```mermaid
classDiagram
    class Type {
        <<enum>>
        +Hole
        +Opaque
        +Error
        +Builtin(BuiltinType)
        +Forall(Generics, T)
        +App(T, Types)
        +Function(ArgType, T, T)
        +Record(T)
        +Variant(T)
        +Effect(T)
        +Alias(AliasRef~Id, T~)
        +Variable(TypeVariable)
        +Generic(Generic)
        +Ident(KindedIdent)
        +ExtendRow
        +EmptyRow
    }
    
    class TypeVariable {
        +kind: ArcKind
        +id: u32
    }
    
    class Generic {
        +id: Id
        +kind: ArcKind
    }
    
    class ArcType {
        +typ: Arc~Type~
        +flags: Flags
    }
    
    class AliasRef {
        +index: usize
        +group: Arc~[AliasData]~
        +typ() : Cow~T~
    }
    
    class AliasData {
        +name: Id
        +args: T::Generics
        +typ: T
        +is_implicit: bool
    }
    
    class Field {
        +name: FieldId
        +typ: T
    }
    
    Type --> TypeVariable
    Type --> Generic
    Type --> AliasRef
    ArcType --> Type
    AliasRef --> AliasData
    Type ..> Field : uses
```

Sources: [base/src/types/mod.rs:245-310](base/src/types/mod.rs:245-310), [base/src/types/mod.rs:309-811](base/src/types/mod.rs:309-811)

### Key Type Constructors

The type system supports several important type constructors:

- **Functions**: `Type::Function(ArgType, T, T)` - Represents function types (e.g., `Int -> String`)
- **Records**: `Type::Record(T)` - Represents record types (e.g., `{x: Int, y: String}`)
- **Variants**: `Type::Variant(T)` - Represents algebraic data types (e.g., `| None | Some a`)
- **Type Applications**: `Type::App(T, Types)` - Represents type constructor applications (e.g., `List Int`)
- **Polymorphic Types**: `Type::Forall(Generics, T)` - Represents universal quantification (e.g., `forall a. a -> a`)
- **Type Aliases**: `Type::Alias(AliasRef)` - Represents named type aliases

Each type carries `Flags` that indicate properties such as whether it contains variables or forall quantifiers, which optimizes various algorithms during typechecking.

Sources: [base/src/types/mod.rs:91-124](base/src/types/mod.rs:91-124), [base/src/types/mod.rs:245-310](base/src/types/mod.rs:245-310)

## Type System Architecture

The type system is implemented across several interrelated components that work together during typechecking:

```mermaid
graph TD
    classDef primaryComponent fill:#f9f9f9,stroke:#333,stroke-width:2px

    TypeRepresentation["Type Representation<br>(base/src/types/mod.rs)"]:::primaryComponent
    
    TypeCheck["Type Checker<br>(check/src/typecheck.rs)"]:::primaryComponent
    
    KindCheck["Kind Checker<br>(check/src/kindcheck.rs)"]:::primaryComponent
    
    Unify["Unification<br>(check/src/unify.rs)"]:::primaryComponent
    
    UnifyType["Type Unification<br>(check/src/unify_type.rs)"]:::primaryComponent
    
    Substitution["Substitution<br>(check/src/substitution.rs)"]:::primaryComponent
    
    AliasResolver["Alias Resolution<br>(base/src/resolve.rs)"]
    
    ImplicitResolver["Implicit Resolution<br>(check/src/implicits.rs)"]
    
    TypeRepresentation --> TypeCheck
    TypeRepresentation --> KindCheck
    TypeRepresentation --> UnifyType
    
    KindCheck --> TypeCheck
    Unify --> TypeCheck
    UnifyType --> TypeCheck
    Unify --> UnifyType
    Substitution --> Unify
    Substitution --> UnifyType
    Substitution --> TypeCheck
    AliasResolver --> TypeCheck
    ImplicitResolver --> TypeCheck
```

Sources: [check/src/lib.rs:20-37](check/src/lib.rs:20-37)

### Type Checker

The `Typecheck` struct in `check/src/typecheck.rs` is the main component responsible for inferring and checking types of expressions. It maintains:

- An environment of variables in scope and their types
- A substitution mapping type variables to their inferred types
- An implicit resolver for handling implicit parameters
- Error tracking for reporting type errors

Sources: [check/src/typecheck.rs:128-141](check/src/typecheck.rs:128-141)

### Kind Checker

The `KindCheck` struct in `check/src/kindcheck.rs` ensures that types are well-formed by verifying that type constructors are applied to the correct number and kinds of arguments. Kinds are essentially "types of types":

- `Type`: The kind of concrete types like `Int` or `String`
- `Row`: The kind of record and variant rows
- `Type -> Type`: The kind of type constructors like `List`
- `Type -> Type -> Type`: The kind of type constructors like `Map`

Sources: [check/src/kindcheck.rs:26-39](check/src/kindcheck.rs:26-39)

### Unification

The unification system (`check/src/unify.rs` and `check/src/unify_type.rs`) is responsible for finding type substitutions that make two types equal. Unification is the core of Hindley-Milner type inference.

Unification handles:
- Variable unification with non-variable types
- Structural unification of compound types
- Handling of type aliases
- Occurs check to prevent infinite types

Sources: [check/src/unify.rs:91-127](check/src/unify.rs:91-127), [check/src/unify_type.rs:310-438](check/src/unify_type.rs:310-438)

### Substitution

The `Substitution` struct in `check/src/substitution.rs` maintains the mappings between type variables and their inferred types. It uses a union-find data structure for efficient variable lookups and updates during unification.

Sources: [check/src/substitution.rs:30-47](check/src/substitution.rs:30-47)

## Typechecking Process

The typechecking process in Gluon follows these high-level steps:

```mermaid
sequenceDiagram
    participant AST as "AST Expression"
    participant TC as "Typecheck"
    participant KC as "KindCheck"
    participant UT as "UnifyType"
    participant Sub as "Substitution"
    participant IR as "ImplicitResolver"
    
    AST->>TC: typecheck_expr_expected
    TC->>TC: Clear environment
    TC->>TC: Check for recursion
    
    alt Has expected type
        TC->>TC: Create unifiable signature
        TC->>TC: Skolemize existentials
    end
    
    TC->>TC: typecheck_bindings
    
    loop For each subexpression
        TC->>TC: typecheck_opt
        
        alt Expression type
            TC->>TC: find (for identifiers)
            TC->>TC: instantiate_sigma (for polymorphic types)
            
            TC->>KC: kindcheck (for type annotations)
            KC->>UT: unify kinds
            KC-->>TC: kind result
            
            TC->>UT: unify types
            UT->>Sub: update substitution
            UT-->>TC: unified type
        end
    end
    
    TC->>IR: resolve implicits
    TC->>TC: generalize_type
    TC->>Sub: apply substitution
    
    TC-->>AST: Annotated AST with types
```

Sources: [check/src/typecheck.rs:470-597](check/src/typecheck.rs:470-597)

### Type Inference

The main entry point for type inference is `typecheck_expr_expected` in `Typecheck`, which:

1. Translates any expected type
2. Clears the environment stack
3. Checks for recursion issues
4. Creates unifiable signatures if needed
5. Typechecks bindings and expressions
6. Resolves implicit parameters
7. Generalizes the inferred type
8. Applies the final substitution to get concrete types

Sources: [check/src/typecheck.rs:477-486](check/src/typecheck.rs:477-486), [check/src/typecheck.rs:488-597](check/src/typecheck.rs:488-597)

### Type Unification

The unification process determines if two types can be made equal through substitution of type variables. The core unification algorithm:

1. If either type is a variable, update the substitution to unify them
2. For compound types (functions, records, etc.), recursively unify their components
3. If the types don't match structurally, report a type error

Sources: [check/src/unify_type.rs:382-706](check/src/unify_type.rs:382-706)

## Advanced Type Features

### Polymorphic Records and Row Types

Gluon supports row polymorphism, allowing functions to work with records that have at least the required fields, but possibly more:

```
// A record type with an x field and potentially more fields
{ x : Int | r }
```

This is implemented using extension rows (`Type::ExtendRow`) and row variables. Records are unified by matching their fields and ensuring any required fields are present.

Sources: [check/src/unify_type.rs:470-566](check/src/unify_type.rs:470-566)

### Algebraic Data Types (Variants)

Variants are implemented similar to records but represent sum types:

```
// Option type with None and Some constructors
| None | Some a
```

Internally, this uses the `Type::Variant` constructor with an extension row containing the variant constructors.

Sources: [base/src/types/mod.rs:197-204](base/src/types/mod.rs:197-204)

### Type Aliases

Type aliases are represented using the `Alias`, `AliasRef`, and `AliasData` types. The alias resolution system handles expanding aliases and prevents infinite recursion during unification.

```
// StringMap is an alias for Map String
type StringMap a = Map String a
```

Sources: [base/src/resolve.rs:17-22](base/src/resolve.rs:17-22), [base/src/types/mod.rs:371-441](base/src/types/mod.rs:371-441)

### Implicit Parameters

Gluon supports implicit parameters which are automatically passed based on their type. The `ImplicitResolver` handles finding and resolving these parameters during typechecking.

Sources: [check/src/typecheck.rs:136-137](check/src/typecheck.rs:136-137)

## Type System Components in Detail

```mermaid
classDiagram
    class Typecheck {
        -environment: Environment
        -symbols: SymbolModule
        -subs: Substitution~RcType~
        -named_variables: FnvMap
        -errors: Errors
        -implicit_resolver: ImplicitResolver
        +typecheck_expr(expr) : ArcType
        +typecheck_expr_expected(expr, type) : ArcType
        -typecheck_bindings(bindings) : ModType
        -infer_expr(expr) : ModType
        -typecheck(expr, expected) : ModType
    }
    
    class KindCheck {
        -variables: ScopedMap
        -errors: Errors
        -info: TypeEnv
        -subs: Substitution~ArcKind~
        -kind_cache: KindCache
        +kindcheck_type(typ) : ArcKind
        +kindcheck_expected(typ, expected) : ArcKind
        -kindcheck(typ) : ArcKind
        -unify(expected, actual) : ArcKind
    }
    
    class Substitution {
        -union: UnificationTable
        -variables: FixedVec~T~
        -types: FixedVecMap~T~
        +new_var() : T
        +union(variable, typ) : Result
        +real(typ) : T
        +make_real(typ)
        +zonk(typ) : T
    }
    
    class Environment {
        -environment: TypecheckEnv
        -stack: ScopedMap
        -stack_types: ScopedMap
        -kind_cache: KindCache
        -type_variables: ScopedMap
        +find_type(id) : RcType
        +find_type_info(id) : Alias
    }
    
    class ImplicitResolver {
        -implicit_bindings: ImplicitBindings
        -scopes: Vec~usize~
        -stack_variables: ScopedMap
        +resolve(expr)
        +on_stack_var(id, typ)
        +enter_scope()
        +exit_scope()
    }
    
    Typecheck --> Environment
    Typecheck --> Substitution
    Typecheck --> ImplicitResolver
    KindCheck --> Substitution
```

Sources: [check/src/typecheck.rs:62-116](check/src/typecheck.rs:62-116), [check/src/kindcheck.rs:26-39](check/src/kindcheck.rs:26-39), [check/src/substitution.rs:30-47](check/src/substitution.rs:30-47)

## Type System Integration with VM

The typechecked expressions with their inferred types are passed to the Core compiler which converts them to bytecode for execution by the VM:

```mermaid
graph TB
    classDef importantComponent fill:#f9f9f9,stroke:#333,stroke-width:2px
    
    Parser["Parser<br>(AST Creation)"]
    
    TypeCheck["Type Checker<br>(Type Inference)"]:::importantComponent
    
    CoreExpr["Core Expression<br>(Translation)"]
    
    Optimize["Optimizer"]
    
    Compiler["Bytecode Compiler"]
    
    VM["Virtual Machine<br>(Execution)"]
    
    Parser --> TypeCheck
    TypeCheck --> CoreExpr
    CoreExpr --> Optimize
    Optimize --> Compiler
    Compiler --> VM
```

Sources: [c-api/src/lib.rs:41-47](c-api/src/lib.rs:41-47)

## Summary

Gluon's type system provides a robust foundation for static typing with powerful features:

1. Full type inference based on Hindley-Milner algorithm
2. Polymorphic types with universal quantification
3. Row polymorphism for records and variants
4. Higher-kinded types and kind checking
5. Type aliases with proper resolution
6. Implicit parameter resolution

The implementation uses reference-counted types and efficient data structures like union-find to ensure good performance during typechecking while providing detailed type error messages.

Sources: [check/src/typecheck.rs:1-4](check/src/typecheck.rs:1-4), [check/src/lib.rs:2-5](check/src/lib.rs:2-5)

---

# Page: Type Representation

# Type Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/src/kind.rs](base/src/kind.rs)
- [base/src/resolve.rs](base/src/resolve.rs)
- [base/src/serialization.rs](base/src/serialization.rs)
- [base/src/symbol.rs](base/src/symbol.rs)
- [base/src/types/mod.rs](base/src/types/mod.rs)
- [base/tests/types.rs](base/tests/types.rs)

</details>



This document explains how types are represented internally in the Gluon compiler and runtime. Understanding the type representation system is essential for working with Gluon's static type system, type checking algorithms, and serialization mechanisms. For information about the type checking process itself, see [Type Checking](#3.2).

## Type System Architecture

At the heart of Gluon's type system is a carefully designed representation that balances expressiveness, performance, and memory efficiency. Types are shared extensively throughout the compiler, requiring a design that allows for efficient comparison, copying, and traversal.

```mermaid
graph TD
    Type["Type<Id, T>"] -- "wrapped by" --> ArcType["ArcType<Id>"]
    ArcType -- "cached in" --> TypeCache["TypeCache<Id, T>"]
    Type -- "classified by" --> Kind["Kind"]
    Kind -- "wrapped by" --> ArcKind["ArcKind"]
```

Sources: [base/src/types/mod.rs:914-1029](), [base/src/types/mod.rs:144-152](), [base/src/kind.rs:36-62]()

### Core Type Representation

The central type representation is the `Type` enum, which can represent all possible types in Gluon:

```mermaid
graph TD
    Type["Type<Id, T>"] --> Hole["Hole (unbound type)"]
    Type --> Opaque["Opaque (abstract type)"]
    Type --> Error["Error (type error placeholder)"]
    Type --> Builtin["Builtin (Int, String, etc.)"]
    Type --> Function["Function (arg -> ret)"]
    Type --> Record["Record (struct type)"]
    Type --> Variant["Variant (enum type)"]
    Type --> Effect["Effect (side effect)"]
    Type --> App["App (applied type)"]
    Type --> Forall["Forall (polymorphic type)"]
    Type --> EmptyRow["EmptyRow (base row)"]
    Type --> ExtendRow["ExtendRow (row extension)"]
    Type --> Ident["Ident (not yet resolved)"]
    Type --> Variable["Variable (type variable)"]
    Type --> Generic["Generic (named type parameter)"]
    Type --> Alias["Alias (type alias)"]
    Type --> Skolem["Skolem (skolemized type variable)"]
```

Sources: [base/src/types/mod.rs:914-1029]()

### `ArcType` - Shared Type Representation

Types in Gluon aren't used directly through the `Type` enum but are instead wrapped in `ArcType`, which provides reference counting for efficient sharing:

```rust
pub struct ArcType<Id> { ... }
```

This reference-counted wrapper allows multiple parts of the compiler to share the same type instance, reducing memory usage and allowing for efficient pointer-based equality checking when types are structurally identical.

Sources: [base/src/types/mod.rs:144-152](), [base/src/serialization.rs:128-139]()

## Type Representation Components

### Type Variables and Generics

Gluon has several mechanisms for representing type variables:

1. `TypeVariable` - Used during type checking for unification variables
2. `Generic` - Named type parameters in polymorphic functions
3. `Skolem` - Created during checking to represent existential types

```rust
pub struct TypeVariable {
    pub kind: ArcKind,
    pub id: u32,
}

pub struct Generic<Id> {
    pub id: Id,
    pub kind: ArcKind,
}
```

Sources: [base/src/types/mod.rs:308-367]()

### Symbols and Names

Types often reference symbols to identify type names, field names, and more. The symbol system provides a way to uniquely identify entities:

```mermaid
graph TD
    Symbol["Symbol"] -- "refers to" --> SymbolInner["SymbolInner"]
    SymbolInner -- "contains" --> NameBuf["NameBuf (string)"]
    SymbolRef["SymbolRef"] -- "lightweight reference to" --> Symbol
    
    Name["Name"] -- "string slice" --> NameBuf
    SymbolRef -- "contains" --> Name
```

Sources: [base/src/symbol.rs:18-22](), [base/src/symbol.rs:237-357]()

### Fields

Fields are used in record and variant types to associate names with types:

```rust
pub struct Field<FieldId, T = ArcType<FieldId>> {
    pub name: FieldId,
    pub typ: T,
}
```

Sources: [base/src/types/mod.rs:824-892]()

## Type Aliases

Type aliases provide named references to other types, potentially with parameters.

```mermaid
graph TD
    Alias["Type::Alias"] -- "contains" --> AliasRef["AliasRef<Id, T>"]
    AliasRef -- "points to" --> AliasData["AliasData<Id, T>"]
    AliasData -- "contains" --> Name["Symbol (name)"]
    AliasData -- "contains" --> Params["Generic Parameters"]
    AliasData -- "contains" --> AliasedType["Aliased Type (T)"]
```

Sources: [base/src/types/mod.rs:371-804]()

### Alias Structure

An alias consists of:
- A name (Symbol)
- Optional type parameters
- The actual type being aliased

The relationship between `Alias`, `AliasRef`, and `AliasData` is important:
- `Alias` is a wrapper that allows for conversion to a type
- `AliasRef` is a reference to an `AliasData` in a shared group
- `AliasData` contains the actual definition

```rust
pub struct AliasData<Id, T: TypePtr<Id = Id>> {
    pub name: Id,
    args: T::Generics,
    typ: T,
    pub is_implicit: bool,
}
```

Sources: [base/src/types/mod.rs:716-730]()

### Resolving Aliases

Resolving aliases means converting a type alias to its underlying concrete type. This process handles:
- Looking up alias definitions
- Applying type parameters
- Detecting recursive aliases
- Substituting concrete types

```mermaid
graph LR
    Type["Type with Alias"] -- "1. Identify alias" --> Resolver["AliasRemover"]
    Resolver -- "2. Check if recursive" --> RecursionCheck["Is recursive?"]
    RecursionCheck -- "No" --> ResolveStep["Get alias definition"]
    RecursionCheck -- "Yes" --> Error["Error: Self-recursive alias"]
    ResolveStep -- "3. Apply parameters" --> ApplyParams["Apply type parameters"]
    ApplyParams -- "4. Return concrete type" --> Concrete["Concrete Type"]
```

Sources: [base/src/resolve.rs:58-234]()

## Common Type Structures

### Function Types

Functions are represented as:
```rust
Type::Function(ArgType, T, T)  // ArgType, parameter type, return type
```

Where `ArgType` can be:
- `Explicit` - Normal function parameters
- `Implicit` - Inferred parameters
- `Constructor` - Used in variant constructors

Sources: [base/src/types/mod.rs:896-900](), [base/src/types/mod.rs:976-980]()

### Record Types

Records represent structured data with named fields:
```rust
Type::Record(row_type)
```

Where `row_type` can be:
- `Type::ExtendRow` - For a record with fields
- `Type::EmptyRow` - For an empty record
- Or include a type variable for open records (row polymorphism)

Sources: [base/src/types/mod.rs:982](), [base/src/types/mod.rs:988-997]()

### Variant Types

Variants represent sum types (enums):
```rust
Type::Variant(row_type)
```

Similar to records, the row type defines the constructors, potentially allowing for open variants with row polymorphism.

Sources: [base/src/types/mod.rs:984](), [base/src/types/mod.rs:1097-1103]()

## Type Flags

Each type has associated flags that track properties like:
- Whether it contains generics
- Whether it contains identifiers
- Whether it contains forall quantifiers

These flags optimize type traversal by allowing quick checks without inspecting the entire type structure.

Sources: [base/src/types/mod.rs:43-46](), [base/src/types/flags.rs]()

## Kinds

Kinds classify types and determine what other types they can be applied to:

```mermaid
graph TD
    Kind["Kind"] --> Hole["Hole (unknown)"]
    Kind --> Error["Error (kind error)"]
    Kind --> Type["Type (concrete type)"]
    Kind --> Row["Row (record/variant row)"]
    Kind --> Function["Function (kind -> kind)"]
    Kind --> Variable["Variable (inference variable)"]
```

The most common kinds are:
- `Type` - Regular types like `Int`, `String`, etc.
- `Type -> Type` - Type constructors like `Option`
- `Type -> Type -> Type` - Type constructors with two parameters
- `Row` - Row types for records and variants

Sources: [base/src/kind.rs:36-62]()

## Type Serialization

Gluon types can be serialized for persistence or communication between components. The serialization system handles:
- Reference-counted sharing to avoid duplication
- Cyclic references
- Type metadata

Sources: [base/src/serialization.rs:15-16](), [base/src/serialization.rs:128-139]()

## Type Display and Formatting

Gluon implements custom formatting for types to make them readable to users. This handles:
- Omitting redundant parentheses
- Pretty-printing records and variants
- Handling type aliases
- Properly displaying polymorphic types

The following examples show how types appear when displayed:

- Function: `Int -> String`
- Record: `{ x : Int, y : Float }`
- Variant: `| A Int | B String`
- Polymorphic: `forall a b. a -> b -> a`

Sources: [base/tests/types.rs:42-86](), [base/tests/types.rs:106-178](), [base/tests/types.rs:301-307]()

## Summary

Gluon's type representation provides a comprehensive foundation for a modern, expressive type system. The design emphasizes:
1. Memory efficiency through shared representations
2. Fast comparison of structurally identical types
3. Support for advanced features like row polymorphism
4. Flexible type alias mechanisms

Understanding this representation is key to working with any part of the Gluon compiler that interacts with types, including the type checker, optimizer, and code generator.

---

# Page: Type Checking

# Type Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/src/kindcheck.rs](check/src/kindcheck.rs)
- [check/src/substitution.rs](check/src/substitution.rs)
- [check/src/typecheck.rs](check/src/typecheck.rs)
- [check/src/unify.rs](check/src/unify.rs)
- [check/src/unify_type.rs](check/src/unify_type.rs)
- [check/tests/fail.rs](check/tests/fail.rs)
- [check/tests/pass.rs](check/tests/pass.rs)
- [check/tests/support/mod.rs](check/tests/support/mod.rs)

</details>



## Introduction

The type checking system in Gluon verifies that programs are well-typed before execution. It implements a Hindley-Milner type inference algorithm with extensions for modern features like higher-ranked types, row polymorphism, and implicit parameters.

This document explains the type checker's architecture, core algorithms, and how it fits into Gluon's compilation pipeline. For information about the internal representation of types, see [Type Representation](#3.1), and for details on implicit parameters, see [Implicit Parameters](#3.3).

## Type Checking Pipeline

The type checking process occurs after parsing but before compilation to bytecode:

```mermaid
flowchart LR
    SourceCode[/"Source Code (.glu)"/] --> Parser["Parser
    (parser/src/lib.rs)"]
    Parser --> AST["Abstract Syntax Tree
    (base/src/ast.rs)"]
    AST --> Rename["Symbol Renaming
    (check/src/rename.rs)"] 
    Rename --> Metadata["Metadata Extraction
    (check/src/metadata.rs)"]
    Metadata --> TypeChecker["Type Checker
    (check/src/typecheck.rs)"]
    TypeChecker --> TypedAST["Typed AST"]
    TypedAST --> CoreExpr["Core Expression
    (vm/src/core/mod.rs)"]
    CoreExpr --> Compiler["Bytecode Compiler
    (vm/src/compiler.rs)"]
    Compiler --> ByteCode[/"Bytecode"/]
```

During type checking:
1. Types are inferred for expressions through constraint generation and unification
2. Type safety is verified
3. The AST is annotated with type information
4. Implicit parameters are resolved
5. Kind checking ensures that types are well-formed

Sources: [check/src/typecheck.rs:470-597](check/src/typecheck.rs:470-597)

## Core Components

The type checking system consists of several interrelated components:

```mermaid
graph TD
    Typecheck["Typecheck
    (check/src/typecheck.rs)"] --> Environment["Environment
    (check/src/typecheck.rs:62-125)"]
    
    Typecheck --> Substitution["Substitution
    (check/src/substitution.rs)"]
    
    Typecheck --> KindCheck["KindCheck
    (check/src/kindcheck.rs)"]
    
    Typecheck --> ImplicitResolver["ImplicitResolver
    (check/src/implicits.rs)"]
    
    Substitution --> UnionFind["Union-Find
    (Variable equality tracking)"]
    
    KindCheck --> Unifier["Unifier
    (check/src/unify.rs)"]
    
    Typecheck --> UnifyType["UnifyType
    (check/src/unify_type.rs)"]
    
    UnifyType --> Unifier
    
    classDef core fill:#fff,stroke:#333,stroke-width:2px
    class Typecheck,Substitution,KindCheck,UnifyType,Unifier core
```

Sources: [check/src/typecheck.rs:128-183](check/src/typecheck.rs:128-183), [check/src/unify.rs](check/src/unify.rs), [check/src/unify_type.rs](check/src/unify_type.rs), [check/src/kindcheck.rs](check/src/kindcheck.rs), [check/src/substitution.rs](check/src/substitution.rs)

### Typecheck

The `Typecheck` struct is the central component responsible for type checking expressions:

```mermaid
classDiagram
    class Typecheck {
        +Environment environment
        +SymbolModule symbols
        +Substitution~RcType~ subs
        +Errors errors
        +ImplicitResolver implicit_resolver
        +typecheck_expr(expr) : Result~ArcType, Error~
        +typecheck_expr_expected(expr, expected_type) : Result~ArcType, Error~
        -typecheck_expr_expected_(expr, expected_type)
        -infer_expr(expr) : ModType
        -typecheck(expr, expected_type) : ModType
        -typecheck_(expr, expected_type) : TcResult
    }
```

The struct manages the typing environment, performs bidirectional type checking (both inference and checking against expected types), handles generalization of polymorphic types, and delegates to other components as needed.

Sources: [check/src/typecheck.rs:128-146](check/src/typecheck.rs:128-146)

### Substitution

The `Substitution` struct manages type variables and their substitutions:

```mermaid
classDiagram
    class Substitution {
        -UnificationTable union
        -FixedVec~T~ variables
        -FixedVecMap~T~ types
        +new_var() : T
        +real(typ) : &T
        +union(var, typ) : Result
        +zonk(typ) : T
    }
```

It tracks which variables are equal to which types, implements the occurs check to prevent circular types, and uses a union-find data structure for efficient variable lookups.

Sources: [check/src/substitution.rs:30-503](check/src/substitution.rs:30-503)

### Unification

The unification system reconciles different views of types:

```mermaid
classDiagram
    class Unifiable {
        <<trait>>
        +zip_match(other, unifier) : Result
        +error_type(state) : Self
    }
    
    class UnifierState {
        +state: S
        +unifier: U
        +try_match(l, r) : Option~Type~
        +try_match_res(l, r) : Result
        +report_error(error)
        +error_type() : Type
    }
    
    Unifiable -- UnifierState
```

The `Unifiable` trait defines how types can be unified through the `zip_match` method, while the `UnifierState` manages the unification process. This system handles structural type equality and resolves type variables to concrete types.

Sources: [check/src/unify.rs:92-133](check/src/unify.rs:92-133), [check/src/unify_type.rs:310-706](check/src/unify_type.rs:310-706)

### Kind Checking

The `KindCheck` struct ensures that types are well-formed:

```mermaid
classDiagram
    class KindCheck {
        -ScopedMap variables
        -Errors errors
        -Substitution~ArcKind~ subs
        +kindcheck_type(typ) : Result~ArcKind, Errors~
        +kindcheck_expected(typ, expected) : Result~ArcKind, Errors~
        -kindcheck(typ) : ArcKind
        -unify_function(span, actual) : (ArcKind, ArcKind)
        -unify(span, expected, actual) : ArcKind
    }
```

It verifies that type constructors receive the correct kinds of arguments, checks that type applications match the kind of the constructor, and ensures that type variables are properly scoped.

Sources: [check/src/kindcheck.rs:26-195](check/src/kindcheck.rs:26-195)

## Type Checking Algorithm

The type checking algorithm in Gluon is bidirectional - it can both infer types and check against expected types:

```mermaid
flowchart TB
    subgraph "Type Checking Process"
        direction TB
        expr["Expression"] --> hasExpected{"Has Expected\nType?"}
        
        hasExpected -->|"Yes"| checkExpr["Check Expression\nAgainst Type\n(typecheck)"]
        hasExpected -->|"No"| inferExpr["Infer Expression\nType\n(infer_expr)"]
        
        checkExpr --> unifyTypes["Unify Inferred\nand Expected Types"]
        inferExpr --> generalizeType["Generalize Type\nVariables"]
        
        unifyTypes --> annotateExpr["Annotate Expression\nwith Type"]
        generalizeType --> annotateExpr
    end
```

The main entry point is `typecheck_expr` which delegates to `typecheck_expr_expected_`. This method handles different expression types by:

```rust
match expr.value {
    Expr::Ident(ref mut id) => {
        // Look up identifier type, instantiate if polymorphic
    },
    Expr::Literal(ref lit) => {
        // Assign appropriate primitive type
    },
    Expr::App { .. } => {
        // Check function and arguments, ensure compatibility 
    },
    Expr::IfElse(..) => {
        // Check condition is boolean, branches have same type
    },
    // Other expression types...
}
```

Sources: [check/src/typecheck.rs:470-475](check/src/typecheck.rs:470-475), [check/src/typecheck.rs:599-664](check/src/typecheck.rs:599-664), [check/src/typecheck.rs:668-893](check/src/typecheck.rs:668-893)

## Type Inference Process

Type inference is powered by constraint generation and unification:

```mermaid
flowchart TB
    Start["Start"] --> CreateVars["Create Type Variables\nfor Unknown Types\n(new_var)"]
    CreateVars --> CollectConstraints["Collect Type\nConstraints\n(typecheck_)"]
    CollectConstraints --> SolveConstraints["Solve Constraints\nvia Unification\n(unify)"]
    SolveConstraints --> GeneralizeVars["Generalize Remaining\nVariables\n(generalize_type)"]
    GeneralizeVars --> End["End"]
```

1. **Variable Creation**: Fresh type variables are created for expressions with unknown types using `Substitution::new_var`.

2. **Constraint Collection**: As the AST is traversed, the type checker collects constraints between types based on how expressions are used.

3. **Constraint Solving**: The unification algorithm solves these constraints, determining concrete types for variables where possible using `unify`.

4. **Generalization**: Any remaining unconstrained variables are generalized to make polymorphic types with `generalize_type`.

Sources: [check/src/substitution.rs:354-362](check/src/substitution.rs:354-362), [check/src/typecheck.rs:668-893](check/src/typecheck.rs:668-893), [check/src/unify.rs:156-181](check/src/unify.rs:156-181), [check/src/typecheck.rs:387-466](check/src/typecheck.rs:387-466)

## Type Unification

Unification is the process of determining if two types can be made equal:

```mermaid
flowchart TB
    Start["Start"] --> VarCheck{"Either Type a\nVariable?"}
    
    VarCheck -->|"Yes"| OccursCheck["Perform Occurs Check\n(occurs)"]
    OccursCheck --> UnifyVar["Unify Variable\nwith Other Type\n(union)"]
    
    VarCheck -->|"No"| StructCheck["Check Structural\nEquality\n(zip_match)"]
    StructCheck --> RecursiveUnify["Recursively Unify\nComponents"]
    
    UnifyVar --> End["End"]
    RecursiveUnify --> End
```

The core logic is in the `zip_match` method of the `Unifiable` trait, which handles different type structures:

```rust
match (&**expected, &**actual) {
    (&Type::Function(..), &Type::Function(..)) => {
        // Unify argument and return types recursively
    },
    (&Type::App(..), &Type::App(..)) => {
        // Unify type constructor and arguments recursively
    },
    (&Type::Record(..), &Type::Record(..)) => {
        // Unify record fields and row variables
    },
    // Other type structure combinations...
}
```

Sources: [check/src/unify_type.rs:310-378](check/src/unify_type.rs:310-378), [check/src/substitution.rs:147-188](check/src/substitution.rs:147-188), [check/src/substitution.rs:449-469](check/src/substitution.rs:449-469)

## Kind Checking

Kind checking ensures that types are well-formed:

```mermaid
flowchart TB
    Start["Start"] --> KindAssign["Assign/Infer Kinds\nto Type Variables\n(kindcheck)"]
    KindAssign --> TypeTraversal["Traverse Type\nStructure"]
    TypeTraversal --> ConstructorCheck["Check Type\nConstructor Applications\n(unify_function)"]
    ConstructorCheck --> KindUnify["Unify Expected and\nActual Kinds\n(unify)"]
    KindUnify --> End["End"]
```

The `kindcheck` method recursively computes the kind of a type:

```rust
match **typ {
    Type::Function(_, ref mut arg, ref mut ret) => {
        let arg_kind = self.kindcheck(arg);
        let ret_kind = self.kindcheck(ret);
        
        let type_kind = self.type_kind();
        self.unify(span, &type_kind, arg_kind);
        self.unify(span, &type_kind, ret_kind);
        
        type_kind
    },
    Type::App(ref mut ctor, ref mut args) => {
        let mut kind = self.kindcheck(ctor);
        
        for arg in &mut **args {
            let (arg_kind, ret) = self.unify_function(prev_span, kind);
            let actual = self.kindcheck(arg);
            self.unify(arg.span(), &arg_kind, actual);
            kind = ret;
        }
        kind
    },
    // Other type forms...
}
```

Sources: [check/src/kindcheck.rs:227-384](check/src/kindcheck.rs:227-384), [check/src/kindcheck.rs:386-401](check/src/kindcheck.rs:386-401)

## Implementation Details

### Type Environment

The type checker maintains an environment in the `Environment` struct that tracks:

```mermaid
classDiagram
    class Environment {
        +TypecheckEnv environment
        +ScopedMap~Symbol, StackBinding~ stack
        +ScopedMap~Symbol, (RcType, Alias)~ stack_types
        +KindCache kind_cache
        +ScopedMap~Symbol, RcType~ type_variables
        +ScopedMap~Symbol, RcType~ skolem_variables
        +find_type(id) : Option~RcType~
        +find_type_info(id) : Option~Alias~
        +find_kind(type_name) : Option~ArcKind~
    }
```

This environment tracks types of local variables, type aliases and their definitions, and the kinds of type constructors.

Sources: [check/src/typecheck.rs:62-125](check/src/typecheck.rs:62-125)

### Generalization

Generalization makes types polymorphic by quantifying over unconstrained type variables. This process is handled by the `generalize_binding` method and mainly occurs:

- For let-bound expressions
- After checking an expression against an expected polymorphic type

For example, after inferring `id : $0 -> $0` (where $0 is a type variable), generalization produces `id : forall a. a -> a`.

Sources: [check/src/typecheck.rs:367-375](check/src/typecheck.rs:367-375)

### Instantiation

Instantiation replaces quantified type variables with fresh type variables when using a polymorphic type. For example:

```
forall a. a -> a  -->  $0 -> $0  (where $0 is a fresh type variable)
```

This is crucial for handling polymorphic functions correctly and is implemented in `instantiate_sigma`.

Sources: [check/src/typecheck.rs](check/src/typecheck.rs)

### Error Handling

The type checker collects errors as it proceeds rather than failing immediately. This allows reporting multiple type errors in a single pass, improving the developer experience. Errors are stored in the `errors` field of the `Typecheck` struct.

The error handling includes:
- Type mismatch errors
- Undefined variable/type errors
- Missing field errors for records
- Kind mismatch errors
- Occurs check errors (for recursive types)

Sources: [check/src/typecheck.rs:133](check/src/typecheck.rs:133), [check/src/typecheck.rs:574-596](check/src/typecheck.rs:574-596)

## Row Polymorphism

Gluon implements row polymorphism for flexible record and variant types:

```mermaid
flowchart LR
    Record["Record Type"] --> Fields["Fixed Fields"]
    Record --> Rest["Rest Row"]
    Rest --> RowVar["Row Variable\n(allows extension)"]
    Rest --> EmptyRow["Empty Row\n(closed record)"]
```

The row type system allows:
- Records with different sets of fields to be unified
- Functions to operate on records with only a minimum set of required fields
- Field reordering when unifying records

This is implemented in the `unify_rows` function, which handles complex cases like:
- Records with common fields but different extra fields
- Records with field order mismatches
- Open vs. closed records

Sources: [check/src/unify_type.rs:814-892](check/src/unify_type.rs:814-892)

## Higher-Ranked Types

Gluon supports higher-ranked types like `forall a. (forall b. b -> b) -> a -> a`. This allows polymorphic functions to be passed as arguments to other functions.

The type checker handles higher-ranked types through:

1. Skolemization - replacing quantified variables with special "skolem" constants
2. Special unification rules for `forall` types

```rust
match (&**self, &**other) {
    (&Type::Forall(ref params, _), &Type::Forall(_, _)) => {
        let mut named_variables = FnvMap::default();
        
        // Skolemize variables to handle quantifiers correctly
        let l = expected.skolemize(&mut subs, &mut named_variables);
        named_variables.clear();
        let r = actual.skolemize(&mut subs, &mut named_variables);
        
        Ok(unifier
            .try_match_res(&l, &r)?
            .map(|inner_type| unifier.state.subs.forall(params.clone(), inner_type)))
    },
    // Other type pairs...
}
```

Sources: [check/src/unify_type.rs:599-640](check/src/unify_type.rs:599-640)

## Examples

Here are some examples illustrating type checking in action:

### Example 1: Simple Function

```gluon
let f x = x + 1
```

| Step | Action | Result |
|------|--------|--------|
| 1 | Create a type variable for `x` | `x : $0` |
| 2 | Process `x + 1` | `$0` must be `Int` |
| 3 | Unify `$0` with `Int` | `x : Int` |
| 4 | Infer the type of `f` | `f : Int -> Int` |

Sources: [check/tests/pass.rs:43-51](check/tests/pass.rs:43-51)

### Example 2: Polymorphic Function

```gluon
let id x = x
```

| Step | Action | Result |
|------|--------|--------|
| 1 | Create a type variable for `x` | `x : $0` |
| 2 | Process body `x` | Body has type `$0` |
| 3 | No constraints on `$0` | `$0` remains generic |
| 4 | Generalize the type | `id : forall a. a -> a` |

Sources: [check/tests/pass.rs:158-178](check/tests/pass.rs:158-178)

### Example 3: Row Polymorphism

```gluon
let r = { x = 1, y = "hello" }
let getX r = r.x
```

| Step | Action | Result |
|------|--------|--------|
| 1 | Infer `r`'s type | `r : { x : Int, y : String }` |
| 2 | Create variable for `getX`'s parameter | `r : $0` |
| 3 | Process `r.x` | `$0` must have field `x : $1` |
| 4 | Create row variable for other fields | `$0 = { x : $1 \| $2 }` |
| 5 | Generalize the type | `getX : forall r a. { x : a \| r } -> a` |

Sources: [check/tests/pass.rs:996-1003](check/tests/pass.rs:996-1003)

## Conclusion

Gluon's type checker implements a sophisticated Hindley-Milner type inference algorithm extended with row polymorphism and higher-ranked types. The bidirectional checking approach allows for both inference and checking against expected types, providing precise error messages while supporting advanced type system features.

The modular code structure separates concerns between type checking, unification, substitution, and kind checking, making the system maintainable and extensible.

Sources: [check/src/typecheck.rs](check/src/typecheck.rs), [check/src/unify.rs](check/src/unify.rs), [check/src/unify_type.rs](check/src/unify_type.rs), [check/src/kindcheck.rs](check/src/kindcheck.rs), [check/src/substitution.rs](check/src/substitution.rs)

---

# Page: Implicit Parameters

# Implicit Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/src/implicits.rs](check/src/implicits.rs)
- [check/src/typ.rs](check/src/typ.rs)
- [check/src/typecheck/generalize.rs](check/src/typecheck/generalize.rs)
- [check/tests/forall.rs](check/tests/forall.rs)
- [check/tests/implicits.rs](check/tests/implicits.rs)
- [check/tests/row_polymorphism.rs](check/tests/row_polymorphism.rs)

</details>



## Purpose and Overview

Implicit parameters in Gluon are a powerful language feature that allows functions to automatically receive arguments based on type, without the caller explicitly passing them. This mechanism enables type class-like polymorphism similar to Haskell typeclasses or Scala implicits, providing a foundation for ad-hoc polymorphism while reducing boilerplate code.

This document explains how implicit parameters work in Gluon, including their syntax, resolution process, and implementation details. For information about the overall type system, see [Type System](#3).

## Key Concepts and Syntax

### Declaring Implicit Parameters

Functions can declare implicit parameters using the `?` prefix before the parameter name, and square brackets in the type signature:

```
let f ?x y: [Int] -> Int -> Int = x
```

Here, `?x` is an implicit parameter of type `Int` that will be automatically resolved if not explicitly provided.

### Marking Values as Implicit

Values and types can be marked as implicit using the `#[implicit]` attribute:

```
#[implicit]
let i = 123

#[implicit]
type Eq a = { (==) : a -> a -> Bool }
```

### Using Functions with Implicit Parameters

When calling a function with implicit parameters, you can either:

1. Let the compiler automatically find and pass the implicit parameter:
   ```
   f 42  // An implicit Int value is automatically passed as the first parameter
   ```

2. Explicitly pass the implicit parameter:
   ```
   f ?32 42  // Explicitly passing 32 as the implicit parameter
   ```

Sources: [check/tests/implicits.rs:30-60](), [check/tests/implicits.rs:84-94]()

## Resolution Process

### How Implicit Parameters Are Resolved

When the type checker encounters a call to a function that has implicit parameters, it initiates a resolution process to find appropriate implicit values in the current scope.

```mermaid
flowchart TD
    subgraph "Implicit Resolution Process"
        A["Function call with implicit parameter"]
        B["Identify required type of implicit parameter"]
        C["Search for implicit values of matching type"]
        D{"Found exactly\none match?"}
        E["Use the implicit value"]
        F{"Multiple\nmatches?"}
        G["Report ambiguity error"]
        H["Report missing implicit error"]
        I["Complete function call"]
        
        A --> B
        B --> C
        C --> D
        D -->|Yes| E
        D -->|No| F
        F -->|Yes| G
        F -->|No| H
        E --> I
    end
```

The resolution algorithm:

1. First identifies the required type for the implicit parameter
2. Searches for values marked as `#[implicit]` with compatible types
3. If exactly one match is found, it's used
4. If multiple matches are found, reports an ambiguity error
5. If no match is found, reports a missing implicit error

Sources: [check/src/implicits.rs:328-428](), [check/src/implicits.rs:457-625]()

## Implementation Details

### Core Data Structures

The implicit resolution system is built around several key data structures:

```mermaid
classDiagram
    class ImplicitResolver {
        +implicit_bindings: ImplicitBindings
        +implicit_vars: ScopedMap
        +visited: ScopedMap
        +alias_resolver: AliasRemover
        +path: Vec~TypedIdent~
        +on_stack_var()
        +add_implicits_of_record()
        +make_implicit_ident()
        +enter_scope()/exit_scope()
    }
    
    class ImplicitBindings {
        +partition: Vec~Partition~
        +definitions: ScopedMap
        +insert()
        +enter_scope()/exit_scope()
    }
    
    class Partition~T~ {
        +partition: HashTrieMap
        +rest: SmallVec
        +insert()
        +get_candidates()
    }
    
    class ResolveImplicitsVisitor {
        +tc: Typecheck
        +resolve_implicit()
        +find_implicit()
        +try_resolve_implicit()
    }
    
    ImplicitResolver *-- ImplicitBindings
    ImplicitBindings *-- Partition
    ResolveImplicitsVisitor --> ImplicitResolver : uses
```

1. **ImplicitResolver**: Manages the resolution of implicit parameters
2. **ImplicitBindings**: Contains partitions of implicit bindings organized by scope
3. **Partition**: Efficiently organizes implicit bindings by type for fast lookup
4. **ResolveImplicitsVisitor**: Traverses the AST to identify and resolve implicit parameters

Sources: [check/src/implicits.rs:659-851](), [check/src/implicits.rs:199-245](), [check/src/implicits.rs:71-164]()

### Resolution Algorithm

The resolution of implicit parameters involves several steps:

1. **Type Matching**: The system looks for implicit values that match the required type
2. **Partitioning**: Implicit bindings are organized in a trie-like structure for efficient lookup
3. **Scope Management**: Implicit bindings are managed in scopes to control visibility
4. **Recursion Handling**: The system detects and prevents infinite loops in implicit resolution
5. **Error Reporting**: Detailed errors help diagnose issues with implicit resolution

Sources: [check/src/implicits.rs:527-625](), [check/src/implicits.rs:246-317]()

## Common Usage Patterns

### Type Classes

Implicit parameters enable type class-like functionality:

```
#[implicit]
type Eq a = { (==) : a -> a -> Bool }

#[implicit]
let eq_int l r : Int -> Int -> Bool = True

#[infix(left, 1)]
let (==) ?eq l r: [a -> a -> Bool] -> a -> a -> Bool = eq l r

1 == 2  // Uses eq_int automatically
```

This pattern is particularly useful for implementing polymorphic operations like equality, comparison, or serialization.

Sources: [check/tests/implicits.rs:147-183](), [check/tests/implicits.rs:385-429]()

### Nested Implicits

Implicit parameters can depend on other implicit values, enabling composition of abstractions:

```
#[implicit]
type Functor f = {
    map : forall a b . (a -> b) -> f a -> f b
}

#[implicit]
type Applicative f = {
    functor : Functor f,
    apply : forall a b . f (a -> b) -> f a -> f b,
}

let map ?functor : [Functor f] -> (a -> b) -> f a -> f b = functor.map

// This function can use map even though it only has an Applicative constraint
let test xs: [Applicative f] -> (a -> b) -> f a -> f b = map xs
```

Sources: [check/tests/implicits.rs:434-454](), [check/tests/implicits.rs:457-479]()

### Importing Implicits

You can bring implicit values into scope using the `{ ? }` pattern:

```
let eq_record @ { ? } =
    #[implicit]
    let eq l r : String -> String -> Bool = True
    { eq }
```

Sources: [check/tests/implicits.rs:186-204]()

## Error Handling

The implicit resolution system handles several types of errors:

1. **Missing Implicit**: No implicit value of the required type is found
   ```
   TypeError::UnableToResolveImplicit(Error {
       kind: ErrorKind::MissingImplicit(typ),
       reason: ...
   })
   ```

2. **Ambiguous Implicit**: Multiple implicit values match the required type
   ```
   TypeError::UnableToResolveImplicit(Error {
       kind: ErrorKind::AmbiguousImplicit(candidates),
       reason: ...
   })
   ```

3. **Infinite Loop**: Resolving an implicit would lead to an infinite loop
   ```
   TypeError::UnableToResolveImplicit(Error {
       kind: ErrorKind::LoopInImplicitResolution(paths),
       reason: ...
   })
   ```

Sources: [check/src/implicits.rs:247-316](), [check/tests/implicits.rs:288-311]()

## Integration with Type Checking

Implicit parameter resolution is tightly integrated with the type checking process:

```mermaid
flowchart TD
    subgraph "Type Checking and Implicit Resolution"
        A["Parse AST"]
        B["Type check expression"]
        C["Encounter function call"]
        D{"Has implicit\nparameters?"}
        E["Resolve implicit parameters"]
        F["Continue type checking"]
        G["Complete type checking"]
        
        A --> B
        B --> C
        C --> D
        D -->|Yes| E
        D -->|No| F
        E --> F
        F --> G
    end
```

During type checking, when a function call with implicit parameters is encountered:

1. The type checker identifies the required implicit parameters
2. The `ImplicitResolver` is invoked to find suitable values
3. If successful, the implicit parameters are inserted into the AST
4. Type checking continues with the resolved function call

Sources: [check/src/implicits.rs:853-856](), [check/src/implicits.rs:627-657]()

## Advanced Applications

### Building Extensible Libraries

Implicit parameters facilitate building extensible libraries that can be specialized for different types:

```
#[implicit]
type Semigroup a = {
    append : a -> a -> a
}

#[infix(left, 1)]
let (<>) ?s : [Semigroup a] -> a -> a -> a = s.append

// Implementations for different types
let semigroup : Semigroup (List a) = { append = ... }
let semigroup_string : Semigroup String = { append = ... }

// Works with any type that has a Semigroup instance
Nil <> Nil
"hello" <> "world"
```

Sources: [check/tests/implicits.rs:607-634](), [check/tests/implicits.rs:639-686]()

### Higher-Kinded Types and Type Classes

Implicit parameters enable working with higher-kinded types and type classes like `Monad`, `Applicative`, etc.:

```
#[implicit]
type Applicative (f : Type -> Type) = {
    wrap : forall a . a -> f a,
}

let wrap ?app : [Applicative f] -> a -> f a = app.wrap

type Test a = | Test a

let applicative : Applicative Test = {
    wrap = Test
}

// The correct Applicative instance is automatically selected
let x: a -> Test Int = \_ -> wrap 123
```

Sources: [check/tests/implicits.rs:483-504](), [check/tests/implicits.rs:819-874]()

## Conclusion

Implicit parameters in Gluon provide a powerful mechanism for implementing type class-like polymorphism and dependency injection. They reduce boilerplate code and enable more flexible and extensible interfaces, with careful handling of edge cases and error conditions.

Understanding how implicit parameters work is essential for creating advanced abstractions in Gluon, particularly when building libraries that need to be extensible and type-safe.

Sources: [check/src/implicits.rs](), [check/tests/implicits.rs]()

---

# Page: Metadata and Renaming

# Metadata and Renaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/src/metadata.rs](base/src/metadata.rs)
- [check/src/metadata.rs](check/src/metadata.rs)
- [check/src/rename.rs](check/src/rename.rs)
- [check/tests/metadata.rs](check/tests/metadata.rs)

</details>



This page documents the Metadata extraction and Symbol Renaming systems in the Gluon compiler. These systems are crucial parts of the compiler frontend, operating after the initial parsing phase but before type checking. They prepare the AST for semantic analysis by ensuring symbol uniqueness and preserving documentation and attributes.

For information about the type checking process that follows these steps, see [Type Checking](#3.2).

## Overview

In the Gluon compilation pipeline, the Metadata and Renaming phases serve critical functions:

1. **Symbol Renaming**: Ensures all symbol references are unambiguous by giving each variable a unique internal name
2. **Metadata Extraction**: Collects documentation comments, attributes, and other metadata from the AST

```mermaid
flowchart LR
    Parser["Parser"] --> AST["AST"]
    AST --> Renaming["Symbol Renaming
    (rename.rs)"]
    Renaming --> Metadata["Metadata Extraction
    (metadata.rs)"]
    Metadata --> InfixReparse["Infix Reparse"]
    InfixReparse --> TypeChecking["Type Checking"]
```

Sources: [check/src/rename.rs](), [check/src/metadata.rs]()

## Symbol Renaming

The symbol renaming process transforms each variable name into a unique identifier by incorporating source location information, preventing naming conflicts and ambiguities.

### Purpose of Symbol Renaming

- Creates globally unique identifiers for variables, even across different scopes
- Prevents shadowing issues during compilation
- Preserves original names for error reporting and debugging
- Enables proper metadata tracking by associating metadata with unique symbols

### The Renaming Process

```mermaid
flowchart TD
    Original["Original Symbol
    (e.g., 'x')"] --> Check["Check if Symbol
    Already Seen"]
    
    Check -->|First time| NewSymbol["Create New Symbol
    with Source Location
    (e.g., 'x@3_8')"]
    
    Check -->|Already seen| Increment["Increment Counter
    and Adjust Location"]
    
    Increment --> NewUnique["Create Unique Symbol
    (e.g., 'x@3_9')"]
    
    NewSymbol --> AddToMap["Add to Symbol Map"]
    NewUnique --> AddToMap
    
    AddToMap --> UpdateAST["Update AST Node
    with New Symbol"]
```

Sources: [check/src/rename.rs:87-119]()

### Implementation Details

The renaming system is implemented as a visitor pattern that traverses the AST and renames symbols according to scoping rules:

1. The `RenameVisitor` maintains an environment with a scoped map of original symbols to renamed symbols
2. For each new binding, it creates a unique symbol based on source location
3. When a symbol reference is encountered, it looks up the corresponding unique symbol
4. Symbols are tracked with a counter to ensure uniqueness even for symbols at the same location

Key functions:
- `stack_var`: Creates a unique symbol for a variable binding
- `rename`: Looks up the unique identifier for a referenced variable
- `visit_expr`: Traverses the AST and applies renaming

Sources: [check/src/rename.rs:31-347]()

### Scoping Rules

The visitor maintains proper scoping with `ScopedMap`, which supports nested scopes. This allows:

- Local variables to shadow outer variables
- Proper resolution of symbols in nested expressions
- Correct handling of recursive definitions

```mermaid
classDiagram
    class Environment {
        +ScopedMap~Symbol, (Symbol, Span)~ stack
    }
    
    class RenameVisitor {
        -source: Source
        -symbols: SymbolModule
        -seen_symbols: FnvMap~Symbol, u32~
        -scope: Vec~Symbol~
        -env: Environment
        -ast_arena: ArenaRef
        +stack_var(Symbol, Span) Symbol
        +rename(Symbol) Option~Symbol~
    }
    
    RenameVisitor *-- Environment
```

Sources: [check/src/rename.rs:16-18](), [check/src/rename.rs:31-39]()

## Metadata Extraction

The metadata system collects and propagates information such as documentation comments, attributes, and function arguments throughout the codebase.

### Metadata Structure

```mermaid
classDiagram
    class Metadata {
        +Option~Symbol~ definition
        +Option~Comment~ comment
        +Vec~Attribute~ attributes
        +Vec~Argument~ args
        +BTreeMap~String, Arc~Metadata~~ module
        +has_data() bool
        +merge(Metadata) Metadata
        +merge_with(Metadata) void
    }
    
    class Comment {
        +CommentType typ
        +String content
    }
    
    class Attribute {
        +String name
        +Option~String~ arguments
    }
    
    class Argument {
        +Symbol name
        +ArcType arg_type
    }
    
    Metadata --o Comment : contains
    Metadata --o Attribute : contains
    Metadata --o Argument : contains
    Metadata --o Metadata : contains via module
```

Sources: [base/src/metadata.rs:66-136]()

### Metadata Extraction Process

The metadata extraction phase visits the AST after renaming and:

1. Collects comments and attributes from declarations
2. Associates metadata with unique symbols
3. Propagates metadata from types to values
4. Merges metadata from different sources

```mermaid
flowchart TD
    AST["AST with 
    Renamed Symbols"] --> Visit["Visit AST Nodes"]
    
    Visit --> ExtractFromNode["Extract Metadata 
    from Current Node"]
    
    ExtractFromNode --> AssociateWithSymbol["Associate Metadata 
    with Symbol"]
    
    AssociateWithSymbol --> PropagateDown["Propagate to 
    Child Nodes"]
    
    PropagateDown --> StoreInMap["Store in
    Metadata Map"]
    
    subgraph "Examples of Metadata Sources"
    Comments["Doc Comments
    /// example"]
    Attributes["Attributes
    #[example]"]
    TypeInfo["Type Information"]
    end
    
    Comments --> ExtractFromNode
    Attributes --> ExtractFromNode
    TypeInfo --> ExtractFromNode
```

Sources: [check/src/metadata.rs:126-434]()

### Environment and Propagation

Metadata is extracted through a visitor pattern:

- A `MetadataVisitor` traverses the AST and collects metadata
- Metadata is stored in an environment with a map of symbols to metadata
- Metadata is propagated from declarations to references
- Type metadata is propagated to values with those types
- Record field metadata is preserved in the module structure

Key functions:
- `metadata_expr`: Extracts metadata from expressions
- `new_binding`: Processes metadata from value bindings
- `stack_var`: Associates metadata with a symbol

Sources: [check/src/metadata.rs:130-433]()

### Metadata Usage

Extracted metadata serves several purposes:

- Documentation generation from code comments
- Compiler features controlled by attributes
- IDE features like tooltips and code completion
- Runtime reflection capabilities

For example, a documentation comment on a function is preserved and can be accessed at runtime:

```
/// The identity function
let id x = x
```

This results in metadata containing:
- Comment: "The identity function"
- Arguments: `[x@3_8]`
- Definition: `id@3_5`

Sources: [check/tests/metadata.rs:36-136]()

## Integration in the Compiler

### Relationship Between Renaming and Metadata

Renaming and metadata extraction work closely together:

1. Renaming creates unique symbols for all identifiers
2. Metadata extraction associates documentation and attributes with these unique symbols
3. Later compiler phases can unambiguously reference metadata through the unique symbols

```mermaid
flowchart TD
    Source["Source Code"] --> Parse["Parse into AST"]
    
    Parse --> Rename["Rename Symbols
    (rename.rs)"]
    
    Rename --> Extract["Extract Metadata
    (metadata.rs)"]
    
    Extract --> TypeCheck["Type Checking"]
    
    subgraph "Symbol Transformation"
        OrigName["Original Name
        (e.g., 'id')"] --> UniqueID["Unique ID
        (e.g., 'id@3_5')"]
    end
    
    subgraph "Metadata Association"
        DocComment["Doc Comment
        /// Example"] --> MetadataObj["Metadata Object
        {comment: 'Example'}"]
        
        UniqueID --- MetadataObj
    end
```

Sources: [check/src/rename.rs](), [check/src/metadata.rs]()

### Metadata in the Records and Modules

A particularly important feature is how metadata is preserved in record structures. When a record is created:

1. Each field's metadata is collected
2. The metadata is organized in a hierarchical structure mirroring the record
3. This allows for precise documentation of complex data structures

For modules and types, metadata is similarly organized in a nested structure, with the `module` field of the Metadata structure containing child metadata.

```mermaid
flowchart TD
    RecordExpr["Record Expression
    { x = 1, y = 2 }"] --> RecordMetadata["Record Metadata
    {module: {...}}"]
    
    RecordMetadata --> FieldX["Field 'x' Metadata"]
    RecordMetadata --> FieldY["Field 'y' Metadata"]
    
    TypeMetadata["Type Definition Metadata
    (from type annotations)"] -.-> FieldX
    TypeMetadata -.-> FieldY
```

Sources: [check/src/metadata.rs:290-328](), [check/tests/metadata.rs:62-272]()

## Summary

The Metadata and Renaming systems in Gluon perform essential preparation of the AST before type checking:

1. **Renaming** ensures all symbols have unique identifiers, preventing ambiguity
2. **Metadata extraction** preserves documentation and attributes, associating them with the unique symbols

These systems enable features like documentation generation, IDE support, and runtime reflection, while maintaining the semantic integrity of the program during compilation.

---

# Page: Virtual Machine

# Virtual Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/debug.rs](tests/debug.rs)
- [tests/serialization.rs](tests/serialization.rs)
- [vm/src/channel.rs](vm/src/channel.rs)
- [vm/src/gc.rs](vm/src/gc.rs)
- [vm/src/interner.rs](vm/src/interner.rs)
- [vm/src/lazy.rs](vm/src/lazy.rs)
- [vm/src/lib.rs](vm/src/lib.rs)
- [vm/src/primitives.rs](vm/src/primitives.rs)
- [vm/src/reference.rs](vm/src/reference.rs)
- [vm/src/serialization.rs](vm/src/serialization.rs)
- [vm/src/source_map.rs](vm/src/source_map.rs)
- [vm/src/stack.rs](vm/src/stack.rs)
- [vm/src/thread.rs](vm/src/thread.rs)
- [vm/src/value.rs](vm/src/value.rs)
- [vm/src/vm.rs](vm/src/vm.rs)

</details>



This page provides an overview of the Gluon virtual machine (VM), which executes compiled Gluon code. The VM is a stack-based interpreter with garbage collection that supports threading, closures, and efficient memory management. For information about how code is compiled to VM bytecode, see [Compiler Frontend](#2) and [Core Expression System](#4.5).

## Architecture Overview

The Gluon VM follows a traditional stack-based virtual machine architecture with garbage collection. It consists of a global state that manages types and memory, thread objects for execution contexts, a stack for execution state, and a value representation system for manipulating data.

```mermaid
graph TD
    subgraph "Virtual Machine Components"
        GlobalVmState["GlobalVmState
        Manages global resources"]
        Thread["Thread
        Execution context"]
        Context["Context
        Running state"]
        Stack["Stack
        Values and frames"]
        GC["Garbage Collector
        Memory management"]
        Values["Value System
        Data representation"]
        
        GlobalVmState --> Thread
        Thread --> Context
        Context --> Stack
        Context --> GC
        Stack --> Values
        GC --> Values
    end
```

Sources:
- [vm/src/vm.rs:202-258](vm/src/vm.rs:202-258)
- [vm/src/thread.rs:449-476](vm/src/thread.rs:449-476)
- [vm/src/lib.rs:63-71](vm/src/lib.rs:63-71)

## Global VM State

The `GlobalVmState` is the central component that manages shared resources across the VM. It acts as the root for garbage collection, type information, and thread management.

### Key Components of GlobalVmState

- **Environment**: Contains global bindings and type information
- **Type System**: Manages type caching and type information
- **Garbage Collector**: Tracks memory allocation at the global level
- **Thread Management**: Tracks all active threads 
- **String Interning**: Efficiently stores and compares strings

```mermaid
classDiagram
    class GlobalVmState {
        +env: RwLock~Globals~
        +generics: RwLock~Map~
        +typeids: RwLock~Map~
        +interner: RwLock~Interner~
        +macros: MacroEnv
        +type_cache: TypeCache
        +gc: Mutex~Gc~
        +generation_0_threads: RwLock~ThreadSlab~
        +thread_reference_count: AtomicUsize
        +new()
        +register_type()
        +get_env()
        +cache_alias()
    }
    
    class Globals {
        +type_infos: TypeInfos
    }
    
    GlobalVmState --> Globals: contains
```

Sources:
- [vm/src/vm.rs:202-258](vm/src/vm.rs:202-258)
- [vm/src/vm.rs:544-737](vm/src/vm.rs:544-737)

## Threads and Execution

Gluon uses thread objects to represent independent execution contexts. Each thread has its own stack, garbage collector, and execution state.

### Thread Model

- **Thread**: Base execution context with stack and GC
- **RootedThread**: Reference-counted thread preventing GC
- **ThreadInternal**: Interface for thread manipulation
- **Context**: Contains execution state, stack and GC

```mermaid
classDiagram
    class Thread {
        +global_state: Arc~GlobalVmState~
        +parent: Option~GcPtr~Thread~~
        +rooted_values: RwLock~Vec~Value~~
        +child_threads: RwLock~ThreadSlab~
        +context: Mutex~Context~
        +new_thread()
        +root_thread()
        +collect()
        +push()
        +pop()
        +get_global()
    }
    
    class RootedThread {
        +thread: GcPtr~Thread~
        +rooted: bool
        +new()
        +with_global_state()
        +root_()
        +unroot_()
    }
    
    class Context {
        +stack: Stack
        +gc: Gc
    }
    
    RootedThread --> Thread: wraps
    Thread --> Context: contains
```

Sources:
- [vm/src/thread.rs:449-476](vm/src/thread.rs:449-476)
- [vm/src/thread.rs:533-548](vm/src/thread.rs:533-548)
- [vm/src/thread.rs:744-920](vm/src/thread.rs:744-920)

### Thread Execution

Threads execute bytecode instructions by:
1. Pushing values onto the stack
2. Manipulating stack frames
3. Calling functions (bytecode or external)
4. Managing memory through GC

Execution can be synchronous or asynchronous (via futures):

```mermaid
sequenceDiagram
    participant Application
    participant RootedThread
    participant Thread
    participant Stack
    participant GC
    
    Application->>RootedThread: run_expr()
    RootedThread->>Thread: execute()
    
    loop Execution
        Thread->>Stack: push/pop values
        Thread->>Stack: enter_scope/exit_scope
        Thread->>Thread: call functions
        Thread->>GC: allocate/collect
    end
    
    Thread-->>RootedThread: Result
    RootedThread-->>Application: Result
```

Sources:
- [vm/src/thread.rs:83-106](vm/src/thread.rs:83-106)
- [vm/src/thread.rs:108-137](vm/src/thread.rs:108-137)

## Value Representation

Gluon represents all values using the `Value` type, which wraps a `ValueRepr` enum. This provides a uniform interface for handling different types of data.

### Value Types

```mermaid
classDiagram
    class Value {
        +ValueRepr repr
        +get_repr()
        +obj_eq()
        +generation()
    }
    
    class ValueRepr {
        <<enum>>
        +Byte(u8)
        +Int(VmInt)
        +Float(f64)
        +String(GcStr)
        +Tag(VmTag)
        +Data(GcPtr~DataStruct~)
        +Array(GcPtr~ValueArray~)
        +Function(GcPtr~ExternFunction~)
        +Closure(GcPtr~ClosureData~)
        +PartialApplication(GcPtr~PartialApplicationData~)
        +Userdata(GcPtr~Box~dyn Userdata~~)
        +Thread(GcPtr~Thread~)
    }
    
    class DataStruct {
        +tag: VmTag
        +fields: Array~Value~
        +tag()
        +is_record()
    }
    
    class ClosureData {
        +function: GcPtr~BytecodeFunction~
        +upvars: Array~Value~
    }
    
    Value --> ValueRepr: contains
    ValueRepr --> DataStruct: variant
    ValueRepr --> ClosureData: variant
```

Sources:
- [vm/src/value.rs:395-445](vm/src/value.rs:395-445)
- [vm/src/value.rs:447-461](vm/src/value.rs:447-461)
- [vm/src/value.rs:61-73](vm/src/value.rs:61-73)
- [vm/src/value.rs:166-189](vm/src/value.rs:166-189)

## Stack and Frame Management

The VM uses a stack-based execution model with frames to track execution context.

### Stack Structure

- **Stack**: Contains values and frames for execution
- **Frames**: Mark function boundaries and maintain scope
- **State**: Holds execution state for different frame types

```mermaid
graph TD
    subgraph "Stack Structure"
        Stack["Stack
        values: Vec~Value~
        frames: Vec~Frame~State~~"]
        
        Frame1["Frame
        offset: VmIndex
        state: State
        excess: bool"]
        
        Frame2["Frame
        offset: VmIndex
        state: State
        excess: bool"]
        
        State1["ClosureState
        closure: GcPtr~ClosureData~
        instruction_index: usize"]
        
        State2["ExternState
        function: GcPtr~ExternFunction~
        call_state: ExternCallState"]
        
        Stack --> Frame1
        Stack --> Frame2
        Frame1 --> State1
        Frame2 --> State2
    end
```

Sources:
- [vm/src/stack.rs:422-429](vm/src/stack.rs:422-429)
- [vm/src/stack.rs:315-322](vm/src/stack.rs:315-322)
- [vm/src/stack.rs:281-285](vm/src/stack.rs:281-285)
- [vm/src/stack.rs:126-133](vm/src/stack.rs:126-133)
- [vm/src/stack.rs:166-172](vm/src/stack.rs:166-172)

### Frame Management

The stack manages frames which define function call boundaries and variable scope:

1. **Entering a function**: Push a new frame with function state
2. **Executing code**: Manipulate values within the current frame
3. **Returning from a function**: Pop the frame and return value
4. **Error handling**: Unwind frames during exceptions

Sources:
- [vm/src/stack.rs:467-583](vm/src/stack.rs:467-583)

## Garbage Collection

Gluon uses a mark-and-sweep garbage collector with generation support to manage memory.

### GC Components

- **Gc**: Main garbage collector
- **GcPtr**: Reference to garbage-collected data
- **Generation**: Tracks object age for generational GC
- **Trace**: Interface for tracing references

```mermaid
classDiagram
    class Gc {
        +values: Option~AllocPtr~
        +allocated_memory: usize
        +collect_limit: usize
        +memory_limit: usize
        +generation: Generation
        +alloc()
        +mark()
        +collect()
        +sweep()
    }
    
    class GcPtr~T~ {
        +ptr: NonNull~T~
        +generation()
        +unrooted()
        +ptr_eq()
    }
    
    class Generation {
        +is_root()
        +is_parent_of()
        +can_contain_values_from()
        +next()
    }
    
    class Trace {
        <<interface>>
        +root()
        +unroot()
        +trace()
    }
    
    Gc --> GcPtr: manages
    Gc --> Generation: uses
    GcPtr ..|> Trace: implements
```

Sources:
- [vm/src/gc.rs:210-258](vm/src/gc.rs:210-258)
- [vm/src/gc.rs:177-206](vm/src/gc.rs:177-206)

### GC Lifecycle

The garbage collection process:

1. **Allocation**: Values are allocated and tracked
2. **Marking**: Reachable values are marked recursively
3. **Sweeping**: Unmarked values are freed
4. **Compaction**: Memory is compacted (not implemented)

```mermaid
flowchart TD
    A["Allocate Value
    Track in GC"] --> B
    
    B{"Reached
    Threshold?"} -->|Yes| C
    B -->|No| A
    
    C["Mark Phase:
    Start from roots"] --> D["Mark all
    reachable values"] --> E
    
    E["Sweep Phase:
    Free unmarked values"] --> A
```

Sources:
- [vm/src/gc.rs:1050-1285](vm/src/gc.rs:1050-1285)

## Primitives and Basic Operations

The VM includes a set of primitive operations for basic types such as integers, floats, strings, and arrays.

### Primitive Operations

- **Arithmetic**: Addition, subtraction, multiplication, division
- **Comparison**: Equality, ordering
- **String**: Concatenation, slicing, searching
- **Array**: Indexing, slicing, appending

```mermaid
graph TD
    subgraph "Primitive Operations"
        Int["Integer Operations
        - Arithmetic
        - Bitwise
        - Comparisons"]
        
        Float["Float Operations
        - Arithmetic
        - Transcendental
        - Comparisons"]
        
        String["String Operations
        - Concatenation
        - Slicing
        - Searching"]
        
        Array["Array Operations
        - Indexing
        - Slicing
        - Appending"]
    end
```

Sources:
- [vm/src/primitives.rs:166-244](vm/src/primitives.rs:166-244)
- [vm/src/primitives.rs:246-363](vm/src/primitives.rs:246-363)
- [vm/src/primitives.rs:30-164](vm/src/primitives.rs:30-164)
- [vm/src/primitives.rs:478-550](vm/src/primitives.rs:478-550)

## Foreign Function Interface

The VM provides mechanisms for calling Rust functions from Gluon and vice versa.

### External Functions

- **ExternFunction**: Wrapper for external Rust functions
- **Userdata**: Interface for custom Rust types
- **Pushable/Getable**: Traits for value conversion

```mermaid
classDiagram
    class ExternFunction {
        +id: Symbol
        +function: extern "C" fn(*Thread) -> Status
    }
    
    class Userdata {
        <<trait>>
        +deep_clone()
    }
    
    class Pushable {
        <<trait>>
        +vm_push()
    }
    
    class Getable {
        <<trait>>
        +from_value()
    }
    
    ExternFunction ..> Pushable: uses
    ExternFunction ..> Getable: uses
    Userdata ..> Pushable: uses
    Userdata ..> Getable: uses
```

Sources:
- [vm/src/value.rs:38-46](vm/src/value.rs:38-46)
- [vm/src/primitives.rs:387-393](vm/src/primitives.rs:387-393)

## Channels and Concurrency

The VM supports concurrency through channels and thread spawning.

### Channels

- **Sender/Receiver**: Typed communication channels
- **spawn**: Creates new VM threads
- **yield_**: Yields control to other threads

```mermaid
classDiagram
    class Sender~T~ {
        +thread: GcPtr~Thread~
        +queue: Arc~Mutex~VecDeque~Value~~~
        +send()
    }
    
    class Receiver~T~ {
        +queue: Arc~Mutex~VecDeque~Value~~~
        +try_recv()
    }
    
    Sender~T~ --> Receiver~T~: shares queue with
```

Sources:
- [vm/src/channel.rs:38-71](vm/src/channel.rs:38-71)
- [vm/src/channel.rs:77-97](vm/src/channel.rs:77-97)
- [vm/src/channel.rs:209-267](vm/src/channel.rs:209-267)

## Serialization

The VM supports serialization of values and compiled functions for persistence and transfer.

### Serializable Components

- **Values**: All value types can be serialized
- **BytecodeFunction**: Compiled functions can be serialized
- **Thread state**: Thread execution state can be saved

```mermaid
graph TD
    subgraph "Serialization Components"
        Value["Value Serialization
        - Primitive types
        - Closures
        - Data structures"]
        
        Bytecode["Bytecode Serialization
        - Instructions
        - Constants
        - Debug info"]
        
        Thread["Thread Serialization
        - Stack
        - Globals
        - Types"]
    end
```

Sources:
- [vm/src/serialization.rs:119-280](vm/src/serialization.rs:119-280)
- [tests/serialization.rs:29-63](tests/serialization.rs:29-63)

## VM Integration and Embedding

The VM is designed to be embedded in Rust applications, providing a flexible scripting system.

### Integration Points

- **Thread creation**: Creating and managing VM threads
- **Function execution**: Running Gluon functions from Rust
- **Value conversion**: Converting between Gluon and Rust types
- **Error handling**: Managing errors between VM and host

```mermaid
flowchart LR
    subgraph "Host Application"
        RustApp["Rust Application"]
    end
    
    subgraph "Gluon VM"
        Thread["Thread"]
        Function["Function"]
        Value["Value"]
    end
    
    RustApp -->|"new_vm()"| Thread
    RustApp -->|"run_expr()"| Thread
    Thread -->|"execute()"| Function
    Function -->|"Return"| Value
    Value -->|"Getable::from_value()"| RustApp
    RustApp -->|"Pushable::vm_push()"| Value
```

Sources:
- [vm/src/thread.rs:827-860](vm/src/thread.rs:827-860)
- [vm/src/lib.rs:219-261](vm/src/lib.rs:219-261)

## Debugging Features

The VM includes debugging capabilities for runtime inspection and troubleshooting.

### Debug Features

- **Source mapping**: Maps instructions to source locations
- **Stack traces**: Generates stack traces on errors
- **Local variables**: Tracks local variable scopes
- **Hooks**: Allows for line and call hooks

```mermaid
classDiagram
    class SourceMap {
        +map: Vec~(usize, Line)~
        +emit()
        +line()
    }
    
    class LocalMap {
        +map: Vec~Local~
        +emit()
        +close()
        +locals()
    }
    
    class Local {
        +start: usize
        +end: usize
        +index: VmIndex
        +name: Symbol
        +typ: ArcType
    }
    
    SourceMap --> Local: references
    LocalMap --> Local: contains
```

Sources:
- [vm/src/source_map.rs:9-56](vm/src/source_map.rs:9-56)
- [vm/src/source_map.rs:100-138](vm/src/source_map.rs:100-138)
- [tests/debug.rs:40-70](tests/debug.rs:40-70)

## Summary

The Gluon Virtual Machine provides a robust execution environment for Gluon code with:

1. **Efficient Value Representation**: A unified system for representing all values
2. **Garbage Collection**: Automatic memory management 
3. **Concurrency Support**: Threads and channels for parallel execution
4. **FFI**: Easy integration with Rust code
5. **Debug Tools**: Source mapping and stack traces

The VM's architecture enables embedding in Rust applications while providing a safe, garbage-collected environment for executing Gluon code.

---

# Page: VM Core

# VM Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vm/src/channel.rs](vm/src/channel.rs)
- [vm/src/lazy.rs](vm/src/lazy.rs)
- [vm/src/primitives.rs](vm/src/primitives.rs)
- [vm/src/reference.rs](vm/src/reference.rs)
- [vm/src/vm.rs](vm/src/vm.rs)

</details>



The VM Core is the central component of the Gluon Virtual Machine, responsible for maintaining the global state, executing bytecode, managing memory, and providing primitive operations. It forms the runtime environment where Gluon programs are executed after compilation.

For information about thread execution specifically, see [Thread and Execution](#4.2). For details about how values are stored in memory, see [Value Representation](#4.3). For information about memory management, see [Garbage Collection](#4.4).

## Global VM State

At the heart of the VM Core is the `GlobalVmState` structure, which maintains the global state of the virtual machine.

```mermaid
graph TD
    GlobalVmState["GlobalVmState"] --> Env["Globals (env)"]
    GlobalVmState --> Generics["Generic Types (generics)"]
    GlobalVmState --> TypeIds["Type IDs (typeids)"]
    GlobalVmState --> Interner["String Interner (interner)"]
    GlobalVmState --> Macros["Macro Environment (macros)"]
    GlobalVmState --> TypeCache["Type Cache (type_cache)"]
    GlobalVmState --> GC["Garbage Collector (gc)"]
    GlobalVmState --> Threads["Thread Management (generation_0_threads)"]
    GlobalVmState --> DebugLevel["Debug Level (debug_level)"]
    GlobalVmState --> ThreadCount["Thread Reference Count (thread_reference_count)"]
    GlobalVmState --> Spawner["Task Spawner (spawner)"]
    
    Env --> TypeInfos["Type Infos (type_infos)"]
```

The `GlobalVmState` is defined in [vm/src/vm.rs:202-248]() and contains several key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `env` | `RwLock<Globals>` | Stores type information and global bindings |
| `generics` | `RwLock<FnvMap<String, ArcType>>` | Cache for generic type variables |
| `typeids` | `RwLock<FnvMap<TypeId, ArcType>>` | Maps Rust types to Gluon types |
| `interner` | `RwLock<Interner>` | Stores interned strings for efficiency |
| `macros` | `MacroEnv` | Stores macro definitions |
| `type_cache` | `TypeCache<Symbol, ArcType>` | Caches frequently used types |
| `gc` | `Mutex<Gc>` | The garbage collector instance |
| `generation_0_threads` | `RwLock<ThreadSlab>` | Tracks all generation 0 threads |
| `debug_level` | `RwLock<DebugLevel>` | Controls debugging information |
| `thread_reference_count` | `AtomicUsize` | Counts active rooted threads |
| `spawner` | `Option<Box<dyn Spawn>>` | Optional async task spawner |

Sources: [vm/src/vm.rs:202-248]()

### Initialization and Bootstrapping

The `GlobalVmState` is created using the builder pattern:

```mermaid
sequenceDiagram
    participant Client
    participant Builder as "GlobalVmStateBuilder"
    participant VM as "GlobalVmState"
    
    Client->>Builder: "new()"
    Client->>Builder: "spawner(optional_spawner)"
    Builder->>VM: "build()"
    VM->>VM: "add_types()"
    Note over VM: Registers built-in types
```

During initialization, the VM registers built-in types through the `add_types()` method [vm/src/vm.rs:548-591](), which includes:

- Primitive types: `Int`, `Byte`, `Float`, `String`, `Char`
- Special types: `IO<T>`, `Lazy<T>`, `Thread`

Sources: [vm/src/vm.rs:510-540](), [vm/src/vm.rs:548-591]()

### Type Management

The `GlobalVmState` provides methods for managing types:

- `register_type<T>()` - Registers a Rust type with the VM
- `get_type<T>()` - Gets the Gluon type for a Rust type
- `get_generic()` - Retrieves or creates a generic type variable
- `cache_alias()` - Caches a type alias

These methods allow bridging between Rust and Gluon's type systems, enabling seamless FFI.

Sources: [vm/src/vm.rs:627-683]()

## VM Environment System

The VM uses a hierarchical environment system to resolve identifiers and look up variables, types, and metadata.

```mermaid
graph TD
    Lookup["Identifier Lookup"] --> VmEnvInstance["VmEnvInstance"]
    VmEnvInstance --> VmEnvs["VM Environments (vm_envs)"]
    VmEnvInstance --> Globals["Global Environment (globals)"]
    
    VmEnvs --> |"find_var()/find_type()/find_kind()"| EnvResults["Environment Results"]
    Globals --> |"find_var()/find_type()/find_kind()"| GlobalResults["Global Results"]
    
    EnvResults --> |"First match wins"| Result["Result"]
    GlobalResults --> |"Fallback"| Result
```

### Environment Components

The environment system consists of the following components:

1. `VmEnv` trait [vm/src/vm.rs:293-297]() - Defines the interface for environment access:
   ```rust
   pub trait VmEnv:
       OptimizeEnv + CompilerEnv<Type = ArcType> + MetadataEnv + PrimitiveEnv + Trace
   {
       fn get_global(&self, name: &str) -> Option<RootedGlobal>;
   }
   ```

2. `VmEnvInstance` [vm/src/vm.rs:299-506]() - Concrete implementation that searches through:
   - Custom VM environments (from capabilities)
   - Global environment

3. `Globals` [vm/src/vm.rs:275-291]() - Stores global type information

Sources: [vm/src/vm.rs:293-506]()

### Identifier Resolution

The process of resolving identifiers, especially qualified names (like `module.submodule.name`), is handled by the `get_binding` method [vm/src/vm.rs:446-491]():

1. First, it tries to find a global by successively reducing the module path:
   - Try "module.submodule"
   - Try "module"
   - Error if no match found

2. Then, it follows the remaining fields by traversing the record structure:
   - For each field, it looks up in the record type
   - If the field exists, it extracts the corresponding value

This approach allows for dot-notation access to nested modules and records.

Sources: [vm/src/vm.rs:419-491]()

## Primitive Operations

The VM Core provides primitive operations that form the basis of Gluon's standard library.

```mermaid
graph TD
    Primitives["Primitive Operations"] --> Numeric["Numeric Operations"]
    Primitives --> String["String Operations"]
    Primitives --> Array["Array Operations"]
    Primitives --> FileSystem["File System Operations"]
    Primitives --> Concurrent["Concurrency Operations"]
    
    Numeric --> Int["Integer Operations<br>(arithmetic, bit manipulation)"]
    Numeric --> Float["Float Operations<br>(math functions, constants)"]
    Numeric --> Byte["Byte Operations<br>(bitwise, conversion)"]
    
    String --> StringManip["String Manipulation<br>(append, slice, split)"]
    String --> StringQuery["String Query<br>(length, contains, find)"]
    String --> StringConv["String Conversions<br>(parse, show)"]
    
    Array --> ArrayAccess["Array Access<br>(index, length)"]
    Array --> ArrayMod["Array Modification<br>(append, slice)"]
    
    FileSystem --> Path["Path Operations<br>(join, components)"]
    FileSystem --> File["File Operations<br>(read, metadata)"]
    
    Concurrent --> Thread["Thread Operations<br>(spawn, join, yield)"]
    Concurrent --> Channel["Channel Operations<br>(send, receive)"]
```

### Implementation and Loading

Primitive operations are implemented in [vm/src/primitives.rs]() and loaded into the VM using loader functions:

```rust
pub fn load<'vm>(vm: &'vm Thread) -> Result<ExternModule> {
    ExternModule::new(
        vm,
        record! {
            show_int => primitive!(1, std::prim::show_int),
            show_float => primitive!(1, std::prim::show_float),
            // ...more primitives
        },
    )
}
```

Category-specific loaders include:
- `load_int()` - Integer operations [vm/src/primitives.rs:593-654]()
- `load_float()` - Float operations [vm/src/primitives.rs:478-549]()
- `load_string()` - String operations [vm/src/primitives.rs:670-701]()
- `load_array()` - Array operations [vm/src/primitives.rs:657-667]()
- `load_byte()` - Byte operations [vm/src/primitives.rs:552-590]()
- `load_fs()` - File system operations [vm/src/primitives.rs:739-765]()
- `load_path()` - Path operations [vm/src/primitives.rs:769-815]()
- `load_char()` - Character operations [vm/src/primitives.rs:818-836]()

Sources: [vm/src/primitives.rs:30-902]()

### Example Primitive Implementations

Integer division remainder with error handling:
```rust
pub(crate) fn rem(dividend: VmInt, divisor: VmInt) -> RuntimeResult<VmInt, String> {
    if divisor != 0 {
        RuntimeResult::Return(dividend % divisor)
    } else {
        RuntimeResult::Panic(format!(
            "attempted to calculate remainder of {} divided by 0",
            dividend
        ))
    }
}
```

String append implementation:
```rust
pub(crate) fn append(lhs: WithVM<&str>, rhs: &str) -> RuntimeResult<Pushed<String>, Error> {
    #[derive(Trace)]
    #[gluon(gluon_vm)]
    struct StrAppend<'b> {
        lhs: &'b str,
        rhs: &'b str,
    }
    
    // Implementation details...
}
```

Sources: [vm/src/primitives.rs:170-179](), [vm/src/primitives.rs:250-291]()

## Special Types

The VM implements several special types that provide important functionality beyond basic primitives:

```mermaid
graph TD
    SpecialTypes["Special Types"] --> Lazy["Lazy&lt;T&gt;"]
    SpecialTypes --> Reference["Reference&lt;T&gt;"]
    SpecialTypes --> Channel["Channel"]
    SpecialTypes --> Thread["Thread"]
    
    Lazy --> LazyThunk["Thunk (unevaluated)"]
    Lazy --> LazyValue["Value (evaluated)"]
    Lazy --> LazyBlackhole["Blackhole (cycle detection)"]
    
    LazyThunk --> |"force()"| LazyValue
    LazyThunk --> |"force() (cycle)"| LazyBlackhole
    
    Reference --> RefValue["Mutex&lt;Value&gt;"]
    Reference --> |"get()"| GetValue["Get Value"]
    Reference --> |"set()"| SetValue["Set Value"]
    
    Channel --> Sender["Sender&lt;T&gt;"]
    Channel --> Receiver["Receiver&lt;T&gt;"]
    Sender --> Queue["Message Queue"]
    Receiver --> Queue
    
    Thread --> ThreadOps["spawn()/join()/yield()"]
```

### Lazy Evaluation

`Lazy<T>` [vm/src/lazy.rs:23-96]() enables lazy evaluation with cycle detection:

```rust
pub struct Lazy<T> {
    value: Mutex<Lazy_>,
    thread: GcPtr<Thread>,
    _marker: PhantomData<T>,
}

enum Lazy_ {
    Blackhole(usize, Option<(oneshot::Sender<()>, Shared<oneshot::Receiver<()>>)>),
    Thunk(Value),
    Value(Value),
}
```

When a `Lazy` value is forced, it evaluates the thunk, stores the result, and handles recursive forcing through blackholing.

Sources: [vm/src/lazy.rs:23-185]()

### Mutable References

`Reference<T>` [vm/src/reference.rs:12-47]() provides shared mutable state:

```rust
pub struct Reference<T> {
    value: Mutex<Value>,
    thread: GcPtr<Thread>,
    _marker: PhantomData<T>,
}
```

Operations:
- `get` - Retrieves the current value
- `set` - Updates the reference's value
- `make_ref` - Creates a new reference

Sources: [vm/src/reference.rs:12-150]()

### Concurrency Primitives

The VM provides concurrency primitives through channels and threads:

1. Channels [vm/src/channel.rs:38-97]():
   ```rust
   pub struct Sender<T> {
       thread: GcPtr<Thread>,
       queue: Arc<Mutex<VecDeque<Value>>>,
       _element_type: PhantomData<T>,
   }
   
   pub struct Receiver<T> {
       queue: Arc<Mutex<VecDeque<Value>>>,
       _element_type: PhantomData<T>,
   }
   ```

2. Thread operations [vm/src/channel.rs:179-410]():
   - `spawn` - Creates a new thread
   - `join` - Waits for a thread to complete
   - `yield_` - Yields execution
   - `sleep` - Pauses execution

Sources: [vm/src/channel.rs:38-453]()

## Bytecode Execution

The VM Core provides functions for creating and executing bytecode from compiled Gluon code.

### Bytecode Generation

The `new_bytecode_function` function [vm/src/vm.rs:86-129]() converts a `CompiledFunction` to a `BytecodeFunction`:

```rust
fn new_bytecode_function<'gc>(
    interner: &mut Interner,
    gc: &'gc mut Gc,
    vm: &GlobalVmState,
    f: CompiledFunction,
) -> Result<GcRef<'gc, BytecodeFunction>> {
    // Extract components from CompiledFunction
    let CompiledFunction {
        id, args, max_stack_size, instructions,
        inner_functions, strings, records, debug_info, ..
    } = f;
    
    // Process inner functions recursively
    let fs = inner_functions.into_iter()
        .map(|inner| /* recursively process */)
        .collect();
    
    // Process record fields
    let records = /* process record fields */;
    
    // Allocate the BytecodeFunction
    gc.alloc(Move(BytecodeFunction {
        name: id,
        args,
        max_stack_size,
        instructions,
        inner_functions: fs?,
        strings,
        records: records?,
        debug_info,
    }))
}
```

The `new_bytecode` function [vm/src/vm.rs:54-84]() creates a `ClosureData` from a `CompiledModule`, resolving global values needed by the function.

Sources: [vm/src/vm.rs:54-129]()

### Global Thunk Creation

The `new_global_thunk` method [vm/src/vm.rs:597-609]() creates a global function thunk:

```rust
pub fn new_global_thunk(
    &self,
    thread: &Thread,
    f: CompiledModule,
) -> Result<OpaqueValue<RootedThread, GcPtr<ClosureData>>> {
    let mut gc = self.gc.lock().unwrap();
    let env = self.get_env(thread);
    let mut interner = self.interner.write().unwrap();
    let byte_code = new_bytecode(&env, &mut interner, &mut gc, self, f)?;
    Ok(OpaqueValue::from_value(
        thread.root_value(Variants::from(byte_code)),
    ))
}
```

This function is used to create closures representing top-level definitions.

Sources: [vm/src/vm.rs:597-609]()

## Summary

The VM Core provides the fundamental infrastructure for executing Gluon programs:

1. **GlobalVmState** - Maintains the global state of the virtual machine
2. **Environment System** - Resolves identifiers in a hierarchical environment
3. **Primitive Operations** - Provides basic operations for numeric, string, and collection types
4. **Special Types** - Implements lazy evaluation, mutable references, and concurrency primitives
5. **Bytecode Execution** - Converts compiled code to bytecode and executes it

These components work together to form a complete execution environment for Gluon programs.

Sources: [vm/src/vm.rs](), [vm/src/primitives.rs](), [vm/src/channel.rs](), [vm/src/lazy.rs](), [vm/src/reference.rs]()

---

# Page: Thread and Execution

# Thread and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vm/src/lib.rs](vm/src/lib.rs)
- [vm/src/stack.rs](vm/src/stack.rs)
- [vm/src/thread.rs](vm/src/thread.rs)

</details>



This document explains the threading model and execution system in the Gluon virtual machine. It covers how code is executed, how threads manage the execution state, and how the stack-based execution model works. For information about the core VM structure, see [VM Core](#4.1), and for details on how values are represented, see [Value Representation](#4.3).

## Thread Model Overview

At the core of Gluon's execution model is the `Thread` structure, which represents a single execution context within the virtual machine. Threads in Gluon are not operating system threads but rather lightweight execution contexts that manage their own stack and garbage collection state while sharing a global environment.

```mermaid
classDiagram
    class Thread {
        global_state: Arc<GlobalVmState>
        parent: Option<GcPtr<Thread>>
        rooted_values: RwLock<Vec<Value>>
        child_threads: RwLock<ThreadSlab>
        thread_index: usize
        context: Mutex<Context>
        interrupt: AtomicBool
    }
    
    class RootedThread {
        thread: GcPtr<Thread>
        rooted: bool
    }
    
    class Context {
        stack: Stack
        gc: Gc
        hook: Hook
        poll_fns: Vec<PollFn>
    }
    
    class Stack {
        values: Vec<Value>
        frames: Vec<Frame<State>>
        max_stack_size: VmIndex
    }
    
    class Frame {
        offset: VmIndex
        state: State
        excess: bool
    }
    
    class State {
        <<enum>>
        Unknown
        Closure(ClosureState)
        Extern(ExternState)
    }
    
    Thread --> Context : contains
    RootedThread --> Thread : wraps
    Context --> Stack : contains
    Stack --> Frame : contains
    Frame --> State : contains
```

Sources: [vm/src/thread.rs:449-477](), [vm/src/thread.rs:534-545](), [vm/src/thread.rs:1495-1506]()

### Thread and RootedThread

The thread system in Gluon uses two primary types:

1. `Thread` - The core VM execution thread containing the execution state
2. `RootedThread` - A wrapper that ensures a thread isn't garbage collected

Threads in Gluon form a hierarchy, with child threads being able to access values from their parent threads. This allows for memory sharing while maintaining isolation where needed.

```mermaid
flowchart TD
    subgraph "Thread Hierarchy"
        RootedThread["RootedThread
        Entry point with reference counting"]
        Thread["Thread
        Execution context with stack and GC"]
        GlobalState["GlobalVmState
        Shared between threads"]
        
        RootedThread --> Thread
        Thread --> GlobalState
        
        MainThread["Main Thread"] --> ChildThread1["Child Thread 1"]
        MainThread --> ChildThread2["Child Thread 2"]
        ChildThread1 --> GrandchildThread["Grandchild Thread"]
        
        ChildThread1 -.-> MainThread
        ChildThread2 -.-> MainThread
        GrandchildThread -.-> ChildThread1
    end
```

Sources: [vm/src/thread.rs:449-477](), [vm/src/thread.rs:534-545](), [vm/src/thread.rs:746-778]()

A key aspect of the thread model is that each thread has:
- Its own stack for executing functions
- A local garbage collector that coordinates with the global collector
- A mutex-protected context to allow thread safety
- Access to a shared global environment (for types, functions, etc.)

New threads can be created with `new_thread()` which creates a child thread that shares the same global environment but has its own execution stack:

```rust
let child_thread = thread.new_thread()?;
```

Sources: [vm/src/thread.rs:746-778]()

## Execution Model

Gluon uses a stack-based execution model managed by the thread's context. The execution involves:

1. A stack of values
2. A series of stack frames representing function calls
3. Different execution states (closure execution, external function calls)

### Stack and Frames

The stack structure manages values during execution, with each function call creating a new frame. Frames track:
- The offset in the stack where the frame's values begin
- The current execution state
- Whether there are excess arguments

```mermaid
graph TD
    subgraph "Stack Architecture"
        Stack["Stack"] --> Values["Values
        [Value0, Value1, Value2, ...]"]
        
        Stack --> Frames["Frames
        [Frame0, Frame1, Frame2, ...]"]
        
        Frames --> Frame0["Frame 0
        offset: 0
        state: Unknown"]
        
        Frames --> Frame1["Frame 1
        offset: 2
        state: Closure"]
        
        Frames --> Frame2["Frame 2
        offset: 5
        state: Extern"]
        
        Values --> ValueSection0["Values for Frame 0
        [Value0, Value1]"]
        
        Values --> ValueSection1["Values for Frame 1
        [Value2, Value3, Value4]"]
        
        Values --> ValueSection2["Values for Frame 2
        [Value5, Value6, ...]"]
    end
```

Sources: [vm/src/stack.rs:422-445](), [vm/src/stack.rs:315-321](), [vm/src/stack.rs:281-285]()

## Execution Process

Execution in Gluon follows a specific pattern controlled by the `Execute` struct, which manages the execution of code on a thread.

```mermaid
sequenceDiagram
    participant Caller
    participant Execute
    participant Thread
    participant Stack
    participant GC as "Garbage Collector"
    
    Caller->>Execute: create with thread
    Execute->>Thread: resume
    Thread->>Stack: push arguments
    Thread->>Stack: create frame
    activate Stack
    
    loop Until Complete
        Stack->>Thread: execute instruction
        Thread->>Stack: update stack
        opt If GC Threshold Reached
            Thread->>GC: collect garbage
            GC->>Thread: report collected memory
        end
    end
    
    Stack->>Thread: pop result
    deactivate Stack
    Thread->>Execute: return result
    Execute->>Caller: return rooted value
```

Sources: [vm/src/thread.rs:63-106](), [vm/src/thread.rs:108-137](), [vm/src/thread.rs:1732-1833]()

### Thread States and Execution

A thread can be in different execution states, represented by the `State` enum:

1. `Unknown` - Initial state or at the top level
2. `Closure` - Executing a Gluon function
3. `Extern` - Executing an external (Rust) function

These states determine how instructions are executed and how the stack is managed during execution.

Sources: [vm/src/stack.rs:281-285]()

### Executing Code

Code execution happens through several methods:

1. `call_thunk` - Calls a zero-argument function stored in a closure
2. `execute_io` - Executes an IO action
3. `call_function` - Calls a function with arguments already on the stack
4. `resume` - Resumes execution of a suspended thread

Each of these methods manipulates the stack and executes code according to the current state.

Sources: [vm/src/thread.rs:1155-1265]()

## Asynchronous Execution

Gluon supports asynchronous execution through its integration with Rust's `Future` trait. This is particularly visible in:

1. The `Execute` and `ExecuteTop` structs that implement `Future`
2. The ability to return futures from extern functions
3. Support for polling futures to completion

```mermaid
flowchart TD
    subgraph "Asynchronous Execution Flow"
        Execute["Execute<T>
        Future implementation"]
        Poll["Poll
        Stage of execution"]
        Thread["Thread.resume()
        Continues execution"]
        Context["Context
        Manages execution state"]
        ExternFunction["ExternFunction
        Can return futures"]
        
        Execute --> Poll
        Poll --> Thread
        Thread --> Context
        Context --> Result["Result or Pending"]
        
        ExternFunction --> ReturnFuture["return_future
        Schedules future for polling"]
        ReturnFuture --> Context
    end
```

Sources: [vm/src/thread.rs:84-106](), [vm/src/thread.rs:1241-1265](), [vm/src/thread.rs:1607-1629]()

### Execution Flow

When executing code asynchronously:

1. `Thread.resume()` is called to continue execution
2. The thread executes until it completes or needs to wait for an asynchronous operation
3. If waiting, it returns `Poll::Pending`
4. When polled again, execution continues from where it left off

This model allows Gluon to efficiently integrate with Rust's async ecosystem.

Sources: [vm/src/thread.rs:1241-1265](), [vm/src/thread.rs:1732-1833]()

## Memory Management and Safety

Thread execution involves careful memory management to ensure safety while avoiding unnecessary copying.

### Rooted Values

Values that need to survive garbage collection must be rooted. The `RootedValue` struct wraps a value and ensures it's tracked by the garbage collector:

```rust
struct RootedValue<T> {
    vm: T,             // The thread that owns the value
    rooted: bool,      // Whether the value is currently rooted
    value: Value,      // The actual value
}
```

Sources: [vm/src/thread.rs:150-157](), [vm/src/thread.rs:224-335]()

### Thread Roots

Threads themselves must be rooted to prevent garbage collection. The `RootedThread` type manages reference counting to ensure threads are kept alive as long as needed.

```rust
struct RootedThread {
    thread: GcPtr<Thread>,
    rooted: bool,
}
```

Sources: [vm/src/thread.rs:534-545](), [vm/src/thread.rs:654-698]()

## Stack Management

Stack management is a critical aspect of execution in Gluon. The stack is used to:

1. Pass arguments to functions
2. Store local variables
3. Return values from functions
4. Manage function call frames

### Stack Operations

The stack provides several operations to manipulate values:

| Operation | Description |
|-----------|-------------|
| `push`    | Adds a value to the top of the stack |
| `pop`     | Removes and returns the top value |
| `pop_many` | Removes multiple values from the top |
| `slide`   | Slides the top value down by removing values beneath it |
| `get_variant` | Gets a value at a specific index |
| `clear`   | Removes all values from the current frame |

Sources: [vm/src/stack.rs:434-542]()

### Frame Management

Stack frames manage the scope of function calls:

```mermaid
graph TD
    subgraph "Stack Frame Management"
        StackFrame["StackFrame<S>
        View of stack for current function"]
        
        StackFrame --> EnterScope["enter_scope()
        Creates a new frame for function call"]
        
        StackFrame --> ExitScope["exit_scope()
        Returns to calling function"]
        
        StackFrame --> FrameOperations["Frame Operations
        - push/pop values
        - access local variables
        - manage upvalues"]
        
        EnterScope --> NewFrame["New StackFrame"]
        ExitScope --> OldFrame["Previous StackFrame"]
    end
```

Sources: [vm/src/stack.rs:649-905]()

## Debugging and Error Handling

Gluon includes facilities for debugging and error handling during execution:

1. `DebugInfo` structure to provide information about the current execution state
2. Stack traces for error reporting
3. Hooks for debugging that can be triggered on line changes or function calls
4. Error handling for stack overflows, out of memory, and other runtime errors

Sources: [vm/src/thread.rs:1312-1370](), [vm/src/stack.rs:1118-1146]()

## Integration with External Functions

External (Rust) functions can be called from Gluon code through the `ExternState` mechanism. The process involves:

1. Pushing arguments to the stack
2. Creating a frame with the external function
3. Executing the function, which may return a value or a future
4. Handling the result or continuation

```mermaid
flowchart TD
    subgraph "External Function Execution"
        Start["Start External Function Call"]
        PushArgs["Push Arguments to Stack"]
        CreateFrame["Create ExternState Frame"]
        Execute["Execute External Function"]
        
        Start --> PushArgs
        PushArgs --> CreateFrame
        CreateFrame --> Execute
        
        Execute -->|Immediate Result| PushResult["Push Result to Stack"]
        Execute -->|Return Future| CreateFuture["Create Future for Polling"]
        
        CreateFuture --> SetPending["Set Frame to Pending"]
        SetPending --> ReturnPending["Return Poll::Pending"]
        ReturnPending --> ResumeLater["Resume on Next Poll"]
        
        PushResult --> ExitFrame["Exit Frame"]
        ResumeLater --> PollingComplete["Polling Complete"]
        PollingComplete --> PushResult
    end
```

Sources: [vm/src/thread.rs:1834-1921](), [vm/src/stack.rs:166-197]()

## Conclusion

The thread and execution system in Gluon provides a robust foundation for running Gluon code. It manages the stack-based execution model, provides garbage collection safety, supports asynchronous code, and allows for efficient memory sharing between threads while maintaining isolation.

Understanding this system is essential for working with Gluon internals, extending the VM with new features, or optimizing the performance of Gluon programs.

---

# Page: Value Representation

# Value Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/debug.rs](tests/debug.rs)
- [tests/serialization.rs](tests/serialization.rs)
- [vm/src/gc.rs](vm/src/gc.rs)
- [vm/src/interner.rs](vm/src/interner.rs)
- [vm/src/serialization.rs](vm/src/serialization.rs)
- [vm/src/source_map.rs](vm/src/source_map.rs)
- [vm/src/value.rs](vm/src/value.rs)

</details>



This page documents how values are represented in the Gluon virtual machine. It explains the internal structure of values, how different types are stored and managed in memory, and how values interact with the garbage collector. For information about garbage collection itself, see [Garbage Collection](#4.4).

## Overview

The Gluon VM uses a unified value representation system that allows efficient storage and manipulation of different types of data. All values in Gluon are represented by the `Value` type, which is a wrapper around the `ValueRepr` enum that describes the actual content of the value.

```mermaid
flowchart TD
    subgraph "Value System"
        Value["Value
        (wrapper type)"]
        ValueRepr["ValueRepr
        (enum of all possible types)"]
        Value --> ValueRepr
    end

    subgraph "Primitive Types"
        Byte["Byte (u8)"]
        Int["Int (VmInt)"]
        Float["Float (f64)"]
        Tag["Tag (VmTag)"]
    end

    subgraph "Reference Types"
        String["String (GcStr)"]
        Array["Array (ValueArray)"]
        Data["Data/Record (DataStruct)"]
        Function["Function (ExternFunction)"]
        Closure["Closure (ClosureData)"]
        PartialApp["PartialApplication"]
        Userdata["Userdata"]
        Thread["Thread"]
    end

    ValueRepr --> Primitive Types
    ValueRepr --> Reference Types

    GC["Garbage Collector"] --- Reference Types
```

Sources: [vm/src/value.rs:460-467](), [vm/src/value.rs:395-445]()

## Value Structure

The `Value` struct is a thin wrapper around `ValueRepr` that provides a more convenient API for working with values.

```mermaid
classDiagram
    class Value {
        ValueRepr repr
        get_repr() : &ValueRepr
        int(i: VmInt) : Value
        array(array: GcPtr<ValueArray>) : Value
        tag(tag: VmTag) : Value
        get_variants() : Variants
        generation() : Generation
        obj_eq(other: &Value) : bool
    }

    class ValueRepr {
        <<enum>>
        Byte(u8)
        Int(VmInt)
        Float(f64)
        String(GcStr)
        Tag(VmTag)
        Data(GcPtr<DataStruct>)
        Array(GcPtr<ValueArray>)
        Function(GcPtr<ExternFunction>)
        Closure(GcPtr<ClosureData>)
        PartialApplication(GcPtr<PartialApplicationData>)
        Userdata(GcPtr<Box<dyn Userdata>>)
        Thread(GcPtr<Thread>)
    }

    Value o-- ValueRepr
```

Sources: [vm/src/value.rs:460-467](), [vm/src/value.rs:395-445](), [vm/src/value.rs:480-545]()

### Value Memory Layout

All `Value` instances have the same size, regardless of the type they represent. This allows storing different types of values in homogeneous arrays and enables efficient pattern matching.

For primitive types (Byte, Int, Float, Tag), the data is stored directly in the `ValueRepr` enum. For reference types (String, Array, Data, Function, etc.), the actual data is stored on the heap and managed by the garbage collector, while the `ValueRepr` enum holds a `GcPtr` (garbage collector pointer) to the data.

```mermaid
flowchart LR
    subgraph "Stack/Register"
        Value["Value"]
    end

    subgraph "Heap (GC-managed)"
        StringData["String Data"]
        ArrayData["Array Data"]
        ClosureData["Closure Data"]
        DataStructData["DataStruct Data"]
    end

    Value -->|"ValueRepr::String"| StringData
    Value -->|"ValueRepr::Array"| ArrayData
    Value -->|"ValueRepr::Closure"| ClosureData
    Value -->|"ValueRepr::Data"| DataStructData
    Value -->|"ValueRepr::Int/Float/Byte/Tag"| Value
```

Sources: [vm/src/value.rs:395-445](), [vm/src/gc.rs:599-723]()

## Value Types

### Primitive Types

Primitive values are stored directly in the `ValueRepr` enum:

- **Byte**: 8-bit unsigned integer
- **Int**: Platform-dependent integer (typically 64-bit)
- **Float**: 64-bit floating-point number
- **Tag**: Used for variant tag indices

These types don't require garbage collection as they are copied by value.

Sources: [vm/src/value.rs:604-608]()

### String Type

Strings in Gluon are represented by the `GcStr` type, which is a garbage-collected string. The `ValueStr` struct wraps a `ValueArray` to ensure the byte array is valid UTF-8.

```mermaid
classDiagram
    class GcStr {
        GcPtr<ValueStr>
        from_utf8(array: GcRef<ValueArray>) : Result<GcRef<ValueStr>, ()>
        from_utf8_unchecked(array: GcPtr<ValueArray>) : GcStr
    }

    class ValueStr {
        ValueArray array
    }

    GcStr o-- ValueStr
    ValueStr o-- ValueArray
```

Sources: [vm/src/value.rs:337-379]()

### Data Structures

Gluon supports two main composite data structures:

1. **Data**: Used for variant types (sum types)
2. **Record**: Used for record types (struct-like objects)

Both are represented using the `DataStruct` type, which contains a tag and an array of fields.

```mermaid
classDiagram
    class DataStruct {
        tag: VmTag
        fields: Array<Value>
        tag() : VmTag
        is_record() : bool
        record_bit() : VmTag
    }

    class GcRef~DataStruct~ {
        get(vm: &Thread, field: &str) : Result<Option<Variants>>
        get_field(field: &InternedStr) : Option<Variants>
    }

    GcRef~DataStruct~ o-- DataStruct
```

The high bit of the tag is used to distinguish between Data and Record structures:
- If the high bit is set, it's a Record
- If the high bit is not set, it's a Data (variant)

Sources: [vm/src/value.rs:163-202]()

### Arrays

Arrays are represented by the `ValueArray` type, which is a garbage-collected array of values. The array can contain any type of value.

Sources: [vm/src/value.rs:416-416]()

### Functions and Closures

Gluon has three types of callable values:

1. **Function**: Represented by `ExternFunction`, these are external functions implemented in Rust
2. **Closure**: Represented by `ClosureData`, these are bytecode functions with captured variables
3. **PartialApplication**: Represented by `PartialApplicationData`, these are partially applied functions

```mermaid
classDiagram
    class ExternFunction {
        id: Symbol
        args: VmIndex
        function: extern "C" fn(&Thread) -> Status
    }

    class ClosureData {
        function: GcPtr<BytecodeFunction>
        upvars: Array<Value>
    }

    class BytecodeFunction {
        name: Symbol
        args: VmIndex
        max_stack_size: VmIndex
        instructions: Vec<Instruction>
        inner_functions: Vec<GcPtr<BytecodeFunction>>
        strings: Vec<InternedStr>
        records: Vec<Vec<InternedStr>>
        debug_info: DebugInfo
    }

    class PartialApplicationData {
        function: Callable
        args: Array<Value>
    }

    class Callable {
        <<enum>>
        Closure(GcPtr<ClosureData>)
        Extern(GcPtr<ExternFunction>)
        args() : VmIndex
    }

    ClosureData o-- BytecodeFunction
    PartialApplicationData o-- Callable
    Callable o-- ClosureData
    Callable o-- ExternFunction
```

Sources: [vm/src/value.rs:58-125](), [vm/src/value.rs:140-157](), [vm/src/value.rs:907-925](), [vm/src/value.rs:944-991]()

### Userdata

Userdata allows embedding custom Rust types within Gluon. These types must implement the `Userdata` trait, which provides garbage collection and debug information.

```mermaid
classDiagram
    class Userdata {
        <<trait>>
        deep_clone(&self, deep_cloner: &mut Cloner) : Result<GcRef<Box<dyn Userdata>>>
    }
```

Sources: [vm/src/value.rs:37-46]()

## Garbage Collection Integration

All values in Gluon that contain references (like strings, arrays, data structures, closures, etc.) are managed by the garbage collector. The `GcPtr` type is used to hold references to garbage-collected data, and all reference types implement the `Trace` trait, which allows the garbage collector to track and manage the memory.

```mermaid
flowchart TD
    subgraph "Garbage Collector System"
        GC["Gc
        (garbage collector)"]
        Generation["Generation
        (tracking GC roots)"]
        Trace["Trace
        (trait for GC-managed types)"]
    end

    subgraph "Value Pointers"
        GcPtr["GcPtr<T>
        (pointer to GC-managed value)"]
        GcRef["GcRef<T>
        (borrowed GC-managed value)"]
    end

    subgraph "Value Types"
        Value["Value"]
        ValueRepr["ValueRepr"]
        StringType["String Types"]
        ArrayType["Array Types"]
        DataType["Data Types"]
        FunctionType["Function Types"]
    end

    Value --> ValueRepr
    ValueRepr -->|"contains"| GcPtr
    GcPtr --> GC
    GcRef --> GcPtr
    Value -.->|"implements"| Trace
    GcPtr -.->|"implements"| Trace
    StringType -.->|"implements"| Trace
    ArrayType -.->|"implements"| Trace
    DataType -.->|"implements"| Trace
    FunctionType -.->|"implements"| Trace
    GC --> Generation
```

Key points about garbage collection integration:

1. The `Value` and `ValueRepr` types implement the `Trace` trait, allowing the garbage collector to track them
2. Reference types (String, Array, Data, etc.) also implement the `Trace` trait
3. The `GcPtr` type is used to hold references to garbage-collected data
4. The `GcRef` type is used to temporarily borrow references to garbage-collected data
5. Each garbage-collected value has a generation, which is used to determine when it can be collected

Sources: [vm/src/value.rs:993-997](), [vm/src/gc.rs:757-763](), [vm/src/gc.rs:1032-1048]()

## Value Operations

### Value Construction

Values can be created using various factory methods:

```
Value::int(i)      // Create an Int value
Value::array(array) // Create an Array value
Value::tag(tag)     // Create a Tag value
```

Sources: [vm/src/value.rs:485-494]()

### Value Comparison

Values can be compared for equality using either `==` (which compares the content) or `obj_eq` (which compares the identity for reference types):

```rust
value1 == value2    // Compare content
value1.obj_eq(&value2) // Compare identity for reference types
```

Sources: [vm/src/value.rs:523-544]()

### Value Printing

Values can be pretty-printed using the `ValuePrinter` struct, which formats values according to their types and the provided environment:

```rust
let printer = ValuePrinter::new(env, typ, value, debug_level);
println!("{}", printer);
```

The printer can handle complex nested structures and takes type information into account for proper formatting.

Sources: [vm/src/value.rs:636-891]()

## Serialization

Gluon values can be serialized and deserialized using the serialization system. This allows values to be saved to disk or transmitted over a network.

Key components of the serialization system:

1. The `SerializeState` and `DeserializeState` traits are implemented for `Value` and various value types
2. The `SeSeed` and `DeSeed` types provide context for serialization and deserialization
3. Special handling is required for reference types to maintain sharing relationships

Sources: [vm/src/serialization.rs:1-285](), [tests/serialization.rs:19-27](), [tests/serialization.rs:29-63]()

## Common Value Operations

| Operation | Description | Implementation |
|-----------|-------------|---------------|
| Creating values | Creating values of different types | `Value::int`, `Value::array`, etc. |
| Getting the type | Accessing the type of a value | `value.get_repr()` |
| Comparing values | Checking if two values are equal | `value1 == value2`, `value1.obj_eq(&value2)` |
| Getting fields | Accessing fields of records/data | `data_ref.get(vm, field)`, `data_ref.get_field(field)` |
| Converting to variants | Getting a value as variants | `value.get_variants()` |
| Printing values | Formatting values for display | `ValuePrinter::new(env, typ, value, debug_level)` |

Sources: [vm/src/value.rs:480-545](), [vm/src/value.rs:636-891]()

---

# Page: Garbage Collection

# Garbage Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/debug.rs](tests/debug.rs)
- [tests/serialization.rs](tests/serialization.rs)
- [vm/src/gc.rs](vm/src/gc.rs)
- [vm/src/interner.rs](vm/src/interner.rs)
- [vm/src/serialization.rs](vm/src/serialization.rs)
- [vm/src/source_map.rs](vm/src/source_map.rs)
- [vm/src/value.rs](vm/src/value.rs)

</details>



This page documents the garbage collection system in Gluon, explaining how memory is managed for values created during program execution. The garbage collector is responsible for tracking allocated objects, determining which ones are still in use, and reclaiming memory from objects that are no longer reachable. For information on how values are represented in memory, see [Value Representation](#4.3).

## Overview

Gluon implements a mark-and-sweep garbage collector to manage memory allocation and deallocation. The garbage collector resides in the VM component of the codebase and works closely with the value system to track and manage memory.

```mermaid
flowchart TB
    subgraph "Garbage Collection System"
        Gc["Gc
        (vm/src/gc.rs)"]
        GcPtr["GcPtr
        (Garbage Collected Pointer)"]
        Trace["Trace Trait
        (Object Traversal Protocol)"]
        Generation["Generation System
        (Hierarchical Memory Management)"]
        
        Gc --> GcPtr
        Gc --> Trace
        Gc --> Generation
    end
    
    subgraph "VM Value System"
        Value["Value
        (vm/src/value.rs)"]
        ValueRepr["ValueRepr
        (Value Representation)"]
        
        Value --> ValueRepr
    end
    
    subgraph "Thread System"
        Thread["Thread
        (vm/src/thread.rs)"]
        Context["Context
        (Execution Context)"]
        
        Thread --> Context
        Context --> Gc
    end
    
    Value --> GcPtr
    Thread --> Gc
```

Sources: [vm/src/gc.rs:1-224](), [vm/src/value.rs:1-60]()

## Core Components

### The Gc Struct

The `Gc` struct is the central component of the garbage collection system. It keeps track of all allocated objects, their memory usage, and handles the collection process.

```mermaid
classDiagram
    class Gc {
        values: Option<AllocPtr>
        allocated_memory: usize
        collect_limit: usize
        memory_limit: usize
        type_infos: Map<TypeId, TypeInfo>
        record_infos: Map<Arc<[InternedStr]>, TypeInfo>
        tag_infos: Map<InternedStr, TypeInfo>
        generation: Generation
        +new(generation, memory_limit)
        +alloc<T>() GcRef<T>
        +mark(GcPtr) bool
        +collect()
    }

    class Generation {
        value: i32
        +is_root() bool
        +disjoint() Generation
        +is_parent_of(Generation) bool
        +can_contain_values_from(Generation) bool
        +next() Generation
    }

    class GcHeader {
        next: Option<AllocPtr>
        marked: Cell<bool>
        value_size: usize
        type_info: *const TypeInfo
        +value() *mut ()
        +generation() Generation
    }

    class AllocPtr {
        ptr: *mut GcHeader
        +new<T>(type_info, value_size)
        +size() usize
    }

    Gc --> Generation
    Gc --> AllocPtr
    AllocPtr --> GcHeader
```

Sources: [vm/src/gc.rs:207-271](), [vm/src/gc.rs:172-206](), [vm/src/gc.rs:340-432]()

The garbage collector has several important fields:
- `values`: a linked list of all allocated objects
- `allocated_memory`: the amount of memory currently allocated
- `collect_limit`: when `allocated_memory` exceeds this value, a GC is triggered
- `memory_limit`: the maximum amount of memory that can be allocated
- `generation`: a generation identifier used for generational garbage collection

### The Generation System

Gluon uses a generation-based approach to memory management. Each garbage collector has a generation, and values from earlier (lower) generations can be shared with later generations without copying. This allows for efficient memory sharing between contexts.

As described in the code comments:

```
The generation of a gc determines what values it needs to copy and what values it can share. A gc can share values generated by itself (the same generation) and those in an earlier (lower) generation. It is important to note that two garbage collectors can have the same value as their generation but that does not mean that they can share values. This is only enforced in that values can only be shared up or down the tree of generations.
```

Sources: [vm/src/gc.rs:172-206](), [vm/src/gc.rs:230-258]()

### Garbage Collected Pointers

The `GcPtr` struct represents a pointer to a garbage-collected object. It serves as a safe wrapper around raw pointers and integrates with the GC system.

```mermaid
classDiagram
    class GcPtr~T~ {
        ptr: NonNull<T>
        +generation() Generation
        +poly_tag() Option<InternedStr>
        +field_map() Map<InternedStr, VmIndex>
        +field_names() Arc<[InternedStr]>
        +ptr_eq() bool
    }

    class GcRef~T~ {
        value: GcPtr<T>
        phantom: PhantomData<&'a T>
        +as_ref() &'a T
        +map<U>() GcRef<U>
    }

    GcRef --> GcPtr
```

Sources: [vm/src/gc.rs:595-724](), [vm/src/gc.rs:482-593]()

Key features of garbage collected pointers:
- `GcPtr<T>` is a non-nullable pointer to a garbage collected value
- `GcRef<'a, T>` is a borrowed reference to a garbage collected value with a lifetime
- Values referenced by `GcPtr` can only be safely accessed when rooted (accessible from the GC's root set)

## The Trace Protocol

The `Trace` trait is the core protocol that allows the garbage collector to traverse object graphs. Any type that contains GC pointers must implement this trait to ensure proper garbage collection.

```rust
pub unsafe trait Trace {
    unsafe fn root(&mut self) {}
    unsafe fn unroot(&mut self) {}
    fn trace(&self, gc: &mut Gc) {
        let _ = gc;
    }
}
```

The `Trace` trait has three methods:
- `root()`: Called when an object becomes a root (reachable from the stack)
- `unroot()`: Called when an object is no longer a root
- `trace()`: Called during the mark phase to traverse references from this object

When implementing `Trace`, the `impl_trace!` macro simplifies the process:

```rust
unsafe impl Trace for Value {
    impl_trace! {self, gc,
        mark(&mut self.get_repr(), gc)
    }
}
```

Sources: [vm/src/gc.rs:756-763](), [vm/src/value.rs:993-997]()

## Allocation and Collection Process

### Memory Allocation

Memory allocation in the garbage collector follows these steps:

1. The VM requests memory for a new object via `Gc::alloc<T>()`
2. If `allocated_memory` exceeds `collect_limit`, a garbage collection cycle runs
3. A new `AllocPtr` is created with the appropriate size and type information
4. The object is initialized using its `DataDef`
5. A `GcRef<T>` is returned, tying the allocated memory to the current context's lifetime

```mermaid
sequenceDiagram
    participant VM as "VM/Thread"
    participant GC as "Garbage Collector"
    participant Mem as "Memory System"
    
    VM->>GC: alloc<T>(data: DataDef)
    GC->>GC: Check if collection needed
    alt allocated_memory > collect_limit
        GC->>GC: collect()
    end
    GC->>Mem: allocate(size)
    Mem-->>GC: memory pointer
    GC->>GC: Create AllocPtr
    GC->>GC: Initialize value
    GC->>VM: Return GcRef<T>
```

Sources: [vm/src/gc.rs:94-122](), [vm/src/gc.rs:345-370]()

### Collection Cycle

The garbage collection cycle consists of mark and sweep phases:

1. **Mark Phase**:
   - All objects in the root set are marked as reachable
   - The `trace()` method is called on each marked object to find references
   - Each discovered reference is marked and its references are traced

2. **Sweep Phase**:
   - The list of allocated objects is traversed
   - Unmarked objects are deallocated
   - Marked objects are unmarked (in preparation for the next collection)

Sources: [vm/src/gc.rs:1050-1064]()

## DataDef for Object Initialization

The `DataDef` trait defines how data should be allocated and initialized in the garbage collector:

```rust
pub unsafe trait DataDef {
    type Value: ?Sized + for<'a> FromPtr<&'a Self> + Trace;
    fn size(&self) -> usize;
    fn initialize<'w>(self, ptr: WriteOnly<'w, Self::Value>) -> &'w mut Self::Value;
    fn fields(&self) -> Option<&[InternedStr]> { None }
    fn tag(&self) -> Option<&InternedStr> { None }
}
```

This trait allows different types of values to specify:
- How much memory they need
- How to initialize that memory
- Optional metadata like field names for records

Common implementations are found for various value types:
- `Move<T>` for simple value types
- `Def<'b>` for data structures
- `RecordDef<'b>` for record types
- `ClosureDataDef<'a, I>` for closures

Sources: [vm/src/gc.rs:293-309](), [vm/src/value.rs:205-230](), [vm/src/value.rs:286-305]()

## Value Types and Garbage Collection

Different value types integrate with the garbage collector in various ways:

```mermaid
flowchart TD
    subgraph "Value Types"
        direction LR
        ValueRepr["ValueRepr"]
        
        Primitive["Primitive Values
        - Int
        - Float
        - Byte
        - Tag"]
        
        Heap["Heap-allocated Values
        - String
        - Data
        - Array
        - Function
        - Closure
        - PartialApplication
        - Userdata
        - Thread"]
        
        ValueRepr --> Primitive
        ValueRepr --> Heap
    end
    
    subgraph "GC Integration"
        GcTrace["Trace Implementation"]
        Generation["Generation Tracking"]
        MemoryManagement["Memory Management"]
    end
    
    Heap --> GcTrace
    Heap --> Generation
    Heap --> MemoryManagement
    Primitive --> GcTrace
```

Sources: [vm/src/value.rs:394-445](), [vm/src/value.rs:510-544]()

### Primitive vs. Heap Values

- **Primitive values** (Int, Float, Byte, Tag) are stored directly and don't require GC
- **Heap-allocated values** are stored via `GcPtr` and need garbage collection
- The `generation()` method on `Value` determines if a value needs special handling during GC

Sources: [vm/src/value.rs:510-521]()

## Serialization and Garbage Collection

The garbage collector supports serialization and deserialization of values, which is important for persistent storage and cross-thread communication. This is handled in the serialization module.

The key challenges in serializing garbage-collected values:
- Preserving the object graph structure (including cycles)
- Restoring type information
- Recreating the appropriate memory layout

The serialization process uses unique IDs to track objects that have already been serialized, preventing infinite recursion in cyclic structures.

Sources: [vm/src/serialization.rs:107-336](), [tests/serialization.rs:19-64]()

## Root Management

Root management is a critical aspect of the garbage collector. Roots are objects that are directly accessible from the execution context and must not be collected.

The VM ensures that:
1. All values on the stack are considered roots
2. All global values are considered roots
3. All values in active closures are considered roots

When a function is called, its arguments and local variables become roots for the duration of the call. This rooting is managed through the thread's context.

Sources: [vm/src/gc.rs:756-763](), [vm/src/value.rs:993-997]()

## Integration with the VM

The garbage collector is integrated with the VM's thread system:

1. Each thread has a garbage collector instance
2. The thread's context manages the rooting and unrooting of values
3. During execution, values are allocated through the context's GC
4. Collection is triggered when memory usage exceeds the threshold

The clear separation between garbage collection and the rest of the VM makes it easier to reason about memory management and helps prevent memory leaks.

Sources: [vm/src/gc.rs:748-753]()

## Key Traits and Types

| Type/Trait | Purpose |
|------------|---------|
| `Gc` | Central garbage collector struct |
| `GcPtr<T>` | Pointer to a garbage-collected value |
| `GcRef<'a, T>` | Borrowed reference to a GC value |
| `Trace` | Protocol for traversing object graphs |
| `DataDef` | Protocol for allocating and initializing values |
| `Generation` | Represents the age generation of a GC |
| `GcHeader` | Metadata for a GC-allocated object |
| `AllocPtr` | Wrapper around raw allocated memory |
| `WriteOnly<'s, T>` | Safe interface for initializing uninitialized memory |

Sources: [vm/src/gc.rs:124-173](), [vm/src/gc.rs:595-600](), [vm/src/gc.rs:482-486](), [vm/src/gc.rs:756-763]()

## Safety Considerations

The garbage collector in Gluon must ensure that:

1. No memory is accessed after being freed
2. All memory is eventually freed when no longer needed
3. Memory is not leaked during serialization or thread termination

This is achieved through careful management of:
- Root tracking
- The `GcPtr` and `GcRef` types that provide safety guarantees
- The `Trace` trait that ensures all references are found
- Generation tracking to manage value sharing between contexts

The `unsafe` keyword is used in parts of the implementation, but the public API is designed to be safe when used correctly.

Sources: [vm/src/gc.rs:595-607](), [vm/src/gc.rs:748-763](), [vm/src/gc.rs:1050-1064]()

## Debug Support

The garbage collector includes support for debugging memory issues:

- `GcPtr` implements `Debug` for easy inspection
- Values implement `Debug` to help with diagnostics
- The `ValuePrinter` helps visualize values and their references

These tools can be used to diagnose memory leaks, unexpected garbage collection, or other memory-related issues.

Sources: [vm/src/value.rs:637-1087](), [tests/debug.rs:1-486]()

---

# Page: Core Expression System

# Core Expression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/inline.rs](tests/inline.rs)
- [vm/src/core/grammar.lalrpop](vm/src/core/grammar.lalrpop)
- [vm/src/core/interpreter.rs](vm/src/core/interpreter.rs)
- [vm/src/core/mod.rs](vm/src/core/mod.rs)
- [vm/src/core/optimize.rs](vm/src/core/optimize.rs)
- [vm/src/core/pretty.rs](vm/src/core/pretty.rs)
- [vm/src/core/purity.rs](vm/src/core/purity.rs)

</details>



The Core Expression System is a central intermediate representation (IR) in the Gluon compiler pipeline, positioned after type checking but before bytecode compilation. It provides a simplified, optimizable representation of Gluon programs suitable for analysis, transformation, and eventual bytecode generation. This page describes the structure and functionality of this system, which is primarily defined in the `vm/src/core` directory.

For information about the bytecode compiler that consumes core expressions, see [Virtual Machine](#4).

## Position in the Compiler Pipeline

```mermaid
flowchart TB
    SourceCode["Source Code (.glu)"] --> Parser["Parser"]
    Parser --> AST["AST Representation"]
    AST --> TypeCheck["Type Checker"]
    TypeCheck --> CoreTranslator["Core Translator"]
    CoreTranslator --> CoreExpr["Core Expression System"]
    CoreExpr --> Optimizer["Core Optimizer"]
    Optimizer --> OptimizedCore["Optimized Core Expressions"]
    OptimizedCore --> BytecodeCompiler["Bytecode Compiler"]
    BytecodeCompiler --> VM["Virtual Machine Execution"]
```

The Core Expression System serves multiple purposes:
1. Simplifies the AST into a more regular, typed form
2. Provides a foundation for program analysis and optimization
3. Acts as input for the bytecode compiler
4. Can be interpreted directly (for testing or compile-time evaluation)

Sources: [vm/src/core/mod.rs:27-34]()

## Core Expression Structure

The central type in the Core Expression System is `Expr<'a>`, which is defined as an enum with variants for different kinds of expressions:

```mermaid
classDiagram
    class Expr {
        <<enum>>
        +Const(Literal, Span)
        +Ident(TypedIdent~Symbol~, Span)
        +Call(CExpr, &[Expr])
        +Data(TypedIdent~Symbol~, &[Expr], BytePos)
        +Let(&LetBinding, CExpr)
        +Match(CExpr, &[Alternative])
        +Cast(CExpr, ArcType)
        +span() Span~BytePos~
    }
    
    class CExpr {
        <<type alias>>
        &Expr
    }
    
    class CoreExpr {
        +allocator: FrozenAllocator
        +expr: CExpr~'static~
        +new(allocator, expr)
        +expr() CExpr
        +with(f)
        +map(f)
    }
    
    class LetBinding {
        +name: TypedIdent~Symbol~
        +expr: Named
        +span_start: BytePos
        +bind_span() Span
    }
    
    class Named {
        <<enum>>
        +Recursive(Vec~Closure~)
        +Expr(CExpr)
    }
    
    class Closure {
        +pos: BytePos
        +name: TypedIdent~Symbol~
        +args: Vec~TypedIdent~Symbol~~
        +expr: CExpr
        +as_ref() ClosureRef
    }
    
    class Alternative {
        +pattern: Pattern
        +expr: CExpr
    }
    
    class Pattern {
        <<enum>>
        +Constructor(TypedIdent~Symbol~, Vec~TypedIdent~Symbol~~)
        +Record{typ, fields}
        +Ident(TypedIdent~Symbol~)
        +Literal(Literal)
    }
    
    class Literal {
        <<enum>>
        +Byte(u8)
        +Int(i64)
        +Float(NotNan~f64~)
        +String(Box~str~)
        +Char(char)
        +from_ast(literal)
    }
    
    CoreExpr --> Expr : contains
    Expr --> LetBinding : references
    Expr --> Alternative : references
    LetBinding --> Named : contains
    Named --> Closure : contains
    Alternative --> Pattern : contains
    Expr --> Literal : contains
    Pattern --> Literal : contains
```

The Core Expression System uses reference-based structures where expressions point to subexpressions through references rather than owning them directly. This design facilitates memory efficiency and enables expression sharing.

Sources: [vm/src/core/mod.rs:160-168](), [vm/src/core/mod.rs:374-401]()

### Expression Variants

The `Expr<'a>` enum represents different kinds of expressions:

| Variant | Description | Example in Gluon |
|---------|-------------|------------------|
| `Const` | Literal values | `42`, `"hello"` |
| `Ident` | Variable identifiers | `x`, `add` |
| `Call` | Function calls | `f(x, y)` |
| `Data` | Data construction | `Some(42)`, `{ x = 1, y = 2 }` |
| `Let` | Let bindings | `let x = 1 in x + 2` |
| `Match` | Pattern matching | `match opt with \| Some x -> x \| None -> 0` |
| `Cast` | Type casting | `expr : Type` |

Sources: [vm/src/core/mod.rs:160-168]()

### Pattern Matching

Pattern matching is represented by the `Pattern` enum and the `Alternative` struct:

```mermaid
classDiagram
    class Pattern {
        <<enum>>
        +Constructor(TypedIdent~Symbol~, Vec~TypedIdent~Symbol~~)
        +Record{typ: ArcType, fields: Vec~(TypedIdent~Symbol~, Option~Symbol~)~}
        +Ident(TypedIdent~Symbol~)
        +Literal(Literal)
    }
    
    class Alternative {
        +pattern: Pattern
        +expr: CExpr
    }
    
    Alternative --> Pattern : contains
```

The `Pattern` enum supports various pattern types:
- `Constructor`: For matching variant constructors (e.g., `Some(x)`, `None`)
- `Record`: For matching record structures (e.g., `{ x, y }`)
- `Ident`: For binding identifiers (e.g., `x`)
- `Literal`: For matching literal values (e.g., `42`, `"hello"`)

Sources: [vm/src/core/mod.rs:141-149](), [vm/src/core/mod.rs:151-156]()

## Memory Management with Arena Allocation

The Core Expression System uses arena allocation for efficient memory management:

```mermaid
classDiagram
    class Allocator {
        +arena: Arena~Expr~
        +alternative_arena: Arena~Alternative~
        +let_binding_arena: Arena~LetBinding~
        +new()
        +alloc(value) &T
        +alloc_iter(iter) &[T]
    }
    
    class ArenaAllocatable {
        <<trait>>
        +alloc_into(self, allocator) &Self
        +alloc_iter_into(iter, allocator) &[Self]
    }
    
    class ArenaExt {
        <<trait>>
        +alloc_fixed(iter) &mut [T]
    }
    
    Allocator --> ArenaAllocatable : uses
    Allocator --> ArenaExt : implements
```

The `Allocator<'a>` provides methods for allocating expressions, alternatives, and let bindings, storing them in respective arenas. This approach avoids excessive allocation and deallocation during compilation, improving performance.

Sources: [vm/src/core/mod.rs:642-656](), [vm/src/core/mod.rs:674-719]()

## Thread-Safe Expression Sharing

The system provides two main ways to represent expressions:

```mermaid
flowchart TB
    Expr["Expr&lt;'a&gt;"] --> freeze["freeze_expr()"]
    freeze --> CoreExpr["CoreExpr (thread-safe)"]
    
    subgraph Thread1["Thread 1"]
        CoreExpr
    end
    
    subgraph Thread2["Thread 2"]
        CoreExpr --> expr["expr()"] --> ExprRef["&amp;'a Expr&lt;'a&gt;"]
    end
```

1. `Expr<'a>`: The basic expression type tied to a specific lifetime
2. `CoreExpr`: A thread-safe wrapper that can be shared across threads

The `freeze_expr` function converts an `Expr<'a>` to a `CoreExpr`, making it suitable for concurrent access.

Sources: [vm/src/core/mod.rs:376-464](), [vm/src/core/mod.rs:602-614]()

## Translation from AST to Core Expressions

The `Translator` struct converts AST expressions to Core expressions:

```mermaid
flowchart LR
    AST["SpannedExpr&lt;Symbol&gt;"] --> translate["translate()"]
    translate --> Translator["Translator"]
    Translator --> translate_expr["translate_expr()"]
    translate_expr --> CoreExpr["Core Expressions"]
    
    subgraph TranslationProcess["Translation Process"]
        translate_alloc["translate_alloc()"]
        translate_["translate_()"]
        translate_let["translate_let()"]
    end
    
    Translator --- TranslationProcess
```

This translation process converts the high-level AST representation to the lower-level Core Expression representation, handling each AST expression type appropriately.

Sources: [vm/src/core/mod.rs:792-799](), [vm/src/core/mod.rs:801-905]()

## Core Expression Optimization

The Core Expression System includes facilities for optimizing expressions:

```mermaid
flowchart LR
    CoreExpr --> optimize["optimize()"]
    
    subgraph OptimizationPipeline["Optimization Pipeline"]
        unnecessary_allocation["optimize_unnecessary_allocation()"]
        purity["purity()"]
        dep_graph["DepGraph::used_bindings()"]
        dead_code["dead_code_elimination()"]
        analyze_costs["analyze_costs()"]
    end
    
    optimize --- OptimizationPipeline
    OptimizationPipeline --> OptimizedExpr["Global&lt;CoreExpr&gt;"]
```

Key optimizations include:
- **Unnecessary Allocation Elimination**: Avoids boxing data that's immediately destructured
- **Purity Analysis**: Determines which expressions are free of side effects
- **Dead Code Elimination**: Removes unused bindings
- **Cost Analysis**: Guides inlining decisions based on computational cost

Sources: [vm/src/core/optimize.rs:284-329](), [vm/src/core/purity.rs:37-48]()

## Core Expression Interpretation

The Core Expression System includes an interpreter that can evaluate expressions directly:

```mermaid
flowchart LR
    CoreExpr --> Compiler["Compiler"]
    
    subgraph CompilerComponents["Compiler Components"]
        local_bindings["local_bindings: ScopedMap"]
        all_local_bindings["all_local_bindings: FnvMap"]
        inlined_global_bindings["inlined_global_bindings: RefCell&lt;FnvMap&gt;"]
        costs["costs: Costs"]
        pure_symbols["pure_symbols: PurityMap"]
    end
    
    Compiler --- CompilerComponents
    Compiler --> compile_expr["compile_expr()"]
    compile_expr --> EvaluatedExpr["Evaluated CoreExpr"]
```

The interpreter enables compile-time evaluation of expressions, which is useful for optimizations like constant folding and inlining.

Sources: [vm/src/core/interpreter.rs:624-678]()

## Core Expression Pretty Printing

For debugging and testing purposes, the Core Expression System includes pretty printing functionality:

```mermaid
flowchart LR
    CoreExpr --> pretty["pretty()"] --> Doc["DocBuilder"]
    Doc --> render["render()"] --> String["String Representation"]
    
    subgraph PrettyPrinting["Pretty Printing Components"]
        pretty_literal["pretty_literal()"]
        pretty_pattern["Pattern::pretty()"]
    end
    
    pretty --- PrettyPrinting
```

This functionality converts Core expressions to human-readable text, which is particularly useful for visualizing and testing optimizations.

Sources: [vm/src/core/pretty.rs:54-290]()

## Example Core Expression Transformation

Let's examine how a simple Gluon expression is represented in the Core Expression System:

**Original Gluon code:**
```
match { x = 1, y = 2 } with
| { x, y } -> x + y
```

**After translation to Core expressions:**
```
let x = 1 in
let y = 2 in
(+) x y
```

This optimization eliminates the unnecessary record creation and pattern matching when the fields are immediately used. The optimizer recognizes that the record is only used for destructuring and directly binds the field values instead.

Sources: [vm/src/core/optimize.rs:198-282]()

## Common Operations on Core Expressions

The Core Expression System provides various utilities for manipulating expressions:

| Operation | Description | Implementation |
|-----------|-------------|----------------|
| `walk_expr` | Traverses an expression tree | [vm/src/core/optimize.rs:340-442]() |
| `walk_pattern` | Traverses a pattern tree | [vm/src/core/optimize.rs:444-483]() |
| `freeze_expr` | Creates a thread-safe expression | [vm/src/core/mod.rs:602-614]() |
| `translate` | Converts AST to Core expressions | [vm/src/core/mod.rs:792-799]() |
| `optimize` | Optimizes Core expressions | [vm/src/core/optimize.rs:284-329]() |

These operations form the foundation for working with Core expressions throughout the compiler.

## Conclusion

The Core Expression System serves as a pivotal part of the Gluon compiler, providing a representation that's suitable for optimization while remaining close to the source language semantics. Its arena-based memory management and thread-safe sharing capabilities make it efficient for compiler tasks, while its design facilitates various optimizations before bytecode generation.

---

# Page: API and Integration

# API and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/src/lib.rs](base/src/lib.rs)
- [c-api/src/lib.rs](c-api/src/lib.rs)
- [check/src/lib.rs](check/src/lib.rs)
- [tests/de.rs](tests/de.rs)
- [vm/src/api/de.rs](vm/src/api/de.rs)
- [vm/src/api/function.rs](vm/src/api/function.rs)
- [vm/src/api/mod.rs](vm/src/api/mod.rs)
- [vm/src/api/opaque.rs](vm/src/api/opaque.rs)
- [vm/src/api/ser.rs](vm/src/api/ser.rs)

</details>



This document provides a technical overview of Gluon's API and integration systems. It covers how to interact with the Gluon VM from host languages, primarily focusing on Rust and C interfaces, type marshaling, and function interoperability.

## Core API Architecture

Gluon's API system is designed to provide seamless integration between the Gluon language and host applications, with the primary focus on Rust integration and a C API for other languages.

```mermaid
graph TD
    subgraph "Rust Application"
        RustCode["Rust Code"]
    end

    subgraph "API Layer" 
        TypeMarshaling["Type Marshaling System"]
        RustAPI["VM API (Rust)"]
        CAPI["C API"]
        FFI["Foreign Function Interface"]
        Serialize["Serialization/Deserialization"]
    end

    subgraph "Gluon Runtime"
        VM["VM"]
        Stack["Stack"]
        Thread["Thread"]
        GC["Garbage Collector"]
    end

    RustCode --> RustAPI
    RustCode --> FFI
    RustCode --> Serialize
    
    RustAPI --> TypeMarshaling
    TypeMarshaling --> VM
    
    FFI --> VM
    
    Serialize --> TypeMarshaling
    
    CAPI --> VM
    
    VM --> Stack
    VM --> Thread
    VM --> GC
```

Sources: [vm/src/api/mod.rs:1-47](), [c-api/src/lib.rs:1-18]()

## Type Marshaling System

At the core of Gluon's API is the type marshaling system that converts between Rust and Gluon types. This system relies on three key traits:

```mermaid
classDiagram
    class VmType {
        +Type: type
        +make_type(vm: &Thread) -> ArcType
        +make_forall_type(vm: &Thread) -> ArcType
        +EXTRA_ARGS: VmIndex
    }
    
    class Pushable {
        +vm_push(self, context: &mut ActiveThread) -> Result<()>
        +status_push(self, context: &mut ActiveThread) -> Status
        +marshal<T>(self, vm: &Thread) -> Result<RootedValue<T>>
    }
    
    class Getable {
        +Proxy: type
        +from_value(vm: &Thread, value: Variants) -> Self
        +to_proxy(vm: &Thread, value: Variants) -> Result<Self::Proxy>
        +from_proxy(vm: &Thread, proxy: &mut Self::Proxy) -> Self
    }
    
    class AsyncPushable {
        +async_push(self, context: &mut ActiveThread, lock: Lock, frame_index: VmIndex) -> Poll<Result<()>>
        +async_status_push(self, context: &mut ActiveThread, lock: Lock, frame_index: VmIndex) -> Status
    }
    
    AsyncPushable <|-- Pushable
```

### VmType

The `VmType` trait creates a mapping between Rust types and Gluon types:

- `Type`: Associated type providing the Rust representation
- `make_type`: Generates the Gluon type representation
- `EXTRA_ARGS`: Specifies extra arguments for abstract return types

### Pushable

The `Pushable` trait allows Rust values to be pushed to the Gluon VM:

- `vm_push`: Pushes a value onto the VM stack
- `marshal`: Converts a Rust value to a rooted Gluon value

### Getable

The `Getable` trait extracts Gluon values as Rust values:

- `from_value`: Converts a Gluon value to a Rust value
- `to_proxy`/`from_proxy`: Handles borrowing semantics

Sources: [vm/src/api/mod.rs:437-462](), [vm/src/api/mod.rs:518-548](), [vm/src/api/mod.rs:562-568]()

## Primitive Type Conversions

Gluon implements the type marshaling traits for standard Rust types:

| Rust Type | Gluon Type | API Implementation |
|-----------|------------|-------------------|
| `()`      | `()` | [vm/src/api/mod.rs:812-827]() |
| `bool`    | `Bool` | [vm/src/api/mod.rs:925-952]() |
| `u8`      | `Byte` | [vm/src/api/mod.rs:829-849]() |
| `i32`, `i64`, etc. | `Int` | [vm/src/api/mod.rs:851-879]() |
| `f32`, `f64` | `Float` | [vm/src/api/mod.rs:881-924]() |
| `String`, `&str` | `String` | [vm/src/api/mod.rs:992-1026]() |
| `Vec<T>` | `Array a` | [vm/src/api/mod.rs:1182-1212]() |
| `Option<T>` | `Option a` | Handled in serialization |

The conversion system handles references, borrowing, and nesting generics automatically. Every type that needs to be passed between Gluon and Rust should implement these traits.

Sources: [vm/src/api/mod.rs:812-1134]()

## Function Interoperability

Gluon provides infrastructure for calling between Rust and Gluon.

### Rust Functions in Gluon

The `Primitive` and associated functions allow exposing Rust functions to Gluon:

```mermaid
flowchart TD
    RustFn["Rust Function"]
    VmFnTrait["VmFunction trait"]
    PrimWrap["Primitive wrapper"]
    GluonVM["Gluon VM"]
    
    RustFn -->|"implements"| VmFnTrait
    RustFn -->|"wrapped by"| PrimWrap
    PrimWrap -->|"pushed to"| GluonVM
    GluonVM -->|"calls"| RustFn
```

### Gluon Functions in Rust

The `Function<T, F>` type represents a Gluon function that can be called from Rust:

```mermaid
flowchart TD
    GluonFn["Gluon Function"]
    FnRef["Function<T, F>"]
    RustCall["Rust code calls function"]
    
    GluonFn -->|"referenced by"| FnRef
    FnRef -->|"call()/call_async()"| RustCall
    RustCall -->|"executes"| GluonFn
```

Sources: [vm/src/api/function.rs:27-51](), [vm/src/api/function.rs:129-185](), [vm/src/api/function.rs:407-475]()

## C API Integration

Gluon provides a C API to enable integration with other languages. The C API provides essential VM management functions and value conversion utilities.

### Key Functions

| Function | Purpose |
|----------|---------|
| `glu_new_vm()` | Creates a new Gluon VM |
| `glu_free_vm()` | Cleans up a VM instance |
| `glu_run_expr()` | Runs a Gluon expression |
| `glu_load_script()` | Loads a Gluon script |
| `glu_call_function()` | Calls a Gluon function |
| `glu_push_*()` | Pushes values to the stack |
| `glu_get_*()` | Retrieves values from the stack |

### C API Workflow Example

```mermaid
sequenceDiagram
    participant CCode as C/C++ Application
    participant CAPI as Gluon C API
    participant GVM as Gluon VM
    
    CCode->>CAPI: glu_new_vm()
    CAPI->>GVM: RootedThread::new()
    
    CCode->>CAPI: glu_load_script("module", "source")
    CAPI->>GVM: thread.load_script()
    
    CCode->>CAPI: glu_push_int(vm, 42)
    CAPI->>GVM: Thread::push()
    
    CCode->>CAPI: glu_call_function(vm, 1)
    CAPI->>GVM: thread.call_function()
    
    CCode->>CAPI: glu_get_int(vm, 0, &result)
    CAPI->>GVM: T::from_value()
    
    CCode->>CAPI: glu_free_vm(vm)
    CAPI->>GVM: RootedThread::from_raw()
```

Sources: [c-api/src/lib.rs:29-162](), [c-api/src/lib.rs:175-243]()

## Serialization

Gluon includes optional Serde integration for more complex type conversions.

### Deserialization (De\<T>)

The `De<T>` wrapper type facilitates deserializing Gluon values to Rust structures:

```mermaid
flowchart LR
    GluonValue["Gluon Value"]
    DeWrapper["De&lt;T&gt; Wrapper"]
    RustStruct["Rust Struct"]
    
    GluonValue -->|"from_value"| DeWrapper
    DeWrapper -->|"Deserialize"| RustStruct
```

### Serialization (Ser\<T>)

The `Ser<T>` wrapper type enables serializing Rust structures to Gluon values:

```mermaid
flowchart LR
    RustStruct["Rust Struct"]
    SerWrapper["Ser&lt;T&gt; Wrapper"]
    GluonValue["Gluon Value"]
    
    RustStruct -->|"Serialize"| SerWrapper
    SerWrapper -->|"vm_push"| GluonValue
```

Sources: [vm/src/api/de.rs:29-150](), [vm/src/api/de.rs:152-179](), [vm/src/api/ser.rs:21-149](), [vm/src/api/ser.rs:150-161]()

## Opaque Values

For safe type-erased handling of Gluon values, the API provides the `Opaque` type:

- `OpaqueRef<'a, V>` - A borrowed reference to a value
- `OpaqueValue<T, V>` - An owned value

Opaque values preserve type safety while allowing values to be passed through contexts where full type information may not be available.

```mermaid
classDiagram
    class Opaque {
        +from_value(value: T) -> Self
        +into_inner() -> T
        +get_value() -> &Value
        +get_variant() -> Variants
    }
    
    class OpaqueRef {
        +deref() -> &V
    }
    
    class OpaqueValue {
        +vm() -> &Thread
        +to_value() -> V
    }
    
    Opaque <|-- OpaqueRef
    Opaque <|-- OpaqueValue
```

Sources: [vm/src/api/opaque.rs:98-105](), [vm/src/api/opaque.rs:102-105](), [vm/src/api/opaque.rs:157-172](), [vm/src/api/opaque.rs:323-334]()

## Integration Examples

### Embedding Gluon in Rust

```rust
// Create a new VM
let thread = gluon::new_vm();

// Define a value we'll expose to Gluon
let value = 42;

// Add a global value to the VM
thread.get_database_mut().set_global("my_value", value);

// Run an expression that uses our value
let result = thread.run_expr::<i32>("test", "my_value + 1").unwrap();
assert_eq!(result, 43);

// Expose a Rust function to Gluon
fn add(x: i32, y: i32) -> i32 { x + y }
thread.register_function("add", add);

// Call our function from Gluon
let result = thread.run_expr::<i32>("test", "add 40 2").unwrap();
assert_eq!(result, 42);

// Get a Gluon function for use in Rust
let (mut fun, _) = thread.run_expr::<FunctionRef<fn(i32) -> i32>>(
    "test", "\\x -> x * 2"
).unwrap();

// Call the Gluon function from Rust
let result = fun.call(21).unwrap();
assert_eq!(result, 42);
```

### Using the C API

```c
// Create a VM
thread_t* vm = glu_new_vm();

// Load a script with a function
glu_load_script(vm, "math", 4, "let add x y = x + y in { add }", 28);

// Push arguments to the stack
glu_push_int(vm, 40);
glu_push_int(vm, 2);

// Call the function (takes 2 arguments)
glu_call_function(vm, 2);

// Get the result from the stack
int result;
glu_get_int(vm, 0, &result);
assert(result == 42);

// Clean up
glu_free_vm(vm);
```

Sources: [c-api/src/lib.rs:273-316](), [c-api/src/lib.rs:333-356]()

## Function Workflow in Detail

When working with functions between Gluon and Rust, the marshaling system handles the conversion of arguments and return values automatically:

```mermaid
sequenceDiagram
    participant Rust as Rust Code
    participant API as Gluon API
    participant VM as Gluon VM
    
    note over Rust,VM: Calling Gluon from Rust
    
    Rust->>VM: Obtain Function reference
    Rust->>API: Call function.call(args...)
    API->>API: Convert arguments with Pushable
    API->>VM: Push arguments to stack
    API->>VM: Execute function
    VM->>API: Return value on stack
    API->>API: Extract with Getable
    API->>Rust: Return typed result
    
    note over Rust,VM: Calling Rust from Gluon
    
    VM->>API: Invoke registered Rust function
    API->>API: Extract arguments with Getable
    API->>Rust: Call function with typed args
    Rust->>API: Return result
    API->>API: Convert result with Pushable
    API->>VM: Push result to stack
```

Sources: [vm/src/api/function.rs:407-475](), [vm/src/api/function.rs:266-317]()

## Conclusion

Gluon's API and integration system provides a comprehensive way to use Gluon within Rust applications and to expose Gluon to other languages via the C API. The type marshaling system, function interoperability, and optional serialization support enable seamless integration of Gluon with host applications.

For more information on the VM internals that underpin this API, see [Virtual Machine](#4). For details on embedding Gluon in an application, the [REPL](#6.1) provides a good example implementation.

---

# Page: VM API

# VM API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/de.rs](tests/de.rs)
- [vm/src/api/de.rs](vm/src/api/de.rs)
- [vm/src/api/function.rs](vm/src/api/function.rs)
- [vm/src/api/mod.rs](vm/src/api/mod.rs)
- [vm/src/api/opaque.rs](vm/src/api/opaque.rs)
- [vm/src/api/ser.rs](vm/src/api/ser.rs)

</details>



The VM API is Gluon's marshalling interface that enables Rust applications to interact with the Gluon virtual machine. It provides mechanisms for converting between Rust and Gluon values, executing Gluon code from Rust, and exposing Rust functions to Gluon. This page documents the API components and usage patterns for embedding Gluon in Rust applications. For information about the virtual machine implementation itself, see [Virtual Machine](#4) and for FFI details see [Foreign Function Interface](#5.2).

## Core Concepts and Architecture

The VM API serves as the bridge between Rust code and the Gluon virtual machine, providing a type-safe interface for value conversion and function execution.

```mermaid
graph TB
    subgraph "Rust Application"
        RustCode["Rust Code"]
        Pushable["Pushable\nTrait"]
        Getable["Getable\nTrait"]
        VmType["VmType\nTrait"]
        FunctionRef["FunctionRef\nType"]
        OpaqueValue["OpaqueValue\nType"]
    end
    
    subgraph "Gluon VM"
        Thread["Thread"]
        ValueRepr["ValueRepr"]
        Stack["Stack"]
        GC["Garbage Collector"]
    end
    
    RustCode --> Pushable
    RustCode --> Getable
    RustCode --> FunctionRef
    
    Pushable --> Thread
    Getable --> Thread
    VmType --> Thread
    FunctionRef --> Thread
    OpaqueValue --> Thread
    
    Thread --> Stack
    Thread --> GC
    Stack --> ValueRepr
    GC --> ValueRepr
```

Sources: [vm/src/api/mod.rs:1-100](), [vm/src/api/mod.rs:400-450](), [vm/src/api/function.rs:125-185]()

### Core Traits

The VM API is built around three fundamental traits that enable type-safe conversions between Rust and Gluon:

```mermaid
classDiagram
    class VmType {
        <<trait>>
        +type Type: ?Sized + Any
        +make_type(vm: &Thread) -> ArcType
        +make_forall_type(vm: &Thread) -> ArcType
        +const EXTRA_ARGS: VmIndex
    }
    
    class Pushable {
        <<trait>>
        +vm_push(self, context: &mut ActiveThread) -> Result<()>
        +status_push(self, context: &mut ActiveThread) -> Status
        +marshal<T>(self, vm: &Thread) -> Result<RootedValue<T>>
    }
    
    class Getable {
        <<trait>>
        +type Proxy: 'value
        +from_value(vm: &Thread, value: Variants) -> Self
        +to_proxy(vm: &Thread, value: Variants) -> Result<Self::Proxy>
        +from_proxy(vm: &Thread, proxy: &mut Self::Proxy) -> Self
    }
    
    class AsyncPushable {
        <<trait>>
        +async_push(self, context: &mut ActiveThread, lock: Lock, frame_index: VmIndex) -> Poll<Result<()>>
        +async_status_push(self, context: &mut ActiveThread, lock: Lock, frame_index: VmIndex) -> Status
    }
    
    Pushable --|> AsyncPushable
    VmType <-- Pushable
    VmType <-- Getable
```

Sources: [vm/src/api/mod.rs:436-568]()

#### VmType

The `VmType` trait maps Rust types to Gluon types. It's responsible for creating the appropriate Gluon type representation for a Rust type.

Key methods and constants:
- `make_type(vm: &Thread) -> ArcType`: Creates a Gluon type that corresponds to the Rust type
- `make_forall_type(vm: &Thread) -> ArcType`: Creates a polymorphic type with appropriate forall quantifiers
- `EXTRA_ARGS`: How many additional arguments a function returning this type requires

Sources: [vm/src/api/mod.rs:436-462]()

#### Pushable

The `Pushable` trait enables pushing Rust values onto the VM's stack.

Key methods:
- `vm_push(self, context: &mut ActiveThread) -> Result<()>`: Pushes the value onto the VM stack
- `marshal<T>(self, vm: &Thread) -> Result<RootedValue<T>>`: Converts the value to a `RootedValue`

Sources: [vm/src/api/mod.rs:517-559]()

#### Getable

The `Getable` trait enables retrieving Gluon values as Rust values.

Key methods:
- `from_value(vm: &Thread, value: Variants) -> Self`: Creates a Rust value from a Gluon value
- `to_proxy` and `from_proxy`: Handle intermediate representation for more complex conversions

Sources: [vm/src/api/mod.rs:560-568]()

### Built-in Type Implementations

The VM API provides implementations of the core traits for common Rust types:

| Rust Type | Gluon Type | Notes |
|-----------|------------|-------|
| `()` | Unit | Integer with value 0 |
| `bool` | Bool | Variant with tag 0 (False) or 1 (True) |
| `i32`, `i64`, etc. | Int | All integers converted to `VmInt` |
| `f32`, `f64` | Float | All floats converted to `f64` |
| `String`, `&str` | String | |
| `Vec<T>` | Array T | |
| `Option<T>` | Option T | |
| `char` | Char | Stored as integers |
| `Path`, `PathBuf` | String | Converted to/from UTF-8 strings |

Sources: [vm/src/api/mod.rs:812-1127]()

## Function Handling

The VM API provides mechanisms for both calling Gluon functions from Rust and exposing Rust functions to Gluon.

### Calling Gluon Functions

The `Function` type (and its aliases `FunctionRef` and `OwnedFunction`) represents Gluon functions that can be called from Rust.

```mermaid
classDiagram
    class Function {
        +value: RootedValue<T>
        +get_variant() -> Variants
        +vm() -> &Thread
        +call<Args...>(args...) -> Result<R>
        +call_async<Args...>(args...) -> Result<R>
        +call_any<A, R>(&self, args: impl IntoIterator<Item = A>) -> Result<R>
    }
    
    class FunctionRef {
        <<type alias>>
        Function<&Thread, F>
    }
    
    class OwnedFunction {
        <<type alias>>
        Function<RootedThread, F>
    }
    
    FunctionRef --|> Function
    OwnedFunction --|> Function
```

Sources: [vm/src/api/function.rs:122-181](), [vm/src/api/function.rs:404-475]()

Example usage pattern:

1. Obtain a function from Gluon (via `thread.run_expr` or `thread.get_global`)
2. Call the function with Rust values that implement `Pushable`
3. Receive a Rust value that implements `Getable`

Sources: [vm/src/api/function.rs:404-475]()

### Exposing Rust Functions to Gluon

The `Primitive` type allows exposing Rust functions to Gluon:

```mermaid
classDiagram
    class Primitive {
        +name: &'static str
        +function: GluonFunction
        +_typ: PhantomData<F>
    }
    
    class GluonFunction {
        <<type alias>>
        extern "C" fn(&Thread) -> Status
    }
    
    class VmFunction {
        <<trait>>
        +unpack_and_call(&self, vm: &Thread) -> Status
    }
    
    Primitive --> GluonFunction
    GluonFunction ..> VmFunction : "implements for closure types"
```

Sources: [vm/src/api/function.rs:25-95](), [vm/src/api/function.rs:228-317]()

## Opaque Values

The `Opaque` type family provides a way to work with Gluon values in Rust without fully converting them.

```mermaid
classDiagram
    class Opaque {
        +from_value(value: T) -> Self
        +into_inner(self) -> T
        +get_value() -> &Value
        +get_variant() -> Variants
        +get_ref() -> ValueRef
    }
    
    class OpaqueRef {
        <<type alias>>
        Opaque<Variants<'a>, V>
    }
    
    class OpaqueValue {
        <<type alias>>
        Opaque<RootedValue<T>, V>
        +vm() -> &Thread
        +to_value() -> V
    }
    
    OpaqueRef --|> Opaque
    OpaqueValue --|> Opaque
```

Sources: [vm/src/api/opaque.rs:98-350]()

Key uses:
- Pass Gluon values through Rust code without converting them
- Store Gluon values with proper garbage collection handling
- Access specific types of values (e.g., arrays, closures) with specialized methods

## Serialization and Deserialization

The VM API includes support for serde-based serialization and deserialization, allowing complex Rust types to be converted to and from Gluon values.

### De - Deserializing from Gluon to Rust

The `De` wrapper implements `Getable` for any type that implements `Deserialize`, allowing conversion from Gluon values to complex Rust types.

```mermaid
flowchart LR
    GluonValue["Gluon Value"] --> Deserializer["Deserializer"]
    Deserializer --> DeserializeSeed["DeserializeSeed"]
    DeserializeSeed --> RustValue["Rust Value\nimplementing Deserialize"]
    
    De["De<T>"] --> GluonValue
    De --> RustValue
```

Sources: [vm/src/api/de.rs:151-179](), [vm/src/api/de.rs:182-189]()

### Ser - Serializing from Rust to Gluon

The `Ser` wrapper implements `Pushable` for any type that implements `Serialize`, allowing conversion from complex Rust types to Gluon values.

```mermaid
flowchart LR
    RustValue["Rust Value\nimplementing Serialize"] --> Serializer["Serializer"]
    Serializer --> GluonValue["Gluon Value"]
    
    Ser["Ser<T>"] --> RustValue
    Ser --> GluonValue
```

Sources: [vm/src/api/ser.rs:150-170](), [vm/src/api/ser.rs:182-201]()

## Usage Examples

### Basic Value Conversion

This example demonstrates converting between Rust and Gluon values:

```rust
// Push a Rust value to Gluon
let mut context = thread.current_context();
"Hello, world!".vm_push(&mut context)?;

// Get a Gluon value as a Rust value
let result: i32 = thread.run_expr("", "1 + 2")?;
assert_eq!(result, 3);
```

### Function Calling

This example shows calling a Gluon function from Rust:

```rust
// Define and run a Gluon function
let (mut add, _) = thread.run_expr::<FunctionRef<fn(i32, i32) -> i32>>(
    "",
    "let add x y = x + y in add"
)?;

// Call the function with Rust values
let result = add.call(40, 2)?;
assert_eq!(result, 42);
```

### Exposing Rust Functions

This example shows exposing a Rust function to Gluon:

```rust
extern "C" fn rust_add(thread: &Thread) -> Status {
    let mut context = thread.current_context();
    let a: i32 = context.get_argument(0)?;
    let b: i32 = context.get_argument(1)?;
    (a + b).vm_push(&mut context)
}

// Create a primitive function
let prim = primitive::<fn(i32, i32) -> i32>("rust_add", rust_add);

// Add it to Gluon's scope
thread.global_env().add_global("rust_add", prim);
```

### Using Serialization

This example shows using serde integration:

```rust
#[derive(Serialize, Deserialize)]
struct Point {
    x: f64,
    y: f64,
}

impl VmType for Point {
    type Type = Self;
    
    fn make_type(thread: &Thread) -> ArcType {
        // Create a record type with x and y fields
        // ...
    }
}

// Rust to Gluon
let point = Point { x: 1.0, y: 2.0 };
thread.run_expr::<()>("", &format!("let p = {:?} in p", Ser(point)))?;

// Gluon to Rust
let (De(point), _) = thread.run_expr::<De<Point>>("", "{ x = 3.0, y = 4.0 }")?;
assert_eq!(point.x, 3.0);
assert_eq!(point.y, 4.0);
```

---

# Page: Foreign Function Interface

# Foreign Function Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.rs](build.rs)
- [tests/api.rs](tests/api.rs)
- [tests/de.rs](tests/de.rs)
- [tests/io.rs](tests/io.rs)
- [tests/main.rs](tests/main.rs)
- [tests/parallel.rs](tests/parallel.rs)
- [tests/support/mod.rs](tests/support/mod.rs)
- [tests/tutorial.rs](tests/tutorial.rs)
- [tests/vm.rs](tests/vm.rs)
- [vm/src/api/de.rs](vm/src/api/de.rs)
- [vm/src/api/function.rs](vm/src/api/function.rs)
- [vm/src/api/mod.rs](vm/src/api/mod.rs)
- [vm/src/api/opaque.rs](vm/src/api/opaque.rs)
- [vm/src/api/ser.rs](vm/src/api/ser.rs)

</details>



Gluon's Foreign Function Interface (FFI) provides mechanisms to seamlessly call Rust functions from Gluon code and vice versa. This page documents the API and patterns for integrating Gluon with Rust applications. For information about VM API for integrating Gluon in Rust applications, see [VM API](#5.1).

## Overview

The FFI system in Gluon is built around three core traits:
- `VmType`: Maps Rust types to Gluon types
- `Pushable`: Converts Rust values to Gluon values
- `Getable`: Converts Gluon values to Rust values

These traits create a bidirectional bridge between Rust and Gluon, allowing values to flow in either direction with proper type safety.

```mermaid
flowchart TB
    subgraph "Rust Space"
        RustValue["Rust Value"]
        RustFunction["Rust Function"]
    end
    
    subgraph "Gluon VM"
        Stack["VM Stack"]
        GluonValue["Gluon Value"]
        GluonFunction["Gluon Function"]
    end
    
    RustValue -- "Pushable" --> Stack
    Stack -- "Getable" --> RustValue
    
    RustFunction -- "add_extern_module" --> GluonFunction
    GluonFunction -- "FunctionRef::call" --> RustFunction
```

Sources: [vm/src/api/mod.rs:437-462](), [vm/src/api/mod.rs:518-538](), [vm/src/api/mod.rs:562-568]()

## Core Traits

### VmType

The `VmType` trait defines how a Rust type maps to a Gluon type. This is the foundation of the FFI system, as it allows the VM to understand what Rust types correspond to which Gluon types.

```rust
pub trait VmType {
    type Type: ?Sized + Any;
    fn make_type(vm: &Thread) -> ArcType;
    const EXTRA_ARGS: VmIndex = 0;
}
```

Gluon provides implementations for common Rust types:
- Primitive types: `()`, `i32`, `f64`, `bool`, `String`, etc.
- Collection types: arrays, tuples
- Custom types: structs and enums (via serialization)

Sources: [vm/src/api/mod.rs:438-461]()

### Pushable

The `Pushable` trait allows pushing Rust values onto the Gluon VM stack.

```rust
pub trait Pushable<'vm>: AsyncPushable<'vm> {
    fn vm_push(self, context: &mut ActiveThread<'vm>) -> Result<()>;
    fn status_push(self, context: &mut ActiveThread<'vm>) -> Status;
    unsafe fn marshal_unrooted(self, vm: &'vm Thread) -> Result<Value>;
    fn marshal<T>(self, vm: &'vm Thread) -> Result<RootedValue<T>>;
}
```

This trait is implemented for most Rust standard types and can be implemented for your custom types.

Sources: [vm/src/api/mod.rs:518-559]()

### Getable

The `Getable` trait allows retrieving Gluon values as Rust values.

```rust
pub trait Getable<'vm, 'value>: Sized {
    type Proxy: 'value;
    fn from_value(vm: &'vm Thread, value: Variants<'value>) -> Self;
    fn to_proxy(vm: &'vm Thread, value: Variants<'value>) -> Result<Self::Proxy>;
    fn from_proxy(vm: &'vm Thread, proxy: &'value mut Self::Proxy) -> Self;
}
```

Like `Pushable`, it's implemented for common Rust types and can be extended for custom types.

Sources: [vm/src/api/mod.rs:562-568]()

## Calling Rust from Gluon

Exposing Rust functions to Gluon involves registering them with the VM. This is typically done using the `add_extern_module` function and the `primitive!` macro.

```mermaid
sequenceDiagram
    participant Rust
    participant GluonVM as "Gluon VM"
    participant GluonCode as "Gluon Code"
    
    Note over Rust: Define rust function
    Rust->>GluonVM: add_extern_module(name, function)
    Rust->>GluonVM: primitive!(args_count, function_name)
    GluonCode->>GluonVM: import! module_name
    GluonCode->>GluonVM: Call function
    GluonVM->>Rust: Execute rust function
    Rust->>GluonVM: Return result
    GluonVM->>GluonCode: Convert result to Gluon value
```

### Basic Function Registration

Here's the basic pattern for registering a Rust function:

1. Define your Rust function
2. Create an `ExternModule` with the function
3. Register the module with `add_extern_module`
4. Use `import!` in Gluon to access the function

The `primitive!` macro handles wrapping your function in the appropriate FFI layer:

```rust
primitive!(args_count, function_name)
```

Where `args_count` is the number of arguments your function takes.

Sources: [vm/src/api/function.rs:40-51](), [vm/src/api/function.rs:66-95](), [tests/api.rs:82-96]()

### Example: Simple Function

Let's examine a basic example from the test files:

```rust
fn test(s: OpaqueValue<&Thread, str>) -> String {
    let mut result = String::from(&s[..]);
    result.push_str(" world");
    result
}

let vm = make_vm();
add_extern_module(&vm, "test", |thread| {
    ExternModule::new(thread, primitive!(1, test))
});

let result = vm.run_expr::<String>("<top>", 
    r#"let test = import! test
       test "hello"
    "#).unwrap();
```

This exposes the Rust function `test` to Gluon, which can then call it with a string argument.

Sources: [tests/api.rs:106-121]()

### Working with Complex Types

For complex types, you'll need to implement the `VmType` trait to define how your Rust type maps to a Gluon type.

```rust
struct Test(VmInt);

impl VmType for Test {
    type Type = Test;
}

vm.register_type::<Test>("Test", &[])
    .unwrap_or_else(|_| panic!("Could not add type"));

add_extern_module(&vm, "test", |thread| {
    ExternModule::new(thread, primitive!(2, test))
});
```

Sources: [tests/api.rs:81-88]()

## Calling Gluon from Rust

To call Gluon functions from Rust, you need to:

1. Get a reference to the Gluon function
2. Cast it to the correct type
3. Call it with appropriate arguments

```mermaid
sequenceDiagram
    participant Rust
    participant GluonVM as "Gluon VM"
    participant GluonCode as "Gluon Code"
    
    Rust->>GluonVM: Load script or expression
    GluonVM->>GluonCode: Compile and evaluate
    Rust->>GluonVM: get_global("function_name")
    GluonVM-->>Rust: Return FunctionRef
    Rust->>GluonVM: FunctionRef::call(args)
    GluonVM->>GluonCode: Execute function
    GluonCode->>GluonVM: Return result
    GluonVM-->>Rust: Convert to Rust type
```

### Getting a Function Reference

Use `get_global` to get a reference to a Gluon function:

```rust
let mut f: FunctionRef<fn(VmInt) -> VmInt> = vm.get_global("add10").unwrap();
```

The type parameter to `FunctionRef` specifies the function signature.

Sources: [tests/vm.rs:64-68](), [vm/src/api/function.rs:129-141]()

### Calling Gluon Functions

Once you have a `FunctionRef`, you can call it with the `call` method:

```rust
let result = f.call(2).unwrap();
```

For asynchronous code, use `call_async`:

```rust
let result = f.call_async(2).await.unwrap();
```

Sources: [tests/vm.rs:65-66](), [vm/src/api/function.rs:414-449](), [vm/src/api/function.rs:461-475]()

## Type Conversions

The FFI system handles converting between Rust and Gluon types automatically, but understanding how types map is important.

### Primitive Type Mappings

| Rust Type | Gluon Type |
|-----------|------------|
| `()` | `()` |
| `i32`, `i64`, etc. | `Int` |
| `f32`, `f64` | `Float` |
| `bool` | `Bool` |
| `String`, `&str` | `String` |
| `char` | `Char` |
| `u8` | `Byte` |

Sources: [vm/src/api/mod.rs:814-1054]()

### Complex Type Mappings

For records (structs) and variants (enums), you can use the `record!` and `field_decl!` macros:

```rust
field_decl! { x, y }
type Vec2 = record_type! {
    x => f64,
    y => f64
};
```

Alternatively, you can use serialization with the `Ser` and `De` wrappers:

```rust
#[derive(Serialize)]
struct Vec2 {
    x: f64,
    y: f64,
}

impl VmType for Vec2 {
    type Type = Self;
    fn make_type(thread: &Thread) -> ArcType {
        // Define the type
    }
}
```

Sources: [vm/src/api/ser.rs:150-172](), [vm/src/api/de.rs:152-170](), [tests/api.rs:324-326]()

## OpaqueValue: Safe Type Bridging

The `OpaqueValue` type provides a safe way to pass values between Rust and Gluon:

```rust
pub struct OpaqueValue<T, V>(RootedValue<T>, PhantomData<V>);
```

`OpaqueValue` can be used to:
- Pass Rust values to Gluon without exposing internal details
- Pass Gluon values to Rust with type safety
- Maintain proper memory management across FFI boundaries

```rust
fn test(r: OpaqueValue<RootedThread, Test>, i: VmInt) -> VmInt {
    r.0 + i
}
```

Sources: [vm/src/api/opaque.rs:98-105](), [vm/src/api/opaque.rs:296-389](), [tests/api.rs:82-83]()

## Error Handling

Errors can occur when crossing the FFI boundary. All FFI operations return `Result<T, Error>` to handle these cases:

```rust
match f.call(arg) {
    Ok(value) => {
        // Use the value
    }
    Err(err) => {
        // Handle the error
    }
}
```

For IO operations, Gluon provides the `IO` type which can represent either a value or an exception:

```rust
pub enum IO<T> {
    Value(T),
    Exception(String),
}
```

This maps to Gluon's IO type and handles propagating errors across the FFI boundary.

Sources: [vm/src/api/mod.rs:267-298](), [tests/io.rs:44-50]()

## Serialization and Deserialization

For complex types, Gluon provides integration with Serde for serialization and deserialization:

```mermaid
flowchart LR
    subgraph "Rust"
        RustStruct["Rust Struct"]
        RustEnum["Rust Enum"]
    end
    
    subgraph "Serde"
        Serialize["Ser&lt;T&gt;"]
        Deserialize["De&lt;T&gt;"]
    end
    
    subgraph "Gluon"
        GluonRecord["Gluon Record"]
        GluonVariant["Gluon Variant"]
    end
    
    RustStruct -- "implement Serialize" --> Serialize
    Serialize -- "vm_push" --> GluonRecord
    GluonRecord -- "from_value" --> Deserialize
    Deserialize -- "implement Deserialize" --> RustStruct
    
    RustEnum -- "implement Serialize" --> Serialize
    Serialize -- "vm_push" --> GluonVariant
    GluonVariant -- "from_value" --> Deserialize
    Deserialize -- "implement Deserialize" --> RustEnum
```

### Serializing Rust to Gluon

The `Ser<T>` wrapper serializes Rust values to Gluon:

```rust
#[derive(Serialize)]
struct Vec2 {
    x: i32,
    y: i32,
}

impl VmType for Vec2 {
    type Type = Self;
    fn make_type(thread: &Thread) -> ArcType {
        // Define the type
    }
}

let vec = Vec2 { x: 3, y: 10 };
f.call(Ser(vec)).await.unwrap();
```

Sources: [vm/src/api/ser.rs:22-77](), [vm/src/api/ser.rs:150-201]()

### Deserializing Gluon to Rust

The `De<T>` wrapper deserializes Gluon values to Rust:

```rust
#[derive(Deserialize)]
struct Record {
    test: i32,
    string: String,
}

impl VmType for Record {
    type Type = Self;
    fn make_type(thread: &Thread) -> ArcType {
        // Define the type
    }
}

let (De(record), _) = thread
    .run_expr::<De<Record>>("test", r#" { test = 1, string = "test" } "#)
    .unwrap();
```

Sources: [vm/src/api/de.rs:30-149](), [vm/src/api/de.rs:152-179](), [tests/de.rs:33-88]()

## FFI Best Practices

1. **Type Safety**: Always define proper `VmType` implementations for your Rust types
2. **Error Handling**: Use `Result` and `IO` to properly propagate errors
3. **Memory Management**: Use `OpaqueValue` to safely pass references to data
4. **Avoid Unnecessary Conversions**: When dealing with large data, consider passing opaque references
5. **Thread Safety**: Be mindful of threading when using the async API

Sources: [tests/api.rs:395-452](), [tests/api.rs:499-547]()

## Example: Complete FFI Integration

Here's a complete example of registering a Rust function and calling it from Gluon:

```rust
// Define a Rust function to expose to Gluon
fn factorial(x: i32) -> i32 {
    if x <= 1 {
        1
    } else {
        x * factorial(x - 1)
    }
}

// Create a loader function
fn load_factorial(vm: &Thread) -> vm::Result<vm::ExternModule> {
    vm::ExternModule::new(vm, primitive!(1, factorial))
}

// Register the module
let vm = new_vm();
add_extern_module(&vm, "factorial", load_factorial);

// Call from Gluon
let expr = r#"
    let factorial = import! factorial
    factorial 5
"#;

let (result, _) = vm.run_expr::<i32>("example", expr).unwrap();
assert_eq!(result, 120);
```

Sources: [tests/tutorial.rs:35-62]()

---

# Page: Serialization

# Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/debug.rs](tests/debug.rs)
- [tests/serialization.rs](tests/serialization.rs)
- [vm/src/gc.rs](vm/src/gc.rs)
- [vm/src/interner.rs](vm/src/interner.rs)
- [vm/src/serialization.rs](vm/src/serialization.rs)
- [vm/src/source_map.rs](vm/src/source_map.rs)
- [vm/src/value.rs](vm/src/value.rs)

</details>



## Purpose and Scope

The serialization system in Gluon provides functionality for converting Gluon values to and from various formats (primarily JSON). This system enables saving and loading program state, precompiling Gluon code to bytecode, and transferring values between different Gluon instances. This document covers the architecture of the serialization system, supported value types, and usage patterns.

For information about the Foreign Function Interface, which enables calling between Gluon and Rust code, see [Foreign Function Interface](#5.2).

## Architecture Overview

The Gluon serialization system is built on top of the Rust `serde` framework, with custom implementations for Gluon's specific value types. It handles garbage-collected references, cyclic data structures, and various value representations.

```mermaid
flowchart TD
    subgraph "Serialization System"
        SeSeed["SeSeed"]
        DeSeed["DeSeed\n(with 'gc lifetime)"]
        
        SeSeed --> NodeToId["NodeToId Map\n(Tracks object references)"]
        DeSeed --> GcMap["NodeMap\n(Reconstructs object references)"]
        DeSeed --> Thread["RootedThread\n(Access to VM)"]
        DeSeed --> Context["ExecuteContext\n(For GC allocation)"]
        DeSeed --> Symbols["Symbols\n(Symbol resolution)"]
    end

    subgraph "Serde Integration"
        SerializeState["SerializeState Trait"]
        DeserializeState["DeserializeState Trait"]
        
        SerializeState <--> Serializer["serde::Serializer\n(e.g., JSON)"]
        DeserializeState <--> Deserializer["serde::Deserializer\n(e.g., JSON)"]
    end

    subgraph "Value Types"
        Value["Value/ValueRepr"]
        GcPtr["GcPtr<T>"]
        BytecodeFunction["BytecodeFunction"]
        ClosureData["ClosureData"]
        DataStruct["DataStruct"]
        ValueArray["ValueArray"]
    end

    Value --> SerializeState
    Value --> DeserializeState
    GcPtr --> SerializeState
    GcPtr --> DeserializeState
    SeSeed --> SerializeState
    DeSeed --> DeserializeState
```

Sources: [vm/src/serialization.rs:16-67](). [vm/src/value.rs:382-460]()

## Serializable Value Types

The serialization system supports all Gluon value types. Each type has custom serialization/deserialization implementations to handle its specific structure.

```mermaid
classDiagram
    ValueRepr <|-- Int
    ValueRepr <|-- Float
    ValueRepr <|-- Byte
    ValueRepr <|-- String
    ValueRepr <|-- Data
    ValueRepr <|-- Array
    ValueRepr <|-- Tag
    ValueRepr <|-- Function
    ValueRepr <|-- Closure
    ValueRepr <|-- PartialApplication
    ValueRepr <|-- Userdata
    ValueRepr <|-- Thread
    
    class ValueRepr {
        Byte(u8)
        Int(VmInt)
        Float(f64)
        String(GcStr)
        Tag(VmTag)
        Data(GcPtr<DataStruct>)
        Array(GcPtr<ValueArray>)
        Function(GcPtr<ExternFunction>)
        Closure(GcPtr<ClosureData>)
        PartialApplication(GcPtr<PartialApplicationData>)
        Userdata(GcPtr<Box<dyn Userdata>>)
        Thread(GcPtr<Thread>)
    }
    
    class Data {
        tag: VmTag
        fields: Array<Value>
    }
    
    class Closure {
        function: GcPtr<BytecodeFunction>
        upvars: Array<Value>
    }
```

Sources: [vm/src/value.rs:382-444](). [vm/src/value.rs:164-175](), [vm/src/value.rs:59-73]()

### Primitive Types

Primitive types (integers, floats, bytes, and tags) are serialized directly. These types don't require special handling for garbage collection or reference tracking.

Sources: [vm/src/value.rs:604-608]()

### Compound Types

Compound types include:

- **Strings**: Serialized as UTF-8 text
- **Arrays**: Sequences of values
- **Data Structures**: Records and variants with fields
- **PartialApplications**: Partially applied functions with arguments

These types require special handling for garbage collection references and may contain cyclic references.

Sources: [vm/src/serialization.rs:119-126](), [vm/src/serialization.rs:164-172](), [vm/src/serialization.rs:216-293]()

### Function Values

Function values include:

- **External Functions**: Rust functions exposed to Gluon
- **Bytecode Functions**: Compiled Gluon functions
- **Closures**: Functions with captured variables

Function serialization includes function metadata (name, argument count) and, for closures, the captured variables.

Sources: [vm/src/serialization.rs:498-661](), [vm/src/value.rs:127-158]()

## Serialization Process

### Handling of Cyclic References

The serialization system uses reference tracking to handle cyclic data structures. This is implemented using:

- **Node-to-ID Map**: During serialization, maintains a mapping from object pointers to unique IDs
- **GC Map**: During deserialization, reconstructs objects based on these IDs

When an object is encountered multiple times, references after the first are replaced with a pointer to the originally serialized object.

```mermaid
flowchart TD
    subgraph "Serialization"
        SerObject["Serialize Object"]
        CheckSeen["Check if already seen"]
        AssignID["Assign unique ID"]
        SerFields["Serialize fields"]
        SerReference["Serialize reference to ID"]
        
        SerObject --> CheckSeen
        CheckSeen -- "First encounter" --> AssignID --> SerFields
        CheckSeen -- "Already seen" --> SerReference
    end
    
    subgraph "Deserialization"
        DeserObject["Deserialize Object"]
        CheckVariant["Check GraphVariant"]
        CreateObject["Create new object"]
        StoreID["Store in ID map"]
        DeserFields["Deserialize fields"]
        LookupID["Lookup object by ID"]
        
        DeserObject --> CheckVariant
        CheckVariant -- "Marked (new)" --> CreateObject --> StoreID --> DeserFields
        CheckVariant -- "Reference" --> LookupID
    end
```

Sources: [vm/src/serialization.rs:522-545](), [vm/src/serialization.rs:589-638]()

### Serialization Process

1. Create a `SeSeed` instance
2. Initialize the node-to-ID map for tracking references
3. Invoke `serialize_state` on the value with the `SeSeed` and a serializer
4. Recursively serialize the value and its fields
5. Track and handle cyclic references

Sources: [tests/serialization.rs:38-42](), [vm/src/serialization.rs:528-551]()

### Deserialization Process

1. Create a `DeSeed` instance with the VM thread and context
2. Initialize the GC map for reference reconstruction
3. Invoke `deserialize` with the `DeSeed` and a deserializer
4. Recursively deserialize the value and its fields
5. Reconstruct objects in the VM's heap
6. Resolve references to previously deserialized objects

Sources: [tests/serialization.rs:47-49](), [vm/src/serialization.rs:589-638]()

## Special Handling for Garbage Collection

Gluon uses a garbage-collected memory system, which requires special handling during serialization and deserialization:

1. **During serialization**: GC pointers are tracked to handle cyclic references
2. **During deserialization**: Objects are allocated through the VM's garbage collector

The `DataDef` trait is used to define how different types should be allocated in the GC heap.

Sources: [vm/src/gc.rs:293-309](), [vm/src/serialization.rs:700-747]()

## Custom Type Serialization

### Symbols and Interned Strings

Symbols and interned strings require special handling because they are unique objects that should maintain their identity:

- **Symbols**: Serialized as strings, deserialized by looking up in the symbol table
- **Interned Strings**: Serialized as strings, deserialized by interning in the VM's string table

Sources: [vm/src/serialization.rs:338-377](), [vm/src/interner.rs:88-108]()

### DataStruct Serialization

The `DataStruct` type (used for records and variants) has custom serialization to handle:

1. Tag values (for variants)
2. Field names (for records)
3. Field values

The system distinguishes between records and variants by examining the high bit of the tag value.

Sources: [vm/src/serialization.rs:174-235](), [vm/src/value.rs:164-189]()

### ClosureData Serialization

Closures require special handling to serialize:

1. The bytecode function
2. Captured variables (upvars)
3. Any cyclic references (e.g., recursive closures)

The serialization encodes the closure's structure to allow it to be recreated in a new VM instance.

Sources: [vm/src/serialization.rs:495-661](), [vm/src/value.rs:58-73]()

## Usage Examples

### Serializing and Deserializing Values

```rust
// Serializing a value to JSON
let mut buffer = Vec::new();
{
    let mut serializer = serde_json::Serializer::pretty(&mut buffer);
    let ser_state = SeSeed::new();
    value.serialize_state(&mut serializer, &ser_state).unwrap();
}

// Deserializing a value from JSON
let mut deserializer = serde_json::Deserializer::from_str(&json_str);
let deserialized_value = DeSeed::new(&thread, &mut thread.current_context())
    .deserialize(&mut deserializer)
    .unwrap();
```

Sources: [tests/serialization.rs:37-49]()

### Precompiling Code

The serialization system is used for precompiling Gluon code to bytecode:

```rust
// Compile to bytecode and serialize
let mut buffer = Vec::new();
{
    let mut serializer = serde_json::Serializer::new(&mut buffer);
    thread.compile_to_bytecode("module_name", &source_code, &mut serializer).await.unwrap()
}

// Deserialize and run the precompiled code
let mut deserializer = serde_json::Deserializer::from_slice(&buffer);
Precompiled(&mut deserializer)
    .run_expr(
        &mut thread.module_compiler(&mut thread.get_database()),
        &*thread,
        "module_name",
        "",
        (),
    )
    .await
    .unwrap()
```

Sources: [tests/serialization.rs:150-157](), [tests/serialization.rs:158-169]()

## Limitations

The serialization system has some limitations to be aware of:

1. **Userdata**: Objects implementing the `Userdata` trait cannot be cloned, limiting their serialization
2. **External Functions**: Only function metadata is serialized, not the implementation
3. **Thread Values**: Thread serialization is not fully implemented

The system includes safeguards to handle these cases, typically by skipping serialization or returning appropriate errors.

Sources: [vm/src/value.rs:38-45](), [vm/src/value.rs:432-444]()

## Integration with VM API

The serialization system is integrated with the VM API to provide:

1. **Module serialization**: Saving and loading compiled modules
2. **Expression evaluation**: Evaluating expressions with serialized results
3. **Precompilation**: Compiling and serializing code for later execution

The serialization system is an important part of Gluon's VM API, enabling efficient storage and transfer of Gluon values.

Sources: [tests/serialization.rs:140-187]()

## Supported Serialization Formats

The serialization system is format-agnostic, leveraging serde's support for various formats. The tests primarily use JSON, but other formats supported by serde can be used as well. The format-specific parts (serializer, deserializer) are separate from Gluon's serialization logic.

Sources: [tests/serialization.rs:18-27](), [tests/serialization.rs:38-42](), [tests/serialization.rs:151-152]()

---

# Page: Developer Tools

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [completion/src/lib.rs](completion/src/lib.rs)
- [completion/tests/completion.rs](completion/tests/completion.rs)
- [completion/tests/suggest.rs](completion/tests/suggest.rs)
- [completion/tests/support/mod.rs](completion/tests/support/mod.rs)
- [repl/src/main.rs](repl/src/main.rs)
- [repl/src/repl.rs](repl/src/repl.rs)

</details>



## Purpose and Scope

This document provides an overview of the developer tools available in the Gluon programming language. These tools are designed to enhance the development experience by providing interactive code evaluation, intelligent code completion, and clear error reporting. For information about embedding Gluon in applications, see [API and Integration](#5).

The developer tools include:
- REPL (Read-Eval-Print Loop) for interactive development and testing
- Code completion system for editor integration and improved productivity
- Error reporting system for clear and actionable feedback

## REPL (Read-Eval-Print Loop)

The REPL enables developers to write and evaluate Gluon code in an interactive environment, explore the type system, and experiment with language features.

### REPL Architecture

```mermaid
graph TD
    UserInput["User Input"] --> Editor["rustyline::Editor"]
    Editor --> Completer["Completer"]
    Completer --> Complete["complete()"]
    Complete --> CompleteSuggest["completion::suggest()"]
    
    Editor --> Readline["readline()"]
    Readline --> EvalLine["eval_line()"]
    EvalLine --> ParseRepl["parse_partial_repl_line()"]
    ParseRepl --> ReplLine["ReplLine (Expr|Let)"]
    ReplLine --> TypeCheck["typecheck_expr()"]
    TypeCheck --> RunExpr["run_expr()"]
    RunExpr --> ExecuteValue["ExecuteValue"]
    ExecuteValue --> ValuePrinter["ValuePrinter"]
    ValuePrinter --> Output["Formatted Output"]
```

Sources: 
- [repl/src/repl.rs:242-259]() - Completer implementation
- [repl/src/repl.rs:346-361]() - readline function
- [repl/src/repl.rs:363-383]() - eval_line function
- [repl/src/repl.rs:385-486]() - eval_line_ function (main evaluation logic)

### REPL Commands

The REPL provides special commands that begin with a colon to access information and control behavior:

| Command | Description | Implementation |
|---------|-------------|----------------|
| `:t <expr>` | Shows the type of an expression | `type_of_expr()` |
| `:i <name>` | Shows information about a name (type and documentation) | `find_info()` |
| `:k <type>` | Shows the kind of a type | `find_kind()` |
| `:d <level>` | Sets the debug level (none, low, high) | `switch_debug_level()` |

Sources:
- [repl/src/repl.rs:38-52]() - type_of_expr implementation
- [repl/src/repl.rs:54-66]() - find_kind implementation
- [repl/src/repl.rs:68-106]() - find_info implementation
- [repl/src/repl.rs:108-119]() - switch_debug_level implementation

### REPL Completion

The REPL integrates with the code completion system through the `rustyline` library to provide tab completion of identifiers, field names, and more:

```mermaid
graph TD
    RustyLine["rustyline::Editor"] --> Completer["Completer struct"]
    Completer --> Helper["rustyline::Helper trait"]
    Completer --> CompleteTrait["rustyline::completion::Completer trait"]
    Completer --> ValidatorTrait["rustyline::validate::Validator trait"]
    Completer --> HinterTrait["rustyline::hint::Hinter trait"]
    Completer --> HighlighterTrait["rustyline::highlight::Highlighter trait"]
    
    CompleteTrait --> CompleteFn["complete() function"]
    CompleteFn --> GluonComplete["complete() function"]
    GluonComplete --> CompletionSuggest["completion::suggest()"]
    
    ValidatorTrait --> ValidateFn["validate() function"]
    ValidateFn --> ParseCheck["parse_partial_repl_line()"]
```

Sources:
- [repl/src/repl.rs:159-163]() - Completer struct definition
- [repl/src/repl.rs:165-194]() - Validator implementation
- [repl/src/repl.rs:197-201]() - Hinter implementation
- [repl/src/repl.rs:203-240]() - Highlighter implementation
- [repl/src/repl.rs:242-259]() - Completer implementation
- [repl/src/repl.rs:121-157]() - complete function

## Code Completion

The code completion system analyzes Gluon code to provide contextually relevant suggestions for identifiers, field names, type names, and more. This system can be integrated into editors and IDEs or used by the REPL.

### Completion System Architecture

```mermaid
graph TD
    SuggestAPI["completion::suggest()"] --> Extract["Extract types/identifiers"]
    Extract --> Suggest["Suggest struct"]
    Suggest --> Stack["ScopedMap (stack, type_stack, patterns)"]
    
    CompletionAPI["completion::completion()"] --> FindVisitor["FindVisitor struct"]
    FindVisitor --> CompleteAt["complete_at()"]
    CompleteAt --> OnFound["OnFound trait"]
    OnFound --> ScopedVisit["Scoped visit of AST"]
    ScopedVisit --> MatchState["MatchState (Found|Empty|NotFound)"]
    MatchState --> Result["Found struct"]
    
    Result --> MatchValue["match_ (current match)"]
    Result --> EnclosingMatches["enclosing_matches (surrounding context)"]
    Result --> NearMatches["near_matches (nearby elements)"]
```

Sources:
- [completion/src/lib.rs:103-129]() - Suggest struct implementation
- [completion/src/lib.rs:212-218]() - MatchState enum
- [completion/src/lib.rs:31-42]() - Found struct
- [completion/src/lib.rs:44-60]() - Match enum
- [completion/src/lib.rs:759-792]() - complete_at function
- [completion/src/lib.rs:905-916]() - completion function

### Completion Types and Extraction

The completion system can find and extract different kinds of information based on the position in the code:

```mermaid
graph TD
    Extract["Extract trait"] --> TypeAt["TypeAt implementation"]
    Extract --> IdentAt["IdentAt implementation"]
    Extract --> SpanAt["SpanAt implementation"]
    
    TypeAt --> TypeOutput["Either<ArcKind, ArcType>"]
    IdentAt --> IdentOutput["&SymbolRef"]
    SpanAt --> SpanOutput["Span<BytePos>"]
    
    Match["Match enum"] --> ExprMatch["Expr variant"]
    Match --> PatternMatch["Pattern variant"]
    Match --> IdentMatch["Ident variant"]
    Match --> TypeMatch["Type variant"]
```

Sources:
- [completion/src/lib.rs:794-901]() - Extract trait and implementations
- [completion/src/lib.rs:44-60]() - Match enum definition
- [completion/src/lib.rs:917-929]() - find function

### Suggestion Generation

When generating completion suggestions, the system analyzes the current context to provide relevant options:

```mermaid
graph TD
    Suggest["suggest() function"] --> QueryConfig["SuggestionQuery"]
    QueryConfig --> Paths["paths (module search paths)"]
    QueryConfig --> Modules["modules (available modules)"]
    
    Suggest --> VisitAST["Visit AST at position"]
    VisitAST --> Context["Determine context"]
    Context -- "After dot (.)" --> FieldSuggestions["Suggest record fields"]
    Context -- "In pattern" --> PatternSuggestions["Suggest pattern matches"]
    Context -- "In type position" --> TypeSuggestions["Suggest types"]
    Context -- "In import" --> ImportSuggestions["Suggest modules"]
    Context -- "Default" --> IdentifierSuggestions["Suggest identifiers in scope"]
```

Sources:
- [completion/tests/suggest.rs:31-71]() - suggest_query implementation
- [completion/tests/suggest.rs:86-88]() - suggest function

### Supported Completion Scenarios

The completion system supports various completion scenarios:

1. **Identifier completion**:
   - Variables, functions, and type names
   - Scope-aware suggestions based on the current context

2. **Record field completion**:
   - Field names after dot notation (e.g., `record.`)
   - Field names in record construction (e.g., `{ f }`)
   - Field names in pattern matching (e.g., `let { f } = record`)

3. **Type-based completion**:
   - Type names in type annotations
   - Constructor names in match patterns
   - Type variables in generic functions

4. **Module-based completion**:
   - Module names in import statements
   - Nested modules in qualified paths

Sources:
- [completion/tests/suggest.rs:90-197]() - Identifier completion tests
- [completion/tests/suggest.rs:198-237]() - Field completion tests
- [completion/tests/suggest.rs:403-556]() - Module completion tests

## Error Reporting

Gluon provides detailed error reporting to help developers quickly identify and fix issues in their code.

### Error Representation

```mermaid
graph TD
    Error["Error"] --> VMError["VMError"]
    VMError --> MessageError["Message variant"]
    VMError --> StackTrace["stacktrace()"]
    
    Error --> ParserError["ParseErrors"]
    Error --> TypecheckError["TypeError"]
    
    Error --> Display["emit() method"]
    Display --> ColorOutput["ColorChoice configuration"]
    Display --> TerminalOutput["Terminal output"]
```

Sources:
- [repl/src/main.rs:40-54]() - Error type definition
- [repl/src/main.rs:307-327]() - Error handling in main

### Error Handling in the REPL

The REPL provides user-friendly error reporting, with different handling for different types of errors:

```mermaid
sequenceDiagram
    participant User
    participant REPL
    participant Compiler
    participant VM
    
    User->>REPL: Enter code with error
    REPL->>Compiler: Parse and typecheck
    Compiler-->>REPL: Return error
    alt VM Message Error
        REPL->>VM: Get stacktrace
        VM-->>REPL: Return stacktrace
        REPL->>User: Display error with stacktrace
    else Other Gluon Error
        REPL->>User: Display formatted error
    else Generic Error
        REPL->>User: Display simple error message
    end
```

Sources:
- [repl/src/repl.rs:363-383]() - Error handling in eval_line
- [repl/src/main.rs:307-327]() - Error handling in main

## Integration Examples

The developer tools in Gluon can be integrated into various workflows and environments.

### Editor Integration

```mermaid
graph TD
    Editor["Editor/IDE"] --> CompletionRequest["Completion Request"]
    Editor --> ErrorDisplay["Error Display"]
    
    CompletionRequest --> GluonCompletionAPI["completion::suggest()"]
    GluonCompletionAPI --> AST["AST Analysis"]
    AST --> TypeInformation["Type Information"]
    TypeInformation --> CompletionResults["Completion Results"]
    CompletionResults --> Editor
    
    ErrorDisplay --> GluonErrorAPI["Error.emit()"]
    GluonErrorAPI --> FormattedError["Formatted Error"]
    FormattedError --> Editor
```

Sources:
- [completion/src/lib.rs:987-1000]() - CompletionSymbol structure for editor integration
- [completion/src/lib.rs:1012-1024]() - all_symbols function for editor integration

### REPL Development Workflow

```mermaid
sequenceDiagram
    participant Developer
    participant REPL
    participant Completion
    participant TypeSystem
    
    Developer->>REPL: Enter ":t expr"
    REPL->>TypeSystem: Query type of expression
    TypeSystem-->>REPL: Return type
    REPL->>Developer: Display type
    
    Developer->>REPL: Press Tab for completion
    REPL->>Completion: Request completions
    Completion->>TypeSystem: Get type information
    TypeSystem-->>Completion: Return types
    Completion-->>REPL: Return suggestions
    REPL->>Developer: Display completion options
    
    Developer->>REPL: Enter expression with error
    REPL->>TypeSystem: Typecheck expression
    TypeSystem-->>REPL: Return error
    REPL->>Developer: Display formatted error
```

Sources:
- [repl/src/repl.rs:346-361]() - readline function with completion
- [repl/src/repl.rs:386-486]() - eval_line_ function handling execution

## Command-Line Interface

The REPL and other developer tools are accessible through a command-line interface defined in `repl/src/main.rs`.

### CLI Options

| Option | Description |
|--------|-------------|
| `-i, --interactive` | Starts the REPL |
| `--color` | Controls colored output (auto, always, always-ansi, never) |
| `--prompt` | Sets the REPL prompt string |
| `--debug` | Sets the debug level (none, low, high) |
| `--no-std` | Skips loading the standard library |
| `FILE` | Executes Gluon code from the specified file |

The CLI also supports subcommands:
- `fmt` - Formats Gluon source code
- `doc` - Generates documentation from Gluon code

Sources:
- [repl/src/main.rs:101-165]() - Command-line options definition
- [repl/src/main.rs:167-176]() - run_files function
- [repl/src/main.rs:239-294]() - run function

---

# Page: REPL

# REPL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [repl/src/main.rs](repl/src/main.rs)
- [repl/src/repl.rs](repl/src/repl.rs)

</details>



## Purpose and Overview

This document describes the Read-Eval-Print Loop (REPL) system in Gluon. The REPL provides an interactive environment for executing Gluon code, exploring types, and experimenting with the language. For information about code completion specifically, see [Code Completion](#6.2).

The Gluon REPL includes features for:
- Evaluating expressions and let bindings
- Inspecting types of expressions
- Finding information about types and bindings
- Auto-completion of identifiers
- Command history management
- Syntax validation for multi-line inputs

## Architecture

The REPL is implemented as a combination of Rust code and Gluon code, with the Rust components providing the core functionality and the Gluon code implementing the user-facing interface.

```mermaid
graph TD
    subgraph "REPL System"
        RustCore["Rust REPL Core"]
        RustyLine["Rustyline Integration"]
        GluonRepl["Gluon REPL Implementation"]
        ReplPrim["REPL Primitives"]
    end

    User(["User"]) -->|"Input"| RustyLine
    RustyLine -->|"Processes input"| RustCore
    RustCore -->|"Evaluates"| VM
    RustCore -->|"Calls"| ReplPrim
    ReplPrim -->|"Exposed as"| GluonRepl
    VM -->|"Results"| RustCore
    RustCore -->|"Output"| User

    subgraph "Gluon VM"
        VM["Virtual Machine"]
        TypeCheck["Type Checker"]
        Parser["Parser"]
        VM --> TypeCheck
        VM --> Parser
    end
```

Sources: [repl/src/repl.rs:682-703](), [repl/src/repl.rs:637-660](), [repl/src/repl.rs:662-680]()

## Core Components

### Rust Components

The REPL's Rust implementation consists of several key structures and functions:

```mermaid
classDiagram
    class Editor {
        +Mutex~rustyline::Editor~ editor
    }
    
    class Completer {
        +RootedThread thread
        +rustyline::hint::HistoryHinter hinter
        +rustyline::highlight::MatchingBracketHighlighter highlighter
    }
    
    class ReplLine {
        <<enum>>
        +Expr(Expr)
        +Let(ValueBinding)
    }
    
    Completer --|> rustyline::Helper
    Completer --|> rustyline::validate::Validator
    Completer --|> rustyline::hint::Hinter
    Completer --|> rustyline::highlight::Highlighter
    Completer --|> rustyline::completion::Completer
    
    Editor -- Completer : uses
```

Sources: [repl/src/repl.rs:159-258](), [repl/src/repl.rs:271-278]()

### Main Functions

The REPL provides several key functions:

1. **Evaluation and Execution**:
   - `eval_line`: Evaluates a line of Gluon code
   - `finish_or_interrupt`: Handles execution with interruption support

2. **Type and Information Inspection**:
   - `type_of_expr`: Gets the type of an expression
   - `find_kind`: Finds the kind of a type
   - `find_info`: Finds information about a type or value

3. **Editor Features**:
   - `complete`: Provides code completion suggestions
   - `readline`: Reads a line of input with editing support
   - `save_history`: Saves command history to disk

Sources: [repl/src/repl.rs:38-52](), [repl/src/repl.rs:54-66](), [repl/src/repl.rs:68-106](), [repl/src/repl.rs:121-157](), [repl/src/repl.rs:363-386](), [repl/src/repl.rs:571-604]()

## Initialization and Execution Flow

The REPL is initialized and run through the following process:

```mermaid
sequenceDiagram
    participant Main as "main.rs"
    participant REPLRun as "repl::run"
    participant CompileREPL as "compile_repl"
    participant GluonREPL as "repl.glu"
    participant RustyLine as "Editor"
    
    Main->>REPLRun: run(color, prompt, debug_level, use_std_lib)
    REPLRun->>Main: Build VM
    REPLRun->>CompileREPL: compile_repl(vm)
    CompileREPL->>CompileREPL: Load rustyline_types
    CompileREPL->>CompileREPL: Register REPL primitives
    CompileREPL->>CompileREPL: Register Rustyline module
    CompileREPL->>GluonREPL: Load repl.glu script
    REPLRun->>GluonREPL: Call repl function with settings
    
    loop REPL Loop
        GluonREPL->>RustyLine: readline(prompt)
        RustyLine->>GluonREPL: input
        GluonREPL->>GluonREPL: Process special commands
        GluonREPL->>REPLRun: eval_line(input)
        REPLRun->>GluonREPL: result
        GluonREPL->>GluonREPL: Display result
    end
```

Sources: [repl/src/repl.rs:662-680](), [repl/src/repl.rs:682-703](), [repl/src/main.rs:167-176](), [repl/src/main.rs:239-294]()

## Input Parsing and Evaluation

The REPL handles different types of input, primarily expressions and let bindings. Here's how the evaluation process works:

```mermaid
flowchart TD
    Input["User Input"] --> Parser["parse_partial_repl_line"]
    Parser --> ReplLine["ReplLine"]
    
    ReplLine -->|"ReplLine::Expr"| CompileExpr["Compile Expression"]
    ReplLine -->|"ReplLine::Let"| TransformLet["Transform Let Binding"]
    
    TransformLet --> CompileLet["Compile Let Binding"]
    CompileExpr --> Execute["Execute on VM"]
    CompileLet --> Execute
    
    Execute --> |"is_let_binding = true"| ExtractBindings["Extract Bindings"]
    Execute --> |"is_let_binding = false"| DisplayResult["Display Result"]
    
    ExtractBindings --> SetGlobals["set_globals"]
    SetGlobals --> DisplayResult
```

Sources: [repl/src/repl.rs:385-486](), [repl/src/repl.rs:488-569]()

### Handling Let Bindings

The REPL has special handling for let bindings, which allows variables defined in the REPL to be available in subsequent evaluations. Pattern matching is supported, letting users destructure complex values.

When a let binding is evaluated, the `set_globals` function recursively processes the pattern to store each bound variable in the VM's global environment:

1. For simple identifiers, the value is stored directly
2. For tuple patterns, each element is processed recursively
3. For record patterns, each field is processed recursively
4. For "as" patterns (e.g., `x @ pattern`), both the alias and the inner pattern are processed

Sources: [repl/src/repl.rs:488-569]()

## Code Completion

The REPL provides code completion through the `Completer` struct, which integrates with the rustyline library. The completion process:

1. Parses the current input line
2. Type-checks the expression as much as possible
3. Uses the completion system to find valid identifiers at the current position
4. Returns appropriate suggestions

```mermaid
flowchart LR
    Input["User Input + Cursor Position"] --> Parse["Parse Expression"]
    Parse --> TypeCheck["Type Check (Partial)"]
    TypeCheck --> Suggest["completion::suggest"]
    Suggest --> Filter["Filter Suggestions"]
    Filter --> Format["Format Results"]
    Format --> Display["Display Completions"]
```

Sources: [repl/src/repl.rs:121-157](), [repl/src/repl.rs:242-259]()

## Type and Information Inspection

The REPL provides several commands for inspecting types and bindings:

1. **`:t expr`** - Shows the type of an expression
   - Implemented by `type_of_expr`
   - Typechecks the expression without executing it

2. **`:k type`** - Shows the kind of a type
   - Implemented by `find_kind`
   - Looks up the type and calculates its kind

3. **`:i name`** - Shows information about a type or value
   - Implemented by `find_info`
   - For types: Shows the type definition
   - For values: Shows the type and documentation comments

Sources: [repl/src/repl.rs:38-52](), [repl/src/repl.rs:54-66](), [repl/src/repl.rs:68-106]()

## Integration with Rustyline

The REPL uses the Rustyline library to provide line editing capabilities similar to GNU Readline:

| Feature | Implementation | Description |
|---------|---------------|-------------|
| History | `save_history`, `load_history` | Saves and loads command history |
| Line editing | `readline` | Provides cursor movement, editing commands |
| Completion | `Completer::complete` | Offers code completion |
| Validation | `Completer::validate` | Validates multi-line inputs |
| Hints | `Completer::hint` | Shows hints based on history |
| Highlighting | `Completer::highlight` | Provides syntax highlighting |

The history is stored in the user's application data directory, managed through the `app_dirs` crate.

Sources: [repl/src/repl.rs:310-315](), [repl/src/repl.rs:346-361](), [repl/src/repl.rs:606-623]()

## Execution and Interruption

The REPL provides a mechanism for interrupting long-running evaluations using Ctrl+C:

1. `finish_or_interrupt` sets up two concurrent futures:
   - One executes the provided action
   - The other waits for Ctrl+C to be pressed
   
2. When Ctrl+C is detected, it calls `thread.interrupt()` to stop execution

This ensures that the REPL remains responsive even when executing code that might run for a long time.

Sources: [repl/src/repl.rs:571-604]()

## CLI Interface

The REPL can be started from the command line interface with various options:

| Option | Description |
|--------|-------------|
| `-i`, `--interactive` | Starts the REPL |
| `--color` | Controls colorization (auto, always, always-ansi, never) |
| `-p`, `--prompt` | Sets the REPL prompt (default: "> ") |
| `--debug` | Sets debug level for value printing (none, low, high) |
| `--no-std` | Disables loading the standard library |

Sources: [repl/src/main.rs:118-165](), [repl/src/main.rs:239-294]()

## Summary

The Gluon REPL provides a feature-rich interactive environment for working with the language. It combines:

1. A polished line-editing experience through Rustyline integration
2. Deep integration with the Gluon compiler and VM
3. Support for exploring types and documentation
4. Code completion and syntax validation
5. Pattern matching capabilities for binding values
6. Command history management

This makes it a valuable tool for learning Gluon, testing ideas, and exploring the language interactively.

---

# Page: Code Completion

# Code Completion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [completion/src/lib.rs](completion/src/lib.rs)
- [completion/tests/completion.rs](completion/tests/completion.rs)
- [completion/tests/suggest.rs](completion/tests/suggest.rs)
- [completion/tests/support/mod.rs](completion/tests/support/mod.rs)

</details>



This document describes the code completion system in Gluon, which provides intelligent suggestions for identifiers, type names, record fields, and module imports based on the context at the cursor position. The system integrates with the Gluon REPL and can be used by editor plugins to provide code completion features.

For information about error reporting in the language, see [Error Reporting](#6.3). For REPL implementation details, see [REPL](#6.1).

## 1. Overview

The code completion system in Gluon analyzes the parsed and typechecked AST to determine what's at the current cursor position, and then generates appropriate suggestions based on the context and what's in scope. The system supports completion for:

- Local variables and functions
- Record fields
- Type names and constructors
- Pattern matching
- Module imports

```mermaid
flowchart TB
    subgraph "completion"
        FindPosition["FindVisitor
        Locates AST node at cursor"]
        SuggestGeneration["Suggestion
        Generates completion options"]
        TypeExtraction["TypeAt/IdentAt
        Extracts type information"]
    end

    subgraph "External Components"
        Parser["Parser
        (parser/src/lib.rs)"]
        TypeChecker["Type Checker
        (check/src/typecheck.rs)"]
        REPL["REPL
        (repl/src/repl.rs)"]
        Editors["Editor Plugins"]
    end

    Source[/"Source Code"/] --> Parser
    Parser --> TypeChecker
    TypeChecker --> CompletionSystem

    subgraph "CompletionSystem"
        FindPosition
        SuggestGeneration
        TypeExtraction
    end

    REPL --> CompletionSystem
    Editors --> CompletionSystem
    CompletionSystem --> Suggestions[/"Completion Suggestions"/]
```

Sources: [completion/src/lib.rs:31-101](). Provides the core structures used in completion.

## 2. Core Components

The code completion system consists of several key components that work together to provide intelligent suggestions.

### 2.1 Finding Positions

The position finding component determines what expression, pattern, identifier, or type is at the current cursor position. It uses a visitor pattern to traverse the AST and find the most specific node that contains the cursor.

```mermaid
classDiagram
    class Found {
        +match_: Option~Match~
        +near_matches: Vec~Match~
        +enclosing_matches: Vec~Match~
        +enclosing_match()
    }

    class Match {
        <<enum>>
        +Expr
        +Pattern
        +Ident
        +Type
        +span()
    }

    class FindVisitor {
        -pos: BytePos
        -found: MatchState
        -enclosing_matches: Vec~Match~
        -near_matches: Vec~Match~
        -source_span: Span
        +visit_expr()
        +visit_pattern()
        +visit_ast_type()
    }

    class MatchState {
        <<enum>>
        +NotFound
        +Empty
        +Found
    }

    FindVisitor --> MatchState
    FindVisitor --> Match
    Found --> Match
```

Sources: [completion/src/lib.rs:31-43](), [completion/src/lib.rs:44-60](), [completion/src/lib.rs:212-229](), [completion/src/lib.rs:221-775]()

The `FindVisitor` traverses the AST and determines what is at the given position. It maintains:
- The current position being searched for
- A collection of expressions/patterns enclosing that position
- Matches near the position that may be relevant for suggestions

### 2.2 Type Extraction

Once a position is found, the system can extract type information from that position, which is used to generate appropriate suggestions and to provide type information to the user.

```mermaid
classDiagram
    class TypeAt {
        +env: TypeEnv
        +extract()
        +match_extract()
    }

    class IdentAt {
        +extract()
        +match_extract()
    }

    class SpanAt {
        +extract()
        +match_extract()
    }

    class Extract {
        <<interface>>
        +extract()
        +match_extract()
    }

    Extract <|.. TypeAt
    Extract <|.. IdentAt
    Extract <|.. SpanAt
```

Sources: [completion/src/lib.rs:794-875]()

The extraction system uses the `Extract` trait to extract different types of information from what was found at the cursor position:
- `TypeAt`: Extracts the type or kind of the expression/pattern/identifier
- `IdentAt`: Extracts the identifier at the position
- `SpanAt`: Extracts the source location span

### 2.3 Suggestion Generation

The suggestion component generates completion suggestions based on what was found at the cursor position and what's in scope.

```mermaid
classDiagram
    class Suggestion {
        +name: String
        +typ: Either~ArcKind, ArcType~
    }

    class Suggest {
        -env: TypeEnv
        -stack: ScopedMap
        -type_stack: ScopedMap
        -patterns: ScopedMap
        +new()
    }

    class SuggestionQuery {
        +paths: Vec~PathBuf~
        +modules: Vec~String~
        +prefix_filter: bool
        +span: Option~Span~
        +suggest()
    }

    SuggestionQuery --> Suggestion : generates
    SuggestionQuery --> Suggest : uses
```

Sources: [completion/src/lib.rs:103-210](), [completion/src/lib.rs:1183-1211]()

The `Suggest` struct maintains state during suggestion generation:
- `env`: The type environment for type lookups
- `stack`: Variables in scope
- `type_stack`: Type variables in scope
- `patterns`: Pattern variables in scope

The `SuggestionQuery` configures how suggestions are generated:
- `paths`: Filesystem paths to search for modules
- `modules`: Known modules
- `prefix_filter`: Whether to filter suggestions by prefix
- `span`: Optional span to limit suggestions

## 3. Completion Process

The completion process involves finding what's at the cursor position, analyzing the context, and generating appropriate suggestions.

```mermaid
sequenceDiagram
    participant User
    participant REPL/Editor
    participant Parser
    participant TypeChecker
    participant FindVisitor
    participant SuggestionGenerator

    User->>REPL/Editor: Request completion at position
    REPL/Editor->>Parser: Parse code
    Parser->>TypeChecker: Typecheck AST
    TypeChecker->>FindVisitor: Find node at position
    FindVisitor->>FindVisitor: Traverse AST
    FindVisitor->>SuggestionGenerator: Return found node
    SuggestionGenerator->>SuggestionGenerator: Analyze context
    SuggestionGenerator->>SuggestionGenerator: Generate suggestions
    SuggestionGenerator->>REPL/Editor: Return suggestions
    REPL/Editor->>User: Display suggestions
```

Sources: [completion/src/lib.rs:759-792](), [completion/src/lib.rs:905-929](), [completion/src/lib.rs:1183-1299]()

### 3.1 Position Finding

The position finding process uses the `FindVisitor` to traverse the AST and find the node at the cursor position:

1. Start with the root expression
2. Traverse expressions, patterns, and types recursively
3. For each node, check if it contains the cursor position
4. Keep track of enclosing nodes and near matches
5. Return what was found at the position

```mermaid
flowchart TD
    Start["Start with root expression"] --> Traverse["Traverse AST"]
    Traverse --> CheckContains["Check if node contains cursor"]
    CheckContains -- "Yes" --> UpdateEnclosing["Add to enclosing matches"]
    CheckContains -- "No" --> UpdateNear["Add to near matches"]
    UpdateEnclosing --> CheckExact["Check if cursor is exactly at node"]
    CheckExact -- "Yes" --> SetFound["Set as found match"]
    CheckExact -- "No" --> ContinueTraversal["Continue traversal"]
    UpdateNear --> ContinueTraversal
    ContinueTraversal --> End["Return found node"]
```

Sources: [completion/src/lib.rs:494-709]()

The `FindVisitor` handles various AST node types differently:
- For expressions, it checks if the cursor is inside and recursively visits subexpressions
- For patterns, it checks pattern components and variables
- For types, it checks type names and parameters
- For record fields, it handles field access and field names

### 3.2 Suggestion Generation

Based on what was found at the cursor position, the system generates appropriate suggestions:

```mermaid
flowchart TD
    Start["Start with found node"] --> CheckContext["Check context"]
    CheckContext -- "In record access" --> SuggestFields["Suggest record fields"]
    CheckContext -- "In record pattern" --> SuggestPatternFields["Suggest pattern fields"]
    CheckContext -- "In expression" --> SuggestVariables["Suggest variables in scope"]
    CheckContext -- "In type annotation" --> SuggestTypes["Suggest type names"]
    CheckContext -- "In module import" --> SuggestModules["Suggest module names"]
    SuggestFields --> FilterByPrefix["Filter by prefix if enabled"]
    SuggestPatternFields --> FilterByPrefix
    SuggestVariables --> FilterByPrefix
    SuggestTypes --> FilterByPrefix
    SuggestModules --> FilterByPrefix
    FilterByPrefix --> ReturnSuggestions["Return suggestions"]
```

Sources: [completion/src/lib.rs:1222-1457]()

The suggestion generation applies different strategies based on the context:
- In record access (`record.`), it suggests fields of the record type
- In patterns (`let { ... }`), it suggests field names from the matched type
- In expressions, it suggests variables in scope
- In type annotations, it suggests type names
- In module imports, it suggests module names

## 4. Integration with REPL and Editors

The completion system is designed to integrate with the Gluon REPL and external editors through a simple API.

### 4.1 API Functions

The main public API functions for code completion are:

| Function | Description |
|----------|-------------|
| `find` | Find the type of what's at a position |
| `symbol` | Find the symbol at a position |
| `find_all_symbols` | Find all occurrences of the symbol at a position |
| `all_symbols` | Get all symbols in an expression |
| `suggest` | Generate completion suggestions at a position |
| `completion` | Generic function to extract information at a position |

Sources: [completion/src/lib.rs:905-983](), [completion/src/lib.rs:1012-1183]()

### 4.2 Use with REPL

The REPL uses the completion system to provide tab completion for:
- Variables
- Function names
- Record fields
- Type names
- Module imports

The REPL can use both the `suggest` function to provide completion suggestions and the `find` function to display type information.

### 4.3 Editor Integration

Editor plugins can use the completion API to provide features like:
- Code completion
- Type hover information
- Jump to definition
- Find all references

## 5. Special Completion Features

The Gluon completion system provides several advanced features for a better coding experience.

### 5.1 Record Field Completion

When the cursor is after a record expression and a dot, the system suggests fields of that record type.

```mermaid
flowchart TD
    Start["Detect cursor after '.'"] --> FindRecord["Find record expression"]
    FindRecord --> GetRecordType["Get record type"]
    GetRecordType --> GetFields["Extract field names and types"]
    GetFields --> CreateSuggestions["Create field suggestions"]
```

Sources: [completion/src/lib.rs:1222-1256](), [completion/tests/suggest.rs:177-196]()

### 5.2 Pattern Matching Completion

When defining pattern matching, the system suggests constructors for the matched type.

```mermaid
flowchart TD
    Start["Detect cursor in pattern"] --> FindMatchedType["Find type being matched"]
    FindMatchedType --> IsVariant["Is it a variant type?"]
    IsVariant -- "Yes" --> GetConstructors["Get variant constructors"]
    IsVariant -- "No" --> NoSuggestions["No constructor suggestions"]
    GetConstructors --> CreateSuggestions["Create constructor suggestions"]
```

Sources: [completion/src/lib.rs:150-209](), [completion/tests/suggest.rs:307-319]()

### 5.3 Module Import Completion

When the cursor is in an import statement, the system suggests available modules.

```mermaid
flowchart TD
    Start["Detect cursor in import"] --> GetPrefix["Get import prefix"]
    GetPrefix --> SearchModules["Search module paths"]
    SearchModules --> CreateSuggestions["Create module suggestions"]
```

Sources: [completion/src/lib.rs:1296-1457](), [completion/tests/suggest.rs:402-479]()

## 6. Technical Implementation Details

### 6.1 AST Traversal Strategy

The `FindVisitor` uses a specialized AST traversal strategy to find the most specific node at the cursor position:

1. It first checks if the current node contains the cursor
2. If it does, it adds it to the enclosing matches
3. It then visits child nodes, prioritizing the most specific ones
4. If a child node contains the cursor, it recursively visits it
5. Otherwise, it adds it to the near matches

This strategy ensures that the most specific node is found, while also keeping track of context for better suggestions.

Sources: [completion/src/lib.rs:232-395]()

### 6.2 Type Information Extraction

The `Extract` trait provides a flexible way to extract different types of information from what was found at the cursor position. It has implementations for:

- `TypeAt`: Extracts the type or kind
- `IdentAt`: Extracts the identifier
- `SpanAt`: Extracts the span

This allows the system to handle different types of completion requests (e.g., get the type at a position, find all references to a symbol) through a unified interface.

Sources: [completion/src/lib.rs:794-902]()

### 6.3 Performance Considerations

The completion system is designed to be fast enough for interactive use:

1. It works on an already typechecked AST to avoid recomputation
2. The `FindVisitor` uses efficient traversal strategies to find nodes quickly
3. The suggestion generation is lazy and only computes what's needed

This allows the system to provide responsive completion suggestions even in larger codebases.

## 7. Conclusion

The Gluon code completion system provides intelligent suggestions based on context and type information. It's designed to integrate with the REPL and editor plugins to provide a better development experience.

The system is extensible and can be enhanced to support more advanced features like:
- Completion for imported modules
- More advanced filtering of suggestions
- Better ranking of suggestions based on context

For more information on developing with Gluon, see the other sections of this documentation, particularly [REPL](#6.1) for interactive development and [Error Reporting](#6.3) for understanding error messages.

Sources: [completion/src/lib.rs:1012-1183]()

---

# Page: Error Reporting

# Error Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/src/error.rs](base/src/error.rs)
- [base/src/pos.rs](base/src/pos.rs)
- [base/src/source.rs](base/src/source.rs)

</details>



This page documents the error reporting system in Gluon, detailing how errors are represented, propagated, and displayed to users. The error reporting system provides contextual information about where errors occur in source code and offers helpful messages to guide users in fixing issues.

## Core Error Types

Gluon's error system is built around several key types that handle different aspects of error representation and reporting.

### Error Type Hierarchy

```mermaid
classDiagram
    class "Errors<T>" {
        -errors: Vec<T>
        +new()
        +push(T)
        +has_errors(): bool
        +len(): usize
    }
    
    class "InFile<E>" {
        -source: CodeMap
        -error: Errors<Spanned<E, BytePos>>
        +new(CodeMap, Errors)
        +emit(writer)
        +emit_string()
    }
    
    class "Help<E, H>" {
        +error: E
        +help: Option<H>
    }
    
    class "Spanned<T, Pos>" {
        +span: Span<Pos>
        +value: T
    }
    
    class "Span<I>" {
        +start: I
        +end: I
        +new(I, I)
        +contains(Span): bool
        +containment(I): Ordering
    }
    
    class "AsDiagnostic" {
        <<interface>>
        +as_diagnostic(CodeMap): Diagnostic
    }
    
    class "Salvage<T, E>" {
        +value: Option<T>
        +error: E
    }
    
    "InFile<E>" --> "Errors<T>" : contains
    "Errors<T>" --> "Spanned<T, Pos>" : contains
    "Spanned<T, Pos>" --> "Span<I>" : contains
    "Help<E, H>" --> "AsDiagnostic" : implements
    "InFile<E>" --> "AsDiagnostic" : implements
    "Spanned<T, Pos>" --> "AsDiagnostic" : implements
```

Sources: [base/src/error.rs:15-436](), [base/src/pos.rs:14-424]()

### Key Error Types

1. **`Errors<T>`**: A container for multiple errors of the same type.
   - Allows collecting multiple errors during a compilation phase
   - Implements iteration and collection traits for easy processing

2. **`InFile<E>`**: Associates errors with their source file context.
   - Links errors to source code locations via `CodeMap`
   - Provides error display capabilities with source code context

3. **`Help<E, H>`**: Attaches helpful suggestions to errors.
   - Wraps an error with an optional help message
   - Improves user experience by providing guidance on fixing issues

4. **`Spanned<T, Pos>`**: Associates values with source code spans.
   - Links a value (often an error) with its location in source code
   - Used throughout the compiler to track where syntax elements occur

5. **`Salvage<T, E>`**: Represents a partial result with an error.
   - Allows recovering usable information even when errors occur
   - Useful for continuing compilation after non-fatal errors

Sources: [base/src/error.rs:22-430]()

## Error Location Tracking

Gluon's error system uses precise location tracking to help users understand where errors occur in their code.

### Location Representation

```mermaid
classDiagram
    class "Location" {
        +line: Line
        +column: Column
        +absolute: BytePos
    }
    
    class "Span<BytePos>" {
        +start: BytePos
        +end: BytePos
        +contains(Span): bool
        +contains_pos(BytePos): bool
    }
    
    class "BytePos" {
        +from(u32): BytePos
        +to_usize(): usize
    }
    
    class "Line" {
        +number(): usize
    }
    
    class "Column" {
        +number(): usize
    }
    
    "Location" --> "Line" : has
    "Location" --> "Column" : has
    "Location" --> "BytePos" : has
    "Span<BytePos>" --> "BytePos" : contains
```

Sources: [base/src/pos.rs:15-43](), [base/src/pos.rs:52-314]()

The error location system uses:

- **`BytePos`**: An index representing a position in a source file
- **`Location`**: A human-readable position with line, column, and absolute position
- **`Span<BytePos>`**: A region of code between two positions
- **`HasSpan`**: A trait for types that can provide their source span

These types allow errors to be precisely located in source code, enabling the error reporting system to highlight the exact code causing problems.

Sources: [base/src/pos.rs:15-426]()

## Source Code Management

The error reporting system relies on source code management to associate errors with their location in files.

### Source Code Handling

```mermaid
classDiagram
    class "CodeMap" {
        -files: Vec<Arc<FileMap>>
        +add_filemap(name, source): Arc<FileMap>
        +get(FileId): Option<Arc<FileMap>>
        +update(BytePos, String): Option<Arc<FileMap>>
    }
    
    class "FileMap" {
        -file: SimpleFile
        -span_start: FileId
        +new(name, source)
        +span(): Span<BytePos>
        +source(): &str
    }
    
    class "Source" {
        <<interface>>
        +location(BytePos): Option<Location>
        +span(): Span<BytePos>
        +src(): &str
        +src_slice(Span<BytePos>): &str
    }
    
    class "Files<'a>" {
        <<interface>>
        +name(FileId): Result<String>
        +source(FileId): Result<&str>
        +line_index(FileId, usize): Result<usize>
        +line_range(FileId, usize): Result<Range<usize>>
    }
    
    "CodeMap" --> "FileMap" : contains
    "FileMap" ..|> "Source" : implements
    "CodeMap" ..|> "Files<'a>" : implements
    "FileMap" ..|> "Files<'a>" : implements
```

Sources: [base/src/source.rs:15-223]()

The source code management system includes:

- **`FileMap`**: Represents a single source file with its content and span information
- **`CodeMap`**: A collection of source files with methods to add, update, and query files
- **`Source`**: A trait that provides methods for working with source code locations
- Integration with the `codespan-reporting` library for error visualization

The `CodeMap` is used throughout the compiler to track source files and provide location information for errors.

Sources: [base/src/source.rs:15-223]()

## Error Reporting Flow

The following diagram illustrates how errors flow through the Gluon system:

```mermaid
flowchart TB
    subgraph "Error Creation"
        ErrorDetection["Error Detection in Compiler Phase"]
        SpanAttachment["Attach Span Information"]
        ErrorCreation["Create Typed Error"]
    end
    
    subgraph "Error Collection"
        ErrorsContainer["Collect in Errors Container"]
        InFileWrapper["Wrap with InFile"]
        HelpAttachment["Attach Help Messages"]
    end
    
    subgraph "Error Display"
        AsDiagnosticConversion["Convert to Diagnostic"]
        CodespanReporting["Format with codespan-reporting"]
        DisplayToUser["Display to User"]
    end
    
    ErrorDetection --> SpanAttachment
    SpanAttachment --> ErrorCreation
    ErrorCreation --> ErrorsContainer
    ErrorsContainer --> InFileWrapper
    ErrorCreation --> HelpAttachment
    HelpAttachment --> ErrorsContainer
    InFileWrapper --> AsDiagnosticConversion
    AsDiagnosticConversion --> CodespanReporting
    CodespanReporting --> DisplayToUser
```

Sources: [base/src/error.rs:164-287](), [base/src/error.rs:316-375]()

The error reporting process typically follows these steps:

1. An error is detected during a compiler phase (parsing, type checking, etc.)
2. Span information is attached to indicate where the error occurred
3. The error is wrapped in appropriate error types (`Errors<T>`, `InFile<E>`, etc.)
4. Optional help messages may be attached using `Help<E, H>`
5. For display, errors are converted to diagnostics via the `AsDiagnostic` trait
6. The codespan-reporting library renders errors with source code context
7. Errors are displayed to the user through appropriate channels (console, IDE, etc.)

The `AsDiagnostic` trait is central to the display process, as it converts Gluon's error types to the format expected by the codespan-reporting library.

Sources: [base/src/error.rs:316-375]()

## Error Display

Gluon uses the codespan-reporting library to display errors with context to users.

### Display Components

The error display includes:

1. **Error Message**: A description of what went wrong
2. **Source Location**: File, line, and column where the error occurred
3. **Code Snippet**: The relevant source code with highlighting
4. **Help Message**: Optional guidance on how to fix the issue

The `InFile<E>` type provides methods for error display:

- **`emit`**: Outputs the error to a terminal with syntax highlighting
- **`emit_string`**: Returns the error formatted as a string

Example:

```
error: undefined variable `x`
  --> example.glu:5:10
   |
 5 |     let y = x + 1
   |             ^ not found in this scope
   |
help: perhaps you meant to declare `x` first?
```

Sources: [base/src/error.rs:232-267]()

## Integration with Other Systems

The error reporting system integrates with other parts of the Gluon compiler:

1. **Parser**: Attaches spans to AST nodes and reports syntax errors
2. **Type Checker**: Reports type errors with contextual information
3. **VM**: Reports runtime errors with location information
4. **REPL**: Displays errors in an interactive environment
5. **Code Completion**: Uses error information to provide better suggestions

For more information about how errors are generated in specific phases:
- For parser errors, see [Parser and AST](#2.1)
- For type errors, see [Type Checking](#3.2)
- For VM errors, see [VM Core](#4.1)

Sources: [base/src/error.rs:15-436](), [base/src/pos.rs:15-426](), [base/src/source.rs:15-223]()

## Implementing Custom Errors

To implement custom errors that work well with Gluon's error reporting system:

1. Define an error type that represents the specific error condition
2. Implement the `AsDiagnostic` trait for your error type to enable proper display
3. Use the `Spanned<T, BytePos>` type to associate your error with source locations
4. Optionally wrap your error in `Help<E, H>` to provide suggestions

```rust
impl AsDiagnostic for MyError {
    fn as_diagnostic(&self, map: &codespan::CodeMap) -> Diagnostic<FileId> {
        Diagnostic::error()
            .with_message(self.message.clone())
            .with_labels(vec![
                Label::primary(self.span.start(), self.span.to_range(map).unwrap())
                    .with_message("error occurred here")
            ])
    }
}
```

Sources: [base/src/error.rs:316-375]()

## Conclusion

Gluon's error reporting system provides a robust framework for detecting, propagating, and displaying errors to users. By combining precise location tracking with helpful error messages, it helps users understand and fix issues in their code. The integration with the codespan-reporting library ensures that errors are displayed with appropriate context and styling.

The error system is designed to be extensible, allowing different compiler phases to define their own error types while maintaining a consistent reporting format. This approach helps maintain a good developer experience even when errors occur.

---

# Page: Standard Library

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lisp/lisp.glu](examples/lisp/lisp.glu)
- [examples/lisp/parser.glu](examples/lisp/parser.glu)
- [repl/src/repl.glu](repl/src/repl.glu)
- [std/parser.glu](std/parser.glu)
- [std/prelude.glu](std/prelude.glu)
- [tests/pass/lisp.glu](tests/pass/lisp.glu)
- [tests/pass/parser.glu](tests/pass/parser.glu)

</details>



The Gluon Standard Library provides the core functionality necessary for writing Gluon programs. It includes essential types, typeclasses, functions, and utilities that form the foundation of the language. The standard library supports Gluon's focus on being an embeddable, statically-typed, functionally-oriented programming language.

For information about the prelude specifically, see [Prelude](#7.1).

## Overview

The standard library is structured into modules addressing different aspects of functionality needed for typical programming tasks. The central component is the prelude, which automatically imports core functionality into every Gluon program.

### Standard Library Structure

```mermaid
graph TB
    Prelude["Prelude (prelude.glu)"] --> CoreTypes["Core Types"]
    Prelude --> Typeclasses["Typeclasses"]
    Prelude --> CoreFunctions["Core Functions"]
    Prelude --> Operators["Operators"]
    
    CoreTypes --> Option["Option"]
    CoreTypes --> Bool["Bool"]
    CoreTypes --> Array["Array"]
    CoreTypes --> IO["IO"]
    
    Typeclasses --> Functor["Functor"]
    Typeclasses --> Applicative["Applicative"]
    Typeclasses --> Alternative["Alternative"]
    Typeclasses --> Monad["Monad"]
    Typeclasses --> Semigroup["Semigroup"]
    Typeclasses --> Monoid["Monoid"]
    Typeclasses --> Group["Group"]
    Typeclasses --> Eq["Eq"]
    Typeclasses --> Ord["Ord"]
    Typeclasses --> Show["Show"]
    Typeclasses --> Num["Num"]
    Typeclasses --> Category["Category"]
    
    Utilities["Utility Libraries"] --> Parser["Parser Combinators"]
    Utilities --> EffectSystem["Effect System"]
    
    EffectSystem --> IOEffect["IO Effect"]
    EffectSystem --> StateEffect["State Effect"]
    EffectSystem --> ErrorEffect["Error Effect"]
    EffectSystem --> ReaderEffect["Reader Effect"]
```

Sources: [std/prelude.glu:1-82](), [repl/src/repl.glu:1-25]()

## Prelude

The prelude (`std/prelude.glu`) is implicitly imported into every Gluon file, unless explicitly disabled with the `//@NO-IMPLICIT-PRELUDE` comment. It brings essential functionality into scope without requiring explicit imports.

### Prelude Components

The prelude imports and re-exports:

| Category | Components |
|----------|------------|
| **Types** | `IO`, `Ordering`, `Option`, `Bool`, `Array` |
| **Typeclasses** | `Semigroup`, `Monoid`, `Group`, `Eq`, `Ord`, `Category`, `Functor`, `Applicative`, `Alternative`, `Monad`, `Num`, `Show` |
| **Functions** | `append`, `empty`, `id`, `compose`, `negate`, `show`, `not`, `error`, `flat_map` |
| **Operators** | `(<>)`, `(==)`, `(/=)`, `(<)`, `(<=)`, `(>=)`, `(>)`, `(+)`, `(-)`, `(*)`, `(/)`, `(++)`, `(<\|)` |

Sources: [std/prelude.glu:4-82]()

## Core Typeclasses

Gluon follows a typeclass-based approach similar to Haskell. The standard library provides implementations of common typeclasses.

### Typeclass Hierarchy

```mermaid
graph TD
    Functor --> Applicative
    Applicative --> Monad
    Applicative --> Alternative
    
    Semigroup --> Monoid
    Monoid --> Group
    
    Eq --> Ord
    
    Category["Category (id, compose)"]
    Num["Num (+, -, *, /)"]
    Show["Show (show)"]
    Foldable["Foldable"]
```

Sources: [std/prelude.glu:4-20]()

## Parser Combinator Library

The parser combinator library (`std/parser.glu`) is a significant component of the standard library. It provides a composable way to create parsers for various syntax structures.

### Key Types

```
type OffsetString = { start : Int, end : Int, buffer : String }
type Position = Int
type Error = { position : Position, message : String }
type ParseResult a = Result Error { value : a, buffer : OffsetString }
type Parser a = OffsetString -> ParseResult a
```

### Parser Components and Flow

```mermaid
flowchart TB
    Input["Input String"] --> Parser["Parser a"]
    Parser --> ParseResult["ParseResult a"]
    ParseResult --> Success["Success: {value: a, buffer: OffsetString}"]
    ParseResult --> Failure["Failure: {position: Int, message: String}"]
    
    subgraph Combinators["Parser Combinators"]
        Any["any: Parser Char"]
        Satisfy["satisfy: (Char -> Bool) -> Parser Char"]
        Token["token: Char -> Parser Char"]
        Many["many: Parser a -> Parser (List a)"]
        Many1["many1: Parser a -> Parser (List a)"]
        Between["between: Parser a -> Parser b -> Parser c -> Parser c"]
        SepBy["sep_by: Parser a -> Parser b -> Parser (List a)"]
    end
    
    subgraph Instances["Typeclass Instances"]
        FunctorParser["Functor Parser"]
        ApplicativeParser["Applicative Parser"]
        AlternativeParser["Alternative Parser"]
        MonadParser["Monad Parser"]
    end
```

The parser library provides a rich set of combinators for building complex parsers:

| Combinator | Purpose |
|------------|---------|
| `any` | Parses any character |
| `satisfy` | Creates a parser that succeeds if a predicate is true |
| `token` | Parses a specific character |
| `many` | Parses zero or more occurrences |
| `many1` | Parses one or more occurrences |
| `between` | Parses something between two delimiters |
| `sep_by` | Parses elements separated by a delimiter |
| `recognize` | Returns the parsed string rather than the parsed value |
| `spaces` | Skips whitespace |
| `(<?>)` | Provides custom error messages |

Sources: [std/parser.glu:1-312]()

### Parser Usage Example

The parser library is used to implement parsers for various syntax structures, including a Lisp parser in the examples:

```
// Creating a simple parser for a Lisp atom
let atom : Parser Expr =
    let symbol = one_of "!#$%&|*+-/:<=>?@^_~"
    let alpha = satisfy char.is_alphabetic
    let alpha_num = satisfy char.is_alphanumeric
    map (\x -> Atom x) (recognize ((alpha <|> symbol) *> skip_many (alpha_num <|> symbol)))
```

Sources: [examples/lisp/parser.glu:35-39](), [tests/pass/lisp.glu:11-34](), [tests/pass/parser.glu:6-12]()

## Effect System

The effect system provides a way to handle side effects in a pure functional manner. It's built around the `Eff` type and various effect handlers.

### Core Effect Components

```mermaid
graph TD
    Eff["Eff effects a"] --> EffectTypes["Effect Types"]
    Eff --> Handlers["Effect Handlers"]
    
    EffectTypes --> IO["IO"]
    EffectTypes --> State["State s"]
    EffectTypes --> Reader["Reader r"]
    EffectTypes --> Error["Error e"]
    EffectTypes --> Lift["Lift m"]
    EffectTypes --> Reference["Reference"]
    
    Handlers --> RunPure["run_pure"]
    Handlers --> RunState["run_state/eval_state"]
    Handlers --> RunError["run_error"]
    Handlers --> RunReader["run_reader"]
    Handlers --> RunLift["run_lift"]
```

The REPL provides a good example of using the effect system:

```
type ReplEffect r a = [| reader : Reader Repl, state : State Settings, lift : Lift IO | r |] a
```

This represents a computation that can:
- Read from a `Repl` environment
- Modify `Settings` state
- Perform IO operations

Sources: [repl/src/repl.glu:26-27](), [repl/src/repl.glu:232-263]()

## Standard Library Usage

To use modules from the standard library beyond what's in the prelude, you import them using the `import!` syntax:

```
let { Parser, parse } = import! std.parser
let list @ { List, ? } = import! std.list
let string = import! std.string
```

This pattern is seen throughout the REPL and example code.

Sources: [repl/src/repl.glu:1-24](), [examples/lisp/lisp.glu:1-16]()

## Practical Example: Lisp Interpreter

The Lisp interpreter example demonstrates how to use various standard library components to build a non-trivial application:

```mermaid
flowchart TB
    Input["Lisp Source"] --> Parser["Parser (std.parser)"]
    Parser --> AST["Lisp AST (Expr)"]
    AST --> Eval["Evaluator (Effect System)"]
    Eval --> Result["Evaluation Result"]
    
    subgraph StandardLibraryComponents["Standard Library Components Used"]
        ParserLib["Parser Library"]
        EffectLib["Effect System"]
        StringLib["String Functions"]
        ListLib["List Functions"]
        TypeclassLib["Typeclasses"]
    end
```

The example makes extensive use of:
- Parser combinators to parse Lisp syntax
- Effect system to handle state and errors
- Common typeclasses like `Functor`, `Applicative`, and `Monad`
- Data structures like `List` and `Map`

Sources: [examples/lisp/lisp.glu:1-221](), [tests/pass/lisp.glu:1-66]()

## Summary

The Gluon Standard Library provides a comprehensive set of tools for functional programming:

1. **Core Types and Typeclasses** - Fundamental abstractions like `Functor`, `Monad`, etc.
2. **Parser Combinator Library** - Flexible parsing capabilities
3. **Effect System** - Clean handling of side effects
4. **Utility Functions** - Common operations on strings, arrays, lists, etc.

These components are designed to work together cohesively, enabling expressive and type-safe programming in Gluon.

Sources: [std/prelude.glu:1-82](), [std/parser.glu:1-312](), [repl/src/repl.glu:1-264]()

---

# Page: Prelude

# Prelude

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lisp/lisp.glu](examples/lisp/lisp.glu)
- [examples/lisp/parser.glu](examples/lisp/parser.glu)
- [repl/src/repl.glu](repl/src/repl.glu)
- [std/parser.glu](std/parser.glu)
- [std/prelude.glu](std/prelude.glu)
- [tests/pass/lisp.glu](tests/pass/lisp.glu)
- [tests/pass/parser.glu](tests/pass/parser.glu)

</details>



## Purpose and Scope

The Prelude in Gluon is a module that provides a collection of core types, typeclasses, functions, and operators that are implicitly re-exported in every Gluon file. It serves as the foundation for basic programming constructs in the language, similar to Haskell's Prelude.

This document covers the contents of the Prelude, how it's imported and used, and its role in Gluon programming. For information about other standard library modules, see [Standard Library](#7).

Sources: [std/prelude.glu:1-3]()

## Structure and Composition

The Prelude is composed of imports from various standard library modules, gathering essential functionality from across the standard library into a single namespace.

```mermaid
flowchart TD
    Prelude["std.prelude"]
    IO["std.io.prim (IO)"]
    Types["std.types (Option)"]
    Functor["std.functor (Functor)"]
    Applicative["std.applicative (Applicative, *>, wrap)"]
    Alternative["std.alternative (Alternative)"]
    Foldable["std.foldable (Foldable)"]
    Monad["std.monad (Monad, flat_map)"]
    Semigroup["std.semigroup (Semigroup, append, <>)"]
    Monoid["std.monoid (Monoid, empty)"]
    Group["std.group (Group)"]
    Cmp["std.cmp (Eq, Ord, Bool, Ordering, ==, /=, <, <=, >=, >)"]
    Show["std.show (Show, show)"]
    Category["std.category (Category, id, compose)"]
    Num["std.num (Num, +, -, *, /, negate)"]
    Bool["std.bool (Bool, not)"]
    Array["std.array (Array)"]
    String["std.string (++)"]
    Prim["std.prim (error)"]
    Function["std.function (<|)"]
    
    IO --> Prelude
    Types --> Prelude
    Functor --> Prelude
    Applicative --> Prelude
    Alternative --> Prelude
    Foldable --> Prelude
    Monad --> Prelude
    Semigroup --> Prelude
    Monoid --> Prelude
    Group --> Prelude
    Cmp --> Prelude
    Show --> Prelude
    Category --> Prelude
    Num --> Prelude
    Bool --> Prelude
    Array --> Prelude
    String --> Prelude
    Prim --> Prelude
    Function --> Prelude
```

Sources: [std/prelude.glu:4-24]()

## Core Components Re-exported

The Prelude re-exports the following core components:

### Types
- `IO`: Type for input/output operations
- `Option`: Optional value type (similar to Maybe in Haskell)
- `Bool`: Boolean type
- `Ordering`: Type for comparison results
- `Array`: Array data structure

### Typeclasses
- `Functor`: For mappable types
- `Applicative`: For applicative functors
- `Alternative`: For types with choice and failure
- `Monad`: For sequential computations
- `Semigroup`: For types with an associative binary operation
- `Monoid`: For types with an identity element and associative binary operation
- `Group`: For types with inverse elements
- `Eq`: For types that can be compared for equality
- `Ord`: For types with a total ordering
- `Show`: For types that can be converted to strings
- `Category`: For types that can be composed
- `Num`: For numeric types

### Functions and Operators
- `id`: Identity function
- `compose`: Function composition
- `show`: Convert values to strings
- `error`: Raise an error
- `empty`: Monoid identity element
- `append`, `<>`: Semigroup append operation
- `flat_map`: Monadic bind
- `<|`: Function application
- `not`: Boolean negation
- `++`: String concatenation
- Comparison operators: `==`, `/=`, `<`, `<=`, `>=`, `>`
- Arithmetic operators: `+`, `-`, `*`, `/`, `negate`

Sources: [std/prelude.glu:25-82]()

## Typeclass Hierarchy

The Prelude includes a rich hierarchy of typeclasses that form the foundation of functional programming in Gluon.

```mermaid
classDiagram
    class "Eq" {
        (==) : a -> a -> Bool
        (/=) : a -> a -> Bool
    }
    
    class "Ord" {
        (<) : a -> a -> Bool
        (<=) : a -> a -> Bool
        (>=) : a -> a -> Bool
        (>) : a -> a -> Bool
    }
    
    class "Functor" {
        map : (a -> b) -> f a -> f b
    }
    
    class "Applicative" {
        wrap : a -> f a
        apply : f (a -> b) -> f a -> f b
    }
    
    class "Monad" {
        flat_map : (a -> f b) -> f a -> f b
    }
    
    class "Alternative" {
        empty : f a
        or : f a -> f a -> f a
    }
    
    class "Semigroup" {
        append : a -> a -> a
        (<>) : a -> a -> a
    }
    
    class "Monoid" {
        empty : a
    }
    
    class "Group" {
        inverse : a -> a
    }
    
    class "Show" {
        show : a -> String
    }
    
    class "Category" {
        id : a -> a
        compose : (b -> c) -> (a -> b) -> (a -> c)
    }
    
    class "Num" {
        (+) : a -> a -> a
        (-) : a -> a -> a
        (*) : a -> a -> a
        (/) : a -> a -> a
        negate : a -> a
    }
    
    Eq <|-- Ord
    Functor <|-- Applicative
    Applicative <|-- Monad
    Applicative <|-- Alternative
    Semigroup <|-- Monoid
    Monoid <|-- Group
```

Sources: [std/prelude.glu:6-17]()

## Usage in Gluon Programs

### Implicit Import

By default, every Gluon file implicitly imports the Prelude module, making all of its re-exported components available without requiring explicit imports. This is why you can use functions like `show` or operators like `<>` without importing them first.

### Explicit Import

You can also explicitly import the Prelude if you want to give it a specific name:

```gluon
let prelude = import! std.prelude
```

This is commonly done in modules that need to refer to the Prelude by name, as seen in the REPL and Lisp example modules.

Sources: [examples/lisp/lisp.glu:1-2](), [repl/src/repl.glu:1](), [tests/pass/lisp.glu:1]()

### Disabling Implicit Prelude

If you want to disable the implicit import of the Prelude, you can use the `//@NO-IMPLICIT-PRELUDE` directive at the beginning of your file:

```gluon
//@NO-IMPLICIT-PRELUDE
// Your code here without Prelude
```

This is actually used in the Prelude module itself to prevent circular imports.

Sources: [std/prelude.glu:1]()

## Practical Examples

### Basic Usage

The most common way to use the Prelude is to simply rely on the implicit import and use its components directly:

```gluon
// The following uses Prelude components implicitly
let double x = x + x  // Uses (+) from Prelude's Num
let isZero x = x == 0  // Uses (==) from Prelude's Eq
let msg = "Value: " ++ show x  // Uses (++) and show from Prelude
```

### In Parser Library

The parser library in Gluon makes extensive use of the typeclasses and functions provided by the Prelude:

```gluon
// From the parser module
let { Functor, Applicative, Alternative, Monad } = prelude
```

The parser implementation then defines instances of these typeclasses for the `Parser` type, enabling functional programming patterns.

Sources: [std/parser.glu:4]()

### REPL Implementation

The REPL module uses various components from the Prelude for its implementation:

```gluon
let { (<>) } = import! std.prelude
```

Here, the REPL explicitly imports the append operator (`<>`) from the Prelude to use for combining maps.

Sources: [repl/src/repl.glu:24](), [repl/src/repl.glu:193-195]()

## Conclusion

The Prelude is a fundamental part of Gluon's standard library, providing essential types, typeclasses, functions, and operators that form the foundation of programming in the language. Understanding the Prelude is essential for effective Gluon programming, as it provides the basic building blocks for working with the language's functional programming paradigm.

---

# Page: Parser Combinator Library

# Parser Combinator Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lisp/lisp.glu](examples/lisp/lisp.glu)
- [examples/lisp/parser.glu](examples/lisp/parser.glu)
- [repl/src/repl.glu](repl/src/repl.glu)
- [std/parser.glu](std/parser.glu)
- [std/prelude.glu](std/prelude.glu)
- [tests/pass/lisp.glu](tests/pass/lisp.glu)
- [tests/pass/parser.glu](tests/pass/parser.glu)

</details>



## Overview

The Parser Combinator Library is a component of Gluon's standard library that provides tools for parsing text into structured values. It implements the parser combinator approach, which allows for building complex parsers by combining smaller, simpler parsers.

This library is used both internally within Gluon (such as in the REPL's command parsing) and is available to Gluon programs for implementing their own parsers. It offers a monadic interface that makes parser composition elegant and expressive.

Sources: [std/parser.glu:1-2]()

## Core Types and Concepts

The Parser Combinator Library is built around several key types:

```mermaid
classDiagram
    class "Parser a" {
        <<type>>
        OffsetString -> ParseResult a
    }
    class "OffsetString" {
        <<type>>
        +start: Int
        +end: Int
        +buffer: String
    }
    class "ParseResult a" {
        <<type>>
        Result Error { value: a, buffer: OffsetString }
    }
    class "Error" {
        <<type>>
        +position: Position
        +message: String
    }
    class "Position" {
        <<type>>
        Int
    }
    
    "Parser a" --> "ParseResult a" : returns
    "Parser a" --> "OffsetString" : consumes
    "ParseResult a" --> "Error" : may contain
    "ParseResult a" ..> "OffsetString" : contains on success
    "Error" --> "Position" : contains
```

- **Parser**: A function type that takes an `OffsetString` and returns a `ParseResult`
- **OffsetString**: Represents a string with start and end positions for efficient substring operations
- **ParseResult**: A result type that either contains a successful parse result or an error
- **Error**: Contains the position where the error occurred and an error message
- **Position**: An integer representing a position in the input string

Sources: [std/parser.glu:15-23]()

## Typeclass Instances

The Parser type implements several important typeclasses that enable functional composition of parsers:

```mermaid
flowchart TB
    subgraph "Parser Typeclasses"
        direction TB
        Functor["Functor
        map: (a -> b) -> Parser a -> Parser b"]
        Applicative["Applicative
        apply: Parser (a -> b) -> Parser a -> Parser b
        wrap: a -> Parser a"]
        Alternative["Alternative
        empty: Parser a
        or: Parser a -> Parser a -> Parser a"]
        Monad["Monad
        flat_map: (a -> Parser b) -> Parser a -> Parser b"]
    end
    
    Functor --> Applicative
    Applicative --> Alternative
    Applicative --> Monad
```

These typeclass instances allow parsers to be:
- **Mapped over** (Functor): Transform parser results
- **Applied** (Applicative): Combine parsers in sequence
- **Chosen between** (Alternative): Try one parser, then another if the first fails
- **Chained** (Monad): Create parsers that depend on previous results

Sources: [std/parser.glu:27-83]()

## Basic Parsers

The library provides several fundamental parsers that form the building blocks for more complex parsers:

| Parser | Description | Function Signature |
|--------|-------------|-------------------|
| `any` | Parses any single character | `Parser Char` |
| `satisfy` | Parses a character if it satisfies a predicate | `(Char -> Bool) -> Parser Char` |
| `satisfy_map` | Like satisfy but with mapping | `(Char -> Option a) -> Parser a` |
| `token` | Parses a specific character | `Char -> Parser Char` |
| `letter` | Parses a letter | `Parser Char` |
| `digit` | Parses a digit | `Parser Char` |
| `alpha_num` | Parses an alphanumeric character | `Parser Char` |
| `space` | Parses a space character | `Parser Char` |
| `tab` | Parses a tab character | `Parser Char` |
| `fail` | Always fails with the given message | `String -> Parser a` |

Sources: [std/parser.glu:114-155](), [std/parser.glu:124-124]()

## Parser Combinators

The library provides various combinators for building complex parsers from simpler ones:

```mermaid
flowchart LR
    subgraph "Basic Parsers"
        any["any"]
        token["token"]
        letter["letter"]
        digit["digit"]
    end
    
    subgraph "Combinators"
        many["many"]
        many1["many1"]
        between["between"]
        skipMany["skip_many"]
        skipMany1["skip_many1"]
        recognize["recognize"]
        oneOf["one_of"]
        sepBy["sep_by"]
        sepBy1["sep_by1"]
        chainl["chainl"]
        chainl1["chainl1"]
    end
    
    subgraph "Complex Parsers"
        word["word parser"]
        number["number parser"]
        expression["expression parser"]
        list["list parser"]
    end
    
    any --> many
    token --> between
    letter --> skipMany1 --> word
    digit --> many1 --> number
    
    many --> list
    between --> expression
    word --> expression
    number --> expression
```

Key combinators include:

- **many/many1**: Parse zero or more/one or more occurrences
- **between**: Parse something between two other parsers
- **skip_many/skip_many1**: Like many/many1 but discards the results
- **recognize**: Apply a parser and return the parsed string
- **one_of**: Parse one of a set of characters
- **sep_by/sep_by1**: Parse elements separated by a separator
- **chainl/chainl1**: Parse left-associative expressions with operators

Sources: [std/parser.glu:207-260]()

## String Handling Functions

The library provides several functions specifically for handling strings:

| Function | Description | Function Signature |
|----------|-------------|-------------------|
| `take` | Parse zero or more characters satisfying a predicate | `(Char -> Bool) -> Parser String` |
| `take1` | Parse one or more characters satisfying a predicate | `(Char -> Bool) -> Parser String` |
| `spaces` | Skip over whitespace characters | `Parser String` |
| `recognize` | Return the string parsed by another parser | `Parser a -> Parser String` |

Sources: [std/parser.glu:156-196](), [std/parser.glu:199-199]()

## Error Handling

The library provides mechanisms for error handling and customization:

```mermaid
flowchart TB
    Parse["parse function"] --> TryParser["Try parser"]
    TryParser -->|Success| OK["Return parsed value"]
    TryParser -->|Failure| HandleError["Format error message"]
    HandleError --> ReturnErr["Return error with position and message"]
    
    subgraph "Error Customization"
        OperatorQM["(<?>) operator"]
        Fail["fail function"]
    end
    
    OperatorQM -->|"Customize error message"| TryParser
    Fail -->|"Generate explicit error"| TryParser
```

The main error handling features are:
- The `(<?>)` operator for providing custom error messages
- The `fail` function for explicitly failing with a message
- Error reporting with position information

Sources: [std/parser.glu:104-111](), [std/parser.glu:124-124](), [std/parser.glu:264-267]()

## Parser Execution

The main entry point for using a parser is the `parse` function:

```
parse : Parser a -> String -> Result String a
```

This function takes a parser and a string to parse, returning either the parsed value or an error message.

Sources: [std/parser.glu:264-267]()

## Example: Building a Simple Parser

Here's an example from the REPL module showing how to build a command parser:

```mermaid
flowchart LR
    TokenColon["token ':'"]
    Word["word parser"]
    Spaces["spaces"]
    ArgParser["arg_parser"]
    Optional["<|> wrap \"\""]
    
    TokenColon --> Word
    Word --> Spaces
    Spaces --> ArgParser
    ArgParser --> Optional
    
    subgraph "cmd_parser"
        TokenColon
        Word
        Spaces
        ArgParser
        Optional
    end
    
    cmd_parser -->|"Used in"| do_command["do_command function"]
```

This parser:
1. Parses a colon
2. Parses a word (command name)
3. Optionally parses arguments
4. Returns a structure with command and arguments

Sources: [repl/src/repl.glu:202-220]()

## Example: Lisp Parser

A more complex example is the Lisp parser from the examples directory, which demonstrates how to build a recursive parser for a structured language:

```mermaid
flowchart TB
    subgraph "Lisp Parser Components"
        atom["atom
        Parses identifiers"]
        int_parser["int_parser
        Parses integers"]
        float_parser["float_parser
        Parses floating point numbers"]
        list["list
        Parses parenthesized lists"]
        expr["expr
        Combines all parsers"]
    end
    
    atom --> expr
    int_parser --> expr
    float_parser --> expr
    list --> expr
    expr -->|"recursive"| list
```

This example shows how to:
- Define mutually recursive parsers (using `lazy_parser`)
- Combine multiple parsers with the alternative operator
- Parse nested structures

Sources: [examples/lisp/parser.glu:35-65]()

## Integration with Gluon

The Parser Combinator Library is imported and used throughout the Gluon codebase:

- In the REPL for command parsing
- In the standard library for various parsing tasks
- In examples to demonstrate parsing techniques

It's designed to work well with Gluon's type system and functional style, making it a natural fit for parsing tasks in Gluon programs.

Sources: [repl/src/repl.glu:199-200](), [tests/pass/lisp.glu:9-11](), [examples/lisp/parser.glu:10-26]()

## Summary

The Parser Combinator Library provides a powerful, composable approach to parsing in Gluon. It offers:

1. A set of primitive parsers for basic parsing tasks
2. Combinators to build complex parsers from simple ones
3. Error handling and reporting mechanisms
4. Integration with Gluon's typeclass system

Developers can use this library to implement parsers for any text format, from simple command-line interfaces to complex programming languages.

Sources: [std/parser.glu:1-312]()

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [build.rs](build.rs)
- [check/tests/fail.rs](check/tests/fail.rs)
- [check/tests/pass.rs](check/tests/pass.rs)
- [check/tests/support/mod.rs](check/tests/support/mod.rs)
- [scripts/before_deploy.sh](scripts/before_deploy.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install_cross.sh](scripts/install_cross.sh)
- [scripts/install_mdbook.sh](scripts/install_mdbook.sh)
- [scripts/install_sccache.sh](scripts/install_sccache.sh)
- [tests/api.rs](tests/api.rs)
- [tests/io.rs](tests/io.rs)
- [tests/main.rs](tests/main.rs)
- [tests/parallel.rs](tests/parallel.rs)
- [tests/support/mod.rs](tests/support/mod.rs)
- [tests/tutorial.rs](tests/tutorial.rs)
- [tests/vm.rs](tests/vm.rs)

</details>



This document explains the testing framework and continuous integration setup used in the Gluon project. It covers how tests are organized, how to write and run tests, and how the CI pipeline is configured.

## Testing Framework Overview

Gluon uses a comprehensive testing approach that covers multiple aspects of the language implementation, from type checking to VM execution to standard library functionality.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        direction TB
        TypeChecking["Type Checking Tests"]
        VMTests["VM Execution Tests"]
        APITests["API Integration Tests"]
        IOTests["IO Tests"]
        DocTests["Documentation Tests"]
    end

    TypeChecking --> PassTests["Pass Tests\n(check/tests/pass.rs)"]
    TypeChecking --> FailTests["Fail Tests\n(check/tests/fail.rs)"]
    
    VMTests --> ExprTests["Expression Tests\n(tests/vm.rs)"]
    APITests --> APIIntegration["API Integration\n(tests/api.rs)"]
    IOTests --> IOOperations["IO Operations\n(tests/io.rs)"]
    IOTests --> ParallelExec["Parallel Execution\n(tests/parallel.rs)"]
    
    Runner["Test Runner\n(tests/main.rs)"] --> DocTests
    Runner --> VMTests
    Runner --> IOTests
```

Sources: [tests/main.rs:1-108](), [check/tests/pass.rs:1-30](), [check/tests/fail.rs:1-30](), [tests/vm.rs:1-30]()

## Test Categories

### Type Checking Tests

The type checking tests validate the static type system of Gluon. These tests ensure that the type checker properly validates well-typed programs and rejects ill-typed ones with appropriate error messages.

#### Pass Tests

Pass tests in `check/tests/pass.rs` verify that valid programs successfully type check and infer the expected types. These tests cover a wide range of language features like functions, records, variants, generics, and implicit parameters.

```rust
// Example of a pass test from check/tests/pass.rs
#[test]
fn function_type_new() {
    let text = r"
    \x -> x #Int+ 1
    ";
    let result = support::typecheck(text);
    assert_req!(result, Ok(Type::function(vec![typ("Int")], typ("Int"))));
}
```

Sources: [check/tests/pass.rs:43-51](), [check/tests/pass.rs:177-190]()

#### Fail Tests

Fail tests in `check/tests/fail.rs` ensure that programs with type errors are properly rejected with specific error messages. These tests verify the error reporting capabilities of the type checker.

```rust
// Example of a fail test from check/tests/fail.rs
#[test]
fn record_missing_field() {
    let _ = env_logger::try_init();
    let text = r"
    match { x = 1 } with
    | { x, y } -> 1
    ";
    let result = support::typecheck(text);
    assert_unify_err!(result, Other(MissingFields(..)));
}
```

Sources: [check/tests/fail.rs:20-29](), [check/tests/fail.rs:32-42]()

### VM Tests

VM tests in `tests/vm.rs` validate the runtime behavior of Gluon programs. These tests execute Gluon code and verify that it produces the expected results.

```rust
// Example of a VM test from tests/vm.rs
test_expr! { add_operator,
r"
#[infix(left, 6)]
let (+) = \x y -> x #Int+ y in 1 + 2 + 3
",
6i32
}
```

The VM tests verify various aspects of the runtime system:

- Function application and partial application
- Pattern matching and destructuring
- Primitive operations
- Records and variants
- Recursive functions
- Error handling and stack traces

Sources: [tests/vm.rs:22-46](), [tests/vm.rs:149-171](), [tests/vm.rs:716-784]()

### IO and Parallel Tests

The IO and parallel tests verify the IO monad implementation and the concurrent execution capabilities of Gluon:

- Reading and writing files
- Standard input/output
- Error handling in IO operations
- Thread creation and synchronization
- Channel-based communication between threads

Sources: [tests/io.rs:19-51](), [tests/parallel.rs:16-90]()

### Integration and API Tests

Integration tests verify the interoperability between Gluon and Rust. They test:

- Calling Gluon functions from Rust
- Calling Rust functions from Gluon
- Type conversions between Gluon and Rust
- Using Gluon's API from Rust applications

Sources: [tests/api.rs:52-71](), [tests/api.rs:97-121]()

### Documentation Tests

Documentation tests are extracted from code comments and examples in the codebase. The `tests/main.rs` file contains logic for gathering and running these tests.

```mermaid
flowchart LR
    DocComments["Documentation Comments"] --> Extraction["Extract Code Examples\n(tests/main.rs:gather_doc_tests)"]
    Extraction --> TestCompilation["Compile as Tests"]
    TestCompilation --> TestExecution["Execute Tests"]
    TestExecution --> Results["Test Results"]
```

Sources: [tests/main.rs:237-327](), [build.rs:12-92]()

## Test Infrastructure

### Support Module

The `tests/support/mod.rs` file provides utilities for writing tests:

- `make_vm()`: Creates a VM instance for testing
- `run_expr()`: Runs a Gluon expression and returns the result
- `load_script()`: Loads a Gluon script into the VM
- Various assertion macros

Sources: [tests/support/mod.rs:15-39](), [tests/support/mod.rs:42-62]()

### Test Macros

Several macros make writing tests more concise:

- `test_expr!`: For testing expression evaluation
- `test_check!`: For testing type checking
- `assert_req!`: For custom assertions
- `assert_err!`: For expecting errors
- `assert_unify_err!`: For expecting unification errors

Sources: [check/tests/support/mod.rs:382-428](), [check/tests/support/mod.rs:429-440](), [tests/support/mod.rs:65-132]()

## Writing Tests

### Writing Type Checking Tests

To write a new type checking test:

1. For successful type checking, add a test to `check/tests/pass.rs`
2. For type errors, add a test to `check/tests/fail.rs`

Each test should:
- Define a Gluon program as a string
- Pass it to `support::typecheck()`
- Assert on the expected result using the appropriate assertion macro

### Writing VM Tests

To write a new VM test:

1. Use the `test_expr!` macro with three arguments:
   - Test name
   - Gluon program as a string
   - Expected result

2. For more complex tests, use the `make_vm()` function to create a VM instance and then use its methods to run and evaluate Gluon code.

## Running Tests

### Running Tests Locally

To run the tests locally:

```bash
# Run all tests
cargo test

# Run type checking tests only
cargo test -p gluon_check

# Run VM tests only
cargo test -p gluon_vm

# Run a specific test
cargo test function_type_new
```

### Running Tests with Filters

The `tests/main.rs` file provides ways to filter tests:

```bash
# Run only tests matching a pattern
cargo test -- my_test_pattern

# Run only documentation tests
cargo test -- @std
```

Sources: [tests/main.rs:375-385]()

## Continuous Integration

Gluon uses GitHub Actions for continuous integration. The CI pipeline runs tests, checks code formatting, and automates releases.

```mermaid
flowchart TD
    Push["Git Push"] --> GHActions["GitHub Actions"]
    
    subgraph "CI Pipeline"
        BuildTest["Build & Test\n(across platforms)"]
        Clippy["Lint with Clippy"]
        Docs["Generate Documentation"]
        Deploy["Deploy (on tags only)"]
    end
    
    GHActions --> BuildTest
    GHActions --> Clippy
    GHActions --> Docs
    GHActions --> Deploy
    
    BuildTest --> CrossCompile["Cross Compilation\n(scripts/install_cross.sh)"]
    BuildTest --> CacheSetup["Cache Setup\n(scripts/install_sccache.sh)"]
    
    Deploy --> PackageRelease["Package Release\n(scripts/before_deploy.sh)"]
    Deploy --> CreateGitHubRelease["Create GitHub Release\n(.github/workflows/release.yml)"]
```

Sources: [scripts/install_cross.sh:1-20](), [scripts/install_sccache.sh:1-51](), [scripts/before_deploy.sh:1-44](), [.github/workflows/release.yml:1-27]()

### Cross Compilation

Gluon uses the `cross` tool for cross-compilation to different platforms. The `scripts/install_cross.sh` script installs and configures `cross`.

### Caching

The `scripts/install_sccache.sh` script installs and configures `sccache` for caching compiled artifacts between CI runs, improving build times.

### Release Automation

When a tag is pushed, the CI pipeline automatically:

1. Builds the project with `cross`
2. Packages the release using `scripts/before_deploy.sh`
3. Creates a GitHub release with the generated artifacts

Sources: [scripts/before_deploy.sh:1-44](), [.github/workflows/release.yml:1-27]()

## Test Coverage

The test suite aims for comprehensive coverage of:

- Core language features (lambdas, pattern matching, type inference)
- Standard library functionality
- Edge cases and error handling
- Real-world usage patterns

While there's no formal coverage measurement in place, the extensive test suite ensures that most aspects of the language implementation are verified through multiple test cases.