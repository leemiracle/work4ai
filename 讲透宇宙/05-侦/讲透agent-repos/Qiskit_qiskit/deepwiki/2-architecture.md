<!-- source: DeepWiki mcp.deepwiki.com · repo Qiskit/qiskit · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mergify.yml](.mergify.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [README.md](README.md)
- [crates/accelerate/Cargo.toml](crates/accelerate/Cargo.toml)
- [crates/accelerate/src/lib.rs](crates/accelerate/src/lib.rs)
- [crates/bindgen/include/qiskit/version.h](crates/bindgen/include/qiskit/version.h)
- [crates/pyext/src/lib.rs](crates/pyext/src/lib.rs)
- [crates/qasm2/Cargo.toml](crates/qasm2/Cargo.toml)
- [crates/qasm3/Cargo.toml](crates/qasm3/Cargo.toml)
- [crates/qasm3/src/build.rs](crates/qasm3/src/build.rs)
- [crates/qasm3/src/expr.rs](crates/qasm3/src/expr.rs)
- [crates/transpiler/src/passes/mod.rs](crates/transpiler/src/passes/mod.rs)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/release_notes.rst](docs/release_notes.rst)
- [qiskit/VERSION.txt](qiskit/VERSION.txt)
- [qiskit/__init__.py](qiskit/__init__.py)
- [qiskit/transpiler/passes/__init__.py](qiskit/transpiler/passes/__init__.py)
- [qiskit/transpiler/passes/optimization/__init__.py](qiskit/transpiler/passes/optimization/__init__.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tox.ini](tox.ini)

</details>



