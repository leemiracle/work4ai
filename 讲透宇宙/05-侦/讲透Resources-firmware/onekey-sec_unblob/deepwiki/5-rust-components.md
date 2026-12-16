<!-- source: DeepWiki mcp.deepwiki.com · repo onekey-sec/unblob · page 5 Rust Components · fetched 2026-11-16 -->

# Rust Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [python/unblob/_rust/__init__.pyi](python/unblob/_rust/__init__.pyi)
- [python/unblob/_rust/math_tools.pyi](python/unblob/_rust/math_tools.pyi)
- [python/unblob/_rust/sandbox.pyi](python/unblob/_rust/sandbox.pyi)
- [rust/Cargo.toml](rust/Cargo.toml)
- [rust/benches/benches_main.rs](rust/benches/benches_main.rs)
- [rust/src/lib.rs](rust/src/lib.rs)
- [rust/src/math_tools.rs](rust/src/math_tools.rs)
- [rust/src/sandbox/mod.rs](rust/src/sandbox/mod.rs)

</details>



This document describes the performance-critical components implemented in Rust within the unblob project. Unblob utilizes Rust for operations where computational efficiency and memory safety are essential, particularly in statistical calculations and filesystem security. For information on the main processing engine, see [Processing Engine](#2.1).

## Overview

Unblob integrates Rust components through PyO3 bindings to enhance performance in two critical areas:

1.  **Mathematical Tools**: Statistical functions for analyzing binary data, including entropy and chi-square calculations. For details, see [Math Tools](#5.1).
2.  **Sandboxing**: Secure filesystem access restrictions for safe extraction operations. For details, see [Sandbox Implementation](#5.2).

### Architecture Mapping

The following diagram maps high-level system responsibilities to the specific Rust code entities that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Entropy["Entropy Analysis"]
        Randomness["Randomness Testing"]
        Security["Extraction Security"]
    end

    subgraph "Code Entity Space (Rust)"
        MathTools["rust/src/math_tools.rs"]
        Sandbox["rust/src/sandbox/mod.rs"]
        
        Entropy -->|implemented by| shannon_entropy["shannon_entropy()"]
        Randomness -->|implemented by| chi_square_probability["chi_square_probability()"]
        Security -->|implemented by| py_restrict_access["py_restrict_access()"]
        
        shannon_entropy --- MathTools
        chi_square_probability --- MathTools
        py_restrict_access --- Sandbox
    end

    subgraph "Python Bindings"
        PyMath["unblob._rust.math"]
        PySandbox["unblob._rust.sandbox"]
    end

    MathTools -->|PyO3| PyMath
    Sandbox -->|PyO3| PySandbox
```

Sources: [rust/src/lib.rs:1-15](), [rust/src/math_tools.rs:1-80](), [rust/src/sandbox/mod.rs:1-127]()

## Integration with Python

The Rust code is compiled into a native extension module named `_rust`, which exposes functionality to the Python side through PyO3 bindings. The entry point for this integration is the `_rust` PyModule which initializes the submodules.

```mermaid
graph TD
    subgraph "Python Import"
        PyImport["import unblob._rust"]
    end

    subgraph "Rust Extension (unblob-rust)"
        ModuleInit["_rust function (#[pymodule])"]
        ModuleInit -->|calls| MathInit["math_tools::init_module"]
        ModuleInit -->|calls| SandboxInit["sandbox::init_module"]
        
        MathInit -->|registers| MathFuncs["shannon_entropy<br/>chi_square_probability"]
        SandboxInit -->|registers| SandboxFuncs["restrict_access<br/>AccessFS Class"]
    end

    PyImport -->|loads| ModuleInit
```

Sources: [rust/src/lib.rs:4-15](), [rust/src/math_tools.rs:66-80](), [rust/src/sandbox/mod.rs:109-126]()

## Math Tools

The `math_tools` module provides statistical functions used to analyze binary data, particularly for identifying unknown data chunks and assessing data randomness.

*   **Shannon Entropy**: Calculates the information content or randomness of data (0.0 to 8.0 bits per byte). High entropy typically indicates compressed or encrypted data. [rust/src/math_tools.rs:4-22]()
*   **Chi-Square Probability**: Measures how well a byte distribution fits a uniform distribution, producing a probability value between 0.0 and 1.0. [rust/src/math_tools.rs:29-59]()

Both functions are exposed to Python and release the GIL during execution to allow parallel processing of multiple chunks. [rust/src/math_tools.rs:25-27](), [rust/src/math_tools.rs:62-64]()

For more details on implementation and benchmarking, see [Math Tools](#5.1).

Sources: [rust/src/math_tools.rs:1-80](), [python/unblob/_rust/math_tools.pyi:1-3]()

## Sandbox Implementation

The `sandbox` module provides secure file system isolation to prevent potential security issues (like path traversal or unauthorized writes) during extraction.

### AccessFS Rules

The sandbox defines several permission types through the `AccessFS` enum, which are mapped to Python static methods:

| Access Type | Code Entity | Description |
| :--- | :--- | :--- |
| **Read** | `AccessFS::Read` | Read-only access to a path |
| **ReadWrite** | `AccessFS::ReadWrite` | Read and write access |
| **MakeReg** | `AccessFS::MakeReg` | Permission to create regular files |
| **MakeDir** | `AccessFS::MakeDir` | Permission to create directories |
| **RemoveDir** | `AccessFS::RemoveDir` | Permission to remove directories |
| **RemoveFile** | `AccessFS::RemoveFile` | Permission to remove files |

Sources: [rust/src/sandbox/mod.rs:10-17](), [rust/src/sandbox/mod.rs:77-107]()

### Platform Support

The sandbox implementation is currently available only on Linux systems that support the Landlock security mechanism. On other platforms, the sandbox will return a `NotImplemented` error. [rust/src/sandbox/mod.rs:1-3](), [rust/src/sandbox/mod.rs:21-29]()

For more details on the Landlock integration and usage, see [Sandbox Implementation](#5.2).

Sources: [rust/src/sandbox/mod.rs:19-62](), [python/unblob/_rust/sandbox.pyi:1-24]()

## Build System

The Rust components are built using **Maturin** as part of the unblob build process. The `Cargo.toml` configuration specifies a `cdylib` for the Python extension and an `rlib` for internal testing and benchmarking. [rust/Cargo.toml:9-14]()

### Dependencies

Key dependencies used in the Rust layer:
*   **pyo3**: Facilitates the Python-Rust bridge. [rust/Cargo.toml:21]()
*   **statrs**: Provides the statistical distributions used in math tools. [rust/Cargo.toml:23]()
*   **landlock**: Linux-specific crate for filesystem sandboxing. [rust/Cargo.toml:27]()
*   **criterion**: Used for performance benchmarking. [rust/Cargo.toml:31]()

Sources: [rust/Cargo.toml:19-32](), [Cargo.lock:1-192]()

---

