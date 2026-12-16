<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/jiter · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/jiter/src/lib.rs](crates/jiter/src/lib.rs)

</details>



This document provides a high-level introduction to the jiter repository, a fast JSON parser written in Rust with Python bindings. jiter is designed for high-performance JSON parsing with multiple interfaces to suit different use cases, from streaming iteration to complete tree parsing to Python object creation.

For detailed architectural information, see [Architecture](#1.1). For information about the individual workspace packages, see [Packages](#1.2). For core Rust library documentation, see [Core Library](#2). For Python integration details, see [Python Integration](#3). For development workflow and build information, see [Development](#4).

## What is jiter

jiter is a JSON parser that prioritizes performance while providing flexible parsing interfaces. It consists of a core Rust library with optional Python bindings, organized as a Cargo workspace with multiple specialized crates [Cargo.toml:1-3]().

The library provides three distinct parsing approaches [crates/jiter/src/lib.rs:11-14]():
- `JsonValue`: Complete tree parsing into an enum representation.
- `Jiter`: Streaming iterator for memory-efficient parsing.
- `PythonParse`: Direct parsing into Python objects.

## Workspace Structure

The jiter repository is organized as a Cargo workspace containing member crates that handle the core logic and language bindings respectively.

### Workspace Organization

```mermaid
graph TB
    subgraph "jiter-workspace"
        ROOT["Cargo.toml<br/>Workspace Root"]
        
        subgraph "crates/jiter"
            CORE["jiter<br/>Core JSON Parser"]
            LIB["lib.rs<br/>Public API"]
            VALUE["JsonValue enum"]
            ITER["Jiter iterator"]
        end
        
        subgraph "crates/jiter-python" 
            PYTHON["jiter-python<br/>Python Bindings"]
            PYO3["pyo3 integration"]
            PYPARSE["PythonParse trait"]
        end
        
        subgraph "crates/fuzz"
            FUZZ["fuzz<br/>Security Testing"]
            TARGETS["Fuzz targets"]
        end
    end
    
    ROOT --> CORE
    ROOT --> PYTHON  
    ROOT --> FUZZ
    PYTHON --> CORE
    FUZZ --> CORE
    
    CORE --> LIB
    CORE --> VALUE
    CORE --> ITER
    PYTHON --> PYO3
    PYTHON --> PYPARSE
    FUZZ --> TARGETS
```

Sources: [Cargo.toml:1-4](), [crates/jiter/src/lib.rs:11-14]()

## Parsing Interfaces

jiter provides three primary parsing interfaces, each optimized for different use cases and performance requirements.

### Interface Overview

```mermaid
graph LR
    subgraph "JSON-Input"
        JSON["JSON bytes"]
    end
    
    subgraph "Parsing-Interfaces"
        JSON --> JSONVALUE["JsonValue::parse<br/>Complete tree parsing"]
        JSON --> JITER["Jiter::new<br/>Streaming iteration"] 
        JSON --> PYTHONPARSE["PythonParse::parse<br/>Python objects"]
    end
    
    subgraph "Output-Types"
        JSONVALUE --> TREE["JsonValue enum<br/>Object / Array / Str"]
        JITER --> STREAM["Iterator tokens<br/>Peek / NumberInt"]
        PYTHONPARSE --> PYOBJ["PyObject*<br/>Native Python types"]
    end
    
    subgraph "Logic-Entities"
        TREE --> KV["crates/jiter/src/value.rs"]
        STREAM --> JT["crates/jiter/src/jiter.rs"]
        PYOBJ --> PP["crates/jiter/src/python.rs"]
    end
```

Sources: [crates/jiter/src/lib.rs:11-14](), [README.md:11-14](), [README.md:16-87]()

## Key Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Multiple Interfaces** | Three parsing approaches for different use cases | `JsonValue`, `Jiter`, `PythonParse` |
| **High Performance** | Optimized for speed over standard `serde_json::Value` | `jiter` crate |
| **Python Integration** | Native Python objects with pyo3 bindings | `jiter-python` crate |
| **Memory Efficiency** | Streaming parser and shared ownership | `Jiter` iterator |
| **BigInt Support** | Support for large integers in JSON | `NumberInt` |
| **Security Testing** | Fuzz testing for robustness | `crates/fuzz` |

Sources: [README.md:7-14](), [Cargo.toml:1-14](), [crates/jiter/src/lib.rs:11-14]()

## Performance Characteristics

jiter is designed with performance as a primary goal, demonstrated through comprehensive benchmarking against other JSON parsers like `serde-json`.

### Benchmark Results Summary

The library shows significant performance advantages in various scenarios [README.md:98-148]():

- **Large JSON**: `big_jiter_iter` and `big_jiter_value` consistently outperform `big_serde_value` [README.md:100-102]().
- **Number Arrays**: Specialized handling for integers and floats shows 5-10x speedups over standard generic value parsers [README.md:104-109]().
- **Object Parsing**: Parsing small objects (`true_object_jiter_value`) is significantly faster than `serde_json` equivalents [README.md:139-141]().

Sources: [README.md:89-148](), [crates/jiter/src/lib.rs:90-149]()

## Build Configuration

The workspace is configured for optimal performance with specialized build profiles [Cargo.toml:18-26]():

| Profile | Purpose | Configuration |
|---------|---------|---------------|
| **bench** | Benchmarking | LTO enabled, codegen-units = 1, opt-level 3 [Cargo.toml:18-22]() |
| **profiling** | Performance analysis | Inherits release profile with debug symbols [Cargo.toml:24-26]() |
| **release** | Production builds | Standard Rust release optimizations |

The project targets Rust 1.88 as the minimum supported Rust version (MSRV) [Cargo.toml:16]().

Sources: [Cargo.toml:16-26]()

## Dependencies

The workspace defines shared dependencies for consistent versioning across crates [Cargo.toml:28-31]():

- **pyo3 0.29**: Python integration and FFI bindings.
- **pyo3-build-config 0.29**: Build-time Python configuration.

Sources: [Cargo.toml:28-31]()

---

