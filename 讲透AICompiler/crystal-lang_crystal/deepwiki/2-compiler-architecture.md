<!-- source: DeepWiki mcp.deepwiki.com · repo crystal-lang/crystal · page 2 Compiler Architecture · fetched 2026-11-17 -->

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/compiler/codegen/block_spec.cr](spec/compiler/codegen/block_spec.cr)
- [spec/compiler/crystal/tools/init_spec.cr](spec/compiler/crystal/tools/init_spec.cr)
- [spec/compiler/semantic/restrictions_spec.cr](spec/compiler/semantic/restrictions_spec.cr)
- [spec/spec_helper.cr](spec/spec_helper.cr)
- [src/compiler/crystal/codegen/ast.cr](src/compiler/crystal/codegen/ast.cr)
- [src/compiler/crystal/codegen/call.cr](src/compiler/crystal/codegen/call.cr)
- [src/compiler/crystal/codegen/codegen.cr](src/compiler/crystal/codegen/codegen.cr)
- [src/compiler/crystal/codegen/fun.cr](src/compiler/crystal/codegen/fun.cr)
- [src/compiler/crystal/codegen/link.cr](src/compiler/crystal/codegen/link.cr)
- [src/compiler/crystal/codegen/primitives.cr](src/compiler/crystal/codegen/primitives.cr)
- [src/compiler/crystal/command.cr](src/compiler/crystal/command.cr)
- [src/compiler/crystal/command/cursor.cr](src/compiler/crystal/command/cursor.cr)
- [src/compiler/crystal/command/env.cr](src/compiler/crystal/command/env.cr)
- [src/compiler/crystal/command/eval.cr](src/compiler/crystal/command/eval.cr)
- [src/compiler/crystal/command/format.cr](src/compiler/crystal/command/format.cr)
- [src/compiler/crystal/command/playground.cr](src/compiler/crystal/command/playground.cr)
- [src/compiler/crystal/command/repl.cr](src/compiler/crystal/command/repl.cr)
- [src/compiler/crystal/command/spec.cr](src/compiler/crystal/command/spec.cr)
- [src/compiler/crystal/compiler.cr](src/compiler/crystal/compiler.cr)
- [src/compiler/crystal/program.cr](src/compiler/crystal/program.cr)
- [src/compiler/crystal/semantic/ast.cr](src/compiler/crystal/semantic/ast.cr)
- [src/compiler/crystal/semantic/call.cr](src/compiler/crystal/semantic/call.cr)
- [src/compiler/crystal/semantic/call_error.cr](src/compiler/crystal/semantic/call_error.cr)
- [src/compiler/crystal/semantic/cleanup_transformer.cr](src/compiler/crystal/semantic/cleanup_transformer.cr)
- [src/compiler/crystal/semantic/main_visitor.cr](src/compiler/crystal/semantic/main_visitor.cr)
- [src/compiler/crystal/semantic/match.cr](src/compiler/crystal/semantic/match.cr)
- [src/compiler/crystal/semantic/method_lookup.cr](src/compiler/crystal/semantic/method_lookup.cr)
- [src/compiler/crystal/semantic/new.cr](src/compiler/crystal/semantic/new.cr)
- [src/compiler/crystal/semantic/restrictions.cr](src/compiler/crystal/semantic/restrictions.cr)
- [src/compiler/crystal/semantic/top_level_visitor.cr](src/compiler/crystal/semantic/top_level_visitor.cr)
- [src/compiler/crystal/tools/flags.cr](src/compiler/crystal/tools/flags.cr)
- [src/compiler/crystal/tools/init.cr](src/compiler/crystal/tools/init.cr)
- [src/compiler/crystal/tools/init/template/example.cr.ecr](src/compiler/crystal/tools/init/template/example.cr.ecr)
- [src/compiler/crystal/tools/init/template/example_spec.cr.ecr](src/compiler/crystal/tools/init/template/example_spec.cr.ecr)
- [src/compiler/crystal/tools/init/template/gitignore.ecr](src/compiler/crystal/tools/init/template/gitignore.ecr)
- [src/compiler/crystal/tools/init/template/readme.md.ecr](src/compiler/crystal/tools/init/template/readme.md.ecr)
- [src/compiler/crystal/tools/init/template/shard.yml.ecr](src/compiler/crystal/tools/init/template/shard.yml.ecr)
- [src/compiler/crystal/tools/init/template/spec_helper.cr.ecr](src/compiler/crystal/tools/init/template/spec_helper.cr.ecr)
- [src/compiler/crystal/tools/playground.cr](src/compiler/crystal/tools/playground.cr)
- [src/compiler/crystal/types.cr](src/compiler/crystal/types.cr)
- [src/compiler/crystal/util.cr](src/compiler/crystal/util.cr)

</details>



## Purpose and Scope

This document provides a comprehensive high-level overview of the Crystal compiler's architecture, describing the multi-phase transformation process from source code to executable binary. It outlines the main compilation stages, key system components, and their interaction patterns.