This document explains the multi-language architecture of Qiskit, describing how Python and Rust components interact through the PyO3 bridge, the organization of the codebase into modules and crates, and how the build system orchestrates compilation of both languages. For details on specific subsystems, see [Python-Rust Hybrid Architecture](#2.1) and [Module Organization](#2.2).

## Overview

Qiskit employs a **hybrid Python-Rust architecture** designed to balance ease of use with performance. The Python layer provides the user-facing API with rich features like dynamic typing, introspection, and integration with the scientific Python ecosystem. The Rust layer implements performance-critical operations such as circuit manipulation, transpiler passes, and numerical computations. This separation allows Qiskit to maintain a Pythonic interface while achieving near-native performance for computationally intensive tasks.

The architecture consists of three main layers:

1.  **User Interface Layer** - Pure Python modules that users import and interact with directly.
2.  **Bridge Layer** - The `qiskit._accelerate` module that exposes Rust implementations to Python via PyO3 [qiskit/__init__.py:48-123]().
3.  **Rust Performance Layer** - Native Rust crates that implement core algorithms and data structures [Cargo.toml:57-70]().

**Sources:** [qiskit/__init__.py:1-125](), [Cargo.toml:1-71](), [README.md:12-20]()

## Multi-Language Integration Architecture

The following diagram illustrates how Python and Rust components are structured and connected:

```mermaid
graph TB
    subgraph "Python User Space"
        UserCode["User Python Code"]
        QC["qiskit.circuit.QuantumCircuit"]
        Transpile["qiskit.compiler.transpile()"]
        QI["qiskit.quantum_info"]
    end
    
    subgraph "Python Core Modules"
        Circuit["qiskit.circuit"]
        Compiler["qiskit.compiler"]
        Transpiler["qiskit.transpiler"]
        QuantumInfo["qiskit.quantum_info"]
    end
    
    subgraph "PyO3 Bridge - qiskit._accelerate"
        AccelModule["_accelerate Extension Module"]
        CircuitSub["_accelerate.circuit"]
        TranspilerSub["_accelerate.sabre / .vf2_layout"]
        QISub["_accelerate.sparse_pauli_op"]
        QASM2Sub["_accelerate.qasm2"]
    end
    
    subgraph "Rust Crates Workspace"
        PyExt["qiskit-pyext<br/>(cdylib)"]
        CircuitCrate["qiskit-circuit"]
        TranspilerCrate["qiskit-transpiler"]
        QICrate["qiskit-quantum-info"]
        AccelerateCrate["qiskit-accelerate"]
        SynthesisCrate["qiskit-synthesis"]
        QASM2Crate["qiskit-qasm2"]
        CextCrate["qiskit-cext"]
    end
    
    UserCode --> QC
    UserCode --> Transpile
    UserCode --> QI
    
    QC --> Circuit
    Transpile --> Compiler
    Compiler --> Transpiler
    
    Circuit --> AccelModule
    Transpiler --> AccelModule
    QuantumInfo --> AccelModule
    
    AccelModule --> CircuitSub
    AccelModule --> TranspilerSub
    AccelModule --> QISub
    AccelModule --> QASM2Sub
    
    CircuitSub --> PyExt
    TranspilerSub --> PyExt
    QISub --> PyExt
    QASM2Sub --> PyExt
    
    PyExt --> CircuitCrate
    PyExt --> TranspilerCrate
    PyExt --> QICrate
    PyExt --> AccelerateCrate
    PyExt --> SynthesisCrate
    PyExt --> QASM2Crate
    PyExt --> CextCrate
```

**Sources:** [qiskit/__init__.py:55-123](), [Cargo.toml:57-70](), [setup.py:63-74]()

## PyO3 Bridge Mechanism

The `qiskit._accelerate` module serves as the bridge between Python and Rust. This module is implemented by the `qiskit-pyext` crate (located in `crates/pyext`), which is compiled as a CPython extension module using PyO3 [setup.py:65-67]().

### Extension Module Registration

The `qiskit-pyext` crate defines a single Python module `_accelerate` that contains multiple submodules. Each submodule corresponds to a functional area. Qiskit manually populates `sys.modules` to ensure these submodules are importable as first-class Python modules:

```mermaid
graph LR
    Accelerate["qiskit._accelerate"]
    
    Accelerate --> Capi["_accelerate.capi"]
    Accelerate --> Circuit["_accelerate.circuit"]
    Accelerate --> Sabre["_accelerate.sabre"]
    Accelerate --> Qasm2["_accelerate.qasm2"]
    Accelerate --> SparsePauliOp["_accelerate.sparse_pauli_op"]
    Accelerate --> Synthesis["_accelerate.synthesis"]
    
    Circuit --> CircuitData["CircuitData"]
    Synthesis --> Clifford["clifford"]
    Synthesis --> Linear["linear"]
```

The registration happens in `qiskit/__init__.py`, mapping the attributes of the `_accelerate` extension to standard module paths [qiskit/__init__.py:55-123]().

**Sources:** [qiskit/__init__.py:55-123](), [setup.py:65-74]()

## Cargo Workspace Structure

The Rust components are organized as a Cargo workspace defined in the root `Cargo.toml` [Cargo.toml:1-3]().

| Crate Name | Path | Purpose |
|------------|------|---------|
| `qiskit-pyext` | `crates/pyext` | Python extension module entry point using PyO3 [setup.py:66]() |
| `qiskit-circuit` | `crates/circuit` | Core circuit data structures (`CircuitData`, `PackedInstruction`) [Cargo.toml:61]() |
| `qiskit-transpiler` | `crates/transpiler` | Transpiler passes (SABRE, VF2) and routing [Cargo.toml:67]() |
| `qiskit-quantum-info` | `crates/quantum_info` | Quantum operators and Pauli structures [Cargo.toml:68]() |
| `qiskit-accelerate` | `crates/accelerate` | High-performance utilities for scheduling and analysis [Cargo.toml:57]() |
| `qiskit-cext` | `crates/cext` | The standalone C API implementation [Cargo.toml:59]() |

### Workspace Lints and Settings

The workspace defines shared linting rules and compilation profiles:

- **Lints**: Disallows `print_stdout` and `print_stderr` to prevent accidental console pollution [Cargo.toml:78-80](). Denies `unsafe_op_in_unsafe_fn` for stricter memory safety [Cargo.toml:87]().
- **Optimization**: Uses `lto = 'fat'` and `codegen-units = 1` in release mode for maximum execution speed [Cargo.toml:90-91]().

**Sources:** [Cargo.toml:1-92]()

## Build System Architecture

The build system orchestrates the compilation of Rust code into a Python-compatible shared library.

1.  **setuptools-rust**: Qiskit uses `setuptools-rust` to integrate the Cargo build process into the standard Python `setup.py` workflow [setup.py:18-19]().
2.  **Build Profiles**: Supports `debug` and `release` profiles via the `QISKIT_BUILD_PROFILE` environment variable [setup.py:33-46]().
3.  **Features**: Includes optional features like `mimalloc` for performance-optimized memory allocation [setup.py:58-59]() and `cache_pygates` for faster Python-to-Rust object conversion [setup.py:53-56]().

**Sources:** [setup.py:15-74](), [Makefile:131-138]()

## C API Integration

Qiskit provides a standalone C API (`libqiskit`) that allows non-Python applications to interact with Qiskit's internal Rust data model [README.md:17-19]().

- **Headers**: Generated using `cbindgen` into `dist/c/include` [Makefile:144-145]().
- **Shared Library**: Compiled as a `cdylib` via `cargo rustc` [Makefile:132-133]().
- **Python Integration**: The C API can also be consumed from within the `qiskit` Python package for writing other Python C-extensions [README.md:19]().

**Sources:** [README.md:40-55](), [Makefile:82-110](), [setup.py:70]()

## Documentation and Release Management

- **Sphinx**: The primary documentation tool, configured in `docs/conf.py` [docs/conf.py:41-53]().
- **Release Notes**: Managed using `reno`, which tracks changes in YAML files and renders them into the documentation [docs/release_notes.rst:23-25](), [docs/conf.py:50]().
- **Version Tracking**: Versions are kept in sync across `qiskit/VERSION.txt` and `Cargo.toml` [qiskit/VERSION.txt:1](), [Cargo.toml:6]().

**Sources:** [docs/conf.py:28-53](), [tox.ini:85-99](), [docs/release_notes.rst:1-25]()

---

