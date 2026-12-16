<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara-x · page 1 Overview · fetched 2026-11-16 -->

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