For in-depth technical details on each phase, refer to the child pages:
- [Compilation Pipeline Overview](#2.1)
- [Lexer and Tokenization](#2.2)
- [Parser and AST Construction](#2.3)
- [AST Formatting](#2.4)
- [Semantic Analysis and Type Inference](#2.5)
- [Macro System](#2.6)
- [Code Generation](#2.7)
- [Compiler Commands and CLI](#2.8)
- [Crystal Interpreter](#2.9)

---

## Compilation Stages Overview

The Crystal compiler processes source code through a series of well-defined stages, each progressively refining the representation of the program until final machine code is generated:

| Stage              | Primary Component                | Input              | Output                 |
|--------------------|--------------------------------|--------------------|------------------------|
| **Tokenization**    | `Lexer`                        | Raw source text    | Token stream           |
| **Parsing**         | `Parser`                       | Token stream       | Abstract Syntax Tree (AST) |
| **Normalization**   | `Program#normalize`            | Raw AST            | Normalized AST         |
| **Type Declaration**| `TopLevelVisitor`              | Normalized AST     | Complete type hierarchy |
| **Type Inference**  | `MainVisitor`                  | AST with types     | Fully typed AST        |
| **Cleanup**         | `CleanupTransformer`           | Typed AST          | Simplified AST         |
| **Code Generation** | `CodeGenVisitor`               | Typed AST          | LLVM IR modules        |
| **Linking**         | External linker (e.g. `cc`)   | Object files       | Executable binary      |

This modular pipeline makes the compiler easy to maintain and extend, allowing independent evolution of each phase.

Sources: [src/compiler/crystal/compiler.cr:40-75](), [src/compiler/crystal/semantic/main_visitor.cr:26-38]()

---

## Core Compiler Components

### System Interaction Diagram: Compilation Phases with Code Entities

The diagram below maps the main conceptual compiler phases onto their corresponding classes and source files in the codebase, providing a bridge from natural language terminology to concrete code entities.

Title: "Compilation Phases with Code Entities"
```mermaid
graph TB
  subgraph "Frontend_Components"
    Lexer["Lexer (src/compiler/crystal/syntax/lexer.cr)"]
    Parser["Parser (src/compiler/crystal/syntax/parser.cr)"]
    AST["ASTNode (src/compiler/crystal/syntax/ast.cr)"]
  end

  subgraph "Semantic_Analysis"
    TopLevelVisitor["TopLevelVisitor (src/compiler/crystal/semantic/top_level_visitor.cr)"]
    MainVisitor["MainVisitor (src/compiler/crystal/semantic/main_visitor.cr)"]
  end

  subgraph "Type_System"
    Program["Program (src/compiler/crystal/program.cr)"]
    TypeHierarchy["Type (src/compiler/crystal/types.cr)"]
    MetaVars["MetaVars (src/compiler/crystal/semantic/main_visitor.cr)"]
  end

  subgraph "Backend"
    CodeGenVisitor["CodeGenVisitor (src/compiler/crystal/codegen/codegen.cr)"]
    LLVMTyper["LLVMTyper (src/compiler/crystal/codegen/codegen.cr)"]
  end

  Lexer --> Parser
  Parser --> AST
  AST --> TopLevelVisitor
  TopLevelVisitor --> MainVisitor
  MainVisitor --> CodeGenVisitor

  Program --> TypeHierarchy
  Program --> MetaVars
  MainVisitor --> Program
  TopLevelVisitor --> Program
  CodeGenVisitor --> LLVMTyper
```

Sources: [src/compiler/crystal/program.cr:24-80](), [src/compiler/crystal/semantic/main_visitor.cr:38-66](), [src/compiler/crystal/semantic/top_level_visitor.cr:32-49](), [src/compiler/crystal/codegen/codegen.cr:34-40](), [src/compiler/crystal/types.cr:5-34]()

---

## Detailed Compilation Pipeline

This flowchart illustrates the stages from raw source code input, through parsing, semantic processing, typing, cleanup, and code generation.

Title: "End-to-End Compilation Flow"
```mermaid
flowchart TD
  Start["Source Code (.cr files)"] --> NewProgram["Program.new (src/compiler/crystal/program.cr)"]

  NewProgram --> ParseLoop["Parser.parse (src/compiler/crystal/syntax/parser.cr)"]
  ParseLoop --> ASTNodes["ASTNode Tree (src/compiler/crystal/syntax/ast.cr)"]

  ASTNodes --> TopLevelPass["TopLevelVisitor.visit (src/compiler/crystal/semantic/top_level_visitor.cr)"]

  TopLevelPass --> MainVisitorPass["MainVisitor.visit (src/compiler/crystal/semantic/main_visitor.cr)"]

  MainVisitorPass --> CodeGenPass["CodeGenVisitor.accept (src/compiler/crystal/codegen/codegen.cr)"]

  CodeGenPass --> ModuleGen["Generate LLVM IR Modules"]

  ModuleGen --> Executable["Executable Binary"]
```

Sources: [src/compiler/crystal/program.cr:160-162](), [src/compiler/crystal/semantic/main_visitor.cr:5-23](), [src/compiler/crystal/semantic/top_level_visitor.cr:32-49](), [src/compiler/crystal/codegen/codegen.cr:34-40]()

---

## Sub-Topics and Compilation Phases

For detailed documentation on each sub-topic, see the respective child pages linked below:

### 2.1 Compilation Pipeline Overview
The end-to-end compilation orchestration coordinates source loading, tokenization, parsing, normalization, semantic checks, LLVM code generation, and linking. For details, see [Compilation Pipeline Overview](#2.1).

### 2.2 Lexer and Tokenization
The lexer transforms raw character streams into structured tokens, handling strings, numbers, operators, keywords, and macro-specific constructs. For details, see [Lexer and Tokenization](#2.2).

### 2.3 Parser and AST Construction
Using recursive descent parsing, the parser consumes token streams to construct an Abstract Syntax Tree representing the program structure. For details, see [Parser and AST Construction](#2.3).

### 2.4 AST Formatting
The AST formatter traverses node trees to output consistently formatted source code while preserving comments and heredoc boundaries. For details, see [AST Formatting](#2.4).

### 2.5 Semantic Analysis and Type Inference
Semantic analysis validates types, infers variable bindings via `MainVisitor`, expands literals, and resolves method overloads. For details, see [Semantic Analysis and Type Inference](#2.5).

### 2.6 Macro System
Compile-time metaprogramming relies on `MacroInterpreter` to evaluate macro methods, execute `macro_run`, and dynamically manipulate AST nodes. For details, see [Macro System](#2.6).

### 2.7 Code Generation
`CodeGenVisitor` maps typed AST nodes into LLVM IR, handling unions, casts, debug metadata, and interfacing with LLVM bindings in `src/llvm`. For details, see [Code Generation](#2.7).

### 2.8 Compiler Commands and CLI
The command line interface handles subcommands such as `build`, `run`, `spec`, `tool`, `init`, and `docs`, alongside playground and diagnostics tools. For details, see [Compiler Commands and CLI](#2.8).

### 2.9 Crystal Interpreter
The bytecode interpreter powers `crystal i` and `crystal play`, managing dynamic loading, instruction sets, and REPL integration. For details, see [Crystal Interpreter](#2.9).

---

## Key Classes and Their Responsibilities

### `Program` Class

- **Location:** [src/compiler/crystal/program.cr:24-82]()
- Represents the compilation context and global state.
- Root of the type hierarchy, holding all defined types, symbols, unions, and file modules [src/compiler/crystal/program.cr:27-82]().
- Acts as a repository of global variables (`@vars`) and constants [src/compiler/crystal/program.cr:63-125]().
- Provides facilities for JIT evaluation and type size/alignment calculations [src/compiler/crystal/codegen/codegen.cr:34-75]().

Sources: [src/compiler/crystal/program.cr:24-82](), [src/compiler/crystal/codegen/codegen.cr:34-75]()

### Semantic Visitors

The semantic analysis is decomposed into specialized visitors that traverse and transform the AST:

- **TopLevelVisitor** ([src/compiler/crystal/semantic/top_level_visitor.cr:32-49]())
    - First pass to declare types, process includes, and register methods/macros.
    - Handles class/struct definitions and superclass resolution [src/compiler/crystal/semantic/top_level_visitor.cr:49-168]().
    - Processes `@[Primitive]` and other annotations [src/compiler/crystal/semantic/top_level_visitor.cr:57-75]().

- **MainVisitor** ([src/compiler/crystal/semantic/main_visitor.cr:38-66]())
    - Performs thorough type inference and call resolution.
    - Tracks variables’ current and cumulative types using `MetaVars` [src/compiler/crystal/semantic/main_visitor.cr:60-66]().
    - Manages method instantiation and recursive analysis of method bodies [src/compiler/crystal/semantic/main_visitor.cr:26-30]().

- **Call Resolution** ([src/compiler/crystal/semantic/call.cr:36-112]())
    - Implements the complex logic for matching method calls to definitions (`lookup_matches`).
    - Handles splats, double splats, and named arguments during resolution [src/compiler/crystal/semantic/call.cr:114-188]().

Sources: [src/compiler/crystal/semantic/top_level_visitor.cr:32-168](), [src/compiler/crystal/semantic/main_visitor.cr:26-66](), [src/compiler/crystal/semantic/call.cr:36-188]()

### `CodeGenVisitor` Class

- **Location:** [src/compiler/crystal/codegen/codegen.cr:31-40]()
- Translates fully typed AST into LLVM IR modules.
- Responsible for generating LLVM function signatures and managing the `LLVM::Context` [src/compiler/crystal/codegen/codegen.cr:43-58]().
- Interfaces with `LLVMTyper` to map Crystal types to their LLVM counterparts [src/compiler/crystal/codegen/codegen.cr:173-175]().
- Supports JIT-based evaluation for the interpreter and specs [src/compiler/crystal/codegen/codegen.cr:34-75]().

Sources: [src/compiler/crystal/codegen/codegen.cr:31-75](), [src/compiler/crystal/codegen/codegen.cr:173-175]()

---

