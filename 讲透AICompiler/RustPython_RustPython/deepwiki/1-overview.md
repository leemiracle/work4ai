<!-- source: DeepWiki mcp.deepwiki.com · repo RustPython/RustPython · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/aw/actions-lock.json](.github/aw/actions-lock.json)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/cron-ci.yaml](.github/workflows/cron-ci.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/update-caches.yml](.github/workflows/update-caches.yml)
- [.github/workflows/update-doc-db.yml](.github/workflows/update-doc-db.yml)
- [.github/workflows/update-libs-status.yaml](.github/workflows/update-libs-status.yaml)
- [.github/workflows/upgrade-pylib.lock.yml](.github/workflows/upgrade-pylib.lock.yml)
- [.github/workflows/upgrade-pylib.md](.github/workflows/upgrade-pylib.md)
- [.python-version](.python-version)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/stdlib/Cargo.toml](crates/stdlib/Cargo.toml)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)
- [src/main.rs](src/main.rs)

</details>



This page provides a high-level introduction to RustPython, a Python-3 interpreter written entirely in Rust. It explains the project's goals, architecture, and key components, serving as an entry point to understand the system.

## What is RustPython?

RustPython is an implementation of Python 3 written in Rust. Unlike CPython bindings (such as PyO3), RustPython implements the entire Python language from scratch in pure Rust, providing a self-contained interpreter that can run as a standalone binary, be embedded in Rust applications, or compile to WebAssembly. The project currently targets compatibility with CPython >= 3.14.0 [README.md:5-6]().

**Entry Points and Core Flow**

```mermaid
graph TB
    CLI["src/main.rs<br/>InterpreterBuilder"]
    Embedding["examples/hello_embed.rs<br/>InterpreterBuilder"]
    WASM["crates/wasm/src/lib.rs<br/>wasm-bindgen"]
    
    CLI --> VM["crates/vm/src/vm.rs<br/>VirtualMachine"]
    Embedding --> VM
    WASM --> VM
    
    VM --> Compiler["crates/compiler/<br/>rustpython-compiler"]
    VM --> Builtins["crates/vm/src/builtins/<br/>Built-in Types"]
    VM --> Stdlib["crates/stdlib/<br/>rustpython-stdlib"]
    
    Source["Python Source"] --> Parser["ruff_python_parser<br/>External Crate"]
    Parser --> AST["ruff_python_ast"]
    AST --> Compiler
    Compiler --> Bytecode["CodeObject"]
    Bytecode --> VM
```

Sources:
- [Cargo.toml:2-5]()
- [src/main.rs:1-11]()
- [README.md:3-6]()

## Goals and Features

RustPython aims to provide a full Python 3 environment implemented entirely in Rust, leveraging Rust's memory safety guarantees. It supports a wide range of features through Cargo feature flags, allowing users to customize the build for specific environments like embedded systems or WebAssembly.

**Key Features and Configuration**

| Feature | Default | Purpose |
|---------|---------|---------|
| `stdlib` | Yes | Includes standard library (Rust + Python modules) [Cargo.toml:19]() |
| `threading` | Yes | Thread support with GIL implementation [Cargo.toml:23]() |
| `stdio` | Yes | Standard I/O operations [Cargo.toml:18]() |
| `importlib` | Yes | Python import system [Cargo.toml:16]() |
| `ssl-rustls-aws-lc`| Yes | Default SSL/TLS support via rustls and AWS-LC [Cargo.toml:27]() |
| `jit` | No | Experimental JIT compilation via Cranelift [Cargo.toml:22]() |
| `freeze-stdlib` | No | Embed Python stdlib in binary for standalone distribution [Cargo.toml:21]() |
| `sqlite` | No | SQLite database support via `libsqlite3-sys` [Cargo.toml:24]() |
| `ssl-openssl` | No | SSL/TLS support via OpenSSL [Cargo.toml:29]() |
| `host_env` | Yes | Access to host environment variables and files [Cargo.toml:15]() |

Sources:
- [Cargo.toml:12-31]()
- [README.md:103-109]()

## Architecture Overview

RustPython follows a modular architecture inspired by CPython's design while leveraging Rust's memory safety guarantees and performance.

