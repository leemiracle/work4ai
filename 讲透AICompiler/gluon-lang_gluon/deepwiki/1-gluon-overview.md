<!-- source: DeepWiki mcp.deepwiki.com · repo gluon-lang/gluon · page 1 Gluon Overview · fetched 2026-11-17 -->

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

