# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [capi/Cargo.toml](capi/Cargo.toml)
- [cli/Cargo.toml](cli/Cargo.toml)
- [lib/Cargo.toml](lib/Cargo.toml)
- [lib/build.rs](lib/build.rs)
- [lib/src/compiler/tests/testdata/errors/46.out](lib/src/compiler/tests/testdata/errors/46.out)
- [lib/src/compiler/tests/testdata/warnings/42.in](lib/src/compiler/tests/testdata/warnings/42.in)
- [lib/src/compiler/tests/testdata/warnings/42.out](lib/src/compiler/tests/testdata/warnings/42.out)
- [macros/Cargo.toml](macros/Cargo.toml)
- [py/Cargo.toml](py/Cargo.toml)
- [site/content/_index.md](site/content/_index.md)
- [site/content/blog/_index.md](site/content/blog/_index.md)
- [site/content/docs/_index.md](site/content/docs/_index.md)
- [site/content/docs/intro/_index.md](site/content/docs/intro/_index.md)
- [site/content/docs/intro/getting_started.md](site/content/docs/intro/getting_started.md)
- [site/content/docs/intro/yara_vs_yara-x.md](site/content/docs/intro/yara_vs_yara-x.md)
- [site/content/privacy.md](site/content/privacy.md)

</details>



This document provides a comprehensive overview of YARA-X, a pure Rust implementation of the YARA pattern matching engine for malware detection and analysis. YARA-X is designed as a modern, high-performance replacement for the original YARA engine, offering improved safety, performance, and extensibility through Rust's type system and memory safety guarantees. [README.md:6-12]()

The scope of this document covers the overall system architecture, workspace organization, core components, and integration points. For detailed information about specific subsystems, see [Architecture](#1.1), [Core Engine](#2), [Module System](#3), and [User Interfaces](#4).

## System Architecture

YARA-X follows a hub-and-spoke architectural pattern with the core Rust library (`yara-x`) at the center, providing services to multiple language bindings and user interfaces. The system is organized as a Cargo workspace containing multiple specialized crates, each serving a specific purpose in the overall ecosystem. [Cargo.toml:16-30]()

### High-Level Component Architecture

Titled: YARA-X System Component Relationships
```mermaid
graph TB
    subgraph "Core Rust Ecosystem"
        yaraX["yara-x<br/>Core Library"]
        parser["yara-x-parser<br/>YARA Rule Parsing"]
        proto["yara-x-proto<br/>Protocol Buffers"]
        fmt["yara-x-fmt<br/>Code Formatter"]
        macros["yara-x-macros<br/>Proc Macros"]
    end
    
    subgraph "Language Bindings"
        capi["yara-x-capi<br/>C API Layer"]
        py["yara-x-py<br/>PyO3 Integration"]
        jsWasm["js-wasm<br/>WASM/JS Bindings"]
    end
    
    subgraph "User Interfaces"
        cli["yara-x-cli<br/>Command Line Tool (yr)"]
        ls["yara-x-ls<br/>Language Server"]
        protoYaml["yara-x-proto-yaml<br/>YAML Serialization"]
        protoJson["yara-x-proto-json<br/>JSON Serialization"]
    end
    
    subgraph "External Applications"
        cApps["C/C++ Applications"]
        pyApps["Python Applications"]
        webApps["Web/Node.js Apps"]
        users["Command Line Users"]
    end
    
    yaraX --> parser
    yaraX --> proto
    yaraX --> fmt
    yaraX --> macros
    yaraX --> capi
    yaraX --> cli
    yaraX --> ls
    
    capi --> py
    capi --> cApps
    
    proto --> protoYaml
    proto --> protoJson
    
    jsWasm --> webApps
    cli --> users
    py --> pyApps
    
    protoYaml --> cli
    protoJson --> cli
```
Sources: [Cargo.toml:17-30](), [lib/Cargo.toml:1-15](), [cli/Cargo.toml:1-23](), [py/Cargo.toml:1-10](), [capi/Cargo.toml:1-13]()

### YARA Rule Processing Pipeline

The system transforms YARA source code through multiple stages, from parsing to executable patterns, using a combination of traditional compilation techniques and modern WebAssembly execution via `wasmtime`. [lib/Cargo.toml:103-113]()

Titled: YARA-X Compilation and Scanning Pipeline
```mermaid
flowchart TD
    source["YARA Source Code"]
    tokenizer["logos::Lexer<br/>Tokenizer"]
    parser["yara_x_parser::Parser<br/>CST/AST"]
    compiler["yara_x::compiler::Compiler<br/>IR Generation"]
    wasm["WASM Module<br/>wasmtime::Module"]
    automaton["daachorse::DoubleArrayAhoCorasick<br/>Pattern Matching"]
    
    scanner["yara_x::scanner::Scanner<br/>Scan Execution"]
    modules["File Format Modules<br/>PE, ELF, Mach-O"]
    results["yara_x::scanner::ScanResults<br/>Matches"]
    
    source --> tokenizer
    tokenizer --> parser
    parser --> compiler
    compiler --> wasm
    compiler --> automaton
    
    wasm --> scanner
    automaton --> scanner
    modules --> scanner
    scanner --> results
```
Sources: [Cargo.toml:36](), [Cargo.toml:109](), [lib/Cargo.toml:103-113](), [Cargo.toml:115]()

## Workspace Structure

YARA-X is organized as a Cargo workspace with 12 member crates, each serving a specific role in the overall system. The workspace uses shared dependencies and consistent versioning. [Cargo.toml:1-32]()

### Workspace Configuration

| Crate | Purpose | Binary Output |
|-------|---------|---------------|
| `yara-x` | Core pattern matching engine | Library |
| `yara-x-parser` | YARA rule parsing and AST generation | Library |
| `yara-x-capi` | C API bindings for interoperability | Library |
| `yara-x-cli` | Command-line interface | `yr` binary |
| `yara-x-fmt` | YARA code formatter | Library |
| `yara-x-macros` | Procedural macros for code generation | Library |
| `yara-x-proto` | Protocol Buffer definitions | Library |
| `yara-x-proto-yaml` | YAML serialization for protobuf messages | Library |
| `yara-x-proto-json` | JSON serialization for protobuf messages | Library |
| `yara-x-py` | Python bindings using PyO3 | Library |
| `yara-x-ls` | Language Server Protocol implementation | Library |
| `js-wasm` | JavaScript/WASM bindings | Library |

Sources: [Cargo.toml:17-30](), [cli/Cargo.toml:15-17](), [py/Cargo.toml:13-16]()

### Shared Dependencies and Features

The workspace defines shared dependencies and feature flags that control compilation behavior and module availability. [Cargo.toml:35-122]() Key features include:

- **Module System**: Conditional compilation of file format parsers (`pe-module`, `elf-module`, `macho-module`, etc.). [lib/Cargo.toml:136-201]()
- **Performance Options**: `constant-folding`, `exact-atoms`, `fast-regexp`, `parallel-compilation`. [lib/Cargo.toml:30-50](), [lib/Cargo.toml:92-98]()
- **Execution Mode**: `pulley` feature enables the wasmtime Pulley bytecode interpreter instead of JIT. [lib/Cargo.toml:100-113]()
- **Development Features**: `logging`, `rules-profiling`. [lib/Cargo.toml:77-78](), [lib/Cargo.toml:115-118]()

Sources: [lib/Cargo.toml:30-134](), [cli/Cargo.toml:27-49]()

## Core Engine Components

The core YARA-X engine consists of several interconnected components primarily contained within the `yara-x` crate. For details, see [Architecture](#1.1).

### Rule Compilation and Execution Flow

The engine uses `walrus` for WASM generation and `wasmtime` for execution. [Cargo.toml:105](), [Cargo.toml:109]()

Titled: Core Engine Entity Interaction
```mermaid
flowchart TD
    ruleSource["Rule Source<br/>YARA Text"]
    
    subgraph "Parsing Layer (yara-x-parser)"
        tokenizer["logos::Lexer<br/>Tokenizer"]
        ast["yara_x_parser::ast::AST<br/>Abstract Syntax Tree"]
    end
    
    subgraph "Compilation Layer (yara-x)"
        irGen["yara_x::compiler::Compiler<br/>IR Generation"]
        wasmGen["WASM Generator<br/>walrus::Module"]
    end
    
    subgraph "Execution Layer (yara-x)"
        rules["yara_x::Rules<br/>Compiled Ruleset"]
        scanner["yara_x::Scanner<br/>Scanner API"]
        wasmRuntime["wasmtime::Engine<br/>Execution Engine"]
    end
    
    ruleSource --> tokenizer
    tokenizer --> ast
    ast --> irGen
    irGen --> wasmGen
    wasmGen --> rules
    rules --> scanner
    scanner --> wasmRuntime
```
Sources: [Cargo.toml:105-109](), [lib/Cargo.toml:100-113](), [Cargo.toml:115]()

## Module System Integration

The module system provides extensible file format parsing capabilities through a protocol buffer-based interface. Modules are integrated into the core engine at compile time using `build.rs` logic that looks for `yara.module_options` in `.proto` files. [lib/build.rs:24-36]()

For details, see [Module System](#1.3).

Sources: [lib/build.rs:14-55](), [lib/Cargo.toml:136-210]()

## Language Bindings Architecture

YARA-X provides language bindings through a layered approach, with the `yara-x-capi` crate serving as a foundation for Go and direct C/C++ usage, while Python bindings use `pyo3` to bridge directly to the Rust library. [py/Cargo.toml:58-62](), [capi/Cargo.toml:53-55]()

For details, see [Language Bindings](#1.4).

Sources: [Cargo.toml:19-22](), [py/Cargo.toml:68-71](), [capi/Cargo.toml:57-62]()

## User Interfaces

YARA-X provides multiple user interfaces, primarily the `yr` command-line tool. [cli/Cargo.toml:15-17]()

**Available Commands:**
- `scan` - Execute YARA rules against target files.
- `compile` - Compile YARA rules to binary format.
- `check` - Validate YARA rule syntax.
- `fmt` - Format YARA rule source code. [cli/Cargo.toml:74]()
- `debug` - Developer debugging utilities (feature-gated). [cli/Cargo.toml:28-29]()

Sources: [cli/Cargo.toml:25-49](), [cli/Cargo.toml:70-75]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [capi/Cargo.toml](capi/Cargo.toml)
- [cli/Cargo.toml](cli/Cargo.toml)
- [lib/Cargo.toml](lib/Cargo.toml)
- [lib/build.rs](lib/build.rs)
- [lib/src/compiler/context.rs](lib/src/compiler/context.rs)
- [lib/src/compiler/emit.rs](lib/src/compiler/emit.rs)
- [lib/src/compiler/errors.rs](lib/src/compiler/errors.rs)
- [lib/src/compiler/ir/ast2ir.rs](lib/src/compiler/ir/ast2ir.rs)
- [lib/src/compiler/ir/mod.rs](lib/src/compiler/ir/mod.rs)
- [lib/src/compiler/mod.rs](lib/src/compiler/mod.rs)
- [lib/src/compiler/rules.rs](lib/src/compiler/rules.rs)
- [lib/src/compiler/tests/mod.rs](lib/src/compiler/tests/mod.rs)
- [lib/src/compiler/tests/testdata/errors/46.out](lib/src/compiler/tests/testdata/errors/46.out)
- [lib/src/compiler/tests/testdata/warnings/42.in](lib/src/compiler/tests/testdata/warnings/42.in)
- [lib/src/compiler/tests/testdata/warnings/42.out](lib/src/compiler/tests/testdata/warnings/42.out)
- [lib/src/lib.rs](lib/src/lib.rs)
- [lib/src/models.rs](lib/src/models.rs)
- [lib/src/scanner/blocks.rs](lib/src/scanner/blocks.rs)
- [lib/src/scanner/context.rs](lib/src/scanner/context.rs)
- [lib/src/scanner/matches.rs](lib/src/scanner/matches.rs)
- [lib/src/scanner/mod.rs](lib/src/scanner/mod.rs)
- [lib/src/scanner/tests.rs](lib/src/scanner/tests.rs)
- [lib/src/wasm/builder.rs](lib/src/wasm/builder.rs)
- [lib/src/wasm/mod.rs](lib/src/wasm/mod.rs)
- [macros/Cargo.toml](macros/Cargo.toml)
- [py/Cargo.toml](py/Cargo.toml)

</details>



This document describes the high-level architecture of YARA-X, including the relationships between core components, language bindings, and the module system. It focuses on how the various crates and subsystems work together to provide a complete YARA implementation based on a WebAssembly (WASM) execution model.

## System Overview

YARA-X follows a hub-and-spoke architecture with the core Rust library at the center, providing multiple language bindings and user interfaces while maintaining a single source of truth for rule processing logic.

### Core Architecture

```mermaid
graph TB
    subgraph "Core Rust Implementation"
        lib["yara-x [lib/]"]
        parser["yara-x-parser [parser/]"]
        macros["yara-x-macros [macros/]"]
        proto["yara-x-proto [proto/]"]
    end
    
    subgraph "Language Bindings"
        capi["yara-x-capi [capi/]"]
        py["Python Bindings [py/]"]
        js["JS/WASM Bindings [js-wasm/]"]
    end
    
    subgraph "User Interfaces"
        cli["yara-x-cli [cli/]"]
        fmt["yara-x-fmt [fmt/]"]
        ls["yara-x-ls [ls/]"]
    end
    
    subgraph "Serialization"
        proto_json["yara-x-proto-json [proto-json/]"]
        proto_yaml["yara-x-proto-yaml [proto-yaml/]"]
    end
    
    parser --> lib
    macros --> lib
    proto --> lib
    
    lib --> capi
    lib --> cli
    lib --> fmt
    lib --> ls
    lib --> js
    
    capi --> py
    
    proto --> proto_json
    proto --> proto_yaml
    
    proto_json --> cli
    proto_yaml --> cli
```

**Sources:** [Cargo.toml:17-30](), [lib/src/lib.rs:1-20]()

### Compilation and Scanning Pipeline

The YARA-X processing pipeline transforms YARA source code into executable scanning logic using a WebAssembly runtime for rule conditions and an Aho-Corasick automaton for pattern matching.

```mermaid
flowchart TD
    source["YARA Source Code"] --> parser["Parser::parse() [yara-x-parser]"]
    parser --> ast["AST [yara-x-parser::ast]"]
    ast --> ir_gen["rule_condition_from_ast()"]
    ir_gen --> ir["Intermediate Representation [yara-x/ir]"]
    
    subgraph "Compiler [yara-x/compiler]"
        ir --> wasm_gen["emit_rule_condition()"]
        wasm_gen --> wasm_mod["WasmModuleBuilder"]
        ir --> atoms["Atom Extraction"]
        atoms --> ac_build["AhoCorasick Builder"]
    end
    
    wasm_mod --> rules["Rules"]
    ac_build --> rules
    
    subgraph "Scanner [yara-x/scanner]"
        rules --> wasm_runtime["Wasmtime / Pulley Runtime"]
        data["Target Data"] --> ac_search["Aho-Corasick Search"]
        ac_search --> matches["MatchTracker"]
        matches --> wasm_runtime
    end
    
    wasm_runtime --> results["Scan Results"]
```

**Sources:** [lib/src/compiler/mod.rs:1-5](), [lib/src/compiler/ir/mod.rs:1-15](), [lib/src/compiler/emit.rs:1-7](), [lib/src/wasm/mod.rs:1-16](), [lib/src/scanner/mod.rs:1-4]()

## Core Components

### The Compiler Pipeline

The `Compiler` struct is the entry point for turning source code into executable rules.

1.  **Parsing**: The `Parser` from `yara-x-parser` converts source code into a Concrete Syntax Tree (CST) and then into an Abstract Syntax Tree (AST) [lib/src/compiler/mod.rs:27-30]().
2.  **IR Generation**: `rule_condition_from_ast` converts the AST into an Intermediate Representation (IR). During this phase, the compiler performs constant folding [lib/src/compiler/ir/mod.rs:12-18]().
3.  **Pattern Atomization**: Patterns are broken down into "atoms" (small substrings) which are indexed in an Aho-Corasick automaton for high-performance multi-pattern searching [lib/src/compiler/rules.rs:126-130]().
4.  **WASM Emission**: The `emit_rule_condition` function translates rule conditions from IR into WebAssembly bytecode using the `walrus` crate [lib/src/compiler/emit.rs:1-7]().

**Sources:** [lib/src/compiler/mod.rs:210-215](), [lib/src/compiler/ir/mod.rs:1-10](), [lib/src/compiler/emit.rs:24-31]()

### The Scanning Engine

The `Scanner` executes the compiled rules against target data.

*   **WASM Runtime**: Rule conditions are executed within a WASM environment. YARA-X supports `wasmtime` for JIT compilation or the `pulley` interpreter for restricted environments [lib/Cargo.toml:100-113]().
*   **Memory Layout**: The WASM module's memory is structured to handle variables, field lookups (for modules), and bitmaps for matching rules and patterns [lib/src/wasm/mod.rs:25-50]().
*   **Pattern Matching**: The scanner uses an Aho-Corasick automaton (`daachorse`) and optionally a `teddy` searcher for SIMD-accelerated matching of small pattern sets [lib/src/compiler/rules.rs:43-46]().
*   **Module Integration**: When a rule accesses a module (e.g., `pe.imports`), the WASM code calls back into Rust via `lookup_integer` or `lookup_string`, which retrieves data from the `ScanContext` [lib/src/wasm/mod.rs:60-75]().

**Sources:** [lib/src/scanner/mod.rs:191-203](), [lib/src/scanner/context.rs:94-110](), [lib/src/wasm/mod.rs:111-130]()

## Module System Architecture

The module system allows YARA-X to parse complex file formats and expose their structure to YARA rules.

### Data Flow for Modules

```mermaid
graph LR
    subgraph "Scan Time"
        data["File Data"] --> mod_parser["Module Parser (Rust)"]
        mod_parser --> proto_msg["Protobuf Message"]
        proto_msg --> scan_ctx["ScanContext::module_outputs"]
    end
    
    subgraph "Condition Evaluation"
        wasm_exec["WASM Execution"] --> lookup["wasm::lookup_field"]
        lookup --> scan_ctx
        scan_ctx --> val["TypeValue"]
        val --> wasm_exec
    end
```

**Sources:** [lib/src/scanner/context.rs:135-138](), [lib/src/wasm/mod.rs:60-78]()

### Feature-Based Module Selection
Modules are enabled via Cargo features, allowing for slim builds:
*   `pe-module`: Windows Portable Executable [lib/Cargo.toml:168-173]()
*   `elf-module`: Linux Executables [lib/Cargo.toml:175-179]()
*   `macho-module`: macOS Mach-O [lib/Cargo.toml:197-201]()
*   `dotnet-module`: .NET metadata [lib/Cargo.toml:168-173]()

## Workspace and Crate Relationships

| Crate | Role |
| :--- | :--- |
| `yara-x` | Core engine (Compiler, Scanner, WASM runtime) [lib/Cargo.toml:2-5]() |
| `yara-x-parser` | Lexer (logos) and Parser for YARA language [parser/Cargo.toml]() |
| `yara-x-macros` | Procedural macros for WASM exports [macros/Cargo.toml]() |
| `yara-x-proto` | Protobuf definitions for modules [proto/Cargo.toml]() |
| `yara-x-capi` | C-compatible interface for FFI [capi/Cargo.toml]() |
| `yara-x-cli` | The `yr` command-line tool [cli/Cargo.toml]() |

**Sources:** [Cargo.toml:17-30](), [lib/src/lib.rs:25-45]()

---

# Page: Workspace and Crates

# Workspace and Crates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/code_health.yaml](.github/workflows/code_health.yaml)
- [.github/workflows/coverage.yaml](.github/workflows/coverage.yaml)
- [.github/workflows/golang.yaml](.github/workflows/golang.yaml)
- [.github/workflows/pr_title.yaml](.github/workflows/pr_title.yaml)
- [.github/workflows/publish_vscode_extension.yaml](.github/workflows/publish_vscode_extension.yaml)
- [.github/workflows/python.yaml](.github/workflows/python.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/site.yaml](.github/workflows/site.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/wasm.yaml](.github/workflows/wasm.yaml)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [capi/Cargo.toml](capi/Cargo.toml)
- [cli/Cargo.toml](cli/Cargo.toml)
- [lib/Cargo.toml](lib/Cargo.toml)
- [lib/build.rs](lib/build.rs)
- [lib/src/compiler/tests/testdata/errors/46.out](lib/src/compiler/tests/testdata/errors/46.out)
- [lib/src/compiler/tests/testdata/warnings/42.in](lib/src/compiler/tests/testdata/warnings/42.in)
- [lib/src/compiler/tests/testdata/warnings/42.out](lib/src/compiler/tests/testdata/warnings/42.out)
- [macros/Cargo.toml](macros/Cargo.toml)
- [parser/Cargo.toml](parser/Cargo.toml)
- [py/Cargo.toml](py/Cargo.toml)
- [py/pyproject.toml](py/pyproject.toml)

</details>



This document covers the Cargo workspace structure and individual crates that comprise the YARA-X project. It details the organization of the multi-crate workspace, the purpose and dependencies of each crate, feature flags, and build configurations.

For information about the overall system architecture, see [Architecture](#1.1). For details about specific modules within the core library, see [Module System](#1.3).

## Workspace Structure

YARA-X uses a Cargo workspace to organize multiple related crates under a single repository. The workspace is configured in the root `Cargo.toml` and manages shared dependencies, versioning, and build settings across all member crates.

### Workspace Configuration

The workspace defines shared package metadata including version `1.17.0`, minimum Rust version `1.91.0`, and common fields like authors and license. All crates inherit these settings using `workspace = true` declarations.

**Sources:** [Cargo.toml:1-30](), [Cargo.toml:11-15]()

### Workspace Relationship Diagram

```mermaid
graph TB
    subgraph "Root Workspace [Cargo.toml]"
        ROOT["`**workspace**
        members: [lib, capi, cli, fmt, js-wasm, ...]`"]
    end
    
    subgraph "Core Crates"
        LIB["lib/
        **yara-x**
        Main engine & WASM runtime"]
        PARSER["parser/
        **yara-x-parser**
        Lexer & AST generation"]
        MACROS["macros/
        **yara-x-macros**
        Procedural macros"]
    end
    
    subgraph "Interface & Binding Crates" 
        CLI["cli/
        **yara-x-cli** (yr)
        Main CLI tool"]
        CAPI["capi/
        **yara-x-capi**
        C-ABI library"]
        PY["py/
        **yara-x-py**
        Python (PyO3) bindings"]
        JSWASM["js-wasm/
        **yara-x-wasm**
        JS/WASM bindings"]
        LS["ls/
        **yara-x-ls**
        Language Server"]
        FMT["fmt/
        **yara-x-fmt**
        Rule formatter"]
    end
    
    subgraph "Serialization Crates"
        PROTO["proto/
        **yara-x-proto**
        Protobuf definitions"]
        PROTO_JSON["proto-json/
        **yara-x-proto-json**
        JSON output logic"]
        PROTO_YAML["proto-yaml/
        **yara-x-proto-yaml**
        YAML output logic"]
    end
    
    ROOT --> LIB
    ROOT --> PARSER
    ROOT --> MACROS
    ROOT --> CLI
    ROOT --> CAPI
    ROOT --> PY
    ROOT --> JSWASM
    ROOT --> LS
    ROOT --> FMT
    
    LIB --> PARSER
    LIB --> MACROS
    LIB --> PROTO
    CLI --> LIB
    CLI --> FMT
    CAPI --> LIB
    PY --> LIB
    PY --> FMT
    LS --> LIB
    JSWASM --> LIB
    
    PROTO_JSON --> PROTO
    PROTO_YAML --> PROTO
```

**Sources:** [Cargo.toml:16-30](), [cli/Cargo.toml:70-74](), [py/Cargo.toml:68-71]()

### Workspace Dependencies

The workspace centralizes dependency management through `[workspace.dependencies]`, allowing member crates to reference shared versions without duplication. Key shared dependencies include:

| Dependency Category | Examples |
|-------------------|----------|
| Core Engine | `wasmtime`, `daachorse`, `walrus`, `logos` (via parser) |
| Serialization | `protobuf`, `serde`, `serde_json`, `bincode` |
| Cryptography | `sha2`, `md-5`, `rsa`, `ecdsa`, `x509-parser` |
| CLI & UI | `clap`, `yansi`, `indicatif`, `crossterm` |
| Utility | `anyhow`, `thiserror`, `itertools`, `regex` |

**Sources:** [Cargo.toml:35-122]()

## Core Crates

### yara-x (Main Library)

The `yara-x` crate is the core library implementing the YARA-X engine. It handles rule compilation into WebAssembly and scan execution.

#### Feature Flags and Conditional Compilation
The library uses a highly modular feature system to control binary size and capabilities:

- **Optimization Features**:
    - `constant-folding`: Enables compile-time expression reduction (e.g., `2+2` to `4`). [lib/Cargo.toml:31-35]()
    - `exact-atoms`: Optimizes matching by identifying patterns that don't require further verification. [lib/Cargo.toml:37-45]()
    - `fast-regexp`: Enables the `FastVM` alternative to `PikeVM` for regex. [lib/Cargo.toml:47-50]()
- **Runtime Features**:
    - `pulley`: Enables `wasmtime`'s Pulley bytecode interpreter instead of JIT (Cranelift), allowing execution in environments where executable memory is restricted. [lib/Cargo.toml:100-113]()
    - `parallel-compilation`: Allows multi-threaded WASM compilation. [lib/Cargo.toml:92-98]()
- **Module Features**: Each YARA module (e.g., `pe`, `elf`, `macho`) is controlled by a `<name>-module` feature. [lib/Cargo.toml:136-216]()

**Sources:** [lib/Cargo.toml:30-134]()

### yara-x-parser

The `yara-x-parser` crate provides the lexer and parser for the YARA language. It is optimized even in debug builds because the `logos` lexer relies on tail-recursion elimination to prevent stack overflows on large inputs.

**Sources:** [Cargo.toml:154-155](), [parser/Cargo.toml:1-20]()

## Interface and Binding Crates

### yara-x-cli (The `yr` tool)

The CLI crate produces the `yr` binary. It integrates the core engine with terminal UI elements and file-walking capabilities.

| Feature | Description | Source |
|---------|-------------|--------|
| `debug-cmd` | Enables internal developer commands. | [cli/Cargo.toml:29]() |
| `logging` | Enables `env_logger` integration. | [cli/Cargo.toml:41]() |
| `rules-profiling` | Links to core profiling to identify slow rules. | [cli/Cargo.toml:45]() |

**Sources:** [cli/Cargo.toml:15-50]()

### yara-x-capi

The C API crate (`yara-x-capi`) exposes the engine to non-Rust languages. It is configured to produce both `staticlib` and `cdylib` outputs and uses `cbindgen` to generate the `yara_x.h` header.

**Sources:** [capi/Cargo.toml:53-56](), [capi/Cargo.toml:73-81]()

### yara-x-py

Python bindings implemented via `PyO3`. It provides a high-level Pythonic interface to the `yara-x` core and includes features to toggle specific YARA modules at the Python extension level.

**Sources:** [py/Cargo.toml:13-35](), [py/Cargo.toml:58-62]()

## Build and Release Configuration

### Optimization Profiles

The workspace defines specific profiles to balance compilation speed and execution performance:

- **`release-lto`**: Used for production binaries. Enables Link-Time Optimization (`lto = true`) and sets `codegen-units = 1` for maximum optimization. [Cargo.toml:129-132]()
- **`wasm-dev`**: A specialized debug profile for WASM targets that enables `opt-level = 1` to prevent "too many locals" errors during development. [Cargo.toml:137-140]()
- **`wasm-release-lto`**: Optimized WASM profile using `opt-level = "z"` (size optimization) and `panic = "abort"`. [Cargo.toml:141-146]()

### CI and Target Support

The project maintains a rigorous CI matrix across 11+ configurations including:
- Architecture: `x86_64`, `i686` (32-bit), `aarch64`. [.github/workflows/tests.yaml:16-28]()
- OS: `ubuntu-latest`, `macos-latest`, `windows-latest`. [.github/workflows/tests.yaml:31-100]()
- Toolchains: `msrv` (1.91.0), `stable`, `nightly`. [.github/workflows/tests.yaml:30-55]()

**Sources:** [.github/workflows/tests.yaml:13-134]()

### Code Entity Association

The following diagram bridges the high-level crate names to their primary code entry points and build artifacts.

```mermaid
graph LR
    subgraph "Crate: yara-x-cli"
        CLI_CODE["src/main.rs"] -- builds --> YR_EXE["yr (binary)"]
    end

    subgraph "Crate: yara-x-capi"
        CAPI_CODE["src/lib.rs"] -- cbindgen --> HEADER["yara_x.h"]
        CAPI_CODE -- rustc --> LIB_DLL["yara_x_capi.dll / .so"]
    end

    subgraph "Crate: yara-x-py"
        PY_CODE["src/lib.rs"] -- maturin --> WHEEL["yara_x.whl"]
    end

    subgraph "Crate: yara-x (Core)"
        LIB_ENTRY["src/lib.rs"]
        COMPILER["src/compiler/mod.rs"]
        SCANNER["src/scanner/mod.rs"]
    end

    YR_EXE -.-> LIB_ENTRY
    LIB_DLL -.-> LIB_ENTRY
    WHEEL -.-> LIB_ENTRY
```

**Sources:** [cli/Cargo.toml:16-17](), [capi/Cargo.toml:53-56](), [py/Cargo.toml:13-16](), [lib/Cargo.toml:2-5]()

---

# Page: Module System

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ModuleDeveloperGuide.md](docs/ModuleDeveloperGuide.md)
- [examples/custom-module/Cargo.lock](examples/custom-module/Cargo.lock)
- [examples/custom-module/Cargo.toml](examples/custom-module/Cargo.toml)
- [examples/custom-module/build.rs](examples/custom-module/build.rs)
- [examples/custom-module/proto/foobar.proto](examples/custom-module/proto/foobar.proto)
- [examples/custom-module/src/lib.rs](examples/custom-module/src/lib.rs)
- [examples/custom-module/tests/integration.rs](examples/custom-module/tests/integration.rs)
- [lib/src/modules/mod.rs](lib/src/modules/mod.rs)
- [lib/src/modules/protos/dotnet.proto](lib/src/modules/protos/dotnet.proto)
- [lib/src/modules/protos/elf.proto](lib/src/modules/protos/elf.proto)
- [lib/src/modules/protos/macho.proto](lib/src/modules/protos/macho.proto)
- [lib/src/modules/protos/pe.proto](lib/src/modules/protos/pe.proto)
- [lib/src/modules/protos/test_proto2.proto](lib/src/modules/protos/test_proto2.proto)
- [lib/src/modules/protos/test_proto3.proto](lib/src/modules/protos/test_proto3.proto)
- [lib/src/modules/protos/yara.proto](lib/src/modules/protos/yara.proto)
- [lib/src/modules/test_proto2/tests/mod.rs](lib/src/modules/test_proto2/tests/mod.rs)
- [lib/src/modules/tests.rs](lib/src/modules/tests.rs)
- [lib/src/types/func.rs](lib/src/types/func.rs)
- [lib/src/types/structure.rs](lib/src/types/structure.rs)
- [lib/src/variables.rs](lib/src/variables.rs)
- [ls/src/features/completion.rs](ls/src/features/completion.rs)
- [ls/src/tests/testdata/completion8.response.json](ls/src/tests/testdata/completion8.response.json)
- [ls/src/tests/testdata/signature_help2.response.json](ls/src/tests/testdata/signature_help2.response.json)
- [macros/src/wasm_export.rs](macros/src/wasm_export.rs)
- [proto-json/src/yara.proto](proto-json/src/yara.proto)
- [proto-yaml/build.rs](proto-yaml/build.rs)
- [proto-yaml/src/yara.proto](proto-yaml/src/yara.proto)
- [proto/src/yara.proto](proto/src/yara.proto)

</details>



This document covers YARA-X's extensible module system architecture, which allows analysis capabilities to be added through Protocol Buffer definitions and Rust implementations. The module system provides a framework for creating file format parsers and other analysis tools that integrate seamlessly with the YARA rule engine.

## Architecture Overview

The YARA-X module system uses Protocol Buffers as the interface definition language, with automatic code generation and runtime integration. This design ensures type safety, consistent serialization, and seamless integration with the core engine.

### Module System Components

```mermaid
graph TB
    subgraph "Definition Phase"
        A[".proto files"]
        B["yara.proto<br/>ModuleOptions"]
        C["FieldOptions<br/>EnumOptions"]
    end
    
    subgraph "Build Phase"
        D["lib/build.rs<br/>generate_module_files()"]
        E["protobuf_codegen::Codegen"]
        F["lib/src/modules/mod.rs<br/>protos submodule"]
    end
    
    subgraph "Runtime Phase"
        G["Struct::from_proto_descriptor_and_msg()"]
        H["RegisteredModule trait"]
        I["ScanContext"]
    end
    
    subgraph "Integration"
        J["WASM Runtime"]
        K["#[module_export] functions"]
        L["Rule Compilation"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    F --> G
    G --> H
    H --> I
    H --> J
    K --> J
    I --> L
    
    style D fill:#e1f5fe
    style G fill:#e1f5fe
```

**Module Lifecycle Flow**

The module system processes definitions through three distinct phases: definition using Protocol Buffers, build-time code generation via a custom pipeline, and runtime registration using the `inventory` crate for dynamic discovery.

Sources: [lib/src/modules/mod.rs:1-12](), [lib/src/modules/mod.rs:39-63](), [lib/src/types/structure.rs:124-141](), [proto/src/yara.proto:10-15]()

### Protocol Buffer Integration

The system uses standardized protobuf options to control module generation, field behavior, and integration with the YARA compiler.

```mermaid
graph LR
    subgraph "Module Definition [yara.proto]"
        A["ModuleOptions"]
        B["name: string"]
        C["root_message: string"]
        D["cargo_feature: string"]
    end
    
    subgraph "Field Annotations"
        F["FieldOptions"]
        G["name: string"]
        H["ignore: bool"]
        I["fmt: string"]
        J["acl: AclEntry[]"]
    end
    
    subgraph "Generated Code"
        K["lib/src/modules/mod.rs"]
        L["protos::generated"]
        M["Rust protobuf types"]
    end
    
    A --> B
    A --> C
    A --> D
    F --> G
    F --> H
    F --> I
    F --> J
    
    A --> K
    A --> L
    F --> M
```

**Protocol Buffer Configuration System**

Module developers define their data structures in `.proto` files. The `yara.module_options` [proto/src/yara.proto:10-14]() extension identifies a proto file as a YARA module and specifies its root message and associated Cargo feature.

Sources: [proto/src/yara.proto:10-104](), [lib/src/modules/mod.rs:6-12](), [lib/src/modules/protos/pe.proto:7-11]()

## Build-Time Code Generation

The module system uses a build-time pipeline to automatically include generated Rust code and register modules.

### Module Registration

Modules are registered using the `register_module!` macro, which utilizes the `inventory` crate to collect all implementations of the `RegisteredModule` trait at link time.

```rust
// Example registration in a module's Rust implementation
register_module!("my_module", MyModuleProto, main);
```

Sources: [lib/src/modules/mod.rs:111-148](), [lib/src/modules/mod.rs:151-155]()

### The Proto-to-Rust Pipeline

1.  **Parsing**: The build script identifies `.proto` files containing `yara.module_options`.
2.  **Codegen**: `protobuf_codegen` generates Rust structs for the protobuf messages.
3.  **Inclusion**: `lib/src/modules/mod.rs` includes the generated code based on the `generate-proto-code` feature flag.

Sources: [lib/src/modules/mod.rs:6-12](), [lib/src/modules/protos/test_proto2.proto:22-40]()

## Runtime Structure Creation

At runtime, the module system converts Protocol Buffer definitions into YARA-accessible structures using the `Struct` type system. This allows YARA rules to access module data using standard dot notation (e.g., `pe.entry_point`).

### Structure Conversion Process

The `Struct::from_proto_descriptor_and_msg` function [lib/src/types/structure.rs:122-123]() is the primary entry point for converting a protobuf message into a YARA `Struct`.

```mermaid
graph TB
    subgraph "Input"
        A["MessageDescriptor"]
        B["MessageDyn (Data)"]
    end
    
    subgraph "Processing"
        D["Struct::from_proto_descriptor_and_msg()"]
        E["Field Mapping"]
        F["Enum Processing"]
        G["Method/Function Lookup"]
    end
    
    subgraph "Field Types [RuntimeFieldType]"
        H["Singular"]
        I["Repeated (Array)"]
        J["Map"]
    end
    
    subgraph "Output"
        K["Struct"]
        L["StructField"]
        M["TypeValue"]
    end
    
    A --> D
    B --> D
    D --> E
    D --> F
    D --> G
    E --> H
    E --> I
    E --> J
    K --> L
    L --> M
```

Sources: [lib/src/types/structure.rs:328-449](), [lib/src/types/structure.rs:94-108](), [lib/src/types/structure.rs:757-795]()

### Type Mapping

Protobuf types are mapped to YARA's internal `TypeValue` system:

| Protobuf Type | YARA Type | Notes |
| :--- | :--- | :--- |
| `int32`, `int64`, `uint32`, `uint64` | `Integer` | Supports hex formatting via `fmt = "x"` |
| `float`, `double` | `Float` | |
| `bool` | `Bool` | |
| `string`, `bytes` | `String` | Supports `lowercase = true` option |
| `enum` | `Integer` | Mapped to enum constant values |
| `message` | `Struct` | Recursive conversion |
| `repeated` | `Array` | |
| `map<K, V>` | `Map` | |

Sources: [lib/src/types/structure.rs:757-795](), [lib/src/modules/protos/test_proto2.proto:63-162]()

## Field Options and Access Control

The module system provides extensive field-level configuration through Protocol Buffer options defined in `yara.proto`.

### Access Control List (ACL) System

The ACL system allows restricting field access based on compiler features. If a rule uses a field without the required feature enabled via `Compiler::enable_feature`, a compilation error is raised.

```mermaid
graph TB
    subgraph "ACL Definition [AclEntry]"
        A["accept_if: Vec<String>"]
        B["reject_if: Vec<String>"]
        C["error_title: String"]
        D["error_label: String"]
    end
    
    subgraph "Code Entities"
        E["lib/src/types/structure.rs::AclEntry"]
        F["proto/src/yara.proto::AclEntry"]
    end
    
    A & B & C & D --- E
    E --- F
```

Sources: [lib/src/types/structure.rs:25-74](), [proto/src/yara.proto:106-136](), [lib/src/modules/protos/test_proto2.proto:181-200]()

### Deprecation Notices

Fields can be marked as deprecated using the `deprecation_notice` option. This produces a compiler warning and can suggest a replacement.

Sources: [lib/src/types/structure.rs:77-91](), [proto/src/yara.proto:138-168](), [lib/src/modules/protos/pe.proto:95-99]()

## Module Developer Guide

To implement a new module in YARA-X:

1.  **Define the Proto**: Create a `.proto` file in `lib/src/modules/protos/`.
    *   Set `option (yara.module_options)`.
    *   Define the `root_message`.
2.  **Implement the Main Function**: Create a Rust function with the signature `fn main(data: &[u8], meta: Option<&[u8]>) -> Result<MyModuleProto, ModuleError>`.
    *   This function parses the input `data` and populates the protobuf struct.
3.  **Register the Module**: Use `register_module!` in the module's Rust file.
4.  **Export Functions (Optional)**: Use the `#[module_export]` macro to make Rust functions callable from YARA rules.
    *   Functions must use supported types (e.g., `i64`, `RuntimeString`, `Option<T>`).
    *   Names are mangled to include type information for overloading support.

### Function Mangling

YARA-X uses a mangling scheme to support function overloading and type safety in the WASM runtime. A mangled name follows the format: `func_name@arg1:type,arg2:type@return_type`.

Sources: [lib/src/types/func.rs:12-81](), [macros/src/wasm_export.rs:17-182]()

### Testing Modules

Modules are tested using "golden files". The test suite decodes `*.in.zip` files (containing Intel HEX encoded binaries), runs the module, and compares the output (serialized as YAML) against a `*.out` file.

Sources: [lib/src/modules/tests.rs:65-174]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capi/include/yara_x.h](capi/include/yara_x.h)
- [capi/src/compiler.rs](capi/src/compiler.rs)
- [capi/src/lib.rs](capi/src/lib.rs)
- [capi/src/scanner.rs](capi/src/scanner.rs)
- [capi/src/tests.rs](capi/src/tests.rs)
- [go/compiler.go](go/compiler.go)
- [go/compiler_test.go](go/compiler_test.go)
- [go/example_test.go](go/example_test.go)
- [go/go.mod](go/go.mod)
- [go/go.sum](go/go.sum)
- [go/main.go](go/main.go)
- [go/scanner.go](go/scanner.go)
- [go/scanner_test.go](go/scanner_test.go)
- [js-wasm/README.md](js-wasm/README.md)
- [js-wasm/src/lib.rs](js-wasm/src/lib.rs)
- [py/src/lib.rs](py/src/lib.rs)
- [py/tests/test_api.py](py/tests/test_api.py)
- [py/yara_x.pyi](py/yara_x.pyi)

</details>



This document describes the language bindings available for the YARA-X library. YARA-X provides bindings for various programming languages, allowing developers to integrate YARA-X functionality into applications written in these languages. Currently, YARA-X offers four official language bindings:

- C API (for C/C++ applications)
- Python bindings
- Go bindings
- JavaScript/WASM bindings (for browser and Node.js)

These bindings make it possible to compile and execute YARA rules, scan files and memory for patterns, and access all the functionality of YARA-X from your preferred programming environment.

## Architecture Overview

YARA-X follows a hub-and-spoke architecture with the Rust core at the center and language bindings that provide access from different programming languages. The C API (`yara-x-capi`) serves as the foundation layer for native integrations, while the JavaScript/WASM bindings (`yara-x-js-wasm`) provide a specialized interface for web environments.

### Integration Architecture

```mermaid
graph TD
    subgraph "Rust Core (yara-x)"
        A["yara_x::Compiler"]
        B["yara_x::Scanner"] 
        C["yara_x::Rules"]
        D["yara_x::ScanResults"]
    end
    
    subgraph "C API Layer (yara-x-capi)"
        E["YRX_COMPILER"]
        F["YRX_SCANNER"]
        G["YRX_RULES"]
        H["yrx_compile()"]
    end

    subgraph "WASM Layer (yara-x-js-wasm)"
        W["wasm-bindgen Bridge"]
    end
    
    subgraph "Language Bindings"
        I["Python: yara_x.Compiler"]
        J["Python: yara_x.Scanner"]
        K["Go: yara_x.Compiler"]
        L["Go: yara_x.Scanner"]
        JS["JS: @virustotal/yara-x"]
    end
    
    subgraph "External Integration"
        M["C/C++ Apps"]
        N["Python Scripts"]
        O["Go Programs"]
        P["Web/Node.js"]
    end
    
    A --> E
    B --> F
    C --> G
    
    E --> I
    F --> J
    E --> K
    F --> L
    
    A --> W
    W --> JS
    
    E --> M
    F --> M
    
    I --> N
    J --> N
    K --> O
    L --> O
    JS --> P
```

### Core API Components

All language bindings expose these primary components with consistent functionality:

| Component | C API | Python | Go | JavaScript | Purpose |
|-----------|-------|--------|----|------------|---------| 
| **Compiler** | `YRX_COMPILER` | `yara_x.Compiler` | `yara_x.Compiler` | `Compiler` | Compiles YARA rules from source |
| **Rules** | `YRX_RULES` | `yara_x.Rules` | `yara_x.Rules` | `Rules` | Contains compiled rules |
| **Scanner** | `YRX_SCANNER` | `yara_x.Scanner` | `yara_x.Scanner` | `Scanner` | Scans data with rules |

Sources: [capi/include/yara_x.h:93-106](), [py/src/lib.rs:322-332](), [go/main.go:133-134](), [js-wasm/src/lib.rs:27-29]()

## C API

The C API provides a C-compatible interface to the YARA-X library, allowing its use in C/C++ applications or as a foundation for bindings in other languages.

### C API Entity Mapping

```mermaid
classDiagram
    class "YRX_COMPILER" {
        +yrx_compiler_create(flags)
        +yrx_compiler_add_source(src)
        +yrx_compiler_build() YRX_RULES
    }
    
    class "YRX_RULES" {
        +yrx_rules_serialize()
        +yrx_rules_deserialize()
        +yrx_rules_destroy()
    }
    
    class "YRX_SCANNER" {
        +yrx_scanner_create(rules)
        +yrx_scanner_scan(data, len)
        +yrx_scanner_set_timeout()
        +yrx_scanner_on_matching_rule()
    }
    
    class "YRX_RULE" {
        +yrx_rule_identifier()
        +yrx_rule_namespace()
    }
    
    YRX_COMPILER --> YRX_RULES : builds
    YRX_RULES --> YRX_SCANNER : used by
    YRX_SCANNER --> YRX_RULE : reports via callback
```

### Key Function Categories

| Category | Key Functions | Purpose |
|----------|---------------|---------|
| **Compilation** | `yrx_compiler_create`, `yrx_compiler_add_source`, `yrx_compiler_build` | Create and compile YARA rules [capi/src/compiler.rs:79-149]() |
| **Scanning** | `yrx_scanner_create`, `yrx_scanner_scan`, `yrx_scanner_set_timeout` | Scan data with rules [capi/src/scanner.rs:122-200]() |
| **Globals** | `yrx_scanner_set_global_int`, `yrx_scanner_set_global_bool` | Set runtime variables [capi/src/scanner.rs:260-310]() |

The C API follows a strict ownership model where `*_create` functions return pointers that must be freed by corresponding `*_destroy` functions. Error messages are handled via a thread-local state accessible through `yrx_last_error()` [capi/src/lib.rs:119-176]().

Sources: [capi/include/yara_x.h:55-85](), [capi/src/lib.rs:218-234](), [capi/src/scanner.rs:107-111]()

## Python Bindings

The Python bindings use **PyO3** to provide a high-level interface. It includes specialized support for Pythonic features like dictionary-to-JSON conversion for global variables [py/src/lib.rs:45-55]().

### Implementation Details

- **Memory Management**: The `Scanner` class holds a `Py<Rules>` reference to ensure the underlying compiled rules are not garbage collected while the scanner is active [py/src/lib.rs:322-332]().
- **IO Integration**: Uses `PyReader` and `PyWriter` to bridge Python file-like objects (e.g., `io.BytesIO`) to Rust's `Read` and `Write` traits [py/src/lib.rs:208-217]().
- **Formatting**: Exposes the `yara-x-fmt` crate via the `Formatter` class [py/src/lib.rs:107-110]().

### Example Usage
```python
import yara_x
compiler = yara_x.Compiler()
compiler.add_source('rule test { condition: true }')
rules = compiler.build()
matches = rules.scan(b'data')
```

Sources: [py/src/lib.rs:9-13](), [py/src/lib.rs:107-175](), [py/tests/test_api.py:118-124]()

## Go Bindings

The Go bindings utilize **cgo** to interface with the C API. It provides a Go-idiomatic experience with support for `io.Reader`/`io.Writer` for rule serialization [go/main.go:107-110]().

### CGO and Memory Safety

```mermaid
sequenceDiagram
    participant Go as Go Runtime
    participant CGO as CGO Bridge
    participant CAPI as YARA-X C API
    
    Go->>CGO: NewScanner(rules)
    CGO->>CAPI: yrx_scanner_create()
    CAPI-->>CGO: *YRX_SCANNER
    Go->>Go: cgo.NewHandle(scanner)
    Go->>CGO: yrx_scanner_on_matching_rule(callback, handle)
    Note right of CAPI: Stores Go handle for callbacks
```

- **Finalizers**: Go objects like `Scanner` and `Rules` use `runtime.SetFinalizer` to automatically call C-side destroy functions when the Go GC collects the objects [go/scanner.go:103](), [go/main.go:208]().
- **Thread Locking**: Functions that access thread-local C error state use `runtime.LockOSThread()` to ensure consistency [go/main.go:123-124]().
- **JSON Globals**: Supports passing Go maps and slices as global variables by marshaling them to JSON for the engine [go/scanner.go:166-173]().

Sources: [go/main.go:1-6](), [go/compiler.go:130-143](), [go/scanner.go:41-57]()

## JavaScript/WASM Bindings

The JavaScript bindings are implemented using `wasm-bindgen` and `js-sys`, targeting both web browsers and Node.js.

### WASM Architecture
The `js-wasm` crate wraps the core Rust `Compiler`, `Rules`, and `Scanner` structs into WASM-compatible classes. Because WASM memory is managed manually, the JS API provides explicit `free()` methods for each class [js-wasm/README.md]().

- **Target**: `@virustotal/yara-x` npm package.
- **Functionality**: Provides full rule compilation and scanning capabilities directly in the browser, powering the YARA-X Playground.

Sources: [js-wasm/src/lib.rs:1-30](), [js-wasm/README.md]()

## Language Bindings Feature Comparison

| Feature | C API | Python | Go | JS/WASM |
| :--- | :--- | :--- | :--- | :--- |
| **Namespace Support** | Yes | Yes | Yes | Yes |
| **Global Variables** | Yes | Yes | Yes | Yes |
| **Serialization** | `YRX_BUFFER` | `bytes`/File | `io.Writer` | `Uint8Array` |
| **Parallel Scanning** | Manual threads | GIL-bound* | Goroutines | Web Workers |
| **Formatting** | No | Yes | No | No |

*\*Python bindings release the GIL during the actual scanning phase in the Rust core.*

Sources: [capi/src/lib.rs:218-234](), [py/src/lib.rs:168-175](), [go/scanner.go:85-89](), [go/main.go:146-150]()

---

# Page: Core Engine

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/src/compiler/atoms/mod.rs](lib/src/compiler/atoms/mod.rs)
- [lib/src/compiler/atoms/quality.rs](lib/src/compiler/atoms/quality.rs)
- [lib/src/compiler/context.rs](lib/src/compiler/context.rs)
- [lib/src/compiler/emit.rs](lib/src/compiler/emit.rs)
- [lib/src/compiler/errors.rs](lib/src/compiler/errors.rs)
- [lib/src/compiler/ir/ast2ir.rs](lib/src/compiler/ir/ast2ir.rs)
- [lib/src/compiler/ir/mod.rs](lib/src/compiler/ir/mod.rs)
- [lib/src/compiler/mod.rs](lib/src/compiler/mod.rs)
- [lib/src/compiler/rules.rs](lib/src/compiler/rules.rs)
- [lib/src/compiler/tests/mod.rs](lib/src/compiler/tests/mod.rs)
- [lib/src/lib.rs](lib/src/lib.rs)
- [lib/src/models.rs](lib/src/models.rs)
- [lib/src/re/fast/fastvm.rs](lib/src/re/fast/fastvm.rs)
- [lib/src/re/fast/instr.rs](lib/src/re/fast/instr.rs)
- [lib/src/re/thompson/compiler.rs](lib/src/re/thompson/compiler.rs)
- [lib/src/re/thompson/instr.rs](lib/src/re/thompson/instr.rs)
- [lib/src/re/thompson/pikevm.rs](lib/src/re/thompson/pikevm.rs)
- [lib/src/re/thompson/tests.rs](lib/src/re/thompson/tests.rs)
- [lib/src/scanner/blocks.rs](lib/src/scanner/blocks.rs)
- [lib/src/scanner/context.rs](lib/src/scanner/context.rs)
- [lib/src/scanner/matches.rs](lib/src/scanner/matches.rs)
- [lib/src/scanner/mod.rs](lib/src/scanner/mod.rs)
- [lib/src/scanner/tests.rs](lib/src/scanner/tests.rs)
- [lib/src/tests/mod.rs](lib/src/tests/mod.rs)
- [lib/src/tests/testdata/jumps.bin](lib/src/tests/testdata/jumps.bin)
- [lib/src/wasm/builder.rs](lib/src/wasm/builder.rs)
- [lib/src/wasm/mod.rs](lib/src/wasm/mod.rs)

</details>



The core engine is the foundational layer of YARA-X that handles the complete lifecycle of YARA rules from source code to execution. It encompasses three primary subsystems: parsing YARA source code into abstract syntax trees, compiling rules into optimized executable form, and scanning data for pattern matches using the compiled rules.

For information about specific file format modules and extensibility, see [Module System](#3). For details about user-facing interfaces and APIs, see [User Interfaces](#4).

## Architecture Overview

The core engine follows a pipeline architecture where YARA source code flows through distinct processing stages. Each stage transforms the data into a form more suitable for the next stage, ultimately producing executable rules that can efficiently scan data.

```mermaid
graph TD
    subgraph "Core Engine Pipeline"
        A["SourceCode"] --> B["Parser"]
        B --> C["AST"] 
        C --> D["Compiler"]
        D --> E["IR"]
        E --> F["WASM Code Generator"]
        F --> G["Rules"]
        G --> H["Scanner"]
        H --> I["ScanResults"]
    end
    
    subgraph "Key Data Structures"
        J["Pattern"]
        K["Expr"]
        L["PatternMatches"]
        M["ScanContext"]
    end
    
    D --> J
    E --> K
    H --> L
    H --> M
```

Sources: [lib/src/compiler/mod.rs:1-50](), [lib/src/scanner/mod.rs:1-40](), [lib/src/compiler/ir/mod.rs:1-30]()

## Component Architecture

The core engine consists of three main components that work together to process YARA rules and scan data. The `Compiler` manages the frontend and middle-end, while the `Scanner` handles the backend execution and pattern matching.

```mermaid
graph TB
    subgraph "Compiler Component"
        A["Compiler"] --> B["Parser"]
        A --> C["IR Builder"]
        A --> D["WasmModuleBuilder"]
        A --> E["PatternInRule"]
        
        B --> F["yara_x_parser::Parser"]
        C --> G["IR"]
        D --> H["walrus::Module"]
        E --> I["Pattern"]
    end
    
    subgraph "Scanner Component" 
        J["Scanner"] --> K["ScanContext"]
        J --> L["MatchTracker"]
        J --> M["WasmState"]
        
        K --> N["RuntimeObject"]
        L --> O["PatternMatches"]
        M --> P["wasm::runtime::Store"]
    end
    
    subgraph "Shared Data"
        Q["Rules"]
        R["StringPool[IdentId]"]
        S["BStringPool[LiteralId]"]
        T["StringPool[RegexId]"]
    end
    
    A --> Q
    Q --> J
    Q --> R
    Q --> S  
    Q --> T
```

Sources: [lib/src/compiler/mod.rs:211-230](), [lib/src/scanner/mod.rs:191-203](), [lib/src/compiler/rules.rs:52-158](), [lib/src/scanner/context.rs:94-170]()

## Subsystems

### Parser
The parser is responsible for converting YARA source code into an Abstract Syntax Tree (AST). It handles lexical analysis using a `logos`-based tokenizer and structural analysis through a recursive descent parser. It also performs error recovery to provide multiple diagnostics in a single pass.

For details, see [Parser](#2.1).

### Compiler
The `Compiler` struct is the main entry point for turning YARA rules into an executable format. It manages namespaces, symbol tables for variable resolution, and the transformation of AST nodes into an Intermediate Representation (IR). It also handles pattern atomization and builds the Aho-Corasick automaton used during scanning.

For details, see [Compiler](#2.2).

### Scanner
The `Scanner` executes the compiled rules against target data. It utilizes a WASM runtime to evaluate rule conditions and a pattern matching engine to find string occurrences. The scanner supports block-based scanning for large files and includes a heartbeat mechanism for timeouts.

For details, see [Scanner](#2.3).

### Regular Expression Engine
YARA-X includes a custom regular expression engine designed for high-performance scanning. It compiles regexes into a Thompson NFA and executes them using either a `PikeVM` for full feature support or a `FastVM` for optimized matching. It also performs atom extraction to allow the Aho-Corasick engine to pre-filter potential matches.

For details, see [Regular Expression Engine](#2.4).

### Intermediate Representation (IR)
The IR serves as a bridge between the high-level AST and the low-level WASM bytecode. During IR generation, the engine performs constant folding, type checking, and various optimizations like loop-invariant code motion (hoisting). The IR is represented as a tree of `Expr` nodes that carry semantic and type information.

For details, see [Intermediate Representation](#2.5).

## Data Flow: Compilation

The compilation process transforms YARA source code through multiple representations.

```mermaid
flowchart TD
    A["SourceCode"] --> B["Parser::into_ast"]
    B --> C["AST Nodes"]
    C --> D["ast2ir::rule_condition_from_ast"]
    D --> E["IR Tree"]
    E --> F["emit::emit_rule_condition"]
    F --> G["WASM Instructions"]
    G --> H["WasmModuleBuilder::build"]
    H --> I["wasm::runtime::Module"]
    
    C --> J["patterns_from_ast"]
    J --> K["Pattern Processing"]
    K --> L["Aho-Corasick Build"]
    
    E --> M["Constant Folding"]
    
    I --> P["Rules Struct"]
    L --> P
    M --> P
```

Sources: [lib/src/compiler/mod.rs:541-608](), [lib/src/compiler/ir/ast2ir.rs:55-86](), [lib/src/compiler/emit.rs:1-7](), [lib/src/compiler/rules.rs:52-100]()

## Data Flow: Scanning

The scanning process uses compiled `Rules` to search for patterns and evaluate rule conditions.

```mermaid
flowchart TD
    A["Scanner::scan"] --> B["ScanContext"]
    B --> C["Aho-Corasick Search"]
    C --> D["Match Confirmation"]
    D --> E["WASM execution (main)"]
    E --> F["rule_match callback"]
    F --> G["ScanResults"]
    
    H["Rules::ac"] --> C
    I["Rules::wasm_mod"] --> E
    
    C --> J["SubPatternAtom"]
    J --> K["MatchTracker"]
    K --> D
```

Sources: [lib/src/scanner/mod.rs:191-230](), [lib/src/scanner/context.rs:65-71](), [lib/src/wasm/mod.rs:8-16]()

## Key Data Structures

### Compiler Types

| Type | Purpose | Location |
|------|---------|----------|
| `Compiler` | Main compilation orchestrator | [lib/src/compiler/mod.rs:211]() |
| `SourceCode` | Input source code with origin tracking | [lib/src/compiler/mod.rs:110]() |
| `CompileContext` | State maintained during AST to IR conversion | [lib/src/compiler/context.rs:21]() |
| `PatternInRule` | Metadata for a pattern within a specific rule | [lib/src/compiler/ir/mod.rs:105]() |

### Scanner Types

| Type | Purpose | Location |
|------|---------|----------|
| `Scanner` | High-level API for scanning data | [lib/src/scanner/mod.rs:191]() |
| `ScanContext` | Per-scan state including WASM store and object handles | [lib/src/scanner/context.rs:94]() |
| `MatchTracker` | Tracks unconfirmed and confirmed pattern matches | [lib/src/scanner/context.rs:65]() |
| `WasmState` | Encapsulates WASM instance and memory access | [lib/src/scanner/context.rs:75]() |
| `Match` | Represents a single occurrence of a pattern | [lib/src/scanner/matches.rs:20]() |

### Shared Types

| Type | Purpose | Location |
|------|---------|----------|
| `Rules` | The final compiled output containing WASM and patterns | [lib/src/compiler/rules.rs:52]() |
| `RuleInfo` | Metadata about a compiled rule (name, namespace) | [lib/src/compiler/rules.rs:91]() |
| `WasmSymbols` | Set of walrus FunctionIds for WASM imports | [lib/src/wasm/builder.rs:12]() |

Sources: [lib/src/compiler/mod.rs:1-500](), [lib/src/scanner/mod.rs:1-300](), [lib/src/compiler/rules.rs:1-150]()

---

# Page: Parser

# Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/commands/debug.rs](cli/src/commands/debug.rs)
- [lib/src/compiler/ir/dfs.rs](lib/src/compiler/ir/dfs.rs)
- [lib/src/compiler/ir/hex2hir.rs](lib/src/compiler/ir/hex2hir.rs)
- [lib/src/compiler/ir/tests/mod.rs](lib/src/compiler/ir/tests/mod.rs)
- [lib/src/compiler/tests/testdata/warnings/35.in](lib/src/compiler/tests/testdata/warnings/35.in)
- [lib/src/compiler/tests/testdata/warnings/35.out](lib/src/compiler/tests/testdata/warnings/35.out)
- [lib/src/compiler/tests/testdata/warnings/43.in](lib/src/compiler/tests/testdata/warnings/43.in)
- [lib/src/compiler/tests/testdata/warnings/43.out](lib/src/compiler/tests/testdata/warnings/43.out)
- [lib/src/compiler/tests/testdata/warnings/no_warnings.in](lib/src/compiler/tests/testdata/warnings/no_warnings.in)
- [lib/src/re/hir.rs](lib/src/re/hir.rs)
- [parser/src/ast/ascii_tree.rs](parser/src/ast/ascii_tree.rs)
- [parser/src/ast/cst2ast.rs](parser/src/ast/cst2ast.rs)
- [parser/src/ast/dfs.rs](parser/src/ast/dfs.rs)
- [parser/src/ast/mod.rs](parser/src/ast/mod.rs)
- [parser/src/cst/mod.rs](parser/src/cst/mod.rs)
- [parser/src/cst/tests.rs](parser/src/cst/tests.rs)
- [parser/src/lib.rs](parser/src/lib.rs)
- [parser/src/parser/mod.rs](parser/src/parser/mod.rs)
- [parser/src/parser/tests/mod.rs](parser/src/parser/tests/mod.rs)
- [parser/src/parser/tests/testdata/for-2.ast](parser/src/parser/tests/testdata/for-2.ast)
- [parser/src/parser/tests/testdata/multi-error.ast](parser/src/parser/tests/testdata/multi-error.ast)
- [parser/src/parser/tests/testdata/multi-error.cst](parser/src/parser/tests/testdata/multi-error.cst)
- [parser/src/parser/tests/testdata/multi-error.cststream](parser/src/parser/tests/testdata/multi-error.cststream)
- [parser/src/parser/tests/testdata/multi-error.in](parser/src/parser/tests/testdata/multi-error.in)
- [parser/src/parser/tests/testdata/of-1.ast](parser/src/parser/tests/testdata/of-1.ast)
- [parser/src/tokenizer/mod.rs](parser/src/tokenizer/mod.rs)
- [parser/src/tokenizer/tokens.rs](parser/src/tokenizer/tokens.rs)

</details>



The Parser system is responsible for converting YARA source code into structured syntax trees that can be processed by the compiler. It implements a handwritten [PEG](https://en.wikipedia.org/wiki/Parsing_expression_grammar) parser that transforms a stream of tokens into either a Concrete Syntax Tree (CST) or Abstract Syntax Tree (AST). The parser is error-tolerant, capable of recovering from syntax errors and continuing to parse the remaining code.

Sources: [parser/src/parser/mod.rs:1-16]()

## Architecture Overview

The parser follows a multi-stage pipeline architecture where source code flows through tokenization, parsing, and tree construction phases.

```mermaid
flowchart TD
    Source["Source Code (bytes)"] --> Tokenizer["Tokenizer"]
    Tokenizer --> TokenStream["TokenStream"]
    TokenStream --> ParserImpl["ParserImpl"]
    ParserImpl --> EventStream["Event Stream (Iterator)"]
    EventStream --> CST["Concrete Syntax Tree (CST)"]
    EventStream --> AST["Abstract Syntax Tree (AST)"]
    
    subgraph "parser/src/parser/mod.rs"
        Parser["Parser<'src>"]
        ParserImpl
    end

    subgraph "parser/src/tokenizer/mod.rs"
        Tokenizer
    end

    subgraph "parser/src/ast/cst2ast.rs"
        Builder["Builder"]
    end
    
    EventStream -- "Builder::new()" --> Builder
    Builder -- "build_ast()" --> AST
```

**Parser Pipeline Architecture**

Sources: [parser/src/parser/mod.rs:1-16](), [parser/src/parser/mod.rs:38-48](), [parser/src/ast/cst2ast.rs:32-55]()

## Core Components

### Parser Interface

The `Parser<'src>` struct serves as the main entry point for parsing operations. It wraps the internal `ParserImpl` and provides methods to convert source code into different tree representations.

```mermaid
classDiagram
    class Parser {
        +parser: ParserImpl
        +new(source: &[u8]) Parser
        +source() &[u8]
        +into_ast() AST
        +try_into_cst() Result~CST, Utf8Error~
    }
    
    class ParserImpl {
        +tokens: TokenStream
        +output: SyntaxStream
        +state: State
        +expected_token_errors: FxHashMap
        +fuel: usize
    }
    
    class TokenStream {
        +tokenizer: Tokenizer
        +peek_token(index: usize) Option~Token~
        +next_token() Option~Token~
    }
    
    Parser --> ParserImpl
    ParserImpl --> TokenStream
    TokenStream --> Tokenizer
```

**Core Parser Components**

The `Parser` can produce different outputs:
- `AST<'src>`: Processed syntax tree with operator precedence applied. [parser/src/parser/mod.rs:65-67]()
- `CST`: Lossless syntax tree preserving all source details (including whitespace and comments). [parser/src/parser/mod.rs:75-77]()
- `CSTStream`: A stream of events (`Event::Begin`, `Event::End`, `Event::Token`, `Event::Error`). [parser/src/cst/mod.rs:34-80]()

Sources: [parser/src/parser/mod.rs:38-77](), [parser/src/parser/mod.rs:111-120]()

### Parser Implementation

The `ParserImpl<'src>` struct contains the core parsing logic. It implements an iterator that produces `Event` instances.

| Field | Type | Purpose |
|-------|------|---------|
| `tokens` | `TokenStream<'src>` | Input token stream from tokenizer. [parser/src/parser/mod.rs:113]() |
| `output` | `SyntaxStream` | Output event stream for CST construction. [parser/src/parser/mod.rs:116]() |
| `state` | `State` | Current parser state (OK, Failure, OutOfFuel, etc.). [parser/src/parser/mod.rs:119]() |
| `opt_depth` | `usize` | Depth in optional grammar branches. [parser/src/parser/mod.rs:127]() |
| `expected_token_errors` | `FxHashMap` | Tracks expected vs actual tokens for error reporting. [parser/src/parser/mod.rs:173]() |
| `fuel` | `usize` | Prevents infinite recursion on malformed input. [parser/src/parser/mod.rs:206]() |

Sources: [parser/src/parser/mod.rs:94-214]()

## Tokenizer Modes

The `Tokenizer` supports three modes, controlled by the parser, to handle context-dependent tokens (e.g., `a0` as an identifier vs. a hex byte).

- **Normal mode**: Standard YARA syntax. [parser/src/tokenizer/mod.rs:27-29]()
- **Hex pattern mode**: Activated after `{` in hex strings. [parser/src/tokenizer/mod.rs:29-31]()
- **Hex jump mode**: Activated after `[` inside a hex pattern. [parser/src/tokenizer/mod.rs:31-32]()

The parser switches modes via `enter_hex_pattern_mode` and `enter_hex_jump_mode`. The tokenizer automatically reverts when closing delimiters (`}`, `]`) are found.

Sources: [parser/src/tokenizer/mod.rs:22-48](), [parser/src/tokenizer/mod.rs:156-170]()

## Error Handling and Recovery

The parser is **error-tolerant**. It uses several mechanisms to handle malformed input:

1.  **Expected Token Tracking**: When an optional branch fails, the parser records what it was looking for in `expected_token_errors`. If a later mandatory branch fails at the same position, it combines these into a "expecting X or Y" error. [parser/src/parser/mod.rs:141-173]()
2.  **Recovery Points**: Methods like `recover()` allow the parser to skip ahead to the next rule declaration or import statement after a failure. [parser/src/ast/cst2ast.rs:167-184]()
3.  **Fuel System**: Every non-terminal production consumes "fuel". If the fuel is exhausted, the parser stops to prevent stack overflows or infinite loops on cyclic grammar errors. [parser/src/parser/mod.rs:206](), [parser/src/parser/mod.rs:835-857]()

Sources: [parser/src/parser/mod.rs:8-12](), [parser/src/parser/mod.rs:141-173](), [parser/src/ast/cst2ast.rs:167-184]()

## Concrete Syntax Tree (CST)

The CST is a lossless representation. It uses `Event` variants to describe the tree structure during construction.

```mermaid
flowchart LR
    E1["Event::Begin { kind: RULE_DECL }"] --> E2["Event::Token { kind: RULE_KW }"]
    E2 --> E3["Event::Token { kind: WHITESPACE }"]
    E3 --> E4["Event::End { kind: RULE_DECL }"]
```

**Example Event Stream for "rule"**

- `Event::Begin` / `Event::End`: Define non-terminal nodes (e.g., `RULE_DECL`, `CONDITION_BLK`). [parser/src/cst/mod.rs:38-42]()
- `Event::Token`: Terminal symbols (keywords, identifiers, whitespace, comments). [parser/src/cst/mod.rs:44]()
- `Event::Error`: Integrated error messages within the tree structure. [parser/src/cst/mod.rs:46]()

Sources: [parser/src/cst/mod.rs:1-13](), [parser/src/cst/mod.rs:38-56]()

## Abstract Syntax Tree (AST)

The AST is a higher-level representation used by the compiler. It is constructed from a `CSTStream` using the `ast::cst2ast::Builder`.

### AST Transformation
The `Builder` processes the event stream and performs:
- **Operator Precedence**: Groups expressions correctly (e.g., `1 + 2 * 3`).
- **N-ary Flattening**: Converts binary operations into N-ary nodes to reduce tree depth (e.g., `a + b + c` becomes a single node with three operands). [parser/src/ast/cst2ast.rs:113-151]()
- **Trivia Removal**: Discards whitespaces and comments. [parser/src/ast/cst2ast.rs:190-205]()

### AST Traversal
The `DFSIter` provides a depth-first search traversal of the AST, emitting `Enter` and `Leave` events for each node. This is used for tasks like collecting pattern identifiers or ASCII tree visualization.

Sources: [parser/src/ast/mod.rs:1-6](), [parser/src/ast/cst2ast.rs:55-110](), [parser/src/ast/dfs.rs:4-13](), [parser/src/ast/ascii_tree.rs:58-84]()

## System Summary Diagram

```mermaid
flowchart TD
    subgraph "Parser Crate"
        T["Tokenizer (logos)"] -- "Token" --> TS["TokenStream"]
        TS -- "peek/next" --> PI["ParserImpl (PEG)"]
        PI -- "Event Stream" --> CS["CSTStream"]
        CS -- "Iterator<Item=Event>" --> B["ast::cst2ast::Builder"]
        B -- "build_ast()" --> AST["AST Struct"]
    end
    
    subgraph "Compiler Crate"
        AST -- "hex_pattern_hir_from_ast" --> HIR["Regex HIR"]
        AST -- "compile()" --> IR["Compiler IR"]
    end
```

Sources: [parser/src/parser/mod.rs:38-48](), [parser/src/ast/cst2ast.rs:32-55](), [lib/src/compiler/ir/hex2hir.rs:11-20]()

---

# Page: Compiler

# Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/src/compiler/context.rs](lib/src/compiler/context.rs)
- [lib/src/compiler/emit.rs](lib/src/compiler/emit.rs)
- [lib/src/compiler/errors.rs](lib/src/compiler/errors.rs)
- [lib/src/compiler/ir/ast2ir.rs](lib/src/compiler/ir/ast2ir.rs)
- [lib/src/compiler/ir/mod.rs](lib/src/compiler/ir/mod.rs)
- [lib/src/compiler/mod.rs](lib/src/compiler/mod.rs)
- [lib/src/compiler/report.rs](lib/src/compiler/report.rs)
- [lib/src/compiler/rules.rs](lib/src/compiler/rules.rs)
- [lib/src/compiler/tests/mod.rs](lib/src/compiler/tests/mod.rs)
- [lib/src/compiler/warnings.rs](lib/src/compiler/warnings.rs)
- [lib/src/lib.rs](lib/src/lib.rs)
- [lib/src/symbols/mod.rs](lib/src/symbols/mod.rs)
- [lib/src/wasm/builder.rs](lib/src/wasm/builder.rs)
- [macros/src/error.rs](macros/src/error.rs)

</details>



The YARA-X compiler transforms YARA source code into compiled rules that can be used for efficient pattern matching and condition evaluation. This page documents the architecture, compilation pipeline, and key components of the compiler system.

## Overview

The YARA-X compiler transforms YARA source code into compiled `Rules` through three primary systems:

1. **IR Generation**: Converts Abstract Syntax Trees into optimizable Intermediate Representation.
2. **WASM Module Creation**: Compiles rule conditions into efficient WebAssembly bytecode.
3. **Pattern Processing**: Extracts atoms and builds Aho-Corasick automata for fast pattern matching.

The core `Compiler` struct orchestrates these systems through its `build()` method, which produces a `Rules` object containing compiled WASM modules, pattern automata, and metadata.

**Compiler Architecture Overview**
```mermaid
flowchart TD
    subgraph "Compiler Struct"
        IR["ir: IR"]
        WasmBuilder["wasm_mod: WasmModuleBuilder"]
        Patterns["patterns: FxHashMap&lt;Pattern, PatternId&gt;"]
        Atoms["atoms: Vec&lt;SubPatternAtom&gt;"]
    end
    
    YARASource["YARA Source Code"] --> CompilerAddSource["Compiler::add_source()"]
    CompilerAddSource --> IR
    IR --> WasmBuilder
    Patterns --> Atoms
    WasmBuilder --> CompiledRules["Rules"]
    Atoms --> CompiledRules
    CompiledRules --> Scanner["Scanner::new()"]
```

Sources: [lib/src/compiler/mod.rs:236-397](), [lib/src/compiler/mod.rs:714-767](), [lib/src/compiler/rules.rs:48-158]()

## Core Compilation Systems

**Compilation Pipeline Overview**
```mermaid
flowchart LR
    subgraph "IR Generation"
        AST["Abstract Syntax Tree"] --> ASTtoIR["ast2ir::rule_condition_from_ast()"]
        ASTtoIR --> IRTree["IR tree (nodes: Vec&lt;Expr&gt;)"]
    end

    subgraph "WASM Generation"
        IRTree --> EmitWASM["emit::emit_rule_condition()"]
        EmitWASM --> WASMModule["WasmModuleBuilder"]
        WASMModule --> CompiledWASM["wasm::runtime::Module"]
    end

    subgraph "Pattern Processing"
        AST --> PatternFromAST["ast2ir::patterns_from_ast()"]
        PatternFromAST --> AtomExtraction["SubPatternAtom extraction"]
        AtomExtraction --> ACAutomaton["AhoCorasick::new()"]
    end
    
    CompiledWASM --> Rules["Rules struct"]
    ACAutomaton --> Rules
```

**Compiler Struct Architecture**
```mermaid
classDiagram
    class Compiler {
        +ir: IR
        +wasm_mod: WasmModuleBuilder
        +patterns: FxHashMap~Pattern, PatternId~
        +sub_patterns: Vec~PatternId, SubPattern~
        +atoms: Vec~SubPatternAtom~
        +re_code: Vec~u8~
        +add_source()
        +build()
    }
    
    class IR {
        +nodes: Vec~Expr~
        +parents: Vec~ExprId~
        +root: Option~ExprId~
        +push() ExprId
        +dfs_iter() DFSIter
    }
    
    class WasmModuleBuilder {
        +wasm_symbols: WasmSymbols
        +namespaces_per_func()
        +rules_per_func()
        +build() WasmModule
    }
    
    class SubPatternAtom {
        +atom: Atom
        +sub_pattern_id: SubPatternId
        +backtrack: u16
    }
    
    Compiler --> IR
    Compiler --> WasmModuleBuilder
    Compiler --> SubPatternAtom
```

Sources: [lib/src/compiler/mod.rs:236-397](), [lib/src/compiler/ir/mod.rs:1-30](), [lib/src/compiler/ir/ast2ir.rs:55-86](), [lib/src/wasm/builder.rs:119-133](), [lib/src/compiler/rules.rs:48-158]()

## Compilation Process

### 1. Source Code Input

The compiler accepts YARA source code through the `add_source()` method. The source code is wrapped in a `SourceCode` struct that tracks the code's origin for error reporting and validates UTF-8 content.

```rust
let mut compiler = Compiler::new();
compiler.add_source("rule test { condition: true }")
        .unwrap();
```

Sources: [lib/src/compiler/mod.rs:109-150](), [lib/src/compiler/mod.rs:506-600]()

### 2. Tokenization and Parsing

The source code is processed by the `Parser` (from `yara_x_parser`) to build an Abstract Syntax Tree (AST). The compiler uses this AST to generate the Intermediate Representation.

Sources: [lib/src/compiler/mod.rs:27-30](), [lib/src/compiler/mod.rs:524-540]()

### 3. IR Generation System

The IR generation system converts AST nodes into an optimizable intermediate form through the `ast2ir` module. This process centers around `rule_condition_from_ast()` which builds an `IR` tree structure where expressions have explicit type information.

**IR Generation Process**
```mermaid
flowchart TD
    subgraph "AST Input"
        RuleAST["ast::Rule"]
        ExprAST["ast::Expr"]
        PatternAST["ast::Pattern"]
    end
    
    subgraph "IR Generation Functions"
        RuleCondition["ast2ir::rule_condition_from_ast()"]
        ExprFromAST["ast2ir::expr_from_ast()"]
        PatternFromAST["ast2ir::pattern_from_ast()"]
    end
    
    subgraph "IR Output"
        IRTree["IR { nodes: Vec&lt;Expr&gt;, root: ExprId }"]
        ExprNodes["Expr::And, Expr::Or, Expr::PatternMatch, etc."]
        PatternInRule["PatternInRule&lt;'src&gt;"]
    end
    
    RuleAST --> RuleCondition
    ExprAST --> ExprFromAST
    PatternAST --> PatternFromAST
    
    RuleCondition --> IRTree
    ExprFromAST --> ExprNodes
    PatternFromAST --> PatternInRule
    
    IRTree --> ExprNodes
```

Sources: [lib/src/compiler/ir/ast2ir.rs:1-25](), [lib/src/compiler/ir/mod.rs:1-17](), [lib/src/compiler/context.rs:22-74]()

### 4. IR Optimization

The IR can be optimized to improve performance. Optimization techniques include:
- **Constant folding**: Done while the IR is being built, converting expressions like `2+2` into the constant `4`.
- **Common subexpression elimination (CSE)**: Identifying and reusing identical expression results.
- **Hoisting**: Moving loop-invariant code outside of loops.

Sources: [lib/src/compiler/ir/mod.rs:12-17](), [lib/src/compiler/mod.rs:966-974]()

### 5. WASM Module Creation System

The WASM generation system transforms IR trees into executable WebAssembly bytecode through the `WasmModuleBuilder`. The `emit` module handles the actual generation of WASM instructions for rule conditions.

**WASM Generation Architecture**
```mermaid
flowchart TD
    subgraph "WASM Builder"
        WasmBuilder["WasmModuleBuilder::new()"]
        WasmSymbols["wasm_symbols: WasmSymbols"]
        WasmExports["wasm_exports: FxHashMap&lt;String, FunctionId&gt;"]
    end
    
    subgraph "Code Emission"
        EmitRule["emit::emit_rule_condition()"]
        EmitExpr["emit::emit_expr()"]
        WasmInstructions["WASM bytecode"]
    end
    
    subgraph "Result"
        CompiledWASM["Rules.compiled_wasm_mod"]
    end
    
    WasmBuilder --> WasmSymbols
    EmitRule --> EmitExpr
    EmitExpr --> WasmInstructions
    WasmInstructions --> CompiledWASM
```

Sources: [lib/src/compiler/emit.rs:1-7](), [lib/src/wasm/builder.rs:38-118](), [lib/src/compiler/rules.rs:73-83]()

## Pattern Processing System

The pattern processing system handles text, hex, and regex patterns, extracting atoms for the Aho-Corasick automaton.

### Atom Extraction and Automaton Building

**Atom Processing System**
```mermaid
flowchart TD
    subgraph "Pattern Analysis"
        PatternAST["ast::Pattern"]
        PatternFromAST["ast2ir::patterns_from_ast()"]
        AtomExtractor["Atom extraction"]
    end
    
    subgraph "Automaton Construction"
        Atoms["atoms: Vec&lt;SubPatternAtom&gt;"]
        ACBuilder["daachorse::DoubleArrayAhoCorasick"]
        ACAutomaton["AhoCorasick { daachorse, teddy }"]
    end
    
    PatternAST --> PatternFromAST
    PatternFromAST --> AtomExtractor
    AtomExtractor --> Atoms
    Atoms --> ACBuilder
    ACBuilder --> ACAutomaton
```

Sources: [lib/src/compiler/ir/ast2ir.rs:55-107](), [lib/src/compiler/rules.rs:43-46](), [lib/src/compiler/rules.rs:127-131]()

## Error and Warning Handling

The compiler uses a `ReportBuilder` to generate high-quality diagnostic messages. Errors and warnings include `CodeLoc` pointers to the source code and can provide `Patch` suggestions for automatic fixes.

```mermaid
classDiagram
    class CompileError {
        <<enumeration>>
        SyntaxError
        UnknownIdentifier
        DuplicateRule
        SlowPattern
    }
    
    class Warning {
        <<enumeration>>
        PotentiallySlowLoop
        UnusedIdentifier
        InvariantBooleanExpression
    }
    
    class Report {
        +title: String
        +labels: Vec~Label~
        +footers: Vec~Footer~
        +patch(code_loc, replacement)
    }
    
    CompileError --> Report
    Warning --> Report
```

Sources: [lib/src/compiler/errors.rs:74-122](), [lib/src/compiler/warnings.rs:20-44](), [lib/src/compiler/report.rs:99-109]()

## API and Usage

### Basic Usage

```rust
use yara_x;

// Simple compilation
let rules = yara_x::compile("rule test { condition: true }").unwrap();

// Advanced compilation
let mut compiler = yara_x::Compiler::new();
compiler.add_source("rule test { condition: true }").unwrap();
let rules = compiler.build();
```

Sources: [lib/src/compiler/mod.rs:175-197](), [lib/src/lib.rs:14-42]()

### Symbol Tables and Scoping

The compiler manages symbols through a `StackedSymbolTable`, which handles global variables, module exports, and local variables (like loop iterators).

Sources: [lib/src/symbols/mod.rs](), [lib/src/compiler/context.rs:31-38](), [lib/src/compiler/context.rs:117-166]()

## Summary

The YARA-X compiler provides a robust pipeline from YARA source to executable WASM. By utilizing an Intermediate Representation (IR), it enables sophisticated optimizations like constant folding and hoisting before emitting efficient WebAssembly code. Its pattern processing system ensures fast scanning by combining Aho-Corasick atom matching with specialized regex engines.

---

# Page: Scanner

# Scanner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/src/models.rs](lib/src/models.rs)
- [lib/src/scanner/blocks.rs](lib/src/scanner/blocks.rs)
- [lib/src/scanner/context.rs](lib/src/scanner/context.rs)
- [lib/src/scanner/matches.rs](lib/src/scanner/matches.rs)
- [lib/src/scanner/mod.rs](lib/src/scanner/mod.rs)
- [lib/src/scanner/tests.rs](lib/src/scanner/tests.rs)
- [lib/src/teddy/LICENSE-MIT.md](lib/src/teddy/LICENSE-MIT.md)
- [lib/src/teddy/generic.rs](lib/src/teddy/generic.rs)
- [lib/src/teddy/mod.rs](lib/src/teddy/mod.rs)
- [lib/src/teddy/vector.rs](lib/src/teddy/vector.rs)
- [lib/src/wasm/mod.rs](lib/src/wasm/mod.rs)
- [lib/src/wasm/runtime/browser.rs](lib/src/wasm/runtime/browser.rs)
- [lib/src/wasm/runtime/common.rs](lib/src/wasm/runtime/common.rs)
- [lib/src/wasm/runtime/mod.rs](lib/src/wasm/runtime/mod.rs)
- [lib/src/wasm/runtime/native.rs](lib/src/wasm/runtime/native.rs)
- [macros/src/lib.rs](macros/src/lib.rs)
- [macros/src/module_export.rs](macros/src/module_export.rs)

</details>



The Scanner is the core execution engine responsible for evaluating compiled YARA rules against target data. It manages the WASM runtime that executes rule conditions, coordinates pattern matching using Aho-Corasick and SIMD-accelerated engines (Teddy), and integrates with file format analysis modules to produce scan results.

## Architecture Overview

The Scanner implements a multi-phase scanning architecture that combines pattern matching with WASM-based rule evaluation:

```mermaid
graph TB
    subgraph "Scanner Structure"
        A["Scanner<'r>"] --> B["Rules<'r>"]
        A --> C["Store<ScanContext>"]
        A --> D["WasmState"]
    end
    
    subgraph "ScanContext State"
        F["ScanContext<'r, 'd>"] --> G["scan_state: ScanState"]
        F --> H["tracker: MatchTracker"]
        F --> I["matching_rules: Vec<RuleId>"]
        F --> J["module_outputs: FxHashMap"]
        F --> K["runtime_objects: IndexMap"]
    end
    
    subgraph "WASM Runtime"
        L["wasm::runtime::Engine"] --> M["wasm::runtime::Store"]
        M --> N["main_func: TypedFunc<(), i32>"]
        N --> O["Rule condition evaluation"]
    end
    
    C --> F
    D --> N
    B --> P["Aho-Corasick Automaton"]
    B --> Q["Compiled WASM module"]
```

Sources: [lib/src/scanner/mod.rs:191-196](), [lib/src/scanner/context.rs:94-132](), [lib/src/wasm/mod.rs:1-16]()

## Scanning Process Flow

The scanning process follows a lifecycle where pattern matching is triggered lazily or on-demand by the WASM condition evaluator:

```mermaid
sequenceDiagram
    participant C as "Client Code"
    participant S as "Scanner"
    participant SC as "ScanContext"
    participant W as "WASM Runtime"
    participant M as "Modules"
    
    C->>S: "scan(data)"
    S->>SC: "reset()"
    S->>M: "invoke module main_fn"
    M-->>SC: "store module_outputs"
    S->>W: "call main_func"
    W->>SC: "search_for_patterns()"
    SC->>SC: "verify_anchored_patterns()"
    SC->>SC: "ac.find_overlapping_iter()"
    SC->>SC: "track_pattern_match()"
    W->>SC: "rule_match callback"
    S-->>C: "ScanResults"
```

Sources: [lib/src/scanner/mod.rs:618-883](), [lib/src/scanner/context.rs:432-876]()

## Key Components

### Scanner Struct

The `Scanner<'r>` struct is the primary entry point for sequential scanning:

- **WASM Store**: Managed via `Pin<Box<Store<ScanContext>>>` to ensure the context remains at a stable memory address for WASM callbacks [lib/src/scanner/mod.rs:191-196]().
- **Timeout Heartbeat**: Uses a global `HEARTBEAT_COUNTER` incremented every second by a background thread to check for `deadline` expiration [lib/src/scanner/mod.rs:97-104]().
- **Scan Modes**: Supports contiguous data scanning and incremental block scanning via `blocks::Scanner` [lib/src/scanner/blocks.rs:21-25]().

Sources: [lib/src/scanner/mod.rs:191-196](), [lib/src/scanner/mod.rs:97-104]()

### ScanContext and MatchTracker

The `ScanContext` maintains the transient state of a single scan operation, while the `MatchTracker` manages match results:

| Entity | Role | Source |
| :--- | :--- | :--- |
| `ScanState` | Tracks if the scanner is Idle, ScanningData, or ScanningBlock. | [lib/src/scanner/context.rs:49-55]() |
| `MatchTracker` | Holds `PatternMatches` (confirmed) and `FxHashMap<SubPatternId, Vec<UnconfirmedMatch>>`. | [lib/src/scanner/context.rs:65-71]() |
| `RuntimeObject` | Manages handles for strings, structs, and arrays shared with WASM. | [lib/src/scanner/mod.rs:29-30]() |
| `Match` | Represents a range and optional `xor_key` for a pattern match. | [lib/src/scanner/matches.rs:11-23]() |

Sources: [lib/src/scanner/context.rs:49-71](), [lib/src/scanner/matches.rs:11-23]()

## Pattern Matching Engines

YARA-X employs multiple engines for pattern search, selected based on pattern complexity and hardware capabilities:

1.  **Aho-Corasick**: Used for searching atoms extracted from patterns.
2.  **Teddy**: A SIMD-accelerated (SSE3, AVX2, NEON) multiple substring matching algorithm used for fast multi-pattern search [lib/src/teddy/mod.rs:1-4]().
3.  **Regex VMs**:
    -   **FastVM**: Optimized for simple regexps.
    -   **PikeVM**: Full Thompson NFA for complex regexps requiring submatch tracking [lib/src/scanner/context.rs:32-34]().

### Lazy Pattern Search Lifecycle

Patterns are not searched immediately. The WASM `main` function calls `search_for_patterns` only when a rule condition needs to know if a pattern matched [lib/src/scanner/context.rs:432-440]().

```mermaid
graph TB
    A["search_for_patterns()"] --> B["verify_anchored_patterns()"]
    B --> C["Aho-Corasick/Teddy Search"]
    C --> D["For each Atom Match"]
    D --> E["Match Verification"]
    E --> F["track_pattern_match()"]
    F --> G["Confirmed Matches"]
```

Sources: [lib/src/scanner/context.rs:432-876](), [lib/src/teddy/mod.rs:1-148]()

## Block Scanning

The `blocks::Scanner` allows scanning data that arrives in non-contiguous chunks [lib/src/scanner/blocks.rs:21-26]().

- **Limitations**: Modules (PE, ELF), `hash` functions, and `filesize` return `undefined` because they require the full file context [lib/src/scanner/blocks.rs:54-63]().
- **Boundary Handling**: Matches cannot span across block boundaries. `unconfirmed_matches` are cleared between blocks to prevent incorrect cross-block confirmation [lib/src/scanner/blocks.rs:143-160]().

Sources: [lib/src/scanner/blocks.rs:21-160]()

## WASM Memory Layout

The scanner interacts with WASM through a shared memory region:

| Offset | Content | Description |
| :--- | :--- | :--- |
| `0` | Undefined Flags | Bitmap indicating if a variable is undefined. |
| `VARS_STACK_START` | Variables | Storage for up to 2048 variables. |
| `LOOKUP_INDEXES_START` | Lookup Indexes | Used for bulk field lookups in structs/maps. |
| `MATCHING_RULES_BITMAP_BASE` | Matching Rules | Bitmap where bit N indicates RuleId N matched. |

Sources: [lib/src/wasm/mod.rs:23-50](), [lib/src/wasm/mod.rs:112-130]()

## Module Integration

Modules provide structured data to the scanner via Protocol Buffers:

1.  **Main Execution**: During `Scanner::scan`, the scanner iterates through all modules imported by the rules [lib/src/scanner/mod.rs:688-781]().
2.  **Output Storage**: Module results are stored in `ScanContext::module_outputs` as `Box<dyn MessageDyn>` [lib/src/scanner/context.rs:138-144]().
3.  **Field Lookup**: WASM code uses `lookup_field` to access module data by passing a series of indexes corresponding to the protobuf structure [lib/src/wasm/mod.rs:60-78]().

Sources: [lib/src/scanner/mod.rs:688-781](), [lib/src/scanner/context.rs:138-144](), [lib/src/wasm/mod.rs:60-78]()

---

# Page: Regular Expression Engine

# Regular Expression Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/src/compiler/atoms/mod.rs](lib/src/compiler/atoms/mod.rs)
- [lib/src/compiler/atoms/quality.rs](lib/src/compiler/atoms/quality.rs)
- [lib/src/compiler/ir/tests/testdata/13.cse.ir](lib/src/compiler/ir/tests/testdata/13.cse.ir)
- [lib/src/compiler/ir/tests/testdata/13.hoisting.ir](lib/src/compiler/ir/tests/testdata/13.hoisting.ir)
- [lib/src/compiler/ir/tests/testdata/13.in](lib/src/compiler/ir/tests/testdata/13.in)
- [lib/src/compiler/ir/tests/testdata/13.ir](lib/src/compiler/ir/tests/testdata/13.ir)
- [lib/src/compiler/tests/testdata/errors/138.in](lib/src/compiler/tests/testdata/errors/138.in)
- [lib/src/compiler/tests/testdata/errors/138.out](lib/src/compiler/tests/testdata/errors/138.out)
- [lib/src/compiler/tests/testdata/errors/145.in](lib/src/compiler/tests/testdata/errors/145.in)
- [lib/src/compiler/tests/testdata/errors/145.out](lib/src/compiler/tests/testdata/errors/145.out)
- [lib/src/re/bitmapset.rs](lib/src/re/bitmapset.rs)
- [lib/src/re/fast/compiler.rs](lib/src/re/fast/compiler.rs)
- [lib/src/re/fast/fastvm.rs](lib/src/re/fast/fastvm.rs)
- [lib/src/re/fast/instr.rs](lib/src/re/fast/instr.rs)
- [lib/src/re/fast/mod.rs](lib/src/re/fast/mod.rs)
- [lib/src/re/mod.rs](lib/src/re/mod.rs)
- [lib/src/re/parser.rs](lib/src/re/parser.rs)
- [lib/src/re/thompson/compiler.rs](lib/src/re/thompson/compiler.rs)
- [lib/src/re/thompson/instr.rs](lib/src/re/thompson/instr.rs)
- [lib/src/re/thompson/mod.rs](lib/src/re/thompson/mod.rs)
- [lib/src/re/thompson/pikevm.rs](lib/src/re/thompson/pikevm.rs)
- [lib/src/re/thompson/tests.rs](lib/src/re/thompson/tests.rs)
- [lib/src/string_pool.rs](lib/src/string_pool.rs)
- [lib/src/tests/mod.rs](lib/src/tests/mod.rs)
- [lib/src/tests/testdata/jumps.bin](lib/src/tests/testdata/jumps.bin)

</details>



The Regular Expression Engine is the core pattern matching system in YARA-X that compiles and executes regular expressions and hex patterns. This system provides two distinct virtual machine implementations optimized for different use cases: a general-purpose Thompson-based Pike VM and a specialized FastVM for simple patterns.

For information about the scanner that orchestrates regular expression execution, see [Scanner](#2.3). For details about the intermediate representation used during compilation, see [Intermediate Representation](#2.5).

## Architecture Overview

The regular expression engine follows a dual-architecture approach where patterns are first analyzed to determine the most appropriate execution strategy, then compiled into bytecode for one of two virtual machines.

### Two-Engine Architecture

```mermaid
flowchart TD
    HIR["re::hir::Hir<br/>Parsed Pattern"] --> Analysis["Pattern Analysis"]
    Analysis --> Decision{"Pattern<br/>Complexity?"}
    
    Decision -->|"Simple Patterns"| FastPath["FastVM Path"]
    Decision -->|"Complex Patterns"| ThompsonPath["Thompson Path"]
    
    FastPath --> FastCompiler["fast::Compiler"]
    FastCompiler --> FastCode["FastVM Bytecode"]
    FastCode --> FastVM["fast::FastVM"]
    
    ThompsonPath --> ThompsonCompiler["thompson::Compiler"]
    ThompsonCompiler --> ThompsonCode["PikeVM Bytecode"]
    ThompsonCode --> PikeVM["thompson::PikeVM"]
    
    FastVM --> Matches["Pattern Matches"]
    PikeVM --> Matches
```

**Engine Selection Strategy**

The system attempts to compile patterns using `fast::Compiler` first. If the pattern contains constructs incompatible with FastVM (such as complex repetitions, lookarounds, or backreferences), compilation falls back to the Thompson-based approach.

Sources: [lib/src/re/mod.rs:14-24](), [lib/src/re/fast/mod.rs:1-10](), [lib/src/re/thompson/compiler.rs:1-7]()

## Virtual Machine Implementations

### PikeVM (Thompson-based)

`thompson::PikeVM` implements the classical Thompson NFA construction with Pike's VM execution model. This engine handles the full spectrum of regular expression features through a thread-based execution model.

**Key Components:**
- **Instruction Set**: Defined in `thompson::instr::Instr` enum. [lib/src/re/thompson/instr.rs:164-285]()
- **Thread Management**: Uses a vector of `(usize, u32)` to track active threads, where each entry represents a code position and its associated state. [lib/src/re/thompson/pikevm.rs:19-22]()
- **Epsilon Closure**: Computes NFA state transitions that don't consume input bytes via the `epsilon_closure` function. [lib/src/re/thompson/pikevm.rs:261-262]()

```mermaid
flowchart LR
    subgraph PikeVM["thompson::PikeVM"]
        Threads["threads: Vec&lt;(usize, u32)&gt;"]
        NextThreads["next_threads: Vec&lt;(usize, u32)&gt;"]
        Code["code: &[u8]"]
        Cache["cache: EpsilonClosureState"]
    end
    
    subgraph Execution["Execution Loop (try_match_impl)"]
        EpsilonClosure["epsilon_closure()"]
        InstrDecode["InstrParser::decode_instr()"]
        ThreadAdvance["Thread Advancement"]
    end
    
    Input["Input Bytes"] --> PikeVM
    PikeVM --> EpsilonClosure
    EpsilonClosure --> InstrDecode
    InstrDecode --> ThreadAdvance
    ThreadAdvance --> Matches["Match Results"]
```

**Thread Execution Model:**
Each thread represents a potential match path through the NFA. The VM maintains two sets of threads: current active threads and threads for the next input position. The `epsilon_closure` handles branching (splits) and jumps without consuming input.

Sources: [lib/src/re/thompson/pikevm.rs:12-28](), [lib/src/re/thompson/pikevm.rs:154-181](), [lib/src/re/thompson/instr.rs:5-52]()

### FastVM

`fast::FastVM` provides optimized execution for simple patterns that can be decomposed into sequences of literals, masked literals, and bounded jumps. It uses a `BitmapSet` to track matching positions efficiently.

**Supported Pattern Types:**
- Literal sequences: `{ 01 02 03 04 }`
- Masked literals: `{ 01 ?2 03 }`  
- Bounded jumps: `{ 01 02 [1-3] 03 04 }`
- Simple alternations: `{ (01 02 | 03 04) }`

```mermaid
flowchart TD
    subgraph FastVM["fast::FastVM"]
        Positions["positions: BitmapSet&lt;()&gt;"]
        NextPositions["next_positions: BitmapSet&lt;()&gt;"]
        VMCode["code: &[u8]"]
    end
    
    subgraph Instructions["Instruction Types (fast::instr::Instr)"]
        Literal["Instr::Literal"]
        MaskedLiteral["Instr::MaskedLiteral"]
        Jump["Instr::Jump*"]
    end
    
    Input["Input Data"] --> FastVM
    FastVM --> Instructions
    Instructions --> PositionUpdate["Position Updates"]
    PositionUpdate --> FastVM
```

Sources: [lib/src/re/fast/fastvm.rs:12-37](), [lib/src/re/bitmapset.rs:5-26](), [lib/src/re/fast/instr.rs:1-15]()

## Instruction Sets

### Thompson Instructions

The Thompson engine uses a prefix-based instruction set where `0xAA` (`OPCODE_PREFIX`) marks the start of opcodes. [lib/src/re/thompson/instr.rs:61-62]()

| Instruction | Purpose | Encoding |
|-------------|---------|----------|
| `Byte(u8)` | Match specific byte | Direct byte value (unless `0xAA`) |
| `AnyByte` | Match any byte | `0xAA 0x04` |
| `SplitA/SplitB` | NFA branching | `0xAA 0x01/0x02 + SplitId + Offset` |
| `Jump` | Unconditional jump | `0xAA 0x03 + Offset` |
| `ClassBitmap` | Character class (256-bit) | `0xAA 0x08 + 32 bytes` |
| `Match` | Successful match found | `0xAA 0x00` |

**Encoding Detail:**
To match the literal byte `0xAA`, it is escaped as `0xAA 0xAA` in the instruction stream. [lib/src/re/thompson/instr.rs:47-51]()

Sources: [lib/src/re/thompson/instr.rs:164-285](), [lib/src/re/thompson/instr.rs:287-308]()

### Fast Instructions

FastVM uses a simplified instruction set defined in `re::fast::instr`. These instructions are designed for a linear matching process where multiple possible offsets are tracked simultaneously.

| Instruction | Purpose |
|-------------|---------|
| `Literal(&[u8])` | Match byte sequence |
| `MaskedLiteral(&[u8], &[u8])` | Match with mask |
| `Jump(u16, u16)` | Skip a range of bytes |
| `Match` | Final match reached |

Sources: [lib/src/re/fast/instr.rs:1-25](), [lib/src/re/fast/fastvm.rs:101-227]()

## Atom Extraction System

Atoms are undivided substrings extracted from patterns to enable efficient Aho-Corasick preprocessing. [lib/src/compiler/atoms/mod.rs:1-18]()

### Atom Quality Metrics

The system evaluates atom quality using the `AtomsQuality` struct to determine which set of atoms will result in the fewest false positives during scanning. [lib/src/compiler/atoms/quality.rs:181-187]()

```mermaid
flowchart TD
    Pattern["Input Pattern"] --> Analysis["BestAtomFinder"]
    
    subgraph QualityFactors["Quality Factors (quality.rs)"]
        Length["Atom Length"]
        Diversity["Byte Uniqueness"] 
        Frequency["Common Byte Penalties"]
        Masking["Mask Bit Weighting"]
    end
    
    Analysis --> QualityFactors
    QualityFactors --> Score["Quality Score (i32)"]
    Score --> Selection["AtomsQuality Comparison"]
```

**Quality Calculation Rules:**
- **Common Bytes**: Bytes like `0x00`, `0xFF`, `0x20` (space), and `0x90` (NOP) contribute less to quality than others. [lib/src/compiler/atoms/quality.rs:91-97]()
- **Uniqueness**: Atoms with more unique bytes receive a quality boost. [lib/src/compiler/atoms/quality.rs:169-171]()
- **Masks**: Non-masked bits add quality, while masked bits (wildcards) reduce it. [lib/src/compiler/atoms/quality.rs:80-82]()

Sources: [lib/src/compiler/atoms/quality.rs:12-25](), [lib/src/compiler/atoms/quality.rs:75-111](), [lib/src/compiler/atoms/mod.rs:77-80]()

### Extraction Pipeline Configuration

- `DESIRED_ATOM_SIZE`: 4 bytes. [lib/src/compiler/atoms/mod.rs:80]()
- `MAX_ATOMS_PER_REGEXP`: 10,000. [lib/src/compiler/atoms/mod.rs:90]()
- `limit_class`: Character classes are limited to 256 atoms. [lib/src/re/thompson/compiler.rs:150]()

Sources: [lib/src/compiler/atoms/mod.rs:80-90](), [lib/src/re/thompson/compiler.rs:147-165]()

## Compilation Pipeline

### Thompson Compilation

The `thompson::Compiler` performs a DFS traversal of the `Hir` (High-level Intermediate Representation) to produce both forward and backward bytecode. [lib/src/re/thompson/compiler.rs:89-94]()

```mermaid
flowchart TD
    subgraph ThompsonCompiler["thompson::Compiler"]
        ForwardCode["forward_code: InstrSeq"]
        BackwardCode["backward_code: InstrSeq"] 
        AtomStack["best_atoms_stack: Vec&lt;RegexpAtoms&gt;"]
        Bookmarks["bookmarks: Vec&lt;CodeLoc&gt;"]
    end
    
    HIR["re::hir::Hir"] --> Visitor["Visitor Traversal"]
    Visitor --> ThompsonCompiler
    
    subgraph CodeGen["Code Generation"]
        Concat["Concat handling"]
        Alternation["Alternation (SplitN)"]
        Literal["Literal emission"]
    end
    
    ThompsonCompiler --> CodeGen
    CodeGen --> ByteCode["PikeVM Bytecode + RegexpAtom"]
```

**Backward Code Generation**: For `HirKind::Concat`, children are processed left-to-right, but backward code must be emitted in reverse. The compiler uses `backward_code_chunks` to store temporary sequences and reorders them upon completion of the concatenation node. [lib/src/re/thompson/compiler.rs:115-115]()

Sources: [lib/src/re/thompson/compiler.rs:89-142](), [lib/src/re/thompson/compiler.rs:74-87]()

### Fast Compilation

The fast compiler analyzes the pattern to see if it can be represented as a linear sequence of `fast::instr::Instr`. It specifically looks for patterns where it can extract a "best" atom and then verify the surrounding content. [lib/src/re/fast/compiler.rs:37-117]()

Sources: [lib/src/re/fast/compiler.rs:25-29](), [lib/src/re/fast/compiler.rs:236-257]()

## Execution Flow

### PikeVM Execution

1. **Start**: Begins at a `CodeLoc`. [lib/src/re/thompson/pikevm.rs:77-86]()
2. **Epsilon Closure**: Before consuming any byte, the VM computes all states reachable via jumps/splits. [lib/src/re/thompson/pikevm.rs:173-181]()
3. **Byte Consumption**: For each byte in the input, it checks if any active thread can transition. [lib/src/re/thompson/pikevm.rs:183-200]()
4. **Wide Matching**: If the pattern is "wide", the VM uses `WideIter` to skip interleaved zeros. [lib/src/re/thompson/pikevm.rs:93-105]()

### FastVM Execution

1. **Initial Position**: Inserts position 0 into the `BitmapSet`. [lib/src/re/fast/fastvm.rs:87]()
2. **Instruction Processing**: Decodes instructions from the bytecode. [lib/src/re/fast/fastvm.rs:96-99]()
3. **Position Advancement**: If a `Literal` matches at a current position, the new position (`pos + len`) is added to `next_positions`. [lib/src/re/fast/fastvm.rs:158-161]()
4. **Scan Limit**: Aborts if it exceeds `scan_limit` (default 4096). [lib/src/re/fast/fastvm.rs:46-50]()

Sources: [lib/src/re/thompson/pikevm.rs:77-125](), [lib/src/re/fast/fastvm.rs:67-139](), [lib/src/re/bitmapset.rs:28-44](), [lib/src/re/mod.rs:40-50]()

---

# Page: Intermediate Representation

# Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/src/compiler/context.rs](lib/src/compiler/context.rs)
- [lib/src/compiler/emit.rs](lib/src/compiler/emit.rs)
- [lib/src/compiler/errors.rs](lib/src/compiler/errors.rs)
- [lib/src/compiler/ir/ast2ir.rs](lib/src/compiler/ir/ast2ir.rs)
- [lib/src/compiler/ir/mod.rs](lib/src/compiler/ir/mod.rs)
- [lib/src/compiler/ir/tests/testdata/1.cse.ir](lib/src/compiler/ir/tests/testdata/1.cse.ir)
- [lib/src/compiler/ir/tests/testdata/1.hoisting.ir](lib/src/compiler/ir/tests/testdata/1.hoisting.ir)
- [lib/src/compiler/ir/tests/testdata/1.ir](lib/src/compiler/ir/tests/testdata/1.ir)
- [lib/src/compiler/ir/tests/testdata/1.no-folding.ir](lib/src/compiler/ir/tests/testdata/1.no-folding.ir)
- [lib/src/compiler/ir/tests/testdata/10.no-folding.ir](lib/src/compiler/ir/tests/testdata/10.no-folding.ir)
- [lib/src/compiler/ir/tests/testdata/11.no-folding.ir](lib/src/compiler/ir/tests/testdata/11.no-folding.ir)
- [lib/src/compiler/ir/tests/testdata/12.cse.ir](lib/src/compiler/ir/tests/testdata/12.cse.ir)
- [lib/src/compiler/ir/tests/testdata/12.hoisting.ir](lib/src/compiler/ir/tests/testdata/12.hoisting.ir)
- [lib/src/compiler/ir/tests/testdata/12.in](lib/src/compiler/ir/tests/testdata/12.in)
- [lib/src/compiler/ir/tests/testdata/12.ir](lib/src/compiler/ir/tests/testdata/12.ir)
- [lib/src/compiler/ir/tests/testdata/12.no-folding.ir](lib/src/compiler/ir/tests/testdata/12.no-folding.ir)
- [lib/src/compiler/ir/tests/testdata/2.cse.ir](lib/src/compiler/ir/tests/testdata/2.cse.ir)
- [lib/src/compiler/ir/tests/testdata/2.hoisting.ir](lib/src/compiler/ir/tests/testdata/2.hoisting.ir)
- [lib/src/compiler/ir/tests/testdata/2.ir](lib/src/compiler/ir/tests/testdata/2.ir)
- [lib/src/compiler/ir/tests/testdata/2.no-folding.ir](lib/src/compiler/ir/tests/testdata/2.no-folding.ir)
- [lib/src/compiler/ir/tests/testdata/3.no-folding.ir](lib/src/compiler/ir/tests/testdata/3.no-folding.ir)
- [lib/src/compiler/ir/tests/testdata/4.cse.ir](lib/src/compiler/ir/tests/testdata/4.cse.ir)
- [lib/src/compiler/ir/tests/testdata/4.no-folding.ir](lib/src/compiler/ir/tests/testdata/4.no-folding.ir)
- [lib/src/compiler/ir/tests/testdata/5.cse.ir](lib/src/compiler/ir/tests/testdata/5.cse.ir)
- [lib/src/compiler/ir/tests/testdata/5.hoisting.ir](lib/src/compiler/ir/tests/testdata/5.hoisting.ir)
- [lib/src/compiler/ir/tests/testdata/5.ir](lib/src/compiler/ir/tests/testdata/5.ir)
- [lib/src/compiler/ir/tests/testdata/5.no-folding.ir](lib/src/compiler/ir/tests/testdata/5.no-folding.ir)
- [lib/src/compiler/ir/tests/testdata/6.no-folding.ir](lib/src/compiler/ir/tests/testdata/6.no-folding.ir)
- [lib/src/compiler/ir/tests/testdata/7.cse.ir](lib/src/compiler/ir/tests/testdata/7.cse.ir)
- [lib/src/compiler/ir/tests/testdata/7.hoisting.ir](lib/src/compiler/ir/tests/testdata/7.hoisting.ir)
- [lib/src/compiler/ir/tests/testdata/7.ir](lib/src/compiler/ir/tests/testdata/7.ir)
- [lib/src/compiler/ir/tests/testdata/7.no-folding.ir](lib/src/compiler/ir/tests/testdata/7.no-folding.ir)
- [lib/src/compiler/ir/tests/testdata/8.no-folding.ir](lib/src/compiler/ir/tests/testdata/8.no-folding.ir)
- [lib/src/compiler/ir/tests/testdata/9.cse.ir](lib/src/compiler/ir/tests/testdata/9.cse.ir)
- [lib/src/compiler/ir/tests/testdata/9.hoisting.ir](lib/src/compiler/ir/tests/testdata/9.hoisting.ir)
- [lib/src/compiler/ir/tests/testdata/9.ir](lib/src/compiler/ir/tests/testdata/9.ir)
- [lib/src/compiler/ir/tests/testdata/9.no-folding.ir](lib/src/compiler/ir/tests/testdata/9.no-folding.ir)
- [lib/src/compiler/mod.rs](lib/src/compiler/mod.rs)
- [lib/src/compiler/rules.rs](lib/src/compiler/rules.rs)
- [lib/src/compiler/tests/mod.rs](lib/src/compiler/tests/mod.rs)
- [lib/src/lib.rs](lib/src/lib.rs)
- [lib/src/wasm/builder.rs](lib/src/wasm/builder.rs)

</details>



The Intermediate Representation (IR) is the internal data structure used by the YARA-X compiler to represent rule conditions and patterns after they have been parsed from source code but before they are compiled into executable form. The IR serves as a bridge between the Abstract Syntax Tree (AST) and the final compiled output, enabling optimizations and transformations while maintaining semantic correctness.

The build process follows this pipeline: `source code -> CST -> AST -> IR -> compiled rules`. [lib/src/compiler/ir/mod.rs:1-11]()

## Purpose and Position in Pipeline

The IR sits at the center of the YARA-X compilation pipeline, transforming parsed source code into an optimized internal representation:

Title: YARA-X Compilation Data Flow
```mermaid
flowchart LR
    A["Source Code"] --> B["Parser"]
    B --> C["AST"]
    C --> D["IR Generation"]
    D --> E["IR Tree"]
    E --> F["Optimizations"]
    F --> G["WASM Emission"]
    G --> H["Compiled Rules"]
    
    D -.-> I["patterns_from_ast"]
    D -.-> J["rule_condition_from_ast"]
    F -.-> K["Constant Folding"]
    F -.-> L["Hoisting"]

    subgraph "lib/src/compiler/ir/ast2ir.rs"
    I
    J
    end
    subgraph "lib/src/compiler/emit.rs"
    G
    end
```
Sources: [lib/src/compiler/ir/mod.rs:1-30](), [lib/src/compiler/mod.rs:70-76]()

## Core Data Structures

### IR Container

The `IR` struct is a flat vector-based tree that stores expression nodes. Using `ExprId` (an index into the `nodes` vector) allows for efficient tree traversal and manipulation without heavy pointer usage. [lib/src/compiler/ir/mod.rs:356-367]()

Title: IR Code Entity Relationships
```mermaid
classDiagram
    class IR {
        -nodes: Vec~Expr~
        -parents: Vec~ExprId~
        -root: Option~ExprId~
        +new() IR
        +push(expr: Expr) ExprId
        +get(id: ExprId) &Expr
        +dfs_iter(start: ExprId) DFSIter
    }
    
    class ExprId {
        -0: u32
        +none() ExprId
    }
    
    class Expr {
        <<enumeration>>
        Const(TypeValue)
        Symbol(Symbol)
        Filesize
        PatternMatch(PatternIdx, MatchAnchor)
        PatternCount(PatternIdx, Option~Range~)
        Add(ExprId, ExprId)
        And(Vec~ExprId~)
        FuncCall(FuncCall)
    }
    
    IR --> ExprId : indexes
    IR --> Expr : contains
    ExprId --> Expr : points to
```
Sources: [lib/src/compiler/ir/mod.rs:315-323](), [lib/src/compiler/ir/mod.rs:356-367]()

### Pattern Representation

Patterns in the IR are represented through `PatternInRule`, which encapsulates a `Pattern` (text, hex, or regexp) alongside rule-specific context like its identifier (e.g., `$a`) and usage flags. [lib/src/compiler/ir/mod.rs:105-111]()

| Struct/Enum | Role | Source |
| :--- | :--- | :--- |
| `PatternInRule` | Represents a pattern within a specific rule; tracks if it is `in_use` or `anchored_at`. | [lib/src/compiler/ir/mod.rs:105-111]() |
| `Pattern` | The underlying data: `Text`, `Regexp`, or `Hex`. | [lib/src/compiler/ir/mod.rs:277-292]() |
| `PatternFlags` | Bitflags for modifiers like `Ascii`, `Wide`, `Nocase`, `Private`, etc. | [lib/src/compiler/ir/mod.rs:82-94]() |
| `LiteralPattern` | Stores raw bytes for text patterns and modifiers like `xor_range`. | [lib/src/compiler/ir/mod.rs:181-193]() |

Sources: [lib/src/compiler/ir/mod.rs:82-292]()

## AST to IR Conversion

The conversion is handled by `patterns_from_ast` and `rule_condition_from_ast` in `lib/src/compiler/ir/ast2ir.rs`.

### Pattern Conversion
During conversion, the compiler validates modifier combinations. For example, `xor` and `nocase` cannot be used together. [lib/src/compiler/ir/ast2ir.rs:122-131]()
1. **Text Patterns**: Converted via `text_pattern_from_ast`. Handles `base64` alphabet validation and `xor` range checks. [lib/src/compiler/ir/ast2ir.rs:109-182]()
2. **Hex Patterns**: Converted to HIR (High-level Intermediate Representation) using `hex_pattern_hir_from_ast`. This allows hex patterns to be treated as regular expressions by the underlying engine. [lib/src/compiler/ir/ast2ir.rs:27-31](), [lib/src/compiler/ir/hex2hir.rs:11-20]()
3. **Regexp Patterns**: Parsed into HIR while respecting `relaxed_re_syntax` settings. [lib/src/compiler/ir/ast2ir.rs:288-310]()

### Expression Conversion
The function `expr_from_ast` recursively transforms AST expressions into IR nodes. It performs:
- **Symbol Lookup**: Resolves identifiers against the `StackedSymbolTable`. [lib/src/compiler/context.rs:117-125]()
- **Type Checking**: Ensures operands for operations like `Add` or `And` are compatible. [lib/src/compiler/ir/ast2ir.rs:23-26]()
- **Short-circuiting**: Boolean `and`/`or` operations are represented as vectors of expressions to facilitate emission. [lib/src/compiler/ir/mod.rs:335-338]()

Sources: [lib/src/compiler/ir/ast2ir.rs:1-107](), [lib/src/compiler/ir/hex2hir.rs:11-20]()

## Optimizations and Transformations

### Constant Folding
Constant folding is performed during the construction of IR nodes. If an expression's operands are constants (e.g., `2 + 2`), the compiler evaluates the result immediately and pushes a `Const` node instead of an arithmetic node. [lib/src/compiler/ir/mod.rs:12-17]()

### DFS Traversal and CSE
The IR provides a Depth-First Search (DFS) iterator (`DFSIter`) and a scoped version (`DFSWithScopeIter`). These are used for:
- **Common Subexpression Elimination (CSE)**: Identifying redundant computations by comparing node hashes.
- **Hoisting**: Identifying loop-invariant code motion (hoisting) candidates. Expressions that do not depend on loop variables can be moved out of the loop body. [lib/src/compiler/ir/mod.rs:598-611]()

### Variable Shifting
When nesting loops (e.g., `for ... in ...`), the compiler manages a `VarStack`. The `shift_vars` function is used to adjust variable indices in the IR when the stack layout changes during transformations. [lib/src/compiler/ir/mod.rs:454-466]()

Title: IR Traversal Logic
```mermaid
flowchart TD
    Start["DFSIter::next()"] --> Event{"Event Type"}
    Event --> Enter["Event::Enter(ExprId)"]
    Event --> Leave["Event::Leave(ExprId)"]
    
    Enter --> Logic["Process node / Push children to stack"]
    Leave --> Cleanup["Finalize node processing"]
    
    Logic --> Context["EventContext provides access to IR and Symbols"]
```
Sources: [lib/src/compiler/ir/dfs.rs:50-52](), [lib/src/compiler/ir/mod.rs:470-480]()

## Integration with WASM Emission

Once the IR is finalized and optimized, it is passed to `emit_rule_condition` in `lib/src/compiler/emit.rs`. The emitter traverses the IR tree and generates equivalent WebAssembly instructions.

- **Arithmetic**: IR nodes like `Add` or `Sub` map to WASM `i64.add` or `f64.sub`. [lib/src/compiler/emit.rs:89-112]()
- **Patterns**: `PatternMatch` nodes emit calls to WASM imports that check the matching bitmap. [lib/src/wasm/builder.rs:172-177]()
- **Loops**: `ForIn` and `ForOf` IR nodes are transformed into WASM `loop` and `block` structures with associated stack management. [lib/src/compiler/emit.rs:24-31]()

Sources: [lib/src/compiler/emit.rs:1-45](), [lib/src/wasm/builder.rs:38-57]()

---

# Page: Module System

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/src/modules/mod.rs](lib/src/modules/mod.rs)
- [lib/src/modules/protos/dotnet.proto](lib/src/modules/protos/dotnet.proto)
- [lib/src/modules/protos/elf.proto](lib/src/modules/protos/elf.proto)
- [lib/src/modules/protos/macho.proto](lib/src/modules/protos/macho.proto)
- [lib/src/modules/protos/pe.proto](lib/src/modules/protos/pe.proto)
- [lib/src/modules/protos/test_proto2.proto](lib/src/modules/protos/test_proto2.proto)
- [lib/src/modules/protos/test_proto3.proto](lib/src/modules/protos/test_proto3.proto)
- [lib/src/modules/protos/yara.proto](lib/src/modules/protos/yara.proto)
- [lib/src/modules/test_proto2/tests/mod.rs](lib/src/modules/test_proto2/tests/mod.rs)
- [lib/src/modules/tests.rs](lib/src/modules/tests.rs)
- [lib/src/types/func.rs](lib/src/types/func.rs)
- [lib/src/types/structure.rs](lib/src/types/structure.rs)
- [lib/src/variables.rs](lib/src/variables.rs)
- [ls/src/features/completion.rs](ls/src/features/completion.rs)
- [ls/src/tests/testdata/completion8.response.json](ls/src/tests/testdata/completion8.response.json)
- [ls/src/tests/testdata/signature_help2.response.json](ls/src/tests/testdata/signature_help2.response.json)
- [macros/src/wasm_export.rs](macros/src/wasm_export.rs)
- [proto-json/src/yara.proto](proto-json/src/yara.proto)
- [proto-yaml/build.rs](proto-yaml/build.rs)
- [proto-yaml/src/yara.proto](proto-yaml/src/yara.proto)
- [proto/src/yara.proto](proto/src/yara.proto)
- [site/content/docs/modules/console.md](site/content/docs/modules/console.md)
- [site/content/docs/modules/dotnet.md](site/content/docs/modules/dotnet.md)
- [site/content/docs/modules/elf.md](site/content/docs/modules/elf.md)
- [site/content/docs/modules/hash.md](site/content/docs/modules/hash.md)
- [site/content/docs/modules/lnk.md](site/content/docs/modules/lnk.md)
- [site/content/docs/modules/macho.md](site/content/docs/modules/macho.md)
- [site/content/docs/modules/math.md](site/content/docs/modules/math.md)
- [site/content/docs/modules/modules.md](site/content/docs/modules/modules.md)
- [site/content/docs/modules/pe.md](site/content/docs/modules/pe.md)
- [site/content/docs/modules/string.md](site/content/docs/modules/string.md)
- [site/content/docs/modules/time.md](site/content/docs/modules/time.md)

</details>



This document covers YARA-X's extensible module system architecture, which allows analysis capabilities to be added through Protocol Buffer definitions and Rust implementations. The module system provides a framework for creating file format parsers and other analysis tools that integrate seamlessly with the YARA rule engine.

For information about specific file format modules, see [File Format Modules](#3.1). For guidance on creating custom modules, see [Creating Custom Modules](#3.2).

## Architecture Overview

The YARA-X module system uses Protocol Buffers as the interface definition language, with automatic code generation and runtime integration. This design ensures type safety, consistent serialization, and seamless integration with the core engine.

### Module System Components

```mermaid
graph TB
    subgraph "Definition Phase"
        A[".proto files"]
        B["yara.proto<br/>ModuleOptions"]
        C["FieldOptions<br/>EnumOptions"]
    end
    
    subgraph "Build Phase"
        D["build.rs<br/>generate_module_files()"]
        E["protobuf_codegen::Codegen"]
        F["modules.rs<br/>add_modules.rs"]
    end
    
    subgraph "Runtime Phase"
        G["Struct::from_proto_descriptor_and_msg()"]
        H["StructField<br/>TypeValue"]
        I["ScanContext"]
    end
    
    subgraph "Integration"
        J["WASM Runtime"]
        K["Module Functions"]
        L["Rule Compilation"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    F --> G
    G --> H
    H --> I
    H --> J
    K --> J
    I --> L
    
    style D fill:#e1f5fe
    style G fill:#e1f5fe
```

**Module Lifecycle Flow**

The module system processes definitions through three distinct phases: definition using Protocol Buffers, build-time code generation, and runtime structure creation with integration into the scanning engine. Modules are registered using the `register_module!` macro, which uses the `inventory` crate to collect `RegisteredModule` implementations [lib/src/modules/mod.rs:127-148]().

Sources: [lib/src/modules/mod.rs:39-63](), [lib/src/types/structure.rs:121-124](), [proto/src/yara.proto:10-14]()

### Protocol Buffer Integration

```mermaid
graph LR
    subgraph "Module Definition"
        A["ModuleOptions"]
        B["name: string"]
        C["root_message: string"]
        D["cargo_feature: string"]
    end
    
    subgraph "Field Annotations"
        F["FieldOptions"]
        G["name: string"]
        H["ignore: bool"]
        I["fmt: string"]
        J["acl: AclEntry[]"]
    end
    
    subgraph "Generated Code"
        K["protos/mod.rs"]
        L["modules.rs"]
        M["Rust protobuf types"]
    end
    
    A --> B
    A --> C
    A --> D
    F --> G
    F --> H
    F --> I
    F --> J
    
    A --> K
    A --> L
    F --> M
    
    style A fill:#fff3e0
    style F fill:#fff3e0
```

**Protocol Buffer Configuration System**

The system uses standardized protobuf options defined in `yara.proto` to control module generation and field behavior. `ModuleOptions` specify the module name and root message [proto/src/yara.proto:10-14](), while `FieldOptions` allow for renaming, ignoring fields, or adding Access Control Lists (ACLs) [proto/src/yara.proto:16-104]().

Sources: [proto/src/yara.proto:10-185](), [lib/src/types/structure.rs:27-51]()

## Build-Time Code Generation

The module system uses build-time code generation to automatically create Rust integration code from Protocol Buffer definitions.

### Code Generation Process

The build process involves parsing `.proto` files and generating Rust code that includes the serialized descriptors and registration logic. The `protos` module in the library handles including these generated files based on the `generate-proto-code` feature flag [lib/src/modules/mod.rs:6-12]().

Sources: [lib/src/modules/mod.rs:6-12](), [lib/src/modules/mod.rs:19-19]()

### Generated File Structure

| File | Purpose | Content |
|------|---------|---------|
| `protos/mod.rs` | Protobuf definitions | Generated Rust structs from `.proto` files. |
| `modules.rs` | Module registration | Includes the `register_module!` calls for all built-in modules. |

Sources: [lib/src/modules/mod.rs:6-12](), [lib/src/modules/mod.rs:19-19]()

## Runtime Structure Creation

At runtime, the module system converts Protocol Buffer definitions into YARA-accessible structures using the `Struct` type system.

### Structure Conversion Process

```mermaid
graph TB
    subgraph "Input"
        A["MessageDescriptor"]
        B["MessageDyn (optional)"]
    end
    
    subgraph "Processing"
        D["Struct::from_proto_descriptor_and_msg()"]
        E["Field Processing"]
        F["Enum Processing"]
    end
    
    subgraph "Output"
        K["Struct"]
        L["StructField[]"]
        M["TypeValue"]
    end
    
    A --> D
    B --> D
    D --> E
    D --> F
    E --> K
    F --> K
    K --> L
    L --> M
    
    style D fill:#e1f5fe
    style K fill:#e8f5e8
```

**Runtime Structure Generation**

The `Struct` struct represents a dynamic structure with one or more fields used during rule compilation and evaluation [lib/src/types/structure.rs:110-125](). The function `Struct::from_proto_descriptor_and_msg` is responsible for creating these structures from protobuf messages [lib/src/types/structure.rs:121-123]().

Sources: [lib/src/types/structure.rs:110-141](), [lib/src/types/structure.rs:143-154]()

### Field Processing and Type Mapping

The conversion process handles various protobuf field types and maps them to YARA-compatible `TypeValue` variants. For example, integer fields are mapped to `TypeValue::Integer`, and nested messages are mapped to nested `Struct` instances.

Sources: [lib/src/types/structure.rs:95-108](), [lib/src/types/structure.rs:143-154]()

## Field Options and Access Control

The module system provides extensive field-level configuration through Protocol Buffer options.

### Field Option Types

| Option | Type | Purpose | Example |
|--------|------|---------|---------|
| `name` | `string` | Override field name in YARA rules [proto/src/yara.proto:29-29](). | `[(yara.field_options).name = "meta"]` |
| `ignore` | `bool` | Exclude field from YARA rule access [proto/src/yara.proto:37-37](). | `[(yara.field_options).ignore = true]` |
| `fmt` | `string` | Formatting hint (e.g., hex, timestamp) [proto/src/yara.proto:98-98](). | `[(yara.field_options).fmt = "x"]` |
| `acl` | `AclEntry[]` | Feature-based access control [proto/src/yara.proto:84-84](). | See ACL System below. |
| `deprecation_notice` | `message` | Warning for deprecated fields [proto/src/yara.proto:103-103](). | `[(yara.field_options).deprecation_notice = {...}]` |

Sources: [proto/src/yara.proto:16-104](), [lib/src/types/structure.rs:95-108]()

### Access Control List (ACL) System

The ACL system allows restricting field access based on compiler features. An `AclEntry` defines conditions like `accept_if` or `reject_if` [lib/src/types/structure.rs:68-74](). If a rule uses a field without the required features, the compiler emits a custom error using the `error_title` and `error_label` defined in the `.proto` file [lib/src/types/structure.rs:35-51]().

Sources: [lib/src/types/structure.rs:25-74](), [proto/src/yara.proto:131-136]()

## Function Exporting and Mangling

Modules can export Rust functions to be called from YARA rules. These functions are identified by "mangled" names that encode argument and return types [lib/src/types/func.rs:12-46]().

### Mangling Format
Mangled names follow the pattern: `[<type name>::]<func name>@<arguments>@<return type>` [lib/src/types/func.rs:20-20]().
- `i`: integer
- `f`: float
- `b`: bool
- `s`: string
- `r`: regexp
- `u`: indicates the value may be undefined [lib/src/types/func.rs:29-46]().

Sources: [lib/src/types/func.rs:12-81](), [macros/src/wasm_export.rs:70-138]()

## Testing and Validation

Modules are validated by comparing their output against "golden" files. The test suite Decodes IHEX-encoded test data, runs the module, and serializes the resulting protobuf to YAML for comparison [lib/src/modules/tests.rs:65-105]().

Sources: [lib/src/modules/tests.rs:107-174](), [lib/src/modules/tests.rs:176-200]()

---

# Page: File Format Modules

# File Format Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/src/modules/console.rs](lib/src/modules/console.rs)
- [lib/src/modules/dotnet/mod.rs](lib/src/modules/dotnet/mod.rs)
- [lib/src/modules/elf/mod.rs](lib/src/modules/elf/mod.rs)
- [lib/src/modules/elf/tests/mod.rs](lib/src/modules/elf/tests/mod.rs)
- [lib/src/modules/hash/mod.rs](lib/src/modules/hash/mod.rs)
- [lib/src/modules/hash/tests/mod.rs](lib/src/modules/hash/tests/mod.rs)
- [lib/src/modules/lnk/mod.rs](lib/src/modules/lnk/mod.rs)
- [lib/src/modules/magic/mod.rs](lib/src/modules/magic/mod.rs)
- [lib/src/modules/magic/tests/mod.rs](lib/src/modules/magic/tests/mod.rs)
- [lib/src/modules/math.rs](lib/src/modules/math.rs)
- [lib/src/modules/mod.rs](lib/src/modules/mod.rs)
- [lib/src/modules/pe/mod.rs](lib/src/modules/pe/mod.rs)
- [lib/src/modules/string.rs](lib/src/modules/string.rs)
- [lib/src/modules/test_proto2/mod.rs](lib/src/modules/test_proto2/mod.rs)
- [lib/src/modules/tests.rs](lib/src/modules/tests.rs)
- [lib/src/modules/time.rs](lib/src/modules/time.rs)
- [lib/src/modules/vt/homoglyphs.rs](lib/src/modules/vt/homoglyphs.rs)
- [lib/src/modules/vt/mod.rs](lib/src/modules/vt/mod.rs)
- [lib/src/types/func.rs](lib/src/types/func.rs)
- [ls/src/features/completion.rs](ls/src/features/completion.rs)
- [ls/src/tests/testdata/completion8.response.json](ls/src/tests/testdata/completion8.response.json)
- [ls/src/tests/testdata/signature_help2.response.json](ls/src/tests/testdata/signature_help2.response.json)
- [macros/src/wasm_export.rs](macros/src/wasm_export.rs)
- [site/content/docs/modules/console.md](site/content/docs/modules/console.md)
- [site/content/docs/modules/dotnet.md](site/content/docs/modules/dotnet.md)
- [site/content/docs/modules/elf.md](site/content/docs/modules/elf.md)
- [site/content/docs/modules/hash.md](site/content/docs/modules/hash.md)
- [site/content/docs/modules/lnk.md](site/content/docs/modules/lnk.md)
- [site/content/docs/modules/macho.md](site/content/docs/modules/macho.md)
- [site/content/docs/modules/math.md](site/content/docs/modules/math.md)
- [site/content/docs/modules/modules.md](site/content/docs/modules/modules.md)
- [site/content/docs/modules/pe.md](site/content/docs/modules/pe.md)
- [site/content/docs/modules/string.md](site/content/docs/modules/string.md)
- [site/content/docs/modules/time.md](site/content/docs/modules/time.md)

</details>



File format modules provide specialized analysis capabilities for different binary file formats commonly encountered in malware analysis and reverse engineering. These modules parse file structures, extract metadata, and expose format-specific attributes and functions that can be used in YARA rules to create more precise and targeted detection logic.

For information about creating custom modules, see [Creating Custom Modules](#3.2). For details about the overall module system architecture, see [Module System](#1.3).

## Overview

File format modules in YARA-X analyze binary file structures and expose their contents through a standardized interface. Each module is responsible for parsing a specific file format, extracting relevant metadata, and providing both structured data fields and specialized functions for rule writers.

**File Format Module Architecture**

```mermaid
graph TB
    subgraph "YARA Rule Engine"
        Rules["YARA Rules"]
        Scanner["Scanner Engine"]
    end
    
    subgraph "Module System Core"
        ModuleRegistry["Module Registry"]
        ModuleInterface["RegisteredModule Trait"]
    end
    
    subgraph "File Format Modules"
        PE["pe::parser::PE"]
        MachO["macho::parser::MachO"] 
        DotNet["dotnet::parser::Dotnet"]
        ELF["elf::parser::ElfParser"]
        DEX["dex::parser::Dex"]
    end
    
    subgraph "Protocol Buffer Integration"
        PEProto["protos::pe::PE"]
        MachOProto["protos::macho::Macho"]
        DotNetProto["protos::dotnet::Dotnet"]
        ELFProto["protos::elf::ELF"]
        DEXProto["protos::dex::Dex"]
    end
    
    subgraph "Binary Data"
        BinaryInput["File Content"]
    end
    
    Rules --> Scanner
    Scanner --> ModuleRegistry
    ModuleRegistry --> ModuleInterface
    
    ModuleInterface --> PE
    ModuleInterface --> MachO
    ModuleInterface --> DotNet
    ModuleInterface --> ELF
    ModuleInterface --> DEX
    
    PE --> PEProto
    MachO --> MachOProto
    DotNet --> DotNetProto
    ELF --> ELFProto
    DEX --> DEXProto
    
    BinaryInput --> PE
    BinaryInput --> MachO
    BinaryInput --> DotNet
    BinaryInput --> ELF
    BinaryInput --> DEX
```

Sources: [lib/src/modules/mod.rs:39-63](), [lib/src/modules/mod.rs:152-155](), [lib/src/modules/pe/mod.rs:42-43](), [lib/src/modules/elf/mod.rs:33-34]()

## Available File Format Modules

The following table summarizes the file format modules available in YARA-X:

| Module | File Format | Primary Use Cases | Key Features |
|--------|-------------|------------------|--------------|
| `pe` | Windows Portable Executable | Windows executables, DLLs | Import/export analysis, resources, Authenticode signatures, RVA-to-offset conversion |
| `macho` | macOS Mach-O | macOS/iOS binaries | Universal (fat) binaries, load commands, code signatures |
| `dotnet` | .NET Assemblies | .NET executables | Metadata tables, streams, GUIDs, user types |
| `elf` | Linux ELF | Linux binaries | Section headers, symbol tables, `telfhash` (TLSH fuzzy hashing) |
| `dex` | Android DEX | Android applications | Class definitions, methods, strings, prototypes |
| `lnk` | Windows Shortcuts | LNK files | Target paths, command line arguments, volume metadata |

Sources: [lib/src/modules/mod.rs:182-220](), [lib/src/modules/pe/mod.rs:1-5](), [lib/src/modules/elf/mod.rs:1-5]()

## Parsing Pipeline

File format modules follow a common parsing pipeline that transforms raw binary data into structured information accessible from YARA rules. The core of this pipeline is the `main_fn` defined in the `RegisteredModule` trait.

**File Format Parsing Pipeline**

```mermaid
flowchart TD
    BinaryData["Binary File Data"]
    
    subgraph "Scanner Context"
        Scanner["Scanner::scan()"]
        ModuleExec["Module Execution"]
    end
    
    subgraph "Module Implementation"
        MainFn["main_fn(data, meta)"]
        ParserCall["Parser::parse(data)"]
        NomParser["nom Parser Combinators"]
    end
    
    subgraph "Protocol Buffer Output"
        ProtoMsg["protobuf::MessageFull"]
        ModuleOutput["Module Output (Protobuf)"]
    end
    
    subgraph "YARA Rule Interface"
        ModuleFields["Protobuf Fields"]
        ExportedFunctions["#[module_export] Functions"]
    end
    
    BinaryData --> Scanner
    Scanner --> ModuleExec
    ModuleExec --> MainFn
    
    MainFn --> ParserCall
    ParserCall --> NomParser
    
    NomParser --> ProtoMsg
    ProtoMsg --> ModuleOutput
    
    ModuleOutput --> ModuleFields
    ModuleOutput --> ExportedFunctions
```

Sources: [lib/src/modules/mod.rs:50-54](), [lib/src/modules/mod.rs:96-104](), [lib/src/modules/pe/mod.rs:38-50](), [lib/src/modules/elf/mod.rs:29-37]()

## Common Implementation Patterns

All file format modules share several common implementation patterns to ensure consistency and performance.

### Module Registration
Modules use the `register_module!` macro to integrate with the scanner. This macro handles inventory collection and links the module name to its root protobuf message and main parsing function.

```rust
register_module!("pe", PE, main);
```

Sources: [lib/src/modules/mod.rs:127-146](), [lib/src/modules/pe/mod.rs:1-10]()

### Exported Functions
Modules expose specialized logic through functions marked with the `#[module_export]` attribute. These functions can be global to the module or associated as methods of specific protobuf structures.

```rust
#[module_export]
fn rva_to_offset(ctx: &ScanContext, rva: i64) -> Option<i64>

#[module_export(method_of = "vt.net.EnrichedIP")]
fn in_range(ctx: &mut ScanContext, ip: Rc<Struct>, cidr: RuntimeString) -> bool
```

Sources: [lib/src/modules/pe/mod.rs:74-75](), [lib/src/modules/vt/mod.rs:60-61]()

### Performance Optimizations
Modules often use thread-local caches for expensive operations like hashing or checksum calculation to avoid redundant work during rule evaluation.

```rust
thread_local!(
    static IMPHASH_CACHE: RefCell<Option<String>> = const { RefCell::new(None) };
    static CHECKSUM_CACHE: RefCell<Option<i64>> = const { RefCell::new(None) };
);
```

Sources: [lib/src/modules/pe/mod.rs:31-36](), [lib/src/modules/elf/mod.rs:23-27]()

## Testing Framework

YARA-X employs a "golden file" testing system for modules. Test data is stored as compressed Intel HEX files (`.in.zip`) to avoid keeping raw malware binaries in the repository. The module output is compared against a YAML-serialized expected output (`.out`).

Sources: [lib/src/modules/tests.rs:11-27](), [lib/src/modules/tests.rs:107-174]()

## Major Module Detail Pages

For deep technical details on specific modules, refer to their respective child pages:

*   **[PE Module](#3.1.1)** — Comprehensive analysis of Windows Portable Executables, including rich headers, section entropy, imports/exports, and digital signature verification.
*   **[Mach-O Module](#3.1.2)** — Parsing of macOS/iOS binaries, supporting multi-architecture fat files, load commands, and entitlements.
*   **[Other Modules](#3.1.3)** — Documentation for ELF, DEX, LNK, and utility modules like `math`, `hash`, `string`, `time`, and `console`.

Sources: [lib/src/modules/mod.rs:157-220]()

---

# Page: PE Module

# PE Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/src/compiler/base64.rs](lib/src/compiler/base64.rs)
- [lib/src/modules/dotnet/parser.rs](lib/src/modules/dotnet/parser.rs)
- [lib/src/modules/dotnet/tests/testdata/types2.dll.in.zip](lib/src/modules/dotnet/tests/testdata/types2.dll.in.zip)
- [lib/src/modules/dotnet/tests/testdata/types2.dll.out](lib/src/modules/dotnet/tests/testdata/types2.dll.out)
- [lib/src/modules/pe/authenticode.rs](lib/src/modules/pe/authenticode.rs)
- [lib/src/modules/pe/parser.rs](lib/src/modules/pe/parser.rs)
- [lib/src/modules/pe/rva2off.rs](lib/src/modules/pe/rva2off.rs)
- [lib/src/modules/pe/tests/testdata/00a1067fc96eb2c1d440bb5b44b32f43b9900fdd3a65c985d65a63b8f1535ef5.out](lib/src/modules/pe/tests/testdata/00a1067fc96eb2c1d440bb5b44b32f43b9900fdd3a65c985d65a63b8f1535ef5.out)
- [lib/src/modules/pe/tests/testdata/111aeddc6a6dbf64b28cb565aa12af9ee3cc0a56ce31e4da0068cf6b474c3288.out](lib/src/modules/pe/tests/testdata/111aeddc6a6dbf64b28cb565aa12af9ee3cc0a56ce31e4da0068cf6b474c3288.out)
- [lib/src/modules/pe/tests/testdata/130f9b2e65bfceae8d9e7cbe205471fc8ee34c3d9996f77baa3c3ab47a3b3068.in.zip](lib/src/modules/pe/tests/testdata/130f9b2e65bfceae8d9e7cbe205471fc8ee34c3d9996f77baa3c3ab47a3b3068.in.zip)
- [lib/src/modules/pe/tests/testdata/130f9b2e65bfceae8d9e7cbe205471fc8ee34c3d9996f77baa3c3ab47a3b3068.out](lib/src/modules/pe/tests/testdata/130f9b2e65bfceae8d9e7cbe205471fc8ee34c3d9996f77baa3c3ab47a3b3068.out)
- [lib/src/modules/pe/tests/testdata/1e435fea9ced78bd31ae8320a894df290cdf8a262ba1b50c9b116caa26983145.in.zip](lib/src/modules/pe/tests/testdata/1e435fea9ced78bd31ae8320a894df290cdf8a262ba1b50c9b116caa26983145.in.zip)
- [lib/src/modules/pe/tests/testdata/1e435fea9ced78bd31ae8320a894df290cdf8a262ba1b50c9b116caa26983145.out](lib/src/modules/pe/tests/testdata/1e435fea9ced78bd31ae8320a894df290cdf8a262ba1b50c9b116caa26983145.out)
- [lib/src/modules/pe/tests/testdata/3df167b04c52b47ae634b8114671ad3b7bf4e8af62a38a3d4bc0903f474ae2d9.in.zip](lib/src/modules/pe/tests/testdata/3df167b04c52b47ae634b8114671ad3b7bf4e8af62a38a3d4bc0903f474ae2d9.in.zip)
- [lib/src/modules/pe/tests/testdata/3df167b04c52b47ae634b8114671ad3b7bf4e8af62a38a3d4bc0903f474ae2d9.out](lib/src/modules/pe/tests/testdata/3df167b04c52b47ae634b8114671ad3b7bf4e8af62a38a3d4bc0903f474ae2d9.out)
- [lib/src/modules/pe/tests/testdata/468052beb89bfb145169920f647472753c45756d672bee7fffed75279ed9c20a.in.zip](lib/src/modules/pe/tests/testdata/468052beb89bfb145169920f647472753c45756d672bee7fffed75279ed9c20a.in.zip)
- [lib/src/modules/pe/tests/testdata/468052beb89bfb145169920f647472753c45756d672bee7fffed75279ed9c20a.out](lib/src/modules/pe/tests/testdata/468052beb89bfb145169920f647472753c45756d672bee7fffed75279ed9c20a.out)
- [lib/src/modules/pe/tests/testdata/6758569a317d95008a9a5641376335c737bc0900393f89f93b8f3c9a265dc790.out](lib/src/modules/pe/tests/testdata/6758569a317d95008a9a5641376335c737bc0900393f89f93b8f3c9a265dc790.out)
- [lib/src/modules/pe/tests/testdata/6d3bbd6f3b6e11d83526c08e3ccdf0663afed2728226ad5ec6707d4dd7d2e64e.out](lib/src/modules/pe/tests/testdata/6d3bbd6f3b6e11d83526c08e3ccdf0663afed2728226ad5ec6707d4dd7d2e64e.out)
- [lib/src/modules/pe/tests/testdata/70211a3f90376bbc61f49c22a63075d1d4ddd53f0aefa976216c46e6ba39a9f4.out](lib/src/modules/pe/tests/testdata/70211a3f90376bbc61f49c22a63075d1d4ddd53f0aefa976216c46e6ba39a9f4.out)
- [lib/src/modules/pe/tests/testdata/7bd1de9bcd32c628d326e7647645c6df8c1ed548b36888e95f8a5b581fc4b35e.out](lib/src/modules/pe/tests/testdata/7bd1de9bcd32c628d326e7647645c6df8c1ed548b36888e95f8a5b581fc4b35e.out)
- [lib/src/modules/pe/tests/testdata/9d8196aa4afce055daa9edb3130efa9e3ddb8b19f6d664e95f8d0e103866ea22.out](lib/src/modules/pe/tests/testdata/9d8196aa4afce055daa9edb3130efa9e3ddb8b19f6d664e95f8d0e103866ea22.out)
- [lib/src/modules/pe/tests/testdata/bd15a7227770d89546e0a16e4c8da45937d970baa810827a7ceb17abd3138fec.in.zip](lib/src/modules/pe/tests/testdata/bd15a7227770d89546e0a16e4c8da45937d970baa810827a7ceb17abd3138fec.in.zip)
- [lib/src/modules/pe/tests/testdata/bd15a7227770d89546e0a16e4c8da45937d970baa810827a7ceb17abd3138fec.out](lib/src/modules/pe/tests/testdata/bd15a7227770d89546e0a16e4c8da45937d970baa810827a7ceb17abd3138fec.out)
- [lib/src/modules/pe/tests/testdata/bf191e20cc1a441e89c3de23abcf05443e0bc168bb78397b041502f4f33361b9.in.zip](lib/src/modules/pe/tests/testdata/bf191e20cc1a441e89c3de23abcf05443e0bc168bb78397b041502f4f33361b9.in.zip)
- [lib/src/modules/pe/tests/testdata/bf191e20cc1a441e89c3de23abcf05443e0bc168bb78397b041502f4f33361b9.out](lib/src/modules/pe/tests/testdata/bf191e20cc1a441e89c3de23abcf05443e0bc168bb78397b041502f4f33361b9.out)
- [lib/src/modules/pe/tests/testdata/c7dce6c950735bfcf2125be8eb1f3dd468eeb56a1c615c34f95bf38cb58b7d3a.in.zip](lib/src/modules/pe/tests/testdata/c7dce6c950735bfcf2125be8eb1f3dd468eeb56a1c615c34f95bf38cb58b7d3a.in.zip)
- [lib/src/modules/pe/tests/testdata/c7dce6c950735bfcf2125be8eb1f3dd468eeb56a1c615c34f95bf38cb58b7d3a.out](lib/src/modules/pe/tests/testdata/c7dce6c950735bfcf2125be8eb1f3dd468eeb56a1c615c34f95bf38cb58b7d3a.out)
- [lib/src/modules/utils/asn1.rs](lib/src/modules/utils/asn1.rs)

</details>



The PE Module is a core component of YARA-X that enables parsing and analysis of Windows Portable Executable (PE) files. It extracts metadata, structures, and content from PE files to make them available for YARA rules. This module provides access to PE-specific features including section information, imports, exports, resources, .NET metadata, and Authenticode signatures.

For information about the PE Module's integration with the overall module system, see [Module System](#1.3).

## Architecture Overview

The PE Module consists of several interrelated components that work together to parse and analyze PE files.

```mermaid
graph TD
    subgraph "PE Module Implementation"
        PE_parse["PE::parse()"]
        PE_struct["PE<'a> struct"]
        AuthenticodeParser["AuthenticodeParser"]
        DotnetParser["Dotnet::parse()"]
        parse_dos_header["parse_dos_header()"]
        parse_pe_header["parse_pe_header()"]
        parse_opt_header["parse_opt_header()"]
        parse_rich_header["parse_rich_header()"]
    end

    PE_parse --> parse_dos_header
    PE_parse --> parse_pe_header  
    PE_parse --> parse_opt_header
    PE_parse --> PE_struct
    
    PE_struct --> get_sections["get_sections()"]
    PE_struct --> get_resources["get_resources()"]
    PE_struct --> get_imports["get_imports()"]
    PE_struct --> get_exports["get_exports()"]
    PE_struct --> get_signatures["get_signatures()"]
    PE_struct --> get_rich_header["get_rich_header()"]
    
    get_rich_header --> parse_rich_header
    get_signatures --> AuthenticodeParser
    
    YARA_Rule --> DotnetParser
    DotnetParser --> PE_parse
```

**PE Module Core Components**

The module's core functionality is implemented in the `PE` struct which represents a Windows Portable Executable file. This struct uses lazy initialization with `OnceCell` for performance, parsing components only when accessed through getter methods. The `.NET` parser builds upon the base PE parser to extract CLI metadata.

Sources: [lib/src/modules/pe/parser.rs:43-105](), [lib/src/modules/pe/authenticode.rs:93-104](), [lib/src/modules/dotnet/parser.rs:52-128]()

## PE Data Structure and Access

The PE module exposes parsed PE file information through both internal Rust structs and protobuf messages for YARA rule integration.

**Internal PE Struct Layout**

```mermaid
classDiagram
    class PE {
        +&'a [u8] data
        +&'a [u8] dos_stub
        +OnceCell~Option~RichHeader~~ rich_header
        +&'a [u8] directory
        +OnceCell~Option~u32~~ entry_point
        +Vec~Section~ sections
        +OnceCell~Option~DllImports~~ imports
        +OnceCell~Option~ExportInfo~~ exports
        +OnceCell~Option~Vec~AuthenticodeSignature~~~ signatures
        +DOSHeader dos_hdr
        +PEHeader pe_hdr
        +OptionalHeader optional_hdr
    }
    
    class Section {
        +&'a BStr name
        +Option~&'a BStr~ full_name
        +u32 virtual_size
        +u32 virtual_address
        +u32 raw_data_size
        +u32 raw_data_offset
        +u32 characteristics
    }
    
    class AuthenticodeSignature {
        +SignerInfo signer_info
        +&'a [u8] signer_info_digest
        +DigestInfo authenticode_digest
        +Vec~Certificate~ certificates
        +Vec~AuthenticodeCountersign~ countersignatures
        +bool verified
    }
    
    class RichHeader {
        +usize offset
        +u32 key
        +&'a [u8] raw_data
        +Vec~u8~ clear_data
        +Vec~(u16, u16, u32)~ tools
    }
    
    PE "1" --> "*" Section : contains
    PE "1" --> "0..1" RichHeader : has
    PE "1" --> "*" AuthenticodeSignature : contains
```

**Key Access Methods**

| Method | Return Type | Description |
|--------|-------------|-------------|
| `get_sections()` | `&[Section]` | Returns section table entries [lib/src/modules/pe/parser.rs:310-312]() |
| `get_rich_header()` | `Option<&RichHeader>` | Rich header with compiler info [lib/src/modules/pe/parser.rs:326-334]() |
| `get_imports()` | `Option<&DllImports>` | DLL imports with function names [lib/src/modules/pe/parser.rs:458-466]() |
| `get_exports()` | `Option<&ExportInfo>` | Exported functions [lib/src/modules/pe/parser.rs:489-491]() |
| `get_signatures()` | `&[AuthenticodeSignature]` | Code signatures [lib/src/modules/pe/parser.rs:494-500]() |
| `rva_to_offset()` | `Option<u32>` | Converts RVA to file offset [lib/src/modules/pe/parser.rs:268-284]() |

Sources: [lib/src/modules/pe/parser.rs:43-105](), [lib/src/modules/pe/authenticode.rs:468-478]()

## Parsing Process

The PE Module uses a multi-stage parsing process with lazy initialization for optimal performance.

**Initial Parsing Flow**

```mermaid
sequenceDiagram
    participant Client
    participant PE_parse["PE::parse()"]
    participant parse_dos_header
    participant parse_pe_header  
    participant parse_opt_header
    participant parse_section
    
    Client->>PE_parse: "parse(&[u8])"
    PE_parse->>parse_dos_header: "parse_dos_header(data)"
    parse_dos_header-->>PE_parse: "DOSHeader"
    
    PE_parse->>parse_pe_header: "parse_pe_header(pe)"
    parse_pe_header-->>PE_parse: "PEHeader"
    
    PE_parse->>parse_opt_header: "parse_opt_header()"
    parse_opt_header-->>PE_parse: "OptionalHeader"
    
    loop "For each section"
        PE_parse->>parse_section: "parse_section(string_table)"
        parse_section-->>PE_parse: "Section"
    end
    
    PE_parse-->>Client: "PE struct"
```

The main `PE::parse()` method performs initial header parsing, while complex structures like imports, exports, resources, and signatures are parsed on-demand using `OnceCell` for caching.

Sources: [lib/src/modules/pe/parser.rs:200-261](), [lib/src/modules/pe/parser.rs:543-608](), [lib/src/modules/pe/parser.rs:610-643](), [lib/src/modules/pe/parser.rs:494-500]()

## Key Features

### Section Parsing

The PE Module parses PE sections during initial file parsing. Each section contains code, data, or resources with specific memory layout properties.

**Section Structure**

| Field | Type | Description |
|-------|------|-------------|
| `name` | `&BStr` | 8-byte section name (null-trimmed) |
| `full_name` | `Option<&BStr>` | Extended name from string table |
| `virtual_address` | `u32` | RVA where section loads |
| `virtual_size` | `u32` | Size in memory |
| `raw_data_offset` | `u32` | File offset of section data |
| `raw_data_size` | `u32` | Size in file |
| `characteristics` | `u32` | Section attributes (executable, writable, etc.) |

The `get_sections()` method returns sections in their original order. GNU compiler-generated files may use string table references for long section names, which are resolved in `parse_section`.

Sources: [lib/src/modules/pe/parser.rs:310-312](), [lib/src/modules/pe/parser.rs:837-919]()

### Rich Header Parsing

The Rich header is an undocumented Microsoft compiler signature containing toolchain metadata. It appears between the DOS stub and PE header, encrypted with XOR.

**Rich Header Structure**

```mermaid
flowchart TD
    dos_stub["DOS Stub Data"] --> search_rich["Search for 'Rich' tag (backwards)"]
    search_rich --> extract_key["Extract XOR key (4 bytes after 'Rich')"]
    extract_key --> search_dans["Search for encrypted 'DanS' tag"]
    search_dans --> decrypt_data["XOR decrypt with key"]
    decrypt_data --> parse_tools["Parse tool entries (toolid, version, count)"]
    parse_tools --> rich_header["RichHeader struct"]
```

The `parse_rich_header()` method searches for the "Rich" signature using `memmem::rfind()`, extracts the XOR key, and decrypts the tool entries.

Sources: [lib/src/modules/pe/parser.rs:326-334](), [lib/src/modules/pe/parser.rs:767-835]()

### .NET Metadata Parsing

The `Dotnet` parser extracts Common Language Infrastructure (CLI) metadata from PE files. It identifies the CLI header via the `IMAGE_DIRECTORY_ENTRY_COM_DESCRIPTOR` directory entry.

**CLI Metadata Streams**

| Stream Name | Description |
|-------------|-------------|
| `#Strings` | Null-terminated UTF-8 strings [lib/src/modules/dotnet/parser.rs:183-184]() |
| `#US` | User strings (UTF-16) [lib/src/modules/dotnet/parser.rs:185-186]() |
| `#Blob` | Sequences of bytes [lib/src/modules/dotnet/parser.rs:187-188]() |
| `#GUID` | Sequence of 128-bit GUIDs [lib/src/modules/dotnet/parser.rs:189-190]() |
| `#~` or `#-` | Optimized or unoptimized metadata tables [lib/src/modules/dotnet/parser.rs:178-181]() |

Sources: [lib/src/modules/dotnet/parser.rs:133-162](), [lib/src/modules/dotnet/parser.rs:171-193]()

### Authenticode Signature Verification

The PE Module provides comprehensive Authenticode signature parsing and verification through the `AuthenticodeParser`. This validates both file integrity and certificate chains using ASN.1 structures.

**Authenticode Verification Process**

```mermaid
flowchart TD
    pe_file["PE File"] --> compute_hash["PE implements AuthenticodeHasher::hash()"]
    pe_file --> extract_cert["Extract certificate table"]
    
    compute_hash --> our_hash["Computed authenticode hash"]
    extract_cert --> parse_content["AuthenticodeParser::parse()"]
    
    parse_content --> signed_data["Parse SignedData structure"]
    signed_data --> signer_info["Extract SignerInfo"]
    signed_data --> stored_hash["Extract stored hash from SpcIndirectDataContent"]
    
    our_hash --> compare_hashes["Compare hashes"]
    stored_hash --> compare_hashes
    
    signer_info --> verify_signer["verify_signer_info()"]
    verify_signer --> cert_chain["Build certificate chain"]
    cert_chain --> validate_chain["Validate chain to root"]
```

**Key Verification Steps**

1. **Hash Computation**: `AuthenticodeHasher::hash()` computes the digest excluding the checksum, security directory, and the certificate table itself [lib/src/modules/pe/parser.rs:107-195]().
2. **Signature Parsing**: `AuthenticodeParser::parse()` extracts `SignedData`, `SignerInfo`, and certificate chains from the DER-encoded security directory [lib/src/modules/pe/authenticode.rs:91-157]().
3. **ASN.1 Utilities**: Uses custom ASN.1 structures in `lib/src/modules/utils/asn1.rs` to handle `ContentInfo`, `SignedData`, and `SignerInfo` [lib/src/modules/utils/asn1.rs:119-204]().

Sources: [lib/src/modules/pe/authenticode.rs:91-335](), [lib/src/modules/pe/parser.rs:107-195](), [lib/src/modules/utils/asn1.rs:167-194]()

## Implementation Details

### RVA to Offset Conversion

Converting Relative Virtual Addresses (RVAs) to file offsets is handled by `rva_to_offset`. The logic accounts for section alignment and handles edge cases where `file_alignment` is small or non-standard.

**RVA Translation Logic**

```mermaid
flowchart TD
    rva_input["Input RVA"] --> rva2off["rva2off::rva_to_offset()"]
    rva2off --> check_sections["Iterate through sections"]
    check_sections --> in_section{"RVA within section?"}
    in_section -->|"Yes"| align_logic["Round down offset by file_alignment"]
    align_logic --> calc_offset["offset = rva - virtual_address + raw_data_offset"]
    in_section -->|"No"| next_section["Try next section"]
    calc_offset --> return_offset["Return Some(offset)"]
```

Sources: [lib/src/modules/pe/rva2off.rs:19-104](), [lib/src/modules/pe/parser.rs:268-304]()

### Performance Optimization via Lazy Parsing

The PE Module uses lazy initialization with `OnceCell` to parse expensive structures only when accessed.

| Component | Getter Method | Cache Field |
|-----------|---------------|-------------|
| Rich Header | `get_rich_header()` | `rich_header: OnceCell` [lib/src/modules/pe/parser.rs:53]() |
| Imports | `get_imports()` | `imports: OnceCell` [lib/src/modules/pe/parser.rs:89]() |
| Exports | `get_exports()` | `exports: OnceCell` [lib/src/modules/pe/parser.rs:95]() |
| Signatures | `get_signatures()` | `signatures: OnceCell` [lib/src/modules/pe/parser.rs:75]() |
| Resources | `get_resources()` | `resources: OnceCell` [lib/src/modules/pe/parser.rs:72]() |

Sources: [lib/src/modules/pe/parser.rs:43-105](), [lib/src/modules/pe/parser.rs:365-373](), [lib/src/modules/pe/parser.rs:458-466]()

## Error Handling

The module handles malformed files via `nom` parser results and custom error types. The Authenticode parser defines specific `ParseError` variants for invalid signatures [lib/src/modules/pe/authenticode.rs:33-67](). The .NET parser similarly uses a dedicated `Error` enum for CLI-specific failures [lib/src/modules/dotnet/parser.rs:28-36]().

Sources: [lib/src/modules/pe/parser.rs:198-261](), [lib/src/modules/pe/authenticode.rs:33-67](), [lib/src/modules/dotnet/parser.rs:28-36]()

---

# Page: Mach-O Module

# Mach-O Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/src/modules/macho/mod.rs](lib/src/modules/macho/mod.rs)
- [lib/src/modules/macho/parser.rs](lib/src/modules/macho/parser.rs)
- [lib/src/modules/macho/tests/mod.rs](lib/src/modules/macho/tests/mod.rs)
- [lib/src/modules/macho/tests/testdata/01ac68a14f0ff5faa72bb33e768bfaae4d21de61f776e2405324c498ef52b21b.out](lib/src/modules/macho/tests/testdata/01ac68a14f0ff5faa72bb33e768bfaae4d21de61f776e2405324c498ef52b21b.out)
- [lib/src/modules/macho/tests/testdata/36683ce8ec4ab6c07330930b523ee0d68b2b410f654a30c70250da890cfbf3c9.in.zip](lib/src/modules/macho/tests/testdata/36683ce8ec4ab6c07330930b523ee0d68b2b410f654a30c70250da890cfbf3c9.in.zip)
- [lib/src/modules/macho/tests/testdata/36683ce8ec4ab6c07330930b523ee0d68b2b410f654a30c70250da890cfbf3c9.out](lib/src/modules/macho/tests/testdata/36683ce8ec4ab6c07330930b523ee0d68b2b410f654a30c70250da890cfbf3c9.out)
- [lib/src/modules/macho/tests/testdata/3c7879d0b6419b39f9a3ea6372576c25152d9bbc9edafe4953e3eb8ee3a89bad.in.zip](lib/src/modules/macho/tests/testdata/3c7879d0b6419b39f9a3ea6372576c25152d9bbc9edafe4953e3eb8ee3a89bad.in.zip)
- [lib/src/modules/macho/tests/testdata/3c7879d0b6419b39f9a3ea6372576c25152d9bbc9edafe4953e3eb8ee3a89bad.out](lib/src/modules/macho/tests/testdata/3c7879d0b6419b39f9a3ea6372576c25152d9bbc9edafe4953e3eb8ee3a89bad.out)
- [lib/src/modules/macho/tests/testdata/3d27411e4465ae14ab2d02e1f2a6dafb2bb8114803e8b26c0652ce4afccb94e1.out](lib/src/modules/macho/tests/testdata/3d27411e4465ae14ab2d02e1f2a6dafb2bb8114803e8b26c0652ce4afccb94e1.out)
- [lib/src/modules/macho/tests/testdata/4d0725d5c506c7ec26be89ec12b53a00bae94f868ce65a3352177dd6a75797ff.out](lib/src/modules/macho/tests/testdata/4d0725d5c506c7ec26be89ec12b53a00bae94f868ce65a3352177dd6a75797ff.out)
- [lib/src/modules/macho/tests/testdata/4f57ca1fb8889190bf77c26e0fa5794f5eb6e11606e6ba230caa704ce7d7828f.out](lib/src/modules/macho/tests/testdata/4f57ca1fb8889190bf77c26e0fa5794f5eb6e11606e6ba230caa704ce7d7828f.out)
- [lib/src/modules/macho/tests/testdata/5fad2944f6d9e36f6dc21ad3ea79fa394e400276ef05b93daa78717daffcd803.out](lib/src/modules/macho/tests/testdata/5fad2944f6d9e36f6dc21ad3ea79fa394e400276ef05b93daa78717daffcd803.out)
- [lib/src/modules/macho/tests/testdata/8962a76d0aeaee3326cf840de11543c8beebeb768e712bd3b754b5cd3e151356.out](lib/src/modules/macho/tests/testdata/8962a76d0aeaee3326cf840de11543c8beebeb768e712bd3b754b5cd3e151356.out)
- [lib/src/modules/macho/tests/testdata/a1da3d22c5ec85143faf5f69fb18d79cb0e7394c7b5065f74b7ce8c52ace75f1.out](lib/src/modules/macho/tests/testdata/a1da3d22c5ec85143faf5f69fb18d79cb0e7394c7b5065f74b7ce8c52ace75f1.out)
- [lib/src/modules/macho/tests/testdata/a7f31b44e44700104f1780aca996f094e91f3669fc6f99c8b7047e26ec44c168.in.zip](lib/src/modules/macho/tests/testdata/a7f31b44e44700104f1780aca996f094e91f3669fc6f99c8b7047e26ec44c168.in.zip)
- [lib/src/modules/macho/tests/testdata/a7f31b44e44700104f1780aca996f094e91f3669fc6f99c8b7047e26ec44c168.out](lib/src/modules/macho/tests/testdata/a7f31b44e44700104f1780aca996f094e91f3669fc6f99c8b7047e26ec44c168.out)
- [lib/src/modules/macho/tests/testdata/b4f68a58658ceceb368520dafc35b270272ac27b8890d5b3ff0b968170471e2b.out](lib/src/modules/macho/tests/testdata/b4f68a58658ceceb368520dafc35b270272ac27b8890d5b3ff0b968170471e2b.out)
- [lib/src/modules/macho/tests/testdata/chess.out](lib/src/modules/macho/tests/testdata/chess.out)
- [lib/src/modules/macho/tests/testdata/f3cde7740370819a974d1bc7fbeae1946382e3377e64f3162bcc3a5cb34828b7.out](lib/src/modules/macho/tests/testdata/f3cde7740370819a974d1bc7fbeae1946382e3377e64f3162bcc3a5cb34828b7.out)
- [lib/src/modules/macho/tests/testdata/macho_x86_object_file.out](lib/src/modules/macho/tests/testdata/macho_x86_object_file.out)
- [lib/src/modules/macho/tests/testdata/tiny_universal.out](lib/src/modules/macho/tests/testdata/tiny_universal.out)
- [lib/src/modules/modules.rs](lib/src/modules/modules.rs)
- [lib/src/modules/protos/generated/mod.rs](lib/src/modules/protos/generated/mod.rs)

</details>



The Mach-O module provides parsing and analysis capabilities for Apple's Mach-O (Mach Object) binary format used on macOS, iOS, and other Apple platforms. This module extracts metadata from both single-architecture and multi-architecture (FAT/Universal) binaries, including headers, load commands, segments, sections, dynamic libraries, symbols, code signatures, and entitlements.

For information about other file format modules, see [Other Modules](#3.1.3). For general module system architecture, see [Module System](#1.3).

## Module Architecture

The Mach-O module follows a layered architecture that transforms binary data into structured Protocol Buffer messages accessible to YARA rules.

### Parser Pipeline

```mermaid
flowchart TD
    A["Binary Data"] --> B["MachO::parse()"]
    B --> C{"Magic Number Check"}
    C -->|"FAT_MAGIC variants"| D["parse_fat_macho_file()"]
    C -->|"MH_MAGIC variants"| E["parse_macho_file()"]
    
    D --> F["FatArch Structure Array"]
    F --> G["Individual MachOFile Parsing"]
    E --> H["Single MachOFile"]
    G --> H
    
    H --> I["Load Command Processing"]
    I --> J["MachOFile::command()"]
    J --> K["Segment/Section Parsing"]
    J --> L["Dylib Parsing"]
    J --> M["Symbol Table Parsing"]
    J --> N["Code Signature Parsing"]
    
    K --> O["Protobuf Conversion"]
    L --> O
    M --> O
    N --> O
    O --> P["Macho Protocol Buffer"]
```

Sources: [lib/src/modules/macho/parser.rs:157-172](), [lib/src/modules/macho/parser.rs:177-239](), [lib/src/modules/macho/parser.rs:241-451]()

### Data Structure Hierarchy

```mermaid
classDiagram
    class MachO {
        +Option~u32~ fat_magic
        +Vec~FatArch~ archs
        +Vec~MachOFile~ files
        +parse(data) MachO
    }
    
    class MachOFile {
        +Endianness endianness
        +bool is_32_bits
        +MachOHeader header
        +Vec~Segment~ segments
        +Vec~Dylib~ dylibs
        +Option~Symtab~ symtab
        +Vec~String~ exports
        +Vec~String~ imports
        +rva_to_offset(rva) Option~u64~
    }
    
    class FatArch {
        +u32 cputype
        +u32 cpusubtype
        +u64 offset
        +u64 size
        +u32 align
        +u32 reserved
    }
    
    class Segment {
        +&[u8] segname
        +u64 vmaddr
        +u64 vmsize
        +Vec~Section~ sections
    }
    
    class Dylib {
        +&[u8] name
        +u32 timestamp
        +u32 current_version
        +u32 compatibility_version
    }
    
    MachO "1" --> "*" FatArch
    MachO "1" --> "*" MachOFile
    MachOFile "1" --> "*" Segment
    MachOFile "1" --> "*" Dylib
    Segment "1" --> "*" Section
```

Sources: [lib/src/modules/macho/parser.rs:140-154](), [lib/src/modules/macho/parser.rs:454-480](), [lib/src/modules/macho/parser.rs:482-492]()

## Core Components

### Parser Implementation

The main parsing logic is implemented in the `MachO` struct with two primary entry points:

- `parse_fat_macho_file()` - Handles multi-architecture binaries with magic numbers `FAT_MAGIC`, `FAT_CIGAM`, `FAT_MAGIC_64`, or `FAT_CIGAM_64`.
- `parse_macho_file()` - Handles single-architecture binaries with magic numbers `MH_MAGIC`, `MH_CIGAM`, `MH_MAGIC_64`, or `MH_CIGAM_64`.

The parser uses the `nom` crate for binary parsing and automatically detects endianness and 32/64-bit architecture from magic numbers.

Sources: [lib/src/modules/macho/parser.rs:32-41](), [lib/src/modules/macho/parser.rs:159-172](), [lib/src/modules/macho/parser.rs:177-239](), [lib/src/modules/macho/parser.rs:241-451]()

### Load Command Processing

The `MachOFile::command()` method processes various load command types using `nom` parsers:

| Load Command | Constant | Purpose |
|--------------|----------|---------|
| LC_SEGMENT/LC_SEGMENT_64 | 0x01/0x19 | Memory segments and sections |
| LC_LOAD_DYLIB | 0x0c | Dynamic library dependencies |
| LC_SYMTAB | 0x02 | Symbol table information |
| LC_CODE_SIGNATURE | 0x1d | Code signature data |
| LC_MAIN | 0x28 | Entry point and stack size |
| LC_UUID | 0x1b | Unique identifier |
| LC_RPATH | 0x1c | Runtime search paths |

Sources: [lib/src/modules/macho/parser.rs:556-681](), [lib/src/modules/macho/parser.rs:92-121]()

### Multi-Architecture Support

Fat binaries contain multiple architectures in a single file. The parser extracts architecture information and processes each embedded Mach-O file independently:

```mermaid
flowchart LR
    A["FAT Binary"] --> B["fat_header"]
    B --> C["fat_arch[0]<br/>x86_64"]
    B --> D["fat_arch[1]<br/>ARM64"]
    
    C --> E["MachO File 1<br/>offset: fat_arch[0].offset<br/>size: fat_arch[0].size"]
    D --> F["MachO File 2<br/>offset: fat_arch[1].offset<br/>size: fat_arch[1].size"]
    
    E --> G["Individual Parsing"]
    F --> G
```

Sources: [lib/src/modules/macho/parser.rs:214-238]()

## Exported Functions

The module provides several functions accessible from YARA rules, defined in `lib/src/modules/macho/mod.rs`.

### Architecture-Specific Functions

- `file_index_for_arch(type_arg)` - Returns index of Mach-O file for CPU type.
- `file_index_for_arch(type_arg, subtype_arg)` - Returns index for CPU type and subtype.
- `entry_point_for_arch(type_arg)` - Returns entry point offset for architecture.
- `entry_point_for_arch(type_arg, subtype_arg)` - Returns entry point for architecture and subtype.

Sources: [lib/src/modules/macho/mod.rs:50-191]()

### Content Analysis Functions

- `has_entitlement(entitlement)` - Checks for specific entitlements (case-insensitive).
- `has_dylib(dylib_name)` - Checks for dynamic library dependencies (case-insensitive).
- `has_rpath(rpath)` - Checks for runtime paths (case-insensitive).
- `has_import(import)` - Checks for imported symbols (case-insensitive).
- `has_export(export)` - Checks for exported symbols (case-insensitive).

Sources: [lib/src/modules/macho/mod.rs:197-333]()

### Hash Functions

The module provides MD5 hash functions with caching for performance:

- `dylib_hash()` - MD5 hash of sorted, normalized dylib names.
- `entitlement_hash()` - MD5 hash of sorted, normalized entitlements.
- `export_hash()` - MD5 hash of sorted, normalized exports.
- `import_hash()` - MD5 hash of sorted, normalized imports.
- `sym_hash()` - MD5 hash of sorted, normalized symbol table entries.

Sources: [lib/src/modules/macho/mod.rs:336-579](), [lib/src/modules/macho/mod.rs:22-33]()

## Code Signature Processing

The module parses Apple code signatures using the `cs_superblob()` method:

```mermaid
flowchart TD
    A["Code Signature Data"] --> B["CSSuperBlob"]
    B --> C["CSBlobIndex Array"]
    C --> D{"Blob Type"}
    D -->|"CS_MAGIC_EMBEDDED_ENTITLEMENTS"| E["XML Entitlements"]
    D -->|"CS_MAGIC_BLOBWRAPPER"| F["Certificate Data"]
    
    E --> G["roxmltree::Document::parse()"]
    G --> H["Extract Entitlement Keys"]
    
    F --> I["der_parser Parsing"]
    I --> J["X.509 Certificate Chain"]
    J --> K["Extract Subject/Issuer Names"]
```

The parser extracts:
- Entitlements as XML key-value pairs.
- Certificate chains with subject/issuer information.
- Code directory hashes and metadata.

Sources: [lib/src/modules/macho/parser.rs:939-1085](), [lib/src/modules/macho/parser.rs:44-50]()

## Integration with YARA-X

The module integrates with the YARA-X module system through:

1. **Module Registration**: Registered via the feature flag `macho-module` in the central module registry.
2. **Main Entry Point**: The `main()` function in `mod.rs` processes binary data from `ScanContext` and returns a `Macho` protobuf message.
3. **Function Exports**: Functions marked with `#[module_export]` attribute are exposed to YARA rules.
4. **Caching**: Thread-local storage (`DYLIB_MD5_CACHE`, etc.) is used for MD5 hash caching to avoid redundant computations during a scan.

Sources: [lib/src/modules/modules.rs:18-19](), [lib/src/modules/macho/mod.rs:581-593](), [lib/src/modules/macho/mod.rs:22-33]()

## Test Data

The module includes extensive test data located in `lib/src/modules/macho/tests/testdata/`. This includes:
- Multi-architecture binaries (e.g., `tiny_universal.in.zip`).
- Architecture-specific files for x86 and ARM.
- Expected output files (`.out`) in YAML format used for validation.

Sources: [lib/src/modules/macho/tests/mod.rs:7-25](), [lib/src/modules/macho/tests/testdata/tiny_universal.out:1-15]()

---

# Page: Other Modules

# Other Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/fuzz/fuzz_targets/dex_parser.rs](lib/fuzz/fuzz_targets/dex_parser.rs)
- [lib/src/modules/crx/mod.rs](lib/src/modules/crx/mod.rs)
- [lib/src/modules/cuckoo/mod.rs](lib/src/modules/cuckoo/mod.rs)
- [lib/src/modules/cuckoo/schema.rs](lib/src/modules/cuckoo/schema.rs)
- [lib/src/modules/cuckoo/tests/mod.rs](lib/src/modules/cuckoo/tests/mod.rs)
- [lib/src/modules/cuckoo/tests/testdata/1.json](lib/src/modules/cuckoo/tests/testdata/1.json)
- [lib/src/modules/cuckoo/tests/testdata/1.out](lib/src/modules/cuckoo/tests/testdata/1.out)
- [lib/src/modules/cuckoo/tests/testdata/1.yar](lib/src/modules/cuckoo/tests/testdata/1.yar)
- [lib/src/modules/cuckoo/tests/testdata/2.json](lib/src/modules/cuckoo/tests/testdata/2.json)
- [lib/src/modules/cuckoo/tests/testdata/2.out](lib/src/modules/cuckoo/tests/testdata/2.out)
- [lib/src/modules/cuckoo/tests/testdata/2.yar](lib/src/modules/cuckoo/tests/testdata/2.yar)
- [lib/src/modules/dex/mod.rs](lib/src/modules/dex/mod.rs)
- [lib/src/modules/dex/parser.rs](lib/src/modules/dex/parser.rs)
- [lib/src/modules/dex/tests/mod.rs](lib/src/modules/dex/tests/mod.rs)
- [lib/src/modules/dex/tests/testdata/2c96859a5adbb5ab72ac279a57594b86cbcbbd277e9bafea672c51201737d6a3.out](lib/src/modules/dex/tests/testdata/2c96859a5adbb5ab72ac279a57594b86cbcbbd277e9bafea672c51201737d6a3.out)
- [lib/src/modules/dex/tests/testdata/b22108c4e0283e073bddac530bc1286515e078441d92a41e826578e0163d6faf.out](lib/src/modules/dex/tests/testdata/b22108c4e0283e073bddac530bc1286515e078441d92a41e826578e0163d6faf.out)
- [lib/src/modules/dex/tests/testdata/c14c75d58399825287e0ee0fcfede6ec06f93489fb52f70bca2736fae5fceab2.out](lib/src/modules/dex/tests/testdata/c14c75d58399825287e0ee0fcfede6ec06f93489fb52f70bca2736fae5fceab2.out)
- [lib/src/modules/elf/parser.rs](lib/src/modules/elf/parser.rs)
- [lib/src/modules/elf/tests/testdata/0a0a8ae4ef6ddd1fbb707b0822bda1ecdac6e38287f0fd9652be51390047558b.in.zip](lib/src/modules/elf/tests/testdata/0a0a8ae4ef6ddd1fbb707b0822bda1ecdac6e38287f0fd9652be51390047558b.in.zip)
- [lib/src/modules/elf/tests/testdata/0a0a8ae4ef6ddd1fbb707b0822bda1ecdac6e38287f0fd9652be51390047558b.out](lib/src/modules/elf/tests/testdata/0a0a8ae4ef6ddd1fbb707b0822bda1ecdac6e38287f0fd9652be51390047558b.out)
- [lib/src/modules/elf/tests/testdata/71adb87ee8ee76f32f54c70584ef14f67a4bc6f55df3f847c344726405927a1e.in.zip](lib/src/modules/elf/tests/testdata/71adb87ee8ee76f32f54c70584ef14f67a4bc6f55df3f847c344726405927a1e.in.zip)
- [lib/src/modules/elf/tlsh/error.rs](lib/src/modules/elf/tlsh/error.rs)
- [lib/src/modules/elf/tlsh/helper.rs](lib/src/modules/elf/tlsh/helper.rs)
- [lib/src/modules/elf/tlsh/mod.rs](lib/src/modules/elf/tlsh/mod.rs)
- [lib/src/modules/elf/tlsh/tests.rs](lib/src/modules/elf/tlsh/tests.rs)
- [lib/src/modules/lnk/parser.rs](lib/src/modules/lnk/parser.rs)
- [lib/src/modules/vt/typos.rs](lib/src/modules/vt/typos.rs)
- [lib/src/wasm/string.rs](lib/src/wasm/string.rs)

</details>



This document covers YARA-X modules beyond the primary PE and Mach-O file format parsers. It includes specialized file format parsers for ELF, DEX, LNK, and CRX, as well as utility modules and the VirusTotal (VT) threat intelligence module.

## ELF Module (with TLSH)

The ELF module parses Executable and Linkable Format files. A notable feature is the integration of Trend Micro Locality Sensitive Hashing (TLSH) for fuzzy matching of byte streams.

### ELF Parsing Logic
The `ElfParser` uses the `nom` parser combinator library to extract headers, segments, and section information.

```mermaid
graph TD
    subgraph "ElfParser Lifecycle" [lib/src/modules/elf/parser.rs]
        A["ElfParser::new()"] --> B["parse(data)"]
        B --> C["Verify Magic 0x7f454c46"]
        C --> D["Identify Class (32/64-bit)"]
        D --> E["Determine Endianness"]
        E --> F["parse_ehdr (Executable Header)"]
        F --> G["parse_segments (Program Headers)"]
        G --> H["parse_sections (Section Headers)"]
        H --> I["parse_sym_table (.symtab/.dynsym)"]
    end
    
    subgraph "Data Structures" [lib/src/modules/protos/elf.proto]
        J["elf::ELF (Protobuf)"]
        K["elf::Segment"]
        L["elf::Section"]
    end
    
    B -.-> J
    G -.-> K
    H -.-> L
```

### TLSH Fuzzy Hashing
YARA-X includes a native implementation of TLSH, which allows for similarity comparisons between files.

*   **Implementation**: The `TlshBuilder` processes input data using a sliding window of 5 bytes to populate 256 buckets [lib/src/modules/elf/tlsh/mod.rs:193-220]().
*   **Quartiles**: It computes quartiles (Q1, Q2, Q3) from bucket counts to generate the hash [lib/src/modules/elf/tlsh/helper.rs:91-187]().
*   **Distance**: The `diff` function calculates the distance between two hashes, considering length and quartile ratios [lib/src/modules/elf/tlsh/mod.rs:83-113]().

Sources: [lib/src/modules/elf/parser.rs:24-198](), [lib/src/modules/elf/tlsh/mod.rs:37-235](), [lib/src/modules/elf/tlsh/helper.rs:5-50]()

---

## DEX Module (Android)

The DEX module parses Dalvik Executable files used by the Android runtime. It extracts strings, types, methods, and class definitions.

### DEX Parser Architecture
The parser identifies the DEX version and handles both standard and "reverse" endianness.

```mermaid
graph LR
    subgraph "Dex::parse" [lib/src/modules/dex/parser.rs]
        A["parse_dex_header"] --> B["parse_strings"]
        B --> C["parse_types"]
        C --> D["parse_protos"]
        D --> E["parse_fields"]
        E --> F["parse_methods"]
        F --> G["parse_class_defs"]
    end
    
    subgraph "Exported Functions" [lib/src/modules/dex/mod.rs]
        H["checksum()"]
        I["signature()"]
        J["contains_string()"]
    end
    
    A -- "Header Info" --> H
    A -- "Header Info" --> I
    B -- "String Pool" --> J
```

*   **Header Verification**: Validates magic `dex\n` and version [lib/src/modules/dex/parser.rs:75-85]().
*   **Caching**: The module uses `thread_local!` storage to cache `CHECKSUM_CACHE` and `SIGNATURE_CACHE` during a scan to avoid re-calculating Adler32 and SHA1 values [lib/src/modules/dex/mod.rs:17-21]().

Sources: [lib/src/modules/dex/parser.rs:14-168](), [lib/src/modules/dex/mod.rs:1-160]()

---

## LNK and CRX Modules

### Windows LNK Parser
The `LnkParser` extracts metadata from Windows Shell Link files, including file attributes, timestamps, and path information.
*   **Structure**: Parses `SHELL_LINK_HEADER`, `LINKTARGET_IDLIST`, `LINKINFO`, and `STRING_DATA` [lib/src/modules/lnk/parser.rs:31-175]().
*   **Overlay**: Detects data appended after the terminal block as an overlay [lib/src/modules/lnk/parser.rs:154-172]().

### Chrome Extension (CRX) Parser
The CRX module identifies Chrome Browser Extension files and extracts manifest permissions.
*   **Permhash**: Provides a `permhash()` function that returns a SHA-256 hash of the extension's permissions [lib/src/modules/crx/mod.rs:34-67]().

Sources: [lib/src/modules/lnk/parser.rs:19-176](), [lib/src/modules/crx/mod.rs:1-70]()

---

## Cuckoo Module

The Cuckoo module allows YARA rules to match against behavioral reports generated by the Cuckoo Sandbox.

### Behavioral Data Flow
The module receives the Cuckoo JSON report as metadata during the scan.

```mermaid
graph TD
    A["Scan Meta (JSON)"] --> B["serde_json::from_slice"]
    B --> C["schema::CuckooJson"]
    C --> D["LOCAL_DATA (thread_local)"]
    
    subgraph "Query Functions" [lib/src/modules/cuckoo/mod.rs]
        E["network.dns_lookup"]
        F["network.http_request"]
        G["behavior.mutex"]
    end
    
    D --> E
    D --> F
    D --> G
```

*   **Local Storage**: Report data is stored in a `thread_local!` `Rc<CuckooJson>` for efficient access by exported functions [lib/src/modules/cuckoo/mod.rs:11-23]().
*   **Regex Support**: Many functions, such as `network.dns_lookup`, accept a `RegexId` to match against behavioral strings using the YARA-X regex engine [lib/src/modules/cuckoo/mod.rs:49-64]().

Sources: [lib/src/modules/cuckoo/mod.rs:1-146](), [lib/src/modules/cuckoo/schema.rs:7-58]()

---

## VirusTotal Module

The VirusTotal module (`vt`) provides threat intelligence context, focusing on domain permutation detection and IP analysis.

### Domain Permutation Detection
The module identifies visually or structurally similar domains used in phishing or squatting.

| Permutation Type | Description | Algorithm |
| :--- | :--- | :--- |
| **Typo** | Keyboard proximity or common mistakes | `insertion`, `omission`, `replacement`, `doubling`, `swap` |
| **Homoglyph** | Visually similar Unicode characters | `is_homoglyph` character mapping |
| **Bitsquatting** | Single-bit flips in characters | `bitsquatting` logic |
| **Interleaved** | Subdomain or hyphen insertion | `interleaved_subdomain`, `interleaved_hyphen` |

### Typo Detection Logic
The typo algorithms utilize QWERTY keyboard proximity via `qwerty_neighbours` [lib/src/modules/vt/typos.rs:202-246]().

*   **Insertion**: Checks if a character was added near its neighbors [lib/src/modules/vt/typos.rs:11-40]().
*   **Swap**: Detects transposition of two adjacent characters [lib/src/modules/vt/typos.rs:162-194]().
*   **Vowel Swap**: Specifically looks for single vowel substitutions [lib/src/modules/vt/typos.rs:101-120]().

Sources: [lib/src/modules/vt/typos.rs:1-246](), [lib/src/modules/vt/mod.rs:1-235]()

---

## Utility Modules

YARA-X provides several utility modules for common operations:

*   **Hash**: Provides `md5`, `sha1`, `sha256`, and `checksum32` functions.
*   **Math**: Functions for entropy calculation, `mean`, `deviation`, and bitwise operations.
*   **String**: Utilities for string manipulation within rules.
*   **Console**: Allows logging messages to stdout/stderr during rule execution.
*   **Time**: Provides `now()` and timestamp conversion functions.
*   **Magic**: Integration with `libmagic` (if enabled) for file type identification.

### String Runtime Handling
The `RuntimeString` enum handles different string backends in the WASM runtime:
*   `Literal(LiteralId)`: Strings from the rule's literal pool [lib/src/wasm/string.rs:77]().
*   `ScannedDataSlice`: References directly into the file being scanned [lib/src/wasm/string.rs:80]().
*   `Rc(Rc<BString>)`: Dynamically generated strings (e.g., from module functions) [lib/src/wasm/string.rs:87]().

Sources: [lib/src/wasm/string.rs:74-151]()

---

# Page: Creating Custom Modules

# Creating Custom Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ModuleDeveloperGuide.md](docs/ModuleDeveloperGuide.md)
- [examples/custom-module/Cargo.lock](examples/custom-module/Cargo.lock)
- [examples/custom-module/Cargo.toml](examples/custom-module/Cargo.toml)
- [examples/custom-module/build.rs](examples/custom-module/build.rs)
- [examples/custom-module/proto/foobar.proto](examples/custom-module/proto/foobar.proto)
- [examples/custom-module/src/lib.rs](examples/custom-module/src/lib.rs)
- [examples/custom-module/tests/integration.rs](examples/custom-module/tests/integration.rs)
- [lib/src/modules/field_docs.rs](lib/src/modules/field_docs.rs)
- [lib/src/modules/protos/dotnet.proto](lib/src/modules/protos/dotnet.proto)
- [lib/src/modules/protos/elf.proto](lib/src/modules/protos/elf.proto)
- [lib/src/modules/protos/macho.proto](lib/src/modules/protos/macho.proto)
- [lib/src/modules/protos/pe.proto](lib/src/modules/protos/pe.proto)
- [lib/src/modules/protos/test_proto2.proto](lib/src/modules/protos/test_proto2.proto)
- [lib/src/modules/protos/test_proto3.proto](lib/src/modules/protos/test_proto3.proto)
- [lib/src/modules/protos/yara.proto](lib/src/modules/protos/yara.proto)
- [lib/src/modules/test_proto2/tests/mod.rs](lib/src/modules/test_proto2/tests/mod.rs)
- [lib/src/types/structure.rs](lib/src/types/structure.rs)
- [lib/src/variables.rs](lib/src/variables.rs)
- [proto-json/src/yara.proto](proto-json/src/yara.proto)
- [proto-yaml/build.rs](proto-yaml/build.rs)
- [proto-yaml/src/yara.proto](proto-yaml/src/yara.proto)
- [proto/src/yara.proto](proto/src/yara.proto)

</details>



YARA modules allow you to extend YARA-X's capabilities by adding new data structures and functions that can be used in rules. This guide will walk you through the process of creating a custom module, from defining its structure with Protocol Buffers to implementing its functionality and integrating it with the YARA-X framework.

## Module System Architecture

The YARA-X module system uses Protocol Buffers and Rust's build system to create dynamically extensible modules. The build process transforms `.proto` definitions into compiled Rust modules that integrate with the scanner.

### Module Build System Architecture

```mermaid
graph TD
    subgraph "lib/src/modules/protos/"
        ProtoFiles["*.proto files<br/>pe.proto, macho.proto, elf.proto"]
    end
    
    subgraph "lib/build.rs"
        GenerateModuleFiles["generate_module_files()"]
        ProtoCompiler["protobuf_codegen::Codegen"]
        ProtoParser["protobuf_parse::Parser"]
    end
    
    subgraph "Generated Files"
        ModulesRS["src/modules/modules.rs<br/>#[cfg(feature)] mod declarations"]
        AddModulesRS["src/modules/add_modules.rs<br/>add_module!() macro calls"]
        ProtoRust["Generated protobuf Rust code"]
    end
    
    subgraph "lib/src/modules/"
        ModuleImpls["Module implementations<br/>pe.rs, macho.rs, elf.rs"]
        Prelude["prelude.rs<br/>Common imports"]
    end
    
    ProtoFiles --> ProtoCompiler
    ProtoFiles --> ProtoParser
    ProtoCompiler --> ProtoRust
    ProtoParser --> GenerateModuleFiles
    GenerateModuleFiles --> ModulesRS
    GenerateModuleFiles --> AddModulesRS
    ModuleImpls --> ModulesRS
    Prelude --> ModuleImpls
```

### Module Registration and Runtime Architecture

```mermaid
graph TD
    subgraph "Build Time"
        YaraModuleOptions["(yara.module_options) in .proto"]
        BuildRS["build.rs"]
        AddModuleMacro["add_module!() macro"]
    end
    
    subgraph "Runtime - lib/src/types/structure.rs"
        StructFromProto["Struct::from_proto_descriptor_and_msg()"]
        AddEnumFields["add_enum_fields()"]
        NewValue["new_value()"]
    end
    
    subgraph "WASM Integration"
        WasmExport["WasmExport::get_methods()"]
        ModuleExport["#[module_export] functions"]
    end
    
    YaraModuleOptions --> BuildRS
    BuildRS --> AddModuleMacro
    AddModuleMacro --> StructFromProto
    StructFromProto --> AddEnumFields
    StructFromProto --> NewValue
    WasmExport --> StructFromProto
    ModuleExport --> WasmExport
```

Sources: [lib/build.rs:13-142](), [lib/src/types/structure.rs:284-449](), [lib/src/types/structure.rs:411-427]()

## Defining a Module Structure with Protocol Buffers

The first step in creating a custom module is defining its structure using Protocol Buffers (protobuf). This structure will be populated with information extracted from scanned files and exposed to YARA rules.

Create a `.proto` file in the `lib/src/modules/protos` directory. The module system relies on specific options defined in `yara.proto` to bridge the gap between protobuf and the YARA-X engine.

### Module Configuration Options

The `yara.module_options` section in your `.proto` file configures how the build system and engine perceive the module:

```protobuf
syntax = "proto2";
import "yara.proto";

package my_module;

option (yara.module_options) = {
  name : "my_module"
  root_message: "my_module.MyRoot"
  cargo_feature: "my_module-module"
};
```

| Option | Code Reference | Description |
| :--- | :--- | :--- |
| `name` | [proto/src/yara.proto:11-11]() | The string used in YARA rules (e.g., `import "my_module"`). |
| `root_message` | [proto/src/yara.proto:12-12]() | The full protobuf message name that defines the top-level structure. |
| `cargo_feature` | [proto/src/yara.proto:13-13]() | The feature flag in `Cargo.toml` that enables this module. |

### Field Customization

You can control how fields appear to YARA rules using `field_options`:

*   **Renaming**: `optional bool bool_proto = 1 [(yara.field_options).name = "bool_yara"];` [lib/src/modules/protos/test_proto2.proto:167-167]()
*   **Ignoring**: `optional bool secret = 2 [(yara.field_options).ignore = true];` [lib/src/modules/protos/test_proto2.proto:170-170]()
*   **Formatting**: Use `fmt` to control how `yr dump` displays the value (e.g., `"x"` for hex, `"t"` for timestamp). [lib/src/modules/protos/pe.proto:35-37]()
*   **Deprecation**: Provide a warning message and a suggested replacement. [lib/src/modules/protos/pe.proto:95-99]()

### Access Control Lists (ACLs)

Modules can restrict field access based on compiler features. This is defined using `AclEntry` in the `.proto` file:

```protobuf
optional uint64 restricted_field = 1 [
  (yara.field_options) = {
    acl: [{
      accept_if: ["feature_a"],
      error_title: "feature_a is required",
      error_label: "this field requires feature_a"
    }]
  }
];
```

The engine evaluates these at compile-time in `lib/src/types/structure.rs`. If `accept_if` features are missing, it triggers an error. [lib/src/types/structure.rs:27-67]()

Sources: [proto/src/yara.proto:10-104](), [lib/src/modules/protos/test_proto2.proto:22-192](), [lib/src/types/structure.rs:69-108]()

## Implementing the Module Logic

The Rust implementation of a module consists of a "main" function that populates the protobuf and optional "exported" functions.

### The Module Main Function

Every module that processes file data must implement a function decorated with `#[module_main]`. This function receives the file content and returns the populated protobuf message.

```rust
#[module_main]
fn main(data: &[u8]) -> MyRoot {
    let mut root = MyRoot::new();
    // Logic to parse 'data' and fill 'root'
    root
}
```

The engine uses `Struct::from_proto_descriptor_and_msg` to convert this returned protobuf message into the internal `Struct` representation used during rule evaluation. [lib/src/types/structure.rs:328-333]()

### Exporting Functions

Functions decorated with `#[module_export]` are made available to YARA rules. They must follow specific type signatures compatible with the WASM runtime.

```rust
#[module_export]
fn add(ctx: &mut ScanContext, a: i64, b: i64) -> i64 {
    a + b
}
```

The `ScanContext` provides access to the data being scanned and the module's own output. [lib/src/modules/vt/mod.rs:61-64]()

### Data Flow: Protobuf to YARA

The following diagram illustrates how data flows from the Rust implementation into the YARA symbol table:

```mermaid
sequenceDiagram
    participant Main as #[module_main]
    participant Proto as Protobuf Message
    participant Struct as Struct (lib/src/types/structure.rs)
    participant Eval as Condition Evaluator
    
    Main->>Proto: Populate data
    Main->>Struct: Return Message
    Note over Struct: Struct::from_proto_descriptor_and_msg()
    Struct->>Struct: Map fields to TypeValue
    Struct->>Eval: Provide symbols for rule evaluation
```

Sources: [lib/src/types/structure.rs:328-449](), [docs/Module Developer's Guide.md:290-409]()

## Build System Integration

The `lib/build.rs` script is responsible for discovering `.proto` files and generating the necessary Rust code to register them.

### generate_module_files()

This function performs the following steps:
1.  Walks `src/modules/protos` to find all `.proto` files. [lib/build.rs:22-24]()
2.  Parses the `yara.module_options` from each file. [lib/build.rs:38-40]()
3.  Generates `src/modules/modules.rs`, which contains the `mod` declarations guarded by feature flags. [lib/build.rs:115-125]()
4.  Generates `src/modules/add_modules.rs`, which contains the `add_module!` macro calls. [lib/build.rs:127-142]()

### add_module! Macro

The `add_module!` macro is the final registration point. It takes the module name, the generated protobuf module, the root message name, and the Rust implementation module. [lib/src/modules/add_modules.rs:16-33]()

Sources: [lib/build.rs:13-142](), [lib/src/modules/modules.rs:1-33](), [lib/src/modules/add_modules.rs:1-35]()

## Testing Custom Modules

Testing is performed using the `condition_true!` and `condition_false!` macros. These allow you to write YARA rules and verify they behave correctly against specific data or module outputs.

Example from `test_proto2`:
```rust
#[test]
fn test_proto2_module() {
    condition_true!(r#"test_proto2.add(1,2) == 3"#);
    condition_true!(r#"test_proto2.string_foo == "foo""#);
}
```

The `test_proto2` module serves as the primary integration test for the module system, covering integers, floats, strings, arrays, maps, and nested structures. [lib/src/modules/test_proto2/tests/mod.rs:4-158]()

Sources: [lib/src/modules/test_proto2/tests/mod.rs:1-189](), [lib/src/modules/protos/test_proto2.proto:1-200]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capi/include/yara_x.h](capi/include/yara_x.h)
- [capi/src/compiler.rs](capi/src/compiler.rs)
- [capi/src/lib.rs](capi/src/lib.rs)
- [capi/src/scanner.rs](capi/src/scanner.rs)
- [capi/src/tests.rs](capi/src/tests.rs)
- [cli/src/commands/check.rs](cli/src/commands/check.rs)
- [cli/src/commands/compile.rs](cli/src/commands/compile.rs)
- [cli/src/commands/fix.rs](cli/src/commands/fix.rs)
- [cli/src/commands/fmt.rs](cli/src/commands/fmt.rs)
- [cli/src/commands/mod.rs](cli/src/commands/mod.rs)
- [cli/src/commands/scan.rs](cli/src/commands/scan.rs)
- [cli/src/config.rs](cli/src/config.rs)
- [cli/src/help.rs](cli/src/help.rs)
- [cli/src/main.rs](cli/src/main.rs)
- [cli/src/tests/check.rs](cli/src/tests/check.rs)
- [cli/src/tests/debug.rs](cli/src/tests/debug.rs)
- [cli/src/tests/fmt.rs](cli/src/tests/fmt.rs)
- [cli/src/tests/mod.rs](cli/src/tests/mod.rs)
- [cli/src/tests/scan.rs](cli/src/tests/scan.rs)
- [cli/src/tests/testdata/duplicate_meta.yar](cli/src/tests/testdata/duplicate_meta.yar)
- [cli/src/walk.rs](cli/src/walk.rs)
- [go/compiler.go](go/compiler.go)
- [go/compiler_test.go](go/compiler_test.go)
- [go/example_test.go](go/example_test.go)
- [go/main.go](go/main.go)
- [go/scanner.go](go/scanner.go)
- [go/scanner_test.go](go/scanner_test.go)
- [lib/src/compiler/linters.rs](lib/src/compiler/linters.rs)
- [py/src/lib.rs](py/src/lib.rs)
- [py/tests/test_api.py](py/tests/test_api.py)
- [py/yara_x.pyi](py/yara_x.pyi)
- [site/content/blog/yara-x-just-got-faster/graph.png](site/content/blog/yara-x-just-got-faster/graph.png)
- [site/content/blog/yara-x-just-got-faster/index.md](site/content/blog/yara-x-just-got-faster/index.md)
- [site/content/blog/yara-x-just-got-smarter/index.md](site/content/blog/yara-x-just-got-smarter/index.md)
- [site/content/docs/api/c.md](site/content/docs/api/c.md)
- [site/content/docs/api/python.md](site/content/docs/api/python.md)
- [site/content/docs/cli/_index.md](site/content/docs/cli/_index.md)
- [site/content/docs/cli/commands.md](site/content/docs/cli/commands.md)
- [site/content/docs/cli/config.md](site/content/docs/cli/config.md)
- [site/hugo_stats.json](site/hugo_stats.json)

</details>



This page documents the user-facing interfaces provided by YARA-X, including the command-line interface (CLI), C API, and language bindings for Python, Go, and JavaScript/WASM. These interfaces allow users to interact with the YARA-X engine for scanning files, compiling rules, and performing other operations.

For information about the core engine internals, see [Core Engine](#2). For details about the module system, see [Module System](#3).

## Overview of User Interfaces

YARA-X provides several interfaces for users to interact with the system:

1. **Command-Line Interface (CLI)**: The `yr` command-line tool for scanning files, compiling rules, formatting YARA code, and more.
2. **C API**: A C-compatible API that allows integration with C/C++ applications.
3. **Python Bindings**: Python interface for using YARA-X in Python applications.
4. **Go Bindings**: Go interface for using YARA-X in Go applications.
5. **JavaScript/WASM**: WebAssembly-based bindings for browser and Node.js environments.
6. **Language Server**: IDE integration via the Language Server Protocol (LSP).

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface<br/>(yr)"]
        CAPI["C API<br/>(yara_x.h)"]
        PY["Python Bindings<br/>(yara_x module)"]
        GO["Go Bindings<br/>(yara_x package)"]
        JS["JS/WASM Bindings<br/>(@virustotal/yara-x)"]
        LS["Language Server<br/>(yr-ls)"]
    end
    
    subgraph "Core Engine"
        CORE["YARA-X Core Library"]
    end
    
    CLI --> CORE
    CAPI --> CORE
    PY --> CORE
    GO --> CAPI
    JS --> CORE
    LS --> CORE
    
    USER1["Command Line User"] --> CLI
    USER2["C/C++ Application"] --> CAPI
    USER3["Python Application"] --> PY
    USER4["Go Application"] --> GO
    USER5["Web/Node App"] --> JS
    USER6["IDE / VS Code"] --> LS
```

Sources:
- [cli/src/main.rs:1-94]()
- [capi/src/lib.rs:1-89]()
- [go/main.go:1-105]()
- [py/src/lib.rs:1-14]()

## Command-Line Interface

The YARA-X command-line interface is provided through the `yr` command. For details, see [Command-Line Interface](#4.1).

### Main Commands

| Command | Description |
|---------|-------------|
| `scan` | Scan files or directories with YARA rules [cli/src/commands/scan.rs:41-43]() |
| `compile` | Compile YARA rules to binary form [cli/src/commands/compile.rs:1-10]() |
| `check` | Check if YARA source files are syntactically correct [cli/src/commands/check.rs:1-10]() |
| `fmt` | Format YARA source files [cli/src/commands/fmt.rs:1-10]() |
| `dump` | Show data produced by YARA modules for a file [cli/src/commands/dump.rs:1-10]() |
| `fix` | Automatically fix warnings in YARA source [cli/src/commands/fix.rs:1-10]() |

Sources:
- [cli/src/commands/mod.rs:1-20]()
- [cli/src/commands/mod.rs:67-78]()

### Scan Command

The `scan` command is the primary entry point for rule execution. It supports parallel traversal via `ParWalker` and flexible output handling. For details, see [Scan Command](#4.1.1).

```mermaid
flowchart TD
    YR_SCAN["yr scan [cli/src/commands/scan.rs]"]
    WALKER["ParWalker [cli/src/walk.rs]"]
    SCANNER["Scanner [lib/src/scanner/mod.rs]"]
    OUTPUT["OutputHandler [cli/src/commands/scan.rs]"]
    
    YR_SCAN --> WALKER
    WALKER --> SCANNER
    SCANNER --> OUTPUT
    
    subgraph "Output Formats"
        TEXT["OutputFormats::Text"]
        JSON["OutputFormats::Json"]
        NDJSON["OutputFormats::Ndjson"]
    end
    
    OUTPUT --> TEXT
    OUTPUT --> JSON
    OUTPUT --> NDJSON
```

Sources:
- [cli/src/commands/scan.rs:30-38]()
- [cli/src/commands/scan.rs:41-128]()

## C API

The C API provides a way to integrate YARA-X into C/C++ applications. It's defined in the `yara_x.h` header file. For details, see [C API](#4.2).

### Core Opaque Structures

| Structure | Description |
|-----------|-------------|
| `YRX_COMPILER` | Compiles YARA source code [capi/include/yara_x.h:97]() |
| `YRX_RULES` | Represents compiled YARA rules [capi/include/yara_x.h:106]() |
| `YRX_SCANNER` | Scans data with compiled rules [capi/include/yara_x.h:109]() |

```mermaid
classDiagram
    class YRX_COMPILER {
        +yrx_compiler_create()
        +yrx_compiler_add_source()
        +yrx_compiler_build()
    }
    
    class YRX_RULES {
        +yrx_rules_serialize()
        +yrx_rules_deserialize()
        +yrx_rules_destroy()
    }
    
    class YRX_SCANNER {
        +yrx_scanner_create()
        +yrx_scanner_scan()
        +yrx_scanner_set_timeout()
    }
    
    YRX_COMPILER --> YRX_RULES : produces
    YRX_RULES --> YRX_SCANNER : initializes
```

Sources:
- [capi/include/yara_x.h:17-117]()
- [capi/src/lib.rs:218-234]()

## Python Bindings

The Python bindings use `pyo3` to provide a native feel while leveraging the Rust engine. For details, see [Python Bindings](#4.3).

- **Classes**: `Compiler`, `Rules`, `Scanner`, `Formatter`.
- **Features**: Memory pinning for `Rules` objects, Protobuf-to-Python dict conversion for module outputs, and integrated linter support.

Sources:
- [py/src/lib.rs:92-175]()
- [py/src/lib.rs:208-220]()

## Go Bindings

The Go bindings provide a idiomatic interface using CGO. For details, see [Go Bindings](#4.4).

- **Concurrency**: Uses `runtime.LockOSThread` to handle thread-local error states from the C API.
- **Memory**: Uses `runtime.SetFinalizer` for automatic memory management of opaque C pointers.
- **Callbacks**: Implements `cgo.Handle` to pass Go callbacks to the scanning engine.

Sources:
- [go/main.go:123-131]()
- [go/main.go:203-209]()
- [go/compiler.go:13-38]()

## JavaScript/WASM and Language Server

- **JavaScript/WASM**: Provides `@virustotal/yara-x` via `wasm-bindgen`, powering the browser-based playground. For details, see [JavaScript/WASM Bindings and Playground](#4.5).
- **Language Server**: The `yr-ls` tool implements the Language Server Protocol for IDE features like diagnostics, hover, and completion. For details, see [Language Server](#4.6).

Sources:
- [site/hugo_stats.json:1-70]()
- [cli/src/commands/mod.rs:1-20]()

## Common Configuration

The CLI and various interfaces can be configured via `.yara-x.toml`. This file controls formatting, linter rules, and warning suppression.

Sources:
- [cli/src/config.rs:1-40]()
- [cli/src/help.rs:29-35]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/commands/check.rs](cli/src/commands/check.rs)
- [cli/src/commands/compile.rs](cli/src/commands/compile.rs)
- [cli/src/commands/fix.rs](cli/src/commands/fix.rs)
- [cli/src/commands/fmt.rs](cli/src/commands/fmt.rs)
- [cli/src/commands/mod.rs](cli/src/commands/mod.rs)
- [cli/src/commands/scan.rs](cli/src/commands/scan.rs)
- [cli/src/config.rs](cli/src/config.rs)
- [cli/src/help.rs](cli/src/help.rs)
- [cli/src/main.rs](cli/src/main.rs)
- [cli/src/tests/check.rs](cli/src/tests/check.rs)
- [cli/src/tests/debug.rs](cli/src/tests/debug.rs)
- [cli/src/tests/fmt.rs](cli/src/tests/fmt.rs)
- [cli/src/tests/mod.rs](cli/src/tests/mod.rs)
- [cli/src/tests/scan.rs](cli/src/tests/scan.rs)
- [cli/src/tests/testdata/duplicate_meta.yar](cli/src/tests/testdata/duplicate_meta.yar)
- [cli/src/walk.rs](cli/src/walk.rs)
- [lib/src/compiler/linters.rs](lib/src/compiler/linters.rs)
- [site/content/blog/yara-x-just-got-faster/graph.png](site/content/blog/yara-x-just-got-faster/graph.png)
- [site/content/blog/yara-x-just-got-faster/index.md](site/content/blog/yara-x-just-got-faster/index.md)
- [site/content/blog/yara-x-just-got-smarter/index.md](site/content/blog/yara-x-just-got-smarter/index.md)
- [site/content/docs/api/c.md](site/content/docs/api/c.md)
- [site/content/docs/api/python.md](site/content/docs/api/python.md)
- [site/content/docs/cli/_index.md](site/content/docs/cli/_index.md)
- [site/content/docs/cli/commands.md](site/content/docs/cli/commands.md)
- [site/content/docs/cli/config.md](site/content/docs/cli/config.md)
- [site/hugo_stats.json](site/hugo_stats.json)

</details>



This page documents the command-line interface (CLI) of YARA-X, implemented as the `yr` command. The CLI provides a robust set of tools for scanning files, compiling rules, and maintaining YARA source code through formatting and linting.

For detailed information on specific commands, see the child pages:
- [Scan Command](#4.1.1) — Parallel scanning, output formats, and performance tuning.
- [Other Commands](#4.1.2) — Compilation, linting (`check`), fixing warnings, and module data dumping.
- [Format Command](#4.1.3) — The YARA code formatter and its configuration.

## Overview

The YARA-X CLI is a Rust application located in the `cli` crate. Its main entry point in [cli/src/main.rs]() uses the `clap` library to parse arguments and dispatch them to specific command handlers defined in [cli/src/commands/mod.rs]().

### CLI Command Map
The following diagram maps the CLI subcommands to their respective implementation modules.

```mermaid
flowchart TD
    subgraph "CLI Entry Point"
        MAIN["main() in cli/src/main.rs"]
    end

    subgraph "Command Handlers (cli/src/commands/)"
        SCAN["scan.rs"]
        COMP["compile.rs"]
        CHECK["check.rs"]
        FMT["fmt.rs"]
        FIX["fix.rs"]
        DUMP["dump.rs"]
        DEPS["deps.rs"]
    end

    MAIN -->|"cli()"| SCAN
    MAIN -->|"cli()"| COMP
    MAIN -->|"cli()"| CHECK
    MAIN -->|"cli()"| FMT
    MAIN -->|"cli()"| FIX
    MAIN -->|"cli()"| DUMP
    MAIN -->|"cli()"| DEPS
```
Sources: [cli/src/main.rs:84-95](), [cli/src/commands/mod.rs:60-70]()

## Core Architecture

The CLI is designed around three primary abstractions that enable high-performance operations:

1.  **ParWalker**: A parallel file system walker located in [cli/src/walk.rs]() that traverses directories and feeds files to processing threads. It supports glob filtering and recursion depth limits [cli/src/walk.rs:37-52]().
2.  **OutputHandler**: An abstraction in [cli/src/commands/scan.rs]() used to decouple the scanning logic from the result presentation (Text, JSON, or NDJSON) [cli/src/commands/scan.rs:350-361]().
3.  **Compiler Factory**: The `create_compiler` function in [cli/src/commands/mod.rs]() centralizes the initialization of the `yara_x::Compiler`, applying global settings like external variables and warning suppressions [cli/src/commands/mod.rs:153-217]().

### Scan Execution Pipeline
The following diagram illustrates how the CLI bridges the user's request to the core engine.

```mermaid
sequenceDiagram
    participant U as User
    participant C as yr scan (cli)
    participant W as ParWalker (walk.rs)
    participant S as Scanner (yara_x)
    participant O as OutputHandler (scan.rs)

    U->>C: yr scan rules.yar target/
    C->>C: create_compiler()
    C->>W: ParWalker::path(target)
    W->>S: spawn threads with scanner.scan_file()
    S-->>O: report matches via callback
    O->>U: Format & Print Results
```
Sources: [cli/src/commands/scan.rs:240-539](), [cli/src/walk.rs:140-171]()

## Configuration (`.yara-x.toml`)

The CLI behavior can be customized via a TOML configuration file. By default, YARA-X searches for `${HOME}/.yara-x.toml` [cli/src/help.rs:29-35]().

The configuration file is divided into sections:
- **`[warnings]`**: Globally enable or disable specific compiler warnings by their ID [cli/src/config.rs:199-207]().
- **`[check]`**: Defines linting rules for the `check` command, such as requiring specific metadata fields (e.g., `author`, `description`) or validating rule name formats [cli/src/config.rs:76-128]().
- **`[fmt]`**: Configures the formatter, including indentation (tabs vs. spaces) and alignment of metadata/patterns [cli/src/config.rs:131-162]().

Sources: [cli/src/config.rs:12-22](), [cli/src/commands/mod.rs:192-197]()

## Global Command Reference

| Command | Purpose | Implementation |
| :--- | :--- | :--- |
| `scan` | Scans files/directories with rules. | [cli/src/commands/scan.rs]() |
| `compile` | Serializes rules into a binary `.yarc` file. | [cli/src/commands/compile.rs]() |
| `check` | Lints rules for syntax and metadata standards. | [cli/src/commands/check.rs]() |
| `fmt` | Formats YARA source code. | [cli/src/commands/fmt.rs]() |
| `fix` | Automatically fixes warnings or encoding issues. | [cli/src/commands/fix.rs]() |
| `dump` | Displays module-extracted data (PE, ELF, etc). | [cli/src/commands/dump.rs]() |
| `deps` | Visualizes rule dependency trees. | [cli/src/commands/deps.rs]() |

Sources: [cli/src/commands/mod.rs:60-79](), [site/content/docs/cli/commands.md:22-60]()

## Global Options

The `yr` tool supports several flags that modify the behavior of most subcommands:

-   **`--config <FILE>`**: Path to a custom configuration file [cli/src/commands/mod.rs:61]().
-   **`--threads <N>`**: Number of threads to use for parallel operations (defaults to CPU count) [cli/src/commands/scan.rs:120-123]().
-   **`--define <VAR=VAL>`**: Defines external variables for the compiler [cli/src/commands/mod.rs:221-226]().
-   **`--disable-warnings`**: Suppresses all or specific compiler warnings [cli/src/commands/mod.rs:227-234]().

Sources: [cli/src/commands/mod.rs:56-79](), [cli/src/help.rs:181-187]()

---

# Page: Scan Command

# Scan Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/commands/check.rs](cli/src/commands/check.rs)
- [cli/src/commands/compile.rs](cli/src/commands/compile.rs)
- [cli/src/commands/fix.rs](cli/src/commands/fix.rs)
- [cli/src/commands/fmt.rs](cli/src/commands/fmt.rs)
- [cli/src/commands/mod.rs](cli/src/commands/mod.rs)
- [cli/src/commands/scan.rs](cli/src/commands/scan.rs)
- [cli/src/config.rs](cli/src/config.rs)
- [cli/src/help.rs](cli/src/help.rs)
- [cli/src/main.rs](cli/src/main.rs)
- [cli/src/tests/check.rs](cli/src/tests/check.rs)
- [cli/src/tests/debug.rs](cli/src/tests/debug.rs)
- [cli/src/tests/fmt.rs](cli/src/tests/fmt.rs)
- [cli/src/tests/mod.rs](cli/src/tests/mod.rs)
- [cli/src/tests/scan.rs](cli/src/tests/scan.rs)
- [cli/src/tests/testdata/duplicate_meta.yar](cli/src/tests/testdata/duplicate_meta.yar)
- [cli/src/walk.rs](cli/src/walk.rs)
- [lib/src/compiler/linters.rs](lib/src/compiler/linters.rs)
- [site/content/blog/yara-x-just-got-faster/graph.png](site/content/blog/yara-x-just-got-faster/graph.png)
- [site/content/blog/yara-x-just-got-faster/index.md](site/content/blog/yara-x-just-got-faster/index.md)
- [site/content/blog/yara-x-just-got-smarter/index.md](site/content/blog/yara-x-just-got-smarter/index.md)
- [site/content/docs/api/c.md](site/content/docs/api/c.md)
- [site/content/docs/api/python.md](site/content/docs/api/python.md)
- [site/content/docs/cli/_index.md](site/content/docs/cli/_index.md)
- [site/content/docs/cli/commands.md](site/content/docs/cli/commands.md)
- [site/content/docs/cli/config.md](site/content/docs/cli/config.md)
- [site/hugo_stats.json](site/hugo_stats.json)

</details>



The `scan` command is a core feature of the YARA-X command-line interface (CLI) that allows users to scan files or directories with YARA rules. This page documents the functionality, options, and behavior of the `scan` command in the YARA-X CLI tool (`yr`).

For information about other CLI commands, see [Command-Line Interface](#4.1).

## Overview

The `scan` command takes one or more rule files or directories containing rules and applies them to target files or directories. It supports various output formats, filtering options, and performance optimizations like CPU throttling and parallel walking.

Basic syntax:
```
yr scan [OPTIONS] <[NAMESPACE:]RULES_PATH>... <TARGET_PATH>
```

Sources: [cli/src/commands/scan.rs:41-56](), [cli/src/help.rs:126-143](), [site/content/docs/cli/commands.md:63-82]()

## Command Structure and Execution Flow

The following diagram illustrates the high-level execution flow of the `scan` command:

```mermaid
flowchart TD
    A["yr scan command"] --> B["Parse command-line arguments"]
    B --> C["Load rules via compile_rules()"]
    C --> D["Initialize Scanner"]
    D --> E["Walk target path via ParWalker"]
    E --> F["Process files in parallel"]
    F --> G["Output results via OutputHandler"]
    
    subgraph "Rule Loading"
        C1["Compiled rules (--compiled-rules)"] --> C
        C2["Source rules (default)"] --> C
    end
    
    subgraph "File Processing"
        F1["Apply ScanOptions"] --> F
        F2["Set timeout heartbeat"] --> F
        F3["Apply module-data (-x)"] --> F
        F4["Scanner::scan_file()"] --> F
    end
    
    subgraph "Result Handling"
        G1["TextOutputHandler"] --> G
        G2["NdJsonOutputHandler"] --> G
        G3["JsonOutputHandler"] --> G
    end
```

Sources: [cli/src/commands/scan.rs:175-539](), [cli/src/commands/scan.rs:646-1054]()

## Command Options

The `scan` command supports numerous options that control its behavior. These options can be categorized into several groups:

### Rule Loading and Compilation Options

| Option | Description |
|--------|-------------|
| `--compiled-rules`, `-C` | Indicates that `RULES_PATH` is a file with compiled rules [cli/src/commands/scan.rs:58-60]() |
| `--path-as-namespace` | Use file path as rule namespace [cli/src/commands/mod.rs:239-241]() |
| `--include-dir <PATH>`, `-I <PATH>` | Directory in which to search for included files [cli/src/commands/mod.rs:242-244]() |
| `--relaxed-re-syntax` | Use a more relaxed syntax check while parsing regular expressions [cli/src/commands/mod.rs:245-247]() |
| `--define <VAR=VALUE>`, `-d <VAR=VALUE>` | Define external variable (int, float, bool, or string) [cli/src/commands/mod.rs:221-226]() |

### Target Selection and Traversal Options

| Option | Description |
|--------|-------------|
| `--scan-list` | Indicates that `TARGET_PATH` is a file containing paths to be scanned [cli/src/commands/scan.rs:111-113]() |
| `--recursive[=<MAX_DEPTH>]`, `-r[=<MAX_DEPTH>]` | Scan directories recursively with optional depth limit (default 1000) [cli/src/commands/scan.rs:105-110]() |
| `--skip-larger <FILE_SIZE>`, `-z <FILE_SIZE>` | Skip files larger than the given size [cli/src/commands/scan.rs:114-116]() |

### Output Control Options

| Option | Description |
|--------|-------------|
| `--count`, `-c` | Print only the number of matches per file [cli/src/commands/scan.rs:61-62]() |
| `--negate`, `-n` | Print non-satisfied rules only [cli/src/commands/scan.rs:82-83]() |
| `--output-format <FORMAT>`, `-o <FORMAT>` | Output format: `text`, `ndjson`, or `json` [cli/src/commands/scan.rs:87-90]() |
| `--print-meta`, `-m` | Print rule metadata [cli/src/commands/scan.rs:91-92]() |
| `--print-namespace`, `-e` | Print rule namespace [cli/src/commands/scan.rs:93-94]() |
| `--print-strings[=<N>]`, `-s[=<N>]` | Print matching patterns with optional character limit (default 120) [cli/src/commands/scan.rs:95-100]() |
| `--print-tags`, `-g` | Print rule tags [cli/src/commands/scan.rs:101-102]() |
| `--tag <TAG>`, `-t <TAG>` | Print only rules tagged as TAG [cli/src/commands/scan.rs:117-119]() |

### Performance and Throttling Options

| Option | Description |
|--------|-------------|
| `--threads <NUM_THREADS>`, `-p <NUM_THREADS>` | Use the given number of threads for parallel scanning [cli/src/commands/scan.rs:120-123]() |
| `--timeout <SECONDS>`, `-a <SECONDS>` | Abort scanning after the given number of seconds [cli/src/commands/scan.rs:124-127]() |
| `--cpu-limit <PERCENTAGE>` | Limit CPU usage (1-99%) by introducing sleep delays [cli/src/commands/scan.rs:63-65]() |
| `--fast-scan`, `-f` | Enable fast-scan mode (stop pattern matching after first occurrence) [cli/src/commands/scan.rs:68-70]() |
| `--no-mmap` | Force reading files into memory instead of using memory-mapped files [cli/src/commands/scan.rs:84-86]() |

## Scan Command Architecture

The internal architecture leverages `ParWalker` for efficient file traversal and `OutputHandler` for decoupled result rendering.

```mermaid
flowchart TD
    subgraph "CLI Entry"
        A["exec_scan()"]
    end

    subgraph "Rule Management"
        B["compile_rules()"]
        T["yara_x::Rules"]
    end

    subgraph "Traversal Engine"
        C["walk::ParWalker"]
        W["walk::Walker"]
    end

    subgraph "Scanning Core"
        U["yara_x::Scanner"]
        V["yara_x::ScanResults"]
    end

    subgraph "Output Pipeline"
        D["OutputHandler trait"]
        Q["TextOutputHandler"]
        R["NdJsonOutputHandler"]
        S["JsonOutputHandler"]
    end

    A --> B
    B --> T
    A --> C
    C --> W
    C --> U
    U --> V
    A --> D
    D --> Q
    D --> R
    D --> S
    V --> D
```

Sources: [cli/src/commands/scan.rs:175-539](), [cli/src/walk.rs:37-140](), [cli/src/commands/scan.rs:646-1054]()

## Output Formats

The `scan` command supports three output formats, defined by the `OutputFormats` enum [cli/src/commands/scan.rs:30-38]():

### 1. Text Output (Default)
Human-readable output with one line per matching rule. Controlled by `TextOutputHandler`. It uses the `yansi` crate for colored terminal output when a TTY is detected.
- **Format**: `rule_identifier [metadata] [tags] file_path`
- **Strings**: If `--print-strings` is used, matching patterns are printed below the rule line as `offset:length:identifier:data` [cli/src/commands/scan.rs:784-966]().

### 2. NDJSON (Newline Delimited JSON)
Outputs one JSON object per line. This is ideal for piping into other tools.
- **Structure**: Each line is a self-contained JSON object representing the results for a single file [cli/src/commands/scan.rs:968-1011]().

### 3. JSON
Produces a single, large JSON array containing all results, emitted only after the entire scan is complete.
- **Implementation**: Uses a `Mutex<Vec<MatchJson>>` to collect results from multiple threads before final serialization [cli/src/commands/scan.rs:1013-1054]().

## Performance Features

### Parallel File Walking
The `scan` command uses `walk::ParWalker`, which utilizes a thread pool to traverse directories and scan files concurrently. The number of threads defaults to the CPU count but can be overridden with `--threads` [cli/src/commands/scan.rs:120-123](), [cli/src/walk.rs:251-260]().

### CPU Throttling
The `--cpu-limit` feature restricts CPU utilization. The scanner measures the time spent scanning a file and calculates a required sleep duration to maintain the target percentage [cli/src/commands/scan.rs:63-65]().

### Timeout Configuration
Scanning can be aborted using `--timeout`. The CLI sets a timeout on the `yara_x::Scanner` which triggers a heartbeat check during WASM execution and pattern matching [cli/src/commands/scan.rs:124-127]().

## Profiling Support

When built with the `rules-profiling` feature, the `scan` command can collect and display profiling information about rule execution.

```mermaid
classDiagram
    class ProfilingData {
        +String namespace
        +String rule
        +Duration condition_exec_time
        +Duration pattern_matching_time
        +Duration total_time
    }
    class ScanState {
        +AtomicUsize num_scanned_files
        +AtomicUsize num_matching_files
        +Mutex profiling_data
    }
    ScanState "1" *-- "many" ProfilingData : tracks
```

Sources: [cli/src/commands/scan.rs:131-151](), [cli/src/commands/scan.rs:195-216]()

## Error Handling

The `scan` command uses `anyhow` for error propagation. It specifically handles:
- **ScanError**: Returned by the core engine (e.g., timeouts, memory limits) [cli/src/commands/scan.rs:18-19]().
- **IO Errors**: Handled during file walking or reading [cli/src/walk.rs:140-171]().
- **Compilation Errors**: Handled during the initial rule loading phase [cli/src/commands/mod.rs:153-217]().

Sources: [cli/src/commands/scan.rs:477-499](), [cli/src/walk.rs:162-167]()

## Examples

**Scan a directory recursively for files matching rules in `my_rules.yar`:**
```bash
yr scan -r my_rules.yar ./target_dir
```

**Scan using multiple namespaces and output NDJSON:**
```bash
yr scan -o ndjson ns1:rules1.yar ns2:rules2.yar ./target_file
```

**Limit CPU usage to 50% and print matching strings:**
```bash
yr scan --cpu-limit 50 --print-strings rules.yar ./large_dir
```

Sources: [site/content/docs/cli/commands.md:113-187](), [cli/src/help.rs:144-163]()

---

# Page: Other Commands

# Other Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/commands/check.rs](cli/src/commands/check.rs)
- [cli/src/commands/compile.rs](cli/src/commands/compile.rs)
- [cli/src/commands/deps.rs](cli/src/commands/deps.rs)
- [cli/src/commands/dump.rs](cli/src/commands/dump.rs)
- [cli/src/commands/fix.rs](cli/src/commands/fix.rs)
- [cli/src/commands/fmt.rs](cli/src/commands/fmt.rs)
- [cli/src/commands/mod.rs](cli/src/commands/mod.rs)
- [cli/src/commands/scan.rs](cli/src/commands/scan.rs)
- [cli/src/config.rs](cli/src/config.rs)
- [cli/src/help.rs](cli/src/help.rs)
- [cli/src/main.rs](cli/src/main.rs)
- [cli/src/tests/check.rs](cli/src/tests/check.rs)
- [cli/src/tests/debug.rs](cli/src/tests/debug.rs)
- [cli/src/tests/deps.rs](cli/src/tests/deps.rs)
- [cli/src/tests/fmt.rs](cli/src/tests/fmt.rs)
- [cli/src/tests/mod.rs](cli/src/tests/mod.rs)
- [cli/src/tests/scan.rs](cli/src/tests/scan.rs)
- [cli/src/tests/testdata/duplicate_meta.yar](cli/src/tests/testdata/duplicate_meta.yar)
- [cli/src/walk.rs](cli/src/walk.rs)
- [lib/src/compiler/linters.rs](lib/src/compiler/linters.rs)
- [proto-json/Cargo.toml](proto-json/Cargo.toml)
- [proto-json/build.rs](proto-json/build.rs)
- [proto-json/src/lib.rs](proto-json/src/lib.rs)
- [proto-json/src/tests/test.proto](proto-json/src/tests/test.proto)
- [proto-json/src/tests/testdata/1.in](proto-json/src/tests/testdata/1.in)
- [proto-json/src/tests/testdata/1.out](proto-json/src/tests/testdata/1.out)
- [proto-yaml/Cargo.toml](proto-yaml/Cargo.toml)
- [proto/Cargo.toml](proto/Cargo.toml)

</details>



This document covers the CLI commands provided by YARA-X other than the scan command. These commands provide functionality for rule compilation, formatting, validation, debugging, and utility operations. For information about the scan command, see [Scan Command](#4.1.1). For details about the format command's implementation, see [Format Command](#4.1.3).

## Command Architecture

The YARA-X CLI implements a modular command structure where each command is defined as a separate module within the `cli/src/commands/` directory. The main CLI dispatcher in `main.rs` routes to these individual command implementations based on the subcommand provided.

```mermaid
graph TD
    A["main()"] --> B["cli()"]
    B["cli()"] --> C["Command Dispatcher"]
    C --> D["exec_check()"]
    C --> E["exec_compile()"]
    C --> F["exec_dump()"]
    C --> G["exec_fix()"]
    C --> H["exec_completion()"]
    C --> I["exec_debug()"]
    C --> J["exec_deps()"]
    
    D --> K["ParWalker"]
    E --> L["compile_rules()"]
    F --> M["Module Output"]
    G --> N["exec_fix_encoding()"]
    G --> O["exec_fix_warnings()"]
```

Sources: [cli/src/main.rs:84-95](), [cli/src/commands/mod.rs:1-20]()

## Command Registration and Parsing

All commands are registered in the main CLI definition through a centralized command structure that uses the `clap` crate for argument parsing. Subcommands are defined in their respective files and aggregated in `cli/src/commands/mod.rs`.

| Subcommand | Implementation File | Description |
|------------|---------------------|-------------|
| `compile` | `commands/compile.rs` | Compiles YARA source files into binary rules. |
| `check` | `commands/check.rs` | Validates syntax and metadata/tag requirements. |
| `fix` | `commands/fix.rs` | Fixes encodings and automatically applies rule patches. |
| `dump` | `commands/dump.rs` | Shows data produced by modules for a specific file. |
| `deps` | `commands/deps.rs` | Lists dependencies between rules. |
| `debug` | `commands/debug.rs` | Internal diagnostic tools (requires `debug-cmd` feature). |

Sources: [cli/src/commands/mod.rs:67-79](), [cli/src/main.rs:84-95]()

## Check Command

The `check` command validates YARA source files for syntactic correctness and applies configurable linting rules. It uses `ParWalker` for parallel directory traversal.

### Metadata and Tag Validation
The linter system allows enforcing specific metadata fields and types (e.g., `SHA256`, `MD5`, `Boolean`) via the `.yara-x.toml` configuration file.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["exec_check()"]
        B["ParWalker"]
        C["linters::metadata()"]
        D["Config::check"]
        E["MetaValueType"]
    end

    A --> B
    A --> D
    D --> E
    A --> C
    C --> F["Compiler::add_source()"]
```

Sources: [cli/src/commands/check.rs:66-177](), [cli/src/config.rs:75-87](), [cli/src/config.rs:40-73]()

## Fix Command

The `fix` command provides two primary subcommands: `encoding` and `warnings`.

### Encoding Fix
The `encoding` subcommand uses `chardetng` to detect file encodings and convert them to UTF-8. This is necessary because YARA-X enforces strict UTF-8 validation.

### Warning Fix (Patch Subsystem)
The `warnings` subcommand automatically applies fixes for warnings that provide a `Patch`. It collects patches per file origin and applies them in order of their span start position to avoid offset corruption.

```mermaid
graph TD
    A["exec_fix_warnings()"] --> B["compile_rules()"]
    B --> C["rules.warnings()"]
    C --> D["warning.patches()"]
    D --> E["HashMap<Origin, Vec<Patch>>"]
    E --> F["fs::write(origin, patched_content)"]
```

Sources: [cli/src/commands/fix.rs:177-240](), [cli/src/commands/fix.rs:89-175](), [cli/src/help.rs:107-120]()

## Dump Command

The `dump` command allows inspecting the information extracted by YARA modules for a given file. It leverages the `proto-json` and `proto-yaml` crates to serialize the internal Protocol Buffer representation of module outputs.

### Module Output Inspection
Users can specify one or more modules via `--module`. If none are specified, all modules that produced data are shown.

| Feature | Description |
|---------|-------------|
| **Module Selection** | Filter output to specific modules (e.g., `pe`, `elf`, `dotnet`). |
| **Output Formats** | Supports YAML (default) and JSON serialization. |
| **Input** | Can read from a file path or `stdin`. |

Sources: [cli/src/help.rs:46-59](), [cli/src/commands/dump.rs:1-50]()

## Compile Command

The `compile` command transforms YARA source files into a serialized binary format. This format can be loaded later by the `scan` command using the `-C` or `--compiled-rules` flag, significantly reducing startup time for large rule sets.

```mermaid
graph LR
    A["YARA Source"] --> B["Compiler::new()"]
    B --> C["Compiler::add_source()"]
    C --> D["Compiler::build()"]
    D --> E["Rules::serialize_into()"]
    E --> F["Binary Rule File"]
```

Sources: [cli/src/commands/compile.rs:1-90](), [cli/src/help.rs:6-9]()

## Shared Infrastructure

Commands share utility functions for argument parsing defined in `cli/src/commands/mod.rs`:

*   `create_compiler`: Initializes a `yara_x::Compiler` with external variables, ignored modules, and include directories derived from CLI flags. [cli/src/commands/mod.rs:153-217]()
*   `path_with_namespace_parser`: Handles the `[NAMESPACE:]PATH` syntax for rule files. [cli/src/commands/mod.rs:131-145]()
*   `external_var_parser`: Parses `VAR=VALUE` strings into `serde_json::Value` for external variable definition. [cli/src/commands/mod.rs:94-108]()

Sources: [cli/src/commands/mod.rs:81-151]()

---

# Page: Format Command

# Format Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/commands/check.rs](cli/src/commands/check.rs)
- [cli/src/commands/compile.rs](cli/src/commands/compile.rs)
- [cli/src/commands/fix.rs](cli/src/commands/fix.rs)
- [cli/src/commands/fmt.rs](cli/src/commands/fmt.rs)
- [cli/src/commands/mod.rs](cli/src/commands/mod.rs)
- [cli/src/commands/scan.rs](cli/src/commands/scan.rs)
- [cli/src/config.rs](cli/src/config.rs)
- [cli/src/help.rs](cli/src/help.rs)
- [cli/src/main.rs](cli/src/main.rs)
- [cli/src/tests/check.rs](cli/src/tests/check.rs)
- [cli/src/tests/debug.rs](cli/src/tests/debug.rs)
- [cli/src/tests/fmt.rs](cli/src/tests/fmt.rs)
- [cli/src/tests/mod.rs](cli/src/tests/mod.rs)
- [cli/src/tests/scan.rs](cli/src/tests/scan.rs)
- [cli/src/tests/testdata/duplicate_meta.yar](cli/src/tests/testdata/duplicate_meta.yar)
- [cli/src/walk.rs](cli/src/walk.rs)
- [fmt/Cargo.toml](fmt/Cargo.toml)
- [fmt/src/align.rs](fmt/src/align.rs)
- [fmt/src/bubble.rs](fmt/src/bubble.rs)
- [fmt/src/comments.rs](fmt/src/comments.rs)
- [fmt/src/indentation.rs](fmt/src/indentation.rs)
- [fmt/src/lib.rs](fmt/src/lib.rs)
- [fmt/src/processor/mod.rs](fmt/src/processor/mod.rs)
- [fmt/src/processor/tests.rs](fmt/src/processor/tests.rs)
- [fmt/src/testdata/default_tests/test36.formatted](fmt/src/testdata/default_tests/test36.formatted)
- [fmt/src/testdata/default_tests/test36.unformatted](fmt/src/testdata/default_tests/test36.unformatted)
- [fmt/src/testdata/default_tests/test7.formatted](fmt/src/testdata/default_tests/test7.formatted)
- [fmt/src/testdata/default_tests/test8.formatted](fmt/src/testdata/default_tests/test8.formatted)
- [fmt/src/testdata/default_tests/test8.unformatted](fmt/src/testdata/default_tests/test8.unformatted)
- [fmt/src/tests.rs](fmt/src/tests.rs)
- [fmt/src/tokens/mod.rs](fmt/src/tokens/mod.rs)
- [fmt/src/tokens/tests.rs](fmt/src/tokens/tests.rs)
- [fmt/src/trailing_spaces.rs](fmt/src/trailing_spaces.rs)
- [lib/src/compiler/linters.rs](lib/src/compiler/linters.rs)

</details>



The Format Command (`fmt`) in YARA-X is a code formatter for YARA rules, similar to tools like `rustfmt` for Rust or `gofmt` for Go. It automatically formats YARA source files according to a standardized style, enhancing code readability and consistency. Unlike tools that perform linting or syntax checking (see [Other Commands](#4.1.2)), the formatter focuses solely on code style without changing the functionality of the rules.

## Command Overview

**YARA Code Formatter Pipeline Overview**
```mermaid
flowchart TD
    User["User"] --> |"yr fmt PATH"| exec_fmt["exec_fmt()"]
    User --> |"yr fmt --check"| exec_fmt
    
    exec_fmt --> Walker["walk::Walker::path()"]
    Walker --> FormatterNew["Formatter::new()"]
    FormatterNew --> FormatMethod["Formatter::format()"]
    FormatMethod --> |"Parser::new().into_cst_stream()"| CSTStream["CST Event Stream"]
    CSTStream --> TokensNew["Tokens::new()"]
    TokensNew --> format_impl["format_impl()"]
    format_impl --> |"TokenStream::write_to()"| Output["Formatted YARA Code"]
    
    Config["Config (.yara-x.toml)"] --> exec_fmt
    exec_fmt --> |"align_metadata / align_patterns"| FormatterNew
```

Sources: [cli/src/commands/fmt.rs:44-67](), [fmt/src/lib.rs:332-373](), [fmt/src/lib.rs:377-379]()

## Usage

The Format Command is invoked using the `yr fmt` command. It accepts one or more paths (files or directories) and processes them recursively if specified.

```bash
# Format a single file
yr fmt file.yar

# Format all files in a directory recursively
yr fmt -r .

# Check if files are formatted without modifying them
yr fmt --check rules/
```

| Flag | Long Flag | Description |
|------|-----------|-------------|
| `-c` | `--check` | Runs in 'check' mode. Prints names of files requiring formatting and exits with 1. [cli/src/commands/fmt.rs:24-26]() |
| `-r` | `--recursive` | Walks directories recursively up to a given depth. [cli/src/commands/fmt.rs:28-34]() |
| `-t` | `--tab-size` | Tab size in spaces used to interpret existing tabs in source files. [cli/src/commands/fmt.rs:36-41]() |

Sources: [cli/src/commands/fmt.rs:13-42](), [cli/src/help.rs:95-106]()

## Formatting Pipeline

The formatter processes YARA rules through a multi-stage token processing pipeline. It converts the Concrete Syntax Tree (CST) into a stream of formatter-specific tokens that are transformed by various processors.

**Token Processing Pipeline Architecture**
```mermaid
flowchart TD
    subgraph "Input Processing"
        SourceBytes["Source Bytes"] --> ParserNew["Parser::new()"]
        ParserNew --> CSTStream["into_cst_stream()"]
        CSTStream --> TokensNew["Tokens::new()"]
    end
    
    subgraph "format_impl() Pipeline"
        TokensNew --> CommentProcessor["CommentProcessor::new()"]
        CommentProcessor --> ProcessorWhitespace["Processor::add_rule(WHITESPACE, drop)"]
        ProcessorWhitespace --> BubbleComments["Bubble::new(TailComment/Newline)"]
        BubbleComments --> BubbleEnd["Bubble::new(End tokens)"]
        BubbleEnd --> ProcessorNewlines["Processor(newline rules)"]
        ProcessorNewlines --> FormatHexPatterns["FormatHexPatterns::new()"]
        FormatHexPatterns --> IndentSections["indent_sections()"]
        IndentSections --> AddSpacing["add_spacing()"]
        AddSpacing --> AlignMeta["align_meta_section()"]
        AlignMeta --> AlignPatterns["align_patterns_section()"]
        AlignPatterns --> AddIndentationSpaces["AddIndentationSpaces::new()"]
        AddIndentationSpaces --> RemoveTrailingSpaces["RemoveTrailingSpaces::new()"]
    end
    
    RemoveTrailingSpaces --> WriteOutput["TokenStream::write_to()"]
```

Sources: [fmt/src/lib.rs:377-866](), [fmt/src/processor/mod.rs:39-101]()

### Token Categories and Processing

The formatter uses a hierarchical token categorization system. Base categories are bits in a bitmask, allowing super-categories like `TEXT` or `CONTROL` to encompass multiple types.

| Base Category | Description | File Reference |
|---------------|-------------|----------------|
| `WHITESPACE` | Space characters (removed and re-added by rules) | [fmt/src/tokens/mod.rs:42]() |
| `NEWLINE` | Line breaks (repositioned by Bubble processors) | [fmt/src/tokens/mod.rs:44]() |
| `COMMENT` | All comment types | [fmt/src/tokens/mod.rs:43]() |
| `INDENTATION` | Tokens that change the current indent level | [fmt/src/tokens/mod.rs:41]() |
| `ALIGNMENT_MARKER`| Used to calculate padding for metadata/patterns | [fmt/src/tokens/mod.rs:40]() |

Sources: [fmt/src/tokens/mod.rs:32-108]()

### Rule-Based Token Processing

The `Processor` struct implements a rule-based transformation system. Each rule consists of a condition function and an action (drop, copy, insert, or swap).

```rust
// Example rule: add space after 'rule' keyword
processor.add_rule(
    |ctx| ctx.token(0).is(*KEYWORD) && ctx.token(0).has_text(b"rule"),
    |ctx| {
        ctx.copy();
        ctx.insert(Token::Whitespace);
    }
);
```

The `Context` provides access to a sliding window of tokens (typically `token(-3)` to `token(3)`) and syntax state via `in_rule(SyntaxKind)`.

Sources: [fmt/src/processor/mod.rs:174-210](), [fmt/src/processor/mod.rs:428-505]()

### Bubble Token Reordering

The `Bubble` processor reorders tokens by making certain token types "ascend" over others. This is primarily used to move comments and newlines out of the middle of grammar rules to more natural positions (e.g., moving a tail comment from inside a rule header to after the header).

Sources: [fmt/src/bubble.rs:104-167](), [fmt/src/lib.rs:435-450]()

### Alignment Processing

The `Align` processor handles vertical alignment for metadata and patterns. It looks for `AlignmentBlockBegin` and `AlignmentBlockEnd` markers. Within these blocks, it calculates the maximum width required for identifiers and replaces `AlignmentMarker` tokens with the necessary padding.

Sources: [fmt/src/align.rs:35-123](), [fmt/src/lib.rs:849-860]()

## Configuration Options

The `Formatter` struct provides a builder API to customize formatting. These options are typically mapped from the `.yara-x.toml` configuration file.

| Method | Description | Default |
|--------|-------------|---------|
| `align_metadata(bool)` | Vertically align `=` in `meta` section | `true` |
| `align_patterns(bool)` | Vertically align `=` in `strings` section | `true` |
| `indentation(Indentation)` | Use `Indentation::Spaces(n)` or `Indentation::Tabs` | `Spaces(2)` |
| `newline_before_curly_brace(bool)` | Place `{` on a new line | `false` |
| `empty_line_before_section_header(bool)` | Add empty line before `strings:` or `condition:` | `true` |

Sources: [fmt/src/lib.rs:74-106](), [fmt/src/lib.rs:109-271](), [cli/src/commands/fmt.rs:50-67]()

## CLI Integration

The `exec_fmt` function in the CLI crate bridges the user interface with the `yara-x-fmt` library. It utilizes the `walk::Walker` to find files and handles the logic for updating files in-place or simply checking them.

**CLI Integration Flow**
```mermaid
flowchart TD
    CliMain["main()"] --> CommandDispatch["command dispatch"]
    CommandDispatch --> |"fmt"| exec_fmt["exec_fmt()"]
    
    exec_fmt --> ForEachPath["for path in paths"]
    ForEachPath --> Walker["walk::Walker::path(path)"]
    Walker --> FileAction["walker.walk(action, error)"]
    
    subgraph "action(file_path)"
        Read["fs::read(file_path)"] --> Format["formatter.format(input, output)"]
        Format --> CheckModified["if file_modified"]
        CheckModified --> |"check=true"| RecordModified["modified_files.push()"]
        CheckModified --> |"check=false"| Write["File::create() + io::copy()"]
    end
    
    RecordModified --> ExitStatus["exit(1) if not empty"]
```

Sources: [cli/src/commands/fmt.rs:44-117](), [cli/src/walk.rs:140-171]()

## Comparison with Other Commands

| Command | Purpose | Side Effects |
|---------|---------|--------------|
| `fmt` | Standardizes code style (indentation, spacing). | Modifies `.yar` files. |
| `fix` | Corrects invalid encoding or resolves linter warnings. | Modifies `.yar` files. |
| `check` | Validates syntax and metadata requirements. | None (Read-only). |

Sources: [cli/src/commands/fmt.rs:15](), [cli/src/commands/fix.rs:26](), [cli/src/commands/check.rs:20]()

## API Usage

The formatter can be used programmatically by including the `yara-x-fmt` crate:

```rust
use yara_x_fmt::{Formatter, Indentation};
use std::fs::File;

let mut formatter = Formatter::new()
    .indentation(Indentation::Spaces(4))
    .align_metadata(true);

let input = File::open("rules.yar")?;
let mut output = File::create("formatted_rules.yar")?;

formatter.format(input, &mut output)?;
```

Sources: [fmt/src/lib.rs:1-17](), [fmt/src/lib.rs:332-373]()

---

# Page: C API

# C API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capi/include/yara_x.h](capi/include/yara_x.h)
- [capi/src/compiler.rs](capi/src/compiler.rs)
- [capi/src/lib.rs](capi/src/lib.rs)
- [capi/src/metadata.rs](capi/src/metadata.rs)
- [capi/src/pattern.rs](capi/src/pattern.rs)
- [capi/src/rule.rs](capi/src/rule.rs)
- [capi/src/rules.rs](capi/src/rules.rs)
- [capi/src/scanner.rs](capi/src/scanner.rs)
- [capi/src/tests.rs](capi/src/tests.rs)
- [go/compiler.go](go/compiler.go)
- [go/compiler_test.go](go/compiler_test.go)
- [go/example_test.go](go/example_test.go)
- [go/main.go](go/main.go)
- [go/scanner.go](go/scanner.go)
- [go/scanner_test.go](go/scanner_test.go)

</details>



This document describes the C API for YARA-X, which provides a C-compatible interface for integrating YARA-X functionality into C/C++ applications. The C API also serves as the foundation for language bindings in Python and Go. For information about Python bindings, see [Python Bindings](#4.3), and for Go bindings, see [Go Bindings](#4.4).

## Overview

The YARA-X C API is implemented as a shared library that exposes functions and data structures for compiling YARA rules, scanning data with those rules, and accessing the results. The API is designed to be easy to use while providing access to all the core functionality of YARA-X.

Title: YARA-X C API Integration
```mermaid
flowchart TD
    subgraph "YARA-X Core"
        A["yara-x Library"]
    end
    
    subgraph "C API Layer"
        B["yara-x-capi"]
        C["yara_x.h"]
    end
    
    subgraph "Language Bindings"
        D["Go Bindings"]
        E["Python Bindings"]
    end
    
    subgraph "Applications"
        F["C/C++ Applications"]
        G["Go Applications"]
        H["Python Applications"]
    end
    
    A --> B
    B --> C
    
    C --> D
    C --> E
    C --> F
    
    D --> G
    E --> H
```

Sources: [capi/src/lib.rs:1-89]()

## Core Data Types

The C API defines several core data types that represent the main components of YARA-X. These are primarily opaque structures managed via pointers.

| Type | Description |
|------|-------------|
| `YRX_COMPILER` | Compilers YARA source code into rules. |
| `YRX_RULES` | Represents a set of compiled YARA rules. |
| `YRX_SCANNER` | Scans data with compiled rules. |
| `YRX_RULE` | Represents a single YARA rule. |
| `YRX_PATTERN` | Represents a pattern defined in a rule. |
| `YRX_MATCH` | Contains information about a pattern match. |
| `YRX_METADATA` | Represents a metadata entry in a rule. |
| `YRX_BUFFER` | Represents a buffer with arbitrary data (e.g., for serialization). |

Title: C API Entity Relationships
```mermaid
classDiagram
    class YRX_COMPILER["YRX_COMPILER"] {
        +yrx_compiler_create(flags)
        +yrx_compiler_add_source(src)
        +yrx_compiler_build()
    }
    
    class YRX_RULES["YRX_RULES"] {
        +yrx_rules_iter()
        +yrx_rules_count()
        +yrx_rules_serialize()
    }
    
    class YRX_SCANNER["YRX_SCANNER"] {
        +yrx_scanner_create(rules)
        +yrx_scanner_scan(data, len)
        +yrx_scanner_set_timeout(timeout)
    }
    
    class YRX_RULE["YRX_RULE"] {
        +yrx_rule_identifier()
        +yrx_rule_namespace()
        +yrx_rule_iter_metadata()
    }
    
    class YRX_PATTERN["YRX_PATTERN"] {
        +yrx_pattern_identifier()
        +yrx_pattern_iter_matches()
    }
    
    class YRX_MATCH["YRX_MATCH"] {
        +size_t offset
        +size_t length
    }
    
    class YRX_METADATA["YRX_METADATA"] {
        +char* identifier
        +YRX_METADATA_TYPE value_type
    }
    
    YRX_COMPILER --> YRX_RULES : "yrx_compiler_build()"
    YRX_RULES --> YRX_SCANNER : "yrx_scanner_create()"
    YRX_RULES --> YRX_RULE : "yrx_rules_iter()"
    YRX_RULE --> YRX_PATTERN : "yrx_rule_iter_patterns()"
    YRX_PATTERN --> YRX_MATCH : "yrx_pattern_iter_matches()"
    YRX_RULE --> YRX_METADATA : "yrx_rule_iter_metadata()"
```

Sources: [capi/include/yara_x.h:97-125](), [capi/src/compiler.rs:11-14](), [capi/src/scanner.rs:107-111](), [capi/src/rules.rs:10-10](), [capi/src/rule.rs:10-10]()

## Error Handling

The C API uses a thread-local error state. Most functions return a `YRX_RESULT` enum. If a function returns an error code, the detailed error message can be retrieved using `yrx_last_error()`.

Title: Error Handling Data Flow
```mermaid
flowchart LR
    A["API Function Call"] --> B{"YRX_RESULT"}
    B -->|"YRX_SUCCESS"| C["Continue"]
    B -->|"Error Code"| D["LAST_ERROR (Thread Local)"]
    D --> E["yrx_last_error()"]
    E --> F["Detailed CString Message"]
```

| Result Code | Description |
|-------------|-------------|
| `YRX_SUCCESS` | Operation successful. |
| `YRX_SYNTAX_ERROR` | Error in YARA rule syntax. |
| `YRX_VARIABLE_ERROR` | Error defining or setting global variables. |
| `YRX_SCAN_TIMEOUT` | Scan aborted due to timeout. |
| `YRX_SERIALIZATION_ERROR` | Error in `yrx_rules_serialize` or `yrx_rules_deserialize`. |

Sources: [capi/src/lib.rs:119-176](), [capi/include/yara_x.h:56-85]()

## Compiling Rules

Compilation is managed by `YRX_COMPILER`. It supports multiple source files, namespaces, and global variable definitions.

### Compiler Configuration Flags
Flags are passed to `yrx_compiler_create`:
* `YRX_COLORIZE_ERRORS`: Enables ANSI colors in error messages. [capi/include/yara_x.h:19-19]()
* `YRX_RELAXED_RE_SYNTAX`: Mimics legacy YARA regex behavior (e.g., accepting invalid escape sequences). [capi/include/yara_x.h:34-34]()
* `YRX_ENABLE_CONDITION_OPTIMIZATION`: Enables CSE and LICM. [capi/include/yara_x.h:48-48]()
* `YRX_DISABLE_INCLUDES`: Disallows `include` statements in rules. [capi/include/yara_x.h:53-53]()

### The Compilation Lifecycle
Title: Compilation Sequence
```mermaid
sequenceDiagram
    participant App as "Application"
    participant C as "YRX_COMPILER"
    participant R as "YRX_RULES"
    
    App->>C: yrx_compiler_create(flags, &compiler)
    App->>C: yrx_compiler_add_source(compiler, src)
    App->>C: yrx_compiler_define_global_int(compiler, "id", 1)
    App->>C: yrx_compiler_build(compiler)
    C-->>R: Returns pointer to YRX_RULES
    App->>C: yrx_compiler_destroy(compiler)
```

Sources: [capi/src/compiler.rs:79-149](), [capi/src/compiler.rs:373-386](), [capi/src/compiler.rs:537-564]()

## Scanning Data

Scanning requires a `YRX_SCANNER` created from a `YRX_RULES` object.

### Scanner Configuration
* **Timeout**: Set via `yrx_scanner_set_timeout` (in seconds). [capi/src/scanner.rs:155-167]()
* **Fast Scan**: Enabled via `yrx_scanner_fast_scan`. Disables full match tracking for performance. [capi/src/scanner.rs:180-192]()
* **Global Variables**: Values can be updated between scans using `yrx_scanner_set_global_*`. [capi/src/scanner.rs:295-339]()

### Scanning Modes
1. **Buffer Scan**: `yrx_scanner_scan` for contiguous memory. [capi/src/scanner.rs:200-244]()
2. **Multi-block Scan**: `yrx_scanner_scan_block` for streaming or non-contiguous data. [capi/src/scanner.rs:270-285]()

Sources: [capi/src/scanner.rs:122-139](), [capi/src/scanner.rs:200-244]()

## Module Integration

The C API allows users to provide data for YARA modules manually, which is useful for modules that cannot extract data themselves or when data is already available.

* `yrx_scanner_set_module_data`: Sets data that the module will receive. [capi/src/scanner.rs:246-261]()
* `yrx_scanner_set_module_output`: Manually sets the Protobuf output for a module. [capi/src/scanner.rs:185-201]() (Go equivalent: [go/scanner.go:187-201]())

Sources: [capi/src/scanner.rs:246-261]()

## Memory and Buffer Lifecycle

YARA-X C API uses explicit memory management. 

* **Opaque Objects**: Must be freed using their respective destroy functions: `yrx_compiler_destroy`, `yrx_rules_destroy`, `yrx_scanner_destroy`. [capi/src/lib.rs:207-211](), [capi/src/scanner.rs:143-145]()
* **YRX_BUFFER**: Used for serialized rules. Contains a `data` pointer and `length`. Must be destroyed with `yrx_buffer_destroy`. [capi/src/lib.rs:189-211]()
* **Callbacks**: Pointers passed to callbacks (like `YRX_RULE*` or `YRX_MATCH*`) are only valid for the duration of the callback. [capi/include/yara_x.h:130-138](), [capi/include/yara_x.h:178-186]()

Sources: [capi/src/lib.rs:189-211](), [capi/src/rules.rs:169-172]()

## Serialization

Rules can be serialized to a buffer for storage and later deserialized.

* `yrx_rules_serialize`: Produces a `YRX_BUFFER`. [capi/src/rules.rs:84-108]()
* `yrx_rules_deserialize`: Reconstructs `YRX_RULES` from a byte array. [capi/src/rules.rs:113-129]()

Sources: [capi/src/rules.rs:84-129]()

## Language Bindings Integration (Go)

The Go bindings (`package yara_x`) interface with the C API using CGO.

* **Thread Safety**: Go calls `runtime.LockOSThread()` before calling C functions that rely on the thread-local `yrx_last_error()`. [go/main.go:123-125]()
* **Resource Management**: Go uses `runtime.SetFinalizer` to ensure C objects are destroyed when the Go wrapper is garbage collected. [go/scanner.go:103-103](), [go/main.go:208-208]()
* **Callbacks**: Uses `cgo.Handle` to pass Go state to C callbacks (e.g., `onMatchingRule`). [go/scanner.go:96-101]()

Sources: [go/main.go:4-83](), [go/scanner.go:41-105]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py/src/lib.rs](py/src/lib.rs)
- [py/tests/test_api.py](py/tests/test_api.py)
- [py/yara_x.pyi](py/yara_x.pyi)
- [site/content/blog/yara-x-just-got-faster/graph.png](site/content/blog/yara-x-just-got-faster/graph.png)
- [site/content/blog/yara-x-just-got-faster/index.md](site/content/blog/yara-x-just-got-faster/index.md)
- [site/content/blog/yara-x-just-got-smarter/index.md](site/content/blog/yara-x-just-got-smarter/index.md)
- [site/content/docs/api/c.md](site/content/docs/api/c.md)
- [site/content/docs/api/python.md](site/content/docs/api/python.md)
- [site/content/docs/cli/_index.md](site/content/docs/cli/_index.md)
- [site/content/docs/cli/commands.md](site/content/docs/cli/commands.md)
- [site/content/docs/cli/config.md](site/content/docs/cli/config.md)
- [site/hugo_stats.json](site/hugo_stats.json)

</details>



This document provides a comprehensive guide to the YARA-X Python bindings, which allow Python developers to use YARA-X for compiling rules and scanning files or data. The bindings support Python 3.8 and above.

For C API documentation, see [C API](#4.2). For Go API documentation, see [Go Bindings](#4.4).

## Overview

The YARA-X Python API is implemented as a Python extension module using `pyo3` to bridge Rust and Python. The API provides a high-level interface for rule compilation, scanning, and rule formatting. Key features include memory-safe rule pinning, integration with the YARA-X linter system, and support for complex global variable types like Python dictionaries.

## Architecture

The diagram below shows the main components of the YARA-X Python API and their relationships:

```mermaid
classDiagram
    class yara_x {
        +compile(src)
    }
    
    class Compiler {
        +add_source(src, origin)
        +define_global(ident, value)
        +new_namespace(namespace)
        +ignore_module(module)
        +build()
        +errors()
        +warnings()
        +allowed_rule_name(regexp)
    }
    
    class Rules {
        +scan(data)
        +serialize_into(file)
        +deserialize_from(file)
    }
    
    class Scanner {
        +set_global(ident, value)
        +set_timeout(seconds)
        +console_log(callback)
        +scan(data)
        +scan_file(path)
    }
    
    class ScanResults {
        +matching_rules
        +module_outputs
    }
    
    class Rule {
        +identifier
        +namespace
        +tags
        +metadata
        +patterns
    }
    
    class Pattern {
        +identifier
        +matches
    }
    
    class Match {
        +offset
        +length
        +xor_key
    }
    
    class Formatter {
        +format(input, output)
    }
    
    yara_x ..> Compiler : creates
    yara_x ..> Rules : compiles directly
    Compiler --> Rules : builds
    Rules --> ScanResults : performs scan
    Scanner --> ScanResults : performs scan
    Rules --> Scanner : creates
    ScanResults --> Rule : contains
    Rule --> Pattern : contains
    Pattern --> Match : contains
```

Sources: [py/src/lib.rs:1-793](), [py/yara_x.pyi:1-300]()

## Installation

The YARA-X Python module can be installed via pip:

```shell
pip install yara-x
```

Sources: [site/content/docs/api/python.md:27-33]()

## Basic Usage

### Compiling and Scanning

The simplest way to use YARA-X is to compile a rule and scan some data:

```python
import yara_x

# Compile a simple rule
rules = yara_x.compile('rule test {strings: $a = "dummy" condition: $a}')

# Scan some data
matches = rules.scan(b'some dummy data')

# Check for matching rules
for rule in matches.matching_rules:
    print(f"Matched rule: {rule.identifier}")
```

Sources: [py/src/lib.rs:9-13](), [site/content/docs/api/python.md:38-55]()

## Core Components

### The `compile` Function

The `compile` function is a convenience wrapper that creates a `Compiler`, adds the source, and builds the rules in a single call.

```python
rules = yara_x.compile('rule test {strings: $a = "hello" condition: $a}')
```

Sources: [py/src/lib.rs:111-121](), [site/content/docs/api/python.md:105-121]()

### Compiler Class

The `Compiler` class manages the compilation lifecycle. It handles source code ingestion, namespace management, and linter configuration.

```mermaid
sequenceDiagram
    participant User
    participant Compiler
    participant Rules
    
    User->>Compiler: Create Compiler(relaxed_re_syntax, error_on_slow_pattern)
    User->>Compiler: define_global("var_name", value)
    User->>Compiler: new_namespace("namespace_name")
    User->>Compiler: add_source("rule source code", "origin")
    Note over Compiler: Compiles rules, tracks errors/warnings
    User->>Compiler: build()
    Compiler->>Rules: Create compiled Rules
    Compiler-->>User: Return Rules
```

The `Compiler` allows:
- **Linter Integration**: Use `allowed_rule_name`, `allowed_tags`, and `allowed_metadata` to enforce coding standards. [py/yara_x.pyi:166-194]()
- **Global Variables**: Define variables before adding source code. [py/yara_x.pyi:96-115]()
- **Module Control**: Use `ignore_module` to skip unsupported modules without failing compilation. [py/yara_x.pyi:127-137]()

Sources: [py/src/lib.rs:124-324](), [py/yara_x.pyi:22-195]()

### Rules Class

The `Rules` class represents a compiled set of YARA rules. It is designed with memory safety in mind, using `PhantomPinned` to ensure the underlying Rust `Rules` object remains stable in memory during use. [py/src/lib.rs:582-588]()

Sources: [py/src/lib.rs:582-637](), [py/yara_x.pyi:226-254]()

### Scanner Class

The `Scanner` class provides advanced scanning capabilities, including timeouts and callbacks.

```python
scanner = yara_x.Scanner(rules)
scanner.set_timeout(60)
scanner.console_log(lambda msg: print(f"Log: {msg}"))
results = scanner.scan(data)
```

Sources: [py/src/lib.rs:332-448](), [py/yara_x.pyi:257-300]()

## IO Abstractions: PyReader and PyWriter

The Python bindings implement custom IO bridges to allow Rust to read from and write to Python file-like objects (e.g., `io.BytesIO`, `io.StringIO`).

- **PyReader**: Implements `std::io::Read`. It handles the conversion between Python's character-based `read()` (for `TextIO`) and Rust's byte-based requirements using an internal buffer to store excess bytes from multibyte characters. [py/src/lib.rs:208-261]()
- **PyWriter**: Implements `std::io::Write`. It forwards Rust write operations to the Python object's `write()` method and ensures synchronization via `flush()`. [py/src/lib.rs:263-305]()

Sources: [py/src/lib.rs:208-305]()

## Global Variables and Dictionary Conversion

YARA-X supports passing complex data structures as global variables. The Python bindings facilitate this by converting Python dictionaries into a format YARA-X can understand.

- **dict_to_json**: Uses the Python `json.dumps` module to serialize Python dictionaries, which are then parsed into `serde_json::Value` for the Rust engine. [py/src/lib.rs:45-55]()
- **Supported Types**: Global variables can be `bool`, `int`, `float`, `str`, `bytes`, or `dict`. [py/yara_x.pyi:106-115]()

Sources: [py/src/lib.rs:45-55](), [py/yara_x.pyi:96-116]()

## Rule Formatter

The `Formatter` class wraps the `yara_x_fmt` crate, providing Pythonic control over YARA rule styling.

```python
formatter = yara_x.Formatter(indent_spaces=4, align_metadata=True)
formatter.format(input_file, output_file)
```

It supports fine-grained options such as:
- `align_metadata` and `align_patterns`
- `indent_section_headers` and `indent_section_contents`
- `newline_before_curly_brace`

Sources: [py/src/lib.rs:107-175](), [py/yara_x.pyi:310-344]()

## Error Handling

The API uses custom exception classes to provide clear feedback on failures.

- **CompileError**: Raised during rule compilation failures. [py/yara_x.pyi:6-9]()
- **ScanError**: Raised for general scanning failures. [py/yara_x.pyi:11-14]()
- **TimeoutError**: Raised specifically when a scan exceeds its `set_timeout` limit. [py/yara_x.pyi:16-19]()

Sources: [py/src/lib.rs:743-768](), [py/yara_x.pyi:6-20]()

## Module System Integration

The Python bindings expose information about which YARA-X modules are available in the current build.

```rust
enum SupportedModules {
    Lnk, Macho, Elf, Pe, Dotnet, Crx, Dex
}
```

Sources: [py/src/lib.rs:57-74]()

---

# Page: Go Bindings

# Go Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capi/include/yara_x.h](capi/include/yara_x.h)
- [capi/src/compiler.rs](capi/src/compiler.rs)
- [capi/src/lib.rs](capi/src/lib.rs)
- [capi/src/scanner.rs](capi/src/scanner.rs)
- [capi/src/tests.rs](capi/src/tests.rs)
- [go/compiler.go](go/compiler.go)
- [go/compiler_test.go](go/compiler_test.go)
- [go/example_test.go](go/example_test.go)
- [go/go.mod](go/go.mod)
- [go/go.sum](go/go.sum)
- [go/main.go](go/main.go)
- [go/scanner.go](go/scanner.go)
- [go/scanner_test.go](go/scanner_test.go)

</details>



This page documents the Go bindings for YARA-X, which provide a way to use YARA-X functionality from Go applications. The Go bindings are built on top of the C API and provide a more idiomatic Go interface for working with YARA rules.

## Overview

The YARA-X Go bindings allow Go developers to:
- Compile YARA rules from source code.
- Scan data with compiled rules.
- Access rule metadata, patterns, and matches.
- Serialize and deserialize compiled rules.
- Define and manipulate global variables.
- Configure compiler and scanner behavior.

### System Data Flow

The following diagram illustrates the relationship between the Go application, the bindings, and the underlying Rust core.

Title: Go Bindings Integration Flow
```mermaid
flowchart TB
    subgraph "Go Application Space"
        GoApp["Go Code"]
    end
    
    subgraph "YARA-X Go Bindings (github.com/VirusTotal/yara-x/go)"
        Compiler["Compiler struct"]
        Rules["Rules struct"]
        Scanner["Scanner struct"]
        ScanResults["ScanResults struct"]
    end
    
    subgraph "C API Bridge (capi/)"
        CAPI["C API Layer (yara_x.h)"]
    end
    
    subgraph "YARA-X Core (Rust)"
        Core["Rust Implementation (yara-x crate)"]
    end
    
    GoApp --> Compiler
    GoApp --> Rules
    GoApp --> Scanner
    Scanner --> ScanResults
    GoApp --> ScanResults
    
    Compiler --> CAPI
    Rules --> CAPI
    Scanner --> CAPI
    
    CAPI --> Core
```

Sources: [go/main.go:1-132](), [go/compiler.go:1-11](), [go/scanner.go:1-38]()

## Architecture

The Go bindings bridge between Go code and the YARA-X Rust implementation through CGO and the C API. It utilizes `cgo.Handle` to manage pointers to Go objects during C callbacks and `runtime.LockOSThread` to safely interact with thread-local error states in the C layer.

Title: Go-to-Code Entity Mapping
```mermaid
flowchart TD
    subgraph "Go Layer Entities"
        Compiler["Compiler (go/compiler.go)"]
        Rules["Rules (go/main.go)"]
        Scanner["Scanner (go/scanner.go)"]
        ScanResults["ScanResults (go/scanner.go)"]
        Rule["Rule (go/main.go)"]
    end
    
    subgraph "CGO & Callback Bridge"
        CGO["CGO Callbacks (go/main.go)"]
        Handles["cgo.Handle (runtime/cgo)"]
    end
    
    subgraph "C API Entities (capi/include/yara_x.h)"
        YRX_COMPILER["YRX_COMPILER (opaque struct)"]
        YRX_RULES["YRX_RULES (opaque struct)"]
        YRX_SCANNER["YRX_SCANNER (opaque struct)"]
        YRX_RULE["YRX_RULE (opaque struct)"]
    end
    
    Compiler -- "wraps" --> YRX_COMPILER
    Rules -- "wraps" --> YRX_RULES
    Scanner -- "wraps" --> YRX_SCANNER
    Rule -- "wraps" --> YRX_RULE
    
    Scanner -- "registers" --> CGO
    CGO -- "uses" --> Handles
    Handles -- "points to" --> Scanner
```

Sources: [go/main.go:85-92](), [go/scanner.go:41-61](), [capi/include/yara_x.h:97-109]()

## Core Types

The Go bindings define several core types that map to their C API counterparts:

| Go Type | C API Type | Description |
|---------|------------|-------------|
| `Compiler` | `YRX_COMPILER` | Compiles YARA source code into rules [go/compiler.go:214-217]() |
| `Rules` | `YRX_RULES` | Represents compiled YARA rules [go/main.go:134-134]() |
| `Scanner` | `YRX_SCANNER` | Scans data with compiled rules [go/scanner.go:41-61]() |
| `ScanResults` | N/A | Contains results from a scan operation [go/scanner.go:64-66]() |
| `Rule` | `YRX_RULE` | Represents a single YARA rule [go/main.go:252-257]() |
| `Pattern` | `YRX_PATTERN` | Represents a pattern in a rule [go/main.go:343-346]() |
| `Match` | `YRX_MATCH` | Information about a pattern match [go/main.go:380-380]() |
| `Metadata` | `YRX_METADATA` | A metadata entry in a rule [go/main.go:427-431]() |

Sources: [go/main.go:134-431](), [go/scanner.go:41-66](), [capi/include/yara_x.h:97-126]()

## Compiling Rules

### Simple Compilation
The `Compile` function provides a high-level entry point for compiling a single source string into a `Rules` object.

```go
rules, err := yara_x.Compile("rule test { condition: true }")
```
Sources: [go/main.go:96-105]()

### Using the Compiler Type
For complex scenarios (namespaces, global variables, multiple sources), use the `Compiler` struct.

```go
c, _ := yara_x.NewCompiler()
c.NewNamespace("my_namespace")
c.AddSource("rule test { condition: true }")
rules := c.Build()
```
Sources: [go/compiler.go:254-325]()

## Compiler Options

Compiler behavior is customized via `CompileOption` functions passed to `NewCompiler` or `Compile`.

| Option | Description |
|--------|-------------|
| `Globals(vars)` | Defines initial global variables [go/compiler.go:31-38]() |
| `IgnoreModule(name)` | Ignores a module, issuing a warning instead of error [go/compiler.go:49-54]() |
| `RelaxedReSyntax(bool)` | Mimics YARA's relaxed regex parsing [go/compiler.go:95-100]() |
| `ConditionOptimization(bool)`| Enables CSE and LICM optimizations [go/compiler.go:102-111]() |
| `ErrorOnSlowPattern(bool)` | Treats slow patterns as errors [go/compiler.go:113-120]() |
| `EnableIncludes(bool)` | Enables/disables `include` directives [go/compiler.go:138-143]() |

Sources: [go/compiler.go:13-143](), [capi/include/yara_x.h:17-53]()

## Scanning Data

The `Scanner` type provides fine-grained control over the scanning process.

```go
scanner := yara_x.NewScanner(rules)
defer scanner.Destroy()

scanner.SetTimeout(10 * time.Second)
results, err := scanner.Scan(data)
```

### Callback Implementation
The scanner uses an exported Go function `onMatchingRule` as a callback for the C API. It identifies the originating `Scanner` instance using a `cgo.Handle`.

```go
//export onMatchingRule
func onMatchingRule(rule *C.YRX_RULE, handle C.uintptr_t) {
    h := cgo.Handle(handle)
    scanner, _ := h.Value().(*Scanner)
    scanner.matchingRules = append(scanner.matchingRules, newRule(rule))
}
```
Sources: [go/scanner.go:75-83](), [go/scanner.go:98-101]()

## Serialization

The `Rules` serialization pipeline allows saving compiled rules to an `io.Writer` and loading them back from an `io.Reader`. This avoids re-compilation overhead.

1. **WriteTo**: Serializes rules into a `YRX_BUFFER` using `yrx_rules_serialize`, then writes to the Go writer in 64MB chunks without extra copies by using `reflect.SliceHeader` to point directly to the C buffer [go/main.go:146-197]().
2. **ReadFrom**: Reads all data from an `io.Reader` and uses `yrx_rules_deserialize` to reconstruct the `Rules` object [go/main.go:110-131]().

Sources: [go/main.go:110-197](), [capi/src/rules.rs:114-160]()

## Memory Management

Memory is managed through a combination of Go finalizers and explicit `Destroy` methods.

- **Finalizers**: `runtime.SetFinalizer` is used on `Compiler`, `Rules`, and `Scanner` to ensure the underlying C objects (e.g., `yrx_compiler_destroy`, `yrx_rules_destroy`) are freed when the Go objects are garbage collected [go/scanner.go:103](), [go/compiler.go:323]().
- **Explicit Cleanup**: Users can call `.Destroy()` to free C resources immediately [go/main.go:203-209](), [go/scanner.go:326-339]().
- **runtime.KeepAlive**: Used extensively to prevent the Go garbage collector from reclaiming an object while its underlying pointer is being used in a C call [go/scanner.go:116](), [go/main.go:223]().

Sources: [go/main.go:199-209](), [go/scanner.go:103-117](), [go/compiler.go:565-576]()

## Thread-Local Error State

YARA-X maintains error messages in thread-local storage via `yrx_last_error`. To ensure consistency when retrieving these errors in Go, the bindings use `runtime.LockOSThread()`.

```go
runtime.LockOSThread()
defer runtime.UnlockOSThread()

if C.yrx_rules_deserialize(...) != C.YRX_SUCCESS {
    return nil, errors.New(C.GoString(C.yrx_last_error()))
}
```
Sources: [go/main.go:123-128](), [go/scanner.go:148-181](), [capi/src/lib.rs:119-128]()

---

# Page: JavaScript/WASM Bindings and Playground

# JavaScript/WASM Bindings and Playground

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/sync_version.py](.github/scripts/sync_version.py)
- [.github/workflows/publish_npm_package.yaml](.github/workflows/publish_npm_package.yaml)
- [js-wasm/Cargo.toml](js-wasm/Cargo.toml)
- [js-wasm/README.md](js-wasm/README.md)
- [js-wasm/package.json](js-wasm/package.json)
- [js-wasm/src/lib.rs](js-wasm/src/lib.rs)
- [js-wasm/tests-js/end_to_end.test.js](js-wasm/tests-js/end_to_end.test.js)
- [js-wasm/tests-js/npm_package_import.test.js](js-wasm/tests-js/npm_package_import.test.js)
- [js-wasm/tests/wasm_api.rs](js-wasm/tests/wasm_api.rs)
- [js-wasm/tests/wasm_browser_api.rs](js-wasm/tests/wasm_browser_api.rs)
- [js-wasm/tests/wasm_modules.rs](js-wasm/tests/wasm_modules.rs)
- [playground/README.MD](playground/README.MD)
- [playground/package.json](playground/package.json)
- [playground/pnpm-lock.yaml](playground/pnpm-lock.yaml)
- [playground/src/app/yara-playground-app.ts](playground/src/app/yara-playground-app.ts)
- [playground/src/components/yara-result-panel.ts](playground/src/components/yara-result-panel.ts)
- [playground/src/components/yara-status-bar.ts](playground/src/components/yara-status-bar.ts)
- [playground/src/editor/yara-monaco.ts](playground/src/editor/yara-monaco.ts)
- [playground/src/results/summarize-result.ts](playground/src/results/summarize-result.ts)
- [playground/src/services/wasm-yara-engine.ts](playground/src/services/wasm-yara-engine.ts)
- [playground/src/services/wasm-yara-language-server.ts](playground/src/services/wasm-yara-language-server.ts)
- [playground/src/services/yara-engine.ts](playground/src/services/yara-engine.ts)

</details>



The YARA-X JavaScript ecosystem provides a high-performance, browser-compatible implementation of the YARA-X engine. This is achieved through WebAssembly (WASM) bindings that wrap the core Rust library, complemented by a web-based playground for real-time rule development and testing.

## JavaScript/WASM Bindings (`@virustotal/yara-x`)

The `@virustotal/yara-x` package is the official NPM distribution of YARA-X compiled for WebAssembly. It uses `wasm-bindgen` to expose a high-level JavaScript API that mirrors the core Rust functionality.

### Core Architecture

The bindings are implemented in the `js-wasm` crate. The architecture focuses on bridging the gap between JavaScript's garbage-collected environment and WASM's linear memory.

1.  **WASM Wrapper Classes**: Rust structs like `Compiler`, `Rules`, and `Scanner` are wrapped in `wasm-bindgen` annotated structs (`WasmCompiler`, `WasmRules`, `WasmScanner`) [js-wasm/src/lib.rs:222-224]().
2.  **Serialization**: Complex scan results and metadata are passed between WASM and JavaScript using `serde-wasm-bindgen`, converting Rust types into plain JavaScript objects [js-wasm/src/lib.rs:21-26]().
3.  **Module Support**: The WASM build includes the full suite of YARA-X modules (PE, ELF, Mach-O, etc.), which are tested within the WASM environment [js-wasm/tests/wasm_modules.rs:69-147]().

### Data Flow: Compilation and Scanning

The following diagram illustrates the flow from a YARA source string to a scan result within the JavaScript environment.

**WASM API Data Flow**
```mermaid
graph TD
    subgraph "JavaScript Space"
        JS_Src["YARA Source String"]
        JS_Payload["Uint8Array (Data)"]
        JS_Result["ScanResult (JSON Object)"]
    end

    subgraph "WASM / Rust Space (js-wasm)"
        W_Comp["WasmCompiler"]
        W_Rules["WasmRules"]
        W_Scan["WasmScanner"]
        Core_Lib["yara-x Core"]
    end

    JS_Src -- "addSource()" --> W_Comp
    W_Comp -- "compile" --> Core_Lib
    W_Comp -- "build()" --> W_Rules
    JS_Payload -- "scan()" --> W_Rules
    W_Rules -- "YaraScanner::scan()" --> Core_Lib
    Core_Lib -- "Match Results" --> W_Scan
    W_Scan -- "serde_wasm_bindgen" --> JS_Result
```
Sources: [js-wasm/src/lib.rs:222-1218](), [js-wasm/README.md:11-32]()

### Explicit Resource Management

Because WASM objects live in a linear heap outside the JavaScript GC, they must be manually freed to prevent memory leaks. The package supports the modern JavaScript `using` keyword (Explicit Resource Management) via `[Symbol.dispose]` [js-wasm/README.md:101-132]().

| Class | Cleanup Method | Responsibility |
| :--- | :--- | :--- |
| `Compiler` | `.free()` / `using` | Frees the internal `YaraCompiler` and accumulated errors. |
| `Rules` | `.free()` / `using` | Frees the compiled WASM bytecode and rule metadata. |
| `Scanner` | `.free()` / `using` | Frees the `YaraScanner` instance and its internal state. |

Sources: [js-wasm/README.md:101-132]()

## Browser-Based Playground

The YARA-X Playground is a Vite-based web application that provides a full IDE-like experience for YARA-X in the browser.

### Playground Architecture

The playground integrates the WASM bindings with the Monaco Editor and the YARA-X Language Server (running in a Web Worker).

**Playground System Architecture**
```mermaid
graph LR
    subgraph "Browser Main Thread"
        App["Playground App (Lit)"]
        Monaco["Monaco Editor"]
        UI_Results["Result Panel"]
    end

    subgraph "Web Worker: Language Server"
        LSP["yr-ls (WASM)"]
    end

    subgraph "Web Worker: Scan Engine"
        WasmEngine["@virustotal/yara-x"]
    end

    Monaco -- "Diagnostics/Hover" --> LSP
    App -- "Rule Source" --> WasmEngine
    WasmEngine -- "ScanResult" --> UI_Results
```
Sources: [playground/package.json:16-23](), [playground/src/app/yara-playground-app.ts:1-50]()

### Key Components

*   **`WasmCompiler` / `WasmScanner`**: Utilized by the playground to perform real-time scanning of user-provided samples against the current rule [js-wasm/src/lib.rs:222-224]().
*   **Monaco Integration**: The editor is configured to use `yr-ls` for syntax highlighting, linting, and autocomplete [playground/src/editor/yara-monaco.ts:1-30]().
*   **Vite Build Pipeline**: The playground is built using Vite, which handles the complex task of loading WASM modules and worker scripts [playground/package.json:9-13]().

## Build and Distribution

The NPM package is built using `wasm-pack` with a specific profile to optimize for size and performance.

### Build Pipeline
1.  **Compilation**: `wasm-pack build --target web` compiles the Rust code to `wasm32-unknown-unknown` [js-wasm/package.json:29]().
2.  **Optimization**: `wasm-opt` is used to reduce the size of the generated `.wasm` binary [.github/workflows/publish_npm_package.yaml:36-38]().
3.  **Version Syncing**: A Python script ensures the NPM `package.json` version matches the workspace `Cargo.toml` version [.github/scripts/sync_version.py:1-31]().

### CI/CD Integration
The publication process is automated via GitHub Actions, which installs the necessary Rust targets and Node.js environment to build and publish the `@virustotal/yara-x` package to the NPM registry [.github/workflows/publish_npm_package.yaml:1-48]().

Sources: [.github/workflows/publish_npm_package.yaml:1-48](), [js-wasm/package.json:28-36](), [.github/scripts/sync_version.py:1-31]()

---

# Page: Language Server

# Language Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ls/Cargo.toml](ls/Cargo.toml)
- [ls/editors/code/package.json](ls/editors/code/package.json)
- [ls/editors/code/src/extension.ts](ls/editors/code/src/extension.ts)
- [ls/src/configuration.rs](ls/src/configuration.rs)
- [ls/src/documents/document.rs](ls/src/documents/document.rs)
- [ls/src/documents/storage.rs](ls/src/documents/storage.rs)
- [ls/src/features/code_action.rs](ls/src/features/code_action.rs)
- [ls/src/features/diagnostics.rs](ls/src/features/diagnostics.rs)
- [ls/src/features/document_highlight.rs](ls/src/features/document_highlight.rs)
- [ls/src/features/document_symbol.rs](ls/src/features/document_symbol.rs)
- [ls/src/features/formatting.rs](ls/src/features/formatting.rs)
- [ls/src/features/goto.rs](ls/src/features/goto.rs)
- [ls/src/features/hover.rs](ls/src/features/hover.rs)
- [ls/src/features/inlay_hint.rs](ls/src/features/inlay_hint.rs)
- [ls/src/features/references.rs](ls/src/features/references.rs)
- [ls/src/features/rename.rs](ls/src/features/rename.rs)
- [ls/src/features/selection_range.rs](ls/src/features/selection_range.rs)
- [ls/src/features/semantic_tokens.rs](ls/src/features/semantic_tokens.rs)
- [ls/src/features/signature_help.rs](ls/src/features/signature_help.rs)
- [ls/src/lib.rs](ls/src/lib.rs)
- [ls/src/main.rs](ls/src/main.rs)
- [ls/src/server.rs](ls/src/server.rs)
- [ls/src/tests/mod.rs](ls/src/tests/mod.rs)
- [ls/src/tests/testdata/code_action.response.json](ls/src/tests/testdata/code_action.response.json)
- [ls/src/tests/testdata/code_action.yar](ls/src/tests/testdata/code_action.yar)
- [ls/src/tests/testdata/diagnostics2.response.json](ls/src/tests/testdata/diagnostics2.response.json)
- [ls/src/tests/testdata/diagnostics3.response.json](ls/src/tests/testdata/diagnostics3.response.json)
- [ls/src/tests/testdata/diagnostics4.response.json](ls/src/tests/testdata/diagnostics4.response.json)
- [ls/src/tests/testdata/diagnostics5.response.json](ls/src/tests/testdata/diagnostics5.response.json)
- [ls/src/tests/testdata/diagnostics6.response.json](ls/src/tests/testdata/diagnostics6.response.json)
- [ls/src/tests/testdata/diagnostics7.request.json](ls/src/tests/testdata/diagnostics7.request.json)
- [ls/src/tests/testdata/diagnostics7.response.json](ls/src/tests/testdata/diagnostics7.response.json)
- [ls/src/tests/testdata/diagnostics7.yar](ls/src/tests/testdata/diagnostics7.yar)
- [ls/src/tests/testdata/formatting1.response.json](ls/src/tests/testdata/formatting1.response.json)
- [ls/src/tests/testdata/hover11.request.json](ls/src/tests/testdata/hover11.request.json)
- [ls/src/tests/testdata/hover11.response.json](ls/src/tests/testdata/hover11.response.json)
- [ls/src/tests/testdata/hover11.yar](ls/src/tests/testdata/hover11.yar)
- [ls/src/tracing.rs](ls/src/tracing.rs)
- [ls/src/utils/cst_traversal.rs](ls/src/utils/cst_traversal.rs)
- [ls/src/utils/modules.rs](ls/src/utils/modules.rs)
- [ls/src/worker.rs](ls/src/worker.rs)

</details>



The `yara-x-ls` crate implements the **Language Server Protocol (LSP)** for YARA-X, providing a rich development experience for YARA rule authors. It is packaged as the `yr-ls` binary and serves as the backend for IDE integrations, such as the official Visual Studio Code extension.

The server leverages the `yara-x` core engine to provide real-time diagnostics, semantic analysis, and code intelligence by operating directly on the Concrete Syntax Tree (CST) and the full compiler infrastructure.

### System Architecture

The language server is built using the `async-lsp` framework, which handles the asynchronous communication between the server and the development tool (client) [ls/src/server.rs:1-7](). It supports both standard native environments (via `tokio`) and WebAssembly (WASM) targets for browser-based IDEs [ls/src/server.rs:71-79]().

#### Code Entity Map: Server Core

The following diagram shows how the `YARALanguageServer` coordinates between the LSP protocol layer and the YARA-X internal components.

```mermaid
graph TD
    subgraph "LSP Protocol Layer"
        Client["Language Client (IDE)"]
        Router["async_lsp::Router"]
    end

    subgraph "Server State (Code Entity Space)"
        LS["YARALanguageServer"]
        Storage["DocumentStorage"]
        Config["Config"]
    end

    subgraph "YARA-X Core Integration"
        Parser["yara_x_parser::cst"]
        Compiler["yara_x::Compiler"]
        Fmt["yara_x_fmt::Formatter"]
    end

    Client -- "JSON-RPC" --> Router
    Router -- "dispatch" --> LS
    LS -- "manages" --> Storage
    LS -- "reads" --> Config
    
    Storage -- "produces" --> Parser
    LS -- "invokes features" --> Compiler
    LS -- "invokes features" --> Fmt
```
**Sources:** [ls/src/server.rs:107-122](), [ls/src/lib.rs:27-41](), [ls/src/documents/storage.rs:26-30]()

---

### Key Components

#### YARALanguageServer
The central struct implementing the `async_lsp::LanguageServer` trait [ls/src/server.rs:107-128](). It maintains the `ClientSocket` for communication, a `DocumentStorage` for open files, and the current `Config` [ls/src/server.rs:107-122]().

#### DocumentStorage & Caching
The `DocumentStorage` manages both "opened" documents (active in the editor) and "cached" documents (files in the workspace) [ls/src/documents/storage.rs:26-30](). 
- **Workspace Caching:** When `cache_workspace` is enabled in settings, the server can walk the entire workspace directory to build a cache of YARA files [ls/src/documents/storage.rs:98-118]().
- **Include Resolution:** It provides logic to find rule definitions by recursively traversing `include` statements [ls/src/documents/storage.rs:130-181]().

#### Feature Modules
The server logic is partitioned into specific features located in `ls/src/features/`:
- **Diagnostics:** Uses the full `yara_x::Compiler` to provide syntax and semantic errors, including type checking and pattern validation [ls/src/features/diagnostics.rs:59-62]().
- **Hover:** Provides information about patterns, rules, and module functions (including documentation strings) [ls/src/features/hover.rs:79-88]().
- **Completion:** Suggests YARA keywords, module names, and rule identifiers.
- **Goto Definition / References:** Uses CST traversal to locate declarations and usages of rules and patterns [ls/src/features/goto.rs](), [ls/src/features/references.rs]().
- **Formatting:** Integrates the `yara-x-fmt` crate to provide on-demand or on-save code formatting [ls/src/features/formatting.rs]().

---

### Configuration and Linting

The server supports extensive client-side configuration via the `Config` struct [ls/src/configuration.rs:7-16](). This allows users to define custom linting rules that are enforced during the diagnostic phase:

| Feature | Description | Code Pointer |
| :--- | :--- | :--- |
| **Rule Name Validation** | Enforces a regex pattern for all rule identifiers. | [ls/src/features/diagnostics.rs:88-92]() |
| **Metadata Validation** | Ensures specific `meta` fields are present and match types (string, integer, date, etc.). | [ls/src/features/diagnostics.rs:94-117]() |
| **Formatting Options** | Configures alignment for metadata and patterns. | [ls/src/configuration.rs:19-29]() |

---

### Language Server Lifecycle

The following diagram illustrates the flow from a file being opened to the generation of diagnostics.

```mermaid
sequenceDiagram
    participant C as Client (IDE)
    participant LS as YARALanguageServer
    participant DS as DocumentStorage
    participant YXC as yara_x::Compiler

    C->>LS: textDocument/didOpen (uri, text)
    LS->>DS: insert(uri, text)
    DS->>DS: Parse CST
    LS->>LS: compiler_diagnostics(document)
    LS->>YXC: new()
    LS->>YXC: add_source(text)
    YXC-->>LS: Vec<Error/Warning>
    LS->>C: textDocument/publishDiagnostics
```
**Sources:** [ls/src/server.rs:188-200](), [ls/src/documents/storage.rs:43-50](), [ls/src/features/diagnostics.rs:59-66]()

---

### Target Support
- **Native:** Supports full filesystem access, workspace walking using `walkdir`, and multi-threaded execution via `tokio` [ls/Cargo.toml:43-47]().
- **WASM:** Targeted at browser environments (e.g., the YARA-X Playground). Filesystem-dependent features like workspace walking are disabled in this mode [ls/src/documents/storage.rs:121-124]().

---

### Child Pages

- [VS Code Extension](#4.6.1) — The Visual Studio Code extension for YARA-X (`yr-ls`). Covers the extension entry point, bundled binary distribution, and configuration.

Sources: [ls/src/server.rs](), [ls/src/lib.rs](), [ls/src/documents/storage.rs](), [ls/src/features/diagnostics.rs](), [ls/src/configuration.rs](), [ls/Cargo.toml]()

---

# Page: VS Code Extension

# VS Code Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/code_health.yaml](.github/workflows/code_health.yaml)
- [.github/workflows/coverage.yaml](.github/workflows/coverage.yaml)
- [.github/workflows/golang.yaml](.github/workflows/golang.yaml)
- [.github/workflows/pr_title.yaml](.github/workflows/pr_title.yaml)
- [.github/workflows/publish_vscode_extension.yaml](.github/workflows/publish_vscode_extension.yaml)
- [.github/workflows/python.yaml](.github/workflows/python.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/site.yaml](.github/workflows/site.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/wasm.yaml](.github/workflows/wasm.yaml)
- [.gitignore](.gitignore)
- [ls/README.md](ls/README.md)
- [ls/editors/code/.gitignore](ls/editors/code/.gitignore)
- [ls/editors/code/README.md](ls/editors/code/README.md)
- [ls/editors/code/images/demo.gif](ls/editors/code/images/demo.gif)
- [ls/editors/code/images/outline.gif](ls/editors/code/images/outline.gif)
- [ls/editors/code/images/quickfix.gif](ls/editors/code/images/quickfix.gif)
- [ls/editors/code/images/settings.gif](ls/editors/code/images/settings.gif)
- [ls/editors/code/package-lock.json](ls/editors/code/package-lock.json)
- [py/pyproject.toml](py/pyproject.toml)

</details>



The YARA-X Visual Studio Code extension provides a rich development environment for YARA rules by integrating the `yr-ls` Language Server directly into the IDE. It enables professional-grade features such as real-time diagnostics, advanced syntax highlighting, and rule refactoring.

## Overview

The extension serves as a thin TypeScript client that manages the lifecycle of the `yr-ls` binary. It is responsible for starting the language server, establishing a Language Server Protocol (LSP) connection, and bridging VS Code configuration settings to the server's runtime behavior.

### Data Flow and Architecture

The following diagram illustrates the relationship between the VS Code environment, the extension client, and the Rust-based language server.

**VS Code Extension Architecture**

```mermaid
graph TD
    subgraph "VS Code Process"
        "VS_Code_UI"["VS Code Editor UI"]
        "Ext_Host"["Extension Host"]
    end

    subgraph "YARA-X Extension (TypeScript)"
        "extension.ts"["extension.ts (Entry Point)"]
        "VS_Client"["vscode-languageclient"]
    end

    subgraph "Language Server Process"
        "yr-ls"["yr-ls Binary (Rust)"]
    end

    "VS_Code_UI" -- "User Input / Settings" --> "Ext_Host"
    "Ext_Host" -- "activate()" --> "extension.ts"
    "extension.ts" -- "Initialize" --> "VS_Client"
    "VS_Client" -- "Spawn / Stdio" --> "yr-ls"
    "yr-ls" -- "LSP Responses/Diagnostics" --> "VS_Client"
    "VS_Client" -- "UI Updates" --> "VS_Code_UI"
```

**Sources:**
* [ls/editors/code/package-lock.json:8-12]()
* [ls/editors/code/README.md:1-5]()

## Implementation Details

### Extension Entry Point
The extension is built using the `vscode-languageclient` Node.js package [ls/editors/code/package-lock.json:10-12](). The primary responsibility of the TypeScript code is to locate the bundled `yr-ls` binary and configure the `LanguageClientOptions`.

Key functions typically handled in the extension entry point include:
1. **Server Discovery**: Identifying the path to the `yr-ls` executable, which is bundled in the `dist` directory during the build process [/.github/workflows/publish_vscode_extension.yaml:69-70]().
2. **Client Configuration**: Setting up document selectors for `yara` and `yar` file extensions [ls/editors/code/README.md:43-44]().
3. **Synchronization**: Managing how configuration changes (under the `YARA.*` namespace) are pushed to the server [ls/editors/code/README.md:48-49]().

### Bundled Binary Distribution
Unlike many extensions that require a separate installation of a language server, the YARA-X extension bundles a pre-compiled `yr-ls` binary for specific platforms. The build pipeline generates binaries for:
* `linux-x64` [/.github/workflows/publish_vscode_extension.yaml:22-25]()
* `win32-x64` [/.github/workflows/publish_vscode_extension.yaml:27-30]()
* `darwin-x64` [/.github/workflows/publish_vscode_extension.yaml:32-35]()
* `darwin-arm64` [/.github/workflows/publish_vscode_extension.yaml:37-41]()

**Sources:**
* [/.github/workflows/publish_vscode_extension.yaml:13-41]()
* [ls/editors/code/README.md:40-45]()

## Configuration Settings

The extension exposes several settings to control the validation logic of the underlying `yr-ls` engine. These are defined in the `package.json` and accessible via the VS Code Settings UI.

| Setting | Type | Description |
| :--- | :--- | :--- |
| `YARA.ruleNameValidation` | `string` | A regex pattern that rule identifiers must match (e.g., `^APT_.+$`) [ls/editors/code/README.md:66-72](). |
| `YARA.metadataValidation` | `array` | A list of objects defining required metadata fields and their expected types [ls/editors/code/README.md:74-91](). |

### Metadata Validation Schema
The `metadataValidation` setting allows users to enforce organizational standards for YARA rules. Each object in the array supports:
* `identifier`: The name of the metadata key (e.g., `author`) [ls/editors/code/README.md:81]().
* `required`: Boolean indicating if the field must exist [ls/editors/code/README.md:83]().
* `type`: Validates the value type (`string`, `integer`, `float`, `bool`, `date`) [ls/editors/code/README.md:84-86]().
* `format`: Specifically for `date` types, using `chrono` format specifiers [ls/editors/code/README.md:87-90]().

**Sources:**
* [ls/editors/code/README.md:50-64]()
* [ls/editors/code/README.md:79-91]()

## Publishing Pipeline

The extension is published to the Visual Studio Marketplace using a dedicated GitHub Actions workflow.

### Build and Publish Workflow
The process involves cross-compiling the Rust language server and packaging it into a `.vsix` file for each target platform.

**Publishing Data Flow**

```mermaid
graph LR
    subgraph "CI Environment"
        "Rust_Build"["cargo build --release"]
        "Sync_Ver"["sync_version.py"]
        "VSCE_Pkg"["vsce package --target"]
        "VSCE_Pub"["vsce publish"]
    end

    subgraph "Artifacts"
        "yr_ls_bin"["yr-ls Binary"]
        "vsix_file"["platform.vsix"]
    end

    "Sync_Ver" -- "Update Manifests" --> "Rust_Build"
    "Rust_Build" -- "Produces" --> "yr_ls_bin"
    "yr_ls_bin" -- "Copy to ls/editors/code/dist/" --> "VSCE_Pkg"
    "VSCE_Pkg" -- "Bundles" --> "vsix_file"
    "vsix_file" -- "Upload" --> "VSCE_Pub"
    "VSCE_Pub" -- "API Call" --> "VS_Marketplace"["Visual Studio Marketplace"]
```

### Key Steps in Pipeline:
1. **Version Syncing**: A Python script `sync_version.py` ensures the Cargo version matches the extension's `package.json` version [/.github/workflows/publish_vscode_extension.yaml:54-55]().
2. **Platform Compilation**: The `yr-ls` binary is built for the specific target architecture defined in the matrix [/.github/workflows/publish_vscode_extension.yaml:63-64]().
3. **Packaging**: The `@vscode/vsce` tool is used to create the platform-specific `.vsix` archive, including the binary in the `dist/` folder [/.github/workflows/publish_vscode_extension.yaml:77-81]().
4. **Marketplace Upload**: The package is published using a Personal Access Token (`VSCE_PAT`) [/.github/workflows/publish_vscode_extension.yaml:83-88]().

**Sources:**
* [/.github/workflows/publish_vscode_extension.yaml:1-89]()
* [ls/editors/code/package-lock.json:18-18]()

---

# Page: Data Serialization

# Data Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/commands/dump.rs](cli/src/commands/dump.rs)
- [lib/src/modules/dotnet/tests/testdata/0224ad9739f5fa64a2a63e23ef6a0e3152020fc7964243fc845cad499d11f9ab.out](lib/src/modules/dotnet/tests/testdata/0224ad9739f5fa64a2a63e23ef6a0e3152020fc7964243fc845cad499d11f9ab.out)
- [lib/src/modules/dotnet/tests/testdata/0885cff80dd6e14559c6429a89d724d9f5553a34e0716a660376728b8987c61b.out](lib/src/modules/dotnet/tests/testdata/0885cff80dd6e14559c6429a89d724d9f5553a34e0716a660376728b8987c61b.out)
- [lib/src/modules/dotnet/tests/testdata/4a8e3e00ce7fd88da587fbb187e07985a2f69fe1b94f3a83cfbba4e4104c2b26.out](lib/src/modules/dotnet/tests/testdata/4a8e3e00ce7fd88da587fbb187e07985a2f69fe1b94f3a83cfbba4e4104c2b26.out)
- [lib/src/modules/dotnet/tests/testdata/605ebe5b5f4b94e1a73e0ad1162bd542e5cb948d1a4ea5a575a14d6b9d6ee849.out](lib/src/modules/dotnet/tests/testdata/605ebe5b5f4b94e1a73e0ad1162bd542e5cb948d1a4ea5a575a14d6b9d6ee849.out)
- [lib/src/modules/dotnet/tests/testdata/6d72a599724c4ff367b2c00b48030a62d286de5493c25c000a00f5fbc6e7b746.out](lib/src/modules/dotnet/tests/testdata/6d72a599724c4ff367b2c00b48030a62d286de5493c25c000a00f5fbc6e7b746.out)
- [lib/src/modules/dotnet/tests/testdata/86a1e48cfc843eabfe1b468ef9358c1068950f849c612ab808225b359db0bb8c.out](lib/src/modules/dotnet/tests/testdata/86a1e48cfc843eabfe1b468ef9358c1068950f849c612ab808225b359db0bb8c.out)
- [lib/src/modules/dotnet/tests/testdata/88d0d0692e675cd5fafb57db4f940e98d03e054ca2b88ef5a41f72b5787841b3.out](lib/src/modules/dotnet/tests/testdata/88d0d0692e675cd5fafb57db4f940e98d03e054ca2b88ef5a41f72b5787841b3.out)
- [lib/src/modules/dotnet/tests/testdata/984750efd1cb94e5ca7b366863af2092af954dad65df534bff603b9afcb49cd4.out](lib/src/modules/dotnet/tests/testdata/984750efd1cb94e5ca7b366863af2092af954dad65df534bff603b9afcb49cd4.out)
- [lib/src/modules/dotnet/tests/testdata/aa45a3468107612a58c6a348ec183961e411e056c31877cfb680f84e16c4fbb4.out](lib/src/modules/dotnet/tests/testdata/aa45a3468107612a58c6a348ec183961e411e056c31877cfb680f84e16c4fbb4.out)
- [lib/src/modules/dotnet/tests/testdata/efb93998279f5611e54d713b4de05a7ea44a67e95240b2a3b539fcc319aec0b6.in.zip](lib/src/modules/dotnet/tests/testdata/efb93998279f5611e54d713b4de05a7ea44a67e95240b2a3b539fcc319aec0b6.in.zip)
- [lib/src/modules/dotnet/tests/testdata/efb93998279f5611e54d713b4de05a7ea44a67e95240b2a3b539fcc319aec0b6.out](lib/src/modules/dotnet/tests/testdata/efb93998279f5611e54d713b4de05a7ea44a67e95240b2a3b539fcc319aec0b6.out)
- [lib/src/modules/protos/dotnet.proto](lib/src/modules/protos/dotnet.proto)
- [lib/src/modules/protos/elf.proto](lib/src/modules/protos/elf.proto)
- [lib/src/modules/protos/macho.proto](lib/src/modules/protos/macho.proto)
- [lib/src/modules/protos/pe.proto](lib/src/modules/protos/pe.proto)
- [lib/src/modules/protos/test_proto2.proto](lib/src/modules/protos/test_proto2.proto)
- [lib/src/modules/protos/test_proto3.proto](lib/src/modules/protos/test_proto3.proto)
- [lib/src/modules/protos/yara.proto](lib/src/modules/protos/yara.proto)
- [lib/src/modules/test_proto2/tests/mod.rs](lib/src/modules/test_proto2/tests/mod.rs)
- [lib/src/types/structure.rs](lib/src/types/structure.rs)
- [lib/src/variables.rs](lib/src/variables.rs)
- [proto-json/Cargo.toml](proto-json/Cargo.toml)
- [proto-json/build.rs](proto-json/build.rs)
- [proto-json/src/lib.rs](proto-json/src/lib.rs)
- [proto-json/src/tests/test.proto](proto-json/src/tests/test.proto)
- [proto-json/src/tests/testdata/1.in](proto-json/src/tests/testdata/1.in)
- [proto-json/src/tests/testdata/1.out](proto-json/src/tests/testdata/1.out)
- [proto-json/src/yara.proto](proto-json/src/yara.proto)
- [proto-yaml/Cargo.toml](proto-yaml/Cargo.toml)
- [proto-yaml/build.rs](proto-yaml/build.rs)
- [proto-yaml/src/lib.rs](proto-yaml/src/lib.rs)
- [proto-yaml/src/tests/testdata/1.in](proto-yaml/src/tests/testdata/1.in)
- [proto-yaml/src/tests/testdata/1.out](proto-yaml/src/tests/testdata/1.out)
- [proto-yaml/src/yara.proto](proto-yaml/src/yara.proto)
- [proto/Cargo.toml](proto/Cargo.toml)
- [proto/src/lib.rs](proto/src/lib.rs)
- [proto/src/yara.proto](proto/src/yara.proto)

</details>



YARA-X uses Protocol Buffers as the foundation for data serialization across all modules. This system enables structured data exchange between the core engine and external interfaces, with specialized serialization to human-readable formats like YAML and JSON. The serialization infrastructure supports custom formatting options, field validation, and automatic code generation.

For information about the core module system that generates this data, see [Module System](#3). For details about specific output formats in user interfaces, see [User Interfaces](#4).

## Protocol Buffer Infrastructure

YARA-X employs Protocol Buffers as the primary serialization format for module outputs. Each YARA module defines its data structure using `.proto` files, which are compiled into Rust code during the build process.

```mermaid
graph TD
    A["yara.proto"] --> B["Custom Options Registry"]
    C["pe.proto"] --> D["PE Module Schema"]
    E["macho.proto"] --> F["Mach-O Module Schema"]
    G["elf.proto"] --> H["ELF Module Schema"]
    
    B --> I["protobuf-codegen"]
    D --> I
    F --> I
    H --> I
    
    I --> J["Generated Rust Code"]
    J --> K["Module Structures"]
    K --> L["Runtime Serialization"]
    
    L --> M["Binary Protobuf"]
    L --> N["YAML Output"]
    L --> O["JSON Output"]
```

Sources: [lib/src/modules/protos/yara.proto:1-205](), [lib/src/modules/protos/pe.proto:1-11](), [lib/src/modules/protos/macho.proto:1-10](), [lib/src/modules/protos/elf.proto:1-10]()

### Base Schema Definition

The foundation of the serialization system is the `yara.proto` file, which defines custom options that extend Protocol Buffer capabilities. These options are used by the YARA-X compiler to determine how fields are exposed to rules and how they are formatted in outputs.

| Option Type | Purpose | Example |
|-------------|---------|---------|
| `module_options` | Module metadata and build configuration | `name: "pe", root_message: "pe.PE"` [proto/src/yara.proto:10-14]() |
| `field_options` | Field-level customization and formatting | `fmt = "x"` for hex formatting [proto/src/yara.proto:16-104]() |
| `enum_options` | Enum behavior control | `inline = true` for flat enums [proto/src/yara.proto:174-177]() |
| `deprecation_notice` | Warnings for deprecated fields | `text: "use bar instead"` [proto/src/yara.proto:164-169]() |

Sources: [proto/src/yara.proto:1-205](), [lib/src/modules/protos/yara.proto:1-205]()

### Module Schema Examples

Each file format module defines its protobuf schema with YARA-specific annotations. For example, the PE module uses `field_options` to specify hexadecimal formatting for addresses and timestamp formatting for file dates.

```mermaid
graph LR
    A["Module Proto"] --> B["Field Definitions"]
    B --> C["Data Types"]
    B --> D["Custom Options"]
    
    C --> E["Basic Types<br/>(int32, string, bytes)"]
    C --> F["Complex Types<br/>(nested messages, arrays)"]
    
    D --> G["Formatting<br/>(hex, timestamp, flags)"]
    D --> H["Access Control<br/>(feature gates)"]
    D --> I["Validation<br/>(lowercase, ignore)"]
```

Sources: [lib/src/modules/protos/pe.proto:31-49](), [lib/src/modules/protos/macho.proto:162-176](), [lib/src/modules/protos/elf.proto:157-159]()

## Custom Field Options and Formatting

The serialization system supports extensive field customization through Protocol Buffer extensions. These options are handled by the `yara-x-proto` crate to extract formatting metadata at runtime.

### Format Specifiers

Field values can be automatically formatted based on their semantic meaning. The `FieldFormat` enum in the `yara-x-proto` crate represents these choices.

```mermaid
graph TD
    A["Field Value"] --> B{"Format Type"}
    
    B -->|"fmt = x"| C["Hexadecimal<br/>0x1234"]
    B -->|"fmt = t"| D["Timestamp<br/>999999999 # 2001-09-09"]
    B -->|"fmt = flags:EnumName"| E["Flag Bits<br/>0x06 # FOO | BAR"]
    B -->|"default"| F["Decimal<br/>123"]
```

| Format | YAML Output Behavior | Use Case |
|--------|----------------------|----------|
| `x` | Serializes as hexadecimal number [proto-yaml/src/lib.rs:25-26]() | Memory addresses, magic numbers |
| `t` | Serializes as decimal with human-friendly comment [proto-yaml/src/lib.rs:28-30]() | File timestamps |
| `flag:ENUM` | Serializes as hex with symbolic flag names in comments [proto-yaml/src/lib.rs:32-35]() | Bit flags (e.g., PE characteristics) |

Sources: [proto-yaml/src/lib.rs:1-64](), [proto-yaml/src/lib.rs:138-175]()

### Access Control Lists (ACL)

Fields can be conditionally accessible based on compiler features. This is defined in `yara.proto` and implemented in the `Struct` type which handles symbol lookup during compilation.

```mermaid
graph TD
    A["Field Access Request"] --> B["Check ACL Entries"]
    B --> C{"Feature Enabled?"}
    
    C -->|"accept_if: foo"| D["Feature 'foo' Required"]
    C -->|"reject_if: bar"| E["Feature 'bar' Forbidden"]
    
    D --> F{"Condition Met?"}
    E --> F
    
    F -->|"Yes"| G["Allow Access"]
    F -->|"No"| H["Compilation Error<br/>with Custom Message"]
```

Sources: [lib/src/modules/protos/yara.proto:40-84](), [lib/src/types/structure.rs:25-74](), [lib/src/types/structure.rs:143-154]()

## YAML and JSON Serialization

YARA-X provides specialized crates (`proto-yaml` and `proto-json`) to convert Protocol Buffer messages to human-readable formats, primarily for the `yr dump` command.

### YAML Serialization Architecture

The `proto-yaml` crate uses the `protobuf` crate's reflection capabilities to traverse messages and apply custom YARA formatting.

```mermaid
graph LR
    A["Protobuf Message"] --> B["proto_yaml::Serializer"]
    B --> C["ReflectFieldRef"]
    C --> D["get_field_format()"]
    D --> E["print_integer_value()"]
    E --> F["YAML Output"]
```

The YAML serializer provides:
- Colored output via the `yansi` crate [proto-yaml/src/lib.rs:76-78]().
- Automatic indentation management [proto-yaml/src/lib.rs:101-105]().
- Inline comments for timestamps and bit flags [proto-yaml/src/lib.rs:160-168]().

Sources: [proto-yaml/src/lib.rs:96-135](), [proto-yaml/src/lib.rs:138-175]()

### JSON Serialization Architecture

The `proto-json` crate serializes protobuf messages to JSON, handling binary data and special types that standard JSON does not support natively.

```mermaid
graph LR
    A["Protobuf Message"] --> B["proto_json::Serializer"]
    B --> C["Type-Safe Conversion"]
    C --> D["Special Handling"]
    D --> E["JSON Output"]
    
    F["Binary Data"] --> G["Base64 Encoding"]
    H["Timestamps"] --> I["Structured Objects"]
```

JSON serialization specifics:
- `bytes` fields are encoded as Base64 objects: `{"encoding": "base64", "value": "..."}` [proto-json/src/tests/testdata/1.out:4]().
- `timestamp` fields include an encoding hint [proto-json/src/tests/testdata/1.out:28]().

Sources: [proto-json/src/tests/testdata/1.in:1-32](), [proto-json/src/tests/testdata/1.out:1-31]()

## Build System Integration

The build process for YARA-X modules relies on `protobuf-codegen` to transform `.proto` definitions into Rust code. This is managed by `build.rs` in the `lib` and `proto` crates.

### Code Generation Pipeline

```mermaid
graph TD
    A["Proto Files"] --> B["protobuf-codegen"]
    A --> C["protobuf-parse"]
    
    B --> D["Generated Rust Structs"]
    C --> E["Module Metadata"]
    
    D --> I["Runtime Protobuf Support"]
    E --> J["Conditional Compilation"]
```

The generated code includes support for `yara.module_options` which tells the scanner which message is the root of the module [lib/src/modules/protos/pe.proto:7-11]().

Sources: [lib/src/modules/protos/test_proto2.proto:22-40](), [proto-yaml/src/lib.rs:83]()

## Summary of Child Pages

For more technical depth, see the following sub-pages:
- [Protocol Buffers](#5.1) — Detailed look at the `proto` crate, custom options implementation, and the `FieldFormat` logic.
- [Serialization Formats](#5.2) — Implementation details of the `proto-json` and `proto-yaml` crates, including colorization and escaping logic.

Sources: [lib/src/types/structure.rs:94-108](), [proto-yaml/src/lib.rs:1-37]()

---

# Page: Protocol Buffers

# Protocol Buffers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/src/modules/protos/console.proto](lib/src/modules/protos/console.proto)
- [lib/src/modules/protos/dotnet.proto](lib/src/modules/protos/dotnet.proto)
- [lib/src/modules/protos/elf.proto](lib/src/modules/protos/elf.proto)
- [lib/src/modules/protos/hash.proto](lib/src/modules/protos/hash.proto)
- [lib/src/modules/protos/lnk.proto](lib/src/modules/protos/lnk.proto)
- [lib/src/modules/protos/macho.proto](lib/src/modules/protos/macho.proto)
- [lib/src/modules/protos/math.proto](lib/src/modules/protos/math.proto)
- [lib/src/modules/protos/pe.proto](lib/src/modules/protos/pe.proto)
- [lib/src/modules/protos/string.proto](lib/src/modules/protos/string.proto)
- [lib/src/modules/protos/test_proto2.proto](lib/src/modules/protos/test_proto2.proto)
- [lib/src/modules/protos/test_proto3.proto](lib/src/modules/protos/test_proto3.proto)
- [lib/src/modules/protos/vt/analysis.proto](lib/src/modules/protos/vt/analysis.proto)
- [lib/src/modules/protos/vt/filetypes.proto](lib/src/modules/protos/vt/filetypes.proto)
- [lib/src/modules/protos/vt/gti_score.proto](lib/src/modules/protos/vt/gti_score.proto)
- [lib/src/modules/protos/vt/hunting_gti_score.proto](lib/src/modules/protos/vt/hunting_gti_score.proto)
- [lib/src/modules/protos/vt/sandbox.proto](lib/src/modules/protos/vt/sandbox.proto)
- [lib/src/modules/protos/vt/sigma.proto](lib/src/modules/protos/vt/sigma.proto)
- [lib/src/modules/protos/vt/submitter.proto](lib/src/modules/protos/vt/submitter.proto)
- [lib/src/modules/protos/vt/titan.proto](lib/src/modules/protos/vt/titan.proto)
- [lib/src/modules/protos/vt/tools/net_analysis.proto](lib/src/modules/protos/vt/tools/net_analysis.proto)
- [lib/src/modules/protos/vt/vtnet.proto](lib/src/modules/protos/vt/vtnet.proto)
- [lib/src/modules/protos/yara.proto](lib/src/modules/protos/yara.proto)
- [lib/src/modules/test_proto2/tests/mod.rs](lib/src/modules/test_proto2/tests/mod.rs)
- [lib/src/types/structure.rs](lib/src/types/structure.rs)
- [lib/src/variables.rs](lib/src/variables.rs)
- [proto-json/src/yara.proto](proto-json/src/yara.proto)
- [proto-yaml/build.rs](proto-yaml/build.rs)
- [proto-yaml/src/yara.proto](proto-yaml/src/yara.proto)
- [proto/src/yara.proto](proto/src/yara.proto)

</details>



Protocol Buffers serve as the foundation for defining module data structures in YARA-X. They enable type-safe serialization of module outputs and provide a declarative way to define the structure of data that modules expose to YARA rules. The system extends standard Protocol Buffer functionality with custom options specific to YARA's needs.

## Build-Time Code Generation

YARA-X uses Protocol Buffers with extensive build-time code generation to create both Rust types and module registration code. The build system automatically discovers protobuf files and generates the necessary bindings.

```mermaid
flowchart TD
    A["Proto Files"] --> B["build.rs"]
    B --> C["protobuf_codegen::Codegen"]
    B --> D["protobuf_parse::Parser"]
    C --> E["Generated Rust Types"]
    D --> F["File Descriptors"]
    F --> G["generate_module_files()"]
    G --> H["modules.rs"]
    G --> I["add_modules.rs"]
    
    J["lib/src/modules/protos/*.proto"] --> A
    K["YRX_EXTRA_PROTOS env var"] --> A
    
    E --> L["Runtime Structures"]
    H --> M["Module Imports"]
    I --> N["Module Registry"]
```

**Build-Time Protocol Buffer Processing Flow**

The build process involves several key components working together to transform protobuf definitions into usable Rust code. The `build.rs` script orchestrates the discovery of `.proto` files in the `lib/src/modules/protos` directory and handles any additional protos specified via the `YRX_EXTRA_PROTOS` environment variable.

Sources: [lib/build.rs:144-256]()

### Code Generation Pipeline

The `build.rs` script orchestrates the entire code generation process using two main tools:

- **`protobuf_codegen::Codegen`**: Generates the actual Rust structs and implementation files that represent the protobuf messages in code.
- **`protobuf_parse::Parser`**: Parses the protobuf files to extract metadata, such as custom YARA options, used to generate module registration logic.

```mermaid
graph LR
    A["Proto Discovery"] --> B["protobuf_codegen"]
    A --> C["protobuf_parse"]
    B --> D["Type Generation"]
    C --> E["Module Detection"]
    E --> F["modules.rs Generation"]
    E --> G["add_modules.rs Generation"]
    
    H["lib/src/modules/protos/"] --> A
    I["YRX_EXTRA_PROTOS"] --> A
```

**Code Generation Components**

Sources: [lib/build.rs:149-227]()

### Module File Generation

The build system generates two critical files for module registration:

- **`modules.rs`**: Contains conditional module imports based on cargo features.
- **`add_modules.rs`**: Registers modules with the runtime system.

Each generated entry follows this pattern:

```rust
// modules.rs
#[cfg(feature = "pe-module")]
mod pe;

// add_modules.rs
#[cfg(feature = "pe-module")]
add_module!(modules, "pe", pe, "pe.PE", Some("pe"), Some(pe::__main__ as MainFn));
```

Sources: [lib/build.rs:47-142]()

## YARA-Specific Protocol Buffer Extensions

YARA-X extends standard Protocol Buffers with custom options that control how protobuf definitions are converted to YARA module structures. These extensions are defined in the core `yara.proto` file.

```mermaid
graph TB
    A["yara.proto"] --> B["ModuleOptions"]
    A --> C["FieldOptions"]
    A --> D["MessageOptions"]
    A --> E["EnumOptions"]
    A --> F["EnumValueOptions"]
    
    B --> G["Module Name"]
    B --> H["Root Message"]
    B --> I["Cargo Feature"]
    
    C --> K["Field Name Override"]
    C --> L["Access Control (ACL)"]
    C --> M["Format Hints (fmt)"]
    C --> N["Deprecation Notice"]
    C --> R["Lowercase Flag"]
    C --> S["Ignore Flag"]
    
    E --> O["Enum Name Override"]
    E --> P["Inline Flag"]
    
    F --> Q["Extended Value Range"]
```

**YARA Protocol Buffer Extension System**

Sources: [proto/src/yara.proto:10-204](), [lib/src/modules/protos/yara.proto:10-202]()

### Module Options

The `yara.module_options` extension defines core module metadata used by the compiler to link a protobuf message to a YARA module identifier.

| Option | Purpose | Required |
|--------|---------|----------|
| `name` | Module name used in `import` statements (e.g., `import "pe"`) | Yes |
| `root_message` | The fully qualified name of the protobuf message that defines the module's top-level structure | Yes |
| `cargo_feature` | The feature flag in `Cargo.toml` that controls if this module is compiled | No |

Example from `pe.proto`:
```protobuf
option (yara.module_options) = {
  name : "pe"
  root_message: "pe.PE"
  cargo_feature: "pe-module"
};
```

Sources: [lib/src/modules/protos/pe.proto:7-11](), [proto/src/yara.proto:10-14]()

### Field Options

The `yara.field_options` extension provides fine-grained control over how individual fields are exposed to YARA rules:

- **`name`**: Overrides the field name in YARA. Useful for avoiding reserved keywords (e.g., renaming `metadata` to `meta`). [proto/src/yara.proto:17-29]()
- **`ignore`**: If true, the field is not exposed to YARA rules. [proto/src/yara.proto:31-37]()
- **`acl`**: A list of `AclEntry` structures defining feature-based access restrictions. If a feature is missing or rejected, the compiler emits a custom error. [proto/src/yara.proto:39-84]()
- **`lowercase`**: For string fields, indicates the value is always lowercase. [proto/src/yara.proto:86-92]()
- **`fmt`**: Specifies how the field should be formatted when converted to a string (e.g., "x" for hex, "t" for timestamp, or "flags:Name" for bitmask flags). [proto/src/yara.proto:94-98]()
- **`deprecation_notice`**: Defines a warning message and optional replacement to show when a rule uses the field. [proto/src/yara.proto:100-104]()

Sources: [lib/src/modules/protos/yara.proto:16-105]()

### Enum and Message Extensions

- **`yara.enum_options`**: Allows overriding the enum name or setting `inline: true` to flatten the enum values into the parent scope. [proto/src/yara.proto:174-177]()
- **`yara.enum_value`**: Allows mapping enum items to specific `i64` or `f64` values that might exceed standard protobuf enum limits. [proto/src/yara.proto:179-184]()
- **`yara.message_options`**: Allows overriding the name of a message type in the YARA symbol table. [proto/src/yara.proto:170-172]()

Sources: [lib/src/modules/protos/yara.proto:171-202]()

## Runtime Protobuf Integration

At runtime, the YARA-X engine converts protobuf data into internal `Struct` and `TypeValue` objects. This allows the WASM-based scanner to access module data efficiently.

```mermaid
flowchart TD
    A["MessageDescriptor (Reflection)"] --> B["Struct::from_proto_descriptor_and_msg()"]
    C["MessageDyn (Instance)"] --> B
    B --> D["Iterate Fields"]
    D --> E["Extract YARA Options"]
    E --> F["Check ACLs/Deprecation"]
    D --> G["Convert Type"]
    G --> H["TypeValue::Integer/Float/String/etc"]
    H --> I["Insert into IndexMap<String, StructField>"]
    I --> J["Final Struct"]
```

**Runtime Protobuf to Struct Conversion**

Sources: [lib/src/types/structure.rs:284-449]()

### Type Mapping System

The conversion process maps protobuf types to YARA's internal `TypeValue`:

| Protobuf Runtime Type | YARA TypeValue |
|-----------------------|----------------|
| `I32`, `I64`, `U32`, `U64` | `TypeValue::Integer` |
| `F32`, `F64` | `TypeValue::Float` |
| `Bool` | `TypeValue::Bool` |
| `String`, `Vec<u8>` | `TypeValue::String` |
| `Enum` | `TypeValue::Integer` |
| `Message` | `TypeValue::Struct` |
| `Repeated` | `TypeValue::Array` |
| `Map` | `TypeValue::Map` |

Sources: [lib/src/types/structure.rs:757-869]()

### Proto2 vs Proto3 Handling

The system behavior varies slightly based on the protobuf syntax version:

- **Proto2**: Fields are treated as `optional` or `required`. If an optional field is not set in the module's output, it is treated as `undefined` in YARA. [lib/src/modules/protos/test_proto2.proto:50-54]()
- **Proto3**: Fields always have default values (e.g., 0 for integers, empty string for strings). These fields are never `undefined` to YARA unless explicitly handled. [lib/src/modules/protos/test_proto2.proto:56-62]()

Sources: [lib/src/types/structure.rs:740-756]()

### Access Control Lists (ACL)

ACLs are enforced during the compilation phase. When a rule accesses a field, the compiler checks the `AclEntry` associated with that `StructField`.

```rust
pub(crate) struct AclEntry {
    pub error_title: String,
    pub error_label: String,
    pub accept_if: Vec<String>,
    pub reject_if: Vec<String>,
}
```

If the required features (set via `Compiler::enable_feature`) do not match the ACL, the compiler produces an error using the `error_title` and `error_label` defined in the `.proto` file.

Sources: [lib/src/types/structure.rs:69-74](), [lib/src/modules/protos/yara.proto:40-84]()

## Data Structure Implementation

The `Struct` and `StructField` types are the primary containers for module data during rule evaluation.

- **`Struct`**: Uses an `IndexMap<String, StructField>` to maintain field order based on protobuf tag numbers. [lib/src/types/structure.rs:125-141]()
- **`StructField`**: Contains the `TypeValue`, the field's tag number, ACLs, and any deprecation notices. [lib/src/types/structure.rs:95-108]()

Sources: [lib/src/types/structure.rs:93-141]()

---

# Page: Serialization Formats

# Serialization Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/commands/dump.rs](cli/src/commands/dump.rs)
- [lib/src/modules/dotnet/tests/testdata/0224ad9739f5fa64a2a63e23ef6a0e3152020fc7964243fc845cad499d11f9ab.out](lib/src/modules/dotnet/tests/testdata/0224ad9739f5fa64a2a63e23ef6a0e3152020fc7964243fc845cad499d11f9ab.out)
- [lib/src/modules/dotnet/tests/testdata/0885cff80dd6e14559c6429a89d724d9f5553a34e0716a660376728b8987c61b.out](lib/src/modules/dotnet/tests/testdata/0885cff80dd6e14559c6429a89d724d9f5553a34e0716a660376728b8987c61b.out)
- [lib/src/modules/dotnet/tests/testdata/4a8e3e00ce7fd88da587fbb187e07985a2f69fe1b94f3a83cfbba4e4104c2b26.out](lib/src/modules/dotnet/tests/testdata/4a8e3e00ce7fd88da587fbb187e07985a2f69fe1b94f3a83cfbba4e4104c2b26.out)
- [lib/src/modules/dotnet/tests/testdata/605ebe5b5f4b94e1a73e0ad1162bd542e5cb948d1a4ea5a575a14d6b9d6ee849.out](lib/src/modules/dotnet/tests/testdata/605ebe5b5f4b94e1a73e0ad1162bd542e5cb948d1a4ea5a575a14d6b9d6ee849.out)
- [lib/src/modules/dotnet/tests/testdata/6d72a599724c4ff367b2c00b48030a62d286de5493c25c000a00f5fbc6e7b746.out](lib/src/modules/dotnet/tests/testdata/6d72a599724c4ff367b2c00b48030a62d286de5493c25c000a00f5fbc6e7b746.out)
- [lib/src/modules/dotnet/tests/testdata/86a1e48cfc843eabfe1b468ef9358c1068950f849c612ab808225b359db0bb8c.out](lib/src/modules/dotnet/tests/testdata/86a1e48cfc843eabfe1b468ef9358c1068950f849c612ab808225b359db0bb8c.out)
- [lib/src/modules/dotnet/tests/testdata/88d0d0692e675cd5fafb57db4f940e98d03e054ca2b88ef5a41f72b5787841b3.out](lib/src/modules/dotnet/tests/testdata/88d0d0692e675cd5fafb57db4f940e98d03e054ca2b88ef5a41f72b5787841b3.out)
- [lib/src/modules/dotnet/tests/testdata/984750efd1cb94e5ca7b366863af2092af954dad65df534bff603b9afcb49cd4.out](lib/src/modules/dotnet/tests/testdata/984750efd1cb94e5ca7b366863af2092af954dad65df534bff603b9afcb49cd4.out)
- [lib/src/modules/dotnet/tests/testdata/aa45a3468107612a58c6a348ec183961e411e056c31877cfb680f84e16c4fbb4.out](lib/src/modules/dotnet/tests/testdata/aa45a3468107612a58c6a348ec183961e411e056c31877cfb680f84e16c4fbb4.out)
- [lib/src/modules/dotnet/tests/testdata/efb93998279f5611e54d713b4de05a7ea44a67e95240b2a3b539fcc319aec0b6.in.zip](lib/src/modules/dotnet/tests/testdata/efb93998279f5611e54d713b4de05a7ea44a67e95240b2a3b539fcc319aec0b6.in.zip)
- [lib/src/modules/dotnet/tests/testdata/efb93998279f5611e54d713b4de05a7ea44a67e95240b2a3b539fcc319aec0b6.out](lib/src/modules/dotnet/tests/testdata/efb93998279f5611e54d713b4de05a7ea44a67e95240b2a3b539fcc319aec0b6.out)
- [proto-json/Cargo.toml](proto-json/Cargo.toml)
- [proto-json/build.rs](proto-json/build.rs)
- [proto-json/src/lib.rs](proto-json/src/lib.rs)
- [proto-json/src/tests/test.proto](proto-json/src/tests/test.proto)
- [proto-json/src/tests/testdata/1.in](proto-json/src/tests/testdata/1.in)
- [proto-json/src/tests/testdata/1.out](proto-json/src/tests/testdata/1.out)
- [proto-yaml/Cargo.toml](proto-yaml/Cargo.toml)
- [proto-yaml/src/lib.rs](proto-yaml/src/lib.rs)
- [proto-yaml/src/tests/testdata/1.in](proto-yaml/src/tests/testdata/1.in)
- [proto-yaml/src/tests/testdata/1.out](proto-yaml/src/tests/testdata/1.out)
- [proto/Cargo.toml](proto/Cargo.toml)
- [proto/src/lib.rs](proto/src/lib.rs)

</details>



This document describes the serialization formats used in YARA-X for converting Protocol Buffer (protobuf) messages to human-readable formats. YARA-X provides two primary serialization formats: JSON and YAML, each with specific features for representing complex data structures in a readable way. For information about Protocol Buffer definitions and code generation, see [Protocol Buffers](#5.1).

## Overview

YARA-X uses Protocol Buffers extensively for structured data representation, particularly in module outputs and rule storage. The serialization libraries provide consistent ways to convert these binary protobuf messages into human-readable formats with special handling for complex data types.

```mermaid
flowchart TD
    A["Protocol Buffer Message"] --> B["Serialization"]
    B --> C["JSON Format"]
    B --> D["YAML Format"]
    
    subgraph "Serialization Features"
        E["Special Type Handling"]
        F["Formatting Options"]
        G["Colorized Output"]
    end
    
    B --- E
    B --- F
    B --- G
```

Sources: [proto-yaml/src/lib.rs:1-64](), [proto-json/src/lib.rs:1-20]()

## Serialization Libraries

YARA-X provides two dedicated libraries for serializing Protocol Buffer messages:

| Library | Crate Name | Primary Purpose |
|---------|------------|-----------------|
| JSON Serializer | `yara-x-proto-json` | Converts protobuf messages to JSON format |
| YAML Serializer | `yara-x-proto-yaml` | Converts protobuf messages to YAML format |

Both libraries share similar architecture but produce different output formats optimized for different use cases. The CLI `dump` command utilizes both to display module data [cli/src/commands/dump.rs:150-165]().

```mermaid
classDiagram
    class "Serializer" {
        +indent: u16
        +output: Write
        +colors: Colors
        +new(w: Write)
        +with_colors(yes: bool)
        +serialize(msg: MessageDyn)
    }
    
    class "Colors" {
        +string: Style
        +field_name: Style
        +repeated_name: Style (YAML only)
        +comment: Style (YAML only)
    }
    
    class "FieldFormat" {
        +None
        +Hex
        +Timestamp
        +Flags(EnumDescriptor)
    }
    
    "Serializer" --> "Colors" : uses
    "Serializer" --> "FieldFormat" : applies
```

Sources: [proto-yaml/src/lib.rs:88-105](), [proto-json/src/lib.rs:44-85](), [proto/src/lib.rs:9-33]()

## JSON Serialization

The JSON serializer (`yara-x-proto-json`) converts Protocol Buffer messages to JSON format with special handling for non-JSON-native types [proto-json/src/lib.rs:1-20]().

### Features

- Handles binary data by encoding as base64 with metadata [proto-json/src/lib.rs:8-19]().
- Supports timestamps with special encoding [proto-json/src/lib.rs:93-98]().
- Provides optional colorized output for terminal display [proto-json/src/lib.rs:69-79]().
- Maintains consistent ordering of map entries [proto-json/src/lib.rs:176-186]().

### Special Type Handling

The JSON serializer handles special types that don't map directly to JSON:

| Protocol Buffer Type | JSON Representation | Example |
|----------------------|---------------------|---------|
| `bytes` | Object with encoding and value | `{"encoding": "base64", "value": "yv4="}` |
| `timestamp` | Object with encoding and value | `{"encoding": "timestamp", "value": 0}` |
| `enum` | String with enum name | `"Foo"` |

```mermaid
flowchart LR
    A["Protocol Buffer Message"] --> B["Serializer"]
    B --> C["JSON Output"]
    
    subgraph "Type Conversions"
        D["bytes → base64 object"]
        E["timestamp → timestamp object"]
        F["enum → string"]
        G["message → nested object"]
    end
    
    B --- D
    B --- E
    B --- F
    B --- G
```

Sources: [proto-json/src/lib.rs:221-261](), [proto-json/src/tests/testdata/1.out:1-31]()

## YAML Serialization

The YAML serializer (`yara-x-proto-yaml`) converts Protocol Buffer messages to YAML format with enhanced readability features, including comments for human interpretation [proto-yaml/src/lib.rs:96-100]().

### Features

- Adds helpful comments for timestamps and flag values [proto-yaml/src/lib.rs:144-168]().
- Formats integers according to field options (hex, decimal) [proto-yaml/src/lib.rs:157-159]().
- Provides optional colorized output for terminal display [proto-yaml/src/lib.rs:113-129]().
- Maintains consistent ordering of map entries [proto-yaml/src/lib.rs:382-430]().

### Field Formatting Options

YARA-X supports custom formatting options for fields through Protocol Buffer extensions defined in `yara.proto` [proto-yaml/src/lib.rs:16-19]().

| Format Option | Description | Example in `.proto` file |
|---------------|-------------|--------------------------|
| `x` | Format as hexadecimal | `optional int32 field = 1 [(yara.field_options).fmt = "x"];` |
| `t` | Format as timestamp with comment | `optional int64 time = 2 [(yara.field_options).fmt = "t"];` |
| `flags:ENUM` | Format as flags with comment | `optional int32 flags = 3 [(yara.field_options).fmt = "flags:FlagEnum"];` |

```mermaid
flowchart TD
    A["Protocol Buffer Message"] --> B["Serializer"]
    B --> C["YAML Output"]
    
    D["FieldDescriptor"] --> E["get_field_format()"]
    E --> F["FieldFormat"]
    F --> B
    
    subgraph "Format Types"
        G["None (default)"]
        H["Hex (0x...)"]
        I["Timestamp (value + comment)"]
        J["Flags (value + flag names)"]
    end
    
    F --- G
    F --- H
    F --- I
    F --- J
```

Sources: [proto-yaml/src/lib.rs:137-175](), [proto/src/lib.rs:35-94](), [proto-yaml/src/lib.rs:21-35]()

### Example Output

For a Protocol Buffer message with various field types and formatting options:

```yaml
some_field: 0x8b1
some_timestamp: 999999999  # 2001-09-09 01:46:39 UTC
some_flag: 0x06  # BAR | BAZ
```

Sources: [proto-yaml/src/lib.rs:59-63](), [proto-yaml/src/tests/testdata/1.out:1-21]()

## Usage and the `dump` Command

The CLI `dump` command provides a primary interface for these serializers, allowing users to inspect module data in either JSON or YAML [cli/src/commands/dump.rs:27-31]().

1. The user executes `yr dump <FILE> -o json` or `-o yaml` [cli/src/commands/dump.rs:58-62]().
2. The command invokes YARA modules on the file [cli/src/commands/dump.rs:94]().
3. The resulting `module_output` (a protobuf message) is passed to the selected serializer [cli/src/commands/dump.rs:150-165]().

```mermaid
sequenceDiagram
    participant CLI as "yr dump"
    participant Serializer as "Serializer (JSON/YAML)"
    participant ProtobufMsg as "Module Output (Protobuf)"
    participant Writer as "Stdout"
    
    CLI->>Serializer: new(stdout())
    CLI->>Serializer: with_colors(use_color)
    CLI->>Serializer: serialize(module_output)
    Serializer->>ProtobufMsg: descriptor_dyn()
    
    loop For each field
        Serializer->>ProtobufMsg: get_reflect(field)
        Serializer->>Serializer: write_value(field, value)
        Serializer->>Writer: write formatted output
    end
```

Sources: [cli/src/commands/dump.rs:150-165](), [proto-yaml/src/lib.rs:106-135](), [proto-json/src/lib.rs:59-84]()

## Implementation Details

### Common Architecture

Both serializers share a similar architecture:

1. A `Serializer<W: Write>` struct that wraps an output writer [proto-yaml/src/lib.rs:101-105]().
2. A `Colors` struct for terminal colorization [proto-yaml/src/lib.rs:88-94]().
3. Use of `get_field_format` to retrieve custom YARA field options [proto-yaml/src/lib.rs:78](), [proto-json/src/lib.rs:34]().
4. Reflection-based traversal of message fields [proto-json/src/lib.rs:129-140]().

### Map Entry Ordering

Both serializers ensure consistent ordering of map entries by sorting them by key. This is achieved by wrapping key-value pairs in a `KV` struct that implements the `Ord` trait [proto-json/src/lib.rs:182-186]().

```mermaid
flowchart TD
    A["Map in Protobuf"] --> B["Extract Key-Value Pairs"]
    B --> C["Wrap in KV struct"]
    C --> D["Sort using .sorted()"]
    D --> E["Write Sorted Entries"]
    
    subgraph "KV struct [proto-json/src/lib.rs:308]"
        F["key: ReflectValueRef"]
        G["value: ReflectValueRef"]
        H["impl Ord for KV"]
    end
```

Sources: [proto-yaml/src/lib.rs:382-430](), [proto-json/src/lib.rs:272-320]()

### Field Format Detection

The serializers use the `get_field_format` function from the `yara-x-proto` crate to determine how to format field values based on the options specified in the Protocol Buffer definition.

Sources: [proto/src/lib.rs:35-94]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/code_health.yaml](.github/workflows/code_health.yaml)
- [.github/workflows/coverage.yaml](.github/workflows/coverage.yaml)
- [.github/workflows/golang.yaml](.github/workflows/golang.yaml)
- [.github/workflows/pr_title.yaml](.github/workflows/pr_title.yaml)
- [.github/workflows/publish_vscode_extension.yaml](.github/workflows/publish_vscode_extension.yaml)
- [.github/workflows/python.yaml](.github/workflows/python.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/site.yaml](.github/workflows/site.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/wasm.yaml](.github/workflows/wasm.yaml)
- [.gitignore](.gitignore)
- [lib/src/compiler/atoms/mod.rs](lib/src/compiler/atoms/mod.rs)
- [lib/src/compiler/atoms/quality.rs](lib/src/compiler/atoms/quality.rs)
- [lib/src/re/fast/fastvm.rs](lib/src/re/fast/fastvm.rs)
- [lib/src/re/fast/instr.rs](lib/src/re/fast/instr.rs)
- [lib/src/re/thompson/compiler.rs](lib/src/re/thompson/compiler.rs)
- [lib/src/re/thompson/instr.rs](lib/src/re/thompson/instr.rs)
- [lib/src/re/thompson/pikevm.rs](lib/src/re/thompson/pikevm.rs)
- [lib/src/re/thompson/tests.rs](lib/src/re/thompson/tests.rs)
- [lib/src/tests/mod.rs](lib/src/tests/mod.rs)
- [lib/src/tests/testdata/jumps.bin](lib/src/tests/testdata/jumps.bin)
- [py/pyproject.toml](py/pyproject.toml)

</details>



This page documents the development infrastructure, build system, testing framework, and CI/CD processes for YARA-X. It covers how to set up a development environment, understand the testing approach, and work with the continuous integration pipelines. For information about the core architecture, see [Architecture](#1.1), and for details about the workspace structure, see [Workspace and Crates](#1.2).

## Build System Overview

YARA-X uses Cargo, Rust's package manager and build system, to manage dependencies, compile the codebase, and run tests. The project is organized as a Cargo workspace with multiple crates, each serving a specific purpose in the overall architecture.

Title: Development Infrastructure Overview
```mermaid
flowchart TD
    subgraph "Development Environment"
        A["Cargo Workspace"]
        B["Build System"]
        C["Testing Framework"]
        D["CI/CD Pipelines"]
    end

    A --> B
    A --> C
    A --> D

    subgraph "Build Components"
        E["Cargo.toml"]
        F["build.rs"]
        G["Feature Flags"]
        H["Dependencies"]
    end

    B --> E
    B --> F
    B --> G
    B --> H

    subgraph "Testing Components"
        I["Unit Tests"]
        J["Integration Tests"]
        K["Test Macros"]
        L["Test Data"]
    end

    C --> I
    C --> J
    C --> K
    C --> L

    subgraph "CI/CD Components"
        M["GitHub Actions"]
        N["Multi-Platform Testing"]
        O["Release Automation"]
        P["Code Health Checks"]
    end

    D --> M
    D --> N
    D --> O
    D --> P
```

Sources:
- [.github/workflows/tests.yaml:1-146]()
- [.github/workflows/release.yaml:1-270]()
- [.github/workflows/code_health.yaml:1-24]()

## Development Environment Setup

To set up a development environment for YARA-X, you'll need:

1.  **Rust Toolchain**: YARA-X requires Rust 1.85.1 or newer (MSRV) [.github/workflows/tests.yaml:32-32]().
2.  **Dependencies**: Some modules require additional system dependencies:
    *   `libmagic-dev` for the magic module [.github/workflows/tests.yaml:162-162]().
    *   `protobuf-compiler` for Protocol Buffer code generation [.github/workflows/tests.yaml:169-169]().
    *   For cross-compilation: appropriate toolchains (e.g., `gcc-multilib` for 32-bit builds) [.github/workflows/tests.yaml:162-162]().

### System Dependencies

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y libmagic-dev gcc-multilib protobuf-compiler

# For Protocol Buffer code generation
cargo install protobuf-codegen
```

Sources:
- [.github/workflows/tests.yaml:116-126]()
- [.github/workflows/tests.yaml:162-170]()

## Testing Framework

YARA-X has a comprehensive testing framework that includes unit tests, integration tests, and end-to-end tests. For detailed information on testing macros and data management, see [Testing Framework](#6.2).

### Test Organization

The testing framework is organized into several components:

1.  **Unit Tests**: Tests for individual functions and methods.
2.  **Integration Tests**: Tests that verify the interaction between components.
3.  **End-to-End Tests**: Tests that verify the entire system from rule compilation to scanning [lib/src/tests/mod.rs:1-1]().

Title: Test Infrastructure Mapping
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Condition["Condition Evaluation"]
        Pattern["Pattern Matching"]
        Rules["Rule Matching"]
        Fuzz["Fuzz Testing"]
    end

    subgraph "Code Entity Space"
        TC["test_condition! macro"]
        PM["pattern_match! macro"]
        TR["test_rule! macro"]
        JD["testdata/jumps.bin"]
    end

    Condition -- "verified by" --> TC
    Pattern -- "verified by" --> PM
    Rules -- "verified by" --> TR
    JD -- "input for" --> Rules
```

Sources:
- [lib/src/tests/mod.rs:1-162]()
- [lib/src/tests/mod.rs:5-5]()

### Test Macros

YARA-X defines several test macros in `lib/src/tests/mod.rs` to simplify writing tests for rules and patterns:

| Macro | Purpose |
| :--- | :--- |
| `test_condition!` | Tests if a condition evaluates to the expected result [lib/src/tests/mod.rs:7-37]() |
| `condition_true!` | Tests if a condition evaluates to true [lib/src/tests/mod.rs:39-46]() |
| `condition_false!` | Tests if a condition evaluates to false [lib/src/tests/mod.rs:48-55]() |
| `test_rule!` | Tests if a rule matches as expected [lib/src/tests/mod.rs:57-95]() |
| `pattern_match!` | Tests if a pattern matches specific data [lib/src/tests/mod.rs:135-162]() |

Sources:
- [lib/src/tests/mod.rs:7-162]()

## Continuous Integration and Deployment

YARA-X uses GitHub Actions for continuous integration and deployment. For details on Cargo workspace configuration and multi-platform builds, see [Build System and CI/CD](#6.1).

Title: CI/CD Pipeline Flow
```mermaid
flowchart TD
    subgraph "Workflows (.github/workflows/)"
        CH["code_health.yaml"]
        TS["tests.yaml"]
        RL["release.yaml"]
        CV["coverage.yaml"]
    end

    subgraph "Code Entities / Actions"
        CL["cargo clippy"]
        RF["cargo fmt"]
        CT["cargo test"]
        CB["cargo build --bin yr"]
        CC["cargo cbuild"]
        LC["cargo llvm-cov"]
    end

    CH --> CL
    CH --> RF
    TS --> CT
    TS --> CB
    RL --> CC
    CV --> LC
```

Sources:
- [.github/workflows/tests.yaml:1-146]()
- [.github/workflows/release.yaml:1-270]()
- [.github/workflows/code_health.yaml:1-24]()
- [.github/workflows/coverage.yaml:1-45]()

### Test Matrix

The `tests.yaml` workflow runs on multiple platforms and Rust versions using a matrix strategy [.github/workflows/tests.yaml:13-27]():

*   **MSRV**: Minimum Supported Rust Version (1.91.0) [.github/workflows/tests.yaml:32-32]().
*   **Architectures**: x86_64 and i686 (32-bit) [.github/workflows/tests.yaml:69-100]().
*   **OS**: Ubuntu, macOS, Windows (MSVC and GNU) [.github/workflows/tests.yaml:40-89]().
*   **Features**: `no-default-features`, `protoc`, `pulley`, `magic-module` [.github/workflows/tests.yaml:108-133]().

### Release Lifecycle

The release workflow [.github/workflows/release.yaml]() is triggered on tag creation [.github/workflows/release.yaml:6-8](). It validates the version number against the crate version [.github/workflows/release.yaml:60-63]() and performs LTO builds for maximum performance [.github/workflows/release.yaml:68-68]().

## Regular Expression Engine Development

YARA-X includes two regular expression engines: a Thompson NFA-based engine (`PikeVM`) and a faster but more limited engine (`FastVM`).

### Thompson NFA Engine (PikeVM)

The `PikeVM` executes bytecode produced by the Thompson compiler [lib/src/re/thompson/pikevm.rs:10-14](). It supports features like look-around assertions and non-greedy repetitions.

*   **Compiler**: Converts HIR to VM instructions [lib/src/re/thompson/compiler.rs:89-142]().
*   **VM**: Manages active threads and epsilon closures [lib/src/re/thompson/pikevm.rs:15-27]().

Sources:
- [lib/src/re/thompson/compiler.rs:1-142]()
- [lib/src/re/thompson/pikevm.rs:1-40]()

### Fast Engine (FastVM)

The `FastVM` is a faster alternative that supports a subset of regular expressions [lib/src/re/fast/fastvm.rs:12-17](). It uses a `BitmapSet` to track matching positions [lib/src/re/fast/fastvm.rs:26-33]().

Sources:
- [lib/src/re/fast/fastvm.rs:20-48]()

## Atom Extraction

The compiler extracts "atoms" (short literals) from regular expressions to use with the Aho-Corasick algorithm [lib/src/re/thompson/compiler.rs:79-87](). The `lit_extractor` manages this process, limiting the number and length of extracted atoms to prevent performance degradation [lib/src/re/thompson/compiler.rs:147-167]().

Sources:
- [lib/src/re/thompson/compiler.rs:74-167]()
- [lib/src/compiler/atoms/mod.rs:1-10]()

## Language Bindings Development

### Python Bindings
The Python extension is tested across multiple versions (3.9 to 3.14) on Linux, macOS, and Windows [.github/workflows/python.yaml:17-18](). It uses `maturin` for development and testing [.github/workflows/python.yaml:35-35]().

### Go Bindings
Go bindings are tested against a matrix of Go versions (1.19 to 1.26.x) [.github/workflows/golang.yaml:17-17](). They depend on the C API (`yara-x-capi`), which is installed via `cargo-c` during CI [.github/workflows/golang.yaml:35-38]().

Sources:
- [.github/workflows/python.yaml:1-49]()
- [.github/workflows/golang.yaml:1-46]()

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/sync_version.py](.github/scripts/sync_version.py)
- [.github/workflows/code_health.yaml](.github/workflows/code_health.yaml)
- [.github/workflows/coverage.yaml](.github/workflows/coverage.yaml)
- [.github/workflows/golang.yaml](.github/workflows/golang.yaml)
- [.github/workflows/pr_title.yaml](.github/workflows/pr_title.yaml)
- [.github/workflows/publish_npm_package.yaml](.github/workflows/publish_npm_package.yaml)
- [.github/workflows/publish_vscode_extension.yaml](.github/workflows/publish_vscode_extension.yaml)
- [.github/workflows/python.yaml](.github/workflows/python.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/site.yaml](.github/workflows/site.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/wasm.yaml](.github/workflows/wasm.yaml)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [capi/Cargo.toml](capi/Cargo.toml)
- [cli/Cargo.toml](cli/Cargo.toml)
- [js-wasm/Cargo.toml](js-wasm/Cargo.toml)
- [js-wasm/package.json](js-wasm/package.json)
- [js-wasm/tests-js/end_to_end.test.js](js-wasm/tests-js/end_to_end.test.js)
- [js-wasm/tests-js/npm_package_import.test.js](js-wasm/tests-js/npm_package_import.test.js)
- [js-wasm/tests/wasm_api.rs](js-wasm/tests/wasm_api.rs)
- [js-wasm/tests/wasm_browser_api.rs](js-wasm/tests/wasm_browser_api.rs)
- [js-wasm/tests/wasm_modules.rs](js-wasm/tests/wasm_modules.rs)
- [lib/Cargo.toml](lib/Cargo.toml)
- [lib/build.rs](lib/build.rs)
- [lib/src/compiler/tests/testdata/errors/46.out](lib/src/compiler/tests/testdata/errors/46.out)
- [lib/src/compiler/tests/testdata/warnings/42.in](lib/src/compiler/tests/testdata/warnings/42.in)
- [lib/src/compiler/tests/testdata/warnings/42.out](lib/src/compiler/tests/testdata/warnings/42.out)
- [macros/Cargo.toml](macros/Cargo.toml)
- [py/Cargo.toml](py/Cargo.toml)
- [py/pyproject.toml](py/pyproject.toml)

</details>



This page provides a technical deep dive into the YARA-X build infrastructure, Cargo workspace configuration, and the automated CI/CD pipelines. YARA-X leverages a multi-crate workspace and GitHub Actions to maintain high code quality and automate multi-platform distribution.

## Workspace Configuration

YARA-X is organized as a Cargo workspace, allowing for shared dependencies and consistent versioning across its constituent components.

```mermaid
graph TD
    subgraph "Cargo Workspace"
        Root["Cargo.toml (Root)"]
        
        subgraph "Core Crates"
            Lib["yara-x (lib)"]
            Parser["yara-x-parser (parser)"]
            Macros["yara-x-macros (macros)"]
        end

        subgraph "Interface Crates"
            CLI["yara-x-cli (cli)"]
            CAPI["yara-x-capi (capi)"]
            Py["yara-x-py (py)"]
            JS["yara-x-js (js-wasm)"]
            LS["yara-x-ls (ls)"]
        end

        subgraph "Serialization & Formatting"
            Fmt["yara-x-fmt (fmt)"]
            Proto["yara-x-proto (proto)"]
            PJSON["yara-x-proto-json (proto-json)"]
            PYAML["yara-x-proto-yaml (proto-yaml)"]
        end
    end

    Root --> CoreCrates
    Root --> InterfaceCrates
    Root --> Serialization

    Lib --> Parser
    Lib --> Proto
    CLI --> Lib
    CAPI --> Lib
    Py --> Lib
    LS --> Lib
    Fmt --> Parser
```

The workspace manages 11 primary crates and one example crate (excluded from the workspace members to allow independent building) [Cargo.toml:16-32](). Shared metadata such as authors, license (BSD-3-Clause), and the Rust version (1.91.0) are inherited from the workspace root [Cargo.toml:1-14]().

Sources: [Cargo.toml:1-32](), [lib/Cargo.toml:1-14]()

## Build Profiles and Features

The build system utilizes specialized profiles to balance compilation speed and execution performance.

### Specialized Profiles
- **`release-lto`**: Inherits from `release` but enables Link-Time Optimization (`lto = true`) and restricts `codegen-units` to 1 for maximum optimization and smaller binary size [Cargo.toml:129-133]().
- **`wasm-dev`**: Used for WASM development; it enables `opt-level = 1` to avoid "too many locals" errors that occur in unoptimized WASM builds [Cargo.toml:137-140]().
- **`wasm-release-lto`**: Optimized for WASM production, using `opt-level = "z"` for size and `panic = "abort"` [Cargo.toml:141-146]().
- **Parser Optimization**: Even in `dev` builds, `yara-x-parser` is compiled with `opt-level = 1` to ensure tail-recursion elimination for the `logos`-based lexer, preventing stack overflows on large inputs [Cargo.toml:154-156]().

### Feature Matrix
The `yara-x` core library defines numerous features to control its footprint:
- **`pulley`**: Enables `wasmtime`'s portable bytecode interpreter instead of Cranelift JIT, allowing execution in environments where JIT is restricted [lib/Cargo.toml:100-113]().
- **`magic-module`**: Integrates `libmagic` for file type recognition [lib/Cargo.toml:203-207]().
- **`crypto`**: Bundles cryptographic primitives (OpenSSL-compatible) for modules like `pe` and `macho` [lib/Cargo.toml:120-134]().
- **`parallel-compilation`**: Enables multi-threaded WASM compilation [lib/Cargo.toml:92-98]().

Sources: [Cargo.toml:124-156](), [lib/Cargo.toml:30-210](), [cli/Cargo.toml:47-50]()

## Module Build Pipeline

YARA-X employs a `build.rs` script in the `lib` crate to automate the integration of YARA modules defined via Protocol Buffers.

```mermaid
sequenceDiagram
    participant B as build.rs
    participant P as .proto files
    participant C as protobuf-codegen
    participant G as Generated Rust

    B->>P: Scan for yara.module_options
    P-->>B: Found module metadata (name, root_msg)
    B->>C: Compile .proto to Rust
    C-->>G: Generate module bindings
    B->>G: Write src/modules/modules.rs
    Note over B,G: Generates mod <name>; entries
    B->>G: Write src/modules/add_modules.rs
    Note over B,G: Generates add_module! macros
```

The build script identifies modules by checking for the `yara.module_options` extension in `.proto` files [lib/build.rs:34-55](). It then sorts modules alphabetically to ensure deterministic builds across platforms [lib/build.rs:87-91](). If the `generate-module-docs` feature is enabled, the script also extracts documentation comments from the proto files to generate documentation for YARA module fields and functions [lib/build.rs:115-122]().

Sources: [lib/build.rs:14-112](), [lib/build.rs:115-200]()

## CI/CD and Test Matrix

The GitHub Actions workflow `tests.yaml` implements a comprehensive test matrix covering 11 distinct configurations [.github/workflows/tests.yaml:16-28]().

| Configuration | Target | Features |
| :--- | :--- | :--- |
| **msrv** | `x86_64-unknown-linux-gnu` | `magic-module,rules-profiling` |
| **stable/nightly** | `x86_64-unknown-linux-gnu` | `magic-module,rules-profiling` |
| **macos** | `aarch64-apple-darwin` | `rules-profiling` |
| **32bits** | `i686-unknown-linux-gnu` | `--exclude=yara-x-py` |
| **windows-msvc** | `x86_64-pc-windows-msvc` | `rules-profiling` |
| **windows-gnu** | `x86_64-pc-windows-gnu` | `--exclude=yara-x-ls` |
| **pulley** | `x86_64-unknown-linux-gnu` | `pulley,magic-module` |

### Code Health and Coverage
- **Clippy & Rustfmt**: Every PR is checked for linting violations (`clippy::all`) and formatting [.github/workflows/code_health.yaml:1-26]().
- **Code Coverage**: A daily cron job runs `cargo llvm-cov` to generate LCOV reports, which are uploaded to Codecov [.github/workflows/coverage.yaml:1-45]().
- **WASM Testing**: Specific workflows test the WASM components in browser environments using `wasm-bindgen-test` [.github/workflows/tests.yaml:193-219]().

Sources: [.github/workflows/tests.yaml:1-133](), [.github/workflows/code_health.yaml:1-26](), [.github/workflows/coverage.yaml:1-45]()

## Release Automation

The release lifecycle is triggered by pushing a version tag (e.g., `v1.17.0`) [.github/workflows/release.yaml:6-8]().

### Release Steps
1. **Version Validation**: The workflow verifies that the Git tag matches the version in `lib/Cargo.toml` [.github/workflows/release.yaml:56-63]().
2. **Multi-Platform Binary Builds**: Binaries for Linux (Intel/ARM), macOS (Intel/ARM), and Windows are built using the `release-lto` profile [.github/workflows/release.yaml:20-46]().
3. **C Library (C-API)**: On Windows, `cargo-c` is used to generate `.dll`, `.lib`, and `.h` files [.github/workflows/release.yaml:72-79]().
4. **Python Wheels**: `cibuildwheel` builds wheels for multiple Python versions (3.9 to 3.14) and architectures [.github/workflows/release.yaml:103-176]().
5. **Publication Order**:
    - Binaries are attached to a draft GitHub Release [.github/workflows/release.yaml:218-223]().
    - The Rust crates are published to `crates.io` [.github/workflows/release.yaml:231-234]().
    - Python wheels are uploaded to PyPI.
    - The VS Code extension and NPM packages are published via their respective workflows [.github/workflows/publish_vscode_extension.yaml](), [.github/workflows/publish_npm_package.yaml]().

Sources: [.github/workflows/release.yaml:1-234](), [.github/workflows/python.yaml:1-48]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/fuzz/Cargo.lock](lib/fuzz/Cargo.lock)
- [lib/fuzz/Cargo.toml](lib/fuzz/Cargo.toml)
- [lib/src/compiler/atoms/mod.rs](lib/src/compiler/atoms/mod.rs)
- [lib/src/compiler/atoms/quality.rs](lib/src/compiler/atoms/quality.rs)
- [lib/src/compiler/tests/testdata/warnings/23.in](lib/src/compiler/tests/testdata/warnings/23.in)
- [lib/src/compiler/tests/testdata/warnings/23.out](lib/src/compiler/tests/testdata/warnings/23.out)
- [lib/src/compiler/tests/testdata/warnings/32.out](lib/src/compiler/tests/testdata/warnings/32.out)
- [lib/src/compiler/tests/testdata/warnings/34.in](lib/src/compiler/tests/testdata/warnings/34.in)
- [lib/src/compiler/tests/testdata/warnings/34.out](lib/src/compiler/tests/testdata/warnings/34.out)
- [lib/src/compiler/tests/testdata/warnings/41.in](lib/src/compiler/tests/testdata/warnings/41.in)
- [lib/src/compiler/tests/testdata/warnings/41.out](lib/src/compiler/tests/testdata/warnings/41.out)
- [lib/src/modules/protos/mods.proto](lib/src/modules/protos/mods.proto)
- [lib/src/modules/utils/mod.rs](lib/src/modules/utils/mod.rs)
- [lib/src/re/fast/fastvm.rs](lib/src/re/fast/fastvm.rs)
- [lib/src/re/fast/instr.rs](lib/src/re/fast/instr.rs)
- [lib/src/re/thompson/compiler.rs](lib/src/re/thompson/compiler.rs)
- [lib/src/re/thompson/instr.rs](lib/src/re/thompson/instr.rs)
- [lib/src/re/thompson/pikevm.rs](lib/src/re/thompson/pikevm.rs)
- [lib/src/re/thompson/tests.rs](lib/src/re/thompson/tests.rs)
- [lib/src/tests/mod.rs](lib/src/tests/mod.rs)
- [lib/src/tests/testdata/jumps.bin](lib/src/tests/testdata/jumps.bin)
- [ls/src/tests/mod.rs](ls/src/tests/mod.rs)
- [ls/src/tests/testdata/code_action.response.json](ls/src/tests/testdata/code_action.response.json)
- [ls/src/tests/testdata/diagnostics2.response.json](ls/src/tests/testdata/diagnostics2.response.json)
- [ls/src/tests/testdata/diagnostics3.response.json](ls/src/tests/testdata/diagnostics3.response.json)
- [ls/src/tests/testdata/diagnostics4.response.json](ls/src/tests/testdata/diagnostics4.response.json)
- [ls/src/tests/testdata/diagnostics5.response.json](ls/src/tests/testdata/diagnostics5.response.json)
- [ls/src/tests/testdata/diagnostics6.response.json](ls/src/tests/testdata/diagnostics6.response.json)
- [ls/src/tests/testdata/diagnostics7.request.json](ls/src/tests/testdata/diagnostics7.request.json)
- [ls/src/tests/testdata/diagnostics7.response.json](ls/src/tests/testdata/diagnostics7.response.json)

</details>



This document describes the testing infrastructure used in YARA-X, including unit tests, integration tests, fuzzing, and test data management. The testing framework is designed to ensure the reliability and correctness of the YARA-X codebase across multiple platforms and configurations.

## Overview

YARA-X employs a comprehensive testing approach that includes:

1.  **Unit and Integration tests** using specialized macros for YARA logic.
2.  **Compiler Error/Warning tests** using "golden files" (`.in` and `.out` pairs).
3.  **Module tests** using ZIP archives containing sample files and expected Protobuf outputs.
4.  **Language Server (LSP) tests** using JSON-RPC request/response snapshots.
5.  **Fuzz testing** for robustness against malformed rules and data.
6.  **Continuous Integration** across a matrix of 11+ configurations.

Sources: [lib/src/tests/mod.rs:1-37](), [ls/src/tests/mod.rs:1-31]()

## Test Macros and DSLs

YARA-X defines several custom macros in `lib/src/tests/mod.rs` to simplify testing of pattern matching and rule evaluation. These macros effectively create a Domain Specific Language (DSL) for YARA-X testing.

### Condition and Rule Macros

The framework provides macros to compile a rule on the fly and verify its behavior against a data buffer.

| Macro | Purpose | Code Reference |
| :--- | :--- | :--- |
| `test_condition!` | Compiles a rule with a specific condition and checks the match count. | [lib/src/tests/mod.rs:7-37]() |
| `condition_true!` | Shorthand for `test_condition!` expecting 1 match (true). | [lib/src/tests/mod.rs:39-46]() |
| `condition_false!` | Shorthand for `test_condition!` expecting 0 matches (false). | [lib/src/tests/mod.rs:48-55]() |
| `test_rule!` | Compiles a full YARA rule and supports passing module metadata via `ScanOptions`. | [lib/src/tests/mod.rs:57-95]() |
| `pattern_match!` | Verifies that a pattern matches specific data and extracts the matched bytes. | [lib/src/tests/mod.rs:135-162]() |

### Data Flow for `test_condition!`

```mermaid
sequenceDiagram
    participant T as Test Runner
    participant M as test_condition!
    participant C as Compiler
    participant S as Scanner
    
    T->>M: condition_true!("1 == 1")
    M->>C: crate::compile("rule t { condition: 1 == 1 }")
    C-->>M: Rules
    M->>S: Scanner::new(&rules).scan(&[])
    S-->>M: ScanResults
    M->>T: assert_eq!(matching_rules.len(), 1)
```

Sources: [lib/src/tests/mod.rs:7-37](), [lib/src/tests/mod.rs:57-81]()

## Compiler and LSP Snapshot Testing

### Compiler Diagnostics
For testing compiler errors and warnings, YARA-X uses input files (`.in`) and expected output files (`.out`). 
- **Input (`.in`)**: Contains YARA rules that should trigger a specific warning or error. [lib/src/compiler/tests/testdata/warnings/34.in:1-27]()
- **Output (`.out`)**: Contains the formatted diagnostic message, including code snippets and help text. [lib/src/compiler/tests/testdata/warnings/34.out:1-45]()

### Language Server (LSP) Tests
The `yr-ls` crate uses `goldenfile::Mint` to manage JSON-RPC snapshots.
- **Request**: `src/tests/testdata/*.request.json` contains the LSP request (e.g., `textDocument/definition`). [ls/src/tests/mod.rs:140-148]()
- **Response**: `src/tests/testdata/*.response.json` contains the expected server response. [ls/src/tests/mod.rs:150-169]()

Sources: [ls/src/tests/mod.rs:127-173](), [lib/src/compiler/tests/testdata/warnings/34.in:1-27]()

## Regular Expression Engine Testing

The regex subsystem uses specialized macros to verify the internal Thompson NFA (PikeVM) and FastVM bytecode.

### `assert_re_code!` Macro
This macro validates the forward and backward PikeVM bytecode generated by the `re::thompson::Compiler`.

```mermaid
flowchart LR
    subgraph "Regex Compilation Pipeline"
    A["Regex String"] --> B["re::parser::Parser"]
    B --> C["re::thompson::Compiler"]
    C --> D["Forward Bytecode"]
    C --> E["Backward Bytecode"]
    C --> F["Atoms Extraction"]
    end
    D --> G["assert_eq! string representation"]
    E --> H["assert_eq! string representation"]
```

Sources: [lib/src/re/thompson/tests.rs:13-60](), [lib/src/re/thompson/tests.rs:94-122]()

### Atom Quality Testing
The `BestAtomFinder` and `AtomsQuality` structs are tested to ensure YARA-X selects the highest quality "atoms" (substrings) to feed into the Aho-Corasick automaton.
- **Atom Quality Factors**: Unique bytes, presence of common values (0x00, 0xFF, 0x90), and length. [lib/src/compiler/atoms/quality.rs:73-111]()
- **Atom Selection**: The compiler tries to extract atoms of `DESIRED_ATOM_SIZE` (4 bytes). [lib/src/compiler/atoms/mod.rs:80-81]()

Sources: [lib/src/compiler/atoms/quality.rs:127-175](), [lib/src/compiler/atoms/mod.rs:111-115]()

## Fuzz Testing

YARA-X includes a fuzzing setup located in `lib/fuzz`. It uses `cargo-fuzz` (libFuzzer) to perform coverage-guided fuzzing.

### Fuzz Targets
1.  **Rule Fuzzer**: Feeds random strings into the `Compiler` to find crashes in the parser or IR generation.
2.  **Data Fuzzer**: Scans random data buffers with a set of complex rules to find crashes in the WASM runtime or regex engines (`PikeVM`, `FastVM`).

Sources: [lib/fuzz/Cargo.toml:1-15](), [lib/re/fast/fastvm.rs:20-37]()

## Continuous Integration (CI)

YARA-X uses GitHub Actions for CI, running tests across a matrix that includes:
- **Platforms**: Ubuntu, macOS, Windows.
- **Architectures**: x86_64, i686 (32-bit Linux), aarch64.
- **Toolchains**: MSRV (1.85.1), Stable, Nightly.
- **Features**: `no-default-features`, `magic-module`, `protoc`.

Sources: [.github/workflows/tests.yaml:16-101]()

### Coverage and Health
- **Coverage**: `cargo-llvm-cov` generates LCOV reports uploaded to Codecov. [.github/workflows/coverage.yaml:1-45]()
- **Linting**: `clippy` and `rustfmt` are enforced on every PR. [.github/workflows/code_health.yaml:1-24]()

## Language Binding Tests

Each set of bindings has its own test suite:
- **Python**: Uses `pytest` and `maturin` to build/test across Python 3.9-3.12. [.github/workflows/python.yaml:1-49]()
- **Go**: Uses `go test` and requires `cargo-c` to be installed to provide the C API headers and libraries. [.github/workflows/golang.yaml:1-46]()
- **JS/WASM**: Uses `wasm-pack` and Node.js for environment testing.

Sources: [.github/workflows/python.yaml:1-49](), [.github/workflows/golang.yaml:1-46]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [capi/Cargo.toml](capi/Cargo.toml)
- [cli/Cargo.toml](cli/Cargo.toml)
- [lib/Cargo.toml](lib/Cargo.toml)
- [lib/build.rs](lib/build.rs)
- [lib/src/compiler/atoms/mod.rs](lib/src/compiler/atoms/mod.rs)
- [lib/src/compiler/atoms/quality.rs](lib/src/compiler/atoms/quality.rs)
- [lib/src/compiler/context.rs](lib/src/compiler/context.rs)
- [lib/src/compiler/emit.rs](lib/src/compiler/emit.rs)
- [lib/src/compiler/errors.rs](lib/src/compiler/errors.rs)
- [lib/src/compiler/ir/ast2ir.rs](lib/src/compiler/ir/ast2ir.rs)
- [lib/src/compiler/ir/mod.rs](lib/src/compiler/ir/mod.rs)
- [lib/src/compiler/mod.rs](lib/src/compiler/mod.rs)
- [lib/src/compiler/rules.rs](lib/src/compiler/rules.rs)
- [lib/src/compiler/tests/mod.rs](lib/src/compiler/tests/mod.rs)
- [lib/src/compiler/tests/testdata/errors/46.out](lib/src/compiler/tests/testdata/errors/46.out)
- [lib/src/compiler/tests/testdata/warnings/42.in](lib/src/compiler/tests/testdata/warnings/42.in)
- [lib/src/compiler/tests/testdata/warnings/42.out](lib/src/compiler/tests/testdata/warnings/42.out)
- [lib/src/lib.rs](lib/src/lib.rs)
- [lib/src/models.rs](lib/src/models.rs)
- [lib/src/modules/mod.rs](lib/src/modules/mod.rs)
- [lib/src/modules/tests.rs](lib/src/modules/tests.rs)
- [lib/src/re/fast/fastvm.rs](lib/src/re/fast/fastvm.rs)
- [lib/src/re/fast/instr.rs](lib/src/re/fast/instr.rs)
- [lib/src/re/thompson/compiler.rs](lib/src/re/thompson/compiler.rs)
- [lib/src/re/thompson/instr.rs](lib/src/re/thompson/instr.rs)
- [lib/src/re/thompson/pikevm.rs](lib/src/re/thompson/pikevm.rs)
- [lib/src/re/thompson/tests.rs](lib/src/re/thompson/tests.rs)
- [lib/src/scanner/blocks.rs](lib/src/scanner/blocks.rs)
- [lib/src/scanner/context.rs](lib/src/scanner/context.rs)
- [lib/src/scanner/matches.rs](lib/src/scanner/matches.rs)
- [lib/src/scanner/mod.rs](lib/src/scanner/mod.rs)
- [lib/src/scanner/tests.rs](lib/src/scanner/tests.rs)
- [lib/src/tests/mod.rs](lib/src/tests/mod.rs)
- [lib/src/tests/testdata/jumps.bin](lib/src/tests/testdata/jumps.bin)
- [lib/src/types/func.rs](lib/src/types/func.rs)
- [lib/src/wasm/builder.rs](lib/src/wasm/builder.rs)
- [lib/src/wasm/mod.rs](lib/src/wasm/mod.rs)
- [ls/src/features/completion.rs](ls/src/features/completion.rs)
- [ls/src/tests/testdata/completion8.response.json](ls/src/tests/testdata/completion8.response.json)
- [ls/src/tests/testdata/signature_help2.response.json](ls/src/tests/testdata/signature_help2.response.json)
- [macros/Cargo.toml](macros/Cargo.toml)
- [macros/src/wasm_export.rs](macros/src/wasm_export.rs)
- [py/Cargo.toml](py/Cargo.toml)
- [site/content/blog/yara-x-just-got-faster/graph.png](site/content/blog/yara-x-just-got-faster/graph.png)
- [site/content/blog/yara-x-just-got-faster/index.md](site/content/blog/yara-x-just-got-faster/index.md)
- [site/content/blog/yara-x-just-got-smarter/index.md](site/content/blog/yara-x-just-got-smarter/index.md)
- [site/content/docs/api/c.md](site/content/docs/api/c.md)
- [site/content/docs/api/python.md](site/content/docs/api/python.md)
- [site/content/docs/cli/_index.md](site/content/docs/cli/_index.md)
- [site/content/docs/cli/commands.md](site/content/docs/cli/commands.md)
- [site/content/docs/cli/config.md](site/content/docs/cli/config.md)
- [site/hugo_stats.json](site/hugo_stats.json)

</details>



This page provides definitions for codebase-specific terms, jargon, and architectural components within YARA-X. It serves as a technical reference for engineers to understand the underlying implementation and data flow.

## Core Concepts

### Rule Condition Compilation (WASM)
In YARA-X, rule conditions are not interpreted. Instead, they are compiled into **WebAssembly (WASM)** bytecode. This allows for near-native execution speeds while maintaining a sandboxed environment.
*   **Implementation**: The `Compiler` uses `WasmModuleBuilder` to construct a WASM module.
*   **Execution**: During a scan, the WASM `main` function is invoked. It calls back into Rust functions (exported via `wasm_export` macros) to handle complex logic like string matching or module lookups.
*   **Data Flow**: `Source Code` → `AST` → `IR` → `WASM`.

### Intermediate Representation (IR)
The **IR** is a high-level representation of a YARA rule's logic, sitting between the Abstract Syntax Tree (AST) and the final WASM bytecode. It is used for optimizations like constant folding and hoisting.
*   **Key Structs**: `Expr`, `Pattern`, `Iterable` defined in [lib/src/compiler/ir/mod.rs:24-31]().
*   **Conversion**: Performed by `patterns_from_ast` and related functions in [lib/src/compiler/ir/ast2ir.rs:55-86]().

### Atomization
**Atoms** are short, literal substrings extracted from complex patterns (hex strings, regexps). The scanner searches for these atoms first using an Aho-Corasick automaton. If an atom is found, the engine then performs a full verification of the pattern at that offset.
*   **Quality**: Atoms are assigned a "quality" score; the compiler attempts to pick the most unique atoms to minimize false positives during the initial AC pass [lib/src/compiler/atoms/quality.rs:1-10]().
*   **Exact Atoms**: Atoms that, if found, guarantee a pattern match without further verification [lib/Cargo.toml:37-45]().

---

## Technical Terms & Components

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Aho-Corasick (AC)** | The multi-pattern search automaton used to find pattern atoms in bulk. | [lib/src/compiler/rules.rs:43-46]() |
| **CST / AST** | Concrete Syntax Tree (raw parse tree) vs. Abstract Syntax Tree (cleaned logic tree). | [lib/src/compiler/mod.rs:27-30]() |
| **FastVM** | A specialized, high-performance regex engine for simple patterns. | [lib/src/re/fast/fastvm.rs:1-10]() |
| **PikeVM** | A Thompson NFA-based regex engine that supports submatch tracking and non-deterministic matching. | [lib/src/re/thompson/pikevm.rs:34-40]() |
| **Namespace** | A logical grouping of rules, often corresponding to a single file or a user-defined identifier. | [lib/src/compiler/mod.rs:199-208]() |
| **ScanContext** | A structure holding the state of an active scan, including WASM memory and match trackers. | [lib/src/scanner/context.rs:94-110]() |
| **Teddy** | A SIMD-accelerated multiple-keyword search algorithm used when the number of patterns is small. | [lib/src/compiler/rules.rs:45-46]() |
| **Variable Stack** | A region in WASM memory used to store local variables during condition evaluation. | [lib/src/wasm/mod.rs:113-119]() |

---

## System Data Flows

### Compilation Pipeline: Natural Language to Executable Code
The following diagram bridges the gap between YARA source code and the generated WASM entities.

**Source to WASM Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Source)"
        SRC["YARA Source Code"]
    end

    subgraph "Code Entity Space (Compiler)"
        PARSER["Parser::parse()"]
        AST["ast::AST"]
        IR_GEN["ast2ir::patterns_from_ast"]
        EMIT["emit::emit_rule_condition"]
        WASM_BUILD["WasmModuleBuilder"]
    end

    subgraph "Output Space"
        RULES["Rules Struct"]
        WASM_MOD["WASM Bytecode"]
    end

    SRC --> PARSER
    PARSER --> AST
    AST --> IR_GEN
    IR_GEN --> EMIT
    EMIT --> WASM_BUILD
    WASM_BUILD --> WASM_MOD
    WASM_MOD --> RULES
```
*Sources: [lib/src/compiler/mod.rs:175-197](), [lib/src/compiler/ir/ast2ir.rs:55-86](), [lib/src/compiler/emit.rs:1-7]()*

---

### Scanning Pipeline: Data to Match Results
This diagram shows how the `Scanner` coordinates between the WASM runtime and the pattern matching engines.

**Scanner Execution Flow**
```mermaid
graph LR
    subgraph "Input"
        DATA["ScannedData"]
        RULES_IN["Rules"]
    end

    subgraph "Execution Context (ScanContext)"
        WASM_STORE["wasm::runtime::Store"]
        TRACKER["MatchTracker"]
    end

    subgraph "Engines"
        AC["AhoCorasick"]
        VM["PikeVM / FastVM"]
    end

    DATA --> AC
    AC -- "Atom Match" --> TRACKER
    TRACKER -- "Verify Pattern" --> VM
    VM -- "Confirmed Match" --> WASM_STORE
    WASM_STORE -- "rule_match callback" --> RESULTS["Scan Results"]
```
*Sources: [lib/src/scanner/mod.rs:191-203](), [lib/src/scanner/context.rs:65-71](), [lib/src/wasm/mod.rs:8-16]()*

---

## WASM Memory Layout
The WASM module's memory is strictly partitioned to allow efficient communication between the Rust host and the WASM guest.

| Offset Range | Name | Description |
| :--- | :--- | :--- |
| `0` to `VARS_STACK_START` | **Undefined Flags** | Bitmap indicating if a variable is `undefined`. |
| `VARS_STACK_START` to `VARS_STACK_END` | **Variable Stack** | Storage for up to 2048 variables (8 bytes each). |
| `LOOKUP_INDEXES_START` to `LOOKUP_INDEXES_END` | **Lookup Indexes** | Space for field indexes used in bulk module lookups. |
| `MATCHING_RULES_BITMAP_BASE` | **Rules Bitmap** | A bitset where the N-th bit indicates Rule N matched. |

*Sources: [lib/src/wasm/mod.rs:25-50](), [lib/src/wasm/mod.rs:111-130]()*

---

## Abbreviations
*   **AC**: Aho-Corasick.
*   **LTO**: Link-Time Optimization (used in release profiles for smaller/faster binaries) [Cargo.toml:124-133]().
*   **MSRV**: Minimum Supported Rust Version (currently 1.91.0) [Cargo.toml:14]().
*   **RE**: Regular Expression.
*   **WSH**: Warning Suppression Hook [lib/src/compiler/mod.rs:55-55]().