```mermaid
graph TD
    User([User]) --> CLI["src/main.rs<br/>rustpython::run"]
    CLI --> Interpreter["rustpython_vm::Interpreter"]
    
    subgraph "Core Systems (crates/vm)"
        Interpreter --> VM["VirtualMachine"]
        VM --> Frame["InterpreterFrame"]
        Frame --> PyObject["PyObject"]
        VM --> Import["Import System"]
        VM --> Exceptions["Exception Handling"]
    end
    
    subgraph "Compilation Pipeline (crates/compiler)"
        Source["Source Code"] --> Parser["ruff_python_parser"]
        Parser --> AST["ruff_python_ast"]
        AST --> SymTable["SymbolTable"]
        SymTable --> Compiler["rustpython_compiler"]
        Compiler --> Bytecode["CodeObject"]
        Bytecode --> VM
    end
    
    subgraph "Standard Library (crates/stdlib)"
        VM --> Stdlib["rustpython_stdlib"]
        Stdlib --> OSModule["_os, _posix, _nt"]
        Stdlib --> IOModule["_io, _socket"]
        Stdlib --> SSLModule["_ssl"]
    end
```

Sources:
- [Cargo.toml:37-41]()
- [src/main.rs:3-10]()
- [crates/vm/Cargo.toml:12-30]()

## Core Components

### Virtual Machine

The Virtual Machine is the heart of RustPython, responsible for executing Python bytecode through a stack-based frame system. It is implemented in the `rustpython-vm` crate [Cargo.toml:41]().

The execution loop processes instructions defined in `rustpython-compiler-core`. The VM handles object lifecycle, scope management (globals/locals), and the global interpreter lock (GIL) when the `threading` feature is enabled [Cargo.toml:23]().

Sources:
- [crates/vm/Cargo.toml:1-10]()
- [Cargo.toml:171]()

### Compilation Pipeline

RustPython uses a sophisticated pipeline to transform Python source code into executable bytecode. It integrates the `ruff_python_parser` for high-performance parsing [Cargo.toml:180]().

1.  **Parsing**: Source code is converted into an Abstract Syntax Tree (AST) using `ruff_python_ast` [Cargo.toml:181]().
2.  **Symbol Analysis**: The `rustpython-compiler` performs scope analysis and builds symbol tables.
3.  **Code Generation**: The `rustpython-codegen` crate emits `CodeObject` structures containing bytecode instructions [Cargo.toml:164]().
4.  **Serialization**: Bytecode can be serialized/deserialized using the `marshal` format, implemented in `rustpython-compiler` [Cargo.toml:163]().

Sources:
- [Cargo.toml:162-164]()
- [Cargo.toml:180-183]()

### Standard Library

RustPython's standard library is split between Rust implementations for performance-critical or system-dependent modules and pure Python modules.

*   **Rust Implementation**: Found in `crates/stdlib`, these modules provide the underlying implementation for `os`, `io`, `ssl`, `hashlib`, etc [crates/stdlib/Cargo.toml:1-3]().
*   **Python Implementation**: Pure Python modules are located in the `Lib/` directory and can be "frozen" into the binary using the `freeze-stdlib` feature [Cargo.toml:21]().

Sources:
- [crates/stdlib/Cargo.toml:13-27]()
- [Cargo.toml:19]()

## Project Organization

The repository is a Cargo workspace containing modular crates that separate concerns [Cargo.toml:144-149]().

| Crate | Location | Purpose |
|-------|----------|---------|
| `rustpython` | Root | Main CLI binary [src/main.rs:3-10]() |
| `rustpython-vm` | `crates/vm` | Core virtual machine and object system [Cargo.toml:171]() |
| `rustpython-compiler` | `crates/compiler` | Python to bytecode compiler [Cargo.toml:163]() |
| `rustpython-stdlib` | `crates/stdlib` | Standard library modules in Rust [Cargo.toml:173]() |
| `rustpython-common` | `crates/common` | Shared utilities and data structures [Cargo.toml:165]() |
| `rustpython-derive` | `crates/derive` | Procedural macros for VM and object system [Cargo.toml:167]() |
| `rustpython-jit` | `crates/jit` | Optional Cranelift-based JIT compiler [Cargo.toml:169]() |
| `rustpython-capi` | `crates/capi` | C-API compatibility layer [Cargo.toml:161]() |

Sources:
- [Cargo.toml:144-177]()

## Usage and Deployment

RustPython supports multiple execution environments:

*   **CLI**: A standard command-line interface with REPL support via `rustyline` [Cargo.toml:58]().
*   **Embedding**: Use `InterpreterBuilder` to integrate Python scripting into Rust applications [src/main.rs:1-10]().
*   **WebAssembly**: Targeted via `wasm32-wasip1` for server-side WASM or `wasm32-unknown-unknown` for browsers [README.md:110-123]().
*   **JIT**: An experimental JIT compiler can be enabled via the `jit` feature to compile hot Python functions into native code [README.md:145-160]().

Sources:
- [README.md:18-55]()
- [README.md:172-177]()
- [.github/workflows/release.yml:87-104]()

---

