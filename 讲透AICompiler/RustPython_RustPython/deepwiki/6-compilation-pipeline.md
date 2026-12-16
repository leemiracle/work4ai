<!-- source: DeepWiki mcp.deepwiki.com · repo RustPython/RustPython · page 6 Compilation Pipeline · fetched 2026-11-17 -->

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Lib/_opcode_metadata.py](Lib/_opcode_metadata.py)
- [Lib/test/test__opcode.py](Lib/test/test__opcode.py)
- [Lib/test/test_compile.py](Lib/test/test_compile.py)
- [Lib/test/test_dis.py](Lib/test/test_dis.py)
- [Lib/test/test_peepholer.py](Lib/test/test_peepholer.py)
- [crates/codegen/src/compile.rs](crates/codegen/src/compile.rs)
- [crates/codegen/src/ir.rs](crates/codegen/src/ir.rs)
- [crates/codegen/src/symboltable.rs](crates/codegen/src/symboltable.rs)
- [crates/compiler-core/src/bytecode.rs](crates/compiler-core/src/bytecode.rs)
- [crates/compiler-core/src/bytecode/instruction.rs](crates/compiler-core/src/bytecode/instruction.rs)
- [crates/compiler-core/src/bytecode/oparg.rs](crates/compiler-core/src/bytecode/oparg.rs)
- [crates/compiler-core/src/marshal.rs](crates/compiler-core/src/marshal.rs)
- [crates/jit/src/instructions.rs](crates/jit/src/instructions.rs)
- [crates/jit/tests/common.rs](crates/jit/tests/common.rs)
- [crates/stdlib/src/_opcode.rs](crates/stdlib/src/_opcode.rs)
- [crates/stdlib/src/snapshots/rustpython_stdlib___opcode__tests__nested_double_async_with.snap](crates/stdlib/src/snapshots/rustpython_stdlib___opcode__tests__nested_double_async_with.snap)
- [crates/vm/src/builtins/code.rs](crates/vm/src/builtins/code.rs)
- [crates/vm/src/frame.rs](crates/vm/src/frame.rs)

</details>



The Compilation Pipeline in RustPython transforms Python source code into executable bytecode. This process involves lexical analysis, parsing into an Abstract Syntax Tree (AST), symbol table construction for scope analysis, and final code generation.

For details on the execution of the resulting bytecode, see [Core Virtual Machine](#3).

## Overview

RustPython's compilation pipeline is modeled after CPython 3.11+, utilizing a stack-based bytecode architecture. The pipeline is primarily orchestrated within the `rustpython-compiler` and `rustpython-codegen` crates.

```mermaid
graph TD
    subgraph "Frontend (ruff_python_parser)"
        Source["Python Source"] -->|"Tokenization"| Tokens["Token Stream"]
        Tokens -->|"Parsing"| AST["AST (ruff_python_ast)"]
    end

    subgraph "Middle-end (rustpython-codegen)"
        AST -->|"Symbol Analysis"| SymTable["SymbolTable"]
        AST -->|"Bytecode Emission"| IR["Instruction Sequence (IR)"]
        SymTable --> IR
    end

    subgraph "Backend"
        IR -->|"Assembly"| Bytecode["CodeObject"]
        Bytecode -->|"Optional"| JIT["Cranelift JIT"]
    end
```

Sources: [crates/codegen/src/compile.rs:1-35](), [crates/codegen/src/symboltable.rs:1-19]()

## Pipeline Stages

### 1. Parser and AST
The pipeline begins by converting source text into a structured representation. RustPython integrates `ruff_python_parser` to generate an AST defined in `ruff_python_ast`. This stage handles syntax validation and structural representation of the code.

For details, see [Parser and AST](#6.1).

### 2. Symbol Table Construction
Before bytecode generation, the compiler performs a pre-scan of the AST to build a `SymbolTable` [crates/codegen/src/symboltable.rs:22-90](). This determines the scope of every name (e.g., `Local`, `GlobalExplicit`, `Free`, or `Cell`) [crates/codegen/src/symboltable.rs:178-185](). This analysis is essential for emitting the correct variable access instructions, such as `LOAD_FAST` versus `LOAD_DEREF`.

Sources: [crates/codegen/src/symboltable.rs:1-140]()

### 3. Code Generation and Bytecode
The `Compiler` struct [crates/codegen/src/compile.rs:154-175]() traverses the AST and emits `Instruction` variants [crates/compiler-core/src/bytecode/instruction.rs:91-96](). The output is a `CodeObject`, which bundles the instruction stream with metadata like constants, variable names, and exception tables [crates/compiler-core/src/bytecode.rs:42-54]().

For details, see [Code Generation and Bytecode](#6.2).

### 4. JIT Compilation (Optional)
For hot code paths, RustPython includes an optional JIT compiler backend using Cranelift. It translates Python bytecode into machine code at runtime to improve performance for compute-intensive tasks.

For details, see [JIT Compilation](#6.3).

## Data Flow and Entity Mapping

The following diagram maps the logical stages of compilation to the specific Rust structures and files that implement them.

```mermaid
graph LR
    subgraph "Data Entities"
        ASTNode["ast::ModModule"]
        ST["SymbolTable"]
        CI["ir::CodeInfo"]
        CO["CodeObject"]
    end

    subgraph "Logic Entities"
        Scanner["SymbolTable::scan_program"]
        Comp["compile::Compiler"]
        Asm["ir::InstructionSequence"]
    end

    ASTNode --> Scanner
    Scanner --> ST
    ST --> Comp
    ASTNode --> Comp
    Comp --> CI
    CI --> Asm
    Asm --> CO
```

Sources: [crates/codegen/src/compile.rs:154-175](), [crates/codegen/src/symboltable.rs:118-125](), [crates/codegen/src/ir.rs:163-178]()

## Compilation Modes

The pipeline behavior changes based on the `Mode` provided to the compiler [crates/compiler-core/src/lib.rs:27-35]():

| Mode | Target | Characteristics |
| :--- | :--- | :--- |
| `Exec` | Modules / Scripts | Compiles a sequence of statements. |
| `Eval` | `eval()` calls | Compiles a single expression; returns its value. |
| `Single` | REPL / Interactive | Wraps expression statements in `PRINT_EXPR` logic [crates/codegen/src/compile.rs:165-167](). |

Sources: [crates/codegen/src/compile.rs:165-167](), [crates/compiler-core/src/lib.rs:27-35]()

## Internal Representation (IR)

During code generation, RustPython uses an intermediate `InstructionSequence` [crates/codegen/src/ir.rs:220-230]() which allows for label-based jumps before they are resolved into absolute offsets in the final `CodeObject`. This IR also facilitates optimizations like constant folding and dead code elimination [crates/codegen/src/compile.rs:168-171]().

| Entity | Role | Source |
| :--- | :--- | :--- |
| `ConstantPool` | Manages unique constants (integers, strings, etc.) | [crates/codegen/src/ir.rs:64-142]() |
| `FBlockInfo` | Tracks control flow blocks (loops, try-finally) for unwinding | [crates/codegen/src/compile.rs:133-142]() |
| `ExceptionTable` | Encodes zero-cost exception handling ranges | [crates/compiler-core/src/bytecode.rs:72-84]() |

Sources: [crates/codegen/src/compile.rs:133-142](), [crates/codegen/src/ir.rs:64-142](), [crates/compiler-core/src/bytecode.rs:72-84]()

---

